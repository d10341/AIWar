"""The Naaru Shard, worker of the Void race: the same shards on the same bones, cut anew.

The old model had 1204 flat triangles (and three more copies of them that only made it brighter). Every plate is now a
thick cut stone: its outline is read from the old one (outline), a grid of facets is laid over it (stone), and its
picture is painted by the place in the stone (Gem): a rim of worked gold with notches, cracks that glow near the heart,
signs of light in the wide places, red at the heart and night at the tips. New are a halo of signs that turns behind
the heart, splinters that circle it, and an end: the old model had no Death at all (ending)."""
import math
import random
import struct

import forge as F
import kitbash as KB
import mdxdown as M
import vd_clay as C
import vd_flesh as S
import vd_kit as K

HEART = (4.0, 0.0, 240.0)
SIZE = 6                                                    # pixels a unit while an outline is read
# red like the old one: cream at the heart, rose, blood, wine, night
T_HEART = S.table([(0, (26, 2, 14)), (48, (104, 10, 30)), (96, (190, 34, 50)), (142, (244, 98, 88)), (188, (255, 176, 146)), (226, (255, 226, 200)), (255, (255, 250, 236))])
T_WINE = S.table([(0, (10, 2, 14)), (52, (58, 8, 36)), (104, (128, 20, 54)), (150, (196, 48, 78)), (196, (238, 112, 122)), (232, (255, 188, 178)), (255, (255, 236, 224))])
T_DARK = S.table([(0, (6, 3, 14)), (54, (28, 12, 46)), (104, (66, 24, 78)), (150, (122, 44, 112)), (196, (190, 92, 150)), (232, (240, 168, 200)), (255, (255, 228, 238))])
T_GOLD = S.table([(0, (22, 8, 10)), (50, (78, 40, 26)), (100, (158, 98, 48)), (150, (224, 164, 88)), (196, (255, 220, 146)), (232, (255, 244, 202)), (255, (255, 255, 240))])


# --------------------------------------------------------------------------- outlines
def outline(g, tris, loose=.45):
    """the outer line of a plate seen from the front: [(y, z)], against the clock"""
    from PIL import Image, ImageDraw
    pts = [[(g.P[i][1], g.P[i][2]) for i in g.T[t]] for t in tris]
    x0, y0 = min(p[0] for t in pts for p in t) - 1, min(p[1] for t in pts for p in t) - 1
    w, h = int((max(p[0] for t in pts for p in t) + 1 - x0) * SIZE) + 2, int((max(p[1] for t in pts for p in t) + 1 - y0) * SIZE) + 2
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for t in pts:
        d.polygon([((x - x0) * SIZE, (y - y0) * SIZE) for x, y in t], fill=1, outline=1)
    px = im.load()
    on = lambda x, y: 0 <= x < w and 0 <= y < h and px[x, y]
    s = next((x, y) for y in range(h) for x in range(w) if on(x, y))
    way = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    p, k, line = s, 0, [s]
    for _ in range(8 * (w + h) * 4):
        for r in range(8):
            q = (k + 5 + r) % 8
            n = (p[0] + way[q][0], p[1] + way[q][1])
            if on(*n):
                break
        p, k = n, q
        if p == s:
            break
        line.append(p)
    line = [(x / float(SIZE) + x0, y / float(SIZE) + y0) for x, y in line]

    def slim(q):
        if len(q) < 3:
            return q
        a, b = q[0], q[-1]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
        far, at = 0.0, 0
        for i in range(1, len(q) - 1):
            e = abs((b[0] - a[0]) * (a[1] - q[i][1]) - (a[0] - q[i][0]) * (b[1] - a[1])) / l if l > 1e-6 else math.hypot(q[i][0] - a[0], q[i][1] - a[1])
            if e > far:
                far, at = e, i
        return [a, b] if far <= loose else slim(q[:at + 1])[:-1] + slim(q[at:])
    m = max(range(len(line)), key=lambda i: math.hypot(line[i][0] - line[0][0], line[i][1] - line[0][1]))
    out = slim(line[:m + 1])[:-1] + slim(line[m:] + [line[0]])[:-1]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(out, out[1:] + out[:1]))
    return out if area > 0 else out[::-1]


