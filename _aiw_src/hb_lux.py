"""The light the spells of the Highborne heroes are made of (2026-12-31): the kit hb_watch.py (Jarod), hb_glass.py (Vashj), hb_dawn.py
(Dath'Remar) and hb_ley.py (Illidan) work with.

Lux(name, sequences, spots, sounds, motes, tails) is hb_fists.Arc (streams, waves, cracks of arcane light) and more:
  seal, pic, band, runeband, links, beam     pieces cut from the seals (hb_seals.py) and from the pictures painted here
  grown, up_down, flash                      how things open, fade and flare up
  tails                                      ribbon emitters: a smooth band of light that follows whatever moves the effect
  hang='Limb' in a mote or a tail            it hangs on that limb instead of the ground
pictures() -> {path: BLP}: the seals, a sheet of lights (phoenix, feather, petal, crescent, spark, comet, a band of signs: white on black, tinted
where they are used), the full moon, the glass of the queen's mirrors, a chain, tumbling feathers and petals, a sky full of stars, the light of a tail."""
import math
import random
import struct

import forge as F
import hb_fists as HB
import he_fx as HF
import kitbash as KB
import ng_fx as X
import vd_kit as VK
from ng_fx import mist, seqs, spray, trail      # (for the four modules that make the effects)

IMP, UP, add, polar = HB.IMP, (0.0, 0.0, 1.0), VK.add, VK.polar
SEALS = {'sealj': 'SealWatch', 'sealv': 'SealMirror', 'seald': 'SealSun', 'seali': 'SealLey'}
WHOSE = {'sealj': 'jarod', 'sealv': 'vashj', 'seald': 'dath', 'seali': 'illidan'}
SHEET, MOON, GLASS, CHAIN = IMP + 'Lights.blp', IMP + 'FullMoon.blp', IMP + 'MirrorGlass.blp', IMP + 'MoonChain.blp'
FEATHER, PETAL, TAIL, NIGHT, TRIM, EDGE = IMP + 'LightFeathers.blp', IMP + 'LightPetals.blp', IMP + 'LightTail.blp', IMP + 'NightSky.blp', HF.DIR + 'Trim.blp', IMP + 'LightRim.blp'
STAR, GLOW1 = HB.STAR, HB.GLOW1
# colours of motes: young, grown, old
SILVER, VIOLET = HB.SILVER, HB.VIOLET
ROSE = ((1.0, .92, .98), (1.0, .55, .88), (.60, .12, .60))
GOLD = ((1.0, .97, .80), (1.0, .80, .38), (.75, .34, .06))
LEY = ((.88, .96, 1.0), (.42, .68, 1.0), (.18, .16, .85))
CELL = {'phoenix': (0, 0, 128, 128), 'feather': (128, 0, 64, 64), 'petal': (192, 0, 64, 64), 'crescent': (128, 64, 64, 64), 'spark': (192, 64, 64, 64),
        'comet': (0, 128, 256, 64), 'band': (0, 192, 256, 64)}       # of the sheet of lights: x, y, wide, high


def cell(n, u, v):
    """a point of a cell of the sheet of lights"""
    x, y, w, h = CELL[n]
    return (x + 1 + (w - 2) * u) / 256.0, (y + 1 + (h - 2) * v) / 256.0


