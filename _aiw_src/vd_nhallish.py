"""Nhallish, hero of the Void race: the steel of the old model (helm, jaws and shoulder plates, rounder now), and
everything else new on the same bones: a body of night with veins of light, arms with claws, six arms of shadow out of
his back (flat pictures before), a mantle of hide, a lantern with a soul at his belt."""
import math
import random

import forge as F
import kitbash as KB
import pnmesh as PN
import vd_clay as C
import vd_fall as VF
import vd_flesh as S
import vd_kit as K
import vd_mail as V

along = S.along
BONES = dict(root='bone_b0', low='bone_b2', waist='bone_b3', chest='bone_b4', neck='bone_b12', n2='bone_b21', head='bone_b35', jaw='bone_b38',
             ac='bone_b13', a1='bone_b22', a2='bone_b30', h='bone_b36', f1='bone_b40', f1b='bone_b48', f2='bone_b41', f2b='bone_b49', f3='bone_b42', f3b='bone_b50',
             bc='bone_b14', b1='bone_b23', b2='bone_b32', g='bone_b37', e1='bone_b46', e1b='bone_b53', e2='bone_b44', e2b='bone_b51', e3='bone_b45', e3b='bone_b52',
             t1='bone_b10', t1b='bone_b20', t1c='bone_b29', t2='bone_b8', t2b='bone_b18', t2c='bone_b27', t3='bone_b9', t3b='bone_b19', t3c='bone_b28',
             u1='bone_b6', u1b='bone_b16', u1c='bone_b25', u2='bone_b7', u2b='bone_b17', u2c='bone_b26', u3='bone_b5', u3b='bone_b15', u3c='bone_b24')
SIDES = tuple((a, b) for a, b in (('ac', 'bc'), ('a1', 'b1'), ('a2', 'b2'), ('h', 'g'), ('f1', 'e1'), ('f1b', 'e1b'), ('f2', 'e2'), ('f2b', 'e2b'), ('f3', 'e3'), ('f3b', 'e3b'),
                                  ('t1', 'u1'), ('t1b', 'u1b'), ('t1c', 'u1c'), ('t2', 'u2'), ('t2b', 'u2b'), ('t2c', 'u2c'), ('t3', 'u3'), ('t3b', 'u3b'), ('t3c', 'u3c')))
T_LEATHER = S.table([(0, (6, 3, 8)), (52, (30, 15, 24)), (104, (66, 36, 40)), (152, (108, 66, 58)), (200, (158, 112, 90)), (255, (226, 190, 156))])
FINGERS = (([(27, 37.5, 55), (31, 34.0, 42), (34, 32.5, 30), (32, 33.0, 21)], 'f1', 'f1b', (5.4, 3.4)), ([(33, 47.0, 53), (39, 47.6, 40), (42, 47.6, 28), (39, 47.0, 17)], None, None, (5.6, 3.5)),
           ([(30, 56.0, 53), (35.5, 60.0, 39), (38, 61.0, 27), (35, 60.0, 16)], 'f2', 'f2b', (5.5, 3.4)), ([(15.5, 56.5, 53), (17.5, 60.5, 39), (19, 61.0, 28), (19, 59.0, 18)], 'f3', 'f3b', (5.3, 3.3)))
ARMS = (('t1', 't1b', 't1c', (.20, .60), [(-24, 14, 154), (-32, 30, 160), (-32, 52, 172), (-28, 78, 174), (-23, 108, 163), (-20, 142, 144), (-16, 178, 128), (-10, 204, 124), (-4, 220, 134)], 9.4),
        ('t2', 't2b', 't2c', (.22, .56), [(-18, 10, 168), (-26, 20, 184), (-25, 40, 206), (-25, 66, 220), (-27, 98, 220), (-29, 128, 210), (-31, 160, 200), (-30, 188, 202), (-26, 204, 216)], 9.0),
        ('t3', 't3b', 't3c', (.30, .68), [(-24, 16, 138), (-34, 32, 137), (-37, 54, 140), (-40, 78, 131), (-44, 102, 112), (-47, 124, 96), (-46, 142, 90), (-40, 154, 97)], 8.4))


def side(s):
    return lambda pts: [(x, y * s, z) for x, y, z in pts]


