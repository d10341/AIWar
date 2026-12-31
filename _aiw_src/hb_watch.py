"""Jarod Shadowsong's spells to look at (2026-12-31, hb_lux.py is the kit): moon silver and night blue, crescents, owl feathers, chains of moonsteel.

    effects(parts) -> {file: model}; parts: his glaive (hb_fists.glaive)

    MoonGlaive                                  what he throws (his blows, Under Arrest, the Round of the Watch)
    WatchSeal WatchBond WatchLeash WatchEnd     Under Arrest: the seal of the Watch with the glaive in it, the chains round the prisoner, the chain between them
    WatchSnap WatchStake                        a spell in chains; the lighter seal under whom the patrol has ridden down
    RoundMoon MoonTurn MoonCut                  Round of the Watch: the moon the glaive flies in, where it turns, whom it cuts
    MoonMark MoonArrow                          On My Mark
    PatrolMoon PatrolNight PatrolTrail PatrolPaws MoonDust      The Night Patrol"""
import math

import rf_lod
from hb_lux import *
from hb_lux import FEATHER, HB, KB, SILVER, STAR, UP, VK, add, polar

MOONLIT, NIGHTBLUE, PALE = (.62, .80, 1.0), (.40, .62, 1.0), (.80, .92, 1.0)
FLY = {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}
HIT = {'Death': [(0, 1.0), (.12, 0.0)]}
STRIKE = 230.0                                                  # ms after which the glaive strikes: until then one sees it fly


def lighter(parts, n):
    """the glaive with fewer triangles: it is there many times over"""
    return [(mat, rf_lod.lighter(p, n) if mat == 'steel' else p) for mat, p in parts]


def moonglaive(parts):
    """his glaive flies in the disc of the moon, two bands of moonlight and owl feathers behind it"""
    k = Lux('HighborneMoonGlaive', seqs(40, 720, 620), sounds=[('SNDXMSEL', 'Birth', 0), ('SNDXMSEH', 'Death', 0)], motes=[
        trail('Wake', STAR, 44, .5, (4.0, 6.5, 1.0), SILVER, (-10, 0, 0), 32.0, 12.0),
        falling('Feathers', FEATHER, SILVER, (-14, 0, 0), 26, 9, .9, (5.0, 6.5, 4.5), speed=10.0, fall=40.0),
        trail('Hit', STAR, 300, .55, (5.0, 7.0, 1.0), SILVER, (0, 0, 0), 10.0, 160.0, fall=200.0, on=HIT)], tails=[
        tail('Left', (-4, 29, 0), 6.5, (.62, .66, 1.0), .36), tail('Right', (-4, -29, 0), 6.5, (.62, .66, 1.0), .36), tail('Middle', (-12, 0, 0), 17.0, (.24, .36, 1.0), .28, alpha=.8)])
    core = k.limb('Core', k.life.size(death=[(0, 1.0), (.04, .01)]))
    s = k.limb('Spin', k.life.turning(240, 1), on=core)
    for mat, p in lighter(parts, 460):
        k.put(mat, HB._fit(p, 74.0, None, (0, 0, 0), s))
    d = k.limb('Disc', k.life.turning(900, -1), on=core)
    with k.veil(rest=.34, tint=MOONLIT):
        k.seal('sealj', (0, 0, -2), 47, {d: 1.0}, 0.0, .60, 32)
    with k.veil(rest=.62, tint=(.56, .72, 1.0)):
        for i in range(2):                                      # a crescent of light at each blade
            k.pic('crescent', (0, 0, 2 + i), 44, 44, {s: 1.0}, polar(1, 180 * i), polar(1, 180 * i + 90))
    with k.veil(rest=.26):
        k.glare((-10, 0, -10), 62, k.limb('Glow', on=core, face=True), 'b')
    k.flare('Flash', (0, 0, 0), 62, 'b', 0, 420, 620.0, 66, 'death')
    return k.made()


# --------------------------------------------------------------------------- Under Arrest
def _stand(k, parts, high, a, lean, off, bone):
    for mat, p in parts:
        k.put(mat, held(upright(p, high, a, lean), bone, off))


