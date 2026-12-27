"""The effects of the High Elves: light and fire of the sun, arcane light, ice, sand and what they shoot; the Captive Sun and
the Sunfire Elemental, two beings of light bound in gold.

Pictures: Trim (gold and crystal) is the sheet of the buildings (rf_spire); SunRays, SunBlaze (flames that tile), SunFlame
(tongues of fire), SunBeam, SunSand, SunFrost, SunRunes, SunLeaf and SunShard are painted here. Sequences as in ng_fx: shown
once = a single 'Birth'; what stays has Birth, Stand and Death. effect(key) -> (model, {path: BLP bytes})."""
import math
import random

import forge as F
import kitbash as KB
import ng_fx as X
import rf_mason as MA
import rf_spire as E
import vd_assets as VA
import vd_kit as VK
from nb_fx import shard_geo
from ng_fx import HIT, mist, seqs, spray, trail

DIR, UP = E.DIR, (0.0, 0.0, 1.0)
ALONG_X = ((0, 0, 1), (0, 1, 0), (-1, 0, 0))                    # what stood upright lies along x
add, polar = VK.add, VK.polar
SUN = ((1.0, .96, .70), (1.0, .74, .26), (.85, .28, .04))
FIRE = ((1.0, .80, .40), (1.0, .50, .12), (.60, .10, .02))
LIGHT = ((1.0, .98, .85), (1.0, .90, .55), (.90, .65, .25))
ARCANE = ((.80, .92, 1.0), (.45, .65, 1.0), (.40, .20, .90))
ICE = ((.75, .94, 1.0), (.85, 1.0, 1.0), (.35, .60, 1.0))
SAND = ((.95, .82, .56), (.86, .68, .42), (.55, .40, .24))
LEAF = ((1.0, .95, .60), (.80, .95, .40), (.40, .70, .15))
GLOW, STAR, SNOW, DUST = 'Textures\\GenericGlow1.blp', 'Textures\\star4_32.blp', 'Textures\\Snowflake2.blp', 'Textures\\Dust5A.blp'
FLAMES = 'Textures\\Clouds8x8Fire.blp'                          # 8 x 8 pictures of a flame that goes out
GLARES = {'y': 'glow', 'b': 'Textures\\Blue_Glow2.blp', 'p': 'Textures\\Purple_Glow.blp', 'w': 'Textures\\GenericGlow64.blp'}


def _rot(q, p):
    return KB.turn(KB.quat_rot(q), p)


def fire(name, c, wide, rate, speed=60.0, life=.8, size=(18.0, 26.0, 12.0), on=None, **kw):
    """flames: the game's own picture book of fire"""
    return dict(dict(name=name, picture=FLAMES, at=c, wide=wide, rate=rate, speed=speed, life=life, size=size, cone=10.0, vary=.4, colours=((1.0, .95, .75), (1.0, .72, .35), (.7, .2, .05)),
                     alpha=(200, 230, 0), rows=8, cols=8, filter=1, flags=0x8000, on=on or {'Stand': [(0, 1.0)]}), **kw)


FLOW = {'Birth': [(0, 0.0), (.2, 1.0)], 'Stand': [(0, 1.0)]}


# --------------------------------------------------------------------------- pictures (light on black, or with an alpha)
def _ramp(stops):
    def f(l):
        l = max(0.0, min(1.0, l))
        for (a, c), (b, d) in zip(stops, stops[1:]):
            if l <= b:
                t = (l - a) / float(b - a) if b > a else 0.0
                return tuple(int(x + (y - x) * t) for x, y in zip(c, d))
        return stops[-1][1]
    return f


GOLDEN = _ramp([(0, (0, 0, 0)), (.25, (96, 34, 4)), (.5, (214, 112, 16)), (.75, (255, 204, 84)), (1, (255, 252, 224))])
BLUISH = _ramp([(0, (0, 0, 0)), (.3, (26, 30, 120)), (.6, (62, 120, 236)), (.82, (150, 206, 255)), (1, (244, 252, 255))])


def _paint(w, h, f):
    from PIL import Image
    im = Image.new('RGBA', (w, h))
    im.putdata([tuple(f((x + .5) / w, (y + .5) / h)) for y in range(h) for x in range(w)])
    return im


def _rays():
    """a sun: its disc, a ring and long and short rays"""
    n = X._noise(24, 4, 7)

    def f(u, v):
        x, y = u * 2 - 1, v * 2 - 1
        r, a = math.hypot(x, y), math.atan2(y, x) / (2 * math.pi) % 1.0
        long_ = abs(math.cos(a * math.pi * 12)) ** 26
        short = abs(math.cos((a + 1 / 24.0) * math.pi * 12)) ** 40
        k = .75 + .5 * n(a, .3)
        l = 1.15 * math.exp(-(r / .17) ** 2) + .55 * math.exp(-((r - .335) / .020) ** 2)
        l += long_ * k * .95 * max(0.0, 1 - r / .97) ** .8 * X._s(.12, .3, r) + short * k * .7 * max(0.0, 1 - r / .70) * X._s(.12, .3, r)
        l += .30 * max(0.0, 1 - r) ** 2
        return GOLDEN(l * X._s(1.0, .9, r)) + (255,)
    return _paint(256, 256, f)


def _blaze():
    """flames that lie side by side and one above the other: repeats both ways"""
    a, b, c = X._noise(5, 3, 21), X._noise(10, 6, 22), X._web(6, 4, 9, .8)

    def f(u, v):
        s = .10 * (a(u, v) - .5)
        l = .50 * a((u + s) % 1, v) + .26 * b(u, (v + s) % 1) + .52 * (1 - X._s(.02, .26, c((u + s) % 1, v))) * X._s(.25, .7, b(u, v))
        return GOLDEN(X._s(.22, 1.05, l) ** 1.1) + (255,)
    return _paint(256, 256, f)


def _glow():
    """the warm light round everything that burns with the sun"""
    def f(u, v):
        r = math.hypot(u * 2 - 1, v * 2 - 1)
        l = max(0.0, 1 - r)
        l = l * l * (3 - 2 * l)
        return int(255 * min(1, 1.15 * l)), int(200 * l ** 1.25), int(96 * l ** 1.9), 255
    return _paint(64, 64, f)


def _skin():
    """molten light: grains of gold, some brighter than others; repeats both ways"""
    a, w = X._noise(6, 6, 71), X._web(9, 9, 72, .8)
    ramp = _ramp([(0, (150, 50, 4)), (.35, (222, 112, 14)), (.7, (252, 184, 56)), (1, (255, 242, 178))])

    def f(u, v):
        return ramp(.18 + .62 * X._s(.03, .55, w(u, v)) + .34 * (a(u, v) - .4)) + (255,)
    return _paint(128, 128, f)


def _flame():
    """four tongues of fire, the first on the left"""
    n = [X._noise(4, 5, 31 + i) for i in range(4)]
    q = [(.50, .04, .30, 1.0), (.46, .16, .34, -1.0), (.54, .10, .27, .6), (.50, .02, .24, -.7)]

    def f(u, v):
        i = min(3, int(u * 4))
        x, y = u * 4 - i, 1 - v                                 # y: up from the foot
        m, top, wide, way = q[i]
        t = (y - .02) / (.98 - top)
        if t <= 0 or t >= 1:
            return 0, 0, 0, 255
        mid = m + way * .10 * math.sin(3.6 * t + i) * t + .10 * (n[i]((x * .25) % 1, (t * .7) % 1) - .5) * t
        w = wide * (math.sin(math.pi * min(1.0, .16 + .60 * t)) ** .8) * (1 - t) ** .55 * (1 + .35 * (n[i]((x * .4 + .3) % 1, t) - .5))
        d = abs(x - mid) / max(w, 1e-3)
        l = max(0.0, 1 - d ** 1.7) * (.40 + .85 * (1 - t) ** .5) * (.72 + .5 * n[i]((x * .5) % 1, (t * 1.3) % 1)) * X._s(0, .07, t)
        return GOLDEN(l * X._s(0, .06, x) * X._s(1, .94, x)) + (255,)
    return _paint(256, 256, f)


def _beam():
    """light that falls: streaks from top to bottom, fades towards its head; repeats sideways"""
    a, b = X._noise(14, 2, 41), X._noise(34, 3, 42)
    pale = _ramp([(0, (0, 0, 0)), (.3, (56, 34, 12)), (.62, (150, 108, 52)), (.85, (236, 198, 128)), (1, (255, 240, 206))])

    def f(u, v):
        l = (.35 + .75 * a(u, v) ** 1.6 + .45 * X._s(.55, .9, b(u, v))) * X._s(0.0, .45, v) * (1 - .25 * X._s(.9, 1.0, v))
        return pale(l * .80) + (255,)
    return _paint(128, 128, f)


def _streak():
    """the light a blade leaves: bright at its front (right) and along one edge, with fine lines; white, to be tinted"""
    a = X._noise(3, 22, 81)

    def f(u, v):
        edge = math.exp(-((v - .16) / .045) ** 2) + .55 * X._s(.10, .20, v) * (1 - v) ** 1.6
        l = u ** 1.4 * (edge * (.55 + .75 * a(u, v) ** 1.3)) * X._s(1.0, .97, u) * X._s(0, .06, v)
        c = min(255, int(300 * l))
        return c, c, c, 255
    return _paint(128, 64, f)


