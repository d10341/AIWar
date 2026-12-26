"""The shapes the Naga buildings (ng_halls.py) are put together from: serpents, tentacles, scallops, nautilus shells, clams,
pearls, corals, roofs of shells between curling horns, tridents, bronze boilers and pipes, cages, chains and the parts of
drowned ships. The plain architecture (stages, stairs, columns, arcades, water, banners) is that of hb_kit.py, of which this
module holds a copy of its own that paints with ng_art.py.

Everything is made in the units of the game (scale 1.0), the front towards +x, the ground at z 0."""
import importlib.util
import math
import os
import random

import forge as F
import kitbash as KB
import ng_art as A
import vd_kit as K
from vd_kit import UP, Line, add, dist, fn, mix, polar, shape, spot, sub, wave

HERE = os.path.dirname(os.path.abspath(__file__))


def _copy(name, **swap):
    """a second copy of a module of the Highborne that works with other pictures"""
    spec = importlib.util.spec_from_file_location('ng_' + name, os.path.join(HERE, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for n, v in swap.items():
        assert hasattr(m, n), (name, n)
        setattr(m, n, v)
    return m


H = _copy('hb_kit', A=A, ASHLAR=A.DEEP, RUNES=A.WHIRL, FLOW=A.WATER)
H.SPAN.update(stone=128.0, ashlar=112.0, roof=64.0, water=96.0)
H.PARTS.update(gore=8, bay=8, shaft=16, frieze=24, lotus=32, steps=16, gold=16, rib=8, awning=16, panel=16, cord=64, scales=16, arm=64, goreviolet=4, gorecoral=4, scalesred=8, scalesviolet=8, bronze=8, polypred=4, polypviolet=4, polypgold=4)
TONE = {'teal': ('trim', 'gore', 8), 'violet': ('shells', 'goreviolet', 4), 'coral': ('shells', 'gorecoral', 4)}     # the roofs: material, strip, gores in it
HIDES = {'scales': 'trim', 'arm': 'trim', 'rib': 'trimc', 'scalesred': 'shells', 'scalesviolet': 'shells', 'polypred': 'shells', 'polypviolet': 'shells', 'polypgold': 'shells', 'bronze': 'shells'}
H.SHINE.update(pearl=H.HALO, aqua=H.WELL, violet=H.HALO, egg=H.LAMP)
_one = H.skinned


def skinned(k, g, W, region='alabaster', mat='work', m=None):
    """hb_kit.skinned for things that bend: W may be a function of the place"""
    if not callable(W):
        return _one(k, g, W, region, mat, m)
    t = H.Tray()
    _one(t, g, {}, region, mat, m)
    for q in t.parts:
        q.W = [dict(W(p)) for p in q.P]
        k.put(mat, q)


H.skinned = skinned
at, way, circle, arc, box, moved = H.at, H.way, H.circle, H.arc, H.box, H.moved
Tray, gild, ball = H.Tray, H.gild, H.ball


class Keep(H.Tray):
    """a tray that remembers what everything on it is made of"""

    def __init__(self, k=None):
        H.Tray.__init__(self)
        self.kept, self.k = [], k

    def put(self, mat, *gs):
        for g in gs:
            self.kept.append((mat, g))
            self.parts.append(g)

    def __getattr__(self, name):
        return getattr(self.__dict__['k'], name)


class Kit(H.Kit):
    """a building of the Naga"""

    def wear(self, name, path, two=0x0, kind=0):
        """a picture that only this building shows: what is put under `name` wears it. kind 1: its holes stay open"""
        if name not in self.ORDER:
            self.ORDER = (name,) + tuple(self.ORDER)
        self.__dict__.setdefault('worn', {})[name] = (path, two, kind)

    def material(self, name):
        b = self.b
        T = lambda p: b.texture(p, 0, 3)
        if name in self.__dict__.get('worn', {}):
            path, two, kind = self.worn[name]
            return b.material((kind, two, T(path)))
        own = {
            'shells': lambda: b.material((0, 0x0, T(A.GORES)), (3, 0x1, T(A.GORES_G))),
            'sails': lambda: b.material((0, 0x10, T(A.GORES)), (3, 0x11, T(A.GORES_G))),
            'bolt': lambda: b.material((3, 0x11, T(A.LIGHT))),
            'foam': lambda: b.material((3, 0x11, T(A.WHIRL), -1, .55)),
            'veil': lambda: b.material((3, 0x11, T(A.WATER), b.flow(1, 0, 23000), .28), (3, 0x11, T(A.WATER), b.flow(-1, 1, 15000), .22)),
        }
        return own[name]() if name in own else H.Kit.material(self, name)

    ORDER = ('shells', 'sails') + H.Kit.ORDER[:H.Kit.ORDER.index('beam')] + ('veil', 'foam', 'bolt') + H.Kit.ORDER[H.Kit.ORDER.index('beam'):]


# --------------------------------------------------------------------------- places and surfaces
def place(c, forward, up=UP, size=1.0):
    """a place that looks any way: X(forwards, to its left, up)"""
    f = KB.unit(forward)
    l = KB.unit(KB.cross(up, f))
    u = KB.cross(f, l)
    return lambda x, y, z=0.0: tuple(c[i] + size * (f[i] * x + l[i] * y + u[i] * z) for i in range(3))


def inner(X, c=(0.0, 0.0, 0.0), deg=0.0, size=1.0, pitch=0.0):
    """a place within the place X, turned by deg and leaning back by pitch"""
    a, p = math.radians(deg), math.radians(pitch)
    ca, sa, cp, sp = math.cos(a), math.sin(a), math.cos(p), math.sin(p)

    def Y(x, y, z=0.0):
        x, z = x * cp - z * sp, x * sp + z * cp
        return X(c[0] + size * (x * ca - y * sa), c[1] + size * (x * sa + y * ca), c[2] + size * z)
    return Y


def folded(k, mat, g, region):
    """a region that is not as wide as its page, laid again and again along a shape whose u runs over 1 (its points must
    lie on the whole numbers)"""
    key, P, N, UV, W, T = {}, [], [], [], [], []
    for t in g.T:
        s = math.floor(min(g.UV[i][0] for i in t) + 1e-4)
        q = []
        for i in t:
            if (i, s) not in key:
                key[(i, s)] = len(P)
                P.append(g.P[i])
                N.append(g.N[i])
                W.append(g.W[i])
                UV.append(A.uv(region, min(1.0, max(0.0, g.UV[i][0] - s)), g.UV[i][1]))
            q.append(key[(i, s)])
        T.append(tuple(q))
    h = g.copy()
    h.P, h.N, h.UV, h.W, h.T = P, N, UV, W, T
    k.put(mat, h)


def yard(k, path, hole, z, W, mat='paving'):
    """a paved floor with a hole anywhere in it; both have as many corners, counter-clockwise from about the same side"""
    s = H.SPAN['stone' if mat == 'paving' else mat]
    p, q = path + path[:1], hole + hole[:1]
    rows = [[(a[0] + (b[0] - a[0]) * j / 3.0, a[1] + (b[1] - a[1]) * j / 3.0, z) for j in range(4)] for a, b in zip(p, q)]
    g = F.loft(rows, [[(x / s, y / s) for x, y, _ in r] for r in rows], W, True, 20)
    if sum(v[2] for v in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
    k.put(mat, g)


def disc(k, c, r, W, n=16, mat='paving'):
    """a flat round floor of paving"""
    s = H.SPAN['stone' if mat == 'paving' else mat]
    p = [(c[0], c[1])] + [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    k.put(mat, F.part([(x, y, c[2]) for x, y in p], [(x / s, y / s) for x, y in p], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], W, 20))


def axes(axis):
    d = KB.unit(axis)
    if abs(d[2]) > .999:
        return (1.0, 0.0, 0.0), (0.0, 1.0 if d[2] > 0 else -1.0, 0.0), d
    x = KB.unit(KB.cross(UP, d))
    return x, KB.cross(d, x), d


def lathe(k, c, prof, W, n=16, region='plates', times=4, a0=0.0, a1=360.0, crease=36, axis=UP, mat='work', shift=0.0):
    """a profile [(radius, height, v)] turned around the axis through c, the region repeated `times`"""
    n = max(1, int(math.ceil(n / float(times)))) * times
    x, y, d = axes(axis)
    rows, uvs = [], []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        o = tuple(x[j] * math.cos(t) + y[j] * math.sin(t) for j in range(3))
        rows.append([add(add(c, o, r), d, z) for r, z, _ in prof])
        uvs.append([(shift + times * i / float(n), v) for _, _, v in prof])
    folded(k, mat, F.loft(rows, uvs, W, True, crease), region)


def soft(k, region, W, make, mat='work'):
    """what make(tray) builds, with the look of a polished ball"""
    t = Tray()
    make(t)
    for g in t.parts:
        skinned(k, g, W, region, mat)


def across(line, out=None):
    """a way that is nowhere along the line (or the given one)"""
    if out is not None:
        return out
    ways = [line.way(i / 6.0) for i in range(7)]
    return min(((0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), key=lambda a: max(abs(KB.dot(a, d)) for d in ways))


def rod(k, pts, r, W, region='gilt', n=None, sides=7, out=None, wide=1.0, crease=80, ends=True, closed=False, mat='work'):
    """a round bar along a smooth line with the look of a polished ball; r: a number or a function"""
    line = pts if isinstance(pts, Line) else Line(pts, closed=closed)
    out = across(line, out)
    r = fn(r)
    n = n or max(3, int(line.length / 12))
    q = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides) * wide) for i in range(sides + 1)]
    soft(k, region, W, lambda t: K.tube(t, 'x', line, lambda f: [(a * r(f), b * r(f)) for a, b in q], lambda f, g: (0, 0), W, out, n, crease, closed, ends), mat)
    return line


def skin(k, pts, r, W, region='scales', out=None, n=None, sides=10, wide=1.0, crease=80, mat=None, long_=None, shift=0.0, ends=False, closed=False):
    """a round body along a smooth line; the strip lies along it, its upper edge on the back (towards out)"""
    line = pts if isinstance(pts, Line) else Line(pts, closed=closed)
    out = across(line, out)
    r = fn(r)
    mat = mat or HIDES[region]
    long_ = long_ or math.pi * A.WIDE[A.REG[region][0]] / A.REG[region][4]
    n = n or max(4, int(line.length / 9))
    mean = sum(r(i / 8.0) for i in range(9)) / 9.0
    t = max(.03, line.length / (long_ * max(.5, mean)))
    if closed:
        t = max(1, round(t * 16)) / 16.0
    q = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides) * wide) for i in range(sides + 1)]
    K.tube(k, mat, line, lambda f: [(a * r(f), b * r(f)) for a, b in q], lambda f, g: A.uv(region, shift + t * f, wave(g)), W, out, n, crease, closed, ends)
    return line


