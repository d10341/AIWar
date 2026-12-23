"""How the beings of the Void die.

The game leaves a model's Death after the death time of its unit (w3u udtm), then plays Decay Flesh and Decay Bone on a
corpse (death types 2 and 3) or Dissipate on a hero. A model without them stands there in its bind pose; one whose Death is
longer than the time is cut in the middle of its fall. Most models of the pack had one flaw or the other.

warp(data, name, places)      a sequence at another pace, or cut off
opened(data, name)            what the author meant to be seen until a first key that stands late in the sequence is seen
rest(data, name, ms, fade)    a sequence that holds the last pose of Death; fade: the body is gone after so many ms
laid(key, data)               all that a being needs after its Death
seconds(data)                 the death time that shows the whole of Death
TIMES                         what the unit data gives each being (vd_data.py); the build stops when a model needs more"""
import math
import struct

import mdxdown as M

HEROES = ('nhallish', 'anomalus', 'azeroth', 'dimensius')
CORPSES = ('naaru', 'voidling', 'witch', 'sorc', 'terror', 'golem', 'hydra', 'lord', 'thrash')      # their death type decays
# seconds from the death of a unit to its corpse (units that keep the time of the game's unit they are made from: not here);
# type: 2 leaves a corpse that nobody can raise (the Sorceress vanished like the Banshee, in the middle of her fall)
TIMES = {'naaru': 3.0, 'voidling': 2.67, 'witch': 2.3, 'drake': 2.5, 'terror': 2.6, 'golem': 2.6, 'hydra': 2.34, 'lord': 3.6, 'sorc': 2.3,
         'ndragon': 2.77, 'shade': 3.0, 'thrash': 3.9, 'nhallish': 3.0, 'anomalus': 3.0, 'azeroth': 3.0, 'dimensius': 3.5}
KINDS = {'sorc': 2}
SEEN = {b'PRE2': (b'KP2V', 171), b'PREM': (b'KPEV', 284), b'RIBB': (b'KRVS', 52), b'LITE': (b'KLAV', 44)}


def sequences(data):
    b = dict(M._chunks(data)).get(b'SEQS', b'')
    return [(b[i:i + 80].split(b'\0')[0].decode('latin1'),) + struct.unpack_from('<II', b, i + 80) for i in range(0, len(b), 132)]


def find(data, name):
    s = sequences(data)
    return next((q for q in s if q[0].lower() == name.lower()), None) or next((q for q in s if q[0].lower().startswith(name.lower() + ' ')), None)


def seconds(data):
    q = find(data, 'Death')
    return math.ceil((q[2] - q[1]) / 10.0) / 100.0


def _read(tag, raw):
    """a track as (interpolation, global sequence, [(frame, bytes of its values)])"""
    n, it, gs = struct.unpack_from('<IIi', raw, 4)
    w = 4 + M.TRACK_SIZE[tag] * (1 if it < 2 else 3)
    return it, gs, [(struct.unpack_from('<i', raw, 16 + i * w)[0], raw[20 + i * w:16 + (i + 1) * w]) for i in range(n)]


def _write(tag, it, gs, keys):
    return tag + struct.pack('<IIi', len(keys), it, gs) + b''.join(struct.pack('<i', f) + v for f, v in keys)


def _at(tag, it, keys, t):
    """the values of a track at t, as a key of the same kind"""
    before, after = [k for k in keys if k[0] <= t], [k for k in keys if k[0] > t]
    if not before or not after or before[-1][0] == t or not it or tag in (b'KMTF',):
        return (before or after)[-1 if before else 0][1]
    (f0, a), (f1, b) = before[-1], after[0]
    n = M.TRACK_SIZE[tag] // 4
    a, b, f = struct.unpack_from('<%df' % n, a), struct.unpack_from('<%df' % n, b), (t - f0) / float(f1 - f0)
    if n == 4:
        d = sum(x * y for x, y in zip(a, b))
        b, d = (tuple(-y for y in b), -d) if d < 0 else (b, d)
        v = [x + (y - x) * f for x, y in zip(a, b)]
        ln = math.sqrt(sum(x * x for x in v)) or 1.0
        v = [x / ln for x in v]
    else:
        v = [x + (y - x) * f for x, y in zip(a, b)]
    if it < 2:
        return struct.pack('<%df' % n, *v)
    return struct.pack('<%df' % n, *v) + (struct.pack('<%df' % (2 * n), *(v + v)) if it == 3 else bytes(8 * n))


