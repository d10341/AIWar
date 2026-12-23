"""The shapes the Void buildings (vd_build.py) are put together from: thorned blades and split towers of shale with crystal
in their cracks, broken rings of bronze, singularities, floors, stairs, gates, banners, floating shards; and the skeleton,
the materials and the movement of a building. The pictures are in vd_art.py.

Everything is made in the units of the game (scale 1.0), the front towards +x, the ground at z 0."""
import math
import random
import struct

import forge as F
import kitbash as KB
import mdxdown as M
import vd_art as A

UP = (0.0, 0.0, 1.0)


# --------------------------------------------------------------------------- vectors, lines
def add(a, b, k=1.0):
    return tuple(x + y * k for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def mix(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def polar(r, deg, z=0.0):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a), z)


def wave(x, times=1.0):
    """0..1 and back, `times` times on the way from 0 to 1"""
    x = (x * times * 2) % 2.0
    return x if x <= 1 else 2 - x


def mirrored(pts):
    """the same at the other side of the x axis"""
    return [(x, -y, z) for x, y, z in pts]


def fn(v):
    return v if callable(v) else lambda f: v


def shape(*pts):
    """a smooth function of 0..1 through (place, value)"""
    def at(f):
        if f <= pts[0][0]:
            return pts[0][1]
        for (a, p), (b, q) in zip(pts, pts[1:]):
            if f <= b:
                t = (f - a) / float(b - a)
                return p + (q - p) * t * t * (3 - 2 * t)
        return pts[-1][1]
    return at


class Line(object):
    """a smooth line through points, asked by the share of its length"""

    def __init__(self, pts, n=72, closed=False):
        self.closed = closed
        self.p = F.curve(pts, n, closed) if len(pts) > 2 else F.even(pts, n)
        if closed:
            self.p = self.p + [self.p[0]]
        self.length = sum(dist(a, b) for a, b in zip(self.p, self.p[1:]))

    def at(self, f):
        n = len(self.p) - 1
        f = f % 1.0 if self.closed and not 0 <= f <= 1 else min(1.0, max(0.0, f))
        i = min(n - 1, int(f * n))
        return mix(self.p[i], self.p[i + 1], f * n - i)

    def way(self, f, e=.012):
        a, b = (f - e, f + e) if self.closed else (max(0.0, f - e), min(1.0, f + e))
        return KB.unit(sub(self.at(b), self.at(a)))

    def frame(self, f, out):
        """(point, along, out, side): a profile listed counter-clockwise in (out, side) faces outwards"""
        d = self.way(f)
        o = out(f) if callable(out) else out
        o = KB.unit(add(o, d, -KB.dot(o, d)))
        return self.at(f), d, o, KB.cross(d, o)


def spot(fr, x, y, z=0.0):
    p, d, o, s = fr
    return tuple(p[k] + o[k] * x + s[k] * y + d[k] * z for k in range(3))


# --------------------------------------------------------------------------- surfaces
def loft(rows, uvs, W, crease=40.0):
    return F.loft(rows, uvs, W, crease=crease)


def flat(pts, uvs, W, normal=None):
    """a flat polygon (convex) as a fan"""
    T = [(0, i, i + 1) for i in range(1, len(pts) - 1)]
    if normal is not None and KB.dot(KB.cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])), normal) < 0:
        T = [t[::-1] for t in T]
    return F.part(pts, uvs, T, W, 20)


def outward(g):
    """g with its faces outwards, seen from its own middle"""
    c = tuple(sum(p[k] for p in g.P) / len(g.P) for k in range(3))
    v = 0.0
    for t in g.T:
        a, b, d = (sub(g.P[i], c) for i in t)
        v += KB.dot(a, KB.cross(b, d))
    if v < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-x for x in n) for n in g.N]
    return g


RIBS = [.02 + .98 * (i / 13.0) ** .94 for i in range(14)]      # where the ribs of the shell's picture leave its ridge
LEAN = 62.0 / 1024                                              # how much further along they end


def thorned(span, every=1, first=0, end=.985):
    """the rows of a surface with a thorned edge: [(share of the way, how far the edge stands out 0..1)]; the thorns are
    where the ribs of the picture end"""
    u0, u1 = span
    tips = [(r + LEAN - u0) / (u1 - u0) for r in RIBS[first::every]]
    out, last = [(0.0, 0.0)], 0.0
    for t in [t for t in tips if .04 < t < end]:
        out += [(last + (t - last) * .5, .10), (last + (t - last) * .84, .48), (t, 1.0), (t + .003, 0.0)]
        last = t
    return out + [(last + (1 - last) * .5, 0.0), (1.0, 0.0)]


def blade(k, pts, out, wide, thick, W, thorn=.55, lean=.9, span=(0.0, 1.0), every=1, first=0, crease=34):
    """a swept blade of shale: a ridge along both faces, thorns on the edge towards `out`, broken crystal along the other"""
    line = Line(pts)
    wide, thick, thorn = fn(wide), fn(thick), fn(thorn)
    a, g, b, ua, ug, ub = [], [], [], [], [], []
    for f, e in thorned(span, every, first):
        fr = line.frame(f, out)
        u = span[0] + (span[1] - span[0]) * f
        w, t = wide(f), thick(f)
        h = thorn(f) * e * w
        if f >= 1:
            w = t = h = 0.0
        q = lambda x, y, z=0.0: spot(fr, x * w, y * t, z)
        edge = spot(fr, .60 * w + h, 0.0, h * lean)
        a.append([edge, q(.32, .55), q(-.02, 1.0), q(-.27, .92), q(-.38, .58)])
        ua.append([A.uv('shell', u, v) for v in (1.0, .74, .40, .10, .0)])
        g.append([q(-.38, .58), q(-.27, 0.0), q(-.38, -.58)])
        ug.append([A.uv('vein', u, v) for v in (.02, .5, .98)])
        b.append([q(-.38, -.58), q(-.27, -.92), q(-.02, -1.0), q(.32, -.55), edge])
        ub.append([A.uv('shell', u, v) for v in (.0, .10, .40, .74, 1.0)])
    for r, uv in ((a, ua), (g, ug), (b, ub)):
        k.put('fit', loft(r, uv, W, crease))
    return line


def husk(k, pts, out, wide, deep, W, hollow=.62, thorn=.26, lean=.9, span=(0.0, 1.0), every=1, first=0, keel=.10, crease=34, inner=True, one=0, step=.13, coarse=False):
    """half of a split tower: a shell of shale plates that overlap towards the tip (step: how far each stands off the next),
    thorned along both edges, hollow and full of crystal inside. out: away from the crack; one: 1 or -1 leaves the thorns
    off one of its edges"""
    line = Line(pts)
    wide, deep, thorn = fn(wide), fn(deep), fn(thorn)
    T = (-1.0, -.80, -.42, 0.0, .42, .80, 1.0) if coarse else (-1.0, -.86, -.62, -.36, -.13, 0.0, .13, .36, .62, .86, 1.0)
    off = [LEAN / (span[1] - span[0]) * (1 - (abs(t) ** 1.15) ** 1.5) for t in T]      # the plates follow the ribs of the picture
    o, uo, in_ = [], [], [[], [], []]
    back_, uback = ([], []), ([], [])
    ui = [[], [], []]
    fw = max(8.0, .24 * wide(.35))
    for f, e in thorned(span, every, first):
        fr = line.frame(f, out)
        u = span[0] + (span[1] - span[0]) * f
        w, d = wide(f), deep(f)
        h = thorn(f) * e * w
        if f >= 1:
            w = d = h = 0.0
        row, ur = [], []
        for t, back in zip(T, off):
            a = math.radians(93.0 * t)
            f_ = f if f >= 1 else max(0.0, f - back)
            fq, wq, dq = line.frame(f_, out), wide(f_), deep(f_)
            if f >= 1:
                wq = dq = 0.0
            s = 1 + step * (e - .35) * min(1.0, f * 6)
            x, y, z = dq * math.cos(a) * s, wq * math.sin(a) * (1 + (s - 1) * .5), 0.0
            if t == 0:
                x += keel * dq
            if abs(t) == 1 and t != one:
                y += h * t
                z = h * lean
            row.append(spot(fq, x, y, z))
            ur.append(A.uv('shell', span[0] + (span[1] - span[0]) * f_, .40 + .60 * abs(t) ** 1.15))
        o.append(row)
        uo.append(ur)
        for j, t in ((0, -1), (len(T) - 1, 1)):                 # the thorns from their other side
            back_[j != 0].append([row[j], spot(fr, -.05 * d if f < 1 else 0, .985 * w * t, 0)][::t])
            uback[j != 0].append([ur[j], A.uv('shell', u, .80)][::t])
        if inner:
            c = hollow * d
            q = lambda x, y: spot(fr, x * c, y * w)
            q0, q1 = [spot(fr, -.05 * d, .985 * w), q(.30, .78), q(.80, .42), q(1.0, 0), q(.80, -.42), q(.30, -.78), spot(fr, -.05 * d, -.985 * w)], line.length * f / (17.0 * fw)
            in_[0].append(q0[:2])
            ui[0].append([A.uv('fringe', q1, .04), A.uv('fringe', q1, .97)])
            in_[1].append(q0[1:6])
            ui[1].append([A.uv('vein', u, v) for v in (.02, .25, .5, .75, .98)])
            in_[2].append(q0[5:])
            ui[2].append([A.uv('fringe', q1 + .37, .97), A.uv('fringe', q1 + .37, .04)])
    k.put('fit', loft(o, uo, W, crease))
    for r, uv in zip(back_, uback):
        k.put('fit', loft(r, uv, W, crease))
    if inner:
        for r, uv in zip(in_, ui):
            k.put('fit', loft(r, uv, W, 50))
    return line


