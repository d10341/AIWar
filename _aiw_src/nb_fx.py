"""The effects of the Nerubians: eggs that burst, sheets of silk, webs of ice, earth that opens, bile, and what they shoot.

Pictures: Cobweb, Spun and EggShell are those of the buildings (rf_nest); NerubBile (a pool above, a splash below), NerubIceWeb,
NerubGale (snow on the wind, tiles sideways) and NerubEarth are made here. Sequences as in ng_fx: shown once = a single
'Birth'; what stays has Birth, Stand and Death. effect(key) -> (model, {path: BLP bytes})."""
import math
import random

import forge as F
import kitbash as KB
import ng_fx as X
import rf_house as RH
import rf_kit as K
import rf_nest as RN
import vd_assets as VA
import vd_kit as VK
from ng_fx import HIT, ONCE, mist, seqs, spray, trail

DIR, UP = RN.DIR, (0.0, 0.0, 1.0)
add, polar = VK.add, VK.polar
GREEN = ((.55, 1.0, .35), (.40, .85, .25), (.12, .35, .10))
PALE = ((.95, .95, 1.0), (.90, .92, 1.0), (.70, .75, .85))
ICE = ((.65, .90, 1.0), (.85, 1.0, 1.0), (.35, .60, 1.0))
SOUL = ((.75, .55, 1.0), (.55, .95, .80), (.20, .30, .60))
LIGHTS = {'g': 'Textures\\Green_Glow2.blp', 'b': 'Textures\\Blue_Glow2.blp', 'p': 'Textures\\Purple_Glow.blp'}
GLOW, STAR, SNOW, DUST, DROP = 'Textures\\GenericGlow1.blp', 'Textures\\star4_32.blp', 'Textures\\Snowflake.blp', 'Textures\\Dust5A.blp', 'Textures\\WaterBlobs1.blp'


def _rot(q, p):
    return KB.turn(KB.quat_rot(q), p)


# --------------------------------------------------------------------------- pictures
def _bile():
    """256 x 256: a pool with bubbles and a torn edge in the upper three quarters, a splash in the lowest"""
    from PIL import Image
    n, n2 = X._noise(6, 6, 11), X._noise(14, 14, 12)
    cells = X._web(8, 8, 5, .7)
    im = Image.new('RGBA', (256, 256))
    px = im.load()
    ramp = [(10, 26, 8), (38, 84, 18), (96, 160, 30), (176, 222, 62), (240, 255, 170)]

    def colour(l):
        l = max(0.0, min(.999, l)) * 4
        i = int(l)
        return tuple(int(a + (b - a) * (l - i)) for a, b in zip(ramp[i], ramp[i + 1]))
    for y in range(192):
        for x in range(192):
            u, v = (x + .5) / 192, (y + .5) / 192
            r = math.hypot(u * 2 - 1, v * 2 - 1)
            k, q = n(u, v), n2(u, v)
            e = cells(u, v)
            l = .20 + .36 * k + .16 * q + .50 * (1 - X._s(.02, .16, e)) * X._s(.35, .65, k) + .30 * X._s(.42, .75, e) * X._s(.5, .8, q)
            edge = .74 + .24 * (n(u + .3, v + .1) - .5) * 2 * .55 + .16 * (q - .5)
            rim = math.exp(-((r - edge + .05) / .05) ** 2)
            a = 1 - X._s(edge - .04, edge + .05, r)
            px[x, y] = colour(l + .35 * rim) + (int(238 * a),)
    drops = X._noise(26, 5, 21)
    for y in range(64):
        for x in range(256):
            u, v = (x + .5) / 256, (y + .5) / 64
            h = .30 + .42 * (.5 + .5 * math.sin(u * 2 * math.pi * 7 + 2 * math.sin(u * 2 * math.pi * 2))) * (.55 + .45 * math.sin(u * 2 * math.pi * 3 + 1) ** 2)
            a = X._s(1 - h - .05, 1 - h + .07, v)
            d = drops(u, v)
            a = max(a, X._s(.74, .82, d) * X._s(.05, .2, v))
            px[x, 192 + y] = colour(.30 + .45 * d + .25 * (1 - v)) + (int(235 * a),)
    return im


def _gale():
    """snow torn along by the wind; repeats sideways"""
    from PIL import Image
    a, b = X._noise(5, 9, 31), X._noise(12, 26, 32)
    rnd = random.Random(4)
    im = Image.new('RGBA', (256, 128))
    px = im.load()
    for y in range(128):
        for x in range(256):
            u, v = (x + .5) / 256, (y + .5) / 128
            t = .55 * a(u, v) + .45 * b(u, v)
            t = X._s(.42, .82, t) * math.sin(math.pi * min(1, max(0, v))) ** .7
            px[x, y] = (int(205 + 50 * t), int(225 + 30 * t), 255, int(235 * t))
    for _ in range(230):
        x, y, s = rnd.randrange(256), rnd.randrange(8, 120), rnd.choice((0, 0, 1))
        for i in range(-2 - s, 3 + s):
            q = px[(x + i) % 256, y]
            px[(x + i) % 256, y] = (255, 255, 255, max(q[3], 225 - 50 * abs(i)))
    return im


_pics = {}


def _earth():
    """the heap's own picture; the hole in its middle is black"""
    from PIL import Image
    im = K.bake([mound_geo(70, 46)], RN.EARTH, 128, 5, form=1.1, grain=.22, level=.56)[0].convert('RGB')
    night = Image.new('L', (1, 128))
    night.putdata([max(26, min(255, int(255 - 1500 * (y / 127.0 - .74)))) for y in range(128)])
    return Image.composite(im, Image.new('RGB', im.size, (6, 5, 8)), night.resize(im.size)).convert('RGBA')


