"""The Void's beings of shadow, modelled anew on the skeletons of the old models (vd_flesh.py, vd_clay.py): each function
takes the old model and returns (new model, {texture path: (image, mask)}, notes)."""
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


# --------------------------------------------------------------------------- Voidling
VOIDLING = dict(root='Bone_Root', pelvis='Bone_Pelvis', chest='Bone_Chest', head='Bone_Head', s1='Bone_Stm01', s2='Bone_Stm02', s3='Bone_Stm03', s4='Bone_Stm04',
                a1='Bone_Arm1_L', a2='Bone_Arm2_L', h='Bone_Hand_L', b1='Bone_Arm1_R', b2='Bone_Arm2_R', g='Bone_Hand_R')


def voidling_clay(B):
    """a hunched body of night with a mask of shale and broken shackles; B: {name: bone}"""
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B['a1']: B['b1'], B['a2']: B['b2'], B['h']: B['g']}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    # the tail first: everything above melts into it
    c.path([(3, 0, 88), (6, 0, 74), (2, 0, 60), (0, 0, 45), (2, 0, 28), (0, 0, 13), (4, 0, 2)], K.shape((0, 8.2), (.25, 6.4), (.5, 4.4), (.75, 2.6), (1, .5)),
           along((.0, B['pelvis']), (.16, B['s1']), (.36, B['s2']), (.56, B['s3']), (.78, B['s4'])), 3, n=12)
    c.add((2, 0, 86), (0, 0, 104), 7.0, 11.0, along((.1, B['pelvis']), (.6, B['chest'])), 5, flat=wide(1.22))
    c.add((1, 0, 104), (-3, 0, 113), 11.5, 10.5, one('chest'), 5, flat=wide(1.34))
    c.add((-9, 0, 103), (-9, 0, 116), 7.0, 8.0, one('chest'), 6, flat=wide(1.5))
    pair((7, 5.5, 109), (8, 8.0, 105), 5.0, 4.6, one('chest'), k=2.6)
    pair((5.5, 3.2, 98), (6.5, 3.6, 95), 3.6, 3.2, one('chest'), k=2.0)
    pair((5.5, 3.0, 90.5), (5.5, 3.2, 88), 3.2, 2.8, one('pelvis'), k=2.0)
    c.add((-1, 0, 114), (11, 0, 120), 7.5, 6.0, along((.2, B['chest']), (.9, B['head'])), 4)
    # arms
    pair((-5, 12, 114), (-6, 19, 113), 7.6, 7.2, one('a1'), k=4)
    pair((-6, 19, 112), (-7, 26, 92), 5.8, 4.0, along((.55, B['a1']), (1, B['a2'])), k=3)
    pair((-9, 21.5, 107), (-9, 23.5, 100), 3.6, 3.0, one('a1'), k=2.5)
    pair((-7, 26, 91), (-6, 23.6, 70), 4.5, 3.4, along((.0, B['a1']), (.12, B['a2']), (.8, B['a2']), (1, B['h'])), k=2.4)
    pair((-4.5, 27, 86), (-5, 25.5, 78), 3.0, 2.4, one('a2'), k=2.2)
    # hands: large, three fingers and a thumb
    pair((-6, 23, 68), (-3.0, 22.8, 59), 3.9, 5.0, one('h'), k=2.2, flat=((0, 1, 0), 1.35))
    for y, x in ((17.4, -2.2), (22.8, .2), (28.2, -2.0)):
        d = (y - 22.8) * .16
        pair((x, y, 57), (x + 4.4, y + d, 51.6), 2.5, 2.3, one('h'), k=1.2)
        pair((x + 4.4, y + d, 51.6), (x + 5.2, y + d * 1.2, 44.5), 2.35, 1.8, one('h'), k=.9)
    pair((-7, 18.6, 63), (-5.6, 14.4, 56), 2.5, 2.0, one('h'), k=1.2)
    # rags of shadow that hang from the hips
    for a, y0, l, w in ((-7.5, 4.0, 34, 2.8), (1.5, 8.4, 26, 2.4), (-4, 8.6, 42, 2.3)):
        pair((a, y0, 88), (a - 3, y0 + 1.2, 88 - l * .4), w, w * .9, along((.3, B['pelvis']), (1, B['s1'])), k=2.4)
        pair((a - 3, y0 + 1.2, 88 - l * .4), (a - 4.5, y0 + .2, 88 - l), w * .9, .4, along((.0, B['s1']), (1, B['s2'])), k=1.2)
    # the skull: a mask of shale with a long muzzle
    c.add((12, 0, 124), (16, 0, 128), 7.8, 7.4, one('head'), 3)
    m = dict(tag='mask')
    c.add((17.5, 0, 131), (10, 0, 135.5), 6.4, 5.6, one('head'), 1.0, flat=wide(1.16), **m)
    c.add((20.5, 0, 126), (27.6, 0, 116.6), 4.6, 2.5, one('head'), 1.4, flat=wide(1.12), **m)
    pair((25.0, .8, 129.6), (14.5, 9.4, 134.8), 2.0, 2.3, one('head'), k=.9, **m)
    pair((23.0, 4.0, 121.6), (12.5, 9.2, 125.4), 2.3, 2.2, one('head'), k=1.0, **m)
    c.add((26.0, 0, 129.4), (28.6, 0, 119.6), 1.2, 1.9, one('head'), .8, **m)
    c.add((15.6, 0, 137.6), (4.5, 0, 141.4), 1.9, 1.2, one('head'), 1.0, **m)
    pair((23.5, 2.4, 114.6), (12.0, 6.8, 118.6), 2.2, 1.7, one('head'), k=1.0, **m)            # the jaw
    c.add((25.5, 0, 113.4), (22.0, 0, 114.6), 2.4, 2.6, one('head'), 1.4, **m)
    c.cut((26.4, 4.7, 126.6), (18.0, 6.6, 128.8), 2.7, 2.2, .6, 'socket', both=True)
    c.cut((31.0, 0, 117.2), (17, 0, 118.2), .8, 1.3, .4, 'mouth', flat=wide(3.4))
    # only painted: ribs, sinews, cracks of the mask
    for i in range(4):
        z = 103 - 4.4 * i
        c.path([(9.5 - .7 * i, 2.0, z), (7.0 - .8 * i, 8.0 - .7 * i, z + 1.6), (.5 - .4 * i, 12.5 - 1.6 * i, z + 4.4)], K.shape((0, .5), (.4, 1.0), (1, .5)), None, .9, None, how='fine', n=4)
    c.path([(20.5, 1.8, 135.4), (15.5, 4.0, 138.6), (8.5, 3.6, 141.0)], .35, None, .5, None, how='groove', n=4)
    c.path([(22.0, 7.0, 120.8), (17.0, 9.6, 122.2), (12.0, 10.2, 124.6)], .35, None, .5, None, how='groove', n=4)
    return c


