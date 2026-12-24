"""The statues of the Highborne buildings: Queen Azshara in a long gown with a mantle, a moon in her raised hands (head, crown
and hands of the queen's own model, the clothes made here), and the nightsaber of the Moon Guard riders.

queen(data) and saber(data) take the bytes of those models and return one shape each: its foot at height 0, looking
towards +x, without bones or pictures (hb_kit.skinned puts it in marble or gold)."""
import heapq
import math

import forge as F
import kitbash as KB
from hb_kit import UP, add, dist, sub


# --------------------------------------------------------------------------- fewer triangles
def _plane(a, b, c):
    n = KB.cross(sub(b, a), sub(c, a))
    l = math.sqrt(KB.dot(n, n))
    if l < 1e-9:
        return None
    n = tuple(v / l for v in n)
    return n + (-KB.dot(n, a),), l / 2.0


def _quad(p, w):
    a, b, c, d = p
    return [w * v for v in (a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d)]


def _err(q, p):
    x, y, z = p
    return (q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9])


def _best(q, a, b):
    """the place of the point that takes the edge's stead"""
    m = [[q[0], q[1], q[2]], [q[1], q[4], q[5]], [q[2], q[5], q[7]]]
    r = [-q[3], -q[6], -q[8]]
    det = lambda t: (t[0][0] * (t[1][1] * t[2][2] - t[1][2] * t[2][1]) - t[0][1] * (t[1][0] * t[2][2] - t[1][2] * t[2][0]) + t[0][2] * (t[1][0] * t[2][1] - t[1][1] * t[2][0]))
    d = det(m)
    mid = tuple((x + y) / 2.0 for x, y in zip(a, b))
    some = [a, b, mid]
    if abs(d) > 1e-6:
        p = []
        for i in range(3):
            t = [list(x) for x in m]
            for j in range(3):
                t[j][i] = r[j]
            p.append(det(t) / d)
        if dist(p, mid) < dist(a, b) * 1.2:
            some.append(tuple(p))
    return min((_err(q, p), i, p) for i, p in enumerate(some))


def simplified(P, T, target, edge=20.0):
    """edges are taken out of the net, the cheapest first, until `target` triangles are left: points, triangles"""
    at, V, to = {}, [], []
    for p in P:
        k = tuple(round(v, 2) for v in p)
        if k not in at:
            at[k] = len(V)
            V.append(tuple(p))
        to.append(at[k])
    faces = {}
    for t in T:
        t = tuple(to[i] for i in t)
        if len(set(t)) == 3 and _plane(*[V[i] for i in t]):
            faces[len(faces)] = t
    Q = [[0.0] * 10 for _ in V]
    of = [set() for _ in V]
    count = {}
    for f, t in faces.items():
        p, w = _plane(*[V[i] for i in t])
        q = _quad(p, w)
        for i in t:
            of[i].add(f)
            Q[i] = [x + y for x, y in zip(Q[i], q)]
        for i in range(3):
            e = tuple(sorted((t[i], t[(i + 1) % 3])))
            count.setdefault(e, []).append(f)
    for (a, b), fs in count.items():                            # open edges keep their line
        if len(fs) == 1:
            n = _plane(*[V[i] for i in faces[fs[0]]])[0][:3]
            m = KB.cross(sub(V[b], V[a]), n)
            l = math.sqrt(KB.dot(m, m))
            if l > 1e-9:
                m = tuple(v / l for v in m)
                q = _quad(m + (-KB.dot(m, V[a]),), edge * dist(V[a], V[b]))
                for i in (a, b):
                    Q[i] = [x + y for x, y in zip(Q[i], q)]
    age = [0] * len(V)
    heap = []

    def push(a, b):
        c, _, p = _best([x + y for x, y in zip(Q[a], Q[b])], V[a], V[b])
        heapq.heappush(heap, (c, a, b, age[a], age[b], p))
    for a, b in count:
        push(a, b)
    alive = [True] * len(V)
    while len(faces) > target and heap:
        c, a, b, ga, gb, p = heapq.heappop(heap)
        if not (alive[a] and alive[b]) or age[a] != ga or age[b] != gb:
            continue
        ok = True
        for i, j in ((a, b), (b, a)):
            for f in of[i]:
                t = faces[f]
                if j in t:
                    continue
                old = _plane(*[V[x] for x in t])
                new = _plane(*[p if x == i else V[x] for x in t])
                if new is None or (old and KB.dot(old[0][:3], new[0][:3]) < .25):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        V[a] = p
        Q[a] = [x + y for x, y in zip(Q[a], Q[b])]
        for f in list(of[b]):
            t = tuple(a if x == b else x for x in faces[f])
            for x in faces[f]:
                if x != b:
                    of[x].discard(f)
            if len(set(t)) < 3:
                del faces[f]
            else:
                faces[f] = t
                for x in t:
                    of[x].add(f)
        of[b] = set()
        alive[b] = False
        age[a] += 1
        for n in {x for f in of[a] for x in faces[f]} - {a}:
            push(min(a, n), max(a, n))
    use = sorted({i for t in faces.values() for i in t})
    no = {i: j for j, i in enumerate(use)}
    return [V[i] for i in use], [tuple(no[i] for i in t) for t in faces.values()]


