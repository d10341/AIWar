"""The two eredar women who serve the Void, modelled anew on the skeleton of the old witch (vd_flesh.py, vd_clay.py): the
horned witch in armour and rags, and the sorceress in her gown under a halo of shards. The face is that of a draenei, the
same people (from the pack of High Exarch Yrel), painted anew. Each function takes the old model and returns (new model,
{texture path: (image, mask)}, notes)."""
import math
import os
import random

import forge as F
import kitbash as KB
import vd_art as A
import vd_clay as C
import vd_flesh as S
import vd_kit as K
import vd_mail as V

UP = (0.0, 0.0, 1.0)
along = S.along
YREL = 'Yrel High Exarch - Draenei'
_ = 'eredarfemale_Bone'
EREDAR = dict(root=_ + '2_Root', waist=_ + '9', chest=_ + '16', neck=_ + '22', head=_ + '29', sl=_ + '23', al=_ + '30_Head', bl=_ + '36', cl=_ + '40', sr=_ + '26', ar=_ + '31_ArmL', br=_ + '39', cr=_ + '41',
              tl=_ + '7', kl=_ + '13', hl=_ + '19', fl=_ + '27_ShoulderR', tr=_ + '8', kr=_ + '14', hr=_ + '20', fr=_ + '28', f1=_ + '5', f2=_ + '11', f3=_ + '17', b1=_ + '6', b2=_ + '12', b3=_ + '18')
SIDES = (('sl', 'sr'), ('al', 'ar'), ('bl', 'br'), ('cl', 'cr'), ('tl', 'tr'), ('kl', 'kr'), ('hl', 'hr'), ('fl', 'fr'))


def side(s):
    return lambda pts: [(x, y * s, z) for x, y, z in pts]


def pack():
    import vd_assets as VA
    return os.path.join(os.path.dirname(VA.PACK), YREL)


# --------------------------------------------------------------------------- the face
HEAD_AT, HEAD_BIG = (2.4, 0.0, 135.6), 1.15                  # where the chin's root comes to lie, and how much larger


def face(k, B, name, ramp, eyes, marks, lips=None):
    """a draenei's head on the head bone. ramp: her skin; eyes: colour of their light; marks: [(points, width)] of signs on
    her face, in the picture's own 0..1; returns the matrix that places things around Yrel's head on hers"""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    m = KB.load(os.path.join(pack(), 'HighExarchYel.mdx'))
    g = KB.join(m.geos[3], m.geos[13])
    box = (.598, 0.0, 1.0, .925)
    T = []
    for t in g.T:                                           # without teeth and gums: her mouth stays shut
        u, v = [sum(g.UV[i][q] for i in t) / 3.0 for q in (0, 1)]
        if not (v > .845 and u < .885 or v > .86 and u < .90):
            T.append(t)
    at = {i: n for n, i in enumerate(sorted({i for t in T for i in t}))}
    h = g.copy()
    h.P, h.N = [g.P[i] for i in at], [g.N[i] for i in at]
    h.UV = [((g.UV[i][0] - box[0]) / (box[2] - box[0]), (g.UV[i][1] - box[1]) / (box[3] - box[1])) for i in at]
    h.W, h.T = [{B['head']: 1.0} for _ in at], [tuple(at[i] for i in t) for t in T]
    M = KB.shift((4.0, 0, 157.0), HEAD_AT, HEAD_BIG)
    k.put(name, KB.moved(h, M))
    im = Image.open(os.path.join(pack(), 'creaturedisplayextra-130257_hd.blp')).convert('RGB')
    w0, h0 = im.size
    im = im.crop((int(box[0] * w0), 0, w0, int(box[3] * h0))).resize((512, 512), Image.LANCZOS)
    r, gr, b = im.split()
    lum = im.convert('L')
    # what shines there is the painted light of her eyes
    cyan = ImageChops.subtract(gr, r).point([max(0, min(255, int((i - 26) * 5))) for i in range(256)])
    pic = Image.new('RGB', im.size)
    px, q = pic.load(), lum.load()
    tab = [C.look(ramp, min(255.0, 262.0 * (i / 255.0) ** 1.10)) for i in range(256)]
    tab = [tuple(int(max(0, min(255, c))) for c in t) for t in tab]
    for y in range(512):
        for x in range(512):
            px[x, y] = tab[q[x, y]]
    if lips:
        soft = Image.new('L', im.size, 0)
        ImageDraw.Draw(soft).polygon([(int(x * 512), int(y * 512)) for x, y in ((.335, .725), (.400, .700), (.424, .705), (.450, .700), (.515, .725), (.480, .765), (.425, .778), (.372, .765))], fill=150)
        pic = Image.composite(ImageChops.multiply(pic, Image.new('RGB', im.size, lips)), pic, soft.filter(ImageFilter.GaussianBlur(4)))
    ss = Image.new('L', (1024, 1024), 0)
    d = ImageDraw.Draw(ss)
    for pts, w in marks:
        l = [(x * 1024, y * 1024) for x, y in (F.curve(pts, 20) if len(pts) > 2 else F.even(pts, 6))]
        for i, (p, n) in enumerate(zip(l, l[1:])):
            f = i / float(len(l) - 2)
            d.line((p, n), fill=255, width=max(1, int(w * 2 * (.35 + .65 * math.sin(math.pi * (.12 + .80 * f))))))
    sign = ss.resize((512, 512), Image.LANCZOS)
    halo = ImageChops.add(sign, sign.filter(ImageFilter.GaussianBlur(5)).point([min(255, int(i * .9)) for i in range(256)]))
    glow = Image.merge('RGB', [halo.point([int(i / 255.0 * c * .85) for i in range(256)]) for c in eyes])
    e = Image.merge('RGB', [cyan.point([int(i / 255.0 * c) for i in range(256)]) for c in eyes])
    glow = ImageChops.add(glow, e)
    pic = Image.composite(Image.new('RGB', im.size, tuple(int(.75 * c) for c in eyes)), pic, ImageChops.add(sign.point([int(i * .8) for i in range(256)]), cyan))
    full = lambda x: Image.new('L', x.size, 255)
    path = A.DIR + '%s_%s.blp' % (k.name, name)
    pic, glow = pic.resize((256, 256), Image.LANCZOS).convert('RGBA'), glow.resize((128, 128), Image.LANCZOS).convert('RGBA')
    k.pics[path], k.pics[path[:-4] + '_glow.blp'] = (pic, full(pic)), (glow, full(glow))
    k.own[name] = lambda: k.layers([(0, 0x0, path, None, None), (3, 0x1, path[:-4] + '_glow.blp', None, None), (3, 0x3, S.RIM, None, .28)])
    # her eyes: Yrel's own balls, filled with light
    q = m.geos[4].copy()
    W = {B['head']: 1.0}
    u0 = A.uv('orb', .5, .5)
    out = []
    for s in (1, -1):
        c = [sum(p[a] for p in q.P if p[1] * s > 0) / sum(1 for p in q.P if p[1] * s > 0) for a in range(3)]
        out.append(KB.apply(M, tuple(c)))
        for i, p in enumerate(q.P):
            if p[1] * s > 0:
                q.UV[i] = (u0[0] + (p[1] - c[1]) * .004, u0[1] - (p[2] - c[2]) * .004)
    q.W = [dict(W) for _ in q.P]
    k.put('fit', KB.moved(q, M))
    for c in out:
        k.glint(K.add(c, (1.6, 0, 0)), 3.4, W)
    return M


