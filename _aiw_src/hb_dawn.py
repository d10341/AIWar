"""Dath'Remar Sunstrider's spells to look at (2026-12-31, hb_lux.py is the kit): gold of the sun, crimson, the arcane blue of his spring; the sun, the
phoenix.

    effects(hand) -> {file: model}      hand: hb_fists.fist(Illidan's model, *hb_fists.OPEN), a hand held up open
    wellspring()  -> the model of the unit Wellspring draws

    RoyalHand SunWall                   Wave of the Hand, and who is thrown against a wall
    Suns1 .. Suns8 PhoenixSlash         Felo'melorn: its charges round him, the blow that spends them
    RoyalSun SunFlare                   Like the Sun, and how it flares up"""
import math
import random

from hb_lux import *
from hb_lux import F, FEATHER, GLOW1, GOLD, HB, HF, KB, LEY, PETAL, STAR, UP, VK, add, polar

HOT, AMBER, RED = (1.0, .80, .42), (1.0, .70, .30), (1.0, .46, .12)


# --------------------------------------------------------------------------- Wave of the Hand
def royalhand(hand):
    """a hand of golden light, as long as the spell reaches, sweeps over what lies before him (+x): 600 far, 41 degrees to both sides"""
    B, A, S, Z = 1000.0, 41.0, 17.0, 86.0                      # S: how much bigger than Illidan's; the knuckle lies at R
    R = 352.0
    t = lambda ms: ms / B
    on = {'Birth': [(0, 1.0), (t(420), 0.0)]}
    k = Lux('HighborneRoyalHand', seqs(1000), sounds=[('SNDXAHFS', 'Birth', 0)], motes=[
        falling('Feathers', FEATHER, HF.LIGHT, (R, 0, Z + 20), 300, 80, 1.2, (13.0, 16.0, 13.0), on, 50.0, 130.0, hang='Sweep'),
        trail('Sparks', STAR, 330, .8, (7.0, 11.0, 2.0), HF.SUN, (R, 0, Z), 330.0, 40.0, fall=170.0, on=on, hang='Sweep')],
        tails=[tail('Finger%d' % i, (R, R - r, Z), w, c, .26, hang='Across', alpha=a, rate=50) for i, (r, w, c, a) in enumerate((
            (330, 150.0, (1.0, .50, .12), .55), (440, 12.0, (1.0, .70, .30), .8), (492, 12.0, (1.0, .70, .30), .8), (536, 12.0, (1.0, .70, .30), .8)))])
    sweep = k.limb('Sweep', k.life.lean(UP, [(0, -A - 14), (t(60), -A - 12), (t(150), -A * .62), (t(250), A * .16), (t(340), A * .70), (t(430), A * .92), (1, A)]))
    k.limb('Across', k.life.lean(UP, rest=90.0), at=(R, 0, Z), on=sweep)      # (a band is as wide as y of its limb: here that is away from him)
    q = k.limb('Hand', k.life.size([(0, .30), (t(100), 1.06), (t(160), 1.0), (t(430), 1.0), (1, 1.10)]), k.life.lean((1, 0, 0), [(0, 58.0), (t(170), 40.0), (t(430), 24.0), (1, 6.0)]),
               k.life.move([(0, (-90, 0, 60)), (t(130), (0, 0, 0)), (t(430), (0, 0, -8)), (1, (26, 0, 46))]), at=(R, 0, Z), on=sweep)
    # its fingers point away from him, its back is up, the palm leans into the sweep
    lie = KB.rot3(KB.quat_rot(KB.turned((0, 1, 0), -90.0)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    seen = [(0, 0.0), (t(60), 1.0), (t(470), 1.0), (t(840), 0.0)]
    with k.veil(seen, tint=(1.0, .93, .78)):
        g = HB._fit(HB._cut(hand, 13.5), S, lie, (R, 0, Z), q)
        g.UV = [((x - R) / 330.0 + z / 420.0, y / 330.0) for x, y, z in g.P]
        k.put('sunhand', g)
    wrist = add((R, 0, Z), KB.turn(KB.quat_rot(KB.turned((0, 1, 0), -90.0)), (0, 0, 13.0 * S)))
    ring = lambda c, r: [add(add(c, (0, 1, 0), r * .82 * math.cos(2 * math.pi * i / 24)), UP, r * .62 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    with k.veil(seen):                                          # the bracelets of a Sunstrider hide where the hand ends
        for x, r in ((0, 88), (-30, 80)):
            k.frame(ring(add(wrist, (x, 0, 0)), r), [(-5.0, -7.0), (6.0, -8.0), (10.5, 0), (6.0, 8.0), (-5.0, 7.0), (-5.0, -7.0)], {q: 1.0})
        for i in range(8):
            k.bead(add(ring(add(wrist, (-15, 0, 0)), 92)[3 * i], (0, 0, 0)), 9.0, {q: 1.0})
    with k.veil(seen, tint=(1.0, .64, .30)):
        k.runeband(add(wrist, (-66, 0, 0)), 82, 20, {k.limb('Signs', k.life.turning(2200, 1, (1, 0, 0)), at=add(wrist, (-66, 0, 0)), on=q): 1.0}, (0, 1, 0), (0, 0, 1), (1, 0, 0))
    g = k.limb('Glow', at=(R + 40, 0, Z), on=sweep)
    with k.veil([(0, 0.0), (t(70), .60), (t(430), .5), (t(800), 0.0)]):
        k.flatp('lighty', (R + 40, 0, 9), 300, {g: 1.0})
    hems = [(0, 0.0), (t(90), 1.0), (t(480), .85), (t(900), 0.0)]
    with k.veil(hems, tint=AMBER):                              # rays that open like a fan while it passes
        for i in range(9):
            a = -A + 2 * A * i / 8.0
            w = k.limb('Ray%d' % i, k.life.size([(0, .01), (t(50 + 38 * i), .05), (t(150 + 38 * i), 1.0)]))
            far = 600 - (22 if i % 2 else 0)
            k.band([polar(far - (far - 70) * f, a, 9) for f in (j / 3.0 for j in range(4))], lambda f, i=i: (38 if i % 2 == 0 else 24) * (1 - .62 * f), {w: 1.0}, polar(1, a + 90))
    with k.veil(hems, tint=RED):                                # the hem of what it has swept
        k.band([polar(590, -A + 2 * A * f, 11) for f in (j / 14.0 for j in range(15))], 40, {k.limb('Hem', k.life.lean(UP, [(0, -2 * A), (t(60), -2 * A), (t(400), 0.0)])): 1.0}, lambda f: polar(1, -A + 2 * A * f), flip=True)
    return k.made()


def sunwall():
    """who is thrown against a wall: a flash of the sun"""
    B = 750.0
    t = lambda ms: ms / B
    c = (0, 0, 52)
    k = Lux('HighborneSunWall', seqs(750), sounds=[('SNDXAOWS', 'Birth', 0)], motes=[
        trail('Sparks', STAR, 380, .6, (6.0, 10.0, 1.0), HF.SUN, c, 14.0, 260.0, fall=320.0, on={'Birth': [(0, 1.0), (t(80), 0.0)]}),
        falling('Feathers', FEATHER, HF.LIGHT, c, 30, 60, .9, (9.0, 11.0, 9.0), {'Birth': [(0, 1.0), (t(110), 0.0)]}, 110.0, 160.0)])
    s = k.limb('Rays', k.life.size([(0, .15), (t(110), 1.0), (t(420), 1.15), (1, 1.2)]), at=c, face=True)
    w = k.limb('RaysTurn', k.life.lean((1, 0, 0), [(0, 0.0), (1, 34.0)]), at=c, on=s)
    with k.veil([(0, 1.0), (t(200), 1.0), (t(560), 0.0)]):
        k.card('rays', c, 104, w)
    q = k.limb('Ring', k.life.size([(0, .1), (t(260), .9), (t(480), 1.08)]), at=c, face=True)
    with k.veil([(0, 1.0), (t(240), .8), (t(480), 0.0)], tint=AMBER):
        for j in range(4):
            on_ = lambda f, j=j: (0, math.cos(math.radians(90 * j + 90 * f)), math.sin(math.radians(90 * j + 90 * f)))
            k.band([add(c, on_(f / 8.0), 66) for f in range(9)], 17, {q: 1.0}, on_)
    k.flare('Blink', c, 96, 'y', 0, 380, B, 118, near=12)
    return k.made()


# --------------------------------------------------------------------------- Felo'melorn
def suns(n):
    """so many small suns circle round him: the charges of his blade"""
    T, c = 2600, (0, 0, 84)
    k = Lux('HighborneSuns%d' % n, seqs(280, T, 260), motes=[trail('Sparks', STAR, 5 * n, .7, (3.0, 4.5, .6), HF.SUN, c, 120.0, 8.0, fall=26.0)])
    u = k.limb('Out', k.life.size([(0, .1), (.6, 1.14), (1, 1.0)], [(0, 1.0), (1, .1)]), at=c)
    r = k.limb('Round', k.life.turning(T, 1), at=c, on=k.limb('Tilt', k.life.sway((1, 0, 0), 5.0, T), at=c, on=u))
    seat = [(360.0 * i / n, polar(64, 360.0 * i / n)) for i in range(n)]
    beat = [k.limb('Sun%d' % i, k.life.pulse(.86, 1.14, 420 + 70 * (i % 4)), at=add(c, p), on=r, face=True) for i, (_, p) in enumerate(seat)]
    for (a, p), s in zip(seat, beat):
        k.card('rays', add(c, p), 23, s)
        k.glare(add(add(c, p), (2, 0, 0)), 16, s, 'y')
    with k.veil(rest=.9, tint=AMBER):
        long_ = min(62.0, 270.0 / n)
        for a, _ in seat:
            k.band([add(c, polar(64, a - 4 - long_ * f)) for f in (j / 5.0 for j in range(6))], lambda f: 6.5 * (1 - .6 * f), {r: 1.0}, lambda f, a=a: polar(1, a - 4 - long_ * f))
    return k.made()


def phoenixslash():
    """the blow that spends the charges cuts a phoenix of fire out of the air; it flies on along +x"""
    B = 1050.0
    t = lambda ms: ms / B
    c = (0, 0, 70)
    k = Lux('HighbornePhoenixSlash', seqs(1050), sounds=[('SNDXAHFT', 'Birth', 0), ('SNDXAPXB', 'Birth', 40)], motes=[
        HF.fire('Flames', add(c, (-50, 0, 0)), 26, 44, 24.0, .5, (18.0, 26.0, 10.0), {'Birth': [(0, 1.0), (t(560), .6), (t(720), 0.0)]}, hang='Fly'),
        falling('Feathers', FEATHER, HF.LIGHT, c, 80, 46, 1.1, (11.0, 14.0, 11.0), {'Birth': [(0, 1.0), (t(520), 0.0)]}, 40.0, 110.0, hang='Fly'),
        trail('Sparks', STAR, 420, .7, (6.0, 10.0, 2.0), HF.SUN, (0, 0, 40), 60.0, 260.0, cone=80.0, fall=340.0, on={'Birth': [(0, 1.0), (t(120), 0.0)]})],
        tails=[tail('WingL', add(c, (-6, 62, 0)), 7.0, (1.0, .62, .22), .40, hang='Fly'), tail('WingR', add(c, (-6, -62, 0)), 7.0, (1.0, .62, .22), .40, hang='Fly'), tail('Body', add(c, (-40, 0, 0)), 24.0, (1.0, .36, .08), .42, hang='Fly', alpha=.8)])
    fly = k.limb('Fly', k.life.move([(0, (-90, 0, -10)), (t(140), (-10, 0, 0)), (t(420), (120, 0, 34)), (t(800), (270, 0, 120)), (1, (330, 0, 160))]), k.life.lean((0, 1, 0), [(0, 0.0), (t(300), -12.0), (1, -30.0)]),
                 k.life.size([(0, .30), (t(150), 1.12), (t(280), 1.0), (1, .8)]), at=c)
    was = k.veil
    for n, size, z, tint, much in (('Fire', 138, 0, RED, 1.0), ('Light', 128, 5, (1.0, .66, .30), .5)):
        k.veil = lambda birth=None, death=None, rest=1.0, extra=None, loop=None, tint=None: was([(0, 0.0), (t(50), much), (t(600), much), (t(980), 0.0)], None, 0.0, tint=tint)
        k.phoenix(n, add(c, UP, z), size, fly, 460, tint, 0.0)
    del k.veil
    g = k.limb('Heart', at=c, on=fly, face=True)
    with k.veil([(0, .5), (t(600), .4), (t(950), 0.0)]):
        k.glare(add(c, (-20, 0, 0)), 60, g, 'y')
    # the cut itself: a crescent of fire across the blow
    cut = k.limb('Cut', k.life.lean((1, 0, 0), rest=-32.0), at=(0, 0, 58))
    way = k.limb('CutRun', k.life.lean(UP, [(0, -58.0), (t(170), 24.0), (t(420), 40.0)]), k.life.size([(0, .7), (t(170), 1.0), (t(420), 1.12)]), at=(-60, 0, 58), on=cut)
    for r, wide, tint in ((126, 30, RED), (134, 13, HOT)):
        with k.veil([(0, 1.0), (t(200), 1.0), (t(430), 0.0)], tint=tint):
            k.band([add((-60, 0, 58), polar(r, 62 - 124 * f)) for f in (j / 12.0 for j in range(13))], lambda f, wide=wide: wide * math.sin(math.pi * min(1.0, .12 + .88 * f)) ** .7 + .5, {way: 1.0}, lambda f: polar(1, 62 - 124 * f))
    s = k.limb('Wave', k.life.size([(0, (.1, .1, 1)), (t(330), (.9, .9, 1)), (t(520), 1.0)]))      # as far as it burns: 200
    with k.veil([(0, 1.0), (t(330), .8), (t(520), 0.0)], tint=AMBER):
        k.hem(186, 9, 24, {s: 1.0}, 6)
    k.flare('Blink', (0, 0, 60), 70, 'y', 0, 240, B, 104, near=20)
    return k.made()


# --------------------------------------------------------------------------- Like the Sun
def _blade(k, W, s=1.0):
    """Felo'melorn, its point in the ground"""
    P = lambda x, y, z: (x * s, y * s, z * s)
    rows, uvs = [], []
    for z, w, th in ((-8, 7.0, 1.6), (12, 8.0, 2.0), (40, 7.4, 2.2), (66, 8.4, 2.4), (86, 10.5, 2.6)):
        rows.append([P(*q) for q in ((th, 0, z), (0, w, z), (-th, 0, z), (0, -w, z), (th, 0, z))])
        uvs.append([(q, z / 90.0) for q in (0, .25, .5, .75, 1)])
    k.put('fireblade', VK.outward(VK.loft(rows, uvs, W, 20)))
    gold = lambda pts, r, n=9: k.rod([P(*p) for p in pts], lambda f: r(f) * s, W, 5, n=n)
    for q in (-1, 1):
        gold([(0, 0, 87), (0, q * 14, 86), (0, q * 30, 95), (0, q * 40, 112)], lambda f: 4.4 * (1 - .8 * f) + .3)
        gold([(0, q * 3, 90), (0, q * 14, 95), (0, q * 24, 104), (0, q * 28, 118)], lambda f: 3.2 * (1 - .8 * f) + .3, 8)
        gold([(0, q * 8, 86), (0, q * 17, 78), (0, q * 28, 80)], lambda f: 2.8 * (1 - .8 * f) + .3, 6)
    gold([(0, 0, 88), (0, 0, 104), (0, 0, 122)], lambda f: 2.7 + .5 * math.sin(28 * f), 9)
    k.bead(P(1.5, 0, 88), 6.4 * s, W)
    k.bead(P(0, 0, 126), 5.4 * s, W)


def royalsun():
    """Felo'melorn in the ground, a small sun in rings of gold over it, the mosaic of the Sunstriders as wide as its fire reaches (500)"""
    B, Z, R0 = 1500.0, 296.0, 500.0
    t = lambda ms: ms / B
    S0 = (0, 0, Z)
    k = Lux('HighborneRoyalSun', seqs(1500, 4000, 1100), sounds=[('SNDXAHFS', 'Birth', 60), ('SNDXAPXB', 'Birth', 640), ('SNDXDPHX', 'Death', 0)], motes=[
        trail('Embers', STAR, 80, 1.8, (4.0, 8.0, 1.0), HF.SUN, (0, 0, 10), 700.0, 70.0, cone=8.0),
        falling('Feathers', FEATHER, HF.LIGHT, (0, 0, 280), 480, 12, 2.8, (9.0, 12.0, 11.0), {'Birth': [(0, 0.0), (.6, 1.0)], 'Stand': [(0, 1.0)]}, 12.0, 44.0),
        trail('Corona', GLOW1, 36, .7, (26.0, 20.0, 5.0), HF.FIRE, S0, 56.0, 30.0, on={'Birth': [(0, 0.0), (.35, 1.0)], 'Stand': [(0, 1.0)]})])
    a = k.limb('Sword', k.life.move([(0, (0, 0, 260)), (t(90), (0, 0, 0)), (t(130), (0, 0, -8)), (t(210), (0, 0, 0))]))
    with k.veil(None, [(0, 1.0), (.8, 1.0), (1, 0.0)]):
        _blade(k, {a: 1.0}, 1.55)
    f = k.limb('SwordFire', k.life.pulse(.92, 1.10, 520), on=k.limb('SwordFireUp', k.life.size([(0, .01), (t(100), .01), (t(260), 1.0)], [(0, 1.0), (.7, .01)])))
    with k.veil(rest=.5):
        k.shell('blaze', (0, 0, 0), [(24, 0, 0.0), (17, 128, 1.5)], {f: 1.0}, 14, 1.0)
    for lo, hi, n, ms, way, t0, s0 in ((.115, .575, 'Rays', 40000, 1, t(90), .1), (.575, .835, 'Birds', 30000, -1, t(300), .5), (.835, 1.0, 'Hem', 60000, 1, t(480), .7)):
        q = k.grown(n, t0, s0, B, (ms, way), end=1.0)
        a, b, r = up_down(t0, .60, .12, 1.0)
        with k.veil(a, b, r, tint=(1.0, .72, .55)):
            k.seal('seald', (0, 0, 6), R0, {q: 1.0}, lo, hi, 48)
    g = k.limb('Pool', k.life.size([(0, .2), (t(600), 1.0)], [(0, 1.0), (1, .3)]))
    with k.veil(*up_down(.05, .28)):
        k.flatp('lighty', (0, 0, 4), 600, {g: 1.0})
    up = k.limb('SunUp', k.life.move([(0, (0, 0, -Z + 110)), (t(200), (0, 0, -Z + 110)), (t(620), (0, 0, 14)), (t(800), (0, 0, 0))], [(0, (0, 0, 0)), (1, (0, 0, -Z + 70))]),
                k.life.size([(0, .01), (t(180), .05), (t(620), .9), (t(760), 1.15), (t(900), 1.0)], [(0, 1.0), (.4, 1.15), (1, .05)]), at=S0)
    k.ball('core', S0, 40, {k.limb('SunBeat', k.life.pulse(.96, 1.05, 1300), at=S0, on=up): 1.0}, 16, 9)
    face = k.limb('Face', at=S0, on=up, face=True)
    for i, (r, ms, way, a) in enumerate(((215, 26000, 1, .80), (150, 17000, -1, .55))):
        with k.veil(rest=a):
            k.card('rays', add(S0, (-4 - i, 0, 0)), r, k.limb('Rays%d' % i, k.life.turning(ms, way, (1, 0, 0)), at=S0, on=face))
    with k.veil(rest=.6):
        k.glare(add(S0, (-8, 0, 0)), 112, face, 'y')
    for i, (r, axis, tilt, ms, way) in enumerate(((62, (1, 0, 0), 62, 5200, 1), (75, (0, 1, 0), 70, 6400, -1), (89, (1, 1, 0), 24, 8200, 1))):
        a = k.limb('Tilt%d' % i, k.life.lean(KB.unit(tuple(float(q) for q in axis)), rest=tilt), at=S0, on=up)
        b = k.limb('Orbit%d' % i, k.life.turning(ms, way, (1, 0, 0) if i < 2 else UP), at=S0, on=a)
        w = 5.2 - i * .6
        k.frame([add(S0, polar(r, 12 * j)) for j in range(30)], [(-2.4, -w), (2.4, -w), (3.6, 0), (2.4, w), (-2.4, w), (-2.4, -w)], {b: 1.0})
        for j in range(4):
            k.bead(add(S0, polar(r, 90 * j)), 6.4 - i * .8, {b: 1.0})
    with k.veil([(0, 0.0), (t(700), 0.0), (t(900), .55)], [(0, .55), (.4, 0.0)], .55, tint=HOT):
        for i in range(12):                                     # shafts of light down to the birds of the mosaic
            a = 30 * i
            w = k.limb('Shaft%d' % i, k.life.sway(UP, 7, 5200 + 400 * (i % 3), i * .9))
            top, foot, wd = add(polar(30, a), UP, Z - 12), add(polar(R0 * (.72 if i % 2 else .46), a), UP, 8), 44 if i % 2 else 27
            k.put('beam', VK.loft([[add(top, polar(1, a + 90), 6), add(top, polar(1, a + 90), -6)], [add(foot, polar(1, a + 90), wd), add(foot, polar(1, a + 90), -wd)]],
                                  [[(.1 * i, .30), (.1 * i + .22, .30)], [(.1 * i, .98), (.1 * i + .22, .98)]], {w: 1.0}, 80))
    p = k.limb('Pillar', k.life.size([(0, (.2, .2, 1)), (t(160), (.4, .4, 1)), (t(520), 1.0), (t(900), (.1, .1, 1))], None, .01))
    with k.veil([(0, 0.0), (t(110), .4), (t(420), 1.0), (t(900), 0.0)], None, 0.0):
        k.shell('beam', (0, 0, 0), [(62, 0, .98), (52, Z, .55), (48, Z + 150, .02)], {p: 1.0}, 24, 3)
        k.shell('blaze', (0, 0, 0), [(40, 0, 0.0), (34, Z + 60, 1.6)], {p: 1.0}, 20, 2)
    birds = []
    for i in range(3):                                          # three phoenixes circle
        r, z = 236 + 30 * i, 130 + 36 * i
        u = k.limb('Bird%dUp' % i, k.life.size([(0, .01), (t(820 + 90 * i), .01), (t(1080 + 90 * i), 1.0)], [(0, 1.0), (.5, .01)]))
        w = k.limb('Bird%d' % i, KB.track(b'KGRT', [(int(5200 * j / 4.0), KB.turned(UP, 120.0 * i + 90.0 * j)) for j in range(5)], 1, k.life.loop(5200)), on=u)
        birds.append((r, z, w))
        k.phoenix('Bird%d' % i, (r, 0, z), 78, w, 620, AMBER)
    with k.veil(rest=.9, tint=RED):
        for r, z, w in birds:
            for wd, s in ((26, 0), (13, 4)):
                k.band([add(polar(r, -4 - 78 * f), UP, z - 10 * f + s) for f in (j / 12.0 for j in range(13))], lambda f: wd * (1 - .55 * f), {w: 1.0}, lambda f: polar(1, -4 - 78 * f))
    with k.veil(rest=.6):
        for i, (r, z, w) in enumerate(birds):
            k.glare((r, 0, z), 34, k.limb('Bird%dGlow' % i, at=(r, 0, z), on=w, face=True), 'y')
    s = k.limb('Shock', k.life.size([(0, (.03, .03, 1)), (t(700), (.03, .03, 1)), (t(1100), 1.0)]))
    with k.veil([(0, 0.0), (t(700), 0.0), (t(720), 1.0), (t(1100), 0.0)], None, 0.0):
        k.shell('blaze', (0, 0, 6), [(470, 0, 0.0), (505, 46, 1.0)], {s: 1.0}, 48, 9)
    k.flare('Dawn', S0, 260, 'y', 620, 420, B, 230)
    return k.made()


def sunflare():
    """a spell near the sun: a ring of fire runs to the edge of the mosaic"""
    B = 900.0
    t = lambda ms: ms / B
    k = Lux('HighborneSunFlare', seqs(900), sounds=[('SNDXAHFT', 'Birth', 0), ('SNDXMPAH', 'Birth', 60)], motes=[
        trail('Sparks', STAR, 420, .8, (7.0, 11.0, 2.0), HF.SUN, (0, 0, 30), 160.0, 420.0, cone=86.0, fall=300.0, on={'Birth': [(0, 1.0), (.2, 0.0)]})])
    for i, (r, h, w, v) in enumerate(((490, 74, 0, 1.0), (430, 40, 70, 1.4))):
        s = k.limb('Ring%d' % i, k.life.size([(0, (.10, .10, .5)), (t(w), (.10, .10, .5)), (t(w + 380), (.82, .82, 1.0)), (t(w + 640), (1.0, 1.0, .25))]))
        with k.veil([(0, 0.0), (t(w), 1.0), (t(w + 420), .9), (t(w + 640), 0.0)]):
            k.shell('blaze', (0, 0, 4), [(r, 0, 0.0), (r + 26, h, v)], {s: 1.0}, 48, 10 - 3 * i, wild=.35, seed=3 + i)
    s = k.limb('Hem', k.life.size([(0, (.10, .10, 1)), (t(400), (.84, .84, 1)), (t(700), 1.0)]))
    with k.veil([(0, 1.0), (t(420), .9), (t(700), 0.0)], tint=(1.0, .66, .26)):
        k.hem(478, 10, 34, {s: 1.0})
    k.flare('Blink', (0, 0, 296), 230, 'y', 0, 420, B, 260)
    return k.made()


# --------------------------------------------------------------------------- Wellspring
def wellspring():
    """a spring of the Well in a basin of chased gold: arcane water that rises and bends down, lotus flowers of light around it"""
    import rf_kit as K
    B, D, SURF = 1000.0, 1300.0, 45.0
    t = lambda ms: ms / B
    flows = {'Birth': [(0, 0.0), (t(520), 0.0), (t(640), 1.0)], 'Stand': [(0, 1.0)]}
    k = Lux('HighborneWellspring', [('Birth', 1000, False), ('Stand', 4000, True), ('Death', 1300, False)], {'origin': (0, 0, 0), 'chest': (0, 0, 60), 'overhead': (0, 0, 168)},
            [('SNDXASWE', 'Birth', 200), ('SNDXDWAT', 'Death', 0)], [
        trail('Jet', GLOW1, 46, 1.15, (7.0, 10.0, 7.0), LEY, (0, 0, 74), 5.0, 205.0, cone=15.0, fall=330.0, on=flows),
        trail('Drops', STAR, 54, 1.1, (4.0, 6.0, 2.0), LEY, (0, 0, 78), 6.0, 190.0, cone=26.0, fall=330.0, on=flows),
        trail('Rising', STAR, 16, 1.8, (3.0, 5.5, .8), LEY, (0, 0, 14), 190.0, 34.0, cone=10.0, on=flows),
        mist('Haze', (0, 0, SURF), 60, 12, 12, 1.6, (12.0, 26.0, 34.0), flows, colours=((.42, .62, 1.0), (.32, .48, 1.0), (.16, .20, .7)), alpha=(0, 60, 0), cone=88.0)])
    base = k.limb('Basin', k.life.move([(0, (0, 0, -64)), (t(420), (0, 0, 4)), (t(520), (0, 0, 0))], [(0, (0, 0, 0)), (.45, (0, 0, 0)), (1, (0, 0, -66))]))
    W = {base: 1.0}
    with k.veil(None, [(0, 1.0), (.85, 1.0), (1, 0.0)]):
        k.lathe(W, [(40, 0), (42, 5), (33, 9), (19, 15), (14, 22), (18, 29), (36, 36), (52, 41), (57, 48), (59, 52), (55, 54), (51, 50), (47, SURF - 2), (30, 36), (6, 33)],
                ['gold', 'scroll', 'gold', 'ivory', 'gold', 'gold', 'scroll', 'arches', 'gold', 'gold', 'gold', 'gold', 'crystal', 'crystal'], 24)
        k.lathe(W, [(7, SURF - 4), (8, 52), (4.6, 58), (4.4, 66), (8.4, 72), (6.2, 76), (2, 75)], ['gold', 'gold', 'gold', 'scroll', 'gold', 'gold'], 12)
        for i in range(8):                                      # consoles under the rim, a stone on each
            a = 45 * i + 22.5
            k.rod([polar(37, a, 7), polar(45, a, 14), polar(37, a, 26), polar(47, a, 36), polar(57, a, 46)], lambda f: 3.0 - 1.1 * f, W, 4, n=9)
            k.bead(polar(60.5, a, 47), 3.4, W)
    water = k.limb('Water', k.life.size([(0, .01), (t(420), .01), (t(620), 1.05), (t(700), 1.0)], [(0, 1.0), (.4, .01)]), at=(0, 0, SURF), on=base)
    still = k.limb('WaterTurn', k.life.turning(9000, 1), at=(0, 0, SURF), on=water)
    with k.veil(rest=.95, tint=(.62, .82, 1.0)):
        k.ring((0, 0, SURF), 3, 50, {still: 1.0}, 2, 24, 3)
        k.seal('seali', (0, 0, SURF + 1.2), 50, {still: 1.0}, 0.0, .62, 24)
    k.flatp('lightb', (0, 0, SURF + 2), 66, {water: 1.0})
    up = k.limb('Fountain', k.life.size([(0, .01), (t(520), (.5, .5, .01)), (t(680), (1.05, 1.05, 1.15)), (t(780), 1.0)], [(0, 1.0), (.30, (1.1, 1.1, .02)), (1, .01)]), at=(0, 0, 70), on=base)
    turn = k.limb('FountainTurn', k.life.sway(UP, 9, 4000), at=(0, 0, 70), on=k.limb('FountainBeat', k.life.pulse(.95, 1.05, 900), at=(0, 0, 70), on=up))
    with k.veil(rest=.95, tint=(.66, .84, 1.0)):
        for i in range(8):                                      # jets that bend down into the basin
            a, far, high = 45 * i, 43 if i % 2 else 33, 34 if i % 2 else 58
            line = [polar(4 + (far - 4) * f, a, 72 + 4 * high * f * (1 - f) + (SURF - 72) * f * f) for f in (j / 8.0 for j in range(9))]
            for side in (polar(1, a + 90), None):
                k.ribbon(line, lambda f: 3.2 + 2.6 * f, {turn: 1.0}, (2, 7)[i % 2], side or (lambda f, a=a: KB.unit(add(polar(.55, a), UP, .8))), 1.3)
    with k.veil(rest=.9, tint=(.56, .74, 1.0)):
        k.beam((0, 0, 0), [(4.5, 74, .02), (6.5, 118, .35), (11, 146, 1.0)], {turn: 1.0}, 9, 3)
    g = k.limb('Glow', k.life.pulse(.92, 1.08, 1500), at=(-3, 0, 92), on=up, face=True)
    with k.veil(rest=.8):
        k.glare((-3, 0, 92), 66, g, 'b')
    k.pic('spark', (3, 0, 142), 24, 24, {k.limb('Tip', k.life.pulse(.7, 1.15, 640), at=(3, 0, 142), on=up, face=True): 1.0})
    # lotus flowers of light
    for i in range(6):
        a, r = 60 * i + 12, 92 if i % 2 else 78
        c = polar(r, a, 8)
        u = k.limb('Lotus%dUp' % i, k.life.size([(0, .01), (t(560 + 50 * i), .01), (min(1, t(740 + 50 * i)), 1.0)], [(0, 1.0), (.5, .01)]), at=c)
        w = k.limb('Lotus%d' % i, k.life.hover(2.4, 2000), k.life.turning(8000, 1 if i % 2 else -1), at=c, on=u)
        tints = ((1.0, .78, .40), (.52, .72, 1.0)) if i % 2 else ((.56, .76, 1.0), (1.0, .82, .46))
        for ring, (n, low, long_, wide, tint) in enumerate(((7, 24, 12.5, 6.0, tints[0]), (5, 58, 9.0, 4.6, tints[1]))):
            with k.veil(rest=1.0, tint=tint):
                for j in range(n):
                    b = 360.0 * j / n + 20 * ring
                    out = add(polar(math.cos(math.radians(low)), b), UP, math.sin(math.radians(low)))
                    k.pic('petal', add(add(c, polar(2.0, b)), out, long_), wide, long_, {w: 1.0}, polar(1, b + 90), out)
        k.pic('spark', add(c, UP, 9), 15, 15, {k.limb('Lotus%dHeart' % i, k.life.pulse(.7, 1.2, 700 + 90 * i), at=add(c, UP, 9), on=u, face=True): 1.0})
    s = k.grown('Seal', t(300), .1, B, (30000, 1), end=1.2)
    a, b, r = up_down(t(300), .55, .14, 1.0)
    with k.veil(a, b, r):
        k.seal('seali', (0, 0, 5), 128, {s: 1.0}, .34, 1.0, 40)
    with k.veil(*up_down(t(300), .5)):
        k.flatp('lightb', (0, 0, 4), 165, {s: 1.0})
    return K.fitted(k.made(), ('Basin', (0, 0, 78), 118, 20, 14), (-62, -62, 0, 62, 62, 150))


def effects(hand):
    """{file: model}"""
    out = {'RoyalHand': royalhand(hand), 'SunWall': sunwall(), 'PhoenixSlash': phoenixslash(), 'RoyalSun': royalsun(), 'SunFlare': sunflare()}
    out.update({'Suns%d' % n: suns(n) for n in range(1, 9)})
    return out
