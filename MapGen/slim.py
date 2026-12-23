"""Make the imported assets of a map smaller (build step, the files on disk are never touched).

Measured on Great River (2026-11-24): 55 MB stored = textures 28.5 MB + models 25.8 MB + everything else 1 MB.  The MPQ
is already zlib 9; bzip2 packs these files worse, larger sectors hit a Storm bug (sector size must stay 4096) and the
game archives use no single-unit files, so the archive format is left alone.  Instead:

Textures  the largest mipmap levels are dropped: a BLP that is bigger than its cap becomes its own next mipmap level -
          the stored smaller levels are reused byte for byte (no re-encoding, no extra JPEG loss).  Caps: TEX_CAP for the
          textures of heroes and of units that are large on screen (model height x scale >= BIG_UNIT), TEX_CAP_SMALL for
          the rest (summons, effects).  Textures without mipmaps and icons are kept.
Models    sequences never played in a game are removed with their bone keys (DROP_SEQS: cinematics, and in 'max'
          the portrait talk animations - the portrait then shows the stand animations; *_Portrait models keep theirs);
          bone / helper animation keys that the neighbouring keys already give (linear tracks, Douglas-Peucker inside
          every sequence, sequence ends always kept, error <= KEY_TOL_T units / KEY_TOL_R radians / KEY_TOL_S at every
          removed key) are removed - 64% of the model bytes were bone keys, mostly one per frame; vertices that are
          exact duplicates (position, normal, bone group, uv) are merged.
Results are cached in _cache/slim (key = content hash + settings), so only the first build pays for them.
"""
import hashlib
import math
import os
import struct

# PRESET 'max' (the user's choice, 2026-11-24: "as small as possible") or 'balanced' (hero / giant textures at 512,
# tighter animation tolerance, cinematic sequences only) - measured on Great River: imports 54.4 MB stored ->
# ~23 MB ('max') or ~33 MB ('balanced')
PRESET = 'max'
PRESETS = {
    #            hero/giant tex, other tex, key tol: units, radians, scale, sequences dropped
    'max':      (256, 256, 0.5, 0.0175, 0.01, ('cinematic', 'portrait')),
    'balanced': (512, 256, 0.25, 0.0087, 0.005, ('cinematic',)),
}
TEX_CAP, TEX_CAP_SMALL, KEY_TOL_T, KEY_TOL_R, KEY_TOL_S, DROP_SEQS = PRESETS[PRESET]
BIG_UNIT = 250.0
VERSION = 2
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_cache', 'slim')
B1 = chr(92)


def _chunks(b):
    pos = 4
    while pos + 8 <= len(b):
        size = struct.unpack_from('<I', b, pos + 4)[0]
        yield bytes(b[pos:pos + 4]), pos + 8, size
        pos += 8 + size


# ------------------------------------------------------------------------------------------------------ textures
def _patch_sof(head, w, h):
    """the frame size of a shared JPEG header (SOF0 / SOF2) set to w x h"""
    b = bytearray(head)
    i = 0
    while i + 9 < len(b):
        if b[i] == 0xFF and b[i + 1] in (0xC0, 0xC1, 0xC2):
            struct.pack_into('>HH', b, i + 5, h, w)
            return bytes(b)
        if b[i] == 0xFF and b[i + 1] not in (0x00, 0xFF, 0xD8) and not 0xD0 <= b[i + 1] <= 0xD7:
            i += 2 + ((b[i + 2] << 8) | b[i + 3])
            continue
        i += 1
    return bytes(b)


