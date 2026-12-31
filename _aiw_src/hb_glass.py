"""Lady Vashj's spells to look at, the Queen's foremost handmaiden (2026-12-31, hb_lux.py is the kit): rose violet, pearl and gold; mirrors, crowns, the
peacock's tail, petals.

    effects() -> {file: model}

    RoseArrow FallenCrown           Out of Favour: her arrow, and the crown that breaks over whom it strikes
    QueenMirror GlassFlash          The Queen's Mirror and the five of the hall; the glass when its reflection shoots
    PeacockFan FanFlare AweStars    Borrowed Splendour: the light behind her, how it flares up, who has seen it
    HallFloor                       Hall of Mirrors"""
import math
import random

from hb_lux import *
from hb_lux import F, GOLD, HB, KB, PETAL, ROSE, STAR, UP, VK, add, cell, polar

PINK, ROSY, WARM = (1.0, .55, .92), (1.0, .72, .96), (1.0, .82, .50)
HIT = {'Death': [(0, 1.0), (.12, 0.0)]}


def rosearrow():
    """an arrow of the queen's archer: rose gold, a peacock's feathers for a tail"""
    k = Lux('HighborneRoseArrow', seqs(40, 700, 600), sounds=[('SNDXMARL', 'Birth', 0), ('SNDXMARR', 'Death', 0)], motes=[
        trail('Wake', STAR, 60, .5, (4.5, 7.0, 1.0), ROSE, (-14, 0, 0), 12.0, 10.0),
        falling('Petals', PETAL, ROSE, (-20, 0, 0), 14, 14, .8, (4.0, 5.0, 4.0), speed=14.0, fall=40.0),
        falling('HitPetals', PETAL, ROSE, (0, 0, 0), 8, 110, .8, (4.5, 6.0, 5.0), HIT, 110.0, 160.0),
        trail('Hit', STAR, 240, .5, (5.0, 7.0, 1.0), GOLD, (0, 0, 0), 6.0, 150.0, fall=200.0, on=HIT)], tails=[
        tail('Rose', (-18, 5, 0), 6.5, (1.0, .42, .84), .40), tail('Gold', (-18, -5, 0), 5.0, (1.0, .58, .34), .32)])
    core = k.limb('Core', k.life.size(death=[(0, 1.0), (.04, .01)]))
    s = k.limb('Turn', k.life.turning(620, 1, (1, 0, 0)), on=core)
    with k.veil(rest=1.0, tint=(1.0, .62, .86)):
        for q in ((0, 1, 0), (0, 0, 1)):
            k.band([(24 - 140 * f, 0, 0) for f in (j / 4.0 for j in range(5))], lambda f: 14 * (1 - .5 * f), {s: 1.0}, q)
    for tint, x, wide, long_ in (((1.0, .50, .88), -26, 7.5, 16), (WARM, -31, 3.6, 7)):      # three eyes of the peacock
        with k.veil(rest=1.0, tint=tint):
            for i in range(3):
                e = (0.0,) + polar(1, 120 * i)[:2]
                k.pic('petal', add((x, 0, 0), e, 9), wide, long_, {s: 1.0}, e, (-1, 0, 0))
    g = k.limb('Head', at=(22, 0, 0), on=core, face=True)
    k.glare((22, 0, 0), 25, g, 'p')
    with k.veil(rest=1.0, tint=(1.0, .86, .62)):
        k.pic('spark', (25, 0, 0), 28, 28, {g: 1.0})
    k.flare('Flash', (0, 0, 0), 60, 'p', 0, 360, 600.0, 66, 'death')
    return k.made()


