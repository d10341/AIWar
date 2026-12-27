"""The Altar of the Queen (2026-12-27: the user found the figure of the first one, a robe made here in warm marble before a thick
moon of gold, ugly): Queen Azshara herself, carved after the model she has in this map, with every fold of her dress. She stands
with a hand on her hip and holds a light of the Well above her; pale moonstone and white marble, her jewels gold and amethyst,
the pattern of her dress inlaid with lapis.

hb_halls.altar is the one before this. It stays there because the Naga, the Nerubians and the High Elves build with that file:
a change in it would make all their art again.

altar(figure) -> (model, {archive path: (RGBA picture, mask of the used pixels)})
figure: {'model': bytes of AzsharaHB.mdx, 'pictures': {file name in small letters: BLP bytes}}"""
import math

import forge as F
import hb_art as A
import hb_kit as H
import kitbash as KB
import texatlas as TA
import vd_kit as K
from hb_halls import MIDDLE, brazier, circle_of_signs, flag, glow, halo_ring, motes, part, spots, stairs
from hb_kit import UP, add, arc, at, box, circle, polar

PICTURE = A.DIR + 'AltarQueen.blp'
SIDE = 512
TRIS = 7600                                                     # of the 11,968 her model has
TALL = 188.0                                                    # from her feet to the top of her head
TURN = 26.0                                                     # the building stands turned by -30 degrees; she looks at the player
VIEW = {'hb_altar': (20, 0, 198, 100, 8)}                       # how her button looks at the altar (hb_halls.VIEW)

# --------------------------------------------------------------------------- what she is made of
PEARL = [(0, (34, 34, 58)), (55, (96, 100, 138)), (100, (150, 157, 192)), (140, (194, 201, 226)), (180, (226, 231, 246)), (215, (244, 247, 254)), (255, (255, 255, 255))]
MOONSTONE = [(0, (24, 24, 54)), (55, (76, 83, 133)), (100, (123, 134, 185)), (140, (167, 179, 219)), (180, (204, 214, 243)), (215, (231, 238, 253)), (255, (252, 253, 255))]
SILVER = [(0, (24, 28, 50)), (60, (92, 102, 138)), (120, (164, 177, 206)), (180, (222, 231, 247)), (255, (255, 255, 255))]
LAPIS = [(0, (4, 8, 34)), (60, (12, 34, 108)), (110, (26, 72, 176)), (160, (62, 126, 226)), (210, (150, 200, 252)), (255, (240, 250, 255))]
AMETHYST = [(0, (34, 2, 58)), (60, (96, 14, 142)), (120, (178, 48, 220)), (180, (232, 132, 252)), (255, (255, 236, 255))]
# geoset of her model: (what it becomes, how much room it gets in the sheet beside the others)
WEAR = {0: ('skin', 1.0), 1: ('hair', .9), 2: ('body', 1.0), 3: ('skin', .8), 4: ('skin', .8), 5: ('robe', 1.15), 6: ('skirt', 1.1), 7: ('eyes', .5),
        8: ('hair', .8), 9: ('gold', .6), 10: ('skirt', .8)}
SHEER = ('hair', 'skirt')                                       # cut out by the holes of their pictures, seen from both sides


def _hue(im, lo, hi, sat, soft=8, val=0):
    """where the colour of a picture lies between lo and hi (0..255 around the wheel) and is at least so strong"""
    Image, ImageChops, _, _ = TA._pil()
    h, s, v = im.convert('RGB').convert('HSV').split()
    on = h.point([max(0, int(255 * (1 - max(lo - i, i - hi, 0) / float(soft)))) for i in range(256)])
    m = ImageChops.multiply(on, s.point([max(0, min(255, (i - sat) * 10)) for i in range(256)]))
    return ImageChops.multiply(m, v.point([max(0, min(255, (i - val) * 10)) for i in range(256)])) if val else m


