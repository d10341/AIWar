"""A dress for buildings whose pictures only the Reforged game has: the meshes of the map (rf_map) with new pictures of our own.

Three pictures serve a whole race and every building of it: a sheet of bands that repeat from left to right (gold, ivory,
arcades, windows, tiles of the player's colour ...), a wall of cut stone and a floor of slabs, which repeat both ways.

  b = Bands(sheet picture, through, rows)             rows {name: (top, height, motifs in the width)}
  charts(geo)                                         its smooth faces: runs of triangles without a sharp edge between them
  dressed(geo, look, sheets, dense=3.2)               {picture: geo}: every chart unrolled onto the band look(chart) names

A look gives (band, how): how 'fit' lays the band once over the height of the chart, 'even' keeps the size of its pattern. For
a tile how may be a number of rows: one row of that many in the picture lies over the height of the chart.
A chart knows .up (how much it faces up), .tall, .wide, .area, .low, .high, .at (its middle), .round (axis, radius) or None,
.thin: how wide it is on the average, whatever way it runs, .band: 0 .. 1, how much it is a band of even height."""
import math

import kitbash as KB

W = 1024
PAD = 3


# --------------------------------------------------------------------------- pictures
def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


def seamless(im, wide=48):
    """repeats from left to right: its right edge fades into what lies left of its left edge"""
    Image = _pil()[0]
    w, h = im.size
    ramp = Image.linear_gradient('L').rotate(90).resize((wide, h))          # 0 at the left
    out = im.crop((0, 0, w - wide, h))
    out.paste(Image.composite(im.crop((0, 0, wide, h)), im.crop((w - wide, 0, w, h)), ramp), (0, 0))
    return out