def watchseal(parts):
    """the seal of the Watch, as wide as the chain is long; the glaive comes down in its middle, four blades of the moon rise at its rim and hold it with chains"""
    B, R0 = 900.0, 215.0
    t = lambda ms: ms / B
    H = t(STRIKE)
    k = Lux('HighborneWatchSeal', seqs(900, 2400, 800), sounds=[('SNDXAFAE', 'Birth', 0), ('SNDXMSEH', 'Birth', 220), ('SNDXAHTB', 'Birth', 230), ('SNDXAHTB', 'Birth', 520)], motes=[
        trail('Motes', STAR, 30, 1.6, (4.0, 7.0, 1.0), SILVER, (0, 0, 8), 330.0, 40.0, cone=8.0),
        falling('Feathers', FEATHER, SILVER, (0, 0, 150), 190, 7, 2.4, (8.0, 10.0, 9.0), {'Birth': [(0, 0.0), (.5, 1.0)], 'Stand': [(0, 1.0)]}, 10.0, 34.0),
        mist('Dust', (0, 0, 6), 220, 260, 90, .7, (18.0, 38.0, 56.0), {'Birth': [(0, 0.0), (H, 1.0), (H + t(100), 0.0)]}, colours=((.30, .36, .55),) * 3, alpha=(0, 110, 0), cone=88.0)])
    # the sign on the ground: its rim comes first, its middle with the glaive
    for lo, hi, n, ms, way, t0, s0 in ((.60, 1.0, 'Outer', 22000, 1, 0.0, 1.5), (0.0, .60, 'Inner', 16000, -1, H, .25)):
        q = k.grown(n, t0, s0, B, (ms, way))
        a, b, r = up_down(t0, .66, first=1.0)
        with k.veil(a, b, r, tint=(.92, .82, 1.0)):
            k.seal('sealj', (0, 0, 7), R0, {q: 1.0}, lo, hi, 48)
    g = k.limb('Pool', k.life.size([(0, .3), (H + t(110), 1.0)], [(0, 1.0), (1, .6)]))
    with k.veil(*up_down(.05, .38)):
        k.flatp('lightb', (0, 0, 5), 270, {g: 1.0})
    s = k.limb('Shock', k.life.size([(0, (.1, .1, 1)), (H, (.1, .1, 1)), (H + t(310), 1.0)]))
    with k.veil([(0, 0.0), (H, 0.0), (H + t(30), 1.0), (H + t(310), 0.0)], None, 0.0):
        k.ring((0, 0, 9), 215, 330, {s: 1.0}, 7, 40, 4, 12.0)
    # his glaive
    a = k.limb('Stake', k.life.move([(0, (-60, 0, 190)), (H - t(90), (-60, 0, 190)), (H, (0, 0, 0)), (H + t(50), (0, 0, -5)), (H + t(130), (0, 0, 0))], [(0, (0, 0, 0)), (1, (0, 0, -24))]),
               k.life.lean((0, 1, 0), [(0, -46.0), (H - t(90), -46.0), (H, -9.0), (H + t(50), -15.0), (H + t(140), -10.0)], rest=-10.0))
    with k.veil([(0, 0.0), (H - t(90), 0.0), (H - t(60), 1.0)], [(0, 1.0), (.4, 1.0), (1, 0.0)]):
        _stand(k, lighter(parts, 420), 158.0, 0.0, 0.0, (0, 0, 62), a)
    e = k.limb('Edge', at=(3, 0, 66), on=a)
    with k.veil([(0, 0.0), (H, 0.0), (H + t(20), 1.0), (H + t(300), .45)], [(0, .45), (1, 0.0)], .45, tint=(.55, .75, 1.0)):
        for mat, p in lighter(parts, 200):
            if mat == 'steel':
                k.put('shine', held(upright(p, 172.0, 0.0), e, (1.5, 0, 62)))
    half = [(mat, KB.pick(p, lambda c, q: min(p.P[i][0] for i in q) > .0)) for mat, p in lighter(parts, 240)]
    for i in range(4):                                          # the blades at the rim, their chains hold the glaive
        d, t0 = 45 + 90 * i, H + t(90 + 35 * i)
        foot = polar(R0 * .81, d, 0)
        a = k.limb('Blade%d' % i, k.life.move([(0, (0, 0, -96)), (t0, (0, 0, -96)), (t0 + t(110), (0, 0, 6)), (t0 + t(170), (0, 0, 0))], [(0, (0, 0, 0)), (.35, (0, 0, 0)), (1, (0, 0, -96))]), at=foot)
        with k.veil([(0, 0.0), (t0, 0.0), (t0 + .02, 1.0)], [(0, 1.0), (.6, 1.0), (1, 0.0)]):
            _stand(k, half, 186.0, d, 13.0, add(foot, (0, 0, -8)), a)
        tip = add(polar(R0 * .79, d), UP, 50)
        k.glare(tip, 20, k.limb('Tip%d' % i, k.life.size([(0, .01), (t0, .01), (t0 + t(120), 1.4), (t0 + t(220), 1.0)], [(0, 1.0), (.4, .01)]), at=tip, face=True), 'b')
        t1 = H + t(230 + 25 * i)
        c = k.limb('Chain%d' % i, k.life.size([(0, .01), (t1, .01), (t1 + t(110), 1.06), (t1 + t(190), 1.0)], [(0, 1.0), (.3, .01)]), at=tip)
        w = k.limb('Pull%d' % i, k.life.sway(polar(1, d + 90), 1.6, 620, i * 1.3), at=tip, on=c)
        q = add(polar(7, d), UP, 58)
        k.links([add(VK.mix(tip, q, f / 6.0), UP, -13 * math.sin(math.pi * f / 6.0)) for f in range(7)], 5.6, {w: 1.0}, lambda p: UP)
    # a column of moonlight
    sh = k.limb('Column', k.life.size([(0, (.4, .4, .01)), (H, (.4, .4, .01)), (H + t(200), 1.0)], [(0, 1.0), (1, (1.2, 1.2, 1))]))
    sp = k.limb('ColumnTurn', k.life.turning(22000, 1), on=sh)
    with k.veil([(0, 0.0), (H, 0.0), (H + t(150), .8), (1, .26)], [(0, .26), (1, 0.0)], .26, tint=NIGHTBLUE):
        k.beam((0, 0, 4), [(R0, 0, .02), (R0 * .97, 90, .45), (R0 * .95, 170, 1.0)], {sp: 1.0}, 40, 5)
    k.flare('Strike', (0, 0, 40), 230, 'b', STRIKE - 10, 330, B, 150)
    return k.made()