def _sand():
    """sand torn along by the wind; repeats sideways"""
    from PIL import Image
    a, b = X._noise(4, 8, 51), X._noise(11, 28, 52)
    rnd = random.Random(6)

    def f(u, v):
        t = X._s(.40, .84, .55 * a(u, v) + .45 * b(u, v)) * math.sin(math.pi * min(1, max(0, v))) ** .7
        return int(196 + 50 * t), int(152 + 58 * t), int(92 + 60 * t), int(232 * t)
    im = _paint(256, 128, f)
    px = im.load()
    for _ in range(320):
        x, y, s = rnd.randrange(256), rnd.randrange(6, 122), rnd.choice((0, 1, 2))
        c = rnd.choice(((255, 232, 176), (226, 186, 120), (170, 126, 74)))
        for i in range(-3 - s, 4 + s):
            q = px[(x + i) % 256, y]
            px[(x + i) % 256, y] = c + (max(q[3], 235 - 40 * abs(i)),)
    return im


def _frost():
    """a ring of frost: feathers of ice that grow outwards"""
    n, w = X._noise(30, 5, 61), X._web(9, 9, 62, .75)

    def f(u, v):
        x, y = u * 2 - 1, v * 2 - 1
        r, a = math.hypot(x, y), math.atan2(y, x) / (2 * math.pi) % 1.0
        feather = abs(math.sin(a * math.pi * 22 + 5 * (n(a, .5) - .5) + 3.0 * r))
        k = X._s(.30, .80, r) * X._s(.99, .86 - .14 * n(a, .2), r)
        l = k * (.35 + .55 * feather ** 3 + .60 * (1 - X._s(.02, .11, w(u, v)))) + (.25 + .8 * n(a, .4)) * math.exp(-((r - .85 + .09 * n(a, .8)) / .028) ** 2)
        l = min(1.0, l)
        return int(150 + 105 * l), int(206 + 49 * l), 255, int(235 * X._s(.08, .8, l))
    return _paint(256, 256, f)


def _runes():
    """a circle of arcane signs: two rings with strokes between them, a star of six points in the middle"""
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    S = 1024
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2.0
    ring = lambda r, w: d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=w)
    ring(488, 9), ring(470, 4), ring(372, 5), ring(356, 9)
    P = lambda r, a: (c + r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a)))
    rnd = random.Random(17)
    for i in range(16):                                         # a sign is a stave with strokes: ours, no alphabet
        a = 22.5 * i
        d.line([P(388, a), P(454, a)], fill=255, width=9)
        for _ in range(rnd.choice((2, 3))):
            r0, s = rnd.choice((394, 412, 430, 448)), rnd.choice((-1, 1))
            d.line([P(r0, a), P(r0 + rnd.choice((-16, 0, 18)), a + s * rnd.choice((3.2, 4.6)))], fill=255, width=8)
        d.ellipse([q - 5 for q in P(421, a + 11.25)] + [q + 5 for q in P(421, a + 11.25)], fill=255)
    for s in (0, 60):
        d.polygon([P(350, s + 120 * k) for k in range(3)], outline=255, width=7)
    ring(176, 6)
    for i in range(6):
        d.line([P(176, 60 * i + 30), P(60, 60 * i + 30)], fill=230, width=5)
    im = im.resize((256, 256), Image.LANCZOS)
    glow = im.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, int(v * 1.1)))
    l = ImageChops.add(im, glow.point(lambda v: int(v * .7)))
    out = Image.new('RGBA', (256, 256))
    out.putdata([BLUISH(v / 255.0) + (255,) for v in l.getdata()])
    return out


def _leaf():
    """a leaf of the golden woods"""
    def f(u, v):
        x, y = u * 2 - 1, v
        w = .80 * math.sin(math.pi * min(1.0, y * 1.02)) ** .75 * (1 - .35 * y)
        edge = w * (1 + .10 * math.sin(y * 46))
        d = abs(x) / max(edge, 1e-3)
        vein = max(math.exp(-(x / .05) ** 2), .75 * math.exp(-((((y * 9 + abs(x) * 3.2) % 1) - .5) / .11) ** 2))
        l = .55 + .30 * (1 - d) + .32 * vein - .18 * y
        return int(min(255, 262 * l)), int(min(255, 205 * l)), int(70 * l), int(255 * X._s(1.02, .92, d) * X._s(0, .04, y) * X._s(1, .96, y))
    return _paint(64, 64, f)


def _shard():
    import rf_kit as K
    return K.bake([shard_geo(60, 14, 3)], [(0, (16, 56, 150)), (80, (46, 124, 214)), (150, (112, 192, 246)), (210, (184, 232, 255)), (255, (240, 252, 255))], 64, 4, form=1.2, grain=.12, level=.52)[0]


_pics = {}
FILES = {'glow': 'SunGlow', 'skin': 'SunSkin', 'rays': 'SunRays', 'blaze': 'SunBlaze', 'flame': 'SunFlame', 'beam': 'SunBeam', 'sand': 'SunSand', 'frost': 'SunFrost', 'streak': 'SunStreak', 'runes': 'SunRunes', 'leaf': 'SunLeaf', 'ice': 'SunShard', 'trim': 'Trim'}


def picture(name):
    if name not in _pics:
        _pics[name] = {'glow': _glow, 'skin': _skin, 'rays': _rays, 'blaze': _blaze, 'flame': _flame, 'beam': _beam, 'sand': _sand, 'frost': _frost, 'streak': _streak, 'runes': _runes, 'leaf': _leaf, 'ice': _shard,
                       'trim': lambda: E.sheet().im}[name]()
    return _pics[name]


