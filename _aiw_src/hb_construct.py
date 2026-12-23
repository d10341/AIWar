"""The Highborne Arcane Construct rebuilt on the old Construct's skeleton (see hb_remake.py). It is no golem but a being
of gathered magic: streams of light that run up four legs, whirl into a human trunk and out into the arms (hb_energy.py),
without a face - only light burns inside the helmet. The old design's plates of maroon stone with silver edges and team
colour float around it, it carries the crystal spear, and the old smoke of magic still rises from it."""
import math
import random
import struct

import kitbash as KB
import forge as F
import hb_energy as E
from hb_remake import add, dist, lerp, sub
from hb_warden import _cr, _formed, _rim, _round, _scroll

MID = -0.9                              # the limbs' middle; the spine's joints lie at 1.4

# --------------------------------------------------------------------------- colours, by brightness
CRYSTAL = [(0, (10, 2, 24)), (40, (34, 6, 68)), (75, (68, 15, 126)), (110, (110, 30, 184)), (145, (156, 64, 228)), (180, (200, 124, 248)), (215, (232, 190, 255)), (255, (255, 242, 255))]
MAROON = [(0, (8, 3, 4)), (55, (30, 12, 13)), (105, (62, 27, 27)), (145, (98, 48, 45)), (185, (142, 82, 76)), (225, (198, 146, 136)), (255, (240, 214, 206))]
SILVER = [(0, (12, 12, 18)), (55, (52, 52, 62)), (105, (106, 106, 120)), (145, (158, 158, 172)), (185, (208, 208, 220)), (222, (240, 240, 248)), (255, (255, 255, 255))]
PALE = [(0, (52, 18, 92)), (50, (112, 58, 176)), (95, (172, 118, 232)), (140, (214, 182, 252)), (185, (238, 226, 255)), (225, (252, 248, 255)), (255, (255, 255, 255))]


# --------------------------------------------------------------------------- drawing
def _stone(sh, seed):
    """the whole sheet as polished dark red stone: clouds, pale veins, a few cracks"""
    from PIL import ImageFilter
    m = sh.mask([(sh.x0, sh.y0), (sh.x1, sh.y0), (sh.x1, sh.y1), (sh.x0, sh.y1)])
    sh.put(m, F.relief(m, 9, MAROON, .5, 104, 9, seed))
    w, h = sh.x1 - sh.x0, sh.y1 - sh.y0
    rnd = random.Random(seed)

    def walks(n, step, bend, length):
        out = []
        for _ in range(n):
            x, y, a = sh.x0 + w * rnd.random(), sh.y0 + h * rnd.random(), rnd.uniform(0, 360)
            q = [(x, y)]
            for _ in range(rnd.randint(*length)):
                a += rnd.uniform(-bend, bend)
                q.append((q[-1][0] + step * math.cos(math.radians(a)), q[-1][1] + step * math.sin(math.radians(a))))
            out.append(q)
        return out
    veins = sh.strokes([(F.curve(q, 16), F.taper(.55, .1, .1)) for q in walks(int(w * h / 90.0), 3.2, 34, (3, 6))]).filter(ImageFilter.GaussianBlur(.16 * sh.dpu))
    sh.put(veins.point([int(i * .42) for i in range(256)]), (150, 84, 82))
    sh.sheen(m, 66, 5.5, .13, seed + 1)
    sh.etch(sh.strokes([(q, F.taper(.24, .05, .05)) for q in walks(max(2, int(w * h / 300.0)), 1.9, 40, (3, 5))]), .5)
    return m


def _silver(sh, mask, seed, depth=.55):
    sh.shadow(mask, depth * 3.2, .55)
    sh.metal(mask, SILVER, depth, 1.0, 150, 12, True, seed)
    sh.sheen(mask, 58, 1.7, .26, seed + 3)


def _vines(sh, seed, *lines):
    """silver tendrils: (points, radius of the curl, turns, width, side)"""
    q = []
    for l in lines:
        q += _scroll(*l)
    _silver(sh, sh.strokes(q), seed, .34)


def _steps(a, b, d):
    """evenly spaced numbers from a to b, about d apart"""
    n = max(1, int(round((b - a) / d)))
    return [a + (b - a) * i / n for i in range(n + 1)]


def _field(sh, seed, *polys):
    """team colour with a fine engraved pattern under it"""
    m = sh.mask(*polys)
    sh.put(m, F.relief(m, 5, SILVER, .5, 118, 22, seed))
    from PIL import ImageChops
    q = []
    n = 0
    for y in _steps(sh.y0, sh.y1, 6.0):
        for x in _steps(sh.x0, sh.x1, 6.0):
            n += 1
            d = 1 if n % 2 else -1
            q += _scroll([(x - 2.6 * d, y - 2.2), (x - .6 * d, y - 1.6), (x + .9 * d, y - .1)], 1.2, 1.3, .34, d)
    sh.put(ImageChops.multiply(m, sh.strokes(q)), (255, 255, 255))
    sh.clear(m, .24)


