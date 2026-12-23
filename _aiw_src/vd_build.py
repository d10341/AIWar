"""The fourteen buildings of the Void race, each with a shape of its own, made of the parts in vd_kit.py.

The style is that of the Void's own places (Voidstorm, the Voidspire): shale that swept up into thorned blades and tore
open over crystal, broken rings of bronze around singularities, gates under a fan of burning eyes, slabs that drift in the
air. buildings() -> {key: model}, pictures() from vd_art."""
import math

import vd_art as A
import vd_kit as K
from vd_kit import Kit, UP, add, mix, polar, shape

BIG = ('SNDxDULB', 'UBRxDULB', 'SPNxDUME')
MID = ('SNDxDULB', 'UBRxDUMB', 'SPNxDUME')


def spots(top, first, second, third, rally=(150, 0, 0)):
    return {'Overhead Ref': (0, 0, top), 'Origin Ref': (0, 0, 0), 'Sprite First Ref': first, 'Sprite Second Ref ': second, 'Sprite Third Ref': third, 'Sprite RallyPoint Ref': rally}


def motes(at, wide, rate, rise=34.0, life=2.6, size=(5.0, 9.0, 3.0), name='Motes', **kw):
    """sparks that rise out of a crack"""
    return dict(dict(name=name, picture='Textures\\Purple_Glow.blp', at=at, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=26.0,
                     colours=((.40, .55, 1.0), (.62, .55, 1.0), (.35, .20, 1.0)), alpha=(0, 220, 0), flags=0x9000 - 0x1000), **kw)


def rise(k, name, depth, t0, t1, late=.55, over=1.5, gone=190, **kw):
    """a bone whose part climbs out of the ground between t0 and t1 of the birth and sinks back at the end of the death"""
    L = k.life
    return k.limb(name, L.move([(t0, (0, 0, -depth)), (t0 + (t1 - t0) * .82, (0, 0, over)), (t1, (0, 0, 0))], [(late, (0, 0, 0)), (1, (0, 0, -max(depth, gone)))]), **kw)


def trim(k, late=.40):
    """the bone of lamps and flags: they come up when the floor is laid"""
    if not hasattr(k, 'trim_'):
        k.trim_ = rise(k, 'Trim', 170, .50, .64, late)
    return {k.trim_: 1.0}


def fall(k, name, at, axis, height, t0, t1, deg=62.0, late=.18, sink=.72, **kw):
    """the same for a tall part that topples about its foot: axis: the way it turns"""
    L = k.life
    return k.limb(name, L.move([(t0, (0, 0, -height)), (t0 + (t1 - t0) * .86, (0, 0, 2.0)), (t1, (0, 0, 0))], [(sink, (0, 0, -.06 * height)), (1, (0, 0, -height * 1.05 - 40))]),
                  L.lean(axis, [(t0, 9), (t1 - .04, -1.2), (t1, 0)], [(0, 0), (late, 2.5), (late + .30, deg * .55), (sink, deg), (1, deg * 1.08)]), at=at, **kw)


def well(k, r, z=2.0, t=.90):
    """the whirl on the ground out of which a building comes"""
    L = k.life
    b = k.limb('Summoning', L.size([(0, .05), (.06, 1.0), (t - .08, 1.0), (t, 0.0)], [(0, 0), (.08, 1.0), (.45, .9), (.70, 0)], rest=0.0), at=(0, 0, z))
    c = k.limb('SummoningTurn', L.turning(5200, -1), at=(0, 0, z), on=b)
    k.put('halo', K.pane((0, 0, z), (0, 1, 0), (-1, 0, 0), r, K.WHIRL, {c: 1.0}))
    d = k.limb('SummoningTurn2', L.turning(3700, -1), at=(0, 0, z + 1), on=b)
    k.put('halo', K.pane((0, 0, z + 2), (0, 1, 0), (-1, 0, 0), r * .62, K.WHIRL, {d: 1.0}))


def eye(k, name, c, r, t0=.86, on=0, tilt=(.25, 0, 1), arms=3.5, work=1.18, spin=2600, hang=2.0):
    """a singularity that ignites at t0 of the birth, breathes, and swallows itself at the death"""
    L = k.life
    b = k.limb(name, L.hover(hang, 4700), L.size([(t0, 0.0), (t0 + .05, 1.45), (t0 + .08, .92), (t0 + .10, 1.0)], [(0, 1.0), (.07, 1.7), (.16, 0.0)], work=[(0, 1.0), (.25, work), (.5, 1.0), (.75, work), (1, 1.0)]), at=c, on=on)
    seen = k.limb(name + 'Light', L.pulse(.97, 1.05, 1900), at=c, on=b, face=True)
    disc = k.limb(name + 'Disc', L.turning(spin, -1, tilt), at=c, on=b)
    K.hole(k, c, r, b, seen, disc, tilt, arms)
    return b


def ring(k, name, c, axis, R, parts, t0=.70, on=0, stand=1, work=3, **kw):
    """a broken ring that turns around c; it comes together during the birth and drops at the death"""
    L = k.life
    b = k.limb(name + 'Hang', L.hover(2.4, 6100, R), L.size([(t0, .02), (t0 + .10, 1.12), (t0 + .13, 1.0)], None), at=c, on=on)
    f = k.limb(name + 'Fall', L.move(None, [(.14, (0, 0, 0)), (.24, (0, 0, 8)), (.52, (0, 0, -c[2] + 14)), (.62, (0, 0, -c[2] + 14)), (1, (0, 0, -c[2] - R - 70))]),
               L.lean((1, .4, 0), None, [(.14, 0), (.52, 24), (.60, 8), (1, 10)]), at=c, on=b)
    s = k.limb(name, L.spin(axis, stand, work, 5 * (1 if stand > 0 else -1), .4), at=c, on=f)
    K.broken_ring(k, c, axis, R, {s: 1.0}, parts, **kw)
    return s


def drift(k, name, c, size, seed, t0=.80, ms=5200, way=UP):
    L = k.life
    b = k.limb(name, L.move([(t0, (0, 0, -c[2] - 60)), (t0 + .12, (0, 0, 8)), (t0 + .16, (0, 0, 0))], [(.10 + .02 * (seed % 5), (0, 0, 0)), (.42 + .03 * (seed % 4), (0, 0, -c[2] + 6)), (.75, (0, 0, -c[2] + 6)), (1, (0, 0, -c[2] - 40))]), at=c)
    d = k.limb(name + 'Float', L.hover(4.5, ms, seed * 1.3), L.turning(ms * 5, 1 if seed % 2 else -1), at=c, on=b)
    K.shard(k, c, size, {d: 1.0}, seed, way)


def standard(k, name, c, deg, h, w, l, W, on, lean=4.0):
    """a flag in the player's colour on a thorned pole"""
    o = polar(1, deg)
    top = add(add(c, UP, h), o, -lean)
    K.bar(k, [add(c, UP, -4), add(add(c, UP, h * .5), o, -lean * .2), top], lambda f: 2.9 - .9 * f, W, out=polar(1, deg + 90), n=5)
    K.dart(k, add(top, UP, -2), add(top, UP, h * .24 + 6), polar(1, deg + 90), 5.0, 2.8, W)
    p = add(add(top, UP, -5), o, 3.0)
    m = k.limb(name, k.life.sway(polar(1, deg + 90), 3.0, 3400 + int(7 * abs(deg)), deg), at=p, on=on)
    K.banner(k, p, deg, w, l, W, {m: 1.0}, r=1.7, sway=2.4, seed=deg)


# --------------------------------------------------------------------------- the halls
def hall1():
    """Void-crafted Hall: a low spire torn in two over its first singularity"""
    k = Kit('VoidCraftedHall', spots(372, (120, 110, 40), (120, -110, 40), (-110, 60, 60), (215, 0, 0)), (-170, -170, 0, 175, 170, 230),
            ((760, -190, 330), (0, 0, 165), 30), BIG, [motes((10, 0, 60), 46, 9), motes((-20, 0, 250), 30, 5, name='Motes2')])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .15, .80)
    one = {base: 1.0}
    K.terrace(k, K.poly(8, 190, 22.5), 0, 17, one, seed=3, thorns=(45, 90, 135, 180, 225, 270, 315))
    K.terrace(k, K.poly(8, 143, 22.5), 17, 34, one, seed=4)
    K.stairs(k, 205, 174, 0, 17, 38, 3, one)
    K.stairs(k, 156, 131, 17, 34, 30, 3, one, foot=False)
    K.runner(k, [(207, 1.5), (205, 6.6), (194.7, 6.9), (194.4, 12.4), (184.3, 12.6), (184, 18.2), (157, 18.2), (156, 23.6), (147.7, 23.9), (147.4, 29.4), (139.4, 29.6), (139, 35.2), (62, 35.2)], 22, one)
    for i, (r, d, h, n) in enumerate(((196, 118, 70, 4), (198, 242, 62, 4), (190, 180, 84, 5), (202, 66, 34, 3), (202, 294, 38, 3))):
        K.outcrop(k, polar(r, d, 0), 30, h, n, one, 20 + i, d)
    # the split spire
    halves = []
    for s in (1, -1):
        b = fall(k, 'Spire%s' % ('L' if s > 0 else 'R'), (-22, 30 * s, 30), (-s, 0, 0), 330, .16 if s > 0 else .19, .48 if s > 0 else .51)
        halves.append(b)
        q = 1.0 if s > 0 else .90                               # one half is taller
        pts = [(-20, 25 * s, 20), (-20, 38 * s, 88 * q), (-26, 47 * s, 160 * q), (-34, 42 * s, 236 * q), (-34, 24 * s, 306 * q), (-24, 12 * s, 372 * q)]
        K.husk(k, pts, (-.05, s, .05), shape((0, 62), (.30, 68), (.66, 42), (1, 5)), shape((0, 48), (.30, 47), (.66, 26), (1, 4)), {b: 1.0}, thorn=.34)
    # claws around it
    for i, (d, h) in enumerate(((50, 128), (-50, 128), (128, 168), (-128, 168))):
        b = fall(k, 'Claw%d' % (i + 1), polar(166, d, 14), (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0), h, .30 + .03 * i, .50 + .03 * i, -58)
        q = [(168, d, 8), (181, d + 1, h * .36), (172, d + 2, h * .72), (146, d + 3, h * .98), (118, d + 4, h * 1.08)]
        K.blade(k, [polar(*p) for p in q], polar(1, d, .12), shape((0, 30), (.4, 34), (1, 8)), shape((0, 12), (.4, 11), (1, 3)), {b: 1.0}, span=(.28, 1.0))
        K.cluster(k, polar(150, d, 15), add(UP, polar(1, d), -.5), 34, 7.5, 4, {base: 1.0}, 40 + i)
    gate = rise(k, 'Gate', 120, .44, .60, .30)
    K.arch(k, (50, 0, 34), 0, 31, 92, {gate: 1.0}, 5.2)
    for s in (1, -1):
        m = k.limb('Banner%s' % ('L' if s > 0 else 'R'), L.sway((0, 1, 0), 2.6, 3900 + 500 * s, s), at=(48, 62 * s, 142), on=gate)
        K.banner(k, (48, 62 * s, 142), 16 * s, 36, 84, {gate: 1.0}, {m: 1.0}, seed=s)
        K.lamp(k, polar(188, 26 * s, 17), trim(k), 34, None, 6.5)
    light = k.limb('Crack', L.size([(.52, (.1, .1, 0)), (.64, 1.0)], [(.05, 1.0), (.16, 0.0)], work=[(0, 1.0), (.5, (1.5, 1.5, 1)), (1, 1.0)]), at=(-22, 0, 34))
    K.ribbon(k, [(-16, 0, 36), (-18, 0, 120), (-24, 0, 220), (-32, 0, 330)], shape((0, 12), (.45, 20), (1, 4)), {light: 1.0}, 0, tile=150)
    eye(k, 'Eye', (4, 0, 200), 19)
    ring(k, 'Ring', (-18, 0, 214), (.10, 0, 1), 126, ((14, 76), (104, 166), (194, 256), (284, 346)), r=5.0, stars=(0, 90, 180, 270), spikes=(30, 60, 120, 150, 210, 240, 300, 330))
    for i, (r, d, z, q) in enumerate(((74, 60, 312, 20), (82, 190, 330, 24), (70, 300, 344, 17), (104, 130, 276, 15))):
        drift(k, 'Shard%d' % (i + 1), add((-28, 0, 0), polar(r, d, z)), q, 3 + i, .80 + .01 * i, 4700 + 430 * i)
    well(k, 230)
    return k