# --------------------------------------------------------------------------- the maker
class Fx(X.Fx):
    ORDER = ('trim', 'gem', 'ice', 'core', 'leaf', 'sand', 'sandb', 'frost', 'runes', 'beam', 'arc', 'flame', 'blaze', 'rays', 'lighty', 'lightb', 'lightp', 'lightw')

    def material(self, name):
        b = self.b
        T = lambda p, w=3: b.texture(p if '\\' in p else '%s%s.blp' % (DIR, FILES[p]), 0, w)
        if name == 'trim':
            return b.material((0, 0, T(name)))
        if name == 'ice':                                       # ice keeps some light of its own
            return b.material((0, 0, T(name)), (3, 0x1, T(name), -1, .30))
        if name == 'gem':                                       # crystal that shines
            return b.material((0, 0x1, T('trim')), (3, 0x1, T('trim'), -1, .5))
        if name == 'core':                                      # a skin of fire one cannot look through
            return b.material((0, 0x1, T('skin'), b.flow(1, 0, 9000)), (3, 0x1, T('blaze'), b.flow(-1, 1, 5200), .7))
        if name == 'leaf':
            return b.material((1, 0x11, T('leaf', 0)))
        if name in ('sand', 'sandb'):
            return b.material((2, 0x10, T('sand', 1), b.flow(1 if name == 'sand' else 2, 0, 1300 if name == 'sand' else 1700)))
        if name == 'frost':
            return b.material((2, 0x11, T('frost', 0)))
        if name == 'runes':
            return b.material((3, 0x11, T('runes', 0)))
        if name == 'beam':
            return b.material((3, 0x11, T('beam', 1)))
        if name == 'arc':                                       # the light a blade leaves behind
            return b.material((3, 0x11, T('streak', 0)))
        if name == 'flame':
            return b.material((3, 0x11, T('flame', 1)))
        if name == 'blaze':
            return b.material((3, 0x11, T('blaze'), b.flow(0, 1, 1500)), (3, 0x11, T('blaze'), b.flow(1, 1, 2300), .6))
        if name == 'rays':
            return b.material((3, 0x11, T('rays', 0)))
        if name[:5] == 'light':
            return b.material((3, 0x11, T(GLARES[name[5]], 0)))
        raise KeyError(name)

    def made(self):
        want = {'gem': ('trim',), 'core': ('skin', 'blaze'), 'arc': ('streak',), 'sandb': ('sand',), 'lighty': ('glow',), 'lightb': (), 'lightp': (), 'lightw': ()}
        names = {n for m in {q[0] for q in self.parts} for n in want.get(m, (m,))}
        return self.finish(), {'%s%s.blp' % (DIR, FILES[n]): VA.blp_encode(picture(n)) for n in names}

    # ---- pieces
    def flatp(self, mat, c, r, W, turn=0.0, tile=(0, 0, 1, 1)):
        """a whole picture flat on the ground"""
        q = [add(c, polar(r * math.sqrt(2), 45 + 90 * i + turn)) for i in range(4)]
        a, b, u, v = tile
        self.put(mat, F.part(q, [(u, b), (a, b), (a, v), (u, v)], [(0, 1, 2), (0, 2, 3)], W, 20))

    def card(self, mat, c, r, on, tile=(0, 0, 1, 1)):
        """a picture that faces the eye (its limb is made with face=True)"""
        a, b, u, v = tile
        g = KB.Geo()
        g.P = [(c[0], c[1] - r, c[2] - r), (c[0], c[1] + r, c[2] - r), (c[0], c[1] + r, c[2] + r), (c[0], c[1] - r, c[2] + r)]
        g.N, g.UV, g.T = [(1.0, 0.0, 0.0)] * 4, [(a, v), (u, v), (u, b), (a, b)], [(0, 1, 2), (0, 2, 3)]
        g.W = [{on: 1.0}] * 4
        self.put(mat, g)

    def glare(self, c, r, on, hue='y'):
        self.card('light' + hue, c, r, on)

    def shell(self, mat, c, prof, W, n=20, times=1.0, a0=0.0, a1=360.0, flip=False, wild=0.0, seed=1):
        """a picture round an upright axis; prof [(radius, height, v)]"""
        rnd = random.Random(seed)
        jag = [1 + wild * rnd.uniform(-1, 1) for _ in range(n)]
        jag.append(jag[0])
        rows, uvs = [], []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            rows.append([add(add(c, polar(1, a), r), UP, z * (jag[i] if z > 0 else 1)) for r, z, _ in prof])
            uvs.append([(times * i / float(n), v) for _, _, v in prof])
        self.put(mat, F.loft(rows, uvs, W, not flip, 80))

    def tongue(self, i, c, high, wide, W, turn=0.0, cross=2):
        """a tongue of fire: standing sheets that cross"""
        for j in range(cross):
            s = polar(wide / 2.0, turn + 180.0 * j / cross)
            q = [add(c, s, -1), add(c, s), add(add(c, s), UP, high), add(add(c, s, -1), UP, high)]
            self.put('flame', F.part(q, [(.25 * i + .004, .995), (.25 * i + .246, .995), (.25 * i + .246, .005), (.25 * i + .004, .005)], [(0, 1, 2), (0, 2, 3)], W, 20))

    def hoop(self, c, r, thick, wide, W, n=28, turn=None):
        """a ring of gold"""
        MA.hoop(_Gold(self), W, c, r, thick, wide, n, turn)

    def lathe(self, W, rows, bands, n=12, c=(0, 0, 0), phase=0.0, how=None):
        MA.lathe(_Gold(self), W, rows, bands, n, c, phase, how)

    def ball(self, mat, c, r, W, n=14, m=9, tall=1.0, u=3.0, v=1.5):
        rows, uv = [], []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            rows.append([add(c, (r * tall * math.sin(p), r * math.cos(p) * math.cos(t), r * math.cos(p) * math.sin(t))) for p in [math.pi * j / m - math.pi / 2 for j in range(m + 1)]])
            uv.append([(u * i / n, v * j / m) for j in range(m + 1)])
        self.put(mat, F.loft(rows, uv, W, True, 80))

    def strip(self, mat, line, wide, W, side, u=(0.0, 1.0), v=(0.0, 1.0), taper=lambda f: 1.0):
        """a band along a line; side: the way across it"""
        rows, uvs = [], []
        n = len(line) - 1
        for i, p in enumerate(line):
            f = i / float(n)
            s = side(f) if callable(side) else side
            rows.append([add(p, s, wide * taper(f)), add(p, s, -wide * taper(f))])
            uvs.append([(u[0] + (u[1] - u[0]) * f, v[0]), (u[0] + (u[1] - u[0]) * f, v[1])])
        self.put(mat, VK.loft(rows, uvs, W, 80))

    def spikes(self, name, n, r0, r1, high, t0, t1, seed, lean=(16, 34), keep=.6, seq='birth', c=(0, 0, 0), thick=.17, wait=.0):
        """ice that breaks out of the ground, leaning outwards, and sinks back"""
        rnd = random.Random(seed)
        for i in range(n):
            a = 360.0 * i / n + rnd.uniform(-.35, .35) * 360.0 / n
            p = add(c, polar(rnd.uniform(r0, r1), a))
            t = t0 + (t1 - t0) * rnd.random() + wait * i / n
            w = self.limb('%s%d' % (name, i), self.life.size([(0, .01), (t, .01), (t + .10, (1.1, 1.1, 1.2)), (t + .2, 1.0), (max(keep, t + .22), 1.0), (.96, (.7, .7, .02))]), at=p)
            h = high * rnd.uniform(.6, 1.1)
            g = shard_geo(h, h * thick * rnd.uniform(.8, 1.2), seed * 20 + i)
            q = KB.turned(KB.unit((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0)), rnd.uniform(*lean))
            g.P = [add(p, _rot(q, x)) for x in g.P]
            g.N = [_rot(q, x) for x in g.N]
            g.W = [{w: 1.0}] * len(g.P)
            self.put('ice', g)


class _Gold(object):
    """the makers of rf_mason (hoop, lathe) put what they make into an effect"""
    tiles, sheet = {}, staticmethod(E.sheet)

    def __init__(self, k):
        self.k = k

    def put(self, g, tag, W, *_):
        assert tag == 'trim', tag                               # bands of the sheet only: the tiles are the buildings'
        g = g.copy()
        if W is not None:
            g.W = [dict(W)] * len(g.P)
        self.k.put('trim', g)


def missile(name, sounds, motes, ms=700, death=900):
    k = Fx(name, seqs(40, ms, death), sounds=[(s, q, 0) for s, q in zip(sounds, ('Birth', 'Death')) if s], motes=motes)
    k.core = k.limb('Core', k.life.size(death=[(0, 1.0), (.04, .01)]))
    return k


def flash(k, r, hue='y', rays=0.0, c=(0, 0, 0), seq='death', t=.35, name='Flash'):
    """light that flares up and dies"""
    key = [(0, .2), (t * .3, 1.0), (t, .75), (min(1, t * 1.8), .02), (1, .01)]
    kw = {'birth': key} if seq == 'birth' else {'birth': [(0, .01)], 'death': key, 'rest': .01}
    s = k.limb(name, k.life.size(**kw), at=c, face=True)
    k.glare(c, r, s, hue)
    if rays:
        k.card('rays', add(c, (2, 0, 0)), rays, s)


# --------------------------------------------------------------------------- what they shoot
def sunshot():
    """a ball of sunfire"""
    k = missile('ElfSunShot', ('SNDXMFRL', 'SNDXMFRB'), [fire('Flames', (-6, 0, 0), 6, 46, 10.0, .42, (17.0, 13.0, 4.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}, cone=180.0),
                                                        trail('Sparks', STAR, 30, .6, (5.0, 7.0, 1.0), SUN, (-8, 0, 0), 6.0, 18.0),
                                                        fire('Hit', (0, 0, 0), 16, 150, 130.0, .5, (16.0, 26.0, 10.0), HIT, cone=90.0), trail('HitSparks', STAR, 220, .55, (6.0, 8.0, 1.0), SUN, speed=170.0, on=HIT)])
    t = k.limb('Turn', k.life.turning(620, 1, (1, 0, 0)), on=k.core)
    k.ball('core', (0, 0, 0), 9.0, {t: 1.0}, 12, 8)
    k.card('rays', (0, 0, 0), 27, k.limb('Rays', k.life.pulse(.85, 1.15, 300), on=k.core, face=True))
    k.glare((0, 0, 0), 34, k.limb('Glare', k.life.pulse(.85, 1.12, 410), on=k.core, face=True))
    flash(k, 74, 'y', 60)
    return k.made()


def _shaft(k, W, back, front, r, tip, band='gold'):
    """an arrow along x: shaft, head, ring"""
    k.lathe(W, [(r * .8, back), (r, back + 3), (r, front - 1), (r * 2.0, front), (r * 1.4, front + 2)], ['gold', 'gold', 'gold', 'gold'], 6, how=MA.turned(ALONG_X))
    top, high, _ = E.sheet().rows['crystal']
    rows, uvs = [], []
    for i in range(5):                                          # the head: four edges
        a = 90.0 * i
        o = (0, math.cos(math.radians(a)), math.sin(math.radians(a)))
        s = 1.0 if i % 2 else .34
        rows.append([add((front, 0, 0), o, tip * .10 * s), add((front + tip * .22, 0, 0), o, tip * .30 * s), (front + tip, 0, 0)])
        uvs.append([(.02 * i, (top + high - 2) / 1024.0), (.02 * i, (top + high * .7) / 1024.0), (.02 * i, (top + 3) / 1024.0)])
    k.put('gem', F.loft(rows, uvs, W, True, 25))


def _vanes(k, W, x, long_, high, n=3):
    for i in range(n):
        o = (0, math.cos(2 * math.pi * i / n + .5), math.sin(2 * math.pi * i / n + .5))
        q = [add((x, 0, 0), o, 1), add((x - long_, 0, 0), o, 1), add((x - long_ * 1.25, 0, 0), o, high), add((x - long_ * .4, 0, 0), o, high * .92)]
        k.put('leaf', F.part(q, [(.5, .05), (.5, .9), (.95, .8), (.95, .2)], [(0, 1, 2), (0, 2, 3)], W, 20))