def _arc(cx, cy, r, a0, a1, n=12, k=1.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * k * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


GLYPHS = [                              # signs of the old elven script in a square of -1..1
    [_arc(.15, 0, .85, 55, 305), _arc(.5, 0, .55, 95, 265), _arc(.05, 0, .10, 0, 360)],
    [F.spiral(0, .30, .62, .10, -90, 460), [(0, -.32), (-.05, -.7), (-.35, -1.0)], _arc(.55, -.75, .10, 0, 360)],
    [_arc(0, .95, .75, 200, 340), _arc(0, .30, .42, 0, 360), [(0, -.12), (0, -1.0)], _arc(0, -.62, .55, 20, 160)],
    [_arc(-.05, .48, .48, -40, 250), _arc(.05, -.48, .48, 140, 430), _arc(-.62, -.55, .10, 0, 360), _arc(.62, .55, .10, 0, 360)],
    [_arc(0, .1, .80, 160, 380), [(0, 1.0), (0, -.72)], _arc(-.42, .55, .12, 0, 360), _arc(.42, .55, .12, 0, 360)],
    [_arc(-.7, 0, .95, -58, 58), _arc(.7, 0, .95, 122, 238), _arc(0, 0, .13, 0, 360)],
    [F.spiral(-.25, -.35, .55, .08, 60, -420), [(.02, .12), (.30, .55), (.10, .98)], _arc(.62, -.1, .30, -80, 80)]]


def _runes(sh, seed, places, size):
    """glowing signs cut into the stone: places [(x, y)]"""
    from PIL import ImageFilter
    q = []
    for k, (x, y) in enumerate(places):
        q += [([(x + a * size * .8, y + b * size) for a, b in l], size * .26) for l in GLYPHS[(k + seed) % len(GLYPHS)]]
    m = sh.strokes(q)
    sh.solid(m)
    sh.put(m.filter(ImageFilter.GaussianBlur(size * .55 * sh.dpu)).point([min(255, int(i * 1.5)) for i in range(256)]), (120, 30, 176))
    sh.put(m, (226, 160, 255))
    sh.put(sh.strokes([(l, size * .11) for l, _ in q]), (255, 238, 255))


def _cuts(w, n, rim, lines=(), both=True):
    """places across a plate w units wide: close together at the rims and at the raised lines, n steps between"""
    q = [0, .35 * rim, .75 * rim, 1.1 * rim, 1.4 * rim]
    q += [w - x for x in q] if both else [w]
    for l in lines:
        q += [l - 1.5, l - .7, l, l + .7, l + 1.5]
    a, b = 1.4 * rim, w - (1.4 * rim if both else 0)
    for i in range(1, n):
        x = a + (b - a) * i / n
        if all(abs(x - y) > (b - a) / n * .55 for y in q):
            q.append(x)
    return [x / float(w) for x in sorted(set(round(x, 4) for x in q))]


def _surface(rows):
    """a smooth surface through rows of points: at(u, v), u along a row, v from the first row to the last"""
    return lambda u, v: _cr([_cr(r, max(0.0, min(1.0, u)) * (len(r) - 1)) for r in rows], max(0.0, min(1.0, v)) * (len(rows) - 1))


def plate(rows, w, h, W, inside, sh, sg=1, half=False, fold=False, nu=6, nv=7, line=None, keel=0.0, rim=2.4, high=1.5, back=2, closed=False):
    """a stone plate w x h units with a raised silver edge. rows: control points (x, side, z) from its first edge to the
    last. half: rows run from the middle of the body to one side, the other side is their mirror image; fold: the picture
    shows one half of the plate; line: a raised line at this share of h; keel: height of a ridge down the middle; closed:
    the two halves meet again at the far end"""
    at = _surface(rows)
    side = (lambda p, k: (p[0], MID + k * p[1], p[2]))
    vs = _cuts(h, nv, rim, [line * h] if line else [])
    if half:
        q = [i / float(nu) for i in range(nu + 1)] if closed else [1 - x for x in _cuts(w, nu, rim, [], False)[::-1]]    # the rim is at the outer end only
        us = [-x for x in q[:0:-1]] + q
        f = lambda u, v: side(at(abs(u), v), 1 if u >= 0 else -1)
        across = lambda u: w * abs(u)
        edge = (lambda u: 1e3) if closed else (lambda u: w * (1 - abs(u)))
        mid = lambda u: w * u
    else:
        us = _cuts(w, nu * (2 if fold else 1), rim, [w / 2.0] if keel else [])
        f = lambda u, v: side(at(u, v), sg)
        across = (lambda u: w * (.5 - abs(u - .5))) if fold else (lambda u: w * u)
        edge = lambda u: w * min(u, 1 - u)
        mid = lambda u: w * (u - .5)

    def height(u, v):
        d = min(edge(u), h * v, h * (1 - v))
        q = _rim(d, rim, high, .25) if d > 1e-6 else .10
        if line and d > rim * .8:
            q = max(q, .95 * math.exp(-((h * (v - line)) / .8) ** 2))
        if keel and d > 1e-6:
            q = max(q, .25 + keel * math.exp(-(mid(u) / 1.1) ** 2))
        return q
    return _formed(f, us, vs, height, lambda u, v: sh.uv(across(u), h * (1 - v)), W, side(inside, 1 if half else sg), back)


def _frame(sh, w, h, seed, rim=2.4, left=True, right=True):
    """the silver edge in the drawing of a plate"""
    e = 1.2
    q = [[(-e, h - rim), (w + e, h - rim), (w + e, h + e), (-e, h + e)], [(-e, -e), (w + e, -e), (w + e, rim), (-e, rim)]]
    if left:
        q.append([(-e, -e), (rim, -e), (rim, h + e), (-e, h + e)])
    if right:
        q.append([(w - rim, -e), (w + e, -e), (w + e, h + e), (w - rim, h + e)])
    _silver(sh, sh.mask(*q), seed, .8)
    n = []
    for y in (rim * .5, h - rim * .5):
        n.append(([(rim * .5 if left else -e, y), (w - rim * .5 if right else w + e, y)], .22))
    for x in ([rim * .5] if left else []) + ([w - rim * .5] if right else []):
        n.append(([(x, rim * .5), (x, h - rim * .5)], .22))
    sh.etch(sh.strokes(n), .5)


# --------------------------------------------------------------------------- the plates
def _fit(rows, at, k):
    """control points drawn nearer to the slender body: k their size around the point at"""
    return [[tuple(a + (c - a) * s for c, a, s in zip(p, at, k)) for p in r] for r in rows]


CHEST = [[(31.5, 0, 131.5), (30.6, 8, 134.2), (26.5, 17, 136.4), (19.5, 25.5, 135.6)],
         [(35.4, 0, 121.0), (34.2, 9, 122.8), (29.2, 18.5, 124.2), (21.5, 27.0, 123.4)],
         [(35.0, 0, 108.0), (32.8, 7.6, 110.4), (28.2, 15.6, 112.6), (22.5, 22.4, 114.2)],
         [(30.6, 0, 90.0), (29.0, 4.4, 95.0), (26.2, 9.4, 100.4), (22.6, 14.8, 105.8)]]
GORGET = _fit([[(31.5, 0, 137.0), (29.0, 7.8, 138.5), (22.0, 13.0, 142.0), (12.0, 14.0, 146.5), (3.0, 9.8, 150.0), (-.5, 0, 151.0)],
          [(33.8, 0, 132.0), (31.0, 9.0, 133.0), (22.8, 15.2, 135.6), (11.0, 16.6, 139.0), (0, 11.8, 141.8), (-4.5, 0, 142.6)],
          [(40.5, 0, 125.5), (37.0, 12.4, 126.6), (26.5, 20.6, 129.4), (10.0, 23.2, 131.8), (-5.0, 16.8, 133.6), (-11.5, 0, 134.4)]], (17.5, 0, 136), (0.70, 0.72, 0.90))
GORGET_IN = (15, 0, 138)
SHOULDER = _fit([[(35.0, 20.5, 143.0), (28.0, 22.0, 151.5), (16.0, 22.5, 155.5), (4.0, 22.0, 151.5), (-4.0, 20.5, 143.0)],
            [(41.0, 31.0, 137.0), (33.0, 35.0, 149.0), (16.5, 37.5, 154.5), (0.5, 35.0, 149.0), (-8.0, 31.0, 137.0)],
            [(41.5, 42.0, 127.0), (34.0, 49.0, 137.5), (16.5, 54.5, 143.5), (0.0, 49.0, 137.5), (-8.5, 42.0, 127.0)],
            [(37.0, 49.5, 118.0), (31.0, 57.0, 123.0), (16.5, 68.5, 125.5), (2.0, 57.0, 123.0), (-4.0, 49.5, 118.0)]], (15, 32, 132), (0.76, 0.8, 0.84))
SHOULDER_IN = (15.5, 27.5, 124)
HAUNCH = _fit([[(-60.0, 9.0, 75.0), (-52.0, 19.0, 84.0), (-40.0, 26.0, 88.0), (-27.0, 29.0, 84.0), (-16.0, 28.5, 73.0)],
          [(-68.0, 14.0, 65.0), (-60.0, 28.0, 72.0), (-43.0, 37.0, 75.0), (-25.0, 37.5, 72.0), (-12.0, 32.5, 62.0)],
          [(-69.5, 19.0, 50.0), (-62.0, 33.5, 55.0), (-45.0, 41.5, 57.0), (-26.0, 40.5, 55.0), (-13.5, 34.0, 48.0)],
          [(-64.5, 23.0, 37.0), (-58.0, 34.5, 35.0), (-46.0, 40.0, 25.0), (-31.5, 37.5, 32.0), (-20.5, 33.0, 37.0)]], (-37.5, 13, 62), (0.66, 0.7, 0.84))
HAUNCH_IN = (-39, 11, 59)
SKIRT = _fit([[(37.5, 14.0, 84.0), (35.0, 25.0, 92.0), (25.0, 34.0, 97.0), (12.0, 36.5, 94.0), (0.0, 33.0, 84.0)],
         [(44.5, 14.5, 70.0), (42.5, 29.0, 75.0), (30.5, 40.5, 78.0), (12.0, 43.5, 76.0), (-3.0, 37.5, 70.0)],
         [(45.5, 16.0, 54.0), (43.0, 31.5, 55.5), (31.0, 43.0, 56.5), (13.0, 46.0, 56.0), (-1.5, 40.5, 53.0)],
         [(41.0, 17.5, 40.0), (39.5, 29.0, 35.0), (30.0, 40.5, 24.0), (16.0, 43.5, 33.0), (3.5, 40.0, 39.0)]], (17, 24, 66), (0.64, 0.72, 0.84))
SKIRT_IN = (15.5, 17, 60)
HELM = _fit([[(33.4, 0, 158.8), (31.2, 4.4, 163.8), (26.8, 9.0, 165.4), (20.0, 12.2, 163.2)],
        [(32.0, 0, 168.6), (28.8, 5.8, 170.2), (23.2, 10.4, 169.8), (15.6, 13.2, 166.4)],
        [(23.0, 0, 178.0), (20.4, 6.2, 177.0), (15.6, 11.2, 174.0), (9.0, 13.8, 168.8)],
        [(6.0, 0, 183.6), (4.4, 5.6, 181.8), (1.8, 10.4, 177.6), (-1.6, 13.0, 170.6)],
        [(-11.5, 0, 184.6), (-11.0, 4.6, 182.8), (-10.0, 8.4, 178.4), (-9.6, 10.8, 171.2)],
        [(-27.0, 0, 193.0), (-24.4, 2.8, 190.0), (-21.4, 5.2, 184.6), (-18.6, 6.6, 177.0)]], (22, 0, 160), (.86, .84, .86))


def _bracer():
    """from the elbow to the wrist, over the outer side"""
    A, d, f_, o = (12.0, 52.0, 101.0), KB.unit((14.3, 0, -35.0)), KB.unit((35.0, 0, 14.3)), (0, 1.0, 0)
    rows = []
    for v in range(5):
        row = []
        for u in range(7):
            ph = math.radians(-104 + 208 * u / 6.0)
            m = math.cos(math.radians(-90 + 180 * u / 6.0))     # 1 in the middle
            t = v / 4.0
            run = (-3.0 - 15.0 * m ** 1.5) * (1 - t) + (36.0 + 6.0 * m ** 1.5) * t
            r = 14.2 + (3.4 * m ** 2) * (1 - t) ** 2 + 1.2 * t ** 2
            row.append(add(add(add(A, d, run), o, r * math.cos(ph)), f_, r * 1.02 * math.sin(ph)))
        rows.append(row)
    return rows


BRACER = _fit(_bracer(), (18.6, 51.0, 84.0), (.56, .54, .80))
BRACER_IN = (18.6, 51.0, 84.0)


def chest(b):
    w, h, line = 40.0, 45.0, .60
    sh = F.Sheet(-1.2, -1.2, w + 1.2, h + 1.2, 13, (40, 18, 18))
    _stone(sh, 11)
    y = h * (1 - line)
    _field(sh, 12, [(-2, -2), (w + 2, -2), (w + 2, y), (-2, y)])
    _vines(sh, 13, ([(5.0, y + 7.5), (12.0, y + 4.6), (20.0, y + 6.4), (26.5, y + 12.0)], 3.3, 1.7, 1.15, 1), ([(16.5, y + 5.0), (22.5, y + 3.4), (28.5, y + 3.6)], 2.1, 1.5, .9, 1),
           ([(6.5, y + 13.5), (11.0, y + 13.0), (14.6, y + 15.4)], 2.1, 1.6, .9, 1), ([(27.0, y + 4.0), (31.5, y + 5.4), (34.2, y + 9.6)], 1.5, 1.4, .8, 1), ([(4.0, y + 17.0), (9.0, y + 20.6), (20.0, y + 21.6), (30.0, y + 20.6)], 1.5, 1.3, .8, -1))
    _silver(sh, sh.mask([(-2, y - .9), (w + 2, y - .9), (w + 2, y + .9), (-2, y + .9)]), 14, .5)
    _vines(sh, 15, ([(1.0, 13.0), (6.0, 10.0), (11.5, 10.4)], 1.9, 1.5, .8, 1), ([(9.0, 10.0), (15.0, 7.0), (20.5, 8.0)], 1.6, 1.4, .7, 1))
    _frame(sh, w, h, 16, left=False)
    g = plate(CHEST, w, h, {b.node('Object10'): 1.0}, (10, 0, 114), sh, half=True, nu=8, nv=8, line=line)
    return g, sh.image()


def gorget(b):
    w, h = 58.0, 18.0
    sh = F.Sheet(-1.2, -1.2, w + 1.2, h + 1.2, 13, (40, 18, 18))
    _stone(sh, 21)
    _runes(sh, 1, [(4.2 + 7.1 * i, 9.2) for i in range(8)], 2.5)
    _frame(sh, w, h, 22, 2.1, left=False, right=False)
    return plate(GORGET, w, h, {b.node('Object10'): 1.0}, GORGET_IN, sh, half=True, nu=11, nv=3, rim=2.1, high=1.2, back=1, closed=True), sh.image()


def shoulders(b, follow):
    w, h, line = 54.0, 48.0, .62
    sh = F.Sheet(-1.2, -1.2, w / 2 + 1.2, h + 1.2, 13, (40, 18, 18))
    _stone(sh, 31)
    y = h * (1 - line)
    _field(sh, 32, [(-2, -2), (w, -2), (w, y), (-2, y)])
    _vines(sh, 33, ([(25.5, y + 2.6), (21.0, y + 6.4), (14.5, y + 8.4), (8.6, y + 13.0)], 2.9, 1.7, 1.1, -1), ([(17.5, y + 7.6), (12.0, y + 4.2), (7.0, y + 4.4)], 1.9, 1.5, .85, -1),
           ([(25.0, y + 9.0), (22.5, y + 15.5), (17.0, y + 20.0)], 2.2, 1.6, .95, -1), ([(24.0, y + 14.5), (23.6, y + 20.5), (22.0, y + 24.0)], 1.0, 1.3, .7, -1))
    _silver(sh, sh.mask([(-2, y - .9), (w, y - .9), (w, y + .9), (-2, y + .9)]), 34, .5)
    _vines(sh, 35, ([(25.5, 13.5), (20.0, 12.4), (14.4, 9.4)], 2.2, 1.6, .85, 1), ([(17.0, 11.0), (11.0, 11.6), (6.0, 9.6)], 1.6, 1.4, .7, 1))
    _silver(sh, sh.mask([(w / 2 - 1.1, -2), (w / 2 + 2, -2), (w / 2 + 2, h + 2), (w / 2 - 1.1, h + 2)]), 36, .5)
    _frame(sh, w / 2, h, 37, right=False)
    out = []
    for sg, s in ((1, 'L'), (-1, 'R')):
        out.append(plate(SHOULDER, w, h, {follow[s]: 1.0}, SHOULDER_IN, sh, sg, fold=True, nu=5, nv=8, line=line, keel=.9))
    return KB.join(*out), sh.image()


def helmet(b):
    """the swept helmet with its team-colour visor"""
    w, h, line = 17.0, 74.0, .235
    sh = F.Sheet(-1.2, -1.2, w + 1.2, h + 1.2, 16, (40, 18, 18))
    _stone(sh, 41)
    y = h * (1 - line)
    _field(sh, 42, [(-2, y), (w + 2, y), (w + 2, h + 2), (-2, h + 2)])
    _vines(sh, 43, ([(1.6, y - 3.0), (4.6, y - 8.0), (9.0, y - 10.8), (12.2, y - 16.0)], 1.8, 1.7, .85, -1), ([(5.0, y - 8.6), (3.6, y - 14.0), (5.0, y - 19.0)], 1.2, 1.6, .7, 1),
           ([(13.4, y - 21.0), (11.0, y - 26.0), (6.4, y - 28.4)], 1.5, 1.6, .75, -1), ([(4.6, y - 21.0), (3.0, y - 29.0), (4.6, y - 36.0)], 1.3, 1.6, .7, 1), ([(12.6, y - 26.5), (10.6, y - 34.0), (7.4, y - 41.0)], 1.1, 1.5, .6, -1))
    _vines(sh, 45, ([(1.6, h - 13.6), (6.6, h - 12.2), (10.8, h - 8.4)], 1.4, 1.5, .7, 1))
    _silver(sh, sh.mask([(-2, y - .8), (w + 2, y - .8), (w + 2, y + .8), (-2, y + .8)], [(-2, -2), (.95, -2), (.95, h + 2), (-2, h + 2)]), 44, .45)
    _frame(sh, w, h, 46, 1.7, left=False)
    top = {b.node('Object04'): 1.0}
    g = plate(HELM, w, h, top, (8, 0, 164), sh, half=True, nu=5, nv=12, line=line, keel=1.0, rim=1.7, high=1.15)
    return g, sh.image()


def haunches(b):
    w, h = 58.0, 54.0
    sh = F.Sheet(-1.2, -1.2, w + 1.2, h + 1.2, 12, (40, 18, 18))
    _stone(sh, 51)
    # the old plate's drawing: a bow from the rear edge over the top, down the front, and a curl in its middle
    _vines(sh, 52, ([(3.0, 14.0), (9.0, 26.0), (20.0, 37.0), (33.0, 40.0), (43.0, 34.0), (45.5, 24.0)], 5.2, 1.8, 1.7, -1), ([(12.0, 29.5), (17.0, 25.0), (24.0, 24.0)], 3.4, 1.7, 1.2, -1),
           ([(38.0, 38.5), (46.0, 41.0), (52.0, 37.0)], 2.2, 1.5, .95, -1), ([(24.0, 39.0), (20.0, 45.0), (12.5, 45.0)], 2.4, 1.6, 1.0, 1), ([(4.0, 12.0), (12.0, 13.0), (18.0, 8.5)], 2.0, 1.6, .95, -1),
           ([(45.4, 28.0), (50.0, 24.0), (53.0, 17.5)], 1.8, 1.5, .85, -1), ([(20.0, 9.5), (28.0, 11.5), (35.0, 8.0)], 1.9, 1.5, .9, 1))
    _runes(sh, 3, [(9.5, 38.0), (6.6, 31.0)] + [(38.0 + 5.4 * i, 8.0 + 2.4 * i) for i in range(3)], 2.1)
    _frame(sh, w, h, 53)
    out = [plate(HAUNCH, w, h, {b.node(n): 1.0}, HAUNCH_IN, sh, sg, nu=8, nv=7) for sg, n in ((1, 'Object19'), (-1, 'Object20'))]
    return KB.join(*out), sh.image()


def skirts(b):
    w, h = 54.0, 60.0
    sh = F.Sheet(-1.2, -1.2, w + 1.2, h + 1.2, 12, (40, 18, 18))
    _stone(sh, 61)
    # two bars and a scroll, as on the old plate
    _silver(sh, sh.strokes([(F.curve([(16.0, 4.0), (14.6, 24.0), (18.0, 43.0), (27.0, 57.0)], 24), 1.4), (F.curve([(38.0, 4.0), (39.4, 24.0), (36.0, 43.0), (27.0, 57.0)], 24), 1.4)]), 62, .5)
    _vines(sh, 63, ([(27.0, 8.0), (25.0, 18.0), (27.5, 28.0)], 3.8, 1.8, 1.3, 1), ([(27.0, 30.0), (28.5, 38.0), (26.4, 45.0)], 2.2, 1.7, 1.0, -1), ([(14.6, 24.0), (10.5, 30.0), (8.8, 37.0)], 2.2, 1.6, 1.0, 1),
           ([(39.4, 24.0), (43.5, 30.0), (45.2, 37.0)], 2.2, 1.6, 1.0, -1), ([(15.6, 14.0), (10.0, 17.0), (6.0, 14.5)], 1.7, 1.5, .85, -1), ([(38.4, 14.0), (44.0, 17.0), (48.0, 14.5)], 1.7, 1.5, .85, 1),
           ([(20.0, 47.0), (13.5, 49.5), (8.5, 47.0)], 1.7, 1.5, .85, -1), ([(34.0, 47.0), (40.5, 49.5), (45.5, 47.0)], 1.7, 1.5, .85, 1))
    _runes(sh, 5, [(27.0, 52.4)], 2.0)
    _frame(sh, w, h, 64)
    out = [plate(SKIRT, w, h, {b.node(n): 1.0}, SKIRT_IN, sh, sg, nu=8, nv=8) for sg, n in ((1, 'Object17'), (-1, 'Mesh01'))]
    return KB.join(*out), sh.image()


def bracers(b):
    """the guards on the forearms, team colour at the wrist"""
    w, h, line = 44.0, 50.0, .60
    sh = F.Sheet(-1.2, -1.2, w / 2 + 1.2, h + 1.2, 13, (40, 18, 18))
    _stone(sh, 71)
    y = h * (1 - line)
    _field(sh, 72, [(-2, -2), (w, -2), (w, y), (-2, y)])
    _vines(sh, 73, ([(20.5, y + 2.6), (17.0, y + 7.0), (11.5, y + 9.0), (6.8, y + 14.0)], 2.5, 1.7, 1.0, -1), ([(14.0, y + 8.0), (9.6, y + 4.4), (5.4, y + 4.8)], 1.6, 1.5, .8, -1), ([(20.0, y + 9.5), (18.4, y + 16.0), (14.4, y + 21.0)], 1.8, 1.6, .85, -1))
    _silver(sh, sh.mask([(-2, y - .9), (w, y - .9), (w, y + .9), (-2, y + .9)]), 74, .5)
    _vines(sh, 75, ([(20.5, 15.0), (16.0, 14.0), (11.4, 10.8)], 1.9, 1.6, .8, 1), ([(13.0, 12.0), (8.6, 12.8), (5.2, 10.8)], 1.3, 1.4, .65, 1))
    _silver(sh, sh.mask([(w / 2 - 1.0, -2), (w / 2 + 2, -2), (w / 2 + 2, h + 2), (w / 2 - 1.0, h + 2)]), 76, .5)
    _frame(sh, w / 2, h, 77, right=False)
    out = []
    for sg, n in ((1, 'Object07'), (-1, 'Object06')):
        out.append(plate(BRACER, w, h, {b.node(n): 1.0}, BRACER_IN, sh, sg, fold=True, nu=4, nv=8, line=line, keel=.9))
    return KB.join(*out), sh.image()


# --------------------------------------------------------------------------- crystal
def shard_art():
    """left pale crystal, right violet crystal: six faces side by side, the root below, the point above"""
    from PIL import ImageFilter
    sh = F.Sheet(0, 0, 26, 24, 14, (60, 30, 90))
    rnd = random.Random(5)
    for k in range(12):
        x = 2.0 * k + (.5 if k < 6 else 1.5)
        pale = k < 6
        ramp = PALE if pale else CRYSTAL
        lum = (118, 168, 92, 150, 196, 128)[k % 6]
        m = sh.mask([(x, -.5), (x + 2, -.5), (x + 2, 24.5), (x, 24.5)])
        sh.put(m, F.relief(m, 4, ramp, .22, lum - (0 if pale else 40), 16, 300 + k))
        # broken planes inside the stone
        for _ in range(5):
            y, d = rnd.uniform(0, 22), rnd.uniform(-3.5, 3.5)
            q = [(x, y), (x + 2, y + d), (x + 2, y + d + rnd.uniform(.6, 2.8)), (x, y + rnd.uniform(.3, 2.2))]
            up = rnd.random() < .6
            sh.put(sh.mask(q).filter(ImageFilter.GaussianBlur(.8)).point([int(i * rnd.uniform(.25, .5)) for i in range(256)]), (ramp[-2] if up else ramp[1])[1])
        sh.put(sh.strokes([([(x, y), (x + 2, y + rnd.uniform(-1.6, 1.6))], .09) for y in (rnd.uniform(1, 23) for _ in range(5))]).point([int(i * .7) for i in range(256)]), ramp[-2][1])
    lines = [([(2.0 * k + (.5 if k < 7 else 1.5), -.5), (2.0 * k + (.5 if k < 7 else 1.5), 24.5)], .20) for k in range(7)] + [([(2.0 * k + 13.5, -.5), (2.0 * k + 13.5, 24.5)], .20) for k in range(7)]
    m = sh.strokes(lines)
    sh.put(m.filter(ImageFilter.GaussianBlur(2.0)).point([int(i * .55) for i in range(256)]), (236, 196, 255))
    sh.put(m, (255, 246, 255))
    # the root is dark violet, the point pale
    from PIL import Image
    w, h = sh.size
    grad = Image.new('L', (1, h))
    grad.putdata([int(255 * max(0.0, (y / float(h) - .52) / .48) ** 1.2 * .80) for y in range(h)])
    sh.rgb.paste(Image.new('RGB', sh.size, (58, 14, 110)), (0, 0), grad.resize(sh.size))
    return sh


_shards = None


def shards():
    global _shards
    if _shards is None:
        _shards = shard_art()
        _shards.picture = _shards.image()
    return _shards


def gem(base, tip, r, W, violet=False, flat=1.0, ref=(0, 0, 1), rings=((0, .74), (.16, 1.0), (.60, .86)), seed=0, both=False, reach=(0.0, 1.0)):
    """a six-sided crystal from base to tip; r its radius, flat: across the other way; rings: (place, share of r);
    both: pointed at the base too; reach: which part of the picture's height it shows"""
    sh = shards()
    rnd = random.Random(seed * 7 + 3)
    d = KB.unit(sub(tip, base))
    L = dist(base, tip)
    a = KB.unit(add(ref, d, -KB.dot(ref, d)))
    c = KB.cross(d, a)
    x0 = 13.5 if violet else .5
    lean = [(rnd.uniform(-.10, .10), rnd.uniform(-.10, .10)) for _ in range(8)]
    ends = [rnd.uniform(-.09, .09) for _ in range(6)]
    rows, uvs = [], []
    spec = ([(0.0, 0.0)] if both else []) + list(rings) + [(1.0, 0.0)]
    for k, (t, share) in enumerate(spec):
        row, ur = [], []
        for j in range(7):
            an = 2 * math.pi * (j % 6) / 6.0 + .3
            tt = t + (ends[j % 6] if 0 < k < len(spec) - 1 and k == len(spec) - 2 else 0)
            p = add(base, d, L * tt)
            row.append(add(add(p, a, r * share * (math.cos(an) + lean[k][0])), c, r * flat * share * (math.sin(an) + lean[k][1])))
            y = reach[0] + (reach[1] - reach[0]) * min(1.0, max(0.0, tt))
            ur.append(sh.uv(x0 + 2.0 * j, 24.0 * y))
        rows.append(row)
        uvs.append(ur)
    return F.loft(rows, uvs, W, crease=16)


def _out(g):
    """g with its faces outward, seen from its own middle"""
    c = tuple(sum(p[k] for p in g.P) / len(g.P) for k in range(3))
    vol = 0.0
    for t in g.T:
        q = [sub(g.P[i], c) for i in t]
        vol += KB.dot(q[0], KB.cross(q[1], q[2]))
    if vol < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-x for x in n) for n in g.N]
    return g


