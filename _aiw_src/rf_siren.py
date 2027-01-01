"""The Naga Siren (user 2027-01-01: "change the siren's model to one like Lady Vashj's, three tails are the privilege of the queen").

She is of Lady Vashj's kin: the body of Zarjira Re-Reforged by InsaneMonster and Ardenaso (free to use with credit) with its face,
four arms and ONE tail, painted by rf_vashj in violet and lilac. What tells her from the matron: no living snakes but the crest of
fins between horns she had before (from Varendis' empress), two fans of the same fins behind her shoulders, less gold (no tiara, no
collar, no plates on shoulders and tail), and no bow: she is a witch, and holds a short sceptre of coral with a shining pearl at its
front end, in the hand that is closed round one.

siren(folder) -> rf_kit.Body"""
import math

import hb_moves
import kitbash as KB
import mdxdown as M
import rf_gear as G
import rf_kit as K
import rf_lod
import rf_shot as S
import rf_vashj as V
import texatlas as TA
from pnmesh import add, mix, sub

LILAC = [(0, (28, 18, 52)), (70, (88, 74, 132)), (128, (154, 140, 194)), (185, (210, 200, 232)), (255, (250, 246, 255))]
VIOLET = [(0, (10, 8, 34)), (60, (38, 34, 98)), (110, (78, 72, 158)), (165, (142, 138, 210)), (255, (232, 228, 250))]
SCALE = [(0, (8, 6, 28)), (50, (28, 22, 80)), (100, (62, 50, 138)), (150, (108, 90, 184)), (200, (168, 146, 218)), (255, (230, 216, 248))]
ORCHID = [(0, (40, 4, 40)), (70, (138, 20, 112)), (128, (222, 66, 156)), (185, (255, 142, 178)), (255, (255, 226, 214))]
HORN = [(0, (8, 6, 26)), (80, (32, 28, 88)), (165, (70, 62, 146)), (255, (150, 138, 208))]
LOOK = dict(ice=LILAC, deep=VIOLET, scale=SCALE, coal=ORCHID)


def _bones(hd, word):
    return {v['id'] for k, v in hd.m.byname.items() if word in k.lower()}


def _bald(hd, g):
    """her skin without the living snakes and without the strap that holds the matron's plates round the tail"""
    snake = _bones(hd, 'hairsnake')

    def worn(k, q):
        ids = {i for t in q for i in g.T[t]}
        teeth = k and max(g.P[i][2] for i in ids) < 145 and min(g.P[i][0] for i in ids) > 6 and min(g.P[i][2] for i in ids) > 140
        strap = .59 < min(g.UV[i][0] for i in ids) and .67 < min(g.UV[i][1] for i in ids) and max(g.UV[i][1] for i in ids) < .71 and min(g.P[i][2] for i in ids) > 25
        return k == 0 or not strap and not teeth and not any(g.W[i].get(b, 0) > .05 for i in ids for b in snake)
    o = g.copy()
    o.T = [g.T[t] for k, q in enumerate(KB.pieces(g, .02)) if worn(k, q) for t in q]
    return KB.tidy(o)


def _sceptre(own, hd):
    """a stem of coral that ends in a pearl between horns of gold, in the hand that is closed round one. Returns where the pearl is
    and what carries it"""
    n = hd.m.byname['weapon_a_bind_jnt']
    W = {n['id']: 1.0}
    o = n['pivot']
    p = lambda x, y=0.0, z=0.0: (o[0] + x, o[1] + y, o[2] + z)
    own.rod([p(-13, .5, -.4), p(-4, 0, 0), p(8, .3, .3), p(19, -.5, -.2), p(30, 0, 0)], lambda f: 1.20 + .16 * math.cos(2 * math.pi * 5 * f) + .35 * f, 'coral', 8, 20, W=W)
    own.spike(p(-12, .5, -.4), p(-21, .8, -.7), 1.7, 'gold', 8, n=4, W=W)
    for x, y, z in ((-12, .5, -.4), (7.5, .3, .3), (28.5, 0, 0)):
        own.ring(p(x, y, z), (1, 0, 0), 1.7, .66, 'gold', 12, 6, W=W)
    for s in (1, -1):
        own.rod([p(28, 0, 0), p(32, 5.4 * s, 0), p(40, 8.4 * s, 0), p(49, 6.8 * s, 0), p(57, 1.8 * s, 0)], lambda f: 1.9 * (1 - f) ** .6 + .10, 'gold', 7, 14, W=W)
        own.rod([p(28, 0, 0), p(32, 0, 4.4 * s), p(39, 0, 7.0 * s), p(46.5, 0, 5.4 * s)], lambda f: 1.35 * (1 - f) ** .7 + .10, 'coral', 6, 9, W=W)
        own.spike(p(35.5, 7.0 * s, 0), p(31.5, 14.5 * s, 0), 1.1, 'gold', 6, (1.6, 0, 0), 4, W=W)
    return p(39.5), W