# --------------------------------------------------------------------------- what both have in common
def hand_clay(H):
    """a hand that hangs down, its palm inwards; at home below the wrist"""
    c, W = C.Clay(), {H: 1.0}
    c.add((0, 0, 1.5), (.9, 0, -5.5), 2.5, 2.9, W, 2, flat=((0, 1, 0), .60))
    for x, l, y in ((-2.3, 6.6, -.9), (-.7, 8.4, -.6), (.9, 8.8, -.5), (2.5, 7.8, -.8)):
        c.path([(1.0 + x * .9, 0, -6.4), (1.2 + x * 1.12, y * .4 - .2, -7.4 - l * .5), (1.0 + x * 1.18, y * 2.2, -7.2 - l)], K.shape((0, 1.15), (.5, 1.0), (1, .55)), W, .7, n=4)
    c.path([(2.4, -.6, -1.5), (4.8, -1.6, -4.6), (5.6, -2.4, -8.6)], K.shape((0, 1.3), (.6, 1.05), (1, .6)), W, 1.0, n=4)
    return c


def hands(k, B, other, skin_parts, which):
    c = hand_clay(B['cl'])
    g = c.mesh(.62, 230)
    M = KB.shift((0, 0, 0), (3.2, 20.9, 82.5), 1.0, KB.axis_rot((0, 1, 0), 6))
    skin_parts.append((g, 'vd_eredar', 'hand_paint', (B['cl'], which), 1.5))
    return g, M


TONES = {
    'witch': {'skin': S.tone(S.T_RED, None, 1.0, 'smooth', 1.0, .0), 'robe': S.tone(S.T_ROBE, S.T_NIGHT, .92, 'cloth', .8), 'hair': S.tone(S.T_RAVEN, None, 1.5, 'hair', .50), 'belly': S.tone(S.T_ROBE, S.T_ROBE, .78, 'scale', 2.0)},
    'sorc': {'skin': S.tone(S.T_LILAC, None, 1.0, 'smooth', 1.0, .0), 'robe': dict(S.tone(S.T_BLUE, S.T_NIGHT, .86, 'cloth', .9), stars=1), 'hair': S.tone(S.T_SILVER, None, .95, 'hair', .50), 'belly': S.tone(S.T_NIGHT, S.T_NIGHT, .9, 'scale', 2.0)},
}
HOT = {'witch': (255, 96, 190), 'sorc': (150, 170, 255)}


def hand_paint(H, which):
    return S.Void(hand_clay(H), TONES[which], None, 0.0, None, (.8, 2.2, 5.0), .6, .6, HOT[which])


def trunk(c, B, pair):
    """bodice, neck, arms: the same slender build"""
    w = lambda s: ((0, 1, 0), s)
    c.add((1, 0, 86), (2.4, 0, 95), 10.4, 8.6, along((.2, B['root']), (1, B['waist'])), 4, 'robe', w(1.22))
    c.add((3, 0, 96), (4, 0, 105), 7.4, 7.0, along((.0, B['root']), (.5, B['waist'])), 5, 'robe', w(1.14))
    c.add((3.4, 0, 108), (.8, 0, 119), 7.8, 8.8, along((0, B['waist']), (.4, B['chest'])), 5, 'robe', w(1.18))
    c.add((5.4, 0, 115.5), (4.4, 0, 118), 6.6, 6.4, {B['chest']: 1.0}, 4, 'robe', w(1.45))
    c.add((-.4, 0, 121), (-.4, 0, 126.5), 7.0, 4.6, {B['chest']: 1.0}, 4, 'robe', w(1.32))
    pair((-.4, 5, 124.4), (-.6, 11.6, 124.6), 4.6, 4.7, along((.1, B['chest']), (1, B['al'])), 3.5, 'robe')
    c.add((0, 0, 125), (1.4, 0, 139), 3.9, 3.6, along((.1, B['chest']), (.5, B['neck']), (1, B['head'])), 2.0, 'skin')


