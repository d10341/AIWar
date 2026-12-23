"""The art of the Highborne buildings, drawn anew (hb_build.py puts it on). The Nightborne map's buildings share one small
picture of 256 x 128 pixels; this is the same picture - every wall, stone and door in its old place, so the old texture
places stay right - at four times the size: ivory straps with a carved line, faceted stones, shell-shaped panels with
tendrils, volutes, dressed masonry, a real door. A second, repeating picture (ashlar) covers big plain walls and floors.

Shapes are given in pixels of the old picture, x to the right, y down."""
import math
import random

import forge as F

DPU = 8                                 # drawn this fine, then halved
W, H = 256, 128

IVORY = [(0, (24, 16, 28)), (55, (84, 66, 84)), (100, (142, 120, 134)), (140, (190, 172, 178)), (180, (226, 211, 208)), (215, (247, 237, 230)), (255, (255, 252, 248))]
GOLD = [(0, (26, 14, 10)), (60, (86, 56, 34)), (110, (146, 106, 62)), (155, (198, 158, 102)), (195, (234, 204, 150)), (230, (252, 235, 196)), (255, (255, 250, 230))]
STONE = [(0, (14, 9, 18)), (45, (42, 32, 48)), (85, (78, 64, 84)), (125, (114, 97, 118)), (165, (152, 134, 154)), (205, (196, 180, 194)), (240, (232, 220, 230)), (255, (250, 242, 248))]
LIGHT = [(0, (30, 22, 36)), (60, (98, 86, 106)), (110, (150, 137, 156)), (155, (192, 180, 194)), (195, (222, 212, 222)), (230, (244, 238, 244)), (255, (255, 253, 255))]
WOOD = [(0, (14, 6, 8)), (50, (44, 22, 24)), (95, (82, 44, 42)), (140, (118, 70, 62)), (185, (160, 106, 90)), (225, (204, 156, 134)), (255, (238, 206, 186))]
PETAL = [(0, (24, 16, 32)), (40, (52, 40, 62)), (80, (92, 78, 100)), (120, (142, 128, 140)), (160, (192, 178, 178)), (195, (224, 212, 206)), (230, (246, 238, 232)), (255, (255, 252, 250))]
NIGHT = (30, 20, 38)


def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


def Y(pts):
    """points of the old picture for a Sheet, whose y goes up"""
    return [(x, -y) for x, y in pts]


def field(x0, y0, x1, y1, colour=NIGHT, dpu=DPU):
    return F.Sheet(x0, -y1, x1, -y0, dpu, colour)


def mir(pts, m):
    """mirror image across the upright line x = m"""
    return [(2 * m - x, y) for x, y in pts]


def all_(sh):
    return sh.mask([(sh.x0 - 1, sh.y0 - 1), (sh.x1 + 1, sh.y0 - 1), (sh.x1 + 1, sh.y1 + 1), (sh.x0 - 1, sh.y1 + 1)])


def lut(fn):
    return [max(0, min(255, int(fn(i)))) for i in range(256)]


def fade(sh, colour, share):
    """a colour over the whole sheet, stronger or weaker by height: share(y of the old picture) -> 0..1"""
    Image = _pil()[0]
    h = sh.size[1]
    im = Image.new('L', (1, h))
    im.putdata([int(255 * max(0.0, min(1.0, share(-(sh.y1 - (j + .5) / sh.dpu))))) for j in range(h)])
    return im.resize(sh.size), colour


# --------------------------------------------------------------------------- pieces that come again and again
def strap(sh, lines, seed, inlay=.62):
    """ivory bands [(points, width or width function)] with a gold line let into the middle"""
    m = sh.strokes([(Y(p), w) for p, w in lines])
    sh.shadow(m, 1.0, .80)
    sh.metal(m, IVORY, .62, 1.05, 158, 12, True, seed)
    sh.sheen(m, 60, 2.6, .16, seed + 1)
    if inlay:
        thin = lambda w: (lambda f: max(.05, (w(f) if callable(w) else w) * .20 - .06))
        g = sh.strokes([(Y(p), thin(w)) for p, w in lines])
        sh.etch(sh.strokes([(Y(p), (lambda f, w=w: max(.05, (w(f) if callable(w) else w) * .30))) for p, w in lines]), .42)
        sh.put(g, F.relief(g, .25 * sh.dpu, GOLD, .8, 168, 10, seed + 2))
    return m


def jewel(sh, cx, cy, rx, ry, part='all', seed=1):
    """a cut stone with four long faces, a table in the middle and a gold setting"""
    from PIL import Image
    Image, ImageChops, _, ImageFilter = _pil()
    q = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    big = [(cx + (x - cx) * 1.17, cy + (y - cy) * 1.13) for x, y in q]
    m = sh.mask(Y(big))
    sh.shadow(m, .8, .7)
    sh.metal(m, GOLD, .32, 1.0, 150, 8, True, seed)
    hole = sh.mask(Y([(cx + (x - cx) * 1.04, cy + (y - cy) * 1.03) for x, y in q]))
    sh.put(hole, (18, 20, 44))
    c, k = (cx, cy), .42
    inn = [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in q]
    cols = [(148, 184, 226), (84, 112, 168), (118, 150, 204), (206, 230, 250)]          # upper right, lower right, lower left, upper left
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        sh.put(sh.mask(Y([a, b, inn[(i + 1) % 4], inn[i]])), cols[i])
        r = cols[(i + 2) % 4]                                   # the table shows the far side
        sh.put(sh.mask(Y([inn[i], inn[(i + 1) % 4], c])), tuple(int(v * .62 + 88) for v in r))
    lines = [([a, b], .16) for a, b in zip(q, inn)] + [([inn[i], inn[(i + 1) % 4]], .15) for i in range(4)] + [([inn[i], c], .10) for i in range(4)]
    sh.put(sh.strokes([(Y(p), w) for p, w in lines]).point(lut(lambda i: i * .78)), (242, 250, 255))
    glow = sh.mask(Y([(cx + (x - cx) * .7, cy + (y - cy) * .7) for x, y in q])).filter(ImageFilter.GaussianBlur(ry * .16 * sh.dpu))
    sh.put(glow.point(lut(lambda i: i * .16)), (150, 210, 255))
    s = [(cx - rx * .34, cy - ry * .34)]
    sh.put(sh.mask(*[Y([(x - .75, y), (x, y - .16), (x + .75, y), (x, y + .16)]) for x, y in s] + [Y([(x, y - 1.1), (x + .16, y), (x, y + 1.1), (x - .16, y)]) for x, y in s]), (255, 255, 255))


