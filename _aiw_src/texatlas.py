"""Texture work for models put together from parts: one new texture out of the used pieces of several, colour changes,
baked shade, and paletted BLP1 files. Pillow only."""
import math
import struct
from collections import defaultdict

CELL = 4            # packing grid, atlas pixels
PAD = 5             # margin around a chart, atlas pixels


def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


def calc(fn, **images):
    """pixel formula on F images: calc(lambda a: a['x'] * 2, x=im)"""
    from PIL import ImageMath
    return ImageMath.lambda_eval(fn, **images)


def to_l(im):
    return calc(lambda a: a['convert'](a['min'](a['max'](a['x'], 0), 255), 'L'), x=im)


def planes(img):
    """the colour channels of an image as F images"""
    return [c.convert('F') for c in img.convert('RGB').split()]


def ramp(level, stops):
    """an L image through a colour ramp [(level, (r, g, b)), ...]"""
    Image = _pil()[0]
    lut = []
    for c in range(3):
        for i in range(256):
            for (a, p), (b, q) in zip(stops, stops[1:]):
                if i <= b:
                    f = max(0.0, (i - a) / float(b - a))
                    lut.append(int(round(max(0, min(255, p[c] + (q[c] - p[c]) * f)))))
                    break
            else:
                lut.append(int(stops[-1][1][c]))
    return Image.merge('RGB', (level, level, level)).point(lut)


# --------------------------------------------------------------------------- charts
class Chart(object):
    pass


