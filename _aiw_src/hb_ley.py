"""The spells of young Illidan to look at, the fists of a mage (2026-12-31, hb_lux.py is the kit): violet of the ley lines, blue of the Well; its vortex,
its signs, its water.

    effects(hand) -> {file: model}              hand: hb_fists.fist(Illidan's model), his own fist

    LeyLine LeyRush LeyTrail LeyStop            Ley Rush: the line lights up, the comet he is, what burns behind him, where he stands
    FistFan FistBlow LeyGeyser                  Hundred Fists: the arms of light behind him, one of the blows, the uppercut
    FistLight FistShock                         Spellfists: gauntlets of signs, the seal the third blow prints
    Eternity                                    Fist of Eternity

FistBlow is pale: the script tints it violet and blue in turn (HB_FistFx)."""
import math
import random

from hb_lux import *
from hb_lux import F, GLOW1, HB, HF, KB, LEY, STAR, UP, VIOLET, VK, add, polar

DUSK = ((.34, .34, .52), (.24, .24, .42), (.14, .12, .28))
BLUE, PALE, DEEP = (.62, .80, 1.0), (.95, .92, 1.0), (.50, .58, 1.0)


def crown(k, r0, r1, h, W, tips, seed):
    """water that is thrown up in a ring: streams that part into tips"""
    rnd = random.Random(seed)
    jag, n = [rnd.uniform(.62, 1.05) for _ in range(tips)], tips * 5
    rows, uvs = [], []
    for i in range(n + 1):
        f = i / float(n) * tips
        j, u, a = int(f) % tips, f - int(f), 360.0 * i / n
        top = h * jag[j] * (.42 + .58 * math.sin(math.pi * u) ** 1.4)
        rows.append([add(polar(r0 + (r1 - r0) * (top * g / h) ** 1.35, a), UP, top * g) for g in (m / 4.0 for m in range(5))])
        uvs.append([((2.08 + .84 * abs(2 * u - 1)) / 8.0, 1.6 * m / 4.0) for m in range(5)])
    k.put('water', VK.loft(rows, uvs, W, 80))


def crystals(k, n, r0, r1, h0, h1, B, t0, seed, stay=.7):
    """arcane crystals break out of the ground t0 ms after the start"""
    t = lambda ms: ms / float(B)
    for i in range(n):
        rnd = random.Random(seed + i)
        a = 360.0 * i / n + rnd.uniform(-9, 9)
        p, h = polar(rnd.uniform(r0, r1), a), rnd.uniform(h0, h1)
        w = k.limb('Crystal%d' % i, k.life.size([(0, .01), (t(t0), .01), (t(t0 + 80), (1.1, 1.1, 1.2)), (t(t0 + 170), 1.0), (stay, 1.0), (min(.99, stay + .16), (.7, .7, .02))]), at=p)
        g, q = HF.shard_geo(h, h * .17, seed + i), KB.turned((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0), rnd.uniform(18, 36))
        g.P, g.N, g.W = [add(p, HF._rot(q, x)) for x in g.P], [HF._rot(q, x) for x in g.N], [{w: 1.0}] * len(g.P)
        k.put('gem', g)


# --------------------------------------------------------------------------- Ley Rush
def leyline():
    """a stretch of the ley line, 200 long from where it stands (+x): it lights up before he runs along it"""
    B = 1100.0
    t = lambda ms: ms / B
    k = Lux('HighborneLeyLine', seqs(1100), motes=[trail('Rising', STAR, 40, .8, (4.0, 6.0, 1.0), LEY, (100, 0, 6), 90.0, 90.0, cone=8.0, on={'Birth': [(0, 1.0), (t(520), .6), (t(760), 0.0)]})])
    line = [(-6 + 212 * f, 0, 6) for f in (j / 6.0 for j in range(7))]
    s = k.limb('Open', k.life.size([(0, (1, .15, 1)), (t(110), (1, 1.15, 1)), (t(200), 1.0), (1, (1, .55, 1))]))
    keys = lambda a: [(0, 0.0), (t(70), a), (t(300), a * .8), (t(620), 0.0)]
    with k.veil(keys(.62), tint=(.62, .56, 1.0)):
        k.ribbon(line, lambda f: 30 + 5 * math.sin(6 * f), {s: 1.0}, 2, (0, 1, 0), 1.6)
        k.ribbon([add(p, UP, 1.5) for p in line], lambda f: 8 + 3 * math.sin(9 * f + 1), {s: 1.0}, 0, (0, 1, 0), 2.2)
    with k.veil(keys(1.0), tint=(.66, .70, 1.0)):
        k.band([add(p, UP, 3) for p in line], 21, {s: 1.0}, (0, 1, 0), 'band')
    return k.made()


