"""What the Naga set down in the field: the Tentacle Spy of the Reavers, the Old One of the Coral Gardeners that eats spells
(Spell Eater) and the Bubble Blockade out of a Staff of Bubbles - ideas of the Reforged map of rf_map.py, whose own models
for them ask for pictures only Reforged has. ward(key) -> model; the pictures are those of ng_art.py and ng_fx.py."""
import math

import kitbash as KB
import ng_art as A
import ng_fx as X_
import ng_halls as NH
import ng_kit as N
import vd_kit as K
from ng_kit import H, HL, UP, Kit, Line, add, circle, inner, place, polar, shape

WARD = (('Birth', 1300, False), ('Stand', 5000, True), ('Death', 1500, False))
COLOUR = {'violet': ('Textures\\Purple_Glow.blp', X_.VOID3)}


def souls(c, wide, rate, rise=22.0, life=2.0, size=(2.0, 5.0, 1.0)):
    return dict(name='Souls', picture=X_.STAR, at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=20.0, colours=X_.VOID3, alpha=(0, 230, 0), flags=0x8000)


def come(k, name, c, deep, t0=.10, t1=.80, on=0):
    """something that climbs out of the ground at c and sinks back at the end"""
    L = k.life
    return k.limb(name, L.move([(0, (0, 0, -deep)), (t0, (0, 0, -deep)), (t0 + (t1 - t0) * .8, (0, 0, 4)), (t1, (0, 0, 0))], [(0, (0, 0, 0)), (.35, (0, 0, -deep * .12)), (.9, (0, 0, -deep)), (1, (0, 0, -deep))]),
                  L.size([(0, 0.0), (max(0, t0 - .02), 0.0), (t0, 1.0)] if t0 > .02 else None, [(0, 1.0), (.9, 1.0), (.92, 0.0)]), at=c, on=on)


def pit(k, r, wall=8, seed=1):
    """the wound in the ground out of which the flesh of the Old God comes"""
    L = k.life
    a = k.limb('Pit', L.size([(0, (.1, .1, .1)), (.35, (1.06, 1.06, 1)), (.45, 1.0)], [(0, 1.0), (.6, 1.0), (1, (.05, .05, .05))]))
    W = {a: 1.0}
    for i in range(wall):
        d = 360.0 * i / wall + 11
        N.boulder(k, polar(r, d, -3), r * (.21 + .07 * (i % 3)), W, 400 + seed * 20 + i, 8, 5, .8)
    H.pool(k, (0, 0, 4), r * .97, W, 20, 'water', 60.0)
    b = k.limb('PitWhirl', L.turning(3600, -1), on=a)
    H.runes(k, (0, 0, 6), r * .92, {b: 1.0})
    for i in range(4):
        N.coral(k, polar(r * 1.10, 90 * i + 40, 0), r * .42, W, 420 + seed * 10 + i, r * .038, polar(.5, 90 * i + 40, 1), 2, 38.0, 5, ('polypviolet', 'polypred')[i % 2])
    return a


