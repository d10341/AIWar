"""The Void's dragons, modelled anew on the skeletons of the old models (vd_flesh.py, vd_clay.py): the drake whose wings
are a night sky, and the long nether dragon. Each function takes the old model and returns (new model, {texture path:
(image, mask)}, notes)."""
import math
import random

import forge as F
import kitbash as KB
import vd_art as A
import vd_beasts as D
import vd_clay as C
import vd_fall as VF
import vd_flesh as S
import vd_kit as K
import vd_mail as V

UP = (0.0, 0.0, 1.0)
along, side = S.along, D.side


def wing(k, fingers, W, rows=6, cols=4, v=(0.0, 1.0), u=None, sag=0.0, thick=None, region='hide', edge=.0):
    """skin between curved fingers: lines from the arm to the torn edge; thick: the fingers themselves, a radius over 0..1"""
    lines = [K.Line(q) for q in fingers]
    for i in range(len(lines) - 1):
        m = []
        for f in range(rows + 1):
            t = f / float(rows)
            a, b = lines[i].at(t), lines[i + 1].at(t)
            m.append([K.add(K.mix(a, b, g / float(cols)), UP, -sag * math.sin(math.pi * g / cols) * t) for g in range(cols + 1)])
        S.membrane(k, m, W, 0, 'wing', v, False, u or ((0, 1) if i % 2 == 0 else (1, 0)))
    if thick:
        for l, r in zip(lines, thick):
            if r:
                K.horn(k, [l.at(f / 6.0) for f in range(7)], r, W, 6, 5, UP, region)


# --------------------------------------------------------------------------- Void Drake
DRAKE = dict(chest='Bone01', neck='Bone02', head='Bone03', jaw='Bone04', a1='Bone11', a2='Bone12', a3='Bone13', a4='Bone14', b1='Bone15', b2='Bone16', b3='Bone17', b4='Bone18',
             t1='Bone19', t2='Bone20', t3='Bone21', t4='Bone22', t5='Bone23')
DRAKE_SIDE = (('a1', 'b1'), ('a2', 'b2'), ('a3', 'b3'), ('a4', 'b4'))
DRAKE_TAIL = [(-20, 0, 4), (-34, 0, 6), (-50, 0, 7.5), (-66, 0, 8), (-82, 0, 9), (-98, 0, 10), (-114, 0, 11)]
DRAKE_NECK = [(10, 0, 5), (22, 0, 8), (35, 0, 12), (49, 0, 14)]


def drake_clay(B):
    """a lean wyvern in flight: deep chest, long neck, hind legs folded under it"""
    c = C.Clay()
    other = {B[a]: B[b] for a, b in DRAKE_SIDE}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    c.add((15, 0, 4), (-7, 0, 3), 14.0, 11.5, along((.0, B['chest'])), 6, flat=wide(1.14))
    c.add((17, 0, -3), (-2, 0, -3.5), 10.5, 8.0, along((.0, B['chest'])), 5, 'belly', flat=wide(.92))
    c.add((-6, 0, 3), (-26, 0, 5), 11.0, 8.0, along((.2, B['chest']), (1, B['t1'])), 6, flat=wide(1.12))
    c.add((-4, 0, -2), (-24, 0, 1), 8.6, 5.8, along((.2, B['chest']), (1, B['t1'])), 4, 'belly')
    c.path(DRAKE_TAIL, K.shape((0, 8.6), (.3, 5.8), (.65, 3.2), (1, .9)), along((.02, B['t1']), (.22, B['t2']), (.42, B['t3']), (.60, B['t4']), (.80, B['t5'])), 3, flat=wide(1.06), n=8)
    c.path(DRAKE_NECK, K.shape((0, 12), (.35, 9.0), (1, 7.0)), along((.05, B['chest']), (.42, B['neck']), (1, B['head'])), 5, n=6)
    c.path([(16, 0, -2), (26, 0, 4), (37, 0, 8.4), (47, 0, 10.6)], K.shape((0, 8.5), (.4, 6.4), (1, 5.2)), along((.1, B['chest']), (.5, B['neck']), (1, B['head'])), 3, 'belly', n=5)
    # what moves the wings, and their arms
    pair((4, 8, 8), (10, 15, 9.5), 10.5, 8.0, along((0, B['chest']), (1, B['a1'])), k=6)
    pair((11, 14, 9.5), (5, 32, 9.5), 7.2, 5.4, along((.1, B['a1']), (.85, B['a1']), (1, B['a2'])), k=4)
    pair((4, 33, 9.5), (20, 57, 9.5), 5.4, 3.9, along((.0, B['a2']), (.9, B['a2']), (1, B['a3'])), k=3)
    pair((21, 58, 9.5), (24, 62, 9.5), 4.3, 3.6, along((0, B['a3'])), k=2.5)
    # hind legs
    pair((-14, 7, 0), (-5, 14, -8), 7.6, 5.6, along((0, B['chest']), (1, B['t1'])), k=5)
    pair((-5, 14, -8), (-26, 15, -12), 5.0, 3.2, along((0, B['t1'])), k=2.5)
    pair((-26, 15, -12), (-34, 15, -15), 3.6, 3.4, along((0, B['t1'])), k=2)
    for y in (11, 15, 19):
        pair((-34, 15, -15), (-44, y, -17), 2.4, 1.8, along((0, B['t1'])), k=1.4)
    for i in range(4):                                      # ribs, only painted
        c.path([(6 - 7 * i, 9, 9), (2 - 7 * i, 13, 2), (-2 - 7 * i, 9, -6)], K.shape((0, .5), (.5, 1.1), (1, .4)), None, 1.0, None, how='fine', n=4)
    return c


