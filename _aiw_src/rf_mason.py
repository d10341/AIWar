"""What the masons of both races from the Reforged map (rf_spire: High Elves, rf_nest: Nerubians) have in common: a building in
the dress of its race (rf_trim), and the things of our own that stand round it - lathed shafts, steps, beams, crates, casks, banners.

A race makes a class of Mason with .tiles (how much of the model one repeat of a picture covers; None: it lies once over a face),
.shared (the pictures its buildings share: {tag: (maker, does the player's colour show through, file name)}), .sheet() (its bands,
rf_trim.Bands) and .steps (the look of its stairs). The helpers name the bands 'gold' (the metal of the race), 'marble' (its
plain stone) and the tile 'planks': every sheet has them."""
import math
import random

import forge as F_
import kitbash as KB
import rf_paint as P
import rf_trim as RT
from rf_house import House, moved

W_ = RT.W


class Mason(House):
    """a building in the dress of its race"""
    tiles, shared, steps = {}, {}, None

    def sheet(self):
        raise NotImplementedError

    def put(self, g, tag, W, *a, **kw):
        if tag in self.shared and tag not in self.pics:         # a picture all buildings share: only those it needs
            make, through, path = self.shared[tag]
            self.pic(tag, make(), through, path)
        return House.put(self, g, tag, W, *a, **kw)

    def wear(self, g, look, W, tris=None, crease=34.0, squash=None):
        """a mesh in the dress of the race; squash: (x, factor) that makes a round dome of an oval one, for its pattern only"""
        g = RT.bare(g, tris)
        if squash:
            g.P = [(squash[0] + (p[0] - squash[0]) * squash[1], p[1], p[2]) for p in g.P]
        for name, m in RT.dressed(g, look, self.sheet(), self.tiles, crease=crease).items():
            if squash:
                m.P = [(squash[0] + (p[0] - squash[0]) / squash[1], p[1], p[2]) for p in m.P]
            self.put(m, name, W)

    def sort(self, g, choose, W, tris=None, crease=34.0):
        """dresses every loose piece of a mesh by itself: choose(piece) -> its look, None: away with it; piece.at: its box. A look
        may have a .crease of its own"""
        some = {}
        for p in P.pieces(g):
            look = choose(p)
            if look:
                some.setdefault(look, []).append(p)
        n = float(sum(len(p.T) for ps in some.values() for p in ps))
        for look, ps in some.items():
            q = KB.join(*[KB.tidy(p) for p in ps])
            self.wear(q, look, W, tris and max(16, int(tris * len(q.T) / n)), getattr(look, 'crease', crease))


# --------------------------------------------------------------------------- looks
def style(wall_='wall', floor='paving', slope='roof', under='marble', bands=((4.5, 'gold'), (12, 'ivory'), (22, 'scroll'), (44, 'arcade')), small='marble', least=700.0,
          steep=.30, rib=240.0, ribs='gold', plain='wall', slim=9.0):
    """a look: which band a face wears by how it lies and how high it is. steep: how much a face may lean before it counts as a
    slope of the roof; rib: smaller ones are its ribs; plain: the wall where windows have no room; slim: floors narrower than
    that have no room for slabs. A pattern lies only on faces of even height"""
    def look(c):
        if c.up > .82:
            return floor if c.area > least and c.thin > slim else (small, 'even')
        if c.up < -.45:
            return under, 'even'
        for high, band in bands:
            if c.tall < high:
                if high > 13 and c.band < .42:
                    break
                return band, 'fit'
        if c.up > steep and slope:
            return (slope, 'fit') if c.area > rib else (ribs, 'even')
        if c.area < 420 and not c.round:
            return small, 'even'
        if wall_ == 'windows' and not c.round and c.area < .62 * c.tall * math.hypot(c.box[0][1] - c.box[0][0], c.box[1][1] - c.box[1][0]):
            return plain
        return wall_, 'fit'
    return look


def only(band, how='fit'):
    return lambda c: (band, how)


def dropped(look, f):
    """without the faces f wants away"""
    return lambda c: None if f(c) else look(c)


def flat(c):
    """a sheet that stands free: shadows and stand-ins of the map's files"""
    return len(c.tris) <= 2 and c.tall > 24 and c.wide > 24


def over(z, high, low):
    """one look for the faces that begin above z, another for the rest"""
    return lambda c: (high if c.low > z else low)(c)


