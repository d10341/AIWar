"""The Highborne Nightsaber Rider with sculpted detail: the Palace Guard's body and gear (hb_remake.py) in the saddle of
the detailed nightsaber of the pack's Aszune model, both on the old Moon Warrior Mounted skeleton with its old animations.
The panther stays black and in violet and silver plate as before; it gets a face that blinks, snarls and lays back its ears."""
import math

import kitbash as KB
import hb_remake as H
from hb_remake import add, dist, lerp, sub

SCALE = .92             # size of the nightsaber
SHIFT = (-15.5, -.4, 0)
P = 'mount_'
S_ = '_bind_jnt'


def relief(lum, normal, k):
    """a picture's brightness with the shape of its normal map painted in (this game's models have none): ridges lighter,
    grooves darker"""
    import texatlas as TA
    from PIL import ImageChops, ImageStat
    x, y, _ = normal.split()
    d = lambda c, u, v: TA.calc(lambda a: a['float'](a['p']) - a['float'](a['q']), p=ImageChops.offset(c, -u, -v), q=ImageChops.offset(c, u, v))
    # a height field has no curl: that tells which way this map's second channel points
    way = ImageStat.Stat(TA.calc(lambda a: a['p'] * a['q'], p=d(x, 0, 1), q=d(y, 1, 0))).mean[0]
    way = 1.0 if way > 0 else -1.0
    ridge = TA.calc(lambda a: a['p'] + a['q'] * way, p=d(x, 1, 0), q=d(y, 0, 1))
    return TA.to_l(TA.calc(lambda a: a['float'](a['l']) + a['max'](a['min'](a['r'] * k, 60.0), -80.0), l=lum, r=ridge))


def _colours():
    """the mount's three pictures in the colours of the guard: {name: RGBA image (alpha 0 = team colour, fur: cut-out)}"""
    import texatlas as TA
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    D = 'Unit/Aszune (Sponsored by Missing Shadowsong)/Aszune/aszune_'
    out = {}
    # the fur: black with a blue sheen, the light marks of face and paws stay as grey
    im = H.image(D + 'mount_diffuse.dds').convert('RGBA').resize((1024, 1024), Image.LANCZOS)
    r, g, b, a = im.split()
    lum = im.convert('RGB').convert('L')
    F_, L_ = (lambda c: c.convert('F')), lum.convert('F')
    fur = TA.ramp(lum, FUR)
    warm = TA.to_l(TA.calc(lambda q: q['min'](q['max']((q['r'] - q['b'] - 4.0) / 14.0, 0), 1) * 255.0, r=F_(r), b=F_(b))).filter(ImageFilter.GaussianBlur(.8))
    ImageDraw.Draw(warm).rectangle((548, 150, 1024, 1010), fill=0)          # the scars on its back turn into fur
    keep = im.convert('RGB')                                    # mouth, teeth, claws, nose
    fur = Image.composite(keep, fur, warm)
    fur.putalpha(a)
    out['fur'] = fur
    eye = TA.ramp(lum, CATEYE).convert('RGBA')
    out['eye'] = eye
    # the armour: gold to silver, stone and quilt to violet enamel, the gem in the team's colour, pale feathers
    im = H.image(D + 'mountarmor_diffuse.dds').convert('RGBA')
    r, g, b, a = im.split()
    lum = im.convert('RGB').convert('L')
    gold = TA.to_l(TA.calc(lambda q: q['min'](q['max']((q['r'] - q['b'] - 6.0) / 16.0, 0), 1) * 255.0, r=F_(r), b=F_(b))).filter(ImageFilter.GaussianBlur(.7))
    near = gold.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MinFilter(17)).filter(ImageFilter.GaussianBlur(1.2))
    gold = ImageChops.lighter(gold, ImageChops.multiply(near, lum.point([max(0, min(255, (i - 84) * 8)) for i in range(256)])))      # its pale gleams too
    lum = relief(lum, H.image(D + 'mountarmor_normal.dds').convert('RGB'), .8)
    lift = lambda k, c: lum.point([max(0, min(255, int(i * k + c))) for i in range(256)])
    pic = Image.composite(TA.ramp(lift(1.12, -26), H.STEEL), TA.ramp(lift(.92, 2), H.PLATE), gold)
    fe = Image.new('L', im.size, 0)
    ImageDraw.Draw(fe).rectangle((774, 386, 956, 496), fill=255)
    pic.paste(TA.ramp(lift(1.0, 0), FEATHER), (0, 0), fe)
    gem = Image.new('L', im.size, 0)
    ImageDraw.Draw(gem).ellipse((685 - 50, 317 - 40, 685 + 50, 317 + 40), fill=255)
    blue = TA.to_l(TA.calc(lambda q: q['min'](q['max']((q['b'] - q['r'] - 6.0) / 20.0, 0), 1) * 255.0, r=F_(r), b=F_(b))).filter(ImageFilter.GaussianBlur(.8))
    gem = ImageChops.multiply(gem, blue)
    pic.paste(TA.ramp(lift(.6, -6), GEM), (0, 0), gem)
    al = gem.point([255 - int(i * .80) for i in range(256)])
    al = ImageChops.lighter(al, lift(3.4, -560))                # the gleam on the stone stays white
    pic.putalpha(al)
    out['armour'] = pic
    # the saddle: cloth in the team's colour, metal silver, straps dark leather
    im = H.image(D + 'mountpad_diffuse.dds').convert('RGBA').resize((1024, 1024), Image.LANCZOS)
    r, g, b, a = im.split()
    lum = im.convert('RGB').convert('L')
    warm = TA.to_l(TA.calc(lambda q: q['min'](q['max']((q['r'] - q['b'] - 4.0) / 16.0, 0), 1) * 255.0, r=F_(r), b=F_(b))).filter(ImageFilter.GaussianBlur(.7))
    purple = TA.to_l(TA.calc(lambda q: q['min'](q['max']((q['b'] - q['g'] - 10.0) / 14.0, 0), 1) * 255.0, g=F_(g), b=F_(b))).filter(ImageFilter.GaussianBlur(.9))
    pic = Image.composite(TA.ramp(lum.point([max(0, min(255, int(i * 1.25 - 26))) for i in range(256)]), H.STEEL), TA.ramp(lum, H.PLATE), warm)
    cloth = lum.point([max(0, min(255, int(i * 2.4 + 20))) for i in range(256)])
    pic = Image.composite(Image.merge('RGB', (cloth.point([int(i * .55) for i in range(256)]),) * 2 + (cloth.point([int(i * .75) for i in range(256)]),)), pic, purple)
    pic.putalpha(purple.point([255 - int(i * .74) for i in range(256)]))
    out['pad'] = pic
    return out