def voidling_paint(B):
    c = voidling_clay(B)
    lines = []
    for pts, w in (([(9, 0, 101), (10, 5, 106), (3, 14, 112), (-3, 23, 106), (-3, 28, 92)], .34), ([(10, 0, 98), (9, 2, 88), (11, 1, 76), (6, 1, 60), (3, 2, 44), (3, 1, 26)], .32),
                   ([(9, 0, 101), (8, 9, 100), (0, 12, 96), (-8, 8, 92)], .24), ([(-14, 0, 110), (-15, 6, 106), (-12, 13, 108), (-11, 22, 104), (-11, 27, 92)], .28), ([(-13, 0, 114), (-12, 0, 100), (-5, 1, 88), (0, 2, 74), (-4, 1, 60)], .32),
                   ([(10, 5, 106), (13, 4, 112), (9, 7, 118)], .22), ([(3, 14, 112), (0, 18, 120), (-8, 18, 119)], .22), ([(-3, 23, 68), (1, 23, 58), (5, 23, 50)], .22), ([(-2, 21, 62), (1, 17.4, 56), (5, 16, 50)], .18), ([(-2, 25, 62), (1, 28.2, 56), (5, 29, 50)], .18)):
        lines.append((S.traced(c, pts, 26), lambda f, w=w: w * (1.15 - .7 * f)))
    return S.Void(c, None, C.Wires(lines), .8)


def wisp(k, vis, hue='crystal'):
    """what leaves the lesser ones at their end: a spark with a tail of splinters, on the old bones that whirl upwards"""
    old, k.vis = k.vis, vis
    for i, (n, l, r) in enumerate((('Head Mesh02', 15.0, 4.0), ('headpiece', 12.0, 3.1), ('headpiece2', 9.5, 2.4), ('headpiece3', 7.0, 1.7))):
        W, at = {k.bone(n): 1.0}, k.pivot(n)
        S.gem(k, at, (1, .12 * (-1) ** i, .1 * i), l, r, W, 5 + i, 6 if i == 0 else 5, 'soul' if i == 0 else hue)
        if i < 2:
            k.glint(at, 15.0 - 5 * i, W)
        for j in range(2 if i < 3 else 0):
            a = 2.4 * i + 3.1 * j
            q = K.add(at, (-3.0 * j, (4.6 - .8 * i) * math.cos(a), (4.6 - .8 * i) * math.sin(a)))
            S.gem(k, q, (1, .3 * math.cos(a), .3 * math.sin(a)), l * .42, r * .42, W, 15 + i + 4 * j, 4, hue)
    k.vis = old


def voidling(data):
    k = S.Suit(data, 'Voidling')
    B = k.bones(VOIDLING)
    one = lambda n: {B[n]: 1.0}
    other = {B['a1']: B['b1'], B['a2']: B['b2'], B['h']: B['g']}
    k.vis = 0
    c = voidling_clay(B)
    care = lambda p: 5.0 if p[0] > 9 and p[2] > 112 else 2.4 if p[2] < 90 and p[1] > 13 else 1.0
    half = c.mesh(1.15, 1700, True, None, care, 1)
    skin = C.Skin([(half, 'vd_wraiths', 'voidling_paint', (B,), lambda p: 1.9 if p[0] > 9 and p[2] > 112 else 1.0)], 512).lay()
    k.put('skin', C.both(half, other))
    k.skin('skin', skin, True)
    for s, a1, h in ((1, 'a1', 'h'), (-1, 'b1', 'g')):
        m = lambda pts, s=s: [(x, y * s, z) for x, y, z in pts]
        for y, x in ((17.4, -2.2), (22.8, .2), (28.2, -2.0)):               # talons
            d = (y - 22.8) * .20
            S.claw(k, m([(x + 5.0, y + d, 45.6), (x + 5.8, y + d, 40.6), (x + 3.0, y + d * 1.2, 35.4)]), K.shape((0, 1.9), (.4, 1.35), (1, .06)), one(h), 'vein', (1, 0, 0))
        S.claw(k, m([(-5.7, 14.6, 56.6), (-4.4, 12.6, 52.4), (-5.0, 12.2, 48.4)]), K.shape((0, 1.9), (.4, 1.2), (1, .06)), one(h), 'vein', (1, 0, 0))
        # horns, and splinters of shale in the shoulders
        S.claw(k, m([(13.5, 7.4, 135.0), (8.0, 12.4, 141.0), (-1.0, 14.6, 146.5), (-10.5, 12.2, 147.5)]), K.shape((0, 2.5), (.45, 1.8), (1, .08)), one('head'), 'bone', (0, 0, 1))
        S.claw(k, m([(12.0, 9.6, 126.0), (6.0, 13.0, 126.4), (-.5, 13.6, 129.5)]), K.shape((0, 1.8), (.5, 1.2), (1, .06)), one('head'), 'bone', (0, 0, 1))
        for q, w, t in (([(-2, 13, 118), (-6, 18.5, 127), (-13, 24, 134)], 5.4, 2.4), ([(-5, 18, 116), (-10, 25, 121), (-17, 32, 123)], 4.8, 2.2), ([(-9, 9, 118), (-14, 11, 126), (-21, 13, 131)], 4.4, 2.0)):
            S.thorn(k, m(q), K.shape((0, w * .55), (.25, w * .62), (1, .2)), K.shape((0, t), (1, .3)), one(a1), (-.25, .5 * s, -.8))
        S.eye(k, (22.4, 5.3 * s, 127.4), (.86, .42 * s, .1), 1.75, one('head'))
        V.cuff(k, (-6.9, 26.4 * s, 91.5), (-6.1, 23.9 * s, 73.5), 5.5, 4.3, one('a2' if s > 0 else 'b2'), 1.3, (1, 0, 0), 10)      # the shackles of one that was bound once
        K.crystal(k, (-2.2, 27.6 * s, 82.0), (3.4, 31.0 * s, 85.6), 1.5, one('a2' if s > 0 else 'b2'), 5)
    for i, (y, z, l) in enumerate(((0, 100.6, 9.6), (2.6, 97.4, 6.4), (-2.4, 103.8, 6.8), (-2.2, 96.0, 5.0), (2.0, 105.4, 5.4))):       # the heart breaks out of the breast
        K.crystal(k, (7.4, y, z), (8.6 + l, y * 2.0, z + (z - 100.6) * .9 + 1.0), 2.1 if i == 0 else 1.5, one('chest'), 7 + i)
    tail = along((.0, B['pelvis']), (.16, B['s1']), (.36, B['s2']), (.56, B['s3']), (.78, B['s4']))
    hang = lambda p: tail((88 - p[2]) / 86.0)
    S.sash(k, [(9.4, 0, 90.5), (13.2, 0, 80), (12.0, 0, 66), (13.6, 0, 50)], K.shape((0, 4.4), (.6, 5.4), (1, 4.0)), hang, (0, 1, 0), (.02, .86), .3, 1.4)
    S.sash(k, [(-13.0, 0, 92.5), (-15.6, 0, 78), (-13.4, 0, 60)], K.shape((0, 5.6), (1, 4.6)), hang, (0, -1, 0), (.02, .7), .35, 1.2)
    wisp(k, 3)
    k.portrait(VOIDLING['head'], (16, 0, 124), 50, 26, 6)
    return k.finish(), k.pics, {'clay': c}


# --------------------------------------------------------------------------- Void Shade
SHADE = dict(VOIDLING, h='Bone_Hand_L', g='Bone_Hand_R')


