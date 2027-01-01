"""The effects of the Naga race: the flood, waves, geysers, spouts, spines and what they shoot.

Pictures of their own: NagaFoam (foam, spray, the face of a wave, with an alpha channel), NagaJet (water that rushes along,
tiles), NagaBubble (the film of a bubble, laid on by the way it faces the eye) and the sixteen frames of the flood (light
that dances on still water, soft at its edges so that neighbouring sheets melt into one). Sequences: what is
shown once has a single 'Birth' (the game plays it to its end when the effect is destroyed at once), what stays has Birth,
Stand and Death. effect(key) -> model."""
import math
import random
import struct

import forge as F
import kitbash as KB
import ng_art as A
import ng_halls as NH
import ng_kit as N
import vd_kit as K
from ng_kit import H, HL, UP, Line, add, at, circle, inner, mix, place, polar, shape, sub

FOAM, FLOOD, FRAMES = A.DIR + 'NagaFoam.blp', A.DIR + 'NagaFlood%d.blp', 16
JET, FILM = A.DIR + 'NagaJet.blp', A.DIR + 'NagaBubble.blp'
CELL = {'ripple': (0, 0, 192, 192), 'patch': (192, 0, 192, 192), 'drops': (384, 0, 128, 128), 'puff': (384, 128, 128, 64)}
STRIP = {'crown': (192, 128), 'surge': (320, 96), 'froth': (416, 96)}


# --------------------------------------------------------------------------- the pictures
def _noise(nx, ny, seed, w=None):
    """smooth noise over (u, v), both from 0 to 1, that repeats sideways and up"""
    rnd = random.Random(seed)
    g = [[rnd.random() for _ in range(nx)] for _ in range(ny)]

    def f(u, v):
        x, y = u * nx, v * ny
        i, j = int(math.floor(x)), int(math.floor(y))
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        p, q = g[j % ny], g[(j + 1) % ny]
        return (p[i % nx] * (1 - a) + p[(i + 1) % nx] * a) * (1 - b) + (q[i % nx] * (1 - a) + q[(i + 1) % nx] * a) * b
    return f