def bend(B, f, g, t0=.36):
    """a finger's shares from its root to its tip"""
    if f is None:
        return lambda t: {B['f1']: .4 * min(1, t * 3), B['f2']: .6 * min(1, t * 3), B['h']: 1 - min(1, t * 3)} if t < t0 else {B['f1b']: .4, B['f2b']: .6}
    return along((0, B['h']), (.14, B[f]), (t0, B[f]), (t0 + .16, B[g]))


# --------------------------------------------------------------------------- bodies
def body_clay(B, T):
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in SIDES}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    c.path([(8, 0, 100), (4, 0, 82), (8, 0, 62), (2, 0, 44), (8, 0, 27), (22, 0, 13), (36, 0, 12)], K.shape((0, 19), (.25, 14), (.5, 9.6), (.78, 5), (1, .6)),
           along((.04, B['low']), (.18, T[0]), (.42, T[1]), (.66, T[2]), (.88, T[3])), 5, n=14)
    c.add((8, 0, 100), (12, 0, 116), 19, 24, along((.1, B['low']), (.7, B['chest'])), 6, flat=wide(1.08))
    c.add((13, 0, 120), (9, 0, 139), 26, 27, one('chest'), 7, flat=wide(1.08))
    c.add((-5, 0, 132), (-1, 0, 150), 19, 18, one('chest'), 8, flat=wide(1.4))
    c.add((16, 0, 146), (38, 0, 157), 16, 11.5, along((.1, B['chest']), (.6, B['neck']), (1, B['n2'])), 6, flat=wide(1.14))
    c.add((38, 0, 157), (52, 0, 163), 11.5, 10.5, along((.2, B['n2']), (1, B['head'])), 4)
    pair((29, 12, 129), (27, 17, 122), 10.6, 10, one('chest'), k=4)                                # breast
    pair((29, 6.6, 108), (24, 6.4, 98), 7.4, 6.4, along((.2, B['chest']), (.9, B['low'])), k=3.4)
    pair((25, 6.2, 95), (20, 6.0, 87), 6.2, 5.4, one('low'), k=3)
    pair((16, 19, 112), (12, 17, 98), 8, 7, along((.2, B['chest']), (.9, B['low'])), k=4)
    # shoulders and arms
    pair((6, 18, 150), (15, 35, 152), 14, 14.5, along((.1, B['chest']), (.5, B['ac']), (1, B['a1'])), k=7)
    pair((17, 41, 149), (13, 44.5, 123), 13.6, 10.2, one('a1'), k=5)
    pair((22, 45, 142), (19, 47, 129), 7.6, 6.4, one('a1'), k=3.6)
    pair((13, 44.5, 121), (17, 46, 96), 9.8, 11.2, along((0, B['a1']), (.28, B['a2'])), k=4)
    pair((17, 46, 96), (23, 46.6, 66), 11.0, 7.0, along((.6, B['a2']), (1, B['h'])), k=4)
    pair((23, 46.6, 62), (24.5, 47, 52), 8.0, 9.6, one('h'), k=3.4, flat=((0, 1, 0), 1.28))
    for pts, f, g, r in FINGERS:
        W, q = bend(B, f, g), F.curve(pts, 6)
        for i in range(6):
            a, b = i / 6.0, (i + 1) / 6.0
            pair(q[i], q[i + 1], r[0] + (r[1] - r[0]) * a, r[0] + (r[1] - r[0]) * b, lambda t, a=a, b=b, W=W: W(a + (b - a) * t), k=2.4 if i == 0 else 1.6)
        pair(q[2], K.add(q[2], (0, .01, 0)), r[0] * 1.0, r[0] * 1.0, W(.36), k=1.0)
    # ribs and sinews, painted only
    for i in range(4):
        z = 124 - 6.5 * i
        c.path([(38 - 1.6 * i, 5, z - 4), (32 - 1.4 * i, 18, z), (12, 29 - i, z + 7)], K.shape((0, .8), (.4, 1.9), (1, .8)), None, 1.6, None, how='fine', n=4)
    for i in range(3):
        c.path([(24 - 4 * i, 54 - i, 140), (22 - 4 * i, 55, 118), (24 - 4 * i, 57 - i, 92)], K.shape((0, .6), (.4, 1.5), (1, .6)), None, 1.4, None, how='fine', n=4)
    return c


