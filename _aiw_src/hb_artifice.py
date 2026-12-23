"""The Sanctum of Artifice, the Highborne building with a model of its own: an open workshop of the arcane. On a round
dais four pylons bend together like the ribs of a dome that was never closed; between them an armillary sphere of three
rune rings turns around a crystal that hangs in a stream of light from the well below. In the arcades at the sides hang the
things that are made here: the armour of an Arcane Construct that takes shape in the light, the turret of a Crystal Bombard.

The skeleton (sequences, attachments, blast, sounds, camera) is that of the Hall of Champions; every part moves on new bones.
artifice(old hall, construct, bombard) -> (model, {texture path: (image, mask)}, notes)."""
import math

import forge as F
import hb_build as HB
import hb_walls as HW
import kitbash as KB
from hb_bombard import lathe, rune_art, wave
from hb_construct import GLYPHS, _out
from hb_warden import _scroll

TEX = 'war3mapImported\\Highborne\\Artifice.blp'
FLOW = 'war3mapImported\\Highborne\\ConstructFlow.blp'
RUNES = 'war3mapImported\\Highborne\\BombardRunes.blp'
add, sub, dist = HB.add, HB.sub, HB.dist

ROOM = 31.0                             # height of the floor
HEART = 172.0                           # middle of the sphere
PLACES = (53, 139, 221, 307)            # the ribs around the dais; the widest gap is in front
ARCHES = ((96, 86), (180, 82), (264, 86))      # the arcades: their middle, the angle between their ribs
PYLON = [(119, 24), (127, 54), (132, 90), (131, 126), (123, 162), (107, 196), (86, 226), (64, 252), (47, 276), (37, 302), (34, 330)]      # (radius, height)


def polar(r, deg, z):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a), z)


# --------------------------------------------------------------------------- drawing
def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


ENAMEL = [(0, (6, 5, 18)), (60, (22, 18, 52)), (110, (44, 38, 92)), (160, (76, 70, 142)), (210, (132, 126, 200)), (255, (222, 218, 252))]


def gold(sh, m, seed, depth=.35, level=156, shadow=True):
    if shadow:
        sh.shadow(m, depth * 3, .6)
    sh.metal(m, HW.GOLD, depth, 1.05, level, 11, shadow, seed)
    sh.sheen(m, 58, 1.8, .16, seed + 3)


def ivory(sh, m, seed, depth=.6, level=160):
    HW.solid(sh, m, HW.IVORY, level, depth, 1.0, .55, seed)


def rect(sh, x0, y0, x1, y1):
    return sh.mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def signs(sh, places, size, seed=0):
    """glowing signs of the old script: places [(x, y)]"""
    ImageFilter = _pil()[3]
    q, thin = [], []
    for k, (x, y) in enumerate(places):
        for l in GLYPHS[(k + seed) % len(GLYPHS)]:
            pts = [(x + a * size * .8, y + b * size) for a, b in l]
            q.append((pts, size * .28))
            thin.append((pts, size * .12))
    m = sh.strokes(q)
    sh.solid(m)
    sh.put(m.filter(ImageFilter.GaussianBlur(size * .55 * sh.dpu)).point([min(255, int(i * 1.6)) for i in range(256)]), (120, 40, 214))
    sh.put(m, (212, 150, 255))
    sh.put(sh.strokes(thin), (255, 240, 255))


def pylon_shape():
    """half of a pylon's profile (side, outward) as shares of its half width and half depth, from the spine outside to the
    middle of the inner side; and the way along it at the foot"""
    q = [(0, 1.0), (.16, .985), (.24, .90), (.30, .84), (.62, .70), (.88, .40), (.98, .14), (1.0, 0), (.98, -.14), (.90, -.40), (.70, -.66), (.52, -.76), (.44, -.70), (.20, -.74), (0, -.75)]
    v = [0.0]
    for a, b in zip(q, q[1:]):
        v.append(v[-1] + math.hypot((a[0] - b[0]) * 17.0, (a[1] - b[1]) * 15.0))
    return q, v


def pylon_art():
    """the pylon unrolled: x along it from the foot, y from the middle of its inner side (0) to the spine outside"""
    _, ImageChops, _, _ = _pil()
    q, v = pylon_shape()
    H, L = v[-1], 346.0
    sh = F.Sheet(0, 0, L, H, 4, (30, 22, 40))
    HW.solid(sh, rect(sh, -1, -1, L + 1, H + 1), HW.STONE, 60, .6, 0, .8, 1)
    y = lambda i: H - v[i]                                      # height of a corner of the profile
    side0, side1 = y(10), y(3)                                  # the broad side
    spine = rect(sh, -1, y(2) + .2, L + 1, H + 1)
    # broad side: ivory with panels in team colour
    ivory(sh, rect(sh, -1, side0, L + 1, side1), 2, .8, 150)
    mid, hi = (side0 + side1) / 2, (side1 - side0) / 2
    cells = [(22 + 40.0 * k, 17.0 - 1.0 * k) for k in range(8)]
    panes = []
    for k, (x, r) in enumerate(cells):                          # pointed ovals, smaller towards the tip
        h = hi * (.74 - .035 * k)
        up = F.curve([(x - r, mid), (x - r * .45, mid + h * .82), (x + r * .25, mid + h * .92), (x + r * 1.05, mid)], 18)
        panes.append(up + [(a, 2 * mid - b) for a, b in up[::-1]])
    m = sh.mask(*panes)
    sh.put(m, F.relief(m, 3, [(0, (0, 0, 0)), (110, (70, 70, 78)), (190, (150, 150, 160)), (255, (250, 250, 255))], .7, 118, 22, 3))
    lines = []
    for k, (x, r) in enumerate(cells):
        h = hi * .34
        for s in (1, -1):
            lines += _scroll([(x - r * .55, mid + .15 * s), (x - r * .1, mid + h * .55 * s), (x + r * .28, mid + h * .75 * s)], h * .42, 1.4, .62, -s)
        lines.append(([(x - r * .82, mid), (x + r * .85, mid)], F.taper(.55, .1, .1)))
    s = sh.strokes(lines)
    sh.put(ImageChops.multiply(m, s), (248, 226, 178))
    sh.clear(m, .20)
    sh.solid(ImageChops.multiply(m, s).point([int(i * .8) for i in range(256)]))
    rims = sh.strokes([(p + p[:2], 1.5) for p in panes])
    gold(sh, rims, 4, .35, 160)
    lines = []
    for (x0, r0), (x1, r1) in zip(cells, cells[1:]):            # crossing straps and stones between the panels
        x = (x0 + r0 * 1.05 + x1 - r1) / 2
        w = x1 - r1 - x0 - r0 * 1.05
        for s in (1, -1):
            lines.append((F.curve([(x - 6.5 - w, mid + hi * 1.05 * s), (x - 1.8, mid + hi * .45 * s), (x + 1.8, mid - hi * .45 * s), (x + 6.5 + w, mid - hi * 1.05 * s)], 20), 1.7))
    a = sh.strokes(lines)
    sh.shadow(a, 1.0, .7)
    ivory(sh, a, 5, .5, 186)
    gems = []
    for (x0, r0), (x1, r1) in zip(cells, cells[1:]):
        x = (x0 + r0 * 1.05 + x1 - r1) / 2
        gems.append([(x - 3.0, mid), (x, mid + 4.2), (x + 3.0, mid), (x, mid - 4.2)])
    gold(sh, sh.mask(*[[(sum(p[0] for p in g) / 4 + (px - sum(p[0] for p in g) / 4) * 1.4, mid + (py - mid) * 1.35) for px, py in g] for g in gems]), 6, .3, 160)
    for g in gems:
        c = sum(p[0] for p in g) / 4
        for i, col in enumerate(((196, 120, 250), (118, 38, 196), (150, 66, 226), (236, 200, 255))):
            sh.put(sh.mask([(c, mid), g[i], g[(i + 1) % 4]]), col)
    # the inner side: dark enamel with burning signs, a gold border
    inner = rect(sh, -1, -1, L + 1, y(11))
    HW.solid(sh, inner, ENAMEL, 92, .5, 0, .8, 7)
    signs(sh, [(12 + 15.5 * k, y(12) * .42) for k in range(21)], 3.0)
    gold(sh, rect(sh, -1, y(12), L + 1, side0 + .4), 8, .5, 150)
    # the spine: gold with scales
    gold(sh, spine, 9, .6, 160)
    q = []
    for k in range(58):
        x = 3 + 6.0 * k
        q.append((F.curve([(x, H + .2), (x + 2.6, H - 1.6), (x + 1.0, y(2) + .6)], 8), .34))
    sh.etch(sh.strokes(q), .75)
    sh.etch(sh.strokes([([(-1, y(2) + .1), (L + 1, y(2) + .1)], .5), ([(-1, side1 - .2), (L + 1, side1 - .2)], .4)]), .7)
    gold(sh, rect(sh, -1, side0 - .1, L + 1, side0 + 1.1), 10, .3, 164)
    # feet: a broad band
    gold(sh, rect(sh, -1, -1, 3.4, H + 1), 11, .6, 150)
    return sh


