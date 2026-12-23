"""The three plain Highborne units - Palace Guard, Nightsaber Rider and Servant - rebuilt from detailed parts (user
2026-12-23: "nang cap ca ve cac chi tiet cho giong that hon ... than hinh chi tiet hon, toi da co the cua game, khong
phai chi moi smooth"). Each keeps its old skeleton, animations, attachments and design (dark violet plates with silver
edges, leaf shield, curved sword, team-coloured cloth); bodies, faces, hands and armour come from detailed models in
the user's own Highborne pack that no other unit of the race shows as they are."""
import math
import os
import struct

import kitbash as KB

PACK = 'E:/War3/Model/Highborne'
SRC = {'tyrande': 'Unit/Tyrande Ascended/tyrande_ascended.mdx',
       'huntress': 'Unit/highborne spellbreaker/spellblade.mdx',
       'mage': 'Hero/Night Elf and Highborne Mage/Highborne Mage/Highborne_Mage.mdx',
       'aszune': 'Unit/Aszune (Sponsored by Missing Shadowsong)/Aszune/aszune.mdx'}
# where the limbs of these meshes really bend (left side; measured on the mesh - in some of them the pivots lie up to
# five units beside it), and the geoset the fingers are in
JOINTS = {
    'tyrande': (3, dict(hip=(0.3, 5.5, 54.5), knee=(0.8, 6.2, 31.0), ankle=(-2.0, 6.0, 7.5), sole=-4.1,
                        shoulder=(-3.5, 8.8, 81.5), elbow=(-4.6, 18.4, 71.5), hand=(0.9, 28.9, 60.4))),
    'mage': (0, dict(hip=(1.5, 6.8, 60.3), knee=(1.7, 11.3, 37.0), ankle=(-4.1, 12.5, 8.3), sole=-.3,
                     shoulder=(-3.2, 12.4, 88.4), elbow=(-3.5, 22.4, 77.4), hand=(2.6, 31.4, 65.0))),
}
_models = {}


def source(key):
    if key not in _models:
        _models[key] = KB.load(os.path.join(PACK, SRC[key]).replace('\\', '/'))
    return _models[key]


def sub(p, q):
    return tuple(x - y for x, y in zip(p, q))


def add(p, d, k=1.0):
    return tuple(x + y * k for x, y in zip(p, d))


def lerp(p, q, f):
    return tuple(x + (y - x) * f for x, y in zip(p, q))


def dist(p, q):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q)))


FINGERS = ('ind', 'mid', 'rng', 'pnk')


_bent = {}


def _bends(m, gi):
    """{node name: where geoset gi bends between that node and its parent}"""
    if (id(m), gi) not in _bent:
        acc = {}
        g = m.geos[gi]
        for p, w in zip(g.P, g.W):
            for a in w:
                b = m.nodes[a]['parent']
                if b in w and w[a] > .12 and w[b] > .12:
                    q = acc.setdefault(a, [0.0, 0.0, 0.0, 0.0])
                    k = w[a] * w[b]
                    for c in range(3):
                        q[c] += p[c] * k
                    q[3] += k
        _bent[(id(m), gi)] = {m.nodes[a]['name']: tuple(c / q[3] for c in q[:3]) for a, q in acc.items() if q[3] > .3}
    return _bent[(id(m), gi)]


def fist(m, gi, s, curl=(58, 86, 60), thumb=((.80, .50, .30), (.45, .85, .05), (-.15, .95, -.25)), mats=None):
    """{node id: matrix}: the hand s ('L' or 'R') of a Reforged skeleton closed around a handle that runs from the
    little finger to the index finger. curl: bend of the three finger joints in degrees; thumb: where its three bones
    point (away from the palm, along the fingers, to the index side)"""
    bends = _bends(m, gi)
    P = lambda n: bends.get(s + '_' + n + '_bind_jnt') or m.byname[s + '_' + n + '_bind_jnt']['pivot']
    across = KB.unit(sub(P('ind_finger_01'), P('pnk_finger_01')))
    wrist = 'bone_hand_' + ('left' if s == 'L' else 'right')
    fwd = KB.unit(sub(P('mid_finger_01'), bends.get(wrist) or m.byname[wrist]['pivot']))
    palm = KB.unit(KB.cross(fwd, across))
    k1, k2, k3 = (P('mid_finger_0%d' % j) for j in (1, 2, 3))
    if KB.dot(palm, sub(KB.unit(sub(k3, k2)), KB.unit(sub(k2, k1)))) < 0:       # fingers lean towards the palm
        palm = tuple(-c for c in palm)
    sg = 1.0 if KB.dot(KB.turn(KB.about(KB.axis_rot(across, 30), (0, 0, 0)), fwd), palm) > 0 else -1.0
    out = mats if mats is not None else {}
    for f in FINGERS:
        m0 = KB.ID
        for j, a in enumerate(curl):
            n = '%s_finger_0%d' % (f, j + 1)
            m0 = KB.mul(m0, KB.about(KB.axis_rot(across, sg * a), P(n)))
            out[m.byname['%s_%s_bind_jnt' % (s, n)]['id']] = m0
    t1, t2, t3 = P('tmb_01'), P('tmb_02'), P('tmb_03')
    m0 = KB.ID
    for j, (a, b, c, at) in enumerate((thumb[0] + (t1,), thumb[1] + (t2,), thumb[2] + (t3,))):
        d = KB.unit(sub(*[(t2, t1), (t3, t2), (t3, t2)][j]))
        D = KB.unit(tuple(a * x + b * y + c * z for x, y, z in zip(palm, fwd, across)))
        m0 = KB.about(KB.swing(d, D), at, KB.apply(m0, at))
        out[m.byname['%s_tmb_0%d_bind_jnt' % (s, j + 1)]['id']] = m0
    return out


def person(key, J, B, k, thick=1.0, hand=None, foot=None, torso=None):
    """(seg, bind) for kitbash.place: a Reforged humanoid m onto joints J with bones B.
    J: hips (middle), hipL.. kneeL.. ankleL.. elbowL.. handL.. (and R); shoulders follow the torso (J gets them);
    k: size; thick: limb thickness; hand: {side: direction little finger -> index finger}; foot: turn out in degrees"""
    m, (gi, table) = source(key), JOINTS[key]
    p = lambda n: m.byname[n]['pivot']
    side_of = lambda q, sg: (q[0], q[1] * sg, q[2])
    bends = _bends(m, gi)
    hips = side_of(table['hip'], 0)
    T = torso or KB.shift(hips, J['hips'], k)
    seg = {None: T}
    bind = {None: {B['chest']: 1.0}, 'pelvis_bind_jnt': {B['pelvis']: 1.0}, 'bone_turret': {B['pelvis']: .9, B['chest']: .1},
            'spine_02_bind_jnt': {B['pelvis']: .55, B['chest']: .45}, 'spine_03_bind_jnt': {B['pelvis']: .2, B['chest']: .8},
            'bone_chest': {B['chest']: 1.0}, 'neck_bind_jnt': {B['chest']: .45, B['head']: .55}, 'bone_head': {B['head']: 1.0}}
    for s, side in (('L', 'left'), ('R', 'right')):
        sg = 1 if s == 'L' else -1
        sh, el, ha, h, kn, an = (side_of(table[n], sg) for n in ('shoulder', 'elbow', 'hand', 'hip', 'knee', 'ankle'))
        J['shoulder' + s] = KB.apply(T, sh)
        if 'armdir' + s in J:                       # arm lengths from the source, directions from the old model
            d1, d2 = J['armdir' + s]
            J['elbow' + s] = add(J['shoulder' + s], d1, dist(sh, el) * k)
            J['hand' + s] = add(J['elbow' + s], d2, dist(el, ha) * k)
        seg[s + '_upr_arm_bind_jnt'] = KB.limb(sh, el, J['shoulder' + s], J['elbow' + s], k * thick)
        fore = KB.limb(el, ha, J['elbow' + s], J['hand' + s], k * thick)
        # the hand: down the forearm, the handle along hand[s]
        fb = lambda n: bends.get(s + n) or p(s + n)
        f0 = sub(fb('_mid_finger_01_bind_jnt'), ha)
        a0 = sub(fb('_ind_finger_01_bind_jnt'), fb('_pnk_finger_01_bind_jnt'))
        d = KB.unit(sub(J['hand' + s], J['elbow' + s]))
        if hand:
            R = KB.fit_frames(KB.frame(f0, a0), KB.frame(d, hand[s]))
            H = KB.shift(ha, J['hand' + s], k * thick, R)
            # share the twist along the forearm
            a1 = KB.unit(KB.turn(fore, a0))
            a2 = KB.unit(KB.turn(H, a0))
            u = lambda v: KB.unit(tuple(x - KB.dot(v, d) * y for x, y in zip(v, d)))
            a1, a2 = u(a1), u(a2)
            tw = math.degrees(math.atan2(KB.dot(KB.cross(a1, a2), d), KB.dot(a1, a2)))
            J['twist' + s] = tw
            for n, f in ((s + '_lwr_arm_bind_jnt', .30), (s + '_lwr_arm_twist_01_bind_jnt', .55), (s + '_lwr_arm_twist_02_bind_jnt', .85)):
                seg[n] = KB.mul(KB.about(KB.axis_rot(d, tw * f), J['elbow' + s]), fore)
        else:
            H = KB.mul(KB.ID, fore)
            seg[s + '_lwr_arm_bind_jnt'] = fore
        seg['bone_hand_' + side] = H
        up, lo, hd = B['uparm' + s], B['forearm' + s], B['hand' + s]
        bind[s + '_shoulder_bind_jnt'] = {B['chest']: 1.0}
        bind[s + '_pauldron_bind_jnt'] = B.get('pauldron' + s) or {up: .65, B['chest']: .35}
        bind[s + '_upr_arm_bind_jnt'], bind[s + '_lwr_arm_bind_jnt'] = {up: 1.0}, {lo: 1.0}
        bind[s + '_lwr_arm_twist_02_bind_jnt'] = {lo: .65, hd: .35} if hd != lo else {lo: 1.0}
        bind['bone_hand_' + side] = {hd: 1.0}
        if 'legdir' + s in J:
            d1, d2 = J['legdir' + s]
            J['knee' + s] = add(J['hip' + s], d1, dist(h, kn) * k)
            J['ankle' + s] = add(J['knee' + s], d2, dist(kn, an) * k)
        seg[s + '_leg_01_bind_jnt'] = KB.limb(h, kn, J['hip' + s], J['knee' + s], k * thick)
        seg[s + '_leg_02_bind_jnt'] = KB.limb(kn, an, J['knee' + s], J['ankle' + s], k * thick)
        seg['bone_leg_' + side] = KB.shift(an, J['ankle' + s], k * thick, KB.axis_rot((0, 0, 1), (foot or 0) * sg))
        bind[s + '_leg_01_bind_jnt'] = {B['thigh' + s]: 1.0}
        bind[s + '_leg_02_bind_jnt'] = {B['shin' + s]: 1.0}
        bind['bone_leg_' + side] = {B['foot' + s]: 1.0}
    return seg, bind


# --------------------------------------------------------------------------- colours
SKIN = [(0, (14, 8, 30)), (40, (48, 36, 84)), (72, (80, 62, 124)), (88, (95, 77, 144)), (104, (106, 94, 168)), (120, (117, 108, 186)),
        (136, (135, 125, 202)), (152, (151, 141, 212)), (168, (168, 157, 223)), (184, (183, 169, 230)), (200, (201, 189, 239)),
        (255, (246, 240, 255))]                 # the huntress' lilac skin, by brightness
