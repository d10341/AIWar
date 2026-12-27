"""The Naga's units and heroes out of Reforged models (user 2026-12-24: "take the units as they are" from the Reforged map with
its Naga, High Elves and Nerubians, and from the folder E:\\War3\\Model\\Naga). The map itself plays with the game's own HD Naga,
which only a Reforged installation has; their bodies are met again in these community models, which are built on them:

  VictorZ             Hero Naga Royal Guard (four colours): the HD Myrmidon - here Myrmidon, Slavemaster, Royal Guard
  Mr Ogre man         Naga lord: High Warlord Naj'entus, Coral Gardener
  Varendis            Queen Azshara, empress of Nazjatar: the HD Siren - here Siren, Lady Vashj, the statue of the altar
  the map             Queen Azshara, the Waverider and her steed (the Couatl), Sharkray, Mind Flayer

What a model borrows from the game (pictures 1.31 does not have) is painted here from its form; weapons, fins, shells and
snakes that no model has are made in rf_gear.

being(key) -> (model bytes, {archive path: BLP bytes})"""
import math
import os

import kitbash as KB
import rf_gear as G
import rf_kit as K
import rf_map
import texatlas as TA

IMP = 'war3mapImported\\Naga\\'
GUARD = rf_map.NAGA + r'\Unit\Hero Naga Royal Guard Reforged\Hero Naga %s\HeroNagaRoyalGuard_%s_Reforged.mdx'
LORD = rf_map.NAGA + r'\Unit\Naga lord (Najentus)'
QUEEN = rf_map.NAGA + r'\Hero\Queen Azshara empress of Nazjatar\naga queen azshara.mdx'
add, sub, mix = G.add, G.sub, G.mix
F_step = G.F.step


SHAFT = [(0, (10, 14, 18)), (70, (34, 52, 60)), (128, (74, 98, 104)), (185, (138, 160, 158)), (255, (226, 236, 222))]
SEA = [(0, (6, 16, 22)), (60, (20, 50, 58)), (120, (50, 102, 104)), (180, (112, 162, 148)), (255, (216, 238, 210))]
# a wing: what stands out (its bones) is blue, the skin between them orange
WING = [(0, (24, 10, 8)), (70, (96, 40, 18)), (120, (188, 96, 30)), (158, (240, 160, 60)), (188, (92, 122, 104)), (215, (44, 100, 104)), (255, (170, 216, 200))]
PEARL = [(0, (66, 54, 74)), (90, (158, 138, 160)), (150, (222, 206, 214)), (205, (250, 240, 236)), (255, (255, 255, 255))]


# --------------------------------------------------------------------------- the men: Myrmidon, Slavemaster, Royal Guard
def _axis(hd, i):
    """the two ends of a long part (from back to front)"""
    P = hd.part(i).geo.P
    a, b = min(P), max(P)
    d = KB.unit(sub(b, a))
    c = tuple(sum(p[k] for p in P) / len(P) for k in range(3))
    t = [KB.dot(sub(p, c), d) for p in P]
    return add(c, d, min(t)), add(c, d, max(t)), d


def _trident(hd, W):
    """the head of a trident on the shaft of the guard's glaive"""
    _, q, d = _axis(hd, 5)
    up = KB.unit(sub((0, 0, 1), tuple(d[2] * x for x in d)))
    s = G.Shop(W)
    q = add(q, d, -6)
    s.rod([add(q, d, -8), add(q, d, 9)], lambda f: 3.4 + .9 * math.sin(math.pi * f), 'gold', 12, 6)
    for x in (-7, 1, 8):
        s.ring(add(q, d, x), d, 3.9, .9, 'gold', 14, 6)
    s.blade(add(q, d, 6), add(q, d, 74), up, 13, 5.0, 'steel', lambda f: (.36 if f < .30 else .36 + .64 * F_step(.30, .42, f)) * (1 - max(0, (f - .46) / .54)) ** .8, 16)
    for h in (-1, 1):
        a = [add(q, d, 7), add(add(q, d, 12), up, 9 * h), add(add(q, d, 21), up, 17 * h), add(add(q, d, 34), up, 19 * h), add(add(q, d, 44), up, 17.5 * h)]
        s.rod(a, lambda f: 2.5 - .7 * f, 'gold', 9, 12)
        s.blade(a[-1], add(add(q, d, 71), up, 14 * h), up, 9, 3.6, 'steel', None, 9, 1.2 * h)
        s.spike(add(add(q, d, 45), up, 17.5 * h), add(add(q, d, 36), up, 27 * h), 2.2, 'steel', 6, add((0, 0, 0), d, 1.5))      # its barb
        s.ring(a[-1], d, 2.6, .8, 'gold', 10, 6)
    return s.done((256, 256), 3)


def _catcher(hd, W):
    """what the Slavemaster takes his slaves with: a collar of iron on a pole, spikes inside, and an open shackle on a chain"""
    _, q, d = _axis(hd, 5)
    up = KB.unit(sub((0, 0, 1), tuple(d[2] * x for x in d)))
    side = KB.cross(d, up)
    s = G.Shop(W)
    q = add(q, d, -6)
    s.rod([add(q, d, -9), add(q, d, 12)], lambda f: 3.5 + 1.1 * f, 'bronze', 12, 5)
    for x in (-8, 0, 9):
        s.ring(add(q, d, x), d, 4.2, 1.0, 'steel', 14, 6)
    c, r = add(q, d, 34), 22.0
    s.ring(c, side, r, 2.7, 'steel', 26, 8, 34, 326, ref=d)                 # open in front
    for deg in (52, 84, 116, 148, 180, 212, 244, 276, 308):
        t = math.radians(deg)
        w = tuple(d[k] * math.cos(t) + KB.cross(side, d)[k] * math.sin(t) for k in range(3))
        s.spike(add(c, w, r), add(c, w, r - 9), 1.9, 'bone', 6)
        if deg not in (180,):
            s.spike(add(c, w, r + 1), add(add(c, w, r + 9), d, 3), 2.0, 'steel', 6)
    for h in (-1, 1):                                                       # the horns that guide a neck into it
        t = math.radians(34 * h)
        w = tuple(d[k] * math.cos(t) + KB.cross(side, d)[k] * math.sin(t) for k in range(3))
        s.rod([add(c, w, r), add(add(c, w, r + 7), d, 5), add(add(c, w, r + 10), d, 18)], lambda f: 2.7 * (1 - f) ** .7, 'steel', 8, 7)
    p = add(q, d, -2)
    e = add(p, (0, 0, -1), 34)
    s.chain(add(p, (0, 0, -1), 3), e, 7.0, 1.0, 'steel')
    s.ring(add(e, (0, 0, -1), 7), (0, 1, 0), 7.5, 1.5, 'steel', 18, 6, 20, 340, ref=(0, 0, -1))
    return s.done((256, 256), 5)


def _guard(key, name, colour, wear, weapon=None, cap=512, change=None, extra=None, share=.62):
    """one of the men. wear: the numbers of the parts he has on"""
    hd = K.HD(GUARD % ({'BlueYellow': 'Blue_Yellow', 'GreenYellow': 'Green_Yellow', 'PurpleGreen': 'Purple-Green', 'BlackBlue': 'Royal Guard Reforged'}[colour], colour))
    b = K.Body(hd, IMP, name, share=share)
    for i in wear:
        g = hd.part(i).geo
        if i == 5:
            b.wear(i, 'shaft', K.bake([g], SHAFT, 128, 2, grain=.16, form=1.5, level=.44))
        elif i == 7:
            b.wear(i, 'chain', K.bake([g], K.STEEL, 128, 4))
        elif i in (10, 13):
            both = [hd.part(j).geo for j in (10, 13) if j in wear]
            if 'cloth' not in b.pics:
                b.material('cloth', *K.cloth(both, 128, form=1.3, bands=lambda p, n: .13 * math.sin(p[2] * 1.15 + p[0] * .5)))
            b.wear(i, 'cloth', flags=K.TWO_SIDED, filter_=0)
        elif i == 6:
            b.wear(i, 'pauldron', cap=256)
        elif i == 9:
            b.wear(i, 'blade', cap=256)
        elif i == 11:
            b.wear(i, 'mask', cap=256)
        else:
            b.wear(i, 'body', cap=cap, change=change)
    W = {hd.m.byname['weapon_bind_jnt']['id']: 1.0}
    if weapon:
        g, pic = weapon(hd, W)
        b.material('weapon', *pic)
        b.add(g, 'weapon')
    if extra:
        extra(b, hd)
    return b


def myrmidon():
    return _guard('myrmidon', 'Myrmidon', 'GreenYellow', (0, 1, 12, 3, 8, 13, 10, 5), _trident)


def slavemaster():
    return _guard('slavemaster', 'Slavemaster', 'PurpleGreen', (0, 1, 12, 2, 3, 4, 7, 8, 10, 13, 5), _catcher)