def tube(k, mat, line, prof, uv, W, out=UP, n=16, crease=50, closed=False, ends=True):
    """a profile moved along a line. prof(f) -> [(out, side)] counter-clockwise, first point again at the end; uv(f, g)"""
    rows, uvs = [], []
    for i in range(n + 1):
        f = i / float(n)
        fr = line.frame(f, out)
        q = prof(f)
        rows.append([spot(fr, x, y) for x, y in q])
        uvs.append([uv(f, j / float(len(q) - 1)) for j in range(len(q))])
    if closed:
        rows[-1] = rows[0]
    k.put(mat, loft(rows, uvs, W, crease))
    if ends and not closed:                                     # the cut faces at its ends
        for r, u, s in ((rows[0], uvs[0], -1), (rows[-1], uvs[-1], 1)):
            if dist(r[0], r[len(r) // 2]) > 1.0:
                k.put(mat, flat(r[:-1], u[:-1], W, tuple(s * c for c in line.way(0 if s < 0 else 1))))


ROUND = [(math.cos(2 * math.pi * i / 8), math.sin(2 * math.pi * i / 8)) for i in range(9)]
KEEL = [(1.15, 0), (.62, .50), (0, .86), (-.62, .50), (-1.0, 0), (-.62, -.50), (0, -.86), (.62, -.50), (1.15, 0)]


def bar(k, pts, r, W, out=UP, n=None, closed=False, form=KEEL, wide=1.0, region='bronze', crease=48, line=None, shift=0.0):
    """a bar of bronze along a smooth line; r: its half height, a number or a function; wide: times that sideways"""
    line = line or Line(pts, closed=closed)
    r = fn(r)
    n = n or max(4, int(line.length / 14))
    mean = sum(r(i / 8.0) for i in range(9)) / 9.0
    times = max(.05, line.length / (105.0 * max(.6, mean)))
    if closed:
        times = max(1, round(times * 2)) / 2.0
    tube(k, 'fit', line, lambda f: [(x * r(f), y * r(f) * wide) for x, y in form], lambda f, g: A.uv(region, shift + times * f, wave(g)), W, out, n, crease, closed)
    return line


def horn(k, pts, r, W, n=12, sides=8, out=UP, region='bone', crease=60, flat_=1.0):
    """a tusk or claw, from root to tip"""
    line = Line(pts)
    r = fn(r)
    q = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides) * flat_) for i in range(sides + 1)]
    tube(k, 'fit', line, lambda f: [(x * r(f), y * r(f)) for x, y in q], lambda f, g: A.uv(region, .02 + .96 * f, .04 + .92 * wave(g)), W, out, n, crease)
    return line


