"""Reforged (HD) models taken apart and put together again as classic ones, for the races that wear them (rf_*.py).

A Reforged model keeps what the classic game cannot show in maps of its own: the normal map holds every scale and rivet, the
ORM map the shade in the folds, the metal and - in its alpha - where the player's colour goes. vd_assets.reforged() keeps
the plain colour map only, and the unit looks flat. Here they are painted into one picture:

  relief   the normal map's divergence at four sizes: edges light, grooves dark
  shade    the occlusion map
  colour   the player's colour, exactly multiplied as the Reforged shader does it: the picture gets the alpha 1 - mask * light
           over a layer of the player's colour
  glow     the emissive map

HD(path, folder)        the model: parts (one per mesh of its finest level), skeleton, pictures
Body(hd)                a classic model on that skeleton: wear(part, picture ...), then finish() -> (bytes, {path: BLP})

Geometry keeps the exact weights (kitbash.Base), so parts can also move to other skeletons there."""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import kitbash as KB
import mdxdown as M
import texatlas as TA
import vd_assets as VA

EXT = ('.dds', '.blp', '.tif', '.png', '.tga')
PLAYER = 1                  # replaceable texture 1: the player's colour
TWO_SIDED = 0x10


# --------------------------------------------------------------------------- reading
def opened(path):
    """a model file of any version up to 1200 as a version 1000 (or untouched 800) one, without popcorn emitters"""
    data = open(path, 'rb').read() if isinstance(path, str) else path
    ver = struct.unpack_from('<I', dict(M._chunks(data))[b'VERS'], 0)[0]
    if ver == 800:
        return M.mend(data)
    return VA.drop_corn(plain(data) if ver > 1000 else data)


def plain(data):
    """vd_assets.v1100_to_1000 for models whose layers also animate a texture: there the track stands behind the texture it
    belongs to, (id, meaning, KMTF ...)"""
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'VERS':
            body = struct.pack('<I', 1000)
        elif tag == b'MTLS':
            nb, p = b'', 0
            while p < len(body):
                inc, prio, flags = struct.unpack_from('<III', body, p)
                n = struct.unpack_from('<I', body, p + 16)[0]
                q, lays, hd = p + 20, [], False
                for _ in range(n):
                    size = struct.unpack_from('<I', body, q)[0]
                    a = body[q:q + size]
                    flag, cnt = struct.unpack_from('<II', a, 52)
                    r, ids = 60, []
                    for _k in range(cnt):
                        tid, r, t = struct.unpack_from('<I', a, r)[0], r + 8, b''
                        if a[r:r + 4] == b'KMTF':
                            c, it = struct.unpack_from('<II', a, r + 4)
                            z = 16 + c * (4 + 4 * (3 if it > 1 else 1))
                            t, r = a[r:r + z], r + z
                        ids.append((tid, t))
                    rest = a[r:]
                    ids = ids or [(struct.unpack_from('<I', a, 12)[0], b'')]
                    hd = hd or (flag == 1 and cnt > 1)
                    for k, (tid, t) in enumerate(ids):
                        b = a[4:12] + struct.pack('<I', tid) + a[16:52] + (rest if k == 0 else b'') + t
                        lays.append(struct.pack('<I', 4 + len(b)) + b)
                    q += size
                shader = (b'Shader_HD_DefaultUnit' if hd else b'').ljust(80, b'\0')
                m = struct.pack('<II', prio, flags) + shader + b'LAYS' + struct.pack('<I', len(lays)) + b''.join(lays)
                nb += struct.pack('<I', 4 + len(m)) + m
                p += inc
            body = nb
        out += M._chunk(tag, body)
    return out


def layers(data):
    """per material: (shader name, [(filter, flags, texture number, layer bytes)])"""
    ver = struct.unpack_from('<I', dict(M._chunks(data))[b'VERS'], 0)[0]
    body, out, p = dict(M._chunks(data)).get(b'MTLS', b''), [], 0
    while p < len(body):
        inc = struct.unpack_from('<I', body, p)[0]
        q, shader = p + 12, b''
        if ver > 800:
            shader, q = body[q:q + 80].split(b'\0')[0], q + 80
        n, q, lays = struct.unpack_from('<I', body, q + 4)[0], q + 8, []
        for _ in range(n):
            size = struct.unpack_from('<I', body, q)[0]
            lays.append(struct.unpack_from('<III', body, q + 4) + (body[q:q + size],))
            q += size
        out.append((shader, lays))
        p += inc
    return out


def skeleton(data):
    """the version 800 model of `data` without a mesh: nodes, sequences, cameras, events; its materials cut to one layer"""
    ver = struct.unpack_from('<I', dict(M._chunks(data))[b'VERS'], 0)[0]
    out = b'MDLX'
    for tag, body in M._chunks(VA.hd_to_sd(data) if ver > 800 else data):
        if tag == b'VERS':
            body = struct.pack('<I', 800)
        elif tag == b'MTLS' and ver > 800:
            body = M._materials(body, ver)
        elif tag == b'GEOS':
            body = b''
        elif tag in (b'BPOS', b'FAFX'):
            continue
        out += M._chunk(tag, body)
    before = _names(out)
    out = M.mend(M.sort_sequences(out))
    assert _names(out) == before, 'node numbers moved'
    return out


def _names(data):
    ch = dict(M._chunks(data))
    return {struct.unpack_from('<i', ch[t], o + 84)[0]: ch[t][o + 4:o + 84] for t in M.NODE_CHUNKS if t in ch for o in M._node_offsets(t, ch[t])}


def bones_first(data):
    """node numbers with the bones in front (kitbash.Base wants them so); for a model of any version"""
    ch = dict(M._chunks(data))
    ids = [(t != b'BONE', struct.unpack_from('<i', ch[t], o + 84)[0]) for t in M.NODE_CHUNKS if t in ch for o in M._node_offsets(t, ch[t])]
    order = [i for _, i in sorted(ids)]
    if order == list(range(len(order))):
        return data
    new, ver = {old: k for k, old in enumerate(order)}, struct.unpack_from('<I', ch[b'VERS'], 0)[0]
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag in M.NODE_CHUNKS:
            b = bytearray(body)
            for o in M._node_offsets(tag, body):
                a, par = struct.unpack_from('<ii', b, o + 84)
                struct.pack_into('<ii', b, o + 84, new[a], new.get(par, -1))
            body = bytes(b)
        elif tag == b'PIVT':
            body = b''.join(body[12 * i:12 * i + 12] for i in order)
        elif tag == b'GEOS':
            b, p = bytearray(body), 0
            while p < len(body):
                q = p + 4
                for t, size in M.GEO_TAGS:
                    n = struct.unpack_from('<I', body, q + 4)[0]
                    if t == b'MATS':
                        for k in range(n):
                            v = struct.unpack_from('<I', body, q + 8 + 4 * k)[0]
                            struct.pack_into('<I', b, q + 8 + 4 * k, new[v])
                    q += 8 + n * size
                p += struct.unpack_from('<I', body, p)[0]
            body = bytes(b)
        out += M._chunk(tag, body)
    return out


def welded(g, crease=78.0):
    """g with its points shared between its triangles again: exporters write three to a triangle, or a normal of its own for every
    face, which takes three times the room and shows every facet"""
    at3, uv4 = [tuple(round(c * 200) for c in p) for p in g.P], [tuple(round(c * 4096) for c in u) for u in g.UV]
    near = lambda n: tuple(round(c * 14) for c in n)
    plain, split = len(set(zip(at3, uv4))), len(set(zip(at3, uv4, map(near, g.N))))
    if split >= .97 * len(g.P) and split < 1.35 * plain:
        return g
    T = [t for t in g.T if len({at3[i] for i in t}) == 3]
    new = split >= 1.35 * plain
    if new:
        F_ = [KB.cross(tuple(y - x for x, y in zip(g.P[t[0]], g.P[t[1]])), tuple(y - x for x, y in zip(g.P[t[0]], g.P[t[2]]))) for t in T]
        U = [KB.unit(f) if KB.dot(f, f) > 1e-14 else (0.0, 0.0, 1.0) for f in F_]
        own = [KB.unit(tuple(sum(g.N[i][k] for i in t) + 1e-9 for k in range(3))) for t in T]       # which side is outside
        if sum(1 for u, n in zip(U, own) if KB.dot(u, n) < 0) > .5 * len(T):
            F_, U = [tuple(-c for c in f) for f in F_], [tuple(-c for c in f) for f in U]
        around = {}
        for n, t in enumerate(T):
            for i in t:
                around.setdefault(at3[i], []).append(n)
        lim = math.cos(math.radians(crease))
    key, P, N, UV, W, out = {}, [], [], [], [], []
    for n, t in enumerate(T):
        q = []
        for i in t:
            v = g.N[i]
            if new:
                v = [0.0, 0.0, 0.0]
                for m in around[at3[i]]:
                    if KB.dot(U[m], U[n]) > lim:
                        v = [a + b for a, b in zip(v, F_[m])]
                v = KB.unit(v) if KB.dot(v, v) > 1e-14 else U[n]
            k = (at3[i], uv4[i], near(v), tuple(sorted((b, round(w, 2)) for b, w in g.W[i].items())))
            if k not in key:
                key[k] = len(P)
                P.append(g.P[i])
                N.append(tuple(v))
                UV.append(g.UV[i])
                W.append(g.W[i])
            q.append(key[k])
        out.append(tuple(q))
    h = g.copy()
    h.P, h.N, h.UV, h.W, h.T = P, N, UV, W, out
    return h