def _with_seqs(data, change):
    out = b'MDLX'
    for tag, b in M._chunks(data):
        out += M._chunk(tag, change(b) if tag == b'SEQS' else b)
    return out


def warp(data, name, places):
    """places: [(ms in the old sequence, ms in the new one)] from (0, 0) on; what lies behind the last place is dropped"""
    n, s, e = find(data, name)
    top, end = places[-1]

    def to(ms):
        for (a, p), (b, q) in zip(places, places[1:]):
            if ms <= b:
                return int(round(p + (q - p) * (ms - a) / float(b - a)))
        return end

    def fn(tag, raw):
        it, gs, keys = _read(tag, raw)
        inside = [k for k in keys if s <= k[0] <= e]
        if gs >= 0 or not inside:
            return raw
        new = {s + to(f - s): v for f, v in inside if f - s <= top}
        if any(f - s > top for f, v in inside) or top + s not in dict(inside):
            new.setdefault(s + end, _at(tag, it, inside, s + top))
        return _write(tag, it, gs, sorted([k for k in keys if not s <= k[0] <= e] + list(new.items()), key=lambda k: k[0]))
    ev = lambda frames, gs: frames if gs >= 0 else sorted({s + to(f - s) if s <= f <= e else f for f in frames if not s + top < f <= e})
    data = M.edit_tracks(data, fn, ev)

    def seqs(b):
        b = bytearray(b)
        for i in range(0, len(b), 132):
            if struct.unpack_from('<II', b, i + 80) == (s, e) and bytes(b[i:i + 80]).split(b'\0')[0].decode('latin1') == n:
                struct.pack_into('<I', b, i + 84, s + end)
        return bytes(b)
    return _with_seqs(data, seqs)


def opened(data, name):
    """the game holds a lone key through its whole sequence: a body whose only key says "gone at 3 s" is gone at once. Such
    fadings (geosets, emitters, lights) get a key that shows them at the start"""
    n, s, e = find(data, name)

    def fn(tag, raw):
        it, gs, keys = _read(tag, raw)
        inside = [k for k in keys if s <= k[0] <= e]
        if tag not in (b'KGAO', b'KP2V', b'KPEV', b'KRVS', b'KLAV') or gs >= 0 or len(inside) != 1 or inside[0][0] - s < 50 or struct.unpack_from('<f', inside[0][1])[0] > 0:
            return raw
        return _write(tag, it, gs, sorted(keys + [(s, struct.pack('<f', 1.0) + inside[0][1][4:])], key=lambda k: k[0]))
    return M.edit_tracks(data, fn)


def _dropped(data, name):
    """the model without the sequence `name`: its keys, its events, its place in the extents of every geoset"""
    sq = sequences(data)
    hit = [i for i, q in enumerate(sq) if q[0].lower() == name.lower()]
    if not hit:
        return data
    i, (n, s, e) = hit[0], sq[hit[0]]
    if any(j != i and q[1] <= e and s <= q[2] for j, q in enumerate(sq)):
        raise ValueError('%s shares its frames' % name)

    def fn(tag, raw):
        it, gs, keys = _read(tag, raw)
        left = [k for k in keys if not s <= k[0] <= e]
        return raw if gs >= 0 or len(left) == len(keys) else _write(tag, it, gs, left) if left else b''
    data = M.edit_tracks(data, fn, lambda fr, gs: fr if gs >= 0 else [f for f in fr if not s <= f <= e])
    out = b'MDLX'
    for tag, b in M._chunks(data):
        if tag == b'SEQS':
            b = b[:132 * i] + b[132 * (i + 1):]
        elif tag == b'GEOS':
            gs = b''
            for g in M._parse_geosets(b, 800):
                x = g['ext']
                c = struct.unpack_from('<I', x, 28)[0]
                if c == len(sq):
                    x = x[:28] + struct.pack('<I', c - 1) + x[32:32 + 28 * i] + x[60 + 28 * i:]
                gs += M._build_geoset(dict(g, ext=x), None)
            b = gs
        out += M._chunk(tag, b)
    return out