def _web(nx, ny, seed, bend=.55):
    """how near (u, v) lies to the web between scattered points: 0 on a thread, growing away from it; the threads are
    bent as those of foam are"""
    rnd = random.Random(seed)
    P = {(i, j): (.5 + .74 * (rnd.random() - .5), .5 + .74 * (rnd.random() - .5)) for j in range(ny) for i in range(nx)}
    a, b = _noise(max(2, nx * 2 // 3), max(2, ny * 2 // 3), seed + 500), _noise(max(2, nx * 2 // 3), max(2, ny * 2 // 3), seed + 600)
    c, d = _noise(nx * 2, ny * 2, seed + 700), _noise(nx * 2, ny * 2, seed + 800)

    def f(u, v):
        x = u * nx + bend * (2 * a(u, v) - 1) + .4 * bend * (2 * c(u, v) - 1)
        y = v * ny + bend * (2 * b(u, v) - 1) + .4 * bend * (2 * d(u, v) - 1)
        i, j = int(math.floor(x)), int(math.floor(y))
        d1 = d2 = 9.0
        for m in (j - 1, j, j + 1):
            for n in (i - 1, i, i + 1):
                p = P[(n % nx, m % ny)]
                e = (n + p[0] - x) ** 2 + (m + p[1] - y) ** 2
                if e < d1:
                    d1, d2 = e, d1
                elif e < d2:
                    d2 = e
        return math.sqrt(d2) - math.sqrt(d1)
    return f


def _light(u, v, t, turns=(1, -1, 1, -1, 2)):
    """the light that dances on the ground under still water, at (u, v) and the moment t of its round (0..1): lines that
    flow into one another; repeats in all three"""
    px, py = 2 * math.pi * u - 250.0, 2 * math.pi * v - 250.0
    x, y, c = px, py, 1.0
    for n, k in enumerate(turns):
        w = 2 * math.pi * (k * t) + 23.0 * (1 - 3.5 / (n + 1))
        x, y = px + math.cos(w - x) + math.sin(w + y), py + math.sin(w - y) + math.cos(w + x)
        a, b = math.sin(x + w) / .005, math.cos(y + w) / .005
        a, b = a if abs(a) > 1e-6 else 1e-6, b if abs(b) > 1e-6 else 1e-6
        c += 1.0 / math.hypot(px / a, py / b)
    c = 1.17 - (c / len(turns)) ** 1.4
    return min(1.0, abs(c) ** 8)


def _s(a, b, x):
    x = (x - a) / (b - a)
    x = 0.0 if x < 0 else 1.0 if x > 1 else x
    return x * x * (3 - 2 * x)


def _mixc(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


DEEP_, SEA, LIGHT_, SNOW = (18, 92, 112), (44, 160, 172), (134, 230, 224), (244, 255, 253)


def foam(name):
    """one region of NagaFoam: a list of rows of (r, g, b, a)"""
    if name in CELL:
        _, _, w, h = CELL[name]
    else:
        w, h = 512, STRIP[name][1]
    out = []
    if name == 'ripple':
        n = _noise(24, 24, 3)
        for y in range(h):
            row = []
            for x in range(w):
                u, v = (x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1
                r, a = math.hypot(u, v), math.atan2(v, u) / (2 * math.pi)
                q = n(a + 1, r) - .5
                t = 0.0
                for c, d, z in ((.90, .055, 1.0), (.68, .045, .62), (.47, .04, .36)):
                    t = max(t, z * math.exp(-((r - c - .03 * q) / d) ** 2) * (.72 + .8 * q))
                t *= 1 - _s(.96, 1.0, r)
                row.append(_mixc(LIGHT_, SNOW, min(1, t)) + (255 * min(1, t),))
            out.append(row)
    elif name == 'patch':
        e, e2, n = _web(9, 9, 5, .9), _web(21, 21, 6, .9), _noise(5, 5, 7)
        for y in range(h):
            row = []
            for x in range(w):
                u, v = (x + .5) / w, (y + .5) / h
                r = math.hypot(u * 2 - 1, v * 2 - 1)
                k = n(u, v)
                t = max(1 - _s(.05 + .20 * k, .24 + .40 * k, e(u, v)), .85 * (1 - _s(.08, .44, e2(u, v))) * _s(.30, .60, k), .12 + .34 * k)
                t *= 1 - _s(.52 + .3 * k, .97, r)
                row.append(_mixc(LIGHT_, SNOW, t) + (225 * t,))
            out.append(row)
    elif name == 'drops':
        rnd = random.Random(9)
        D = [(rnd.uniform(.12, .88), rnd.uniform(.12, .88), rnd.uniform(.025, .085), rnd.uniform(-.7, .7)) for _ in range(17)]
        for y in range(h):
            row = []
            for x in range(w):
                u, v = (x + .5) / w, (y + .5) / h
                t = hi = 0.0
                for cx, cy, r, a in D:
                    dx, dy = u - cx, v - cy
                    p, q = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
                    d = math.hypot(p, q * .62) / r
                    if d < 1.2:
                        t = max(t, 1 - _s(.62, 1.1, d))
                        hi = max(hi, 1 - _s(0, .5, math.hypot(p + r * .25, (q + r * .35) * .8) / r))
                row.append(_mixc((90, 205, 212), SNOW, min(1, hi + .25)) + (245 * t,))
            out.append(row)
    elif name == 'puff':
        n, n2 = _noise(4, 3, 11), _noise(9, 6, 12)
        for y in range(h):
            row = []
            for x in range(w):
                u, v = (x + .5) / w, (y + .5) / h
                r = math.hypot(u * 2 - 1, v * 2 - 1)
                t = (1 - _s(.25, .98, r + .35 * (n(u, v) - .5))) * (.6 + .4 * n2(u, v))
                row.append((226, 250, 250, 220 * t))
            out.append(row)
    elif name == 'crown':                                       # a sheet of water thrown up: jets above, clear below
        edge, fine, streak, wide, torn = _noise(9, 1, 21), _noise(60, 1, 22), _noise(170, 2, 23), _noise(46, 2, 24), _noise(64, 5, 25)
        rnd = random.Random(26)
        J = [((i + rnd.uniform(.1, .9)) / 19.0, rnd.uniform(.12, .40), rnd.uniform(.020, .046), rnd.uniform(-.018, .018)) for i in range(19)]
        D = []
        for a, z, r, l in J:                                    # drops that leave their tips
            for q in range(3):
                D.append((a + l * (1 + .4 * q) + rnd.uniform(-.006, .006), .54 - z - .05 - .065 * q - rnd.uniform(0, .03), rnd.uniform(.0035, .0095) * (1 - .2 * q)))
        base = [.54 + .10 * (edge((x + .5) / w, 0) - .5) for x in range(w)]
        for x in range(w):
            u = (x + .5) / w
            for a, z, r, l in J:
                for o in (-1, 0, 1):
                    d = abs(u + o - a - l * .6) / r
                    if d < 1:
                        base[x] = min(base[x], .54 - z * (1 - d) ** 1.7)
        for y in range(h):
            v = (y + .5) / h
            near = [d for d in D if abs(d[1] - v) < .06]
            row = []
            for x in range(w):
                u = (x + .5) / w
                top = base[x] + .05 * (fine(u, 0) - .5)
                s = .55 * streak(u, v * .30) + .45 * wide(u + .012 * math.sin(5 * v), v * .5)
                body = _s(top, top + .07, v)
                rim = body * (1 - _s(top + .02, top + .20, v))
                gap = _s(.60, .78, torn(u, v)) * (1 - rim) * _s(.98, .66, v)
                t = body * (.55 + .5 * s) * (1 - .7 * gap) + .6 * rim
                w_ = min(1.0, .95 * rim + .85 * _s(.52, .80, s))
                for a, b, r in near:
                    d = math.hypot(((u - a + .5) % 1.0 - .5) * 4.0, (v - b) * .8) / (r * 4.0)
                    if d < 1:
                        t, w_ = max(t, 1 - _s(.5, 1, d)), .95
                t *= 1 - .6 * _s(.74, 1.0, v)
                row.append(_mixc(_mixc(SEA, LIGHT_, s), SNOW, w_) + (250 * min(1.0, t),))
            out.append(row)
    elif name == 'surge':                                       # the face of a wave from its crest (top) to its foot
        streak, wide, lace, big = _noise(120, 4, 31), _noise(34, 3, 32), _web(26, 5, 33, 1.1), _noise(12, 2, 34)
        for y in range(h):
            v = (y + .5) / h
            row = []
            for x in range(w):
                u = (x + .5) / w
                s = .5 * streak(u + .02 * math.sin(6 * v), v * .5) + .5 * wide(u, v * .7)
                c = _mixc(_mixc((96, 214, 206), SEA, _s(0, .38, v)), DEEP_, _s(.35, 1.0, v) * .85)
                c = _mixc(c, LIGHT_, .55 * _s(.50, .82, s))
                m = big(u, v)
                f_ = (1 - _s(.02 + .10 * m, .06 + .26 * m, lace(u + .03 * v, v ** 1.4))) * (.12 + .88 * _s(.42, .78, m)) * (1 - .6 * _s(.10, .95, v))
                f_ = max(f_, 1 - _s(.02, .24, v + .16 * (s - .5)))
                row.append(_mixc(c, SNOW, min(1, f_)) + (255 * min(1, .86 + .14 * f_) * (1 - _s(.70, 1.0, v)),))
            out.append(row)
    else:                                                       # froth: a band of foam, lace on both sides
        lace, fine, big, edge = _web(34, 6, 41, .9), _web(76, 14, 42, .9), _noise(26, 3, 43), _noise(18, 2, 44)
        for y in range(h):
            v = (y + .5) / h
            row = []
            for x in range(w):
                u = (x + .5) / w
                m = 1 - abs(2 * v - 1)
                m = _s(.10, .72, m + .42 * (edge(u, v) - .5))
                k = big(u, v)
                t = max(1 - _s(.03 + .12 * k, .12 + .34 * k, lace(u, v)), .75 * (1 - _s(.03, .28, fine(u, v))) * _s(.25, .6, k), .9 * _s(.56, .8, k))
                t = min(1.0, t * m * 1.1 + .55 * m * m * m)
                row.append(_mixc(LIGHT_, SNOW, t) + (250 * t * _s(0, .10, min(v, 1 - v)),))
            out.append(row)
    return b''.join(bytes(max(0, min(255, int(c + .5))) for p in r for c in p) for r in out), (w, h)


def jet():
    """water that rushes upwards (tiles both ways)"""
    w, h = 256, 256
    long_, fine, warp, foam_, holes = _noise(26, 2, 61), _noise(70, 5, 62), _noise(5, 3, 63), _noise(14, 9, 64), _web(11, 5, 65, 1.0)
    out = bytearray()
    for y in range(h):
        v = (y + .5) / h
        for x in range(w):
            u = (x + .5) / w
            q = u + .05 * (warp(u, v) - .5)
            s = .58 * long_(q, v) + .42 * fine(q, v)
            f = max(_s(.56, .74, s), (1 - _s(.06, .30, holes(u, v))) * _s(.40, .70, foam_(u, v)))
            c = _mixc(_mixc((22, 116, 138), (112, 222, 220), _s(.25, .62, s)), SNOW, f)
            out += bytes((int(c[0]), int(c[1]), int(c[2]), int(255 * min(1.0, .34 + .42 * _s(.3, .6, s) + .5 * f))))
    return bytes(out), (w, h)


def film():
    """the skin of a bubble seen from its middle (clear) to its rim (bright), laid on by the way each point faces the eye"""
    n, lace = 128, _noise(7, 7, 71)
    out = bytearray()
    for y in range(n):
        for x in range(n):
            u, v = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
            r = min(1.0, math.hypot(u, v))
            t = .05 + .16 * lace((x + .5) / n, (y + .5) / n) * r + .9 * _s(.62, 1.0, r) ** 1.6
            glint = max(0.0, 1 - math.hypot((u + .38) / .20, (v + .46) / .12)) + .6 * max(0.0, 1 - math.hypot((u - .45) / .10, (v - .50) / .07))
            a = 3.2 * math.atan2(v, u) + 5 * r
            hue = (.30 + .16 * math.sin(a), .80 + .10 * math.sin(a + 2.1), .92 + .08 * math.sin(a + 4.2))
            out += bytes(int(min(255, 255 * (t * h_ + glint))) for h_ in hue) + b'\xff'
    return bytes(out), (n, n)


def flood(i):
    """frame i of the flood: 576 units of still water, light on its waves, gone at the edges; sheets lie 384 units apart
    and their alpha adds up to the same everywhere"""
    t = i / float(FRAMES)
    tone, calm = _noise(5, 5, 53), _noise(3, 3, 54)
    n = 256
    side = [max(0.0, min(1.0, (288 - abs((x + .5) / n * 576 - 288)) / 192.0)) for x in range(n)]
    out = bytearray()
    for y in range(n):
        for x in range(n):
            a = side[x] * side[y]
            if a <= .002:
                out += bytes((40, 150, 165, 0))
                continue
            u, v = (x + .5) / n, (y + .5) / n
            k = tone(u, v)
            c = min(1.0, (.85 * _light(u * 1.5, v * 1.5, t) + .55 * _light(u * 2.4 + .37, v * 2.4 + .11, -t, (1, 1, -1, 2, -1))) * (.70 + .62 * calm(u, v)))
            r, g, b = _mixc(_mixc((12, 84, 112), (26, 126, 146), k), (206, 255, 248), c)
            out += bytes((int(r), int(g), int(b), int(255 * a * (.60 + .38 * c))))
    return bytes(out), (n, n)


def pictures(pool=None):
    """{path: RGBA picture}; pool: draws them side by side"""
    from PIL import Image
    names = sorted(CELL) + sorted(STRIP)
    run = pool.map if pool else map
    made, frames = run(foam, names), run(flood, range(FRAMES))
    rest = [jet(), film()]
    page = Image.new('RGBA', (512, 512), (220, 250, 250, 0))
    for n, (b, s) in zip(names, made):
        page.paste(Image.frombytes('RGBA', s, b), CELL[n][:2] if n in CELL else (0, STRIP[n][0]))
    eye = oldeye_picture()
    out = {OLDEYE: Image.frombytes('RGBA', eye[1], eye[0]), FOAM: page, JET: Image.frombytes('RGBA', rest[0][1], rest[0][0]), FILM: Image.frombytes('RGBA', rest[1][1], rest[1][0])}
    for i, (b, s) in enumerate(frames):
        out[FLOOD % i] = Image.frombytes('RGBA', s, b)
    return out


def uv(name, u, v):
    if name in CELL:
        x, y, w, h = CELL[name]
        return (x + 1 + u * (w - 2)) / 512.0, (y + 1 + v * (h - 2)) / 512.0
    y, h = STRIP[name]
    return u, (y + 1.5 + v * (h - 3)) / 512.0


# --------------------------------------------------------------------------- a model that is no building
def seqs(birth, stand=None, death=None):
    out = [('Birth', birth, False)]
    if stand:
        out.append(('Stand', stand, True))
    if death:
        out.append(('Death', death, False))
    return out


def blank(name, times, spots=None, sounds=(), motes=()):
    """like vd_kit.blank, for effects: sounds [(event, sequence, ms after its start)]; a mote's `on`: {sequence: [(share of
    it, how many of its particles)]}, elsewhere it is still ('Stand' runs if nothing is said)"""
    import mdxdown as M
    zero = struct.pack('<7f', 0, 0, 0, 0, 0, 0, 0)
    begin = {n: (a, e) for n, a, e, _ in times}
    s = b''.join(n.encode('latin1').ljust(80, b'\0') + struct.pack('<IIfIfI', a, e, 0.0, 0 if loops else 1, 0.0, 0) + zero for n, a, e, loops in times)
    piv = [(0.0, 0.0, 0.0)]
    bone = K._node('Root', 0, -1, 0x100) + struct.pack('<ii', -1, -1)
    atch = b''
    for j, (n, p) in enumerate((spots or {}).items()):
        q = K._node(n, len(piv), 0, 0x800) + bytes(260) + struct.pack('<I', j)
        atch += struct.pack('<I', len(q) + 4) + q
        piv.append(tuple(float(c) for c in p))
    pre = b''
    texs = [m['picture'] for m in motes]
    texs = sorted(set(texs), key=texs.index)
    for m in motes:
        keys = []
        on = m.get('on', {'Stand': [(0, 1.0)]})
        for n, a, e, _ in times:
            for f, v in on.get(n) or [(0, 0.0)]:
                keys.append((int(a + (e - a) * f), v * m['rate']))
        rate = b'KP2E' + struct.pack('<IIi', len(keys), 0, -1) + b''.join(struct.pack('<if', t, v) for t, v in keys)
        w, c, r = m.get('wide', 40.0), m['colours'], m.get('rows', 1) * m.get('cols', 1)
        body = K._node(m['name'], len(piv), 0, 0x1000 | m.get('flags', 0x8000))
        body += struct.pack('<8f', m['speed'], m.get('vary', .3), m.get('cone', 20.0), m.get('fall', 0.0), m['life'], 0.0, w, m.get('long', w))
        body += struct.pack('<4I', m.get('filter', 1), m.get('rows', 1), m.get('cols', 1), m.get('tail', 0)) + struct.pack('<2f', m.get('length', 1.0), m.get('mid', .4))
        body += struct.pack('<9f', *[x for q in c for x in q]) + bytes(m.get('alpha', (0, 255, 0))) + struct.pack('<3f', *m['size'])
        body += struct.pack('<12I', 0, r // 2 if r > 1 else 0, 1, r // 2 if r > 1 else 0, max(0, r - 1), 1, 0, 0, 1, 0, 0, 1)
        body += struct.pack('<iIiI', texs.index(m['picture']), 0, 0, 0) + rate
        pre += struct.pack('<I', len(body) + 4) + body
        piv.append(tuple(float(x) for x in m['at']))
    ev = b''
    for n, q, ms in sounds:
        ev += K._node(n, len(piv), 0, 0x400) + b'KEVT' + struct.pack('<IiI', 1, -1, begin[q][0] + ms)
        piv.append((0.0, 0.0, 0.0))
    modl = name.encode('latin1').ljust(80, b'\0') + bytes(260) + zero + struct.pack('<I', 150)
    ch = [(b'VERS', struct.pack('<I', 800)), (b'MODL', modl), (b'SEQS', s), (b'MTLS', b''),
          (b'TEXS', b''.join(struct.pack('<I', 0) + t.encode('latin1').ljust(260, b'\0') + struct.pack('<I', 0) for t in texs)),
          (b'GEOS', b''), (b'BONE', bone)] + ([(b'ATCH', atch)] if atch else []) + [(b'PIVT', b''.join(struct.pack('<3f', *p) for p in piv))]
    ch += ([(b'PRE2', pre)] if pre else []) + ([(b'EVTS', ev)] if ev else [])
    return b'MDLX' + b''.join(M._chunk(t, b) for t, b in ch)


class Fx(N.Kit):
    """an effect in the making; `with k.veil(...)`: what is put meanwhile fades like that"""

    def __init__(self, name, times, spots=None, sounds=(), motes=()):
        self.seqs = K.spread(times)
        self.b = K.Body(blank(name, self.seqs, spots, sounds, motes))
        self.life = K.Life(self.b, self.seqs)
        self.parts, self.turn, self.fades, self.now = {}, 0.0, [], None

    def put(self, mat, *gs):
        for g in gs:
            self.parts.setdefault((mat, self.now), []).append(g)

    def veil(self, birth=None, death=None, rest=1.0, extra=None, loop=None, tint=None):
        """keys of opacity [(share, 0..1)]; loop: (ms, keys) for ever; tint: a colour that is multiplied in"""
        if loop:
            i = self.life.loop(loop[0])
            tr = KB.track(b'KGAO', [(int(loop[0] * f), (float(v),)) for f, v in loop[1]], 1, i)
        else:
            one = lambda q: q and [(f, (v,)) for f, v in q]
            tr = KB.track(b'KGAO', self.life.keys((rest,), one(birth), one(death), None, {n: one(q) for n, q in (extra or {}).items()}))
        c = tint or (1.0, 1.0, 1.0)
        self.fades.append(struct.pack('<IfI3fi', 28 + len(tr), 1.0, 2 if tint else 0, c[0], c[1], c[2], 1000 + len(self.fades)) + tr)
        return _Veil(self, 999 + len(self.fades))

    def material(self, name):
        b = self.b
        T = lambda p: b.texture(p, 0, 3)
        own = {
            'film': lambda: b.material((2, 0x91, T(FOAM))),
            'face': lambda: b.material((2, 0x90, T(FOAM), b.flow(1, 0, 9000))),
            'spray': lambda: b.material((3, 0x91, T(FOAM))),
            'gush': lambda: b.material((2, 0x91, T(JET), b.flow(0, 1, 700))),
            'swirl': lambda: b.material((2, 0x91, T(JET), b.flow(0, 1, 2600))),
            'still': self.dance,
            'bubble': lambda: b.material((3, 0x83, T(FILM))),
            'skin': lambda: b.material((3, 0x81, T(A.WATER), b.flow(1, 0, 9000), .55), (3, 0x81, T(A.WATER), b.flow(-1, 1, 6500), .40)),
            'frost': lambda: b.material((0, 0x1, T(A.GEM)), (3, 0x1, T(A.GEM), -1, .35)),
        }
        return own[name]() if name in own else N.Kit.material(self, name)

    ORDER = N.Kit.ORDER + ('frost', 'still', 'swirl', 'face', 'film', 'gush', 'skin', 'bubble', 'spray')

    def dance(self, ms=150):
        """still water with the light on it: a picture book of sixteen pages"""
        b = self.b
        tex = [b.texture(FLOOD % i) for i in range(FRAMES)]
        i = self.life.loop(ms * FRAMES)
        layer = struct.pack('<IIIiIf', 2, 0x91, tex[0], -1, 0, 1.0) + b'KMTF' + struct.pack('<IIi', FRAMES, 0, i) + b''.join(struct.pack('<ii', ms * j, t) for j, t in enumerate(tex))
        layer = struct.pack('<I', 4 + len(layer)) + layer
        rec = struct.pack('<II', 0, 0) + b'LAYS' + struct.pack('<I', 1) + layer
        b.mats.append(struct.pack('<I', 4 + len(rec)) + rec)
        return len(b.mats) - 1

    def flat(self, name, c, r, W, mat='film', turn=0.0, long_=1.0):
        """a cell of the foam page flat on the ground"""
        q = []
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            x, y = (u * 2 - 1) * r, (v * 2 - 1) * r * long_
            a = math.radians(turn)
            q.append((c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), c[2]))
        self.put(mat, F.part(q, [uv(name, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 2), (0, 2, 3)], W, 20))

    def sheet(self, c, r, W, mat='still'):
        """a sheet of still water, soft at its edges"""
        self.put(mat, K.flat([add(c, (x * r, y * r, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1), (1, 1), (1, 0), (0, 0)], W, UP))

    def bubble(self, c, r, W, n=16, m=8, half=False, tall=1.0, mat='bubble'):
        """a ball of thin water; its look comes from the way it faces the eye"""
        rows, uvs = [], []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            q = [math.pi * j / m * (.5 if half else 1.0) - (0 if half else math.pi / 2) for j in range(m + 1)]
            rows.append([add(c, (r * math.cos(p) * math.cos(t), r * math.cos(p) * math.sin(t), r * tall * math.sin(p))) for p in q])
            uvs.append([(4.0 * i / n, 2.0 * j / m) for j in range(m + 1)])
        self.put(mat, F.loft(rows, uvs, W, True, 80))

    def comet(self, name, c, r, long_, W, n=12, times=1, mat='film', open_=1.25):
        """water that is torn backwards (against the x axis) from a ball of radius r"""
        rows, uvs = [], []
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            y, z = math.cos(a), math.sin(a)
            rows.append([add(c, (x, y * q, z * q)) for x, q in ((r * .72, r * .62), (r * .15, r * 1.10), (-long_ * .4, r * 1.12), (-long_, r * open_ * .8))])
            uvs.append([uv(name, times * i / float(n), v) for v in (.98, .72, .42, 0.0)])
        self.put(mat, F.loft(rows, uvs, W, True, 80))

    def lathe(self, name, c, prof, W, n=20, times=1, mat='film', a0=0.0, a1=360.0, flip=False, wild=0.0, seed=1):
        """a strip of the foam page around an axis; prof [(radius, height, v)]; wild: how uneven its upper edge is"""
        rnd = random.Random(seed)
        jag = [1 + wild * rnd.uniform(-1, 1) for _ in range(n)]
        jag.append(jag[0])
        rows, uvs = [], []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            rows.append([add(add(c, polar(1, a), r), UP, z * (jag[i] if z > 0 else 1)) for r, z, _ in prof])
            uvs.append([(times * i / float(n), v) if name is None else uv(name, times * i / float(n), v) for _, _, v in prof])
        self.put(mat, F.loft(rows, uvs, W, not flip, 80))

    def finish(self, info=None):
        self.b.ch[b'GEOA'] = b''.join(self.fades)
        assert not {m for m, _ in self.parts} - set(self.ORDER), sorted(self.parts, key=str)
        for m in self.ORDER:
            mat = None
            for key in sorted((q for q in self.parts if q[0] == m), key=lambda q: q[1] or 0):
                mat = self.material(m) if mat is None else mat
                g = KB.join(*self.parts[key])
                g.tag = m
                self.b.add(g, mat, key[1])
        return self.b.finish(info)


class _Veil(object):
    def __init__(self, k, i):
        self.k, self.i = k, i

    def __enter__(self):
        self.old, self.k.now = self.k.now, self.i

    def __exit__(self, *_):
        self.k.now = self.old


# --------------------------------------------------------------------------- particles
FOAM1, DROP, BUBBLE, DUST, STAR, GLOW2 = 'Textures\\White_64_Foam1.blp', 'Textures\\WaterBlobs1.blp', 'Textures\\Bubble.blp', 'Textures\\Dust5A.blp', 'Textures\\star4_32.blp', 'Textures\\Blue_Glow2.blp'
SEA3 = ((.55, .95, .95), (.80, 1.0, 1.0), (.35, .75, .80))
ONCE = {'Birth': [(0, 1.0), (.14, 0.0)]}


def spray(name, c, wide, rate, speed=170.0, life=.8, size=(5.0, 11.0, 15.0), on=None, cone=26.0, fall=320.0, **kw):
    """drops of white water that fly up and fall"""
    return dict(dict(name=name, picture=FOAM1, at=c, wide=wide, rate=rate, speed=speed, life=life, size=size, cone=cone, fall=fall, vary=.45, colours=((.75, 1.0, 1.0), (.90, 1.0, 1.0), (.45, .85, .90)), alpha=(255, 210, 0), on=on or ONCE), **kw)


def mist(name, c, wide, rate, speed=30.0, life=1.2, size=(14.0, 30.0, 44.0), on=None, **kw):
    return dict(dict(name=name, picture=DUST, at=c, wide=wide, rate=rate, speed=speed, life=life, size=size, cone=40.0, vary=.4, colours=((.75, .95, .95), (.85, 1.0, 1.0), (.65, .85, .90)), alpha=(0, 110, 0), on=on or ONCE), **kw)


def bubbles(name, c, wide, rate, speed=40.0, life=1.3, size=(1.5, 4.5, 6.0), on=None, **kw):
    return dict(dict(name=name, picture=BUBBLE, at=c, wide=wide, rate=rate, speed=speed, life=life, size=size, cone=12.0, colours=((1.0, 1.0, 1.0),) * 3, alpha=(120, 240, 0), on=on or {'Stand': [(0, 1.0)]}), **kw)


def trail(name, picture, rate, life, size, colours, c=(0, 0, 0), wide=4.0, speed=8.0, alpha=(230, 150, 0), **kw):
    """what a missile leaves behind"""
    return dict(dict(name=name, picture=picture, at=c, wide=wide, rate=rate, speed=speed, life=life, size=size, cone=180.0, colours=colours, alpha=alpha, on={'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}), **kw)


HIT = {'Death': [(0, 1.0), (.10, 0.0)]}


# --------------------------------------------------------------------------- the flood
def flood_sheet():
    """the sea on dry land: one sheet of it"""
    k = Fx('NagaFlood', seqs(900, 3000, 1200))
    q = k.limb('Sheet', k.life.size([(0, (.55, .55, 1)), (1, 1.0)], [(0, 1.0), (1, (.80, .80, 1))]))
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.sheet((0, 0, 0), 288, {q: 1.0})
    return k.finish()


def wake():
    """rings on the water around the feet of whoever wades through the flood"""
    k = Fx('NagaWake', seqs(200, 1000))
    for i in range(2):
        q = k.limb('Ring%d' % (i + 1), KB.track(b'KGSC', [(0, (.55 if not i else .98,) * 2 + (1.0,))] + ([(700, (.98, .98, 1.0)), (701, (.55, .55, 1.0))] if i else []) + [(1400, (1.40 if not i else .98,) * 2 + (1.0,))], 1, k.life.loop(1400)))
        with k.veil(loop=(1400, [(0, 0.0), (.20, .85), (1, 0.0)] if not i else [(0, .5), (.5, 0.0), (.7, .85), (1, .5)])):
            k.flat('ripple', (0, 0, 24 + i), 46, {q: 1.0}, 'spray', 40 * i)
    return k.finish()


def splash(k, name, c, r, h, W0=0, t0=0.0, t1=.42, n=18, times=2, seed=1, seq='birth'):
    """a crown of water that leaps up and falls back; t0..t1: its share of the sequence"""
    d = t1 - t0
    key = [(0, (.01, .01, .01)), (t0, (.25, .25, .10)), (t0 + d * .28, (.72, .72, 1.0)), (t0 + d * .60, (1.0, 1.0, .92)), (t1, (1.30, 1.30, .18))]
    fade = [(0, 0.0), (t0, 0.0), (t0 + d * .08, 1.0), (t0 + d * .62, .95), (t1, 0.0)]
    q = k.limb(name, k.life.size(**({'birth': key} if seq == 'birth' else {'birth': [(0, (.01,) * 3)], 'death': key, 'rest': .01})), at=c, on=W0)
    with k.veil(**({'birth': fade} if seq == 'birth' else {'birth': [(0, 0.0)], 'death': fade, 'rest': 0.0})):
        k.lathe('crown', c, [(r * .56, -4, 1.0), (r * .62, h * .40, .60), (r * .80, h * .78, .28), (r * 1.10, h * 1.0, 0.0)], {q: 1.0}, n, times, wild=.18, seed=seed)
        k.lathe('crown', c, [(r * .34, -4, 1.0), (r * .38, h * .52, .55), (r * .50, h * 1.0, .24), (r * .72, h * 1.28, 0.0)], {q: 1.0}, n, max(1, times - 1), a0=70.0, a1=430.0, wild=.18, seed=seed + 7)
    return q


def ring_(k, name, c, r, W0=0, t0=0.0, t1=.8, seq='birth', mat='film', cell='ripple', low=.12, seed=0):
    """a ring of foam that runs outwards"""
    key = [(0, (.01, .01, 1)), (t0, (low, low, 1)), (t0 + (t1 - t0) * .5, (.76, .76, 1)), (t1, (1, 1, 1))]
    fade = [(0, 0.0), (t0, 0.0), (t0 + .04, 1.0), (t0 + (t1 - t0) * .45, .85), (t1, 0.0)]
    q = k.limb(name, k.life.size(**({'birth': key} if seq == 'birth' else {'birth': [(0, (.01, .01, 1))], 'death': key, 'rest': (.01, .01, 1)})), at=c, on=W0)
    with k.veil(**({'birth': fade} if seq == 'birth' else {'birth': [(0, 0.0)], 'death': fade, 'rest': 0.0})):
        k.flat(cell, c, r, {q: 1.0}, mat, seed * 37.0)
    return q


def splash_():
    """somebody dives or comes up"""
    k = Fx('NagaSplash', seqs(1200), sounds=[('SNDXDNBL', 'Birth', 10)], motes=[spray('Spray', (0, 0, 10), 40, 190, 190, .75)])
    splash(k, 'Crown', (0, 0, 2), 52, 74, t1=.62)
    splash(k, 'Crown2', (0, 0, 2), 30, 96, t0=.06, t1=.58, n=12, times=1, seed=4)
    ring_(k, 'Ring', (0, 0, 8), 120, t0=.05, t1=.95)
    ring_(k, 'Patch', (0, 0, 6), 74, t0=.10, t1=1.0, cell='patch', low=.4, seed=1)
    return k.finish()


def column(k, name, c, h, r, W0, size, fade, n=12, wide=2.6):
    """a column of water that shoots up and falls back like a fountain; size, fade: keys of life for limb and veil"""
    q = k.limb(name, k.life.size(**size), at=c, on=W0)
    t = k.limb(name + 'Turn', k.life.turning(2600), at=c, on=q)
    with k.veil(**fade):
        for s, z, v in ((1.0, 1.0, 0.0), (.66, 1.06, .4)):
            k.lathe(None, c, [(r * s * x, h * z * y, v - h * y / 150.0) for x, y in ((1.25, 0), (.98, .10), (.92, .35), (.98, .62), (1.12, .82), (1.32, .93))], {t: 1.0}, n, 2 if h > 100 else 1, 'gush')
        k.lathe('crown', c, [(r * 1.20, h * .84, 1.0), (r * 1.62, h * .97, .72), (r * 2.05, h * .93, .46), (r * wide, h * .72, .16), (r * wide * 1.10, h * .56, 0.0)], {t: 1.0}, n + 4, 1, wild=.05)
        k.lathe('crown', c, [(r * .80, h * .88, 1.0), (r * 1.02, h * 1.02, .62), (r * 1.40, h * 1.16, .24), (r * 1.80, h * 1.22, 0.0)], {t: 1.0}, n, 1, a0=50.0, a1=410.0, wild=.08)
    return q


def geyser():
    """the sea breaks out of the ground"""
    k = Fx('NagaGeyser', seqs(1700), sounds=[('SNDXACWD', 'Birth', 10), ('SNDXDNBL', 'Birth', 60)],
           motes=[spray('Spray', (0, 0, 40), 60, 240, 420, 1.15, (8.0, 17.0, 22.0), {'Birth': [(0, 1.0), (.42, 0.0)]}, 16.0, 520.0), mist('Mist', (0, 0, 150), 70, 40, 40, 1.1, (26.0, 50.0, 70.0), {'Birth': [(.05, 1.0), (.5, 0.0)]})])
    c = (0, 0, 0)
    up = {'birth': [(0, (.5, .5, .02)), (.12, (.95, .95, 1.06)), (.30, (1, 1, 1.0)), (.50, (1.06, 1.06, .96)), (.74, (.9, .9, .04)), (1, (.5, .5, .01))]}
    column(k, 'Column', c, 270, 36, 0, up, {'birth': [(0, .9), (.5, .9), (.72, 0.0), (1, 0.0)]})
    splash(k, 'Crown', (0, 0, 2), 86, 96, t1=.52, n=24, times=3)
    splash(k, 'Crown2', (0, 0, 2), 62, 120, t0=.20, t1=.80, n=18, times=2, seed=3)
    for i in range(6):                                          # stones thrown out
        a = 60 * i + 20
        q = k.limb('Stone%d' % (i + 1), k.life.move([(0, (0, 0, -30)), (.10, add(polar(60, a), UP, 70)), (.24, add(polar(120, a), UP, 96)), (.42, add(polar(185, a), UP, -6)), (1, add(polar(185, a), UP, -40))]), k.life.lean(polar(1, a + 90), [(0, 0), (.42, 400)]), at=c)
        N.boulder(k, (0, 0, 0), 8 + 3 * (i % 3), {q: 1.0}, 200 + i, 7, 4, 1.0)
    ring_(k, 'Ring', (0, 0, 10), 210, t0=.04, t1=.7)
    ring_(k, 'Patch', (0, 0, 7), 130, t0=.06, t1=1.0, cell='patch', low=.5, seed=2)
    return k.finish()


def pool_(stone=False):
    """the spring of a Tide Pool; stone: the Tidestone of Golganneth above it"""
    k = Fx('NagaTidestone' if stone else 'NagaTidePool', seqs(900, 4000, 1300), {'Origin Ref ': (0, 0, 0)}, [('SNDXACWD', 'Birth', 20)],
           [bubbles('Bubbles', (0, 0, 16), 90, 16), spray('Spray', (0, 0, 24), 16, 44, 130, .8, (4.0, 8.0, 11.0), {'Stand': [(0, 1.0)]}, 14.0, 300.0)] + ([dict(NH.motes('Motes', (0, 0, 150), 50, 14, 'aqua', 26, 1.9), on={'Stand': [(0, 1.0)]})] if stone else []))
    L = k.life
    a = k.limb('Spring', L.size([(0, .05), (.6, 1.08), (1, 1.0)], [(0, 1.0), (.7, (1, 1, .3)), (1, .02)]))
    W = {a: 1.0}
    R = 96 if stone else 78
    for i in range(9 if stone else 7):
        n = 9 if stone else 7
        d = 360.0 * i / n + 9
        N.boulder(k, add(polar(R, d), UP, -5), 20 + 6 * (i % 3), W, 210 + i, 8, 5, .9)
    for i in range(4):
        d = 90 * i + 40
        N.reef(k, polar(R * 1.16, d), 17, W, 220 + i, (('grass', 'anemone'), ('grass', 'kelp', 'sponge'))[i % 2])
        N.coral(k, polar(R * 1.02, d + 34, 4), 46 - 8 * (i % 2), W, 230 + i, 3.6, levels=2, region=('polypred', 'polypviolet', 'polypgold', 'polypred')[i])
    H.pool(k, (0, 0, 15), R * .98, W, 20, 'water', 60.0)
    w = k.limb('Whirl', L.turning(4200, -1), on=a)
    H.runes(k, (0, 0, 17), R * .86, {w: 1.0})
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (.6, 0.0), (1, 0.0)]):
        k.lathe('froth', (0, 0, 0), [(R * 1.34, 7, 0.0), (R * .98, 14, 1.0)], W, 24, 2)
    f = k.limb('Fountain', KB.track(b'KGSC', [(int(1700 * q), (1, 1, z)) for q, z in ((0, .8), (.3, 1.1), (.55, .9), (.8, 1.15), (1, .8))], 1, L.loop(1700)), at=(0, 0, 12), on=a)
    column(k, 'Jet', (0, 0, 12), 58 if stone else 74, 11, f, {}, {'birth': [(0, 0.0), (.5, 0.0), (1, 1.0)], 'death': [(0, 1.0), (.4, 0.0)]}, 8)
    if stone:
        s = k.limb('Stone', L.move([(0, (0, 0, -130)), (.75, (0, 0, 10)), (1, (0, 0, 0))], [(0, (0, 0, 0)), (1, (0, 0, -170))]), at=(0, 0, 130))
        s1 = k.limb('StoneFloat', L.hover(7, 3300), at=(0, 0, 130), on=s)
        s2 = k.limb('StoneTurn', L.turning(7000), at=(0, 0, 130), on=s1)
        S = {s2: 1.0}
        H.gem(k, (0, 0, 116), (0, 0, 226), 31, S, 7, 7, .42)
        H.gem(k, (0, 0, 122), (0, 0, 62), 31, S, 8, 7, .42)
        N.flange(k, (0, 0, 119), UP, 32.5, S, 2.6, 'gilt', 18)
        N.flange(k, (0, 0, 126), UP, 31, S, 1.3, 'gilt', 18)
        for i in range(4):
            o = polar(1, 90 * i + 20)
            z = lambda r_, h_: add(add((0, 0, 119), o, r_), UP, h_)
            N.rod(k, [z(30, 0), z(44, 14), z(43, 44), z(28, 72)], lambda f_: 3.4 * (1 - f_) ** .7 + .3, S, 'gilt', 9, 6)
            N.rod(k, [z(30, -2), z(39, -16), z(31, -36)], lambda f_: 2.8 * (1 - f_) ** .7 + .3, S, 'gilt', 6, 6)
            H.gem(k, z(40, 2), z(50, 2), 3.6, S, 31 + i, 5, .5)
        for i in range(3):                                      # splinters that circle it
            r = k.limb('Splinter%d' % (i + 1), L.turning(3600 + 900 * i, 1 if i % 2 else -1), at=(0, 0, 130), on=s1)
            g = add(polar(62 + 7 * i, 130 * i), UP, 112 + 24 * i)
            H.gem(k, add(g, UP, -13), add(g, UP, 14), 5.4, {r: 1.0}, 51 + i, 5, .5)
        H.light(k, (0, 0, 132), 96, k.limb('StoneLight', L.pulse(.86, 1.10, 1900), at=(0, 0, 132), on=s1, face=True), mat='aura')
    return k.finish()


def puddle():
    """what a geyser leaves behind"""
    k = Fx('NagaPuddle', seqs(600, 3000, 900), {'Origin Ref ': (0, 0, 0)}, motes=[bubbles('Bubbles', (0, 0, 10), 90, 10)])
    a = k.limb('Pool', k.life.size([(0, (.1, .1, 1)), (1, 1.0)], [(0, 1.0), (1, (.3, .3, 1))]))
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.sheet((0, 0, 10), 128, {a: 1.0})
    for i in range(2):
        q = k.limb('Ring%d' % (i + 1), KB.track(b'KGSC', [(0, (.3 if not i else .65,) * 2 + (1.0,))] + ([(1000, (1.0, 1.0, 1.0)), (1001, (.3, .3, 1.0))] if i else []) + [(2000, (1.0 if not i else .65,) * 2 + (1.0,))], 1, k.life.loop(2000)), on=a)
        with k.veil(loop=(2000, [(0, 0.0), (.25, .7), (1, 0.0)] if not i else [(0, .5), (.5, 0.0), (.75, .7), (1, .5)])):
            k.flat('ripple', (0, 0, 13 + i), 92, {q: 1.0}, 'spray', 50 * i)
    return k.finish()


# --------------------------------------------------------------------------- waves
def breaker(k, W, half=150.0, high=122.0, bow=40.0, n=18, seed=1, mat='face'):
    """a wave that breaks forwards, along the y axis"""
    rnd = random.Random(seed)
    back = [(-88, 0, 1.0), (-62, .20, .80), (-34, .52, .52), (-8, .84, .22), (14, .98, .06), (30, 1.0, 0.0)]
    front = [(30, 1.0, 0.0), (48, .95, .03), (58, .82, .10), (52, .70, .20), (38, .62, .36), (26, .44, .58), (26, .20, .80), (40, 0, 1.0)]
    top = [1 + rnd.uniform(-.07, .07) for _ in range(n + 1)]
    tall = lambda t: max(.02, 1 - abs(t) ** 2.6) ** .75
    for prof, s in ((back, 1), (front, -1)):
        rows, uvs = [], []
        for i in range(n + 1):
            t = 2.0 * i / n - 1
            h = high * tall(t) * top[i]
            x0 = -bow * t * t
            rows.append([(x0 + x * (1 - .62 * abs(t) ** 2.2), half * t, h * z) for x, z, _ in prof])
            uvs.append([uv('surge', 1.0 * i / n, v + (1 - v) * abs(t) ** 5) for _, _, v in prof])
        g = F.loft(rows, uvs, W, False, 70)
        m = len(prof) * (n // 2) + len(prof) // 2
        if g.N[min(m, len(g.N) - 1)][0] * s > 0:
            g.T, g.N = [q[::-1] for q in g.T], [tuple(-c for c in v) for v in g.N]
        k.put(mat, g)
    crest = [(-bow * t * t + 34 * (1 - .62 * abs(t) ** 2.2), half * t, high * tall(t) * top[i] + 2) for i, t in ((i, 2.0 * i / n - 1) for i in range(n + 1))]
    foot = [(-bow * t * t + 46, half * 1.02 * t, 9) for t in (2.0 * i / n - 1 for i in range(n + 1))]

    def strip(name, line, way, vs, u=1.0, u0=0.0, low=.25):
        rows = []
        for i, q in enumerate(line):
            m = low + (1 - low) * (tall(2.0 * i / n - 1) - .02) ** .8
            rows.append([tuple(x + m * y for x, y in zip(q, d)) for d in way])
        k.put('film', F.loft(rows, [[uv(name, u * i / n + u0, v) for v in vs] for i in range(n + 1)], W, False, 80))
    strip('crown', crest, ((6, 0, 30), (4, 0, 12), (-4, 0, -8)), (.25, .62, .98), 1.0, .1, .1)      # drops leap from its edge
    strip('froth', crest, ((-17, 0, -8), (2, 0, 5), (17, 0, -9)), (.0, .5, 1.0), 1.0, 0.0, 0.0)
    strip('froth', foot, ((-16, 0, 10), (4, 0, 5), (30, 0, 0)), (.0, .4, 1.0), 1.0, .43, 0.0)
    return crest


def wave():
    """a wave as high as a man rolls over the land"""
    k = Fx('NagaTideWave', seqs(200, 1000, 700), sounds=[('SNDXACCV', 'Birth', 5)],
           motes=[spray('Crest', (24, 0, 104), 210, 110, 90, .65, (8.0, 17.0, 22.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)], 'Death': [(0, 1.6), (.3, 0.0)]}, 40.0, 260.0, long=20.0),
                  mist('Wash', (-70, 0, 14), 220, 50, 16, .9, (18.0, 34.0, 46.0), {'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]})])
    L = k.life
    a = k.limb('Wave', L.size([(0, (.8, .7, .15)), (1, 1.0)], [(0, 1.0), (.4, (1.15, 1.08, .55)), (1, (1.5, 1.2, .06))]))
    b = k.limb('Roll', KB.track(b'KGSC', [(int(700 * f), (1.0, 1.0, z)) for f, z in ((0, 1.0), (.5, 1.06), (1, 1.0))], 1, L.loop(700)), on=a)
    with k.veil([(0, .2), (1, 1.0)], [(0, 1.0), (.45, .9), (1, 0.0)]):
        breaker(k, {b: 1.0})
        for x, y, r in ((-92, -78, 112), (-92, 78, 112)):       # the water it leaves behind
            k.sheet((x, y, 5), r, {b: 1.0})
    with k.veil([(0, .1), (1, .5)], [(0, .5), (.6, .2), (1, 0.0)], rest=.5):
        for i, (x, y, r) in enumerate(((-96, -84, 60), (-112, 6, 66), (-94, 88, 58))):
            k.flat('patch', (x, y, 7 + .6 * i), r, {b: 1.0}, 'film', 67 * i, 1.5)
    return k.finish()


def ring():
    """a wave that runs outwards from a blow"""
    k = Fx('NagaWaveRing', seqs(1100), sounds=[('SNDXACWD', 'Birth', 5)], motes=[spray('Spray', (0, 0, 12), 90, 230, 230, .7, (6.0, 13.0, 17.0))])
    a = k.limb('Wave', k.life.size([(0, (.16, .16, .5)), (.25, (.52, .52, 1.25)), (.6, (.85, .85, .8)), (1, (1.08, 1.08, .10))]))
    with k.veil([(0, .3), (.08, 1.0), (.55, .95), (1, 0.0)]):
        k.lathe('surge', (0, 0, 0), [(205, 0, 1.0), (222, 16, .72), (234, 38, .30), (250, 52, .04), (268, 46, 0.0)], {a: 1.0}, 32, 3, 'face')
        k.lathe('surge', (0, 0, 0), [(268, 46, 0.0), (278, 30, .3), (282, 0, 1.0)], {a: 1.0}, 32, 3, 'face')
        k.lathe('froth', (0, 0, 0), [(242, 50, 0.0), (262, 58, .5), (286, 34, 1.0)], {a: 1.0}, 32, 4)
        k.lathe('froth', (0, 0, 0), [(150, 6, 0.0), (205, 9, .5), (262, 6, 1.0)], {a: 1.0}, 32, 3)
    splash(k, 'Crown', (0, 0, 2), 58, 86, t1=.55)
    ring_(k, 'Patch', (0, 0, 5), 190, t0=.04, t1=1.0, cell='patch', low=.3)
    return k.finish()


def shards(k, W, n, r0, r1, a0, a1, high, seed, lean=.42, thick=.16, mat='frost', centre=(0, 0, 0)):
    """ice that breaks out of the ground in a fan"""
    rnd = random.Random(seed)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n + rnd.uniform(-6, 6)
        r, h = rnd.uniform(r0, r1), high * rnd.uniform(.55, 1.15)
        p = add(centre, polar(r, a))
        H.gem(k, add(p, UP, -8), add(add(p, polar(1, a + rnd.uniform(-20, 20)), h * lean), UP, h), h * thick * rnd.uniform(.8, 1.25), W, seed * 40 + i, 6, .62, mat=mat)


# --------------------------------------------------------------------------- zones
def storm():
    """the tempest of Serpentshrine: a maelstrom with lightning over it"""
    k = Fx('NagaMaelstrom', seqs(900, 2600, 1200), sounds=[('SNDXANMO', 'Birth', 20)],
           motes=[spray('Spray', (0, 0, 14), 820, 110, 130, .8, (9.0, 18.0, 24.0), {'Birth': [(.4, 1.0)], 'Stand': [(0, 1.0)]}, 40.0, 240.0),
                  dict(trail('Rain', 'Textures\\RibbonBlur1.blp', 240, .55, (3.0, 3.0, 3.0), ((.60, .85, 1.0),) * 3, (0, 0, 420), 900.0, 760.0, (90, 140, 90)), tail=1, length=.10, cone=2.0, vary=.1, fall=0.0, on={'Birth': [(.3, 1.0)], 'Stand': [(0, 1.0)]}, down=True),
                  dict(mist('Clouds', (0, 0, 330), 760, 16, 12, 2.4, (90.0, 140.0, 170.0)), colours=((.20, .32, .42), (.26, .40, .50), (.16, .26, .34)), alpha=(0, 150, 0), filter=1, on={'Birth': [(.1, 1.4)], 'Stand': [(0, 1.0)]})])
    L = k.life
    a = k.limb('Sea', L.size([(0, (.25, .25, 1)), (1, 1.0)], [(0, 1.0), (1, (.5, .5, 1))]))
    e = k.limb('Eddy', L.turning(6000, -1), on=a)
    with k.veil([(0, 0.0), (1, .92)], [(0, .92), (1, 0.0)], .92):
        rows, uvs = [], []                                      # the sea turns and sinks towards its eye
        R = ((500, 24), (430, 34), (345, 36), (260, 32), (180, 25), (108, 16), (50, 8), (6, 4))
        for i in range(37):
            rows.append([polar(r, 10.0 * i, z) for r, z in R])
            uvs.append([(2.6 * math.log(520.0 / (r + 14)), 4 * i / 36.0 + 1.5 * math.log(520.0 / (r + 14))) for r, z in R])
        k.put('swirl', F.loft(rows, uvs, {e: 1.0}, False, 80))
    for i in range(4):                                          # arms of foam
        b = k.limb('Arm%d' % (i + 1), L.turning(5200 - 500 * (i % 2), -1), on=a)
        rows, uvs = [], []
        for j in range(31):
            f = j / 30.0
            r, w = 425 * (1 - f) ** 1.25 + 34, 50 * (1 - .8 * f) * math.sin(math.pi * min(1.0, .04 + .98 * f)) ** .5
            o = polar(1, 90 * i + 25 * (i % 2) + 330 * f)
            z = 40 - 28 * f
            rows.append([add(polar(0, 0), o, r + w), add(add((0, 0, 0), o, r), UP, 7), add((0, 0, 0), o, r - w)])
            rows[-1] = [(q[0], q[1], q[2] + z) for q in rows[-1]]
            uvs.append([uv('froth', 3 * f, 0.0), uv('froth', 3 * f, .5), uv('froth', 3 * f, 1.0)])
        with k.veil([(0, 0.0), (1, .95)], [(0, .95), (1, 0.0)], .95):
            k.put('film', F.loft(rows, uvs, {b: 1.0}, False, 80))
    b = k.limb('Whirl', L.turning(2600, -1), on=a)
    with k.veil([(0, 0.0), (1, .55)], [(0, .55), (1, 0.0)], .55):
        H.runes(k, (0, 0, 42), 330, {b: 1.0})
    b = k.limb('Rim', L.turning(9000, -1), on=a)
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.lathe('froth', (0, 0, 0), [(520, 8, 0.0), (478, 36, .5), (428, 34, 1.0)], {b: 1.0}, 40, 7)
    rnd = random.Random(8)
    for i in range(6):                                          # lightning strikes into it
        q = polar(rnd.uniform(90, 380), 60 * i + rnd.uniform(-20, 20))
        ms = 1500 + 370 * i
        u = .13 * i
        keys = sorted({int(ms * f): v for f, v in ((0, 0.0), (u, 0.0), (u + .01, 1.0), (u + .05, .25), (u + .07, 1.0), (u + .13, 0.0), (1, 0.0))}.items())
        b = k.limb('Flash%d' % (i + 1), KB.track(b'KGSC', [(t, (max(v, .001),) * 3) for t, v in keys], 1, L.loop(ms)), at=add(q, UP, 20), on=a)
        with k.veil([(0, 0.0), (.4, 1.0)], [(0, 1.0), (.3, 0.0)]):
            NH.bolt(k, add(q, UP, 10), add(add(q, polar(1, 100 * i), 70), UP, 380), 14, {b: 1.0}, rnd, 7)
            H.light(k, add(q, UP, 24), 90, b, H.HALO, 'aura')
    return k.finish()


def shield():
    """the Tidal Shield of Naj'entus: a bubble of the sea around him"""
    k = Fx('NagaTidalShield', seqs(400, 2400, 500), sounds=[('SNDXAAMS', 'Birth', 5)], motes=[bubbles('Bubbles', (0, 0, 10), 150, 26, 90, 1.3, (2.0, 6.0, 8.0))])
    L = k.life
    c = (0, 0, 92)
    a = k.limb('Bubble', L.size([(0, .2), (.7, 1.08), (1, 1.0)], [(0, 1.0), (1, 1.45)]), at=c)
    b = k.limb('Film', L.sway((1, 0, 0), 5, 2100), at=c, on=a)
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.bubble(c, 112, {b: 1.0}, 24, 14, tall=1.05)
    for i, (r, ms, way, m) in enumerate(((108, 5200, 1, .30), (103, 3600, -1, .20))):
        b = k.limb('Skin%d' % (i + 1), L.turning(ms, way, KB.unit((.3 * way, .2, 1))), at=c, on=a)
        with k.veil([(0, 0.0), (1, m)], [(0, m), (1, 0.0)], m):
            k.bubble(c, r, {b: 1.0}, 20, 10, tall=1.05, mat='skin')
    for i, (z, ms) in enumerate(((-46, 2600), (40, 3100))):
        r = math.sqrt(112 ** 2 - z * z) * 1.01
        b = k.limb('Band%d' % (i + 1), L.turning(ms, 1 if i % 2 else -1, KB.unit((.12, .1 * (-1) ** i, 1))), at=c, on=a)
        with k.veil([(0, 0.0), (1, .55)], [(0, .55), (.7, 0.0)], .55):
            k.lathe('froth', c, [(r * .97, z - 12, 0.0), (r * 1.01, z, .5), (r * .97, z + 12, 1.0)], {b: 1.0}, 24, 2)
    b = k.limb('Foot', L.turning(4000), on=a)
    with k.veil([(0, 0.0), (1, .7)], [(0, .7), (1, 0.0)], .7):
        H.runes(k, (0, 0, 9), 125, {b: 1.0})
        k.lathe('froth', (0, 0, 0), [(128, 5, 0.0), (104, 10, .5), (80, 8, 1.0)], {b: 1.0}, 24, 3)
    return k.finish()


# --------------------------------------------------------------------------- chains, whips and spines
def shackles():
    """chains out of the ground around whom the Slavemaster holds"""
    k = Fx('NagaShackles', seqs(450, 3000, 500), sounds=[('SNDXAENS', 'Birth', 5)])
    L = k.life
    a = k.limb('Collar', L.size([(0, 1.8), (.6, .94), (1, 1.0)], [(0, 1.0), (1, 1.5)]), L.move([(0, (0, 0, 40)), (.6, (0, 0, 0))]), at=(0, 0, 58))
    b = k.limb('CollarSway', L.sway((1, .3, 0), 3.0, 1300), at=(0, 0, 58), on=a)
    fade = dict(birth=[(0, 0.0), (.3, 1.0)], death=[(0, 1.0), (1, 0.0)])
    W = {b: 1.0}
    with k.veil(**fade):
        N.flange(k, (0, 0, 58), UP, 36, W, 4.4, 'steel', 22)
        N.flange(k, (0, 0, 64), UP, 35, W, 1.8, 'gilt', 22)
        N.flange(k, (0, 0, 52), UP, 35, W, 1.8, 'gilt', 22)
        for i in range(8):
            o = polar(1, 45 * i)
            N.rod(k, [add(add((0, 0, 58), o, 38), UP, 0), add(add((0, 0, 58), o, 49), UP, 2)], lambda f: 3.4 * (1 - .92 * f), W, 'corall', 2, 5, ends=False)
        for i in range(4):
            d = 90 * i + 45
            g = polar(84, d)
            c = k.limb('Stake%d' % (i + 1), L.move([(0, (0, 0, 90)), (.35 + .08 * i, (0, 0, 0))], [(0, (0, 0, 0)), (1, (0, 0, -40))]), at=g)
            S = {c: 1.0}
            N.rod(k, [add(g, UP, -8), add(add(g, polar(1, d), 6), UP, 24)], 4.6, S, 'verdigris', 1, 7)
            N.flange(k, add(add(g, polar(1, d), 5), UP, 19), UP, 6.6, S, 2.0, 'gilt', 10)
            N.chain(k, add(add(g, polar(1, d), 5), UP, 21), add(polar(38, d), UP, 58), {b: .5, c: .5}, 10, 1.7, 7, 'steel')
        for i in range(2):                                      # and around the body
            t = k.limb('Coil%d' % (i + 1), L.sway((0, 0, 1), 7, 1700 + 300 * i), at=(0, 0, 58), on=b)
            q = [add(polar(39, 30 * j), UP, 58 + (30 if i else -30) + 13 * math.sin(math.radians(60 * j + 90 * i))) for j in range(12)]
            for j in range(12):
                N.chain(k, q[j], q[(j + 1) % 12], {t: 1.0}, 10, 1.6, 0, 'steel')
    return k.finish()


def needle(k, X, long_, r, W, region='ivory'):
    """a spine of the sea: ribbed, barbed, dark at its root"""
    few = r < 3.5
    ribs = [(0, .30), (.05, .85)] + [(.12 + .06 * i, 1.0 - .10 * (i % 2) - .010 * i) for i in range(4 if few else 9)] + [(.72, .52), (.90, .24), (1, .03)]
    N.rod(k, [X(-long_ * .5, 0, 0), X(0, 0, 0), X(long_ * .5, 0, 0)], shape(*[(f, r * w) for f, w in ribs]), W, region, 8 if few else 18, 6)
    N.rod(k, [X(-long_ * .54, 0, 0), X(-long_ * .34, 0, 0)], shape((0, r * .35), (.5, r * 1.18), (1, r * 1.05)), W, 'verdigris', 3, 6)
    for i in range(3):
        a = math.radians(120 * i)
        y, z = math.cos(a), math.sin(a)
        for x in ((.18,) if few else (.08, .22, .34)):
            N.rod(k, [X(long_ * x, y * r * .5, z * r * .5), X(long_ * (x - .09), y * r * 2.0, z * r * 2.0)], lambda f: r * .30 * (1 - .9 * f), W, region, 1, 4, ends=False)


def spine():
    """the spine that Naj'entus throws"""
    k = Fx('NagaSpineMissile', seqs(40, 800, 900), sounds=[('SNDXMAPL', 'Birth', 0), ('SNDXMANP', 'Death', 0)],
           motes=[trail('Water', FOAM1, 70, .45, (7.0, 9.0, 3.0), SEA3, (-30, 0, 0)), spray('Hit', (0, 0, 0), 20, 260, 170, .6, (5.0, 10.0, 13.0), HIT, 90.0)])
    L = k.life
    a = k.limb('Spine', L.spin((1, 0, 0), 1), L.size(death=[(0, 1.0), (.04, .01)]))
    needle(k, at(), 92, 5.4, {a: 1.0})
    b = k.limb('Wash', L.size(death=[(0, 1.0), (.06, .01)]))
    with k.veil(death=[(0, .8), (.1, 0.0)], rest=.8):
        for s in range(3):
            t = math.radians(120 * s)
            y, z = math.cos(t), math.sin(t)
            rows = [[(-46 - 26 * f, y * (4 + 5 * f), z * (4 + 5 * f)), (-46 - 60 * f, y * (13 + 9 * f), z * (13 + 9 * f))] for f in (0, .5, 1)]
            k.put('film', F.loft([[(20, y * 3, z * 3), (4, y * 12, z * 12)]] + rows, [[uv('crown', .1 * i, .9), uv('crown', .1 * i, .1)] for i in range(4)], {b: 1.0}, False, 80))
    ring_(k, 'Ring', (0, 0, 0), 60, t0=.0, t1=.6, seq='death')
    return k.finish()


def burst(k, name, n, r, long_, thick, t0, t1, seed, c=(0, 0, 0), flat_=.5):
    """needles that fly apart in all directions"""
    rnd = random.Random(seed)
    for i in range(n):
        a, e = 360.0 * i / n + rnd.uniform(-8, 8), rnd.uniform(-.3, 1.0) * flat_
        d = KB.unit((math.cos(math.radians(a)), math.sin(math.radians(a)), e))
        far = r * rnd.uniform(.8, 1.1)
        q = k.limb('%s%d' % (name, i + 1), k.life.move([(t0, (0, 0, 0)), (t1, tuple(far * v for v in d))]), k.life.size([(t0, .2), (t0 + .06, 1.0), (t1 - .10, 1.0), (t1, .02), (1, .02)]), at=add(c, d, long_ * .4))
        needle(k, place(add(c, d, long_ * .5), d, UP if abs(d[2]) < .9 else (1, 0, 0)), long_, thick, {q: 1.0})


def spinehit():
    """needles strike"""
    k = Fx('NagaSpineHit', seqs(600), sounds=[('SNDXMPAH', 'Birth', 0)], motes=[spray('Hit', (0, 0, 0), 12, 170, 130, .45, (4.0, 8.0, 10.0), None, 90.0)])
    burst(k, 'Needle', 5, 34, 26, 1.7, 0, .6, 21)
    splash(k, 'Crown', (0, 0, -8), 20, 26, t1=.8, n=10, times=1)
    return k.finish()


def spinestuck():
    """a spine that sticks in its victim"""
    k = Fx('NagaSpineStuck', seqs(200, 2000, 400), motes=[bubbles('Drops', (0, 0, 0), 10, 5, 10, .9, (1.5, 3.5, 4.5), fall=60.0)])
    a = k.limb('Spine', k.life.size([(0, 1.4), (1, 1.0)], [(0, 1.0), (1, .02)]), k.life.sway((0, 1, 0), 3, 900))
    X = place((14, 6, 12), (-.80, -.28, -.52))
    needle(k, X, 84, 3.6, {a: 1.0})
    N.flange(k, X(30, 0, 0), N.way_(X, (1, 0, 0)), 6.5, {a: 1.0}, 1.6, 'corall', 9)
    return k.finish()


def spineburst():
    """Needle Spines: they leave his body in every direction"""
    k = Fx('NagaSpineBurst', seqs(800), sounds=[('SNDXMAPL', 'Birth', 0)], motes=[spray('Spray', (0, 0, 0), 30, 200, 200, .5, (5.0, 10.0, 13.0), None, 100.0)])
    burst(k, 'Needle', 14, 250, 52, 2.8, 0, .75, 22, flat_=.45)
    ring_(k, 'Ring', (0, 0, 0), 150, t0=0, t1=.75)
    return k.finish()


def lash():
    """over the heads of those whom the whip drives on"""
    k = Fx('NagaLash', seqs(250, 1500, 250), motes=[trail('Sparks', STAR, 7, .8, (3.0, 5.0, 1.0), ((1.0, .55, .25), (1.0, .85, .5), (.8, .2, .1)), (0, 0, 14), 24.0, 14.0, (0, 230, 0), on={'Stand': [(0, 1.0)]})])
    L = k.life
    a = k.limb('Whip', L.size([(0, .1), (1, 1.0)], [(0, 1.0), (1, .1)]), at=(0, 0, 14))
    b = k.limb('WhipTurn', L.turning(1500, -1), at=(0, 0, 14), on=a)
    for i in range(2):
        q = [add(polar(4 + 15 * f, 180 * i + 300 * f), UP, 14 + 10 * math.sin(5 * f) * f) for f in (j / 14.0 for j in range(15))]
        N.rod(k, q, shape((0, 2.0), (.5, 1.3), (1, .3)), {b: 1.0}, 'corall', 22, 5, ends=False)
        N.rod(k, [polar(4, 180 * i, 14), polar(3, 180 * i, 4)], 2.2, {b: 1.0}, 'gilt', 1, 6)
    H.light(k, (0, 0, 14), 26, k.limb('Light', L.pulse(.8, 1.15, 600), at=(0, 0, 14), on=a, face=True), H.LAMP)
    return k.finish()


def collapse():
    """a building of the Naga sinks into the sea it came from"""
    k = Fx('NagaCollapse', seqs(2200), sounds=[('SNDXACWD', 'Birth', 10), ('UBRxTHND', 'Birth', 120)],
           motes=[spray('Spray', (0, 0, 20), 240, 260, 330, 1.2, (12.0, 26.0, 34.0), {'Birth': [(0, 1.0), (.35, 0.0)]}, 28.0, 420.0), mist('Mist', (0, 0, 30), 260, 60, 60, 1.6, (40.0, 80.0, 110.0), {'Birth': [(0, 1.0), (.5, 0.0)]})])
    splash(k, 'Crown', (0, 0, 2), 170, 150, t1=.62, n=30, times=4)
    splash(k, 'Crown2', (0, 0, 2), 110, 190, t0=.12, t1=.72, n=22, times=3, seed=6)
    ring_(k, 'Ring', (0, 0, 10), 330, t0=.05, t1=.8)
    ring_(k, 'Patch', (0, 0, 7), 230, t0=.05, t1=1.0, cell='patch', low=.5)
    a = k.limb('Whirl', k.life.size([(0, (.2, .2, 1)), (.3, 1.0), (.8, .9), (1, .3)]))
    b = k.limb('WhirlTurn', k.life.turning(1900, -1), on=a)
    with k.veil([(0, 0.0), (.15, 1.0), (.6, .9), (1, 0.0)]):
        H.runes(k, (0, 0, 13), 210, {b: 1.0})
    return k.finish()


# --------------------------------------------------------------------------- what they shoot
def missile(name, sounds, motes, hit=48, ms=700, death=850, wet=True):
    """a missile (its front along the x axis) that ends in a splash"""
    k = Fx(name, seqs(40, ms, death), sounds=[(sounds[0], 'Birth', 0), (sounds[1], 'Death', 0)], motes=motes)
    k.core = k.limb('Core', k.life.size(death=[(0, 1.0), (.05, .01)]))
    if wet:
        splash(k, 'Hit', (0, 0, -14), hit * .62, hit * .95, t1=.72, n=14, times=1, seq='death')
    ring_(k, 'HitRing', (0, 0, 0), hit * 1.6, t0=0.0, t1=.75, seq='death')
    return k


def sirenbolt():
    """a pearl of song"""
    c = ((.95, .60, 1.0), (.75, .70, 1.0), (.35, .30, .85))
    k = missile('NagaSirenBolt', ('SNDXMSML', 'SNDXMSMH'), [trail('Song', GLOW2, 60, .5, (15.0, 9.0, 2.0), c, (-6, 0, 0)), trail('Notes', STAR, 26, .8, (6.0, 8.0, 1.0), ((1.0, .85, 1.0), (.85, .8, 1.0), (.5, .4, 1.0)), (-6, 0, 0), 16.0, 20.0), trail('Hit', STAR, 190, .6, (9.0, 11.0, 2.0), c, speed=130.0, on=HIT)], 40, wet=False)
    W = {k.core: 1.0}
    N.ball(k, (0, 0, 0), 8.6, W, 'violet', 12, 8)
    H.light(k, (0, 0, 0), 34, k.limb('Light', k.life.pulse(.85, 1.15, 420), on=k.core, face=True), H.WELL)
    for i, w in enumerate((1, -1)):
        r = k.limb('Ring%d' % (i + 1), k.life.turning(900, w, KB.unit((1, .5 * w, .3))), on=k.core)
        N.flange(k, (0, 0, 0), KB.unit((1, .5 * w, .3)), 14.5, {r: 1.0}, 1.0, 'gilt', 16)
        N.ball(k, tuple(14.5 * v for v in KB.unit(KB.cross((1, .5 * w, .3), UP))), 2.6, {r: 1.0}, 'pearl', 7, 5)
    return k.finish()


def witchbolt():
    """a ball of storm water with lightning in it"""
    k = missile('NagaWitchBolt', ('SNDxMWAT', 'SNDXACWD'), [trail('Water', FOAM1, 70, .5, (12.0, 10.0, 3.0), SEA3, (-8, 0, 0)), bubbles('Bubbles', (-10, 0, 0), 14, 30, 8, .7, (1.5, 3.5, 4.0)), spray('Hit', (0, 0, 0), 20, 230, 150, .6, (6.0, 11.0, 14.0), HIT, 90.0)], 46)
    W = {k.core: 1.0}
    t = k.limb('Turn', k.life.turning(700, 1, (1, 0, 0)), on=k.core)
    N.ball(k, (0, 0, 0), 9.5, W, 'aqua', 12, 8)
    k.comet('crown', (0, 0, 0), 11.5, 44, {t: 1.0}, 10)
    k.bubble((0, 0, 0), 14.5, {k.core: 1.0}, 10, 6)
    rnd = random.Random(4)
    for i in range(3):
        b = k.limb('Spark%d' % (i + 1), k.life.journey([(0, 0, 0), (0, 0, .1)], 330 + 90 * i, .2 * i, [(0, 0.0), (.1, 1.0), (.3, .4), (.4, 1.0), (.55, 0.0), (1, 0.0)], 12), on=k.core)
        d = KB.unit((rnd.uniform(-1, .3), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        NH.bolt(k, tuple(-16 * v for v in d), tuple(20 * v for v in d), 2.6, {b: 1.0}, rnd, 4)
    H.light(k, (0, 0, 0), 36, k.limb('Light', k.life.pulse(.85, 1.12, 500), on=k.core, face=True), H.HALO)
    return k.finish()


def turtleshot():
    """a ball of sea stone, corals and barbs"""
    k = missile('NagaTurtleShot', ('SNDXMHNL', 'SNDXMHUN'), [trail('Water', FOAM1, 90, .7, (20.0, 18.0, 5.0), SEA3, (-14, 0, 0), 14.0), spray('Hit', (0, 0, 0), 60, 380, 260, .9, (10.0, 20.0, 26.0), HIT, 80.0), mist('Dust', (0, 0, 0), 60, 120, 50, 1.0, (22.0, 46.0, 60.0), HIT)], 110, death=1200)
    t = k.limb('Turn', k.life.turning(800, 1, (0, 1, 0)), on=k.core)
    W = {t: 1.0}
    N.boulder(k, (0, 0, -15), 21, W, 71, 9, 6, 1.0)
    rnd = random.Random(12)
    for i in range(11):
        d = KB.unit((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        N.horn(k, [tuple(15 * v for v in d), tuple(26 * v for v in d), tuple(37 * v + w for v, w in zip(d, (0, 0, 3)))], lambda f: 4.4 * (1 - .92 * f), W, 3, 6)
    w = k.limb('Wash', k.life.turning(1300, 1, (1, 0, 0)), on=k.core)
    k.comet('crown', (0, 0, 0), 27, 96, {w: 1.0}, 14)
    return k.finish()


def vasharrow():
    """an arrow of gold with the cold of the deep on it"""
    ice = ((.65, .90, 1.0), (.85, 1.0, 1.0), (.35, .60, 1.0))
    k = missile('NagaVashjArrow', ('SNDXMARL', 'SNDXMCDA'), [trail('Cold', GLOW2, 70, .4, (10.0, 7.0, 2.0), ice, (-24, 0, 0), 2.0), trail('Frost', STAR, 40, .6, (4.0, 6.0, 1.0), ice, (-10, 0, 0), 8.0, 18.0), trail('Hit', STAR, 190, .55, (7.0, 9.0, 2.0), ice, speed=120.0, on=HIT)], 34, wet=False)
    s = k.limb('Turn', k.life.turning(600, 1, (1, 0, 0)), on=k.core)
    W = {s: 1.0}
    N.rod(k, [(-34, 0, 0), (22, 0, 0)], 1.25, W, 'gilt', 1, 6)
    N.blade(k, place((18, 0, 0), (0, 1, 0), (1, 0, 0)), 26, 5.4, 1.9, W, 'steel', 0, 1.0, [(0, .3), (.18, 1.0), (.35, .82), (1, .02)])
    H.gem(k, (20, 0, 0), (40, 0, 0), 2.6, W, 5, 5, .5, mat='frost')
    for i in range(3):
        a = math.radians(120 * i)
        y, z = math.cos(a), math.sin(a)
        rows = [[(-18 - 14 * f, y * 1.0, z * 1.0), (-22 - 16 * f, y * (7.5 - 2 * f), z * (7.5 - 2 * f))] for f in (0, .5, 1)]
        N.folded(k, 'cloth', F.loft(rows, [[(f * .25, 1.0), (f * .25, .1)] for f in (0, .5, 1)], W, False, 80), 'fin')
    return k.finish()


def guardianbolt():
    """what the worm of the Tidal Guardian spits"""
    c = ((.60, .30, 1.0), (.45, 1.0, .70), (.20, .45, .60))
    k = missile('NagaGuardianBolt', ('SNDXMSNL', 'SNDXMPAH'), [trail('Slime', GLOW2, 70, .5, (18.0, 12.0, 3.0), c, (-8, 0, 0)), trail('Drops', FOAM1, 40, .55, (7.0, 8.0, 3.0), c, (-8, 0, 0), 10.0, 20.0), dict(spray('Hit', (0, 0, 0), 20, 260, 160, .6, (6.0, 12.0, 15.0), HIT, 90.0), colours=c)], 48)
    t = k.limb('Turn', k.life.turning(620, 1, (1, .3, 0)), on=k.core)
    N.ball(k, (0, 0, 0), 11.5, {t: 1.0}, 'orchid', 12, 8, tall=1.12)
    for i in range(6):
        d = KB.unit((math.cos(i * 1.05), math.sin(i * 1.05) * .9, .5 * (-1) ** i))
        N.horn(k, [tuple(8 * v for v in d), tuple(20 * v for v in d)], lambda f: 3.2 * (1 - .92 * f), {t: 1.0}, 2, 5)
    H.light(k, (0, 0, 0), 38, k.limb('Light', k.life.pulse(.85, 1.12, 500), on=k.core, face=True), H.WELL)
    return k.finish()


def voltbolt():
    """a ball of lightning that leaps from one to the next"""
    c = ((.55, .85, 1.0), (.80, 1.0, 1.0), (.25, .45, 1.0))
    k = missile('NagaVoltBolt', ('SNDXKFAR', 'SNDXAOLB'), [trail('Volt', GLOW2, 80, .35, (17.0, 10.0, 2.0), c, (-6, 0, 0)), trail('Sparks', STAR, 60, .45, (4.0, 6.0, 1.0), c, (-6, 0, 0), 12.0, 50.0), trail('Hit', STAR, 280, .5, (8.0, 10.0, 2.0), c, speed=210.0, on=HIT)], 44, death=700, wet=False)
    N.ball(k, (0, 0, 0), 7.0, {k.core: 1.0}, 'aqua', 10, 7)
    rnd = random.Random(14)
    for i in range(7):
        b = k.limb('Bolt%d' % (i + 1), k.life.journey([(0, 0, 0), (0, 0, .1)], 260 + 70 * i, .17 * i, [(0, 0.0), (.06, 1.0), (.25, .5), (.3, 1.0), (.5, 0.0), (1, 0.0)], 14), on=k.core)
        d = KB.unit((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        NH.bolt(k, tuple(4 * v for v in d), tuple(32 * v for v in d), 3.0, {b: 1.0}, rnd, 4)
    H.light(k, (0, 0, 0), 46, k.limb('Light', k.life.pulse(.8, 1.2, 260), on=k.core, face=True), H.HALO)
    return k.finish()


# --------------------------------------------------------------------------- the Old God's flesh, and what the Reforged map's Naga cast
VOID3 = ((.62, .30, 1.0), (.85, .60, 1.0), (.25, .10, .60))
GOLD3 = ((1.0, .85, .45), (.75, 1.0, .95), (.30, .75, .80))
ARCANE3 = ((.75, .45, 1.0), (.70, .85, 1.0), (.30, .25, .95))
OLDEYE = A.DIR + 'NagaOldEye.blp'


def oldeye_picture():
    """the skin of an eye of N'Zoth, laid round a ball (its middle looks ahead): a slit of night in burning gold, veins on the white"""
    w, h = 256, 128
    vein, fine, ray = _web(11, 7, 61, .95), _web(30, 17, 62, .95), _noise(46, 1, 63)
    out = bytearray()
    for y in range(h):
        for x in range(w):
            u, v = (x + .5) / w, (y + .5) / h
            lo, la = (u - .5) * 2 * math.pi, (.5 - v) * math.pi
            dx, dy, dz = math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)
            t = math.degrees(math.acos(max(-1.0, min(1.0, dx))))
            a = math.atan2(dz, dy) / (2 * math.pi) % 1.0
            c = _mixc((214, 196, 158), (120, 44, 86), _s(38, 104, t))
            c = _mixc(c, (150, 26, 44), .85 * (1 - _s(.02, .13, vein(u, v))) * _s(34, 60, t))
            c = _mixc(c, (120, 20, 60), .55 * (1 - _s(.03, .16, fine(u, v))) * _s(40, 74, t))
            if t < 37:
                r = ray(a, 0)
                i = _mixc(_mixc((255, 236, 120), (255, 138, 24), _s(8, 27, t + 9 * (r - .5))), (116, 24, 40), _s(26, 36, t))
                c = _mixc(c, i, 1 - _s(33.5, 37, t))
                slit = math.hypot(math.degrees(math.asin(dy)) / 5.4, math.degrees(la) / 24.0)
                c = _mixc(c, (10, 2, 20), 1 - _s(.82, 1.08, slit))
                c = _mixc(c, (255, 250, 220), .9 * (1 - _s(2.0, 5.0, math.hypot(math.degrees(lo) - 9, math.degrees(la) - 15))))
            out += bytes(max(0, min(255, int(q))) for q in c) + b'\xff'
    return bytes(out), (w, h)


def outward(g, c):
    """turns the faces of a round body away from its middle"""
    if sum(KB.dot(v, sub(p, c)) for v, p in zip(g.N, g.P)) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-q for q in v) for v in g.N]
    return g


def oldeye(k, name, c, r, on, way=(1, 0, 0), up=UP, blink=5200, lid='arm', n=22, m=12, wide=(44, 25), open_=None):
    """an eye that looks along way, between two lids that blink; on: the bone that carries it"""
    k.wear('oldeye', OLDEYE)
    X = place(c, way, up)
    W = {on: 1.0}
    rows, uvs = [], []
    for i in range(n + 1):
        lo = 2 * math.pi * i / n - math.pi
        q = [math.pi * j / m - math.pi / 2 for j in range(m + 1)]
        rows.append([X(r * math.cos(p) * math.cos(lo), r * math.cos(p) * math.sin(lo), r * math.sin(p)) for p in q])
        uvs.append([(i / float(n), 1 - j / float(m)) for j in range(m + 1)])
    k.put('oldeye', outward(F.loft(rows, uvs, W, True, 80), c))
    side = N.way_(X, (0, 1, 0))
    for s in (1, -1):                                           # the lids turn about the corners of the eye
        ms = k.life.loop(blink)
        shut = wide[1] + 3
        keys = [(0, 0), (.44, 0), (.47, shut), (.50, 0), (.80, 0), (.825, shut * .8), (.85, 0), (1, 0)]
        b = k.limb('%sLid%s' % (name, 'A' if s > 0 else 'B'), KB.track(b'KGRT', [(int(blink * f), KB.turned(side, s * d)) for f, d in keys], 1, ms), *([open_] if open_ else []), at=c, on=on)
        rows, uvs = [], []
        N_ = 14
        for i in range(N_ + 1):
            a = math.pi * i / N_
            y, z = math.cos(a), math.sin(a) * s
            t0 = 1 / math.hypot(y / wide[0], z / wide[1])        # the almond between the lids
            col = []
            back = tuple((t0 + 13 + f * (112 - t0), q) for f, q in ((.25, 1.10), (.5, 1.08), (.75, 1.05), (1, 1.0)))    # close enough that the eye stays under it
            for t, q in ((t0, 1.01), (t0 - 1.5, 1.10), (t0 + 3, 1.18), (t0 + 13, 1.13)) + back:
                g = math.radians(t)
                col.append(X(r * q * math.cos(g), r * q * math.sin(g) * y, r * q * math.sin(g) * z))
            rows.append(col)
            uvs.append([A.uv(lid, .09 * (i / float(N_) - .5) + .31 * s, v) for v in (.60, .52, .44, .34, .26, .18, .11, .05)])      # its back, as large as on an arm
        k.put(N.HIDES[lid], outward(F.loft(rows, uvs, {b: 1.0}, False, 60), c))
    return X


def arm(k, name, c, deg, high, r, on, ms=3000, lag=.7, n=5, lean=.34, hook=.55, sway=6.0, strike=None, death=None, sides=9):
    """a tentacle that stands on c and leans to deg, its tip hooked; returns its line and bones"""
    o = polar(1, deg)
    P = lambda x, z: add(add(c, o, x), UP, z)
    line = Line([P(0, -10), P(-high * .05, high * .20), P(high * lean * .30, high * .52), P(high * lean, high * .82), P(high * (lean + hook * .42), high * .97), P(high * (lean + hook * .72), high * .86)], 64)
    bones = N.limbs(k, name, line, n, on, sway, ms, (-o[1], o[0], 0), strike=strike, death=death, lag=lag)
    N.bent(k, lambda t: N.tentacle(t, line, shape((0, r), (.35, r * .72), (.8, r * .36), (1, r * .06)), {bones[0]: 1.0}, out=lambda f: KB.cross(line.way(f), (-o[1], o[0], 0)), n=22, sides=sides), line, bones)
    return line, bones


def bubbleguard(n):
    """Bubble Protection: the bubbles that still float round a friend"""
    k = Fx('NagaBubbleGuard%d' % n, seqs(350, 3000, 350), sounds=[('SNDXDNBL', 'Death', 0)], motes=[bubbles('Bubbles', (0, 0, 20), 70, 9, 46, 1.2), spray('Pop', (0, 0, 60), 60, 60, 90, .5, (4.0, 8.0, 10.0), HIT, 180.0, 120.0)])
    L = k.life
    a = k.limb('Way', L.turning(4200))
    for i in range(n):
        c = add(polar(50, 120 * i), UP, 60 + 17 * (i - 1))
        b = k.limb('Bubble%d' % (i + 1), L.size([(0, .1), (.7, 1.18), (1, 1.0)], [(0, 1.0), (.5, 1.35), (1, 1.6)]), at=c, on=a)
        d = k.limb('Wobble%d' % (i + 1), L.hover(6, 1700 + 260 * i, i), at=c, on=b)
        e = k.limb('Turn%d' % (i + 1), L.turning(2300 + 300 * i, -1, KB.unit((.3, .2, 1))), at=c, on=d)
        with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)]):
            k.bubble(c, 25, {d: 1.0}, 16, 10)
            k.bubble(c, 23, {d: 1.0}, 12, 8)
        with k.veil([(0, 0.0), (1, .35)], [(0, .35), (1, 0.0)], .35):
            k.bubble(c, 22.5, {e: 1.0}, 12, 8, mat='skin')
        with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (.4, 0.0)]):
            N.pearl(k, c, 4.6, {d: 1.0}, None, 2.4, False)
    return k.finish()


def energy():
    """the Energy Shield of a Coral Gardener: living lightning on a film of water, a wreath of coral at its foot; it ends in a blast"""
    k = Fx('NagaEnergyShield', seqs(450, 2400, 900), sounds=[('SNDXAAMS', 'Birth', 5), ('SNDXAOLB', 'Death', 5)],
           motes=[trail('Sparks', STAR, 26, .9, (3.0, 5.5, 1.0), VOID3, (0, 0, 62), 90.0, 16.0, on={'Stand': [(0, 1.0)]}), trail('Burst', STAR, 330, .65, (8.0, 12.0, 2.0), VOID3, (0, 0, 62), 40.0, 190.0, on=HIT)])
    L, c, R = k.life, (0, 0, 62), 74.0
    a = k.limb('Shield', L.size([(0, .2), (.7, 1.08), (1, 1.0)], [(0, 1.0), (.16, .92), (.45, 1.75), (1, 1.9)]), at=c)
    b = k.limb('Turn', L.turning(5600, 1, KB.unit((.2, .1, 1))), at=c, on=a)
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (.5, 0.0)], tint=(1.0, .62, .85)):
        k.bubble(c, R, {a: 1.0}, 22, 13)
        k.bubble(c, R * .97, {a: 1.0}, 18, 10)
    with k.veil([(0, 0.0), (1, .5)], [(0, .5), (.5, 0.0)], .5, tint=(1.0, .45, .80)):
        k.bubble(c, R * .96, {b: 1.0}, 18, 10, mat='skin')
    rnd = random.Random(31)
    for i in range(9):                                          # lightning that creeps over the film
        d = KB.unit((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        s = KB.unit(KB.cross(d, (rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))))
        at_ = lambda g, q: tuple(m + q * (math.cos(g) * u + math.sin(g) * v) for m, u, v in zip(c, d, s))
        e = k.limb('Arc%d' % (i + 1), L.journey([(0, 0, 0), (0, 0, .1)], 520 + 130 * (i % 5), .11 * i, [(0, 0.0), (.04, 1.0), (.22, .7), (.27, 1.0), (.50, 0.0), (1, 0.0)], 16), L.turning(1900 + 310 * i, (-1) ** i, d), at=c, on=a)
        with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (.5, 0.0)], tint=(1.0, .75, 1.0)):
            for j in range(3):
                g0, g1 = .42 * j, .42 * (j + 1)
                NH.bolt(k, at_(g0, R * 1.01), at_(g1, R * 1.01), 3.2, {e: 1.0}, rnd, 3)
    f = k.limb('Wreath', L.size([(0, .05), (.8, 1.05), (1, 1.0)], [(0, 1.0), (.5, (1.2, 1.2, .1)), (1, .02)]))
    for i in range(8):
        N.coral(k, polar(62 + 4 * (i % 2), 45 * i + 8), 21 + 6 * (i % 3), {f: 1.0}, 300 + i, 2.4, polar(.4, 45 * i, 1), 2, 38.0, 5, ('polypviolet', 'polypred', 'polypgold')[i % 3])
    g = k.limb('Signs', L.turning(5200), on=f)
    with k.veil([(0, 0.0), (1, .8)], [(0, .8), (.6, 0.0)], .8, tint=(1.0, .60, 1.0)):
        H.runes(k, (0, 0, 7), 96, {g: 1.0})
    ring_(k, 'Blast', (0, 0, 14), 165, t0=.18, t1=.9, seq='death')
    return k.finish()


def orb():
    """Bubble Blast: a great drop of the sea with a pearl of light in it; it rises, hangs in the air and bursts where it falls"""
    k = Fx('NagaWaterOrb', seqs(700, 2400, 1200), sounds=[('SNDXDNBL', 'Birth', 10), ('SNDXACWD', 'Death', 0)],
           motes=[bubbles('Bubbles', (0, 0, -6), 30, 14, 12, .8, (1.5, 4.0, 5.0), {'Birth': [(.3, 1.0)], 'Stand': [(0, 1.0)]}), dict(trail('Drip', DROP, 9, .7, (3.0, 3.0, 2.0), SEA3, (0, 0, -26), 18.0, 6.0, (220, 200, 0)), fall=240.0),
                  spray('Hit', (0, 0, 0), 60, 520, 260, .9, (9.0, 18.0, 23.0), HIT, 72.0), mist('Mist', (0, 0, 10), 90, 160, 50, 1.0, (24.0, 46.0, 62.0), HIT)])
    L = k.life
    a = k.limb('Orb', L.size([(0, (.1, .1, .1)), (.55, (.95, .95, 1.25)), (.8, (1.10, 1.10, .90)), (1, 1.0)], [(0, 1.0), (.05, (1.4, 1.4, .3)), (.07, .01), (1, .01)]))
    b = k.limb('Wobble', L.pulse(.95, 1.05, 900), on=a)
    d, e = k.limb('Skin1', L.turning(3100, 1, KB.unit((.3, .2, 1))), on=b), k.limb('Skin2', L.turning(2300, -1, KB.unit((-.4, .1, 1))), on=b)
    k.bubble((0, 0, 0), 38, {b: 1.0}, 22, 13)
    k.bubble((0, 0, 0), 36.5, {b: 1.0}, 18, 10)
    k.bubble((0, 0, 0), 35, {d: 1.0}, 18, 10, mat='skin')
    k.bubble((0, 0, 0), 30, {e: 1.0}, 16, 9, mat='skin')
    N.ball(k, (0, 0, 0), 8.5, {b: 1.0}, 'pearl', 12, 8)
    H.light(k, (0, 0, 0), 52, k.limb('Light', L.pulse(.85, 1.12, 800), on=b, face=True), H.HALO)
    for i in range(2):                                          # a girdle of foam winds round it
        g = k.limb('Girdle%d' % (i + 1), L.turning(1500 + 500 * i, (-1) ** i, KB.unit((.35 * (-1) ** i, .3, 1))), on=b)
        with k.veil(loop=(1800, [(0, .5), (.5, .85), (1, .5)])):
            k.lathe('froth', (0, 0, 0), [(37.5, -7, 0.0), (40.5, 0, .5), (37.5, 7, 1.0)], {g: 1.0}, 24, 2)
    splash(k, 'Hit1', (0, 0, -8), 104, 118, t1=.66, n=26, times=3, seq='death')
    splash(k, 'Hit2', (0, 0, -8), 62, 150, t0=.04, t1=.70, n=18, times=2, seed=5, seq='death')
    ring_(k, 'HitRing', (0, 0, 0), 235, t0=.02, t1=.72, seq='death')
    ring_(k, 'HitPatch', (0, 0, -4), 150, t0=.04, t1=1.0, seq='death', cell='patch', low=.4)
    return k.finish()


def healtide():
    """Ocean Healing: a wide eddy of light, open shells with pearls in it, drops of gold rise"""
    k = Fx('NagaHealTide', seqs(800, 3000, 1300), sounds=[('SNDXAHBL', 'Birth', 10), ('SNDXDNBL', 'Birth', 40)],
           motes=[dict(trail('Drops', STAR, 90, 2.0, (4.0, 9.0, 2.0), GOLD3, (0, 0, 10), 980.0, 70.0, (0, 255, 0), on={'Birth': [(.4, 1.0)], 'Stand': [(0, 1.0)]}), cone=8.0), bubbles('Bubbles', (0, 0, 10), 940, 60, 60, 1.6, (2.0, 6.0, 8.0), {'Birth': [(.3, 1.0)], 'Stand': [(0, 1.0)]}),
                  spray('Spray', (0, 0, 14), 860, 60, 130, .8, (6.0, 13.0, 17.0), {'Birth': [(0, 3.0), (.4, 1.0)], 'Stand': [(0, 1.0)]}, 20.0, 280.0)])
    L = k.life
    a = k.limb('Sea', L.size([(0, (.12, .12, 1)), (.8, (1.04, 1.04, 1)), (1, 1.0)], [(0, 1.0), (1, (.6, .6, 1))]))
    b, d = k.limb('Eddy', L.turning(9000), on=a), k.limb('Eddy2', L.turning(6200, -1), on=a)
    with k.veil([(0, 0.0), (1, .95)], [(0, .95), (1, 0.0)], .95):
        k.sheet((0, 0, 6), 640, {a: 1.0})
    with k.veil([(0, 0.0), (1, .8)], [(0, .8), (1, 0.0)], .8, tint=(1.0, .95, .70)):
        k.lathe('froth', (0, 0, 0), [(596, 9, 0.0), (560, 16, .5), (520, 11, 1.0)], {b: 1.0}, 48, 8)
        k.lathe('froth', (0, 0, 0), [(330, 9, 0.0), (306, 14, .5), (280, 10, 1.0)], {d: 1.0}, 36, 5)
        H.runes(k, (0, 0, 13), 440, {b: 1.0})
        H.runes(k, (0, 0, 15), 220, {d: 1.0})
    for i in range(7):                                          # shells with a pearl of light
        c = polar(0 if not i else 370, 60 * i + 15, 6)
        q = k.limb('Shell%d' % (i + 1), L.size([(.15 + .05 * i, .02), (.45 + .05 * i, 1.12), (.55 + .05 * i, 1.0)], [(0, 1.0), (.6, .02), (1, .02)]), at=c, on=a)
        s = 1.5 if not i else 1.0
        X = inner(place(c, polar(1, 60 * i + 195)), (0, 0, 0), 0, s)
        W = {q: 1.0}
        N.valve(k, X, 62, 48, 13, W, 5, .16, 'nacre', 'ivory', per=4, n=4)
        t = k.limb('Lid%d' % (i + 1), L.lean(N.way_(X, (0, 1, 0)), [(0, 0)], None, 0.0), at=X(-22, 0, 8), on=q)
        N.valve(k, inner(X, (-20, 0, 12), 0, 1.0, -64), 62, 48, 13, {t: 1.0}, 5, .16, 'nacre', 'ivory', per=4, n=4)
        N.pearl(k, X(0, 0, 13), 9.0 * s, W, None, 3.4, True)
        f = k.limb('Spring%d' % (i + 1), KB.track(b'KGSC', [(int(1600 * g_), (1, 1, z)) for g_, z in ((0, .7), (.3, 1.15), (.6, .8), (1, .7))], 1, L.loop(1600)), at=c, on=q)
        with k.veil([(0, 0.0), (.6, 0.0), (1, .85)], [(0, .85), (.5, 0.0)], .85):
            k.lathe('crown', c, [(22 * s, 6, 1.0), (28 * s, 26 * s, .60), (38 * s, 44 * s, .28), (54 * s, 52 * s, 0.0)], {f: 1.0}, 14, 1, wild=.12, seed=40 + i)
    with k.veil([(0, 0.0), (1, .55)], [(0, .55), (.6, 0.0)], .55, tint=(1.0, .95, .75)):
        for i in range(6):
            H.beam(k, polar(330, 60 * i + 45, 4), 300, 34, {b if i % 2 else d: 1.0}, 2, 58)
    return k.finish()


def nzoth():
    """the Touch of N'Zoth: a dark eddy opens for two seconds and an eye looks out of it; then the arms of the Old God strike"""
    k = Fx('NagaTouch', seqs(2000, 300, 1500), sounds=[('SNDXAEBA', 'Birth', 20), ('SNDXANMO', 'Death', 0), ('SNDXACWD', 'Death', 260)],
           motes=[dict(mist('Dark', (0, 0, 20), 520, 60, 40, 1.6, (40.0, 90.0, 120.0)), colours=((.20, .08, .30), (.28, .10, .42), (.10, .04, .18)), alpha=(0, 190, 0), filter=0, on={'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}),
                  trail('Souls', STAR, 80, 1.1, (5.0, 9.0, 2.0), VOID3, (0, 0, 14), 620.0, 90.0, (0, 255, 0), on={'Birth': [(0, 1.0)], 'Stand': [(0, 1.0)]}), trail('Burst', STAR, 700, .8, (11.0, 17.0, 3.0), VOID3, (0, 0, 30), 300.0, 260.0, on={'Death': [(0, 0.0), (.16, 1.0), (.26, 0.0)]}),
                  dict(spray('Black', (0, 0, 20), 300, 420, 300, 1.0, (14.0, 28.0, 36.0), {'Death': [(0, 0.0), (.16, 1.0), (.26, 0.0)]}, 60.0, 420.0), colours=((.45, .25, .70), (.60, .40, .90), (.20, .10, .35)))])
    L = k.life
    a = k.limb('Rift', L.size([(0, (.10, .10, 1)), (.55, (.80, .80, 1)), (1, 1.0)], [(0, 1.0), (.18, (1.12, 1.12, 1)), (.6, 1.0), (1, (.2, .2, 1))]))
    b, d = k.limb('Whirl', L.turning(2600, -1), on=a), k.limb('Whirl2', L.turning(4100, -1), on=a)
    with k.veil([(0, 0.0), (.3, 1.0)], [(0, 1.0), (.5, 1.0), (1, 0.0)], tint=(.95, .22, .46)):      # blue, green, red
        rows, uvs = [], []
        R = ((330, 10), (270, 20), (205, 24), (140, 18), (85, 11), (40, 7), (5, 5))
        for i in range(33):
            rows.append([polar(r, 11.25 * i, z) for r, z in R])
            uvs.append([(2.6 * math.log(350.0 / (r + 14)), 4 * i / 32.0 + 1.6 * math.log(350.0 / (r + 14))) for r, z in R])
        k.put('swirl', F.loft(rows, uvs, {b: 1.0}, False, 80))
        k.lathe('froth', (0, 0, 0), [(352, 7, 0.0), (318, 20, .5), (276, 16, 1.0)], {d: 1.0}, 36, 5)
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (.5, 0.0)], tint=(1.0, .35, .85)):
        H.runes(k, (0, 0, 26), 235, {d: 1.0})
    e = k.limb('Eye', L.move([(0, (0, 0, -90)), (.35, (0, 0, -90)), (.62, (0, 0, 6)), (.70, (0, 0, 0))], [(0, (0, 0, 0)), (.55, (0, 0, -8)), (.85, (0, 0, -120)), (1, (0, 0, -140))]), at=(0, 0, 0), on=a)
    oldeye(k, 'Eye', (0, 0, 6), 50, e, (.55, 0, .83), (-.83, 0, .55), 2300, 'arm')
    for i in range(7):                                          # the arms break out at its rim and slam
        deg = 360.0 * i / 7 + 12
        c = polar(205, deg, 4)
        s = .90 + .18 * ((i * 3) % 4) / 3
        up = L.move([(0, (0, 0, -330)), (.62 + .03 * i, (0, 0, -330)), (1, (0, 0, -235))], [(0, (0, 0, -235)), (.13, (0, 0, 10)), (.55, (0, 0, 0)), (1, (0, 0, -340))], (0, 0, -235))
        o = polar(1, deg)
        lean = L.lean((-o[1], o[0], 0), None, [(0, 0), (.12, -16), (.20, 34), (.30, 26), (.60, 20), (1, 6)])
        q = k.limb('Root%d' % (i + 1), up, lean, at=c, on=0)
        arm(k, 'Arm%d_' % (i + 1), c, deg + (180 if i % 2 else 0), 285 * s, 21 * s, q, 1500 + 140 * i, .8, 4, .20, .60, 5.0)
    ring_(k, 'Blow', (0, 0, 34), 430, t0=.14, t1=.62, seq='death')
    with k.veil(None, [(0, 0.0), (.14, 0.0), (.17, 1.0), (.42, 0.0), (1, 0.0)], 0.0, tint=(1.0, .40, .80)):
        f = k.limb('Flash', L.size(None, [(0, .1), (.14, .2), (.40, 1.0), (1, 1.05)], .1))
        k.lathe('surge', (0, 0, 0), [(330, 4, 1.0), (372, 40, .60), (398, 86, .20), (404, 112, 0.0)], {f: 1.0}, 34, 3, 'face', wild=.12)
    return k.finish()


def gripped():
    """arms of the Old God hold a building or an engine down"""
    k = Fx('NagaGripped', seqs(500, 2600, 700), sounds=[('SNDXAEBA', 'Birth', 10)], motes=[trail('Souls', STAR, 26, 1.1, (4.0, 7.0, 2.0), VOID3, (0, 0, 20), 170.0, 60.0, (0, 255, 0), on={'Stand': [(0, 1.0)]})])
    L = k.life
    a = k.limb('Hold', L.size([(0, (1, 1, .02)), (1, 1.0)], [(0, 1.0), (1, (1, 1, .02))]))
    for i in range(5):
        deg = 72 * i + 10
        arm(k, 'Arm%d_' % (i + 1), polar(104, deg, 0), deg + 180, 150 + 18 * (i % 2), 13, a, 1500 + 160 * i, .8, 4, .36, .75, 5.0, sides=8)
    b = k.limb('Whirl', L.turning(3600, -1), on=a)
    with k.veil([(0, 0.0), (1, .8)], [(0, .8), (1, 0.0)], .8, tint=(1.0, .35, .85)):
        H.runes(k, (0, 0, 10), 128, {b: 1.0})
        k.lathe('froth', (0, 0, 0), [(142, 6, 0.0), (116, 14, .5), (92, 9, 1.0)], {b: 1.0}, 26, 4)
    return k.finish()


def judgment():
    """the Judgment of the Queen: arcane lightning strikes out of the sky"""
    k = Fx('NagaJudgment', seqs(1000), sounds=[('SNDXAOLB', 'Birth', 5), ('UBRxTHND', 'Birth', 20)], motes=[trail('Burst', STAR, 520, .7, (9.0, 14.0, 2.0), ARCANE3, (0, 0, 12), 40.0, 260.0, on=ONCE), dict(mist('Smoke', (0, 0, 16), 90, 120, 60, 1.0, (24.0, 52.0, 70.0)), colours=((.45, .30, .65), (.60, .50, .85), (.25, .20, .40)))])
    L, rnd = k.life, random.Random(52)
    for i, (x, y, w, ks) in enumerate(((0, 0, 26, ((0, 1.0), (.10, .5), (.14, 1.0), (.30, 0.0))), (60, 40, 18, ((0, 0.0), (.07, 0.0), (.08, 1.0), (.20, .4), (.23, 1.0), (.40, 0.0))), (-70, 20, 15, ((0, 0.0), (.15, 0.0), (.16, 1.0), (.27, 0.0))))):
        b = k.limb('Bolt%d' % (i + 1), at=(0, 0, 0))
        with k.veil(list(ks) + [(1, 0.0)], tint=(1.0, .72, .95)):
            NH.bolt(k, (0, 0, 4), (x, y, 980), w, {b: 1.0}, rnd, 11)
            NH.bolt(k, (0, 0, 4), (x * 1.6, y - 60, 980), w * .5, {b: 1.0}, rnd, 9)
            for q in range(3):
                z = 240 + 210 * q
                NH.bolt(k, (x * z / 980.0, y * z / 980.0, z), add(polar(110 + 30 * q, 120 * q + 70 * i), UP, z - 130), w * .34, {b: 1.0}, rnd, 4)
    with k.veil([(0, 1.0), (.12, .8), (.45, 0.0), (1, 0.0)], tint=(1.0, .60, .90)):
        b = k.limb('Shaft', L.size([(0, 1.0), (.45, (.3, .3, 1)), (1, (.1, .1, 1))]))
        H.beam(k, (0, 0, 0), 900, 60, {b: 1.0}, 3, 40)
        H.light(k, (0, 0, 26), 190, k.limb('Flash', L.size([(0, .5), (.08, 1.0), (.5, .2), (1, .05)]), at=(0, 0, 26), face=True), H.HALO, 'aura')
        c = k.limb('Signs', L.size([(0, (.3, .3, 1)), (.2, (1, 1, 1)), (1, (1.15, 1.15, 1))]))
        H.runes(k, (0, 0, 9), 150, {c: 1.0})
    ring_(k, 'Ring', (0, 0, 12), 210, t0=.02, t1=.6)
    s = k.limb('Shards', L.size([(0, .05), (.08, 1.1), (.16, 1.0), (.55, 1.0), (1, (.9, .9, .02))]))
    with k.veil(tint=(1.0, .60, .85)):
        shards(k, {s: 1.0}, 9, 26, 46, 0, 360, 60, 17, .66)
    return k.finish()


def retribution():
    """Retribution: the blows a Waverider has taken circle her as a belt of storm water; it breaks loose at the end"""
    k = Fx('NagaRetribution', seqs(350, 2400, 700), sounds=[('SNDXAAMS', 'Birth', 5)], motes=[trail('Sparks', STAR, 30, .8, (3.0, 5.0, 1.0), SEA3, (0, 0, 66), 130.0, 20.0, (0, 240, 0), on={'Stand': [(0, 1.0)]}), spray('Spray', (0, 0, 60), 110, 26, 60, .7, (4.0, 8.0, 10.0), {'Stand': [(0, 1.0)]}, 80.0, 180.0)])
    L, c = k.life, (0, 0, 66)
    a = k.limb('Belt', L.size([(0, .2), (1, 1.0)], [(0, 1.0), (1, (2.4, 2.4, .6))]), at=c)
    for i, (r, z, ms, way) in enumerate(((66, -20, 1700, 1), (74, 6, 1300, -1), (62, 34, 2100, 1))):
        b = k.limb('Band%d' % (i + 1), L.turning(ms, way, KB.unit((.16 * way, .12, 1))), at=c, on=a)
        with k.veil([(0, 0.0), (1, .9)], [(0, .9), (1, 0.0)], .9):
            k.lathe('froth', c, [(r * .95, z - 13, 0.0), (r * 1.03, z, .5), (r * .95, z + 13, 1.0)], {b: 1.0}, 26, 2)
        for j in range(3):                                      # drops as hard as glass ride on it
            p = add(add(c, polar(r * 1.05, 120 * j + 40 * i)), UP, z)
            H.gem(k, add(p, polar(1, 120 * j + 40 * i + 90), -13), add(p, polar(1, 120 * j + 40 * i + 90), 15), 5.6, {b: 1.0}, 70 + 3 * i + j, 6, .45, mat='frost')
    rnd = random.Random(33)
    for i in range(5):
        e = k.limb('Arc%d' % (i + 1), L.journey([(0, 0, 0), (0, 0, .1)], 430 + 110 * i, .17 * i, [(0, 0.0), (.05, 1.0), (.3, .6), (.45, 0.0), (1, 0.0)], 14), at=c, on=a)
        g = 72 * i + 10
        NH.bolt(k, add(add(c, polar(68, g)), UP, -26), add(add(c, polar(68, g + 38)), UP, 34), 3.4, {e: 1.0}, rnd, 4)
    return k.finish()


def daze():
    """Confusion: an eddy of dark thoughts over the head, small eyes circle in it"""
    k = Fx('NagaConfusion', seqs(300, 2000, 300), motes=[trail('Thoughts', STAR, 16, .9, (3.0, 5.5, 1.0), VOID3, (0, 0, 16), 34.0, 14.0, (0, 230, 0), on={'Stand': [(0, 1.0)]})])
    L, c = k.life, (0, 0, 14)
    a = k.limb('Eddy', L.size([(0, .1), (.8, 1.1), (1, 1.0)], [(0, 1.0), (1, .1)]), at=c)
    b, d = k.limb('Turn', L.turning(1100, -1), at=c, on=a), k.limb('Turn2', L.turning(1700, -1), at=c, on=a)
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)], tint=(1.0, .35, .75)):
        rows, uvs = [], []
        for i in range(17):
            rows.append([add(polar(r, 22.5 * i), UP, z) for r, z in ((30, 20), (22, 14), (13, 9), (5, 5), (1, 0))])
            uvs.append([(q, 2 * i / 16.0 + q) for q in (0, .35, .75, 1.2, 1.7)])
        k.put('swirl', F.loft(rows, uvs, {b: 1.0}, False, 80))
        k.lathe('froth', (0, 0, 0), [(36, 18, 0.0), (30, 22, .5), (23, 17, 1.0)], {d: 1.0}, 20, 2)
    for i in range(3):
        p = add(polar(33, 120 * i), UP, 24)
        e = k.limb('Orbit%d' % (i + 1), L.hover(3, 700 + 90 * i, 2 * i), at=p, on=d)
        oldeye(k, 'Eye%d' % (i + 1), p, 8.4, e, KB.unit(add(polar(.8, 120 * i), UP, .6)), KB.unit(add(polar(-.6, 120 * i), UP, .8)), 1300 + 270 * i, 'arm', 12, 8)
    return k.finish()


def counter():
    """a spell is eaten: an eye of the deep flares up where it was spoken"""
    k = Fx('NagaSpellEaten', seqs(1100), sounds=[('SNDXAOLB', 'Birth', 5)], motes=[trail('Burst', STAR, 360, .8, (7.0, 11.0, 2.0), VOID3, (0, 0, 60), 30.0, 170.0, on=ONCE)])
    L, c, rnd = k.life, (0, 0, 74), random.Random(43)
    a = k.limb('Eye', L.size([(0, .1), (.12, 1.15), (.20, 1.0), (.55, 1.0), (.75, .1), (1, .02)]), at=c, face=True)
    k.wear('oldeye', OLDEYE)
    o = [(1.35 * 27 * math.cos(t), 27 * math.sin(t) * abs(math.sin(t)) ** .25) for t in (2 * math.pi * i / 24 for i in range(24))]
    H.plate(k, 'oldeye', place(c, (1, 0, 0)), o, {a: 1.0}, lambda y, z: (.5 + y / 27.0 * .115, .5 - z / 27.0 * .21), (0, 0))
    with k.veil([(0, 0.0), (.10, 1.0), (.5, .8), (.8, 0.0), (1, 0.0)], tint=(1.0, .45, .90)):
        for i in range(9):
            e = k.limb('Arc%d' % (i + 1), L.size([(0, .1), (.10 + .02 * i, 1.0), (.5, 1.1), (1, .5)]), at=c)
            d = KB.unit((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, .8)))
            NH.bolt(k, add(c, d, 26), add(c, d, 96), 6.0, {e: 1.0}, rnd, 5)
        b = k.limb('Signs', L.size([(0, (.2, .2, 1)), (.3, 1.0), (1, (1.2, 1.2, 1))]))
        H.runes(k, (0, 0, 9), 118, {b: 1.0})
    return k.finish()