def hall2():
    """Nethershrine: the hall grown: the halves taller, a wing of stone at either side, eyes on two pillars, two rings"""
    k = Kit('Nethershrine', spots(462, (120, 110, 40), (120, -110, 40), (-110, 60, 60), (215, 0, 0)), (-175, -180, 0, 180, 180, 290),
            ((900, -230, 390), (0, 0, 205), 30), BIG, [motes((10, 0, 60), 46, 11), motes((-20, 0, 320), 34, 7, name='Motes2')])
    L = k.life
    base = k.limb('Terrace', L.move(None, [(.80, (0, 0, 0)), (1, (0, 0, -190))]))
    one = {base: 1.0}
    K.terrace(k, K.poly(8, 194, 22.5), 0, 18, one, seed=3, thorns=(45, 67.5, 90, 112.5, 135, 180, 225, 247.5, 270, 292.5, 315))
    K.terrace(k, K.poly(8, 146, 22.5), 18, 38, one, seed=4)
    K.stairs(k, 212, 178, 0, 18, 42, 3, one)
    K.stairs(k, 160, 134, 18, 38, 34, 3, one, foot=False)
    K.runner(k, [(214, 1.5), (212, 7.0), (201.0, 7.2), (200.7, 13.0), (189.7, 13.2), (189.4, 19.2), (161, 19.2), (160, 25.6), (151.7, 25.9), (151.4, 32.2), (143, 32.4), (142.7, 39.2), (62, 39.2)], 25, one)
    for i, (r, d, h, n) in enumerate(((204, 128, 84, 4), (206, 232, 76, 4), (196, 180, 104, 5))):
        K.outcrop(k, polar(r, d, 0), 32, h, n, one, 20 + i, d)
    # the spire of the first hall stretches upwards
    for s in (1, -1):
        b = k.limb('Spire%s' % ('L' if s > 0 else 'R'), L.size([(0, (.96, .96, .80)), (.08, (.96, .96, .80)), (.50, (1.02, 1.02, 1.03)), (.55, 1.0)], None),
                   L.move(None, [(.72, (0, 0, -24)), (1, (0, 0, -330))]), L.lean((-s, 0, 0), None, [(0, 0), (.18, 2.5), (.48, 34), (.72, 62), (1, 67)]), at=(-22, 30 * s, 34))
        q = 1.18 if s > 0 else 1.06
        pts = [(-20, 26 * s, 24), (-20, 40 * s, 92 * q), (-26, 51 * s, 166 * q), (-36, 47 * s, 244 * q), (-37, 27 * s, 316 * q), (-24, 12 * s, 386 * q)]
        K.husk(k, pts, (-.05, s, .05), shape((0, 64), (.30, 70), (.66, 43), (1, 5)), shape((0, 48), (.30, 48), (.66, 27), (1, 4)), {b: 1.0}, thorn=.36)
    # a wing at either side, leaning away
    for s in (1, -1):
        b = fall(k, 'Wing%s' % ('L' if s > 0 else 'R'), (-14, 112 * s, 30), (-s, 0, 0), 280, .20, .52)
        pts = [(-10, 98 * s, 26), (-12, 122 * s, 96), (-20, 138 * s, 168), (-30, 134 * s, 234), (-38, 116 * s, 284)]
        K.husk(k, pts, (-.10, s, .1), shape((0, 40), (.35, 42), (.72, 24), (1, 3)), shape((0, 27), (.35, 26), (1, 3)), {b: 1.0}, thorn=.42, span=(.16, 1.0), one=0)
        K.cluster(k, (0, 92 * s, 34), (.2, .2 * s, 1), 62, 11, 5, {b: 1.0}, 50 + s)
        K.ribbon(k, [(-4, 100 * s, 50), (-6, 116 * s, 110), (-16, 124 * s, 180), (-28, 122 * s, 240)], shape((0, 9), (.5, 12), (1, 2)), {b: 1.0}, 2, out=(1, 0, 0), tile=130)
    for i, (d, h) in enumerate(((44, 146), (-44, 146), (136, 196), (-136, 196))):
        b = fall(k, 'Claw%d' % (i + 1), polar(168, d, 14), (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0), h, .02, .14, -58)
        q = [(170, d, 8), (186, d + 1, h * .36), (178, d + 2, h * .72), (150, d + 3, h * .98), (118, d + 4, h * 1.08)]
        K.blade(k, [polar(*p) for p in q], polar(1, d, .12), shape((0, 32), (.4, 37), (1, 8)), shape((0, 13), (.4, 12), (1, 3)), {b: 1.0}, span=(.20, 1.0))
        K.cluster(k, polar(150, d, 16), add(UP, polar(1, d), -.5), 38, 8, 4, {base: 1.0}, 40 + i)
    gate = k.limb('Gate', L.move(None, [(.30, (0, 0, 0)), (1, (0, 0, -230))]), L.size([(.10, 1.0), (.30, 1.06), (.34, 1.0)], None), at=(52, 0, 38))
    K.arch(k, (54, 0, 38), 0, 34, 102, {gate: 1.0}, 5.8, orbs=7)
    for s in (1, -1):
        m = k.limb('Banner%s' % ('L' if s > 0 else 'R'), L.sway((0, 1, 0), 2.6, 3900 + 500 * s, s), at=(54, 68 * s, 158), on=gate)
        K.banner(k, (54, 68 * s, 158), 16 * s, 40, 96, {gate: 1.0}, {m: 1.0}, seed=s)
        # the pillars with their eyes
        p = polar(176, 27 * s, 18)
        b = rise(k, 'Pillar%s' % ('L' if s > 0 else 'R'), 150, .40, .60, .35)
        K.rock(k, p, add(p, UP, 74), 13, {b: 1.0}, 60 + s, 6, blunt=.80)
        for i in range(3):
            w = polar(1, 120 * i + 60, 0)
            K.bar(k, [add(add(p, w, 11), UP, 40), add(add(p, w, 21), UP, 74), add(add(p, w, 17), UP, 104), add(add(p, w, 6), UP, 124)], lambda f: 3.6 * (1.05 - f), {b: 1.0}, out=w, n=8)
        K.star(k, add(p, (0, 0, 60), 1), (1, 0, 0), UP, 15, {b: 1.0}, long_=1.5)
        eye(k, 'Eye%s' % ('L' if s > 0 else 'R'), add(p, UP, 94), 7.5, .72, arms=2.6, spin=1900, hang=1.2)
    light = k.limb('Crack', L.size([(0, .8), (.3, .8), (.55, 1.0)], [(.05, 1.0), (.16, 0.0)], work=[(0, 1.0), (.5, (1.5, 1.5, 1)), (1, 1.0)]), at=(-22, 0, 38))
    K.ribbon(k, [(-16, 0, 40), (-18, 0, 140), (-26, 0, 260), (-34, 0, 400)], shape((0, 13), (.45, 22), (1, 4)), {light: 1.0}, 0, tile=150)
    eye(k, 'Eye', (6, 0, 236), 23, .84)
    ring(k, 'Ring', (-20, 0, 250), (.10, 0, 1), 138, ((14, 76), (104, 166), (194, 256), (284, 346)), .58, r=5.8, stars=(0, 90, 180, 270), spikes=(30, 60, 120, 150, 210, 240, 300, 330))
    ring(k, 'Ring2', (-28, 0, 352), (-.16, .10, 1), 84, ((20, 160), (200, 340)), .66, stand=-1, work=-4, r=4.4, stars=(0, 180), spikes=(60, 120, 240, 300))
    for i, (r, d, z, q) in enumerate(((104, 60, 372, 22), (112, 190, 398, 27), (96, 300, 410, 19), (128, 130, 322, 17), (134, 246, 336, 20))):
        drift(k, 'Shard%d' % (i + 1), add((-28, 0, 0), polar(r, d, z)), q, 3 + i, .74 + .01 * i, 4700 + 430 * i)
    well(k, 235)
    return k


def hall3():
    """The Great Rift: the spire torn open, a great singularity between its horns, a stream of light from the ground into it"""
    k = Kit('GreatRift', spots(520, (120, 110, 40), (120, -110, 40), (-110, 60, 60), (215, 0, 0)), (-180, -185, 0, 185, 185, 330),
            ((1010, -260, 450), (0, 0, 235), 30), BIG, [motes((0, 0, 60), 70, 16, 60, 3.0, (6.0, 11.0, 3.0)), motes((-20, 0, 380), 50, 9, name='Motes2')])
    L = k.life
    base = k.limb('Terrace', L.move(None, [(.80, (0, 0, 0)), (1, (0, 0, -190))]))
    one = {base: 1.0}
    K.terrace(k, K.poly(8, 198, 22.5), 0, 18, one, seed=3, thorns=(45, 67.5, 90, 112.5, 135, 157.5, 180, 202.5, 225, 247.5, 270, 292.5, 315))
    K.terrace(k, K.poly(8, 156, 22.5), 18, 38, one, seed=4)
    K.stairs(k, 216, 182, 0, 18, 46, 3, one)
    K.stairs(k, 170, 143, 18, 38, 38, 3, one, foot=False)
    K.runner(k, [(218, 1.5), (216, 7.0), (205.0, 7.2), (204.7, 13.0), (193.7, 13.2), (193.4, 19.2), (171, 19.2), (170, 25.6), (161.3, 25.9), (161, 32.2), (152.3, 32.4), (152, 39.2), (84, 39.2)], 28, one)
    for i, (r, d, h, n) in enumerate(((206, 126, 92, 4), (208, 234, 84, 4), (200, 180, 112, 5))):
        K.outcrop(k, polar(r, d, 0), 33, h, n, one, 20 + i, d)
    # the two horns: rooted wide, they bend around the hole and nearly meet above it
    for s in (1, -1):
        b = k.limb('Horn%s' % ('L' if s > 0 else 'R'), L.lean((-s, 0, 0), [(0, 15), (.10, 15), (.46, -3), (.52, 0)], [(0, 0), (.18, 2.5), (.48, 34), (.72, 60), (1, 66)]),
                   L.size([(0, (.90, .90, .78)), (.10, (.90, .90, .78)), (.46, (1.02, 1.02, 1.02)), (.52, 1.0)], None), L.move(None, [(.72, (0, 0, -24)), (1, (0, 0, -360))]), at=(-20, 60 * s, 34))
        q = 1.0 if s > 0 else .93
        pts = [(-12, 52 * s, 24), (-14, 88 * s, 108 * q), (-20, 106 * s, 206 * q), (-26, 94 * s, 306 * q), (-24, 58 * s, 392 * q), (-10, 18 * s, 452 * q)]
        K.husk(k, pts, (-.05, s, .02), shape((0, 66), (.30, 66), (.66, 40), (1, 4)), shape((0, 46), (.30, 46), (.66, 27), (1, 4)), {b: 1.0}, thorn=.40)
        for i, (x, y, z, h) in enumerate(((22, 78, 128, 46), (14, 100, 214, 40), (-2, 90, 300, 32))):      # crystal that grows out of the torn side
            K.cluster(k, (x - 20, (y - 6) * s, z * q), (.35, -.9 * s, .35), h, h * .19, 4, {b: 1.0}, 70 + i + 5 * s, .8)
    for i, (d, h) in enumerate(((42, 158), (-42, 158), (92, 176), (-92, 176), (138, 226), (-138, 226))):
        b = fall(k, 'Claw%d' % (i + 1), polar(172, d, 14), (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0), h, .10 + .03 * i, .34 + .03 * i, -58)
        q = [(174, d, 8), (194, d + 1, h * .36), (190, d + 2, h * .72), (164, d + 3, h * .98), (130, d + 4, h * 1.10)]
        K.blade(k, [polar(*p) for p in q], polar(1, d, .12), shape((0, 33), (.4, 38), (1, 8)), shape((0, 13), (.4, 12), (1, 3)), {b: 1.0}, span=(.16, 1.0))
        if i < 4:
            K.cluster(k, polar(158, d, 16), add(UP, polar(1, d), -.5), 40, 8.5, 4, {base: 1.0}, 40 + i)
    # the rift in the middle of the floor and the stream that rises out of it
    pool = k.limb('Rift', L.size([(.30, (.05, .05, 1)), (.60, (1.08, 1.08, 1)), (.66, 1.0)], [(.20, 1.0), (.50, (.05, .05, 1))]), at=(0, 0, 39))
    n = 28
    edge = [polar(58 * (1 + .10 * math.sin(5 * a) + .05 * math.sin(11 * a + 1)), math.degrees(a), 39.6) for a in [2 * math.pi * i / n for i in range(n)]]
    k.put('deep', K.flat(edge, [(p[0] / 120.0, p[1] / 120.0) for p in edge], {pool: 1.0}, UP))
    turn = k.limb('RiftTurn', L.turning(7000, -1), at=(0, 0, 41), on=pool)
    k.put('halo', K.pane((0, 0, 41), (0, 1, 0), (-1, 0, 0), 92, K.WHIRL, {turn: 1.0}))
    for i in range(9):
        w = 40 * i + 14
        K.crystal(k, polar(60, w, 34), polar(72 + 6 * (i % 3), w + 4, 56 + 9 * (i * 5 % 4)), 6.5, {pool: 1.0}, 80 + i)
    light = k.limb('Stream', L.size([(.62, (.2, .2, 0)), (.74, (1.3, 1.3, 1)), (.78, 1.0)], [(.05, 1.0), (.10, (1.8, 1.8, 1)), (.17, 0.0)], work=[(0, 1.0), (.5, (1.7, 1.7, 1)), (1, 1.0)]), at=(0, 0, 40))
    K.stream(k, (0, 0), 40, 246, 26, 9, {light: 1.0}, 0, 120, 12, 2, 0)
    K.stream(k, (0, 0), 40, 246, 13, 5, {light: 1.0}, 1, 90, 10, 2, 0)
    K.stream(k, (0, 0), 262, 420, 5, 15, {light: 1.0}, 2, 120, 10, 2, 0)
    eye(k, 'Eye', (0, 0, 252), 40, .82, arms=3.2, tilt=(.42, .12, 1), spin=3600, hang=3.0)
    ring(k, 'Ring', (0, 0, 252), (.55, .15, 1), 92, ((20, 160), (200, 340)), .62, r=6.0, stars=(0, 180), spikes=(50, 90, 130, 230, 270, 310))
    ring(k, 'Ring2', (0, 0, 252), (-.55, .35, 1), 150, ((14, 76), (104, 166), (194, 256), (284, 346)), .68, stand=-1, work=-3, r=6.2, stars=(0, 90, 180, 270), spikes=(30, 60, 120, 150, 210, 240, 300, 330))
    for s in (1, -1):
        b = rise(k, 'Post%s' % ('L' if s > 0 else 'R'), 150, .36, .56, .35)
        p = polar(164, 20 * s, 18)
        K.rock(k, p, add(p, UP, 58), 12, {b: 1.0}, 90 + s, 6, blunt=.80)
        K.lamp(k, add(p, UP, 56), {b: 1.0}, 22, None, 8.5)
        m = k.limb('Banner%s' % ('L' if s > 0 else 'R'), L.sway((0, 1, 0), 2.6, 3900 + 500 * s, s), at=add(p, (12, 6 * s, 66)), on=b)
        K.banner(k, add(p, (12, 6 * s, 66)), 18 * s, 34, 60, {b: 1.0}, {m: 1.0}, seed=s, v=(.08, .92))
    for i, (r, d, z, q) in enumerate(((126, 58, 420, 25), (134, 186, 452, 31), (122, 300, 446, 23), (164, 130, 372, 20), (170, 246, 384, 24), (70, 160, 500, 18), (60, 20, 482, 15))):
        drift(k, 'Shard%d' % (i + 1), add((-10, 0, 0), polar(r, d, z)), q, 3 + i, .70 + .01 * i, 4700 + 430 * i)
    well(k, 240)
    return k


