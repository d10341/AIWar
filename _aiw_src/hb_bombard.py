"""The Highborne Crystal Bombard rebuilt with real detail on the old wagon's skeleton (see hb_remake.py). Its design stays:
a wagon that floats on four blue rune wheels, two carved beams, a shaft of light with bronze plates that whirl around it,
the ring in front with its crystal, the great crystal over the turret, three feathered shields in team colour and the two
crystals behind. All of it is made here; the old glows and the flashes of the shot and of its end are kept."""
import math
import random

import kitbash as KB
import forge as F
import hb_energy as E
from hb_construct import GLYPHS, PALE, SILVER, _cuts, _out, _steps, _vines, gem, shards
from hb_construct import TEX as LIGHT
from hb_construct import _silver as silver
from hb_remake import add, dist, lerp, sub
from hb_warden import _cr, _formed, _rim, _round, _scroll

TEX = 'war3mapImported\\Highborne\\Bombard%s.blp'
MID = 1.7                               # the wagon's middle
SHAFT = (2.2, 50.4)                     # the shaft of light: y, z

# --------------------------------------------------------------------------- colours, by brightness
BRONZE = [(0, (14, 8, 5)), (50, (56, 34, 17)), (100, (112, 74, 35)), (145, (170, 121, 62)), (185, (216, 171, 101)), (222, (246, 217, 156)), (255, (255, 248, 222))]
SLATE = [(0, (5, 5, 10)), (60, (24, 24, 36)), (115, (48, 49, 66)), (160, (82, 86, 110)), (205, (134, 140, 168)), (255, (216, 222, 244))]
IVORY = [(0, (30, 20, 34)), (60, (96, 72, 92)), (110, (162, 132, 142)), (150, (208, 184, 182)), (190, (238, 221, 211)), (225, (253, 244, 235)), (255, (255, 255, 255))]
PEARL = [(0, (24, 20, 40)), (55, (82, 74, 108)), (105, (142, 134, 166)), (150, (192, 186, 208)), (190, (226, 222, 236)), (225, (247, 245, 252)), (255, (255, 255, 255))]
VIOLETT = [(0, (8, 6, 20)), (60, (34, 28, 60)), (110, (66, 56, 108)), (160, (108, 96, 156)), (210, (170, 158, 210)), (255, (236, 230, 252))]
LILAC = [(0, (18, 11, 34)), (60, (62, 44, 92)), (110, (112, 87, 146)), (155, (162, 138, 194)), (200, (208, 190, 230)), (235, (239, 229, 250)), (255, (255, 255, 255))]


# --------------------------------------------------------------------------- shapes
def frame(axis, ref):
    a = KB.unit(axis)
    r = KB.unit(add(ref, a, -KB.dot(ref, a)))
    return a, r, KB.cross(a, r)


def lathe(c, axis, ref, rows, n, uv, W, crease=34, phase=0.0, squash=None):
    """a turned piece around the axis through c: rows (along, radius); uv(row, share of the turn); squash(turn) -> how
    much the radius changes there"""
    a, r, q = frame(axis, ref)
    P = []
    for x, rad in rows:
        P.append([add(add(add(c, a, x), r, rad * k * math.cos(t)), q, rad * k * math.sin(t)) for t, k in ((phase + 2 * math.pi * j / n, squash(j / float(n)) if squash else 1.0) for j in range(n + 1))])
    return _out(F.loft(P, [[uv(i, j / float(n)) for j in range(n + 1)] for i in range(len(rows))], W, crease=crease))


def wave(x, times):
    """0..1 and back, `times` times on the way from 0 to 1"""
    x = (x * times * 2) % 2.0
    return x if x <= 1 else 2 - x


def bar(path, ring, sh, W, up=(0, 0, 1), v0=0.0, wide=None, crease=66, closed=False):
    """a bar of metal along a path: ring(f) -> its profile; the picture sh runs along it (x) and there and back around it"""
    L = [0.0]
    for p, q in zip(path, path[1:]):
        L.append(L[-1] + dist(p, q))
    w, h = sh.x1 - sh.x0, sh.y1 - sh.y0
    wide = wide or h

    def uv(f, g):
        x = v0 + L[-1] * f
        x = sh.x0 + .4 + wave(x / (2.0 * (w - .8)), 1) * (w - .8)
        return sh.uv(x, sh.y0 + h * .5 + (wave(g, 1) - .5) * min(wide, h) * .96)
    return _out(F.sweep(path, ring, uv, W, up=up, closed=closed, crease=crease))


# --------------------------------------------------------------------------- drawing
def ground(sh, stops, seed, level=118, grain=14, cloud=9):
    """the whole sheet in one material"""
    m = sh.mask([(sh.x0, sh.y0), (sh.x1, sh.y0), (sh.x1, sh.y1), (sh.x0, sh.y1)])
    sh.put(m, F.relief(m, cloud, stops, .5, level, grain, seed))
    return m


def bronze(sh, mask, seed, depth=.55, level=146, shadow=True):
    if shadow:
        sh.shadow(mask, depth * 3.0, .55)
    sh.metal(mask, BRONZE, depth, 1.0, level, 14, shadow, seed)
    sh.sheen(mask, 58, 1.8, .22, seed + 3)


def runes(sh, seed, places, size, blue=True):
    """glowing signs: places [(x, y)]"""
    from PIL import ImageFilter
    q, thin = [], []
    for k, (x, y) in enumerate(places):
        for l in GLYPHS[(k + seed) % len(GLYPHS)]:
            pts = [(x + a * size * .8, y + b * size) for a, b in l]
            q.append((pts, size * .26))
            thin.append((pts, size * .11))
    m = sh.strokes(q)
    sh.etch(m, .7)
    sh.solid(m)
    glow, main, core = ((18, 70, 220), (84, 176, 255), (228, 246, 255)) if blue else ((112, 26, 180), (214, 140, 255), (255, 238, 255))
    sh.put(m.filter(ImageFilter.GaussianBlur(size * .6 * sh.dpu)).point([min(255, int(i * 1.5)) for i in range(256)]), glow)
    sh.put(m, main)
    sh.put(sh.strokes(thin), core)


_sheets = {}


def sheet(name, make):
    if name not in _sheets:
        _sheets[name] = make()
    return _sheets[name]


def strap():
    """a strip of bronze with a running pattern of crescents: ribs, legs, claws, spokes"""
    def make():
        sh = F.Sheet(0, 0, 40, 7, 14, (60, 38, 20))
        ground(sh, BRONZE, 21, 112, 16, 5)
        m = sh.mask([(-1, 6.0), (41, 6.0), (41, 8), (-1, 8)], [(-1, -1), (41, -1), (41, 1.0), (-1, 1.0)])
        bronze(sh, m, 22, .4, 164)
        q = []
        for k in range(8):
            x = 2.5 + 5 * k
            q.append(F.moon(x, 3.5, 1.65, 120, .85, 0 if k % 2 else 180, 20))
            q.append(_round(x + (2.5 if k < 7 else 0), 3.5, .42, 12))
        bronze(sh, sh.mask(*q), 23, .3, 178)
        sh.etch(sh.strokes([([(-1, 1.45), (41, 1.45)], .16), ([(-1, 5.55), (41, 5.55)], .16)]), .7)
        return sh
    return sheet('strap', make)


# --------------------------------------------------------------------------- the beams
BEAM = [(0, 10.4), (3.6, 10.4), (5.8, 9.9), (7.0, 8.7), (7.0, 7.1), (5.8, 6.1), (5.6, 2.0), (5.6, -2.0), (5.8, -6.1), (7.0, -7.1), (7.0, -8.7), (5.8, -9.9), (0, -10.4)]