def _ringchain(k, name, z, r, lean, turn, closing, W=None):
    """a chain round somebody: closing: the keys of its size at birth"""
    c = (0, 0, z)
    a = k.limb(name, k.life.size(closing, [(0, 1.0), (.5, 1.5)]), k.life.move(None, [(0, (0, 0, 0)), (.55, (0, 0, 6 - z))]), k.life.lean((0, 1, 0), rest=lean), at=c)
    b = k.limb(name + 'Turn', k.life.turning(*turn), at=c, on=a)
    k.links([add(polar(r, 18.0 * j), UP, z) for j in range(20)], 6.2, {b: 1.0}, lambda p: KB.unit(add((0, 0, .75), (p[0] / r, p[1] / r, 0), .66)), True)


def watchbond():
    """on the prisoner: two rounds of chain, the writ of the Watch, the crescent over the head"""
    B = 700.0
    t = lambda ms: ms / B
    H = t(STRIKE)
    k = Lux('HighborneWatchBond', seqs(700, 2400, 500), motes=[
        trail('Snap', STAR, 420, .6, (6.0, 8.0, 1.0), SILVER, (0, 0, 60), 34.0, 170.0, fall=260.0, on={'Birth': [(0, 0.0), (H + t(90), 1.0), (H + t(170), 0.0)], 'Death': [(0, 1.0), (.15, 0.0)]})])
    for i, (z, r, lean, ms, way) in enumerate(((44, 30, 9, 5200, 1), (74, 27, -12, 4300, -1))):
        with k.veil([(0, 0.0), (H - t(30), 0.0), (H, 1.0)], [(0, 1.0), (.5, 1.0), (.9, 0.0)]):
            _ringchain(k, 'Bond%d' % i, z, r, lean, (ms, way), [(0, 3.4), (H, 3.4), (H + t(110), .90), (H + t(190), 1.0)])
    a = k.grown('Writ', H + t(100), 1.8, B, (7000, 1), 0, (0, 0, 104), 1.6)
    with k.veil(*up_down(H + t(100), .8), tint=MOONLIT):
        k.runeband((0, 0, 104), 42, 8, {a: 1.0}, n=28)
    m = k.limb('Moon', k.life.size([(0, .01), (H + t(110), .01), (H + t(230), 1.25), (H + t(330), 1.0)], [(0, 1.0), (.25, 1.4), (.6, .01)]), at=(0, 0, 152))
    h = k.limb('Hang', k.life.hover(4.0, 2400), at=(0, 0, 152), on=m, face=True)
    with k.veil(tint=PALE):
        k.pic('crescent', (2, 0, 152), 25, 25, {h: 1.0})
    k.glare((0, 0, 152), 42, h, 'b')
    k.flare('Clang', (0, 0, 60), 60, 'b', STRIKE + 80, 260, B, 80, near=34)
    return k.made()


