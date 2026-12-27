"""The beings of the High Elves, the 9th race (he_data.py, he_code.j): the units and heroes of the map "Playable Nerubian -
High Elf - Naga races (Reforged HD only)" the user chose (2026-12-24, rf_map), painted down to classic models with rf_kit.
What only the Reforged game has a picture of - two whole soldiers, hair, weapons, loads - is painted here from its form
(rf_paint). Where a painted body showed bare skin under a rider's or a rogue's bodice, she wears mail here.

being(key) -> (model bytes, {path: BLP bytes})"""
import math

import kitbash as KB
import rf_gear as G
import rf_kit as K
import rf_motion as RM
import rf_paint as P
import vd_fall as VF
from rf_nerub import only_in, wear

DIR = 'war3mapImported\\HighElf\\'
add, sub, mix = G.add, G.sub, G.mix

SILVER = [(0, (14, 22, 30)), (70, (64, 82, 94)), (128, (136, 156, 166)), (185, (204, 218, 224)), (255, (252, 255, 255))]
DUSK = [(0, (8, 14, 20)), (70, (24, 44, 54)), (128, (48, 78, 88)), (185, (92, 126, 134)), (255, (190, 216, 218))]
PAPER = [(0, (60, 42, 24)), (70, (138, 110, 72)), (128, (200, 176, 130)), (185, (234, 218, 180)), (255, (255, 250, 230))]
ORE = [(0, (58, 32, 6)), (90, (146, 92, 18)), (160, (220, 160, 40)), (215, (255, 212, 92)), (255, (255, 246, 190))]
BARK = [(0, (24, 16, 12)), (70, (72, 52, 38)), (128, (118, 92, 68)), (185, (164, 136, 104)), (255, (222, 200, 164))]
BROW = (112, 78, 36)


# where the faces are: there the meshes keep the most of their points
FACES = {'highelf_worker': (3, 0, 95), 'highelfengineer': (3, 0, 95), 'HighElfSwordsman': (3, 0, 99), 'HighElfArcher': (3, 0, 109),
         'WC2ElvenRanger': (3, 0, 101), 'HighElfWarmaidens': (8, 0, 132), 'Felblade': (3, 0, 112), 'HEkael': (3, 0, 107),
         'HESpellBreaker': (3, 0, 101), 'High_Elven_Knight': (-6, 0, 147), 'High_Elf_Blademaster': (3, 0, 106)}


def body(name, model, share=1):
    b = K.Body(K.HD(model + '.mdx'), DIR, name, share=share)
    if model in FACES:
        b.care = K.near(FACES[model], 12.0, 6)
    return b


def always(hd, i):
    """a mesh the file shows at every distance (level -1), which rf_kit.HD leaves out"""
    g, (shader, lays) = hd.m.geos[i], K.layers(hd.data)[hd.m.geos[i].mat]
    tex, p = K.VA.textures(hd.data), K.Part()
    p.i, p.geo, p.lays, p.names = i, K.welded(g), lays, [K._file(tex[q[2]]) for q in lays]
    p.filter, p.flags, p.hd = lays[0][0], lays[0][1], bool(shader)
    p.maps = dict(zip(hd.MEANING, p.names)) if shader else {'diffuse': p.names[0]}
    p.geo.geoa, p.geo.tag = i, '%d' % i
    hd.parts.append(p)
    return p


def sorted_out(g, rules, rest):
    """[(piece, look)]: every connected piece of a mesh with the look of the first rule that holds: (look, f(x0, x1, y0, y1, z0,
    z1, triangles))"""
    out = []
    for q in P.pieces(g):
        b = [c for r in q.at for c in r] + [len(q.T)]
        out.append((q, next((look for look, f in rules if f(*b)), rest)))
    return out


def painted(b, tag, parts, looks=None, size=512, tris=None, geoa=None, flags=None, filter_=0, new=None, **kw):
    """parts of a body without pictures of their own, in one mesh with one picture; looks: [(mesh, look)] of all that wear it (only
    the first time); new: they get places of their own in it (by itself so where the file gives them different pictures)"""
    ps = [b.hd.part(i) for i in parts]
    if looks and (new or new is None and len({b.hd.part(g.geoa).maps['diffuse'] for g, _ in looks}) > 1):
        looks = P.laid(looks, size)
        b.laid = dict(getattr(b, 'laid', {}), **{tag: [g for g, _ in looks]})
    own = getattr(b, 'laid', {}).get(tag)
    g = KB.join(*([q for q in own if q.geoa in parts] if own else [p.geo for p in ps]))
    g.geoa = ps[0].geo.geoa if geoa is None else geoa
    fl = max(p.flags & (K.TWO_SIDED | 1) for p in ps) if flags is None else flags
    return b.wear(ps[0], tag, geo=g, tris=tris, picture=None if tag in b.pics else P.figure(looks, size, **kw), filter_=filter_, flags=fl)


def dressed(b, parts, where, look, cap=512, change=None, his=None, sat=(52, 190), val=(84, 255), hue=(336, 30), size=None, gloss=.5):
    """the picture of some parts with another material (look) wherever it shows bare skin and where(point) holds"""
    from PIL import Image, ImageChops, ImageFilter
    ps = [b.hd.part(i) for i in parts]
    im, through = K.paint(b.hd, ps[0], cap=cap, change=change, his=his, plain=ps[0].filter == 0 or K.opaque(b.hd, ps[0]), size=size, gloss=gloss)
    raw = K.fit(b.hd.find(ps[0].maps['diffuse']).convert('RGBA'), im.size).convert('RGB').convert('HSV').split()
    lo, hi = [int(x * 255 / 360) for x in hue]
    m = raw[0].point([255 if i >= lo or i <= hi else 0 for i in range(256)])
    for c, (a, z) in zip(raw[1:], (sat, val)):
        m = ImageChops.multiply(m, c.point([255 if a <= i <= z else 0 for i in range(256)]))
    m = ImageChops.multiply(m, K.zone([p.geo for p in ps], im.size, lambda p, n: 1.0 if where(p) else 0.0).point(lambda v: 255 if v > 90 else 0))
    m = m.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7))
    cover, _ = P.figure([(p.geo, look) for p in ps], im.size)
    return Image.composite(cover, im, m), through


def whole(b, parts, look):
    return [(b.hd.part(i).geo, look) for i in parts]