def royalguard():
    return _guard('royalguard', 'RoyalGuard', 'BlueYellow', (0, 1, 12, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13))


# --------------------------------------------------------------------------- the Naga lord: Naj'entus, Coral Gardener
def najentus():
    hd = K.HD(LORD + r'\Naga lord (Najentus)\naga lord.mdx', LORD)
    b = K.Body(hd, IMP, 'Najentus', share=.85)
    for p in hd.parts:
        if p.hd:
            b.wear(p, 'body', size=(512, 512), colour=1.12, cut=True)
    b.halo(90)
    return b


def _coralled(im):
    """the red lord as a gardener of the reefs: a blue-green hide, fins and frills of coral"""
    im = K.dye(im, [(0, (4, 14, 20)), (60, (12, 62, 74)), (110, (30, 118, 122)), (160, (96, 176, 158)), (255, (222, 244, 214))], hue=(330, 26), sat=(90, 255), soft=26)
    return K.dye(im, [(0, (40, 8, 22)), (70, (146, 40, 62)), (120, (226, 92, 92)), (180, (255, 162, 132)), (255, (255, 226, 200))], hue=(42, 95), sat=(95, 255), soft=20)


CORAL = [(0, (52, 10, 24)), (70, (160, 44, 60)), (128, (232, 98, 92)), (185, (255, 164, 136)), (255, (255, 232, 212))]


def _branch(s, base, way, long_, r, rnd, depth=0):
    """a branch of coral and what grows out of it"""
    tip = add(base, way, long_)
    side = KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, .6)))
    m = add(mix(base, tip, .5), side, long_ * .12)
    s.rod([base, m, tip], lambda f: r * (1.0 - .45 * f) + (.35 * r * max(0.0, (f - .8) / .2)), 'coral', 6, 5)
    s.ball(tip, r * .78, 'coral', 6, 4)
    if depth < 2:
        for f in ((.45, .8) if depth == 0 else (.6,)):
            d = KB.unit(add(way, KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.1, .8))), .85))
            _branch(s, mix(base, tip, f), d, long_ * .56, r * .66, rnd, depth + 1)


def gardener():
    import random
    hd = K.HD(LORD + r'\Naga lord - no hero glow\naga lordnoglow.mdx', LORD)
    b = K.Body(hd, IMP, 'CoralGardener', share=.6)
    for p in hd.parts:
        if p.hd:
            b.wear(p, 'body', cap=512, change=_coralled, cut=True)
    # living coral on his back and shoulders
    s, rnd = G.Shop({}, {'coral': (CORAL, 1.1, .22, None), 'shell': (PEARL, 1.0, .08, G.rings(9, .10))}), random.Random(7)
    at = lambda n: hd.m.byname[n]
    geo = hd.parts[0].geo
    def skin(x, y, z):
        """the place of the hide nearest to a point, and what carries it"""
        i = min(range(len(geo.P)), key=lambda i: sum((a - b_) ** 2 for a, b_ in zip(geo.P[i], (x, y, z))))
        return geo.P[i], geo.N[i], geo.W[i]
    chest = at('bone_chest')['pivot']
    for x, y, z, way, l, r in ((-34, 22, 34, (-.55, .35, .8), 30, 3.6), (-34, -22, 34, (-.55, -.35, .8), 27, 3.4), (-40, 0, 20, (-.9, .1, .5), 24, 3.2),
                               (-22, 40, 32, (-.2, .6, .85), 22, 2.9), (-22, -40, 32, (-.25, -.6, .85), 24, 3.0), (-42, 14, -4, (-.95, .3, .25), 17, 2.6),
                               (-42, -14, -4, (-.95, -.3, .25), 18, 2.6)):
        p, n, w = skin(chest[0] + x, chest[1] + y, chest[2] + z)
        s.W = w
        _branch(s, add(p, n, -1.5), KB.unit(way), l, r, rnd)
    g, pic = s.done((256, 256), 9)
    b.material('coral', *pic)
    b.add(g, 'coral')
    return b


# --------------------------------------------------------------------------- out of the map
def sharkray():
    hd = K.HD('sharkray_reforged.mdx')
    b = K.Body(hd, IMP, 'Sharkray')
    for p in hd.parts:
        b.wear(p, 'body', cap=512, colour=1.1, gain=1.06)
    return b


EYE = [(0, (30, 6, 8)), (90, (190, 70, 18)), (150, (255, 176, 48)), (200, (255, 236, 130)), (255, (255, 255, 236))]


def mindflayer():
    hd = K.HD('mindbender.mdx')
    b = K.Body(hd, IMP, 'MindFlayer')
    b.wear(0, 'body', cap=512, gain=1.28, colour=1.18)
    g, eye = hd.part(1).geo, hd.m.byname['eye_bind_jnt']['id']
    ball = KB.pick(g, lambda c, t: all(g.W[i].get(eye, 0) > .5 for i in t))
    lids = KB.pick(g, lambda c, t: not all(g.W[i].get(eye, 0) > .5 for i in t))
    c = tuple((min(p[k] for p in ball.P) + max(p[k] for p in ball.P)) / 2 for k in range(3))
    way = KB.unit((1.0, 0.0, -.10))
    def look(u, v, p):
        a = math.degrees(math.acos(max(-1.0, min(1.0, KB.dot(KB.unit(sub(p, c)), way)))))
        return -.55 if a < 13 else .06 + .10 * math.sin(math.atan2(p[1] - c[1], p[2] - c[2]) * 14) if a < 33 else -.42 if a < 38 else .40
    ball.UV = [((p[1] - c[1]) / 16.0 + .5, (p[2] - c[2]) / 16.0 + .5) for p in ball.P]      # seen from in front
    ball.pattern = look
    b.material('eye', *K.bake([ball], EYE, 128, 3, form=.25, grain=.05, level=.56))
    b.add(ball, 'eye', geoa=1)
    lids.stops = [(0, (12, 6, 26)), (80, (48, 26, 82)), (140, (92, 52, 128)), (255, (196, 150, 214))]
    b.wear(1, 'lids', K.bake([lids], lids.stops, 128, 4, form=1.2, grain=.18), geo=lids, filter_=0, flags=K.TWO_SIDED)
    return b


def _steed(b, hd, head='head'):
    """the winged serpent of the Waverider: its hide and fins are painted, head, wings and collar are not in the map"""
    b.wear(0, 'mount', cap=512, colour=1.15, gain=1.1)
    for i in (6, 7):
        b.wear(i, 'fin', cap=256, colour=1.12)
    g = hd.part(4).geo
    frill = lambda c, t: KB.dot(sub(c, (66.0, 0.0, 180.0)), (-.62, 0.0, .78)) > 5.5
    skull, crest = KB.pick(g, lambda c, t: not frill(c, t)), KB.pick(g, frill)
    crest.stops, crest.form = WING, 1.6
    pic = K.bake([skull, crest], SEA, 256, 3, form=1.35, grain=.16, far=.06)
    b.wear(4, 'head', pic, geo=KB.join(skull, crest), filter_=0, flags=K.TWO_SIDED)
    def rim(u, v, p, l):
        r = math.sqrt((p[0] - 20) ** 2 + (abs(p[1]) - 6) ** 2 + (p[2] - 122) ** 2)
        return .95 * F_step(43, 46, r) * (1 - F_step(.68, .74, l))
    b.wear(8, 'wing', K.bake([hd.part(8).geo], WING, 256, 5, form=1.7, grain=.12, far=.05, level=.50, team=rim), filter_=0, flags=K.TWO_SIDED)


def waverider():
    hd = K.HD('waverider1.mdx')
    b = K.Body(hd, IMP, 'Waverider', share=.62)
    _steed(b, hd)
    for i in (2, 3):
        b.wear(i, 'rider', cap=512, colour=1.12, gain=1.1)
    gold = [hd.part(i).geo for i in (5, 12, 14, 15, 20)]
    for i, tag, stops, size in ((5, 'collar', K.GOLD, 128), (12, 'crest', K.GOLD, 64), (14, 'rings', K.GOLD, 128), (15, 'bridle', K.GOLD, 64), (20, 'strap', K.GOLD, 64),
                                (18, 'barding', SHAFT, 128), (16, 'reins', K.LEATHER, 64), (10, 'shells', PEARL, 128), (21, 'tongue', CORAL, 64)):
        b.wear(i, tag, K.bake([hd.part(i).geo], stops, size, i, form=1.3), filter_=0, flags=K.TWO_SIDED)
    b.material('cloth', *K.cloth([hd.part(19).geo], 128, form=1.4))
    b.wear(19, 'cloth', filter_=0, flags=K.TWO_SIDED)
    for i, tag, cap in ((9, 'mace', 256), (11, 'shield', 256), (13, 'armor', 256), (17, 'pauldron', 256)):
        b.wear(i, tag, cap=cap)
    # a cuirass of scales over her breast
    body = hd.part(2).geo
    inside = lambda p, n: 176.5 < p[2] < 190.5 and -9.5 < p[0] < 11 and abs(p[1]) < 8.6 - .28 * max(0.0, p[2] - 185)
    s = K.shell(body, inside, .75, 10, 1, lambda p: (math.atan2(p[1], p[0]) / (2 * math.pi) + .5, (190.5 - p[2]) / 14.0))
    s.pattern = G.scales(9, 26, .20)
    b.material('mail', *K.bake([s], K.GOLD, 256, 4, grain=.05))
    b.add(s, 'mail', K.TWO_SIDED, geoa=s.geoa)
    b.halo(95, 4.0, hd.m.byname['mount_pelvis_bind_jnt']['id'])
    return b