FUR = [(0, (1, 1, 4)), (28, (9, 9, 18)), (50, (24, 25, 44)), (80, (44, 47, 78)), (120, (62, 66, 102)), (160, (92, 96, 136)), (200, (138, 143, 182)),
       (255, (206, 210, 236))]
CATEYE = [(0, (6, 8, 2)), (34, (40, 52, 6)), (70, (150, 176, 24)), (110, (226, 244, 92)), (180, (250, 255, 190)), (255, (255, 255, 240))]
FEATHER = [(0, (18, 12, 40)), (90, (84, 72, 140)), (150, (156, 148, 206)), (210, (222, 220, 246)), (255, (255, 255, 255))]
GEM = [(0, (2, 2, 10)), (90, (30, 34, 70)), (160, (150, 160, 200)), (255, (250, 252, 255))]


def _cat_parts():
    """{name: Geo} of the mount in its own space"""
    m = H.source('aszune')
    g = m.geos[26]
    cat, eyes = [], []
    for ts in KB.pieces(g):
        w = {}
        v = {i for t in ts for i in g.T[t]}
        for i in v:
            for b, k in g.W[i].items():
                w[m.nodes[b]['name']] = w.get(m.nodes[b]['name'], 0) + k
        (eyes if '_eye_' in max(w, key=w.get) else cat).extend(ts)
    q = lambda ts: KB.tidy(H._only(g, ts))
    ears = m.geos[29].copy()
    return {'cat': q(cat), 'eyes': q(eyes), 'ears': ears, 'fur': m.geos[27].copy(), 'armour': m.geos[22].copy(), 'pad': m.geos[28].copy()}


def _snarl(b):
    """[(ms, 0..1)] how far the old panther opens its jaw, from the turn of its jaw bone"""
    tr = b.m.byname['Object15']['tracks'][b'KGRT'][2]
    ang = lambda q: 2 * math.degrees(math.asin(max(-1.0, min(1.0, math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)))))
    return [(t, min(1.0, ang(q) / 62.0)) for t, q in tr]