# --------------------------------------------------------------------------- Voidbound Witch
def witch_clay(B):
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in SIDES}
    pair = lambda a, b, ra, rb, W, k=3.0, tag='skin', flat=None: c.pair(a, b, ra, rb, W, k, tag, flat, mirror=other)
    w = lambda s: ((0, 1, 0), s)
    trunk(c, B, pair)
    pair((-.6, 12.4, 124), (-1, 16.8, 107), 4.4, 3.4, along((0, B['al']), (.85, B['al']), (1, B['bl'])), 2.5)
    pair((-1, 17, 105.5), (3, 20.8, 86), 3.5, 2.5, along((.1, B['bl']), (.9, B['bl']), (1, B['cl'])), 2)
    pair((-.8, 8, 127), (-.8, 14, 125.4), 5.6, 5.8, along((.0, B['chest']), (1, B['al'])), 3, 'robe')
    # legs in hide, hooves
    pair((2, 6, 86), (7.6, 9.8, 53), 8.8, 5.4, along((.05, B['root']), (.3, B['tl']), (.88, B['tl']), (1, B['kl'])), 4, 'belly')
    pair((7.8, 10, 50), (-3.6, 12, 32), 5.3, 3.4, along((.05, B['kl']), (.88, B['kl']), (1, B['hl'])), 3, 'belly')
    pair((1.6, 11, 45), (-2.2, 11.8, 37), 4.7, 3.4, one('kl'), 2.5, 'belly')
    pair((-3.8, 12, 31), (3.4, 14, 10), 3.4, 3.4, along((.05, B['hl']), (.88, B['hl']), (1, B['fl'])), 2.5, 'belly')
    pair((3.4, 14, 9.5), (4.4, 14, 7.0), 3.9, 4.6, one('fl'), 2.0, 'hoof')
    for y in (11.7, 16.7):                                  # cloven hooves
        pair((3.6, y, 4.0), (10.8, y + (y - 14.2) * .25, 2.5), 3.7, 2.5, one('fl'), .8, 'hoof')
    c.path([(-6, 0, 88), (-13, 0, 82), (-20, 0, 70), (-25, 0, 55), (-27, 0, 42), (-34, 0, 27)], K.shape((0, 4.4), (.5, 2.7), (1, .7)), along((0, B['root']), (.2, B['b1']), (.45, B['b2']), (.85, B['b3'])), 1.0, 'skin', n=14)
    return c


def hair_clay(B, which):
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    H = one('head')
    c.add((.6, 0, 148.4), (-2.2, 0, 146.4), 8.3, 8.5, H, 3, 'hair')
    c.add((3.6, 0, 150.6), (-1, 0, 149.4), 7.2, 7.6, H, 2, 'hair')
    hang = lambda a, b: along((a, B['head']), (b, B['chest']))
    both = lambda pts, rad, W, k=1.2, n=9, flat=None: [c.path(side(s)(pts), rad, W, k, 'hair', flat, n=n) for s in (1, -1)]
    if which == 'witch':
        for i, (a, b) in enumerate(((0.0, 0.0), (1.9, 1.5), (3.8, 3.2))):      # swept back from the parting, over the shoulders
            both([(10.6 - a * .5, .9 + a * .7, 153.6 - .2 * a), (5 - a * .4, 4.6 + a * .8, 156.4 - a * .8), (-2 - a * .2, 8.2 + a * .4, 150 - a), (-6.5 + a, 9.0 + a * .3, 137 - b), (-7.5 + a * 1.3, 8.6 + a * .5, 122 - b), (-6 + a * 1.5, 7.0 + a * .9, 108 - 4 * b)],
                 K.shape((0, 1.1), (.25, 3.0), (.6, 3.1), (1, .5)), hang(.42, .72), 1.0, 11)
        both([(11.2, 2.4, 153.2), (12.6, 6.8, 150), (11.0, 9.0, 141), (10.4, 9.4, 130), (11.2, 8.6, 119), (10.8, 6.8, 108)], K.shape((0, .8), (.3, 1.9), (.65, 1.9), (1, .4)), hang(.40, .68), .8, 10)
        for y in (0, 3.4, -3.4):
            c.path([(-3, y * .6, 153.5), (-7.8, y, 146), (-9.6, y * 1.1, 132), (-10.4, y * 1.2, 117), (-10.0, y * .9, 99 + abs(y) * 2)], K.shape((0, 3.4), (.3, 4.0), (.7, 3.2), (1, .5)), hang(.35, .66), 1.2, 'hair', n=9)
    else:
        c.path([(9.4, 0, 153.4), (4.0, 0, 157.6), (-3.8, 0, 159.2), (-10.5, 0, 158.8)], K.shape((0, 1.4), (.4, 3.7), (1, 2.6)), H, 1.4, 'hair', n=8)
        for a in (0.0, 2.2, 4.2):                           # drawn up and back into one long tail
            both([(10.8 - a, 1.2 + a * .8, 153.4 - .3 * a), (5.5 - a, 4.4 + a * .9, 156.6 - a), (-3.5 - a * .3, 4.4 + a * .7, 157.4 - a * 1.5), (-10.5, 1.4 + a * .2, 158 - a * .5)], K.shape((0, .9), (.4, 2.6), (1, 2.0)), H, 1.0, 7)
        both([(10.6, 3.4, 152.4), (11.8, 7.4, 147), (10.6, 9.0, 137), (11.6, 8.0, 126), (12.4, 5.6, 116)], K.shape((0, .7), (.3, 1.3), (.65, 1.2), (1, .3)), hang(.40, .70), .7, 9)
        for y, x in ((0, 0.0), (2.3, 1.0), (-2.3, 1.0), (0, 3.4)):
            c.path([(-10, y * .4, 158.5), (-16.5 + x * .4, y * .8, 160), (-21.5 + x, y, 152), (-21.5 + x, y * 1.2, 134), (-19.5 + x, y * 1.2, 114), (-20.5 + x, y * .8, 92)], K.shape((0, 2.2), (.2, 2.9), (.6, 3.2), (1, .5)), hang(.34, .62), 1.0, 'hair', n=11)
    return c


