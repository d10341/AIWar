"""The buildings of the Naga race, each with a shape of its own, made of the parts in ng_kit.py.

The style is that of the Naga of the game (sea-worn stone, serpents, pearls, bronze and corals) and of Nazjatar and the
Eternal Palace of the later stories: roofs of shells between curling horns, scallops, nautilus shells, windows as warm as
fire, the eye of the queen. building(key) -> model, the pictures come from ng_art.py."""
import math
import random

import forge as F
import kitbash as KB
import ng_art as A
import ng_kit as N
import vd_kit as K
from ng_kit import (H, HL, Kit, UP, Line, add, arc, at, box, circle, inner, mix, place, polar, shape, sub, way)

part, leaves, glow, flag, spots = HL.part, HL.leaves, HL.glow, HL.flag, HL.spots
LARGE, MIDDLE, SMALL = HL.LARGE, HL.MIDDLE, HL.SMALL
BUBBLE = 'Textures\\Bubble.blp'
WHITE = ((1.0, 1.0, 1.0),) * 3
HL.GLOW['aqua'] = ('Textures\\Blue_Glow2.blp', ((.45, .95, .90), (.75, 1.0, .95), (.20, .55, .60)))
HL.GLOW['pearl'] = ('Textures\\Blue_Glow2.blp', ((.85, .80, 1.0), (1.0, .95, 1.0), (.55, .60, .90)))


# --------------------------------------------------------------------------- what comes again
def motes(name, c, wide, rate, colour='aqua', rise=22.0, life=3.2, size=(2.5, 6.0, 1.6), **kw):
    return HL.motes(name, c, wide, rate, colour, rise, life, size, **kw)


def bubbles(name, c, wide, rate, rise=34.0, life=2.2, size=(1.0, 3.6, 4.6), **kw):
    """bubbles that rise out of the water"""
    return dict(dict(name=name, picture=BUBBLE, at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=10.0, colours=WHITE, alpha=(90, 235, 0), flags=0x8000), **kw)


def steam(name, c, wide, rate, rise=60.0, life=2.0, size=(6.0, 18.0, 34.0), alpha=(0, 120, 0), **kw):
    """white steam"""
    return dict(dict(name=name, picture='Textures\\Dust5A.blp', at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=12.0, colours=((.86, .96, .96), (.92, 1.0, 1.0), (.75, .88, .90)), alpha=alpha, flags=0x8000), **kw)


def water(k, name, c, r, W0=None, n=28, t0=.16, t1=.26, on=0, scale=70.0, path=None, rest=.30):
    """a sheet of water that wells up at t0 of the birth and runs away at the end; returns the weight of its bone"""
    q = k.limb(name, k.life.size([(t0 - .005, 0.0), (t0, (.2, .2, 1)), (t1, 1.0)] if t0 > 0 else None, [(rest, 1.0), (rest + .16, (.1, .1, 1)), (rest + .17, 0.0)]), at=c, on=on)
    H.pool(k, c, r, {q: 1.0}, n, 'water', scale, path)
    return {q: 1.0}


def whirl(k, name, c, r, on=0, t0=.86, still=1.0, work=1.16, ms=16000, way_=-1):
    """the great whirl in a pool that turns"""
    a = k.limb(name, k.life.size([(t0, 0.0), (t0 + .10, 1.0)] if t0 >= 0 else None, [(0, 1.0), (.18, 0.0)], work=[(0, still), (.5, work), (1, still)]), at=c, on=on)
    b = k.limb(name + 'Turn', k.life.turning(ms, way_), at=c, on=a)
    H.runes(k, c, r, {b: 1.0})


def geyser(k, name, c, h, r, on=0, t0=.88, work=True):
    """a column of water that leaps up; work: only while the building works"""
    b = k.limb(name, k.life.size([(t0, 0.0), (t0 + .03, (1, 1, 1.2)), (t0 + .06, 1.0)] if not work else [(0, 0.0)], [(0, 0.0)] if work else [(0, 1.0), (.12, 0.0)], rest=0.0 if work else 1.0,
                                     work=[(0, (.7, .7, .1)), (.12, (1, 1, 1.0)), (.5, (1.1, 1.1, 1.12)), (.88, (1, 1, 1.0)), (1, (.7, .7, .1))] if work else [(0, 1.0), (.5, (1.1, 1.1, 1.2)), (1, 1.0)]), at=c, on=on)
    W = {b: 1.0}
    for i in range(3):
        a = 120 * i
        H.falls(k, [add(add(c, polar(1, a), r * .30), UP, 0), add(add(c, polar(1, a), r * .34), UP, h * .5), add(add(c, polar(1, a), r * .55), UP, h * .92), add(add(c, polar(1, a), r * 1.1), UP, h), add(add(c, polar(1, a), r * 1.6), UP, h * .82)][::-1], lambda f: r * (1.1 - .5 * f), W, polar(1, a, .2), 7)
    return b


def lamp(k, name, c, h, W, t0=.86, r=4.2, on=None, lean=0.0, deg=0.0, region='pearl'):
    """a horn of coral that bends over and carries a pearl"""
    X = at(c, deg)
    on = on if on is not None else next(iter(W))
    N.horn(k, [X(0, 0, -3), X(-h * .06, 0, h * .35), X(-h * .02, 0, h * .72), X(h * .12, 0, h * .96), X(h * .26, 0, h * 1.0), X(h * .32, 0, h * .90)], shape((0, h * .075), (.3, h * .05), (.7, h * .035), (1, h * .008)), W, 12, 6)
    q = X(h * .30, 0, h * .90 - r * 1.5)
    N.chain(k, X(h * .30, 0, h * .93), add(q, UP, r), W, r * 1.1, r * .16, region='gilt')
    glow(k, name, q, r, t0, on, region, 1.25, 3.6)


def torch(k, name, c, W, t0=.86, r=7.0, h=20.0, colour='pearl', region='verdigris', wide=1.0):
    """a shell on a foot of bronze that holds a burning pearl"""
    on = next(iter(W))
    N.soft(k, region, W, lambda t: H.turned(t, 'x', c, [(r * .85, -2, 0), (r * .85, h * .10, 0), (r * .32, h * .22, 0), (r * .24, h * .52, 0), (r * .62, h * .70, 0), (r * 1.05, h * .92, 0), (r * 1.12, h, 0), (r * .92, h * .97, 0), (r * .3, h * .82, 0)], W, 10, None, 1.0, crease=55))
    for i in range(5):
        a = 72 * i
        N.horn(k, [add(add(c, polar(1, a), r * .95), UP, h * .90), add(add(c, polar(1, a), r * 1.35), UP, h * 1.14), add(add(c, polar(1, a), r * 1.05), UP, h * 1.46)], lambda f: r * .17 * (1 - .85 * f), W, 4, 5)
    return glow(k, name, add(c, UP, h * 1.20), r * .72, t0, on, colour, 1.3, 4.0)


def statue(k, X, s, W, body=None, region='verdigris', comb=.55, look=0.0, few=False):
    """a carved serpent that rears up in the place X, s: thickness of its body; it looks forwards"""
    q = body or [(-1.6, 0, 9.6), (-2.5, 0, 8.2), (-2.6, 0, 6.2), (-1.2, 0, 4.2), (.6, .3, 2.6), (.9, 1.8, 1.4), (-.6, 3.0, .85), (-2.6, 2.4, .7), (-3.4, .2, .65), (-2.6, -2.0, .55), (-.4, -2.9, .45), (1.8, -2.2, .35), (3.2, -.8, .2)]
    P = [X(x * s, y * s, z * s) for x, y, z in q]
    line = Line(P, 120)
    N.serpent(k, line, shape((0, s * .78), (.10, s * .92), (.35, s * 1.0), (.62, s * .92), (.85, s * .55), (1, s * .06)), W, out=lambda f: add(way(X, -1, 0), UP, .9 * max(0.0, (f - .35) * 3)), n=34 if few else 46, sides=8 if few else 10, comb=s * comb, combs=18)
    c = P[0]
    d = KB.unit(add(way(X, 1, 0), UP, -.22 + look))
    N.head(k, place(add(c, d, s * .7), d, UP), s * .98, W, 24, few=few)
    return line


def rocks(k, c, r0, r1, n, W, seed=1, size=(6, 14), a0=0.0, a1=360.0):
    rnd = random.Random(seed)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + rnd.uniform(.2, .8)) / n
        N.boulder(k, add(c, polar(rnd.uniform(r0, r1), a)), rnd.uniform(*size), W, seed * 10 + i, 8, 4)


def pole(k, c, h, r, W, top=True):
    """a post of driftwood wound with rope"""
    N.spar(k, [add(c, UP, -3), add(c, UP, h)], lambda f: r * (1.1 - .2 * f), W, 2, 7)
    for z in (.30, .78):
        N.rope(k, [add(add(c, polar(r * 1.12, 60 * i)), UP, h * z + r * .32 * i / 3.0) for i in range(13)], r * .22, W, n=12, sides=4)
    if top:
        N.ball(k, add(c, UP, h), r * 1.35, W, 'gilt', 8, 5)


def rack(k, X, W, n=5, h=46.0, wide=34.0):
    """tridents that lean against a rail of driftwood"""
    for s in (1, -1):
        N.spar(k, [X(0, s * wide / 2, -2), X(0, s * wide / 2, h * .62)], 1.9, W, 1, 6)
        N.ball(k, X(0, s * wide / 2, h * .63), 2.6, W, 'gilt', 6, 4)
    N.spar(k, [X(0, -wide * .62, h * .52), X(0, wide * .62, h * .52)], 1.5, W, 1, 6)
    for i in range(n):
        y = wide * .84 * (i / float(n - 1) - .5)
        Y = inner(X, (7.0, y, 0), 0, 1.0, 13)
        N.trident(k, Y, h * (1.30 if i % 2 else 1.18), W, h * .13, h * .017, bands=1)


def pillar(k, c, h, r, W, top='pearl', broken=False, name=None, t0=.86, vine=0):
    """a fluted column of sea-worn stone; broken: it lacks its head"""
    if broken:
        H.turned(k, 'trim', c, [(r * 1.5, 0, 1.0), (r * 1.55, r * .5, .6), (r * 1.1, r * .9, 0)], W, 10, 'gold', .3, crease=50)
        H.turned(k, 'trim', c, [(r * 1.04, r * .9, 1.0), (r * .98, h * .55, .5), (r * .95, h, .02)], W, 12, 'shaft', .75, crease=70)
        rnd = random.Random(int(abs(c[0] + 3 * c[1])))
        o = circle(r * .95, 12, 0, c)
        k.put('stone', F.part([add(c, UP, h + r * .35)] + [(x, y, c[2] + h) for x, y in o], [(.5, .5)] + [(.5 + .1 * math.cos(i), .5 + .1 * math.sin(i)) for i in range(12)], [(0, 1 + i, 1 + (i + 1) % 12) for i in range(12)], W, 20))
        for i in range(3):
            N.boulder(k, add(add(c, polar(r * .45, rnd.uniform(0, 360))), UP, h), r * rnd.uniform(.35, .6), W, i + 3, 6, 3, mat='stone')
    else:
        H.column(k, c, h, r, W, 12)
        if top == 'pearl':
            glow(k, name or 'Pearl', add(c, UP, h + r * 1.35), r * 1.05, t0, next(iter(W)), 'pearl', 1.25, 3.4)
            for i in range(4):
                o = polar(1, 45 + 90 * i)
                N.horn(k, [add(add(c, o, r * .7), UP, h - r * .2), add(add(c, o, r * 1.5), UP, h + r * .9), add(add(c, o, r * 1.2), UP, h + r * 2.2)], lambda f: r * .20 * (1 - .85 * f), W, 4, 5)
    if vine:
        N.rope(k, [add(add(c, polar(r * 1.16, 40 * i)), UP, h * (.12 + .72 * i / 24.0)) for i in range(25)], r * .15, W, n=26, sides=4)


# --------------------------------------------------------------------------- the Coral Bed
def coral():
    """Coral Bed: a basin full of corals, a giant clam in it that opens while the tide is out"""
    k = Kit('CoralBed', spots(206, (52, 40, 30), (52, -40, 30), (-40, 40, 30), (95, 0, 0)), (-74, -74, 0, 74, 74, 150),
            ((400, -114, 218), (0, 0, 62), 30), SMALL, [bubbles('Bubbles', (0, 0, 14), 40, 7), motes('Motes', (14, 0, 34), 26, 4, 'pearl')])
    L = k.life
    one = {part(k, 'Base', (0, 0, 0), 'out', .04, .20, high=24, late=.50): 1.0}
    rim = circle(72, 8, 22.5)
    H.stage(k, rim, 0, 16, one, wall='stone', band='lotus', floor='stone', inner=circle(56, 8, 22.5), rim=2.2, high=9, R=72)
    H.course(k, 'ashlar', circle(56, 8, 22.5)[::-1], [(0, 6, None), (0, 16, None)], one)
    H.course(k, 'trim', circle(57, 8, 22.5), [(-1.6, 15.4, 1.0), (.6, 17.6, .5), (2.2, 16.0, 0)], one, 'gold', 90)
    for i in range(8):                                          # shells and pearls on the corners of the rim
        p = polar(65.5, 45 * i + 22.5, 16)
        if i in (0, 7, 3, 4):
            N.lathe(k, p, [(5.4, 0, 1.0), (5.0, 6, .6), (2.8, 13, .25), (.4, 20, .02)], one, 10, 'whorl', 1)
        else:
            N.fan(k, at(add(p, polar(-2, 45 * i + 22.5)), 45 * i + 22.5), 9.5, 15, one, 9, .22, .05, 'fan', 'corall', .7, 5, 3)
    water(k, 'Water', (0, 0, 11), 55.5, n=8, t0=.20, t1=.32, path=circle(55.5, 8, 22.5))
    whirl(k, 'Whirl', (0, 0, 12), 44, still=.9, work=1.12)
    R = {part(k, 'Reef', (0, 0, 6), 'up', .26, .44, high=120, late=.30): 1.0}
    for i, (x, y, r) in enumerate(((-22, 0, 24), (-10, 28, 14), (-12, -27, 15), (22, 34, 9), (26, -34, 8), (-38, 18, 12), (-36, -20, 12))):
        N.boulder(k, (x, y, 6), r, R, i + 2, 10, 5, .95)
    T = {part(k, 'Trees', (-20, 0, 20), 'up', .40, .66, high=150, late=.18, topple=((0, 1, 0), -16)): 1.0}
    N.coral(k, (-28, 2, 24), 122, T, 4, 7.6, (-.10, .02, 1), 3, 30)
    N.coral(k, (-8, 27, 16), 76, T, 9, 5.0, (.10, .30, 1), 3, 30, region='polypviolet')
    N.coral(k, (-12, -27, 16), 84, T, 6, 5.2, (.05, -.30, 1), 3, 32, region='polypred')
    G = {part(k, 'Garden', (0, 0, 10), 'up', .56, .72, high=70, late=.32): 1.0}
    N.fronds(k, (-30, 30, 14), 'seafan', 52, 58, G, (20,))
    N.fronds(k, (-34, -28, 14), 'seafan', 46, 52, G, (-25,))
    for x, y, s in ((24, 35, 1.0), (28, -34, .9), (-6, 42, .9), (2, -42, .8)):
        N.fronds(k, (x, y, 14), 'anemone', 20 * s, 17 * s, G, (0, 60, 120))
    for x, y in ((40, 16), (41, -14), (-46, 4), (12, 45), (14, -46)):
        N.fronds(k, (x, y, 9), 'kelp', 14, 34, G, (30, 110))
    for x, y in ((36, 28), (34, -26), (-22, 40)):
        N.fronds(k, (x, y, 11), 'sponge', 16, 18, G, (0, 90))
    # the clam: its lid opens while the building works, that is while the tide is out
    c = (18, 0, 12)
    C = {part(k, 'Clam', c, 'up', .44, .60, high=50, late=.34): 1.0}
    X = at(c, 0)
    N.boulder(k, (12, 0, 4), 22, C, 21, 10, 4, .5)
    Y = inner(X, (-19, 0, 5), 0, 1.0, -6)
    N.valve(k, Y, 27, 36, 11, C, up=-1, back='clam')
    N.ball(k, Y(13, 0, -4), 13, C, 'flesh', 12, 6, tall=.5)
    glow(k, 'Pearl', Y(15, 0, 6.5), 8.2, .74, next(iter(C)), 'pearl', 1.3, 3.8)
    lid = k.limb('Lid', L.lean((0, -1, 0), [(0, -30), (.58, -30), (.70, 6), (.76, 0)], [(0, 0), (.12, -30), (1, -30)], work=[(0, 0), (.18, 16), (.82, 16), (1, 0)]), at=Y(0, 0, 0), on=next(iter(C)))
    N.valve(k, inner(Y, (0, 0, 1), 0, 1.0, 34), 27, 36, 11, {lid: 1.0}, up=1, back='clam')
    circles(k, 96)
    return k