# --------------------------------------------------------------------------- things of our own
def lathe(h, W, rows, bands, n=20, c=(0, 0, 0), phase=0.0, how=None):
    """rings [(radius, height)] from the foot up round an upright axis at c; between two of them lies the band or tile `bands`
    names. how: moves the points of what comes out"""
    size = 0.0
    for (r0, z0), (r1, z1), band in zip(rows, rows[1:], bands):
        long, wide = math.hypot(r1 - r0, z1 - z0), 2 * math.pi * max(r0, r1)
        side, band = band.endswith('|'), band.rstrip('|')       # a tile that lies on its side
        if band in h.tiles:
            u, v0, v1 = max(1, round(wide / h.tiles[band])), -size / h.tiles[band], -(size + long) / h.tiles[band]
            size += long
            tag = band
        else:
            top, high, m = h.sheet().rows[band]
            u = max(3 if m > 1 else 1, round(wide * min(high / max(long, 1e-3), 7.7) / W_ * m)) / float(m)
            v0, v1, tag = (top + high - .5) / W_, (top + .5) / W_, 'trim'
        ring = lambda r, z: [(c[0] + r * math.cos(phase + 2 * math.pi * i / n), c[1] + r * math.sin(phase + 2 * math.pi * i / n), c[2] + z) for i in range(n + 1)]
        g = F_.loft([ring(r0, z0), ring(r1, z1)], [[(v, u * i / float(n)) if side else (u * i / float(n), v) for i in range(n + 1)] for v in (v0, v1)], W, False, 40.0 if n > 8 else 20.0)
        mid = [sum(p[k] for p in g.P) / len(g.P) for k in range(3)]
        t = g.T[0]
        q = KB.cross(tuple(b - a for a, b in zip(g.P[t[0]], g.P[t[1]])), tuple(b - a for a, b in zip(g.P[t[0]], g.P[t[2]])))
        out = (r1 - r0) * -(q[2]) + (z1 - z0) * KB.dot(q, (g.P[t[0]][0] - c[0], g.P[t[0]][1] - c[1], 0))
        if out < 0:                                             # the outside is on the right of the way up
            g.T = [t[::-1] for t in g.T]
            g.N = [tuple(-k for k in m) for m in g.N]
        if how:
            g = how(g)
        h.put(g, tag, None if how and W is None else W)


def turned(M_, by=(0, 0, 0)):
    """a mesh turned by a matrix and set at `by`"""
    def f(g):
        g = g.copy()
        g.P = [tuple(KB.dot(r, p) + b for r, b in zip(M_, by)) for p in g.P]
        g.N = [tuple(KB.dot(r, n) for r in M_) for n in g.N]
        return g
    return f


def hoop(h, W, c, r, thick, wide, n=28, turn=None):
    """a ring of gold round c"""
    top, high, _ = h.sheet().rows['gold']
    path = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
    prof = [(-thick, -wide), (thick, -wide), (thick * 1.3, 0), (thick, wide), (-thick, wide), (-thick * .7, 0), (-thick, -wide)]
    g = F_.sweep(path, lambda f: prof, lambda f, q: (2 * f, (top + 2 + (high - 4) * abs(2 * q - 1)) / W_), W, closed=True)
    g = turned(turn, c)(g) if turn else moved(g, 1.0, c)
    h.put(g, 'trim', W)


def shine(h, name, c, r, on=0, colour='Yellow_Glow', t0=.86, ms=2600, low=.86, high=1.12):
    """a light that faces the eye; colour: a picture of the game or one the buildings share"""
    L = h.life
    a = h.limb(name + 'Up', L.size([(t0, 0.0), (min(1, t0 + .08), 1.0)], [(0, 1.0), (.3, 0.0)], work=[(0, 1.0), (.5, 1.25), (1, 1.0)]), at=c, on=on)
    b = h.limb(name, L.pulse(low, high, ms), at=c, on=a, face=True)
    if colour not in h.pics and colour not in h.shared:
        h.pics[colour] = ('Textures\\%s.blp' % colour, False)
    g = KB.Geo()
    g.P = [(c[0], c[1] - r, c[2] - r), (c[0], c[1] + r, c[2] - r), (c[0], c[1] + r, c[2] + r), (c[0], c[1] - r, c[2] + r)]
    g.N, g.UV, g.T = [(1.0, 0.0, 0.0)] * 4, [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)], [(0, 1, 2), (0, 2, 3)]
    g.W = [{b: 1.0}] * 4
    h.put(g, colour, None, filter_=3, flags=0x11)