# --------------------------------------------------------------------------- the women: Siren, Lady Vashj, the statue
def _hue(im, turn, sat=1.0, val=1.0, hue=(0, 360), smin=0):
    """the colours of a picture turned by `turn` degrees (those of the given hues)"""
    from PIL import Image
    h, s, v = im.convert('RGB').convert('HSV').split()
    t = int(turn / 360.0 * 256)
    new = Image.merge('HSV', (h.point([(i + t) % 256 for i in range(256)]), s.point([min(255, int(i * sat)) for i in range(256)]),
                              v.point([min(255, int(i * val)) for i in range(256)]))).convert('RGB')
    lo, hi = [int(x / 360.0 * 255) for x in hue]
    m = h.point([255 if (lo <= i <= hi if lo <= hi else i >= lo or i <= hi) else 0 for i in range(256)])
    if smin:
        m = K._pil()[1].multiply(m, s.point([255 if i > smin else 0 for i in range(256)]))
    out = Image.composite(new, im.convert('RGB'), m).convert('RGBA')
    out.putalpha(im.getchannel('A'))
    return out


def _panels(im):
    """the ivory fields of the empress' hip plates: they take the player's colour"""
    from PIL import Image, ImageFilter
    h, s_, v = im.convert('RGB').convert('HSV').split()
    m = K._pil()[1].multiply(s_.point([255 if i < 62 else max(0, 255 - (i - 62) * 12) for i in range(256)]), v.point([0 if i < 92 else min(255, (i - 92) * 7) for i in range(256)]))
    W, H = im.size
    out = Image.new('L', im.size, 0)
    q = (int(.415 * W), int(.625 * H), int(.81 * W), int(.885 * H))
    out.paste(m.crop(q), q[:2])
    return out.filter(ImageFilter.GaussianBlur(.7)).point([int(i * .94) for i in range(256)])


def _woman(name, body, face, hair, wear=(0, 1, 5, 7, 8, 9, 10), plates=K.GOLD, size=(256, 512), share=1):
    """Varendis' empress in other colours. body, face, hair: functions of their pictures"""
    hd = K.HD(QUEEN)
    b = K.Body(hd, IMP, name, share=share)
    for i, tag, change, c in ((0, 'body', body, 512), (7, 'body', body, 512), (8, 'body', body, 512), (5, 'face', face, 512), (1, 'hair', hair, 256), (6, 'hair', hair, 256),
                              (9, 'staff', None, 256), (10, 'eyes', None, 128)):
        if i in wear:
            b.wear(i, tag, geo=_crest(b, hd.part(i), change) if tag == 'body' else None, cap=c, size={'body': size, 'face': (256, 256)}.get(tag), change=change,
                   colour=1.12, gain=1.12, his=_panels if tag == 'body' else None)
    for i in (2, 3, 4):
        if i in wear:
            b.wear(i, 'plate%d' % i, K.bake([hd.part(i).geo], plates, 128, i, form=1.3), filter_=0, flags=K.TWO_SIDED)
    return b


def _crest_skin(hd, part):
    """(the skin between the spines of a woman's crest, whose ragged edge its author cut into the picture, or None; the rest of the part)"""
    im, g = hd.find(part.maps['diffuse']), part.geo
    if im is None or im.mode != 'RGBA':
        return None, g
    a, (w, h) = im.getchannel('A').load(), im.size
    hole = []
    for t in g.T:
        at = [[sum(k * g.UV[i][c] for k, i in zip(q, t)) for c in (0, 1)] for q in ((1 / 3., 1 / 3., 1 / 3.), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8))]
        hole.append(any(a[int((u % 1.0) * w) % w, int((v % 1.0) * h) % h] < 150 for u, v in at))
    seen, up = {}, list(range(len(g.T)))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for i, t in enumerate(g.T):
        for j in t:
            up[root(i)] = root(seen.setdefault(tuple(round(c * 20) for c in g.P[j]), i))
    some = {}
    for i in range(len(g.T)):
        some.setdefault(root(i), []).append(i)
    skin = {i for q in some.values() if sum(hole[i] for i in q) > .03 * len(q) for i in q if hole[i]}
    if not skin:
        return None, g

    def only(want):
        o = g.copy()
        o.T = [t for i, t in enumerate(g.T) if (i in skin) == want]
        return KB.tidy(o)
    return only(True), only(False)


def _edged(pic):
    """a picture with holes whose colours reach past their edge: no dark rim where the game smooths it"""
    from PIL import ImageFilter
    whole = pic.getchannel('A').point([255 if i > 127 else 0 for i in range(256)])
    out = TA.bleed(pic.convert('RGB').convert('RGBA'), whole.filter(ImageFilter.MinFilter(3)))
    out.putalpha(pic.getchannel('A'))
    return out


def _crest(b, part, change=None):
    """the skin of a crest leaves the mesh of the body and is drawn cut out, under a picture of its own: the body needs the alpha of
    theirs for the player's colour. Returns the rest of the part"""
    fins, rest = _crest_skin(b.hd, part)
    if fins is None:
        return rest
    size = (512, 1024)
    u, v = [[p[c] for p in fins.UV] for c in (0, 1)]
    box = (int(min(u) * size[0]) - 3, int(min(v) * size[1]) - 3, int(max(u) * size[0]) + 4, int(max(v) * size[1]) + 4)
    if 'fins' not in b.pics:
        pic, _ = K.paint(b.hd, part, size=size, change=change, colour=1.12, gain=1.12, plain=False)
        b.material('fins', K.fit(_edged(pic.crop(box)), (128, 256)), False, 1, K.TWO_SIDED)
    fins.UV = [((x * size[0] - box[0]) / float(box[2] - box[0]), (y * size[1] - box[1]) / float(box[3] - box[1])) for x, y in fins.UV]
    b.add(fins, 'fins', K.TWO_SIDED, 1, getattr(part.geo, 'geoa', None))
    return rest


def _ramped(ramp, hue, sat=(60, 255), soft=22, **kw):
    return lambda im: K.dye(im, ramp, hue=hue, sat=sat, soft=soft, **kw)


def _snakes(b, hd, tris=6):
    """the snakes that are Lady Vashj's hair"""
    head, chest = hd.m.byname['bone_head'], hd.m.byname['bone_chest']
    c = add(head['pivot'], (-3.0, 0, 7.5))
    green = [(0, (8, 18, 8)), (60, (34, 58, 20)), (120, (92, 118, 36)), (180, (176, 178, 74)), (255, (246, 238, 168))]
    s = G.Shop({head['id']: 1.0}, {'snake': (green, 1.0, .10, G.scales(26, 5, .20)), 'tongue': (CORAL, .6, .05, None)})
    import random
    rnd = random.Random(11)
    n = 0
    for ring_, (up, count, l, r) in enumerate(((.62, 5, 30, 1.75), (.18, 7, 38, 1.9), (-.24, 6, 44, 1.85))):
        for i in range(count):
            a = math.radians(78 + (204.0 * (i + .5) / count))              # round the back of the skull, from ear to ear
            out = KB.unit((math.cos(a), math.sin(a), up))
            p = add(c, (out[0] * 9.5, out[1] * 9.0, out[2] * 9.0))
            q = add(add(p, out, l * .26), (0, 0, 1), l * (.10 if up > 0 else -.04))
            w = add(add(q, (out[0], out[1], 0), l * .20), (0, 0, -1), l * (.22 + .10 * ring_))
            side = KB.unit((-out[1], out[0], 0))
            v = add(add(add(w, (out[0], out[1], 0), l * .06), side, (rnd.random() - .5) * l * .30), (0, 0, -1), l * .26)
            e_ = add(add(add(v, (out[0], out[1], 0), l * .20), side, (rnd.random() - .5) * l * .24), (0, 0, 1), l * .05)
            line = G.F.even(G.F.curve([p, q, w, v, e_], 16), 12)
            wave = b.sway('Snake%d_' % n, head['id'], line, 3, 6.0, 2300 + 200 * (n % 4), KB.unit(add(side, (0, 0, .7))), .9, n * 1.7)
            s.snake(line, r, 'snake', True, wave, 12, 7)
            n += 1
    g, pic = s.done((256, 256), 3)
    b.material('snakes', *pic)
    b.add(g, 'snakes')