def _cat_face(b, head, T):
    """bones for the panther's face: {source node name: {bone: share}}"""
    m = H.source('aszune')
    at = lambda n: KB.apply(T, m.byname[P + n + S_]['pivot'])
    line = _snarl(b)
    # every sequence starts and ends with a key of its own
    keys = {}
    for name, s, e in b.m.seqs:
        inside = [(t, v) for t, v in line if s <= t <= e]
        if not inside or inside[0][0] > s:
            inside.insert(0, (s, inside[0][1] if inside else 0.0))
        if inside[-1][0] < e:
            inside.append((e, inside[-1][1]))
        keys.update(inside)
    line = sorted(keys.items())
    lids = {}
    for name, s, e in b.m.seqs:
        k, n = name.lower(), e - s
        if k.startswith('death'):
            q = [(0, 0.0), (int(n * .35), .1), (int(n * .75), .95), (n, 1.0)]
        elif k.startswith('decay'):
            q = [(0, 1.0), (n, 1.0)]
        elif k.startswith('stand') and n > 1200:
            q = [(0, 0.0)] + [(int(t), v) for t, v in H.blinks(n * .30)[1:]] + ([(int(t), v) for t, v in H.blinks(n * .74)[1:]] if n > 2200 else []) + [(n, 0.0)]
        elif k.startswith('attack'):
            q = [(0, .10), (int(n * .3), .34), (int(n * .7), .30), (n, .10)]
        else:
            q = [(0, 0.0), (n, 0.0)]
        for t, v in q:
            lids[s + t] = v
    lids = sorted(lids.items())
    rot = lambda L, axis, deg: KB.track(b'KGRT', [(t, KB.turned(axis, deg * v)) for t, v in L])
    move = lambda L, d: KB.track(b'KGTR', [(t, tuple(c * v for c in d)) for t, v in L])
    bind = {}
    jaw = b.bone('Beast_Jaw', head, at('jaw'), rot(line, (0, 1, 0), 25))
    half = b.bone('Beast_Lips', head, at('jaw'), rot(line, (0, 1, 0), 12))
    for n in ('jaw', 'L_lwr_lip_01', 'L_lwr_lip_02', 'M_lwr_lip', 'R_lwr_lip_01', 'R_lwr_lip_02', 'beard', 'tongue_01', 'tongue_02'):
        bind[P + n + S_] = {jaw: 1.0}
    for n in ('L_lip_corner', 'R_lip_corner'):
        bind[P + n + S_] = {half: 1.0}
    nose = b.bone('Beast_Nose', head, at('nose'), move(line, (-.6, 0, .9)))
    bind[P + 'nose' + S_], bind[P + 'M_upr_lip' + S_] = {nose: 1.0}, {nose: 1.0}
    for s, sg in (('L', 1), ('R', -1)):
        lip = b.bone('Beast_Lip' + s, head, at(s + '_upr_lip_01'), move(line, (-.8, .5 * sg, 2.1)))
        for n in ('_upr_lip_01', '_upr_lip_02', '_whisker'):
            bind[P + s + n + S_] = {lip: 1.0}
        bind[P + s + '_cheek' + S_] = {lip: .4, head: .6}
        brow = b.bone('Beast_Brow' + s, head, at(s + '_mid_eyebrow'), move(line, (.4, -.7 * sg, -1.3)))
        for n in ('_inr_eyebrow', '_mid_eyebrow'):
            bind[P + s + n + S_] = {brow: 1.0}
        bind[P + s + '_otr_eyebrow' + S_] = {brow: .5, head: .5}
        ear = b.bone('Beast_Ear' + s, head, at(s + '_ear'), rot(line, KB.unit((.35 * sg, -1, 0)), 46))
        bind[P + s + '_ear' + S_] = {ear: 1.0}
        up = b.bone('Beast_LidUpper' + s, head, at(s + '_eye'), rot(lids, (0, 1, 0), 36))
        lo = b.bone('Beast_LidLower' + s, head, at(s + '_eye'), rot(lids, (0, 1, 0), -12))
        bind[P + s + '_upr_eyelid' + S_], bind[P + s + '_lwr_eyelid' + S_] = {up: 1.0}, {lo: 1.0}
    return bind