def cloth(h, W, c, wide, high, deg, belly=3.0, tag='banner', lean=0.0, n=4, rows=5):
    """a hanging cloth: the middle of its upper edge at c, it looks towards deg"""
    a = math.radians(deg)
    out, right = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
    P_, UV, T = [], [], []
    for j in range(rows + 1):
        f = j / float(rows)
        for i in range(n + 1):
            u = i / float(n)
            x, d = (u - .5) * wide, belly * f * (.55 * math.sin(math.pi * u) + .45 * math.sin(2.4 * math.pi * u + .5)) + lean * f
            P_.append((c[0] + right[0] * x + out[0] * d, c[1] + right[1] * x + out[1] * d, c[2] - high * f))
            UV.append((.004 + .992 * u, .004 + .992 * f))
    for j in range(rows):
        for i in range(n):
            q = j * (n + 1) + i
            T += [(q, q + n + 1, q + n + 2), (q, q + n + 2, q + 1)]
    h.put(F_.part(P_, UV, T, W, 80), tag, W, flags=0x10)


def pole(h, W, c, r, high, n=6, tip=True):
    lathe(h, W, [(r * 1.9, 0), (r * 1.5, r * 2), (r, r * 2.6), (r, high)] + ([(r * 2.3, high + r * 1.2), (r * 1.2, high + r * 2.4), (0, high + r * 7)] if tip else [(0, high)]),
          ['gold', 'gold', 'marble'] + (['gold'] * 3 if tip else ['gold']), n, c)


def flag(h, W, c, high, wide, long, deg, r=1.3):
    """a banner on a pole that stands at c"""
    pole(h, W, c, r, high)
    a = math.radians(deg)
    lathe(h, W, [(0, 0), (r * .8, 0), (r * .8, wide * 1.12), (0, wide * 1.12)], ['gold'] * 3, 5, how=_beam((c[0] + math.sin(a) * wide * .56 + math.cos(a) * r * 1.6, c[1] - math.cos(a) * wide * .56 + math.sin(a) * r * 1.6, c[2] + high * .97), (-math.sin(a), math.cos(a), 0)))
    cloth(h, W, (c[0] + math.cos(a) * r * 2.4, c[1] + math.sin(a) * r * 2.4, c[2] + high * .965), wide, long, deg, 2.0)


def _beam(at, d):
    """what stands upright at the origin lies along d and starts at `at`"""
    d = KB.unit(tuple(float(c) for c in d))
    x = KB.unit(KB.cross((0.0, 0.0, 1.0) if abs(d[2]) < .9 else (0.0, 1.0, 0.0), d))
    y = KB.cross(d, x)
    return turned(tuple(zip(x, y, d)), at)


