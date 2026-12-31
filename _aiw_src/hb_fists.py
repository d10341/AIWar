"""The fists of Illidan and the glaive of Jarod (the heroes were made anew on 2026-12-29: hb_data.py, hb_heroes.j), and the arcane light
the effects of all four Highborne heroes begin with.

illidan(model) -> the model with blows, a dash, a flurry and a leap put together out of its own sequences (hb_moves.py)
fist(Illidan's model) -> his own hand, closed here finger by finger (or held up open: OPEN), for the hands and fists of light
glaive(Jarod's model) -> the glaive he holds, for the one that flies
Arc -> an effect made of the light of the Arcane Construct (its three pictures); hb_lux.Lux goes on from it"""
import math
import random

import hb_moves as V
import he_fx as HF
import kitbash as KB
import vd_kit as VK

TWO, THREE, POWER, ANGRY = 'Cinematic attack two', 'Cinematic attack three', 'Cinematic PowerUp', 'Cinematic Angry One'
GLOW = 11                                                       # the part of his model that is the light on his hands
SWING1, SWING2 = 'SNDXKDH1', 'SNDXKDH2'                         # the sounds of the Demon Hunter's blows

ILLIDAN = [
    ('Stand 1', None, {}), ('Stand 2', None, {}), ('Stand 3', None, {}), ('Stand Ready 1', None, {}), ('Stand Channel 1', None, {}),
    ('Walk 1', None, {}), ('Death 1', None, {}), ('Dissipate', None, {}), ('Spell 1', None, {}),
    # his blows: each of them strikes after 0.35 seconds (udp1)
    ('Attack 1', [('Attack 1', 0, .13, 210), ('Attack 1', .13, .24, 130), ('Attack 1', .24, 1, 640)], {'events': {SWING1: [260]}}),
    ('Attack 2', [(TWO, .04, .58, 340), (TWO, .58, 1, 270), ('Stand Ready 1', 0, .16, 160, 130)], {'events': {SWING1: [250]}}),
    ('Attack 3', [(THREE, 0, .43, 340), (THREE, .43, 1, 440), ('Stand Ready 1', 0, .16, 160, 130)], {'events': {SWING2: [240]}}),
    # the last blow of three
    ('Attack Slam', [('Attack 2', 0, .22, 340), ('Attack 2', .22, .74, 640)], {'events': {SWING2: [220], SWING1: [560]}}),
    # the dash along a ley line: a lunge, bent forward
    ('Spell Throw', [(ANGRY, .26, .32, 300)], {'loop': True, 'lean': (16, 6), 'events': {SWING2: [10]}}),
    # a flurry: four blows in 0.64 seconds, over and over
    ('Spell Channel', [('Attack 1', .14, .27, 170), (TWO, .44, .64, 200, 40), ('Attack 1', .12, .27, 210, 60), (THREE, .26, .48, 200, 40), ('Attack 1', .14, .14, 60, 60)],
     {'loop': True, 'events': {SWING1: [60, 390], SWING2: [230, 540]}}),
    # the leap (0.88 seconds in the air) and the fist in the ground
    ('Spell Slam', [('Spell Throw 1', .06, .56, 640), (POWER, .11, .235, 290, 60), (POWER, .235, .34, 380), ('Stand Ready 1', 0, .16, 220, 180)],
     {'events': {SWING2: [20], SWING1: [700]}}),
]


def illidan(data):
    data = V.lit(data, GLOW, (TWO, THREE, POWER, ANGRY))
    return V.splice(data, ILLIDAN)


# --------------------------------------------------------------------------- shapes
IMP = 'war3mapImported\\Highborne\\'
FLOW, CORE, RIM = IMP + 'ConstructFlow.blp', IMP + 'ConstructCore.blp', IMP + 'ConstructRim.blp'      # the light the Arcane Construct is made of
SKIN = IMP + 'Illidan_Illidan_Young_Main_Diffuse.blp'
BLADE, GRIP = IMP + 'Jarod_NightElf_Maiev_Weapon_Diffuse.blp', IMP + 'Jarod_Human_Spellbreaker_Weapon_Diffuse.blp'
VIOLET = ((.95, .80, 1.0), (.70, .35, 1.0), (.35, .10, .80))
SILVER = ((.95, .98, 1.0), (.70, .82, 1.0), (.30, .40, .80))
STAR, GLOW1 = 'Textures\\star4_32.blp', 'Textures\\GenericGlow1.blp'
add, polar, UP = VK.add, VK.polar, (0.0, 0.0, 1.0)
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
FINGERS = ['R_%s_finger_0%%d_bind_jnt' % f for f in ('ind', 'mid', 'rng', 'pnk')]
CURL = ((78, 100, 62), (80, 102, 62), (82, 102, 62), (84, 102, 62))        # degrees every joint of a finger bends by
SPREAD = (-.06, -.02, .02, .06)
THUMB = ((1.5, .8, 2.6), (1.3, -1.5, 2.5), (-.5, -3.8, .3))                 # where its three bones point: along the hand, across it, to the palm
LEVEL = ((0, 0, -1), (0, 1, 0), (1, 0, 0))                      # knuckles forward (+x), the back of the hand up
OPEN = (((3, 7, 5), (1, 5, 4), (3, 6, 5), (7, 8, 6)), (-.15, -.04, .07, .19), ((1.5, 1.5, .5), (2.0, 1.25, .2), (2.3, 1.0, -.1)))      # the same for a hand held up open