def _place_cat(b, parts):
    """the mount on the old panther's bones: ({name: Geo}, joints); moves the pivots of its legs, head and tail"""
    m = H.source('aszune')
    op = {n['name']: n['pivot'] for n in b.m.nodes.values()}
    nd = b.node
    k = SCALE
    T = KB.shift((0, 0, 0), SHIFT, k)
    p = lambda n: m.byname[P + n + S_]['pivot'] if P + n + S_ in m.byname else m.byname[P + n]['pivot']
    chest, mid, rump, head = nd('Mesh21'), nd('cat'), nd('Mesh13'), nd('Object06')
    seg = {None: T}
    bind = {None: {mid: 1.0}, P + 'spine_01' + S_: {mid: .6, rump: .4}, P + 'spine_02' + S_: {mid: .65, chest: .35}, P + 'bone_chest': {chest: 1.0},
            P + 'neck' + S_: {chest: .5, head: .5}, P + 'bone_head': {head: 1.0}, P + 'pelvis' + S_: {rump: 1.0}}
    J = {}
    ground = lambda n: KB.apply(T, p(n))[2]
    d = lambda a, c: KB.unit(sub(op[c], op[a]))
    for s, top, low, foot, bones in (('L', 'Bone Front L Leg', 'BONE_LEG', 'BONE_Foot FL', ('Object08', 'Mesh19', 'Mesh18')),
                                     ('R', 'Bone Front R Leg', 'BONE_LEG01', 'BONE_Foot FR', ('Mesh11', 'Mesh17', 'Mesh20'))):
        a, e, w = p(s + '_upr_arm'), p(s + '_lwr_arm'), p(s + '_hand')
        A = KB.apply(T, a)
        E = add(A, d(top, low), dist(a, e) * k)
        dn = d(low, foot)
        W = add(E, dn, (E[2] - ground(s + '_hand')) / -dn[2])
        seg[P + s + '_upr_arm' + S_] = KB.limb(a, e, A, E, k)
        seg[P + s + '_lwr_arm' + S_] = KB.limb(e, w, E, W, k)
        seg[P + s + '_hand' + S_] = KB.shift(w, W, k)
        up, lo, ft = (nd(n) for n in bones)
        bind[P + s + '_shoulder' + S_] = {chest: .45, up: .55}
        bind[P + s + '_upr_arm' + S_], bind[P + s + '_lwr_arm' + S_], bind[P + s + '_hand' + S_] = {up: 1.0}, {lo: 1.0}, {ft: 1.0}
        b.pivot[nd(top)], b.pivot[nd(low)], b.pivot[nd(foot)] = A, E, W
        J['fore' + s] = (E, W, (up, lo, ft))
    for s, top, low, hock, foot, bones in (('L', 'Bone Back L Leg', 'BONE_LEG06', 'BONE_LEG05', 'BONE_Foot BL', ('Mesh23', 'Mesh24', 'Mesh16', 'Mesh15')),
                                           ('R', 'Bone Back R Leg', 'BONE_LEG07', 'BONE_LEG04', 'BONE_Foot BR', ('Mesh05', 'Object07', 'Mesh14', 'Mesh04'))):
        h, kn, an, fo = p(s + '_leg_01'), p(s + '_leg_02'), p(s + '_leg_03'), p('bone_leg_' + ('left' if s == 'L' else 'right'))
        B0 = KB.apply(T, h)
        d1, d2, d3 = d(top, low), d(low, hock), d(hock, foot)
        l1, l2, l3 = dist(h, kn) * k, dist(kn, an) * k, dist(an, fo) * k
        z = ground('bone_leg_' + ('left' if s == 'L' else 'right'))
        f = (B0[2] - z + d2[2] * l2) / -(d1[2] * l1 + d3[2] * l3)       # thigh and foot stretch until the paw stands
        K = add(B0, d1, l1 * f)
        A = add(K, d2, l2)
        W = add(A, d3, l3 * f)
        seg[P + s + '_leg_01' + S_] = KB.limb(h, kn, B0, K, k)
        seg[P + s + '_leg_02' + S_] = KB.limb(kn, an, K, A, k)
        seg[P + s + '_leg_03' + S_] = KB.limb(an, fo, A, W, k)
        seg[P + 'bone_leg_' + ('left' if s == 'L' else 'right')] = KB.shift(fo, W, k)
        th, sh, mt, ft = (nd(n) for n in bones)
        bind[P + s + '_leg_01' + S_], bind[P + s + '_leg_02' + S_], bind[P + s + '_leg_03' + S_] = {th: 1.0}, {sh: 1.0}, {mt: 1.0}
        bind[P + 'bone_leg_' + ('left' if s == 'L' else 'right')] = {ft: 1.0}
        for n, q in ((top, B0), (low, K), (hock, A), (foot, W)):
            b.pivot[nd(n)] = q
        J['hind' + s] = (A, W, (sh, mt, ft), f)
    ta, tb, tc = nd('Mesh03'), nd('Mesh02'), nd('Mesh01')
    for n, q in (('01', {ta: .8, rump: .2}), ('02', {ta: .5, tb: .5}), ('03', {tb: 1.0}), ('04', {tc: .7, tb: .3}), ('05', {tc: 1.0})):
        bind[P + 'tail_' + n + S_] = q
    b.pivot[nd('BONE tail A')], b.pivot[nd('BONE tail B')], b.pivot[nd('BONE tail C')] = (KB.apply(T, p('tail_' + n)) for n in ('01', '03', '04'))
    b.pivot[nd('Bone Wolf Head')] = KB.apply(T, lerp(p('neck'), p('hd_anim'), .55))
    bind.update(_cat_face(b, head, T))
    out = {n: KB.place(m, g, seg, bind) for n, g in parts.items()}
    J['T'] = T
    return out, J


