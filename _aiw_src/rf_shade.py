"""How much of the sky every place of a model sees (2026-12-26): the classic game lights a surface by its slope alone, so that the
inside of a cloak is as bright as its outside and a tower stands on its hall like a sticker. Reforged shades such places while it
draws; here they are found once and laid into the model:

  sky(geos)            per mesh and point 0 (shut in) .. 1 (open), seen from many directions through a picture of depths
  into(im, geos, ...)  that light laid into a picture worn by meshes that share it (rf_kit.Body: beings)
  veil(geos, ...)      the same for the walls of a house, whose tiles are used many times (rf_house): finer meshes and the darkness
                       of each of their points. laid() puts it over them as a layer of its own: a second layout of the points
                       that shows a place of ramp(), a picture that goes from clear to dark"""
import array
import math
import struct

import kitbash as KB
import mdxdown as M

GROUND = .42                    # what the ground throws back of the light of the sky


def _ways(n):
    """directions spread evenly over the sphere: [(x, y, z)]"""
    out, g = [], math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - (2 * i + 1) / float(n)
        r = math.sqrt(1 - z * z)
        out.append((r * math.cos(g * i), r * math.sin(g * i), z))
    return out


def _depths(P, T, d, size, c, R):
    """the picture of depths of triangles seen along d: (list of size x size, a, b, scale)"""
    a = KB.unit(KB.cross(d, (0.0, 0.0, 1.0) if abs(d[2]) < .9 else (1.0, 0.0, 0.0)))
    b = KB.cross(d, a)
    k = size / (2.0 * R)
    ax, ay, az, bx, by, bz = a[0] * k, a[1] * k, a[2] * k, b[0] * k, b[1] * k, b[2] * k
    dx, dy, dz, half = d[0], d[1], d[2], size / 2.0
    X, Y, D = [], [], []
    for x, y, z in P:
        x, y, z = x - c[0], y - c[1], z - c[2]
        X.append(x * ax + y * ay + z * az + half)
        Y.append(x * bx + y * by + z * bz + half)
        D.append(x * dx + y * dy + z * dz)
    low = -1e9
    buf = [low] * (size * size)
    for i, j, l in T:
        x0, x1, x2, y0, y1, y2 = X[i], X[j], X[l], Y[i], Y[j], Y[l]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if -1e-9 < den < 1e-9:
            continue
        d0, d1, d2 = D[i], D[j], D[l]
        u0, u1 = int(min(x0, x1, x2) + .5), int(max(x0, x1, x2) + .5)
        v0, v1 = int(min(y0, y1, y2) + .5), int(max(y0, y1, y2) + .5)
        if u1 <= u0 or v1 <= v0:                            # smaller than a point of the picture
            u, v = int((x0 + x1 + x2) / 3.0), int((y0 + y1 + y2) / 3.0)
            if 0 <= u < size and 0 <= v < size and abs(den) > .3:
                q, e = v * size + u, (d0 + d1 + d2) / 3.0
                if e > buf[q]:
                    buf[q] = e
            continue
        ra, rb, sa, sb = (y1 - y2) / den, (x2 - x1) / den, (y2 - y0) / den, (x0 - x2) / den
        for v in range(max(0, v0), min(size, v1)):
            r = ra * (max(0, u0) + .5 - x2) + rb * (v + .5 - y2)
            s = sa * (max(0, u0) + .5 - x2) + sb * (v + .5 - y2)
            q = v * size
            for u in range(max(0, u0), min(size, u1)):
                if r >= -.001 and s >= -.001 and r + s <= 1.001:
                    e = d0 * r + d1 * s + d2 * (1 - r - s)
                    if e > buf[q + u]:
                        buf[q + u] = e
                r += ra
                s += sa
    return buf, (ax, ay, az), (bx, by, bz), half