def drake_paint(B):
    c = drake_clay(B)
    lines = []
    for pts, w in (([(46, 7, 14), (28, 8, 9), (12, 14, 4), (-8, 13, 2), (-28, 8, 5), (-56, 5, 8), (-90, 2, 9.5)], .95), ([(8, 14, 16), (8, 24, 14), (6, 34, 14), (14, 48, 13), (22, 59, 12)], .75), ([(-8, 10, -4), (-4, 18, -9), (-20, 18, -11), (-32, 17, -14)], .6)):
        lines.append((S.traced(c, pts, 34), lambda f, w=w: w * (1.1 - .55 * f)))
    under = [[(52, 0, 6), (38, 0, 3), (26, 0, -3), (16, 0, -14), (-4, 0, -12), (-26, 0, -6), (-60, 0, 2), (-114, 0, 8)]]
    return S.Void(c, {'skin': S.tone(S.T_NIGHT, S.T_BLUE, .82, 'scale', 2.5, .45), 'belly': S.tone(S.T_VIOLET, S.T_BELLY, .92, 'scute', 3.4, .5)}, C.Wires(lines), .8, None, (1.6, 4.6, 11.0), 1.0, 1.0, (128, 176, 255), .45, None, S.Rows(*under))


DRAKE_HEAD = (1.12, 1.0, .96, .92, ('T_NIGHT', 'T_BLUE', .95, 'scale', 1.9, .45), (128, 176, 255))