def shade_clay(B):
    """a hooded watcher: nothing inside the cowl but darkness"""
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B['a1']: B['b1'], B['a2']: B['b2'], B['h']: B['g']}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    r = dict(tag='robe')
    c.path([(0, 0, 106), (3, 0, 94), (6, 0, 83), (4, 0, 70), (1, 0, 56), (-1, 0, 42), (1, 0, 26)], K.shape((0, 10.5), (.25, 7.6), (.5, 7.0), (.75, 4.2), (1, .6)),
           along((.05, B['chest']), (.2, B['pelvis']), (.34, B['s1']), (.5, B['s2']), (.66, B['s3']), (.9, B['s4'])), 3, 'robe', n=12)
    c.add((-1, 0, 105), (-3, 0, 113), 10.5, 9.4, one('chest'), 5, flat=wide(1.45), **r)
    c.add((-8, 0, 104), (-9, 0, 114), 7.5, 7.5, one('chest'), 5, flat=wide(1.5), **r)
    pair((-4, 11, 113), (-5, 18, 110), 6.8, 6.0, one('a1'), k=5, **r)
    pair((-5, 18, 109), (-6, 23, 91), 5.2, 4.4, along((.5, B['a1']), (1, B['a2'])), k=2.5, **r)
    pair((-6, 23, 91), (-4.8, 20.4, 73), 4.6, 6.6, along((0, B['a1']), (.15, B['a2']), (.8, B['a2']), (1, B['h'])), k=2.2, flat=((1, 0, 0), 1.3), **r)
    c.cut((-3.6, 19.4, 67), (-5.2, 21.4, 79), 6.2, 3.6, .5, 'inside', flat=((1, 0, 0), 1.35), both=True)
    pair((-5.6, 21.4, 82), (-3.6, 19.6, 65), 2.3, 1.9, one('h'), k=.8)
    pair((-3.6, 19.6, 66), (-2.0, 19.6, 60), 2.6, 3.2, one('h'), k=1.4, flat=((0, 1, 0), 1.4))
    # heavy folds
    for y0, x0, y1, x1, z1 in ((2.6, 11.5, 2.0, 8.0, 40), (7.4, 9.0, 5.2, 6.4, 46), (11.6, 2.0, 7.6, 1.4, 52), (10.0, -7.5, 6.4, -6.0, 44)):
        c.path([(x0 - 2, y0 + .6, 104), (x0 + .6, y0, 88), ((x0 + x1) * .5 + 1.5, (y0 + y1) * .55, 68), (x1 - 3, y1 * .55, z1)], K.shape((0, .6), (.3, 1.9), (.75, 1.5), (1, .3)), along((.05, B['chest']), (.25, B['pelvis']), (.45, B['s1']), (.7, B['s2']), (1, B['s3'])), 1.4, 'robe', n=6)
        c.path([(x0 - 2, -y0 - .6, 104), (x0 + .6, -y0, 88), ((x0 + x1) * .5 + 1.5, -(y0 + y1) * .55, 68), (x1 - 3, -y1 * .55, z1)], K.shape((0, .6), (.3, 1.9), (.75, 1.5), (1, .3)), along((.05, B['chest']), (.25, B['pelvis']), (.45, B['s1']), (.7, B['s2']), (1, B['s3'])), 1.4, 'robe', n=6)
    for x0 in (-9.5, -1.6):
        pair((x0, 20.5, 108), (x0 + .6, 25.6, 92), 1.0, 1.8, along((.4, B['a1']), (1, B['a2'])), k=1.4, **r)
        pair((x0 + .6, 25.6, 92), (x0 + 1.4, 24.6, 74), 1.8, 1.6, one('a2'), k=1.4, **r)
    # the cowl: a peak that hangs back, a wide mouth that looks a little upwards
    c.add((1, 0, 111), (8, 0, 118), 10.0, 10.6, along((.0, B['chest']), (.55, B['head'])), 3, **r)
    c.add((8, 0, 120.5), (14.5, 0, 122), 11.0, 10.4, one('head'), 3, flat=((0, 0, 1), 1.14), **r)
    c.add((9, 0, 129), (-4, 0, 136.5), 7.0, 3.8, one('head'), 4, **r)
    c.add((-4, 0, 136.5), (-18, 0, 135), 3.8, .8, one('head'), 2, **r)
    c.add((14, 0, 131.5), (22.5, 0, 131.0), 4.4, 1.7, one('head'), 2.4, flat=((0, 0, 1), .8), **r)           # its beak
    c.cut((36, 0, 124), (9.5, 0, 120), 8.6, 7.8, .7, 'inside', flat=((0, 0, 1), 1.2))
    c.path([(20.5, 0, 133.4), (18.8, 7.6, 130.0), (17.0, 10.6, 121.0), (15.0, 8.6, 111.0), (13.6, 0, 106.6)], 1.25, one('head'), .9, 'robe', n=8)
    c.path([(20.5, 0, 133.4), (18.8, -7.6, 130.0), (17.0, -10.6, 121.0), (15.0, -8.6, 111.0), (13.6, 0, 106.6)], 1.25, one('head'), .9, 'robe', n=8)
    for i in range(3):
        c.path([(9 - 4 * i, 10.8, 113 + 2 * i), (6 - 4 * i, 10.0, 122 + 2 * i), (3 - 4 * i, 5.0, 132 + i)], K.shape((0, .3), (.5, 1.1), (1, .3)), None, .8, None, how='fine', n=4)
    return c


def shade_paint(B):
    c = shade_clay(B)
    lines = []
    for pts, w in (([(9, 0, 98), (12, 0, 88), (11, 0, 74), (6, 0, 60), (2, 0, 44)], .42), ([(-14, 0, 118), (-16, 0, 104), (-6, 0, 90), (-1, 0, 74), (-3, 0, 56)], .36), ([(-9, 25, 104), (-11, 26, 92), (-9, 24, 76)], .30)):
        lines.append((S.traced(c, pts, 26), lambda f, w=w: w * (1.1 - .6 * f)))
    return S.Void(c, {'skin': S.tone(S.T_NIGHT, S.T_BLUE, 1.0, 'flesh', .8, .6)}, C.Wires(lines), 0.0, hot=(120, 176, 255), fade=(24, 96, .45))


