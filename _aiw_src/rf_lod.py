"""Fewer triangles for a mesh that keeps its picture and its bones: points are taken away one after the other, always the one
whose loss moves the surface and its picture least (quadric errors in place and picture, Garland and Heckbert). Points of a
seam only slide along the seam, the edge of an open mesh only along the edge, joints keep their points longest.

lighter(geo, target) -> geo with about `target` triangles"""
import heapq
import math

import kitbash as KB


def _plane(p, q, r, w):
    """the quadric of the plane through three points of any dimension: (A as rows of a triangle, b, c) times w"""
    n = len(p)
    a, b = [y - x for x, y in zip(p, q)], [y - x for x, y in zip(p, r)]
    l = math.sqrt(sum(x * x for x in a)) or 1e-9
    a = [x / l for x in a]
    k = sum(x * y for x, y in zip(a, b))
    b = [y - k * x for x, y in zip(a, b)]
    l = math.sqrt(sum(x * x for x in b))
    if l < 1e-9:
        return None
    b = [x / l for x in b]
    pa, pb = sum(x * y for x, y in zip(p, a)), sum(x * y for x, y in zip(p, b))
    A = [w * ((i == j) - a[i] * a[j] - b[i] * b[j]) for i in range(n) for j in range(i, n)]
    B = [w * (pa * a[i] + pb * b[i] - p[i]) for i in range(n)]
    return A + B + [w * (sum(x * x for x in p) - pa * pa - pb * pb)]


def _line(p, q, w):
    n = len(p)
    a = [y - x for x, y in zip(p, q)]
    l = math.sqrt(sum(x * x for x in a))
    if l < 1e-9:
        return None
    a = [x / l for x in a]
    pa = sum(x * y for x, y in zip(p, a))
    return [w * ((i == j) - a[i] * a[j]) for i in range(n) for j in range(i, n)] + [w * (pa * a[i] - p[i]) for i in range(n)] + [w * (sum(x * x for x in p) - pa * pa)]


def _at(Q, x):
    """5 dimensions, written out: x' A x + 2 b x + c"""
    a, b, c, d, e = x
    return (Q[0] * a * a + Q[5] * b * b + Q[9] * c * c + Q[12] * d * d + Q[14] * e * e
            + 2 * (a * (Q[1] * b + Q[2] * c + Q[3] * d + Q[4] * e) + b * (Q[6] * c + Q[7] * d + Q[8] * e) + c * (Q[10] * d + Q[11] * e) + Q[13] * d * e
                   + Q[15] * a + Q[16] * b + Q[17] * c + Q[18] * d + Q[19] * e) + Q[20])