# --------------------------------------------------------------------------- the spear
def _axis(a, side=0.0, up=0.0):
    """a point of the spear: a along the shaft"""
    d = KB.unit((1, 0, .04))
    return add(add((0, 54.0, 55.6), d, a), (-d[2], 0, d[0]), up) if not side else add(_axis(a, 0, up), (0, 1, 0), side)


def _lathe(rows, n, uv, W, crease=36, phase=0.0, ends=True):
    """a turned piece on the shaft: rows (a, radius)"""
    P = [[_axis(a, r * math.sin(phase + 2 * math.pi * j / n), r * math.cos(phase + 2 * math.pi * j / n)) for j in range(n + 1)] for a, r in rows]
    return _out(F.loft(P, [[uv(a, j / float(n)) for j in range(n + 1)] for a, _ in rows], W, crease=crease))


LIGHT = [(0, (46, 6, 104)), (70, (108, 32, 192)), (120, (164, 88, 240)), (165, (206, 150, 255)), (205, (236, 208, 255)), (255, (255, 255, 255))]


BLADE = [(76.0, 4.2, 3.4), (84.0, 10.5, 6.0), (96.0, 15.4, 7.8), (108.0, 14.0, 7.6), (128.0, 10.2, 6.2), (152.0, 6.0, 4.2), (170.0, 2.8, 2.2), (186.0, 0.0, 0.0)]