def _bow(b, hd):
    """a bow of coral and gold where the empress has her staff: it aims along it"""
    n = hd.m.byname
    W = {n['weapon_bind_jnt']['id']: 1.0}
    c = add(n['weapon_bind_jnt']['pivot'], (10.0, 0, 0))
    x, z = (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
    s = G.Shop(W, {'coral': (CORAL, 1.1, .16, None), 'grip': (K.LEATHER, .9, .12, G.folds(6)), 'fin': FIN, 'string': ([(0, (150, 210, 220)), (255, (240, 255, 255))], .4, .02, None),
                   'ice': ([(0, (30, 110, 170)), (128, (110, 206, 240)), (255, (240, 255, 255))], .8, .14, None)})
    at = lambda f, h: add(add(c, x, f), z, h)
    for h in (1, -1):
        s.rod([at(0, 5 * h), at(6, 20 * h), at(4, 36 * h), at(-8, 50 * h), at(-15, 58 * h), at(-12, 66 * h)], lambda f: 2.7 * (1 - f) ** .5 + .55, 'gold', 9, 18, up=(0, 1, 0), wide=.8)
        for q, (f0, f1, l) in enumerate(((8, 18, 11), (8, 27, 12), (4, 37, 10), (-3, 45, 8))):
            s.spike(at(f0 - 1, f1 * h), at(f0 + l, (f1 + 5) * h), 2.0, 'coral', 6, (0, 0, 1.4 * h))
        s.ring(at(3, 11 * h), KB.unit((6, 0, 15 * h)), 3.0, 1.1, 'coral', 12, 6)
        s.rod([at(-15.5, 58 * h), at(-17, 0)], .32, 'string', 4, 1)
    s.rod([at(-1, -7), at(1, 0), at(-1, 7)], 2.7, 'grip', 9, 5)
    # an arrow of ice on the string
    s.rod([at(-17, 0), at(22, 0)], .55, 'ice', 5, 1)
    s.blade(at(20, 0), at(34, 0), (0, 0, 1), 6.0, 2.2, 'ice', None, 6)
    g, pic = s.done((256, 256), 6)
    b.material('bow', *pic)
    b.add(g, 'bow', K.TWO_SIDED)
    # and a quiver on her back
    chest = n['bone_chest']
    k = add(chest['pivot'], (-11.0, 3.0, 9.0))
    s = G.Shop({chest['id']: 1.0}, {'coral': (CORAL, 1.1, .16, None), 'hide': (K.LEATHER, .9, .12, G.scales(9, 7, .16)), 'ice': ([(0, (30, 110, 170)), (128, (110, 206, 240)), (255, (240, 255, 255))], .8, .14, None)})
    d = KB.unit((-.18, .52, .84))
    s.rod([add(k, d, -20), add(k, d, 14)], lambda f: 3.4 + 1.4 * f, 'hide', 12, 6)
    for f in (-19, -3, 13):
        s.ring(add(k, d, f), d, 3.5 + 1.4 * (f + 20) / 34.0, .9, 'gold', 14, 6)
    for i in range(6):
        a = 2 * math.pi * i / 6
        o = (2.3 * math.cos(a), 2.3 * math.sin(a) * .8, 0)
        p, q = add(add(k, d, 12), o), add(add(k, d, 23 + 2 * (i % 2)), o, 1.5)
        s.rod([p, q], .42, 'ice', 5, 1)
        s.spike(add(q, d, -5), add(q, d, 2), 1.5, 'coral', 4)
    g, pic = s.done((128, 128), 6)
    b.material('quiver', *pic)
    b.add(g, 'quiver')


VIOLET = [(0, (10, 8, 34)), (60, (38, 34, 98)), (110, (78, 72, 158)), (165, (142, 138, 210)), (255, (232, 228, 250))]
LILAC = [(0, (28, 18, 52)), (70, (88, 74, 132)), (128, (154, 140, 194)), (185, (210, 200, 232)), (255, (250, 246, 255))]
ORCHID = [(0, (40, 4, 40)), (70, (138, 20, 112)), (128, (222, 66, 156)), (185, (255, 142, 178)), (255, (255, 226, 214))]


def siren():
    """the empress' kin in violet, without crown of hair and staff"""
    def body(im):
        im = K.dye(im, ORCHID, hue=(2, 48), sat=(140, 255), soft=14)             # the fins of the head; gold and hide are paler
        return K.dye(im, VIOLET, hue=(150, 215), sat=(20, 255), soft=20)
    b = _woman('Siren', body, _ramped(LILAC, (150, 230), (10, 255)), None, (0, 2, 3, 4, 5, 7, 8), PEARL, share=.52)
    return b


def vashj():
    same = lambda im: im
    b = _woman('LadyVashj', same, same, same, (0, 2, 3, 4, 5, 7, 8), size=(512, 512), share=.62)
    _snakes(b, b.hd)
    _bow(b, b.hd)
    b.halo(95)
    return b


def azshara():
    hd = K.HD('NagaQueenAzsharaReforged.mdx')
    b = K.Body(hd, IMP, 'QueenAzshara', share=.68)
    for p in hd.parts:
        n = p.maps['diffuse'].lower()
        if p.i in (4, 7):
            b.wear(p, 'jewel%d' % p.i, K.bake([p.geo], K.GOLD, 128, p.i, form=1.3), filter_=0, flags=K.TWO_SIDED)
        elif 'main' in n:
            b.wear(p, 'gear', cap=512, colour=1.1, gain=1.1)
        elif 'head' in n:
            b.wear(p, 'head', cap=512)
        else:
            b.wear(p, 'body', geo=_crest(b, p), size=(512, 512), colour=1.12, gain=1.06, his=_panels)
    b.halo(100)
    # only what a hero does: the scenes of its author's films stay out
    b.after.append(lambda d: K.without(d, lambda n: n.startswith(('Cinematic', 'Spell Ready', 'Stand Channel Throw', 'Stand Ready', 'Spell Throw Swim', 'Stand Channel Swim', 'Attack Swim 2'))))
    return b


JADE = [(0, (22, 62, 62)), (50, (62, 136, 124)), (105, (126, 196, 174)), (170, (196, 234, 212)), (255, (250, 255, 244))]


def statue(tris=8400):
    """the empress in jade and gold for the Altar of the Depths: ({name: shape}, {name: (path, picture)}, the place of the light on
    her staff), as she stands with it; her own size, her feet at 0, 0, 0"""
    from PIL import Image
    hd = K.HD('NagaQueenAzsharaReforged.mdx')
    mats = KB.pose(hd.m, 'Stand', .3)
    share = tris / float(sum(len(p.geo.T) for p in hd.parts))

    def jade(im):
        rgb = im.convert('RGB')
        h, s_, v = rgb.convert('HSV').split()
        on = lambda c, lo, hi, soft: c.point([max(0, int(255 * (1 - max(lo - i, i - hi, 0) / float(soft)))) for i in range(256)])
        m = K._pil()[1].multiply(on(h, 8, 44, 6), on(s_, 105, 255, 30))
        out = Image.composite(K.TA.ramp(rgb.convert('L'), K.GOLD), K.TA.ramp(rgb.convert('L'), JADE), m).convert('RGBA')
        out.putalpha(im.getchannel('A'))
        return out
    shapes, pics = {}, {}
    jewels = [p.geo for p in hd.parts if p.i in (4, 7)]
    for p in hd.parts:
        n = p.maps['diffuse'].lower()
        tag = 'staff' if p.i == 2 else 'jewel' if p.i in (4, 7) else 'gear' if 'main' in n else 'head' if 'head' in n else 'body'
        if p.i == 2:
            tag = 'gear'
        fins, rest = _crest_skin(hd, p) if tag == 'body' else (None, p.geo)
        g = KB.skin(rf_lod_(rest, max(90, int(len(rest.T) * share))), mats)
        if tag not in pics:
            if tag == 'jewel':
                im = K.bake(jewels, K.GOLD, 128, 4, form=1.3)[0]
            elif tag == 'gear':
                im = K.paint(hd, p, size=(256, 256), colour=1.1, gain=1.1, plain=False)[0]
            else:
                im = K.paint(hd, p, cap=256, size=(256, 256) if tag == 'body' else None, change=jade, detail=.6, gain=1.16, plain=False)[0]
            pics[tag] = (IMP + 'AltarQueen_%s.blp' % tag, _edged(im) if tag == 'body' else im)
        shapes.setdefault(tag, []).append(g)
        if fins is not None:                                    # cut out: the same picture, its holes left open
            shapes.setdefault('crest', []).append(KB.skin(fins, mats))
            pics['crest'] = pics['body']
    staff = KB.skin(hd.parts[2].geo, mats)
    top = [q for q in staff.P if 212 < q[2] < 236]
    light = tuple(sum(q[i] for q in top) / len(top) for i in range(3))
    return {t: KB.join(*gs) for t, gs in shapes.items()}, pics, light


def couatl():
    hd = K.HD('waverider1.mdx')
    b = K.Body(hd, IMP, 'Couatl', share=.72)
    _steed(b, hd)
    b.after.append(lambda d: K.pruned(d, lambda n: n.startswith(('Origin', 'OverHead', 'Chest', 'Head')),
                                      {'Chest Ref': ('mount_bone_chest', hd.m.byname['mount_bone_chest']['pivot']),
                                       'Head Ref': ('mount_hd_anim_bind_jnt', hd.m.byname['mount_hd_anim_bind_jnt']['pivot'])}))
    return b


# --------------------------------------------------------------------------- beasts on the body of a great lizard: Snap Dragon, Dragon Turtle
LIZARD = 'deadlands:thunderlizard2_black.mdx'
BACK = [(0.0, .135, .085, .29), (.11, .31, 0.0, .135)]          # where its picture has the spikes of the back,
TAIL = [(.79, .935, .18, .325), (.305, .415, .71, .872)]        # those of the tail,
HORNS = [(0.0, .235, .895, 1.0), (.20, .315, .85, .99)]         # the horns
FIN = (WING, 1.4, .10, G.rays(9), G.skin_of(.20, .66, .55))


def _hues(*turns):
    def change(im):
        for t in turns:
            im = _hue(im, *t[:3], **(t[3] if len(t) > 3 else {}))
        return im
    return change


def _ridge(g, x0, x1, n, wide=7.0):
    """points along the top of a back from x0 to x1"""
    out = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / float(n)
        r = 5.0
        while True:
            z = [p[2] for p in g.P if abs(p[0] - x) < r and abs(p[1]) < wide + r * .3]
            if z:
                break
            r *= 1.5
        out.append([x, max(z)])
    for _ in range(3):
        out = [out[0]] + [[x, (a[1] + 2 * z + b[1]) / 4] for a, (x, z), b in zip(out, out[1:], out[2:])] + [out[-1]]
    return [(x, 0.0, z) for x, z in out]


def _back_fin(s, root, high, back=.45, rays=9, low=.68, W=None, up=(0, 0, 1), sink=5.0):
    """a fin on a ridge: high(f) its height, `back` how far it leans to the start of the line, low: height of the skin between two rays"""
    n = len(root) - 1
    rows = []
    for k in range(5):
        q = k / 4.0
        row = []
        for i, p in enumerate(root):
            f = i / float(n)
            a, b = root[max(0, i - 9)], root[min(n, i + 9)]          # the way of the back, not its bumps
            d = KB.unit(sub(b, a))
            x = f * rays
            ray = 1 - abs(x - round(x)) * 2
            h = high(f) * (low + (1 - low) * ray ** 1.2) * q
            row.append(add(add(p, up, h - sink * (1 - q)), d, -back * h))
        rows.append(row)
    return _lit(s.sheet(rows, 'fin', W, crease=80))


def _lit(g):
    """a fin that stands on edge gets its light from above as the back it stands on does: seen from the game's camera both its sides
    are bright"""
    g.N = [KB.unit((n[0] * .35, n[1] * .35, .8)) for n in g.N]
    return g


def _horn(g, box, k):
    """the horn whose picture lies in `box`, k times as long: its points come nearer to its root (the points it shares with the skull)"""
    u0, u1, v0, v1 = box
    part = {i for i, (u, v) in enumerate(g.UV) if u0 <= u <= u1 and v0 <= v <= v1}
    near = {}
    for i in part:
        near.setdefault(tuple(round(x, 1) for x in g.P[i]), []).append(i)
    rest = {tuple(round(x, 1) for x in g.P[i]) for t in g.T for i in t if i not in part}
    root = [p for p in near if p in rest] or sorted(near, key=lambda p: p[2])[:max(3, len(near) // 5)]
    c = tuple(sum(p[a] for p in root) / len(root) for a in range(3))
    g.P = [tuple(c[a] + (p[a] - c[a]) * k for a in range(3)) if i in part else p for i, p in enumerate(g.P)]
    return g


def _fan(s, at, dirs, long_, W=None, low=.72, spread=1, kind='fin'):
    """a fan of skin over rays that leave one place. dirs: directions; long_: function(0..1 across) or number"""
    line = []
    for a, b in zip(dirs, dirs[1:]):
        line += [KB.unit(a), KB.unit(mix(a, b, .5))]
    line.append(KB.unit(dirs[-1]))
    n = len(line) - 1
    l = long_ if callable(long_) else lambda f: long_
    rows = [[add(at, d, l(i / float(n)) * q * (1.0 if i % 2 == 0 else 1 - (1 - low) * q)) for i, d in enumerate(line)] for q in (.05, .35, .7, 1.0)]
    return s.sheet(rows, kind, W, crease=80)


def _dragon_head(b, hd, at, on, jaw, scale, pitch, cap=256):
    """the head of the Waverider's steed on another neck"""
    src = K.HD('waverider1.mdx')
    g = src.part(4).geo
    m = src.m.byname
    M = KB.shift(m['mount_hd_anim_bind_jnt']['pivot'], at, scale, KB.axis_rot((0, 1, 0), pitch))
    g = KB.place(src.m, g, {None: M}, {None: {on: 1.0}, 'mount_jaw_bind_jnt': {jaw: 1.0}, 'mount_tongue_01_bind_jnt': {jaw: 1.0}})
    c = KB.apply(M, (66.0, 0.0, 180.0))
    n = KB.unit(KB.turn(M, (-.62, 0.0, .78)))
    frill = lambda q, t: KB.dot(sub(q, c), n) > 5.5 * scale
    skull, crest = KB.pick(g, lambda q, t: not frill(q, t)), KB.pick(g, frill)
    crest.stops, crest.form, crest.team = WING, 1.6, G.skin_of(.22, .66, .55)
    b.material('dragon', *K.bake([skull, crest], SEA, cap, 3, form=1.35, grain=.16, far=.06), flags=K.TWO_SIDED)
    b.add(skull, 'dragon', K.TWO_SIDED)
    b.add(crest, 'dragon', K.TWO_SIDED)
    return KB.join(skull, crest)


DEEP = [(0, (8, 10, 34)), (70, (26, 40, 104)), (130, (54, 88, 168)), (190, (112, 158, 214)), (255, (214, 236, 250))]
TEAL = [(0, (4, 20, 30)), (70, (14, 72, 92)), (130, (38, 132, 146)), (190, (108, 196, 190)), (255, (222, 250, 236))]
SAND = [(0, (52, 26, 20)), (70, (142, 82, 52)), (130, (214, 154, 98)), (190, (246, 212, 156)), (255, (255, 246, 220))]
BRICK = [(0, (30, 6, 6)), (70, (104, 30, 20)), (130, (170, 66, 38)), (190, (220, 128, 80)), (255, (255, 220, 178))]
CLAW = [(0, (34, 26, 24)), (90, (128, 112, 96)), (170, (212, 200, 176)), (255, (255, 252, 236))]
CLAWS = [((.77, 1.0, .685, 1.0), CLAW), ((.845, 1.0, .02, .318), CLAW), ((0.0, .235, .895, 1.0), CLAW), ((.20, .315, .85, .99), CLAW)]
# fins in the player's colour between bones of pale coral
MEMBRANE = [(0, (12, 18, 26)), (90, (60, 84, 92)), (150, (120, 146, 140)), (185, (236, 190, 150)), (255, (255, 244, 220))]


def _his(root=.18):
    """the player's colour on a fin: all but its bones and the skin at its root"""
    return lambda u, v, p, l: .92 * F_step(root, root + .22, v) * (1 - F_step(.60, .68, l))


FIN = (MEMBRANE, 1.3, .08, G.rays(9), _his())


def snapdragon():
    hd = K.HD(LIZARD)
    b = K.Body(hd, IMP, 'SnapDragon')
    B = hd.m.byname
    bare = K.cut(hd.part(0).geo, BACK + TAIL + HORNS[1:])
    g = _horn(K.filled(bare, 60, 5.0, (.13, .42, .055)), HORNS[0], .55)
    top = lambda p, n: F_step(.10, .75, n[2]) * F_step(70, 130, p[2]) if p[0] < 60 else F_step(.2, .8, n[2]) * F_step(70, 100, p[2])
    low = lambda p, n: F_step(.25, -.55, n[2]) * F_step(34, 60, p[2]) if p[0] < 70 else F_step(.1, -.5, n[2])
    b.wear(0, 'hide', geo=g, cap=512, sharp=.9, change=K.coat([bare], [(TEAL, None), (DEEP, top), (SAND, low)], (3, 12), CLAWS + [((.30, .366, .912, 1.0), EYE)]))
    near = K.carried(g)
    kinds = {'fin': FIN, 'long': (MEMBRANE, 1.3, .08, G.rays(14), _his()), 'frill': (MEMBRANE, 1.3, .08, G.rays(6), _his(.10))}
    s = G.Shop(near, kinds)
    back = min(p[0] for p in g.P)
    root = _ridge(g, back + 12, 20, 70)
    s.kinds['fin'] = kinds['long']
    _back_fin(s, root, lambda f: 26 + 74 * math.sin(math.pi * (.06 + f * .84)) ** 1.1, .42, 14, .72)
    end = [p for p in g.P if p[0] < back + 14]
    tail = tuple(sum(p[k] for p in end) / len(end) for k in range(3))
    s.kinds['fin'] = kinds['frill']
    _fan(s, add(tail, (24, 0, 0)), [(-.45, 0, 1), (-.8, 0, .78), (-1, 0, .36), (-1, 0, -.08), (-.9, 0, -.46), (-.55, 0, -.8)], lambda f: 112 - 34 * abs(f - .42))
    for y in (1, -1):
        # the frill of the neck: three fans, one behind the other
        for x, z, l, tilt in ((60, 100, 74, .0), (44, 82, 66, .16)):
            _fan(s, (x, 34 * y, z), [(-.50, .30 * y, 1.0), (-.62, .70 * y, .72), (-.66, .98 * y, .28), (-.62, 1.0 * y, -.18), (-.48, .82 * y, -.62)], lambda f: l * (1.12 - .5 * abs(f - .35)))
        for q, l in (((-36, 112 * y, 92), 66), ((-196, 92 * y, 96), 60)):      # fins of the elbows
            _fan(s, q, [(-.2, .75 * y, .9), (-.65, .8 * y, .5), (-.95, .7 * y, .05), (-.8, .6 * y, -.45)], l)
    f, pic = s.done((512, 256), 4)
    b.material('fins', *pic, flags=K.TWO_SIDED)
    b.add(f, 'fins', K.TWO_SIDED)
    return b


# the shell of the Dragon Turtle: a dome of horny plates
SHELL = [(0, (6, 14, 16)), (60, (22, 54, 58)), (118, (44, 104, 100)), (165, (110, 160, 128)), (210, (206, 196, 138)), (255, (250, 240, 200))]
DOME = (-92.0, 0.0, 104.0), (196.0, 152.0, 158.0)


def _dome(a, h, out=0.0):
    """a point of the dome: a round it (radians), h 0 (top) .. 1 (rim)"""
    c, r = DOME
    t = h * math.pi / 2
    k = math.sin(t) ** .86
    p = (c[0] + (r[0] + out) * k * math.cos(a), c[1] + (r[1] + out) * k * math.sin(a), c[2] + (r[2] + out) * math.cos(t) ** .82)
    return p


def _plates():
    c = [(_dome(0 if x > 0 else math.pi, abs(x)), 1.0) for x in (.74, .37, .0001, -.37, -.74)]
    for y in (1, -1):
        c += [(_dome(a * y, .60), 1.05) for a in (.62, 1.22, 1.86, 2.48)]
        c += [(_dome(a * y, .95), .72) for a in (.16, .52, .88, 1.24, 1.60, 1.96, 2.32, 2.68, 3.0)]
    return c


def turtle():
    hd = K.HD(LIZARD)
    b = K.Body(hd, IMP, 'DragonTurtle')
    B = hd.m.byname
    bare = K.cut(hd.part(0).geo, BACK + TAIL + HORNS)
    g = K.filled(bare, 60, 2.0, (.13, .42, .055))
    low = lambda p, n: F_step(.25, -.55, n[2]) * F_step(34, 60, p[2]) if p[0] < 70 else F_step(.1, -.5, n[2])
    b.wear(0, 'hide', geo=g, cap=512, sharp=.9, change=K.coat([bare], [(BRICK, None), (SAND, low)], (3, 12), CLAWS + [((.30, .366, .912, 1.0), EYE)]))
    W = {B['bone_b0']['id']: 1.0}
    c = _plates()
    def cell(p):
        d = sorted((math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q))) / k, i) for i, (q, k) in enumerate(c))[:2]
        return d[0][0], d[1][0] - d[0][0], d[0][1]
    n, m = 22, 64
    rows, uvs = [], []
    for i in range(n + 1):
        h = max(1e-3, i / float(n)) ** .92
        row = []
        for j in range(m + 1):
            a = 2 * math.pi * (j % m) / m
            p = _dome(a, h)
            d, e, _ = cell(p)
            up = 11.0 * max(0.0, 1 - (d / 62.0) ** 2) - 8.0 * math.exp(-(e / 7.0) ** 2) + (9.0 * F_step(.86, 1.0, h))
            row.append(_dome(a, h, up))
        rows.append(row)
        uvs.append([(.5 + .5 * i / n * math.cos(2 * math.pi * j / m), .5 + .5 * i / n * math.sin(2 * math.pi * j / m)) for j in range(m + 1)])
    rows.append([_dome(2 * math.pi * (j % m) / m, 1.0, -26.0) for j in range(m + 1)])
    rows.append([add(_dome(2 * math.pi * (j % m) / m, 1.0, -44.0), (0, 0, 1), -16) for j in range(m + 1)])
    for q in (.985, .955):
        uvs.append([(.5 + .5 * q * math.cos(2 * math.pi * j / m), .5 + .5 * q * math.sin(2 * math.pi * j / m)) for j in range(m + 1)])
    shell_ = G.F.loft(rows, uvs, W, False, 60)
    if sum(KB.dot(n_, sub(p, DOME[0])) for p, n_ in zip(shell_.P, shell_.N)) < 0:
        shell_.T, shell_.N = [t[::-1] for t in shell_.T], [tuple(-x for x in n_) for n_ in shell_.N]
    def grow(u, v, p):
        d, e, i = cell(p)
        return -.34 * math.exp(-(e / 5.0) ** 2) + .07 * math.sin(d / 3.4) * F_step(4, 12, d) * F_step(2, 9, e) + .15 * max(0.0, 1 - d / 26.0) + .10 * F_step(12, 4, e) * F_step(3, 6, e)
    shell_.pattern = grow
    def his(u, v, p, l):
        d, e, i = cell(p)
        return .56 * F_step(9, 16, e) * F_step(14, 22, d)
    shell_.team = his
    b.material('shell', *K.bake([shell_], SHELL, 512, 6, form=.8, grain=.12, level=.50))
    b.add(shell_, 'shell')
    s = G.Shop(W)
    for q, k in c:                                                  # a spike on every plate, leaning back
        o = KB.unit(tuple((x - y) / r for x, y, r in zip(q, DOME[0], DOME[1])))
        low = q[2] < DOME[0][2] + 60
        l = 30 if low else 46
        s.rod([add(q, o, 2), add(add(q, o, 2 + l * .5), (-1, 0, 0), l * .10), add(add(q, o, 2 + l), (-1, 0, .1), l * .42)],
              lambda f: (10.5 if not low else 8.0) * (1 - f) ** .8, 'bone', 7, 4)
        s.ring(add(q, o, 9), o, 10.5 if not low else 8.2, 2.0, 'gold', 9, 4)
    f, pic = s.done((256, 256), 8)
    b.material('spikes', *pic)
    b.add(f, 'spikes')
    return b