class Part(object):
    """one mesh: geo (kitbash.Geo, .geoa its number in the file), maps {meaning: file name}, filter, flags"""


class HD(object):
    """a Reforged (or any) model. path: a file, or the name of a model in the Reforged map (rf_map); folder: where its pictures
    lie (else beside it, or in the map); files: {file name: a path or an image} that stand in"""
    MEANING = ('diffuse', 'normal', 'orm', 'emissive')

    def __init__(self, path, folder=None, files=None):
        import rf_map
        self.map = not os.path.isabs(path)
        if self.map:
            got = rf_map.get(path)
            if not got:
                raise SystemExit('the Reforged map has no ' + path)
            self.map = rf_map.split(path)[0]
            path = got
        self.path, self.folder, self.files = path, folder or os.path.dirname(path), {k.lower(): v for k, v in (files or {}).items()}
        self.data = bones_first(opened(path))
        self.m = KB.load(self.data)
        self.base = skeleton(self.data)
        tex, mats = VA.textures(self.data), layers(self.data)
        self.rids = VA.replaceable_ids(self.data)
        self.parts, self.apart = [], {}                         # apart: see always()
        for i, g in enumerate(self.m.geos):
            shader, lays = mats[g.mat]
            names = [_file(tex[q[2]]) for q in lays]
            low = [n.lower() for n in names]
            if g.lod > 0 or not lays or any('portrait_bg' in n or '_corpse_' in n for n in low[:1]):
                continue
            p = Part()
            g = welded(g)
            p.i, p.geo, p.lays, p.names = i, g, lays, names
            p.filter, p.flags = lays[0][0], lays[0][1]
            p.hd = bool(shader)
            p.maps = dict(zip(self.MEANING, names)) if shader else {'diffuse': names[0]}
            if 'emissive' in p.maps and ('black' in p.maps['emissive'].lower() or not p.maps['emissive']):
                del p.maps['emissive']
            g.geoa, g.tag = i, '%d' % i
            if g.lod < 0:
                self.apart[i] = p
            else:
                self.parts.append(p)
        self.seen = {}

    def always(self, *ids):
        """the parts the file shows at every distance (level -1), mostly what its author put on top of a body of the game: [Part].
        Whoever builds a model must take each of them or leave() it, Body.finish asks: until 2027-01-01 they were passed over in
        silence, and Naj'entus went without the mask that is his face, his shells, his claw and his belt"""
        out = [self.apart.pop(i) for i in ids]
        self.parts += out
        return out

    def leave(self, *ids):
        for i in ids:
            del self.apart[i]

    def part(self, i):
        return next(p for p in self.parts if p.i == i)

    def find(self, name):
        """the picture of a file name, or None"""
        if name.lower() in self.files:
            f = self.files[name.lower()]
            return f if not isinstance(f, str) else self._read(f)
        import rf_map
        stem = os.path.splitext(name)[0]
        for n in [name] + [stem + e for e in EXT] if name else ():
            f = rf_map.get(self.map + ':' + n) if self.map else VA._find_texture(self.path, n, self.folder)
            if f:
                return self._read(f)
        return None

    def _read(self, f):
        if f not in self.seen:
            self.seen[f] = VA._open_image(f).convert('RGBA')
        return self.seen[f]


def _file(path):
    return path.replace('/', '\\').split('\\')[-1]


# --------------------------------------------------------------------------- painting
def _pil():
    from PIL import Image, ImageChops, ImageFilter
    return Image, ImageChops, ImageFilter


def fit(im, size):
    """channels of an RGBA picture made smaller one by one (Pillow would lose the colours where alpha is 0)"""
    Image = _pil()[0]
    if im.size == size:
        return im
    return Image.merge('RGBA', [c.resize(size, Image.LANCZOS if size[0] <= im.size[0] else Image.BICUBIC) for c in im.split()])


