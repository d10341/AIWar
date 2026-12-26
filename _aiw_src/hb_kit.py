"""The shapes the Highborne buildings (hb_halls.py) are put together from: stages and stairs of marble, columns with lotus
heads, pointed arcades, windows of coloured glass, ribbed domes, moons of gold, tiled roofs, banners, awnings, water, trees,
statues; and their materials. The pictures are in hb_art.py; the skeleton, the movement and the plain geometry come from
vd_kit.py.

Everything is made in the units of the game (scale 1.0), the front towards +x, the ground at z 0."""
import math
import random
import struct

import forge as F
import hb_art as A
import kitbash as KB
import vd_kit as K
from vd_kit import UP, Line, add, dist, fn, mix, polar, shape, spot, sub, wave

ASHLAR = A.DIR + 'Ashlar.blp'           # violet grey masonry, from hb_build.py
RUNES = A.DIR + 'BombardRunes.blp'      # a circle of blue signs (added), from hb_bombard.py
FLOW = A.DIR + 'ConstructFlow.blp'      # eight streams of light side by side (added), from hb_energy.py
SPAN = {'stone': 128.0, 'ashlar': 118.0, 'roof': 60.0, 'water': 90.0}   # how many units one of the repeating pictures covers
PARTS = {'gore': 8, 'bay': 8, 'shaft': 16, 'frieze': 16, 'lotus': 32, 'steps': 16, 'gold': 16, 'rib': 16, 'awning': 16, 'panel': 16}    # like pieces in a strip


# --------------------------------------------------------------------------- places
def at(c=(0.0, 0.0, 0.0), deg=0.0, size=1.0):
    """a place of its own: X(forwards, to its left, up) -> the point in the building"""
    a = math.radians(deg)
    ca, sa = math.cos(a) * size, math.sin(a) * size
    return lambda x, y, z=0.0: (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z * size)


def way(X, x, y, z=0.0):
    return KB.unit(sub(X(x, y, z), X(0, 0, 0)))


def circle(r, n, phase=0.0, c=(0.0, 0.0)):
    """corners of an even polygon in the plan, counter-clockwise"""
    return [(c[0] + r * math.cos(math.radians(phase + 360.0 * i / n)), c[1] + r * math.sin(math.radians(phase + 360.0 * i / n))) for i in range(n)]


def arc(r, a0, a1, n, c=(0.0, 0.0)):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def box(x0, y0, x1, y1, cut=0.0):
    """a rectangle in the plan, its corners cut off by `cut`"""
    if not cut:
        return [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    return [(x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut), (x0 + cut, y0), (x1 - cut, y0)]


def moved(X, path):
    """a plan drawn in the place X"""
    return [X(x, y)[:2] for x, y in path]


def even_sides(path, most, closed=True):
    """the same polygon with its long sides divided"""
    out = []
    n = len(path)
    for i in range(n if closed else n - 1):
        a, b = path[i], path[(i + 1) % n]
        m = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / most)))
        out += [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(m)]
    return out if closed else out + [path[-1]]


# --------------------------------------------------------------------------- surfaces
def natural(region, high):
    """how long a whole strip is when it is `high` units high"""
    return 1024.0 * high / A.REG[region][4]


def course(k, mat, path, prof, W, region=None, long_=None, closed=True, crease=34, times=None, shift=0.0):
    """a profile [(outwards, height, v)] led around a polygon of the plan (counter-clockwise) with mitred corners, listed so
    that it goes up on the outside. region: a strip, long_: the length of a whole one; else the repeating picture of mat"""
    n = len(path)
    m = []
    for i in range(n):
        a, b, d = path[i - 1], path[i], path[(i + 1) % n]
        e = []
        for p, q in ((a, b), (b, d)):
            l = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
            e.append(((q[1] - p[1]) / l, -(q[0] - p[0]) / l))
        if not closed and i == 0:
            e[0] = e[1]
        if not closed and i == n - 1:
            e[1] = e[0]
        s = 1 + e[0][0] * e[1][0] + e[0][1] * e[1][1]
        m.append(((e[0][0] + e[1][0]) / max(.3, s), (e[0][1] + e[1][1]) / max(.3, s)))
    order = list(range(n)) + ([0] if closed else [])
    l = [0.0]
    for i, j in zip(order, order[1:]):
        l.append(l[-1] + math.hypot(path[i][0] - path[j][0], path[i][1] - path[j][1]))
    if region:
        t = times or max(1, round(l[-1] / (long_ or 200.0) * PARTS[region])) / float(PARTS[region])
        look = lambda w, z, v: A.uv(region, shift + t * w / l[-1], v)
    else:
        s = SPAN[mat]
        t = max(1.0, round(l[-1] / s)) / l[-1] if closed and l[-1] > s * .5 else 1 / s
        look = lambda w, z, v: (shift + w * t, (-z if v is None else v) / s)
    rows = [[(path[i][0] + m[i][0] * o, path[i][1] + m[i][1] * o, z) for o, z, _ in prof] for i in order]
    uvs = [[look(w, z, v) for _, z, v in prof] for w in l]
    k.put(mat, F.loft(rows, uvs, W, True, crease))
    return l[-1]


def turned(k, mat, c, prof, W, n=16, region=None, times=1.0, a0=0.0, a1=360.0, crease=36, shift=0.0, axis=None):
    """a profile [(radius, height above c, v)] that goes up on the outside, turned around the upright through c (or axis)"""
    s = SPAN.get(mat, 100.0)
    look = (lambda f, z, v: A.uv(region, shift + times * f, v)) if region else (lambda f, z, v: (shift + times * f, (-z if v is None else v) / s))
    if axis:
        d = KB.unit(axis)
        x = KB.unit(KB.cross((0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0), d))
        y = KB.cross(d, x)
    else:
        x, y, d = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), UP
    rows, uvs = [], []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        o = tuple(x[j] * math.cos(t) + y[j] * math.sin(t) for j in range(3))
        rows.append([add(add(c, o, r), d, z) for r, z, _ in prof])
        uvs.append([look(i / float(n), z, v) for _, z, v in prof])
    k.put(mat, F.loft(rows, uvs, W, True, crease))


def around(mat, r):
    """how often a repeating picture goes around a radius"""
    return max(1, round(2 * math.pi * r / SPAN[mat]))


def plate(k, mat, X, outline, W, look, mid, x=0.0, back=False):
    """a flat face in the place X that looks along its x axis: outline [(y, z)], look(y, z) -> uv, mid: a point from which
    the whole edge is seen"""
    pts = [mid] + list(outline)
    P = [X(x, y, z) for y, z in pts]
    n = len(outline)
    T = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    g = F.part(P, [look(y, z) for y, z in pts], T, W, 20)
    nn = way(X, -1 if back else 1, 0)
    if sum(KB.dot(q, nn) for q in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-v for v in q) for q in g.N]
    k.put(mat, g)


BEAD = [(math.cos(2 * math.pi * i / 6), math.sin(2 * math.pi * i / 6)) for i in range(7)]
ROUND = [(math.cos(2 * math.pi * i / 8), math.sin(2 * math.pi * i / 8)) for i in range(9)]
RIDGE = [(-.3, -1.0), (.85, -.45), (.85, .45), (-.3, 1.0)]     # open: lies on a surface
THIN = [(-.45, -1.0), (1.0, 0.0), (-.45, 1.0)]                 # the same for a line that is hardly wider than a pixel in the game
WIRE = [(1.0, 0.0), (-.5, .87), (-.5, -.87), (1.0, 0.0)]       # a thin bar that is seen from all sides


def gild(k, pts, r, W, out=UP, n=None, closed=False, form=BEAD, wide=1.0, line=None, region='gold', mat='trim', crease=75, ends=True, span=67.0):
    """a bar of gold along a smooth line; r: half its thickness (a number or a function); wide: times that sideways"""
    line = line or Line(pts, closed=closed)
    r = fn(r)
    n = n or max(4, int(line.length / 14))
    mean = sum(r(i / 8.0) for i in range(9)) / 9.0
    t = max(.03, line.length / (span * max(.5, mean)))
    if closed:
        t = max(1, round(t * 16)) / 16.0
    K.tube(k, mat, line, lambda f: [(x * r(f), y * r(f) * wide) for x, y in form], lambda f, g: A.uv(region, t * f, wave(g)), W, out, n, crease, closed, ends and form not in (RIDGE, THIN) and mean > 1.2)
    return line


