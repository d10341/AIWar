"""The pictures of the Highborne buildings (hb_halls.py), in the style of Zin-Azshari and Suramar: ivory marble, pale gold,
domes of blue and violet scales with gold tracery, windows of coloured glass with the light of the Well behind them, lotus
petals, crescents, the eye of the queen, wisteria. Everything is drawn from plain shapes with Pillow, so a rebuild gives the
same pictures.

pictures() -> {archive path: (RGBA image, mask of the used pixels)}; page(name) draws one of them."""
import math
import random

import forge as F
import hb_energy as HE
import hb_walls as HW
import texatlas as TA
from hb_construct import GLYPHS
from hb_warden import _scroll

DIR = 'war3mapImported\\Highborne\\'
TRIM = DIR + 'HallTrim.blp'             # strips that repeat sideways: dome, windows, columns, friezes ... (clear = team colour)
TRIM_G = DIR + 'HallTrimGlow.blp'       # what of them shines by itself (added), half as large
WORK = DIR + 'HallWork.blp'             # single pieces: doors, banners, floor, emblems, wares (clear = team colour)
WORK_G = DIR + 'HallWorkGlow.blp'
STONE = DIR + 'HallStone.blp'           # marble masonry, repeats both ways
ROOF = DIR + 'HallRoof.blp'             # roof tiles, repeat both ways
LEAF = DIR + 'HallLeaf.blp'             # wisteria, vines, cypresses, blossoms (cut out)
WATER = DIR + 'HallWater.blp'           # the water of the Well, repeats both ways
GEM = DIR + 'HallGem.blp'               # facets: violet in the upper half, blue in the lower
LIGHT = DIR + 'HallLight.blp'           # halo, beam, star (added)

MARBLE = [(0, (42, 28, 44)), (55, (108, 86, 104)), (100, (162, 141, 150)), (140, (206, 189, 188)), (180, (234, 222, 214)), (215, (250, 242, 233)), (255, (255, 254, 250))]
DUSKY = [(0, (24, 16, 32)), (55, (72, 58, 84)), (100, (116, 100, 126)), (140, (158, 141, 162)), (180, (197, 182, 196)), (215, (228, 216, 224)), (255, (250, 243, 248))]
GOLD = [(0, (30, 14, 10)), (60, (98, 58, 28)), (110, (162, 111, 54)), (155, (216, 168, 90)), (195, (247, 213, 140)), (230, (255, 239, 188)), (255, (255, 252, 232))]
INDIGO = [(0, (9, 7, 30)), (50, (31, 24, 84)), (100, (58, 47, 142)), (145, (93, 78, 196)), (190, (143, 129, 236)), (230, (204, 196, 254)), (255, (245, 243, 255))]
AZURE = [(0, (6, 10, 32)), (50, (20, 36, 92)), (100, (36, 72, 156)), (145, (62, 116, 206)), (190, (120, 170, 240)), (230, (198, 222, 254)), (255, (244, 250, 255))]
TEAL = [(0, (3, 14, 28)), (60, (10, 58, 86)), (110, (22, 108, 140)), (160, (58, 170, 192)), (210, (150, 228, 232)), (255, (238, 255, 255))]
PLUM = [(0, (12, 4, 24)), (60, (42, 18, 74)), (110, (82, 38, 130)), (160, (132, 76, 190)), (210, (192, 146, 236)), (255, (246, 230, 255))]
CLOTH = [(0, (0, 0, 0)), (110, (74, 74, 82)), (190, (156, 156, 166)), (255, (250, 250, 255))]
NIGHT = (22, 14, 34)

SIZE = 1024
# region: (page, x, y, width, height) in pixels from the upper left corner; strips are as wide as the page and repeat sideways
REG = {
    'gore': (0, 0, 0, 1024, 192),       # eight gores of a dome, 128 each: the top is their tip
    'bay': (0, 0, 192, 1024, 224),      # eight bays of a wall with a window, 128 each
    'shaft': (0, 0, 416, 1024, 128),    # a fluted column: 32 flutes
    'frieze': (0, 0, 544, 1024, 64),
    'lotus': (0, 0, 608, 1024, 72),     # petals that stand upwards
    'steps': (0, 0, 680, 1024, 64),     # tread (top 42) and riser
    'gold': (0, 0, 744, 1024, 48),      # a bar's profile, there (and back)
    'rib': (0, 0, 792, 1024, 80),       # a swept rib, there (and back): gold spine, ivory flank, burning signs inside
    'awning': (0, 0, 872, 1024, 88),    # striped cloth, its hem below
    'panel': (0, 0, 960, 1024, 64),     # enamel in team colour between gold frames
    'door': (1, 0, 0, 232, 320),
    'banner': (1, 232, 0, 168, 336),
    'carpet': (1, 400, 0, 112, 224),
    'emblem': (1, 400, 224, 112, 112),  # the eye of the queen in the crescent
    'floor': (1, 512, 0, 512, 512),     # a quarter of a round floor, its middle at the lower left corner
    'rose': (1, 0, 336, 176, 176),
    'window': (1, 176, 336, 96, 176),
    'alabaster': (1, 272, 336, 88, 88), # how a turned surface looks: the middle faces the eye
    'gilt': (1, 360, 336, 88, 88),
    'steel': (1, 272, 424, 88, 88),
    'moon': (1, 360, 424, 88, 88),
    'amber': (1, 448, 336, 64, 64),     # the glass of a lamp
    'violet': (1, 448, 400, 64, 64),
    'bark': (1, 448, 464, 64, 48),
    'books': (1, 0, 512, 256, 128),
    'wares': (1, 0, 640, 256, 128),
    'wood': (1, 256, 512, 256, 128),
    'log': (1, 256, 640, 128, 128),
    'target': (1, 384, 640, 128, 128),
    'pediment': (1, 0, 768, 512, 256),
    'rug': (1, 512, 512, 160, 256),
    'shield': (1, 672, 512, 128, 160),
    'fire': (1, 672, 672, 128, 96),     # what burns in the mouth of a kiln
    'blade': (1, 800, 512, 96, 256),
    'scroll': (1, 896, 512, 128, 128),
    'mosaic': (1, 896, 640, 128, 128),
    'globe': (1, 512, 768, 512, 256),   # the map of the stars around a globe
    'strand': (2, 0, 0, 128, 256),      # wisteria that hangs
    'vine': (2, 128, 0, 128, 256),
    'bloom': (2, 256, 0, 256, 256),     # a mass of blossoms (whole)
    'cypress': (2, 0, 256, 128, 256),
    'bush': (2, 128, 256, 128, 128),
    'lily': (2, 128, 384, 128, 128),
    'spray': (2, 256, 256, 256, 256),   # a branch with blossoms (cut out)
}
WIDE = {0: 1024, 1: 1024, 2: 512}


def uv(name, u, v, edge=1.2):
    """place in a page: u, v in 0..1 of the region, v downwards; strips take any u"""
    p, x, y, w, h = REG[name]
    s = float(WIDE[p])
    if w == s:
        return (u, (y + edge + (h - 2 * edge) * v) / s)
    return ((x + edge + (w - 2 * edge) * u) / s, (y + edge + (h - 2 * edge) * v) / s)


def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


def lut(fn):
    return [max(0, min(255, int(fn(i)))) for i in range(256)]


