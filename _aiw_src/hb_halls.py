"""The buildings of the Highborne race, each with a shape of its own, made of the parts in hb_kit.py.

The style is that of the old empire of the night elves as Suramar and the pictures of Zin-Azshari show it: domes of blue
and violet scales between gold ribs, pointed arches on columns with lotus heads, moons of gold, windows with the light of
the Well behind them, water, wisteria and cypresses. building(key) -> model, the pictures come from hb_art.py."""
import math
import random

import forge as F
import hb_art as A
import hb_kit as H
import kitbash as KB
import vd_kit as K
from hb_kit import Kit, UP, add, arc, at, box, circle, mix, polar, shape, way

LARGE = ('SNDxDHLB', 'UBRxDHLB', 'SPNxDNAM')
MIDDLE = ('SNDxDHLB', 'UBRxDHMB', 'SPNxDNAM')
SMALL = ('SNDxDHLS', 'UBRxDHSB', 'SPNxDNAS')
GLOW = {'blue': ('Textures\\Blue_Glow2.blp', ((.45, .75, 1.0), (.70, .90, 1.0), (.35, .50, 1.0))), 'violet': ('Textures\\Purple_Glow.blp', ((.70, .50, 1.0), (.85, .70, 1.0), (.50, .25, 1.0))),
        'gold': ('Textures\\Yellow_Glow.blp', ((1.0, .85, .50), (1.0, .95, .75), (1.0, .60, .25)))}


# --------------------------------------------------------------------------- how a building comes and goes
def leaves(k, name, c, t0, t1, sink=0.0):
    """what the last tier had and this one has not: it goes between t0 and t1 of the birth"""
    L = k.life
    return {k.limb(name, L.move([(t0, (0, 0, 0)), (t1, (0, 0, -sink))], [(0, (0, 0, -sink))], (0, 0, -sink)), L.size([(0, 1.0), (t0, 1.0), (t1, 0.0)], None, 0.0), at=c): 1.0}


def spots(top, first, second, third=(-60, 60, 50), rally=(150, 0, 0)):
    return {'Overhead Ref': (0, 0, top), 'Origin Ref': (0, 0, 0), 'Sprite First Ref': first, 'Sprite Second Ref ': second, 'Sprite Third Ref': third, 'Sprite RallyPoint Ref': rally}


def motes(name, c, wide, rate, colour='blue', rise=26.0, life=3.0, size=(3.0, 7.0, 2.0), **kw):
    """sparks of light that rise slowly"""
    return dict(dict(name=name, picture=GLOW[colour][0], at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=24.0, colours=GLOW[colour][1], alpha=(0, 220, 0), flags=0x8000), **kw)


def part(k, name, c, how=None, t0=0.0, t1=0.0, high=100.0, late=.35, on=0, topple=None, far=0.0, **kw):
    """the bone of a part of the building with its foot (or middle) at c. how it comes between t0 and t1 of the birth: 'up' it
    grows out of its foot, 'size' out of its middle, 'down' it settles from above, 'out' it climbs out of the ground, None it
    stands there already. At the end it sinks from `late` on by its height; topple: (axis, degrees) it falls over"""
    L = k.life
    gone = high + c[2] + 34
    q = late + (1 - late) * .45
    end = [(late, (0, 0, 0)), (q, (0, 0, -.12 * gone)), (1, (0, 0, -gone))] if not on else None
    tr = []
    if how == 'out':
        tr.append(L.move([(t0, (0, 0, -gone)), (t0 + (t1 - t0) * .85, (0, 0, 1.5)), (t1, (0, 0, 0))], end))
    elif how == 'down':
        tr.append(L.move([(t0, (0, 0, far or 90)), (t0 + (t1 - t0) * .85, (0, 0, -1.5)), (t1, (0, 0, 0))], end))
    elif end:
        tr.append(L.move(None, end))
    out = None if on else [(0, 1.0), (.93, 1.0), (1, 0.0)]      # nothing may be left of it, however it fell
    if how == 'up':
        tr.append(L.size([(max(0, t0 - .002), 0.0), (t0, (1, 1, .01)), (t0 + (t1 - t0) * .8, (1, 1, 1.04)), (t1, 1.0)], out))
    elif how == 'size':
        tr.append(L.size([(t0, 0.0), (t0 + (t1 - t0) * .75, 1.07), (t1, 1.0)], out))
    elif how == 'down':
        tr.append(L.size([(t0, 0.0), (t0 + (t1 - t0) * .35, 1.0), (t1, 1.0)], out))
    elif out:
        tr.append(L.size(None, out))
    if topple:
        tr.append(L.lean(topple[0], None, [(0, 0), (late * .6, topple[1] * .04), (late + (1 - late) * .5, topple[1] * .6), (1, topple[1])]))
    return k.limb(name, *tr, at=c, on=on, **kw)


HIT = {'Attack': [(0, 1.0), (.14, .74), (.32, 1.6), (.65, .95), (1, 1.0)]}


def glow(k, name, c, r, t0=.88, on=0, colour='violet', work=1.35, far=3.2, ms=2300, high=0.0, ball=True):
    """a burning stone that lights up at t0 of the birth (below 0: burns from the beginning) and goes out at the end, with
    its light"""
    L = k.life
    b = k.limb(name, L.size([(t0, 0.0), (t0 + .05, 1.4), (t0 + .09, 1.0)] if t0 >= 0 else None, [(0, 1.0), (.10, 1.5), (.20, 0.0)], work=[(0, 1.0), (.25, work), (.5, 1.0), (.75, work), (1, 1.0)], extra=HIT), at=c, on=on)
    seen = k.limb(name + 'Light', L.pulse(.92, 1.10, ms), at=c, on=b, face=True)
    if ball:
        H.ball(k, c, r, {b: 1.0}, colour, 10, 7)
    H.light(k, c, r * far, seen, H.SHINE.get(colour, H.HALO))
    return b


def float_(k, name, c, h, r, seed=1, t0=.84, blue=False, on=0, ms=4600, turn=9000, hang=5.0, n=6):
    """a crystal that hangs in the air and turns; it comes down from above and falls at the end"""
    L = k.life
    b = k.limb(name, L.move([(t0, (0, 0, 60)), (t0 + .08, (0, 0, -2)), (t0 + .10, (0, 0, 0))] if t0 >= 0 else None, None if on else [(.06 + .02 * (seed % 5), (0, 0, 0)), (.40 + .03 * (seed % 4), (0, 0, -c[2] + 4)), (.75, (0, 0, -c[2] + 4)), (1, (0, 0, -c[2] - h))]),
               L.size([(t0, 0.0), (t0 + .05, 1.0)] if t0 >= 0 else None), at=c, on=on)
    d = k.limb(name + 'Float', L.hover(hang, ms, seed * 1.3), L.turning(turn, 1 if seed % 2 else -1), at=c, on=b)
    H.shard(k, c, h, r, {d: 1.0}, seed, n, blue)
    k.glint(c, r * 2.6, {d: 1.0}, H.WELL if blue else H.HALO)
    return d


def halo_ring(k, name, c, axis, R, r=2.6, t0=.80, on=0, stand=1, work=3, stones=0, stars=0, blue=False, wide=1.5, n=None):
    """a ring of gold that turns around c"""
    L = k.life
    b = k.limb(name + 'Hang', L.size([(t0, .02), (t0 + .10, 1.08), (t0 + .13, 1.0)] if t0 >= 0 else None, None if on else [(0, 1.0), (.20, 1.05), (.45, 0.0)]), at=c, on=on)
    s = k.limb(name, L.spin(axis, stand, work, 4 if stand > 0 else -4, .4), at=c, on=b)
    ax = KB.unit(axis)
    x = KB.unit(add((1, 0, 0), ax, -ax[0]))
    y = KB.cross(ax, x)
    P = lambda d, q=R: add(add(c, x, q * math.cos(math.radians(d))), y, q * math.sin(math.radians(d)))
    n = n or max(16, int(R / 3.2))
    H.gild(k, [P(360.0 * i / 24) for i in range(24)], r, {s: 1.0}, out=lambda f: KB.unit(add(P(360 * f), c, -1)), n=n, closed=True, wide=wide)
    for i in range(stones):
        d = 360.0 * i / stones
        H.gem(k, P(d, R + r * .2), P(d, R + r * 4.2), r * 1.1, {s: 1.0}, i + 3, 5, blue=blue)
    for i in range(stars):
        d = 360.0 * (i + .5) / stars
        H.star(k, P(d), KB.unit(add(P(d), c, -1)), ax, r * 2.7, {s: 1.0}, thick=.6)
    return s


def circle_of_signs(k, r, z=2.0, t=.90, on=0, stay=False):
    """the circle on the ground in which a building is called up; stay: it is seen during the work as well"""
    L = k.life
    b = k.limb('Summoning', L.size([(0, .05), (.05, 1.0), (t - .08, 1.0), (t, 0.0)], [(0, 0)], rest=0.0, work=[(0, 0.0), (.12, 1.0), (.88, 1.0), (1, 0.0)] if stay else None), at=(0, 0, z), on=on)
    c = k.limb('SummoningTurn', L.turning(9000, -1), at=(0, 0, z), on=b)
    H.runes(k, (0, 0, z), r, {c: 1.0})


def flag(k, name, X, wide, long_, W, **kw):
    """a banner that hangs on the part W and stirs"""
    p, on = X(0, 0, 0), next(iter(W))
    m = k.limb(name, k.life.sway(way(X, 0, 1), 2.4, 3300 + int(97 * (abs(p[0]) + abs(p[1]))) % 1500, p[1] * .1), at=p, on=on)
    H.banner(k, X, wide, long_, W, {m: 1.0}, seed=p[0] + p[1], **kw)


# --------------------------------------------------------------------------- small houses that come again
def kiosk(k, c, W, r=17.0, h=50.0, n=6, high=0.0, base=7.0, roof=None, lamp='violet', head=True, gores=6):
    """a round pavilion on slim columns; high: a tower stands on it"""
    x, y, z = c
    H.stage(k, circle(r + 7.5, 12, 15, (x, y)), z, z + base, W, band=None, wall='stone', mid=(x, y), R=r + 8, rim=1.8, foot=False)
    z += base
    ph = 360.0 / n / 2
    H.arcade(k, circle(r, n, ph, (x, y)), z, z + h * .70, z + h * .93, z + h, W, 2.4, n=6, gap=3.2, thick=3.6, both=False, arch=6, bead=1.0)
    top = H.entablature(k, circle(r + 1.4, n, ph, (x, y)), z + h, W, 5.5, .8, cap=1.7, inside=5)
    if lamp:
        H.lantern(k, (x, y, z), 5.6, W, region=lamp, glow=.6)
    if not head:
        return top
    W = head if isinstance(head, dict) else W
    p = H.dome(k, (x, y, top - .6), r + 2.6, (r + 2.6) * 1.22, W, H.BULB, gores, 2, 1.1, foot=1.5)
    H.spike(k, add(p, UP, -1), r * 1.5, W, r * .16, 'moon')
    return top


def minaret(k, c, W, r, h, n=8, top='moon', gores=8, windows=True, dome=1.3):
    """a slim round tower on c with a gallery and a bulb of scales; returns the height of its tip"""
    x, y, z = c
    H.turned(k, 'stone', c, [(r * 1.12, -4, None), (r * 1.0, h * .20, None), (r * .84, h * .62, None)], W, n, None, H.around('stone', r))
    if windows:
        for d in (0, 120, 240):
            H.window(k, at(add(c, polar(r * .905, d, h * .30)), d), r * .30, h * .24, W, n=8, bead=.8)
    g = h * .62
    H.turned(k, 'trim', c, [(r * .84, g - 1, 1.0), (r * 1.0, g + r * .30, .55), (r * 1.34, g + r * .62, .06)], W, n * 2, 'lotus', .5, crease=60)
    H.entablature(k, circle(r * 1.30, n * 2, 0, (x, y)), z + g + r * .55, W, 5.0, .6, region='panel', cap=1.6, inside=r * .7)
    z2 = g + r * .55 + 5
    m = 6
    H.arcade(k, circle(r * .82, m, 30, (x, y)), z + z2, z + z2 + (h - z2) * .62, z + h - 5, z + h, W, r * .13, n=6, gap=r * .2, thick=2.6, both=False, arch=6, bead=.8)
    H.lantern(k, add(c, UP, z2), r * .34, W, region='violet', cap=False)
    H.entablature(k, circle(r * .90, m * 2, 0, (x, y)), z + h, W, 4.0, .5, cap=1.5, inside=r * .5)
    p = H.dome(k, add(c, UP, h + 6), r * .98, r * .98 * dome, W, H.BULB, gores, 2, 1.0, foot=1.3)
    H.spike(k, add(p, UP, -1), r * 1.7, W, r * .17, top)
    return z + h + 6 + r * .98 * dome + r * 1.7


def stairs(k, r0, r1, z0, z1, half, n, W, deg=0.0, **kw):
    H.flight(k, at((0, 0, 0), deg), r0, r1, z0, z1, half, n, W, **kw)