def cap_blp(data, cap):
    """BLP1 bigger than cap -> its first mipmap level that fits (stored levels reused); else unchanged"""
    if data[:4] != b'BLP1' or len(data) < 156:
        return data
    comp, abits, w, h, pt, sub = struct.unpack_from('<6I', data, 4)
    offs = list(struct.unpack_from('<16I', data, 28))
    sizes = list(struct.unpack_from('<16I', data, 92))
    k = 0
    while max(w >> k, h >> k) > cap and k < 15 and offs[k + 1] and sizes[k + 1]:
        k += 1
    if k == 0:
        return data
    n = sum(1 for o in offs if o)
    if comp == 0:
        hs = struct.unpack_from('<I', data, 156)[0]
        head = _patch_sof(data[160:160 + hs], max(1, w >> k), max(1, h >> k))
        pre = struct.pack('<I', len(head)) + head
    else:
        pre = data[156:156 + 1024]
    pos = 156 + len(pre)
    body, no, ns = [], [], []
    for lv in range(k, n):
        piece = data[offs[lv]:offs[lv] + sizes[lv]]
        no.append(pos)
        ns.append(len(piece))
        body.append(piece)
        pos += len(piece)
    no += [0] * (16 - len(no))
    ns += [0] * (16 - len(ns))
    return (b'BLP1' + struct.pack('<6I', comp, abits, max(1, w >> k), max(1, h >> k), pt, sub)
            + struct.pack('<16I', *no) + struct.pack('<16I', *ns) + pre + b''.join(body))


# ------------------------------------------------------------------------------------------------------ keys
def _slerp(a, b, f):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b = [-x for x in b]
        d = -d
    if d > 0.9995:
        r = [x + (y - x) * f for x, y in zip(a, b)]
    else:
        th = math.acos(min(1.0, d))
        s = math.sin(th)
        ka, kb = math.sin((1 - f) * th) / s, math.sin(f * th) / s
        r = [ka * x + kb * y for x, y in zip(a, b)]
    n = math.sqrt(sum(x * x for x in r)) or 1.0
    return [x / n for x in r]


def _err(tag, a, b, f, v):
    """distance between the original key value v and the interpolation of a -> b at f"""
    if tag == b'KGRT':
        q = _slerp(a, b, f)
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        d = abs(sum(x * y for x, y in zip(q, v))) / n
        return 2.0 * math.acos(min(1.0, d))
    return math.sqrt(sum((x + (y - x) * f - z) ** 2 for x, y, z in zip(a, b, v)))


def _keep_linear(tag, keys, idx, tol, keep):
    """Douglas-Peucker on keys[idx[0]..idx[-1]] (times, values); marks the keys to keep"""
    stack = [(0, len(idx) - 1)]
    while stack:
        lo, hi = stack.pop()
        keep[idx[lo]] = keep[idx[hi]] = True
        if hi - lo < 2:
            continue
        t0, a = keys[idx[lo]]
        t1, b = keys[idx[hi]]
        worst, at = -1.0, None
        for j in range(lo + 1, hi):
            t, v = keys[idx[j]]
            f = (t - t0) / float(t1 - t0) if t1 != t0 else 0.0
            e = _err(tag, a, b, f, v)
            if e > worst:
                worst, at = e, j
        if worst > tol:
            stack += [(lo, at), (at, hi)]


def _reduce_track(tag, raw, intervals, gls, dropped=()):
    """one KGTR / KGRT / KGSC track -> (bytes or b'' when no key is left, keys before, keys after).
    intervals: the sequences kept; keys that only fall in dropped sequences go; keys outside every sequence stay."""
    cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
    vs = 4 if tag == b'KGRT' else 3
    rec = 4 + 4 * vs * (1 if it < 2 else 3)
    if cnt == 0:
        return raw, 0, 0
    keys = [(struct.unpack_from('<i', raw, 16 + i * rec)[0], struct.unpack_from('<%df' % vs, raw, 20 + i * rec))
            for i in range(cnt)]
    glob = 0 <= gs < len(gls)
    spans = [(0, gls[gs])] if glob else intervals
    keep = [False] * cnt
    inside = [False] * cnt
    dead = [False] * cnt
    if not glob:
        for s, e in dropped:
            for i in range(cnt):
                if s <= keys[i][0] <= e:
                    dead[i] = True
    tol = KEY_TOL_R if tag == b'KGRT' else (KEY_TOL_S if tag == b'KGSC' else KEY_TOL_T)
    for s, e in spans:
        idx = [i for i in range(cnt) if s <= keys[i][0] <= e]
        if not idx:
            continue
        for i in idx:
            inside[i] = True
        if it == 1:
            _keep_linear(tag, keys, idx, tol, keep)
        elif it == 0:                               # no interpolation: a key equal to the one before it changes nothing
            keep[idx[0]] = keep[idx[-1]] = True
            for a, b in zip(idx, idx[1:]):
                if keys[b][1] != keys[a][1]:
                    keep[b] = True
        else:                                       # Hermite / Bezier: kept as they are
            for i in idx:
                keep[i] = True
    kept = [i for i in range(cnt) if keep[i] or not (inside[i] or dead[i])]
    if len(kept) == cnt:
        return raw, cnt, cnt
    if not kept:
        return b'', cnt, 0
    out = raw[:4] + struct.pack('<IIi', len(kept), it, gs) + b''.join(raw[16 + i * rec:16 + (i + 1) * rec] for i in kept)
    return out, cnt, len(kept)