W0 = 64.0                               # length of the trim's pattern
RISER, NOSE, TREAD, LOTUS, FLUTE, BAND = (0, 9), (9, 12), (12, 25), (25, 39), (39, 45), (45, 53)


def trim_art():
    """strips for everything that is turned: x around it (there and back), y: riser, nosing, tread, petals, gold, signs"""
    _, ImageChops, _, _ = _pil()
    sh = F.Sheet(0, 0, W0, 53, 9, (30, 22, 40))
    # riser: pale stone with tendrils and moons
    m = rect(sh, -1, *(RISER[0] - 1, W0 + 1, RISER[1]))
    HW.solid(sh, m, HW.STONE, 88, .5, 0, .8, 21)
    lines = []
    for k in range(5):
        x = 16.0 * k
        for s in (1, -1):
            lines += _scroll([(x, 1.6), (x + 2.6 * s, 2.2), (x + 4.7 * s, 4.4)], 1.9, 1.5, .78, s)
            lines += _scroll([(x + 1.2 * s, 5.4), (x + 2.6 * s, 6.9), (x + 4.2 * s, 7.3)], .9, 1.2, .5, -s)
    a = sh.strokes(lines)
    sh.shadow(a, .7, .7)
    ivory(sh, a, 22, .4, 180)
    gold(sh, sh.mask(*[F.moon(8 + 16.0 * k, 4.6, 2.1, 110, 1.0, 90, 30) for k in range(4)] + [[(16.0 * k - 1.5, 4.2), (16.0 * k, 7.6), (16.0 * k + 1.5, 4.2), (16.0 * k, 1.4)] for k in range(5)]), 23, .3, 166)
    gold(sh, rect(sh, -1, 0, W0 + 1, .7), 24, .2, 140)
    # nosing
    gold(sh, rect(sh, -1, NOSE[0], W0 + 1, NOSE[1]), 25, .8, 160)
    gold(sh, sh.mask(*[[(2 + 4.0 * k + .95 * math.cos(math.radians(30 * i)), 10.5 + .95 * math.sin(math.radians(30 * i))) for i in range(12)] for k in range(16)]), 26, .3, 186)
    # tread: slabs with worn edges
    HW.solid(sh, rect(sh, -1, TREAD[0], W0 + 1, TREAD[1]), HW.STONE, 52, .5, 0, .8, 27)
    for k in range(4):
        HW.solid(sh, rect(sh, 16.0 * k + .3, TREAD[0] + .3, 16.0 * k + 15.7, TREAD[1] - 1.9), HW.LIGHT, 142 + (k * 37 % 5 - 2) * 5, .5, .8, .9, 28 + k)
    gold(sh, rect(sh, -1, TREAD[1] - 1.6, W0 + 1, TREAD[1] - .5), 32, .25, 140)
    # petals that stand upwards
    y0, y1 = LOTUS
    HW.solid(sh, rect(sh, -1, y0, W0 + 1, y1), HW.STONE, 50, .5, 0, .8, 33)
    for back in (1, 0):
        q = []
        for k in range(-1, 9):
            x = 8.0 * k + (4.0 if back else 0)
            t = y1 - (1.0 if back else 2.2)
            l = F.curve([(x - 3.0, y0 - .5), (x - 4.1, y0 + 5.0), (x - 2.9, t - 3.6), (x, t)], 14)
            q.append(l + [(2 * x - a_, b_) for a_, b_ in l[::-1]])
        m = sh.mask(*q)
        sh.shadow(m, .8, .8)
        ivory(sh, m, 34 + back, .8, 132 if back else 168)
        sh.etch(sh.strokes([(F.curve([((8.0 * k + (4.0 if back else 0)) + o * .9, y0 + 1), ((8.0 * k + (4.0 if back else 0)) + o, y0 + 6.4), ((8.0 * k + (4.0 if back else 0)) + o * .35, y1 - 4.2)], 8), .16) for k in range(-1, 9) for o in (-1.7, 0, 1.7)]), .5)
        gold(sh, sh.strokes([(p, .42) for p in q]), 36 + back, .16, 160, False)
    # gold with an engraved wave
    y0, y1 = FLUTE
    m = rect(sh, -1, y0, W0 + 1, y1)
    gold(sh, m, 38, .9, 152)
    w = lambda p: [(x, (y0 + y1) / 2 + 1.25 * math.sin(2 * math.pi * x / 8 + p)) for x in [-1 + .25 * i for i in range(265)]]
    sh.etch(sh.strokes([(w(0), .34), (w(math.pi), .34)]), .8)
    # signs in enamel between gold lines
    y0, y1 = BAND
    HW.solid(sh, rect(sh, -1, y0, W0 + 1, y1 + 1), ENAMEL, 88, .5, 0, .8, 39)
    gold(sh, sh.mask([(-1, y0), (65, y0), (65, y0 + 1), (-1, y0 + 1)], [(-1, y1 - 1), (65, y1 - 1), (65, y1 + 1), (-1, y1 + 1)]), 40, .25, 160)
    signs(sh, [(4 + 8.0 * k, (y0 + y1) / 2) for k in range(8)], 2.5, 2)
    return sh


