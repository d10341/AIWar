"""The Void's beasts, modelled anew on the skeletons of the old models (vd_flesh.py, vd_clay.py): the hound with two heads,
the hydra, the drake and the nether dragon. Each function takes the old model and returns (new model, {texture path:
(image, mask)}, notes)."""
import math
import random

import forge as F
import kitbash as KB
import vd_clay as C
import vd_fall as VF
import vd_flesh as S
import vd_kit as K
import vd_mail as V

UP = (0.0, 0.0, 1.0)
along = S.along


def side(s):
    return lambda pts: [(x, y * s, z) for x, y, z in pts]


# --------------------------------------------------------------------------- Void Terror
TERROR = dict(root='bone_Root', belly='bone_Belly', up='bone_SpineUp', front='bone_6', n1='bone_15', n2='bone_16', h1='bone_17', h2='bone_18', j1='bone_24', j2='bone_25',
              a1='bone_ArmL', a2='bone_19', a3='bone_26', t1='bone_30', t2='bone_31', t3='bone_32', b1='bone_ArmR', b2='bone_20', b3='bone_27', u1='bone_34', u2='bone_33', u3='bone_35',
              low='bone_SpineLow', waist='bone_Waist', hip='bone_12', tail='bone_21',
              l1='bone_LegL', l2='bone_22', l3='bone_28', l4='bone_36', v1='bone_38', v2='bone_39', v3='bone_40',
              r1='bone_LegR', r2='bone_23', r3='bone_29', r4='bone_37', w1='bone_42', w2='bone_43', w3='bone_41')
TERROR_SIDE = (('n1', 'n2'), ('h1', 'h2'), ('j1', 'j2'), ('a1', 'b1'), ('a2', 'b2'), ('a3', 'b3'), ('t1', 'u1'), ('t2', 'u2'), ('t3', 'u3'), ('l1', 'r1'), ('l2', 'r2'), ('l3', 'r3'), ('l4', 'r4'),
               ('v1', 'w1'), ('v2', 'w2'), ('v3', 'w3'))


def terror_clay(B):
    """a hound as heavy as a bull: hump, forelegs like pillars"""
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in TERROR_SIDE}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    c.add((-54, 0, 84), (-34, 0, 92), 27, 26, along((.1, B['up']), (.9, B['front'])), 6, flat=wide(1.12))
    c.add((-52, 0, 78), (-92, 0, 78), 24, 18.5, along((.1, B['belly']), (.5, B['low']), (1, B['waist'])), 8, 'belly', flat=wide(1.1))
    c.add((-58, 0, 92), (-96, 0, 86), 23, 18.5, along((.1, B['up']), (.5, B['low']), (1, B['waist'])), 8, flat=wide(1.1))
    c.add((-94, 0, 82), (-113, 0, 82), 19, 14.5, along((0, B['waist']), (1, B['hip'])), 6, flat=wide(1.15))
    c.add((-60, 0, 112), (-36, 0, 116), 14, 17, along((.1, B['up']), (.9, B['front'])), 8, flat=wide(1.25))
    c.path([(-112, 0, 84), (-134, 0, 88), (-158, 0, 90), (-190, 0, 84)], K.shape((0, 12), (.4, 8), (.75, 4.5), (1, .8)), along((.05, B['hip']), (.45, B['tail'])), 4, n=6)
    # forelegs
    pair((-42, 24, 100), (-38, 38, 86), 19, 16.5, along((0, B['front']), (.5, B['a1'])), k=8)
    pair((-38, 39, 84), (-40, 42, 60), 14.5, 11.5, along((.2, B['a1']), (1, B['a2'])), k=5)
    pair((-32, 44, 90), (-34, 47, 74), 8, 7, one('a1'), k=4)
    pair((-40, 42, 60), (-33, 46, 26), 12, 11.5, along((.0, B['a2']), (.7, B['a2']), (1, B['a3'])), k=4)
    pair((-32, 46, 20), (-15, 46, 12), 11.5, 10.5, one('a3'), k=5)
    for q, n, r in (([(-14, 44, 13), (0, 45, 12), (10, 46, 6)], 't1', (8.0, 5.4)), ([(-22, 54, 12), (-15, 64, 11), (-10, 72, 6)], 't2', (7.0, 4.8)), ([(-20, 37, 12), (-12, 28, 11), (-6, 20, 6)], 't3', (7.0, 4.8))):
        for i in range(2):
            pair(q[i], q[i + 1], r[0] - i * 1.4, r[1] + 1.0 - i * 1.0, one(n), k=2.6)
    # hind legs
    pair((-98, 14, 80), (-98, 26, 58), 17.5, 13, along((.0, B['waist']), (.45, B['l1']), (1, B['l2'])), k=7)
    pair((-98, 26, 56), (-119, 27, 42), 12, 8.4, along((.2, B['l2']), (1, B['l3'])), k=4)
    pair((-119, 27, 42), (-117, 29, 18), 8.4, 8.6, along((.2, B['l3']), (1, B['l4'])), k=3)
    pair((-117, 29, 13), (-103, 29, 9), 9.0, 8.0, one('l4'), k=4)
    for q, n in (((-102, 29, 9.5, -84, 29, 5.0), 'v1'), ((-110, 38, 8.5, -101, 50, 4.6), 'v2'), ((-109, 20, 8.5, -100, 8, 4.6), 'v3')):
        pair(q[:3], q[3:], 6.4, 4.4, one(n), k=2.4)
    # two necks
    pair((-34, 12, 100), (-14, 19, 103), 18, 15, along((.1, B['front']), (.8, B['n1'])), k=8)
    pair((-14, 19, 103), (6, 22, 106), 15, 13.5, along((.2, B['n1']), (1, B['h1'])), k=5)
    # folds of the hide, only painted
    for i in range(4):
        c.path([(-30 - 9 * i, 25, 96 - 2 * i), (-34 - 9 * i, 27, 82), (-44 - 9 * i, 21, 64)], K.shape((0, .6), (.5, 1.5), (1, .6)), None, 1.3, None, how='fine', n=4)
    for i in range(3):
        c.path([(-24 + 11 * i, 6 + 3 * i, 116 - i), (-22 + 11 * i, 24 + i, 118 - 2 * i), (-20 + 11 * i, 34, 104)], K.shape((0, .6), (.5, 1.4), (1, .6)), None, 1.2, None, how='fine', n=4)
    return c


