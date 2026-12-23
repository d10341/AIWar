"""Bodies of flowing light for kitbash.Base: a figure of round limbs that melt into each other, streams that follow its
limbs without crossing, loose wisps, and the moving textures that let the light run along them.

    f = Figure(2.4); f.limb(a, b, ra, rb, shares, swirl=30, flow=1)      # one tapered limb
    core = f.skin(2.6)                                                   # its surface as a Geo
    lines = f.streams(...); g = ribbon(line, ...)                        # streams on that surface

Pure Python and Pillow, like the rest of the build."""
import math
import random

import kitbash as KB
from hb_remake import add, dist, lerp, sub


def ramp01(a, b, x):
    t = max(0.0, min(1.0, (x - a) / float(b - a)))
    return t * t * (3 - 2 * t)


def blend(first, second, t0=.35, t1=.65):
    """shares that pass from one bone (or a dict of shares) to another along a limb"""
    A, B = [x if isinstance(x, dict) else {x: 1.0} for x in (first, second)]

    def f(t):
        k = ramp01(t0, t1, t)
        out = {b: w * (1 - k) for b, w in A.items()}
        for b, w in B.items():
            out[b] = out.get(b, 0.0) + w * k
        return out
    return f


class Figure(object):
    CELL = 7.0

    def __init__(self, k=2.4):
        self.k = float(k)
        self.limbs = []
        self.grid = {}

    def limb(self, a, b, ra, rb, shares, swirl=0.0, flow=1, v0=0.0, name=''):
        d = sub(b, a)
        L = max(1e-6, math.sqrt(KB.dot(d, d)))
        t = tuple(c / L for c in d)
        ref = KB.unit(KB.cross(t, (0, 1, 0) if abs(t[1]) < .8 else (1, 0, 0)))
        s = math.radians(swirl)
        self.limbs.append(dict(a=a, d=d, L=L, i=1.0 / (L * L), ra=ra, dr=rb - ra, t=t, ref=ref, up=KB.cross(t, ref), flow=flow, cs=math.cos(s), sn=math.sin(s),
                               shares=shares if callable(shares) else (lambda t_, w=shares: w), v0=v0, name=name))
        self.grid = {}

    def turned(self, swirl):
        """the same figure whose flow winds by another angle: swirl(old degrees) -> degrees"""
        f = Figure(self.k)
        for q in self.limbs:
            s = math.radians(swirl(math.degrees(math.atan2(q['sn'], q['cs']))))
            f.limbs.append(dict(q, cs=math.cos(s), sn=math.sin(s)))
        return f

    def _near(self, p):
        c = self.CELL
        key = (int(p[0] // c), int(p[1] // c), int(p[2] // c))
        r = self.grid.get(key)
        if r is None:
            m = tuple((q + .5) * c for q in key)
            far = c * .87 + 5.0 * self.k
            r = self.grid[key] = [q for q in self.limbs if self._dist(q, m)[0] < far]
        return r

    @staticmethod
    def _dist(q, p):
        a, d = q['a'], q['d']
        x, y, z = p[0] - a[0], p[1] - a[1], p[2] - a[2]
        t = (x * d[0] + y * d[1] + z * d[2]) * q['i']
        t = 0.0 if t < 0 else 1.0 if t > 1 else t
        x, y, z = x - d[0] * t, y - d[1] * t, z - d[2] * t
        l = math.sqrt(x * x + y * y + z * z) or 1e-9
        return l - q['ra'] - q['dr'] * t, t, (x / l, y / l, z / l)

    def at(self, p):
        """(distance to the surface, normal there)"""
        s, n, k = 0.0, [0.0, 0.0, 0.0], self.k
        for q in self._near(p):
            d, _, u = self._dist(q, p)
            e = math.exp(-d / k) if d > -60 * k else 1e26
            s += e
            n[0] += u[0] * e
            n[1] += u[1] * e
            n[2] += u[2] * e
        if s <= 0:
            return 1e3, (0.0, 0.0, 1.0)
        return -k * math.log(s), KB.unit(n)

    def onto(self, p, off=0.0, steps=3):
        n = (0.0, 0.0, 1.0)
        for _ in range(steps):
            d, n = self.at(p)
            p = add(p, n, off - d)
        return p, n

    def info(self, p):
        """(shares of the bones, direction of the flow, radius of the limb, main limb)"""
        W, f, r, tot, best = {}, [0.0, 0.0, 0.0], 0.0, 0.0, (0.0, None)
        g, n = self.at(p)
        if g > 10 * self.k:                                     # far outside: the limb closest by
            q = min(self.limbs, key=lambda x: self._dist(x, p)[0])
            return q['shares'](self._dist(q, p)[1]), (0.0, 0.0, 0.0), q['ra'], q
        for q in self._near(p):
            d, t, _ = self._dist(q, p)
            e = math.exp(-max(-40.0, d / self.k))
            tot += e
            r += e * (q['ra'] + q['dr'] * t)
            if e > best[0]:
                best = (e, q)
            for b, w in q['shares'](t).items():
                W[b] = W.get(b, 0.0) + w * e
            x = KB.cross(n, q['t'])
            for k in range(3):
                f[k] += e * q['flow'] * (q['cs'] * q['t'][k] + q['sn'] * x[k])
        W = {b: w / tot for b, w in W.items() if w / tot > .06}
        s = sum(W.values())
        g = KB.dot(f, n)
        f = tuple((c - g * m) / tot for c, m in zip(f, n))
        return {b: w / s for b, w in W.items()}, f, r / tot, best[1]

    # ------------------------------------------------------------------ surface
    def skin(self, h, off=0.0, tile=(40.0, 48.0), keep=None):
        """the surface as a Geo: one point per cell that it crosses. uv: around and along the main limb, tile units to
        one picture (which must repeat)"""
        k, S = self.k, {}
        for q in self.limbs:
            a, b = q['a'], add(q['a'], q['d'])
            m = max(q['ra'], q['ra'] + q['dr']) + 3.0 * k + h + off
            lo = [int(math.floor((min(x, y) - m) / h)) for x, y in zip(a, b)]
            hi = [int(math.ceil((max(x, y) + m) / h)) for x, y in zip(a, b)]
            lim = 3.0 * k + 1.8 * h + off
            for i in range(lo[0], hi[0] + 1):
                for j in range(lo[1], hi[1] + 1):
                    for l in range(lo[2], hi[2] + 1):
                        d = self._dist(q, (i * h, j * h, l * h))[0]
                        if d < lim:
                            S[(i, j, l)] = S.get((i, j, l), 0.0) + math.exp(-max(-40.0, d / k))
        val = {c: -k * math.log(s) - off for c, s in S.items()}
        P, at, quads = [], {}, []

        def cell(c):
            if c not in at:
                q, n = [0.0, 0.0, 0.0], 0
                cs = [(c[0] + x, c[1] + y, c[2] + z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
                for x, y in ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)):
                    u, v = val.get(cs[x], h * 2), val.get(cs[y], h * 2)
                    if (u < 0) != (v < 0):
                        t = u / (u - v)
                        n += 1
                        for m in range(3):
                            q[m] += (cs[x][m] + (cs[y][m] - cs[x][m]) * t) * h
                p = tuple(x / n for x in q)
                r, _ = self.onto(p, off, 2)
                at[c] = len(P)
                P.append(r if dist(r, p) < h * .9 else p)
            return at[c]
        for (i, j, l), v in val.items():
            if v >= 0:
                continue
            for ax in range(3):
                for sg in (1, -1):
                    nb = [i, j, l]
                    nb[ax] += sg
                    if val.get(tuple(nb), 1.0) < 0:
                        continue
                    base = [i, j, l]
                    base[ax] += 0 if sg > 0 else -1
                    b1, b2 = (ax + 1) % 3, (ax + 2) % 3
                    ring = []
                    for x, y in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                        c = list(base)
                        c[b1] += x
                        c[b2] += y
                        ring.append(cell(tuple(c)))
                    quads.append(ring if sg > 0 else ring[::-1])
        T = []
        for a, b, c, d in quads:
            T += [(a, b, c), (a, c, d)] if dist(P[a], P[c]) <= dist(P[b], P[d]) else [(a, b, d), (b, c, d)]
        T = [t for t in T if len(set(t)) == 3 and (keep is None or keep(tuple(sum(P[i][m] for i in t) / 3 for m in range(3))))]
        # points per main limb and side of its seam
        nfo = [None] * len(P)
        for i in {i for t in T for i in t}:
            w, _, _, q = self.info(P[i])
            nfo[i] = (w, q, self.at(P[i])[1])
        g = KB.Geo.__new__(KB.Geo)
        g.P, g.N, g.UV, g.W, g.T, new = [], [], [], [], [], {}
        for t in T:
            q = max((nfo[i][1] for i in t), key=lambda x: sum(nfo[i][1] is x for i in t))
            us = [self._uv(q, P[i], tile) for i in t]
            nu = max(1, int(round(2 * math.pi * (q['ra'] + q['dr'] * .5) / tile[0])))
            u0 = us[0][0]
            row = []
            for i, (u, v) in zip(t, us):
                u += round(u0 - u)
                key = (i, id(q), round(u - (u % 1.0)))
                if key not in new:
                    new[key] = len(g.P)
                    g.P.append(P[i])
                    g.N.append(nfo[i][2])
                    g.UV.append((u * nu, v))
                    g.W.append(nfo[i][0])
                row.append(new[key])
            g.T.append(tuple(row))
        g.mat, g.lod = 0, 0
        return g

    def bind(self, core, turns=8):
        """lets the bones' shares flow into each other over the skin `core`; along() reads them there"""
        key, ids = {}, []
        for p in core.P:
            ids.append(key.setdefault(tuple(int(round(c * 40)) for c in p), len(key)))
        n = len(key)
        P, W, nb = [None] * n, [None] * n, [set() for _ in range(n)]
        for i, g in enumerate(ids):
            P[g], W[g] = core.P[i], core.W[i]
        for t in core.T:
            a, b, c = (ids[i] for i in t)
            nb[a] |= {b, c}
            nb[b] |= {a, c}
            nb[c] |= {a, b}
        nb = [sorted(s - {i}) for i, s in enumerate(nb)]
        for _ in range(turns):
            new = []
            for i in range(n):
                w = {b: .5 * v for b, v in W[i].items()}
                for j in nb[i]:
                    for b, v in W[j].items():
                        w[b] = w.get(b, 0.0) + .5 * v / len(nb[i])
                new.append(w)
            W = new
        for i, w in enumerate(W):
            w = {b: v for b, v in w.items() if v > .04}
            s = sum(w.values())
            W[i] = {b: v / s for b, v in w.items()}
        core.W = [W[g] for g in ids]
        self.net = (P, W, nb)

    def along(self, points, free=None, soft=0):
        """the shares for a line of points: it starts at the skin next to its first point and never leaps to another limb.
        free: number of the first point that hangs loose and just goes with the ones before; soft: how often neighbours
        share theirs"""
        P, W, nb = self.net
        d2 = lambda i, p: (P[i][0] - p[0]) ** 2 + (P[i][1] - p[1]) ** 2 + (P[i][2] - p[2]) ** 2
        at = min(range(len(P)), key=lambda i: d2(i, points[0]))
        out = []
        for k, p in enumerate(points):
            if free is not None and k >= free > 0:
                out.append(out[-1])
                continue
            far = 2.5 + 1.5 * dist(p, points[k - 1]) if k else 1e9
            while far > 0:
                best = min(nb[at], key=lambda i: d2(i, p))
                if d2(best, p) >= d2(at, p):
                    break
                far -= dist(P[best], P[at])
                at = best
            w, tot = {}, 0.0
            for i in [at] + nb[at]:
                k = 1.0 / (d2(i, p) + .6) ** 1.5
                tot += k
                for b, v in W[i].items():
                    w[b] = w.get(b, 0.0) + k * v
            out.append({b: v / tot for b, v in w.items() if v / tot > .03})
        for _ in range(soft):
            out = [{b: .25 * x.get(b, 0.0) + .5 * y.get(b, 0.0) + .25 * z.get(b, 0.0) for b in set(x) | set(y) | set(z)} for x, y, z in zip(out[:1] + out[:-1], out, out[1:] + out[-1:])]
        return out

    @staticmethod
    def _uv(q, p, tile):
        r = sub(p, q['a'])
        x, y = KB.dot(r, q['ref']), KB.dot(r, q['up'])
        return (math.atan2(y, x) / (2 * math.pi) + .5, (KB.dot(r, q['t']) * q['flow'] + q['v0']) / tile[1])

    # ------------------------------------------------------------------ streams
    def streams(self, seeds, sep, length, step=1.6, seed=1, least=4.0, off=.2, stop=None):
        """lines along the flow that keep their distance: [[(point, normal, sep there)]]. seeds: points to try in this
        order; sep(radius, point) -> distance between two lines; length(rnd) -> longest"""
        rnd = random.Random(seed)
        C = 6.0
        cells, lines = {}, []

        def free(p, n, d, own):
            c = tuple(int(x // C) for x in p)
            for i in range(c[0] - 1, c[0] + 2):
                for j in range(c[1] - 1, c[1] + 2):
                    for l in range(c[2] - 1, c[2] + 2):
                        for q, m, o in cells.get((i, j, l), ()):
                            if o != own and KB.dot(m, n) > -.2 and (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2 < d * d:
                                return False
            return True

        def walk(p, sg, far, own):
            out, went = [], 0.0
            while went < far:
                _, f, r, _ = self.info(p)
                l = math.sqrt(KB.dot(f, f))
                if l < .12:
                    break
                s = step * min(1.0, max(.45, r / 4.0))
                q = add(p, f, sg * s * .5 / l)
                f2 = self.info(q)[1]
                l2 = math.sqrt(KB.dot(f2, f2)) or 1.0
                p2, n = self.onto(add(p, f2, sg * s / l2), off, 2)
                if dist(p2, p) < s * .3 or (stop and stop(p2)):
                    break
                e = sep(r, p2)
                if not free(p2, n, e * .72, own):
                    break
                went += dist(p, p2)
                p = p2
                out.append((p, n, e))
            return out
        for s in seeds:
            p, n = self.onto(s, off)
            _, f, r, _ = self.info(p)
            e = sep(r, p)
            if e <= 0 or not free(p, n, e, -1):
                continue
            own = len(lines)
            L = length(rnd)
            k = rnd.uniform(.3, .7)
            line = walk(p, -1, L * k, own)[::-1] + [(p, n, e)] + walk(p, 1, L * (1 - k), own)
            if sum(dist(a[0], b[0]) for a, b in zip(line, line[1:])) < least * e:
                continue
            lines.append(line)
            for q, m, _ in line:
                cells.setdefault(tuple(int(x // C) for x in q), []).append((q, m, own))
        return lines


def loose(line, away, bend, step=1.7, lift=.22, up=(0, 0, 0)):
    """the line with an end that leaves the surface and curls away: `away` units more, bend: degrees it turns on the way"""
    p, n = line[-1][0], line[-1][1]
    d = KB.unit(sub(p, line[-3][0] if len(line) > 2 else line[0][0]))
    out, went = list(line), 0.0
    m = int(away / step)
    for i in range(m):
        t = (i + 1) / float(m)
        s = KB.unit(KB.cross(n, d))
        a = math.radians(bend / m)
        d = KB.unit(add(add(add(d, n, lift * (1 - .75 * t)), s, math.sin(a) * (.4 + 1.2 * t)), up, .10))
        n = KB.unit(KB.cross(d, s))
        p = add(p, d, step)
        out.append((p, n, line[-1][2], True))                   # True: loose
    return out


def tube(path, rad, shares, u, v0=0.0, tile=60.0, sides=6, turns=1):
    """a round tapering limb along path [points]: one part of a picture's width (u) around it, `turns` times there and back"""
    n = len(path)
    L = [0.0]
    for a, b in zip(path, path[1:]):
        L.append(L[-1] + dist(a, b))
    P, N, UV, W, T = [], [], [], [], []
    ref = None
    for i, p in enumerate(path):
        d = KB.unit(sub(path[min(n - 1, i + 1)], path[max(0, i - 1)]))
        if ref is None:
            ref = KB.unit(KB.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)))
        s = KB.unit(tuple(r - KB.dot(ref, d) * c for r, c in zip(ref, d)))
        ref = s
        h = KB.cross(d, s)
        r = rad(L[i] / L[-1])
        ws = shares(p)
        for j in range(sides + 1):
            a = 2 * math.pi * j / sides
            e = add(tuple(c * math.cos(a) for c in s), h, math.sin(a))
            x = (j * turns * 2.0 / sides) % 2.0
            P.append(add(p, e, r))
            N.append(e)
            UV.append((u[0] + (u[1] - u[0]) * (x if x <= 1 else 2 - x), v0 + L[i] / tile))
            W.append(ws)
    for i in range(n - 1):
        for j in range(sides):
            a, b, c, d = i * (sides + 1) + j, i * (sides + 1) + j + 1, (i + 1) * (sides + 1) + j, (i + 1) * (sides + 1) + j + 1
            T += [(a, b, d), (a, d, c)]
    return geo(P, N, UV, W, T)


def geo(P, N, UV, W, T):
    g = KB.Geo.__new__(KB.Geo)
    g.P, g.N, g.UV, g.W, g.T, g.mat, g.lod = P, N, UV, W, T, 0, 0
    return g


def thinned(line, tol=.10, most=3):
    """the line without points that lie on the way between their neighbours"""
    out, i = [line[0]], 0
    while i < len(line) - 1:
        j = min(i + most, len(line) - 1)
        while j > i + 1:
            a, b = line[i][0], line[j][0]
            d = KB.unit(sub(b, a))
            if all(math.sqrt(max(0.0, dist(q[0], a) ** 2 - KB.dot(sub(q[0], a), d) ** 2)) < tol for q in line[i + 1:j]):
                break
            j -= 1
        out.append(line[j])
        i = j
    return out


def ribbon(line, shares, width, height, u, v0=0.0, tile=60.0, cols=5, sink=.35):
    """a stream along line [(point, normal, ...)]: a low ridge. width(f), height(f) at the share f of its length; u: (left,
    right) in the picture; shares(point) -> bones, or a list with those of every point"""
    n = len(line)
    L = [0.0]
    for a, b in zip(line, line[1:]):
        L.append(L[-1] + dist(a[0], b[0]))
    xs = [-1 + 2.0 * j / (cols - 1) for j in range(cols)]
    P, N, UV, W, T = [], [], [], [], []
    for i, q in enumerate(line):
        p, nn = q[0], q[1]
        d = KB.unit(sub(line[min(n - 1, i + 1)][0], line[max(0, i - 1)][0]))
        s = KB.unit(KB.cross(nn, d))
        m = KB.cross(d, s)
        f = L[i] / L[-1]
        w, h = width(f) * .5, height(f)
        ws = shares[i] if isinstance(shares, list) else shares(p)
        for x in xs:
            k = 1 - x * x
            P.append(add(add(p, s, x * w), m, h * (k * (1 + sink) - sink)))
            N.append(KB.unit(add(tuple(c * w for c in m), s, 2.2 * h * x)))
            UV.append((u[0] + (u[1] - u[0]) * (.5 + .5 * x), v0 + L[i] / tile))
            W.append(ws)
    for i in range(n - 1):
        for j in range(cols - 1):
            a, b, c, d = i * cols + j, i * cols + j + 1, (i + 1) * cols + j, (i + 1) * cols + j + 1
            T += [(a, c, d), (a, d, b)]
    # outside out
    if T:
        a, b, c = T[len(T) // 2]
        if KB.dot(KB.cross(sub(P[b], P[a]), sub(P[c], P[a])), N[a]) < 0:
            T = [t[::-1] for t in T]
    return geo(P, N, UV, W, T)


# --------------------------------------------------------------------------- pictures
def _pil():
    from PIL import Image, ImageChops, ImageFilter
    return Image, ImageChops, ImageFilter


def tile_noise(w, h, cx, cy, seed):
    """smooth noise 0..1 that repeats in both directions, cx x cy bumps: rows of floats"""
    Image, _, _ = _pil()
    rnd = random.Random(seed)
    s = Image.new('F', (cx, cy))
    s.putdata([rnd.random() for _ in range(cx * cy)])
    big = Image.new('F', (cx * 3, cy * 3))
    for i in range(3):
        for j in range(3):
            big.paste(s, (i * cx, j * cy))
    big = big.resize((w * 3, h * 3), Image.BICUBIC).crop((w, h, 2 * w, 2 * h))
    d = list(big.getdata())
    return [d[i * w:(i + 1) * w] for i in range(h)]


def _mix(stops, v):
    if v <= stops[0][0]:
        return stops[0][1]
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if v <= b:
            t = (v - a) / float(b - a)
            return tuple(x + (y - x) * t for x, y in zip(p, q))
    return stops[-1][1]


ARCANE = [(0, (14, 3, 40)), (.22, (44, 10, 104)), (.42, (98, 30, 190)), (.60, (158, 74, 244)), (.76, (208, 140, 255)), (.90, (242, 212, 255)), (1.0, (255, 252, 255))]
AZURE = [(0, (10, 6, 48)), (.22, (30, 24, 118)), (.42, (62, 70, 214)), (.60, (104, 134, 252)), (.76, (156, 194, 255)), (.90, (216, 236, 255)), (1.0, (255, 255, 255))]
ROSE = [(0, (30, 2, 42)), (.22, (84, 8, 104)), (.42, (164, 28, 188)), (.60, (226, 80, 240)), (.76, (250, 148, 255)), (.90, (255, 216, 255)), (1.0, (255, 255, 255))]


def flow_art(size=512, columns=8, seed=7):
    """streams side by side, each a column that repeats from top to bottom: a bright vein between dark banks with threads
    of light in it. The last two are veils: a bright hem and a haze that fades away from it (alpha)"""
    Image, _, _ = _pil()
    W = H = size
    cw = W // columns
    im = Image.new('RGBA', (W, H))
    px = im.load()
    look = [(ARCANE, .30, 1.0), (ARCANE, .42, .80), (AZURE, .30, .95), (ROSE, .30, .95), (ARCANE, .22, .55), (ARCANE, .55, 1.12), (ARCANE, .30, 1.0), (AZURE, .30, 1.0)]
    for c in range(columns):
        stops, vein, gain = look[c % len(look)]
        a = tile_noise(cw, H, 3, 7, seed + 31 * c)                 # where the vein swells
        b = tile_noise(cw, H, 12, 5, seed + 31 * c + 1)            # threads
        d = tile_noise(cw, H, 20, 9, seed + 31 * c + 2)
        e = tile_noise(8, H, 2, 6, seed + 31 * c + 3)              # the vein wanders
        for y in range(H):
            off = (e[y][0] - .5) * .55
            for x in range(cw):
                t = (x + .5) / cw * 2 - 1
                q = t - off * (1 - t * t)
                core = math.exp(-(q / vein) ** 2)
                body = max(0.0, 1 - t * t) ** .7
                v = .10 + .38 * body + .42 * core * (.45 + .9 * a[y][x]) + .34 * (abs(b[y][x] - .5) < .07 and 1 - abs(b[y][x] - .5) / .07 or 0) * body + .20 * (d[y][x] - .5) * body
                v = max(0.0, min(1.0, v * gain))
                col = _mix(stops, v)
                al = 255
                if c >= columns - 2:                               # a veil: a bright hem, from there it fades away
                    s = (t + 1) / 2
                    hem = math.exp(-((s - .90) / .055) ** 2)
                    fold = .55 + .45 * math.sin(6.2832 * (y / float(H) * 3 + 1.4 * a[y][x] + s * .8))
                    v = max(0.0, min(1.0, .30 + .62 * hem * (.6 + .6 * a[y][x]) + .30 * s * fold + .25 * (b[y][x] - .5)))
                    col = _mix(stops, v)
                    al = int(255 * max(0.0, min(1.0, ramp01(.02, .80, s) ** 1.5 * (.30 + .50 * fold) + .55 * hem) * (1 - ramp01(.95, 1.0, s))))
                px[c * cw + x, y] = (int(col[0]), int(col[1]), int(col[2]), al)
    return im


def core_art(size=256, seed=3, stops=ARCANE, low=.02, high=.62):
    """slow deep light inside the figure: warped bands with thin bright threads, repeating both ways"""
    Image, _, _ = _pil()
    n = size
    a, b = tile_noise(n, n, 3, 2, seed), tile_noise(n, n, 3, 2, seed + 1)
    c, d = tile_noise(n, n, 6, 3, seed + 2), tile_noise(n, n, 14, 5, seed + 3)
    im = Image.new('RGB', (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            u, v = int(x + 54 * (a[y][x] - .5)) % n, int(y + 70 * (b[y][x] - .5)) % n
            r = 1 - min(1.0, abs(c[v][u] - .5) / .16)
            s = 1 - min(1.0, abs(d[v][u] - .5) / .09)
            t = low + .30 * a[v][u] + high * r ** 2.2 * (.4 + .8 * b[y][x]) + .26 * s ** 2 * (.3 + r)
            px[x, y] = tuple(int(k) for k in _mix(stops, max(0.0, min(1.0, t))))
    return im


def rim_art(size=128, colour=(150, 84, 255), k=.85, start=.42, spot=True):
    """light by the angle to the eye (an environment map): dark in front, bright where the surface turns away"""
    Image, _, _ = _pil()
    im = Image.new('RGB', (size, size))
    px = im.load()
    for y in range(size):
        for x in range(size):
            u, v = (x + .5) / size * 2 - 1, (y + .5) / size * 2 - 1
            r = math.sqrt(u * u + v * v)
            t = ramp01(start, 1.0, r) ** 1.5 * k
            s = math.exp(-((u + .34) ** 2 + (v + .42) ** 2) / .012) * .5 if spot else 0
            px[x, y] = tuple(min(255, int(c * t + 255 * s)) for c in colour)
    return im