def watchleash():
    """a piece of the chain between the glaive and the prisoner, thirty long, along x on the ground"""
    k = Lux('HighborneWatchLeash', seqs(420, 1000, 300))
    s = k.limb('Drop', k.life.size([(0, .01), (.62, .01), (.85, 1.0)]))
    with k.veil(None, [(0, 1.0), (1, 0.0)]):
        k.links([(-1 + 32 * f / 3.0, 1.6 * math.sin(math.pi * 2 * f / 3.0), 7) for f in range(4)], 5.6, {s: 1.0}, lambda p: UP)
    return k.made()


def watchend():
    """its end: from the hand (at x = 0) down to the ground, 42 further on"""
    k = Lux('HighborneWatchEnd', seqs(420, 1000, 300))
    s = k.limb('Drop', k.life.size([(0, .01), (.55, .01), (.80, 1.0)]), at=(0, 0, 58))
    w = k.limb('Sway', k.life.sway((1, 0, 0), 5, 1300), at=(0, 0, 58), on=s)
    with k.veil(None, [(0, 1.0), (1, 0.0)]):
        k.links([(0, 0, 58), (6, 0, 40), (14, 0, 24), (26, 0, 12), (43, 0, 7)], 5.6, {w: 1.0}, lambda p: KB.unit((.6, 0, .8)))
    return k.made()


def watchsnap():
    """he begins a spell in chains: the moon flares up, the chains draw tight"""
    B = 750.0
    t = lambda ms: ms / B
    k = Lux('HighborneWatchSnap', seqs(750), sounds=[('SNDXAHTB', 'Birth', 60), ('SNDXAEST', 'Birth', 0)], motes=[
        trail('Snap', STAR, 520, .6, (7.0, 9.0, 1.0), SILVER, (0, 0, 60), 40.0, 200.0, fall=280.0, on={'Birth': [(0, 0.0), (t(90), 1.0), (t(180), 0.0)]})])
    for i, (z, r) in enumerate(((36, 30), (60, 31), (84, 27))):
        with k.veil([(0, 0.0), (t(20), 1.0), (t(520), 1.0), (1, 0.0)], tint=PALE):
            _ringchain(k, 'Bond%d' % i, z, r, (8, -14, 11)[i], (900, 1 - 2 * (i % 2)), [(0, 3.0), (t(100), .78), (t(170), .95), (t(560), .95), (1, 1.5)])
    q = k.limb('Moon', k.life.size([(0, .3), (t(90), 2.0), (t(260), 1.7), (1, 2.4)]), at=(0, 0, 146), face=True)
    with k.veil([(0, 1.0), (t(260), 1.0), (1, 0.0)], tint=PALE):
        k.pic('crescent', (3, 0, 146), 27, 27, {q: 1.0})
    k.flare('Glow', (0, 0, 146), 104, 'b', 0, 520, B, 96)
    k.flare('Clang', (0, 0, 60), 64, 'b', 70, 330, B, 88, near=34)
    s = k.limb('Hem', k.life.size([(0, (.1, .1, 1)), (t(80), (.1, .1, 1)), (t(480), 1.0)]))
    with k.veil([(0, 0.0), (t(80), 1.0), (t(480), 0.0)], tint=MOONLIT):
        k.hem(105, 9, 22, {s: 1.0}, 8)
    return k.made()


def watchstake():
    """what the riders leave under whom they have ridden down: a small seal, a crescent stuck in the ground"""
    B = 500.0
    t = lambda ms: ms / B
    k = Lux('HighborneWatchStake', seqs(500, 2400, 500), sounds=[('SNDXAHTB', 'Birth', 40)])
    q = k.grown('Seal', 0.0, .3, B, (12000, 1))
    a, b, r = up_down(0.0, .62, first=1.0)
    with k.veil(a, b, r, tint=(.92, .82, 1.0)):
        k.seal('sealj', (0, 0, 7), 92, {q: 1.0}, 0.0, 1.0, 32)
    s = k.limb('Shard', k.life.move([(0, (0, 0, 150)), (t(110), (0, 0, -6)), (t(180), (0, 0, 0))], [(0, (0, 0, 0)), (1, (0, 0, -30))]), at=(0, 0, 0))
    with k.veil(None, [(0, 1.0), (1, 0.0)], tint=PALE):
        for e in ((0, 1, 0), (1, 0, 0)):
            k.pic('crescent', (0, 0, 46), 34, 50, {s: 1.0}, e)
    with k.veil(rest=.5):
        k.glare((0, 0, 44), 50, k.limb('Glow', on=s, at=(0, 0, 44), face=True), 'b')
    k.flare('Strike', (0, 0, 30), 90, 'b', 90, 300, B, 70)
    return k.made()


