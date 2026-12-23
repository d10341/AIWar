"""The Highborne Servant rebuilt (see hb_remake.py): body, face, hair and shoulder plates of the pack's Highborne Mage in
the old worker's colours, on the old worker's skeleton with its animations; pick, gold sack and lumber are made here."""
import math

import kitbash as KB
import hb_remake as H
from hb_remake import add, dist, lerp, sub

FILES = 'Hero/Night Elf and Highborne Mage/Highborne Mage/Highborne_%s_Diffuse.dds'
K = .83                         # the Mage to the old worker's height
WIDE = 1.13                     # the old worker is broad-shouldered
HIPS = (0.4, -0.5, 50.6)
HEAD_K = 1.10


# --------------------------------------------------------------------------- parts of the Mage
def _grow(g):
    """the head a little larger, from the neck upwards"""
    import forge as F
    g = g.copy()
    for i, p in enumerate(g.P):
        k = 1 + (HEAD_K - 1) * F.step(91.5, 98.5, p[2])
        g.P[i] = (-1 + (p[0] + 1) * k, p[1] * k, 95 + (p[2] - 95) * k if p[2] > 91.5 else p[2])
    return g


def _parts():
    """{name: Geo}: body, face, eyes, hair, tassets, plates (shoulders)"""
    m = H.source('mage')
    g = m.geos[0]
    face, eyes, body = [], [], []
    for ts in KB.pieces(g):
        v = [g.P[i] for t in ts for i in g.T[t]]
        lo, hi = min(p[2] for p in v), max(p[2] for p in v)
        n = m.nodes[max(g.W[g.T[ts[0]][0]].items(), key=lambda q: q[1])[0]]['name']
        if '_eye_' in n:
            eyes += ts
        elif lo > 89 and hi > 99:
            face += ts
        else:
            body += ts
    out = {'body': KB.tidy(H._only(g, body)), 'face': _grow(KB.tidy(H._only(g, face))), 'eyes': _grow(KB.tidy(H._only(g, eyes)))}
    g = m.geos[1]
    out['skirt'] = KB.tidy(H._only(g, [t for ts in KB.pieces(g) if len(ts) > 100 for t in ts]))
    out['hair'] = _hair(m)
    g = m.geos[3]
    keep = []
    for ts in KB.pieces(g):
        n = m.nodes[max(g.W[g.T[ts[0]][0]].items(), key=lambda q: q[1])[0]]['name']
        if 'pauldron_02' in n:
            keep += ts
    out['plates'] = KB.tidy(H._only(g, keep))
    return out


def _hair(m):
    """the Mage's hair, longer at the back like the old worker's"""
    import forge as F
    g = _grow(m.geos[2])
    for i, p in enumerate(g.P):
        if p[2] < 99:
            back = F.step(3.0, -3.0, p[0]) * F.step(99, 95, p[2])
            z = 99 - (99 - p[2]) * (1 + .95 * back)
            # over the back of the vest, then straight down
            x = min(p[0], -9.3 - .35 * math.cos(p[1] * .5)) if back > .9 and p[2] < 95 else p[0]
            front = F.step(1.2, 2.6, p[0]) * F.step(97, 91, p[2])                  # the strands lie on the vest, not in it
            g.P[i] = (lerp((p[0],), (x,), back)[0] - .6 * back + .8 * front, p[1] * (1 - .10 * back), z)
    return g


# --------------------------------------------------------------------------- colours
SILVER = [(0, (14, 13, 22)), (40, (52, 50, 66)), (75, (104, 102, 120)), (110, (164, 163, 180)), (150, (214, 214, 228)), (200, (244, 245, 252)), (255, (255, 255, 255))]
SCALES = [(0, (3, 2, 8)), (50, (14, 11, 28)), (90, (40, 34, 66)), (120, (72, 64, 106)), (150, (118, 110, 152)), (190, (190, 186, 216)), (255, (244, 244, 255))]


def _lids(size):
    """(mask of the eyelids, mask of the lash lines) on the Mage's picture"""
    from collections import Counter
    from PIL import Image, ImageDraw
    m, g = H.source('mage'), _parts()['face']
    lid, lash = Image.new('L', size, 0), Image.new('L', size, 0)
    dl, da = ImageDraw.Draw(lid), ImageDraw.Draw(lash)
    at = lambda i: ((g.UV[i][0] % 1.0) * size[0], (g.UV[i][1] % 1.0) * size[1])
    for s in 'LR':
        for up in (True, False):
            n = m.byname[s + ('_upr' if up else '_lwr') + '_eyelid_bind_jnt']['id']
            ts = [t for t in g.T if sum(g.W[i].get(n, 0.0) for i in t) / 3 > .45 and all(at(i)[0] > 80 for i in t)]
            for t in ts:
                q = [at(i) for i in t]
                dl.polygon(q, fill=255)
                dl.line(q + q[:1], fill=255, width=5)
            if up:
                mid = sum(at(i)[1] for t in ts for i in t) / (3.0 * len(ts))
                edges = Counter(tuple(sorted((tuple(round(c, 1) for c in at(a)), tuple(round(c, 1) for c in at(b))))) for t in ts for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))
                for (a, b), k in edges.items():
                    if k == 1 and (a[1] + b[1]) / 2 > mid:
                        da.line([a, b], fill=255, width=4)
    return lid, lash


