"""Building a classic (MDX 800) model out of detailed parts of other models: loading any MDX version with its skeleton
and skin, posing it, and moving a part onto another skeleton. Used by hb_remake.py, hb_rider.py, hb_servant.py,
hb_warden.py, hb_construct.py and hb_bombard.py."""
import math
import struct

import mdxdown as M

TRACKS = {b'KGTR': 12, b'KGRT': 16, b'KGSC': 12}
ID = ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0))      # 3 x 4 matrices: rotation | offset


# --------------------------------------------------------------------------- small matrices
def mul(a, b):
    return tuple(tuple(a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] + (a[i][3] if j == 3 else 0.0)
                       for j in range(4)) for i in range(3))


def apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2] + m[0][3],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2] + m[1][3],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2] + m[2][3])


def turn(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


def about(rot, pivot, to=None):
    """rot (3 x 3 rows) about pivot, which ends up at `to`"""
    to = to or pivot
    q = [sum(rot[i][j] * pivot[j] for j in range(3)) for i in range(3)]
    return tuple(tuple(rot[i]) + (to[i] - q[i],) for i in range(3))


def quat_rot(q):
    x, y, z, w = q
    return ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)),
            (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
            (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))


def rot3(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def transpose3(a):
    return tuple(tuple(a[j][i] for j in range(3)) for i in range(3))


def unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def swing(a, b):
    """the smallest rotation that turns direction a to b"""
    a, b = unit(a), unit(b)
    v, c = cross(a, b), dot(a, b)
    if c < -0.9999:
        p = unit(cross(a, (1, 0, 0) if abs(a[0]) < 0.9 else (0, 1, 0)))
        return tuple(tuple(2 * p[i] * p[j] - (i == j) for j in range(3)) for i in range(3))
    k = 1.0 / (1.0 + c)
    x, y, z = v
    return ((c + x * x * k, x * y * k - z, x * z * k + y), (x * y * k + z, c + y * y * k, y * z * k - x),
            (x * z * k - y, y * z * k + x, c + z * z * k))


def axis_rot(axis, deg):
    x, y, z = unit(axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def frame(axis, ref):
    """rows: axis, the part of ref square to it, and their cross product"""
    x = unit(axis)
    y = unit(tuple(r - dot(ref, x) * a for r, a in zip(ref, x)))
    return (x, y, cross(x, y))


def fit_frames(src, dst):
    """rotation that takes the frame src (rows) to dst"""
    return rot3(transpose3(dst), src)


# --------------------------------------------------------------------------- loading
class Geo(object):
    """P points, N normals, UV, T triangles, W per point {bone id: share}, mat material number, tag"""

    def copy(self):
        g = Geo()
        g.__dict__.update({k: (list(v) if isinstance(v, list) else v) for k, v in self.__dict__.items()})
        return g


class Model(object):
    pass


def _nodes(ch):
    out = {}
    for tag in M.NODE_CHUNKS:
        if tag not in ch:
            continue
        b = ch[tag]
        for o in M._node_offsets(tag, b):
            inc = struct.unpack_from('<I', b, o)[0]
            name = b[o + 4:o + 84].split(b'\0')[0].decode('latin1')
            i, par, fl = struct.unpack_from('<iiI', b, o + 84)
            r, tracks = o + 96, {}
            while r < o + inc and b[r:r + 4] in TRACKS:
                t = b[r:r + 4]
                n, it, gs = struct.unpack_from('<IIi', b, r + 4)
                r += 16
                step = 4 + TRACKS[t] * (3 if it > 1 else 1)
                tracks[t] = (gs, it, [(struct.unpack_from('<i', b, r + k * step)[0],
                                       struct.unpack_from('<%df' % (TRACKS[t] // 4), b, r + k * step + 4)) for k in range(n)])
                r += n * step
            out[i] = dict(id=i, parent=par, name=name, kind=tag, tracks=tracks, flags=fl)
    return out


def load(path):
    data = open(path, 'rb').read() if isinstance(path, str) else path
    m = Model()
    m.data = data
    ch = dict(M._chunks(data))
    m.ver = struct.unpack_from('<I', ch[b'VERS'], 0)[0]
    m.nodes = _nodes(ch)
    piv = ch[b'PIVT']
    for i, n in m.nodes.items():
        n['pivot'] = struct.unpack_from('<3f', piv, 12 * i) if 12 * i + 12 <= len(piv) else (0.0, 0.0, 0.0)
    m.byname = {n['name']: n for n in m.nodes.values()}
    s = ch[b'SEQS']
    m.seqs = [(s[i:i + 80].split(b'\0')[0].decode('latin1'),) + struct.unpack_from('<II', s, i + 80) for i in range(0, len(s), 132)]
    t = ch[b'TEXS']
    m.tex = [(struct.unpack_from('<I', t, o)[0], t[o + 4:o + 264].split(b'\0')[0].decode('latin1')) for o in range(0, len(t), 268)]
    bones = [n['id'] for n in m.nodes.values() if n['kind'] == b'BONE']
    m.geos = []
    body, p = ch[b'GEOS'], 0
    parsed = M._parse_geosets(body, m.ver)
    for raw in parsed:
        gs = struct.unpack_from('<I', body, p)[0]
        lod = 0
        if m.ver > 800:
            q = p + 4
            for _, size in M.GEO_TAGS:
                q += 8 + size * struct.unpack_from('<I', body, q + 4)[0]
            lod = struct.unpack_from('<i', body, q + 12)[0]
        p += gs
        g = Geo()
        g.lod, g.mat = lod, struct.unpack_from('<I', raw['head'], 0)[0]
        n, b = raw['parts'][b'VRTX']
        g.P = [struct.unpack_from('<3f', b, 12 * i) for i in range(n)]
        b = raw['parts'][b'NRMS'][1]
        g.N = [struct.unpack_from('<3f', b, 12 * i) for i in range(n)]
        g.UV = [struct.unpack_from('<2f', raw['uv'], 16 + 8 * i) for i in range(n)]
        k, b = raw['parts'][b'PVTX']
        ix = struct.unpack('<%dH' % k, b)
        g.T = [ix[i:i + 3] for i in range(0, k, 3)]
        g.W = []
        mats = M._mats(raw)
        skin = raw['parts'].get(b'SKIN')
        if skin:
            sk = skin[1]
            for i in range(n):
                w = {}
                for j in range(4):
                    v = sk[8 * i + 4 + j]
                    if v:
                        b_ = sk[8 * i + j]
                        # SKIN names a place in the geoset's bone list
                        b_ = mats[b_] if b_ < len(mats) else b_
                        w[b_] = w.get(b_, 0.0) + v
                tot = sum(w.values()) or 1.0
                g.W.append({a: c / tot for a, c in w.items()} or {mats[0] if mats else 0: 1.0})
        else:
            sizes = struct.unpack('<%dI' % raw['parts'][b'MTGC'][0], raw['parts'][b'MTGC'][1])
            groups, o = [], 0
            for z in sizes:
                groups.append(mats[o:o + z])
                o += z
            for i in raw['parts'][b'GNDX'][1]:
                w = {}
                for b_ in groups[i]:
                    w[b_] = w.get(b_, 0.0) + 1.0 / len(groups[i])
                g.W.append(w)
        m.geos.append(g)
    return m


# --------------------------------------------------------------------------- posing
def slerp(a, b, f):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        r = tuple(x + (y - x) * f for x, y in zip(a, b))
    else:
        th = math.acos(d)
        wa, wb = math.sin((1 - f) * th) / math.sin(th), math.sin(f * th) / math.sin(th)
        r = tuple(x * wa + y * wb for x, y in zip(a, b))
    n = math.sqrt(sum(x * x for x in r)) or 1.0
    return tuple(x / n for x in r)


def value(track, t, s, e, default):
    ks = [k for k in track[2] if s <= k[0] <= e] if track[0] < 0 else track[2][:1]
    if not ks:
        return default
    if t <= ks[0][0]:
        return ks[0][1]
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f0 <= t <= f1:
            f = (t - f0) / float(f1 - f0) if f1 > f0 and track[1] else 0.0
            return slerp(v0, v1, f) if len(v0) == 4 else tuple(x + (y - x) * f for x, y in zip(v0, v1))
    return ks[-1][1]


def local(n, t, s, e):
    tr = value(n['tracks'][b'KGTR'], t, s, e, (0.0, 0.0, 0.0)) if b'KGTR' in n['tracks'] else (0.0, 0.0, 0.0)
    q = value(n['tracks'][b'KGRT'], t, s, e, (0.0, 0.0, 0.0, 1.0)) if b'KGRT' in n['tracks'] else (0.0, 0.0, 0.0, 1.0)
    sc = value(n['tracks'][b'KGSC'], t, s, e, (1.0, 1.0, 1.0)) if b'KGSC' in n['tracks'] else (1.0, 1.0, 1.0)
    r = quat_rot(q)
    r = tuple(tuple(r[i][j] * sc[j] for j in range(3)) for i in range(3))
    p = n['pivot']
    return about(r, p, tuple(p[i] + tr[i] for i in range(3)))


def pose(m, seq=None, frac=0.0, only=None):
    """{node id: world matrix} at a moment of a sequence (seq None: rest pose). only: ids that take part in the
    animation, the others keep their rest pose"""
    if seq is None:
        return {i: ID for i in m.nodes}
    s, e = [(a, b) for n, a, b in m.seqs if n.lower().startswith(seq.lower())][0]
    t = s + (e - s) * frac
    out = {}

    def world(i):
        if i not in out:
            n = m.nodes[i]
            l = local(n, t, s, e) if only is None or i in only else ID
            out[i] = mul(world(n['parent']), l) if n['parent'] in m.nodes else l
        return out[i]

    for i in m.nodes:
        world(i)
    return out


def under(m, name):
    """ids of the node `name` and everything below it"""
    top = m.byname[name]['id']
    out = {top}
    more = True
    while more:
        more = False
        for i, n in m.nodes.items():
            if i not in out and n['parent'] in out:
                out.add(i)
                more = True
    return out


def skin(g, mats):
    """g with its points and normals moved by the matrices of their bones"""
    out = g.copy()
    P, N = [], []
    for p, n, w in zip(g.P, g.N, g.W):
        x = y = z = a = b = c = 0.0
        for i, k in w.items():
            m = mats[i]
            q, r = apply(m, p), turn(m, n)
            x += q[0] * k
            y += q[1] * k
            z += q[2] * k
            a += r[0] * k
            b += r[1] * k
            c += r[2] * k
        P.append((x, y, z))
        N.append(unit((a, b, c)))
    out.P, out.N = P, N
    return out


# --------------------------------------------------------------------------- moving a part onto another skeleton
def limb(a, b, A, B, width=1.0, along=None):
    """matrix that takes the bone a-b to A-B with the smallest turn; thickness times width, length times along (None:
    so that b lands on B)"""
    d, D = tuple(y - x for x, y in zip(a, b)), tuple(y - x for x, y in zip(A, B))
    k = along or math.sqrt(dot(D, D) / dot(d, d))
    u = unit(d)
    st = tuple(tuple((width if i == j else 0.0) + (k - width) * u[i] * u[j] for j in range(3)) for i in range(3))
    return about(rot3(swing(d, D), st), a, A)


def shift(a, A, scale=1.0, rot=None):
    """matrix: a goes to A, turned by rot, times scale"""
    r = rot or ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    return about(tuple(tuple(c * scale for c in row) for row in r), a, A)


def _nearest(m, i, table):
    """the entry of table {node name: x} of node i or of the closest node above it that has one"""
    while i in m.nodes:
        n = m.nodes[i]
        if n['name'] in table:
            return table[n['name']]
        i = n['parent']
    return table.get(None)


def place(m, g, seg, bind, mats=None):
    """geoset g of model m on another skeleton. seg {source node name: matrix}: where the piece of the body under that
    node goes; bind {source node name: {new bone: share}}; mats: source pose first (see pose)"""
    out = g.copy()
    full, to = {}, {}
    for i in {i for w in g.W for i in w}:
        s = _nearest(m, i, seg)
        full[i] = mul(s, mats[i]) if mats else s
        to[i] = _nearest(m, i, bind)
    out = skin(g, full)
    out.W = []
    for w in g.W:
        q = {}
        for i, k in w.items():
            for b, s in to[i].items():
                q[b] = q.get(b, 0.0) + k * s
        out.W.append(q)
    return out


def moved(g, mat):
    out = g.copy()
    out.P = [apply(mat, p) for p in g.P]
    out.N = [unit(turn(mat, n)) for n in g.N]
    return out


def pick(g, keep):
    """the triangles of g for which keep(centre, triangle) holds"""
    out = g.copy()
    out.T = [t for t in g.T if keep(tuple(sum(g.P[i][k] for i in t) / 3 for k in range(3)), t)]
    return tidy(out)


def tidy(g):
    """g without points that no triangle uses"""
    used = {}
    T = [tuple(used.setdefault(i, len(used)) for i in t) for t in g.T]
    out = g.copy()
    src = sorted(used, key=used.get)
    out.T = T
    for k in ('P', 'N', 'UV', 'W'):
        v = getattr(g, k)
        setattr(out, k, [v[i] for i in src])
    return out


def join(*gs):
    out = gs[0].copy()
    for g in gs[1:]:
        n = len(out.P)
        out.P += g.P
        out.N += g.N
        out.UV += g.UV
        out.W += g.W
        out.T += [tuple(i + n for i in t) for t in g.T]
    return out


# --------------------------------------------------------------------------- writing a v800 model
GROUPS = 250            # vertex groups per geoset (the index is a byte)


def _shares(w, n):
    """{bone: count} of n equal slots nearest to the weights w"""
    tot = sum(w.values())
    raw = sorted(((v / tot * n, b) for b, v in w.items()), reverse=True)
    cnt = {b: int(x) for x, b in raw}
    left = n - sum(cnt.values())
    for x, b in sorted(raw, key=lambda t: (t[0] - int(t[0]), t[0]), reverse=True)[:left]:
        cnt[b] += 1
    return {b: c for b, c in cnt.items() if c}


def _best_shares(w, slots):
    """the smallest n <= slots that keeps the weights best (see mdxdown._quantize)"""
    tot = sum(w.values())
    best = None
    for n in range(1, slots + 1):
        q = _shares(w, n)
        err = sum(abs(v / tot - q.get(b, 0) / float(n)) for b, v in w.items())
        if best is None or err < best[0] - 0.01:
            best = (err, q)
    return best[1]


def shots(m, per=6):
    """poses of all sequences that show a living or falling body: [{node: world matrix}], filled as they are asked for"""
    out = []
    for n, s, e in m.seqs:
        if not n.lower().startswith('decay'):
            out += [(s + (e - s) * (k + .5) / per, s, e, {}) for k in range(per)]
    return out


def fitted(m, poses, p, w, slots):
    """{bone: count}: the equal slots that carry the point p closest to where the exact weights w carry it, in all poses.
    Rounding share by share instead makes the cloth jump where two sides of it part."""
    from operator import mul as times
    tot, bones = float(sum(w.values())), sorted(w)
    X = [[c for t, s, e, memo in poses for c in apply(world(m, i, t, s, e, memo), p)] for i in bones]
    mid = [sum(c) for c in zip(*[[w[i] / tot * v for v in x] for i, x in zip(bones, X)])]
    Y = [[a - c for a, c in zip(x, mid)] for x in X]
    n_, R = len(bones), range(len(bones))
    G = [[0.0] * n_ for _ in R]
    for a in R:
        for c in range(a, n_):
            G[a][c] = G[c][a] = sum(map(times, Y[a], Y[c]))
    best = None
    for n in range(slots, max(1, slots - 3), -1):
        c = _shares(w, n)
        c = [c.get(i, 0) for i in bones]
        h = [sum(G[a][k] * c[k] for k in R) for a in R]
        while True:
            d, a, k = min((2 * (h[k] - h[a]) + G[a][a] + G[k][k] - 2 * G[a][k], a, k) for a in R if c[a] for k in R if k != a)
            if d > -1e-6:
                break
            c[a] -= 1
            c[k] += 1
            h = [h[j] - G[j][a] + G[j][k] for j in R]
        err = sum(c[a] * h[a] for a in R) / n ** 2
        if best is None or err < best[0] * .98 - 1e-6:
            best = (err, {i: q for i, q in zip(bones, c) if q})
    return best[1]


def _split(g, slots):
    """g cut into geosets of at most GROUPS vertex groups: [(Geo, groups per point)]"""
    fit = getattr(g, 'fit', None)
    if fit:
        m, poses, done = fit
        keys = []
        for p, w in zip(g.P, g.W):
            k = (tuple(round(c, 2) for c in p), tuple(sorted((i, round(v, 3)) for i, v in w.items())), slots)
            if k not in done:
                done[k] = tuple(sorted((fitted(m, poses, p, w, slots) if len(w) > 2 and all(i in m.nodes for i in w) else _best_shares(w, slots)).items()))
            keys.append(done[k])
    else:
        keys = [tuple(sorted(_best_shares(w, slots).items())) for w in g.W]
    if len(set(keys)) <= GROUPS:
        return [(g, keys)]
    # triangles in the order of their heaviest bone, so that the cuts follow the body
    def main(t):
        tot = {}
        for i in t:
            for b, k in g.W[i].items():
                tot[b] = tot.get(b, 0.0) + k
        return max(tot, key=lambda b: (tot[b], b))
    out, cur, have = [], [], set()
    for t in sorted(g.T, key=main):
        new = {keys[i] for i in t}
        if len(have | new) > GROUPS:
            out.append(cur)
            cur, have = [], set()
        cur.append(t)
        have |= new
    out.append(cur)
    res = []
    for ts in out:
        q = g.copy()
        q.T = ts
        q.K = keys
        used = sorted({i for t in ts for i in t})
        at = {i: n for n, i in enumerate(used)}
        q.T = [tuple(at[i] for i in t) for t in ts]
        for k in ('P', 'N', 'UV', 'W'):
            v = getattr(g, k)
            setattr(q, k, [v[i] for i in used])
        res.append((q, [keys[i] for i in used]))
    return res


def material(layers, prio=0):
    """layers [(filter, shading flags, texture number[, number from Base.flow or -1[, alpha]])]"""
    b = b''.join(struct.pack('<IIIIiIf', 28, l[0], l[1], l[2], l[3] if len(l) > 3 else -1, 0, l[4] if len(l) > 4 else 1.0) for l in layers)
    return struct.pack('<IIII', 16 + 4 + len(b), prio, 0, 0)[:12] + b'LAYS' + struct.pack('<I', len(layers)) + b


def _layers_fix(b):
    """material record as the file wants it: size, priority, flags, 'LAYS', count, layers"""
    return struct.pack('<I', len(b)) + b[4:]


def track(tag, keys, interp=1, seq=-1):
    """a node track: keys [(frame, values)]"""
    b = tag + struct.pack('<IIi', len(keys), interp, seq)
    for f, v in keys:
        b += struct.pack('<i%df' % len(v), f, *v)
    return b


class Base(object):
    """an old v800 model that keeps its nodes, sequences, cameras and events and gets new geometry"""

    def __init__(self, data):
        self.data = data
        self.m = load(data)
        self.ch = dict(M._chunks(data))
        self.order = [t for t, _ in M._chunks(data)]
        self.pivot = {i: tuple(n['pivot']) for i, n in self.m.nodes.items()}
        self.new = []                   # new bones: [name, parent, pivot, tracks bytes]
        self.tex = list(self.m.tex)     # [(replaceable id, path)]
        self.wrap = {i: struct.unpack_from('<I', self.ch[b'TEXS'], 268 * i + 264)[0] for i in range(len(self.tex))}    # 1: repeats sideways, 2: up and down
        self.mats = []
        o, b = 0, self.ch[b'MTLS']
        while o < len(b):
            n = struct.unpack_from('<I', b, o)[0]
            self.mats.append(b[o:o + n])
            o += n
        self.parts = []                 # [Geo with .mat, .geoa (old geoset whose visibility it copies, or None)]
        self.keep = []                  # old geosets that stay as they are
        self.adopted = {}               # {old bone id: new parent}
        self.loops = list(struct.unpack('<%dI' % (len(self.ch.get(b'GLBS', b'')) // 4), self.ch.get(b'GLBS', b'')))     # global sequences
        self.anims, o, b = [], 0, self.ch.get(b'TXAN', b'')                                                            # moving textures
        while o < len(b):
            n = struct.unpack_from('<I', b, o)[0]
            self.anims.append(b[o:o + n])
            o += n
        self.nb = sum(1 for n in self.m.nodes.values() if n['kind'] == b'BONE')
        assert all((i < self.nb) == (n['kind'] == b'BONE') for i, n in self.m.nodes.items()), 'bones must come first'

    def node(self, name):
        return self.m.byname[name]['id']

    def texture(self, path, rid=0, wrap=0):
        """number of a texture; wrap: 1 it repeats sideways, 2 up and down, 3 both (the game stretches its edge otherwise)"""
        if (rid, path) not in self.tex:
            self.tex.append((rid, path))
        i = self.tex.index((rid, path))
        self.wrap[i] = self.wrap.get(i, 0) | wrap
        return i

    def material(self, *layers):
        """layers: (filter, flags, texture number); returns the material number"""
        self.mats.append(_layers_fix(material(layers)))
        return len(self.mats) - 1

    def flow(self, du, dv, ms):
        """a texture that moves by (du, dv) of its size in ms milliseconds, over and over; returns its number for a layer"""
        if ms not in self.loops:
            self.loops.append(ms)
        t = track(b'KTAT', [(0, (0.0, 0.0, 0.0)), (ms, (float(du), float(dv), 0.0))], 1, self.loops.index(ms))
        e = struct.pack('<I', 4 + len(t)) + t
        if e not in self.anims:
            self.anims.append(e)
        return self.anims.index(e)

    def bone(self, name, parent, pivot, *tracks):
        """a new bone; returns a number for weights and parents (negative until written)"""
        self.new.append([name, parent, pivot, b''.join(tracks)])
        return -len(self.new) - 1

    def tracks(self, name):
        """the animation of an old node as raw bytes, for a new bone that moves the same way"""
        n = self.m.byname[name]
        b = self.ch[n['kind']]
        for o in M._node_offsets(n['kind'], b):
            if struct.unpack_from('<i', b, o + 84)[0] == n['id']:
                r, end = o + 96, o + struct.unpack_from('<I', b, o)[0]
                while r < end and b[r:r + 4] in TRACKS:
                    cnt, it = struct.unpack_from('<II', b, r + 4)
                    r += 16 + cnt * (4 + TRACKS[b[r:r + 4]] * (3 if it > 1 else 1))
                return b[o + 96:r]

    def adopt(self, name, parent):
        """hangs the old bone `name` (and all below it) under another node"""
        assert self.m.byname[name]['kind'] == b'BONE'
        self.adopted[self.node(name)] = parent

    def rekey(self, name, tag, change):
        """changes keys of an old bone: change(frame, values, get) -> new values or None; values: the key's numbers with
        its tangents behind them, get(frame): those of another key"""
        n = self.m.byname[name]
        gs, it, _ = n['tracks'][tag]
        b = bytearray(self.ch[b'BONE'])
        for o in M._node_offsets(b'BONE', bytes(b)):
            if struct.unpack_from('<i', b, o + 84)[0] != n['id']:
                continue
            r, end = o + 96, o + struct.unpack_from('<I', b, o)[0]
            while r < end:
                t = bytes(b[r:r + 4])
                cnt = struct.unpack_from('<I', b, r + 4)[0]
                k = TRACKS[t] // 4 * (3 if struct.unpack_from('<I', b, r + 8)[0] > 1 else 1)
                if t == tag:
                    fmt = '<i%df' % k
                    keys = {q[0]: q[1:] for q in (struct.unpack_from(fmt, b, r + 16 + i * (4 + 4 * k)) for i in range(cnt))}
                    for i in range(cnt):
                        f = struct.unpack_from('<i', b, r + 16 + i * (4 + 4 * k))[0]
                        v = change(f, keys[f], keys.get)
                        if v is not None:
                            struct.pack_into(fmt, b, r + 16 + i * (4 + 4 * k), f, *v)
                    n['tracks'][tag] = (gs, it, [(q[0], q[1:1 + TRACKS[t] // 4]) for q in (struct.unpack_from(fmt, b, r + 16 + i * (4 + 4 * k)) for i in range(cnt))])
                r += 16 + cnt * (4 + 4 * k)
        self.ch[b'BONE'] = bytes(b)

    def event(self, old, new, frames):
        """gives the old event object `old` a new name (SNDxMSMH plays the sound MSMH of UI\\SoundInfo\\AnimLookups.slk)
        and new moments"""
        o, b, out, hits = 0, self.ch[b'EVTS'], b'', 0
        while o < len(b):
            n = struct.unpack_from('<I', b, o)[0]
            assert b[o + n:o + n + 4] == b'KEVT'
            z = 12 + 4 * struct.unpack_from('<I', b, o + n + 4)[0]
            node, keys = b[o:o + n], b[o + n:o + n + z]
            if node[4:84].split(b'\0')[0] == old.encode('latin1'):
                node = node[:4] + new.encode('latin1').ljust(80, b'\0') + node[84:]
                keys = b'KEVT' + struct.pack('<Ii', len(frames), -1) + struct.pack('<%dI' % len(frames), *sorted(frames))
                hits += 1
            out += node + keys
            o += n + z
        assert hits == 1, (old, hits)
        self.ch[b'EVTS'] = out

    def add(self, g, mat, geoa=None):
        g = g.copy()
        g.mat, g.geoa = mat, geoa
        self.parts.append(g)

    def write(self, slots=8, info=None):
        nb = self.nb
        num = lambda i: nb - i - 2 if i < -1 else i             # new bones follow the old ones
        cut = []
        posed = times = None
        for g in self.parts:
            q = g.copy()
            q.W = [{num(b): k for b, k in w.items() if k > 0.004} for w in g.W]
            fit = getattr(g, 'fit', False)
            if fit:
                if posed is None:                               # the old skeleton with its joints where they are now
                    posed = Model()
                    posed.__dict__.update(self.m.__dict__)
                    posed.nodes = {i: dict(n, pivot=self.pivot[i]) for i, n in self.m.nodes.items()}
                    times = shots(posed)
                q.fit = (posed, times, {})
            for s in range(slots, 0, -1):
                r = _split(q, s)
                if len(r) <= 1 + len(g.T) // (400 if fit else 1500):
                    break
            cut += [(a, k, g, s) for a, k in r]
        need = {}
        for _, keys, _, _ in cut:
            for k in set(keys):
                for b, c in k:
                    need[b] = max(need.get(b, 1), c)
        nn = nb + len(self.new)
        clone, clones = {}, []
        for b in sorted(need):
            for j in range(1, need[b]):
                clone[(b, j)] = nn + len(clones)
                clones.append(b)
        grow = len(self.new) + len(clones)
        # nodes
        ch = dict(self.ch)
        for tag in M.NODE_CHUNKS:
            if tag in ch:
                ch[tag] = M._shift_nodes(tag, ch[tag], nb, grow)
        b = bytearray(ch[b'BONE'])
        offs = M._node_offsets(b'BONE', bytes(b))
        for o in offs:                                          # no bone belongs to one geoset any more
            inc = struct.unpack_from('<I', b, o)[0]
            struct.pack_into('<ii', b, o + inc, -1, -1)
        b = bytes(b)
        up = lambda p: p + grow if p >= nb else p
        names = {i: self.m.nodes[i]['name'] for i in range(nb)}
        for k, (name, parent, piv, tr) in enumerate(self.new):
            names[nb + k] = name
            nm = name.encode('latin1')[:79]
            p = num(parent) if parent < -1 else up(parent)
            b += struct.pack('<I', 96 + len(tr)) + nm.ljust(80, b'\0') + struct.pack('<iiI', nb + k, p, 0x100) + tr + struct.pack('<ii', -1, -1)
        for k, parent in enumerate(clones):
            nm = ('%s_w%d' % (names[parent][:60], k)).encode('latin1')
            b += struct.pack('<I', 96) + nm.ljust(80, b'\0') + struct.pack('<iiI', nn + k, parent, 0x100) + struct.pack('<ii', -1, -1)
        if self.adopted:
            b = bytearray(b)
            for o in M._node_offsets(b'BONE', bytes(b)):
                i = struct.unpack_from('<i', b, o + 84)[0]
                if i in self.adopted:
                    p = self.adopted[i]
                    struct.pack_into('<i', b, o + 88, num(p) if p < -1 else up(p))
            b = bytes(b)
        ch[b'BONE'] = b
        piv = [self.pivot[i] for i in range(nb)] + [p for _, _, p, _ in self.new]
        piv += [piv[c] for c in clones] + [self.pivot[i] for i in range(nb, len(self.pivot))]
        ch[b'PIVT'] = b''.join(struct.pack('<3f', *p) for p in piv)
        # geometry
        old = M._parse_geosets(self.ch[b'GEOS'], 800)
        geoa, o, a = {}, 0, self.ch.get(b'GEOA', b'')
        while o < len(a):
            n = struct.unpack_from('<I', a, o)[0]
            geoa[struct.unpack_from('<i', a, o + 24)[0]] = a[o:o + n]
            o += n
        nseq = len(self.m.seqs)
        body, vis, count = b'', b'', 0
        for gi in self.keep:
            body += M._build_geoset(old[gi], None)
            if gi in geoa:
                vis += geoa[gi][:24] + struct.pack('<i', count) + geoa[gi][28:]
            count += 1
        for g, keys, src, s in cut:
            assert len(g.P) < 65536
            groups, index, gndx = [], {}, []
            for q in keys:
                if q not in index:
                    index[q] = len(groups)
                    groups.append(tuple(sorted(n for b_, c in q for n in [b_] + [clone[(b_, j)] for j in range(1, c)])))
                gndx.append(index[q])
            assert len(groups) <= 255
            parts = {b'VRTX': (len(g.P), struct.pack('<%df' % (3 * len(g.P)), *[c for p in g.P for c in p])),
                     b'NRMS': (len(g.N), struct.pack('<%df' % (3 * len(g.N)), *[c for p in g.N for c in p])),
                     b'PTYP': (1, struct.pack('<I', 4)), b'PCNT': (1, struct.pack('<I', 3 * len(g.T))),
                     b'PVTX': (3 * len(g.T), struct.pack('<%dH' % (3 * len(g.T)), *[i for t in g.T for i in t]))}
            uv = b'UVAS' + struct.pack('<I', 1) + b'UVBS' + struct.pack('<I', len(g.UV)) + struct.pack('<%df' % (2 * len(g.UV)), *[c for p in g.UV for c in p])
            lo = [min(p[k] for p in g.P) for k in range(3)]
            hi = [max(p[k] for p in g.P) for k in range(3)]
            rad = max(math.sqrt(dot(p, p)) for p in g.P)
            e = struct.pack('<7f', rad, *(lo + hi))
            body += M._build_geoset(dict(parts=parts, head=struct.pack('<III', src.mat, 0, 0), uv=uv,
                                         ext=e + struct.pack('<I', nseq) + e * nseq), (groups, gndx))
            if src.geoa is not None and src.geoa in geoa:
                vis += geoa[src.geoa][:24] + struct.pack('<i', count) + geoa[src.geoa][28:]
            if info is not None:
                info.append((count, getattr(src, 'tag', ''), len(g.P), len(g.T), len(groups), s))
            count += 1
        ch[b'GEOS'], ch[b'GEOA'] = body, vis
        ch[b'TEXS'] = b''.join(struct.pack('<I', r) + p.encode('latin1').ljust(260, b'\0') + struct.pack('<I', self.wrap.get(i, 0)) for i, (r, p) in enumerate(self.tex))
        ch[b'MTLS'] = b''.join(self.mats)
        order = self.order if b'GEOA' in self.order else [t for x in self.order for t in ((x, b'GEOA') if x == b'GEOS' else (x,))]
        if self.loops:
            ch[b'GLBS'] = struct.pack('<%dI' % len(self.loops), *self.loops)
            if b'GLBS' not in order:
                order = [t for x in order for t in ((x, b'GLBS') if x == b'SEQS' else (x,))]
        if self.anims:
            ch[b'TXAN'] = b''.join(self.anims)
            if b'TXAN' not in order:
                order = [t for x in order for t in ((b'TXAN', x) if x == b'GEOS' else (x,))]
        return extents(b'MDLX' + b''.join(M._chunk(t, ch[t]) for t in order if not (t == b'GEOA' and not vis)))


def extents(data, shots=6, share=260):
    """real extents: how far the model reaches in every sequence (some points of every geoset at some moments of it),
    never less than before; the game culls and picks units by them"""
    m = load(data)
    ch = dict(M._chunks(data))
    seqs = bytearray(ch[b'SEQS'])
    pts = []
    dirs = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]
    vis = {}
    a, o = ch.get(b'GEOA', b''), 0
    while o < len(a):
        n = struct.unpack_from('<I', a, o)[0]
        tr = a[o + 28:o + n]
        if tr[:4] == b'KGAO':
            c, it, gs = struct.unpack_from('<IIi', tr, 4)
            st = 8 if it < 2 else 16
            vis[struct.unpack_from('<i', a, o + 24)[0]] = [struct.unpack_from('<if', tr, 16 + st * k) for k in range(c)]
        o += n
    for gi, g in enumerate(m.geos):
        take = set(range(0, len(g.P), max(1, len(g.P) // share)))
        for d in dirs:
            take.add(max(range(len(g.P)), key=lambda i: dot(g.P[i], d)))
        pts.append([(g.P[i], g.W[i]) for i in take])
    ok = lambda v: all(abs(c) < 5000 for c in v)
    total = [1e9] * 3 + [-1e9] * 3
    per = []
    for k, (name, s, e) in enumerate(m.seqs):
        lo, hi = [1e9] * 3, [-1e9] * 3
        for j in range(shots):
            t = s + (e - s) * j / float(shots - 1)
            memo = {}
            for gi, ps in enumerate(pts):
                al = 1.0
                for f, v in vis.get(gi, ()):
                    if s <= f <= t:
                        al = v
                if al < .05:
                    continue
                for p, w in ps:
                    q = [0.0, 0.0, 0.0]
                    for b, x in w.items():
                        r = apply(world(m, b, t, s, e, memo), p)
                        q = [c + x * d for c, d in zip(q, r)]
                    lo, hi = [min(c, d) for c, d in zip(lo, q)], [max(c, d) for c, d in zip(hi, q)]
        old = struct.unpack_from('<7f', seqs, 132 * k + 104)
        if ok(old) and old[4] > old[1]:
            lo, hi = [min(c, d) for c, d in zip(lo, old[1:4])], [max(c, d) for c, d in zip(hi, old[4:7])]
        if lo[0] > hi[0]:
            lo, hi = [-40.0, -40.0, 0.0], [40.0, 40.0, 100.0]
        lo, hi = [c - 1.0 for c in lo], [c + 1.0 for c in hi]
        rad = max(math.sqrt(sum(max(abs(c), abs(d)) ** 2 for c, d in zip(lo, hi))) * .75, old[0] if ok(old) else 0)
        struct.pack_into('<7f', seqs, 132 * k + 104, rad, *(lo + hi))
        per.append(struct.pack('<7f', rad, *(lo + hi)))
        if not name.lower().startswith(('death', 'decay')):
            total = [min(c, d) for c, d in zip(total[:3], lo)] + [max(c, d) for c, d in zip(total[3:], hi)]
    mo = bytearray(ch[b'MODL'])
    struct.pack_into('<7f', mo, 340, math.sqrt(sum(max(abs(c), abs(d)) ** 2 for c, d in zip(total[:3], total[3:]))) * .75, *total)
    body = b''
    for q in M._parse_geosets(ch[b'GEOS'], 800):
        q['ext'] = q['ext'][:28] + struct.pack('<I', len(per)) + b''.join(per)
        body += M._build_geoset(q, None)
    new = {b'SEQS': bytes(seqs), b'MODL': bytes(mo), b'GEOS': body}
    return b'MDLX' + b''.join(M._chunk(t, new.get(t, b)) for t, b in M._chunks(data))


def pieces(g, tol=0.01):
    """the triangles of g in pieces that touch each other: [[triangle number]], biggest first"""
    parent = list(range(len(g.T)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    at = {}
    for ti, t in enumerate(g.T):
        for i in t:
            k = tuple(round(c / tol) for c in g.P[i])
            if k in at:
                a, b = find(at[k]), find(ti)
                if a != b:
                    parent[b] = a
            else:
                at[k] = ti
    out = {}
    for ti in range(len(g.T)):
        out.setdefault(find(ti), []).append(ti)
    return sorted(out.values(), key=len, reverse=True)


def quat_of(m):
    """quaternion (x, y, z, w) of the rotation in the first three columns of m"""
    a = [unit(tuple(m[i][j] for i in range(3))) for j in range(3)]          # columns without their scale
    r = lambda i, j: a[j][i]
    t = r(0, 0) + r(1, 1) + r(2, 2)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = ((r(2, 1) - r(1, 2)) / s, (r(0, 2) - r(2, 0)) / s, (r(1, 0) - r(0, 1)) / s, s / 4)
    else:
        i = max(range(3), key=lambda k: r(k, k))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1.0 + r(i, i) - r(j, j) - r(k, k))) * 2
        q = [0.0] * 4
        q[i], q[j], q[k], q[3] = s / 4, (r(j, i) + r(i, j)) / s, (r(k, i) + r(i, k)) / s, (r(k, j) - r(j, k)) / s
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def world(m, i, t, s, e, memo=None):
    """world matrix of node i at the time t of the sequence s..e"""
    memo = {} if memo is None else memo
    if i not in memo:
        n = m.nodes[i]
        l = local(n, t, s, e)
        memo[i] = mul(world(m, n['parent'], t, s, e, memo), l) if n['parent'] in m.nodes else l
    return memo[i]


def follow(m, top, limb_, share, step=110):
    """rotation track of a bone under the node `top` that takes part in a share of the turn of the node `limb_`"""
    keys = []
    for _, s, e in sorted(m.seqs, key=lambda q: q[1]):
        n = max(1, min(60, int(round((e - s) / float(step)))))
        last = None
        for k in range(n + 1):
            t = s + (e - s) * k / float(n)
            memo = {}
            a, b = world(m, top, t, s, e, memo), world(m, limb_, t, s, e, memo)
            r = rot3(transpose3([[c for c in unit3(a)[i]] for i in range(3)]), unit3(b))
            q = quat_of([list(x) + [0] for x in r])
            if q[3] < 0:
                q = tuple(-c for c in q)
            q = slerp((0.0, 0.0, 0.0, 1.0), q, share)
            if last and dot4(last, q) < 0:
                q = tuple(-c for c in q)
            last = q
            keys.append((int(round(t)), q))
    return track(b'KGRT', thin(keys, [int(s) for _, s, _ in m.seqs] + [int(e) for _, _, e in m.seqs]))


def dot4(a, b):
    return sum(x * y for x, y in zip(a, b))


def unit3(m):
    """rotation part of m without scale, as rows"""
    c = [unit(tuple(m[i][j] for i in range(3))) for j in range(3)]
    return [tuple(c[j][i] for j in range(3)) for i in range(3)]


def thin(keys, fixed, tol=0.0008):
    """keys without those that lie on the line between their neighbours"""
    fixed = set(fixed)
    out = [keys[0]]
    for a, b in zip(keys[1:], keys[2:] + [None]):
        if b is not None and a[0] not in fixed:
            f = (a[0] - out[-1][0]) / float(max(1, b[0] - out[-1][0]))
            if max(abs(x + (z - x) * f - y) for x, y, z in zip(out[-1][1], a[1], b[1])) < tol:
                continue
        if a[0] > out[-1][0]:
            out.append(a)
    return out


def turned(axis, deg):
    """quaternion of a turn"""
    a = unit(axis)
    s, c = math.sin(math.radians(deg) / 2), math.cos(math.radians(deg) / 2)
    return (a[0] * s, a[1] * s, a[2] * s, c)