def horn(k, pts, r, W, n=None, sides=7, out=None, wide=1.0, u0=0.0, u1=1.0):
    """a horn of coral, red at its root and pale at its tip"""
    line = pts if isinstance(pts, Line) else Line(pts)
    out = across(line, out)
    r = fn(r)
    n = n or max(4, int(line.length / 10))
    q = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides) * wide) for i in range(sides + 1)]
    K.tube(k, 'work', line, lambda f: [(a * r(f), b * r(f)) for a, b in q], lambda f, g: A.uv('horn', u0 + (u1 - u0) * f, .06 + .88 * wave(g)), W, out, n, 80, False, False)
    return line


def tusk(k, pts, r, W, out=None, n=None, sides=9, shift=0.0, span=None):
    """a great tusk with bands in team colour"""
    return skin(k, pts, r, W, 'rib', out, n, sides, 1.0, 80, None, span, shift)


def rope(k, pts, r, W, out=None, n=None, closed=False, sides=5):
    line = pts if isinstance(pts, Line) else Line(pts, closed=closed)
    out = across(line, out)
    n = n or max(3, int(line.length / 12))
    q = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides + 1)]
    r = fn(r)
    t = max(1, round(line.length / (34.0 * r(.5)) * 8)) / 8.0
    K.tube(k, 'trim', line, lambda f: [(a * r(f), b * r(f)) for a, b in q], lambda f, g: A.uv('cord', t * f, wave(g)), W, out, n, 80, closed, False)
    return line


# --------------------------------------------------------------------------- things that bend
def limbs(k, name, line, n, on, sway=3.0, ms=3400, axis=None, strike=None, birth=None, death=None, lag=.7, work=1.0):
    """n joints along a line, each hangs on the one before; they sway one after the other. strike: degrees by which every joint
    bends in the attack [(share of the sequence, [degree of every joint])]; axis: what they bend around; returns their bones"""
    out, last = [], on
    side = axis or (0.0, 1.0, 0.0)
    fore = KB.unit(KB.cross(side, UP))
    for i in range(n):
        c = line.at(i / float(n))
        L = k.life
        t = [L.lean(side, None, [(0, 0), (.6, (death or 0) * .8), (1, death or 0)], work=[(0, 0), (.25, 4 * work), (.75, -4 * work), (1, 0)], extra={'Attack': [(f, q[i]) for f, q in strike]} if strike else None)]
        a = k.limb('%s%d' % (name, i + 1), *t, at=c, on=last)
        b = k.limb('%sSway%d' % (name, i + 1), L.sway(fore, sway * (.5 + .5 * i / n), ms, -lag * i), at=c, on=a)
        out.append(b)
        last = b
    return out


def bent(k, make, line, bones):
    """what make(tray) builds follows the joints of a line; returns nothing"""
    t = Keep(k)
    make(t)
    n = len(bones)
    m = 8 * n
    q = [line.at(i / float(m)) for i in range(m + 1)]
    for mat, g in t.kept:
        W = []
        for p in g.P:
            i = min(range(m + 1), key=lambda j: (q[j][0] - p[0]) ** 2 + (q[j][1] - p[1]) ** 2 + (q[j][2] - p[2]) ** 2)
            f = i / 8.0 - .5                                    # halfway between two joints both have the same share
            a = int(math.floor(f))
            r = f - a
            a0, a1 = max(0, min(n - 1, a)), max(0, min(n - 1, a + 1))
            w = {bones[a0]: 1 - r}
            w[bones[a1]] = w.get(bones[a1], 0.0) + r
            W.append({b: v for b, v in w.items() if v > .02} or {bones[a0]: 1.0})
        g = g.copy()
        g.W = [{b: v / sum(w.values()) for b, v in w.items()} for w in W]
        k.put(mat, g)


# --------------------------------------------------------------------------- serpents and tentacles
def crest(k, line, out, r, high, W, n=8, f0=.05, f1=.95, sweep=.45):
    """a web between spines along the back of a serpent (the line runs from the head to the tail)"""
    r, high = fn(r), fn(high)
    rows, uvs = [], []
    for i in range(2 * n + 1):
        f = f0 + (f1 - f0) * i / (2.0 * n)
        p, d, o, s = line.frame(f, out)
        h = high((f - f0) / (f1 - f0)) * (1.0 if i % 2 == 0 else .62)
        rows.append([add(p, o, r(f) * .80), add(add(p, o, r(f) + h * .5), d, h * sweep * .3), add(add(p, o, r(f) + h), d, h * sweep)])
        uvs.append([(i / 16.0, 1.0), (i / 16.0, .5), (i / 16.0, 0.0 if i % 2 == 0 else .16)])
    folded(k, 'cloth', F.loft(rows, uvs, W, False, 80), 'fin')


