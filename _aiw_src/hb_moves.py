"""The moves of a hero put together anew out of the sequences of its own model (MDX 800): blows that were only made for a
cinematic become blows in the game, a jump and a landing become one leap.

    data = splice(data, plan)

plan: [(new name, parts, options)] in the order of the new timeline; every sequence that is not named is gone.
  parts None: the sequence of that name (or options['of']) as it is, key by key
  parts [(source, from, to, ms, melt)]: shares of the source sequence (to < from: backwards) and how long they last; `melt`: so many
      ms of it overlap the end of the part before, and one pose flows into the other (0: they follow each other)
options: loop (it repeats), move (how fast the feet go), events {object name: [ms]} (of made sequences; the others keep theirs),
  lean (degrees forward, how much higher): the whole body tilts about its middle
Used by hb_fists.py for Illidan (2026-12-29)."""
import math
import struct

import kitbash as KB
import mdxdown as M

STEP = 33                                                       # ms between two keys of a made sequence
DEFAULT = {b'KGTR': (0.0, 0.0, 0.0), b'KGRT': (0.0, 0.0, 0.0, 1.0), b'KGSC': (1.0, 1.0, 1.0)}


def sequences(data):
    """{name: (from, to, record)}"""
    s = dict(M._chunks(data))[b'SEQS']
    out = {}
    for i in range(0, len(s), 132):
        out[s[i:i + 80].split(b'\0')[0].decode('latin1')] = struct.unpack_from('<II', s, i + 80) + (s[i:i + 132],)
    return out


def lit(data, geoset, names):
    """the part `geoset` of the model shows in these sequences too"""
    spans = [sequences(data)[n][:2] for n in names]
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'GEOA':
            b, p = bytearray(body), 0
            while p < len(b):
                inc = struct.unpack_from('<I', b, p)[0]
                if struct.unpack_from('<i', b, p + 24)[0] == geoset:
                    q = p + 28
                    for tg, raw in M._track_list(body, p + 28, p + inc):
                        if tg == b'KGAO':
                            for k in range(struct.unpack_from('<I', raw, 4)[0]):
                                at = q + 16 + 8 * k
                                if any(a <= struct.unpack_from('<i', b, at)[0] <= e for a, e in spans):
                                    struct.pack_into('<f', b, at + 4, 1.0)
                        q += len(raw)
                p += inc
            body = bytes(b)
        out += M._chunk(tag, body)
    return out


def _mix(a, b, f):
    if len(a) == 4:
        return KB.slerp(a, b, f)
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def _roots(data):
    """names of the nodes everything else hangs on"""
    ch = dict(M._chunks(data))
    n = KB._nodes(ch)
    return {q['id'] for q in n.values() if q['parent'] not in n and q['kind'] in (b'BONE', b'HELP')}