def hound_head(B, H, J):
    """(skull, jaw) as clay, at home around the origin, looking along x"""
    a, W = C.Clay(), {H: 1.0}
    wide = lambda s: ((0, 1, 0), s)
    a.add((-9, 0, 0), (4, 0, 1), 14.5, 14.0, W, 4, flat=wide(1.08))
    a.add((4, 0, 0), (28, 0, -5), 11.5, 7.6, W, 5, flat=wide(1.22))
    a.pair((5, 6.5, 10.5), (17, 4.2, 6.0), 4.4, 3.2, W, 2.6)                                      # brows, one over the other
    a.pair((-6, 11.5, 9.0), (8, 10.0, 5.5), 4.0, 3.2, W, 2.4)
    a.pair((-3, 13.0, -5.0), (11, 11.0, -6.0), 5.4, 4.4, W, 3)                                     # cheeks
    a.pair((12, 9.2, -6.5), (32, 3.4, -10.0), 3.0, 2.6, W, 1.6)                                    # lips
    a.add((29, 0, -1.0), (33, 0, -4.0), 4.0, 3.4, W, 2, flat=wide(1.35))
    a.cut((38, 3.6, -.6), (32, 2.2, -1.6), 1.5, 1.1, .5, 'mouth', both=True)
    a.cut((19, 12, 3.2), (13.5, 6.4, 3.0), 2.5, 2.1, .6, 'socket', both=True)
    a.cut((8, 17, 3.6), (4.5, 11.2, 3.4), 2.2, 1.8, .6, 'socket', both=True)
    a.cut((50, 0, -19.0), (6, 0, -17.0), 9.0, 7.6, 1.2, 'mouth', flat=wide(1.5))
    for i in range(3):
        a.path([(11 + 5 * i, 0, 11.2 - 1.8 * i), (9 + 5.6 * i, 4.4, 10.0 - 1.8 * i), (9 + 6.5 * i, 8.0 - .8 * i, 5 - 2 * i)], K.shape((0, 1.1), (.6, .8), (1, .3)), None, .8, None, how='fine', n=4)
    j, W = C.Clay(), {J: 1.0}
    j.add((-6, 0, -13), (6, 0, -16.5), 7.4, 7.2, W, 3, flat=wide(1.55))
    j.add((6, 0, -16.5), (27, 0, -18.5), 6.8, 4.4, W, 3, flat=wide(1.42))
    j.pair((4, 9.4, -13.0), (28, 4.0, -15.5), 2.6, 2.2, W, 1.6)
    j.cut((34, 0, -10.5), (4, 0, -10.5), 5.6, 5.4, 1.0, 'mouth', flat=wide(1.5))
    j.add((4, 0, -15.0), (22, 0, -14.6), 2.6, 1.6, W, .8, 'gum', wide(2.0))
    return a, j


def terror_paint(B):
    c = terror_clay(B)
    lines = []
    for pts, w in (([(-22, 30, 118), (-40, 42, 106), (-52, 44, 88), (-50, 46, 66)], 1.0), ([(-60, 14, 128), (-76, 20, 108), (-90, 22, 92), (-108, 34, 72)], .9), ([(-40, 0, 136), (-62, 0, 128), (-84, 0, 108), (-112, 0, 98), (-140, 0, 96)], .9),
                   ([(-24, 48, 32), (-14, 48, 22), (2, 46, 18)], .7), ([(-108, 38, 52), (-126, 34, 40), (-122, 34, 24)], .7), ([(-28, 8, 66), (-48, 14, 58), (-70, 14, 56), (-88, 10, 60)], .9)):
        lines.append((S.traced(c, pts, 30), lambda f, w=w: w * .62 * (1.15 - .7 * f)))
    return S.Void(c, {'skin': S.tone(S.T_SLATE, S.T_NIGHT, .80, 'scale', 3.3, .45), 'belly': S.tone(S.T_VIOLET, S.T_DUSK, 1.0, 'scale', 6.0, 0.0)}, C.Wires(lines), 0.0, None, (2.4, 7.0, 16.0), 1.5, 1.0, (196, 110, 255), .6, (4, 80, .55))