# --------------------------------------------------------------------------- Round of the Watch
def roundmoon():
    """the full moon the glaive flies in, as wide as it cuts; bands of moonlight and feathers stay behind"""
    k = Lux('HighborneRoundMoon', seqs(160, 1000, 500), motes=[
        falling('Feathers', FEATHER, SILVER, (-30, 0, 0), 120, 22, 1.3, (9.0, 12.0, 9.0), speed=12.0, fall=44.0),
        trail('Wake', STAR, 60, .9, (6.0, 10.0, 1.0), SILVER, (-20, 0, -6), 130.0, 12.0)], tails=[
        tail('Left', (0, 92, -8), 15.0, (.58, .62, 1.0), .75), tail('Right', (0, -92, -8), 15.0, (.58, .62, 1.0), .75), tail('Middle', (-20, 0, -10), 62.0, (.18, .26, .95), .60, alpha=.85)])
    d = k.limb('Disc', k.life.size([(0, .2), (1, 1.0)], [(0, 1.0), (1, 1.35)]))
    m = k.limb('MoonTurn', k.life.turning(9000, -1), on=d)
    with k.veil([(0, 0.0), (1, .66)], [(0, .66), (1, 0.0)], .66, tint=(.50, .60, .98)):
        k.whole('moon', (0, 0, -9), 82, 82, {m: 1.0}, (0, 1, 0), (-1, 0, 0))
    s = k.limb('RimTurn', k.life.turning(2600, 1), on=d)
    with k.veil([(0, 0.0), (1, .95)], [(0, .95), (1, 0.0)], .95, tint=(.86, .80, 1.0)):
        k.seal('sealj', (0, 0, -7), 125, {s: 1.0}, .60, 1.0, 40)
    with k.veil([(0, 0.0), (1, .24)], [(0, .24), (1, 0.0)], .24):
        k.flatp('lightb', (0, 0, -12), 190, {d: 1.0})
    return k.made()


def moonturn():
    """where the glaive turns, the full moon stands for a moment"""
    B = 900.0
    t = lambda ms: ms / B
    k = Lux('HighborneMoonTurn', seqs(900), sounds=[('SNDXAEST', 'Birth', 0)], motes=[
        falling('Feathers', FEATHER, SILVER, (0, 0, 70), 60, 160, 1.4, (9.0, 12.0, 9.0), {'Birth': [(0, 1.0), (.10, 0.0)]}, 130.0, 90.0),
        trail('Sparks', STAR, 420, .8, (7.0, 10.0, 1.0), SILVER, (0, 0, 70), 20.0, 230.0, fall=160.0, on={'Birth': [(0, 1.0), (.12, 0.0)]})])
    c = (0, 0, 78)
    q = k.limb('Moon', k.life.size([(0, .15), (t(130), 1.10), (t(230), 1.0), (t(560), 1.04), (1, 1.35)]), at=c, face=True)
    with k.veil([(0, 0.0), (t(40), 1.0), (t(520), .95), (1, 0.0)]):
        k.whole('moon', add(c, (2, 0, 0)), 72, 72, {q: 1.0})
    s = k.limb('Ring', k.life.size([(0, .3), (t(180), 1.0), (1, 1.5)]), at=c, face=True)
    w = k.limb('RingTurn', k.life.turning(3000, 1, (1, 0, 0)), at=c, on=s)
    with k.veil([(0, 0.0), (t(80), 1.0), (t(450), .8), (1, 0.0)], tint=(.86, .86, 1.0)):
        k.seal('sealj', add(c, (1, 0, 0)), 150, {w: 1.0}, .60, 1.0, 40, (0, 1, 0), UP)
    k.flare('Flash', c, 190, 'b', 0, 330, B, 200)
    h = k.limb('Hem', k.life.size([(0, (.15, .15, 1)), (t(520), 1.0)]))
    with k.veil([(0, 1.0), (t(200), .9), (t(520), 0.0)], tint=MOONLIT):
        k.hem(185, 9, 30, {h: 1.0}, 8)
    return k.made()