def smooth(a, b, x):
    x = min(1.0, max(0.0, (x - a) / float(b - a)))
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------- a picture in the making
class Cell(object):
    """w x h pixels of a page, x to the right, y upwards from its lower left corner, drawn `fine` times larger; wrap: its
    pattern meets itself at the sides, everything drawn near one side appears at the other"""

    def __init__(self, w, h, base=NIGHT, fine=4, wrap=False, margin=48):
        Image = _pil()[0]
        self.w, self.h, self.fine, self.wrap, self.m = w, h, fine, wrap, margin if wrap else 0
        self.sh = F.Sheet(-self.m, 0, w + self.m, h, fine, base)
        self.light = Image.new('RGB', self.sh.size, (0, 0, 0))

    # ---- shapes
    def near(self, p):
        if not self.wrap:
            return [p]
        x0, x1 = min(q[0] for q in p), max(q[0] for q in p)
        return [[(x + o, y) for x, y in p] for o in (-self.w, 0, self.w) if x1 + o > -self.m - 4 and x0 + o < self.w + self.m + 4]

    def mask(self, *polys, **kw):
        return self.sh.mask(*[q for p in polys for q in self.near(p)], hole=[q for p in kw.get('hole', ()) for q in self.near(p)])

    def lines(self, *lines):
        return self.sh.strokes([(q, w) for p, w in lines for q in self.near(p)])

    def rect(self, x0, y0, x1, y1):
        return self.sh.mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def all(self):
        return _pil()[0].new('L', self.sh.size, 255)

    def dots(self, places, r, n=20):
        return self.mask(*[[(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for x, y in places])

    # ---- matter
    def stone(self, m, stops=MARBLE, level=172, depth=2.0, gain=1.0, rough=.7, seed=1, shadow=0.0):
        if shadow:
            self.sh.shadow(m, shadow, .75)
        HW.solid(self.sh, m, stops, level, depth, gain, rough, seed)
        self.dark(m)

    def gold(self, m, seed=1, depth=1.4, level=158, shadow=2.4, gain=1.1):
        if shadow:
            self.sh.shadow(m, shadow, .75)
        self.sh.metal(m, GOLD, depth, gain, level, 7, False, seed)
        self.sh.sheen(m, 58, 7.0, .16, seed + 3)
        self.dark(m)

    def enamel(self, m, stops=PLUM, level=92, seed=1, depth=3.0):
        HW.solid(self.sh, m, stops, level, depth, .55, .55, seed)
        self.dark(m)

    def team(self, m, seed=1, keep=.16, level=116, spread=20):
        """cloth or enamel in the player's colour"""
        self.sh.put(m, F.relief(m, 3.0 * self.fine, CLOTH, .5, level, spread, seed))
        self.sh.clear(m, keep)
        self.dark(m)

    def thread(self, m, colour=(247, 226, 172), k=.85):
        """a pattern sewn or inlaid into team colour"""
        q = m.point(lut(lambda i: i * k))
        self.sh.put(q, colour)
        self.sh.solid(q)

    def dark(self, m):
        self.light.paste((0, 0, 0), (0, 0), m)

    # ---- light
    def burn(self, m, size, colour=(150, 60, 255), hot=(240, 214, 255), k=1.0):
        """light in the shape of m with a glow around it"""
        Image, ImageChops, _, ImageFilter = _pil()
        soft = m.filter(ImageFilter.GaussianBlur(size * self.fine)).point(lut(lambda i: i * 1.7 * k))
        thin = m.filter(ImageFilter.GaussianBlur(max(.5, size * .14 * self.fine)))
        c = Image.new('RGB', self.sh.size)
        c.paste(colour, (0, 0), soft)
        c.paste(hot, (0, 0), thin)
        self.light = ImageChops.lighter(self.light, c)
        self.sh.solid(soft)
        self.sh.put(soft.point(lut(lambda i: i * .75)), tuple(int(x * .8) for x in colour))
        self.sh.put(thin, hot)

    def glass(self, m, picture, k=.75):
        """a picture (RGB, any size) that shines through m"""
        Image, ImageChops, _, _ = _pil()
        q = picture.resize(self.sh.size, Image.BICUBIC)
        self.sh.solid(m)
        self.sh.put(m, q)
        l = Image.new('RGB', self.sh.size)
        l.paste(q.point(lut(lambda i: i * k) * 3), (0, 0), m)
        self.dark(m)
        self.light = ImageChops.lighter(self.light, l)

    def tint(self, share, colour, m=None):
        """a colour laid over it: share(x, y) -> 0..1, asked on a coarse grid"""
        Image, ImageChops, _, _ = _pil()
        w, h = max(2, int((self.w + 2 * self.m) / 4)), max(2, int(self.h / 4))
        im = Image.new('L', (w, h))
        im.putdata([int(255 * max(0.0, min(1.0, share(-self.m + (i + .5) * (self.w + 2.0 * self.m) / w, self.h * (1 - (j + .5) / h))))) for j in range(h) for i in range(w)])
        im = im.resize(self.sh.size, Image.BICUBIC)
        self.sh.put(ImageChops.multiply(im, m) if m else im, colour)

    # ---- the result
    def done(self, times=1):
        """(RGBA picture, light) in the pixels of the page; times: repeated sideways"""
        Image = _pil()[0]
        im, li = self.sh.image(), self.light
        f = self.fine
        if self.m:
            box = (self.m * f, 0, (self.m + self.w) * f, self.h * f)
            im, li = im.crop(box), li.crop(box)
        im, li = im.resize((self.w, self.h), Image.LANCZOS), li.resize((self.w // 2, self.h // 2), Image.BOX)
        if times > 1:
            a, b = Image.new('RGBA', (self.w * times, self.h)), Image.new('RGB', (self.w // 2 * times, self.h // 2))
            for i in range(times):
                a.paste(im, (i * self.w, 0))
                b.paste(li, (i * self.w // 2, 0))
            im, li = a, b
        return im, li


def grained(im, seed, k=.10):
    """slow light and dark over a whole strip, so that its repeated pieces are not the same everywhere"""
    Image, ImageChops, _, _ = _pil()
    w, h = im.size
    n = Image.new('L', (w // 4, max(2, h // 4)))
    q = HE.tile_noise(w // 4, max(2, h // 4), 24, 3, seed)
    n.putdata([int(255 * max(0, min(1, 1 - k + 2 * k * (v - .5)))) for r in q for v in r])
    n = n.resize((w, h), Image.BICUBIC)
    rgb = ImageChops.multiply(im.convert('RGB'), Image.merge('RGB', (n, n, n)))
    rgb.putalpha(im.getchannel('A'))
    return rgb


def mirror(pts, m=0.0):
    return [(2 * m - x, y) for x, y in pts]


def ogee(cx, w, y0, spring, tip, n=26):
    """the outline of a pointed arch from its lower left corner over the tip to the lower right one"""
    h = tip - spring
    half = F.curve([(cx - w, spring), (cx - w * 1.02, spring + h * .22), (cx - w * .88, spring + h * .46), (cx - w * .56, spring + h * .67), (cx - w * .24, spring + h * .82), (cx - w * .07, spring + h * .93), (cx, tip)], n)
    return [(cx - w, y0)] + half + [(2 * cx - x, y) for x, y in half[-2::-1]] + [(cx + w, y0)]


def inside(pts, cx, w, y0, tip, d):
    """the same arch, d pixels further in on all sides"""
    k, cy = (w - d) / float(w), y0 + d
    return [(cx + (x - cx) * k, cy + (y - y0) * (tip - 1.7 * d - cy) / (tip - y0)) for x, y in pts]


def star(cx, cy, r, n=4, inner=.26, turn=90.0, tall=1.0):
    return [(cx + (r if i % 2 == 0 else r * inner) * math.cos(math.radians(turn + 180.0 * i / n)), cy + tall * (r if i % 2 == 0 else r * inner) * math.sin(math.radians(turn + 180.0 * i / n))) for i in range(2 * n)]


def lozenge(cx, cy, a, b):
    return [(cx - a, cy), (cx, cy + b), (cx + a, cy), (cx, cy - b)]


def ringed(cx, cy, r, n=64):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def jewel(c, cx, cy, a, b, colour='blue', seed=1):
    """a cut stone in a gold setting"""
    c.gold(c.mask(lozenge(cx, cy, a * 1.32, b * 1.26)), seed, 1.0, 160, 1.6)
    q = lozenge(cx, cy, a, b)
    cols = {'blue': ((196, 238, 255), (112, 188, 244), (40, 96, 190), (74, 142, 226)), 'violet': ((240, 206, 255), (200, 130, 252), (96, 32, 178), (150, 70, 226))}[colour]
    for i in range(4):
        c.sh.put(c.mask([(cx, cy), q[i], q[(i + 1) % 4]]), cols[i])
    c.sh.put(c.mask(lozenge(cx, cy, a * .42, b * .42)), cols[1])
    c.sh.put(c.mask(lozenge(cx - a * .12, cy + b * .12, a * .20, b * .20)), (255, 255, 255))
    m = c.mask(q)
    c.light.paste(tuple(int(v * .30) for v in cols[1]), (0, 0), m)


def signs(c, places, size, seed=0, colour=(140, 60, 250), hot=(236, 206, 255), wide=.26, k=1.0):
    """burning signs of the old script at [(x, y)]"""
    q = []
    for i, (x, y) in enumerate(places):
        for l in GLYPHS[(i + seed) % len(GLYPHS)]:
            q.append(([(x + a * size * .8, y + b * size) for a, b in l], size * wide))
    c.burn(c.lines(*q), size * .42, colour, hot, k)


# --------------------------------------------------------------------------- the strips
def gore():
    """a gore of a dome: scales of blue and violet between gold ribs, a pointed field with a moon at its foot"""
    c = Cell(128, 192, (14, 9, 40), 4, True)
    rnd = random.Random(1)
    y, h, rows = -6.0, 17.5, []
    while y < 196:
        rows.append((y, h))
        y += h * .80
        h = max(9.0, h * .965)
    n = 6
    w = 128.0 / n
    for j, (y, h) in enumerate(rows):                           # from the foot upwards: every row lies over the one below
        kinds = [[], [], []]
        for i in range(n):
            x = w * (i + (.5 if j % 2 else 0) + .25)
            r = w * .5 - .45
            low = F.curve([(x - r, y + h * .62), (x - r * .92, y + h * .34), (x - r * .55, y + h * .10), (x, y - h * .02)], 10)
            kinds[rnd.randrange(3)].append([(x - r, y + h * 1.5)] + low + [(2 * x - a, b) for a, b in low[-2::-1]] + [(x + r, y + h * 1.5)])
        for k, polys in enumerate(kinds):
            if polys:
                m = c.mask(*polys)
                c.sh.shadow(m, 2.0, .62, 0, -1.2)
                HW.solid(c.sh, m, (INDIGO, AZURE, PLUM)[k], (142, 138, 122)[k] + 4 * rnd.randint(-2, 2), 1.9, 1.15, .5, 7 * j + k)
        lip = []
        for polys in kinds:                                     # their lower rims catch the light
            for p in polys:
                lip.append((p[1:-1], F.taper(1.3, .3, .3)))
        c.sh.put(c.lines(*lip).point(lut(lambda i: i * .42)), (196, 186, 255))
    c.tint(lambda x, y: .30 * (1 - smooth(0, 50, y)) + .10 * smooth(150, 192, y), (16, 10, 52))
    c.tint(lambda x, y: .34 * math.exp(-((y - 104) / 46.0) ** 2) * math.exp(-((x - 64) / 40.0) ** 2), (190, 184, 255))
    # the pointed field at its foot
    f = ogee(64, 45, -4, 30, 84)
    m = c.mask(f)
    c.sh.shadow(m, 4, .7)
    c.enamel(m, TEAL, 126, 3, 4.0)
    c.tint(lambda x, y: .55 * smooth(40, 0, y), (6, 10, 44), m)
    q = []
    for s in (1, -1):
        X = lambda d: 64 + s * d
        q += _scroll([(64, 6), (X(10), 10), (X(18), 20)], 7.5, 1.4, 2.2, s) + _scroll([(X(20), 4), (X(30), 10), (X(33), 20)], 5.0, 1.3, 1.9, s)
        q += _scroll([(64, 34), (X(7), 38), (X(12), 46)], 4.6, 1.3, 1.7, s)
    a = _pil()[1].multiply(c.lines(*q), m)
    c.gold(a, 5, .9, 176, 1.2)
    c.gold(c.mask(F.moon(64, 33, 9.5, 110, 4.2, 90, 40)), 6, 1.2, 186, 1.5)
    c.gold(c.mask(star(64, 36.5, 5.2)), 7, .8, 206, 0)
    c.gold(c.lines((f, 3.6)), 8, 1.4, 168, 3.0)
    # the spine over it
    c.gold(c.lines(([(64, 82), (64, 118)], F.taper(2.8, 2.6, .6)), *(_scroll([(64, 88), (68, 96), (74, 100)], 4.0, 1.3, 1.7, -1) + _scroll([(64, 88), (60, 96), (54, 100)], 4.0, 1.3, 1.7, 1))), 9, .9, 170, 2.0)
    jewel(c, 64, 126, 5.4, 9.5, 'blue', 10)
    c.gold(c.lines(([(0, -4), (0, 196)], 8.0)), 11, 2.4, 150, 4.0)
    c.sh.etch(c.lines(([(-2.2, -4), (-2.2, 196)], .8), ([(2.2, -4), (2.2, 196)], .8)), .55)
    c.gold(c.rect(-60, -2, 200, 4.5), 12, 1.6, 150, 3.0)
    return c


def _glass(w, h, seed, cool=.5):
    """light behind coloured glass: white and blue near the middle, violet and rose towards the rim"""
    Image = _pil()[0]
    n = HE.tile_noise(w, h, 5, 7, seed)
    im = Image.new('RGB', (w, h))
    d = []
    for j in range(h):
        for i in range(w):
            u, v = (i + .5) / w * 2 - 1, (j + .5) / h * 2 - 1
            r = math.hypot(u, v * .92)
            t = max(0.0, min(1.0, 1.10 - r * .86 + .42 * (n[j][i] - .5)))
            a, b = ((58, 20, 132), (134, 78, 236)) if t < .45 else ((134, 78, 236), (126, 200, 255)) if t < .75 else ((126, 200, 255), (246, 252, 255))
            f = t / .45 if t < .45 else (t - .45) / .30 if t < .75 else (t - .75) / .25
            d.append(tuple(int(x + (y - x) * f) for x, y in zip(a, b)))
    im.putdata(d)
    return im


def bay():
    """a wall's bay: two half pillars, a pointed window with the light of the Well behind it, carving above and below"""
    _, ImageChops, _, _ = _pil()
    c = Cell(128, 224, NIGHT, 4, True)
    c.stone(c.all(), MARBLE, 166, 2.0, 0, .8, 21)
    rnd = random.Random(2)
    q = []
    for k, y in enumerate(range(28, 224, 28)):                  # the joints of the stones
        q.append(([(-60, y), (190, y)], 1.0))
        for x in ((30, 96) if k % 2 else (52, 80, 118)):
            q.append(([(x, y - 28), (x, y)], 1.0))
    c.sh.etch(c.lines(*q), .42)
    c.tint(lambda x, y: .34 * smooth(150, 215, y) + .24 * smooth(26, 0, y), (62, 40, 84))
    # carving over the arch
    q = []
    for s in (1, -1):
        X = lambda d: 64 + s * d
        q += _scroll([(X(47), 128), (X(44), 150), (X(36), 168)], 8.5, 1.5, 3.0, s) + _scroll([(X(44), 150), (X(47), 166), (X(42), 180)], 6.4, 1.4, 2.6, s)
        q += _scroll([(X(26), 176), (X(20), 186), (X(12), 192)], 4.8, 1.3, 2.2, -s)
    a = c.lines(*q)
    c.stone(a, MARBLE, 196, 1.2, 1.1, .4, 22, 2.0)
    # the arch
    o = ogee(64, 45, 34, 104, 192)
    m = c.mask(o)
    c.stone(m, MARBLE, 200, 2.6, 1.0, .5, 23, 5.0)
    i1 = inside(o, 64, 45, 34, 192, 6)
    c.sh.put(c.mask(i1), (40, 26, 58))
    c.dark(c.mask(i1))
    i2 = inside(o, 64, 45, 34, 192, 9)
    g = c.mask(i2)
    pic = _pil()[0].new('RGB', (44, 56))
    pic.paste(_glass(28, 44, 5), (8, 8))
    pic.paste(_glass(28, 44, 5).resize((44, 56)), (0, 0))
    big = _pil()[0].new('RGB', (c.w + 2 * c.m, c.h))
    gl = _glass(76, 156, 5).convert('RGB')
    for x in (-128, 0, 128):
        big.paste(gl, (c.m + 26 + x, c.h - 190))
    c.glass(g, big, .62)
    # its leads and tracery
    q = [([(64, 40), (64, 184)], 2.6), (ringed(64, 128, 17), 2.8), (F.curve([(28, 92), (44, 100), (64, 118)], 12), 2.4), (F.curve([(100, 92), (84, 100), (64, 118)], 12), 2.4),
         ([(28, 66), (100, 66)], 2.0), (F.curve([(28, 66), (40, 84), (46, 100)], 10), 1.8), (F.curve([(100, 66), (88, 84), (82, 100)], 10), 1.8)]
    q += [(F.curve([(64 - s * 0, 42), (64 - s * 13, 54), (64 - s * 0, 66)], 10), 1.8) for s in (1, -1)]
    a = ImageChops.multiply(c.lines(*q), g)
    c.gold(a, 24, .8, 150, 1.0)
    c.gold(c.mask(F.moon(64, 128, 11.5, 110, 5.0, 90, 40)), 25, 1.2, 190, 1.4)
    c.gold(c.lines((i1, 3.4)), 26, 1.4, 164, 2.2)
    # sill, and the field below it
    c.stone(c.mask([(12, 26), (116, 26), (116, 36), (12, 36)]), MARBLE, 206, 2.0, 1.0, .4, 27, 3.0)
    c.gold(c.rect(-60, 22.6, 200, 26.4), 28, 1.2, 156, 2.0)
    q = []
    for s in (1, -1):
        X = lambda d: 64 + s * d
        q += _scroll([(X(8), 11), (X(20), 8), (X(32), 10)], 5.0, 1.4, 2.0, -s) + _scroll([(X(30), 14), (X(40), 16), (X(47), 13)], 3.8, 1.3, 1.7, s)
    c.stone(c.lines(*q), MARBLE, 200, 1.0, 1.1, .3, 29, 1.6)
    jewel(c, 64, 12, 6.0, 7.0, 'blue', 30)
    # pillars at the sides, their gold lines
    c.stone(c.rect(-10, 0, 10, 224), MARBLE, 200, 3.2, 1.0, .5, 31, 5.0)
    c.stone(c.rect(118, 0, 138, 224), MARBLE, 200, 3.2, 1.0, .5, 31, 5.0)
    c.sh.etch(c.lines(([(-4, 30), (-4, 196)], 1.6), ([(4, 30), (4, 196)], 1.6)), .5)
    c.gold(c.lines(([(-10.5, 0), (-10.5, 224)], 1.9), ([(10.5, 0), (10.5, 224)], 1.9)), 32, .8, 158, 1.6)
    for y in (24, 200):
        c.gold(c.mask([(-13, y - 4), (13, y - 4), (13, y + 4), (-13, y + 4)]), 33, 1.6, 164, 2.4)
    c.gold(c.mask(star(0, 112, 6.5, 4, .3, 90, 2.1)), 34, 1.0, 176, 1.6)
    # the moulding on top
    c.gold(c.rect(-60, 209, 200, 226), 35, 2.8, 154, 4.0)
    c.sh.etch(c.lines(([(-60, 213.5), (200, 213.5)], 1.1)), .6)
    c.gold(c.dots([(8 * k + 4, 218.4) for k in range(16)], 2.5), 36, 1.0, 196, 1.2)
    return c


def shaft():
    """a fluted column, unrolled"""
    c = Cell(64, 128, NIGHT, 4, True)
    c.stone(c.all(), MARBLE, 190, 2.0, 0, .5, 41)
    q = []
    for x in (16, 48):
        q.append([(x - 10, 24), (x - 10, 104)] + [(x + 10 * math.cos(math.radians(180 - 15 * i)), 104 + 9 * math.sin(math.radians(15 * i))) for i in range(1, 12)] + [(x + 10, 104), (x + 10, 24)] + [(x + 10 * math.cos(math.radians(-15 * i)), 24 - 9 * math.sin(math.radians(15 * i))) for i in range(1, 12)])
    m = c.mask(*q)
    c.stone(m, MARBLE, 150, 3.2, -1.1, .4, 42)
    c.tint(lambda x, y: .40 * max(0.0, math.cos(2 * math.pi * (x - 11) / 32.0)) ** 2, (84, 62, 104), m)
    for y0, y1, s in ((-2, 9, 43), (116, 130, 44)):
        c.gold(c.rect(-60, y0, 200, y1), s, 2.4, 156, 3.0)
    c.sh.etch(c.lines(([(-60, 5.6), (200, 5.6)], .9), ([(-60, 119.6), (200, 119.6)], .9)), .6)
    c.gold(c.lines(([(0, 14), (0, 112)], 1.7), ([(32, 14), (32, 112)], 1.7)), 45, .7, 166, .8)
    return c


def frieze():
    """a carved band: tendrils of ivory over plum, stones, gold above and below"""
    c = Cell(128, 64, NIGHT, 5, True)
    c.enamel(c.all(), PLUM, 74, 51)
    q = []
    for k in range(2):
        x = 64.0 * k
        for s in (1, -1):
            q += _scroll([(x + 32 - s * 26, 32), (x + 32 - s * 14, 32 + 15 * s), (x + 32 + s * 4, 32 + 13 * s)], 8.6, 1.5, 4.0, -1 if s > 0 else -1)
            q += _scroll([(x + 32 - s * 14, 32 + 14 * s), (x + 32 - s * 20, 32 + 19 * s), (x + 32 - s * 27, 32 + 17 * s)], 4.0, 1.2, 2.6, 1)
    a = c.lines(*q)
    c.stone(a, MARBLE, 194, 1.6, 1.15, .4, 52, 2.4)
    for k in range(2):
        jewel(c, 64.0 * k, 32, 7.0, 14.0, 'blue', 53 + k)
    for y0, y1 in ((-2, 8.5), (55.5, 66)):
        c.gold(c.rect(-60, y0, 200, y1), 56, 2.0, 158, 3.0)
    c.sh.etch(c.lines(([(-60, 6.0), (200, 6.0)], .9), ([(-60, 58.0), (200, 58.0)], .9)), .6)
    return c


def lotus():
    """two rows of petals that stand upwards, ivory with a blush, rimmed with gold"""
    c = Cell(128, 72, NIGHT, 5, True)
    c.enamel(c.all(), PLUM, 66, 61)
    for back in (1, 0):
        q = []
        for k in range(4):
            x = 32.0 * k + (16.0 if back else 0)
            t = 70.0 if back else 62.0
            l = F.curve([(x - 11, -3), (x - 15.4, 18), (x - 12.4, 42), (x - 4.6, t - 9), (x, t)], 16)
            q.append(l + [(2 * x - a, b) for a, b in l[-2::-1]])
        m = c.mask(*q)
        c.stone(m, MARBLE, 150 if back else 184, 3.4, 1.0, .4, 62 + back, 3.4)
        c.tint(lambda x, y: .44 * smooth(16, 62, y), (188, 122, 196), m)
        c.tint(lambda x, y: .40 * smooth(20, 0, y), (70, 48, 96), m)
        v = []
        for k in range(4):
            x = 32.0 * k + (16.0 if back else 0)
            for o in (-7.5, -3.6, 0, 3.6, 7.5):
                v.append((F.curve([(x + o * .7, 2), (x + o, 26), (x + o * .35, 52)], 10), F.taper(.9, .6, .1)))
        c.sh.etch(_pil()[1].multiply(c.lines(*v), m), .34)
        c.gold(c.lines(*[(p, 2.0) for p in q]), 64 + back, .8, 168, 1.2)
    c.gold(c.rect(-60, -2, 200, 5.5), 66, 1.6, 156, 2.4)
    return c


def steps():
    """a tread of pale slabs with a gold line near its edge (top 42), a riser with inlaid stars"""
    c = Cell(256, 64, NIGHT, 4, True)
    c.stone(c.all(), DUSKY, 60, 2, 0, .8, 71)
    for k in range(4):
        c.stone(c.mask([(64 * k + 1.0, 27), (64 * k + 63.0, 27), (64 * k + 63.0, 66), (64 * k + 1.0, 66)]), MARBLE, 176 + (k * 5 % 3 - 1) * 6, 2.0, .8, .8, 72 + k)
    c.stone(c.rect(-60, 22.5, 400, 29), MARBLE, 212, 2.0, 1.0, .4, 76, 2.0)
    c.gold(c.rect(-60, 32.0, 400, 35.6), 77, 1.0, 156, .8)
    c.stone(c.rect(-60, -2, 400, 21.0), DUSKY, 138, 1.6, .9, .7, 78)
    c.tint(lambda x, y: .60 * smooth(12, 22, y) if y < 23 else 0, (28, 16, 44))
    q = [star(32 * k + 16, 10, 5.0, 4, .32, 90, 1.25) for k in range(8)]
    c.gold(c.mask(*q), 79, .9, 168, 1.4)
    r = []
    for k in range(8):
        for s in (1, -1):
            r += _scroll([(32 * k + 16 + s * 6, 9), (32 * k + 16 + s * 10, 7), (32 * k + 16 + s * 13, 9)], 2.4, 1.2, 1.2, s)
    c.stone(c.lines(*r), MARBLE, 200, .8, 1.0, .3, 80, .8)
    return c


def goldbar():
    """the profile of a bar, there: a bright crest, a hollow with beads, the shaded flank"""
    c = Cell(64, 48, (40, 22, 14), 5, True)
    look = [(0, 92), (6, 118), (12, 150), (17, 190), (21, 232), (25, 246), (29, 214), (33, 150), (36, 96), (38, 140), (43, 200), (48, 224)]
    Image = _pil()[0]
    w, h = c.sh.size
    col = Image.new('L', (1, h))
    d = []
    for j in range(h):
        y = 48 * (1 - (j + .5) / h)
        for (a, u), (b, v) in zip(look, look[1:]):
            if a <= y <= b:
                k = u + (v - u) * (y - a) / float(b - a)
        d.append(int(k))
    col.putdata(d)
    lum = col.resize((w, h))
    n = F.noise((w, h), 26, 81, 9)
    n2 = F.noise((w, h), 5, 82, 7)
    lum = TA.to_l(TA.calc(lambda q: q['a'] + q['b'] + q['c'] - 256.0, a=lum.convert('F'), b=n.convert('F'), c=n2.convert('F')))
    c.sh.rgb = TA.ramp(lum, GOLD)
    q = []
    for k in range(4):
        x = 16.0 * k
        q.append((F.curve([(x, 4), (x + 5, 9), (x + 3.4, 15)], 8), F.taper(1.4, .3, .2)))
        q.append((F.curve([(x + 11, 4), (x + 6, 9), (x + 7.6, 15)], 8), F.taper(1.4, .3, .2)))
    c.sh.etch(c.lines(*q), .55)
    c.gold(c.dots([(8.0 * k + 4, 35.6) for k in range(8)], 2.6), 83, 1.0, 200, 1.2)
    return c


def rib():
    """a swept rib, there: its gold spine (top), an ivory flank with inlays in team colour, enamel with burning signs inside"""
    _, ImageChops, _, _ = _pil()
    c = Cell(256, 80, NIGHT, 4, True)
    c.stone(c.all(), MARBLE, 182, 2.0, 0, .6, 91)
    c.tint(lambda x, y: .34 * smooth(34, 22, y) + .20 * smooth(56, 66, y), (70, 48, 98))
    # inlays
    cells = [[(x - 25, 43), (x - 8, 52.5), (x + 6, 53.5), (x + 25, 43), (x + 6, 32.5), (x - 8, 33.5)] for x in (32, 96, 160, 224)]
    cells = [F.curve(p, 40, True) for p in cells]
    m = c.mask(*cells)
    c.sh.shadow(m, 2.4, .7)
    c.team(m, 92, .18, 120, 20)
    q = []
    for x in (32, 96, 160, 224):
        for s in (1, -1):
            q += _scroll([(x - 12, 43 + .4 * s), (x - 3, 43 + 4.5 * s), (x + 4, 43 + 5.5 * s)], 3.0, 1.3, 1.6, -s)
        q.append(([(x - 19, 43), (x + 20, 43)], F.taper(1.5, .3, .3)))
    c.thread(ImageChops.multiply(m, c.lines(*q)))
    c.gold(c.lines(*[(p + p[:1], 2.4) for p in cells]), 93, .9, 164, 1.4)
    for k in range(4):
        jewel(c, 64.0 * k, 43, 5.0, 8.6, 'violet', 94)
    # spine and edges
    c.gold(c.rect(-60, 64, 400, 82), 95, 3.2, 158, 3.0)
    c.sh.etch(c.lines(*[(F.curve([(8.0 * k, 82), (8.0 * k + 4.5, 73), (8.0 * k + 2, 66)], 8), 1.1) for k in range(32)]), .6)
    c.gold(c.rect(-60, 20.5, 400, 26), 96, 1.5, 160, 2.0)
    c.enamel(c.rect(-60, -2, 400, 20), PLUM, 70, 97)
    signs(c, [(16.0 * k + 8, 9.6) for k in range(16)], 5.6, 2, k=.9)
    c.gold(c.rect(-60, -2, 400, 1.6), 98, .8, 150, 0)
    return c


def awning():
    """striped cloth: team colour and ivory by turns, seams of gold, a fringe at the hem"""
    c = Cell(128, 88, NIGHT, 4, True)
    im = F.relief(c.all(), 6, CLOTH, 0, 124, 24, 101)
    c.sh.put(c.all(), im)
    a = c.mask(*[[(64 * k + 2, -2), (64 * k + 30, -2), (64 * k + 30, 90), (64 * k + 2, 90)] for k in range(2)])
    c.sh.clear(a, .16)
    b = c.mask(*[[(64 * k + 34, -2), (64 * k + 62, -2), (64 * k + 62, 90), (64 * k + 34, 90)] for k in range(2)])
    HW.solid(c.sh, b, MARBLE, 186, 2.0, .6, .5, 102)
    c.tint(lambda x, y: .42 * (.5 - .5 * math.cos(2 * math.pi * x / 32.0)) ** 2 + .30 * smooth(60, 88, y), (54, 38, 78), b)
    c.sh.put(c.lines(*[(F.curve([(64 * k + 16 + o, 90), (64 * k + 16 + o * 1.4, 46), (64 * k + 16 + o * 1.7, 10)], 10), 3.4) for k in range(2) for o in (-7, 5)]).filter(_pil()[3].GaussianBlur(8)).point(lut(lambda i: i * .5)), (12, 10, 20))
    c.gold(c.lines(*[([(32 * k, -2), (32 * k, 90)], 2.6) for k in range(4)]), 103, 1.0, 160, 1.8)
    q = []
    for k in range(2):
        x = 64 * k + 16
        q += _scroll([(x, 30), (x + 5, 38), (x + 7, 46)], 3.6, 1.3, 1.7, 1) + _scroll([(x, 30), (x - 5, 38), (x - 7, 46)], 3.6, 1.3, 1.7, -1)
        q.append(([(x, 24), (x, 60)], F.taper(1.8, .3, .2)))
    c.thread(c.lines(*q))
    c.gold(c.mask(*[F.moon(64 * k + 48, 40, 7.6, 110, 3.4, 90, 30) for k in range(2)]), 104, .9, 176, 1.0)
    c.gold(c.rect(-60, 10, 200, 16.5), 105, 1.6, 158, 2.0)
    c.sh.put(c.rect(-60, -2, 200, 10), (90, 54, 30))
    c.sh.solid(c.rect(-60, -2, 200, 16))
    c.gold(c.lines(*[([(4 * k + 1.5, 10), (4 * k + 1.5, 0)], 2.7) for k in range(33)]), 106, .9, 168, .8)
    return c


def panel():
    """fields of enamel in team colour with tendrils of gold, between gold frames"""
    _, ImageChops, _, _ = _pil()
    c = Cell(128, 64, NIGHT, 5, True)
    c.stone(c.all(), MARBLE, 188, 2.0, 0, .5, 111)
    box = [[(64 * k + 7, 10), (64 * k + 57, 10), (64 * k + 57, 54), (64 * k + 7, 54)] for k in range(2)]
    m = c.mask(*box)
    c.sh.shadow(m, 3.0, .7)
    c.team(m, 112, .16, 128, 18)
    q = []
    for k in range(2):
        x = 64 * k + 32
        for s in (1, -1):
            q += _scroll([(x + 4 * s, 20), (x + 11 * s, 18), (x + 17 * s, 23)], 5.4, 1.5, 2.2, s) + _scroll([(x + 4 * s, 44), (x + 11 * s, 46), (x + 17 * s, 41)], 5.4, 1.5, 2.2, -s)
        q += [([(x, 13), (x, 51)], F.taper(2.6, .4, .4))]
    c.thread(ImageChops.multiply(m, c.lines(*q)))
    c.gold(c.lines(*[(p + p[:2], 3.4) for p in box]), 113, 1.3, 162, 1.6)
    for k in range(2):
        c.gold(c.mask(star(64 * k, 32, 6.4, 4, .3, 90, 2.4)), 114, 1.0, 176, 1.4)
        jewel(c, 64 * k + 32, 32, 4.6, 7.4, 'violet', 115)
    for y0, y1 in ((-2, 4.6), (59.4, 66)):
        c.gold(c.rect(-60, y0, 200, y1), 116, 1.4, 156, 2.0)
    return c


# --------------------------------------------------------------------------- single pieces
def door():
    """two tall leaves of plum lacquer under a pointed arch, a moon that parts with them, light in the gap"""
    _, ImageChops, _, _ = _pil()
    c = Cell(232, 320, NIGHT, 3)
    c.stone(c.all(), MARBLE, 170, 2.0, 0, .7, 121)
    o = ogee(116, 112, -6, 168, 314)
    c.stone(c.mask(o), MARBLE, 200, 4.0, 1.0, .5, 122, 6.0)
    i1 = inside(o, 116, 112, -6, 314, 16)
    m = c.mask(i1)
    c.sh.shadow(m, 6, .8)
    c.enamel(m, PLUM, 96, 123, 6.0)
    q = []                                                      # planks and their shine
    for k in range(-7, 8):
        q.append(([(116 + 13.4 * k, -4), (116 + 13.4 * k, 320)], 1.5))
    c.sh.etch(ImageChops.multiply(m, c.lines(*q)), .55)
    c.tint(lambda x, y: .32 * smooth(190, 300, y) + .30 * smooth(40, 0, y), (10, 4, 26), m)
    q = []
    for s in (1, -1):
        X = lambda d: 116 + s * d
        q += _scroll([(X(12), 14), (X(20), 40), (X(40), 58)], 17, 1.6, 5.0, s) + _scroll([(X(18), 34), (X(46), 28), (X(66), 38)], 12, 1.5, 4.4, s)
        q += _scroll([(X(14), 214), (X(24), 232), (X(40), 236)], 11, 1.5, 4.2, -s) + _scroll([(X(12), 246), (X(18), 262), (X(28), 266)], 7, 1.4, 3.4, -s)
        q += _scroll([(X(66), 70), (X(80), 92), (X(82), 120)], 9, 1.4, 4.0, s)
        q += [([(X(8), -4), (X(8), 300)], 3.4), ([(X(88), -4), (X(88), 190)], 3.0)]
        for y in (74, 196):
            q.append(([(X(6), y), (X(90), y)], 6.0))
    c.gold(ImageChops.multiply(m, c.lines(*q)), 124, 1.5, 160, 3.0)
    c.gold(c.mask(F.moon(116, 136, 46, 100, 17, 90, 60)), 125, 3.4, 172, 5.0)
    jewel(c, 116, 146, 13, 27, 'violet', 126)
    for s in (1, -1):
        c.gold(c.lines((ringed(116 + s * 62, 118, 9, 30), 3.6)), 127, 1.2, 180, 3.0)
    g = ImageChops.multiply(m, c.lines(([(116, 0), (116, 96)], F.taper(3.0, 2.0, 1.0)), ([(116, 182), (116, 288)], F.taper(3.0, 1.0, .6))))
    c.burn(g, 5.0, (150, 60, 255), (250, 230, 255), .9)
    c.gold(c.lines((i1, 6.0)), 128, 2.2, 164, 4.0)
    q = []
    for k in range(9):                                          # signs in the arch
        p = o[1 + 6 * k] if 1 + 6 * k < len(o) else o[-2]
        q.append((116 + (p[0] - 116) * .928, p[1] - 7 if k not in (0, 8) else p[1] - 10))
    signs(c, [(17, 40), (17, 80), (17, 120), (215, 40), (215, 80), (215, 120)], 6.0, 1, k=.8)
    c.gold(c.lines((o, 5.0)), 129, 2.0, 156, 3.0)
    return c


def _eye(c, cx, cy, s, seed=1, gold=True):
    """the queen's eye in a crescent, s: the radius of the crescent"""
    m = c.mask(F.moon(cx, cy, s, 96, s * .30, 90, 60))
    c.gold(m, seed, s * .05, 176, s * .08)
    lid = F.curve([(cx - s * .62, cy + s * .02), (cx - s * .30, cy + s * .26), (cx, cy + s * .33), (cx + s * .30, cy + s * .26), (cx + s * .62, cy + s * .02)], 20)
    low = F.curve([(cx + s * .62, cy + s * .02), (cx + s * .28, cy - s * .20), (cx, cy - s * .25), (cx - s * .28, cy - s * .20), (cx - s * .62, cy + s * .02)], 20)
    e = c.mask(lid + low)
    c.sh.solid(e)
    c.sh.put(e, (246, 238, 250))
    c.sh.put(c.mask(ringed(cx, cy + s * .05, s * .21, 40)), (92, 34, 176))
    c.sh.put(c.mask(ringed(cx, cy + s * .05, s * .13, 40)), (200, 130, 255))
    c.sh.put(c.mask(ringed(cx, cy + s * .05, s * .06, 30)), (28, 8, 60))
    c.light.paste((86, 40, 140), (0, 0), c.mask(ringed(cx, cy + s * .05, s * .21, 40)))
    lines = [(lid, s * .10), (low, s * .08)]
    for a, l in ((40, .5), (65, .62), (90, .72), (115, .62), (140, .5)):
        x, y = cx + s * .52 * math.cos(math.radians(a)), cy + s * .06 + s * .40 * math.sin(math.radians(a))
        lines.append(([(x, y), (x + s * l * .62 * math.cos(math.radians(a)), y + s * l * .62 * math.sin(math.radians(a)))], F.taper(s * .09, s * .08, .2)))
    lines += _scroll([(cx - s * .5, cy - s * .08), (cx - s * .30, cy - s * .36), (cx - s * .08, cy - s * .52)], s * .12, 1.2, s * .07, -1)
    lines += _scroll([(cx + s * .5, cy - s * .08), (cx + s * .30, cy - s * .36), (cx + s * .08, cy - s * .52)], s * .12, 1.2, s * .07, 1)
    c.gold(c.lines(*lines), seed + 1, s * .03, 184, s * .05)


def banner():
    """the banner of the Highborne in team colour: pale lozenges, the eye in the crescent, a row of stones at its foot"""
    c = Cell(168, 336, NIGHT, 3)
    m = c.all()
    c.team(m, 131, .15, 122, 12)
    folds = c.lines(*[(F.curve([(x, -4), (x + 5, 160), (x * .97 + 3, 340)], 12), 9) for x in (26, 62, 104, 142)])
    c.sh.put(folds.filter(_pil()[3].GaussianBlur(18)).point(lut(lambda i: i * .42)), (6, 5, 12))
    q = []
    for j in range(9):
        for i in range(5):
            q.append(lozenge(28 * i + (14 if j % 2 else 0) + 28, 300 - 34 * j, 5.2, 9.4))
    c.thread(c.mask(*[p for p in q if not (90 < sum(b for _, b in p) / 4 < 268 and 26 < sum(a for a, _ in p) / 4 < 142)]), (236, 222, 244), .55)
    _eye(c, 84, 178, 48, 132)
    c.thread(c.lines(*([([(84, 120), (84, 58)], F.taper(4.0, .6, .3))] + _scroll([(84, 112), (98, 100), (112, 100)], 7, 1.4, 2.8, 1) + _scroll([(84, 112), (70, 100), (56, 100)], 7, 1.4, 2.8, -1) + _scroll([(84, 88), (94, 78), (104, 78)], 5, 1.3, 2.4, 1) + _scroll([(84, 88), (74, 78), (64, 78)], 5, 1.3, 2.4, -1))))
    hem = c.sh.mask([(-1, -1), (169, -1), (169, 337), (-1, 337)], hole=[[(9, 30), (159, 30), (159, 322), (9, 322)]])
    c.gold(hem, 133, 2.2, 150, 4.0)
    c.sh.etch(c.lines(([(4.5, 0), (4.5, 336)], 1.2), ([(163.5, 0), (163.5, 336)], 1.2), ([(0, 24.5), (168, 24.5)], 1.2)), .6)
    for k in range(6):
        jewel(c, 16 + 27.2 * k, 12.5, 6.5, 9.0, 'blue', 134)
    return c


def carpet():
    """a runner in team colour, gold at its sides, moons and tendrils along it; repeats along its length"""
    c = Cell(112, 224, NIGHT, 4)
    c.team(c.all(), 141, .15, 112, 22)
    q = []
    for y in (0, 112, 224):
        for s in (1, -1):
            X = lambda d: 56 + s * d
            q += _scroll([(X(2), y + 18), (X(10), y + 26), (X(22), y + 26)], 7.5, 1.5, 2.8, s) + _scroll([(X(2), y - 18), (X(10), y - 26), (X(22), y - 26)], 7.5, 1.5, 2.8, -s)
        q.append(([(56, y - 46), (56, y + 46)], F.taper(3.0, .5, .5)))
    c.thread(c.lines(*q))
    c.thread(c.mask(*[F.moon(56, y, 15, 100, 6.4, 90, 40) for y in (56, 168)]), (250, 228, 170), 1.0)
    c.thread(c.mask(*[star(56, y + 4, 8) for y in (56, 168)]), (250, 236, 200), 1.0)
    for x0, x1 in ((-1, 12), (100, 113)):
        c.gold(c.rect(x0, -2, x1, 226), 142, 1.8, 152, 3.0)
    c.sh.etch(c.lines(*[([(x, 14 * k), (x + 3.4, 14 * k + 7), (x, 14 * k + 14)], 1.2) for x in (4.0, 104.2) for k in range(-1, 17)]), .6)
    return c


def emblem():
    c = Cell(112, 112, NIGHT, 5)
    c.gold(c.mask(ringed(56, 56, 55)), 151, 3.0, 158, 0)
    m = c.mask(ringed(56, 56, 45))
    c.sh.shadow(m, 3, .8)
    c.enamel(m, PLUM, 100, 152, 4.0)
    c.gold(c.lines((ringed(56, 56, 45), 2.0)), 153, .8, 176, 1.0)
    c.gold(c.dots([(56 + 50 * math.cos(2 * math.pi * k / 24), 56 + 50 * math.sin(2 * math.pi * k / 24)) for k in range(24)], 2.4), 154, .9, 204, 1.0)
    _eye(c, 56, 54, 34, 155)
    return c


def floor():
    """a quarter of a round floor: a sun of gold and teal, petals, a ring of signs, slabs that run outwards"""
    _, ImageChops, _, _ = _pil()
    c = Cell(512, 512, NIGHT, 2)
    P = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    arc = lambda r, a0=-4.0, a1=94.0, n=48: [P(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    ring = lambda r0, r1: c.sh.mask(arc(r1) + arc(r0)[::-1])
    c.stone(c.all(), DUSKY, 66, 2, 0, .8, 161)
    rnd = random.Random(16)
    for j, (r0, r1, n, stops, lv) in enumerate(((186, 258, 6, MARBLE, 176), (296, 372, 8, MARBLE, 170), (374, 452, 9, DUSKY, 172), (454, 540, 10, DUSKY, 164), (542, 640, 11, DUSKY, 156), (642, 760, 12, DUSKY, 150))):
        for k in range(n + 1):                                  # joints alike on both sides of the mirror
            a0, a1 = 90.0 * (k - .5) / n, 90.0 * (k + .5) / n
            g = math.degrees(1.4 / r0)
            m = c.sh.mask(arc(r1 - 1.3, a0 + g, a1 - g, 8) + arc(r0 + 1.3, a0 + g, a1 - g, 8)[::-1])
            c.stone(m, stops, lv + rnd.randint(-9, 9), 1.9, .8, .9, 162 + 13 * j + k)
    # the sun in the middle
    c.enamel(ring(0, 118), AZURE, 84, 163)
    rays = [[P(24, a - 7), P(110, a), P(24, a + 7)] for a in range(0, 91, 15)]
    c.gold(c.sh.mask(*rays), 164, 1.8, 170, 2.0)
    c.sh.put(c.sh.mask(*[[P(30, a - 4), P(92, a), P(30, a + 4)] for a in [7.5 + 15 * i for i in range(6)]]), (150, 214, 246))
    c.gold(ring(0, 30), 165, 3.0, 176, 2.0)
    c.enamel(ring(0, 21), PLUM, 110, 166)
    c.gold(ring(116, 128), 167, 2.4, 158, 3.0)
    # petals
    c.enamel(ring(128, 184), PLUM, 82, 168)
    q = []
    for k in range(10):
        a = 9.0 * k + (0 if k % 1 == 0 else 0)
        l = F.curve([P(130, a - 3.0), P(150, a - 4.6), P(168, a - 2.6), P(181, a)], 10)
        r = F.curve([P(181, a), P(168, a + 2.6), P(150, a + 4.6), P(130, a + 3.0)], 10)
        q.append(l + r)
    c.stone(c.sh.mask(*q[::2]), MARBLE, 196, 2.0, 1.0, .5, 169, 2.0)
    c.enamel(c.sh.mask(*q[1::2]), TEAL, 150, 170)
    c.gold(c.sh.strokes([(p + p[:1], 1.8) for p in q]), 171, .8, 168, .8)
    c.gold(ring(183, 189), 172, 1.6, 160, 2.0)
    # signs
    c.enamel(ring(260, 294), PLUM, 72, 173)
    for r0, r1 in ((257, 263), (291, 297)):
        c.gold(ring(r0, r1), 174, 1.6, 160, 1.6)
    signs(c, [P(277, 7.5 + 15 * k) for k in range(6)], 9.5, 3, (86, 120, 255), (206, 232, 255))
    c.gold(c.sh.mask(*[star(*(P(277, 15 * k) + (9.0,))) for k in range(7)]), 175, 1.2, 180, 1.4)
    for r0, r1 in ((371, 376), (451, 455.4)):
        c.gold(ring(r0, r1), 176, 1.4, 154, 1.6)
    return c


def rose():
    """a round window: twelve petals of glass between gold ribs"""
    _, ImageChops, _, _ = _pil()
    c = Cell(176, 176, NIGHT, 4)
    cx = 88
    c.stone(c.all(), MARBLE, 176, 2, 0, .7, 181)
    c.stone(c.mask(ringed(cx, cx, 86)), MARBLE, 204, 4.0, 1.0, .4, 182, 4.0)
    m = c.mask(ringed(cx, cx, 72))
    c.sh.put(m, (34, 20, 54))
    P = lambda r, a: (cx + r * math.cos(math.radians(a)), cx + r * math.sin(math.radians(a)))
    out, inn = [], []
    for k in range(12):
        a = 30 * k
        l = F.curve([P(27, a - 9), P(44, a - 12.5), P(60, a - 11), P(69, a)], 12)
        out.append(l + [P(math.hypot(x - cx, y - cx), 2 * a - math.degrees(math.atan2(y - cx, x - cx))) for x, y in l[-2::-1]])
        inn.append(ringed(P(62, a + 15)[0], P(62, a + 15)[1], 5.6, 20))
    g = ImageChops.lighter(c.mask(*(out + inn)), c.mask(ringed(cx, cx, 21)))
    c.glass(g, _glass(88, 88, 7), .62)
    c.gold(c.lines(*[(p + p[:1], 3.0) for p in out + inn]), 183, 1.1, 164, 1.6)
    c.gold(c.lines((ringed(cx, cx, 72), 6.0), (ringed(cx, cx, 22), 4.0)), 184, 1.8, 166, 3.0)
    c.gold(c.mask(F.moon(cx, cx, 14, 110, 6.0, 90, 40)), 185, 1.4, 190, 1.4)
    c.gold(c.dots([P(79, 15 * k) for k in range(24)], 2.6), 186, 1.0, 190, 1.4)
    return c


def window():
    """a slim pointed window"""
    _, ImageChops, _, _ = _pil()
    c = Cell(96, 176, NIGHT, 4)
    c.stone(c.all(), MARBLE, 176, 2, 0, .7, 191)
    o = ogee(48, 45, 2, 92, 172)
    c.stone(c.mask(o), MARBLE, 206, 3.6, 1.0, .4, 192, 3.0)
    i1, i2 = inside(o, 48, 45, 2, 172, 8), inside(o, 48, 45, 2, 172, 11)
    c.sh.put(c.mask(i1), (34, 20, 54))
    g = c.mask(i2)
    c.glass(g, _glass(48, 88, 9), .66)
    q = [([(48, 10), (48, 160)], 2.8), (ringed(48, 108, 16), 3.0), ([(12, 44), (84, 44)], 2.4), (F.curve([(14, 74), (30, 82), (48, 96)], 10), 2.4), (F.curve([(82, 74), (66, 82), (48, 96)], 10), 2.4)]
    c.gold(ImageChops.multiply(g, c.lines(*q)), 193, .9, 156, 1.2)
    c.gold(c.mask(F.moon(48, 108, 10.5, 110, 4.6, 90, 40)), 194, 1.2, 190, 1.2)
    c.gold(c.lines((i1, 3.6)), 195, 1.4, 166, 2.0)
    return c


def ball(size, fn):
    """how a polished ball looks: fn(x, y, z) of its normal (x right, y up, z towards the eye) -> colour"""
    Image = _pil()[0]
    n = size * 2
    im = Image.new('RGB', (n, n))
    d = []
    for j in range(n):
        for i in range(n):
            x, y = (i + .5) / n * 2 - 1, 1 - (j + .5) / n * 2
            r = math.hypot(x, y)
            if r > .999:
                x, y, r = x / r * .999, y / r * .999, .999
            d.append(tuple(int(max(0, min(255, v))) for v in fn(x, y, math.sqrt(1 - r * r))))
    im.putdata(d)
    im = im.resize((size, size), Image.BOX).convert('RGBA')
    return im, Image.new('RGB', (size // 2, size // 2))


def _ramp(stops, v):
    v = max(0.0, min(255.0, v))
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if v <= b:
            f = (v - a) / float(b - a)
            return tuple(x + (y - x) * f for x, y in zip(p, q))
    return stops[-1][1]


def alabaster():
    def look(x, y, z):
        lit = -.42 * x + .66 * y + .62 * z
        return _ramp(MARBLE, 76 + 112 * max(0, lit) + 16 * max(0, -y) + 40 * max(0, lit) ** 18 - 38 * max(0.0, .34 - z) / .34)
    return ball(88, look)


def gilt():
    def look(x, y, z):
        lit = -.42 * x + .66 * y + .62 * z
        band = .5 + .5 * math.sin(7.2 * y + 2.6 * x + 1.1)
        return _ramp(GOLD, 88 + 92 * max(0, lit) + 34 * band * (.4 + z) + 92 * max(0, lit) ** 22 + 34 * max(0, -y - .1))
    return ball(88, look)


def steel():
    S = [(0, (12, 12, 28)), (60, (52, 56, 88)), (120, (112, 120, 160)), (180, (184, 194, 224)), (255, (250, 252, 255))]

    def look(x, y, z):
        lit = -.42 * x + .66 * y + .62 * z
        band = .5 + .5 * math.sin(8.0 * y + 2.2 * x + .4)
        return _ramp(S, 30 + 88 * max(0, lit) + 32 * band * (.4 + z) + 84 * max(0, lit) ** 24)
    return ball(88, look)


def moon():
    Image = _pil()[0]
    n = HE.tile_noise(176, 176, 7, 7, 201)
    m = HE.tile_noise(176, 176, 19, 19, 202)

    def look(x, y, z):
        i, j = int((x + 1) * 87), int((1 - y) * 87)
        v = .60 + .16 * z + .22 * (m[j][i] - .5) - .30 * smooth(.50, .62, n[j][i])      # its dark seas
        return (152 * v + 44, 184 * v + 48, 226 * v + 50)
    im, li = ball(88, look)
    return im, im.convert('RGB').resize((44, 44), Image.BOX).point(lut(lambda i: i * .30) * 3)


def amber():
    im, _ = ball(64, lambda x, y, z: _ramp([(0, (90, 26, 10)), (90, (214, 96, 30)), (170, (255, 186, 80)), (255, (255, 250, 214))], 40 + 215 * z ** 1.6))
    return im, im.convert('RGB').resize((32, 32)).point(lut(lambda i: i * .7) * 3)


def violet():
    im, _ = ball(64, lambda x, y, z: _ramp([(0, (34, 8, 84)), (90, (118, 44, 220)), (170, (196, 130, 255)), (255, (252, 240, 255))], 30 + 220 * z ** 1.7))
    return im, im.convert('RGB').resize((32, 32)).point(lut(lambda i: i * .72) * 3)


def fire():
    """the fire in a kiln: tongues of gold over red embers"""
    Image = _pil()[0]
    S = [(0, (22, 5, 20)), (48, (70, 12, 30)), (92, (146, 32, 26)), (136, (216, 84, 26)), (180, (250, 152, 46)), (222, (255, 212, 112)), (255, (255, 242, 196))]
    w, h = 128, 96
    a, b = HE.tile_noise(w, h, 9, 14, 211), HE.tile_noise(w, h, 4, 6, 212)
    rnd = random.Random(21)
    tongues = [(8 + 16 * i + rnd.uniform(-4, 4), rnd.uniform(.50, .92) * (1 - .25 * abs(i - 3.5) / 3.5), rnd.uniform(9, 14), rnd.uniform(0, 6)) for i in range(8)]

    def look(x, y):
        up = 1 - y / (h - 1.0)
        v = .42 * max(0.0, 1 - 1.5 * up) + .16 * (1 - up) * (a[y][x] - .3) + .10 * b[y][x]
        for c, top, wide, ph in tongues:
            if up < top:
                f = up / top
                q = abs(x - c - 5.0 * f * math.sin(5.0 * up + ph)) / (wide * (1 - f) ** .7 * (.75 + .5 * f) + .6)
                if q < 1:
                    v = max(v, (1 - q ** 1.7) * (1.0 - .52 * f) * (.80 + .3 * a[y][x]) + .10 * (1 - f))
        return 255 * min(1.0, v)
    im = Image.new('RGB', (w, h))
    im.putdata([tuple(int(c) for c in _ramp(S, look(x, y))) for y in range(h) for x in range(w)])
    return im.convert('RGBA'), im.resize((w // 2, h // 2), Image.BOX).point(lut(lambda i: i * .72) * 3)


WOOD = [(0, (18, 8, 16)), (50, (52, 28, 38)), (95, (98, 58, 62)), (140, (146, 96, 88)), (185, (192, 140, 118)), (225, (228, 188, 158)), (255, (250, 226, 200))]


def _fibres(w, h, seed, long_=60, across=False):
    """fibres of wood, an L image; they run along x (across: along y)"""
    Image = _pil()[0]
    if across:
        return _fibres(h, w, seed, long_).transpose(Image.ROTATE_90)
    rnd = random.Random(seed)
    out = Image.new('F', (w, h), 0.0)
    for c, l, a in ((2, long_, 30), (5, long_ * 2, 34), (13, long_ * 2, 26)):
        s = (w // l + 3, h // c + 2)
        n = Image.frombytes('L', s, rnd.randbytes(s[0] * s[1])).resize((s[0] * l, s[1] * c), Image.BICUBIC).crop((0, 0, w, h)).convert('F')
        out = TA.calc(lambda q: q['x'] + (q['n'] - 128.0) * a / 128.0, x=out, n=n)
    return out


def planks():
    """polished boards of violet wood with gold pins; they run along x"""
    c = Cell(256, 128, (20, 10, 18), 4)
    w, h = c.sh.size
    f = _fibres(w, h, 211, 220)
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] + 122.0, x=f)), WOOD)
    q = [([(-2, 25.6 * k), (258, 25.6 * k)], 2.0) for k in range(6)] + [([(x, 25.6 * k), (x, 25.6 * (k + 1))], 1.8) for k, x in enumerate((150, 60, 200, 100, 30))]
    c.sh.etch(c.lines(*q), .9)
    c.sh.put(c.lines(*[([(-2, 25.6 * k - 2.4), (258, 25.6 * k - 2.4)], 1.0) for k in range(1, 6)]).point(lut(lambda i: i * .5)), (232, 190, 170))
    c.gold(c.dots([(x + o, 25.6 * k + 12.8) for k, x in enumerate((150, 60, 200, 100, 30)) for o in (-7, 7)], 2.2), 212, .9, 190, 1.4)
    return c


def bark():
    c = Cell(64, 48, (20, 12, 18), 5)
    w, h = c.sh.size
    f = _fibres(w, h, 221, 70)
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] * 1.7 + 84.0, x=f)), [(0, (16, 10, 22)), (90, (66, 48, 66)), (170, (128, 102, 116)), (255, (206, 184, 190))])
    return c


def log():
    """the cut end of a log"""
    c = Cell(128, 128, (30, 18, 26), 4)
    c.stone(c.mask(ringed(64, 64, 62)), [(0, (16, 10, 22)), (120, (84, 62, 76)), (255, (190, 160, 164))], 104, 3.0, 1.0, 1.0, 231)
    c.stone(c.mask(ringed(64, 64, 54)), WOOD, 186, 2.0, .5, .8, 232, 2.0)
    q = []
    for r in range(5, 53, 5):
        q.append(([(64 + (r + 1.2 * math.sin(3 * a + r)) * math.cos(a), 64 + (r + 1.2 * math.sin(3 * a + r)) * math.sin(a)) for a in [2 * math.pi * i / 48 for i in range(49)]], 1.5))
    q += [([(64, 64), (64 + 50 * math.cos(a), 64 + 50 * math.sin(a))], F.taper(1.4, .4, .3)) for a in (.4, 2.3, 4.4)]
    c.sh.etch(c.lines(*q), .45)
    return c


def books():
    """shelves with folios and scroll cases"""
    c = Cell(256, 128, (18, 9, 22), 4)
    rnd = random.Random(24)
    for y0 in (4, 68):
        x = 4.0
        while x < 250:
            w, h = rnd.uniform(6.5, 13), rnd.uniform(40, 52)
            if x + w > 252:
                break
            stops = rnd.choice((PLUM, AZURE, TEAL, [(0, (24, 6, 12)), (110, (128, 34, 54)), (255, (244, 178, 170))], WOOD))
            m = c.mask([(x + .4, y0), (x + w - .4, y0), (x + w - .4, y0 + h), (x + .4, y0 + h)])
            HW.solid(c.sh, m, stops, 112 + rnd.randint(-14, 14), 2.4, 1.0, .5, rnd.randrange(99))
            c.gold(c.mask([(x + .4, y0 + h * .16), (x + w - .4, y0 + h * .16), (x + w - .4, y0 + h * .22), (x + .4, y0 + h * .22)], [(x + .4, y0 + h * .78), (x + w - .4, y0 + h * .78), (x + w - .4, y0 + h * .84), (x + .4, y0 + h * .84)]), 241, .7, 170, 0)
            if w > 9:
                c.gold(c.mask(lozenge(x + w / 2, y0 + h * .5, 2.4, 5.0)), 242, .7, 186, 0)
            x += w
    c.stone(c.sh.mask([(-1, -1), (257, -1), (257, 4.4), (-1, 4.4)], [(-1, 60), (257, 60), (257, 68), (-1, 68)], [(-1, 124), (257, 124), (257, 129), (-1, 129)]), WOOD, 150, 2.0, 1.0, .7, 243, 3.0)
    return c


def wares():
    """what the Emporium sells: vials, gems, lidded jars, rolls of silk on two shelves"""
    c = Cell(256, 128, (24, 12, 30), 4)
    rnd = random.Random(25)
    cols = (((40, 120, 226), (170, 226, 255)), ((150, 50, 226), (236, 190, 255)), ((30, 170, 150), (190, 255, 236)), ((226, 90, 60), (255, 220, 170)), ((230, 180, 60), (255, 246, 200)))
    for j, y0 in enumerate((6, 70)):
        x = 14.0
        while x < 246:
            k = rnd.randrange(4)
            col, hot = rnd.choice(cols)
            if k == 0:                                          # a round vial
                r = rnd.uniform(9, 12.5)
                m = c.mask(ringed(x, y0 + r, r, 30))
                HW.solid(c.sh, m, [(0, (10, 8, 20)), (110, col), (255, hot)], 116, 3.0, 1.0, .3, 3)
                c.sh.put(c.mask(ringed(x - r * .34, y0 + r * 1.36, r * .22, 12)), (255, 255, 255))
                c.light.paste(tuple(int(v * .45) for v in col), (0, 0), m)
                c.gold(c.mask([(x - 3, y0 + 2 * r - 2), (x + 3, y0 + 2 * r - 2), (x + 4, y0 + 2 * r + 9), (x - 4, y0 + 2 * r + 9)]), 251, .9, 164, 1.0)
                x += 2 * r + 5
            elif k == 1:                                        # a gem on a cushion
                m = c.mask([(x - 11, y0), (x + 11, y0), (x + 9, y0 + 9), (x - 9, y0 + 9)])
                HW.solid(c.sh, m, PLUM, 118, 2.4, 1.0, .4, 5)
                jewel(c, x, y0 + 21, 7.5, 12, 'violet' if rnd.random() < .5 else 'blue', 252)
                x += 26
            elif k == 2:                                        # a jar
                h = rnd.uniform(30, 40)
                l = F.curve([(x - 6, y0), (x - 11, y0 + h * .4), (x - 9, y0 + h * .74), (x - 5, y0 + h * .86)], 14)
                m = c.mask(l + mirror(l, x)[::-1])
                c.stone(m, MARBLE, 188, 3.0, 1.0, .4, 6, 1.6)
                c.gold(c.lines(([(x - 10.6, y0 + h * .46), (x + 10.6, y0 + h * .46)], 3.0), ([(x - 5.4, y0 + h * .88), (x + 5.4, y0 + h * .88)], 4.4)), 253, 1.0, 166, 1.0)
                x += 27
            else:                                               # rolls of silk
                for a, b in ((-8, 6.5), (8, 6.5), (0, 18.5)):
                    m = c.mask(ringed(x + a, y0 + b, 7.2, 24))
                    HW.solid(c.sh, m, [(0, (10, 8, 20)), (110, tuple(int(v * .8) for v in col)), (255, hot)], 122, 2.6, 1.0, .4, 7)
                    c.sh.etch(c.lines((F.spiral(x + a, y0 + b, 6.0, 1.0, 0, 800, 40), 1.0)), .6)
                x += 33
        c.stone(c.rect(-1, y0 - 7, 257, y0 + .6), WOOD, 158, 2.0, 1.0, .7, 254, 2.4)
    return c


def target():
    """a round target of straw and cloth for the archers"""
    c = Cell(128, 128, (30, 18, 26), 4)
    c.stone(c.mask(ringed(64, 64, 62)), WOOD, 150, 3.0, 1.0, .9, 261)
    for k, (r, col) in enumerate(((54, None), (42, MARBLE), (30, None), (18, MARBLE))):
        m = c.mask(ringed(64, 64, r))
        if col is None:
            c.team(m, 262 + k, .16, 132, 20)
        else:
            c.stone(m, col, 196, 1.4, .6, .6, 262 + k)
    c.gold(c.mask(ringed(64, 64, 8)), 266, 1.4, 180, 1.2)
    c.sh.etch(c.lines(*[(ringed(64, 64, r), 1.4) for r in (54, 42, 30, 18)]), .7)
    return c


def pediment():
    """the carving of a gable: the eye in the crescent over rays, tendrils to both sides, gold on plum"""
    c = Cell(512, 256, NIGHT, 3)
    c.enamel(c.all(), PLUM, 86, 271, 6.0)
    c.tint(lambda x, y: .55 * math.exp(-((x - 256) / 120.0) ** 2 - ((y - 118) / 92.0) ** 2), (150, 110, 236))
    rays = []
    for k in range(-9, 10):
        a = math.radians(90 + 9.5 * k)
        r = 128 if k % 2 == 0 else 104
        rays.append(([(256 + 66 * math.cos(a), 104 + 66 * math.sin(a)), (256 + r * math.cos(a), 104 + r * math.sin(a))], F.taper(5.4, 5.0, .4)))
    c.gold(c.lines(*rays), 272, 1.4, 156, 2.0)
    q = []
    for s in (1, -1):
        X = lambda d: 256 + s * d
        q += _scroll([(X(44), 20), (X(92), 26), (X(122), 54)], 21, 1.7, 7.5, s) + _scroll([(X(104), 32), (X(152), 20), (X(184), 40)], 15, 1.6, 6.4, s)
        q += _scroll([(X(168), 24), (X(206), 15), (X(230), 26)], 9, 1.5, 5.0, s) + _scroll([(X(100), 30), (X(116), 66), (X(140), 84)], 9, 1.5, 4.6, -s)
        q += _scroll([(X(20), 16), (X(40), 13), (X(58), 18)], 6, 1.3, 4.4, s)
    c.stone(c.lines(*q), MARBLE, 200, 2.4, 1.1, .4, 273, 3.4)
    _eye(c, 256, 108, 62, 274)
    c.gold(c.rect(-1, -1, 513, 7), 275, 1.8, 156, 2.4)
    return c


def rug():
    c = Cell(160, 256, NIGHT, 3)
    c.enamel(c.all(), [(0, (20, 4, 16)), (110, (128, 26, 72)), (255, (250, 170, 196))], 104, 281)
    c.enamel(c.rect(16, 16, 144, 240), AZURE, 92, 282)
    q = []
    for y in (74, 182):
        for s in (1, -1):
            for t in (1, -1):
                q += _scroll([(80, y), (80 + 14 * s, y + 16 * t), (80 + 30 * s, y + 18 * t)], 10, 1.5, 3.6, s * t)
        jewel(c, 80, y, 9, 15, 'violet', 283)
    c.gold(c.lines(*q), 284, 1.0, 166, 1.0)
    for y in (74, 182):
        jewel(c, 80, y, 9, 15, 'violet', 283)
    c.gold(c.sh.mask([(-1, -1), (161, -1), (161, 257), (-1, 257)], hole=[[(5, 5), (155, 5), (155, 251), (5, 251)]]), 285, 1.4, 156, 1.0)
    c.gold(c.lines(([(16, 16), (144, 16), (144, 240), (16, 240), (16, 16), (144, 16)], 3.0)), 286, 1.0, 166, 1.0)
    c.gold(c.mask(*([lozenge(x, y, 4, 4) for x in (10.5, 149.5) for y in range(28, 240, 20)] + [lozenge(x, y, 4, 4) for y in (10.5, 245.5) for x in range(30, 140, 20)])), 287, .8, 180, .8)
    return c


def shield():
    """a guard's shield: moonsteel with a gold rim, team colour, the crescent"""
    c = Cell(128, 160, NIGHT, 4)
    l = F.curve([(64, 3), (30, 34), (8, 82), (6, 124), (30, 140), (64, 156)], 36)
    o = l + mirror(l, 64)[-2::-1]
    S = [(0, (12, 12, 28)), (60, (52, 56, 88)), (120, (112, 120, 160)), (180, (184, 194, 224)), (255, (250, 252, 255))]
    c.stone(c.mask(o), S, 150, 4.0, 1.0, .5, 291)
    m = c.mask([(64 + (x - 64) * .72, 82 + (y - 82) * .74) for x, y in o])
    c.sh.shadow(m, 2.4, .7)
    c.team(m, 292, .16, 124, 18)
    c.gold(c.lines(([(64 + (x - 64) * .72, 82 + (y - 82) * .74) for x, y in o] + [(64 + (o[0][0] - 64) * .72, 82 + (o[0][1] - 82) * .74)], 3.0), (o + o[:1], 6.4)), 293, 1.8, 166, 2.0)
    c.gold(c.mask(F.moon(64, 88, 27, 100, 10, 90, 50)), 294, 2.2, 182, 3.0)
    jewel(c, 64, 94, 7, 13, 'violet', 295)
    return c


def blade():
    """the crescent blade of a glaive, unrolled from its tip (top) to its hilt: a bright edge at both sides, signs between"""
    c = Cell(96, 256, NIGHT, 4)
    S = [(0, (12, 12, 28)), (60, (52, 56, 88)), (120, (112, 120, 160)), (180, (184, 194, 224)), (255, (250, 252, 255))]
    c.stone(c.all(), S, 150, 4.0, 0, .5, 301)
    c.tint(lambda x, y: .85 * max(smooth(22, 4, x), smooth(74, 92, x)), (240, 246, 255))
    c.sh.etch(c.lines(([(24, -2), (24, 258)], 1.6), ([(72, -2), (72, 258)], 1.6)), .7)
    c.enamel(c.rect(32, -2, 64, 258), PLUM, 84, 302)
    c.gold(c.lines(([(32, -2), (32, 258)], 3.0), ([(64, -2), (64, 258)], 3.0)), 303, 1.0, 166, 1.6)
    signs(c, [(48, 20 + 31 * k) for k in range(8)], 9.0, 1)
    return c


def scroll_():
    """a page with signs and a drawing of the moons"""
    c = Cell(128, 128, NIGHT, 4)
    P = [(0, (60, 36, 26)), (110, (176, 138, 98)), (180, (232, 208, 164)), (255, (255, 248, 226))]
    c.stone(c.all(), P, 184, 4.0, .6, 1.4, 311)
    q = [([(12, y), (12 + w, y)], 1.7) for y, w in ((112, 60), (104, 74), (96, 52), (40, 96), (32, 84), (24, 100), (16, 66))]
    c.sh.etch(c.lines(*q), .6)
    c.sh.etch(c.lines((ringed(76, 70, 18), 1.6), (ringed(76, 70, 11), 1.2), ([(50, 70), (102, 70)], 1.0), ([(76, 46), (76, 94)], 1.0)), .7)
    c.gold(c.mask(F.moon(76, 70, 9, 110, 4, 90, 30)), 312, .8, 176, .6)
    c.gold(c.rect(-1, 121, 129, 129), 313, 1.4, 150, 1.4)
    c.gold(c.rect(-1, -1, 129, 7), 314, 1.4, 150, 1.4)
    return c


def mosaic():
    """small tiles of blue and violet with a gold star, for the floor of a pool"""
    c = Cell(128, 128, (18, 16, 44), 4)
    rnd = random.Random(32)
    kind = [rnd.randrange(4) for _ in range(144)]
    for k, stops in enumerate((AZURE, TEAL, PLUM, INDIGO)):
        q = []
        for j in range(12):
            for i in range(12):
                if kind[12 * j + i] == k:
                    x, y = 10.67 * i, 10.67 * j
                    q.append([(x + .8, y + .8), (x + 9.9, y + .8), (x + 9.9, y + 9.9), (x + .8, y + 9.9)])
        HW.solid(c.sh, c.mask(*q), stops, 128, 1.6, .9, .6, 321 + k)
    c.gold(c.mask(star(64, 64, 48, 8, .5, 90)), 325, 1.6, 164, 2.0)
    c.enamel(c.mask(ringed(64, 64, 17)), AZURE, 130, 326)
    return c


def globe():
    """the sky of the Highborne around a globe: the names of the stars in lines of light; meets itself at the sides"""
    Image = _pil()[0]
    c = Cell(512, 256, (12, 8, 44), 2, True, 40)
    n = HE.tile_noise(128, 64, 6, 4, 33)
    m = HE.tile_noise(128, 64, 14, 9, 34)
    im = Image.new('L', (128, 64))
    im.putdata([int(255 * max(0, min(1, .16 + .60 * n[j][i] ** 1.5 + .28 * (m[j][i] - .5)))) for j in range(64) for i in range(128)])
    im = TA.ramp(im, [(0, (6, 4, 28)), (80, (26, 18, 92)), (140, (72, 42, 172)), (200, (120, 96, 236)), (255, (206, 196, 255))])
    big = Image.new('RGB', (592, 256))
    im = im.resize((512, 256), Image.BICUBIC)
    for x in (-472, 40, 552):
        big.paste(im, (x, 0))
    c.sh.rgb = big.resize(c.sh.size, Image.BICUBIC)
    c.light = c.sh.rgb.point(lut(lambda i: i * .34) * 3)
    rnd = random.Random(35)
    c.burn(c.lines(*[([(-40, y), (552, y)], 1.3) for y in (52, 90, 166, 204)] + [([(64 * k, 10), (64 * k, 246)], 1.1) for k in range(8)]), 1.6, (70, 60, 190), (110, 120, 226), .6)
    c.gold(c.rect(-40, 124, 552, 132), 331, 1.6, 170, 2.0)
    stars, lines = [], []
    for k in range(9):                                          # constellations
        lo, hi = ((30, 112), (146, 226))[k % 2]
        x, y = 57 * k + rnd.uniform(-8, 8) + 20, rnd.uniform(lo + 24, hi - 24)
        p = [(x, y)]
        for _ in range(rnd.randrange(3, 6)):
            x, y = x + rnd.uniform(6, 20), min(hi, max(lo, y + rnd.uniform(-22, 22)))
            p.append((x, y))
        lines.append((p, 1.5))
        stars += p
    c.burn(c.lines(*lines), 2.0, (90, 130, 255), (180, 214, 255), .7)
    c.burn(c.mask(*[star(x, y, rnd.uniform(4.0, 7.5), 4, .2) for x, y in stars]), 2.6, (120, 170, 255), (250, 254, 255))
    c.burn(c.dots([(rnd.uniform(0, 512), rnd.uniform(12, 244)) for _ in range(170)], .9, 6), 1.0, (120, 150, 255), (230, 240, 255), .8)
    c.burn(c.mask(F.moon(256, 74, 17, 110, 7, 60, 40)), 4.0, (120, 170, 255), (246, 252, 255))
    return c


# --------------------------------------------------------------------------- leaves
LILAC = [(0, (30, 12, 50)), (60, (84, 40, 128)), (110, (140, 78, 190)), (160, (190, 128, 232)), (210, (230, 186, 255)), (255, (255, 240, 255))]
GREEN = [(0, (4, 18, 22)), (60, (14, 52, 54)), (110, (30, 94, 86)), (160, (66, 142, 116)), (210, (134, 196, 152)), (255, (224, 250, 214))]


class Leaves(object):
    """leaves and petals drawn one over the other, dark ones first, light from the upper left"""

    def __init__(self, w, h, fine=4, back=(0, 0, 0, 0)):
        Image, _, ImageDraw, _ = _pil()
        self.w, self.h, self.k = w, h, fine
        self.im = Image.new('RGBA', (w * fine, h * fine), back)
        self.d = ImageDraw.Draw(self.im)

    def leaf(self, x, y, a, l, w, stops, v, wrap=False):
        """a leaf from (x, y) (pixels, y downwards) towards the angle a (0 right, 90 up), its two halves unlike lit"""
        c, s = math.cos(math.radians(a)), -math.sin(math.radians(a))
        p = lambda t, o: (x + c * l * t - s * w * o, y + s * l * t + c * w * o)
        up = [p(0, 0), p(.25, .8), p(.55, 1.0), p(.82, .55), p(1, 0)]
        dn = [p(0, 0), p(.25, -.8), p(.55, -1.0), p(.82, -.55), p(1, 0)]
        lit = 10 if (-s * -.5 + c * .8) > 0 else -10
        for q, z in ((up, -lit), (dn, lit)):
            col = tuple(int(t) for t in _ramp(stops, v + z)) + (255,)
            for ox in ((-self.w, 0, self.w) if wrap else (0,)):
                for oy in ((-self.h, 0, self.h) if wrap else (0,)):
                    self.d.polygon([((a_ + ox) * self.k, (b_ + oy) * self.k) for a_, b_ in q], fill=col)

    def done(self):
        Image = _pil()[0]
        return self.im.resize((self.w, self.h), Image.LANCZOS if False else Image.BOX)


def strand():
    """five hanging clusters of wisteria, a few leaves at their head"""
    L = Leaves(128, 256)
    rnd = random.Random(41)
    for x0, long_, wide, off in ((14, 170, 10, 0), (112, 190, 11, 6), (62, 236, 14, 0), (36, 214, 13, 4), (88, 226, 13, 2)):
        n = int(long_ / 2.0)
        for i in range(n):
            f = i / float(n)
            y = off + 8 + long_ * f
            w = wide * (1 - f ** 2.2) * (.72 + .40 * math.sin(math.pi * min(1, f * 1.5)))
            for _ in range(3):
                o = rnd.uniform(-1, 1)
                x = x0 + 3.0 * math.sin(f * 5 + x0) + o * w
                v = 126 + 66 * (-o * .55 + .35 * rnd.uniform(-1, 1)) + 34 * (1 - f)
                L.leaf(x, y + rnd.uniform(-2, 2), rnd.uniform(200, 340), rnd.uniform(4.5, 7.5), rnd.uniform(2.0, 3.2), LILAC, v)
    for _ in range(150):
        L.leaf(rnd.uniform(0, 128), rnd.uniform(-6, 18), rnd.uniform(190, 350), rnd.uniform(9, 16), rnd.uniform(2.6, 4.4), GREEN, rnd.uniform(90, 180))
    return L.done()


def vine():
    """ivy that trails downwards with a few pale stars of blossom"""
    L = Leaves(128, 256)
    rnd = random.Random(42)
    for x0, long_ in ((22, 200), (106, 228), (64, 250), (44, 176), (86, 208)):
        n = int(long_ / 5.0)
        for i in range(n):
            f = i / float(n)
            x, y = x0 + 8 * math.sin(f * 7 + x0), 4 + long_ * f
            for s in (1, -1):
                L.leaf(x, y, 270 + s * rnd.uniform(30, 80), rnd.uniform(8, 13) * (1 - .45 * f), rnd.uniform(3.4, 5.0) * (1 - .4 * f), GREEN, rnd.uniform(84, 170) - 12 * s)
            if rnd.random() < .16:
                for a in range(0, 360, 72):
                    L.leaf(x + 3, y, a + 20, 5.6, 2.2, LILAC, 206)
    return L.done()


def bloom():
    """a mass of blossoms between dark leaves; repeats both ways"""
    L = Leaves(256, 256, 3, (28, 16, 52, 255))
    rnd = random.Random(43)
    for _ in range(700):
        L.leaf(rnd.uniform(0, 256), rnd.uniform(0, 256), rnd.uniform(180, 360), rnd.uniform(12, 20), rnd.uniform(4, 6), GREEN, rnd.uniform(40, 120), True)
    for k in range(2600):
        x, y = rnd.uniform(0, 256), rnd.uniform(0, 256)
        c = .5 + .5 * math.sin(x / 256 * 2 * math.pi * 3 + 1.3) * math.sin(y / 256 * 2 * math.pi * 3)
        if rnd.random() > .30 + .75 * c:
            continue
        L.leaf(x, y, rnd.uniform(200, 340), rnd.uniform(7, 11), rnd.uniform(3, 4.6), LILAC, 60 + 120 * k / 2600.0 + 50 * c + rnd.uniform(-18, 18), True)
    return L.done()


def cypress():
    """a slim cypress, drawn from its foot up in overlapping sprays"""
    L = Leaves(128, 256)
    rnd = random.Random(44)
    L.d.rectangle([60 * 4, 236 * 4, 68 * 4, 256 * 4], fill=(48, 32, 44, 255))
    for i in range(1500):
        f = i / 1500.0                                          # from the foot to the tip
        y = 244 - 232 * f
        w = 41 * (1 - f) ** .62 * min(1.0, .55 + f * 6)
        o = rnd.uniform(-1, 1)
        o = math.copysign(abs(o) ** .8, o)
        v = 104 - 62 * o + rnd.uniform(-22, 22) + 20 * f
        L.leaf(64 + o * w, y + rnd.uniform(-4, 6), 90 - 34 * o + rnd.uniform(-12, 12), rnd.uniform(12, 20) * (1 - .3 * f), rnd.uniform(2.2, 3.4), GREEN, v)
    return L.done()


def bush():
    """a round bush of roses"""
    L = Leaves(128, 128)
    rnd = random.Random(45)
    for i in range(900):
        a, r = rnd.uniform(0, 2 * math.pi), 52 * math.sqrt(rnd.random())
        x, y = 64 + r * math.cos(a), 72 - r * math.sin(a) * .92
        if y > 124:
            continue
        L.leaf(x, y, rnd.uniform(20, 160), rnd.uniform(9, 14), rnd.uniform(3, 4.4), GREEN, 104 - 44 * (x - 64) / 54.0 - 48 * (y - 72) / 54.0 + rnd.uniform(-20, 20))
    for i in range(26):
        a, r = rnd.uniform(0, 2 * math.pi), 44 * math.sqrt(rnd.random())
        x, y = 64 + r * math.cos(a), 68 - r * math.sin(a) * .9
        v = 150 - 30 * (x - 64) / 54.0 - 30 * (y - 68) / 54.0
        for q, l in ((0, 7.5), (36, 5.0)):
            for t in range(0, 360, 72):
                L.leaf(x, y, t + q, l, l * .42, LILAC, v + (34 if q else 0))
    return L.done()


def lily():
    """a water lily on its leaves, seen from above"""
    L = Leaves(128, 128)
    rnd = random.Random(46)
    for x, y, r, t in ((40, 78, 34, 30), (90, 58, 32, 200), (72, 98, 26, 300)):
        pts = [(x * 4, y * 4)] + [((x + r * math.cos(math.radians(t + 14 + a))) * 4, (y + r * .9 * math.sin(math.radians(t + 14 + a))) * 4) for a in range(0, 333, 12)]
        L.d.polygon(pts, fill=(24, 84, 82, 255))
        for a in range(0, 330, 24):
            e = (x + r * .92 * math.cos(math.radians(t + 20 + a)), y + r * .83 * math.sin(math.radians(t + 20 + a)))
            L.d.line([(x * 4, y * 4), (e[0] * 4, e[1] * 4)], fill=(66, 148, 126, 255), width=5)
    for q, l, v in ((0, 25, 150), (22, 20, 186), (0, 13, 222)):
        for t in range(0, 360, 45):
            L.leaf(66, 72, t + q, l, l * .30, LILAC, v)
    L.d.ellipse([62 * 4, 68 * 4, 70 * 4, 76 * 4], fill=(255, 226, 130, 255))
    return L.done()


def spray():
    """a branch heavy with blossoms that reaches from the left edge to the right"""
    L = Leaves(256, 256)
    rnd = random.Random(47)
    L.d.line([(0, 132 * 4), (70 * 4, 122 * 4), (150 * 4, 126 * 4), (214 * 4, 116 * 4)], fill=(58, 38, 60, 255), width=30)
    for x, y, r in ((60, 118, 54), (110, 104, 62), (164, 122, 60), (206, 116, 42), (30, 132, 34), (126, 154, 52), (176, 160, 38), (76, 160, 40)):
        for i in range(int(r * 5.4)):
            a, q = rnd.uniform(0, 2 * math.pi), r * math.sqrt(rnd.random())
            px, py = x + q * math.cos(a), y - q * math.sin(a) * .84
            v = 124 - 40 * math.cos(a) * q / r + 46 * math.sin(a) * q / r + rnd.uniform(-20, 20)
            if rnd.random() < .24:
                L.leaf(px, py, rnd.uniform(180, 360), rnd.uniform(11, 18), rnd.uniform(3.4, 5), GREEN, v - 20)
            else:
                L.leaf(px, py, rnd.uniform(200, 340), rnd.uniform(7, 11), rnd.uniform(3, 4.4), LILAC, v + 14)
    for _ in range(26):                                         # clusters that hang from it
        x, y, l = rnd.uniform(20, 232), rnd.uniform(150, 190), rnd.uniform(34, 62)
        for i in range(int(l / 1.7)):
            f = i * 1.7 / l
            for _ in range(2):
                L.leaf(x + rnd.uniform(-1, 1) * 8 * (1 - f), y + l * f, rnd.uniform(200, 340), rnd.uniform(5, 7), rnd.uniform(2.2, 3), LILAC, rnd.uniform(110, 200))
    return L.done()


# --------------------------------------------------------------------------- pages that repeat
def stone(size=512):
    """marble masonry: eight courses of long pale blocks, soft veins, thin joints; 4 pixels to a unit"""
    c = Cell(size, size, (70, 52, 78), 2, True, 40)
    rnd = random.Random(5)
    h = size / 8.0
    for j in range(8):
        w = [rnd.uniform(.72, 1.30) for _ in range(4)]
        cuts = [rnd.uniform(0, 60) + (50 if j % 2 else 0)]
        for x in w:
            cuts.append(cuts[-1] + x * size / sum(w))
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            m = c.mask([(a + 1.2, h * j + 1.2), (b - 1.2, h * j + 1.2), (b - 1.2, h * (j + 1) - 1.2), (a + 1.2, h * (j + 1) - 1.2)])
            c.stone(m, MARBLE, 178 + rnd.randint(-9, 8), 1.7, .9, .9, 7 * j + i)
            v = []
            for _ in range(2):
                x, y = rnd.uniform(a, b), h * j + rnd.uniform(.1, .9) * h
                p = [(x, y)]
                t = rnd.uniform(-.7, .7) + (math.pi if rnd.random() < .5 else 0)
                for _ in range(7):
                    t += rnd.uniform(-.4, .4)
                    x, y = x + 15 * math.cos(t), y + 9 * math.sin(t)
                    p.append((x, y))
                v.append((p, F.taper(2.6, .4, .3)))
            q = _pil()[1].multiply(m, c.lines(*v).filter(_pil()[3].GaussianBlur(1.6)))
            c.sh.put(q.point(lut(lambda i: i * .36)), (134, 104, 140))
    im = c.done()[0].convert('RGB')
    return im


def roof(size=256):
    """scales of blue and violet slate with pale rims; 4 pixels to a unit"""
    Image = _pil()[0]
    c = Cell(size, size * 2, (14, 9, 40), 4, True, 40)
    rnd = random.Random(6)
    n, rows = 8, 20
    w, h = size / float(n), size * 2.0 / rows
    half = {}
    for j in range(-2, rows + 1):
        kinds = [[], [], []]
        for i in range(n):
            x, y = w * (i + (.5 if j % 2 else 0) + .25), h * j
            r = w * .5 - .6
            low = F.curve([(x - r, y + h * .55), (x - r * .92, y + h * .28), (x - r * .55, y + h * .06), (x, y - h * .06)], 10)
            half.setdefault((i, j % 10), rnd.choice((0, 0, 1, 1, 2)))
            kinds[half[(i, j % 10)]].append([(x - r, y + h * 1.7)] + low + [(2 * x - a, b) for a, b in low[-2::-1]] + [(x + r, y + h * 1.7)])
        for k, polys in enumerate(kinds):
            if polys:
                m = c.mask(*polys)
                c.sh.shadow(m, 3.0, .62, 0, -1.8)
                HW.solid(c.sh, m, (INDIGO, AZURE, PLUM)[k], (146, 140, 128)[k], 2.6, 1.1, .6, (j % 10) * 7 + k)
        c.sh.put(c.lines(*[(p[1:-1], F.taper(1.8, .4, .4)) for ps in kinds for p in ps]).point(lut(lambda i: i * .46)), (204, 194, 255))
    im = c.done()[0].convert('RGB')
    return im.crop((0, size // 2, size, size // 2 + size))      # ten rows further on it is the same again


def water(size=256):
    """light that runs through the water of the Well"""
    return HE.core_art(size, 27, [(0, (4, 12, 58)), (.25, (12, 40, 128)), (.45, (26, 92, 200)), (.62, (52, 150, 236)), (.78, (126, 210, 255)), (.92, (214, 246, 255)), (1.0, (255, 255, 255))], .04, .55)


def gem():
    """facets side by side, dark to bright, clear at the tip: violet above, blue below"""
    Image = _pil()[0]
    V = [(0, (22, 4, 58)), (.18, (62, 16, 140)), (.36, (112, 44, 208)), (.54, (164, 90, 250)), (.70, (200, 148, 255)), (.84, (232, 206, 255)), (1.0, (255, 250, 255))]
    B = [(0, (4, 14, 58)), (.18, (12, 48, 140)), (.36, (30, 96, 208)), (.54, (62, 154, 246)), (.70, (126, 206, 255)), (.84, (202, 238, 255)), (1.0, (252, 255, 255))]
    out = Image.new('RGB', (256, 512))
    for q, stops in enumerate((V, B)):
        for c, (lo, hi) in enumerate(((.10, .58), (.20, .74), (.30, .86), (.42, 1.0))):
            n, m = HE.tile_noise(64, 256, 3, 7, 340 + c), HE.tile_noise(64, 256, 5, 16, 360 + c)
            d = []
            for y in range(256):
                v = 1 - (y + .5) / 256
                for x in range(64):
                    u = abs((x + .5) / 32.0 - 1)
                    t = lo + (hi - lo) * (v ** 1.15 * .95 + .05) + .16 * (n[y][x] - .5) + .10 * (m[y][x] - .5) + .16 * smooth(.72, 1.0, u) * (.35 + v)
                    d.append(int(max(0.0, min(1.0, t)) * 255))
            im = Image.new('L', (64, 256))
            im.putdata(d)
            im = TA.ramp(im, [(int(round(a * 255)), k) for a, k in stops])
            cell = Cell(64, 256, (0, 0, 0), 2)
            cell.sh.rgb = im.resize((128, 512), Image.BICUBIC)
            rnd = random.Random(70 + c)
            a, b = [], []
            for i in range(7):                                  # breaks inside, as thin planes of light
                y0 = 256 * (i + rnd.uniform(.1, .9)) / 7
                p, r = (rnd.uniform(-2, 18), y0), (rnd.uniform(38, 66), y0 + rnd.uniform(-26, 40))
                a.append(([p, r], F.taper(2.0, .2, .2)))
                b.append([p, r, (r[0], r[1] - rnd.uniform(8, 26)), (p[0], p[1] - rnd.uniform(3, 12))])
            hot = stops[-1][1]
            cell.sh.put(cell.mask(*b).point(lut(lambda i: i * .16)), hot)
            cell.sh.put(cell.lines(*a).point(lut(lambda i: i * .5)), hot)
            out.paste(cell.done()[0].convert('RGB'), (64 * c, 256 * q))
    return out


def lights(size=256):
    """added light: a halo (upper left), a star below it, a beam that fades at its sides and its end, and right of that the
    halo of a lamp and the halo of the Well"""
    Image = _pil()[0]
    out = Image.new('RGB', (size, size))
    s = size // 2

    def paint(fn, stops, box):
        w, h = box[2], box[3]
        im = Image.new('L', (w, h))
        im.putdata([int(255 * max(0.0, min(1.0, fn((x + .5) / w * 2 - 1, 1 - (y + .5) / h * 2)))) for y in range(h) for x in range(w)])
        out.paste(TA.ramp(im, stops), box[:2])
    W = [(0, (0, 0, 0)), (60, (40, 30, 84)), (130, (120, 104, 206)), (200, (204, 196, 250)), (255, (255, 255, 255))]
    halo = lambda x, y: math.exp(-(math.hypot(x, y) / .30) ** 2) * .8 + .36 * math.exp(-(math.hypot(x, y) / .52) ** 2) * max(0, 1 - math.hypot(x, y))
    paint(halo, W, (0, 0, s, s))
    paint(lambda x, y: math.exp(-(x / .42) ** 2) * (1 - abs(x)) * smooth(-1.0, -.2, -y) * smooth(1.0, .82, -y) * .95, W, (s, 0, s // 2, size))
    paint(halo, [(0, (0, 0, 0)), (60, (84, 34, 8)), (130, (204, 104, 28)), (200, (255, 190, 96)), (255, (255, 240, 206))], (s + s // 2, 0, s // 2, s // 2))
    paint(halo, [(0, (0, 0, 0)), (60, (10, 44, 92)), (130, (36, 126, 214)), (200, (140, 214, 255)), (255, (244, 253, 255))], (s + s // 2, s // 2, s // 2, s // 2))

    def ray(x, y):
        r = math.hypot(x, y)
        cross = math.exp(-abs(x) * 26) * math.exp(-abs(y) * 2.6) + math.exp(-abs(y) * 26) * math.exp(-abs(x) * 2.6)
        return (cross * .9 + .7 * math.exp(-(r / .16) ** 2)) * max(0, 1 - r) ** .6
    paint(ray, W, (0, s, s, s))
    return out


# --------------------------------------------------------------------------- the pages
STRIPS = (('gore', gore, 8, .12), ('bay', bay, 8, .08), ('shaft', shaft, 16, .06), ('frieze', frieze, 8, .08), ('lotus', lotus, 8, .08), ('steps', steps, 4, .10), ('gold', goldbar, 16, .08), ('rib', rib, 4, .06),
          ('awning', awning, 8, .06), ('panel', panel, 8, .06))
PIECES = (('door', door), ('banner', banner), ('carpet', carpet), ('emblem', emblem), ('floor', floor), ('rose', rose), ('window', window), ('alabaster', alabaster), ('gilt', gilt), ('steel', steel), ('moon', moon),
          ('amber', amber), ('violet', violet), ('fire', fire), ('bark', bark), ('books', books), ('wares', wares), ('wood', planks), ('log', log), ('target', target), ('pediment', pediment), ('rug', rug), ('shield', shield),
          ('blade', blade), ('scroll', scroll_), ('mosaic', mosaic), ('globe', globe))
GREENS = (('strand', strand), ('vine', vine), ('bloom', bloom), ('cypress', cypress), ('bush', bush), ('lily', lily), ('spray', spray))


FLAT = ('floor', 'carpet', 'rug', 'mosaic', 'steps')
LIFT = .20                              # how much of its own picture a page adds to itself unshaded: marble keeps its paleness on the side away from the sun


def _paste(names):
    """the page of those regions: (RGBA, light)"""
    Image = _pil()[0]
    im, li = Image.new('RGBA', (SIZE, SIZE), NIGHT + (255,)), Image.new('RGB', (SIZE // 2, SIZE // 2))
    for q in names:
        n, fn = q[0], q[1]
        got = fn()
        a, b = got.done(q[2] if len(q) > 2 else 1) if isinstance(got, Cell) else got
        if len(q) > 3:
            a = grained(a, 400 + len(n), q[3])
        _, x, y, w, h = REG[n]
        assert a.size == (w, h), (n, a.size, (w, h))
        im.paste(a, (x, y))
        li.paste(b, (x // 2, y // 2))
    own = Image.new('RGB', im.size)
    own.paste(im.convert('RGB').point(lut(lambda i: i * LIFT) * 3), (0, 0), im.getchannel('A').point(lut(lambda i: 255 if i > 250 else 0)))
    for n in FLAT:                                              # what lies on the ground has light enough
        if n in [q[0] for q in names]:
            _, x, y, w, h = REG[n]
            own.paste((0, 0, 0), (x, y, x + w, y + (h if n != 'steps' else 40)))
    return im, _pil()[1].add(li, own.resize(li.size, Image.BOX))


def spread(im):
    """the colours of cut out leaves under their clear pixels, so that no dark rim shows"""
    Image, _, _, ImageFilter = _pil()
    a = im.getchannel('A')
    rgb = Image.new('RGB', im.size, (60, 40, 90))
    q = im.convert('RGB')
    for r in (14, 6, 3, 1.5):
        b = Image.composite(q, Image.new('RGB', im.size), a).filter(ImageFilter.GaussianBlur(r))
        c = a.filter(ImageFilter.GaussianBlur(r))
        f = TA.calc(lambda z: z['a'] * 255.0 / (z['c'] + 1.0), a=b.getchannel('R').convert('F'), c=c.convert('F')), TA.calc(lambda z: z['a'] * 255.0 / (z['c'] + 1.0), a=b.getchannel('G').convert('F'), c=c.convert('F')), TA.calc(lambda z: z['a'] * 255.0 / (z['c'] + 1.0), a=b.getchannel('B').convert('F'), c=c.convert('F'))
        rgb.paste(Image.merge('RGB', [TA.to_l(x) for x in f]), (0, 0), c.point(lut(lambda i: 255 if i > 6 else 0)))
    rgb.paste(q, (0, 0), a.point(lut(lambda i: 255 if i > 200 else 0)))
    out = rgb.convert('RGBA')
    out.putalpha(a.point(lut(lambda i: (i - 60) * 1.6)))
    return out


def leaves():
    Image = _pil()[0]
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    for n, fn in GREENS:
        _, x, y, w, h = REG[n]
        a = fn()
        assert a.size == (w, h), (n, a.size)
        im.paste(a, (x, y))
    return spread(im)


def page(name):
    """{archive path: (RGBA picture, mask of the used pixels)} of one page"""
    Image = _pil()[0]
    whole = lambda im: (im.convert('RGBA'), Image.new('L', im.size, 255))
    if name in ('trim', 'work'):
        a, b = _paste(STRIPS if name == 'trim' else PIECES)
        return {(TRIM if name == 'trim' else WORK): whole(a), (TRIM_G if name == 'trim' else WORK_G): whole(b)}
    if name == 'leaf':
        return {LEAF: whole(leaves())}
    if name == 'stone':
        return {STONE: whole(stone())}
    if name == 'roof':
        return {ROOF: whole(roof())}
    return {WATER: whole(water()), GEM: whole(gem()), LIGHT: whole(lights())}


PAGES = ('work', 'trim', 'stone', 'leaf', 'roof', 'light')


def pictures():
    out = {}
    for n in PAGES:
        out.update(page(n))
    return out
