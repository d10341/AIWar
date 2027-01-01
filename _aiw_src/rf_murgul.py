"""The Mur'guls of the Naga: the small slave race of the deep on the skeletons of the game's own Mur'guls, built of the parts of the
Reforged Naga lord, whose kin they are. The trunk bows over the legs and ends in a round rump, the big head hangs low before it
with the lord's face (his mask of horn, a part of its own) and the bulging eyes of a fish, the arms are thin, his hands serve
once more as webbed feet, and his fins are low spines.

slave(), reaver() -> rf_kit.Body"""
import math
import os
import random

import kitbash as KB
import rf_gear as G
import rf_kit as K
import rf_naga as N
import texatlas as TA

add, sub, mix, F_step = N.add, N.sub, N.mix, N.F_step
CREEPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref_124', 'Units', 'Creeps')
LORD = N.LORD + r'\Naga lord - no hero glow\naga lordnoglow.mdx'
# places of the stock skeleton: trunk: rump, back, neck; arm: shoulder, elbow, wrist, finger tip; leg: hip, knee, ankle;
# and how large the parts of the lord become on it: head, arm, thigh and shin, foot, hand, belly and chest
HOW = {'slave': dict(file='MurgulSlave', trunk=((-20, 0, 41), (-6, 0, 51.5), (11, 0, 58)), head=(20.5, 0, 52.5), arm=((9, 13, 60), (12, 18.5, 38), (27, 17.5, 36.5), (44, 18, 27)),
                     leg=((-20, 7, 36), (6.5, 9, 29), (-8, 8, 7)), skull=1.14, arms=.36, legs=(.50, .38), foot=.72, palm=.55, girth=(.55, .47)),
       'reaver': dict(file='MurgulReaver', trunk=((-19, 0, 38), (-5, 0, 47.5), (11, 0, 53)), head=(17.5, 0, 47.5), arm=((8, 13, 55), (10, 18, 34), (25, 17, 33), (42, 17.5, 24)),
                      leg=((-19, 7, 33), (5, 9, 27), (-8, 8, 7)), skull=1.08, arms=.37, legs=(.50, .38), foot=.70, palm=.57, girth=(.57, .49))}
TAIL = [(2.4, 0, 105.3), (5.0, 0, 88.1), (7.6, 0, 70.8), (9.3, 0, 53.4), (6.7, 0, 36.3)]
FINS = ((2, .30, 78), (3, .27, 42), (4, .27, 18), (5, .24, 0))          # (ray of the lord's back fin, its size, how far it lies back)


