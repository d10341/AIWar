"""Lady Vashj, Coilfang Matron (user 2027-01-01: "a new model in the style of the present one, its detail raised after Zarjira
Re-Reforged; one tail as hers, for the naga queen Azshara must look different; and hair like hers").

She stands on the body of Zarjira Re-Reforged by InsaneMonster and Ardenaso (free to use with credit), which is itself an edit
of the HD Lady Vashj: her face, the living snakes of her hair, four arms and one long tail with fins. Her colours are those she
had (skin of deep teal, face and belly like ice, fins like coals), painted anew from the author's picture; the plates of her
hips come from the empress' model as before; what that body lacks is made here with rf_gear: a bow that ends in two of her own
snakes, its string and arms bend, arrows of ice, a quiver, a curved blade in the hand that is closed round one. The author took
the shot with the bow away: rf_shot computes a new one.

vashj(folder) -> rf_kit.Body"""
import math
import struct

import hb_moves
import kitbash as KB
import mdxdown as M
import rf_gear as G
import rf_kit as K
import rf_lod
import rf_map
import rf_shot as S
import texatlas as TA

ZARJIRA = rf_map.NAGA + r'\Hero\Zarjira Re-Reforged\Zarjira Re-Reforged\Zarjira.mdx'
MAIN = 'Zarjira_Main_Diffuse.dds'
add, sub, mix, step = G.add, G.sub, G.mix, G.F.step

# her colours: skin of deep teal, face, breast and the scutes of her belly like ice, fins like coals
ICE = [(0, (8, 18, 24)), (60, (48, 80, 92)), (120, (120, 162, 172)), (180, (186, 218, 222)), (228, (228, 246, 246)), (255, (250, 255, 255))]
DEEP = [(0, (2, 12, 14)), (50, (8, 42, 42)), (100, (20, 84, 80)), (150, (46, 130, 120)), (200, (104, 184, 168)), (255, (196, 238, 224))]
SCALE = [(0, (2, 12, 12)), (50, (6, 38, 36)), (100, (16, 76, 68)), (150, (40, 118, 100)), (200, (94, 170, 146)), (255, (192, 236, 214))]
COAL = [(0, (58, 8, 6)), (50, (136, 26, 8)), (100, (214, 62, 14)), (150, (246, 118, 26)), (200, (255, 184, 66)), (255, (255, 240, 176))]
NIGHT = [(0, (4, 8, 14)), (50, (18, 34, 48)), (100, (44, 74, 94)), (150, (88, 126, 146)), (200, (150, 188, 200)), (255, (226, 244, 248))]
GOLD = [(0, (30, 14, 5)), (60, (104, 58, 16)), (115, (184, 124, 38)), (165, (236, 184, 76)), (210, (254, 226, 140)), (255, (255, 250, 220))]


def _curve(f):
    return [max(0, min(255, int(f(i)))) for i in range(256)]


def _ramped(l, stops, lo=0, hi=255, a=0, b=255):
    """the grey picture l, lo..hi of it stretched to a..b, through a ramp"""
    return TA.ramp(l.point(_curve(lambda i: a + (i - lo) * (b - a) / float(hi - lo))), stops).convert('RGB')


def _shape(size, points, soft):
    """a grey picture: white inside the outline (shares of the picture), its edge soft by so many points"""
    from PIL import Image, ImageDraw, ImageFilter
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).polygon([(u * size[0], v * size[1]) for u, v in points], fill=255)
    return m.filter(ImageFilter.GaussianBlur(soft)) if soft else m


def _box(size, u0, u1, v0, v1, soft=0):
    return _shape(size, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], soft)


def _scales(size, w, h):
    """a grey picture full of small overlapping scales, their points down"""
    from PIL import Image
    k = 4
    tile = Image.new('L', (w * k, 2 * h * k))
    px = tile.load()
    for y in range(2 * h * k):
        for x in range(w * k):
            best = 0
            for row in (0, 1, 2, 3):                                # a scale hangs from its row and covers half of the next
                cx = (.5 if row % 2 else 0.0)
                v = (y / float(h * k) - row + 1.0) / 1.55
                if not 0 <= v < 1:
                    continue
                u = ((x / float(w * k) - cx + .5) % 1.0 - .5) * 2
                edge = (1 - v ** 2.4) ** .5 - abs(u) * .98
                if edge > 0:
                    best = int(70 + 130 * min(1.0, edge * 2.6) * (.45 + .55 * v) + 40 * v * (1 - abs(u)))      # the upper rows come first
                    break
            px[x, y] = best or 40
    tile = tile.resize((w, 2 * h), Image.LANCZOS)
    out = Image.new('L', size)
    for y in range(0, size[1], 2 * h):
        for x in range(0, size[0], w):
            out.paste(tile, (x, y))
    return out


LOOK = dict(ice=ICE, deep=DEEP, scale=SCALE, coal=COAL)          # her front; her sides, back and limbs; her tail; her fins and eyes