# --------------------------------------------------------------------------- workers
def _loads(b, lumber, gold, tris=(900, 420)):
    wood = P.zones(lambda p, n: 'end' if abs(n[1]) > .8 else 'bark', {'end': P.plain(PAPER, -.08), 'bark': P.plain(BARK, 0, 1.25)})
    painted(b, 'lumber', [lumber], whole(b, [lumber], wood), 128, tris[0], only_in(b, lambda n: 'Lumber' in n), grain=.13)
    painted(b, 'gold', gold, whole(b, gold, P.plain(ORE, .08, 1.3)), 128, tris[1], only_in(b, lambda n: 'Gold' in n), grain=.13)


def _tool(b, i, tris, long_=0):
    """a tool: its shaft of wood, its head of steel with gold"""
    def look(g):
        (x0, x1), (y0, y1), (z0, z1) = g.at
        return P.plate(SILVER, K.GOLD, .7) if len(g.T) > 60 or x1 - x0 < 9 else P.plain(K.WOOD, 0, 1.2)
    painted(b, 'tool', [i], [(g, look(g)) for g in P.pieces(b.hd.part(i).geo)], 128, tris)


def worker():
    b = body('Worker', 'highelf_worker')
    wear(b, 'body', (0, 1), 5000, cap=512, his=P.both(P.pale(120, 40, ((0, .86, .50, .70),)), P.pale(44, 70, ((.345, .625, 0, .262),))))
    painted(b, 'hair', [2], whole(b, [2], P.strands()), 128, 900, crease=80)
    _tool(b, 3, 430)
    _loads(b, 4, (5, 6))
    return b


def engineer():
    b = body('Engineer', 'highelfengineer')
    wear(b, 'body', (0,), 5200, cap=512, his=P.pale(100, 40, ((0, .60, .22, .59),)))
    painted(b, 'hair', [1], whole(b, [1], P.strands(P.SILVERHAIR)), 128, 800, crease=80)
    painted(b, 'scrolls', [2], sorted_out(b.hd.part(2).geo, (), P.plain(PAPER, .02, 1.2)), 128, 700)
    _tool(b, 3, 400)
    _loads(b, 4, (5,))
    return b


# --------------------------------------------------------------------------- the garrison
def swordsman():
    b = body('Swordsman', 'HighElfSwordsman')
    mainp, cloths = b.hd.part(0).geo, b.hd.part(1).geo
    metal, eye = P.plate(SILVER, K.GOLD, 1.0), (6.0, 1.6, 100.6)

    def where(p, n):
        x, y, z = p[0], abs(p[1]), p[2]
        if z > 89.0 and y < 9.5:
            return 'skin'
        if y > 31.0:
            return 'glove'
        if y > 23.0:
            return 'metal'
        if y > 12.6 and z < 92:
            return 'mail'
        if z > 71.0:
            return 'metal'
        if z > 64.5:
            return 'belt'
        return 'cloth' if z > 26.5 else 'metal'
    looks = {'skin': P.skin(eye=eye, brow=BROW), 'glove': P.leather(), 'metal': metal, 'mail': P.mail(DUSK, 1.3),
             'belt': P.leather(rim=K.GOLD, wide=.6), 'cloth': P.plain(DUSK, 0, 1.2)}
    rules = ((P.glow(P.AZURE), lambda x0, x1, y0, y1, z0, z1, n: z0 > 99 and x0 > 4),
             (P.plain(K.BONE), lambda x0, x1, y0, y1, z0, z1, n: z0 > 95 and x0 > 1 and x1 < 8),
             (P.glow(P.AZURE), lambda x0, x1, y0, y1, z0, z1, n: x0 > 5 and z0 > 80 and y0 < -1 < 1 < y1),
             (P.plain(K.GOLD, .08, 1.3), lambda x0, x1, y0, y1, z0, z1, n: x0 > 4 and z0 > 80),
             (P.zones(where, looks), lambda x0, x1, y0, y1, z0, z1, n: n > 5000))
    parts = sorted_out(mainp, rules, metal)
    rules = ((P.plate(P.IVORY, K.GOLD, 1.1), lambda x0, x1, y0, y1, z0, z1, n: x0 > 8 and z0 > 50),
             (P.cloth(P.TEAL, .95, K.GOLD, .9), lambda x0, x1, y0, y1, z0, z1, n: y0 < -5 and y1 > 5))
    painted(b, 'body', (0, 1), parts + sorted_out(cloths, rules, metal), 512, 6000)
    painted(b, 'hair', [2], whole(b, [2], P.strands()), 128, 1000, crease=80)

    sword = P.zones(lambda p, n: 'hilt' if p[0] < 3 else 'blade', {'hilt': P.plate(K.GOLD, P.IVORY, .5), 'blade': P.plate(SILVER, P.IVORY, .7, 1.4)})
    painted(b, 'arms', (3, 4), whole(b, [3], sword) + sorted_out(b.hd.part(4).geo, ((_shield, lambda *a: a[6] > 300),), P.plate(K.GOLD, P.IVORY, .5)), 512, 1600)
    return b


def archer():
    b = body('Archer', 'HighElfArcher')
    metal, eye = P.plate(P.IVORY, K.GOLD, .9), (5.2, 1.7, 110.4)

    def where(p, n):
        x, y, z = p[0], abs(p[1]), p[2]
        if z > 104.0 and y < 9:
            return 'skin'
        if y > 33.5:
            return 'glove'
        if y > 11.5 and z < 104:
            return 'sleeve'
        if z > 90 - .35 * y:
            return 'bodice'
        return 'mail' if z > 76 else 'hose'
    looks = {'skin': P.skin(eye=eye, brow=(120, 84, 40), lips=(168, 66, 64)), 'glove': P.leather(K.LEATHER), 'sleeve': P.plain(DUSK, .02, 1.2),
             'bodice': P.leather(P.TEAL, K.GOLD, .7), 'mail': P.mail(SILVER, 1.2), 'hose': P.plain(DUSK, -.02, 1.25)}
    rules = ((P.glow(P.AZURE), lambda x0, x1, y0, y1, z0, z1, n: z0 > 108 and n > 200 and x0 > 3),
             (P.plain(K.BONE), lambda x0, x1, y0, y1, z0, z1, n: 104 < z0 and z1 < 108 and x1 < 8),
             (P.plain(K.GOLD, .1, 1.3), lambda x0, x1, y0, y1, z0, z1, n: z0 > 110 and n > 60),
             (P.glow(P.AZURE), lambda x0, x1, y0, y1, z0, z1, n: z0 > 110 or x0 > 7 and y0 < -1 < 1 < y1),
             (P.zones(where, looks), lambda x0, x1, y0, y1, z0, z1, n: n > 5000),
             (P.leather(K.LEATHER, K.GOLD, .35), lambda x0, x1, y0, y1, z0, z1, n: y0 < -5 and y1 > 5 and z0 > 75))
    parts = sorted_out(b.hd.part(0).geo, rules, metal)
    parts += sorted_out(b.hd.part(1).geo, ((P.cloth(P.TEAL, .95, K.GOLD, .9), lambda *a: a[6] > 200),), P.leather(K.LEATHER, K.GOLD, .35))
    painted(b, 'body', (0, 1), parts, 512, 6200)
    painted(b, 'hair', [2], whole(b, [2], P.strands()), 128, 1000, crease=80)
    painted(b, 'bow', (3, 4, 5, 6), _bow(b, (3, 4, 5, 6, 7, 8), 3), 256, 2000, flags=K.TWO_SIDED, new=True)
    painted(b, 'bow', (7, 8), flags=K.TWO_SIDED)
    return b