# --------------------------------------------------------------------------- the rider
SEAT = (-9.2, -.5, 78.2)        # the middle of her hips on the saddle
SIZE = 1.06


def _rider_skeleton(b):
    """names, bones and joints of the old rider for H._place_warrior"""
    nd = b.node
    op = {n['name']: n['pivot'] for n in b.m.nodes.values()}
    cat = nd('cat')
    B = dict(pelvis=cat, chest=nd('Mesh09'), head=nd('Head'), uparmL=nd('Mesh30'), uparmR=nd('Object09'), forearmL=nd('Mesh31'),
             forearmR=nd('Mesh29'), handL=nd('Object12'), handR=nd('Mesh33'))
    J = {}
    for s, sg in (('L', 1), ('R', -1)):
        for n in ('thigh', 'shin', 'foot'):
            B[n + s] = cat
        J['legdir' + s] = (KB.unit((11.5, 18.0 * sg, -13.0)), KB.unit((-6.5, 3.2 * sg, -24.0)))
        J['armdir' + s] = (KB.unit(sub(op['Bone_Arm2_' + s], op['Bone_Arm1_' + s])), KB.unit(sub(op['Bone_Hand_' + s], op['Bone_Arm2_' + s])))
    return op, B, J


def _seat(b, w):
    """the warrior of hb_remake on the saddle: ({name: Geo}, joints, matrices, gear)"""
    got, op, J, B, M = H._place_warrior(b, w.parts, SEAT, H.warlike, _rider_skeleton(b), SIZE, 14)
    # pivots
    for s in 'LR':
        for n, q in (('Bone_Arm1_', 'shoulder'), ('Bone_Arm2_', 'elbow'), ('Bone_Hand_', 'hand')):
            b.pivot[b.node(n + s)] = J[q + s]
    b.pivot[b.node('Bone_Head')] = KB.apply(M['T'], (-1.5, 0, 88.5))
    # gear: from the guard's hands into hers
    k = SIZE / H.SIZE
    G = w.joints
    sw = KB.shift(G['handR'], J['handR'], k)
    fa = KB.limb(G['elbowL'], G['handL'], J['elbowL'], J['handL'], k)
    gear = {'sword': KB.moved(w.gear['sword'], sw), 'shield': KB.moved(w.gear['shield'], fa)}
    gear['sword'].W = [{B['handR']: 1.0}] * len(gear['sword'].P)
    gear['shield'].W = [{B['forearmL']: 1.0}] * len(gear['shield'].P)
    hd = KB.mul(M['T'], _inverse(w.M['T']))
    gear['tiara'] = KB.moved(w.gear['tiara'], hd)
    gear['tiara'].W = [{B['head']: 1.0}] * len(gear['tiara'].P)
    return got, J, M, gear, B


def _inverse(m):
    """inverse of a turn with one scale and a shift"""
    r = [row[:3] for row in m]
    k2 = sum(c * c for c in r[0])
    t = tuple(row[3] for row in m)
    q = [tuple(r[j][i] / k2 for j in range(3)) for i in range(3)]
    return tuple(tuple(q[i]) + (-sum(q[i][j] * t[j] for j in range(3)),) for i in range(3))