def shade(data):
    k = S.Suit(data, 'Shade')
    B = k.bones(SHADE)
    one = lambda n: {B[n]: 1.0}
    other = {B['a1']: B['b1'], B['a2']: B['b2'], B['h']: B['g']}
    k.vis = 0
    c = shade_clay(B)
    care = lambda p: 2.6 if p[0] > 4 and p[2] > 104 else 1.0
    half = c.mesh(1.2, 1800, True, None, care, 1)
    skin = C.Skin([(half, 'vd_wraiths', 'shade_paint', (B,), lambda p: 1.4 if p[0] > 2 and p[2] > 104 else 1.0)], 512).lay()
    k.hollowed('skin', c, C.both(half, other))
    k.skin('skin', skin, True, rim=.35)
    stem = along((.05, B['pelvis']), (.18, B['s1']), (.36, B['s2']), (.58, B['s3']), (.85, B['s4']))
    hang = S.fall(92, 16, stem)
    for i, (deg, long_, w, top) in enumerate(((0, 70, 5.6, 86), (38, 54, 4.8, 88), (74, 62, 5.0, 90), (112, 50, 5.0, 91), (150, 66, 5.4, 91), (180, 76, 6.2, 91), (-150, 60, 5.4, 91), (-112, 66, 5.0, 90), (-74, 50, 5.0, 90), (-38, 62, 4.8, 88))):
        a = math.radians(deg)
        o = (math.cos(a), math.sin(a))
        q = lambda r, z, x: (x + o[0] * r, o[1] * r, z)
        S.rag(k, [q(6.6, top, 4), q(9.6, top - .22 * long_, 5), q(9.0, top - .55 * long_, 2), q(12.0, top - long_, 0)], K.shape((0, w * .8), (.5, w), (1, w * .9)), hang, (-o[1], o[0], 0), seed=20 + i, wave_=1.3, cols=3)
    cape = S.fall(118, 40, along((.10, B['chest']), (.40, B['pelvis']), (.60, B['s1']), (.85, B['s2'])))
    for i, (y, l) in enumerate(((0, 72), (8.4, 60), (-8.4, 64), (16.4, 46), (-16.4, 50))):       # the mantle down its back
        S.rag(k, [(-8 + abs(y) * .15, y, 118 - abs(y) * .22), (-17.5 + abs(y) * .1, y * 1.12, 106 - abs(y) * .2), (-19, y * 1.25, 118 - l * .6), (-24, y * 1.35, 118 - l)], K.shape((0, 4.2), (.4, 5.2), (1, 5.0)), cape, (0, -1, 0), seed=50 + i, wave_=1.6, cols=3)
    for s, a2, h in ((1, 'a2', 'h'), (-1, 'b2', 'g')):
        m = lambda pts, s=s: [(x, y * s, z) for x, y, z in pts]
        for i, (y, x, l) in enumerate(((15.8, -1.6, 31), (19.8, .4, 37), (23.6, -1.4, 32))):                       # fingers like long knives
            d = (y - 19.7) * .30
            S.thorn(k, m([(x - .4, y, 62.5), (x + 5.0, y + d, 60 - l * .30), (x + 6.0, y + d * 1.7, 60 - l * .64), (x + 1.0, y + d * 2.2, 60 - l)]), K.shape((0, 1.5), (.28, 2.5), (.6, 2.0), (1, .25)), K.shape((0, 1.3), (.5, .9), (1, .15)), one(h), (1, 0, 0), 7, 'vein', (.96, .04))
        S.thorn(k, m([(-4.4, 15.6, 63.5), (-1.0, 10.6, 57), (-2.0, 8.4, 45)]), K.shape((0, 1.4), (.4, 2.0), (1, .2)), 1.0, one(h), (1, 0, 0), 5, 'vein', (.96, .04))
        S.rag(k, m([(-10.5, 21.4, 82), (-13.5, 21.0, 70), (-14.0, 19.6, 54)]), 3.8, one(a2), (0, 1, 0), seed=70, cols=3, wave_=.8)                 # the open sleeve
        S.eye(k, (15.0, 3.9 * s, 121.6), (.92, .12 * s, .36), 1.9, one('head'))
        S.sash(k, m([(9.6, 5.4, 107), (12.8, 5.0, 98), (13.2, 4.6, 86), (13.6, 5.2, 72)]), K.shape((0, 2.6), (.6, 3.0), (1, 3.0)), S.fall(108, 66, along((.1, B['chest']), (.5, B['pelvis']), (.9, B['s1']))), (0, 1, 0), (.02, .86), .2, .5, cols=2)
        for q, w in (([(12.0, 7.6, 130.0), (6.0, 11.0, 138.0), (-3.0, 12.4, 144)], 2.6), ([(5.0, 9.4, 127.0), (-2.5, 13.8, 133), (-12, 15.4, 136)], 2.3)):               # a crown of thorns over the cowl
            V.leaf(k, m(q)[0], m(q)[2], (.2, s, -.3), w * .85, one('head'), .5, bend=-.16)
    V.leaf(k, (18.0, 0, 133.0), (5.5, 0, 154.0), (0, 1, 0), 2.7, one('head'), .5, bend=-.18)
    V.band(k, (5.6, 0, 89.5), (.12, 0, 1), 8.6, 5.4, 1.0, one('pelvis'), 12)
    K.crystal(k, (19.5, 0, 131.6), (24.6, 0, 136.4), 1.9, one('head'), 3)
    K.eyeball(k, (11.6, 0, 100.4), 3.5, one('chest'), 18.0)                                       # the eye that sees for the Void
    S.hoop(k, (13.2, 0, 101.0), (.95, 0, .31), 4.1, .85, one('chest'))
    wisp(k, 2)
    k.portrait(SHADE['head'], (10, 0, 125), 54, 24, 2)
    return k.finish(), k.pics, {'clay': c}


# --------------------------------------------------------------------------- Void Lord
LORD = dict(root='Bone_Root', chest='Bone_Chest', head='Bone_Head', tail='Bone_Stm05', a1='Bone_Arm1_L', h='Bone_Hand_L', f1='Finger_L1', f2='Finger_L2', f3='Finger_L3',
            b1='Bone_Arm1_R', g='Bone_Hand_R', e1='Finger_R3', e2='Finger_R2', e3='Finger_R1')
LORD_SIDE = (('a1', 'b1'), ('h', 'g'), ('f1', 'e1'), ('f2', 'e2'), ('f3', 'e3'))


def lord_clay(B, T):
    """one of the domanaar: a giant of night with a dying star in its open breast; T: the bones of its tail"""
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in LORD_SIDE}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    c.path([(-2, 0, 126), (2, 0, 108), (-3, 0, 86), (0, 0, 60), (9, 0, 36), (6, 0, 17), (-8, 0, 7)], K.shape((0, 17), (.2, 14), (.45, 9.6), (.7, 5.6), (1, .8)),
           along((.04, B['root']), (.16, T[0]), (.38, T[1]), (.62, T[2]), (.84, T[3])), 5, n=14)
    c.add((-1, 0, 124), (-3, 0, 142), 17, 21, along((0, B['root']), (.45, B['chest'])), 6, flat=wide(1.14))
    c.add((-5, 0, 150), (-8, 0, 170), 23, 21, one('chest'), 8, flat=wide(1.34))
    c.add((-17, 0, 156), (-20, 0, 180), 14, 15, one('chest'), 9, flat=wide(1.6))
    pair((-12, 8, 186), (-19, 28, 185), 10.5, 12, one('chest'), k=7)
    pair((4.5, 10, 174), (-3, 30, 177), 12.5, 10.5, one('chest'), k=9, flat=((1, 0, 0), .62))      # breast, a flat slab under its plates
    pair((9, 6.4, 134), (7, 6.4, 122), 6.4, 5.6, along((.2, B['chest']), (.9, B['root'])), k=4)       # belly
    pair((2, 17, 140), (0, 15, 124), 7, 6, along((.2, B['chest']), (.9, B['root'])), k=5)
    c.add((-7, 0, 184), (2, 0, 199), 11.5, 9.5, along((.2, B['chest']), (.9, B['head'])), 6)
    # arms: the short forearm and the huge hand hang on one bone
    pair((-19, 36, 180), (-20, 48, 174), 15.5, 14.5, one('a1'), k=8)
    pair((-20, 48, 172), (-20, 66, 150), 12.5, 10.5, one('a1'), k=6)
    pair((-14, 53, 166), (-15, 62, 153), 7, 6, one('a1'), k=4)
    pair((-20, 68, 149), (-18, 80, 129), 10.5, 11.5, along((.4, B['a1']), (1, B['h'])), k=5)
    pair((-18, 80, 130), (-13, 84, 110), 12.5, 9.6, one('h'), k=4)
    pair((-13, 85, 108), (-11, 86, 96), 9.4, 9.8, one('h'), k=4, flat=((1, 0, 0), 1.7))
    for pts, f, r in (([(2, 92, 92), (6.5, 96, 79), (5.5, 93, 65), (.5, 87, 56)], 'f3', (6.4, 4.4)), ([(-10, 95, 90), (-9, 101, 75), (-9.6, 98, 60), (-12, 91, 50)], None, (6.6, 4.5)),
                      ([(-22, 93, 92), (-27, 99, 78), (-28, 96, 64), (-27, 89, 54)], 'f2', (6.4, 4.4)), ([(-18, 77, 97), (-12, 68, 87), (-6, 65, 77), (0, 65, 69)], 'f1', (6.2, 4.3))):
        W = one(f) if f else {B['f2']: .5, B['f3']: .5}
        c_ = lambda t, W=W: W if t > .3 else {**{b: v * t / .3 for b, v in W.items()}, B['h']: 1 - t / .3} if t > 0 else {B['h']: 1.0}
        q = F.curve(pts, 5)
        for i in range(5):
            f0, f1 = i / 5.0, (i + 1) / 5.0
            pair(q[i], q[i + 1], r[0] + (r[1] - r[0]) * f0, r[0] + (r[1] - r[0]) * f1, lambda t, a=f0, b=f1: c_(a + (b - a) * t), k=2.0 if i else 3.0)
        pair(K.add(q[2], (0, 0, 0)), K.add(q[2], (0, .01, 0)), r[0] * .98, r[0] * .98, W, k=1.2)      # knuckles
    # the breast is open: a dying star burns in it
    c.cut((34, 0, 154), (8, 0, 154), 15.5, 13.5, 2.5, 'core')
    # sinews and ribs, only painted
    for i in range(4):
        z = 146 - 6.5 * i
        c.path([(14 - i, 11, z - 6), (8 - i, 19, z - 1), (-4, 25 - i, z + 6)], K.shape((0, .8), (.4, 1.7), (1, .8)), None, 1.5, None, how='fine', n=4)
    for i in range(3):
        c.path([(-10 + 5 * i, 60 - i, 172), (-10 + 4 * i, 70 - i, 158), (-12 + 3 * i, 79 - i, 144)], K.shape((0, .6), (.4, 1.4), (1, .6)), None, 1.3, None, how='fine', n=4)
    return c