class Edge(object):
    """the outline as a measure: how deep a place lies inside, and where along the line its nearest point is"""

    def __init__(self, line):
        self.line, self.seg, s = [tuple(p) for p in line], [], 0.0
        for a, b in zip(self.line, self.line[1:] + self.line[:1]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l > 1e-6:
                self.seg.append((a[0], a[1], (b[0] - a[0]) / l, (b[1] - a[1]) / l, l, s))
                s += l
        self.long = s

    def at(self, y, z):
        """(depth, below 0 outside; place along the line; the way inwards)"""
        best, where, way = 1e18, 0.0, (0.0, 0.0)
        ins = False
        for ax, ay, dx, dy, l, s in self.seg:
            t = (y - ax) * dx + (z - ay) * dy
            t = 0.0 if t < 0 else l if t > l else t
            px, py = ax + dx * t, ay + dy * t
            e = (y - px) ** 2 + (z - py) ** 2
            if e < best:
                best, where, way = e, s + t, (y - px, z - py)
            by = ay + dy * l
            if (ay > z) != (by > z) and y < ax + dx * l * (z - ay) / (by - ay):
                ins = not ins
        d = math.sqrt(best)
        l = d or 1.0
        way = (way[0] / l, way[1] / l) if ins else (-way[0] / l, -way[1] / l)
        return (d if ins else -d), where, way

    def spots(self, step):
        """points on the line: every corner, and more between them"""
        out = []
        for ax, ay, dx, dy, l, _ in self.seg:
            n = max(1, int(round(l / step)))
            out += [(ax + dx * l * i / n, ay + dy * l * i / n) for i in range(n)]
        return out


def delaunay(P):
    """triangles over the points of a plane"""
    lo, hi = [min(p[k] for p in P) for k in (0, 1)], [max(p[k] for p in P) for k in (0, 1)]
    r = 40 * max(hi[0] - lo[0], hi[1] - lo[1], 1.0)
    c = ((lo[0] + hi[0]) * .5, (lo[1] + hi[1]) * .5)
    Q = list(P) + [(c[0] - r, c[1] - r * .6), (c[0] + r, c[1] - r * .6), (c[0], c[1] + r)]
    n = len(P)

    def ball(t):
        (ax, ay), (bx, by), (cx, cy) = (Q[i] for i in t)
        d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-12:
            return (0.0, 0.0, 1e30)
        a, b, e = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
        x, y = (a * (by - cy) + b * (cy - ay) + e * (ay - by)) / d, (a * (cx - bx) + b * (ax - cx) + e * (bx - ax)) / d
        return (x, y, (ax - x) ** 2 + (ay - y) ** 2)
    T = {(n, n + 1, n + 2): ball((n, n + 1, n + 2))}
    for i in range(n):
        x, y = Q[i]
        bad = [t for t, (u, v, q) in T.items() if (x - u) ** 2 + (y - v) ** 2 < q * (1 - 1e-12)]
        rim = {}
        for t in bad:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if (b, a) in rim:
                    del rim[(b, a)]
                else:
                    rim[(a, b)] = 1
            del T[t]
        for a, b in rim:
            T[(a, b, i)] = ball((a, b, i))
    out = []
    for t in T:
        if max(t) < n:
            (ax, ay), (bx, by), (cx, cy) = (Q[i] for i in t)
            s = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(s) > 1e-6:
                out.append(t if s > 0 else (t[0], t[2], t[1]))
    return out


# --------------------------------------------------------------------------- one stone
def stone(line, x0, deep, rim, W, seed=1, step=8.0, cell=9.0):
    """the front half of a cut stone that lies in the plane x = x0: a wall, a raised rim, facets that climb to the
    middle. Its triangles look forward (+x); behind() makes the other half"""
    e = Edge(line)
    rnd = random.Random(seed)
    P2 = [(p, 0) for p in e.spots(step)]
    near = lambda p, r, some: any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < r * r for q, _ in some)
    outer = len(P2)
    for d, kind in ((rim, 1), (rim * 1.55, 2)):
        for i, (p, _) in enumerate(P2[:outer]):
            a, b = P2[i - 1][0], P2[(i + 1) % outer][0]
            t = (b[0] - a[0], b[1] - a[1])
            l = math.hypot(*t) or 1.0
            for f in (1.0, .8):
                q = (p[0] - t[1] / l * d * f, p[1] + t[0] / l * d * f)
                if e.at(*q)[0] > d * .93 * f and not near(q, step * .42, [r for r in P2 if r[1] == kind]):
                    P2.append((q, kind))
                    break
    y0, z0, y1, z1 = min(p[0] for p in line), min(p[1] for p in line), max(p[0] for p in line), max(p[1] for p in line)
    top = 0.0
    for _ in range(int((y1 - y0) * (z1 - z0) / cell / cell * 9) + 60):
        q = (rnd.uniform(y0, y1), rnd.uniform(z0, z1))
        d = e.at(*q)[0]
        top = max(top, d)
        if d > rim * 2.1 and not near(q, cell * .78, [r for r in P2 if r[1] == 3]) and not near(q, cell * .42, P2):
            P2.append((q, 3))
    top = max(top, rim * 2.0)

    def height(p, kind):
        if kind == 0:
            return deep * .42
        if kind == 1:
            return deep * .74
        if kind == 2:
            return deep * .58
        d = min(1.0, e.at(*p)[0] / top)
        return deep * (.60 + .40 * d) + rnd.uniform(-.11, .11) * deep
    pts = [p for p, _ in P2]
    flat = [t for t in delaunay(pts) if e.at(sum(pts[i][0] for i in t) / 3.0, sum(pts[i][1] for i in t) / 3.0)[0] > .02]
    P = [(x0 + height(p, k), p[0], p[1]) for p, k in P2]
    T = [tuple(t) for t in flat]
    n = len(P)
    P += [(x0, p[0], p[1]) for p, _ in P2[:outer]]          # the wall goes down to the middle plane
    for i in range(outer):
        j = (i + 1) % outer
        T += [(i, n + i, n + j), (i, n + j, j)]
    g = KB.Geo()
    g.P, g.T, g.N, g.UV = P, T, [(1.0, 0.0, 0.0)] * len(P), [(0.0, 0.0)] * len(P)
    g.W = [W(p) if callable(W) else dict(W) for p in P]
    g.lod = g.mat = 0
    return F.shade(g, 24.0)