def leyrush():
    """the comet he is while he follows the line: a bow wave (+x), light that winds round him, a wake"""
    c = (0, 0, 54)
    k = Lux('HighborneLeyRush', seqs(90, 480, 420), sounds=[('SNDXAEBL', 'Birth', 0)], motes=[
        trail('Sparks', STAR, 130, .55, (7.0, 9.0, 1.0), LEY, (-30, 0, 45), 64.0, 30.0),
        trail('Glow', GLOW1, 50, .36, (26.0, 20.0, 4.0), VIOLET, (-20, 0, 50), 40.0, 10.0)],
        tails=[tail('Round%d' % i, add(c, (-6, 47 * math.cos(2.0944 * i), 47 * math.sin(2.0944 * i))), 7.5, (.60, .78, 1.0) if i else (.92, .60, 1.0), .50, hang='Spin', rate=60) for i in range(3)]
        + [tail('Wake', (-24, 0, 50), 34.0, (.42, .28, 1.0), .46, alpha=.7, rate=40)])
    q = k.limb('Bow', k.life.size([(0, (.3, .5, .5)), (1, 1.0)], [(0, 1.0), (.5, (1.5, .55, .55)), (1, (1.8, .10, .10))]), at=c)
    k.limb('Spin', k.life.turning(240, 1, (1, 0, 0)), at=c, on=q)
    turn = k.limb('Turn', k.life.turning(480, 1, (1, 0, 0)), at=c, on=q)
    there = ([(0, .3), (1, 1.0)], [(0, 1.0), (.5, .6), (1, 0.0)])
    with k.veil(*there):
        rnd = random.Random(7)
        for i in range(9):                                      # from the fist in front over the body and away
            a = 40.0 * i + rnd.uniform(-8, 8)
            o = lambda d, a=a: (0.0, math.cos(math.radians(a + d)), math.sin(math.radians(a + d)))
            far, w, sw = rnd.uniform(150, 240), rnd.uniform(8, 13), rnd.uniform(24, 50)
            shape = [(82, 3), (70, 20), (44, 36), (6, 47), (-40, 50), (-40 - far * .5, 40), (-40 - far, 16)]
            line = [add((x, 0, 54), o(sw * j / 6.0), r) for j, (x, r) in enumerate(shape)]
            k.ribbon(line, lambda f, w=w: w * min(1.0, .25 + 3.2 * f) * (1 - f) ** .55 + .3, {turn: 1.0}, (0, 2, 1, 5, 7)[i % 5], lambda f, o=o, sw=sw: KB.cross((1, 0, 0), o(sw * f)), 1.6)
        tip = k.limb('Tip', k.life.pulse(.85, 1.15, 160), at=(74, 0, 54), on=q, face=True)
        k.glare((74, 0, 54), 56, tip, 'b')
        k.pic('spark', (78, 0, 54), 46, 46, {tip: 1.0})
    with k.veil(*there, tint=(.72, .80, 1.0)):                  # rings of signs he runs through
        for x, r, ms, way in ((34, 42, 700, 1), (-16, 55, 900, -1)):
            k.runeband((x, 0, 54), r, 8.5, {k.limb('Signs%d' % (way > 0), k.life.turning(ms, way, (1, 0, 0)), at=(x, 0, 54), on=q): 1.0}, (0, 1, 0), (0, 0, 1), (1, 0, 0))
    return k.made()


def leytrail():
    """what burns on behind him, 150 long from where it stands (-x to +x): signs on the ground, a low curtain of light over them"""
    B = 1800.0
    t = lambda ms: ms / B
    k = Lux('HighborneLeyTrail', seqs(1800), motes=[
        trail('Embers', STAR, 26, .9, (4.0, 6.0, 1.0), VIOLET, (0, 0, 8), 110.0, 46.0, cone=10.0, on={'Birth': [(0, 1.0), (t(1100), .5), (t(1350), 0.0)]})])
    line = [(-78 + 156 * f, 0, 6) for f in (j / 6.0 for j in range(7))]
    s = k.limb('Signs', k.life.size([(0, (1, .2, 1)), (t(120), (1, 1.2, 1)), (t(240), 1.0), (1, (1, .7, 1))]))
    with k.veil([(0, 0.0), (t(80), 1.0), (t(1000), .8), (1, 0.0)], tint=(.80, .48, 1.0)):
        k.band(line, 25, {s: 1.0}, (0, 1, 0), 'band')
    f = k.limb('Curtain', k.life.size([(0, (1, 1, .2)), (t(130), (1, 1, 1.25)), (t(300), 1.0), (t(1000), (1, 1, .7)), (t(1600), (1, 1, .05))]))
    with k.veil([(0, .60), (t(600), .45), (t(1600), 0.0)], tint=(.72, .56, 1.0)):
        for y, col, hi, ph in ((-22, 0, 44, 0.0), (22, 2, 36, 2.0)):
            pts = [(-78 + 156 * g, y + 7 * math.sin(7 * g + ph), 0) for g in (j / 8.0 for j in range(9))]
            rows = [[p, add(add(p, UP, hi * (.75 + .35 * math.sin(11 * j + ph))), (-16, 0, 0))] for j, p in enumerate(pts)]
            k.put('stream', VK.loft(rows, [[((col + .08 + .84 * j / 8.0) / 8.0, 0.0), ((col + .08 + .84 * j / 8.0) / 8.0, .55)] for j in range(9)], {f: 1.0}, 80))
    return k.made()