def spear(b):
    """[(blade and barbs, picture), (shaft and fittings, picture)]"""
    from PIL import ImageFilter
    W = {b.node('Object02'): 1.0}
    # -- the blade: its picture is the side view, every face with its own light
    sh = F.Sheet(50, -30, 188, 30, 8, (150, 80, 220))
    rnd = random.Random(9)
    full = sh.mask([(48, -32), (190, -32), (190, 32), (48, 32)])
    sh.put(full, F.relief(full, 8, LIGHT, .3, 150, 6, 401))
    for i in range(len(BLADE) - 1):
        (a0, h0, _), (a1, h1, _) = BLADE[i], BLADE[i + 1]
        for (k0, k1), v in zip(((1.0, .62), (.62, 0), (0, -.62), (-.62, -1.0)), (236, 196, 118, 166)):
            q = [(a0, h0 * k0), (a1, h1 * k0), (a1, h1 * k1), (a0, h0 * k1)]
            m = sh.mask(q)
            sh.put(m, F.relief(m, 5, LIGHT, .16, min(250, v + rnd.randint(-24, 24) + i * 4), 5, 410 + i))
    sh.sheen(full, 7, 1.6, .34, 402)
    for _ in range(64):                                         # planes inside the crystal
        a, z = rnd.uniform(60, 176), rnd.uniform(-13, 13)
        q = [(a, z), (a + rnd.uniform(5, 18), z + rnd.uniform(-7, 7)), (a + rnd.uniform(4, 22), z + rnd.uniform(-8, 8))]
        c = rnd.choice(((255, 255, 255), (238, 200, 255), (160, 206, 255), (128, 52, 214), (98, 24, 190)))
        k = rnd.uniform(.14, .40)
        sh.put(sh.mask(q).filter(ImageFilter.GaussianBlur(.6)).point([int(j * k) for j in range(256)]), c)
    root = sh.mask([(48, -32), (94, -32), (84, 32), (48, 32)]).filter(ImageFilter.GaussianBlur(70))
    sh.put(root.point([int(j * .62) for j in range(256)]), (104, 26, 190))
    ring = lambda hz, hy: [(hz, 0), (hz * .62, hy * .66), (0, hy), (-hz * .62, hy * .66), (-hz, 0), (-hz * .62, -hy * .66), (0, -hy), (hz * .62, -hy * .66), (hz, 0)]
    barbs = []
    for sg, pts in ((1, [(101, 7.0), (92, 17.0), (78, 24.0), (58, 27.5)]), (-1, [(99, 7.0), (91, 15.5), (80, 20.5), (65, 22.5)])):
        path = F.curve(pts, 6)
        rows = []
        for k, (a, z) in enumerate(path):
            t = k / 6.0
            pa, pb = path[max(0, k - 1)], path[min(6, k + 1)]
            tx, tz = KB.unit((pb[0] - pa[0], pb[1] - pa[1], 0))[:2]
            w = 5.8 * (1 - t ** 1.9) * (.8 + .2 * min(1, t * 4))
            rows.append([(a - tz * h, sg * (z + tx * h), y) for h, y in ring(w, w * .74)])
        barbs.append((sg, rows))
        for k in range(6):
            for j, v in enumerate((168, 128, 206, 240) if sg > 0 else (240, 200, 120, 160)):
                q = [rows[k][j][:2], rows[k][j + 1][:2], rows[k + 1][j + 1][:2], rows[k + 1][j][:2]]
                m = sh.mask(q)
                sh.put(m, F.relief(m, 4, LIGHT, .16, max(60, min(250, v - 60 + k * 20 + rnd.randint(-14, 14))), 5, 440 + k))
        edge = [([r[j][:2] for r in rows], .28) for j in (0, 1, 2, 3, 4)] + [([r[j][:2] for j in range(5)], .16) for r in rows[1:-1]]
        m = sh.strokes(edge)
        sh.put(m.filter(ImageFilter.GaussianBlur(3.0)).point([int(j * .7) for j in range(256)]), (240, 200, 255))
        sh.put(m, (255, 250, 255))
    core = sh.mask([(80, -1.6), (120, -1.2), (176, 0), (120, 1.2), (80, 1.6)]).filter(ImageFilter.GaussianBlur(16))
    sh.put(core.point([min(255, int(j * 1.3)) for j in range(256)]), (255, 240, 255))
    up = lambda k: [(a, h * k) for a, h, _ in BLADE]
    lines = sh.strokes([(up(k), .32) for k in (1.0, .62, .0, -.62, -1.0)] + [([(a, h), (a, h * .62), (a, 0), (a, -h * .62), (a, -h)], .16) for a, h, _ in BLADE[1:-1]])
    sh.put(lines.filter(ImageFilter.GaussianBlur(4.0)).point([int(j * .8) for j in range(256)]), (246, 206, 255))
    sh.put(lines, (255, 255, 255))
    blade = [_out(F.loft([[_axis(a, y, z) for z, y in ring(hz, hy)] for a, hz, hy in BLADE], [[sh.uv(a, z) for z, y in ring(hz, hy)] for a, hz, hy in BLADE], W, crease=9))]
    for sg, rows in barbs:
        blade.append(_out(F.loft([[_axis(a, y, z) for a, z, y in r] for r in rows], [[sh.uv(a, z) for a, z, y in r] for r in rows], W, crease=9)))
    # -- shaft, socket, pommel: the picture unrolls the shaft (a, around)
    st = F.Sheet(-80, 0, 96, 22, 9, (40, 18, 18))
    _stone(st, 81)
    box = lambda a0, a1: [(a0, -1), (a1, -1), (a1, 23), (a0, 23)]
    # bands of silver wound around the stone
    wind = [([(a, -1), (a + 13, 23)], 1.1) for a in range(-60, 70, 9)]
    _silver(st, st.strokes(wind), 82, .34)
    for a0, a1, k in ((-24, 6, 83), (46, 62, 84)):               # cloth in the team's colour
        m = st.mask(box(a0, a1))
        st.put(m, F.relief(m, 3, SILVER, .4, 128, 14, k))
        st.etch(st.strokes([([(a, -1), (a + 5, 23)], .42) for a in _steps(a0 - 6, a1 + 1, 2.6)]), .75)
        st.clear(m, .30)
    silver = [(-80, -44), (-27, -23), (5, 9), (24, 27), (43, 47), (61, 96)]
    _silver(st, st.mask(*[box(a0, a1) for a0, a1 in silver]), 85, .7)
    st.etch(st.strokes([([(a, -1), (a, 23)], .3) for a in (-48, -52, -58, -64, -25, 7, 25.5, 45, 64.5, 69, 74, 79)]), .7)
    _vines(st, 86, *[([(64 + 0 * k, 1.5 + 5.5 * k), (70, 1.0 + 5.5 * k), (75, 2.4 + 5.5 * k)], 1.5, 1.5, .7, 1) for k in range(4)])
    uv = lambda a, f: st.uv(a, 22.0 * f)
    R = 3.3
    prof = [(-46, 3.0), (-45, 4.3), (-43.6, 4.3), (-43, R), (-28, R), (-27.4, 4.5), (-23.4, 4.5), (-22.8, R + .5), (4.6, R + .5), (5.2, 4.5), (8.8, 4.5), (9.4, R), (23.4, R), (24, 4.2), (27, 4.2), (27.6, R), (42.6, R), (43, 4.3), (46.6, 4.3), (47, R + .5),
            (60.6, R + .5), (61, 4.6), (62.6, 5.2), (64.0, 5.2), (65, 4.2), (70, 4.4), (75, 6.4), (79, 7.6), (81, 7.4), (82.5, 6.0)]
    fit = [_lathe(prof, 10, uv, W)]
    fit.append(_lathe([(-46, 3.0), (-48, 5.4), (-51, 7.0), (-55, 7.4), (-58, 6.2), (-59, 4.6)], 10, uv, W))
    for a, dirs, L, r0 in ((79, 1, 17.0, 6.6), (-54, -1, 15.0, 6.4)):  # claws that grip the blade and the stone at the end
        for j in range(4):
            an = math.pi / 4 + math.pi / 2 * j
            path = F.curve([(0, r0), (.32, r0 + 3.4), (.68, r0 + 4.4), (1.0, r0 + 2.2)] if dirs > 0 else [(0, r0), (.35, r0 + 2.0), (.7, r0 + 1.4), (1.0, r0 - 2.6)], 5)
            rows, uvs = [], []
            for k, (t, r) in enumerate(path):
                w = 1.7 * (1 - (k / 5.0) ** 2.2) + .02
                cy, cz = r * math.sin(an), r * math.cos(an)
                rows.append([_axis(a + dirs * L * t + x * .5, cy + w * (math.cos(an) * q + math.sin(an) * h), cz + w * (-math.sin(an) * q + math.cos(an) * h)) for q, h, x in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0))])
                uvs.append([st.uv(84 + 8 * t, 3 + 2.0 * i) for i in range(5)])
            fit.append(_out(F.loft(rows, uvs, W, crease=50)))
    end = _out(gem(_axis(-52), _axis(-80), 6.0, W, False, 1.0, (0, 1, 0), ((0, .5), (.22, 1.0), (.58, .80)), 12, reach=(.10, .98)))
    return [(KB.join(*blade), sh.image()), (KB.join(*fit), st.image()), (end, shards().picture)]