def _crown(k, r, a0, a1, high, W, c=(0, 0, 0)):
    """a part of a crown from the angle a0 to a1: a band of gold, five fleurs around it and small points between them"""
    top, tall, _ = HF.E.sheet().rows['gold']
    n = int((a1 - a0) / 9.0)
    rows, uvs = [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / float(n)
        big, small = max(0.0, math.cos(math.radians(2.5 * a))) ** 2, max(0.0, math.cos(math.radians(2.5 * a + 90))) ** 2
        big, small = abs(math.cos(math.radians(2.5 * a))) ** 5, abs(math.sin(math.radians(2.5 * a))) ** 7
        h = high * (.40 + .60 * big + .22 * small)
        col = [(r + 1.6, 0), (r + 3.0, high * .10), (r + 1.4, high * .30), (r + 2.4 + 3.0 * big, h), (r + .6 + 3.0 * big, h), (r - .4, high * .30), (r - .6, 0)]
        rows.append([add(add(c, polar(q, a)), UP, z) for q, z in col])
        uvs.append([(a / 60.0, (top + 3 + (tall - 6) * v) / 1024.0) for v in (.1, .45, .2, .95, .9, .3, .05)])
    k.put('gilt', VK.loft(rows, uvs, W, 50))


def fallencrown():
    """over whom she has cast out of the Queen's favour: a golden crown, cracked in two, sheds petals and gold"""
    B = 900.0
    t = lambda ms: ms / B
    C = 380.0                                                   # when it breaks
    H = 27.0
    after = {'Birth': [(0, 0.0), (t(C), 1.0)], 'Stand': [(0, 1.0)]}
    k = Lux('HighborneFallenCrown', seqs(900, 2600, 800), sounds=[('SNDXMFBH', 'Birth', int(C))], motes=[
        falling('Petals', PETAL, ROSE, (0, 0, 22), 46, 9, 1.7, (4.5, 6.0, 5.0), after, 14.0, 34.0),
        trail('Gold', STAR, 16, 1.2, (3.0, 5.0, .8), GOLD, (0, 0, 20), 40.0, 8.0, fall=40.0, on=after),
        trail('Crack', STAR, 460, .7, (5.0, 7.0, 1.0), GOLD, (0, 0, 30), 30.0, 130.0, fall=240.0, on={'Birth': [(0, 0.0), (t(C), 1.0), (t(C + 90), 0.0)], 'Death': [(0, .5), (.12, 0.0)]})])
    c = (0, 0, 20)
    w = k.limb('Hang', k.life.hover(2.6, 2600))
    a = k.limb('Crown', k.life.size([(0, .01), (t(150), 1.18), (t(240), 1.0)]), k.life.lean(UP, [(0, -160.0), (t(260), -14.0), (t(C), 0.0)], rest=0.0), at=c, on=w)
    for s, a0, axis in ((1, -90, (0, 1, 0)), (-1, 90, (0, -1, 0))):
        q = k.limb('Half%d' % (s > 0), k.life.move([(0, (0, 0, 0)), (t(C), (0, 0, 0)), (t(C + 70), (9 * s, 0, -2)), (1, (7 * s, 0, -3))], [(0, (7 * s, 0, -3)), (.7, (30 * s, 0, -92)), (1, (34 * s, 0, -98))], rest=(7 * s, 0, -3)),
                   k.life.lean(axis, [(0, 0.0), (t(C), 0.0), (t(C + 70), 27.0), (t(C + 160), 17.0), (1, 20.0)], [(0, 20.0), (.7, 118.0), (1, 126.0)], rest=20.0), at=add(c, (0, 0, 0)), on=a)
        v = k.limb('Sway%d' % (s > 0), k.life.sway(axis, 3.0, 2100 + 300 * s, s), at=c, on=q)
        with k.veil(None, [(0, 1.0), (.55, 1.0), (1, 0.0)]):
            _crown(k, 23.0, a0, a0 + 180, H, {v: 1.0}, c)
            for j in range(2):                                  # stones on the band
                k.bead(add(add(c, polar(25.4, a0 + 72 + 36 * j)), UP, H * .22), 2.8, {v: 1.0})
        with k.veil([(0, 0.0), (t(C), 0.0), (t(C + 30), 1.0), (1, .8)], [(0, .8), (.4, 0.0)], .8, tint=PINK):        # light in the crack
            for y in (-23.0, 23.0):
                k.pic('comet', add(c, (0, y, H * .45)), 14, 7, {v: 1.0}, (0, 0, 1), (0, 1, 0))
    g = k.limb('Glow', at=(-3, 0, 32), on=w, face=True)
    with k.veil(rest=.42):
        k.glare((-3, 0, 32), 52, g, 'p')
    k.flare('Snap', (0, 0, 32), 74, 'p', C - 20, 380, B, 92, near=30)
    return k.made()


# --------------------------------------------------------------------------- mirrors
A_, H_, Z_ = 47.0, 82.0, 108.0                                  # half as wide, half as high, how high its middle


def _rim(a, s=1.0, x=0.0):
    return x, A_ * s * math.sin(a), Z_ + H_ * s * math.cos(a)


def _pane(k, x, flip, bone, birth, death, rest, shine):
    n = 28
    P = [(x, 0, Z_)] + [_rim(2 * math.pi * i / n * flip, 1.03, x) for i in range(n)]
    uv = [(.5, .5)] + [(.5 + .39 * math.sin(2 * math.pi * i / n), .5 - .49 * math.cos(2 * math.pi * i / n)) for i in range(n)]
    T = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    with k.veil(birth, death, rest, tint=(1.0, .75, 1.0) if shine else None):
        k.put('shine' if shine else 'glass', F.part(P, uv, T, {bone: 1.0}, 20))


def queenmirror():
    """one of the queen's mirrors rises from a pool of light; it breaks at the end"""
    B = 650.0
    t = lambda ms: ms / B
    k = Lux('HighborneQueenMirror', seqs(650, 2600, 800), sounds=[('SNDXAOMC', 'Birth', 0), ('SNDXMFBH', 'Death', 60)], motes=[
        trail('Glitter', STAR, 22, .9, (3.5, 6.0, .8), ROSE, (6, 0, 108), 84.0, 12.0),
        trail('Shatter', STAR, 380, .8, (6.0, 9.0, 1.0), ROSE, (0, 0, 105), 70.0, 150.0, fall=260.0, on={'Death': [(0, 1.0), (.12, 0.0)]}),
        falling('Petals', PETAL, ROSE, (8, 0, 190), 70, 6, 2.4, (4.5, 6.0, 5.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)], 'Death': [(0, 6.0), (.15, 0.0)]}, 16.0, 30.0)])
    rise = k.limb('Rise', k.life.size([(0, (1, .7, .02)), (t(90), (1, .7, .05)), (t(330), (1, 1.04, 1.08)), (t(440), 1.0)]))
    back = k.limb('Back', k.life.size(None, [(0, 1.0), (.10, 1.06), (1, .9)]), on=rise, at=(0, 0, Z_))
    W = {back: 1.0}
    prof = [(-5.0, -3.4), (4.0, -4.6), (7.6, 0), (4.0, 4.6), (-5.0, 3.4), (-5.0, -3.4)]
    with k.veil(None, [(0, 1.0), (.35, 1.0), (.8, 0.0)]):
        k.frame([_rim(2 * math.pi * i / 30, 1.09) for i in range(30)], prof, W)
        for s in (-1, 1):                                       # scrolls of the foot, of the crest, of the sides
            k.rod([(0, s * 12, Z_ - H_ * 1.10), (0, s * 34, Z_ - H_ * 1.26), (0, s * 52, Z_ - H_ * 1.17), (0, s * 53, Z_ - H_ * 1.03), (0, s * 43, Z_ - H_ * 1.02), (0, s * 43, Z_ - H_ * 1.09)],
                  lambda f: 4.6 * (1 - .7 * f) + .5, W, 4, n=10)
            k.rod([(0, s * 10, Z_ + H_ * 1.10), (0, s * 28, Z_ + H_ * 1.16), (0, s * 39, Z_ + H_ * 1.05), (0, s * 34, Z_ + H_ * .96), (0, s * 28, Z_ + H_ * 1.01)], lambda f: 3.6 * (1 - .7 * f) + .5, W, 4, n=8)
            k.rod([(0, s * A_ * 1.10, Z_ + 6), (0, s * (A_ * 1.10 + 15), Z_ + 20), (0, s * (A_ * 1.10 + 15), Z_ + 38), (0, s * (A_ * 1.10 + 6), Z_ + 38), (0, s * (A_ * 1.10 + 7), Z_ + 30)],
                  lambda f: 3.0 * (1 - .7 * f) + .5, W, 4, n=8)
        eyes = []
        for i in range(5):                                      # the peacock's tail
            a = math.radians((i - 2) * 27)
            L, o, p = 46 - 5 * abs(i - 2), (0, math.sin(a), math.cos(a)), (0, 6 * math.sin(a), Z_ + H_ * 1.07)
            k.rod([p, add(p, o, L * .55), add(p, o, L)], lambda f: 2.6 * (1 - .55 * f), W, 3, n=3)
            side, c = (0, math.cos(a), -math.sin(a)), add(p, o, L * .86)
            leaf = [add(add(c, side, 8.4 * math.cos(w)), o, 12.5 * math.sin(w) + (3.0 if math.sin(w) > .9 else 0)) for w in (2 * math.pi * j / 10 for j in range(10))]
            k.frame(leaf, [(-2.2, 0), (1.0, -2.2), (3.0, 0), (1.0, 2.2), (-2.2, 0)], W, 1)
            eyes.append((add(c, (1.5, 0, 0)), side, o))
        with k.veil(None, [(0, 1.0), (.35, 1.0), (.8, 0.0)], tint=PINK):
            for c, side, o in eyes:
                k.pic('petal', c, 8.0, 12.0, W, side, o)
    for x, flip in ((1.5, 1), (-1.5, -1)):
        _pane(k, x, flip, back, [(0, 0.0), (t(250), 0.0), (t(420), .92)], [(0, .92), (.08, .92), (.12, 0.0)], .92, False)
        _pane(k, x * 1.2, flip, back, [(0, 0.0), (t(250), 0.0), (t(420), .7)], [(0, .7), (.06, 1.0), (.12, 0.0)], .7, True)
    rnd, bits = random.Random(4), []                            # it breaks
    for i in range(12):
        a, q = rnd.uniform(0, 6.28), rnd.uniform(.2, .85)
        c = (0, A_ * q * math.sin(a), Z_ + H_ * q * math.cos(a))
        way = (rnd.uniform(-60, 60), c[1] * 1.6, (c[2] - Z_) * .9 + 30)
        w = k.limb('Shard%d' % i, k.life.size([(0, .01)], [(0, .01), (.07, .01), (.10, 1.0), (1, .3)], .01),
                   k.life.move(None, [(0, (0, 0, 0)), (.10, (0, 0, 0)), (.45, add((0, 0, 0), way, .75)), (1, (way[0], way[1], -c[2] + 8))]),
                   k.life.lean(KB.unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .3)), None, [(0, 0.0), (.10, 0.0), (.55, 170.0), (1, 330.0)]), at=c)
        bits.append((w, [add(c, (0, rnd.uniform(9, 22) * math.cos(e), rnd.uniform(9, 24) * math.sin(e))) for e in (0.3, 2.2, 4.4)]))
    with k.veil([(0, 0.0)], [(0, 1.0), (.6, .9), (1, 0.0)], 0.0):
        for w, pts in bits:
            k.put('shine', F.part(pts, [(.1, .1), (.6, .2), (.3, .8)], [(0, 1, 2)], {w: 1.0}, 20))
            k.put('glass', F.part(pts, [(.2, .1), (.7, .2), (.4, .8)], [(0, 1, 2)], {w: 1.0}, 20))
    b = k.limb('Halo', k.life.size([(0, .2), (t(200), 1.25), (t(420), 1.0)], [(0, 1.0), (.12, 1.4), (.4, .01)]), at=(-9, 0, Z_))
    with k.veil(rest=.55):
        k.card('lightp', (-9, 0, Z_), 158, b)
    r1 = k.limb('RunUp', k.life.size([(0, .01), (t(400), .01), (t(520), 1.0)], [(0, .01)]), at=(3, 0, Z_))      # a spark that runs round the frame
    r2 = k.limb('Run', KB.track(b'KGTR', [(int(3400 * j / 12.0), (3, A_ * 1.09 * math.sin(math.pi * j / 6.0), H_ * 1.09 * math.cos(math.pi * j / 6.0) - H_ * 1.09)) for j in range(13)], 1, k.life.loop(3400)),
                at=_rim(0, 1.09, 8), on=r1, face=True)
    k.pic('spark', _rim(0, 1.09, 8), 26, 26, {r2: 1.0})
    f = k.limb('Foot', k.life.size([(0, .2), (t(180), 1.3), (t(500), 1.0)], [(0, 1.0), (1, 1.5)]))
    with k.veil([(0, 1.0), (1, .7)], [(0, .7), (1, 0.0)], .7):
        k.seal('sealv', (0, 0, 8), 74, {f: 1.0}, 0.0, .555, 32)
    with k.veil([(0, .8), (1, .45)], [(0, .45), (1, 0.0)], .45):
        k.flatp('lightp', (0, 0, 6), 96, {f: 1.0})
    k.flare('Star', (0, 0, Z_ + 36), 54, 'p', 300, 330, B, 105, near=14)
    k.flare('Crash', (0, 0, Z_), 90, 'p', 30, 330, 800.0, 130, 'death', near=16)
    return k.made()