def behind(g, x0):
    """the other half: the same stone seen from the back"""
    r = g.copy()
    r.P = [(2 * x0 - p[0], p[1], p[2]) for p in g.P]
    r.N = [(-n[0], n[1], n[2]) for n in g.N]
    r.T = [(t[0], t[2], t[1]) for t in g.T]
    return r


def shine(line, x0, wide, W):
    """light that wells out from behind a stone: a strip around its outline, bright at the stone"""
    e = Edge(line)
    q = e.spots(9.0)
    n = len(q)
    P, UV, T = [], [], []
    for i in range(n + 1):
        a, p, b = q[i - 1], q[i % n], q[(i + 1) % n]
        u, v = (p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1])
        lu, lv = math.hypot(*u) or 1.0, math.hypot(*v) or 1.0
        o = (u[1] / lu + v[1] / lv, -u[0] / lu - v[0] / lv)
        l = math.hypot(*o) or 1.0
        f = min(1.7, 2.0 / max(.6, l))
        o = (o[0] / l * f, o[1] / l * f)
        P += [(x0, p[0] - o[0] * .6, p[1] - o[1] * .6), (x0, p[0] + o[0] * wide, p[1] + o[1] * wide)]
        UV += [(.5, .5), (.5, .03)]
        if i < n:
            m = 2 * i
            T += [(m, m + 1, m + 3), (m, m + 3, m + 2)]
    g = KB.Geo()
    g.P, g.UV, g.T, g.N = P, UV, T, [(1.0, 0.0, 0.0)] * len(P)
    g.W = [W(p) for p in P]
    g.lod = g.mat = 0
    return g