def colours(im):
    """the Mage's clothes as the old worker's: near-black violet plates, silver seams, lilac skin and bare upper arms;
    bracers and gems in team colour (the texture is see-through there)"""
    import forge as F
    import texatlas as TA
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    r, g, b = TA.planes(im)
    lum = TA.calc(lambda a: a['r'] * .30 + a['g'] * .59 + a['b'] * .11, r=r, g=g, b=b)
    clip = lambda a, x: a['min'](a['max'](x, 0), 1)
    soft = lambda m, k: TA.to_l(TA.calc(lambda a: a['x'] * 255.0, x=m)).filter(ImageFilter.GaussianBlur(k))
    lift = lambda k, c: TA.to_l(TA.calc(lambda a: a['x'] * k + c, x=lum))
    violet = soft(TA.calc(lambda a: clip(a, ((a['r'] + a['b']) / 2 - a['g'] - 20) / 14.0) * clip(a, (104 - a['l']) / 22.0), r=r, g=g, b=b, l=lum), .8)
    rosy = soft(TA.calc(lambda a: clip(a, ((a['r'] + a['b']) / 2 - a['g'] - 22) / 12.0) * clip(a, (a['l'] - 74) / 22.0), r=r, g=g, b=b, l=lum), .8)
    grey = soft(TA.calc(lambda a: clip(a, (9.0 - a['max'](a['max'](a['r'], a['g']), a['b']) + a['min'](a['min'](a['r'], a['g']), a['b'])) / 5.0), r=r, g=g, b=b), 1.0)
    area = lambda *boxes: _boxes(im.size, boxes)
    top = Image.new('L', im.size, 0)                            # face, ears, hands
    ImageDraw.Draw(top).polygon([(0, 0), (1024, 0), (1024, 380), (860, 440), (770, 478), (540, 500), (0, 480)], fill=255)
    # plates and seams everywhere below, contrast up
    out = TA.ramp(lift(1.42, -76), H.STEEL)
    plate = ImageChops.multiply(violet, ImageChops.invert(top))
    out = Image.composite(TA.ramp(lift(2.5, 34), H.PLATE), out, plate)
    # scales
    sc = area((470, 470, 935, 1024))
    out = Image.composite(TA.ramp(lift(1.25, -26), SCALES), out, ImageChops.multiply(sc, ImageChops.invert(soft(TA.calc(lambda a: clip(a, (a['l'] - 148) / 14.0), l=lum), 1.2))))
    # skin; scalp, mouth and nails keep their drawing
    skin = ImageChops.multiply(top, rosy)
    out = Image.composite(im.convert('RGB'), out, top)
    out = Image.composite(TA.ramp(lift(1.12, -22), H.SKIN), out, skin)
    scalp = soft(TA.calc(lambda a: clip(a, (a['b'] - a['r'] - 12) / 14.0) * clip(a, (110 - a['l']) / 20.0), r=r, b=b, l=lum), 1.5)
    out = Image.composite(TA.ramp(lift(1.3, 0), SILVER), out, ImageChops.multiply(ImageChops.multiply(scalp, top), area((60, 0, 620, 160))))
    # nails and the paint around the eyes were dark red
    warm = soft(TA.calc(lambda a: clip(a, (a['r'] - a['b'] - 6) / 10.0), r=r, b=b), .7)
    out = Image.composite(TA.ramp(lift(.62, 6), H.SKIN), out, ImageChops.multiply(warm, top))
    lid, lash = _lids(im.size)
    out = Image.composite(TA.ramp(lift(.26, 88), H.SKIN), out, lid.filter(ImageFilter.GaussianBlur(1.6)))
    out = Image.composite(Image.new('RGB', im.size, (26, 16, 46)), out, lash.filter(ImageFilter.GaussianBlur(.8)))
    out = H.mouth(out, im, [(222, 482), (228, 452), (330, 442), (398, 456), (362, 519), (224, 519)], [(853, 249), (1024, 206), (1024, 384), (945, 434), (872, 360)],
                  [(500, 440), (556, 366), (640, 358), (688, 384), (692, 470), (600, 500), (510, 500)])
    # bare upper arms with the shade of the muscles, dark leather below; the hem of the vest above is an arch
    arm = Image.new('L', im.size, 0)
    ImageDraw.Draw(arm).polygon([(132, 1332), (168, 1329), (230, 1297), (290, 1275), (353, 1267), (416, 1275), (480, 1297), (540, 1329), (572, 1332), (572, 1404), (132, 1404)], fill=255)
    trim = soft(TA.calc(lambda a: clip(a, (a['l'] - 142) / 16.0), l=lum), 1.0)
    muscle = TA.to_l(TA.calc(lambda a: a['l'] * .55 + 72 + (a['n'] - 128.0) * .55, l=lum, n=F.noise(im.size, 46, 91, 40).convert('F')))
    out = Image.composite(TA.ramp(muscle, H.SKIN), out, ImageChops.multiply(arm, ImageChops.invert(trim)))
    low = area((132, 1376, 512, 1604))
    out = Image.composite(TA.ramp(lift(1.7, 10), [(0, (4, 3, 9)), (60, (22, 16, 36)), (110, (50, 38, 72)), (180, (104, 88, 134)), (255, (190, 180, 210))]), out,
                          ImageChops.multiply(low, ImageChops.invert(trim)))
    out = out.convert('RGBA')
    # team colour: bracers and the ovals, gems on chest and belt
    team = ImageChops.multiply(grey, area((690, 1640, 936, 1816), (940, 660, 1012, 790), (550, 1024, 630, 1130), (490, 1140, 575, 1250), (530, 1405, 606, 1510), (620, 1090, 745, 1340)))
    gem = ImageChops.multiply(soft(TA.calc(lambda a: clip(a, (a['b'] - a['g'] - 82) / 26.0), g=g, b=b), 1.0), area((640, 1560, 716, 1650), (948, 1090, 1004, 1170)))
    keep = TA.to_l(TA.calc(lambda a: 255 - a['m'] * (1 - a['min'](a['max'](abs(a['l'] - 140.0) / 170.0, .06), .75)), m=team.convert('F'), l=lum))
    keep2 = TA.to_l(TA.calc(lambda a: 255 - a['m'] * (1 - a['min'](a['max']((a['l'] - 40.0) / 200.0, .08), .9)), m=gem.convert('F'), l=lum))
    dark = TA.ramp(lift(1.0, -20), [(0, (4, 5, 16)), (120, (40, 46, 84)), (170, (196, 204, 244)), (255, (255, 255, 255))])
    out.paste(dark.convert('RGBA'), (0, 0), ImageChops.lighter(team, gem))
    out.putalpha(ImageChops.darker(keep, keep2))
    return out


def _boxes(size, boxes):
    from PIL import Image, ImageDraw, ImageFilter
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    for q in boxes:
        d.rectangle(q, fill=255)
    return m


def plate_colours(im):
    """white shoulder plates with mauve seams: fields in team colour, seams silver"""
    import texatlas as TA
    from PIL import Image, ImageChops, ImageFilter
    r, g, b = TA.planes(im)
    lum = TA.calc(lambda a: a['r'] * .30 + a['g'] * .59 + a['b'] * .11, r=r, g=g, b=b)
    clip = lambda a, x: a['min'](a['max'](x, 0), 1)
    grey = TA.to_l(TA.calc(lambda a: 255.0 * clip(a, (8.5 - abs(a['r'] - a['g'])) / 4.0), r=r, g=g)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.1))
    lift = lambda k, c: TA.to_l(TA.calc(lambda a: a['x'] * k + c, x=lum))
    out = TA.ramp(lift(1.35, -62), H.STEEL)
    out = Image.composite(TA.ramp(lift(1.0, -36), [(0, (3, 4, 14)), (110, (34, 38, 70)), (190, (150, 160, 210)), (255, (255, 255, 255))]), out, grey).convert('RGBA')
    out.putalpha(TA.to_l(TA.calc(lambda a: 255 - a['m'] * (1 - a['min'](a['max']((196.0 - a['l']) / 250.0, .04), .60)), m=grey.convert('F'), l=lum)))
    return out


# --------------------------------------------------------------------------- moods of a working man
def working(name, n):
    k = name.lower()
    if k.startswith('attack') or 'work' in k:
        return dict(jaw=[(0, 0), (n * .25, .05), (n * .45, .34), (n * .6, .22), (n * .85, 0)], brow=[(0, .25), (n * .35, .9), (n * .7, .6), (n, .25)],
                    lids=[(0, 0), (n * .35, .30), (n * .55, .42), (n * .8, 0)])
    if k.startswith('death'):
        return H.warlike(name, n)
    if k.startswith('decay'):
        return dict(jaw=[(0, .22)], brow=[(0, -.2)], lids=[(0, 1)])
    if k.startswith('walk'):
        return dict(brow=[(0, .2 if k.strip() == 'walk' else .5)], jaw=[(0, 0 if k.strip() == 'walk' else .10)])
    if k.startswith('stand'):
        if n < 1800:
            return dict(lids=H.blinks(n * .5) if n > 1200 else [(0, 0)], brow=[(0, .1)])
        return dict(lids=H.blinks(n * .30, n * .74), brow=[(0, 0), (n * .4, 0), (n * .5, -.4), (n * .7, -.4), (n * .85, 0)],
                    look=[(0, 0), (n * .31, 0), (n * .34, -.7), (n * .52, -.7), (n * .56, .6), (n * .73, .6), (n * .77, 0)])
    return {}