def _reduce_nodes(tag, body, intervals, gls, dropped=()):
    out = b''
    before = after = 0
    p = 0
    while p < len(body):
        inc = struct.unpack_from('<I', body, p)[0]
        head = body[p + 4:p + 96]
        t = p + 96
        tracks = b''
        while t < p + inc:
            tg = body[t:t + 4]
            if tg not in (b'KGTR', b'KGRT', b'KGSC'):
                raise ValueError('unexpected node track %r' % tg)
            cnt, it = struct.unpack_from('<II', body, t + 4)
            vs = 4 if tg == b'KGRT' else 3
            ln = 16 + cnt * (4 + 4 * vs * (1 if it < 2 else 3))
            r, a, b = _reduce_track(tg, body[t:t + ln], intervals, gls, dropped)
            tracks += r
            before += a
            after += b
            t += ln
        if t != p + inc:
            raise ValueError('node size mismatch')
        node = struct.pack('<I', 96 + len(tracks)) + head + tracks
        tail = body[p + inc:p + inc + 8] if tag == b'BONE' else b''
        out += node + tail
        p += inc + len(tail)
    return out, before, after


# ------------------------------------------------------------------------------------------------------ geosets
GEO_TAGS = ((b'VRTX', 12), (b'NRMS', 12), (b'PTYP', 4), (b'PCNT', 4), (b'PVTX', 2), (b'GNDX', 1), (b'MTGC', 4),
            (b'MATS', 4))


