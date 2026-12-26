"""Weapons, spikes, fins, snakes and jewels made for the rebuilt Reforged bodies: every piece is a smooth lofted surface with a
place of its own in one picture, painted from its form (rf_kit.bake).

s = Shop(W)                 W: the bones that carry what follows ({bone: share} or a function of the point)
s.rod / blade / ring / ...  pieces, each of a kind: KINDS
geo, picture = s.done()     one mesh and its picture"""
import math

import forge as F
import kitbash as KB
import rf_kit as K

add = lambda a, b, k=1.0: tuple(x + y * k for x, y in zip(a, b))
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
mix = lambda a, b, f: tuple(x + (y - x) * f for x, y in zip(a, b))


def length(v):
    return math.sqrt(KB.dot(v, v))


def scales(rows, cols, deep=.16):
    """a pattern of overlapping scales"""
    def at(u, v, p):
        y = v * rows
        i = math.floor(y)
        x = u * cols + (.5 if i % 2 else 0)
        a, b = (x - math.floor(x)) * 2 - 1, y - i
        d = math.hypot(a * .9, b * .95)
        return deep * (.9 - 1.6 * max(0.0, d - .55) - (1.0 if d > 1.0 else 0.0))
    return at


def rings(n, deep=.14, sharp=2.0):
    """grooves round a horn or a belly"""
    return lambda u, v, p: deep * ((abs(math.sin(math.pi * v * n))) ** (1 / sharp) * 1.6 - 1.0)


def rays(n, deep=.2):
    """the bones of a fin, from its root (v 0) to its edge"""
    def at(u, v, p):
        x = u * n
        d = abs(x - round(x))
        return deep * (1.5 * max(0.0, 1 - d * 7) - .35) + .16 * (1 - v) - .10 * v * math.sin(x * math.pi) ** 2
    return at


def skin_of(low, high, share=.6):
    """the player's colour where a fin is thin: between its bones"""
    return lambda u, v, p, l: share * F.step(low, low + .08, l) * (1 - F.step(high - .06, high, l))


def folds(n, deep=.16, slant=.35):
    """cloth wound round something"""
    def at(u, v, p):
        x = v * n + u * slant * n
        f = x - math.floor(x)
        return deep * (1.1 * math.sin(math.pi * f) ** .6 - .75 - (.9 if f < .07 else 0.0))
    return at


# kind: (ramp, form, grain, pattern[, team: function(u, v, point, light) -> share of the player's colour])
IRON = [(0, (10, 11, 13)), (70, (36, 39, 44)), (128, (74, 78, 84)), (185, (122, 126, 132)), (255, (206, 210, 214))]
KINDS = {
    'iron': (IRON, 1.05, .12, None), 'gold': (K.GOLD, 1.15, .07, None), 'steel': (K.STEEL, 1.15, .06, None), 'bronze': (K.BRONZE, 1.1, .10, None),
    'bone': (K.BONE, 1.0, .10, None), 'wood': (K.WOOD, .9, .16, None), 'leather': (K.LEATHER, .9, .12, None),
}


def outward(g):
    """a closed piece with its faces to the outside"""
    c = tuple(sum(p[k] for p in g.P) / len(g.P) for k in range(3))
    v = 0.0
    for t in g.T:
        a, b, d = [sub(g.P[i], c) for i in t]
        v += KB.dot(a, KB.cross(b, d))
    if v < 0:
        g.T = [t[::-1] for t in g.T]
        g.N = [tuple(-x for x in n) for n in g.N]
    return g