def circles(k, r):
    """the whirl on the ground out of which a building rises"""
    L = k.life
    b = k.limb('Rising', L.size([(0, .05), (.05, 1.0), (.82, 1.0), (.90, 0.0)], [(0, 0)], rest=0.0), at=(0, 0, 2))
    H.runes(k, (0, 0, 2), r, {k.limb('RisingTurn', L.turning(7000, -1), at=(0, 0, 2), on=b): 1.0})


# --------------------------------------------------------------------------- the Spawning Grounds
def grounds():
    """Spawning Grounds: a sunken pool before a great shell, two serpents of stone guard the steps into it"""
    k = Kit('SpawningGrounds', spots(270, (110, 80, 50), (110, -80, 50), (-90, 80, 60), (215, 0, 0)), (-150, -150, 0, 160, 150, 210),
            ((640, -190, 380), (0, 0, 78), 31), MIDDLE, [bubbles('Bubbles', (0, 0, 16), 70, 16), motes('Motes', (0, 0, 30), 80, 6, 'aqua')])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    out, hole = circle(150, 24, 7.5), circle(100, 24, 7.5)
    H.stage(k, out, 0, 20, one, wall='stone', band='frieze', inner=hole, rim=2.4, high=9, R=150)
    H.course(k, 'ashlar', hole[::-1], [(0, 2, None), (0, 20, None)], one)
    H.course(k, 'trim', circle(101, 24, 7.5), [(-1.8, 19.4, 1.0), (.8, 22.4, .5), (3.0, 20.2, 0)], one, 'gold', 90)
    HL.stairs(k, 184, 147, 0, 20, 34, 4, one, wall=9, carpet=16)
    H.runner(k, at(), [(148, 20.7), (104, 20.7)], 16, one)
    W = water(k, 'Water', (0, 0, 11), 100, n=24, path=hole)
    whirl(k, 'Whirl', (0, 0, 12.2), 82, ms=20000)
    P = {part(k, 'Island', (-6, 0, 0), 'up', .16, .28, high=30, late=.44): 1.0}
    H.turned(k, 'stone', (0, 0, 0), [(46, 4, None), (43, 14, None), (40, 15, None)], P, 20, None, 3)       # the round stone in the middle of the pool
    k.put('work', K.flat([(x, y, 15.2) for x, y in circle(40, 20)], [A.uv('rose', .5 + .49 * math.cos(2 * math.pi * i / 20), .5 + .49 * math.sin(2 * math.pi * i / 20)) for i in range(20)], P, UP))
    H.turned(k, 'trim', (0, 0, 0), [(43, 13.6, 1.0), (43.6, 15.6, .5), (39.6, 16.4, 0)], P, 20, 'gold', 2.0, crease=50)
    # the great shell behind the pool
    S = {part(k, 'Shell', (-70, 0, 20), 'up', .26, .50, high=170, late=.16, topple=((0, 1, 0), -26)): 1.0}
    H.stage(k, circle(47, 16, 11.25, (-92, 0)), 18, 34, S, wall='stone', band='lotus', floor='stone', rim=2.0, high=9, foot=False, mid=(-92, 0))
    X = inner(at((-72, 0, 30)), (0, 0, 0), 0, 1.0, 24)
    N.fan(k, X, 90, 146, S, 15, .16, .030, 'fan', 'orchid', 2.2, 10, 5, 4.0, 176.0, 2.6)
    Z = inner(at((-68, 0, 34)), (0, 0, 0), 0, 1.0, 24)
    N.curls(k, inner(Z, (1, 0, 22)), 6, 44, 4.6, S, a0=-100, a1=100, inside=12)
    N.eye_(k, inner(Z, (6, 0, 22)), 18, S)
    for s in (1, -1):
        N.horn(k, [(-92, 70 * s, 18), (-96, 96 * s, 60), (-92, 104 * s, 104), (-78, 92 * s, 140), (-70, 78 * s, 150)], shape((0, 9), (.3, 7), (.7, 4.4), (1, .5)), S, 14, 8)
        N.horn(k, [(-84, 84 * s, 18), (-82, 112 * s, 44), (-70, 118 * s, 74), (-58, 108 * s, 92)], shape((0, 7), (.3, 5.4), (.7, 3.4), (1, .4)), S, 10, 7)
    # the serpents of stone at the gate
    for i, s in enumerate((1, -1)):
        p = polar(126, 36 * s, 20)
        G = {part(k, 'Serpent%d' % (i + 1), p, 'up', .40 + .05 * i, .60 + .05 * i, high=130, late=.18 + .05 * i, topple=((s * .3, 1, 0), 26)): 1.0}
        H.turned(k, 'stone', p, [(27, -1, None), (25, 10, None)], G, 12, None, 2)
        H.turned(k, 'trim', p, [(25.4, 9, 1.0), (26.6, 11, .6), (23, 12.6, 0)], G, 12, 'gold', 1.0, crease=50)
        H.lid(k, add(p, UP, 12), 23.4, G, 'verdigris', 12)
        statue(k, at(add(p, UP, 14), 8 * s), 9.4, G)
    # pillars, broken ones among them
    B = {part(k, 'Pillars', (0, 0, 20), 'up', .52, .66, high=110, late=.24): 1.0}
    for i, (a, h) in enumerate(((68, 74), (-68, 74), (96, 44), (-96, 30), (122, 78), (-122, 78))):
        pillar(k, polar(126, a, 20), h, 7.0, B, broken=abs(a) == 96, name='Pearl%d' % i, t0=.84 + .01 * i, vine=i in (0, 5))
    Y = {part(k, 'Trim', (0, 0, 18), 'up', .66, .78, high=70, late=.40): 1.0}
    rack(k, at(polar(128, 82, 20), 82), Y, 5, 46, 34)
    rack(k, at(polar(128, -82, 20), -82), Y, 5, 46, 34)
    N.boulder(k, polar(120, -98, 18), 12, Y, 5)
    N.coral(k, polar(140, 52, 18), 46, Y, 11, 3.6, levels=2)
    N.coral(k, polar(140, -52, 18), 50, Y, 12, 3.6, levels=2)
    N.reef(k, polar(138, 109, 18), 20, Y, 3)
    N.reef(k, polar(138, -109, 18), 20, Y, 4)
    for i in range(6):
        a = 40 + 56 * i
        N.fronds(k, polar(94, a, 8), 'kelp', 16, 38, Y, (a, a + 90))
    for i, s in enumerate((1, -1)):
        flag(k, 'Banner%d' % (i + 1), at((-60, 92 * s, 120), 0), 24, 62, S)
    circles(k, 190)
    return k


# --------------------------------------------------------------------------- the Slave Pens
def pens():
    """Slave Pens: a yard of dark stone with cages of coral and tusks, one of them hangs from a winch, the overseer looks
    down from the perch"""
    k = Kit('SlavePens', spots(256, (100, 70, 50), (100, -70, 50), (-80, 80, 60), (200, 0, 0)), (-138, -138, 0, 150, 138, 200),
            ((620, -190, 370), (0, 0, 84), 31), MIDDLE, [motes('Motes', (0, 0, 40), 80, 4, 'violet')])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    yard = box(-138, -138, 138, 138, 26)
    H.stage(k, yard, 0, 15, one, wall='ashlar', band='rib', floor='floor', rim=2.2, high=8, R=150)
    HL.stairs(k, 170, 137, 0, 15, 30, 3, one, wall=9, carpet=0)
    # cages along the back and the side
    for i, (x, y, w, d, h, a) in enumerate(((-88, 62, 38, 32, 62, 0), (-92, -34, 34, 28, 54, 0), (-34, -98, 30, 26, 50, 90))):
        C = {part(k, 'Cage%d' % (i + 1), (x, y, 15), 'up', .18 + .06 * i, .36 + .06 * i, high=90, late=.26 + .05 * i, topple=((.6, 1, 0), -10)): 1.0}
        X = at((x, y, 15), a)
        H.course(k, 'ashlar', [X(d * 1.15, -w * 1.15)[:2], X(d * 1.15, w * 1.15)[:2], X(-d * 1.15, w * 1.15)[:2], X(-d * 1.15, -w * 1.15)[:2]], [(0, 14, None), (0, 21, None)], C)
        H.course(k, 'trim', [X(d * 1.15, -w * 1.15)[:2], X(d * 1.15, w * 1.15)[:2], X(-d * 1.15, w * 1.15)[:2], X(-d * 1.15, -w * 1.15)[:2]], [(0, 20.6, 1.0), (.8, 21.6, .6), (-2, 22.6, 0)], C, 'gold', 90)
        k.put('ashlar', K.flat([X(d * 1.13, -w * 1.13, 6.8), X(d * 1.13, w * 1.13, 6.8), X(-d * 1.13, w * 1.13, 6.8), X(-d * 1.13, -w * 1.13, 6.8)], [(0, 0), (w / 56.0, 0), (w / 56.0, d / 56.0), (0, d / 56.0)], C, UP))
        N.fronds(k, X(-d * .4, w * .5, 6), 'grass', 26, 9, C, (20, 100))
        N.fronds(k, X(d * .3, -w * .4, 6), 'grass', 22, 8, C, (60, 150))
        N.cage(k, inner(X, (0, 0, 6)), w, d, h, C, 5 + i % 2)
    # the winch with the hanging cage
    p = (24, 66, 15)
    M = {part(k, 'Winch', p, 'up', .38, .56, high=190, late=.14, topple=((1, .4, 0), -24)): 1.0}
    H.stage(k, circle(27, 10, 18, p[:2]), 15, 30, M, wall='stone', band='rib', floor='stone', rim=2.0, high=8, mid=p[:2], foot=False)
    top = (24, 66, 176)
    N.tusk(k, [(24, 84, 26), (20, 92, 80), (20, 84, 134), (24, 58, 174), (27, 26, 186), (29, 4, 176)], shape((0, 9.4), (.35, 8.0), (.7, 5.6), (1, 2.2)), M, n=18, sides=10)
    N.spar(k, [(24, 60, 28), (22, 74, 108)], 3.4, M, 2, 7)
    N.rope(k, [add((21, 79 + 1.0 * math.sin(a), 104 + 2 * a), (8.8 * math.cos(a), 8.8 * math.sin(a), 0), 1.0) for a in [math.pi * i / 4 for i in range(17)]], 1.2, M, n=24, sides=4)
    hub = (24, 66, 58)
    w = k.limb('Wheel', L.spin((1, 0, 0), 0, 2), at=(40, 66, 56), on=next(iter(M)))
    N.rod(k, [(18, 66, 56), (44, 66, 56)], 3.0, M, 'steel', 1, 7)
    N.wheel(k, at((41, 66, 56)), 19, {w: 1.0}, 6, 1.6, 'gilt')
    N.lathe(k, (30, 66, 56), [(9, -5, 1.0), (9, 5, 0)], M, 12, 'staves', 2, axis=(1, 0, 0))
    hang = k.limb('Hang', L.move([(0, (0, 0, 46)), (.70, (0, 0, 46)), (.84, (0, 0, -4)), (.90, (0, 0, 0))], [(0, (0, 0, 0)), (.16, (0, 0, 0)), (.34, (0, 0, -52)), (1, (0, 0, -52))], work=[(0, (0, 0, 0)), (.25, (0, 0, -34)), (.5, (0, 0, -34)), (.8, (0, 0, 6)), (1, (0, 0, 0))]),
                  L.size([(.50, 0.0), (.52, 1.0)]), at=(29, 6, 170), on=next(iter(M)))
    s = k.limb('Swing', L.sway((1, 0, 0), 3.0, 4600), L.turning(26000, 1), at=(29, 6, 172), on=hang)
    N.chain(k, (29, 6, 226), (29, 6, 122), {s: 1.0}, 8.4, 1.25, region='steel')
    N.cage(k, at((29, 6, 78), 45), 17, 17, 38, {s: 1.0}, 3, 1.25)
    N.lathe(k, (29, 6, 74), [(5, -2, 1.0), (22, 0, .55), (25, 5, 0)], {s: 1.0}, 12, 'plates', 1)
    # the overseer's perch
    q = (56, -72, 15)
    O = {part(k, 'Perch', q, 'up', .44, .60, high=170, late=.18, topple=((-.6, 1, 0), 20)): 1.0}
    for i, (x, y) in enumerate(((-21, -21), (21, -21), (21, 21), (-21, 21))):
        pole(k, (q[0] + x, q[1] + y, 15), 108, 3.4, O, False)
    H.stage(k, box(q[0] - 29, q[1] - 29, q[0] + 29, q[1] + 29, 5), 64, 73, O, wall='stone', band='panel', floor='stone', rim=2.0, high=8, foot=False, mid=q[:2])
    for i in range(4):
        a, b = [(q[0] + 25 * math.cos(math.radians(45 + 90 * j)) * 1.4142, q[1] + 25 * math.sin(math.radians(45 + 90 * j)) * 1.4142) for j in (i, i + 1)]
        if i != 1:
            N.rope(k, [a + (92,), (.5 * (a[0] + b[0]), .5 * (a[1] + b[1]), 85), b + (92,)], 1.3, O, n=6)
    N.pagoda(k, (q[0], q[1], 120), 38, 36, O, 3, 4, .20, .12, 6, 6, 45, tone='coral', curve=1.5, edge=1.3)
    N.spire(k, (q[0], q[1], 152), 30, 7, O, 'pearl', bone=next(iter(O)))
    for i in range(7):                                          # a ladder of tusks
        z = 22 + 7.2 * i
        N.rod(k, [(q[0] + 40 - 1.7 * i, q[1] - 9, z), (q[0] + 40 - 1.7 * i, q[1] + 9, z)], 1.2, O, 'ivory', 1, 5)
    for s_ in (1, -1):
        N.rod(k, [(q[0] + 45, q[1] + 9.5 * s_, 12), (q[0] + 28, q[1] + 9.5 * s_, 76)], 1.5, O, 'ivory', 1, 5)
    # what they have to haul: driftwood, chains, a grindstone for the coral
    Y = {part(k, 'Trim', (0, 0, 15), 'up', .62, .76, high=60, late=.42): 1.0}
    for i, (y, z) in enumerate(((0, 0), (15, 0), (30, 0), (7.5, 12.4), (22.5, 12.4), (15, 24.8))):
        x0 = 72 + 3 * math.sin(i * 2.3)
        N.spar(k, [(x0, 60 + y, 22 + z), (x0 + 58, 62 + y, 22 + z)], 7.0, Y, 2, 9)
        for x, d in ((x0, -1), (x0 + 58, 1)):
            k.put('work', K.flat([(x, 60 + y + (2 if d > 0 else 0) + 7 * math.cos(2 * math.pi * j / 9), 22 + z + 7 * math.sin(2 * math.pi * j / 9)) for j in range(9)], [A.uv('keg', .5 + .4 * math.cos(2 * math.pi * j / 9), .5 + .4 * math.sin(2 * math.pi * j / 9)) for j in range(9)], Y, (d, 0, 0)))
    for x in (84, 118):
        N.rope(k, [(x, 50, 15), (x, 52, 34), (x, 68, 56), (x, 82, 56), (x, 98, 34), (x, 100, 15)], 1.5, Y, n=14)
    for i, (x, y) in enumerate(((126, -30), (126, 30), (-6, 126), (4, -128))):
        N.tusk(k, [(x, y, 12), (x * 1.02, y * 1.02, 34), (x * .98, y * .98, 58), (x * .90, y * .90, 74)], lambda f: 5.2 * (1 - .9 * f), Y, n=8, sides=8)
        N.soft(k, 'steel', Y, lambda t, x=x, y=y: H.turned(t, 'x', (x, y, 0), [(8, 26, 0), (9, 28, 0), (8, 30, 0)], Y, 10, None, 1.0))
    N.chain(k, (126, -30, 28), (56, -128, 22), Y, 8, 1.2, 8)
    N.chain(k, (-6, 126, 30), (-70, 120, 16), Y, 8, 1.2, 6)
    N.reef(k, (-128, 112, 12), 18, Y, 5, ('grass', 'sponge', 'kelp'))
    N.reef(k, (120, 122, 12), 16, Y, 6, ('grass', 'anemone', 'kelp'))
    N.reef(k, (-126, -110, 12), 20, Y, 8, ('grass', 'coral', 'kelp'))
    for i, (x, y) in enumerate(((104, -118), (-122, 14))):
        torch(k, 'Torch%d' % (i + 1), (x, y, 15), Y, .82 + .03 * i, 8, 30, 'violet')
    flag(k, 'Banner1', at((q[0] + 31, q[1], 66), 0), 26, 44, O)
    flag(k, 'Banner2', at((-54, 62, 80), 0), 22, 44, {part(k, 'Mast', (-54, 62, 15), 'up', .60, .70, high=80, late=.3): 1.0})
    circles(k, 188)
    return k