def serpent(k, pts, r, W, out=None, n=None, sides=10, comb=0.0, wide=1.0, region='scales', combs=None):
    """the body of a serpent from its neck to the tip of its tail; comb: height of the web on its back"""
    line = pts if isinstance(pts, Line) else Line(pts)
    out = across(line, out)
    skin(k, line, r, W, region, out, n, sides, wide)
    if comb:
        crest(k, line, out, r, lambda f: comb * math.sin(math.pi * min(1.0, .12 + .95 * f)) ** .7, W, combs or max(4, int(line.length / 13)))
    return line


SKULL = [(-.95, .52, .52, -.42), (-.55, .74, .74, -.34), (-.10, .84, .86, -.22), (.32, .80, .82, -.13), (.72, .64, .58, -.08), (1.12, .50, .40, -.05), (1.52, .42, .33, -.03), (1.84, .30, .21, 0.0), (1.98, .10, .08, .02)]


def head(k, X, s, W, jaw=26.0, horns=2, frill=True, eye='amber', region='scales', comb=False, fangs=True, lamp=None, few=False):
    """the head of a serpent in the place X, s: half its breadth; its neck comes from behind at (-1, 0, 0); few: a small one"""
    P = lambda x, y, z: X(x * s, y * s, z * s)
    m = 8 if few else 12
    skull = SKULL[::2] + ([SKULL[-1]] if len(SKULL) % 2 == 0 else []) if few else SKULL
    brow = lambda x, y: .16 * math.exp(-((x - .42) / .22) ** 2) * math.exp(-((abs(y) - .52) / .20) ** 2)
    rows, uvs = [], []
    for x, w, t, low in skull:
        r, q = [], []
        for j in range(m + 1):
            a = math.pi * j / m
            y, z = w * math.cos(a), low + (t - low) * math.sin(a) ** .75
            r.append(P(x, y, z + brow(x, y)))
            q.append(A.uv(region, .30 - .024 * x * 1024 / A.WIDE[A.REG[region][0]], .02 + .72 * abs(2.0 * j / m - 1) ** 1.2))
        rows.append(r)
        uvs.append(q)
    k.put(HIDES[region], K.outward(F.loft(rows, uvs, W, False, 70)))
    hinge, a = (-.45, -.28), math.radians(-jaw)

    def low_(x, y, z):                                          # the lower jaw turns about its hinge
        dx, dz = x - hinge[0], z - hinge[1]
        return P(hinge[0] + dx * math.cos(a) - dz * math.sin(a), y, hinge[1] + dx * math.sin(a) + dz * math.cos(a))
    rows, uvs = [], []
    m = 4 if few else 8
    for x, w, t, low in skull[1:-1]:
        r, q = [], []
        for j in range(m + 1):
            b = math.pi * j / m
            r.append(low_(x * .96, w * .92 * math.cos(b), low - .03 - (.10 + .36 * t) * math.sin(b) ** .8))
            q.append(A.uv(region, .30 - .024 * x * 1024 / A.WIDE[A.REG[region][0]], .98 - .30 * abs(2.0 * j / m - 1)))
        rows.append(r)
        uvs.append(q)
    k.put(HIDES[region], K.outward(F.loft(rows, uvs, W, False, 70)))
    for fn_, off, up in ((P, 0.0, -1), (low_, -.03, 1)):        # the inside of the mouth
        rows = [[fn_(x * (1 if fn_ is P else .96), -w * .97, low + off), fn_(x * (1 if fn_ is P else .96), 0, low + off - .10 * up), fn_(x * (1 if fn_ is P else .96), w * .97, low + off)] for x, w, t, low in skull[1:-1]]
        g = F.loft(rows, [[A.uv('corall', .80, .80), A.uv('corall', .94, .90), A.uv('corall', .80, .80)] for _ in rows], W, False, 60)
        if (sub(P(0, 0, up), P(0, 0, 0))[2]) * g.N[len(g.N) // 2][2] < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
        k.put('work', g)
    if fangs:
        for side in (1, -1):
            for x, l, r in ((1.62, .52, .075), (1.30, .26, .055), (.98, .24, .05), (.66, .20, .05))[:1 if few else 4]:
                w = next(b for a_, b, _, _ in SKULL if a_ >= x - .22)
                rod(k, [P(x, side * w * .84, -.02), P(x + .05, side * w * .82, -.02 - l)], lambda f, r=r: s * r * (1 - .92 * f), W, 'ivory', 1 if few else 2, 4 if few else 5, ends=False)
            for x, l in ((1.50, .34), (1.05, .20))[:0 if few else 2]:
                rod(k, [low_(x, side * .33, -.05), low_(x + .04, side * .32, -.05 + l)], lambda f: s * .055 * (1 - .92 * f), W, 'ivory', 2, 5, ends=False)
    for side in (1, -1):
        c = P(.46, side * .66, .36)
        ball(k, c, s * .155, W, eye, 5 if few else 8, 3 if few else 5)
        if lamp:
            k.glint(c, s * lamp, W, H.LAMP)
        horn(k, [P(.18, side * .56, .66), P(-.20, side * .72, 1.02), P(-.78, side * .86, 1.22), P(-1.35, side * .84, 1.16)], lambda f: s * .17 * (1 - f) ** .8 + s * .012, W, 4 if few else 6, 4 if few else 6)
        if horns > 1:
            horn(k, [P(-.30, side * .74, .16), P(-.72, side * 1.02, .24), P(-1.20, side * 1.20, .12)], lambda f: s * .12 * (1 - f) ** .8 + s * .01, W, 4, 5)
        if frill:                                               # a web behind the jaw
            c0, n = P(-.42, side * .70, -.02), 5
            rows, uvs = [], []
            for i in range(2 * n + 1):
                b = math.radians(150 - 118 * i / (2.0 * n))
                l = (1.25 if i % 2 == 0 else .92) * (1 - .25 * abs(i / float(n) - 1))
                rows.append([c0, P(-.42 - .26 * l, side * (.70 + .42 * l * math.sin(b)), -.02 + .55 * l * math.cos(b)), P(-.42 - .60 * l, side * (.70 + .78 * l * math.sin(b)), -.02 + 1.02 * l * math.cos(b))])
                uvs.append([(i / 16.0, 1.0), (i / 16.0, .5), (i / 16.0, 0.0 if i % 2 == 0 else .16)])
            folded(k, 'cloth', F.loft(rows, uvs, W, False, 80), 'fin')
    if comb:
        line = Line([P(.55, 0, .74), P(.1, 0, .86), P(-.5, 0, .76), P(-1.0, 0, .55)])
        crest(k, line, way_(X, (0, 0, 1)), s * .04, lambda f: s * (.30 + .34 * f), W, 4, 0, 1, .6)


def way_(X, v):
    return KB.unit(sub(X(*v), X(0, 0, 0)))


def tentacle(k, pts, r, W, out=None, n=None, sides=9, wide=1.0):
    """an arm of a squid from its root to its tip, its suckers away from out"""
    r_ = fn(r) if not isinstance(r, (int, float)) else (lambda f: r * (1 - f) ** .75 + r * .05)
    return skin(k, pts, r_, W, 'arm', out, n, sides, wide)


def curl(k, X, long_, high, r, W, turns=1.5, side=1, region='arm', n=None):
    """a tentacle that rises from the place X, bends forwards and rolls up at its end; it lies in the x-z plane there"""
    p = [(0, 0), (-long_ * .16, high * .34), (-long_ * .10, high * .74), (long_ * .26, high * .97)]
    R = high * .20
    cx, cz = long_ * .34, high * .97 - R
    m = int(8 * turns)
    for i in range(1, m + 1):
        f = i / float(m)
        a = math.radians(78 - 360 * turns * f)
        q = R * (1 - .80 * f)
        p.append((cx + q * math.cos(a), cz + q * math.sin(a)))
    line = Line([X(x, 0, z * side if False else z) for x, z in p], 96)
    f0 = KB.unit(sub(X(0, 1, 0), X(0, 0, 0)))

    def out(f):                                                 # away from the middle of the roll
        d = line.way(f)
        return KB.cross(f0, d) if True else UP
    tentacle(k, line, r, W, out, n or 26)
    return line


# --------------------------------------------------------------------------- shells
def fan(k, X, wide, high, W, ribs=13, cup=.16, ripple=.035, face='fan', back='orchid', rim=1.0, n=7, per=4, a0=6.0, a1=174.0, thick=1.2):
    """a great scallop that stands in the place X on its hinge and looks along its x axis; wide: half its breadth"""
    m = ribs * per
    P, Q, uvs = [], [], []
    for i in range(m + 1):
        f = i / float(m)
        a = math.radians(a0 + (a1 - a0) * f)
        rib = -math.cos(2 * math.pi * ribs * f)
        lobe = 1.0 - .03 + .03 * abs(math.sin(math.pi * ribs * f)) ** .7
        p, q, uv = [], [], []
        for j in range(n + 1):
            r = (j / float(n)) ** .85 * lobe
            y, z = -wide * r * math.cos(a), high * r * math.sin(a)
            x = cup * high * (r * r * 1.0 - .55 * r) + ripple * high * rib * min(1.0, 2.2 * r) * .5
            p.append(X(x, y, z))
            if i % per == 0 and (j % 2 == 0 or j == n):
                q.append(X((cup * high * (r * r * 1.0 - .55 * r)) - ripple * high * .5 - thick * (1.3 - .7 * r), y, z))
            uv.append(A.uv(face, (128 - 132 * r * math.cos(a) * .985) / 256.0, 1 - (6 + 246 * r * math.sin(a)) / 256.0) if face == 'fan' else (0, 0))
        P.append(p)
        if q:
            Q.append(q)
        uvs.append(uv)
    front, rear = F.loft(P, uvs, W, False, 50), F.loft(Q, [[(0, 0)] * len(Q[0]) for _ in Q], W, True, 50)
    d = way_(X, (1, 0, 0))
    for g, s in ((front, 1), (rear, -1)):
        if sum(KB.dot(v, d) for v in g.N) * s < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
    if face == 'fan':
        k.put('work', front)
    else:
        skinned(k, front, W, face)
    skinned(k, rear, W, back)
    if rim:
        gild(k, [p[-1] for p in P], rim, W, out=d, n=m, form=H.WIRE, ends=False)


def valve(k, X, w, d, h, W, ribs=5, zig=.16, face='nacre', back='ivory', thick=.10, up=1, per=6, n=6):
    """one half of a giant clam: its hinge lies along the y axis of the place X, it opens forwards; w: half its breadth,
    d: its depth forwards, h: how deep it is hollow; up -1: the lower half (a bowl), 1: the upper one (a lid)"""
    m = ribs * per
    A_, B = [], []
    for i in range(m + 1):
        f = i / float(m)
        a = math.pi * (f - .5)
        z_ = zig * math.cos(2 * math.pi * ribs * f + math.pi * ribs)
        out = 1.0 + .10 * math.cos(2 * math.pi * ribs * f + math.pi * (ribs + (0 if up < 0 else 0)))
        p, q = [], []
        for j in range(n + 1):
            r = j / float(n)
            b = (1 - r ** 2.4) ** .62 if r < 1 else 0.0
            x, y = d * (.02 + .98 * r * max(.10, math.cos(a)) ** .7) * (1 + (out - 1) * r ** 3), w * r * math.sin(a) * (1 + (out - 1) * r ** 3)
            z = up * h * b + h * z_ * r ** 3 * 2.0
            p.append(X(x, y, z))
            q.append(X(x * (1 + thick * .6), y * (1 + thick), z + up * h * thick * (1.6 * b + .5) + up * h * .10 * math.cos(2 * math.pi * ribs * f + math.pi * ribs) * r * up))
        A_.append(p)
        B.append(q)
    blank = [[(0, 0)] * (n + 1) for _ in A_]
    frills = [[A.uv('clam', .5 + .5 * (2.0 * i / m - 1) * (.30 + .70 * j / n), 1 - j / float(n)) for j in range(n + 1)] for i in range(m + 1)]
    inside, outside = F.loft(A_, blank, W, False, 60), F.loft(B, frills if back == 'clam' else blank, W, True, 60)
    z = way_(X, (0, 0, up))
    for g, s in ((inside, -1), (outside, 1)):
        if sum(KB.dot(v, z) for v in g.N) * s < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
    skinned(k, inside, W, face)
    if back == 'clam':
        k.put('shells', outside)
        back = 'ivory'
    else:
        skinned(k, outside, W, back)
    edge = F.loft([[p[-1], q[-1]] for p, q in zip(A_, B)], [[(0, 0)] * 2 for _ in A_], W, False, 60)
    o = way_(X, (1, 0, 0))
    if sum(KB.dot(v, o) for v in edge.N) < 0:
        edge.T, edge.N = [t[::-1] for t in edge.T], [tuple(-c for c in v) for v in edge.N]
    skinned(k, edge, W, back)
    return [p[-1] for p in A_]


def nautilus(k, X, R, W, turns=2.15, wide=.98, mouth=True, per=22, sides=14, start=0.0, region='whorl', fat=.36):
    """the shell of a nautilus in the x-z plane of the place X around its origin, its mouth opens forwards and upwards;
    returns (the middle of the mouth, its radius, the way it looks)"""
    b = .175
    rho = lambda t: R * math.exp(-b * t)
    m = int(per * turns)
    line_len, rows, uvs = 0.0, [], []
    last = None
    marks = []
    for i in range(m + 1):
        t = 2 * math.pi * turns * i / m
        a = math.radians(-20 + start) + t
        o = rho(t)
        r = o * fat
        c = (o - r)
        ca, sa = math.cos(a), math.sin(a)
        mid = (c * ca, c * sa)
        if last:
            line_len += math.hypot(mid[0] - last[0], mid[1] - last[1]) / (r * 2.4)
        last = mid
        marks.append((line_len, o, r, c, ca, sa))
    total = marks[-1][0]
    whole = max(1, round(total / 2.2))
    pos = [q[0] / total * whole for q in marks]
    # the rows must hit the whole numbers
    want = sorted(set([round(p, 4) for p in pos] + list(range(int(whole) + 1))))
    for p in want:
        i = next((j for j in range(len(pos) - 1) if pos[j] <= p <= pos[j + 1] + 1e-9), len(pos) - 2)
        f = (p - pos[i]) / max(1e-9, pos[i + 1] - pos[i])
        t = 2 * math.pi * turns * (i + f) / m
        a = math.radians(-20 + start) + t
        o = rho(t)
        r = o * fat
        ca, sa = math.cos(a), math.sin(a)
        row, uv = [], []
        for j in range(sides + 1):
            g = 2 * math.pi * j / sides
            u, v = r * math.cos(g), r * wide * math.sin(g) * 1.12
            flare = 1 + .10 * max(0.0, 1 - t / .35) if mouth else 1.0
            row.append(X((o - r + u * flare) * ca, v * flare, (o - r + u * flare) * sa))
            uv.append((p, .02 + .94 * wave(j / float(sides))))
        rows.append(row)
        uvs.append(uv)
    folded(k, 'work', K.outward(F.loft(rows, uvs, W, False, 80)), region)
    o, r = rho(0), rho(0) * fat
    a = math.radians(-20 + start)
    c = X((o - r) * math.cos(a), 0, (o - r) * math.sin(a))
    look = way_(X, (math.sin(a), 0, -math.cos(a)))
    if mouth:                                                   # inside: nacre that grows dark, and a thick lip
        ring = rows[0][:-1]
        dark = [add(mix(p, c, .55), look, -r * 1.1) for p in ring]
        rr = [[p, mix(p, add(q, look, r * .3), .5), q] for p, q in zip(ring + ring[:1], dark + dark[:1])]
        g = F.loft(rr, [[(0, 0)] * 3 for _ in rr], W, False, 80)
        if sum(KB.dot(v, KB.unit(sub(c, p))) for v, p in zip(g.N, g.P)) < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-q for q in v) for v in g.N]
        skinned(k, g, W, 'nacre')
        k.put('work', K.flat(dark, [A.uv('orchid', .5 + .4 * math.cos(2 * math.pi * i / len(dark)), .92) for i in range(len(dark))], W, look))
        gild(k, ring, r * .075, W, out=look, closed=True, form=H.BEAD, n=sides * 2)
    return c, r, look