# --------------------------------------------------------------------------- economy and defence
def siphon():
    """Void Siphon: a mine torn open under five claws; a singularity swallows its gold piece by piece"""
    k = Kit('VoidSiphon', spots(268, (100, 90, 40), (100, -90, 40), (-95, 40, 50), (175, 0, 0)), (-135, -140, 0, 140, 140, 150),
            ((640, -170, 300), (0, 0, 104), 30), MID, [motes((0, 0, 70), 50, 10, 46)])
    L = k.life
    base = rise(k, 'Mine', 100, .02, .24, .70)
    one = {base: 1.0}
    K.mound(k, [(150, -8, 5), (132, 8, 7), (112, 30, 8), (92, 50, 8), (72, 66, 7), (54, 76, 5), (42, 70, 3), (33, 46, 2), (24, 44, 1)], one, 30, 5)
    K.disc(k, 'deep', (0, 0, 56), 40, one)
    for i, (r, d, h, n) in enumerate(((138, 72, 62, 4), (140, 286, 54, 4), (134, 180, 78, 5), (142, 134, 50, 3), (140, 228, 46, 3))):
        K.outcrop(k, polar(r, d, 0), 24, h, n, one, 60 + i, d)
    for i in range(26):                                         # gold in the broken slopes
        d = 137.5 * i + 20
        r = 48 + 84 * ((i * 7) % 26) / 26.0
        if abs((d + 180) % 360 - 180) < 24 and r > 86:
            continue
        z = max(6, 82 - .74 * (r - 44)) if r > 44 else 70
        K.nugget(k, polar(r, d, z), 7 + 6.5 * ((i * 5) % 7) / 7.0, one, i)
    mouth = rise(k, 'Mouth', 110, .22, .34, .40)
    for s in (1, -1):
        standard(k, 'Flag%s' % ('L' if s > 0 else 'R'), (118, 74 * s, 0), 14 * s, 92, 27, 56, {mouth: 1.0}, mouth)
    K.arch(k, (134, 0, -2), 0, 33, 78, {mouth: 1.0}, 5.8, fill='deep', orbs=3, depth=8)
    for s in (1, -1):
        K.rock(k, (122, 44 * s, -8), (104, 42 * s, 62), 24, {mouth: 1.0}, 150 + s, 7, blunt=.62)
    K.rock(k, (112, 0, 40), (96, 0, 92), 30, {mouth: 1.0}, 155, 7, .8, blunt=.7)
    for s in (1, -1):
        K.nugget(k, (156, 26 * s, 5), 9, one, 90 + s)
        K.nugget(k, (166, 14 * s, 3), 6, one, 95 + s)
        K.lamp(k, (146, 60 * s, 0), trim(k), 40, None, 7.0)
    for i, d in enumerate((40, 112, 180, 248, 320)):
        b = fall(k, 'Claw%d' % (i + 1), polar(134, d, 6), (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0), 190, .30 + .035 * i, .50 + .035 * i, -52)
        q = [(134, d, -4), (154, d + 3, 66), (142, d + 8, 128), (110, d + 14, 176), (66, d + 20, 206)]
        K.blade(k, [polar(*p) for p in q], polar(1, d, .10), shape((0, 32), (.4, 34), (1, 6)), shape((0, 14), (.4, 12), (1, 3)), {b: 1.0}, span=(.10, 1.0))
        K.cluster(k, polar(118, d + 10, 18), add(UP, polar(1, d), .4), 38, 8, 4, {base: 1.0}, 30 + i)
    eye(k, 'Eye', (0, 0, 176), 21, .84, arms=3.2, tilt=(.30, .05, 1), spin=2300)
    ring(k, 'Ring', (0, 0, 176), (.16, .06, 1), 74, ((10, 80), (100, 170), (190, 260), (280, 350)), .70, r=4.8, stars=(0, 90, 180, 270), spikes=(28, 62, 118, 152, 208, 242, 298, 332))
    light = k.limb('Pull', L.size([(.86, (.2, .2, 0)), (.90, (.55, .55, 1))], [(.05, .5), (.10, (1.3, 1.3, 1)), (.17, 0.0)], rest=(.55, .55, 1), work=[(0, (.9, .9, 1)), (.5, (1.35, 1.35, 1)), (1, (.9, .9, 1))]), at=(0, 0, 56))
    K.stream(k, (0, 0), 56, 170, 27, 8, {light: 1.0}, 0, 110, 12)
    K.stream(k, (0, 0), 56, 170, 14, 5, {light: 1.0}, 1, 80, 10)
    pull = k.limb('Gold', L.size([(.88, 0.0), (.90, 1.0)], [(.08, 1.0), (.16, 0.0)]), at=(0, 0, 60))
    for i in range(9):                                          # it climbs in a spiral and is gone
        t = k.limb('Orbit%d' % (i % 3 + 1), L.turning((5200, 6700, 4300)[i], -1), at=(0, 0, 60), on=pull) if i < 3 else t_[i % 3]
        if i < 3:
            t_ = (t_ if i else []) + [t]
        a = 120.0 * (i // 3) + 40 * i
        c = polar(1, a)
        g = k.limb('Nugget%d' % (i + 1), L.journey([(0, 0, 0), add((0, 0, 34), c, -8), add((0, 0, 74), c, -26), add((0, 0, 116), c, -56)], 6400, i / 9.0), at=polar(56, a, 58), on=t)
        K.nugget(k, polar(56, a, 58), 8.5 + 2.5 * (i % 3), {g: 1.0}, 70 + i)
    well(k, 175)
    return k


def petals(k, open_, W, base, hold):
    """the five plates of the bunker, closed over their light or opened like a claw"""
    for i in range(5):
        d = 36 + 72 * i
        ax = (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)
        b = hold(i, d, ax)
        if open_:
            q = [(54, d, 8), (80, d, 40), (99, d, 78), (103, d, 116), (90, d, 150)]
            w, t, th = shape((0, 40), (.35, 39), (.72, 21), (1, 3)), shape((0, 17), (.4, 15), (1, 3)), .42
        else:
            q = [(62, d, 6), (77, d, 30), (72, d, 58), (48, d, 82), (30, d, 100), (31, d, 122), (45, d, 142)]
            w, t, th = shape((0, 40), (.28, 45), (.56, 27), (.76, 13), (1, 2)), shape((0, 15), (.3, 15), (.7, 8), (1, 2)), shape((0, .22), (.5, .30), (.75, .6), (1, .7))
        K.husk(k, [polar(*p) for p in q], polar(1, d, .30), w, t, {b: 1.0}, thorn=th, span=(.30 + .035 * i, 1.0), step=.17, coarse=not open_)


def bunker():
    """Shadow Bunker: five plates of shale closed over a light that burns through their seams"""
    k = Kit('ShadowBunker', spots(150, (62, 48, 30), (62, -48, 30), (-60, 30, 40), (110, 0, 0)), (-88, -88, 0, 88, 88, 88),
            ((400, -110, 200), (0, 0, 44), 30), MID, [motes((0, 0, 40), 60, 5, 26)])
    L = k.life
    base = rise(k, 'Terrace', 40, .02, .22, .78)
    one = {base: 1.0}
    K.terrace(k, K.poly(5, 99, 0), 0, 11, one, seed=7, thorns=(0, 72, 144, 216, 288), rim=3.0, rough=3)
    for i, d in enumerate((30, 100, 172, 250, 325)):
        K.outcrop(k, polar(84, d, 0), 9, 17, 2, one, 10 + i, d)
    for i in (1, -1):
        standard(k, 'Flag%s' % ('L' if i > 0 else 'R'), polar(91, 72 * i, 10), 30 * i, 74, 22, 42, trim(k), k.trim_)
    petals(k, False, one, base, lambda i, d, ax: fall(k, 'Plate%d' % (i + 1), polar(66, d, 10), ax, 135, .26 + .06 * i, .48 + .06 * i, -58))
    core = k.limb('Core', L.size([(.30, .05), (.60, 1.0)], [(0, 1.0), (.10, 1.12), (.24, .05)], work=[(0, 1.0), (.5, 1.05), (1, 1.0)]), at=(0, 0, 10))
    K.ball(k, (0, 0, 28), 56, {core: 1.0}, mat='deep', n=16, m=8, uv=lambda p: (p[1] / 70.0, -p[2] / 70.0 - p[0] / 160.0))
    for i in range(5):                                          # light in the seams
        d = 72 * i
        K.ribbon(k, [polar(66, d, 10), polar(73, d, 34), polar(64, d, 60), polar(38, d, 82), polar(8, d, 94)], shape((0, 13), (.5, 11), (1, 6)), {core: 1.0}, i % 4, out=polar(1, d, .3), tile=90, n=8, cross=False)
    ring_ = rise(k, 'Thorns', 60, .60, .74, .40)
    K.broken_ring(k, (0, 0, 24), UP, 93, {ring_: 1.0}, [(72 * i + 8, 72 * i + 64) for i in range(5)], r=3.6, spikes=[72 * i + d for i in range(5) for d in (22, 50)], stars=[72 * i for i in range(5)], wide=1.5)
    eye(k, 'Eye', (0, 0, 118), 11, .82, arms=2.6, spin=2200, hang=1.5)
    well(k, 112)
    return k


def tower():
    """Void Bunker: the plates opened like a claw around the eye that shoots"""
    k = Kit('VoidBunker', spots(214, (62, 48, 30), (62, -48, 30), (-60, 30, 40), (110, 0, 0)), (-88, -88, 0, 88, 88, 160),
            ((470, -130, 240), (0, 0, 84), 30), MID, [motes((0, 0, 60), 34, 9, 44)], K.SEQS[:3] + (K.ATTACK,) + K.SEQS[3:])
    L = k.life
    base = k.limb('Terrace', L.move(None, [(.78, (0, 0, 0)), (1, (0, 0, -150))]))
    one = {base: 1.0}
    K.terrace(k, K.poly(5, 99, 0), 0, 11, one, seed=7, thorns=(0, 36, 72, 108, 144, 180, 216, 252, 288, 324), rim=3.0, rough=3)
    for i, d in enumerate((30, 100, 172, 250, 325)):
        K.outcrop(k, polar(84, d, 0), 9, 17, 2, one, 10 + i, d)
    for i in (1, -1):
        standard(k, 'Flag%s' % ('L' if i > 0 else 'R'), polar(91, 72 * i, 10), 30 * i, 74, 22, 42, trim(k), k.trim_)

    def hold(i, d, ax):
        return k.limb('Claw%d' % (i + 1), L.lean(ax, [(0, 40), (.10, 40), (.34 + .04 * i, -7), (.40 + .04 * i, 0)], [(0, 0), (.16, 4), (.46, -30), (.70, -66), (1, -70)], work=[(0, 0), (.5, -4), (1, 0)], extra={'Attack': [(0, 0), (.22, 7), (.6, -2), (1, 0)]}),
                      L.move(None, [(.70, (0, 0, -4)), (1, (0, 0, -190))]), at=polar(62, d, 12))
    petals(k, True, one, base, hold)
    core = k.limb('Core', L.size([(0, (1, 1, .6)), (.4, 1.0)], [(0, 1.0), (.30, .1)]), at=(0, 0, 10))
    K.disc(k, 'deep', (0, 0, 14), 50, {core: 1.0})
    K.lathe(k, 'fit', (0, 0, 10), [(56, 0, .1), (57, 6, .5), (53, 9, .8), (48, 6, .98)], {core: 1.0}, 15, 'bronze', 3)
    for i in range(5):
        K.crystal(k, polar(38, 72 * i, 8), polar(46, 72 * i + 8, 42 + 6 * (i % 2)), 6.5, {core: 1.0}, 20 + i)
    stem = rise(k, 'Stem', 130, .30, .56, .30)
    K.lathe(k, 'rock', (0, 0, 8), [(20, 0, 0), (14, 10, .1), (10, 34, .32), (9, 58, .55), (13, 78, .75)], {stem: 1.0}, 7, None, 1, 22)
    K.lathe(k, 'fit', (0, 0, 84), [(13, 0, .05), (19, 5, .45), (15, 10, .8), (6, 12, .95), (.4, 12.5, .98)], {stem: 1.0}, 10, 'bronze', 1)
    for i in range(3):
        d = 120 * i + 60
        K.bar(k, [polar(12, d, 88), polar(32, d + 6, 94), polar(43, d + 14, 112), polar(40, d + 22, 136)], lambda f: 5.8 * (1 - .84 * f), {stem: 1.0}, out=polar(1, d), n=12, shift=.3 * i)
    c = (0, 0, 130)
    b = k.limb('Eye', L.size([(.80, 0.0), (.86, 1.4), (.90, 1.0)], [(0, 1.0), (.07, 1.7), (.16, 0.0)], work=[(0, 1.0), (.5, 1.15), (1, 1.0)], extra={'Attack': [(0, 1.0), (.16, .72), (.34, 1.55), (.65, .95), (1, 1.0)]}), at=c)
    seen = k.limb('EyeLight', L.pulse(.96, 1.06, 1500), at=c, on=b, face=True)
    whirl = k.limb('EyeDisc', L.turning(1900, -1, (.25, 0, 1)), at=c, on=b)
    K.hole(k, c, 16, b, seen, whirl, (.25, 0, 1), 3.1)
    ring(k, 'Ring', c, (.22, .08, 1), 52, ((14, 106), (134, 226), (254, 346)), .66, r=4.2, stars=(0, 120, 240), spikes=(30, 90, 150, 210, 270, 330), stand=-1, work=-3)
    light = k.limb('Light', L.size([(.80, (.2, .2, 0)), (.86, 1.0)], [(.05, 1.0), (.15, 0.0)]), at=(0, 0, 14))
    K.stream(k, (0, 0), 14, 124, 20, 7, {light: 1.0}, 2, 90, 10)
    well(k, 112)
    return k


# --------------------------------------------------------------------------- altar and shop
def idol(k, x, z, q, W, seen):
    """the lord of the abyss in stone: horns, a hood without a face, thorned shoulders, hands held out over the bowl"""
    P = lambda a, b, c: (x + q * a, q * b, z + q * c)
    n, rows, uvs = 36, [], []
    for h, a, b in ((-8, 54, 68), (12, 46, 57), (34, 37, 47), (56, 33, 44), (76, 33, 51), (92, 28, 53), (102, 18, 34), (108, 8, 14)):
        fold = .10 * max(0.0, 1 - h / 80.0)
        ts = [2 * math.pi * j / n for j in range(n + 1)]
        rows.append([P(-6 - .10 * h + a * (1 + fold * math.cos(9 * t)) * math.cos(t), b * (1 + fold * math.cos(9 * t)) * math.sin(t), h) for t in ts])
        uvs.append([(2.6 * j / n, -h / 118.0) for j in range(n + 1)])
    k.put('stone', K.outward(K.loft(rows, uvs, W, 30)))
    # a breastplate, a belt
    K.star(k, P(24, 0, 84), (1, 0, .45), UP, 21 * q, W, long_=1.5, thick=.30)
    K.bar(k, [P(-9 + 38 * math.cos(t), 48 * math.sin(t), 58 + 6 * math.cos(t)) for t in [2 * math.pi * j / 16 for j in range(16)]], 4.2 * q, W, out=lambda f: polar(1, 360 * f), n=24, closed=True, wide=1.7)
    for s in (1, -1):
        up = lambda f, s=s: (-.05, s * (.15 + 1.1 * f), 1.0 - .4 * f)
        K.husk(k, [P(-14, 66 * s, 98), P(-8, 92 * s, 82), P(0, 104 * s, 52)], up, shape((0, 26 * q), (.4, 29 * q), (1, 3)), shape((0, 12 * q), (.4, 14 * q), (1, 3)), W, thorn=.55, span=(.35, 1.0))
        K.husk(k, [P(-16, 8 * s, 102), P(-18, 42 * s, 126), P(-16, 78 * s, 122), P(-10, 106 * s, 96)], up, shape((0, 18 * q), (.35, 35 * q), (.7, 30 * q), (1, 4)), shape((0, 9 * q), (.4, 19 * q), (1, 3)), W, thorn=.60, span=(.18, 1.0))
        K.horn(k, [P(-26, 18 * s, 146), P(-34, 46 * s, 158), P(-42, 62 * s, 188), P(-38, 54 * s, 222), P(-26, 36 * s, 246)], lambda f: q * 11.0 * (1 - .92 * f ** 1.3), W, 14, 8, out=(0, s, .2))
        arm = K.Line([P(-8, 84 * s, 92), P(14, 90 * s, 58), P(42, 68 * s, 44), P(62, 44 * s, 52)])
        ring8 = [(math.cos(2 * math.pi * j / 8), math.sin(2 * math.pi * j / 8)) for j in range(9)]
        rad = lambda f: q * (15 - 6 * f)
        K.tube(k, 'stone', arm, lambda f: [(a * rad(f), b * rad(f)) for a, b in ring8], lambda f, g: (g * .6, f * .9), W, UP, 10, 50)
        for f in (.58, .72, .86):
            K.hoop(k, arm, f, rad(f) * 1.08, 2.6 * q, W)
        for j in range(4):                                      # open hands
            y = 44 - (j - 1.5) * 7.0
            K.horn(k, [P(58, y * s, 52), P(75, (y - 1) * s, 53), P(87, (y - 3) * s, 62), P(88, (y - 5) * s, 76)], lambda f: q * 4.4 * (1 - .88 * f), W, 7, 6, out=UP)
        K.horn(k, [P(56, 34 * s, 54), P(64, 22 * s, 58), P(68, 17 * s, 72)], lambda f: q * 4.6 * (1 - .88 * f), W, 6, 6, out=UP)
    over = lambda f: mix((-1, 0, .1), (.15, 0, 1), min(1.0, max(0.0, f * 1.9 - .2)))
    K.husk(k, [P(-26, 0, 88), P(-48, 0, 118), P(-54, 0, 150), P(-42, 0, 174), P(-18, 0, 184), P(0, 0, 180)], over, shape((0, 36 * q), (.45, 36 * q), (.75, 25 * q), (1, 3)), shape((0, 22 * q), (.35, 24 * q), (.7, 14 * q), (1, 3)), W, thorn=.42, span=(.25, 1.0))
    c = P(-4, 0, 134)
    K.hole(k, c, 21 * q, seen[0], seen[1], seen[2], (.55, 0, .83), 2.3)
    return c


def altar():
    """Altar of the Abyss: the lord of the abyss under a broken halo; what is offered in the bowl is drawn into his hood"""
    k = Kit('AltarOfTheAbyss', spots(268, (84, 74, 40), (84, -74, 40), (-80, 40, 90), (165, 0, 0)), (-115, -115, 0, 125, 115, 190),
            ((640, -170, 300), (0, 0, 112), 30), MID, [motes((40, 0, 60), 34, 7, 30)])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .18, .80)
    one = {base: 1.0}
    K.terrace(k, K.poly(8, 134, 22.5), 0, 15, one, seed=12, thorns=(45, 90, 135, 180, 225, 270, 315))
    K.terrace(k, K.poly(6, 98, 30), 15, 33, one, seed=13, c=(-28, 0), thorns=(90, 150, 210, 270))
    K.stairs(k, 146, 116, 0, 15, 36, 3, one)
    K.stairs(k, 82, 55, 15, 33, 28, 3, one, foot=False)
    K.runner(k, [(148, 1.5), (146, 6.0), (136.2, 6.2), (136, 11), (126.2, 11.2), (126, 16.2), (83, 16.2), (82, 22), (73.2, 22.2), (73, 28), (64.2, 28.2), (64, 34.2), (52, 34.2)], 21, one)
    for i, (r, d, h, n) in enumerate(((132, 112, 46, 4), (134, 246, 52, 4), (128, 180, 60, 4))):
        K.outcrop(k, polar(r, d, 0), 22, h, n, one, 130 + i, d)
    god = rise(k, 'Idol', 260, .20, .48, .50, 2.0)
    K.lathe(k, 'rock', (-46, 0, 30), [(66, 0, 0), (60, 9, .1), (52, 14, .2)], {god: 1.0}, 14, None, 3, 22)
    K.lathe(k, 'fit', (-46, 0, 38), [(61, 0, .1), (63, 4, .5), (56, 7, .95)], {god: 1.0}, 14, 'bronze', 2)
    face = add((-46, 0, 44), (-4 * .84, 0, 134 * .84))
    gaze = k.limb('Face', L.size([(.82, 0.0), (.87, 1.45), (.90, .92), (.92, 1.0)], [(0, 1.0), (.07, 1.6), (.16, 0.0)], work=[(0, 1.0), (.25, 1.15), (.5, 1.0), (.75, 1.15), (1, 1.0)]), at=face, on=god)
    idol(k, -46, 44, .84, {god: 1.0}, (gaze, k.limb('FaceLight', L.pulse(.97, 1.05, 1900), at=face, on=gaze, face=True), k.limb('FaceDisc', L.turning(2100, -1, (.55, 0, .83)), at=face, on=gaze)))
    # two hooks of shale behind him
    for s in (1, -1):
        b = fall(k, 'Hook%s' % ('L' if s > 0 else 'R'), (-76, 84 * s, 20), (-s, 0, 0), 190, .40, .58, 50)
        K.blade(k, [(-74, 80 * s, 16), (-88, 118 * s, 62), (-96, 126 * s, 118), (-98, 108 * s, 166), (-94, 78 * s, 194)], (-.25, s, .1), shape((0, 32), (.4, 34), (1, 6)), shape((0, 14), (.4, 12), (1, 3)), {b: 1.0}, span=(.08, 1.0))
        K.cluster(k, (-60, 82 * s, 32), (0, .3 * s, 1), 40, 8, 4, one, 140 + s)
        standard(k, 'Banner%s' % ('L' if s > 0 else 'R'), (2, 98 * s, 15), 0, 100, 31, 66, trim(k), k.trim_)
        K.lamp(k, (108, 58 * s, 15), trim(k), 42, None, 8.5)
    ring(k, 'Halo', (-64, 0, 166), (.58, 0, .81), 80, ((22, 82), (98, 158), (202, 262), (278, 338)), .62, stand=0, work=1, r=5.0, stars=(0, 90, 180, 270), spikes=(38, 52, 66, 114, 128, 142, 218, 232, 246, 294, 308, 322), size=1.1)
    # the eye over its bowl
    bowl = rise(k, 'Bowl', 80, .50, .62, .35)
    K.lathe(k, 'rock', (32, 0, 32), [(17, 0, 0), (11, 8, .1), (9, 20, .25), (19, 30, .4)], {bowl: 1.0}, 8, None, 1, 22)
    K.lathe(k, 'fit', (32, 0, 32), [(19, 30, .05), (24, 36, .5), (20, 38, .8), (16, 32, .98)], {bowl: 1.0}, 12, 'bronze', 1)
    K.disc(k, 'deep', (32, 0, 65), 19, {bowl: 1.0}, 12, 60.0)
    k.glint((32, 0, 66), 30, {bowl: 1.0})
    light = k.limb('Light', L.size([(.84, (.2, .2, .2)), (.90, 1.0)], [(.05, 1.0), (.15, 0.0)], work=[(0, 1.0), (.5, (1.0, 1.9, 1.0)), (1, 1.0)]), at=(32, 0, 66))
    K.ribbon(k, [(32, 0, 64), (32, 0, 100), (8, 0, 138), (-36, 0, 157)], shape((0, 9), (.5, 6), (1, 12)), {light: 1.0}, 1, out=(1, 0, .3), tile=90)
    well(k, 150)
    return k