# --------------------------------------------------------------------------- the Steamvault
def steamvault():
    """Steamvault: a boiler of riveted bronze like the pumps of Coilfang, serpents of bronze blow off its steam"""
    heads = ((26, 78, 128), (26, -78, 128))
    k = Kit('Steamvault', spots(262, (90, 60, 50), (90, -60, 50), (-70, 60, 90), (175, 0, 0)), (-116, -116, 0, 122, 116, 190),
            ((600, -180, 360), (0, 0, 88), 30), MIDDLE, [steam('Steam%d' % (i + 1), add(c, (12, 0, -2)), 5, 9, 66, 1.5, (5.0, 15.0, 30.0)) for i, c in enumerate(heads)] + [steam('Steam3', (-26, 0, 172), 10, 7, 46, 2.2, (8.0, 22.0, 40.0), (0, 80, 0)), bubbles('Bubbles', (70, 40, 16), 24, 8)])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    H.stage(k, circle(118, 12, 15), 0, 15, one, wall='ashlar', band='frieze', rim=2.4, high=9, R=122)
    HL.stairs(k, 146, 114, 0, 15, 24, 3, one, wall=8, carpet=12)
    H.runner(k, at(), [(114, 15.7), (44, 15.7)], 12, one)
    # the boiler
    c = (-26, 0, 15)
    B = {part(k, 'Boiler', c, 'up', .16, .38, high=170, late=.30, topple=((.3, 1, 0), -8)): 1.0}
    H.turned(k, 'stone', c, [(60, -1, None), (58, 14, None)], B, 20, None, 3)
    H.turned(k, 'shells', c, [(58.6, 12, 1.0), (60.5, 15, .5), (52, 19, 0)], B, 20, 'bronze', 2, crease=50)
    N.lathe(k, c, [(51, 16, 1.0), (53, 36, .62), (52, 60, .30), (48, 76, .02)], B, 24, 'plates', 6)
    N.lathe(k, c, [(48, 76, 1.0), (41, 92, .62), (28, 105, .30), (13, 112, .02)], B, 24, 'plates', 5)
    for z, r in ((17, 53), (47, 53.6), (76, 49.5)):
        N.flange(k, add(c, UP, z), UP, r, B, 2.8, 'gilt', 24)
    for i in range(8):                                          # ribs of bronze over its shoulders
        a = 45 * i + 22.5
        H.gild(k, [add(add(c, polar(53.5, a)), UP, 18), add(add(c, polar(54.5, a)), UP, 46), add(add(c, polar(50.5, a)), UP, 74), add(add(c, polar(42.5, a)), UP, 92), add(add(c, polar(28.5, a)), UP, 106)], 2.6, B, out=lambda f, a=a: add(polar(1, a), UP, f), n=9, wide=1.3, region='bronze', mat='shells')
    N.lathe(k, add(c, UP, 108), [(15, 0, 1.0), (13, 14, .5), (16.5, 34, .05)], B, 14, 'plates', 2)
    N.flange(k, add(c, UP, 143), UP, 17.5, B, 2.4, 'gilt', 14)
    H.lid(k, add(c, UP, 138), 15.5, B, 'grate', 14)
    glow(k, 'Furnace', add(c, UP, 140), 5.0, .84, next(iter(B)), 'aqua', 1.4, 4.6)
    # what the player sees of it: the mouth of the furnace and the gauge above it
    F_ = {part(k, 'Front', (28, 0, 15), 'size', .36, .46, high=90, late=.26): 1.0}
    X = at((26.5, 0, 15))
    N.portal(k, X, 15, 42, F_, 7, 3.2, 16, False)
    o = circle(17, 22)
    Y = inner(at((13, 0, 98)), (0, 0, 0), 0, 1.0, 42)
    H.plate(k, 'work', inner(Y, (10, 0, 0)), o, F_, lambda y, z: A.uv('gauge', .5 + .49 * y / 17.0, .5 - .49 * z / 17.0), (0, 0))
    N.soft(k, 'gilt', F_, lambda t: H.turned(t, 'x', Y(0, 0, 0), [(16.4, 0, 0), (19, 2, 0), (19.6, 8, 0), (18, 12, 0), (16.2, 10, 0)], F_, 22, None, 1.0, axis=N.way_(Y, (1, 0, 0)), crease=50))
    n = k.limb('Needle', L.lean(N.way_(Y, (1, 0, 0)), rest=-40, work=[(0, -40), (.2, 60), (.4, 20), (.6, 84), (.8, 40), (1, -40)]), at=Y(11, 0, 0), on=next(iter(F_)))
    N.blade(k, inner(Y, (11.4, 0, -3)), 15, 1.6, .5, {n: 1.0}, 'corall')
    N.ball(k, Y(11.4, 0, 0), 2.2, F_, 'gilt', 8, 5)
    # the two serpents
    for i, s_ in enumerate((1, -1)):
        S = {part(k, 'Serpent%d' % (i + 1), (-20, 40 * s_, 70), 'up', .42, .58, high=130, late=.20 + .04 * i, topple=((s_, .2, 0), -24)): 1.0}
        q = [(-14, 44 * s_, 40), (-20, 66 * s_, 44), (-24, 82 * s_, 66), (-22, 84 * s_, 100), (-12, 80 * s_, 128), (8, 78 * s_, 138), (22, 78 * s_, 132)]
        N.skin(k, Line(q[::-1]), shape((0, 6.4), (.2, 8.4), (.6, 9.4), (1, 9.0)), S, 'bronze', out=lambda f, s_=s_: (-.6, .4 * s_, .5), n=26, sides=11)
        for f in (.30, .62, .93):
            ln = Line(q[::-1])
            N.flange(k, ln.at(f), ln.way(f), 11.2, S, 2.2, 'gilt', 12)
        N.crest(k, Line(q[::-1]), lambda f, s_=s_: (-.75, .1 * s_, .75), 8.4, lambda f: 11 * math.sin(math.pi * (f * .8 + .12)), S, 9, .02, .55)
        N.head(k, place((29, 78 * s_, 128), (1, 0, -.34)), 9.0, S, 34, region='bronze')
        N.pipe(k, [(-20, 60 * s_, 6), (-20, 60 * s_, 30), (-14, 50 * s_, 40)], 6.4, S, 'corall', 8, 9, (.12, .9))
    # the pistons with their beam
    P = {part(k, 'Pump', (62, -44, 15), 'up', .48, .62, high=80, late=.32): 1.0}
    for i, (x, y) in enumerate(((58, -30), (58, -58))):
        c_ = (x, y, 15)
        N.lathe(k, c_, [(12.6, 0, 1.0), (12.6, 24, .05)], P, 14, 'plates', 2)
        for z in (2, 13, 24):
            N.flange(k, add(c_, UP, z), UP, 13.4, P, 1.6, 'gilt', 14)
        H.lid(k, add(c_, UP, 24.6), 12.4, P, 'grate', 14)
        u = (1, -1)[i]
        m = k.limb('Piston%d' % (i + 1), L.move(None, None, work=[(0, (0, 0, 0)), (.125, (0, 0, 9 * u)), (.25, (0, 0, 0)), (.375, (0, 0, -9 * u)), (.5, (0, 0, 0)), (.625, (0, 0, 9 * u)), (.75, (0, 0, 0)), (.875, (0, 0, -9 * u)), (1, (0, 0, 0))]), at=add(c_, UP, 40), on=next(iter(P)))
        N.rod(k, [add(c_, UP, 14), add(c_, UP, 52)], 3.4, {m: 1.0}, 'steel', 1, 9)
        N.ball(k, add(c_, UP, 54), 6.0, {m: 1.0}, 'gilt', 10, 6)
    b = k.limb('Beam', L.lean((1, 0, 0), work=[(0, 0), (.125, 18), (.25, 0), (.375, -18), (.5, 0), (.625, 18), (.75, 0), (.875, -18), (1, 0)]), at=(58, -44, 70), on=next(iter(P)))
    N.rod(k, [(58, -76, 66), (58, -44, 72), (58, -12, 66)], shape((0, 3.0), (.5, 5.4), (1, 3.0)), {b: 1.0}, 'gilt', 8, 8, wide=.8)
    N.spar(k, [(58, -44, 15), (58, -44, 70)], 4.4, P, 1, 8)
    # the great wheel and its axle
    w = part(k, 'WheelHouse', (-10, -92, 15), 'up', .50, .64, high=90, late=.28)
    v = k.limb('Wheel', L.spin((0, 1, 0), 0, 2, 1), at=(-10, -92, 58), on=w)
    N.wheel(k, at((-10, -92, 58), 90), 36, {v: 1.0}, 8, 2.4, 'gilt')
    N.rod(k, [(-10, -100, 58), (-10, -46, 58)], 4.2, {w: 1.0}, 'steel', 1, 8)
    N.spar(k, [(-24, -100, 13), (-10, -100, 62)], 3.4, {w: 1.0}, 1, 7)
    N.spar(k, [(4, -100, 13), (-10, -100, 62)], 3.4, {w: 1.0}, 1, 7)
    # the sump: water runs out of a pipe into it
    Q = {part(k, 'Sump', (66, 42, 15), 'up', .52, .66, high=50, late=.40): 1.0}
    H.turned(k, 'stone', (66, 42, 0), [(33, 14, None), (32, 26, None), (27, 27, None), (26.6, 18, None)], Q, 16, None, 2)
    H.turned(k, 'trim', (66, 42, 0), [(32.4, 25.4, 1.0), (33, 27.6, .5), (26.4, 28.0, 0)], Q, 16, 'gold', 1.5, crease=50)
    water(k, 'SumpWater', (66, 42, 22), 27.5, n=16, t0=.62, t1=.68, on=next(iter(Q)))
    N.pipe(k, [(8, 34, 60), (34, 44, 64), (52, 44, 60), (58, 43, 50)], 5.6, Q, 'verdigris', 12, 10, (.35, .97))
    f = k.limb('Falls', L.size([(.70, 0.0), (.72, (1, 1, .05)), (.76, 1.0)], [(.05, 1.0), (.12, 0.0)], work=[(0, 1.0), (.3, (1.2, 1.2, 1)), (.7, (1.2, 1.2, 1)), (1, 1.0)]), at=(60, 43, 50), on=next(iter(Q)))
    H.falls(k, [(58, 43, 51), (62, 42.6, 44), (65, 42, 22)], 6.4, {f: 1.0}, (1, 0, .3), 6)
    H.falls(k, [(58, 43, 51), (62, 42.6, 44), (65, 42, 22)], 6.4, {f: 1.0}, (0, 1, .3), 6)
    # what is made here
    Y_ = {part(k, 'Trim', (0, 0, 15), 'up', .66, .78, high=60, late=.42): 1.0}
    rack(k, at(polar(95, 62, 15), 62), Y_, 4, 44, 30)
    for i, a in enumerate((100, 128)):                          # shields of shell against the boiler
        N.fan(k, inner(at(polar(88, a, 15), a), (0, 0, 0), 0, 1.0, 20), 15, 27, Y_, 11, .20, .04, 'fan' if i else 'corall', 'gilt', 1.0, 6, 3)
    N.cask(k, at((-92, 40, 24), 70), 9, 22, Y_)
    N.cask(k, at((-98, 18, 24), 80), 9, 22, Y_)
    N.crate(k, at((-88, -40, 15), 20), 22, 22, 20, Y_)
    N.crate(k, at((-90, -62, 15), 50), 16, 16, 14, Y_)
    N.reef(k, polar(104, 150, 12), 16, Y_, 12, ('grass', 'sponge', 'kelp'))
    N.reef(k, polar(104, -128, 12), 16, Y_, 13, ('grass', 'anemone', 'kelp'))
    N.coral(k, polar(104, 34, 12), 34, Y_, 14, 2.8, levels=2)
    torch(k, 'Torch1', polar(100, -28, 15), Y_, .82, 7, 26)
    flag(k, 'Banner', at((29, 40, 84), 26), 24, 48, B)
    circles(k, 156)
    return k


# --------------------------------------------------------------------------- the Shrine of Azshara
def shrine():
    """Shrine of Azshara: five sails of shell like the teeth of a giant around a pearl in the arms of the deep"""
    k = Kit('ShrineOfAzshara', spots(300, (110, 74, 50), (110, -74, 50), (-70, 70, 110), (210, 0, 0)), (-150, -150, 0, 158, 150, 230),
            ((680, -200, 420), (0, 0, 108), 31), MIDDLE, [motes('Motes', (0, 0, 40), 70, 9, 'violet', 30), motes('Motes2', (0, 0, 90), 18, 5, 'aqua', 30)])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    H.stage(k, circle(148, 20, 9), 0, 14, one, wall='stone', band='frieze', rim=2.4, high=8, R=150)
    H.stage(k, circle(108, 20, 9), 14, 34, one, wall='ashlar', band='lotus', rim=2.4, high=10, R=110)
    HL.stairs(k, 184, 145, 0, 14, 32, 4, one, wall=9, carpet=15)
    HL.stairs(k, 134, 105, 14, 34, 28, 4, one, wall=8, carpet=15, post=None)
    H.runner(k, at(), [(146, 14.7), (134, 14.7)], 15, one)
    H.runner(k, at(), [(105, 34.7), (40, 34.7)], 15, one)
    # the sails
    for i, (a, r, w, h, z) in enumerate(((180, 66, 47, 186, 34), (126, 76, 38, 148, 34), (-126, 76, 38, 148, 34), (82, 92, 29, 108, 34), (-82, 92, 29, 108, 34))):
        t = .20 + .06 * i
        S = {part(k, 'Sail%d' % (i + 1), polar(r, a, z), 'up', t, t + .16, high=200, late=.10 + .05 * i, topple=((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0), 26)): 1.0}
        X = at(polar(r, a, z - 3), a + 180)
        N.tooth(k, X, w, h, S, .34, .30, 10, 12, 2.6)
        for s in (1, -1):                                       # horns grip its foot
            N.horn(k, [X(4, s * w * .84, 0), X(9, s * w * 1.12, h * .12), X(6, s * w * 1.06, h * .26), X(1, s * w * .90, h * .34)], lambda f, w=w: w * .13 * (1 - f) ** .8 + .4, S, 8, 7)
        N.fan(k, inner(X, (8, 0, 2), 0, 1.0, 26), w * .62, w * .72, S, 11, .16, .03, 'lagoon', 'lagoon', 1.4, 6, 4)
        N.ball(k, X(12, 0, 5), w * .12, S, 'pearl', 10, 6)
    # the pearl in the arms of the deep
    C = {part(k, 'Basin', (0, 0, 34), 'up', .44, .56, high=60, late=.36): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(30, 34, 1.0), (35, 42, .55), (40, 51, .04)], C, 24, 'lotus', .75, crease=60)
    H.turned(k, 'trim', (0, 0, 0), [(39.4, 50.4, 1.0), (43, 52, .6), (41, 55, .25), (37, 54.4, .05), (36.8, 49, 0)], C, 24, 'gold', 1.5, crease=50)
    water(k, 'BasinWater', (0, 0, 51.6), 37.4, n=24, t0=.54, t1=.60, on=next(iter(C)), scale=40.0)
    for i in range(6):
        a = 60 * i + 30
        T = k.limb('Arm%d' % (i + 1), L.size([(.50 + .01 * i, .02), (.66 + .01 * i, 1.0)], None), L.lean((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0), None, [(0, 0), (.4, -30), (1, -60)], work=[(0, 0), (.25, 7), (.5, 0), (.75, 7), (1, 0)]), at=polar(27, a, 50), on=next(iter(C)))
        T2 = k.limb('ArmSway%d' % (i + 1), L.sway(polar(1, a), 3.4, 3900, i * 1.05), at=polar(27, a, 50), on=T)
        q = [polar(26, a, 46), polar(38, a - 6, 62), polar(43, a - 2, 82), polar(35, a + 10, 104), polar(22, a + 24, 116), polar(16, a + 50, 112), polar(17, a + 78, 104)]
        N.tentacle(k, q, 5.6, {T2: 1.0}, out=lambda f, a=a: add(polar(1, a + 20 * f), UP, .4), n=20, sides=8)
    o = k.limb('PearlHang', L.hover(2.6, 5200), at=(0, 0, 88), on=k.limb('PearlRise', L.move([(.70, (0, 0, -36)), (.84, (0, 0, 4)), (.88, (0, 0, 0))], [(0, (0, 0, 0)), (.3, (0, 0, -30)), (1, (0, 0, -120))]), at=(0, 0, 88)))
    glow(k, 'Pearl', (0, 0, 88), 15.5, .70, o, 'pearl', 1.14, 3.0, 2700)
    HL.halo_ring(k, 'Ring', (0, 0, 88), (.22, .10, 1), 27, 1.5, .84, stand=1, work=3, blue=True, wide=1.4, stones=6)
    whirl(k, 'Whirl', (0, 0, 52.6), 34, t0=.86, still=.95, work=1.1, ms=12000)
    # pillars at the stairs, tablets of the queen
    Y = {part(k, 'Trim', (0, 0, 14), 'up', .62, .76, high=80, late=.40): 1.0}
    for i, a in enumerate((26, -26, 54, -54)):
        pillar(k, polar(128, a, 14), 52 if i < 2 else 44, 6.0, Y, name='Pearl%d' % (i + 2), t0=.86 + .01 * i, vine=i % 2)
    for s in (1, -1):
        X = inner(at(polar(121, 40 * s, 14), 40 * s), (0, 0, 0), 0, 1.0, 10)
        H.slab(k, inner(X, (0, 0, 21)), 22, 40, Y, 'tablet', 2.5, 5.0)
        N.gild(k, [X(3, -12, 0), X(3, -12, 42), X(3, 12, 42), X(3, 12, 0)], 1.5, Y, out=N.way_(X, (1, 0, 0)), n=3, form=H.RIDGE)
    for i, (a, n) in enumerate(((104, 'violet'), (-104, 'red'), (150, 'gold'), (-150, 'violet'))):
        N.coral(k, polar(131, a, 12), 48 + 8 * (i % 2), Y, 30 + i, 3.6, levels=2, region='polyp' + n)
        N.reef(k, polar(134, a + (14 if a > 0 else -14), 12), 15, Y, 40 + i, ('grass', 'anemone', 'kelp'))
    for i, s in enumerate((1, -1)):
        flag(k, 'Banner%d' % (i + 1), at(polar(112, 62 * s, 78), 62 * s), 24, 50, {part(k, 'Mast%d' % (i + 1), polar(106, 62 * s, 34), 'up', .60, .70, high=60, late=.3): 1.0})
        N.horn(k, [polar(106, 62 * s, 30), polar(107, 62 * s, 60), polar(109, 62 * s, 84)], lambda f: 3.4 * (1 - .8 * f), Y, 4, 6)
    circles(k, 190)
    return k