def pearl(k, c, r, W, bone=None, halo=3.0, setting=True):
    """a pearl with a soft light; setting: claws of gold hold it"""
    ball(k, c, r, W, 'pearl', 12 if r > 5 else 8, 8 if r > 5 else 5)
    if halo:
        H.light(k, c, r * halo, bone if bone is not None else next(iter(W)), H.HALO)
    if setting:
        for i in range(4):
            o = polar(1, 45 + 90 * i)
            horn(k, [add(add(c, o, r * .45), UP, -r * 1.25), add(add(c, o, r * 1.18), UP, -r * .55), add(add(c, o, r * 1.02), UP, r * .30)], lambda f: r * .16 * (1 - .8 * f), W, 4, 5)


def tooth(k, X, wide, high, W, bend=.30, cup=.22, n=8, m=8, rim=1.8, thick=2.0, back='orchid', power=.72, region='tooth'):
    """a sail of shell that rises from the place X and bends back over it, hollow like a hand; wide: half its foot"""
    P, Q, uvs = [], [], []
    for i in range(n + 1):
        y = 2.0 * i / n - 1
        p, q, uv = [], [], []
        for j in range(m + 1):
            f = j / float(m)
            w = wide * max(.015, (1 - f ** 1.7) ** power) * (1 + .10 * math.sin(math.pi * min(1.0, f * 1.6)))
            x = -bend * high * f ** 1.8 - cup * w * (1 - abs(y) ** 2.0) + cup * w
            p.append(X(x, y * w, high * f))
            t = thick * (1.25 - f)
            q.append(X(x - t, y * w * .985, high * f * .997))
            uv.append(A.uv(region, .5 + .5 * y * (1 - .80 * f ** 1.5), 1 - f))
        P.append(p)
        Q.append(q)
        uvs.append(uv)
    front, rear = F.loft(P, uvs, W, False, 60), F.loft(Q, [[(0, 0)] * (m + 1) for _ in Q], W, False, 60)
    d = way_(X, (1, 0, 0))
    for g, s in ((front, 1), (rear, -1)):
        if sum(KB.dot(v, d) for v in g.N) * s < 0:
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in v) for v in g.N]
    k.put('shells', front)
    skinned(k, rear, W, back)
    if rim:
        gild(k, P[0] + P[-1][::-1][1:], lambda f: rim * (1 - .45 * math.sin(math.pi * f)), W, out=lambda f: d, n=4 * m, form=H.WIRE, ends=False)
    return P[n // 2]


# --------------------------------------------------------------------------- roofs
def pagoda(k, c, r, h, W, r1=6.0, gores=8, lift=.16, flare=.10, sides=4, rows=7, turn=0.0, horns=True, curve=1.55, edge=1.5, first=0, tone='teal', horn_=1.0, underside=True, rings=12, round_=6):
    """a roof of scallop shells from its eaves (radius r) up to radius r1, hollow like a tent; at the seams of its gores the
    eaves are drawn up and end in curling horns of coral"""
    mat, region, per = TONE[tone]
    m = gores * sides
    lift, L = lift * r, []
    prof = lambda t: (r1 + (r - r1) * (1 - t) ** curve, h * t)
    for i in range(m + 1):
        f = (i % sides) / float(sides)
        q = abs(math.cos(math.pi * f)) ** 2.4
        a = turn + 360.0 * i / m
        row, uv = [], []
        for j in range(rows + 1):
            t = (j / float(rows)) ** 1.15
            x, z = prof(t)
            x *= 1 + (flare * q - .02 * (1 - q)) * (1 - t) ** 2
            row.append(add(add(c, polar(1, a), x), UP, z + lift * q * (1 - t) ** 3))
            uv.append(A.uv(region, (first + i / float(sides)) / per, 1 - t ** .92))
        L.append((row, uv))
    k.put(mat, F.loft([q[0] for q in L], [q[1] for q in L], W, True, 50))
    eaves = [q[0][0] for q in L]
    if edge:
        line = Line(eaves[:-1], 12 * m, True)
        gild(k, None, edge, W, out=UP, n=2 * m if rings > 9 else m, closed=True, form=H.WIRE, line=line)
    if underside:
        low = [[p, add(mix(p, (c[0], c[1], p[2]), .22), UP, -.02 * r)] for p in eaves]
        k.put('trim', F.loft(low, [[A.uv('steps', i / 8.0, .72), A.uv('steps', i / 8.0, .95)] for i in range(m + 1)], W, False, 50))
    if horns:
        for i in range(gores):
            a = turn + 360.0 * i / gores
            o = polar(1, a)
            P = lambda x, z: add(add(c, o, x), UP, z)
            e = r * (1 + flare)
            s = horn_ * r
            seam = [P(prof(t)[0] * (1 + flare * (1 - t) ** 2), prof(t)[1] + lift * (1 - t) ** 3) for t in (.62, .40, .20, .07)]
            horn(k, seam + [P(e + .02 * s, lift * 1.02), P(e + .16 * s, lift + .10 * s), P(e + .235 * s, lift + .24 * s), P(e + .20 * s, lift + .40 * s)], shape((0, .012 * s), (.25, .026 * s), (.55, .040 * s), (.8, .026 * s), (1, .004 * s)), W, rings, round_, out=lambda f, o=o: add(UP, o, .3), u0=.02, u1=.98)
    return add(c, UP, h)


def spire(k, c, h, r, W, top='pearl', n=8, twist=1.4, bone=None, size=None, few=False):
    """the point of a tower: a twisted shell like that of a sea snail; returns the height of its tip"""
    m = max(3, int(round(5 * twist))) * (5 if few else 8)
    rows, uvs = [], []
    cols = max(1, int(round(twist * 2)))
    line = [(i / float(m)) for i in range(m + 1)]
    sides = 4 if few else 6
    for f in line:                                              # a band wound around a cone
        a = 360.0 * twist * 2 * f
        q = r * (1 - f) ** 1.05 + r * .05
        z = h * f
        row, uv = [], []
        fat = q * .62
        for j in range(sides + 1):
            g = math.pi * (j / float(sides) - .5) * 1.25
            row.append(add(add(c, polar(1, a), q * .55 + fat * math.cos(g)), UP, z + fat * .95 * math.sin(g)))
            uv.append((f * cols, .02 + .94 * abs(2.0 * j / sides - 1)))
        rows.append(row)
        uvs.append(uv)
    folded(k, 'work', K.outward(F.loft(rows, uvs, W, False, 80)), 'whorl')
    s = size or r * .55
    tip = add(c, UP, h)
    if top == 'pearl':
        pearl(k, add(tip, UP, s * .8), s, W, bone, 2.8, False)
        for i in range(0 if few else 5):
            o = polar(1, 72 * i)
            horn(k, [add(add(tip, o, s * .3), UP, -s * .7), add(add(tip, o, s * 1.12), UP, 0), add(add(tip, o, s * 1.25), UP, s * 1.0)], lambda f: s * .17 * (1 - .85 * f), W, 4, 5)
        return tip[2] + 2 * s
    if top == 'trident':
        trident(k, place(tip, (1, 0, 0)), s * 5.5, W, s * 1.5)
        return tip[2] + s * 5.5
    return tip[2]


# --------------------------------------------------------------------------- arms and ornaments
def blade(k, X, long_, wide, thick, W, region='gilt', base=.18, tip=1.0, shape_=None):
    """a leaf shaped blade along the z axis of the place X, sharp on both edges"""
    q = shape_ or [(0, .30), (base * .6, .62), (base, 1.0), (.55, .62), (tip, .02)]
    rows = [[X(0, wide * w, long_ * f), X(thick * w ** .6, 0, long_ * f), X(0, -wide * w, long_ * f), X(-thick * w ** .6, 0, long_ * f), X(0, wide * w, long_ * f)] for f, w in q]
    skinned(k, K.outward(F.loft(rows, [[(0, 0)] * 5 for _ in rows], W, False, 25)), W, region)


def trident(k, X, h, W, size=None, r=None, region='gilt', staff='scales', bands=2, glow=None):
    """a trident that stands in the place X; size: half the breadth of its fork"""
    s = size or h * .17
    r = r or max(.7, h * .012)
    fork = h - s * 2.2
    if staff == 'scales':
        rod(k, [X(0, 0, 0), X(0, 0, fork)], r, W, region, 2, 6)
    else:
        rod(k, [X(0, 0, 0), X(0, 0, fork)], r, W, staff, 2, 6)
    for i in range(bands):                                      # wound with cord
        z = fork * (.42 + .30 * i)
        rope(k, [X(1.5 * r * math.cos(t), 1.5 * r * math.sin(t), z + r * 1.1 * t / math.pi) for t in [math.pi * j / 3 for j in range(19)]], r * .42, W, n=18, sides=4)
    ball(k, X(0, 0, 0), r * 1.9, W, region, 7, 5)
    ball(k, X(0, 0, fork), r * 2.2, W, region, 8, 5)
    blade(k, inner(X, (0, 0, fork)), s * 2.2, s * .30, s * .12, W, region, .62, 1.0, [(0, .22), (.50, .26), (.56, 1.0), (.62, .92), (1.0, .02)])
    for q in (1, -1):
        rod(k, [X(0, 0, fork + s * .05), X(0, q * s * .55, fork + s * .10), X(0, q * s * .95, fork + s * .50), X(0, q * s * .98, fork + s * 1.05)], lambda f: r * (1.15 - .25 * f), W, region, 6, 6, ends=False)
        blade(k, inner(X, (0, q * s * .98, fork + s * .95)), s * .95, s * .26, s * .10, W, region, .16, 1.0, [(0, .22), (.10, 1.0), (.22, .90), (1.0, .02)])
    if glow:
        H.gem(k, X(r, 0, fork + s * .1), X(r + s * .3, 0, fork + s * .1), s * .16, W, 3, 5)


def eye_(k, X, r, W, arms=True, wheel=True):
    """the eye of the queen on a round boss, seen along the x axis of the place X"""
    n = 28
    o = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    H.plate(k, 'work', X, o, W, lambda y, z: A.uv('emblem', .5 + .49 * y / r, .5 - .49 * z / r), (0, 0), r * .10)
    skirt = [[X(-r * .10, y * 1.05, z * 1.05), X(r * .10, y, z)] for y, z in o + o[:1]]
    g = F.loft(skirt, [[(0, 0)] * 2 for _ in skirt], W, False, 60)
    if sum(KB.dot(v, KB.unit(sub(p, X(0, 0, 0)))) for v, p in zip(g.N, g.P)) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-q for q in v) for v in g.N]
    skinned(k, g, W, 'gilt')


