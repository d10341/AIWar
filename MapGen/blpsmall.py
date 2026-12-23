"""A BLP1 texture stored smaller (used by squeeze.py; needs Pillow; 2026-12-23, tested by the user in 1.31).

Every mipmap level becomes a JPEG of just the quality it needs, with Huffman tables of its own. How good that is, is
measured against the best picture there is: the full-colour one a palette texture was made from (squeeze.remember) - then
the new file is truer to it than the palette was - or else the texture itself. A texture that does not get smaller stays.
JPEG BLPs hold blue, green, red and alpha in the four channels of a CMYK picture.
"""
import heapq
import io
import math
import struct
import zlib

from PIL import Image, ImageChops

BETTER, FLOOR = 1.5, 39.0       # dB: a big texture with an original is at least this much truer than its palette, and this true
GOAL = 45.0                     # dB against today's texture where there is no original
QUANT = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51,
         87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101,
         72, 92, 95, 98, 112, 100, 103, 99]


# ------------------------------------------------------------------------------- JPEG, down to the coded blocks
def _segments(j):
    p, out = 2, []
    while p + 4 <= len(j) and j[p] == 0xFF:
        mark = j[p + 1]
        n = (j[p + 2] << 8) | j[p + 3]
        out.append((mark, j[p + 4:p + 2 + n]))
        p += 2 + n
        if mark == 0xDA:
            break
    return out, p


def _lookups(segments):
    """Huffman table number -> [(code length, symbol)] for every 16 bits that can follow"""
    out = {}
    for mark, b in segments:
        if mark != 0xC4:
            continue
        q = 0
        while q < len(b):
            table, n = b[q], b[q + 1:q + 17]
            v = b[q + 17:q + 17 + sum(n)]
            q += 17 + sum(n)
            fast, code, k = [None] * 65536, 0, 0
            for ln in range(16):
                for _ in range(n[ln]):
                    a, w = code << (15 - ln), 1 << (15 - ln)
                    fast[a:a + w] = [(ln + 1, v[k])] * w
                    code += 1
                    k += 1
                code <<= 1
            out[table] = fast
    return out