# --------------------------------------------------------------------------- the Mur'guls: the Naga lord's kin, small and on two legs
CREEPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref_124', 'Units', 'Creeps')
# places of the stock skeleton: hip, shoulders, neck; arm: shoulder, elbow, wrist, finger tip; leg: hip, knee, ankle
MUR = {'slave': dict(file='MurgulSlave', trunk=((-23, 0, 41), (-5, 0, 50), (13, 0, 59)), head=(25, 0, 63), arm=((9, 13, 60), (12, 18.5, 38), (27, 17.5, 36.5), (44, 18, 27)),
                     leg=((-20, 7, 36), (6.5, 9, 29), (-8, 8, 7)), size=.98),
       'reaver': dict(file='MurgulReaver', trunk=((-22, 0, 37), (-5, 0, 45), (12, 0, 54)), head=(22, 0, 55), arm=((8, 13, 55), (10, 18, 34), (25, 17, 33), (42, 17.5, 24)),
                      leg=((-19, 7, 33), (5, 9, 27), (-8, 8, 7)), size=1.02)}
LORD_TAIL = [(2.4, 0, 105.3), (5.0, 0, 88.1), (7.6, 0, 70.8), (9.3, 0, 53.4), (6.7, 0, 36.3), (-7.0, 0, 26.3), (-24.2, 0, 23.8), (-41.7, 0, 23.5), (-59.2, 0, 23.9), (-76.7, 0, 23.5),
             (-94.1, 0, 21.8), (-111.4, 0, 19.5), (-128.8, 0, 17.7), (-146.3, 0, 16.9), (-164.0, 0, 16.0)]