def drake(data):
    k = S.Suit(data, 'Drake')
    B, L = k.bones(DRAKE), k.life
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in DRAKE_SIDE}
    k.vis = 0
    k.move = KB.shift((0, 0, 0), (0, -1.4, 0))              # the old skeleton stands a little to the right
    c = drake_clay(B)
    H, J = B['head'], B['jaw']
    body = c.mesh(1.7, 1250, True, None, lambda p: 1.5 if p[1] > 14 else 1.0, 1)
    skull, jaw = D.dragon_head(H, J, *DRAKE_HEAD[:4])
    h, j = skull.mesh(1.15, 460, True, None, lambda p: 1.8 if p[0] > 0 else .7), jaw.mesh(1.15, 190, True)
    skin = C.Skin([(body, 'vd_dragons', 'drake_paint', (B,), 1.0), (h, 'vd_beasts', 'dragon_skin', (H, J, 0, DRAKE_HEAD), 1.7), (j, 'vd_beasts', 'dragon_skin', (H, J, 1, DRAKE_HEAD), 1.5)], 512).lay()
    k.put('skin', C.both(body, other))
    k.skin('skin', skin, True, rim=.55)
    # ---- the head
    W = {H: 1.0}
    head = S.Stage()
    head.put('skin', C.both(h))
    head.put('skin', C.both(j))
    D.dragon_teeth(head, H, J, 1.12, 1.0, 6, .9)
    for s in (1, -1):
        m = side(s)
        S.eye(head, (15.9, 6.9 * s, 5.2), (.5, .8 * s, .34), 2.2, W)
        for i, (q, r) in enumerate((([(-3, 5.8, 9.0), (-13, 9.0, 15.0), (-28, 10.0, 18.5)], 2.9), ([(-7, 7.8, 5.0), (-17, 12.4, 7.5), (-29, 14.4, 10)], 2.3), ([(-7, 8.2, -1.0), (-16, 13.0, -1.5), (-25, 15.0, .5)], 1.9), ([(2, 7.4, -7), (-6, 11.5, -10), (-14, 12.5, -10)], 1.5))):
            K.horn(head, m(q), K.shape((0, r), (.5, r * .62), (1, .1)), W if i < 3 else {J: 1.0}, 5, 5, UP, 'bone')
        S.fin(head, m([(-4, 7.4, 8), (-7.5, 8.2, 3.5), (-7, 8.0, -2), (-3, 7.4, -7)]), m([(-23, 13.5, 16), (-28, 18, 7), (-25, 18, -4), (-13, 14, -13)]), W, .8, 2, 2, (.3, 1.0), over=1.08)
    for i, (x, z, l) in enumerate(((13, 8.4, 4), (6, 10.6, 7), (-1, 11.6, 10))):
        K.crystal(head, (x, 0, z - 1), (x - l * .9, 0, z + l), 1.3 + .25 * i, W, 3 + i, 5)
    head.place(k, KB.shift((0, 0, 0), (50, 0, 15), 1.0, KB.axis_rot((0, 1, 0), 4)))
    # ---- wings: a night sky between long fingers
    for s in (1, -1):
        m = side(s)
        a1, a2, a3, a4 = [B[n if s > 0 else dict(DRAKE_SIDE)[n]] for n in ('a1', 'a2', 'a3', 'a4')]
        stops = [(8, B['chest']), (17, a1), (29, a1), (38, a2), (53, a2), (64, a3), (82, a3), (98, a4), (150, a4)]
        share = along(*[(y / 150.0, b) for y, b in stops])
        w = lambda p, share=share: share(min(1.0, abs(p[1]) / 150.0))
        arm = [(22, 58, 10), (5, 33, 10), (9, 12, 10)]
        f1 = [(23, 60, 10), (26, 82, 11), (17, 110, 10), (-6, 138, 7)]
        f2 = [(22, 60, 10), (12, 84, 10.5), (-10, 108, 9), (-40, 122, 5)]
        f3 = [(21, 59, 10), (2, 77, 10.5), (-24, 91, 9), (-58, 96, 4)]
        f4 = [(20, 58, 10), (-7, 65, 10), (-34, 68, 8), (-66, 66, 3.5)]
        f5 = [(5, 34, 10), (-14, 38, 9.5), (-36, 40, 8), (-60, 38, 4)]
        f6 = [(6, 13, 9), (-10, 11, 8), (-28, 9.5, 6.5), (-48, 7, 5)]
        t = lambda r: K.shape((0, r), (.5, r * .72), (1, .12))
        wing(k, [m(f1), m(f2), m(f3), m(f4)], w, 6, 3, sag=1.6, thick=[t(2.5), t(1.9), t(1.8), t(1.8)], region='bone')
        wing(k, [m(f4), m(f5)], w, 6, 4, (.10, 1.0), sag=1.6, thick=[None, t(1.6)], region='bone')
        wing(k, [m(f5), m(f6)], w, 6, 4, (.10, 1.0), sag=1.2)
        S.membrane(k, [[q[0] for q in (m([a]), m([K.mix(a, b, .5)]), m([b]))] for a, b in (((9, 14, 10), (24, 10, 9)), ((6, 32, 10), (25, 31, 10)), ((13, 46, 10), (25, 46, 10)), ((22, 58, 10), (26, 60, 10)))], w, 0, 'wing', (.10, .50))
        for q, r in (([(22, 60, 11), (30, 62, 13), (37, 60, 11)], 2.0), ([(23, 57, 11), (29, 54, 13), (33, 49, 11)], 1.4)):
            K.horn(k, m(q), K.shape((0, r), (.5, r * .7), (1, .1)), {a3: 1.0}, 4, 5, UP, 'bone')        # thumbs
        K.cluster(k, m([(10, 12, 16)])[0], m([(-.45, .5, .8)])[0], 13, 2.6, 3, one('chest'), 3 if s > 0 else 9, .6)
        for y in (11, 15, 19):
            K.horn(k, m([(-43, y, -17), (-49, y + (y - 15) * .4, -18), (-53, y + (y - 15) * .5, -21)]), K.shape((0, 1.8), (.5, 1.2), (1, .1)), one('t1'), 3, 4, UP, 'bone')
        S.sash(k, m([(3, 15, 11), (0, 18, 3), (-3, 18, -8), (-6, 16, -20)]), K.shape((0, 3.6), (.7, 4.2), (1, 3.8)), one('chest'), (1, 0, 0), (.02, .92), .24, 1.0)
    # ---- the crest from its neck to the barb of its tail
    neck, tail = K.Line(DRAKE_NECK), K.Line(DRAKE_TAIL)
    nr, tr = K.shape((0, 12), (.35, 9.0), (1, 7.0)), K.shape((0, 8.6), (.3, 5.8), (.65, 3.2), (1, .9))
    nw, tw = along((.05, B['chest']), (.42, B['neck']), (1, B['head'])), along((.02, B['t1']), (.22, B['t2']), (.42, B['t3']), (.60, B['t4']), (.80, B['t5']))
    for i in range(5):
        f = .90 - .19 * i
        p = neck.at(f)
        K.crystal(k, K.add(p, UP, nr(f) * .8), K.add(p, (-6.5 - i, 0, nr(f) + 9 + 1.3 * i)), 1.6 + .2 * i, nw(f), 11 + i, 5)
    for i, (x, h) in enumerate(((6, 13), (-5, 12), (-16, 10))):
        K.crystal(k, (x, 0, 14 - i * 1.2), (x - 8, 0, 15 - i * 1.2 + h), 2.5 - .3 * i, one('chest' if i < 2 else 't1'), 21 + i, 5)
    for i in range(9):
        f = .04 + .098 * i
        p, l = tail.at(f), 9.0 - .55 * i
        K.crystal(k, K.add(p, UP, tr(f) * .75), K.add(p, (-l * .8, 0, tr(f) + l)), 1.9 - .13 * i, tw(f), 31 + i, 4)
    for s in (1, -1):                                       # the leaf at the end of the tail
        m = side(s)
        S.fin(k, m([(-80, 1.6, 9), (-90, 1.4, 9.5), (-101, 1.0, 10), (-111, .6, 11)]), m([(-94, 16, 10), (-110, 22, 11), (-126, 18, 12), (-138, 6, 13)]), one('t5'), 1.0, 2, 2, (.25, 1.0), over=1.10)
    K.crystal(k, (-108, 0, 11), (-134, 0, 13), 2.7, one('t5'), 44, 5)
    V.band(k, neck.at(.30), neck.way(.30), 11.6, 4.6, 1.0, nw(.30), 14, 1.0, (-1, 0, .1))
    # ---- light in its breast
    K.ball(k, (12, 0, -9), 3.2, one('chest'), 'glow', 8, 6)
    k.glint((14, 0, -10), 12, one('chest'))
    k.portrait(DRAKE['head'], (60, 0, 13), 58, 38, 10, hold=.95)
    return k.finish(), k.pics, {'clay': c}