def places(b, m, how, key):
    """where the parts of the lord (model m) go: (segments and bones of the trunk, [(side, segments and bones of a leg)],
    {side: (matrix and bone of the foot, of the hand)})"""
    n = b.k.node
    at = lambda x: m.byname[x]['pivot']
    T0, T1, T2 = how['trunk']
    P0, C0, N0, H0 = [at(x) for x in ('pelvis_bind_jnt', 'bone_chest', 'neck_bind_jnt', 'bone_head')]
    waist = n('Spine') if key == 'reaver' else n('Ass')
    g0, g1 = how['girth']
    chest = KB.limb(C0, N0, T1, T2, g1)
    skull = KB.shift(H0, how['head'], how['skull'], KB.axis_rot((0, 1, 0), 12))
    seg = {None: KB.limb(P0, C0, T0, T1, g0), 'bone_chest': chest, 'neck_bind_jnt': KB.limb(N0, H0, T2, how['head'], .70), 'bone_head': skull}
    bind = {None: {waist: 1.0}, 'bone_chest': {n('chest'): 1.0}, 'neck_bind_jnt': {n('chest'): .5, n('Head'): .5}, 'bone_head': {n('Head'): 1.0},
            'jaw_bind_jnt': {n('Mouth01'): 1.0}, 'pelvis_bind_jnt': {n('Mesh04'): 1.0}}
    # the fins of the lord become low spines
    small = lambda M_, x, s, a=0.0: KB.mul(M_, KB.shift(at(x), at(x), s, KB.axis_rot((0, 1, 0), -a)))
    for i, s, a in FINS:
        seg['M_fin_%02d_bind_jnt' % i] = small(chest, 'M_fin_%02d_bind_jnt' % i, s, a)
    for c in 'LR':
        for i, s in ((1, .36), (2, .40), (3, .46), (4, .5)):
            seg['%s_ear_%02d_bind_jnt' % (c, i)] = small(skull, '%s_ear_%02d_bind_jnt' % (c, i), s)
    # no tail: the rump closes over the first joints of it
    end = [T0, add(T0, (-5.0, 0, -2.6)), add(T0, (-9.0, 0, -5.4)), add(T0, (-11.4, 0, -8.2)), add(T0, (-12.2, 0, -10.0))]
    for i, w in enumerate((.50, .37, .20, .04)):
        seg['tail_%d_bind_jnt' % i] = KB.limb(TAIL[i], TAIL[i + 1], end[i], end[i + 1], w)
        bind['tail_%d_bind_jnt' % i] = {n('Mesh04'): 1.0}
    for i in range(4, 14):
        seg['tail_%d_bind_jnt' % i] = KB.shift(m.byname['tail_%d_bind_jnt' % i]['pivot'], end[4], .01)
        bind['tail_%d_bind_jnt' % i] = {n('Mesh04'): 1.0}
    bones = {1: ('ShoulderL', 'Wrist2', 'Hand2', 'leg2', 'Shin2', 'Foot2'), -1: ('ShoulderR', 'Wrist1', 'Hand1', 'leg1' if key == 'slave' else 'Mesh04', 'Shin1', 'Foot1')}
    limbs, feet = [], {}
    for s, c in ((1, 'L'), (-1, 'R')):
        side = lambda p: (p[0], p[1] * s, p[2])
        hand = 'bone_hand_left' if s > 0 else 'bone_hand_right'
        A1, A2, A3 = at(c + '_upr_arm_bind_jnt'), at(c + '_lwr_arm_bind_jnt'), at(hand)
        F0 = at(c + '_mid_finger_03_bind_jnt')
        S1, S2, S3, S4 = [side(p) for p in how['arm']]
        seg.update({c + '_shoulder_bind_jnt': KB.limb(at(c + '_shoulder_bind_jnt'), A1, mix(T1, T2, .8), S1, g1 * .94),
                    c + '_upr_arm_bind_jnt': KB.limb(A1, A2, S1, S2, how['arms']), c + '_lwr_arm_bind_jnt': KB.limb(A2, A3, S2, S3, how['arms'] * .98), hand: KB.limb(A3, F0, S3, S4, how['palm'])})
        sh, el, wr, th, kn, an = [n(x) for x in bones[s]]
        bind.update({c + '_upr_arm_bind_jnt': {sh: 1.0}, c + '_lwr_arm_bind_jnt': {el: 1.0}, hand: {wr: 1.0}, c + '_shoulder_bind_jnt': {n('chest'): 1.0}})
        L1, L2, L3 = [side(p) for p in how['leg']]
        fs = KB.frame(sub(F0, A3), (0.0, -.79 * s, -.6))
        fd = KB.frame((1.0, .24 * s, -.10), (0.0, 0.0, -1.0))
        foot = KB.shift(A3, add(L3, (2.5, 0, 0)), how['foot'], KB.fit_frames(fs, fd))
        ls = {None: KB.limb(A1, A2, L1, L2, how['legs'][0]), c + '_lwr_arm_bind_jnt': KB.limb(A2, A3, L2, L3, how['legs'][1]), hand: foot}
        limbs.append((c, ls, {None: {th: 1.0}, c + '_lwr_arm_bind_jnt': {kn: 1.0}, hand: {an: 1.0}}))
        feet[c] = (foot, {an: 1.0}, seg[hand], {wr: 1.0})
    return seg, bind, limbs, feet