def hung(d, point, limb):
    """the model with its attachment point hanging on a limb"""
    import mdxdown as M
    ch = [[t, bytearray(b)] for t, b in M._chunks(d)]
    named = lambda b, o: bytes(b[o + 4:o + 84]).split(b'\0')[0].decode('latin1')
    where = {named(b, o): (b, o) for t, b in ch if t in (b'BONE', b'ATCH') for o in M._node_offsets(t, bytes(b))}
    b, o = where[point]
    struct.pack_into('<i', b, o + 88, struct.unpack_from('<i', where[limb][0], where[limb][1] + 84)[0])
    return b'MDLX' + b''.join(M._chunk(t, bytes(b)) for t, b in ch)


def lift():
    """the Geyser of a Siren: a column of water carries an enemy into the air. The art of a Cyclone buff: the game hangs the
    enemy on the point 'Sprite First Ref', which rises with the water and turns"""
    k = Fx('NagaGeyserLift', seqs(450, 2000, 700), {'Sprite First Ref': (0, 0, 0)}, [('SNDXACWD', 'Birth', 10), ('SNDXDNBL', 'Death', 0)],
           motes=[spray('Spray', (0, 0, 190), 60, 90, 120, .9, (6.0, 13.0, 17.0), {'Birth': [(.4, 1.0)], 'Stand': [(0, 1.0)]}, 60.0, 300.0), mist('Mist', (0, 0, 20), 120, 26, 30, 1.0, (20.0, 40.0, 54.0), {'Stand': [(0, 1.0)]}), bubbles('Bubbles', (0, 0, 20), 60, 16, 180, 1.0, (2.0, 5.0, 6.0))])
    L = k.life
    a = k.limb('Geyser', L.size([(0, (.6, .6, .02)), (.7, (1.05, 1.05, 1.12)), (1, 1.0)], [(0, 1.0), (.5, (1.1, 1.1, .5)), (1, (1.2, 1.2, .02))]))
    p = k.limb('Pulse', KB.track(b'KGSC', [(int(1000 * f), (1, 1, z)) for f, z in ((0, .96), (.3, 1.05), (.6, .98), (1, .96))], 1, L.loop(1000)), on=a)
    column(k, 'Column', (0, 0, 0), 205, 33, p, {}, {'birth': [(0, 0.0), (.4, 1.0)], 'death': [(0, 1.0), (.7, 0.0)]}, 14, 2.9)
    b = k.limb('Foot', L.turning(2400), on=a)
    with k.veil([(0, 0.0), (1, 1.0)], [(0, 1.0), (1, 0.0)]):
        k.lathe('crown', (0, 0, 0), [(58, 2, .95), (46, 20, .60), (52, 46, .28), (74, 62, 0.0)], {b: 1.0}, 20, 2, wild=.12)
        k.lathe('froth', (0, 0, 0), [(118, 6, 0.0), (88, 13, .5), (58, 11, 1.0)], {b: 1.0}, 24, 3)
        k.sheet((0, 0, 5), 170, {a: 1.0})
    for i in range(2):                                          # ropes of foam wind up
        t = k.limb('Rope%d' % (i + 1), L.turning(900 + 150 * i), on=p)
        rows, uvs = [], []
        for j in range(23):
            f = j / 22.0
            o, r, z, m = polar(1, 180 * i + 520 * f), 35 + 6 * math.sin(3 * f), 196 * f, math.sin(math.pi * min(1, .06 + f)) ** .5
            rows.append([add(add((0, 0, z - 9 * m), o, r), UP, 0), add((0, 0, z), o, r + 4), add((0, 0, z + 9 * m), o, r + 1)])
            uvs.append([uv('froth', f, 0), uv('froth', f, .5), uv('froth', f, 1)])
        with k.veil([(0, 0.0), (1, .95)], [(0, .95), (.7, 0.0)], .95):
            k.put('film', F.loft(rows, uvs, {t: 1.0}, False, 80))
    up = k.limb('Rise', L.move([(0, (0, 0, 0)), (1, (0, 0, 190))], [(0, (0, 0, 190)), (.75, (0, 0, 0))], (0, 0, 190)))
    sway = k.limb('Sway', L.hover(14, 1700), on=up)
    k.limb('Whirl', L.turning(1500), on=sway)
    return hung(k.finish(), 'Sprite First Ref', 'Whirl')