# --------------------------------------------------------------------------- on the old skeleton
def _skeleton(b):
    nd = b.node
    op = {n['name']: n['pivot'] for n in b.m.nodes.values()}
    B = dict(pelvis=nd('Bone_Pelvis'), chest=nd('Bone_Chest'), head=nd('Bone_Head'))
    J = {}
    for s in 'LR':
        for a, q in (('uparm', 'Arm1'), ('forearm', 'Arm2'), ('hand', 'Hand'), ('thigh', 'Leg1'), ('shin', 'Leg2'), ('foot', 'Foot')):
            B[a + s] = nd('Bone_%s_%s' % (q, s))
        d = lambda q, p: KB.unit(sub(op['Bone_%s_%s' % (q, s)], op['Bone_%s_%s' % (p, s)]))
        J['legdir' + s] = (d('Leg2', 'Leg1'), d('Foot', 'Leg2'))
        J['armdir' + s] = (d('Arm2', 'Arm1'), d('Hand', 'Arm2'))
    return op, B, J


def _place(b, parts):
    """({name: Geo}, joints, bones, matrices); moves the pivots of the old skeleton"""
    m = H.source('mage')
    op, B, J = _skeleton(b)
    J['hips'] = HIPS
    c = (1.5, 0, 60.3)
    T = KB.mul(KB.mul(KB.shift((0, 0, 0), HIPS, 1.0), ((K, 0, 0, 0), (0, K * WIDE, 0, 0), (0, 0, K, 0))), KB.shift(c, (0, 0, 0), 1.0))
    flat = KB.shift(c, HIPS, K)                                 # for head and hair: not widened
    for s, sg in (('L', 1), ('R', -1)):
        J['hip' + s] = add(HIPS, (0, 6.8 * K * 1.06 * sg, 0))
    fi = {i: KB.ID for i in m.nodes}
    H.fist(m, 0, 'L', mats=fi)
    H.fist(m, 0, 'R', curl=(40, 58, 40), thumb=((.55, .70, .35), (.30, .92, .20), (.05, .98, .10)), mats=fi)
    pl = {}
    for s, sg in (('L', 1), ('R', -1)):
        at = KB.apply(T, (-3.2, 12.4 * sg, 88.4))
        pl[s] = b.bone('Pauldron' + s, B['chest'], at, KB.follow(b.m, B['chest'], B['uparm' + s], .55))
        B['pauldron' + s] = {pl[s]: 1.0}
    seg, bind = H.person('mage', J, B, K, 1.07, hand={'L': (1, 0, .03), 'R': (1, 0, 0)}, foot=-13, torso=T)
    for s, sg, side in (('L', 1, 'left'), ('R', -1, 'right')):
        # knees and feet look forwards more than the Mage's
        for n, j in ((s + '_leg_01_bind_jnt', 'hip'), (s + '_leg_02_bind_jnt', 'knee')):
            d = KB.unit(sub(J['knee' + s], J['hip' + s]) if j == 'hip' else sub(J['ankle' + s], J['knee' + s]))
            seg[n] = KB.mul(KB.about(KB.axis_rot(d, 11 * sg), J[j + s]), seg[n])
        # shoulder plates: a little larger, half turned down with the arm
        c_ = J['shoulder' + s]
        q = KB.mul(KB.about(KB.axis_rot((1, 0, 0), -17 * sg), c_), T)
        for n in ('_pauldron_01_bind_jnt', '_pauldron_02_bind_jnt'):
            seg[s + n] = KB.mul(KB.shift(c_, add(c_, (.2, .3 * sg, .3)), .97), q)
            bind[s + n] = {pl[s]: 1.0}
    out = {n: KB.place(m, parts[n], seg, bind, fi) for n in ('body', 'skirt')}
    out['plates'] = KB.place(m, parts['plates'], seg, bind)
    fb = H.face(b, 'mage', B['head'], KB.mul(flat, _grown()), working)
    hb = {None: {B['head']: 1.0}, 'bone_chest': {B['chest']: 1.0}, 'neck_bind_jnt': {B['chest']: .35, B['head']: .65}}
    hb.update(fb)
    for n in ('face', 'eyes'):
        out[n] = KB.place(m, parts[n], {None: flat}, hb)
    top, end = b.node('Hairtop'), b.node('hairend')
    hair = KB.place(m, parts['hair'], {None: flat}, {None: {B['head']: 1.0}, **{n: v for n, v in fb.items() if 'brow' in n or 'lid' in n}})
    z1, z0 = KB.apply(flat, (0, 0, 97))[2], KB.apply(flat, (0, 0, 78))[2]
    xm = KB.apply(flat, (1.0, 0, 0))[0]
    for i, p in enumerate(hair.P):
        if len(hair.W[i]) == 1 and B['head'] in hair.W[i]:
            front = p[0] > xm
            f = min(1.0, max(0.0, (z1 - p[2]) / ((z1 - z0) * (.55 if front else 1))))
            f = round((1.0 if front else .75) * f * f * (3 - 2 * f) * 12) / 12.0
            if f > 0:                                           # strands in front rest on the chest, the back swings with the old bones
                hair.W[i] = {B['head']: 1 - f, B['chest']: f} if front else {B['head']: 1 - f, B['chest']: f * .5, end: f * .5}
                hair.W[i] = {k: v for k, v in hair.W[i].items() if v > 0}
    out['hair'] = hair
    # -- pivots
    P = b.pivot
    nd = b.node
    def setp(name, p):
        P[nd(name)] = p
        return sub(p, op[name])
    waist = KB.apply(flat, (0, 0, 67.5))
    for n in ('Bone_Root', 'Bone_Pelvis', 'Bone_Chest'):
        setp(n, waist)
    mv = {}
    for s in 'LR':
        for n, q in (('Leg1', 'hip'), ('Leg2', 'knee'), ('Foot', 'ankle'), ('Arm1', 'shoulder'), ('Arm2', 'elbow'), ('Hand', 'hand')):
            mv[n + s] = setp('Bone_%s_%s' % (n, s), J[q + s])
    dh = setp('Bone_Head', KB.apply(flat, (-1.0, 0, 95)))
    e = KB.mul(flat, _grown())
    for s, sg, dn, pn in (('L', 1, 'Dummy04', 'BlizParticle07'), ('R', -1, 'Dummy03', 'BlizParticle06')):
        q = KB.apply(e, (5.9, 1.7 * sg, 104.1))
        setp(dn, q)
        setp(pn, q)
    setp('Hairtop', KB.apply(flat, (-6.0, 0, 103)))
    setp('hairend', KB.apply(flat, (-8.5, 0, 95)))
    setp('Head - Ref', KB.apply(flat, (0, 0, 104)))
    setp('Chest Ref', KB.apply(flat, (0, 0, 80)))
    for s, side in (('L', 'Left'), ('R', 'Right')):
        setp('Hand %s Ref ' % side, add(op['Hand %s Ref ' % side], mv['Hand' + s]))
        setp('Foot %s Ref ' % side, add(op['Foot %s Ref ' % side], mv['Foot' + s]))
    setp('OverHead Ref ', add(op['OverHead Ref '], (0, 0, 4)))
    # the middle of the closed left hand
    hand = [KB.apply(KB.mul(seg['bone_hand_left'], fi[m.byname['L_%s_finger_0%d_bind_jnt' % (f, j)]['id']]), H._bends(m, 0)['L_%s_finger_0%d_bind_jnt' % (f, j)])
            for f in H.FINGERS for j in (1, 2, 3)]
    grip = tuple(sum(p[k] for p in hand) / len(hand) for k in range(3))
    return out, J, B, dict(T=T, flat=flat, op=op, mv=mv, dh=dh, grip=grip, seg=seg)