def lord_paint(B, T):
    c = lord_clay(B, T)
    lines = []
    for pts, w in (([(12, 14, 156), (6, 24, 162), (-6, 38, 172), (-10, 56, 166), (-10, 74, 148)], .85), ([(12, 12, 166), (6, 20, 178), (-8, 30, 192), (-22, 44, 190)], .65), ([(-4, 90, 110), (0, 95, 92), (12, 96, 78), (11, 92, 64)], .6),
                   ([(-8, 94, 108), (-6, 102, 88), (-4, 104, 72), (-5, 99, 58)], .6), ([(-20, 92, 106), (-24, 102, 86), (-28, 103, 72), (-28, 97, 60)], .6), ([(12, 4, 140), (15, 5, 128), (14, 2, 112), (6, 3, 92), (4, 2, 70), (12, 2, 46)], .8),
                   ([(12, 11, 144), (8, 18, 134), (4, 17, 120), (4, 12, 104), (0, 9, 84), (2, 6, 62)], .6), ([(-34, 0, 176), (-32, 8, 160), (-24, 16, 142), (-14, 12, 122), (-10, 6, 104), (-10, 4, 84), (-4, 3, 60)], .75), ([(-30, 10, 184), (-34, 26, 178), (-34, 44, 176), (-33, 58, 160), (-30, 74, 146)], .65)):
        lines.append((S.traced(c, pts, 34), lambda f, w=w: w * (1.2 - .7 * f)))
    return S.Void(c, {'skin': S.tone(S.T_NIGHT, S.T_BLUE, .80, 'flesh', 1.9, .5), 'core': S.tone(S.T_VOID, None, .55, 'plain', 1.0, .10)}, C.Wires(lines), .9, None, (2.6, 8.0, 19.0), 1.6, 1.9, (104, 178, 255), .5, (6, 120, .5))