def noise(size, cell, seed=1, spread=40, both=True):
    """cloudy grey round 128 that repeats from left to right (and from top to bottom)"""
    import random
    Image, _, _, F = _pil()
    rnd = random.Random(seed)
    w, h = max(2, size[0] // cell), max(2, size[1] // cell)
    s = Image.new('L', (w, h))
    s.putdata([max(0, min(255, int(rnd.gauss(128, spread)))) for _ in range(w * h)])
    big = Image.new('L', (w * 3, h * 3))
    for i in range(9):
        big.paste(s, (w * (i % 3), h * (i // 3)))
    return big.resize((size[0] * 3, size[1] * 3), Image.BICUBIC).crop((size[0], size[1], 2 * size[0], 2 * size[1]))


def lit(l, stops):
    import texatlas as TA
    return TA.ramp(l, stops)


def upright(h, line):
    """a grey column h high from [(0-1 from the top, light)], stretched to the sheet's width"""
    Image = _pil()[0]
    c = Image.new('L', (1, h))
    v = []
    for y in range(h):
        f = (y + .5) / h
        for (a, p), (b, q) in zip(line, line[1:]):
            if f <= b:
                v.append(int(p + (q - p) * max(0.0, f - a) / max(1e-6, b - a)))
                break
        else:
            v.append(int(line[-1][1]))
    c.putdata(v)
    return c.resize((W, h))


def grained(l, *more):
    """a grey picture with noise laid over it: (noise picture round 128, how much)"""
    _, Ch, _, _ = _pil()
    for n, k in more:
        l = Ch.add(l, n.point(lambda v, k=k: int(128 + (v - 128) * k)), 1, -128)
    return l


def raised(mask, soft=1.6, deep=1.0):
    """light and shade of a pattern that stands out (white in the mask), lit from the top left: grey round 128"""
    Image, Ch, _, F = _pil()
    b = mask.filter(F.GaussianBlur(soft))
    d = int(max(1, round(soft)))
    a = Ch.offset(b, d, d)
    z = Ch.offset(b, -d, -d)
    return Ch.subtract(a, z, 1.0 / deep if deep < 1 else 1, 128).point(lambda v: 255 - v)


class Bands(object):
    """the sheet: bands one above the other, each with a margin of its own edge lines"""

    def __init__(self, bands):
        """bands [(name, picture W wide (RGB), share of the player's colour (L or None), motifs)]"""
        Image = _pil()[0]
        self.rows, y = {}, 0
        size = sum(im.height + 2 * PAD for _, im, _, _ in bands)
        assert size <= W, size
        self.im, team = Image.new('RGB', (W, W)), Image.new('L', (W, W), 0)
        for name, im, t, n in bands:
            h = im.height
            for pic, src in ((self.im, im), (team, t or Image.new('L', (W, h), 0))):
                pic.paste(src.crop((0, 0, W, 1)).resize((W, PAD)), (0, y))
                pic.paste(src, (0, y + PAD))
                pic.paste(src.crop((0, h - 1, W, h)).resize((W, PAD)), (0, y + PAD + h))
            self.rows[name] = (y + PAD, h, n)
            y += h + 2 * PAD
        self.im = self.im.convert('RGBA')
        self.im.putalpha(team.point(lambda v: 255 - v))
        self.through = True


# --------------------------------------------------------------------------- faces
class Chart(object):
    pass


def _key(p):
    return tuple(int(round(c * 24)) for c in p)


def charts(g, crease=34.0, least=0.0):
    """the smooth faces of a mesh, the largest first"""
    ids, pid = {}, []
    for p in g.P:
        pid.append(ids.setdefault(_key(p), len(ids)))
    N, A, T = [], [], []
    for t in g.T:
        a, b, c = [g.P[i] for i in t]
        n = KB.cross(tuple(y - x for x, y in zip(a, b)), tuple(y - x for x, y in zip(a, c)))
        l = math.sqrt(KB.dot(n, n))
        if l < 1e-6 or len({pid[i] for i in t}) < 3:
            continue
        s = tuple(sum(g.N[i][k] for i in t) for k in range(3))
        n = tuple(q / l for q in n)
        N.append(n if KB.dot(n, s) >= 0 else tuple(-q for q in n))
        A.append(l / 2)
        T.append(t)
    edge = {}
    for i, t in enumerate(T):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            u, v = pid[t[a]], pid[t[b]]
            edge.setdefault((min(u, v), max(u, v)), []).append(i)
    up, cos = list(range(len(T))), math.cos(math.radians(crease))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    near = [[] for _ in T]
    for q in edge.values():
        for i in q:
            for j in q:
                if i < j and KB.dot(N[i], N[j]) > cos:
                    up[root(i)] = root(j)
                    near[i].append(j)
                    near[j].append(i)
    sets = {}
    for i in range(len(T)):
        sets.setdefault(root(i), []).append(i)
    out = []
    for q in sets.values():
        c = Chart()
        c.tris, c.g = q, g
        c.T, c.N, c.A, c.near, c.pid = T, N, A, near, pid
        c.area = sum(A[i] for i in q)
        c.n = KB.unit(tuple(sum(N[i][k] * A[i] for i in q) for k in range(3)))
        c.up = sum(N[i][2] * A[i] for i in q) / c.area
        P = [g.P[i] for t in q for i in T[t]]
        c.low, c.high = min(p[2] for p in P), max(p[2] for p in P)
        c.tall = c.high - c.low
        c.box = [(min(p[k] for p in P), max(p[k] for p in P)) for k in range(3)]
        c.wide = max(c.box[0][1] - c.box[0][0], c.box[1][1] - c.box[1][0])
        c.at = tuple(sum(b) / 2 for b in c.box)
        c.round = _axis(c)
        rim = {}
        for i in q:
            t = [pid[j] for j in T[i]]
            for a, b, j, k in ((t[0], t[1], 0, 1), (t[1], t[2], 1, 2), (t[2], t[0], 2, 0)):
                e = (min(a, b), max(a, b))
                rim[e] = None if e in rim else math.dist(g.P[T[i][j]], g.P[T[i][k]])
        c.thin = 2 * c.area / max(1e-3, sum(v for v in rim.values() if v))
        c.band = min(1.0, c.thin / max(c.tall, 1e-3))
        out.append(c)
    out.sort(key=lambda c: -c.area)
    return out


def _axis(c):
    """(x, y, radius, how much of the circle) of a face that goes round an upright axis, or None"""
    a11 = a12 = a22 = b1 = b2 = 0.0
    part = []
    for i in c.tris:
        n = c.N[i]
        h = math.hypot(n[0], n[1])
        if h < .12:
            continue
        nx, ny = n[0] / h, n[1] / h
        x, y = [sum(c.g.P[j][k] for j in c.T[i]) / 3 for k in (0, 1)]
        w = c.A[i]
        r = x * ny - y * nx                                     # the middle lies on the line through the point along its normal
        a11 += w * ny * ny
        a12 -= w * ny * nx
        a22 += w * nx * nx
        b1 += w * ny * r
        b2 -= w * nx * r
        part.append((x, y, nx, ny, w))
    d = a11 * a22 - a12 * a12
    if len(part) < 5 or d < 1e-3 * (a11 + a22) ** 2:
        return None
    cx, cy = (b1 * a22 - a12 * b2) / d, (a11 * b2 - a12 * b1) / d
    tot = sum(p[4] for p in part)
    R = sum(math.hypot(p[0] - cx, p[1] - cy) * p[4] for p in part) / tot
    if R < 1e-3:
        return None
    off = sum(p[4] * abs((p[0] - cx) * p[3] - (p[1] - cy) * p[2]) for p in part) / tot / R
    seen = {int((math.atan2(p[1] - cy, p[0] - cx) + math.pi) / (2 * math.pi) * 24) % 24 for p in part}
    if off > .16 or len(seen) < 6:
        return None
    return cx, cy, R, len(seen) / 24.0


# --------------------------------------------------------------------------- unrolling
def _roll(c):
    """{(triangle, corner): (along, up)} in units of the model: a wall unrolled round its corners, a floor from above"""
    g, out = c.g, {}
    if abs(c.up) > .80:
        for i in c.tris:
            for k, j in enumerate(c.T[i]):
                out[i, k] = (g.P[j][0], g.P[j][1])
        return out
    done, left = {}, set(c.tris)
    while left:
        first = max(left, key=lambda i: c.A[i])
        stack, ref = [first], {first: None}
        left.discard(first)
        while stack:
            i = stack.pop()
            n = c.N[i]
            h = KB.unit((-n[1], n[0], 0.0)) if math.hypot(n[0], n[1]) > .05 else (1.0, 0.0, 0.0)
            u = KB.cross(n, h)
            u = u if u[2] >= 0 else tuple(-q for q in u)
            t = c.T[i]
            at = next(((k, done[c.pid[j], ref[i]]) for k, j in enumerate(t) if (c.pid[j], ref[i]) in done), None) if ref[i] is not None else None
            if at is None:
                base, p0 = (KB.dot(g.P[t[0]], h), KB.dot(g.P[t[0]], u) if abs(n[2]) > .3 else g.P[t[0]][2]), g.P[t[0]]
            else:
                base, p0 = at[1], g.P[t[at[0]]]
            for k, j in enumerate(t):
                d = tuple(a - b for a, b in zip(g.P[j], p0))
                q = (base[0] + KB.dot(d, h), base[1] + (KB.dot(d, u) if abs(n[2]) > .3 else d[2]))
                out[i, k] = q
                done[c.pid[j], i] = q
            for j in c.near[i]:
                if j in left:
                    left.discard(j)
                    ref[j] = i
                    stack.append(j)
    return out


def _round(c):
    """the same for a face round an axis: along in turns (0-1), up along its outline"""
    g, (cx, cy, R, _) = c.g, c.round
    line = {}
    for i in c.tris:
        for j in c.T[i]:
            p = g.P[j]
            line[round(p[2], 1)] = max(line.get(round(p[2], 1), 0.0), math.hypot(p[0] - cx, p[1] - cy))
    zs, s, at = sorted(line), 0.0, {}
    for a, b in zip([zs[0]] + zs, zs):
        s += math.hypot(b - a, line[b] - line[a])
        at[b] = s
    out = {}
    for i in c.tris:
        a = []
        for j in c.T[i]:
            p = g.P[j]
            r = math.hypot(p[0] - cx, p[1] - cy)
            a.append((math.atan2(p[1] - cy, p[0] - cx) / (2 * math.pi) if r > .04 * R else None, at[round(p[2], 1)]))
        have = [q[0] for q in a if q[0] is not None] or [0.0]
        mid = have[0]
        have = [q - round(q - mid) for q in have]
        mid = sum(have) / len(have)
        for k, (u, v) in enumerate(a):
            out[i, k] = (mid if u is None else u - round(u - mid), v)
    return out


def dressed(g, look, sheet, tiles=None, dense=3.2, crease=34.0):
    """{picture name: mesh}: 'trim' for the bands, or a name of tiles {name: units of the model one repeat covers, None for a
    picture that lies once over the whole face}"""
    tiles, out = tiles or {}, {}
    for c in charts(g, crease):
        got = look(c)
        if not got:
            continue
        band, how = got if isinstance(got, tuple) else (got, 'even')
        whole = c.round and c.round[3] > .9 and abs(c.up) < .93
        if band in tiles and tiles[band] is None:
            q = _roll(c)
            box = [(min(v[k] for v in q.values()), max(v[k] for v in q.values())) for k in (0, 1)]
            uv = {k: tuple((v[i] - box[i][0]) / max(1e-3, box[i][1] - box[i][0]) for i in (0, 1)) for k, v in q.items()}
            uv = {k: (.004 + .992 * a, .996 - .992 * b) for k, (a, b) in uv.items()}
            name = band
        elif band in tiles:
            q, s = _roll(c), 1.0 / tiles[band]
            if whole and abs(c.up) < .8:                        # closes round the tower
                q = _round(c)
                n = max(1, round(2 * math.pi * c.round[2] * s))
                uv = {k: (a * n, -b * s) for k, (a, b) in q.items()}
            else:
                uv = {k: (a * s, -b * s) for k, (a, b) in q.items()}
            if isinstance(how, int):
                lo, hi = min(b for _, b in q.values()), max(b for _, b in q.values())
                uv = {k: (uv[k][0], (hi - b) / max(1e-3, hi - lo) / how) for k, (a, b) in q.items()}
            name = band
        else:
            top, h, n = sheet.rows[band]
            name = 'trim'
            turns = c.round and abs(c.up) < .97 and (whole or how == 'fan')
            q = _round(c) if turns else _roll(c)
            lo, hi = min(v for _, v in q.values()), max(v for _, v in q.values())
            size = max(hi - lo, 1e-3)
            px = h / size if how in ('fit', 'fan') else min(dense, h / size)     # points of the picture for one unit
            mid = (lo + hi) / 2
            if turns:
                k = px if how != 'fan' else dense
                m = 2 * math.pi * c.round[2] * max(1.0, min(k, 2.4 * dense)) / W * n     # motifs round it
                m = max(3 if n > 1 else 1, round(m)) / float(n)
            else:
                m = max(.8, min(px, 2.4 * dense)) / W
            uv = {}
            for key, (a, b) in q.items():
                v = top + h / 2.0 - (b - mid) * px
                uv[key] = (a * m, min(top + h - .5, max(top + .5, v)) / W)
        if name not in out:
            m = KB.Geo()
            m.P, m.N, m.UV, m.W, m.T = [], [], [], [], []
            out[name] = ({}, m)
        at, m = out[name]
        base = math.floor(min(uv[c.tris[0], k][0] for k in range(3)))
        for i in c.tris:
            t = []
            for k, j in enumerate(c.T[i]):
                u, v = uv[i, k]
                key = (j, round((u - base) * 4096), round(v * 4096))
                if key not in at:
                    at[key] = len(m.P)
                    m.P.append(g.P[j])
                    m.N.append(g.N[j])
                    m.UV.append((u - base, v))
                    m.W.append(g.W[j])
                t.append(at[key])
            m.T.append(tuple(t))
    return {k: m for k, (_, m) in out.items()}


def bare(g, target=None, coarse=70.0):
    """a mesh without its picture's layout, of about `target` triangles: only its form counts when it is thinned. Faces whose
    triangles cover more than `coarse` each stay as they are, there is nothing to gain from them"""
    import rf_lod
    g = g.copy()
    g.UV = [(0.0, 0.0)] * len(g.P)
    g = KB.tidy(g)
    if not target or target >= len(g.T):
        return g
    big, T = set(), None
    for c in charts(g):
        T = c.T
        if c.area / len(c.tris) > coarse or (abs(c.up) > .97 and c.area > 1500):
            big.update(c.tris)
    some = [KB.Geo(), KB.Geo()]
    for m, want in zip(some, (False, True)):
        m.__dict__.update(g.copy().__dict__)
        m.T = [t for i, t in enumerate(T) if (i in big) == want]
    fine, rest = [KB.tidy(m) for m in some]
    if not rest.T:
        return rf_lod.lighter(fine, target, 0.0)
    if not fine.T:
        return rest
    return KB.join(rest, rf_lod.lighter(fine, max(target - len(rest.T), target // 2, 40), 0.0))