def murgul(key, name, change, tris=5200, cap=512):
    """the bare body; the Body keeps what the rest needs: trunk, legs (meshes), seg, bind (places), shown (the old mesh whose
    coming and going the new ones share), face0, extra (parts of the lord not placed yet)"""
    import rf_lod
    how = HOW[key]
    hd = K.HD(LORD, N.LORD)
    b = K.Body(hd, N.IMP, name, open(os.path.join(CREEPS, how['file'], how['file'] + '.mdx'), 'rb').read())
    m = hd.m
    seg, bind, limbs, feet = places(b, m, how, key)
    names = {v['id']: x for x, v in m.byname.items()}
    arm = lambda c: {i for i, x in names.items() if x.startswith((c + '_upr_arm', c + '_lwr_arm', c + '_tmb', c + '_ind_', c + '_mid_')) or x == ('bone_hand_left' if c == 'L' else 'bone_hand_right')}
    share = lambda g, bones, t: sum(sum(w for i, w in g.W[j].items() if i in bones) for j in t) / 3.0
    beard = {i for i, x in names.items() if '_bearded_' in x}
    tail = {i for i, x in names.items() if x.startswith('tail_') and int(x.split('_')[1]) > 4}
    skin_, fins = sorted(hd.parts[:2], key=lambda p: -len(p.geo.T))
    b.face0, b.extra = hd.always(5)[0].geo, {p.i: p.geo for p in hd.always(7, 8)}
    hd.leave(*list(hd.apart))                                       # the High Warlord's claw, belt and shells
    hide.skin = skin_.geo
    big = KB.pick(skin_.geo, lambda c, t: share(skin_.geo, beard, t) < .35 and share(skin_.geo, tail, t) < .5)
    thin = KB.pick(fins.geo, lambda c, t: share(fins.geo, tail, t) < .5)
    shown = 1 if key == 'reaver' else 0
    def put(p, g, s, w, tag='hide', **kw):
        g = KB.place(m, g, s, w)
        g.geoa = shown
        return b.wear(p, tag, geo=g, cap=cap, change=change, cut=True, **kw)
    b.trunk = put(skin_, rf_lod.lighter(big, int(tris * .64)), seg, bind)
    put(fins, thin, seg, bind)
    for c, ls, lb in limbs:
        g = KB.place(m, rf_lod.lighter(KB.pick(big, lambda q, t: share(big, arm(c), t) > .50), int(tris * .15)), ls, lb)
        L1, L2, _ = [(p[0], p[1] * (1 if c == 'L' else -1), p[2]) for p in how['leg']]
        d, l = KB.unit(sub(L2, L1)), G.length(sub(L2, L1))
        for i, p in enumerate(g.P):                                 # the thigh closes like a ball inside the rump
            x = KB.dot(sub(p, L1), d) / l
            if x < .30:
                k = math.sqrt(max(0.0, 1 - ((.30 - max(-.18, x)) / .48) ** 2))
                o = add(L1, d, max(-.18, x) * l)
                g.P[i] = add(o, sub(p, add(L1, d, x * l)), k)
        g.geoa = shown
        b.legs = getattr(b, 'legs', []) + [b.wear(skin_, 'hide', geo=g, cap=cap, change=change, cut=True)]
    b.shown, b.feet, b.seg, b.bind, b.m = shown, feet, seg, bind, m
    return b, how


def _on(g, i):
    g.geoa = i
    return g


def faced(b, ramp, look, size=(256, 256)):
    """the face of the lord, which is a part of its own"""
    g, A = b.face0, TA.Atlas(*size)
    g.pattern = look.pop('pattern')
    A.add(g, K.bake([g], ramp, 512, 3, **look)[0])
    sheet, used = A.build()
    b.material('face', TA.bleed(sheet, used))
    g = KB.place(b.m, g, b.seg, b.bind)
    b.add(g, 'face', K.TWO_SIDED, geoa=b.shown)
    return g


def toes(b, m, c):
    """the joints of the three digits of a hand of the Naga lord: [[base, .. tip], ..]"""
    at = lambda x: m.byname[x]['pivot']
    out = []
    for d in ('tmb', 'ind_finger', 'mid_finger'):
        p = [at('%s_%s_%02d_bind_jnt' % (c, d, i)) for i in (1, 2, 3)]
        p.append(add(p[2], sub(p[2], p[1]), 1.6 if d != 'tmb' else 1.0))
        out.append(p)
    return out