def hoop(k, line, f, r, thick, W, out=UP, wide=1.6):
    """a bronze band around a limb that follows `line`"""
    c, d, o, s = line.frame(f, out)
    pts = [add(add(c, o, r * math.cos(2 * math.pi * i / 12)), s, r * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    bar(k, pts, thick, W, out=lambda g: sub(add(add(c, o, math.cos(2 * math.pi * g)), s, math.sin(2 * math.pi * g)), c), n=12, closed=True, wide=wide)


def dart(k, base, tip, side, w, t, W, back=.22):
    """a barbed point: from its notch to the tip, w wide towards side, t thick"""
    d = sub(tip, base)
    side = KB.unit(add(side, KB.unit(d), -KB.dot(side, KB.unit(d))))
    n = KB.cross(KB.unit(d), side)
    m = add(base, d, .30)
    P = [base, add(add(base, d, -back), side, w), add(add(base, d, -back), side, -w), add(m, n, t), add(m, n, -t), tip]
    T = [(5, 1, 3), (5, 3, 2), (5, 4, 1), (5, 2, 4), (0, 3, 1), (0, 2, 3), (0, 1, 4), (0, 4, 2)]
    at = {0: (.10, .62), 1: (.02, .96), 2: (.02, .10), 3: (.12, .50), 4: (.12, .50), 5: (.30, .82)}
    k.put('fit', outward(F.part(P, [A.uv('bronze', *at[i]) for i in range(6)], T, W, 12)))


def star(k, c, normal, up, R, W, n=4, inner=.27, thick=.20, long_=1.0):
    """a thorned star with a burning stone, both sides raised; long_: its points along `up` are this much longer"""
    nrm = KB.unit(normal)
    u = KB.unit(add(up, nrm, -KB.dot(up, nrm)))
    s = KB.cross(u, nrm)
    P, UV, T = [], [], []
    for side in (1, -1):
        m = len(P)
        P.append(add(c, nrm, thick * R * side))
        UV.append(A.uv('star', .5, .5))
        for i in range(2 * n + 1):
            a = math.pi * i / n
            r = R * (1.0 if i % 2 == 0 else inner)
            x, y = r * math.sin(a), r * math.cos(a)
            P.append(add(add(c, u, y * (long_ if i % n == 0 else 1.0)), s, x))
            z = .5 * r / R if i % 2 == 0 else .40
            UV.append(A.uv('star', .5 + z * math.sin(a), .5 - z * math.cos(a)))
        for i in range(2 * n):
            T.append((m, m + 1 + i, m + 2 + i))
    g = F.part(P, UV, T, W, 10)
    for i, t in enumerate(g.T):                                 # faces away from the middle
        a, b, d = (g.P[j] for j in t)
        nn = KB.cross(sub(b, a), sub(d, a))
        mid = sub(tuple((a[j] + b[j] + d[j]) / 3 for j in range(3)), c)
        if KB.dot(nn, mid) < 0:
            g.T[i] = t[::-1]
    k.put('fit', F.shade(g, 10))


def ball(k, c, r, W, region='black', n=12, m=8, mat='fit', uv=None):
    """a ball; region: a picture laid over it from the front and the back"""
    rows, uvs = [], []
    for i in range(m + 1):
        t = math.pi * i / m
        rows.append([(c[0] + r * math.sin(t) * math.cos(2 * math.pi * j / n), c[1] + r * math.sin(t) * math.sin(2 * math.pi * j / n), c[2] - r * math.cos(t)) for j in range(n + 1)])
        uvs.append([uv(p) if uv else A.uv(region, .5 + .46 * (p[1] - c[1]) / r, .5 - .46 * (p[2] - c[2]) / r) for p in rows[-1]])
    k.put(mat, outward(loft(rows, uvs, W, 80)))


def eyeball(k, c, r, W, up=36.0, n=18, m=12):
    """an eye that looks forward and up by `up` degrees"""
    a = math.radians(up)
    see, top = (math.cos(a), 0.0, math.sin(a)), (-math.sin(a), 0.0, math.cos(a))

    def look(q):
        d = tuple((x - y) / r for x, y in zip(q, c))
        f, x, y = KB.dot(d, see), d[1], KB.dot(d, top)
        l = math.hypot(x, y) or 1.0
        s = math.acos(max(-1.0, min(1.0, f))) / math.pi         # 0 in the middle of the gaze, 1 behind
        s = min(.485, s * .86)
        return A.uv('eye', .5 + s * x / l, .5 - s * y / l)
    rows, uvs = [], []
    for i in range(m + 1):                                      # rings around the gaze, so that the picture stays round
        t = math.pi * i / m
        rows.append([add(add(add(c, see, r * math.cos(t)), top, r * math.sin(t) * math.cos(2 * math.pi * j / n)), (0, 1, 0), r * math.sin(t) * math.sin(2 * math.pi * j / n)) for j in range(n + 1)])
        s = min(.485, .86 * i / m)
        uvs.append([A.uv('eye', .5 + s * math.sin(2 * math.pi * j / n), .5 - s * math.cos(2 * math.pi * j / n)) for j in range(n + 1)])
    k.put('fit', outward(loft(rows, uvs, W, 80)))


def pane(c, across, up, half, box, W, twosided=False):
    """a flat square picture: box (u0, v0, u1, v1), its upper edge towards up"""
    x, y = KB.unit(across), KB.unit(up)
    q = [add(add(c, x, half * a), y, half * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = box
    g = KB.Geo()
    nn = KB.cross(x, y)
    g.P, g.UV, g.T, g.N, g.W, g.mat, g.lod = q, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], [(0, 1, 2), (0, 2, 3)], [nn] * 4, [W] * 4, 0, 0
    return g


HALO, WHIRL = (.504, .004, .996, .496), (.504, .504, .996, .996)


def hole(k, c, r, bone, seen, disc=None, tilt=(0, 0, 1), arms=3.5):
    """a singularity: a black ball, the light around it (on the bone `seen`, which always faces the eye) and the disc that
    falls into it (on the bone `disc`, which turns)"""
    ball(k, c, r, {bone: 1.0}, 'black', 14, 10)
    k.put('halo', pane(c, (0, 1, 0), UP, r / A.HOLE * .99, HALO, {seen: 1.0}))
    if disc is not None:
        t = KB.unit(tilt)
        a = KB.unit(KB.cross((0, 1, 0), t)) if abs(t[1]) < .9 else (1.0, 0.0, 0.0)
        k.put('halo', pane(c, a, KB.cross(t, a), r * arms, WHIRL, {disc: 1.0}))


def crystal(k, base, tip, r, W, seed=1, n=6, foot=.72, mat='crystal'):
    """a cut crystal, dark at its root; every face has its own shade"""
    rnd = random.Random(seed * 31 + 7)
    d = KB.unit(sub(tip, base))
    a = KB.unit(KB.cross(d, (1, 0, 0) if abs(d[0]) < .7 else (0, 1, 0)))
    b = KB.cross(d, a)
    L = dist(base, tip)
    ph = rnd.uniform(0, 6.28)
    ang = [ph + 2 * math.pi * (i + rnd.uniform(-.16, .16)) / n for i in range(n)]
    rad = [r * rnd.uniform(.84, 1.12) for _ in range(n)]
    top = [rnd.uniform(.60, .80) for _ in range(n)]
    ring = lambda t, share: [add(add(add(base, d, L * (t if not isinstance(t, list) else t[i])), a, rad[i] * share * math.cos(ang[i])), b, rad[i] * share * math.sin(ang[i])) for i in range(n)]
    R0, R1, R2 = ring(0.0, foot), ring(.16, 1.0), ring(top, .80)
    P, UV, T = [], [], []
    look = [1, 3, 0, 2, 1, 0, 3, 2]
    s = rnd.randrange(8)
    for i in range(n):
        j = (i + 1) % n
        c = look[(i + s) % 8 if n != 6 else (i + s) % 6]
        u0, u1 = (c + .05) / 4.0, (c + .95) / 4.0
        m = len(P)
        P += [R0[i], R0[j], R1[i], R1[j], R2[i], R2[j], tip]
        UV += [(u0, .99), (u1, .99), (u0, .84), (u1, .84), (u0, 1 - top[i]), (u1, 1 - top[j]), ((u0 + u1) / 2, .01)]
        T += [(m, m + 1, m + 3), (m, m + 3, m + 2), (m + 2, m + 3, m + 5), (m + 2, m + 5, m + 4), (m + 4, m + 5, m + 6)]
    k.put(mat, outward(F.part(P, UV, T, W, 14)))


def cluster(k, c, normal, h, r, n, W, seed=1, spread=.62, sink=.12):
    """crystals that burst out of a place: one tall, the others lean away around it"""
    rnd = random.Random(seed)
    d = KB.unit(normal)
    a = KB.unit(KB.cross(d, (1, 0, 0) if abs(d[0]) < .7 else (0, 1, 0)))
    b = KB.cross(d, a)
    crystal(k, add(c, d, -h * sink), add(c, KB.unit(add(d, a, rnd.uniform(-.14, .14))), h), r, W, seed)
    for i in range(n - 1):
        w = 2 * math.pi * (i + rnd.uniform(-.25, .25)) / max(1, n - 1) + seed
        o = add(tuple(x * math.cos(w) for x in a), b, math.sin(w))
        s = rnd.uniform(.38, .72)
        t = KB.unit(add(d, o, rnd.uniform(.6, 1.25) * spread))
        crystal(k, add(add(c, o, r * rnd.uniform(.55, .95)), d, -h * sink * .6), add(add(c, o, r * .7), t, h * s), r * rnd.uniform(.42, .66), W, seed + 11 * i + 3)


def rock(k, base, tip, r, W, seed=1, n=7, flat_=1.0, scale=118.0, blunt=.5, tilt=None):
    """a broken piece of shale from base to tip: uneven sides, a slanting break on top"""
    rnd = random.Random(seed * 17 + 5)
    d = KB.unit(sub(tip, base))
    a = KB.unit(KB.cross(d, (1, 0, 0) if abs(d[0]) < .7 else (0, 1, 0)))
    b = KB.cross(d, a)
    L = dist(base, tip)
    ph = rnd.uniform(0, 6.28)
    ang = [ph + 2 * math.pi * (i + rnd.uniform(-.28, .28)) / n for i in range(n)]
    base_r = [rnd.uniform(.78, 1.14) for _ in range(n)]
    lean = rnd.uniform(0, 6.28)
    steps = [(0.0, 1.0), (.30, .97), (.62, .80), (.90, blunt)]
    if L < 1.2 * r:
        steps = [(0.0, .92), (.45, 1.0), (.88, blunt + .2)]
    rows, uvs = [], []
    u0, v0 = rnd.random(), rnd.random()
    for q, (t, s) in enumerate(steps):
        row, ur = [], []
        for i in range(n + 1):
            j = i % n
            rr = r * s * base_r[j] * (1 + (rnd.uniform(-.09, .09) if i < n else 0))
            tt = t + (.13 * math.cos(ang[j] - lean) if q == len(steps) - 1 else rnd.uniform(-.04, .04) if q and i < n else 0)
            row.append(add(add(add(base, d, L * tt), a, rr * math.cos(ang[j])), b, rr * flat_ * math.sin(ang[j])))
            if i == n:
                row[-1] = row[0]
            ur.append((u0 + 2 * math.pi * r * i / n / scale, v0 - L * t / scale))
        rows.append(row)
        uvs.append(ur)
    top = add(base, d, L * 1.0)
    rows.append([top] * (n + 1))
    uvs.append([(uvs[-1][i][0], uvs[-1][i][1] - r * blunt / scale) for i in range(n + 1)])
    k.put('rock', outward(loft(rows, uvs, W, 17)))


def outcrop(k, c, r, h, n, W, seed=1, deg=None, spread=.5):
    """rocks that stand up out of the ground around c, the largest in the middle; deg: the way they lean"""
    rnd = random.Random(seed)
    for i in range(n):
        w = rnd.uniform(0, 360) if deg is None else deg + rnd.uniform(-70, 70)
        s = 1.0 if i == 0 else rnd.uniform(.42, .78)
        p = add(c, polar(r * (0 if i == 0 else rnd.uniform(.7, 1.3)), 360.0 * i / max(1, n - 1) + rnd.uniform(-20, 20)))
        q = polar(h * s * spread * rnd.uniform(.4, 1.0), w)
        rock(k, (p[0], p[1], c[2] - 8), (p[0] + q[0], p[1] + q[1], c[2] + h * s), r * s * rnd.uniform(.72, .95), W, seed * 13 + i, rnd.choice((6, 7)), .82)


# --------------------------------------------------------------------------- ground works
def ring_of(corners):
    """corners [(radius, degrees)] -> a function: the outline's radius at an angle (straight sides)"""
    pts = [polar(r, d)[:2] for r, d in corners]

    def at(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        best = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            dx, dy = x1 - x0, y1 - y0
            den = c * dy - s * dx
            if abs(den) < 1e-9:
                continue
            t = (x0 * dy - y0 * dx) / den
            u = (x0 * s - y0 * c) / den
            if t > 0 and -1e-6 <= u <= 1 + 1e-6 and (best is None or t > best):
                best = t
        return best
    return at


def poly(n, r, phase=0.0, r2=None):
    """corners of an even polygon; r2: every second corner lies at this radius"""
    return [(r if r2 is None or i % 2 == 0 else r2, phase + 360.0 * i / n) for i in range(n)]


def terrace(k, corners, z0, z1, W, R=None, rim=3.2, slope=.07, band=True, c=(0.0, 0.0), rough=5.0, seed=1, thorns=None, art=True, mid=None):
    """a many-sided stage: walls of shale that lean inwards, a band of burning signs, a bronze edge, the ritual floor.
    corners: [(radius, degrees)]; R: how far the floor's picture reaches, mid: its middle (c, or a place beside the stage)"""
    rnd = random.Random(seed)
    at = ring_of(corners)
    cor = sorted(d % 360.0 for _, d in corners)
    marks = set([0.0, 90.0, 180.0, 270.0])
    for a, b in zip(cor, cor[1:] + [cor[0] + 360.0]):           # a corner, then pieces of about 24 units
        m = max(1, int(round(math.radians(b - a) * at((a + b) / 2) / 30.0)))
        marks |= {round((a + (b - a) * i / m) % 360.0, 4) for i in range(m)}
    marks = sorted(marks)
    marks = [m for i, m in enumerate(marks) if i == 0 or m - marks[i - 1] > .6 or m in cor or m % 90 == 0]
    ring = marks + [360.0]
    wide = max(r for r, _ in corners)
    R = R or wide * 1.02
    h = z1 - z0
    low = 9.0 if band and h > 13 else 0.0
    P = lambda d, s, z, o=0.0: add((c[0], c[1], z), polar(at(d % 360.0) * s + o, d))
    way = [0.0]
    for a, b in zip(ring, ring[1:]):
        way.append(way[-1] + dist(P(a, 1, 0), P(b, 1, 0)))
    jut = {d: rnd.uniform(0, rough) for d in marks}
    jut[360.0] = jut[ring[0]]
    rows, uvs = [], []
    for z, s in ((z0 - 6, 1), (z0 + .5 * (h - low), .55), (z1 - low, 0.0)):
        rows.append([P(d, 1 + slope * (z1 - z) / max(20.0, h), z, jut[d] * s) for d in ring])
        uvs.append([(w / 118.0, -z / 118.0) for w in way])
    k.put('rock', outward(loft(rows, uvs, W, 26)))
    if low:
        times = max(1, round(way[-1] / (low * 26.0)))
        rows = [[P(d, 1, z, .6) for d in ring] for z in (z1 - low, z1)]
        k.put('fit', outward(loft(rows, [[A.uv('signs', times * w / way[-1], v) for w in way] for v in (1, 0)], W, 26)))
    if rim:
        times = max(1, round(way[-1] / (rim * 120.0)))
        prof = [(1.5, -.9), (1.75, .1), (1.2, .85), (0, 1.0), (-1.2, .75), (-1.5, -.2)]
        rows = [[P(d, 1, z1 + y * rim, x * rim) for d in ring] for x, y in prof]
        g = loft(rows, [[A.uv('bronze', times * w / way[-1], v) for w in way] for v in (.02, .3, .55, .72, .85, .99)], W, 40)
        k.put('fit', outward(g))
    if art:
        pts = [(c[0], c[1], z1)] + [P(d, 1, z1) for d in marks]
        m_ = mid or c
        look = lambda x, y: A.uv('floor', min(1.0, abs(x - m_[0]) / R), 1 - min(1.0, abs(y - m_[1]) / R))
        if art == 'rock':
            look = lambda x, y: (x / 118.0, y / 118.0)
        n = len(marks)
        k.put('rock' if art == 'rock' else 'fit', F.part(pts, [look(p[0], p[1]) for p in pts], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], W, 20))
    for d in thorns if thorns is not None else ():
        p = P(d, 1, z1 + rim * .4, rim * 1.2)
        dart(k, p, add(add(p, polar(1, d), rim * 5.5), UP, rim * 2.2), polar(1, d + 90), rim * 1.5, rim * .9, W)
    return at


def stairs(k, r0, r1, z0, z1, half, n, W, deg=0.0, c=(0.0, 0.0), rail=True, foot=True):
    """steps from the ground at r0 up to z1 at r1, with walls and thorned bronze rails beside them"""
    a = math.radians(deg)
    X = lambda x, y, z: (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), z)
    dx, dz = (r0 - r1) / float(n), (z1 - z0) / float(n)
    u0 = lambda y, i: .13 * i + (y + half) / 300.0
    for i in range(n):
        x, z = r0 - dx * i, z0 + dz * i
        rows = [[X(x, y, q) for y in (-half, 0, half)] for q in (z - (4 if i == 0 else 0), z + dz)]
        k.put('fit', flat_strip(rows, [[A.uv('steps', u0(y, i), v) for y in (-half, 0, half)] for v in (.98, .66)], W, X(1, 0, 0), X(0, 0, 0)))
        rows = [[X(q, y, z + dz) for y in (-half, 0, half)] for q in (x + .6, x - dx)]
        k.put('fit', flat_strip(rows, [[A.uv('steps', u0(y, i), v) for y in (-half, 0, half)] for v in (.60, .04)], W, UP, (0, 0, 0)))
    if not rail:
        return
    for s in (1, -1):
        y0, y1 = s * half, s * (half + 9.0)
        prof = [(r0 + 7, z0 - 5), (r0 + 7, z0 + dz * .5 + 4), (r0 - 2, z0 + dz + 5), (r1 + dx * .3, z1 + 5), (r1 - 3, z1 + 5), (r1 - 3, z0 - 5)]
        for y, nn in ((y0, -s), (y1, s)):
            pts = [X(x, y, z) for x, z in prof]
            k.put('rock', flat(pts, [(x / 118.0, -z / 118.0) for x, z in prof], W, sub(X(0, nn, 0), X(0, 0, 0))))
        rows = [[X(x, y, z) for y in (y0, y1)] for x, z in prof[:5]]
        k.put('fit', flat_strip(rows, [[A.uv('bronze', i * .06, v) for v in (.1, .7)] for i in range(5)], W, None, None, s))
        path = [X(r0 + 5, s * (half + 4.5), z0 + dz * .5 + 5.5), X(r0 - 2, s * (half + 4.5), z0 + dz + 7), X(r1 + dx * .3, s * (half + 4.5), z1 + 7), X(r1 - 6, s * (half + 4.5), z1 + 7)]
        bar(k, path, 2.7, W, n=10)
        for i in range(3):
            f = .22 + .28 * i
            p = mix(path[1], path[2], f)
            dart(k, p, add(add(p, UP, 11), sub(X(1, 0, 0), X(0, 0, 0)), 5), sub(X(1, 0, 0), X(0, 0, 0)), 4.0, 2.0, W)
        if foot:
            p = X(r0 + 4, s * (half + 4.5), z0 + dz * .5 + 4)
            star(k, add(p, UP, 11), sub(X(1, 0, 0), X(0, 0, 0)), UP, 11.0, W, long_=1.5)


def runner(k, prof, half, W, deg=0.0, c=(0.0, 0.0), v0=0.0, scale=None):
    """a carpet in the player's colour along prof [(distance from the middle, height)], seen from above"""
    a = math.radians(deg)
    X = lambda x, y, z: (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), z)
    way = sum(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(prof, prof[1:]))
    times = max(1, int(round(way / (scale or 4.0 * half))))     # the picture is twice as long as wide
    one, l, rows, uvs = way / times, 0.0, [], []

    def end():
        if len(rows) > 1:
            k.put('cloth', flat_strip(rows, uvs, W, None))

    def row(x, z, v):
        rows.append([X(x, y, z) for y in (-half, 0, half)])
        uvs.append([A.uv('banner', u, v) for u in (0, .5, 1)])
    row(prof[0][0], prof[0][1], 0.0)
    for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
        d, f = math.hypot(x1 - x0, z1 - z0), 0.0
        while l + d * (1 - f) > one + 1e-6:                     # a new picture begins within this piece
            f += (one - l) / d
            row(x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, 1.0)
            end()
            rows, uvs, l = [], [], 0.0
            row(x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, 0.0)
        l += d * (1 - f)
        row(x1, z1, min(1.0, l / one))
    end()


def flat_strip(rows, uvs, W, normal, origin=None, side=None):
    """a strip that faces a given way (normal, seen from origin), or upwards"""
    g = loft(rows, uvs, W, 30)
    nn = sub(normal, origin) if normal is not None and origin is not None else UP
    s = 0.0
    for t in g.T:
        a, b, c = (g.P[i] for i in t)
        s += KB.dot(KB.cross(sub(b, a), sub(c, a)), nn)
    if s < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-x for x in n) for n in g.N]
    return g