def hair_paint(B, which):
    return S.Void(hair_clay(B, which), TONES[which], None, 0.0, None, (1.0, 2.8, 7.0), .7, .8, HOT[which])


def signs(clay, which):
    """burning signs on the skin of her arms and her shoulders"""
    lines = []
    for s in (1, -1):
        m = side(s)
        for pts, w in (([(3.4, 14.6, 121), (2.8, 17.6, 114), (2.6, 18.4, 108)], .34), ([(-3.6, 17.5, 119), (-3.0, 20.0, 112)], .3), ([(2.6, 16, 116.5), (4, 13.6, 113)], .26)):
            lines.append((S.traced(clay, m(pts), 14), lambda f, w=w: w * (1.1 - .7 * f)))
    return C.Wires(lines, 3.0)


def piping(clay, which):
    """seams of bronze on the bodice and down the legs"""
    lines = []
    for s in (1, -1):
        m = side(s)
        for pts, w, n in (([(11.5, 0, 107.5), (9, 6.5, 109.5), (2, 10.5, 112), (-6, 6.5, 114), (-8.5, 0, 114)], .55, 26), ([(10.6, 3.2, 109), (10.2, 3.0, 102), (10.6, 3.4, 96)], .42, 14), ([(4, 9.4, 110), (3.5, 8.6, 103), (3.4, 9.4, 96)], .42, 14),
                          ([(-4.5, 5.6, 111), (-4.4, 5, 103), (-5.4, 5.4, 96)], .42, 14), ([(4.0, 3.4, 127.5), (7.4, 7.2, 121.5), (4.6, 11.0, 115.5), (.5, 11.4, 113.0)], .5, 22), ([(-3.6, 3.4, 127.5), (-7.6, 6.6, 121), (-5.6, 9.2, 115.5)], .5, 18),
                          ([(-4.2, 13, 127), (-1, 13.8, 129.4), (3.4, 13, 127.4)], .5, 12), ([(3, 15.6, 86), (6, 15.4, 70), (8, 15.6, 56)], .45, 20)):
            lines.append((S.traced(clay, m(pts), n), w))
    return C.Wires(lines, 3.0)


def witch_paint(B):
    c = witch_clay(B)
    return S.Void(c, TONES['witch'], None, 0.0, signs(c, 'witch'), (1.2, 3.6, 8.5), .8, .9, HOT['witch'], .3, (0, 60, .60), None, piping(c, 'witch'))


def legs(B, soft=7.0):
    """shares for cloth around the legs: by its height and its side"""
    chain = along((.10, B['root']), (.34, B['tl']), (.50, B['tl']), (.62, B['kl']), (.76, B['kl']), (.92, B['hl']))
    other = {B[a]: B[b] for a, b in SIDES}

    def at(p):
        q = chain(max(0.0, min(1.0, (94.0 - p[2]) / 90.0)))
        l = C.step(-soft, soft, p[1])
        out = {}
        for b, v in q.items():
            r = other.get(b, b)
            if r == b:
                out[b] = out.get(b, 0) + v
            else:
                out[b], out[r] = out.get(b, 0) + v * l, out.get(r, 0) + v * (1 - l)
        return {b: v for b, v in out.items() if v > .01}
    return at


def skirt(k, B, a0, a1, z0, z1, front, back, wide, top, W, rag=.22, tiles=1.0, u0=0.0, n=6, m=8, wave=.9, seed=1, train=0.0, flare=.82):
    """cloth that falls from the belt: over the angles a0..a1 (0 in front, 90 at her left), from z0 to z1; front, back,
    wide: how far its hem reaches there; top: the same three at the belt"""
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.28)
    rows, vs = [], []
    for i in range(m + 1):
        f = i / float(m)
        g = f ** 1.12
        row = []
        for j in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * j / n)
            c, s = math.cos(a), math.sin(a)
            r = lambda t, h: t + (h - t) * (g ** flare)
            x = (r(top[0], front) if c > 0 else r(top[1], back + train * f * f)) * c
            y = r(top[2], wide) * s
            fold = 1.0 + wave * .075 * f * math.sin(ph + (a0 + (a1 - a0) * j / n) * math.radians(11.0))
            row.append((1.5 + x * fold, y * fold, z0 + (z1 - z0) * f))
        rows.append(row)
        vs.append(.62 * f / (1 - rag) if f < 1 - rag else .62 + .37 * (f - (1 - rag)) / rag)
    S.cloth(k, rows, vs, W, tiles, u0)


def horns(k, B, pts, r, region='bone', n=14, sides=8):
    for s in (1, -1):
        K.horn(k, side(s)(pts), r, {B['head']: 1.0}, n, sides, (0, s, 0), region)