def shop():
    """Shrine of Whispers: a great hook of shale over a market of forbidden things; the eye in its lantern looks at the buyer"""
    k = Kit('ShrineOfWhispers', spots(292, (90, 80, 40), (90, -80, 40), (-90, 40, 60), (170, 0, 0)), (-130, -135, 0, 135, 135, 150),
            ((660, -190, 300), (0, 0, 108), 30), MID, [motes((30, 0, 40), 60, 7, 26)])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .18, .80)
    one = {base: 1.0}
    K.terrace(k, [(152, 0), (150, 52), (142, 106), (150, 154), (150, 206), (142, 254), (150, 308)], 0, 15, one, seed=21, thorns=(52, 106, 154, 206, 254, 308))
    K.stairs(k, 164, 134, 0, 15, 34, 3, one)
    K.runner(k, [(166, 1.5), (164, 6.0), (154.2, 6.2), (154, 11), (144.2, 11.2), (144, 16.2), (66, 16.2)], 20, one)
    K.terrace(k, K.poly(7, 62, 0), 15, 25, one, seed=22, c=(-38, 0), rim=2.6)
    for i, (r, d, h, n) in enumerate(((146, 130, 58, 4), (148, 226, 64, 4), (142, 180, 48, 3))):
        K.outcrop(k, polar(r, d, 0), 24, h, n, one, 230 + i, d)
    hook = k.limb('Hook', L.lean((0, 1, 0), [(.16, -40), (.44, 3), (.50, 0)], [(0, 0), (.20, -3), (.50, 24), (.72, 46), (1, 50)]), L.move([(.16, (0, 0, -240)), (.44, (0, 0, 3)), (.50, (0, 0, 0))], [(.70, (0, 0, -10)), (1, (0, 0, -330))]), at=(-100, 0, 10))
    over = lambda f: mix((-1, 0, .1), (.15, 0, 1), min(1.0, max(0.0, f * 1.9 - .2)))
    K.husk(k, [(-98, 0, 8), (-124, 0, 84), (-116, 0, 162), (-74, 0, 222), (-12, 0, 244), (42, 0, 226), (66, 0, 196)], over, shape((0, 58), (.30, 50), (.60, 32), (.86, 17), (1, 3)), shape((0, 30), (.35, 28), (.8, 13), (1, 3)), {hook: 1.0}, thorn=.42)
    for s in (1, -1):                                           # two smaller ones beside it
        b = fall(k, 'Arm%s' % ('L' if s > 0 else 'R'), (-58, 104 * s, 14), (-s, 0, 0), 150, .34, .52, 56)
        K.blade(k, [(-58, 100 * s, 10), (-60, 134 * s, 58), (-44, 140 * s, 108), (-14, 122 * s, 142), (16, 92 * s, 150)], (-.2, s, .2), shape((0, 30), (.4, 30), (1, 5)), shape((0, 12), (.4, 11), (1, 3)), {b: 1.0}, span=(.18, 1.0))
        p = (14, 94 * s, 148)
        m = k.limb('Lantern%s' % ('L' if s > 0 else 'R'), L.sway((1, 0, 0), 4.5, 3300 + 400 * s, s), at=p, on=b)
        K.chain(k, p, add(p, UP, -26), {m: 1.0}, 7, 1.2)
        cage(k, add(p, UP, -42), 11, {m: 1.0}, 'orb')
        K.cluster(k, (-76, 92 * s, 16), (-.2, .3 * s, 1), 36, 7.5, 4, one, 240 + s)
    p = (62, 0, 200)
    m = k.limb('Lantern', L.sway((0, 1, 0), 3.0, 4700), at=p, on=hook)
    K.chain(k, p, add(p, UP, -34), {m: 1.0}, 10, 1.8)
    c = add(p, UP, -74)
    cage(k, c, 31, {m: 1.0}, None)
    look = k.limb('Gaze', L.lean(UP, None, None, extra={'Stand': [(0, 0), (.18, 0), (.24, 34), (.44, 34), (.50, -30), (.72, -30), (.78, 0), (1, 0)]}, work=[(0, 0), (.1, 20), (.4, 20), (.5, -20), (.9, -20), (1, 0)]),
                  L.size([(.80, 0.0), (.86, 1.2), (.90, 1.0)], [(.05, 1.0), (.14, 0.0)]), at=c, on=m)
    K.eyeball(k, c, 24, {look: 1.0}, 40)
    seen = k.limb('GazeLight', L.pulse(.94, 1.06, 2100), at=c, on=look, face=True)
    k.put('halo', K.pane(c, (0, 1, 0), UP, 58, K.HALO, {seen: 1.0}))
    # what is for sale
    stand = rise(k, 'Goods', 90, .52, .66, .35)
    two = {stand: 1.0}
    for i, (r, d, h) in enumerate(((104, 40, 30), (104, -40, 30), (62, 74, 34), (62, -74, 34))):
        p = add(polar(r, d, 15), (-6, 0, 0))
        K.lathe(k, 'rock', p, [(19, 0, 0), (16, 5, .05), (14, h - 6, .3), (19, h, .4)], two, 6, None, 1, 20, 30)
        K.lathe(k, 'fit', p, [(19, h, .1), (20.5, h + 2.5, .4), (18, h + 4, .8), (0, h + 4, .95)], two, 6, 'bronze', 1, 20, 30)
        goods(k, i, add(p, UP, h + 4), d, two)
    well(k, 160)
    return k