def spy():
    """a tentacle with an eye at its end, on the watch"""
    k = Kit('NagaTentacleSpy', HL.spots(196, (30, 20, 30), (30, -20, 30), (-20, 30, 30), (60, 0, 0)), (-34, -34, 0, 34, 34, 172), ((300, -90, 210), (6, 0, 128), 30), ('SNDxDNBL',), [souls((0, 0, 30), 26, 5)], WARD, 0.0)
    pit(k, 38, 7, 1)
    c = (0, 0, 0)
    u = come(k, 'Spy', c, 215)
    line = Line([(0, 0, -30), (-10, 0, 20), (-20, 0, 62), (-15, 0, 102), (0, 0, 132), (11, 0, 148)], 72)
    bones = N.limbs(k, 'Stalk', line, 6, u, 5.0, 4300, lag=.8)
    N.bent(k, lambda t: N.tentacle(t, line, shape((0, 15), (.3, 11.5), (.75, 8.2), (1, 9.5)), {bones[0]: 1.0}, out=lambda f: KB.cross(line.way(f), (0, 1, 0)), n=30, sides=12), line, bones)
    top = bones[-1]
    e, d = line.at(1), KB.unit((.93, 0, .22))
    look = k.limb('Look', KB.track(b'KGRT', [(int(6300 * f), KB.turned(UP, q)) for f, q in ((0, 0), (.10, 0), (.16, 34), (.36, 34), (.42, -30), (.62, -30), (.68, 0), (1, 0))], 1, k.life.loop(6300)), at=e, on=top)
    m = add(e, d, 9)
    X_.oldeye(k, 'Eye', m, 18.5, look, d, KB.unit((-.22, 0, .93)), 4700, 'arm', 24, 14)
    N.ball(k, add(m, d, -8), 17.5, {look: 1.0}, 'arm', 14, 9, N.HIDES['arm'], lambda q: A.uv('arm', .55 + .05 * q[1], .30 - .26 * q[2]))
    for i in range(7):                                          # feelers behind the eye
        a = math.radians(360.0 * i / 7 + 12)
        Y = place(m, d, UP)
        y, z = math.sin(a), math.cos(a)
        q = Line([Y(-14, 9 * y, 9 * z), Y(-20, 22 * y, 22 * z), Y(-14, 33 * y, 33 * z), Y(0, 38 * y, 38 * z), Y(8, 34 * y, 34 * z)])
        b = N.limbs(k, 'Feeler%d_' % (i + 1), q, 3, look, 10.0, 1500 + 130 * i, N.way_(Y, (0, z, -y)), lag=.9)
        N.bent(k, lambda t, q=q, b=b, Y=Y, y=y, z=z: N.tentacle(t, q, shape((0, 3.6), (.5, 2.4), (1, .25)), {b[0]: 1.0}, out=N.way_(Y, (.4, y, z)), n=12, sides=6), q, b)
    for i, a in enumerate((70, 160, 250, 335)):                 # smaller arms at its foot
        X_.arm(k, 'Small%d_' % (i + 1), polar(22, a, 0), a, 58 + 9 * (i % 2), 6.4, u, 2300 + 210 * i, .8, 4, .42, .7, 9.0, sides=7)
    return k


def eater():
    """an Old One of the deep: a great eye in a wound of the ground between arms that grope for spells"""
    k = Kit('NagaSpellEater', HL.spots(214, (40, 30, 40), (40, -30, 40), (-30, 40, 40), (90, 0, 0)), (-70, -70, 0, 70, 70, 150), ((470, -150, 300), (0, 0, 70), 32), ('SNDxDNBL', 'SNDxDHLS'), [souls((0, 0, 40), 120, 12, 34.0, 2.2, (3.0, 7.0, 1.5))], WARD, 0.0)
    pit(k, 74, 10, 2)
    u = come(k, 'Old', (0, 0, 0), 150)
    d = KB.unit((.80, 0, .60))
    c = (4, 0, 44)
    look = k.limb('Look', KB.track(b'KGRT', [(int(7100 * f), KB.turned(UP, q)) for f, q in ((0, 0), (.12, 0), (.17, 26), (.33, 26), (.38, -24), (.60, -24), (.66, 0), (1, 0))], 1, k.life.loop(7100)), at=c, on=u)
    X_.oldeye(k, 'Eye', c, 47, look, d, KB.unit((-.60, 0, .80)), 5300, 'arm', 34, 20, (46, 29))
    H.light(k, add(c, d, 40), 58, k.limb('Shine', k.life.pulse(.8, 1.15, 2100), at=add(c, d, 40), on=look, face=True), H.LAMP)
    for i in range(12):                                         # teeth grow round it
        a = 30 * i + 15
        o = polar(1, a)
        z = lambda r, h: add(add((0, 0, 2), o, r), UP, h)
        N.horn(k, [z(56, 0), z(64, 20 + 5 * (i % 3)), z(58, 40 + 8 * (i % 3))], lambda f: 5.4 * (1 - .92 * f), {u: 1.0}, 7, 7)
    for i, a in enumerate((52, 112, 180, 248, 308)):
        s = (.88, 1.05, 1.16, 1.0, .92)[i]
        w = come(k, 'Root%d' % (i + 1), polar(60, a), 230, .28 + .05 * i, .92)
        X_.arm(k, 'Arm%d_' % (i + 1), polar(60, a, 0), a + (22, -18, 10, 24, -20)[i], 176 * s, 15.5 * s, w, 2700 + 260 * i, .75, 6, .34, .66, 7.0, sides=11)
    b = k.limb('Signs', k.life.turning(6100), on=u)
    H.runes(k, (0, 0, 9), 122, {b: 1.0})
    return k