RING = (0, 8, 10.5, 18.5, 21)           # places in the rings' picture: face, edge, face, edge


def ring_art():
    """a flat ring's strip, 48 long: two faces with burning signs in enamel, two gold edges"""
    sh = F.Sheet(0, 0, 48, 21, 10, (60, 40, 20))
    gold(sh, rect(sh, -1, -1, 49, 22), 51, .5, 150, False)
    for y0 in (RING[0], RING[2]):
        HW.solid(sh, rect(sh, -1, y0 + 1.3, 49, y0 + 6.7), ENAMEL, 80, .5, .6, .7, 52)
        gold(sh, sh.mask(*[[(12.0 * k - 1.7, y0 + 4), (12.0 * k, y0 + 7.4), (12.0 * k + 1.7, y0 + 4), (12.0 * k, y0 + .6)] for k in range(5)]), 53, .3, 170)
        signs(sh, [(12.0 * k + 6 + o, y0 + 4) for k in range(4) for o in (-2.2, 2.2)], 1.9, 1 if y0 else 4)
        sh.etch(sh.strokes([([(-1, y0 + 1.1), (49, y0 + 1.1)], .22), ([(-1, y0 + 6.9), (49, y0 + 6.9)], .22)]), .7)
    sh.etch(sh.strokes([([(2.0 * k, y0 + .4), (2.0 * k, y0 + 2.1)], .22) for k in range(25) for y0 in (RING[1], RING[3])]), .6)
    return sh


BW, BH = 38.0, 74.0


def banner_art():
    """a banner in team colour: gold hem, the crescent over a crystal"""
    _, ImageChops, _, _ = _pil()
    sh = F.Sheet(0, 0, BW, BH, 7, (20, 16, 24))
    c = BW / 2
    cloth = rect(sh, -1, -1, BW + 1, BH + 1)
    sh.put(cloth, F.relief(cloth, 3, [(0, (0, 0, 0)), (128, (84, 84, 92)), (255, (240, 240, 250))], 0, 118, 26, 61))
    folds = sh.strokes([(F.curve([(x, -1), (x + 1.0, BH * .5), (x * .96 + .6, BH + 1)], 12), 2.6) for x in (6, 14, 23, 31)])
    sh.put(folds.filter(_pil()[3].GaussianBlur(7)).point([int(i * .34) for i in range(256)]), (10, 8, 16))
    sh.clear(cloth, .14)
    q = []
    for k in range(5):                                          # a woven pattern of tendrils
        y = 9 + 15.0 * k
        for s in (1, -1):
            q += _scroll([(c + 5.0 * s, y), (c + 8.6 * s, y + 1.6), (c + 11.4 * s, y + 4.6)], 1.9, 1.35, .42, s)
    m = sh.strokes(q).point([int(i * .62) for i in range(256)])
    sh.put(m, (214, 196, 158))
    sh.solid(m)
    y = 44.0
    emblem = sh.mask(F.moon(c, y, 11.2, 96, 3.4, 90, 60))
    stars = [[(c + r * math.cos(math.radians(a0 + 45 * i)), y + 1.5 + r * 1.25 * math.sin(math.radians(a0 + 45 * i))) for i, r in ((j, 5.6 if j % 2 == 0 else 1.7) for j in range(8))] for a0 in (90,)]
    e = ImageChops.lighter(emblem, sh.mask(*stars))
    e = ImageChops.lighter(e, sh.strokes([([(c, y - 15), (c, y - 26)], F.taper(1.6, .3, .1)), ([(c - 4.6, y - 17), (c, y - 21), (c + 4.6, y - 17)], F.taper(1.3, .1, .1))]))
    sh.shadow(e, .7, .7)
    gold(sh, e, 62, .4, 172)
    hem = sh.mask([(-1, -1), (BW + 1, -1), (BW + 1, BH + 1), (-1, BH + 1)], hole=[[(2.3, 2.6), (BW - 2.3, 2.6), (BW - 2.3, BH - 3.4), (2.3, BH - 3.4)]])
    gold(sh, hem, 63, .5, 150)
    sh.etch(sh.strokes([([(1.25 + (.55 if k % 2 else -.55), y_) for k, y_ in enumerate([2.0 * i for i in range(39)])], .3), ([(BW - 1.25 + (.55 if k % 2 else -.55), y_) for k, y_ in enumerate([2.0 * i for i in range(39)])], .3)]), .7)
    return sh


_sheets = {}


def sheet(name):
    if name not in _sheets:
        _sheets[name] = {'pylon': pylon_art, 'trim': trim_art, 'ring': ring_art, 'banner': banner_art}[name]()
    return _sheets[name]


# --------------------------------------------------------------------------- shapes
def turned(c, rows, n, W, times, squash=None, axis=(0, 0, 1), ref=(1, 0, 0), crease=34):
    """a turned piece in the trim's picture: rows (height, radius, place in the picture); times: how often its pattern goes
    around it (even)"""
    sh = sheet('trim')
    return lathe(c, axis, ref, [r[:2] for r in rows], n, lambda i, f: sh.uv(.1 + (W0 - .2) * wave(f, times / 2.0), rows[i][2]), W, crease, squash=squash)


def rod(path, ring, y0, y1, W, up=(0, 0, 1), closed=False, crease=50):
    """a bar along a path in the strip y0..y1 of the trim"""
    sh = sheet('trim')
    L = [0.0]
    for p, q in zip(path, path[1:]):
        L.append(L[-1] + dist(p, q))
    uv = lambda f, g: sh.uv(.1 + (W0 - .2) * wave(L[-1] * f / (2 * W0), 1), y0 + (y1 - y0) * (.03 + .94 * wave(g, 1)))
    return _out(F.sweep(path, ring, uv, W, up=up, closed=closed, crease=crease))