def _mur_place(b, m, how, key):
    """where the parts of an upright Naga (model m) go on a Mur'gul: (body: segments, bones; [(side, leg segments, bones)])"""
    n = b.k.node
    at = lambda x: m.byname[x]['pivot']
    T0, T1, T2 = how['trunk']
    skull = 'bone_head' if 'bone_head' in m.byname else 'hd_anim_bind_jnt'
    P0, C0, N0, H0 = [at(x) for x in ('pelvis_bind_jnt', 'bone_chest', 'neck_bind_jnt', skull)]
    k = how['size']
    waist = n('Spine') if key == 'reaver' else n('Ass')
    seg = {None: KB.limb(P0, C0, T0, T1, .47), 'bone_chest': KB.limb(C0, N0, T1, T2, .43), 'neck_bind_jnt': KB.limb(N0, H0, T2, how['head'], .66),
           skull: KB.shift(H0, how['head'], k, KB.axis_rot((0, 1, 0), 4)), 'pelvis_bind_jnt': KB.limb(P0, C0, T0, T1, .47)}
    bind = {None: {waist: 1.0}, 'bone_chest': {n('chest'): 1.0}, 'neck_bind_jnt': {n('chest'): .5, n('Head'): .5}, skull: {n('Head'): 1.0},
            'jaw_bind_jnt': {n('Mouth01'): 1.0}, 'pelvis_bind_jnt': {n('Mesh04'): 1.0}}
    # the tail: short, held off the ground, waving
    line = G.F.even(G.F.curve([(T0[0] + 3, 0, T0[2] + 1), (T0[0] - 9, 0, T0[2] - 2), (T0[0] - 22, 0, T0[2] - 10), (T0[0] - 36, 0, T0[2] - 21), (T0[0] - 52, 0, T0[2] - 27), (T0[0] - 68, 0, T0[2] - 24)], 24), 14)
    if not hasattr(b, 'wag'):
        b.wag = b.sway('Tail', n('Mesh04'), line, 4, 5.0, 1900, (0, 0, 1))
    for i in range(14):
        seg['tail_%d_bind_jnt' % i] = KB.limb(LORD_TAIL[i], LORD_TAIL[i + 1], line[i], line[i + 1], .42 - .10 * i / 13.0)
        bind['tail_%d_bind_jnt' % i] = b.wag(mix(line[i], line[i + 1], .5))
    bones = {1: ('ShoulderL', 'Wrist2', 'Hand2', 'leg2', 'Shin2', 'Foot2'), -1: ('ShoulderR', 'Wrist1', 'Hand1', 'leg1' if key == 'slave' else 'Mesh04', 'Shin1', 'Foot1')}
    limbs = []
    for s, c in ((1, 'L'), (-1, 'R')):
        side = lambda p: (p[0], p[1] * s, p[2])
        hand = 'bone_hand_left' if s > 0 else 'bone_hand_right'
        A1, A2, A3 = at(c + '_upr_arm_bind_jnt'), at(c + '_lwr_arm_bind_jnt'), at(hand)
        F0 = add(at(c + '_mid_finger_03_bind_jnt'), (0, 0, 0))
        S1, S2, S3, S4 = [side(p) for p in how['arm']]
        seg.update({c + '_upr_arm_bind_jnt': KB.limb(A1, A2, S1, S2, .50), c + '_lwr_arm_bind_jnt': KB.limb(A2, A3, S2, S3, .52), hand: KB.limb(A3, F0, S3, S4, .74)})
        sh, el, wr, th, kn, an = [n(x) for x in bones[s]]
        bind.update({c + '_upr_arm_bind_jnt': {sh: 1.0}, c + '_lwr_arm_bind_jnt': {el: 1.0}, hand: {wr: 1.0}, c + '_shoulder_bind_jnt': {n('chest'): 1.0}})
        # legs: the same limbs once more, the hands as webbed feet
        L1, L2, L3 = [side(p) for p in how['leg']]
        fs = KB.frame(sub(F0, A3), (0.0, -.79 * s, -.6))
        fd = KB.frame((1.0, .18 * s, -.10), (0.0, 0.0, -1.0))
        ls = {None: KB.limb(A1, A2, L1, L2, .60), c + '_lwr_arm_bind_jnt': KB.limb(A2, A3, L2, L3, .46), hand: KB.shift(A3, L3, .74, KB.fit_frames(fs, fd))}
        limbs.append((c, ls, {None: {th: 1.0}, c + '_lwr_arm_bind_jnt': {kn: 1.0}, hand: {an: 1.0}}))
    return seg, bind, limbs