LEAF = [(0, (70, 22, 6)), (70, (158, 66, 14)), (128, (222, 128, 34)), (185, (246, 188, 78)), (255, (255, 238, 170))]


def _bow(b, parts, quiver, limbs=None, leaves=()):
    """a bow of ivory and gold, a quiver of leather, arrows with pale feathers"""
    limbs, out = limbs or P.plate(P.IVORY, K.GOLD, .55), []
    for i in parts:
        for g in P.pieces(b.hd.part(i).geo):
            a, c, long_ = sorted(z - y for y, z in g.at)
            if i == quiver and len(g.T) > 100:
                look = P.leather(K.LEATHER, K.GOLD, .9)
            elif i in leaves:
                look = P.plain(LEAF, .12, 1.2)
            elif c < 1.1 and long_ > 14:
                look = P.plain(K.WOOD, .1)
            elif len(g.T) <= 6:
                look = P.plain(P.IVORY, .05, 1.1, .35)
            else:
                look = limbs
            out.append((g, look))
    return out


def waywatcher():
    b = body('Waywatcher', 'WC2ElvenRanger')
    wear(b, 'body', (0, 1), 5800, cap=512, his=P.both(P.hue(212, 250, 70, 40), P.pale(108, 34, ((.46, .84, .45, .80), (.40, .92, .80, .93)), 235)))
    painted(b, 'hair', [2], whole(b, [2], P.strands(((0, (30, 14, 8)), (70, (86, 44, 22)), (128, (146, 82, 40)), (185, (200, 134, 72)), (255, (250, 216, 160))))), 128, 900, crease=80)
    painted(b, 'bow', (5, 6, 7, 8), _bow(b, (5, 6, 7, 8, 9, 10), 7, None, (5,)), 256, 2600, flags=K.TWO_SIDED, new=True)
    painted(b, 'bow', (9, 10), flags=K.TWO_SIDED)
    return b


def lynxrider():
    b = body('LynxRider', 'HighElfWarmaidens')
    torso = lambda p: 74 < p[2] < 122 and abs(p[1]) < 13.5
    mail = P.mail(SILVER, 1.15)
    wear(b, 'body', (0, 1, 3), 3600, picture=dressed(b, (0, 1, 3), torso, mail, 512, his=P.hue(168, 196, 90, 34), change=P.lift(168, 196, 90, 1.35)))
    wear(b, 'hair', (2,), 700, cap=128)
    b.wear(4, 'lynx', tris=3200, picture=K.paint(b.hd, b.hd.part(4), cap=512, plain=False), filter_=0)
    b.wear(5, 'lynx', filter_=1)
    wear(b, 'barding', (6,), 1150, cap=512, his=P.hue(168, 200, 90, 30), change=P.lift(168, 200, 90, 1.5))
    ivory, gold = P.plate(P.IVORY, K.GOLD, .9), P.plain(K.GOLD, .06, 1.3)
    looks = []
    for i in (11, 12, 13, 14, 15, 16, 17, 18, 19):
        for g in P.pieces(b.hd.part(i).geo):
            if i == 11 and len(g.T) > 200:
                look = _shield
            elif i in (12, 13):
                look = ivory
            elif i == 14:
                look = P.plate(P.IVORY, K.GOLD, .55)
            elif i == 15:
                look = gold
            elif i == 16:
                look = P.glow(P.AZURE)
            elif i == 17:
                look = P.cloth(P.TEAL, .95)
            elif i == 18:
                look = P.zones(lambda p, n: 'hilt' if p[0] < 17 else 'blade', {'hilt': gold, 'blade': P.plate(SILVER, P.IVORY, .6, 1.4)})
            elif i == 19:
                look = P.leather(K.LEATHER, K.GOLD, .8)
            else:
                look = P.leather()
            looks.append((g, look))
    painted(b, 'gear', (11, 12, 13, 14, 15, 16, 17, 18, 19), looks, 512, 3400, flags=K.TWO_SIDED)
    return b


def _shield(s):
    """a rim of gold, a band of ivory between two grooves, the player's colour in the middle"""
    r = s.rim
    if r < 1.7:
        l = s.l + .12 - .22 * abs(r / 1.7 - .45)
        return P.shade(K.GOLD, l), l, 0.0
    if r < 2.2 or 4.6 <= r < 5.1:
        l = s.l - .30
        return P.shade(K.GOLD, l), l, 0.0
    if r < 4.6:
        return P.shade(P.IVORY, s.l), s.l, 0.0
    l = s.l + .10 * min(1.0, (r - 5.1) / 6.0)
    return P.shade(P.TEAL, l), l, .9


# --------------------------------------------------------------------------- the atelier
def ballista():
    b = body('Ballista', 'Elven_Ballista')
    wear(b, 'main', (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 17, 18, 19, 21, 26, 28), 4400, cap=512)
    wear(b, 'arms', (10, 11, 12, 13, 14, 15), 2000, cap=256)
    wear(b, 'front', (20,), cap=256)
    wear(b, 'crest', (27,), cap=128)
    wear(b, 'wings', (29, 30), 950, cap=256)
    steel, wood = P.plate(SILVER, K.GOLD, .8, 1.3), P.plain(K.WOOD, .08)
    painted(b, 'bolt', (22, 23, 24, 25), whole(b, [22], steel) + whole(b, [23], wood) + whole(b, [24], P.plain(P.IVORY)) + whole(b, [25], P.plain(K.GOLD, .05)), 128,
            flags=K.TWO_SIDED)
    return b