def webs(b, s):
    """skin between the digits of hands and feet"""
    for c in 'LR':
        foot, W1, hand, W2 = b.feet[c]
        for M_, W in ((foot, W1), (hand, W2)):
            D = [[KB.apply(M_, p) for p in line] for line in toes(b, b.m, c)]
            for p, q in ((D[0], D[1]), (D[1], D[2])):
                P, Q = G.F.even(G.F.curve(p, 9), 9)[:9], G.F.even(G.F.curve(q, 9), 9)[:9]
                rows = []
                for i in range(7):
                    f = i / 6.0
                    row = []
                    for j in range(7):
                        x = j / 6.0
                        k = f * 8 * (1 - .30 * math.sin(math.pi * x) * f)       # the free edge hangs back between the toes
                        i0 = min(7, int(k)); u = k - i0
                        row.append(mix(mix(P[i0], P[i0 + 1], u), mix(Q[i0], Q[i0 + 1], u), x))
                    rows.append(row)
                s.sheet(rows, 'web', W=W)


def goggle(b, face, stops, r, at=(35.0, 9.4, 177.0), way=(.62, .78, .22), lid='lid', slit=.3, out=.35):
    """the bulging eyes of a fish, and the lids round them. at, way: on the face of the Naga lord"""
    M_ = b.seg['bone_head']
    H = {b.k.node('Head'): 1.0}
    balls, s = [], G.Shop(H, {'lid': (b.lids, 1.2, .14, None)})
    for q in (1, -1):
        o, d = KB.apply(M_, (at[0], at[1] * q, at[2])), KB.unit(KB.turn(M_, (way[0], way[1] * q, way[2])))
        deep = N._first(face, add(o, d, 16.0), tuple(-x for x in d), 32.0)
        c = add(o, d, (16.0 - deep if deep is not None else 0.0) - r * (1 - out))
        u = KB.unit(KB.cross(d, (0, 0, 1)))
        v = KB.cross(u, d)
        rows, uvs = [], []
        for i in range(7):
            a = math.radians(100) * i / 6.0
            rows.append([add(add(add(c, d, r * math.cos(a)), u, r * math.sin(a) * math.cos(t)), v, r * math.sin(a) * math.sin(t)) for t in [2 * math.pi * j / 14 for j in range(15)]])
            uvs.append([(.5 + .5 * math.sin(a) * math.cos(t), .5 - .5 * math.sin(a) * math.sin(t)) for t in [2 * math.pi * j / 14 for j in range(15)]])
        balls.append(G.outward(G.F.loft(rows, uvs, H, False, 70)))
        s.ring(add(c, d, r * .30), d, r * .97, r * .24, 'lid', 16, 6, W=H)
        # the upper lid, half closed
        rows = []
        for i in range(5):
            a = math.radians(20 + 50 * i / 4.0)
            rows.append([add(add(add(c, d, r * 1.07 * math.cos(a) * math.cos(t)), u, r * 1.07 * math.sin(t)), v, r * 1.07 * math.sin(a) * math.cos(t)) for t in [math.radians(-80 + 160 * j / 8.0) for j in range(9)]])
        s.sheet(rows, 'lid', W=H)
    b.material('eyes', N._eyeball(stops, (64, 64), slit=slit))
    b.add(KB.join(*balls), 'eyes', 1, geoa=b.shown)
    g, pic = s.done((64, 64), 4)
    b.material('lids', *pic)
    b.add(g, 'lids', K.TWO_SIDED, geoa=b.shown)