def queenbolt():
    """what Queen Azshara throws: a star of arcane light between three crescents of gold"""
    k = missile('NagaQueenBolt', ('SNDXMSML', 'SNDXMSMH'), [trail('Light', GLOW2, 80, .5, (17.0, 10.0, 2.0), ARCANE3, (-8, 0, 0)), trail('Stars', STAR, 44, .8, (5.0, 8.0, 1.0), ARCANE3, (-8, 0, 0), 14.0, 24.0), trail('Hit', STAR, 280, .6, (10.0, 13.0, 2.0), ARCANE3, speed=170.0, on=HIT)], 46, wet=False)
    s = k.limb('Turn', k.life.turning(700, 1, (1, 0, 0)), on=k.core)
    H.gem(k, (-3, 0, 0), (17, 0, 0), 6.4, {s: 1.0}, 81, 6, .5, mat='frost')
    H.gem(k, (-3, 0, 0), (-15, 0, 0), 6.4, {s: 1.0}, 82, 6, .5, mat='frost')
    for i in range(3):
        a = math.radians(120 * i)
        y, z = math.cos(a), math.sin(a)
        q = [(-16 + 30 * f, y * (6 + 11 * math.sin(math.pi * (.15 + .75 * f))), z * (6 + 11 * math.sin(math.pi * (.15 + .75 * f)))) for f in (j / 8.0 for j in range(9))]
        N.rod(k, q, shape((0, .3), (.4, 1.7), (1, .2)), {s: 1.0}, 'gilt', 10, 6, ends=False)
    H.light(k, (0, 0, 0), 50, k.limb('Light', k.life.pulse(.85, 1.15, 460), on=k.core, face=True), H.WELL)
    H.light(k, (0, 0, 0), 26, k.limb('Light2', k.life.pulse(1.1, .85, 460), on=k.core, face=True), H.HALO)
    return k.finish()