def _level(im, mid, gain, of=None):
    """its light and dark around `mid`, as deep as `gain` makes them; of: the part of the picture that is meant"""
    from PIL import ImageStat
    g = im.convert('RGB').convert('L')
    seen = im.getchannel('A').point([0] * 200 + [255] * 56)
    if of:
        seen = TA._pil()[1].multiply(seen, of).point([0] * 128 + [255] * 128)
    mean = ImageStat.Stat(g, seen).mean[0] if seen.getbbox() else 128.0
    return g.point([max(0, min(255, int(mid + (i - mean) * gain))) for i in range(256)])


def _white(im, most=58, least=96):
    """the white cloth of a picture"""
    _, s, v = im.convert('RGB').convert('HSV').split()
    return TA._pil()[1].multiply(s.point([max(0, min(255, (most - i) * 12)) for i in range(256)]), v.point([max(0, min(255, (i - least) * 10)) for i in range(256)]))


def _carved(im, kind):
    """a picture of the living queen in stone"""
    Image = TA._pil()[0]
    if kind == 'eyes':
        return Image.new('RGBA', im.size, (236, 246, 255, 255))
    if kind == 'gold':
        return TA.ramp(im.convert('RGB').convert('L'), A.GOLD).convert('RGBA')
    if kind == 'hair':
        out = TA.ramp(_level(im, 150, 1.9), SILVER)
    elif kind in ('skin', 'body'):
        out = TA.ramp(_level(im, 158, .95), MOONSTONE)
        if kind == 'body':                                      # the white of her bodice
            white = _white(im)
            out.paste(TA.ramp(_level(im, 176, 1.15, white), PEARL), (0, 0), white)
    else:
        out = TA.ramp(_level(im, 160, 2.3, _white(im)), PEARL)
        out.paste(TA.ramp(im.convert('RGB').convert('L').point([min(255, int(56 + i * 1.4)) for i in range(256)]), A.GOLD), (0, 0), _hue(im, 14, 38, 58))
        out.paste(TA.ramp(im.convert('RGB').convert('L').point([min(255, int(40 + i * 1.1)) for i in range(256)]), LAPIS), (0, 0), _hue(im, 126, 152, 90))
        out.paste(TA.ramp(im.convert('RGB').convert('L').point([min(255, int(30 + i * 1.5)) for i in range(256)]), AMETHYST), (0, 0), _hue(im, 200, 226, 110, 10))
    out = out.convert('RGBA')
    if kind in SHEER:
        out.putalpha(im.getchannel('A'))
    return out


# --------------------------------------------------------------------------- how she stands
def _moment(m, seq, frac):
    s, e = next((a, b) for n, a, b in m.seqs if n == seq)
    return s + (e - s) * frac, s, e


LEGS = {'left': (-6.0, 8.0, 0.0), 'right': (6.0, -4.0, 1.2)}      # degrees inwards, degrees back, how much longer the shin gets


def _posed(m):
    """a hand on her hip and her head thrown back, as in "Stand 4"; the left arm is the raised one of "Stand Victory 1". Her feet
    are drawn together, for they have to stand on a pedestal: {node id: matrix}"""
    base, up = _moment(m, 'Stand 4', .4), _moment(m, 'Stand Victory 1', .5)
    arm = KB.under(m, 'L_shoulder_bind_jnt')
    out = {}

    def world(i):
        if i not in out:
            n = m.nodes[i]
            own = KB.local(n, *(up if i in arm else base))
            out[i] = KB.mul(world(n['parent']), own) if n['parent'] in m.nodes else own
        return out[i]
    for i in m.nodes:
        world(i)
    for side, (inward, back, longer) in LEGS.items():
        thigh, foot = '%s_leg_01_bind_jnt' % side[0].upper(), 'bone_leg_' + side
        for joint, axis, deg in ((thigh, (1, 0, 0), inward), (thigh, (0, 1, 0), back), (foot, (0, 1, 0), -back), (foot, (1, 0, 0), -inward)):
            n = m.byname[joint]                                 # what the thigh turns the foot turns back: it stays flat on the ground
            q = KB.about(KB.axis_rot(axis, deg), KB.apply(out[n['id']], n['pivot']))
            for i in KB.under(m, joint):
                out[i] = KB.mul(q, out[i])
        for i in KB.under(m, foot):
            out[i] = out[i][:2] + (out[i][2][:3] + (out[i][2][3] - longer,),)
    return out