def leystop():
    """where he comes to a stand: a seal stands upright in the air, a wave runs over the ground"""
    B = 1100.0
    t = lambda ms: ms / B
    c = (0, 0, 84)
    k = Lux('HighborneLeyStop', seqs(1100), sounds=[('SNDXAEBT', 'Birth', 0), ('SNDXAOSH', 'Birth', 20)], motes=[
        trail('Sparks', STAR, 360, .7, (7.0, 10.0, 2.0), LEY, (0, 0, 50), 40.0, 300.0, cone=85.0, fall=320.0, on={'Birth': [(0, 1.0), (t(90), 0.0)]}),
        mist('Dust', (0, 0, 8), 70, 130, 110, .8, (18.0, 44.0, 62.0), {'Birth': [(0, 1.0), (t(90), 0.0)]}, colours=DUSK, alpha=(0, 110, 0), cone=88.0)])
    a = k.limb('Seal', k.life.size([(0, .15), (t(110), 1.12), (t(210), 1.0), (t(620), 1.04), (1, 1.5)]), at=c, face=True)
    for lo, hi, ms, way in ((0.0, .60, 3200, -1), (.60, 1.0, 5200, 1)):
        with k.veil([(0, 0.0), (t(50), 1.0), (t(560), .9), (1, 0.0)]):
            k.seal('seali', c, 104, {k.limb('Turn%d' % (way > 0), k.life.turning(ms, way, (1, 0, 0)), at=c, on=a): 1.0}, lo, hi, 40, (0, 1, 0), (0, 0, 1))
    with k.veil([(0, .9), (t(400), .5), (t(900), 0.0)]):
        k.glare(add(c, (-10, 0, 0)), 140, a, 'b')
    s = k.limb('Wave', k.life.size([(0, (.08, .08, 1)), (t(330), (.84, .84, 1)), (t(560), 1.0)]))
    with k.veil([(0, 1.0), (t(330), .85), (t(560), 0.0)], tint=(.62, .66, 1.0)):
        k.hem(215, 9, 32, {s: 1.0}, 8)
    with k.veil([(0, 1.0), (t(300), .8), (t(600), 0.0)]):
        k.ring((0, 0, 7), 110, 205, {s: 1.0}, 6, 32, 4, 16.0)
    k.flare('Blink', c, 100, 'w', 0, 260, B, 150, near=14)
    return k.made()


# --------------------------------------------------------------------------- Hundred Fists
def _aimed(o, back):
    """the turn that sets his fist with the knuckles to `o` and the back of the hand to `back`"""
    b = KB.unit(tuple(p - KB.dot(back, o) * q for p, q in zip(back, o)))
    z = tuple(-q for q in o)
    y = KB.cross(z, b)
    return tuple((b[i], y[i], z[i]) for i in range(3))