def beam_art():
    """the outer half of a beam unrolled: x along it, y around it, the middle of its top at the upper edge"""
    v = [0.0]
    for p, q in zip(BEAM, BEAM[1:]):
        v.append(v[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    H = v[-1]
    sh = F.Sheet(0, 0, 124, H, 8, (24, 24, 34))
    full = ground(sh, SLATE, 1, 104, 26, 6)
    # grain of the old dark wood
    rnd = random.Random(3)
    q = []
    for _ in range(90):
        x, y, l = rnd.uniform(-10, 120), rnd.uniform(0, H), rnd.uniform(10, 44)
        q.append((F.curve([(x, y), (x + l * .5, y + rnd.uniform(-.9, .9)), (x + l, y + rnd.uniform(-.6, .6))], 10), F.taper(rnd.uniform(.10, .30), .04, .04)))
    sh.etch(sh.strokes(q[:55]), .45)
    sh.put(sh.strokes(q[55:]).point([int(i * .28) for i in range(256)]), (118, 122, 150))
    top, bot = H - v[5], H - v[8]                               # the panel between the rails
    rail = [[(-1, top), (125, top), (125, H - 2.2), (-1, H - 2.2)], [(-1, bot), (125, bot), (125, 2.4), (-1, 2.4)]]
    bronze(sh, sh.mask(*rail), 2, .9, 138)
    sh.etch(sh.strokes([([(-1, y), (125, y)], .2) for y in (top + 1.0, H - 3.4, bot - 1.0, 3.4)]), .7)
    mid = (top + bot) / 2
    vines = []
    for k in range(5):                                          # five panels with a sign between two tendrils
        x = 12.4 + 24.8 * k
        for sg in (1, -1):
            vines.append(([(x + 4.4 * sg, mid - 3.6), (x + 6.6 * sg, mid - .4), (x + 9.0 * sg, mid + 1.6)], 1.5, 1.5, .6, -sg))
            vines.append(([(x + 5.2 * sg, mid - 2.4), (x + 7.4 * sg, mid - 3.4)], 1.0, 1.4, .5, sg))
        q = [_round(x, mid, 4.5, 30)]
        sh.put(sh.mask(*q), (12, 13, 24))
        bronze(sh, sh.mask(_round(x, mid, 4.9, 30), hole=[_round(x, mid, 4.0, 30)]), 4 + k, .3, 168)
    _vines(sh, 12, *vines)
    runes(sh, 0, [(12.4 + 24.8 * k, mid) for k in range(5)], 2.5)
    for k in range(6):                                          # bands around the beam
        x = 24.8 * k
        bronze(sh, sh.mask([(x - 1.9, -1), (x + 1.9, -1), (x + 1.9, H + 1), (x - 1.9, H + 1)]), 14 + k, .5, 160)
        sh.etch(sh.strokes([([(x + o, -1), (x + o, H + 1)], .2) for o in (-1.1, 1.1)]), .7)
    return sh, v


def beams(b):
    """the two carved beams: a prow that curls up in front, a framed sign at the rear end"""
    sh, v = sheet('beam', beam_art)
    H = v[-1]
    W = {b.node('body'): 1.0}
    prof = [(o, h, y) for (o, h), y in zip(BEAM, v)]
    loop = prof + [(-o, h, y) for o, h, y in prof[-2:0:-1]] + prof[:1]
    line = [(-71.0, 46.8), (-46.2, 46.8), (-21.4, 46.8), (3.4, 46.8), (28.2, 46.9), (40.0, 47.2), (49.0, 48.6), (57.0, 52.4), (62.8, 58.6), (65.2, 66.6), (62.8, 73.8), (56.6, 76.6), (51.4, 73.4), (51.6, 67.8), (56.0, 66.0)]
    fine = F.curve(line, 180)
    L = [0.0]
    for p, q in zip(fine, fine[1:]):
        L.append(L[-1] + dist(p + (0,), q + (0,)))
    at = lambda d: _along(fine, L, d)
    cuts = []
    for k in range(5):                                          # the bands stand out of the wood
        x = 24.8 * k
        cuts += [x + o for o in ((-1.9, -1.6, 1.6, 1.9) if k else (0, 1.6, 1.9))]
    cuts += [107, 114, 120, 126, 131.5, 137, 142, 146.5, 151, 155, 158.5, 162, 165, 167.5]
    cuts = [d for d in cuts if d < L[-1] - 1.0] + [L[-1]]
    out, gems = [], []
    pn = sheet('panel', panel_art)
    gemuv = lambda u, w: pn.uv(PW / 2 + 3.2 * (u + w) / 2, PW / 2 + 3.2 * (w - u) / 2)
    for sg in (1, -1):
        rows, uvs = [], []
        for d in cuts:
            (x, z), (tx, tz) = at(min(d, L[-1]))
            k = 1.0 if d < 112 else 1 - ((d - 112) / (L[-1] - 112)) ** .78 * .90
            big = 1.09 if any(abs(d - 24.8 * j) < 1.7 for j in range(5)) else 1.0
            y = MID + sg * (33.1 + (4.5 * F.step(100, 165, d)))
            rows.append([(x - tz * h * k * big, y + sg * o * k * big, z + tx * h * k * big) for o, h, _ in loop])
            u = d if d < 99 else 99 + (d - 99) * .37
            uvs.append([sh.uv(min(123.6, u), H - y_) for _, _, y_ in loop])
        out.append(_out(F.loft(rows, uvs, W, crease=52)))
        # a stone sits in the curl
        x, z = fine[-1]
        gems.append(_out(F.dome((x - .6, y, z + .6), (0, 1, 0), (1, 0, 0), 2.6, 2.6, 3.0, lambda u, w: gemuv(u, w), W, 8, 2)))
        gems.append(_out(F.dome((x - .6, y, z + .6), (0, -1, 0), (1, 0, 0), 2.6, 2.6, 3.0, lambda u, w: gemuv(u, w), W, 8, 2)))
        # the end behind: a bronze frame around a sign
        y = MID + sg * 33.1
        f = lambda u, w, y=y: (-71.4, y + (u - .5) * 15.4, 46.8 + (w - .5) * 22.0)
        ph = sheet('cap', cap_art)
        us, vs = _cuts(15.4, 1, 1.9), _cuts(22.0, 1, 1.9)
        out.append((_formed(f, us, vs, lambda u, w: _rim(min(15.4 * min(u, 1 - u), 22.0 * min(w, 1 - w)), 1.9, 1.3, .2), lambda u, w: ph.uv(15.4 * u, 22.0 * (1 - w)), W, (-60, y, 46.8)), ph))
    return [(KB.join(*[g for g in out if not isinstance(g, tuple)]), sh), (KB.join(*[q[0] for q in out if isinstance(q, tuple)]), sheet('cap', cap_art)), (KB.join(*gems), pn)]


def _along(fine, L, d):
    """(point, direction) at the length d of a line"""
    i = min(len(L) - 2, max(0, next((i for i in range(len(L) - 1) if L[i + 1] >= d), len(L) - 2)))
    t = (d - L[i]) / max(1e-6, L[i + 1] - L[i])
    a, c = fine[max(0, i - 1)], fine[min(len(fine) - 1, i + 2)]
    n = math.hypot(c[0] - a[0], c[1] - a[1]) or 1.0
    return tuple(p + (q - p) * t for p, q in zip(fine[i], fine[i + 1])), ((c[0] - a[0]) / n, (c[1] - a[1]) / n)


def cap_art():
    sh = F.Sheet(0, 0, 15.4, 22.0, 13, (24, 24, 34))
    ground(sh, SLATE, 31, 84, 20, 5)
    w, h, r = 15.4, 22.0, 1.9
    box = [(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)]
    bronze(sh, sh.mask(box, hole=[[(r, r), (w - r, r), (w - r, h - r), (r, h - r)]]), 32, .7, 156)
    _vines(sh, 33, ([(3.2, 3.0), (5.4, 3.4), (6.6, 5.2)], 1.0, 1.4, .5, 1), ([(12.2, 3.0), (10.0, 3.4), (8.8, 5.2)], 1.0, 1.4, .5, -1), ([(3.2, 19.0), (5.4, 18.6), (6.6, 16.8)], 1.0, 1.4, .5, -1), ([(12.2, 19.0), (10.0, 18.6), (8.8, 16.8)], 1.0, 1.4, .5, 1))
    runes(sh, 3, [(w / 2, h / 2)], 3.9)
    return sh


# --------------------------------------------------------------------------- the plates that whirl
PW = 26.0


def panel_art():
    """a plate with its corners up and down: nested frames of bronze, a crescent in every corner, a violet stone"""
    from PIL import ImageFilter
    sh = F.Sheet(0, 0, PW, PW, 13, (60, 38, 20))
    c = PW / 2
    ground(sh, BRONZE, 41, 92, 20, 4)
    ring = lambda a, z: sh.mask([(a, a), (PW - a, a), (PW - a, PW - a), (a, PW - a)], hole=[[(z, z), (PW - z, z), (PW - z, PW - z), (z, PW - z)]])
    dark = sh.mask([(2.6, 2.6), (PW - 2.6, 2.6), (PW - 2.6, PW - 2.6), (2.6, PW - 2.6)])
    sh.put(dark, F.relief(dark, 4, SLATE, .4, 78, 18, 42))
    q = []
    for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)):         # tendrils out of every corner
        x, y = c + sx * 8.4, c + sy * 8.4
        q.append(([(x, y), (x - 3.0 * sx, y + .2 * sy), (x - 5.6 * sx, y - .6 * sy)], 1.1, 1.4, .5, sx * sy))
        q.append(([(x, y), (x + .2 * sx, y - 3.0 * sy), (x - .6 * sx, y - 5.6 * sy)], 1.1, 1.4, .5, -sx * sy))
    _vines(sh, 43, *q)
    bronze(sh, ring(-1, 2.3), 44, .8, 152)
    bronze(sh, ring(6.4, 8.3), 45, .6, 162)
    sh.etch(sh.strokes([([(a, a), (PW - a, a), (PW - a, PW - a), (a, PW - a), (a, a)], .18) for a in (1.1, 7.3)]), .7)
    bronze(sh, sh.mask(*[F.moon(c + sx * 10.2, c + sy * 10.2, 1.5, 130, .8, math.degrees(math.atan2(-sy, -sx)), 18) for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1))]), 46, .25, 186)
    m = sh.mask([(c, c - 3.6), (c + 3.6, c), (c, c + 3.6), (c - 3.6, c)])
    bronze(sh, sh.mask([(c, c - 4.8), (c + 4.8, c), (c, c + 4.8), (c - 4.8, c)]), 47, .4, 170)
    for k, (dx, dy, col) in enumerate(((1, 1, (196, 112, 250)), (-1, 1, (244, 206, 255)), (-1, -1, (138, 52, 214)), (1, -1, (92, 22, 168)))):
        sh.put(sh.mask([(c, c), (c + 3.6 * dx, c), (c, c + 3.6 * dy)]), col)
    sh.put(m.filter(ImageFilter.GaussianBlur(20)).point([int(i * .45) for i in range(256)]), (176, 70, 255))
    sh.put(sh.mask(_round(c - .9, c + 1.0, .5, 10)), (255, 255, 255))
    return sh