def mindbolt():
    """what a Mind Flayer thinks at its victims: a knot of black arms round a burning eye"""
    k = missile('NagaMindBolt', ('SNDXMSNL', 'SNDXAEBA'), [dict(trail('Smoke', DUST, 60, .7, (14.0, 24.0, 30.0), ((.20, .08, .30), (.26, .10, .40), (.08, .03, .14)), (-8, 0, 0), 6.0, 12.0, (210, 150, 0)), filter=0), trail('Souls', STAR, 40, .7, (4.0, 7.0, 1.0), VOID3, (-8, 0, 0), 12.0, 24.0), trail('Hit', STAR, 240, .6, (8.0, 12.0, 2.0), VOID3, speed=150.0, on=HIT)], 42, wet=False)
    oldeye(k, 'Eye', (3, 0, 0), 9.6, k.core, (1, 0, 0), UP, 900, 'arm', 14, 9)
    for i in range(6):
        a = math.radians(60 * i + 15)
        y, z = math.cos(a), math.sin(a)
        line = Line([(1, y * 7, z * 7), (-9, y * 12, z * 12), (-22, y * 10, z * 10), (-36, y * 13, z * 13), (-46, y * 9, z * 9)])
        bones = N.limbs(k, 'Arm%d_' % (i + 1), line, 3, k.core, 12.0, 420 + 40 * i, (0, -z, y), lag=1.2)
        N.bent(k, lambda t, line=line, bones=bones, y=y, z=z: N.tentacle(t, line, shape((0, 3.2), (.5, 2.2), (1, .2)), {bones[0]: 1.0}, out=(0, y, z), n=9, sides=6), line, bones)
    H.light(k, (0, 0, 0), 38, k.limb('Light', k.life.pulse(.85, 1.15, 420), on=k.core, face=True), H.WELL)
    return k.finish()


MAKERS = {'flood': flood_sheet, 'wake': wake, 'splash': splash_, 'pool': pool_, 'tidestone': lambda: pool_(True), 'puddle': puddle, 'geyser': geyser, 'wave': wave,
          'ring': ring, 'storm': storm, 'shield': shield, 'shackles': shackles, 'spine': spine, 'spinehit': spinehit,
          'spinestuck': spinestuck, 'spineburst': spineburst, 'lash': lash, 'collapse': collapse, 'sirenbolt': sirenbolt, 'witchbolt': witchbolt, 'turtleshot': turtleshot,
          'vasharrow': vasharrow, 'guardianbolt': guardianbolt, 'voltbolt': voltbolt,
          'guard1': lambda: bubbleguard(1), 'guard2': lambda: bubbleguard(2), 'guard3': lambda: bubbleguard(3), 'energy': energy, 'orb': orb, 'healtide': healtide, 'nzoth': nzoth, 'gripped': gripped,
          'judgment': judgment, 'retribution': retribution, 'daze': daze, 'counter': counter, 'lift': lift, 'queenbolt': queenbolt, 'mindbolt': mindbolt}


def effect(key):
    return MAKERS[key]()