def body_paint(B, T):
    c = body_clay(B, T)
    lines = []
    for pts, w in (([(40, 3, 134), (39, 9, 124), (34, 20, 118), (20, 30, 124), (14, 40, 136)], .8), ([(40, 3, 134), (38, 2, 118), (36, 5, 104), (30, 3, 92), (18, 4, 76), (18, 2, 60), (10, 3, 44)], .75),
                   ([(34, 20, 118), (28, 21, 104), (18, 18, 92), (10, 12, 76), (12, 8, 58)], .55), ([(16, 54, 146), (24, 54, 130), (24, 53, 116), (28, 55, 98), (30, 54, 78), (32, 53, 62)], .75),
                   ([(6, 50, 140), (4, 53, 122), (8, 56, 100), (16, 55, 80), (18, 56, 62)], .6), ([(32, 53, 62), (40, 54, 50), (43, 61, 38), (43, 62, 27)], .5), ([(32, 53, 62), (42, 47, 48), (46, 47.6, 34), (46, 47, 24)], .5),
                   ([(32, 46, 64), (33, 36, 50), (38, 32, 38), (38, 32, 28)], .45), ([(18, 56, 62), (12, 62, 50), (15, 66, 38), (17, 65, 26)], .45), ([(14, 40, 136), (22, 30, 146), (30, 14, 158)], .5)):
        lines.append((S.traced(c, pts, 34), lambda f, w=w: w * (1.2 - .65 * f)))
    return S.Void(c, {'skin': S.tone(S.T_NIGHT, S.T_VIOLET, .84, 'flesh', 1.9, .5)}, C.Wires(lines), .8, None, (2.4, 7.4, 17.0), 1.5, 1.8, (128, 120, 255), .5, (4, 100, .5))


def arms_clay(B):
    """the arms of shadow: they wither towards their tips and carry hooks"""
    c = C.Clay()
    other = {B[a]: B[b] for a, b in SIDES}
    for a, b, d, (m, n), pts, r in ARMS:
        W = along((0, B[a]), (m, B[b]), (n, B[d]))
        q = F.curve(pts, 16)
        R = K.shape((0, r), (.16, r * .82), (.45, r * .74), (.75, r * .48), (1, .5))
        for i in range(16):
            f, g = i / 16.0, (i + 1) / 16.0
            c.pair(q[i], q[i + 1], R(f), R(g), lambda t, f=f, g=g, W=W: W(f + (g - f) * t), 2.6, mirror=other)
        for i in (3, 5, 7, 9, 11):                          # knots, like the joints of a spine
            c.pair(K.add(q[i], (0, 0, R(i / 16.0) * .45)), K.add(q[i], (0, .01, R(i / 16.0) * .5)), R(i / 16.0) * .74, R(i / 16.0) * .74, W(i / 16.0), 1.8, mirror=other)
    return c


def arms_paint(B):
    c = arms_clay(B)
    lines = []
    for _, _, _, _, pts, r in ARMS:
        q = F.curve(pts, 16)
        for s, w in ((1, .55), (-1, .42)):
            lines.append((S.traced(c, [K.add(p, (r * .9 * s, 0, r * (.3 if i % 2 else -.35) * (1 - i / 17.0))) for i, p in enumerate(q)][::2], 34), lambda f, w=w: w * (1.25 - .8 * f)))
    return S.Void(c, {'skin': S.tone(S.T_NIGHT, S.T_VIOLET, .62, 'scale', 2.6, .35)}, C.Wires(lines), .8, None, (2.2, 6.4, 14.0), 1.8, 1.6, (128, 120, 255), .45)


def mantle_clay():
    """hide that hangs from his back in heavy folds"""
    c, W = C.Clay(), {0: 1.0}
    w = ((0, 1, 0), 1.36)
    c.add((-3, 0, 151), (-1, 0, 134), 21.5, 26, W, 6, 'robe', w)
    c.add((-1, 0, 132), (-3, 0, 100), 26.5, 24, W, 8, 'robe', w)
    c.add((-3, 0, 100), (-13, 0, 40), 24, 26, W, 8, 'robe', w)
    c.add((4, 0, 148), (34, 0, 157), 21.5, 15.5, W, 6, 'robe', ((0, 1, 0), 1.26))                   # up to the neck, where the helm begins
    rnd = random.Random(3)
    for i in range(7):
        a0 = 100 + 13 * i + rnd.uniform(-2.5, 2.5)
        pts = []
        for z, r, x in ((150, 23, -3), (126, 27, -1), (100, 25, -3), (70, 26, -8), (36, 28, -14)):
            b = math.radians(a0 + rnd.uniform(-2.0, 2.0))
            pts.append((x + r * math.cos(b), max(.4, 1.36 * r * math.sin(b)), z))
        for s in (1, -1):
            c.path(side(s)(pts), K.shape((0, .4), (.3, 1.7), (1, 3.4)), W, 3.6, 'robe', n=8)
    return c