def panels(b):
    """the bronze plates around the shaft, the crystal in front and the great crystal"""
    sh = sheet('panel', panel_art)
    us = [0, .045, .10, .235, .30, .5]
    us = us + [1 - u for u in us[-2::-1]]

    def height(u, v):
        d = PW * min(u, 1 - u, v, 1 - v)
        if d <= 1e-6:
            return -.7
        q = _rim(d, 2.4, 1.5, .25)
        q = max(q, .3 + 1.5 * math.exp(-((d - 7.3) / .95) ** 2))
        c = abs(u - .5) + abs(v - .5)
        return max(q, 2.6 * max(0.0, 1 - c * PW / 5.4) + .3)
    out = []

    def ringof(us, x, z, R, long_, wide, W, lean=0.0, y=SHAFT[0], turn=0.0):
        for k in range(4):
            a0 = math.radians(90 * k + turn)

            def f(u, v, a0=a0):
                s, t = u - v, u + v - 1                         # along the shaft, around it
                r = R + 1.6 * (1 - s * s) - lean * s
                a = a0 + wide / R * t
                return (x + s * long_, y + r * math.sin(a), z + r * math.cos(a))
            out.append(_formed(f, us, us, height, lambda u, v: sh.uv(PW * u, PW * v), W, (x, y, z), back=5, crease=52))
    centre, two, tur = {b.node('RotatingMechanism_Center'): 1.0}, {b.node('RotatingMechanism2'): 1.0}, {b.node('Turret_RotatingMechanism'): 1.0}
    few = [0, .045, .10, .30, .5, .70, .90, .955, 1.0]
    ringof(few, -54.8, 49.9, 18.6, 15.0, 13.4, centre)
    ringof(few, -17.0, 51.0, 18.6, 15.0, 13.4, two)
    ringof(few, 26.8, 49.9, 18.6, 15.0, 13.4, centre)
    ringof(us, 81.0, 51.0, 18.4, 14.6, 12.6, two, 2.0)
    ringof(us, 24.4, 113.5, 23.4, 20.6, 15.6, tur, 1.5)
    return [(KB.join(*out), sh)]


# --------------------------------------------------------------------------- rings and drum
def band_art():
    """an eighth of a turned ring, seen from its middle to its edge: x around it, y along its profile (0 the back, 40 the
    inside of the mouth)"""
    sh = F.Sheet(0, 0, 14, 40, 14, (60, 38, 20))
    ground(sh, BRONZE, 51, 116, 18, 5)
    dark = [(9.5, 17.0), (27.0, 31.0)]
    m = sh.mask(*[[(-1, a), (15, a), (15, b), (-1, b)] for a, b in dark])
    sh.put(m, F.relief(m, 3, SLATE, .4, 84, 20, 52))
    lines = [(-1, 1.2), (7.6, 9.4), (17.0, 18.8), (24.8, 27.0), (31.0, 32.8)]
    bronze(sh, sh.mask(*[[(-1, a), (15, a), (15, b), (-1, b)] for a, b in lines]), 53, .4, 170)
    runes(sh, 1, [(3.5, 13.2), (10.5, 13.2)], 2.5)
    q = []
    for x in (0, 7, 14):                                        # leaves that lie over the shoulder of the ring
        q.append(F.curve([(x - 3.0, 18.9), (x - 2.4, 21.4), (x, 24.6)], 8) + F.curve([(x, 24.6), (x + 2.4, 21.4), (x + 3.0, 18.9)], 8))
    bronze(sh, sh.mask(*q), 54, .4, 176)
    sh.etch(sh.strokes([([(x, 19.2), (x, 23.8)], F.taper(.24, .2, .04)) for x in (0, 7, 14)] + [([(x + o, 19.4), (x + o * .4, 22.6)], .12) for x in (0, 7, 14) for o in (-1.5, 1.5)]), .7)
    bronze(sh, sh.mask(*[F.moon(x, 4.4, 1.9, 120, 1.0, 90, 20) for x in (3.5, 10.5)] + [_round(x, 5.0, .55, 12) for x in (3.5, 10.5)] + [_round(x, 4.4, .5, 12) for x in (0, 7, 14)]), 55, .3, 182)
    m = sh.mask([(-1, 32.8), (15, 32.8), (15, 41), (-1, 41)])
    sh.put(m, F.relief(m, 3, BRONZE, .5, 70, 16, 56))
    return sh


def rings(b):
    """the great ring in front, the rings that carry the shaft, the drum under the turret"""
    sh = sheet('band', band_art)
    y, z = SHAFT
    body, centre, drum = {b.node('body'): 1.0}, {b.node('RotatingMechanism_Center'): 1.0}, {b.node('Cylinder10'): 1.0}
    out = []

    def turned(c, axis, ref, rows, n, W, squash=None):
        """rows: (along, radius, place in the picture)"""
        return lathe(c, axis, ref, [r[:2] for r in rows], n, lambda i, f: sh.uv(.05 + 13.9 * wave(f, 4), rows[i][2]), W, 32, squash=squash)
    # the ring in front opens like a flower
    mouth = [(-6.4, 10.4, 40), (-6.8, 13.4, 1.0), (-5.4, 15.8, 4.6), (-3.6, 16.6, 8.0), (-3.0, 17.8, 8.6), (-2.2, 17.6, 9.6), (-1.0, 16.6, 11), (2.0, 16.6, 15.4), (3.2, 17.6, 17.2), (4.0, 18.2, 18.0), (5.0, 18.0, 19.0), (7.0, 16.6, 22.0), (8.4, 14.2, 24.9), (8.2, 13.0, 26.6), (6.4, 12.2, 28), (0, 11.0, 34), (-6.4, 10.4, 40)]
    out.append(turned((65.4, y, z), (1, 0, 0), (0, 0, 1), mouth, 32, centre))
    for x in (-36.4, 4.6, 48.6):
        rows = [(-2.6, 11.0, 36), (-3.0, 13.4, 1.0), (-1.9, 15.4, 5), (-.9, 16.2, 9.0), (.9, 16.2, 13.2), (1.9, 15.4, 17.6), (3.0, 13.4, 22), (2.6, 11.0, 28), (-2.6, 11.0, 36)]
        out.append(turned((x, y, z), (1, 0, 0), (0, 0, 1), rows, 24, body))
    d = [(-1.2, 0, 39), (-1.2, 11.5, 1), (0, 15.6, 4.6), (1.4, 16.9, 7.8), (2.4, 17.3, 8.8), (3.4, 16.2, 9.8), (4.4, 14.8, 11), (8.0, 14.6, 15.6), (9.2, 16.0, 17.2), (10.0, 18.0, 18.2), (11.4, 18.8, 19.4), (13.0, 18.2, 22.4), (13.6, 15.4, 25.2), (12.6, 13.6, 27.2), (12.2, 8.2, 31), (12.8, 6.6, 32), (14.8, 5.4, 32.6), (16.4, 3.4, 34), (16.8, 0, 36)]
    out.append(turned((-18.4, 2.2, 74.8), (0, 0, 1), (1, 0, 0), d, 32, drum, lambda f: 1.0 + .022 * math.cos(2 * math.pi * 8 * f)))
    return [(KB.join(*out), sh)]