# --------------------------------------------------------------------------- what the panther wears besides
class Ground(object):
    """how high a body reaches over a plane (centre C, axes U and V, normal N) at the points u, v"""

    def __init__(self, geos, C, U, V, N, u0=-34, v0=-20, nu=36, nv=22, step=1.9):
        self.u0, self.v0, self.nu, self.nv, self.step = u0, v0, nu, nv, step
        lu, lv = KB.dot(U, U), KB.dot(V, V)
        h = {}
        for g in geos:
            q = [(KB.dot(sub(p, C), U) / lu, KB.dot(sub(p, C), V) / lv, KB.dot(sub(p, C), N)) for p in g.P]
            for t in g.T:
                a, b, c = (q[i] for i in t)
                if max(a[2], b[2], c[2]) < -9:
                    continue
                d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(d) < 1e-6:
                    continue
                i0, i1 = (int(f((f(a[0], b[0], c[0]) - u0) / step)) for f in (min, max)) if 0 else (int(math.ceil((min(a[0], b[0], c[0]) - u0) / step)), int(math.floor((max(a[0], b[0], c[0]) - u0) / step)))
                j0, j1 = int(math.ceil((min(a[1], b[1], c[1]) - v0) / step)), int(math.floor((max(a[1], b[1], c[1]) - v0) / step))
                for i in range(max(0, i0), min(nu, i1 + 1)):
                    for j in range(max(0, j0), min(nv, j1 + 1)):
                        x, y = u0 + i * step, v0 + j * step
                        k1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
                        k2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
                        if k1 >= -.01 and k2 >= -.01 and k1 + k2 <= 1.01:
                            z = k1 * a[2] + k2 * b[2] + (1 - k1 - k2) * c[2]
                            if z > h.get((i, j), -9):
                                h[(i, j)] = z
        full = {(i, j): h.get((i, j)) for i in range(nu) for j in range(nv)}
        for _ in range(60):                                     # holes take the height of their neighbours
            empty = [k for k, v in full.items() if v is None]
            if not empty:
                break
            new = {}
            for i, j in empty:
                nb = [full.get((i + x, j + y)) for x in (-1, 0, 1) for y in (-1, 0, 1)]
                nb = [v for v in nb if v is not None]
                if nb:
                    new[(i, j)] = sum(nb) / len(nb)
            full.update(new)
        for _ in range(5):
            full = {(i, j): .4 * v + .6 * sum(full.get((i + x, j + y), v) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4 for (i, j), v in full.items()}
        self.h = full

    def __call__(self, u, v):
        x, y = (min(n - 1.001, max(0.0, (c - o) / self.step)) for c, o, n in ((u, self.u0, self.nu), (v, self.v0, self.nv)))
        i, j = int(x), int(y)
        a, b = x - i, y - j
        h = self.h
        return (h[(i, j)] * (1 - a) + h[(i + 1, j)] * a) * (1 - b) + (h[(i, j + 1)] * (1 - a) + h[(i + 1, j + 1)] * a) * b


_old_rider = None


def _base():
    """the old Rider as a base"""
    return KB.Base(_old_rider)


def haunch_plates():
    """two leaf plates over the panther's thighs, shaped after its body: {side: Geo}"""
    b = _base()
    got, J = _place_cat(b, {'cat': _cat_parts()['cat']})
    cat, out = got['cat'], {}
    for s, sg, th in (('L', 1, 'Mesh23'), ('R', -1, 'Mesh05')):
        near = KB.pick(cat, lambda c, t: c[1] * sg > 5 and -80 < c[0] < -10 and c[2] > 26)
        C = (-41.5, 15.0 * sg, 57.0)
        up = KB.unit((-.16, -.16 * sg, 1.0))
        back = KB.unit(KB.cross(up, (0, -1, 0)))
        U, V = tuple(c * .58 for c in up), tuple(-c * .78 * sg for c in back)
        N = KB.unit(tuple(-c for c in KB.cross(U, V)))
        gr = Ground([near], C, U, V, N)
        g = H.shield({b.node(th): .55, b.node('Mesh13'): .45}, plate=(C, U, V, lambda u, v, gr=gr: gr(u, v) + .9))
        out[s] = g
    return out


def _wraps(cat, J):
    """silver-rimmed bindings in the team's colour around the panther's lower legs: [(Geo, image)]"""
    import forge as F
    from PIL import ImageChops, ImageFilter
    import texatlas as TA
    sh = F.Sheet(0, 0, 14, 11, 22, (30, 34, 60))
    geos = []
    for key, f0, f1 in (('foreL', .10, .80), ('foreR', .10, .80), ('hindL', -.02, .66), ('hindR', -.02, .66)):
        E, W_ = J[key][:2]
        ids = J[key][2]
        bone = ids[1]
        D = KB.unit(sub(W_, E))
        L = dist(E, W_)
        out = (0, 1.0 if key[-1] == 'L' else -1.0, 0)
        X = KB.unit(tuple(c - KB.dot(out, D) * d for c, d in zip(out, D)))
        Y = KB.cross(D, X)
        g = cat.copy()
        g.T = [t for t in cat.T if sum(sum(k for b_, k in cat.W[i].items() if b_ in ids) for i in t) > 2.2]
        g = KB.tidy(g)
        g.P = [(KB.dot(sub(p, E), X), KB.dot(sub(p, E), Y), KB.dot(sub(p, E), D)) for p in g.P]
        a0, a1 = L * f0, L * f1
        # the middle of the leg at each height: the joints lie beside it
        mids = []
        for i in range(9):
            z = a0 - 1 + (a1 - a0 + 2) * i / 8.0
            cut = []
            for t in g.T:
                q = [g.P[j] for j in t]
                for x, y in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0])):
                    if (x[2] - z) * (y[2] - z) < 0:
                        f = (z - x[2]) / (y[2] - x[2])
                        cut.append((x[0] + (y[0] - x[0]) * f, x[1] + (y[1] - x[1]) * f))
            r2 = sorted(math.hypot(*c) for c in cut)[int(len(cut) * .8)] * 1.25 if cut else 0
            cut = [c for c in cut if math.hypot(*c) <= r2] or [(0.0, 0.0)]
            mids.append(tuple((min(c[k] for c in cut) + max(c[k] for c in cut)) / 2 for k in (0, 1)))
        for _ in range(3):
            mids = [tuple((mids[max(0, i - 1)][k] + 2 * m_[k] + mids[min(8, i + 1)][k]) / 4 for k in (0, 1)) for i, m_ in enumerate(mids)]
        def mid(z):
            x = min(7.999, max(0.0, (z - a0 + 1) / (a1 - a0 + 2) * 8))
            return lerp(mids[int(x)], mids[int(x) + 1], x - int(x))
        g.P = [(x - mid(z)[0], y - mid(z)[1], z) for x, y, z in g.P]
        sk = H.Skull([g], (0, 0), a0 - 1.6, a1 + 1.6, .9, 15)
        H_ = a1 - a0
        prof = [(0, -.5), (.02, 1.0), (.07, 1.45), (.14, 1.35), (.19, .75), (.21, .5), (.36, .62), (.5, .66), (.64, .62), (.79, .5), (.81, .75), (.86, 1.35), (.93, 1.45), (.98, 1.0), (1, -.5)]
        mean = [max(1.0, sorted(sk.at(a, a0 + H_ * q) for a in range(-180, 180, 15))[12]) for q, _ in prof]
        for h0 in (-90, 90):
            rows, uvs = [], []
            for (q, off), md in zip(prof, mean):
                z = a0 + H_ * q
                mx, my = mid(z)
                row, ur = [], []
                for i in range(10):
                    a = h0 + 20.0 * i
                    r = sk.at((a + 180) % 360 - 180, z)
                    r = min(max(r, md * .72), md * 1.40) + off + .25
                    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                    row.append(tuple(E[k] + D[k] * z + X[k] * (mx + c * r) + Y[k] * (my + s * r) for k in range(3)))
                    ur.append(sh.uv(14 * i / 9.0, 11 * (1 - q)))
                rows.append(row)
                uvs.append(ur)
            geos.append(F.loft(rows, uvs, {bone: 1.0}, crease=60))
            c = [sum(p[k] for p in geos[-1].P) / len(geos[-1].P) for k in range(3)]
            if sum(KB.dot(sub(p, add(E, D, KB.dot(sub(p, E), D))), n) for p, n in zip(geos[-1].P, geos[-1].N)) < 0:
                q = geos[-1]
                q.T, q.N = [t[::-1] for t in q.T], [tuple(-c for c in x) for x in q.N]
    # art: bound cloth between two silver rims, a crescent with a small stone
    lum = F.noise(sh.size, 7, 71, 24)
    sh.rgb.paste(TA.ramp(lum, [(0, (60, 62, 80)), (128, (150, 154, 176)), (255, (236, 240, 255))]), (0, 0))
    folds = [([(-1, y), (15, y + 3.4)], .22) for y in (-2.6, -.9, .8, 2.5, 4.2, 5.9, 7.6, 9.3, 11)]
    sh.etch(sh.strokes(folds), .75)
    sh.rgb = ImageChops.multiply(sh.rgb, sh.strokes([(p_, 1.3) for p_, _ in folds]).filter(ImageFilter.GaussianBlur(9)).point([int(255 - i * .45) for i in range(256)]).convert('RGB'))
    full = sh.mask([(-1, 2.2), (15, 2.2), (15, 8.8), (-1, 8.8)])
    sh.clear(full, .24)
    for y0, y1 in ((-.2, 2.2), (8.8, 11.2)):
        sh.metal(sh.mask([(-1, y0), (15, y0), (15, y1), (-1, y1)]), H.STEEL, .7, 1.2, 140, 12, True, 73)
        sh.sheen(sh.mask([(-1, y0), (15, y0), (15, y1), (-1, y1)]), 80, 1.2, .5, 74)
        ym = (max(0, y0) + min(11, y1)) / 2
        sh.etch(sh.strokes([([(x + .1, ym - .45), (x + .75, ym + .45), (x + 1.4, ym - .45)], .20) for x in [i * 1.4 for i in range(10)]]), .75)
    sh.metal(sh.mask(F.moon(7, 5.5, 2.5, 96, 1.15)), H.STEEL, .3, 1.0, 190, 7, True, 75)
    sh.metal(sh.mask([(7 + .95 * math.cos(a * .2094), 5.8 + 1.15 * math.sin(a * .2094)) for a in range(30)]), H.GOLD, .2, 1, 172, 6, True, 77)
    gem = sh.mask([(7 + .62 * math.cos(a * .2094), 5.8 + .82 * math.sin(a * .2094)) for a in range(30)])
    sh.put(gem, (22, 26, 60))
    sh.clear(gem, .16)
    return [(KB.join(*geos), sh.image())]