def _weld(body):
    """MDX 800 geosets with exact duplicate vertices merged -> (bytes, vertices before, after)"""
    out = b''
    nb = na = 0
    p = 0
    while p < len(body):
        gs = struct.unpack_from('<I', body, p)[0]
        q = p + 4
        parts = {}
        for tag, size in GEO_TAGS:
            if body[q:q + 4] != tag:
                raise ValueError('geoset layout')
            n = struct.unpack_from('<I', body, q + 4)[0]
            parts[tag] = (n, body[q + 8:q + 8 + n * size])
            q += 8 + n * size
        head = body[q:q + 12]
        q += 12
        ne = struct.unpack_from('<I', body, q + 28)[0]
        ext = body[q:q + 32 + 28 * ne]
        q += 32 + 28 * ne
        if body[q:q + 4] != b'UVAS':
            raise ValueError('geoset layout')
        nuv = struct.unpack_from('<I', body, q + 4)[0]
        q += 8
        uvs = []
        for _ in range(nuv):
            if body[q:q + 4] != b'UVBS':
                raise ValueError('geoset layout')
            c = struct.unpack_from('<I', body, q + 4)[0]
            uvs.append(body[q + 8:q + 8 + 8 * c])
            q += 8 + 8 * c
        if q != p + gs:
            raise ValueError('geoset size')
        nv, vrtx = parts[b'VRTX']
        nrms, gndx = parts[b'NRMS'][1], parts[b'GNDX'][1]
        ok = parts[b'NRMS'][0] == nv and parts[b'GNDX'][0] == nv and all(len(u) == 8 * nv for u in uvs)
        if ok:
            index, remap, order = {}, [], []
            for v in range(nv):
                key = (vrtx[12 * v:12 * v + 12], nrms[12 * v:12 * v + 12], gndx[v:v + 1]) + tuple(u[8 * v:8 * v + 8] for u in uvs)
                if key not in index:
                    index[key] = len(order)
                    order.append(v)
                remap.append(index[key])
            if len(order) < nv:
                pv = struct.unpack('<%dH' % parts[b'PVTX'][0], parts[b'PVTX'][1])
                parts[b'PVTX'] = (len(pv), struct.pack('<%dH' % len(pv), *[remap[i] for i in pv]))
                parts[b'VRTX'] = (len(order), b''.join(vrtx[12 * v:12 * v + 12] for v in order))
                parts[b'NRMS'] = (len(order), b''.join(nrms[12 * v:12 * v + 12] for v in order))
                parts[b'GNDX'] = (len(order), bytes(gndx[v] for v in order))
                uvs = [b''.join(u[8 * v:8 * v + 8] for v in order) for u in uvs]
        nb += nv
        na += parts[b'VRTX'][0]
        g = b''.join(tag + struct.pack('<I', parts[tag][0]) + parts[tag][1] for tag, _ in GEO_TAGS)
        g += head + ext + b'UVAS' + struct.pack('<I', len(uvs))
        g += b''.join(b'UVBS' + struct.pack('<I', len(u) // 8) + u for u in uvs)
        out += struct.pack('<I', 4 + len(g)) + g
        p += gs
    return out, nb, na


def slim_mdx(data, portrait_file=False):
    """MDX 800 with the sequences of DROP_SEQS removed (never played in a game: cinematics; portraits fall back to the
    stand animations - kept in a *_Portrait model and in a model that would have no stand left), redundant bone /
    helper keys removed and duplicate vertices merged.  Anything that is not MDX 800 comes back unchanged."""
    if data[:4] != b'MDLX':
        return data, {}
    ch = list(_chunks(data))
    ver = next((struct.unpack_from('<I', data, b)[0] for t, b, s in ch if t == b'VERS'), None)
    if ver != 800:
        return data, {}
    seqs, gls = [], []
    for t, b, s in ch:
        if t == b'SEQS':
            seqs = [(data[b + i * 132:b + i * 132 + 80].split(bytes(1))[0].decode('latin1').lower(),
                     data[b + i * 132:b + (i + 1) * 132]) for i in range(s // 132)]
        elif t == b'GLBS':
            gls = list(struct.unpack_from('<%dI' % (s // 4), data, b))
    drop = [] if portrait_file else [w for w in DROP_SEQS]
    gone = [r for n, r in seqs if any(n.startswith(w) for w in drop)]
    left = [r for n, r in seqs if not any(n.startswith(w) for w in drop)]
    if not any(r[:80].split(bytes(1))[0].decode('latin1').lower().startswith('stand') for r in left):
        gone, left = [], [r for n, r in seqs]
    intervals = [struct.unpack_from('<II', r, 80) for r in left]
    dropped = [struct.unpack_from('<II', r, 80) for r in gone]
    out = data[:4]
    st = {'keys': [0, 0], 'verts': [0, 0], 'seqs': [len(seqs), len(left)]}
    for t, b, s in ch:
        body = data[b:b + s]
        if t == b'SEQS':
            body = b''.join(left)
        elif t in (b'BONE', b'HELP'):
            body, k0, k1 = _reduce_nodes(t, body, intervals, gls, dropped)
            st['keys'][0] += k0
            st['keys'][1] += k1
        elif t == b'GEOS':
            body, v0, v1 = _weld(body)
            st['verts'][0] += v0
            st['verts'][1] += v1
        out += t + struct.pack('<I', len(body)) + body
    return out, st


def trim_keys(data):
    """an MDX 800 without the keys no sequence plays (between the sequences; only of tracks with keys in every sequence,
    so that nothing falls back on them) and with fewer keys for its collision shapes, which only catch mouse clicks.
    The Highborne Faerie Dragon came with 135,000 such keys of 213,000."""
    if data[:4] != b'MDLX':
        return data
    ch = [(t, data[b:b + s]) for t, b, s in _chunks(data)]
    d = dict(ch)
    if struct.unpack_from('<I', d.get(b'VERS', bytes(4)), 0)[0] != 800 or b'SEQS' not in d:
        return data
    seqs = sorted(struct.unpack_from('<II', d[b'SEQS'], 132 * i + 80) for i in range(len(d[b'SEQS']) // 132))
    gls = list(struct.unpack('<%dI' % (len(d.get(b'GLBS', b'')) // 4), d.get(b'GLBS', b'')))

    def track(tag, raw, loose):
        cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
        if 0 <= gs < len(gls) or cnt == 0:
            return raw
        rec = (len(raw) - 16) // cnt
        rows = [raw[16 + i * rec:16 + (i + 1) * rec] for i in range(cnt)]
        at = [struct.unpack_from('<i', r)[0] for r in rows]
        if all(any(s <= f <= e for f in at) for s, e in seqs):
            rows = [r for r, f in zip(rows, at) if any(s <= f <= e for s, e in seqs)]
            raw = raw[:4] + struct.pack('<IIi', len(rows), it, gs) + b''.join(rows)
        if loose and it == 1:                       # within a unit and two degrees
            vs = 4 if tag == b'KGRT' else 3
            keys = [(struct.unpack_from('<i', r)[0], struct.unpack_from('<%df' % vs, r, 4)) for r in rows]
            keep = [not any(s <= k[0] <= e for s, e in seqs) for k in keys]
            for s, e in seqs:
                idx = [i for i, k in enumerate(keys) if s <= k[0] <= e]
                if idx:
                    _keep_linear(tag, keys, idx, .035 if tag == b'KGRT' else .01 if tag == b'KGSC' else 1.0, keep)
            rows = [r for r, k in zip(rows, keep) if k]
            raw = raw[:4] + struct.pack('<IIi', len(rows), it, gs) + b''.join(rows)
        return raw
    out = data[:4]
    for t, body in ch:
        if t in (b'BONE', b'HELP', b'CLID'):
            new, p = b'', 0
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                r, tracks = p + 96, b''
                while r < p + inc:
                    tg = body[r:r + 4]
                    cnt, it = struct.unpack_from('<II', body, r + 4)
                    if tg not in (b'KGTR', b'KGRT', b'KGSC'):
                        raise ValueError('unexpected node track %r' % tg)
                    n = 16 + cnt * (4 + 4 * (4 if tg == b'KGRT' else 3) * (1 if it < 2 else 3))
                    tracks += track(tg, body[r:r + n], t == b'CLID')
                    r += n
                if r != p + inc:
                    raise ValueError('node size mismatch')
                tail = {b'BONE': 8, b'HELP': 0}.get(t)
                if tail is None:
                    tail = 4 + {0: 24, 1: 24, 2: 16, 3: 28}[struct.unpack_from('<I', body, r)[0]]
                new += struct.pack('<I', 96 + len(tracks)) + body[p + 4:p + 96] + tracks + body[r:r + tail]
                p = r + tail
            body = new
        out += t + struct.pack('<I', len(body)) + body
    return out


def round_mdx(data):
    """an MDX 800 whose points, normals and texture places are rounded: to 1/4096 of the model's size (at most 1/32 of a
    unit), 1/64 and 1/2048.  Nobody sees it, points that touch still touch, and the models pack a third smaller."""
    if data[:4] != b'MDLX':
        return data
    out = bytearray(data)

    def do(at, n, step):
        v = struct.unpack_from('<%df' % n, data, at)
        struct.pack_into('<%df' % n, out, at, *[round(x / step) * step if abs(x) < 1e6 else x for x in v])
    for t, b, s in _chunks(data):
        if t == b'VERS' and struct.unpack_from('<I', data, b)[0] != 800:
            return data
        if t != b'GEOS':
            continue
        spots, p, far = [], b, 0.0
        while p < b + s:
            end, q = p + struct.unpack_from('<I', data, p)[0], p + 4
            for tag, size in GEO_TAGS:
                if data[q:q + 4] != tag:
                    raise ValueError('geoset layout')
                n = struct.unpack_from('<I', data, q + 4)[0]
                if size == 12:
                    spots.append((tag, q + 8, 3 * n))
                    if tag == b'VRTX' and n:
                        far = max(far, max(abs(x) for x in struct.unpack_from('<%df' % (3 * n), data, q + 8) if abs(x) < 1e6))
                q += 8 + n * size
            q += 12
            q += 32 + 28 * struct.unpack_from('<I', data, q + 28)[0]
            for _ in range(struct.unpack_from('<I', data, q + 4)[0]):
                n = struct.unpack_from('<I', data, q + 12)[0]
                spots.append((b'UVBS', q + 16, 2 * n))
                q += 8 + 8 * n
            if q + 8 != end:
                raise ValueError('geoset size')
            p = end
        step = min(1 / 32.0, 2.0 ** math.floor(math.log(max(far, 1e-3) / 4096.0, 2)))
        for tag, at, n in spots:
            do(at, n, {b'VRTX': step, b'NRMS': 1 / 64.0, b'UVBS': 1 / 2048.0}[tag])
    return bytes(out)


# ------------------------------------------------------------------------------------------------------ the map
def _model_tex(data):
    out = []
    for t, b, s in _chunks(data):
        if t == b'TEXS':
            for i in range(s // 268):
                p = data[b + i * 268 + 4:b + i * 268 + 264].split(bytes(1))[0].decode('latin1')
                if p:
                    out.append(p.lower().replace('/', B1))
    return out


def texture_caps(imports, w3u):
    """archive path (lower case) -> cap: TEX_CAP for heroes and large units, TEX_CAP_SMALL for the rest"""
    import objects
    import sizes
    low = {k.lower(): k for k in imports}
    _, (orig, cust) = objects.parse(w3u)
    big_models = set()
    for base, nid, mods in cust:
        nid = nid.decode('latin1') if isinstance(nid, bytes) else nid
        d = {f: v for f, t, v in mods}
        m = d.get('umdl')
        if not isinstance(m, str) or not m.lower().endswith('.mdl'):
            continue
        mdx = m.lower()[:-4] + '.mdx'
        if nid[:1] == 'H':
            big_models.add(mdx)
            big_models.add(mdx[:-4] + '_portrait.mdx')
            continue
        data = imports.get(low.get(mdx, ''))
        if data and sizes.geometry_top(data) * float(d.get('usca', 1.0)) >= BIG_UNIT:
            big_models.add(mdx)
    caps = {}
    for k, data in imports.items():
        if k.lower().endswith('.mdx'):
            cap = TEX_CAP if k.lower() in big_models else TEX_CAP_SMALL
            for t in _model_tex(data):
                caps[t] = max(caps.get(t, 0), cap)
    return caps


def _cached(kind, data, fn):
    key = hashlib.sha1(('%s|%d|%s|%s|%s|%s|%s|%s|%s|' % (kind, VERSION, PRESET, TEX_CAP, TEX_CAP_SMALL, KEY_TOL_T,
                                                          KEY_TOL_R, KEY_TOL_S, ','.join(DROP_SEQS))).encode()
                       + data).hexdigest()
    path = os.path.join(CACHE, key[:2], key)
    if os.path.isfile(path):
        with open(path, 'rb') as fh:
            return fh.read()
    out = fn(data)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(out)
    return out


def slim_imports(imports, w3u, log=print):
    """the imports of a map with smaller textures and models; prints a one-line summary"""
    caps = texture_caps(imports, w3u)
    out = {}
    before = sum(len(v) for v in imports.values())
    for k, data in imports.items():
        low = k.lower()
        if low.endswith('.blp') and low in caps:
            cap = caps[low]
            out[k] = _cached('blp%d' % cap, data, lambda d, c=cap: cap_blp(d, c))
        elif low.endswith('.mdx'):
            pf = low.endswith('_portrait.mdx')
            out[k] = _cached('mdx%d' % pf, data, lambda d, p=pf: slim_mdx(d, p)[0])
        else:
            out[k] = data
    after = sum(len(v) for v in out.values())
    log('slim: imports %.2f MB -> %.2f MB raw' % (before / 1e6, after / 1e6))
    return out