def blockade():
    """a wall of great bubbles on a bed of coral; it stands in a puddle of the sea"""
    k = Kit('NagaBubbleBlockade', HL.spots(190, (40, 40, 40), (40, -40, 40), (-40, 40, 40), (120, 0, 0)), (-84, -84, 0, 84, 84, 140), ((470, -150, 280), (0, 0, 66), 32), ('SNDxDNBL', 'SNDXACWD'),
            [NH.bubbles('Bubbles', (0, 0, 14), 130, 16, 60.0, 1.8, (2.0, 6.0, 8.0))], K.SEQS, 0.0)
    L = k.life
    one = {HL.part(k, 'Bed', (0, 0, 0), 'up', .02, .30, high=40, late=.30): 1.0}
    for i in range(9):
        N.boulder(k, polar(66, 40 * i + 6, -4), 17 + 5 * (i % 3), one, 440 + i, 8, 5, .8)
    for i in range(6):
        N.coral(k, polar(78, 60 * i + 25, 0), 46 + 9 * (i % 2), one, 450 + i, 4.2, polar(.4, 60 * i + 25, 1), 2, 34.0, 5, ('polypred', 'polypviolet', 'polypgold')[i % 3])
        N.fronds(k, polar(70, 60 * i + 55, 2), ('anemone', 'seafan', 'sponge')[i % 3], 26, 28, one, (30 * i, 30 * i + 70))
    H.pool(k, (0, 0, 8), 84, one, 24, 'water', 60.0)
    k.wear('film', X_.FILM)                                     # the look of a bubble comes from the way it faces the eye
    own = k.material

    def material(name):
        b, T = k.b, lambda p: k.b.texture(p, 0, 3)
        return b.material((3, 0x83, T(X_.FILM))) if name == 'film' else b.material((3, 0x81, T(A.WATER), b.flow(1, 0, 9000), .26), (3, 0x81, T(A.WATER), b.flow(-1, 1, 6500), .16)) if name == 'skin' else own(name)
    k.material = material
    k.ORDER = tuple(n for n in k.ORDER if n != 'film') + ('skin', 'film')
    ball = X_.Fx.bubble
    for i, (x, y, z, r) in enumerate(((0, 0, 58, 50), (46, 38, 36, 36), (48, -36, 34, 34), (-44, 42, 38, 37), (-46, -40, 36, 35), (4, 62, 30, 27), (0, -64, 30, 27), (22, 6, 112, 26), (-20, -8, 104, 21))):
        c = (x, y, z)
        t = .24 + .06 * i
        a = k.limb('Bubble%d' % (i + 1), L.size([(t, 0.0), (t + .10, 1.12), (t + .16, 1.0)], [(.02 + .05 * i, 1.0), (.09 + .05 * i, 1.35), (.10 + .05 * i, 0.0)]), at=c)
        b = k.limb('Float%d' % (i + 1), L.hover(3 + i % 3, 2100 + 230 * i, i), L.sway((1, 0, 0), 3, 1700 + 190 * i), at=c, on=a)
        d = k.limb('Skin%d' % (i + 1), L.turning(3400 + 300 * i, (-1) ** i, KB.unit((.3, .2, 1))), at=c, on=b)
        ball(k, c, r, {b: 1.0}, 18 if r > 30 else 14, 10 if r > 30 else 8, mat='film')
        if r > 45:
            ball(k, c, r * .96, {b: 1.0}, 14, 8, mat='film')
        ball(k, c, r * .94, {d: 1.0}, 14, 8, mat='skin')
        if i in (0, 1, 4):                                      # things that float in them
            N.pearl(k, c, 6.5, {b: 1.0}, None, 2.6, False)
    return k


MAKERS = {'spy': spy, 'eater': eater, 'blockade': blockade}
VIEW = {'ng_spy': (12, 14, 104, 92, 0), 'ng_eater': (18, 12, 78, 104, 0), 'ng_blockade': (20, 12, 62, 92, 0)}


def ward(key, info=None):
    return MAKERS[key]().finish(info)