def cage(k, c, r, W, light):
    """a lantern: four thorned ribs between two caps"""
    for i in range(4):
        w = polar(1, 45 + 90 * i)
        K.bar(k, [add(c, UP, r * 1.30), add(add(c, w, r * .72), UP, r * .78), add(add(c, w, r * 1.02), UP, -r * .10), add(add(c, w, r * .62), UP, -r * .86), add(c, UP, -r * 1.30)], lambda f: r * (.05 + .06 * math.sin(math.pi * f)), W, out=w, n=10)
    K.lathe(k, 'fit', c, [(0, r * 1.62, .1), (r * .16, r * 1.42, .3), (r * .42, r * 1.12, .6), (r * .30, r * 1.02, .95)][::-1], W, 8, 'bronze', 1)
    K.dart(k, add(c, UP, -r * 1.16), add(c, UP, -r * 1.95), (0, 1, 0), r * .22, r * .16, W)
    if light:
        K.ball(k, c, r * .55, W, 'glow', 10, 6)
        k.glint(c, r * 1.9, W)


def goods(k, i, p, deg, W):
    a = math.radians(deg)
    X = lambda x, y, z: (p[0] + x * math.cos(a) - y * math.sin(a), p[1] + x * math.sin(a) + y * math.cos(a), p[2] + z)
    if i == 0:                                                  # rolls of hide and cloth
        for j, (y, z) in enumerate(((-6, 5), (6, 5), (0, 14))):
            q = [(5 * math.cos(t), 5 * math.sin(t)) for t in [2 * math.pi * n / 8 for n in range(9)]]
            K.tube(k, 'fit', K.Line([X(-13, y, z), X(13, y, z)]), lambda f: q, lambda f, g: A.uv('hide', (.05 if j % 2 else .55) + .4 * f, K.wave(g)), W, UP, 3)
    elif i == 1:                                                # an open book over its stand
        for s in (1, -1):
            pts = [X(-11, 0, 17), X(11, 0, 9), X(11, 15 * s, 13), X(-11, 15 * s, 21)]
            u = .5 + .48 * s
            k.put('fit', K.flat(pts, [A.uv('scroll', .5, .04), A.uv('scroll', .5, .96), A.uv('scroll', u, .96), A.uv('scroll', u, .04)], W, UP))
            K.bar(k, [X(-12, 15.5 * s, 21), X(12, 15.5 * s, 13)], 1.3, W, n=2)
        K.bar(k, [X(-6, 0, 0), X(0, 0, 12)], 2.4, W, n=2)
        K.bar(k, [X(-12.5, 0, 17), X(12.5, 0, 8)], 1.8, W, n=2)
    elif i == 2:                                                # a shield
        q = [(0, -15), (11, -9), (13, 4), (8, 14), (0, 18), (-8, 14), (-13, 4), (-11, -9)]
        pts = [X(-2 + .32 * z, y, 17 + z) for y, z in q]
        k.put('fit', K.flat(pts, [A.uv('plate', .5 + .036 * y, .52 - .028 * z) for y, z in q], W, sub_(X(1, 0, .3), X(0, 0, 0))))
        k.put('fit', K.flat([add(c, sub_(X(-1, 0, -.3), X(0, 0, 0)), 1.2) for c in pts], [A.uv('plate', .5 + .036 * y, .52 - .028 * z) for y, z in q], W, sub_(X(-1, 0, -.3), X(0, 0, 0))))
        K.bar(k, pts, 1.5, W, closed=True, out=sub_(X(1, 0, 0), X(0, 0, 0)), n=16)
        K.star(k, X(1.2, 0, 18), sub_(X(1, 0, .3), X(0, 0, 0)), UP, 8, W, long_=1.4)
        K.bar(k, [X(-9, 0, 0), X(-4, 0, 20)], 1.6, W, n=2)
    else:                                                       # a crystal in its claw
        K.crystal(k, X(0, 0, 2), X(1, 1, 34), 7.5, W, 77)
        for j in range(3):
            w = polar(1, deg + 60 + 120 * j)
            K.bar(k, [add(p, w, 4), add(add(p, w, 12), UP, 6), add(add(p, w, 9), UP, 16)], lambda f: 2.0 * (1.05 - f), W, out=w, n=5)


def sub_(a, b):
    return K.KB.unit(K.sub(a, b))