def spellblade():
    b = body('Spellblade', 'Felblade')
    torso = lambda p: 62 < p[2] < 108 and abs(p[1]) < 15
    wear(b, 'body', (0, 1, 9), 5000, picture=dressed(b, (0, 1, 9), torso, P.mail(DUSK, 1.0), 512, his=P.hue(222, 250, 120, 50), change=P.lift(222, 250, 120, 1.1)))
    wear(b, 'face', (2,), 640, cap=128)
    wear(b, 'blades', (3,), cap=256)
    wear(b, 'tail', (6, 7), 860, cap=256, change=lambda im: K.dye(im, list(P.BLOND), val=(0, 140), sat=(0, 255), soft=30))
    coat, plates = P.cloth(P.IVORY, 0.0, K.GOLD, 1.0), P.plate(P.IVORY, K.GOLD, .9)
    looks = whole(b, [4], coat) + whole(b, [5], P.plain(K.GOLD, .05)) + whole(b, [8], plates) + whole(b, [10], P.cloth(P.TEAL, .95)) + whole(b, [11], P.glow(P.AZURE))
    painted(b, 'coat', (4, 5, 8, 10, 11), looks, 256, 1500, flags=K.TWO_SIDED)
    return b


SEA = [(0, (2, 20, 26)), (60, (6, 52, 60)), (120, (12, 92, 102)), (180, (40, 146, 152)), (255, (176, 240, 234))]


def _hewn(ramp, size=11.0, add=0.0):
    """worked stone: a slow play of light in it, fine cracks, a worn edge"""
    import vd_clay as C

    def look(s):
        x, y, z = [c / size for c in s.p]
        w = C.noise(x, y, z) * .6 + C.noise(x * 2.7, y * 2.7, z * 2.7) * .4
        crack = abs(C.noise(x * 1.3 + 9, y * 1.3, z * 1.3) - .5)
        l = s.l + add + .30 * (w - .5) - (.16 * (1 - crack / .022) if crack < .022 else 0)
        if s.rim < 1.6:
            l += .16 * (1 - s.rim / 1.6)
        return P.shade(ramp, l), l, 0.0
    return look


def golem():
    """hands of the same sea-green stone as the arms, rings and pads of ivory and gold, a cloth and two pads of the player's"""
    b = body('Golem', 'hegolem')
    wear(b, 'chest', (1,), cap=512)
    wear(b, 'limbs', (2, 3), cap=512)
    stone, hand, core = P.plate(P.IVORY, K.GOLD, 2.6), _hewn(SEA, 13.0, .04), P.glow(P.AZURE, .52)
    looks = []
    for i in (0, 4, 5, 6, 7, 8):
        for g in P.pieces(b.hd.part(i).geo):
            (x0, x1), (y0, y1), (z0, z1) = g.at
            if i == 0:
                look = hand if abs(y0 + y1) > 200 or z1 < 144 else stone
            elif i == 4:
                look = P.cloth(P.TEAL, .95, K.GOLD, 2.4, .08)
            elif i == 5:
                look = core if len(g.T) < 60 else stone
            elif i in (6, 7):
                look = P.plate(P.TEAL, K.GOLD, 2.8, .8, team=.88) if i == 7 else P.plate(P.IVORY, K.GOLD, 1.8)
            else:
                look = P.plain(K.GOLD, .08, 1.35)
            looks.append((g, look))
    painted(b, 'stone', (0, 4, 5, 6, 7, 8), looks, 1024, crease=50, flags=K.TWO_SIDED)
    return b


# --------------------------------------------------------------------------- the sanctum
WHITE = [(0, (52, 44, 40)), (60, (126, 114, 104)), (120, (198, 188, 176)), (180, (238, 232, 222)), (255, (255, 254, 250))]
COPPER = [(0, (30, 6, 2)), (70, (98, 28, 10)), (128, (158, 58, 22)), (185, (212, 110, 52)), (255, (255, 212, 146))]
teal = (150, 200)


def _robe(ramp, mail=None):
    """the mage's robe in another cloth, its mail in another metal"""
    def change(im):
        im = K.dye(im, ramp, hue=teal, sat=(70, 255), soft=26)
        return K.dye(im, mail, hue=(205, 262), sat=(20, 140), val=(20, 200), soft=22) if mail else im
    return change


def _sun(s, c, r, n, axis=(1, 0, 0), gem=True):
    """a disc of rays round a jewel, its flat side along the axis"""
    X = KB.unit(axis)
    A = KB.unit(KB.cross(X, (0, 1, 0)))
    B = KB.cross(X, A)
    at = lambda a, q: tuple(c[k] + q * (A[k] * math.cos(a) + B[k] * math.sin(a)) for k in range(3))
    s.ring(c, X, r, r * .085, 'gold', 28, 6)
    s.ring(c, X, r * .74, r * .035, 'gold', 24, 5)
    for i in range(n):
        a, long_ = 2 * math.pi * i / n, 1.62 if i % 2 == 0 else 1.32
        s.blade(at(a, r * .98), at(a, r * long_), KB.cross(X, sub(at(a, 1), c)), r * (.24 if i % 2 == 0 else .17), r * .07, 'gold', lambda f: 1 - f, 2)
    if gem:
        s.ball(c, r * .2, 'gem', 10, 6, axis=X)


GEAR = {'gem': (P.AZURE, .8, .10, None), 'ivory': (P.IVORY, 1.1, .06, None), 'fire': (P.FIRE, .7, .12, None), 'sun': (P.FIRE, .6, .06, None)}


def priest():
    b = body('Priest', 'HEkael')
    wear(b, 'body', (0, 1), 5700, cap=512, change=P.lift(236, 275, 60, 2.2, _robe(P.squeezed(WHITE, .46), None)), his=P.hue(236, 275, 60, 16, ((0, .30, .50, 1.0),)))
    painted(b, 'hair', [2], whole(b, [2], P.strands()), 128, 1200, crease=80)
    s = G.Shop({b.k.node('bone_chest'): 1.0}, GEAR)
    _sun(s, (-15.0, 0.0, 104.0), 15.0, 16, gem=False)
    s.rod([(-6, 0, 94), (-14, 0, 92), (-15, 0, 90)], 1.0, 'gold', 6, 4)
    g, pic = s.done(128)
    b.material('sun', *pic)
    b.add(g, 'sun', K.TWO_SIDED)
    return b


def _folds(im, share=.52, tint=(1.0, .985, .955)):
    """the long skirt of these robes: its folds are all but black in the map's picture, on white linen they are grey"""
    from PIL import Image, ImageFilter
    rgb = im.convert('RGB')
    light = Image.merge('RGB', [c.point([min(255, int((255 - (255 - v) * share) * t)) for v in range(256)]) for c, t in zip(rgb.split(), tint)])
    plain = rgb.convert('HSV').getchannel('S').point([255 if v < 34 else max(0, 255 - 12 * (v - 34)) for v in range(256)])
    m = P._boxed(plain, ((0, .41, .735, 1.0), (0, .27, .628, .72))).filter(ImageFilter.GaussianBlur(im.size[0] / 340.0))
    out = Image.composite(light, rgb, m).convert('RGBA')
    out.putalpha(im.getchannel('A'))
    return out


