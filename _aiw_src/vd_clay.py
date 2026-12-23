"""Modelling living things by numbers (vd_flesh.py and the modules of the Void's units use it): round limbs that melt into
each other and hollows cut out of them, turned into a mesh with few triangles where little happens, laid out on one
texture and painted point by point with the light, the shade in the folds and whatever the skin is made of.

    c = Clay()
    c.add(a, b, ra, rb, {bone: 1}, k=3, tag='skin')         # a limb from a to b, melting into the ones before over k units
    c.cut(a, b, ra, rb, k=1, tag='mouth')                   # a hollow
    c.fine(a, b, r, k=.6)                                   # too small for the mesh, seen only in the paint
    g = c.mesh(1.6, 5000, half=True)                        # half a body (y >= 0), to be mirrored with both(g, bones)
    s = Skin([(g, 'module', 'function', args, density)], 1024)      # function(args) -> object with paint(p, n, info)
    s.lay(); picture, glow, used = s.bake()

Pure Python and Pillow; the paint runs in several processes."""
import heapq
import math
import random
import struct
from array import array

import kitbash as KB

INF = 1e9


def _add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def flip(p):
    return (p[0], -p[1], p[2])


class Clay(object):
    CELL = 8.0

    def __init__(self):
        self.ops = []
        self.grid = {}
        self.rough = {}

    # ------------------------------------------------------------------ building
    def _op(self, a, b, ra, rb, W, k, tag, flat, kind, name):
        d = _sub(b, a)
        l2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
        m = None
        if flat:                        # [(direction, how much wider that way)]
            m = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
            for f, s in (flat if isinstance(flat, list) else [flat]):
                f = KB.unit(f)
                c = 1.0 / s - 1.0
                m = [[m[i][j] + c * f[i] * sum(f[x] * m[x][j] for x in range(3)) for j in range(3)] for i in range(3)]
        shares = W if callable(W) or W is None else (lambda t, w=W: w)
        self.ops.append((a[0], a[1], a[2], d[0], d[1], d[2], 1.0 / l2 if l2 > 1e-9 else 0.0, float(ra), float(rb - ra), float(k), kind, m, shares, tag, name))
        self.grid, self.rough = {}, {}

    def add(self, a, b, ra, rb=None, W=None, k=3.0, tag='skin', flat=None, name=''):
        """a round limb from a to b; W: {bone: share} or a function of 0..1 along it; flat: (direction, times wider)"""
        self._op(a, b, ra, ra if rb is None else rb, W, k, tag, flat, 0, name)
        return self

    def pair(self, a, b, ra, rb=None, W=None, k=3.0, tag='skin', flat=None, name='', mirror=None):
        """the same limb on both sides (y and -y); mirror: {bone: bone of the other side}"""
        self.add(a, b, ra, rb, W, k, tag, flat, name)
        fl = None if flat is None else [(flip(f), s) for f, s in (flat if isinstance(flat, list) else [flat])]
        o = mirror or {}
        if callable(W):
            V = lambda t: {o.get(b_, b_): w for b_, w in W(t).items()}
        else:
            V = None if W is None else {o.get(b_, b_): w for b_, w in W.items()}
        self.add(flip(a), flip(b), ra, rb, V, k, tag, fl, name)
        return self

    def cut(self, a, b, ra, rb=None, k=1.0, tag='hollow', flat=None, both=False):
        self._op(a, b, ra, ra if rb is None else rb, None, k, tag, flat, 1, '')
        if both:
            fl = None if flat is None else [(flip(f), s) for f, s in (flat if isinstance(flat, list) else [flat])]
            self._op(flip(a), flip(b), ra, ra if rb is None else rb, None, k, tag, fl, 1, '')
        return self

    def fine(self, a, b, ra, rb=None, k=.7, tag=None, cut=False, flat=None, both=True):
        """a detail for the paint only: a ridge or (cut) a groove"""
        for s in ((0, 1) if both else (0,)):
            f = flip if s else (lambda p: p)
            fl = None if flat is None else [(f(x), y) for x, y in (flat if isinstance(flat, list) else [flat])]
            self._op(f(a), f(b), ra, ra if rb is None else rb, None, k, tag, fl, 3 if cut else 2, '')
        return self

    def path(self, pts, rad, W=None, k=2.0, tag='skin', flat=None, how='add', **kw):
        """limbs along a line; rad(f) at 0..1 of it, W: shares or function of 0..1"""
        import forge as F
        n = kw.pop('n', max(2, len(pts) * 2))
        q = F.curve(pts, n) if len(pts) > 2 else F.even(pts, n)
        for i in range(len(q) - 1):
            f0, f1 = i / float(len(q) - 1), (i + 1) / float(len(q) - 1)
            r0, r1 = (rad(f0), rad(f1)) if callable(rad) else (rad, rad)
            if how == 'add':
                V = (lambda t, u=f0, v=f1: W(u + (v - u) * t)) if callable(W) else W
                self.add(q[i], q[i + 1], r0, r1, V, k, tag, flat)
            elif how == 'cut':
                self.cut(q[i], q[i + 1], r0, r1, k, tag, flat, **kw)
            else:
                self.fine(q[i], q[i + 1], r0, r1, k, tag, how == 'groove', flat, **kw)
        return self

    # ------------------------------------------------------------------ asking
    @staticmethod
    def _one(o, x, y, z):
        x -= o[0]
        y -= o[1]
        z -= o[2]
        t = (x * o[3] + y * o[4] + z * o[5]) * o[6]
        t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
        x -= o[3] * t
        y -= o[4] * t
        z -= o[5] * t
        m = o[11]
        if m is None:
            return math.sqrt(x * x + y * y + z * z) - o[7] - o[8] * t
        l0 = math.sqrt(x * x + y * y + z * z) + 1e-9
        a, b, c = m
        u = a[0] * x + a[1] * y + a[2] * z
        v = b[0] * x + b[1] * y + b[2] * z
        w = c[0] * x + c[1] * y + c[2] * z
        l = math.sqrt(u * u + v * v + w * w) + 1e-9
        r = o[7] + o[8] * t
        return (l - r) * l0 / l if l > .12 * r else l - r

    def _near(self, x, y, z, fine):
        C = self.CELL
        key = (int(x // C), int(y // C), int(z // C), fine)
        r = self.grid.get(key)
        if r is None:
            mx, my, mz = (key[0] + .5) * C, (key[1] + .5) * C, (key[2] + .5) * C
            ds = [self._one(o, mx, my, mz) for o in self.ops]
            d0 = min([d for d, o in zip(ds, self.ops) if o[10] == 0] or [INF])
            R = C * .87
            r = []
            for d, o in zip(ds, self.ops):
                if o[10] >= 2 and not fine:
                    continue
                if o[10] in (0, 2):
                    if d < d0 + 2 * R + o[9]:
                        r.append(o)
                elif d < 2 * R + o[9] + max(0.0, -d0):
                    r.append(o)
            self.grid[key] = r
        return r

    def dist(self, x, y, z, fine=False):
        d = INF
        for o in self._near(x, y, z, fine):
            e, k = self._one(o, x, y, z), o[9]
            if o[10] in (0, 2):
                h = k - abs(d - e)
                if e < d:
                    d = e
                if h > 0:
                    d -= h * h * .25 / k
            else:
                e = -e
                h = k - abs(d - e)
                if e > d:
                    d = e
                if h > 0:
                    d += h * h * .25 / k
        return d

    def full(self, x, y, z, fine=False):
        """(distance, normal, {bone: share}, {tag: share}, the limb that counts most, place along it)"""
        d, nx, ny, nz = INF, 0.0, 0.0, 1.0
        W, G, main, mt, mw = {}, {}, None, 0.0, 0.0
        for o in self._near(x, y, z, fine):
            px, py, pz = x - o[0], y - o[1], z - o[2]
            t = (px * o[3] + py * o[4] + pz * o[5]) * o[6]
            t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
            px -= o[3] * t
            py -= o[4] * t
            pz -= o[5] * t
            m, r = o[11], o[7] + o[8] * t
            l0 = math.sqrt(px * px + py * py + pz * pz) + 1e-9
            if m is None:
                e, u, v, w = l0 - r, px / l0, py / l0, pz / l0
            else:
                a, b, c = m
                u, v, w = a[0] * px + a[1] * py + a[2] * pz, b[0] * px + b[1] * py + b[2] * pz, c[0] * px + c[1] * py + c[2] * pz
                l = math.sqrt(u * u + v * v + w * w) + 1e-9
                e = (l - r) * l0 / l if l > .12 * r else l - r
                u, v, w = a[0] * u + b[0] * v + c[0] * w, a[1] * u + b[1] * v + c[1] * w, a[2] * u + b[2] * v + c[2] * w
                l = math.sqrt(u * u + v * v + w * w) + 1e-9
                u, v, w = u / l, v / l, w / l
            k, add = o[9], o[10] in (0, 2)
            if not add:
                e, u, v, w = -e, -u, -v, -w
            h = max(0.0, k - abs(d - e)) / k
            s = h * h * .5
            if (e < d) if add else (e > d):
                f = 1.0 - s
                d = e
            else:
                f = s
            d += (-s if add else s) * k * .5
            if f <= 0.0:
                continue
            nx, ny, nz = nx + (u - nx) * f, ny + (v - ny) * f, nz + (w - nz) * f
            if o[13] is not None:
                for q in G:
                    G[q] *= 1.0 - f
                G[o[13]] = G.get(o[13], 0.0) + f
            if o[12] is not None:
                for q in W:
                    W[q] *= 1.0 - f
                for q, g in o[12](t).items():
                    W[q] = W.get(q, 0.0) + g * f
                mw *= 1.0 - f
                if f > mw:
                    main, mt, mw = o, t, f
        l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return d, (nx / l, ny / l, nz / l), W, G, main, mt

    def onto(self, p, steps=3, fine=False):
        n = (0.0, 0.0, 1.0)
        for _ in range(steps):
            r = self.full(p[0], p[1], p[2], fine)
            d, n = r[0], r[1]
            p = (p[0] - n[0] * d, p[1] - n[1] * d, p[2] - n[2] * d)
        return p, n

    # ------------------------------------------------------------------ mesh
    def mesh(self, h, want=None, half=False, keep=None, care=None, soft=0):
        """the surface as a Geo without a picture: first one point per cell of h units, then merged down to `want`
        triangles, most where the surface bends; care(p): how much a place matters (1: as any other); keep(p): False
        where nothing is needed; half: only y >= 0, its cut lies exactly at y = 0; soft: neighbours share their bones"""
        one, S = self._one, set()
        for o in self.ops:
            if o[10]:
                continue
            m = max(o[7], o[7] + o[8]) * (1.0 if o[11] is None else 1.0 / max(1e-3, min(math.sqrt(sum(c * c for c in r)) for r in o[11]))) + 2 * h
            lo = [int(math.floor((min(o[i], o[i] + o[i + 3]) - m) / h - .5)) for i in range(3)]
            hi = [int(math.ceil((max(o[i], o[i] + o[i + 3]) + m) / h + .5)) for i in range(3)]
            if half:
                lo[1] = max(lo[1], -1)
            lim, deep = 1.8 * h + o[9] * .3, -1.8 * h - o[9] * .6
            for i in range(lo[0], hi[0] + 1):
                for j in range(lo[1], hi[1] + 1):
                    for l in range(lo[2], hi[2] + 1):
                        d = one(o, (i + .5) * h, (j + .5) * h, (l + .5) * h)
                        if deep < d < lim:
                            S.add((i, j, l))
        for o in self.ops:                  # the walls of the hollows
            if o[10] != 1:
                continue
            m = max(o[7], o[7] + o[8]) * (1.0 if o[11] is None else 1.0 / max(1e-3, min(math.sqrt(sum(c * c for c in r)) for r in o[11]))) + 2 * h
            lo = [int(math.floor((min(o[i], o[i] + o[i + 3]) - m) / h - .5)) for i in range(3)]
            hi = [int(math.ceil((max(o[i], o[i] + o[i + 3]) + m) / h + .5)) for i in range(3)]
            if half:
                lo[1] = max(lo[1], -1)
            for i in range(lo[0], hi[0] + 1):
                for j in range(lo[1], hi[1] + 1):
                    for l in range(lo[2], hi[2] + 1):
                        if abs(one(o, (i + .5) * h, (j + .5) * h, (l + .5) * h)) < 1.8 * h + o[9] * .6:
                            S.add((i, j, l))
        val = {c: self.dist((c[0] + .5) * h, (c[1] + .5) * h, (c[2] + .5) * h) for c in S}
        P, at, T = [], {}, []
        edges = ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7))

        def cell(c):
            i = at.get(c)
            if i is None:
                cs = [(c[0] + x, c[1] + y, c[2] + z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
                vs = [val.get(q) for q in cs]
                q, n = [0.0, 0.0, 0.0], 0
                for x, y in edges:
                    u, v = vs[x], vs[y]
                    if u is None or v is None or (u < 0) == (v < 0):
                        continue
                    t = u / (u - v)
                    n += 1
                    for m in range(3):
                        q[m] += (cs[x][m] + .5 + (cs[y][m] - cs[x][m]) * t) * h
                i = at[c] = len(P)
                P.append(tuple(v / n for v in q) if n else tuple((c[m] + 1.0) * h for m in range(3)))
            return i
        for (i, j, l), v in val.items():
            if v >= 0 or (half and j < 0):
                continue
            for ax in range(3):
                for sg in (1, -1):
                    nb = [i, j, l]
                    nb[ax] += sg
                    o = val.get(tuple(nb))
                    if o is None or o < 0 or (half and nb[1] < 0):
                        continue
                    base = [i, j, l]
                    base[ax] += 0 if sg > 0 else -1
                    b1, b2 = (ax + 1) % 3, (ax + 2) % 3
                    ring = []
                    for x, y in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                        c = list(base)
                        c[b1] += x
                        c[b2] += y
                        ring.append(cell(tuple(c)))
                    if sg < 0:
                        ring.reverse()
                    a, b, c, d = ring
                    p, q, r, s = P[a], P[b], P[c], P[d]
                    if sum((p[m] - r[m]) ** 2 for m in range(3)) <= sum((q[m] - s[m]) ** 2 for m in range(3)):
                        T += [(a, b, c), (a, c, d)]
                    else:
                        T += [(a, b, d), (b, c, d)]
        edge = {i for c, i in at.items() if half and c[1] == -1}
        for i in range(len(P)):
            p, n = self.onto(P[i], 2)
            if sum((x - y) ** 2 for x, y in zip(p, P[i])) < (h * .9) ** 2:
                P[i] = p
            if i in edge:
                P[i] = (P[i][0], 0.0, P[i][2])
        if keep is not None:
            T = [t for t in T if keep(tuple(sum(P[i][m] for i in t) / 3.0 for m in range(3)))]
        if want and len(T) > want:
            P, T, edge = thin(P, T, want, edge, care)
        used = sorted({i for t in T for i in t})
        new = {i: k for k, i in enumerate(used)}
        g = KB.Geo.__new__(KB.Geo)
        g.P, g.N, g.W = [], [], []
        for i in used:
            p = P[i]
            for _ in range(2):
                r = self.full(*p)
                q = _add(p, r[1], -r[0])
                p = (q[0], 0.0, q[2]) if i in edge else q
            r = self.full(*p)
            n = r[1]
            if i in edge:
                n = KB.unit((n[0], 0.0, n[2]))
            w = {b: v for b, v in r[2].items() if v > .03}
            s = sum(w.values()) or 1.0
            g.P.append(p)
            g.N.append(n)
            g.W.append({b: v / s for b, v in w.items()})
        g.T = [tuple(new[i] for i in t) for t in T]
        g.UV = [(0.0, 0.0)] * len(g.P)
        g.mat, g.lod = 0, 0
        for _ in range(soft):
            nb = [set() for _ in g.P]
            for a, b, c in g.T:
                nb[a] |= {b, c}
                nb[b] |= {a, c}
                nb[c] |= {a, b}
            out = []
            for i, w in enumerate(g.W):
                q = {b: .5 * v for b, v in w.items()}
                for j in sorted(nb[i]):
                    for b, v in g.W[j].items():
                        q[b] = q.get(b, 0.0) + .5 * v / len(nb[i])
                q = {b: v for b, v in q.items() if v > .03}
                s = sum(q.values())
                out.append({b: v / s for b, v in q.items()})
            g.W = out
        return g


def thin(P, T, want, edge=(), care=None):
    """fewer triangles: the edge whose loss changes the surface least goes first. edge: points that stay at y = 0"""
    P, edge = list(P), set(edge)
    faces = {i: t for i, t in enumerate(T)}
    of = [set() for _ in P]
    for i, t in faces.items():
        for v in t:
            of[v].add(i)
    Q = [[0.0] * 10 for _ in P]

    def plane(n, d, w, vs):
        a, b, c = n
        q = (a * a * w, a * b * w, a * c * w, a * d * w, b * b * w, b * c * w, b * d * w, c * c * w, c * d * w, d * d * w)
        for v in vs:
            r = Q[v]
            for k in range(10):
                r[k] += q[k]
    for t in faces.values():
        p, q, r = P[t[0]], P[t[1]], P[t[2]]
        n = KB.cross(_sub(q, p), _sub(r, p))
        l = math.sqrt(KB.dot(n, n))
        if l < 1e-9:
            continue
        n = (n[0] / l, n[1] / l, n[2] / l)
        w = l * .5
        if care:
            w *= care(tuple((p[m] + q[m] + r[m]) / 3.0 for m in range(3)))
        plane(n, -KB.dot(n, p), w, t)
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):             # the open rim keeps its line
            if a in edge and b in edge and len(of[a] & of[b]) == 1:
                m = KB.cross(_sub(P[b], P[a]), n)
                k = math.sqrt(KB.dot(m, m))
                if k > 1e-9:
                    m = (m[0] / k, m[1] / k, m[2] / k)
                    plane(m, -KB.dot(m, P[a]), 4.0 * k * k, (a, b))
    ver = [0] * len(P)

    def cost(q, p):
        x, y, z = p
        return (q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y
                + q[7] * z * z + 2 * q[8] * z + q[9])

    def best(a, b):
        q = [u + v for u, v in zip(Q[a], Q[b])]
        ea, eb = a in edge, b in edge
        A, B = P[a], P[b]
        if ea and not eb:
            c = [A]
        elif eb and not ea:
            c = [B]
        else:
            c = [A, B, ((A[0] + B[0]) * .5, (A[1] + B[1]) * .5, (A[2] + B[2]) * .5)]
            a11, a12, a13, a22, a23, a33 = q[0], q[1], q[2], q[4], q[5], q[7]
            dt = a11 * (a22 * a33 - a23 * a23) - a12 * (a12 * a33 - a23 * a13) + a13 * (a12 * a23 - a22 * a13)
            if not ea and abs(dt) > 1e-4 * (abs(a11) + abs(a22) + abs(a33)) ** 3:
                r1, r2, r3 = -q[3], -q[6], -q[8]
                x = (r1 * (a22 * a33 - a23 * a23) - a12 * (r2 * a33 - a23 * r3) + a13 * (r2 * a23 - a22 * r3)) / dt
                y = (a11 * (r2 * a33 - a23 * r3) - r1 * (a12 * a33 - a23 * a13) + a13 * (a12 * r3 - r2 * a13)) / dt
                z = (a11 * (a22 * r3 - r2 * a23) - a12 * (a12 * r3 - r2 * a13) + r1 * (a12 * a23 - a22 * a13)) / dt
                m = c[2]
                l2 = (A[0] - B[0]) ** 2 + (A[1] - B[1]) ** 2 + (A[2] - B[2]) ** 2
                if (x - m[0]) ** 2 + (y - m[1]) ** 2 + (z - m[2]) ** 2 < l2:
                    c.append((x, y, z))
        e, p = min((cost(q, p), p) for p in c)
        l2 = (A[0] - B[0]) ** 2 + (A[1] - B[1]) ** 2 + (A[2] - B[2]) ** 2
        return e + 2e-5 * l2 * (abs(q[0]) + abs(q[4]) + abs(q[7])), p, q
    heap, count = [], 0
    pairs = {(min(a, b), max(a, b)) for t in faces.values() for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    for a, b in sorted(pairs):
        e, p, _ = best(a, b)
        heap.append((e, count, a, b, 0, 0, p))
        count += 1
    heapq.heapify(heap)
    while len(faces) > want and heap:
        e, _, a, b, va, vb, p = heapq.heappop(heap)
        if ver[a] != va or ver[b] != vb or not of[a] or not of[b]:
            continue
        shared = of[a] & of[b]
        if not shared:
            continue
        na = {v for f in of[a] for v in faces[f]} - {a}
        nb = {v for f in of[b] for v in faces[f]} - {b}
        if len(na & nb) != len(shared) or (a in edge and b in edge and len(shared) != 1):
            continue
        bad = False
        for v, o in ((a, b), (b, a)):
            for f in of[v]:
                if f in shared:
                    continue
                t = faces[f]
                q = [P[i] for i in t]
                n0 = KB.cross(_sub(q[1], q[0]), _sub(q[2], q[0]))
                q = [p if i == v else P[i] for i in t]
                n1 = KB.cross(_sub(q[1], q[0]), _sub(q[2], q[0]))
                l0, l1 = math.sqrt(KB.dot(n0, n0)), math.sqrt(KB.dot(n1, n1))
                if l1 < 1e-7 or KB.dot(n0, n1) < .35 * l0 * l1:
                    bad = True
                    break
                e2 = max(KB.dot(x, x) for x in (_sub(q[1], q[0]), _sub(q[2], q[1]), _sub(q[0], q[2])))
                if l1 < .10 * e2 and l1 / e2 < .8 * l0 / max(1e-9, max(KB.dot(x, x) for x in (_sub(P[t[1]], P[t[0]]), _sub(P[t[2]], P[t[1]]), _sub(P[t[0]], P[t[2]])))):
                    bad = True
                    break
            if bad:
                break
        if bad:
            continue
        P[a] = p
        Q[a] = [u + v for u, v in zip(Q[a], Q[b])]
        if b in edge:
            edge.add(a)
        for f in shared:
            for v in faces[f]:
                of[v].discard(f)
            del faces[f]
        for f in list(of[b]):
            faces[f] = tuple(a if v == b else v for v in faces[f])
            of[a].add(f)
        of[b] = set()
        ver[a] += 1
        ver[b] += 1
        for v in sorted({v for f in of[a] for v in faces[f]} - {a}):
            e, q, _ = best(a, v) if a < v else best(v, a)
            count += 1
            heapq.heappush(heap, (e, count, min(a, v), max(a, v), ver[min(a, v)], ver[max(a, v)], q))
    return P, [faces[i] for i in sorted(faces)], edge


def both(g, mirror=None, weld=True):
    """half a body and its mirror image; mirror: {bone: bone of the other side}"""
    o, r = mirror or {}, g.copy()
    n = len(g.P)
    r.P, r.N, r.UV, r.W, r.T = list(g.P), list(g.N), list(g.UV), list(g.W), list(g.T)
    at = {}
    for i in range(n):
        if weld and abs(g.P[i][1]) < 1e-6:
            at[i] = i
            w = {}
            for b, v in g.W[i].items():
                w[b] = w.get(b, 0.0) + .5 * v
                w[o.get(b, b)] = w.get(o.get(b, b), 0.0) + .5 * v
            r.W[i] = w
            continue
        at[i] = len(r.P)
        r.P.append(flip(g.P[i]))
        r.N.append(flip(g.N[i]))
        r.UV.append(g.UV[i])
        r.W.append({o.get(b, b): v for b, v in g.W[i].items()})
    r.T += [(at[c], at[b], at[a]) for a, b, c in g.T]
    return r


def draped(clay, heights, angles, axis, W, far=60.0):
    """a cloth in rows and columns on the outside of a clay body: for every height and angle (0 in front, 90 at the left)
    the place where a ray from the axis leaves the clay; axis: height -> (x, y). Its lower edge is even, and it bends well"""
    P, N, w, T = [], [], [], []
    around = angles if callable(angles) else lambda z: angles               # a cloth may open wider further down
    m = len(around(heights[0]))
    for z in heights:
        ax, ay = axis(z)
        for a in around(z):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            lo, hi = 0.0, far
            for _ in range(22):
                r = (lo + hi) * .5
                if clay.dist(ax + c * r, ay + s * r, z) < 0:
                    lo = r
                else:
                    hi = r
            p = (ax + c * hi, 0.0 if abs(s) < 1e-6 else ay + s * hi, z)
            P.append(p)
            N.append(clay.full(*p)[1])
            w.append(dict(W(p)))
    for i in range(len(heights) - 1):
        for j in range(m - 1):
            a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j, (i + 1) * m + j + 1
            T += [(a, c, d), (a, d, b)]
    g = KB.Geo()
    g.P, g.N, g.W, g.T, g.UV = P, N, w, T, [(0.0, 0.0)] * len(P)
    g.lod = g.mat = 0
    return g


def carried(g, mat, bones=None):
    """g moved by the matrix mat (KB.shift ...), its bones renamed"""
    r = KB.moved(g, mat)
    if bones is not None:
        r.W = [{bones.get(b, b): v for b, v in w.items()} for w in r.W]
    return r


# --------------------------------------------------------------------------- the picture
AXES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
FLAT = (((0, 1, 0), (0, 0, -1)), ((0, -1, 0), (0, 0, -1)), ((-1, 0, 0), (0, 0, -1)), ((1, 0, 0), (0, 0, -1)), ((0, 1, 0), (1, 0, 0)), ((0, 1, 0), (-1, 0, 0)))


def sides(g):
    """the triangles of g in pieces that look the same way: [(axis number, [triangle number])]"""
    nb, at = [[] for _ in g.T], {}
    key = {}
    ids = [key.setdefault(tuple(int(round(c * 50)) for c in p), len(key)) for p in g.P]
    N, A = [], []
    for i, t in enumerate(g.T):
        n = KB.cross(_sub(g.P[t[1]], g.P[t[0]]), _sub(g.P[t[2]], g.P[t[0]]))
        l = math.sqrt(KB.dot(n, n))
        A.append(l * .5)
        n = (n[0] / l, n[1] / l, n[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0)
        m = [sum(g.N[v][k] for v in t) / 3.0 for k in range(3)]             # the smooth surface decides, not one flat triangle
        N.append(KB.unit(tuple(n[k] + m[k] for k in range(3))))
        q = [ids[v] for v in t]
        for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0])):
            k = (min(a, b), max(a, b))
            for j in at.get(k, ()):
                nb[i].append(j)
                nb[j].append(i)
            at.setdefault(k, []).append(i)
    face = [n for n in N]
    lab = [max(range(6), key=lambda a: KB.dot(n, AXES[a])) for n in face]
    for r in range(6):
        for i in range(len(lab)):
            s = [KB.dot(face[i], a) for a in AXES]
            near = [lab[j] for j in nb[i]]
            c = [a for a in range(6) if s[a] > .30]
            lab[i] = max(c or [lab[i]], key=lambda a: s[a] + .22 * near.count(a))
    def parts():
        seen, out = [False] * len(lab), []
        for i in range(len(lab)):
            if seen[i]:
                continue
            seen[i], st, q = True, [i], []
            while st:
                x = st.pop()
                q.append(x)
                for y in nb[x]:
                    if not seen[y] and lab[y] == lab[i]:
                        seen[y] = True
                        st.append(y)
            out.append(q)
        return out
    tot = sum(A)
    for _ in range(4):                                      # small pieces join the neighbour they fit best
        moved = False
        for q in sorted(parts(), key=lambda q: sum(A[i] for i in q)):
            if sum(A[i] for i in q) > .006 * tot and len(q) > 10:
                continue
            c = {}
            for i in q:
                for j in nb[i]:
                    if lab[j] != lab[i]:
                        c[lab[j]] = c.get(lab[j], 0) + 1
            c = {a: n for a, n in c.items() if min(KB.dot(face[i], AXES[a]) for i in q) > .16}
            if c:
                a = max(sorted(c), key=c.get)
                for i in q:
                    lab[i] = a
                moved = True
        if not moved:
            break
    out = []
    for q in parts():
        out += [(lab[q[0]], r) for r in _unfolded(g, q, nb, FLAT[lab[q[0]]])]
    return out