# --------------------------------------------------------------------------- the Deepcoil Hatchery
def egg(k, name, c, r, W, t0=.80, on=0, colour='egg', work=True):
    """an egg that glows and stirs while something hatches"""
    L = k.life
    b = k.limb(name, L.size([(t0, 0.0), (t0 + .08, 1.08), (t0 + .10, 1.0)], [(0, 1.0), (.10 + .01 * (int(r * 7) % 6), 1.25), (.26, 0.0)], work=[(0, 1.0), (.2, 1.10), (.35, .98), (.55, 1.12), (.75, 1.0), (.88, 1.08), (1, 1.0)]), at=c, on=on or next(iter(W)))
    d = k.limb(name + 'Stir', L.sway((math.cos(r * 9), math.sin(r * 9), 0), 2.6, 2300 + 170 * (int(r * 11) % 5), r), at=add(c, UP, -r), on=b)
    N.ball(k, c, r, {d: 1.0}, colour, 12, 8, tall=1.36)
    H.light(k, add(c, UP, r * .3), r * 2.3, k.limb(name + 'Light', L.pulse(.86, 1.10, 2100 + 130 * (int(r * 5) % 4)), at=add(c, UP, r * .3), on=b, face=True), H.LAMP)
    return b


def nest(k, c, r, W, seed=1):
    """a ring of driftwood and weed"""
    rnd = random.Random(seed)
    for i in range(3):
        p = [add(add(c, polar(r * (1 + rnd.uniform(-.07, .07)), 45 * j + 20 * i)), UP, 1.5 + 2.6 * i + rnd.uniform(-1, 1)) for j in range(8)]
        N.rope(k, p, 2.6 - .3 * i, W, closed=True, n=20, sides=6)
    for i in range(6):
        N.fronds(k, add(c, polar(r * 1.08, 60 * i + 11 * seed)), 'grass', r * .9, r * .5, W, (60 * i + 90,))


def hatchery():
    """Deepcoil Hatchery: the shell of a giant nautilus full of eggs, arms of the deep lie around it"""
    k = Kit('DeepcoilHatchery', spots(268, (110, 74, 50), (110, -74, 50), (-90, 60, 110), (210, 0, 0)), (-150, -150, 0, 158, 150, 200),
            ((660, -200, 400), (0, 0, 92), 31), MIDDLE, [bubbles('Bubbles', (66, 0, 14), 50, 12), motes('Motes', (0, 0, 40), 90, 6, 'gold', 24)])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    turn = -34.0                                                # the shell shows the player its side
    mid = polar(76, turn * .8)
    hole = [(mid[0] + 50 * math.cos(2 * math.pi * i / 14 + .2244), mid[1] + 54 * math.sin(2 * math.pi * i / 14 + .2244)) for i in range(14)]
    H.stage(k, circle(148, 14, 12.86), 0, 13, one, wall='ashlar', band='lotus', rim=2.2, high=8, floor=None)
    N.yard(k, circle(147, 14, 12.86), hole, 13, one)
    H.course(k, 'ashlar', hole[::-1], [(0, 1, None), (0, 13, None)], one)
    H.course(k, 'trim', hole, [(-2.4, 12.4, 1.0), (.4, 15.4, .5), (2.8, 13.2, 0)], one, 'gold', 90)
    water(k, 'Water', (mid[0], mid[1], 7.5), 52, path=hole, n=14)
    # the shell
    c = (-40, 0, 96)
    S = {part(k, 'Shell', (-30, 0, 13), 'up', .18, .44, high=190, late=.16, topple=((.2, 1, 0), -14)): 1.0}
    X = at(c, turn)
    M = lambda x, y, z=0.0: X(x, y, -z)                         # the way a snail stands: its mouth below
    mouth, r, look = N.nautilus(k, M, 96, S, 2.2, 1.06, True, 24, 18, 106, fat=.37)
    G = {part(k, 'Garden', (0, 0, 13), 'up', .30, .46, high=60, late=.42): 1.0}
    for i, (x, y, q) in enumerate(((-44, 40, 26), (-48, -42, 28), (-96, 24, 26), (-94, -26, 28), (-20, 52, 18), (-18, -54, 18), (-120, 0, 24))):
        N.boulder(k, (x, y, 10), q, G, 50 + i, 9, 5, .8)
    Z = at(mouth, turn)
    for i, a in enumerate((72, 24, -24, -72)):                  # a crown of horns over its mouth
        y, z = math.sin(math.radians(a)), math.cos(math.radians(a))
        N.horn(k, [Z(x, y * q, z * q) for x, q in ((-18, r * 1.0), (0, r * 1.18), (20, r * 1.46), (34, r * 1.86))], lambda f: 7.4 * (1 - f) ** .8 + .4, S, 10, 7)
    # eggs in it and around the pool
    glow(k, 'Hearth', Z(-20, 0, -8), 8.0, .80, next(iter(S)), 'egg', 1.3, 5.6, 2600)
    E = {part(k, 'Nests', (0, 0, 8), 'up', .56, .70, high=40, late=.44): 1.0}
    T0 = at((-40, 0, 0), turn)
    inside = [T0(x, y)[:2] + (z, q, 0) for x, y, z, q in ((36, 15, 17, 11), (40, -14, 16, 12.5), (56, 3, 13, 11.5), (62, 24, 13, 10), (60, -20, 13, 9.5))]
    for i, (x, y, z, q, e) in enumerate(inside + [(92, 74, 13, 13, 24), (30, -112, 13, 13, 24), (2, 92, 13, 15, 28)]):
        if e:
            nest(k, (x, y, z), e, E, i)
            for j in range(3):
                p = add((x, y, z + q * .9), polar(e * .42, 120 * j + 30 * i))
                egg(k, 'Egg%d%d' % (i + 1, j + 1), p, q * (.72 + .12 * j), E, .74 + .02 * i)
        else:
            egg(k, 'Egg%d' % (i + 1), (x, y, z + q), q, E, .72 + .02 * i)
    # the arms of the deep
    for i, (x, y, a, l, h, r_) in enumerate(((-52, 104, 40, 60, 112, 13), (-78, -96, -40, 66, 128, 13.5), (46, 116, 60, 42, 70, 8.5), (-14, -124, -60, 46, 80, 9))):
        t = k.limb('Arm%d' % (i + 1), L.size([(.40 + .04 * i, .02), (.62 + .04 * i, 1.0)]), L.lean((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0), None, [(0, 0), (.45, 24), (1, 70)], work=[(0, 0), (.3, -8), (.7, 5), (1, 0)]), L.move(None, [(.3, (0, 0, 0)), (1, (0, 0, -150))]), at=(x, y, 10))
        t2 = k.limb('ArmSway%d' % (i + 1), L.sway(polar(1, a), 2.8, 4700 + 300 * i, i * 1.3), at=(x, y, 10), on=t)
        N.curl(k, at((x, y, 6), a), l, h, r_, {t2: 1.0}, 1.35)
        N.boulder(k, (x, y, 8), r_ * 1.5, one, 60 + i, 8, 4, .6)
    # the perch of the couatls: a tree of coral with a nest
    T = {part(k, 'Perch', (-104, 74, 12), 'up', .52, .68, high=160, late=.12, topple=((1, .5, 0), 26)): 1.0}
    N.coral(k, (-104, 72, 12), 128, T, 71, 7.4, (.06, .10, 1), 2, 27, region='polypred')
    Y = {part(k, 'Trim', (0, 0, 13), 'up', .64, .76, high=60, late=.42): 1.0}
    for i, a in enumerate((38, -38, 98, -122, 150)):
        N.reef(k, polar(134, a, 11), 18, Y, 80 + i, ('grass', 'anemone', 'sponge', 'kelp') if i % 2 else ('grass', 'coral', 'seafan'))
    for i, s in enumerate((1, -1)):
        lamp(k, 'Lamp%d' % (i + 1), polar(140, 24 * s, 13), 58, Y, .86, 5.0, deg=24 * s)
        p = polar(128, 52 * s - 6, 13)
        N.horn(k, [add(p, UP, -3), add(p, UP, 40), add(p, UP, 78)], lambda f: 4.2 * (1 - .75 * f), Y, 5, 7)
        flag(k, 'Banner%d' % (i + 1), at(add(add(p, UP, 74), polar(3, 52 * s - 6)), 20 * s), 22, 46, Y)
    circles(k, 188)
    return k


# --------------------------------------------------------------------------- the towers
STRIKE = K.SEQS[:3] + (K.ATTACK,) + K.SEQS[3:]