MINT = [(0, (8, 40, 50)), (40, (24, 92, 100)), (90, (70, 154, 146)), (140, (134, 200, 174)), (195, (206, 236, 204)), (255, (252, 255, 240))]
CREAM = [(0, (36, 40, 44)), (60, (104, 112, 98)), (120, (186, 190, 154)), (180, (232, 232, 196)), (255, (255, 255, 242))]
FINNY = [(0, (22, 10, 46)), (60, (74, 40, 112)), (118, (142, 84, 168)), (176, (206, 150, 210)), (255, (252, 228, 250))]
NIGHT = [(0, (8, 6, 30)), (40, (32, 28, 92)), (90, (66, 64, 152)), (140, (106, 114, 198)), (195, (160, 180, 230)), (255, (232, 242, 255))]
LILAC = [(0, (18, 10, 36)), (60, (66, 46, 96)), (120, (126, 102, 156)), (180, (184, 166, 206)), (255, (244, 236, 252))]
SHELL = [(0, (12, 8, 34)), (56, (46, 34, 92)), (112, (92, 74, 142)), (168, (152, 136, 190)), (255, (240, 234, 250))]
THORN = [(0, (10, 10, 40)), (60, (44, 48, 118)), (118, (92, 108, 180)), (176, (156, 178, 226)), (255, (240, 248, 255))]
FISHEYE = [(0, (6, 14, 10)), (90, (96, 128, 20)), (160, (206, 222, 60)), (210, (246, 250, 150)), (255, (255, 255, 236))]
GHOSTEYE = [(0, (0, 20, 10)), (90, (10, 130, 40)), (160, (90, 236, 70)), (210, (200, 255, 150)), (255, (246, 255, 230))]


def covered(g, size):
    """where a mesh lies on its picture"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('L', size, 0)
    d = ImageDraw.Draw(im)
    for t in g.T:
        uv = [g.UV[i] for i in t]
        fu, fv = min(u for u, _ in uv) // 1, min(v for _, v in uv) // 1
        d.polygon([((u - fu) * size[0], (v - fv) * size[1]) for u, v in uv], fill=255, outline=255)
    return im.filter(ImageFilter.MaxFilter(3))


def _belly(p, n):
    """the soft front of an upright Naga"""
    x, y, z = p
    if z > 186 or abs(y) > 30:
        return 0.0
    return F_step(.10, .55, n[0]) * F_step(30, 20, abs(y)) * F_step(-8, 2, x)


def hide(back, belly, fin, level=(3, 90)):
    """the hide of the lord in new colours, out of the light and dark of its picture"""
    def change(im):
        skin_ = hide.skin
        out = K.dye(im, fin, hue=(0, 359), sat=(40, 255), soft=20)
        new = K.coat([skin_], [(back, None), (belly, _belly)], level=level, detail=1.25)(im)
        a = im.getchannel('A')
        out.paste(new, (0, 0), covered(skin_, im.size))
        out.putalpha(a)
        return out
    return change


def _rim(p):
    return F_step(11.0, 16.0, abs(p[1])) * .8 + F_step(33.0, 25.5, p[0]) * .9 + F_step(182.0, 190.0, p[2]) * .5


def spotted(u, v, p):
    """the look of a slave's face: a dark hollow under the brow, rings on the skin"""
    import vd_clay
    y, z = abs(p[1]), p[2]
    d = vd_clay.noise(p[0] * .42, p[1] * .42, z * .42)
    ring = math.exp(-((d - .62) / .045) ** 2)
    return -.50 * min(1.0, _rim(p)) - .30 * ring + .12 * F_step(.66, .8, d) - .30 * math.exp(-((y - 8.4) / 4.6) ** 2 - ((z - 176.5) / 3.4) ** 2) - .25 * math.exp(-((y - 2.4) / 1.1) ** 2 - ((z - 170.5) / 1.2) ** 2)


def girth(geos, c, axis, wide=1.6, most=24.0, share=.9):
    """how thick what goes through c along `axis` is there"""
    d, r = KB.unit(axis), []
    for g in geos:
        for t in g.T:
            for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                p, q = sub(g.P[i], c), sub(g.P[j], c)
                x, y = KB.dot(p, d), KB.dot(q, d)
                if x * y <= 0 and x != y:
                    m = mix(p, q, x / (x - y))
                    l = G.length(m)
                    if l < most:
                        r.append(l)
    r.sort()
    return r[int(len(r) * share)] if r else most / 2