def coloured(hd, geo, look=LOOK):
    """the picture of her body in her colours"""
    from PIL import Image, ImageChops as Ch, ImageDraw, ImageFilter as F
    im = hd.find(MAIN).convert('RGB')
    size = im.size
    h, s, v = im.convert('HSV').split()
    l = im.convert('L')
    out = im.copy()
    on = lambda c, lo, hi, soft: c.point(_curve(lambda i: 255 * (1 - max(lo - i, i - hi, 0) / float(soft))))
    blue = Ch.multiply(on(h, 118, 172, 8), on(s, 26, 255, 14))                      # what is no gold, no leather and no mouth
    # --- skin: ice in front, teal at the sides and behind
    torso = Ch.lighter(Ch.lighter(_box(size, 0, .40, .222, .392, 3), _box(size, .355, .64, .208, .376, 3)), _box(size, .503, .66, .085, .150, 2))     # the last: her nape
    front = K.zone([geo], size, lambda p, n: step(-.05, .62, n[0] - .30 * abs(n[1])) * step(15.5, 10.0, abs(p[1])) if p[0] > -14 and 84 < p[2] < 146 else 0.0)
    teal, ice = _ramped(l, look['deep'], 60, 250, 6, 168), _ramped(l, look['ice'], 40, 252, 6, 236)
    out.paste(teal, (0, 0), torso)
    limbs = Ch.lighter(_box(size, .415, .74, .795, .965, 2), _box(size, .33, .575, .636, .826, 2))
    f = TA.to_l(TA.calc(lambda a: (a['l'] - a['w']) * 1.5 + a['w'], l=l.convert('F'), w=l.filter(F.GaussianBlur(26)).convert('F')))
    out.paste(_ramped(f, look['deep'], 40, 250, 4, 160), (0, 0), limbs)
    # scales on her back, her shoulders and the outside of her arms
    outside = K.zone([geo], size, lambda p, n: step(-.25, .45, -.7 * n[0] + .55 * n[2] + .25 * abs(n[1])))
    where = Ch.multiply(Ch.lighter(_box(size, .43, .72, .80, .945, 9), _box(size, .37, .63, .215, .368, 9)), outside)
    small = _scales(size, 15, 13)
    light = TA.calc(lambda a: 1.0 + (a['s'] - 128.0) / 128.0 * .42 * a['m'] / 255.0, s=small.convert('F'), m=where.convert('F'))
    out = Image.merge('RGB', [TA.to_l(TA.calc(lambda a: a['x'] * a['l'], x=c, l=light)) for c in TA.planes(out)])
    out.paste(ice, (0, 0), Ch.multiply(torso, front))
    # --- the tail: teal scales, scutes of ice
    tail = _box(size, -.01, .425, .384, 1.01, 2)
    out.paste(_ramped(l, look['scale'], 34, 205, 6, 196), (0, 0), tail)
    scutes = _shape(size, [(.150, .405), (.255, .405), (.285, .50), (.285, .60), (.272, .70), (.258, .80), (.236, .90), (.222, .968), (.198, .968), (.180, .90), (.158, .80),
                           (.142, .70), (.130, .60), (.130, .50)], 4)
    scutes = Ch.multiply(scutes, s.filter(F.GaussianBlur(3)).point(_curve(lambda i: 255 - (i - 128) * 9)))
    out.paste(_ramped(l, look['ice'], 22, 205, 0, 250), (0, 0), scutes)
    # --- fins: skins like coals between teal spines, darker where they grow out of her
    fins = Image.new('L', size, 0)
    d = ImageDraw.Draw(fins)
    parts = split(hd)
    spines = Image.new('L', size, 0)
    for g, on_ in ((parts['fins'], d), (parts['spines'], ImageDraw.Draw(spines))):
        for q in g.T:
            on_.polygon([(g.UV[i][0] * size[0], g.UV[i][1] * size[1]) for i in q], fill=255, outline=255)
    fins, spines = fins.filter(F.MaxFilter(7)), spines.filter(F.MaxFilter(7))
    out.paste(_ramped(l, look['deep'], 30, 215, 0, 150), (0, 0), spines)
    wide = l.filter(F.GaussianBlur(14))
    f = TA.to_l(TA.calc(lambda a: (a['w'] - 30.0) * 2.1 + (a['l'] - a['w']) * 4.2 + 34.0, w=wide.convert('F'), l=l.convert('F')))
    out.paste(TA.ramp(f, look['coal']).convert('RGB'), (0, 0), fins)
    # --- the snakes stay as they are, but for the bands of gold round their necks
    snakes = Ch.lighter(_box(size, .72, 1.01, -.01, .435), _box(size, .72, 1.01, .60, 1.01))
    out.paste(_golden(hd.find(MAIN)).convert('RGB'), (0, 0), Ch.multiply(snakes, Ch.multiply(on(h, 14, 34, 5), on(s, 90, 255, 20))))
    return out


