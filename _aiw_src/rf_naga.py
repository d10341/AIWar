"""The Naga's units and heroes out of Reforged models (user 2026-12-24: "take the units as they are" from the Reforged map with
its Naga, High Elves and Nerubians, and from the folder E:\\War3\\Model\\Naga). The map itself plays with the game's own HD Naga,
which only a Reforged installation has; their bodies are met again in these community models, which are built on them:

  VictorZ             Hero Naga Royal Guard (four colours): the HD Myrmidon - here Myrmidon, Slavemaster, Royal Guard
  Mr Ogre man         Naga lord: High Warlord Naj'entus, Coral Gardener
  Varendis            Queen Azshara, empress of Nazjatar: the HD Siren - here the statue of the altar, the crest of the Siren, the plates
                      on the hips of Siren and Lady Vashj
  InsaneMonster,
  Ardenaso            Zarjira Re-Reforged: the HD Lady Vashj - here Lady Vashj (rf_vashj) and the Siren (rf_siren); ONE tail: three are
                      the privilege of the queen (user 2027-01-01)
  the map             Queen Azshara, the Waverider and her steed (the Couatl), Sharkray, Mind Flayer
  the game            skeletons and moves of the Mur'gul Slave and Reaver, whose bodies are parts of the Naga lord (rf_murgul)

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
# what the author of the Naga lord hung on him comes from other creatures of the game, whose pictures 1.31 does not have (a mask of
# horn that is his face, shells, the claws of a lobster, corals, kelp, a belt): each is painted here from its form
HORN = [(0, (30, 16, 12)), (52, (92, 62, 42)), (112, (176, 142, 102)), (172, (228, 206, 164)), (255, (255, 250, 232))]
CONCH = [(0, (44, 12, 26)), (56, (128, 50, 58)), (112, (214, 124, 98)), (168, (248, 204, 160)), (255, (255, 250, 234))]
NAVY = [(0, (4, 8, 24)), (56, (18, 36, 82)), (112, (44, 88, 142)), (168, (112, 176, 200)), (255, (238, 252, 250))]
JADEHORN = [(0, (14, 26, 26)), (52, (52, 86, 78)), (112, (132, 172, 148)), (172, (210, 230, 200)), (255, (252, 255, 240))]
KELP = [(0, (6, 16, 8)), (70, (26, 62, 28)), (128, (62, 116, 46)), (190, (138, 176, 78)), (255, (222, 232, 150))]
AMBER = [(0, (70, 18, 4)), (80, (226, 108, 14)), (150, (255, 196, 48)), (255, (255, 252, 196))]


def _pieces(g, near=.02):
    """the connected pieces of a mesh, each a mesh of its own, the largest first"""
    out = []
    for q in KB.pieces(g, near):
        o = g.copy()
        o.T = [g.T[t] for t in q]
        o = KB.tidy(o)
        o.geoa = getattr(g, 'geoa', None)
        out.append(o)
    return out


def _mid(g):
    return tuple(sum(p[k] for p in g.P) / len(g.P) for k in range(3))


def _painted(b, tag, looks, size=(512, 512)):
    """parts in one picture of their own. looks: [(mesh, ramp, share of the picture, {form, grain, level, pattern...})]; all become one mesh"""
    A = TA.Atlas(*size)
    for k, (g, stops, scale, how) in enumerate(looks):
        u0, v0 = min(u for u, _ in g.UV) // 1, min(v for _, v in g.UV) // 1
        g.UV = [(u - u0, v - v0) for u, v in g.UV]
        for n in ('pattern', 'team'):
            if n in how:
                setattr(g, n, how[n])
        A.add(g, K.bake([g], stops, how.get('fine', 512), k + 3, form=how.get('form', 1.25), grain=how.get('grain', .10), level=how.get('level', .52), tile=how.get('tile'))[0], scale)
    sheet, used = A.build()
    b.material(tag, TA.bleed(sheet, used))
    g = KB.join(*[q[0] for q in looks])
    g.geoa = getattr(looks[0][0], 'geoa', None)
    b.add(g, tag, K.TWO_SIDED, geoa=g.geoa)


def _eyeball(stops, size=(64, 32), slit=.16):
    """the picture of an eye that glows: a slit in an iris, dark at its rim"""
    from PIL import Image
    im = Image.new('L', size)
    px = im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            u, v = (x + .5) / size[0] * 2 - 1, (y + .5) / size[1] * 2 - 1
            r = math.hypot(u * 1.25, v * .9)
            l = .98 - .55 * F_step(.25, 1.0, r) + .07 * math.sin(math.atan2(v, u) * 13)
            l *= 1 - .95 * F_step(slit, slit * .4, abs(u) / max(.05, 1 - v * v * .8))
            px[x, y] = int(255 * max(0.0, min(1.0, l * F_step(1.16, .90, math.hypot(u, v)))))
    return TA.ramp(im, stops).convert('RGBA')


def _eyes(b, g, spots, stops, tag='eyes', lift=.22, swell=.7, slit=.16):
    """eyes on the skin of the mesh g. spots: [(place, the way it looks, half its width, half its height, how steep)]; each lies on the
    skin there, goes with what carries the skin, and glows in the dark"""
    near, out = K.carried(g), []
    for at, way, a, h, tilt in spots:
        d = KB.unit(way)
        r = KB.unit(KB.cross((0, 0, 1), d))
        u = KB.cross(d, r)
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        r, u = tuple(c * x + s * y for x, y in zip(r, u)), tuple(c * y - s * x for x, y in zip(r, u))
        rows, uvs = [], []
        for j in range(-3, 4):
            row = []
            for i in range(-5, 6):
                x, y = i / 5.0, j / 3.0 * (1 - (i / 5.0) ** 2) ** .62
                o = add(add(at, r, a * x), u, h * y)
                deep = _first(g, add(o, d, 14.0), tuple(-q for q in d), 28.0)
                row.append(add(o, d, (14.0 - deep if deep is not None else 0.0) + lift + swell * max(0.0, 1 - x * x - (j / 3.0) ** 2) ** .5))
            rows.append(row)
            uvs.append([(.5 + i / 10.2, .5 - j / 6.2) for i in range(-5, 6)])
        out.append(G.outward(G.F.loft(rows, uvs, near, False, 60)))
    b.material(tag, _eyeball(stops, slit=slit))
    e = KB.join(*out)
    b.add(e, tag, K.TWO_SIDED | 1, geoa=getattr(g, 'geoa', None))


def _first(g, o, d, far):
    """how far from o along d a mesh begins, or None"""
    best = None
    for t in g.T:
        p, q, r = [sub(g.P[i], o) for i in t]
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
        if 0 < x < far and (best is None or x < best):
            best = x
    return best


def _horned(u, v, p):
    """the look of the Naga lord's mask: cracks that run up from the nose, pits, sockets under the brow"""
    import vd_clay
    y, z = abs(p[1]), p[2]
    a = math.atan2(y + 1.5, z - 158.0)
    crack = vd_clay.noise(a * 15.0, p[0] * .10, z * .07)
    pit = vd_clay.noise(p[0] * 1.3, p[1] * 1.3, z * 1.3)
    return -.30 * F_step(.60, .80, crack) - .16 * F_step(.62, .85, pit) - .62 * math.exp(-((y - 6.9) / 3.7) ** 2 - ((z - 176.0 - (y - 6.9) * .22) / 2.1) ** 2)