def fist(data, curl=CURL, spread=SPREAD, thumb=THUMB):
    """the right hand of Illidan's model, closed (*OPEN: open), without the arm: knuckles down (-z), the back of the hand to +x, the wrist up; the middle
    knuckle is the origin"""
    m = KB.load(data)
    J, I = (lambda n: m.byname[n]['pivot']), (lambda n: m.byname[n]['id'])
    wrist, mid = J('bone_hand_right'), J(FINGERS[1] % 1)
    along = KB.unit(sub(mid, wrist))
    across = sub(J(FINGERS[0] % 1), J(FINGERS[3] % 1))
    across = KB.unit(tuple(a - KB.dot(across, along) * b for a, b in zip(across, along)))
    back = KB.cross(along, across)
    s = 1 if KB.dot(sub(J(FINGERS[1] % 3), J(FINGERS[1] % 2)), back) > 0 else -1
    palm = tuple(s * c for c in back)
    W = {}

    def bend(names, ways):
        up = KB.ID
        for k, n in enumerate(names):
            q = J(names[k + 1]) if k < 2 else tuple(2 * x - y for x, y in zip(J(n), J(names[k - 1])))
            now = KB.unit(KB.turn(up, sub(q, J(n))))            # where this bone points after those before it have turned
            to = KB.unit(tuple(sum(c * e[i] for c, e in zip(ways[k], (along, across, palm))) for i in range(3)))
            up = KB.mul(KB.about(KB.swing(now, to), KB.apply(up, J(n))), up)
            W[I(n)] = up
    for f, c, s_ in zip(FINGERS, curl, spread):
        a, ways = 0, []
        for x in c:
            a += x
            ways.append((math.cos(math.radians(a)), s_, math.sin(math.radians(a))))
        bend([f % k for k in (1, 2, 3)], ways)
    bend(['R_tmb_0%d_bind_jnt' % k for k in (1, 2, 3)], thumb)
    par, mats = {i: n['parent'] for i, n in m.nodes.items()}, {}
    for i in m.nodes:
        j = i
        while j in m.nodes and j not in W:
            j = par[j]
        mats[i] = W.get(j, KB.ID)
    hand = {i for i, n in m.nodes.items() if n['name'].startswith(('bone_hand_right', 'R_lwr_arm', 'R_ind', 'R_mid', 'R_rng', 'R_pnk', 'R_tmb'))}
    skin = m.geos[0]
    g = KB.skin(KB.pick(skin, lambda c, t: all(sum(k for b, k in skin.W[i].items() if b in hand) > .5 for i in t)), mats)
    top = tuple(-c for c in palm)
    third = KB.cross(tuple(-c for c in along), top)
    fr = lambda v: (KB.dot(v, top), KB.dot(v, third), -KB.dot(v, along))
    g.P, g.N = [fr(sub(p, mid)) for p in g.P], [fr(n) for n in g.N]
    return g


def _fit(g, scale, turn=None, off=(0, 0, 0), bone=None, tiles=None):
    """a part made bigger, turned (rows of a rotation), moved, on one bone; tiles: its picture repeats so much oftener"""
    g = g.copy()
    r = turn or ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    rot = lambda p: tuple(sum(r[i][j] * p[j] for j in range(3)) for i in range(3))
    g.P = [add(tuple(c * scale for c in rot(p)), off) for p in g.P]
    g.N = [rot(n) for n in g.N]
    if bone is not None:
        g.W = [{bone: 1.0}] * len(g.P)
    if tiles:
        g.UV = [(u * tiles, v * tiles) for u, v in g.UV]
    return g


def _cut(g, z):
    """what lies below the height z, with a straight edge"""
    g = KB.pick(g, lambda c, t: min(g.P[i][2] for i in t) < z - .2)
    g.P = [(x, y, min(h, z)) for x, y, h in g.P]
    return g