def pylon(deg, W):
    """a rib of the dome, its gold blade outside, its foot"""
    prof, v = pylon_shape()
    H = v[-1]
    sh = sheet('pylon')
    loop = [(s, o, H - y) for (s, o), y in zip(prof, v)]
    loop = loop + [(-s, o, y) for s, o, y in loop[-2::-1]]
    line = F.curve(PYLON, 32)
    L = [0.0]
    for p, q in zip(line, line[1:]):
        L.append(L[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    a = math.radians(deg)
    out_, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    rows, uvs = [], []
    for i, (r, z) in enumerate(line):
        f = L[i] / L[-1]
        p, q = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        n = math.hypot(q[0] - p[0], q[1] - p[1])
        tr, tz = (q[0] - p[0]) / n, (q[1] - p[1]) / n           # along it; outward: (tz, -tr)
        k = (1 - .30 * F.step(0, .10, f)) * (1 - .22 * F.step(.35, .75, f)) * (1 - F.step(.60, 1.04, f) ** 1.25)
        w, d = 17.5 * k + .5, 15.5 * k + .5
        rows.append([(out_[0] * (r + tz * o * d) + side[0] * s * w, out_[1] * (r + tz * o * d) + side[1] * s * w, z - tr * o * d) for s, o, _ in loop])
        uvs.append([sh.uv(min(345.5, .5 + L[i]), min(H - .1, max(.1, y))) for _, _, y in loop])
    body = _out(F.loft(rows, uvs, W, crease=36))
    parts = []
    # the foot
    c = polar(119, deg, ROOM)
    ref = (out_[0], out_[1], 0)
    rows = [(-1, 23.5, 1), (4.5, 23.5, 8.6), (5.2, 24.6, 9.4), (6.6, 24.6, 11.6), (7.2, 23.4, 12.4), (7.4, 21.0, 14.5), (8.2, 20.6, 39.4), (10.6, 21.4, 42), (12.6, 19.4, 44.8), (13.0, 12, 45.4)]
    parts.append(turned(c, rows, 28, W, 2, ref=ref))
    # the blade outside: a crescent that swings away from the rib
    blade = F.curve([(131, 64), (146, 84), (155, 112), (156, 142), (148, 172), (136, 194)], 16)
    P = [(out_[0] * r, out_[1] * r, z) for r, z in blade]
    wide = lambda f: .5 + 7.4 * math.sin(math.pi * min(1.0, f * 1.04)) ** .8
    ring = lambda f: [(0, wide(f)), (1.5, wide(f) * .30), (1.9, 0), (1.5, -wide(f) * .30), (0, -wide(f) * .72), (-1.5, -wide(f) * .30), (-1.9, 0), (-1.5, wide(f) * .30), (0, wide(f))]
    parts.append(rod(P, ring, FLUTE[0], FLUTE[1], W, up=lambda f: (out_[0], out_[1], .05)))
    for z, r in ((86, 139), (128, 142)):                        # what holds it
        p, q = polar(r - 9, deg, z), polar(r + 12, deg, z + 3)
        parts.append(rod([p, tuple((x + y) / 2 for x, y in zip(p, q)), q], lambda f: [(2.0 * x, 2.0 * y) for x, y in F.circle(6)], FLUTE[0], FLUTE[1], W))
    # rings of gold around the rib
    for i in (7, 17, 24):
        r, z = line[i]
        p, q = line[i - 1], line[i + 1]
        n = math.hypot(q[0] - p[0], q[1] - p[1])
        ax = (out_[0] * (q[0] - p[0]) / n, out_[1] * (q[0] - p[0]) / n, (q[1] - p[1]) / n)
        f = L[i] / L[-1]
        k = (1 - .30 * F.step(0, .10, f)) * (1 - .22 * F.step(.35, .75, f)) * (1 - F.step(.60, 1.04, f) ** 1.25)
        w, d = 17.5 * k + 1.6, 15.5 * k + 1.6
        A, R_, Q_ = ax, KB.unit(sub((out_[0], out_[1], 0), tuple(c * KB.dot((out_[0], out_[1], 0), ax) for c in ax))), None
        Q_ = KB.cross(A, R_)
        c = (out_[0] * r, out_[1] * r, z)
        pts = [add(add(c, R_, d * (math.cos(t) if math.cos(t) > 0 else .78 * math.cos(t))), Q_, w * math.sin(t)) for t in [2 * math.pi * j / 16 for j in range(16)]]
        parts.append(rod(pts, lambda f: [(1.0 * x, 1.9 * y) for x, y in F.circle(5)], NOSE[0], NOSE[1], W, up=ax, closed=True))
    return body, KB.join(*parts)


def crescent(c, side, up, r, W, open_=100, thick=5.0, flat=1.6, n=26):
    """a gold moon that stands on c's level, its horns up"""
    a0, a1 = 90 + open_ / 2.0, 450 - open_ / 2.0
    path = [add(add(c, side, r * math.cos(math.radians(a0 + (a1 - a0) * i / n))), up, r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    nrm = KB.cross(side, up)
    t = lambda f: thick * math.sin(math.pi * min(1, max(0, f))) ** .75 + .25
    ring = lambda f: [(t(f) * .5, 0), (t(f) * .1, flat * min(1, t(f) / 3)), (-t(f) * .5, 0), (t(f) * .1, -flat * min(1, t(f) / 3)), (t(f) * .5, 0)]
    return rod(path, ring, FLUTE[0], FLUTE[1], W, up=nrm, crease=30)


def arcade(deg, wide, W):
    """an arch between two pylons with a moon on it"""
    pts = []
    for i in range(17):
        f = i / 16.0
        pts.append(polar(128 - 5 * math.sin(math.pi * f), deg - wide / 2.0 + 5.5 + (wide - 11) * f, 96 + 40 * math.sin(math.pi * f) ** .8))
    bar = lambda f: [(2.5 * x, 3.4 * y) for x, y in F.circle(6)]
    out = [rod(pts, bar, FLUTE[0], FLUTE[1], W)]
    top = polar(123, deg, 139)
    a = math.radians(deg)
    side = (-math.sin(a), math.cos(a), 0.0)
    out.append(turned(add(top, (0, 0, 1), 0), [(-1, 3.4, 40), (1.6, 4.2, 42), (3.4, 2.6, 44), (5.6, 1.4, 45)], 10, W, 2))
    out.append(crescent(add(top, (0, 0, 1), 17), side, (0, 0, 1), 12.5, W))
    low = []
    for i in range(11):                                         # a thinner bow under it that carries the cloth
        f = i / 10.0
        low.append(polar(126 - 3 * math.sin(math.pi * f), deg - 24 + 48 * f, 119 + 3.5 * math.sin(math.pi * f)))
    out.append(rod(low, lambda f: [(1.3 * x, 1.6 * y) for x, y in F.circle(5)], NOSE[0], NOSE[1], W))
    return KB.join(*out)


def banner(deg, W):
    """the cloth under an arch, bent with it"""
    sh = sheet('banner')
    nu, nv = 8, 9
    rows, uvs = [], []
    for j in range(nv + 1):
        v = j / float(nv)
        row, ur = [], []
        for i in range(nu + 1):
            u = i / float(nu)
            w = (u - .5) * 40
            z = 121 - 74 * v - (6.5 * (1 - abs(2 * u - 1)) if j == nv else 6.5 * (1 - abs(2 * u - 1)) * v)
            r = 124 + 2.2 * math.sin(u * 9.4 + 1.1 * v) * v + 3.0 * v
            row.append(polar(r, deg + math.degrees(w / 124.0), z))
            ur.append(sh.uv(BW * u, BH * (1 - v)))
        rows.append(row)
        uvs.append(ur)
    return F.loft(rows, uvs, W, crease=80)


def sphere_ring(R, axis, W, wide=7.0, thick=2.6, n=48):
    """a flat ring that holds the axis in its plane, with knobs where it hangs"""
    sh = sheet('ring')
    a = KB.unit(axis)
    q = KB.unit(KB.cross(a, (0, 1, 0) if abs(a[1]) < .8 else (1, 0, 0)))
    nrm = KB.cross(a, q)
    c = (0, 0, HEART)
    path = [add(add(c, a, R * math.cos(2 * math.pi * i / n)), q, R * math.sin(2 * math.pi * i / n)) for i in range(n)]
    h, w = thick / 2, wide / 2
    prof = [(h, -w), (h, w), (h * .4, w + .7), (-h * .4, w + .7), (-h, w), (-h, -w), (-h * .4, -w - .7), (h * .4, -w - .7), (h, -w)]
    place = [RING[0] + .1, RING[1] - .1, RING[1] + .8, RING[1] + 1.8, RING[2] + .1, RING[3] - .1, RING[3] + .8, RING[3] + 1.8, RING[4]]
    k = 2 * max(1, int(round(2 * math.pi * R / 96.0)))
    out = [_out(F.sweep(path, lambda f: prof, lambda f, g: sh.uv(.1 + 47.8 * wave(f, k / 1.0), place[int(round(g * 8))]), W, up=nrm, closed=True, crease=30))]
    for s in (1, -1):
        p = add(c, a, s * (R + 1.0))
        out.append(turned(p, [(-3.6, 0, 40), (-3.2, 2.2, 41), (-1.6, 3.9, 42), (1.6, 3.9, 43), (3.2, 2.2, 44), (5.2, 1.0, 44.5), (7.6, 0, 45)], 10, W, 2, axis=tuple(x * s for x in a), ref=q))
    return out


def dais(W):
    """three round steps, the gold ring around the inlay"""
    rows = [(-7, 157, 1)]
    for k, r in enumerate((157, 146, 135)):
        z = 10.0 * k
        rows += [(z + (0 if k == 0 else .6), r, .4), (z + 8.0, r, 8.8), (z + 8.5, r + 1.3, 9.6), (z + 9.9, r + 1.3, 11.6), (z + 10.4, r + .2, 12.4), (z + 10.4, r - 11, 24.6)]
    rows[-1] = (30.4, 121, 24.6)
    lobes = lambda f: 1 + .012 * math.cos(2 * math.pi * 8 * f)
    out = [turned((0, 0, 0), rows, 56, W, 14, lobes, crease=40)]
    out.append(turned((0, 0, 30.4), [(0, 65.5, 39.4), (1.0, 64.6, 41), (1.2, 61.6, 43), (.5, 60.6, 44.8)], 48, W, 6))
    return KB.join(*out)


def floor(W):
    """dressed stone around the inlay; the inlay itself (Fittings)"""
    n = 56
    lobes = [1 + .012 * math.cos(2 * math.pi * 8 * i / float(n)) for i in range(n + 1)]
    g = KB.Geo()
    P, UV, T = [], [], []
    for r in (121.4, 64):
        for i in range(n + 1):
            k = lobes[i] if r > 100 else 1
            p = (r * k * math.cos(2 * math.pi * i / n), r * k * math.sin(2 * math.pi * i / n), 30.5)
            P.append(p)
            UV.append((p[0] / 128.0, -p[1] / 128.0))
    for i in range(n):
        a, b, c, d = i, i + 1, i + n + 1, i + n + 2
        T += [(a, b, d), (a, d, c)]
    g.P, g.UV, g.T, g.N, g.W, g.mat, g.lod = P, UV, T, [(0, 0, 1)] * len(P), [W] * len(P), 0, 0
    q = KB.cross(sub(P[T[0][1]], P[T[0][0]]), sub(P[T[0][2]], P[T[0][0]]))
    if q[2] < 0:
        g.T = [t[::-1] for t in g.T]
    inlay = HB.disc((0, 0, 30.9), 61.5, W, lambda x, y: HB.place('medal', .5 - y / 130.0, .5 - x / 130.0), 40)
    return g, inlay


def carpet(W):
    """the runner from the front over the steps to the inlay"""
    prof = [(166, 1.0)]
    for k, r in enumerate((157, 146, 135)):
        z = 10.0 * k
        prof += [(r + 2.6, z + (1.0 if k == 0 else .9)), (r + 2.6, z + 11.3)]
    prof += [(63.5, 31.6)]
    prof = prof[1:]
    half = 21.0
    P, N, UV, T = [], [], [], []
    v = 0.0
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        L = math.hypot(r1 - r0, z1 - z0)
        up = abs(z1 - z0) > abs(r1 - r0)
        parts = max(1, int(math.ceil((L / 84.0) / .5)))
        for j in range(parts):
            f0, f1 = j / float(parts), (j + 1) / float(parts)
            w = L / parts / 84.0
            if v + w > 1:
                v = 0.0
            m = len(P)
            for f, vv in ((f0, v), (f1, v + w)):
                r, z = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f
                for s, u in ((-1, 0), (0, .5), (1, 1)):
                    P.append((r - (.9 if s else 0), s * half, z))
                    N.append((1.0, 0, .1) if up else (0, 0, 1.0))
                    UV.append(HB.place('carpet', u, 1 - vv))
            v += w
            T += [(m, m + 1, m + 4), (m, m + 4, m + 3), (m + 1, m + 2, m + 5), (m + 1, m + 5, m + 4)]
    g = KB.Geo()
    g.P, g.N, g.UV, g.T, g.W, g.mat, g.lod = P, [KB.unit(n) for n in N], UV, [], [W] * len(P), 0, 0
    for t in T:
        n = KB.cross(sub(P[t[1]], P[t[0]]), sub(P[t[2]], P[t[0]]))
        g.T.append(t if KB.dot(n, N[t[0]]) > 0 else t[::-1])
    return g


def well(W):
    """the bowl in the middle; (body, water)"""
    rows = [(-.5, 31, 39.4), (2.4, 31.6, 41), (4.6, 29.6, 44.6), (5.0, 26.0, 25.6), (9.5, 27.4, 30.5), (15.4, 33.0, 38.4), (16.2, 34.4, 9.4), (18.2, 34.6, 11.4), (18.8, 33.2, 45.6), (18.8, 27.8, 52.4), (16.6, 26.4, 40), (13.0, 25.2, 44)]
    body = turned((0, 0, ROOM), rows, 32, W, 4, crease=40)
    return body, HB.disc((0, 0, ROOM + 14.6), 26.2, W, lambda x, y: (x / 74.0, y / 74.0), 28)


def plinth(c, W, k=1.0):
    rows = [(-.5, 19, .6), (4.2, 19, 8.6), (4.8, 20.2, 9.4), (6.2, 20.2, 11.6), (6.8, 18.6, 12.4), (7.0, 15.0, 16), (8.4, 13.0, 25.6), (13.6, 14.4, 32), (19.0, 18.4, 38.6), (19.8, 19.4, 45.4), (22.6, 19.0, 52.6), (23.0, 15.0, 41), (21.8, 14.0, 44)]
    body = turned(c, [(z * k, r * k, y) for z, r, y in rows], 20, W, 2, crease=40)
    return body, HB.disc(add(c, (0, 0, 1), 21.9 * k), 14.2 * k, W, lambda x, y: (x / 50.0, y / 50.0), 18)


def beam(z0, z1, r0, r1, col, W, tile=70.0, n=12, turns=2, bulge=0.0):
    """an upright stream in the column `col` of the flow picture"""
    rows = max(2, int((z1 - z0) / 16))
    u0, u1 = (col + .06) / 8.0, (col + .94) / 8.0
    P = []
    uvs = []
    for i in range(rows + 1):
        f = i / float(rows)
        r = r0 + (r1 - r0) * f + bulge * math.sin(math.pi * f)
        P.append([(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z0 + (z1 - z0) * f) for j in range(n + 1)])
        uvs.append([(u0 + (u1 - u0) * wave(j / float(n), turns), (z0 + (z1 - z0) * f) / tile) for j in range(n + 1)])
    return _out(F.loft(P, uvs, W, crease=80))


def glory(z, r, W, twist=0.0):
    """a round picture that lies flat (the rune disc)"""
    g = KB.Geo()
    q = [(r * math.cos(math.radians(45 + 90 * i + twist)) * math.sqrt(2), r * math.sin(math.radians(45 + 90 * i + twist)) * math.sqrt(2), z) for i in range(4)]
    g.P, g.N, g.UV, g.W, g.T, g.mat, g.lod = q, [(0, 0, 1.0)] * 4, [(1, 0), (0, 0), (0, 1), (1, 1)], [W] * 4, [(0, 1, 2), (0, 2, 3)], 0, 0
    return g


# --------------------------------------------------------------------------- the pieces on show
def taken(data, keep, scale, centre, to, W, turn=0.0):
    """parts of a finished model: [(Geo, material of that model)] with triangles whose middle passes keep, moved so that
    `centre` lies at `to`"""
    m = KB.load(data)
    ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    rot = lambda p: (ca * p[0] - sa * p[1], sa * p[0] + ca * p[1], p[2])
    out = []
    for g in m.geos:
        ts = [t for t in g.T if keep(tuple(sum(g.P[i][k] for i in t) / 3 for k in range(3)), g)]
        if len(ts) < 12:                                        # nothing there, or one of the lights that face the eye
            continue
        q = g.copy()
        q.T = ts
        q = KB.tidy(q)
        q.P = [add(to, rot(sub(p, centre)), scale) for p in q.P]
        q.N = [rot(n) for n in q.N]
        q.W = [W] * len(q.P)
        out.append((q, g.mat))
    return m, out


# --------------------------------------------------------------------------- movement
SEQS = ('Birth', 'Stand', 'Stand 2', 'Stand Work', 'Death', 'Decay')


class Life(object):
    """key frames over all sequences: birth and death as [(share of the sequence, value)], in between the rest value"""

    def __init__(self, b):
        self.at = {n: (s, e) for n, s, e in b.m.seqs}
        assert set(SEQS) <= set(self.at), sorted(self.at)

    def keys(self, rest, birth, death, stands=None):
        out = []
        for n in sorted(self.at, key=lambda n: self.at[n][0]):
            s, e = self.at[n]
            if n == 'Birth':
                q = birth
            elif n == 'Death':
                q = death
            elif n == 'Decay':
                q = [(0, death[-1][1]), (1, death[-1][1])]
            elif stands and n in stands:
                q = stands[n]
            else:
                q = [(0, rest), (1, rest)]
            if q[0][0] > 0:
                q = [(0, q[0][1])] + list(q)
            if q[-1][0] < 1:
                q = list(q) + [(1, q[-1][1])]
            last = None
            for f, v in q:
                t = int(round(s + (e - s) * f))
                if last is None or t > last:
                    out.append((t, tuple(float(c) for c in v)))
                    last = t
        return out

    def move(self, birth, death, rest=(0, 0, 0)):
        return KB.track(b'KGTR', self.keys(rest, birth, death))

    def size(self, birth, death, rest=(1, 1, 1)):
        three = lambda q: [(f, v if isinstance(v, tuple) else (v, v, v)) for f, v in q]
        return KB.track(b'KGSC', self.keys(rest, three(birth), three(death)))

    def spin(self, axis, turns, birth=(.0, 3), death=1, lead=None):
        """turns: whole turns around the axis in every standing sequence; birth: (from, turns)"""
        def run(f0, f1, n):
            k = max(1, int(abs(n) * 4))
            return [(f0 + (f1 - f0) * i / k, KB.turned(axis, 360.0 * n * i / k)) for i in range(k + 1)]
        rest = KB.turned(axis, 0)
        q = run(birth[0], 1, birth[1])
        return KB.track(b'KGRT', self.keys(rest, q, run(0, 1, death), {n: run(0, 1, t) for n, t in turns.items()}))


def hover(b, size, ms, phase=0.0):
    """floating up and down for ever: a track on a global sequence"""
    if ms not in b.loops:
        b.loops.append(ms)
    keys = [(int(ms * i / 8.0), (0.0, 0.0, size * math.sin(2 * math.pi * i / 8.0 + phase))) for i in range(9)]
    return KB.track(b'KGTR', keys, 1, b.loops.index(ms))


def turning(b, ms, way=1, axis=(0, 0, 1)):
    if ms not in b.loops:
        b.loops.append(ms)
    return KB.track(b'KGRT', [(int(ms * i / 4.0), KB.turned(axis, 90.0 * i * way)) for i in range(5)], 1, b.loops.index(ms))


# --------------------------------------------------------------------------- all of it
def make(hall, construct, bombard):
    from PIL import Image
    import texatlas as TA
    b = KB.Base(hall)
    old = HB.layers(b)
    life = Life(b)
    one = lambda i: {i: 1.0}
    # ---- bones
    gone = [(0, 0, -900)]
    down = lambda z, t0, t1, late=.62: life.move([(t0, (0, 0, z)), (t0 + (t1 - t0) * .8, (0, 0, 1.2)), (t1, (0, 0, 0))], [(late, (0, 0, 0)), (.985, (0, 0, -60)), (1, gone[0])])
    ground = b.bone('Artifice_Dais', -1, (0, 0, 0), down(-40, .02, .16, .55))
    ribs = []
    for k, deg in enumerate(PLACES):
        a = math.radians(deg)
        ax = (-math.sin(a), math.cos(a), 0.0)                   # turning around it leans the rib outward
        q = lambda d: KB.turned(ax, d)
        t = .16 + .035 * k
        ribs.append(b.bone('Artifice_Pylon%d' % (k + 1), -1, polar(119, deg, ROOM),
                           life.move([(t, (0, 0, -345)), (t + .24, (0, 0, 0))], [(0, (0, 0, 0)), (.55, (0, 0, -4)), (.985, (0, 0, -90)), (1, gone[0])]),
                           KB.track(b'KGRT', life.keys(q(0), [(t, q(16)), (t + .24, q(13)), (.52, q(-1.5)), (.55, q(0))], [(.06 + .02 * k, q(0)), (.30, q(16)), (.52 + .03 * k, q(74)), (1, q(82))]))))
    gild = b.bone('Artifice_Arches', -1, (0, 0, 110), life.size([(.50, 0), (.60, 1.04), (.63, 1)], [(.10, 1), (.34, (1.25, 1.25, .5)), (.40, 0)]))
    cloths = []
    for k, (deg, _) in enumerate(ARCHES):
        a = math.radians(deg)
        ax = (-math.sin(a), math.cos(a), 0.0)
        ms = 3700 + 410 * k
        if ms not in b.loops:
            b.loops.append(ms)
        sway = KB.track(b'KGRT', [(int(ms * i / 6.0), KB.turned(ax, 3.2 * math.sin(2 * math.pi * i / 6.0 + k))) for i in range(7)], 1, b.loops.index(ms))
        cloths.append(b.bone('Artifice_Banner%d' % (k + 1), gild, polar(124, deg, 121), sway))
    bowl = b.bone('Artifice_Well', -1, (0, 0, ROOM), down(-60, .30, .42, .5))
    light = b.bone('Artifice_Light', -1, (0, 0, ROOM + 14), life.size([(.60, (.2, .2, 0)), (.72, (1.3, 1.3, 1)), (.76, 1)], [(.05, 1), (.14, (2.2, 2.2, 1)), (.20, 0)]))
    circle = b.bone('Artifice_Circle', -1, (0, 0, ROOM + .6), life.size([(0, (.1, .1, 1)), (.10, (1.12, 1.12, 1)), (.14, 1)], [(.10, 1), (.30, (1.5, 1.5, 1)), (.42, 0)]))
    disc1 = b.bone('Artifice_Circle1', circle, (0, 0, ROOM), turning(b, 26000))
    disc2 = b.bone('Artifice_Circle2', circle, (0, 0, ROOM), turning(b, 15000, -1))
    core = b.bone('Artifice_Sphere', -1, (0, 0, HEART), life.move([(.62, (0, 0, -120)), (.80, (0, 0, 6)), (.84, (0, 0, 0))], [(.12, (0, 0, 0)), (.42, (0, 0, -118)), (.985, (0, 0, -170)), (1, gone[0])]),
                  life.size([(.62, 0), (.80, 1.05), (.84, 1)], [(.0, 1), (.10, 1.12), (.42, 1.0), (.98, .9)]))
    spins = (((0, 0, 1), {'Stand': 1, 'Stand 2': 1, 'Stand Work': 2}, 4), ((1, 0, 1), {'Stand': -1, 'Stand 2': -1, 'Stand Work': -3}, -5), ((0, 1, -.35), {'Stand': 2, 'Stand 2': 2, 'Stand Work': 4}, 7))
    rings = [b.bone('Artifice_Ring%d' % (k + 1), core, (0, 0, HEART), life.spin(ax, t, (.62, n), 1 + k)) for k, (ax, t, n) in enumerate(spins)]
    stone = b.bone('Artifice_Crystal', core, (0, 0, HEART), hover(b, 3.0, 4300), life.size([(.60, 0), (.70, 1)], [(.0, 1), (.09, 1.35), (.12, 0)]))
    stone2 = b.bone('Artifice_CrystalTurn', stone, (0, 0, HEART), turning(b, 9000))
    top = b.bone('Artifice_Crown', -1, (0, 0, 330), hover(b, 4.0, 5200, 1.0), life.size([(.80, 0), (.88, 1.15), (.92, 1)], [(.0, 1), (.09, 1.4), (.12, 0)]))
    top2 = b.bone('Artifice_CrownTurn', top, (0, 0, 330), turning(b, 11000, -1))
    left_at, right_at = polar(106, 96, ROOM - .6), polar(106, 264, ROOM - .6)
    shows, floats = [], []
    for k, (p, deg) in enumerate(((left_at, 90), (right_at, 270))):
        c = b.bone('Artifice_Plinth%d' % (k + 1), -1, p, down(-60, .34, .46, .5))
        s = b.bone('Artifice_Show%d' % (k + 1), -1, add(p, (0, 0, 1), 24), hover(b, 2.2, 4700 + 600 * k, 2.0 * k), life.size([(.84, (.05, .05, .05)), (.94, 1.06), (.97, 1)], [(.02, 1), (.16, 1.1), (.24, 0)]))
        shows.append(c)
        floats.append(b.bone('Artifice_Float%d' % (k + 1), s, add(p, (0, 0, 1), 24), turning(b, 21000 if k else 27000, 1 if k else -1)))
    # ---- parts in their own picture
    solid = []                                                  # (Geo, sheet)
    solid.append((dais(one(ground)), 'trim'))
    for deg, bone in zip(PLACES, ribs):
        body, trim = pylon(deg, one(bone))
        solid += [(body, 'pylon'), (trim, 'trim')]
    for deg, wide in ARCHES:
        solid.append((arcade(deg, wide, one(gild)), 'trim'))
    for (deg, _), bone in zip(ARCHES, cloths):
        solid.append((banner(deg, one(bone)), 'banner'))
    cup, water = well(one(bowl))
    solid.append((cup, 'trim'))
    pools = [water]
    for p, bone in zip((left_at, right_at), shows):
        body, w = plinth(p, one(bone))
        solid.append((body, 'trim'))
        pools.append(w)
    for bone, (ax, _, _), R, wide in zip(rings, spins, (66, 56, 46.5), (8.4, 7.4, 6.4)):
        q = sphere_ring(R, ax, one(bone), wide)
        solid += [(q[0], 'ring'), (KB.join(*q[1:]), 'trim')]
    A = TA.Atlas(512, 512)
    size = {'pylon': .52, 'trim': 1.0, 'ring': .9, 'banner': .95}
    pics = {}
    for g, n in solid:
        A.add(g, pics.setdefault(n, sheet(n).image()), size[n])
    im, mask = A.build()
    # ---- crystals
    gems = [HB.gems((0, 0, HEART - 43), (0, 0, HEART + 43), 17.5, one(stone2), True, 0, 5, cut=((.16, .72), (.34, 1.0), (.62, .86), (.82, .46)))]
    for k in range(5):                                          # splinters that travel with the second ring
        a = 2 * math.pi * k / 5
        c = add((0, 0, HEART), (math.cos(a) * 30, math.sin(a) * 30, 10 * math.sin(2 * a)))
        gems.append(HB.gems(sub(c, (0, 0, 6.5)), add(c, (0, 0, 7.5)), 2.9, one(stone2), k % 2 == 0, 0, 11 + k))
    gems.append(HB.gems((0, 0, 298), (0, 0, 364), 12.5, one(top2), True, 0, 8, cut=((.20, .82), (.36, 1.0), (.66, .72))))
    for k, deg in enumerate(PLACES):               # stones on the feet of the ribs
        c = polar(119, deg, ROOM)
        for s in (-1, 1):
            t = polar(1, deg + 90 * s, 0)
            p = add(add(c, t, 17.5), polar(1, deg, 0), 9)
            gems.append(HB.gems(add(p, (0, 0, 1), 5), add(add(p, t, 7), (0, 0, 1), 27 - 4 * s), 4.4, one(ribs[k]), s > 0, 2, 30 + 2 * k + s))
    # ---- light
    beams = [beam(ROOM + 14, HEART - 34, 8.5, 5.0, 0, one(light), 80, bulge=2.0), beam(ROOM + 14, HEART - 30, 13.5, 8.5, 2, one(light), 110, 14, 2, 4.0), beam(HEART + 34, 304, 3.2, 2.2, 4, one(light), 90, 8, 1)]
    ta, tr, tc = b.texture(TEX), b.texture(RUNES), b.texture(HB.CORE, 0, 3)
    tf = b.texture(FLOW, 0, 3)
    # ---- the pieces on show
    m1, bust = taken(construct, lambda p, g: p[2] > 92 and abs(p[1]) < 40 and p[0] > -26 and p[0] < 45, .56, (1.4, 0, 96), add(left_at, (0, 0, 1), 27), one(floats[0]), 90)
    m2, tur = taken(bombard, lambda p, g: p[2] > 86 and p[2] < 152 and abs(p[1] - 1.7) < 34 and -8 < p[0] < 58, .72, (24.4, 1.7, 90), add(right_at, (0, 0, 1), 27), one(floats[1]), -90)
    # ---- into the model
    b.keep = [i for i, g in enumerate(b.m.geos) if b.m.tex[old[g.mat][0][1]][0] == 2]
    team = b.texture('', 1)
    paint = b.material((0, 0x10, team), (2, 0x10, ta))
    # in two geosets: the largest one seen working in the game has 16,117 points, all of it together 17,785
    ribs_end = 1 + 2 * len(PLACES)
    for half in (solid[:ribs_end], solid[ribs_end:]):
        b.add(KB.join(*[g for g, _ in half]), paint)
    mine = HB.Shared(b)
    stonefloor, inlay = floor(one(ground))
    b.add(stonefloor, mine.get('floor'))
    b.add(inlay, mine.get('fit'))
    b.add(carpet(one(ground)), mine.get('cloth'))
    b.add(KB.join(*gems), mine.get('gem'))
    b.add(KB.join(*pools), mine.get('water'))
    borrowed(b, m1, construct, bust)
    borrowed(b, m2, bombard, tur)
    b.add(KB.join(*beams), b.material((3, 0x1, tf, b.flow(0, -1, 2300))))
    b.add(KB.join(glory(ROOM + 1.0, 98, one(disc1)), glory(ROOM + 2.2, 52, one(disc2), 20)), b.material((3, 0x31, tr)))
    # ---- places
    at = lambda name, p: b.pivot.__setitem__(b.node(name), tuple(float(c) for c in p))
    at('Overhead Ref', (0, 0, 372))
    for name, p in (('Sprite First Ref', polar(119, 53, 62)), ('Sprite Second Ref ', polar(119, 307, 62)), ('Sprite Third Ref', polar(127, 139, 120)), ('Sprite Fourth Ref', polar(127, 221, 120))):
        at(name, p)
    at('BlizParticle01', (0, 0, ROOM + 18))
    at('Smoke 01', add(left_at, (0, 0, 1), 26))
    at('Smoke 02', add(right_at, (0, 0, 1), 26))
    import struct
    cam = bytearray(b.ch[b'CAMS'])                              # the portrait: the sphere between its ribs
    struct.pack_into('<4f', cam, 84, 640.0, -96.0, 236.0, .58)
    struct.pack_into('<3f', cam, 108, 0.0, 0.0, 186.0)
    b.ch[b'CAMS'] = bytes(cam)
    pics = {TEX: (TA.bleed(im, mask), mask), RUNES: (rune_art(), Image.new('L', (512, 512), 255))}
    return b, pics, A.density


def borrowed(b, m, data, parts):
    """parts of a finished model with their materials"""
    src = KB.Base(data)
    lay = {}
    for g, mat in parts:
        if mat not in lay:
            lay[mat] = _material(b, src, mat)
        b.add(g, lay[mat])


def _material(b, src, mat):
    """a material of another model, its textures and their movement"""
    import struct
    m = src.mats[mat]
    out = []
    o = 20
    for _ in range(struct.unpack_from('<I', m, 16)[0]):
        z, f, sh, t, an, _, al = struct.unpack_from('<IIIIiif', m, o)
        rid, path = src.tex[t]
        tex = b.texture(path, rid, src.wrap.get(t, 0))
        move = -1
        if an >= 0:
            e = src.anims[an]
            assert e[4:8] == b'KTAT'
            n, _, gs = struct.unpack_from('<IIi', e, 8)
            du, dv = struct.unpack_from('<2f', e, 20 + (n - 1) * 16 + 4)
            move = b.flow(du, dv, src.loops[gs])
        out.append((f, sh, tex, move, al))
        o += z
    return b.material(*out)


def artifice(hall, construct, bombard):
    b, pics, density = make(hall, construct, bombard)
    info = []
    return b.write(1, info), pics, info
