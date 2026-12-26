"""What a Reforged model does, bettered: sequences that are too slow, and bodies that move on (a flyer that falls when it dies).

faster(data, {sequence: how many times})            -> version 800 model
shifted(data, node, {sequence: function(share of the sequence) -> (x, y, z)}) -> version 800 model
fall(high, start=0) -> function for shifted: from `start` down by `high`, faster and faster"""
import struct

import mdxdown as M


def _seqs(data):
    b = dict(M._chunks(data))[b'SEQS']
    return [(b[i:i + 80].split(b'\0')[0].decode('latin1'),) + struct.unpack_from('<II', b, i + 80) for i in range(0, len(b), 132)]


def faster(data, how):
    iv = [(s, e, k) for n, s, e in _seqs(data) for q, k in how.items() if q == n]
    assert len(iv) == len(how), (sorted(how), [n for n, _, _ in _seqs(data)])

    def at(t):
        for s, e, k in iv:
            if s <= t <= e:
                return s + int(round((t - s) / float(k)))
        return t

    def fn(tag, raw):
        n, how_, gs = struct.unpack_from('<IIi', raw, 4)
        if gs >= 0 or not n:
            return raw
        rec = (len(raw) - 16) // n
        out, last = [], None
        for i in range(n):
            k = raw[16 + i * rec:16 + (i + 1) * rec]
            t = at(struct.unpack_from('<i', k)[0])
            k = struct.pack('<i', t) + k[4:]
            if t == last:                                       # two moments that fell together: the later one holds
                out[-1] = k
            else:
                out.append(k)
            last = t
        return raw[:4] + struct.pack('<IIi', len(out), how_, gs) + b''.join(out)
    d = M.edit_tracks(data, fn, lambda f, gs: f if gs >= 0 else sorted(at(t) for t in f))
    out = b'MDLX'
    for tag, body in M._chunks(d):
        if tag == b'SEQS':
            b = bytearray(body)
            for i in range(0, len(b), 132):
                s, e = struct.unpack_from('<II', b, i + 80)
                struct.pack_into('<I', b, i + 84, at(e) if any(s == q[0] for q in iv) else e)
            body = bytes(b)
        out += M._chunk(tag, body)
    return out


def shifted(data, node, how, step=120):
    iv = {n: (s, e) for n, s, e in _seqs(data)}
    assert not set(how) - set(iv), (sorted(how), sorted(iv))

    def fn(tag, raw):
        if tag != b'KGTR':
            return raw
        n, kind, gs = struct.unpack_from('<IIi', raw, 4)
        wide = 1 if kind < 2 else 3
        rec = 4 + 12 * wide
        keys = [(struct.unpack_from('<i', raw, 16 + i * rec)[0],) + tuple(struct.unpack_from('<3f', raw, 20 + i * rec)) for i in range(n)]
        assert gs < 0, node
        if wide == 3:
            kind = 1                                            # its curves become straight lines between keys that lie close
        for q, f in how.items():
            s, e = iv[q]
            inside = [k for k in keys if s <= k[0] <= e]
            rest = [k for k in keys if not s <= k[0] <= e]

            def value(t):
                if not inside:
                    return (0.0, 0.0, 0.0)
                a = max([k for k in inside if k[0] <= t], default=inside[0])
                b = min([k for k in inside if k[0] >= t], default=inside[-1])
                g = (t - a[0]) / float(b[0] - a[0]) if b[0] > a[0] else 0.0
                return tuple(x + (y - x) * g for x, y in zip(a[1:], b[1:]))
            times = sorted({k[0] for k in inside} | set(range(s, e, step)) | {s, e})
            new = [(t,) + tuple(x + y for x, y in zip(value(t), f((t - s) / float(e - s)))) for t in times]
            keys = sorted(rest + new)
        return b'KGTR' + struct.pack('<IIi', len(keys), max(1, kind), gs) + b''.join(struct.pack('<i3f', *k) for k in keys)
    out, found = b'MDLX', False
    for tag, body in M._chunks(data):
        if tag in (b'BONE', b'HELP'):
            nb, p = b'', 0
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                rec = body[p:p + inc]
                if rec[4:84].split(b'\0')[0].decode('latin1') == node:
                    found = True
                    if b'KGTR' not in [t for t, _ in M._track_list(body, p + 96, p + inc)]:
                        rec = rec[:96] + b'KGTR' + struct.pack('<IIi', 0, 1, -1) + rec[96:]
                        rec = struct.pack('<I', len(rec)) + rec[4:]
                    rec, _ = M._node_edit(rec, 0, fn)
                p += inc
                nb += rec
                if tag == b'BONE':
                    nb += body[p:p + 8]
                    p += 8
            body = nb
        out += M._chunk(tag, body)
    assert found, node
    return out


def fall(high, start=0.0, till=1.0):
    return lambda f: (0.0, 0.0, start - high * min(1.0, f / till) ** 2)


def lunge(far, back=.35, hit=.3, done=.6):
    """a body thrown forward: back a little, forward until `hit`, home at `done`"""
    def f(t):
        if t < hit * .5:
            x = -back * far * (t / (hit * .5))
        elif t < hit:
            x = -back * far + (1 + back) * far * ((t - hit * .5) / (hit * .5))
        elif t < done:
            x = far * (1 - (t - hit) / (done - hit))
        else:
            x = 0.0
        return x, 0.0, 0.0
    return f