# --------------------------------------------------------------------------- where the army comes from
def rift():
    """Abyss Rift: the ground split open, and in the air above the split a tear out of which the lesser void walks"""
    k = Kit('AbyssRift', spots(288, (100, 90, 40), (100, -90, 40), (-95, 40, 60), (180, 0, 0)), (-130, -140, 0, 140, 140, 170),
            ((680, -190, 310), (0, 0, 118), 30), MID, [motes((20, 0, 30), 60, 12, 44), motes((-20, 0, 120), 40, 8, 20, name='Motes2')])
    L = k.life
    base = rise(k, 'Slabs', 118, .02, .20, .78)
    one = {base: 1.0}
    # three slabs that the split has driven apart
    K.terrace(k, [(72, -68), (92, -30), (96, 14), (80, 62), (74, 104), (86, 146), (74, 196), (56, 246)], 0, 14, one, seed=31, c=(28, 92), R=196, mid=(-62, 0), thorns=(-30, 14, 62, 104))
    K.terrace(k, [(56, 114), (74, 164), (88, 214), (76, 256), (82, 298), (98, 346), (92, 30), (70, 70)], 0, 20, one, seed=32, c=(24, -94), R=196, mid=(-62, 0), thorns=(256, 298, 346, 30))
    K.terrace(k, [(70, 0), (80, 58), (72, 100), (70, 150), (74, 205), (74, 258), (82, 304)], 0, 26, one, seed=33, c=(-92, 0), art='rock', thorns=(100, 150, 205, 258))
    for s in (1, -1):
        standard(k, 'Flag%s' % ('L' if s > 0 else 'R'), (72, 128 * s, 13 if s > 0 else 19), 12 * s, 88, 28, 56, trim(k), k.trim_)
    split = k.limb('Split', L.size([(.10, (1, .02, 1)), (.34, (1, 1.12, 1)), (.38, 1.0)], [(.30, 1.0), (.62, (1, .02, 1)), (.66, 0.0)]), at=(30, 0, 3))
    y0 = lambda x: 15 + 15 * math.sin(x * .045 + 1.1) * .5 + max(0, x - 40) * .10
    xs = [-46 + 16.5 * i for i in range(13)]
    rows = [[(x, -y0(x) - (6 if i % 2 else 0) - 6, 3), (x, 0, 3), (x, y0(x + 9) + (0 if i % 2 else 7) + 6, 3)] for i, x in enumerate(xs)]
    k.put('deep', K.flat_strip(rows, [[(p[1] / 110.0, p[0] / 110.0) for p in r] for r in rows], {split: 1.0}, None))
    for s in (1, -1):
        K.ribbon(k, [(x, s * (y0(x) + 4), 7) for x in xs[::2]], 7, {split: 1.0}, 2, out=UP, tile=100, n=12, cross=False)
        for i in range(5):
            x = -18 + 34 * i
            K.cluster(k, (x, s * (y0(x) + 13), 4), (.1, .55 * s, 1), 30 + 9 * ((i * 3) % 4), 6.5, 3, one, 250 + i + 9 * s, .7)
    # crystals burst out of the ground around the tear
    for i, (b, t, r, n) in enumerate((((-46, 54, 8), (-74, 104, 196), 20, 0), ((-46, -54, 8), (-82, -98, 232), 22, 1), ((-22, 82, 6), (-10, 146, 122), 15, 2), ((-20, -84, 8), (-6, -148, 112), 15, 3),
                                      ((-84, 26, 14), (-122, 48, 236), 20, 4), ((-84, -20, 14), (-128, -34, 272), 21, 5), ((-62, 84, 10), (-92, 142, 138), 14, 6), ((-62, -84, 10), (-98, -140, 152), 14, 7))):
        u = K.KB.unit(K.sub(t, b))
        g = k.limb('Crystal%d' % (i + 1), L.move([(.30 + .03 * n, tuple(-c * K.dist(b, t) for c in u)), (.44 + .03 * n, tuple(4 * c for c in u)), (.47 + .03 * n, (0, 0, 0))], [(.34 + .02 * n, (0, 0, 0)), (.78, tuple(-c * K.dist(b, t) * 1.05 for c in u))]), at=b)
        K.crystal(k, add(b, u, -14), t, r, {g: 1.0}, 200 + i)
        for j in range(3):
            w = polar(1, 120 * j + 50 * i)
            K.crystal(k, add(b, w, r * .75), add(add(add(b, u, K.dist(b, t) * (.34 + .13 * ((i + j) % 3))), w, r * 1.35), UP, 2), r * .44, {g: 1.0}, 210 + 5 * i + j)
        K.outcrop(k, (b[0], b[1], 0), r * .95, 34 + 1.2 * r, 4, one, 260 + i, math.degrees(math.atan2(b[1], b[0])), .35)
    # the tear
    c, nn = (-30, 0, 136), (math.cos(math.radians(24)), 0, math.sin(math.radians(24)))
    t = k.limb('Tear', L.size([(.62, (.02, .02, .02)), (.68, (.3, .12, 1.1)), (.78, (1.05, 1.15, 1.03)), (.82, 1.0)], [(.05, 1.0), (.14, (1, .3, 1.15)), (.24, (.1, .02, 1.3)), (.28, 0.0)], work=[(0, 1.0), (.5, (1.0, 1.14, 1.04)), (1, 1.0)]), at=c)
    K.tear(k, c, nn, 112, 50, {t: 1.0}, 3)
    whirl = k.limb('TearWhirl', L.turning(5200, -1, nn), at=c, on=t)
    k.put('halo', K.pane(add(c, nn, 3), (0, 1, 0), K.KB.cross(nn, (0, 1, 0)), 62, K.WHIRL, {whirl: 1.0}))
    ring(k, 'Ring', c, nn, 118, ((16, 74), (106, 164), (196, 254), (286, 344)), .74, stand=.25, work=1, r=5.6, stars=(0, 90, 180, 270), spikes=(32, 45, 58, 122, 135, 148, 212, 225, 238, 302, 315, 328))
    for i, (r, d, z, q) in enumerate(((92, 78, 262, 19), (100, 284, 282, 22), (60, 200, 306, 16))):
        drift(k, 'Shard%d' % (i + 1), add((-20, 0, 0), polar(r, d, z)), q, 13 + i, .80 + .01 * i, 4700 + 430 * i)
    well(k, 170)
    return k


def gate():
    """Void Gate: a round door in a thorned ring, held up by two hands of shale"""
    k = Kit('VoidGate', spots(236, (60, 60, 40), (60, -60, 40), (-60, 30, 60), (120, 0, 0)), (-80, -96, 0, 92, 96, 160),
            ((520, -150, 230), (0, 0, 92), 30), MID, [motes((6, 0, 96), 40, 9, 30)])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .20, .78)
    one = {base: 1.0}
    K.terrace(k, K.poly(6, 96, 0), 0, 13, one, seed=41, thorns=(60, 120, 180, 240, 300), rim=3.0, rough=4)
    K.stairs(k, 112, 82, 0, 13, 30, 3, one)
    K.runner(k, [(114, 1.5), (112, 5.4), (102.2, 5.6), (102, 9.7), (92.2, 9.9), (92, 14.2), (24, 14.2)], 19, one)
    a = math.radians(20)
    nn, c, R = (math.cos(a), 0, math.sin(a)), (-10, 0, 100), 66
    up = (-math.sin(a), 0, math.cos(a))
    P = lambda deg, r, x=0.0: add(add(add(c, (0, 1, 0), r * math.cos(math.radians(deg))), up, r * math.sin(math.radians(deg))), nn, x)
    b = k.limb('Ring', L.move([(.20, (0, 0, -190)), (.46, (0, 0, 4)), (.52, (0, 0, 0))], [(.40, (0, 0, 0)), (.50, (0, 0, -8)), (1, (0, 0, -240))]), L.lean((0, 1, 0), None, [(.22, 0), (.50, -14), (.70, -30), (1, -32)]), at=(-10, 0, 14))
    two = {b: 1.0}
    K.bar(k, [P(15 * i, R) for i in range(24)], 7.2, two, out=lambda f: K.sub(P(360 * f, 1), c), n=32, closed=True, wide=1.5)
    K.bar(k, [P(15 * i, R - 11, -2) for i in range(24)], 3.2, two, out=lambda f: K.sub(P(360 * f, 1), c), n=28, closed=True, wide=1.6)
    for i in range(12):
        d = 30 * i + 15
        long_ = 22 if i % 3 != 1 else 32
        K.dart(k, P(d, R + 5), P(d, R + long_), K.sub(P(d + 2, R), P(d, R)), 7.5, 4.5, two)
    for d in (0, 90, 180, 270):
        K.star(k, P(d, R + 2, 5), nn, K.sub(P(d, 1), c), 19, two, long_=1.35, thick=.34)
    door = k.limb('Door', L.size([(.70, 0.0), (.80, 1.1), (.84, 1.0)], [(.04, 1.0), (.10, 1.1), (.22, 0.0)], work=[(0, 1.0), (.5, 1.05), (1, 1.0)]), at=c, on=b)
    for q in (1, -1):
        K.disc(k, 'deep', add(c, nn, -1.0 if q > 0 else -4), R - 9, {door: 1.0}, 24, 100.0, tuple(q * x for x in nn), up)
    w1 = k.limb('DoorWhirl', L.turning(4600, -1, nn), at=c, on=door)
    k.put('halo', K.pane(add(c, nn, 2), (0, 1, 0), up, R * 1.02, K.WHIRL, {w1: 1.0}))
    w2 = k.limb('DoorWhirl2', L.turning(7900, -1, nn), at=c, on=door)
    k.put('halo', K.pane(add(c, nn, 4), (0, 1, 0), up, R * .62, K.WHIRL, {w2: 1.0}))
    for s in (1, -1):
        h = fall(k, 'Hand%s' % ('L' if s > 0 else 'R'), (-24, 40 * s, 10), (-s, 0, 0), 190, .26, .46, 60)
        K.husk(k, [(-22, 26 * s, 8), (-26, 74 * s, 34), (-36, 95 * s, 92), (-48, 82 * s, 152), (-56, 50 * s, 194)], (-.35, s, -.1), shape((0, 34), (.35, 31), (.72, 18), (1, 3)), shape((0, 18), (.4, 16), (1, 3)), {h: 1.0}, thorn=.48, span=(.12, 1.0))
        K.cluster(k, (8, 70 * s, 12), (.2, .4 * s, 1), 34, 7, 4, one, 280 + s)
        K.outcrop(k, (-40, 70 * s, 0), 18, 42, 4, one, 285 + s, 90 * s + 40 * s)
        K.lamp(k, (62, 54 * s, 13), trim(k), 30, None, 6.5)
    for i, (r, d, z, q) in enumerate(((82, 64, 206, 14), (92, 290, 222, 17), (40, 180, 240, 12))):
        drift(k, 'Shard%d' % (i + 1), add((-20, 0, 0), polar(r, d, z)), q, 23 + i, .78 + .01 * i, 4700 + 430 * i)
    well(k, 116)
    return k


def bastion():
    """Bastion of Lament: a forge of the void; a great runed blade hangs in chains over the basin that tempers it"""
    k = Kit('BastionOfLament', spots(330, (110, 90, 40), (110, -90, 40), (-100, 40, 70), (185, 0, 0)), (-140, -140, 0, 145, 140, 200),
            ((760, -210, 340), (0, 0, 136), 30), MID, [motes((0, 0, 40), 40, 14, 60, 3.0)])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .18, .80)
    one = {base: 1.0}
    K.terrace(k, [(166, 24), (150, 62), (150, 118), (166, 156), (166, 204), (150, 242), (150, 298), (166, 336)], 0, 16, one, seed=51, thorns=(62, 90, 118, 156, 204, 242, 270, 298))
    K.stairs(k, 172, 142, 0, 16, 40, 3, one)
    K.runner(k, [(174, 1.5), (172, 6.3), (162.2, 6.5), (162, 11.6), (152.2, 11.8), (152, 17.2), (64, 17.2)], 22, one)
    # the furnace in the back
    back = rise(k, 'Furnace', 170, .20, .40, .45)
    two = {back: 1.0}
    K.husk(k, [(-104, 40, 12), (-116, 52, 70), (-118, 44, 128), (-112, 22, 168)], (-.4, 1, .1), shape((0, 40), (.4, 38), (1, 4)), shape((0, 26), (.4, 24), (1, 4)), two, thorn=.34, span=(.05, 1.0))
    K.husk(k, [(-104, -40, 12), (-116, -52, 70), (-118, -44, 134), (-112, -20, 182)], (-.4, -1, .1), shape((0, 40), (.4, 38), (1, 4)), shape((0, 26), (.4, 24), (1, 4)), two, thorn=.34, span=(.05, 1.0))
    K.arch(k, (-88, 0, 16), 0, 36, 96, two, 5.6, orbs=5, depth=10)
    # the basin
    pot = rise(k, 'Basin', 60, .34, .46, .60)
    three = {pot: 1.0}
    K.lathe(k, 'rock', (6, 0, 16), [(60, 0, 0), (52, 6, .06), (46, 16, .18), (56, 28, .32)], three, 8, None, 3, 20, 22.5)
    K.lathe(k, 'fit', (6, 0, 16), [(56, 28, .05), (60, 32, .45), (55, 35.5, .72), (46, 32, .96)], three, 8, 'bronze', 2, 24, 22.5)
    K.disc(k, 'deep', (6, 0, 46), 52, three, 8, 90.0)
    turn = k.limb('BasinWhirl', L.turning(4300, -1), at=(6, 0, 48), on=pot)
    k.put('halo', K.pane((6, 0, 48), (0, 1, 0), (-1, 0, 0), 60, K.WHIRL, {turn: 1.0}))
    for i in range(8):
        K.dart(k, add((6, 0, 48), polar(56, 45 * i)), add((6, 0, 60), polar(68, 45 * i)), polar(1, 45 * i + 90), 5, 3, three)
    # the blade and its chains
    top = (-56, 0, 268)
    blade = k.limb('Blade', L.hover(3.0, 5300), at=(6, 0, 150),
                   on=k.limb('BladeHang', L.move([(.48, (0, 0, -330)), (.62, (0, 0, 8)), (.68, (0, 0, 0))], [(.16, (0, 0, 0)), (.26, (0, 0, -22)), (.46, (0, 0, -22)), (1, (0, 0, -330))], work=[(0, (0, 0, 0)), (.30, (0, 0, 14)), (.42, (0, 0, -10)), (.60, (0, 0, -10)), (1, (0, 0, 0))]), at=(6, 0, 150)))
    K.sword(k, (28, 0, 66), top, (0, 1, 0), 38, 11, {blade: 1.0}, grip=.19, guard=1.9)
    light = k.limb('Forge', L.size([(.66, (.2, .2, 0)), (.74, 1.0)], [(.05, 1.0), (.15, 0.0)], work=[(0, 1.0), (.42, (1.7, 1.7, 1)), (1, 1.0)]), at=(6, 0, 46))
    K.stream(k, (6, 0), 46, 150, 40, 16, {light: 1.0}, 0, 120, 12, mat='mist')
    K.stream(k, (28, 0), 46, 84, 20, 4, {light: 1.0}, 1, 70, 10)
    for i, (d, s) in enumerate(((52, 1), (128, 1), (232, -1), (308, -1))):
        b = fall(k, 'Claw%d' % (i + 1), polar(132, d, 14), (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0), 220, .24 + .03 * i, .44 + .03 * i, -54)
        q = [(130, d, 8), (148, d, 68), (136, d, 134), (108, d, 190), (74, d, 224)]
        K.blade(k, [polar(*p) for p in q], polar(1, d, .10), shape((0, 38), (.4, 38), (1, 7)), shape((0, 16), (.4, 14), (1, 3)), {b: 1.0}, span=(.05, 1.0))
        c = k.limb('Chain%d' % (i + 1), L.size([(.66, 0.0), (.70, 1.0)], [(.14, 1.0), (.18, 0.0)]), at=polar(78, d, 220), on=b)
        K.chain(k, polar(80, d, 218), (-40, 40 * s, 226), {c: 1.0}, 11, 1.9, 9)
        K.cluster(k, polar(112, d, 16), add(UP, polar(1, d), -.3), 36, 7.5, 4, one, 300 + i)
    # finished work on both sides
    for s in (1, -1):
        for i in range(3):
            p = (92 - 30 * i, (104 + 7 * i) * s, 13)
            K.sword(k, p, add(p, (-5 + 3 * i, (6 - 4 * i) * s, 62 + 5 * i)), (1, .5 * s, 0), 7.5, 2.4, one, grip=.26)
        K.lamp(k, (126, 58 * s, 16), trim(k), 40, None, 8)
    well(k, 175)
    return k