def beam(h, W, a, b, wide, high, band='planks', up=(0, 0, 1)):
    """a squared timber from a to b"""
    d = KB.unit(tuple(q - p for p, q in zip(a, b)))
    x = KB.unit(KB.cross(d, up if abs(KB.dot(d, up)) < .95 else (1.0, 0.0, 0.0)))
    y = KB.cross(x, d)
    P_, UV, T = [], [], []
    long, k = math.dist(a, b), 1.0 / (h.tiles.get(band) or 60.0)
    ring = [(-wide / 2, -high / 2), (wide / 2, -high / 2), (wide / 2, high / 2), (-wide / 2, high / 2)]
    for i in range(4):
        (u0, v0), (u1, v1) = ring[i], ring[(i + 1) % 4]
        n = len(P_)
        for p, l in ((a, 0.0), (b, long)):
            for u, v, w in ((u0, v0, 0.0), (u1, v1, math.hypot(u1 - u0, v1 - v0))):
                P_.append(tuple(p[q] + x[q] * u + y[q] * v for q in range(3)))
                UV.append((l * k + i * .3, (w + i * high) * k))
        T += [(n, n + 1, n + 3), (n, n + 3, n + 2)]
    for p, s in ((a, 1), (b, -1)):
        n = len(P_)
        for u, v in ring:
            P_.append(tuple(p[q] + x[q] * u + y[q] * v for q in range(3)))
            UV.append((u * k, v * k))
        T += [(n, n + 2, n + 1), (n, n + 3, n + 2)][::1] if s > 0 else [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    g = F_.part(P_, UV, T, W, 30)
    g = _outward(g, tuple((p + q) / 2 for p, q in zip(a, b)))
    if band in h.tiles:
        h.put(g, band, W)
    else:
        h.wear(g, only(band, 'even'), W)


def _outward(g, c):
    """a mesh whose faces all look away from c"""
    T = []
    for t in g.T:
        p, q, r = [g.P[i] for i in t]
        n = KB.cross(tuple(b - a for a, b in zip(p, q)), tuple(b - a for a, b in zip(p, r)))
        T.append(t if KB.dot(n, tuple((a + b + d) / 3 - e for a, b, d, e in zip(p, q, r, c))) >= 0 else t[::-1])
    g = F_.part(g.P, g.UV, T, g.W[0], 30)
    return g


def crate(h, W, c, size, turn=0.0, look=None):
    """a box of planks bound with gold"""
    sx, sy, sz = [q / 2.0 for q in size]
    a = math.radians(turn)
    at = lambda x, y, z: (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), c[2] + z)
    P_, UV, T = [], [], []
    for n, u, v, d, lu, lv in (((1, 0, 0), (0, 1, 0), (0, 0, 1), sx, sy, sz), ((-1, 0, 0), (0, -1, 0), (0, 0, 1), sx, sy, sz), ((0, 1, 0), (-1, 0, 0), (0, 0, 1), sy, sx, sz),
                               ((0, -1, 0), (1, 0, 0), (0, 0, 1), sy, sx, sz), ((0, 0, 1), (0, 1, 0), (-1, 0, 0), sz, sy, sx)):
        i = len(P_)
        for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y, z = [n[k] * d + u[k] * p * lu + v[k] * q * lv for k in range(3)]
            P_.append(at(x, y, z + sz))
            UV.append(((p + 1) * lu / h.tiles['planks'], (1 - q) * lv / h.tiles['planks']))
        T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    h.put(F_.part(P_, UV, T, W, 20), 'planks', W)
    t = min(size) * .09
    for x in (-sx, sx):
        for y in (-sy, sy):
            beam(h, W, at(x, y, 0), at(x, y, 2 * sz + t * .4), t * 1.6, t * 1.6, 'gold')


def barrel(h, W, c, r, high, along=None, n=10):
    """a cask with hoops of gold; along: it lies in that direction"""
    rows = [(r * .74, high * .04), (r * .80, 0), (r * .88, high * .13), (r * .93, high * .15), (r * .97, high * .22), (r * 1.0, high * .40), (r * 1.0, high * .60), (r * .97, high * .78),
            (r * .93, high * .85), (r * .88, high * .87), (r * .80, high), (r * .74, high * .96), (0, high * .96)]
    bands = ['planks|', 'planks|', 'gold', 'gold', 'planks|', 'planks|', 'planks|', 'gold', 'gold', 'planks|', 'planks|', 'planks']
    if along:
        rows = [(0, high * .04)] + rows
        bands = ['planks'] + bands
        lathe(h, W, rows, bands, n, how=_beam((c[0] - along[0] * high / 2, c[1] - along[1] * high / 2, c[2] + r), along))
    else:
        lathe(h, W, rows, bands, n, c)


def hedge(h, W, path, wide=7.0, high=16.0, seed=1, tag='leaf', step=11.0, closed=False):
    """clipped leaves along a path of points on the ground"""
    long = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
    n = max(2, int(long / step))
    line = F_.even(path, n)
    rnd = random.Random(seed)
    form = [(-1.0, -.05), (-1.06, .42), (-.86, .86), (-.30, 1.04), (.30, 1.04), (.86, .86), (1.06, .42), (1.0, -.05)]
    bumps = [[(rnd.uniform(-.13, .13), rnd.uniform(-.09, .09)) for _ in form] for _ in range(n + 1)]
    k = 1.0 / h.tiles[tag]
    size = [0.0]
    for a, b in zip(form, form[1:]):
        size.append(size[-1] + math.hypot((b[0] - a[0]) * wide, (b[1] - a[1]) * high))

    def ring(f):
        b = bumps[min(n, int(round(f * n)))]
        s = .72 if not closed and (f < .001 or f > .999) else 1.0
        return [((x + p) * wide * s, (z + q if z > 0 else z) * high * (s if z > 0 else 1)) for (x, z), (p, q) in zip(form, b)]
    g = F_.sweep(line, ring, lambda f, q: (f * long * k, size[min(len(size) - 1, int(round(q * (len(form) - 1))))] * k), W, crease=70.0)
    h.put(g, tag, W)


def arc(c, r, a0, a1, n=16):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / float(n))), c[2]) for i in range(n + 1)]