# --------------------------------------------------------------------------- the halls
def palace(tier):
    """Highborne Sanctum: a domed rotunda behind a portico, four pavilions around it. Spire of Eternity: a twisted spire has
    risen out of the dome, the pavilions have become towers. Palace of Zin-Azshari: two wings, a moon of gold behind the
    dome, water that falls from the terrace, a shaft of light out of the spire"""
    two, three = tier > 1, tier > 2
    top = (386, 610, 700)[tier - 1]
    k = Kit(('HighborneSanctum', 'SpireOfEternity', 'PalaceOfZinAzshari')[tier - 1], spots(top, (150, 110, 50), (150, -110, 50), (-120, 90, 60), (250, 0, 0)), (-190, -190, 0, 200, 190, (300, 420, 460)[tier - 1]),
            (((900, -230, 380), (0, 0, 170), 30), ((1140, -296, 500), (0, 0, 276), 32), ((1220, -320, 540), (0, 0, 300), 32))[tier - 1], LARGE,
            [motes('Motes', (0, 0, 60), 150, 5 + 3 * tier, 'violet', 30)] + ([motes('Motes2', (0, 0, 400), 34, 7, 'blue', 44)] if two else []))
    L = k.life
    new = tier == 1
    how = lambda *a: a if new else (None, 0, 0)
    base = part(k, 'Terrace', (0, 0, 0), *how('out', .02, .14), high=60, late=.62)
    one = {base: 1.0}
    X = at()
    H.stage(k, circle(192, 24, 7.5), 0, 18, one, R=192)
    H.stage(k, circle(139, 24, 7.5), 18, 34, one, R=139, band='panel', high=8)
    stairs(k, 236, 189, 0, 18, 35, 4, one, wall=9, carpet=15)
    stairs(k, 160, 136, 18, 34, 28, 3, one, wall=8, carpet=15)
    H.runner(k, X, [(189, 18.7), (160, 18.7)], 15, one)
    H.runner(k, X, [(136, 34.7), (80, 34.7)], 15, one)
    # the rotunda: its lower wall behind a ring of columns
    drum = part(k, 'Drum', (0, 0, 34), *how('up', .14, .34), high=160, late=.42)
    d = {drum: 1.0}
    wings = (3, 4, 11, 12) if three else ()
    H.bays(k, circle(80, 16, 11.25), 34, 108, d, [0 if i in (15,) + wings else 1 for i in range(16)])
    H.course(k, 'stone', [polar(80, a)[:2] for a in (-11.25, 11.25)], [(0, 34, None), (0, 150, None)], d, closed=False)
    H.portal(k, at((79.4, 0, 34)), 19, 66, d, 4.4)       # (the picture stands before the wall, which is 78.5 away here)
    ring = part(k, 'Colonnade', (0, 0, 34), *how('up', .22, .40), high=110, late=.36)
    c = {ring: 1.0}
    path = arc(108, 33.75, 326.25, 13)
    if three:
        for q in (path[0:3], path[5:9], path[11:14]):
            H.arcade(k, q, 34, 80, 101, 110, c, 4.3, False, 7, thick=6, both=False, arch=8)
    else:
        H.arcade(k, path, 34, 80, 101, 110, c, 4.3, False, 7, thick=6, both=False, arch=8)
    H.entablature(k, circle(110, 32), 110, c, 9, inside=6)
    roof = part(k, 'RingRoof', (0, 0, 121), *how('size', .40, .50), high=40, late=.30)
    H.turned(k, 'roof', (0, 0, 0), [(118, 121.5, 0), (99, 128, -20), (78, 143, -46)], {roof: 1.0}, 32, None, 12, crease=60)
    for i in range(16):
        o = polar(1, 11.25 + 22.5 * i)
        if abs(math.sin(math.radians(5.6 + 11.25 * i))) > .32:
            H.gild(k, [add((0, 0, 122.5), o, 118), add((0, 0, 129), o, 99), add((0, 0, 144), o, 79)], 1.5, {roof: 1.0}, out=UP, n=3, form=H.RIDGE)
    up = part(k, 'UpperDrum', (0, 0, 138), *how('up', .44, .54), high=70, late=.30)
    H.bays(k, circle(77, 16, 11.25), 138, 186, {up: 1.0})
    H.entablature(k, circle(77.5, 32), 186, {up: 1.0}, 10, region='panel', inside=8)
    # the portico
    por = part(k, 'Portico', (118, 0, 34), *how('up', .30, .44), high=80, late=.30)
    q = {por: 1.0}
    for x, y in ((150, 32), (150, 12.5), (150, -12.5), (150, -32), (121, 32), (121, -32)):
        H.column(k, (x, y, 34), 70, 5.0, q, 10)
    H.entablature(k, [(78, -37), (156, -37), (156, 37), (78, 37)], 104, q, 8, closed=False, inside=9)
    pr = part(k, 'PorticoRoof', (118, 0, 115), *how('down', .50, .60), high=60, late=.22, far=70)
    H.gable(k, X, 37, 156, 70, 115.5, 36, {pr: 1.0}, 5, (True, False))
    # the great dome
    dm = part(k, 'Dome', (0, 0, 199), *how('size', .54, .70), high=130, late=.22)
    tip = H.dome(k, (0, 0, 199), 81, 110, {dm: 1.0}, H.ONION, 16, 1, 2.6, foot=3)
    if not three:
        sp = leaves(k, 'OldNeedle', (0, 0, 304), .06, .20, 30) if two else {part(k, 'Needle', (0, 0, 304), 'up', .70, .78, high=90, late=.10, topple=((.5, 1, 0), 40)): 1.0}
        H.spike(k, (0, 0, 305), 80, sp, 7, 'moon')
    # the pavilions at the corners; later towers
    for i, a in enumerate((45, -45, 135, -135)):
        p = polar(163, a, 18)
        o = (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        b = part(k, 'Pavilion%d' % (i + 1), p, *how('up', .36 + .05 * i, .52 + .05 * i), high=(120, 270, 290)[tier - 1], late=.12 + .05 * i, topple=(o, -30 if two else -8))
        z = kiosk(k, p, {b: 1.0}, head=leaves(k, 'OldHead%d' % (i + 1), add(p, UP, 58), .03 + .05 * i, .11 + .05 * i, 8) if tier == 2 else not two)
        if two:
            b2 = part(k, 'Tower%d' % (i + 1), (p[0], p[1], z), *(('up', .10 + .05 * i, .36 + .05 * i) if tier == 2 else (None, 0, 0)), high=0, on=b)
            minaret(k, (p[0], p[1], z), {b2: 1.0}, 16, 104 if i < 2 else 120)
    # what stands on the terraces
    trim = part(k, 'Trim', (0, 0, 18), *how('up', .80, .90), high=70, late=.40)
    t = {trim: 1.0}
    for i, a in enumerate((72, -72, 104, -104, 164, -164)):
        H.cypress(k, polar(162, a, 18), 78 - 6 * (i // 2 % 2), 14, t, i + 1)
    for i, a in enumerate((22, -22, 68, -68, 90, -90, 114, -114, 180)):
        H.bush(k, polar(177 if abs(a) != 22 else 166, a, 18), 10 + 2 * (i % 3), t, i + 1)
    for s in (1, -1):
        H.hook(k, polar(181, 17.5 * s, 18), 62, t, 100 * s, 10)
        H.newel(k, (133, 44 * s, 34), 6, 20, t, 'pot')
    for i, a in enumerate((45, -45) if three else (56.25, -56.25, 90, -90)):
        flag(k, 'Banner%d' % (i + 1), at(polar(113.5, a, 105), a), 27, 56, c)
    if two:
        spire(k, tier, tip)
    if three:
        crown(k, one)
    if new:
        circle_of_signs(k, 250)
    return k


def spire(k, tier, tip):
    """what rises out of the dome: a gallery, a slim drum, five ribs that wind around a light"""
    L = k.life
    new = tier == 2
    how = lambda *a: a if new else (None, 0, 0)
    b = part(k, 'Lantern', (0, 0, 270), *how('up', .20, .40), high=150, late=.12, topple=((.35, 1, 0), 26))
    W = {b: 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(30, 262, 1.0), (37, 276, .55), (47, 288, .05)], W, 24, 'lotus', .75, crease=60)
    H.stage(k, circle(47, 24), 284, 294, W, band=None, wall='stone', floor='floor', R=47, rim=2.2, foot=False)
    H.course(k, 'trimc', circle(45, 16), [(0, 295, 1.0), (0, 302, 0)], W, 'panel', H.natural('panel', 7))
    H.course(k, 'trim', circle(45, 16), [(-.6, 301.6, 1.0), (1.4, 302.4, .5), (-.8, 304, 0)], W, 'gold', 90)
    H.bays(k, circle(27, 8, 22.5), 294, 346, W)
    for x, y in circle(37, 8, 22.5):
        H.column(k, (x, y, 294), 46, 2.9, W, 6)
    H.entablature(k, circle(38, 16), 340, W, 7, inside=24)
    s = part(k, 'Spire', (0, 0, 350), *how('up', .38, .66), high=250, late=0, on=b)
    S = {s: 1.0}
    high = 560 if tier == 2 else 590
    r = shape((0, 36), (.10, 33), (.30, 22), (.62, 11.5), (1, 3.0))
    for i in range(5):
        pts = [polar(r(j / 12.0), 72 * i + 250 * (j / 12.0) ** .9, 349 + (high - 349) * j / 12.0) for j in range(13)]
        H.rib(k, pts, lambda f: 7.0 - 4.4 * f, S, lambda f, i=i: polar(1, 72 * i + 250 * f ** .9), 20, wide=.55)
    H.turned(k, 'crystal', (0, 0, 0), [(16, 350, .47), (12, 420, .30), (6, 510, .12), (1.5, high - 8, .02)], S, 8, None, 2.0, crease=30)
    for z, q in ((402, 27.5), (456, 17.5), (512, 10.5)):
        H.gild(k, [polar(q, 45 * i, z) for i in range(8)], 1.7, S, out=lambda f: polar(1, 360 * f), n=16, closed=True, wide=1.6)
    f_ = (1, 0, 0)
    H.crescent(k, (0, 0, high + 21), f_, UP, 23, S, n=16, thick=.26, deep=.7)
    glow(k, 'SpireLight', (0, 0, high + 27), 8.5 if new else 9.5, .66 if new else -1, s, 'violet', 1.5, 4.4)
    if new:
        halo_ring(k, 'SpireRing', (0, 0, 430), (.16, .05, 1), 46, 2.4, .70, stones=4, stars=4)
    else:                                                       # the same ring rises and widens
        r_ = k.limb('SpireRingLift', L.move([(0, (0, 0, -40)), (.48, (0, 0, -40)), (.62, (0, 0, 2)), (.65, (0, 0, 0))]), L.size([(0, .62), (.48, .62), (.62, 1.04), (.65, 1.0)], [(0, 1.0), (.20, 1.05), (.45, 0.0)]), at=(0, 0, 470))
        halo_ring(k, 'SpireRing', (0, 0, 470), (.16, .05, 1), 74, 3.6, -1, r_, stones=6, stars=6)
    for i in range(4):
        c = polar(112, 90 * i + 45, 292 + 14 * (i % 2))
        float_(k, 'Crystal%d' % (i + 1), c, 42, 8.5, i + 2, .72 + .02 * i) if new else float_there(k, 'Crystal%d' % (i + 1), c, 42, 8.5, i + 2)
    # ribs that lean from the towers against the drum
    fly = part(k, 'Flying', (0, 0, 120), *how('size', .34, .46), high=140, late=.26)
    for a in (45, -45, 135, -135):
        H.rib(k, [polar(150, a, 106), polar(132, a, 152), polar(108, a, 184), polar(84, a, 196)], lambda f: 6.6 - 1.6 * f, {fly: 1.0}, add(polar(.4, a), UP), 8, wide=.6)


def float_there(k, name, c, h, r, seed=1, **kw):
    return float_(k, name, c, h, r, seed, -1, **kw)


def crown(k, one):
    """what the third hall adds: wings, the moon, the falls, the gate, the light of the Well"""
    L = k.life
    for s in (1, -1):
        n = 'L' if s > 0 else 'R'
        # an apse at either side
        b = part(k, 'Wing' + n, (0, 96 * s, 34), 'up', .06, .28, high=130, late=.30)
        W = {b: 1.0}
        a0, a1 = (-10, 190) if s > 0 else (170, 370)
        p = arc(47, a0, a1, 8, (0, 96 * s))
        H.bays(k, p, 34, 104, W, closed=False)
        for x, y in p[1:-1]:
            H.column(k, (x + (x - 0) * .10, y + (y - 96 * s) * .10, 34), 66, 3.6, W, 6)
        e = arc(52, a0, a1, 16, (0, 96 * s))
        H.entablature(k, e, 100, W, 9, closed=False, inside=12)
        d = part(k, 'WingDome' + n, (0, 96 * s, 113), 'size', .28, .40, high=80, late=.18)
        t = H.dome(k, (0, 96 * s, 113), 50, 62, {d: 1.0}, H.ONION, 12, 1, 1.8, foot=2.4)
        H.spike(k, add(t, UP, -1.5), 38, {d: 1.0}, 3.6, 'star')
        # water from the upper terrace into a basin
        q = polar(150, 33 * s, 18)
        w = part(k, 'Basin' + n, q, 'up', .30, .40, high=40, late=.45)
        H.basin(k, q, 27, 11, {w: 1.0}, 16, 3)
        f = part(k, 'Falls' + n, polar(139, 33 * s, 36), 'up', .42, .50, high=30, late=.06)
        H.falls(k, [polar(122, 33 * s, 36), polar(140, 33 * s, 37), polar(147, 33 * s, 31), polar(149, 33 * s, 27)], 11, {f: 1.0}, polar(1, 33 * s, .5), 8)
        H.course(k, 'trim', H.moved(at(polar(128, 33 * s), 33 * s), box(-14, -14, 12, 14)), [(0, 34, .95), (1, 38, .6), (-1, 39.5, .4), (-3, 38, .1)], {f: 1.0}, 'gold', 80)
        # the horns of the gate at the stairs
        g = part(k, 'Gate' + n, polar(212, 16.5 * s, 0), 'up', .36, .56, high=150, late=.10, topple=((s, 0, 0), -34))
        G = {g: 1.0}
        x, y = polar(212, 16.5 * s)[:2]
        H.stage(k, box(x - 12, y - 12, x + 12, y + 12, 4), 0, 26, G, band='frieze', wall='stone', floor='stone', mid=(x, y), high=8)
        H.rib(k, [(x, y, 22), (x - 2, y + 12 * s, 66), (x - 6, y + 8 * s, 112), (x - 10, y - 14 * s, 146), (x - 12, y - 34 * s, 154)], lambda f: 11.5 * (1 - f) ** .8 + 1.0, G, (0, s, .35), 14, wide=.55)
        H.gild(k, [(x - 2, y + 2 * s, 74), (x + 6, y - 8 * s, 88), (x + 5, y - 13 * s, 82)], 1.4, G, n=5)
        H.lantern(k, (x + 5, y - 13 * s, 58), 7.0, G, region='violet')
        glow(k, 'GateLight' + n, (x + 5, y - 13 * s, 66), 4.0, .58, g, 'violet', far=5.0, ball=False)
    # the moon behind the dome, on two ribs
    m = part(k, 'Moon', (-74, 0, 190), 'size', .40, .60, high=260, late=.16, topple=((0, 1, 0), -26))
    M = {m: 1.0}
    H.crescent(k, (-74, 0, 330), (1, 0, 0), UP, 128, M, 104, .20, .50, 30)
    H.crescent(k, (-71, 0, 330), (1, 0, 0), UP, 112, M, 120, .05, 1.0, 24, tilt=0)
    for a in (-60, -30, 0, 30, 60):
        w = math.radians(180 + a)
        H.star(k, (-68, 122 * math.sin(w) * .90, 330 + 122 * math.cos(w) * .90), (1, 0, 0), UP, 11 if a else 16, M, long_=1.4, thick=.5)
    for s in (1, -1):
        H.rib(k, [(-120, 40 * s, 30), (-118, 74 * s, 120), (-96, 92 * s, 210), (-76, 100 * s, 262)], lambda f: 12 - 5 * f, M, (-.6, s, .1), 12, wide=.6)
    L_ = k.limb('WellShaft', L.size([(.74, (1, 1, 0)), (.84, 1.0)], [(0, 1.0), (.12, (1.6, 1.6, 1)), (.20, 0.0)], work=[(0, 1.0), (.5, (1.8, 1.8, 1.05)), (1, 1.0)]), at=(0, 0, 616), on=0)
    H.beam(k, (0, 0, 616), 250, 20, {L_: 1.0}, 3)
    for i in range(6):
        float_(k, 'WellCrystal%d' % (i + 1), polar(142 + 10 * (i % 2), 60 * i + 15, 372 + 18 * (i % 3)), 52, 10, i + 7, .60 + .02 * i, blue=True)


# --------------------------------------------------------------------------- the font
def font():
    """Font of Eternity: water of the Well in a great lotus of marble, a moon over its upper bowl that holds a crystal"""
    k = Kit('FontOfEternity', spots(212, (52, 40, 30), (52, -40, 30), (-40, 40, 30), (95, 0, 0)), (-76, -76, 0, 76, 76, 180),
            ((400, -114, 218), (0, 0, 84), 30), SMALL, [motes('Motes', (0, 0, 44), 30, 9, 'blue', 32)])
    L = k.life
    one = {part(k, 'Base', (0, 0, 0), 'out', .04, .20, high=20, late=.50): 1.0}
    H.stage(k, circle(76, 24, 7.5), 0, 9, one, R=76, rim=2.0, high=5.5)
    H.stage(k, circle(59, 24, 7.5), 9, 18, one, R=60, band='panel', rim=2.0, high=5.5)
    for a in (45, -45, 135, -135):
        H.newel(k, polar(66.5, a, 9), 4.6, 13, one, 'lamp', a)
    W = {part(k, 'Bowl', (0, 0, 17), 'up', .16, .32, high=30, late=.42): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(33, 17, 1.0), (42, 25, .55), (47.5, 33, .06)], W, 24, 'lotus', .75, crease=60)
    H.turned(k, 'trim', (0, 0, 0), [(47, 32.4, 1.0), (50.5, 33.6, .6), (49.5, 36.4, .3), (45.5, 36.6, .1), (44.8, 31, 0)], W, 24, 'gold', .9, crease=50)
    q = k.limb('Water', L.move([(.32, (0, 0, -14)), (.44, (0, 0, 0))], [(.10, (0, 0, 0)), (.40, (0, 0, -30)), (1, (0, 0, -90))]), L.size([(.30, 0.0), (.32, 1.0)], [(.40, 1.0), (.44, 0.0)]), at=(0, 0, 34))
    H.pool(k, (0, 0, 34), 45.4, {q: 1.0}, 24)
    t = k.limb('Signs', L.size([(.86, 0.0), (.94, 1.0)], [(0, 1.0), (.15, 0.0)], work=[(0, 1.0), (.5, 1.12), (1, 1.0)]), at=(0, 0, 35.2))
    H.runes(k, (0, 0, 35.2), 43, {k.limb('SignsTurn', L.turning(26000, 1), at=(0, 0, 35.2), on=t): 1.0})
    for i in range(8):                                          # the great petals open
        a = 45.0 * i + 22.5
        c = polar(47, a, 17)
        ax = (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        b = k.limb('Petal%d' % (i + 1), L.lean(ax, [(0, 34), (.30, 34), (.46 + .01 * i, -9), (.54 + .01 * i, 0)], [(0, 0), (.25, 0), (.70, -38), (1, -52)], work=[(0, 0), (.5, -3.2), (1, 0)]),
                   L.size([(.18, .0), (.20, .05), (.40 + .01 * i, 1.0)]), L.move(None, [(.45, (0, 0, 0)), (1, (0, 0, -96))]), at=c)
        H.petal(k, at((c[0], c[1], 0), a), [(0, 16), (9, 23), (16.5, 34), (20, 46), (18.5, 57), (13.5, 65)], shape((0, 9), (.28, 15.5), (.55, 16.5), (.80, 10.5), (1, .5)), {b: 1.0})
    # the stem and the upper bowl
    U = {part(k, 'Stem', (0, 0, 32), 'up', .40, .56, high=70, late=.14, topple=((.4, 1, 0), 22)): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(8.5, 33, 1.0), (6.0, 42, .6), (4.4, 62, .1)], U, 8, 'shaft', .25, crease=70)
    H.turned(k, 'trim', (0, 0, 0), [(4.2, 60, 1.0), (13, 66, .55), (19, 75, .05)], U, 14, 'lotus', .40, crease=60)
    H.turned(k, 'trim', (0, 0, 0), [(18.6, 74.4, 1.0), (21, 75.6, .6), (19.6, 77.6, .2), (17, 76.4, 0)], U, 14, 'gold', .5, crease=50)
    H.pool(k, (0, 0, 76), 17.6, U, 14)
    f = k.limb('Falls', L.size([(.515, 0.0), (.52, (1, 1, .02)), (.58, 1.0)], [(.04, 1.0), (.10, (1, 1, .02)), (.12, 0.0)]), at=(0, 0, 77))
    for i in range(4):
        a = 90.0 * i + 45
        H.falls(k, [polar(17.5, a, 77), polar(22.5, a, 75.5), polar(26, a, 62), polar(28, a, 35)], 4.4, {f: 1.0}, polar(1, a, .3), 6)
    m = part(k, 'Moon', (0, 0, 78), 'size', .56, .68, high=70, late=.10, topple=((0, 1, 0), 40))
    M = {m: 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(5.5, 75, 1.0), (2.4, 79, .5), (3.4, 84, .3), (1.6, 88, 0)], M, 8, 'gold', .25, crease=70)
    H.crescent(k, (0, 0, 118), (1, 0, 0), UP, 31, M, 92, .25, .60, 18)
    for a in (-52, 0, 52):
        w = math.radians(180 + a)
        H.star(k, (0, 31 * math.sin(w) * .90, 118 + 31 * math.cos(w) * .90), (1, 0, 0), UP, 5.4, M, long_=1.4, thick=.95)
    float_(k, 'Heart', (0, 0, 126), 54, 10.5, 3, .70, True, hang=3.0, turn=11000)
    halo_ring(k, 'Ring', (0, 0, 96), (.14, .05, 1), 35, 1.5, .74, stand=1, work=3, stones=4, blue=True)
    circle_of_signs(k, 96)
    return k