def _dense(g, size):
    """pixels of its picture on one unit of a mesh"""
    area = lambda a, b, c: .5 * math.sqrt(sum(v * v for v in KB.cross([y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)])))
    flat = lambda a, b, c: .5 * abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) * size[0] * size[1]
    return math.sqrt(sum(flat(*[g.UV[i] for i in t]) for t in g.T) / max(1e-6, sum(area(*[g.P[i] for i in t]) for t in g.T)))


def statue(figure):
    """([geo], (picture, mask), {'hand', 'left', 'right', 'neck': places of her raised fingers, her shoulders and her neck}): 1 high,
    her feet around 0, 0, 0, looking towards +x"""
    import blpsmall
    import rf_kit
    import rf_lod
    m = KB.load(figure['model'])
    mats = _posed(m)
    from vd_icon import _materials
    look = _materials(figure['model'])
    tris = float(sum(len(g.T) for g in m.geos))
    carved, geos = {}, []
    face = m.byname['neck_bind_jnt']
    face = KB.apply(mats[face['id']], face['pivot'])
    hand = m.byname['bone_hand_left']
    hand = KB.apply(mats[hand['id']], hand['pivot'])
    care = lambda p: 5.0 if p[2] > face[2] else 3.0 if K.dist(p, hand) < 12 else 1.0
    for i, g in enumerate(m.geos):
        kind, room = WEAR[i]
        name = m.tex[look[g.mat][0][2]][1].split('\\')[-1].lower()
        if (name, kind) not in carved:
            carved[name, kind] = _carved(blpsmall.pictures(figure['pictures'][name])[0].convert('RGBA'), kind)
        g = KB.skin(g, mats)
        g.W = [{0: 1.0}] * len(g.P)
        g = rf_lod.lighter(g, max(40, int(len(g.T) * TRIS / tris * (.25 if kind == 'eyes' else 1.0))), care=care)
        used = sorted({j for t in g.T for j in t})
        no = {j: q for q, j in enumerate(used)}
        g.P, g.N, g.UV, g.W, g.T = [g.P[j] for j in used], [g.N[j] for j in used], [g.UV[j] for j in used], [{0: 1.0} for _ in used], [tuple(no[j] for j in t) for t in g.T]
        g.sheer = kind in SHEER
        geos.append((g, carved[name, kind], room))
    sheet = TA.Atlas(SIDE, SIDE)
    for g, im, room in geos:
        sheet.add(g, im, room / _dense(g, im.size))
    im, mask = sheet.build()
    geos = [g for g, _, _ in geos]
    # the hollows between her limbs and the folds are darker, the edges lighter
    Image = TA._pil()[0]
    form = rf_kit.bake(geos, [(0, (0, 0, 0)), (255, (255, 255, 255))], SIDE, 3, 1.25, .05, .09)[0].convert('L')
    lit = [TA.to_l(TA.calc(lambda a: a['c'] * (a['f'] / 255.0 * 1.05 + .36), c=c, f=form.convert('F'))) for c in TA.planes(im)]
    holes = im.getchannel('A')
    im = Image.merge('RGB', lit).convert('RGBA')
    im.putalpha(holes)
    im = TA.bleed(im, mask)
    z0, z1 = min(p[2] for g in geos for p in g.P), max(p[2] for p in geos[1].P)
    low = [p for g in geos for p in g.P if p[2] < z0 + 9]
    mid = [(min(p[k] for p in low) + max(p[k] for p in low)) / 2.0 for k in (0, 1)]
    s = 1.0 / (z1 - z0)
    fit = lambda p: ((p[0] - mid[0]) * s, (p[1] - mid[1]) * s, (p[2] - z0) * s)
    for g in geos:
        g.P = [fit(p) for p in g.P]
    joint = lambda name: fit(KB.apply(mats[m.byname[name]['id']], m.byname[name]['pivot']))
    where = {'left': joint('L_upr_arm_bind_jnt'), 'right': joint('R_upr_arm_bind_jnt'), 'neck': joint('neck_bind_jnt'),
             'hand': max((p for g in geos for p in g.P if K.dist(p, fit(hand)) < .14), key=lambda p: p[2])}
    return geos, (im, mask), where