def _unfolded(g, q, nb, flat):
    """a piece cut where it lies over itself when seen from its side, such as a tail before the thighs it grows from"""
    e, f = flat
    tri = {}
    for i in q:
        p = [(KB.dot(g.P[v], e), KB.dot(g.P[v], f)) for v in g.T[i]]
        cx, cy = sum(x for x, _ in p) / 3.0, sum(y for _, y in p) / 3.0
        tri[i] = [(cx + (x - cx) * .93, cy + (y - cy) * .93) for x, y in p]
    xs, ys = [x for t in tri.values() for x, _ in t], [y for t in tri.values() for _, y in t]
    c = max(max(xs) - min(xs), max(ys) - min(ys), 1e-3) / max(4.0, math.sqrt(len(q)))
    cells = lambda t: [(a, b) for a in range(int(math.floor(min(x for x, _ in t) / c)), int(math.floor(max(x for x, _ in t) / c)) + 1)
                       for b in range(int(math.floor(min(y for _, y in t) / c)), int(math.floor(max(y for _, y in t) / c)) + 1)]

    def meet(s, t):
        for a, b in ((s, t), (t, s)):
            for i in range(3):
                nx, ny = a[i][1] - a[i - 1][1], a[i - 1][0] - a[i][0]
                u, v = [nx * x + ny * y for x, y in a], [nx * x + ny * y for x, y in b]
                if max(u) <= min(v) or max(v) <= min(u):
                    return False
        return True
    left, res = set(q), []
    while left:
        # the widest triangle that is left starts a sheet, its neighbours follow as long as they find free room
        size = lambda i: (abs((tri[i][1][0] - tri[i][0][0]) * (tri[i][2][1] - tri[i][0][1]) - (tri[i][2][0] - tri[i][0][0]) * (tri[i][1][1] - tri[i][0][1])), -i)
        first = max(left, key=size)
        left.discard(first)
        room, sheet, line, turned = {}, [], [first], set()
        while line:
            nxt = []
            for i in line:
                t = tri[i]
                own = cells(t)
                if any(meet(t, tri[j]) for j in {j for k in own for j in room.get(k, ())}):
                    turned.add(i)
                    left.add(i)
                    continue
                sheet.append(i)
                for k in own:
                    room.setdefault(k, []).append(i)
                for j in nb[i]:
                    if j in left and j not in turned:
                        left.discard(j)
                        nxt.append(j)
            line = nxt
        res.append(sheet)
    return res