def lord(data):
    k = S.Suit(VF.warp(data, 'Death', [(0, 0), (3600, 3600)]), 'Lord')
    B, L = k.bones(LORD), k.life
    k.vis = 3
    T = [k.limb('LordTail1', L.sway((0, 1, 0), 5, 3100), on='Bone_Stm05', at=(2, 0, 112))]
    T.append(k.limb('LordTail2', L.sway((1, 0, 0), 8, 2700, .8), on=T[0], at=(-2, 0, 86)))
    T.append(k.limb('LordTail3', L.sway((0, 1, 0), 11, 2300, 1.7), on=T[1], at=(0, 0, 60)))
    T.append(k.limb('LordTail4', L.sway((1, 0, 0), 15, 1900, 2.6), on=T[2], at=(9, 0, 36)))
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in LORD_SIDE}
    c = lord_clay(B, T)
    care = lambda p: 2.2 if p[2] < 108 and p[1] > 56 else 1.5 if p[0] > 4 and p[2] > 132 else 1.0
    half = c.mesh(2.3, 2900, True, None, care, 1)
    skin = C.Skin([(half, 'vd_wraiths', 'lord_paint', (B, T), lambda p: 1.3 if p[2] > 170 and p[0] > -30 else 1.0)], 512).lay()
    k.put('skin', C.both(half, other))
    k.skin('skin', skin, True, rim=.5)
    # the star
    seen = k.limb('LordSeen', face=True, on='Bone_Chest', at=(9, 0, 154))
    disc = k.limb('LordDisc', L.turning(2600, 1, KB.unit((1, 0, .25))), on='Bone_Chest', at=(9, 0, 154))
    K.hole(k, (9, 0, 154), 6.6, B['chest'], seen, disc, (1, 0, .25), 2.7)
    for i in range(8):                                      # bronze teeth around the wound
        a = math.radians(22.5 + 45 * i)
        y, z = math.sin(a), math.cos(a)
        x = 17.5 - 5.0 * abs(y) + (2.0 if z < 0 else 0)
        V.leaf(k, (x - 1.0, 23.0 * y, 154 + 22.0 * z), (x + 3.4, 9.0 * y, 154 + 9.0 * z), (0, -z, y), 4.6, one('chest'), .30, bend=.16)
    for s, a1, h, f in ((1, 'a1', 'h', ('f3', 'f2', 'f1')), (-1, 'b1', 'g', ('e3', 'e2', 'e1'))):
        m = lambda pts, s=s: [(x, y * s, z) for x, y, z in pts]
        for c0, al, ou, w, l in (((-20, 51, 190), (0, .56, -.83), (0, .83, .56), 19, 36), ((-20, 35, 199), (0, .84, -.54), (0, .54, .84), 22, 37), ((-20, 15, 201), (0, .97, -.20), (0, .20, .97), 22, 36)):      # shoulder plates
            V.plate(k, m([c0])[0], m([al])[0], m([ou])[0], w, l, one(a1), .30, .16, curl=2.0)
        V.laid(k, c, m([(12, 14, 189), (17, 17, 177), (18, 16.5, 163)]), K.shape((0, 10.5), (.5, 12.5), (1, 7.0)), (0, 1, 0), one('chest'), 1.8, 'lame', 9, 6, puff=1.8)      # the plates of its breast
        V.cuff(k, m([(-19, 77, 142)])[0], m([(-14, 83.8, 110)])[0], 15.0, 11.4, one(h), 1.30, (1, 0, 0), 14)
        V.leaf(k, m([(-20, 90, 130)])[0], m([(-24, 97, 156)])[0], (1, 0, 0), 8.0, one(h), .3, bend=-.12)
        for q, w in (([(-19, 28, 198), (-24, 34, 222), (-36, 38, 244)], 6.6), ([(-21, 49, 198), (-26, 62, 216), (-38, 70, 232)], 6.0), ([(-22, 66, 186), (-28, 82, 194), (-40, 90, 206)], 5.0), ([(-34, 36, 196), (-50, 42, 208), (-66, 44, 218)], 5.4)):
            S.thorn(k, m(q), K.shape((0, w * .9), (.3, w), (1, .3)), K.shape((0, 2.8), (1, .3)), one(a1), (-.6, .2 * s, .5), 7)
        for i, (fn_, p0) in enumerate(((f[0], (.5, 87, 57)), (None, (-12, 91, 51)), (f[1], (-27, 89, 55)), (f[2], (0, 65, 70)))):      # talons
            W = one(fn_) if fn_ else {B[f[0]]: .5, B[f[1]]: .5}
            q = [p0, K.add(p0, (-1, -4.5, -8)), K.add(p0, (-4, -11, -14))] if i < 3 else [p0, K.add(p0, (3, 0, -8)), K.add(p0, (3, 3, -16))]
            S.claw(k, m(q), K.shape((0, 4.4), (.4, 3.0), (1, .1)), W, 'bone', (1, 0, 0))
        K.crystal(k, (-6, 92 * s, 122), (2, 100 * s, 125), 3.4, one(h), 12)
        # horns of the helm
        S.claw(k, m([(-3, 8, 222), (-9, 21, 230), (-13, 25, 246), (-6, 19, 262)]), K.shape((0, 5.0), (.45, 3.7), (1, .15)), one('head'), 'bone', (0, 0, 1))
        V.leaf(k, m([(6.5, 11.6, 216)])[0], m([(14.5, 8.0, 187)])[0], (1, 0, 0) if s > 0 else (-1, 0, 0), 6.0, one('head'), .3, bend=.05)       # guards of the cheeks
        V.leaf(k, m([(8.5, 6.0, 222)])[0], m([(4.0, 17.0, 246)])[0], (.3, s, .2), 5.0, one('head'), .3, bend=-.10)
        S.eye(k, (12.0, 5.2 * s, 211.5), (.95, .2 * s, .15), 2.8, one('head'))
    V.band(k, (0, 0, 121.5), (.03, 0, 1), 18.2, 10.0, 1.8, one('root'), 16)
    lord_helm(k, one('head'))
    # cloth: the player's colours before and behind, rags around
    stem = along((.0, B['root']), (.10, T[0]), (.34, T[1]), (.60, T[2]), (.85, T[3]))
    hang = S.fall(122, 14, stem)
    S.sash(k, [(18.5, 0, 121), (22.5, 0, 104), (18.0, 0, 82), (21, 0, 56)], K.shape((0, 8.6), (.6, 9.4), (1, 7.6)), hang, (0, 1, 0), (.02, .92), .22, 2.4)
    S.sash(k, [(-18.5, 0, 121), (-23, 0, 104), (-21, 0, 78), (-24, 0, 50)], K.shape((0, 11), (.6, 12), (1, 10)), hang, (0, -1, 0), (.02, .92), .22, 2.4)
    for i, (deg, l) in enumerate(((36, 74), (68, 88), (102, 78), (138, 92), (-36, 82), (-68, 74), (-102, 90), (-138, 80))):
        a = math.radians(deg)
        o = (math.cos(a), math.sin(a))
        q = lambda r, z, x: (x + o[0] * r, o[1] * r, z)
        S.rag(k, [q(16.5, 121, 0), q(21, 121 - .25 * l, 0), q(17, 121 - .6 * l, 0), q(19, 121 - l, 3)], K.shape((0, 7.4), (.5, 8.6), (1, 7.8)), hang, (-o[1], o[0], 0), seed=30 + i, wave_=2.2, cols=3)
    for i, (deg, z0) in enumerate(((25, 100), (150, 92), (-95, 96))):                             # limbs of shadow around the tail
        a = math.radians(deg)
        o = lambda r, b=0.0: (r * math.cos(a + b), r * math.sin(a + b))
        pts = [(o(8)[0], o(8)[1], z0), (o(19, .5)[0], o(19, .5)[1], z0 - 24), (o(20, 1.3)[0], o(20, 1.3)[1], z0 - 46), (o(27, 1.9)[0], o(27, 1.9)[1], z0 - 66), (o(38, 2.0)[0], o(38, 2.0)[1], z0 - 70)]
        K.tube(k, 'fit', K.Line(pts), lambda f: [(x * (5.2 * (1 - f) + .3), y * (5.2 * (1 - f) + .3)) for x, y in K.ROUND], lambda f, g: S.A.uv('hide', .1 + .8 * f, .05 + .9 * K.wave(g)), hang, (0, 0, 1), 14)
    k.burst('Death', 850, 1334, 1950, (0, 0, 154), 150, 'Bone_Chest')      # the star in his chest takes him
    k.portrait(LORD['head'], (4, 0, 205), 100, -20, 4)
    return k.finish(), k.pics, {'clay': c}


def lord_helm(k, W):
    """a crown of bronze around a head of black fire"""
    prof = [(10.8, 198, 1.0), (13.2, 205, .80), (14.0, 213, .55), (12.8, 221, .32), (8.6, 228, .14), (.6, 232, .0)]
    n, half = 14, 56
    rows = [[(-2 + r * math.cos(math.radians(half + (360 - 2 * half) * j / n)), r * .94 * math.sin(math.radians(half + (360 - 2 * half) * j / n)), z) for j in range(n + 1)] for r, z, v in prof]
    k.put('mail', K.outward(F.loft(rows, [[V.uv('lame', j / float(n), v) for j in range(n + 1)] for _, _, v in prof], W, crease=40)))
    face = [(4.0, 194), (8.4, 200), (10.4, 207), (10.6, 214), (9.0, 221), (4.0, 226)]
    k.put('deep', K.outward(F.loft([[(-.5 + r * math.cos(2 * math.pi * j / 10), r * .84 * math.sin(2 * math.pi * j / 10), z) for j in range(11)] for r, z in face], [[(j / 10.0, (z - 194) / 50.0) for j in range(11)] for _, z in face], W, 80)))
    V.plate(k, (-1.0, 0, 231.5), (.80, 0, -.60), (.60, 0, .80), 11.0, 16.0, W, .42, .10, ((0, .55), (.5, 1.0), (1, .95)), 'breast', 6, 3, 1.2, .1)                    # the brow
    V.leaf(k, (10.4, 0, 221), (1.5, 0, 259), (0, 1, 0), 6.4, W, .3, bend=-.14)
    K.crystal(k, (11.0, 0, 223.5), (17.0, 0, 229.5), 3.0, W, 3)
    S.thorn(k, [(11.2, 0, 220.5), (14.6, 0, 210), (12.8, 0, 200)], K.shape((0, 3.0), (.6, 2.0), (1, .3)), 1.6, W, (0, 1, 0), 4, 'bronze')
    for pts, w in (([(-4, 0, 224), (-11, 0, 240), (-22, 2, 254), (-28, 0, 274)], 13.0), ([(-6, 5, 222), (-17, 9, 236), (-25, 8, 254)], 9.0), ([(-6, -5, 222), (-17, -9, 235), (-27, -9, 250)], 9.0)):      # black fire behind the crown
        K.ribbon(k, pts, K.shape((0, w * .5), (.3, w), (1, .4)), W, 1, (0, 0, 1), 60.0, 9)


# --------------------------------------------------------------------------- Anomalus
ANOMALUS = dict(fall='bone_b0', chest='bone_b7', top='bone_b15', back='bone_b13', hump='bone_b25', neck='bone_b24', head='bone_b29', waist='bone_b5', low='bone_b12', tip='bone_b16',
                a1='bone_b30', a2='bone_b36', h='bone_b40', f1='bone_b43', f2='bone_b44', f3='bone_b45', t1='bone_b46', t2='bone_b52',
                b1='bone_b32', b2='bone_b39', g='bone_b41', e1='bone_b48', e2='bone_b49', e3='bone_b50', u1='bone_b51', u2='bone_b53')