def hound_paint(B, H, J, which):
    c = hound_head(B, H, J)[which]
    return S.Void(c, {'skin': S.tone(S.T_SLATE, S.T_NIGHT, .88, 'scale', 2.6, .5)}, None, 0.0, None, (1.6, 4.5, 11.0), 1.0, 1.0, (196, 110, 255))


def terror(data):
    k = S.Suit(VF.warp(data, 'Death', [(0, 0), (2400, 1350), (3300, 2050), (4000, 2600)]), 'Terror')      # it roared for too long
    B, L = k.bones(TERROR), k.life
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in TERROR_SIDE}
    c = terror_clay(B)
    skull, jaw = hound_head(B, B['h1'], B['j1'])
    care = lambda p: 1.8 if p[2] < 24 else 1.0
    body = c.mesh(2.6, 1400, True, None, care, 1)
    h, j = skull.mesh(1.7, 420, True, None, lambda p: 2.0 if p[0] > 0 else .6), jaw.mesh(1.7, 200, True)
    skin = C.Skin([(body, 'vd_beasts', 'terror_paint', (B,), 1.0), (h, 'vd_beasts', 'hound_paint', (B, B['h1'], B['j1'], 0), 1.7), (j, 'vd_beasts', 'hound_paint', (B, B['h1'], B['j1'], 1), 1.5)], 512).lay()
    k.put('skin', C.both(body, other))
    head = S.Stage()
    head.put('skin', C.both(h))
    head.put('skin', C.both(j))
    k.skin('skin', skin, True, rim=.5)
    H, J = {B['h1']: 1.0}, {B['j1']: 1.0}
    for s in (1, -1):
        m = side(s)
        for x, y, z, r in ((15.4, 9.2, 3.6, 2.9), (6.0, 14.2, 3.9, 2.4)):                        # four eyes
            S.eye(head, (x, y * s, z), (.62, .72 * s, .3), r, H)
        for i in range(6):                                  # teeth
            x, y = 31 - 4.2 * i, 3.8 + 1.15 * i
            S.tooth(head, (x, y * s, -9.0 + .35 * i), (x + .8, (y + .4) * s, (-17.5 if i in (1, 4) else -14.0) + .3 * i), 1.6 if i in (1, 4) else 1.2, H)
            if i < 5:
                S.tooth(head, (x - 3.0, (y - .2) * s, -14.8 + .25 * i), (x - 2.0, (y - .1) * s, (-7.4 if i == 0 else -10.6) + .2 * i), 1.6 if i == 0 else 1.15, J)
        for q, r in (([(2, 6.5, 12.5), (-6, 10.5, 22.0), (-18, 11.5, 28)], 3.6), ([(-6, 12.0, 8.0), (-16, 19, 13), (-28, 21, 15)], 3.3), ([(-7, 14.0, -3), (-17, 21.5, -3), (-27, 24, .5)], 3.0), ([(-4, 11.5, -14), (-13, 17.5, -17), (-22, 18.5, -17)], 2.6),
                     ([(13, 4.4, 9.4), (9, 6.4, 16.0), (3, 7.0, 20)], 2.2)):      # a crown of spikes
            K.horn(head, m(q), K.shape((0, r), (.5, r * .62), (1, .1)), H if q[0][2] > -10 else J, 4, 5, UP, 'bone')
    for i, (x, z, l) in enumerate(((16, 8.4, 6), (8, 12.6, 9), (-1, 14.4, 12))):
        K.horn(head, [(x, 0, z), (x - l * .45, 0, z + l * .7), (x - l * 1.1, 0, z + l)], K.shape((0, 2.2 + .3 * i), (1, .1)), H, 4, 5, UP, 'bone')
    for s, yaw in ((1, 7.0), (-1, -7.0)):
        M = KB.shift((0, 0, 0), (9, 23.0 * s, 109), 1.0, KB.axis_rot(UP, yaw))
        head.place(k, M, None if s > 0 else other)
        m = side(s)
        # bracers, claws
        V.cuff(k, m([(-40.5, 41.5, 62)])[0], m([(-33.5, 45.6, 30)])[0], 14.6, 14.0, one('a2' if s > 0 else 'b2'), 1.16, (1, 0, 0), 14)
        for q in ([(-40, 57, 52), (-40, 67, 56), (-42, 73, 64)], [(-27, 53, 46), (-22, 62, 49), (-22, 68, 56)]):
            S.thorn(k, m(q), K.shape((0, 3.4), (.3, 3.4), (1, .3)), K.shape((0, 2.0), (1, .3)), one('a2' if s > 0 else 'b2'), (0, 0, 1), 5, 'bronze')
        for q, n in (([(9, 46, 8), (16, 46, 7), (21, 46, 1.0)], 't1'), ([(-11, 71, 8), (-7, 77.5, 7), (-4, 81, 1.0)], 't2'), ([(-7, 21, 8), (-1, 15.5, 7), (3, 13, 1.0)], 't3')):
            K.horn(k, m(q), K.shape((0, 4.4), (.5, 3.2), (1, .1)), one(n if s > 0 else dict(TERROR_SIDE)[n]), 4, 6, UP, 'bone')
        for q, n in (([(-84, 29, 7), (-78, 29, 5.5), (-74, 29, .8)], 'v1'), ([(-101, 50, 6.5), (-96, 55.5, 5.5), (-93, 58, .8)], 'v2'), ([(-100, 8, 6.5), (-94, 3.5, 5.5), (-91, 2, .8)], 'v3')):
            K.horn(k, m(q), K.shape((0, 3.6), (.5, 2.6), (1, .1)), one(n if s > 0 else dict(TERROR_SIDE)[n]), 4, 5, UP, 'bone')
        # stalks with eyes that never close
        for i, (q, r) in enumerate((([(-38, 6, 126), (-30, 12, 143), (-14, 15, 151), (4, 15, 147)], 4.6), ([(-46, 12, 124), (-44, 24, 141), (-30, 32, 150), (-15, 34, 147)], 4.2), ([(-34, 3, 122), (-20, 4, 137), (-4, 5, 139)], 3.8))):
            b = k.limb('Stalk%d%s' % (i, 'L' if s > 0 else 'R'), L.sway((0, 1, .3 * s), 6 + i, 2300 + 410 * i, s + i), on=B['front'], at=m(q)[0])
            W = (lambda p, a=m(q)[0], b=b: {B['front']: 1.0} if K.dist(p, a) < 5 else {b: 1.0})
            line = K.Line(m(q))
            K.tube(k, 'fit', line, lambda f, r=r: [(x * r * (1.0 - .42 * f), y * r * (1.0 - .42 * f)) for x, y in K.ROUND], lambda f, g: S.A.uv('hide', .05 + .9 * f, .05 + .9 * K.wave(g)), W, UP, 9)
            K.eyeball(k, K.add(line.at(1.0), line.way(1.0), r * .5), r * .98, {b: 1.0}, 24.0, 10, 7)
        # crystals of the Void that grow through its hide
        K.cluster(k, m([(-60, 24, 116)])[0], m([(-.35, .75, .85)])[0], 19, 3.8, 4, one('up'), 6 if s > 0 else 11, .7)
        K.cluster(k, m([(-104, 16, 96)])[0], m([(-.5, .7, .8)])[0], 13, 2.9, 3, one('waist'), 16 if s > 0 else 21, .7)
        # the harness
        S.sash(k, m([(-70, 25, 100), (-72, 32, 88), (-73, 32, 72), (-74, 30, 54)]), K.shape((0, 6.6), (.7, 7.4), (1, 6.6)), one('low'), (1, 0, 0), (.02, .92), .22, 1.4)
    V.band(k, (-71, 0, 90), (1, 0, -.10), 27.2, 7.0, 1.6, along((.0, B['up']), (1, B['low']))(.6), 20, 1.10, UP)
    for i, (x, z, l, b) in enumerate(((-22, 126, 17, 'front'), (-36, 132, 25, 'front'), (-52, 128, 22, 'up'), (-67, 118, 18, 'up'), (-82, 107, 15, 'low'), (-96, 101, 13, 'waist'), (-110, 96, 12, 'hip'), (-124, 97, 11, 'tail'), (-139, 96, 9, 'tail'), (-153, 94, 8, 'tail'), (-167, 91, 6, 'tail'))):
        K.horn(k, [(x, 0, z - 3), (x - l * .35, 0, z + l * .55), (x - l * .95, 0, z + l)], K.shape((0, l * .27), (.5, l * .17), (1, .1)), one(b), 4, 6, UP, 'bone')
    k.portrait(TERROR['front'], (22, 0, 108), 100, 30, 10)
    return k.finish(), k.pics, {'clay': c}


