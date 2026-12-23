"""An MDX 800 made smaller without a change anyone can see (used by squeeze.py; 2026-12-23, tested by the user in 1.31).

Keys      a bone key that its neighbours already give goes away. "Already give" is measured where it shows: how far the
          skin, an attachment or an emitter below that bone moves on the map (units), not in degrees; half as much is
          allowed in stand and portrait sequences. A sequence in which a bone stands still keeps one key, as Blizzard's
          own models do. The values are rounded to what the same distance allows, so they pack well.
Geometry  points to 1/128 of a unit (finer in small models), normals to 1/64, texture places to 1/2048; exact duplicate
          points merged; triangles and points in an order that packs well - only for skins whose order cannot be seen.

What must stay exactly as it is (each of these showed in a comparison of all models):
  * both keys around a half turn (the last digits decide which way round it goes),
  * the length of a turn that is not 1 (it makes the part a little smaller) and both keys of such a turn that stands still,
  * the order of triangles that lie exactly on each other,
  * tracks that name a loop the model does not have (mdxdown.mend repairs those first).
"""
import bisect
import collections
import math
import struct

GEO = ((b'VRTX', 12), (b'NRMS', 12), (b'PTYP', 4), (b'PCNT', 4), (b'PVTX', 2), (b'GNDX', 1), (b'MTGC', 4), (b'MATS', 4))
# where the node starts inside an entry of the chunk (after the entry's own size)
NODE_AT = {b'BONE': 0, b'HELP': 0, b'CLID': 0, b'EVTS': 0, b'LITE': 4, b'ATCH': 4, b'PRE2': 4, b'PREM': 4, b'RIBB': 4}
DEFAULT = {b'KGTR': (0., 0., 0.), b'KGRT': (0., 0., 0., 1.), b'KGSC': (1., 1., 1.)}
CLICK = (30.0, 1.0, 30.0), 3.0, .25     # shapes that only catch mouse clicks: levers, error and step that are enough
SHOTS = 5                               # moments of every sequence at which the levers are measured
REACH = 10.0                            # size assumed for whatever hangs on an attachment or emitter
FINE = 0.5                              # share of the error allowed in stand and portrait sequences


def _chunks(b):
    p, out = 4, []
    while p + 8 <= len(b):
        s = struct.unpack_from('<I', b, p + 4)[0]
        out.append([b[p:p + 4], b[p + 8:p + 8 + s]])
        p += 8 + s
    return out


def _entries(tag, c):
    """(start, node offset, node end, end) of every node of a chunk"""
    p = 0
    while p < len(c):
        n = p + NODE_AT[tag]
        inc = struct.unpack_from('<I', c, n)[0]
        if NODE_AT[tag]:
            q = p + struct.unpack_from('<I', c, p)[0]
        elif tag == b'BONE':
            q = n + inc + 8
        elif tag == b'HELP':
            q = n + inc
        elif tag == b'CLID':
            q = n + inc + 4 + {0: 24, 1: 24, 2: 16, 3: 28}[struct.unpack_from('<I', c, n + inc)[0]]
        else:
            q = n + inc + 12 + 4 * struct.unpack_from('<I', c, n + inc + 4)[0]
        yield p, n, n + inc, q
        p = q


def geosets(c):
    p, out = 0, []
    while p < len(c):
        size = struct.unpack_from('<I', c, p)[0]
        q, g = p + 4, {}
        for tag, item in GEO:
            if c[q:q + 4] != tag:
                raise ValueError('geoset layout')
            k = struct.unpack_from('<I', c, q + 4)[0]
            g[tag] = (k, c[q + 8:q + 8 + k * item])
            q += 8 + k * item
        g['mat'] = struct.unpack_from('<I', c, q)[0]
        g['head'] = c[q:q + 12]
        q += 12
        n = 32 + 28 * struct.unpack_from('<I', c, q + 28)[0]
        g['ext'] = c[q:q + n]
        q += n
        if c[q:q + 4] != b'UVAS':
            raise ValueError('geoset layout')
        sets = struct.unpack_from('<I', c, q + 4)[0]
        q += 8
        g['uv'] = []
        for _ in range(sets):
            k = struct.unpack_from('<I', c, q + 4)[0]
            g['uv'].append(c[q + 8:q + 8 + 8 * k])
            q += 8 + 8 * k
        if q != p + size:
            raise ValueError('geoset size')
        out.append(g)
        p += size
    return out