def adept():
    b = body('Adept', 'HESpellBreaker')
    wear(b, 'body', (1, 2), 5600, cap=512, his=P.hue(188, 250, 110, 26), change=lambda im: P.lift(188, 250, 110, 1.25)(_folds(im)))
    painted(b, 'hair', [3], whole(b, [3], P.strands(P.SILVERHAIR)), 128, 637, crease=80)
    y, z = -34.8, 57.8
    s = G.Shop({b.k.node('weapon_bind_jnt'): 1.0}, GEAR)
    s.rod([(-58, y, z), (0, y, z), (46, y, z)], 1.15, 'ivory', 8, 6)
    s.spike((-57, y, z), (-68, y, z), 1.6, 'gold')
    for x in (-24, 24, 40):
        s.ring((x, y, z), (1, 0, 0), 1.5, .5, 'gold', 10, 5)
    for q in (0, 1, 2, 3):
        a = q * math.pi / 2 + .785
        u = (0, math.cos(a), math.sin(a))
        s.rod([(45, y, z), add((52, y, z), u, 6.4), add((63, y, z), u, 4.8), add((70, y, z), u, 1.2)], lambda f: .95 * (1 - f * .75), 'gold', 6, 9)
    s.ball((58, y, z), 3.5, 'gem', 10, 7, axis=(1, 0, 0), tall=1.5)
    g, pic = s.done(128)
    b.material('staff', *pic)
    b.add(g, 'staff')
    return b


def spellbreaker():
    b = body('Spellbreaker', 'HESpellBreaker')
    steel = lambda im: K.dye(im, [(0, (20, 18, 22)), (70, (92, 84, 84)), (128, (164, 154, 146)), (190, (222, 212, 198)), (255, (255, 250, 236))], sat=(0, 40), val=(24, 255), soft=20)
    wear(b, 'body', (1, 2, 4, 5), 6200, cap=512, change=lambda im: P.lift(188, 250, 110, 1.25, steel)(_folds(im)), his=P.hue(188, 250, 110, 26))
    painted(b, 'hair', [3], whole(b, [3], P.strands()), 128, 637, crease=80)
    wear(b, 'shield', (6,), 1150, cap=512, his=P.pale(232, 16, ((0, .55, 0, 1.0),)))
    blade = P.zones(lambda p, n: 'hilt' if abs(p[0]) < 13 else 'blade', {'hilt': P.plate(K.GOLD, P.IVORY, .5), 'blade': P.plate(SILVER, K.GOLD, .9, 1.4)})
    painted(b, 'glaive', [7], whole(b, [7], blade), 256, 630)
    return b


# --------------------------------------------------------------------------- the aviary
def manawyrm():
    b = body('ManaWyrm', 'ManaWyrm')
    wear(b, 'head', (14,), 1600, cap=512)
    look = K.paint(b.hd, b.hd.part(10), cap=512, plain=False, change=lambda im: K.dye(im, ARCANE, hue=(38, 100), sat=(90, 255), soft=26))
    wear(b, 'fins', (10, 11, 12, 16), 1500, picture=look, filter_=0, flags=K.TWO_SIDED)
    wear(b, 'fins', (19, 20, 21), 440, filter_=1, flags=K.TWO_SIDED)    # torn at the edge
    scale = lambda s: _scaled(s, WYRM)
    horn, web = P.plain(K.GOLD, .04, 1.3), P.plain([(0, (30, 8, 60)), (70, (84, 34, 150)), (128, (132, 74, 214)), (185, (176, 140, 250)), (255, (240, 226, 255))], .06, 1.2)
    looks = whole(b, [15], scale) + whole(b, [18], scale) + whole(b, [24, 13, 17, 6], horn) + whole(b, [5], P.plain(K.GOLD, .02, 1.2)) + whole(b, [8, 9], web)
    looks += [(g, horn) for g in P.pieces(b.hd.part(7).geo)]
    painted(b, 'body', (5, 6, 7, 8, 9, 13, 15, 17, 18, 24), looks, 512, 2400, flags=K.TWO_SIDED)
    return b


WYRM = [(0, (8, 10, 48)), (70, (30, 44, 130)), (128, (52, 92, 200)), (185, (110, 170, 244)), (255, (226, 248, 255))]
ARCANE = [(0, (40, 8, 84)), (90, (96, 50, 190)), (150, (142, 110, 244)), (205, (190, 190, 255)), (255, (244, 250, 255))]


def _scaled(s, ramp, size=1.1):
    a = math.atan2(s.p[1], s.p[2] - 21.0) * 4.2 / size
    r = s.p[0] / size * .8
    k = math.floor(r)
    q = (a + (k % 2) * .5) % 1.0 - .5
    l = s.l - .10 + .22 * (1 - abs(q) * 2) * (r - k) + (.16 if s.n[2] < -.45 else 0)
    return P.shade(ramp, l), l, 0.0


SUNFEATHER = [(0, (92, 16, 4)), (50, (168, 44, 10)), (105, (228, 108, 20)), (165, (255, 182, 54)), (255, (255, 232, 132))]


def sunhawk():
    b = body('Sunhawk', 'ShadowPhoenixBase7')
    look = K.paint(b.hd, b.hd.part(0), cap=512, plain=False, glow=.45, change=lambda im: K.dye(im, P.squeezed(SUNFEATHER, .7)), maps={'emissive': None})
    b.wear(0, 'body', picture=look, filter_=0)
    b.wear(1, 'body', filter_=1)                     # the feathers of wings and tail are cut out of their cards
    return b