# --------------------------------------------------------------------------- a dragon's head
def dragon_head(H, J, long_=1.0, wide=1.0, high=1.0, nose=1.0):
    """(skull, jaw) as clay, at home around the origin, looking along x: from -14 to 8 + 25 * long_"""
    X = lambda x: x if x < 8 else 8 + (x - 8) * long_
    f = lambda s: ((0, 1, 0), s * wide)
    a, W = C.Clay(), {H: 1.0}
    a.add((-8, 0, 2), (6, 0, 3.6), 8.6 * high, 8.2 * high, W, 3, flat=f(1.0))
    a.add((6, 0, 3.4), (X(20), 0, .8), 6.8 * high, 4.7 * high * nose, W, 3, flat=f(1.22))
    a.add((X(20), 0, .8), (X(32), 0, -.9), 4.7 * nose, 3.6 * nose, W, 2.5, flat=f(1.32))
    a.add((9, 0, 8.6 * high), (X(31), 0, 2.4 * nose), 1.9, 1.3, W, 2.0)                              # ridge of the nose
    a.pair((X(17), 4.4 * wide, 6.8 * high), (0, 8.2 * wide, 10.4 * high), 1.9, 2.5, W, 1.3)            # brows
    a.pair((-2, 7.4 * wide, -2.4), (12, 6.6 * wide, -2.2), 4.6, 3.4, W, 2.4)
    a.pair((9, 6.4 * wide, -2.2), (X(31), 2.7 * wide, -3.2), 2.0, 1.6, W, 1.2)                        # lips
    a.pair((X(28.0), 2.4 * wide, 2.0 * nose), (X(31), 2.6 * wide, .8), 1.7, 1.5, W, 1.2)
    a.cut((X(33.5), 3.6 * wide, 2.0 * nose), (X(30), 2.3 * wide, 1.8 * nose), .8, .6, .4, 'mouth', both=True)
    a.cut((X(16.5), 10.4 * wide, 5.2 * high), (X(13.5), 5.4 * wide, 5.2 * high), 2.7, 2.1, .6, 'socket', both=True)
    a.cut((X(46), 0, -10.4), (6, 0, -9.6), 6.4, 5.2, .9, 'mouth', flat=f(1.7))
    for i in range(3):
        a.path([(X(12 + 5 * i), 0, 9.4 - 1.9 * i), (X(10 + 5.4 * i), 3.6 * wide, 7.6 - 1.7 * i), (X(9 + 6 * i), 6.4 * wide - .8 * i, 3 - 1.4 * i)], K.shape((0, .8), (.6, .6), (1, .2)), None, .6, None, how='fine', n=4)
    j, W = C.Clay(), {J: 1.0}
    j.add((-4, 0, -6.6), (6, 0, -8.2), 5.2, 4.5, W, 2, flat=f(1.45))
    j.add((6, 0, -8.2), (X(28), 0, -8.8), 4.2, 2.4, W, 2, flat=f(1.35))
    j.pair((4, 6.2 * wide, -6.0), (X(28), 2.6 * wide, -7.0), 1.8, 1.3, W, 1.0)
    j.pair((-4, 7.2 * wide, -4.0), (5, 6.6 * wide, -6.0), 3.3, 2.2, W, 1.6)
    j.add((X(25), 0, -10.0), (X(19), 0, -16.0), 1.7, .3, W, 1.2)
    j.cut((X(36), 0, -4.0), (6, 0, -4.4), 3.2, 3.4, .8, 'mouth', flat=f(1.45))
    j.add((4, 0, -7.4), (X(22), 0, -6.9), 1.9, 1.0, W, .6, 'gum', f(1.8))
    return a, j