def wrapped(b, lo, hi, kind, rows=9, cols=15, spread=104, off=1.1, hem=3.0, seed=1, name='cloth', size=128):
    """cloth in his master's colour over the rump: lo, hi: its ends on the axis of the trunk"""
    trunk, rnd = b.trunk, random.Random(seed)
    d = KB.unit(sub(hi, lo))
    o = KB.cross((0, 1, 0), d)
    o = o if o[2] > 0 else tuple(-x for x in o)
    rag = [rnd.uniform(-1, 1) * hem for _ in range(cols)]
    out = []
    for i in range(rows):
        f = i / (rows - 1.0)
        row = []
        for j in range(cols):
            a = math.radians(-spread + 2 * spread * j / (cols - 1.0))
            c = add(mix(lo, hi, f), d, rag[j] * (1 - f) ** 2)
            w = tuple(y * math.cos(a) for y in o)
            w = (w[0], w[1] + math.sin(a), w[2])
            row.append(N._skin_at(trunk, c, w, off + (.5 + .7 * (1 - f)) * (1 + math.sin(j * 2.1 + i * .7)) * .6, 24.0))
        out.append(row)
    for _ in range(2):                                              # the folds of the skin below it do not show through
        out = [[mix(p, tuple(sum(q[k] for q in (out[max(0, i - 1)][j], out[min(rows - 1, i + 1)][j], r[max(0, j - 1)], r[min(cols - 1, j + 1)])) / 4 for k in range(3)), .35) for j, p in enumerate(r)] for i, r in enumerate(out)]
    c = G.Shop(K.carried(trunk), {'cloth': (K.CLOTH, 1.3, .10, None)})
    c.sheet(out, 'cloth')
    g, _ = c.done((size, size))
    b.material(name, *K.cloth([g], size, form=1.4))
    b.add(g, name, K.TWO_SIDED, geoa=b.shown)
    return out