def splice(data, plan):
    old = sequences(data)
    new, at = [], 100                                           # (name, from, to, parts with their times, options)
    for name, parts, opt in plan:
        src = opt.get('of', name)
        if parts is None:
            a, e, _ = old[src]
            new.append((name, at, at + e - a, None, opt))
            at += e - a + 100
            continue
        t, rows = 0, []
        for part in parts:
            s, f0, f1, ms = part[:4]
            melt = part[4] if len(part) > 4 else 0
            a, e, _ = old[s]
            t -= melt
            rows.append((t, t + ms, melt, a, e, a + (e - a) * f0, a + (e - a) * f1))
            t += ms
        new.append((name, at, at + t, rows, opt))
        at += t + 100

    def keys_of(raw):
        cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
        n = (len(raw) - 16) // cnt // 4 - 1 if cnt else 0
        return it, gs, [(struct.unpack_from('<i', raw, 16 + k * 4 * (n + 1))[0], raw[20 + k * 4 * (n + 1):16 + (k + 1) * 4 * (n + 1)]) for k in range(cnt)], n

    def fn(tag, raw):
        it, gs, keys, n = keys_of(raw)
        if gs >= 0 or not keys:
            return raw
        if it > 1:
            raise M.Unsupported('splice: a track with curves')
        ints = tag == b'KMTF'
        val = lambda b: struct.unpack('<%d%s' % (n, 'i' if ints else 'f'), b)
        out = []

        def look(row, t):
            """the value `t` ms into the sequence as this part shows it; None: the source has no key there"""
            t0, t1, _, a, e, f0, f1 = row
            inside = inner[a, e]
            if not inside:
                return None
            f = f0 + (f1 - f0) * max(0.0, min(1.0, (t - t0) / float(t1 - t0)))
            if f <= inside[0][0]:
                return inside[0][1]
            for (p, v), (q, w) in zip(inside, inside[1:]):
                if p <= f <= q:
                    return (w if f >= q else v) if not it or ints else _mix(v, w, (f - p) / float(q - p) if q > p else 0.0)
            return inside[-1][1]
        inner = {}
        for name, a0, e0, rows, opt in new:
            if rows is None:
                a, e, _ = old[opt.get('of', name)]
                out += [(k - a + a0, v) for k, v in keys if a <= k <= e]
                continue
            for row in rows:
                if (row[3], row[4]) not in inner:
                    inner[row[3], row[4]] = [(k, val(v)) for k, v in keys if row[3] <= k <= row[4]]
            if not any(inner[r[3], r[4]] for r in rows):
                continue
            rest = DEFAULT.get(tag, (1.0,) * n)
            times = {0, e0 - a0}
            for t0, t1, melt, a, e, f0, f1 in rows:
                times |= {t0, t1, t0 + melt}
                if f1 != f0:                                    # the source's own keys, where they fall now
                    times |= {int(round(t0 + (k - f0) / (f1 - f0) * (t1 - t0))) for k, _ in inner[a, e] if min(f0, f1) <= k <= max(f0, f1)}
                times |= set(range(t0, t0 + melt, STEP))
            times = sorted(t for t in times if 0 <= t <= e0 - a0)
            if it:                                              # keys closer than half a step say nothing new
                slim = [times[0]]
                for t in times[1:-1]:
                    if t - slim[-1] >= STEP * .45 and times[-1] - t >= STEP * .45:
                        slim.append(t)
                times = slim + [times[-1]]
            last = None
            for t in times:
                live = [r for r in rows if r[0] <= t <= r[1]]
                if len(live) > 1 and live[-1][2] == 0:
                    live = live[-1:]
                v = look(live[-1], t)
                v = rest if v is None else v
                if len(live) > 1:
                    w = look(live[-2], t)
                    w = rest if w is None else w
                    f = max(0.0, min(1.0, (t - live[-1][0]) / float(live[-1][2])))
                    f = f * f * (3 - 2 * f)
                    v = _mix(w, v, f) if it and not ints else (v if f >= .5 else w)
                if not it and v == last:
                    continue
                last = v
                out.append((a0 + t, struct.pack('<%d%s' % (n, 'i' if ints else 'f'), *v)))
        if not out:                                             # nothing of it is left: one key that says what it was
            out = [(0, keys[0][1])]
        return tag + struct.pack('<IIi', len(out), it, gs) + b''.join(struct.pack('<i', k) + v for k, v in out)

    data = M.edit_tracks(data, fn)
    # ---- the list of the sequences, the events
    recs = []
    for name, a, e, rows, opt in new:
        r = old[opt.get('of', name)][2] if rows is None else old[plan_source(plan, name)][2]
        r = bytearray(r)
        r[:80] = name.encode('latin1').ljust(80, b'\0')
        struct.pack_into('<II', r, 80, a, e)
        if rows is not None:
            struct.pack_into('<fIf', r, 88, float(opt.get('move', 0.0)), 0 if opt.get('loop') else 1, 0.0)
        recs.append(bytes(r))
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'SEQS':
            body = b''.join(recs)
        elif tag == b'EVTS':
            nb, p = b'', 0
            while p < len(body):
                n = struct.unpack_from('<I', body, p)[0]
                name = body[p + 4:p + 84].split(b'\0')[0].decode('latin1')
                cnt, gs = struct.unpack_from('<Ii', body, p + n + 4)
                fr = struct.unpack_from('<%di' % cnt, body, p + n + 12)
                if gs < 0:
                    f2 = []
                    for q, a, e, rows, opt in new:
                        if rows is None:
                            s, t, _ = old[opt.get('of', q)]
                            f2 += [f - s + a for f in fr if s <= f <= t]
                        f2 += [a + ms for ms in opt.get('events', {}).get(name, ())]
                    fr = sorted(set(f2)) or [0]
                nb += body[p:p + n] + b'KEVT' + struct.pack('<Ii', len(fr), gs) + struct.pack('<%di' % len(fr), *fr)
                p += n + 12 + 4 * cnt
            body = nb
        out += M._chunk(tag, body)
    for name, a, e, rows, opt in new:
        if opt.get('lean'):
            out = _lean(out, a, e, *opt['lean'])
    return KB.extents(out)