def curl(line, r, turns, w, side):
    """a carved tendril in the old picture's pixels (hb_warden._scroll has y up)"""
    from hb_warden import _scroll
    return _scroll(Y(line), r, turns, w, side)


PET = [(24, 45.6), (18.6, 46.4), (12.6, 49.2), (7.6, 54.0), (4.3, 60.4), (2.9, 68.0), (2.5, 77.0), (2.9, 86.0), (4.3, 94.6), (6.9, 101.8), (10.2, 106.4)]


def petal(sh, cx, seed, top=45.6):
    """a tall panel shaped like a shell: fluted, darker towards its head, a carved tendril inside"""
    Image, ImageChops, _, ImageFilter = _pil()
    k = (106.4 - top) / (106.4 - 45.6)
    left = [(x - 24 + cx, 106.4 - (106.4 - y) * k) for x, y in PET]
    ring = F.curve(left, 40)
    ring = ring + [(cx, 111.0)] + [(2 * cx - x, y) for x, y in ring[::-1]]
    m = sh.mask(Y(ring))
    sh.shadow(m, 1.6, .75)
    # the stone: a hollow panel, lit on its right side
    solid(sh, m, PETAL, 182, 2.2, -.55, .45, seed)
    # flutes that rise from the foot and spread like a shell
    dark, lit = [], []
    for i in range(-6, 7):
        f = i / 6.5
        q = F.curve([(cx + f * 5.5, 109.0), (cx + f * 13.5, 96.0), (cx + f * 18.6, 80.0), (cx + f * 18.0, 64.0), (cx + f * 13.6, 53.5), (cx + f * 7.4, top + .5)], 26)
        dark.append((Y(q), F.taper(.42, .30, .10)))
        lit.append((Y([(x + .55, y) for x, y in q]), F.taper(.42, .30, .10)))
    sh.put(ImageChops.multiply(m, sh.strokes(dark)).point(lut(lambda i: i * .34)), (70, 54, 74))
    sh.put(ImageChops.multiply(m, sh.strokes(lit)).point(lut(lambda i: i * .42)), (255, 250, 246))
    # its head lies in the shade of the straps
    for colour, share in (((46, 33, 58), lambda y: .90 * F.step(80, 48, y) ** 1.25), ((104, 112, 124), lambda y: .24 * F.bump(y, 69, 8)), ((255, 240, 228), lambda y: .26 * F.step(80, 102, y))):
        im, c = fade(sh, colour, share)
        sh.put(ImageChops.multiply(m, im), c)
    # cloudy veins, like the old water colours
    n = F.noise(sh.size, 4.6 * sh.dpu, seed + 5, 92)
    sh.put(ImageChops.multiply(m, n.point(lut(lambda i: (i - 150) * .85))), (246, 236, 232))
    sh.put(ImageChops.multiply(m, n.point(lut(lambda i: (104 - i) * .80))), (74, 60, 82))
    # an inner frame and the carving
    inner = [(cx + (x - cx) * .84, 80 + (y - 80) * .885) for x, y in ring]
    e = sh.strokes([(Y(inner + inner[:1]), .34)])
    carve = [([(cx, 104.5), (cx, 88), (cx, 70.5)], F.taper(.50, .62, .10))]
    q = [(Y(p), w) for p, w in carve]
    for sg in (1, -1):
        X = lambda d: cx + sg * d
        q += curl([(cx, 99.5), (X(3.4), 95.0), (X(6.6), 91.6)], 2.4, 1.35, .46, sg)
        q += curl([(cx, 91.0), (X(3.2), 86.0), (X(7.6), 82.2)], 2.9, 1.45, .46, sg)
        q += curl([(cx, 82.0), (X(2.6), 77.0), (X(6.4), 73.6)], 2.3, 1.35, .42, sg)
        q += [(Y(F.curve([(X(8.0), 90.4), (X(10.6), 88.0), (X(11.6), 84.0)], 8)), F.taper(.5, .5, .05)), (Y(F.curve([(X(9.6), 80.0), (X(12.0), 76.4), (X(12.4), 71.8)], 8)), F.taper(.5, .5, .05)),
              (Y(F.curve([(cx, 76.0), (X(2.0), 71.4), (X(1.4), 66.4)], 8)), F.taper(.6, .2, .05))]
    c = sh.strokes(q)
    for mask, k_ in ((e, .55), (c, .80)):
        mask = ImageChops.multiply(mask, m)
        off = ImageChops.offset(mask, 2, 2)
        sh.put(ImageChops.subtract(off, mask).point(lut(lambda i: i * .62 * k_)), (60, 44, 64))
        sh.put(mask.point(lut(lambda i: i * .60 * k_)), (255, 248, 240))
    moon = sh.mask(Y([(x, -y) for x, y in F.moon(cx, -62.2, 3.1, 120, 1.15, 90, 30)]), Y([(cx, 58.6), (cx + .55, 61.2), (cx + 1.6, 61.8), (cx + .55, 62.4), (cx, 64.6), (cx - .55, 62.4), (cx - 1.6, 61.8), (cx - .55, 61.2)]))
    sh.metal(moon, IVORY, .22, 1.0, 150, 8, True, seed + 9)
    # the frame: a dark joint, then a thin ivory bead
    sh.put(sh.strokes([(Y(ring + ring[:1]), 1.35)]), (36, 24, 40))
    return ring