def picture(name):
    if name not in _pics:
        _pics[name] = {
            'silk': RN.cobweb, 'cocoon': RN.spun, 'shell': RN.eggshell, 'bile': _bile, 'gale': _gale,
            'iceweb': lambda: RH.web(256, 9, 13, 7, 1.0, (176, 222, 255), .92),
            'earth': _earth,
            'fang': lambda: K.bake([fang_geo(50, 6)], K.BONE, 64, 4, form=1.2, grain=.16, level=.50)[0],
            'ice': lambda: K.bake([shard_geo(60, 14, 3)], [(0, (16, 44, 96)), (70, (40, 98, 170)), (130, (84, 158, 222)), (190, (150, 210, 250)), (255, (236, 250, 255))], 64, 4, form=1.2, grain=.16, level=.40)[0],
        }[name]()
    return _pics[name]


FILES = {'silk': 'Cobweb', 'cocoon': 'Spun', 'shell': 'EggShell', 'bile': 'NerubBile', 'gale': 'NerubGale', 'iceweb': 'NerubIceWeb', 'earth': 'NerubEarth', 'ice': 'NerubIce', 'fang': 'NerubFang'}


# --------------------------------------------------------------------------- the maker
class Fx(X.Fx):
    ORDER = ('earth', 'ice', 'fang', 'shell', 'cocoon', 'glob', 'bile', 'silk', 'iceweb', 'crown', 'thread', 'gale', 'galeb', 'lightg', 'lightb', 'lightp')

    def material(self, name):
        b = self.b
        T = lambda p, w=3: b.texture(p if '\\' in p else '%s%s.blp' % (DIR, FILES[p]), 0, w)
        if name in ('earth', 'ice', 'cocoon', 'fang'):
            return b.material((0, 0, T(name)))
        if name == 'shell':
            return b.material((0, 0, b.texture('', 1)), (2, 0, T('shell')))
        if name == 'glob':                                      # a ball of bile: the pool's own picture, solid
            return b.material((0, 0x1, T('bile'), b.flow(1, 0, 5000)))
        if name in ('bile', 'silk', 'iceweb'):
            return b.material((2, 0x11 if name != 'silk' else 0x10, T(name, 0)))
        if name == 'crown':
            return b.material((2, 0x11, T('bile', 1)))
        if name == 'thread':
            return b.material((2, 0x11, T('silk', 0)))
        if name in ('gale', 'galeb'):
            return b.material((2 if name == 'gale' else 3, 0x11, T('gale', 1), b.flow(1 if name == 'gale' else -1, 0, 1500 if name == 'gale' else 2100)))
        if name[:5] == 'light':
            return b.material((3, 0x11, T(LIGHTS[name[5]], 0)))
        raise KeyError(name)

    def made(self):
        used = {m for m, _ in self.parts}
        want = {'glob': 'bile', 'crown': 'bile', 'thread': 'silk', 'galeb': 'gale'}
        names = {want.get(m, m) for m in used if m[:5] != 'light'}
        return self.finish(), {'%s%s.blp' % (DIR, FILES[n]): VA.blp_encode(picture(n)) for n in names}

    # ---- pieces
    def sheet_(self, mat, c, r, W, dome=8.0, turn=0.0):
        self.put(mat, RH.disc(c, r, 22, dome, W, turn))

    def pool(self, c, r, W, turn=0.0, mat='bile'):
        """the round picture of a pool, flat on the ground"""
        q = [add(c, polar(r * math.sqrt(2), 45 + 90 * i + turn)) for i in range(4)]
        uv = [(.745, .745), (.005, .745), (.005, .005), (.745, .005)] if mat == 'bile' else [(1, 1), (0, 1), (0, 0), (1, 0)]
        self.put(mat, F.part(q, uv, [(0, 1, 2), (0, 2, 3)], W, 20))

    def glare(self, c, r, on, hue='g'):
        g = KB.Geo()
        g.P = [(c[0], c[1] - r, c[2] - r), (c[0], c[1] + r, c[2] - r), (c[0], c[1] + r, c[2] + r), (c[0], c[1] - r, c[2] + r)]
        g.N, g.UV, g.T = [(1.0, 0.0, 0.0)] * 4, [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)], [(0, 1, 2), (0, 2, 3)]
        g.W = [{on: 1.0}] * 4
        self.put('light' + hue, g)

    def crown(self, name, c, r, h, on=0, t0=0.0, t1=.6, seq='birth', times=1, seed=1):
        """bile that splashes up and falls back"""
        d = t1 - t0
        key = [(0, (.01, .01, .01)), (t0, (.25, .25, .10)), (t0 + d * .3, (.75, .75, 1.0)), (t0 + d * .62, (1.0, 1.0, .85)), (t1, (1.28, 1.28, .10))]
        fade = [(0, 0.0), (t0, 0.0), (t0 + d * .06, 1.0), (t0 + d * .7, 1.0), (t1, 0.0)]
        q = self.limb(name, self.life.size(**({'birth': key} if seq == 'birth' else {'birth': [(0, (.01,) * 3)], 'death': key, 'rest': .01})), at=c, on=on)
        with self.veil(**({'birth': fade} if seq == 'birth' else {'birth': [(0, 0.0)], 'death': fade, 'rest': 0.0})):
            n = 16
            for s, (a, b, z) in enumerate(((.5, 1.0, 1.0), (.3, .62, 1.25))):
                rows, uvs = [], []
                for i in range(n + 1):
                    w = 360.0 * i / n + 80 * s
                    rows.append([add(add(c, polar(r * (a + (b - a) * f ** 1.4), w)), UP, h * z * f - 3) for f in (0, .5, 1)])
                    uvs.append([(times * i / float(n) + .13 * seed, .998 - .245 * f) for f in (0, .5, 1)])
                self.put('crown', F.loft(rows, uvs, {q: 1.0}, True, 80))
        return q