def mantle_paint():
    c = mantle_clay()
    ring = lambda f, n=40: S.traced(c, [(-6 + 42 * math.cos(math.radians(a)), 46 * math.sin(math.radians(a)), f(a)) for a in (70 + 220.0 * i / n for i in range(n + 1))], 3 * n)
    gold = [(ring(lambda a: 128 + 5 * math.sin(math.radians(a * 6))), .7), (ring(lambda a: 122 + 5 * math.sin(math.radians(a * 6))), .5), (ring(lambda a: 61.0), .7)]
    lit = []
    for i in range(12):                                     # signs burnt into the hide above its hem
        a = 75 + 210.0 * (i + .5) / 12
        P = lambda da, dz: (-8 + 40 * math.cos(math.radians(a + da)), 46 * math.sin(math.radians(a + da)), 70 + dz)
        q = ([(0, 5), (4, 0), (0, -5), (-4, 0), (0, 5)], [(-3, 4), (3, 1), (-3, -2), (3, -5)], [(0, 5), (0, -5)], [(-4, 3), (0, -3), (4, 3)])[i % 4]
        lit.append((S.traced(c, [P(*x) for x in q], 8 * (len(q) - 1)), .42))
    tone = {'robe': S.tone(T_LEATHER, S.T_DUSK, .86, 'cloth', 1.5)}
    return Hide(c, tone, C.Wires(lit, 4.0), C.Wires(gold, 5.0))


class Hide(S.Void):
    """thick hide: a grain of creases, scars, a worn edge"""

    def __init__(self, clay, tones, lit, gold):
        S.Void.__init__(self, clay, tones, None, 0.0, lit, (2.0, 6.0, 14.0), 1.4, 1.6, (150, 130, 255), .3, (30, 110, .85), None, gold)

    def last(self, p, m, tag, tags, c, g, light, open_):
        d1, d2, own, _ = C.cell(p[0] * .34, p[1] * .34, p[2] * .24)
        k = .82 + .30 * own - .34 * (1 - C.step(.02, .16, d2 - d1))
        c = tuple(x * k for x in c)
        return S.Void.last(self, p, m, tag, tags, c, g, light, open_)


# --------------------------------------------------------------------------- steel
STEEL = 'war3mapImported\\Void\\NhallishSteel.blp'
OLD = 'Nhallish.blp'


def steel_picture():
    """the armour sheet of the race in grey steel"""
    import vd_art as A
    Image = A._pil()[0]
    im, _ = V.picture()
    r, g, b = im.convert('RGB').split()
    lum = im.convert('L')
    dark = [(0, (8, 8, 14)), (30, (30, 30, 42)), (64, (70, 72, 88)), (110, (122, 126, 142)), (170, (184, 188, 200)), (255, (244, 246, 252))]
    out = Image.merge('RGB', [lum.point([int(max(0, min(255, c[i]))) for c in (C.look(S.table(dark), v * 1.12) for v in range(256))]) for i in range(3)])
    warm = Image.eval(Image.merge('L', [r]), lambda v: v)
    from PIL import ImageChops
    trim = ImageChops.subtract(warm, b).point([min(255, v * 5) for v in range(256)])                 # what was bronze stays a little warm
    return Image.composite(Image.blend(out, im.convert('RGB'), .45), out, trim).convert('RGBA')