def sky(geos, blind=(), n=40, size=150, ground=0.0, reach=0.0, soft=2):
    """[[light 0..1 per point] per mesh of geos]. blind: numbers of meshes that throw no shade (they are not always there, or one
    sees through them); ground: its height, None for a being in the air; soft: how often a point takes over some of what its
    neighbours see"""
    P, T, at = [], [], []
    for k, g in enumerate(geos):
        at.append(len(P))
        P += [tuple(p) for p in g.P]
        if k not in blind:
            T += [(a + at[-1], b + at[-1], c + at[-1]) for a, b, c in g.T]
    if not T:
        return [[1.0] * len(g.P) for g in geos]
    N = [KB.unit(v) if KB.dot(v, v) > 1e-9 else (0.0, 0.0, 1.0) for g in geos for v in g.N]
    seen = {i for t in T for i in t}
    lo, hi = [min(P[i][k] for i in seen) for k in range(3)], [max(P[i][k] for i in seen) for k in range(3)]
    c = tuple((a + b) / 2 for a, b in zip(lo, hi))
    R = math.dist(lo, hi) / 2 * 1.02 + 1e-3
    cell = 2 * R / size
    got, all_ = [0.0] * len(P), [1e-9] * len(P)
    for d in _ways(n):
        low = ground is not None and d[2] < 0
        buf, a, b, half = _depths(P, T, d, size, c, R)
        light = .25 + .75 * (d[2] * .5 + .5)
        back = GROUND if low else 1.0
        for i, (p, m) in enumerate(zip(P, N)):
            k = m[0] * d[0] + m[1] * d[1] + m[2] * d[2]
            if k <= .04:
                continue
            w = k * light
            all_[i] += w
            x, y, z = p[0] + m[0] * cell - c[0], p[1] + m[1] * cell - c[1], p[2] + m[2] * cell - c[2]
            u, v = int(x * a[0] + y * a[1] + z * a[2] + half), int(x * b[0] + y * b[1] + z * b[2] + half)
            if 0 <= u < size and 0 <= v < size and x * d[0] + y * d[1] + z * d[2] + cell * .6 < buf[v * size + u]:
                continue
            got[i] += w * back
    out = [g / a for g, a in zip(got, all_)]
    key, near = {}, []                                      # points at one place see the same; then a little smoother
    ids = []
    for p, m in zip(P, N):
        k = tuple(round(x * 40) for x in p) + tuple(round(x * 1.4) for x in m)
        if k not in key:
            key[k] = len(near)
            near.append([0.0, 0])
        ids.append(key[k])
    for i, o in zip(ids, out):
        near[i][0] += o
        near[i][1] += 1
    val = [a / b for a, b in near]
    round_ = [set() for _ in val]
    for k, g in enumerate(geos):
        for t in g.T:
            q = [ids[i + at[k]] for i in t]
            for i in q:
                round_[i].update(q)
    for _ in range(soft):
        val = [(val[i] * 2 + sum(val[j] for j in s if j != i)) / (2.0 + len(s) - (i in s)) for i, s in enumerate(round_)]
    out = [val[i] for i in ids]
    return [out[a:a + len(g.P)] for a, g in zip(at, geos)]


class Open(object):
    """what stands in the light of the sky, asked for any place"""

    def __init__(self, geos, n=40, size=240, ground=0.0):
        P, T = [], []
        for g in geos:
            T += [(a + len(P), b + len(P), c + len(P)) for a, b, c in g.T]
            P += [tuple(p) for p in g.P]
        lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
        self.c = tuple((a + b) / 2 for a, b in zip(lo, hi))
        self.R = math.dist(lo, hi) / 2 * 1.02 + 1e-3
        self.size, self.ground, self.views = size, ground, []
        for d in _ways(n):
            buf, a, b, half = _depths(P, T, d, size, self.c, self.R)
            self.views.append((d, array.array('f', buf), a, b, half))

    def at(self, P, N):
        """0 .. 1 for every place P with the slope N"""
        size, cell = self.size, 2 * self.R / self.size
        cx, cy, cz = self.c
        got, all_ = [0.0] * len(P), [1e-9] * len(P)
        for d, buf, a, b, half in self.views:
            light = .25 + .75 * (d[2] * .5 + .5)
            back = GROUND if self.ground is not None and d[2] < 0 else 1.0
            dx, dy, dz = d
            ax, ay, az = a
            bx, by, bz = b
            for i, (p, m) in enumerate(zip(P, N)):
                k = m[0] * dx + m[1] * dy + m[2] * dz
                if k <= .04:
                    continue
                w = k * light
                all_[i] += w
                x, y, z = p[0] + m[0] * cell - cx, p[1] + m[1] * cell - cy, p[2] + m[2] * cell - cz
                u, v = int(x * ax + y * ay + z * az + half), int(x * bx + y * by + z * bz + half)
                if 0 <= u < size and 0 <= v < size and x * dx + y * dy + z * dz + cell * .6 < buf[v * size + u]:
                    continue
                got[i] += w * back
        return [g / a for g, a in zip(got, all_)]