# --------------------------------------------------------------------------- Nether Dragon
SPINE = ['bone_Neck', 'bone_Root'] + ['bone_%d' % i for i in (3, 56, 55, 53, 54, 52, 50, 51, 49, 48, 47, 46, 45, 43, 44, 42, 41, 37, 38, 39, 40, 36, 32, 33, 34, 35, 31, 30) + tuple(range(7, 30))]
NETHER = dict(head='bone_Head', jaw='bone_Jaw', crest='bone_5', cl='bone_4', cr='bone_6', back1='bone_70', back2='bone_69', back3='bone_66', s1l='bone_72', s1r='bone_71', s0l='bone_59', s0r='bone_58',
              s2l='bone_68', s2r='bone_67', s3l='bone_65', s3r='bone_64', s4l='bone_63', s4r='bone_62', s5l='bone_60', s5r='bone_61')
AXIS = 63.6                                                 # its spine lies straight, this high
ROUND_ABOUT = 26                                            # points around the body


def girth(x):
    """how thick the body is at x: a strong neck, a deep breast, a tail that never seems to end"""
    return K.shape((0, 8.6), (.03, 10.2), (.10, 13.2), (.22, 12.6), (.40, 9.6), (.60, 6.6), (.80, 4.0), (1.0, 1.0))(max(0.0, min(1.0, (12.0 - x) / 980.0)))