def _decode(j, known={}):
    """a baseline JPEG -> (width, height, components, [(component, [(run/size, bits) ...])] of every block, segments);
    None when it is another kind"""
    segments, p = _segments(j)
    d = {}
    for mark, b in segments:
        d.setdefault(mark, []).append(b)
    if 0xC2 in d or 0xC0 not in d and 0xC1 not in d:
        return None
    sof = (d.get(0xC0) or d.get(0xC1))[0]
    h, w, nc = struct.unpack_from('>HHB', sof, 1)
    comp = [(sof[6 + 3 * i], sof[7 + 3 * i], sof[8 + 3 * i]) for i in range(nc)]
    if any(c[1] != 0x11 for c in comp) or 0xDD in d and struct.unpack('>H', d[0xDD][0])[0]:
        return None
    key = b''.join(d.get(0xC4, []))
    tables = known.get(key)
    if tables is None:
        tables = known[key] = _lookups(segments)
    sos = d[0xDA][0]
    use = {sos[1 + 2 * i]: sos[2 + 2 * i] for i in range(sos[0])}
    data = j[p:]
    e = data.rfind(b'\xff\xd9')
    data = (data[:e] if e >= 0 else data).replace(b'\xff\x00', b'\xff')
    n = len(data)
    data += bytes(8)
    order = [(i, tables[use[c[0]] >> 4], tables[0x10 | (use[c[0]] & 15)]) for i, c in enumerate(comp)]
    pos, blocks, word = 0, [], int.from_bytes
    for _ in range(((w + 7) // 8) * ((h + 7) // 8)):
        for ci, dc, ac in order:
            at = pos >> 3
            ln, s = dc[word(data[at:at + 5], 'big') >> (24 - (pos & 7)) & 0xFFFF]
            pos += ln
            bits = 0
            if s:
                at = pos >> 3
                bits = word(data[at:at + 4], 'big') >> (32 - (pos & 7) - s) & ((1 << s) - 1)
                pos += s
            block, k = [(s, bits)], 1
            while k < 64:
                at = pos >> 3
                ln, rs = ac[word(data[at:at + 5], 'big') >> (24 - (pos & 7)) & 0xFFFF]
                pos += ln
                s = rs & 15
                if s:
                    at = pos >> 3
                    bits = word(data[at:at + 4], 'big') >> (32 - (pos & 7) - s) & ((1 << s) - 1)
                    pos += s
                    k += (rs >> 4) + 1
                    block.append((rs, bits))
                    continue
                block.append((rs, 0))
                if rs != 0xF0:
                    break
                k += 16
            blocks.append((ci, block))
        if pos > 8 * n + 7:
            return None
    return w, h, comp, blocks, d


def _huffman(freq):
    """best code lengths <= 16 (JPEG K.2, the all-ones code reserved) -> (codes of each length, symbols in order)"""
    f = dict(freq)
    f[256] = 1
    heap = [(c, -s, (s,)) for s, c in f.items()]
    heapq.heapify(heap)
    length = {s: 0 for s in f}
    if len(heap) == 1:
        length[256] = 1
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        for s in a[2] + b[2]:
            length[s] += 1
        heapq.heappush(heap, (a[0] + b[0], min(a[1], b[1]), a[2] + b[2]))
    count = [0] * 64
    for n in length.values():
        count[n] += 1
    for i in range(63, 16, -1):
        while count[i] > 0:
            k = i - 2
            while count[k] == 0:
                k -= 1
            count[i] -= 2
            count[i - 1] += 1
            count[k + 1] += 2
            count[k] -= 1
    i = 16
    while count[i] == 0:
        i -= 1
    count[i] -= 1
    return count[1:17], sorted((s for s in f if s != 256), key=lambda s: (length[s], s))


def _codes(count, symbols):
    out, code, k = {}, 0, 0
    for ln in range(16):
        for _ in range(count[ln]):
            out[symbols[k]] = (ln + 1, code)
            code += 1
            k += 1
        code <<= 1
    return out


def _encode(w, h, comp, blocks, quant):
    """-> JPEG in two parts: SOI and quantisation (the same for every mipmap of a texture, if it can be), and the rest"""
    group = [0 if i < 3 else 1 for i in range(len(comp))]           # colour and alpha have tables of their own
    freq = [[{}, {}], [{}, {}]]
    for ci, block in blocks:
        dc, ac = freq[group[ci]]
        s = block[0][0]
        dc[s] = dc.get(s, 0) + 1
        for rs, _ in block[1:]:
            ac[rs] = ac.get(rs, 0) + 1
    tables = [[_huffman(x) if x else None for x in g] for g in freq]
    codes = [[_codes(*x) if x else None for x in g] for g in tables]
    dht = b''.join(bytes([cl << 4 | g]) + bytes(tables[g][cl][0]) + bytes(tables[g][cl][1])
                   for g in (0, 1) for cl in (0, 1) if tables[g][cl])
    out, v, n = bytearray(), 0, 0
    for ci, block in blocks:
        dc, ac = codes[group[ci]]
        s, bits = block[0]
        ln, c = dc[s]
        v = ((v << ln | c) << s) | bits
        n += ln + s
        for rs, bits in block[1:]:
            ln, c = ac[rs]
            s = rs & 15
            v = ((v << ln | c) << s) | bits
            n += ln + s
        if n > 512:
            r = n & 7
            out += (v >> r).to_bytes((n - r) >> 3, 'big')
            v &= (1 << r) - 1
            n = r
    pad = -n % 8
    v = v << pad | ((1 << pad) - 1)
    out += v.to_bytes((n + pad) >> 3, 'big')

    def segment(mark, b):
        return bytes([0xFF, mark]) + struct.pack('>H', len(b) + 2) + b
    head = b'\xff\xd8' + b''.join(segment(0xDB, q) for q in quant)
    rest = segment(0xC0, struct.pack('>BHHB', 8, h, w, len(comp)) + b''.join(bytes(c) for c in comp)) + segment(0xC4, dht)
    rest += segment(0xDA, bytes([len(comp)]) + b''.join(bytes([c[0], group[i] * 0x11]) for i, c in enumerate(comp)) + b'\0\x3f\0')
    return head, rest + bytes(out).replace(b'\xff', b'\xff\x00') + b'\xff\xd9'


# ------------------------------------------------------------------------------- BLP1
def _split(b):
    """((kind, alpha bits, width, height, type, mipmap mark), JPEG head or palette, [bytes of every level])"""
    info = struct.unpack_from('<6I', b, 4)
    at, size = struct.unpack_from('<16I', b, 28), struct.unpack_from('<16I', b, 92)
    levels = [b[x:x + y] for x, y in zip(at, size) if x and y]
    if info[0]:
        return info, b[156:1180], levels
    return info, b[160:160 + struct.unpack_from('<I', b, 156)[0]], levels


def _join(info, head, levels):
    pre = (struct.pack('<I', len(head)) + head) if info[0] == 0 else head
    pos, at, size = 156 + len(pre), [], []
    for m in levels:
        at.append(pos)
        size.append(len(m))
        pos += len(m)
    none = [0] * (16 - len(at))
    return (b'BLP1' + struct.pack('<6I', *info) + struct.pack('<16I', *(at + none)) + struct.pack('<16I', *(size + none))
            + pre + b''.join(levels))


def _shared(parts):
    """JPEG levels (head, rest) as one head for all of them and what follows it"""
    heads = {a for a, _ in parts}
    if len(heads) == 1:
        return heads.pop(), [c for _, c in parts]
    return b'\xff\xd8', [a[2:] + c for a, c in parts]


def recoded(b):
    """the same JPEG BLP, every pixel as it was, with Huffman tables made for it; None when it cannot be read"""
    if b[:4] != b'BLP1' or struct.unpack_from('<I', b, 4)[0]:
        return None
    info, head, levels = _split(b)
    new = []
    for m in levels:
        r = _decode(head + m)
        if r is None:
            return None
        w, h, comp, blocks, d = r
        a, c = _encode(w, h, comp, blocks, d[0xDB])
        new.append((a, c))
        check = _decode(a + c)
        if check is None or check[3] != blocks:
            return None
    out = _join(info, *_shared(new))
    return out if len(out) < len(b) else b


def pictures(b):
    """every mipmap level of a BLP1 as an RGBA picture; None for the few files that say something else than they hold"""
    info, head, levels = _split(b)
    kind, alpha, w, h = info[:4]
    out = []
    for k, m in enumerate(levels):
        size = (max(1, w >> k), max(1, h >> k))
        if kind == 0:
            im = Image.open(io.BytesIO(head + m))
            im.load()
            if im.size != size or im.mode != 'CMYK':
                return None
            c = [ImageChops.invert(x) for x in im.split()]
            im = Image.merge('RGBA', (c[2], c[1], c[0], c[3] if alpha else Image.new('L', size, 255)))
        else:
            n = size[0] * size[1]
            p = Image.frombytes('P', size, m[:n])
            p.putpalette([v for i in range(256) for v in (head[4 * i + 2], head[4 * i + 1], head[4 * i])])
            im = p.convert('RGB')
            if alpha in (1, 4):
                return None
            im.putalpha(Image.frombytes('L', size, m[n:2 * n]) if alpha == 8 else Image.new('L', size, 255))
        out.append(im)
    return out


# ------------------------------------------------------------------------------- quality
def _table(q):
    s = 5000.0 / q if q < 50 else 200.0 - 2 * q
    r = [max(1, min(255, int((.65 * v + 8.4) * s / 100.0 + .5))) for v in QUANT]
    r[0] = 8 if r[0] >= 8 else 4 if r[0] >= 4 else 2 if r[0] >= 2 else 1        # plain black and plain white stay exact
    return r


def _jpeg(im, q):
    """the picture as a 4 channel JPEG (blue, green, red, alpha): errors in blue show least, in green most"""
    c = Image.merge('CMYK', [ImageChops.invert(im.getchannel(x)) for x in 'BGRA'])
    f = io.BytesIO()
    c.save(f, 'JPEG', qtables=[_table(max(5, q - 8)), _table(min(99, q + 1)), _table(max(5, q - 3)), _table(q)], optimize=True)
    return f.getvalue()


def _back(j):
    im = Image.open(io.BytesIO(j))
    im.load()
    c = [ImageChops.invert(x) for x in im.split()]
    return Image.merge('RGBA', (c[2], c[1], c[0], c[3]))


def _db(a, b):
    h = ImageChops.difference(a, b).histogram()
    s = sum(h[i] * i * i for i in range(256)) / float(a.size[0] * a.size[1])
    return 99.0 if s <= 0 else 10 * math.log10(65025.0 / s)


def _grey(im):
    return im.convert('RGB').convert('L')


def quality(a, b):
    """how close two pictures are, in dB: (colour - brightness and green, whichever is worse -, alpha)"""
    return min(_db(_grey(a), _grey(b)), _db(a.getchannel('G'), b.getchannel('G')) + 1.5), _db(a.getchannel('A'), b.getchannel('A'))


def _enough(im, goal, alpha):
    """the lowest JPEG quality that reaches both"""
    lo, hi = 50, 97
    while lo < hi:
        m = (lo + hi) // 2
        y, a = quality(im, _back(_jpeg(im, m)))
        if y >= goal and a >= alpha:
            hi = m
        else:
            lo = m + 1
    return lo


def _pack(info, imgs, qualities):
    """pictures of every level -> BLP1 / JPEG, each level with tables of its own"""
    new = []
    for im, q in zip(imgs, qualities):
        w, h, comp, blocks, d = _decode(_jpeg(im, q))
        comp = [(i + 1, 17, c[2]) for i, c in enumerate(comp)]
        t = {}
        for s in d[0xDB]:
            for k in range(0, len(s), 65):
                t[s[k] & 15] = s[k:k + 65]
        new.append(_encode(w, h, comp, blocks, [b''.join(t[x] for x in sorted({c[2] for c in comp}))]))
    # alpha bits, type and mipmap mark as the textures have them that work today
    if info[0] == 0:
        alpha, kind, mark = info[1], info[4], info[5]
    elif all(im.getchannel('A').getextrema() == (255, 255) for im in imgs):
        alpha, kind, mark = 0, 5, 1
    else:
        alpha, kind, mark = 8, 4, 1
    return _join((0, alpha, imgs[0].size[0], imgs[0].size[1], kind, mark), *_shared(new))


def shrink(b, original=None):
    """a BLP1 as true as it was (truer, when the picture it was made from is given) in fewer bytes, or as it is"""
    if b[:4] != b'BLP1':
        return b
    info = struct.unpack_from('<6I', b, 4)
    now = pictures(b)
    if not now:
        return b
    want, base = now, None
    if original is not None and original.size == now[0].size:
        # the smaller levels: a plain average (texatlas.blp) or one weighted by alpha (vd_assets.blp_encode), whichever made
        # the ones the texture has - each has its reason, and the look on the map must not change
        weighted, rgb = original.convert('RGBa'), original.convert('RGB')
        one, two = [original], [original]
        for x in now[1:]:
            w = weighted.resize(x.size, Image.BOX).convert('RGBA')
            v = rgb.resize(x.size, Image.BOX).convert('RGBA')
            v.putalpha(w.getchannel('A'))
            one.append(v)
            two.append(w)

        def near(s):
            return sum(quality(r, x)[0] for r, x in list(zip(s, now))[1:4])
        want = one if near(one) >= near(two) else two
        base = [quality(r, x) for r, x in zip(want, now)]
    qualities = []
    for k, r in enumerate(want):
        big = k == 0 and max(r.size) >= 512
        if base:
            goal, alpha = max(base[k][0] + BETTER, FLOOR) if big else max(min(base[k][0], GOAL), 38.0), 40.0
        else:
            goal, alpha = 38.0 if big else GOAL, GOAL
        qualities.append(_enough(r, goal, alpha))
    new = _pack(info, want, qualities)
    if info[0] == 0:
        r = recoded(b)
        old = r if r and len(r) < len(b) else b
        return new if len(new) < len(old) * .97 else old
    return new if len(zlib.compress(new, 9)) < len(zlib.compress(b, 9)) * .97 else b


def from_tga(b, goal=41.0):
    """an uncompressed 32 bit TGA as a JPEG BLP with all its mipmaps"""
    w, h = struct.unpack_from('<HH', b, 12)
    if b[2] != 2 or b[16] != 32:
        raise ValueError('not an uncompressed 32 bit TGA')
    im = Image.frombytes('RGBA', (w, h), b[18 + b[0]:18 + b[0] + 4 * w * h], 'raw', 'BGRA')
    if not b[17] & 0x20:
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    imgs = [im]
    while max(imgs[-1].size) > 1 and len(imgs) < 16:
        s = imgs[-1].size
        imgs.append(imgs[-1].resize((max(1, s[0] // 2), max(1, s[1] // 2)), Image.BOX))
    return _pack((1, 8, w, h, 4, 1), imgs, [_enough(x, goal, goal) for x in imgs])