def ribs(b):
    """the curved ribs that hold everything between the beams, the legs under the drum, the claws around the crystal in
    front, the bow behind that carries the rear shield"""
    sh = strap()
    body, centre, front = {b.node('body'): 1.0}, {b.node('RotatingMechanism_Center'): 1.0}, {b.node('Front_Crystal'): 1.0}
    y, z = SHAFT
    out = []
    prof = lambda w, h: [(-w, -h * .6), (-w, h * .4), (-w * .5, h), (w * .5, h), (w, h * .4), (w, -h * .6), (0, -h), (-w, -h * .6)]
    k = 0
    for x in (-36.4, 4.6, 48.6):                                # under the shaft, from beam to beam
        path = [(x, MID + 28.4 * math.cos(a), 45.0 + 24.6 * math.sin(a) * (.94 + .06 * abs(math.sin(a)))) for a in (math.radians(180 + 180 * i / 18.0) for i in range(19))]
        out.append(bar(path, lambda f: prof(2.5, 1.6), sh, body, up=(1, 0, 0), v0=5 * k))
        for sg in (1, -1):                                      # and up to the ring that carries it
            path = F.curve([(x, MID + sg * 27.0, 51.0), (x, MID + sg * 23.0, 55.4), (x, y + sg * 15.8, 53.4)], 7)
            out.append(bar(path, lambda f: prof(1.9 - .5 * f, 1.3), sh, body, up=(1, 0, 0), v0=9 * k))
        k += 1
    for sx, x0 in ((1, 4.0), (-1, -40.8)):                      # four legs carry the drum
        for sg in (1, -1):
            path = F.curve([(x0, MID + sg * 32.0, 56.8), (x0 - 2.0 * sx, MID + sg * 30.6, 64.0), (x0 - 7.0 * sx, MID + sg * 24.0, 71.6), (-18.4 + 9.6 * sx, 2.2 + sg * 10.4, 75.4)], 10)
            out.append(bar(path, lambda f: prof(2.6 - .9 * f, 1.6 - .4 * f), sh, body, up=(0, 0, 1), v0=3))
            foot = F.curve([(x0, MID + sg * 32.0, 56.4), (x0 + 3.0 * sx, MID + sg * 32.4, 60.4), (x0 + 6.6 * sx, MID + sg * 32.6, 60.8), (x0 + 7.6 * sx, MID + sg * 32.6, 58.6)], 7)
            out.append(bar(foot, lambda f: prof(2.0 - 1.4 * f, 1.3 - .9 * f), sh, body, up=(0, 1, 0), v0=17))
    for j in range(4):                                          # claws on the great ring
        a = math.radians(45 + 90 * j)
        p = lambda x, r: (x, y + r * math.sin(a), z + r * math.cos(a))
        path = F.curve([p(70.6, 15.0), p(75.0, 17.0), p(80.0, 14.4), p(84.0, 8.6)], 9)
        out.append(bar(path, lambda f: prof(2.3 * (1 - f ** 2) + .1, 1.5 * (1 - f ** 2) + .08), sh, centre, up=(0, math.sin(a), math.cos(a)), v0=4 * j))
    # the bow at the rear end
    path = F.curve([(-64.0, MID + 30.0, 55.0), (-65.4, MID + 24.0, 63.0), (-66.0, MID + 12.0, 60.0), (-66.4, MID, 55.6), (-66.0, MID - 12.0, 60.0), (-65.4, MID - 24.0, 63.0), (-64.0, MID - 30.0, 55.0)], 24)
    out.append(bar(path, lambda f: prof(2.6, 1.9), sh, body, up=(1, 0, 0), v0=2))
    for sg in (1, -1):                                          # curls on it
        c = F.spiral(0, 0, 5.4, 1.0, -90, 330, 16)
        path = [(-65.6, MID + sg * (13.2 + q[0]), 68.6 + q[1]) for q in c]
        out.append(bar(path, lambda f: prof(1.7 - .9 * f, 1.1 - .6 * f), sh, body, up=(1, 0, 0), v0=20))
    return [(KB.join(*out), sh)]


# --------------------------------------------------------------------------- the wheels of light
def rune_art(size=512):
    """a wheel of blue signs on black: it is added to what lies behind it"""
    from PIL import Image, ImageChops, ImageFilter
    sh = F.Sheet(-1.12, -1.12, 1.12, 1.12, size / 2.24, (0, 0, 0))
    q = []
    line = lambda r, w: q.append((_round(0, 0, r, 120) + _round(0, 0, r, 120)[:2], w))
    for r, w in ((.98, .030), (.93, .012), (.70, .014), (.66, .026), (.46, .012), (.43, .020), (.235, .016)):
        line(r, w)
    for k in range(18):                                         # the old signs, their feet to the middle
        a = 2 * math.pi * k / 18
        for l in GLYPHS[(k * 3 + 1) % len(GLYPHS)]:
            q.append(([((.815 + y * .080) * math.cos(a) + x * .068 * math.sin(a), (.815 + y * .080) * math.sin(a) - x * .068 * math.cos(a)) for x, y in l], .022))
    shapes = []
    for k in range(8):                                          # the moon's faces
        a = 2 * math.pi * k / 8 + math.pi / 8
        x, y = .56 * math.cos(a), .56 * math.sin(a)
        if k % 4 == 0:
            shapes.append(_round(x, y, .062, 24))
        elif k % 4 == 2:
            q.append((_round(x, y, .056, 24) + [_round(x, y, .056, 24)[0]], .012))
        else:
            shapes.append(F.moon(x, y, .066, 110, .052, math.degrees(a) + (90 if k % 4 == 1 else -90), 20))
        b_ = a + math.pi / 8
        shapes.append([(.56 * math.cos(b_) + dx * math.cos(b_) - dy * math.sin(b_), .56 * math.sin(b_) + dx * math.sin(b_) + dy * math.cos(b_)) for dx, dy in ((.07, 0), (0, .02), (-.07, 0), (0, -.02))])
    for n, r in ((0, .43), (45, .43)):                          # an eight-pointed star of two squares
        c = [(r * math.cos(math.radians(n + 90 * i)), r * math.sin(math.radians(n + 90 * i))) for i in range(5)]
        q += [([a, b_], .014) for a, b_ in zip(c, c[1:])]
    shapes.append(F.moon(0, 0, .17, 100, .105, 60, 40))
    m = ImageChops.lighter(sh.strokes(q), sh.mask(*shapes))
    disc = sh.mask(_round(0, 0, .97, 120), hole=[_round(0, 0, .24, 60)])
    glow = m.filter(ImageFilter.GaussianBlur(size * .016))
    wide = m.filter(ImageFilter.GaussianBlur(size * .045))
    edge = ImageChops.subtract(sh.mask(_round(0, 0, 1.0, 120)).filter(ImageFilter.GaussianBlur(size * .022)), sh.mask(_round(0, 0, .90, 120)).filter(ImageFilter.GaussianBlur(size * .03)))
    im = Image.new('RGB', sh.size, (0, 0, 0))
    for mask, k, col in ((disc, .07, (8, 56, 190)), (wide, .26, (12, 70, 215)), (edge, .62, (22, 112, 250)), (glow, .62, (22, 110, 250)), (m, .92, (84, 178, 250))):
        im = ImageChops.add(im, Image.composite(Image.new('RGB', sh.size, col), Image.new('RGB', sh.size, (0, 0, 0)), mask.point([min(255, int(i * k)) for i in range(256)])))
    # nothing at the picture's edge
    fade = sh.mask(_round(0, 0, 1.06, 120)).filter(ImageFilter.GaussianBlur(size * .012))
    return Image.composite(im, Image.new('RGB', sh.size, (0, 0, 0)), fade)


def _pearl(sh, m, seed, depth=.4, level=192):
    sh.shadow(m, depth * 2.6, .55)
    sh.metal(m, PEARL, depth, 1.0, level, 8, True, seed)