SPIRAL = [(0.2, 113.6), (3.2, 111.9), (8.6, 110.6), (14.6, 112.0), (18.6, 116.4), (18.6, 121.8), (15.0, 125.8), (9.8, 126.4), (5.6, 123.4), (4.7, 118.6), (7.3, 115.2), (11.5, 115.0), (14.2, 117.9), (13.5, 121.6), (10.3, 122.6), (8.5, 120.6)]


def volutes(sh, cx, seed):
    """the pair of scrolls under a panel, a palm leaf between them"""
    left = [(x - 24 + cx, y) for x, y in SPIRAL]
    w = lambda f: 3.0 * (1 - f) ** .55 + .75
    bed = sh.mask(*[Y([(cx + sg * a, b) for a, b in [(13.6 + 9.3 * math.cos(math.radians(t)), 119.2 + 8.6 * math.sin(math.radians(t))) for t in range(0, 360, 12)]]) for sg in (1, -1)])
    sh.shadow(bed, 1.2, .6)
    sh.put(bed, F.relief(bed, 1.6 * sh.dpu, GOLD, .45, 88, 18, seed))
    fan = []
    for i in range(-3, 4):
        a = math.radians(90 + 17 * i)
        fan.append((Y(F.curve([(cx, 128.6), (cx - 4.4 * math.cos(a), 128.6 - 4.4 * math.sin(a)), (cx - 7.6 * math.cos(a) * 1.1, 128.6 - (8.0 - .25 * i * i) * math.sin(a))], 8)), F.taper(1.5, .7, .10)))
    sh.metal(sh.strokes(fan), IVORY, .30, 1.0, 146, 10, True, seed + 3)
    strap(sh, [(F.curve(left, 110), w), (F.curve(mir(left, cx), 110), w)], seed + 1, .5)
    pearls = [_dot(cx + sg * 13.4, 119.4, 1.5) for sg in (1, -1)]
    sh.metal(sh.mask(*pearls), GOLD, .5, 1.1, 176, 6, True, seed + 6)
    sh.put(sh.mask(*[_dot(cx + sg * 13.4 - .45, 118.9, .42, 10) for sg in (1, -1)]), (255, 252, 240))


def _dot(x, y, r, n=22):
    return Y([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)])


_grain = {}


def grain(size, seed):
    """the surface of worked stone, an F image around 0: soft clouds, finer mottling, a fine grit"""
    import texatlas as TA
    k = (size, seed % 5)                                        # five different ones are enough
    if k not in _grain:
        n = [F.noise(size, c * DPU, 900 + 10 * (seed % 5) + i, a).convert('F') for i, (c, a) in enumerate(((3.4, 60), (1.3, 34), (.5, 22), (.2, 20)))]
        _grain[k] = TA.calc(lambda q: (q['a'] + q['b'] + q['c'] + q['d'] - 512.0) * .5, a=n[0], b=n[1], c=n[2], d=n[3])
    return _grain[k]


def solid(sh, m, stops, level, depth=.6, gain=1.0, rough=1.0, seed=1):
    """a raised piece of stone in the shape of m: lit edges, the grain of stone (F.relief's own noise is too coarse here)"""
    import texatlas as TA
    lit = F.relief(m, depth * sh.dpu, [(0, (0, 0, 0)), (255, (255, 255, 255))], gain, 128, 0, seed).convert('L').convert('F')
    lum = TA.calc(lambda q: q['l'] - 128.0 + level + q['n'] * rough, l=lit, n=grain(sh.size, seed))
    sh.solid(m)
    sh.put(m, TA.ramp(TA.to_l(lum), stops))


def _ground(sh, seed, stops=STONE, level=74, rough=.8):
    m = all_(sh)
    solid(sh, m, stops, level, .6, 0, rough, seed)
    return m


# --------------------------------------------------------------------------- the two walls
def _foot(sh, cx, seed):
    """the lower half both walls share: the V over the volutes, the straps between the panels, their stones"""
    side = []
    for sg in (1, -1):
        X = lambda x: cx + sg * (x - 24)
        side.append(([(X(x), y) for x, y in F.curve([(-1.9, 56), (-1.0, 70), (-.7, 80), (-.2, 90.5), (2.4, 98.8), (5.8, 104.6), (9.6, 108.6)], 30)], lambda f: 1.5 + 1.1 * f ** 2))
    strap(sh, side, seed + 20, .5)
    v = [[(cx + sg * (x - 24), y) for x, y in F.curve([(24, 93.4), (19.8, 98.2), (14.6, 103.0), (9.2, 107.6), (3.8, 110.9), (-1.6, 112.9)], 30)] for sg in (1, -1)]
    volutes(sh, cx, seed + 30)
    strap(sh, [(q, lambda f: 2.9 - .5 * f) for q in v], seed + 22)
    for x in (cx - 24, cx + 24):
        jewel(sh, x, 107.0, 3.5, 6.9, seed=seed + 25)
    jewel(sh, cx, 107.2, 6.6, 9.0, seed=seed + 26)
    sh.metal(sh.mask(_dot(cx, 93.9, 1.55)), GOLD, .5, 1.1, 172, 6, True, seed + 27)