def faced(hd, geo, look=LOOK):
    """her face: ice with dark marks, eyes of amber. geo: the mesh that wears it"""
    from PIL import Image, ImageChops as Ch, ImageFilter as F
    im = hd.find(MAIN).convert('RGB')
    W, H = im.size
    im = im.crop((0, 0, W // 2, H // 4))
    size = im.size
    h, s, v = im.convert('HSV').split()
    l = im.convert('L')
    on = lambda c, lo, hi, soft: c.point(_curve(lambda i: 255 * (1 - max(lo - i, i - hi, 0) / float(soft))))
    out = im.copy()
    skin = on(h, 118, 176, 8)
    dark = l.filter(F.GaussianBlur(2)).point(_curve(lambda i: 255 - (i - 96) * 5))
    out.paste(_ramped(l, look['ice'], 30, 240, 10, 246), (0, 0), skin)
    out.paste(_ramped(l, look['deep'], 20, 170, 0, 150), (0, 0), Ch.multiply(skin, dark))
    # shadows of the jaw: brown in the source
    out.paste(_ramped(l, look['deep'], 20, 240, 0, 190), (0, 0), Ch.multiply(on(h, 14, 60, 10), _box(size, 0, 1, .56, 1.0)))
    # the nape: teal like her back
    nape = K.zone([geo], size, lambda p, n: step(.30, -.25, n[0]) * step(6.5, 3.0, p[0]) * step(149.0, 145.5, p[2]))
    out.paste(_ramped(l, look['deep'], 60, 250, 6, 168), (0, 0), nape)
    # the ball of the eye
    ball = _box(size, .36, .64, 0, .21)
    out.paste(_ramped(l, look['coal'], 10, 210, 10, 255), (0, 0), ball)
    return out


def split(hd):
    """her skin in pieces: face (its own picture), fins (cut out), spines (the bones of the fins), the rest. The fin of the hips is
    left out: her plates lie over it"""
    g = hd.part(0).geo
    kinds = {'face': [], 'fins': [], 'spines': [], 'body': [], 'gone': []}
    for k, q in enumerate(KB.pieces(g, .02)):
        ids = {i for t in q for i in g.T[t]}
        u0, u1 = min(g.UV[i][0] for i in ids), max(g.UV[i][0] for i in ids)
        v0, v1 = min(g.UV[i][1] for i in ids), max(g.UV[i][1] for i in ids)
        if k == 0:
            for t in q:
                u, v = sum(g.UV[i][0] for i in g.T[t]) / 3, sum(g.UV[i][1] for i in g.T[t]) / 3
                kinds['face' if u < .5 and v < .2285 else 'body'].append(t)
        elif v1 < .245 and u1 < .5:                             # eyes, upper teeth
            kinds['face'].extend(q)
        elif u1 < .18 and v0 > .75 or .22 < u0 and u1 < .33 and v0 > .94 or .68 < u0 and u1 < .87 and .59 < v0 and v1 < .69:
            kinds['gone' if min(g.P[i][2] for i in ids) > 50 else 'fins'].extend(q)
        elif u1 - u0 < .125 and v0 > .38 and not (u0 > .72 and v1 < .60 or u0 > .85) and max(g.P[i][2] for i in ids) < 110 and len(q) < 60:
            kinds['gone' if min(g.P[i][2] for i in ids) > 50 else 'spines'].extend(q)
        else:
            kinds['body'].extend(q)
    out = {}
    for k, T in kinds.items():
        o = g.copy()
        o.T = [g.T[i] for i in T]
        out[k] = KB.tidy(o) if T else o
    return out


def body(b, hd, more=()):
    from PIL import Image
    p = split(hd)
    full = coloured(hd, hd.part(0).geo)
    # her face
    f = p['face']
    f.UV = [(u * 2, v * 4) for u, v in f.UV]
    b.material('face', faced(hd, f).convert('RGBA').resize((512, 512), Image.LANCZOS))
    b.add(f, 'face', geoa=0)
    # skin, scales and snakes laid close together
    A = TA.Atlas(512, 1024)
    pic = full.convert('RGBA')
    side = hd.part(2).geo.copy()
    A.add(p['body'], pic)
    A.add(p['spines'], pic, .8)
    A.add(side, pic)
    for g in more:
        A.add(g, pic)
    sheet, used = A.build()
    b.material('body', TA.bleed(sheet, used))
    b.add(KB.join(p['body'], p['spines'], side, *more), 'body', geoa=0)
    # fins
    alpha = hd.find(MAIN).getchannel('A')
    pic = full.convert('RGBA')
    pic.putalpha(alpha)
    A = TA.Atlas(256, 256)
    A.add(p['fins'], pic)
    sheet, used = A.build()
    whole = Image.composite(sheet.getchannel('A'), Image.new('L', sheet.size, 0), used)
    out = TA.bleed(sheet, whole.point([255 if i > 127 else 0 for i in range(256)]))
    out.putalpha(whole)
    b.material('fins', out, False, 1, K.TWO_SIDED)
    b.add(p['fins'], 'fins', K.TWO_SIDED, 1, 0)


def _golden(im, stops=GOLD):
    """the old gold of the pictures brighter, the way her race wears it"""
    return K.dye(im, stops, hue=(12, 62), sat=(54, 255), soft=12, keep=.18)


def _white(boxes, least=112):
    """his= for K.paint: the pale fields inside the gold take the player's colour. boxes: where the picture has them"""
    from PIL import Image, ImageFilter

    def his(im):
        h, s, v = im.convert('RGB').convert('HSV').split()
        m = K._pil()[1].multiply(s.point(_curve(lambda i: 255 if i < 40 else 255 - (i - 40) * 11)), v.point(_curve(lambda i: (i - least) * 6)))
        out = Image.new('L', im.size, 0)
        for u0, u1, v0, v1 in boxes:
            q = (int(u0 * im.size[0]), int(v0 * im.size[1]), int(u1 * im.size[0]), int(v1 * im.size[1]))
            out.paste(m.crop(q), q[:2])
        return out.filter(ImageFilter.GaussianBlur(.9)).point(_curve(lambda i: i * .95))
    return his


def _piece(g, ks, near=.02):
    """some of the connected pieces of a mesh, by their number (the largest is 0)"""
    ps = KB.pieces(g, near)
    o = g.copy()
    o.T = [g.T[t] for k in ks for t in ps[k]]
    return KB.tidy(o)


def _laid(g, frame, box, flip=False):
    """a mesh under a part of a picture: frame = (point, along u, along v) in the model, box = (u0, u1, v0, v1) in the picture; the mesh
    fills the box"""
    o, a, b = frame
    a, b = KB.unit(a), KB.unit(b)
    q = [(KB.dot(sub(p, o), a), KB.dot(sub(p, o), b)) for p in g.P]
    lo, hi = [min(x[i] for x in q) for i in (0, 1)], [max(x[i] for x in q) for i in (0, 1)]
    g.UV = [(box[0] + (box[1] - box[0]) * (1 - f if flip else f), box[2] + (box[3] - box[2]) * h)
            for f, h in (((x - lo[0]) / (hi[0] - lo[0]), (y - lo[1]) / (hi[1] - lo[1])) for x, y in q)]
    return g


def _round(g, c, axis, ref, box, times=1.0):
    """the same for what goes round something: u runs round the axis, v along it"""
    X = KB.unit(axis)
    A = KB.unit(sub(ref, tuple(KB.dot(ref, X) * x for x in X)))
    B = KB.cross(X, A)
    P, N, UV, W, T, seen = [], [], [], [], [], {}
    hs = [KB.dot(sub(p, c), X) for p in g.P]
    lo, hi = min(hs), max(hs)
    ang = [math.atan2(KB.dot(sub(p, c), B), KB.dot(sub(p, c), A)) / (2 * math.pi) for p in g.P]
    for t in g.T:                                               # triangles over the seam get points of their own
        a = [ang[i] for i in t]
        if max(a) - min(a) > .5:
            a = [x + 1 if x < 0 else x for x in a]
        r = []
        for i, x in zip(t, a):
            k = (i, round(x, 4))
            if k not in seen:
                seen[k] = len(P)
                P.append(g.P[i]); N.append(g.N[i]); W.append(dict(g.W[i]))
                f = abs(((x + .5) * times) % 2.0 - 1.0)             # there and back: no seam in the picture
                UV.append((box[0] + (box[1] - box[0]) * f, box[3] - (box[3] - box[2]) * (hs[i] - lo) / (hi - lo)))
            r.append(seen[k])
        T.append(tuple(r))
    o = g.copy()
    o.P, o.N, o.UV, o.W, o.T = P, N, UV, W, T
    return o


def _plates(b, q, hd):
    """the plates of the empress' hips on her: (mesh, the numbers of the bones they hang on)"""
    n = hd.m.byname
    p, t0, t1 = [n[k]['id'] for k in ('pelvis_bind_jnt', 'cn_tail_0_bind_jnt', 'cn_tail_1_bind_jnt')]
    to = {'pelvis_bind_jnt': {p: 1.0}, 'cn_tail_0_bind_jnt': {t0: 1.0}}
    for s in 'LRM':
        to['%s_skirt_01_bind_jnt' % s] = {p: .45, t0: .55}
        to['%s_skirt_02_bind_jnt' % s] = {t0: .75, t1: .25} if s != 'M' else {t0: 1.0}
    to['M_skirt_03_bind_jnt'], to['M_skirt_04_bind_jnt'] = {t0: .7, t1: .3}, {t0: .5, t1: .5}
    g = _piece(q.part(0).geo, [2])
    a, c = q.m.byname['pelvis_bind_jnt']['pivot'], n['pelvis_bind_jnt']['pivot']
    g.P = [add(x, sub(c, a)) for x in g.P]
    W = []
    for w in g.W:
        o = {}
        for i, s in w.items():
            for k, x in to[q.m.nodes[i]['name']].items():
                o[k] = o.get(k, 0.0) + s * x
        W.append(o)
    g.W = W
    return g


def _untailed(hd):
    """her jewels without the plates round the tail"""
    g, bone = hd.part(1).geo, hd.m.byname['tailpauldron_bind_jnt']['id']
    return KB.pick(g, lambda c, t: not any(g.W[i].get(bone, 0) > .5 for i in t))


CROWN = (.527, .771, .347, .4685)                               # ornaments of her own gold picture: (u0, u1, v0, v1)
SPIRALS = (.562, .838, .701, .7235)


def gold(b, hd, more=(), stops=GOLD, without=(), sheet_=(512, 512), share=1):
    """her jewels and plates in one picture. without: names of pieces that are left out ('tail', 'shoulders', 'collar', 'tiara');
    share: how many of their triangles they keep"""
    import rf_naga
    size = (1024, 2048)
    golden = lambda im: _golden(im, stops)
    q = K.HD(rf_naga.QUEEN)
    main = K.paint(hd, hd.part(1), size=size, change=golden, his=_white([(.34, .96, .14, .60)]), gloss=.5, plain=True, detail=0, sharp=.5, colour=1.05, gain=1.12)[0]
    old = K.paint(q, q.part(0), size=size, change=golden, his=_white([(.42, .81, .70, .88), (.69, 1.0, .925, .985)]), gloss=.5, plain=True, colour=1.05, gain=1.12)[0]
    A = TA.Atlas(*sheet_)
    worn = []

    def wear(g, pic, scale=1.0):
        if share < 1:
            g = rf_lod.lighter(g, int(len(g.T) * share))
        A.add(g, pic, scale)
        worn.append(g)
        return g
    wear(_untailed(hd) if 'tail' in without else hd.part(1).geo, main)
    wear(_plates(b, q, hd), old, .9)
    # the shoulders: the crown of her ornaments over each, its spire at the thorn outside
    sh = hd.part(5).geo
    for k, y in ((0, -1), (1, 1)) if 'shoulders' not in without else ():
        wear(_laid(_piece(sh, [k]), ((0, 0, 0), (1, 0, 0), (0, -y * .9, -.25)), CROWN), main, .8)
    thorns = _piece(sh, range(2, 10))
    rings = hd.part(6).geo.copy()
    low = [i for i, (u, v) in enumerate(rings.UV) if u > .7]       # the dark band shows the bright one: both take the player's colour
    dark = set()
    for q in KB.pieces(rings, .02):
        ids = {i for t in q for i in rings.T[t]}
        if min(rings.UV[i][0] for i in ids) > .7 and max(rings.UV[i][1] for i in ids) < .945:
            dark |= ids
    rings.UV = [(u, v + .0527) if i in dark else (u, v) for i, (u, v) in enumerate(rings.UV)]
    wear(rings, old, .8)
    if 'collar' not in without:
        wear(_round(hd.part(8).geo, (1.0, 0, 137), (0, 0, 1), (1, 0, 0), SPIRALS, 2.0), main, .8)
    ring = _round(hd.part(3).geo, tuple(sum(p[k] for p in hd.part(3).geo.P) / len(hd.part(3).geo.P) for k in range(3)), (.15, -.95, -.25), (0, 0, 1), SPIRALS, 2.0)
    wear(ring, main, .5)
    # the tiara: the same crown of ornaments, which fits it as if made for it
    if 'tiara' not in without:
        wear(_laid(hd.part(4).geo, ((0, 0, 0), (0, 1, 0), (0, 0, -1)), CROWN), main, .8)
    # what has no picture of its own is painted from its form
    for g, c, s, ramp in ((thorns, 7, .3, stops), (hd.part(7).geo, 8, .15, ICE)):
        if g is not thorns or 'shoulders' not in without:
            wear(g, K.bake([g], ramp, 512, c, form=1.35, far=.07)[0], s)
    for g in more:
        wear(g, main, .8)
    sheet, used = A.build()
    b.material('gold', TA.bleed(sheet, used), True)
    arms = [g for g in worn if any(g is x for x in more)]       # one mesh each: the fewer, the less the game has to draw
    b.add(KB.join(*[g for g in worn if not any(g is x for x in more)]), 'gold', K.TWO_SIDED, 0, 1)
    if arms:
        b.add(KB.join(*arms), 'gold', K.TWO_SIDED, 0, 0)


# --------------------------------------------------------------------------- her weapons
BOW = (12.4, 67.1, 112.7)                                        # the middle of the bow in the pose of the mesh: the arrow lies above the fist
BACK = 15.8                                                     # how far the string hangs behind it
LIMB = [(0, 0), (1.4, 8), (5.6, 18), (7.0, 29), (4.4, 40), (-3.2, 50.5), (-11.5, 57.5), (-15.0, 62.5)]     # (forward, along) of one arm of the bow
at = lambda f, h, s=0.0: (BOW[0] + h, BOW[1] + f, BOW[2] + s)
ENGRAVED = (.565, .835, .7015, .7225)
SEAFIN = [(0, (52, 8, 6)), (60, (150, 34, 10)), (110, (226, 76, 18)), (150, (250, 134, 34)), (190, (255, 196, 84)), (222, (34, 96, 92)), (255, (120, 200, 184))]


def _limb(h, W):
    """one arm of the bow: a flat bar of engraved gold"""
    line = G.F.curve([at(f, x * h) for f, x in LIMB], 18)
    rows, uvs = [], []
    n = len(line) - 1
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(n, i + 1)]
        d = KB.unit(sub(b, a))
        s = (0.0, 0.0, 1.0)
        o = KB.unit(KB.cross(s, d))                              # out of the bow, to where it shoots
        if o[1] < 0:
            o = tuple(-x for x in o)
        f = i / float(n)
        w, k = 2.9 - 1.5 * f ** 1.4 + .5 * math.exp(-((f - .30) / .16) ** 2), 1.75 - .75 * f
        ring = [(-w, 0), (-w * .8, k * .75), (0, k), (w * .8, k * .75), (w, 0), (w * .8, -k * .75), (0, -k), (-w * .8, -k * .75), (-w, 0)]
        rows.append([add(add(p, s, x), o, y) for x, y in ring])
        u = abs((f * 1.7) % 2 - 1)
        uvs.append([(ENGRAVED[0] + (ENGRAVED[1] - ENGRAVED[0]) * u, ENGRAVED[2] + (ENGRAVED[3] - ENGRAVED[2]) * v) for v in (0, .16, .5, .84, 1, .84, .5, .16, 0)])
    return G.outward(G.F.loft(rows, uvs, W, h < 0, 45)), line


def _head(hd, W, h):
    """a head of her own snakes, its collar on, at the end of an arm of the bow"""
    g = hd.part(0).geo
    T = []
    ps = KB.pieces(g, .02)
    snake = [q for q in ps if len(q) == 314][0]
    box = lambda t: (sum(g.UV[i][0] for i in g.T[t]) / 3, sum(g.UV[i][1] for i in g.T[t]) / 3)
    for t in snake:
        u, v = box(t)
        if u < .62 or .79 < v < .8615:
            T.append(t)
    ids = {i for t in T for i in g.T[t]}
    lo, hi = [min(g.P[i][k] for i in ids) - 1 for k in range(3)], [max(g.P[i][k] for i in ids) + 1 for k in range(3)]
    fangs = [q for q in ps if len(q) in (12, 15) and all(lo[k] <= g.P[i][k] <= hi[k] for t in q for i in g.T[t] for k in range(3))]
    o = g.copy()
    o.T = [g.T[t] for t in T] + [g.T[t] for q in fangs for t in q]
    o = KB.tidy(o)
    mid = lambda ts: tuple(sum(g.P[i][k] for t in ts for i in g.T[t]) / (3.0 * len(ts)) for k in range(3))
    neck = mid([t for t in T if box(t)[0] > .8 and box(t)[1] > .845])
    low, high = [mid([t for q in fangs if len(q) == n for t in q]) for n in (12, 15)]
    d = KB.unit(sub(mix(low, high, .5), neck))
    up = sub(high, low)
    up = KB.unit(sub(up, tuple(KB.dot(up, d) * x for x in d)))
    side = KB.cross(up, d)
    # the end of the arm: the head looks along it, its brow to where the bow shoots
    e = at(LIMB[-1][0] + .4, (LIMB[-1][1] - 2.0) * h)
    D = KB.unit((h * 1.0, .42, 0))
    U = KB.unit(sub((0, 1, 0), tuple(D[1] * x for x in D)))
    S = KB.cross(U, D)
    k = .86
    M = [tuple(k * (D[i] * d[j] + U[i] * up[j] + S[i] * side[j]) for j in range(3)) for i in range(3)]
    turn = lambda v: tuple(sum(M[i][j] * v[j] for j in range(3)) for i in range(3))
    o.P = [add(e, turn(sub(p, neck))) for p in o.P]
    o.N = [KB.unit(turn(n)) for n in o.N]
    o.W = [dict(W) for _ in o.P]
    return o


def bow(b, hd, own):
    """a bow of gold with fins of coals, its ends two of her snakes; the string hangs on a bone of its own. own: Shop of what is
    painted from its form. Returns [(mesh, which picture)]"""
    hand = hd.m.byname['weapon_bind_jnt']['id']
    string = b.k.bone('String', hand, at(-BACK, 0))
    limbs = {1: b.k.bone('LimbUp', hand, at(1.4, 9)), -1: b.k.bone('LimbDown', hand, at(1.4, -9))}

    def B(p):
        """the arms of the bow bend, its grip does not"""
        f = step(7, 21, abs(p[0] - BOW[0]))
        w = {hand: 1 - f, limbs[1 if p[0] > BOW[0] else -1]: f}
        return {k: x for k, x in w.items() if x > .02}
    out = []
    for h in (1, -1):
        g, line = _limb(h, B)
        out += [(g, 'main'), (_head(hd, {limbs[h]: 1.0}, h), 'skin')]
        # rays of coral and the skin between them, on the side that looks forward
        root = [add(line[i], (0, 1, 0), 1.0) for i in range(4, 16)]
        rays = [1, 4, 7, 10]
        tips = {}
        for k, i in enumerate(rays):
            l = (9.5, 12.5, 11.0, 7.0)[k]
            tip = add(root[i], KB.unit((h * (.42 + .10 * k), 1.0, 0)), l)
            tips[i] = tip
            own.spike(add(root[i], (0, -1, 0), 1.2), add(tip, KB.unit(sub(tip, root[i])), 1.5), 1.15, 'coral', 6, (h * -.8, 0, 0), 5, B)
        edge = []
        for i in range(len(root)):
            a = max([r for r in [0] + rays if r <= i])
            c = min([r for r in rays + [len(root) - 1] if r >= i])
            A, C = tips.get(a, root[a]), tips.get(c, root[c])
            f = (i - a) / float(c - a) if c > a else 0.0
            q = mix(A, C, f)
            edge.append(mix(q, root[i], .55 * math.sin(math.pi * f) ** .8 if c > a else 0.0))
        rows = [[mix(r, e, f) for r, e in zip(root, edge)] for f in (0, .5, 1.0)]
        own.sheet(rows, 'fin', B, crease=80)
        for i in (2, 16):
            d = KB.unit(sub(line[i + 1], line[i - 1]))
            own.ring(line[i], d, 2.6 if i == 2 else 1.75, .75, 'gold', 11, 5, W=B, oval=.8)
        own.rod([at(-BACK + .8, 58.5 * h), at(-BACK, 0)], .34, 'string', 5, 1, W=lambda p, h=h: {limbs[h] if abs(p[0] - BOW[0]) > 20 else string: 1.0})
    own.rod([at(.2, -12.5), at(.9, -6.5), at(.5, -.5), at(1.3, 7.0)], lambda f: 2.35 - .35 * math.sin(math.pi * f), 'grip', 10, 9, W=B)
    for x in (-12.0, 7.0):
        own.ring(at(.6, x), (1, 0, 0), 2.7, .8, 'gold', 11, 5, W=B)
    own.ball(at(3.4, 3.2), 2.1, 'ice', 12, 6, B, (0, 1, 0), .8)
    own.ring(at(3.0, 3.2), (0, 1, 0), 2.2, .55, 'gold', 11, 5, W=B)
    return out, string


def arrow(own, o, d, W, l=56.0):
    """an arrow of ice from o along d"""
    d = KB.unit(d)
    up = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
    s = KB.unit(KB.cross(d, up))
    u = KB.cross(s, d)
    own.rod([o, add(o, d, l - 7)], .52, 'shaft', 6, 2, W=W)
    own.blade(add(o, d, l - 9), add(o, d, l + 3), u, 5.2, 1.9, 'ice', lambda f: (1 - f) ** .8 * (.45 + 2.4 * f * (1 - f) + .3), 7, W=W)
    own.ring(add(o, d, l - 8.4), d, .75, .42, 'gold', 9, 5, W=W)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        r = add(tuple(math.cos(a) * x for x in s), u, math.sin(a))
        rows = [[add(add(o, d, x), r, y * f) for x, y in ((1.0, .5), (0.2, 2.7), (3.4, 2.9), (7.0, 2.0), (10.0, .5))] for f in (.1, 1.0)]
        own.sheet(rows, 'fin', W, share=1.4)


def quiver(own, hd):
    """on her back, over the shoulder of the hand that draws"""
    n = hd.m.byname['arrowbag_bind_jnt']
    W = {n['id']: 1.0}
    c = add(n['pivot'], (1.0, 0, 1.0))
    d = KB.unit((-.10, -.50, .86))
    s = KB.unit(KB.cross(d, (1, 0, 0)))
    x = KB.cross(s, d)
    own.rod([add(c, d, -21), add(c, d, -8), add(c, d, 6), add(c, d, 15)], lambda f: 3.0 + 2.5 * f - .9 * math.sin(math.pi * f) * (1 - f), 'hide', 12, 6, (1, 0, 0), wide=1.25, W=W)
    for f, r in ((-20.5, 3.1), (-4, 3.9), (14.6, 5.4)):
        own.ring(add(c, d, f), d, r + .25, .8, 'gold', 14, 6, W=W, ref=s, oval=.82, wide=1.9)
    own.spike(add(c, d, -20.5), add(c, d, -29), 2.4, 'coral', 7, (0, 0, 0), 5, W)
    for i in range(7):
        a = 2 * math.pi * i / 6
        q = (0, 0) if i == 6 else (3.0 * math.cos(a), 3.4 * math.sin(a))
        o = add(add(add(c, d, 12), x, q[0]), s, q[1])
        e = add(add(add(o, d, 13.5 + 2.2 * (i % 3)), x, q[0] * .25), s, q[1] * .25)
        own.rod([o, e], .5, 'shaft', 5, 1, W=W)
        g = KB.unit(sub(e, o))
        for k in range(2):
            t = math.pi * k / 2 + i
            r = KB.unit(add(tuple(math.cos(t) * y for y in x), s, math.sin(t)))
            own.sheet([[add(add(e, g, y), r, w) for y, w in ((-8.0, .3), (-6.0, 1.9), (-1.6, 2.4), (.4, .4))], [add(add(e, g, y), r, -w) for y, w in ((-8.0, .3), (-6.0, 1.9), (-1.6, 2.4), (.4, .4))]], 'fin', W, share=1.3)


def dagger(own, hd):
    """the curved blade of a matron of the naga in the hand that is closed round one"""
    n = hd.m.byname['weapon_a_bind_jnt']
    W = {n['id']: 1.0}
    o = n['pivot']
    p = lambda x, y=0.0, z=0.0: (o[0] + x, o[1] + y, o[2] + z)
    own.rod([p(-6.5, .6), p(0), p(5.5, .2)], lambda f: 1.35 + .15 * math.cos(2 * math.pi * f), 'grip', 9, 8, W=W)
    own.ball(p(-7.6, .8), 1.9, 'gold', 10, 6, W, (1, 0, 0), 1.2)
    own.rod([p(6.0, -5.4), p(7.0, -2.6), p(6.4, 0), p(7.0, 2.6), p(8.8, 5.6)], lambda f: 1.35 * (1 - abs(2 * f - 1) ** 2.2 * .8), 'gold', 8, 12, W=W)
    line = G.F.curve([p(7, .2), p(16, -1.6), p(26, -.8), p(35, 3.6), p(42, 10.5)], 16)
    rows, uvs = [], []
    for i, c in enumerate(line):
        f = i / 16.0
        d = KB.unit(sub(line[min(16, i + 1)], line[max(0, i - 1)]))
        e = KB.unit((d[1], -d[0], 0))                            # to the edge
        w = (2.0 + 2.6 * math.sin(math.pi * min(1.0, f * 1.15 + .12)) ** 1.3) * (1 - f ** 5) + .05
        t_ = .75 * (1 - f * .7)
        tooth = 1.1 * (1 if i % 4 == 1 else 0) * (f < .7)
        ring = [(w, 0), (w * .3, t_ * .7), (-w * .45, t_), (-w * .8 - tooth, 0), (-w * .45, -t_), (w * .3, -t_ * .7), (w, 0)]
        rows.append([add(add(c, e, a), (0, 0, 1), y) for a, y in ring])
        uvs.append([(q, f) for q in (0, .18, .38, .5, .62, .82, 1)])
    own.put(G.outward(G.F.loft(rows, uvs, W, False, 34)), 'blade', 9.0, 38.0)


HIDE = [(0, (14, 6, 6)), (60, (58, 24, 20)), (120, (112, 52, 36)), (180, (164, 92, 60)), (255, (232, 178, 128))]
STEEL = [(0, (6, 16, 22)), (60, (26, 62, 74)), (120, (82, 134, 146)), (180, (166, 206, 212)), (255, (246, 255, 255))]


def _etched(u, v, p):
    """waves along a blade: its edge bright, its back dark"""
    a = min(u, 1 - u) * 2                                       # 0 at the edge, 1 at the back
    return .26 * max(0.0, 1 - a * 3.4) - .10 * a + (.10 if abs(a - .56 - .10 * math.sin(v * 34)) < .045 else 0.0) - (.16 if abs(a - .66 - .10 * math.sin(v * 34)) < .05 else 0.0)


KINDS = {'gold': (GOLD, 1.15, .08, None), 'coral': (COAL, 1.0, .12, G.rings(9, .10)), 'fin': (SEAFIN, 1.5, .08, G.rays(6, .24)),
         'grip': (K.LEATHER, .9, .12, G.folds(8)), 'string': ([(0, (120, 190, 200)), (255, (240, 255, 255))], .4, .02, None),
         'ice': ([(0, (16, 84, 140)), (110, (84, 190, 232)), (180, (190, 242, 252)), (255, (255, 255, 255))], .9, .16, None),
         'shaft': (NIGHT, .9, .12, None), 'hide': (HIDE, 1.0, .14, G.scales(12, 9, .20)), 'blade': (STEEL, 1.5, .07, _etched)}


def vashj(imp='war3mapImported\\Naga\\'):
    hd = K.HD(ZARJIRA)
    b = K.Body(hd, imp, 'LadyVashj')
    own = G.Shop({0: 1.0}, KINDS)
    more, string = bow(b, hd, own)
    arrow(own, at(-BACK, 0), (0, 1, 0), {b.k.bone('Arrow', string, at(-BACK, 0)): 1.0})
    quiver(own, hd)
    dagger(own, hd)
    body(b, hd, [g for g, k in more if k == 'skin'])
    gold(b, hd, [g for g, k in more if k == 'main'])
    g, pic = own.done((256, 512), 6)
    b.material('arms', *pic)
    b.add(g, 'arms', K.TWO_SIDED, 0, 0)
    b.halo(95)
    b.sky = dict(amount=.5, up=.10)
    b.after += MOVES
    return b


def straight(tag, raw):
    """a single key needs no curve (one place for a weapon has it so)"""
    n, kind, gs = struct.unpack_from('<IIi', raw, 4)
    return raw if kind < 2 or n > 1 else tag + struct.pack('<IIi', 1, 1, gs) + raw[16:20 + M.TRACK_SIZE[tag]]


def _moves(d):
    """the sequences the game plays, in its order: her bow of thanks is a second way to stand, the shots begin as her ready stance"""
    same = lambda *n: [(q, None, {}) for q in n]
    d = M.edit_tracks(d, straight)
    return _seldom('Stand 2', hb_moves.splice(d, same('Stand 1') + [('Stand 2', None, {'of': 'Cinematic introduction one'})] + same('Walk 1', 'Stand Ready 1')
                           + [('Attack 1', [('Stand Ready 1', 0, 1, S.MS)], {}), ('Spell 1', None, {'of': 'Attack Spell 1'})] + same('Walk Swim 1', 'Stand Swim 1', 'Stand Ready Swim 1')
                           + [('Attack Swim 1', [('Stand Ready Swim 1', 0, .5, S.MS)], {}), ('Spell Swim 1', None, {'of': 'Attack Spell Swim 1'})]
                           + same('Dissipate', 'Dissipate Swim', 'Death 1', 'Decay Flesh', 'Decay Bone', 'Death Swim 1')))


def _seldom(name, d, rarity=4.0):
    """the sequence `name` comes less often than the others of its kind"""
    out = b'MDLX'
    for tag, body in M._chunks(d):
        if tag == b'SEQS':
            b = bytearray(body)
            for i in range(0, len(b), 132):
                if b[i:i + 80].split(b'\0')[0].decode('latin1') == name:
                    struct.pack_into('<f', b, i + 96, rarity)
            body = bytes(b)
        out += M._chunk(tag, body)
    return out


def voice(d, new):
    """the sounds of the model under other names: new {code: code, or None: it is never heard}"""
    out = b'MDLX'
    for tag, body in M._chunks(d):
        p = 0
        while tag == b'EVTS' and p < len(body):
            node = struct.unpack_from('<I', body, p)[0]
            n = struct.unpack_from('<I', body, p + node + 4)[0]
            name = body[p + 4:p + 84].split(b'\0')[0].decode('latin1')
            if name in new:
                if new[name]:
                    body = body[:p + 4] + new[name].encode('latin1').ljust(80, b'\0') + body[p + 84:]
                else:
                    body = body[:p + node + 12] + bytes(4 * n) + body[p + node + 12 + 4 * n:]
            p += node + 12 + 4 * n
        out += M._chunk(tag, body)
    return out


def _held(d):
    """what the game hangs on her weapon hangs on the bow (the place for it was in the hand with the blade)"""
    m = KB.load(d)
    bow, place = m.byname['weapon_bind_jnt']['id'], m.byname['Weapon a Ref']['id']
    out = b'MDLX'
    for tag, body in M._chunks(d):
        if tag == b'ATCH':
            new, p = b'', 0
            while p < len(body):
                size, node = struct.unpack_from('<II', body, p)
                rec = body[p:p + size]
                if struct.unpack_from('<I', rec, 88)[0] == place:
                    rec = struct.pack('<I80sIiI', 96, b'Weapon Ref', place, bow, struct.unpack_from('<I', rec, 96)[0]) + rec[4 + node:]
                    rec = struct.pack('<I', len(rec) + 4) + rec
                new += rec
                p += size
            body = new
        elif tag == b'PIVT':
            body = body[:12 * place] + struct.pack('<3f', *BOW) + body[12 * place + 12:]
        out += M._chunk(tag, body)
    return out


FLAT = S.carry((1, 0, 0), (0, 0, 1), (.70, -.71, 0), (0, 0, 1))
MOVES = [_moves, _held, lambda d: voice(d, {'SNDxDNSR': None}),            # one voice: the source brings the cry of a siren too
         lambda d: S.fallen(d, 'weapon_a_bind_jnt', (-34, -50, 2.2), FLAT),          # the source lets both hang in the air
         lambda d: S.fallen(d, 'weapon_a_bind_jnt', (62, -24, -114), FLAT, None, ('Dissipate Swim',)),      # where she sank with them
         lambda d: S.fallen(d, 'weapon_bind_jnt', (87, 29, -115), FLAT, None, ('Dissipate Swim',)),
         lambda d: S.shot(d, 'Stand Ready 1', 'Attack 1', BOW, BACK), lambda d: S.shot(d, 'Stand Ready Swim 1', 'Attack Swim 1', BOW, BACK),
         lambda d: S.seen(d, 'Arrow', lambda n: None if n.startswith('Attack') else not n.startswith(('Spell', 'Death', 'Decay', 'Dissipate')))]