def vine_strip():
    """the band along the wings: a silver tendril that runs in waves between two rails, a curl in every bend"""
    def make():
        sh = F.Sheet(0, 0, 40, 6, 15, (60, 54, 84))
        m = sh.mask([(-1, -1), (41, -1), (41, 7), (-1, 7)])
        sh.put(m, F.relief(m, 3, VIOLETT, .4, 92, 18, 61))
        wave_ = lambda x: 3.0 + 1.05 * math.sin(2 * math.pi * x / 8.0)
        q = [([(x / 4.0, wave_(x / 4.0)) for x in range(-8, 173)], .50)]
        for k in range(-1, 11):                                 # the bends lie at 2, 6, 10 ...
            x, up = 4.0 * k + 2, 1 if k % 2 == 0 else -1
            q += _scroll([(x - 1.3, wave_(x - 1.3)), (x + .1, 3.0 + .62 * up), (x + 1.0, 3.0 - .25 * up)], .74, 1.25, .40, -up)
            q.append((F.curve([(x + .9, wave_(x + .9)), (x + 1.9, 3.0 + 1.30 * up), (x + 2.7, 3.0 + 1.42 * up)], 8), F.taper(.42, .9, .08)))
        _pearl(sh, sh.strokes(q), 62, .26)
        m = sh.mask([(-1, 5.0), (41, 5.0), (41, 7), (-1, 7)], [(-1, -1), (41, -1), (41, 1.0), (-1, 1.0)])
        _pearl(sh, m, 64, .4, 196)
        sh.sheen(m, 60, 1.6, .25, 65)
        return sh
    return sheet('rim', make)


def plain_strip():
    """polished silver with fine engraved lines: rims and spokes of the wheels, which must not outshine the runes"""
    def make():
        sh = F.Sheet(0, 0, 40, 6, 12, (150, 146, 166))
        ground(sh, PEARL, 66, 158, 12, 5)
        _pearl(sh, sh.mask([(-1, 4.8), (41, 4.8), (41, 7), (-1, 7)], [(-1, -1), (41, -1), (41, 1.2), (-1, 1.2)]), 67, .45, 188)
        q = [([(-1, 1.5), (41, 1.5)], .14), ([(-1, 4.5), (41, 4.5)], .14)]
        for k in range(10):
            q.append((F.curve([(4 * k + .4, 3.0), (4 * k + 1.4, 3.7), (4 * k + 2.4, 3.0), (4 * k + 1.4, 2.3), (4 * k + .4, 3.0)], 14), .12))
        sh.etch(sh.strokes(q), .6)
        return sh
    return sheet('plain', make)