def relief(normal, levels=((0, .9), (1, 1.0), (2, .9), (3, .7), (4, .5))):
    """F picture, about -1 .. 1: light on edges, dark in grooves; (halvings, share) of every size of detail"""
    Image, Ch, _ = _pil()
    x, y = [TA.calc(lambda a: (a['c'] - 127.5) / 127.5, c=c.convert('F')) for c in normal.split()[:2]]
    size = normal.size
    out, sign = Image.new('F', size, 0.0), None
    for halve, share in levels:
        s = (max(8, size[0] >> halve), max(8, size[1] >> halve))
        a, b = (x, y) if not halve else (x.resize(s, Image.BOX), y.resize(s, Image.BOX))
        dx = TA.calc(lambda q: (q['a'] - q['b']) * .5, a=_moved(a, -1, 0), b=_moved(a, 1, 0))
        dy = TA.calc(lambda q: (q['a'] - q['b']) * .5, a=_moved(b, 0, -1), b=_moved(b, 0, 1))
        if sign is None:                                        # does green point up or down? a bump is one in both directions
            w = [c.resize((96, 96), Image.BOX).tobytes() for c in (dx, dy)]
            u, v = [struct.unpack('<%df' % (len(c) // 4), c) for c in w]
            sign = 1.0 if sum(p * q for p, q in zip(u, v)) >= 0 else -1.0
        d = TA.calc(lambda q: q['a'] + q['b'] * sign, a=dx, b=dy)
        # the usual size of the detail at this level becomes 1
        t = d.resize((64, 64), Image.NEAREST).tobytes()
        t = sorted(abs(c) for c in struct.unpack('<%df' % (len(t) // 4), t))
        k = max(t[int(len(t) * .85)], .012)
        d = TA.calc(lambda q: q['min'](q['max'](q['d'] / (k * 2.2), -1.0), 1.0), d=d)
        d = d if not halve else d.resize(size, Image.BICUBIC)
        out = TA.calc(lambda q: q['o'] + q['d'] * share, o=out, d=d)
    tot = sum(s for _, s in levels)
    return TA.calc(lambda q: q['min'](q['max'](q['o'] * (2.1 / tot), -1.0), 1.0), o=out)


def _moved(im, dx, dy):
    """an F picture shifted, the edge kept"""
    Image = _pil()[0]
    w, h = im.size
    out = im.copy()
    out.paste(im.crop((max(0, -dx), max(0, -dy), w - max(0, dx), h - max(0, dy))), (max(0, dx), max(0, dy)))
    return out


def grey(planes):
    return TA.calc(lambda a: a['r'] * .30 + a['g'] * .59 + a['b'] * .11, r=planes[0], g=planes[1], b=planes[2])


def tinted(planes, rgb):
    return [TA.calc(lambda a, k=k: a['x'] * k, x=c) for c, k in zip(planes, rgb)]


def dye(im, stops, hue=None, sat=(0, 255), val=(0, 255), soft=10, keep=0.0, mask=None):
    """a picture whose colours in the given hues (degrees lo, hi; may pass 0), saturations and values go through the ramp
    `stops` [(light 0-255, (r, g, b))]. keep: how much of the old colour stays; mask: an L picture that limits it"""
    Image, Ch, F = _pil()
    rgb = im.convert('RGB')
    h, s, v = rgb.convert('HSV').split()

    def window(lo, hi, wrap=False):
        t = []
        for i in range(256):
            x = i
            if wrap and lo > hi:
                d = max(0, min(lo - x, x - hi)) if hi < x < lo else 0
            else:
                d = max(lo - x, x - hi, 0)
            t.append(max(0, int(255 * (1 - d / float(soft)))))
        return t
    m = Ch.multiply(s.point(window(*sat)), v.point(window(*val)))
    if hue:
        lo, hi = [int(c / 360.0 * 255) for c in hue]
        m = Ch.multiply(m, h.point(window(lo, hi, True)))
    m = m.filter(F.GaussianBlur(1.0))
    if mask is not None:
        m = Ch.multiply(m, mask.resize(im.size))
    if keep:
        m = m.point([int(i * (1 - keep)) for i in range(256)])
    new = TA.ramp(rgb.convert('L'), stops)
    out = Image.composite(new, rgb, m).convert('RGBA')
    out.putalpha(im.getchannel('A'))
    return out


def light_of(im, box=None):
    """the 5 %, 50 % and 95 % lights of a picture (to choose the stops of a ramp by)"""
    t = sorted(im.convert('L').resize((96, 96)).tobytes())
    return t[len(t) // 20], t[len(t) // 2], t[len(t) * 19 // 20]


def opaque(hd, part):
    """does the colour map have no holes where the part wears it?"""
    im = hd.find(part.maps['diffuse'])
    if im is None:
        return True
    a, (w, h), g = im.getchannel('A'), im.size, part.geo
    if a.getextrema()[0] > 200:
        return True
    px, bad, n = a.load(), 0, 0
    for t in g.T:
        for s in ((1 / 3., 1 / 3., 1 / 3.), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
            u, v = [sum(k * g.UV[i][c] for k, i in zip(s, t)) for c in (0, 1)]
            n += 1
            bad += px[int((u % 1.0) * w) % w, int((v % 1.0) * h) % h] < 150
    return bad < .004 * n


def hollow(g, holes):
    """how much of a mesh lies on holes (L: 0 where there is nothing) of its picture, by its surface"""
    if holes.getextrema()[0] > 110:
        return 0.0
    px, (w, h), bad, n = holes.load(), holes.size, 0.0, 1e-9
    for t in g.T:
        a, b, c = [g.P[i] for i in t]
        s = math.sqrt(sum(x * x for x in KB.cross([y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)])))
        n += s * 4
        for q in ((1 / 3., 1 / 3., 1 / 3.), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
            u, v = [sum(k * g.UV[i][c] for k, i in zip(q, t)) for c in (0, 1)]
            bad += s * (px[int((u % 1.0) * w) % w, int((v % 1.0) * h) % h] < 110)
    return bad / n


def carved(g, holes, step=3.2, level=112):
    """a mesh without what the holes of its picture (L: 0 where there is nothing) leave out: cut along their rim. A picture whose
    alpha lets the player's colour through can not be cut out as well"""
    Image, _, F = _pil()
    im = holes.convert('L')
    if max(im.size) > 1024:
        im = im.resize([max(1, c * 1024 // max(im.size)) for c in im.size], Image.BOX)
    im = im.filter(F.GaussianBlur(1.3))
    W, H = im.size
    px = im.load()

    def at(u, v):
        x, y = (u % 1.0) * W - .5, (v % 1.0) * H - .5
        i, j = math.floor(x), math.floor(y)
        x, y = x - i, y - j
        p = [px[(i + a) % W, (j + c) % H] for c in (0, 1) for a in (0, 1)]
        return (p[0] * (1 - x) + p[1] * x) * (1 - y) + (p[2] * (1 - x) + p[3] * x) * y
    q = KB.Geo()
    q.P, q.N, q.UV, q.W = list(g.P), list(g.N), list(g.UV), list(g.W)
    n = 5
    spots = [(i / float(n), j / float(n)) for i in range(n + 1) for j in range(n + 1 - i)]

    def torn(t):
        """-1: all of it hole, 1: all of it there, 0: some of it"""
        a, b, c = [q.UV[i] for i in t]
        there = [at(*[a[k] + (b[k] - a[k]) * x + (c[k] - a[k]) * y for k in (0, 1)]) >= level for x, y in spots]
        return 1 if all(there) else 0 if any(there) else -1
    key = lambda i: tuple(round(c * 100) for c in q.P[i])
    side = lambda i, j: tuple(sorted((key(i), key(j))))
    made = {}

    def between(i, j, f):
        """the point at f of the way from i to j"""
        if (j, i) in made and abs(made[j, i][1] - (1 - f)) < 1e-6:
            return made[j, i][0]
        if (i, j) not in made or abs(made[i, j][1] - f) > 1e-6:
            mix = lambda A: tuple(x + (y - x) * f for x, y in zip(A[i], A[j]))
            w = {b: s * (1 - f) for b, s in q.W[i].items()}
            for b, s in q.W[j].items():
                w[b] = w.get(b, 0) + s * f
            made[i, j] = (len(q.P), f)
            q.P.append(mix(q.P)), q.N.append(KB.unit(mix(q.N))), q.UV.append(mix(q.UV)), q.W.append({b: s for b, s in w.items() if s > .01})
        return made[i, j][0]
    T = [(tuple(t), torn(t)) for t in g.T]
    for _ in range(7):                                          # every side near a rim halved until it is short: the same for both its triangles
        cut = {side(t[a], t[b]) for t, how in T if how == 0 for a, b in ((0, 1), (1, 2), (2, 0)) if math.dist(q.P[t[a]], q.P[t[b]]) > step}
        if not cut:
            break
        out = []
        for t, how in T:
            m = [between(*sorted((t[a], t[b])), .5) if side(t[a], t[b]) in cut else None for a, b in ((0, 1), (1, 2), (2, 0))]
            k = sum(x is not None for x in m)
            if not k:
                out.append((t, how))
                continue
            if k == 3:
                new = [(t[0], m[0], m[2]), (m[0], t[1], m[1]), (m[2], m[1], t[2]), (m[0], m[1], m[2])]
            else:
                while m[0] is None or k == 2 and m[2] is not None:  # turned until the halved sides are the first ones
                    t, m = t[1:] + t[:1], m[1:] + m[:1]
                new = [(t[0], m[0], t[2]), (m[0], t[1], t[2])] if k == 1 else [(t[0], m[0], t[2]), (m[0], m[1], t[2]), (m[0], t[1], m[1])]
            out += [(x, how or torn(x)) for x in new]
        T = out
    val, T_ = {}, []
    f = lambda i: val[i] if i in val else val.setdefault(i, at(*q.UV[i]) - level)
    for t, how in T:
        if how:
            if how > 0:
                T_.append(t)
            continue
        v = [f(i) >= 0 for i in t]
        if sum(v) in (0, 3):
            if v[0]:
                T_.append(t)
            continue
        while v[0] == v[1] or v[0] == v[2]:                     # the odd corner first
            t, v = t[1:] + t[:1], v[1:] + v[:1]
        x, y = [between(min(t[0], j), max(t[0], j), (lambda i, k: f(i) / (f(i) - f(k)))(min(t[0], j), max(t[0], j))) for j in t[1:]]
        T_ += [(t[0], x, y)] if v[0] else [(x, t[1], t[2]), (x, t[2], y)]
    q.T = [t for t in T_ if len(set(t)) == 3]
    for k in ('lod', 'mat', 'geoa'):
        if hasattr(g, k):
            setattr(q, k, getattr(g, k))
    return KB.tidy(q)


def healed(im, g, holes):
    """the picture im with the colours of the rim spread over the holes that g has there, for a mesh cut along them"""
    Image, Ch, F = _pil()
    from PIL import ImageDraw
    W, H = im.size
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    for t in g.T:
        a = [g.UV[i] for i in t]
        x, y = [math.floor(sum(c[k] for c in a) / 3.0) for k in (0, 1)]
        d.polygon([((u - x) * W, (v - y) * H) for u, v in a], fill=255, outline=255)
    gone = holes.convert('L').resize(im.size, Image.BOX).point([255 if i < 200 else 0 for i in range(256)]).filter(F.MaxFilter(3))
    m = Ch.multiply(m.filter(F.MaxFilter(5)), gone)
    return TA.bleed(im, Ch.invert(m))


def crisp(rgb, size, amount):
    """local contrast of a colour map that has no normal map to give it relief: three sizes of detail"""
    Image, _, F = _pil()
    g = TA.to_l(grey(rgb))
    f = Image.new('F', size, 0.0)
    for r, k in ((1.2, .9), (3.5, .7), (9.0, .5)):
        r = r * max(size) / 512.0
        f = TA.calc(lambda a: a['f'] + (a['x'] - a['b']) / (a['b'] + 40.0) * k, f=f, x=g.convert('F'), b=g.filter(F.GaussianBlur(r)).convert('F'))
    return TA.calc(lambda a: 1.0 + a['min'](a['max'](a['f'] * amount, -.45), .45), f=f)


def paint(hd, part, cap=512, change=None, detail=.34, shade=.62, gain=1.0, colour=1.08, metal=.32, team=1.0, glow=1.0, maps=None, contrast=1.0,
          size=None, plain=None, sharp=.8, his=None, gloss=None, marks=None):
    """the picture of a part: (RGBA picture, does its alpha let the player's colour through).
    change(picture) -> picture: recolours the colour map first; his(picture) -> grey picture: where the player's colour goes besides; maps: other file names or pictures for some of the maps
    gloss: the player's colour gets the light and shade of the picture as it is there (its middle shows the colour itself), what is
    brighter shines white by this share; None: only what is darker than the picture's light shows. marks: a picture (F, about 1)
    the light of that colour is multiplied with"""
    Image, Ch, _ = _pil()
    names = dict(part.maps, **(maps or {}))
    get = lambda k: (names[k] if hasattr(names.get(k), 'size') else hd.find(names[k])) if names.get(k) else None
    im = get('diffuse')
    if im is None:
        raise SystemExit('%s: no picture %s' % (hd.path, names.get('diffuse')))
    im = im.convert('RGBA')
    k = min(1.0, cap / float(max(im.size)))
    size = size or (max(4, int(round(im.size[0] * k))), max(4, int(round(im.size[1] * k))))
    im = fit(im, size)
    his = his(im) if his else None
    if change:
        im = change(im)
    alpha, rgb = im.getchannel('A'), TA.planes(im)
    n, orm = get('normal'), get('orm')
    f = Image.new('F', size, 1.0)
    if orm is not None:
        o = fit(orm.convert('RGBA'), size).split()
        ao, rough, met, mask = [c.convert('F') for c in o]
        low = sorted(o[0].resize((48, 48)).tobytes())
        if low[len(low) // 2] > 40 and shade:                  # a map without shade in it is all black or white
            f = TA.calc(lambda a: 1.0 - shade * (1.0 - a['x'] / 255.0), x=ao)
        if metal:
            f = TA.calc(lambda a: a['f'] * (1.0 + metal * a['m'] / 255.0), f=f, m=met)
    if n is not None and detail:
        r = relief(fit(n.convert('RGBA'), size))
        f = TA.calc(lambda a: a['f'] * (1.0 + a['r'] * detail), f=f, r=r)
    elif sharp:
        f = TA.calc(lambda a: a['f'] * a['r'], f=f, r=crisp(rgb, size, sharp))
    g = grey(rgb)
    rgb = [TA.calc(lambda a: (a['g'] + (a['x'] - a['g']) * colour) * a['f'] * gain, x=c, g=g, f=f) for c in rgb]
    if contrast != 1.0:
        rgb = [TA.calc(lambda a: (a['x'] - 96.0) * contrast + 96.0, x=c) for c in rgb]
    e = get('emissive')
    if e is not None and glow:
        rgb = [TA.calc(lambda a: a['x'] + a['e'] * glow, x=c, e=d) for c, d in zip(rgb, TA.planes(fit(e.convert('RGBA'), size)))]
    through = False
    plain = part.filter == 0 if plain is None else plain
    if his is not None:
        orm = orm or im
        mask = his.convert('F')
    if his is not None or orm is not None and team and plain and sum(o[3].histogram()[60:]) > .004 * size[0] * size[1]:
        # shown = colour * (1 - mask) + mask * light * player, as (colour', alpha) over the player's colour
        w = TA.calc(lambda a: a['m'] / 255.0 * team, m=mask)
        light = TA.calc(lambda a: a['min'](a['max'](a['g'] / 255.0 * 1.25, 0.0), 1.0), g=grey(rgb))
        shine = Image.new('F', size, 0.0)
        if gloss is not None:
            g, sure = TA.to_l(grey(rgb)), TA.to_l(mask).point([255 if i > 150 else 0 for i in range(256)])
            hist, n_ = g.histogram(sure), 0
            mid, half = 128, sum(hist) * .56
            for i, k in enumerate(hist):
                n_ += k
                if n_ > half:
                    mid = max(24, i)
                    break
            l = TA.calc(lambda a: a['g'] / a['mid'] * .98, g=g.convert('F'), mid=Image.new('F', size, float(mid)))
            if marks is not None:
                l = TA.calc(lambda a: a['l'] * a['m'], l=l, m=marks)
            light = TA.calc(lambda a: a['min'](a['max'](a['l'], .10), 1.0), l=l)
            shine = TA.calc(lambda a: a['min'](a['max']((a['l'] - 1.0) * a['k'], 0.0), .45), l=l, k=Image.new('F', size, float(gloss)))
        al = TA.calc(lambda a: a['max'](1.0 - a['w'] * a['l'] * (1.0 - a['s']), .004), w=w, l=light, s=shine)
        rgb = [TA.calc(lambda a: (a['x'] * (1.0 - a['w']) + a['w'] * a['s'] * 245.0) / a['a'], x=c, w=w, a=al, s=shine) for c in rgb]
        alpha = TA.to_l(TA.calc(lambda a: a['x'] * 255.0, x=al))
        through = True
    out = Image.merge('RGBA', [TA.to_l(c) for c in rgb] + [alpha])
    if plain and not through:
        out.putalpha(255)
    return out, through


# --------------------------------------------------------------------------- pictures for parts whose own the game keeps to itself
GOLD = [(0, (34, 16, 6)), (70, (112, 62, 18)), (128, (186, 126, 40)), (185, (236, 190, 88)), (255, (255, 244, 196))]
STEEL = [(0, (18, 22, 30)), (70, (62, 72, 88)), (128, (124, 136, 152)), (185, (184, 194, 206)), (255, (246, 250, 255))]
BRONZE = [(0, (20, 18, 14)), (70, (74, 58, 34)), (128, (132, 104, 60)), (185, (182, 150, 92)), (255, (240, 222, 168))]
BONE = [(0, (40, 30, 24)), (70, (112, 92, 72)), (128, (176, 156, 128)), (185, (216, 202, 176)), (255, (252, 246, 230))]
WOOD = [(0, (20, 12, 8)), (70, (62, 40, 26)), (128, (104, 72, 46)), (185, (146, 108, 72)), (255, (206, 172, 128))]
LEATHER = [(0, (16, 10, 8)), (70, (54, 34, 24)), (128, (94, 60, 40)), (185, (132, 92, 64)), (255, (196, 156, 118))]
CLOTH = [(0, (0, 0, 0)), (255, (255, 255, 255))]


def _welded(geos):
    """points of several meshes joined where they meet: (place of every point per mesh, P, N, neighbours)"""
    at, P, N, near, place = {}, [], [], [], []
    for g in geos:
        ids = []
        for p, n in zip(g.P, g.N):
            k = tuple(round(c * 40) for c in p)
            if k not in at:
                at[k] = len(P)
                P.append(p)
                N.append([0.0, 0.0, 0.0])
                near.append(set())
            i = at[k]
            ids.append(i)
            for c in range(3):
                N[i][c] += n[c]
        for t in g.T:
            a = [ids[i] for i in t]
            for i in a:
                near[i].update(a)
        place.append(ids)
    for i, s in enumerate(near):
        s.discard(i)
    return place, P, [KB.unit(n) for n in N], near


def relief_of(geos, far=.10):
    """how the form itself shades its points: per mesh [(edge light, wide form, hollow 0..1, up)]"""
    place, P, N, near = _welded(geos)
    sub, dot = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2]), KB.dot
    c = []
    for p, n, s in zip(P, N, near):
        q, k = 0.0, 0
        for j in s:
            d = sub(p, P[j])
            l = dot(d, d) ** .5
            if l > 1e-6:
                q += dot(n, d) / l
                k += 1
        c.append(q / k if k else 0.0)
    wide = c
    for _ in range(4):
        wide = [(wide[i] + sum(wide[j] for j in s)) / (1.0 + len(s)) for i, s in enumerate(near)]
    lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
    R = max(dot(sub(hi, lo), sub(hi, lo)) ** .5 * far, 1e-3)
    grid, step = {}, max(1, len(P) // 5000)
    for i in range(0, len(P), step):
        grid.setdefault(tuple(int(v // R) for v in P[i]), []).append(P[i])
    hollow = []
    for p, n in zip(P, N):
        g = tuple(int(v // R) for v in p)
        s = k = 0.0
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    for q in grid.get((g[0] + x, g[1] + y, g[2] + z), ()):
                        d = sub(q, p)
                        l = dot(d, d) ** .5
                        if .02 * R < l < R:
                            w = 1.0 - l / R
                            s += max(0.0, dot(n, d) / l - .12) * w
                            k += w
        hollow.append(s / k if k else 0.0)
    norm = lambda v, low, at=.9: max(sorted(abs(x) for x in v)[min(len(v) - 1, int(len(v) * at))], low)
    a, b, h = norm(c, .22), norm(wide, .20), norm(hollow, .16, .95)     # an even round bar is neither edge nor hollow
    return [[(max(-1.0, min(1.0, c[i] / a)), max(-1.0, min(1.0, wide[i] / b)), min(1.0, hollow[i] / h), N[i][2]) for i in ids] for ids in place]


def bake(geos, stops=STEEL, size=256, seed=1, form=1.0, grain=.10, far=.10, sheen=0.0, tile=None, level=.52, bands=None, team=None):
    """a picture in the parts' own layout, painted from their form: edges light, hollows dark, through the ramp `stops`.
    geos: meshes that wear it together; a mesh may bring its own .stops, .form, .grain and .pattern(u, v, point) -> added light
    (u, v: its .UV0 if it has one); tile: size of the grain in game units; bands: function(point, normal) -> added light;
    team, or a mesh's own .team: function(u, v, point, light 0..1) -> share of the player's colour there;
    -> (picture, does its alpha let the player's colour through)"""
    import vd_clay as C
    Image, _, F = _pil()
    W, H = size if isinstance(size, tuple) else (size, size)
    seen, out, kind, ramps, his = bytearray(W * H), bytearray(W * H), bytearray(W * H), [], bytearray(W * H)
    marks = relief_of(geos, far)
    tile = tile or max(1e-3, max(max(p[k] for g in geos for p in g.P) - min(p[k] for g in geos for p in g.P) for k in range(3)) / 26.0)
    for g, M_ in zip(geos, marks):
        own, form_, grain_ = getattr(g, 'stops', stops), getattr(g, 'form', form), getattr(g, 'grain', grain)
        pattern, first, team_ = getattr(g, 'pattern', None), getattr(g, 'UV0', g.UV), getattr(g, 'team', team)
        if own not in ramps:
            ramps.append(own)
        k_ = ramps.index(own)
        for t in g.T:
            uv = [g.UV[i] for i in t]
            fu, fv = int(min(u for u, _ in uv) // 1), int(min(v for _, v in uv) // 1)
            (ax, ay), (bx, by), (cx, cy) = [((u - fu) * W, (v - fv) * H) for u, v in uv]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-7:
                continue
            q, p = [M_[i] for i in t], [g.P[i] for i in t]
            lv = []
            for (e, w, h, up), pt, i in zip(q, p, t):
                l = level + form_ * (.20 * e + .13 * w - .34 * h + .07 * up)
                if bands:
                    l += bands(pt, g.N[i])
                lv.append(l)
            f0 = [first[i] for i in t] if pattern or team_ else None
            x0, x1 = int(min(ax, bx, cx)) - 1, int(max(ax, bx, cx)) + 2
            for y in range(int(min(ay, by, cy)) - 1, int(max(ay, by, cy)) + 2):
                for x in range(x0, x1):
                    r = ((by - cy) * (x + .5 - cx) + (cx - bx) * (y + .5 - cy)) / den
                    s = ((cy - ay) * (x + .5 - cx) + (ax - cx) * (y + .5 - cy)) / den
                    w = 1.0 - r - s
                    if r < -.02 or s < -.02 or w < -.02:
                        continue
                    i = (y % H) * W + x % W
                    if seen[i] and (r < 0 or s < 0 or w < 0):
                        continue
                    z = [(p[0][k] * r + p[1][k] * s + p[2][k] * w) / tile for k in range(3)]
                    l = lv[0] * r + lv[1] * s + lv[2] * w + grain_ * (C.noise(z[0] + seed, z[1], z[2]) * .6 + C.noise(z[0] * 3.1, z[1] * 3.1 + seed, z[2] * 3.1) * .4 - .5) * 2
                    if f0:
                        at = (f0[0][0] * r + f0[1][0] * s + f0[2][0] * w, f0[0][1] * r + f0[1][1] * s + f0[2][1] * w,
                              [p[0][k] * r + p[1][k] * s + p[2][k] * w for k in range(3)])
                        if pattern:
                            l += pattern(*at)
                        if team_:
                            his[i] = max(0, min(255, int(team_(*at, l) * 255)))
                    seen[i], kind[i] = 1, k_
                    out[i] = max(0, min(255, int(l * 255)))
    lum = Image.frombytes('L', (W, H), bytes(out))
    mask = Image.frombytes('L', (W, H), bytes(255 if v else 0 for v in seen))
    im = TA.ramp(lum, ramps[0] if ramps else stops)
    which = Image.frombytes('L', (W, H), bytes(kind))
    for k, r in enumerate(ramps[1:], 1):
        im.paste(TA.ramp(lum, r), (0, 0), which.point([255 if i == k else 0 for i in range(256)]))
    im = im.convert('RGBA')
    if any(seen):
        im = TA.bleed(im, mask)
    if not any(his):
        return im, False
    # shown = colour * (1 - his) + his * light * player, as (colour', alpha) over the player's colour
    px, back = im.convert('RGB').tobytes(), bytearray(4 * W * H)
    for i in range(W * H):
        m = his[i] / 255.0
        a = 1.0 - m * min(1.0, out[i] / 255.0 * 1.45)
        q = (1.0 - m) / max(a, .004)
        back[4 * i:4 * i + 4] = bytes((min(255, int(px[3 * i] * q)), min(255, int(px[3 * i + 1] * q)), min(255, int(px[3 * i + 2] * q)), max(1, int(a * 255))))
    return Image.frombytes('RGBA', (W, H), bytes(back)), True


def zone(geos, size, f):
    """a grey picture in the parts' layout: f(point, normal) 0..1"""
    Image = _pil()[0]
    W, H = size if isinstance(size, tuple) else (size, size)
    seen, out = bytearray(W * H), bytearray(W * H)
    for g in geos:
        v = [max(0.0, min(1.0, f(p, n))) * 255 for p, n in zip(g.P, g.N)]
        for t in g.T:
            uv = [g.UV[i] for i in t]
            fu, fv = int(min(u for u, _ in uv) // 1), int(min(v_ for _, v_ in uv) // 1)
            (ax, ay), (bx, by), (cx, cy) = [((u - fu) * W, (v_ - fv) * H) for u, v_ in uv]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-7:
                continue
            a, b, c = [v[i] for i in t]
            for y in range(int(min(ay, by, cy)) - 1, int(max(ay, by, cy)) + 2):
                for x in range(int(min(ax, bx, cx)) - 1, int(max(ax, bx, cx)) + 2):
                    r = ((by - cy) * (x + .5 - cx) + (cx - bx) * (y + .5 - cy)) / den
                    s = ((cy - ay) * (x + .5 - cx) + (ax - cx) * (y + .5 - cy)) / den
                    w = 1.0 - r - s
                    if r < -.04 or s < -.04 or w < -.04:
                        continue
                    i = (y % H) * W + x % W
                    if seen[i] and (r < 0 or s < 0 or w < 0):
                        continue
                    seen[i], out[i] = 1, max(0, min(255, int(a * r + b * s + c * w)))
    im = Image.frombytes('L', (W, H), bytes(out))
    return TA.bleed(im.convert('RGBA'), Image.frombytes('L', (W, H), bytes(255 if v else 0 for v in seen))).convert('L') if any(seen) else im


def coat(geos, zones, level=(4, 60), boxes=(), detail=1.0):
    """change= for Body.wear: a hide painted anew from the light and dark of its picture. zones: [(ramp, None), (ramp, f)...]: each
    next ramp lies over the ones before where f(point, normal) is 1; level: the shares (percent) of the darkest and lightest
    pixels that become black and white; boxes: ((u0, u1, v0, v1), ramp) parts of the picture with a ramp of their own"""
    def change(im):
        Image, Ch, F = _pil()
        g = im.convert('L')
        used = zone(geos, im.size, lambda p, n: 1.0)
        flat = sorted(v for v, u in zip(g.tobytes(), used.tobytes()) if u) or [0, 255]
        lo, hi = flat[int(len(flat) * level[0] / 100.0)], flat[min(len(flat) - 1, int(len(flat) * (100 - level[1] * .1) / 100.0))]
        l = g.point([max(0, min(255, int((i - lo) * 255.0 / max(1, hi - lo)))) for i in range(256)])
        if detail != 1.0:
            wide = l.filter(F.GaussianBlur(im.size[0] / 14.0))
            l = TA.to_l(TA.calc(lambda a: a['w'] + (a['l'] - a['w']) * detail, w=wide.convert('F'), l=l.convert('F')))
        out = TA.ramp(l, zones[0][0]).convert('RGB')
        for r, f in zones[1:]:
            out.paste(TA.ramp(l, r).convert('RGB'), (0, 0), zone(geos, im.size, f))
        for (u0, u1, v0, v1), r in boxes:
            q = (int(u0 * im.size[0]), int(v0 * im.size[1]), int(u1 * im.size[0]), int(v1 * im.size[1]))
            out.paste(TA.ramp(l.crop(q), r).convert('RGB'), q[:2])
        out = out.convert('RGBA')
        out.putalpha(im.getchannel('A'))
        return out
    return change


def cloth(geos, size=256, dark=.30, **kw):
    """bake() for cloth in the player's colour: (picture, True)"""
    Image = _pil()[0]
    im, _ = bake(geos, CLOTH, size, **dict(dict(level=.62, grain=.06), **kw))
    l = im.convert('L').point([int(min(255, 255 * dark + i * (1 - dark) * 1.12)) for i in range(256)])
    return Image.merge('RGBA', (Image.new('L', im.size, 0),) * 3 + (l.point([max(1, 255 - i) for i in range(256)]),)), True


# --------------------------------------------------------------------------- armour out of a body
def shell(g, keep, off=.8, smooth=6, round_=0, uv=None):
    """a plate that lies over the part of a body where keep(point, normal) holds: its skin smoothed `smooth` times and set `off`
    outside of it. uv(point) -> (u, v) for a picture of its own (else the body's)"""
    out = g.copy()
    out.T = [t for t in g.T if all(keep(g.P[i], g.N[i]) for i in t)]
    out = KB.tidy(out)
    (ids,), P, N, near = _welded([out])
    Q = list(P)
    count = {}
    for t in out.T:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((ids[t[a]], ids[t[b]])))
            count[k] = count.get(k, 0) + 1
    rim = {i for k, n in count.items() if n == 1 for i in k}
    for _ in range(smooth):
        Q = [q if i in rim and not round_ else tuple((q[k] + sum(Q[j][k] for j in s) / float(len(s))) / 2 for k in range(3)) if s else q
             for i, (q, s) in enumerate(zip(Q, near))]
    out_ = []
    for p, q, n in zip(P, Q, N):                                # never below the skin
        d = KB.dot(tuple(a - b for a, b in zip(q, p)), n)
        out_.append(tuple(q[k] + n[k] * (off + max(0.0, -d)) for k in range(3)))
    out.P = [out_[i] for i in ids]
    if uv:
        out.UV = [uv(P[i]) for i in ids]
    import forge
    out = forge.shade(out, 75)
    out.geoa = getattr(g, 'geoa', None)
    return out


def cut(g, boxes, keep=False):
    """g without (or with only) the triangles whose middle lies in one of the boxes (u0, u1, v0, v1) of its picture"""
    def inside(t):
        u, v = sum(g.UV[i][0] for i in t) / 3 % 1.0, sum(g.UV[i][1] for i in t) / 3 % 1.0
        return any(a <= u <= b and c <= v <= d for a, b, c, d in boxes)
    return KB.pick(g, lambda c, t: inside(t) == keep)


def filled(g, most=40, sink=0.0, skin=None):
    """g with its holes of up to `most` points closed. skin (u, v, r): the place of the picture for a hole whose rim lies scattered over
    the picture (else the patch would show all that lies between)"""
    (ids,), P, N, _ = _welded([g])
    first = {}
    for i, k in enumerate(ids):
        first.setdefault(k, i)
    count = {}
    for t in g.T:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            count.setdefault(tuple(sorted((ids[t[a]], ids[t[b]]))), []).append((ids[t[a]], ids[t[b]]))
    nxt = {v[0][0]: v[0][1] for k, v in count.items() if len(v) == 1 and k[0] != k[1]}
    out = g.copy()
    while nxt:
        a = next(iter(nxt))
        line = [a]
        while line[-1] in nxt and len(line) < 4000:
            line.append(nxt.pop(line[-1]))
        if line[-1] != a or not 3 <= len(line) - 1 <= most:
            continue
        line = [first[i] for i in line[:-1]]
        n = KB.unit(tuple(sum(g.N[i][k] for i in line) for k in range(3)))
        mid = tuple(sum(g.P[i][k] for i in line) / len(line) - n[k] * sink for k in range(3))
        W = {}
        for i in line:
            for b, w in g.W[i].items():
                W[b] = W.get(b, 0.0) + w / len(line)
        us, vs = [g.UV[i][0] for i in line], [g.UV[i][1] for i in line]
        if skin and max(max(us) - min(us), max(vs) - min(vs)) > .16:
            a = KB.unit(KB.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)))
            b = KB.cross(n, a)
            far = max(sum((x - y) ** 2 for x, y in zip(g.P[i], mid)) ** .5 for i in line)
            own = []
            for i in line:
                q = tuple(x - y for x, y in zip(g.P[i], mid))
                own.append(len(out.P))
                out.P, out.N, out.W = out.P + [g.P[i]], out.N + [g.N[i]], out.W + [dict(g.W[i])]
                out.UV = out.UV + [(skin[0] + skin[2] * KB.dot(q, a) / far, skin[1] + skin[2] * KB.dot(q, b) / far)]
            c = len(out.P)
            out.P, out.N, out.W, out.UV = out.P + [mid], out.N + [n], out.W + [W], out.UV + [skin[:2]]
            out.T = out.T + [(own[(j + 1) % len(own)], own[j], c) for j in range(len(own))]
            continue
        c = len(out.P)
        out.P, out.N = out.P + [mid], out.N + [n]
        out.UV = out.UV + [tuple(sum(g.UV[i][k] for i in line) / len(line) for k in range(2))]
        out.W = out.W + [W]
        out.T = out.T + [(line[(j + 1) % len(line)], line[j], c) for j in range(len(line))]
    return out


def carried(*geos):
    """function(point) -> what carries the nearest point of these meshes"""
    cells, size = {}, 14.0
    for g in geos:
        for p, w in zip(g.P, g.W):
            cells.setdefault(tuple(int(c // size) for c in p), []).append((p, w))
    def at(p):
        c, r = tuple(int(x // size) for x in p), 0
        while r < 60:
            best = [(sum((a - b) ** 2 for a, b in zip(q, p)), k) for k, (q, _) in enumerate(near_(c, r))]
            if best:
                d, k = min(best)
                if d <= (r * size) ** 2 or r > 8:
                    return dict(near_(c, r)[k][1])
            r += 1
    memo = {}
    def near_(c, r):
        if (c, r) not in memo:
            memo[c, r] = [q for x in range(c[0] - r, c[0] + r + 1) for y in range(c[1] - r, c[1] + r + 1) for z in range(c[2] - r, c[2] + r + 1)
                          for q in cells.get((x, y, z), ())]
        return memo[c, r]
    return at


def rim_of(g, W=None):
    """the open edges of a mesh as closed lines of points: [[(point, weights)]], longest first (to lay a hem round a plate)"""
    (ids,), P, N, _ = _welded([g])
    w = {}
    for i, q in zip(ids, g.W):
        w.setdefault(i, q)
    count = {}
    for t in g.T:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            count.setdefault(tuple(sorted((ids[t[a]], ids[t[b]]))), []).append((ids[t[a]], ids[t[b]]))
    nxt = {}
    for k, v in count.items():
        if len(v) == 1 and k[0] != k[1]:
            nxt.setdefault(v[0][0], []).append(v[0][1])
    lines = []
    while nxt:
        a = next(iter(nxt))
        line = [a]
        while line[-1] in nxt:
            b = nxt[line[-1]].pop()
            if not nxt[line[-1]]:
                del nxt[line[-1]]
            if b == line[0]:
                break
            line.append(b)
        if len(line) > 5:
            lines.append([(P[i], w[i]) for i in line])
    size = lambda l: sum(sum((a - b) ** 2 for a, b in zip(p[0], q[0])) ** .5 for p, q in zip(l, l[1:]))
    return sorted(lines, key=size, reverse=True)


def near(point, r, k=6.0):
    """care= of rf_lod.lighter: k times the care within r of a point (a face), going down to 1 at twice that"""
    share = lambda p: max(0.0, min(1.0, 2.0 - math.dist(p, point) / r))
    care = lambda p: 1.0 + (k - 1.0) * share(p)
    care.share = share
    return care


def single(g):
    """g without the triangles that lie on the same three places as an earlier one and look the same way: files with several
    dresses for one body have them all in one place"""
    seen, T = set(), []
    for t in g.T:
        q = [tuple(round(c * 50) for c in g.P[i]) for i in t]
        r = q.index(min(q))
        k = tuple(q[r:] + q[:r])
        if len(set(q)) == 3 and k not in seen:
            seen.add(k)
            T.append(t)
    if len(T) == len(g.T):
        return g
    h = g.copy()
    h.T = T
    return KB.tidy(h)


def repeating(base, own, least=.002):
    """sets the wrap flags of a kitbash.Base's own pictures: 1 where a mesh runs over the left or right edge of its picture, 2 over
    the upper or lower one. Without them the game smears the last line of points over all that lies outside (a wall of tiles
    shows one tile, a mirrored arm one streak); the Reforged files say it in flags of their own, which nobody reads here"""
    for g in base.parts:
        us, vs = [u for u, _ in g.UV], [v for _, v in g.UV]
        need = (1 if min(us) < -least or max(us) > 1 + least else 0) | (2 if min(vs) < -least or max(vs) > 1 + least else 0)
        if not need:
            continue
        rec = base.mats[g.mat]
        n, q = struct.unpack_from('<I', rec, 16)[0], 20
        for _ in range(n):
            size, _, _, t = struct.unpack_from('<4I', rec, q)
            if base.tex[t][1] in own:
                base.wrap[t] = base.wrap.get(t, 0) | need
            q += size


# --------------------------------------------------------------------------- building
class Body(object):
    """a classic model on the skeleton of `hd` (or on other version 800 bytes)"""

    def __init__(self, hd, folder, name, base=None, share=1):
        self.hd, self.k, self.share = hd, KB.Base(base or hd.base), share
        self.folder, self.name, self.own, self.mats, self.pics, self.after = folder, name, {}, {}, {}, []
        self.sky, self.care = None, None                        # sky: options of skylight(), which finish() calls; care: see rf_lod

    def path(self, tag):
        return '%s%s_%s.blp' % (self.folder, self.name, tag)

    def holed(self, tag):
        """is the picture `tag` drawn cut out? Not one whose alpha shows the player's colour, nor one without any"""
        return not self.pics[tag][1] and self.own[self.path(tag)].getchannel('A').getextrema()[0] < 128

    def picture(self, tag, im):
        """an own picture of the model; returns its number"""
        path = self.path(tag)
        assert path not in self.own or self.own[path] is im, path
        assert all(x & (x - 1) == 0 for x in im.size), (path, im.size)      # the game takes only powers of two
        self.own[path] = im
        return self.k.texture(path)

    def material(self, tag, im=None, through=False, filter_=0, flags=0):
        """the material that shows the picture `tag` so; im: the picture, once"""
        if tag not in self.pics:
            self.pics[tag] = (self.picture(tag, im), through)
        t, through = self.pics[tag]
        key = (tag, filter_, flags)
        if key not in self.mats:
            lays = [(0, flags & TWO_SIDED, self.k.texture('', PLAYER)), (2, flags, t)] if through else [(filter_, flags, t)]
            self.mats[key] = self.k.material(*lays)
        return self.mats[key]

    def wear(self, part, tag, picture=None, geo=None, flags=None, filter_=None, tris=None, cut=False, **kw):
        """a part of the model under the picture `tag`: painted from its own maps, unless given (picture, through); tris: about how
        many triangles it may keep, a share of them if below 1 (default: Body.share); cut: fins and spines whose ragged rim is cut
        into the picture: into the mesh with it, for the player's colour takes the alpha (the hem of a cloak looks better whole)"""
        p = part if isinstance(part, Part) else self.hd.part(part)
        g = geo or p.geo
        tris = tris or self.share
        hd = kw.pop('hd', self.hd)
        f = p.filter if filter_ is None else filter_
        holes = cut and hd.find(p.maps['diffuse']).convert('RGBA').getchannel('A')
        if f == 1 and tag not in self.pics and not picture and opaque(hd, p):
            f = 0                                               # cut out by nothing: drawn plain, which can show the player's colour
        if tag not in self.pics:
            im, through = picture or paint(hd, p, plain=f == 0, **kw)
            self.pics[tag] = (self.picture(tag, im), through)
        most = int(tris if tris > 1 else max(120, len(g.T) * tris))
        if holes and not self.holed(tag) and hollow(g, holes) > .004:
            n, path = len(g.T), self.path(tag)
            self.own[path] = healed(self.own[path], g, holes)
            g = carved(g, holes)
            most = min(int(most * 1.5) + 100, most + (len(g.T) - n) // 3) if len(g.T) > n else most
        if most < len(g.T):
            import rf_lod
            g = rf_lod.lighter(g, most, care=self.care)
        self.k.add(g, self.material(tag, None, False, f, p.flags & (TWO_SIDED | 1) if flags is None else flags), getattr(g, 'geoa', None))
        return g

    def add(self, g, tag, flags=0, filter_=0, geoa=None):
        """new geometry under a picture the model has already (or that material() was given)"""
        self.k.add(g, self.material(tag, None, False, filter_, flags), geoa)
        return g

    def keep(self, i):
        """a part under the material the file gives it (the light at a hero's feet)"""
        g = self.hd.m.geos[i]
        g.geoa = i
        self.k.add(g, g.mat, i)

    def sway(self, name, on, line, n, deg, ms, axis=(0, 0, 1), lag=.75, phase=0.0):
        """bones along a thing that waves by itself: function(point) -> what carries it, by its place along `line`"""
        if ms not in self.k.loops:
            self.k.loops.append(ms)
        seq, last, bones, a = self.k.loops.index(ms), on, [], KB.unit(axis)
        for i in range(n):
            p = line[min(len(line) - 1, int(round(i * (len(line) - 1) / float(n))))]
            keys = []
            for s in range(13):
                t = math.radians(deg * (.6 + .5 * i)) * math.sin(2 * math.pi * s / 12.0 + phase - lag * i) / 2
                keys.append((ms * s // 12, tuple(c * math.sin(t) for c in a) + (math.cos(t),)))
            last = self.k.bone('%s%d' % (name, i), last, p, KB.track(b'KGRT', keys, 1, seq))
            bones.append(last)
        acc = [0.0]
        for p, q in zip(line, line[1:]):
            acc.append(acc[-1] + math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q))))
        def at(p):
            i = min(range(len(line)), key=lambda i: sum((x - y) ** 2 for x, y in zip(p, line[i])))
            f = acc[i] / acc[-1] * n - .5
            if f <= 0:
                return {bones[0]: 1.0} if f > -.25 else {on: .5, bones[0]: .5}
            j = min(n - 1, int(f))
            w = min(1.0, f - j)
            return {bones[j]: 1 - w, bones[j + 1]: w} if j + 1 < n and w > .02 else {bones[j]: 1.0}
        return at

    def halo(self, r, z=6.0, bone=0):
        """the light of a hero's colour at his feet, like the game's own heroes have it"""
        g = KB.Geo()
        g.P = [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
        g.N, g.UV, g.T = [(0.0, 0.0, 1.0)] * 4, [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)], [(0, 1, 2), (0, 2, 3)]
        g.W, g.lod, g.mat = [{bone: 1.0}] * 4, 0, 0
        self.k.add(g, self.k.material((3, 1, self.k.texture('', 2))))

    def skylight(self, amount=.62, up=.10, ground=0.0, n=40, size=150, open_=.80, less=None, **_):
        """the shade the parts of the body throw on each other laid into its pictures (rf_shade); less: {tag: amount} for some"""
        import rf_shade
        tags, eyes, parts = {m: k[0] for k, m in self.mats.items()}, set(getattr(self, 'eyes', ())), self.k.parts
        fil = {m: k[1] for k, m in self.mats.items()}
        blind = [i for i, g in enumerate(parts) if g.mat not in tags or g.geoa in eyes or fil[g.mat] > 1]
        light = rf_shade.sky(parts, blind, n, size, ground)
        for tag, (t, through) in self.pics.items():
            mine = [i for i, g in enumerate(parts) if tags.get(g.mat) == tag]
            path = self.k.tex[t][1]
            k = (less or {}).get(tag, amount)
            if mine and k and path in self.own:
                self.own[path] = rf_shade.into(self.own[path], [parts[i] for i in mine], [light[i] for i in mine], through, k, up, open_, self.care and self.care.share)

    def finish(self, decay=('Decay Flesh', 'Decay Bone'), slots=6, info=None):
        """(model bytes, {path: BLP bytes})"""
        if getattr(self.hd, 'apart', None):
            raise SystemExit('%s: parts %s of %s are neither worn nor left out' % (self.name, sorted(self.hd.apart), os.path.basename(self.hd.path)))
        if self.sky is not None:
            self.skylight(**self.sky)
        repeating(self.k, self.own)
        d = M.retime(fallen(self.k.write(slots, info)), decay)
        for step in self.after:
            d = step(d)
        first = next(iter(self.own))
        use, new = VA.used_textures(d), {}
        rid = VA.replaceable_ids(d)
        for i, t in enumerate(VA.textures(d)):
            if t in self.own or rid[i]:
                continue
            if i not in use:
                new[i] = first
            elif t.lower().endswith(VA.TEX_EXT) or ':' in t or not VA._stock(t):
                new[i] = VA._classic_for(t if ':' in t else 'x:' + t)
            elif '/' in t:
                new[i] = t.replace('/', '\\')
        d = VA.set_texture_paths(d, new)
        return d, {p: VA.blp_encode(im) for p, im in self.own.items()}


def without(data, drop):
    """a version 800 model without the sequences for which drop(name) holds"""
    chunks = list(M._chunks(data))
    seqs = dict(chunks)[b'SEQS']
    recs = [seqs[i:i + 132] for i in range(0, len(seqs), 132)]
    keep = [i for i, r in enumerate(recs) if not drop(r[:80].split(b'\0')[0].decode('latin1'))]
    out = b'MDLX'
    for tag, body in chunks:
        if tag == b'SEQS':
            body = b''.join(recs[i] for i in keep)
        elif tag == b'GEOS':
            nb = b''
            for g in M._parse_geosets(body, 800):
                n = struct.unpack_from('<I', g['ext'], 28)[0]
                if n == len(recs):
                    e = g['ext']
                    g['ext'] = e[:28] + struct.pack('<I', len(keep)) + b''.join(e[32 + 28 * i:60 + 28 * i] for i in keep)
                nb += M._build_geoset(g, None)
            body = nb
        out += M._chunk(tag, body)
    return out


def fallen(data, much=.05):
    """a version 800 model whose corpse lies the way it fell. Two faults of the map's files: the last frame of Death can hold the
    first pose of the sequence behind it (the dead Engineer stood up again), and a Decay can begin in a pose of its own (the
    Webspinner's had none for most bones). The first ends one key earlier, the second goes: mdxdown.retime adds one that holds"""
    seqs = sequences(data)
    low = [n.lower() for n, _, _ in seqs]
    death = [i for i, n in enumerate(low) if n.startswith('death') and 'swim' not in n and 'alternate' not in n]
    if not death:
        return data
    m, k = KB.load(data), death[0]
    name, s, e = seqs[k]
    some = [(p, w) for g in m.geos for p, w in list(zip(g.P, g.W))[::max(1, len(g.P) // 40)]]

    def at(seq, t):
        a, b = next(q for q in seqs if q[0] == seq)[1:]
        m.seqs = [(seq, a, b)]
        B, out = KB.pose(m, seq, (t - a) / float(b - a)), []
        for p, w in some:
            q = [(KB.apply(B[i], p), c) for i, c in w.items() if i in B]
            n = sum(c for _, c in q) or 1.0
            out.append([sum(x[j] * c for x, c in q) / n for j in range(3)] if q else p)
        return out
    far = lambda a, b: sum(math.dist(p, q) for p, q in zip(a, b)) / len(a)
    up = [p for p, _ in some]
    high = max(max(p[j] for p in up) - min(p[j] for p in up) for j in range(3))
    end = at(name, e)
    if e - s > 200 and far(end, at(name, e - 34)) > max(much * high, 4 * far(at(name, e - 34), at(name, e - 68))):
        e = max(t[0] for n in m.nodes.values() for tr in n['tracks'].values() if tr[0] < 0 for t in tr[2] if s <= t[0] < e)
        end = at(name, e)
        out = b'MDLX'
        for tag, body in M._chunks(data):
            if tag == b'SEQS':
                body = body[:132 * k + 84] + struct.pack('<I', e) + body[132 * k + 88:]
            out += M._chunk(tag, body)
        data = out
    decay = [i for i, n in enumerate(low) if n.startswith('decay') and 'swim' not in n and 'alternate' not in n]
    if decay and far(end, at(seqs[decay[0]][0], seqs[decay[0]][1])) > much * high:
        gone = {seqs[i][0] for i in decay}
        data = without(data, lambda n: n in gone)
    return data


def pruned(data, attach=None, move=None):
    """a version 800 model without the bones nothing hangs on. attach(name) -> does this attachment stay? move: {attachment or
    camera-free node: (name of its new parent, pivot)}"""
    ch = dict(M._chunks(data))
    move = move or {}
    nodes, ids = {}, {}
    for t in M.NODE_CHUNKS:
        for o in M._node_offsets(t, ch[t]) if t in ch else ():
            name = ch[t][o + 4:o + 84].split(b'\0')[0].decode('latin1')
            i, par = struct.unpack_from('<ii', ch[t], o + 84)
            nodes[i] = [t, name, par]
            ids.setdefault(name, i)
    pivot = [ch[b'PIVT'][i:i + 12] for i in range(0, len(ch[b'PIVT']), 12)]
    for i, n in nodes.items():
        if n[1] in move:
            n[2] = ids[move[n[1]][0]]
            pivot[i] = struct.pack('<3f', *move[n[1]][1])
    gone = {i for i, (t, name, par) in nodes.items() if t == b'ATCH' and attach and not attach(name)}
    used = {b for g in M._parse_geosets(ch[b'GEOS'], 800) for b in M._mats(g)}
    used |= {i for i, (t, _, _) in nodes.items() if t not in (b'BONE', b'HELP') and i not in gone}
    keep = set()
    for i in used:
        while i in nodes and i not in keep:
            keep.add(i)
            i = nodes[i][2]
    order = sorted(keep, key=lambda i: (nodes[i][0] != b'BONE', i))
    new = {old: k for k, old in enumerate(order)}
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag in M.NODE_CHUNKS:
            offs = M._node_offsets(tag, body)
            lead = 4 if tag in (b'LITE', b'ATCH', b'PREM', b'PRE2', b'RIBB') else 0
            ends, nb = [o - lead for o in offs[1:]] + [len(body)], b''
            for o, e in zip(offs, ends):
                i = struct.unpack_from('<i', body, o + 84)[0]
                if i in keep:
                    b = bytearray(body[o - lead:e])
                    struct.pack_into('<ii', b, lead + 84, new[i], new.get(nodes[i][2], -1))
                    nb += bytes(b)
            if not nb:
                continue
            body = nb
        elif tag == b'PIVT':
            body = b''.join(pivot[i] for i in order)
        elif tag == b'GEOS':
            nb = b''
            for g in M._parse_geosets(body, 800):
                mats = [new[b] for b in M._mats(g)]
                g['parts'][b'MATS'] = (len(mats), struct.pack('<%dI' % len(mats), *mats))
                nb += M._build_geoset(g, None)
            body = nb
        out += M._chunk(tag, body)
    return out


def sequences(data):
    s = dict(M._chunks(data))[b'SEQS']
    return [(s[i:i + 80].split(b'\0')[0].decode('latin1'),) + struct.unpack_from('<II', s, i + 80) for i in range(0, len(s), 132)]


def renamed(data, names):
    """sequences under other names: {old: new}"""
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'SEQS':
            b = bytearray(body)
            for i in range(0, len(b), 132):
                n = bytes(b[i:i + 80]).split(b'\0')[0].decode('latin1')
                if n in names:
                    b[i:i + 80] = names[n].encode('latin1').ljust(80, b'\0')
            body = bytes(b)
        out += M._chunk(tag, body)
    return out


def fitted(data, eye=None, box=None, events=()):
    """gives a version 800 model what the game asks of a unit and this one lacks:
    eye     (node, place in the rest pose, how many units are seen from the lower to the upper edge, yaw, pitch[, degrees]):
            the camera of its portrait, which goes with the node through the quiet sequences
    box     (x, y, z, x, y, z): where a click finds it
    events  ((event, sequence, milliseconds after its start), ...): the sounds of its sequences"""
    ch = list(M._chunks(data))
    at = {t: i for i, (t, _) in enumerate(ch)}
    body = {t: b for t, b in ch}
    m, piv = KB.load(data), body[b'PIVT']

    def node(name, flags):
        i = len(piv) // 12
        return struct.pack('<I', 96) + name.encode('latin1').ljust(80, b'\0') + struct.pack('<iiI', i, -1, flags)
    if eye:
        name, p, high, yaw, pitch = eye[:5]
        deg = eye[5] if len(eye) > 5 else 34.0
        i, far = m.byname[name]['id'], high / 2.0 / math.tan(math.radians(deg) / 2)
        a, c = math.radians(yaw), math.radians(pitch)
        way = (math.cos(a) * math.cos(c) * far, math.sin(a) * math.cos(c) * far, math.sin(c) * far)

        def world(j, t, s, e):
            n = m.nodes[j]
            l = KB.local(n, t, s, e)
            return KB.mul(world(n['parent'], t, s, e), l) if n['parent'] in m.nodes else l
        keys, quiet = [], []
        for n, s, e in sorted((q for q in m.seqs if q[0].lower().startswith(('stand', 'portrait'))), key=lambda q: q[1]):
            k = max(2, min(9, 1 + int(e - s) // 300))
            now = [(int(s + (e - s) * j / k), KB.apply(world(i, s + (e - s) * j / float(k), s, e), p)) for j in range(k + 1)]
            keys += now
            if n.lower() in ('stand', 'stand 1', 'stand - 1', 'stand -1', 'portrait'):
                quiet += now
        mid = tuple(sum(q[x] for _, q in quiet) / len(quiet) for x in range(3))
        tr = b''.join(KB.track(tag, [(t, tuple(.8 * (q[x] - mid[x]) for x in range(3))) for t, q in keys], 1, -1) for tag in (b'KCTR', b'KTTR'))
        cam = b'Camera01'.ljust(80, b'\0') + struct.pack('<3f', *(x + y for x, y in zip(mid, way))) + struct.pack('<3f', math.radians(deg), 4000.0, 4.0) + struct.pack('<3f', *mid) + tr
        body[b'CAMS'] = struct.pack('<I', 4 + len(cam)) + cam
    for name, seq, late in events:
        s = next(q[1] for q in m.seqs if q[0].lower() == seq.lower())
        body[b'EVTS'] = body.get(b'EVTS', b'') + node(name, 0x400) + b'KEVT' + struct.pack('<IiI', 1, -1, int(s) + late)
        piv += struct.pack('<3f', 0, 0, 0)
    if box:
        body[b'CLID'] = body.get(b'CLID', b'') + node('Collision', 0x2000) + struct.pack('<I6f', 0, *box)
        piv += struct.pack('<3f', 0, 0, 0)
    body[b'PIVT'] = piv
    order = [t for t, _ in ch] + [t for t in (b'EVTS', b'CAMS', b'CLID') if t in body and t not in at]
    return b'MDLX' + b''.join(M._chunk(t, body[t]) for t in order)