def mooncut():
    """a cut like the new moon"""
    B = 430.0
    t = lambda ms: ms / B
    k = Lux('HighborneMoonCut', seqs(430), motes=[trail('Sparks', STAR, 260, .5, (6.0, 8.0, 1.0), SILVER, (0, 0, 62), 16.0, 190.0, fall=240.0, on={'Birth': [(0, 1.0), (.25, 0.0)]})])
    c = (0, 0, 62)
    f = k.limb('Face', at=c, face=True)
    q = k.limb('Cut', k.life.lean((1, 0, 0), [(0, -80.0), (t(150), 40.0), (1, 75.0)]), k.life.size([(0, .4), (t(120), 1.0), (1, 1.18)]), at=c, on=f)
    with k.veil([(0, 0.0), (t(30), 1.0), (t(170), 1.0), (1, 0.0)], tint=PALE):
        k.pic('crescent', add(c, (20, 0, 0)), 62, 62, {q: 1.0})
        k.pic('crescent', add(c, (22, 0, 0)), 44, 70, {q: 1.0})
    k.flare('Flash', c, 60, 'b', 30, 300, B, 74, near=18)
    return k.made()


# --------------------------------------------------------------------------- On My Mark
def moonmark():
    """three crescents close on whom he has marked like a sight, and burst into stars at the last arrow"""
    B = 320.0
    t = lambda ms: ms / B
    k = Lux('HighborneMoonMark', seqs(320, 900, 650), sounds=[('SNDXAFAE', 'Birth', 0)], motes=[
        trail('Stars', STAR, 460, .8, (8.0, 11.0, 1.0), SILVER, (0, 0, 0), 14.0, 210.0, fall=150.0, on={'Death': [(0, 1.0), (.12, 0.0)]})])
    f = k.limb('Face', face=True)
    a = k.limb('Sight', k.life.lean((1, 0, 0), [(0, -150.0), (1, 0.0)]), on=f)
    w = k.limb('SightTurn', k.life.turning(4200, 1, (1, 0, 0)), on=a)
    s = k.limb('Ring', k.life.size([(0, 2.2), (t(220), .92), (1, 1.0)], [(0, 1.0), (1, 1.6)]), on=w)
    with k.veil([(0, 0.0), (t(150), 1.0)], [(0, 1.0), (.5, 0.0)], tint=(.86, .86, 1.0)):
        k.seal('sealj', (10, 0, 0), 60, {s: 1.0}, .62, 1.0, 32, (0, 1, 0), UP)
    for i in range(3):
        d = 90.0 + 120.0 * i
        o = (0.0, math.cos(math.radians(d)), math.sin(math.radians(d)))
        m = k.limb('Moon%d' % i, k.life.move([(0, tuple(110 * c for c in o)), (t(230), tuple(-6 * c for c in o)), (1, (0, 0, 0))], [(0, (0, 0, 0)), (.7, tuple(95 * c for c in o))]), at=tuple(36 * c for c in o), on=w)
        with k.veil([(0, 0.0), (t(80), 1.0)], [(0, 1.0), (.6, 0.0)], tint=PALE):    # its hollow side to the middle
            k.pic('crescent', add((14, 0, 0), o, 36), 21, 21, {m: 1.0}, tuple(-c for c in o), KB.cross((1, 0, 0), tuple(-c for c in o)))
    p = k.limb('Point', k.life.pulse(.8, 1.2, 300), on=k.limb('PointUp', k.life.size([(0, .01), (t(220), .01), (1, 1.0)], [(0, 1.0), (.1, .01)]), on=f))
    k.pic('spark', (16, 0, 0), 20, 20, {p: 1.0})
    k.flare('Burst', (0, 0, 0), 85, 'b', 0, 480, 650.0, 125, 'death', near=18)
    return k.made()


def moonarrow():
    """an arrow of the archers at his mark: a comet of silver"""
    k = Lux('HighborneMoonArrow', seqs(40, 700, 450), motes=[
        trail('Wake', STAR, 46, .45, (4.0, 6.0, 1.0), SILVER, (-14, 0, 0), 8.0, 10.0),
        trail('Hit', STAR, 200, .45, (5.0, 7.0, 1.0), SILVER, (0, 0, 0), 6.0, 130.0, fall=180.0, on=HIT)], tails=[tail('Light', (-16, 0, 0), 5.5, (.60, .66, 1.0), .30)])
    core = k.limb('Core', k.life.size(death=[(0, 1.0), (.05, .01)]))
    s = k.limb('Turn', k.life.turning(520, 1, (1, 0, 0)), on=core)
    with k.veil(rest=1.0, tint=(.70, .86, 1.0)):
        for q in ((0, 1, 0), (0, 0, 1)):
            k.band([(26 - 118 * f, 0, 0) for f in (j / 4.0 for j in range(5))], lambda f: 12 * (1 - .5 * f), {s: 1.0}, q)
        for q in ((0, 1, 0), (0, 0, 1)):                        # an owl's feather for a tail
            k.pic('feather', (-26, 0, 0), 8, 18, {s: 1.0}, q, (-1, 0, 0))
    g = k.limb('Head', at=(24, 0, 0), on=core, face=True)
    k.glare((24, 0, 0), 24, g, 'b')
    k.pic('spark', (26, 0, 0), 24, 24, {g: 1.0})
    k.flare('Flash', (0, 0, 0), 38, 'b', 0, 300, 450.0, 44, 'death')
    return k.made()