def curls(k, X, n, long_, r, W, region='gilt', a0=0.0, a1=360.0, inside=1.0):
    """tentacles of gold that spread around the x axis of the place X"""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + .5) / n)
        s = 1 if math.cos(a) >= 0 else -1
        P = lambda f, o: X(0, f * math.sin(a) + o * math.cos(a) * s, f * math.cos(a) - o * math.sin(a) * s)
        q = [P(inside, 0), P(inside + long_ * .35, long_ * .10), P(inside + long_ * .70, long_ * .02)]
        c, R = (inside + long_ * .74, -long_ * .16), long_ * .19
        for j in range(1, 10):
            b = math.radians(80 - 48 * j)
            u = R * (1 - .075 * j)
            q.append(P(c[0] + u * math.cos(b), c[1] + u * math.sin(b)))
        rod(k, q, lambda f: r * (1 - .78 * f), W, region, 20, 6, out=way_(X, (1, 0, 0)), ends=False)


# --------------------------------------------------------------------------- the reef
def coral(k, c, h, W, seed=1, r=None, up=UP, levels=3, spread=34.0, sides=5, region=None, flat_=None):
    """a coral that branches again and again; flat_: it spreads only square to that way"""
    rnd = random.Random(seed * 7 + 3)
    r = r or h * .075

    def grow(p, d, l, r0, lv, done):
        e = add(p, d, l)
        q = [p, add(add(mix(p, e, .5), polar(1, rnd.uniform(0, 360)), l * .07), UP, l * .03), e]
        r1 = r0 * .70
        top = lv == 0
        form = (lambda f: r0 + (r1 - r0) * f) if not top else (lambda f: r0 * (1 - .25 * f) if f < .8 else r0 * .8 * math.sqrt(max(0.02, 1 - ((f - .8) / .2) ** 2)))
        if region in HIDES:
            skin(k, q, form, W, region, None, 3 if not top else 5, sides, shift=.25 * rnd.randint(0, 3))
        elif region:
            rod(k, q, form, W, region, 3 if not top else 5, sides, ends=False)
        else:
            horn(k, q, form, W, 3 if not top else 5, sides, u0=.10 + .62 * done, u1=.10 + .62 * min(1.0, done + 1.0 / (levels + 1)) + (.14 if top else 0))
        if top:
            return
        m = 3 if lv == levels and rnd.random() < .7 else 2
        a0 = rnd.uniform(0, 360)
        for i in range(m):
            a = a0 + 360.0 * i / m + rnd.uniform(-24, 24)
            x = KB.unit(KB.cross(d, (.31, .95, .1) if abs(d[0]) > .5 else (1, .1, 0)))
            y = KB.cross(d, x)
            o = add(tuple(x[j] * math.cos(math.radians(a)) for j in range(3)), y, math.sin(math.radians(a)))
            if flat_:
                s = 1 if i % 2 else -1
                o = KB.unit(KB.cross(flat_, d))
                o = tuple(s * v for v in o)
                if m == 3 and i == 1:
                    o = tuple(.05 * v for v in o)
            t = math.tan(math.radians(spread * rnd.uniform(.75, 1.25)))
            n = KB.unit(add(add(d, o, t), up, .22))
            grow(add(p, d, l * .97), n, l * rnd.uniform(.70, .92), r1 * .96, lv - 1, done + 1.0 / (levels + 1))
    grow(add(c, up, -r), KB.unit(up), h * .36, r, levels, 0.0)