def witch(data):
    k = S.Suit(data, 'Witch')
    B, L = k.bones(EREDAR), k.life
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in SIDES}
    k.vis = 0
    k.b.keep.append(8)                                      # the bones that remain of her in the end
    H, CH = one('head'), one('chest')
    M = face(k, B, 'face', S.T_RED, (255, 120, 214), [([(.452, .315), (.424, .350), (.452, .395), (.480, .350), (.452, .315)], 2.6), ([(.452, .415), (.452, .475)], 3.2), ([(.235, .60), (.265, .665), (.315, .715)], 3.0), ([(.615, .60), (.585, .665), (.535, .715)], 3.0),
                                                                  ([(.20, .635), (.215, .69)], 2.4), ([(.650, .635), (.635, .69)], 2.4), ([(.30, .33), (.36, .30)], 2.2), ([(.55, .33), (.49, .30)], 2.2)], (170, 60, 90))
    c, hc = witch_clay(B), hair_clay(B, 'witch')
    care = lambda p: 1.5 if p[2] < 14 else 1.0
    body, hair = c.mesh(1.15, 1050, True, None, care, 1), hc.mesh(1.0, 620, True)
    parts = [(body, 'vd_eredar', 'witch_paint', (B,), 1.0), (hair, 'vd_eredar', 'hair_paint', (B, 'witch'), 1.0)]
    hand, HM = hands(k, B, other, parts, 'witch')
    skin = C.Skin(parts, 512).lay()
    k.put('skin', C.both(body, other))
    k.put('skin', C.both(hair))
    q = C.carried(hand, HM)
    k.put('skin', q)
    k.put('skin', mirror(q, other))
    k.skin('skin', skin, True, rim=.32)
    # ---- curled horns, a crown of shards
    spiral = []
    for i in range(11):
        f = i / 10.0
        a, r = math.radians(62 + 330 * f), 9.6 - 4.4 * f
        spiral.append((1.0 + r * math.cos(a) - 1.5 * f, 7.6 + 9.5 * f ** .8, 148.0 + r * math.sin(a) - 1.0 * f))
    horns(k, B, [(5.5, 5.0, 153.0)] + spiral, K.shape((0, 3.3), (.35, 3.2), (.75, 1.9), (1, .25)), n=20)
    V.band(k, (2.6, 0, 151.6), (.10, 0, 1), 9.9, 2.3, .5, H, 18, .88)
    for y, z, l, w in ((0, 152.4, 11.5, 2.3), (3.6, 152.2, 8.4, 1.8), (-3.6, 152.2, 8.4, 1.8), (6.3, 152.0, 6.0, 1.5), (-6.3, 152.0, 6.0, 1.5)):
        x = 2.6 + 9.9 * math.sqrt(max(0, 1 - (y / 8.7) ** 2))
        V.leaf(k, (x + .4, y, z - .4), (x - .6 - abs(y) * .15, y * 1.45, z + l), (0, 1, 0), w, H, .5, bend=-.10)
    K.crystal(k, (12.6, 0, 151.4), (13.8, 0, 157.2), 1.3, H, 5, 5)
    # ---- armour
    V.band(k, (1.2, 0, 129.6), (.10, 0, 1), 4.6, 4.6, .7, along((.2, B['chest']), (1, B['neck']))(.6), 14, 1.05)
    V.laid(k, c, [(5, 0, 125.5), (11.4, 0, 117), (11.0, 0, 109), (10, 0, 102)], 10.4, (0, 1, 0), None, .8, 'breast', 10, 7, ((0, .62), (.3, 1.0), (.6, .72), (1, .05)), .6, puff=.5)
    V.laid(k, c, [(-6.4, 0, 124.5), (-8.2, 0, 116), (-5.6, 0, 107), (-4.4, 0, 100)], 9.0, (0, 1, 0), None, .8, 'lame', 8, 6, ((0, .8), (.3, 1.0), (.7, .6), (1, .05)), .6)
    V.band(k, (2.2, 0, 95), (0, 0, 1), 9.3, 4.4, .8, along((.4, B['root']), (1, B['waist']))(.5), 18, 1.22)
    V.boss(k, (12.0, 0, 94.6), (1, 0, .05), 3.6, one('root'), .5, 12)
    for s, q in ((1, 'l'), (-1, 'r')):
        m = side(s)
        W, U = one('a' + q), {B['a' + q]: .6, B['chest']: .4}
        for i, (p0, d, o, w, l) in enumerate((((-.8, 6.4, 133.2), (0, .86, -.50), (0, .46, .88), 10.6, 19), ((-.8, 12.4, 129.6), (0, .56, -.83), (0, .84, .54), 9.0, 16))):
            V.plate(k, m([p0])[0], m([d])[0], m([o])[0], w, l, U if i == 0 else W, .42, .22, curl=2.4, n=8)
        for q_, r in (([(-2.5, 10, 132), (-4.5, 14, 143), (-10, 17, 152)], 2.2), ([(-2.0, 14, 130), (-4.0, 20.5, 139), (-8, 25.5, 146)], 2.0), ([(-1.5, 17, 126), (-3.5, 25, 131), (-6, 31.5, 135)], 1.6)):
            S.thorn(k, m(q_), K.shape((0, r * 1.2), (.3, r * 1.2), (1, .2)), K.shape((0, r * .7), (1, .2)), U, (-1, 0, .3), 6)
        K.cluster(k, m([(3.5, 13, 129.5)])[0], m([(.45, .6, .7)])[0], 9, 1.9, 3, U, 3 if s > 0 else 8, .6)
        V.cuff(k, m([(-1.3, 16.6, 104)])[0], m([(2.4, 20.3, 89)])[0], 4.7, 3.4, one('b' + q), 1.32, (1, 0, 0), 12)
        S.thorn(k, m([(-3.6, 18.4, 100), (-9, 20.4, 106), (-15, 21.0, 114)]), K.shape((0, 2.2), (.3, 2.2), (1, .2)), K.shape((0, 1.1), (1, .2)), one('b' + q), (0, 0, 1), 6)
        V.cuff(k, m([(8.4, 9.8, 54)])[0], m([(-2.6, 11.8, 33.5)])[0], 6.8, 4.3, along((.05, B['k' + q]), (1, B['k' + q])), 1.22, (1, 0, .3), 12)
        V.leaf(k, m([(12.6, 9.6, 49)])[0], m([(12.4, 9.2, 65)])[0], (0, 1, 0), 4.0, one('k' + q), .5, bend=-.05)
        V.cuff(k, m([(-3.4, 12.1, 29)])[0], m([(2.0, 13.6, 13.5)])[0], 4.3, 4.4, one('h' + q), 1.0, (1, 0, 0), 10, region='cuff')
        V.laid(k, c, m([(2, 12.8, 93), (3, 15.4, 84), (4.4, 15.8, 74), (5.4, 15.6, 66)]), 7.4, (1, 0, 0), None, 1.1, 'lame', 6, 6, ((0, .8), (.3, 1.0), (.7, .72), (1, .06)), .7)
        # rags at her sides and behind, open for legs and tail
        lw = legs(B, 5.0)
        skirt(k, B, 28 * s, 66 * s, 95, 34, 17, 17, 17, (12.4, 11.8, 13.6), lw, .30, .55, .1, 4, 7, seed=4)
        skirt(k, B, 112 * s, 168 * s, 95, 12, 17, 19, 18, (12.4, 11.8, 13.6), lw, .24, .9, .6, 6, 9, seed=6)
    S.sash(k, [(12.4, 0, 92), (15.4, 0, 80), (17.0, 0, 68), (17.4, 0, 52), (17.0, 0, 38)], K.shape((0, 4.4), (.7, 5.6), (1, 5.0)), S.fall(92, 50, along((.0, B['f1']), (.34, B['f2']), (.72, B['f3']))), (0, 1, 0), (.0, .94), .2, .7)
    # ---- shards that circle around her
    ring = k.limb('Shards', L.turning(9000), on=B['root'], at=(2, 0, 112))
    for i in range(3):
        a = math.radians(120 * i + 20)
        b = k.limb('Shard%d' % i, L.hover(4.0, 2600 + 500 * i, i * 2.0), on=ring, at=(2 + 31 * math.cos(a), 31 * math.sin(a), 112 + 5 * i))
        S.gem(k, (2 + 31 * math.cos(a), 31 * math.sin(a), 112 + 5 * i), (.15 * math.cos(a), .15 * math.sin(a), 1), 11 - i, 2.2, {b: 1.0}, 60 + i, 5)
    k.portrait(EREDAR['head'], (3, 0, 147), 40, 22, 3)
    return k.finish(), k.pics, {'clay': c, 'hair': hc}