def cape(k, W, place, where):
    """her mantle in the player's colour, with a hem of gold: it hangs from both shoulders and is blown back and to her left"""
    a, b = where['right'], where['left']
    mid = [(a[i] + b[i]) / 2.0 for i in range(3)]
    n, m = 24, 13
    rows, uvs = [], []
    for j in range(m + 1):
        f = j / float(m)
        half = .118 + .235 * f ** 1.15
        row, uv = [], []
        for i in range(n + 1):
            u = 2.0 * i / n - 1
            fold = (.003 + .024 * f) * math.sin(8.6 * u + .7 + 1.1 * f)
            x = mid[0] - .058 - .175 * f ** 1.25 + (.052 + .07 * f) * u * u + fold
            y = mid[1] + half * u + .085 * f ** 1.6
            z = mid[2] + .012 - (mid[2] - .02) * f + .11 * f * f * abs(u) ** 1.7 + (.035 * u * (1 - f) ** 3 if u > 0 else 0)
            row.append(place((x, y, z)))
            uv.append(A.uv('banner', (u + 1) / 2, f))
        rows.append(row)
        uvs.append(uv)
    k.put('cloth', F.loft(rows, uvs, W, False, 80))
    ahead = [x - y for x, y in zip(place((1.0, 0, 0)), place((0, 0, 0)))]
    look = KB.unit((ahead[0], ahead[1], .75 * TALL))
    for q in (a, b):
        c = place((q[0] + .022, q[1], q[2] + .030))
        H.crescent(k, c, look, UP, 4.6, W, n=10, thick=.34, deep=.7)
        H.ball(k, add(c, look, .6), 1.9, W, 'violet', 7, 5)


# --------------------------------------------------------------------------- the altar
class Kit(H.Kit):
    ORDER = H.Kit.ORDER[:1] + ('queen', 'veil', 'night') + H.Kit.ORDER[1:] + ('signs',)

    def material(self, name):
        b, two = self.b, 0x10 if name == 'veil' else 0
        if name == 'night':
            return b.material((0, 0x0, b.texture(A.WORK, 0, 3)), (3, 0x1, b.texture(A.WORK, 0, 3), -1, .12))
        if name == 'signs':
            return b.material((3, 0x11, b.texture(H.RUNES, 0, 3), -1, .72))
        if name not in ('queen', 'veil'):
            return H.Kit.material(self, name)
        return b.material((1 if two else 0, two, b.texture(PICTURE)), (3, two | 1, b.texture(PICTURE), -1, .12))