def lighter(g, target, picture=.5, joints=.25, care=None):
    """picture: how much a shift of the picture counts beside one of the surface; joints: how much a change of the bones;
    care(point): how much a place counts beside the others (a face more than a boot)"""
    if len(g.T) <= target:
        return g
    key, pid = {}, []
    for p in g.P:
        pid.append(key.setdefault(tuple(round(c * 200) for c in p), len(key)))
    T = [list(t) for t in g.T if len({pid[i] for i in t}) == 3]
    # how much of the surface one unit of the picture covers
    area = lambda a, b, c: .5 * math.sqrt(sum(x * x for x in KB.cross([y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)])))
    flat = lambda a, b, c: .5 * abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    s3, s2 = sum(area(*[g.P[i] for i in t]) for t in T), sum(flat(*[g.UV[i] for i in t]) for t in T)
    s = math.sqrt(s3 / max(s2, 1e-9)) * picture
    X = [tuple(p) + (u * s, v * s) for p, (u, v) in zip(g.P, g.UV)]
    wedges, tris, Q = {}, {}, [None] * len(g.P)
    for n, t in enumerate(T):
        for i in t:
            wedges.setdefault(pid[i], set()).add(i)
            tris.setdefault(i, set()).add(n)

    def plus(i, q):
        if q:
            Q[i] = [x + y for x, y in zip(Q[i], q)] if Q[i] else q
    sides = {}
    dear = [care(p) for p in g.P] if care else None
    for t in T:
        q = _plane(*[X[i] for i in t], w=area(*[g.P[i] for i in t]) * (sum(dear[i] for i in t) / 3.0 if dear else 1.0))
        for i in t:
            plus(i, q)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            sides.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append(1)
    rim = set()                                                     # edges of the picture's pieces: seams and open edges
    for (a, b), c in sides.items():
        if len(c) == 1:
            rim.add((a, b))
            l2 = sum((x - y) ** 2 for x, y in zip(g.P[a], g.P[b]))
            q = _line(X[a], X[b], l2 * 1.5 * ((dear[a] + dear[b]) / 2.0 if dear else 1.0))
            plus(a, q)
            plus(b, q)
    bare = {}
    for a, b in rim:
        k = (min(pid[a], pid[b]), max(pid[a], pid[b]))
        bare[k] = bare.get(k, 0) + 1
    open_ = {i for k, n in bare.items() if n == 1 for i in k}      # points on an open edge of the mesh
    gone, version, heap = set(), {}, []

    def neighbours(p):
        return {pid[i] for w in wedges[p] for n in tris[w] for i in T[n]} - {p}

    def pairs(p, q):
        """for every point (wedge) of p the one of q it slides to, or None"""
        out = {}
        for a in wedges[p]:
            b = {i for n in tris[a] for i in T[n] if pid[i] == q}
            if len(b) != 1:
                return None
            out[a] = b.pop()
        return out

    def price(p, q):
        m = pairs(p, q)
        if not m:
            return None
        if p in open_:
            k = [1 for a, b in m.items() if sum(1 for n in tris[a] if b in T[n]) == 1]
            if q not in open_ or not k:
                return None
        e = 0.0
        for a, b in m.items():
            e += _at(Q[a], X[b]) + _at(Q[b], X[b])
        a, b = next(iter(m.items()))
        l2 = sum((x - y) ** 2 for x, y in zip(g.P[a], g.P[b]))
        wa, wb = g.W[a], g.W[b]
        d = sum(abs(wa.get(i, 0.0) - wb.get(i, 0.0)) for i in set(wa) | set(wb))
        return max(e, 0.0) + joints * d * d * l2 * .12 * l2 ** .5 + 1e-5 * l2

    def offer(p):
        for q in neighbours(p):
            for a, b in ((p, q), (q, p)):
                c = price(a, b)
                if c is not None:
                    heapq.heappush(heap, (c, a, b, version.get(a, 0), version.get(b, 0)))
    for p in list(wedges):
        for q in neighbours(p):
            c = price(p, q)
            if c is not None:
                heapq.heappush(heap, (c, p, q, 0, 0))
    live = len(T)
    normal = lambda t: KB.cross([y - x for x, y in zip(g.P[t[0]], g.P[t[1]])], [y - x for x, y in zip(g.P[t[0]], g.P[t[2]])])
    turn = lambda t: (g.UV[t[1]][0] - g.UV[t[0]][0]) * (g.UV[t[2]][1] - g.UV[t[0]][1]) - (g.UV[t[1]][1] - g.UV[t[0]][1]) * (g.UV[t[2]][0] - g.UV[t[0]][0])
    while live > target and heap:
        c, p, q, vp, vq = heapq.heappop(heap)
        if p in gone or q in gone or version.get(p, 0) != vp or version.get(q, 0) != vq:
            continue
        m = pairs(p, q)
        if not m:
            continue
        shared = {n for a in m for n in tris[a] if any(pid[i] == q for i in T[n])}
        if len(neighbours(p) & neighbours(q)) != len(shared):
            continue
        ok = True
        for a, b in m.items():
            for n in tris[a]:
                if n in shared:
                    continue
                t = T[n]
                u = [b if i == a else i for i in t]
                x, y = normal(t), normal(u)
                lx, ly = KB.dot(x, x), KB.dot(y, y)
                if ly < 1e-10 or KB.dot(x, y) < .35 * math.sqrt(lx * ly) or turn(t) * turn(u) <= 0 and abs(turn(t)) > 1e-9:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        for n in shared:
            for i in T[n]:
                tris[i].discard(n)
            T[n] = None
            live -= 1
        for a, b in m.items():
            for n in tris[a]:
                T[n] = [b if i == a else i for i in T[n]]
                tris[b].add(n)
            tris[a] = set()
            Q[b] = [x + y for x, y in zip(Q[a], Q[b])]
        gone.add(p)
        wedges[q] = {i for i in wedges[q] if tris[i]}
        version[q] = vq + 1
        for r in neighbours(q):
            version[r] = version.get(r, 0) + 1
        for r in neighbours(q) | {q}:
            offer(r) if r == q else None
        for r in neighbours(q):
            for o in neighbours(r):
                if o != q:
                    k = price(r, o)
                    if k is not None:
                        heapq.heappush(heap, (k, r, o, version.get(r, 0), version.get(o, 0)))
    out = g.copy()
    out.T = [tuple(t) for t in T if t]
    out = KB.tidy(out)
    for k in ('geoa', 'stops', 'form', 'grain', 'pattern', 'team'):
        if hasattr(g, k):
            setattr(out, k, getattr(g, k))
    return out