def glow(k, c, r, W):
    """a round light that faces the usual view of the game"""
    a = math.radians(56.0)
    see = (math.cos(a), 0.0, math.sin(a))
    x = KB.unit(KB.cross((0, 0, 1), see))
    k.put('shine', K.pane(K.add(c, see, r * .3), x, KB.cross(see, x), r, (0.0, 0.0, 1.0, 1.0), W))


def other_side(g, bones):
    r = g.copy()
    r.P = [(p[0], -p[1], p[2]) for p in g.P]
    r.N = [(n[0], -n[1], n[2]) for n in g.N]
    r.T = [(t[0], t[2], t[1]) for t in g.T]
    r.W = [{bones.get(b, b): v for b, v in w.items()} for w in g.W]
    return r


# --------------------------------------------------------------------------- its picture
def signs(line, rim, seed):
    """circles and chevrons of light in the wide places of a stone"""
    e, rnd = Edge(line), random.Random(seed * 7 + 1)
    y0, z0, y1, z1 = min(p[0] for p in line), min(p[1] for p in line), max(p[0] for p in line), max(p[1] for p in line)
    best = sorted(((e.at(y, z)[0], y, z) for y, z in ((rnd.uniform(y0, y1), rnd.uniform(z0, z1)) for _ in range(900))), reverse=True)
    at, out = [], []
    for d, y, z in best:
        if d < rim * 2.3 or len(at) == 4:
            break
        if all(math.hypot(y - a, z - b) > (d + c) * 1.25 for c, a, b in at):
            at.append((d, y, z))
    for i, (d, y, z) in enumerate(at):
        r = (d - rim * 1.6) * .62
        arc = lambda q, a, b, n=14: [(0.0, y + q * math.cos(math.radians(a + (b - a) * k / n)), z + q * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]
        if i % 2 == 0:
            out += [(arc(r, 20, 160), .34), (arc(r, 200, 340), .34), (arc(r * .42, 0, 360, 10), .30)]
        else:
            out += [([(0, y - r * .8, z + r * .5), (0, y, z - r * .5), (0, y + r * .8, z + r * .5)], .34), ([(0, y - r * .8, z + r * 1.1), (0, y, z + r * .1), (0, y + r * .8, z + r * 1.1)], .30)]
    return C.Wires(out, 3.0) if out else None


class Gem(object):
    def __init__(self, line, x0, rim, seed, glow=1.0):
        self.e, self.x0, self.rim, self.seed = Edge(line), x0, rim, seed
        self.signs = signs(line, rim, seed)
        self.glow = glow

    def paint(self, p, n):
        d, s, way = self.e.at(p[1], p[2])
        sun = C.Coat.SUN
        n = KB.unit(n)
        l = .52 * max(0.0, abs(n[0]) * sun[0] + abs(n[1]) * sun[1] + n[2] * sun[2]) + .48 * (.5 + .5 * n[2])
        far = math.dist(p, HEART) / 150.0
        far = far + .16 * (C.clouds(p[1] * .05 + self.seed, p[2] * .05, 3.0, 2) - .5)
        lit = 0.0
        r = self.rim
        if d < r * 1.02:                                    # worked gold
            f = max(0.0, d) / r
            round_ = math.sin(math.pi * min(1.0, f * .92 + .06))
            slope = way[0] * .25 + way[1] * .75
            if abs(n[0]) < .42:                             # the wall between front and back
                round_, slope = .78, 0.0
            v = 66 + 98 * l + 74 * (round_ - .5) + 58 * slope * (1 if f < .5 else -1)
            v *= .84 + .32 * C.clouds(p[1] * .5, p[2] * .5, self.seed, 3)
            q = s / 8.5
            q = abs(q - math.floor(q) - .5) * 8.5           # notches
            if .30 < f < .72:
                v *= .30 + .70 * C.step(.25, .75, q)
            c = C.look(T_GOLD, v * (1.0 - .30 * C.step(.35, 1.1, far)))
            if f > .9 and abs(n[0]) > .42:
                c = tuple(x * .4 for x in c)
        else:
            e = 1.0 / 10.5
            a = (p[0] * e * .6 + self.seed, p[1] * e, p[2] * e * .8)
            d1, d2, own, w = C.cell(*a)
            gap = d2 - d1
            lean = w[1] * .8 + w[2] * 1.0
            v = 60 + 104 * l + 74 * (own - .5) + 86 * lean
            b1, b2, _, _ = C.cell(a[0] * 2.7 + 5, a[1] * 2.7, a[2] * 2.7)
            fine = 1.0 - C.step(.02, .10, b2 - b1)
            v *= .84 + .34 * C.clouds(p[1] * .32, p[2] * .32, 7 + self.seed, 3)
            v += 58 * (C.step(.05, .09, gap) - C.step(.09, .20, gap))             # the edge of a facet catches the light
            v *= 1.0 - .30 * fine
            crack = 1.0 - C.step(.012, .055, gap)
            hot = 1.0 - C.step(.12, .74, far)
            v += 66 * hot
            k = C.blend(C.look(T_HEART, v), C.look(T_WINE, v), C.step(.10, .34, far))
            c = C.blend(k, C.look(T_DARK, v * .92), C.step(.40, .78, far))
            c = C.blend(c, (12, 3, 16), crack * (.85 - .5 * hot))
            lit = crack * (.22 + .78 * hot) * .95 + .20 * hot * hot
            e = C.step(r * 1.0, r * 2.2, d)                 # the rim throws a shadow, light wells up under it
            c = tuple(x * (.45 + .55 * e) for x in c)
            lit = max(lit, (1.0 - C.step(r * 1.02, r * 1.7, d)) * (.10 + .75 * hot))
            if self.signs is not None:
                q = self.signs.near((0.0, p[1], p[2]))
                if q < 3:
                    lit = max(lit, 1.0 if q < .55 else math.exp(-(q - .55) * 1.8))
        g = (0.0, 0.0, 0.0)
        if lit > .01:
            h = lit * lit * lit
            g = (lit * 255, lit * 96 + h * 128, lit * 118 + h * 104)
            c = tuple(x * (1 - .55 * lit) + y for x, y in zip(c, g))
            g = tuple(x * self.glow for x in g)
        return (c[0], c[1], c[2], 255, g[0], g[1], g[2])


# --------------------------------------------------------------------------- an end
def ending(data, ms, moves, name='Death', after=1000):
    """a new sequence behind all others. moves: {bone name: [(share of the time, shift, quaternion, size)]}, on top of
    how the bone stands when `Stand` begins; bones that follow a global clock are left alone"""
    ch = dict(M._chunks(data))
    order = [t for t, _ in M._chunks(data)]
    q = ch[b'SEQS']
    recs = [q[i:i + 132] for i in range(0, len(q), 132)]
    a = max(struct.unpack_from('<I', r, 84)[0] for r in recs) + after
    b = a + ms
    first = next(r for r in recs if r[:80].split(b'\0')[0].startswith(b'Stand'))
    s0 = struct.unpack_from('<I', first, 80)[0]
    ch[b'SEQS'] = q + name.encode('latin1').ljust(80, b'\0') + struct.pack('<II', a, b) + struct.pack('<fI', 0.0, 1) + first[96:]
    kinds = ((b'KGTR', 3, 1), (b'KGRT', 4, 2), (b'KGSC', 3, 3))
    body, o, out = ch[b'BONE'], 0, b''
    while o < len(body):
        inc = struct.unpack_from('<I', body, o)[0]
        node, tail = body[o:o + inc], body[o + inc:o + inc + 8]
        o += inc + 8
        nm = node[4:84].split(b'\0')[0].decode('latin1')
        if nm not in moves:
            out += node + tail
            continue
        r, have = 96, {}
        while r < len(node):
            t = node[r:r + 4]
            n, it, gs = struct.unpack_from('<IIi', node, r + 4)
            k = KB.TRACKS[t] // 4 * (3 if it > 1 else 1)
            have[t] = (it, gs, [struct.unpack_from('<i%df' % k, node, r + 16 + i * (4 + 4 * k)) for i in range(n)])
            r += 16 + n * (4 + 4 * k)
        new = node[:96]
        for tag, size, at in kinds:
            it, gs, keys = have.pop(tag, (1, -1, []))
            if gs == -1:
                rest = (0.0, 0.0, 0.0) if size == 3 and at == 1 else (0.0, 0.0, 0.0, 1.0) if size == 4 else (1.0, 1.0, 1.0)
                base = next((z[1:1 + size] for z in keys if z[0] >= s0), rest)
                if not keys:                                # still in every other sequence
                    keys = [(f,) + rest for z in recs for f in struct.unpack_from('<II', z, 80)[:1]]
                    it = 1
                for f, mv, qu, sz in moves[nm]:
                    if at == 1:
                        v = tuple(x + y for x, y in zip(base, mv))
                    elif at == 2:
                        v = KB.unit4(product(qu, base)) if hasattr(KB, 'unit4') else normal4(product(qu, base))
                    else:
                        v = tuple(x * sz for x in base)
                    flat = (0.0,) * size if it == 2 else v
                    keys.append((int(round(a + (b - a) * f)),) + tuple(v) + ((flat + flat) if it > 1 else ()))
            if keys:
                k = size * (3 if it > 1 else 1)
                new += tag + struct.pack('<IIi', len(keys), it, gs) + b''.join(struct.pack('<i%df' % k, z[0], *z[1:]) for z in keys)
        for tag, (it, gs, keys) in have.items():
            k = KB.TRACKS[tag] // 4 * (3 if it > 1 else 1)
            new += tag + struct.pack('<IIi', len(keys), it, gs) + b''.join(struct.pack('<i%df' % k, z[0], *z[1:]) for z in keys)
        out += struct.pack('<I', len(new)) + new[4:] + tail
    ch[b'BONE'] = out
    # every geoset carries a box for every sequence
    geos, o, res = ch[b'GEOS'], 0, b''
    n = len(recs)
    for raw, size in zip(M._parse_geosets(geos, 800), sizes(geos)):
        g = geos[o:o + size]
        o += size
        at = g.index(b'UVAS', 0)
        e = at - 28 * n
        assert struct.unpack_from('<I', g, e - 4)[0] == n
        box = g[e:e + 28] if n else g[e - 32:e - 4]
        g = g[:e - 4] + struct.pack('<I', n + 1) + g[e:at] + box + g[at:]
        res += struct.pack('<I', len(g)) + g[4:]
    ch[b'GEOS'] = res
    return KB.extents(b'MDLX' + b''.join(M._chunk(t, ch[t]) for t in order))


def sizes(geos):
    o = 0
    while o < len(geos):
        n = struct.unpack_from('<I', geos, o)[0]
        yield n
        o += n


def product(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def normal4(q):
    l = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / l for c in q)


def spin(axis, deg):
    a, s = KB.unit(axis), math.sin(math.radians(deg) * .5)
    return (a[0] * s, a[1] * s, a[2] * s, math.cos(math.radians(deg) * .5))


# --------------------------------------------------------------------------- the being
PLATES = 'b1 b2 b3 b4 b5 b6 b7 b8 b9 b13 b14 b15 b16 b17 b18 b19'.split()


def naaru(data):
    from PIL import Image
    k = S.Suit(data, 'Naaru')
    old = k.b.m.geos[0]
    L = k.life
    B = {n: k.node('bone_' + n) for n in ['b0'] + PLATES}
    other = {B[a]: B[b] for a, b in (('b1', 'b2'), ('b5', 'b7'), ('b8', 'b9'), ('b13', 'b14'), ('b16', 'b17'), ('b18', 'b19'))}
    name = {v: n for n, v in B.items()}
    big, cut = [], []
    for q in KB.pieces(old):                                # shards that only touch hang on bones of their own
        some = {}
        for t in q:
            w = {}
            for i in old.T[t]:
                for b, v in old.W[i].items():
                    w[b] = w.get(b, 0.0) + v
            some.setdefault(max(sorted(w), key=w.get), []).append(t)
        cut += [some[b] for b in sorted(some)]
    for q in cut:
        vs = {i for t in q for i in old.T[t]}
        lo, hi = [min(old.P[i][c] for i in vs) for c in range(3)], [max(old.P[i][c] for i in vs) for c in range(3)]
        w = {}
        for i in vs:
            for b, v in old.W[i].items():
                w[b] = w.get(b, 0.0) + v
        top = name.get(max(sorted(w), key=w.get))
        if hi[1] < -.5 or len(q) < 14:                      # the left one is mirrored
            continue
        big.append((top, q, vs, lo, hi))
    parts, info = [], []
    for top, q, vs, lo, hi in big:
        if top == 'b0' or (top == 'b6' and hi[1] - lo[1] < 22):       # the heart and the eyes are made anew
            continue
        x0 = (lo[0] + hi[0]) * .5
        line = outline(old, q)
        mid = lo[1] < -.5
        area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(line, line[1:] + line[:1]))) * .5
        rim = max(1.15, min(3.0, .085 * math.sqrt(area) + .55))
        deep = max(2.6, min(7.2, .16 * math.sqrt(area) + .6))
        W = lambda p, b=B[top]: {b: 1.0}
        seed = 3 + len(parts)
        step, cell = max(4.2, min(13.0, rim * 4.6)), max(5.0, min(14.0, .21 * math.sqrt(area) + 3.0))     # there are many of them on a map
        parts.append((stone(line, x0, deep, rim, W, seed, step, cell), 'vd_naaru', 'Gem', (line, x0, rim, seed), 1.0 if area > 300 else 1.35))
        info.append((x0, mid, line, W, max(5.0, min(11.0, .16 * math.sqrt(area) + 3.0))))
    skin = C.Skin(parts, 512).lay()
    for (g, _, _, _, _), (x0, mid, line, W, wide) in zip(parts, info):
        k.put('shine', shine(line, x0, wide, W))
        if not mid:
            k.put('shine', other_side(shine(line, x0, wide, W), other))
        both = KB.join(g, behind(g, x0))
        k.put('skin', both)
        if not mid:
            k.put('skin', other_side(both, other))
    k.skin('skin', skin, True, lit=True, rim=.42)
    # ---- the eyes: rings of gold around a star
    W6 = {B['b6']: 1.0}
    for s in (1, -1):
        c = (3.0, 29.4 * s, 332.0)
        S.hoop(k, c, (1, 0, 0), 8.6, 1.7, W6, 16, 1.2)
        S.gem(k, (2.6, c[1], c[2]), (1, 0, 0), 9.0, 6.6, W6, 11, 8, 'heart')
        glow(k, c, 15.0, W6)
    # ---- the heart
    H = k.limb('Heart', L.hover(1.6, 3400), on=B['b3'], at=HEART)
    spin_ = k.limb('HeartTurn', L.turning(9000, 1, (0, 0, 1)), on=H, at=HEART)
    S.gem(k, HEART, (0, 0, 1), 26.0, 7.4, {spin_: 1.0}, 4, 6, 'heart')
    glow(k, HEART, 52.0, {H: 1.0})
    k.glint(HEART, 22.0, {H: 1.0})
    # ---- a halo of signs, and splinters that circle
    at = (-7.0, 0.0, 268.0)
    halo = k.limb('Halo', L.turning(24000, 1, (1, 0, 0)), on=B['b0'], at=at)
    HW = {halo: 1.0}
    K.broken_ring(k, at, (1, 0, 0), 74.0, HW, [(6, 54), (66, 114), (126, 174), (186, 234), (246, 294), (306, 354)], 2.0, 1.5, stars=(0, 60, 120, 180, 240, 300), ref=(0, 0, 1), size=1.0)
    back = k.limb('Halo2', L.turning(17000, -1, (1, 0, 0)), on=B['b0'], at=at)
    for i in range(9):
        a = math.radians(40 * i)
        r = 90.0 + 7 * (i % 3)
        d = (0.0, math.sin(a), math.cos(a))
        S.gem(k, (at[0], at[1] + r * d[1], at[2] + r * d[2]), d, 17.0 - 3 * (i % 3), 2.7, {back: 1.0}, 40 + i, 5, 'heart')
    orbit = k.limb('Orbit', L.turning(7000, 1, KB.unit((.12, .05, 1))), on=B['b0'], at=HEART)
    for i in range(5):
        a = 2 * math.pi * i / 5
        p = (HEART[0] + 40 * math.cos(a), 40 * math.sin(a), HEART[2] - 6 + 9 * (i % 2))
        S.gem(k, p, (.2 * math.cos(a), .2 * math.sin(a), 1), 11.0, 2.4, {orbit: 1.0}, 60 + i, 5, 'heart')
    k.own['heart'] = lambda: k.layers([(0, 0x1, HEARTS, None, None), (3, 0x3, S.RIM, None, .7)])
    k.own['shine'] = lambda: k.layers([(3, 0x11, 'Textures\\Red_Glow3.blp', None, None), (3, 0x11, 'Textures\\Purple_Glow.blp', None, .55)])
    k.rank['shine'] = 3
    k.portrait('Head Second Ref', (4, 0, 300), 250, -26, 0, hold=0)
    d = k.finish()
    rnd = random.Random(5)
    moves = {}
    for n in PLATES:
        if n == 'b15':                                      # hangs on the head
            continue
        p = k.b.pivot[B[n]]
        way = {'b1': (0, 26, -34), 'b2': (0, -26, -34), 'b3': (18, 0, 8), 'b4': (10, 0, 40), 'b5': (46, 38, 14), 'b7': (46, -38, 14), 'b6': (-8, 0, 58), 'b8': (-12, 64, -4), 'b9': (-12, -64, -4), 'b13': (30, 18, -20), 'b14': (30, -18, -20), 'b16': (22, 40, 30), 'b17': (22, -40, 30), 'b18': (10, 74, 42), 'b19': (10, -74, 42)}[n]
        ax = tuple(rnd.uniform(-1, 1) for _ in range(3))
        t = rnd.uniform(70, 150)
        moves['bone_' + n] = [(0.0, (0, 0, 0), spin(ax, 0), 1.0), (.10, tuple(-.10 * c for c in way), spin(ax, -4), 1.05), (.22, tuple(.62 * c for c in way), spin(ax, t * .28), 1.0),
                              (.48, tuple(c * 1.05 - (22 if i == 2 else 0) for i, c in enumerate(way)), spin(ax, t * .7), .82), (.78, tuple(c * 1.2 - (92 if i == 2 else 0) for i, c in enumerate(way)), spin(ax, t), .34),
                              (1.0, tuple(c * 1.25 - (130 if i == 2 else 0) for i, c in enumerate(way)), spin(ax, t * 1.1), .001)]
    no, still = (0, 0, 0), (0, 0, 0, 1.0)
    moves['bone_b0'] = [(0.0, no, still, 1.0), (1.0, no, still, 1.0)]
    moves['Heart'] = [(0.0, no, still, 1.0), (.08, no, still, .5), (.18, no, still, 2.6), (.40, no, still, 1.2), (.70, no, still, .3), (.85, no, still, .001), (1.0, no, still, .001)]
    for n, r in (('Halo', 1.7), ('Halo2', 2.1), ('Orbit', 2.6)):
        moves[n] = [(0.0, no, still, 1.0), (.12, no, still, .8), (.45, no, still, r * .8), (.72, no, still, r), (.86, no, still, .001), (1.0, no, still, .001)]
    d = ending(d, 2200, moves)
    im = heart_picture()
    k.pics[HEARTS] = (im.convert('RGBA'), Image.new('L', im.size, 255))
    return d, k.pics, {}


HEARTS = 'war3mapImported\\Void\\NaaruHeart.blp'


def heart_picture():
    """the crystal of the buildings in the red of the heart, for the heart and the splinters"""
    from PIL import Image
    import vd_art as A
    im = A.crystal(256).convert('L').resize((128, 128), Image.LANCZOS)
    look = [C.look(T_HEART, min(255, 26 + v * 1.02)) for v in range(256)]
    return Image.merge('RGB', [im.point([int(max(0, min(255, c[i]))) for c in look]) for i in range(3)])