def tower(kind):
    """Tidal Guardian: a worm of the deep that lives in a pool between tusks. Voltscale Guardian: an eel around a coil of
    bronze that gathers lightning"""
    first = kind == 'worm'
    k = Kit('TidalGuardian' if first else 'VoltscaleGuardian', spots(248 if first else 286, (44, 34, 40), (44, -34, 40), (-34, 34, 40), (84, 0, 0)), (-58, -58, 0, 58, 58, 220),
            ((560, -160, 330), (0, 0, 106 if first else 124), 30), SMALL, [bubbles('Bubbles', (0, 0, 16), 26, 6)] + ([] if first else [motes('Sparks', (0, 0, 214), 20, 12, 'blue', 20, 1.0, (4.0, 2.0, 1.0))]), STRIKE, -22.5)
    L = k.life
    how = lambda *a: a if first else (None, 0, 0)
    one = {part(k, 'Base', (0, 0, 0), *how('out', .04, .20), high=30, late=.55): 1.0}
    H.stage(k, circle(56, 8, 22.5), 0, 14, one, wall='stone', band='frieze', floor='stone', inner=circle(39, 8, 22.5), rim=2.2, high=8, R=60)
    H.course(k, 'ashlar', circle(39, 8, 22.5)[::-1], [(0, 4, None), (0, 14, None)], one)
    H.course(k, 'trim', circle(40, 8, 22.5), [(-1.8, 13.4, 1.0), (.4, 16.4, .5), (2.2, 14.2, 0)], one, 'gold', 90)
    water(k, 'Water', (0, 0, 9), 39, n=8, path=circle(39, 8, 22.5), t0=.20 if first else -1, t1=.30)
    whirl(k, 'Whirl', (0, 0, 10), 31, t0=.84 if first else -1, ms=9000)
    for i, a in enumerate((45, -45, 135, -135)):                # the tusks
        T = {part(k, 'Tusk%d' % (i + 1), polar(47, a, 12), *how('up', .22 + .04 * i, .42 + .04 * i), high=120, late=.20 + .04 * i, topple=((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0), -30)): 1.0}
        N.tusk(k, [polar(47, a, 8), polar(58, a, 40), polar(58, a, 76), polar(44, a, 104), polar(30, a, 114)], lambda f: 7.6 * (1 - f) ** .7 + .5, T, out=lambda f, a=a: add(polar(1, a), UP, .5), n=16, sides=9, shift=.12 * i)
        N.soft(k, 'gilt', T, lambda t, a=a: H.turned(t, 'x', polar(48.5, a, 0), [(10.5, 13, 0), (11, 16, 0), (9, 20, 0)], T, 10, None, 1.0))
    R = {part(k, 'Reef', (0, 0, 10), *how('up', .34, .48), high=40, late=.44): 1.0}
    for i, a in enumerate((20, 100, 190, 280)):
        N.boulder(k, polar(33, a, 6), 9 + i % 2 * 2, R, 90 + i, 8, 4, .8)
    N.reef(k, polar(48, 0, 13), 11, R, 91, ('grass', 'anemone'))
    N.reef(k, polar(49, 90, 13), 11, R, 92, ('grass', 'sponge'))
    N.reef(k, polar(49, -90, 13), 11, R, 93, ('grass', 'kelp'))
    N.coral(k, polar(49, 180, 12), 34, R, 94, 2.8, levels=2, region='polypred')
    if first:
        line = Line([(-4, 0, -6), (-12, 0, 34), (-14, 0, 78), (-6, 0, 122), (8, 0, 154), (28, 0, 172)], 80)
        u = k.limb('Worm', L.move([(.46, (0, 0, -210)), (.74, (0, 0, 8)), (.80, (0, 0, 0))], [(.10, (0, 0, 0)), (.70, (0, 0, -210)), (1, (0, 0, -230))]), L.size([(.44, 0.0), (.46, 1.0)], [(.70, 1.0), (.72, 0.0)]), at=(0, 0, 0))
        hit = [(0, (0,) * 6), (.22, (-3, -4, -4, -4, -4, -4)), (.40, (2, 4, 6, 8, 9, 7)), (.62, (1, 2, 3, 4, 4, 3)), (1, (0,) * 6)]
        bones = N.limbs(k, 'Worm', line, 6, u, 3.2, 3700, strike=hit, work=.8)
        N.bent(k, lambda t: N.serpent(t, line, shape((0, 17), (.3, 15.5), (.7, 13.5), (.92, 14.5), (1, 13)), {bones[0]: 1.0}, out=(-1, 0, .3), n=34, sides=14, comb=0, region='scalesviolet'), line, bones)
        N.bent(k, lambda t: N.crest(t, line, (-1, 0, .35), 14, lambda f: 12 * math.sin(math.pi * (.15 + .8 * f)), {bones[0]: 1.0}, 11, .22, .97, -.4), line, bones)
        top = bones[-1]
        e, d = line.at(1), line.way(1)
        X = place(e, d, UP)
        # its round mouth: four jaws like petals, rings of teeth
        for i in range(4):
            a = math.radians(45 + 90 * i)
            y, z = math.sin(a), math.cos(a)
            ax = N.way_(X, (0, z, -y))
            j = k.limb('Jaw%d' % (i + 1), L.lean(ax, work=[(0, 0), (.3, 10), (.6, -4), (1, 0)], extra={'Attack': [(0, 0), (.22, -16), (.38, 40), (.60, 10), (1, 0)]}), at=X(0, y * 10, z * 10), on=top)
            P = lambda x, r, t: X(x, r * math.sin(a + t), r * math.cos(a + t))
            rows, uvs = [], []
            for m in range(7):
                f = m / 6.0
                x, r_, w = 24 * f, 13 + 7 * math.sin(math.pi * .62 * f), .74 * (1 - f ** 2.2) + .04
                rows.append([P(x, r_, t * w) for t in (-1, -.5, 0, .5, 1)])
                uvs.append([A.uv('scalesviolet', .1 * f, .04 + .5 * abs(t)) for t in (-1, -.5, 0, .5, 1)])
            g = F.loft(rows, uvs, {j: 1.0}, False, 70)
            if sum(KB.dot(v, N.way_(X, (0, y, z))) for v in g.N) < 0:
                g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
            k.put('shells', g)
            back = g.copy()                                     # inside: red flesh
            back.P = [add(p, N.way_(X, (0, y, z)), -1.2) for p in back.P]
            back.T, back.N = [t[::-1] for t in back.T], [tuple(-c for c in v) for v in back.N]
            N.skinned(k, back, {j: 1.0}, 'corall')
            for q in (-.62, 0, .62):
                for x, l in ((8, 5.0), (15, 6.0)):
                    N.rod(k, [P(x, 17, q * .6), P(x + 2.5, 17 - l * 1.1, q * .5)], lambda f: 1.15 * (1 - .92 * f), {j: 1.0}, 'ivory', 1, 5, ends=False)
            N.horn(k, [P(20, 15, 0), P(27, 16, 0), P(32, 11, 0)], lambda f: 2.4 * (1 - .92 * f), {j: 1.0}, 4, 6)
        o = circle(13.5, 16)
        H.plate(k, 'work', inner(X, (1.5, 0, 0)), o, {top: 1.0}, lambda y, z: A.uv('maw', .5 + .49 * y / 13.5, .5 - .49 * z / 13.5), (0, 0))
        glow(k, 'Throat', X(6, 0, 0), 3.4, .82, top, 'violet', 1.3, 4.4)
        for i in range(6):                                      # feelers and eyes behind the jaws
            a = math.radians(60 * i + 30)
            y, z = math.sin(a), math.cos(a)
            N.horn(k, [X(-10, y * 13, z * 13), X(-14, y * 20, z * 20), X(-9, y * 27, z * 27), X(2, y * 30, z * 30)], lambda f: 2.6 * (1 - .92 * f), {top: 1.0}, 7, 6)
        for y, z in ((12.5, 5), (-12.5, 5), (9.5, 10.5), (-9.5, 10.5)):
            N.ball(k, X(-3, y, z), 2.5, {top: 1.0}, 'amber', 7, 5)
        circles(k, 78)
    else:
        leaves(k, 'OldWorm', (0, 0, 0), .02, .14, 120)
        C = {part(k, 'Coil', (0, 0, 6), 'up', .10, .36, high=190, late=.18, topple=((.4, 1, 0), 24)): 1.0}
        H.turned(k, 'ashlar', (0, 0, 0), [(27, 4, None), (24, 17, None)], C, 12, None, 1.5)
        N.lathe(k, (0, 0, 0), [(23, 16, 1.0), (19, 30, .5), (12, 40, .05)], C, 16, 'plates', 3)
        N.rod(k, [(0, 0, 36), (0, 0, 196)], 8.2, C, 'corall', 1, 12)
        for i in range(15):                                     # windings of copper
            N.flange(k, (0, 0, 48 + 7.4 * i), UP, 13.0 - .22 * i, C, 2.5, 'gilt' if i % 5 == 0 else 'corall', 14)
        N.lathe(k, (0, 0, 158), [(9, 0, 1.0), (22, 8, .6), (25, 14, .3), (20, 20, .02)], C, 18, 'plates', 2)
        N.flange(k, (0, 0, 172), UP, 26, C, 2.4, 'gilt', 18)
        for i in range(5):
            a = 72 * i + 36
            N.rod(k, [polar(21, a, 176), polar(31, a, 192), polar(30, a, 212), polar(19, a, 226)], lambda f: 2.4 * (1 - .8 * f), C, 'gilt', 9, 6, ends=False)
        c = (0, 0, 206)
        o = glow(k, 'Spark', c, 12.0, .52, 0, 'aqua', 1.3, 4.2, 1300)
        H.light(k, c, 56, k.limb('Aura', L.pulse(.86, 1.12, 900), at=c, on=o, face=True), mat='aura')
        rnd = random.Random(5)
        for i in range(7):                                      # lightning that jumps from the horns to the ball
            a = 72 * i + 36
            q = [polar(20, a, 226), polar(2, a, 212)] if i < 5 else [polar(30, a + 20, 176), polar(8, a, 200)]
            b = k.limb('Bolt%d' % (i + 1), K.Life.journey(L, [(0, 0, 0), (0, 0, .1)], 700 + 190 * i, .13 * i, [(0, 0.0), (.04, 1.0), (.10, .3), (.14, 1.0), (.22, 0.0), (1, 0.0)], 22), at=c, on=o)
            bolt(k, q[0], q[1], 3.6, {b: 1.0}, rnd)
        # the eel
        helix = [polar(24 - 5 * min(1, i / 60.0), 30 + 15 * i, 14 + 2.55 * i) for i in range(52)]
        line = Line([polar(37, -10, 5), polar(31, 12, 9)] + helix + [polar(22, 96, 152), polar(30, 60, 168), polar(40, 24, 182), polar(50, 6, 186)], 200)
        E = part(k, 'Eel', (0, 0, 10), 'up', .30, .56, high=0, on=next(iter(C)))
        N.serpent(k, line, shape((0, .8), (.12, 4.6), (.4, 7.4), (.8, 7.8), (1, 6.8)), {E: 1.0}, out=lambda f: add(polar(1, math.degrees(math.atan2(line.at(f)[1], line.at(f)[0]))), UP, .5 + 1.4 * max(0, f - .8) * 5), n=110, sides=9, comb=7.5, combs=30)
        h = k.limb('EelHead', L.sway((0, 0, 1), 5.0, 4100), at=line.at(.93), on=E)
        h2 = k.limb('EelBite', L.lean((0, 1, 0), extra={'Attack': [(0, 0), (.20, -16), (.38, 18), (1, 0)]}), at=line.at(.97), on=h)
        N.head(k, place(add(line.at(1), line.way(1), 5), add(line.way(1), UP, -.10)), 9.6, {h2: 1.0}, 24, comb=True)
        for i in range(3):
            t = .30 + .22 * i
            p, d, o_, s_ = line.frame(t, UP)
            N.flange(k, p, d, 9.6, {E: 1.0}, 1.6, 'gilt', 12)
    for i, a in enumerate((90, -90)):
        flag(k, 'Banner%d' % (i + 1), at(polar(57.5, a, 62), a), 19, 40, {part(k, 'Mast%d' % (i + 1), polar(54, a, 12), *how('up', .50, .62), high=50, late=.32): 1.0})
        N.horn(k, [polar(50, a, 10), polar(54, a, 40), polar(56, a, 64)], lambda f: 3.0 * (1 - .8 * f), R, 5, 6)
    return k


def bolt(k, p, q, w, W, rnd, n=5):
    """a flash of lightning from p to q: two strips of light that cross"""
    d = KB.unit(sub(q, p))
    x = KB.unit(KB.cross(d, (.3, .5, .8)))
    y = KB.cross(d, x)
    l = math.sqrt(sum(c * c for c in sub(q, p)))
    P = [p] + [add(add(add(p, d, l * i / n), x, rnd.uniform(-.14, .14) * l), y, rnd.uniform(-.14, .14) * l) for i in range(1, n)] + [q]
    u0, v0, u1, v1 = H.BEAM
    for s in (x, y):
        rows = [[add(c, s, -w), add(c, s, w)] for c in P]
        k.put('bolt', F.loft(rows, [[(u0, v1 - .001 - (v1 - v0) * .1), (u1, v1 - .001 - (v1 - v0) * .1)] for _ in rows], W, False, 80))


# --------------------------------------------------------------------------- the Drowned Market
def hull(k, X, long_, W, wide=40.0, deep=52.0, hole=None, n=16, m=9):
    """the fore part of a ship: its keel along the x axis of the place X, its bow at long_, broken off at 0; hole: (from, to)
    shares of its length and the lowest plank that is missing on its right side"""
    form = shape((0, 1.0), (.45, 1.02), (.72, .84), (.90, .46), (1, .03))
    lift = shape((0, 0.0), (.5, .02), (.8, .14), (1, .46))
    top = shape((0, .94), (.4, .92), (.7, 1.02), (1, 1.30))
    rnd = random.Random(9)
    P = lambda f, t: (long_ * f + long_ * .10 * t * f ** 3, wide * form(f) * math.sin(math.pi / 2 * t ** .62), deep * (lift(f) + (top(f) - lift(f)) * t ** 1.25))
    for s in (1, -1):
        for j in range(m):                                      # plank by plank
            t0, t1 = j / float(m), (j + 1) / float(m)
            start = rnd.choice((0.0, 0.0, .04, .09)) if j else 0.0
            spans = [(start, 1.0)]
            if hole and s < 0 and j >= hole[2] and j < m - 1:
                spans = [(start, hole[0] + rnd.uniform(-.03, .03)), (hole[1] + rnd.uniform(-.03, .03), 1.0)]
            for a, b in spans:
                c = max(2, int(n * (b - a)))
                fs = [a + (b - a) * i / c for i in range(c + 1)]
                out = lambda f, t, d: (P(f, t)[0], s * (P(f, t)[1] + d), P(f, t)[2])
                v0 = (j * 2 + (s > 0)) % 5 / 5.0
                for d, side in ((1.4, 1), (-1.4, -1)):
                    rows = [[X(*out(f, t0, d + .9)), X(*out(f, t1, d - .5))] for f in fs]
                    uvs = [[(long_ * f / 90.0 + .37 * j, v0 + .19), (long_ * f / 90.0 + .37 * j, v0 + .012)] for f in fs]
                    # the strip repeats along the ship: cut it at whole numbers
                    marks = sorted(set([round(u[0][0], 5) for u in uvs] + [float(q) for q in range(int(math.ceil(uvs[0][0][0])), int(uvs[-1][0][0]) + 1)]))
                    R_, U_ = [], []
                    for u in marks:
                        f = (u - .37 * j) * 90.0 / long_
                        R_.append([X(*out(f, t0, d + .9)), X(*out(f, t1, d - .5))])
                        U_.append([(u, v0 + .19), (u, v0 + .012)])
                    g = F.loft(R_, U_, W, False, 40)
                    y = N.way_(X, (0, s * side, 0))
                    if sum(KB.dot(v, y) for v in g.N) < 0:
                        g.T, g.N = [t[::-1] for t in g.T], [tuple(-c_ for c_ in v) for v in g.N]
                    N.folded(k, 'work', g, 'wood')
    for f in (0.02, .20, .40, .60, .78):                        # its ribs
        q = [X(*((P(f, t)[0], s * (P(f, t)[1] - 2.6), P(f, t)[2]))) for s, ts in ((-1, [1.10, .8, .5, .2, .04]), (1, [.04, .2, .5, .8, 1.10])) for t in ts]
        N.spar(k, q, 2.6, W, 14, 6)
    for s in (1, -1):                                           # the rail
        N.spar(k, [X(P(f, 1)[0], s * P(f, 1)[1], P(f, 1)[2] + 1.4) for f in (0, .2, .4, .6, .8, .92, 1.0)], 2.6, W, 12, 6)
    N.spar(k, [X(P(f, 0)[0], 0, P(f, 0)[2] - 1.5) for f in (0, .3, .6, .8, .92, 1.0)] + [X(P(1, t)[0] + 1, 0, P(1, t)[2]) for t in (.3, .6, 1.06)], 4.0, W, 18, 7)
    return P