def _islands(g, size):
    """the triangles of g in pieces that hang together in the texture: [[triangle number]]"""
    W, H = size
    parent = list(range(len(g.T)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    at = {}
    for ti, t in enumerate(g.T):
        for i in t:
            u, v = g.UV[i]
            k = (round(u * W * 2), round(v * H * 2))
            if k in at:
                a, b = find(at[k]), find(ti)
                if a != b:
                    parent[b] = a
            else:
                at[k] = ti
    out = defaultdict(list)
    for ti in range(len(g.T)):
        out[find(ti)].append(ti)
    return list(out.values())


def _wrap(g, size):
    """uv pieces that lie in another copy of the repeated texture move back into the first one"""
    P, N, UV, W, T = [], [], [], [], [None] * len(g.T)
    for ts in _islands(g, size):
        pts = [g.UV[i] for t in ts for i in g.T[t]]
        off = tuple(math.floor((min(p[k] for p in pts) + max(p[k] for p in pts)) / 2) for k in range(2))
        at = {}
        for t in ts:
            r = []
            for i in g.T[t]:
                if i not in at:
                    at[i] = len(P)
                    P.append(g.P[i])
                    N.append(g.N[i])
                    W.append(g.W[i])
                    UV.append((g.UV[i][0] - off[0], g.UV[i][1] - off[1]))
                r.append(at[i])
            T[t] = tuple(r)
    lo, hi = min(min(p) for p in UV), max(max(p) for p in UV)
    assert lo > -0.03 and hi < 1.03, 'a uv piece crosses the edge of the texture: %.2f..%.2f' % (lo, hi)
    g.P, g.N, g.UV, g.W, g.T = P, N, UV, W, T


class Atlas(object):
    """add() parts, then build(): the parts get uvs in one sheet of W x H pixels"""

    def __init__(self, W=1024, H=1024):
        self.W, self.H = W, H
        self.items = []             # (Geo, RGBA image, scale)

    def add(self, g, img, scale=1.0):
        """g: uvs in img; scale: pixels per pixel of img, relative to the other parts"""
        _wrap(g, img.size)
        self.items.append((g, img, scale))

    def _charts(self):
        """islands; those that lie on the same pixels of the same image (left and right halves) become one chart"""
        Image, _, ImageDraw, _ = _pil()
        out = []
        by = defaultdict(list)
        for n, (g, img, scale) in enumerate(self.items):
            for ts in _islands(g, img.size):
                by[(id(img), scale)].append((n, ts))
        for lst in by.values():
            img, scale = self.items[lst[0][0]][1], self.items[lst[0][0]][2]
            W, H = img.size
            q = 4.0
            info = []
            for n, ts in lst:
                g = self.items[n][0]
                pts = [[(g.UV[i][0] * W, g.UV[i][1] * H) for i in g.T[t]] for t in ts]
                x0, y0 = min(p[0] for t in pts for p in t), min(p[1] for t in pts for p in t)
                x1, y1 = max(p[0] for t in pts for p in t), max(p[1] for t in pts for p in t)
                info.append([(x0, y0, x1, y1), pts, [(n, t) for t in ts]])
            info.sort(key=lambda t: -(t[0][2] - t[0][0]) * (t[0][3] - t[0][1]))
            owner = {}
            groups = []
            for box, pts, tris in info:
                # cells of a coarse grid this island covers
                gx, gy = int(box[0] / q) - 1, int(box[1] / q) - 1
                w, h = int(box[2] / q) - gx + 2, int(box[3] / q) - gy + 2
                im = Image.new('L', (w, h), 0)
                d = ImageDraw.Draw(im)
                for t in pts:
                    d.polygon([(x / q - gx, y / q - gy) for x, y in t], fill=1, outline=1)
                by_ = im.tobytes()
                cells = [(gx + i % w, gy + i // w) for i in range(w * h) if by_[i]]
                hit = defaultdict(int)
                for c in cells:
                    if c in owner:
                        hit[owner[c]] += 1
                best = max(hit, key=hit.get) if hit else None
                if best is not None and hit[best] > 0.35 * len(cells):
                    k = best
                    groups[k][0] = tuple(f(a, b) for f, a, b in zip((min, min, max, max), groups[k][0], box))
                    groups[k][1] += pts
                    groups[k][2] += tris
                else:
                    k = len(groups)
                    groups.append([box, list(pts), list(tris)])
                for c in cells:
                    owner.setdefault(c, k)
            for box, pts, tris in groups:
                c = Chart()
                c.img, c.scale, c.box, c.pts, c.tris = img, scale, box, pts, tris
                out.append(c)
        return out

    def build(self, sharpen=0):
        """(RGBA sheet, L mask of used pixels); the uvs of the added parts now point into the sheet"""
        Image, _, ImageDraw, ImageFilter = _pil()
        cs = self._charts()
        lo, hi, best = 0.05, 4.0, None
        for _ in range(11):
            D = math.sqrt(lo * hi)
            sizes = [(max(4, int(math.ceil((c.box[2] - c.box[0]) * c.scale * D))), max(4, int(math.ceil((c.box[3] - c.box[1]) * c.scale * D)))) for c in cs]
            if sum(w * h for w, h in sizes) > 3.0 * self.W * self.H or max(max(z) for z in sizes) + 2 * PAD > max(self.W, self.H):
                hi = D
                continue
            p = _nest([_shape(c, z) for c, z in zip(cs, sizes)], self.W // CELL, self.H // CELL)
            if p:
                lo, best = D, (D, sizes, p)
            else:
                hi = D
        D, sizes, places = best
        self.density = D
        sheet = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 255))
        mask = Image.new('L', (self.W, self.H), 0)
        cache = {}
        uv = {}
        for c, (w, h), q in zip(cs, sizes, places):
            c.w, c.h = w, h
            c.x, c.y, c.rot = q[0] * CELL + PAD, q[1] * CELL + PAD, q[2]
            bw, bh = max(1e-3, c.box[2] - c.box[0]), max(1e-3, c.box[3] - c.box[1])
            fx, fy = bw / w, bh / h
            src = c.img
            f = max(fx, fy)
            if f > 1.25:            # smaller than the source: soften first, so nothing sparkles
                k = (id(c.img), round(f, 1))
                if k not in cache:
                    a = c.img.getchannel('A')
                    s = c.img.convert('RGB').filter(ImageFilter.GaussianBlur(0.42 * (f - 1)))
                    s = s.convert('RGBA')
                    s.putalpha(a.filter(ImageFilter.GaussianBlur(0.42 * (f - 1))))
                    cache[k] = s
                src = cache[k]
            part = src.transform((w + 2 * PAD, h + 2 * PAD), Image.AFFINE,
                                 (fx, 0, c.box[0] - PAD * fx, 0, fy, c.box[1] - PAD * fy), Image.BICUBIC)
            if c.rot:
                part = part.transpose([None, Image.ROTATE_270, Image.ROTATE_180, Image.ROTATE_90][c.rot])
            own = Image.new('L', part.size, 0)
            dm = ImageDraw.Draw(own)
            for t in c.pts:
                dm.polygon([(x - c.x + PAD, y - c.y + PAD) for x, y in (place_uv(c, *p) for p in t)], fill=255, outline=255)
            own = own.filter(ImageFilter.MaxFilter(5))          # two pixels of real art past the edge: no jagged seams
            sheet.paste(part, (c.x - PAD, c.y - PAD), own)
            mask.paste(own, (c.x - PAD, c.y - PAD), own)
            for n, t in c.tris:
                uv[(n, t)] = c
        # new uvs: a point used by two charts is doubled
        for n, (g, img, _) in enumerate(self.items):
            W, H = img.size
            new, P, N, UV, WT, T = {}, [], [], [], [], []
            for ti, t in enumerate(g.T):
                c = uv[(n, ti)]
                r = []
                for i in t:
                    k = (i, id(c))
                    if k not in new:
                        new[k] = len(P)
                        P.append(g.P[i])
                        N.append(g.N[i])
                        WT.append(g.W[i])
                        x, y = place_uv(c, g.UV[i][0] * W, g.UV[i][1] * H)
                        UV.append((x / self.W, y / self.H))
                    r.append(new[k])
                T.append(tuple(r))
            g.P, g.N, g.UV, g.W, g.T = P, N, UV, WT, T
        return sheet, mask


def _shape(c, size):
    """the grid cells chart c covers at this size, with a margin of PAD / 2 pixels, for the four quarter turns:
    [(width, height, [row bits])]"""
    Image, _, ImageDraw, ImageFilter = _pil()
    w, h = size
    m = Image.new('L', (w + 2 * PAD, h + 2 * PAD), 0)
    d = ImageDraw.Draw(m)
    bw, bh = max(1e-3, c.box[2] - c.box[0]), max(1e-3, c.box[3] - c.box[1])
    for t in c.pts:
        d.polygon([(PAD + (x - c.box[0]) / bw * w, PAD + (y - c.box[1]) / bh * h) for x, y in t], fill=255, outline=255)
    m = m.filter(ImageFilter.MaxFilter(PAD if PAD % 2 else PAD + 1))
    out = []
    for r in range(4):
        q = m if r == 0 else m.transpose([None, Image.ROTATE_270, Image.ROTATE_180, Image.ROTATE_90][r])
        gw, gh = (q.width + CELL - 1) // CELL, (q.height + CELL - 1) // CELL
        e = Image.new('L', (gw * CELL, gh * CELL), 0)
        e.paste(q, (0, 0))
        e = e.resize((gw, gh), Image.BOX).point([0] + [255] * 255)
        by = e.tobytes()
        out.append((gw, gh, [sum(1 << x for x in range(gw) if by[y * gw + x]) for y in range(gh)]))
    return out


def _runs(bits):
    out, x = [], 0
    while bits:
        z = (bits & -bits).bit_length() - 1
        bits >>= z
        x += z
        n = ((bits + 1) & -(bits + 1)).bit_length() - 1
        out.append((x, n))
        bits >>= n
        x += n
    return out


def _nest(shapes, W, H):
    """places [(cell x, cell y, turn)] of the shapes on a sheet of W x H cells, or None; lowest free place first"""
    rows = [0] * H
    full = (1 << W) - 1
    place = [None] * len(shapes)
    for i in sorted(range(len(shapes)), key=lambda i: -sum(bin(r).count('1') for r in shapes[i][0][2])):
        best = None
        for t, (w, h, bits) in enumerate(shapes[i]):
            if w > W or h > H:
                continue
            runs = [(r, _runs(b)) for r, b in enumerate(bits) if b]
            ok = (1 << (W - w + 1)) - 1
            limit = H - h if best is None else min(H - h, best[1] + best[3] - h)
            for y in range(limit + 1):
                bad = 0
                for r, rr in runs:
                    line = rows[y + r]
                    if not line:
                        continue
                    for x0, n in rr:            # a run hits where any of its n cells is taken
                        q, k = line >> x0, 1
                        while k < n:
                            j = min(k, n - k)
                            q |= q >> j
                            k += j
                        bad |= q
                    if bad & ok == ok:
                        break
                free = ok & ~bad & full
                if free:
                    x = (free & -free).bit_length() - 1
                    if best is None or (y + h, x) < (best[1] + best[3], best[0]):
                        best = (x, y, t, h)
                    break
        if best is None:
            return None
        x, y, t, _ = best
        for r, b in enumerate(shapes[i][t][2]):
            rows[y + r] |= b << x
        place[i] = (x, y, t)
    return place


def place_uv(c, x, y):
    """sheet pixel of the source pixel (x, y) of chart c"""
    a = (x - c.box[0]) / max(1e-3, c.box[2] - c.box[0]) * c.w
    b = (y - c.box[1]) / max(1e-3, c.box[3] - c.box[1]) * c.h
    if c.rot == 1:              # quarter turns, clockwise
        a, b = c.h - b, a
    elif c.rot == 2:
        a, b = c.w - a, c.h - b
    elif c.rot == 3:
        a, b = b, c.w - a
    return (c.x + a, c.y + b)


def bleed(sheet, mask):
    """colours pushed outwards past the edge of every chart, for clean filtering and mipmaps"""
    Image = _pil()[0]
    big = Image.merge('RGBA', sheet.split()[:3] + (mask,)).convert('RGBa')
    al = Image.merge('RGBA', (sheet.getchannel('A'),) * 3 + (mask,)).convert('RGBa')
    out = []
    for im in (big, al):
        levels = [im]
        while min(levels[-1].size) > 4:
            levels.append(levels[-1].resize((levels[-1].width // 2, levels[-1].height // 2), Image.BOX))
        low = levels[-1].convert('RGBA')
        low.putalpha(255)
        for lv in reversed(levels[:-1]):
            up = low.resize(lv.size, Image.BILINEAR)
            a = lv.split()[3]
            a1 = a.point([min(255, i * 8) for i in range(256)])
            low = Image.composite(lv.convert('RGBA'), up, a1)
            low.putalpha(255)
        out.append(low)
    res = Image.composite(sheet.convert('RGB'), out[0].convert('RGB'), mask).convert('RGBA')
    res.putalpha(Image.composite(sheet.getchannel('A'), out[1].getchannel('R'), mask))
    return res


def _spans(flags):
    a = flags.find(1)
    while a >= 0:
        b = flags.find(0, a)
        if b < 0:
            b = len(flags)
        yield a, b
        a = flags.find(1, b)


def blp(img, used, dither=True):
    """RGBA image as a paletted BLP1 with 8 bit alpha; the 256 colours are chosen from the used pixels only"""
    Image = _pil()[0]
    w, h = img.size
    rgb = img.convert('RGB')
    flags = used.point([0] + [1] * 255).tobytes()
    raw = rgb.tobytes()
    px = b''.join(raw[3 * a:3 * b] for a, b in _spans(flags))
    n = len(px) // 3
    strip = Image.frombytes('RGB', (512, n // 512), px[:(n // 512) * 512 * 3])
    q = strip.quantize(colors=256, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE)
    pal = (q.getpalette()[:768] + [0] * 768)[:768]
    pimg = Image.new('P', (1, 1))
    pimg.putpalette(pal)
    pm = img.convert('RGBa')
    mode = Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE
    levels = []
    for lv in range(max(w, h).bit_length()):
        m = img if lv == 0 else pm.resize((max(1, w >> lv), max(1, h >> lv)), Image.BOX).convert('RGBA')
        c = rgb if lv == 0 else rgb.resize(m.size, Image.BOX)       # plain colour average: clear texels keep theirs
        levels.append(c.quantize(palette=pimg, dither=mode if lv < 2 else Image.Dither.NONE).tobytes() + m.getchannel('A').tobytes())
    offs, sizes, pos = [], [], 156 + 1024
    for L in levels:
        offs.append(pos)
        sizes.append(len(L))
        pos += len(L)
    offs += [0] * (16 - len(offs))
    sizes += [0] * (16 - len(sizes))
    import squeeze
    return squeeze.remember(b'BLP1' + struct.pack('<6I', 1, 8, w, h, 4, 1) + struct.pack('<16I', *offs) + struct.pack('<16I', *sizes)
                            + bytes(v for i in range(256) for v in (pal[3 * i + 2], pal[3 * i + 1], pal[3 * i], 0))
                            + b''.join(levels), img.convert('RGBA'))