PLATE = [(0, (3, 2, 8)), (70, (10, 6, 24)), (110, (22, 13, 50)), (150, (40, 25, 84)), (185, (62, 42, 120)), (215, (104, 80, 172)),
         (255, (196, 178, 244))]                # dark violet enamel
STEEL = [(0, (10, 9, 16)), (60, (46, 44, 58)), (110, (104, 102, 120)), (150, (160, 160, 180)), (190, (212, 213, 230)), (225, (244, 245, 255)),
         (255, (255, 255, 255))]                # silver
_images = {}


def image(rel):
    if rel not in _images:
        from PIL import Image
        im = Image.open(os.path.join(PACK, rel))
        im.load()
        _images[rel] = im.convert('RGBA')
    return _images[rel]


HAIR = [(0, (20, 7, 36)), (22, (62, 24, 92)), (42, (120, 54, 148)), (62, (176, 92, 186)), (88, (222, 142, 220)), (130, (248, 196, 244)), (255, (255, 242, 255))]
EYES = [(0, (48, 84, 110)), (50, (120, 186, 208)), (110, (196, 244, 252)), (170, (236, 255, 255)), (255, (255, 255, 255))]


MOUTH = [(0, (8, 2, 8)), (60, (40, 10, 26)), (110, (86, 32, 52)), (160, (136, 70, 88)), (255, (200, 150, 156))]
TEETH = [(0, (50, 40, 52)), (130, (150, 140, 148)), (190, (226, 220, 218)), (255, (255, 252, 246))]


def mouth(out, im, *areas):
    """out (a repaint of im) with the inside of the mouth, drawn in these areas, as it looks in the shade: gums and tongue
    dark, teeth ivory. The light of this game reaches in there and the drawing's red glowed"""
    import texatlas as TA
    from PIL import Image, ImageDraw, ImageFilter
    lum = im.convert('RGB').convert('L')
    lift = lambda k, c: lum.point([max(0, min(255, int(i * k + c))) for i in range(256)])
    inner = Image.new('L', im.size, 0)
    for q in areas:
        ImageDraw.Draw(inner).polygon(q, fill=255)
    tooth = Image.composite(lift(12.75, -1632).filter(ImageFilter.GaussianBlur(.5)), Image.new('L', im.size, 0), inner)
    out = out.convert('RGB')
    out = Image.composite(TA.ramp(lift(1.0, -10), MOUTH), out, inner)
    return Image.composite(TA.ramp(lift(1.1, 0), TEETH), out, tooth)


def armour_colours(im):
    """Tyrande's pale armour as the guards': plates dark violet, edges silver, skin lilac, gems and sashes in team
    colour (the texture is see-through there), leaf-shaped scales on the thighs"""
    import forge as F
    import texatlas as TA
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    r, g, b = TA.planes(im)
    lum = TA.calc(lambda a: a['r'] * .30 + a['g'] * .59 + a['b'] * .11, r=r, g=g, b=b)
    # how cyan (plates), how blue (gems, sashes), how rosy (skin); silver is what is left
    cy = TA.calc(lambda a: a['min'](a['max'](((a['g'] + a['b']) / 2 - a['r'] - 7) / 16.0, 0), 1), r=r, g=g, b=b)
    gem = TA.calc(lambda a: a['min'](a['max']((a['b'] - a['g'] - 34) / 22.0, 0), 1) * a['min'](a['max']((a['b'] - a['r'] - 44) / 24.0, 0), 1)
                  * a['min'](a['max']((a['g'] + 24 - a['r']) / 14.0, 0), 1), r=r, g=g, b=b)
    ros = TA.calc(lambda a: a['min'](a['max']((a['r'] - a['g'] - 9) / 12.0, 0), 1), r=r, g=g)
    soft = lambda m, k: TA.to_l(TA.calc(lambda a: a['x'] * 255.0, x=m)).filter(ImageFilter.GaussianBlur(k))
    cy, gem, ros = soft(cy, .8), soft(gem, 1.0), soft(ros, .8)
    lift = lambda k, c: TA.to_l(TA.calc(lambda a: a['x'] * k + c, x=lum))
    out = TA.ramp(lift(1.12, -6), STEEL)
    out = Image.composite(TA.ramp(lift(1.0, 0), PLATE), out, cy)
    out = Image.composite(TA.ramp(lift(1.10, 14), SKIN), out, ros)
    # the thighs (their chart fills the lower right corner): dark scales instead of bare skin
    for box in ((686, 1590, 1024, 2048), (126, 1912, 478, 2048)):
        shade = lift(1.0, 0).crop(box).filter(ImageFilter.GaussianBlur(5)).convert('F')
        sc = scales((box[2] - box[0], box[3] - box[1]))
        sc = Image.merge('RGB', [TA.to_l(TA.calc(lambda a: a['c'] * (.34 + a['s'] / 150.0), c=c.convert('F'), s=shade)) for c in sc.split()])
        skin = ros.crop(box).point([min(255, i * 2) for i in range(256)])
        out.paste(sc, box[:2], skin)
    # the shoulder plates: the smooth fields between their mouldings become violet enamel
    area = Image.new('L', im.size, 0)
    ImageDraw.Draw(area).polygon([(105, 960), (165, 930), (200, 925), (260, 922), (330, 930), (370, 960), (415, 955), (435, 1060), (390, 1080),
                                  (375, 1100), (390, 1130), (300, 1240), (262, 1262), (170, 1160), (140, 1110), (92, 1075), (85, 1040), (110, 970)], fill=255)
    cold = TA.calc(lambda a: a['min'](a['max']((a['b'] - (a['r'] + a['g']) / 2 + 7.0) / 5.0, 0), 1) * a['min'](a['max']((a['l'] - 128.0) / 30.0, 0), 1) * 255.0, r=r, g=g, b=b, l=lum)
    cold = TA.to_l(cold).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.6)).point([max(0, min(255, int((i - 80) * 2.4))) for i in range(256)])
    ridge = TA.calc(lambda a: a['min'](a['max']((a['x'] - a['y'] - 9.0) / 13.0, 0), 1) * 255.0, x=lum, y=lift(1.0, 0).filter(ImageFilter.GaussianBlur(7)).convert('F'))
    cold = ImageChops.multiply(ImageChops.multiply(cold, area), ImageChops.invert(TA.to_l(ridge).filter(ImageFilter.GaussianBlur(.6))))
    out = Image.composite(TA.ramp(lift(1.5, -190), PLATE), out, cold)
    # the garter in team colour
    strap = Image.new('L', im.size, 0)
    ImageDraw.Draw(strap).rectangle((686, 1742, 1024, 1812), fill=255)
    strap = ImageChops.multiply(strap, cy)
    shine = TA.ramp(lift(1.5, 0), [(0, (0, 0, 0)), (90, (20, 20, 40)), (160, (170, 180, 255)), (255, (255, 255, 255))])
    out = Image.composite(shine, out, gem).convert('RGBA')
    # team colour under the gems: dark edges and highlights stay
    keep = TA.to_l(TA.calc(lambda a: 255 - a['g'] * (1.0 - a['min'](a['max'](abs(a['l'] - 52.0) / 70.0, 0.12), 0.8)), g=gem.convert('F'), l=lum))
    keep2 = TA.to_l(TA.calc(lambda a: 255 - a['g'] * a['min'](a['max'](a['l'] / 150.0, .15), .85), g=strap.convert('F'), l=lum))
    out.putalpha(ImageChops.darker(keep, keep2))
    return out