def slave():
    b, how = murgul('slave', 'MurgulSlave', hide(MINT, CREAM, FINNY))
    n = b.k.node
    b.lids = MINT
    f = faced(b, MINT, dict(form=1.6, pattern=spotted, level=.58, grain=.10, tile=1.1))
    goggle(b, f, FISHEYE, 5.2)
    s = G.Shop({}, {'web': (FINNY, 1.0, .10, G.rays(5, .2))})
    webs(b, s)
    g, pic = s.done((128, 128), 4)
    b.material('web', *pic); b.add(g, 'web', K.TWO_SIDED, geoa=b.shown)
    T0, T1, T2 = how['trunk']
    hem = wrapped(b, add(T0, (-9, 0, -4)), mix(T0, T1, .95), 'cloth')
    # irons on neck, wrists and ankles, with what is left of their chains; the strap that holds the cloth
    S1, S2, S3, S4 = how['arm']
    L1, L2, L3 = how['leg']
    s = G.Shop({n('chest'): 1.0})
    line = hem[-1]
    for _ in range(6):
        line = [line[0]] + [mix(q, mix(p, r_, .5), .5) for p, q, r_ in zip(line, line[1:], line[2:])] + [line[-1]]
    s.rod(line, 1.5, 'leather', 7, 28, W=K.carried(b.trunk))
    c, d = add(mix(T2, how['head'], .30), (0, 0, -1.5)), sub(how['head'], mix(T1, T2, .2))
    r = 11.0
    s.ring(c, d, r + 1.0, 1.9, 'iron', 20, 6, W={n('chest'): .7, n('Head'): .3}, high=1.5)
    low = add(c, (3.0, 0, -r - 1.5))
    s.chain(low, add(low, (2, 2, -15)), 5.6, .85, 'iron', W={n('chest'): 1.0})
    for q, arm_, leg_ in ((1, 'Wrist2', 'Shin2'), (-1, 'Wrist1', 'Shin1')):
        y = lambda p: (p[0], p[1] * q, p[2])
        p, d = mix(y(S2), y(S3), .72), sub(y(S3), y(S2))
        r = girth([b.trunk], p, d, most=7.0, share=.6)
        s.ring(p, d, r + .6, 1.5, 'iron', 14, 6, W={n(arm_): 1.0}, high=1.6)
        s.chain(add(p, (0, 0, -r - .8)), add(p, (-2, 2 * q, -r - (15 if q > 0 else 10))), 5.0, .75, 'iron', W={n(arm_): 1.0})
        p, d = mix(y(L2), y(L3), .50), sub(y(L3), y(L2))
        r = girth(b.legs, p, d, most=7.5, share=.6)
        s.ring(p, d, r + .6, 1.5, 'iron', 14, 6, W={n(leg_): 1.0}, high=1.6)
    # his pick
    R = {n('Hand1'): 1.0}
    grip = (39, -17.5, 27.5)
    w = KB.unit((-.10, -.62, .78))
    u = KB.unit(KB.cross(KB.cross(w, (1, 0, 0)), w))
    X = lambda a_, c_: add(add(grip, w, c_), u, a_)
    s.rod([X(0, -17), X(.4, 6), X(0, 34)], 1.7, 'wood', 8, 6, W=R)
    s.rod([X(-17, 25), X(-9, 32), X(0, 34.5), X(9, 32), X(18, 24)], lambda f: 3.1 * math.sin(math.pi * min(1, max(0, f))) ** .55 + .15, 'iron', 8, 14, W=R, wide=.75)
    s.ring(X(0, 33), w, 2.7, 1.2, 'iron', 10, 6, W=R)
    f, pic = s.done((256, 256), 5)
    b.material('irons', *pic)
    b.add(f, 'irons', geoa=0)
    # what he carries: a net of gold on the back; the ribs of a wreck on his shoulder
    s = G.Shop({n('chest'): 1.0})
    rnd = random.Random(3)
    c0 = add(N._skin_at(b.trunk, mix(T0, T1, .8), (-.35, 0, .94), 0.0, 30.0), (0, 0, 8.0))
    s.ball(c0, 13.0, 'leather', 14, 9, axis=(.35, 0, 1), tall=.92)
    s.ring(add(c0, (3.0, 0, 9.0)), (.35, 0, 1), 8.8, 1.6, 'leather', 16, 6)
    for i in range(17):
        a_, r_ = rnd.uniform(0, 6.283), 8.0 * math.sqrt(rnd.random())
        p = (c0[0] + 3.8 + r_ * math.cos(a_), r_ * math.sin(a_), c0[2] + 12.2 - r_ * .18 - r_ * math.cos(a_) * .34)
        s.rod([p, add(p, KB.unit((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), 1)), 1.6)], 3.0, 'gold', 8, 1)
    f, pic = s.done((128, 128), 5)
    b.material('gold', *pic)
    b.add(f, 'gold', geoa=1)
    s = G.Shop({n('ShoulderL'): 1.0})
    a_, z = (-26, 36, 57), (44, 14, 80)
    d = KB.unit(sub(z, a_))
    o = KB.unit(KB.cross(d, (0, 0, 1)))
    v = KB.cross(o, d)
    for x, y, r_, f0, f1 in ((0, 0, 4.6, 0, 1), (5.2, -5.0, 3.9, .05, .94), (-5.0, -4.8, 4.1, .09, 1.05), (.8, 6.4, 3.4, -.05, .9)):
        q = [add(add(mix(a_, z, f0 + (f1 - f0) * t_), o, x + math.sin(4 * t_ + x)), v, y + math.cos(3 * t_ + y)) for t_ in (0, .33, .66, 1)]
        s.rod(q, lambda f: r_ * (1.05 - .12 * f), 'wood', 9, 8)
    for t_ in (.24, .72):
        s.ring(mix(a_, z, t_), d, 10.4, 1.2, 'leather', 16, 6, ref=o, oval=1.0)
    f, pic = s.done((128, 128), 5)
    b.material('wood', *pic)
    b.add(f, 'wood', geoa=3)
    return b


