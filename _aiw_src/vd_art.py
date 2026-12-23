"""The pictures of the Void buildings (vd_build.py): dark shale that breaks open over light, dull thorned bronze, cut crystal,
burning signs, the light of a singularity and the deep behind a portal. Everything is drawn from plain shapes with
Pillow, so a rebuild gives the same pictures.

pictures() -> {archive path: (RGBA image, mask of the used pixels, colours matter in clear pixels)}"""
import math
import random

import forge as F
import hb_energy as HE
import hb_walls as HW
import texatlas as TA

DIR = 'war3mapImported\\Void\\'
ROCK = DIR + 'VoidRock.blp'             # shale, repeats both ways
FIT = DIR + 'VoidFittings.blp'          # everything worked: shells, bronze, floors, banners ... (clear = team colour)
GLOW = DIR + 'VoidGlow.blp'             # what of the fittings shines by itself (added), half as large
CRYSTAL = DIR + 'VoidCrystal.blp'       # facets, four shades side by side
LIGHT = DIR + 'VoidLight.blp'           # streams (left half, repeat upwards), halo and whirl (right half); added
DEEP = DIR + 'VoidDeep.blp'             # stars and mist, repeats both ways

STONE = [(0, (8, 6, 17)), (45, (33, 27, 55)), (95, (76, 64, 114)), (140, (116, 102, 162)), (185, (162, 147, 206)), (225, (208, 196, 238)), (255, (242, 236, 255))]
SLATE = [(0, (6, 8, 20)), (45, (25, 32, 64)), (95, (56, 71, 124)), (140, (92, 112, 172)), (185, (138, 158, 212)), (225, (188, 206, 242)), (255, (234, 242, 255))]
RUST = [(0, (14, 5, 14)), (45, (50, 22, 38)), (95, (104, 52, 60)), (140, (156, 88, 78)), (185, (206, 134, 104)), (225, (240, 188, 146)), (255, (255, 232, 206))]
BRONZE = [(0, (10, 5, 12)), (40, (30, 16, 26)), (85, (66, 40, 46)), (125, (112, 74, 66)), (160, (160, 112, 90)), (195, (214, 164, 124)), (228, (250, 218, 176)), (255, (255, 246, 228))]
STEEL = [(0, (8, 6, 18)), (50, (34, 30, 60)), (100, (72, 70, 112)), (150, (122, 124, 170)), (200, (184, 190, 224)), (255, (246, 248, 255))]
VOID = [(0, (6, 2, 24)), (.18, (24, 10, 84)), (.36, (62, 30, 170)), (.54, (92, 74, 246)), (.70, (112, 140, 255)), (.84, (170, 206, 255)), (1.0, (246, 252, 255))]
DUSK = [(0, (9, 2, 27)), (.18, (35, 10, 92)), (.36, (80, 29, 178)), (.54, (122, 70, 246)), (.70, (150, 130, 255)), (.84, (198, 196, 255)), (1.0, (250, 250, 255))]
VIOLET = [(0, (12, 2, 30)), (.18, (46, 10, 100)), (.36, (98, 28, 186)), (.54, (150, 66, 246)), (.70, (184, 120, 255)), (.84, (222, 186, 255)), (1.0, (254, 248, 255))]


def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


def ramp255(stops):
    """a ramp over 0..1 as one over 0..255"""
    return [(int(round(a * 255)), c) for a, c in stops]


def smooth(a, b, x):
    x = min(1.0, max(0.0, (x - a) / float(b - a)))
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------- cells
def cells(w, h, nx, ny, seed, turn=0.0, jitter=.42):
    """a broken surface that repeats every w, h: [polygon], one per seed of a jittered nx x ny grid; turn: the pieces of a
    row are pushed sideways by this share, so no joint runs through"""
    rnd = random.Random(seed)
    dx, dy = w / float(nx), h / float(ny)
    S = [[(dx * (i + .5 + rnd.uniform(-jitter, jitter) + (turn if j % 2 else 0)), dy * (j + .5 + rnd.uniform(-jitter, jitter))) for i in range(nx)] for j in range(ny)]
    out = []
    for j in range(ny):
        for i in range(nx):
            c = S[j][i]
            poly = [(c[0] - 2.2 * dx, c[1] - 2.2 * dy), (c[0] + 2.2 * dx, c[1] - 2.2 * dy), (c[0] + 2.2 * dx, c[1] + 2.2 * dy), (c[0] - 2.2 * dx, c[1] + 2.2 * dy)]
            for b in range(-2, 3):
                for a in range(-3, 4):
                    if not a and not b:
                        continue
                    q = S[(j + b) % ny][(i + a) % nx]
                    q = (q[0] + w * ((i + a) // nx), q[1] + h * ((j + b) // ny))
                    # nearer to c than to q, measured in the grid's own proportions
                    nxx, nyy = (q[0] - c[0]) / dx ** 2, (q[1] - c[1]) / dy ** 2
                    mx, my = (q[0] + c[0]) / 2, (q[1] + c[1]) / 2
                    new = []
                    for k, p in enumerate(poly):
                        r = poly[k - 1]
                        dp, dr = (p[0] - mx) * nxx + (p[1] - my) * nyy, (r[0] - mx) * nxx + (r[1] - my) * nyy
                        if (dp <= 0) != (dr <= 0):
                            t = dr / (dr - dp)
                            new.append((r[0] + (p[0] - r[0]) * t, r[1] + (p[1] - r[1]) * t))
                        if dp <= 0:
                            new.append(p)
                    poly = new
                    if len(poly) < 3:
                        break
                if len(poly) < 3:
                    break
            if len(poly) >= 3:
                out.append(poly)
    return out


def inset(poly, d):
    """the polygon with every side moved inward by d (convex)"""
    n = len(poly)
    area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n))
    s = 1 if area > 0 else -1
    L = []
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dy)
        if k < 1e-6:
            continue
        L.append((a[0] - dy / k * d * s, a[1] + dx / k * d * s, dx, dy))
    out = []
    for i in range(len(L)):
        x1, y1, a1, b1 = L[i - 1]
        x2, y2, a2, b2 = L[i]
        det = a1 * b2 - b1 * a2
        if abs(det) < 1e-9:
            out.append((x2, y2))
            continue
        t = ((x2 - x1) * b2 - (y2 - y1) * a2) / det
        out.append((x1 + a1 * t, y1 + b1 * t))
    return out


class Lum(object):
    """a brightness picture (0..255) in pixels, drawn three times as large; y downwards; `wrap`: copies of everything that
    reaches over an edge appear at the other side"""

    def __init__(self, w, h, level, wrap=(True, True), ss=3):
        Image, _, ImageDraw, _ = _pil()
        self.w, self.h, self.ss, self.wrap = w, h, ss, wrap
        self.im = Image.new('L', (w * ss, h * ss), level)
        self.d = ImageDraw.Draw(self.im)

    def shifts(self, pts, m):
        x0, x1 = min(p[0] for p in pts) - m, max(p[0] for p in pts) + m
        y0, y1 = min(p[1] for p in pts) - m, max(p[1] for p in pts) + m
        for a in ((-self.w, 0, self.w) if self.wrap[0] else (0,)):
            for b in ((-self.h, 0, self.h) if self.wrap[1] else (0,)):
                if x1 + a > 0 and x0 + a < self.w and y1 + b > 0 and y0 + b < self.h:
                    yield a, b

    def poly(self, pts, v):
        k = self.ss
        for a, b in self.shifts(pts, 0):
            self.d.polygon([((x + a) * k, (y + b) * k) for x, y in pts], fill=int(max(0, min(255, v))))

    def line(self, pts, v, width):
        """width: a number or a function of 0..1"""
        self.poly(F.band(pts, width), v)

    def image(self):
        return self.im.resize((self.w, self.h), _pil()[0].BOX)