# --------------------------------------------------------------------------- worked parts
def broken_ring(k, c, axis, R, W, parts, r=5.0, wide=1.25, stars=(), spikes=(), ref=(1, 0, 0), size=1.0, star_out=0.0):
    """pieces of a bronze ring around c: parts [(from, to)] in degrees, barbed at their ends; stars [degrees] hang in the
    gaps, spikes [degrees] stand outwards"""
    ax = KB.unit(axis)
    a = KB.unit(add(ref, ax, -KB.dot(ref, ax)))
    b = KB.cross(ax, a)
    P = lambda deg, rad=R: add(add(c, a, rad * math.cos(math.radians(deg))), b, rad * math.sin(math.radians(deg)))
    O = lambda deg: sub(P(deg, 1.0), c)
    for d0, d1 in parts:
        n = max(5, int(abs(d1 - d0) * math.radians(1) * R / 15.0))
        line = Line([P(d0 + (d1 - d0) * i / n) for i in range(n + 1)])
        body = lambda f: r * (.42 + .58 * math.sin(math.pi * f) ** .55)
        bar(k, None, body, W, out=lambda f: O(d0 + (d1 - d0) * f), n=n, wide=wide, line=line)
        for e, s in ((d0, -1), (d1, 1)):
            step = math.degrees(r * 4.6 / R)
            dart(k, P(e), P(e + s * step), O(e), r * 1.75, r * .85, W, .30)
        if abs(d1 - d0) > 40:                                   # a boss in the middle of the longer pieces
            m = (d0 + d1) / 2.0
            star(k, P(m, R + r * .3), O(m), ax, r * 2.4 * size, W, long_=1.2, thick=.5)
    for d in stars:
        star(k, P(d, R + star_out), ax, O(d), r * 3.4 * size, W, long_=1.35, thick=.22)
    for d in spikes:
        dart(k, P(d, R + r * .6), P(d, R + r * 5.0 * size), sub(P(d + 1), P(d)), r * 1.1, r * .7, W)
    return P


