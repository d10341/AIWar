"""The buildings of the Nerubians, the 8th race: the meshes and pictures of the map the user chose (rf_map) on skeletons of
our own (rf_house), cut to their part above the ground. Silk, eggs, mushrooms, earth and gold, whose pictures only the
Reforged game has, are painted here.

building(key) -> (model bytes, {path: BLP bytes})"""
import math

import hb_halls as HL
import kitbash as KB
import rf_house as RH
import rf_kit as K
import vd_kit as VK
from rf_house import House, above, disc, moved, posed, within

DIR = 'war3mapImported\\Nerubian\\'
add, polar = VK.add, VK.polar
UP = (0.0, 0.0, 1.0)

EGG = [(0, (26, 12, 30)), (60, (86, 52, 82)), (115, (150, 118, 132)), (175, (212, 190, 180)), (255, (255, 250, 232))]
CAP = [(0, (8, 12, 40)), (70, (24, 52, 122)), (130, (54, 112, 196)), (190, (130, 200, 240)), (255, (232, 252, 255))]
FUNGUS = [(0, (24, 12, 32)), (70, (84, 44, 98)), (130, (142, 84, 146)), (190, (200, 156, 190)), (255, (250, 232, 240))]
STONE = [(0, (10, 13, 20)), (70, (40, 48, 64)), (130, (82, 94, 116)), (190, (134, 148, 170)), (255, (214, 226, 240))]
CHITIN = [(0, (10, 8, 16)), (60, (40, 32, 54)), (120, (84, 72, 104)), (180, (142, 130, 160)), (255, (226, 220, 240))]
EARTH = [(0, (14, 11, 14)), (70, (46, 38, 42)), (130, (84, 72, 72)), (190, (126, 112, 106)), (255, (196, 182, 168))]
ORE = [(0, (58, 32, 6)), (90, (146, 92, 18)), (160, (220, 160, 40)), (215, (255, 212, 92)), (255, (255, 246, 190))]
OLDWOOD = [(0, (14, 9, 12)), (70, (52, 36, 36)), (130, (94, 70, 60)), (190, (140, 112, 92)), (255, (204, 180, 150))]
SOUNDS = ('SNDxDNBL',)
SILKEN = dict(picture='ReplaceableTextures\\Weather\\Clouds8x8.blp')

_hd = {}
STAND = {'Nesthold': 'Stand Upgrade Second', 'Tunnelnetwork': 'Stand 1', 'Trove3': 'Stand 1'}


def geo(model, *parts):
    """some parts of a building of the map as they stand there"""
    return posed(hd(model), parts, STAND.get(model, 'Stand'), .3)


def hd(name):
    if name not in _hd:
        _hd[name] = K.HD(name + '.mdx')
    return _hd[name]


def picture(h, tag, model, part, cap=512, path=None, **kw):
    """a picture of the map under a name all buildings of the race share"""
    return h.painted(tag, hd(model), hd(model).part(part), cap, path, **kw)


def glow(h, name, c, r, W_on=0, colour='Textures\\Green_Glow2.blp', t=.86, ms=2600, low=.86, high=1.12):
    """a light that faces the eye"""
    L = h.life
    a = h.limb(name + 'Up', L.size([(t, 0.0), (min(1, t + .08), 1.0)], [(0, 1.0), (.3, 0.0)], work=[(0, 1.0), (.5, 1.22), (1, 1.0)]), at=c, on=W_on)
    b = h.limb(name, L.pulse(low, high, ms), at=c, on=a, face=True)
    if name not in h.pics:
        h.pics[name] = (colour, False)
    g = KB.Geo()
    g.P = [(c[0], c[1] - r, c[2] - r), (c[0], c[1] + r, c[2] - r), (c[0], c[1] + r, c[2] + r), (c[0], c[1] - r, c[2] + r)]
    g.N, g.UV, g.T = [(1.0, 0.0, 0.0)] * 4, [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)], [(0, 1, 2), (0, 2, 3)]
    g.W = [{b: 1.0}] * 4
    h.put(g, name, None, filter_=3, flags=0x11)