def ring(a):
    """(share of the girth, how the body is shaped) at the angle a: 0 on its back, 180 at its belly"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = 1.0 + .16 * max(0.0, c) ** 6 - .07 * max(0.0, -c) ** 2 + .05 * math.cos(math.radians(4 * a))
    return r * s * .93, r * c * 1.04


SKIN_LONG = 168.0                                           # units of the body on one length of its picture


def serpent_picture(w=512, h=256):
    """its hide, to be wound around the body: left to right along it (repeats), top to bottom from the back over the flank
    to the belly. (picture, light)"""
    Image = A._pil()[0]
    base = C.Clay()
    base.add((-400, 0, 0), (400, 0, 0), 12.0, 12.0, {0: 1.0}, 3)
    for i in range(-24, 25):                                # muscles that wind around it
        for s in (1, -1):
            base.path([(i * 21.0, 3 * s, 11.0), (i * 21.0 - 9, 10.5 * s, 4.5), (i * 21.0 - 13, 11.0 * s, -4.5)], K.shape((0, .5), (.5, 1.8), (1, .5)), None, 2.4, None, how='fine', n=4)
    coat = S.Void(base, {'skin': S.tone(S.T_VIOLET, S.T_PINK, .74, 'scale', 3.3, .35), 'belly': S.tone(S.T_BELLY, S.T_BELLY, 1.0, 'scute', 7.0, .30)}, None, .5, None, (1.8, 5.0, 11.0), 1.2, 1.0, (232, 120, 255), .5, None,
                  S.Rows([(-500, 0, -12), (500, 0, -12)]))
    line = lambda x: 98.0 + 7.0 * math.sin(2 * math.pi * x / SKIN_LONG) + 3.0 * math.sin(6 * math.pi * x / SKIN_LONG + 1)
    im, li = Image.new('RGB', (w, h)), Image.new('RGB', (w, h))
    P, G = im.load(), li.load()
    fold = 28.0

    def at(x, a):
        t = math.radians(a)
        p = (x, 12.0 * math.sin(t), 12.0 * math.cos(t))
        n = (0.0, math.sin(t), math.cos(t))
        if a > 128:
            keep = coat.at

            def sub(p_, n_):
                q = keep(p_, n_)
                return q[:2] + ({'belly': 1.0}, .46 + .4 * q[3]) + q[4:]      # its belly is seen as often as its back
            coat.at = sub
            try:
                c = coat.paint(p, n)
            finally:
                coat.at = keep
        else:
            c = coat.paint(p, n)
        # a line of light along its flank, small lights under it
        d = abs(a - line(x))
        l = math.exp(-max(0.0, d - 1.5) * .42) * (.55 + .45 * C.noise(x * .11, 3.0, 7.0))
        u = (x % 21.0) - 10.5
        e = math.hypot(u, (a - line(x) - 15.0) * .21) / 1.5
        l = max(l, 1.0 if e < 1 else math.exp(-(e - 1) * 3.0))
        l = min(1.0, l)
        return c[0] + l * 150, c[1] + l * 96, c[2] + l * 190, c[4] + l * 214, c[5] + l * 120, c[6] + l * 255

    for i in range(w):
        x = SKIN_LONG * i / w
        for j in range(h):
            a = 180.0 * (j + .5) / h
            q = at(x, a)
            if x < fold:                                    # its end flows over into its beginning
                f = C.step(0, 1, x / fold)
                q = tuple(m * (1 - f) + n * f for m, n in zip(at(x + SKIN_LONG, a), q))
            q = [max(0, min(255, int(v))) for v in q]
            P[i, j], G[i, j] = tuple(q[:3]), tuple(q[3:])
    return im, li


NETHER_HEAD = (1.36, .96, 1.02, .90, ('T_VIOLET', 'T_PINK', .86, 'scale', 2.3, .35), (232, 120, 255))


def ndragon(data):
    k = S.Suit(data, 'Nether')
    B, L = k.bones(NETHER), k.life
    H, J = B['head'], B['jaw']
    spine = sorted((k.pivot(n)[0], k.bone(n)) for n in SPINE)
    xs = [x for x, _ in spine]

    def share(x):
        """shares of the bones of the spine at x"""
        if x <= xs[0]:
            return {spine[0][1]: 1.0}
        for i in range(len(xs) - 1):
            if x <= xs[i + 1]:
                f = C.step(.12, .88, (x - xs[i]) / (xs[i + 1] - xs[i]))
                return {spine[i][1]: 1.0 - f, spine[i + 1][1]: f} if 0 < f < 1 else {spine[i + (f >= 1)][1]: 1.0}
        return {spine[-1][1]: 1.0}
    neck = lambda x: share(x) if x < 8 else {H: C.step(8, 17, x), k.bone('bone_Neck'): 1.0 - C.step(8, 17, x)} if x < 17 else {H: 1.0}
    # ---- the body: a smooth tube with a ring for every half bone
    pic, lit = serpent_picture()
    Image = A._pil()[0]
    path = A.DIR + 'Nether_hide.blp'
    full = lambda im: Image.new('L', im.size, 255)
    k.pics[path], k.pics[path[:-4] + '_glow.blp'] = (pic.convert('RGBA'), full(pic)), (lit.resize((256, 128), Image.LANCZOS).convert('RGBA'), Image.new('L', (256, 128), 255))
    k.own['hide'] = lambda: k.layers([(0, 0x0, path, None, None), (3, 0x1, path[:-4] + '_glow.blp', None, None), (3, 0x3, S.RIM, None, .5)])
    x, rows, uvs, n = 16.0, [], [], ROUND_ABOUT
    stops = []
    while x > -966:
        stops.append(x)
        x -= 9.3 if x > -560 else 12.4
    stops.append(-972.0)
    for x in stops:
        r = girth(x)
        rows.append([(x, r * ring(360.0 * j / n)[0], AXIS + r * ring(360.0 * j / n)[1]) for j in range(n + 1)])
        uvs.append([(-x / SKIN_LONG, min(j, n - j) / (n / 2.0)) for j in range(n + 1)])
    k.put('hide', K.outward(F.loft(rows, uvs, lambda p: neck(p[0]), crease=80)))
    # ---- the head
    skull, jaw = D.dragon_head(H, J, *NETHER_HEAD[:4])
    skull.add((-16, 0, -2.5), (-6, 0, -1), 8.4, 8.6, {H: 1.0}, 4)
    h, j = skull.mesh(1.15, 640, True, None, lambda p: 1.8 if p[0] > 0 else .7), jaw.mesh(1.15, 230, True)
    skin = C.Skin([(h, 'vd_dragons', 'nether_paint', (H, J, 0), 1.0), (j, 'vd_dragons', 'nether_paint', (H, J, 1), .9)], 256).lay()
    head = S.Stage()
    head.put('head', C.both(h))
    head.put('head', C.both(j))
    k.skin('head', skin, (128, 128), rim=.5)
    D.dragon_teeth(head, H, J, 1.36, .96, 7, 1.0)
    W = {H: 1.0}
    for s in (1, -1):
        m = side(s)
        S.eye(head, (18.0, 6.7 * s, 5.5), (.5, .8 * s, .34), 2.3, W)
        for q, r, w in (([(-2, 6.0, 9.4), (-12, 10.5, 18.0), (-30, 13.0, 24), (-46, 12.0, 24)], 3.2, W), ([(-7, 8.0, 5.0), (-18, 14.5, 9), (-34, 19.0, 11)], 2.5, W), ([(-7, 8.4, -1.5), (-17, 15.5, -2), (-29, 20.0, .5)], 2.1, W), ([(2, 7.4, -8), (-7, 12.5, -12), (-17, 15.0, -13)], 1.7, {J: 1.0})):
            K.horn(head, m(q), K.shape((0, r), (.5, r * .62), (1, .1)), w, 6, 6, UP, 'bone')
        S.fin(head, m([(-4, 7.6, 9), (-8, 8.4, 4.0), (-7.5, 8.2, -2), (-3, 7.6, -8)]), m([(-31, 21, 22), (-39, 30, 8), (-34, 29, -8), (-15, 20, -21)]), W, .9, 3, 2, (.2, 1.0), over=1.08)        # its ruff
        # feelers that float
        for i, (q, r) in enumerate((([(34, 3.4, -4), (44, 10, -8), (42, 20, -16), (28, 28, -20)], 1.1), ([(10, 6, -14), (6, 14, -24), (-8, 20, -30), (-24, 20, -28)], .9))):
            K.horn(head, m(q), K.shape((0, r), (.5, r * .7), (1, .12)), W if i == 0 else {J: 1.0}, 7, 4, UP, 'hide')
    for i, (x, z, l) in enumerate(((20, 7.4, 5), (12, 9.4, 8), (4, 11.4, 12), (-4, 12.0, 16))):
        K.crystal(head, (x, 0, z - 1), (x - l * .9, 0, z + l * .9), 1.4 + .3 * i, W, 3 + i, 5)
    head.place(k, KB.shift((0, 0, 0), (17, 0, 66.5), 1.0))
    # ---- fins like a night sky, on the bones of the old ones
    def back(x):
        return AXIS + girth(x) * 1.14
    top = lambda b: (lambda p: {b: C.step(AXIS + 13, AXIS + 24, p[2]), **{q: v * (1 - C.step(AXIS + 13, AXIS + 24, p[2])) for q, v in neck(p[0]).items()}} if p[2] > AXIS + 13 else neck(p[0]))
    S.fin(k, [(x, 0, back(x)) for x in (6, -4, -14, -24, -34, -44, -54)], [(-14, 0, 118), (-36, 0, 138), (-58, 0, 142), (-76, 0, 134), (-90, 0, 120), (-98, 0, 104), (-100, 0, 88)], top(B['crest']), 1.7, 5, 2, (.0, 1.0), over=1.10)
    S.fin(k, [(x, 0, back(x)) for x in (-84, -97, -110, -123, -136)], [(-114, 0, 100), (-132, 0, 108), (-150, 0, 104), (-164, 0, 95), (-172, 0, 84)], top(B['back2']), 1.4, 4, 2, (.0, 1.0), over=1.10)
    S.fin(k, [(x, 0, back(x)) for x in (-160, -175, -190, -205, -220)], [(-196, 0, 104), (-218, 0, 114), (-238, 0, 108), (-252, 0, 97), (-258, 0, 85)], top(B['back3']), 1.4, 4, 2, (.0, 1.0), over=1.10)
    for s, q in ((1, 'l'), (-1, 'r')):
        m = side(s)
        flank = lambda b, y0=12.0: (lambda p: {b: C.step(y0, y0 + 9, abs(p[1])), **{a: v * (1 - C.step(y0, y0 + 9, abs(p[1]))) for a, v in neck(p[0]).items()}} if abs(p[1]) > y0 else neck(p[0]))
        r = lambda x: girth(x) * .86
        # the great fins behind its head, with which it seems to swim through the Nether
        S.fin(k, m([(4, r(4), 66), (-4, r(-4), 66), (-12, r(-12), 65), (-20, r(-20), 64), (-28, r(-28), 63), (-36, r(-36), 62)]), m([(2, 66, 84), (-22, 88, 80), (-48, 92, 70), (-70, 80, 60), (-82, 60, 52), (-84, 40, 50)]), flank(B['cl' if s > 0 else 'cr']), 1.8, 5, 2, (.0, 1.0), over=1.10)
        S.fin(k, m([(-46, r(-46), 62), (-58, r(-58), 61), (-70, r(-70), 61)]), m([(-84, 48, 54), (-104, 44, 50), (-112, 28, 52)]), flank(B['s1' + q]), 1.3, 4, 2, (.0, 1.0), over=1.10)
        S.fin(k, m([(-142, r(-142), 62), (-154, r(-154), 61), (-166, r(-166), 61), (-178, r(-178), 61)]), m([(-170, 52, 62), (-192, 60, 58), (-210, 52, 54), (-216, 36, 54)]), flank(B['s2' + q]), 1.4, 4, 2, (.0, 1.0), over=1.10)
        S.fin(k, m([(-186, r(-186), 61), (-198, r(-198), 61), (-210, r(-210), 61)]), m([(-222, 58, 58), (-240, 58, 54), (-248, 36, 54)]), flank(B['s3' + q]), 1.3, 4, 2, (.0, 1.0), over=1.10)
        S.fin(k, m([(-274, r(-274), 62), (-286, r(-286), 62), (-298, r(-298), 62)]), m([(-300, 42, 62), (-318, 44, 58), (-330, 30, 58)]), flank(B['s4' + q]), 1.2, 4, 2, (.0, 1.0), over=1.10)
        S.fin(k, m([(-512, r(-512), 63), (-524, r(-524), 63), (-536, r(-536), 63)]), m([(-540, 38, 63), (-560, 44, 60), (-574, 30, 60)]), flank(B['s5' + q], 8.0), 1.1, 4, 2, (.0, 1.0), over=1.10)
        S.fin(k, m([(-926, 1.2, 63.6), (-940, 1.2, 63.6), (-954, 1.0, 63.6), (-968, .5, 63.6)]), m([(-950, 22, 64), (-974, 34, 64), (-1000, 32, 64), (-1020, 12, 64)]), lambda p: neck(p[0]), 1.0, 3, 2, (.1, 1.0), over=1.08)        # the fan at the end of its tail
    S.fin(k, [(x, 0, AXIS + .8) for x in (-930, -944, -958, -968)], [(-956, 0, 84), (-980, 0, 92), (-1002, 0, 88), (-1018, 0, 74)], lambda p: neck(p[0]), 1.0, 3, 2, (.1, 1.0), over=1.08)
    # ---- a row of crystals along its back
    x, i = -240.0, 0
    while x > -900:
        r = girth(x)
        l = 4.5 + r * .95
        K.crystal(k, (x, 0, AXIS + r * 1.05), (x - l * 1.05, 0, AXIS + r + l * .9), .9 + r * .13, neck(x - 4), 50 + i, 4)
        x, i = x - 21.0 - .012 * -x, i + 1
    V.band(k, (-30, 0, AXIS), (1, 0, 0), girth(-30) * 1.07, 6.4, 1.2, neck(-30.0), 18, .95, UP)
    V.band(k, (-126, 0, AXIS), (1, 0, 0), girth(-126) * 1.07, 6.0, 1.2, neck(-126.0), 18, .95, UP)
    S.sash(k, [(-30, girth(-30) * .9, 60), (-34, 17, 48), (-40, 17, 34), (-48, 14, 20)], K.shape((0, 4.6), (.7, 5.4), (1, 4.8)), neck(-30.0), (1, 0, 0), (.02, .92), .22, 1.2)
    S.sash(k, [(-30, -girth(-30) * .9, 60), (-34, -17, 48), (-40, -17, 34), (-48, -14, 20)], K.shape((0, 4.6), (.7, 5.4), (1, 4.8)), neck(-30.0), (1, 0, 0), (.02, .92), .22, 1.2)
    k.portrait(NETHER['head'], (27, 0, 62), 82, 38, 10, hold=.95)
    return VF.faded(k.finish(), 'Death', 2250, 2740), k.pics, {}        # it leaves no body: the Void takes it back


def nether_paint(H, J, which):
    return D.dragon_paint(H, J, which, D.tones_of(NETHER_HEAD))