def glassflash():
    """the glass of a mirror flashes when its reflection shoots"""
    B = 520.0
    t = lambda ms: ms / B
    k = Lux('HighborneGlassFlash', seqs(520), motes=[falling('Petals', PETAL, ROSE, (14, 0, Z_), 56, 60, .9, (4.0, 5.5, 4.5), {'Birth': [(0, 1.0), (.2, 0.0)]}, 60.0, 90.0)])
    q = k.limb('Pane', k.life.size([(0, .94), (t(80), 1.05), (1, 1.12)]), at=(0, 0, Z_))
    _pane(k, 4.0, 1, q, [(0, 0.0), (t(50), 1.0), (t(200), .8), (1, 0.0)], None, 0.0, True)
    _pane(k, 5.0, 1, q, [(0, 0.0), (t(50), 1.0), (t(200), .5), (1, 0.0)], None, 0.0, True)
    k.flare('Star', (0, 0, Z_ + 14), 62, 'p', 0, 460, B, 120, near=16)
    return k.made()


# --------------------------------------------------------------------------- Borrowed Splendour
def _fan(k, W, n, half, long_, eye, c=(-16, 0, 58)):
    """a peacock's tail of light behind her: n plumes over `half` degrees to both sides; W(i): the limb of a plume"""
    plumes = []
    for i in range(n):
        f = 2.0 * i / (n - 1) - 1
        a = math.radians(half * f)
        o, L = KB.unit((-.20, math.sin(a), math.cos(a))), long_ * (1 - .16 * f * f) * (1.0 if i % 2 == 0 else .80)
        plumes.append((W(i), o, (0.0, math.cos(a), -math.sin(a)), L, add(add(c, o, L), (2, 0, 0))))
    with k.veil(rest=1.0, tint=(1.0, .60, .34)):                # their quills
        for w, o, side, L, e in plumes:
            k.band([add(c, o, L * (.12 + .88 * g)) for g in (j / 4.0 for j in range(5))], lambda g: 3.0 + 7.0 * g, w, side)
    for pic, tint, back, x, wide, high in (('petal', (.92, .34, .95), 0, 0, 1.0, 1.5), ('petal', (1.0, .78, .36), .25, 1.5, .56, .80), ('spark', (.86, .72, 1.0), .40, 3.0, .7, .7)):      # their eyes
        with k.veil(rest=1.0, tint=tint):
            for w, o, side, L, e in plumes:
                k.pic(pic, add(add(e, o, -eye * back), (x, 0, 0)), eye * wide, eye * high, w, side, o)