def _grown(u, v, p):
    """growth lines and cracks of horn"""
    import vd_clay
    return -.26 * F_step(.60, .82, vd_clay.noise(p[0] * .22, p[1] * .55, p[2] * .09 + 7.0)) - .10 * F_step(.55, .85, vd_clay.noise(p[0] * 1.1, p[1] * 1.1, p[2] * 1.1))


def najentus():
    """with all his author gave him: the mask of horn, the spiked shell on his shoulder, the claw that is his right hand"""
    hd = K.HD(LORD + r'\Naga lord (Najentus)\naga lord.mdx', LORD)
    b = K.Body(hd, IMP, 'Najentus', share=.85)
    for p in hd.parts:
        if p.hd:
            b.wear(p, 'body', size=(512, 512), colour=1.12, cut=True)
    fin, face, sleeve, shell, crest, knobs, belt, strap, thorns, weed, coral, weed2, thumb, claws, cape = [p for p in hd.always(*range(4, 19))]
    for p in (fin, thorns):
        b.wear(p, 'body', tris=len(p.geo.T))
    looks = [(face.geo, HORN, 1.0, dict(form=1.9, pattern=_horned, level=.50, grain=.12, tile=1.1))]
    for g in _pieces(crest.geo):
        looks.append((g, HORN, .8 if len(g.T) > 99 else .4, dict(form=1.9, fine=256, level=.42, grain=.2, pattern=_grown)))
    c = (-14.0, 44.0, 172.0)
    for i, g in enumerate(_pieces(shell.geo)):
        if i:
            looks.append((g, HORN, .4, dict(form=1.2, fine=256)))
        else:
            looks.append((g, CONCH, .8, dict(form=1.3, pattern=lambda u, v, p: .15 * math.sin(math.dist(p, c) * 1.15))))
    looks.append((sleeve.geo, CONCH, .9, dict(form=1.6, pattern=lambda u, v, p: .22 * F_step(168, 214, p[2]) - .16 * F_step(150, 118, p[2]) + .10 * math.sin(p[2] * .95 + .25 * p[1]) + _grown(u, v, p) * .7)))
    for g in _pieces(knobs.geo):
        looks.append((g, PEARL, .3, dict(fine=128)))
    for i, g in enumerate(_pieces(belt.geo)):
        looks.append((g, NAVY if i else K.GOLD, .9 if not i else .5, dict(form=1.35, fine=256)))
    looks.append((strap.geo, K.LEATHER, .7, dict(form=1.2)))
    for g in _pieces(weed.geo) + _pieces(weed2.geo):
        looks.append((g, KELP, .3, dict(form=.9, grain=.2, fine=128)))
    for g in _pieces(coral.geo):
        star = _mid(g)[1] < 0
        looks.append((g, AMBER if star and len(g.T) == 53 else KELP if star else CORAL, .5, dict(form=1.1, grain=.2, fine=256)))
    for g in _pieces(thumb.geo) + _pieces(claws.geo):
        looks.append((g, NAVY, .7, dict(form=2.0, level=.24, pattern=lambda u, v, p: .46 * F_step(74, 60, p[2]))))
    _painted(b, 'gear', looks)
    b.material('cape', *K.cloth([cape.geo], 64, form=1.4))
    b.add(cape.geo, 'cape', K.TWO_SIDED, geoa=cape.i)
    _eyes(b, face.geo, [((36.0, 6.9 * s, 176.2), (.86, .46 * s, .10), 2.7, 1.25, 17 * s) for s in (1, -1)], AMBER)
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
    face, crest, belt, strap = [p.geo for p in hd.always(5, 8, 10, 11)]
    hd.leave(4, 6, 7, 9, 12, 13, 14, 15, 16, 17, 18)                # the shells, the claw and the cape of the High Warlord
    looks = [(face, JADEHORN, 1.0, dict(form=1.9, pattern=_horned, level=.50, grain=.12, tile=1.1))]
    looks += [(g, JADEHORN, .6 if len(g.T) > 99 else .3, dict(form=1.9, fine=256, level=.42, grain=.2, pattern=_grown)) for g in _pieces(crest)]
    looks += [(g, CORAL if i else PEARL, .5 if i else .8, dict(form=1.5, fine=256, level=.44)) for i, g in enumerate(_pieces(belt))]
    looks.append((strap, KELP, .6, dict(form=1.3, grain=.2)))
    _painted(b, 'gear', looks, (256, 512))
    _eyes(b, face, [((36.0, 6.9 * s, 176.2), (.86, .46 * s, .10), 2.7, 1.25, 17 * s) for s in (1, -1)], AMBER)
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