# --------------------------------------------------------------------------- the towers
def tower(kind):
    """Sentinel Tower: a slim round tower with an open belvedere under a dome. Moonfire Tower: a moon of gold in its stead, a
    burning moon stone in its arms. Arcane Tower: a cage of ribs that wind around a crystal"""
    first = kind == 'watch'
    top = {'watch': 292, 'moon': 296, 'arcane': 318}[kind]
    k = Kit({'watch': 'SentinelTower', 'moon': 'MoonfireTower', 'arcane': 'ArcaneTower'}[kind], spots(top, (40, 30, 40), (40, -30, 40), (-30, 30, 40), (80, 0, 0)), (-54, -54, 0, 54, 54, 260),
            ((610, -170, 330), (0, 0, 142), 30), SMALL, [motes('Motes', (0, 0, 176), 18, 5, 'blue' if kind == 'moon' else 'violet', 26)], K.SEQS[:3] + (K.ATTACK,) + K.SEQS[3:], -22.5)
    L = k.life
    how = lambda *a: a if first else (None, 0, 0)
    one = {part(k, 'Base', (0, 0, 0), *how('out', .04, .18), high=30, late=.55): 1.0}
    H.stage(k, circle(54, 8, 22.5), 0, 13, one, R=60, rim=2.2, high=7)
    H.stage(k, circle(42, 8, 22.5), 13, 24, one, R=48, band='panel', rim=2.0, high=6)
    for a in (45, -45, 135, -135):
        H.newel(k, polar(46.5, a, 13), 4.0, 12, one, 'ball', a)
    W = {part(k, 'Shaft', (0, 0, 22), *how('up', .16, .46), high=130, late=.30): 1.0}
    H.turned(k, 'stone', (0, 0, 0), [(31, 22, None), (28.5, 60, None), (25.5, 104, None), (24, 138, None)], W, 12, None, 1.0)
    H.turned(k, 'trim', (0, 0, 0), [(31.2, 23, 1.0), (33.6, 25, .6), (32.6, 29, .2), (30.6, 30, 0)], W, 12, 'gold', .6, crease=50)
    H.entablature(k, circle(26.6, 12, 0), 98, W, 7, .9, region='panel', cap=1.7)
    H.portal(k, at((29.0, 0, 24)), 9.5, 38, W, 3.4, frame=2.4, n=14)
    for a in (90, -90, 180):
        H.window(k, at(polar(26.4, a, 58), a), 6.0, 30, W, n=8, bead=.9)
    H.window(k, at((25.6, 0, 70)), 5.6, 22, W, n=8, bead=.9)
    B = {part(k, 'Ribs', (0, 0, 24), *how('up', .30, .54), high=130, late=.26): 1.0}
    for a in (45, -45, 135, -135):
        H.rib(k, [polar(43, a, 22), polar(38, a, 58), polar(30.5, a, 100), polar(31, a, 128), polar(39, a, 146)], lambda f: 6.2 - 2.4 * math.sin(math.pi * f), B, lambda f, a=a: add(polar(1, a), UP, .6 * f), 12, wide=.52)
    G = {part(k, 'Gallery', (0, 0, 134), *how('size', .50, .62), high=30, late=.20): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(24, 133, 1.0), (32, 143, .55), (41, 152, .05)], G, 16, 'lotus', .60, crease=60)
    H.stage(k, circle(41, 16, 0), 150, 158, G, band='frieze', R=43, rim=2.0, high=6, foot=False, wall='stone')
    V = G if first else leaves(k, 'OldParapet', (0, 0, 150), .04, .10, 8)
    H.course(k, 'trimc', circle(38.5, 16, 0), [(0, 158, 1.0), (0, 165, 0)], V, 'panel', H.natural('panel', 7))
    H.course(k, 'trim', circle(38.5, 16, 0), [(-.6, 164.6, 1.0), (1.4, 165.6, .5), (-1.4, 167, 0)], V, 'gold', 90)
    V = {part(k, 'Belvedere', (0, 0, 158), 'up', .60, .74, high=50, late=.12, topple=((.6, 1, 0), 24)): 1.0} if first else leaves(k, 'OldBelvedere', (0, 0, 158), .01, .12, 40)
    H.arcade(k, circle(27, 6, 30), 158, 190, 201, 206, V, 2.9, n=6, gap=4.2, thick=4.4, both=False, arch=8, bead=1.2)
    H.entablature(k, circle(28.6, 12, 0), 206, V, 6, .8, cap=1.8, inside=5)
    p = H.dome(k, (0, 0, 214), 30.5, 40, V, H.BULB, 8, 2, 1.7, foot=2.0)
    H.spike(k, add(p, UP, -1), 42, V, 4.0, 'moon')
    if first:
        glow(k, 'Beacon', (0, 0, 180), 7.5, .80, colour='violet', far=3.0)
        halo_ring(k, 'Ring', (0, 0, 180), (.3, .2, 1), 15, 1.2, .82, stand=1, work=3)
    elif kind == 'moon':
        V = {part(k, 'Cradle', (0, 0, 158), 'up', .10, .36, high=40, late=.14): 1.0}
        H.turned(k, 'trim', (0, 0, 0), [(19, 157, 1.0), (14, 163, .6), (8, 170, .3), (10, 175, .1)], V, 12, 'gold', .5, crease=60)
        H.turned(k, 'trim', (0, 0, 0), [(6, 168, 1.0), (13, 175, .55), (19, 183, .05)], V, 12, 'lotus', .4, crease=60)
        H.turned(k, 'trim', (0, 0, 0), [(18.6, 182.4, 1.0), (20.8, 183.6, .6), (19.4, 185.4, .2), (16.2, 184.2, 0)], V, 12, 'gold', .6, crease=50)
        H.pool(k, (0, 0, 184), 17.0, V, 12)
        for i in range(4):                                      # four horns around it
            a = 90 * i + 45
            b = k.limb('Horn%d' % (i + 1), L.size([(.08, .02), (.34, 1.05), (.42, 1.0)]), L.move(None, [(.20, (0, 0, 0)), (1, (0, 0, -230))]), at=polar(36, a, 156))
            H.gild(k, [polar(36, a, 155), polar(45, a, 170), polar(46, a, 190), polar(36, a, 208), polar(24, a, 216)], lambda f: 4.4 * (1 - f) ** .8 + .35, {b: 1.0}, out=lambda f, a=a: add(polar(1, a), UP, .4), n=10, wide=.62)
            H.gem(k, polar(45, a, 168), polar(53, a, 178), 2.6, {b: 1.0}, i + 2, 5, blue=True)
        c = (0, 0, 232)
        m = k.limb('Moon', L.size([(.34, 0.0), (.60, 1.06), (.66, 1.0)], [(.16, 1.0), (.62, .5), (.70, 0.0)]), L.move(None, [(.08, (0, 0, 0)), (.60, (30, 0, -200)), (1, (30, 0, -300))]), at=c)
        n = k.limb('MoonHang', L.hover(2.6, 5200), at=c, on=m)
        H.crescent(k, c, (1, 0, 0), UP, 41, {n: 1.0}, 100, .27, .62, 22)
        for a in (-56, -28, 0, 28, 56):
            w = math.radians(180 + a)
            H.star(k, (0, 41 * math.sin(w) * .89, 232 + 41 * math.cos(w) * .89), (1, 0, 0), UP, 6.4 if a else 8.5, {n: 1.0}, long_=1.4, thick=1.0)
        o = k.limb('Orb', L.size([(.60, 0.0), (.68, 1.25), (.74, 1.0)], [(0, 1.0), (.10, 1.4), (.22, 0.0)], work=[(0, 1.0), (.5, 1.12), (1, 1.0)], extra={'Attack': [(0, 1.0), (.14, .82), (.30, 1.34), (.62, .96), (1, 1.0)]}), at=add(c, UP, 5), on=n)
        H.ball(k, add(c, UP, 5), 18.5, {o: 1.0}, 'moon', 14, 9)
        H.light(k, add(c, UP, 5), 60, k.limb('OrbLight', L.pulse(.92, 1.10, 2700), at=add(c, UP, 5), on=o, face=True), mat='aura')
        for i in range(3):
            float_(k, 'Star%d' % (i + 1), polar(58, 120 * i + 60, 206), 17, 4.0, i + 1, .72 + .02 * i, True, hang=3)
    else:
        V = {part(k, 'Cage', (0, 0, 156), 'up', .10, .50, high=120, late=.12, topple=((.5, 1, 0), 30)): 1.0}
        r = shape((0, 27), (.18, 30), (.42, 29), (.70, 15), (1, 3.4))
        for i in range(5):
            f_ = lambda f, i=i: 72 * i + 190 * f
            H.rib(k, [polar(r(j / 11.0), f_(j / 11.0), 156 + 122 * j / 11.0) for j in range(12)], lambda f: 5.6 - 3.2 * f, V, lambda f, i=i: polar(1, 72 * i + 190 * f), 16, wide=.56)
        for z, q in ((174, 32), (236, 17.5)):
            H.gild(k, [polar(q, 45 * i, z) for i in range(8)], 1.8, V, out=lambda f: polar(1, 360 * f), n=16, closed=True, wide=1.5, form=H.RIDGE)
        H.crescent(k, (0, 0, 294), (1, 0, 0), UP, 14, V, n=14, thick=.28, deep=.7)
        H.ball(k, (0, 0, 298), 5.2, V, 'violet', 8, 6)
        o = k.limb('Heart', L.size([(.44, 0.0), (.56, 1.15), (.62, 1.0)], [(0, 1.0), (.12, 1.3), (.24, 0.0)], work=[(0, 1.0), (.5, 1.12), (1, 1.0)], extra={'Attack': [(0, 1.0), (.14, .82), (.30, 1.34), (.62, .96), (1, 1.0)]}), at=(0, 0, 196))
        t = k.limb('HeartTurn', L.turning(7000, 1), L.hover(2.5, 4100), at=(0, 0, 196), on=o)
        H.shard(k, (0, 0, 196), 58, 12.5, {t: 1.0}, 5, 7)
        H.light(k, (0, 0, 198), 40, k.limb('HeartLight', L.pulse(.90, 1.12, 2300), at=(0, 0, 198), on=o, face=True))
        halo_ring(k, 'Ring', (0, 0, 200), (.18, -.10, 1), 49, 2.4, .60, stand=1, work=3, stones=6, stars=6)
        for i in range(4):
            a = 90 * i + 45
            b = k.limb('Thorn%d' % (i + 1), L.size([(.08, .02), (.30, 1.0)]), L.move(None, [(.20, (0, 0, 0)), (1, (0, 0, -230))]), at=polar(38, a, 156))
            H.gem(k, polar(38, a, 154), polar(47, a, 184), 5.0, {b: 1.0}, i + 5, 6)
    flag(k, 'Banner', at((43.6, 0, 151)), 22, 44, G)
    if first:
        circle_of_signs(k, 72)
    return k