def mound_geo(r, h, n=22, seed=3):
    """broken earth heaped up round a hole"""
    rnd = random.Random(seed)
    prof = ((1.0, -.06), (.86, .20), (.72, .54), (.60, .87), (.50, 1.0), (.41, .90), (.32, .60), (.24, .20), (.14, .08), (0.0, .06))
    m = len(prof) - 1
    lump = [[rnd.uniform(-1, 1) for _ in range(8)] for _ in range(m + 1)]
    grit = [[rnd.uniform(-1, 1) for _ in range(n)] for _ in range(m + 1)]

    def jag(i, j):                                              # broad lumps, small stones on them
        t = 8.0 * (i % n) / n
        a, f = int(t), t - int(t)
        f = f * f * (3 - 2 * f)
        return 1 + .17 * (lump[j // 2][a % 8] * (1 - f) + lump[j // 2][(a + 1) % 8] * f) + .07 * grit[j][i % n]
    rows, uv = [], []
    for i in range(n + 1):
        a = 360.0 * i / n
        rows.append([add(polar(r * f * jag(i, j), a), UP, h * z * (jag(i, j) if z > 0 else 1)) for j, (f, z) in enumerate(prof)])
        uv.append([(i / float(n), j / float(m)) for j in range(m + 1)])
    return F.loft(rows, uv, {0: 1.0}, True, 48)


def fang_geo(high, r, bend=0.0, n=8, m=7):
    """a tooth that curves along y to its point"""
    rows, uv = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        rows.append([(r * .72 * (1 - (j / float(m)) ** 1.7) * math.cos(a), r * (1 - (j / float(m)) ** 1.7) * math.sin(a) + bend * (j / float(m)) ** 2, high * j / float(m)) for j in range(m + 1)])
        uv.append([(i / float(n), 1.0 - j / float(m)) for j in range(m + 1)])
    return F.loft(rows, uv, {0: 1.0}, True, 75)


def shard_geo(high, r, seed=1, n=5):
    """a splinter with a point"""
    rnd = random.Random(seed)
    q = [r * rnd.uniform(.72, 1.15) for _ in range(n)]
    top = (rnd.uniform(-.3, .3) * r, rnd.uniform(-.3, .3) * r, high)
    rows, uv = [], []
    for i in range(n + 1):
        a = 360.0 * i / n
        rows.append([polar(q[i % n] * .75, a, -4), polar(q[i % n], a, high * .28), top])
        uv.append([(i / float(n), 1.0), (i / float(n), .66), (i / float(n), 0.0)])
    return F.loft(rows, uv, {0: 1.0}, True, 20)


def ball(c, r, W, n=12, m=8, tall=1.0, u=1.0, v0=0.0, v1=1.0, bumps=0.0, seed=1):
    rnd = random.Random(seed)
    jag = [[1 + bumps * rnd.uniform(-1, 1) for _ in range(n)] for _ in range(m + 1)]
    rows, uv = [], []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        col, w = [], []
        for j in range(m + 1):
            p = math.pi * j / m - math.pi / 2
            q = r * (jag[j][i % n] if 0 < j < m else 1.0)
            col.append(add(c, (q * math.cos(p) * math.cos(t), q * math.cos(p) * math.sin(t), q * tall * math.sin(p))))
            w.append((u * i / n, v1 + (v0 - v1) * j / m))
        rows.append(col)
        uv.append(w)
    return F.loft(rows, uv, W, True, 80)


def thrown(k, name, g, c, way, high, t1, spin, seed, t0=0.0, seq='birth'):
    """a piece that flies up, turns over and falls: its limb"""
    keys = [(0, (0, 0, 0)), (t0, (0, 0, 0))]
    n = 6
    for i in range(1, n + 1):
        f = i / float(n)
        keys.append((t0 + (t1 - t0) * f, (way[0] * f, way[1] * f, high * 4 * f * (1 - f) - (c[2] + 6) * f * f)))
    turn = [(0, KB.turned(spin, 0)), (t0, KB.turned(spin, 0))] + [(t0 + (t1 - t0) * i / 4.0, KB.turned(spin, (seed % 3 + 2) * 60.0 * i)) for i in range(1, 5)]
    size = [(0, 1.0), (max(.01, t1 - .02), 1.0), (min(1, t1 + .12), .01)]
    if seq == 'birth':
        tr = k.life.move(keys) + KB.track(b'KGRT', k.life.keys(KB.turned(spin, 0), turn)) + k.life.size(size)
    else:
        tr = k.life.move([(0, (0, 0, 0))], keys) + KB.track(b'KGRT', k.life.keys(KB.turned(spin, 0), None, turn)) + k.life.size([(0, .01)], [(0, .01), (.01, 1.0)] + size[1:], .01)
    return k.limb(name, tr, at=c)


# --------------------------------------------------------------------------- the effects
def hatch():
    """an egg bursts and something climbs out of it"""
    k = Fx('NerubHatch', seqs(1500), sounds=[('SNDXDEGS', 'Birth', 0), ('SNDXAUCB', 'Birth', 120)],
           motes=[spray('Slime', (0, 0, 24), 26, 210, 190, .8, (5.0, 9.0, 6.0), colours=GREEN, picture=DROP, fall=420.0), mist('Vapour', (0, 0, 20), 30, 60, 30, 1.1, (14.0, 34.0, 48.0), colours=GREEN, alpha=(0, 90, 0))])
    rnd = random.Random(7)
    g0 = RN.egg_geo(62, 24, 0.0, 12, 8)
    part = {}
    for t in g0.T:
        c = [sum(g0.P[i][q] for i in t) / 3 for q in range(3)]
        part.setdefault((int(math.degrees(math.atan2(c[1], c[0])) % 360 // 60), int(c[2] > 22) + int(c[2] > 44)), []).append(t)
    for j, (key, ts) in enumerate(sorted(part.items())):
        g = g0.copy()
        g.T = ts
        g = KB.tidy(g)
        c = tuple(sum(p[q] for p in g.P) / len(g.P) for q in range(3))
        a = 60 * key[0] + 30 + rnd.uniform(-14, 14)
        b = thrown(k, 'Shell%d' % j, g, c, polar(rnd.uniform(46, 96) * (1.1 - .18 * key[1]), a), 26 + 22 * key[1] + rnd.uniform(0, 14), rnd.uniform(.40, .56), KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .3)), j, .05)
        back = g.copy()                                         # the inside of the shell
        back.T = [(x, z, y) for x, y, z in back.T]
        back.N = [tuple(-v for v in n) for n in back.N]
        for q in (g, back):
            q.W = [{b: 1.0}] * len(q.P)
            k.put('shell', q)
    k.crown('Crown', (0, 0, 0), 40, 46, t0=.04, t1=.46)
    s = k.limb('Sheet', k.life.size([(0, (.35, .35, 1)), (.25, (1.05, 1.05, 1)), (1, (1.15, 1.15, 1))]))
    with k.veil([(0, .9), (.45, .85), (1, 0.0)]):
        k.sheet_('silk', (0, 0, 3), 62, {s: 1.0}, 4)
    with k.veil([(0, 1.0), (.5, .8), (1, 0.0)]):
        k.pool((0, 0, 4), 40, {s: 1.0}, 20)
    return k.made()


def _sheet(name, mat, sound, r=200, spikes=0, motes=()):
    k = Fx(name, seqs(600, 3000, 900), sounds=[(sound, 'Birth', 0)], motes=motes)
    L = k.life
    a = k.limb('Sheet', L.size([(0, (.08, .08, 1)), (.45, (1.06, 1.06, 1)), (.7, (.97, .97, 1)), (1, 1.0)], [(0, 1.0), (1, (.94, .94, 1))]))
    b = k.limb('Upper', L.size([(0, (.05, .05, 1)), (.25, (.05, .05, 1)), (.75, (1.05, 1.05, 1)), (1, 1.0)], [(0, 1.0), (1, (.9, .9, 1))]))
    with k.veil([(0, 0.0), (.2, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.sheet_(mat, (0, 0, 5), r, {a: 1.0}, 7)
        k.sheet_(mat, (0, 0, 12), r * .66, {b: 1.0}, 12, 47)
    rnd = random.Random(5)
    for i in range(spikes):
        d, q = 360.0 * i / spikes + rnd.uniform(-14, 14), r * rnd.uniform(.28, .86)
        c = polar(q, d, 2)
        t = .15 + .5 * q / r
        w = k.limb('Ice%d' % i, L.size([(0, .01), (t, .01), (t + .16, (1.1, 1.1, 1.25)), (t + .3, 1.0)], [(0, 1.0), (.55, (1, 1, .9)), (1, (.6, .6, .02))]), at=c)
        g = shard_geo(rnd.uniform(26, 52), rnd.uniform(7, 11), i)
        lean = KB.turned(KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)), rnd.uniform(6, 24))
        g.P = [add(c, _rot(lean, p)) for p in g.P]
        g.N = [_rot(lean, p) for p in g.N]
        g.W = [{w: 1.0}] * len(g.P)
        k.put('ice', g)
    return k


def web():
    """a sheet of silk over the ground"""
    return _sheet('NerubWeb', 'silk', 'SNDXAWEB').made()


def iceweb():
    return _sheet('NerubIceWeb', 'iceweb', 'SNDXAUFN', 200, 11, [mist('Cold', (0, 0, 14), 170, 26, 12, 1.8, (20.0, 46.0, 60.0), {'Stand': [(0, 1.0)], 'Birth': [(0, 1.0)]}, colours=ICE, alpha=(0, 60, 0))]).made()


def snare():
    """whoever is held fast in silk"""
    k = Fx('NerubSnare', seqs(420, 2400, 700), sounds=[('SNDXAWEB', 'Birth', 0)])
    L = k.life
    a = k.limb('Ring', L.size([(0, (1.9, 1.9, .2)), (.7, (.94, .94, 1.05)), (1, 1.0)], [(0, 1.0), (1, (1.25, 1.25, .3))]))
    with k.veil([(0, 0.0), (.4, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.sheet_('silk', (0, 0, 3), 62, {a: 1.0}, 5)
        for j, (z0, z1, r0, r1) in enumerate(((0, 30, 40, 33), (18, 56, 35, 25))):       # silk drawn tight round it
            rows, uvs = [], []
            for i in range(19):
                w = 20.0 * i + 25 * j
                wob = 1 + .10 * math.sin(math.radians(w * 3 + 60 * j))
                rows.append([polar(r0 * wob, w, z0), polar((r0 + r1) * .5 * wob * .94, w, (z0 + z1) * .5), polar(r1 * wob, w, z1 + 5 * math.sin(math.radians(w * 2)))])
                uvs.append([(.10 + .8 * abs((i / 9.0) % 2 - 1), v) for v in (.70, .50, .30)])
            k.put('silk', F.loft(rows, uvs, {a: 1.0}, True, 80))
        rnd = random.Random(3)
        for i in range(8):                                      # threads that tie it to the ground
            d = 45 * i + rnd.uniform(-12, 12)
            p, q = polar(rnd.uniform(60, 78), d, 0), polar(26, d + rnd.uniform(-20, 20), rnd.uniform(26, 58))
            s = KB.unit(KB.cross(VK.sub(q, p), UP))
            for o in (s, KB.unit(KB.cross(VK.sub(q, p), s))):
                k.put('thread', VK.loft([[add(p, o, 5), add(p, o, -5)], [add(VK.mix(p, q, .5), o, 2.6), add(VK.mix(p, q, .5), o, -2.6)], [add(q, o, 4), add(q, o, -4)]], [[(.97, .42), (.97, .58)], [(.77, .45), (.77, .55)], [(.57, .46), (.57, .54)]], {a: 1.0}, 80))
    return k.made()


def mound():
    """the earth opens and closes again: somebody goes down or comes up"""
    k = Fx('NerubMound', seqs(1700), sounds=[('SNDXABRW', 'Birth', 0)],
           motes=[mist('Dust', (0, 0, 12), 60, 90, 60, 1.1, (22.0, 52.0, 74.0), colours=((.42, .36, .34), (.36, .31, .30), (.22, .19, .20)), alpha=(0, 150, 0), flags=0x8000),
                  spray('Dirt', (0, 0, 8), 34, 150, 230, .8, (3.0, 4.0, 3.0), colours=((.40, .33, .30), (.30, .25, .23), (.2, .17, .16)), picture='Textures\\RockParticle.blp', filter=1, fall=480.0)])
    L = k.life
    a = k.limb('Mound', L.size([(0, (.3, .3, .02)), (.16, (.95, .95, 1.12)), (.26, 1.0), (.62, 1.0), (1, (1.12, 1.12, .02))]))
    k.put('earth', _on(mound_geo(66, 34), a))
    rnd = random.Random(9)
    for i in range(11):
        d = 360 / 11.0 * i + rnd.uniform(-12, 12)
        g = ball((0, 0, 0), rnd.uniform(5, 10), {0: 1.0}, 7, 5, .8, 1.0, 0, .7, .22, i)
        c = polar(rnd.uniform(14, 34), d, 14)
        b = thrown(k, 'Clod%d' % i, g, c, polar(rnd.uniform(30, 90), d), rnd.uniform(40, 96), rnd.uniform(.42, .62), KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .2)), i, .04)
        g.P = [add(p, c) for p in g.P]
        k.put('earth', _on(g, b))
    return k.made()


def _on(g, b):
    g.W = [{b: 1.0}] * len(g.P)
    return g


def bile():
    """a pool that eats at whoever stands in it"""
    k = Fx('NerubBilePool', seqs(700, 3200, 1100), sounds=[('SNDXSABI', 'Birth', 0)],
           motes=[mist('Vapour', (0, 0, 10), 150, 24, 20, 1.8, (18.0, 44.0, 64.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}, colours=GREEN, alpha=(0, 80, 0)),
                  spray('Drops', (0, 0, 4), 150, 26, 90, .7, (3.0, 5.0, 3.0), {'Stand': [(0, 1.0)]}, colours=GREEN, picture=DROP, fall=260.0, cone=10.0)])
    L = k.life
    a = k.limb('Pool', L.size([(0, (.1, .1, 1)), (.7, (1.05, 1.05, 1)), (1, 1.0)], [(0, 1.0), (1, (1.05, 1.05, 1))]))
    s1 = k.limb('Turn1', L.turning(26000, 1), on=a)
    s2 = k.limb('Turn2', L.turning(17000, -1), on=a)
    with k.veil([(0, 0.0), (.3, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.pool((0, 0, 5), 190, {s1: 1.0})
    with k.veil([(0, 0.0), (.6, .6)], [(0, .6), (1, 0.0)], .6):
        k.pool((0, 0, 9), 128, {s2: 1.0}, 33)
    rnd = random.Random(8)
    with k.veil([(0, 0.0), (.8, .9)], [(0, .9), (.5, 0.0)], .9):
        for i in range(9):                                      # bubbles that swell and burst
            c = polar(rnd.uniform(20, 135), 40 * i + rnd.uniform(-15, 15), 5)
            b = k.limb('Bubble%d' % i, L.journey([(0, 0, 0), (0, 0, 4)], 1300 + 210 * i, .11 * i, [(0, .05), (.55, .9), (.86, 1.15), (.90, .05), (1, .05)], 10), at=c, on=a)
            r = rnd.uniform(9, 17)
            k.put('bile', ball(c, r, {b: 1.0}, 9, 5, .72, .7, .1, .6))
    return k.made()


def missile(name, sounds, motes, ms=700, death=900):
    k = Fx(name, seqs(40, ms, death), sounds=[(sounds[0], 'Birth', 0), (sounds[1], 'Death', 0)], motes=motes)
    k.core = k.limb('Core', k.life.size(death=[(0, 1.0), (.04, .01)]))
    return k


def bileshot():
    """a glob of bile, thrown far"""
    k = missile('NerubBileShot', ('SNDXMCAL', 'SNDXMCAH'), [trail('Drip', DROP, 60, .6, (12.0, 9.0, 3.0), GREEN, (-8, 0, 0), 8.0, 14.0), trail('Fume', DUST, 26, .8, (10.0, 24.0, 34.0), GREEN, (-10, 0, 0), 6.0, 6.0, (110, 70, 0)),
                                                            spray('Hit', (0, 0, 0), 60, 330, 220, .8, (7.0, 12.0, 8.0), HIT, 80.0, colours=GREEN, picture=DROP)])
    t = k.limb('Turn', k.life.turning(600, 1, KB.unit((.4, 1, 0))), on=k.core)
    k.put('glob', ball((0, 0, 0), 15, {t: 1.0}, 12, 8, 1.0, .7, .06, .60, .12, 5))
    for i in range(4):
        d = KB.unit(_rot(KB.turned((1, 0, 0), 90 * i), (-.4, 1, .2)))
        k.put('glob', ball(tuple(13 * v for v in d), 6.5, {t: 1.0}, 7, 5, 1.0, .4, .1, .5, .1, i))
    k.glare((0, 0, 0), 36, k.limb('Glare', k.life.pulse(.85, 1.15, 380), on=k.core, face=True))
    k.crown('Splash', (0, 0, -16), 74, 58, t0=0.0, t1=.52, seq='death', times=1)
    p = k.limb('Stain', k.life.size([(0, .01)], [(0, (.2, .2, 1)), (.25, (1, 1, 1)), (1, (1.05, 1.05, 1))], .01))
    with k.veil([(0, 0.0)], [(0, 1.0), (.5, .9), (1, 0.0)], 0.0):
        k.pool((0, 0, -13), 84, {p: 1.0})
    return k.made()


def silkshot():
    """a ball of silk with loose ends"""
    k = missile('NerubSilkShot', ('SNDXMCRL', 'SNDXMCRH'), [trail('Fluff', DUST, 40, .5, (8.0, 7.0, 2.0), PALE, (-6, 0, 0), 4.0, 6.0, (170, 100, 0))], 600, 700)
    t = k.limb('Turn', k.life.turning(420, 1, (1, 0, 0)), on=k.core)
    k.put('cocoon', ball((0, 0, 0), 7.5, {t: 1.0}, 10, 7, .82))
    for i in range(3):
        a = 120.0 * i
        rows = []
        for f in (0, .35, .7, 1):
            c = (-6 - 38 * f, (4 + 7 * f) * math.cos(math.radians(a + 90 * f)), (4 + 7 * f) * math.sin(math.radians(a + 90 * f)))
            o = (0, math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90)))
            w = 2.8 * (1 - .8 * f)
            rows.append([add(c, o, w), add(c, o, -w)])
        k.put('thread', VK.loft(rows, [[(.57 + .4 * f, .44), (.57 + .4 * f, .56)] for f in (0, .35, .7, 1)], {t: 1.0}, 80))
    s = k.limb('Star', k.life.size([(0, .01)], [(0, .15), (.18, 1.1), (.3, 1.0), (1, 1.05)], .01), face=True)
    with k.veil([(0, 0.0)], [(0, 1.0), (.4, .9), (1, 0.0)], 0.0):
        g = RH.disc((0, 0, 0), 34, 16, 0.0, {s: 1.0})
        g.P = [(p[2], p[0], p[1]) for p in g.P]
        g.N = [(1.0, 0.0, 0.0)] * len(g.P)
        k.put('silk', g)
    return k.made()


def soulbolt():
    """a soul on a thread"""
    k = missile('NerubSoulBolt', ('SNDXMKML', 'SNDXMKMH'), [trail('Soul', GLOW, 70, .55, (15.0, 9.0, 2.0), SOUL, (-6, 0, 0)), trail('Spark', STAR, 24, .7, (5.0, 8.0, 1.0), SOUL, (-6, 0, 0), 12.0, 16.0), trail('Hit', STAR, 210, .6, (9.0, 12.0, 2.0), SOUL, speed=130.0, on=HIT)])
    t = k.limb('Turn', k.life.turning(520, 1, (1, 0, 0)), on=k.core)
    k.put('cocoon', ball((0, 0, 0), 5.5, {t: 1.0}, 9, 6, 1.0))
    for i in range(3):                                          # three small legs of light round it
        a = 120.0 * i
        rows = []
        for f in (0, .3, .65, 1):
            r = 6 + 11 * math.sin(math.pi * min(1, f * 1.15)) * .9
            c = (6 - 26 * f, r * math.cos(math.radians(a + 50 * f)), r * math.sin(math.radians(a + 50 * f)))
            o = (0, -math.sin(math.radians(a)), math.cos(math.radians(a)))
            w = 2.4 * (1 - .75 * f)
            rows.append([add(c, o, w), add(c, o, -w)])
        k.put('thread', VK.loft(rows, [[(.18 + .5 * f, .42), (.18 + .5 * f, .58)] for f in (0, .3, .65, 1)], {t: 1.0}, 80))
    k.glare((0, 0, 0), 32, k.limb('Glare', k.life.pulse(.85, 1.15, 420), on=k.core, face=True), 'p')
    return k.made()


def frostshot():
    """a splinter of old ice"""
    k = missile('NerubFrostShot', ('SNDXMFBL', 'SNDXMFBH'), [trail('Cold', GLOW, 60, .5, (13.0, 9.0, 2.0), ICE, (-10, 0, 0)), trail('Flakes', SNOW, 34, .8, (4.0, 5.0, 2.0), ICE, (-8, 0, 0), 10.0, 14.0),
                                                              trail('Hit', SNOW, 220, .7, (5.0, 7.0, 3.0), ICE, speed=150.0, on=HIT)])
    t = k.limb('Turn', k.life.turning(700, 1, (1, 0, 0)), on=k.core)
    to = KB.turned((0, 1, 0), 90)
    for i, (h, r, back) in enumerate(((44, 7.5, -16), (24, 4.6, -20), (22, 4.2, -18), (20, 4.4, -22))):
        g = shard_geo(h, r, 20 + i)
        q = KB.turned((1, 0, 0), 120 * i)
        tilt = KB.turned((0, 0, 1), 0 if not i else 24)
        g.P = [_rot(q, _rot(tilt, add(_rot(to, p), (back, 0, 0)))) for p in g.P]
        g.N = [_rot(q, _rot(tilt, _rot(to, p))) for p in g.N]
        k.put('ice', _on(g, t))
    k.glare((0, 0, 0), 26, k.limb('Glare', k.life.pulse(.85, 1.1, 460), on=k.core, face=True), 'b')
    return k.made()


def whiteout():
    """a storm of snow that stands on one place"""
    flow = {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}
    k = Fx('NerubWhiteout', seqs(900, 4000, 1300), sounds=[('SNDXAHBZ', 'Birth', 0)],
           motes=[spray('Snow', (0, 0, 190), 420, 130, -230, 1.0, (5.0, 6.0, 4.0), flow, 14.0, 0.0, picture=SNOW, colours=ICE), mist('Drift', (0, 0, 20), 330, 40, 30, 2.0, (40.0, 90.0, 130.0), flow, colours=ICE, alpha=(0, 70, 0))])
    L = k.life
    a = k.limb('Storm', L.size([(0, (.15, .15, .1)), (.7, (1.04, 1.04, 1.05)), (1, 1.0)], [(0, 1.0), (1, (1.15, 1.15, .5))]))
    with k.veil([(0, 0.0), (.4, 1.0)], [(0, 1.0), (1, 0.0)]):
        for j, (r0, r1, z0, z1, ms, way, mat) in enumerate(((230, 300, 0, 120, 3600, 1, 'gale'), (150, 215, 30, 200, 2700, 1, 'gale'), (300, 250, 0, 80, 5200, 1, 'galeb'), (90, 150, 60, 250, 2000, 1, 'galeb'))):
            s = k.limb('Whirl%d' % j, L.turning(ms, way), on=a)
            rows, uvs = [], []
            for i in range(25):
                w = 15.0 * i
                rows.append([polar(r0 + (r1 - r0) * f + 16 * math.sin(math.radians(w * 2 + 90 * j)), w, z0 + (z1 - z0) * f) for f in (0, .5, 1)])
                uvs.append([(3 * i / 24.0, 1 - f) for f in (0, .5, 1)])
            k.put(mat, F.loft(rows, uvs, {s: 1.0}, True, 80))
        k.sheet_('iceweb', (0, 0, 5), 270, {a: 1.0}, 4)
    rnd = random.Random(6)
    for i in range(12):
        c = polar(rnd.uniform(70, 235), 30 * i + rnd.uniform(-10, 10), 0)
        t = rnd.uniform(.25, .6)
        w = k.limb('Ice%d' % i, L.size([(0, .01), (t, .01), (t + .2, (1.1, 1.1, 1.2)), (t + .32, 1.0)], [(0, 1.0), (.5, (1, 1, .9)), (1, (.6, .6, .02))]), at=c)
        g = shard_geo(rnd.uniform(34, 74), rnd.uniform(9, 14), 40 + i)
        q = KB.turned(KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)), rnd.uniform(6, 26))
        g.P = [add(c, _rot(q, p)) for p in g.P]
        g.N = [_rot(q, p) for p in g.N]
        k.put('ice', _on(g, w))
    return k.made()


def frostburst():
    """ice that breaks out of the ground once"""
    k = Fx('NerubFrostBurst', seqs(1200), sounds=[('SNDXAUFN', 'Birth', 0)],
           motes=[spray('Flakes', (0, 0, 16), 60, 200, 170, .9, (4.0, 6.0, 3.0), picture=SNOW, colours=ICE, fall=200.0, cone=60.0), mist('Cold', (0, 0, 14), 80, 70, 40, 1.1, (26.0, 60.0, 84.0), colours=ICE, alpha=(0, 110, 0))])
    L = k.life
    rnd = random.Random(12)
    for i in range(10):
        out = i > 0
        c = polar(rnd.uniform(26, 60), 40 * i + rnd.uniform(-10, 10), 0) if out else (0.0, 0.0, 0.0)
        t = .03 + .10 * out * rnd.random()
        w = k.limb('Ice%d' % i, L.size([(0, .01), (t, .01), (t + .10, (1.1, 1.1, 1.2)), (t + .2, 1.0), (.62, 1.0), (.95, (.7, .7, .02))]), at=c)
        g = shard_geo(rnd.uniform(40, 62) if out else 92, rnd.uniform(8, 12) if out else 16, 60 + i)
        q = KB.turned(KB.unit((-c[1], c[0], 0)) if out else (1, 0, 0), rnd.uniform(18, 34) if out else 0)
        g.P = [add(c, _rot(q, p)) for p in g.P]
        g.N = [_rot(q, p) for p in g.N]
        k.put('ice', _on(g, w))
    s = k.limb('Ground', L.size([(0, (.2, .2, 1)), (.2, (1, 1, 1)), (1, (1.1, 1.1, 1))]))
    with k.veil([(0, 1.0), (.5, .9), (1, 0.0)]):
        k.sheet_('iceweb', (0, 0, 4), 96, {s: 1.0}, 4)
    return k.made()


def nectar():
    """drops of nectar that rise round a friend"""
    c = ((.60, 1.0, .50), (.95, 1.0, .55), (.30, .70, .20))
    k = Fx('NerubNectar', seqs(300, 2000, 600), motes=[trail('Drops', GLOW, 16, 1.5, (4.0, 8.0, 2.0), c, (0, 0, 8), 40.0, 44.0, cone=12.0, on={'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]})])
    L = k.life
    a = k.limb('Coil', L.size([(0, .1), (1, 1.0)], [(0, 1.0), (1, (1.2, 1.2, .1))]))
    with k.veil([(0, 0.0), (1, .85)], [(0, .85), (1, 0.0)], .85):
        for j in range(2):
            s = k.limb('Turn%d' % j, L.turning(2600, 1), on=a)
            rows, uvs = [], []
            for i in range(17):
                f = i / 16.0
                w = 300 * f + 180 * j
                r, z = 34 - 10 * f, 6 + 60 * f
                h = 5.5 * math.sin(math.pi * f)
                rows.append([polar(r, w, z + h), polar(r, w, z - h)])
                uvs.append([(.12 + .7 * f, .30), (.12 + .7 * f, .70)])
            k.put('thread', VK.loft(rows, uvs, {s: 1.0}, 80))
    k.glare((0, 0, 26), 42, k.limb('Glare', L.pulse(.8, 1.1, 1400), at=(0, 0, 26), on=a, face=True))
    return k.made()


def pull():
    """a net thrown wide and drawn in"""
    k = Fx('NerubPull', seqs(1300), sounds=[('SNDXAWEB', 'Birth', 0), ('SNDXAUFN', 'Birth', 350)], motes=[mist('Cold', (0, 0, 14), 200, 60, 20, 1.2, (30.0, 60.0, 80.0), colours=ICE, alpha=(0, 80, 0))])
    L = k.life
    a = k.limb('Net', L.size([(0, (.1, .1, 1)), (.28, (1, 1, 1)), (.42, (1, 1, 1)), (.85, (.16, .16, 2.2)), (1, (.05, .05, .5))]))
    b = k.limb('Net2', L.size([(0, (.1, .1, 1)), (.20, (.7, .7, 1)), (.46, (.74, .74, 1)), (.88, (.10, .10, 2.6)), (1, (.05, .05, .5))]))
    with k.veil([(0, .4), (.2, 1.0), (.85, 1.0), (1, 0.0)]):
        k.sheet_('iceweb', (0, 0, 6), 450, {a: 1.0}, 16)
        k.sheet_('silk', (0, 0, 16), 430, {b: 1.0}, 30, 25)
    rnd = random.Random(2)
    for i in range(9):
        c = polar(rnd.uniform(10, 46), 40 * i, 0)
        w = k.limb('Ice%d' % i, L.size([(0, .01), (.72, .01), (.84, (1.1, 1.1, 1.2)), (.93, 1.0), (1, (.7, .7, .02))]), at=c)
        g = shard_geo(rnd.uniform(40, 80), rnd.uniform(9, 14), 80 + i)
        q = KB.turned(KB.unit((-c[1], c[0], 0)), rnd.uniform(10, 26))
        g.P = [add(c, _rot(q, p)) for p in g.P]
        g.N = [_rot(q, p) for p in g.N]
        k.put('ice', _on(g, w))
    return k.made()


def bite():
    """the jaws of the swarm shut on somebody"""
    red = ((1.0, .35, .30), (.75, .12, .12), (.30, .03, .05))
    k = Fx('NerubBite', seqs(900), sounds=[('SNDXAUIT', 'Birth', 60)], motes=[spray('Blood', (0, 0, 30), 14, 240, 150, .6, (4.0, 7.0, 4.0), colours=red, picture=DROP, fall=380.0, on={'Birth': [(0, 0.0), (.12, 1.0), (.26, 0.0)]})])
    L = k.life
    for s in (1, -1):
        w = k.limb('Jaw%d' % (s + 1), L.lean((1, 0, 0), [(0, -64 * s), (.13, 4 * s), (.20, -2 * s), (.5, 0), (1, -46 * s)]) + L.size([(0, .3), (.08, 1.0), (.62, 1.0), (1, .05)]), at=(0, 34 * s, 22))
        for i in range(5):
            x, high = -30 + 15 * i + 3.75 * s, (38, 50, 56, 50, 38)[i]           # the two rows lock into each other
            q = KB.quat_rot(KB.turned((1, 0, 0), 74 * s))       # its point to the middle
            g = fang_geo(high, 6.0, -11 * s * (high / 50.0) ** 2)
            g.P = [add((x, 34 * s, 22 + 5 * (i % 2)), KB.turn(q, p)) for p in g.P]
            g.N = [KB.turn(q, n) for n in g.N]
            k.put('fang', _on(g, w))
    return k.made()


MAKERS = {'hatch': hatch, 'web': web, 'iceweb': iceweb, 'snare': snare, 'mound': mound, 'bile': bile, 'bileshot': bileshot, 'silkshot': silkshot,
          'soulbolt': soulbolt, 'frostshot': frostshot, 'whiteout': whiteout, 'frostburst': frostburst, 'nectar': nectar, 'pull': pull, 'bite': bite}


def effect(key):
    return MAKERS[key]()