def wall_one():
    """x 0..48, y 16..128: heart-shaped lobes under a rail, a great strap over a tall panel, volutes"""
    sh = field(0, 16, 48, 128)
    _ground(sh, 1)
    # the lobes
    lobe = F.curve([(23.6, 25.6), (18.6, 22.4), (12.8, 21.6), (7.6, 23.2), (4.7, 27.2), (4.9, 32.4), (6.8, 38.2), (9.7, 43.4), (13.8, 38.8), (18.6, 33.0), (23.6, 27.4)], 60)
    for k, q in enumerate((lobe, mir(lobe, 24))):
        m = sh.mask(Y(q))
        Image, ImageChops, _, ImageFilter = _pil()
        solid(sh, m, PETAL, 176, 1.8, -.55, .45, 40 + k)
        for colour, share in (((46, 33, 58), lambda y: .80 * F.step(40, 22, y) ** 1.2),):
            im, c = fade(sh, colour, share)
            sh.put(ImageChops.multiply(m, im), c)
        sg = 1 if k == 0 else -1
        X = lambda x: 24 - sg * (24 - x)
        c = sh.strokes(curl([(X(11.0), 40.6), (X(10.2), 35.0), (X(12.4), 30.4)], 2.5, 1.35, .46, -sg) + [(Y(F.curve([(X(10.6), 37.2), (X(8.0), 33.4), (X(7.4), 28.6)], 8)), F.taper(.55, .3, .05)), (Y(F.curve([(X(12.0), 37.4), (X(15.2), 34.2), (X(19.4), 29.6)], 8)), F.taper(.5, .3, .05))])
        sh.put(ImageChops.multiply(m, ImageChops.offset(c, 2, 2)).point(lut(lambda i: i * .5)), (50, 36, 56))
        sh.put(ImageChops.multiply(m, c).point(lut(lambda i: i * .55)), (255, 248, 240))
        sh.put(sh.strokes([(Y(q + q[:1]), .95)]), (34, 22, 38))
    petal(sh, 24, 50)
    _foot(sh, 24, 60)
    # the great strap: over the panel, down between it and its neighbour
    great = F.curve([(24, 30.6), (19.4, 35.4), (14.0, 40.6), (8.4, 45.6), (4.0, 50.6), (1.0, 56.4), (-.8, 63), (-1.4, 72), (-1.2, 82)], 60)
    side = F.curve([(0, 27.0), (2.4, 33.0), (5.2, 39.2), (8.6, 45.4)], 24)
    w = lambda f: 3.5 - 2.1 * F.step(.35, .95, f)
    strap(sh, [(side, F.taper(2.6, 2.4, 2.2)), (mir(side, 24), F.taper(2.6, 2.4, 2.2)), (mir(side, 0), 2.4), (mir(side, 48), 2.4)], 70)
    strap(sh, [(great, w), (mir(great, 24), w)], 72)
    # the rail with its notch
    notch = [(17.4, 17.3), (24, 23.6), (30.6, 17.3)]
    m = strap(sh, [([(-2, 17.6), (17.9, 17.6)], 3.0), ([(30.1, 17.6), (50, 17.6)], 3.0), (notch, 2.3)], 74)
    jewel(sh, 24, 15.0, 4.0, 5.6, seed=76)
    for x in (0, 48):
        jewel(sh, x, 42.6, 3.4, 5.6, seed=77)
    jewel(sh, 24, 44.6, 6.9, 9.6, seed=78)
    sh.metal(sh.mask(_dot(24, 31.0, 1.7), _dot(8.7, 45.4, 1.35), _dot(39.3, 45.4, 1.35), _dot(0, 27.2, 1.2), _dot(48, 27.2, 1.2)), GOLD, .5, 1.1, 172, 6, True, 79)
    sh.etch(sh.strokes([(Y([(-1, 19.4), (16.6, 19.4)]), .22), (Y([(31.4, 19.4), (49, 19.4)]), .22)]), .6)
    return sh