# --------------------------------------------------------------------------- the hero
def nhallish(data):
    from PIL import Image
    # three seconds of agony of which the game showed nothing, then the helm falls: all of it in the three seconds of a hero
    data = VF.warp(VF.opened(data, 'Death'), 'Death', [(0, 0), (3000, 2000), (4300, 3000)])
    k = S.Suit(data, 'Nhallish')
    B, L = k.bones(BONES), k.life
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in SIDES}
    k.vis = 3
    k.b.keep += [2, 4]                                      # the shroud of his end, the light on the ground
    old = k.b.m.geos[3]
    T = [k.limb('NhalTail1', L.sway((0, 1, 0), 5, 3300), on=B['low'], at=(5, 0, 88))]
    T.append(k.limb('NhalTail2', L.sway((1, 0, 0), 8, 2900, .8), on=T[0], at=(7, 0, 66)))
    T.append(k.limb('NhalTail3', L.sway((0, 1, 0), 10, 2500, 1.7), on=T[1], at=(3, 0, 46)))
    T.append(k.limb('NhalTail4', L.sway((1, 0, 0), 14, 2100, 2.6), on=T[2], at=(8, 0, 27)))
    # ---- what stays of the old model: helm, jaws, shoulder plates and their spikes
    ps = KB.pieces(old)
    keep = []
    for q in ps[1:]:
        g = part_of(old, q)
        keep.append(PN.refine(g, 50.0, 9.0, 2) if len(q) > 60 else g)
    k.put('old', KB.join(*keep))
    k.own['old'] = lambda: k.layers([(0, 0x0, OLD, None, None), (3, 0x3, S.RIM, None, .30)])
    k.own['mail'] = lambda: k.layers([(0, 0x0, STEEL, None, None), (3, 0x1, V.MAILLIT, None, None)])
    im = steel_picture()
    k.pics[STEEL] = (im, Image.new('L', im.size, 255))
    # ---- the body and the arms of shadow
    c, ac, mc = body_clay(B, T), arms_clay(B), mantle_clay()
    care = lambda p: 2.4 if p[2] < 66 and p[1] > 26 else 1.3 if p[0] > 10 and 90 < p[2] < 140 else 1.0
    half = c.mesh(2.3, 2300, True, None, care, 1)
    arms = ac.mesh(2.5, 1150, True, lambda p: p[1] > 9, None, 1)
    hang = lambda p: mantle_shares(p, B, T)
    mantle = C.draped(mc, [173.2, 171, 167, 161, 153, 144, 133, 121, 108, 95, 82, 70, 58, 48, 40], opened, lambda z: (6.0 - 9.0 * C.step(150, 100, z) - 8.0 * max(0.0, (100 - z) / 60.0) if z < 172 else 0.0, 0.0), hang)
    ragged(mantle, 15, 18, 13)
    free = [mantle.P[i * 18] for i in range(4, 15)]
    skin = C.Skin([(half, 'vd_nhallish', 'body_paint', (B, T), 1.0), (arms, 'vd_nhallish', 'arms_paint', (B,), .62), (mantle, 'vd_nhallish', 'mantle_paint', (), .74)], 512).lay()
    k.put('skin', C.both(half, other))
    k.put('skin', C.both(arms, other))
    m2 = C.both(mantle)
    k.put('skin', m2)
    inner = m2.copy()
    inner.P = [K.add(p, n, -.9) for p, n in zip(m2.P, m2.N)]
    inner.N = [tuple(-x for x in n) for n in m2.N]
    inner.T = [(t[0], t[2], t[1]) for t in m2.T]
    k.put('skin_in', inner)
    k.skin('skin', skin, True, rim=.42)
    # ---- a rope of steel along the free edge of the mantle
    for s in (1, -1):
        edge = side(s)(free)
        K.tube(k, 'mail', K.Line(edge, 60), lambda f: [(1.5 * x, 1.5 * y) for x, y in K.ROUND], lambda f, g: V.uv('band', f, .1 + .8 * K.wave(g)), hang, (1, 0, 0), 22, 60)
    # ---- armour
    for s, q_ in ((1, 'a'), (-1, 'b')):
        m = side(s)
        A1, A2, HN = one('a1' if s > 0 else 'b1'), one('a2' if s > 0 else 'b2'), one('h' if s > 0 else 'g')
        of = (lambda W: W) if s > 0 else (lambda W: (lambda t: {other.get(b, b): v for b, v in W(t).items()}))
        V.cuff(k, m([(16.8, 46, 101)])[0], m([(21.4, 46.6, 72)])[0], 13.6, 9.8, A2, 1.24, (1, 0, 0), 14)
        V.band(k, m([(15.5, 43.5, 133)])[0], m([(-.12, .10, -1)])[0], 12.8, 5.0, 1.0, A1, 14)
        for p0, p1, p2, w in (((15, 57, 96), (13, 66, 104), (6, 72, 114), 4.2), ((14, 57, 86), (12, 65, 91), (6, 71, 98), 3.6), ((4, 47, 100), (-6, 49, 108), (-12, 50, 120), 4.0), ((8, 48, 84), (0, 50, 90), (-5, 51, 99), 3.4)):
            S.claw(k, m([p0, p1, p2]), K.shape((0, w * .74), (.4, w * .56), (1, .08)), A2, 'bone', (1, 0, 0))
        for pts, f, g, r in FINGERS:                         # talons
            W = of(bend(B, f, g))(1.0)
            p0 = pts[-1]
            S.claw(k, m([K.add(p0, (0, 0, 2.5)), K.add(p0, (-1.5, 0, -6)), K.add(p0, (-6, -1.0, -13))]), K.shape((0, 3.7), (.4, 2.6), (1, .1)), W, 'bone', (1, 0, 0))
        k.glint(m([(25, 47, 40)])[0], 17.0, HN)
        K.cluster(k, m([(4, 56, 172)])[0], m([(-.45, .45, .8)])[0], 21, 4.2, 5, A1, 21, .7)
        # chains from the shoulder plates to the belt
        K.chain(k, m([(30, 38, 142)])[0], m([(36, 13, 104)])[0], one('chest'), 7.0, 1.3, 7.0)
        for a, b, d, (mm, nn), pts, r in ARMS:               # hooks at the ends of the shadow, thorns on its joints
            W = of(along((0, B[a]), (mm, B[b]), (nn, B[d])))
            q = F.curve(pts, 16)
            S.claw(k, m([q[14], K.add(q[16], (2, 1, 3)), K.add(q[16], (9, -6, 16))]), K.shape((0, r * .34), (.45, r * .30), (1, .1)), W(1.0), 'vein', (1, 0, 0))
            for i in (4, 6, 8, 10):
                R = r * (.86 - .04 * i)
                S.thorn(k, m([K.add(q[i], (0, 0, R * .5)), K.add(q[i], (-3, 4, R * 1.5)), K.add(q[i], (-8, 10, R * 2.3))]), K.shape((0, R * .42), (1, .2)), K.shape((0, R * .2), (1, .2)), W(i / 16.0), (1, 0, 0), 4)
    V.band(k, (10.5, 0, 97), (.06, 0, 1), 21.5, 9.0, 1.6, along((.4, B['low']), (1, B['chest']))(.3), 18, 1.10)
    V.boss(k, (33.0, 0, 97), (1, 0, .05), 7.4, one('low'), .5, 14)
    # ---- a back of steel: lames over the hump, a thorn out of each
    ridge = K.Line([(46, 0, 165), (36, 0, 172), (23, 0, 175.5), (8, 0, 172.5), (-8, 0, 167), (-20, 0, 157), (-26.5, 0, 144), (-28.5, 0, 129), (-29, 0, 112)], 60)
    for i in range(8):
        a, b = i / 8.2, min(1.0, (i + 1.35) / 8.2)
        w = (9.5, 12.5, 15.0, 17.0, 17.5, 16.0, 13.5, 10.5)[i]
        V.laid(k, mc, [ridge.at(a), ridge.at((a + b) / 2), ridge.at(b)], K.shape((0, w), (.55, w * .94), (1, w * .52)), (0, 1, 0), one('chest' if i > 1 else 'neck'), 1.5 + .35 * (8 - i) / 8.0, 'lame' if i % 2 else 'mail', 8, 4, puff=1.6)
        p, _, o, _ = ridge.frame((a + b) / 2, (-.55, 0, .83))
        l = (8, 12, 17, 22, 25, 25, 21, 16)[i]
        t = (2.2, 2.9, 3.7, 4.4, 4.8, 4.8, 4.2, 3.5)[i]
        S.claw(k, [K.add(p, o, 1.0), K.add(K.add(p, o, l * .55), (-l * .20, 0, .10 * l)), K.add(K.add(p, o, l * .92), (-l * .55, 0, l * .40))], K.shape((0, t), (.35, t * .74), (1, .08)), one('chest' if i > 1 else 'neck'), 'bone', (0, 1, 0))
    # ---- cloth, lantern, light
    stem = along((.0, B['low']), (.12, T[0]), (.40, T[1]), (.68, T[2]), (.9, T[3]))
    fall = S.fall(98, 14, stem)
    S.sash(k, [(32.5, 0, 95), (36, 0, 80), (31, 0, 60), (34, 0, 38)], K.shape((0, 9.0), (.6, 10.4), (1, 8.4)), fall, (0, 1, 0), (.02, .92), .22, 2.2)
    for i, (deg, l) in enumerate(((30, 56), (56, 66), (82, 52), (-30, 60), (-56, 54), (-82, 64))):
        a = math.radians(deg)
        o = (math.cos(a), math.sin(a))
        q = lambda r, z: (10 + o[0] * r, o[1] * r * 1.08, z)
        S.rag(k, [q(20.5, 95), q(25, 95 - .25 * l), q(21, 95 - .6 * l), q(24, 95 - l)], K.shape((0, 7.2), (.5, 8.4), (1, 7.4)), fall, (-o[1], o[0], 0), seed=60 + i, wave_=2.0, cols=3)
    lamp = k.limb('NhalLamp', L.sway((1, 0, 0), 7, 2600), on=B['low'], at=(22, -27, 92))
    K.chain(k, (22, -25, 95), (22, -28, 78), {lamp: 1.0}, 6.0, 1.2, 0.0)
    lantern(k, (22, -28, 64), {lamp: 1.0})
    k.glint((64, 0, 160), 15.0, one('head'))                # the breath of the maw
    k.burst('Death', 1450, 2000, 2650, (12, 0, 125), 125, B['chest'])
    k.portrait(BONES['head'], (50, 0, 170), 116, 17, -2)
    return k.finish(), k.pics, {'clay': c, 'arms': ac, 'mantle': mc}