class Skin(object):
    """one picture for several bodies: parts [(Geo, module, function, arguments, density)]. lay() gives them their places,
    bake() paints: module.function(*arguments) must return an object whose paint(p, n) gives (r, g, b, a, glow r, glow g,
    glow b) in 0..255 for a point of the surface"""
    PAD, CELL = 4, 4

    def __init__(self, parts, W=1024, H=None):
        self.parts, self.W, self.H = parts, W, H or W

    def lay(self):
        import texatlas as TA
        TA_PAD, TA_CELL = TA.PAD, TA.CELL
        charts = []
        for n, (g, _, _, _, dens) in enumerate(self.parts):
            for a, q in sides(g):
                e, f = FLAT[a]
                c = TA.Chart()
                c.pts = [[(KB.dot(g.P[i], e), KB.dot(g.P[i], f)) for i in g.T[t]] for t in q]
                xs, ys = [p[0] for t in c.pts for p in t], [p[1] for t in c.pts for p in t]
                c.box = (min(xs), min(ys), max(xs), max(ys))
                c.tris, c.axis = [(n, t) for t in q], a
                m = [sum(g.P[i][k] for t in q for i in g.T[t]) / (3.0 * len(q)) for k in range(3)]
                c.scale = dens(tuple(m)) if callable(dens) else dens
                charts.append(c)
        size = lambda c: ((c.box[2] - c.box[0]) * c.scale, (c.box[3] - c.box[1]) * c.scale)
        whole = math.sqrt(sum(w * h for w, h in map(size, charts))) * max(1.0, math.sqrt(self.W / float(self.H)))
        cut = [c for c in charts if max(size(c)) <= .42 * whole]
        for c in charts:
            if max(size(c)) > .42 * whole:
                cut += self._halves(c, .42 * whole)
        charts = cut
        lo, hi, best = .02, 60.0, None
        for _ in range(13):
            D = math.sqrt(lo * hi)
            z = [(max(3, int(math.ceil((c.box[2] - c.box[0]) * c.scale * D))), max(3, int(math.ceil((c.box[3] - c.box[1]) * c.scale * D)))) for c in charts]
            if sum(w * h for w, h in z) > 2.2 * self.W * self.H or max(max(q) for q in z) + 2 * TA_PAD > max(self.W, self.H):
                hi = D
                continue
            p = TA._nest([TA._shape(c, q) for c, q in zip(charts, z)], self.W // TA_CELL, self.H // TA_CELL)
            if p:
                lo, best = D, (D, z, p)
            else:
                hi = D
        self.density, z, places = best
        self.charts = charts
        for c, (w, h), q in zip(charts, z, places):
            c.w, c.h, c.x, c.y, c.rot = w, h, q[0] * TA_CELL + TA_PAD, q[1] * TA_CELL + TA_PAD, q[2]
        of = {t: c for c in charts for t in c.tris}
        self.spots = []                                     # [(part, triangle, its corners in pixels)]
        for n, (g, _, _, _, _) in enumerate(self.parts):
            new, P, N, UV, WT, T = {}, [], [], [], [], []
            for ti, t in enumerate(g.T):
                c = of[(n, ti)]
                e, f = FLAT[c.axis]
                r, s = [], []
                for i in t:
                    k = (i, id(c))
                    x, y = TA.place_uv(c, KB.dot(g.P[i], e), KB.dot(g.P[i], f))
                    s.append((x, y))
                    if k not in new:
                        new[k] = len(P)
                        P.append(g.P[i])
                        N.append(g.N[i])
                        WT.append(g.W[i])
                        UV.append((x / self.W, y / self.H))
                    r.append(new[k])
                T.append(tuple(r))
                self.spots.append((n, len(T) - 1, s))
            g.P, g.N, g.UV, g.W, g.T = P, N, UV, WT, T
        return self

    @staticmethod
    def _halves(c, most):
        """a chart cut across its longer side until no piece is longer than `most`"""
        import texatlas as TA
        w, h = (c.box[2] - c.box[0]) * c.scale, (c.box[3] - c.box[1]) * c.scale
        n, k = int(math.ceil(max(w, h) / most)), 0 if w >= h else 1
        out = [([], []) for _ in range(n)]
        lo, l = c.box[k], (c.box[k + 2] - c.box[k]) / float(n)
        for p, t in zip(c.pts, c.tris):
            i = min(n - 1, max(0, int((sum(q[k] for q in p) / 3.0 - lo) / l)))
            out[i][0].append(p)
            out[i][1].append(t)
        res = []
        for pts, tris in out:
            if tris:
                d = TA.Chart()
                xs, ys = [p[0] for t in pts for p in t], [p[1] for t in pts for p in t]
                d.pts, d.tris, d.axis, d.scale, d.box = pts, tris, c.axis, c.scale, (min(xs), min(ys), max(xs), max(ys))
                res.append(d)
        return res

    def texels(self):
        """{part: [(pixel, x, y, z, nx, ny, nz)]}: every pixel that a triangle covers, and one more around it"""
        W, H = self.W, self.H
        owner = bytearray(W * H)
        out = {}
        for rim in (0, 1):
            for n, ti, s in self.spots:
                g = self.parts[n][0]
                (x0, y0), (x1, y1), (x2, y2) = s
                den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                if abs(den) < 1e-9:
                    continue
                e = 1.6 if rim else 0.0
                ya, yb = max(0, int(math.floor(min(y0, y1, y2) - e))), min(H - 1, int(math.ceil(max(y0, y1, y2) + e)))
                xa, xb = max(0, int(math.floor(min(x0, x1, x2) - e))), min(W - 1, int(math.ceil(max(x0, x1, x2) + e)))
                i, j, k = g.T[ti]
                A, B, C, NA, NB, NC = g.P[i], g.P[j], g.P[k], g.N[i], g.N[j], g.N[k]
                # how far a pixel step moves the shares: the rim is as wide for every shape
                la = 1.6 * math.sqrt((y1 - y2) ** 2 + (x2 - x1) ** 2) / abs(den) if rim else 1e-6
                lb = 1.6 * math.sqrt((y2 - y0) ** 2 + (x0 - x2) ** 2) / abs(den) if rim else 1e-6
                lc = 1.6 * math.sqrt((y0 - y1) ** 2 + (x1 - x0) ** 2) / abs(den) if rim else 1e-6
                lst = out.setdefault(n, [])
                for y in range(ya, yb + 1):
                    py = y + .5
                    for x in range(xa, xb + 1):
                        if owner[y * W + x]:
                            continue
                        px = x + .5
                        a = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
                        if a < -la:
                            continue
                        b = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
                        c = 1.0 - a - b
                        if b < -lb or c < -lc:
                            continue
                        owner[y * W + x] = 1
                        lst.append((y * W + x, A[0] * a + B[0] * b + C[0] * c, A[1] * a + B[1] * b + C[1] * c, A[2] * a + B[2] * b + C[2] * c,
                                    NA[0] * a + NB[0] * b + NC[0] * c, NA[1] * a + NB[1] * b + NC[1] * c, NA[2] * a + NB[2] * b + NC[2] * c))
        return out

    def bake(self, jobs=10):
        """(picture RGBA, what shines by itself RGB, mask of the used pixels)"""
        from PIL import Image
        import texatlas as TA
        tx = self.texels()
        work = []
        for n in sorted(tx):
            _, mod, fun, args, _ = self.parts[n]
            lst = tx[n]
            step = max(1500, len(lst) // (3 * jobs) + 1)
            for i in range(0, len(lst), step):
                q = lst[i:i + step]
                work.append((mod, fun, args, array('I', [r[0] for r in q]).tobytes(), array('f', [v for r in q for v in r[1:]]).tobytes()))
        col, lit, use = bytearray(self.W * self.H * 4), bytearray(self.W * self.H * 3), bytearray(self.W * self.H)
        if jobs > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(jobs) as pool:
                res = list(pool.map(_paint, work))
        else:
            res = [_paint(w) for w in work]
        for w, r in zip(work, res):
            for k, (i, c) in enumerate(zip(array('I', w[3]), struct.iter_unpack('7B', r))):
                col[4 * i:4 * i + 4] = bytes(c[:4])
                lit[3 * i:3 * i + 3] = bytes(c[4:])
                use[i] = 255
        size = (self.W, self.H)
        used = Image.frombytes('L', size, bytes(use))
        pic = TA.bleed(Image.frombytes('RGBA', size, bytes(col)), used)
        li = Image.frombytes('RGB', size, bytes(lit)).convert('RGBA')
        li.putalpha(255)
        return pic, TA.bleed(li, used).convert('RGB'), used


_made = {}


def _paint(job):
    mod, fun, args, px, pos = job
    key = (mod, fun, repr(args))
    if key not in _made:
        _made[key] = getattr(__import__(mod), fun)(*args)
    paint = _made[key].paint
    v = array('f', pos)
    out = bytearray()
    for i in range(0, len(v), 6):
        c = paint((v[i], v[i + 1], v[i + 2]), (v[i + 3], v[i + 4], v[i + 5]))
        out += bytes(0 if x < 0 else 255 if x > 255 else int(x) for x in c)
    return bytes(out)


# --------------------------------------------------------------------------- what skins are made of
_R = random.Random(20261223)
_PERM = list(range(256))
_R.shuffle(_PERM)
_PERM = _PERM * 2
_VAL = [_R.random() for _ in range(256)]
_JIT = [(_R.uniform(-.38, .38), _R.uniform(-.38, .38), _R.uniform(-.38, .38), _R.random()) for _ in range(256)]


def noise(x, y, z):
    """smooth noise 0..1, one bump per unit"""
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    x -= i
    y -= j
    z -= k
    i, j, k = int(i) & 255, int(j) & 255, int(k) & 255
    x, y, z = x * x * (3 - 2 * x), y * y * (3 - 2 * y), z * z * (3 - 2 * z)
    P, V = _PERM, _VAL
    a, b = P[i] + j, P[i + 1] + j
    aa, ab, ba, bb = P[a & 255] + k, P[(a + 1) & 255] + k, P[b & 255] + k, P[(b + 1) & 255] + k
    p, q = V[P[aa & 255]], V[P[ba & 255]]
    c0 = p + (q - p) * x
    p, q = V[P[ab & 255]], V[P[bb & 255]]
    c1 = p + (q - p) * x
    c0 += (c1 - c0) * y
    p, q = V[P[(aa + 1) & 255]], V[P[(ba + 1) & 255]]
    d0 = p + (q - p) * x
    p, q = V[P[(ab + 1) & 255]], V[P[(bb + 1) & 255]]
    d1 = p + (q - p) * x
    d0 += (d1 - d0) * y
    return c0 + (d0 - c0) * z


def clouds(x, y, z, n=3):
    s, a, t = 0.0, 1.0, 0.0
    for _ in range(n):
        s += a * noise(x, y, z)
        t += a
        a *= .5
        x, y, z = x * 2.03 + 7.1, y * 2.03 + 3.7, z * 2.03 + 11.9
    return s / t


def cell(x, y, z):
    """(distance to the nearest seed, to the second nearest, own number 0..1, vector from the seed) of a broken space with
    one seed per unit"""
    bx, by, bz = math.floor(x - .5), math.floor(y - .5), math.floor(z - .5)
    d1, d2, own, vec = 9.0, 9.0, 0.0, None
    P, J = _PERM, _JIT
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                a, b, c = bx + i, by + j, bz + k
                h = J[P[(P[(P[int(a) & 255] + int(b)) & 255] + int(c)) & 255]]
                u, v, w = x - a - .5 - h[0], y - b - .5 - h[1], z - c - .5 - h[2]
                d = u * u + v * v + w * w
                if d < d1:
                    d2, d1, own, vec = d1, d, h[3], (u, v, w)
                elif d < d2:
                    d2 = d
    return math.sqrt(d1), math.sqrt(d2), own, vec


def ramp(stops):
    """a table of 256 colours out of [(0..255, (r, g, b))]"""
    out = []
    for i in range(256):
        for (a, p), (b, q) in zip(stops, stops[1:]):
            if i <= b:
                f = (i - a) / float(b - a) if b > a else 0.0
                out.append(tuple(x + (y - x) * f for x, y in zip(p, q)))
                break
        else:
            out.append(tuple(float(c) for c in stops[-1][1]))
    return out


def look(table, v):
    return table[0 if v < 0 else 255 if v > 255 else int(v)]


def blend(a, b, f):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f)


def step(a, b, x):
    x = (x - a) / float(b - a)
    x = 0.0 if x < 0 else 1.0 if x > 1 else x
    return x * x * (3 - 2 * x)


class Wires(object):
    """lines in space: near(p) -> distance to the closest one in its own widths, for veins, signs and cracks of light"""

    def __init__(self, lines, cell_=6.0):
        self.c, self.g = cell_, {}
        for pts, w in lines:
            n = len(pts) - 1
            for i in range(n):
                a, b = pts[i], pts[i + 1]
                r0, r1 = (w(i / float(n)), w((i + 1) / float(n))) if callable(w) else (w, w)
                m = 5.0 * max(r0, r1)
                lo = [int((min(a[k], b[k]) - m) // cell_) for k in range(3)]
                hi = [int((max(a[k], b[k]) + m) // cell_) for k in range(3)]
                d = _sub(b, a)
                e = (a, d, 1.0 / max(1e-9, KB.dot(d, d)), r0, r1 - r0)
                for x in range(lo[0], hi[0] + 1):
                    for y in range(lo[1], hi[1] + 1):
                        for z in range(lo[2], hi[2] + 1):
                            self.g.setdefault((x, y, z), []).append(e)

    def near(self, p):
        best = 9.0
        c = self.c
        for a, d, i, r0, dr in self.g.get((int(p[0] // c), int(p[1] // c), int(p[2] // c)), ()):
            x, y, z = p[0] - a[0], p[1] - a[1], p[2] - a[2]
            t = (x * d[0] + y * d[1] + z * d[2]) * i
            t = 0.0 if t < 0 else 1.0 if t > 1 else t
            x, y, z = x - d[0] * t, y - d[1] * t, z - d[2] * t
            r = r0 + dr * t
            if r > 1e-6:
                q = math.sqrt(x * x + y * y + z * z) / r
                if q < best:
                    best = q
        return best


class Coat(object):
    """the shade of a clay body at a point: base of the painters. at(p, n) -> dict-like tuple
    (point on the fine surface, normal there, shares of the tags, light 0..1, open 0..1, ridge 0..1, crease 0..1)"""
    SUN = KB.unit((.42, .22, .88))

    def __init__(self, clay, reach=(1.4, 4.2, 10.0), eps=.9):
        self.clay, self.reach, self.eps = clay, reach, eps

    def at(self, p, n):
        c = self.clay
        d, m, _, tags, main, t = c.full(p[0], p[1], p[2], True)
        if -3.0 < d < 3.0:
            p = (p[0] - m[0] * d, p[1] - m[1] * d, p[2] - m[2] * d)
        occ, tot = 0.0, 0.0
        for r, w in zip(self.reach, (.8, 1.0, 1.0)):
            e = c.dist(p[0] + m[0] * r, p[1] + m[1] * r, p[2] + m[2] * r, True) / r
            occ += w * (0.0 if e < 0 else 1.0 if e > 1 else e)
            tot += w
        e = self.eps
        inn = (c.dist(p[0] - m[0] * e, p[1] - m[1] * e, p[2] - m[2] * e, True) + e) / e
        out = 1.0 - c.dist(p[0] + m[0] * e, p[1] + m[1] * e, p[2] + m[2] * e, True) / e
        s = self.SUN
        l = m[0] * s[0] + abs(m[1]) * s[1] + m[2] * s[2]
        l = .62 * max(0.0, l) + .38 * (.5 + .5 * m[2])
        return p, m, tags, l, occ / tot, max(0.0, min(1.0, inn * 2.2)), max(0.0, min(1.0, out * 2.2)), main, t