def _ears(g, fur):
    """(Geo, image): the ears' own picture is not in the pack: fur outside, a paler hollow inside"""
    from PIL import Image, ImageDraw, ImageFilter
    import forge as F
    g = g.copy()
    g.UV = [(u * 4, v * 4) for u, v in g.UV]
    im = fur.convert('RGB').crop((600, 300, 856, 556))
    hollow = Image.new('L', im.size, 0)
    ImageDraw.Draw(hollow).polygon([(20, 158), (44, 142), (72, 150), (84, 178), (80, 214), (52, 216), (28, 204), (14, 182)], fill=255)
    hollow = hollow.filter(ImageFilter.GaussianBlur(7))
    inn = __import__('texatlas').ramp(F.noise(im.size, 3.0, 81, 26), [(0, (26, 20, 34)), (128, (92, 74, 98)), (255, (158, 132, 152))])
    im.paste(inn, (0, 0), hollow)
    return g, im.convert('RGBA')


def rider(data, w):
    """(new Nightsaber Rider, {texture path: (image, mask)}, info); w: H._warrior after H.guard"""
    import texatlas as TA
    b = KB.Base(data)
    parts = _cat_parts()
    pics = _colours()
    parts['ears'], ear = _ears(parts['ears'], pics['fur'])
    got, J = _place_cat(b, parts)
    wrap, wart = _wraps(got['cat'], J)[0]
    A = TA.Atlas(1024, 1024)
    A.add(parts['cat'], pics['fur'], 1.0)
    A.add(parts['fur'], pics['fur'], 1.0)
    A.add(parts['eyes'], pics['eye'], 1.5)
    A.add(parts['ears'], ear, .8)
    A.add(parts['armour'], pics['armour'], .80)
    A.add(parts['pad'], pics['pad'], .50)
    A.add(wrap, wart, .62)
    sheet, mask = A.build()
    b = KB.Base(data)
    got, J = _place_cat(b, parts)                               # once more: the atlas has cut the parts along its pieces
    body, JR, M, gear, B = _seat(b, w)
    b.keep = [2]
    tc = b.texture('', 1)
    ta, tb, tm = b.texture(H.TEX % 'WarriorA'), b.texture(H.TEX % 'WarriorB'), b.texture(H.TEX % 'RiderMount')
    team = lambda t: b.material((0, 0x10, tc), (2, 0x10, t))
    ma, mb, mm = team(ta), team(tb), team(tm)
    fur = b.material((0, 0x10, tm))
    b.add(KB.join(got['cat'], got['ears']), fur, 0)
    b.add(got['eyes'], b.material((0, 0x11, tm)), 0)
    b.add(got['fur'], b.material((1, 0x10, tm)), 0)
    b.add(KB.join(got['armour'], got['pad'], wrap), mm, 0)
    b.add(KB.join(body['body'], body['face']), ma, 0)
    b.add(body['eyes'], b.material((0, 0x11, ta)), 0)
    b.add(body['hair'], b.material((1, 0x10, tb)), 0)
    b.add(KB.join(gear['tiara'], *w.barding.values()), mb, 0)
    b.add(gear['sword'], mb, 0)
    b.add(gear['shield'], mb, 0)
    info = []
    global _last
    _last = (b, got, J, body, JR, A.density)
    return b.write(info=info), {H.TEX % 'RiderMount': (TA.bleed(sheet, mask), mask)}, info


_last = None