FEELER = [(0, (14, 6, 24)), (60, (54, 24, 66)), (118, (112, 52, 104)), (176, (196, 112, 128)), (255, (255, 214, 196))]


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
    looks = [(p.geo, FEELER, 1.0, dict(form=1.3, grain=.2, fine=128)) for p in hd.always(2, 3, 4)]
    _painted(b, 'feelers', looks, (128, 128))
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


# --------------------------------------------------------------------------- the women: Queen Azshara, her statue (Siren and Lady Vashj: rf_siren, rf_vashj)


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


def siren():
    import rf_siren
    return rf_siren.siren(IMP)


def vashj():
    import rf_vashj
    return rf_vashj.vashj(IMP)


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
    """the horn whose picture lies in `box`, k times as long: its points come nearer to its root (the points it shares with the
    skull), the more the further off they are: the root itself keeps its width, for the skull is open below it"""
    u0, u1, v0, v1 = box
    part = {i for i, (u, v) in enumerate(g.UV) if u0 <= u <= u1 and v0 <= v <= v1}
    near = {}
    for i in part:
        near.setdefault(tuple(round(x, 1) for x in g.P[i]), []).append(i)
    rest = {tuple(round(x, 1) for x in g.P[i]) for t in g.T for i in t if i not in part}
    root = [p for p in near if p in rest] or sorted(near, key=lambda p: p[2])[:max(3, len(near) // 5)]
    c = tuple(sum(p[a] for p in root) / len(root) for a in range(3))
    far = lambda p: math.sqrt(sum((p[a] - c[a]) ** 2 for a in range(3)))
    lo, hi = max(far(p) for p in root), max(far(g.P[i]) for i in part)
    size = lambda p: 1 - (1 - k) * min(1.0, max(0.0, (far(p) - lo) / (hi - lo))) ** .8
    g.P = [tuple(c[a] + (p[a] - c[a]) * size(p) for a in range(3)) if i in part else p for i, p in enumerate(g.P)]
    return g


def _leg_fin(s, g, x, y, z0, z1, high):
    """a fin that grows out of the back edge of a leg (its middle at x, y) between the heights z0 and z1"""
    q = 1 if y > 0 else -1
    way = KB.unit((-.72, .69 * q, 0.0))
    root = [_skin_at(g, (x, y, z1 + (z0 - z1) * i / 12.0), way, 0.0, 74.0) for i in range(13)]
    for _ in range(3):
        root = [root[0]] + [mix(b, mix(a, c, .5), .5) for a, b, c in zip(root, root[1:], root[2:])] + [root[-1]]
    return _back_fin(s, root, lambda f: high * (.30 + .70 * math.sin(math.pi * (.12 + .80 * f)) ** .9), .50, 5, .70, up=KB.unit((-.66, .66 * q, .18)), sink=9.0)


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
    g = _horn(K.filled(bare, 60, 5.0, (.13, .42, .055)), HORNS[0], .66)
    top = lambda p, n: F_step(.10, .75, n[2]) * F_step(70, 130, p[2]) if p[0] < 60 else F_step(.2, .8, n[2]) * F_step(70, 100, p[2])
    low = lambda p, n: F_step(.25, -.55, n[2]) * F_step(34, 60, p[2]) if p[0] < 70 else F_step(.1, -.5, n[2])
    b.wear(0, 'hide', geo=g, cap=512, sharp=.9, change=K.coat([bare], [(TEAL, None), (DEEP, top), (SAND, low)], (3, 12), CLAWS + [((.30, .366, .912, 1.0), EYE)]))
    near = K.carried(g)
    kinds = {'fin': FIN, 'long': (MEMBRANE, 1.3, .08, G.rays(14), _his()), 'frill': (MEMBRANE, 1.3, .08, G.rays(6), _his(.10)), 'leg': (MEMBRANE, 1.3, .08, G.rays(5), _his(.14))}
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
    s.kinds['fin'] = kinds['leg']
    for y in (1, -1):
        _leg_fin(s, g, -4, 68 * y, 52, 150, 58)
        _leg_fin(s, g, -200, 60 * y, 48, 138, 52)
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
    a = (a + math.pi) % (2 * math.pi) - math.pi
    arch = 46.0 * math.exp(-(a / .46) ** 2) * F_step(.50, 1.0, h)            # the rim rises over the neck
    return (c[0] + (r[0] + out) * k * math.cos(a) - .30 * arch, c[1] + (r[1] + out) * k * math.sin(a), c[2] + (r[2] + out) * math.cos(t) ** .82 + arch)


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
        import vd_clay
        o = c[i][0]
        ray = vd_clay.noise(math.atan2(p[1] - o[1], p[0] - o[0]) * 7.0 + i * 3.1, p[2] * .05, i * 1.7) - .5
        x = e / 4.6 + 1.3 * ray                                             # a new ring at the edge of the plate every year
        ring = abs(math.sin(math.pi * x)) ** .6
        return (-.36 * math.exp(-(e / 4.6) ** 2) + .15 * (ring - .62) * F_step(3, 8, e) * F_step(46, 22, e) + .26 * ray * F_step(4, 12, e)
                + .16 * F_step(34, 60, e) - .10 * F_step(20, 4, e))
    shell_.pattern = grow
    def his(u, v, p, l):
        d, e, i = cell(p)
        return .62 * F_step(11, 22, e) * F_step(52, 34, e)
    shell_.team = his
    b.material('shell', *K.bake([shell_], SHELL, 512, 6, form=.9, grain=.16, level=.50))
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


def slave():
    import rf_murgul
    return rf_murgul.slave()


def reaver():
    import rf_murgul
    return rf_murgul.reaver()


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


def rf_lod_(g, tris):
    import rf_lod
    return rf_lod.lighter(g, tris)


BEINGS = {'myrmidon': myrmidon, 'slavemaster': slavemaster, 'royalguard': royalguard, 'najentus': najentus, 'gardener': gardener,
          'sharkray': sharkray, 'mindflayer': mindflayer, 'waverider': waverider, 'couatl': couatl,
          'siren': siren, 'vashj': vashj, 'azshara': azshara,
          'snapdragon': snapdragon, 'turtle': turtle, 'slave': slave, 'reaver': reaver}
# (the eye of the portrait, where a click finds it, the sounds of its death) for rf_kit.fitted: the Reforged portraits have
# cameras of their own files, which look at nothing here, and some of the models have no click box and make no sound
_MAN, _LORD = ('hd_anim_bind_jnt', (34, 0, 150), 80, 26, 3), ('bone_head', (34, 0, 172), 88, 26, 3)
LACKS = {'slave': (('Head', (34, 0, 47), 82, 30, 4), None, ()),
         'reaver': (('Head', (31, 0, 43), 82, 30, 4), None, ()),
         'myrmidon': (_MAN, None, ()), 'slavemaster': (_MAN, None, ()), 'royalguard': (_MAN, None, ()),
         'gardener': (_LORD, None, ()), 'najentus': (_LORD, None, ()), 'siren': (('bone_head', (5, 0, 156), 74, 16, 4), None, ()),
         'vashj': (('bone_head', (7, -1, 151), 75, -15, 3), None, ()),
         'couatl': (('mount_hd_anim_bind_jnt', (74, 0, 174), 92, 34, 4), None, (('SNDxDWDS', 'Death 1', 0),)),
         'waverider': (('bone_head', (7, 0, 199), 66, 52, 13), None, (('SNDxDWDS', 'Death 1', 0), ('SNDxDNSR', 'Death 1', 120))),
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
    import rf_vashj
    out = [QUEEN]
    for d in (rf_map.NAGA + r'\Unit\Hero Naga Royal Guard Reforged', LORD, os.path.dirname(QUEEN), CREEPS, os.path.dirname(rf_vashj.ZARJIRA)):
        for at, dirs, names in os.walk(d):
            dirs.sort()
            out += [os.path.join(at, n) for n in sorted(names) if n.lower().endswith(('.mdx',) + K.EXT)]
    return out