def dragon_teeth(k, H, J, long_=1.0, wide=1.0, n=6, size=1.0):
    X = lambda x: x if x < 8 else 8 + (x - 8) * long_
    for s in (1, -1):
        for i in range(n):
            u = i / float(n - 1)
            x, y = X(30.5 - 20.0 * u), (2.8 + 3.7 * u) * wide * s
            fang = i in (0, 3)
            S.tooth(k, (x, y, -3.9), (x - .9, y * 1.02, -3.9 - (5.4 if fang else 3.1) * size), (1.05 if fang else .8) * size, {H: 1.0})
            if i < n - 1:
                x, y = X(28.6 - 19.0 * u), (2.5 + 3.4 * u) * wide * s
                S.tooth(k, (x, y, -6.3), (x - .5, y * 1.02, -6.3 + (4.6 if i == 0 else 2.7) * size), (1.0 if i == 0 else .75) * size, {J: 1.0})


# --------------------------------------------------------------------------- Abyssal Hydra
HYDRA = dict(root='Root', ul='LegUpperL', ml='LegMiddleL', ll='Leg_LowL', fl='FootL', tl='ToesAllL', ur='LegUpperR', mr='LegMiddleR', lr='LegLowerR', fr='FootR', tr='ToesR',
             a1='NeckL01', a2='NeckL02', a3='NeckL03', a4='NeckL04', a5='NeckL05', ah='HeadL', aj='JawL', b1='NeckR01', b2='NeckR02', b3='NeckR03', b4='NeckR04', b5='NeckR05', bh='HeadR', bj='JawR',
             m1='NeckM_01', m2='NeckM_02', m3='NeckM_03', m4='NeckM_04', m5='NeckM_05', mh='HeadM', mj='JawM', t1='Tail_01', t2='Tail_02', t3='Tail_03')
HYDRA_SIDE = (('ul', 'ur'), ('ml', 'mr'), ('ll', 'lr'), ('fl', 'fr'), ('tl', 'tr'), ('a1', 'b1'), ('a2', 'b2'), ('a3', 'b3'), ('a4', 'b4'), ('a5', 'b5'), ('ah', 'bh'), ('aj', 'bj'))
NECK_L = [(26, 20, 74), (36, 27, 90), (42, 31, 105), (36, 35, 121), (19, 37, 136), (8, 37, 151), (3, 37, 167), (5, 37, 178)]
NECK_M = [(30, 0, 76), (41, 0, 94), (49, 0, 113), (46, 0, 136), (33, 0, 157), (21, 0, 174), (15, 0, 192), (17, 0, 205)]