# --------------------------------------------------------------------------- the barracks
def glaive(k, name, c, R, on, t0):
    """a moon glaive of three blades that turns over its stand"""
    L = k.life
    b = k.limb(name, L.size([(t0, 0.0), (t0 + .08, 1.1), (t0 + .11, 1.0)], [(0, 1.0), (.25, 0.0)]), at=c, on=on)
    s = k.limb(name + 'Turn', L.spin(UP, 1, 4, 6), at=c, on=b)
    h = k.limb(name + 'Hang', L.hover(3.0, 4800), at=c, on=s)
    W = {h: 1.0}
    for i in range(3):
        a = 120.0 * i + 90
        o = (0.0, math.cos(math.radians(a)), math.sin(math.radians(a)))
        q = (0.0, -o[2], o[1])
        P = lambda u, v: add(add(c, o, u * R), q, v * R)
        rows = []
        for f, w, v in ((0, .10, .0), (.25, .15, .04), (.5, .17, .13), (.75, .13, .27), (1.0, .01, .50)):
            e = P(.16 + .84 * f - .10 * f * f, v)
            rows.append([add(e, q, -w * R), add(e, (1, 0, 0), .055 * R * (1 - .8 * f)), add(e, q, w * R), add(e, (1, 0, 0), -.055 * R * (1 - .8 * f)), add(e, q, -w * R)])
        g = F.loft(rows, [[(0, 0)] * 5] * 5, W, False, 30)
        H.skinned(k, K.outward(g) if hasattr(K, 'outward') else g, W, 'steel')
    H.gild(k, [add(c, (0, math.cos(math.radians(45 * i)), math.sin(math.radians(45 * i))), R * .22) for i in range(8)], R * .055, W, out=(1, 0, 0), n=16, closed=True, wide=1.3)
    H.ball(k, c, R * .13, W, 'violet', 8, 6)
    return b


def rack(k, X, W, n=4, swords=True):
    """a stand with moon blades and shields"""
    for y in (-1, 1):
        H.gild(k, [X(0, 13.0 * n / 2 * y, 0), X(0, 13.0 * n / 2 * y, 27)], 1.6, W, out=way(X, 1, 0), n=1, form=H.WIRE)
        H.ball(k, X(0, 13.0 * n / 2 * y, 28.5), 2.4, W, 'gilt', 6, 4)
    H.gild(k, [X(0, -6.6 * n, 21), X(0, 6.6 * n, 21)], 1.5, W, out=way(X, 1, 0), n=1, form=H.WIRE)
    for i in range(n):
        y = 13.0 * (i - (n - 1) / 2.0)
        if swords and i % 2 == 0:
            Y = lambda x, a, z, y=y: X(x + 5.0 - z * .22, y + a, 20 + z)
            H.slab(k, Y, 6.5, 34, W, 'blade', thick=1.2, shape_=[(-.42, -.36), (0, -.5), (.42, -.36), (.42, .5), (-.42, .5)])
            H.gild(k, [Y(0, -5, 16.5), Y(0, 5, 16.5)], 1.2, W, out=way(X, 1, 0), n=1, form=H.WIRE)
            H.gild(k, [Y(0, 0, 16), Y(0, 0, 24)], 1.0, W, out=way(X, 1, 0), n=1, form=H.WIRE)
        else:
            Y = lambda x, a, z, y=y: X(x + 5.0 - z * .22, y + a, 15 + z)
            H.slab(k, Y, 17, 22, W, 'shield', thick=1.4, mat='workc', shape_=[(-.02, -.49), (.34, -.16), (.46, .30), (.02, .49), (-.46, .30), (-.36, -.16)])


def butt(k, X, r, W):
    """a round target on three legs"""
    q = [(math.cos(2 * math.pi * i / 16) / 2.0, math.sin(2 * math.pi * i / 16) / 2.0) for i in range(16)]
    Y = lambda x, y, z: X(x - z * .25, y, r * 1.35 + z)
    H.slab(k, Y, 2 * r, 2 * r, W, 'target', x=2.0, thick=0, mat='workc', shape_=q, back=False)
    rows = [[Y(2.0, r * math.cos(2 * math.pi * i / 16), r * math.sin(2 * math.pi * i / 16)), Y(-3.5, r * .96 * math.cos(2 * math.pi * i / 16), r * .96 * math.sin(2 * math.pi * i / 16))] for i in range(17)]
    k.put('work', F.loft(rows, [[A.uv('wood', i / 16.0, .30), A.uv('wood', i / 16.0, .40)] for i in range(17)], W, False, 60))
    H.plate(k, 'work', Y, [(y * 1.92 * r, z * 1.92 * r) for y, z in q], W, lambda y, z: A.uv('wood', .5 + .45 * y / r, .5 + .45 * z / r), (0.0, 0.0), -3.5, True)
    for y in (-.62, .62):
        H.gild(k, [X(4, y * r * 1.25, 0), X(-r * .15 - 2, y * r * .5, r * 2.1)], 1.5, W, out=way(X, 1, 0), n=1, form=H.WIRE)
    H.gild(k, [X(-r * 1.0, 0, 0), X(-r * .15 - 4, 0, r * 2.0)], 1.5, W, out=way(X, 1, 0), n=1, form=H.WIRE)


def barracks():
    """Guard Barracks: three wings around a yard for the drill, a gate between two round towers with steep roofs"""
    k = Kit('GuardBarracks', spots(262, (110, 95, 60), (110, -95, 60), (-110, 60, 70), (205, 0, 0)), (-165, -165, 0, 165, 165, 190),
            ((760, -240, 400), (0, 0, 92), 30), LARGE, turn=-25)
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .14, high=20, late=.62): 1.0}
    H.stage(k, box(-164, -164, 150, 164, 26), 0, 12, one, R=172, mid=(18, 0), rim=2.2, high=7)
    stairs(k, 180, 148, 0, 12, 30, 3, one, wall=8, carpet=14)
    H.runner(k, at(), [(148, 12.7), (56, 12.7)], 14, one)
    z = 12
    # the wing at the back
    W = {part(k, 'Back', (-112, 0, z), 'up', .12, .30, high=75, late=.36): 1.0}
    H.bays(k, box(-146, -126, -78, 126), z, z + 68, W, (6, 0, 0, 0))
    H.course(k, 'stone', [(-78, 126), (-146, 126), (-146, -126), (-78, -126)], [(0, z, None), (0, z + 68, None)], W, closed=False)
    H.entablature(k, box(-146, -126, -78, 126), z + 68, W, 7, inside=4)
    R_ = {part(k, 'BackRoof', (-112, 0, 88), 'down', .36, .46, high=60, late=.26, far=80): 1.0}
    H.gable(k, at((-112, 0, 0), 90), 34, 126, -126, 89, 42, R_, 6, (True, True))
    # the wings at the sides
    for s in (1, -1):
        n = 'L' if s > 0 else 'R'
        w = part(k, 'Wing' + n, (-14, 112 * s, z), 'up', .20, .36, high=65, late=.33)
        W = {w: 1.0}
        y0, y1 = (84, 142) if s > 0 else (-142, -84)
        p = box(-80, y0, 46, y1)
        H.bays(k, p, z, z + 54, W, (0, 0, 0, 4) if s > 0 else (0, 4, 0, 0))
        H.course(k, 'stone', [(46, y0), (46, y1), (-80, y1)] if s > 0 else [(-80, y0), (46, y0), (46, y1)], [(0, z, None), (0, z + 54, None)], W, closed=False)
        H.portal(k, at((46.9, 113 * s, z)), 13, 38, W, 3.0, frame=2.8, n=16)
        H.entablature(k, p, z + 54, W, 6, inside=4, cap=2.0)
        r = {part(k, 'WingRoof' + n, (-14, 113 * s, 74), 'down', .42, .52, high=50, late=.22, far=80): 1.0}
        H.gable(k, at((0, 113 * s, 0)), 29, 46, -84, 74, 34, r, 5.5, (True, False))
        # the curtain wall from the wing to the gate
        c = {part(k, 'Curtain' + n, (110, 120 * s, z), 'up', .28, .40, high=50, late=.40): 1.0}
        q = [(120, 88), (120, 146), (46, 146), (46, 136), (110, 136), (110, 88)]
        q = q if s > 0 else [(x, -y) for x, y in q[::-1]]
        H.course(k, 'stone', q, [(1.5, z, None), (1.5, z + 4, None), (0, z + 6, None), (0, z + 36, None)], c)
        H.course(k, 'trim', q, [(-.2, z + 35.6, 1.0), (2.0, z + 37, .6), (1.6, z + 40, .3), (-5, z + 41.5, 0)], c, 'gold', 120.0)
        H.newel(k, (115, 141 * s, z), 9, 50, c, 'moon', 45)
        # the round tower beside the gate
        t = part(k, 'Tower' + n, (112, 62 * s, z), 'up', .24, .48, high=150, late=.20, topple=((-s, -.6, 0), -24))
        T = {t: 1.0}
        m = (112, 62 * s, 0)
        H.stage(k, circle(33, 12, 15, m[:2]), z, z + 12, T, band=None, wall='ashlar', floor='stone', mid=m[:2], rim=2.0)
        H.turned(k, 'stone', m, [(29.5, z + 11, None), (27, z + 60, None), (26, z + 100, None)], T, 12, None, 1.0)
        H.entablature(k, circle(27.6, 12, 0, m[:2]), z + 50, T, 6, .8, region='panel', cap=1.7)
        for a in (0, 180 + 60 * s, -90 * s):
            H.window(k, at(add(m, polar(26.8, a, z + 66)), a), 6.4, 28, T, n=8)
        H.turned(k, 'trim', m, [(26, z + 98, 1.0), (31, z + 105, .55), (37, z + 111, .05)], T, 16, 'lotus', .5, crease=60)
        H.entablature(k, circle(36, 16, 0, m[:2]), z + 110, T, 7, .8, cap=2.2, inside=12)
        e = part(k, 'Cap' + n, add(m, UP, z + 120), 'down', .54, .64, high=80, late=.16, far=100, topple=((-s, -.8, 0), -40))
        E = {e: 1.0}
        H.cone(k, add(m, UP, z + 120), 38, 66, E, 14, .26, eave=2.6, rows=5, ribs=7)
        H.spike(k, add(m, UP, z + 183), 46, E, 3.8, 'star')
        flag(k, 'Banner' + n, at(add(m, (28.5, 0, z + 106))), 24, 62, T)
        H.hook(k, (136, 100 * s, 12), 56, c, 0, 10)
    # the gate
    g = {part(k, 'Gate', (112, 0, z), 'up', .40, .54, high=110, late=.30): 1.0}
    X = H.spandrel(k, (112, -37), (112, 37), z + 48, z + 88, z + 98, g, 5, 16, 14, 2.0)
    H.entablature(k, box(103, -36, 121, 36), z + 98, g, 9, inside=9, cap=2.2)
    H.slab(k, at((121.5, 0, z + 90)), 20, 20, g, 'emblem', back=False, shape_=[(math.cos(2 * math.pi * i / 16) / 2.05, math.sin(2 * math.pi * i / 16) / 2.05) for i in range(16)])
    H.crescent(k, (112, 0, z + 143), (1, 0, 0), UP, 31, g, 100, .26, .60, 20)
    H.turned(k, 'trim', (112, 0, 0), [(9, z + 109, 1.0), (4, z + 114, .5), (6, z + 118, .2)], g, 8, 'gold', .3, crease=60)
    H.star(k, (112, 0, z + 143), (1, 0, 0), UP, 13, g, long_=1.5, thick=.3)
    # the yard
    y = {part(k, 'Yard', (0, 0, z), 'up', .64, .74, high=50, late=.36): 1.0}
    for s in (1, -1):
        butt(k, at((-62, 34 * s, z)), 15, y)
        rack(k, at((4, 74 * s, z), -90 * s), y, 5)
    H.stage(k, circle(17, 8, 22.5, (14, 0)), z, z + 12, y, band=None, wall='stone', floor='stone', mid=(14, 0), rim=1.8)
    H.turned(k, 'trim', (14, 0, 0), [(10, z + 12, 1.0), (6, z + 16, .5), (8, z + 21, .1)], y, 8, 'gold', .3, crease=60)
    H.lid(k, (14, 0, z + 21), 8, y, 'violet')
    glaive(k, 'Glaive', (14, 0, z + 48), 25, 0, .80)
    glow(k, 'GlaiveLight', (14, 0, z + 24), 3.0, .84, colour='violet', far=6.0)
    circle_of_signs(k, 200)
    return k