def _murgul(key, name, change, tris=5200, cap=512):
    how = MUR[key]
    hd = K.HD(LORD + r'\Naga lord - no hero glow\naga lordnoglow.mdx', LORD)
    b = K.Body(hd, IMP, name, open(os.path.join(CREEPS, how['file'], how['file'] + '.mdx'), 'rb').read())
    m = hd.m
    seg, bind, limbs = _mur_place(b, m, how, key)
    names = {v['id']: x for x, v in m.byname.items()}
    arm = lambda c: {i for i, x in names.items() if x.startswith((c + '_upr_arm', c + '_lwr_arm', c + '_tmb', c + '_ind_', c + '_mid_')) or x == ('bone_hand_left' if c == 'L' else 'bone_hand_right')}
    share = lambda g, bones, t: sum(sum(w for i, w in g.W[j].items() if i in bones) for j in t) / 3.0
    beard = {i for i, x in names.items() if '_bearded_' in x}
    skin_, fins = sorted(hd.parts[:2], key=lambda p: -len(p.geo.T))
    big = KB.pick(skin_.geo, lambda c, t: share(skin_.geo, beard, t) < .35)
    shown = 1 if key == 'reaver' else 0                             # the old mesh whose coming and going the body shares
    import rf_lod
    def put(p, g, s, w):
        g = KB.place(m, g, s, w)
        g.geoa = shown
        b.wear(p, 'hide', geo=g, cap=cap, change=change, cut=True)
    put(skin_, rf_lod.lighter(big, int(tris * .64)), seg, bind)
    put(fins, fins.geo, seg, bind)
    for c, ls, lb in limbs:
        put(skin_, rf_lod.lighter(KB.pick(big, lambda q, t: share(big, arm(c), t) > .55), int(tris * .15)), ls, lb)
    b.shown = shown
    return b, how


def _on(g, i):
    g.geoa = i
    return g


MOSS = [(0, (8, 18, 10)), (60, (34, 66, 30)), (110, (78, 122, 54)), (160, (146, 176, 92)), (255, (238, 246, 196))]
PLUM = [(0, (16, 6, 26)), (60, (64, 26, 78)), (110, (118, 54, 126)), (160, (180, 112, 176)), (255, (246, 220, 242))]


def _skin(ramp):
    return lambda im: K.dye(im, ramp, hue=(330, 26), sat=(90, 255), soft=26)