def _edge(a, b, light=(-.55, -.83)):
    """how much the side a-b of a counter-clockwise (y down: clockwise) piece faces the light, -1..1"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    k = math.hypot(dx, dy) or 1.0
    return (dy / k) * light[0] - (dx / k) * light[1]


def shards(L, polys, seed, level=100, spread=16, gap=1.3, rim=2.6, glow=None, scale=1.0, facet=.8):
    """broken stone: each piece with its own tone, one or two breaks across it, bright worn edges towards the light and dark
    ones away from it"""
    rnd = random.Random(seed)
    for p in polys:
        area = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
        if area < 0:
            p = p[::-1]
        q = inset(p, gap)
        if len(q) < 3:
            continue
        v = level + rnd.uniform(-spread, spread)
        L.poly(q, v)
        cx, cy = sum(a for a, _ in q) / len(q), sum(b for _, b in q) / len(q)
        if rnd.random() < facet and len(q) > 3:                 # a break: the far half lies in the shade
            i = rnd.randrange(len(q))
            j = (i + len(q) // 2) % len(q)
            t, s = rnd.uniform(.25, .75), rnd.uniform(.25, .75)
            a = tuple(q[i][k] + (q[(i + 1) % len(q)][k] - q[i][k]) * t for k in (0, 1))
            b = tuple(q[j][k] + (q[(j + 1) % len(q)][k] - q[j][k]) * s for k in (0, 1))
            half = [a] + [q[(i + 1 + k) % len(q)] for k in range((j - i) % len(q))] + [b]
            m = (sum(x for x, _ in half) / len(half) - cx) * .55 + (sum(y for _, y in half) / len(half) - cy) * .83
            L.poly(half, v + (-1 if m > 0 else 1) * rnd.uniform(9, 20))
            L.line([a, ((a[0] + b[0]) / 2 + rnd.uniform(-2, 2) * scale, (a[1] + b[1]) / 2 + rnd.uniform(-2, 2) * scale), b], v + rnd.uniform(22, 40), F.taper(1.3 * scale, .3, .3))
        for w, k in ((rim * 2.1, .40), (rim, 1.0)):
            for i in range(len(q)):
                a, b = q[i], q[(i + 1) % len(q)]
                e = _edge(a, b)
                if math.hypot(a[0] - b[0], a[1] - b[1]) < 2:
                    continue
                n = (-(b[1] - a[1]), b[0] - a[0])
                z = math.hypot(*n)
                n = (n[0] / z * w / 2, n[1] / z * w / 2)
                val = v + (e * 62 if e > 0 else e * 34) * k
                L.line([(a[0] + n[0], a[1] + n[1]), ((a[0] + b[0]) / 2 + n[0] * rnd.uniform(.6, 1.3), (a[1] + b[1]) / 2 + n[1] * rnd.uniform(.6, 1.3)), (b[0] + n[0], b[1] + n[1])], val, F.taper(w, w * .35, w * .35))


def tnoise(w, h, cx, cy, seed, lo=0, hi=255):
    """tile_noise as an L image"""
    Image = _pil()[0]
    im = Image.new('L', (w, h))
    im.putdata([int(lo + (hi - lo) * max(0.0, min(1.0, v))) for r in HE.tile_noise(w, h, cx, cy, seed) for v in r])
    return im


def two(lum, a, b, mix):
    """a brightness picture through two ramps, mixed by an L image"""
    Image = _pil()[0]
    return Image.composite(TA.ramp(lum, b), TA.ramp(lum, a), mix)


def grit(lum, w, h, seed, k=1.0):
    """fine strokes and grain over a brightness picture"""
    n = [tnoise(w, h, max(2, w // a), max(2, h // b), seed + i) for i, (a, b) in enumerate(((46, 30), (13, 9), (5, 3)))]
    return TA.to_l(TA.calc(lambda q: q['l'] + ((q['a'] - 128.0) * .16 + (q['b'] - 128.0) * .15 + (q['c'] - 128.0) * .13) * k, l=lum.convert('F'), a=n[0].convert('F'), b=n[1].convert('F'), c=n[2].convert('F')))


def chisel(L, polys, seed, level=100, spread=14, gap=1.3, rim=2.4, cut=26, scale=1.0, edge=60):
    """hewn stone: every piece rises to a ridge or a peak; its faces take the light by the way they lean, their edges are worn
    bright towards it"""
    rnd = random.Random(seed)
    for p in polys:
        if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) < 0:
            p = p[::-1]
        q = inset(p, gap)
        if len(q) < 3:
            continue
        v = level + rnd.uniform(-spread, spread)
        cx, cy = sum(a for a, _ in q) / len(q), sum(b for _, b in q) / len(q)
        far = q[rnd.randrange(len(q))]
        t = rnd.uniform(-.1, .5)
        top = (cx + (far[0] - cx) * t, cy + (far[1] - cy) * t)
        far = q[rnd.randrange(len(q))]
        t = rnd.uniform(.0, .55)
        top2 = (cx + (far[0] - cx) * t, cy + (far[1] - cy) * t)     # the ridge runs from top to top2
        n = len(q)
        tone = []
        for i in range(n):
            a, b = q[i], q[(i + 1) % n]
            e = _edge(a, b)
            tone.append(v + e * cut + rnd.uniform(-5, 5))
            near = min((top, top2), key=lambda z: math.hypot(z[0] - (a[0] + b[0]) / 2, z[1] - (a[1] + b[1]) / 2))
            L.poly([a, b, near], tone[-1])
            L.poly([a, b, ((top[0] + top2[0]) / 2, (top[1] + top2[1]) / 2)], tone[-1])
        for i in range(n):                                      # the edges between the faces
            a = q[i]
            near = min((top, top2), key=lambda z: math.hypot(z[0] - a[0], z[1] - a[1]))
            d = tone[i] - tone[i - 1]
            L.line([a, ((a[0] + near[0]) / 2 + rnd.uniform(-1.5, 1.5) * scale, (a[1] + near[1]) / 2 + rnd.uniform(-1.5, 1.5) * scale), near], max(tone[i], tone[i - 1]) + (20 if abs(d) > 9 else 7), F.taper(1.5 * scale, .7, .2))
        for i in range(n):
            a, b = q[i], q[(i + 1) % n]
            k = math.hypot(a[0] - b[0], a[1] - b[1])
            if k < 3:
                continue
            e = _edge(a, b)
            m = (-(b[1] - a[1]) / k, (b[0] - a[0]) / k)
            for w, z in ((rim * 2.0, .35), (rim, 1.0)):
                val = v + (e * edge if e > 0 else e * 30) * z
                L.line([(a[0] + m[0] * w / 2, a[1] + m[1] * w / 2), ((a[0] + b[0]) / 2 + m[0] * w * rnd.uniform(.3, .75), (a[1] + b[1]) / 2 + m[1] * w * rnd.uniform(.3, .75)), (b[0] + m[0] * w / 2, b[1] + m[1] * w / 2)], val, F.taper(w, w * .3, w * .3))


_made = {}


def rock(size=512):
    """shale: great leaning plates with splinters broken out of them, violet and blue by turns"""
    if 'rock' in _made:
        return _made['rock']
    L = Lum(size, size, 10)
    chisel(L, cells(size, size, 4, 9, 11, .5, .46), 12, 84, 15, 1.7, 3.6, 24)
    rnd = random.Random(5)
    for p in cells(size, size, 9, 21, 23, .5, .46):             # splinters, cracks and seams inside the plates
        r = rnd.random()
        c = (sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p))
        if r < .24:
            chisel(L, [[(c[0] + (a - c[0]) * .86, c[1] + (b - c[1]) * .86) for a, b in p]], rnd.randrange(9999), 86 + rnd.uniform(-12, 22), 4, .8, 2.0, 22, .7)
        elif r < .60:
            i = rnd.randrange(len(p))
            a, b = p[i], p[(i + 1) % len(p)]
            m = ((a[0] + b[0]) / 2 + rnd.uniform(-5, 5), (a[1] + b[1]) / 2 + rnd.uniform(-4, 4))
            L.line([a, m, b], 20, F.taper(1.8, .2, .2))
            L.line([(a[0] + 1.2, a[1] + 1.5), (m[0] + 1.2, m[1] + 1.5), (b[0] + 1.2, b[1] + 1.5)], 132, F.taper(1.0, .1, .1))
    lum = grit(L.image(), size, size, 31, .8)
    mix = tnoise(size, size, 4, 4, 77).point([int(255 * smooth(90, 175, i)) for i in range(256)])
    _made['rock'] = two(lum, STONE, SLATE, mix)
    return _made['rock']


# --------------------------------------------------------------------------- crystal
def crystal(size=256):
    """four facets side by side, dark to bright: deep below, clear light at the tip, bright edges, a few inner breaks"""
    Image, ImageChops, ImageDraw, ImageFilter = _pil()
    im = Image.new('RGB', (size, size))
    cw = size // 4
    k = 3
    for c, (stops, lo, hi) in enumerate(((VOID, .06, .46), (VOID, .16, .62), (DUSK, .24, .76), (VOID, .34, .92))):
        px = Image.new('F', (cw, size))
        n = HE.tile_noise(cw, size, 3, 7, 40 + c)
        m = HE.tile_noise(cw, size, 5, 16, 60 + c)
        d = []
        for y in range(size):
            v = 1 - (y + .5) / size                             # 0 at the root
            for x in range(cw):
                u = abs((x + .5) / cw * 2 - 1)
                t = lo + (hi - lo) * (v ** 1.25 * .95 + .05) + .16 * (n[y][x] - .5) + .10 * (m[y][x] - .5)
                t += .15 * smooth(.72, 1.0, u) * (.35 + v)
                d.append(max(0.0, min(1.0, t)) * 255)
        px.putdata(d)
        L = Lum(cw, size, 0, (False, False))
        rnd = random.Random(80 + c)
        for i in range(7):                                      # breaks inside, as thin planes of light
            y0 = size * (i + rnd.uniform(.1, .9)) / 7
            a = (rnd.uniform(-2, cw * .3), y0)
            b = (rnd.uniform(cw * .6, cw + 2), y0 - rnd.uniform(-26, 40))
            L.line([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + rnd.uniform(-5, 5)), b], rnd.uniform(60, 120), F.taper(2.4, .2, .2))
            L.poly([a, b, (b[0], b[1] + rnd.uniform(8, 26)), (a[0], a[1] + rnd.uniform(3, 12))], rnd.uniform(12, 34))
        q = TA.to_l(TA.calc(lambda z: z['a'] + z['b'] * .55, a=px, b=L.image().convert('F')))
        im.paste(TA.ramp(q, ramp255(stops)), (c * cw, 0))
    return im


# --------------------------------------------------------------------------- light
def _polar(size, fn):
    """an L image from fn(radius 0..1 and beyond, angle in turns)"""
    Image = _pil()[0]
    im = Image.new('L', (size, size))
    d = []
    for y in range(size):
        for x in range(size):
            u, v = (x + .5) / size * 2 - 1, 1 - (y + .5) / size * 2
            d.append(int(255 * max(0.0, min(1.0, fn(math.hypot(u, v), math.atan2(v, u) / (2 * math.pi) % 1.0)))))
    im.putdata(d)
    return im


HOLE = .40                              # radius of the black disc in the halo's picture


def halo(size=256):
    """what is seen of a singularity: nothing inside, a hard bright rim, fading light with thin rays around it"""
    n = HE.tile_noise(256, 32, 23, 3, 5)
    m = HE.tile_noise(256, 32, 9, 2, 6)

    def fn(r, a):
        i = int(a * 256) % 256
        k = (r - HOLE) / (1 - HOLE)
        if r < HOLE - .035:
            return 0
        rim = math.exp(-((r - HOLE - .012) / .026) ** 2)
        if k < 0:
            return rim
        ray = .55 + .9 * (n[8][i] - .5) + .5 * (m[8][i] - .5)
        glow = .62 * math.exp(-k * 4.6) + .30 * math.exp(-k * 1.9) * max(0, ray)
        return min(1.0, rim + glow) * (1 - smooth(.72, 1.0, r))
    q = _polar(size, fn)
    return TA.ramp(q, [(0, (0, 0, 0)), (28, (22, 8, 62)), (80, (56, 34, 170)), (140, (84, 104, 252)), (200, (132, 190, 255)), (255, (240, 252, 255))])


def whirl(size=256):
    """the disc of light that falls into it, seen from above: arms that wind inwards, empty in the middle"""
    n = HE.tile_noise(256, 128, 14, 9, 15)
    m = HE.tile_noise(256, 128, 40, 14, 16)

    def fn(r, a):
        if r > 1:
            return 0
        w = (a + .62 * math.log(max(.05, r)) + 1) % 1.0         # wound up
        i, j = int(w * 256) % 256, int(r * 127)
        arm = .5 + .5 * math.cos(2 * math.pi * 3 * w)
        v = (.16 + .62 * arm ** 1.8) * (.35 + 1.2 * n[j][i]) + .35 * max(0, m[j][i] - .55)
        return v * smooth(.14, .34, r) * (1 - smooth(.55, 1.0, r)) * 1.25
    return TA.ramp(_polar(size, fn), [(0, (0, 0, 0)), (40, (26, 8, 74)), (96, (74, 34, 190)), (150, (100, 100, 252)), (205, (150, 190, 255)), (255, (244, 250, 255))])


def light(size=512):
    Image = _pil()[0]
    im = Image.new('RGB', (size, size))
    cw = size // 8
    look = ((VOID, .30, .92), (VIOLET, .34, .86), (VOID, .20, .62), (VIOLET, .55, 1.0))
    for c, (stops, vein, gain) in enumerate(look):              # four streams, black at their sides
        a, b, d = HE.tile_noise(cw, size, 3, 7, 131 + 7 * c), HE.tile_noise(cw, size, 9, 5, 132 + 7 * c), HE.tile_noise(cw, size, 15, 24, 133 + 7 * c)
        e = HE.tile_noise(8, size, 2, 5, 134 + 7 * c)
        q = Image.new('L', (cw, size))
        z = []
        for y in range(size):
            off = (e[y][0] - .5) * .5
            for x in range(cw):
                t = (x + .5) / cw * 2 - 1
                s = t - off * (1 - t * t)
                body = max(0.0, 1 - t * t)
                v = body ** 1.3 * .30 + .55 * math.exp(-(s / vein) ** 2) * (.4 + .9 * a[y][x]) + .42 * max(0, 1 - abs(b[y][x] - .5) / .08) * body + .25 * max(0, d[y][x] - .62) * body
                z.append(int(255 * max(0.0, min(1.0, v * gain * smooth(0, .35, 1 - abs(t))))))
        q.putdata(z)
        im.paste(TA.ramp(q, [(0, (0, 0, 0))] + ramp255(stops)[1:]), (c * cw, 0))
    im.paste(halo(size // 2), (size // 2, 0))
    im.paste(whirl(size // 2), (size // 2, size // 2))
    return im


def deep(size=256):
    """the place behind a portal: slow bands of mist, thin threads, stars"""
    Image, ImageChops, ImageDraw, ImageFilter = _pil()
    im = HE.core_art(size, 21, [(0, (4, 2, 16)), (.25, (16, 8, 58)), (.45, (44, 18, 122)), (.62, (76, 48, 204)), (.78, (104, 118, 250)), (.92, (176, 206, 255)), (1.0, (244, 250, 255))], .06, .50)
    L = Lum(size, size, 0)
    rnd = random.Random(9)
    for _ in range(150):
        x, y, r = rnd.uniform(0, size), rnd.uniform(0, size), rnd.choice((.5, .6, .8, .8, 1.2))
        L.poly([(x + r * math.cos(math.pi * k / 3), y + r * math.sin(math.pi * k / 3)) for k in range(6)], rnd.uniform(110, 255))
    for _ in range(9):
        x, y, r = rnd.uniform(0, size), rnd.uniform(0, size), rnd.uniform(4, 7)
        L.poly([(x + (r if k % 2 == 0 else .8) * math.cos(math.pi * k / 4), y + (r if k % 2 == 0 else .8) * math.sin(math.pi * k / 4)) for k in range(8)], 255)
    s = L.image()
    im = ImageChops.add(im, Image.merge('RGB', (s.point([int(i * .86) for i in range(256)]), s.point([int(i * .92) for i in range(256)]), s)))
    return im


# --------------------------------------------------------------------------- the fittings
SIZE = 1024
# region: (x, y, width, height) in pixels from the upper left corner; the strips are as wide as the picture and all but the
# first two repeat sideways
REG = {
    'shell': (0, 0, 1024, 150),         # a blade's outer face: root to tip, inner edge (top) to thorned edge
    'vein': (0, 150, 1024, 96),         # its inner face: broken crystal
    'fringe': (0, 246, 1024, 60),       # stone (top) that breaks open over crystal (bottom)
    'bronze': (0, 306, 1024, 64),       # a bar's profile, there (and back)
    'signs': (0, 370, 1024, 40),        # burning signs between bronze lines
    'steps': (0, 410, 1024, 64),        # tread (top 40) and riser
    'floor': (0, 584, 440, 440),        # a quarter of the ritual floor, its middle at the lower left corner
    'banner': (444, 478, 160, 320),
    'door': (608, 478, 200, 260),
    'sword': (812, 478, 96, 380),
    'star': (912, 478, 108, 108),       # thorned stars and studs
    'eye': (912, 590, 108, 108),        # the eye over a gate
    'orb': (912, 702, 52, 52),
    'black': (968, 702, 24, 24),
    'glow': (996, 702, 24, 24),         # plain light
    'bone': (0, 478, 200, 102),         # teeth and claws: root (left) to tip
    'hide': (204, 478, 236, 102),       # leather and cloth of the wares
    'gold': (444, 802, 220, 222),       # gold in the rock
    'plate': (668, 742, 140, 116),      # a smooth plate of bronze with an engraved border
    'scroll': (668, 862, 356, 162),     # pages with signs
}
_g = {}


def uv(name, u, v, edge=1.2):
    """place in the fittings: u, v in 0..1 of the region, v downwards; the strips take any u"""
    x, y, w, h = REG[name]
    if w == SIZE and name not in ('shell', 'vein'):
        return (u * w / SIZE, (y + edge + (h - 2 * edge) * v) / SIZE)
    return ((x + edge + (w - 2 * edge) * u) / SIZE, (y + edge + (h - 2 * edge) * v) / SIZE)


GLYPHS = [      # signs of the Void in a box of -1..1: [polyline]
    [[(-.8, 0), (-.3, .55), (.3, .55), (.8, 0), (.3, -.55), (-.3, -.55), (-.8, 0)], [(0, .25), (0, -.25)], [(0, .55), (0, 1)], [(0, -.55), (0, -1)]],
    [[(-.55, 1), (-.15, .4), (-.15, -.4), (-.55, -1)], [(.55, 1), (.15, .4), (.15, -.4), (.55, -1)], [(-.9, 0), (-.4, 0)], [(.4, 0), (.9, 0)]],
    [[(-.7, .9), (.1, .35), (-.3, -.1), (.7, -.9)], [(.7, .9), (.35, .3)], [(-.7, -.9), (-.35, -.3)]],
    [[(0, 1), (0, -1)], [(-.75, .8), (-.6, .1), (0, -.2), (.6, .1), (.75, .8)], [(-.4, -.7), (.4, -.7)]],
    [[(.7, .75), (0, 1), (-.7, .55), (-.75, -.3), (-.2, -.85), (.5, -.75)], [(-.1, .1), (.8, .1)], [(.35, .5), (.8, .1), (.35, -.3)]],
    [[(-.8, -.9), (0, .1), (.8, -.9)], [(-.55, .1), (0, .9), (.55, .1)], [(0, -.5), (0, -1)]],
    [[(-.85, .5), (0, .95), (.85, .5)], [(-.5, .1), (0, .4), (.5, .1), (0, -.25), (-.5, .1)], [(0, -.25), (0, -1)], [(-.4, -.7), (.4, -.7)]],
    [[(0, 1), (.22, .22), (1, 0), (.22, -.22), (0, -1), (-.22, -.22), (-1, 0), (-.22, .22), (0, 1)]],
]


class Pane(object):
    """a region being painted: a sheet in its pixels (y upwards) at twice their number, and what of it shines"""

    def __init__(self, name, base=(12, 9, 22), margin=0):
        self.name = name
        _, _, w, h = REG[name]
        self.w, self.h, self.m = w, h, margin
        self.sh = F.Sheet(-margin, 0, w + margin, h, 2, base)
        self.sh.alpha = _pil()[0].new('L', self.sh.size, 255)
        self.light = _pil()[0].new('RGB', self.sh.size, (0, 0, 0))

    def lum(self, fn, level=60):
        """a brightness picture of the whole pane: fn(Lum) paints it in pixels, y downwards from the top, x from 0"""
        Image = _pil()[0]
        L = Lum(self.w, self.h, level, (self.m > 0, False))
        fn(L)
        im = L.image()
        if self.m:
            big = Image.new('L', (self.w + 2 * self.m, self.h))
            for x in (self.m - self.w, self.m, self.m + self.w):
                big.paste(im, (x, 0))
            im = big
        return im.resize(self.sh.size, Image.BICUBIC)

    def full(self):
        return _pil()[0].new('L', self.sh.size, 255)

    def rect(self, x0, y0, x1, y1):
        return self.sh.mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def bronze(self, m, seed, depth=2.2, level=140, gain=1.1, shadow=True, grain=7):
        self.sh.metal(m, BRONZE, depth, gain * 1.25, level - 8, grain, shadow, seed)
        self.sh.sheen(m, 60, 7.0, .22, seed + 3)
        self.dark(m)

    def dark(self, m):
        """nothing shines where m is"""
        self.light.paste((0, 0, 0), (0, 0), m)

    def burn(self, m, size, colour=(76, 74, 255), hot=(214, 230, 255), k=1.0):
        """light in the shape of m with a glow around it"""
        Image, ImageChops, _, ImageFilter = _pil()
        soft = m.filter(ImageFilter.GaussianBlur(size * self.sh.dpu)).point([min(255, int(i * 1.7 * k)) for i in range(256)])
        thin = m.filter(ImageFilter.GaussianBlur(max(.5, size * .16 * self.sh.dpu)))
        c = Image.new('RGB', self.sh.size)
        c.paste(colour, (0, 0), soft)
        c.paste(hot, (0, 0), thin)
        self.light = ImageChops.lighter(self.light, c)
        self.sh.put(soft.point([int(i * .75) for i in range(256)]), tuple(int(x * .8) for x in colour))
        self.sh.put(thin, hot)

    def signs(self, places, size, seed=0, wide=.17, turn=None, k=1.0):
        """burning signs at [(x, y)]"""
        q = []
        for i, (x, y) in enumerate(places):
            a = math.radians(turn[i]) if turn else 0
            for l in GLYPHS[(i * 3 + seed) % len(GLYPHS)]:
                q.append(([(x + (p * math.cos(a) - r * math.sin(a)) * size, y + (p * math.sin(a) + r * math.cos(a)) * size) for p, r in l], size * wide))
        m = self.sh.strokes(q)
        self.sh.etch(m.filter(_pil()[3].MaxFilter(5)), .8)
        self.burn(m, size * .42, k=k)
        return m

    def done(self):
        """(RGBA image, light) in the region's size"""
        Image = _pil()[0]
        im, li = self.sh.image(), self.light
        if self.m:
            box = (self.m * 2, 0, (self.m + self.w) * 2, self.h * 2)
            im, li = im.crop(box), li.crop(box)
        return im.resize((self.w, self.h), Image.BOX), li.resize((self.w // 2, self.h // 2), Image.BOX)


def _mix_in(p, lum, stops, mask):
    p.sh.rgb.paste(TA.ramp(lum, stops), (0, 0), mask)


def _shell():
    """the outer face of a blade: a ridge from root to tip, ribs from it to every thorn, plates between them that overlap
    towards the tip; dark at the root, the violet of the deep at the tip, the thorned edge worn to rust"""
    Image, ImageChops, _, ImageFilter = _pil()
    p = Pane('shell')
    w, h = p.w, p.h
    ridge = lambda x: h * (.40 - .05 * math.sin(x / w * 3.1))
    rnd = random.Random(3)
    ribs = [w * (.02 + .98 * (i / 13.0) ** .94) for i in range(14)]
    cracks = []

    def paint(L):
        for side in (0, 1):                                     # towards the inner edge, towards the thorned one
            for i, (a, b) in enumerate(zip([-90] + ribs, ribs + [w + 60])):
                lean = 62 if side else 34
                cuts = [0, rnd.uniform(.40, .62), 1.0] if side else [0, 1.0]
                y1 = h + 2 if side else -2
                at = lambda x, f: (x + lean * f ** 1.5, ridge(x) + (y1 - ridge(x)) * f)
                for c0, c1 in zip(cuts, cuts[1:]):
                    j = rnd.uniform(-7, 7)
                    q = [at(a, c0), at((a + b) / 2, c0 + (.02 if c0 else 0)), at(b, c0), at(b + 2, (c0 + c1) / 2), at(b, c1), at((a + b) / 2 + j, c1 + (.05 if c1 < 1 else 0)), at(a, c1), at(a + 2, (c0 + c1) / 2)]
                    chisel(L, [q], rnd.randrange(9999), 92 + (10 if side else -14) + rnd.uniform(-9, 9), 4, 1.5, 3.4, 20, 1.0, 66)
                    if c0 == 0 and rnd.random() < (.85 if not side else .30):
                        x0 = a + rnd.uniform(.2, .8) * (b - a)
                        n = 5
                        cracks.append([at(x0 + rnd.uniform(-7, 7) * k / n, f) for k, f in ((k, k / float(n) * rnd.uniform(.5, .95)) for k in range(n + 1))])
        for i in range(34):                                     # grain that runs with it
            x, f = rnd.uniform(0, w), rnd.uniform(-.9, .9)
            y = lambda x: ridge(x) + f * (h - ridge(x) if f > 0 else ridge(x))
            L.line([(x + k * 11, y(x + k * 11) + rnd.uniform(-.8, .8)) for k in range(rnd.randrange(4, 10))], rnd.choice((40, 46, 128, 136)), F.taper(1.0, .1, .1))
        for x in ribs:                                          # the ribs themselves
            q = [(x + 62 * f ** 1.5, ridge(x) + (h + 2 - ridge(x)) * f) for f in (0, .2, .4, .6, .8, 1.0)]
            L.line([(a + 2.6, b + 1) for a, b in q], 26, lambda f: 3.0)
            L.line(q, 150, lambda f: 3.4 - .8 * f)
            L.line([(a - .9, b - .6) for a, b in q], 196, lambda f: 1.3)
        L.line([(x, ridge(x) + 3.4) for x in range(-10, w + 11, 10)], 30, 3.0)
        L.line([(x, ridge(x)) for x in range(-10, w + 11, 10)], 158, 4.6)
        L.line([(x, ridge(x) - 1.2) for x in range(-10, w + 11, 10)], 204, 1.6)
    lum = grit(p.lum(paint, 20), p.sh.size[0], p.sh.size[1], 5, .7)
    W, H = p.sh.size
    p.sh.rgb = two(lum, STONE, SLATE, tnoise(W, H, 9, 2, 6).point([int(255 * smooth(90, 175, i)) for i in range(256)]))
    grad = Image.new('L', (W, 1))
    grad.putdata([int(235 * smooth(.46, 1.0, x / float(W))) for x in range(W)])
    PURPLE = [(0, (9, 3, 28)), (45, (40, 14, 88)), (95, (82, 36, 160)), (140, (122, 66, 220)), (185, (164, 116, 252)), (225, (206, 178, 255)), (255, (244, 236, 255))]
    _mix_in(p, lum, PURPLE, grad.resize((W, H)))
    edge = Image.new('L', (1, H))
    edge.putdata([int(230 * smooth(.80, 1.0, y / float(H)) + 120 * smooth(.95, 1.0, 1 - y / float(H))) for y in range(H)])
    _mix_in(p, lum, RUST, ImageChops.multiply(edge.resize((W, H)), tnoise(W, H, 60, 5, 8, 90, 255)))
    m = p.sh.strokes([([(x, h - y) for x, y in c], F.taper(2.3, 1.6, .2)) for c in cracks])
    p.burn(m, 4.0, k=.9)
    return p.done()


def _vein():
    """the inner face: crystal laid bare, dark at the root, blazing at the tip"""
    Image, ImageChops, _, _ = _pil()
    p = Pane('vein')
    w, h = p.w, p.h
    rnd = random.Random(14)
    L = Lum(w, h, 40, (False, False))
    chisel(L, cells(w, h, 22, 3, 15, .5, .44), 16, 104, 26, .9, 2.6, 34, 1.0, 70)
    lum = L.image().resize(p.sh.size, Image.BICUBIC)
    W, H = p.sh.size
    lift = Image.new('F', (W, H))
    lift.putdata([(-46 + 100 * (x / float(W)) ** 1.1) + 34 * math.sin(math.pi * y / H) for y in range(H) for x in range(W)])
    q = TA.to_l(TA.calc(lambda z: z['a'] * .80 + z['b'], a=lum.convert('F'), b=lift))
    p.sh.rgb = two(q, ramp255(VOID), ramp255(DUSK), tnoise(W, H, 12, 2, 17))
    p.light = Image.blend(Image.new('RGB', p.sh.size), p.sh.rgb, .34)
    return p.done()


def _fringe():
    """where the stone ends: plates with rusty, splintered rims over blazing crystal; repeats sideways"""
    Image, ImageChops, _, ImageFilter = _pil()
    p = Pane('fringe', margin=64)
    w, h = p.w, p.h
    rnd = random.Random(33)
    base = p.lum(lambda L: chisel(L, cells(w, h, 34, 2, 34, .5), 35, 142, 24, .7, 2.2, 34, 1.0, 70), 90)
    p.sh.rgb = TA.ramp(base, ramp255(VOID))
    p.light = Image.blend(Image.new('RGB', p.sh.size), p.sh.rgb, .34)
    teeth = []
    x = 0.0
    while x < w - 14:
        b = min(w, x + rnd.uniform(20, 46))
        if w - b < 14:
            b = w
        teeth.append((x, b, rnd.uniform(.50, .82), rnd.uniform(.3, .7)))
        x = b
    shapes = []
    for a, b, d, k in teeth:
        for o in (-w, 0, w):
            shapes.append([(a + o - .4, h + 1), (a + o - .4, h * (1 - .34)), (a + (b - a) * k * .6 + o, h * (1 - d * .8)), (a + (b - a) * k + o, h * (1 - d)), (a + (b - a) * (.5 + k * .5) + o, h * (1 - .42)), (b + o + .4, h * (1 - .34)), (b + o + .4, h + 1)])
    m = p.sh.mask(*shapes)
    p.sh.shadow(m, 2.4, .9, 0, -2.0)
    p.light = ImageChops.multiply(p.light, Image.merge('RGB', (m.filter(ImageFilter.GaussianBlur(5)).point([255 - int(i * .75) for i in range(256)]),) * 3))
    stone = p.lum(lambda L: chisel(L, cells(w, h, 20, 2, 36, .5), 37, 92, 14, 1.2, 2.8, 24), 20)
    near = Image.new('L', p.sh.size)
    r = m.filter(ImageFilter.GaussianBlur(9)).point([int(255 * (1 - smooth(120, 250, i))) for i in range(256)])
    lit = TA.to_l(TA.calc(lambda z: z['a'] + z['r'] * .30, a=stone.convert('F'), r=r.convert('F')))
    face = Image.composite(TA.ramp(lit, RUST), TA.ramp(stone, STONE), r)
    p.sh.rgb.paste(face, (0, 0), m)
    lines = []
    for a, b, d, k in teeth:                                    # the broken rim catches the light from below
        for o in (-w, 0, w):
            lines.append(([(a + o, h * (1 - .34)), (a + (b - a) * k * .6 + o, h * (1 - d * .8)), (a + (b - a) * k + o, h * (1 - d))], 1.8))
            lines.append(([(a + (b - a) * k + o, h * (1 - d)), (a + (b - a) * (.5 + k * .5) + o, h * (1 - .42)), (b + o, h * (1 - .34))], 1.2))
    p.sh.put(ImageChops.multiply(p.sh.strokes(lines), m), (255, 206, 168))
    p.light = ImageChops.multiply(p.light, Image.merge('RGB', (m.point([255 - i for i in range(256)]),) * 3))
    return p.done()


def _bronze():
    """a bar of old bronze unrolled: a lit rim, a hollow, the face with its cut line and notches, the keel of the back"""
    Image = _pil()[0]
    p = Pane('bronze', margin=64)
    w, h = p.w, p.h
    # brightness across the bar, from the top of the strip (its outer edge) downwards
    look = [(0, 218), (4, 236), (8, 150), (11, 58), (14, 40), (16, 128), (19, 176), (26, 150), (34, 116), (44, 92), (50, 74), (53, 34), (55, 120), (60, 150), (64, 96)]

    def paint(L):
        for y in range(h):
            for (a, u), (b, v) in zip(look, look[1:]):
                if a <= y < b:
                    k = u + (v - u) * (y - a) / float(b - a)
            L.poly([(-1, y), (w + 1, y), (w + 1, y + 1.2), (-1, y + 1.2)], k)
        rnd = random.Random(41)
        for _ in range(150):                                    # scratches that run along it
            x, y = rnd.uniform(0, w), rnd.uniform(16, h - 2)
            L.line([(x, y), (x + rnd.uniform(14, 70), y + rnd.uniform(-1, 1))], rnd.choice((52, 60, 186, 206)), F.taper(.8, .1, .1))
        n = 16
        s_ = w / float(n)
        for k in range(n):                                      # segments with worn, bright shoulders
            x = s_ * k
            L.line([(x, 14), (x, 53)], 26, 2.2)
            L.line([(x + 2.4, 15), (x + 2.4, 52)], 214, 1.7)
            L.line([(x - 2.4, 15), (x - 2.4, 52)], 150, 1.2)
            c = x + s_ / 2
            for r in (1, -1):                                   # engraved barbs
                L.line([(c + r * 25, 22), (c + r * 13, 33), (c + r * 25, 44)], 36, F.taper(2.2, .4, .4))
                L.line([(c + r * 25 + 1.4, 23.2), (c + r * 13 + 1.6, 34), (c + r * 25 + 1.4, 45)], 196, F.taper(1.0, .2, .2))
            L.poly([(c - 9, 33), (c, 22), (c + 9, 33), (c, 44)], 30)
            L.poly([(c - 7, 33), (c, 24.6), (c + 7, 33)], 226)
            L.poly([(c - 7, 33), (c, 41.4), (c + 7, 33)], 118)
    lum = grit(p.lum(paint, 100), p.sh.size[0], p.sh.size[1], 42, .35)
    p.sh.rgb = TA.ramp(lum, BRONZE)
    return p.done()


def _signs():
    p = Pane('signs', margin=64)
    w, h = p.w, p.h
    p.sh.rgb = TA.ramp(grit(p.lum(lambda L: chisel(L, cells(w, h, 26, 1, 44), 45, 58, 7, 1.0, 1.8, 10, 1.0, 30), 20), p.sh.size[0], p.sh.size[1], 46, .6), STONE)
    p.bronze(p.sh.mask([(-70, 0), (w + 70, 0), (w + 70, 4.6), (-70, 4.6)], [(-70, h - 4.6), (w + 70, h - 4.6), (w + 70, h), (-70, h)]), 47, 1.2, 150)
    n = 24
    p.signs([((k + .5) * w / n, h / 2.0) for k in range(-1, n + 1)][0:0] + [((k % n + .5) * w / n + (w if k >= n else -w if k < 0 else 0), h / 2.0) for k in range(-1, n + 1)][1:-1], 11.0)
    return p.done()


def _steps():
    """a tread with a worn nosing (top 40), a riser with studs"""
    p = Pane('steps', margin=64)
    w, h = p.w, p.h

    def paint(L):
        n = 13
        chisel(L, [[(w * k / n, -4), (w * (k + 1) / n, -4), (w * (k + 1) / n + 3, 33), (w * k / n - 3, 33)] for k in range(n)], 51, 104, 9, 1.0, 2.6, 9, 1.0, 44)
        L.poly([(-9, 33), (w + 9, 33), (w + 9, 41), (-9, 41)], 170)
        L.line([(x, 34 + (x * 7 % 5) * .3) for x in range(-8, w + 9, 8)], 214, 2.2)
        L.line([(x, 40.4) for x in (-8, w + 8)], 26, 1.6)
        chisel(L, [[(w * (k + .5) / n, 42), (w * (k + 1.5) / n, 42), (w * (k + 1.5) / n, 66), (w * (k + .5) / n, 66)] for k in range(-1, n)], 52, 60, 6, 1.0, 1.6, 6, 1.0, 28)
    p.sh.rgb = two(grit(p.lum(paint, 20), p.sh.size[0], p.sh.size[1], 53, .7), STONE, SLATE, tnoise(p.sh.size[0], p.sh.size[1], 9, 2, 54))
    p.bronze(p.sh.mask(*[[(x - 5, 11), (x, 18), (x + 5, 11), (x, 4)] for x in [w * (k + .5) / 13.0 for k in range(-1, 14)]]), 55, 1.4, 168)
    return p.done()


def _floor():
    """a quarter of the ritual floor: slabs that run out from a dark eye, fine webbed lines across them, a broken ring of
    bronze with thorned stars, signs, cracks with light in them"""
    Image, ImageChops, _, ImageFilter = _pil()
    p = Pane('floor')
    w = p.w
    P = lambda r, a: (r * w * math.cos(math.radians(a)), r * w * math.sin(math.radians(a)))
    rnd = random.Random(61)
    seams = [.135, .235, .43, .66, .90, 1.16, 1.45]

    def paint(L):
        for j, (r0, r1) in enumerate(zip(seams, seams[1:])):
            n = (2, 3, 5, 6, 8, 9)[j]
            for k in range(n):
                a0, a1 = 90.0 * k / n, 90.0 * (k + 1) / n
                if j % 2:                                       # joints out of line, alike on both sides of the mirror
                    a0, a1 = max(0, a0 - 45.0 / n), a1 - 45.0 / n
                    if k == n - 1:
                        a1 = 90
                sag = .018 + .010 * j
                arc = lambda r, x0, x1: [P(r - sag * math.sin(math.pi * i / 4.0), x0 + (x1 - x0) * i / 4.0) for i in range(5)]
                q = arc(r0, a0, a1) + arc(r1, a0, a1)[::-1]
                chisel(L, [[(x, w - y) for x, y in q]], rnd.randrange(9999), 88 + rnd.uniform(-13, 13) - 5 * j, 3, 1.5, 3.2, 11, 1.0, 50)
        for i in range(26):                                     # fine rays and webs
            a = rnd.uniform(0, 90)
            r0 = rnd.uniform(.25, .9)
            q = [P(r0 + k * .035, a + rnd.uniform(-.5, .5)) for k in range(rnd.randrange(3, 8))]
            L.line([(x, w - y) for x, y in q], rnd.choice((34, 34, 126)), F.taper(1.4, .2, .2))
    lum = grit(p.lum(paint, 14), p.sh.size[0], p.sh.size[1], 62, .8)
    p.sh.rgb = two(lum, STONE, SLATE, tnoise(p.sh.size[0], p.sh.size[1], 4, 4, 63).point([int(255 * smooth(80, 180, i)) for i in range(256)]))
    # light in the cracks
    q = []
    for a in (13, 35, 57, 79):
        r, x = .26, float(a)
        l = []
        while r < rnd.uniform(.52, .64):
            l.append(P(r, x))
            r += .034
            x += rnd.uniform(-2.6, 2.6)
        q.append((l, F.taper(3.2, 2.4, .3)))
    for a in (7, 31, 62, 84):
        r, x = .80, float(a)
        l = []
        while r < rnd.uniform(1.0, 1.25):
            l.append(P(r, x))
            r += .034
            x += rnd.uniform(-2.0, 2.0)
        q.append((l, F.taper(3.0, .4, .3)))
    p.burn(p.sh.strokes(q), 5.0, k=.8)
    # the eye in the middle
    ring = lambda r0, r1, a0=-3, a1=93, n=40: [P(r0, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [P(r1, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    p.sh.put(p.sh.mask(ring(0, .135)), (4, 2, 10))
    p.burn(p.sh.mask(ring(.098, .110)), 9.0)
    p.sh.put(p.sh.mask(ring(0, .094)), (2, 1, 6))
    p.dark(p.sh.mask(ring(0, .092)))
    m = [ring(.132, .160)]
    for a in (0, 45, 90):                                       # thorns of the inner ring
        m.append([P(.155, a - 9), P(.262, a), P(.155, a + 9)])
    for a in (22.5, 67.5):
        m.append([P(.155, a - 6), P(.205, a), P(.155, a + 6)])
    p.bronze(p.sh.mask(*m), 64, 2.4, 146)
    # the broken ring
    m = []
    for a0, a1 in ((-3, 17), (28, 62), (73, 93)):
        n = 24
        top = [P(.735 + (.020 if 0 < i < n else 0), a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        low = [P(.700, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        m.append(top + low[::-1])
    for a in (17, 28, 62, 73):                                  # its pointed ends
        s = 1 if a in (17, 62) else -1
        m.append([P(.775, a - 1.5 * s), P(.728, a + 5.4 * s), P(.672, a - 1.5 * s)])
    star = lambda r, a, s, k=.26: [(lambda c, t: (c[0] + s * w * t * math.cos(math.radians(a + 45 * i)), c[1] + s * w * t * math.sin(math.radians(a + 45 * i))))(P(r, a), 1.0 if i % 2 == 0 else k) for i in range(8)]
    for a in (0, 45, 90):
        m.append(star(.727, a, .098))
    p.bronze(p.sh.mask(*m), 65, 2.6, 146)
    p.sh.etch(p.sh.strokes([([P(.727, a0 + (a1 - a0) * i / 20.0) for i in range(21)], 1.3) for a0, a1 in ((8, 16), (30, 37), (53, 60), (74, 82))]), .8)
    g = p.sh.mask(*[star(.727, a, .030, .5) for a in (0, 45, 90)])
    p.sh.etch(g.filter(ImageFilter.MaxFilter(5)), .9)
    p.burn(g, 3.0)
    p.signs([P(.555, a) for a in (22.5, 67.5)] + [P(.965, a) for a in (22.5, 67.5)], 15.0, 2, turn=[a - 90 for a in (22.5, 67.5)] * 2)
    return p.done()


def _banner():
    """cloth in the player's colour: a bronze hem, the eye of the Void between its claws"""
    Image, ImageChops, _, ImageFilter = _pil()
    p = Pane('banner', (26, 22, 34))
    w, h = p.w, p.h
    c = w / 2.0
    sh = p.sh
    cloth = p.full()
    sh.put(cloth, F.relief(cloth, 3, [(0, (0, 0, 0)), (128, (92, 88, 104)), (255, (246, 244, 255))], 0, 126, 30, 71))
    folds = sh.strokes([(F.curve([(x, -4), (x + 4, h * .5), (x * .96 + 3, h + 4)], 12), 9) for x in (24, 58, 98, 134)])
    sh.put(folds.filter(ImageFilter.GaussianBlur(14)).point([int(i * .42) for i in range(256)]), (8, 6, 16))
    lit = sh.strokes([(F.curve([(x, -4), (x + 4, h * .5), (x * .96 + 3, h + 4)], 12), 5) for x in (40, 78, 116)])
    sh.put(lit.filter(ImageFilter.GaussianBlur(9)).point([int(i * .22) for i in range(256)]), (255, 250, 255))
    sh.clear(cloth, .16)
    web = []
    for k in range(7):                                          # webbed lines, like a wing's
        y = 26 + 44 * k
        web += [(F.curve([(8, y + 14), (c - 26, y + 3), (c, y - 9), (c + 26, y + 3), (w - 8, y + 14)], 20), 1.8)]
    web += [([(c, 0), (c, h)], 1.8), (F.curve([(c - 34, 0), (c - 30, h * .5), (c - 22, h)], 12), 1.4), (F.curve([(c + 34, 0), (c + 30, h * .5), (c + 22, h)], 12), 1.4)]
    m = sh.strokes(web).point([int(i * .55) for i in range(256)])
    sh.put(m, (14, 8, 26))
    sh.solid(m)
    y = h * .52
    claws = []
    for a0, a1 in ((58, 172), (188, 302), (318, 402)):          # a ring broken in three
        n = 26
        t = lambda i: 9.0 * max(0.0, math.sin(math.pi * i / n)) ** .6
        r = 45.0
        claws.append([(c + (r + t(i) * .5) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + (r + t(i) * .5) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)] +
                     [(c + (r - t(i) * .5) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + (r - t(i) * .5) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n, -1, -1)])
        a = math.radians((a0 + a1) / 2)
        claws.append([(c + 47 * math.cos(a - .16), y + 47 * math.sin(a - .16)), (c + 72 * math.cos(a), y + 72 * math.sin(a)), (c + 47 * math.cos(a + .16), y + 47 * math.sin(a + .16))])
    for s, l in ((1, 128), (-1, 104)):
        claws.append([(c - 5, y + 52 * s), (c, y + l * s), (c + 5, y + 52 * s)])
        claws.append([(c - 17, y + 78 * s), (c, y + 88 * s), (c + 17, y + 78 * s), (c, y + 71 * s)])
    e = sh.mask(*claws)
    sh.shadow(e, 2.0, .8)
    p.bronze(e, 72, 1.8, 172)
    sh.solid(e)
    disc = sh.mask([(c + 24 * math.cos(math.pi * k / 20), y + 24 * math.sin(math.pi * k / 20)) for k in range(40)])
    sh.put(disc, (4, 2, 12))
    sh.solid(disc)
    rim = sh.strokes([([(c + 23 * math.cos(math.pi * k / 20), y + 23 * math.sin(math.pi * k / 20)) for k in range(41)], 3.2)])
    p.burn(rim, 4.5)
    sh.solid(rim)
    hem = sh.mask([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], hole=[[(8, 9), (w - 8, 9), (w - 8, h - 9), (8, h - 9)]])
    p.bronze(hem, 73, 2.0, 146)
    sh.solid(hem)
    sh.etch(sh.strokes([([(4, 10 + 10 * k), (4, 15 + 10 * k)], 2.2) for k in range(30)] + [([(w - 4, 10 + 10 * k), (w - 4, 15 + 10 * k)], 2.2) for k in range(30)]), .8)
    return p.done()


def _door():
    """the way in: light at the end of a dark hall behind thorned bars"""
    Image, ImageChops, _, ImageFilter = _pil()
    p = Pane('door', (4, 3, 12))
    w, h = p.w, p.h
    q = Image.new('L', p.sh.size)
    W, H = p.sh.size
    n = HE.tile_noise(W, H, 5, 6, 81)
    q.putdata([int(255 * max(0.0, min(1.0, (.10 + .62 * math.exp(-(((x / W - .5) / .30) ** 2 + ((y / H - .84) / .46) ** 2)) + .34 * (n[y][x] - .5)) * (.4 + .9 * y / H)))) for y in range(H) for x in range(W)])
    p.sh.rgb = TA.ramp(q, ramp255(VOID))
    p.light = Image.blend(Image.new('RGB', p.sh.size), p.sh.rgb, .8)
    bars = []
    for k in range(6):
        x = w * (k + .5) / 6
        bars.append([(x - 3.6, h + 2), (x + 3.6, h + 2), (x + 3.6, 40), (x + 7.5, 40), (x, 12), (x - 7.5, 40), (x - 3.6, 40)])
    for y in (h * .40, h * .70):
        bars.append([(-2, y - 4), (w + 2, y - 4), (w + 2, y + 4), (-2, y + 4)])
        for k in range(6):
            x = w * (k + .5) / 6
            bars.append([(x - 9, y), (x, y + 12), (x + 9, y), (x, y - 12)])
    m = p.sh.mask(*bars)
    p.sh.shadow(m, 5.0, .7)
    p.bronze(m, 82, 2.0, 112)
    return p.done()


BLADE = [(0, (6, 4, 22)), (45, (28, 20, 74)), (90, (62, 52, 142)), (135, (104, 104, 206)), (180, (156, 172, 244)), (220, (212, 228, 255)), (255, (250, 252, 255))]


def _sword():
    """a great blade of violet steel: ground edges, a channel of light beside them, burning signs in its groove; its tip at
    the top"""
    p = Pane('sword', (30, 28, 52))
    w, h = p.w, p.h
    c = w / 2.0
    look = [(0, 30), (.19, 22), (.205, 214), (.24, 196), (.26, 128), (.46, 104), (.62, 72), (.64, 26), (.70, 30), (.72, 236), (.80, 206), (1.0, 172)]

    def paint(L):
        for x in range(w):
            t = min(1.0, abs(x + .5 - c) / c)
            for (a, u), (b, v) in zip(look, look[1:]):
                if a <= t <= b:
                    k = u + (v - u) * (t - a) / (b - a)
            k *= 1.0 if x < c else .80
            L.poly([(x, -1), (x + 1.2, -1), (x + 1.2, h + 1), (x, h + 1)], min(255, k))
        rnd = random.Random(92)
        for i in range(15):                                     # facets where it was struck
            y = 10 + 25.0 * i
            for s_ in (1, -1):
                X = lambda t: c + s_ * c * t
                d = rnd.uniform(-3, 3)
                L.poly([(X(.27), y + d), (X(.60), y - 13 + d), (X(.60), y - 3 + d), (X(.27), y + 9 + d)], 168 if s_ < 0 else 120)
                L.line([(X(.27), y + 10 + d), (X(.61), y - 2 + d)], 34, F.taper(2.2, .8, .5))
                L.line([(X(.73), y + 4 + d), (X(1.0), y - 5 + d)], 120, F.taper(1.6, .8, .5))
        for _ in range(70):
            x, y = rnd.uniform(0, w), rnd.uniform(0, h)
            L.line([(x, y), (x + rnd.uniform(-2, 2), y + rnd.uniform(10, 46))], rnd.choice((60, 210, 226)), F.taper(.8, .1, .1))
    p.sh.rgb = TA.ramp(grit(p.lum(paint, 90), p.sh.size[0], p.sh.size[1], 95, .25), BLADE)
    ch = [([(c + s_ * c * .67, 6), (c + s_ * c * .67, h - 6)], 1.7) for s_ in (1, -1)]
    p.burn(p.sh.strokes(ch), 2.6)
    p.signs([(c, 24 + 30.0 * k) for k in range(11)], 7.4, 1)
    return p.done()


def _star():
    """a stud: eight faces around a stone"""
    p = Pane('star')
    w = p.w
    c = w / 2.0
    for k in range(8):
        a0, a1 = 45 * k, 45 * (k + 1)
        q = [(c, c)] + [(c + w * math.cos(math.radians(a)), c + w * math.sin(math.radians(a))) for a in (a0, a1)]
        lit = math.cos(math.radians((a0 + a1) / 2 - 122))
        p.bronze(p.sh.mask(q), 101 + k, 1.6, 134 + 46 * lit, .6, False)
    lines = [([(c, c), (c + w * math.cos(math.radians(45 * k)), c + w * math.sin(math.radians(45 * k)))], 1.6) for k in range(8)]
    p.sh.put(p.sh.strokes(lines).point([int(i * .7) for i in range(256)]), (255, 226, 186))
    ring = p.sh.mask([(c + 23 * math.cos(math.pi * k / 8), c + 23 * math.sin(math.pi * k / 8)) for k in range(16)])
    p.bronze(ring, 110, 2.0, 160)
    g = p.sh.mask([(c + 14 * math.cos(math.pi * k / 8), c + 14 * math.sin(math.pi * k / 8)) for k in range(16)])
    p.sh.etch(g.filter(_pil()[3].MaxFilter(5)), .9)
    p.burn(g, 5.0)
    return p.done()


def _eye(name='eye'):
    """a lidless eye: a dark middle in a burning rim, threads of light running outwards, a bronze socket"""
    Image, ImageChops, _, ImageFilter = _pil()
    p = Pane(name, (6, 3, 18))
    w = p.w
    c = w / 2.0
    k = w / 108.0
    disc = lambda r, n=44: [(c + r * k * math.cos(2 * math.pi * i / n), c + r * k * math.sin(2 * math.pi * i / n)) for i in range(n)]
    if name == 'eye':
        p.bronze(p.full(), 111, 2.0, 116, 0, False)
        p.bronze(p.sh.mask(disc(53), hole=[disc(43)]), 112, 2.0, 156)
        p.sh.put(p.sh.mask(disc(43)), (10, 5, 34))
        p.dark(p.sh.mask(disc(43)))
    rnd = random.Random(113)
    q = []
    for i in range(30 if name == 'eye' else 12):
        a = 2 * math.pi * i / (30 if name == 'eye' else 12) + rnd.uniform(-.08, .08)
        r1 = rnd.uniform(30, 41) if name == 'eye' else 52
        q.append(([(c + r * k * math.cos(a + .10 * math.sin(r * .2)), c + r * k * math.sin(a + .10 * math.sin(r * .2))) for r in [18 + (r1 - 18) * j / 4 for j in range(5)]], F.taper(2.2 * k, 1.8 * k, .2)))
    p.burn(p.sh.strokes(q), 3.6 * k, (60, 48, 214), (142, 168, 255))
    if name == 'eye':
        p.burn(p.sh.mask(disc(19.5)), 7.0 * k)
        p.sh.put(p.sh.mask(disc(15)), (2, 1, 6))
        p.dark(p.sh.mask(disc(14)))
    else:
        p.burn(p.sh.mask(disc(30)), 12.0 * k)
    return p.done()


def _spark():
    """a soft glow with thin rays, for the small lights that are laid over eyes and lamps"""
    Image = _pil()[0]
    x, y, w, h = REG['orb']
    n = HE.tile_noise(64, 8, 17, 2, 114)

    def at(r, a):
        ray = max(0.0, n[3][int(a * 64) % 64] - .45)
        return (.95 * math.exp(-(r / .20) ** 2) + .50 * math.exp(-r * 3.4) + ray * .9 * math.exp(-r * 3.0)) * (1 - smooth(.70, 1.0, r))
    q = _polar(w, at)
    li = TA.ramp(q, [(0, (0, 0, 0)), (30, (20, 14, 78)), (90, (62, 66, 214)), (150, (108, 140, 255)), (205, (170, 206, 255)), (255, (246, 250, 255))])
    return Image.new('RGBA', (w, h), (120, 140, 255, 255)), li.resize((w // 2, h // 2), Image.BOX)


def _bone():
    """tusks and claws: bark-like root, ivory shaft, pale tip"""
    p = Pane('bone')
    w, h = p.w, p.h
    rnd = random.Random(121)
    BONE = [(0, (18, 10, 24)), (60, (70, 52, 70)), (120, (142, 122, 128)), (180, (204, 190, 184)), (225, (238, 230, 220)), (255, (255, 252, 246))]

    def paint(L):
        for x in range(0, w, 4):
            L.poly([(x, 0), (x + 4.2, 0), (x + 4.2, h), (x, h)], 66 + 116 * (x / float(w)) ** .7)
        for i in range(60):
            x, y = rnd.uniform(-30, w * .9), rnd.uniform(0, h)
            v = 66 + 116 * (max(0, x) / float(w)) ** .7
            L.line([(x + 9 * k, y + rnd.uniform(-1.0, 1.0)) for k in range(rnd.randrange(3, 9))], v + rnd.choice((-34, -26, 20, 28)), F.taper(1.6, .2, .2))
        for i in range(9):
            x = 4 + 9 * i
            L.line([(x + 4 * math.sin(k * 1.3 + i), h * k / 8.0) for k in range(9)], 30, F.taper(2.0, 1.2, 1.2))
    p.sh.rgb = TA.ramp(grit(p.lum(paint, 100), p.sh.size[0], p.sh.size[1], 122, .8), BONE)
    return p.done()


def _hide():
    """left half: dark leather with a stitched bronze border, right half: heavy violet cloth"""
    p = Pane('hide')
    w, h = p.w, p.h
    LEATHER = [(0, (10, 5, 14)), (90, (60, 34, 56)), (150, (112, 70, 98)), (210, (176, 130, 152)), (255, (236, 206, 220))]
    CLOTH = [(0, (8, 2, 22)), (90, (52, 18, 104)), (150, (96, 44, 176)), (210, (158, 104, 232)), (255, (232, 208, 255))]
    p.sh.metal(p.rect(0, 0, w / 2, h), LEATHER, 2.0, 0, 104, 40, False, 131)
    p.sh.metal(p.rect(w / 2, 0, w, h), CLOTH, 2.0, 0, 112, 30, False, 132)
    p.bronze(p.sh.mask([(0, 0), (w / 2, 0), (w / 2, h), (0, h)], hole=[[(7, 7), (w / 2 - 7, 7), (w / 2 - 7, h - 7), (7, h - 7)]]), 133, 1.8, 150)
    p.signs([(w / 4.0, h / 2.0)], 24, 0)
    f = p.sh.strokes([(F.curve([(w / 2 + 12 + 21 * k, -2), (w / 2 + 16 + 21 * k, h / 2), (w / 2 + 11 + 21 * k, h + 2)], 8), 7) for k in range(6)])
    p.sh.put(f.filter(_pil()[3].GaussianBlur(8)).point([int(i * .55) for i in range(256)]), (8, 2, 20))
    return p.done()


def _gold():
    """veins and nuggets of gold in the shale"""
    p = Pane('gold')
    w, h = p.w, p.h
    GOLD = [(0, (24, 10, 6)), (60, (92, 50, 10)), (120, (176, 112, 18)), (175, (240, 186, 48)), (225, (255, 236, 130)), (255, (255, 253, 226))]
    k = p.lum(lambda L: chisel(L, cells(w, h, 6, 6, 141, .5), 142, 84, 14, 1.4, 3.2, 24), 16)
    p.sh.rgb = two(k, STONE, RUST, tnoise(p.sh.size[0], p.sh.size[1], 3, 3, 143).point([int(255 * smooth(120, 210, i)) for i in range(256)]))
    rnd = random.Random(144)
    pick = [q for q in cells(w, h, 11, 11, 145, .5) if rnd.random() < .44]
    m = p.sh.mask(*[[(x, h - y) for x, y in inset(q, .6)] for q in pick])
    p.sh.shadow(m, 2.4, .85)
    lit = p.lum(lambda L: chisel(L, pick, 146, 150, 18, .4, 3.0, 40, 1.0, 74), 60)
    p.sh.rgb.paste(TA.ramp(lit, GOLD), (0, 0), m)
    return p.done()


def _plate():
    p = Pane('plate')
    w, h = p.w, p.h
    p.bronze(p.full(), 151, 2.0, 128, 0, False)
    p.bronze(p.sh.mask([(0, 0), (w, 0), (w, h), (0, h)], hole=[[(10, 10), (w - 10, 10), (w - 10, h - 10), (10, h - 10)]]), 152, 2.2, 158)
    q = []
    for s in (1, -1):
        for t in (1, -1):
            X, Y = lambda x: w / 2 + s * x, lambda y: h / 2 + t * y
            q += [(F.curve([(X(6), Y(6)), (X(26), Y(14)), (X(44), Y(34))], 12), F.taper(2.2, .4, .4)), (F.curve([(X(14), Y(2)), (X(36), Y(6)), (X(54), Y(20))], 12), F.taper(1.8, .3, .3))]
    p.sh.etch(p.sh.strokes(q), .85)
    m = p.sh.mask([(w / 2 - 9, h / 2), (w / 2, h / 2 + 13), (w / 2 + 9, h / 2), (w / 2, h / 2 - 13)])
    p.sh.etch(m.filter(_pil()[3].MaxFilter(7)), .9)
    p.burn(m, 4.0)
    return p.done()


def _scroll():
    p = Pane('scroll')
    w, h = p.w, p.h
    PAGE = [(0, (30, 18, 40)), (90, (108, 84, 112)), (150, (176, 150, 160)), (210, (224, 206, 200)), (255, (250, 242, 232))]
    p.sh.metal(p.full(), PAGE, 3.0, 0, 172, 40, False, 161)
    dark = p.sh.mask([(-2, -2), (w + 2, -2), (w + 2, h + 2), (-2, h + 2)], hole=[[(14, 12), (w - 14, 12), (w - 14, h - 12), (14, h - 12)]])
    p.sh.put(dark.filter(_pil()[3].GaussianBlur(16)).point([int(i * .7) for i in range(256)]), (48, 26, 58))
    q = []
    rnd = random.Random(162)
    for k in range(7):
        for a, b in ((26, w / 2 - 14), (w / 2 + 14, w - 26)):
            x = a
            while x < b - 8:
                l = rnd.uniform(6, 20)
                q.append(([(x, h - 26 - 18 * k + rnd.uniform(-1, 1)), (min(b, x + l), h - 26 - 18 * k + rnd.uniform(-1, 1))], F.taper(3.0, 1.2, .6)))
                x += l + rnd.uniform(4, 7)
    p.sh.put(p.sh.strokes(q), (52, 24, 84))
    p.signs([(w * .25, h * .5), (w * .75, h * .5)], 27, 4, .12)
    p.sh.etch(p.sh.strokes([([(w / 2, -2), (w / 2, h + 2)], 3.0)]), .9)
    return p.done()


def fittings():
    """(the fittings, what of them shines)"""
    if _g:
        return _g['im'], _g['light']
    Image = _pil()[0]
    im = Image.new('RGBA', (SIZE, SIZE), (24, 18, 38, 255))
    li = Image.new('RGB', (SIZE // 2, SIZE // 2))
    todo = dict(shell=_shell, vein=_vein, fringe=_fringe, bronze=_bronze, signs=_signs, steps=_steps, floor=_floor, banner=_banner, door=_door, sword=_sword, star=_star,
                eye=_eye, orb=_spark, bone=_bone, hide=_hide, gold=_gold, plate=_plate, scroll=_scroll)
    for name, fn in todo.items():
        x, y, w, h = REG[name]
        a, b = fn()
        im.paste(a, (x, y))
        li.paste(b, (x // 2, y // 2))
    for name, c, l in (('black', (0, 0, 0), (0, 0, 0)), ('glow', (58, 70, 168), (88, 120, 255))):
        x, y, w, h = REG[name]
        im.paste(c + (255,), (x, y, x + w, y + h))
        li.paste(l, (x // 2, y // 2, (x + w) // 2, (y + h) // 2))
    _g.update(im=im, light=li)
    return im, li


def pictures():
    """{archive path: (RGBA image, mask of used pixels)}"""
    Image = _pil()[0]
    full = lambda im: Image.new('L', im.size, 255)
    im, li = fittings()
    out = {FIT: im, GLOW: li, ROCK: rock(), CRYSTAL: crystal(), LIGHT: light(), DEEP: deep()}
    return {k: (v.convert('RGBA'), full(v)) for k, v in out.items()}