def heart(b):
    """the stone on the chest: a silver star with a great crystal, and the light in it"""
    at = _surface(CHEST)
    W = {b.node('Object10'): 1.0}
    o = at(0, .53)
    o = (o[0] + .4, MID, o[2])
    n = KB.unit((1, 0, -.10))
    u = KB.unit(KB.cross((0, 1, 0), n))
    u = u if u[2] > 0 else tuple(-c for c in u)
    s = KB.cross(u, n)
    P = lambda x, y, h: add(add(add(o, s, x), u, y), n, h)
    sh = F.Sheet(-14.5, -18.5, 14.5, 18.5, 14, (40, 18, 18))
    def star(k):
        r = [17.0 if i % 8 == 0 else 13.0 if i % 4 == 0 else 10.6 if i % 2 == 0 else 7.6 for i in range(16)]
        return [(q * k * math.sin(math.pi * i / 8), q * k * math.cos(math.pi * i / 8)) for i, q in enumerate(r)]
    _stone(sh, 91)
    m = sh.mask(star(1.06))
    _silver(sh, m, 92, .9)
    sh.etch(sh.strokes([(star(.80) + star(.80)[:1], .3)]), .7)
    ring = [star(1.0) + star(1.0)[:1], star(.90) + star(.90)[:1], star(.70) + star(.70)[:1], [(5.4 * math.sin(math.pi * i / 8), 7.4 * math.cos(math.pi * i / 8)) for i in range(17)]]
    high = (.4, 1.9, 2.9, 2.4)
    setting = F.loft([[P(x, y, h) for x, y in r] for r, h in zip(ring, high)], [[sh.uv(x, y) for x, y in r] for r in ring], W, crease=34)
    t = setting.T[0]
    if KB.dot(KB.cross(sub(setting.P[t[1]], setting.P[t[0]]), sub(setting.P[t[2]], setting.P[t[0]])), n) < 0:
        setting.T, setting.N = [t[::-1] for t in setting.T], [tuple(-c for c in q) for q in setting.N]
    # the crystal: cut like a drop, eight faces in three rings
    g2 = F.Sheet(-6, -8, 6, 8, 20, (170, 90, 230))
    from PIL import ImageFilter
    cut = [[(5.4 * k * math.sin(math.pi * i / 4), 7.4 * k * math.cos(math.pi * i / 4)) for i in range(9)] for k in (1.02, .66, .28)]
    lum = (190, 230, 160, 120, 96, 130, 176, 240)
    for r in range(3):
        for i in range(8):
            q = [cut[r][i], cut[r][i + 1]] + ([cut[r + 1][i + 1], cut[r + 1][i]] if r < 2 else [(0, 0)])
            v = min(255, lum[(i + 3 * r) % 8] + 12 * r)
            c = [int(a + (b_ - a) * v / 255.0) for a, b_ in zip((96, 10, 170), (255, 232, 255))]
            g2.put(g2.mask(q), tuple(c))
    g2.put(g2.mask(_round(0, 0, 4.6)).filter(ImageFilter.GaussianBlur(24)).point([int(i * .55) for i in range(256)]), (255, 236, 255))
    g2.put(g2.strokes([(r, .12) for r in cut] + [([cut[0][i], (0, 0)], .10) for i in range(8)]), (255, 255, 255))
    rows = [(1.0, 2.1), (.66, 5.0), (.28, 6.4), (0.0, 6.8)]
    stone = F.loft([[P(5.4 * k * math.sin(math.pi * i / 4), 7.4 * k * math.cos(math.pi * i / 4), h) for i in range(9)] for k, h in rows], [[g2.uv(5.4 * k * math.sin(math.pi * i / 4), 7.4 * k * math.cos(math.pi * i / 4)) for i in range(9)] for k, h in rows], W, crease=10)
    t = stone.T[0]
    if KB.dot(KB.cross(sub(stone.P[t[1]], stone.P[t[0]]), sub(stone.P[t[2]], stone.P[t[0]])), n) < 0:
        stone.T, stone.N = [t[::-1] for t in stone.T], [tuple(-c for c in q) for q in stone.N]
    return [(setting, sh.image()), (stone, g2.image())]