def stairs(h, W, c, a0, a1, rows, ground=0.0, look=None, n=14):
    """steps in a sector of a circle round c: rows [(radius, height)] of their front edges, the upper one first"""
    line = [rows[0]]
    for (r0, _), (r1, z1) in zip(rows, rows[1:]):
        line += [(r0, z1), (r1, z1)]
    line.append((rows[-1][0], ground))
    P_, T = [], []
    for q0, q1 in zip(line, line[1:]):
        i = len(P_)
        for r, z in (q0, q1):
            P_ += [(x, y, c[2] + z) for x, y, _ in arc(c, r, a0, a1, n)]
        for k in range(n):
            T += [(i + k, i + n + 1 + k, i + n + 2 + k), (i + k, i + n + 2 + k, i + k + 1)]
    h.wear(F_.part(P_, [(0.0, 0.0)] * len(P_), T, W, 30), look or h.steps, W)


def flight(h, W, at, deg, wide, high, deep, n=5, cheek=0.0, look=None, side='wall'):
    """a straight flight of n steps: the middle of its upper edge at `at`, it goes down towards deg, `high` in all; cheek: how thick
    the walls on both sides of it are"""
    a = math.radians(deg)
    out, left = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    place = lambda x, y, z: (at[0] + out[0] * x + left[0] * y, at[1] + out[1] * x + left[1] * y, at[2] + z)
    line = [(0.0, 0.0)]                                         # (out, down) from the upper edge to the foot
    for i in range(1, n):
        x = deep * i / float(n - 1)
        line += [(line[-1][0], -high * i / float(n)), (x, -high * i / float(n))]
    line.append((deep, -high))
    P_, T = [], []
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        i = len(P_)
        P_ += [place(x0, -wide / 2, z0), place(x0, wide / 2, z0), place(x1, -wide / 2, z1), place(x1, wide / 2, z1)]
        T += [(i, i + 2, i + 3), (i, i + 3, i + 1)]
    h.wear(F_.part(P_, [(0.0, 0.0)] * len(P_), T, W, 30), look or h.steps, W)
    if cheek:
        rise = high / float(n) * .9
        form = [(-1.0, rise), (deep * .10, rise), (deep + 3, rise - high + rise * .8), (deep + 7, rise - high), (deep + 7, -high), (-1.0, -high)]
        for s in (-1, 1):
            y0, y1 = s * wide / 2, s * (wide / 2 + cheek)
            P_, T = [], []
            for y in (y0, y1):
                i = len(P_)
                P_ += [place(x, y, z) for x, z in form]
                T += [(i, i + k, i + k + 1) for k in range(1, len(form) - 1)]
            for (x0, z0), (x1, z1) in zip(form[:-2], form[1:-1]):
                i = len(P_)
                P_ += [place(x0, y0, z0), place(x0, y1, z0), place(x1, y0, z1), place(x1, y1, z1)]
                T += [(i, i + 2, i + 3), (i, i + 3, i + 1)]
            g = _outward(F_.part(P_, [(0.0, 0.0)] * len(P_), T, W, 30), place(deep * .4, (y0 + y1) / 2, -high * .72))
            h.wear(g, lambda c: ('marble', 'even') if c.up > .5 else (side, 'even'), W)


# --------------------------------------------------------------------------- where a piece of a mesh lies
def reach(g, deg, z, c=(0, 0)):
    """how far from c a mesh goes out in a direction at the height z"""
    d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
    far = 0.0
    for t in g.T:
        p = [g.P[i] for i in t]
        cut_ = []
        for a, b in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0])):
            if (a[2] - z) * (b[2] - z) < 0:
                f = (z - a[2]) / (b[2] - a[2])
                cut_.append((a[0] + (b[0] - a[0]) * f - c[0], a[1] + (b[1] - a[1]) * f - c[1]))
        if len(cut_) == 2:
            (x0, y0), (x1, y1) = cut_
            s0, s1 = x0 * d[1] - y0 * d[0], x1 * d[1] - y1 * d[0]
            if s0 * s1 <= 0 and s0 != s1:
                f = s0 / (s0 - s1)
                far = max(far, (x0 + (x1 - x0) * f) * d[0] + (y0 + (y1 - y0) * f) * d[1])
    return far


def size_of(p):
    return [b - a for a, b in p.at]


def inside(p, x=None, y=None, z=None):
    """the middle of a piece lies within these bounds"""
    return all(r is None or r[0] <= (a + b) / 2 <= r[1] for r, (a, b) in zip((x, y, z), p.at))