def rest(data, name, ms=100, fade=0):
    """the sequence `name`, new or instead of the old one: the last pose of Death, without particles and lights"""
    data = _dropped(data, name)
    sq = sequences(data)
    dn, s, e = find(data, 'Death')
    di = [i for i, q in enumerate(sq) if q == (dn, s, e)][0]
    at = max(M._last_frame(data), max(q[2] for q in sq)) + 1000
    one, none = struct.pack('<f', 1.0), struct.pack('<f', 0.0)
    off = {v[0] for v in SEEN.values()}

    def fn(tag, raw):
        it, gs, keys = _read(tag, raw)
        inside = [k for k in keys if s <= k[0] <= e]
        if gs >= 0:
            return raw
        if tag in off:
            return _write(tag, it, gs, keys + [(at, none * (1 if it < 2 else 3))])
        if tag == b'KGAO' and fade:
            v = _at(tag, it, inside, e)[:4] if inside else one
            if not it:
                it, keys = 1, _sloped(keys)
            elif it > 1:
                return _write(tag, it, gs, keys + [(at, v + bytes(8)), (at + fade, bytes(12))])
            return _write(tag, it, gs, keys + [(at, v), (at + fade, none)])
        return raw if not inside else _write(tag, it, gs, keys + [(at, _at(tag, it, inside, e))])
    data = M.edit_tracks(data, fn)
    seq = {t: b for t, b in M._chunks(data)}[b'SEQS']
    rec = name.encode('latin1').ljust(80, b'\0') + struct.pack('<II', at, at + ms) + seq[132 * di + 88:132 * di + 92] + struct.pack('<I', 1) + seq[132 * di + 96:132 * di + 132]
    starts = [q[1] for q in sq]
    out, ngeo = b'MDLX', 0
    chunks = list(M._chunks(data))
    if fade and b'GEOA' not in dict(chunks):
        i = [t for t, _ in chunks].index(b'GEOS')
        chunks.insert(i + 1, (b'GEOA', b''))
    for tag, b in chunks:
        if tag == b'SEQS':
            b += rec
        elif tag == b'GEOS':
            gs = b''
            for g in M._parse_geosets(b, 800):
                x, ngeo = g['ext'], ngeo + 1
                c = struct.unpack_from('<I', x, 28)[0]
                if c == len(sq):
                    x = x[:28] + struct.pack('<I', c + 1) + x[32:] + x[32 + 28 * di:60 + 28 * di]
                gs += M._build_geoset(dict(g, ext=x), None)
            b = gs
        elif tag == b'GEOA' and fade:                       # bodies that never faded learn it
            have, p, nb = set(), 0, b''
            while p < len(b):
                n = struct.unpack_from('<I', b, p)[0]
                item = b[p:p + n]
                al, gid = struct.unpack_from('<f', b, p + 4)[0], struct.unpack_from('<i', b, p + 24)[0]
                if b'KGAO' not in [t for t, _ in M._track_list(b, p + 28, p + n)]:
                    keys = [(f, struct.pack('<f', al)) for f in sorted(starts)] + [(at, struct.pack('<f', al)), (at + fade, none)]
                    tr = _write(b'KGAO', 1, -1, keys)
                    item = struct.pack('<I', n + len(tr)) + item[4:] + tr
                have.add(gid)
                nb += item
                p += n
            for i in range(ngeo):
                if i not in have:
                    tr = _write(b'KGAO', 1, -1, [(at, one), (at + fade, none)])
                    nb += struct.pack('<IfI3fi', 28 + len(tr), 1.0, 0, 1.0, 1.0, 1.0, i) + tr
            b = nb
        elif tag in SEEN:                                   # emitters that always run stop
            vis, fixed = SEEN[tag]
            p, nb = 0, b''
            while p < len(b):
                n, nd = struct.unpack_from('<II', b, p)
                item = b[p:p + n]
                if vis not in [t for t, _ in M._track_list(b, p + 4 + nd + fixed, p + n)]:
                    tr = _write(vis, 0, -1, [(at, none)])
                    item = struct.pack('<I', n + len(tr)) + item[4:] + tr
                nb += item
                p += n
            b = nb
        out += M._chunk(tag, b)
    return M.sort_sequences(out)