def peacockfan():
    """the splendour she borrows from the Queen: a peacock's tail of faint light behind her"""
    k = Lux('HighbornePeacockFan', seqs(700, 3000, 500), motes=[trail('Dust', STAR, 7, 1.4, (2.5, 4.5, .8), GOLD, (-20, 0, 120), 110.0, 8.0, fall=14.0, on={'Stand': [(0, 1.0)]})])
    c = (-16, 0, 58)
    u = k.limb('Fan', k.life.size([(0, .05), (.6, 1.06), (1, 1.0)], [(0, 1.0), (1, .3)]), at=c)
    limbs = []
    for i in range(9):
        f = 2.0 * i / 8 - 1
        s = k.limb('Plume%d' % i, k.life.lean((1, 0, 0), [(0, 62.0 * f), (.7, -3.0 * f), (1, 0.0)], [(0, 0.0), (1, 40.0 * f)]), at=c, on=u)
        limbs.append(k.limb('Breath%d' % i, k.life.sway((1, 0, 0), 1.8, 3400, i * .7), at=c, on=s))
    _faint(k, lambda: _fan(k, lambda i: {limbs[i]: 1.0}, 9, 66.0, 100.0, 9.0, c), .60)
    return k.made()


def _faint(k, draw, much):
    """what `draw` puts, with only so much of its light (every veil inside keeps its colour)"""
    was = k.veil

    def veil(birth=None, death=None, rest=1.0, extra=None, loop=None, tint=None):
        return was([(0, 0.0), (1, rest * much)], [(0, rest * much), (1, 0.0)], rest * much, extra, loop, tint)
    k.veil = veil
    draw()
    del k.veil