def shape_of(P, T, crease=70):
    return F.part(P, [(0.0, 0.0)] * len(P), T, {0: 1.0}, crease)


def _posed(data, seq, frac, which):
    m = KB.load(data)
    mats = KB.pose(m, seq, frac)
    return m, [KB.skin(m.geos[i], mats) for i in which]


# --------------------------------------------------------------------------- the nightsaber
def saber(data, tris=1500, raise_=24.0):
    """stands with its head up, 1 high at the shoulders; the long fangs of its kind"""
    _, gs = _posed(data, 'Stand', .30, (1, 2, 3))
    P, T = [], []
    for g in gs:
        T += [tuple(i + len(P) for i in t) for t in g.T]
        P += [tuple(p) for p in g.P]
    P, T = simplified(P, T, tris)
    z0, z1 = min(p[2] for p in P), max(p[2] for p in P)
    s = 1.0 / (z1 - z0)
    low = [p[0] for p in P if p[2] < z0 + 12]
    x0 = (min(low) + max(low)) / 2.0
    P = [((x - x0) * s, y * s, (z - z0) * s) for x, y, z in P]
    c = (.36, .72)                                              # the neck bends up from here
    out = []
    for x, y, z in P:
        f = min(1.0, max(0.0, (x - .36) / .42)) if z > .34 else 0.0
        a = math.radians(raise_) * f * f * (3 - 2 * f)
        dx, dz = x - c[0], z - c[1]
        out.append((c[0] + dx * math.cos(a) - dz * math.sin(a), y, c[1] + dx * math.sin(a) + dz * math.cos(a)))
    P = out
    head = [p for p in P if p[0] > .80 and p[2] > .30]
    tip = max(p[0] for p in head)
    jaw = min(p[2] for p in head if p[0] > tip - .10)
    for sg in (1, -1):
        b = (tip - .085, .050 * sg, jaw + .085)
        q = [add(b, v) for v in ((.026, 0, 0), (0, .020, 0), (-.024, 0, 0), (0, -.020, 0))] + [(b[0] - .015, b[1] * 1.25, b[2] - .21)]
        n = len(P)
        P += q
        T += [(n + (i + 1) % 4, n + i, n + 4) for i in range(4)] + [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    return shape_of(P, T)


# --------------------------------------------------------------------------- the queen
class Net(object):
    """a shape under construction"""

    def __init__(self):
        self.P, self.T = [], []

    def add(self, P, T):
        n = len(self.P)
        self.P += [tuple(p) for p in P]
        self.T += [tuple(i + n for i in t) for t in T]

    def loft(self, rows, closed=False, flip=False):
        """rows of equally many points, counter-clockwise seen from where the rows run to"""
        n = len(rows[0])
        P, T = [p for r in rows for p in r], []
        for i in range(len(rows) - 1):
            for j in range(n if closed else n - 1):
                a, b = i * n + j, i * n + (j + 1) % n
                c, d = a + n, b + n
                T += [(a, b, d), (a, d, c)]
        self.add(P, [t[::-1] for t in T] if flip else T)

    def fan(self, c, ring, flip=False):
        n = len(ring)
        T = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        self.add([c] + list(ring), [t[::-1] for t in T] if flip else T)

    def bar(self, pts, r, n=5, closed=False):
        """a round bar along points"""
        m = len(pts)
        rows = []
        for i, p in enumerate(pts):
            a, b = pts[(i - 1) % m] if closed or i else p, pts[(i + 1) % m] if closed or i < m - 1 else p
            d = KB.unit(sub(b, a))
            x = KB.unit(KB.cross(d, (0.13, .21, .97) if abs(d[2]) < .9 else (1, .1, 0)))
            y = KB.cross(d, x)
            q = r(i / float(m - 1)) if callable(r) else r
            rows.append([add(add(p, x, q * math.cos(2 * math.pi * j / n)), y, q * math.sin(2 * math.pi * j / n)) for j in range(n)])
        self.loft(rows + (rows[:1] if closed else []), True)

    def shape(self, crease=60):
        return shape_of(self.P, self.T, crease)


def _table(rows):
    """(z, values...) -> the values at a height, smooth"""
    def at(z):
        for a, b in zip(rows, rows[1:]):
            if a[0] <= z <= b[0]:
                f = (z - a[0]) / float(b[0] - a[0])
                f = f * f * (3 - 2 * f)
                return [p + (q - p) * f for p, q in zip(a[1:], b[1:])]
        return list(rows[0][1:] if z < rows[0][0] else rows[-1][1:])
    return at


def queen(data):
    """robed and crowned, both hands raised, 1 high from the hem to the crown: (marble, gold, the place above her hands)"""
    _, gs = _posed(data, 'Stand Victory 1', .5, range(len(KB.load(data).geos)))
    a = math.radians(30.4)                                      # she stands turned a little in that pose
    turn = lambda p: ((p[0] - 19) * math.cos(a) - p[1] * math.sin(a), (p[0] - 19) * math.sin(a) + p[1] * math.cos(a), p[2])

    def parts(g):
        out = []
        for some in KB.pieces(g):
            use = sorted({i for t in some for i in g.T[t]})
            no = {i: j for j, i in enumerate(use)}
            out.append(([turn(g.P[i]) for i in use], [tuple(no[i] for i in g.T[t]) for t in some]))
        return out
    G = [parts(g) for g in gs]
    size = lambda q: [(min(p[i] for p in q[0]), max(p[i] for p in q[0])) for i in range(3)]
    marble, gold = Net(), Net()
    up = math.radians(24.0)                                     # the arms are raised further
    S = (1.0, 13.0, 100.5)

    def lift(p, s):
        y, z = p[1] * s - S[1], p[2] - S[2]
        return p[0] * .6 + 1.0, s * (S[1] + y * math.cos(up) - z * math.sin(up)), S[2] + y * math.sin(up) + z * math.cos(up)
    # head, hair, hands, crown
    big = max(G[0], key=lambda q: len(q[1]))
    marble.add(*simplified(big[0], big[1], 560))
    hair = max(G[1], key=lambda q: len(q[1]))
    marble.add(*simplified(hair[0], hair[1], 260))
    marble.add(*simplified(G[8][0][0], G[8][0][1], 150))
    for q in G[0]:
        x, y, z = size(q)
        if min(abs(y[0]), abs(y[1])) > 24 and len(q[1]) > 400:
            s = 1 if y[0] > 0 else -1
            P, T = simplified(q[0], q[1], 170)
            marble.add([lift(p, s) for p in P], T)
    for q in G[5]:
        x, y, z = size(q)
        if z[0] > 116 and abs(y[0] + y[1]) < 12:
            gold.add(q[0], q[1])
    # the gown
    body = _table([(0, 0, 15.5, 16.0, .15), (26, .6, 12.4, 13.2, .12), (56, 1.4, 8.8, 9.8, .07), (74, 1.6, 5.7, 7.0, .015), (86, 1.6, 7.3, 8.8, 0), (96, 1.0, 6.9, 11.0, 0), (101.5, .4, 5.4, 12.6, 0), (105, 0, 3.6, 5.0, 0), (108.5, .4, 3.2, 3.6, 0)])
    N = 40

    def ring(z, out=0.0):
        x, rx, ry, w = body(z)
        r = []
        for i in range(N):
            t = 2 * math.pi * i / N
            f = 1 + w * (math.cos(10 * t) + .35 * math.cos(20 * t + 1.0))
            back = max(0.0, -math.cos(t)) ** 3 * 15.0 * max(0.0, 1 - z / 34.0) ** 2
            r.append((x + (rx * f + out) * math.cos(t) - back, (ry * f + out) * math.sin(t), z))
        return r
    marble.loft([ring(z) for z in (0, 5, 14, 26, 40, 56, 67, 74, 80, 86, 92, 97, 101.5, 105, 108.5)], True)
    gold.loft([ring(z, o) for z, o in ((0, .3), (0, 1.0), (3.4, .9), (4.6, .1))], True)
    gold.loft([ring(z, o) for z, o in ((71.5, .1), (72.5, 1.0), (75.5, 1.0), (76.5, .1))], True)
    gold.loft([ring(z, o) for z, o in ((107.0, .1), (107.4, .8), (109.0, .9), (109.2, -.6))], True)
    panel = []                                                  # a band of gold down the front of the gown
    for z in (74, 62, 48, 34, 20, 9, 4):
        x, rx, ry, w = body(z)
        h = 1.7 + (74 - z) * .034
        panel.append([(x + rx * (1 + w) * 1.0 + .2, -h, z), (x + rx * (1 + w * 1.25) + 1.1, 0, z), (x + rx * (1 + w) * 1.0 + .2, h, z)])
    gold.loft(panel, False, True)
    # sleeves that hang from the raised arms
    for s in (1, -1):
        A, B = (1.0, 10.0 * s, 100.0), lift((5.0, 35.5 * s, 114.5), s)
        d = KB.unit(sub(B, A))
        side = KB.unit(KB.cross(d, UP))
        top = KB.cross(side, d)
        rows = []
        for f, r, h in ((0, 3.8, .5), (.2, 3.7, 2.0), (.42, 3.5, 5.0), (.64, 3.6, 10.0), (.84, 3.9, 16.0), (.97, 4.2, 20.0)):
            c = tuple(A[i] + (B[i] - A[i]) * f for i in range(3))
            q = []
            for j in range(12):
                t = 2 * math.pi * j / 12
                u, v = math.cos(t), math.sin(t)
                p = add(c, side, r * u * (1 if v >= 0 else 1 - .45 * abs(v)))
                q.append(add(p, top, r * v) if v >= 0 else add(p, (0, -.10 * s, -1), (r * .7 + h) * -v))
            rows.append(q)
        marble.loft(rows, True, True)
        marble.fan(tuple(A[i] + (B[i] - A[i]) * .80 for i in range(3)), rows[-1], True)
        gold.bar(rows[-1], .85, 4, True)
    # the mantle and the standing collar behind her head
    rows = []
    for z, w, x, h in ((104.0, 9.5, -3.4, 0), (99, 13.0, -6.6, .4), (84, 13.5, -8.8, .9), (62, 15.5, -11.5, 1.4), (38, 18.5, -16.0, 1.9), (16, 22.0, -23.0, 2.4), (1.0, 25.0, -31.0, 2.8)):
        q = []
        for i in range(11):
            u = i / 5.0 - 1
            q.append((x + 5.5 * u * u + h * math.sin(8.2 * u), w * u, z))
        rows.append(q + [(px + 1.3, py * .96, pz) for px, py, pz in q[::-1]])
    marble.loft(rows, True)
    gold.bar([r[0] for r in rows], .8, 4)
    gold.bar([r[10] for r in rows], .8, 4)
    gold.bar(rows[-1][:11], .8, 4)
    rows = []
    for r, z, x in ((4.6, 104.5, -.5), (7.6, 110.5, -1.6), (11.5, 117.0, -4.2)):
        q = [(x + r * math.cos(t), r * math.sin(t), z + (.0 if r < 5 else 3.0 * math.cos((t - math.pi) * 1.5))) for t in [math.radians(98 + 164 * i / 10.0) for i in range(11)]]
        rows.append(q + [(px * .88 + .5, py * .92, pz + .2) for px, py, pz in q[::-1]])
    marble.loft(rows, True)
    gold.bar(rows[-1][:11], .75, 4)
    for i in range(7):                                          # the rays of her crown
        t = math.radians(-57 + 19 * i)
        o = (0.0, math.sin(t), math.cos(t))
        l = 21.0 if i == 3 else 18.0 if i % 2 else 15.5
        b, w = add((-1.5, 0, 114.5), o, 7.0), (0, o[2], -o[1])
        gold.add([add(b, w, 1.15), add(b, (1, 0, 0), .9), add(b, w, -1.15), add(b, (1, 0, 0), -.9), add((-3.0, 0, 114.5), o, l)], [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)])
    f = 1 / 124.0
    fit = lambda n: [(x * f, y * f, z * f) for x, y, z in n.P]
    marble.P, gold.P = fit(marble), fit(gold)
    return marble.shape(62), gold.shape(62), (.055, 0.0, 1.27)