ANOM_SIDE = (('a1', 'b1'), ('a2', 'b2'), ('h', 'g'), ('f1', 'e1'), ('f2', 'e2'), ('f3', 'e3'), ('t1', 'u1'), ('t2', 'u2'))


def anomalus_clay(B):
    """a rift that learned to walk: light in the shape of a hunched giant"""
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in ANOM_SIDE}
    pair = lambda *a, **k: c.pair(*a, mirror=other, **k)
    wide = lambda s: ((0, 1, 0), s)
    c.path([(-7, 0, 94), (-9, 0, 76), (-7, 0, 56), (-3, 0, 36), (-7, 0, 18), (-15, 0, 4)], K.shape((0, 16), (.2, 10.5), (.5, 6.6), (.8, 3.2), (1, .4)), along((0, B['chest']), (.2, B['waist']), (.45, B['low']), (.9, B['tip'])), 4, n=12)
    c.add((-8, 0, 92), (-5, 0, 110), 18, 19.5, along((.2, B['chest']), (.8, B['top'])), 6, flat=wide(1.3))
    c.add((-17, 0, 104), (-17, 0, 125), 15, 12.5, along((.2, B['back']), (.8, B['hump'])), 7, flat=wide(1.4))
    pair((-5, 18, 116), (-8, 36, 112), 12.5, 14.5, along((.2, B['top']), (.8, B['a1'])), k=6)
    pair((8, 9.5, 106), (6, 16, 104), 8, 7.5, one('top'), k=4)
    pair((5, 5, 88), (3, 5, 78), 5.5, 4.6, along((.2, B['chest']), (1, B['waist'])), k=3)
    pair((-8, 39, 108), (-11, 45, 88), 12.0, 8.0, along((.3, B['a1']), (1, B['a2'])), k=4)
    pair((-3, 43, 103), (-6, 46, 94), 5.5, 4.6, one('a1'), k=3)
    pair((-12, 46, 84), (-5, 53, 62), 8.6, 12.0, along((.1, B['a2']), (1, B['h'])), k=4)
    pair((-4, 53, 60), (-1, 55, 50), 11, 9.0, one('h'), k=4, flat=((1, 0, 0), 1.3))
    for pts, f, r in (([(7, 56, 50), (11, 58.5, 41), (11, 57, 31), (7, 52, 22)], ('f1',), (5.2, 3.0)), ([(-1, 60, 49), (0, 63.5, 38), (0, 61.5, 27), (-4, 56, 18)], ('f2',), (5.4, 3.0)), ([(-10, 59, 49), (-12, 62, 39), (-13, 60, 29), (-15, 55, 21)], ('f3',), (5.0, 2.8)),
                      ([(3, 47, 51), (8, 43.5, 43), (14, 42, 35), (17, 43, 27)], ('t1', 't2'), (4.8, 2.8))):
        W = along((.0, B['h']), (.22, B[f[0]]), (.6, B[f[0]]), (1, B[f[-1]]))
        c_ = F.curve(pts, 5)
        for i in range(5):
            pair(c_[i], c_[i + 1], r[0] + (r[1] - r[0]) * i / 5.0, r[0] + (r[1] - r[0]) * (i + 1) / 5.0, lambda t, i=i: W((i + t) / 5.0), k=1.6 if i else 2.6)
    c.add((6, 0, 114), (25, 0, 110), 11.5, 9.5, along((.1, B['top']), (.4, B['neck']), (1, B['head'])), 5)
    m = dict(tag='mask')
    c.add((26, 0, 111), (37, 0, 106), 9.4, 8.0, one('head'), 3)
    c.add((31, 0, 117), (24, 0, 121), 7.0, 6.0, one('head'), 1.0, flat=wide(1.15), **m)
    c.add((38, 0, 111), (44.5, 0, 98), 4.6, 2.4, one('head'), 1.4, flat=wide(1.2), **m)
    pair((41.0, 1.0, 114.5), (28, 10.2, 118.0), 2.2, 2.6, one('head'), k=.9, **m)
    pair((39.0, 5.0, 104.5), (26.5, 9.8, 107.5), 2.5, 2.2, one('head'), k=1.0, **m)
    c.cut((44, 5.2, 109.5), (33, 7.6, 111.5), 2.9, 2.5, .6, 'socket', both=True)
    return c


class Rift(S.Void):
    """a body of light in a shell of dark crystal: it burns in the cracks, most of all around the heart"""

    def last(self, p, m, tag, tags, c, g, light, open_):
        if tag in ('bronze', 'steel', 'socket'):
            return S.Void.last(self, p, m, tag, tags, c, g, light, open_)
        w = (C.noise(p[0] * .11, p[1] * .11, p[2] * .11) - .5) * 9.0
        q = (p[0] + w, p[1] - w * .7, p[2] + w * .5)
        d1, d2, own, v = C.cell(q[0] / 15.0, q[1] / 15.0, q[2] / 12.0)
        e1, e2, o2, v2 = C.cell(q[0] / 5.2, q[1] / 5.2, q[2] / 5.2)
        hot = math.exp(-((math.sqrt((p[0] + 3) ** 2 + p[1] ** 2 * .6 + (p[2] - 102) ** 2)) / 30.0) ** 2)
        wide = (.02 + .075 * C.step(.30, .75, C.noise(p[0] * .07 + 4, p[1] * .07, p[2] * .07)) + .09 * hot)
        f = 1.0 - C.step(wide * .35, wide, d2 - d1)
        f2 = (1.0 - C.step(.02, .10, e2 - e1)) * (.16 + .55 * hot) * C.step(.35, .6, C.noise(p[0] * .1, p[1] * .1 + 7, p[2] * .1))
        near = math.exp(-(d2 - d1) * 5.5)                  # the plates glow from below along their edges
        lit = max(f * (.62 + .38 * hot), f2)
        k = (.40 + .42 * own + .42 * (v[2] * .8 + v[0] * .5) + .12 * o2 + .25 * hot)
        q = tuple(x * k * (1 - .6 * f) for x in c)
        H = self.hot
        soft = near * (.24 + .5 * hot)
        s = tuple(lit * h * .92 + lit ** 3 * u + soft * h * .55 for h, u in zip(H, (60, 110, 50)))
        return tuple(a + b for a, b in zip(q, s)) + (255,) + tuple(max(a, .8 * b) for a, b in zip(g, s))


def anomalus_paint(B):
    c = anomalus_clay(B)
    return Rift(c, {'skin': S.tone(S.T_VIOLET, S.T_PINK, 1.0, 'flesh', 1.4, .2), 'mask': S.tone(S.T_VOID, None, 1.2, 'plain')}, None, .5, None, (2.0, 6.0, 14.0), 1.3, 1.4, (255, 118, 232), .5, (0, 90, .7))