def mirror(g, other):
    """the same part on her other side"""
    r = g.copy()
    r.P, r.N = [(x, -y, z) for x, y, z in g.P], [(x, -y, z) for x, y, z in g.N]
    r.T = [t[::-1] for t in g.T]
    r.W = [{other.get(b, b): v for b, v in w.items()} for w in g.W]
    r.UV = list(g.UV)
    return r


# --------------------------------------------------------------------------- Void Sorceress
def sorc_clay(B):
    c = C.Clay()
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in SIDES}
    pair = lambda a, b, ra, rb, W, k=3.0, tag='skin', flat=None: c.pair(a, b, ra, rb, W, k, tag, flat, mirror=other)
    trunk(c, B, pair)
    pair((-.6, 12.4, 124), (-1, 16.8, 107), 4.8, 4.0, along((0, B['al']), (.85, B['al']), (1, B['bl'])), 2.5, 'robe')
    pair((-1, 17, 105.5), (3, 20.8, 86), 3.6, 2.4, along((.1, B['bl']), (.9, B['bl']), (1, B['cl'])), 2)
    return c


def gown_clay(B):
    """a gown that widens in heavy folds and drags behind her"""
    c = C.Clay()
    w = ((0, 1, 0), 1.10)
    W = {B['root']: 1.0}
    c.add((1.6, 0, 97), (1.8, 0, 82), 9.8, 13.2, W, 5, 'robe', w)
    c.add((1.8, 0, 80), (.2, 0, 46), 13.4, 17.0, W, 9, 'robe', w)
    c.add((.2, 0, 46), (-4.6, 0, 2), 17.0, 23.5, W, 9, 'robe', w)
    rnd = random.Random(8)
    for i in range(9):
        a0 = 10 + 20 * i + rnd.uniform(-3, 3)
        a, d = math.radians(a0), rnd.uniform(-4, 4)
        pts = []
        for z, r, x in ((86, 11.4, 1.8), (66, 14.4, 1.0), (44, 17.0, 0), (22, 20.4, -2.6), (2, 23.8, -4.6)):
            b = a + math.radians(d * (86 - z) / 40.0)
            pts.append((x + r * math.cos(b), max(.4, 1.10 * r * math.sin(b)), z))
        for s in (1, -1):
            c.path(side(s)(pts), K.shape((0, .3), (.4, 1.3), (1, 2.5)), W, 3.0, 'robe', n=6)
    return c