def motes(name, c, wide, rate, colours=((.35, 1.0, .75), (.2, .9, .6), (.1, .5, .4)), rise=22.0, life=3.0, size=(3.0, 6.0, 2.0)):
    return dict(name=name, picture='Textures\\GenericGlow2b.blp', at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=26.0,
                colours=colours, alpha=(0, 200, 0), flags=0x8000)


# --------------------------------------------------------------------------- things that lie about
def eggs_geo(kind=2):
    """a pile of eggs: its foot at 0, 0, 0"""
    g = geo('Chembers', {1: 4, 2: 5, 3: 3}[kind])
    x, y = [(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in (0, 1)]
    return moved(g, 1.0, (-x, -y, -min(p[2] for p in g.P)))


def eggs(h, c, size, W, kind=2, turn=0.0, tris=420):
    if 'eggs' not in h.pics:
        h.pic('eggs', _eggskin(), False, 'Eggs')
    g = eggs_geo(kind)
    s = size / max(p[2] for p in g.P)
    return h.put(moved(g, s, c, turn), 'eggs', W, tris)


_baked = {}


def _eggskin():
    if 'eggs' not in _baked:
        def veins(p, n):
            return .10 * math.sin(p[2] * .30 + 2.6 * math.sin(p[0] * .17) + 2.2 * math.sin(p[1] * .21))
        _baked['eggs'] = K.bake([geo('Chembers', i) for i in (5, 4)], EGG, 256, 7, form=1.25, grain=.10, far=.14, bands=veins, level=.58)[0]
    return _baked['eggs']


def silk(h, c, r, W, dome=16.0, turn=0.0, tag='silk'):
    """webs over the ground or over a roof"""
    if tag not in h.pics:
        h.pic(tag, RH.web(256, 3), False, 'Silk')
    h.put(disc(c, r, 22, dome, W, turn), tag, W, filter_=2, flags=0x10)


def strand(h, p, q, wide, W, sag=8.0, n=6):
    """a sheet of silk hung between two points"""
    if 'silk' not in h.pics:
        h.pic('silk', RH.web(256, 3), False, 'Silk')
    d = VK.sub(q, p)
    out = KB.unit(KB.cross(UP, d))
    rows, uv = [], []
    for i in range(n + 1):
        f = i / float(n)
        m = add(VK.mix(p, q, f), UP, -sag * 4 * f * (1 - f))
        w = wide * (.55 + .45 * abs(2 * f - 1))
        rows.append([add(m, UP, w / 2), add(m, UP, -w / 2)])
        uv.append([(.06 + .88 * f, .30), (.06 + .88 * f, .70)])
    g = VK.loft(rows, uv, W, 80)
    h.put(g, 'silk', W, filter_=2, flags=0x10)


MUSH = {'blue': (69, CAP), 'low': (71, FUNGUS), 'lone': (74, FUNGUS), 'flat': (75, FUNGUS)}


def mushrooms(h, c, size, W, kind='blue', turn=0.0, tris=330):
    i, ramp = MUSH[kind]
    g = geo('Nesthold', i)
    tag = 'mush' + kind
    if tag not in h.pics:
        if tag not in _baked:
            _baked[tag] = K.bake([g], ramp, 128, 4, form=1.2, grain=.12, far=.2, level=.56)[0]
        h.pic(tag, _baked[tag], False, 'Mushroom_' + kind)
    x, y = [(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in (0, 1)]
    z = min(p[2] for p in g.P)
    s = size / (max(p[2] for p in g.P) - z)
    return h.put(moved(moved(g, 1.0, (-x, -y, -z)), s, c, turn), tag, W, tris)


# --------------------------------------------------------------------------- the halls
WALLS, STEPS = (63, 64, 65, 66, 67), (0, 8, 1, 2)


def nest(tiers=3):
    """the step pyramid of the spider lords: each tier builds the next storeys on it"""
    S = .92
    h = House(DIR, 'SpiderNest', RH.spots(268, (70, 60, 60), (70, -60, 60), (-70, 60, 90), (190, 0, 0)), (-150, -150, 0, 150, 150, 220),
              ((700, -250, 430), (0, 0, 96), 30), SOUNDS, [motes('Motes', (0, 0, 60), 110, 9)], tiers)
    m = hd('Nesthold')
    picture(h, 'wall', 'Nesthold', 0, 512, 'Ziggurat')
    mid = [(min(p[k] for p in m.part(0).geo.P) + max(p[k] for p in m.part(0).geo.P)) / 2 for k in (0, 1)]
    by = (-mid[0] * S, -mid[1] * S, 0)
    G = lambda i: moved(geo('Nesthold', i), S, by)

    def put(name, parts, how, t0, t1, high, late, tris, z=0.0):
        W = h.part(name, (0, 0, z), how, t0, t1, high=high, late=late)
        for i in parts:
            h.put(above(G(i)), 'wall', W, tris)
        return W
    W = put('Base', (0,), 'out', .02, .34, 100, .55, 1300)
    put('Second', (8,), 'out', .30, .56, 170, .36, 760)
    for i in (13, 14, 15, 16):
        put('Lamp%d' % i, (i,), 'out', .54, .66, 150, .20, 150)
    Y = put('Walls', WALLS, 'out', .40, .62, 60, .48, 420)
    mushrooms(h, (118, -74, 0), 40, Y, 'blue', 20)
    mushrooms(h, (-126, 96, 0), 34, Y, 'low', 60)
    eggs(h, (112, 84, 0), 44, Y, 2, 40)
    eggs(h, (-108, -112, 0), 34, Y, 1, 10)
    silk(h, (96, 96, 10), 62, Y, 18)
    silk(h, (-104, -96, 12), 58, Y, 16, 40)
    if tiers > 1:
        h.life.tier = 2
        put('Third', (1,), 'down', .10, .45, 210, .24, 760, 160)
        for i in (9, 10, 11, 12):
            put('Lamp%d' % i, (i,), 'out', .50, .70, 220, .16, 150)
        Z = h.part('Growth', (0, 0, 0), 'up', .55, .85, high=70, late=.40)
        mushrooms(h, (150, 24, 0), 46, Z, 'blue', 200)
        mushrooms(h, (96, -128, 0), 52, Z, 'low', 0)
        eggs(h, (134, -112, 0), 52, Z, 2, 200)
        eggs(h, (-140, 40, 0), 40, Z, 2, 100)
        silk(h, (124, -104, 10), 66, Z, 20, 15)
    if tiers > 2:
        h.life.tier = 3
        put('Fourth', (2,), 'down', .10, .40, 250, .14, 460, 200)
        put('Crown', (3, 4, 5, 6, 7), 'down', .40, .64, 270, .08, 170, 230)
        glow(h, 'Heart', (0, 0, 250), 34, 0, t=.80)
    return h


def spun(h):
    if 'spun' not in h.pics:
        h.pic('spun', RH.shroud(), False, 'SpunSilk')


def altar():
    h = House(DIR, 'SpiderAltar', RH.spots(300, (60, 50, 60), (60, -50, 60), (-60, 50, 90), (170, 0, 0)), (-110, -110, 0, 110, 110, 230),
              ((560, -200, 330), (0, 0, 120), 31), SOUNDS, [motes('Motes', (0, 0, 40), 80, 8)])
    m = hd('nerubian_altar')
    S = .95
    G = lambda *i: moved(geo('nerubian_altar', *i), S)
    picture(h, 'base', 'nerubian_altar', 5, 512)
    picture(h, 'main', 'nerubian_altar', 4, 512)
    picture(h, 'statue', 'nerubian_altar', 3, 512)
    picture(h, 'spire', 'nerubian_altar', 1, 256, 'Spire')
    W = h.part('Base', (0, 0, 0), 'out', .02, .30, high=110, late=.5)
    h.put(above(G(5)), 'base', W, 1500)
    U = h.part('Main', (0, 0, 90), 'up', .28, .52, high=300, late=.28)
    h.put(G(4), 'main', U, 1900)
    V = h.part('Statue', (0, 0, 100), 'up', .46, .70, high=320, late=.12, topple=((0, 1, 0), 28))
    h.put(G(3), 'statue', V, 2000)
    Q = h.part('Spires', (0, 0, 0), 'out', .10, .62, high=560, late=.30)
    h.put(moved(above(geo('nerubian_altar', 1), 20), .62, (0, 0, -40)), 'spire', Q, 1500)
    silk(h, (0, 0, 3), 128, W, 6)
    glow(h, 'Heart', (0, 0, 236), 40, 0, t=.74)
    return h


def chambers():
    h = House(DIR, 'WarriorChambers', RH.spots(280, (70, 60, 60), (70, -60, 60), (-60, 60, 90), (190, 0, 0)), (-130, -130, 0, 130, 130, 210),
              ((640, -240, 400), (0, 0, 100), 31), SOUNDS, [motes('Motes', (0, 0, 60), 80, 6)])
    m = hd('Chembers')
    picture(h, 'spire', 'Chembers', 0, 512, 'Pylon')
    c = (-13, 13, 0)
    g = moved(above(geo('Chembers', 0)), .95, c)
    W = h.part('Hall', (0, 0, 0), 'out', .02, .50, high=230, late=.3)
    h.put(g, 'spire', W, 4200)
    E = h.part('Brood', (0, 0, 160), 'up', .50, .80, high=250, late=.1)
    for i in (3, 4):
        h.put(moved(geo('Chembers', i), .95, c), 'eggs' if 'eggs' in h.pics else h.pic('eggs', _eggskin(), False, 'Eggs'), E, 420)
    F_ = h.part('Clutch', (0, 0, 0), 'up', .60, .88, high=110, late=.36)
    h.put(moved(geo('Chembers', 5), .95, c), 'eggs', F_, 480)
    silk(h, (30, 0, 4), 150, W, 34)
    return h


def mausoleum():
    h = House(DIR, 'WebbedMausoleum', RH.spots(260, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-120, -120, 0, 120, 120, 200),
              ((620, -230, 390), (0, 0, 92), 31), SOUNDS, [motes('Motes', (0, 0, 60), 80, 6)])
    m = hd('QR_Infested_Dome')
    picture(h, 'trim', 'QR_Infested_Dome', 8, 512)
    picture(h, 'fence', 'QR_Infested_Dome', 7, 256)
    c = (0, 0, -66)
    W = h.part('Dome', (0, 0, 0), 'out', .02, .60, high=260, late=.3)
    h.put(above(moved(geo('QR_Infested_Dome', 8), .95, c)), 'trim', W, 3000)
    h.put(above(moved(geo('QR_Infested_Dome', 7), .95, c)), 'fence', W)
    spun(h)
    for i in (0, 1, 3):
        h.put(above(moved(geo('QR_Infested_Dome', i), .95, c)), 'spun', W, 1100, filter_=2, flags=0x10)
    silk(h, (0, 0, 2), 140, W, 12)
    return h


def seers():
    h = House(DIR, 'HallOfSeers', RH.spots(230, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-120, -120, 0, 120, 120, 160),
              ((620, -230, 390), (0, 0, 72), 31), SOUNDS, [motes('Motes', (0, 0, 60), 80, 6)])
    m = hd('QR_Altar_of_Scarabs2')
    picture(h, 'stone', 'QR_Altar_of_Scarabs2', 9, 512)
    picture(h, 'roof', 'QR_Altar_of_Scarabs2', 1, 256)
    W = h.part('Ring', (0, 0, 0), 'out', .02, .60, high=200, late=.3)
    h.put(above(geo('QR_Altar_of_Scarabs2', 9, 10)), 'stone', W, 5000)
    h.put(above(geo('QR_Altar_of_Scarabs2', 1)), 'roof', W)
    spun(h)
    for i in (0, 2, 3, 4, 5):
        h.put(above(geo('QR_Altar_of_Scarabs2', i)), 'spun', W, 1600, filter_=2, flags=0x10)
    return h


def vault():
    h = House(DIR, 'VaultOfRelics', RH.spots(200, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (170, 0, 0)), (-110, -120, 0, 110, 120, 130),
              ((560, -210, 350), (0, 0, 60), 31), SOUNDS)
    m = hd('Treasure Cells')
    picture(h, 'wall', 'Nesthold', 0, 512, 'Ziggurat')
    W = h.part('Cells', (0, 0, 0), 'out', .02, .60, high=150, late=.3)
    h.put(above(moved(geo('Treasure Cells', 0, 28, 56, 57, 58), .72, (0, 0, -80))), 'wall', W, 3200)
    return h


def tunnel():
    h = House(DIR, 'DeepTunnel', RH.spots(150, (50, 50, 50), (50, -50, 50), (-50, 50, 60), (150, 0, 0)), (-90, -90, 0, 90, 90, 100),
              ((460, -170, 280), (0, 0, 44), 31), SOUNDS)
    m = hd('Tunnelnetwork')
    solid, _ = RH.torn(m, m.part(0), above(geo('Tunnelnetwork', 0)))       # the rest lies on a clear spot of the picture: nobody sees it
    picture(h, 'stone', 'Tunnelnetwork', 0, 512, full=True)
    W = h.part('Mouth', (0, 0, 0), 'out', .02, .70, high=120, late=.3)
    h.put(solid, 'stone', W)
    return h


def warren():
    h = House(DIR, 'BeastWarren', RH.spots(200, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-110, -110, 0, 110, 110, 130),
              ((560, -210, 350), (0, 0, 62), 31), SOUNDS)
    m = hd('Trove3')
    picture(h, 'wall', 'Trove3', 0, 512)
    W = h.part('Pit', (0, 0, 0), 'out', .02, .60, high=160, late=.3)
    h.put(above(geo('Trove3', 0)), 'wall', W, 2800)
    E = h.part('Brood', (0, 0, 60), 'up', .60, .85, high=140, late=.2)
    eggs(h, (0, 0, 70), 60, E, 2, 0, 520)
    return h


def _nugget(c, r, seed):
    """a lump of gold"""
    import random
    rnd = random.Random(seed)
    n, m = 7, 4
    jag = [[rnd.uniform(.72, 1.2) for _ in range(n)] for _ in range(m + 1)]
    rows, uv = [], []
    for j in range(m + 1):
        t = math.pi * j / m
        q = [r * math.sin(t) * jag[j][i % n] for i in range(n + 1)]
        rows.append([(c[0] + q[i] * math.cos(2 * math.pi * i / n), c[1] + q[i] * math.sin(2 * math.pi * i / n), c[2] + r * .8 * (.55 - math.cos(t) * .9)) for i in range(n + 1)])
        uv.append([(i / float(n), j / float(m)) for i in range(n + 1)])
    return VK.loft(rows, uv, {0: 1.0}, 24)


def mine():
    """a hill of gold in the web of the swarm: six wards stand round it, silk runs from each to its top"""
    h = House(DIR, 'WebbedGoldMine', RH.spots(270, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-140, -140, 0, 140, 140, 180),
              ((640, -240, 400), (0, 0, 84), 31), SOUNDS)
    M = 'Nestling Gold Mine'
    picture(h, 'spire', 'Chembers', 0, 512, 'Pylon')
    rocks = [geo(M, i) for i in (1, 2, 3, 5, 6, 7)]
    crates = [geo(M, i) for i in (9, 10, 11)]
    lumps = [_nugget(polar(r_, d_, z_), s_, i) for i, (r_, d_, z_, s_) in enumerate((
        (96, 0, 4, 17), (112, 14, 0, 12), (104, -16, 0, 14), (88, 24, 2, 11), (120, -4, 0, 9), (84, -30, 0, 10), (108, 88, 0, 13), (100, 100, 0, 9), (112, 176, 0, 14), (102, 190, 0, 10),
        (110, 262, 0, 13), (100, 276, 0, 10), (46, 330, 92, 10), (52, 130, 96, 11), (40, 230, 112, 9)))]
    h.pic('rock', K.bake(rocks, STONE, 256, 5, grain=.16)[0])
    h.pic('crate', K.bake(crates, OLDWOOD, 128, 6, grain=.18, form=1.2)[0])
    h.pic('gold', K.bake([_nugget((0, 0, 0), 20, 3)], ORE, 64, 6, grain=.26, form=1.3, level=.44)[0])
    W = h.part('Rock', (0, 0, 0), 'out', .02, .40, high=160, late=.4)
    for g in rocks:
        h.put(above(g), 'rock', W, int(len(g.T) * .26))
    for g in crates:
        h.put(above(g), 'crate', W, int(len(g.T) * .34))
    h.put(KB.join(*lumps), 'gold', h.part('Gold', (0, 0, 0), 'up', .36, .60, high=60, late=.4))
    P = h.part('Pylons', (0, 0, 0), 'out', .30, .70, high=200, late=.2)
    for i in range(12, 18):                                     # one by one: joined they would lose their edges to each other
        g = above(geo(M, i))
        x, y = [(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in (0, 1)]
        d = KB.unit((x, y, 0))
        far = max(p[0] * d[0] + p[1] * d[1] for p in g.P)
        h.put(within(g, lambda x, y, z: x * d[0] + y * d[1] > far - 47), 'spire', P, 330)       # without the end of its chain
    T = h.part('Threads', (0, 0, 150), 'size', .66, .90, high=200, late=.10)
    for i in range(12, 18):
        g = geo(M, i)
        c = tuple((min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in range(3))
        d = KB.unit((c[0], c[1], 0))
        strand(h, (c[0], c[1], 138), (d[0] * 14, d[1] * 14, 150), 40, T, 16, 7)
        strand(h, (c[0] - d[1] * 12, c[1] + d[0] * 12, 122), (d[0] * 60, d[1] * 60, 96), 34, T, 12, 6)
        strand(h, (c[0] + d[1] * 12, c[1] - d[0] * 12, 122), (d[0] * 66 + d[1] * 26, d[1] * 66 - d[0] * 26, 78), 26, T, 10, 6)
    silk(h, (0, 0, 140), 74, T, 24)
    return h


def _wrapped(n=9):
    """the picture of a cocoon: silk wound round and round"""
    if 'cocoon' not in _baked:
        g = cocoon_geo((0, 0, 0), 60, 14)
        g.pattern = lambda u, v, p: .16 * (math.sin(2 * math.pi * (v * n + u * 1.5)) * .55 + math.sin(2 * math.pi * (v * n * 1.7 - u * 2.5)) * .45)
        _baked['cocoon'] = K.bake([g], [(0, (52, 46, 58)), (70, (112, 106, 118)), (130, (168, 166, 176)), (190, (214, 214, 222)), (255, (252, 252, 255))], 128, 3, grain=.10, level=.60)[0]
    return _baked['cocoon']


def cocoon_geo(c, high, r, lean=(0.0, 0.0), n=10, m=7):
    rows, uv = [], []
    for j in range(m + 1):
        f = j / float(m)
        w = r * math.sin(math.pi * (.06 + .90 * f)) ** .75 * (1.0 - .22 * f) * (1 + .06 * math.sin(9 * f))
        rows.append([(c[0] + lean[0] * f * high + w * math.cos(2 * math.pi * i / n), c[1] + lean[1] * f * high + w * math.sin(2 * math.pi * i / n), c[2] + f * high) for i in range(n + 1)])
        uv.append([(i / float(n), 1 - f) for i in range(n + 1)])
    return VK.loft(rows, uv, {0: 1.0}, 80)


def cocoon(h, c, high, r, W, lean=(0.0, 0.0), turn=0.0):
    """what the brood keeps for later"""
    if 'cocoon' not in h.pics:
        h.pic('cocoon', _wrapped(), False, 'Cocoon')
    h.put(moved(cocoon_geo((0, 0, 0), high, r, lean), 1.0, c, turn), 'cocoon', W)


def silkworks():
    h = House(DIR, 'SilkWorks', RH.spots(180, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (170, 0, 0)), (-110, -110, 0, 110, 110, 110),
              ((560, -210, 350), (0, 0, 50), 31), SOUNDS)
    m = hd('Manufactory')
    logs = [geo('Manufactory', i) for i in (6, 7)]
    frame = [geo('Manufactory', i) for i in (8, 9)]
    grate = [geo('Manufactory', 0)]
    h.pic('logs', K.bake(logs, OLDWOOD, 256, 5, grain=.16)[0])
    h.pic('frame', K.bake(frame, K.BONE, 128, 5, grain=.16)[0])
    h.pic('grate', K.bake(grate, STONE, 128, 5)[0])
    W = h.part('Works', (0, 0, 0), 'out', .02, .60, high=120, late=.3)
    for g in logs:
        h.put(above(g), 'logs', W, 900)
    for g in frame:
        h.put(above(g), 'frame', W)
    h.put(above(grate[0]), 'grate', W)
    for i in (10, 11, 12):
        if 'silk' not in h.pics:
            h.pic('silk', RH.web(256, 3), False, 'Silk')
        h.put(geo('Manufactory', i), 'silk', W, filter_=2, flags=0x10)
    C = h.part('Larder', (6, -8, 40), 'up', .55, .85, high=110, late=.2)
    x, y = [(min(p[k] for p in grate[0].P) + max(p[k] for p in grate[0].P)) / 2 for k in (0, 1)]
    for i, (dx, dy, z, r, a, b) in enumerate(((-6, 4, 74, 17, .06, -.05), (14, -12, 56, 14, -.10, .08), (12, 16, 48, 13, .12, .12), (-18, -14, 44, 12, -.16, -.12))):
        cocoon(h, (x + dx, y + dy, 46), z, r, C, (a, b), 50 * i)
    return h


def egg_geo(high, r, lean=0.0, n=14, m=9):
    """one egg, its thick end below; it leans along x"""
    rows, uv = [], []
    for j in range(m + 1):
        t = math.pi * (.03 + .955 * j / m)
        z = high * (.5 - .5 * math.cos(t))
        w = r * math.sin(t) * (1.0 + .20 * math.cos(t))
        rows.append([(w * math.cos(2 * math.pi * i / n) + lean * z * z / high, w * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)])
        uv.append([(i / float(n), 1 - j / float(m)) for i in range(n + 1)])
    return VK.loft(rows, uv, {0: 1.0}, 80)


def _shellskin():
    """an egg of the swarm: dark where it sits in the silk, pale above, veins under the skin that show whose it is"""
    if 'shell' not in _baked:
        g = egg_geo(60, 22)

        def vein(u, v):
            d = 9.0
            for i in range(5):
                x = i / 5.0 + .055 * math.sin(7.0 * v + 2.1 * i) + .03 * math.sin(17 * v + i)
                d = min(d, abs((u - x + .5) % 1.0 - .5) / (.010 + .026 * (1 - (1 - v)) * v + .004))
                for k, side in ((.30, 1), (.48, -1), (.66, 1)):     # each splits on its way up
                    if v < k:
                        y = x + side * (k - v) * .30
                        d = min(d, abs((u - y + .5) % 1.0 - .5) / .008)
            return max(0.0, 1.0 - d)
        g.pattern = lambda u, v, p: -.46 * max(0.0, v - .45) ** 1.2 * 1.8 + .13 * (1 - v) - .16 * vein(u, v) + .05 * math.sin(31 * u) * math.sin(23 * v)
        g.team = lambda u, v, p, l: .95 * vein(u, v)
        _baked['shell'] = K.bake([g], EGG, 128, 7, form=.9, grain=.13, level=.70)
    return _baked['shell']


def egg():
    """what every warrior of the swarm hatches from"""
    h = House(DIR, 'EggSac', RH.spots(104, (24, 20, 30), (24, -20, 30), (-20, 24, 30), (90, 0, 0)), (-36, -36, 0, 36, 36, 64),
              ((330, -120, 210), (0, 0, 32), 30), SOUNDS,
              seqs=(('Birth', 1600, False), ('Stand', 4400, True), ('Stand Work', 1600, True), ('Death', 1500, False)))
    L = h.life
    W = h.part('Silk', (0, 0, 0), 'size', .02, .5, high=20, late=.5)
    silk(h, (0, 0, 2), 52, W, 10)
    im, through = _shellskin()
    h.pic('shell', im, through, 'EggShell')
    for i, (d, r0, high, r, lean) in enumerate(((0, 0, 62, 22, .0), (20, 24, 42, 15.5, .30), (95, 23, 46, 16.5, .28), (165, 25, 38, 14.5, .34), (232, 22, 44, 16, .26), (300, 24, 36, 14, .36))):
        c = polar(r0, d, -2)
        t = .10 + .07 * i
        q = .02 * i
        a = h.limb('Egg%d' % (i + 1), L.size([(t, 0.0), (t + .25, (1.1, 1.1, .82)), (t + .36, (.95, .95, 1.07)), (t + .45, 1.0)],
                                              [(0, 1.0), (.05 + q, (1.25, 1.25, 1.06)), (.10 + q, (1.35, 1.35, .10)), (.75, (1.35, 1.35, .08)), (1, 0.0)],
                                              work=[(0, 1.0), (.25, (1.07, 1.07, .95) if i % 2 else (.95, .95, 1.08)), (.5, 1.0), (.75, (.95, .95, 1.08) if i % 2 else (1.07, 1.07, .95)), (1, 1.0)]), at=c)
        b = h.limb('Breath%d' % (i + 1), L.pulse(.97, 1.03, 1900 + 230 * i), at=c, on=a)
        h.put(moved(egg_geo(high, r, lean), 1.0, c, d), 'shell', {b: 1.0})
    glow(h, 'Life', (0, 0, 22), 34, 0, t=.5, ms=1700, low=.7, high=1.1)
    for k in range(5):                                          # threads that hold them
        d = 72 * k + 40
        strand(h, polar(46, d, 1), polar(8, d + 14, 40), 15, W, 5)
    return h


def trap():
    """a spider in its web that waits under the ground"""
    h = House(DIR, 'TrapdoorSpider', RH.spots(70, (20, 20, 20), (20, -20, 20), (-20, 20, 20), (60, 0, 0)), (-34, -34, 0, 34, 34, 36),
              ((250, -90, 170), (0, 0, 14), 28), SOUNDS, seqs=RH.WARD)
    W = h.part('Web', (0, 0, 0), 'size', .02, .6, high=10, late=.4)
    silk(h, (0, 0, 2), 58, W, 7)
    g = geo('Chembers', 7)
    x, y = [(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in (0, 1)]
    g = moved(g, 1.15, (-x * 1.15, -y * 1.15, -min(p[2] for p in g.P) * 1.15 + 2))
    if 'spider' not in _baked:
        _baked['spider'] = K.bake([g], CHITIN, 128, 5, form=1.3, grain=.16)[0]
    h.pic('spider', _baked['spider'])
    h.put(g, 'spider', h.part('Spider', (0, 0, 0), 'out', .3, 1.0, high=40, late=.1), 700)
    return h


MAKERS = {'nest': nest, 'altar': altar, 'chambers': chambers, 'mausoleum': mausoleum, 'seers': seers, 'vault': vault, 'tunnel': tunnel,
          'warren': warren, 'mine': mine, 'silkworks': silkworks, 'egg': egg, 'trap': trap}


def building(key):
    return MAKERS[key]().finish()