# --------------------------------------------------------------------------- called by the Sun Fury Tower
def lancer():
    b = body('Lancer', 'High_Elven_Knight')
    blue = P.hue(212, 250, 100, 40)
    wear(b, 'main', (0, 1, 2, 3, 4, 5, 6), 3600, cap=512, his=blue)
    wear(b, 'set', (8, 12, 14, 15, 17, 18, 19), 1700, cap=256)
    wear(b, 'helmet', (16,), 640, cap=256)
    wear(b, 'neck', (13, 20), 560, cap=128)
    wear(b, 'shoulder', (21, 22), 1300, cap=256)
    im = K.fit(b.hd.find(b.hd.part(23).maps['diffuse']).convert('RGBA'), (256, 512))
    for i in (23, 26):                                          # the cloths: their outline cut into the mesh, so that they can be dyed
        g = P.clipped(b.hd.part(i).geo, im, 3 if i == 23 else 5)
        b.wear(i, 'cloth', geo=g, tris=1, filter_=0, flags=K.TWO_SIDED, picture=None if 'cloth' in b.pics else K.paint(b.hd, b.hd.part(23), cap=512, plain=True, his=P.pale(96, 60), gloss=.5))
    wear(b, 'horse', (30,), 1900, cap=512)
    wear(b, 'barding', (31,), 2500, cap=512, his=P.pale(150, 70, ((0, .30, .56, .92), (.38, .84, .70, 1.0), (.80, 1.0, .72, 1.0))))
    lance = P.zones(lambda p, n: 'tip' if p[0] > 62 else 'guard', {'tip': P.plate(SILVER, K.GOLD, .7, 1.3), 'guard': P.plate(P.IVORY, K.GOLD, 1.1)})
    looks = whole(b, [7, 9], P.leather(K.LEATHER, K.GOLD, .6)) + whole(b, [27], lance)
    looks += sorted_out(b.hd.part(25).geo, ((_shield, lambda *a: a[6] > 200),), P.leather())
    painted(b, 'arms', (7, 9, 27, 25), looks, 512, 2200)
    return b


# --------------------------------------------------------------------------- heroes
def pyromancer():
    b = body('Pyromancer', 'HEkael')
    wear(b, 'body', (0, 1), 6400, cap=1024, change=P.lift(236, 275, 60, 2.2, _robe([(0, (26, 2, 4)), (60, (96, 10, 12)), (110, (164, 28, 22)), (165, (214, 78, 48)), (255, (255, 210, 170))],
                                                         [(0, (14, 8, 10)), (90, (74, 48, 50)), (160, (140, 102, 98)), (255, (240, 214, 200))])),
         his=P.hue(236, 275, 60, 16, ((0, .30, .50, 1.0),)))
    painted(b, 'hair', [2], whole(b, [2], P.strands(COPPER)), 256, 1300, crease=80)
    n = b.k.node
    s = G.Shop({n('bone_head'): 1.0}, GEAR)
    c = (1.0, 0.0, 111.5)
    s.ring(c, (0.18, 0, 1), 7.6, .75, 'gold', 22, 6, oval=.86, high=1.5)
    for i in range(9):                                          # a crown of tongues of fire
        a = math.radians(-100 + 25 * i)
        r = (math.cos(a), math.sin(a), 0)
        high = 11.0 - 6.2 * abs(i - 4) / 4.0
        p = (c[0] + 7.4 * r[0], c[1] + 6.5 * r[1], c[2] + .6 - 1.3 * r[0])
        s.blade(p, (p[0] + 2.2 * r[0], p[1] + 2.2 * r[1], p[2] + high), (-r[1], r[0], 0), 3.4, .9, 'fire', lambda f: (1 - f) ** .8 * (.8 + .9 * f), 5, .5 if i % 2 else -.5)
    s.ball((9.2, 0, 112.5), 1.5, 'sun', 9, 6)
    g, pic = s.done(256)
    b.material('crown', *pic)
    b.add(g, 'crown', K.TWO_SIDED)
    ember = [(0, (20, 4, 4)), (70, (86, 12, 10)), (150, (150, 30, 20)), (215, (206, 78, 40)), (255, (255, 196, 130))]

    def change(im):
        im = K.dye(im, ember, sat=(0, 46), val=(60, 255), soft=20)
        return K.dye(im, [(0, (8, 6, 8)), (90, (54, 34, 34)), (255, (200, 150, 130))], hue=(250, 310), sat=(50, 255), soft=26)
    p = b.hd.part(3)
    g = KB.join(*[q for q in P.pieces(p.geo) if not (q.at[2][1] > 118)])
    g.geoa = p.geo.geoa
    b.wear(p, 'armor', geo=g, tris=2600, cap=512, change=change)
    return b


def swordmaster():
    b = body('SwordMaster', 'High_Elf_Blademaster')
    wear(b, 'body', (0, 1), 7000, cap=1024, his=P.hue(212, 245, 90, 40, ((0, 1, .60, 1.0),)))
    painted(b, 'hair', [2], whole(b, [2], P.strands(P.SILVERHAIR)), 128, 1700, crease=80)
    always(b.hd, 4), always(b.hd, 5)                            # part 3 lies on a clear spot of its picture: its author hid it
    looks = []
    for g in P.pieces(b.hd.part(5).geo):
        (x0, x1), (y0, y1), (z0, z1) = g.at
        if x1 > 60:
            look = P.plate(SILVER, K.GOLD, .8, 1.5)
        elif x0 < -5 and len(g.T) > 150:
            look = P.leather(K.LEATHER, K.GOLD, .4)
        elif len(g.T) <= 16:
            look = P.glow(P.FIRE)
        else:
            look = P.plate(K.GOLD, P.IVORY, .4)
        looks.append((g, look))
    painted(b, 'sword', [5], looks + whole(b, [4], P.plate(P.IVORY, K.GOLD, .9)), 512)
    painted(b, 'sword', [4])
    return b


def arcanemage():
    b = body('ArcaneMage', 'HEkael')
    wear(b, 'body', (0, 1), 6000, cap=1024, change=_robe([(0, (4, 6, 30)), (60, (16, 34, 96)), (110, (32, 70, 166)), (165, (90, 134, 222)), (255, (214, 236, 255))]))
    painted(b, 'hair', [2], whole(b, [2], P.strands(P.SILVERHAIR)), 128, 1300, crease=80)
    wear(b, 'armor', (3,), 3200, cap=512, his=P.hue(244, 300, 60, 16), change=P.lift(244, 300, 60, 1.7))
    wear(b, 'cape', (4,), 1300, cap=512, his=P.but(20, 62, 70, 84, ((.030, .712, 0, .972),)), change=P.lift(220, 359, 24, 1.9), team=.94)
    return b


def ranger():
    b = body('RangerHero', 'HighElfArcher')
    return _ranger(b)