def _moves(d):
    """the sequences the game plays, in its order"""
    same = lambda *n: [(q, None, {}) for q in n]
    d = M.edit_tracks(d, V.straight)
    return V._seldom('Stand 2', hb_moves.splice(d, same('Stand 1') + [('Stand 2', None, {'of': 'Cinematic Wave One'})] + same('Walk 1', 'Stand Ready 1')
                     + [(n, None, {'of': 'Attack Spell 1'}) for n in ('Attack 1', 'Spell 1')] + same('Walk Swim 1', 'Stand Swim 1', 'Stand Ready Swim 1')
                     + [(n, None, {'of': 'Attack Spell Swim 1'}) for n in ('Attack Swim 1', 'Spell Swim 1')]
                     + same('Death 1', 'Decay Flesh', 'Decay Bone', 'Death Swim 1')))


# the left fan of the crest in the empress' picture: where its three spines run (pixels of 1024 x 2048, from the root to the tip)
FAN = [[(742, 269), (715, 231), (691, 211), (671, 196)], [(750, 324), (713, 340), (684, 354), (647, 369), (616, 377)], [(759, 337), (740, 372), (706, 411), (669, 446), (640, 467)]]
ROOT = (752.0, 306.0)


def N_():
    import rf_naga
    return rf_naga


def _fans(own, hd, scale=.17, lift=18.0, back=46.0):
    """two fans of fins behind her shoulders, of the skin of her crest: the mesh of the skins (uv: the empress' picture); the spines
    go into `own`"""
    W = {hd.m.byname['bone_chest']['id']: 1.0}
    c, s = math.cos(math.radians(lift)), math.sin(math.radians(lift))
    a, b = math.cos(math.radians(back)), math.sin(math.radians(back))
    out = []
    for side in (1, -1):
        def to(x, y, off=0.0):
            u, v = (ROOT[0] - x) * scale, (ROOT[1] - y) * scale
            u, v = c * u - s * v, s * u + c * v                     # the whole fan turned upwards
            r = math.hypot(u, v)
            return (-6.5 - a * u - .0065 * r * r, side * (4.5 + b * u), 121.0 + v)
        lines = [[G.F.curve([(x, y, 0.0) for x, y in way], 4 * 1)[i] for i in range(5)] for way in FAN]
        for l, r in zip(lines, lines[1:]):
            rows, uvs = [], []
            for p, q in zip(l, r):
                k = [mix(p, q, i / 5.0) for i in range(6)]
                rows.append([to(x, y) for x, y, _ in k])
                uvs.append([(x / 1024.0, y / 2048.0) for x, y, _ in k])
            out.append(G.F.loft(rows, uvs, W, False, 80))
        for way, tip in zip(FAN, ((664, 180), (556, 383), (628, 478))):
            way = [(ROOT[0] - 4, ROOT[1] - 2)] + way + [tip]
            own.rod([to(x, y) for x, y in way], lambda f: 1.55 * (1 - f) ** .7 + .08, 'spine', 5, 6, W=W)
    return N_()._lit(KB.join(*out))                                  # as bright as the crest from both sides


KINDS = {'gold': (V.GOLD, 1.15, .08, None), 'coral': (ORCHID, 1.1, .20, G.rings(16, .14)), 'spine': (HORN, 1.0, .16, G.rings(9, .12))}


def _face(g):
    """her face with what is seen of it: no teeth behind closed lips, no backs of the eyes"""
    out = []
    for k, q in enumerate(KB.pieces(g, .02)):
        ids = {i for t in q for i in g.T[t]}
        o = g.copy()
        if k == 0:
            o.T = [g.T[t] for t in q]
            out.append(rf_lod.lighter(KB.tidy(o), 1450, care=lambda p: 2.5 if p[0] > 8 else 1.0))
        elif max(g.P[i][2] for i in ids) > 147.5 and len(q) > 150:      # an eye
            x = sum(g.P[i][0] for i in ids) / len(ids)
            o.T = [g.T[t] for t in q if sum(g.P[i][0] for i in g.T[t]) / 3 > x - .1]
            out.append(rf_lod.lighter(KB.tidy(o), 70))
    return KB.join(*out)


HEAD = (4.0, 0.0, 145.0)                                          # the joint of her head, and that of the empress
HERS = (3.0, 1.0, 142.0)