# --------------------------------------------------------------------------- The Night Patrol
def patrolmoon():
    """a giant full moon rises behind him"""
    B = 3200.0
    t = lambda ms: ms / B
    k = Lux('HighbornePatrolMoon', seqs(3200), sounds=[('SNDXABTR', 'Birth', 0), ('SNDXAEST', 'Birth', 300)], motes=[
        falling('Feathers', FEATHER, SILVER, (20, 0, 330), 460, 18, 2.4, (10.0, 13.0, 12.0), {'Birth': [(0, 0.0), (t(300), 1.0), (t(2200), 0.0)]}, 12.0, 46.0),
        trail('Stars', STAR, 60, 1.6, (6.0, 10.0, 1.0), SILVER, (0, 0, 240), 420.0, 20.0, on={'Birth': [(0, 0.0), (t(300), 1.0), (t(2300), 0.0)]})])
    c = (0, 0, 262)
    up = k.limb('Rise', k.life.move([(0, (0, 0, -230)), (t(650), (0, 0, 12)), (t(850), (0, 0, 0)), (1, (0, 0, 14))]), k.life.size([(0, .55), (t(600), 1.0), (1, 1.05)]), at=c, face=True)
    with k.veil([(0, 0.0), (t(260), .72), (t(2100), .72), (1, 0.0)], tint=(.80, .86, 1.0)):
        k.whole('moon', c, 172, 172, {up: 1.0})
    with k.veil([(0, 0.0), (t(300), .75), (t(2100), .6), (1, 0.0)]):
        k.glare(add(c, (-6, 0, 0)), 390, up, 'b')
    w = k.limb('Halo', k.life.turning(30000, 1, (1, 0, 0)), at=c, on=up)
    with k.veil([(0, 0.0), (t(500), 0.0), (t(900), .6), (t(2100), .6), (1, 0.0)], tint=(.80, .84, 1.0)):
        k.seal('sealj', add(c, (-3, 0, 0)), 330, {w: 1.0}, .60, 1.0, 56, (0, 1, 0), UP)
    for i, (y, z, s) in enumerate(((-250, 150, 34), (228, 96, 26), (-150, -190, 30), (262, -60, 40), (70, 236, 28))):     # stars around it
        p = add(c, (4, y, z))
        q = k.limb('Star%d' % i, k.life.pulse(.3, 1.2, 620 + 170 * i), at=p, on=k.limb('Star%dUp' % i, k.life.size([(0, .01), (t(500 + 130 * i), .01), (t(700 + 130 * i), 1.0), (t(2300), 1.0), (t(2700), .01)]), at=p, on=up))
        k.pic('spark', p, s, s, {q: 1.0})
    return k.made()


def patrolnight():
    """night falls on a stretch of their way: a veil full of stars, 480 long and 680 wide"""
    B = 2700.0
    t = lambda ms: ms / B
    k = Lux('HighbornePatrolNight', seqs(2700), motes=[trail('Stars', STAR, 26, 1.5, (4.0, 8.0, 1.0), SILVER, (0, 0, 14), 460.0, 26.0, cone=10.0, on={'Birth': [(0, 1.0), (t(1500), 0.0)]})])
    q = k.limb('Sky', k.life.size([(0, (.55, .8, 1)), (t(420), 1.0)]))
    with k.veil([(0, 0.0), (t(300), .92), (t(1500), .92), (1, 0.0)]):
        k.whole('night', (0, 0, 9), 340, 240, {q: 1.0}, (0, -1, 0), (1, 0, 0))
    for i, (x, y, s) in enumerate(((-130, 170, 30), (60, -210, 24), (150, 60, 34), (-70, -60, 22))):
        w = k.limb('Star%d' % i, k.life.pulse(.2, 1.1, 540 + 130 * i), at=(x, y, 22), face=True, on=k.limb('Star%dUp' % i, k.life.size([(0, .01), (t(200 + 90 * i), .01), (t(400 + 90 * i), 1.0), (t(1600), 1.0), (t(2100), .01)]), at=(x, y, 22)))
        k.pic('spark', (x, y, 22), s, s, {w: 1.0})
    return k.made()