def arch(k, c, deg, half, height, W, r=5.0, fill='door', orbs=5, thorns=3, depth=7.0, foot=True, inner=True):
    """a pointed gate that looks towards deg: thorned bronze, a fan of burning eyes under its tip; fill: 'door', 'deep' or None"""
    a = math.radians(deg)
    X = lambda x, y, z: (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), c[2] + z)
    front = sub(X(1, 0, 0), X(0, 0, 0))
    side = lambda s, k_=1.0: [(s * half * k_, -4), (s * half * 1.03 * k_, height * .36), (s * half * .84 * k_, height * .66), (s * half * .40 * k_, height * .88 * (.5 + .5 * k_)), (0, height * (.35 + .65 * k_))]
    for s in (1, -1):
        for k_, rr, x in ((1.0, r, 0.0), (.84, r * .55, -2.0))[:2 if inner else 1]:
            q = side(s, k_)
            out = lambda f, s=s, k_=k_: sub(X(0, s * (1.15 - f), .15 + 1.0 * f), X(0, 0, 0))
            bar(k, [X(x, y, z) for y, z in q], lambda f, rr=rr: rr * (1.12 - .30 * f), W, out=out, n=12, wide=1.3 if k_ == 1 else 1.0)
        line = Line([X(0, y, z) for y, z in side(s)])
        for i in range(thorns):
            f = .30 + .50 * i / max(1, thorns - 1)
            p, w = line.at(f), line.way(f)
            o = KB.unit(add(sub(X(0, s, 0), X(0, 0, 0)), UP, .25 + .7 * f))
            dart(k, add(p, o, r * .4), add(add(p, o, r * 3.6), w, r * 1.6), w, r * .95, r * .7, W)
        if foot:
            rock(k, X(0, s * half, -8), X(-2, s * (half + 2), r * 3.4), r * 2.3, W, int(half) + s, 6, blunt=.75)
    star(k, X(1.0, 0, height + r * 1.8), front, UP, r * 3.0, W, long_=1.6)
    if fill:
        n = 10
        l, r_ = Line([X(-depth * .3, y, z) for y, z in side(-1)]), Line([X(-depth * .3, y, z) for y, z in side(1)])
        rows, uvs = [], []
        for i in range(n + 1):
            p, q = l.at(i / float(n)), r_.at(i / float(n))
            z = (p[2] - c[2]) / float(height)
            w = dist(p, q) / (2.0 * half)
            rows.append([p, mix(p, q, .5), q])
            uvs.append([A.uv('door', .5 + .48 * t * w, 1 - z * .98) if fill == 'door' else (.35 * t * w * half / 60.0, -z * height / 170.0) for t in (-1, 0, 1)])
        for q in (1, -1):
            k.put('fit' if fill == 'door' else 'deep', flat_strip([[add(p, front, -1.0 if q < 0 else 0.0) for p in r] for r in rows], uvs, W, tuple(q * x for x in front), (0, 0, 0)))
    for i in range(orbs):
        t = (i - (orbs - 1) / 2.0) / max(1.0, (orbs - 1) / 2.0)
        w = math.radians(90 - 62 * t)
        p = X(2.0, half * .60 * math.cos(w), height * .50 + height * .20 * math.sin(w))
        ball(k, p, r * (.92 - .20 * abs(t)), W, 'glow', 8, 6)
        k.glint(p, r * (2.3 - .5 * abs(t)), W)
    return X


def banner(k, c, deg, wide, long_, W, W2=None, r=2.0, sway=3.0, seed=0, v=(0.0, 1.0), rod=True, tip=.12):
    """cloth in the player's colour under a bronze rod at c, looking towards deg; W2: the bone of its lower part"""
    a = math.radians(deg)
    X = lambda x, y, z: (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), c[2] + z)
    if rod:
        bar(k, [X(0, -wide * .62, 1), X(0, 0, 0), X(0, wide * .62, 1)], r, W, n=4, out=sub(X(1, 0, 0), X(0, 0, 0)))
        for s in (1, -1):
            dart(k, X(0, s * wide * .60, 1), X(0, s * (wide * .60 + r * 6), 3), UP, r * 2.0, r * 1.1, W)
    nu, nv = 6, 8
    rows, uvs = [], []
    for j in range(nv + 1):
        f = j / float(nv)
        row, ur = [], []
        for i in range(nu + 1):
            u = i / float(nu)
            y = (u - .5) * wide * (1 - .10 * f)
            z = -long_ * f * (1 - tip * abs(2 * u - 1) * f)
            x = r * .9 + sway * f * math.sin(u * 9.0 + seed + 1.2 * f) + sway * .9 * f
            row.append(X(x, y, z))
            ur.append(A.uv('banner', u, v[0] + (v[1] - v[0]) * f))
        rows.append(row)
        uvs.append(ur)
    g = flat_strip(rows, uvs, W, sub(X(1, 0, 0), X(0, 0, 0)), (0, 0, 0))
    if W2:
        z0 = c[2] - long_ * .1
        g.W = [W if p[2] > z0 else W2 for p in g.P]
    k.put('cloth', g)


def stream(k, c, z0, z1, r0, r1, W, col=0, tile=90.0, n=10, turns=2, bulge=0.0, mat='light'):
    """an upright stream of light"""
    m = max(2, int((z1 - z0) / 22))
    u0, u1 = (col + .06) / 8.0, (col + .94) / 8.0
    rows, uvs = [], []
    for i in range(m + 1):
        f = i / float(m)
        r = r0 + (r1 - r0) * f + bulge * math.sin(math.pi * f)
        rows.append([(c[0] + r * math.cos(2 * math.pi * j / n), c[1] + r * math.sin(2 * math.pi * j / n), z0 + (z1 - z0) * f) for j in range(n + 1)])
        uvs.append([(u0 + (u1 - u0) * wave(j / float(n), turns), (z0 + (z1 - z0) * f) / tile) for j in range(n + 1)])
    k.put(mat, outward(loft(rows, uvs, W, 80)))