def wall_two():
    """x 48..96, y 16..128: lozenges in team colour between crossed straps, a tall panel, volutes"""
    Image, ImageChops, _, ImageFilter = _pil()
    sh = field(48, 16, 96, 128)
    _ground(sh, 2)
    # the lozenges: velvet in team colour with a woven pattern, darker at the edge
    loz = [(47.4, 20.4), (60.6, 20.4), (69.6, 30.4), (60.0, 41.4), (56.4, 42.4), (52.0, 38.2), (47.4, 28.6)]
    m = sh.mask(Y(loz), Y(mir(loz, 72)))
    sh.put(m, F.relief(m, 2.6 * sh.dpu, [(0, (0, 0, 0)), (120, (70, 70, 78)), (200, (190, 190, 200)), (255, (255, 255, 255))], .35, 112, 20, 80))
    q = []
    for sg in (1, -1):
        X = lambda x: 72 - sg * (72 - x)
        q += curl([(X(58.2), 41.0), (X(57.4), 35.6), (X(55.6), 31.2)], 2.6, 1.5, .55, sg) + curl([(X(58.2), 41.0), (X(59.6), 35.4), (X(62.4), 31.4)], 2.4, 1.4, .55, -sg)
        q += [(Y(F.curve([(X(58.4), 34.6), (X(58.8), 29.4), (X(58.0), 23.6)], 8)), F.taper(.8, .3, .05))]
    sh.put(ImageChops.multiply(m, sh.strokes(q)), (255, 255, 255))
    sh.clear(m, .17)
    solid = ImageChops.multiply(m, sh.strokes(q)).point(lut(lambda i: i * .62))         # the pattern: pale gold thread
    sh.put(solid, (236, 214, 166))
    sh.solid(solid)
    petal(sh, 72, 55, 49.0)
    _foot(sh, 72, 65)
    # the hem over the panel
    im, c = fade(sh, (30, 20, 36), lambda y: .9 * F.bump(y, 48.4, 1.3))
    sh.put(im, c)
    side = F.curve([(48, 27.0), (50.4, 33.0), (52.6, 38.6), (55.4, 43.6)], 24)
    strap(sh, [(side, F.taper(2.4, 2.3, 2.2)), (mir(side, 72), F.taper(2.4, 2.3, 2.2)), (mir(side, 48), 2.3), (mir(side, 96), 2.3)], 82)
    strap(sh, [([(50.5, 45.2), (62.0, 45.2)], 3.1), ([(82.0, 45.2), (93.5, 45.2)], 3.1)], 84)
    a = F.curve([(60.2, 16.6), (66.0, 23.4), (72.0, 30.4), (78.2, 37.4), (83.6, 44.2)], 30)
    strap(sh, [(a, 2.7), (mir(a, 72), 2.7)], 86)
    strap(sh, [([(46, 17.6), (61.0, 17.6)], 3.0), ([(83.0, 17.6), (98, 17.6)], 3.0)], 88)
    jewel(sh, 72, 15.0, 6.2, 10.4, seed=90)
    jewel(sh, 72, 45.2, 6.6, 9.6, seed=91)
    for x in (48, 96):
        jewel(sh, x, 42.6, 3.4, 5.6, seed=92)
    sh.metal(sh.mask(_dot(72, 30.4, 1.75), _dot(55.2, 45.0, 1.3), _dot(88.8, 45.0, 1.3), _dot(48, 27.2, 1.2), _dot(96, 27.2, 1.2)), GOLD, .5, 1.1, 172, 6, True, 93)
    # a last thin line under the hem, as in the old picture
    sh.etch(sh.strokes([(Y([(47, 47.4), (64.6, 47.4)]), .35), (Y([(79.4, 47.4), (97, 47.4)]), .35)]), .8)
    return sh


# --------------------------------------------------------------------------- stones
def planks(sh, m, level, seed):
    """wood with upright fibres"""
    import texatlas as TA
    Image = _pil()[0]
    w, h = sh.size
    rnd = random.Random(seed)
    im = Image.new('F', sh.size, 0.0)
    for c, l, a in ((2, 60, 34), (5, 120, 40), (12, 90, 30)):   # width and length of a fibre in pixels, strength
        s = (w // c + 2, h // l + 3)
        n = Image.frombytes('L', s, rnd.randbytes(s[0] * s[1])).resize((s[0] * c, s[1] * l), Image.BICUBIC).crop((0, 0, w, h)).convert('F')
        im = TA.calc(lambda q: q['x'] + (q['n'] - 128.0) * a / 128.0, x=im, n=n)
    sh.solid(m)
    sh.put(m, TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] + level, x=im)), WOOD))


def block(sh, box, seed, stops=STONE, level=112, round_=1.0, depth=.9, wear=1.0):
    """one dressed stone: rounded corners, a worked edge, chisel marks, a worn spot or two"""
    Image, ImageChops, _, ImageFilter = _pil()
    x0, y0, x1, y1 = box
    r = min(round_, (x1 - x0) / 3.0, (y1 - y0) / 3.0)
    p = []
    rnd = random.Random(seed)
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        j = r * rnd.uniform(.7, 1.0)
        p += [(cx + (r - j) * (1 if cx > (x0 + x1) / 2 else -1) + j * math.cos(math.radians(a + 15 * i)), cy + (r - j) * (1 if cy > (y0 + y1) / 2 else -1) + j * math.sin(math.radians(a + 15 * i))) for i in range(7)]
    m = sh.mask(Y(p))
    sh.shadow(m, depth * .9, .75)
    solid(sh, m, stops, level + rnd.randint(-9, 9), depth, .95, wear * .5 + .5, seed)
    marks = []
    for _ in range(int((x1 - x0) * (y1 - y0) * .10 * wear) + 1):
        x, y, a, l = rnd.uniform(x0 + .8, x1 - .8), rnd.uniform(y0 + .8, y1 - .8), rnd.uniform(-60, -30), rnd.uniform(.6, 1.7)
        marks.append((Y([(x, y), (x + l * math.cos(math.radians(a)), y - l * math.sin(math.radians(a)))]), F.taper(.22, .05, .05)))
    if marks:
        sh.etch(ImageChops.multiply(sh.strokes(marks), m), .30)
    return m


def _course(sh, y0, y1, cuts, seed, joint=.55, **kw):
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        block(sh, (a + joint / 2, y0 + joint / 2, b - joint / 2, y1 - joint / 2), seed + k, **kw)