def hydra_clay(B):
    """a beast of the deep that walks on two legs and drags its tail; three necks grow out of its breast"""
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in HYDRA_SIDE}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    tail = along((.10, B['root']), (.24, B['t1']), (.44, B['t2']), (.70, B['t3']))
    c.path([(0, 0, 54), (-30, 0, 44), (-64, 0, 29), (-104, 0, 17), (-146, 0, 11), (-184, 0, 9), (-212, 0, 11)], K.shape((0, 25), (.2, 20), (.45, 13), (.7, 7.6), (1, 1.0)), tail, 5, flat=wide(1.2), n=10)
    c.add((-6, 0, 54), (28, 0, 60), 26, 29, one('root'), 8, flat=wide(1.25))
    c.add((26, 0, 62), (40, 0, 80), 27, 22, one('root'), 9, flat=wide(1.32))
    c.add((34, 0, 50), (46, 0, 74), 20, 17, one('root'), 8, 'belly', flat=wide(1.2))
    c.add((-14, 0, 40), (22, 0, 44), 17, 20, one('root'), 8, 'belly', flat=wide(1.2))
    pair((10, 28, 66), (18, 42, 60), 17, 16.5, along((.0, B['root']), (.6, B['ul'])), k=8)
    pair((18, 42, 60), (29, 47, 41), 15.5, 11, along((.3, B['ul']), (1, B['ml'])), k=5)
    pair((29, 47, 40), (9, 48, 26), 10.5, 7.6, along((.2, B['ml']), (1, B['ll'])), k=4)
    pair((8, 48, 26), (20, 49, 10), 7.8, 7.8, along((.1, B['ll']), (1, B['fl'])), k=4)
    pair((19, 49, 8), (36, 49, 7), 8.0, 7.4, along((.2, B['fl']), (1, B['tl'])), k=4, flat=wide(1.35))
    for q in ((36, 40, 7, 57, 34, 4.4), (39, 49, 7, 62, 50, 4.4), (36, 58, 7, 54, 66, 4.4)):
        pair(q[:3], q[3:], 5.6, 3.8, one('tl'), k=2.4)
    share = lambda n: along((.06, B['root']), (.2, B[n + '1']), (.36, B[n + '2']), (.52, B[n + '3']), (.68, B[n + '4']), (.84, B[n + '5']), (1.0, B['ah' if n == 'a' else 'mh']))
    for s in (1, -1):
        W = share('a')
        U = W if s > 0 else (lambda t: {other.get(b, b): v for b, v in W(t).items()})
        c.path([(x, y * s, z) for x, y, z in NECK_L], K.shape((0, 16), (.2, 11.5), (.6, 8.8), (1, 8.2)), U, 5, n=12)
        c.path([(x + 5.6, y * s, z - 2) for x, y, z in NECK_L[1:-1]], K.shape((0, 8.5), (.5, 6.2), (1, 5.4)), lambda t, U=U: U(.10 + .82 * t), 2.6, 'belly', n=10)
    W = share('m')
    c.path(NECK_M, K.shape((0, 18), (.2, 13.5), (.6, 10.4), (1, 9.4)), W, 5, n=12)
    c.path([(x + 7.0, y, z - 2) for x, y, z in NECK_M[1:-1]], K.shape((0, 10), (.5, 7.2), (1, 6.2)), lambda t: W(.10 + .82 * t), 3.0, 'belly', n=10)
    return c


def spots(clay, lines):
    """[(points, number, first radius, last radius)] -> Wires: rows of small lights on the skin, as beasts of the deep have"""
    out = []
    for pts, n, r0, r1 in lines:
        for i, p in enumerate(S.traced(clay, pts, n - 1)):
            f = i / float(n - 1)
            r = r0 + (r1 - r0) * f
            out.append(([p, K.add(p, (.01, 0, .01))], r * (1.0 if i % 2 == 0 else .62)))
    return C.Wires(out)


def hydra_paint(B):
    c = hydra_clay(B)
    neck = lambda line, y, dx: [(x + dx, y0 + y, z) for x, y0, z in line[2:]]
    lines = [(neck(NECK_L, 9, -1.5), 12, 1.5, .8), (neck(NECK_L, -9, -1.5), 12, 1.5, .8), (neck(NECK_M, 11, -1.5), 14, 1.8, .9)]
    lines += [([(6, 30, 78), (-30, 24, 50), (-70, 17, 32), (-120, 10, 18), (-180, 5, 11)], 20, 2.4, .8), ([(18, 58, 66), (30, 60, 50), (34, 58, 38)], 5, 1.7, 1.1)]
    under = [NECK_L, NECK_M, [(40, 0, 96), (54, 0, 78), (52, 0, 56), (34, 0, 32), (0, 0, 24), (-40, 0, 20), (-100, 0, 8), (-212, 0, 6)]]
    return S.Void(c, {'skin': S.tone(S.T_VIOLET, S.T_NIGHT, .80, 'scale', 3.5, .25), 'belly': S.tone(S.T_BELLY, S.T_BELLY, 1.06, 'scute', 5.2, .12)}, None, 0.0, spots(c, lines), (2.6, 8.0, 18.0), 1.5, 1.0, (120, 214, 255), .5, (0, 70, .72), S.Rows(*under))