def ribbon(k, pts, wide, W, col=0, out=(1, 0, 0), tile=110.0, n=12, cross=True):
    """a stream of light along a line, two bands that cross"""
    line = Line(pts)
    wide = fn(wide)
    u0, u1 = (col + .04) / 8.0, (col + .96) / 8.0
    for q in ((0, 1), (1, 0))[:2 if cross else 1]:
        rows, uvs = [], []
        for i in range(n + 1):
            f = i / float(n)
            fr = line.frame(f, out)
            w = wide(f)
            rows.append([spot(fr, -w * q[0], -w * q[1]), spot(fr, w * q[0], w * q[1])])
            uvs.append([(u0, line.length * f / tile), (u1, line.length * f / tile)])
        k.put('light', loft(rows, uvs, W, 80))


def shard(k, c, size, W, seed=1, way=UP):
    """a floating piece of the place: shale above, crystal below"""
    rnd = random.Random(seed)
    d = KB.unit(add(way, (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0)))
    rock(k, c, add(c, d, size * 1.15), size * .52, W, seed, 6, .74, 90.0, .42)
    for i in range(3):
        o = polar(size * .22, 120 * i + 40 * seed)
        crystal(k, add(add(c, o), d, size * .10), add(add(c, o, 1.35), d, -size * rnd.uniform(.35, .75)), size * rnd.uniform(.13, .20), W, seed + i, 5)


def chain(k, p, q, W, link=9.0, r=1.5, sag=0.0):
    """a chain from p to q, its links set across each other"""
    line = Line([p, add(mix(p, q, .5), UP, -sag), q], 40)
    n = max(2, int(round(line.length / (link * 1.35))))
    for i in range(n):
        f = (i + .5) / n
        c, d, o, s = line.frame(f, (1, 0, .3) if abs(line.way(f)[0]) < .8 else (0, 1, .3))
        u = o if i % 2 else s
        pts = [add(add(c, d, link * .86 * math.cos(w)), u, link * .46 * math.sin(w)) for w in [2 * math.pi * j / 8 for j in range(8)]]
        side = KB.cross(d, u)
        ln = Line(pts, 24, True)
        tube(k, 'fit', ln, lambda f_: [(x * r, y * r) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))], lambda f_, g: A.uv('bronze', .25 * f_, wave(g)), W, side, 8, 60, True)


def lamp(k, c, W, h=30.0, seen=None, r=5.5, lean=0.0, deg=0.0):
    """three thorned claws that hold a small light"""
    o = polar(lean, deg)
    bar(k, [add(c, (0, 0, -4)), add(add(c, o, .3), UP, h * .5), add(add(c, o), UP, h)], lambda f: 3.0 - 1.0 * f, W, out=polar(1, deg + 90), n=5)
    p = add(add(c, o), UP, h)
    for i in range(3):
        w = polar(1, 120 * i + deg)
        bar(k, [p, add(add(p, w, r * 1.6), UP, r * .5), add(add(p, w, r * 1.55), UP, r * 1.9), add(add(p, w, r * .55), UP, r * 3.1)], lambda f: 1.9 * (1 - f) + .25, W, out=w, n=6)
    ball(k, add(p, UP, r * 1.35), r * .78, W, 'glow', 8, 6)
    k.glint(add(p, UP, r * 1.35), r * 2.6, W)
    if seen is not None:
        k.put('halo', pane(add(p, UP, r * 1.35), (0, 1, 0), UP, r * 2.1, HALO, {seen: 1.0}))
    return add(p, UP, r * 1.35)


# --------------------------------------------------------------------------- single pieces
def lathe(k, mat, c, prof, W, n=12, region=None, times=1, crease=34, phase=0.0):
    """a turned body: prof [(radius, height above c, v)] from the bottom to the top"""
    look = (lambda u, v: A.uv(region, times * u, v)) if region else (lambda u, v: (times * u, v))
    rows = [[add(c, polar(r, phase + 360.0 * j / n, z)) for j in range(n + 1)] for r, z, _ in prof]
    uvs = [[look(j / float(n), v) for j in range(n + 1)] for _, _, v in prof]
    k.put(mat, outward(loft(rows, uvs, W, crease)))


def disc(k, mat, c, r, W, n=20, scale=120.0, normal=UP, up=None):
    """a flat round face, its picture in the scale of the place"""
    nn = KB.unit(normal)
    a = KB.unit(KB.cross((0, 1, 0), nn)) if up is None else KB.unit(up)
    b = KB.cross(nn, a)
    pts = [add(add(c, a, r * math.cos(2 * math.pi * i / n)), b, r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    uv = [(r * math.cos(2 * math.pi * i / n) / scale, r * math.sin(2 * math.pi * i / n) / scale) for i in range(n)]
    k.put(mat, F.part([c] + pts, [(0.0, 0.0)] + uv, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], W, 20))


def mound(k, prof, W, n=28, seed=1, c=(0.0, 0.0), squash=1.0, mat='rock', crease=20):
    """a heap of broken stone: prof [(radius, height, how uneven)] from the outside inwards"""
    rnd = random.Random(seed)
    rows, uvs = [], []
    for q, (r, z, j) in enumerate(prof):
        row = []
        for i in range(n):
            a = 360.0 * (i + rnd.uniform(-.3, .3)) / n
            p = polar(r + rnd.uniform(-j, j) * 1.3, a)
            row.append((c[0] + p[0], c[1] + p[1] * squash, z + (rnd.uniform(-j, j) if q else 0)))
        row.append(row[0])
        rows.append(row)
        down = 0.0 if not q else down + math.hypot(prof[q][0] - prof[q - 1][0], prof[q][1] - prof[q - 1][1])
        uvs.append([(2 * math.pi * 88.0 * i / n / 110.0, -down / 110.0) for i in range(n + 1)])
    g = loft(rows, uvs, W, crease)
    s = sum(KB.cross(sub(g.P[t[1]], g.P[t[0]]), sub(g.P[t[2]], g.P[t[0]]))[2] for t in g.T)
    if s < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-x for x in nn) for nn in g.N]
    k.put(mat, g)


def nugget(k, c, r, W, seed=1, flat_=.8):
    """a lump of ore full of gold"""
    rnd = random.Random(seed * 7 + 3)
    n, rows, uvs = 7, [], []
    u0, v0 = rnd.uniform(.05, .45), rnd.uniform(.05, .45)
    rad = [rnd.uniform(.8, 1.15) for _ in range(n)]
    for h, s in ((-.8, .0), (-.55, .72), (.05, 1.0), (.55, .74), (.85, .0)):
        row = []
        for j in range(n):
            a = 2 * math.pi * j / n
            q = r * s * rad[j] * rnd.uniform(.92, 1.08)
            row.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a), c[2] + h * r * flat_ + (rnd.uniform(-.08, .08) * r if s else 0)))
        row.append(row[0])
        rows.append(row)
        uvs.append([A.uv('gold', u0 + .5 * j / n, v0 + .25 * (h + 1)) for j in range(n + 1)])
    k.put('fit', outward(loft(rows, uvs, W, 18)))