# --------------------------------------------------------------------------- small things
def disc(k, c, r, W, n=24, region=True):
    """a round floor with the picture of the rose of petals"""
    p = H.halved(circle(r, n, 180.0 / n, c[:2]), c[:2])
    look = lambda x, y: A.uv('floor', min(1.0, abs(x - c[0]) / r), 1 - min(1.0, abs(y - c[1]) / r))
    k.put('work', F.part([c] + [(x, y, c[2]) for x, y in p], [look(*c[:2])] + [look(x, y) for x, y in p], [(0, 1 + i, 1 + (i + 1) % len(p)) for i in range(len(p))], W, 20))


def log(k, p, q, r, W, n=7, seed=0):
    """a trunk from p to q, its cut ends showing"""
    d = KB.unit(tuple(b - a for a, b in zip(p, q)))
    x = KB.unit(KB.cross(d, UP))
    y = KB.cross(x, d)
    ring = lambda c: [add(add(c, x, r * math.cos(2 * math.pi * i / n + seed)), y, r * math.sin(2 * math.pi * i / n + seed)) for i in range(n + 1)]
    a, b = ring(p), ring(q)
    k.put('work', F.loft([[u, v] for u, v in zip(a, b)], [[A.uv('bark', 0, i / float(n)), A.uv('bark', 1, i / float(n))] for i in range(n + 1)], W, False, 80))
    for ring_, s in ((a, -1), (b, 1)):
        k.put('work', K.flat(ring_[:-1], [A.uv('log', .5 + .46 * math.cos(2 * math.pi * i / n), .5 + .46 * math.sin(2 * math.pi * i / n)) for i in range(n)], W, tuple(s * v for v in d)))


def crate(k, X, a, b, h, W, lid=True, region='wood', edge=1.2):
    """a chest of planks with gold edges"""
    q = [X(x * a / 2, y * b / 2) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    for i in range(4):
        p, r = q[i], q[(i + 1) % 4]
        w = b if i % 2 == 0 else a
        n = way(X, *((1, 0), (0, 1), (-1, 0), (0, -1))[i])
        k.put('work', K.flat([p, r, add(r, UP, h), add(p, UP, h)], [A.uv(region, .1, .95), A.uv(region, min(.95, .1 + w / 60.0), .95), A.uv(region, min(.95, .1 + w / 60.0), max(.05, .95 - h / 32.0)), A.uv(region, .1, max(.05, .95 - h / 32.0))], W, n))
    if lid:
        k.put('work', K.flat([add(p, UP, h) for p in q], [A.uv(region, .1, .9), A.uv(region, min(.95, .1 + b / 60.0), .9), A.uv(region, min(.95, .1 + b / 60.0), .3), A.uv(region, .1, .3)], W, UP))
    if edge:
        H.gild(k, [add(p, UP, h) for p in q], edge, W, out=UP, n=4, form=H.WIRE, line=K.Line([add(p, UP, h) for p in q + q[:1]], 40), ends=False)


def brazier(k, name, c, W, t0=.86, colour='violet', r=9.0, h=20.0):
    """a bowl of gold on a stem with a flame of the arcane"""
    H.turned(k, 'trim', c, [(r * .8, 0, 1.0), (r * .34, h * .22, .6), (r * .30, h * .52, .4), (r * .62, h * .62, .3)], W, 8, 'gold', .3, crease=62)
    H.turned(k, 'trim', c, [(r * .5, h * .60, 1.0), (r * .98, h * .82, .5), (r * 1.05, h, .05)], W, 10, 'lotus', .32, crease=62)
    H.turned(k, 'trim', c, [(r * 1.0, h * .97, 1.0), (r * 1.18, h * 1.03, .5), (r * .85, h * 1.06, 0)], W, 10, 'gold', .4, crease=50)
    H.lid(k, add(c, UP, h * 1.01), r * .95, W, colour, 10)
    p = add(c, UP, h * 1.02)
    b = glow(k, name, add(p, UP, r * .5), r * .72, t0, 0, colour, 1.5, 4.0, 900)
    for i in range(3):                                          # tongues of the flame
        t = k.limb('%sFlame%d' % (name, i + 1), k.life.turning(1700 + 400 * i, 1 if i % 2 else -1), at=p, on=b)
        a = 120.0 * i
        H.gem(k, add(p, polar(r * .30, a), 1), add(add(p, polar(r * .42, a + 30), 1), UP, r * (1.9 + .5 * i)), r * .34, {t: 1.0}, i + 3, 5, .8, blue=colour == 'blue')
    return b


# --------------------------------------------------------------------------- the forge
def anvil(k, X, W):
    """a smith's anvil: X its place, the horn to the front"""
    rows = []
    for a, b, z, x in ((13, 9, 0, 0), (13, 9, 3, 0), (7, 4.5, 7, 0), (7, 4.5, 11, 0), (15, 6.5, 15, -1), (16, 7, 20, -1)):
        rows.append([X(x + u * a, v * b, z) for u, v in ((1, -.7), (1, .7), (.8, 1), (-.8, 1), (-1, .7), (-1, -.7), (-.8, -1), (.8, -1), (1, -.7))])
    H.skinned(k, F.loft(rows, [[(0, 0)] * 9] * 6, W, False, 40), W, 'steel')
    H.skinned(k, F.part([X(-1, 0, 20)] + rows[-1][:-1], [(0, 0)] * 9, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], W, 20), W, 'steel')
    ring = lambda x, r, z: [X(x, r * math.cos(math.pi * i / 4), z + r * .75 * math.sin(math.pi * i / 4)) for i in range(9)]
    H.skinned(k, F.loft([ring(13, 5.4, 15.8), ring(20, 4.2, 16.6), ring(27, 2.2, 17.8), ring(33, .2, 19.4)], [[(0, 0)] * 9] * 4, W, False, 60), W, 'steel')


def forge():
    """Arcane Forge: a domed kiln with fire in its mouth and a tall chimney wound with ribs, an anvil under a hammer that
    strikes by itself, logs under a roof"""
    k = Kit('ArcaneForge', spots(326, (84, 66, 50), (84, -66, 50), (-60, 64, 70), (175, 0, 0)), (-134, -134, 0, 134, 134, 210),
            ((632, -200, 360), (0, 0, 124), 31), MIDDLE, [motes('Sparks', (34, 0, 40), 13, 12, 'gold', 46, 1.5, (2.0, 4.0, 1.0)), motes('Smoke', (-36, 0, 292), 10, 12, 'violet', 52, 2.2, (9.0, 14.0, 3.0))])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .14, high=20, late=.60): 1.0}
    H.stage(k, circle(132, 10, 18), 0, 12, one, R=142, rim=2.2, high=7)
    stairs(k, 156, 124, 0, 12, 26, 3, one, wall=8, carpet=12)
    H.runner(k, at(), [(124, 12.7), (44, 12.7)], 12, one)
    m = (-36, 0, 0)
    W = {part(k, 'Kiln', (-36, 0, 12), 'up', .14, .36, high=90, late=.34): 1.0}
    H.stage(k, circle(74, 16, 11.25, m[:2]), 12, 24, W, band='panel', wall='stone', floor='stone', mid=m[:2], rim=2.0, high=7)
    H.turned(k, 'stone', m, [(65, 24, None), (63, 76, None)], W, 20, None, 3.0)
    H.entablature(k, circle(64.5, 20, 0, m[:2]), 74, W, 9, inside=6)
    for a in (58, -58, 102, -102, 146, -146):
        H.rose(k, at(add(m, polar(63.4, a, 52)), a), 11.5, W, n=14)
    for a in (36, -36, 80, -80, 124, -124, 180):
        H.rib(k, [add(m, polar(72, a, 22)), add(m, polar(70, a, 48)), add(m, polar(67, a, 74)), add(m, polar(71, a, 84))], 5.0, W, polar(1, a), 5, wide=.55)
    X = at((27, 0, 24))
    H.portal(k, X, 24, 50, W, 7, frame=4.6)
    fire = k.limb('Fire', L.size([(.70, 0.0), (.76, 1.0)], [(0, 1.0), (.20, 0.0)], work=[(0, 1.0), (.25, 1.05), (.5, 1.0), (.75, 1.05), (1, 1.0)]), at=X(0, 0, 0))
    o = H.outline(22, 46, 16)
    H.plate(k, 'work', X, o, {fire: 1.0}, lambda y, z: A.uv('fire', .5 + .49 * y / 22, .98 - .92 * z / 58.0), (0.0, 12.0), 2.2)
    H.light(k, X(13, 0, 15), 44, k.limb('FireLight', L.pulse(.86, 1.12, 900), at=X(13, 0, 15), on=fire, face=True), H.LAMP)
    D = {part(k, 'Dome', (-36, 0, 84), 'size', .36, .48, high=70, late=.24): 1.0}
    H.dome(k, add(m, UP, 86), 65, 80, D, H.HELM, 14, 1, 2.2, foot=2.6)
    S = {part(k, 'Chimney', (-36, 0, 150), 'up', .46, .64, high=140, late=.12, topple=((.7, .5, 0), 34)): 1.0}
    H.turned(k, 'stone', m, [(23, 146, None), (17, 168, None), (14.5, 238, None)], S, 10, None, 1.0)
    H.turned(k, 'trim', m, [(26, 150, 1.0), (28, 154, .5), (21, 162, 0)], S, 12, 'gold', .6, crease=60)
    for i in range(3):
        H.rib(k, [add(m, polar(20 - 3.5 * f, 120 * i + 250 * f, 158 + 84 * f)) for f in [j / 9.0 for j in range(10)]], 4.0, S, lambda f, i=i: polar(1, 120 * i + 250 * f), 14, wide=.6)
    H.turned(k, 'trim', m, [(14, 236, 1.0), (20, 246, .55), (27, 254, .05)], S, 14, 'lotus', .44, crease=60)
    H.turned(k, 'trim', m, [(26.4, 253, 1.0), (29.4, 254.6, .6), (27.6, 257, .2), (21, 255, .05), (15, 246, 0)], S, 14, 'gold', .6, crease=50)
    for i in range(6):
        a = 60.0 * i
        c = add(m, polar(25, a, 254))
        H.petal(k, at((c[0], c[1], 0), a), [(0, 254), (5, 262), (7, 273), (4, 284)], shape((0, 5), (.35, 8.0), (.7, 5.5), (1, .3)), S, 1.2, 2, .25, .6, 4)
    H.lid(k, add(m, UP, 249), 17.5, S, 'violet', 12)
    b = glow(k, 'Flame', add(m, UP, 262), 11, .72, 0, 'violet', 1.35, 3.6, 1100)
    for i in range(3):
        t = k.limb('Tongue%d' % (i + 1), L.turning(1500 + 350 * i, 1 if i % 2 else -1), at=add(m, UP, 256), on=b)
        H.gem(k, add(m, polar(4, 120 * i, 254)), add(m, polar(6, 120 * i + 40, 286 + 7 * i)), 5.0, {t: 1.0}, i + 2, 5, .8)
    halo_ring(k, 'Ring', add(m, UP, 206), (.12, .06, 1), 40, 2.8, .70, stand=1, work=4, stones=4, stars=8)
    # the logs under their roof
    T = {part(k, 'Shed', (8, 92, 12), 'up', .40, .54, high=70, late=.30): 1.0}
    for x, y in ((50, 70), (50, 114), (-26, 112)):
        H.column(k, (x, y, 12), 48, 3.3, T, 6)
    H.gable(k, at((0, 92, 0)), 26, 52, -30, 62, 22, T, 5, (True, True))
    for row, (n, z) in enumerate(((4, 20.5), (3, 33.5), (2, 46.5))):
        for i in range(n):
            y = 92 + 15.4 * (i - (n - 1) / 2.0)
            log(k, (-26 + 3 * (i % 2), y, z), (45 - 4 * ((i + row) % 2), y, z), 7.8, T, 7, i + row)
    # the smithy
    V = {part(k, 'Smithy', (50, -66, 12), 'up', .52, .64, high=50, late=.34): 1.0}
    c = (56, -62, 0)
    H.stage(k, circle(21, 8, 22.5, c[:2]), 12, 23, V, band=None, wall='stone', floor='stone', mid=c[:2], rim=1.8)
    anvil(k, at(add(c, UP, 23), 0), V)
    H.basin(k, (98, -40, 12), 17, 13, V, 14, 3.0)
    rack(k, at((14, -108, 12), 65), V, 5)
    crate(k, at((-26, -100, 12), 20), 26, 34, 17, V)
    H.cluster(k, (-26, -100, 26), UP, 26, 5.5, 5, V, 3)
    H.hook(k, (100, 36, 12), 54, V, 90, 10)
    h = k.limb('Hammer', L.size([(.78, 0.0), (.84, 1.0)], [(0, 1.0), (.20, 0.0)]), L.lean((0, 1, 0), None, None, 0, work=[(0, 0), (.11, -16), (.20, 41), (.24, 34), (.5, 0), (.61, -16), (.70, 41), (.74, 34), (1, 0)]), at=(20, -62, 58))
    hh = k.limb('HammerHang', L.hover(2.2, 3700), at=(20, -62, 58), on=h)
    M = {hh: 1.0}
    H.gild(k, [(16, -62, 58), (60, -62, 76)], 1.7, M, n=2, form=H.BEAD)
    H.ball(k, (15, -62, 57.6), 2.8, M, 'gilt', 6, 4)
    d, u = KB.unit((44, 0, 18)), KB.unit((-18, 0, 44))
    P = lambda a, b, z: add(add(add((57, -62, 74.8), d, a), (0, 1, 0), b), u, z)
    rows = [[P(x * q, y * q, z) for x, y in ((6, -4), (6, 4), (4, 6), (-4, 6), (-6, 4), (-6, -4), (-4, -6), (4, -6), (6, -4))] for z, q in ((-13, .1), (-13, 1.0), (-7, 1.05), (-5, .75), (5, .75), (7, 1.05), (13, 1.0), (13, .1))]
    H.skinned(k, F.loft(rows, [[(0, 0)] * 9] * 8, M, False, 40), M, 'steel')
    for z in (-6, 6):
        H.gild(k, [P(7 * math.cos(math.pi * i / 4), 7 * math.sin(math.pi * i / 4), z) for i in range(8)], .9, M, out=u, n=8, closed=True, form=H.WIRE)
    q = k.limb('Strike', L.size([(0, 0.0)], None, rest=0.0, work=[(0, 0.0), (.19, 0.0), (.205, 1.2), (.30, 0.0), (.69, 0.0), (.705, 1.2), (.80, 0.0)]), at=(56, -62, 45), face=True)
    H.light(k, (56, -62, 45), 26, q, H.STAR)
    H.light(k, (56, -62, 45), 20, q, H.LAMP)
    circle_of_signs(k, 162)
    return k