def part_of(g, tris):
    """the triangles `tris` of g as a body of their own"""
    at, r = {}, KB.Geo()
    for t in tris:
        for i in g.T[t]:
            at.setdefault(i, len(at))
    r.P, r.N, r.UV, r.W = [[l[i] for i in at] for l in (g.P, g.N, g.UV, g.W)]
    r.T = [tuple(at[i] for i in g.T[t]) for t in tris]
    r.lod = r.mat = 0
    return r


def opened(z):
    """the angles of the mantle at a height: closed at the neck, open before the breast"""
    a = 2.0 + 74.0 * C.step(156, 122, z)
    return [a + (180.0 - a) * i / 17 for i in range(18)]


def mantle_shares(p, B, T):
    f = C.step(118, 98, p[2]) if p[2] > 98 else 1.0
    if p[2] > 98:
        return {B['chest']: 1 - f, B['low']: f} if f > 0 else {B['chest']: 1.0}
    q = along((.0, B['low']), (.35, T[0]), (.9, T[1]))((98 - p[2]) / 58.0)
    return q


def ragged(g, rows, cols, seed):
    """tears the lower edge of a draped cloth"""
    rnd = random.Random(seed)
    for j in range(cols):
        up = (0.0, 9.0, 2.0, 14.0, 4.0, 8.0)[j % 6] + rnd.uniform(-2, 3)
        for r, share in ((rows - 1, 1.0), (rows - 2, .35)):
            i = r * cols + j
            p, q = g.P[i], g.P[i - cols]
            f = min(.92, up * share / max(1.0, q[2] - p[2]))
            g.P[i] = K.mix(p, q, f)