def small_stones():
    """x 0..96, y 0..16: two coping stones, a silver frame around team colour, a carved slab"""
    Image, ImageChops, _, ImageFilter = _pil()
    sh = field(0, 0, 96, 16)
    _ground(sh, 100, level=40)
    block(sh, (1, .6, 18.6, 15.4), 101, level=70)
    block(sh, (19.8, .6, 34.2, 15.6), 102, level=126, round_=1.6)
    block(sh, (34.9, .6, 47.6, 15.6), 103, level=120, round_=1.6)
    for x, w in ((27.0, 9.0), (41.2, 7.6)):
        sh.etch(sh.strokes([(Y([(x - w / 2, 3.6), (x + w / 2, 3.6), (x + w / 2, 12.6), (x - w / 2, 12.6), (x - w / 2, 3.6)]), .26)]), .5)
    m = sh.mask(Y([(50, 1.6), (66, 1.6), (66, 15.6), (50, 15.6)]))
    sh.metal(m, IVORY, .5, 1.0, 172, 8, True, 104)
    hole = sh.mask(Y([(51.7, 3.3), (64.3, 3.3), (64.3, 14.6), (51.7, 14.6)]))
    sh.put(hole, F.relief(hole, 14, [(0, (0, 0, 0)), (255, (210, 210, 220))], .4, 90, 20, 105))
    q = sh.strokes([(Y([(58, 4.4), (62.6, 9), (58, 13.6), (53.4, 9), (58, 4.4)]), .5)] + curl([(58, 13.0), (58, 10.4), (57.2, 8.8)], 1.3, 1.2, .4, 1))
    sh.put(ImageChops.multiply(q, hole), (236, 214, 166))
    sh.clear(hole, .18)
    sh.solid(ImageChops.multiply(q, hole).point(lut(lambda i: i * .6)))
    block(sh, (68.2, .5, 94.6, 15.6), 106, level=118, round_=1.0)
    q = [(Y([(70.4, 2.8), (92.4, 2.8), (92.4, 13.4), (70.4, 13.4), (70.4, 2.8)]), .30), (Y([(74.0, 13.0), (81.4, 5.4), (88.8, 13.0)]), .44), (Y([(77.4, 13.0), (81.4, 8.8), (85.4, 13.0)]), .36)]
    q += curl([(76.6, 9.6), (74.6, 7.8), (73.2, 7.4)], 1.2, 1.3, .34, -1) + curl([(86.2, 9.6), (88.2, 7.8), (89.6, 7.4)], 1.2, 1.3, .34, 1)
    sh.etch(sh.strokes(q), .62)
    return sh


def slab():
    """x 171..221, y 47..98: a pale coping over courses of dressed stone that sink into the shade"""
    sh = field(171, 47, 221, 98)
    _ground(sh, 110, level=34)
    rows = [(50.6, 57.6, (171, 183.0, 198.4, 209.0, 221)), (57.6, 65.8, (171, 176.0, 190.6, 203.2, 216.4, 221)), (65.8, 73.6, (171, 184.6, 195.6, 210.4, 221)), (73.6, 81.8, (171, 178.2, 192.2, 204.6, 215.8, 221)), (81.8, 90.0, (171, 186.2, 199.6, 211.2, 221)), (90.0, 98.4, (171, 176.6, 189.8, 205.4, 217.0, 221))]
    for k, (a, b, c) in enumerate(rows):
        _course(sh, a, b, c, 111 + 10 * k, level=122 - 9 * k)
    block(sh, (170.0, 47.4, 222.0, 50.9), 180, stops=LIGHT, level=178, round_=.5, depth=.7)
    im, c = fade(sh, (26, 17, 32), lambda y: .50 * F.step(64, 99, y))
    sh.put(im, c)
    m = sh.mask(Y([(170, 50.9), (222, 50.9), (222, 52.0), (170, 52.0)]))
    sh.put(m.point(lut(lambda i: i * .45)), (18, 11, 24))
    return sh


def bricks():
    """x 128..221, y 98..128: two courses of dark rounded stones"""
    sh = field(128, 98, 221, 128)
    _ground(sh, 190, level=22)
    _course(sh, 98.4, 112.6, (128, 139.2, 149.2, 167.2, 185.4, 201.0, 211.4, 221), 191, .9, level=94, round_=2.4, depth=1.3)
    _course(sh, 113.0, 127.8, (128, 131.6, 149.4, 176.6, 195.8, 213.6, 221), 201, .9, level=98, round_=2.4, depth=1.3)
    return sh


def pale_tiles():
    """x 128..171, y 47..98: a plain slab, wood, a pale tile, two bevelled blocks, a claw of iron"""
    sh = field(128, 47, 171, 98)
    _ground(sh, 210, level=30)
    block(sh, (128, 47.4, 157.2, 67.2), 211, level=122, round_=.8)
    sh.etch(sh.strokes([(Y([(131, 50.4), (154.2, 50.4), (154.2, 64.2), (131, 64.2), (131, 50.4)]), .28)]), .45)
    m = sh.mask(Y([(157.4, 46), (172, 46), (172, 64), (157.4, 64)]))
    planks(sh, m, 112, 212)
    sh.etch(sh.strokes([(Y(F.curve([(x, 46), (x + .3, 55), (x - .2, 64)], 8)), .3) for x in (159.4, 161.2, 163.6, 165.6, 167.8, 169.6)]), .6)
    block(sh, (128.6, 68.0, 156.8, 82.6), 213, stops=LIGHT, level=184, round_=.6, depth=.8, wear=.4)
    sh.etch(sh.strokes([(Y([(131, 70.4), (154.4, 70.4), (154.4, 80.2), (131, 80.2), (131, 70.4)]), .22), (Y([(142.7, 71.6), (147.0, 75.3), (142.7, 79.0), (138.4, 75.3), (142.7, 71.6)]), .26)]), .38)
    # the two blocks that crown the towers: polished, bright at their lower edge
    for box, s in (((128.6, 83.4, 156.6, 97.6), 214), ((157.2, 83.4, 170.8, 97.6), 215)):
        block(sh, box, s, stops=LIGHT, level=150, round_=1.0, depth=1.6, wear=0)
        x0, y0, x1, y1 = box
        m = sh.mask(Y([(x0 + 1.2, y0 + 1), (x1 - 1.2, y0 + 1), (x1 - 1.2, y1 - 1), (x0 + 1.2, y1 - 1)]))
        sh.sheen(m, 68, 5.0, .30, s)
        sh.etch(sh.strokes([(Y([(x0 + 1.5, y0 + 2.2), (x1 - 1.5, y0 + 2.2)]), .22), (Y([(x0 + 1.5, y1 - 2.2), (x1 - 1.5, y1 - 2.2)]), .22)]), .45)
    q = sh.mask(Y([(163.6, 64.4), (164.8, 64.4), (165.4, 82), (164.2, 83), (163.0, 82)]), Y([(158.2, 66), (160.4, 69), (162.6, 75), (163.2, 81.5), (160.6, 77), (158.6, 71)]), Y([(170.2, 66), (168.0, 69), (165.8, 75), (165.2, 81.5), (167.8, 77), (169.8, 71)]))
    sh.metal(q, LIGHT, .5, 1.0, 140, 10, True, 216)
    return sh