# --------------------------------------------------------------------------- the conclave
def turret(k, c, r, h, cap, W, W2, z=None, n=8, banner=None):
    """a slim tower with a gallery under a steep roof of tiles"""
    x, y, z0 = c
    H.turned(k, 'stone', c, [(r * 1.12, -2, None), (r * 1.1, 4, None), (r, 9, None), (r * .86, h - 14, None)], W, 10, None, 1.0)
    H.entablature(k, circle(r * .95, 10, 0, (x, y)), z0 + h * .42, W, 6, .6, region='panel', cap=1.5)
    for a in (0, 90, -90):
        H.window(k, at(add(c, polar(r * .90, a, h * .56)), a), r * .34, h * .22, W, n=8, bead=.8)
    H.turned(k, 'trim', c, [(r * .86, h - 15, 1.0), (r * 1.05, h - 8, .55), (r * 1.3, h - 2, .05)], W, 14, 'lotus', .4, crease=60)
    H.entablature(k, circle(r * 1.26, 14, 0, (x, y)), z0 + h - 3, W, 5, .6, cap=1.7, inside=r * .5)
    H.cone(k, add(c, UP, h + 5), r * 1.36, cap, W2, 12, .28, eave=2.0, rows=4, ribs=6)
    H.spike(k, add(c, UP, h + 3 + cap), cap * .55, W2, r * .16, 'star')


def conclave():
    """Arcane Conclave: a high nave with a rose window, buttresses that leap to its walls, four steep towers, and over the
    crossing the globe of the stars in its turning rings"""
    k = Kit('ArcaneConclave', spots(342, (120, 74, 60), (120, -74, 60), (-90, 70, 80), (215, 0, 0)), (-160, -100, 0, 160, 100, 250),
            ((689, -222, 395), (0, 0, 146), 31), LARGE, [motes('Motes', (-20, 0, 262), 30, 8, 'violet', 18)], turn=-38)
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .14, high=20, late=.62): 1.0}
    H.stage(k, box(-158, -94, 142, 94, 26), 0, 14, one, R=172, mid=(-8, 0), rim=2.2, high=8)
    stairs(k, 180, 140, 0, 14, 30, 4, one, wall=8, carpet=13)
    H.runner(k, at(), [(140, 14.7), (116, 14.7)], 13, one)
    z = 14
    N = {part(k, 'Nave', (-8, 0, z), 'up', .12, .36, high=95, late=.36): 1.0}
    p = box(-126, -46, 112, 46)
    H.bays(k, p, z, z + 86, N, (0, 5, 0, 5))
    H.course(k, 'stone', [(112, -46), (112, 46)], [(0, z, None), (0, z + 86, None)], N, closed=False)
    H.course(k, 'stone', [(-126, 46), (-126, -46)], [(0, z, None), (0, z + 86, None)], N, closed=False)
    H.entablature(k, p, z + 86, N, 8, inside=4)
    H.portal(k, at((112.9, 0, z)), 21, 70, N, 6.4, frame=4.4)
    for s in (1, -1):
        flag(k, 'Banner%s' % ('L' if s > 0 else 'R'), at((114, 34 * s, z + 80)), 16, 52, N)
    R_ = {part(k, 'Roof', (-8, 0, 110), 'down', .40, .54, high=90, late=.26, far=90): 1.0}
    H.gable(k, at(), 46, 112, -126, 110, 78, R_, 6, (True, True), None, rows=5)
    H.rose(k, at((114.0, 0, 136)), 21, R_, n=22)
    H.star(k, (115.5, 0, 168), (1, 0, 0), UP, 6, R_, long_=1.4, thick=.3)
    for i in range(5):
        x = (92, 60, 28, -72, -104)[i]
        H.spike(k, (x, 0, 189), 20, R_, 2.0, 'ball', 5)
    B = {part(k, 'Buttresses', (-8, 0, z), 'up', .26, .44, high=95, late=.32): 1.0}
    for i in range(4):
        x = -78.4 + 47.6 * i
        for s in (1, -1):
            H.newel(k, (x, 71 * s, z), 6.0, 56, B, 'ball')
            H.rib(k, [(x, 71 * s, z + 54), (x, 68 * s, z + 70), (x, 58 * s, z + 82), (x, 46 * s, z + 88)], lambda f: 5.4 - 1.2 * f, B, (0, .6 * s, 1), 7, wide=.55)
    for i, (x, y, r, h, cap, t) in enumerate(((104, 64, 18, 132, 74, .34), (104, -64, 18, 132, 74, .38), (-124, 60, 15, 104, 58, .42), (-124, -60, 15, 104, 58, .46))):
        s = 1 if y > 0 else -1
        b = part(k, 'Turret%d' % (i + 1), (x, y, z), 'up', t, t + .16, high=h + 30, late=.14 + .04 * i, topple=((-s, .3 if x > 0 else -.3, 0), -30))
        e = part(k, 'Cap%d' % (i + 1), (x, y, z + h + 5), 'size', t + .15, t + .24, high=0, late=0, on=b)
        turret(k, (x, y, z), r, h, cap, {b: 1.0}, {e: 1.0})
    # the crossing tower with the globe of the stars
    c = (-22, 0, 0)
    C = {part(k, 'Crossing', (-22, 0, 140), 'up', .54, .66, high=90, late=.18): 1.0}
    H.course(k, 'stone', circle(37, 8, 22.5, c[:2]), [(0, 134, None), (0, 172, None)], C)
    H.bays(k, circle(36, 8, 22.5, c[:2]), 172, 212, C)
    H.entablature(k, circle(36.6, 16, 0, c[:2]), 212, C, 7, inside=10)
    disc(k, (-22, 0, 222), 34, C, 16)
    H.turned(k, 'trim', c, [(16, 221, 1.0), (9, 226, .6), (6, 234, .3), (9, 240, .1)], C, 10, 'gold', .4, crease=62)
    H.lid(k, (-22, 0, 239.6), 9.0, C)
    G = part(k, 'Globe', (-22, 0, 240), 'size', .68, .80, high=0, late=.06)
    g = {G: 1.0}
    q = (-22, 0, 268)
    H.crescent(k, q, (1, 0, 0), UP, 31, g, 110, .20, .55, 20)
    s = k.limb('Stars', L.spin((.1, 0, 1), 1, 3, 4), at=q, on=G)
    n, m_ = 16, 10
    rows, uvs = [], []
    for i in range(n + 1):
        w = 2 * math.pi * i / n
        rows.append([add(q, (math.cos(t) * math.cos(w), math.cos(t) * math.sin(w), math.sin(t)), 19.0) for t in [math.pi * (j / float(m_) - .5) for j in range(m_ + 1)]])
        uvs.append([A.uv('globe', i / float(n), 1 - j / float(m_)) for j in range(m_ + 1)])
    k.put('work', F.loft(rows, uvs, {s: 1.0}, True, 80))
    halo_ring(k, 'Ring1', q, (.25, .1, 1), 38, 2.1, .78, G, 1, 3, stones=4, stars=4, wide=2.0)
    halo_ring(k, 'Ring2', q, (1, .35, .30), 46, 2.0, .80, G, 1, -3, stones=3, blue=True, wide=1.8)
    halo_ring(k, 'Ring3', q, (-.35, 1, .25), 53, 1.8, .82, G, -1, 2, stars=6, wide=1.6)
    H.light(k, q, 62, k.limb('GlobeLight', L.pulse(.94, 1.08, 3100), at=q, on=G, face=True), mat='aura')
    t = {part(k, 'Trim', (0, 0, z), 'up', .84, .92, high=60, late=.40): 1.0}
    for i, (x, y) in enumerate(((-54, 84), (-54, -84), (40, 84), (40, -84))):
        H.cypress(k, (x, y, z), 58, 11, t, i + 1)
    for i, (x, y) in enumerate(((-6, 84), (-6, -84), (86, 86), (86, -86), (-90, 84), (-90, -84))):
        H.bush(k, (x, y, z), 9, t, i + 1)
    for s in (1, -1):
        H.hook(k, (128, 40 * s, z), 56, t, 0, 10)
    circle_of_signs(k, 190)
    return k