def _grown():
    """matrix of _grow above the neck"""
    return KB.shift((-1, 0, 95), (-1, 0, 95), HEAD_K)


# --------------------------------------------------------------------------- his tools and loads
LEATHER = [(0, (10, 6, 12)), (70, (44, 28, 34)), (120, (92, 62, 58)), (160, (138, 100, 82)), (210, (196, 160, 126)), (255, (244, 220, 186))]
SACK = [(0, (20, 10, 4)), (60, (70, 40, 14)), (110, (134, 86, 30)), (150, (184, 130, 52)), (200, (232, 188, 98)), (255, (255, 238, 176))]
BARK = [(0, (8, 6, 7)), (60, (38, 28, 26)), (110, (78, 60, 50)), (150, (116, 94, 78)), (200, (164, 142, 120)), (255, (222, 206, 184))]
WOOD = [(0, (60, 34, 16)), (80, (142, 98, 52)), (130, (196, 152, 88)), (180, (232, 202, 134)), (255, (255, 242, 200))]


def pick(W, at):
    """a moonsilver pick; at: the middle of the hand on its handle, which runs along x: [(Geo, image)]"""
    import forge as F
    from PIL import ImageChops, ImageFilter
    sh = F.Sheet(-25, -23.5, 26, 23.5, 15, (24, 18, 40))
    P = lambda x, z, y: add(at, (x, y, z))
    out = []
    # -- the head: a crescent with two points
    n = 44
    mid = F.curve([(13.4, -21.8), (17.4, -14.6), (20.0, -7.0), (20.8, 0), (20.4, 7.0), (18.2, 15.0), (14.6, 22.6)], n)
    def wide(f):
        d = abs(f - .5) * 2
        return 6.4 * (1 - d ** 1.7) + .12 + 1.5 * F.bump(d, .34, .07) - 1.2 * F.bump(d, .46, .06)
    front, back = [], []
    for i, p in enumerate(mid):
        a, b = mid[max(0, i - 1)], mid[min(n, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dz)
        w = wide(i / float(n)) / 2
        front.append((p[0] + dz / k * w, p[1] - dx / k * w))
        back.append((p[0] - dz / k * w, p[1] + dx / k * w))
    prof = [(0, .05), (.12, .42), (.26, .92), (.33, 1.0), (.40, .78), (.60, .78), (.67, 1.0), (.74, .92), (.88, .42), (1, .05)]
    q_ = lambda q: H._between(front, back, q)
    for sg in (1, -1):
        rows, uvs = [], []
        for i in range(n + 1):
            d = abs(i / float(n) - .5) * 2
            th = 1.75 * (1 - d ** 2) + .10
            rows.append([P(*(lerp(front[i], back[i], q) + (sg * t * th,))) for q, t in prof])
            uvs.append([sh.uv(*lerp(front[i], back[i], q)) for q, _ in prof])
        out.append(F.loft(rows, uvs, W, flip=sg < 0, crease=26))
    # -- turned parts along the handle
    def turned(prof, e=2.0, m=12):
        rows, uvs = [], []
        for x, h, t in prof:
            row, ur = [], []
            for j in range(m + 1):
                a = 2 * math.pi * j / m
                c, s_ = math.cos(a), math.sin(a)
                k = (abs(c) ** e + abs(s_) ** e) ** (-1.0 / e)
                z, y = h * c * k, t * s_ * k
                row.append(P(x, z, y))
                ur.append(sh.uv(x, z))
            rows.append(row)
            uvs.append(ur)
        out.append(F.loft(rows, uvs, W, flip=True, crease=38))
    turned([(14.2, 1.2, 1.2), (14.6, 2.6, 2.4), (15.8, 2.8, 2.5), (16.3, 2.2, 2.1), (18.0, 3.7, 3.0), (22.6, 3.7, 3.0), (23.4, 2.6, 2.2), (24.6, .9, .9), (25.4, .05, .05)], 1.45)
    turned([(-24.4, .05, .05), (-23.8, 1.7, 1.7), (-22.2, 2.3, 2.3), (-20.6, 1.9, 1.9), (-19.9, 1.25, 1.25), (-19.5, 1.75, 1.75), (-18.5, 1.75, 1.75), (-18.1, 1.2, 1.2)], 1.6)
    turned([(-18.4 + 23.6 * i / 34.0, 1.28 + .13 * math.cos(2 * math.pi * i / 3.0), 1.28 + .13 * math.cos(2 * math.pi * i / 3.0)) for i in range(35)], 2.0, 10)
    turned([(4.8, 1.2, 1.2), (5.1, 1.85, 1.85), (6.3, 1.85, 1.85), (6.6, 1.25, 1.25), (9.4, 1.2, 1.2), (9.6, 1.5, 1.5), (10.2, 1.5, 1.5), (10.4, 1.2, 1.2), (14.6, 1.3, 1.3)], 2.0)
    for sg in (1, -1):
        out.append(F.dome(P(20.3, 0, sg * 2.7), (0, sg, 0), (1, 0, 0), 2.0, 2.0, .75, lambda x, y_, sg=sg: sh.uv(20.3 + 2.0 * x, -sg * y_ * 2.0), W, 14, 3))
    # -- art
    poly = lambda a, b: a + b[::-1]
    full = sh.mask(poly(q_(-.03), q_(1.03)))
    sh.solid(full)
    sh.put(full, (70, 70, 84))
    sh.metal(full, H.STEEL, .9, .8, 178, 8, False, 3)
    sh.sheen(full, 40, 2.2, .55, 41)
    for q0, q1 in ((-.02, .16), (.84, 1.02)):                   # ground edges, bright
        sh.rgb.paste((248, 250, 255), (0, 0), sh.mask(poly(q_(q0), q_(q1))).point([int(i * .62) for i in range(256)]))
    i0, i1 = int(n * .20), int(n * .80)
    fuller = sh.mask(poly(q_(.38)[i0:i1 + 1], q_(.62)[i0:i1 + 1]))
    sh.shadow(fuller, .12, .5)
    sh.put(fuller, F.relief(fuller, 5, H.ENAMEL, .8, 150, 12, 11))
    runes = []
    for i in range(i0 + 1, i1, 2):                              # moon runes in the fuller
        c = lerp(front[i], back[i], .5)
        if abs(c[1]) < 4.4:
            continue
        k = (i // 2) % 4
        if k == 0:
            runes.append(F.moon(c[0], c[1], .62, 100, .32, 90, 16))
        elif k == 1:
            runes += [F.band([(c[0] - .1, c[1] - .7), (c[0] - .1, c[1] + .7)], .26), F.band([(c[0] - .1, c[1] + .5), (c[0] + .5, c[1])], .22)]
        elif k == 2:
            runes.append([(c[0], c[1] - .75), (c[0] + .42, c[1]), (c[0], c[1] + .75), (c[0] - .42, c[1])])
        else:
            runes += [F.band([(c[0] - .45, c[1] - .55), (c[0] + .1, c[1]), (c[0] - .45, c[1] + .55)], .24), F.band([(c[0] + .1, c[1] - .55), (c[0] + .5, c[1]), (c[0] + .1, c[1] + .55)], .2)]
    m = sh.mask(*runes)
    sh.put(m.filter(ImageFilter.GaussianBlur(3)).point([int(i * .7) for i in range(256)]), (90, 130, 255))
    sh.put(m, (206, 230, 255))
    sh.metal(sh.strokes([(q_(.36)[i0:i1 + 1], .34), (q_(.64)[i0:i1 + 1], .34)]), H.STEEL, .14, 1.0, 205, 6, True, 7)
    # handle: dark leather, silver rings, violet wood
    rod = lambda a, b, h=2.4: sh.mask([(a, h), (b, h), (b, -h), (a, -h)])
    grip = rod(-18.5, 5.0)
    sh.solid(rod(-25, 15.5, 3))
    sh.put(grip, (30, 20, 34))
    wraps = [[(x, -2.2), (x + 1.35, -2.2), (x + 2.3, 2.2), (x + .95, 2.2)] for x in [-20.5 + 1.62 * i for i in range(16)]]
    sh.metal(ImageChops.multiply(sh.mask(*wraps), grip), LEATHER, .5, 1.1, 118, 22, True, 21)
    shaft = rod(5.0, 15.0)
    sh.put(shaft, F.relief(shaft, 7, [(0, (6, 4, 16)), (120, (44, 28, 84)), (190, (96, 72, 160)), (255, (190, 170, 240))], .7, 130, 26, 23))
    sh.metal(ImageChops.multiply(sh.strokes([([(6.6 + .1 * i, 1.15 * math.sin(i * .30)) for i in range(80)], .32)]), shaft), H.STEEL, .12, 1.0, 190, 6, True, 25)
    for a, b in ((-20.0, -18.2), (4.9, 6.5), (9.4, 10.4), (13.9, 16.4)):
        sh.metal(rod(a, b, 3.1), H.STEEL, .45, 1.1, 172, 9, True, 27)
    sh.metal(rod(-25, -20.0, 3.0), H.STEEL, .8, 1.1, 158, 10, True, 29)
    sh.etch(sh.strokes([([(-23.4, .9), (-22.2, 1.6), (-21, .9)], .16), ([(-23.4, -.9), (-22.2, -1.6), (-21, -.9)], .16)]), .7)
    box = sh.mask([(16.3, 2.2), (17.9, 4.2), (22.7, 4.2), (23.6, 2.6), (25.6, .2), (25.6, -.2), (23.6, -2.6), (22.7, -4.2), (17.9, -4.2), (16.3, -2.2)])
    sh.solid(box)
    sh.metal(box, H.STEEL, .6, 1.0, 150, 10, True, 31)
    ring = lambda r, cx=20.3: [(cx + r * math.cos(a * .1257), r * math.sin(a * .1257)) for a in range(50)]
    sh.metal(sh.mask(ring(2.75)), H.GOLD, .25, 1.0, 168, 8, True, 33)
    gem = sh.mask(ring(2.05))
    sh.put(gem, (12, 14, 42))
    sh.clear(gem, .16)
    lit = sh.mask([(19.6 + .55 * math.cos(a * .1257), .8 + .4 * math.sin(a * .1257)) for a in range(50)]).filter(ImageFilter.GaussianBlur(2))
    sh.put(lit, (240, 244, 255))
    sh.alpha = ImageChops.lighter(sh.alpha, lit)
    for z0, z1 in ((1.1, 2.6), (-2.6, -1.1)):                   # the round of the handle
        sh.shadow(ImageChops.multiply(sh.mask([(-18.5, z0), (14, z0), (14, z1), (-18.5, z1)]), rod(-18.5, 14.0)), .35, .45)
    return [(KB.join(*out), sh.image())]


def sack(W, at):
    """a leather sack of gold over the right shoulder. W: function point -> shares; at: how far the old one moved"""
    import forge as F
    import texatlas as TA
    from PIL import Image, ImageChops, ImageFilter
    line = F.curve([(3.4, -11.2, 82.6), (.4, -11.6, 81.2), (-3.4, -12.2, 79.0), (-9.5, -13.2, 75.4), (-18, -14.8, 69.8), (-27.5, -15.9, 64.0), (-39.2, -16.8, 60.2)], 26)
    size = F.curve([(0, 3.1), (.045, 1.5), (.085, 1.5), (.14, 3.4), (.24, 7.2), (.40, 11.2), (.58, 13.4), (.74, 13.2), (.87, 10.4), (.96, 5.6), (1.0, .15)], 60)
    def rad(f):
        for (a, x), (b, y) in zip(size, size[1:]):
            if f <= b:
                return x + (y - x) * (f - a) / max(1e-6, b - a)
        return size[-1][1]
    wob = [(3, 2.1, .9, .035), (5, -5.0, 2.2, .030), (7, 9.0, .4, .022), (11, 15.0, 4.0, .014)]
    nr, nc = 30, 26
    sh = F.Sheet(0, -3, 30, 24, 15, (120, 80, 30))
    rows, uvs, path = [], [], []
    for i in range(nr + 1):
        f = (i / float(nr)) ** 1.0
        j = min(25, int(f * 26))
        c = lerp(line[j], line[j + 1], f * 26 - j)
        d = KB.unit(sub(line[min(26, j + 1)], line[max(0, j - 1)]))
        X = KB.unit(KB.cross(d, (0, 0, 1)))
        Y = KB.cross(X, d)
        r = rad(f)
        pleat = .20 * F.bump(f, .12, .10) + .28 * F.bump(f, 0, .035)
        row, ur = [], []
        for k in range(nc + 1):
            a = 2 * math.pi * k / nc
            q = r * (1 + pleat * math.cos(9 * a + .7) + sum(w * math.sin(m_ * a + t * f + o) for m_, t, o, w in wob) * F.step(.12, .45, f) * (1 - F.step(.9, 1, f)))
            sag = -.9 * F.step(.2, .6, f) * (1 - F.step(.85, 1, f))
            row.append(add(add(add(c, X, q * math.cos(a)), Y, q * math.sin(a)), add(at, (0, 0, sag))))
            ur.append(sh.uv(30.0 * k / nc, 24 * (1 - f)))
        rows.append(row)
        uvs.append(ur)
        path.append((c, d, X, Y))
    out = [F.loft(rows, uvs, W, flip=True, crease=70)]
    # the cord around its neck: three turns and two hanging ends with tassels
    for t in (.052, .066, .080):
        j = t * 26
        c = lerp(line[int(j)], line[int(j) + 1], j - int(j))
        d = KB.unit(sub(line[int(j) + 1], line[int(j)]))
        X = KB.unit(KB.cross(d, (0, 0, 1)))
        Y = KB.cross(X, d)
        ring = [add(add(add(c, X, 1.95 * math.cos(a * math.pi / 7)), Y, 1.95 * math.sin(a * math.pi / 7)), at) for a in range(14)]
        out.append(F.sweep(ring, lambda f: F.circle(6, .42), lambda f, g: sh.uv(.5 + 8 * f, -2.3 + .9 * g), W, up=d, closed=True, flip=True, crease=80))
    # -- art: tanned hide with creases, a seam, the crescent of the Highborne in gold thread
    fine, mid_, big = F.noise(sh.size, 3, 81, 34).convert('F'), F.noise(sh.size, 14, 82, 34).convert('F'), F.noise(sh.size, 60, 83, 44).convert('F')
    creases = []
    import random
    rnd = random.Random(84)
    for i in range(34):
        x, y = rnd.uniform(0, 30), rnd.uniform(3, 23)
        l_ = rnd.uniform(1.5, 5.5) * (1.5 if y > 16 else 1)
        creases.append((F.curve([(x, y), (x + rnd.uniform(-1.4, 1.4), y - l_ * .5), (x + rnd.uniform(-2, 2), y - l_)], 10), F.taper(rnd.uniform(.25, .6), .02, .02)))
    cr = sh.strokes(creases).filter(ImageFilter.GaussianBlur(3)).convert('F')
    light = ImageChops.offset(sh.strokes(creases).filter(ImageFilter.GaussianBlur(4)), 6, 0).convert('F')
    lum = TA.calc(lambda a: 128 + (a['x'] - 128) * .7 + (a['y'] - 128) * .7 + (a['z'] - 128) * .8 - a['c'] * .36 + a['l'] * .16, x=fine, y=mid_, z=big, c=cr, l=light)
    sh.rgb = TA.ramp(TA.to_l(lum), SACK)
    top = sh.mask([(0, 24), (30, 24), (30, 19.5), (0, 19.5)]).filter(ImageFilter.GaussianBlur(22))
    sh.rgb = Image.composite(ImageChops.multiply(sh.rgb, Image.new('RGB', sh.size, (150, 128, 112))), sh.rgb, top)
    for x in (4.2, 19.2):                                       # seams with stitches
        sh.etch(sh.strokes([([(x, 0), (x + .25, 8), (x - .2, 16), (x, 24)], .22)]), .85)
        sh.metal(sh.strokes([([(x - .55, y), (x + .55, y + .25)], .20) for y in [.7 * i for i in range(35)]]), LEATHER, .1, 1.0, 190, 8, True, 85)
    for cx in (11.6, 26.4):
        cy, r = 9.6, 2.9
        em = [F.moon(cx, cy + 1.0, r, 96, r * .42), [(cx - r * .86, cy - r * .32), (cx, cy - r * .82), (cx + r * .86, cy - r * .32), (cx + r * .2, cy - r * 1.35), (cx, cy - r * 2.2), (cx - r * .2, cy - r * 1.35)]]
        sh.metal(sh.mask(*em), H.GOLD, .22, 1.0, 190, 12, True, 86)
        sh.metal(sh.strokes([(F.spiral(cx + s_ * 3.6, cy - 2.4, .1, .95, 90, 90 + s_ * 480, 30), F.taper(.3, .05, .26)) for s_ in (1, -1)]), H.GOLD, .12, 1.0, 180, 8, True, 87)
    cord = sh.mask([(0, -3), (9.2, -3), (9.2, -.7), (0, -.7)])
    sh.put(cord, (90, 54, 18))
    sh.metal(ImageChops.multiply(sh.strokes([([(x, -3), (x + .5, -.7)], .30) for x in [.5 * i for i in range(-1, 20)]]), cord), H.GOLD, .16, 1.0, 178, 10, True, 88)
    return [(KB.join(*out), sh.image())]


def logs(W, at):
    """three felled trunks tied into a bundle on the right shoulder; at: how far the old ones moved"""
    import forge as F
    import texatlas as TA
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    import random
    sh = F.Sheet(0, 0, 44, 26, 14, (60, 44, 38))
    out = []
    rnd = random.Random(91)
    trunks = [((-32.0, -25.9, 77.4), (28.5, -26.3, 77.6), 6.9, 6.2, 0), ((-29.5, -14.0, 77.0), (30.5, -14.3, 76.7), 5.7, 6.1, 2), ((-28.0, -20.2, 87.9), (25.5, -20.0, 87.7), 6.3, 5.8, 4)]
    nc = 22
    rings = []
    for a, b, r0, r1, seed in trunks:
        wob = [(k, rnd.uniform(0, 6.28), rnd.uniform(-3, 3), w) for k, w in ((2, .035), (3, .03), (5, .025), (9, .022), (11, .018))]
        surf = lambda f, t: (r0 + (r1 - r0) * f) * (1 + sum(w * math.sin(k * t + o + q * f) for k, o, q, w in wob))
        rows, uvs = [], []
        nr = 12
        bend = lambda f: .9 * math.sin(math.pi * f)
        P = lambda f, x, t, r: add(at, (x, lerp(a, b, f)[1] + r * math.cos(t), lerp(a, b, f)[2] + r * math.sin(t) + bend(f)))
        for i in range(nr + 1):
            f = i / float(nr)
            x = lerp(a, b, f)[0]
            rows.append([P(f, x, 2 * math.pi * k / nc, surf(f, 2 * math.pi * k / nc)) for k in range(nc + 1)])
            uvs.append([sh.uv(.2 + 25.6 * ((k / float(nc) + seed * .17) % 1.0 if k < nc else ((1 + seed * .17) % 1.0 or 1.0)), .3 + 25.4 * f) for k in range(nc + 1)])
        # keep the texture seam where the angle wraps
        base = [.2 + 25.6 * k / nc for k in range(nc + 1)]
        uvs = [[sh.uv(base[k], .3 + 25.4 * (i / float(nr))) for k in range(nc + 1)] for i in range(nr + 1)]
        out.append(F.loft(rows, uvs, W, crease=70))
        for f, sg in ((0.0, -1), (1.0, 1)):                     # cut ends: a bevelled rim and rings
            x = lerp(a, b, f)[0]
            tilt = rnd.uniform(-.10, .10)
            rr, uu = [], []
            for q, dx in ((1.0, 0.0), (.93, .75), (.5, .95), (.02, 1.0)):
                rr.append([add(P(f, x + sg * dx, 2 * math.pi * k / nc, surf(f, 2 * math.pi * k / nc) * q), (tilt * surf(f, 0) * q * math.sin(2 * math.pi * k / nc), 0, 0)) for k in range(nc + 1)])
                uu.append([sh.uv(34.8 + 7.6 * q * math.cos(2 * math.pi * k / nc), 8.2 + 7.6 * q * math.sin(2 * math.pi * k / nc)) for k in range(nc + 1)])
            out.append(F.loft(rr, uu, W, flip=sg < 0, crease=50))
        # a sawn-off branch or two
        for _ in range(2 if seed else 1):
            f, t = rnd.uniform(.2, .8), rnd.choice((.6, 1.5, 2.4, 4.4))
            c = P(f, lerp(a, b, f)[0], t, surf(f, t) - .8)
            d = KB.unit((rnd.uniform(.2, .6), math.cos(t), math.sin(t)))
            r = rnd.uniform(1.3, 1.9)
            path = [add(c, d, q) for q in (0, 1.4, 2.8, 2.81)]
            rad = lambda g, r=r: r * (1.25 if g < .2 else 1.0 if g < .9 else .02)
            q = F.sweep(path, lambda g: F.circle(8, rad(g)), lambda g, h: sh.uv(3 + 5 * h, 4 + 3 * g) if g < .9 else sh.uv(34.8, 8.2), W, up=(1, 0, .2), flip=True, crease=50)
            for i, p in enumerate(q.P):
                if dist(p, path[-1]) < r * 1.05 and KB.dot(q.N[i], d) > .7:
                    q.UV[i] = sh.uv(34.8 + (p[1] - path[-1][1]) * 2.2, 8.2 + (p[2] - path[-1][2]) * 2.2)
            out.append(q)
    # two ropes around the bundle: the outline of the three circles
    for x in (-15.5, 14.5):
        f = (x + 31.5) / 61.5
        cs = [(lerp(a, b, f)[1], lerp(a, b, f)[2] + .9 * math.sin(math.pi * f), (r0 + (r1 - r0) * f) * 1.03) for a, b, r0, r1, _ in trunks]
        pts = []
        for k in range(30):
            t = 2 * math.pi * k / 30
            c, s_ = math.cos(t), math.sin(t)
            y, z, r = max(cs, key=lambda q: q[0] * c + q[1] * s_ + q[2])
            pts.append((x + .5 * math.sin(2 * t), y + c * (r + .35), z + s_ * (r + .35)))
        ring = [add(at, p) for p in F.even(pts + pts[:1], 40)[:40]]
        out.append(F.sweep(ring, lambda g: F.circle(6, .85, .62), lambda g, h: sh.uv(27.4 + 15.8 * g, 18.6 + 2.4 * h), W, up=(1, 0, 0), closed=True, flip=True, crease=80))
    # -- art: bark
    w, h = sh.size
    def streaks(cell, ratio, seed, spread):
        n_ = F.noise((w, max(4, int(h / ratio))), cell, seed, spread)
        return n_.resize((w, h), Image.BICUBIC).convert('F')
    a, b, c, d = streaks(5, 9, 92, 60), streaks(12, 5, 93, 60), F.noise(sh.size, 3, 94, 30).convert('F'), F.noise(sh.size, 70, 95, 50).convert('F')
    lum = TA.calc(lambda q: 122 + (q['a'] - 128) * 1.0 + (q['b'] - 128) * .8 + (q['c'] - 128) * .5 + (q['d'] - 128) * .7, a=a, b=b, c=c, d=d)
    sh.rgb = TA.ramp(TA.to_l(lum), BARK)
    knots = []
    for i in range(7):
        x, y = rnd.uniform(2, 24), rnd.uniform(2, 24)
        for q in (1.5, 1.0, .5):
            knots.append(([(x + q * .7 * math.cos(t * .21), y + q * 1.5 * math.sin(t * .21)) for t in range(31)], .18))
    sh.etch(sh.strokes(knots), .8)
    cracks = []
    for i in range(46):
        x, y = rnd.uniform(0, 26), rnd.uniform(0, 26)
        cracks.append((F.curve([(x, y), (x + rnd.uniform(-.5, .5), y + 1.6), (x + rnd.uniform(-.6, .6), y + rnd.uniform(2.4, 5.5))], 8), F.taper(rnd.uniform(.16, .36), .02, .02)))
    sh.etch(sh.strokes(cracks), .9)
    # cut wood: rings, a split, a dark rim of bark
    disc = lambda r: [(34.8 + r * math.cos(t * .0785), 8.2 + r * math.sin(t * .0785)) for t in range(80)]
    sh.put(sh.mask([(26.4, 0), (44, 0), (44, 17), (26.4, 17)]), (62, 46, 38))
    face_ = sh.mask(disc(7.25))
    gr = F.noise(sh.size, 5, 96, 46).convert('F')
    sh.rgb.paste(TA.ramp(TA.to_l(TA.calc(lambda q: 156 + (q['g'] - 128) * .9, g=gr)), WOOD), (0, 0), face_)
    yr = []
    for i in range(1, 11):
        r = 7.2 * (i / 11.0) ** .9
        yr.append(([(34.6 + r * (1 + .03 * math.sin(3 * t * .1047 + i)) * math.cos(t * .1047), 8.3 + r * (1 + .03 * math.cos(2 * t * .1047 + i)) * math.sin(t * .1047)) for t in range(61)], .12 + .06 * (i % 3)))
    sh.rgb.paste((104, 66, 32), (0, 0), sh.strokes(yr).point([int(i * .62) for i in range(256)]))
    sh.etch(sh.strokes([(F.curve([(34.6, 8.3), (36.4, 9.6), (38.9, 10.6), (41.2, 12.2)], 12), F.taper(.42, .1, .3)), (F.curve([(34.6, 8.3), (33.0, 6.6), (32.0, 4.4)], 10), F.taper(.3, .1, .02))]), .9)
    # rope
    rope = sh.mask([(26.8, 18), (44, 18), (44, 21.6), (26.8, 21.6)])
    sh.put(rope, (58, 40, 26))
    sh.metal(ImageChops.multiply(sh.strokes([([(x, 17.8), (x + 1.1, 21.8)], .62) for x in [26 + .92 * i for i in range(20)]]), rope), LEATHER, .3, 1.1, 168, 14, True, 97)
    return [(KB.join(*out), sh.image())]


def stride(b, B):
    """turns of the apron: it goes along with the leg that is further in front"""
    keys, keys2 = [], []
    m = b.m
    pel = B['pelvis']
    for _, s, e in sorted(m.seqs, key=lambda q: q[1]):
        n = max(1, min(60, int(round((e - s) / 90.0))))
        for k in range(n + 1):
            t = s + (e - s) * k / float(n)
            memo = {}
            p = KB.unit3(KB.world(m, pel, t, s, e, memo))
            sw = []
            for q in 'LR':
                l_ = KB.unit3(KB.world(m, B['thigh' + q], t, s, e, memo))
                r = KB.rot3(KB.transpose3([list(x) for x in p]), l_)
                d = [-r[i][2] for i in range(3)]                # where the hanging thigh points, seen from the pelvis
                sw.append(math.degrees(math.atan2(d[0], -d[2])))
            a = max(sw)
            a = max(a * .92, .25 * a, -8.0)
            keys.append((int(round(t)), KB.turned((0, 1, 0), -a)))
            keys2.append((int(round(t)), KB.turned((0, 1, 0), .55 * max(0.0, a))))
    ends = [int(s) for _, s, _ in m.seqs] + [int(e) for _, _, e in m.seqs]
    return tuple(KB.track(b'KGRT', KB.thin(q, ends)) for q in (keys, keys2))


def _arms(b):
    """his right arm while he carries: with gold as in the old model's walk (there the hand is on the sack, in the other
    sequences it was in his face), with lumber a little wider, around the outer trunk"""
    seqs = {name.strip(): (s, e) for name, s, e in b.m.seqs}
    at = seqs['Walk Gold'][0]
    gold = [q for n, q in seqs.items() if n.endswith('Gold') and n != 'Walk Gold']
    wood = [q for n, q in seqs.items() if n.endswith('Lumber')]
    inside = lambda f, qs: any(s <= f <= e for s, e in qs)
    for n in ('Bone_Arm1_R', 'Bone_Arm2_R'):
        b.rekey(n, b'KGRT', lambda f, v, get: get(at) if inside(f, gold) else None)
    x, y, z, w = KB.turned((0, 0, 1), -13.5)
    def left(q):                                                # turned in the chest's space
        X, Y, Z, W = q
        return (w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z)
    b.rekey('Bone_Arm1_R', b'KGRT', lambda f, v, get: left(v[:4]) + left(v[4:8]) + left(v[8:12]) if inside(f, wood) else None)
    b.rekey('GoldBag Root', b'KGTR', lambda f, v, get: (0.0,) * len(v) if inside(f, gold) else None)


# --------------------------------------------------------------------------- all together
APRON = ((8.6, -.5, 56.0), 23.0, 3.5, 4.7)
_last = None


def _chain(b, B, flat=None):
    """two bones for the apron under the belt"""
    t1, t2 = stride(b, B)
    (x, y, z), length = APRON[0], APRON[1]
    one = b.bone('Apron1', B['pelvis'], (x - 1.2, y, z - 1.0), t1)
    two = b.bone('Apron2', one, (x, y, z - length * .46), t2)
    return [B['pelvis'], one, two]


def _gear(b, B, J, M):
    """{name: [(Geo, image)]} for the skeleton b"""
    nd, op = b.node, M['op']
    gear = {}
    _arms(b)
    G = M['grip']
    gear['pick'] = pick({nd('AxHandle01'): 1.0}, G)
    b.pivot[nd('AxHandle01')] = G
    b.pivot[nd('Weapon Ref')] = add(G, (20.3, 0, 0))
    # the sack and the trunks rest a little higher than before: on the shoulder plate
    d = add(sub(J['shoulderR'], op['Bone_Arm1_R']), (0, -1.0, 1.6))
    root, one, two = nd('GoldBag Root'), nd('Cylinder02'), nd('Mesh12')
    for n in ('GoldBag Root', 'Cylinder02', 'Mesh12'):
        b.pivot[nd(n)] = add(op[n], d)
    def hang(p):
        x = p[0] - d[0]
        f1 = min(1.0, max(0.0, (-8.0 - x) / 11.0))
        f2 = min(1.0, max(0.0, (-19.0 - x) / 11.0))
        q = {two: round(f2 * 6) / 6.0, one: round((f1 - f2) * 6) / 6.0}
        q[root] = 1 - sum(q.values())
        return {k: v for k, v in q.items() if v > .01}
    gear['sack'] = sack(hang, d)
    dl = add(d, (0, .4, 2.4))
    b.pivot[nd('Lumber')] = add(op['Lumber'], dl)
    gear['logs'] = logs({nd('Lumber'): 1.0}, dl)
    chain = _chain(b, B)
    (x, y, z), length, w0, w1 = APRON
    gear['apron'] = H.cloth(H.along(chain, [999, z - .5, z - length * .46], 2.4), (x, y, z), length, w0, w1, False, lambda t, s: 1.2 * t ** .7)
    return gear


def _laid_down(g, G, node):
    """the pick as it lies beside him while his arms are crossed: a copy on the old bone for it"""
    a, t = (36.5, .9, 3.2), (-1.7, 11.2, 32.4)
    R = KB.fit_frames(KB.frame((1, 0, 0), (0, 0, 1)), KB.frame(a, t))
    out = KB.moved(g, KB.shift(G, (-8.9, 17.2, 38.9), .885, R))
    out.W = [{node: 1.0}] * len(out.P)
    return out


def servant(data):
    """(new Highborne Servant, {texture path: (image, mask)}, info)"""
    global _last
    import texatlas as TA
    parts = _parts()
    b = KB.Base(data)
    got, J, B, M = _place(b, parts)
    gear = _gear(b, B, J, M)
    main = colours(H.image(FILES % 'Mage_Main'))
    A = TA.Atlas(1024, 1024)
    A.add(parts['body'], main, 1.0)
    A.add(parts['face'], main, 1.5)
    A.add(parts['eyes'], H._tinted(H.image(FILES % 'Mage_Main'), H.EYES), 1.5)
    sa, ma = A.build()
    H_ = TA.Atlas(1024, 1024)
    H_.add(parts['hair'], H._tinted(H.image('Hero/Night Elf and Highborne Mage/Highborne Mage/Highborne_Hair.dds'), SILVER), .85)
    H_.add(parts['plates'], plate_colours(H.image(FILES % 'Mage_Pauldron')), .62)
    H_.add(parts['skirt'], main, .90)
    for n, k in (('pick', .70), ('sack', .52), ('logs', .46), ('apron', .50)):
        for g, im in gear[n]:
            H_.add(g, im, k)
    sb, mb = H_.build()
    # once more: the atlas has cut the parts along its pieces
    b = KB.Base(data)
    got, J, B, M = _place(b, parts)
    keep = {n: KB.join(*[g for g, _ in v]) for n, v in gear.items()}
    _gear(b, B, J, M)                                           # moves the pivots and makes the bones of the apron
    b.keep = [5, 6]
    ta, tb = b.texture(H.TEX % 'ServantA'), b.texture(H.TEX % 'ServantB')
    tc = b.texture('', 1)
    m1, m2 = (b.material((0, 0x10, tc), (2, 0x10, t)) for t in (ta, tb))
    b.add(KB.join(got['body'], got['face']), m1, 8)
    b.add(got['eyes'], b.material((0, 0x11, ta)), 8)
    b.add(got['hair'], b.material((1, 0x10, tb)), 8)
    b.add(KB.join(got['plates'], got['skirt'], keep['apron']), m2, 8)
    b.add(keep['pick'], m2, 7)
    b.add(_laid_down(keep['pick'], M['grip'], b.node('hide-ax')), m2, 4)
    b.add(keep['sack'], m2, 2)
    b.add(keep['logs'], m2, 3)
    info = []
    _last = dict(base=b, parts=parts, placed=got, gear=keep, J=J, B=B, M=M, density=(A.density, H_.density))
    return b.write(info=info), {H.TEX % 'ServantA': (TA.bleed(sa, ma), ma), H.TEX % 'ServantB': (TA.bleed(sb, mb), mb)}, info


PORTRAIT = (1.50, (4.2, -0.1, 77.0))


def portrait(data, v=None):
    """the Servant's head and shoulders on the skeleton of the pack's old warrior portrait (he had none of his own)"""
    v = v or _last
    b = KB.Base(data)
    m = H.source('mage')
    k, eye = PORTRAIT
    flat = v['M']['flat']
    Q = KB.shift(KB.apply(KB.mul(flat, _grown()), (5.9, 0, 104.1)), eye, k)
    chest, head = b.node('Bone_Chest'), b.node('Bone_Head')
    b.pivot[head] = KB.apply(Q, KB.apply(flat, (-1.0, 0, 95)))
    put = KB.mul(Q, flat)
    fb = H.face(b, 'mage', head, KB.mul(put, _grown()), H.talker(b))
    hb = {None: {head: 1.0}, 'bone_chest': {chest: 1.0}, 'neck_bind_jnt': {chest: .35, head: .65}}
    hb.update(fb)
    parts, old, hw = v['parts'], v['placed'], v['B']['head']
    fc, ey = (KB.place(m, parts[n], {None: put}, hb) for n in ('face', 'eyes'))
    hair = KB.place(m, parts['hair'], {None: put}, {None: {head: 1.0}, **{n: q for n, q in fb.items() if 'brow' in n or 'lid' in n}})
    for i, q in enumerate(old['hair'].W):
        if v['B']['chest'] in q:
            hair.W[i] = {b_: x for b_, x in ((head, q.get(hw, 0.0)), (chest, 1 - q.get(hw, 0.0))) if x > .001}
    low = eye[2] - 40
    body = KB.pick(KB.moved(old['body'], Q), lambda c, t: c[2] > low)
    plates = KB.moved(old['plates'], Q)
    for g in (body, plates):
        g.W = [{chest: 1.0}] * len(g.P)
    ta, tb = b.texture(H.TEX % 'ServantA'), b.texture(H.TEX % 'ServantB')
    tc = b.texture('', 1)
    m1, m2 = (b.material((0, 0x10, tc), (2, 0x10, t)) for t in (ta, tb))
    b.keep = [0]
    b.add(KB.join(body, fc), m1)
    b.add(ey, b.material((0, 0x11, ta)))
    b.add(hair, b.material((1, 0x10, tb)))
    b.add(plates, m2)
    info = []
    return b.write(info=info), info