def door():
    """x 221..256, y 0..52: an arch of wedge stones, a door of planks with gold straps"""
    Image, ImageChops, _, ImageFilter = _pil()
    sh = field(221, 0, 256, 52)
    _ground(sh, 220, level=26)
    cx, spring, r = 238.6, 18.5, 9.7
    for k, (y0, y1) in enumerate(((19.4, 26.2), (26.2, 32.4), (32.4, 39.0), (39.0, 45.4), (45.4, 52.4))):
        w = 6.6 if k % 2 else 7.6
        block(sh, (221.0, y0 + .2, 221.2 + w, y1 - .2), 221 + k, level=118, round_=.9)
        block(sh, (256.2 - w - .2, y0 + .2, 256.6, y1 - .2), 231 + k, level=112, round_=.9)
    n = 7
    for k in range(n):                                          # wedge stones, the middle one taller
        a0, a1 = math.pi + math.pi * k / n + .025, math.pi + math.pi * (k + 1) / n - .025
        out = 18.6 if k == n // 2 else 17.0
        q = [(cx + rr * math.cos(a), spring + rr * math.sin(a)) for rr, aa in ((r, (a0, (a0 + a1) / 2, a1)), (out, (a1, (a0 + a1) / 2, a0))) for a in aa]
        m = sh.mask(Y(q))
        sh.shadow(m, .7, .75)
        solid(sh, m, LIGHT if k == n // 2 else STONE, 150 if k == n // 2 else 126, .8, 1.0, .8, 241 + k)
    arch = [(cx - r, 53), (cx - r, spring)] + [(cx + r * math.cos(math.pi + math.pi * i / 24), spring + r * math.sin(math.pi + math.pi * i / 24)) for i in range(25)] + [(cx + r, 53)]
    m = sh.mask(Y(arch))
    sh.shadow(m, 1.0, .9)
    planks(sh, m, 104, 250)
    seams, grain = [], []
    rnd = random.Random(9)
    for k in range(-2, 4):
        x = cx + 3.25 * k - 1.6
        seams.append((Y([(x, 7), (x, 53)]), .55))
    for _ in range(46):
        x, y, l = rnd.uniform(cx - r, cx + r), rnd.uniform(9, 48), rnd.uniform(4, 16)
        grain.append((Y(F.curve([(x, y), (x + rnd.uniform(-.3, .3), y + l / 2), (x, y + l)], 6)), F.taper(.20, .04, .04)))
    sh.etch(ImageChops.multiply(m, sh.strokes(grain)), .5)
    sh.etch(ImageChops.multiply(m, sh.strokes(seams)), .9)
    im, c = fade(sh, (10, 4, 10), lambda y: .55 * F.step(24, 8, y))
    sh.put(ImageChops.multiply(m, im), c)
    q = []
    for y in (22.6, 42.0):                                      # straps with curled ends
        q += [(Y([(cx - 9.4, y), (cx + 9.4, y)]), 1.5)]
        for sg in (1, -1):
            q += curl([(cx + sg * 6.4, y), (cx + sg * 5.0, y - 1.0 * 1), (cx + sg * 4.2, y - 2.0)], 1.25, 1.2, .5, -sg)
            q += curl([(cx + sg * 6.4, y), (cx + sg * 5.0, y + 1.0), (cx + sg * 4.2, y + 2.0)], 1.25, 1.2, .5, sg)
    g = ImageChops.multiply(m, sh.strokes(q))
    sh.metal(g, GOLD, .28, 1.0, 156, 10, True, 251)
    sh.metal(sh.mask(*[_dot(cx + dx, y, .42, 12) for y in (22.6, 42.0) for dx in (-8.2, -2.8, 2.8, 8.2)]), GOLD, .2, 1.0, 206, 6, True, 252)
    ring = sh.strokes([(_dot(cx + 3.6, 32.6, 1.7) + _dot(cx + 3.6, 32.6, 1.7)[:1], .5)])
    sh.metal(ring, GOLD, .25, 1.0, 176, 6, True, 253)
    sh.metal(sh.strokes([(Y([(cx - r, 53), (cx - r, spring)] + [(cx + r * math.cos(math.pi + math.pi * i / 24), spring + r * math.sin(math.pi + math.pi * i / 24)) for i in range(25)] + [(cx + r, 53)]), .95)]), IVORY, .35, 1.0, 160, 8, True, 254)
    return sh


def steps():
    """x 221..256, y 52..96: a flight of steps, lit on the left"""
    Image, ImageChops, _, ImageFilter = _pil()
    sh = field(221, 52, 256, 96)
    _ground(sh, 260, level=28)
    tops = [52.4, 62.0, 69.2, 75.2, 80.6, 85.6, 90.4, 96.2]
    for k, (a, b) in enumerate(zip(tops, tops[1:])):
        t = (b - a) * .56
        block(sh, (219.0, a, 258, a + t), 261 + k, stops=LIGHT, level=150 - 7 * k, round_=.4, depth=.5, wear=.5)
        m = sh.mask(Y([(219, a + t), (258, a + t), (258, b), (219, b)]))
        solid(sh, m, STONE, 104 - 6 * k, .5, .35, .7, 271 + k)
        im = m.filter(ImageFilter.GaussianBlur(3))
        sh.put(ImageChops.multiply(m, sh.mask(Y([(219, a + t), (258, a + t), (258, a + t + .8), (219, a + t + .8)]))).point(lut(lambda i: i * .5)), (14, 9, 18))
        x = 228 + (k * 7) % 16
        sh.etch(sh.strokes([(Y([(x, a), (x, a + t)]), .22), (Y([(x + 13, a + t), (x + 13, b)]), .22)]), .5)
    g = Image.new('L', (sh.size[0], 1))
    g.putdata([int(255 * .62 * F.step(238, 257, 221 + (i + .5) / sh.dpu)) for i in range(sh.size[0])])
    sh.put(g.resize(sh.size), (18, 11, 24))
    return sh


def rosette():
    """x 221..256, y 96..128: a carved wheel of petals around a stone"""
    sh = field(221, 96, 256, 128)
    _ground(sh, 280, LIGHT, 128, .6)
    cx, cy = 236.9, 111.4
    ring = lambda a, b: sh.mask(_dot(cx, cy, b, 60), hole=[_dot(cx, cy, a, 60)])
    sh.shadow(sh.mask(_dot(cx, cy, 14.2, 60)), 1.0, .7)
    sh.metal(ring(11.6, 14.2), IVORY, .7, 1.0, 156, 10, True, 281)
    bed = sh.mask(_dot(cx, cy, 11.6, 60))
    solid(sh, bed, STONE, 62, 1.2, .5, .6, 282)
    leaves = []
    for k in range(8):
        a = math.pi * 2 * k / 8
        p = lambda r, t: (cx + r * math.cos(a) - t * math.sin(a), cy + r * math.sin(a) + t * math.cos(a))
        half = F.curve([p(3.2, 0), p(5.6, 1.9), p(8.2, 2.2), p(10.8, 0)], 12)
        leaves.append(Y(half + F.curve([p(10.8, 0), p(8.2, -2.2), p(5.6, -1.9), p(3.2, 0)], 12)))
    sh.metal(sh.mask(*leaves), LIGHT, .8, 1.0, 156, 10, True, 283)
    sh.etch(sh.strokes([(Y([(cx + 4.0 * math.cos(a), cy + 4.0 * math.sin(a)), (cx + 9.6 * math.cos(a), cy + 9.6 * math.sin(a))]), F.taper(.4, .3, .05)) for a in (math.pi * 2 * k / 8 for k in range(8))]), .6)
    sh.metal(sh.mask(*[_dot(cx + 9.6 * math.cos(a), cy + 9.6 * math.sin(a), .8, 12) for a in (math.pi * 2 * (k + .5) / 8 for k in range(8))]), GOLD, .3, 1.0, 178, 6, True, 284)
    sh.metal(ring(2.7, 4.0), GOLD, .4, 1.0, 160, 8, True, 285)
    core = sh.mask(_dot(cx, cy, 2.7, 24))
    sh.put(core, F.relief(core, 9, [(0, (16, 20, 60)), (120, (76, 112, 190)), (200, (170, 210, 250)), (255, (255, 255, 255))], 1.0, 130, 6, 286))
    sh.etch(sh.strokes([(_dot(cx, cy, 12.9, 60) + _dot(cx, cy, 12.9, 60)[:1], .24)]), .6)
    return sh


# --------------------------------------------------------------------------- the whole picture
def atlas(old, k=4):
    """the new picture, k times the size of the old one (RGBA); parts the buildings hardly show are the old ones enlarged"""
    Image, ImageChops, _, ImageFilter = _pil()
    old = old.convert('RGBA')
    big = old.resize((W * k, H * k), Image.BICUBIC)
    rgb = big.convert('RGB').filter(ImageFilter.UnsharpMask(k * .8, 90, 0))
    g = F.noise(rgb.size, 2.2, 5, 9).convert('RGB')
    rgb = ImageChops.add(rgb, g, 1, -128)
    out = rgb.convert('RGBA')
    out.putalpha(big.getchannel('A'))
    for sh in (small_stones(), wall_one(), wall_two(), slab(), bricks(), pale_tiles(), door(), steps(), rosette()):
        im = sh.image()
        size = (int((sh.x1 - sh.x0) * k), int((sh.y1 - sh.y0) * k))
        out.paste(im.resize(size, Image.LANCZOS), (int(sh.x0 * k), int(-sh.y1 * k)))
    return out


def ashlar(size=512, seed=300):
    """a repeating wall of dressed stone, 48 x 48 pixels of the old picture: six courses"""
    Image = _pil()[0]
    n = 48.0
    sh = F.Sheet(0, -n, n, 0, size * 2 / n, NIGHT)
    _ground(sh, seed, level=58)
    rnd = random.Random(seed)
    rows = [0, 8.0, 16.4, 24.0, 32.4, 40.0, 48.0]
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        cuts = [rnd.uniform(0, 9)]
        while cuts[-1] < n + 2:
            cuts.append(cuts[-1] + rnd.uniform(9.5, 16.5))
        while cuts[-1] > n:
            cuts.pop()
        if n + cuts[0] - cuts[-1] < 6.5:                        # no slivers where the picture meets itself
            cuts.pop()
        cuts.append(cuts[0] + n)
        for j, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            lv = 122 + rnd.randint(-10, 12)
            for o in ((0, -n) if x1 > n else (0,)):
                block(sh, (x0 + o + .28, a + .28, x1 + o - .28, b - .28), seed + 20 * k + j + 1, level=lv, round_=.8, depth=.6, wear=.2)
    return sh.image().convert('RGB').resize((size, size), Image.LANCZOS)