def arrow():
    """an arrow with a head of crystal and a trail of light"""
    k = missile('ElfArrow', ('SNDXMARL', 'SNDXMARR'), [trail('Light', GLOW, 70, .30, (5.0, 3.5, .5), LIGHT, (-20, 0, 0), .5, 2.0), trail('Hit', STAR, 90, .35, (4.0, 6.0, 1.0), LIGHT, speed=110.0, on=HIT)], 600, 700)
    s = k.limb('Turn', k.life.turning(700, 1, (1, 0, 0)), on=k.core)
    _shaft(k, {s: 1.0}, -26, 14, .85, 13)
    _vanes(k, {s: 1.0}, -14, 11, 5.0)
    return k.made()


def firearrow():
    """an arrow that burns with sunfire"""
    k = missile('ElfFireArrow', ('SNDXMFLL', 'SNDxMFLA'), [fire('Flames', (-4, 0, 0), 3, 40, 6.0, .34, (12.0, 9.0, 3.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}, cone=180.0),
                                                          trail('Light', GLOW, 60, .36, (8.0, 5.0, .5), SUN, (-16, 0, 0), 1.0, 2.0),
                                                          fire('Hit', (0, 0, 0), 8, 70, 80.0, .42, (10.0, 17.0, 6.0), HIT, cone=90.0)], 600, 800)
    s = k.limb('Turn', k.life.turning(700, 1, (1, 0, 0)), on=k.core)
    _shaft(k, {s: 1.0}, -28, 16, .95, 15)
    _vanes(k, {s: 1.0}, -16, 12, 5.6)
    k.card('rays', (22, 0, 0), 15, k.limb('Rays', k.life.pulse(.8, 1.15, 260), at=(22, 0, 0), on=k.core, face=True))
    flash(k, 40, 'y', 34)
    return k.made()


def bolt():
    """the bolt of a ballista: gold, with a crystal the length of an arm"""
    k = missile('ElfBolt', ('SNDXMBAL', 'SNDXMBAL'), [trail('Light', GLOW, 80, .45, (13.0, 8.0, 1.0), ARCANE, (-34, 0, 0), 2.0, 3.0), trail('Sparks', STAR, 26, .6, (5.0, 7.0, 1.0), ARCANE, (-20, 0, 0), 6.0, 16.0),
                                                     trail('Hit', STAR, 200, .6, (7.0, 9.0, 2.0), ARCANE, speed=210.0, on=HIT), mist('Dust', (0, 0, -6), 40, 120, 80, .8, (20.0, 44.0, 60.0), HIT, colours=SAND, alpha=(0, 130, 0))], 600, 1000)
    s = k.limb('Turn', k.life.turning(900, 1, (1, 0, 0)), on=k.core)
    W = {s: 1.0}
    _shaft(k, W, -44, 20, 2.3, 30)
    k.lathe(W, [(2.4, -20), (4.6, -18), (4.6, -13), (2.4, -11)], ['gold', 'gold', 'gold'], 8, how=MA.turned(ALONG_X))
    k.lathe(W, [(2.4, 6), (4.6, 8), (4.6, 12), (2.4, 14)], ['gold', 'gold', 'gold'], 8, how=MA.turned(ALONG_X))
    top, high, _ = E.sheet().rows['gold']
    for i in range(4):
        o = (0, math.cos(math.pi / 2 * i), math.sin(math.pi / 2 * i))
        q = [add((-24, 0, 0), o, 2), add((-44, 0, 0), o, 2), add((-54, 0, 0), o, 11), add((-36, 0, 0), o, 10)]
        for t in ((0, 1, 2), (0, 2, 3)):
            k.put('trim', F.part(q, [(.1, (top + 4) / 1024.0), (.14, (top + 4) / 1024.0), (.14, (top + high - 4) / 1024.0), (.1, (top + high - 4) / 1024.0)], [t, t[::-1]], W, 20))
    k.glare((30, 0, 0), 32, k.limb('Glare', k.life.pulse(.8, 1.15, 360), at=(30, 0, 0), on=k.core, face=True), 'b')
    flash(k, 80, 'b')
    return k.made()


def spark():
    """a knot of arcane light"""
    k = missile('ElfSpark', ('SNDXMSML', 'SNDXMSMH'), [trail('Light', GLOW, 64, .45, (14.0, 8.0, 1.0), ARCANE, (-6, 0, 0)), trail('Stars', STAR, 26, .7, (5.0, 7.0, 1.0), ARCANE, (-6, 0, 0), 8.0, 12.0),
                                                      trail('Hit', STAR, 140, .5, (5.0, 8.0, 1.0), ARCANE, speed=140.0, on=HIT)])
    top, high, _ = E.sheet().rows['crystal']
    t = k.limb('Turn', k.life.turning(520, 1, KB.unit((1, .4, .3))), on=k.core)
    g = shard_geo(26, 6.5, 3, 6)
    g.P = [(p[2] - 11, p[0], p[1]) for p in g.P]
    g.N = [(n[2], n[0], n[1]) for n in g.N]
    g.UV = [(.1 + .05 * u, (top + 3 + (high - 6) * v) / 1024.0) for u, v in g.UV]
    g.W = [{t: 1.0}] * len(g.P)
    k.put('gem', g)
    for i, (ax, ms, w) in enumerate((((1, .5, 0), 800, 1), ((1, -.5, .4), 1100, -1))):
        r = k.limb('Ring%d' % i, k.life.turning(ms, w, KB.unit(ax)), on=k.core)
        k.flatp('runes', (0, 0, 0), 17 - 3 * i, {r: 1.0})
    k.glare((0, 0, 0), 30, k.limb('Glare', k.life.pulse(.85, 1.15, 430), on=k.core, face=True), 'b')
    flash(k, 56, 'p')
    return k.made()


def holy():
    """light of the Sunwell"""
    k = missile('ElfHoly', ('SNDXMPML', 'SNDXMPMH'), [trail('Light', GLOW, 60, .5, (12.0, 8.0, 1.0), LIGHT, (-6, 0, 0)), trail('Stars', STAR, 30, .8, (6.0, 8.0, 1.0), LIGHT, (-6, 0, 0), 6.0, 10.0),
                                                     trail('Hit', STAR, 160, .55, (6.0, 9.0, 1.0), LIGHT, speed=130.0, on=HIT)])
    k.card('rays', (0, 0, 0), 24, k.limb('Rays', k.life.pulse(.8, 1.15, 380), on=k.core, face=True))
    k.glare((0, 0, 0), 22, k.limb('Glare', k.life.pulse(.85, 1.15, 300), on=k.core, face=True), 'w')
    for i, w in enumerate((1, -1)):
        r = k.limb('Ring%d' % i, k.life.turning(900, w, KB.unit((1, .5 * w, .3))), on=k.core)
        k.hoop((0, 0, 0), 11.5, .5, 1.0, {r: 1.0}, 14, ((1, 0, 0), (0, .4 * w, -.92), (0, .92, .4 * w)))
    flash(k, 46, 'w', 50)
    return k.made()


# --------------------------------------------------------------------------- fire and sunlight
def firewall():
    """a stretch of a wall of fire: it stands across the x axis"""
    k = Fx('ElfFireWall', seqs(450, 2200, 900), sounds=[('SNDxAHFS', 'Birth', 0)],
           motes=[fire('Flames', (0, 0, 6), 44, 26, 95.0, .95, (34.0, 44.0, 18.0), {'Birth': [(.15, 1.0)], 'Stand': [(0, 1.0)]}, long=110.0), trail('Sparks', STAR, 16, 1.3, (4.0, 6.0, 1.0), SUN, (0, 0, 30), 60.0, 60.0, cone=20.0)])
    L = k.life
    a = k.limb('Wall', L.size([(0, (1, 1, .05)), (.6, (1, 1, 1.12)), (1, 1.0)], [(0, 1.0), (1, (1, 1, .04))]))
    rnd = random.Random(4)
    with k.veil([(0, 0.0), (.4, 1.0)], [(0, 1.0), (1, 0.0)]):
        for i in range(7):
            c = (rnd.uniform(-14, 14), -54 + 18 * i, -3)
            b = k.limb('Tongue%d' % i, KB.track(b'KGSC', [(int(700 * f), (1 + .10 * math.sin(6.28 * f + i), 1.0, 1 + .22 * math.sin(6.28 * f + 2.1 * i))) for f in (0, .25, .5, .75, 1)], 1, L.loop(700)), at=c, on=a)
            k.tongue(i % 4, c, rnd.uniform(86, 128), rnd.uniform(58, 78), {b: 1.0}, rnd.uniform(0, 90))
        k.flatp('lighty', (0, 0, 6), 96, {a: 1.0})
        k.shell('flame', (0, 0, 0), [(38, 0, .99), (52, 26, .5), (56, 62, .01)], {a: 1.0}, 16, 3, wild=.2, seed=8)
    k.glare((0, 0, 46), 105, k.limb('Glare', L.pulse(.85, 1.1, 520), at=(0, 0, 46), on=a, face=True))
    return k.made()