def laid(key, data):
    """what comes after the Death of a being: a hero fades away, a corpse stays as it fell"""
    if key in HEROES:
        return rest(data, 'Dissipate', 3000, 2200)
    if key in CORPSES:
        have = [n.lower() for n, s, e in sequences(data)]
        if key == 'golem':
            data, have = _dropped(data, 'Decay'), []
        for n in ('Decay Flesh', 'Decay Bone'):
            if n.lower() not in have:
                data = rest(data, n)
    return data


def _sloped(keys):
    """the keys of a fading in steps as one in slopes that looks the same"""
    out = []
    for f, v in keys:
        if out and out[-1][0] < f - 1 and out[-1][1] != v:
            out.append((f - 1, out[-1][1]))
        out.append((f, v))
    return out


def faded(data, name, t0, t1):
    """every geoset fades from t0 to t1 (ms in the sequence `name`) and stays away until its end"""
    n, s, e = find(data, name)
    chunks, out = list(M._chunks(data)), b'MDLX'
    ngeo = len(list(M._parse_geosets(dict(chunks)[b'GEOS'], 800)))
    one, none = struct.pack('<f', 1.0), struct.pack('<f', 0.0)
    if b'GEOA' not in dict(chunks):
        chunks.insert([t for t, _ in chunks].index(b'GEOS') + 1, (b'GEOA', b''))
    for tag, b in chunks:
        if tag == b'GEOA':
            have, p, nb = set(), 0, b''
            while p < len(b):
                sz = struct.unpack_from('<I', b, p)[0]
                tr = b''
                for t, raw in M._track_list(b, p + 28, p + sz):
                    if t == b'KGAO':
                        it, gs, keys = _read(t, raw)
                        if it > 1 or gs >= 0:
                            raise ValueError('%s: a fading of a kind this does not know' % name)
                        inside = [k for k in keys if s <= k[0] <= e]
                        v = _at(t, it, inside, s + t0) if inside else one
                        first = [] if any(k[0] < s + t0 for k in inside) else [(s, v)]
                        keys = [k for k in keys if not s + t0 <= k[0] <= e] + first + [(s + t0, v), (s + t1, none), (e, none)]
                        raw = _write(t, 1, gs, _sloped(sorted(keys, key=lambda k: k[0])) if not it else sorted(keys, key=lambda k: k[0]))
                    tr += raw
                if b'KGAO' not in [t for t, _ in M._track_list(tr, 0, len(tr))]:
                    raise ValueError('%s: a body of fixed strength' % name)
                have.add(struct.unpack_from('<i', b, p + 24)[0])
                nb += struct.pack('<I', 28 + len(tr)) + b[p + 4:p + 28] + tr
                p += sz
            for i in range(ngeo):
                if i not in have:
                    tr = _write(b'KGAO', 1, -1, [(s, one), (s + t0, one), (s + t1, none), (e, none)])
                    nb += struct.pack('<IfI3fi', 28 + len(tr), 1.0, 0, 1.0, 1.0, 1.0, i) + tr
            b = nb
        out += M._chunk(tag, b)
    return out


def checked(key, data):
    """stops the build when the death of a being is longer than its unit has time for"""
    if seconds(data) > TIMES[key] + .011:
        raise SystemExit('%s: its Death takes %.2f s, vd_fall.TIMES says %.2f' % (key, seconds(data), TIMES[key]))
    return data


def dimensius(data):
    """seventeen seconds of collapse, of which the game showed three: now all of it in three and a half"""
    return warp(data, 'Death', [(0, 0), (3300, 700), (5900, 1500), (9800, 2500), (14600, 3500)])