def fistfan(tiny):
    """behind his back opens a fan of arms made of light; they strike in turn"""
    n, T, c = 8, 640, (-10, 0, 80)
    k = Lux('HighborneFistFan', seqs(170, T, 260), sounds=[('SNDXMABS', 'Birth', 0)], motes=[
        trail('Sparks', STAR, 40, .5, (4.0, 6.0, 1.0), LEY, (-14, 0, 92), 100.0, 30.0)])
    u = k.limb('Fan', k.life.size([(0, .2), (.7, 1.12), (1, 1.0)], [(0, 1.0), (1, .3)]), at=c)
    arms = []
    for i in range(n):
        f = 2.0 * i / (n - 1) - 1
        a = math.radians(104 * f)
        o = KB.unit((-.72 * math.cos(a) - .16, math.sin(a), .74 * math.cos(a) + .10))       # (the fan leans back: one sees it from everywhere)
        phase = ((i * 3) % n) / float(n)
        strike = [(0.0, 0.0), (.14, -9.0), (.26, 20.0), (.44, 8.0), (.7, 0.0), (1.0, 0.0)]
        at = lambda g: next(p[1] + (q[1] - p[1]) * (g - p[0]) / (q[0] - p[0]) for p, q in zip(strike, strike[1:]) if p[0] <= g <= q[0])
        keys = [(int(T * j / 12.0), tuple(q * at((j / 12.0 + phase) % 1.0) for q in o)) for j in range(13)]
        spread = k.limb('Arm%d' % i, k.life.lean((1, 0, 0), [(0, 80.0 * f), (.7, -4.0 * f), (1, 0.0)], [(0, 0.0), (1, 40.0 * f)]), at=c, on=u)
        arms.append((o, k.limb('Fist%d' % i, KB.track(b'KGTR', keys, 1, k.life.loop(T)), at=c, on=spread)))
    seen = ([(0, 0.0), (.5, 1.0)], [(0, 1.0), (1, 0.0)])
    for own, tint, glow in ((0, (.90, .70, 1.0), (.86, .46, 1.0)), (1, BLUE, (.44, .56, 1.0))):
        with k.veil(*seen, rest=.92, tint=tint):
            for o, w in arms[own::2]:
                k.put('might', HB._fit(tiny, 1.85, _aimed(o, (-.5, 0, 1.0)), add(c, o, 104.0), w))
        with k.veil(*seen, rest=1.0, tint=glow):                # the arm: light that comes out of his shoulders
            for o, w in arms[own::2]:
                side = KB.unit(KB.cross(o, (1, 0, 0)))
                for s in (side, KB.cross(o, side)):
                    k.band([add(c, o, 96 - 78 * g) for g in (j / 3.0 for j in range(4))], lambda g: 14 * (1 - .5 * g), {w: 1.0}, s)
    return k.made()


def fistblow(small):
    """one of a hundred: a fist of light flies in (along x) and bursts where the effect stands. Pale: the script gives it its colour"""
    B = 600.0
    t = lambda ms: ms / B
    k = Lux('HighborneFistBlow', seqs(600), motes=[trail('Sparks', STAR, 260, .42, (6.0, 8.0, 1.0), LEY, (0, 0, 0), 8.0, 210.0, on={'Birth': [(0, 0.0), (t(90), 1.0), (t(150), 0.0)]})])
    q = k.limb('Hand', k.life.move([(0, (-150, 0, 0)), (t(60), (-62, 0, 0)), (t(105), (-6, 0, 0)), (1, (8, 0, 0))]), k.life.size([(0, .7), (t(60), 1.0), (t(120), 1.0), (t(260), 1.35)]))
    with k.veil([(0, .2), (t(30), 1.0), (t(150), 1.0), (t(290), 0.0)], tint=PALE):
        k.put('might', HB._fit(small, 2.9, HB.LEVEL, (0, 0, 0), q))
    w = k.limb('Tail', k.life.size([(0, 1.0), (t(105), 1.0), (t(230), (.25, 1.3, 1.3))]), on=q)
    with k.veil([(0, .4), (t(40), 1.0), (t(120), .9), (t(230), 0.0)], tint=(.90, .84, 1.0)):
        for a in range(0, 180, 60):
            k.band([(-4 - 150 * f, 0, 0) for f in (j / 3.0 for j in range(4))], lambda f: 25 * (1 - .5 * f), {w: 1.0}, (0, math.cos(math.radians(a)), math.sin(math.radians(a))))
    k.flare('Flash', (0, 0, 0), 60, 'w', 88, 250, B, 84, near=6)
    # a ring that opens across the blow
    across = lambda a: (0.0, math.cos(math.radians(a)), math.sin(math.radians(a)))
    for i, (r, wide, t0, x) in enumerate(((58, 13, 92, 4), (40, 8, 140, -14))):
        s = k.limb('Ring%d' % i, k.life.size([(0, .01), (t(t0), .08), (t(t0 + 150), .88), (t(t0 + 300), 1.12)]), at=(x, 0, 0))
        with k.veil([(0, 0.0), (t(t0), 0.0), (t(t0 + 20), 1.0), (t(t0 + 150), .8), (t(t0 + 300), 0.0)], tint=(.92, .88, 1.0)):
            for j in range(4):
                k.band([add((x, 0, 0), across(90 * j + 15 * f), r) for f in range(7)], wide, {s: 1.0}, lambda f, j=j: across(90 * j + 90 * f))
    return k.made()