def fanflare():
    """a blow at her falters: the tail flares up, petals and stones fly"""
    B = 1000.0
    t = lambda ms: ms / B
    k = Lux('HighborneFanFlare', seqs(1000), sounds=[('SNDXAFAE', 'Birth', 0)], motes=[
        falling('Petals', PETAL, ROSE, (0, 0, 110), 90, 150, 1.0, (5.0, 6.5, 5.5), {'Birth': [(0, 1.0), (t(160), 0.0)]}, 130.0, 150.0),
        trail('Stones', STAR, 320, .8, (6.0, 8.0, 1.0), GOLD, (0, 0, 110), 60.0, 170.0, fall=200.0, on={'Birth': [(0, 1.0), (t(140), 0.0)]})])
    c = (-16, 0, 58)
    u = k.limb('Fan', k.life.size([(0, .35), (t(140), 1.12), (t(260), 1.0), (1, 1.10)]), at=c)
    limbs = []
    for i in range(9):
        f = 2.0 * i / 8 - 1
        limbs.append(k.limb('Plume%d' % i, k.life.lean((1, 0, 0), [(0, 66.0 * f), (t(170), -5.0 * f), (t(280), 0.0), (1, -3.0 * f)]), at=c, on=u))
    was = k.veil

    def veil(birth=None, death=None, rest=1.0, extra=None, loop=None, tint=None):
        return was([(0, 0.0), (t(80), 1.0), (t(420), .9), (1, 0.0)], None, 0.0, extra, loop, tint)
    k.veil = veil
    _fan(k, lambda i: {limbs[i]: 1.0}, 9, 74.0, 140.0, 13.0, c)
    del k.veil
    k.flare('Glow', (-10, 0, 100), 112, 'p', 0, 480, B, 60)
    return k.made()