def reaver():
    b, how = murgul('reaver', 'MurgulReaver', hide(NIGHT, LILAC, FINNY))
    n = b.k.node
    b.lids = NIGHT
    f = faced(b, K.BONE, dict(form=1.9, pattern=N._horned, level=.56, grain=.12, tile=1.1))
    goggle(b, f, GHOSTEYE, 4.4)
    s = G.Shop({}, {'web': (FINNY, 1.0, .10, G.rays(5, .2))})
    webs(b, s)
    g, pic = s.done((128, 128), 4)
    b.material('web', *pic); b.add(g, 'web', K.TWO_SIDED, geoa=b.shown)
    T0, T1, T2 = how['trunk']
    wrapped(b, add(T0, (-9, 0, -4)), mix(T0, T1, .8), 'cloth', hem=2.0, seed=4)
    # bones of what he killed: a carapace with thorns over the back, a spiked shell on the left shoulder
    parts = N._pieces(b.extra[8])
    plate, c0 = parts[0], (14.0, 0.0, 184.0)
    top = N._skin_at(b.trunk, mix(T1, T2, .30), (-.30, 0, .95), 0.0, 30.0)
    F = KB.shift(c0, add(top, (-1.0, 0, -3.2)), 1.02, KB.fit_frames(KB.frame((1, 0, 0), (0, 0, 1)), KB.frame((.93, 0, .36), (-.36, 0, .93))))
    plate = KB.moved(plate, F)
    plate.W = [{n('chest'): 1.0} for _ in plate.P]
    looks = [(plate, K.BONE, 1.0, dict(form=1.8, grain=.16, level=.48, pattern=lambda u, v, p: N._grown(u, v, tuple(x * 2 for x in p))))]
    for i, g in enumerate(N._pieces(b.extra[7])):
        g = KB.place(b.m, g, b.seg, b.bind)
        looks.append((g, K.BONE if i else SHELL, .4 if i else .9, dict(form=1.4, fine=256, level=.50)))
    N._painted(b, 'bones', looks, (512, 256))
    # his blade is a smaller one of the guard's glaives on a short grip
    rg = K.HD(N.GUARD % ('Purple-Green', 'PurpleGreen'))
    p, q, d = N._axis(rg, 5)
    w = KB.unit((-64, 47, 6))
    grip = (37.5, -17.5, 26.5)
    M_ = KB.shift(add(q, d, -6), add(grip, w, 7), .66, KB.fit_frames(KB.frame(d, (0, 0, 1)), KB.frame(w, (0, 0, -1))))
    B = n('Blade')
    b.wear(rg.part(9), 'blade', geo=_on(KB.place(rg.m, rg.part(9).geo, {None: M_}, {None: {B: 1.0}}), b.shown), cap=256, hd=rg)
    s = G.Shop({B: 1.0}, {'leather': (K.LEATHER, .9, .12, G.folds(6)), 'thorn': (THORN, 1.0, .10, G.rings(7, .10))})
    s.rod([add(grip, w, -13), add(grip, w, 10)], lambda f: 1.9 + .5 * math.sin(math.pi * f), 'leather', 9, 5)
    s.ball(add(grip, w, -15), 3.0, 'gold', 10, 6)
    s.ring(add(grip, w, 9.5), w, 2.8, 1.1, 'gold', 12, 6)
    C = {n('chest'): 1.0}
    for f_, y, l, r, back in ((-.35, 0, 24, 2.3, .55), (.02, 0, 30, 2.7, .42), (.42, 0, 27, 2.6, .25), (-.15, 52, 21, 2.0, .5), (-.15, -52, 21, 2.0, .5), (.25, 44, 24, 2.2, .35), (.25, -44, 24, 2.2, .35), (-.5, 38, 16, 1.7, .6), (-.5, -38, 16, 1.7, .6)):
        o = mix(T0, T2, .5 + .5 * f_)
        a = math.radians(y)
        way = KB.unit((-back, math.sin(a), math.cos(a)))
        root = N._skin_at(b.trunk, o, (-.1, math.sin(a), math.cos(a)), -1.5, 30.0)
        s.spike(root, add(root, way, l), r, 'thorn', 8, bend=(3.0, 0, 1.5), n=7, W=C, power=.9)
    f, pic = s.done((128, 256), 5)
    b.material('grip', *pic)
    b.add(f, 'grip', geoa=b.shown)
    return b