def leygeyser():
    """the uppercut: the ley line under them bursts out of the ground"""
    B = 1500.0
    t = lambda ms: ms / B
    up = {'Birth': [(0, 1.0), (t(420), .8), (t(560), 0.0)]}
    k = Lux('HighborneLeyGeyser', seqs(1500), sounds=[('SNDXACWD', 'Birth', 0), ('SNDXAOWS', 'Birth', 0)], motes=[
        trail('Drops', STAR, 330, 1.0, (8.0, 12.0, 2.0), LEY, (0, 0, 30), 40.0, 480.0, cone=22.0, fall=760.0, on=up),
        trail('Foam', GLOW1, 90, .8, (16.0, 26.0, 10.0), LEY, (0, 0, 20), 30.0, 400.0, cone=9.0, fall=420.0, on=up),
        mist('Dust', (0, 0, 8), 60, 130, 90, .8, (18.0, 44.0, 62.0), {'Birth': [(0, 1.0), (t(110), 0.0)]}, colours=DUSK, alpha=(0, 110, 0), cone=88.0)])
    p = k.limb('Pillar', k.life.size([(0, (.3, .3, .05)), (t(150), (1.1, 1.1, 1.12)), (t(260), 1.0), (t(640), (.9, .9, 1.02)), (t(1100), (.12, .12, 1.10))]))
    turn = k.limb('PillarTurn', k.life.turning(900, 1), on=p)
    keys = [(0, .8), (t(90), 1.0), (t(640), .85), (t(1100), 0.0)]
    with k.veil(keys, tint=(.58, .66, 1.0)):
        k.beam((0, 0, 0), [(44, 0, .02), (25, 70, .12), (21, 200, .42), (34, 330, 1.0)], {turn: 1.0}, 18, 3)
    with k.veil(keys):
        for i in range(8):                                      # streams that wind up and bend over at the top
            a, sw, col = 45.0 * i, 150.0, (2, 0, 5, 1)[i % 4]
            line = [polar(34 - 14 * math.sin(math.pi * min(1, f * 1.3)) + 74 * max(0.0, f - .62) ** 1.4 * 3, a + sw * f, 330 * math.sin(min(1.0, f * 1.08) * math.pi / 2)) for f in (j / 9.0 for j in range(10))]
            k.ribbon(line, lambda f: 12 * math.sin(math.pi * min(1, .15 + .85 * f)) ** .7 + .4, {turn: 1.0}, col, lambda f, a=a, sw=sw: polar(1, a + sw * f + 90), 1.7)
    c = k.limb('Crown', k.life.size([(0, (.2, .2, .01)), (t(170), (.86, .86, 1.0)), (t(300), (1.0, 1.0, .9)), (t(560), (1.16, 1.16, .05))]))
    with k.veil([(0, .9), (t(330), .8), (t(560), 0.0)], tint=BLUE):
        crown(k, 52, 118, 96, {c: 1.0}, 11, 5)
    s = k.limb('Wave', k.life.size([(0, (.08, .08, 1)), (t(330), (.84, .84, 1)), (t(560), 1.0)]))
    with k.veil([(0, 1.0), (t(330), .85), (t(560), 0.0)], tint=(.62, .66, 1.0)):
        k.hem(180, 9, 28, {s: 1.0}, 8)
    q = k.limb('Seal', k.life.size([(0, (.2, .2, 1)), (t(110), (1.08, 1.08, 1)), (t(200), 1.0)]))
    with k.veil([(0, 0.0), (t(60), 1.0), (t(700), .7), (t(1300), 0.0)]):
        k.seal('seali', (0, 0, 7), 120, {k.limb('SealTurn', k.life.turning(6000, -1), on=q): 1.0}, 0.0, 1.0, 36)
    k.flare('Blink', (0, 0, 60), 120, 'b', 0, 300, B, 150, near=24)
    return k.made()


# --------------------------------------------------------------------------- Spellfists
def fistlight():
    """on each of his hands while the Spellfists wait: a gauntlet of signs that draws bands of light. The game holds it at his wrist: its middle
    is where the fist is"""
    f = (1.2, 0, -11)
    k = Lux('HighborneFistLight', seqs(220, 1200, 300), motes=[
        trail('Sparks', STAR, 26, .5, (3.5, 5.0, .5), LEY, f, 14.0, 24.0),
        trail('Glow', GLOW1, 20, .30, (9.0, 7.0, 2.0), VIOLET, f, 6.0, 8.0)],
        tails=[tail('Violet', add(f, (0, 0, -5)), 8.0, (.74, .40, 1.0), .34, rate=50, alpha=.85), tail('Blue', add(f, (0, 0, 7)), 4.5, (.40, .70, 1.0), .44, rate=50, alpha=.85)])
    q = k.limb('Core', k.life.size([(0, .1), (.7, 1.2), (1, 1.0)], [(0, 1.0), (1, .02)]), at=f)
    s = k.limb('Beat', k.life.pulse(.85, 1.2, 300), at=f, on=q, face=True)
    k.glare(f, 23, s, 'p')
    k.glare(add(f, (1, 0, 0)), 14, s, 'b')
    k.pic('spark', add(f, (3, 0, 0)), 13, 13, {s: 1.0})
    for i, (z, r, high, ms, way, tint) in enumerate(((9.0, 9.4, 3.6, 1200, 1, (.86, .70, 1.0)), (0.5, 11.6, 3.0, 1200, -1, (.60, .80, 1.0)))):
        c = add(f, (0, 0, z))
        with k.veil(rest=1.0, tint=tint):
            k.runeband(c, r, high, {k.limb('Ring%d' % i, k.life.turning(ms, way), at=c, on=q): 1.0}, times=1, n=14)
    return k.made()