def gown_paint(B):
    c = gown_clay(B)
    ring = lambda z, w, n=60: (S.traced(c, [((-3.5 if z < 30 else 0) + 24 * math.cos(2 * math.pi * i / n), 26 * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)], 4 * n), w)
    gold = [ring(20.5, .60), ring(8.6, .75)]
    lit = []
    for i in range(18):                                     # burning signs along the hem
        a = 2 * math.pi * (i + .5) / 18
        P = lambda da, dz: (-3.8 + 26 * math.cos(a + da), 28 * math.sin(a + da), 14.5 + dz)
        q = ([(0, 3.4), (.055, 0), (0, -3.4), (-.055, 0), (0, 3.4)], [(0, 3.2), (0, -3.2)], [(-.05, 2.6), (.05, 0), (-.05, -2.6)])[i % 3]
        lit.append((S.traced(c, [P(*x) for x in q], 16) if len(q) > 2 else [S.traced(c, [P(*x) for x in q], 6)][0], .34))
    for s in (1, -1):
        gold.append((S.traced(c, side(s)([(12, 5.4, 92), (15, 7.6, 66), (17.6, 9.2, 40), (20, 10.6, 9)]), 40), .5))
    tone = dict(TONES['sorc'])
    tone['robe'] = dict(S.tone(S.T_BLUE, S.T_NIGHT, .98, 'cloth', 1.1), stars=1)
    return S.Void(c, tone, None, 1.0, C.Wires(lit, 3.0), (1.6, 5.0, 12.0), 1.0, 1.1, HOT['sorc'], .3, (0, 70, .62), None, C.Wires(gold, 4.0))


def sorc_paint(B):
    c = sorc_clay(B)
    return S.Void(c, TONES['sorc'], None, .8, None, (1.2, 3.6, 8.5), .8, .9, HOT['sorc'], .3, None, None, piping(c, 'sorc'))