def fronds(k, c, kind, wide, high, W, degs=(0, 60, 120), lean=0.0, drop=False):
    """weed, sea fans, anemones on crossed cards"""
    H.card(k, c, wide, high, kind, W, degs, lean, drop)


def reef(k, c, size, W, seed=1, kinds=('grass', 'anemone', 'sponge', 'coral', 'kelp')):
    """a little garden of the sea around c"""
    rnd = random.Random(seed)
    for i, n in enumerate(kinds):
        p = add(c, polar(size * rnd.uniform(.1, .62), rnd.uniform(0, 360)))
        d = rnd.uniform(0, 90)
        if n == 'grass':
            fronds(k, p, 'grass', size * 1.5, size * .72, W, (d, d + 70))
        elif n == 'anemone':
            fronds(k, p, 'anemone', size * .8, size * .7, W, (d, d + 60, d + 120))
        elif n == 'sponge':
            fronds(k, p, 'sponge', size * .8, size * .85, W, (d, d + 90))
        elif n == 'coral':
            coral(k, p, size * 1.25, W, seed + i, levels=2)
        elif n == 'seafan':
            fronds(k, p, 'seafan', size * 1.7, size * 1.6, W, (d,))
        else:
            fronds(k, p, 'kelp', size * .75, size * 1.9, W, (d, d + 90))