def sunray():
    """the sun itself looks down on a place"""
    k = Fx('ElfSunRay', seqs(700, 3000, 1000), sounds=[('SNDXAHFT', 'Birth', 250), ('SNDXAHHB', 'Birth', 0)],
           motes=[fire('Flames', (0, 0, 8), 330, 44, 90.0, .8, (26.0, 36.0, 14.0), FLOW), trail('Falling', GLOW, 60, 1.1, (6.0, 9.0, 2.0), SUN, (0, 0, 620), 130.0, -520.0, cone=3.0, on=FLOW),
                  trail('Sparks', STAR, 40, 1.2, (6.0, 9.0, 1.0), SUN, (0, 0, 10), 300.0, 90.0, cone=20.0, on=FLOW)])
    L = k.life
    a = k.limb('Beam', L.size([(0, (.3, .3, 1)), (.35, (.5, .5, 1)), (.6, (1.1, 1.1, 1)), (1, 1.0)], [(0, 1.0), (1, (.05, .05, 1))]), L.move([(0, (0, 0, 900)), (.35, (0, 0, 0))]))
    with k.veil([(0, 0.0), (.3, 1.0)], [(0, 1.0), (1, 0.0)]):
        for j, (r0, r1, n, ms, w) in enumerate(((44, 62, 14, 2600, 1), (92, 118, 18, 4100, -1), (150, 190, 22, 6000, 1))):
            s = k.limb('Turn%d' % j, L.turning(ms, w), on=a)
            k.shell('beam', (0, 0, 0), [(r1, 0, .99), (r0 + (r1 - r0) * .5, 420, .55), (r0, 860, .01)], {s: 1.0}, n, 2 + j)
        g = k.limb('Ground', L.turning(9000, 1), on=a)
        k.flatp('rays', (0, 0, 7), 260, {g: 1.0})
        g = k.limb('Embers', L.turning(14000, -1), on=a)
        k.shell('blaze', (0, 0, 0), [(232, 4, 0.0), (180, 11, .35), (90, 12, .8), (6, 10, 1.3)], {g: 1.0}, 22, 4, flip=True)
    k.glare((0, 0, 40), 230, k.limb('Glare', L.pulse(.9, 1.1, 700), at=(0, 0, 40), on=a, face=True))
    return k.made()


def flare():
    """sunfire that bursts out once"""
    k = Fx('ElfFlare', seqs(1100), sounds=[('SNDXAHFT', 'Birth', 0)],
           motes=[fire('Flames', (0, 0, 14), 40, 240, 250.0, .55, (22.0, 38.0, 14.0), {'Birth': [(0, 1.0), (.16, 0.0)]}, cone=88.0), trail('Sparks', STAR, 260, .8, (6.0, 9.0, 1.0), SUN, (0, 0, 20), 30.0, 230.0, cone=80.0, on={'Birth': [(0, 1.0), (.14, 0.0)]})])
    L = k.life
    a = k.limb('Ring', L.size([(0, (.12, .12, .6)), (.35, (.8, .8, 1.1)), (1, (1.15, 1.15, .1))]))
    with k.veil([(0, 1.0), (.4, .9), (1, 0.0)]):
        k.shell('flame', (0, 0, 0), [(150, 2, .99), (205, 26, .55), (246, 78, .01)], {a: 1.0}, 32, 6, wild=.25)
        k.shell('flame', (0, 0, 0), [(92, 2, .99), (150, 40, .55), (176, 112, .01)], {a: 1.0}, 24, 4, wild=.25, seed=2)
        k.shell('blaze', (0, 0, 0), [(170, 4, 0.0), (110, 12, .5), (10, 12, 1.2)], {a: 1.0}, 24, 3, flip=True)
        k.flatp('rays', (0, 0, 8), 240, {a: 1.0})
    flash(k, 170, 'y', 0, (0, 0, 40), 'birth', .4)
    return k.made()


def light():
    """sunlight that lies on the ground at night"""
    k = Fx('ElfSunlight', seqs(1200, 6000, 1200), motes=[trail('Motes', GLOW, 12, 2.6, (2.5, 5.0, 1.0), LIGHT, (0, 0, 6), 420.0, 26.0, cone=14.0, alpha=(0, 200, 0), on=FLOW)])
    L = k.life
    a = k.limb('Disc', L.turning(40000, 1))
    with k.veil([(0, 0.0), (1, .2)], [(0, .2), (1, 0.0)], .2):
        k.flatp('rays', (0, 0, 9), 330, {a: 1.0})
    with k.veil([(0, 0.0), (1, .4)], [(0, .4), (1, 0.0)], .4):
        k.flatp('lighty', (0, 0, 14), 420, {0: 1.0})
    return k.made()


# --------------------------------------------------------------------------- ice, arcane light, sand
def frost():
    """an orb of frost bursts"""
    k = Fx('ElfFrostEruption', seqs(1500), sounds=[('SNDXAUFN', 'Birth', 0)],
           motes=[spray('Flakes', (0, 0, 20), 60, 260, 230, 1.0, (6.0, 9.0, 4.0), {'Birth': [(0, 1.0), (.12, 0.0)]}, 70.0, 220.0, picture=SNOW, colours=ICE), mist('Cold', (0, 0, 14), 260, 110, 50, 1.2, (40.0, 86.0, 120.0), {'Birth': [(0, 1.0), (.4, 0.0)]}, colours=ICE, alpha=(0, 120, 0))])
    L = k.life
    s = k.limb('Ground', L.size([(0, (.15, .15, 1)), (.18, (1, 1, 1)), (1, (1.12, 1.12, 1))]))
    with k.veil([(0, 1.0), (.55, .95), (1, 0.0)]):
        k.flatp('frost', (0, 0, 5), 262, {s: 1.0})
        k.flatp('frost', (0, 0, 9), 170, {s: 1.0}, 31)
    k.spikes('Outer', 14, 150, 225, 78, .06, .16, 5, (26, 44), .55)
    k.spikes('Inner', 9, 40, 110, 104, .02, .08, 6, (12, 30), .62)
    k.spikes('Heart', 1, 0, 1, 150, 0, .01, 7, (0, 4), .68, thick=.14)
    flash(k, 210, 'b', 0, (0, 0, 50), 'birth', .30)
    return k.made()


def disrupt():
    """arcane light that closes on somebody and bursts"""
    k = Fx('ElfDisruption', seqs(1000), sounds=[('SNDXAFBK', 'Birth', 0)], motes=[trail('Stars', STAR, 260, .7, (6.0, 10.0, 1.0), ARCANE, (0, 0, 46), 30.0, 210.0, on={'Birth': [(0, 0.0), (.28, 1.0), (.42, 0.0)]})])
    L = k.life
    for i, (z, r, w) in enumerate(((10, 105, 1), (52, 84, -1), (94, 60, 1))):
        a = k.limb('Close%d' % i, L.size([(0, 1.6), (.28, (.45, .45, 1)), (.36, (1.0, 1.0, 1)), (1, (1.35, 1.35, 1))]), at=(0, 0, z))
        b = k.limb('Turn%d' % i, L.lean((0, 0, 1), [(0, 0), (.28, 90 * w), (1, 170 * w)]), at=(0, 0, z), on=a)
        with k.veil([(0, 0.0), (.12, 1.0), (.5, .9), (1, 0.0)]):
            k.flatp('runes', (0, 0, z), r, {b: 1.0})
    flash(k, 130, 'b', 0, (0, 0, 50), 'birth', .5)
    flash(k, 90, 'p', 0, (0, 0, 50), 'birth', .7, 'Flash2')
    return k.made()


def algid():
    """cold that runs outwards over the ground"""
    k = Fx('ElfAlgidRing', seqs(1300), sounds=[('SNDXAUFN', 'Birth', 0)], motes=[spray('Flakes', (0, 0, 14), 120, 200, 420, .9, (5.0, 8.0, 4.0), {'Birth': [(0, 1.0), (.2, 0.0)]}, 86.0, 60.0, picture=SNOW, colours=ICE)])
    a = k.limb('Ring', k.life.size([(0, (.08, .08, 1)), (.6, (.86, .86, 1)), (1, (1.0, 1.0, .6))]))
    with k.veil([(0, .9), (.5, .8), (1, 0.0)]):
        k.flatp('frost', (0, 0, 8), 640, {a: 1.0})
        k.flatp('frost', (0, 0, 14), 520, {a: 1.0}, 40)
    flash(k, 90, 'b', 0, (0, 0, 40), 'birth', .3)
    return k.made()


def sand():
    """a wave of sand and wind that runs along the x axis"""
    k = Fx('ElfSandstorm', seqs(260, 1600, 600), sounds=[('SNDXAOSH', 'Birth', 0)],
           motes=[mist('Dust', (0, 0, 24), 150, 40, 60, .9, (34.0, 74.0, 100.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}, colours=SAND, alpha=(0, 130, 0), flags=0x8000),
                  spray('Grit', (0, 0, 10), 140, 90, 210, .7, (3.0, 4.0, 2.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}, picture=GLOW, colours=SAND, fall=260.0)])
    L = k.life
    a = k.limb('Storm', L.size([(0, (.4, .4, .3)), (1, 1.0)], [(0, 1.0), (1, (1.3, 1.3, .3))]))
    with k.veil([(0, 0.0), (.6, 1.0)], [(0, 1.0), (1, 0.0)]):
        for j, (r0, r1, z0, z1, ms, mat) in enumerate(((60, 104, 0, 92, 900, 'sand'), (30, 66, 10, 140, 640, 'sandb'), (92, 128, 0, 46, 1300, 'sandb'))):
            s = k.limb('Whirl%d' % j, L.turning(ms, -1), on=a)
            k.shell(mat, (0, 0, 0), [(r0, z0, 1.0), ((r0 + r1) * .48, (z0 + z1) * .5, .5), (r1, z1, 0.0)], {s: 1.0}, 18, 2)
    for i in range(3):                                          # what a blade cut into the wind
        s = k.limb('Cut%d' % i, L.turning(520 + 90 * i, -1), at=(0, 0, 30 + 26 * i), on=a)
        with k.veil([(0, 0.0), (.6, 1.0)], [(0, 1.0), (1, 0.0)], tint=(1.0, .88, .62)):
            k.strip('arc', [polar(84 - 10 * i, 9.0 * q, 30 + 26 * i) for q in range(15)], 15, {s: 1.0}, lambda f, i=i: polar(1, 126 * f))
    return k.made()