class Arc(HF.Fx):
    """an effect of arcane light: the streams, the core and the rim of the Construct; steel of Jarod's glaive"""
    ORDER = ('steel', 'grip', 'fist', 'veil', 'stream') + HF.Fx.ORDER

    def material(self, name):
        b = self.b
        T = lambda p, w=3: b.texture(p, 0, w)
        if name == 'steel':
            return b.material((0, 0, T(BLADE, 0)), (3, 0x1, T(BLADE, 0), -1, .35))
        if name == 'grip':
            return b.material((0, 0, T(GRIP, 0)))
        if name == 'fist':
            # his own hand, light running under the skin, a bright rim
            return b.material((0, 0, T(SKIN, 0)), (3, 0x1, T(SKIN, 0), -1, .30), (3, 0x1, T(CORE), b.flow(0, -1, 2600), .75), (3, 0x3, T(RIM, 0)))
        if name == 'veil':
            return b.material((2, 0x11, T(FLOW), b.flow(0, -1, 1100)))
        if name == 'stream':
            return b.material((3, 0x11, T(FLOW), b.flow(0, -1, 700)))
        return HF.Fx.material(self, name)

    def ribbon(self, line, wide, W, col, side, times=1.0, mat='stream'):
        """a stream of light along a line of points. wide(share of the way): half its width; side: the way across it"""
        n = len(line) - 1
        u0, u1 = (col + .06) / 8.0, (col + .94) / 8.0
        rows, uvs = [], []
        for i, p in enumerate(line):
            f = i / float(n)
            s = side(f) if callable(side) else side
            rows.append([add(p, s, wide(f)), add(p, s, -wide(f))])
            uvs.append([(u0, times * f), (u1, times * f)])
        self.put(mat, VK.loft(rows, uvs, W, 80))

    def ring(self, c, r0, r1, W, col=6, n=36, times=4, high=0.0, mat='veil'):
        """a wave on the ground: haze inside, a bright hem outside"""
        u0, u1 = (col + .03) / 8.0, (col + .97) / 8.0
        rows, uvs = [], []
        for i in range(n + 1):
            a = 360.0 * i / n
            rows.append([add(c, polar(r0, a)), add(add(c, polar(r1, a)), UP, high)])
            uvs.append([(u0, times * i / float(n)), (u1, times * i / float(n))])
        self.put(mat, VK.loft(rows, uvs, W, 80))

    def cracks(self, r, n, W, seed=1, z=5.0, wide=9.0):
        """the ground breaks open, light in the cracks"""
        rnd = random.Random(seed)
        for i in range(n):
            a = 360.0 * i / n + rnd.uniform(-13, 13)
            far = r * rnd.uniform(.62, 1.0)
            line, m = [], 6
            for j in range(m + 1):
                f = j / float(m)
                line.append(add(polar(far * (.10 + .90 * f), a + (rnd.uniform(-9, 9) if 0 < j else 0)), UP, z))
            self.ribbon(line, lambda f: wide * (1 - f) ** .8 + .4, W, (0, 3, 1)[i % 3], polar(1, a + 90), 1.4)

    def star(self, c, r, on, n=9, seed=1, col=0, thin=.10):
        """splinters of light around a point, facing the eye"""
        rnd = random.Random(seed)
        for i in range(n):
            a = 2 * math.pi * (i + rnd.uniform(-.3, .3)) / n
            d = (0.0, math.cos(a), math.sin(a))
            q = r * rnd.uniform(.55, 1.0)
            self.ribbon([add(c, d, q * (.10 + .90 * j / 3.0)) for j in range(4)], lambda f: q * thin * (1 - f) + .3, {on: 1.0}, (0, 3, 5)[i % 3], (0.0, -math.sin(a), math.cos(a)))

    def made(self):
        return self.finish()


# --------------------------------------------------------------------------- the glaive of the Captain of the Guard
def glaive(data):
    """[(material, part)]: Jarod's own glaive, flat (z up), its length along x, its middle at the origin, one unit long from tip to tip"""
    m = KB.load(data)
    parts = [('steel', m.geos[13]), ('grip', m.geos[14])]
    P = [p for _, g in parts for p in g.P]
    mid = tuple(sum(p[k] for p in P) / len(P) for k in range(3))
    # the way of its greatest length, then the way it is widest across that
    x = KB.unit(sub(max(P, key=lambda p: KB.dot(sub(p, mid), sub(p, mid))), mid))
    for _ in range(12):
        far = max(P, key=lambda p: KB.dot(p, x)), min(P, key=lambda p: KB.dot(p, x))
        x = KB.unit(sub(*far))
    mid = tuple((a + b) / 2 for a, b in zip(*far))
    flat = lambda p: tuple(a - KB.dot(sub(p, mid), x) * b for a, b in zip(sub(p, mid), x))
    y = KB.unit(flat(max(P, key=lambda p: KB.dot(flat(p), flat(p)))))
    z = KB.cross(x, y)
    long_ = KB.dot(sub(*far), x)
    fr = lambda v: (KB.dot(v, x), KB.dot(v, y), KB.dot(v, z))
    out = []
    for mat, g in parts:
        g = KB.tidy(g)
        g.P, g.N = [tuple(c / long_ for c in fr(sub(p, mid))) for p in g.P], [fr(n) for n in g.N]
        out.append((mat, g))
    across = [p[1] for _, g in out for p in g.P]
    off = (max(across) + min(across)) / 2
    for _, g in out:
        g.P = [(p[0], p[1] - off, p[2]) for p in g.P]
    return out