def boulder(k, c, r, W, seed=1, n=9, m=5, tall=.8, mat='ashlar'):
    """a rock, rounded by the sea"""
    rnd = random.Random(seed * 13 + 1)
    lump = [[rnd.uniform(.80, 1.14) for _ in range(n)] for _ in range(m + 1)]
    rows, uvs = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / n + seed
        row, uv = [], []
        for j in range(m + 1):
            t = -.35 + (math.pi / 2 + .35) * j / m
            q = lump[j][i % n] if j < m else 1.0
            row.append((c[0] + r * q * math.cos(t) * math.cos(a), c[1] + r * q * math.cos(t) * math.sin(a), c[2] + r * tall * (.5 + .5 * q) * math.sin(t)))
            uv.append((r * 5.0 * i / n / H.SPAN[mat], -r * 1.3 * j / m / H.SPAN[mat]))
        rows.append(row)
        uvs.append(uv)
    k.put(mat, K.outward(F.loft(rows, uvs, W, True, 40)))


# --------------------------------------------------------------------------- metal of the deep
def flange(k, c, axis, r, W, thick=2.0, region='gilt', n=12, bolts=0):
    """a ring around a pipe"""
    prof = [(r * .9, -thick, 0), (r, -thick, 0), (r * 1.02, 0, 0), (r, thick, 0), (r * .9, thick, 0)]
    soft(k, region, W, lambda t: H.turned(t, 'x', c, prof, W, n, None, 1.0, axis=axis, crease=40))
    if bolts:
        x, y, d = axes(axis)
        for i in range(bolts):
            a = 2 * math.pi * (i + .5) / bolts
            o = tuple(x[j] * math.cos(a) + y[j] * math.sin(a) for j in range(3))
            ball(k, add(c, o, r * 1.02), thick * .55, W, 'gilt', 5, 3)


def pipe(k, pts, r, W, region='verdigris', n=None, sides=9, rings=(0.0, 1.0), out=None, thick=None):
    """a pipe with rings at the given shares of its length"""
    pts = pts if isinstance(pts, Line) else Line(pts)
    out = across(pts, out)
    line = rod(k, pts, r, W, region, n, sides, out)
    for f in rings:
        p, d, o, s = line.frame(f, out)
        flange(k, p, d, r * 1.35, W, thick or r * .30, 'gilt', 10)
    return line


def wheel(k, X, r, W, spokes=6, thick=1.4, region='gilt'):
    """a wheel with spokes that turns around the x axis of the place X"""
    P = lambda a, q: X(0, q * math.cos(a), q * math.sin(a))
    n = 24
    rod(k, [P(2 * math.pi * i / n, r) for i in range(n)], thick, W, region, n, 6, out=way_(X, (1, 0, 0)), closed=True, ends=False)
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        rod(k, [P(a, 0), P(a, r)], thick * .7, W, region, 1, 5, out=way_(X, (1, 0, 0)), ends=False)
        ball(k, P(a, r * 1.10), thick * 1.7, W, region, 6, 4)
    ball(k, X(0, 0, 0), thick * 2.4, W, region, 8, 5)


def chain(k, p, q, W, link=8.0, r=1.2, sag=0.0, region='steel'):
    """a chain from p to q"""
    line = Line([p, add(mix(p, q, .5), UP, -sag), q], 40) if sag else Line([p, q])
    n = max(2, int(round(line.length / (link * 1.30))))
    for i in range(n):
        f = (i + .5) / n
        c, d, o, s = line.frame(f, (1, 0, .3) if abs(line.way(f)[0]) < .8 else (0, 1, .3))
        if i % 2:
            o, s = s, o
        l, w = link * .92, link * .40
        e = [add(add(c, d, l * x), o, w * y) for x, y in ((.5, 0), (.36, .8), (0, 1), (-.36, .8), (-.5, 0), (-.36, -.8), (0, -1), (.36, -.8))]
        rod(k, Line(e, 24, True), r, W, region, 8, 5, out=s, closed=True, ends=False)


def cage(k, X, w, d, h, W, bars=5, r=1.7, top=True, door=True):
    """a cage of coral bars, 2w wide and 2d deep, in the place X"""
    corner = [(d, -w), (d, w), (-d, w), (-d, -w)]
    for i, (x, y) in enumerate(corner):
        tusk(k, [X(x, y, -3), X(x * 1.10, y * 1.10, h * .45), X(x * .96, y * .96, h * .86), X(x * .62, y * .62, h * 1.14)], lambda f: r * (2.0 - 1.35 * f), W, out=way_(X, (x, y, 0)), n=8, sides=7, shift=.2 * i)
    for z in (h * .10, h * .84):
        rod(k, [X(x * (1.05 if z < h * .5 else .97), y * (1.05 if z < h * .5 else .97), z) for x, y in corner], r * .95, W, 'steel', 12, 6, closed=True, ends=False)
    for i in range(4):
        (x0, y0), (x1, y1) = corner[i], corner[(i + 1) % 4]
        m = bars if i % 2 == 0 else max(2, int(bars * d / w))
        for j in range(1, m + 1):
            f = j / float(m + 1)
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            horn(k, [X(x * 1.03, y * 1.03, -2), X(x * 1.06, y * 1.06, h * .5), X(x * .98, y * .98, h * .97)], lambda f: r * (1 - .35 * f), W, 3, 5, u0=.05, u1=.62)
    if top:
        for f in (-.5, 0, .5):
            rod(k, [X(d * .97, w * f * 1.9, h * .84), X(0, w * f * 1.6, h * 1.02), X(-d * .97, w * f * 1.9, h * .84)], r * .8, W, 'steel', 6, 5, ends=False)