def blades():
    """the ring of steel and light round a swordsman who whirls"""
    k = Fx('ElfSwordstorm', seqs(150, 900, 350), sounds=[('SNDXMFKH', 'Birth', 0)], motes=[trail('Sparks', STAR, 120, .5, (6.0, 9.0, 1.0), LIGHT, (0, 0, 60), 260.0, 120.0)])
    L = k.life
    a = k.limb('Storm', L.size([(0, (.3, .3, 1)), (1, 1.0)], [(0, 1.0), (1, (1.25, 1.25, 1))]))
    with k.veil([(0, 0.0), (.5, 1.0)], [(0, 1.0), (1, 0.0)], tint=(1.0, .88, .58)):
        for j, (z, r, ms, w) in enumerate(((30, 196, 430, 30), (58, 172, 370, 34), (92, 138, 330, 26), (48, 104, 300, 24))):
            s = k.limb('Ring%d' % j, L.turning(ms, -1), at=(0, 0, z), on=a)
            for q in range(2):
                d = 180 * q + 40 * j
                line = [polar(r, d + 8.5 * i, z + 6 * math.sin(i * .5)) for i in range(18)]
                k.strip('arc', line, w, {s: 1.0}, lambda f, d=d: KB.unit(add(polar(1, d + 144 * f), UP, .35)))
                k.strip('arc', line, w * .5, {s: 1.0}, UP)
    with k.veil([(0, 0.0), (.5, .5)], [(0, .5), (1, 0.0)], .5):
        g = k.limb('Ground', L.turning(1200, -1), on=a)
        k.flatp('rays', (0, 0, 6), 225, {g: 1.0})
    return k.made()


def rush():
    """a stroke of light where the Sword Master passed"""
    k = Fx('ElfRush', seqs(700), sounds=[('SNDXMFKH', 'Birth', 0)], motes=[mist('Dust', (0, 0, 10), 60, 90, 60, .7, (22.0, 48.0, 64.0), {'Birth': [(0, 1.0), (.2, 0.0)]}, colours=SAND, alpha=(0, 110, 0)), trail('Sparks', STAR, 160, .45, (5.0, 8.0, 1.0), LIGHT, (0, 0, 46), 60.0, 160.0, on={'Birth': [(0, 1.0), (.2, 0.0)]})])
    L = k.life
    for i, (z, tilt) in enumerate(((44, 14), (62, -20))):
        a = k.limb('Cut%d' % i, L.lean((0, 0, 1), [(0, -70), (.5, 120), (1, 150)]), L.size([(0, .7), (.4, 1.0), (1, 1.1)]), at=(0, 0, z))
        q = KB.turned((1, 0, 0), tilt)
        with k.veil([(0, 1.0), (.4, .9), (.9, 0.0)], tint=(1.0, .90, .66)):
            for flat_ in (0, 1):
                line = [add((0, 0, z), _rot(q, polar(104, 10.0 * j - 90))) for j in range(19)]
                k.strip('arc', line, 30 if flat_ else 14, {a: 1.0}, (lambda f, q=q: _rot(q, polar(1, 180 * f - 90))) if flat_ else UP)
    flash(k, 60, 'y', 0, (0, 0, 50), 'birth', .4)
    return k.made()


# --------------------------------------------------------------------------- what lies on somebody
def bless():
    """leaves of the golden woods that circle round a friend"""
    k = Fx('ElfBlessing', seqs(400, 2600, 600), sounds=[('SNDXAREJ', 'Birth', 0)], motes=[trail('Motes', GLOW, 12, 1.5, (3.0, 6.0, 1.0), LEAF, (0, 0, 8), 50.0, 40.0, cone=14.0, alpha=(0, 220, 0), on=FLOW)])
    L = k.life
    a = k.limb('Round', L.size([(0, (1.6, 1.6, .3)), (1, 1.0)], [(0, 1.0), (1, (1.6, 1.6, 1.5))]))
    rnd = random.Random(9)
    for j, (r, z, n, ms, w) in enumerate(((42, 26, 7, 2600, 1), (36, 62, 6, 2000, -1), (28, 96, 5, 1700, 1))):
        s = k.limb('Ring%d' % j, L.turning(ms, w), at=(0, 0, 0), on=a)
        for i in range(n):
            d = 360.0 * i / n + rnd.uniform(-12, 12)
            c = polar(r, d, z + rnd.uniform(-9, 9))
            b = k.limb('Leaf%d_%d' % (j, i), L.sway(KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .4)), 48, 1100 + 130 * i), at=c, on=s)
            t = KB.unit(add(polar(1, d + 90 * w), UP, rnd.uniform(-.5, .5)))
            o = KB.unit(KB.cross(t, polar(1, d)))
            h = rnd.uniform(6.5, 9.5)
            q = [add(add(c, t, -h), o, -h * .55), add(add(c, t, -h), o, h * .55), add(add(c, t, h), o, h * .55), add(add(c, t, h), o, -h * .55)]
            k.put('leaf', F.part(q, [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], {b: 1.0}, 20))
    with k.veil([(0, 0.0), (1, .55)], [(0, .55), (1, 0.0)], .55):
        k.flatp('rays', (0, 0, 5), 60, {k.limb('Ground', L.turning(9000), on=a): 1.0})
    return k.made()