def mirror(k, back, z, R, tilt):
    """the mirror of the night that floats behind her as the player sees her, leaning so that it looks round: a map of the stars
    in a frame of pale stone, the wheel of signs turning before it. It is dark, so that her head and the light in her hand
    stand out on every ground"""
    a, b = math.radians(-k.turn), math.radians(tilt)
    n = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
    side = (-math.sin(a), math.cos(a), 0.0)
    up = KB.cross(n, side)
    c = (-back * math.cos(a), -back * math.sin(a), z)
    L = k.life
    r = k.limb('Mirror', L.size([(.72, 0.0), (.82, 1.05), (.86, 1.0)], [(0, 1.0), (.14, 0.0)], work=[(0, 1.0), (.5, 1.06), (1, 1.0)]), at=c)
    W, m = {r: 1.0}, 28
    P = lambda q, d, deep: tuple(c[i] + q * (math.cos(d) * side[i] + math.sin(d) * up[i]) + deep * n[i] for i in range(3))
    for s in (1, -1):                                           # a lens, its back like its face
        rows, uvs = [], []
        for f in (.006, .34, .67, 1.0):                         # the northern half of the globe's map, its pole in the middle
            rows.append([P(R * f, 2 * math.pi * i / m, s * .055 * R * (1 - f * f)) for i in range(m + 1)])
            uvs.append([A.uv('globe', i / float(m), .02 + .44 * f) for i in range(m + 1)])
        k.put('night', F.loft(rows, uvs, W, s > 0, 80))
    t = H.Tray()
    H.gild(t, [P(R * 1.02, 2 * math.pi * i / 24, 0) for i in range(24)], 2.4, W, out=n, n=m, closed=True, form=H.RIDGE)
    for g in t.parts:
        H.skinned(k, g, W, 'alabaster')
    for i in range(8):
        d = math.pi * (i / 4.0 + .125)
        o = tuple(math.cos(d) * side[j] + math.sin(d) * up[j] for j in range(3))
        H.gem(k, P(R * 1.03, d, 0), P(R * (1.15 if i % 2 else 1.10), d, 0), 3.0, W, i + 1, 5, blue=bool(i % 2))
    w = k.limb('MirrorTurn', L.turning(38000, 1, n), at=c, on=r)
    k.put('signs', K.pane(P(0, 0, .07 * R), side, up, R * 1.04, (.004, .004, .996, .996), {w: 1.0}))