def awestars():
    """golden stars turn over the head of whom her splendour has dazzled"""
    k = Lux('HighborneAweStars', seqs(220, 1300, 300), motes=[trail('Dust', STAR, 14, .7, (2.5, 4.0, .6), GOLD, (0, 0, 10), 44.0, 6.0, fall=20.0)])
    u = k.limb('Up', k.life.size([(0, .1), (.7, 1.15), (1, 1.0)], [(0, 1.0), (1, .1)]), at=(0, 0, 14))
    w = k.limb('Tilt', k.life.lean((0, 1, 0), rest=14.0), at=(0, 0, 14), on=u)
    r = k.limb('Round', k.life.turning(1300, 1), at=(0, 0, 14), on=w)
    with k.veil(rest=1.0, tint=(1.0, .84, .44)):
        for i in range(4):
            p = add(polar(25, 90 * i), UP, 14)
            k.pic('spark', p, 17, 17, {k.limb('Star%d' % i, k.life.pulse(.75, 1.15, 420 + 60 * i), at=p, on=r, face=True): 1.0})
    with k.veil(rest=.8, tint=(1.0, .60, .28)):
        for i in range(4):
            k.band([add(polar(25, 90 * i - 72 * g), UP, 14) for g in (j / 5.0 for j in range(6))], lambda g: 4.6 * (1 - .6 * g), {r: 1.0}, lambda g, i=i: polar(1, 90 * i - 72 * g))
    return k.made()