def fistshock():
    """the third blow of the Spellfists prints a seal into the ground, 250 wide, and crystals break out"""
    B = 1300.0
    t = lambda ms: ms / B
    k = Lux('HighborneFistShock', seqs(1300), sounds=[('SNDXAOWS', 'Birth', 10), ('SNDXAUFN', 'Birth', 40)], motes=[
        mist('Dust', (0, 0, 10), 90, 170, 110, .8, (18.0, 44.0, 62.0), {'Birth': [(0, 1.0), (.09, 0.0)]}, colours=DUSK, alpha=(0, 120, 0), cone=88.0),
        trail('Sparks', STAR, 300, .7, (7.0, 10.0, 2.0), LEY, (0, 0, 30), 50.0, 300.0, cone=70.0, fall=480.0, on={'Birth': [(0, 1.0), (.07, 0.0)]})])
    for lo, hi, n, ms, way, t0, s0 in ((0.0, .60, 'Print', 7000, -1, 0, .25), (.60, 1.0, 'PrintRing', 12000, 1, 40, .5)):
        a = k.limb(n, k.life.size([(0, (.01, .01, 1)), (t(t0 + 10), (s0, s0, 1)), (t(t0 + 100), (1.06, 1.06, 1)), (t(t0 + 180), 1.0), (1, (1.04, 1.04, 1))]))
        with k.veil([(0, 0.0), (t(t0 + 20), 1.0), (t(700), .8), (1, 0.0)]):
            k.seal('seali', (0, 0, 7), 190, {k.limb(n + 'Turn', k.life.turning(ms, way), on=a): 1.0}, lo, hi, 40)
    s = k.limb('Wave', k.life.size([(0, (.10, .10, 1)), (t(330), (.84, .84, 1)), (t(560), 1.0)]))
    with k.veil([(0, 1.0), (t(330), .85), (t(560), 0.0)], tint=(.70, .62, 1.0)):
        k.hem(240, 9, 34, {s: 1.0}, 8)
    q = k.limb('Cracks', k.life.size([(0, (.2, .2, 1)), (t(80), 1.0)]))
    with k.veil([(0, 1.0), (t(500), .8), (t(950), 0.0)]):
        k.cracks(205, 9, {q: 1.0}, 9)
    crystals(k, 7, 84, 150, 40, 78, B, 40, 90, .66)
    k.flare('Blink', (0, 0, 50), 120, 'p', 0, 320, B, 170, near=16)
    return k.made()