def _crest(hd, look=LOOK, size=1.18, shift=(-.6, 0.0, 1.2), lean=-6.0):
    """the crest of the empress on her skull: (spines, skins between them, the painted picture of both)"""
    import rf_naga as N
    q = K.HD(N.QUEEN)
    part = q.part(0)

    def violet(im):
        im = K.dye(im, look['coal'], hue=(2, 48), sat=(140, 255), soft=14)
        return K.dye(im, look['deep'], hue=(150, 215), sat=(20, 255), soft=20)
    pic = K.paint(q, part, size=(1024, 2048), change=violet, colour=1.12, gain=1.12, plain=False)[0]
    skins, rest = N._crest_skin(q, part)
    pieces = KB.pieces(rest, .02)
    spines = rest.copy()
    spines.T = [rest.T[i] for p in pieces if len(p) < 1000 and min(rest.P[j][2] for i in p for j in rest.T[i]) > 146 for i in p]
    spines = KB.tidy(spines)
    bone = hd.m.byname['hd_anim_bind_jnt']['id']
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))

    def to(p, k=size):
        x, y, z = [(p[a] - HERS[a]) * k for a in range(3)]
        x, z = c * x + s * z, -s * x + c * z
        return tuple(HEAD[a] + v + shift[a] for a, v in enumerate((x, y, z)))
    for g in (spines, skins):
        g.P = [to(p) for p in g.P]
        g.N = [tuple((c * n[0] + s * n[2], n[1], -s * n[0] + c * n[2])) for n in g.N]
        g.W = [{bone: 1.0} for _ in g.P]
    return spines, skins, pic


def siren(imp='war3mapImported\\Naga\\'):
    hd = K.HD(V.ZARJIRA)
    b = K.Body(hd, imp, 'Siren')
    p = V.split(hd)
    full = V.coloured(hd, hd.part(0).geo, LOOK)
    l = hd.find(V.MAIN).convert('L')                                # her scalp: grey in the source, where the snakes hide it
    full.paste(V._ramped(l, VIOLET, 20, 150, 10, 110), (0, 0), V._box(full.size, .492, .684, .034, .130, 3))
    f = _face(p['face'])
    f.UV = [(u * 2, v * 4) for u, v in f.UV]
    b.material('face', V.faced(hd, f, LOOK).convert('RGBA').resize((512, 512), K._pil()[0].LANCZOS))
    b.add(f, 'face', geoa=0)
    skin = rf_lod.lighter(_bald(hd, p['body']), 3000)
    p['spines'] = rf_lod.lighter(p['spines'], 260)
    horns, webs, crest = _crest(hd)
    horns = rf_lod.lighter(horns, 860)
    own = G.Shop({0: 1.0}, KINDS)
    at, W = _sceptre(own, hd)
    sail = _fans(own, hd)
    A = TA.Atlas(512, 1024)
    pic = full.convert('RGBA')
    A.add(skin, pic)
    A.add(p['spines'], pic, .8)
    A.add(horns, crest.convert('RGB').convert('RGBA'), .8)
    sheet, used = A.build()
    b.material('body', TA.bleed(sheet, used))
    b.add(KB.join(skin, p['spines'], horns), 'body', geoa=0)
    alpha = hd.find(V.MAIN).getchannel('A')
    pic = full.convert('RGBA')
    pic.putalpha(alpha)
    A = TA.Atlas(256, 256)
    import rf_naga as N
    A.add(p['fins'], pic)
    for g in (sail, webs):
        A.add(g, N._edged(crest), .8)
    sheet, used = A.build()
    b.material('fins', sheet, False, 1, K.TWO_SIDED)
    b.add(KB.join(p['fins'], sail, webs), 'fins', K.TWO_SIDED, 1, 0)
    V.gold(b, hd, without=('tail', 'shoulders', 'collar', 'tiara'), sheet_=(256, 512), share=.76)
    g, pic = own.done((128, 256), 6)
    b.material('arms', *pic)
    b.add(g, 'arms', K.TWO_SIDED, 0, 0)
    own = G.Shop(W)
    g = own.ball(at, 5.2, 'bone', 14, 8)
    g.stops = [(0, (92, 48, 156)), (100, (172, 116, 222)), (165, (228, 184, 248)), (215, (255, 236, 255)), (255, (255, 255, 255))]
    b.material('pearl', *K.bake([g], g.stops, 64, 3, form=1.9, grain=.04, level=.50))
    b.add(g, 'pearl', 1, 0, 0)
    b.after += [_moves, lambda d: V.voice(d, {'SNDxDNSW': None, 'SNDXDNWS': 'SNDxDNSS'}),        # her own cries, not those of the matron
                lambda d: S.fallen(d, 'weapon_a_bind_jnt', (-30, -52, 5.5), S.carry((1, 0, 0), (0, 0, 1), (.80, -.60, 0), (0, 0, 1)))]
    return b