class Shop(object):
    def __init__(self, W, kinds=None):
        self.W, self.items, self.kinds = W, [], dict(KINDS, **(kinds or {}))

    def put(self, g, kind, wide, long_):
        """a mesh with uv 0..1; wide, long_: how large it is along u and v (for its share of the picture)"""
        ramp, form, grain, pattern = self.kinds[kind][:4]
        g.stops, g.form, g.grain, g.UV0 = ramp, form, grain, list(g.UV)
        if len(self.kinds[kind]) > 4:
            g.team = self.kinds[kind][4]
        if pattern:
            g.pattern = pattern
        self.items.append((g, max(wide, .5), max(long_, .5)))
        return g

    # ---- pieces
    def rod(self, pts, r, kind='wood', sides=8, n=None, up=(0, 0, 1), wide=1.0, W=None, ends=True, crease=50, share=1.0):
        """a round bar along pts; r: number, or function of 0..1"""
        r_ = r if callable(r) else lambda f: r
        line = F.curve(pts, n or max(2, 3 * (len(pts) - 1))) if len(pts) > 2 else F.even(pts, n or 2)
        l = sum(length(sub(a, b)) for a, b in zip(line, line[1:]))
        big = max(r_(i / 10.0) for i in range(11))
        g = F.sweep(line, lambda f: F.circle(sides, max(r_(f), .02) * wide, max(r_(f), .02)), lambda f, q: (q, f), W or self.W, up, crease=crease)
        return self.put(outward(g), kind, 2 * math.pi * big * share, l * share)

    def spike(self, base, tip, r, kind='bone', sides=7, bend=(0, 0, 0), n=5, W=None, power=1.0):
        m = add(mix(base, tip, .5), bend)
        d = KB.unit(sub(tip, base))
        up = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
        return self.rod([base, m, tip], lambda f: r * max(0.0, 1 - f) ** power, kind, sides, n, up, W=W)

    def ring(self, c, axis, r, thick, kind='gold', n=20, sides=8, a0=0.0, a1=360.0, ref=(0, 0, 1), W=None, wide=1.0, oval=1.0, high=1.0):
        """a hoop, or a part of one from a0 to a1 degrees"""
        X = KB.unit(axis)
        if abs(KB.dot(X, KB.unit(ref))) > .95:
            ref = (1, 0, 0)
        A = KB.unit(sub(ref, tuple(KB.dot(ref, X) * x for x in X)))
        B = KB.cross(X, A)
        full = a1 - a0 >= 359.9
        ps = [tuple(c[k] + r * (A[k] * math.cos(t) + B[k] * math.sin(t) * oval) for k in range(3))
              for t in [math.radians(a0 + (a1 - a0) * i / float(n)) for i in range(n if full else n + 1)]]
        g = F.sweep(ps, lambda f: F.circle(sides, thick * high, thick * wide), lambda f, q: (q, f), W or self.W, X, closed=full, crease=60)
        return self.put(self._hoop(g, c), kind, 2 * math.pi * thick, 2 * math.pi * r * (a1 - a0) / 360.0)

    @staticmethod
    def _hoop(g, c):
        """a ring's faces point away from its bar: at its widest that is away from the middle c"""
        i = max(range(len(g.P)), key=lambda i: length(sub(g.P[i], c)))
        if KB.dot(g.N[i], sub(g.P[i], c)) < 0:
            g.T = [t[::-1] for t in g.T]
            g.N = [tuple(-x for x in n) for n in g.N]
        return g

    def ball(self, c, r, kind='gold', n=12, m=8, W=None, axis=(0, 0, 1), tall=1.0):
        X = KB.unit(axis)
        ref = (1, 0, 0) if abs(X[0]) < .9 else (0, 1, 0)
        A = KB.unit(sub(ref, tuple(KB.dot(ref, X) * x for x in X)))
        B = KB.cross(X, A)
        rows, uvs = [], []
        for i in range(m + 1):
            t = math.pi * i / m
            rows.append([tuple(c[k] + r * (math.sin(t) * (A[k] * math.cos(a) + B[k] * math.sin(a)) - math.cos(t) * tall * X[k]) for k in range(3))
                         for a in [2 * math.pi * j / n for j in range(n + 1)]])
            uvs.append([(j / float(n), i / float(m)) for j in range(n + 1)])
        return self.put(outward(F.loft(rows, uvs, W or self.W, False, 70)), kind, 2 * math.pi * r, math.pi * r)

    def blade(self, base, tip, side, wide, thick, kind='steel', shape=None, n=10, bend=0.0, W=None, ridge=.5):
        """a two-edged blade from base to tip. side: across its width; shape(f): width share along it (default a leaf);
        bend: how far its middle bows to the side"""
        shape = shape or (lambda f: (1 - f) ** .75 * (.72 + 1.2 * f))
        d = sub(tip, base)
        S = KB.unit(sub(side, tuple(KB.dot(side, KB.unit(d)) * x for x in KB.unit(d))))
        T_ = KB.cross(KB.unit(d), S)
        rows, uvs = [], []
        for i in range(n + 1):
            f = i / float(n)
            c = add(add(base, d, f), S, bend * math.sin(math.pi * f))
            w = max(.02, wide * shape(f)) / 2
            t = max(.02, thick * (1 - f * .8)) / 2
            row = [(-w, 0), (-w * ridge, t * .8), (0, t), (w * ridge, t * .8), (w, 0), (w * ridge, -t * .8), (0, -t), (-w * ridge, -t * .8), (-w, 0)]
            rows.append([add(add(c, S, x), T_, y) for x, y in row])
            uvs.append([(q, f) for q in (0, .12, .25, .38, .5, .62, .75, .88, 1.0)])
        return self.put(outward(F.loft(rows, uvs, W or self.W, True, 28)), kind, 2.1 * wide, length(d))

    def plate(self, rows, thick, kind='steel', W=None, crease=38, share=1.0):
        """a curved plate over rows of points, `thick` strong (its back is thick below its face)"""
        n, m = len(rows), len(rows[0])
        N = []
        for i in range(n):
            q = []
            for j in range(m):
                a = sub(rows[min(n - 1, i + 1)][j], rows[max(0, i - 1)][j])
                b = sub(rows[i][min(m - 1, j + 1)], rows[i][max(0, j - 1)])
                q.append(KB.unit(KB.cross(b, a)))
            N.append(q)
        out = [[(add(p, N[i][j], -thick)) for j, p in enumerate(r)] for i, r in enumerate(rows)]
        full = [r + o[::-1] + r[:1] for r, o in zip(rows, out)]
        k = [j / float(m - 1) * .42 for j in range(m)]
        us = k + [1.0 - .08 - x for x in k[::-1]] + [1.0]
        uvs = [[(u, i / float(n - 1)) for u in us] for i in range(n)]
        g = F.loft(full, uvs, W or self.W, True, crease)
        for i, flip in ((0, False), (n - 1, True)):                 # the two open edges
            e = F.loft([rows[i], out[i]], [[(x, uvs[i][0][1]) for x in k]] * 2, W or self.W, flip, crease)
            for a in ('P', 'N', 'UV', 'W'):
                pass
            g = KB.join(g, e)
        wide = max(sum(length(sub(a, b)) for a, b in zip(r, r[1:])) for r in rows)
        long_ = max(sum(length(sub(rows[i][j], rows[i + 1][j])) for i in range(n - 1)) for j in range(m))
        return self.put(g, kind, wide * 2.2 * share, long_ * share)

    def sheet(self, rows, kind, W=None, both=True, crease=70, share=1.0):
        """a thin skin over rows of points (a fin, cloth): seen from both sides if the material is two-sided"""
        n, m = len(rows), len(rows[0])
        uvs = [[(j / float(m - 1), i / float(n - 1)) for j in range(m)] for i in range(n)]
        g = F.loft(rows, uvs, W or self.W, False, crease)
        wide = max(sum(length(sub(a, b)) for a, b in zip(r, r[1:])) for r in rows)
        long_ = max(sum(length(sub(rows[i][j], rows[i + 1][j])) for i in range(n - 1)) for j in range(m))
        return self.put(g, kind, wide * share, long_ * share)

    def chain(self, p, q, link, thick, kind='steel', sag=0.0, W=None):
        """links from p to q"""
        n = max(1, int(round((length(sub(q, p)) + sag) / (link * .72))))
        line = [add(mix(p, q, i / float(n)), (0, 0, -1), sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i, (a, b) in enumerate(zip(line, line[1:])):
            d = KB.unit(sub(b, a))
            s = KB.unit(KB.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))
            ax = s if i % 2 else KB.cross(d, s)
            self.ring(mix(a, b, .5), ax, link * .30, thick, kind, 8, 5, ref=d, W=W, oval=1.0)

    def snake(self, pts, r, kind, head=True, W=None, n=12, sides=8):
        """a snake along pts, its head at the end"""
        self.rod(pts, lambda f: r * (min(1.0, .55 + f * 1.3) if f < .8 else 1.0 - (f - .8) * .9), kind, sides, n, W=W)
        if head:
            a, b = F.curve(pts, 12)[-2:] if len(pts) > 2 else pts[-2:]
            d = KB.unit(sub(b, a))
            self.ball(add(b, d, r * 1.2), r * 1.28, kind, 10, 6, W, d, 1.55)

    # ---- together
    def done(self, size=256, seed=1, far=.10, level=.52):
        """(one mesh, (picture, False)): the pieces laid into one picture on shelves, each as large as it is"""
        from PIL import Image
        W, H = size if isinstance(size, tuple) else (size, size)
        area = sum(w * h for _, w, h in self.items)
        k = math.sqrt(W * H * .86 / max(area, 1e-6))
        while True:
            spots, x, y, row = [], 1, 1, 0
            for i in sorted(range(len(self.items)), key=lambda i: -min(self.items[i][2] * k, H * .97)):
                _, w, h = self.items[i]
                w, h = max(5, int(min(w * k, W * .97))), max(5, int(min(h * k, H * .97)))
                if x + w + 1 > W:
                    x, y, row = 1, y + row + 2, 0
                spots.append((i, x, y, w, h))
                x, row = x + w + 2, max(row, h)
            if y + row + 1 <= H:
                break
            k *= .95
        geos = []
        for i, x, y, w, h in spots:
            g = self.items[i][0]
            g.UV = [((x + .5 + u * (w - 1)) / W, (y + .5 + v * (h - 1)) / H) for u, v in g.UV0]
            geos.append(g)
        pic = K.bake(geos, size=(W, H), seed=seed, far=far, level=level)
        out = KB.join(*geos)
        for a in ('stops', 'form', 'grain', 'pattern', 'UV0', 'team'):
            out.__dict__.pop(a, None)
        return out, pic