# --------------------------------------------------------------------------- the hall of champions
def champions(saber):
    """Hall of Champions: a sunken ring for duels before a half round of columns, a domed gate at its back, two nightsabers of
    marble beside the stairs"""
    k = Kit('HallOfChampions', spots(262, (110, 90, 60), (110, -90, 60), (-100, 70, 80), (225, 0, 0)), (-160, -160, 0, 190, 160, 170),
            ((648, -211, 380), (0, 0, 92), 31), LARGE)
    L = k.life
    a0, a1, z = 64, 296, 18
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=24, late=.62): 1.0}
    H.stage(k, circle(156, 32, 5.625), 0, z, one, floor='stone', inner=circle(110, 32, 5.625), rim=2.4, high=9)
    m = (0, 0, 0)
    H.turned(k, 'trim', m, [(112, z + .2, 1.0), (110, z + 1.8, .6), (107, z + .8, .3), (107, z - 1.5, 0)], one, 32, 'gold', 5.0, crease=50)
    H.turned(k, 'trim', m, [(107, z, .67), (107, z - 7, .985)], one, 32, 'steps', 2.5)
    H.turned(k, 'trim', m, [(107, z - 7, .05), (93, z - 7, .63)], one, 32, 'steps', 2.5)
    H.turned(k, 'trim', m, [(93, z - 7, .67), (93, z - 14, .985)], one, 32, 'steps', 2.0)
    disc(k, (0, 0, z - 14), 93, one, 32)
    stairs(k, 194, 153, 0, z, 34, 4, one, wall=0, carpet=15)
    H.runner(k, at(), [(153, z + .7), (109, z + .7)], 15, one)
    H.flight(k, at((214, 0, 0), 180), 214 - 88, 214 - 109, z - 14, z, 26, 2, one, wall=0, carpet=15)
    # the half round of columns
    C = {part(k, 'Columns', (0, 0, z), 'up', .16, .36, high=100, late=.34): 1.0}
    H.arcade(k, arc(122, a0, a1, 11)[::-1], z, z + 54, z + 72, z + 80, C, 4.0, False, 7, thick=6, both=False, arch=8, bead=1.3)
    H.entablature(k, arc(121, a0, a1, 22)[::-1], z + 80, C, 8, closed=False, inside=0)
    H.bays(k, arc(143, a0, a1, 11)[::-1], z, z + 88, C, 1, False)
    H.course(k, 'stone', arc(149, a0, a1, 22), [(0, z, None), (0, z + 90, None)], C, closed=False)
    H.entablature(k, arc(149, a0, a1, 22), z + 80, C, 8, closed=False, inside=2)
    R_ = {part(k, 'Roof', (0, 0, z + 90), 'down', .40, .52, high=50, late=.26, far=80): 1.0}
    f = (a1 - a0 + 4) / 360.0
    H.turned(k, 'roof', m, [(157, z + 89, 0), (146, z + 99, -15), (135, z + 113, -33)], R_, 24, None, 14, a0 - 2, a1 + 2, crease=70)
    H.turned(k, 'roof', m, [(135, z + 113, 0), (124, z + 99, -18), (113, z + 89, -33)], R_, 24, None, 12, a0 - 2, a1 + 2, crease=70)
    for r, h in ((157, 89), (113, 89), (135, 114)):
        H.gild(k, [polar(r, a0 - 2 + (a1 - a0 + 4) * i / 24.0, z + h) for i in range(25)], 2.0, R_, out=lambda f: UP, n=24, form=H.BEAD if r == 135 else H.RIDGE, wide=1.2)
    for a, d, sg in ((a0, a0 - 90, 1), (a1, a1 + 90, -1)):      # the ends of the roof
        c = polar(135, a, z)
        X = at(c, d)
        q = [(y * sg, h) for y, h in ((-14.6, 0), (14.6, 0), (14.6, 90), (0, 113), (-14.6, 90))]
        H.plate(k, 'stone', X, q if sg > 0 else q[::-1], C, lambda y, h: (y / 128.0, -h / 128.0), (0, 40), 1.0)
        H.portal(k, at(X(1.0, 0, 0), d), 9, 44, C, 2.0, frame=2.2, n=12, hood=False)
        for t in (1, -1):
            H.gild(k, [X(2, t * 23, 88), X(2, t * 12, 97), X(2, 0, 112.5)], 2.2, R_, out=way(X, 1, 0), n=4)
        H.spike(k, X(1, 0, 112), 26, R_, 2.6, 'star')
    # the gate at the back, under a dome
    G = {part(k, 'Gate', (-138, 0, z), 'up', .34, .52, high=130, late=.28): 1.0}
    p = box(-166, -36, -108, 36, 8)
    H.course(k, 'stone', p, [(2, z - 2, None), (2, z + 6, None), (0, z + 8, None), (0, z + 106, None)], G)
    H.portal(k, at((-107.1, 0, z)), 22, 80, G, 5.4, frame=4.6)
    H.entablature(k, p, z + 104, G, 9, inside=8)
    H.bays(k, circle(31, 8, 22.5, (-137, 0)), z + 114, z + 140, G)
    H.entablature(k, circle(31.6, 16, 0, (-137, 0)), z + 140, G, 6, region='panel', cap=1.8, inside=5)
    D = {part(k, 'GateDome', (-137, 0, z + 149), 'size', .56, .66, high=100, late=.16): 1.0}
    t = H.dome(k, (-137, 0, z + 149), 33, 44, D, H.ONION, 10, 1, 1.6, foot=2.0)
    H.spike(k, add(t, UP, -1), 46, D, 4.0, 'moon')
    for s in (1, -1):
        H.column(k, (-104, 32 * s, z), 100, 4.6, G, 8)
    for i, a in enumerate((96, 138, 222, 264)):
        flag(k, 'Banner%d' % (i + 1), at(polar(118.5, a, z + 78), a + 180), 25, 50, C)
    # the nightsabers
    for s in (1, -1):
        b = {part(k, 'Saber%s' % ('L' if s > 0 else 'R'), (160, 58 * s, 0), 'up', .60 + .03 * s, .74 + .03 * s, high=80, late=.40): 1.0}
        H.stage(k, box(120, 58 * s - 20, 194, 58 * s + 20, 5), 0, 30, b, floor='stone', mid=(157, 58 * s), rim=2.2, high=9)
        g = saber.copy()
        g.P = [(154 + x * 47, 58 * s + y * 47 * s, 31 + v * 47) for x, y, v in g.P]
        if s < 0:
            g.T, g.N = [t[::-1] for t in g.T], [(n[0], -n[1], n[2]) for n in g.N]
        H.skinned(k, g, b, 'alabaster')
    y = {part(k, 'Rim', (0, 0, z), 'up', .74, .84, high=30, late=.38): 1.0}
    for i, a in enumerate((40, -40)):
        brazier(k, 'Brazier%d' % (i + 1), polar(131, a, z), y, .84 + .02 * i)
    H.stage(k, circle(25, 12, 15), z - 14, z - 8, y, band=None, wall='stone', R=26, rim=1.6, foot=False)
    c = (0, 0, z + 28)
    o = k.limb('Crest', L.size([(.84, 0.0), (.91, 1.1), (.95, 1.0)], [(0, 1.0), (.2, 0.0)]), L.spin(UP, 1, 3, 4), at=c)
    h = {k.limb('CrestHang', L.hover(2.6, 4300), at=c, on=o): 1.0}
    H.crescent(k, c, (1, 0, 0), UP, 21, h, 100, .26, .6, 18)
    H.star(k, add(c, UP, 3), (1, 0, 0), UP, 12, h, long_=1.5, thick=.3)
    H.gem(k, add(c, UP, -20), add(c, UP, -33), 3.0, h, 3, 5)
    t = k.limb('Ring', L.size([(0, 0.0)], None, rest=0.0, work=[(0, .6), (.12, 1.0), (.86, 1.0), (1, .6)]), at=(0, 0, z - 13), on=0)
    H.runes(k, (0, 0, z - 13), 84, {k.limb('RingTurn', L.turning(11000, 1), at=(0, 0, z - 13), on=t): 1.0})
    circle_of_signs(k, 200)
    return k


# --------------------------------------------------------------------------- the garden
def garden():
    """Jeweled Garden: an old wisteria between ribs of marble, jewels hanging in its blossoms, a lily pond, a nest of dragon
    eggs and a perch"""
    k = Kit('JeweledGarden', spots(292, (90, 64, 40), (90, -64, 40), (-70, 64, 60), (190, 0, 0)), (-146, -146, 0, 146, 146, 236),
            ((590, -185, 350), (0, 0, 122), 31), MIDDLE, [motes('Petals', (-14, 0, 150), 70, 9, 'violet', -20, 5.0, (3.2, 4.4, 3.0)), motes('Fireflies', (20, 0, 26), 90, 7, 'blue', 11, 4.0, (2.4, 4.6, 1.6))])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .14, high=20, late=.62): 1.0}
    H.stage(k, circle(146, 28, 180 / 28.0), 0, 14, one, R=150, rim=2.4, high=8)
    stairs(k, 170, 143, 0, 14, 25, 3, one, wall=8, carpet=11)
    H.runner(k, at(), [(143, 14.7), (112, 14.7)], 11, one)
    g = {part(k, 'Beds', (0, 0, 13), 'up', .16, .28, high=30, late=.50): 1.0}
    for i in range(13):
        a = 38 + 284.0 * i / 12
        H.cushion(k, polar(122, a, 13), 19 + 3 * (i % 3), 11 + 3 * (i % 2), g, 'bush' if i % 3 else 'bloom', i + 1, 10, 5, 1.0 if i % 3 else .8, -.1, 'leaf' if i % 3 else 'bloom', face=i % 3 > 0)
    for i, a in enumerate((52, -52, 100, -100, 150, -150)):
        H.cypress(k, polar(131, a, 12), 62 + 8 * (i % 2), 11, g, i + 1)
    # the pond
    c = (66, 0, 14)
    w = {part(k, 'Pond', c, 'up', .20, .30, high=16, late=.46): 1.0}
    H.turned(k, 'trim', c, [(44, -1, 1.0), (45.5, 4, .5), (44.5, 6.6, .05)], w, 24, 'lotus', 1.1, crease=60)
    H.turned(k, 'trim', c, [(43.6, 6, 1.0), (46.6, 7.2, .6), (45.4, 9.4, .3), (40.6, 9.4, .1), (39.8, 4, 0)], w, 24, 'gold', 2.0, crease=50)
    H.pool(k, add(c, UP, 7), 40.4, w, 24)
    for x, y, r in ((58, 22, 10), (76, -20, 11), (48, -18, 8), (88, 14, 8)):
        k.put('leaf', K.flat([(x - r, y - r, 22), (x + r, y - r, 22), (x + r, y + r, 22), (x - r, y + r, 22)], [A.uv('lily', 0, 0), A.uv('lily', 1, 0), A.uv('lily', 1, 1), A.uv('lily', 0, 1)], w, UP))
    H.turned(k, 'trim', c, [(6, 6, 1.0), (3.4, 14, .5), (4.4, 22, .1)], w, 8, 'shaft', .25, crease=70)
    H.turned(k, 'trim', c, [(4, 20, 1.0), (10, 25, .5), (14, 31, .05)], w, 12, 'lotus', .34, crease=60)
    H.pool(k, add(c, UP, 30), 13.4, w, 12)
    H.gem(k, add(c, UP, 28), add(c, UP, 54), 5.5, w, 7, 6, blue=True)
    k.glint(add(c, UP, 40), 20, w)
    f = k.limb('Falls', L.size([(.495, 0.0), (.50, (1, 1, .02)), (.56, 1.0)], [(.05, 1.0), (.14, (1, 1, .02)), (.16, 0.0)]), at=add(c, UP, 30))
    for i in range(3):
        a = 120 * i + 60
        H.falls(k, [add(c, polar(13, a, 30)), add(c, polar(17, a, 28)), add(c, polar(20, a, 18)), add(c, polar(21, a, 7.5))], 4.0, {f: 1.0}, polar(1, a, .3), 5)
    # the tree
    t = part(k, 'Trunk', (-30, 0, 14), 'up', .26, .50, high=150, late=.16, topple=((-.4, 1, 0), -24))
    T = {t: 1.0}
    H.cushion(k, (-30, 0, 12), 46, 16, T, 'bush', 5, 12, 5, low=-.05)
    H.branch(k, [(-30, 0, 16), (-39, 7, 48), (-24, -7, 84), (-30, 0, 122)], shape((0, 19), (.2, 13.5), (.7, 11), (1, 9.5)), T, 9)
    for i in range(5):
        a = 72 * i + 20
        H.branch(k, [(-30, 0, 32), add((-30, 0, 0), polar(17, a, 26)), add((-30, 0, 0), polar(36, a, 17)), add((-30, 0, 0), polar(50, a + 10, 11))], lambda f: 7.0 - 5.0 * f, T, 5)
    crowns = [(24, 58, 128, 44, 30), (96, 60, 142, 41, 29), (168, 62, 132, 45, 31), (240, 60, 140, 42, 30), (312, 60, 126, 43, 29)]
    for i, (a, r, z, w_, h) in enumerate(crowns):
        e = add((-30, 0, 0), polar(r, a, z))
        H.branch(k, [(-30, 0, 104), add((-30, 0, 0), polar(r * .40, a - 12, 112 + (z - 126) * .5)), add(e, UP, -h * .4)], lambda f: 7.5 - 4.5 * f, T, 5)
        b = part(k, 'Crown%d' % (i + 1), e, 'size', .46 + .035 * i, .60 + .035 * i, high=0, late=0, on=t)
        s = {k.limb('Sway%d' % (i + 1), L.sway(polar(1, a + 90), 1.7, 4300 + 370 * i, i), at=add(e, UP, -20), on=b): 1.0}
        H.canopy(k, e, w_, h, s, i + 1)
        for j in range(5):
            d = a - 88 + 44 * j
            q = add(e, polar(w_ * .74, d, -h * .34))
            H.card(k, q, 30, 40 + 9 * ((i + j) % 3), 'strand', s, (d + 90,), drop=True)
        q = add(e, polar(w_ * .45, a, -h * .5 - 20 - 5 * (i % 3)))
        H.gild(k, [q, add(q, UP, 26)], .45, s, out=(1, 0, 0), n=1, form=H.WIRE, ends=False)
        H.gem(k, q, add(q, UP, -15), 4.6, s, i + 2, 6, 1.0, blue=i % 2 == 0)
        H.gem(k, q, add(q, UP, 6), 4.6, s, i + 2, 6, 1.0, blue=i % 2 == 0)
        k.glint(add(q, UP, -4), 15, s)
    e = (-30, 0, 176)
    b = part(k, 'CrownTop', e, 'size', .64, .78, high=0, late=0, on=t)
    s = {k.limb('SwayTop', L.sway((0, 1, 0), 1.4, 5200), at=(-30, 0, 140), on=b): 1.0}
    H.branch(k, [(-30, 0, 118), (-33, 2, 140), (-30, 0, 160)], lambda f: 9.0 - 4.0 * f, s, 3)
    H.canopy(k, e, 54, 38, s, 9, 16, 8, ((84, 13, .72), (60, 10, .66), (30, 5, .6)))
    H.canopy(k, add(e, (-4, 3, 27)), 35, 27, s, 12, 12, 6, ((84, 9, .84), (54, 6, .74), (18, 3, .7)))
    for j in range(8):
        d = 45 * j + 20
        H.card(k, add(e, polar(43, d, -14)), 32, 36 + 8 * (j % 3), 'strand', s, (d + 90,), drop=True)
    # the ribs that hold it
    for i, a in enumerate((76, 128, 180, 232, 284)):
        ax = (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
        b = part(k, 'Rib%d' % (i + 1), polar(134, a, 12), 'up', .32 + .03 * i, .48 + .03 * i, high=170, late=.22 + .03 * i, topple=(ax, 26))
        R = {b: 1.0}
        H.rib(k, [polar(134, a, 12), polar(143, a, 58), polar(134, a, 108), polar(108, a, 146), polar(84, a, 158)], lambda f: 8.4 - 4.4 * f, R, lambda f, a=a: add(polar(1, a), UP, f), 14, wide=.56)
        H.newel(k, polar(132, a, 13), 9, 12, R, None, a)
        H.crescent(k, polar(80, a, 170), polar(1, a), UP, 10, R, n=10, thick=.3, deep=.7)
        q = polar(112, a, 136)
        H.gild(k, [q, add(q, UP, -22)], .5, R, out=polar(1, a), n=1, form=H.WIRE, ends=False)
        H.lantern(k, add(q, UP, -40), 6.2, R, region='amber')
    # the nest and the perch
    n = {part(k, 'Nest', (24, -90, 14), 'up', .70, .80, high=40, late=.36): 1.0}
    H.basin(k, (26, -84, 14), 25, 17, n, 14, 4, False)
    H.cushion(k, (26, -84, 26), 21, 8, n, 'bush', 4, 9, 4, low=0.0)
    for x, y, r, reg in ((30, -92, 8.5, 'violet'), (34, -76, 8.0, 'moon'), (17, -82, 8.8, 'amber')):
        H.ball(k, (x, y, 39), r, n, reg, 9, 6, tall=1.32)
    p = (34, 92, 14)
    H.column(k, p, 52, 4.2, n, 8)
    H.crescent(k, add(p, UP, 78), (1, 0, .0), UP, 26, n, 100, .24, .6, 18)
    H.star(k, add(p, UP, 78), (1, 0, 0), UP, 9, n, long_=1.5, thick=.3)
    circle_of_signs(k, 178)
    return k


# --------------------------------------------------------------------------- the emporium
def stall(k, X, W, kind):
    """a stall that looks along the x axis of its place"""
    crate(k, lambda x, y, z=0.0: X(x + 13, y, z), 15, 46, 19, W, True, 'wood')
    H.gild(k, [X(21, -24, 19.6), X(21, 24, 19.6)], 1.8, W, out=UP, n=1, form=H.BEAD)
    Y = lambda x, y, z: X(-13 + x, y, 27 + z)
    H.slab(k, Y, 46, 42, W, 'books' if kind % 2 else 'wares')
    for y in (-25, 25):
        H.gild(k, [X(-13, y, 0), X(-13, y, 60)], 1.6, W, out=way(X, 1, 0), n=1, form=H.WIRE)
        H.gild(k, [X(27, y, 0), X(27, y, 47)], 1.5, W, out=way(X, 1, 0), n=1, form=H.WIRE)
        H.ball(k, X(-13, y, 61), 2.6, W, 'gilt', 6, 4)
    H.awning(k, lambda x, y, z=0.0: X(-14 + x, y, 58 + z), 27, 46, W, 7.0, 0.0, -11.0, 3, .10)
    if kind % 4 == 0:                                           # crystals
        for i in range(4):
            H.gem(k, X(13, -16 + 11 * i, 19), X(13, -16 + 11 * i, 31 + 3 * (i % 2)), 3.2, W, i + 1, 5, blue=i % 2 == 0)
    elif kind % 4 == 1:                                         # scrolls and a globe
        for i in range(3):
            H.gild(k, [X(8 + 5 * (i % 2), -18 + 9 * i, 21.5), X(20, -16 + 9 * i, 21.5)], 2.3, W, n=1, form=H.BEAD, region='shaft')
        H.ball(k, X(13, 14, 27), 6.5, W, 'moon', 8, 5)
    elif kind % 4 == 2:                                         # vases
        for i in range(3):
            H.pot(k, X(13, -15 + 15 * i, 19.5), 4.2, W, 'bush', i + 2)
    else:                                                       # rolls of silk
        for i in range(5):
            p = X(6, -18 + 9 * i, 22.5)
            H.gild(k, [p, X(21, -18 + 9 * i, 22.5)], 3.4, W, n=1, form=H.BEAD, region='panel', mat='trimc')


def shop():
    """Highborne Emporium: a round bazaar under two striped tents, four stalls around it, a carpet with goods that flies by"""
    k = Kit('HighborneEmporium', spots(276, (92, 70, 50), (92, -70, 50), (-80, 64, 60), (190, 0, 0)), (-140, -140, 0, 140, 140, 190),
            ((580, -186, 340), (0, 0, 108), 31), MIDDLE, [motes('Motes', (0, 0, 60), 80, 8, 'gold', 20)])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .14, high=20, late=.62): 1.0}
    H.stage(k, circle(140, 16, 11.25), 0, 12, one, R=144, rim=2.2, high=7)
    stairs(k, 163, 136, 0, 12, 27, 3, one, wall=8, carpet=12)
    H.runner(k, at(), [(136, 12.7), (60, 12.7)], 12, one)
    z = 12
    W = {part(k, 'Pavilion', (0, 0, z), 'up', .14, .32, high=90, late=.34): 1.0}
    H.arcade(k, circle(62, 8, 22.5), z, z + 56, z + 76, z + 82, W, 4.2, n=8, thick=6, both=False, arch=10, bead=1.4)
    H.entablature(k, circle(63.5, 16, 0), z + 82, W, 8, inside=20)
    for i in range(8):                                          # the counter in the middle
        a = 45.0 * i
        H.slab(k, at(polar(31, a, z + 13), a), 26, 26, W, 'wares' if i % 2 else 'books', back=False)
    H.course(k, 'trim', circle(33.6, 8, 22.5), [(-.4, z + 25, 1.0), (2.4, z + 26.4, .6), (1.6, z + 29, .3), (-30, z + 29.6, 0)], W, 'gold', 120.0)
    D = {part(k, 'Drum', (0, 0, z + 92), 'up', .40, .50, high=80, late=.24): 1.0}
    H.course(k, 'stone', circle(31, 8, 22.5), [(0, z + 90, None), (0, z + 118, None)], D)
    H.bays(k, circle(31, 8, 22.5), z + 118, z + 150, D)
    H.entablature(k, circle(31.6, 16, 0), z + 150, D, 6, region='panel', cap=1.8, inside=8)
    t1 = k.limb('Tent', L.size([(.315, 0.0), (.32, (.10, .10, .2)), (.46, (1.04, 1.04, .96)), (.50, 1.0)], [(0, 1.0), (.90, 1.0), (1, 0.0)]), L.move([(.32, (0, 0, 40)), (.46, (0, 0, 0))], [(.26, (0, 0, 0)), (1, (0, 0, -220))]), at=(0, 0, z + 124))
    H.tent(k, (0, 0, 0), 31, 98, z + 128, z + 84, {t1: 1.0}, 16, 11, 11.25, .10)
    H.gild(k, [polar(98.4, 22.5 * i, z + 84) for i in range(16)], 1.8, {t1: 1.0}, out=lambda f: UP, n=16, closed=True, form=H.RIDGE)
    for i in range(8):
        a = 45.0 * i + 22.5
        H.column(k, polar(92, a, z), 74, 2.6, W, 6)
        H.ball(k, polar(98.4, a, z + 85), 3.0, {t1: 1.0}, 'gilt', 6, 4)
    t2 = k.limb('TentTop', L.size([(.515, 0.0), (.52, (.10, .10, .2)), (.62, (1.04, 1.04, .96)), (.66, 1.0)], [(0, 1.0), (.90, 1.0), (1, 0.0)]), L.move(None, [(.16, (0, 0, 0)), (1, (0, 0, -330))]), at=(0, 0, z + 190))
    H.tent(k, (0, 0, 0), 5, 48, z + 200, z + 158, {t2: 1.0}, 16, 9, 11.25, .16)
    H.gild(k, [polar(48.3, 22.5 * i, z + 158) for i in range(16)], 1.5, {t2: 1.0}, out=lambda f: UP, n=16, closed=True, form=H.RIDGE)
    H.turned(k, 'trim', (0, 0, 0), [(8, z + 196, 1.0), (9, z + 200, .6), (4, z + 205, .2)], {t2: 1.0}, 10, 'gold', .4, crease=60)
    H.spike(k, (0, 0, z + 203), 50, {t2: 1.0}, 4.2, 'moon')
    for i, a in enumerate((52, -52, 128, -128)):
        b = {part(k, 'Stall%d' % (i + 1), polar(108, a, z), 'up', .56 + .05 * i, .66 + .05 * i, high=60, late=.30 + .04 * i): 1.0}
        stall(k, at(polar(106, a, z), a * .82), b, i)
    g = {part(k, 'Goods', (0, 0, z), 'up', .78, .86, high=50, late=.40): 1.0}
    for s in (1, -1):
        H.hook(k, (122, 36 * s, z), 58, g, 180 * (s < 0), 10)
        X = at((92, 44 * s, z + .8), 24 * s)
        k.put('work', K.flat([X(-13, -20, 0), X(13, -20, 0), X(13, 20, 0), X(-13, 20, 0)], [A.uv('rug', 0, 1), A.uv('rug', 0, 0), A.uv('rug', 1, 0), A.uv('rug', 1, 1)], g, UP))
    for i, a in enumerate((90, -90, 180, 158, -158)):
        H.pot(k, polar(122, a, z), 8.5, g, 'cypress' if i < 3 else 'bush', i + 1)
    # the flying carpet
    o = k.limb('Orbit', L.size([(.88, 0.0), (.94, 1.0)], [(0, 1.0), (.18, 0.0)]), at=(0, 0, z + 118))
    q = k.limb('Round', L.turning(27000, 1), at=(0, 0, z + 118), on=o)
    c = (0, -116, z + 118)
    v = {k.limb('Carpet', L.hover(4.0, 3900), at=c, on=q): 1.0}
    n = 8
    line = [(-34 + 68.0 * i / n, 3.0 * math.sin(2.0 * math.pi * i / n * 1.25 + .6)) for i in range(n + 1)]
    for up in (True, False):
        rows = [[(c[0] + x, c[1] + y, c[2] + h - (0 if up else .8)) for y in (-19, 0, 19)] for x, h in line]
        k.put('work', K.flat_strip(rows, [[A.uv('rug', u, i / float(n)) for u in (0, .5, 1)] for i in range(n + 1)], v, UP if up else (0, 0, -1)))
    X = at(add(c, UP, 2))
    crate(k, lambda x, y, z_=0.0: X(x + 10, y - 2, z_), 15, 22, 12, v)
    H.lantern(k, X(27, 0, 1.0), 4.6, v)
    H.pot(k, X(-10, 6, 0), 5.0, v, 'bush', 3)
    for i in range(3):
        H.gild(k, [X(-22, -13 + 5.6 * i, 2), X(-6, -13 + 5.6 * i, 2)], 2.6, v, n=1, form=H.BEAD, region='panel', mat='trimc')
    circle_of_signs(k, 170)
    return k