# --------------------------------------------------------------------------- the figure of light
def limbs(b):
    """a slender human trunk on a slender four-legged body, all of it light: (Figure, fingers, toes)"""
    n = b.node
    f = E.Figure(2.3)
    y = MID
    feet = []
    front, chest, mid_, rear, top = n('Object11'), n('Object10'), n('Object18'), n('Mesh04'), n('Object04')
    # trunk: narrow at the waist, wide at the shoulders; everything rises to the breast and whirls a little
    f.limb((17.5, y, 79), (19.6, y, 101), 8.4, 7.6, E.blend(front, chest, .15, .75), 38, 1, 0, 'waist')
    for s in (1, -1):
        f.limb((19.0, y + s * 3.4, 99), (17.0, y + s * 10.0, 121), 6.6, 10.4, {chest: 1.0}, 30, 1, 22, 'ribs')
        arm, fore = (n('Object09'), n('Object07')) if s > 0 else (n('Object08'), n('Object06'))
        f.limb((16.6, y + s * 8, 127.5), (14.6, y + s * 30.5, 133.4), 8.4, 7.0, E.blend(chest, {chest: .35, arm: .65}, .35, 1.0), -26 * s, 1, 40, 'shoulder')
        f.limb((14.4, y + s * 33.4, 132.6), (12.4, y + s * 50.0, 102), 7.2, 4.0, E.blend({arm: 1.0}, {arm: .6, fore: .4}, .72, 1.0), 24 * s, 1, 64, 'arm')
        f.limb((14.6, y + s * 41.0, 120), (13.4, y + s * 45.6, 111), 5.6, 5.0, {arm: 1.0}, 24 * s, 1, 78, 'biceps')
        f.limb((12.2, y + s * 50.8, 100), (25.4, y + s * 51.2, 68), 4.2, 2.9, E.blend({arm: .4, fore: .6}, fore, 0, .22), 24 * s, 1, 100, 'forearm')
        f.limb((14.2, y + s * 51.0, 94.6), (18.4, y + s * 51.2, 84), 5.2, 4.4, {fore: 1.0}, 24 * s, 1, 106, 'forearm muscle')
        hand = n('Mesh08') if s > 0 else n('Mesh07')
        f.limb((24.6, y + s * 51.4, 69.6), (27.0, y + s * 52.0, 65.6), 2.4, 2.8, E.blend(fore, hand, .1, .9), 24 * s, 1, 134, 'wrist')
        if s > 0:
            f.limb((26.4, 52.0, 66.0), (32.4, 56.0, 64.6), 2.2, 2.2, {hand: 1.0}, 0, 1, 140, 'palm')
        else:
            f.limb((25.6, y - 51.6, 66.4), (23.6, y - 51.8, 61.0), 2.0, 1.6, {hand: 1.0}, 0, 1, 140, 'palm')
            f.limb((26.8, y - 51.6, 66.4), (31.4, y - 51.8, 61.0), 2.0, 1.6, {hand: 1.0}, 0, 1, 140, 'palm')
    f.limb((18.0, y, 130), (22.4, y, 146), 4.6, 2.2, E.blend(chest, top, .35, .95), 46, 1, 44, 'neck')
    f.limb((24.0, y, 154), (20.6, y, 163), 6.0, 7.4, {top: 1.0}, 40, 1, 62, 'head')
    f.limb((26.4, y, 156), (31.0, y, 145.4), 4.8, 1.2, {top: 1.0}, 10, -1, 62, 'chin')
    # the four-legged part: deep in front, tucked up behind
    f.limb((18.6, y, 77), (-10, y, 74.5), 10.0, 7.6, E.blend(front, {mid_: .5, rear: .5}, .05, .85), 20, -1, -20, 'barrel')
    f.limb((-10, y, 74.5), (-38, y, 72.5), 7.6, 9.0, E.blend({mid_: .5, rear: .5}, rear, 0, .4), 20, -1, 8, 'loin')
    for s in (1, -1):
        leg, shin, toe = [n(q) for q in (('Object17', 'Object13', 'Object12') if s > 0 else ('Mesh01', 'Mesh02', 'Mesh03'))]
        f.limb((18.4, y + s * 2.6, 93), (22.0, y + s * 19.6, 71.0), 5.0, 7.2, E.blend(E.blend(chest, front, 0, .5)(.5), leg, .3, 1.0), 16 * s, -1, -44, 'hip')
        f.limb((14.0, y + s * 6.0, 78), (21.0, y + s * 18.0, 69.0), 8.0, 6.6, E.blend(front, leg, .2, .95), 16 * s, -1, -44, 'groin')
        f.limb((22.0, y + s * 20.6, 70), (10.6, y + s * 32.2, 46.4), 7.2, 3.2, E.blend(leg, {leg: .55, shin: .45}, .8, 1.0), 18 * s, -1, -18, 'fore leg')
        f.limb((10.4, y + s * 32.6, 45.4), (19.2, y + s * 33.0, 19.0), 3.4, 2.4, E.blend(E.blend({leg: .45, shin: .55}, shin, 0, .2)(1), {shin: .5, toe: .5}, .8, 1.0), 16 * s, -1, 10, 'fore shin')
        for (kx, ky, kz), (tx, ty) in (((32.0, 36.0, 8.8), (48.0, 38.6)), ((27.0, 42.4, 8.2), (37.0, 51.6)), ((27.6, 28.6, 8.2), (38.4, 24.4)), ((11.8, 36.0, 7.0), (2.0, 39.6))):
            feet.append(((18.6, y + s * 33.0, 21.0), (kx, y + s * ky, kz), (tx, y + s * ty, .4), shin, toe, 2.5))
        leg, shin, toe = [n(q) for q in (('Object19', 'Mesh05', 'Mesh06') if s > 0 else ('Object20', 'Object15', 'Object14'))]
        f.limb((-34, y + s * 6, 72), (-38, y + s * 13.4, 65), 8.8, 8.8, E.blend(rear, leg, .1, 1.0), 14 * s, -1, 36, 'rump')
        f.limb((-38, y + s * 13.8, 64), (-31.0, y + s * 20.0, 48.6), 8.6, 5.0, {leg: 1.0}, 16 * s, -1, 46, 'thigh')
        f.limb((-31.4, y + s * 19.8, 47.6), (-39.6, y + s * 14.8, 31.4), 4.8, 2.9, E.blend(leg, {leg: .5, shin: .5}, .75, 1.0), 16 * s, -1, 62, 'hock')
        f.limb((-39.8, y + s * 14.8, 30.6), (-42.4, y + s * 17.0, 12.6), 2.9, 2.2, E.blend({leg: .4, shin: .6}, {shin: .5, toe: .5}, .3, 1.0), 12 * s, -1, 80, 'hind shin')
        for (kx, ky, kz), (tx, ty) in (((-30.4, 20.0, 7.8), (-17.0, 22.4)), ((-35.0, 26.6, 7.4), (-26.6, 36.0)), ((-34.0, 11.8, 7.2), (-25.6, 7.6)), ((-50.4, 19.6, 6.2), (-59.4, 22.4))):
            feet.append(((-42.2, y + s * 16.8, 14.6), (kx, y + s * ky, kz), (tx, y + s * ty, .4), shin, toe, 2.3))
    # the tail streams away behind
    t = [n(q) for q in ('Object21', 'Object22', 'Object23', 'Object16')]
    P = [(-44, 1.0, 76), (-54.2, 1.4, 81), (-66.9, 1.4, 72.4), (-82.3, 1.4, 60.6), (-89.6, 1.4, 39.4), (-88.0, 1.4, 14)]
    for i, (p, q, r0, r1) in enumerate(zip(P, P[1:], (7.6, 5.6, 4.8, 3.8, 2.4), (5.6, 4.8, 3.8, 2.4, .3))):
        w = [rear] + t
        f.limb(p, q, r0, r1, E.blend(w[i], w[i + 1], .55, 1.0) if i < 4 else {t[3]: 1.0}, 34, 1, -100 + 20 * i, 'tail')
    # fingers: (path, radius, bones). The left hand is closed around the shaft, the right one open
    out = []
    W, c = {n('Mesh08'): 1.0}, 54.0
    for x in (24.6, 29.2, 33.8, 38.2):
        out.append(([(26.8 + .3 * (x - 28), 52.4, 66.6), (x - .2, c + 3.4, 64.9), (x + .3, c + 7.3, 58.6), (x + .1, c + 3.9, 51.6), (x, c - 1.2, 50.6), (x - .4, c - 4.6, 53.4)], 2.5, W))
    out.append(([(27.0, 51.6, 67.0), (36.2, c - 4.8, 65.0), (40.8, c - 6.2, 58.4), (40.6, c - 2.4, 52.2), (38.6, c + 1.6, 50.4)], 2.6, W))
    W, c = {n('Mesh07'): 1.0}, y - 51.4
    for x, dx, L in ((21.6, -.26, .90), (26.0, -.07, 1.04), (30.4, .10, 1.0), (34.4, .28, .86)):
        p = (x, c - .3, 58.8)
        q = add(p, KB.unit((dx, .10, -1)), 8.4 * L)
        r = add(q, KB.unit((dx * 1.1, .40, -1)), 7.4 * L)
        out.append(([(26.8 + .36 * (x - 28), c, 65.4), p, q, r, add(r, KB.unit((dx * 1.2, .72, -1)), 8.0 * L)], 2.3, W))
    out.append(([(27.4, c, 66.6), (34.6, c + 3.4, 62.0), (38.8, c + 6.0, 55.4), (39.6, c + 8.8, 46.0)], 2.4, W))
    return f, out, feet