def market():
    """Drowned Market: the bow of a ship that the sea has given back, what was in its hold lies for sale under the torn sail"""
    k = Kit('DrownedMarket', spots(256, (110, 70, 50), (110, -70, 50), (-60, 60, 110), (210, 0, 0)), (-150, -150, 0, 158, 150, 170),
            ((640, -190, 380), (0, 0, 78), 31), MIDDLE, [motes('Motes', (40, 0, 40), 80, 5, 'gold', 22), bubbles('Bubbles', (-40, 96, 14), 30, 5)])
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    H.stage(k, circle(146, 14, 12.86), 0, 11, one, wall='ashlar', band='frieze', rim=2.0, high=7, R=148)
    HL.stairs(k, 172, 143, 0, 11, 34, 2, one, wall=8, carpet=15)
    H.runner(k, at(), [(143, 11.7), (66, 11.7)], 15, one)
    # the ship
    S = {part(k, 'Ship', (-40, 0, 11), 'out', .16, .40, high=150, late=.24): 1.0}
    def X(x, y, z=0.0):                                         # it lies on its side a little, its bow a little higher
        y, z = y * math.cos(.16) + z * math.sin(.16), z * math.cos(.16) - y * math.sin(.16)
        return inner(at((-46, 96, 9), -90), (0, 0, 0), 0, 1.0, 7)(x, y, z)
    P = hull(k, X, 206, S, 46, 74, (.26, .56, 4))
    # its deck
    rows = [[X(P(f, .74)[0], -P(f, .74)[1] + 1, P(f, .74)[2]), X(P(f, .74)[0], P(f, .74)[1] - 1, P(f, .74)[2])] for f in (.02, .16, .30, .44, .58, .72, .86, .95)]
    g = F.loft(rows, [[(.24 * i, .02), (.24 * i, .98)] for i in range(len(rows))], S, False, 40)
    if sum(v[2] for v in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
    g.UV = [A.uv('wood', min(1.0, u * .59), v) for u, v in g.UV]
    k.put('work', g)
    # figurehead: a serpent of gold that the Naga have set there
    e = X(P(1, 1)[0] + 4, 0, P(1, 1)[2] + 4)
    f_ = N.way_(X, (1, 0, 0))
    q = [add(add(e, f_, x), UP, z) for x, z in ((-22, -34), (-4, -14), (8, 10), (10, 30), (20, 42))]
    N.skin(k, Line(q[::-1]), shape((0, 7.4), (.5, 7.0), (1, 3.0)), S, 'scales', out=add(f_, UP, .2) and tuple(-c for c in f_), n=14, sides=9)
    N.crest(k, Line(q[::-1]), tuple(-c for c in f_), 6.6, lambda f: 9 * math.sin(math.pi * (f * .8 + .15)), S, 6, .02, .8)
    N.head(k, place(add(q[-1], f_, 6), add(f_, UP, -.12)), 8.6, S, 26)
    # mast and sail
    M = {part(k, 'Mast', (-40, 26, 40), 'up', .40, .54, high=190, late=.14, topple=((1, .2, 0), -34)): 1.0}
    foot, tip = (-46, 26, 24), (-30, 14, 188)
    N.spar(k, [foot, tip], lambda f: 5.4 - 2.0 * f, M, 3, 9)
    for z in (.30, .62, .86):
        N.flange(k, mix(foot, tip, z), sub(tip, foot), 6.0, M, 1.6, 'steel', 10)
    y0, y1 = (-26, -62, 148), (-40, 92, 160)
    N.spar(k, [y0, y1], lambda f: 2.4 + 1.4 * math.sin(math.pi * f), M, 3, 7)
    b = k.limb('Sail', L.sway((0, 1, 0), 2.2, 4300), at=mix(y0, y1, .5), on=next(iter(M)))
    rows, uvs = [], []                                          # it hangs from the yard forwards over the counter
    for i in range(9):
        f = i / 8.0
        a, c = mix(y0, y1, .04 + .92 * f), (16 + 5 * math.sin(3 * f), -72 + 150 * f, 92 + 6 * math.cos(5 * f))
        row = []
        for j in range(9):
            t = j / 8.0
            p = mix(a, c, t)
            row.append((p[0], p[1], p[2] - 20 * math.sin(math.pi * t) * (.7 + .3 * math.sin(math.pi * f))))
        rows.append(row)
        uvs.append([A.uv('sail', .02 + .96 * f, .02 + .96 * j / 8.0) for j in range(9)])
    g = F.loft(rows, uvs, {b: 1.0}, False, 80)
    if sum(v[2] for v in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
    top = next(iter(M))
    g.W = [({b: 1 - w, top: w} if 0 < w < 1 else {b: 1.0} if w <= 0 else {top: 1.0}) for w in [max(0.0, min(1.0, 1 - (p[0] + 34) / 24.0)) * max(0.0, 1.0) if p[0] < -8 else max(0.0, min(1.0, (p[0] + 2) / 20.0)) for p in g.P]]
    k.put('cloth', g)
    for i, (x, y, z) in enumerate(((16, -73, 97), (18, 79, 93))):
        pole(k, (x, y, 11), z - 11, 3.2, M)
    N.rope(k, [(16, -73, 97), (20, 3, 88), (18, 79, 93)], 1.1, M, n=10)
    N.rope(k, [y0, (-20, -96, 80), (-14, -128, 12)], 1.0, M, n=6)
    N.rope(k, [tip, (0, 60, 122), (18, 79, 93)], 1.0, M, n=6)
    for i, (y, z) in enumerate(((-73, 82), (79, 78))):
        N.chain(k, (20, y, z + 12), (20, y, z + 4), M, 3, .5, 0, 'steel')
        glow(k, 'Lantern%d' % (i + 1), (20, y, z), 4.6, .84, top, 'amber', 1.2, 4.0)
    # the counter with the wares
    C = {part(k, 'Wares', (40, 0, 11), 'up', .52, .68, high=60, late=.38): 1.0}
    for i in range(5):
        N.plank(k, (38 + 6.6 * i, -62, 33), (38 + 6.6 * i, 60, 33), 6.0, 2.4, C, UP, i, 3)
    for y in (-52, 0, 50):
        N.lathe(k, (52, y, 11), [(10, 0, 1.0), (12, 10, .5), (10, 21, 0)], C, 10, 'staves', 2)
    for i, (y, kind) in enumerate(((-52, 'corall'), (-41, 'aqua'), (46, 'verdigris'), (56, 'orchid'))):
        N.jar(k, (50 + 4 * (i % 2), y, 34), 20 + 3 * (i % 3), C, kind)
    N.heap(k, (52, -20, 34.4), 13, C, 'pearls', .5)
    N.heap(k, (50, 12, 34.4), 14, C, 'coins', .5)
    N.nautilus(k, at((54, 32, 43), 40), 9, C, 1.9, per=10, sides=8)
    for i, (x, y, a) in enumerate(((94, -58, 24), (98, 60, -20), (74, -98, 60))):
        N.chest(k, at((x, y, 11), a), 16, 10, 13, C, full=('coins', 'pearls', 'coins')[i])
    N.trident(k, inner(at((10, 98, 11), 20), (0, 0, 0), 0, 1.0, 8), 78, C, 10, 1.3)
    N.trident(k, inner(at((16, 110, 11), 30), (0, 0, 0), 0, 1.0, 14), 70, C, 9, 1.2)
    N.fan(k, inner(at((4, 118, 11), 40), (0, 0, 0), 0, 1.0, 24), 15, 26, C, 11, .2, .04, 'orchid', 'gilt', 1.0, 6, 3)
    Y = {part(k, 'Trim', (0, 0, 11), 'up', .64, .76, high=60, late=.42): 1.0}
    for i, (x, y, r, l, a, up) in enumerate(((-6, -112, 12, 27, 0, True), (18, -118, 12, 27, 0, True), (6, -128, 11, 25, 30, False), (104, -88, 10, 23, 60, False))):
        if up:
            N.cask(k, place((x, y, 11 + l / 2.0), (0, 0, 1), (1, 0, 0)), r, l, Y)
        else:
            N.cask(k, at((x, y, 11 + r), a), r, l, Y)
    N.crate(k, at((-26, -116, 11), 14), 24, 24, 21, Y)
    N.crate(k, at((-24, -114, 32), 34), 17, 17, 15, Y)
    N.crate(k, at((112, 86, 11), 28), 22, 22, 19, Y)
    N.jar(k, (98, 94, 11), 28, Y, 'corall')
    N.jar(k, (86, 104, 11), 24, Y, 'aqua')
    N.fronds(k, (-4, -104, 38), 'net', 40, 34, Y, (0,), 0, False)
    for i, (x, y, s) in enumerate(((-96, 86, 24), (-110, 30, 20), (-112, -40, 22), (-86, -96, 20))):
        N.boulder(k, (x, y, 8), s, Y, 100 + i, 9, 5, .8)
        N.reef(k, (x + 6, y + (14 if y > 0 else -14), 8), 18, Y, 110 + i, ('grass', 'anemone', 'kelp') if i % 2 else ('grass', 'seafan', 'sponge'))
    N.coral(k, (-114, 58, 9), 74, Y, 120, 5.0, levels=3, region='polypviolet')
    N.coral(k, (-108, -72, 9), 60, Y, 121, 4.4, levels=2, region='polypgold')
    for i, s in enumerate((1, -1)):
        lamp(k, 'Lamp%d' % (i + 2), polar(136, 26 * s, 11), 62, Y, .86 + .01 * i, 5.4, deg=26 * s, region='amber')
    flag(k, 'Banner1', at(add(mix(foot, tip, .93), (6, 0, 0)), 0), 24, 52, M)
    circles(k, 184)
    return k


# --------------------------------------------------------------------------- the Statue of Azshara
def queen(k, figure, s, foot, W, lean=0.0):
    """Azshara as the deep has made her: her body rises out of a wreath of tentacles. figure: (marble, gold, hands) of
    hb_statue.queen, s: how tall she would be on her feet"""
    body, gold, hands = figure
    cut = .40                                                   # below her hips are the arms of the deep
    for g, reg in ((body, 'lagoon'), (gold, 'gilt')):
        g = g.copy()
        keep = [t for t in g.T if max(g.P[i][2] for i in t) > cut]
        use = sorted(set(i for t in keep for i in t))
        new = {i: j for j, i in enumerate(use)}
        g.P, g.N, g.UV, g.W = [g.P[i] for i in use], [g.N[i] for i in use], [g.UV[i] for i in use], [g.W[i] for i in use]
        g.T = [tuple(new[i] for i in t) for t in keep]
        z0 = cut * s
        g.P = [(foot[0] + x * s, foot[1] + y * s, foot[2] + z * s - z0 * .0) for x, y, z in g.P]
        N.skinned(k, g, W, reg)
    return tuple(foot[i] + hands[i] * s for i in range(3))


def azshara(figure):
    """Statue of Azshara: the queen above the waters, a light in her hands"""
    k = Kit('StatueOfAzshara', spots(244, (46, 34, 40), (46, -34, 40), (-34, 34, 40), (90, 0, 0)), (-62, -62, 0, 62, 62, 210),
            ((520, -150, 320), (0, 0, 104), 30), SMALL, [motes('Motes', (0, 0, 40), 34, 7, 'aqua', 30)])
    L = k.life
    one = {part(k, 'Base', (0, 0, 0), 'out', .04, .20, high=30, late=.55): 1.0}
    H.stage(k, circle(62, 8, 22.5), 0, 13, one, wall='stone', band='frieze', floor='stone', inner=circle(46, 8, 22.5), rim=2.2, high=8, R=64)
    H.course(k, 'ashlar', circle(46, 8, 22.5)[::-1], [(0, 3, None), (0, 13, None)], one)
    H.course(k, 'trim', circle(47, 8, 22.5), [(-1.8, 12.4, 1.0), (.4, 15.4, .5), (2.2, 13.2, 0)], one, 'gold', 90)
    water(k, 'Water', (0, 0, 8), 46, n=8, path=circle(46, 8, 22.5))
    P = {part(k, 'Plinth', (0, 0, 6), 'up', .18, .34, high=60, late=.46): 1.0}
    H.turned(k, 'stone', (0, 0, 0), [(32, 4, None), (29, 18, None)], P, 12, None, 2)
    H.turned(k, 'trim', (0, 0, 0), [(28.6, 17, 1.0), (31, 27, .5), (34, 36, .04)], P, 18, 'lotus', .5625, crease=60)
    H.turned(k, 'trim', (0, 0, 0), [(33.4, 35.4, 1.0), (36, 37.4, .5), (31, 39, 0)], P, 18, 'gold', 1.0, crease=50)
    N.disc(k, (0, 0, 38.8), 31.4, P, 18)
    N.eye_(k, inner(at((30, 0, 22)), (0, 0, 0), 0, 1.0, -14), 10.5, P)
    S = {part(k, 'Queen', (0, 0, 38), 'up', .32, .60, high=170, late=.18, topple=((0, 1, 0), 26)): 1.0}
    s = 148.0
    hands = queen(k, figure, s, (0, 0, 12), S)
    # the arms of the deep under her
    for i in range(9):
        a = 40 * i + 20
        m = .9 + .16 * (i % 3)
        q = [(0 + 3 * math.cos(math.radians(a)), 3 * math.sin(math.radians(a)), 84), polar(12, a, 68), polar(20, a + 6, 52), polar(28 * m, a + 14, 42), polar(37 * m, a + 26, 40 + 3 * (i % 2)), polar(39 * m, a + 44, 48 + 5 * (i % 3)), polar(33 * m, a + 56, 56 + 5 * (i % 3)), polar(29 * m, a + 48, 52 + 5 * (i % 3))]
        N.skin(k, Line(q), shape((0, 7.0), (.35, 7.4), (.65, 4.6), (1, .7)), S, 'scales', out=lambda f, a=a: add(polar(1, a), UP, .6 + f), n=22, sides=8)
    N.soft(k, 'gilt', S, lambda t: H.turned(t, 'x', (0, 0, 0), [(15.5, 70, 0), (16.5, 74, 0), (13, 79, 0)], S, 14, None, 1.0, crease=50))
    c = add(hands, (-4, 0, 9))
    glow(k, 'Light', c, 8.4, .82, 0, 'aqua', 1.4, 4.6, 2600)
    HL.halo_ring(k, 'Ring', c, (.25, .1, 1), 15.5, 1.3, .84, 0, 1, 4, stones=3, blue=True)
    X = inner(at((-15, 0, 88)), (0, 0, 0), 0, 1.0, 8)
    N.fan(k, X, 42, 62, S, 13, .10, .03, 'fan', 'orchid', 1.6, 8, 4)     # the shell behind her
    Y = {part(k, 'Trim', (0, 0, 13), 'up', .60, .74, high=50, late=.42): 1.0}
    for i in range(4):
        a = 90 * i + 45
        torch(k, 'Torch%d' % (i + 1), polar(54, a, 13), Y, .84 + .01 * i, 5.2, 20)
    for i in range(4):
        N.reef(k, polar(54, 90 * i, 11), 11, Y, 130 + i, (('grass', 'anemone'), ('grass', 'kelp'), ('grass', 'sponge'), ('grass', 'coral'))[i])
    circles(k, 84)
    return k


# --------------------------------------------------------------------------- the Altar of the Depths
def coils(k, X, R, s, W, region, a0=-150.0, a1=58.0, r=9.6):
    """a serpent of the deep that lies in a ring in the y-z plane of the place X, on the side s; its head comes forwards at the top"""
    P = lambda a, q, x=0.0: X(x, s * q * math.cos(math.radians(a)), q * math.sin(math.radians(a)))
    n = 26
    q = [P(a0 + (a1 - a0) * i / n, R + (5.0 * (1 - i / 6.0) if i < 6 else 0.0), -9.0 * max(0.0, 1 - i / 7.0)) for i in range(n + 1)]
    q += [P(a1 + 11, R + 5, 5), P(a1 + 18, R + 7, 15), P(a1 + 19, R + 3, 26)]
    line = Line(q[::-1], 220)
    out = lambda f: add(KB.unit(sub(line.at(f), X(0, 0, 0))), way(X, 1, 0), .35 if f < .12 else .0)
    N.serpent(k, line, shape((0, r * .72), (.10, r * .92), (.45, r), (.75, r * .74), (1, r * .08)), W, out=out, n=54, sides=9, comb=r * 1.05, combs=26, region=region)
    e = q[-1]
    d = KB.unit(add(tuple(-c for c in line.way(0)), UP, -.35))
    N.head(k, place(add(e, d, r * .55), d, add(UP, way(X, 1, 0), .4)), r * 1.16, W, 27, region=region, comb=True)
    return line


def altar(found=None):
    """Altar of the Depths: the empress of jade and gold before a gate of water, which two serpents of the deep hold in their coils;
    who was called comes out of it. found: rf_naga.statue()"""
    import rf_naga
    shapes, pics, light = found or rf_naga.statue()
    k = Kit('AltarOfTheDepths', spots(268, (96, 66, 50), (96, -66, 50), (-70, 64, 90), (190, 0, 0)), (-138, -138, 0, 144, 138, 236),
            ((610, -190, 360), (0, 0, 112), 31), MIDDLE, [motes('Motes', (0, 0, 36), 72, 10, 'aqua', 32), bubbles('Bubbles', (10, 0, 24), 70, 10)])
    for t, (path, _) in pics.items():
        k.wear(t, path, 0x10 if t != 'head' else 0x0, 1 if t == 'crest' else 0)
    L = k.life
    one = {part(k, 'Ground', (0, 0, 0), 'out', .02, .16, high=40, late=.62): 1.0}
    H.stage(k, circle(140, 24, 7.5), 0, 14, one, wall='stone', band='frieze', R=144, rim=2.4, high=8)
    H.stage(k, circle(110, 24, 7.5), 14, 28, one, wall='ashlar', floor='stone', inner=circle(88, 24, 7.5), band='lotus', rim=2.2, high=9)
    H.turned(k, 'trim', (0, 0, 0), [(90.5, 27.4, 1.0), (89, 30.0, .6), (86, 29.4, .3), (86, 21, 0)], one, 24, 'gold', 4.0, crease=50)
    HL.stairs(k, 168, 137, 0, 14, 30, 3, one, wall=8, carpet=14)
    HL.stairs(k, 128, 108, 14, 28, 26, 3, one, wall=7, carpet=14, post=None)
    H.runner(k, at(), [(137, 14.7), (128, 14.7)], 14, one)
    water(k, 'Water', (0, 0, 24), 87, n=24, t0=.16, t1=.26)
    whirl(k, 'Whirl', (0, 0, 25.2), 84, ms=17000)
    B = {part(k, 'Bridge', (0, 0, 20), 'out', .18, .26, high=20, late=.50): 1.0}
    H.course(k, 'stone', box(40, -18, 96, 18), [(0, 16, None), (0, 28.6, None)], B)
    H.course(k, 'trim', box(40, -18, 96, 18), [(-.4, 28.0, 1.0), (1.6, 29.4, .6), (.6, 31, .3), (-2.4, 30.4, 0)], B, 'gold', 90.0)
    k.put('paving', K.flat([(40, -17, 30.2), (96, -17, 30.2), (96, 17, 30.2), (40, 17, 30.2)], [(0, 0), (.5, 0), (.5, .27), (0, .27)], B, UP))
    H.runner(k, at(), [(108, 30.8), (60, 30.8)], 13, B)
    # the island: two steps of stone, the upper one a shell
    I = {part(k, 'Island', (0, 0, 20), 'up', .20, .32, high=60, late=.40): 1.0}
    H.turned(k, 'stone', (0, 0, 0), [(66, 18, None), (62, 33, None)], I, 24, None, 4)
    H.turned(k, 'trim', (0, 0, 0), [(62, 32, 1.0), (64.4, 34.4, .5), (59, 36.4, 0)], I, 24, 'gold', 3.0, crease=50)
    H.lid(k, (0, 0, 36.0), 60, I, 'rose', 24)
    H.turned(k, 'trim', (-3, 0, 0), [(47, 35, 1.0), (50, 41, .55), (53, 48, .04)], I, 24, 'lotus', 1.0, crease=60)
    H.turned(k, 'trim', (-3, 0, 0), [(52.6, 47.4, 1.0), (55, 49.4, .5), (50, 51, 0)], I, 24, 'gold', 2.0, crease=50)
    N.disc(k, (-3, 0, 50.8), 50.4, I, 24)
    N.eye_(k, inner(at((54, 0, 43)), (0, 0, 0), 0, 1.0, -10), 7.5, I)
    # the gate: water that turns in a ring of gold, in the coils of two serpents
    c, R = (-66.0, 0.0, 112.0), 70.0
    G_ = {part(k, 'Gate', (-66, 0, 24), 'up', .30, .54, high=230, late=.12, topple=((0, 1, 0), -30)): 1.0}
    X = at(c)
    q = [add(add(c, (0, 1, 0), (R - 13) * math.cos(2 * math.pi * i / 32)), UP, (R - 13) * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    H.gild(k, q, 3.4, G_, out=lambda f: (0, math.cos(2 * math.pi * f), math.sin(2 * math.pi * f)), n=44, closed=True, wide=1.7)
    for i in range(12):
        a = math.radians(30 * i + 15)
        o = (0, math.cos(a), math.sin(a))
        H.gem(k, add(add(c, o, R - 13), (1, 0, 0), 3.0), add(add(c, o, R - 13), (1, 0, 0), 7.4), 3.0, G_, i + 3, 5, blue=i % 2 == 0)
    K.disc(k, 'water', add(c, (1, 0, 0), -2.0), R - 12, G_, 28, 84.0, (1, 0, 0), (0, 0, 1))
    K.disc(k, 'water', add(c, (1, 0, 0), -3.0), R - 12, G_, 28, 84.0, (-1, 0, 0), (0, 0, 1))
    K.disc(k, 'veil', add(c, (1, 0, 0), 2.0), R - 13, G_, 28, 60.0, (1, 0, 0), (0, 0, 1))
    on = next(iter(G_))
    a = k.limb('GateLight', L.size([(.60, 0.0), (.70, 1.0)], [(0, 1.0), (.18, 0.0)], work=[(0, 1.0), (.5, 1.10), (1, 1.0)]), at=c, on=on)
    b = k.limb('GateTurn', L.turning(9000, 1, (1, 0, 0)), at=c, on=a)
    H.runes(k, add(c, (1, 0, 0), 4.0), R - 14, {b: 1.0}, (1, 0, 0))
    H.light(k, add(c, (1, 0, 0), 6.0), 74, k.limb('GateGlow', L.pulse(.90, 1.10, 3300), at=add(c, (1, 0, 0), 6.0), on=a, face=True), mat='aura')
    coils(k, X, R, 1, G_, 'scales')
    coils(k, X, R, -1, G_, 'scalesviolet')
    p = add(c, UP, R + 27)
    glow(k, 'Tidestone', add(p, (1, 0, 0), 20), 11.0, .82, on, 'pearl', 1.3, 3.8, 2600)
    HL.halo_ring(k, 'Ring', add(p, (1, 0, 0), 20), (.30, .10, 1), 19, 1.5, .84, on, 1, 4, stones=4, blue=True)
    # the empress, the light of the deep on her staff
    s, foot = .60, (24, 0, 50.6)
    S = {part(k, 'Empress', (6, 0, 50), 'up', .38, .60, high=170, late=.20, topple=((0, 1, 0), 26)): 1.0}
    for t, g in shapes.items():
        g = KB.moved(g, KB.shift((0, 0, 0), foot, s))
        g.W = [dict(S) for _ in g.P]
        k.put(t, g)
    glow(k, 'Orb', tuple(foot[i] + light[i] * s for i in range(3)), 7.0, .84, next(iter(S)), 'aqua', 1.4, 4.2, 2600)
    # two young hydras rise out of the water, it runs from their mouths
    for i, t in enumerate((1, -1)):
        Y = at((-26, 77 * t, 20), -10 * t)
        T = {part(k, 'Hydra%d' % (i + 1), Y(0, 0, 0), 'up', .40 + .04 * i, .60 + .04 * i, high=110, late=.24): 1.0}
        z = [Y(-4, 0, -4), Y(-10, 0, 16), Y(-8, 0, 38), Y(2, 0, 56), Y(14, 0, 64), Y(23, 0, 62)]
        line = Line(z[::-1], 90)
        reg = ('scalesviolet', 'scales')[i]
        N.serpent(k, line, shape((0, 5.8), (.3, 6.8), (.8, 8.0), (1, 8.4)), T, out=lambda f, Y=Y: add(way(Y, -1, 0), UP, .25), n=20, sides=8, comb=8.5, combs=9, region=reg)
        d = KB.unit(add(way(Y, 1, 0), UP, -.18))
        N.head(k, place(add(z[-1], d, 3.4), d, UP), 7.2, T, 34, region=reg, comb=True)
        m = add(add(z[-1], d, 15.0), UP, -2.0)
        f = k.limb('Jet%d' % (i + 1), L.size([(.80, 0.0), (.805, (1, 1, .05)), (.86, 1.0)], [(.08, 1.0), (.20, 0.0)]), at=m, on=0)
        H.falls(k, [m, add(add(m, d, 7), UP, -8), add(add(m, d, 11), UP, -28), add(add(m, d, 13), UP, 25.0 - m[2] - d[2] * 13)], lambda q: 3.4 + 2.8 * q, {f: 1.0}, add(way(Y, 1, 0), UP, .3), 6)
    # shells on pillars, banners in the player's colour between them
    C = {part(k, 'Shells', (0, 0, 14), 'up', .28, .48, high=130, late=.28): 1.0}
    deg = (97, 121, 145, 215, 239, 263)
    high = lambda a: 62 + 26 * math.sin(math.radians((min(a, 360 - a) - 80) * 1.1)) ** 1.0
    for i, a in enumerate(deg):
        h = high(a)
        X_ = at(polar(124, a, 14), a + 180)
        pillar(k, polar(124, a, 14), h * .62, 6.6, C, top=None)
        for s_ in (1, -1):
            N.horn(k, [X_(0, s_ * 4, h * .60), X_(1, s_ * 13, h * .74), X_(3, s_ * 16, h * .96), X_(6, s_ * 10, h * 1.16)], lambda f: 4.0 * (1 - f) ** .8 + .3, C, 9, 7)
        N.fan(k, inner(X_, (2, 0, h * .62), 0, 1.0, 12), 19, 34, C, 11, .14, .035, 'fan', 'orchid', 1.3, 6, 4)
        N.ball(k, X_(6, 0, h * .66), 4.2, C, 'pearl', 9, 6)
        if i % 3 < 2:
            b_, h1 = deg[i + 1], high(deg[i + 1])
            N.chain(k, polar(122, a, 14 + h * .52), polar(122, b_, 14 + h1 * .52), C, 9, 1.1, 12, 'gilt')
            m = (a + b_) / 2.0
            flag(k, 'Banner%d' % (i + 1), at(polar(121, m, 14 + (h + h1) * .26 - 9), m + 180), 24, 40, C)
    Y = {part(k, 'Trim', (0, 0, 14), 'up', .66, .76, high=60, late=.40): 1.0}
    for i, a in enumerate((33, -33, 72, -72)):
        torch(k, 'Torch%d' % (i + 1), polar(124, a, 14), Y, .80 + .02 * i, 8.4, 30)
    for i, a in enumerate((52, -52, 85, -85)):
        N.reef(k, polar(128, a, 12), 15, Y, 150 + i, (('grass', 'anemone', 'kelp'), ('grass', 'coral', 'sponge'))[i % 2])
    for i, a in enumerate((110, -110, 160, -160)):
        N.coral(k, polar(136, a, 10), 44, Y, 160 + i, 3.2, levels=2, region=('polypred', 'polypviolet')[i % 2])
    circles(k, 176)
    return k


# --------------------------------------------------------------------------- the halls
def turret(k, c, r, h, W, tone='teal', n=10, blue=False, gores=6, windows=4, roof=1.62, high=1.35, first=0.0, tip=1.5, base=True, band='frieze'):
    """a round tower under a roof of shells; returns the height of its tip"""
    x, y, z = c
    if base:
        H.turned(k, 'stone', (x, y, 0), [(r * 1.22, z - 2, None), (r * 1.16, z + h * .10, None)], W, n, None, 1)
        H.turned(k, 'trim', (x, y, 0), [(r * 1.18, z + h * .10 - 1, 1.0), (r * 1.20, z + h * .10 + 1.4, .5), (r * .98, z + h * .10 + 2.6, 0)], W, n, 'gold', .5, crease=50)
    H.turned(k, 'stone', (x, y, 0), [(r * 1.0, z + (h * .10 if base else 0), None), (r * .93, z + h * .55, None), (r * .95, z + h, None)], W, n, None, 1)
    H.entablature(k, circle(r * .97, n, 0, (x, y)), z + h - r * .20, W, max(4.0, r * .34), .8, cap=1.5, region=band)
    for i in range(windows):
        a = first + 360.0 * i / windows
        if math.cos(math.radians(a)) < -.55:                    # nobody sees it from behind
            continue
        q = min(h * .46, r * 2.0)
        N.window(k, at((x + r * .955 * math.cos(math.radians(a)), y + r * .955 * math.sin(math.radians(a)), z + h * .30), a), r * .30, q, W, n=6, bead=.8, blue=blue)
    t = z + h + r * .14
    N.pagoda(k, (x, y, t), r * roof, r * high, W, r * .20, gores, .17, .12, 2, 4, first + 180.0 / gores, tone=tone, edge=max(.8, r * .055), horn_=1.0, rings=6, round_=5)
    return N.spire(k, (x, y, t + r * high * .96), r * tip, r * .34, W, 'pearl', bone=next(iter(W)), size=r * .22, few=True, twist=1.0)


def spout(k, name, a, r0, z0, r1, z1, W, on=0, t0=.70, wide=9.0, size=6.0):
    """a serpent's head of bronze in a wall from which water falls"""
    p = polar(r0, a, z0)
    N.head(k, place(add(p, polar(size * .4, a)), polar(1, a, -.10)), size, W, 40, 1, False, region='bronze', few=True)
    f = k.limb(name, k.life.size([(t0, 0.0), (t0 + .01, (1, 1, .05)), (t0 + .06, 1.0)] if t0 >= 0 else None, [(.10, 1.0), (.22, 0.0)]), at=p, on=on)
    d = r1 - r0
    H.falls(k, [polar(r0 + size * 1.6, a, z0 - size * .1), polar(r0 + size * 1.6 + d * .45, a, z0 - (z0 - z1) * .22), polar(r1, a, z1)], lambda q: wide * (.55 + .45 * q), {f: 1.0}, polar(1, a, .25), 5)


def palace(tier):
    """Temple of Tides: a temple in a moat, a serpent winds around its pillar to a great pearl. Queen's Court: the pillar has
    given way to a tower before a throne of shell, two towers guard it. Eternal Palace: the tower has grown to the height
    of a cliff, turrets hang from it, a serpent of the deep lies around it, a crown of horns holds a star of the sea"""
    two, three = tier > 1, tier > 2
    top = (400, 556, 700)[tier - 1]
    k = Kit(('TempleOfTides', 'QueensCourt', 'EternalPalace')[tier - 1], spots(top, (150, 110, 50), (150, -110, 50), (-120, 90, 60), (250, 0, 0)), (-190, -190, 0, 200, 190, (300, 420, 460)[tier - 1]),
            (((940, -240, 420), (0, 0, 178), 30), ((1140, -296, 500), (0, 0, 250), 32), ((1260, -330, 560), (0, 0, 310), 32))[tier - 1], LARGE,
            [motes('Motes', (0, 0, 60), 150, 4 + 3 * tier, 'aqua', 30), bubbles('Bubbles', (0, 0, 16), 150, 14)] + ([motes('Motes2', (0, 0, 330), 60, 7, 'pearl', 40)] if two else []))
    L = k.life
    new = tier == 1
    how = lambda *a: a if new else (None, 0, 0)
    tone = 'teal'
    one = {part(k, 'Terrace', (0, 0, 0), *how('out', .02, .14), high=60, late=.62): 1.0}
    out, moat = circle(192, 24, 7.5), circle(158, 24, 7.5)
    H.stage(k, out, 0, 18, one, wall='stone', band='frieze', R=192, inner=moat, rim=2.6, high=9)
    H.course(k, 'ashlar', moat[::-1], [(0, 3, None), (0, 18, None)], one)
    H.course(k, 'trim', circle(159, 24, 7.5), [(-1.8, 17.4, 1.0), (.8, 20.4, .5), (3.0, 18.2, 0)], one, 'gold', 90)
    H.stage(k, circle(130, 24, 7.5), 6, 36, one, wall='ashlar', band='lotus', R=132, rim=2.6, high=11, lean=.12)
    water(k, 'Moat', (0, 0, 11), 158, n=24, t0=.12 if new else -1, t1=.22, path=moat)
    HL.stairs(k, 236, 189, 0, 18, 36, 4, one, wall=9, carpet=16)
    H.course(k, 'stone', box(118, -36, 172, 36), [(0, 2, None), (0, 18, None)], one)
    HL.stairs(k, 170, 128, 18, 36, 28, 4, one, wall=8, carpet=16)
    H.runner(k, at(), [(189, 18.7), (170, 18.7)], 16, one)
    H.runner(k, at(), [(128, 36.7), (82, 36.7)], 16, one)
    # the lower hall behind its columns
    D = {part(k, 'Drum', (0, 0, 36), *how('up', .14, .32), high=160, late=.42): 1.0}
    H.bays(k, circle(84, 16, 11.25), 36, 104, D, [0 if i in (14, 15, 0) else 1 for i in range(16)])
    # the porch: its gate stands far enough out to be seen under the roof
    V = {part(k, 'Porch', (100, 0, 36), *how('up', .22, .38), high=100, late=.34): 1.0}
    H.course(k, 'stone', [(76, -33), (116, -33), (116, 33), (76, 33)], [(0, 34, None), (0, 98, None)], V, closed=False)
    H.entablature(k, [(76, -33), (116, -33), (116, 33), (76, 33)], 90, V, 9, .9, False, 'frieze', cap=2.0)
    N.portal(k, at((116.4, 0, 36)), 18, 50, V, 5, 4.0, 14 if three else 22)
    for s in (1, -1):
        H.column(k, (122, 31 * s, 36), 64, 5.4, V, 11)
        N.horn(k, [(118, 26 * s, 104), (128, 40 * s, 108), (132, 53 * s, 124), (124, 55 * s, 146), (113, 48 * s, 160)], shape((0, 5.6), (.4, 4.8), (.8, 2.6), (1, .4)), V, 12, 7)
    H.course(k, 'trim', [(124, -40), (126, -38), (126, 38), (124, 40)], [(0, 98, 1.0), (2.4, 101, .55), (2.6, 106, .3), (0, 108, 0)], V, 'gold', 90.0, False, 50)
    Z = inner(at((124, 0, 103)), (0, 0, 0), 0, 1.0, 30)
    N.fan(k, Z, 41, 62, V, 13, .15, .035, 'fan', 'orchid', 1.7, 5 if three else 8, 3 if three else 4)
    N.eye_(k, inner(Z, (5.5, 0, 21)), 11.0, V)
    N.curls(k, inner(Z, (4, 0, 10)), 4 if three else 6, 25, 2.6, V, a0=-96, a1=96, inside=8)
    C = {part(k, 'Columns', (0, 0, 36), *how('up', .20, .36), high=100, late=.36): 1.0}
    for i in range(1, 11):
        a = 15 + 30 * i
        if abs(a - 180) < 50 and two:                           # behind the towers
            continue
        H.column(k, polar(112, a, 36), 62, 5.4, C, 8 if three else 11)
        if abs(a - 180) > 60 and not three:
            N.fan(k, inner(at(polar(114.5, a, 84), a), (0, 0, 0), 0, 1.0, 10), 12, 18, C, 7, .16, .05, 'lagoon', 'lagoon', .9, 3, 2)
    H.entablature(k, circle(113, 24, 0), 98, C, 9, inside=26)
    R1 = {part(k, 'LowerRoof', (0, 0, 106), *how('down', .36, .48), high=60, late=.30, far=80): 1.0}
    N.pagoda(k, (0, 0, 106), 128, 52, R1, 62, 12, .10, .075, 3 if three else 4, 5 if three else 7, 15, tone=tone, edge=2.0, horn_=.62, rings=7 if three else 10, round_=5)
    U = {part(k, 'UpperHall', (0, 0, 150), *how('up', .44, .54), high=80, late=.30): 1.0}
    H.bays(k, circle(62, 12, 15), 148, 194, U)
    H.entablature(k, circle(62.5, 24, 0), 194, U, 9, region='panel', inside=10)
    R2 = {part(k, 'UpperRoof', (0, 0, 202), *how('down', .52, .62), high=80, late=.24, far=80): 1.0}
    N.pagoda(k, (0, 0, 202), 90, 58, R2, 27, 8, .15, .10, 3 if three else 4, 5 if three else 7, 22.5, tone=tone, edge=1.8, horn_=.85, rings=8 if three else 10, round_=5)
    # the pillar with its serpent and the pearl
    z = 254
    if tier < 3:
        q = {part(k, 'Pillar', (0, 0, z), 'up', .62, .74, high=150, late=.10, topple=((.5, 1, 0), 34)): 1.0} if new else leaves(k, 'OldPillar', (0, 0, z), .02, .14, 60)
        if new:
            H.turned(k, 'trim', (0, 0, 0), [(29, z, 1.0), (31, z + 4, .5), (24, z + 9, 0)], q, 14, 'gold', .8, crease=50)
            H.turned(k, 'trim', (0, 0, 0), [(21, z + 8, 1.0), (18, z + 50, .5), (17, z + 92, .02)], q, 16, 'shaft', 1.0, crease=70)
            H.turned(k, 'trim', (0, 0, 0), [(17, z + 90, 1.0), (22, z + 99, .55), (26, z + 108, .05)], q, 16, 'lotus', .5, crease=60)
            H.turned(k, 'trim', (0, 0, 0), [(25.6, z + 107, 1.0), (28, z + 109, .5), (16, z + 111.5, 0)], q, 16, 'gold', .8, crease=50)
            H.lid(k, (0, 0, z + 111), 17, q, 'verdigris', 14)
            helix = [polar(29 - 5.0 * i / 44.0, 160 - 19.0 * i, z + 14 + 2.05 * i) for i in range(45)]
            h_ = [polar(30, 60 - 6, z + 104), polar(40, 30, z + 100), polar(52, 8, z + 88), (62, 0, z + 74)]
            line = Line((helix + h_)[::-1], 220)
            N.serpent(k, line, shape((0, 8.2), (.08, 9.2), (.5, 9.0), (.85, 6.0), (1, .8)), q, out=lambda f: add(polar(1, math.degrees(math.atan2(line.at(f)[1], line.at(f)[0]))), UP, .5), n=90, sides=10, comb=8.5, combs=32)
            N.head(k, place(add((62, 0, z + 74), line.way(0), -5), add(tuple(-c for c in line.way(0)), UP, .30)), 11.5, q, 28)
            for i in range(5):
                o = polar(1, 72 * i + 36)
                N.horn(k, [add(add((0, 0, z + 110), o, 13), UP, 0), add(add((0, 0, z + 110), o, 26), UP, 12), add(add((0, 0, z + 110), o, 25), UP, 30), add(add((0, 0, z + 110), o, 15), UP, 44)], lambda f: 4.2 * (1 - f) ** .8 + .4, q, 10, 7)
            glow(k, 'Pearl', (0, 0, z + 129), 16.5, .74, 0, 'pearl', 1.16, 3.0, 2600)
    if two:
        court(k, tier, z)
    if three:
        crown(k, one)
    # what stands on the terrace
    G = {part(k, 'Guards', (0, 0, 18), *how('up', .56, .70), high=120, late=.24): 1.0}
    for i, s in enumerate((1, -1)):
        p = polar(172, 29 * s, 18)
        H.turned(k, 'stone', p, [(25, -1, None), (23, 13, None)], G, 12, None, 1.5)
        H.turned(k, 'trim', p, [(23.4, 12, 1.0), (24.6, 14, .6), (21, 15.6, 0)], G, 12, 'gold', 1.0, crease=50)
        N.disc(k, add(p, UP, 15.2), 21.4, G, 12)
        statue(k, at(add(p, UP, 16.6), 8 * s), 8.2, G, few=three)
    Y = {part(k, 'Trim', (0, 0, 18), *how('up', .72, .82), high=70, late=.40): 1.0}
    for i, a in enumerate((58, -58) if two else (58, -58, 126, -126)):
        N.tusk(k, [polar(174, a, 14), polar(184, a, 48), polar(182, a, 84), polar(166, a, 112), polar(150, a, 122)], lambda f: 8.6 * (1 - f) ** .7 + .5, Y, out=lambda f, a=a: add(polar(1, a), UP, .5), n=16, sides=9, shift=.1 * i)
    for i, a in enumerate((46, -46, 74, -74, 98, -98, 140, -140)[:6 if three else 8]):
        N.reef(k, polar(177, a, 16), 17, Y, 170 + i, (('grass', 'anemone', 'kelp'), ('grass', 'sponge', 'seafan'), ('grass', 'coral', 'kelp'))[i % 3])
    for i, a in enumerate((86, -86) if three else (86, -86, 112, -112)):
        N.coral(k, polar(178, a, 15), 52 - 6 * (i // 2 % 2), Y, 180 + i, 3.8, levels=2, region=('polypred', 'polypgold', 'polypviolet', 'polypviolet')[i])
    for i, a in enumerate((60, -60) if three else (60, -60, 105, -105)):
        spout(k, 'Spout%d' % (i + 1), a, 131, 30, 146, 11, one, t0=.70 if new else -1)
    for i, a in enumerate((45, -45) if three else (45, -45, 75, -75)):
        flag(k, 'Banner%d' % (i + 1), at(polar(117.5, a, 96), a), 24, 48, C)
    for i, s in enumerate((1, -1)):
        lamp(k, 'Lamp%d' % (i + 1), polar(184, 15.5 * s, 18), 64, Y, .84 if new else -1, 5.6, deg=15.5 * s)
    if new:
        circles(k, 250)
    return k


def court(k, tier, z):
    """what makes the Queen's Court of the temple: a tower of blue glass, the throne of shell behind it, two towers"""
    fresh = tier == 2
    how = lambda *a: a if fresh else (None, 0, 0)
    T = {part(k, 'Tower', (0, 0, z - 4), *how('up', .14, .40), high=230 if fresh else 340, late=.10, topple=((.4, 1, 0), 30)): 1.0}
    H.turned(k, 'trim', (0, 0, 0), [(31, z - 2, 1.0), (35, z + 6, .55), (39, z + 13, .04)], T, 20, 'lotus', .625, crease=60)
    H.stage(k, circle(39, 16, 11.25), z + 10, z + 18, T, wall='stone', band='panel', R=42, rim=2.0, high=7, foot=False)
    H.turned(k, 'stone', (0, 0, 0), [(31, z + 16, None), (28, z + 56, None), (28.5, z + 98, None)], T, 14, None, 1)
    for i in range(7):
        a = 360.0 * i / 7
        if i not in (3, 4):
            N.window(k, at(polar(28.6, a, z + 28), a), 7.4, 46, T, n=8, bead=1.0, blue=True)
        N.horn(k, [polar(33, a + 25.7, z + 17), polar(33.5, a + 25.7, z + 50), polar(34, a + 25.7, z + 84), polar(41, a + 25.7, z + 100)], shape((0, 3.4), (.6, 2.6), (1, .5)), T, 10, 6)
    H.entablature(k, circle(29.4, 14, 0), z + 92, T, 8, .9, region='frieze', cap=1.7)
    R = {part(k, 'TowerRoof', (0, 0, z + 100), *how('down', .38, .50), high=70, late=.07, far=60, topple=((.4, 1, 0), 30)): 1.0}
    N.pagoda(k, (0, 0, z + 100), 57, 50, R, 11, 7, .19, .13, 4 if fresh else 3, 6 if fresh else 5, 0, tone='violet', edge=1.6, horn_=1.0, rings=9 if fresh else 7, round_=5)
    if fresh:
        N.spire(k, (0, 0, z + 146), 62, 14, R, 'pearl', bone=next(iter(R)), size=8.5)
        glow(k, 'Star', (0, 0, z + 216), 6.2, .52, next(iter(R)), 'pearl', 1.2, 5.0)
    # the throne of shell
    S = {part(k, 'Throne', (-60, 0, 150), *how('up', .24, .50), high=220, late=.14, topple=((0, 1, 0), -24)): 1.0}
    X = inner(at((-54, 0, 158)), (0, 0, 0), 0, 1.0, 15)
    N.fan(k, X, 118, 196, S, 17, .16, .028, 'fan', 'orchid', 2.6, 8 if fresh else 6, 4, 3.0, 177.0, 3.0)
    for s in (1, -1):
        N.horn(k, [(-58, 58 * s, 152), (-64, 96 * s, 176), (-70, 122 * s, 222), (-70, 124 * s, 268), (-62, 108 * s, 300)], shape((0, 9), (.35, 7.4), (.75, 4.4), (1, .5)), S, 16, 8)
        N.horn(k, [(-58, 74 * s, 150), (-60, 108 * s, 160), (-62, 134 * s, 186), (-60, 142 * s, 216), (-54, 134 * s, 234)], shape((0, 7), (.35, 5.8), (.75, 3.4), (1, .4)), S, 13, 7)
    N.curls(k, inner(X, (22, 0, 74)), 8 if fresh else 4, 56, 5.4, S, a0=-112, a1=112, inside=14)
    # two towers on the terrace
    for i, s in enumerate((1, -1)):
        p = polar(168, 116 * s, 18)
        W = {part(k, 'Turret%d' % (i + 1), p, *how('up', .30 + .06 * i, .50 + .06 * i), high=270, late=.16 + .05 * i, topple=((s, .4, 0), -26)): 1.0}
        turret(k, p, 23, 132, W, 'violet' if i < 2 else 'teal', 12, True, 6, 4, first=116 * s)
        H.entablature(k, circle(23.6, 12, 0, p[:2]), 18 + 66, W, 6, .8, cap=1.4, region='panel')


def crown(k, one):
    """what makes the Eternal Palace of the court"""
    L = k.life
    z = 254 + 100                                               # the roof of the court's tower
    leaves(k, 'OldSpire', (0, 0, z + 46), .02, .10, 40)
    T = {part(k, 'HighTower', (0, 0, z + 30), 'up', .10, .40, high=360, late=.06, topple=((.4, 1, 0), 30)): 1.0}
    H.turned(k, 'stone', (0, 0, 0), [(27, z + 26, None), (24, z + 80, None), (23.5, z + 150, None)], T, 14, None, 1)
    for j, y in enumerate((z + 44, z + 100)):
        for i in (0, 1, 5) if not j else (0, 1, 4, 5):
            a = 60.0 * i + 30 * j
            N.window(k, at(polar(24.8 - .8 * j, a, y), a), 6.2, 38, T, n=8, bead=.9, blue=True)
    # galleries with turrets that hang from them
    for j, (y, r) in enumerate(((z + 34, 38), (z + 90, 34))):
        H.turned(k, 'trim', (0, 0, 0), [(25, y - 13, 1.0), (r * .82, y - 5, .55), (r, y + 2, .04)], T, 18, 'lotus', .5625, crease=60)
        H.stage(k, circle(r, 16, 11.25), y, y + 7, T, wall='stone', band='frieze', R=r + 2, rim=1.8, high=6, foot=False)
    for i, a in enumerate((42, -52, 128)):
        p = polar(47, a, z + (28, 40, 34)[i])
        W = {part(k, 'Hanging%d' % (i + 1), p, 'size', .34 + .04 * i, .48 + .04 * i, high=0, on=next(iter(T))): 1.0}
        H.turned(k, 'trim', (p[0], p[1], 0), [(1.4, p[2] - 26, 1.0), (7.4, p[2] - 14, .6), (13.4, p[2], .04)], W, 9, 'lotus', .375, crease=60)
        turret(k, p, 13.4, 44, W, 'violet', 9, True, 6, 3, first=a, base=False, tip=1.7)
    H.entablature(k, circle(24.6, 14, 0), z + 144, T, 9, .9, region='panel', cap=1.8)
    R = {part(k, 'HighRoof', (0, 0, z + 153), 'down', .40, .52, high=80, late=.05, far=70, topple=((.4, 1, 0), 30)): 1.0}
    N.pagoda(k, (0, 0, z + 153), 50, 52, R, 12, 7, .20, .14, 3, 6, 0, tone='violet', edge=1.6, horn_=1.1, rings=8, round_=5)
    H.turned(k, 'trim', (0, 0, 0), [(12, z + 200, 1.0), (17, z + 209, .55), (21, z + 217, .05)], R, 16, 'lotus', .5, crease=60)
    H.turned(k, 'trim', (0, 0, 0), [(20.6, z + 216, 1.0), (23, z + 218.4, .5), (12, z + 221, 0)], R, 16, 'gold', .8, crease=50)
    H.lid(k, (0, 0, z + 220), 13, R, 'verdigris', 12)
    for i in range(7):                                          # the crown of horns
        o = polar(1, 360.0 * i / 7)
        N.horn(k, [add(add((0, 0, z + 218), o, 17), UP, 0), add(add((0, 0, z + 218), o, 34), UP, 14), add(add((0, 0, z + 218), o, 37), UP, 40), add(add((0, 0, z + 218), o, 26), UP, 66), add(add((0, 0, z + 218), o, 19), UP, 78)], lambda f: 4.4 * (1 - f) ** .8 + .4, R, 9, 6)
    c = (0, 0, z + 250)
    o = glow(k, 'SeaStar', c, 19.0, .54, 0, 'pearl', 1.14, 3.2, 2600)
    H.light(k, c, 104, k.limb('SeaStarAura', L.pulse(.90, 1.08, 3700), at=c, on=o, face=True), mat='aura')
    HL.halo_ring(k, 'Ring', c, (.22, .08, 1), 46, 2.0, .62, 0, 1, 3, stones=6, blue=True, wide=1.4)
    HL.halo_ring(k, 'Ring2', c, (-.30, .20, 1), 33, 1.6, .66, 0, -1, -3, stones=4, blue=True, wide=1.4)
    # a serpent of the deep lies around the palace
    S = {part(k, 'Leviathan', (0, 0, 100), 'size', .20, .50, high=420, late=.12): 1.0}
    q = [polar(150, 238, 122), polar(140, 262, 146), polar(120, 288, 168), polar(100, 316, 190), polar(92, 345, 214), polar(84, 14, 240), polar(72, 44, 266), polar(62, 74, 290), polar(58, 104, 312), polar(56, 134, 330), polar(52, 164, 348), polar(48, 194, 368), polar(45, 224, 392), polar(43, 254, 414), polar(42, 284, 432), polar(44, 312, 448), polar(56, 336, 460), polar(72, 352, 460), polar(84, 0, 450)]
    line = Line(q[::-1], 260)
    N.serpent(k, line, shape((0, 9.0), (.05, 10.4), (.45, 11.4), (.80, 8.4), (1, .9)), S, out=lambda f: add(polar(1, math.degrees(math.atan2(line.at(f)[1], line.at(f)[0]))), UP, .8), n=78, sides=10, comb=11.0, combs=34, region='scalesviolet')
    e = q[-1]
    N.head(k, place(add(e, line.way(0), -6), add(tuple(-c_ for c_ in line.way(0)), UP, .16)), 13.0, S, 28, region='scalesviolet', comb=True)
    # two more towers, water that falls from the roofs
    for i, s in enumerate((1, -1)):
        p = polar(166, 62 * s, 18)
        W = {part(k, 'Turret%d' % (i + 3), p, 'up', .22 + .06 * i, .46 + .06 * i, high=300, late=.14 + .05 * i, topple=((s, -.4, 0), -26)): 1.0}
        turret(k, p, 21, 112, W, 'violet', 12, True, 6, 4, first=62 * s)
        H.entablature(k, circle(21.6, 12, 0, p[:2]), 18 + 56, W, 6, .8, cap=1.4, region='panel')
    for i, a in enumerate((78, -78)):
        spout(k, 'HighSpout%d' % (i + 1), a, 63, 176, 104, 128, one, t0=.60, wide=11.0, size=7.0)


# --------------------------------------------------------------------------- all of them
ICON = 'ng_%s'                                                  # the names of these buildings in vd_icon.VIEW
# key: (looking down by, turned by, height of the middle, half of the height that is seen, sideways)
VIEW = {ICON % k: v for k, v in {
    'hall1': (20, 10, 168, 172, 0), 'hall2': (18, 10, 236, 196, 0), 'hall3': (16, 10, 372, 226, 0),
    'altar': (16, 8, 124, 130, 0), 'coral': (24, 12, 62, 72, 0), 'grounds': (20, 10, 92, 108, 0),
    'pens': (22, 14, 84, 104, 0), 'steamvault': (18, 12, 84, 90, 0), 'shrine': (20, 10, 92, 114, 0),
    'hatchery': (24, 12, 84, 108, 0), 'tower': (18, 12, 128, 76, 0), 'tower2': (18, 12, 146, 84, 0),
    'market': (18, 14, 98, 106, 0), 'statue': (16, 10, 128, 94, 0)}.items()}
MAKERS = {'hall1': lambda f: palace(1), 'hall2': lambda f: palace(2), 'hall3': lambda f: palace(3), 'altar': lambda f: altar(f('statue', True)),
          'coral': lambda f: coral(), 'grounds': lambda f: grounds(), 'pens': lambda f: pens(), 'steamvault': lambda f: steamvault(), 'shrine': lambda f: shrine(), 'hatchery': lambda f: hatchery(),
          'tower': lambda f: tower('worm'), 'tower2': lambda f: tower('eel'), 'market': lambda f: market(), 'statue': lambda f: azshara(f('queen'))}


def building(key, info=None, figures={}):
    """the model of one building; figures: {'queen': bytes of the model her statue is taken from, 'statue': rf_naga.statue()}"""
    def found(name, raw=False):
        import hb_statue
        return figures.get(name) if raw else getattr(hb_statue, name)(figures[name])
    return MAKERS[key](found).finish(info)