def altar(figure):
    """Altar of the Queen: Azshara over a pool of the Well, a light of it in her raised hand, the mirror of the night behind her,
    a half round of arches with curtains"""
    geos, picture, where = statue(figure)
    # the portrait's camera takes in the queen, the light in her hand and the mirror. Measured on a screenshot: the game shows only
    # the middle of what the angle promises, 1 / 1.5 of it up and down and .85 of that across
    k = Kit('AltarOfTheQueen', spots(330, (92, 64, 50), (92, -64, 50), (-70, 64, 70), (190, 0, 0)), (-138, -138, 0, 138, 138, 312),
            ((383, 227, 332), (-2, 4, 237), 31), MIDDLE, [motes('Motes', (0, 0, 36), 72, 12, 'blue', 32)])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=30, late=.62): 1.0}
    H.stage(k, circle(140, 28, 180 / 28.0), 0, 14, one, R=144, rim=2.4, high=8)
    H.stage(k, circle(108, 28, 180 / 28.0), 14, 27, one, floor='stone', inner=circle(88, 28, 180 / 28.0), band='panel', rim=2.2, high=8)
    H.turned(k, 'trim', (0, 0, 0), [(90, 27.2, 1.0), (88, 28.8, .6), (85.6, 27.8, .3), (85.6, 22, 0)], one, 28, 'gold', 4.0, crease=50)
    stairs(k, 166, 137, 0, 14, 30, 3, one, wall=8, carpet=14)
    stairs(k, 127, 106, 14, 27, 26, 3, one, wall=7, carpet=14, post=None)
    H.runner(k, at(), [(137, 14.7), (127, 14.7)], 14, one)
    q = k.limb('Water', L.size([(.155, 0.0), (.16, (.2, .2, 1)), (.26, 1.0)], [(.30, 1.0), (.46, (.1, .1, 1)), (.47, 0.0)]), at=(0, 0, 24))
    H.pool(k, (0, 0, 24), 86.5, {q: 1.0}, 28)
    p = {part(k, 'Path', (0, 0, 20), 'out', .18, .26, high=20, late=.50): 1.0}
    H.course(k, 'stone', box(42, -20, 92, 20), [(0, 18, None), (0, 27, None)], p)
    H.course(k, 'trim', box(42, -20, 92, 20), [(-.4, 26.6, 1.0), (1.4, 27.6, .6), (.6, 29, .3), (-2.4, 28.6, 0)], p, 'gold', 90.0)
    k.put('paving', K.flat([(42, -18, 28.4), (92, -18, 28.4), (92, 18, 28.4), (42, 18, 28.4)], [(0, 0), (.39, 0), (.39, .28), (0, .28)], p, UP))
    H.runner(k, at(), [(107, 28.9), (54, 29.1)], 14, p)
    # the island and the queen
    I = {part(k, 'Island', (0, 0, 20), 'up', .20, .32, high=50, late=.40): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(43, 20, 1.0), (49, 29, .55), (57, 38, .05)], I, 20, 'lotus', .8, crease=60)
    H.stage(k, circle(56, 20, 9), 37, 43, I, band=None, wall='stone', R=59, rim=2.2, foot=False)
    H.stage(k, circle(45, 20, 9), 43, 60, I, band='panel', wall='stone', rim=2.0, high=9)
    foot = (0.0, 0.0, 60.8)
    b = part(k, 'Queen', foot, 'up', .34, .56, high=170, late=.22, topple=((0, 1, 0), 24))
    a = math.radians(TURN)
    place = lambda v: (foot[0] + TALL * (v[0] * math.cos(a) - v[1] * math.sin(a)), foot[1] + TALL * (v[0] * math.sin(a) + v[1] * math.cos(a)), foot[2] + TALL * v[2])
    turned = lambda v: (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])
    for g in geos:
        g = g.copy()
        g.P, g.N, g.W = [place(v) for v in g.P], [turned(v) for v in g.N], [{b: 1.0} for _ in g.P]
        k.put('veil' if g.sheer else 'queen', g)
    cape(k, {b: 1.0}, place, where)
    c = add(place(where['hand']), (0.0, 0.0, 13.0))
    glow(k, 'WellLight', c, 9.4, .84, 0, 'violet', 1.4, 4.6, 2600)
    halo_ring(k, 'LightRing', c, (.25, .1, 1), 16.5, 1.2, .86, 0, 1, 4, stones=3, blue=True)
    # what stands behind her
    mirror(k, 76, 200, 66, 30)
    # the arches with their curtains
    a0, a1, n = 96, 264, 7
    C = {part(k, 'Arches', (0, 0, 14), 'up', .26, .46, high=120, late=.30): 1.0}
    path = arc(120, a0, a1, n)[::-1]
    H.arcade(k, path, 14, 80, 100, 108, C, 4.4, False, 8, thick=6, both=True, arch=10, bead=1.4)
    H.entablature(k, arc(119, a0, a1, 2 * n)[::-1], 108, C, 9, closed=False, inside=6, twosided=True)
    for i, (x, y) in enumerate(path):
        H.spike(k, (x, y, 119), 34 if 0 < i < n else 46, C, 3.2, 'gem' if i % 2 else 'star')
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n
        if i != n // 2:
            flag(k, 'Curtain%d' % (i + 1), at(polar(116, a, 99), a + 180), 36, 66, C, tail=0.0)
    y = {part(k, 'Trim', (0, 0, 14), 'up', .66, .76, high=60, late=.40): 1.0}
    for i, (r_, a) in enumerate(((122, 42), (122, -42), (122, 78), (122, -78))):
        brazier(k, 'Brazier%d' % (i + 1), polar(r_, a, 14), y, .80 + .02 * i, r=10.0, h=24.0)
    for i, a in enumerate((60, -60)):
        H.cypress(k, polar(124, a, 13), 64, 12, y, i + 1)
    for i in range(6):
        a = 110 + 28 * i
        H.cypress(k, polar(132, a, 13), 84 + 8 * (i % 2), 11, y, i + 3)
    circle_of_signs(k, 176)
    return k.finish(), {PICTURE: picture}