def ball(k, c, r, W, region='gilt', n=9, m=5, mat='work', look=None, tall=1.0):
    """a polished ball: the picture shows how it looks from the front and above"""
    a = math.radians(38.0)
    see = look or (lambda q: A.uv(region, .5 + .47 * q[1], .5 - .47 * (q[2] * math.cos(a) - q[0] * math.sin(a))))
    rows, uvs = [], []
    for i in range(n + 1):
        w = 2 * math.pi * i / n
        q = [(math.cos(t) * math.cos(w), math.cos(t) * math.sin(w), math.sin(t)) for t in [math.pi * (j / float(m) - .5) for j in range(m + 1)]]
        rows.append([(c[0] + r * x, c[1] + r * y, c[2] + r * tall * z) for x, y, z in q])
        uvs.append([see(p) for p in q])
    k.put(mat, F.loft(rows, uvs, W, True, 80))


def skinned(k, g, W, region='alabaster', mat='work', m=None):
    """a found shape in one matter: its normals say where on the polished ball each point lies"""
    a = math.radians(24.0)
    q = g.copy()
    if m:
        q = KB.moved(q, m)
    q.UV = [A.uv(region, .5 + .47 * v[1], .5 - .47 * (v[2] * math.cos(a) - v[0] * math.sin(a))) for v in q.N]
    q.W = [dict(W) for _ in q.P]
    k.put(mat, q)


# --------------------------------------------------------------------------- stages and stairs
def stage(k, path, z0, z1, W, R=None, band='frieze', wall='ashlar', high=9.0, rim=2.4, floor='floor', mid=(0.0, 0.0), lean=.05, foot=True, inner=None):
    """a stage: walls of masonry over a moulded foot, a carved band, a nosing of gold, a floor. path: its corners in the
    plan; R: how far the picture of the floor reaches from mid; inner: a hole in the floor (a path of as many corners)"""
    h = z1 - z0
    low = high if band and h > high + 3 else 0.0
    prof = [(2.0 + lean * h, z0 - 6, None)]
    if foot and h - low > 7:
        prof += [(2.0 + lean * h, z0 + 2.6, None), (lean * h * .8, z0 + 5.2, None)]
    prof += [(0.0, z1 - low, None)]
    course(k, wall, path, prof, W, crease=26)
    if low:
        course(k, 'trimc' if band == 'panel' else 'trim', path, [(.7, z1 - low, 1.0), (.7, z1, 0.0)], W, band, natural(band, low), crease=26)
    if rim:
        course(k, 'trim', path, [(.2, z1 - rim * .9, .98), (rim * .9, z1 - rim * .7, .75), (rim * 1.15, z1, .5), (rim * .6, z1 + rim * .55, .25), (-rim * .5, z1 + rim * .5, .05), (-rim * .9, z1 - .2, 0)], W, 'gold', 67.0 * rim * .9, crease=50)
    if not floor:
        return
    n = len(path)
    R = R or max(math.hypot(x - mid[0], y - mid[1]) for x, y in path) * 1.01
    if floor in ('stone', 'ashlar'):
        look, mat = (lambda x, y: (x / SPAN[floor], y / SPAN[floor])), 'paving' if floor == 'stone' else floor
    else:
        look, mat = (lambda x, y: A.uv('floor', min(1.0, abs(x - mid[0]) / R), 1 - min(1.0, abs(y - mid[1]) / R))), 'work'
    p = halved(path, mid)
    n = len(p)
    if inner:
        q = halved(inner, mid)
        assert len(q) == n
        g = F.loft([[(a[0], a[1], z1), (b[0], b[1], z1)] for a, b in zip(p + p[:1], q + q[:1])], [[look(*a), look(*b)] for a, b in zip(p + p[:1], q + q[:1])], W, True, 20)
        k.put(mat, g)
        return
    k.put(mat, F.part([(mid[0], mid[1], z1)] + [(x, y, z1) for x, y in p], [look(*mid)] + [look(x, y) for x, y in p], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], W, 20))


def halved(path, mid):
    """a path with corners where it crosses the upright and the level line through mid (the floor's picture is a quarter)"""
    out = []
    n = len(path)
    for i in range(n):
        a, b = path[i], path[(i + 1) % n]
        out.append(a)
        cut = []
        for j in (0, 1):
            u, v = a[j] - mid[j], b[j] - mid[j]
            if u * v < 0 and abs(u) > 1e-6 and abs(v) > 1e-6:
                cut.append(u / (u - v))
        out += [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in sorted(cut)]
    return out


def flight(k, X, r0, r1, z0, z1, half, n, W, wall=7.0, post='ball', carpet=0.0):
    """steps in the place X from r0 (outside, height z0) up to r1 (height z1), marble cheeks with a coping of gold beside
    them, posts at their foot; carpet: half the width of a runner in the player's colour"""
    dx, dz = (r0 - r1) / float(n), (z1 - z0) / float(n)
    long_ = 300.0
    for i in range(n):
        x, z = r0 - dx * i, z0 + dz * i
        u = lambda y: .17 * i + (y + half) / long_
        ys = (-half, 0.0, half)
        for rows, vs in (([[X(x, y, q) for y in ys] for q in (z - (4 if i == 0 else 0), z + dz)], (.985, .67)), ([[X(q, y, z + dz) for y in ys] for q in (x + .7, x - dx)], (.63, .05))):
            k.put('trim', K.flat_strip(rows, [[A.uv('steps', u(y), v) for y in ys] for v in vs], W, add(way(X, 1, 0), UP), (0, 0, 0)))
    if carpet:
        prof = []
        for i in range(n):
            x, z = r0 - dx * i, z0 + dz * i
            prof += [(x + 1.5, z + .6), (x + 1.3, z + dz + .6)]
        prof.append((r1 - 2, z1 + .6))
        runner(k, X, prof, carpet, W)
    if not wall:
        return
    for s in (1, -1):
        y0, y1 = s * half, s * (half + wall)
        prof = [(r0 + 6, z0 - 5), (r0 + 6, z0 + dz * .6 + 3), (r0 - 1, z0 + dz + 4), (r1 + dx * .4, z1 + 4), (r1 - 3, z1 + 4), (r1 - 3, z0 - 5)]
        for y, nn in ((y0, -s), (y1, s)):
            k.put('stone', K.flat([X(x, y, z) for x, z in prof], [(x / 128.0, -z / 128.0) for x, z in prof], W, way(X, 0, nn)))
        ends = K.flat([X(r0 + 6, y0, z0 - 5), X(r0 + 6, y1, z0 - 5), X(r0 + 6, y1, z0 + dz * .6 + 3), X(r0 + 6, y0, z0 + dz * .6 + 3)], [(0, 0), (.06, 0), (.06, -.08), (0, -.08)], W, way(X, 1, 0))
        k.put('stone', ends)
        rows = [[X(x, y, z) for y in (y0 - s * 1.0, y1 + s * 1.0)] for x, z in prof[1:5]]
        k.put('trim', K.flat_strip(rows, [[A.uv('gold', i * .09, v) for v in (.08, .92)] for i in range(1, 5)], W, None))
        m = (y0 + y1) / 2.0
        gild(k, [X(r0 + 5, m, z0 + dz * .6 + 4), X(r0 - 1, m, z0 + dz + 5), X(r1 + dx * .4, m, z1 + 5), X(r1 - 4, m, z1 + 5)], wall * .30, W, n=6, form=RIDGE)
        if post:
            newel(k, X(r0 + 3, m, z0), wall * .72, z0 * 0 + dz + 13, W, post)


def newel(k, c, r, h, W, top='ball', deg=45.0):
    """a square post with a moulded head; top: ball, lamp, pot, moon or None"""
    X = at(c, deg)
    q = [X(r * 1.42 * math.cos(math.radians(90.0 * i)), r * 1.42 * math.sin(math.radians(90.0 * i)))[:2] for i in range(4)]
    z = c[2]
    course(k, 'stone', q, [(.8, z - 5, None), (.8, z + 3, None), (0, z + 4.5, None), (0, z + h - 3, None)], W, crease=26)
    course(k, 'trim', q, [(0, z + h - 3.4, 1.0), (1.4, z + h - 1.6, .6), (1.4, z + h, .4), (-r, z + h + 1.2, 0)], W, 'gold', 60.0, crease=30)
    p = add(c, UP, h + 1)
    if top == 'ball':
        turned(k, 'trim', p, [(r * .6, 0, 1.0), (r * .32, r * .5, .5), (r * .5, r * .75, .2)], W, 8, 'gold', .25)
        ball(k, add(p, UP, r * 1.5), r * .92, W, 'gilt', 8, 5)
    elif top == 'lamp':
        lantern(k, add(p, UP, r * .2), r * 1.05, W)
    elif top == 'pot':
        pot(k, p, r * 1.2, W)
    elif top == 'moon':
        turned(k, 'trim', p, [(r * .6, 0, 1.0), (r * .25, r * .6, .5), (r * .4, r * .9, .2)], W, 8, 'gold', .25)
        crescent(k, add(p, UP, r * 2.3), (1, 0, 0), UP, r * 1.5, W, n=10)
    return p