def veil(geos, others=(), ground=0.0, amount=.62, up=.12, open_=.80, least=9.0, most=46.0, tol=.045, more=.8, sweeps=4, n=44, size=260):
    """(finer copies of geos, the darkness 0 .. 1 of every point of each). A mesh gets new points where the light changes within
    a triangle: least: no edge shorter than twice that is cut, most: longer ones always are, tol: how much the light may differ from
    the straight line, more: how many triangles may come on top (1: as many as there are). others: what throws shade as well"""
    sky_ = Open(list(geos) + list(others), n, size, ground)
    geos = [g.copy() for g in geos]
    unit = lambda v: KB.unit(v) if KB.dot(v, v) > 1e-9 else (0.0, 0.0, 1.0)
    spot = lambda p: (round(p[0] * 8), round(p[1] * 8), round(p[2] * 8))
    light = []
    for g in geos:
        g.N = [unit(v) for v in g.N]
        light.append(sky_.at(g.P, g.N))
    room = int(sum(len(g.T) for g in geos) * more)
    known = {}
    for sweep in range(sweeps):
        ask = []
        for k, g in enumerate(geos):
            for t in g.T:
                for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                    e = (k, min(a, b), max(a, b))
                    if e not in known:
                        long = math.dist(g.P[a], g.P[b])
                        known[e] = [long, 0.0]
                        if long > 2 * least:
                            ask.append(e)
        mids = [([(x + y) / 2 for x, y in zip(geos[k].P[a], geos[k].P[b])], unit(tuple(x + y for x, y in zip(geos[k].N[a], geos[k].N[b])))) for k, a, b in ask]
        for e, l in zip(ask, sky_.at([m[0] for m in mids], [m[1] for m in mids])):
            known[e].append(l)
            k, a, b = e
            off = abs(l - (light[k][a] + light[k][b]) / 2)
            known[e][1] = known[e][0] * (off if off > tol else 0.0) + (9.0 * known[e][0] / most if known[e][0] > most else 0.0)
        wish = {}
        for (k, a, b), v in known.items():
            if v[1] > 0:
                q = tuple(sorted((spot(geos[k].P[a]), spot(geos[k].P[b]))))
                wish[q] = max(wish.get(q, 0.0), v[1])
        if not wish or room <= 0:
            break
        take = set(sorted(wish, key=lambda q: (-wish[q], q))[:max(1, room // 2)])
        fresh = {}
        for k, g in enumerate(geos):
            new, T = {}, []

            def mid(a, b):
                e = (k, min(a, b), max(a, b))
                if tuple(sorted((spot(g.P[a]), spot(g.P[b])))) not in take:
                    return None
                if e not in new:
                    new[e] = len(g.P)
                    g.P.append(tuple((x + y) / 2 for x, y in zip(g.P[a], g.P[b])))
                    g.N.append(unit(tuple(x + y for x, y in zip(g.N[a], g.N[b]))))
                    g.UV.append(tuple((x + y) / 2 for x, y in zip(g.UV[a], g.UV[b])))
                    w = {}
                    for q in (g.W[a], g.W[b]):
                        for i, c in q.items():
                            w[i] = w.get(i, 0.0) + c / 2
                    g.W.append(w)
                    light[k].append(known[e][2] if len(known[e]) > 2 else (light[k][a] + light[k][b]) / 2)
                return new[e]
            for a, b, c in g.T:
                ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
                n_ = sum(q is not None for q in (ab, bc, ca))
                if n_ == 0:
                    T.append((a, b, c))
                elif n_ == 3:
                    T += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
                else:
                    while (ab is None) if n_ == 1 else (ca is not None):    # so that only ab, or ab and bc, are cut
                        a, b, c, ab, bc, ca = b, c, a, bc, ca, ab
                    T += [(a, ab, c), (ab, b, c)] if n_ == 1 else [(a, ab, c), (ab, bc, c), (ab, b, bc)]
            room -= len(T) - len(g.T)
            g.T = T
        known = {(k, a, b): v for (k, a, b), v in known.items() if tuple(sorted((spot(geos[k].P[a]), spot(geos[k].P[b])))) not in take}
    out = []
    for g, li in zip(geos, light):                              # points at one place share their light; then a little smoother
        ids, at, val = [], {}, []
        for p, m, l in zip(g.P, g.N, li):
            q = spot(p) + tuple(round(x * 2) for x in m)
            if q not in at:
                at[q] = len(val)
                val.append([0.0, 0])
            ids.append(at[q])
            val[ids[-1]][0] += l
            val[ids[-1]][1] += 1
        val = [a / b for a, b in val]
        near = [set() for _ in val]
        for t in g.T:
            q = [ids[i] for i in t]
            for i in q:
                near[i].update(q)
        val = [(val[i] * 3 + sum(val[j] for j in s if j != i)) / (3.0 + len(s) - (i in s)) for i, s in enumerate(near)]
        out.append([1.0 - (1.0 - amount * (1.0 - min(1.0, val[i] / open_))) * (1.0 - up * (.5 - .5 * m[2])) for i, m in zip(ids, g.N)])
    return geos, out


def ramp(dark=(22, 14, 40), n=64):
    """the picture of darkness laid() uses: clear on its left, `dark` on its right"""
    from PIL import Image
    im = Image.new('RGBA', (n, 8))
    im.putdata([dark + (int(round(255.0 * x / (n - 1))),) for _ in range(8) for x in range(n)])
    return im


def laid(data, book, mats, texture):
    """a finished model with the darkness of its points over it. book: {a point and its slope as they are written: 0 .. 1}, mats:
    the numbers of the materials that get it, texture: the number of ramp() among its pictures"""
    ch = M._chunks(data)
    out = b'MDLX'
    miss = 0
    for tag, b in ch:
        if tag == b'MTLS':
            o, n, new = 0, 0, b''
            while o < len(b):
                size = struct.unpack_from('<I', b, o)[0]
                q = b[o:o + size]
                if n in mats:
                    count = struct.unpack_from('<I', q, 16)[0]
                    r, two = 20, 0
                    for _ in range(count):
                        two |= struct.unpack_from('<I', q, r + 8)[0] & 0x10
                        r += struct.unpack_from('<I', q, r)[0]
                    q += struct.pack('<IIIIiIf', 28, 2, 1 | two, texture, -1, 1, 1.0)
                    q = struct.pack('<I', len(q)) + q[4:16] + struct.pack('<I', count + 1) + q[20:]
                new += q
                o += size
                n += 1
            b = new
        elif tag == b'GEOS':
            new = b''
            for g in M._parse_geosets(b, 800):
                if struct.unpack_from('<I', g['head'], 0)[0] in mats:
                    n, P = g['parts'][b'VRTX']
                    N = g['parts'][b'NRMS'][1]
                    uv = []
                    for i in range(n):
                        d = book.get(bytes(P[12 * i:12 * i + 12]) + bytes(N[12 * i:12 * i + 12]))
                        miss += d is None
                        uv += [(.5 + 63 * max(0.0, min(1.0, round((d or 0.0) * 63) / 63.0))) / 64.0, .5]
                    assert g['uv'][:4] == b'UVAS' and struct.unpack_from('<I', g['uv'], 4)[0] == 1
                    g['uv'] = b'UVAS' + struct.pack('<I', 2) + g['uv'][8:] + b'UVBS' + struct.pack('<I', n) + struct.pack('<%df' % (2 * n), *uv)
                new += M._build_geoset(g, None)
            b = new
        out += M._chunk(tag, b)
    assert not miss, '%d points without their darkness' % miss
    return out


def drawn(geos, values, size):
    """(grey picture, mask) of values per point in the layout of the meshes' pictures; where several lie on one spot: their mean"""
    from PIL import Image
    W, H = size
    tot, num = [0.0] * (W * H), [0] * (W * H)
    for g, val in zip(geos, values):
        for t in g.T:
            uv = [g.UV[i] for i in t]
            fu, fv = math.floor(min(u for u, _ in uv) + 1e-6), math.floor(min(v for _, v in uv) + 1e-6)
            (ax, ay), (bx, by), (cx, cy) = [((u - fu) * W, (v - fv) * H) for u, v in uv]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-7:
                continue
            a, b, c = [val[i] for i in t]
            for y in range(int(min(ay, by, cy)) - 1, int(max(ay, by, cy)) + 2):
                for x in range(int(min(ax, bx, cx)) - 1, int(max(ax, bx, cx)) + 2):
                    r = ((by - cy) * (x + .5 - cx) + (cx - bx) * (y + .5 - cy)) / den
                    s = ((cy - ay) * (x + .5 - cx) + (ax - cx) * (y + .5 - cy)) / den
                    if r < -.001 or s < -.001 or r + s > 1.001:
                        continue
                    i = (y % H) * W + x % W
                    tot[i] += a * r + b * s + c * (1 - r - s)
                    num[i] += 1
    im = Image.new('L', (W, H))
    im.putdata([max(0, min(255, int(255 * a / n))) if n else 0 for a, n in zip(tot, num)])
    return im, Image.frombytes('L', (W, H), bytes(255 if n else 0 for n in num))


def times(im, f, through):
    """an RGBA picture with its light times f (F picture); through: its alpha lets the player's colour in, which darkens as well"""
    from PIL import Image
    import texatlas as TA
    c = [x.convert('F') for x in im.split()]
    if not through:
        return Image.merge('RGBA', [TA.to_l(TA.calc(lambda a: a['x'] * a['f'], x=x, f=f)) for x in c[:3]] + [im.getchannel('A')])
    g = TA.calc(lambda a: a['min'](a['f'], 1.0), f=f)
    al = TA.calc(lambda a: a['max'](1.0 - (1.0 - a['x'] / 255.0) * a['g'], .004), x=c[3], g=g)
    rgb = [TA.to_l(TA.calc(lambda a: a['x'] * a['o'] / 255.0 * a['f'] / a['n'], x=x, o=c[3], f=f, n=al)) for x in c[:3]]
    return Image.merge('RGBA', rgb + [TA.to_l(TA.calc(lambda a: a['x'] * 255.0, x=al))])


def into(im, geos, light, through=False, amount=.62, up=.10, open_=.80, spare=None):
    """a picture with the light of the sky laid into it. geos: all meshes that wear it, light: what sky() found for them;
    amount: how dark a shut-in place gets; up: how much brighter what looks up is than what looks down; open_: the light that
    counts as fully open; spare(point): 0 .. 1, where less of it is wanted (a face below its hair)"""
    from PIL import Image, ImageFilter
    import texatlas as TA
    side = max(im.size)
    small = tuple(max(8, s * min(side, 256) // side) for s in im.size)
    much = (lambda p: amount * (1.0 - .72 * spare(p))) if spare else lambda p: amount
    values = [[(1.0 - much(p) * (1.0 - min(1.0, l / open_))) * (1.0 - up * (.5 - .5 * n[2])) for p, l, n in zip(g.P, li, g.N)] for g, li in zip(geos, light)]
    m, mask = drawn(geos, values, small)
    if not mask.getbbox():
        return im
    m = TA.bleed(m.convert('RGBA'), mask).convert('L').filter(ImageFilter.GaussianBlur(.8)).resize(im.size, Image.BICUBIC)
    f = TA.calc(lambda a: a['m'] / 255.0, m=m.convert('F'))
    return times(im.convert('RGBA'), f, through)


def field(geos, size, f, rest=1.0):
    """a picture (F) of f(point, normal, u, v) for every spot of the meshes' layout, `rest` elsewhere"""
    from PIL import Image
    W, H = size
    out = [None] * (W * H)
    for g in geos:
        for t in g.T:
            uv = [g.UV[i] for i in t]
            fu, fv = math.floor(min(u for u, _ in uv) + 1e-6), math.floor(min(v for _, v in uv) + 1e-6)
            (ax, ay), (bx, by), (cx, cy) = [((u - fu) * W, (v - fv) * H) for u, v in uv]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-7:
                continue
            p, n = [g.P[i] for i in t], [g.N[i] for i in t]
            for y in range(int(min(ay, by, cy)) - 1, int(max(ay, by, cy)) + 2):
                for x in range(int(min(ax, bx, cx)) - 1, int(max(ax, bx, cx)) + 2):
                    r = ((by - cy) * (x + .5 - cx) + (cx - bx) * (y + .5 - cy)) / den
                    s = ((cy - ay) * (x + .5 - cx) + (ax - cx) * (y + .5 - cy)) / den
                    w = 1.0 - r - s
                    if r < -.03 or s < -.03 or w < -.03:
                        continue
                    i = (y % H) * W + x % W
                    if out[i] is None or r >= 0 and s >= 0 and w >= 0:
                        out[i] = f([p[0][k] * r + p[1][k] * s + p[2][k] * w for k in range(3)], [n[0][k] * r + n[1][k] * s + n[2][k] * w for k in range(3)],
                                   (x + .5) / W % 1.0, (y + .5) / H % 1.0)
    im = Image.new('F', (W, H))
    im.putdata([rest if v is None else float(v) for v in out])
    return im