# --------------------------------------------------------------------------- streams of light
COLS = 8                                # pictures side by side in E.flow_art
_col = lambda c, m=.04: ((c + m) / COLS, (c + 1 - m) / COLS)


def _soft(line, turns):
    """the line without kinks"""
    for _ in range(turns):
        line = line[:1] + [(tuple((a + 2 * b + c) / 4 for a, b, c in zip(p[0], q[0], r[0])), KB.unit(tuple(a + 2 * b + c for a, b, c in zip(p[1], q[1], r[1])))) + tuple(q[2:]) for p, q, r in zip(line, line[1:], line[2:])] + line[-1:]
    return line


def _band(line, fig, k, u, tall, cols, v0, ends=(.16, .22), tile=70.0, thin=.12, soft=0):
    """a stream along a line of E.streams: as wide as k times the distance to its neighbours, pointed at both ends"""
    line = E.thinned(line, thin, 3)
    L = [0.0]
    for p, q in zip(line, line[1:]):
        L.append(L[-1] + dist(p[0], q[0]))

    def at(x):
        x *= L[-1]
        for i in range(len(L) - 1):
            if x <= L[i + 1]:
                return line[i][2] + (line[i + 1][2] - line[i][2]) * (x - L[i]) / max(1e-6, L[i + 1] - L[i])
        return line[-1][2]
    w = lambda x: at(x) * k * min(1.0, x / ends[0]) ** .7 * max(0.0, min(1.0, (1 - x) / ends[1])) ** .7 + .10
    free = next((i for i, q in enumerate(line) if len(q) > 3), None)
    return E.ribbon(line, fig.along([q[0] for q in line], free, soft), w, lambda x: tall * w(x), u, v0, tile, cols)


def light(b):
    """the figure of light: {'core': the glow inside, 'hands': .., 'streams': .., 'threads': .., 'veils': ..}"""
    f, fingers, feet = limbs(b)
    core = f.skin(4.0)
    f.bind(core)
    rnd = random.Random(5)
    seeds = list(core.P)
    rnd.shuffle(seeds)
    out = {'core': core}
    # fingers and toes: every one a stream that runs out into a point
    ends = []
    for k, (path, w, W) in enumerate(fingers):
        r = random.Random(20 + k)
        ends.append(E.tube(F.curve(path, 12), lambda x, w=w: w * (1 - x ** 1.6) ** .6 + .05, lambda x, W=W: W, _col((0, 1, 5, 0, 1)[k % 5]), r.random(), 46.0, 6))
    # broad streams that cover the body
    lines = f.streams(seeds, lambda r, p: max(2.7, min(6.6, .84 * r ** .85)), lambda r: r.uniform(50, 130), step=2.0, seed=2)
    gs = []
    for k, l in enumerate(lines):
        r = random.Random(k)
        gs.append(_band(l, f, r.uniform(.78, 1.06), _col(r.choice((0, 0, 1, 1, 0, 4, 2, 5))), .27, 4 if sum(q[2] for q in l) > 4.6 * len(l) else 3, r.random()))
    for k, (p, q, e, shin, toe, w) in enumerate(feet):
        r = random.Random(50 + k)
        path = F.curve([p, lerp(p, q, .5), q, add(lerp(q, e, .5), (0, 0, .9)), e], 9)
        ends.append(E.tube(path, lambda x, w=w: w * 1.12 * (1 - x) ** .62 + .06, lambda x, a=p, c=q, s=shin, t=toe: E.blend({s: .5, t: .5}, t, 0, 1)(min(1.0, dist(x, a) / dist(a, c))), _col((5, 0, 1, 2)[k % 4]), r.random(), 46.0, 6))
    out['hands'] = KB.join(*ends)
    out['streams'] = KB.join(*gs)
    # threads that leave the body and curl away
    g2 = f.turned(lambda x: x * 1.15 + (5 if x >= 0 else -5))
    rnd.shuffle(seeds)
    th = []
    for k, l in enumerate(g2.streams(seeds, lambda r, p: max(7.0, min(15.0, 2.4 * r ** .85)), lambda r: r.uniform(36, 80), step=2.0, seed=3, off=.9, least=1.6, stop=lambda p: p[2] > 146)):
        r = random.Random(100 + k)
        l = [(p, n, 1.0) for p, n, _ in l]
        l = _soft(E.loose(l, r.uniform(10, 22), r.uniform(40, 120) * r.choice((1, -1)), up=(-.35, 0, .25)), 2)
        th.append(_band(l, f, r.uniform(2.6, 4.4), _col(r.choice((5, 0, 0, 2))), .26, 3, r.random(), (.35, .75), 90.0, .12, 3))
    out['threads'] = KB.join(*th)
    # veils: wide soft ribbons that wind around the limbs at a distance
    g3 = f.turned(lambda x: 50 if x >= 0 else -50)
    ve = []
    start = [(28, MID - 4, 96), (8, MID + 4, 108), (-20, MID + 10, 74), (13, MID + 52, 104), (13, MID - 52, 104), (-62, 1, 80), (12, MID + 36, 52), (12, MID - 36, 52)]
    for k, l in enumerate(g3.streams(start, lambda r, p: max(7.0, min(13, 1.6 * r)), lambda r: r.uniform(90, 160), step=2.2, seed=4, off=5.0, least=2.0, stop=lambda p: p[2] > 146)):
        r = random.Random(300 + k)
        l = [(p, n, 1.0) for p, n, _ in l]
        l = _soft(E.loose(l, r.uniform(16, 30), r.uniform(30, 90) * r.choice((1, -1)), up=(-.5, 0, .4)), 45)
        ve.append(_band(l, f, r.uniform(11.0, 15.0) if k < 3 else r.uniform(7.0, 9.5), _col((6, 7, 6, 7, 6, 6, 7, 6)[k % 8], .01), .05, 5, r.random(), (.35, .5), 90.0, .15, 8))
    # and behind the helmet a plume of light streams away like hair
    hair, veil = plume(b)
    out['streams'] = KB.join(out['streams'], hair)
    out['veils'] = KB.join(KB.join(*ve), veil)
    return out


def _both(a, b):
    """quaternion of the turn b, then a"""
    (x, y, z, w), (i, j, k, r) = a, b
    return (w * i + x * r + y * k - z * j, w * j - x * k + y * r + z * i, w * k + x * j - y * i + z * r, w * r - x * i - y * j - z * k)