def sword(k, tip, hilt, side, w, t, W, grip=.20, guard=2.3):
    """a runed blade from its tip to the end of its hilt, `side`: across it; w: half its width at the guard"""
    d = KB.unit(sub(hilt, tip))
    L = dist(tip, hilt)
    s = KB.unit(add(side, d, -KB.dot(side, d)))
    n = KB.cross(d, s)
    B = L * (1 - grip)
    look = [(0, 0), (.04, .17), (.10, .36), (.18, .52), (.26, .62), (.30, .86), (.32, .60), (.46, .60), (.60, .66), (.70, .78), (.77, 1.02), (.80, 1.34), (.82, .84), (.90, .70), (.935, 1.0), (.95, .64), (1.0, .62)]
    for q in (1, -1):
        rows, uvs = [], []
        for f, x in look:
            p = add(tip, d, B * f)
            m, z = min(x * .5, .16), q * t * min(1.0, 6 * f)
            rows.append([add(p, s, -w * x), add(add(p, s, -w * m), n, z), add(add(p, s, w * m), n, z), add(p, s, w * x)])
            uvs.append([A.uv('sword', u, .01 + .97 * f) for u in (.02, .40, .60, .98)])
        g = loft(rows, uvs, W, 24)
        if KB.dot(g.N[len(g.N) // 2], n) * q < 0:
            g.T, g.N = [tr[::-1] for tr in g.T], [tuple(-x for x in nn) for nn in g.N]
        k.put('fit', g)
    p = add(tip, d, B)
    bar(k, [add(add(p, s, -w * guard), d, -w * .5), add(p, s, -w * .8), add(p, d, w * .12), add(p, s, w * .8), add(add(p, s, w * guard), d, -w * .5)], lambda f: w * (.10 + .16 * math.sin(math.pi * f)), W, out=n, n=10, wide=1.1)
    for q in (1, -1):
        dart(k, add(add(p, s, q * w * (guard - .1)), d, -w * .45), add(add(p, s, q * w * (guard + .7)), d, -w * 1.1), d, w * .22, w * .14, W)
    bar(k, [p, add(p, d, L * grip * .82)], w * .17, W, out=n, n=4, form=[(math.cos(a), math.sin(a)) for a in [2 * math.pi * i / 6 for i in range(7)]], region='bronze')
    star(k, add(p, d, L * grip * .90), n, d, w * .62, W, long_=1.25, thick=.4)
    star(k, add(p, n, w * .22), n, d, w * .70, W, long_=1.3, thick=.35)


def tear(k, c, normal, H, Wd, W, seed=1, n=32, glow_=11.0):
    """a rift in the air: an almond with torn edges full of stars, light along its edge"""
    rnd = random.Random(seed)
    nn = KB.unit(normal)
    up = KB.unit(add(UP, nn, -KB.dot(UP, nn)))
    s = KB.cross(up, nn)
    edge = []
    for i in range(n):
        a = 2 * math.pi * i / n
        y = math.sin(a)
        x = math.copysign(abs(math.cos(a)) ** 1.35, math.cos(a)) * (1 + (rnd.uniform(-.24, .24) if i % 2 else rnd.uniform(.02, .16)))
        edge.append((x * Wd, y * H * (1 + (rnd.uniform(-.03, .03)))))
    P = lambda x, y, z=0.0: add(add(add(c, s, x), up, y), nn, z)
    pts = [P(0, 0)] + [P(x, y) for x, y in edge]
    uv = [(0.0, 0.0)] + [(x / 110.0, -y / 110.0) for x, y in edge]
    for q in (1, -1):
        g = F.part(pts, uv, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], W, 20)
        if KB.dot(g.N[0], nn) * q < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-v for v in m) for m in g.N]
        k.put('deep', g)
    way = [0.0]
    ring_ = edge + [edge[0]]
    for a, b in zip(ring_, ring_[1:]):
        way.append(way[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    rows, uvs = [], []
    for (x, y), w in zip(ring_, way):
        d = math.hypot(x / Wd, y / H) or 1
        ox, oy = x / Wd / d, y / H / d
        l = math.hypot(ox, oy) or 1
        rows.append([P(x - ox / l * glow_ * .8, y - oy / l * glow_ * .8, 1.5), P(x + ox / l * glow_ * 1.2, y + oy / l * glow_ * 1.2, 1.5)])
        uvs.append([((3 + .06) / 8.0, w / 90.0), ((3 + .94) / 8.0, w / 90.0)])
    k.put('light', loft(rows, uvs, W, 80))
    return P


# --------------------------------------------------------------------------- movement
SEQS = (('Birth', 60000, False), ('Stand', 6000, True), ('Stand Work', 4000, True), ('Death', 2800, False), ('Decay', 60000, False))
ATTACK = ('Attack', 1000, False)


def spread(seqs):
    """[(name, first, last, loops)] one after the other"""
    out, t = [], 1000
    for n, ms, loops in seqs:
        out.append((n, t, t + ms, loops))
        t += ms + 1000
    return out


class Life(object):
    """key frames over all sequences: birth, work and death as [(share of the sequence, value)], in between the rest value"""

    def __init__(self, b, seqs):
        self.b = b
        self.at = {n: (s, e) for n, s, e, _ in seqs}
        self.order = [n for n, _, _, _ in seqs]

    def keys(self, rest, birth=None, death=None, work=None, extra=None, decay=None):
        out = []
        death = death or [(0, rest)]
        for n in self.order:
            s, e = self.at[n]
            q = {'Birth': birth or [(0, rest)], 'Death': death, 'Decay': decay or [(0, death[-1][1])], 'Stand Work': work or [(0, rest)]}.get(n) or (extra or {}).get(n) or [(0, rest)]
            q = list(q)
            if q[0][0] > 0:
                q = [(0, q[0][1])] + q
            if q[-1][0] < 1:
                q = q + [(1, q[-1][1])]
            last = None
            for f, v in q:
                t = int(round(s + (e - s) * f))
                if last is None or t > last:
                    out.append((t, tuple(float(c) for c in v)))
                    last = t
        return out

    def move(self, birth=None, death=None, rest=(0, 0, 0), **kw):
        return KB.track(b'KGTR', self.keys(rest, birth, death, **kw))

    def size(self, birth=None, death=None, rest=1.0, work=None, extra=None):
        three = lambda q: q and [(f, v if isinstance(v, tuple) else (v, v, v)) for f, v in q]
        rest = rest if isinstance(rest, tuple) else (rest,) * 3
        return KB.track(b'KGSC', self.keys(rest, three(birth), three(death), three(work), {n: three(q) for n, q in (extra or {}).items()}))

    def lean(self, axis, birth=None, death=None, rest=0.0, work=None, extra=None):
        """turns by degrees around one axis"""
        t = lambda q: q and [(f, KB.turned(axis, v)) for f, v in q]
        return KB.track(b'KGRT', self.keys(KB.turned(axis, rest), t(birth), t(death), t(work), {n: t(q) for n, q in (extra or {}).items()}))

    def spin(self, axis, stand=1, work=2, birth=6, death=1, tilt=None):
        """whole turns around an axis in every sequence"""
        def run(n):
            m = max(1, int(abs(n) * 4))
            return [(i / float(m), KB.turned(axis, 360.0 * n * i / m)) for i in range(m + 1)]
        rest = KB.turned(axis, 0)
        return KB.track(b'KGRT', self.keys(rest, run(birth), run(death), run(work), {'Stand': run(stand), 'Attack': [(0, rest)]}))

    def loop(self, ms):
        if ms not in self.b.loops:
            self.b.loops.append(ms)
        return self.b.loops.index(ms)

    def hover(self, size, ms, phase=0.0, axis=UP):
        """floating to and fro for ever"""
        i = self.loop(ms)
        return KB.track(b'KGTR', [(int(ms * j / 8.0), tuple(c * size * math.sin(2 * math.pi * j / 8.0 + phase) for c in axis)) for j in range(9)], 1, i)

    def turning(self, ms, way=1, axis=UP):
        i = self.loop(ms)
        return KB.track(b'KGRT', [(int(ms * j / 4.0), KB.turned(axis, 90.0 * j * way)) for j in range(5)], 1, i)

    def journey(self, pts, ms, phase=0.0, sizes=None, n=12):
        """for ever along places (relative to the pivot) and again from the start; sizes [(share of the way, size)]:
        its tracks for place and size"""
        i = self.loop(ms)
        line = Line(pts)
        big = shape(*(sizes or [(0, 0.0), (.12, 1.0), (.7, .8), (1, 0.0)]))
        turn_ = int(round(ms * (1 - phase))) if phase else ms
        keys = {}
        for j in range(n + 1):
            t = int(ms * j / float(n))
            keys[t] = (t / float(ms) + phase) % 1.0 if t < ms or phase else 1.0
        if phase:
            keys[turn_ - 1], keys[turn_] = 1.0, 0.0
        out = sorted(keys.items())
        return KB.track(b'KGTR', [(t, line.at(f)) for t, f in out], 1, i) + KB.track(b'KGSC', [(t, (big(f),) * 3) for t, f in out], 1, i)

    def sway(self, axis, deg, ms, phase=0.0):
        i = self.loop(ms)
        return KB.track(b'KGRT', [(int(ms * j / 8.0), KB.turned(axis, deg * math.sin(2 * math.pi * j / 8.0 + phase))) for j in range(9)], 1, i)

    def pulse(self, low, high, ms):
        i = self.loop(ms)
        return KB.track(b'KGSC', [(int(ms * j / 8.0), (low + (high - low) * (.5 - .5 * math.cos(2 * math.pi * j / 8.0)),) * 3) for j in range(9)], 1, i)


# --------------------------------------------------------------------------- the skeleton
def _node(name, i, parent, flags, tracks=b''):
    return struct.pack('<I', 96 + len(tracks)) + name.encode('latin1').ljust(80, b'\0') + struct.pack('<iiI', i, parent, flags) + tracks


def blank(name, seqs, spots, box, camera, sounds, motes=()):
    """a model without a body: its sequences, attachment points {name: place}, the events at its death, the box that is
    clicked, the camera of the portrait (from, at, degrees), motes [dict]"""
    zero = struct.pack('<7f', 0, 0, 0, 0, 0, 0, 0)
    s = b''.join(n.encode('latin1').ljust(80, b'\0') + struct.pack('<IIfIfI', a, e, 0.0, 0 if loops else 1, 0.0, 0) + zero for n, a, e, loops in seqs)
    piv = [(0.0, 0.0, 0.0)]
    bone = _node('Root', 0, -1, 0x100) + struct.pack('<ii', -1, -1)
    atch = b''
    for j, (n, p) in enumerate(spots.items()):
        q = _node(n, len(piv), 0, 0x800) + bytes(260) + struct.pack('<I', j)
        atch += struct.pack('<I', len(q) + 4) + q
        piv.append(tuple(float(c) for c in p))
    pre = b''
    texs = [m['picture'] for m in motes]
    texs = sorted(set(texs), key=texs.index)
    for m in motes:
        at = {n: (a, e) for n, a, e, _ in seqs}
        keys = []
        for n, a, e, _ in seqs:
            on = 1.0 if n not in ('Birth', 'Death', 'Decay') else 0.0
            if n == 'Birth':
                keys += [(a, 0.0), (int(a + (e - a) * m.get('from', .86)), 1.0)]
            else:
                keys += [(a, on)]
        vis = b'KP2V' + struct.pack('<IIi', len(keys), 0, -1) + b''.join(struct.pack('<if', t, v) for t, v in keys)
        nd = _node(m['name'], len(piv), 0, 0x1000 | m.get('flags', 0x8000))
        w = m.get('wide', 40.0)
        c = m['colours']
        body = nd + struct.pack('<8f', m['speed'], m.get('vary', .3), m.get('cone', 20.0), m.get('fall', 0.0), m['life'], m['rate'], w, w)
        body += struct.pack('<4I', 1, m.get('rows', 1), m.get('cols', 1), 0) + struct.pack('<2f', 1.0, m.get('mid', .4))
        body += struct.pack('<9f', *[x for q in c for x in q]) + bytes(m.get('alpha', (0, 255, 0))) + struct.pack('<3f', *m['size'])
        n = m.get('rows', 1) * m.get('cols', 1)
        body += struct.pack('<12I', 0, n // 2 if n > 1 else 0, 1, n // 2 if n > 1 else 0, max(0, n - 1), 1, 0, 0, 1, 0, 0, 1)
        body += struct.pack('<iIiI', texs.index(m['picture']), 0, 0, 0) + vis
        pre += struct.pack('<I', len(body) + 4) + body
        piv.append(tuple(float(x) for x in m['at']))
    ev = b''
    d = {n: a for n, a, _, _ in seqs}['Death']
    for n in sounds:
        ev += _node(n, len(piv), 0, 0x400) + b'KEVT' + struct.pack('<IiI', 1, -1, d)
        piv.append((0.0, 0.0, 0.0))
    cl = _node('Collision', len(piv), 0, 0x2000) + struct.pack('<I6f', 0, *box)
    piv.append((0.0, 0.0, 0.0))
    fr, to, deg = camera
    cam = struct.pack('<I', 120) + b'Camera01'.ljust(80, b'\0') + struct.pack('<3f', *fr) + struct.pack('<3f', math.radians(deg), 4000.0, 8.0) + struct.pack('<3f', *to)
    modl = name.encode('latin1').ljust(80, b'\0') + bytes(260) + zero + struct.pack('<I', 150)
    ch = [(b'VERS', struct.pack('<I', 800)), (b'MODL', modl), (b'SEQS', s), (b'MTLS', b''),
          (b'TEXS', b''.join(struct.pack('<I', 0) + t.encode('latin1').ljust(260, b'\0') + struct.pack('<I', 0) for t in texs)),
          (b'GEOS', b''), (b'BONE', bone), (b'ATCH', atch), (b'PIVT', b''.join(struct.pack('<3f', *p) for p in piv))]
    if pre:
        ch.append((b'PRE2', pre))
    ch += [(b'CAMS', cam), (b'EVTS', ev), (b'CLID', cl)]
    return b'MDLX' + b''.join(M._chunk(t, b) for t, b in ch)


class Body(KB.Base):
    """a blank model that grows bones and parts; bones made with face=True always turn towards the eye"""

    def __init__(self, data):
        KB.Base.__init__(self, data)
        self.facing = set()

    def limb(self, name, parent, pivot, *tracks, **kw):
        if kw.get('face'):
            self.facing.add(name)
        return self.bone(name, parent, tuple(float(c) for c in pivot), *tracks)

    def finish(self, info=None):
        d = self.write(1, info)
        out = b'MDLX'
        for t, b in M._chunks(d):
            if t == b'BONE' and self.facing:
                b = bytearray(b)
                for o in M._node_offsets(t, bytes(b)):
                    if bytes(b[o + 4:o + 84]).split(b'\0')[0].decode('latin1') in self.facing:
                        struct.pack_into('<I', b, o + 92, struct.unpack_from('<I', b, o + 92)[0] | 0x8)
                b = bytes(b)
            out += M._chunk(t, b)
        return out


class Kit(object):
    """one building in the making"""

    def __init__(self, name, spots, box, camera, sounds, motes=(), seqs=SEQS, turn=0.0):
        self.seqs = spread(seqs)
        self.b = Body(blank(name, self.seqs, spots, box, camera, sounds, motes))
        self.life = Life(self.b, self.seqs)
        self.parts = {}
        self.turn = turn

    def put(self, mat, g):
        self.parts.setdefault(mat, []).append(g)

    def glint(self, c, r, W):
        """a small glow that faces the usual view of the game (looking down by 56 degrees), without a bone of its own"""
        a, t = math.radians(56.0), math.radians(self.turn)
        see = (math.cos(a) * math.cos(t), -math.cos(a) * math.sin(t), math.sin(a))
        x = KB.unit(KB.cross(UP, see))
        g = pane(add(c, see, r * .45), x, KB.cross(see, x), r, A.uv('orb', 0, 0) + A.uv('orb', 1, 1), W)
        self.put('glint', g)

    def limb(self, name, *tracks, **kw):
        """a bone; at: its pivot, on: the bone it hangs on"""
        return self.b.limb(name, kw.get('on', 0), kw.get('at', (0, 0, 0)), *tracks, face=kw.get('face'))

    def material(self, name):
        b = self.b
        fit, glow = lambda: b.texture(A.FIT, 0, 3), lambda: b.texture(A.GLOW, 0, 3)
        light, deep, cut = lambda: b.texture(A.LIGHT, 0, 3), lambda: b.texture(A.DEEP, 0, 3), lambda: b.texture(A.CRYSTAL, 0, 3)
        return {
            'fit': lambda: b.material((0, 0x0, fit()), (3, 0x1, glow())),
            'cloth': lambda: b.material((0, 0x10, b.texture('', 1)), (2, 0x10, fit()), (3, 0x11, glow())),
            'rock': lambda: b.material((0, 0x0, b.texture(A.ROCK, 0, 3))),
            'stone': lambda: b.material((0, 0x0, b.texture(A.ROCK, 0, 3)), (3, 0x0, b.texture(A.ROCK, 0, 3), -1, .60)),
            'soul': lambda: b.material((0, 0x1, cut()), (3, 0x1, cut(), -1, .75), (3, 0x1, deep(), b.flow(0, -1, 5000), .9)),
            'crystal': lambda: b.material((0, 0x0, cut()), (3, 0x1, cut(), -1, .42), (3, 0x1, deep(), b.flow(0, -1, 9000), .5)),
            'deep': lambda: b.material((0, 0x1, deep(), b.flow(1, 0, 23000)), (3, 0x1, deep(), b.flow(-1, 1, 17000), .7)),
            'halo': lambda: b.material((3, 0x11, light(), -1, .86)),
            'glint': lambda: b.material((3, 0x11, glow())),
            'mist': lambda: b.material((3, 0x11, light(), b.flow(0, -1, 5200), .30)),
            'light': lambda: b.material((3, 0x11, light(), b.flow(0, -1, 2600), .72)),
        }[name]()

    def finish(self, info=None):
        for m in ('rock', 'stone', 'fit', 'cloth', 'crystal', 'soul', 'deep', 'mist', 'light', 'glint', 'halo'):
            if m not in self.parts:
                continue
            mat, some, n = self.material(m), [], 0
            for g in self.parts[m] + [None]:                    # the largest geoset seen working in the game: 16,117 points
                if some and (g is None or n + len(g.P) > 14000):
                    q = KB.join(*some)
                    q.tag = m
                    self.b.add(q, mat)
                    some, n = [], 0
                if g is not None:
                    some.append(g)
                    n += len(g.P)
        return self.b.finish(info)