# --------------------------------------------------------------------------- wares and wrecks
def cask(k, X, r, l, W, n=10):
    """a keg that lies along the x axis of the place X"""
    prof = [(r * .86, -l / 2, 1.0), (r * .97, -l * .28, .72), (r, 0, .5), (r * .97, l * .28, .28), (r * .86, l / 2, 0.0)]
    lathe(k, X(0, 0, 0), prof, W, n, 'staves', 2, crease=70, axis=way_(X, (1, 0, 0)))
    for s in (1, -1):
        o = [(r * .86 * math.cos(2 * math.pi * i / n), r * .86 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        H.plate(k, 'work', X, o, W, lambda y, z: A.uv('keg', .5 + .48 * y / (r * .86), .5 - .48 * z / (r * .86)), (0, 0), s * l / 2, s < 0)


def chest(k, X, w, d, h, W, open_=62.0, full='coins'):
    """a sea chest with its lid thrown back, full of coins or pearls"""
    c = [(-d, -w), (d, -w), (d, w), (-d, w)]
    lift = lambda y, z: (y, z)
    for i in range(4):
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 4]
        n = KB.unit(sub(X((x0 + x1) / 2, (y0 + y1) / 2, 0), X(0, 0, 0)))
        k.put('work', K.flat([X(x0, y0, 0), X(x1, y1, 0), X(x1 * 1.05, y1 * 1.05, h), X(x0 * 1.05, y0 * 1.05, h)], [A.uv('chest', 0, 1), A.uv('chest', 1, 1), A.uv('chest', 1, 0), A.uv('chest', 0, 0)], W, n))
    heap(k, X(0, 0, h * .80), w * .98, W, full, .42, d / float(w))
    a = math.radians(open_)
    P = lambda x, y, z: X(-d * 1.05 + (x * math.cos(a) - z * math.sin(a)), y, h + (x * math.sin(a) + z * math.cos(a)))
    m = 6
    rows, uvs = [], []
    for i in range(m + 1):                                      # the round lid
        t = math.pi * i / m
        rows.append([P(d * 1.05 * (1 - math.cos(t)), s * w * 1.05, d * .80 * math.sin(t)) for s in (-1, 1)])
        uvs.append([A.uv('chest', 0, i / float(m)), A.uv('chest', 1, i / float(m))])
    for s in (1, -1):
        g = F.loft([[add(p, way_(X, (0, 0, 1)), 0.0) for p in r] for r in rows], uvs, W, s < 0, 50)
        if s < 0:
            g.P = [mix(p, P(d * 1.05, 0, 0), .06) for p in g.P]
        k.put('work', g)
    for s in (1, -1):
        o = [r[0 if s < 0 else 1] for r in rows]
        k.put('work', K.flat(o, [A.uv('crate', .5 + .5 * math.cos(math.pi * i / m), .5 - .5 * math.sin(math.pi * i / m)) for i in range(m + 1)], W, sub(P(0, s, 0), P(0, 0, 0))))


def heap(k, c, r, W, region='coins', tall=.5, squash=1.0, n=14, m=4):
    """a heap of coins or pearls"""
    rnd = random.Random(int(r * 10 + c[0]))
    rows, uvs = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        row, uv = [], []
        for j in range(m + 1):
            q = 1 - j / float(m)
            z = r * tall * (1 - q ** 1.7) * (1.0 if j == m or i in (0, n) else rnd.uniform(.86, 1.12))
            row.append((c[0] + squash * r * q * math.cos(a), c[1] + r * q * math.sin(a), c[2] + z))
            uv.append(A.uv(region, .5 + .48 * q * math.cos(a), .5 + .48 * q * math.sin(a)))
        rows.append(row)
        uvs.append(uv)
    g = F.loft(rows, uvs, W, True, 50)
    if sum(v[2] for v in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-q for q in v) for v in g.N]
    k.put('work', g)


def jar(k, c, h, W, region='corall', n=10, lean=None):
    """an amphora"""
    r = h * .30
    prof = [(r * .30, 0, 0), (r * .42, h * .03, 0), (r * .92, h * .34, 0), (r, h * .56, 0), (r * .74, h * .74, 0), (r * .34, h * .85, 0), (r * .36, h * .95, 0), (r * .52, h, 0), (r * .40, h * .985, 0), (r * .26, h * .90, 0)]
    soft(k, region, W, lambda t: H.turned(t, 'x', c, prof, W, n, None, 1.0, crease=70, axis=lean))
    x, y, d = axes(lean or UP)
    for s in (1, -1):
        P = lambda a, z: add(add(c, y, s * a), d, z)
        rod(k, [P(r * .34, h * .93), P(r * .86, h * .94), P(r * .98, h * .80), P(r * .82, h * .68)], h * .026, W, 'gilt', 6, 5, out=x, ends=False)


def crate(k, X, a, b, h, W):
    """a box of planks, a x b x h"""
    c = [(a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2), (-a / 2, -b / 2)]
    q = [A.uv('crate', 0, 1), A.uv('crate', 1, 1), A.uv('crate', 1, 0), A.uv('crate', 0, 0)]
    for i in range(4):
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 4]
        k.put('work', K.flat([X(x0, y0, 0), X(x1, y1, 0), X(x1, y1, h), X(x0, y0, h)], q, W, sub(X((x0 + x1) / 2, (y0 + y1) / 2, 0), X(0, 0, 0))))
    k.put('work', K.flat([X(x, y, h) for x, y in c], q, W, way_(X, (0, 0, 1))))


def plank(k, p, q, w, t, W, out=UP, seed=0, n=1):
    """a plank of a ship from p to q"""
    line = Line([p, q])
    v0 = (seed * 37 % 5) / 5.0
    prof = [(t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2), (-t / 2, -w / 2), (t / 2, -w / 2)]
    u = min(1.0, line.length / 90.0)
    K.tube(k, 'work', line, lambda f: prof, lambda f, g: A.uv('wood', u * f, v0 + .015 + .17 * min(1.0, 4 * g if g < .25 else 1 - 4 * (g - .25) if g < .5 else 4 * (g - .5) if g < .75 else 1 - 4 * (g - .75))), W, out, n, 30)


def spar(k, pts, r, W, n=None, sides=8):
    """a mast or a yard"""
    line = pts if isinstance(pts, Line) else Line(pts)
    r = fn(r)
    n = n or max(1, int(line.length / 40))
    q = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides + 1)]
    K.tube(k, 'work', line, lambda f: [(a * r(f), b * r(f)) for a, b in q], lambda f, g: A.uv('wood', f, .22 + .16 * wave(g)), W, across(line), n, 70)
    return line


# --------------------------------------------------------------------------- gates and windows (the pictures of ng_art)
def portal(k, X, w, h, W, depth=7.0, frame=4.0, n=22, shell=True):
    """a gate of green bronze under a bell shaped arch that looks along the x axis of the place X"""
    o = H.outline(w, h, n)
    H.plate(k, 'work', X, o, W, lambda y, z: A.uv('door', (116 + y / w * 104) / 232.0, 1 - z / h * 314 / 320.0), (0.0, h * .45))
    k.put('stone', F.loft([[X(0, y, z), X(depth, y, z)] for y, z in o], [[(0, z / 128.0), (depth / 128.0, z / 128.0)] for _, z in o], W, True, 40))
    f_ = way_(X, (1, 0, 0))
    p = [X(depth, y * (1 + frame * .5 / w), z * (1 + frame * .4 / h)) for y, z in o]
    K.tube(k, 'stone', Line(p, 60), lambda f: [(-frame, -frame), (frame * .7, -frame * .9), (frame, 0), (frame * .7, frame * .9), (-frame, frame), (-frame, -frame)], lambda f, g: (g * .12, f * 1.6), W, f_, n + 4, 40)
    gild(k, [add(X(depth, y * (1 - frame * .7 / w), z * (1 - frame * .5 / h)), f_, frame * .5) for y, z in o], frame * .34, W, out=f_, n=n, ends=False, form=H.THIN)
    if shell:
        Y = inner(X, (depth + frame * .2, 0, h + frame * .6), 0, 1.0, 14)
        fan(k, Y, w * .62, h * .30 + 4, W, 9, .10, .03, 'lagoon', 'lagoon', .8, 5, 4)
        pearl(k, X(depth + frame * 1.3, 0, h + frame * .9), frame * .95, W, None, 0, False)


def window(k, X, w, h, W, x=0.0, bead=1.1, sill=True, n=12, blue=False):
    o = H.outline(w, h, n)
    H.plate(k, 'shells' if blue else 'work', X, o, W, lambda y, z: A.uv('windowblue' if blue else 'window', (48 + y / w * 41) / 96.0, 1 - (2 + z / h * 170) / 176.0), (0.0, h * .45), x + .8)
    f_ = way_(X, (1, 0, 0))
    gild(k, [X(x + 1.0, y * 1.03, z * 1.01) for y, z in o], bead, W, out=f_, n=n, ends=False, form=H.THIN)
    if sill:
        gild(k, [X(x + 1.4, -w * 1.3, -.6), X(x + 1.4, w * 1.3, -.6)], bead * 1.5, W, out=f_, n=1, form=H.RIDGE)


H.portal, H.window = portal, window             # what the plain architecture asks for
HL = _copy('hb_halls', A=A, H=H, Kit=Kit)       # how parts come and go: part, glow, flag, motes, spots ...