def lantern(k, c, W):
    """a cage of steel with a soul in it"""
    x, y, z = c
    for dz, r in ((11.0, 6.4), (-9.0, 7.4)):
        S.hoop(k, (x, y, z + dz), (0, 0, 1), r, 1.3, W, 12, 1.4)
    for i in range(5):
        a = 2 * math.pi * i / 5
        o = (math.cos(a), math.sin(a))
        K.bar(k, [(x + 6.4 * o[0], y + 6.4 * o[1], z + 11), (x + 9.0 * o[0], y + 9.0 * o[1], z + 1), (x + 7.4 * o[0], y + 7.4 * o[1], z - 9)], 1.0, W, (o[0], o[1], 0), 5)
    K.lathe(k, 'fit', (x, y, 0), [(.4, z + 18, 0.0), (3.0, z + 15.5, .3), (7.0, z + 11.5, .8), (6.0, z + 10.5, 1.0)], W, 10, 'bronze')
    K.lathe(k, 'fit', (x, y, 0), [(7.6, z - 8.6, 0.0), (6.0, z - 11.5, .3), (2.2, z - 14, .7), (.3, z - 19, 1.0)], W, 10, 'bronze')
    S.gem(k, (x, y, z + 1), (0, 0, 1), 12.0, 3.4, W, 8, 6, 'soul')
    k.glint((x, y, z + 1), 15.0, W)