def sorc(data):
    k = S.Suit(data, 'Sorc')
    B, L = k.bones(EREDAR), k.life
    one = lambda n: {B[n]: 1.0}
    other = {B[a]: B[b] for a, b in SIDES}
    k.vis = 0
    k.b.keep.append(8)
    H, CH = one('head'), one('chest')
    face(k, B, 'face', S.T_LILAC, (150, 214, 255), [([(.452, .30), (.452, .475)], 3.0), ([(.405, .385), (.452, .345), (.499, .385)], 2.6), ([(.300, .605), (.297, .70)], 2.8), ([(.600, .605), (.603, .70)], 2.8), ([(.262, .600), (.250, .655)], 2.2), ([(.638, .600), (.650, .655)], 2.2)], (120, 70, 150))
    c, hc, gc = sorc_clay(B), hair_clay(B, 'sorc'), gown_clay(B)
    body, hair = c.mesh(1.15, 620, True, None, None, 1), hc.mesh(1.0, 640, True)
    lw = legs(B, 11.0)

    def glide(p):                                           # she seems to float: only part of a step reaches the gown
        q = {b: v * .40 for b, v in lw(p).items()}
        q[B['root']] = q.get(B['root'], 0.0) + .60
        return q
    gown = C.draped(gc, [96.5, 92, 86, 79, 71, 63, 54, 45, 36, 28, 21, 15, 9, 3], [180.0 * i / 30 for i in range(31)], lambda z: (1.6 - 6.0 * ((96 - z) / 93.0) ** 2, 0.0), glide)
    parts = [(body, 'vd_eredar', 'sorc_paint', (B,), 1.0), (hair, 'vd_eredar', 'hair_paint', (B, 'sorc'), .8), (gown, 'vd_eredar', 'gown_paint', (B,), 1.0)]
    hand, HM = hands(k, B, other, parts, 'sorc')
    skin = C.Skin(parts, 512).lay()
    k.put('skin', C.both(body, other))
    k.put('skin', C.both(hair))
    q = C.carried(hand, HM)
    k.put('skin', q)
    k.put('skin', mirror(q, other))
    k.put('skin', C.both(gown, other))
    k.skin('skin', skin, True, rim=.32)
    # ---- long horns, a diadem, a halo of shards behind her head
    horns(k, B, [(4.4, 5.4, 153.2), (-1.5, 9.0, 158.0), (-10, 11.6, 160.6), (-20, 12.6, 160.0), (-30, 11.8, 164.5), (-36, 10.0, 172)], K.shape((0, 2.9), (.5, 2.1), (1, .2)), n=14)
    V.band(k, (2.6, 0, 151.4), (.10, 0, 1), 9.9, 1.8, .4, H, 18, .88)
    for y, z, l, w in ((0, 152.0, 13.5, 1.9), (3.4, 151.8, 6.5, 1.5), (-3.4, 151.8, 6.5, 1.5)):
        x = 2.6 + 9.9 * math.sqrt(max(0, 1 - (y / 8.7) ** 2))
        V.leaf(k, (x + .4, y, z - .4), (x - 1.4 - abs(y) * .15, y * 1.5, z + l), (0, 1, 0), w, H, .5, bend=-.12)
    K.crystal(k, (12.8, 0, 150.6), (13.6, 0, 157.6), 1.35, H, 5, 5)
    at = (-15.5, 0, 150.0)
    halo = k.limb('Halo', L.turning(16000, 1, (1, 0, 0)), on=B['chest'], at=at)
    HW = {halo: 1.0}
    K.broken_ring(k, at, (1, 0, 0), 25.0, HW, [(8, 82), (98, 172), (188, 262), (278, 352)], 1.35, 1.3, stars=(0, 90, 180, 270), ref=(0, 0, 1), size=.9)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        p = (at[0], 29.5 * math.sin(a), at[2] + 29.5 * math.cos(a))
        S.gem(k, p, (0, math.sin(a), math.cos(a)), 9.5 if i % 2 else 7.0, 1.6, HW, 70 + i, 5)
    # ---- the collar: a fan of night between ribs of bronze
    for s, q_ in ((1, 'l'), (-1, 'r')):
        m = side(s)
        W, U = one('a' + q_), {B['a' + q_]: .35, B['chest']: .65}
        S.fin(k, m([(3.4, 7.4, 127.6), (-.6, 9.8, 128.2), (-4.0, 8.6, 128.0), (-5.6, 5.4, 127.6), (-6.0, 2.4, 127.0)]), m([(4.6, 17.5, 140), (-3.0, 22.5, 148), (-10.0, 20.5, 155), (-14.0, 13.0, 157), (-14.5, 5.4, 153)]), CH, 1.0, 5, 3, (.0, 1.0), over=1.10, region='bronze')
        for i, (p0, p1, w) in enumerate((((.6, 9.0, 128.6), (-4, 26.0, 137.0), 3.6), ((.8, 11.6, 126.4), (-2, 29.0, 129.0), 3.4), ((1.0, 13.2, 123.6), (0, 27.5, 120.6), 3.0))):       # feathers of bronze on her shoulders
            V.leaf(k, m([p0])[0], m([p1])[0], (1, 0, 0) if s > 0 else (-1, 0, 0), w, W if i else U, .4, bend=.10)
        V.boss(k, m([(1.6, 12.6, 127.4)])[0], m([(.35, .55, .75)])[0], 3.4, U, .5, 12)
        # sleeves that open towards the hand
        rows, vs = [], []
        ax, o = K.Line(m([(-1.2, 16.8, 107.5), (.8, 18.9, 96), (3.2, 21.0, 83)])), (1, 0, 0)
        for i in range(8):
            f = i / 7.0
            r = K.shape((0, 4.3), (.35, 5.0), (1, 9.4))(f)
            fr = ax.frame(min(1.0, f), o)
            rows.append([K.add(K.spot(fr, r * math.cos(2 * math.pi * j / 12), r * .82 * math.sin(2 * math.pi * j / 12)), (-1, 0, 0), 7.0 * f * f * (.5 - .5 * math.cos(2 * math.pi * j / 12))) for j in range(13)])
            vs.append(.62 * f / .72 if f < .72 else .62 + .37 * (f - .72) / .28)
        S.cloth(k, rows, vs, one('b' + q_), 2.0)
        V.band(k, m([(-1.2, 16.9, 106.8)])[0], m([(.17, .18, -.97)])[0], 4.6, 3.0, .5, one('b' + q_), 12)
        for j in range(2):                                  # ribbons that hang from the belt
            y = 7.2 + 5.2 * j
            S.rag(k, m([(12.6 - 3.0 * j, y, 94), (16.6 - 3.4 * j, y + 2.4, 74), (19.4 - 3.4 * j, y + 4.2, 52), (21.4 - 3.2 * j, y + 5.0, 34 - 6 * j)]), 2.6, glide, m([(-.35 - .2 * j, .9, 0)])[0], seed=20 + j)
    # ---- the open robe over the gown
    skirt(k, B, 52, 308, 95.5, 24, 23.4, 27.0, 25.6, (12.8, 12.2, 14.2), glide, .26, 6.0, 0, 28, 10, wave=.6, seed=3, train=3.0, flare=.56)
    V.laid(k, c, [(5, 0, 125.0), (11.4, 0, 117), (11.0, 0, 110), (10, 0, 103)], 9.0, (0, 1, 0), None, .8, 'breast', 10, 7, ((0, .55), (.3, 1.0), (.6, .66), (1, .05)), .6, puff=.4)
    V.band(k, (1.2, 0, 129.8), (.10, 0, 1), 4.6, 5.0, .7, along((.2, B['chest']), (1, B['neck']))(.6), 14, 1.05)
    V.band(k, (2.2, 0, 95.6), (0, 0, 1), 9.5, 4.0, .8, along((.4, B['root']), (1, B['waist']))(.5), 18, 1.22)
    V.boss(k, (12.2, 0, 95.2), (1, 0, .05), 3.6, one('root'), .5, 12)
    S.sash(k, [(12.8, 0, 92.6), (15.8, 0, 78), (18.0, 0, 60), (19.6, 0, 42), (20.6, 0, 26)], K.shape((0, 4.2), (.7, 5.8), (1, 5.4)), S.fall(92, 50, along((.0, B['f1']), (.34, B['f2']), (.72, B['f3']))), (0, 1, 0), (.0, .94), .18, .7)
    # ---- a dying star she keeps at her side
    o = (13.0, 27.0, 128.0)
    star = k.limb('Star', L.hover(3.5, 3800), on=B['root'], at=o)
    spin = k.limb('StarRing', L.turning(5200, 1, KB.unit((.4, .2, 1))), on=star, at=o)
    K.ball(k, o, 3.6, {star: 1.0}, 'black', 12, 8)
    k.glint(o, 13.5, {star: 1.0})
    S.hoop(k, o, (.4, .2, 1), 6.6, .55, {spin: 1.0}, 16, 1.2)
    for i in range(3):
        a = 2 * math.pi * i / 3
        u = KB.unit(KB.cross((.4, .2, 1), (0, 0, 1)))
        v = KB.cross(KB.unit((.4, .2, 1)), u)
        d = K.add(tuple(x * math.cos(a) for x in u), v, math.sin(a))
        S.gem(k, K.add(o, d, 6.6), d, 4.6, .95, {spin: 1.0}, 90 + i, 5)
    k.portrait(EREDAR['head'], (3, 0, 149), 46, 22, 3)
    # the light that falls from her hands was fel green
    return S.sparks(k.finish(), ((255, 255, 255), (150, 112, 255), (52, 18, 150))), k.pics, {'clay': c, 'gown': gc}