def wheels(b):
    """([(hubs, rims and spokes, picture)], discs of light)"""
    sh, st = plain_strip(), strap()
    pn = sheet('panel', panel_art)
    metal, hubs, gems, discs = [], [], [], []
    prof = lambda w, h: [(-w, 0), (-w * .45, h), (w * .45, h), (w, 0), (w * .45, -h), (-w * .45, -h), (-w, 0)]
    for name, sg in (('Wheel_01', 1), ('Wheel_02', 1), ('Wheel_03', -1), ('Wheel_04', -1)):
        W = {b.node(name): 1.0}
        (x, _, z), y = b.pivot[b.node(name)], MID + sg * 47.0
        at = lambda r, a, o=0.0: (x + r * math.cos(a), y + sg * o, z + r * math.sin(a))
        # the rim: a slender ring of silver, an edge inwards and one outwards
        ring = [(-1.7, 27.6), (-.8, 29.0), (.8, 29.0), (1.7, 27.6), (.8, 26.2), (-.8, 26.2), (-1.7, 27.6)]
        metal.append(lathe((x, y, z), (0, sg, 0), (1, 0, 0), ring, 40, lambda i, f: sh.uv(.5 + 39 * wave(f, 2.5), .4 + 5.2 * (i / 3.0 if i <= 3 else (6 - i) / 3.0)), W, 75))
        for k in range(8):                                      # spokes like the horns of a moon
            a0 = 2 * math.pi * k / 8
            path = [at(r, a0 + sg * (.62 * ((r - 6.0) / 21.0) ** 1.5), 1.6 * (1 - (r - 6.0) / 21.0) ** 2) for r in (6.0, 10.6, 15.4, 20.6, 26.8)]
            metal.append(bar(path, lambda f: prof(1.9 * (1 - f) ** .8 + .45, .95 * (1 - .5 * f)), sh, W, up=(0, 1, 0), v0=5 * k, crease=66))
        h = [(-7.6, 5.4), (-6.4, 6.6), (-4.6, 6.8), (-3.4, 5.4), (-1.6, 5.0), (-.6, 6.6), (.4, 7.6), (1.8, 7.8), (3.0, 6.8), (3.6, 5.4), (4.4, 4.6), (4.2, 3.6)]
        hubs.append(lathe((x, y, z), (0, sg, 0), (1, 0, 0), h, 16, lambda i, f: st.uv(.4 + 19.6 * wave(f, 2), .4 + 6.2 * i / 11.0), W, 36))
        gems.append(_out(F.dome((x, y + sg * 3.8, z), (0, sg, 0), (1, 0, 0), 4.0, 4.0, 3.4, lambda u, w: pn.uv(PW / 2 + 3.3 * (u + w) / 2, PW / 2 + 3.3 * (w - u) / 2), W, 8, 2)))
        # the light: a great disc that turns with the wheel, a smaller one outside that turns against it
        t = []
        for tag, (gs, it, keys) in b.m.byname[name]['tracks'].items():
            t.append(KB.track(tag, [(q[0], q[1] if tag != b'KGRT' else (-q[1][0], -q[1][1], -q[1][2], q[1][3])) for q in keys], 1, gs))
        back = {b.bone('Runes' + name[-3:], b.node('body'), b.pivot[b.node(name)], *t): 1.0}
        for R, o, w in ((33.0, -1.0, W), (25.4, 5.0, back)):
            g = F.part([(x + R * u, y + sg * o, z + R * v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], w)
            discs.append(g)
    return [(KB.join(*metal), sh), (KB.join(*hubs), st), (KB.join(*gems), pn)], KB.join(*discs)


# --------------------------------------------------------------------------- the shaft of light
COLS = 8
_col = lambda c, m=.04: ((c + m) / COLS, (c + 1 - m) / COLS)


def shaft(b):
    """(the glow inside, the streams that whirl around it, veils)"""
    up = b.bone('Shaft', b.node('Dummy_3'), (0.0,) + SHAFT)
    W = {up: 1.0}
    f = E.Figure(1.6)
    y, z = SHAFT
    f.limb((-66, y, z - .6), (-20, y, z - .3), 3.0, 6.2, W, 52, 1, 0, 'rear')
    f.limb((-20, y, z - .3), (30, y, z), 6.2, 6.8, W, 52, 1, 46, 'middle')
    f.limb((30, y, z), (66, y, z + .4), 6.8, 7.6, W, 52, 1, 96, 'fore')
    core = f.skin(4.4, tile=(40.0, 60.0))
    seeds = list(core.P)
    rnd = random.Random(4)
    rnd.shuffle(seeds)
    w = lambda line, k, a=.18, c=.24: (lambda x: line[0][2] * k * min(1.0, x / a) ** .7 * max(0.0, min(1.0, (1 - x) / c)) ** .7 + .08)
    out = []
    for k, l in enumerate(f.streams(seeds, lambda r, p: 5.6, lambda r: r.uniform(60, 130), step=2.4, seed=3)):
        l = E.thinned(l, .16, 3)
        q = w(l, rnd.uniform(.8, 1.1))
        out.append(E.ribbon(l, lambda p: W, q, lambda x, q=q: .25 * q(x), _col(rnd.choice((0, 1, 2, 2, 5))), rnd.random(), 70.0, 3))
    g = f.turned(lambda x: 66)
    veil = []
    for k, l in enumerate(g.streams([(-50 + 14 * i, y, z + 14) for i in range(9)], lambda r, p: 11.0, lambda r: 120, step=2.6, seed=5, off=4.4, least=2)):
        l = E.thinned(E.loose(l, 14, 60, up=(.6, 0, .2)), .2, 3)
        q = w(l, .85, .3, .4)
        veil.append(E.ribbon(l, lambda p: W, q, lambda x: .5, _col((7, 6)[k % 2], .01), rnd.random(), 90.0, 4))
    return core, KB.join(*out), KB.join(*veil)


# --------------------------------------------------------------------------- crystals
def crystals(b):
    """the great crystal of the turret with its splinters, the one in front, two behind it, two clusters at the rear end;
    [(crystals, picture), (their bronze cradles, picture)]"""
    n = b.node
    out, hold = [], []
    st = strap()
    long_ = ((.10, .40), (.30, .92), (.44, 1.0), (.62, .80), (.84, .36))
    c, d = (24.8, 2.2, 112.8), KB.unit((.97, 0, .242))
    W = {n('Turret_Crystal'): 1.0}
    out.append(gem(add(c, d, -32.4), add(c, d, 40.3), 14.6, W, True, .94, (0, 0, 1), long_, 1, True))
    for k in range(6):                                          # splinters that grow out of it
        a = 2 * math.pi * k / 6 + .5
        r = (0, math.cos(a), math.sin(a))
        s = add(add(c, d, -12 + 5.0 * (k % 3)), r, 7.0)
        t = KB.unit(add(add((0, 0, 0), d, -1.0 if k % 2 else .9), r, .72))
        out.append(gem(s, add(s, t, 15 + 4.0 * (k % 3)), 3.6, W, True, .9, r, seed=20 + k, reach=(.2, 1)))
    W = {n('Turret_RotatingMechanism'): 1.0}
    for k in range(8):                                          # and some that go round with the plates
        a = math.pi / 4 + math.pi / 2 * (k % 4)
        r = (0, math.sin(a), math.cos(a))
        s = add((24.4 + (-13.0 if k < 4 else 12.0), 2.2, 113.5), r, 22.5 if k < 4 else 20.0)
        L = 5.4 if k < 4 else 4.2
        out.append(gem(add(s, (1, 0, .1), -L), add(s, (1, 0, .1), L), 2.0, W, True, 1.0, r, ((.3, .9), (.55, 1.0)), 40 + k, True))
    y, z = SHAFT
    W = {n('Front_Crystal'): 1.0}
    out.append(gem((62.6, y, z + .2), (105.0, y, z + 1.4), 8.6, W, True, .96, (0, 0, 1), ((.14, .55), (.36, 1.0), (.52, .90), (.80, .40)), 2, True))
    for k in range(4):
        a = math.pi / 2 * k + .3
        r = (0, math.cos(a), math.sin(a))
        s = add((76.0, y, z + .6), r, 4.4)
        out.append(gem(s, add(s, KB.unit((.9, r[1] * .7, r[2] * .7)), 11.0), 2.3, W, True, .9, r, seed=50 + k, reach=(.25, 1)))
    for sg, name in ((1, 'OuterTurretCrystal01'), (-1, 'OuterTurretCrystal02')):
        W = {n(name): 1.0}
        s, t = (-19.4, 3.4 + sg * 12.0, 84.6), KB.unit((-.40, .36 * sg, .84))
        out.append(gem(add(s, t, -2.0), add(s, t, 31.0), 6.6, W, True, .92, (1, 0, 0), ((0, .50), (.12, .90), (.34, 1.0), (.66, .72)), 3 + sg, reach=(.05, 1)))
        for k in range(4):
            a = math.pi / 2 * k + .7
            r = KB.unit(add(add((0, 0, 0), KB.unit(KB.cross(t, (1, 0, 0))), math.cos(a)), KB.unit(KB.cross(t, KB.cross(t, (1, 0, 0)))), math.sin(a)))
            q = add(add(s, t, 2.0), r, 4.0)
            out.append(gem(q, add(q, KB.unit(add(t, r, .62)), 11.0 + 3 * (k % 2)), 2.6, W, True, .9, r, seed=60 + k + sg, reach=(.2, 1)))
    for sg, name in ((1, 'Crystal01'), (-1, 'Crystal02')):
        W = {n(name): 1.0}
        s, t = (-61.4, 2.4 + sg * 32.6, 64.4), KB.unit((-.70, .13 * sg, .70))
        out.append(gem(add(s, t, -2.0), add(s, t, 55.0), 11.0, W, True, .92, (0, 1, 0), ((0, .50), (.12, .88), (.30, 1.0), (.62, .78)), 5 + sg, reach=(.05, 1)))
        a_, r_, q_ = frame(t, (0, 1, 0))
        for k in range(6):
            a = 2 * math.pi * k / 6 + .4
            r = add(add((0, 0, 0), r_, math.cos(a)), q_, math.sin(a))
            q = add(add(s, t, 1.0), r, 6.6)
            out.append(gem(q, add(q, KB.unit(add(t, r, .50 + .1 * (k % 2))), (24.0, 15.0, 19.0)[k % 3]), (4.4, 3.2, 3.8)[k % 3], W, True, .9, r, seed=70 + 3 * k + sg, reach=(.12, 1)))
        rows = [(-7.6, 0), (-7.0, 2.4), (-4.8, 4.0), (-3.2, 7.4), (-1.0, 9.2), (.8, 9.4), (1.8, 8.4), (1.0, 7.0)]
        hold.append(lathe(s, t, (0, 1, 0), rows, 16, lambda i, f: st.uv(.4 + 19.6 * wave(f, 2), .4 + 6.2 * i / 7.0), W, 36))
        for k in range(5):                                      # claws
            a = 2 * math.pi * k / 5 + .2
            r = add(add((0, 0, 0), r_, math.cos(a)), q_, math.sin(a))
            p = lambda u, v: add(add(s, t, u), r, v)
            hold.append(bar(F.curve([p(-1.0, 8.4), p(4.0, 12.6), p(10.0, 13.0), p(15.6, 10.2)], 6), lambda f: [(x * (1 - f ** 2) + .02 * x, h * (1 - f ** 2)) for x, h in ((-2.0, 0), (0, 1.6), (2.0, 0), (0, -1.2), (-2.0, 0))], st, W, up=r, v0=5 * k))
    return [(KB.join(*[_out(g) for g in out]), violet()), (KB.join(*hold), st)]


def violet():
    """the picture of the crystals: the Construct's, deeper in colour"""
    im = shards().picture.convert('RGB')
    curve = lambda k, g: [min(255, int(255 * k * (i / 255.0) ** g)) for i in range(256)]
    return im.point(curve(.92, 1.55) + curve(.90, 1.75) + curve(1.0, 1.22))


# --------------------------------------------------------------------------- the feathered shields
FW, FL = 11.0, 50.0                     # one feather in the picture


def feather_art():
    """four feathers side by side, quill in the middle, root below: a long pale one, one in team colour, a small silver one,
    the back of a long one"""
    from PIL import Image, ImageChops, ImageFilter
    sh = F.Sheet(0, 0, 4 * FW, FL, 10, (120, 100, 130))
    rnd = random.Random(8)
    for k, (ramp, level) in enumerate(((IVORY, 158), (SILVER, 120), (LILAC, 162), (IVORY, 126))):
        x0 = FW * k
        full = sh.mask([(x0, -1), (x0 + FW, -1), (x0 + FW, FL + 1), (x0, FL + 1)])
        sh.put(full, F.relief(full, 6, ramp, .2, level, 18, 100 + k))
        dark, light, split = [], [], []
        y = -5.0
        while y < FL + 2:                                       # barbs run from the quill outwards and to the point
            for sg in (1, -1):
                q = F.curve([(x0 + FW / 2, y), (x0 + FW / 2 + sg * 2.8, y + 2.2), (x0 + FW / 2 + sg * 5.7, y + 5.6)], 5)
                (dark if int(y / .62) % 2 else light).append((q, rnd.uniform(.18, .34)))
                if rnd.random() < .10:                          # where the vane has parted
                    split.append((F.curve([(x0 + FW / 2 + sg * 2.6, y + 2.0), (x0 + FW / 2 + sg * 5.8, y + 5.7)], 4), F.taper(.5, .05, .75)))
            y += .62
        sh.put(ImageChops.multiply(sh.strokes(dark), full).point([int(i * .42) for i in range(256)]), ramp[1][1])
        sh.put(ImageChops.multiply(sh.strokes(light), full).point([int(i * .38) for i in range(256)]), ramp[-1][1])
        sh.put(ImageChops.multiply(sh.strokes(split), full).point([int(i * .8) for i in range(256)]), ramp[0][1])
        w, h = sh.size
        side = Image.new('L', (int(FW * sh.dpu), 1))            # the vane bends down to its edges, the root lies in shade
        side.putdata([int(255 * max(0.0, abs((i + .5) / (FW * sh.dpu) * 2 - 1) - .55) / .45 * .55) for i in range(side.size[0])])
        col = Image.new('L', sh.size, 0)
        col.paste(side.resize((side.size[0], h)), (int(x0 * sh.dpu), 0))
        root = Image.new('L', (1, h))
        root.putdata([int(255 * max(0.0, (i / float(h) - .55) / .45) ** 1.3 * .72) for i in range(h)])
        r2 = Image.new('L', sh.size, 0)
        r2.paste(root.resize((int(FW * sh.dpu), h)), (int(x0 * sh.dpu), 0))
        if k in (0, 3):                                         # a violet point
            tip = Image.new('L', (1, h))
            tip.putdata([int(255 * max(0.0, 1 - i / float(h) / .30) ** .8 * .80) for i in range(h)])
            t2 = Image.new('L', sh.size, 0)
            t2.paste(tip.resize((int(FW * sh.dpu), h)), (int(x0 * sh.dpu), 0))
            tint = ImageChops.multiply(sh.rgb, Image.new('RGB', sh.size, (150, 108, 214)))
            sh.rgb.paste(ImageChops.add(tint, Image.new('RGB', sh.size, (24, 8, 40))), (0, 0), t2)
        sh.rgb.paste(Image.new('RGB', sh.size, ramp[0][1]), (0, 0), col)
        sh.rgb.paste(Image.new('RGB', sh.size, ramp[0][1]), (0, 0), r2)
        if k == 1:
            sh.clear(full, .34)
        quill = sh.strokes([([(x0 + FW / 2, -1), (x0 + FW / 2, FL * .93)], F.taper(.95, 1.0, .12))])
        (bronze if k in (0, 3) else silver)(sh, quill, 110 + k, .3)
        edge = sh.mask([(x0 - 1, -1), (x0 + .42, -1), (x0 + .42, FL + 1), (x0 - 1, FL + 1)], [(x0 + FW - .42, -1), (x0 + FW + 1, -1), (x0 + FW + 1, FL + 1), (x0 + FW - .42, FL + 1)])
        sh.put(ImageChops.multiply(edge, full).point([int(i * (.9 if k == 1 else .5)) for i in range(256)]), ramp[-2][1])
        if k == 1:
            sh.solid(ImageChops.multiply(edge, full))
    return sh


def feather(root, tip, normal, width, kind, W, bend=0.0, tilt=0.0, sway=0.0, rows=7, cols=5, thick=.8, back=None):
    """a feather from root to tip that faces `normal`: bend: how far its middle rises (share of its length), tilt: how much
    one edge stands higher than the other, sway: how far the point turns aside; back: kind of its other side"""
    sh = sheet('feather', feather_art)
    d = sub(tip, root)
    L = math.sqrt(KB.dot(d, d))
    t, n, s = frame(d, normal)
    s = tuple(-c for c in s)                                    # across, so that (s, t, n) is right-handed
    fs = [0.0, .16, .36, .57, .75, .88, .96, 1.0] if rows >= 7 else [0.0, .22, .52, .80, .95, 1.0]
    wide = lambda f: width / 2 * (.42 + .58 * min(1.0, f / .30) ** .8 if f < .30 else 1.0 if f < .66 else max(.02, 1 - ((f - .66) / .34) ** 2.1) ** .62)
    y0, y1 = (0.6, FL - .5) if L > 26 else (FL - 2.0 - 1.5 * L, FL - .5)
    out = []

    def side(k, sg, xs):
        P, UV = [], []
        for f in fs:
            w = wide(f)
            c = add(add(add(root, t, L * f), n, L * bend * math.sin(math.pi * min(1.0, f * .9))), s, L * sway * f * f)
            P.append([add(add(c, s, w * x), n, sg * thick * (1 - abs(x) ** 1.6) * min(1.0, 3 * (1 - f) + .1) + tilt * w * x) for x in xs])
            UV.append([sh.uv(FW * (k + .5 + .49 * x), y0 + (y1 - y0) * f) for x in xs])
        g = F.loft(P, UV, W, crease=75)
        m = g.T[len(g.T) // 2]
        if KB.dot(KB.cross(sub(g.P[m[1]], g.P[m[0]]), sub(g.P[m[2]], g.P[m[0]])), n) * sg < 0:
            g.T, g.N = [q[::-1] for q in g.T], [tuple(-c for c in q) for q in g.N]
        out.append(g)
    side(kind, 1, [-1 + 2.0 * i / (cols - 1) for i in range(cols)])
    if back is not None:
        side(back, -1, [-1, 1])
    return KB.join(*out)


def boss_art():
    """a tear in team colour with a silver flame, framed in bronze: half of it, the middle at the left edge"""
    sh = F.Sheet(0, 0, 10.4, 36, 15, (40, 40, 60))
    ground(sh, SILVER, 71, 110, 16, 5)
    n = 40
    drop = lambda k: [(k * 9.6 * math.sin(math.pi * (i / float(n)) ** .72) ** 1.15, 18 + k * 17.4 * math.cos(math.pi * i / float(n))) for i in range(n + 1)]
    full = sh.mask([(-1, -1)] + [(-1, 37)] + [(12, 37), (12, -1)])
    inner = sh.mask([(-1, 18 + 17.4 * .84)] + drop(.84) + [(-1, 18 - 17.4 * .84)])
    bronze(sh, full, 72, .8, 150)
    sh.put(inner, F.relief(inner, 5, SILVER, .5, 118, 20, 73))
    q = []
    for k in range(7):                                          # fine flames under the enamel
        y = 6 + 3.6 * k
        q += _scroll([(.6, y), (2.6, y + .6), (4.4, y + 2.0)], .9, 1.3, .26, 1 if k % 2 else -1)
    sh.put(sh.strokes(q).point([int(i * .8) for i in range(256)]), (255, 255, 255))
    sh.clear(inner, .26)
    flame = [F.curve([(-.4, 31.0), (2.6, 24.0), (5.6, 19.0), (5.8, 13.4), (2.6, 10.2), (-.4, 9.4)], 24) + F.curve([(-.4, 12.2), (2.2, 12.8), (3.6, 15.0), (2.6, 18.4), (.9, 22.0), (-.4, 25.4)], 24)]
    silver(sh, sh.mask(*flame), 74, .5)
    silver(sh, sh.strokes([(drop(.86), .8), (drop(.985), .9)]), 75, .35)
    _vines(sh, 76, ([(5.8, 24.6), (5.2, 26.8), (3.4, 28.4)], .9, 1.4, .45, -1), ([(4.4, 8.0), (5.6, 9.4), (6.6, 11.6)], .8, 1.4, .4, -1))
    return sh


def boss(centre, long_, normal, h, w, W, seat=1.0):
    """the tear that sits on the feathers: h long, w wide; centre: its middle, long_: towards its point"""
    sh = sheet('boss', boss_art)
    a, n, s = frame(long_, normal)
    k, j = h / 34.8, w / 19.2
    out = []
    m = 12
    # rows from the point to the round end, each from edge to edge
    P, UV = [], []
    for i in range(m + 1):
        f = min(.995, max(.005, i / float(m)))
        o = 9.6 * math.sin(math.pi * f ** .72) ** 1.15
        y = 17.4 * math.cos(math.pi * f)
        row, ur = [], []
        for x in (-1, -.86, -.72, -.4, 0, .4, .72, .86, 1):
            e = 1 - max(abs(x), abs(2 * f - 1) ** 3)
            rise = seat + 2.6 * (1 - x * x) * math.sin(math.pi * f) + (1.0 if .10 < e < .20 else 0) - (1.6 if abs(x) == 1 else 0)
            row.append(add(add(add(centre, a, y * k), s, o * x * j), n, rise))
            ur.append(sh.uv(min(10.3, o * abs(x) + .05), 18 + y))
        P.append(row)
        UV.append(ur)
    g = F.loft(P, UV, W, crease=50)
    t = g.T[len(g.T) // 2]
    if KB.dot(KB.cross(sub(g.P[t[1]], g.P[t[0]]), sub(g.P[t[2]], g.P[t[0]])), n) < 0:
        g.T, g.N = [q[::-1] for q in g.T], [tuple(-c for c in q) for q in g.N]
    return g


SPINE = [(48.0, 30.0, 62.0), (30.0, 34.0, 64.2), (6.0, 40.6, 70.2), (-18.0, 46.8, 78.0), (-40.0, 52.8, 87.6), (-58.0, 57.8, 97.6), (-69.0, 60.6, 105.6)]


def wings(b):
    """two wings along the sides, folded back over the wheels, and the crest behind"""
    W = {b.node('body'): 1.0}
    fe, bo, edge, stone = [], [], [], []
    st, pn = vine_strip(), sheet('panel', panel_art)
    gemuv = lambda u, w: pn.uv(PW / 2 + 3.3 * (u + w) / 2, PW / 2 + 3.3 * (w - u) / 2)
    fine = F.curve(SPINE, 60)
    for sg in (1, -1):
        at = lambda f: _cr([(x, MID + sg * o, z) for x, o, z in fine], f * 60)
        T = lambda f: KB.unit(sub(at(min(1, f + .02)), at(max(0, f - .02))))
        IN = KB.unit((-.10, -.80 * sg, -.60))                   # from the spine down to the beam
        # -- three layers of feathers on both faces, the long ones first
        for kind, n, f0, f1, lmax, wd, lift, faces in ((0, 14, .10, .97, 1.0, 12.4, 0.0, (0,)), (1, 12, .07, .93, .60, 11.0, 1.1, (1, -1)), (2, 12, .05, .94, .29, 8.6, 1.9, (1, -1))):
            for i in range(n):
                f = f0 + (f1 - f0) * i / (n - 1.0)
                p, t = at(f), T(f)
                q = KB.unit(add(IN, t, -KB.dot(IN, t)))
                N = KB.cross(t, q)
                N = N if N[2] > 0 else tuple(-c for c in N)
                th = math.radians(66 - 60 * f ** 1.25)
                reach = 12 + 24 * min(1.0, f / .45) - 6 * max(0.0, f - .6) / .4
                L = min(reach / max(.16, math.sin(th)), 38 - 7 * f * f) * lmax
                d = add(tuple(c * math.cos(th) for c in t), q, math.sin(th))
                for face in faces or (0,):
                    up = tuple(c * (face or 1) for c in N)
                    r = add(add(p, up, lift), t, -1.0)
                    fe.append(feather(r, add(r, d, L), up, wd * (.8 + .3 * f), kind, W, .035 if kind == 0 else .05, .10 * sg * (face or 1), .03 * sg * (face or 1), 7 if kind == 0 else 5, 5 if kind < 2 else 3, .7, 3 if kind == 0 else None))
        # -- the spine: a bow of silver, thick at the shoulder
        path = [at(i / 22.0) for i in range(23)]
        prof = lambda f: [(x * k, h * (.5 + .5 * k)) for k in (.26 + .74 * math.sin(math.pi * min(1.0, (f + .16) / 1.16) ** .75) ** .8,) for x, h in ((-3.9, 0), (-3.3, 1.5), (-1.2, 2.1), (1.2, 2.1), (3.3, 1.5), (3.9, 0), (3.3, -1.5), (1.2, -2.1), (-1.2, -2.1), (-3.3, -1.5), (-3.9, 0))]
        edge.append(bar(path, prof, st, W, up=(0, .60 * sg, .80), crease=60))
        c = F.spiral(0, 0, 4.6, .8, 195, 560, 14)               # it ends in a curl
        o = at(0)
        curl = [(o[0] + 4.2 + q[0], o[1], o[2] + 1.0 + q[1]) for q in c]
        edge.append(bar(curl, lambda f: [(x * (1 - .6 * f), h * (1 - .6 * f)) for x, h in ((-1.4, 0), (-.8, .9), (.8, .9), (1.4, 0), (.8, -.9), (-.8, -.9), (-1.4, 0))], st, W, up=(0, 1, 0)))
        # -- the tears, one on each face
        f = .40
        p, t = at(f), T(f)
        q = KB.unit(add(IN, t, -KB.dot(IN, t)))
        N = KB.cross(t, q)
        N = N if N[2] > 0 else tuple(-c for c in N)
        for face in (1, -1):
            up = tuple(c * face for c in N)
            m = add(add(p, q, 7.4), t, 2.0)
            bo.append(boss(m, t, up, 38.0, 18.0, W, 3.0))
            s = add(add(m, t, -9.5), up, 5.0)
            stone.append(_out(F.dome(s, up, t, 2.6, 2.6, 2.0, gemuv, W, 8, 2)))
    # -- the crest
    C, U, N0 = (-66.2, MID, 63.0), KB.unit((-.13, 0, .99)), KB.unit((.99, 0, .13))
    size = lambda a: 34 + 25 * math.cos(a) ** 2.2 if abs(a) < math.pi / 2 else 30
    for kind, n, a1, k, wd, lift, faces in ((0, 13, 78, 1.0, 12.5, 0.0, (0,)), (1, 11, 72, .60, 11.5, 1.2, (1, -1)), (2, 9, 72, .36, 9.0, 2.1, (1, -1))):
        order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2.0))     # the middle one lies on top
        for j, i in enumerate(order):
            a = math.radians(-a1 + 2.0 * a1 * i / (n - 1))
            d = add(tuple(c * math.cos(a) for c in U), (0, 1, 0), math.sin(a))
            for face in faces or (0,):
                up = tuple(c * (face or 1) for c in N0)
                r = add(add(C, d, 3.0), up, lift + .10 * j)
                sgn = (a > .01) - (a < -.01)
                fe.append(feather(r, add(r, d, size(a) * k), up, wd, kind, W, .03, .09 * sgn * (face or 1), .05 * sgn * (-1 if face >= 0 else 1), 7 if kind == 0 else 5, 5 if kind < 2 else 3, .7, 3 if kind == 0 else None))
    for i in range(5):                                          # short ones below
        a = math.radians(180 - 52 + 26 * i)
        d = add(tuple(c * math.cos(a) for c in U), (0, 1, 0), math.sin(a))
        for face in (1, -1):
            up = tuple(c * face for c in N0)
            fe.append(feather(add(add(C, d, 2.0), up, .4), add(add(C, d, 25.0 - 2.4 * abs(i - 2)), up, .4), up, 9.5, 2, W, .03, 0, 0, 5, 5, .6))
    for face in (1, -1):
        up = tuple(c * face for c in N0)
        bo.append(boss(add(C, U, 12.0), U, up, 42.0, 20.5, W, 3.6))
        s = add(add(C, U, 1.6), up, 6.0)
        stone.append(_out(F.dome(s, up, U, 3.0, 3.0, 2.2, gemuv, W, 8, 2)))
    return [(KB.join(*fe), sheet('feather', feather_art)), (KB.join(*bo), sheet('boss', boss_art)), (KB.join(*edge), st), (KB.join(*stone), pn)]


# --------------------------------------------------------------------------- everything together
def make(data):
    """(Base with all parts, {texture path: (image, mask)}, density, {part: (triangles, points)})"""
    from PIL import Image
    import texatlas as TA
    b = KB.Base(data)
    core, streams, veils = shaft(b)
    metal, discs = wheels(b)
    stones, holds = crystals(b)
    parts = {'beams': beams(b), 'ribs': ribs(b), 'rings': rings(b), 'plates': panels(b), 'wheels': metal, 'cradles': [holds], 'wings': wings(b)}
    A = TA.Atlas(1024, 1024)
    size = {'panel': 1.15, 'feather': 1.0, 'boss': .8, 'strap': .85, 'rim': 1.0, 'plain': .7, 'cap': .8}
    names = {id(v[0] if isinstance(v, tuple) else v): k for k, v in _sheets.items()}
    pics = {}
    for q in parts.values():
        for g, sh in q:
            A.add(g, pics.setdefault(id(sh), sh.image()), size.get(names[id(sh)], 1.0))
    A.add(stones[0], stones[1].convert('RGBA'), .8)
    im, mask = A.build()
    full = lambda i: (i, Image.new('L', i.size, 255))
    pics = {TEX % '': (TA.bleed(im, mask), mask), TEX % 'Runes': full(rune_art()), LIGHT % 'Flow': full(E.flow_art()), LIGHT % 'Core': full(E.core_art(low=.16, high=.50)), LIGHT % 'Rim': full(E.rim_art(start=.58, k=.75))}
    ta, tw, tf, tc, tr, team = b.texture(TEX % ''), b.texture(TEX % 'Runes'), b.texture(LIGHT % 'Flow', 0, 3), b.texture(LIGHT % 'Core', 0, 3), b.texture(LIGHT % 'Rim'), b.texture('', 1)
    b.keep = [1, 2, 3, 4, 8]                                    # the flashes, the shock waves and the glow of every crystal
    solid = b.material((0, 0x10, team), (2, 0x10, ta))          # in two pieces: the game has taken 16,000 points at a time
    for names in (('beams', 'ribs', 'rings', 'plates', 'cradles'), ('wheels', 'wings')):
        b.add(KB.join(*[g for n in names for g, _ in parts[n]]), solid, 0)
    b.add(stones[0], b.material((0, 0x1, ta), (3, 0x1, tc, b.flow(0, -1, 7000), .10), (3, 0x3, tr, -1, .5)), 0)
    b.add(core, b.material((0, 0x1, tc, b.flow(0, -1, 5000)), (3, 0x3, tr)), 0)
    b.add(streams, b.material((3, 0x1, tf, b.flow(0, -1, 1500))), 0)
    b.add(veils, b.material((2, 0x11, tf, b.flow(0, -1, 1300))), 0)
    b.add(discs, b.material((3, 0x31, tw)), 9)
    count = {n: (sum(len(g.T) for g, _ in q), sum(len(g.P) for g, _ in q)) for n, q in parts.items()}
    count.update({n: (len(g.T), len(g.P)) for n, g in (('crystals', stones[0]), ('core', core), ('streams', streams), ('veils', veils), ('discs', discs))})
    return b, pics, A.density, count


def bombard(data):
    """(new Crystal Bombard, {texture path: (image, mask)}, notes)"""
    b, pics, _, _ = make(data)
    info = []
    mdx = b.write(slots=2, info=info)
    return mdx, pics, info