def _sway(m, size, lag, back):
    """rotation track of one joint of the plume: it swings to and fro in every sequence, lag: a share of a swing behind the
    one above it; back: degrees that it blows backwards while the body moves"""
    keys = []
    for name, s, e in sorted(m.seqs, key=lambda q: q[1]):
        q = name.lower()
        n = max(1, int(round((e - s) / (1500.0 if q.startswith('stand') else 850.0))))
        k_ = min(8 * n, 160)
        push = back * (1.0 if q.startswith('walk') else .5 if q.startswith(('attack', 'spell')) else 0)
        for k in range(k_ + 1):
            a = 2 * math.pi * (n * k / float(k_) - lag)
            keys.append((int(round(s + (e - s) * k / float(k_))), _both(KB.turned((0, 1, 0), push + size * math.sin(a)), KB.turned((1, 0, 0), size * .8 * math.sin(a + 1.1)))))
    return KB.track(b'KGRT', keys)


def plume(b):
    """(streams, veils) that leave the back of the head"""
    top = b.node('Object04')
    P = [(9.0, MID, 165.0), (-4.0, MID, 158.0), (-11.0, MID, 140.0), (-16.0, MID, 121.0)]
    joints, up = [], top
    for i, p in enumerate(P):
        up = b.bone('Plume%d' % (i + 1), up, p, _sway(b.m, (1.5, 4.0, 6.0, 8.0)[i], (0, .10, .22, .36)[i], (2.0, 7.0, 8.0, 8.0)[i]))
        joints.append(up)
    L = [0.0]
    for p, q in zip(P, P[1:]):
        L.append(L[-1] + dist(p, q))

    def shares(p):
        # how far along the joints: by the height below the crown
        s = min(range(3), key=lambda i: _seg(P[i], P[i + 1], p)[0])
        t = _seg(P[s], P[s + 1], p)[1] + s
        i = min(3, int(t))
        r = t - i
        return {joints[i]: 1.0} if r < .04 or i == 3 else {joints[i]: 1 - r, joints[i + 1]: r}
    rnd = random.Random(9)
    hair, veil = [], []
    for k in range(12):
        a = -1 + 2 * (k % 7) / 6.0 if k < 7 else -.8 + 1.6 * (k - 7) / 5.0
        low = 0 if k < 7 else 1                                  # an outer and an inner layer
        j = lambda w: rnd.uniform(-w, w)
        s = 1 - .16 * abs(a) - .12 * low
        path = [(13.0 - 3 * low, MID + 5.4 * a, 167.5 - 5.5 * a * a - 3 * low), (3.0 - 2.0 * abs(a), MID + 8.2 * a, 165.0 - 7.5 * a * a - 4 * low), (-6.5 + 2.4 * low, MID + 9.4 * a, 152.0 - 5.0 * a * a), (-11.5 + 3.0 * low + j(1), MID + 10.2 * a + j(1), 136.0),
                (-15.5 + j(2.5), MID + 12.4 * a + j(2), 136 - 20.0 * s + j(2)), (-23.0 + j(4), MID + 16.0 * a + j(4), 136 - 38.0 * s + j(5))]
        c = F.curve(path, 26)
        line = []
        for i, p in enumerate(c):
            d = KB.unit(sub(c[min(len(c) - 1, i + 1)], c[max(0, i - 1)]))
            o = (-.8, .75 * a, .45)
            line.append((p, KB.unit(add(o, d, -KB.dot(o, d))), 1.0))
        w = rnd.uniform(2.6, 4.0)
        g = E.ribbon(E.thinned(line, .16, 3), shares, lambda x, w=w: w * min(1.0, .25 + x / .3) * max(0.0, min(1.0, (1 - x) / .55)) ** .75 + .1, lambda x, w=w: .22 * w * (1 - x), _col((0, 5, 1, 0, 2, 0, 5)[k % 7]), rnd.random(), 80.0, 4)
        hair.append(g)
        if k in (1, 3, 5):
            veil.append(E.ribbon(E.thinned([(add(p, n_, 1.6), n_, q) for p, n_, q in line], .16, 3), shares, lambda x: 11.0 * min(1.0, .3 + x / .3) * max(0.0, min(1.0, (1 - x) / .5)) ** .8 + .1, lambda x: .6, _col((6, 7)[k == 3], .01), rnd.random(), 90.0, 4))
    return KB.join(*hair), KB.join(*veil)


def _seg(a, b, p):
    d = sub(b, a)
    t = max(0.0, min(1.0, KB.dot(sub(p, a), d) / KB.dot(d, d)))
    return dist(p, add(a, d, t)), t


TEX = 'war3mapImported\\Highborne\\Construct%s.blp'


def sounds(b):
    """the sounds of a being of light: a surge of magic with each swing, a ringing burst when the spear lands (it had
    none), a dying hum and the burst when it falls. The giant's footfalls go; its voice is set in hb_data.py."""
    s = {n: int(a) for n, a, _ in b.m.seqs}
    one, two, end = s['Attack - 1'], s['Attack - 2'], s['Death']
    b.event('SNDxFDFR', 'SNDxMDLL', [one + 300, two + 430])     # DestroyerMissileLaunch
    b.event('SNDxFDFL', 'SNDxMSMH', [one + 500, two + 620])     # SorceressMissileHit; the game deals the damage at 500
    b.event('FPTbFCL3', 'SNDxDBSX', [end + 50])                 # ObsidianAvengerDeath; both were unused footprints
    b.event('FPTcFCR3', 'SNDxDWSP', [end + 1450])               # WispDeath: chimes, the burst comes 280 later


def make(data):
    """(Base with all parts, {picture name: (image, mask)}, density, {part: triangles})"""
    from PIL import Image
    import texatlas as TA
    b = KB.Base(data)
    follow = {}
    for s, arm in (('L', 'Bone_Arm1_R'), ('R', 'Bone_Arm1_L')):
        follow[s] = b.bone('Shoulder' + s, b.node('Object10'), b.m.byname[arm]['pivot'], KB.follow(b.m, b.node('Object10'), b.node(arm), .5))
    body = light(b)
    plates = {n: f(b) for n, f in (('chest', chest), ('gorget', gorget), ('helmet', helmet), ('haunches', haunches), ('skirts', skirts), ('bracers', bracers))}
    plates['shoulders'] = shoulders(b, follow)
    (blade, blade_im), fit, (end, _) = spear(b)
    star, (stone, stone_im) = heart(b)
    plates['fit'], plates['star'] = fit, star
    glow = {'blade': (blade, blade_im, .42), 'stone': (stone, stone_im, .36), 'end': (end, shards().picture, .5)}
    A = TA.Atlas(1024, 1024)
    for n, (g, im) in plates.items():
        A.add(g, im, {'fit': .9, 'helmet': 1.1, 'star': .8}.get(n, 1.0))
    for g, im, k in glow.values():
        A.add(g, im, k)
    im, mask = A.build()
    pics = {'': (TA.bleed(im, mask), mask), 'Flow': (E.flow_art(), None), 'Core': (E.core_art(low=.16, high=.50), None), 'Rim': (E.rim_art(start=.58, k=.75), None)}
    pics = {k: (i, m or Image.new('L', i.size, 255)) for k, (i, m) in pics.items()}
    ta, tf, tc, tr, team = b.texture(TEX % ''), b.texture(TEX % 'Flow', 0, 3), b.texture(TEX % 'Core', 0, 3), b.texture(TEX % 'Rim'), b.texture('', 1)
    b.add(body['core'], b.material((0, 0x1, tc, b.flow(0, -1, 6000)), (3, 0x3, tr)), 0)
    b.add(body['hands'], b.material((0, 0x1, tf, b.flow(0, -1, 2400)), (3, 0x3, tr)), 0)
    b.add(KB.join(*[q for q, _ in plates.values()]), b.material((0, 0x10, team), (2, 0x10, ta)), 0)
    b.add(KB.join(*[q for q, _, _ in glow.values()]), b.material((0, 0x11, ta), (3, 0x11, tc, b.flow(0, -1, 6000), .14)), 0)
    b.add(body['streams'], b.material((3, 0x1, tf, b.flow(0, -1, 2400))), 0)
    b.add(body['threads'], b.material((3, 0x11, tf, b.flow(0, -1, 1300))), 0)
    b.add(body['veils'], b.material((2, 0x11, tf, b.flow(0, -1, 1700))), 0)
    # the old smoke was there to hide a poor body: now half as dense
    p = bytearray(b.ch[b'PRE2'])
    for o in KB.M._node_offsets(b'PRE2', bytes(p)):
        q = o + struct.unpack_from('<I', p, o)[0]
        struct.pack_into('<f', p, q + 20, struct.unpack_from('<f', p, q + 20)[0] * .7)
        p[q + 92:q + 95] = bytes(int(c * .42) for c in p[q + 92:q + 95])
    b.ch[b'PRE2'] = bytes(p)
    sounds(b)
    return b, pics, A.density, {n: (len(v.T), len(v.P)) for n, v in list(body.items()) + [(k, q[0]) for k, q in list(plates.items()) + list(glow.items())]}


def construct(data):
    """(new Construct, {texture path: (image, mask)}, notes)"""
    b, pics, _, _ = make(data)
    info = []
    mdx = b.write(slots=6, info=info)
    return mdx, {TEX % k: v for k, v in pics.items()}, info