# --------------------------------------------------------------------------- Hall of Mirrors
def hallfloor():
    """the floor of the hall: the seal of the queen, light that runs from glass to glass"""
    B, R = 900.0, 375.0
    t = lambda ms: ms / B
    k = Lux('HighborneHall', seqs(900, 3200, 900), motes=[
        trail('Glitter', STAR, 60, 1.6, (4.0, 7.0, 1.0), ROSE, (0, 0, 14), 620.0, 34.0, cone=10.0),
        falling('Petals', PETAL, ROSE, (0, 0, 230), 560, 24, 3.0, (5.0, 7.0, 6.0), {'Birth': [(0, 0.0), (.5, 1.0)], 'Stand': [(0, 1.0)]}, 16.0, 38.0)])
    for lo, hi, n, t0, s0 in ((.555, 1.0, 'Outer', t(180), .5), (0.0, .555, 'Inner', 0.0, .1)):
        q = k.grown(n, t0, s0, B, (36000, 1))
        a, b, r = up_down(t0, .62, .16, 1.0)
        with k.veil(a, b, r, tint=(1.0, .75, .86)):
            k.seal('sealv', (0, 0, 6), 445, {q: 1.0}, lo, hi, 64)
    g = k.limb('Pool', k.life.size([(0, .2), (t(500), 1.0)], [(0, 1.0), (1, 1.2)]))
    with k.veil(*up_down(.05, .30)):
        k.flatp('lightp', (0, 0, 4), 520, {g: 1.0})
    s = k.limb('Shock', k.life.size([(0, (.05, .05, 1)), (t(520), 1.0)]))
    with k.veil([(0, 1.0), (t(300), .8), (t(520), 0.0)], None, 0.0, tint=(1.0, .55, .9)):
        k.hem(430, 9, 46, {s: 1.0})
    rnd = random.Random(3)
    beats = [(0, 0.0), (.08, 1.0), (.2, .35), (.32, .95), (.5, .15), (1, 0.0)]
    for i in range(5):                                          # light that runs between the glasses
        a, b = add(polar(R, 36 + 72 * i), UP, 120), add(polar(R, 108 + 72 * i), UP, 120)
        mid = add(polar(R * .92, 72 * i + 72), UP, 150)
        loop = sorted(((f * .8 + i / 5.0) % 1.0, v) for f, v in beats)
        loop = [(0.0, loop[-1][1])] + loop + [(1.0, loop[-1][1])]
        loop = [q for j, q in enumerate(loop) if j == 0 or q[0] > loop[j - 1][0]]
        w = k.limb('Arc%d' % i, k.life.size([(0, .01), (t(640), .01), (t(760), 1.0)], [(0, 1.0), (.2, .01)]), at=mid)
        with k.veil(loop=(1900, loop), tint=(1.0, .72, 1.0)):
            for j in range(2):
                pts = [add(VK.mix(VK.mix(a, mid, f), VK.mix(mid, b, f), f), (rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-10, 10)) if 0 < f < 1 else (0, 0, 0)) for f in (q / 10.0 for q in range(11))]
                k.ribbon(pts, lambda f: 9.0 * math.sin(math.pi * min(1, .1 + .8 * f)) + 1, {w: 1.0}, (0, 5)[j], UP, 2.0)
    for i in range(10):                                         # stars in the middle
        c = add(polar(rnd.uniform(60, 190), 36 * i + rnd.uniform(-10, 10)), UP, rnd.uniform(40, 150))
        u = k.limb('Bit%dUp' % i, k.life.size([(0, .01), (t(500 + 30 * i), .01), (min(1, t(620 + 30 * i)), 1.0)], [(0, 1.0), (.2, .01)]), at=c)
        k.pic('spark', c, 26, 26, {k.limb('Bit%d' % i, k.life.pulse(.25, 1.15, 700 + 130 * i), at=c, on=u, face=True): 1.0})
    return k.made()


def effects():
    """{file: model}"""
    return {'RoseArrow': rosearrow(), 'FallenCrown': fallencrown(), 'QueenMirror': queenmirror(), 'GlassFlash': glassflash(), 'PeacockFan': peacockfan(), 'FanFlare': fanflare(), 'AweStars': awestars(),
            'HallFloor': hallfloor()}