# --------------------------------------------------------------------------- Fist of Eternity
def eternity(hand):
    """the Well opens in the sky, its fist comes down in bracelets of signs (it strikes after 440 ms), a crown of water stands up; 400 wide"""
    B, R0, SKY = 2600.0, 400.0, 440.0
    t = lambda ms: ms / B
    k = Lux('HighborneFistOfEternity', seqs(2600), sounds=[('SNDXAEBT', 'Birth', 0), ('SNDXAHTC', 'Birth', 430), ('SNDXAOWS', 'Birth', 440), ('SNDXACWD', 'Birth', 450)], motes=[
        mist('Dust', (0, 0, 14), 210, 300, 130, 1.0, (30.0, 74.0, 104.0), {'Birth': [(0, 0.0), (t(430), 1.0), (t(560), 0.0)]}, colours=DUSK, alpha=(0, 120, 0), cone=88.0),
        trail('Drops', STAR, 620, 1.1, (9.0, 13.0, 2.0), LEY, (0, 0, 40), 150.0, 520.0, cone=48.0, fall=760.0, on={'Birth': [(0, 0.0), (t(436), 1.0), (t(560), 0.0)]}),
        trail('Sparks', STAR, 300, .9, (8.0, 12.0, 2.0), VIOLET, (0, 0, 30), 120.0, 420.0, cone=84.0, fall=520.0, on={'Birth': [(0, 0.0), (t(430), 1.0), (t(520), 0.0)]}),
        trail('Rising', STAR, 90, 1.3, (5.0, 8.0, 1.0), LEY, (0, 0, 8), 560.0, 60.0, cone=8.0, on={'Birth': [(0, 0.0), (t(700), 1.0), (t(1900), .8), (t(2200), 0.0)]})])
    lean = KB.quat_rot(KB.turned((0, 1, 0), -22.0))             # the arm leans away from the camera
    way = lambda h: tuple(lean[i][2] * h for i in range(3))
    ex, ey, ez = tuple(lean[i][0] for i in range(3)), (0, 1, 0), way(1.0)
    drop = [(0, SKY - 40), (t(150), SKY - 40), (t(260), 330), (t(350), 180), (t(410), 60), (t(440), 0), (t(500), -10), (t(620), 0), (t(1300), 6), (1, 16)]
    arm = k.limb('Arm', k.life.move([(f, way(h)) for f, h in drop]), k.life.size([(0, .05), (t(130), .10), (t(260), .72), (t(400), 1.0), (t(440), 1.0), (t(480), (1.12, 1.12, .90)), (t(600), 1.0), (1, 1.05)]))
    with k.veil([(0, 0.0), (t(130), 0.0), (t(170), 1.0), (t(1000), 1.0), (t(1450), 0.0)], tint=PALE):       # (the palm to the camera)
        k.put('might', HB._fit(hand, 15.0, KB.rot3(lean, KB.quat_rot(KB.turned(UP, 180.0))), add(way(36.0), UP, 6), arm))
    for i, (h, r, hi, ms, wy) in enumerate(((176, 92, 15, 2600, 1), (222, 98, 17, 3400, -1), (270, 106, 20, 4400, 1))):      # bracelets
        c = way(h)
        a = k.limb('Cuff%d' % i, k.life.size([(0, .4), (t(160), 1.0), (t(440), 1.0), (t(500), 1.12), (t(1000), 1.0), (t(1450), 1.5)]), at=c, on=arm)
        with k.veil([(0, 0.0), (t(110), 1.0), (t(1000), 1.0), (t(1450), 0.0)], tint=(1.0, .80, .46) if i % 2 == 0 else (.66, .78, 1.0)):
            k.runeband(c, r, hi, {k.limb('CuffTurn%d' % i, k.life.turning(ms, wy, ez), at=c, on=a): 1.0}, ex, ey, ez, 3, 36)
    sky = way(SKY)
    m = k.limb('Sky', k.life.size([(0, .05), (t(150), 1.08), (t(230), 1.0), (t(1000), 1.0), (t(1500), .05)]), at=sky)      # the Well in the sky
    for lo, hi, n, ms, wy in ((0.0, .60, 'Maelstrom', 1500, -1), (.60, 1.0, 'SkyRing', 9000, 1)):
        q = k.limb(n, k.life.turning(ms, wy, ez), at=sky, on=m)
        with k.veil([(0, 0.0), (t(60), 1.0), (t(1000), 1.0), (t(1500), 0.0)]):
            k.seal('seali', sky, 235, {q: 1.0}, lo, hi, 48, ex, ey)
    q = k.limb('Funnel', k.life.turning(1100, -1, ez), at=sky, on=m)
    with k.veil([(0, 0.0), (t(90), .85), (t(1000), .75), (t(1450), 0.0)]):
        for i in range(12):
            w0, line = math.radians(30.0 * i), []
            for j in range(10):
                f = j / 9.0
                r, w = 225 - 145 * f ** .8, w0 + math.radians(200 * f)
                line.append(add(add(add(sky, ex, r * math.cos(w)), ey, r * math.sin(w)), ez, -210 * f ** 1.5))
            side = lambda f, w0=w0: KB.unit(add(tuple(.75 * c for c in ez), add(tuple(math.cos(w0 + math.radians(200) * f) * c for c in ex), ey, math.sin(w0 + math.radians(200) * f)), .66))
            k.ribbon(line, lambda f: 21 * math.sin(math.pi * f ** .7) ** .8 + .2 if 0 < f < 1 else .2, {q: 1.0}, (2, 5, 0, 7)[i % 4], side, 1.6)
    q = k.limb('SkyGlow', k.life.size([(0, .1), (t(150), 1.0), (t(1000), 1.0), (t(1450), .1)]), at=sky, face=True)
    with k.veil([(0, 0.0), (t(90), .8), (t(1000), .7), (t(1450), 0.0)]):
        k.glare(sky, 210, q, 'b')
    s = k.limb('Shock', k.life.size([(0, (.01, .01, 1)), (t(436), (.05, .05, 1)), (t(700), (.80, .80, 1)), (t(1000), (1, 1, .3))]))
    with k.veil([(0, 0.0), (t(436), 0.0), (t(450), 1.0), (t(700), .9), (t(1000), 0.0)], tint=(.70, .74, 1.0)):
        k.hem(410, 12, 58, {s: 1.0})
    q = k.limb('Cracks', k.life.size([(0, (.01, .01, 1)), (t(436), (.2, .2, 1)), (t(520), 1.0)]))
    with k.veil([(0, 0.0), (t(436), 0.0), (t(460), 1.0), (t(1100), .85), (t(2000), 0.0)]):
        k.cracks(340, 15, {q: 1.0}, 5)
    for lo, hi, n, ms, wy, t0, s0 in ((0.0, .60, 'Print', 9000, -1, 436, .2), (.60, 1.0, 'PrintRing', 26000, 1, 470, .5)):       # the seal that stays
        a = k.limb(n, k.life.size([(0, (.01, .01, 1)), (t(t0), (s0, s0, 1)), (t(t0 + 110), (1.05, 1.05, 1)), (t(t0 + 200), 1.0), (1, (1.04, 1.04, 1))]))
        with k.veil([(0, 0.0), (t(t0), 0.0), (t(t0) + .02, 1.0), (t(1700), .8), (t(2500), 0.0)]):
            k.seal('seali', (0, 0, 7), R0, {k.limb(n + 'Turn', k.life.turning(ms, wy), on=a): 1.0}, lo, hi, 48)
    g = k.limb('Pool', k.life.size([(0, .01), (t(436), .2), (t(700), 1.0), (1, 1.05)]))
    with k.veil([(0, 0.0), (t(436), 0.0), (t(470), .7), (t(1700), .4), (t(2500), 0.0)]):
        k.flatp('lightb', (0, 0, 5), 500, {g: 1.0})
    for i, (r0, r1, h, t0, dur, seed) in enumerate(((130, 262, 200, 440, 660, 3), (76, 150, 270, 470, 600, 8))):       # the crown of water
        c = k.limb('Crown%d' % i, k.life.size([(0, (.3, .3, .01)), (t(t0), (.3, .3, .01)), (t(t0 + dur * .38), (.86, .86, 1.0)), (t(t0 + dur * .62), (1.0, 1.0, .9)), (t(t0 + dur), (1.14, 1.14, .05))]))
        with k.veil([(0, 0.0), (t(t0), 0.0), (t(t0 + 40), .9), (t(t0 + dur * .7), .75), (t(t0 + dur), 0.0)], tint=BLUE):
            crown(k, r0, r1, h, {c: 1.0}, 17 - 6 * i, seed)
    for i in range(8):                                          # pillars of light
        a = 45 * i + 22.5
        p, t0 = polar(R0 * .81, a), t(560 + 34 * i)
        w = k.limb('Pillar%d' % i, k.life.size([(0, (.1, .1, .01)), (t0, (.1, .1, .01)), (t0 + t(150), (1.0, 1.0, 1.1)), (t0 + t(260), 1.0), (t(1900), (.7, .7, 1)), (t(2300), (.05, .05, 1.1))]), at=p)
        with k.veil([(0, 0.0), (t0, 0.0), (t0 + .03, 1.0), (t(1700), .8), (t(2300), 0.0)], tint=DEEP):
            k.beam(p, [(23, 0, .02), (20, 170, .40), (18, 300, 1.0)], {w: 1.0}, 12, 2)
        f = k.limb('Knot%d' % i, k.life.size([(0, .01), (t0, .01), (t0 + t(110), 1.0), (t(1900), .8), (t(2300), .01)]), at=add(p, UP, 16), face=True)
        k.glare(add(p, UP, 16), 46, f, 'b')
        k.pic('spark', add(add(p, UP, 16), (4, 0, 0)), 42, 42, {f: 1.0})
    crystals(k, 11, 160, 240, 66, 130, B, 450, 60, .70)
    q = k.limb('Flash', k.life.size([(0, .01), (t(430), .01), (t(480), 1.0), (t(620), 1.15), (t(740), .02)]), at=(0, 0, 60), face=True)
    with k.veil([(0, 0.0), (t(430), 0.0), (t(450), 1.0), (t(560), .6), (t(740), 0.0)]):
        k.glare((0, 0, 60), 280, q, 'b')
        k.glare((3, 0, 60), 150, q, 'p')
        k.pic('spark', (10, 0, 60), 400, 400, {q: 1.0})
        k.star((8, 0, 60), 360, q, 15, 4, thin=.06)
    return k.made()


def effects(hand):
    """{file: model}"""
    import rf_lod as LO
    near = HB._cut(hand, 17.0)
    return {'LeyLine': leyline(), 'LeyRush': leyrush(), 'LeyTrail': leytrail(), 'LeyStop': leystop(), 'FistFan': fistfan(LO.lighter(HB._cut(hand, 12.0), 150)), 'FistBlow': fistblow(LO.lighter(near, 620)),
            'LeyGeyser': leygeyser(), 'FistLight': fistlight(), 'FistShock': fistshock(), 'Eternity': eternity(HB._cut(hand, 15.5))}