def slave():
    b, how = _murgul('slave', 'MurgulSlave', _skin(MOSS))
    n = b.k.node
    S1, S2, S3, S4 = how['arm']
    L1, L2, L3 = how['leg']
    s = G.Shop({n('chest'): 1.0})
    # irons on neck, wrists and ankles, with what is left of their chains
    neck = mix(how['trunk'][2], how['head'], .25)
    s.ring(neck, sub(how['head'], how['trunk'][1]), 12.5, 2.2, 'iron', 18, 6, oval=1.05, W={n('chest'): 1.0}, high=1.5)
    s.chain(add(neck, (4, 0, -12)), add(neck, (6, 2, -29)), 6.0, .85, 'iron', W={n('chest'): 1.0})
    for q, arm_, leg_ in ((1, 'Wrist2', 'Shin2'), (-1, 'Wrist1', 'Shin1')):
        y = lambda p: (p[0], p[1] * q, p[2])
        p = mix(y(S2), y(S3), .74)
        s.ring(p, sub(y(S3), y(S2)), 5.9, 1.6, 'iron', 12, 6, W={n(arm_): 1.0}, high=1.5)
        s.chain(add(p, (0, 0, -6)), add(p, (-2, 2 * q, -20 if q > 0 else -15)), 5.4, .75, 'iron', W={n(arm_): 1.0})
        p = mix(y(L2), y(L3), .74)
        s.ring(p, sub(y(L3), y(L2)), 5.2, 1.5, 'iron', 12, 6, W={n(leg_): 1.0}, high=1.5)
    # his pick
    R = {n('Hand1'): 1.0}
    grip = (39, -17.5, 27.5)
    w, u = KB.unit((-.30, .12, .94)), KB.unit((.94, .05, .30))
    X = lambda a_, c: add(add(grip, w, c), u, a_)
    s.rod([X(0, -17), X(.4, 6), X(0, 34)], 1.7, 'wood', 8, 6, W=R)
    s.rod([X(-17, 25), X(-9, 32), X(0, 34.5), X(9, 32), X(18, 24)], lambda f: 3.1 * math.sin(math.pi * min(1, max(0, f))) ** .55 + .15, 'iron', 8, 14, W=R, wide=.75)
    s.ring(X(0, 33), w, 2.7, 1.2, 'iron', 10, 6, W=R)
    f, pic = s.done((256, 256), 5)
    b.material('irons', *pic)
    b.add(f, 'irons', geoa=0)
    # a cloth in his master's colour over the back, held by a strap
    skin_ = K.KB.join(*[p for p in b.k.parts[:2]])
    c = G.Shop(K.carried(skin_), {'cloth': (K.CLOTH, 1.3, .10, None)})
    rows = []
    for i in range(8):
        x = -26 + 27 * i / 7.0
        row = []
        for j in range(11):
            t = math.radians(-92 + 184 * j / 10.0)
            row.append(_skin_at(skin_, (x, 0, 44 + (x + 26) * .42), (0, math.sin(t), math.cos(t)), 1.3 + .8 * math.sin(j * 1.9 + i)))
        rows.append(row)
    c.sheet(rows, 'cloth')
    g, _ = c.done((128, 128))
    b.material('cloth', *K.cloth([g], 128, form=1.4))
    b.add(g, 'cloth', K.TWO_SIDED, geoa=0)
    # what he carries: a net of gold on the back; the ribs of a wreck on his shoulder
    s = G.Shop({n('chest'): 1.0})
    import random
    rnd = random.Random(3)
    c0 = (-10, 0, 71)
    s.ball(c0, 13.5, 'leather', 14, 9, axis=(.45, 0, 1), tall=.92)
    s.ring(add(c0, (3.6, 0, 9.0)), (.45, 0, 1), 9.0, 1.6, 'leather', 16, 6)
    for i in range(17):
        a_, r_ = rnd.uniform(0, 6.283), 8.0 * math.sqrt(rnd.random())
        p = (c0[0] + 4.4 + r_ * math.cos(a_), r_ * math.sin(a_), c0[2] + 12.2 - r_ * .18 - r_ * math.cos(a_) * .42)
        s.rod([p, add(p, KB.unit((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), 1)), 1.6)], 3.0, 'gold', 8, 1)
    f, pic = s.done((128, 128), 5)
    b.material('gold', *pic)
    b.add(f, 'gold', geoa=1)
    s = G.Shop({n('ShoulderL'): 1.0})
    a_, z = (-24, 38, 53), (46, 12, 77)
    d = KB.unit(sub(z, a_))
    o = KB.unit(KB.cross(d, (0, 0, 1)))
    v = KB.cross(o, d)
    for x, y, r_, f0, f1 in ((0, 0, 4.6, 0, 1), (5.2, -5.0, 3.9, .05, .94), (-5.0, -4.8, 4.1, .09, 1.05), (.8, 6.4, 3.4, -.05, .9)):
        q = [add(add(mix(a_, z, f0 + (f1 - f0) * t), o, x + math.sin(4 * t + x)), v, y + math.cos(3 * t + y)) for t in (0, .33, .66, 1)]
        s.rod(q, lambda f: r_ * (1.05 - .12 * f), 'wood', 9, 8)
    for t in (.24, .72):
        s.ring(mix(a_, z, t), d, 10.4, 1.2, 'leather', 16, 6, ref=o, oval=1.0)
    f, pic = s.done((128, 128), 5)
    b.material('wood', *pic)
    b.add(f, 'wood', geoa=3)
    return b


def _skin_at(g, c, d, off, most=19.0):
    """the outermost point of a mesh from c along the direction d and not further than `most`, `off` outside"""
    best = 0.0
    d = KB.unit(d)
    for t in g.T:
        p, q, r = [sub(g.P[i], c) for i in t]
        e1, e2 = sub(q, p), sub(r, p)
        h = KB.cross(d, e2)
        det = KB.dot(e1, h)
        if abs(det) < 1e-9:
            continue
        m = tuple(-x for x in p)
        u = KB.dot(m, h) / det
        if u < 0 or u > 1:
            continue
        k = KB.cross(m, e1)
        v = KB.dot(d, k) / det
        if v < 0 or u + v > 1:
            continue
        x = KB.dot(e2, k) / det
        best = max(best, x if x < most else 0.0)
    return add(c, d, (best or most * .7) + off)


def reaver():
    b, how = _murgul('reaver', 'MurgulReaver', _skin(PLUM))
    n = b.k.node
    rg = K.HD(GUARD % ('Purple-Green', 'PurpleGreen'))
    seg, bind, limbs = _mur_place(b, rg.m, how, 'reaver')
    for i, tag, tris in ((2, 'armor', 500), (4, 'armor', 500), (3, 'armor', 900)):
        g = rf_lod_(rg.part(i).geo, tris)
        b.wear(rg.part(i), tag, geo=_on(KB.place(rg.m, g, seg, bind), b.shown), cap=256, hd=rg)
    # his blade is a smaller one of the guard's glaives on a short grip
    p, q, d = _axis(rg, 5)
    w = KB.unit((-64, 47, 6))
    grip = (37.5, -17.5, 26.5)
    M = KB.shift(add(q, d, -6), add(grip, w, 7), .66, KB.fit_frames(KB.frame(d, (0, 0, 1)), KB.frame(w, (0, 0, -1))))
    B = n('Blade')
    b.wear(rg.part(9), 'blade', geo=_on(KB.place(rg.m, rg.part(9).geo, {None: M}, {None: {B: 1.0}}), b.shown), cap=256, hd=rg)
    s = G.Shop({B: 1.0}, {'leather': (K.LEATHER, .9, .12, G.folds(6))})
    s.rod([add(grip, w, -13), add(grip, w, 10)], lambda f: 1.9 + .5 * math.sin(math.pi * f), 'leather', 9, 5)
    s.ball(add(grip, w, -15), 3.0, 'gold', 10, 6)
    s.ring(add(grip, w, 9.5), w, 2.8, 1.1, 'gold', 12, 6)
    f, pic = s.done((128, 128), 5)
    b.material('grip', *pic)
    b.add(f, 'grip', geoa=b.shown)
    return b


def rf_lod_(g, tris):
    import rf_lod
    return rf_lod.lighter(g, tris)


BEINGS = {'myrmidon': myrmidon, 'slavemaster': slavemaster, 'royalguard': royalguard, 'najentus': najentus, 'gardener': gardener,
          'sharkray': sharkray, 'mindflayer': mindflayer, 'waverider': waverider, 'couatl': couatl,
          'siren': siren, 'vashj': vashj, 'azshara': azshara,
          'snapdragon': snapdragon, 'turtle': turtle, 'slave': slave, 'reaver': reaver}
# (the eye of the portrait, where a click finds it, the sounds of its death) for rf_kit.fitted: the Reforged portraits have
# cameras of their own files, which look at nothing here, and some of the models have no click box and make no sound
_MAN, _LORD, _WOMAN = ('hd_anim_bind_jnt', (34, 0, 150), 80, 26, 3), ('bone_head', (34, 0, 172), 88, 26, 3), ('bone_head', (9, 1, 145), 52, 22, 0)
LACKS = {'slave': (('Head', (31, 0, 63), 56, 30, 2), None, ()),
         'reaver': (('Head', (28, 0, 57), 62, 30, 4), None, ()),
         'myrmidon': (_MAN, None, ()), 'slavemaster': (_MAN, None, ()), 'royalguard': (_MAN, None, ()),
         'gardener': (_LORD, None, ()), 'najentus': (_LORD, None, ()), 'siren': (_WOMAN, None, ()), 'vashj': (_WOMAN, None, ()),
         'couatl': (('mount_hd_anim_bind_jnt', (74, 0, 174), 92, 34, 4), None, ()),
         'waverider': (('bone_head', (6, 0, 200), 74, -34, 2), None, ()),
         'sharkray': (('Head Ref', (62, 0, 104), 110, 36, 8), None, ()),
         'mindflayer': (('hd_anim_bind_jnt', (14, 2, 2), 52, 28, 4), None, ()),
         'azshara': (('hd_anim_bind_jnt', (2, -1, 150), 58, 22, 0), (-42, -42, 0, 42, 42, 178), ()),
         'snapdragon': (('Head Second Ref', (128, -2, 74), 196, 38, 7), (-80, -62, 0, 120, 62, 190), (('SNDxDSND', 'Death', 0), ('SPLxDBL1', 'Death', 700))),
         'turtle': (('Head Second Ref', (112, -2, 78), 236, 38, 8), (-130, -100, 0, 140, 100, 210), (('SNDxDGST', 'Death', 0), ('SPLxDBL1', 'Death', 700)))}


def being(key):
    """(model bytes, {path: BLP bytes}) of a unit or a hero"""
    d, own = BEINGS[key]().finish()
    return (K.fitted(d, *LACKS[key]) if key in LACKS else d), own


def sources():
    """the files of the user's folder the beings are made of (the rest comes out of the maps of rf_map)"""
    out = [QUEEN]
    for d in (rf_map.NAGA + r'\Unit\Hero Naga Royal Guard Reforged', LORD, os.path.dirname(QUEEN), CREEPS):
        for at, dirs, names in os.walk(d):
            dirs.sort()
            out += [os.path.join(at, n) for n in sorted(names) if n.lower().endswith(('.mdx',) + K.EXT)]
    return out