def _geo_bytes(g):
    b = b''.join(t + struct.pack('<I', g[t][0]) + g[t][1] for t, _ in GEO) + g['head'] + g['ext']
    b += b'UVAS' + struct.pack('<I', len(g['uv'])) + b''.join(b'UVBS' + struct.pack('<I', len(u) // 8) + u for u in g['uv'])
    return struct.pack('<I', len(b) + 4) + b


# ------------------------------------------------------------------------------- how far a bone carries what it carries
def _value(track, t, s, e, loops, default):
    """the value of a track at the moment t of the sequence s..e"""
    it, gs, keys = track
    if 0 <= gs < len(loops):
        s, e = 0, loops[gs]
        t = t % e if e else 0
    lo = bisect.bisect_left(keys, s, key=lambda k: k[0])
    hi = bisect.bisect_right(keys, e, key=lambda k: k[0]) - 1
    if hi < lo:
        return default
    a = max(lo, bisect.bisect_right(keys, t, lo, hi + 1, key=lambda k: k[0]) - 1)
    b = min(hi, a + 1)
    f = 0.0
    if keys[b][0] > keys[a][0] and t > keys[a][0]:
        f = min(1.0, (t - keys[a][0]) / (keys[b][0] - keys[a][0]))
    if not it or not f:
        return keys[a][1]
    x, y = keys[a][1], keys[b][1]
    if len(x) == 4 and sum(p * q for p, q in zip(x, y)) < 0:
        y = [-q for q in y]
    r = [p + (q - p) * f for p, q in zip(x, y)]
    if len(x) == 4:
        n = math.sqrt(sum(p * p for p in r)) or 1.0
        r = [p / n for p in r]
    return r


def _pose(nodes, order, pivot, t, s, e, loops):
    """{node: (3 x 4 matrix, scale, place of its pivot)}"""
    out = {}
    for i in order:
        parent, tr = nodes[i]
        p = pivot(i)
        T = _value(tr[b'KGTR'], t, s, e, loops, (0, 0, 0)) if b'KGTR' in tr else (0, 0, 0)
        S = _value(tr[b'KGSC'], t, s, e, loops, (1, 1, 1)) if b'KGSC' in tr else (1, 1, 1)
        if b'KGRT' in tr:
            x, y, z, w = _value(tr[b'KGRT'], t, s, e, loops, (0, 0, 0, 1))
            R = (1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y))
        else:
            R = (1, 0, 0, 0, 1, 0, 0, 0, 1)
        L = []
        for r in range(3):
            a, b, c = R[3 * r] * S[0], R[3 * r + 1] * S[1], R[3 * r + 2] * S[2]
            L += [a, b, c, p[r] + T[r] - a * p[0] - b * p[1] - c * p[2]]
        size = max(abs(v) for v in S)
        if parent in out:
            Q, up, _ = out[parent]
            O = []
            for r in range(3):
                a, b, c, d = Q[4 * r:4 * r + 4]
                for k in range(4):
                    O.append(a * L[k] + b * L[4 + k] + c * L[8 + k] + (d if k == 3 else 0))
            size *= up
            L = O
        at = (L[0] * p[0] + L[1] * p[1] + L[2] * p[2] + L[3], L[4] * p[0] + L[5] * p[1] + L[6] * p[2] + L[7],
              L[8] * p[0] + L[9] * p[1] + L[10] * p[2] + L[11])
        out[i] = (L, size, at)
    return out


def _levers(ch, seqs, loops):
    """{node: [turn, shift, scale]}: how far the farthest thing the node carries moves for a radian / a unit / a scale of
    1, the largest over the bind pose and a few moments of every sequence (wings unfold, bodies fly up); 'soft': the
    nodes that only carry click shapes"""
    d = dict((t, c) for t, c in ch)
    piv = d.get(b'PIVT', b'')
    places = [struct.unpack_from('<3f', piv, 12 * i) for i in range(len(piv) // 12)]

    def pivot(i):
        return places[i] if 0 <= i < len(places) else (0., 0., 0.)
    nodes, kind = {}, {}
    for t, c in ch:
        if t not in NODE_AT:
            continue
        for p, n, e, q in _entries(t, c):
            i, parent = struct.unpack_from('<ii', c, n + 84)
            tr, r = {}, n + 96
            while r < e and c[r:r + 4] in DEFAULT:
                tag = c[r:r + 4]
                k, it, gs = struct.unpack_from('<IIi', c, r + 4)
                vs = len(DEFAULT[tag])
                rec = 4 + 4 * vs * (1 if it < 2 else 3)
                if k:
                    tr[tag] = (it, gs, [(struct.unpack_from('<i', c, r + 16 + j * rec)[0],
                                         struct.unpack_from('<%df' % vs, c, r + 20 + j * rec)) for j in range(k)])
                r += 16 + k * rec
            nodes[i] = (parent, tr)
            kind[i] = t

    def chain(i):
        out = []
        while i in nodes and i not in out:
            out.append(i)
            i = nodes[i][0]
        return out
    order, seen = [], set()
    for i in nodes:
        for a in reversed(chain(i)):
            if a not in seen:
                seen.add(a)
                order.append(a)
    # what is carried: (share of every bone above it, number of bones, the bones, middle, radius) of each vertex group
    load = []
    for g in geosets(d.get(b'GEOS', b'')):
        nv, vb = g[b'VRTX']
        V = struct.unpack('<%df' % (3 * nv), vb)
        counts = struct.unpack('<%dI' % g[b'MTGC'][0], g[b'MTGC'][1])
        mats = struct.unpack('<%dI' % g[b'MATS'][0], g[b'MATS'][1])
        box = {}
        for i, k in enumerate(g[b'GNDX'][1]):
            x, y, z = V[3 * i], V[3 * i + 1], V[3 * i + 2]
            b = box.get(k)
            if b is None:
                box[k] = [x, y, z, x, y, z]
                continue
            if x < b[0]:
                b[0] = x
            if y < b[1]:
                b[1] = y
            if z < b[2]:
                b[2] = z
            if x > b[3]:
                b[3] = x
            if y > b[4]:
                b[4] = y
            if z > b[5]:
                b[5] = z
        at = 0
        for k, n in enumerate(counts):
            bones = [m for m in mats[at:at + n] if m in nodes]
            at += n
            if k in box and bones:
                b = box[k]
                load.append((collections.Counter(a for m in bones for a in chain(m)), len(bones), bones,
                             ((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2), math.dist(b[:3], b[3:]) / 2))
    for i, t in kind.items():
        if t in (b'ATCH', b'PRE2', b'PREM', b'RIBB', b'LITE', b'EVTS'):
            load.append((collections.Counter(chain(i)), 1, [i], pivot(i), REACH))
    out = {}

    def look(M):
        for share, n, bones, c, radius in load:
            x = y = z = s = 0.0
            for m in bones:
                w, k, _ = M[m]
                x += w[0] * c[0] + w[1] * c[1] + w[2] * c[2] + w[3]
                y += w[4] * c[0] + w[5] * c[1] + w[6] * c[2] + w[7]
                z += w[8] * c[0] + w[9] * c[1] + w[10] * c[2] + w[11]
                s = max(s, k)
            f = 1.0 / len(bones)
            middle = (x * f, y * f, z * f)
            r = radius * s
            for a, k in share.items():
                w = k / n
                far = (math.dist(middle, M[a][2]) + r) * w
                got = out.get(a)
                if got is None:
                    got = out[a] = [0.0, 0.0, 0.0]
                parent = nodes[a][0]
                up = M[parent][1] if parent in M else 1.0
                own = M[a][1] / up if up else 1.0
                if far > got[0]:
                    got[0] = far
                if w * up > got[1]:
                    got[1] = w * up
                if far / max(own, .02) > got[2]:
                    got[2] = far / max(own, .02)
    look(_pose({i: (parent, {}) for i, (parent, tr) in nodes.items()}, order, pivot, 0, 0, 0, loops))
    out['soft'] = {a for i, t in kind.items() if t == b'CLID' for a in chain(i)} - set(out)
    for s, e, _ in seqs:
        for k in range(SHOTS):
            look(_pose(nodes, order, pivot, s + (e - s) * k / (SHOTS - 1.0), s, e, loops))
    return out


# ------------------------------------------------------------------------------- keys
def _turn_error(a, b, f, v):
    d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
    s = 1.0
    if d < 0:
        d = -d
        s = -1.0
    if d > .99995:
        ka, kb = 1 - f, f * s
    else:
        th = math.acos(d if d < 1 else 1.0)
        q = math.sin(th)
        ka, kb = math.sin((1 - f) * th) / q, math.sin(f * th) / q * s
    x = [ka * p + kb * r for p, r in zip(a, b)]
    n = math.sqrt((x[0] ** 2 + x[1] ** 2 + x[2] ** 2 + x[3] ** 2) * (v[0] ** 2 + v[1] ** 2 + v[2] ** 2 + v[3] ** 2)) or 1.0
    c = abs(x[0] * v[0] + x[1] * v[1] + x[2] * v[2] + x[3] * v[3]) / n
    return 2 * math.acos(c) if c < 1 else 0.0


def _shift_error(a, b, f, v):
    return math.sqrt((a[0] + (b[0] - a[0]) * f - v[0]) ** 2 + (a[1] + (b[1] - a[1]) * f - v[1]) ** 2
                     + (a[2] + (b[2] - a[2]) * f - v[2]) ** 2)


def _thin(tag, keys, tol):
    """indices of the keys to keep: linear track, error <= tol at every key left out; turns of more than 40 degrees split"""
    n = len(keys)
    if n == 1:
        return [0]
    error = _turn_error if tag == b'KGRT' else _shift_error
    keep = {0, n - 1}
    todo = [(0, n - 1)]
    while todo:
        lo, hi = todo.pop()
        if hi - lo < 2:
            continue
        t0, a = keys[lo]
        t1, b = keys[hi]
        dt = float(t1 - t0) or 1.0
        worst, at = -1.0, lo
        for j in range(lo + 1, hi):
            e = error(a, b, (keys[j][0] - t0) / dt, keys[j][1])
            if e > worst:
                worst, at = e, j
        if worst <= tol and tag == b'KGRT' and _turn_error(a, a, 0, b) > .7:
            at = (lo + hi) // 2
            worst = tol + 1
        if worst > tol:
            keep.add(at)
            todo += [(lo, at), (at, hi)]
    return sorted(keep)


def _power_of_two(x):
    return 2.0 ** math.floor(math.log(max(x, 2.0 ** -20), 2))


def _round_turn(v, step):
    """the rounded turn keeps the length it had (some models have turns a little shorter than 1, which shows as a
    slightly smaller part): of the 16 neighbours on the grid the one nearest in both"""
    n2 = sum(x * x for x in v)
    lo = [math.floor(x / step) for x in v]
    best = None
    for m in range(16):
        q = [(l + (m >> k & 1)) * step for k, l in enumerate(lo)]
        d = sum(x * x for x in q)
        c = ((d - n2) / 2) ** 2 + sum((x - y) ** 2 for x, y in zip(q, v))
        if best is None or c < best[0]:
            best = (c, q)
    return tuple(x + 0.0 for x in best[1])


def _track(tag, raw, seqs, loops, lever, T, Q):
    """one KGTR / KGRT / KGSC track with fewer keys and rounded values; b'' when it does nothing at all"""
    n, it, gs = struct.unpack_from('<IIi', raw, 4)
    turn = tag == b'KGRT'
    vs = 4 if turn else 3
    rec = 4 + 4 * vs * (1 if it < 2 else 3)
    if not n:
        return b''
    if gs >= len(loops):
        return raw                              # names a loop the model does not have: whatever the game makes of it stays
    lever = max(lever[0], 1.0) if turn else max(lever[1], .05) if tag == b'KGTR' else max(lever[2], 1.0)
    tol = T / lever
    step = min(_power_of_two(Q / lever), 1 / 64.0 if turn else 1 / 128.0 if tag == b'KGSC' else 1.0)
    if it > 1:                                  # curves: every key kept, only the values rounded
        rows = [struct.unpack_from('<i%df' % (3 * vs), raw, 16 + i * rec) for i in range(n)]
        return raw[:16] + b''.join(struct.pack('<i%df' % (3 * vs), r[0], *[round(x / step) * step for x in r[1:]]) for r in rows)
    keys = [(struct.unpack_from('<i', raw, 16 + i * rec)[0], struct.unpack_from('<%df' % vs, raw, 20 + i * rec)) for i in range(n)]
    loop = 0 <= gs < len(loops)
    spans = [(min(keys[0][0], 0), max(loops[gs], keys[-1][0]), 1.0)] if loop else seqs

    def same(a, b, t):
        return (_turn_error(a, a, 0, b) if turn else _shift_error(a, a, 0, b)) <= t
    out = []
    for s, e, share in spans:
        k = [x for x in keys if s <= x[0] <= e]
        if not k:
            continue
        here = tol * share
        if it == 0:                             # no interpolation: a key like the one before it changes nothing
            r = [k[0]]
            for x in k[1:]:
                if not same(r[-1][1], x[1], here * .3):
                    r.append(x)
        elif all(same(k[0][1], x[1], here * .5) for x in k[1:]):
            r = [k[0]]
            # a turn whose length is not 1 may look different with one key and with two: keep both
            if turn and len(k) > 1 and abs(sum(x * x for x in k[0][1]) - 1) > .002:
                r = [k[0], k[-1]]
        else:
            r = [k[i] for i in _thin(tag, k, here)]
        if len(r) == 1 and not loop:
            r = [(s, r[0][1])]
        out += r
    if not out:
        return raw                              # nothing any sequence plays: left alone
    if all(same(DEFAULT[tag], v, tol * .1) for _, v in out):
        return b''
    # half turns between two keys: which way round is decided by the last digits, so those keys stay exactly as they are
    exact = set()
    if turn:
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if abs(sum(p * q for p, q in zip(a, b))) < .12:
                exact |= {t0, t1}
        have = {t for t, _ in out}
        more = [x for x in keys if x[0] in exact and x[0] not in have and any(s <= x[0] <= e for s, e, _ in spans)]
        if more:
            out = sorted(out + more)
        out = [(t, v if t in exact else _round_turn(v, step)) for t, v in out]
        out = [(t, v if any(v) else (0., 0., 0., 1.)) for t, v in out]
    else:
        out = [(t, tuple(round(x / step) * step + 0.0 for x in v)) for t, v in out]
    return tag + struct.pack('<IIi', len(out), it, gs) + b''.join(struct.pack('<i%df' % vs, t, *v) for t, v in out)


def _nodes(ch, seqs, loops, T, Q):
    levers = _levers(ch, seqs, loops)
    for x in ch:
        t, c = x
        if t not in NODE_AT:
            continue
        new = []
        for p, n, e, q in _entries(t, c):
            i = struct.unpack_from('<i', c, n + 84)[0]
            r, tr = n + 96, b''
            while r < e:
                tag = c[r:r + 4]
                if tag not in DEFAULT:
                    tr += c[r:e]
                    break
                k, it = struct.unpack_from('<II', c, r + 4)
                raw = c[r:r + 16 + k * (4 + 4 * len(DEFAULT[tag]) * (1 if it < 2 else 3))]
                if t == b'CLID' or i not in levers and i in levers['soft']:
                    tr += _track(tag, raw, seqs, loops, *CLICK)
                elif i in levers:
                    tr += _track(tag, raw, seqs, loops, levers[i], T, Q)
                elif t not in (b'BONE', b'HELP'):
                    tr += raw                   # (a bone or helper that carries nothing at all needs no keys)
                r += len(raw)
            body = c[n + 4:n + 96] + tr
            node = struct.pack('<I', len(body) + 4) + body + c[e:q]
            new.append(struct.pack('<I', len(node) + 4) + node if NODE_AT[t] else node)
        x[1] = b''.join(new)


# ------------------------------------------------------------------------------- geometry
def _blend_modes(c):
    """blend mode of every layer of every material"""
    out, p = [], 0
    while p < len(c):
        n = struct.unpack_from('<I', c, p)[0]
        q, modes = p + 20, []
        for _ in range(struct.unpack_from('<I', c, p + 16)[0]):
            modes.append(struct.unpack_from('<I', c, q + 4)[0])
            q += struct.unpack_from('<I', c, q)[0]
        out.append(modes)
        p += n
    return out


def _in_strips(tris):
    """triangles in strips of neighbours: each next one shares an edge with the last where it can"""
    def key(a, b):
        return (a, b) if a < b else (b, a)
    edge = {}
    for i, t in enumerate(tris):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edge.setdefault(key(a, b), []).append(i)
    done, out, start = bytearray(len(tris)), [], 0
    while len(out) < len(tris):
        while done[start]:
            start += 1
        cur = start
        while cur is not None:
            done[cur] = 1
            out.append(cur)
            t, cur, best = tris[cur], None, 9
            for a, b in ((t[1], t[2]), (t[2], t[0]), (t[0], t[1])):
                for j in edge[key(a, b)]:
                    if not done[j]:
                        u = tris[j]
                        free = sum(1 for x, y in ((u[0], u[1]), (u[1], u[2]), (u[2], u[0])) for k in edge[key(x, y)] if not done[k])
                        if free < best:
                            best, cur = free, j
    return [tris[i] for i in out]


def _layered(geos):
    """numbers of the meshes with a triangle that exists twice (layers lying exactly on each other): which one wins there
    depends on the order of triangles and corners, so those keep theirs"""
    seen, out = {}, set()
    for k, g in enumerate(geos):
        v = g[b'VRTX'][1]
        ix = struct.unpack('<%dH' % g[b'PVTX'][0], g[b'PVTX'][1])
        for a in range(0, len(ix) - 2, 3):
            q = frozenset(v[12 * j:12 * j + 12] for j in ix[a:a + 3])
            first = seen.setdefault(q, (k, a))
            if first != (k, a):
                out |= {first[0], k}
    return out


def _round_geometry(geos, fine):
    far = max([max(map(abs, struct.unpack('<%df' % (3 * g[b'VRTX'][0]), g[b'VRTX'][1])), default=0) for g in geos] or [0])
    step = min(fine, 2.0 ** math.floor(math.log(max(far, 1e-3) / 4096.0, 2)))

    def f(b, s):
        n = len(b) // 4
        return struct.pack('<%df' % n, *[round(x / s) * s + 0.0 if abs(x) < 1e6 else x for x in struct.unpack('<%df' % n, b)])
    for g in geos:
        g[b'VRTX'] = (g[b'VRTX'][0], f(g[b'VRTX'][1], step))
        g[b'NRMS'] = (g[b'NRMS'][0], f(g[b'NRMS'][1], 1 / 64.0))
        g['uv'] = [f(u, 1 / 2048.0) for u in g['uv']]


def _repack(g, modes, loose):
    """one mesh with its duplicate points merged and in an order that packs well"""
    nv = g[b'VRTX'][0]
    v, nr, gx = g[b'VRTX'][1], g[b'NRMS'][1], g[b'GNDX'][1]
    idx = struct.unpack('<%dH' % g[b'PVTX'][0], g[b'PVTX'][1])
    kinds = set(struct.unpack('<%dI' % g[b'PTYP'][0], g[b'PTYP'][1]))
    if (g[b'NRMS'][0] != nv or g[b'GNDX'][0] != nv or any(len(u) != 8 * nv for u in g['uv']) or len(idx) % 3
            or kinds != {4} or g[b'PCNT'][0] != 1):
        return                                  # not one plain list of triangles: left alone
    seen, new, src = {}, [], []
    for i in range(nv):
        k = (v[12 * i:12 * i + 12], nr[12 * i:12 * i + 12], gx[i]) + tuple(u[8 * i:8 * i + 8] for u in g['uv'])
        j = seen.get(k)
        if j is None:
            j = seen[k] = len(src)
            src.append(i)
        new.append(j)
    tris = [(new[idx[i]], new[idx[i + 1]], new[idx[i + 2]]) for i in range(0, len(idx), 3)]
    if loose and all(m in (0, 1, 3, 4) for m in modes):     # opaque, cut out or additive: the order cannot be seen
        tris = _in_strips(tris)
    num, order, corners = {}, [], []
    for t in tris:
        for a in t:
            if a not in num:
                num[a] = len(order)
                order.append(src[a])
        x = [num[a] for a in t]
        m = x.index(max(x)) if loose else 0     # every triangle starts at its newest corner, so the numbers run up
        corners += x[m:] + x[:m]
    g[b'VRTX'] = (len(order), b''.join(v[12 * i:12 * i + 12] for i in order))
    g[b'NRMS'] = (len(order), b''.join(nr[12 * i:12 * i + 12] for i in order))
    g[b'GNDX'] = (len(order), bytes(gx[i] for i in order))
    g['uv'] = [b''.join(u[8 * i:8 * i + 8] for i in order) for u in g['uv']]
    g[b'PVTX'] = (len(corners), struct.pack('<%dH' % len(corners), *corners))


# ------------------------------------------------------------------------------- the model
def height(data):
    """height of the tallest mesh, 40 .. 4000 (100 for a model without any)"""
    d = dict((t, c) for t, c in _chunks(data))
    tops = [struct.unpack_from('<%df' % (3 * g[b'VRTX'][0]), g[b'VRTX'][1])[2::3] for g in geosets(d.get(b'GEOS', b''))]
    return min(max(max([max(z) - min(z) for z in tops if z] or [100.0]), 40.0), 4000.0)


def shrink(data, error, step, fine=1 / 128.0):
    """data (MDX 800) with movements off by at most about `error` units of the model, key values rounded to about `step`
    and points to `fine`; any other version comes back as it is"""
    if data[:4] != b'MDLX':
        return data
    ch = _chunks(data)
    d = dict((t, c) for t, c in ch)
    if struct.unpack_from('<I', d.get(b'VERS', bytes(4)))[0] != 800:
        return data
    s, seqs = d.get(b'SEQS', b''), []
    for i in range(len(s) // 132):
        calm = s[132 * i:132 * i + 80].lower().lstrip().startswith((b'stand', b'portrait'))
        seqs.append(struct.unpack_from('<II', s, 132 * i + 80) + (FINE if calm else 1.0,))
    loops = list(struct.unpack('<%dI' % (len(d.get(b'GLBS', b'')) // 4), d.get(b'GLBS', b'')))
    _nodes(ch, seqs, loops, error, step)
    modes = _blend_modes(d.get(b'MTLS', b''))
    for x in ch:
        if x[0] == b'GEOS':
            geos = geosets(x[1])
            fixed = _layered(geos)
            _round_geometry(geos, fine)
            for k, g in enumerate(geos):
                _repack(g, modes[g['mat']] if g['mat'] < len(modes) else [2], k not in fixed)
            x[1] = b''.join(_geo_bytes(g) for g in geos)
    return data[:4] + b''.join(t + struct.pack('<I', len(c)) + c for t, c in ch)