def patroltrail():
    """bands of light behind a rider"""
    k = Lux('HighbornePatrolTrail', seqs(250, 1000, 700), motes=[trail('Dust', STAR, 40, .9, (5.0, 9.0, 1.0), SILVER, (-20, 0, 26), 44.0, 26.0, cone=60.0)], tails=[
        tail('Low0', (-10, 20, 16), 6.0, (.54, .62, 1.0), .75), tail('Low1', (-10, -20, 16), 6.0, (.54, .62, 1.0), .75), tail('High', (-6, 0, 104), 9.0, (.80, .80, 1.0), .55),
        tail('Wide', (-30, 0, 9), 26.0, (.14, .26, .90), .62, alpha=.8)])
    g = k.limb('Glow', k.life.size([(0, .2), (1, 1.0)], [(0, 1.0), (1, .2)]), at=(-10, 0, 56), face=True)
    with k.veil(rest=.55):
        k.glare((-10, 0, 56), 84, g, 'b')
    return k.made()


def patrolpaws():
    """the prints of a panther's paws, in light"""
    B = 1700.0
    k = Lux('HighbornePatrolPaws', seqs(1700))
    for i, (x, y, wait) in enumerate(((22, 15, 0), (-20, -15, 90))):
        t = lambda ms: (ms + wait) / B
        q = k.limb('Paw%d' % i, k.life.size([(0, 1.35), (t(130), 1.0)]), at=(x, y, 8))
        with k.veil([(0, 0.0), (t(0), 0.0), (t(40), 1.0), (t(700), .8), (1, 0.0)], tint=(.66, .84, 1.0)):
            k.pic('petal', (x - 4, y, 8), 15, 13, {q: 1.0}, (0, 1, 0), (1, 0, 0))
            for a in (-52, -18, 18, 52):                        # four toes
                e = polar(1, a)
                k.pic('petal', add((x - 6, y, 8), e, 22), 5.5, 8, {q: 1.0}, polar(1, a + 90), e)
        with k.veil([(0, 0.0), (t(40), .5), (t(700), .3), (1, 0.0)]):
            k.flatp('lightb', (x, y, 7), 34, {q: 1.0})
    return k.made()


def moondust():
    """a rider goes back into the moonlight"""
    B = 1300.0
    t = lambda ms: ms / B
    k = Lux('HighborneMoonDust', seqs(1300), motes=[
        trail('Dust', STAR, 260, 1.0, (7.0, 9.0, 1.0), SILVER, (0, 0, 60), 74.0, 70.0, cone=60.0, fall=-60.0, on={'Birth': [(0, 1.0), (t(260), 0.0)]}),
        falling('Feathers', FEATHER, SILVER, (0, 0, 80), 60, 34, 1.3, (8.0, 10.0, 8.0), {'Birth': [(0, 1.0), (t(240), 0.0)]}, 40.0, 40.0)])
    c = (0, 0, 74)
    q = k.limb('Moon', k.life.size([(0, .4), (t(160), 1.0), (1, 1.3)]), k.life.move([(0, (0, 0, 0)), (1, (0, 0, 46))]), at=c, face=True)
    with k.veil([(0, 0.0), (t(110), .9), (t(420), .7), (1, 0.0)], tint=PALE):
        k.pic('crescent', add(c, (3, 0, 0)), 40, 40, {q: 1.0})
    with k.veil([(0, 0.0), (t(80), .8), (1, 0.0)]):
        k.glare(c, 96, q, 'b')
    return k.made()


def effects(parts):
    """{file: model}"""
    out = {'MoonGlaive': moonglaive(parts), 'WatchSeal': watchseal(parts)}
    for f in (watchbond, watchleash, watchend, watchsnap, watchstake, roundmoon, moonturn, mooncut, moonmark, moonarrow, patrolmoon, patrolnight, patroltrail, patrolpaws, moondust):
        out[NAMES[f.__name__]] = f()
    return out


NAMES = {n.lower(): n for n in ('WatchBond', 'WatchLeash', 'WatchEnd', 'WatchSnap', 'WatchStake', 'RoundMoon', 'MoonTurn', 'MoonCut', 'MoonMark', 'MoonArrow', 'PatrolMoon', 'PatrolNight',
                                'PatrolTrail', 'PatrolPaws', 'MoonDust')}