def prison():
    """Prison of the Tortured: a cage of thorned ribs, and a soul of light chained in it"""
    k = Kit('PrisonOfTheTortured', spots(352, (110, 90, 40), (110, -90, 40), (-100, 40, 70), (185, 0, 0)), (-125, -125, 0, 135, 125, 240),
            ((800, -220, 360), (0, 0, 146), 30), MID, [motes((0, 0, 100), 50, 10, 24)])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .18, .80)
    one = {base: 1.0}
    K.terrace(k, K.poly(10, 152, 18), 0, 16, one, seed=61, thorns=[36 * i for i in range(1, 10)])
    K.terrace(k, K.poly(10, 112, 18), 16, 32, one, seed=62)
    K.stairs(k, 162, 134, 0, 16, 34, 3, one)
    K.stairs(k, 124, 100, 16, 32, 27, 3, one, foot=False)
    K.runner(k, [(164, 1.5), (162, 6.3), (153, 6.5), (152.7, 11.6), (143.7, 11.8), (143.4, 17.2), (125, 17.2), (124, 22.5), (116.3, 22.7), (116, 27.8), (108.3, 28), (108, 33.2), (98, 33.2)], 20, one)
    for i, d in enumerate((40, 80, 120, 160, 200, 240, 280, 320)):
        b = fall(k, 'Rib%d' % (i + 1), polar(92, d, 28), (math.sin(math.radians(d)), -math.cos(math.radians(d)), 0), 250, .20 + .025 * i, .40 + .025 * i, 48 if i % 2 else -50)
        q = [(92, d, 22), (113, d, 84), (107, d, 152), (74, d, 212), (26, d, 252)]
        K.blade(k, [polar(*p) for p in q], polar(1, d, .10), shape((0, 27), (.4, 24), (1, 9)), shape((0, 12), (.4, 10), (1, 4)), {b: 1.0}, thorn=.70, span=(.05, 1.0), first=i % 2, every=2)
        if i % 2 == 0:
            c = k.limb('Chain%d' % (i // 2 + 1), L.size([(.72, 0.0), (.76, 1.0)], [(.12, 1.0), (.16, 0.0)]), at=polar(98, d, 160), on=b)
            K.chain(k, polar(98, d, 160), polar(22, d, 142 - 8 * (i % 4)), {c: 1.0}, 10, 1.7, 7)
        K.cluster(k, polar(118, d + 20, 17), add(UP, polar(1, d), .3), 26, 6, 3, one, 320 + i)
    hoop = k.limb('Hoops', L.size([(.42, 0.0), (.50, 1.05), (.54, 1.0)], None), L.move(None, [(.20, (0, 0, 0)), (.52, (0, 0, -120)), (1, (0, 0, -330))]), at=(0, 0, 100))
    for z, r, q in ((88, 109, 4.6), (164, 98, 4.2), (222, 60, 3.6)):
        K.bar(k, [polar(r, 15 * i, z) for i in range(24)], q, {hoop: 1.0}, out=lambda f: polar(1, 360 * f), n=32, closed=True, wide=1.5)
        for i in range(8):
            K.star(k, polar(r + 6, 40 + 40 * i, z), polar(1, 40 + 40 * i), UP, 9.5 if r > 80 else 7, {hoop: 1.0}, long_=1.4, thick=.4) if i < 8 and (r > 80 or i % 2) else None
    door = rise(k, 'Door', 130, .46, .58, .30)
    K.arch(k, (112, 0, 32), 0, 27, 82, {door: 1.0}, 5.0, orbs=5, depth=8)
    top = k.limb('Crown', L.move([(.54, (0, 0, -330)), (.68, (0, 0, 6)), (.72, (0, 0, 0))], [(.20, (0, 0, 0)), (.54, (0, 0, -238)), (1, (0, 0, -330))]), at=(0, 0, 250))
    K.lathe(k, 'fit', (0, 0, 240), [(20, -4, .05), (34, 6, .4), (27, 15, .7), (12, 20, .93), (.4, 20.5, .98)], {top: 1.0}, 10, 'bronze', 2)
    for i in range(5):
        d = 72 * i
        K.bar(k, [polar(26, d, 250), polar(37, d + 6, 274), polar(30, d + 14, 300), polar(12, d + 22, 320)], lambda f: 5.2 * (1.05 - f), {top: 1.0}, out=polar(1, d), n=9)
    eye(k, 'Eye', (0, 0, 288), 11.5, .84, on=top, arms=2.6, hang=1.4)
    # the soul
    c = (0, 0, 134)
    soul = k.limb('Soul', L.hover(5.0, 4400), L.size([(.74, 0.0), (.82, 1.2), (.86, 1.0)], [(0, 1.0), (.10, 1.3), (.22, 0.0)], work=[(0, 1.0), (.25, 1.10), (.5, .92), (.75, 1.10), (1, 1.0)]), at=c)
    body = k.limb('SoulBody', L.turning(9100, 1), at=c, on=soul)
    four = {body: 1.0}
    K.crystal(k, add(c, UP, -4), add(c, UP, 58), 13, four, 401, 6, .9, 'soul')
    K.crystal(k, add(c, UP, 4), add(c, UP, -52), 13, four, 402, 6, .9, 'soul')
    for i in range(6):
        w = polar(1, 60 * i + 30)
        K.crystal(k, add(add(c, w, 15), UP, 6 if i % 2 else -4), add(add(c, w, 40), UP, 30 if i % 2 else -26), 7.0, four, 410 + i, 5, .72, 'soul')
        K.crystal(k, add(add(c, w, 15), UP, 6 if i % 2 else -4), add(add(c, w, 7), UP, -6 if i % 2 else 8), 6.8, four, 420 + i, 5, .72, 'soul')
    seen = k.limb('SoulLight', L.pulse(.88, 1.08, 2300), at=c, on=soul, face=True)
    k.put('glint', K.pane(c, (0, 1, 0), UP, 74, A.uv('orb', 0, 0) + A.uv('orb', 1, 1), {seen: 1.0}))
    light = k.limb('Light', L.size([(.76, (.2, .2, 0)), (.84, 1.0)], [(.05, 1.0), (.15, 0.0)]), at=(0, 0, 32))
    K.stream(k, (0, 0), 33, 236, 40, 16, {light: 1.0}, 3, 170, 14, mat='mist')
    for s in (1, -1):
        K.lamp(k, (122, 62 * s, 16), trim(k), 42, None, 8)
        m = k.limb('Banner%s' % ('L' if s > 0 else 'R'), L.sway((0, 1, 0), 2.4, 4100 + 300 * s, s), at=(108, 52 * s, 128), on=door)
        K.bar(k, [(98, 50 * s, 20), (104, 52 * s, 80), (104, 52 * s, 136)], lambda f: 4.2 - 1.6 * f, {door: 1.0}, out=(0, s, 0), n=6)
        K.dart(k, (104, 52 * s, 134), (104, 52 * s, 158), (0, 1, 0), 6.5, 3.4, {door: 1.0})
        K.banner(k, (108, 52 * s, 126), 12 * s, 30, 66, {door: 1.0}, {m: 1.0}, seed=s)
    well(k, 165)
    return k


def dshrine():
    """Dark Shrine: a pit of beasts under the ribs of one that was greater; something in it still moves"""
    k = Kit('DarkShrine', spots(236, (110, 100, 40), (110, -100, 40), (-95, 50, 70), (185, 0, 0)), (-120, -165, 0, 140, 165, 150),
            ((720, -210, 330), (0, 0, 92), 30), MID, [motes((-10, 0, 20), 80, 12, 40)])
    L = k.life
    base = rise(k, 'Pit', 118, .02, .20, .78)
    one = {base: 1.0}
    E = lambda d, x, y, z: (-10 + x * math.cos(math.radians(d)), y * math.sin(math.radians(d)), z)
    n = 40
    high = lambda d: 44 + 26 * (.5 - .5 * math.cos(math.radians(d)))
    rnd = __import__('random').Random(9)
    jut = [rnd.uniform(0, 7) for _ in range(n)]
    rows, uvs, way = [], [], [0.0]
    for i in range(n + 1):
        way.append(way[-1] + 21.0)
    for x, y, z, v in ((124, 172, -6, 0.0), (120, 167, .5, .2), (112, 158, 1.0, .42), (96, 140, 1.0, .56), (92, 134, .35, .74), (90, 131, 0.0, .95)):
        rows.append([E(9.0 * i, x + (jut[i % n] if v < .4 else 0), y + (jut[i % n] if v < .4 else 0), z if z < 0 else z * high(9.0 * i) + (4 if z == 0 else 0)) for i in range(n + 1)])
        uvs.append([(way[i] / 118.0, v) for i in range(n + 1)])
    k.put('rock', K.outward(K.loft(rows, uvs, one, 24)))
    for x, y, r, w in ((113, 159, 4.0, 1.5), (95, 139, 3.0, 1.4)):
        K.bar(k, [E(10 * i, x, y, high(10 * i) + 2) for i in range(36)], r, one, out=lambda f: polar(1, 360 * f), n=44, closed=True, wide=w)
    pts = [E(12 * i, 92, 134, 5) for i in range(30)]
    k.put('deep', K.flat([(-10, 0, 5)] + pts + [pts[0]], [(p[1] / 120.0, p[0] / 120.0) for p in [(-10, 0, 5)] + pts + [pts[0]]], one, UP))
    turn = k.limb('PitWhirl', L.turning(8300, -1), at=(-10, 0, 8), on=base)
    k.put('halo', K.pane((-10, 0, 8), (0, 1, 0), (-1, 0, 0), 118, K.WHIRL, {turn: 1.0}))
    # the ribs, from both sides over the pit
    for j, s in enumerate((1, -1)):
        for i, (d, h, r) in enumerate(((42, 104, 8.5), (68, 138, 10.5), (94, 152, 11.5), (120, 146, 11), (146, 122, 9.5))):
            p = E(d * s, 104, 149, high(d) - 8)
            b = fall(k, 'Rib%d%s' % (i + 1, 'L' if s > 0 else 'R'), p, (-s, 0, 0), h + 40, .24 + .03 * i, .46 + .03 * i, 46 if i % 2 else -46)
            q = [p, E(d * s, 124, 174, high(d) + h * .34), E(d * s, 116, 158, high(d) + h * .72), E(d * s, 86, 112, high(d) + h * .98), E(d * s, 58, 62, high(d) + h * 1.02)]
            K.horn(k, q, lambda f, r=r: r * (1.0 - .90 * f ** 1.4), {b: 1.0}, 14, 8, out=(0, s, .2), flat_=.78)
            K.lathe(k, 'fit', add(p, (0, 0, 7)), [(r * 1.35, 0, .1), (r * 1.5, 4, .5), (r * 1.25, 8, .93), (r * .6, 9, .98)], {b: 1.0}, 8, 'bronze', 1)
    # crests of shale in the back
    for i, (d, h) in enumerate(((180, 150), (157, 124), (203, 128))):
        p = E(d, 108, 154, 50)
        b = fall(k, 'Crest%d' % (i + 1), p, (0, 1, 0), h, .40 + .03 * i, .56 + .03 * i, -40)
        o = polar(1, d)
        K.blade(k, [p, add(add(p, o, 22), UP, h * .36), add(add(p, o, 20), UP, h * .72), add(add(p, o, -8), UP, h)], add(o, UP, .1), shape((0, 34), (.4, 34), (1, 4)), shape((0, 14), (.4, 12), (1, 3)), {b: 1.0}, span=(.10, 1.0))
    # the gate of the beasts
    door = rise(k, 'Gate', 130, .44, .60, .30)
    two = {door: 1.0}
    for s in (1, -1):
        K.husk(k, [(104, 58 * s, 0), (112, 72 * s, 48), (108, 70 * s, 96), (98, 54 * s, 140)], (.25, s, 0), shape((0, 32), (.4, 30), (1, 4)), shape((0, 24), (.4, 20), (1, 3)), two, thorn=.36, span=(.06, 1.0), one=0)
        m = k.limb('Banner%s' % ('L' if s > 0 else 'R'), L.sway((0, 1, 0), 2.4, 4100 + 300 * s, s), at=(136, 80 * s, 88), on=door)
        K.banner(k, (132, 82 * s, 88), 20 * s, 34, 70, two, {m: 1.0}, seed=s)
        K.lamp(k, (146, 54 * s, 0), trim(k), 38, None, 7.5)
    K.arch(k, (118, 0, 0), 0, 42, 98, two, 6.4, orbs=5, depth=10, thorns=4)
    K.terrace(k, [(52, 25), (70, 90), (70, 270), (52, 335)], 0, 9, one, seed=83, c=(128, 0), rim=2.4, band=False, art='rock')
    K.runner(k, [(180, 1.2), (176, 10.2), (122, 10.2)], 24, one)
    # what lives there
    for i, (x, y, h, d) in enumerate(((-34, 44, 96, 60), (-52, -36, 112, 250), (12, -66, 74, 300))):
        r0 = k.limb('Arm%d' % (i + 1), L.move([(.80, (0, 0, -130)), (.90, (0, 0, 4)), (.93, (0, 0, 0))], [(.06, (0, 0, 0)), (.26, (0, 0, -130))]), L.sway((math.cos(d), math.sin(d), 0), 9, 3700 + 500 * i, i * 1.7), at=(x, y, 6))
        r1 = k.limb('Arm%dTip' % (i + 1), L.sway((math.cos(d + 1), math.sin(d + 1), .3), 17, 2900 + 400 * i, i * 1.1), at=(x + 6, y, h * .45), on=r0)
        o = polar(1, d)
        ln = K.Line([(x, y, 2), add((x, y, h * .35), o, 10), add((x, y, h * .70), o, -4), add((x, y, h), o, 16), add((x, y, h * 1.02), o, 34)])
        q = [(math.cos(2 * math.pi * j / 8), math.sin(2 * math.pi * j / 8)) for j in range(9)]
        rad = lambda f: 10.5 * (1 - f) ** .8 + .5
        rows, uvs, W = [], [], []
        for j in range(19):
            f = j / 18.0
            fr = ln.frame(f, o)
            rows.append([K.spot(fr, a * rad(f), c * rad(f)) for a, c in q])
            uvs.append([A.uv('shell', f, .2 + .75 * K.wave(g / 8.0)) for g in range(9)])
        g = K.loft(rows, uvs, {r0: 1.0}, 60)
        g.W = [{r0: 1.0} if p[2] < h * .30 else {r1: 1.0} if p[2] > h * .60 else {r0: 1 - (p[2] / h - .30) / .30, r1: (p[2] / h - .30) / .30} for p in g.P]
        k.put('fit', K.outward(g))
    eye(k, 'Eye', (-58, 0, 60), 13, .86, arms=3.0, hang=3)
    well(k, 180)
    return k


def spire():
    """Shatter Spire: a slender tower whose top was torn off and never fell; dragons rest on its hooks"""
    k = Kit('ShatterSpire', spots(560, (100, 90, 40), (100, -90, 40), (-90, 40, 80), (180, 0, 0)), (-120, -120, 0, 130, 120, 380),
            ((1120, -300, 470), (0, 0, 240), 30), BIG, [motes((-4, 0, 60), 44, 9, 50), motes((-14, 0, 360), 26, 9, 20, name='Motes2')])
    L = k.life
    base = rise(k, 'Terrace', 118, .02, .16, .80)
    one = {base: 1.0}
    K.terrace(k, K.poly(10, 158, 0, 116), 0, 16, one, seed=71, thorns=(36, 72, 108, 144, 180, 216, 252, 288, 324), R=150)
    K.terrace(k, K.poly(5, 92, 36), 16, 34, one, seed=72, R=96)
    K.stairs(k, 172, 128, 0, 16, 32, 4, one)
    K.stairs(k, 96, 70, 16, 34, 25, 3, one, foot=False)
    K.runner(k, [(174, 1.5), (172, 5.4), (161.2, 5.6), (161, 9.4), (150.2, 9.6), (150, 13.4), (139.2, 13.6), (139, 17.2), (97, 17.2), (96, 23.2), (87.6, 23.4), (87.3, 29.2), (79, 29.4), (78.7, 35.2), (40, 35.2)], 19, one)
    for i, (d, h) in enumerate(((54, 44), (126, 58), (198, 66), (270, 50), (306, 42))):
        K.outcrop(k, polar(112, d, 0), 18, h, 3, one, 330 + i, d)
        K.cluster(k, polar(96, d + 14, 16), add(UP, polar(1, d), .3), 32, 7, 4, one, 340 + i)
    # the standing half of the tower
    for s in (1, -1):
        b = fall(k, 'Tower%s' % ('L' if s > 0 else 'R'), (-6, 18 * s, 28), (-s, .15, 0), 350, .14 if s > 0 else .17, .46 if s > 0 else .49, 70)
        q = 1.0 if s > 0 else .88
        pts = [(-6, 20 * s, 22), (-6, 33 * s, 104 * q), (-12, 38 * s, 190 * q), (-20, 33 * s, 276 * q), (-24, 22 * s, 344 * q), (-20, 14 * s, 384 * q)]
        K.husk(k, pts, (-.05, s, .02), shape((0, 58), (.16, 46), (.55, 36), (.84, 24), (1, 3)), shape((0, 44), (.16, 34), (.55, 27), (.84, 17), (1, 3)), {b: 1.0}, thorn=.46)
        hook = [((4, 58 * s, 150 * q), (18, 104 * s, 146 * q), (20, 140 * s, 172 * q), (8, 146 * s, 212 * q)), ((-14, -4, 0),) * 4][0]
        K.blade(k, hook, (0, s * .3, -1), shape((0, 27), (.5, 23), (1, 4)), shape((0, 11), (.5, 9), (1, 3)), {b: 1.0}, span=(.25, 1.0))
        p = add(hook[2], (0, -6 * s, -12))
        m = k.limb('Lantern%s' % ('L' if s > 0 else 'R'), L.sway((1, 0, 0), 4.5, 3300 + 400 * s, s), at=p, on=b)
        K.chain(k, p, add(p, UP, -24), {m: 1.0}, 7, 1.2)
        cage(k, add(p, UP, -40), 11, {m: 1.0}, 'orb')
        hook = ((-20, 40 * s, 262 * q), (-30, 78 * s, 256 * q), (-34, 104 * s, 278 * q), (-26, 108 * s, 312 * q))
        K.blade(k, hook, (0, s * .3, -1), shape((0, 21), (.5, 18), (1, 4)), shape((0, 9), (.5, 7), (1, 3)), {b: 1.0}, span=(.35, 1.0))
    gate_ = rise(k, 'Gate', 120, .44, .58, .30)
    K.arch(k, (42, 0, 34), 0, 24, 78, {gate_: 1.0}, 4.6, orbs=5)
    # the core, bared where the tower broke
    core = k.limb('Core', L.size([(.50, (.1, .1, 0)), (.62, 1.0)], [(.10, 1.0), (.30, 0.0)]), at=(-14, 0, 40))
    K.crystal(k, (-16, 0, 210), (-22, 0, 452), 19, {core: 1.0}, 501)
    for i in range(5):
        w = polar(1, 72 * i + 20)
        K.crystal(k, add((-18, 0, 262), w, 9), add((-22, 0, 330 + 22 * (i % 3)), w, 30), 8, {core: 1.0}, 510 + i)
    light = k.limb('Crack', L.size([(.56, (.1, .1, 0)), (.68, 1.0)], [(.05, 1.0), (.16, 0.0)], work=[(0, 1.0), (.5, (1.5, 1.5, 1)), (1, 1.0)]), at=(-14, 0, 36))
    K.ribbon(k, [(-4, 0, 36), (-6, 0, 140), (-14, 0, 250), (-20, 0, 350)], shape((0, 12), (.45, 18), (1, 8)), {light: 1.0}, 0, tile=150)
    K.stream(k, (-22, 0), 330, 520, 26, 12, {light: 1.0}, 2, 150, 10)
    # the torn off top, in three pieces that hang in the air
    for i, (z, h, s, a) in enumerate(((408, 100, 1, 0), (420, 112, -1, 0))):
        c = (-24, 18 * s, z + 30)
        b = k.limb('Top%s' % ('L' if s > 0 else 'R'), L.hover(5.0, 5100 + 600 * i, i * 2.0), at=c,
                   on=k.limb('Top%sFall' % ('L' if s > 0 else 'R'), L.move([(.58, (0, 0, -520)), (.74, (0, 0, 10)), (.80, (0, 0, 0))], [(.12, (0, 0, 0)), (.42, (0, 50 * s, -z + 10)), (.70, (0, 50 * s, -z + 10)), (1, (0, 50 * s, -z - 120))]), L.lean((-s, 0, 0), [(.58, 20), (.80, 0)], [(.12, 0), (.42, 74), (1, 78)]), at=c))
        K.husk(k, [(-22, 24 * s, z), (-24, 32 * s, z + h * .30), (-28, 24 * s, z + h * .68), (-30, 7 * s, z + h)], (-.05, s, .05), shape((0, 6), (.14, 30), (.45, 27), (1, 3)), shape((0, 5), (.14, 21), (.45, 18), (1, 3)), {b: 1.0}, thorn=.50, span=(.45, 1.0))
    glow = k.limb('CoreLight', L.pulse(.85, 1.1, 2600), at=(-46, 0, 318), on=core, face=True)
    k.put('glint', K.pane((-46, 0, 318), (0, 1, 0), UP, 104, A.uv('orb', 0, 0) + A.uv('orb', 1, 1), {glow: 1.0}))
    ring(k, 'Ring', (-22, 0, 392), (.12, 0, 1), 74, ((14, 76), (104, 166), (194, 256), (284, 346)), .72, r=4.6, stars=(0, 90, 180, 270), spikes=(30, 60, 120, 150, 210, 240, 300, 330))
    for i, (r, d, z, q) in enumerate(((74, 50, 440, 20), (88, 172, 466, 24), (78, 288, 430, 17), (66, 112, 512, 15), (60, 330, 500, 13), (98, 236, 372, 18))):
        drift(k, 'Shard%d' % (i + 1), add((-22, 0, 0), polar(r, d, z)), q, 33 + i, .78 + .01 * i, 4700 + 430 * i)
    well(k, 170)
    return k


MAKERS = {'hall1': hall1, 'hall2': hall2, 'hall3': hall3, 'siphon': siphon, 'bunker': bunker, 'tower': tower, 'altar': altar, 'rift': rift, 'gate': gate,
          'bastion': bastion, 'prison': prison, 'dshrine': dshrine, 'spire': spire, 'shop': shop}


def building(key, info=None):
    """the model of one building"""
    return MAKERS[key]().finish(info)