def runner(k, X, prof, half, W, scale=None):
    """a carpet in the player's colour along prof [(forwards, height)] in the place X, seen from above"""
    l = sum(math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(prof, prof[1:]))
    times = max(1, int(round(l / (scale or 4.0 * half))))       # the picture is twice as long as wide
    one, d0, rows, uvs = l / times, 0.0, [], []

    def end():
        if len(rows) > 1:
            k.put('workc', K.flat_strip(rows, uvs, W, None))

    def row(x, z, v):
        rows.append([X(x, y, z) for y in (-half, 0, half)])
        uvs.append([A.uv('carpet', u, v) for u in (0, .5, 1)])
    row(prof[0][0], prof[0][1], 0.0)
    for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
        d, f = math.hypot(x1 - x0, z1 - z0), 0.0
        while d0 + d * (1 - f) > one + 1e-6:                    # a new picture begins within this piece
            f += (one - d0) / d
            row(x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, 1.0)
            end()
            rows, uvs, d0 = [], [], 0.0
            row(x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, 0.0)
        d0 += d * (1 - f)
        row(x1, z1, min(1.0, d0 / one))
    end()


# --------------------------------------------------------------------------- columns, arches, walls
def lid(k, c, r, W, region='gilt', n=8):
    """a round piece that closes a hole: of plain gold or marble, or with a burning picture"""
    p = circle(r, n, 180.0 / n, c)
    g = F.part([c] + [(x, y, c[2]) for x, y in p], [A.uv(region, .5, .5)] + [A.uv(region, .5 + .48 * math.cos(2 * math.pi * i / n), .5 + .48 * math.sin(2 * math.pi * i / n)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], W, 20)
    if region in ('gilt', 'alabaster', 'steel'):
        skinned(k, g, W, region)
    else:
        k.put('work', g)


def column(k, c, h, r, W, n=10, foot=True, head=True):
    """a fluted column with a moulded foot and a head of lotus petals; h: its whole height, r: the shaft's radius"""
    f = min(1.0, h / 60.0)
    a, b = (5.0 * f, h - r * 2.3) if head else (5.0 * f, h)
    if r < 3.4:                                                 # a small one: the same outline with fewer rings
        n = min(n, 6)
        if foot:
            turned(k, 'trim', c, [(r * 1.6, -2, 1.0), (r * 1.45, 3.4 * f, .5), (r * .95, a + .6, 0)], W, n, 'gold', .30, crease=70)
        turned(k, 'trim', c, [(r, a, 1.0), (r * .86, b, 0.0)], W, n, 'shaft', 4 / 32.0, crease=70)
        if head:
            turned(k, 'trim', c, [(r * .90, b - .3, 1.0), (r * 1.62, b + r * 1.7, .06)], W, n, 'lotus', 6 / 32.0, crease=70)
            turned(k, 'trim', c, [(r * 1.55, b + r * 1.45, 1.0), (r * 1.7, h - .5, .4), (r * 1.1, h, 0)], W, n, 'gold', .30, crease=50)
            lid(k, add(c, UP, h), r * 1.1, W, n=5)
        return
    if foot:
        turned(k, 'trim', c, [(r * 1.55, -3, 1.0), (r * 1.55, 2.0 * f, .75), (r * 1.22, 3.6 * f, .4), (r * .95, a + .6, 0)], W, n, 'gold', .30, crease=62)
    m = max(4, int(round(n * .8 / 2)) * 2)
    turned(k, 'trim', c, [(r, a, 1.0), (r * .86, b, 0.0)], W, n, 'shaft', m / 32.0, crease=62)
    if head:
        turned(k, 'trim', c, [(r * .90, b - .3, 1.0), (r * 1.02, b + r * .7, .62), (r * 1.62, b + r * 1.7, .06)], W, n, 'lotus', 8 / 32.0, crease=60)
        turned(k, 'trim', c, [(r * 1.4, b + r * 1.45, 1.0), (r * 1.68, h - .5, .4), (r * 1.2, h, 0)], W, n, 'gold', .30, crease=50)
        lid(k, add(c, UP, h), r * 1.2, W, n=6)


def spandrel(k, p, q, spring, tip, top, W, gap=4.0, thick=7.0, n=12, bead=1.3, both=True, mat='stone'):
    """the wall over a pointed arch between two columns that stand at p and q of the plan; the side at the right hand of
    the way from p to q is its outer side"""
    l = math.hypot(q[0] - p[0], q[1] - p[1])
    deg = math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))
    X = at(((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, 0.0), deg)
    o = [(y, z) for y, z in A.ogee(0.0, l / 2.0 - gap, spring, spring, tip, n)][1:-1]
    o = [(-l / 2.0, spring)] + o + [(l / 2.0, spring)]
    s = SPAN[mat]
    for x, sg in ((thick / 2.0, 1), (-thick / 2.0, -1))[:2 if both else 1]:
        rows = [[X(x, y, z), X(x, y, top)] for y, z in o]
        k.put(mat, F.loft(rows, [[(y / s, -z / s), (y / s, -top / s)] for y, z in o], W, sg > 0, 30))
    rows = [[X(-thick / 2.0, y, z), X(thick / 2.0, y, z)] for y, z in o]
    k.put(mat, F.loft(rows, [[(0.0, z / s), (thick / s, z / s)] for _, z in o], W, True, 40))
    if bead:
        for x, sg in ((thick / 2.0, 1), (-thick / 2.0, -1))[:2 if both else 1]:
            gild(k, [X(x, y, z) for y, z in o[1:-1]], bead, W, out=way(X, sg, 0), n=n, ends=False, form=RIDGE if bead > 1.7 else THIN)
    return X


def arcade(k, path, z0, spring, tip, top, W, r=4.0, closed=True, n=8, gap=None, thick=7.0, both=True, columns=True, arch=12, bead=1.3):
    """columns at the corners of the path (counter-clockwise), pointed arches between them"""
    m = len(path)
    if columns:
        for x, y in path:
            column(k, (x, y, z0), spring - z0, r, W, n)
    for i in range(m if closed else m - 1):
        spandrel(k, path[i], path[(i + 1) % m], spring, tip, top, W, gap or r * 1.5, thick, arch, both=both, bead=bead)


def entablature(k, path, z, W, high=9.0, out=1.5, closed=True, region='frieze', inside=0.0, cap=2.4, twosided=False):
    """a carved band with a gold moulding above and below, for the top of a wall or an arcade"""
    mat = 'trimc' if region == 'panel' else 'trim'
    course(k, 'trim', path, [(out - 1.4, z - 1.6, 1.0), (out + .9, z - .6, .3)], W, 'gold', 90.0, closed, 50)
    course(k, mat, path, [(out, z, 1.0), (out, z + high, 0.0)], W, region, natural(region, high), closed, 26)
    course(k, 'trim', path, [(out - .2, z + high - .4, 1.0), (out + cap * 1.25, z + high + cap * .8, .5), (out + cap * .8, z + high + cap * 1.4, .25), (-inside, z + high + cap * 1.4, 0.0)], W, 'gold', 67.0 * cap, closed, 40)
    if twosided:
        back = path[::-1]
        course(k, mat, back, [(out, z, 1.0), (out, z + high, 0.0)], W, region, natural(region, high), closed, 26)
    return z + high + cap * 1.4


def bays(k, path, z0, z1, W, each=1, closed=True, first=0.0):
    """walls with the pictured windows: every side of the polygon shows `each` of them"""
    n = len(path)
    for i in range(n if closed else n - 1):
        a, b = path[i], path[(i + 1) % n]
        m = each if isinstance(each, int) else each[i % len(each)]
        if not m:
            continue
        rows = [[(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, z) for z in (z0, z1)] for f in (0.0, 1.0)]
        u = [first + i / 8.0, first + i / 8.0 + m / 8.0]
        k.put('trim', F.loft(rows, [[A.uv('bay', q, 1.0), A.uv('bay', q, 0.0)] for q in u], W, True, 20))


def outline(w, h, n=22, spring=.535):
    """a pointed arch in (y, z): from its left foot over the tip to the right one, both feet at 0"""
    return A.ogee(0.0, w, 0.0, h * spring, h, n)


def portal(k, X, w, h, W, depth=7.0, picture='door', frame=3.6, n=22, hood=True):
    """a pointed gate that looks along the x axis of the place X, its foot at height 0 there"""
    o = outline(w, h, n)
    pic = {'door': (116.0, 112.0, 168.0, 314.0, 232.0, 320.0), 'window': (48.0, 45.0, 92.0, 172.0, 96.0, 176.0)}[picture]
    look = lambda y, z: A.uv(picture, (pic[0] + y / w * pic[1]) / pic[4], 1 - z / h * pic[3] / pic[5])
    plate(k, 'work', X, o, W, look, (0.0, h * .45))
    rows = [[X(0, y, z), X(depth, y, z)] for y, z in o]
    k.put('stone', F.loft(rows, [[(0, z / 128.0), (depth / 128.0, z / 128.0)] for _, z in o], W, True, 40))
    p = [X(depth, y * (1 + frame * .35 / w), z * (1 + frame * .3 / h)) for y, z in o]
    f_ = way(X, 1, 0)
    K.tube(k, 'stone', Line(p, 60), lambda f: [(-frame, -frame), (frame * .7, -frame * .9), (frame, 0), (frame * .7, frame * .9), (-frame, frame), (-frame, -frame)], lambda f, g: (g * .12, f * 1.6), W, f_, n + 4, 40)
    gild(k, [add(X(depth, y * (1 - frame * .7 / w), z * (1 - frame * .5 / h)), f_, frame * .5) for y, z in o], frame * .34, W, out=f_, n=n, ends=False, form=THIN)
    if hood:
        tip = X(depth + frame * .4, 0, h + frame * 1.2)
        gild(k, [tip, add(tip, UP, h * .10 + 3), add(add(tip, f_, 2.0), UP, h * .17 + 6)], lambda f: frame * .55 * (1 - f) + .3, W, out=f_, n=4)
        ball(k, add(tip, UP, frame * .6), frame * .85, W, 'gilt', 8, 5)


def window(k, X, w, h, W, x=0.0, bead=1.1, sill=True, n=12):
    """a slim pointed window of coloured glass, a little proud of its wall"""
    o = outline(w, h, n)
    look = lambda y, z: A.uv('window', (48 + y / w * 45) / 96.0, 1 - z / h * 172 / 176.0)
    plate(k, 'work', X, o, W, look, (0.0, h * .45), x + .8)
    f_ = way(X, 1, 0)
    gild(k, [X(x + 1.0, y * 1.03, z * 1.01) for y, z in o], bead, W, out=f_, n=n, ends=False, form=THIN)
    if sill:
        gild(k, [X(x + 1.4, -w * 1.25, -.6), X(x + 1.4, w * 1.25, -.6)], bead * 1.5, W, out=f_, n=1, form=RIDGE)


def rose(k, X, r, W, x=0.0, n=24):
    """a round window"""
    o = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    plate(k, 'work', X, o, W, lambda y, z: A.uv('rose', .5 + .487 * y / r, .5 - .487 * z / r), (0.0, 0.0), x + .8)
    f_ = way(X, 1, 0)
    pts = [X(x + 1.0, y * 1.02, z * 1.02) for y, z in o]
    gild(k, pts, r * .06 + .6, W, out=f_, n=n, closed=True, form=RIDGE)


# --------------------------------------------------------------------------- roofs
ONION = [(1.0, 0), (1.05, .06), (1.075, .15), (1.055, .26), (.98, .385), (.845, .515), (.655, .64), (.45, .75), (.275, .84), (.145, .92), (.06, 1.0)]
HELM = [(1.0, 0), (1.0, .10), (.965, .24), (.895, .39), (.785, .54), (.635, .68), (.455, .80), (.27, .90), (.12, .965), (.05, 1.0)]
BULB = [(.78, 0), (.94, .08), (1.06, .18), (1.10, .28), (1.03, .40), (.86, .52), (.62, .635), (.38, .735), (.20, .83), (.09, .92), (.035, 1.0)]


def dome(k, c, r, h, W, form=ONION, gores=8, sides=2, rib=None, mat='trim', a0=0.0, a1=360.0, foot=2.0):
    """a dome of scales between gold ribs, its foot a ring of gold"""
    if r < 30:                                                  # a small one: every second ring
        form, sides = [q for i, q in enumerate(form) if i in (0, 2, 3, 5, 6, 8, len(form) - 1)], 1 if gores >= 8 else sides
    l = [0.0]
    for (a, z), (b, y) in zip(form, form[1:]):
        l.append(l[-1] + math.hypot((a - b) * r, (z - y) * h))
    prof = [(a * r, z * h, 1 - q / l[-1]) for (a, z), q in zip(form, l)]
    n = max(2, int(round(gores * (a1 - a0) / 360.0)))
    turned(k, mat, c, prof, W, n * sides, 'gore', n / 8.0, a0, a1, 70)
    rib = r * .030 + .7 if rib is None else rib
    if rib:
        for i in range(n if a1 - a0 >= 359 else n + 1):
            d = a0 + (a1 - a0) * i / n
            o = polar(1, d)
            gild(k, [add(add(c, o, a * r), UP, z * h) for a, z in form], shape((0, rib), (.6, rib * .8), (1, rib * .45)), W, out=add(o, UP, .7), n=len(form) - 1, form=RIDGE if r > 60 else THIN)
    if foot:
        q = form[0][0] * r
        turned(k, 'trim', c, [(q - foot, -foot * .9, 1.0), (q + foot * 1.2, -foot * .4, .6), (q + foot * .9, foot * .8, .2), (q - foot * .3, foot * 1.1, 0)], W, n * sides, 'gold', max(1, round(2 * math.pi * r / (67.0 * foot) * 16)) / 16.0, a0, a1, 50)
    return add(c, UP, h)


def cone(k, c, r, h, W, n=12, curve=.30, a0=0.0, a1=360.0, eave=2.0, rows=6, ribs=0, mat='roof'):
    """a steep roof of tiles, a little hollow, with a gold edge; its tip a point"""
    prof = [(r * ((1 - f) - curve * f * (1 - f) * (1 - f) * 2.2) + .6 * f, h * f, None) for f in [i / float(rows) for i in range(rows + 1)]]
    l, q = 0.0, []
    for i, (a, z, _) in enumerate(prof):
        if i:
            l += math.hypot(a - prof[i - 1][0], z - prof[i - 1][1])
        q.append((a, z, -l))
    turned(k, mat, c, q, W, n, None, max(1, round(2 * math.pi * r / SPAN['roof'])) * (a1 - a0) / 360.0, a0, a1, 60)
    if eave:
        turned(k, 'trim', c, [(r - eave, -eave * 1.2, 1.0), (r + eave, -eave * .3, .5), (r - eave, eave * 1.2, 0)], W, n, 'gold', max(1, round(2 * math.pi * r / (67.0 * eave) * 16)) / 16.0, a0, a1, 50)
    for i in range(ribs):
        d = a0 + (a1 - a0) * i / ribs
        gild(k, [add(add(c, polar(1, d), a), UP, z) for a, z, _ in prof], lambda f: 1.5 - .8 * f, W, out=add(polar(1, d), UP, .5), n=rows, form=RIDGE)
    return add(c, UP, h)


def gable(k, X, half, front, back, z, rise, W, over=5.0, ends=(True, False), carve='pediment', curve=.14, ridge=2.4, rows=4):
    """a roof with its ridge along the x axis of the place X from back to front, its eaves at height z; the triangle in front
    carries a picture"""
    s = SPAN['roof']
    line = [(half + over, -over * .55)] + [(half * (1 - f), rise * (f - curve * f * (1 - f) * 2.0)) for f in [i / float(rows) for i in range(rows + 1)]]
    l = [0.0]
    for a, b in zip(line, line[1:]):
        l.append(l[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    m = max(1, int((front - back) / 60.0))
    xs = [back - (over if ends[1] else 0) + (front + over - back + (over if ends[1] else 0)) * i / m for i in range(m + 1)]
    for sg in (1, -1):
        rows_ = [[X(x, sg * y, z + h) for y, h in line] for x in xs]
        k.put('roof', F.loft(rows_, [[(sg * x / s, -q / s) for q in l] for x in xs], W, sg < 0, 40))
        gild(k, [X(x, sg * (half + over), z - over * .55) for x in (xs[0], xs[-1])], 1.7, W, n=2)
    for x, sg, on in ((front + over, 1, ends[0]), (back - over, -1, ends[1])):
        if not on:
            continue
        f_ = way(X, sg, 0)
        for t in (1, -1):                                       # the boards along the slopes
            gild(k, [X(x, t * y, z + h + .6) for y, h in line], 2.3, W, out=f_, n=len(line) + 1, wide=1.2)
        q = [(-half, 0.0)] + [(-y, h) for y, h in line[2:]] + [(y, h) for y, h in line[-2:0:-1]]
        look = lambda y, h: A.uv(carve, .5 + sg * y / half * .5, 1 - min(1.0, h / (half * 1.0)) * .985) if carve else (y / 128.0, -h / 128.0)
        plate(k, 'work' if carve else 'stone', lambda a, b, d: X(a, b, z + d), q, W, look, (0.0, rise * .25), x - sg * over * .8, sg < 0)
        course_ = [X(x - sg * over * .5, -half - over * .4, z - 1.0), X(x - sg * over * .5, half + over * .4, z - 1.0)]
        gild(k, course_, 2.2, W, out=f_, n=3)
        tip = X(x, 0, z + rise)
        gild(k, [add(tip, UP, -2), add(add(tip, f_, 3.0), UP, 7), add(add(tip, f_, 1.0), UP, 15)], lambda f: 2.6 * (1 - f) + .3, W, out=f_, n=4)
    gild(k, [X(x, 0, z + rise + 1.0) for x in xs], ridge, W, n=max(2, m), form=ROUND)
    return z + rise


# --------------------------------------------------------------------------- gold
def crescent(k, c, normal, up, R, W, open_=96.0, thick=.24, deep=.55, n=18, mat='trim', region='gold', tilt=0.0):
    """a moon of gold: its horns point towards up; thick: its breadth in the middle, deep: its depth, shares of R"""
    nn = KB.unit(normal)
    u = KB.unit(add(up, nn, -KB.dot(up, nn)))
    s = KB.cross(u, nn)
    a = open_ / 2.0 + tilt
    P = lambda d, q=1.0: add(add(c, u, R * q * math.cos(math.radians(d))), s, R * q * math.sin(math.radians(d)))
    r = lambda f: R * thick * .5 * max(.03, math.sin(math.pi * min(1, max(0, f)))) ** .72
    line = Line([P(a + (360.0 - 2 * a) * i / 24.0, 1 - thick * .5 * math.sin(math.pi * i / 24.0)) for i in range(25)], 96)
    t = Tray()
    gild(t if region == 'gold' and R > 8 else k, None, r, W, out=lambda f: sub(P(a + (360.0 - 2 * a) * f), c), n=n, line=line, wide=deep, form=ROUND if R > 14 else BEAD if R > 7 else WIRE, mat=mat, region=region, span=60.0)
    for g in t.parts:                                           # the great ones are polished
        skinned(k, g, W, 'gilt')
    return P


def star(k, c, normal, up, R, W, n=4, inner=.26, thick=.18, long_=1.0, region='gilt', mat='work'):
    """a star of gold, both its sides raised"""
    nn = KB.unit(normal)
    u = KB.unit(add(up, nn, -KB.dot(up, nn)))
    s = KB.cross(u, nn)
    P, T = [add(c, nn, thick * R), add(c, nn, -thick * R)], []
    for i in range(2 * n):
        a = math.pi * i / n
        r = R * (1.0 if i % 2 == 0 else inner)
        P.append(add(add(c, u, r * math.cos(a) * (long_ if i % n == 0 else 1.0)), s, r * math.sin(a)))
    for i in range(2 * n):
        T += [(0, 2 + i, 2 + (i + 1) % (2 * n)), (1, 2 + (i + 1) % (2 * n), 2 + i)]
    g = K.outward(F.part(P, [(0.0, 0.0)] * len(P), T, W, 10))
    skinned(k, g, W, region, mat)


def spike(k, c, h, W, r=3.0, top='moon', n=8, turn=0.0):
    """the gold needle on a roof: beads that grow smaller, then a moon, a star, a stone or a ball; h: its whole height"""
    q = [(r * 1.5, -r * .6, 1.0), (r * 1.7, r * .1, .7), (r * .8, r * .9, .4), (r * .6, h * .16, .2), (r * 1.15, h * .23, .5), (r * .55, h * .30, .8), (r * .42, h * .42, .5), (r * .78, h * .47, .3), (r * .34, h * .53, .5)]
    small = h < 48
    if small:
        n, q = min(n, 5), [q[0], q[1], q[3], q[4], q[6]]
    if top in ('point', 'ball', 'gem'):
        q += [(r * .26, h * .74, .3)]
    q += [(r * .10, h * (1.0 if top == 'point' else .80 if top == 'gem' else .86 if top == 'ball' else .60), 0.0)]
    turned(k, 'trim', c, q, W, n, 'gold', .25, crease=60)
    a = math.radians(turn)
    f_ = (math.cos(a), math.sin(a), 0.0)
    if top == 'moon':
        R = h * .20
        crescent(k, add(c, UP, h * .58 + R), f_, UP, R, W, n=9 if small else 16, thick=.30, deep=.75)
        ball(k, add(c, UP, h * .58 + R * 1.28), R * .36, W, 'violet', 6 if small else 8, 4 if small else 6)
    elif top == 'star':
        star(k, add(c, UP, h * .78), f_, UP, h * .15, W, long_=1.5)
    elif top == 'gem':
        gem(k, add(c, UP, h * .74), add(c, UP, h), h * .07 + .8, W, 3)
    elif top == 'ball':
        ball(k, add(c, UP, h * .88), h * .10, W, 'gilt', 8, 6)


def rib(k, pts, r, W, out, n=12, wide=.42):
    """a swept rib of ivory: a spine of gold outside, inlays in the player's colour on its flanks, burning signs inside.
    r: half its breadth from the inside to the outside, a number or a function; out: a direction or a function"""
    line = Line(pts)
    r = fn(r)
    t = line.length / (32.0 * sum(r(i / 8.0) for i in range(9)) / 9.0)
    q = [(1.0, 0.0), (.72, .62), (.38, 1.0), (-.62, .92), (-1.0, .45), (-1.0, -.45), (-.62, -.92), (.38, -1.0), (.72, -.62), (1.0, 0.0)]
    v = [.02, .16, .24, .70, .99, .99, .70, .24, .16, .02]
    K.tube(k, 'trimc', line, lambda f: [(x * r(f), y * r(f) * wide) for x, y in q], lambda f, g: A.uv('rib', t * f, v[int(round(g * 9))]), W, out, n, 40)
    return line


def _arch(f):
    """half the breadth of the pointed field at the foot of a gore at the share f of its height, in pixels of the picture"""
    o = [(x, y) for x, y in A.ogee(64, 45, -4, 30, 84) if x <= 64]
    y = 84.0 * f
    for (a, p), (b, q) in zip(o, o[1:]):
        if p <= y <= q:
            return 64 - (a + (b - a) * (y - p) / max(1e-6, q - p))
    return 45.0 if f < .5 else 0.0


def petal(k, X, spine, half, W, thick=1.8, across=4, cup=.30, edge=.95, n=7, gores=(0,), painted=True):
    """a broad petal in the place X: spine [(outwards, up)] from its foot to its tip, half: half its breadth, a function of the
    way along it; cup: how far its sides bend inwards; outside it is enamelled like the foot of a dome, inside marble, a line
    of gold runs along its edge"""
    line = Line([(x, 0.0, z) for x, z in spine])
    half = fn(half)
    rows, left, right = [], [], []
    for i in range(n + 1):
        f = i / float(n)
        p, d = line.at(f), line.way(f)
        o = (d[2], -d[0])                                       # square to the spine, away from the middle
        h, r, back = half(f), [], []
        for j in range(across + 1):
            u = 2.0 * j / across - 1
            b = -cup * h * u * u
            r.append(X(p[0] + o[0] * b, h * u, p[2] + o[1] * b))
            t = thick * (1 - .7 * u * u) * (1 - .6 * f)
            back.append(X(p[0] + o[0] * (b - t), h * u * .985, p[2] + o[1] * (b - t)))
        rows.append((r, back[::-1]))
        left.append(r[0])
        right.append(r[-1])
    if painted:
        look = [[A.uv('gore', (64 + (2.0 * j / across - 1) * _arch(.96 * i / n)) / 1024.0, 1 - .96 * i / n * 84 / 192.0) for j in range(across + 1)] for i in range(n + 1)]
        k.put('trim', F.loft([r for r, _ in rows], look, W, False, 70))
    else:
        skinned(k, F.loft([r for r, _ in rows], [[(0.0, 0.0)] * (across + 1) for _ in rows], W, False, 70), W)
    skinned(k, F.loft([r for _, r in rows], [[(0.0, 0.0)] * (across + 1) for _ in rows], W, False, 70), W)
    if edge:
        tip = [mix(left[-1], right[-1], .5)]
        gild(k, left[:-1] + tip + right[:-1][::-1], edge, W, out=way(X, 1, 0), n=2 * n, form=WIRE, ends=False)


def slab(k, X, wide, high, W, region, x=0.0, thick=0.0, mat='work', turn=False, shape_=None, back=True):
    """a picture on a flat piece in the place X, its middle at the origin there, seen from the front (and the back)"""
    q = shape_ or [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]
    o = [(y * wide, z * high) for y, z in q]
    look = (lambda y, z: A.uv(region, .5 - z / high, .5 + y / wide)) if turn else (lambda y, z: A.uv(region, .5 + y / wide, .5 - z / high))
    plate(k, mat, X, o, W, look, (0.0, 0.0), x + thick / 2.0)
    if back:
        plate(k, mat, X, o, W, look, (0.0, 0.0), x - thick / 2.0, True)
        if thick:                                               # its edge
            e = o + o[:1]
            k.put('trim', F.loft([[X(x + thick / 2.0, y, z), X(x - thick / 2.0, y, z)] for y, z in e], [[A.uv('gold', .02 * i, .3), A.uv('gold', .02 * i, .5)] for i in range(len(e))], W, False, 30))


# --------------------------------------------------------------------------- light and stones
HALO, BEAM, STAR = (.004, .004, .496, .496), (.504, .004, .746, .996), (.004, .504, .496, .996)
LAMP, WELL = (.756, .006, .994, .244), (.756, .256, .994, .494)
SHINE = {'amber': LAMP, 'fire': LAMP, 'moon': WELL, 'blue': WELL}         # the light of a burning region


class Tray(object):
    """collects the parts another kit makes"""

    def __init__(self):
        self.parts = []

    def put(self, mat, g):
        self.parts.append(g)


def gem(k, base, tip, r, W, seed=1, n=6, foot=.72, blue=False, mat='crystal'):
    """a cut crystal"""
    t = Tray()
    K.crystal(t, base, tip, r, W, seed, n, foot)
    for g in t.parts:
        g.UV = [(u, .5 * v + (.5 if blue else 0.0)) for u, v in g.UV]
        k.put(mat, g)


def shard(k, c, h, r, W, seed=1, n=6, blue=False, up=UP):
    """a crystal pointed at both ends, c its middle"""
    gem(k, add(c, up, -h * .05), add(c, up, h * .58), r, W, seed, n, 1.0, blue)
    gem(k, add(c, up, .02 * h), add(c, up, -h * .42), r, W, seed, n, 1.0, blue)


def cluster(k, c, normal, h, r, n, W, seed=1, blue=False, spread=.62):
    t = Tray()
    K.cluster(t, c, normal, h, r, n, W, seed, spread)
    for g in t.parts:
        g.UV = [(u, .5 * v + (.5 if blue else 0.0)) for u, v in g.UV]
        k.put('crystal', g)


def light(k, c, r, bone, box_=HALO, mat='halo', tall=1.0):
    """a glow on a bone that always faces the eye"""
    g = K.pane(c, (0, 1, 0), UP, r, box_, {bone: 1.0})
    if tall != 1.0:
        g.P = [(x, y, c[2] + (z - c[2]) * tall) for x, y, z in g.P]
    k.put(mat, g)


def beam(k, c, h, r, W, n=3, r1=None):
    """a shaft of light that stands on c"""
    u0, v0, u1, v1 = BEAM
    r1 = r if r1 is None else r1
    for i in range(n):
        o = polar(1, 180.0 * i / n)
        g = KB.Geo()
        g.P = [add(c, o, -r), add(c, o, r), add(add(c, o, r1), UP, h), add(add(c, o, -r1), UP, h)]
        g.UV, g.T = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], [(0, 1, 2), (0, 2, 3)]
        g.N, g.W, g.mat, g.lod = [UP] * 4, [dict(W)] * 4, 0, 0
        k.put('beam', g)


def runes(k, c, r, W, normal=UP):
    """the circle of signs, lying on the floor"""
    k.put('runes', K.pane(c, (0, 1, 0), (-1, 0, 0) if normal == UP else UP, r, (.004, .004, .996, .996), W))


def lantern(k, c, r, W, glow=True, region='amber', cap=True, n=6):
    """a small lamp that stands on c (or hangs with its foot there)"""
    small = r < 6.5
    n = 5 if small else n
    turned(k, 'trim', c, [(r * .5, 0, 1.0), (r * .85, r * .25, .5)] + ([] if small else [(r * .6, r * .5, .1)]), W, n, 'gold', .2, crease=70)
    ball(k, add(c, UP, r * 1.25), r * .80, W, region, 6 if small else 9, 4 if small else 6, tall=1.15)
    if cap:
        turned(k, 'trim', c, [(r * .95, r * 1.86, 1.0)] + ([] if small else [(r * .82, r * 2.1, .6)]) + [(r * .34, r * 2.45, .3), (r * .12, r * 3.1, 0)], W, n, 'gold', .2, crease=70)
        for i in range(0 if small else 3):
            o = polar(1, 120.0 * i + 60)
            gild(k, [add(add(c, o, r * .7), UP, r * .3), add(add(c, o, r * 1.02), UP, r * 1.2), add(add(c, o, r * .8), UP, r * 1.95)], r * .09, W, out=o, n=3, ends=False, form=WIRE)
    if glow:
        k.glint(add(c, UP, r * 1.25), r * 2.7 * glow, W, SHINE.get(region, HALO))
    return add(c, UP, r * 1.25)


def hook(k, c, h, W, deg=0.0, reach=11.0, r=1.7, size=4.4, region='amber'):
    """a tall pole that bends over and carries a lantern on a chain"""
    X = at(c, deg)
    turned(k, 'trim', c, [(r * 3.2, -3, 1.0), (r * 3.2, 1.6, .7), (r * 1.15, 6, 0)], W, 6, 'gold', .3, crease=62)
    gild(k, [X(0, 0, 2), X(-.6, 0, h * .5), X(0, 0, h * .84), X(reach * .35, 0, h * .985), X(reach * .85, 0, h * .97), X(reach * 1.12, 0, h * .89), X(reach * .92, 0, h * .84)], lambda f: r * (1.15 - .75 * f), W, out=way(X, 0, 1), n=9, form=WIRE)
    p = X(reach * .86, 0, h * .965)
    gild(k, [p, add(p, UP, -h * .06 - 2)], .5, W, out=way(X, 0, 1), n=1, ends=False, form=WIRE)
    return lantern(k, add(p, UP, -h * .06 - 2 - size * 3.1), size, W, region=region)


# --------------------------------------------------------------------------- cloth
def banner(k, X, wide, long_, W, W2=None, r=1.8, sway=2.6, seed=0, rod=True, tail=.14, nu=4, nv=6):
    """cloth in the player's colour that hangs from a gold rod at the place X, looking along its x axis; W2: the bone of its
    lower part"""
    f_ = way(X, 1, 0)
    if rod:
        gild(k, [X(0, -wide * .60, 0), X(0, wide * .60, 0)], r, W, out=f_, n=1)
        for s in (1, -1):
            ball(k, X(0, s * wide * .62, 0), r * 1.7, W, 'gilt', 6, 4)
    rows, uvs = [], []
    for j in range(nv + 1):
        f = j / float(nv)
        row, ur = [], []
        for i in range(nu + 1):
            u = i / float(nu)
            y = (u - .5) * wide
            z = -long_ * f + (tail * long_ * abs(2 * u - 1) if j == nv else 0)
            row.append(X(r * .9 + sway * f * math.sin(u * 8.0 + seed + 1.2 * f) + sway * .7 * f, y, z - r * .3))
            ur.append(A.uv('banner', u, -z / long_))
        rows.append(row)
        uvs.append(ur)
    g = K.flat_strip(rows, uvs, W, f_, (0, 0, 0))
    if W2:
        top = X(0, 0, -long_ * .1)[2]
        g.W = [dict(W) if p[2] > top else dict(W2) for p in g.P]
    k.put('cloth', g)


def awning(k, X, half, long_, W, drop=9.0, z0=0.0, z1=-10.0, n=3, sag=.10, u=1.0, taper=1.0):
    """a striped cloth from the edge at the place X (height z0) out to long_ (height z1), its fringed hem hanging down"""
    rows, uvs = [], []
    m = max(2, int(round(half / 10.0)))
    for i in range(n + 2):
        f = min(1.0, i / float(n))
        x = long_ * f + (1.0 if i > n else 0)
        z = z0 + (z1 - z0) * f - sag * long_ * math.sin(math.pi * f) - (drop if i > n else 0)
        w = half * (1 + (taper - 1) * f)
        rows.append([X(x, -w + 2 * w * j / m, z) for j in range(m + 1)])
        uvs.append([A.uv('awning', u * j / m * half / 128.0 * 2, .60 * f if i <= n else 1.0) for j in range(m + 1)])
    k.put('cloths', K.flat_strip(rows, uvs, W, UP, (0, 0, 0)))


def tent(k, c, r0, r1, z0, z1, W, n=8, drop=8.0, phase=0.0, sag=.12, repeat=None):
    """a round striped awning: from the ring r0 at height z0 out and down to r1 at height z1, a fringe below"""
    prof = []
    for i in range(4):
        f = i / 3.0
        prof.append((r0 + (r1 - r0) * f, z0 + (z1 - z0) * f - sag * (r1 - r0) * math.sin(math.pi * f), .62 * f))
    prof.append((r1 + .8, z1 - drop, 1.0))
    t = repeat or max(1, round(2 * math.pi * r1 / 140.0 * 8)) / 8.0
    turned(k, 'cloths', c, prof[::-1], W, n, 'awning', t, phase, phase + 360.0, 50)


# --------------------------------------------------------------------------- water and leaves
def pool(k, c, r, W, n=20, mat='water', scale=70.0, path=None):
    """a sheet of water"""
    p = path or circle(r, n, 0, c)
    m = len(p)
    k.put(mat, F.part([(c[0], c[1], c[2])] + [(x, y, c[2]) for x, y in p], [(c[0] / scale, c[1] / scale)] + [(x / scale, y / scale) for x, y in p], [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)], W, 20))


def falls(k, pts, wide, W, out, n=8, scale=46.0, mat='fall', across=3):
    """water that runs down along a line; out: the side one looks at"""
    line = Line(pts)
    wide = fn(wide)
    rows, uvs = [], []
    for i in range(n + 1):
        f = i / float(n)
        p, d, o, s = line.frame(f, out)
        w = wide(f)
        rows.append([add(add(p, s, w * (2.0 * j / across - 1)), o, 1.5 * math.sin(math.pi * j / across)) for j in range(across + 1)])
        uvs.append([(w * (2.0 * j / across - 1) / scale, line.length * f / scale) for j in range(across + 1)])
    k.put(mat, F.loft(rows, uvs, W, True, 60))


def basin(k, c, r, h, W, n=16, wall=4.0, water=True, foot=None, region='lotus'):
    """a round basin with petals around its bowl, a gold lip and water in it; c: the middle of its foot"""
    f = foot if foot is not None else r * .55
    turned(k, 'trim', c, [(f, 0, 1.0), (f * 1.1 + (r - f) * .35, h * .38, .60), (r * .97, h * .82, .10), (r, h - 1, .02)], W, n, region, max(1, round(2 * math.pi * r / natural(region, h * 1.1) * 32)) / 32.0, crease=60)
    turned(k, 'trim', c, [(r - .4, h - 1.6, 1.0), (r + 1.8, h - .6, .7), (r + 1.8, h + .8, .4), (r - 1.0, h + 1.6, .2), (r - wall, h + .8, .05), (r - wall - .6, h - 3.4, 0)], W, n, 'gold', max(1, round(2 * math.pi * r / 130.0 * 16)) / 16.0, crease=50)
    if water:
        pool(k, add(c, UP, h - 1.4), r - wall, W, n)


def card(k, c, wide, high, region, W, degs=(0, 90), lean=0.0, drop=False):
    """leaves on upright cards through c (drop: they hang from it)"""
    for d in degs:
        o, q = polar(1, d), polar(lean, d + 90)
        z0, z1 = (-high, 0.0) if drop else (0.0, high)
        P = [add(add(c, o, -wide / 2.0), UP, z0), add(add(c, o, wide / 2.0), UP, z0), add(add(add(c, o, wide / 2.0), q), UP, z1), add(add(add(c, o, -wide / 2.0), q), UP, z1)]
        g = KB.Geo()
        g.P, g.UV = P, [A.uv(region, 0, 1), A.uv(region, 1, 1), A.uv(region, 1, 0), A.uv(region, 0, 0)]
        n = KB.unit(add(polar(1, d - 90), UP, .9))
        g.T, g.N, g.W, g.mat, g.lod = [(0, 1, 2), (0, 2, 3)], [n] * 4, [dict(W)] * 4, 0, 0
        k.put('leaf', g)


def cypress(k, c, h, r, W, seed=1, n=7):
    """a slim cypress: a body with leaves around its edge"""
    rnd = random.Random(seed)
    prof = [(.30, .04), (.86, .13), (1.0, .26), (.90, .45), (.70, .64), (.43, .82), (.05, 1.0)]
    rows, uvs = [], []
    lump = [rnd.uniform(.86, 1.14) for _ in range(n)]
    for i in range(n + 1):
        d = 360.0 * i / n + 31 * seed
        rows.append([add(add(c, polar(1, d), r * .80 * a * lump[(i + j) % n]), UP, h * z) for j, (a, z) in enumerate(prof)])
        u = .36 + .28 * wave(i / float(n), 2)
        uvs.append([A.uv('cypress', u, 1 - (.10 + .84 * z)) for _, z in prof])
    k.put('leaf', F.loft(rows, uvs, W, True, 80))
    card(k, c, r * 2.6, h * 1.05, 'cypress', W, (20 + 40 * seed, 80 + 40 * seed, 140 + 40 * seed))
    turned(k, 'work', c, [(r * .16, -2, None), (r * .13, h * .10, None)], W, 5)


def eye(k):
    """how the player looks at the building: (towards the eye, to the right, up)"""
    a, t = math.radians(56.0), math.radians(k.turn)
    see = (math.cos(a) * math.cos(t), -math.cos(a) * math.sin(t), math.sin(a))
    right = KB.unit(KB.cross(UP, see))
    return see, right, KB.cross(see, right)


ROSES = (.5, .53, .465, .405)                                   # the round bush in its picture: middle, half width and height


def cushion(k, c, r, h, W, region, seed=1, n=9, m=5, reach=1.0, low=-.30, mat='leaf', shift=(0.0, 0.0), rough=.12, face=False):
    """a round, uneven mass of leaves; the picture lies around it as the player sees it: its middle in the middle, its edge
    where the mass ends, mirrored on the far side. reach: the share of the picture that is used; face: the whole picture
    stands before it, for the leaves of its outline"""
    rnd = random.Random(seed)
    mid, half = (ROSES[:2], ROSES[2:]) if region == 'bush' else ((.5 + shift[0], .5 + shift[1]), (.5, .5))
    see, right, up = eye(k)
    lump = [[rnd.uniform(1 - rough * 1.08, 1 + rough) if 0 < j < m else 1.0 for j in range(m + 1)] for _ in range(n)]
    rows, uvs = [], []
    for i in range(n + 1):
        w = math.radians(360.0 * i / n + 23 * seed)
        row, ur = [], []
        for j in range(m + 1):
            t = math.pi * (low + (.5 - low) * j / m)
            x, y, z = math.cos(t) * math.cos(w), math.cos(t) * math.sin(w), math.sin(t)
            s = lump[i % n][j]
            row.append((c[0] + r * x * s, c[1] + r * y * s, c[2] + h * z * s))
            q = KB.unit((x, y, z * r / h)) if mat == 'leaf' else (x, y, z)      # cut out leaves: the edge is the outline
            a, b = KB.dot(q, right), KB.dot(q, up)
            far = 1 - abs(1 - math.acos(max(-1.0, min(1.0, KB.dot(q, see)))) / (math.pi / 2))
            f = reach * far / max(1e-6, math.hypot(a, b))
            ur.append(A.uv(region, min(1.0, max(0.0, mid[0] + f * a * half[0])), min(1.0, max(0.0, mid[1] - f * b * half[1]))))
        rows.append(row)
        uvs.append(ur)
    k.put(mat, F.loft(rows, uvs, W, True, 80))
    if face:
        o = add(c, see, r * .72)
        x, y = r * 1.12 / half[0] * .5, math.hypot(r * see[2], h * up[2]) * 1.12 / half[1] * .5
        g = KB.Geo()
        g.P = [add(add(o, right, u * x), up, v * y) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g.UV = [A.uv(region, u, v) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))]
        g.N = [KB.unit(add(add(add(see, UP, .3), right, .35 * u), up, .35 * v)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g.W, g.T, g.mat, g.lod = [dict(W)] * 4, [(0, 1, 2), (0, 2, 3)], 0, 0
        k.put('leaf', g)


def bush(k, c, r, W, seed=1):
    """a round bush of roses"""
    cushion(k, add(c, UP, r * .35), r, r * .92, W, 'bush', seed, 9, 5, face=True)


def pot(k, c, r, W, plant='bush', seed=1):
    """an ivory vase with a plant"""
    turned(k, 'trim', c, [(r * .5, 0, 1.0), (r * .9, r * .5, .55), (r * 1.0, r * .95, .05)], W, 8, 'lotus', .25, crease=60)
    turned(k, 'trim', c, [(r * .98, r * .9, .9), (r * 1.18, r * 1.05, .5), (r * .7, r * 1.15, 0)], W, 8, 'gold', .3)
    if plant == 'bush':
        bush(k, add(c, UP, r * 1.0), r * 1.35, W, seed)
    elif plant == 'cypress':
        cypress(k, add(c, UP, r * 1.0), r * 6.0, r * 1.25, W, seed)


def wisteria(k, p, q, h, W, seed=1, wide=None, region='strand'):
    """clusters that hang along the way from p to q"""
    rnd = random.Random(seed)
    l = dist(p, q)
    n = max(1, int(round(l / (wide or h * .5))))
    d = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    for i in range(n):
        c = mix(p, q, (i + .5) / n)
        card(k, c, l / n * 1.12, h * rnd.uniform(.72, 1.0), region, W, (d + rnd.uniform(-9, 9),), drop=True)


def canopy(k, c, r, h, W, seed=1, n=14, m=7, sprays=((84, 11, .80), (56, 8, .74), (26, 5, .66))):
    """a crown of blossoms: a cushion under sprays that turn to the player - around its outline and nearer to its middle
    (sprays: degrees from the middle, how many, how large)"""
    f = min(.94, r / 46.0)                                      # the blossoms stay about as large on a small one
    rnd = random.Random(seed * 7 + 1)
    cushion(k, c, r, h, W, 'bloom', seed, n, m, f, -.26, 'bloom', (rnd.uniform(-.5, .5) * (1 - f), rnd.uniform(-.5, .5) * (1 - f)), .07)
    see, right, up = eye(k)
    for deg, count, size in sprays:
        for i in range(count):
            w = 2 * math.pi * (i + rnd.uniform(-.22, .22)) / count + seed
            t = math.radians(deg + rnd.uniform(-7, 7))
            q = tuple(math.cos(t) * see[j] + math.sin(t) * (math.cos(w) * right[j] + math.sin(w) * up[j]) for j in range(3))
            if q[2] < -.35:
                continue
            p = add(add(c, (q[0] * r, q[1] * r, q[2] * h)), see, r * .10)
            roll, half = math.radians(rnd.uniform(-20, 20)) - .35 * math.cos(w) * math.sin(t), r * size * rnd.uniform(.86, 1.12) * .5
            a = add(mix((0, 0, 0), right, math.cos(roll)), up, math.sin(roll))
            b = add(mix((0, 0, 0), up, math.cos(roll)), right, -math.sin(roll))
            b = KB.unit(add(b, see, rnd.uniform(-.25, .25)))
            m_ = i % 2                                          # every other one is mirrored
            g = KB.Geo()
            g.P = [add(add(p, a, x * half), b, y * half) for x, y in ((-1, -1.16), (1, -1.16), (1, .84), (-1, .84))]
            g.UV = [A.uv('spray', u, v) for u, v in ((m_, 1), (1 - m_, 1), (1 - m_, 0), (m_, 0))]
            g.N, g.W, g.T, g.mat, g.lod = [KB.unit(add(q, see, .5))] * 4, [dict(W)] * 4, [(0, 1, 2), (0, 2, 3)], 0, 0
            k.put('leaf', g)


def branch(k, pts, r, W, n=6):
    """a limb of a tree"""
    line = Line(pts)
    r = fn(r)
    K.tube(k, 'work', line, lambda f: [(x * r(f), y * r(f)) for x, y in BEAD], lambda f, g: A.uv('bark', wave(line.length * f / 60.0), g), W, (1, .2, .3), n, 80)
    return line


# --------------------------------------------------------------------------- the building in the making
class Kit(K.Kit):
    """a building of the Highborne; its materials. It is made with its front along the x axis, towards the player; in the game
    the whole of it (and the camera of its portrait) is turned by `turn` degrees, for buildings look best from a corner"""

    def __init__(self, name, spots, box, camera, sounds, motes=(), seqs=K.SEQS, turn=-30.0):
        a = math.radians(turn)
        far = lambda p: (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2])
        K.Kit.__init__(self, name, spots, box, (far(camera[0]), far(camera[1]), camera[2]), sounds, motes, seqs, turn)

    def glint(self, c, r, W, box_=HALO):
        see, right, up = eye(self)
        self.put('glint', K.pane(add(c, see, r * .45), right, up, r, box_, W))

    def material(self, name):
        b = self.b
        T = lambda p: b.texture(p, 0, 3)
        team = lambda: b.texture('', 1)

        def pages(a, g, two=0):
            return lambda: b.material((0, two, T(a)), (3, two | 1, T(g)))

        def coloured(a, g, two=0):
            return lambda: b.material((0, two, team()), (2, two, T(a)), (3, two | 1, T(g)))
        return {
            'trim': pages(A.TRIM, A.TRIM_G),
            'trimc': coloured(A.TRIM, A.TRIM_G),
            'cloths': coloured(A.TRIM, A.TRIM_G, 0x10),
            'work': pages(A.WORK, A.WORK_G),
            'workc': coloured(A.WORK, A.WORK_G),
            'cloth': coloured(A.WORK, A.WORK_G, 0x10),
            'stone': lambda: b.material((0, 0x0, T(A.STONE)), (3, 0x1, T(A.STONE), -1, A.LIFT)),
            'paving': lambda: b.material((0, 0x0, T(A.STONE))),             # marble that lies flat has light enough
            'ashlar': lambda: b.material((0, 0x0, T(ASHLAR))),
            'roof': lambda: b.material((0, 0x0, T(A.ROOF))),
            'leaf': lambda: b.material((1, 0x10, b.texture(A.LEAF))),
            'bloom': lambda: b.material((0, 0x0, b.texture(A.LEAF))),
            'crystal': lambda: b.material((0, 0x0, T(A.GEM)), (3, 0x1, T(A.GEM), -1, .40), (3, 0x1, T(A.WATER), b.flow(0, -1, 9000), .35)),
            'water': lambda: b.material((0, 0x1, T(A.WATER), b.flow(1, 0, 17000)), (3, 0x1, T(A.WATER), b.flow(-1, 1, 11000), .55)),
            'fall': lambda: b.material((3, 0x11, T(A.WATER), b.flow(0, -1, 1500), .85), (3, 0x11, T(A.WATER), b.flow(0, -1, 2300), .5)),
            'stream': lambda: b.material((3, 0x11, T(FLOW), b.flow(0, -1, 2600), .72)),
            'runes': lambda: b.material((3, 0x11, T(RUNES))),
            'beam': lambda: b.material((3, 0x11, T(A.LIGHT), -1, .55)),
            'halo': lambda: b.material((3, 0x11, T(A.LIGHT), -1, .86)),
            'aura': lambda: b.material((3, 0x11, T(A.LIGHT), -1, .38)),
            'glint': lambda: b.material((3, 0x11, T(A.LIGHT))),
        }[name]()

    ORDER = ('ashlar', 'stone', 'paving', 'roof', 'trim', 'work', 'trimc', 'workc', 'bloom', 'crystal', 'water', 'leaf', 'cloth', 'cloths', 'runes', 'fall', 'stream', 'beam', 'glint', 'aura', 'halo')

    def finish(self, info=None):
        assert not set(self.parts) - set(self.ORDER), sorted(self.parts)
        for m in self.ORDER:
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
        d, out = self.b.finish(info), b'MDLX'
        for t, b in KB.M._chunks(d):
            if t == b'BONE' and self.turn:                      # the root turns everything that hangs on it
                q = self.life.lean(UP, rest=self.turn)
                assert b[4:9] == b'Root\0' and struct.unpack_from('<I', b)[0] == 96
                b = struct.pack('<I', 96 + len(q)) + b[4:96] + q + b[96:]
            out += KB.M._chunk(t, b)
        return out