def plan_source(plan, name):
    return next(parts[0][0] for n, parts, _ in plan if n == name)


def _lean(data, a, e, deg, up, mid=(0.0, 0.0, 55.0)):
    """in the sequence a..e the whole body is tilted forward (towards +x) about the point `mid` and lifted"""
    roots = _roots(data)
    q0 = KB.turned((0.0, 1.0, 0.0), deg)
    r0 = KB.quat_rot(q0)
    piv = dict(M._chunks(data))[b'PIVT']

    def times(q, p):
        x1, y1, z1, w1 = q
        x2, y2, z2, w2 = p
        return (w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2)
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag in (b'BONE', b'HELP'):
            nb, p = b'', 0
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                nid = struct.unpack_from('<I', body, p + 84)[0]
                tail = 8 if tag == b'BONE' else 0
                if nid not in roots:
                    nb += body[p:p + inc + tail]
                    p += inc + tail
                    continue
                tracks = {t: r for t, r in M._track_list(body, p + 96, p + inc)}
                pv = struct.unpack_from('<3f', piv, 12 * nid)
                got = {}
                for t in (b'KGTR', b'KGRT', b'KGSC'):
                    if t in tracks:
                        raw = tracks[t]
                        cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
                        n = len(DEFAULT[t])
                        got[t] = [list(struct.unpack_from('<i%df' % n, raw, 16 + k * 4 * (n + 1))) for k in range(cnt)]
                for t in (b'KGTR', b'KGRT'):
                    ks = got.setdefault(t, [])
                    if not any(a <= k[0] <= e for k in ks):
                        ks += [[a] + list(DEFAULT[t]), [e] + list(DEFAULT[t])]
                        ks.sort(key=lambda k: k[0])
                    for k in ks:
                        if a <= k[0] <= e:
                            if t == b'KGRT':
                                k[1:] = times(q0, k[1:])
                            else:
                                at = tuple(x + y - z for x, y, z in zip(pv, k[1:], mid))
                                to = tuple(sum(r0[i][j] * at[j] for j in range(3)) + mid[i] for i in range(3))
                                k[1:] = [to[0] - pv[0], to[1] - pv[1], to[2] - pv[2] + up]
                new = b''.join(t + struct.pack('<IIi', len(got[t]), 1, -1) + b''.join(struct.pack('<i%df' % len(DEFAULT[t]), *k) for k in got[t]) for t in (b'KGTR', b'KGRT', b'KGSC') if t in got)
                nb += struct.pack('<I', 96 + len(new)) + body[p + 4:p + 96] + new + body[p + inc:p + inc + tail]
                p += inc + tail
            body = nb
        out += M._chunk(tag, body)
    return out