def chains():
    """arcane fetters: crystals in the ground, light strung to whom they hold"""
    k = Fx('ElfChains', seqs(420, 2400, 600), sounds=[('SNDXAENS', 'Birth', 0)], motes=[trail('Motes', STAR, 14, 1.0, (3.0, 5.0, 1.0), ARCANE, (0, 0, 30), 70.0, 26.0, on=FLOW)])
    L = k.life
    top, high, _ = E.sheet().rows['crystal']
    a = k.limb('Bind', L.size([(0, (1.8, 1.8, .4)), (.7, (.95, .95, 1)), (1, 1.0)], [(0, 1.0), (1, (1.5, 1.5, .4))]))
    with k.veil([(0, 0.0), (.4, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.flatp('runes', (0, 0, 5), 74, {k.limb('Runes', L.turning(7000), on=a): 1.0})
        strings = []
        for i in range(5):
            d = 72.0 * i + 10
            p = polar(66, d, 0)
            g = shard_geo(34, 6.5, 30 + i, 6)
            q = KB.turned(KB.unit((-math.sin(math.radians(d)), math.cos(math.radians(d)), 0)), 24)
            g.P = [add(p, _rot(q, x)) for x in g.P]
            g.N = [_rot(q, x) for x in g.N]
            g.UV = [(.05 + .04 * u + .1 * i, (top + 3 + (high - 6) * v) / 1024.0) for u, v in g.UV]
            g.W = [{a: 1.0}] * len(g.P)
            k.put('gem', g)
            tip = add(p, _rot(q, (0, 0, 30)))
            for z in (44, 66):
                e = polar(17, d + 40, z)
                w = KB.unit(KB.cross(VK.sub(e, tip), UP))
                line = [VK.mix(tip, e, f) for f in (0, .33, .67, 1)]
                line = [add(x, UP, -7 * math.sin(math.pi * f)) for x, f in zip(line, (0, .33, .67, 1))]
                strings.append((line, w, KB.unit(KB.cross(w, VK.sub(e, tip)))))
        for z in (46, 64):
            k.shell('runes', (0, 0, 0), [(21, z - 5, .10), (21, z + 5, .035)], {k.limb('Belt%d' % z, L.turning(2200, 1 if z < 50 else -1), on=a): 1.0}, 14, 1)
    with k.veil([(0, 0.0), (.4, 1.0)], [(0, 1.0), (1, 0.0)], tint=(.50, .72, 1.0)):
        for line, w, o in strings:
            for s in (w, o):
                k.strip('arc', line, 4.5, {a: 1.0}, s, (.9, .45), (.02, .5))
    return k.made()


def mana():
    """a drop of mana that is given away"""
    k = Fx('ElfManaTouch', seqs(1100), sounds=[('SNDXAREJ', 'Birth', 0)], motes=[trail('Drops', GLOW, 70, .9, (7.0, 10.0, 1.0), ARCANE, (0, 0, 10), 40.0, 90.0, cone=12.0, on={'Birth': [(0, 1.0), (.4, 0.0)]}), trail('Stars', STAR, 30, .9, (4.0, 6.0, 1.0), ARCANE, (0, 0, 10), 50.0, 70.0, cone=20.0, on={'Birth': [(0, 1.0), (.5, 0.0)]})])
    a = k.limb('Rise', k.life.size([(0, .4), (.4, 1.0), (1, 1.1)]), k.life.move([(0, (0, 0, 0)), (1, (0, 0, 56))]))
    with k.veil([(0, 0.0), (.2, .9), (1, 0.0)]):
        k.flatp('runes', (0, 0, 8), 44, {k.limb('Turn', k.life.lean((0, 0, 1), [(0, 0), (.5, 90), (1, 170)]), on=a): 1.0})
    return k.made()


# --------------------------------------------------------------------------- two beings
def _being(name, times, eye, box, sounds, motes, spots=None):
    k = Fx(name, times, spots, sounds, motes)
    k.eye, k.box = eye, box
    return k


def _done(k):
    import rf_kit as K
    d, files = k.made()
    return K.fitted(d, k.eye, k.box), files


def captive():
    """a small sun held in rings of gold: the light the High Elves call up over a place"""
    c = (0.0, 0.0, 175.0)
    k = _being('ElfCaptiveSun', [('Birth', 1100, False), ('Stand', 4000, True), ('Attack', 700, False), ('Death', 1100, False)], ('Root', c, 150, 0, 8), (-60, -60, 100, 60, 60, 250),
               [('SNDXAHFT', 'Birth', 300), ('SNDXAHFT', 'Death', 0)],
               [fire('Flames', c, 30, 30, 40.0, .8, (22.0, 30.0, 10.0), {'Birth': [(.5, 1.0)], 'Stand': [(0, 1.0)], 'Attack': [(0, 1.0)]}, cone=180.0),
                trail('Motes', GLOW, 14, 2.2, (3.0, 6.0, 1.0), SUN, (0, 0, 20), 300.0, 46.0, cone=14.0, alpha=(0, 220, 0), on={'Stand': [(0, 1.0)], 'Attack': [(0, 1.0)]}),
                fire('Burst', c, 20, 130, 220.0, .6, (30.0, 48.0, 16.0), {'Death': [(0, 1.0), (.2, 0.0)]}, cone=180.0)],
               {'origin': (0, 0, 0), 'chest': c, 'overhead': add(c, (0, 0, 90))})
    L = k.life
    a = k.limb('Sun', L.size([(0, .01), (.35, .2), (.8, 1.12), (1, 1.0)], [(0, 1.0), (.15, 1.35), (.4, .01)], extra={'Attack': [(0, 1.0), (.3, 1.22), (.6, 1.0)]}), at=c)
    b = k.limb('Hover', L.hover(5, 3600), at=c, on=a)
    k.ball('core', c, 33, {k.limb('Spin', L.turning(9000, 1, (1, 0, 0)), at=c, on=b): 1.0}, 18, 11, 1.0, 3, 1.5)
    k.card('rays', c, 104, k.limb('Rays', L.pulse(.92, 1.10, 1500), at=c, on=b, face=True))
    k.glare(c, 128, k.limb('Glare', L.pulse(.92, 1.08, 1100), at=c, on=b, face=True))
    for i, (r, ax, tilt, ms, w) in enumerate(((52, (1, 0, 0), 74, 6000, 1), (60, (0, 1, 0), 62, 8000, -1), (69, (1, 1, 0), 28, 11000, 1))):
        t = k.limb('Ring%d' % i, L.turning(ms, w, KB.unit((.3 * w, .2, 1))), at=c, on=b)
        m = KB.quat_rot(KB.turned(KB.unit(ax), tilt))
        k.hoop(c, r, 1.6, 3.6, {t: 1.0}, 30, tuple(tuple(KB.turn(m, e)[j] for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))) for j in range(3)))
        for q in range(4):                                      # pointed studs on the ring
            o = KB.turn(m, polar(1, 90 * q + 45))
            top, high, _ = E.sheet().rows['gold']
            g = shard_geo(17, 4.2, 5, 4)
            z = KB.unit(o)
            x = KB.unit(KB.cross(z, UP if abs(z[2]) < .9 else (1, 0, 0)))
            y = KB.cross(z, x)
            g.P = [add(add(add(add(c, z, r - 3), x, p[0]), y, p[1]), z, p[2]) for p in g.P]
            g.N = [add(add(add((0, 0, 0), x, n[0]), y, n[1]), z, n[2]) for n in g.N]
            g.UV = [(.1 * u, (top + 4 + (high - 8) * v) / 1024.0) for u, v in g.UV]
            g.W = [{t: 1.0}] * len(g.P)
            k.put('trim', g)
    with k.veil([(0, 0.0), (1, .55)], [(0, .55), (.4, 0.0)], .55):
        k.flatp('rays', (0, 0, 7), 250, {k.limb('Ground', L.turning(30000)): 1.0})
    return _done(k)


def elemental():
    """sunfire that wears armour of gold: what a Pyromancer calls up"""
    H = {'Birth': [(.4, 1.0)], 'Stand': [(0, 1.0)], 'Walk': [(0, 1.0)], 'Attack': [(0, 1.0)]}
    k = _being('ElfSunfireElemental', [('Birth', 1100, False), ('Stand', 2400, True), ('Walk', 900, True), ('Attack', 1000, False), ('Death', 1500, False), ('Decay', 3000, False)],
               ('Head', (0, 0, 124), 74, 18, 6), (-30, -30, 0, 34, 30, 150), [('SNDXAPXB', 'Birth', 0), ('SNDXDPHX', 'Death', 0)],
               [fire('Trail', (0, 0, 14), 26, 34, 44.0, .75, (22.0, 24.0, 8.0), H, cone=30.0), fire('Heart', (0, 0, 84), 22, 20, 46.0, .6, (16.0, 20.0, 8.0), H, cone=60.0),
                fire('Burst', (0, 0, 70), 40, 160, 190.0, .7, (26.0, 40.0, 14.0), {'Death': [(0, 0.0), (.18, 1.0), (.34, 0.0)]}, cone=180.0),
                trail('Sparks', STAR, 12, 1.1, (4.0, 6.0, 1.0), SUN, (0, 0, 60), 50.0, 50.0, on=H)],
               {'origin': (0, 0, 0), 'chest': (6, 0, 84), 'overhead': (0, 0, 156), 'hand left': (26, 34, 58), 'hand right': (26, -34, 58)})
    L = k.life
    S = L.size
    fallen = lambda *z: [(0, (0, 0, 0)), (.2, (0, 0, 4)), (.55, z)]
    # the tail of fire hangs on the hips, the chest leans, the arms strike
    root = k.limb('Drift', L.move([(0, (0, 0, -20)), (1, (0, 0, 0))], extra={'Attack': [(0, (0, 0, 0)), (.3, (-8, 0, 3)), (.48, (20, 0, -2)), (1, (0, 0, 0))]}))
    hover = k.limb('Hover', L.hover(3.0, 1800), at=(0, 0, 50), on=root)
    lean = k.limb('Hips', L.lean((0, 1, 0), extra={'Walk': [(0, 16), (.5, 20), (1, 16)], 'Attack': [(0, 0), (.3, -12), (.48, 24), (1, 0)]}), at=(0, 0, 52), on=hover)
    fade = lambda n, *a, **kw: k.limb(n, S([(0, .02), (.6, 1.08), (1, 1.0)], [(0, 1.0), (.2, 1.12), (.5, .02), (1, .02)], .999), *a, **kw)
    body = fade('Body', at=(0, 0, 52), on=lean)
    tail = k.limb('Tail', L.sway((0, 1, 0), 7, 1300), at=(0, 0, 52), on=body)
    k.shell('core', (0, 0, 0), [(3, 2, 0.0), (10, 14, .25), (17, 32, .5), (20, 52, .8)], {tail: 1.0}, 14, 2, wild=.12)
    k.shell('blaze', (0, 0, 0), [(8, -2, 1.2), (19, 14, .9), (25, 34, .5), (24, 58, 0.0)], {tail: 1.0}, 14, 2, wild=.1, seed=3)
    k.shell('core', (0, 0, 0), [(19, 50, 0.0), (15, 62, .2), (19, 78, .45), (24, 92, .7), (19, 104, .9), (7, 111, 1.05)], {body: 1.0}, 14, 2)
    k.shell('blaze', (0, 0, 0), [(23, 50, 1.2), (20, 62, .9), (25, 80, .55), (30, 96, .2), (22, 114, 0.0)], {body: 1.0}, 14, 2, seed=5)
    # the armour: a belt, a collar, a plate before the heart; it falls when the fire goes out
    belt = k.limb('Belt', L.move(death=fallen(0, 0, -47)), at=(0, 0, 54), on=lean)
    k.lathe({belt: 1.0}, [(23, 46), (26, 48), (26, 58), (23, 60)], ['gold', 'scroll', 'gold'], 16)
    for i in range(5):                                          # tassets
        d = -72 + 36 * i
        q = [polar(26.5, d - 13, 50), polar(26.5, d + 13, 50), polar(31, d + 9, 30), polar(32, d, 24), polar(31, d - 9, 30)]
        top, high, _ = E.sheet().rows['scroll']
        uv = [(.1 * i, (top + high - 1) / 1024.0), (.1 * i + .055, (top + high - 1) / 1024.0), (.1 * i + .05, (top + high * .3) / 1024.0), (.1 * i + .028, (top + 1) / 1024.0), (.1 * i + .005, (top + high * .3) / 1024.0)]
        for ts in ([(0, 1, 2), (0, 2, 4), (4, 2, 3)], [(2, 1, 0), (4, 2, 0), (3, 2, 4)]):
            k.put('trim', F.part(q, uv, ts, {belt: 1.0}, 20))
    chest = k.limb('Plate', L.move(death=fallen(10, 4, -76)), L.lean((0, 1, 0), death=[(0, 0), (.2, 0), (.55, 78)]), at=(0, 0, 88), on=lean)
    k.lathe({chest: 1.0}, [(20, 72), (25, 76), (29, 90), (28, 96), (20, 107), (15, 109), (14, 112)], ['gold', 'scroll', 'gold', 'arcade', 'gold', 'gold'], 16, how=lambda g: _part(g, lambda p: p[0] > -9 or p[2] > 95))
    top, high, _ = E.sheet().rows['crystal']
    g = shard_geo(17, 6.5, 8, 6)
    g.P = [(27 + p[0] * .5, p[1], 78 + p[2]) for p in g.P]
    g.UV = [(.2 + .05 * u, (top + 3 + (high - 6) * v) / 1024.0) for u, v in g.UV]
    g.W = [{chest: 1.0}] * len(g.P)
    k.put('gem', g)
    head = k.limb('Head', L.lean((0, 1, 0), extra={'Walk': [(0, -14)], 'Attack': [(0, 0), (.3, 8), (.48, -18), (1, 0)]}), at=(0, 0, 110), on=lean)
    flame = k.limb('HeadFire', S([(0, .02), (.6, .02), (1, 1.0)], [(0, 1.0), (.3, .02)], .999), at=(0, 0, 112), on=head)
    k.shell('core', (2, 0, 0), [(4, 110, 0.0), (9, 118, .3), (9.5, 126, .5), (6, 138, .8), (0, 152, 1.1)], {flame: 1.0}, 10, 2)
    for i in range(5):
        w = k.limb('Hair%d' % i, L.sway((0, 1, 0), 9, 700 + 130 * i), at=(0, 0, 118), on=flame)
        k.tongue(i % 4, polar(4.5, 72 * i, 112), 46 - 3 * i, 24, {w: 1.0}, 72 * i, 1)
    crown = k.limb('Crown', L.move(death=fallen(-14, 10, -116)), L.lean((1, 0, 0), death=[(0, 0), (.2, 0), (.55, 60)]), at=(0, 0, 124), on=head)
    k.lathe({crown: 1.0}, [(10.6, 119), (11.8, 120), (11.8, 125), (10.6, 126)], ['gold', 'gold', 'gold'], 14, (1, 0, 0))
    top, high, _ = E.sheet().rows['gold']
    for i in range(7):
        d = -78 + 26 * i
        g = shard_geo(15 if i == 3 else 11 - abs(i - 3), 2.5, 4, 4)
        q = KB.turned((-math.sin(math.radians(d)), math.cos(math.radians(d)), 0), 14)
        g.P = [add(add((1, 0, 0), polar(11.4, d, 124)), _rot(q, p)) for p in g.P]
        g.N = [_rot(q, p) for p in g.N]
        g.UV = [(.1 * u, (top + 4 + (high - 8) * v) / 1024.0) for u, v in g.UV]
        g.W = [{crown: 1.0}] * len(g.P)
        k.put('trim', g)
    for s, n in ((1, 'L'), (-1, 'R')):
        sh = (0.0, 31.0 * s, 98.0)
        el, ha = (8.0, 44.0 * s, 76.0), (30.0, 38.0 * s, 58.0)
        strike = [(0, 0), (.28, 118), (.46, -52), (.62, -40), (1, 0)] if s < 0 else [(0, 0), (.3, -26), (.48, 40), (1, 0)]
        up = k.limb('Arm' + n, L.lean((0, 1, 0), extra={'Walk': [(0, 26 + 8 * s), (.5, 26 - 8 * s), (1, 26 + 8 * s)], 'Attack': [(f, -v) for f, v in strike], 'Stand': [(0, 0), (.5, 5 * s), (1, 0)]}), at=sh, on=lean)
        lo = k.limb('Fore' + n, L.lean((0, 1, 0), extra={'Attack': [(0, 0), (.28, -34), (.46, 12), (1, 0)]}), at=el, on=up)
        a1 = k.limb('ArmFire' + n, S([(0, .02), (.6, .02), (1, 1.0)], [(0, 1.0), (.35, .02)], .999), at=sh, on=up)
        a2 = k.limb('ForeFire' + n, S([(0, .02), (.7, .02), (1, 1.0)], [(0, 1.0), (.3, .02)], .999), at=el, on=lo)
        for p, q, r0, r1, w in ((sh, el, 8.5, 6.5, a1), (el, ha, 7.0, 7.5, a2)):
            d = VK.sub(q, p)
            n1 = KB.unit(KB.cross(d, UP))
            n2 = KB.unit(KB.cross(d, n1))
            rows, uvs = [], []
            for i in range(9):
                t = 2 * math.pi * i / 8
                rows.append([add(add(add(p, d, f), n1, (r0 + (r1 - r0) * f) * m * math.cos(t)), n2, (r0 + (r1 - r0) * f) * m * math.sin(t)) for f, m in ((-.10, .55), (.15, 1.0), (.7, 1.0), (1.05, .7))])
                uvs.append([(i / 4.0, .5 * f) for f in (0, .2, .8, 1)])
            k.put('core', F.loft(rows, uvs, {w: 1.0}, True, 80))
        fist = k.limb('Fist' + n, S([(0, .02), (.75, .02), (1, 1.0)], [(0, 1.0), (.25, .02)], .999), L.sway((1, 0, 0), 8, 620), at=ha, on=lo)
        for i in range(3):
            k.tongue((i + (s > 0)) % 4, add(ha, (0, 0, -10)), 34, 26, {fist: 1.0}, 60 * i, 1)
        k.ball('core', ha, 9.5, {fist: 1.0}, 9, 6, 1.0, 2, 1)
        k.glare(ha, 24, k.limb('Glow' + n, L.pulse(.8, 1.2, 460), at=ha, on=fist, face=True))
        # pauldron and bracer
        pa = k.limb('Pauldron' + n, L.move(death=fallen(-6, 26 * s, -92)), L.lean((1, 0, 0), death=[(0, 0), (.2, 0), (.55, 70 * s)]), at=sh, on=up)
        m = KB.quat_rot(KB.turned((1, 0, 0), -38 * s))
        k.lathe({pa: 1.0}, [(17, -4), (18.5, -2), (17, 6), (11, 13), (4, 17), (0, 24)], ['gold', 'scroll', 'gold', 'gold', 'gold'], 12, how=lambda g, m=m, sh=sh: _set(g, m, add(sh, (0, 2 * s, 4))))
        br = k.limb('Bracer' + n, L.move(death=fallen(6, 18 * s, -62)), at=el, on=lo)
        d = KB.unit(VK.sub(ha, el))
        x = KB.unit(KB.cross(d, UP))
        y = KB.cross(d, x)
        mm = tuple((x[j], y[j], d[j]) for j in range(3))
        k.lathe({br: 1.0}, [(8.6, 5), (9.8, 6), (10.6, 19), (12.4, 21), (11.0, 23)], ['gold', 'scroll', 'gold', 'gold'], 12, how=lambda g, mm=mm, el=el: _set(g, mm, el, True))
    k.glare((6, 0, 90), 62, k.limb('Glare', L.pulse(.85, 1.1, 900), at=(6, 0, 90), on=body, face=True))
    return _done(k)


def _part(g, keep):
    """only the faces whose middle keep() wants"""
    g = g.copy()
    g.T = [t for t in g.T if keep([sum(g.P[i][j] for i in t) / 3.0 for j in range(3)])]
    back = [t[::-1] for t in g.T]                               # armour one sees from both sides
    g.T = g.T + back
    return KB.tidy(g)


def _set(g, m, c, rows=False):
    g = g.copy()
    f = (lambda p: tuple(KB.dot(r, p) for r in m)) if rows else (lambda p: KB.turn(m, p))
    g.P = [add(c, f(p)) for p in g.P]
    g.N = [f(n) for n in g.N]
    return g


MAKERS = {'sunshot': sunshot, 'arrow': arrow, 'firearrow': firearrow, 'bolt': bolt, 'spark': spark, 'holy': holy, 'firewall': firewall, 'sunray': sunray, 'flare': flare, 'light': light,
          'frost': frost, 'disrupt': disrupt, 'algid': algid, 'sand': sand, 'blades': blades, 'rush': rush, 'bless': bless, 'chains': chains, 'mana': mana, 'captive': captive,
          'elemental': elemental}


def effect(key):
    return MAKERS[key]()