def hung(b, name, on, line, step=70):
    """a bone at the top of a cloak that lets it hang: down while its wearer stands, however far the chest leans, along the
    legs when the body lies, never through the back and never into the ground"""
    m, a, z = b.hd.m, line[0], line[-1]
    d0, far = KB.unit(sub(z, a)), math.dist(a, z)

    def world(j, t, s, e):
        l = KB.local(m.nodes[j], t, s, e)
        return KB.mul(world(m.nodes[j]['parent'], t, s, e), l) if m.nodes[j]['parent'] in m.nodes else l
    keys = []
    for n, s, e in sorted(m.seqs, key=lambda q: q[1]):
        last = None
        for t in list(range(s, e - step // 2, step)) + [e] if e - s < 20000 else [s, e]:
            w = world(on, t, s, e)
            r, top = KB.unit3(w), KB.apply(w, a)
            legs, back = KB.turn(r, (0, 0, -1)), KB.turn(r, (-1, 0, 0))
            up = max(0.0, -legs[2]) ** .5
            d = KB.unit(tuple(up * g + (1 - up) * q for g, q in zip((0, 0, -1), legs)))
            k = KB.dot(d, back)
            if k < .22:
                d = KB.unit(add(d, back, .22 - k))
            low = (2.5 - top[2]) / far
            if d[2] < low:
                flat = math.hypot(d[0], d[1]) or 1.0
                side = math.sqrt(max(0.0, 1 - min(1.0, low * low)))
                d = (d[0] / flat * side, d[1] / flat * side, low)
            l = tuple(sum(r[i][j] * d[i] for i in range(3)) for j in range(3))
            q = KB.unit(KB.cross(d0, l) + (1.0 + KB.dot(d0, l) + 1e-6,))
            q = tuple(-c for c in q) if last and sum(x * y for x, y in zip(q, last)) < 0 else q
            keys.append((t, q))
            last = q
    return b.k.bone(name + '_top', on, a, KB.track(b'KGRT', keys, 1, -1))


def _ranger(b):
    mainp = b.hd.part(0).geo
    metal, eye = P.plate([(0, (4, 22, 14)), (70, (12, 66, 42)), (128, (28, 116, 74)), (185, (92, 178, 128)), (255, (222, 252, 226))], K.GOLD, 1.2), (5.2, 1.7, 110.4)
    green = [(0, (6, 14, 10)), (70, (22, 46, 34)), (128, (44, 82, 60)), (185, (92, 134, 104)), (255, (200, 226, 200))]

    def where(p, n):
        x, y, z = p[0], abs(p[1]), p[2]
        if z > 104.0 and y < 9:
            return 'skin'
        if y > 33.5:
            return 'glove'
        if y > 11.5 and z < 104:
            return 'sleeve'
        if z > 90 - .35 * y:
            return 'bodice'
        return 'mail' if z > 76 else 'hose'
    looks = {'skin': P.skin(eye=eye, brow=(110, 50, 24), lips=(170, 62, 58)), 'glove': P.leather(K.LEATHER, K.GOLD, .4), 'sleeve': P.mail(SILVER, 1.1),
             'bodice': metal, 'mail': P.mail(K.GOLD, 1.2), 'hose': P.leather(green, None)}
    rules = ((P.glow(P.AZURE), lambda x0, x1, y0, y1, z0, z1, n: z0 > 108 and n > 200 and x0 > 3),
             (P.plain(K.BONE), lambda x0, x1, y0, y1, z0, z1, n: 104 < z0 and z1 < 108 and x1 < 8),
             (P.plain(K.GOLD, .1, 1.3), lambda x0, x1, y0, y1, z0, z1, n: z0 > 110 and n > 60),
             (P.glow(P.FIRE), lambda x0, x1, y0, y1, z0, z1, n: z0 > 110 or x0 > 7 and y0 < -1 < 1 < y1),
             (P.zones(where, looks), lambda x0, x1, y0, y1, z0, z1, n: n > 5000),
             (P.leather(K.LEATHER, K.GOLD, .35), lambda x0, x1, y0, y1, z0, z1, n: y0 < -5 and y1 > 5 and z0 > 75))
    parts = sorted_out(mainp, rules, metal)
    parts += sorted_out(b.hd.part(1).geo, ((P.cloth(P.TEAL, .95, K.GOLD, .9), lambda *a: a[6] > 200),), P.leather(K.LEATHER, K.GOLD, .35))
    painted(b, 'body', (0, 1), parts, 1024, 7200)
    painted(b, 'hair', [2], whole(b, [2], P.strands(COPPER)), 128, 1200, crease=80)
    limbs = P.plate(K.GOLD, P.IVORY, .5)
    looks = _bow(b, (3, 4, 5, 6, 7, 8), 3, limbs)
    painted(b, 'bow', (3, 4), looks, 256, 700, flags=K.TWO_SIDED)
    g = KB.join(*[b.hd.part(i).geo for i in (5, 6)])            # a longbow: larger than that of her archers
    c = tuple((min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in range(3))
    g.P = [add(c, sub(p, c), 1.28) for p in g.P]
    g.geoa = b.hd.part(5).geo.geoa
    b.wear(b.hd.part(5), 'bow', geo=g, filter_=0, flags=K.TWO_SIDED)
    painted(b, 'bow', (7, 8), flags=K.TWO_SIDED)
    # a long cloak in the player's colour, held by two suns
    chest = b.k.node('bone_chest')
    line = [(-8.0, 0, 101), (-14.0, 0, 82), (-18.0, 0, 60), (-22.0, 0, 38), (-26.0, 0, 14)]
    at = b.sway('cloak', hung(b, 'cloak', chest, line), line, 4, 3.4, 2600, (0, 1, 0))
    s = G.Shop(at, dict(GEAR, cloth=(K.CLOTH, 1.0, .06, None)))
    rows = []
    for i in range(13):
        v = i / 12.0
        x, z = -7.0 - 8.5 * v ** .6 - 11.0 * v, 102.5 - 90.0 * v
        w = 10.5 + 15.5 * v ** .8
        rows.append([(x - 2.4 * math.cos(2.6 * u) * (1 - .4 * v) + 1.3 * math.sin(u * 13.0) * v, w * u, z + 3.0 * (1 - v) * math.cos(1.57 * u) - 4.5 * v * (1 - abs(u))) for u in [j / 8.0 - 1 for j in range(17)]])
    s.sheet(rows, 'cloth')
    g, _ = s.done((256, 256))
    g.geoa = b.hd.part(0).geo.geoa
    b.material('cloak', *P.figure([(g, P.cloth(P.TEAL, .95, K.GOLD, 1.5, .05))], (256, 256), crease=80))
    b.add(g, 'cloak', K.TWO_SIDED)
    s = G.Shop({chest: 1.0}, GEAR)
    for q in (1, -1):
        _sun(s, (3.5, 8.6 * q, 98.5), 2.7, 8, (1, .25 * q, .35))
    g, pic = s.done(64)
    g.geoa = b.hd.part(0).geo.geoa
    b.material('clasp', *pic)
    b.add(g, 'clasp', K.TWO_SIDED)
    return b


# the shade the parts of a body throw on each other (rf_kit.Body.skylight), and who wants it otherwise
SKY = dict(amount=.55, up=.10)
LIGHT = {'manawyrm': dict(ground=None), 'sunhawk': dict(ground=None, amount=.40)}
BEINGS = {'worker': worker, 'engineer': engineer, 'swordsman': swordsman, 'archer': archer, 'waywatcher': waywatcher, 'lynxrider': lynxrider,
          'ballista': ballista, 'spellblade': spellblade, 'golem': golem, 'priest': priest, 'adept': adept, 'spellbreaker': spellbreaker,
          'manawyrm': manawyrm, 'sunhawk': sunhawk, 'lancer': lancer, 'pyromancer': pyromancer, 'swordmaster': swordmaster, 'arcanemage': arcanemage,
          'ranger': ranger}
# what the portrait looks at (rf_kit.fitted): the head and the shoulders; and the sounds of those that came without
LACKS = {
    'worker': (('bone_head', (3, 0, 95), 40, 24, 4), None, ()),
    'engineer': (('base_head_bind_jnt', (3, 0, 95), 42, 24, 4), None, (('SNDXDPES', 'Death 1', 0),)),
    'swordsman': (('bone_head', (3, 0, 99), 44, 24, 4), None, ()),
    'archer': (('bone_head', (3, 0, 109), 40, 24, 4), None, ()),
    'waywatcher': (('Head Ref', (3, 0, 101), 44, 26, 4), None, ()),
    'lynxrider': (('bone_head', (8, 0, 132), 44, 26, 3), None, ()),
    'ballista': (('Chest Ref', (0, 0, 44), 150, 42, 14), None, (('SNDXKBLL', 'Attack 1', 420), ('SNDXDBAL', 'Death 1', 0))),
    'spellblade': (('bone_head', (3, 0, 109), 42, 28, 4), None, ()),
    'golem': (('bone_head', (12, 0, 236), 190, 28, 4), None, ()),
    'priest': (('bone_head', (3, 0, 107), 50, 24, 3), None, ()),
    'adept': (('bone_head', (3, 0, 99), 42, 24, 4), None, ()),
    'spellbreaker': (('bone_head', (3, 0, 101), 46, -26, 4), None, ()),
    'manawyrm': (('bone_head', (38, 0, 23), 50, 42, 12), None, ()),
    'sunhawk': (('bone_head', (34, 0, 26), 62, 40, 8), None, ()),
    'lancer': (('bone_head', (-6, 0, 147), 50, 28, 4), None, ()),
    'pyromancer': (('bone_head', (3, 0, 107), 52, 24, 3), None, ()),
    'swordmaster': (('bone_head', (3, 0, 106), 50, 28, 4), None, ()),
    'arcanemage': (('bone_head', (3, 0, 107), 54, 24, 3), None, ()),
    'ranger': (('bone_head', (3, 0, 109), 40, 24, 4), None, ()),
}
RENAMED = {'lynxrider': {'Stand 2': 'Stand 1'}}
# the arrow a hero of the bow never had: her second shot, played for a spell too
TWICE = {'ranger': ('Attack 2', 'Spell 1')}
MOVES = {'manawyrm': ('root_bind_jnt', {'Death 1': RM.fall(90)})}
FASTER = {}
# spirits of light and magic leave no body
GONE = {'manawyrm': ('Death 1', 450, 950), 'sunhawk': ('Death 1', 380, 690)}


def alive(data):
    """meshes of fixed strength get a key for it, so that they can fade (vd_fall.faded)"""
    import struct
    M, out = VF.M, b'MDLX'
    for tag, b in M._chunks(data):
        if tag == b'GEOA':
            p, nb = 0, b''
            while p < len(b):
                n = struct.unpack_from('<I', b, p)[0]
                item = b[p:p + n]
                if b'KGAO' not in [t for t, _ in M._track_list(b, p + 28, p + n)]:
                    at = VF.sequences(data)[0][1]
                    tr = VF._write(b'KGAO', 1, -1, [(at, item[4:8])])
                    item = struct.pack('<I', n + len(tr)) + item[4:] + tr
                nb += item
                p += n
            b = nb
        out += M._chunk(tag, b)
    return out


def doubled(data, old, new):
    """the sequence `old` once more, as `new`: its keys, its events and its place in the extents of every geoset"""
    import struct
    M = VF.M
    sq = VF.sequences(data)
    i, (n, s, e) = next((i, q) for i, q in enumerate(sq) if q[0] == old)
    at = max(M._last_frame(data), max(q[2] for q in sq)) + 1000

    def fn(tag, raw):
        it, gs, keys = VF._read(tag, raw)
        more = [(k[0] - s + at, k[1]) for k in keys if s <= k[0] <= e]
        return raw if gs >= 0 or not more else VF._write(tag, it, gs, keys + more)
    data = M.edit_tracks(data, fn, lambda fr, gs: fr if gs >= 0 else fr + [f - s + at for f in fr if s <= f <= e])
    out = b'MDLX'
    for tag, b in M._chunks(data):
        if tag == b'SEQS':
            b += new.encode('latin1').ljust(80, b'\0') + struct.pack('<II', at, at + e - s) + b[132 * i + 88:132 * i + 132]
        elif tag == b'GEOS':
            gs = b''
            for g in M._parse_geosets(b, 800):
                x = g['ext']
                c = struct.unpack_from('<I', x, 28)[0]
                if c == len(sq):
                    x = x[:28] + struct.pack('<I', c + 1) + x[32:] + x[32 + 28 * i:60 + 28 * i]
                gs += M._build_geoset(dict(g, ext=x), None)
            b = gs
        out += M._chunk(tag, b)
    return M.sort_sequences(out)


def being(key):
    b = BEINGS[key]()
    b.sky = dict(SKY, **LIGHT.get(key, {}))
    if key in RENAMED:
        b.after.append(lambda d: K.renamed(d, RENAMED[key]))
    if key in TWICE:
        b.after.append(lambda d: VF.rest(doubled(d, *TWICE[key]), 'Dissipate', 3000, 2200))
    if key in GONE:
        b.after.append(lambda d: VF.faded(alive(d), *GONE[key]))
    if key in FASTER:
        b.after.append(lambda d: RM.faster(d, FASTER[key]))
    if key in MOVES:
        b.after.append(lambda d: RM.shifted(d, *MOVES[key]))
    d, own = b.finish()
    return (K.fitted(d, *LACKS[key]) if key in LACKS else d), own
