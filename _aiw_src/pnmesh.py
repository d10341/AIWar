"""Rounder low-poly models: every triangle becomes a curved patch (Vlachos' PN triangles) that keeps the design, the
texture places and the bones. Used by hb_build.py for the Highborne buildings.

  * edges sharper than `crease` stay sharp, but follow the curve their own ends call for: the rim of an eight-sided tower
    turns into a circle, the edge of a box stays straight
  * a big flat wall keeps its flatness: where faces of different size meet smoothly, the big one gives the normal and the
    small one between them (a bevel, a moulding) becomes the round piece
  * an edge has one curve, whatever its triangles look like, so no gaps open; straight edges get no points"""
import math

import kitbash as KB

sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
add = lambda a, b, k=1.0: (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
length = lambda a: math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def mix(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def _places(g, tol):
    """a number for every point of g: the same for points in one place on the same bones"""
    cells, out, at = {}, [], []
    for p, w in zip(g.P, g.W):
        k = tuple(int(math.floor(c / (4 * tol))) for c in p)
        b = tuple(sorted(w))
        hit = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for i in cells.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if at[i][1] == b and length(sub(at[i][0], p)) <= tol:
                            hit = i
        if hit is None:
            hit = len(at)
            at.append((p, b))
            cells.setdefault(k, []).append(hit)
        out.append(hit)
    return out, [a[0] for a in at]


def _meet(P, UV, W, T, at, where, tol):
    """splits triangles where a corner of another one lies on their edge: both sides then share their points"""
    size = 24.0
    cells = {}
    for i, p in enumerate(where):
        cells.setdefault(tuple(int(c // size) for c in p), []).append(i)
    memo = {}

    def between(a, b):
        """the place nearest to the middle of the edge a-b that lies on it"""
        k = (min(a, b), max(a, b))
        if k in memo:
            return memo[k]
        p, q = where[k[0]], where[k[1]]
        d = sub(q, p)
        n = KB.dot(d, d)
        best = None
        if n > 1.0:
            lo = [int((min(x, y) - tol) // size) for x, y in zip(p, q)]
            hi = [int((max(x, y) + tol) // size) for x, y in zip(p, q)]
            for x in range(lo[0], hi[0] + 1):
                for y in range(lo[1], hi[1] + 1):
                    for z in range(lo[2], hi[2] + 1):
                        for i in cells.get((x, y, z), ()):
                            if i in k:
                                continue
                            v = sub(where[i], p)
                            f = KB.dot(v, d) / n
                            if .01 < f < .99 and length(add(v, d, -f)) <= tol:
                                if best is None or abs(f - .5) < abs(best[1] - .5):
                                    best = (i, f)
        memo[k] = best
        return best

    out, todo = [], [tuple(t) for t in T]
    while todo:
        t = todo.pop()
        for j in range(3):
            a, b, c = t[j], t[(j + 1) % 3], t[(j + 2) % 3]
            if at[a] == at[b]:
                continue
            hit = between(at[a], at[b])
            if hit and hit[0] != at[c]:
                f = hit[1] if at[a] < at[b] else 1 - hit[1]
                n = len(P)
                P.append(where[hit[0]])
                UV.append(mix(UV[a], UV[b], f))
                W.append(W[a] if f < .5 else W[b])
                at.append(hit[0])
                todo += [(a, n, c), (n, b, c)]
                break
        else:
            out.append(t)
    return out[::-1]


def _normals(where, tri, crease):
    """per triangle the three normals of its corners: faces that meet flatter than crease share theirs"""
    fn, ar = [], []
    for t in tri:
        v = KB.cross(sub(where[t[1]], where[t[0]]), sub(where[t[2]], where[t[0]]))
        n = length(v)
        fn.append(tuple(c / n for c in v))
        ar.append(n / 2)
    lim = math.cos(math.radians(crease))
    edges, around = {}, {}
    for n, t in enumerate(tri):
        for j in range(3):
            a, b = t[j], t[(j + 1) % 3]
            edges.setdefault((min(a, b), max(a, b)), []).append(n)
            around.setdefault(t[j], []).append((n, j))
    nor = [[None] * 3 for _ in tri]
    for v, ts in around.items():
        parent = {n: n for n, _ in ts}

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for n, j in ts:
            for o in (tri[n][(j + 1) % 3], tri[n][(j + 2) % 3]):
                for m in edges[(min(v, o), max(v, o))]:
                    if m != n and m in parent and KB.dot(fn[n], fn[m]) > lim:
                        a, b = find(n), find(m)
                        if a != b:
                            parent[max(a, b)] = min(a, b)
        groups = {}
        for n, j in ts:
            groups.setdefault(find(n), []).append((n, j))
        for ms in groups.values():
            flat = []                                           # faces in one plane count as one big face
            for n, _ in ms:
                for f in flat:
                    if KB.dot(f[0], fn[n]) > .9994:
                        f[1] += ar[n]
                        break
                else:
                    flat.append([fn[n], ar[n]])
            s = (0.0, 0.0, 0.0)
            for d, a in flat:
                s = add(s, d, a ** 1.7)
            s = KB.unit(s) if length(s) > 1e-9 else fn[ms[0][0]]
            for n, j in ms:
                nor[n][j] = s if KB.dot(s, fn[n]) > .1 else fn[n]
    return fn, nor, edges


def _handle(d, ns):
    """the handle of the edge's curve at one end: d leads to the other end, ns are the normals of the faces along it"""
    L = length(d)
    a, b = min(((x, y) for x in ns for y in ns), key=lambda q: KB.dot(q[0], q[1]))
    if KB.dot(a, b) < .985:                                     # a sharp edge runs along both its faces
        t = KB.cross(a, b)
        if length(t) < .17:
            return tuple(c / 3 for c in d), 0.0
        t = KB.unit(t)
        if KB.dot(t, d) < 0:
            t = tuple(-c for c in t)
    else:
        n = KB.unit(add(a, b))
        t = add(d, n, -KB.dot(d, n))
        if length(t) < .2 * L:
            return tuple(c / 3 for c in d), 0.0
        t = KB.unit(t)
    c = KB.dot(t, d) / L
    if c < .55:                                                 # it would turn away: this end stays straight
        return tuple(x / 3 for x in d), 0.0
    h = 2 * L / (3 * (1 + c))                                   # the length that draws a circle
    return tuple(x * h for x in t), math.degrees(math.acos(min(1.0, c)))


def _bezier(a, b, c, d, t):
    s = 1 - t
    k = (s * s * s, 3 * s * s * t, 3 * s * t * t, t * t * t)
    return tuple(a[i] * k[0] + b[i] * k[1] + c[i] * k[2] + d[i] * k[3] for i in range(3))


def refine(g, crease=62.0, per=13.0, most=5, tol=.20, small=1.6, weld=.03, pairs=None):
    """g with curved patches. per: degrees of turn per piece of an edge, most: pieces at the most, tol: bends flatter than
    this (in units) stay straight, small: shortest piece; pairs: a list that gets every small triangle as (corners on the
    old flat one, new corners), for follow()"""
    P, UV, W = list(g.P), list(g.UV), list(g.W)
    at, where = _places(g, weld)
    T = [t for t in g.T if len({at[i] for i in t}) == 3]
    ok = lambda t: length(KB.cross(sub(where[at[t[1]]], where[at[t[0]]]), sub(where[at[t[2]]], where[at[t[0]]]))) > 1e-4
    T = _meet(P, UV, W, [t for t in T if ok(t)], at, where, weld * 1.5)
    T = [t for t in T if ok(t)]
    tri = [tuple(at[i] for i in t) for t in T]
    fn, nor, edges = _normals(where, tri, crease)
    curve = {}
    for (a, b), ts in edges.items():
        na, nb = [], []
        for n in ts:
            for j in range(3):
                if tri[n][j] == a:
                    na.append(nor[n][j])
                elif tri[n][j] == b:
                    nb.append(nor[n][j])
        A, B = where[a], where[b]
        d = sub(B, A)
        L = length(d)
        ha, ta = _handle(d, na)
        hb, tb = _handle(tuple(-c for c in d), nb)
        u = KB.unit(d)
        dev = max(length(add(h, u, -KB.dot(h, u))) for h in (ha, hb)) * .75
        n = 1
        if dev > tol:
            n = max(2, min(most, int(math.ceil((ta + tb) / per)), int(L / small)))
        c1, c2 = add(A, ha), add(B, hb)
        if n == 1:
            c1, c2 = mix(A, B, 1 / 3.0), mix(A, B, 2 / 3.0)
        curve[(a, b)] = (n, c1, c2, [A] + [_bezier(A, c1, c2, B, i / float(n)) for i in range(1, n)] + [B])
    out = KB.Geo()
    out.__dict__.update(g.__dict__)
    out.P, out.N, out.UV, out.W, out.T = [], [], [], [], []
    new = {}

    def put(p, n, uv, w):
        k = tuple(round(c * 200) for c in p) + tuple(round(c * 60) for c in n) + tuple(round(c * 8192) for c in uv) + tuple(sorted(w))
        if k not in new:
            new[k] = len(out.P)
            out.P.append(p)
            out.N.append(n)
            out.UV.append(uv)
            out.W.append(w)
        return new[k]

    for q, t, ns in zip(T, tri, nor):
        c = [curve[(min(t[j], t[(j + 1) % 3]), max(t[j], t[(j + 1) % 3]))] for j in range(3)]
        N = max(e[0] for e in c)
        uv, w = [UV[i] for i in q], [W[i] for i in q]
        V = [where[i] for i in t]
        shares = lambda k: w[0] if w[0] == w[1] == w[2] else _shares(w, k)
        if N == 1:
            out.T.append(tuple(put(V[j], ns[j], uv[j], w[j]) for j in range(3)))
            if pairs is not None:
                pairs.append((tuple(V), tuple(V)))
            continue
        ctl = {}                                                # control points of the edges, by (from corner, to corner)
        for j in range(3):
            a, b = j, (j + 1) % 3
            _, c1, c2, _ = c[j]
            ctl[(a, b)], ctl[(b, a)] = (c1, c2) if t[a] < t[b] else (c2, c1)
        E = tuple(sum(p[k] for p in ctl.values()) / 6 for k in range(3))
        M = tuple(sum(p[k] for p in V) / 3 for k in range(3))
        mid = add(E, sub(E, M), .5)

        def point(i, j, k):
            f = [i / float(N), j / float(N), k / float(N)]
            zero = [n for n in range(3) if f[n] == 0]
            if len(zero) == 2:
                n = next(n for n in range(3) if f[n])
                return put(V[n], ns[n], uv[n], w[n])
            if zero:                                            # on an edge: one of the edge's own points
                a = (zero[0] + 1) % 3
                b = (a + 1) % 3
                m, _, _, line = c[a]
                s = int(math.floor(f[b] * m + .5)) if t[a] < t[b] else m - int(math.floor(f[a] * m + .5))
                p = line[s] if t[a] < t[b] else line[m - s]
                f = [0.0, 0.0, 0.0]
                f[a], f[b] = 1 - s / float(m), s / float(m)
            else:
                x, y, z = f
                r = [(x ** 3, V[0]), (y ** 3, V[1]), (z ** 3, V[2]), (3 * x * x * y, ctl[(0, 1)]), (3 * x * y * y, ctl[(1, 0)]),
                     (3 * y * y * z, ctl[(1, 2)]), (3 * y * z * z, ctl[(2, 1)]), (3 * z * z * x, ctl[(2, 0)]), (3 * z * x * x, ctl[(0, 2)]), (6 * x * y * z, mid)]
                p = tuple(sum(k_ * v[n] for k_, v in r) for n in range(3))
            nn = KB.unit(tuple(sum(f[m] * ns[m][n] for m in range(3)) for n in range(3)))
            return put(p, nn, tuple(sum(f[m] * uv[m][n] for m in range(3)) for n in range(2)), shares(f))
        ids = {}
        flat = {}
        for i in range(N + 1):
            for j in range(N + 1 - i):
                ids[(i, j)] = point(i, j, N - i - j)
                flat[(i, j)] = tuple((i * V[0][n] + j * V[1][n] + (N - i - j) * V[2][n]) / N for n in range(3))
        for i in range(N):
            for j in range(N - i):
                for r in (((i + 1, j), (i, j + 1), (i, j)), ((i + 1, j), (i + 1, j + 1), (i, j + 1)) if i + j < N - 1 else None):
                    if r:
                        s = tuple(ids[x] for x in r)
                        if len({tuple(round(c * 100) for c in out.P[x]) for x in s}) == 3:
                            out.T.append(s)
                            if pairs is not None:
                                pairs.append((tuple(flat[x] for x in r), tuple(out.P[x] for x in s)))
    return KB.tidy(out)


def _shares(w, k):
    out = {}
    for a, f in zip(w, k):
        for b, v in a.items():
            out[b] = out.get(b, 0.0) + v * f
    return out


def _nearest(p, a, b, c):
    """the shares of a, b, c at the point of a triangle that is nearest to p"""
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = KB.dot(ab, ap), KB.dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return 1.0, 0.0, 0.0
    bp = sub(p, b)
    d3, d4 = KB.dot(ab, bp), KB.dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return 0.0, 1.0, 0.0
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1 / (d1 - d3) if d1 != d3 else 0.0
        return 1 - v, v, 0.0
    cp = sub(p, c)
    d5, d6 = KB.dot(ab, cp), KB.dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return 0.0, 0.0, 1.0
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2 / (d2 - d6) if d2 != d6 else 0.0
        return 1 - w, 0.0, w
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        q = (d4 - d3) + (d5 - d6)
        w = (d4 - d3) / q if q else 0.0
        return 0.0, 1 - w, w
    s = va + vb + vc
    if abs(s) < 1e-12:
        return 1.0, 0.0, 0.0
    return va / s, vb / s, vc / s


def shifts(points, pairs, reach=6.0):
    """how far the surface moved under each point (None where the old surface is further away than reach)"""
    box = [(min(c[0] for c in f) - reach, max(c[0] for c in f) + reach, min(c[1] for c in f) - reach, max(c[1] for c in f) + reach,
            min(c[2] for c in f) - reach, max(c[2] for c in f) + reach, f, n) for f, n in pairs]
    out = []
    for p in points:
        best = None
        for x0, x1, y0, y1, z0, z1, f, n in box:
            if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1:
                k = _nearest(p, *f)
                q = tuple(sum(k[j] * f[j][i] for j in range(3)) for i in range(3))
                d = length(sub(p, q))
                if d <= reach and (best is None or d < best[0] - 1e-6):
                    best = (d, tuple(sum(k[j] * (n[j][i] - f[j][i]) for j in range(3)) for i in range(3)))
        out.append(best and best[1])
    return out


def split(g, n):
    """g with every triangle cut into n x n flat ones"""
    out = g.copy()
    out.P, out.N, out.UV, out.W, out.T = [], [], [], [], []
    new = {}
    for t in g.T:
        ids = {}
        for i in range(n + 1):
            for j in range(n + 1 - i):
                f = (i / float(n), j / float(n), (n - i - j) / float(n))
                at = lambda v, m: tuple(sum(f[k] * v[t[k]][c] for k in range(3)) for c in range(m))
                p, no, uv = at(g.P, 3), KB.unit(at(g.N, 3)), at(g.UV, 2)
                w = _shares([g.W[k] for k in t], f)
                k = tuple(round(c * 200) for c in p) + tuple(round(c * 60) for c in no) + tuple(round(c * 8192) for c in uv)
                if k not in new:
                    new[k] = len(out.P)
                    out.P.append(p)
                    out.N.append(no)
                    out.UV.append(uv)
                    out.W.append(w)
                ids[(i, j)] = new[k]
        for i in range(n):
            for j in range(n - i):
                out.T.append((ids[(i + 1, j)], ids[(i, j + 1)], ids[(i, j)]))
                if i + j < n - 1:
                    out.T.append((ids[(i + 1, j)], ids[(i + 1, j + 1)], ids[(i, j + 1)]))
    return out