# --------------------------------------------------------------------------- the altar
def altar(queen):
    """Altar of the Queen: Azshara in marble over a pool of the Well, a great moon and a wheel of signs behind her, a half
    round of arches with curtains"""
    body, gold, hands = queen
    k = Kit('AltarOfTheQueen', spots(296, (92, 64, 50), (92, -64, 50), (-70, 64, 70), (190, 0, 0)), (-138, -138, 0, 138, 138, 230),
            ((600, -188, 352), (0, 0, 126), 31), MIDDLE, [motes('Motes', (0, 0, 36), 72, 12, 'blue', 32)])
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
    H.course(k, 'stone', box(36, -20, 92, 20), [(0, 18, None), (0, 27, None)], p)
    H.course(k, 'trim', box(36, -20, 92, 20), [(-.4, 26.6, 1.0), (1.4, 27.6, .6), (.6, 29, .3), (-2.4, 28.6, 0)], p, 'gold', 90.0)
    k.put('paving', K.flat([(36, -18, 28.4), (92, -18, 28.4), (92, 18, 28.4), (36, 18, 28.4)], [(0, 0), (.44, 0), (.44, .28), (0, .28)], p, UP))
    H.runner(k, at(), [(107, 28.9), (44, 29.1)], 14, p)
    # the island and the queen
    I = {part(k, 'Island', (0, 0, 20), 'up', .20, .32, high=50, late=.40): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(38, 20, 1.0), (44, 29, .55), (50, 38, .05)], I, 20, 'lotus', .8, crease=60)
    H.stage(k, circle(49, 20, 9), 37, 43, I, band=None, wall='stone', R=52, rim=2.2, foot=False)
    H.stage(k, circle(29, 12, 15), 43, 60, I, band='panel', wall='stone', floor='stone', rim=2.0, high=9)
    s, foot = 126.0, (0.0, 0.0, 61.0)
    b = part(k, 'Queen', foot, 'up', .34, .56, high=140, late=.22, topple=((0, 1, 0), 24))
    for g, reg in ((body, 'alabaster'), (gold, 'gilt')):
        g = g.copy()
        g.P = [(foot[0] + x * s, foot[1] + y * s, foot[2] + z * s) for x, y, z in g.P]
        H.skinned(k, g, {b: 1.0}, reg)
    c = tuple(foot[i] + hands[i] * s + (-7.0, 0.0, 9.0)[i] for i in range(3))      # high enough for the player to see her face
    glow(k, 'WellLight', c, 8.6, .84, 0, 'violet', 1.4, 4.4, 2600)
    halo_ring(k, 'LightRing', c, (.25, .1, 1), 15.5, 1.3, .86, 0, 1, 4, stones=3, blue=True)
    # the moon behind her
    M = {part(k, 'Moon', (-52, 0, 40), 'up', .44, .62, high=200, late=.14, topple=((0, 1, 0), -34)): 1.0}
    o = (-52, 0, 150)
    H.crescent(k, o, (1, 0, 0), UP, 108, M, 92, .20, .46, 34)
    H.stage(k, box(-68, -30, -38, 30, 6), 24, 50, M, band='frieze', wall='stone', floor='stone', mid=(-53, 0), high=9)
    for a in (-72, -48, -24, 0, 24, 48, 72):
        w = math.radians(180 + a)
        e = (-50, 108 * math.sin(w) * .915, 150 + 108 * math.cos(w) * .915)
        H.star(k, e, (1, 0, 0), UP, 9.5 if a else 14, M, long_=1.4, thick=1.2)
    r = k.limb('Wheel', L.size([(.72, 0.0), (.82, 1.05), (.86, 1.0)], [(0, 1.0), (.14, 0.0)], work=[(0, 1.0), (.5, 1.10), (1, 1.0)]), at=(-46, 0, 156))
    H.runes(k, (-46, 0, 156), 84, {k.limb('WheelTurn', L.turning(38000, 1, (1, 0, 0)), at=(-46, 0, 156), on=r): 1.0}, (1, 0, 0))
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
    return k


# --------------------------------------------------------------------------- the buttons
ICON = 'hb_%s'                                                  # the names of these buildings in vd_icon.VIEW
# key: (looking down by, turned by, height of the middle, half of the height that is seen, sideways)
VIEW = {ICON % k: v for k, v in {
    'hall1': (20, 0, 205, 150, 0), 'hall2': (18, 0, 338, 208, 0), 'hall3': (16, 0, 352, 236, 0),
    'font': (24, 0, 92, 84, 0), 'altar': (18, 0, 148, 122, 0), 'barracks': (20, 14, 96, 116, 0),
    'forge': (20, 0, 140, 130, 0), 'conclave': (16, 14, 184, 136, 0), 'champions': (22, 12, 122, 140, 0),
    'garden': (22, 0, 112, 128, 0), 'tower': (18, 0, 192, 78, 0), 'tower2': (16, 0, 206, 72, 0),
    'tower3': (16, 0, 212, 80, 0), 'shop': (18, 0, 122, 122, 0)}.items()}


# --------------------------------------------------------------------------- all of them
MAKERS = {'hall1': lambda f: palace(1), 'hall2': lambda f: palace(2), 'hall3': lambda f: palace(3), 'font': lambda f: font(), 'altar': lambda f: altar(f('queen')),
          'barracks': lambda f: barracks(), 'forge': lambda f: forge(), 'conclave': lambda f: conclave(), 'champions': lambda f: champions(f('saber')), 'garden': lambda f: garden(),
          'tower': lambda f: tower('watch'), 'tower2': lambda f: tower('moon'), 'tower3': lambda f: tower('arcane'), 'shop': lambda f: shop()}


def building(key, info=None, figures=None):
    """the model of one building; figures: {'queen': bytes, 'saber': bytes} of the models the statues are taken from"""
    def found(name):
        import hb_statue
        return getattr(hb_statue, name)(figures[name])
    return MAKERS[key](found).finish(info)