def _ribboned(data, times, tails):
    """the blank model with ribbon emitters. A tail: name, at, wide (half of it, along y of its limb), colour, alpha, life, rate"""
    if not tails:
        return data
    import mdxdown as M
    ch = list(M._chunks(data))
    piv = dict(ch)[b'PIVT']
    body = b''
    for t in tails:
        keys = [(a, 0.0 if n == 'Death' else 1.0) for n, a, _, _ in times]
        vis = b'KRVS' + struct.pack('<IIi', len(keys), 0, -1) + b''.join(struct.pack('<if', *k) for k in keys)
        w = t['wide'] if isinstance(t['wide'], tuple) else (t['wide'],) * 2
        rec = VK._node(t['name'], len(piv) // 12, 0, 0x4000) + struct.pack('<7f', w[0], w[1], t.get('alpha', .9), *(t['colour'] + (t['life'],)))
        rec += struct.pack('<IIIIif', 0, t.get('rate', 25), 1, 1, 0, t.get('fall', 0.0)) + vis
        body += struct.pack('<I', len(rec) + 4) + rec
        piv += struct.pack('<3f', *t['at'])
    out = []
    for tag, b in ch:
        if tag == b'EVTS':
            out.append((b'RIBB', body))
        out.append((tag, piv if tag == b'PIVT' else b))
    if b'EVTS' not in dict(ch):
        out.append((b'RIBB', body))
    return data[:4] + b''.join(M._chunk(tag, b) for tag, b in out)


def _hung(data, where):
    """motes and tails hang on limbs: where {name of the emitter: name of the limb}"""
    import mdxdown as M
    ch = [[t, bytearray(b)] for t, b in M._chunks(data)]
    named = {}
    for t, b in ch:
        if t in (b'BONE', b'PRE2', b'RIBB'):
            for o in M._node_offsets(t, bytes(b)):
                named[bytes(b[o + 4:o + 84]).split(b'\0')[0].decode('latin1')] = (b, o)
    for name, limb in where.items():
        b, o = named[name]
        struct.pack_into('<i', b, o + 88, struct.unpack_from('<i', named[limb][0], named[limb][1] + 84)[0])
    return data[:4] + b''.join(M._chunk(t, bytes(b)) for t, b in ch)


class Lux(HB.Arc):
    ORDER = ('night', 'chain', 'gem', 'gilt', 'might', 'sunhand', 'fireblade', 'moonsteel', 'moon', 'glass', 'water') + HB.Arc.ORDER + tuple(SEALS) + ('shine', 'sheet', 'tail')

    def __init__(self, name, times, spots=None, sounds=(), motes=(), tails=()):
        self.seqs = VK.spread(times)
        self.b = VK.Body(_ribboned(X.blank(name, self.seqs, spots, sounds, motes), self.seqs, tails))
        self.life = VK.Life(self.b, self.seqs)
        self.parts, self.turn, self.fades, self.now = {}, 0.0, [], None
        self.hangs = {m['name']: m['hang'] for m in list(motes) + list(tails) if 'hang' in m}
        self.tails = [t.get('mat', 'tail') for t in tails]

    def made(self):
        if self.tails:
            import mdxdown as M
            b, own = bytearray(self.b.ch[b'RIBB']), {}
            for o, mat in zip(M._node_offsets(b'RIBB', bytes(b)), self.tails):
                if mat not in own:
                    own[mat] = self.material(mat)
                struct.pack_into('<i', b, o + struct.unpack_from('<I', b, o)[0] + 44, own[mat])
            self.b.ch[b'RIBB'] = bytes(b)
        d = self.finish()
        return _hung(d, self.hangs) if self.hangs else d

    def material(self, name):
        b = self.b
        T = lambda p, w=0: b.texture(p, 0, w)
        if name in SEALS:
            return b.material((3, 0x11, T(IMP + SEALS[name] + '.blp')))
        if name == 'sheet':
            return b.material((3, 0x11, T(SHEET)))
        if name == 'tail':
            return b.material((3, 0x11, T(TAIL)))
        if name == 'moon':                                      # the disc of the moon, with some light of its own
            return b.material((2, 0x11, T(MOON)), (3, 0x11, T(MOON), -1, .10))
        if name == 'night':
            return b.material((2, 0x11, T(NIGHT)))
        if name == 'glass':
            return b.material((2, 0x11, T(GLASS)))
        if name == 'shine':                                     # light that runs over glass and steel
            return b.material((3, 0x13, T(GLASS), b.flow(1, 0, 5200), .8))
        if name == 'water':                                     # water of the Well that is thrown up: a veil, light that runs in it
            return b.material((2, 0x11, T(HB.FLOW, 3), b.flow(0, -1, 1100)), (3, 0x11, T(HB.FLOW, 3), b.flow(0, -1, 700)))
        if name == 'chain':
            return b.material((1, 0x11, T(CHAIN)))
        if name == 'gem':                                       # a crystal of the Well
            return b.material((0, 0x0, T(HB.CORE, 3)), (3, 0x3, T(HB.RIM, 0)), (3, 0x3, T(GLASS, 3), -1, .55))
        if name == 'gilt':
            return b.material((0, 0x0, T(TRIM, 1)), (3, 0x1, T(TRIM, 1), -1, .55))
        if name == 'might':                                     # what the fist of the Well is made of: glass, light that runs in it, a bright rim
            return b.material((0, 0x2, T(GLASS, 3)), (3, 0x1, T(HB.CORE, 3), b.flow(0, -1, 2600), .48), (3, 0x3, T(HB.RIM, 0)))
        if name == 'sunhand':                                   # a hand of golden light: fire that runs in it, a polish over it
            return b.material((0, 0x0, T(HF.DIR + HF.FILES['skin'] + '.blp', 3), b.flow(0, 1, 3600)), (3, 0x1, T(HF.DIR + HF.FILES['skin'] + '.blp', 3), b.flow(0, 1, 3600), .30), (3, 0x3, T(EDGE)))
        if name == 'fireblade':
            return b.material((0, 0x1, T(HF.DIR + HF.FILES['skin'] + '.blp', 3), b.flow(0, 1, 1500)), (3, 0x3, T(HB.RIM, 0), -1, .4))
        if name == 'moonsteel':
            return b.material((0, 0x0, T(HB.BLADE, 3)), (3, 0x2, T(GLASS, 3), -1, .55), (3, 0x1, T(HB.BLADE, 3), -1, .20))
        return HB.Arc.material(self, name)

    # ---- pieces
    def seal(self, name, c, r, W, lo=0.0, hi=1.0, n=48, ex=(1, 0, 0), ey=(0, 1, 0)):
        """a ring of a seal, from the share lo of its radius to hi (the file holds a quarter of it)"""
        at = lambda q, a: add(add(c, ex, q * r * math.cos(a)), ey, q * r * math.sin(a))
        uv = lambda q, a: (min(.998, max(.002, q * math.cos(a))), min(.998, max(.002, 1 - q * math.sin(a))))
        m = n // 4
        for k in range(4):
            rows, uvs = [], []
            for i in range(m + 1):
                a = math.pi / 2 * i / m
                rows.append([at(lo, a + k * math.pi / 2), at(hi, a + k * math.pi / 2)])
                uvs.append([uv(lo, a), uv(hi, a)])
            self.put(name, VK.loft(rows, uvs, W, 80))

    def pic(self, n, c, w, h, W, ex=(0, 1, 0), ey=(0, 0, 1), mat='sheet'):
        """a cell of the sheet of lights, half as wide as w and half as high as h"""
        q = [add(add(c, ex, x * w), ey, y * h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.put(mat, F.part(q, [cell(n, *p) for p in ((0, 1), (1, 1), (1, 0), (0, 0))], [(0, 1, 2), (0, 2, 3)], W, 20))

    def whole(self, mat, c, w, h, W, ex=(0, 1, 0), ey=(0, 0, 1)):
        """a whole picture (moon, glass), half as wide as w and half as high as h"""
        q = [add(add(c, ex, x * w), ey, y * h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.put(mat, F.part(q, [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], W, 20))

    def band(self, line, wide, W, side, n='comet', flip=False, times=1):
        """a strip of the sheet along a line; it begins (flip: ends) with its bright end; times: it is laid down so often"""
        for t in range(times):
            m = (len(line) - 1) // times
            rows, uvs = [], []
            for i in range(m + 1):
                j = t * m + i
                f = j / float(len(line) - 1)
                s, w, g = side(f) if callable(side) else side, wide(f) if callable(wide) else wide, i / float(m)
                g = 1 - g if flip else g
                rows.append([add(line[j], s, w), add(line[j], s, -w)])
                uvs.append([cell(n, g, 0), cell(n, g, 1)])
            self.put('sheet', VK.loft(rows, uvs, W, 80))

    def runeband(self, c, r, high, W, ex=(1, 0, 0), ey=(0, 1, 0), ez=UP, times=2, n=32):
        """signs that run around something"""
        for t in range(times):
            rows, uvs = [], []
            for i in range(n // times + 1):
                f = i / float(n // times)
                a = 2 * math.pi * (t + f) / times
                p = add(add(c, ex, r * math.cos(a)), ey, r * math.sin(a))
                rows.append([add(p, ez, high), add(p, ez, -high)])
                uvs.append([cell('band', f, 0), cell('band', f, 1)])
            self.put('sheet', VK.loft(rows, uvs, W, 80))

    def links(self, line, wide, W, up, closed=False):
        """a chain along a line of points: two strips crossed, the picture of one half a link behind the other. up(point): the way up there"""
        n = len(line)
        m, run = n if closed else n - 1, [0.0]
        for i in range(m):
            run.append(run[-1] + VK.dist(line[i], line[(i + 1) % n]))
        tiles = max(1, round(run[-1] / (4.4 * wide)))
        for s in (0, 1):
            rows, uvs = [], []
            for i in range(m + 1):
                p = line[i % n]
                a, b = line[(i - 1) % n if closed or i else 0], line[(i + 1) % n if closed or i < n - 1 else n - 1]
                d = KB.unit(VK.sub(b, a))
                side = KB.unit(KB.cross(d, up(p)))
                w = side if s else KB.cross(side, d)
                f = run[i] / run[-1] * tiles + .5 * s
                rows.append([add(p, w, wide), add(p, w, -wide)])
                uvs.append([(f, .02), (f, .98)])
            self.put('chain', VK.loft(rows, uvs, W, 80))

    def beam(self, c, prof, W, n=16, times=3):
        """a pillar of light, bright at its foot: rows of (radius, height, share of the picture)"""
        q = n // times
        for t in range(times):
            rows, uvs = [], []
            for i in range(q + 1):
                a = 360.0 * (t + i / float(q)) / times
                rows.append([add(c, polar(r, a, h)) for r, h, _ in prof])
                uvs.append([cell('comet', v, i / float(q)) for _, _, v in prof])
            self.put('sheet', VK.loft(rows, uvs, W, 80))

    def hem(self, r, z, wide, W, n=12, c=(0, 0, 0)):
        """the bright hem of a wave on the ground"""
        for j in range(4):
            self.band([add(add(c, polar(r, 90 * j + 90.0 * f / n)), UP, z) for f in range(n + 1)], wide, W, lambda f, j=j: polar(1, 90 * j + 90 * f))

    def rod(self, pts, r, W, sides=5, mat='gilt', n=12):
        """a bent rod of gold; r(share of its length): how thick"""
        top, high, _ = HF.E.sheet().rows['gold']
        line = VK.Line(pts, 40)
        rows, uvs = [], []
        for i in range(n + 1):
            f = i / float(n)
            fr, q = line.frame(f, (1, 0, 0)), r(f)
            rows.append([VK.spot(fr, q * math.cos(2 * math.pi * j / sides), q * math.sin(2 * math.pi * j / sides)) for j in range(sides + 1)])
            uvs.append([(line.length * f / 90.0, (top + 3 + (high - 6) * abs(2.0 * j / sides - 1)) / 1024.0) for j in range(sides + 1)])
        self.put(mat, VK.outward(VK.loft(rows, uvs, W, 60)))

    def frame(self, path, prof, W, tiles=3):
        """a closed frame of gold: prof [(outwards, across)] swept along a ring of points"""
        top, high, _ = HF.E.sheet().rows['gold']
        self.put('gilt', F.sweep(path, lambda f: prof, lambda f, q: (tiles * f, (top + 2 + (high - 4) * abs(2 * q - 1)) / 1024.0), W, closed=True))

    def bead(self, c, r, W):
        """a cut stone"""
        top, high, _ = HF.E.sheet().rows['crystal']
        rows, uvs = [], []
        for i in range(5):
            z, q = -r * 1.3 + 2.6 * r * i / 4.0, r * math.sin(math.pi * i / 4.0) + .05
            rows.append([add(add(c, polar(q, 60 * j)), UP, z) for j in range(7)])
            uvs.append([(j / 6.0, (top + 3 + (high - 6) * i / 4.0) / 1024.0) for j in range(7)])
        self.put('trim', VK.outward(VK.loft(rows, uvs, W, 30)))

    def phoenix(self, name, c, size, on, ms, tint, way=90.0):
        """a phoenix of light, its head to the angle `way`; the wings beat"""
        i, head, side = self.life.loop(ms), polar(1, way), polar(1, way - 90)
        with self.veil(rest=1.0, tint=tint):
            for s in (-1, 1):
                beat = KB.track(b'KGRT', [(int(ms * j / 8.0), KB.turned(head, -s * (6 + 30 * math.sin(2 * math.pi * j / 8.0)))) for j in range(9)], 1, i)
                w = self.limb('%sWing%d' % (name, (s + 1) // 2), beat, at=c, on=on)
                half = ((0, -1), (1, -1), (1, 1), (0, 1))
                self.put('sheet', F.part([add(add(c, side, x * size * s), head, y * size) for x, y in half], [cell('phoenix', .5 + .5 * x * s, .5 - .5 * y) for x, y in half],
                                         [(0, 1, 2), (0, 2, 3)], {w: 1.0}, 20))

    # ---- how things come and go
    def grown(self, name, t0, s0, birth_ms, turn=None, on=0, c=(0, 0, 0), end=1.25, flat_=True):
        """a limb that opens from the size s0 at the share t0 of its birth; turn: (ms of a round, way)"""
        z = lambda s: (s, s, 1.0) if flat_ else s
        a = self.limb(name, self.life.size([(0, z(s0)), (t0, z(s0)), (min(1, t0 + 120.0 / birth_ms), z(1.06)), (min(1, t0 + 220.0 / birth_ms), z(1.0))],
                                           [(0, z(1.0)), (1, z(end))]), at=c, on=on)
        return self.limb(name + 'Turn', self.life.turning(*turn), at=c, on=a) if turn else a

    def flare(self, name, c, r, hue, t0, dur, B, star=0, seq='birth', on=0, near=0):
        """light that flares up once, t0 ms after the start of its sequence (B ms long), and is gone after dur ms. near: so much nearer to the eye"""
        t = lambda ms: min(1.0, ms / float(B))
        key = [(0, .01), (t(t0), .01), (t(t0 + dur * .18), 1.0), (t(t0 + dur * .6), .8), (t(t0 + dur), .01)]
        once = {'birth': dict(birth=key), 'death': dict(birth=[(0, .01)], death=key)}.get(seq) or dict(birth=[(0, .01)], death=[(0, .01)], extra={seq: key})
        s = self.limb(name, self.life.size(rest=.01, **once), at=c, face=True, on=on)
        self.glare(add(c, (near, 0, 0)), r, s, hue)
        if star:
            self.pic('spark', add(c, (near + 4, 0, 0)), star, star, {s: 1.0})
        return s


def up_down(t0, a=1.0, w=.10, first=None):
    """keys for Lux.veil: from the share t0 of the birth on up to a (over `first` when it is said), gone at the end of the death"""
    return [(0, 0.0), (t0, 0.0), (min(1, t0 + w), first or a)] + ([(1, a)] if first else []), [(0, a), (.45, a * .7), (1, 0.0)], a


def falling(name, picture, colours, c, wide, rate, life, size, on=None, speed=14.0, fall=16.0, **kw):
    """feathers or petals that tumble down"""
    return dict(dict(name=name, picture=picture, at=c, wide=wide, rate=rate, speed=speed, life=life, size=size, cone=70.0, fall=fall, vary=.5, colours=colours, alpha=(0, 235, 0),
                     rows=2, cols=2, on=on or {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}), **kw)


def tail(name, at, wide, colour, life=.5, **kw):
    """a smooth band of light behind whatever moves the effect"""
    return dict(dict(name=name, at=at, wide=wide, colour=colour, life=life), **kw)


def upright(p, high, a, lean=0.0):
    """a flat long part (along x) set up: its length up, its broad side to the angle a, leaning outwards"""
    r = KB.rot3(KB.quat_rot(KB.turned((0, 0, 1), a)), KB.rot3(KB.quat_rot(KB.turned((0, 1, 0), lean)), ((0, 0, 1), (0, 1, 0), (-1, 0, 0))))
    return HB._fit(p, high, r)


def held(p, bone, off=(0, 0, 0)):
    """the part, moved, on one limb"""
    p.P = [add(q, off) for q in p.P]
    p.W = [{bone: 1.0}] * len(p.P)
    return p


# --------------------------------------------------------------------------- the pictures
def _white(l):
    return (int(255 * max(0.0, min(1.0, l))),) * 3 + (255,)


def chain_picture():
    """two links of a chain, one seen from its broad side, one from its edge; the rest is clear"""
    def f(u, v):
        x, y, best = u * 4, (v - .5) * 2.0, None                # links at x = 1 (broad) and x = 3 (edge)
        for cx, broad in ((1.0, 1), (3.0, 0), (-1.0, 0), (5.0, 1)):
            X0 = x - cx
            if broad:
                d = math.hypot(max(0.0, abs(X0) - .62), y)
                a, hi = abs(d - .60) / .235, y * .5 + (d - .60) * 1.7
            else:
                a, hi = math.hypot(max(0.0, abs(X0) - 1.02) / .22, y / .25), y * 2.2
            if a < 1 and (best is None or not broad):
                best = (a, -hi)
        if best is None:
            return 0, 0, 0, 0
        a, hi = best
        l = .60 + .55 * max(-1.0, min(1.0, hi)) * .8 + .45 * math.exp(-(a / .32) ** 2)
        l *= .35 + .65 * X._s(1.0, .72, a)
        return int(255 * min(1, l * .86)), int(255 * min(1, l * .93)), int(255 * min(1, l * 1.10)), 255
    return HF._paint(128, 64, f)


def _phoenix_cell(n):
    """a phoenix seen from above, its head up"""
    def f(u, v):
        x, y, l = abs(u * 2 - 1), 1 - 2 * v, 0.0
        body, head = max(0.0, 1 - math.hypot(x / .11, (y - .12) / .46)) ** .6, max(0.0, 1 - math.hypot(x / .075, (y - .60) / .12)) ** .5
        for i in range(9):                                      # feathers of the wing
            a, L = math.radians(8 + i * 11.5), .98 - .045 * abs(i - 3)
            ca, sa, X0, Y0 = math.cos(a), math.sin(a), x - .05, y - .30 + .02 * i
            t = X0 * ca - Y0 * sa * .95
            w = .058 * max(0.0, 1 - (t / L)) ** .5 * X._s(0, .15, t)
            if w > 0 and t < L:
                l = max(l, max(0.0, 1 - abs(X0 * sa * .95 + Y0 * ca + .16 * (t / L) ** 2 - .10 * (t / L)) / w) ** .7 * (1.05 - .55 * t / L))
        for i in range(-2, 3):                                  # the tail
            t, L = -(y + .22), .74 - .08 * abs(i)
            q = abs((u * 2 - 1) - .62 * t * math.sin(math.radians(i * 9.0)) * 2.2 - .05 * math.sin(6 * t + i))
            if 0 < t < L:
                l = max(l, max(0.0, 1 - q / (.040 + .030 * t)) * (1.0 - .8 * t / L))
        return _white(max(l * (.8 + .35 * n(u, v)), body, head))
    return f


def _feather_cell(u, v):
    x, y = (u - .5) * 2, v
    m, w = .10 * math.sin(3.0 * y), .42 * math.sin(math.pi * min(1.0, y * .98 + .02)) ** .62 * (1 - .25 * y)
    d, barb = abs(x - m) / max(w, 1e-3), .72 + .28 * math.sin((y * 17 - abs(x - m) * 7) * 2 * math.pi)
    quill = math.exp(-((x - m) / .035) ** 2) * X._s(1.0, .9, y)
    return _white(max(X._s(1.0, .80, d) * barb * .82 * X._s(0, .05, y) * X._s(.97, .88, y), quill))


def _petal_cell(u, v):
    d = abs((u - .5) * 2) / max(.62 * math.sin(math.pi * min(1.0, v ** .8)) ** .8, 1e-3)
    return _white(X._s(1.02, .85, d) * (.45 + .5 * d ** 3 + .25 * (1 - v)))


def _crescent_cell(u, v):
    x, y = u * 2 - 1, 1 - v * 2
    a, b = math.hypot(x, y) / .74, math.hypot(x - .30, y - .10) / .62
    return _white(X._s(1.0, .95, a) * X._s(.97, 1.04, b) * (.72 + .28 * a) + .38 * max(0.0, 1 - math.hypot(x, y)) ** 1.2)


def _spark_cell(u, v):
    x, y = abs(u * 2 - 1), abs(v * 2 - 1)
    r, ray = math.hypot(x, y), lambda a, b: max(0.0, 1 - a) ** 2.2 * math.exp(-(b / (.012 + .05 * (1 - a) ** 2)) ** 2)
    return _white((1.3 * math.exp(-(r / .10) ** 2) + ray(x, y) + ray(y, x) + .35 * max(0.0, 1 - r) ** 2.5) * X._s(1.0, .9, max(x, y)))


def _comet_cell():
    """bright at its head (left), torn into threads"""
    a, c = X._noise(3, 26, 81), X._noise(9, 14, 5)

    def f(u, v):
        e = 1 - abs(v * 2 - 1)
        l = .22 * X._s(0, .5, e) + 1.05 * a(u * .5, v) ** 2.2 * X._s(0, .35, e) + .9 * math.exp(-((v - .5) / .07) ** 2) * (1 - u) ** .8
        return _white((1 - u) ** 1.25 * l * (.75 + .5 * c(u, v)) * X._s(0, .03, u))
    return f


def _band_cell():
    """signs between two hems, 256 x 64"""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    b = Image.new('L', (1024, 256), 0)
    d, rnd = ImageDraw.Draw(b), random.Random(12)
    for y, w in ((14, 9), (34, 4), (221, 4), (242, 9)):
        d.line([(0, y), (1024, y)], fill=255, width=w)
    for i in range(12):
        x = 1024 / 12.0 * (i + .5)
        d.line([(x, 62), (x, 194)], fill=255, width=11)
        for y in rnd.sample((70, 100, 136, 168), rnd.choice((2, 3))):
            d.line([(x, y), (x + rnd.choice((-1, 1)) * 26, y + rnd.choice((-22, 6, 28)))], fill=255, width=10)
        d.ellipse([x + 35, 121, x + 49, 135], fill=255)
    b = b.resize((256, 64), Image.LANCZOS)
    return ImageChops.add(b, b.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * .75)))


def sheet():
    """the sheet of lights: white on black"""
    from PIL import Image
    im = Image.new('L', (256, 256), 0)
    fine = {'phoenix': (256, 256, _phoenix_cell(X._noise(7, 7, 3))), 'feather': (128, 128, _feather_cell), 'petal': (128, 128, _petal_cell), 'crescent': (128, 128, _crescent_cell),
            'spark': (128, 128, _spark_cell), 'comet': (512, 128, _comet_cell())}
    for n, (w, h, f) in fine.items():
        x, y, cw, ch = CELL[n]
        im.paste(HF._paint(w, h, f).convert('L').resize((cw, ch), Image.LANCZOS), (x, y))
    im.paste(_band_cell(), CELL['band'][:2])
    return Image.merge('RGBA', (im, im, im, Image.new('L', im.size, 255)))


def moon_picture():
    n1, n2, rnd = X._noise(4, 4, 6), X._noise(13, 13, 9), random.Random(5)
    spots = [(rnd.uniform(-.75, .75), rnd.uniform(-.75, .75), rnd.choice((.05, .07, .10, .15))) for _ in range(26)]

    def f(u, v):
        x, y = u * 2 - 1, 1 - v * 2
        r = math.hypot(x, y)
        q = math.sqrt(max(0.0, 1 - min(1.0, r) ** 2))
        a, b = (.5 + x * (.62 - .12 * q)) % 1, (.5 + y * (.62 - .12 * q)) % 1
        sea, crater = X._s(.44, .66, n1(a, b) * .7 + n2(a, b) * .3), 1.0
        for cx, cy, R in spots:
            d = math.hypot(x - cx, y - cy) / R
            crater += .13 * math.exp(-((d - 1) / .22) ** 2) - .10 * X._s(1.0, .7, d)
        l = (.97 - .26 * sea - .10 * (n2(a, b) - .5)) * crater * (.78 + .22 * q)
        return int(255 * min(1, l * .93)), int(255 * min(1, l * .97)), int(255 * min(1, l * 1.06)), int(255 * X._s(1.0, .965, r))
    return HF._paint(128, 128, f)


def glass_picture():
    """the glass of the queen's mirrors: silver violet, streaks of light"""
    n = X._noise(4, 6, 31)

    def f(u, v):
        d = (u + v * .55) % 1.0
        s = math.exp(-((d - .34) / .055) ** 2) + .6 * math.exp(-((d - .47) / .02) ** 2) + .35 * math.exp(-((d - .85) / .09) ** 2)
        l = .30 + .28 * n(u, v) + .25 * (1 - v) + .62 * s
        return int(255 * min(1, .62 * l + .42 * s)), int(255 * min(1, .55 * l + .40 * s)), int(255 * min(1, .95 * l + .35 * s)), int(255 * min(1.0, .58 + .4 * s))
    return HF._paint(128, 128, f)


def night_picture():
    """a night full of stars, soft at its edges: a stretch of the way of the patrol, seen across"""
    n, rnd = X._noise(6, 3, 23), random.Random(8)
    stars = [(rnd.uniform(.03, .97), rnd.uniform(.08, .92), rnd.choice((.5, .6, .7, 1.0)), rnd.choice((.5, .8, 1.3))) for _ in range(120)]
    px = {}
    for x, y, l, r in stars:
        for i in range(-3, 4):
            for j in range(-3, 4):
                a, b = int(x * 256) + i, int(y * 128) + j
                d = math.hypot(i * .75, j) / r                  # (a point of the picture is longer than it is wide)
                px[a, b] = max(px.get((a, b), 0.0), l * math.exp(-d * d))

    def f(u, v):
        e = X._s(0, .16, min(u, 1 - u)) * X._s(0, .30, min(v, 1 - v) + .05 * (n(u, v) - .5))
        c, s = n(u, v), px.get((int(u * 256), int(v * 128)), 0.0)
        return int(min(255, 10 + 26 * c + 225 * s)), int(min(255, 14 + 34 * c + 230 * s)), int(min(255, 52 + 70 * c + 200 * s)), int(255 * e * min(1.0, .62 + .5 * s))
    return HF._paint(256, 128, f)


def tumbling(lights, name, size, turns):
    """a cell of the sheet in four positions: what falls tumbles"""
    from PIL import Image
    x, y, w, h = CELL[name]
    c = lights.convert('L').crop((x, y, x + w, y + h))
    im = Image.new('L', (2 * size, 2 * size), 0)
    for i, a in enumerate(turns):
        q = c.resize((256, 200 if i % 2 else 256), Image.LANCZOS)
        b = Image.new('L', (256, 256), 0)
        b.paste(q, (0, (256 - q.height) // 2))
        im.paste(b.rotate(a, Image.BICUBIC).resize((size - 2, size - 2), Image.LANCZOS), (i % 2 * size + 1, i // 2 * size + 1))
    return Image.merge('RGBA', (im, im, im, Image.new('L', im.size, 255)))


def tail_picture():
    """the light of a tail: bright where it is young (left), soft at both edges, a fine bright thread"""
    n = X._noise(5, 9, 17)

    def f(u, v):
        e = 1 - abs(v * 2 - 1)
        return _white((1 - u) ** 1.1 * (.34 * X._s(0, .9, e) + .26 * n(u, v) * X._s(.05, .6, e) + .85 * math.exp(-((v - .5) / .085) ** 2) + .35 * math.exp(-((v - .24) / .035) ** 2)
                                       + .35 * math.exp(-((v - .76) / .035) ** 2)) * X._s(0, .02, u))
    return HF._paint(128, 32, f)


def rim_picture():
    """a bright edge for things made of light: laid on by the way a surface turns from the eye"""
    def f(u, v):
        r = math.hypot(u * 2 - 1, v * 2 - 1)
        return _white(X._s(.42, 1.0, r) ** 1.7 * .95 + .30 * math.exp(-(math.hypot(u - .34, v - .30) / .10) ** 2))
    return HF._paint(64, 64, f)


def painted():
    """{path: RGBA picture}"""
    import hb_seals as S
    lights = sheet()
    out = {IMP + SEALS[k] + '.blp': S.quarter(WHOSE[k]) for k in SEALS}
    out.update({SHEET: lights, MOON: moon_picture(), GLASS: glass_picture(), CHAIN: chain_picture(), TAIL: tail_picture(), NIGHT: night_picture(), EDGE: rim_picture(),
                FEATHER: tumbling(lights, 'feather', 64, (-40, 15, 60, 115)), PETAL: tumbling(lights, 'petal', 32, (-30, 40, 100, 160))})
    return out


def pictures():
    """{path: BLP}"""
    import vd_assets as VA
    return {p: VA.blp_encode(im) for p, im in painted().items()}