def anomalus(data):
    k = S.Suit(data, 'Anomalus')
    B, L = k.bones(ANOMALUS), k.life
    k.vis = k.fade([(43333, 1.0), (44700, 1.0), (46100, 0.0), (46333, 0.0), (56667, 1.0), (58100, 1.0), (59500, 0.0), (59667, 0.0), (63333, 0.0), (64400, 0.0)])       # it burns out
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in ANOM_SIDE}
    c = anomalus_clay(B)
    care = lambda p: 2.6 if p[0] > 22 and p[2] > 92 else 1.8 if p[2] < 60 and p[1] > 38 else 1.0
    half = c.mesh(2.0, 2900, True, None, care, 1)
    skin = C.Skin([(half, 'vd_wraiths', 'anomalus_paint', (B,), lambda p: 1.6 if p[0] > 22 and p[2] > 92 else 1.0)], 512).lay()
    k.put('skin', C.both(half, other))
    k.skin('skin', skin, True, lit=False, rim=.55)
    for s, a1, a2, h, f in ((1, 'a1', 'a2', 'h', ('f1', 'f2', 'f3', 't2')), (-1, 'b1', 'b2', 'g', ('e1', 'e2', 'e3', 'u2'))):
        m = lambda pts, s=s: [(x, y * s, z) for x, y, z in pts]
        K.cluster(k, (-9, 40 * s, 121), (-.18, .5 * s, .85), 33, 6.4, 6, one(a1), 3 if s > 0 else 8, .8)
        K.cluster(k, (-20, 22 * s, 130), (-.55, .35 * s, .8), 24, 5.0, 4, one('hump'), 13 if s > 0 else 18, .7)
        for i, (p, w, l, r) in enumerate((((-12, 54, 78), (-.7, .9, .5), 17, 3.8), ((-8, 60, 70), (-.5, 1.0, .35), 14, 3.4), ((-15, 50, 88), (-.8, .6, .8), 13, 3.0))):
            K.crystal(k, m([p])[0], K.add(m([p])[0], KB.unit((w[0], w[1] * s, w[2])), l), r, one(a2 if i != 1 else h), 21 + i)
        for q, n_ in (((7, 52, 22), 0), ((-4, 56, 18), 1), ((-15, 55, 21), 2), ((17, 43, 27), 3)):                       # claws of crystal
            p = m([q])[0]
            K.crystal(k, K.add(p, (0, 0, 2.5)), K.add(p, (-3.0 if n_ < 3 else 2.0, -5.0 * s if n_ < 3 else 1.0 * s, -11.5)), 3.0 if n_ != 1 else 3.2, one(f[n_]), 31 + n_, 5)
        for p, w, l, r in (((25, 6.5, 121), (-.75, .55, .75), 21, 3.2), ((26, 9.5, 113), (-.85, .8, .25), 15, 2.6), ((30, 3.0, 123), (-.45, .2, .9), 17, 2.8)):     # its crown
            K.crystal(k, m([p])[0], K.add(m([p])[0], KB.unit((w[0], w[1] * s, w[2])), l), r, one('head'), int(l))
        S.eye(k, (38.6, 6.2 * s, 110.6), (.85, .45 * s, .1), 2.2, one('head'))
        S.sash(k, m([(-8.5, 62.5, 69), (-12.0, 66.0, 60), (-12.0, 65.0, 48), (-14.0, 66.5, 36)]), K.shape((0, 4.2), (.6, 5.0), (1, 4.2)), one(h), (1, 0, 0), (.02, .82), .25, .8, cols=2)
        for f, r in ((.16, 9.4), (.66, 12.2)):              # the bands that hold its arms together
            q = K.mix((-12, 46, 84), (-5, 53, 62), f)
            V.band(k, m([q])[0], (7, 7 * s, -22), r, 6.4, 1.3, along((.0, B[a2]), (1, B[h]))(f), 12)
    V.band(k, (-8.4, 0, 74.5), (.08, 0, 1), 12.4, 6.6, 1.3, one('waist'), 14)
    K.crystal(k, (30, 0, 124), (25, 0, 147), 3.8, one('head'), 5)
    K.crystal(k, (41.5, 0, 114.0), (47.0, 0, 118.5), 2.2, one('head'), 6)
    K.cluster(k, (-29, 0, 124), (-.62, 0, .8), 38, 7.0, 6, one('hump'), 4, .75)
    # its heart, and a rift that never closes behind it
    heart = k.limb('RiftHeart', L.pulse(.86, 1.16, 1700), on='bone_b7', at=(13, 0, 100))
    S.gem(k, (13, 0, 100), (.35, 0, 1), 20, 5.6, {heart: 1.0}, 7, 6, 'soul')
    k.glint((15, 0, 100), 15, {heart: 1.0})
    rift = k.limb('RiftBehind', L.pulse(.90, 1.10, 2900), on='bone_b7', at=(-46, 0, 112))
    K.tear(k, (-46, 0, 112), (1, 0, .12), 52, 19, {rift: 1.0}, 5, 28, 9.0)
    old, k.vis = k.vis, 60                                  # at its end the heart falls out of it and goes on burning on the ground
    fallen = {B['fall']: 1.0}
    S.gem(k, (-10, -3, 122.5), (.15, .1, 1), 24, 6.6, fallen, 7, 6, 'soul')
    k.glint((-10, -3, 123), 22, fallen)
    for i in range(5):
        a = 1.257 * i
        S.gem(k, (-10 + 9.5 * math.cos(a), -3 + 9.5 * math.sin(a), 117.5 + (i % 2)), (.9 * math.cos(a), .9 * math.sin(a), .5), 9, 2.0, fallen, 80 + i, 5)
    k.vis = old
    # what the rift broke off circles around it
    r1 = k.limb('RiftRing', L.turning(5200, 1), on='bone_b5', at=(-8, 0, 60))
    r2 = k.limb('RiftRing2', L.turning(3600, -1), on='bone_b12', at=(-7, 0, 36))
    rnd = random.Random(9)
    for i in range(7):
        a, r, z = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / 7, rnd.uniform(25, 33), rnd.uniform(52, 72)
        S.gem(k, (-8 + r * math.cos(a), r * math.sin(a), z), (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 1), rnd.uniform(9, 17), rnd.uniform(2.0, 3.6), {r1: 1.0}, 40 + i, 5)
    for i in range(5):
        a, r, z = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / 5, rnd.uniform(13, 19), rnd.uniform(20, 42)
        S.gem(k, (-7 + r * math.cos(a), r * math.sin(a), z), (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 1), rnd.uniform(6, 11), rnd.uniform(1.5, 2.4), {r2: 1.0}, 60 + i, 5)
    for j, (r0, z0, z1, bone) in enumerate(((21, 74, 26, r1), (13, 48, 4, r2))):
        for q in range(2):
            pts = [(-8 + r0 * (1 - .55 * f / 8.0) * math.cos(math.pi * q + f * .62), r0 * (1 - .55 * f / 8.0) * math.sin(math.pi * q + f * .62), z0 + (z1 - z0) * f / 8.0) for f in range(9)]
            K.ribbon(k, pts, K.shape((0, .6), (.4, 3.6), (1, .4)), {bone: 1.0}, 2, (0, 0, 1), 70.0, 14, False)
    S.sash(k, [(4.6, 0, 74), (8.0, 0, 62), (5.5, 0, 46), (8, 0, 30)], K.shape((0, 5.4), (.6, 6.2), (1, 5.0)), S.fall(74, 10, along((.0, B['waist']), (.4, B['low']), (1, B['tip']))), (0, 1, 0), (.02, .92), .2, 1.4)
    S.sash(k, [(-21, 0, 74), (-25, 0, 62), (-22, 0, 44), (-24, 0, 28)], K.shape((0, 7.0), (.6, 7.8), (1, 6.4)), S.fall(74, 10, along((.0, B['waist']), (.4, B['low']), (1, B['tip']))), (0, -1, 0), (.02, .92), .2, 1.4)
    k.crest()
    k.portrait(ANOMALUS['head'], (28, 0, 115), 80, 26, 6)
    return k.finish(), k.pics, {'clay': c}