def dragon_paint(H, J, which, how):
    long_, wide, high, nose, tones, hot = how
    c = dragon_head(H, J, long_, wide, high, nose)[which]
    q = {'skin': S.tone(*tones), 'mouth': S.tone(S.T_GUM, None, .42, 'plain')}
    return S.Void(c, q, None, 0.0, None, (1.4, 4.0, 9.0), .9, 1.0, hot)


HYDRA_HEAD = (1.10, 1.08, 1.0, 1.0, ('T_VIOLET', 'T_NIGHT', .92, 'scale', 2.3, .25), (120, 214, 255))


def tones_of(how):
    """the ramps by their names: only names travel to the painting processes"""
    t = list(how[4])
    t[0], t[1] = getattr(S, t[0]), t[1] and getattr(S, t[1])
    return how[:4] + (tuple(t), how[5])


def dragon_skin(H, J, which, how):
    return dragon_paint(H, J, which, tones_of(how))


def hydra(data):
    k = S.Suit(data, 'Hydra')
    B = k.bones(HYDRA)
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in HYDRA_SIDE}
    k.vis = 0
    k.b.keep.append(3)                                      # the bones that are left of it
    c = hydra_clay(B)
    care = lambda p: 1.8 if p[2] < 16 and p[0] > 6 else .7 if p[0] < -60 else 1.0
    body = c.mesh(3.0, 1900, True, None, care, 1)
    H, J = B['ah'], B['aj']
    skull, jaw = dragon_head(H, J, *HYDRA_HEAD[:4])
    h, j = skull.mesh(1.25, 430, True, None, lambda p: 1.8 if p[0] > 0 else .7), jaw.mesh(1.25, 180, True)
    skin = C.Skin([(body, 'vd_beasts', 'hydra_paint', (B,), 1.0), (h, 'vd_beasts', 'dragon_skin', (H, J, 0, HYDRA_HEAD), 2.6), (j, 'vd_beasts', 'dragon_skin', (H, J, 1, HYDRA_HEAD), 2.2)], 512).lay()
    k.put('skin', C.both(body, other))
    k.skin('skin', skin, True, rim=.30)
    head = S.Stage()
    head.put('skin', C.both(h))
    head.put('skin', C.both(j))
    dragon_teeth(head, H, J, 1.10, 1.08)
    W = {H: 1.0}
    for s in (1, -1):
        m = side(s)
        S.eye(head, (15.8, 7.4 * s, 5.6), (.5, .8 * s, .32), 2.3, W)
        for q, r in (([(-3, 6.6, 9.5), (-13, 10.5, 16.0), (-27, 10.5, 19)], 2.9), ([(-7, 8.4, 4.0), (-17, 14.0, 6.0), (-28, 15.5, 9)], 2.4), ([(-7, 8.4, -3.5), (-15, 14.5, -5.5), (-24, 17.0, -4)], 2.1)):
            K.horn(head, m(q), K.shape((0, r), (.5, r * .62), (1, .1)), W, 4, 5, UP, 'bone')
        S.fin(head, m([(-5, 8.0, 9), (-8, 8.8, 4.0), (-7.5, 8.6, -2), (-4, 7.6, -7)]), m([(-22, 17, 17), (-29, 21, 7), (-27, 21, -5), (-15, 15, -15)]), W, .9, 2, 2, (.3, 1.0), over=1.10)                   # ears of skin
    V.plate(head, (-3.0, 0, 12.6), (.93, 0, -.36), (.36, 0, .93), 8.6, 26.0, W, .36, .12, ((0, .55), (.35, 1.0), (.7, .55), (1, .06)), 'breast', 6, 5, .9, .12)            # a mask of bronze
    for y, l, w in ((0, 17, 3.0), (6.2, 13, 2.6), (-6.2, 13, 2.6)):
        V.leaf(head, (-3.0 + abs(y) * .1, y, 12.0 - abs(y) * .2), (-9.0, y * 1.9, 12.5 + l), (0, 1, 0), w, W, .4, bend=-.12)
    for bones, at, yaw, size in ((None, (5, 37, 177), 5.0, 1.0), ({H: B['mh'], J: B['mj']}, (17, 0, 205), 0.0, 1.18), ({H: B['bh'], J: B['bj']}, (10, -37, 178), -5.0, 1.0)):
        head.place(k, KB.shift((0, 0, 0), at, size, KB.axis_rot(UP, yaw)), bones)
    share = lambda n: along((.06, B['root']), (.2, B[n + '1']), (.36, B[n + '2']), (.52, B[n + '3']), (.68, B[n + '4']), (.84, B[n + '5']), (1.0, B['ah' if n == 'a' else 'bh' if n == 'b' else 'mh']))
    for n, line, s, r in (('a', NECK_L, 1, 9.0), ('b', NECK_L, -1, 9.0), ('m', NECK_M, 1, 10.8)):
        l, U = K.Line(side(s)(line)), share(n)
        roots, tips = [], []
        for i in range(8):                                  # a sail along the back of every neck
            f = .16 + .78 * i / 7.0
            p, d = l.at(f), l.way(f)
            back = KB.unit(K.add((-1, 0, .25), d, -KB.dot((-1, 0, .25), d)))
            roots.append(K.add(p, back, r * .80))
            tips.append(K.add(K.add(p, back, r * .8 + (10 + 9 * math.sin(math.pi * (.15 + .75 * i / 7.0)))), d, 5.0))
        near = lambda p, l=l, U=U: U(min(range(41), key=lambda i: K.dist(p, l.at(i / 40.0))) / 40.0)
        S.fin(k, roots, tips, near, 1.0, 2, 2, (.3, 1.0), over=1.12)
        V.band(k, l.at(.30), l.way(.30), r * 1.30, 6.6, 1.2, U(.30), 14, 1.0, (-1, 0, .1))
    tail = along((.10, B['root']), (.24, B['t1']), (.44, B['t2']), (.70, B['t3']))
    l = K.Line([(0, 0, 54), (-30, 0, 44), (-64, 0, 29), (-104, 0, 17), (-146, 0, 11), (-184, 0, 9), (-212, 0, 11)])
    girth = K.shape((0, 25), (.2, 20), (.45, 13), (.7, 7.6), (1, 1.0))
    near = lambda p: tail(min(range(41), key=lambda i: K.dist(p, l.at(i / 40.0))) / 40.0)
    roots, tips = [], []
    for i in range(12):
        f = .02 + .88 * i / 11.0
        p = K.add(l.at(f), UP, girth(f) * .92)
        roots.append(p)
        tips.append(K.add(p, (-9, 0, 9 + 15 * math.sin(math.pi * (.2 + .7 * i / 11.0)))))
    S.fin(k, roots, tips, near, 1.5, 2, 2, (.25, 1.0), over=1.12)
    for s in (1, -1):
        m, u = side(s), (lambda n, s=s: one(n if s > 0 else dict(HYDRA_SIDE).get(n, n)))
        S.fin(k, m([(-150, 4, 11), (-168, 3.5, 10), (-186, 2.6, 10), (-200, 1.5, 10)]), m([(-168, 30, 10), (-192, 42, 9), (-214, 38, 9), (-232, 20, 10)]), one('t3'), 1.6, 3, 2, (.1, 1.0), over=1.08)     # the fluke
        lay = lambda pts, w, form, o=1.8: V.laid(k, c, m(pts), w, (0, 0, 1) if abs(pts[0][2] - pts[-1][2]) < 6 else (1, 0, 0), None, o, 'lame', 6, 6, form)
        lay([(12, 20, 92), (14, 40, 84), (16, 56, 66), (16, 60, 50)], 15.5, ((0, .7), (.3, 1.0), (.7, .8), (1, .10)), 3.4)     # shoulders of a warbeast
        lay([(-16, 18, 80), (-22, 30, 68), (-24, 34, 54), (-22, 32, 42)], 11.5, ((0, .75), (.35, 1.0), (.75, .7), (1, .08)), 2.4)
        S.thorn(k, m([(4, 40, 92), (0, 47, 104), (-9, 52, 113)]), K.shape((0, 4.4), (.3, 4.6), (1, .3)), K.shape((0, 2.4), (1, .3)), u('ul'), (-1, 0, .3), 6)
        S.thorn(k, m([(16, 38, 91), (15, 46, 101), (8, 52, 109)]), K.shape((0, 3.8), (.3, 4.0), (1, .3)), K.shape((0, 2.2), (1, .3)), u('ul'), (-1, 0, .3), 6)
        S.sash(k, m([(-10, 35, 74), (-13, 41, 62), (-14, 40, 46), (-15, 38, 28)]), K.shape((0, 6.6), (.7, 7.6), (1, 6.6)), one('root'), (1, 0, 0), (.02, .92), .22, 1.4)
        V.cuff(k, m([(24, 47.4, 37)])[0], m([(9.5, 48, 27)])[0], 11.6, 9.4, u('ll'), 1.12, (0, 0, 1), 12)
        for q in ([(56, 34.3, 6.5), (63, 32.5, 5), (67, 31.5, .6)], [(61, 50, 6.5), (68, 50.5, 5), (72, 51, .6)], [(53, 65.4, 6.5), (58, 68.6, 5), (61, 70, .6)]):
            K.horn(k, m(q), K.shape((0, 3.8), (.5, 2.7), (1, .1)), u('tl'), 4, 6, UP, 'bone')
    V.laid(k, c, [(60, 0, 92), (66, 0, 78), (66, 0, 60), (56, 0, 40), (38, 0, 26)], 27, (0, 1, 0), None, 2.0, 'breast', 10, 9, ((0, .82), (.2, 1.0), (.5, .78), (.8, .40), (1, .04)), puff=1.6)
    k.portrait(HYDRA['mh'], (28, 0, 201), 74, 32, 4)
    return k.finish(), k.pics, {'clay': c}