def scales(size, w=21, h=27, step=15):
    """an image of overlapping leaf-shaped scales pointing down: dark violet steel with bright edges"""
    from PIL import Image, ImageDraw, ImageFilter
    import texatlas as TA
    k = 6
    leaf = [(.5, 1.0), (.16, .66), (.0, .30), (.04, .0), (.96, .0), (1.0, .30), (.84, .66)]
    m = Image.new('L', (w * k, h * k), 0)
    ImageDraw.Draw(m).polygon([(x * (w * k - 1), y * (h * k - 1)) for x, y in leaf], fill=255)
    lum = Image.new('L', m.size, 0)
    d = ImageDraw.Draw(lum)
    for i in range(40):                                         # lighter from the root to the middle, a bright rim
        q = i / 39.0
        d.polygon([((.5 + (x - .5) * (1 - q)) * (w * k - 1), (.40 + (y - .40) * (1 - q)) * (h * k - 1)) for x, y in leaf],
                  fill=int(188 - 420 * q if q < .20 else 104 + 34 * (q - .2)))
    d.line([(.5 * w * k, .16 * h * k), (.5 * w * k, .86 * h * k)], fill=172, width=k)
    lum = lum.filter(ImageFilter.GaussianBlur(k * .45))
    top = Image.new('L', (1, h * k))
    top.putdata([int(255 * min(1.0, max(.25, (y / float(h * k) - .18) * 2.6))) for y in range(h * k)])
    from PIL import ImageChops
    lum = ImageChops.multiply(lum, top.resize(m.size))           # in the shadow of the row above
    sprite, mask = lum.resize((w, h), Image.LANCZOS), m.resize((w, h), Image.LANCZOS)
    out = Image.new('L', size, 20)
    rows = size[1] // step + 3
    for r in range(rows, -3, -1):                               # upper rows lie over the lower ones
        for c in range(-1, size[0] // w + 2):
            out.paste(sprite, (int((c + .5 * (r % 2)) * w), r * step), mask)
    return TA.ramp(out, [(0, (5, 4, 12)), (70, (24, 18, 44)), (110, (52, 42, 88)), (150, (104, 94, 142)), (190, (186, 184, 214)), (255, (240, 240, 255))])


# --------------------------------------------------------------------------- hand-made gear
GOLD = [(0, (24, 12, 6)), (70, (92, 56, 24)), (130, (176, 122, 54)), (185, (232, 190, 110)), (225, (255, 236, 180)), (255, (255, 252, 230))]
BONE = [(0, (20, 12, 10)), (80, (96, 76, 58)), (150, (186, 164, 128)), (210, (232, 216, 184)), (255, (255, 248, 228))]
BRONZE = [(0, (8, 4, 6)), (90, (44, 24, 26)), (150, (84, 50, 46)), (210, (140, 96, 84)), (255, (210, 170, 150))]
ENAMEL = [(0, (3, 2, 8)), (90, (14, 8, 30)), (150, (34, 20, 66)), (200, (62, 40, 112)), (255, (120, 92, 180))]


def _between(a, b, q):
    return [lerp(x, y, q) for x, y in zip(a, b)]


def sword(W, at=(0, 0, 0)):
    """the guards' curved blade, in the place and size of the old one: [(Geo, image)]. at: how far the hand moved"""
    import forge as F
    y0 = -19.62
    sh = F.Sheet(-23, 37, 66, 70, 16, (30, 26, 34))
    # -- outlines in (x, z)
    n = 38
    edge = F.curve([(11.0, 47.4), (12.6, 44.2), (15.4, 41.4), (18.0, 43.6), (24, 45.6), (33, 47.0), (44, 48.7), (53, 52.0), (59.5, 57.4), (63.2, 66.8)], n)
    back = F.curve([(11.0, 54.4), (19, 55.4), (27.6, 56.0), (30.0, 58.0), (32.6, 56.6), (40, 57.6), (47, 59.2), (55, 62.0), (63.2, 66.8)], n)
    q_ = lambda q: _between(edge, back, q)
    prof = [(0, .04), (.15, .72), (.30, 1.26), (.36, 1.34), (.42, .92), (.62, .82), (.80, .92), (.86, 1.30), (.94, 1.22), (1, .5)]
    out = []
    P2 = lambda x, z, y: add((x, y0 + y, z), at)
    for sg in (1, -1):
        rows, uvs = [], []
        for i in range(n + 1):
            f = i / float(n)
            th = (1 - .72 * f ** 3) * (1 if i < n else .05)
            row, ur = [], []
            for q, t in prof:
                x, z = lerp(edge[i], back[i], q)
                row.append(P2(x, z, sg * t * th))
                ur.append(sh.uv(x, z))
            rows.append(row)
            uvs.append(ur)
        out.append(F.loft(rows, uvs, W, flip=sg < 0, crease=24))
        # the back of the blade between the two sides
        if sg > 0:
            r = [[P2(b[0], b[1], s * .5 * (1 - .72 * (i / float(n)) ** 3)) for s in (1, 0, -1)] for i, b in enumerate(back)]
            u = [[sh.uv(b[0], b[1] - .3 * abs(s)) for s in (1, 0, -1)] for b in back]
            out.append(F.loft(r, u, W, crease=30))
    # -- turned parts: (x, half height, half thickness), cross-section |z|^e + |y|^e = 1
    def turned(prof, e, m=12, cz=lambda x: 51.4):
        rows, uvs = [], []
        for x, h, t in prof:
            row, ur = [], []
            for j in range(m + 1):
                a = 2 * math.pi * j / m
                c, s = math.cos(a), math.sin(a)
                k = (abs(c) ** e + abs(s) ** e) ** (-1.0 / e)
                z, y = cz(x) + h * c * k, t * s * k
                row.append(P2(x, z, y))
                ur.append(sh.uv(x, z))
            rows.append(row)
            uvs.append(ur)
        return F.loft(rows, uvs, W, flip=True, crease=38)
    out.append(turned([(4.2, 2.1, 1.9), (4.6, 3.3, 2.7), (5.4, 3.4, 2.8), (5.9, 2.5, 2.3), (8.9, 6.5, 4.3), (9.7, 6.5, 4.3), (13.4, 3.1, 1.9), (14.6, 1.0, 1.4)], 1.35))
    out.append(turned([(-21.6, .06, .06), (-17.2, 5.2, 4.3), (-16.4, 5.2, 4.3), (-12.6, 2.3, 2.1), (-12.2, 3.0, 2.7), (-11.3, 3.0, 2.7), (-10.8, 2.1, 2.0)], 1.35))
    grip = []
    for i in range(25):
        x = -11.0 + 15.6 * i / 24.0
        r = 1.95 + .13 * math.cos(2 * math.pi * i / 3.0) + .22 * math.sin(math.pi * i / 24.0)
        grip.append((x, r, r * .92))
    out.append(turned(grip, 2.0, 10))
    # crescent quillons: the horns point along the blade
    for sg in (1, -1):
        line = F.curve([(8.6, 51.4 + sg * 5.2), (8.9, 51.4 + sg * 8.0), (11.6, 51.4 + sg * 10.4), (15.8, 51.4 + sg * 10.9), (19.6, 51.4 + sg * 9.2)], 12)
        path = [P2(x, z, 0) for x, z in line]
        r = lambda f: 1.55 * (1 - f) ** .6 + .10
        ring = lambda f: F.circle(8, r(f) * .85, r(f) * 1.05)
        g = F.sweep(path, ring, lambda f, k: (0, 0), W, up=(0, 1, 0), flip=True, crease=70)
        g.UV = [sh.uv(p[0] - at[0], p[2] - at[2]) for p in g.P]
        out.append(g)
    # moonstones on both sides of guard and pommel
    for cx, cz, r, h, y in ((9.3, 51.4, 2.1, .7, 3.9), (-16.8, 51.4, 1.6, .55, 3.9)):
        for sg in (1, -1):
            out.append(F.dome(P2(cx, cz, sg * y), (0, sg, 0), (1, 0, 0), r, r, h,
                              lambda x, y_, cx=cx, cz=cz, r=r, sg=sg: sh.uv(cx + x * r, cz - sg * y_ * r), W, 12, 3))
    # -- art
    from PIL import ImageChops, ImageFilter
    poly = lambda a, b: a + b[::-1]
    sh.put(sh.mask(poly(q_(-.02), q_(1.02))), (70, 70, 84))
    sh.metal(sh.mask(poly(q_(-.02), q_(.34))), STEEL, .7, .55, 206, 6, False, 3)
    sh.sheen(sh.mask(poly(q_(-.02), q_(.34))), 58, 2.4, .55, 41)
    sh.rgb.paste((70, 72, 96), (0, 0), sh.strokes([(q_(.33), 1.1)]).filter(ImageFilter.GaussianBlur(8)).point([int(i * .8) for i in range(256)]))
    # grinding lines square to the edge, brighter towards it
    lines = []
    for i in range(0, n):
        for k in (0, .33, .66):
            a, b = lerp(edge[i], edge[i + 1], k), lerp(back[i], back[i + 1], k)
            lines.append(([lerp(a, b, .02), lerp(a, b, .30)], .06))
    sh.rgb.paste((246, 248, 255), (0, 0), sh.strokes(lines).point([int(i * .16) for i in range(256)]))
    sh.rgb.paste((250, 252, 255), (0, 0), sh.strokes([(q_(.02), .7)]).point([int(i * .9) for i in range(256)]))
    sh.metal(sh.mask(poly(q_(.84), q_(1.02))), STEEL, .4, .9, 158, 8, False, 5)
    sh.sheen(sh.mask(poly(q_(.86), q_(1.02))), 58, 2.0, .4, 43)
    inlay = sh.mask(poly(q_(.40), q_(.84)))
    sh.put(inlay, (10, 9, 28))
    sh.clear(inlay, .10)
    # scrolls in the inlay
    scr = []
    for i, (f, sg) in enumerate(((.20, 1), (.33, -1), (.46, 1), (.58, -1), (.69, 1), (.79, -1))):
        j = int(f * n)
        c = lerp(edge[j], back[j], .62)
        w = dist(edge[j], back[j]) * .19
        scr.append((F.spiral(c[0], c[1], .25, w, 40, 40 + sg * 560), F.taper(.55, .1, .5)))
        d = lerp(edge[j + 4], back[j + 4], .62 - .16 * sg)
        scr.append((F.curve([(c[0] + w, c[1] - .2 * sg), lerp(c, d, .75), d], 12), F.taper(.5, .5, .05)))
    m = sh.strokes(scr)
    sh.rgb.paste((150, 160, 215), (0, 0), ImageChops.offset(m, 1, 1).point([int(i * .8) for i in range(256)]))
    sh.rgb.paste((6, 5, 18), (0, 0), m)
    sh.alpha = ImageChops.lighter(sh.alpha, m.point([int(i * .85) for i in range(256)]))
    # gold trims
    sh.metal(sh.strokes([(q_(.385), .85), (q_(.85), .75)]), GOLD, .28, 1.0, 168, 8, True, 7)
    barbs = []
    for f, sg in ((.14, 1), (.27, -1), (.395, 1), (.52, -1), (.64, 1), (.75, -1)):
        j = int(f * n)
        q0, q1, q2 = (.40, .50, .66) if sg > 0 else (.84, .74, .58)
        barbs.append((F.curve([lerp(edge[j - 2], back[j - 2], q0), lerp(edge[j], back[j], q1), lerp(edge[j + 3], back[j + 3], q2)], 12), F.taper(1.0, 1.0, .05)))
    sh.metal(sh.strokes(barbs), GOLD, .25, 1.0, 172, 8, True, 9)
    # guard, pommel
    zc = 51.4
    dia = lambda x0, x1, x2, h0, h1, h2: [(x0, zc + h0), (x1, zc + h1), (x2, zc + h2), (x2, zc - h2), (x1, zc - h1), (x0, zc - h0)]
    for a, b, c, h0, h1, h2 in ((4.0, 9.3, 15, 3.6, 6.8, 1.2), (-22, -16.8, -10.6, .1, 5.5, 3.2)):
        full = sh.mask(dia(a, b, c, h0, h1, h2))
        sh.solid(full)
        sh.put(full, F.relief(full, 8, BRONZE, 1.0, 140, 14, 11))
        big, small = dia(a, b, c, h0, h1, h2), [(b + (x - b) * .80, zc + (z - zc) * .80) for x, z in dia(a, b, c, h0, h1, h2)]
        sh.metal(sh.mask(big, hole=[small]), GOLD, .30, 1.0, 160, 10, True, 13)
    sh.metal(sh.mask([(4.0, zc + 3.6), (6.0, zc + 3.6), (6.0, zc - 3.6), (4.0, zc - 3.6)], [(-12.5, zc + 3.4), (-11, zc + 3.4), (-11, zc - 3.4), (-12.5, zc - 3.4)]), GOLD, .5, 1.0, 165, 10, True, 15)
    horns = [(F.curve([(8.6, zc + s * 5.2), (8.9, zc + s * 8.0), (11.6, zc + s * 10.4), (15.8, zc + s * 10.9), (19.8, zc + s * 9.2)], 20), lambda f: 3.9 * (1 - f) ** .6 + .5) for s in (1, -1)]
    sh.metal(sh.strokes(horns), BONE, .9, 1.0, 176, 10, False, 17)
    for cx, r in ((9.3, 2.1), (-16.8, 1.6)):
        ring = [(cx + (r + .7) * math.cos(a * .1257), zc + (r + .7) * math.sin(a * .1257)) for a in range(50)]
        gem = [(cx + r * math.cos(a * .1257), zc + r * math.sin(a * .1257)) for a in range(50)]
        sh.metal(sh.mask(ring), GOLD, .3, 1.0, 165, 8, True, 19)
        g = sh.mask(gem)
        sh.put(g, (12, 14, 40))
        sh.clear(g, .18)
        lit = sh.mask([(cx - r * .35 + r * .30 * math.cos(a * .1257), zc + r * .40 + r * .22 * math.sin(a * .1257)) for a in range(50)]).filter(ImageFilter.GaussianBlur(2))
        sh.put(lit, (235, 240, 255))
        sh.alpha = ImageChops.lighter(sh.alpha, lit.point([int(i * .9) for i in range(256)]))
    # wrapped grip
    g = sh.mask([(-11, zc + 2.6), (4.4, zc + 2.6), (4.4, zc - 2.6), (-11, zc - 2.6)])
    sh.put(g, (40, 26, 22))
    wraps = [[(x, zc - 2.7), (x + 1.45, zc - 2.7), (x + 2.75, zc + 2.7), (x + 1.3, zc + 2.7)] for x in [-13 + 1.95 * i for i in range(9)]]
    m = ImageChops.multiply(sh.mask(*wraps), g)
    sh.metal(m, BONE, .55, 1.1, 150, 16, True, 21)
    # round shading of the grip: dark towards the edges
    for z0, z1 in ((zc + 1.5, zc + 2.7), (zc - 2.7, zc - 1.5)):
        sh.shadow(ImageChops.multiply(sh.mask([(-11, z0), (4.4, z0), (4.4, z1), (-11, z1)]), g), .4, .5)
    img = sh.image()
    return [(KB.join(*out), img)]


class Plate(object):
    """a curved plate with raised ornaments: surf(u, v) -> (point, outward normal); art and relief share one drawing"""

    def __init__(self, surf, sheet, W):
        self.surf, self.sheet, self.W, self.geos = surf, sheet, W, []

    def rise(self, A, B, h, m=5, lift=0.0):
        """raised ornament between the lines A and B (points (u, v)); h: height or function of 0..1 along it"""
        import forge as F
        rows, uvs = [], []
        n = len(A)
        for i in range(n):
            f = i / float(n - 1)
            hh = h(f) if callable(h) else h
            row, ur = [], []
            for j in range(m + 1):
                q = j / float(m)
                u, v = lerp(A[i], B[i], q)
                p, nn = self.surf(u, v)
                row.append(add(p, nn, lift + hh * math.sin(math.pi * q) ** .6 if 0 < q < 1 else -.12))
                ur.append(self.sheet.uv(u, v))
            rows.append(row)
            uvs.append(ur)
        g = F.loft(rows, uvs, self.W, crease=50)
        # outside out
        p, nn = self.surf(*lerp(A[n // 2], B[n // 2], .5))
        if sum(KB.dot(x, nn) for x in g.N) < 0:
            g.T = [t[::-1] for t in g.T]
            g.N = [tuple(-c for c in x) for x in g.N]
        self.geos.append(g)
        return list(A) + list(B)[::-1]


def rails(line, width):
    """the two edges of a line with a width"""
    import forge as F
    b = F.band(line, width)
    n = len(b) // 2
    return b[:n], b[n:][::-1]


SHIELD = [(30.4, 0), (27.0, 1.5), (22.4, 5.0), (16.6, 10.0), (9.6, 14.4), (1.6, 16.5), (-6.4, 15.7), (-13.6, 12.2), (-20.4, 6.8), (-26.2, 2.2),
          (-31.4, 0)]                           # half the outline: along (the top tip is +), across


def shield(W, at=(0, 0, 0), plate=None):
    """the leaf shield: domed, with a raised rim, crescent and drop, scrolls and a moonstone: [(Geo, image)].
    plate: a frame (centre, up, across, base) for a light copy of its front as a piece of barding, drawn with the same
    picture: only its Geo comes back. up and across carry the size, base(u, v) is the ground it lies on"""
    import forge as F
    from PIL import ImageChops, ImageFilter
    U, V = KB.unit((50.8, 3.0, 14.3)), KB.unit((-9.3, 6.7, 31.7))
    N = tuple(-c for c in KB.cross(U, V))
    C = add((0.9, 23.2, 57.15), at)
    ground = None
    if plate:
        C, U, V, ground = plate
        N = KB.unit(tuple(-c for c in KB.cross(U, V)))
    half = F.curve(SHIELD, 120)
    us = [p[0] for p in half]

    def w(u):
        for a, b in zip(half, half[1:]):
            if b[0] <= u <= a[0]:
                return b[1] + (a[1] - b[1]) * (u - b[0]) / max(1e-6, a[0] - b[0])
        return 0.0

    def height(u, v):
        ww = max(.3, w(u))
        q = min(1.0, abs(v) / ww)
        return 6.6 * (1 - q ** 1.75) ** .95 * max(0.0, 1 - (abs(u) / 31.6) ** 2.4) ** .8

    if ground:
        dome = height
        height = lambda u, v: ground(u, v) + .42 * dome(u, v)

    def surf(u, v):
        h = height(u, v)
        e = .25
        du, dv = (height(u + e, v) - height(u - e, v)) / (2 * e), (height(u, v + e) - height(u, v - e)) / (2 * e)
        p = tuple(C[k] + U[k] * u + V[k] * v + N[k] * h for k in range(3))
        return p, KB.unit(tuple(N[k] - U[k] * max(-1.5, min(1.5, du)) - V[k] * max(-1.5, min(1.5, dv)) for k in range(3)))

    sh = F.Sheet(-34, -19.5, 33, 19.5, 18, (20, 12, 40))
    if plate:
        cu = [30.0 * math.sin(math.pi / 2 * (-1 + 2 * i / 16.0)) - .5 for i in range(17)]
        cv = (-1, -.78, -.5, -.24, 0, .24, .5, .78, 1)
        gs = [F.loft([[surf(u, q * w(u))[0] for q in cv] for u in cu], [[sh.uv(u, q * w(u)) for q in cv] for u in cu], W, crease=60)]
        ring2 = half + [(u, -v) for u, v in half[-2:0:-1]]
        line = F.even(ring2 + ring2[:1], 44)[:44]
        inn = [(u * .93, v * .90) for u, v in line]
        rows = []
        for (u, v), (a, b) in zip(line + line[:1], inn + inn[:1]):
            p, q = surf(u, v)[0], surf(a, b)[0]
            rows.append([add(p, N, -1.6), add(p, N, .5), add(lerp(p, q, .25), N, 1.15), add(lerp(p, q, .75), N, 1.0), add(q, N, -.1)])
        uvs = [[sh.uv(*lerp(a, b, f)) for f in (0, .02, .3, .75, 1)] for a, b in zip(line + line[:1], inn + inn[:1])]
        g = F.loft(rows, uvs, W, crease=60)
        n0, k0 = KB.unit(sub(g.P[2], C)), g.N[2]
        if sum(KB.dot(x, N) for x in g.N) < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in x) for x in g.N]
        gs.append(g)
        gc = (3.4, 0.0)
        p, nn = surf(*gc)
        L = math.sqrt(KB.dot(U, U))
        gs.append(F.dome(add(p, nn, .1), nn, U, 2.9 * L, 2.2 * math.sqrt(KB.dot(V, V)), 1.0, lambda x, y: sh.uv(gc[0] + 2.9 * x, gc[1] - 2.2 * y), W, 12, 3))
        return KB.join(*gs)
    pl = Plate(surf, sh, W)
    # front
    cu = [30.4 * math.sin(math.pi / 2 * (-1 + 2 * i / 30.0)) - .5 for i in range(31)]
    cv = [-1 + 2 * j / 14.0 for j in range(15)]
    cv = [math.copysign(abs(q) ** .85, q) for q in cv]
    rows = [[surf(u, q * w(u))[0] for q in cv] for u in cu]
    pl.geos.append(F.loft(rows, [[sh.uv(u, q * w(u)) for q in cv] for u in cu], W, crease=50))
    # rim
    ring2 = half + [(u, -v) for u, v in half[-2:0:-1]]
    line = F.even(ring2 + ring2[:1], 64)[:64]
    path = [tuple(C[k] + U[k] * u + V[k] * v + N[k] * .15 for k in range(3)) for u, v in line]
    g = F.sweep(path, lambda f: F.circle(7, 1.15, 1.0), lambda f, k: (0, 0), W, up=N, closed=True, flip=True, crease=75)
    inv = lambda p: (KB.dot(sub(p, C), U), KB.dot(sub(p, C), V))
    g.UV = [sh.uv(*inv(p)) for p in g.P]
    pl.geos.append(g)
    for tip, sg in ((30.4, 1), (-31.4, -1)):                   # pointed caps over the tips of the rim
        rows, uvs = [], []
        for x, r1, r2 in ((-8.2, .1, .1), (-6.2, 1.2, .9), (-2.0, 2.5, 1.7), (-.6, 2.5, 1.7), (3.2, .05, .05)):
            ring = F.circle(8, r1, r2)
            u = tip + sg * x
            base = height(u, 0) * .9 if x < -1 else 0.0
            rows.append([tuple(C[k] + U[k] * u + V[k] * a + N[k] * (b + base) for k in range(3)) for a, b in ring])
            uvs.append([sh.uv(u, a) for a, b in ring])
        pl.geos.append(F.loft(rows, uvs, W, flip=sg > 0, crease=42))
    # ornaments (u, v): crescent open towards the top tip, the drop below it, scrolls
    moonA, moonB = [], []
    R, thick = 8.6, 3.3
    for i in range(31):
        a = math.radians(38 + 284.0 * i / 30)
        t = thick * math.sin(math.pi * i / 30.0) ** .75
        moonA.append((2.4 + R * math.cos(a), R * math.sin(a)))
        moonB.append((2.4 + (R - t) * math.cos(a), (R - t) * math.sin(a)))
    art = [pl.rise(moonA, moonB, lambda f: .9 * math.sin(math.pi * f) ** .5)]
    dropA, dropB = [], []
    for i in range(25):
        t = -1 + 2 * i / 24.0
        t = math.copysign(abs(t) ** 1.5, t)
        a = math.radians(180 + 50 * t)
        dropA.append((2.4 + (R + 1.5) * math.cos(a), (R + 1.5) * math.sin(a)))
        dropB.append((2.4 + (R + 1.5) * math.cos(math.radians(230)) - 15.5 * (1 - abs(t)) ** 2.3 - .02, (R + 1.5) * math.sin(math.radians(50)) * t))
    art.append(pl.rise(dropA, dropB, lambda f: 1.0 * math.sin(math.pi * f) ** .5, 6))
    for sg in (1, -1):
        for line, wd, h in ((F.curve([(-9.6, 3.6 * sg), (-11.4, 7.4 * sg), (-6.6, 11.6 * sg), (1.0, 13.0 * sg), (8.0, 11.6 * sg), (12.4, 8.0 * sg), (12.2, 4.6 * sg), (9.8, 4.2 * sg), (9.4, 6.0 * sg)], 28), F.taper(2.3, .1, .7), .8),
                            (F.curve([(10.6, 11.6 * sg), (16.2, 7.6 * sg), (20.4, 3.4 * sg), (26.4, .3 * sg)], 12), F.taper(1.9, .1, .1), .7),
                            (F.curve([(14.6, 5.6 * sg), (17.4, 3.0 * sg), (17.0, .9 * sg), (15.2, 1.2 * sg)], 11), F.taper(1.3, .1, .5), .6),
                            (F.curve([(-11.8, 10.6 * sg), (-17.4, 6.6 * sg), (-21.0, 3.2 * sg), (-26.8, .3 * sg)], 12), F.taper(1.9, .1, .1), .7),
                            (F.curve([(-13.6, 7.0 * sg), (-16.6, 5.0 * sg), (-17.4, 2.9 * sg), (-15.9, 2.0 * sg), (-14.9, 3.3 * sg)], 11), F.taper(1.3, .1, .5), .6)):
            art.append(pl.rise(*(rails(line, wd) + (h,)), m=3))
    # moonstone in the crescent
    gc = (3.4, 0.0)
    p, nn = surf(*gc)
    pl.geos.append(F.dome(add(p, nn, .1), nn, U, 2.9, 2.2, 1.5, lambda x, y: sh.uv(gc[0] + 2.9 * x, gc[1] - 2.2 * y), W, 18, 4))
    ell = lambda a, b, n=48: [(gc[0] + a * math.cos(2 * math.pi * i / n), gc[1] + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    ein = ell(2.9, 2.2, 28)
    eout = ell(4.0, 3.2, 28)
    pl.rise(eout + eout[:1], ein + ein[:1], .8, 4)
    # -- art
    full = sh.mask(ring2)
    lum = F.noise(sh.size, 26, 5, 34)
    base = __import__('texatlas').ramp(lum, ENAMEL)
    sh.rgb.paste(base, (0, 0))
    glow = sh.mask([(2.4 + 15 * math.cos(a * .1257), 11 * math.sin(a * .1257)) for a in range(50)]).filter(ImageFilter.GaussianBlur(70))
    sh.rgb.paste((74, 44, 134), (0, 0), glow.point([int(i * .75) for i in range(256)]))
    # etched veins of a leaf
    veins = []
    for i in range(9):
        u0 = 22 - i * 5.2
        for sg in (1, -1):
            veins.append((F.curve([(u0, 0), (u0 + 1.8, 5.0 * sg), (u0 + 5.0, 11.0 * sg), (u0 + 7.0, 16 * sg)], 14), F.taper(.32, .4, .1)))
    sh.etch(ImageChops.multiply(sh.strokes(veins), full), .6)
    sh.shadow(ImageChops.invert(full), 2.2, .8)
    rim_ = [half, [(u, -v) for u, v in half]]
    caps = [[(35, .8), (30.4, 3.1), (24.0, 1.4), (22.5, 0), (24.0, -1.4), (30.4, -3.1), (35, -.8)], [(-36, .8), (-31.4, 3.1), (-24.6, 1.4), (-23.0, 0), (-24.6, -1.4), (-31.4, -3.1), (-36, -.8)]]
    m = sh.strokes([(r, 3.4) for r in rim_])
    sh.metal(m, STEEL, .8, .9, 200, 6, True, 23)
    sh.sheen(m, 70, 3.0, .35, 45)
    sh.etch(sh.strokes([([(u * .985, v * .972) for u, v in r], .3) for r in rim_]), .55)
    sh.metal(sh.mask(*caps), STEEL, .8, 1.0, 196, 6, True, 24)
    sh.metal(sh.mask(*art), STEEL, .7, .9, 184, 6, True, 25)
    sh.metal(sh.mask(eout, hole=[ein]), GOLD, .35, 1.0, 165, 8, True, 27)
    gem = sh.mask(ein)
    sh.put(gem, (10, 12, 38))
    sh.clear(gem, .16)
    lit = sh.mask([(gc[0] + 1.1 + .8 * math.cos(a * .1257), gc[1] + .7 + .5 * math.sin(a * .1257)) for a in range(50)]).filter(ImageFilter.GaussianBlur(2.5))
    sh.put(lit, (240, 244, 255))
    sh.alpha = ImageChops.lighter(sh.alpha, lit)
    # -- inner side: planks, bands and the arm strap
    bk = F.Sheet(-34, -19.5, 33, 19.5, 7, (40, 26, 30))
    bk.rgb.paste(__import__('texatlas').ramp(F.noise(bk.size, 14, 9, 22), BRONZE), (0, 0))
    bk.etch(bk.strokes([([(-31, v), (30, v)], .28) for v in (-13, -8.6, -4.3, 0, 4.3, 8.6, 13)]), .8)
    bk.metal(bk.strokes([([(u, -19), (u, 19)], 1.9) for u in (-12, 14)]), STEEL, .4, 1, 120, 14, True, 31)
    bk.metal(bk.strokes([([(-4.4, -9), (-4.4, 9)], 3.2)]), BONE, .5, 1, 110, 14, True, 33)
    rows = [[tuple(C[k] + U[k] * u * .97 + V[k] * q * w(u) * .95 + N[k] * (height(u, q * w(u)) * .82 - .75) for k in range(3)) for q in (-1, -.72, -.4, 0, .4, .72, 1)] for u in cu[::2]]
    inner = F.loft(rows, [[bk.uv(u, q * w(u)) for q in (-1, -.72, -.4, 0, .4, .72, 1)] for u in cu[::2]], W, flip=True, crease=60)
    strap = [tuple(C[k] + U[k] * -4.4 + V[k] * v + N[k] * z for k in range(3)) for v, z in F.curve([(-7.5, 3.2), (-6.0, -.4), (0, -3.0), (6.0, -.4), (7.5, 3.2)], 12)]
    s = F.sweep(strap, lambda f: F.circle(8, 1.6, .35), lambda f, k: bk.uv(-4.4 + 1.5 * math.cos(2 * math.pi * k), -8 + 16 * f), W, up=U, flip=True, crease=60)
    return [(KB.join(*pl.geos), sh.image()), (KB.join(inner, s), bk.image())]


# --------------------------------------------------------------------------- jewellery and cloth
class Skull(object):
    """how far a head with its hair reaches out from an upright axis, by angle and height"""

    def __init__(self, geos, axis, z0, z1, dz=.8, da=6):
        self.ax, self.z0, self.dz, self.da = axis, z0, dz, da
        self.nz = int(round((z1 - z0) / dz)) + 1
        tris = []
        for g in geos:
            for t in g.T:
                q = [g.P[i] for i in t]
                lo, hi = min(p[2] for p in q), max(p[2] for p in q)
                if hi > z0 - dz and lo < z1 + dz:
                    q = [(p[0] - axis[0], p[1] - axis[1], p[2]) for p in q]
                    a = [math.degrees(math.atan2(p[1], p[0])) for p in q]
                    tris.append((lo, hi, min(a), max(a), q))
        self.R = {}
        for j in range(self.nz):
            z = z0 + j * dz
            near = [t for t in tris if t[0] <= z <= t[1]]
            for a in range(-180, 180, da):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                best = 0.0
                for lo, hi, a0, a1, q in near:
                    if a1 - a0 < 180 and not (a0 - 1 <= a <= a1 + 1):
                        continue
                    r = _ray(c, s, z, q)
                    if r is not None and r > best:
                        best = r
                self.R[(a, j)] = best
        for _ in range(2):                                      # a circlet spans the small hollows of the hair
            new = {}
            for (a, j), r in self.R.items():
                nb = [self.R.get((self._wrap(a + x * da), j + y)) for x in (-1, 0, 1) for y in (-1, 0, 1)]
                nb = [x for x in nb if x]
                new[(a, j)] = .5 * max([r] + [sum(nb) / len(nb)]) + .5 * (sum(nb) / len(nb)) if nb else r
            self.R = new

    def _wrap(self, a):
        return (a + 180) % 360 - 180

    def at(self, ang, z):
        """distance from the axis (0 where there is nothing)"""
        fa, fj = (ang + 180) / float(self.da), min(self.nz - 1.001, max(0.0, (z - self.z0) / self.dz))
        a0, j0 = int(math.floor(fa)), int(fj)
        g = lambda a, j: self.R[(self._wrap(a * self.da - 180), j)]
        x, y = fa - a0, fj - j0
        return ((g(a0, j0) * (1 - x) + g(a0 + 1, j0) * x) * (1 - y) + (g(a0, j0 + 1) * (1 - x) + g(a0 + 1, j0 + 1) * x) * y)


def _ray(c, s, z, q):
    """distance along (c, s) at height z to the triangle q, or None"""
    pts = []
    for i in range(3):
        a, b = q[i], q[(i + 1) % 3]
        if (a[2] - z) * (b[2] - z) <= 0 and a[2] != b[2]:
            f = (z - a[2]) / (b[2] - a[2])
            pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    if len(pts) < 2:
        return None
    (x0, y0), (x1, y1) = max(((p, r) for p in pts for r in pts), key=lambda t: (t[0][0] - t[1][0]) ** 2 + (t[0][1] - t[1][1]) ** 2)
    # crossing of the ray with the segment
    d = c * (y1 - y0) - s * (x1 - x0)
    if abs(d) < 1e-9:
        return None
    t = (x0 * (y1 - y0) - y0 * (x1 - x0)) / d
    u = (x0 * s - y0 * c) / -d if abs(d) > 1e-9 else -1
    f = ((c * t - x0) * (x1 - x0) + (s * t - y0) * (y1 - y0)) / max(1e-9, (x1 - x0) ** 2 + (y1 - y0) ** 2)
    return t if t > 0 and -.02 <= f <= 1.02 else None


def tiara(W, skull, z0, tilt=0.0, size=1.0):
    """the guards' diadem over the hair: a dark enamelled band with silver edges, a tall crest with a moonstone over the
    brow and side leaves; z0: height of its lower edge over the brow, tilt: rise towards the ears per radian"""
    import forge as F
    from PIL import ImageChops, ImageFilter
    ax = skull.ax
    k = size
    amax = 112
    sh = F.Sheet(-amax - 4, -3.2 * k, amax + 4, 11.5 * k, 6.4, (16, 9, 34))        # degrees across, units up: see px below
    # sheet in units: 1 degree = .1 unit of length
    sh = F.Sheet(-(amax + 4) * .1, -3.2, (amax + 4) * .1, 11.5, 60, (16, 9, 34))

    def low_(a):
        a = abs(a)
        return -1.9 * F.bump(a, 0, 15) + .25 * F.bump(a, 30, 9) + tilt * math.radians(a)

    def high_(a):
        a = abs(a)
        return 1.5 + 5.9 * max(0.0, 1 - a / 25.0) ** 1.35 + 2.1 * max(0.0, 1 - abs(a - 38) / 12.0) ** 1.4 + 1.0 * max(0.0, 1 - abs(a - 62) / 11.0) ** 1.5 - .5 * F.step(80, 112, a) + tilt * math.radians(a)

    # the band narrows behind the temples and slips under the hair
    thin = lambda a: 1 - .72 * F.step(84, 112, abs(a))
    low = lambda a: .5 * (low_(a) + high_(a)) - .5 * (high_(a) - low_(a)) * thin(a)
    high = lambda a: .5 * (low_(a) + high_(a)) + .5 * (high_(a) - low_(a)) * thin(a)

    def surf(a, h, off):
        """a in degrees, h height over the lower edge line, off outwards"""
        off -= 1.5 * F.step(93, 112, abs(a))
        z = z0 + h * k
        r = max(skull.at(a, min(z, z0 + 2.2 * k)), 1.0)
        lean = (.10 * max(0.0, h - 2.0) + .045 * max(0.0, h - 2.0) ** 2) * k      # the crest leans back over the hair
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        r = r + .30 + off - lean
        return (ax[0] + c * r, ax[1] + s * r, z)

    cols = [amax * math.copysign(abs(t) ** 1.25, t) for t in [-1 + 2 * i / 72.0 for i in range(73)]]
    prof = [(0, 0), (.03, .42), (.10, .55), (.17, .30), (.5, .36), (.83, .30), (.90, .55), (.97, .42), (1, 0)]
    rows, uvs = [], []
    for a in cols:
        l, h = low(a), high(a)
        fade = 1 - .7 * F.step(92, 112, abs(a))
        rows.append([surf(a, l + (h - l) * q, t * fade) for q, t in prof])
        uvs.append([sh.uv(a * .1, l + (h - l) * q) for q, t in prof])
    geos = [F.loft(rows, uvs, W, flip=True, crease=35)]
    # its inner side, seen above the hair behind the crest
    rows = [[surf(a, low(a) + (high(a) - low(a)) * q, -.10) for q in (0, .5, 1)] for a in cols]
    uvs = [[sh.uv(a * .1, low(a) + (high(a) - low(a)) * (.2 + .6 * q)) for q in (0, .5, 1)] for a in cols]
    geos.append(F.loft(rows, uvs, W, crease=60))
    # moonstones
    def stone(a0, h0, ra, rh, d):
        p = surf(a0, h0, .32)
        c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        geos.append(F.dome(p, (c, s, .05), (0, 0, 1), rh * k, ra, d, lambda x, y: sh.uv(a0 * .1 + y * ra * .62, h0 + x * rh), W, 14, 4))
        return [(a0 * .1 + ra * .62 * math.cos(t * .1257), h0 + rh * math.sin(t * .1257)) for t in range(50)]
    big = stone(0, 1.55, .85, 1.35, .40)
    small = [stone(s * 38, 1.75, .45, .62, .26) for s in (1, -1)]
    # -- art
    outline = [(a * .1, high(a)) for a in cols] + [(a * .1, low(a)) for a in cols[::-1]]
    full = sh.mask(outline)
    sh.rgb.paste(__import__('texatlas').ramp(F.noise(sh.size, 20, 51, 30), ENAMEL), (0, 0))
    edge = lambda q0, q1: [(a * .1, low(a) + (high(a) - low(a)) * q0) for a in cols] + [(a * .1, low(a) + (high(a) - low(a)) * q1) for a in cols[::-1]]
    fil = []
    for s in (1, -1):
        for a0 in (18, 52, 76, 92):
            c = (s * a0 * .1, .5 * (low(a0) + high(a0)) + (.2 if a0 == 18 else 0))
            fil.append((F.spiral(c[0], c[1], .08, .42, 90, 90 + s * 470, 30), F.taper(.16, .04, .16)))
        fil.append((F.curve([(s * .35, 5.6), (s * .62, 4.2), (s * .95, 3.0)], 10), F.taper(.16, .03, .1)))
    sh.metal(sh.strokes(fil), STEEL, .10, 1.0, 180, 6, True, 53)
    sh.metal(ImageChops.lighter(sh.mask(edge(-.03, .17)), sh.mask(edge(.83, 1.03))), STEEL, .16, 1.0, 196, 6, True, 55)
    for g_ in [big] + small:
        cx, cy = sum(p[0] for p in g_) / 50, sum(p[1] for p in g_) / 50
        sh.metal(sh.mask([(cx + (x - cx) * 1.38, cy + (y - cy) * 1.28) for x, y in g_]), GOLD, .10, 1.0, 172, 6, True, 57)
        m = sh.mask(g_)
        sh.put(m, (12, 14, 44))
        sh.clear(m, .16)
        lit = sh.mask([(cx - .10 + (x - cx) * .30, cy + .35 * (max(p[1] for p in g_) - cy) + (y - cy) * .26) for x, y in g_]).filter(ImageFilter.GaussianBlur(2))
        sh.put(lit, (244, 248, 255))
        sh.alpha = ImageChops.lighter(sh.alpha, lit)
    return [(KB.join(*geos), sh.image())]


def cloth(W, top, length, w0, w1, back=False, x_of=None):
    """a hanging panel of the loincloth in team colour with a silver border and the crescent of the Highborne.
    W: function point -> shares; top: middle of its upper edge; x_of(t, s): how far it stands off at the depth t (0..1)"""
    import forge as F
    from PIL import ImageChops, ImageFilter
    sh = F.Sheet(-w1 - .6, -length - 1.0, w1 + .6, .8, 26, (18, 12, 34))
    sg = -1.0 if back else 1.0
    wid = lambda t: w0 + (w1 - w0) * t ** .8
    tail = lambda s: 1 - .16 * abs(s) ** 1.3                    # pointed in the middle
    nr, nc = 26, 14
    rows, uvs = [], []
    for i in range(nr + 1):
        t = i / float(nr)
        row, ur = [], []
        for j in range(nc + 1):
            s = -1 + 2 * j / float(nc)
            y, z = s * wid(t), -length * t * tail(s)
            fold = (.55 * math.sin(s * 5.2 + .6) + .28 * math.sin(s * 9.7 - .8)) * F.step(0, .5, t) * (.5 + .7 * t)
            x = (x_of(t, s) if x_of else 0.0) - 1.5 * s * s * (1 - .4 * t) + fold
            row.append((top[0] + sg * x, top[1] + y, top[2] + z))
            ur.append(sh.uv(y, z))
        rows.append(row)
        uvs.append(ur)
    g = F.loft(rows, uvs, W, flip=not back, crease=80)
    # -- art
    side = lambda s, q=1.0: [(s * q * wid(i / 30.0), -length * i / 30.0 * tail(s * q)) for i in range(31)]
    foot = lambda q=1.0, d=0.0: [(s * wid(1) * q, -length * tail(s) + d) for s in [-1 + 2 * i / 30.0 for i in range(31)]]
    shape = side(-1)[::1] + foot()[1:] + side(1)[::-1]
    full = sh.mask(shape)
    sh.put(full, (14, 10, 30))
    sh.clear(full, .10)
    # folds: soft dark and light stripes that widen downwards
    from PIL import Image
    dark = sh.strokes([([(s * wid(t) * 1.0, -length * t) for t in (.08, .4, .7, 1.0)], lambda f: .25 + .75 * f) for s in (-.62, -.12, .40, .80)]).filter(ImageFilter.GaussianBlur(9))
    sh.alpha = ImageChops.lighter(sh.alpha, dark.point([int(i * .62) for i in range(256)]))
    weave = F.noise(sh.size, 2.2, 61, 46)
    sh.alpha = ImageChops.lighter(sh.alpha, ImageChops.multiply(weave.point([max(0, i - 120) for i in range(256)]), full))
    lite = sh.strokes([([(s * wid(t), -length * t) for t in (.1, .4, .7, 1.0)], lambda f: .2 + .5 * f) for s in (-.38, .14, .62)]).filter(ImageFilter.GaussianBlur(7))
    m = lite.point([int(i * .34) for i in range(256)])
    sh.rgb.paste((225, 230, 255), (0, 0), m.point([min(255, i * 3) for i in range(256)]))
    sh.alpha = ImageChops.lighter(sh.alpha, m)
    motif = []
    for i in range(int(length / 3.0) + 1):
        for j in range(-3, 4):
            x, y = (j + .5 * (i % 2)) * 2.3, -1.2 - i * 3.0
            motif.append(F.moon(x, y, .62, 100, .30, n=14))
            motif.append([(x - .34, y - .55), (x, y - .78), (x + .34, y - .55), (x, y - 1.7)])
    mo = ImageChops.multiply(sh.mask(*motif), full)
    sh.rgb.paste((200, 210, 255), (0, 0), mo)
    sh.alpha = ImageChops.lighter(sh.alpha, mo.point([int(i * .20) for i in range(256)]))
    # border: silver braid with curling teeth on the inside, like the mages' capes
    teeth = []
    n = max(4, int(length / 4.2))
    for i in range(n):
        t = (i + .6) / (n + .4)
        for s in (1, -1):
            x, y = s * wid(t), -length * t * tail(1)
            teeth.append([(x + s * .1, y + 1.5), (x - s * 1.05, y + .75), (x - s * 1.75, y - .15), (x - s * 1.55, y - .95), (x - s * 1.25, y - .35), (x - s * .95, y - .75), (x + s * .1, y - 1.6)])
    edge = ImageChops.lighter(sh.strokes([(side(-1, .93), 1.0), (side(1, .93), 1.0), ([(x * .96, y + .5) for x, y in foot()], 1.15)]), sh.mask(*teeth))
    edge = ImageChops.multiply(edge, sh.mask([(x * 1.06, y - .4) for x, y in shape]))
    sh.metal(edge, STEEL, .22, .9, 190, 8, True, 63)
    cy = -length * .66
    r = min(2.6, wid(.6) * .52)
    emblem = [F.moon(0, cy + .9, r, 92, r * .40), [(-r * .86, cy - r * .42), (0, cy - r * .92), (r * .86, cy - r * .42), (r * .20, cy - r * 1.45), (0, cy - r * 2.4), (-r * .20, cy - r * 1.45)]]
    sh.metal(sh.mask(*emblem), STEEL, .16, .9, 205, 6, True, 65)
    return [(g, sh.image())]


# --------------------------------------------------------------------------- faces
FACES = {
    # where eyes, jaw and brows of these heads are (left side, measured on the mesh), which way the brows go
    'huntress': dict(geo=6, eye=(6.2, 1.65, 97.9), jaw=(2.9, 0.0, 96.0), brow=(7.0, 1.9, 99.4)),
    'mage': dict(geo=0, eye=(5.2, 1.7, 104.1), jaw=(1.5, 0.0, 101.6), brow=(6.3, 2.0, 104.9)),
}


def face(b, key, head, put, mood):
    """bones for a living face under the node `head` of b: {source node name: {bone: share}}. put: matrix that places the
    source head; mood(name, length) -> {'jaw'|'lids'|'brow'|'look': [(ms, 0..1)]} for a sequence of b.
    jaw 1 = wide open, lids 1 = shut, brow 1 = angry (-1 = in pain), look 1 = to the left"""
    f = FACES[key]
    keys = {k: [] for k in ('jaw', 'lids', 'brow', 'look')}
    for name, s, e in sorted(b.m.seqs, key=lambda q: q[1]):
        m = mood(name, e - s) or {}
        for k in keys:
            line = sorted((min(e - s, max(0, int(t))), v) for t, v in m.get(k) or [(0, 0.0)])
            if line[0][0] > 0:
                line.insert(0, (0, line[0][1]))
            if line[-1][0] < e - s:
                line.append((e - s, line[-1][1]))
            prev = -1
            for t, v in line:
                if s + t > prev:
                    keys[k].append((s + t, v))
                    prev = s + t
    rot = lambda k, axis, deg: KB.track(b'KGRT', [(t, KB.turned(axis, deg * v)) for t, v in keys[k]])
    move = lambda k, d: KB.track(b'KGTR', [(t, tuple(c * v for c in d)) for t, v in keys[k]])
    at = lambda p, sg=1: KB.apply(put, (p[0], p[1] * sg, p[2]))
    bind = {'bone_head': {head: 1.0}}
    jaw = b.bone('Face_Jaw', head, at(f['jaw']), rot('jaw', (0, 1, 0), 27))
    half = b.bone('Face_Lips', head, at(f['jaw']), rot('jaw', (0, 1, 0), 12))
    for n in ('jaw', 'tongue_01', 'tongue_02', 'L_lwr_lip_01', 'L_lwr_lip_02', 'M_lwr_lip', 'R_lwr_lip_01', 'R_lwr_lip_02', 'lwr_teeth'):
        bind[n + '_bind_jnt'] = {jaw: 1.0}
    for n in ('L_lip_corner', 'R_lip_corner'):
        bind[n + '_bind_jnt'] = {half: 1.0}
    for s, sg in (('L', 1), ('R', -1)):
        up = b.bone('Face_LidUpper' + s, head, at(f['eye'], sg), rot('lids', (0, 1, 0), 33))
        lo = b.bone('Face_LidLower' + s, head, at(f['eye'], sg), rot('lids', (0, 1, 0), -8))
        ey = b.bone('Face_Eye' + s, head, at(f['eye'], sg), rot('look', (0, 0, 1), 14))
        br = b.bone('Face_Brow' + s, head, at(f['brow'], sg), move('brow', (.05, -.10 * sg, -.24)), rot('brow', (1, 0, 0), 11 * sg))
        bind[s + '_upr_eyelid_bind_jnt'], bind[s + '_lwr_eyelid_bind_jnt'] = {up: 1.0}, {lo: 1.0}
        bind[s + '_eye_bind_jnt'] = {ey: 1.0}
        bind[s + '_inr_eyebrow_bind_jnt'] = bind[s + '_mid_eyebrow_bind_jnt'] = {br: 1.0}
        bind[s + '_otr_eyebrow_bind_jnt'] = {br: .6, head: .4}
    return bind


def blinks(*times):
    """lids for blinks at these milliseconds"""
    out = [(0, 0.0)]
    for t in times:
        out += [(t - 80, 0.0), (t, 1.0), (t + 45, 1.0), (t + 160, 0.0)]
    return out


def warlike(name, n):
    """moods of the warriors, by the old models' sequence names"""
    k = name.lower()
    if k.startswith('attack'):
        return dict(jaw=[(0, 0), (n * .22, .10), (n * .40, .62), (n * .58, .40), (n * .80, 0)], brow=[(0, .4), (n * .3, 1), (n * .7, .9), (n, .4)],
                    lids=[(0, 0), (n * .35, .16), (n, 0)])
    if k.startswith('spell'):
        return dict(jaw=[(0, 0), (n * .25, .45), (n * .6, .55), (n * .85, 0)], brow=[(0, 0), (n * .3, .7), (n * .8, .5), (n, 0)], lids=[(0, 0), (n * .3, .12), (n, 0)])
    if k.startswith('death'):
        return dict(jaw=[(0, 0), (n * .12, .75), (n * .45, .5), (n * .8, .22)], brow=[(0, 0), (n * .1, -1), (n * .7, -.6), (n, -.2)],
                    lids=[(0, 0), (n * .12, .55), (n * .3, .2), (n * .62, 1)])
    if k.startswith('decay'):
        return dict(jaw=[(0, .22)], brow=[(0, -.2)], lids=[(0, 1)])
    if k.startswith('walk'):
        return dict(brow=[(0, .35)])
    if k.startswith('stand'):
        if n < 1800:
            return dict(brow=[(0, .15)])
        return dict(lids=blinks(n * .42) + ([(n * .83 - 80, 0.0), (n * .83, 1.0), (n * .83 + 160, 0.0)] if n > 3000 else []), brow=[(0, .15)],
                    look=[(0, 0), (n * .44, 0), (n * .47, .8), (n * .64, .8), (n * .68, -.5), (n * .80, -.5), (n * .84, 0)])
    return {}


# --------------------------------------------------------------------------- the warriors: Palace Guard and Nightsaber Rider
class Warrior(object):
    """what both share: the packed source parts with their two textures, and the gear in the guard's space"""


_warrior = None


def _cut_head(m, g, name='bone_head'):
    """(Geo without the head, Geo of the head)"""
    ids = KB.under(m, name)
    w = [sum(k for i, k in q.items() if i in ids) for q in g.W]
    return KB.pick(g, lambda c, t: sum(w[i] for i in t) / 3 < .5), KB.pick(g, lambda c, t: sum(w[i] for i in t) / 3 >= .5)


def _huntress_head():
    """(head without choker and pendant, eyes)"""
    import forge as F
    sp = source('huntress')
    g = sp.geos[6]
    keep, eyes = [], []
    for ts in KB.pieces(g):
        v = [g.P[i] for t in ts for i in g.T[t]]
        lo, hi = min(p[2] for p in v), max(p[2] for p in v)
        if lo > 86 and hi < 92.6 and len(ts) < 300:
            continue                                            # choker, pendant
        eye = all(math.sqrt((p[0] - 6.2) ** 2 + (abs(p[1]) - 1.65) ** 2 + (p[2] - 97.9) ** 2) < 1.1 for p in v)
        (eyes if eye else keep).extend(ts)
    def cut(ts, neck):
        q = _only(g, ts)
        if neck:
            q = KB.pick(q, lambda c, t: abs(c[1]) < 14 and (c[2] > 92.0 or c[2] > 91.0 and c[0] > 3.4 or c[2] > 88.8 and math.hypot(c[0] - .3, c[1]) < 4.4))
            for i, p in enumerate(q.P):
                if p[2] < 92.3:                                 # the neck stays inside the gorget
                    k = 1 - .42 * F.step(0, 3.0, 92.3 - p[2]) * (1 - F.step(3.4, 4.3, p[0]) * F.step(90.8, 91.6, p[2]))
                    q.P[i] = (.3 + (p[0] - .3) * k, p[1] * k, p[2])
                if p[2] > 99.6:                                 # the scalp stays under the hair
                    k = 1 - .085 * F.step(99.6, 101.4, p[2])
                    q.P[i] = (.8 + (p[0] - .8) * k, p[1] * k, 97.5 + (p[2] - 97.5) * k)
        return KB.tidy(q)
    return cut(keep, True), cut(eyes, False)


def _loose_hair():
    """Tyrande's hair without the lashes under her eyes; her long brows sit a little higher on the other face"""
    m = source('tyrande')
    g = m.geos[5].copy()
    keep = []
    for ts in KB.pieces(g):
        v = {i for t in ts for i in g.T[t]}
        w = {}
        for i in v:
            for b, k in g.W[i].items():
                w[b] = w.get(b, 0) + k
        share = lambda what: sum(k for b, k in w.items() if what in m.nodes[b]['name']) / len(v)
        if share('eyelid') > .5:
            continue
        if share('eyebrow') > .5:
            for i in v:
                g.P[i] = add(g.P[i], (.25, 0, .85))
        keep += ts
    return KB.tidy(_only(g, keep))


def _bare_neck(g, img):
    """g without the skin of the neck inside the gorget"""
    px = img.convert('RGB').load()
    W, H_ = img.size
    fr = lambda x: x - math.floor(x)
    def skin(t):
        u, v = (fr(sum(fr(g.UV[i][k]) for i in t) / 3) for k in (0, 1))
        r, gr, b = px[min(W - 1, int(u * W)), min(H_ - 1, int(v * H_))]
        return r > gr + 9
    return KB.pick(g, lambda c, t: not (c[2] > 84.0 and abs(c[1]) < 4.6 and math.hypot(c[0] + .6, c[1]) < 5 and skin(t)))


def _only(g, ts):
    q = g.copy()
    q.T = [g.T[t] for t in ts]
    return q


def _joints(b, k, half_hip=5.5):
    """names and joints of the old warrior skeleton"""
    nd = b.node
    op = {n['name']: n['pivot'] for n in b.m.nodes.values()}
    B = dict(pelvis=nd('Object19'), chest=nd('Mesh01'), head=nd('portraitObject01'), uparmL=nd('Object16'), uparmR=nd('Object05'),
             forearmL=nd('Object18'), forearmR=nd('Object04'), handL=nd('Object18'), handR=nd('Object07'), thighL=nd('Object20'),
             thighR=nd('Object21'), shinL=nd('LegLeftLow'), shinR=nd('LegRightLow'), footL=nd('Object27'), footR=nd('Object26'))
    J = {}
    for s, sg in (('L', 1), ('R', -1)):
        J['legdir' + s] = (KB.unit(sub(op['Bone_Leg2_' + s], op['Bone_Leg1_' + s])), KB.unit(sub(op['Bone_Foot_' + s], op['Bone_Leg2_' + s])))
        hand = op['Hand Right Ref ' if s == 'R' else 'Hand Left Ref ']
        J['armdir' + s] = (KB.unit(sub(op['Bone_Arm2_' + s], op['Bone_Arm1_' + s])), KB.unit(sub(hand, op['Bone_Arm2_' + s])))
    return op, B, J


SIZE = 1.10             # Tyrande's body to the old guard's height
HEAD = ((6.7, 0, 97.5), (3.5, 0, 94.7), .98)        # the huntress' eyes go where Tyrande's were


def _place_warrior(b, parts, hips, mood, skeleton=None, size=None, foot=6):
    """body, head and hair of the Warrior on the skeleton of b: ({name: Geo}, joints, bones, matrices).
    skeleton: (pivots, bones, joints) of another rider's skeleton instead of the old warrior's"""
    ty, sp = source('tyrande'), source('huntress')
    SIZE = size or globals()['SIZE']
    op, B, J = skeleton or _joints(b, SIZE)
    J['hips'] = hips
    for s, sg in (('L', 1), ('R', -1)):
        J['hip' + s] = (hips[0], hips[1] + 5.5 * SIZE * sg, hips[2])
    fi = {i: KB.ID for i in ty.nodes}
    for s in 'LR':
        fist(ty, 3, s, mats=fi)
        # shoulder plates: a little larger, turned by their own bone
    # shoulder plates get their own bones: they follow 60 percent of the arm
    T0 = KB.shift((0.3, 0, 54.5), hips, SIZE)
    for s, sg, arm in (('L', 1, B['uparmL']), ('R', -1, B['uparmR'])):
        q = b.bone('Pauldron' + s, B['chest'], KB.apply(T0, (-3.5, 8.8 * sg, 81.5)), KB.follow(b.m, B['chest'], arm, .6))
        B['pauldron' + s] = {q: 1.0}
    seg, bind = person('tyrande', J, B, SIZE, 1.08, hand={'L': (1, 0, 0), 'R': (1, 0, 0)}, foot=foot)
    for s, sg in (('L', 1), ('R', -1)):
        c = J['shoulder' + s]
        seg[s + '_pauldron_bind_jnt'] = KB.mul(KB.shift(c, add(c, (0, .5 * sg, .3)), 1.16), T0)
    put = KB.mul(T0, KB.shift(*HEAD))
    fb = face(b, 'huntress', B['head'], put, mood)
    out = {'body': KB.place(ty, parts['body'], seg, bind, fi)}
    hb = {None: {B['head']: 1.0}, 'bone_chest': {B['chest']: 1.0}, 'neck_bind_jnt': {B['chest']: .35, B['head']: .65}}
    hb.update(fb)
    for n in ('face', 'eyes'):
        out[n] = KB.place(sp, parts[n], {None: put}, hb)
    out['hair'] = KB.place(ty, parts['hair'], {None: T0}, {None: {B['head']: 1.0}, **{n: v for n, v in fb.items() if 'brow' in n}})
    # loose hair: the ends rest on the back and only half follow the head
    z1, z0 = KB.apply(T0, (0, 0, 91))[2], KB.apply(T0, (0, 0, 70))[2]
    for i, p in enumerate(out['hair'].P):
        if len(out['hair'].W[i]) == 1 and B['head'] in out['hair'].W[i]:
            f = min(1.0, max(0.0, (z1 - p[2]) / (z1 - z0)))
            f = .62 * f * f * (3 - 2 * f)
            if f > .02:
                out['hair'].W[i] = {B['head']: 1 - round(f * 12) / 12.0, B['chest']: round(f * 12) / 12.0} if round(f * 12) else {B['head']: 1.0}
    return out, op, J, B, dict(T=T0, head=put, seg=seg, bind=bind)


def _move_joints(b, op, J, M):
    """pivots of the old skeleton to the new joints; returns how far the sword hand and the shield arm moved"""
    def setp(name, p):
        d = sub(p, op[name])
        b.pivot[b.node(name)] = p
        return d
    for s in 'LR':
        for n, q in (('Bone_Leg1_', 'hip'), ('Bone_Leg2_', 'knee'), ('Bone_Foot_', 'ankle'), ('Bone_Arm1_', 'shoulder'), ('Bone_Arm2_', 'elbow')):
            setp(n + s, J[q + s])
    dr = setp('Bone_Hand_R', J['handR'])
    dl = sub(J['handL'], op['Hand Left Ref '])
    for n in ('Object06', 'Object07', 'Weapon', 'Hand Right Ref ', 'Weapon Ref'):
        setp(n, add(op[n], dr))
    setp('Hand Left Ref ', add(op['Hand Left Ref '], dl))
    for n in b.m.byname:
        if n.lower().startswith(('star', 'startga')):
            setp(n, add(op[n], dl))
    for s, r in (('L', 'Foot Left Ref '), ('R', 'Foot Right Ref ')):
        setp(r, add(op[r], sub(J['ankle' + s], op['Bone_Foot_' + s])))
    dh = setp('Bone_Head', KB.apply(M['T'], (-1.5, 0, 88.5)))
    setp('Head - Ref', KB.apply(M['T'], (-1.0, 0, 95.0)))
    setp('OverHead Ref ', add(op['OverHead Ref '], (0, 0, 4)))
    return dr, sub(J['elbowL'], op['Bone_Arm2_L']), dh


def _hang(b, prefix, parent, joints, copy, mirror=False):
    """a chain of new bones for hanging cloth; copy: old nodes whose turns they take (mirrored front to back)"""
    out = []
    for i, p in enumerate(joints):
        tr = b''
        if i < len(copy) and b'KGRT' in b.m.byname[copy[i]]['tracks']:
            ks = b.m.byname[copy[i]]['tracks'][b'KGRT'][2]
            tr = KB.track(b'KGRT', [(f, (q[0], -q[1], -q[2], q[3]) if mirror else q) for f, q in ks])
        parent = b.bone('%s%d' % (prefix, i + 1), parent, p, tr)
        out.append(parent)
    return out


def along(chain, zs, soft=3.0):
    """shares for hanging cloth: bone i takes over below the height zs[i], blended over `soft`"""
    def w(p):
        z = p[2]
        out, left = {}, 1.0
        for i in range(len(chain) - 1, 0, -1):
            f = min(1.0, max(0.0, (zs[i] + soft - z) / (2.0 * soft)))
            f = round(f * 6) / 6.0
            if f * left > 0:
                out[chain[i]] = out.get(chain[i], 0) + f * left
            left *= 1 - f
        if left > 0:
            out[chain[0]] = out.get(chain[0], 0) + left
        return out
    return w


def warrior(data):
    """builds the Palace Guard and with it everything the Rider shares with it"""
    global _warrior
    import texatlas as TA
    w = Warrior()
    b = KB.Base(data)
    ty = source('tyrande')
    body, _ = _cut_head(ty, ty.geos[3])
    fc, eyes = _huntress_head()
    body = _bare_neck(body, image('Unit/Tyrande Ascended/NightElf_Tyrande_Main_Diffuse.dds'))
    w.parts = {'body': body, 'face': fc, 'eyes': eyes, 'hair': _loose_hair()}
    hips = (1.2, 0, 64.8)
    got, op, J, B, M = _place_warrior(b, w.parts, hips, warlike)
    dr, dl, _ = _move_joints(b, op, J, M)
    skull = Skull([got['face'], got['hair']], (0.6, 0.0), 104, 118)
    head = {B['head']: 1.0}
    gear = {'tiara': tiara(head, skull, TIARA[0], TIARA[1]), 'sword': sword({b.node('Weapon'): 1.0}, dr),
            'shield': shield({b.node('Object18'): 1.0}, add(dl, SHIELD_OUT))}
    # loincloth on the old chain in front and on a mirrored one behind
    front = [B['pelvis'], b.node('Mesh22'), b.node('Plane04'), b.node('Plane05')]
    for n, x, z in (('Mesh22', 9.4, 65.5), ('Plane04', 9.8, 53.5), ('Plane05', 10.1, 42.0)):
        b.pivot[b.node(n)] = (x, 0.0, z)
    zs = [99, 65.5, 53.5, 42.0]
    gear['front'] = cloth(along(front, zs), (8.9, 0, 69.5), 38.0, 3.7, 5.4, False, lambda t, s: 1.3 * t)
    rear = [(-7.6, 0, 66.0), (-8.0, 0, 54.0), (-8.4, 0, 42.0)]
    chain = [B['pelvis']] + _hang(b, 'ClothBack', B['pelvis'], rear, ['Mesh22', 'Plane04'], True)
    gear['rear'] = cloth(along(chain, zs), (-7.5, 0, 73.0), 38.0, 4.2, 5.8, True, lambda t, s: 1.0 * t)
    # -- textures: A body and face, B hair and gear
    pack = {}
    ty_img = armour_colours(image('Unit/Tyrande Ascended/NightElf_Tyrande_Main_Diffuse.dds'))
    hu = image('Unit/highborne spellbreaker/body.dds')
    box = lambda x, y, X, Y: [(x, y), (X, y), (X, Y), (x, Y)]
    lips = mouth(hu, hu, box(400, 0, 480, 38), box(374, 130, 436, 184), box(964, 0, 1024, 52), box(987, 54, 1024, 127), box(386, 330, 492, 425)).convert('RGBA')
    lips.putalpha(hu.getchannel('A'))
    A = TA.Atlas(1024, 1024)
    A.add(w.parts['body'], ty_img, 1.0)
    A.add(w.parts['face'], lips, 1.55)
    A.add(w.parts['eyes'], _tinted(hu, EYES), 1.55)
    sa, ma = A.build()
    H_ = TA.Atlas(1024, 1024)
    H_.add(w.parts['hair'], _tinted(image('Unit/Tyrande Ascended/Human_Sorceress_Hair_Diffuse.dds'), HAIR), .62)
    for n, k in (('sword', .56), ('shield', .46), ('tiara', .36), ('front', .42), ('rear', .36)):
        for j, (g, im) in enumerate(gear[n]):
            H_.add(g, im, k if j == 0 else .5)
    import hb_rider
    w.barding = hb_rider.haunch_plates()                        # drawn with the shield's picture
    for g in w.barding.values():
        H_.add(g, gear['shield'][0][1], .46)
    sb, mb = H_.build()
    w.sheets = {'a': (TA.bleed(sa, ma), ma), 'b': (TA.bleed(sb, mb), mb)}
    w.density = (A.density, H_.density)
    w.gear = {n: KB.join(*[g for g, _ in v]) for n, v in gear.items()}
    # the packed parts once more on the skeleton (the atlas has cut them along its pieces)
    b2 = KB.Base(data)
    b2.pivot = dict(b.pivot)
    got, op, J, B, M = _place_warrior(b2, w.parts, hips, warlike)
    _hang(b2, 'ClothBack', B['pelvis'], rear, ['Mesh22', 'Plane04'], True)
    w.joints, w.old, w.M, w.bones, w.moves = J, op, M, B, (dr, dl)
    b = b2
    b.keep = [0]
    ta, tb = b.texture(TEX % 'WarriorA'), b.texture(TEX % 'WarriorB')
    tc = b.texture('', 1)
    team = lambda t: b.material((0, 0x10, tc), (2, 0x10, t))
    ma_, mb_ = team(ta), team(tb)
    got['body'].tag = 'body'
    b.add(KB.join(got['body'], got['face']), ma_, 10)
    b.add(got['eyes'], b.material((0, 0x11, ta)), 10)
    b.add(got['hair'], b.material((1, 0x10, tb)), 10)
    b.add(KB.join(w.gear['tiara'], w.gear['front'], w.gear['rear']), mb_, 10)
    b.add(w.gear['sword'], mb_, 3)
    b.add(w.gear['shield'], mb_, 11)
    w.base, w.placed = b, got
    _warrior = w
    return w


TEX = 'war3mapImported\\Highborne\\%s.blp'
TIARA = (111.4, .9)
SHIELD_OUT = (0, 1.2, 0)


def _tinted(im, stops):
    """an image in the colours of a ramp, by its brightness; its alpha stays"""
    import texatlas as TA
    out = TA.ramp(im.convert('RGB').convert('L'), stops).convert('RGBA')
    out.putalpha(im.getchannel('A'))
    return out


def _edge(g, sg, z0, z1, y):
    """how far g reaches to the front (sg 1) or back (-1) between two heights near the middle"""
    return sg * max(sg * p[0] for p in g.P if z0 <= p[2] <= z1 and abs(p[1]) < y)


def guard(data):
    """(new Palace Guard, {texture path: image, mask})"""
    w = warrior(data)
    info = []
    mdx = w.base.write(info=info)
    return mdx, {TEX % ('Warrior' + k.upper()): v for k, v in w.sheets.items()}, info


def _blink_line(n, every, first):
    t, out = first, []
    while t < n - 250:
        out.append(t)
        t += every
    return blinks(*out)


def _speech(b, node):
    """how far the old jaw is open over the sequences of an old portrait: {sequence start: [(ms, 0..1)]}"""
    tr = b.m.byname[node]['tracks'].get(b'KGRT')
    ang = lambda q: 2 * math.degrees(math.asin(max(-1.0, min(1.0, math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)))))
    top = max(ang(q) for _, q in tr[2])
    out = {}
    for _, s, e in b.m.seqs:
        out[s] = [(t - s, min(1.0, ang(q) / top)) for t, q in tr[2] if s <= t <= e]
    return out


def talker(b, jaw_node='Object03'):
    """moods for the sequences of the old portrait: it blinks, looks around, and speaks with the old jaw's timing"""
    talk = _speech(b, jaw_node)

    def mood(name, n):
        s = [a for nm, a, e in b.m.seqs if nm == name][0]
        if 'talk' in name.lower():
            brow = []
            last = -900
            for t, v in talk[s]:                                # brows go up with the loud syllables
                if v > .7 and t - last > 800:
                    brow += [(max(0, t - 160), 0.0), (t, -.55), (t + 260, -.1)]
                    last = t
            look = [(0, 0), (n * .30, 0), (n * .33, .55), (n * .50, .55), (n * .53, 0), (n * .72, 0), (n * .75, -.5), (n * .88, -.5), (n * .91, 0)]
            return dict(jaw=[(t, .62 * v) for t, v in talk[s]], brow=brow or [(0, 0)], lids=_blink_line(n, 1500, 500), look=look)
        if n > 2000:
            return dict(lids=_blink_line(n, 1500, 620), brow=[(0, 0), (n * .35, 0), (n * .45, .55), (n * .75, .55), (n * .9, 0)],
                        look=[(0, 0), (n * .20, 0), (n * .23, .8), (n * .46, .8), (n * .50, -.4), (n * .74, -.4), (n * .78, 0)])
        return dict(brow=[(0, 0), (n * .5, .22), (n, 0)])
    return mood


def warrior_portrait(data, w):
    """the detailed head on the old portrait's skeleton: it blinks, looks around, and speaks with the old jaw's timing"""
    b = KB.Base(data)
    sp, ty = source('huntress'), source('tyrande')
    k, eye = PORTRAIT
    e0 = KB.apply(w.M['head'], (6.7, 0, 97.5))
    Q = KB.shift(e0, eye, k)                                    # the guard's space to the portrait's
    chest, head = b.node('Bone_Chest'), b.node('Bone_Head')
    b.pivot[head] = KB.apply(Q, KB.apply(w.M['T'], (-1.5, 0, 88.0)))
    mood = talker(b)
    put = KB.mul(Q, w.M['head'])
    fb = face(b, 'huntress', head, put, mood)
    hb = {None: {head: 1.0}, 'bone_chest': {chest: 1.0}, 'neck_bind_jnt': {chest: .35, head: .65}}
    hb.update(fb)
    fc, ey = (KB.place(sp, w.parts[n], {None: put}, hb) for n in ('face', 'eyes'))
    old = w.placed
    hw = w.bones['head']
    hair = KB.place(ty, w.parts['hair'], {None: KB.mul(Q, w.M['T'])}, {None: {head: 1.0}, **{n: v for n, v in fb.items() if 'brow' in n}})
    for i, q in enumerate(old['hair'].W):
        if w.bones['chest'] in q:
            hair.W[i] = {head: q.get(hw, 0.0), chest: q[w.bones['chest']]}
            if hair.W[i][head] <= 0:
                hair.W[i] = {chest: 1.0}
    body = KB.pick(KB.moved(old['body'], Q), lambda c, t: c[2] > eye[2] - 34)
    neck = {i for i in range(len(body.W)) if hw in body.W[i]}
    body.W = [{head: q.get(hw), chest: 1 - q.get(hw)} if i in neck and q.get(hw) < .99 else {head: 1.0} if i in neck else {chest: 1.0} for i, q in enumerate(body.W)]
    crown = KB.moved(w.gear['tiara'], Q)
    crown.W = [{head: 1.0}] * len(crown.P)
    ta, tb = b.texture(TEX % 'WarriorA'), b.texture(TEX % 'WarriorB')
    tc = b.texture('', 1)
    ma, mb = (b.material((0, 0x10, tc), (2, 0x10, t)) for t in (ta, tb))
    b.keep = [0]
    b.add(KB.join(body, fc), ma)
    b.add(ey, b.material((0, 0x11, ta)))
    b.add(hair, b.material((1, 0x10, tb)))
    b.add(crown, mb)
    info = []
    return b.write(info=info), info


PORTRAIT = (1.32, (4.2, -0.1, 77.0))
