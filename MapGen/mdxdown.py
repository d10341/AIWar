"""Down-convert an MDX 900/1000 model (Reforged editor format) to version 800, the only one Warcraft III 1.24 reads.

Supported: models whose materials are plain SD layers (no HD shader set).  Changes:
  MTLS  drop the material shader name and the layer emissive / fresnel fields and their tracks
  GEOS  drop lod index + name, tangents (TANG); rebuild GNDX / MTGC / MATS from the 4-bone SKIN weights.
        1.24 averages the bones of a vertex group equally, so each weight is kept to 1/8 by listing a bone several
        times - itself plus static child "clone" bones (added at the end of BONE; the ids of the other nodes, their
        parents and PIVT move up to match).  Without this a vertex with 2% on a second bone moved 50% with it.
  BPOS, FAFX, CORN chunks are dropped (CORN only when it would not shift node ids - else the model is refused)
  SEQS  listed in time order, the per-sequence extents of every geoset moved to match (sort_sequences)
Everything else is copied byte for byte.
"""
import math
import struct


class Unsupported(Exception):
    pass


def _chunks(b):
    pos = 4
    while pos + 8 <= len(b):
        tag = b[pos:pos + 4]
        size = struct.unpack_from('<I', b, pos + 4)[0]
        yield tag, b[pos + 8:pos + 8 + size]
        pos += 8 + size


def _chunk(tag, body):
    return tag + struct.pack('<I', len(body)) + body


def _materials(body, ver):
    out = b''
    p = 0
    while p < len(body):
        inc, prio, flags = struct.unpack_from('<III', body, p)
        q = p + 12
        if ver > 800:
            shader = body[q:q + 80].split(b'\0')[0]
            if shader:
                raise Unsupported('HD shader material: %r' % shader)
            q += 80
        assert body[q:q + 4] == b'LAYS'
        n = struct.unpack_from('<I', body, q + 4)[0]
        q += 8
        lays = b''
        for _ in range(n):
            linc = struct.unpack_from('<I', body, q)[0]
            fixed = body[q + 4:q + 28]                        # filter, shading, texture, tex anim, coord id, alpha
            t = q + 28 + (4 if ver > 800 else 0) + (20 if ver > 900 else 0)
            tracks = b''
            while t < q + linc:
                tg = body[t:t + 4]
                cnt, it = struct.unpack_from('<II', body, t + 4)
                vs = 12 if tg == b'KFC3' else 4
                ln = 16 + cnt * (4 + vs * (1 if it < 2 else 3))
                if tg in (b'KMTF', b'KMTA'):
                    tracks += body[t:t + ln]
                t += ln
            assert t == q + linc
            lay = fixed + tracks
            lays += struct.pack('<I', 4 + len(lay)) + lay
            q += linc
        assert q == p + inc
        m = struct.pack('<II', prio, flags) + b'LAYS' + struct.pack('<I', n) + lays
        out += struct.pack('<I', 4 + len(m)) + m
        p += inc
    return out


def _groups(skin, mats, nv):
    """vertex groups from SKIN (4 bone indices into MATS + 4 weights per vertex), every kept bone counting equally
    (the fallback when the weighted groups below cannot be built)"""
    for keep, cut in ((4, 40), (3, 64), (2, 96), (1, 0)):
        groups, index, gndx = [], {}, []
        for v in range(nv):
            bones = skin[8 * v:8 * v + 4]
            wts = skin[8 * v + 4:8 * v + 8]
            pick = sorted(((w, bones[k]) for k, w in enumerate(wts) if w > cut), reverse=True)[:keep]
            if not pick:
                pick = [(0, bones[max(range(4), key=lambda k: wts[k])])]
            key = tuple(sorted(mats[bn] for _, bn in pick))
            if key not in index:
                index[key] = len(groups)
                groups.append(key)
            gndx.append(index[key])
        if len(groups) <= 255:
            return groups, gndx
    raise Unsupported('too many vertex groups')


GEO_TAGS = ((b'VRTX', 12), (b'NRMS', 12), (b'PTYP', 4), (b'PCNT', 4), (b'PVTX', 2), (b'GNDX', 1), (b'MTGC', 4),
            (b'MATS', 4))
NODE_CHUNKS = (b'BONE', b'LITE', b'HELP', b'ATCH', b'PREM', b'PRE2', b'RIBB', b'EVTS', b'CLID')


def _parse_geosets(body, ver):
    """every geoset as a dict: parts {tag: (count, bytes)}, head, ext, uv, skin (None before 900)"""
    out = []
    p = 0
    while p < len(body):
        gs = struct.unpack_from('<I', body, p)[0]
        q = p + 4
        parts = {}

        def take(tag, size):
            nonlocal q
            assert body[q:q + 4] == tag, (tag, body[q:q + 4])
            n = struct.unpack_from('<I', body, q + 4)[0]
            parts[tag] = (n, body[q + 8:q + 8 + n * size])
            q += 8 + n * size

        for tag, size in GEO_TAGS:
            take(tag, size)
        head = body[q:q + 12]                                   # material id, selection group, selection flags
        q += 12
        if ver > 800:
            q += 4 + 80                                         # lod, lod name
        ne = struct.unpack_from('<I', body, q + 28)[0]
        ext = body[q:q + 32 + 28 * ne]
        q += 32 + 28 * ne
        skin = None
        if ver > 800:
            if body[q:q + 4] == b'TANG':
                take(b'TANG', 16)
            if body[q:q + 4] == b'SKIN':
                take(b'SKIN', 1)
                skin = parts[b'SKIN'][1]
        assert body[q:q + 4] == b'UVAS'
        # Some Reforged exports fill GNDX with 255 placeholders (more than the MTGC groups) and keep the real
        # weights in SKIN only; such a GNDX in a classic model points past the bone groups and crashes the game.
        gndx = parts[b'GNDX'][1]
        stale = not gndx or max(gndx) >= parts[b'MTGC'][0]
        out.append(dict(parts=parts, head=head, ext=ext, uv=body[q:p + gs],
                        skin=skin if stale else None))
        p += gs
    return out


def _build_geoset(g, grp):
    parts = dict(g['parts'])
    if grp is not None:
        groups, gndx = grp
        parts[b'GNDX'] = (len(gndx), bytes(gndx))
        parts[b'MTGC'] = (len(groups), struct.pack('<%dI' % len(groups), *[len(x) for x in groups]))
        flat = [b for x in groups for b in x]
        parts[b'MATS'] = (len(flat), struct.pack('<%dI' % len(flat), *flat))
    out = b''.join(tag + struct.pack('<I', parts[tag][0]) + parts[tag][1] for tag, _ in GEO_TAGS)
    out += g['head'] + g['ext'] + g['uv']
    return struct.pack('<I', 4 + len(out)) + out


def _mats(g):
    return struct.unpack('<%dI' % g['parts'][b'MATS'][0], g['parts'][b'MATS'][1])


def _quantize(skin, v, slots):
    """the 4 SKIN weights of vertex v as {MATS index: count}: the bones' shares of n slots (n <= slots) - the smallest
    n that keeps the weights best (a 1/3 + 1/3 + 1/3 vertex stays 3 bones, a 90/10 one becomes 7 + 1 of 8)"""
    acc = {}
    for k in range(4):
        w = skin[8 * v + 4 + k]
        if w:
            acc[skin[8 * v + k]] = acc.get(skin[8 * v + k], 0) + w
    if not acc:
        return {skin[8 * v]: 1}
    tot = float(sum(acc.values()))
    share = {b: w / tot for b, w in acc.items()}
    best = None
    for n in range(1, slots + 1):
        raw = [(s * n, b) for b, s in share.items()]
        cnt = {b: int(x) for x, b in raw}
        for x, b in sorted(raw, key=lambda t: t[0] - int(t[0]), reverse=True)[:n - sum(cnt.values())]:
            cnt[b] += 1
        err = sum(abs(s - cnt[b] / float(n)) for b, s in share.items())
        if best is None or err < best[0] - 0.01:
            best = (err, {b: c for b, c in cnt.items() if c > 0})
    return best[1]


def _weighted(geos, nb, slots):
    """vertex groups that keep the SKIN weights: 1.24 averages the bones of a group equally, so a bone that carries
    c / n of a vertex is listed c times - itself and c - 1 static child copies ("clone" bones, no keys, which move
    exactly like it).  This is how the working WoW ports for 1.24 are built.  Returns ([per geoset (groups, gndx) or
    None], [parent bone of every clone]) or None when a geoset would need more than 256 groups."""
    need = {}
    per = []
    for g in geos:
        if g['skin'] is None:
            per.append(None)
            continue
        mats = _mats(g)
        for s in sorted({min(slots, x) for x in (slots, 6, 5, 4, 3, 2, 1)}, reverse=True):
            counts = []
            for v in range(g['parts'][b'VRTX'][0]):
                q = {}
                for b, c in _quantize(g['skin'], v, s).items():
                    q[mats[b]] = q.get(mats[b], 0) + c
                counts.append(q)
            if len({tuple(sorted(q.items())) for q in counts}) <= 256:     # GNDX is one byte per vertex
                break
        else:
            return None
        for q in counts:
            for node, c in q.items():
                need[node] = max(need.get(node, 1), c)
        per.append(counts)
    clone_id, clones = {}, []
    for node in sorted(need):
        for j in range(1, need[node]):
            clone_id[(node, j)] = nb + len(clones)
            clones.append(node)
    out = []
    for counts in per:
        if counts is None:
            out.append(None)
            continue
        groups, index, gndx = [], {}, []
        for q in counts:
            key = tuple(sorted(n for node, c in q.items()
                               for n in [node] + [clone_id[(node, j)] for j in range(1, c)]))
            if key not in index:
                index[key] = len(groups)
                groups.append(key)
            gndx.append(index[key])
        if len(groups) > 256:
            return None
        out.append((groups, gndx))
    return out, clones


def _node_offsets(tag, body):
    """offsets of the Node header of every record of a node chunk"""
    out = []
    p = 0
    while p < len(body):
        if tag in (b'LITE', b'ATCH', b'PREM', b'PRE2', b'RIBB'):
            out.append(p + 4)
            p += struct.unpack_from('<I', body, p)[0]
            continue
        out.append(p)
        q = p + struct.unpack_from('<I', body, p)[0]
        if tag == b'BONE':
            q += 8                                              # geoset id, geoset animation id
        elif tag == b'EVTS':
            if body[q:q + 4] == b'KEVT':
                q += 12 + 4 * struct.unpack_from('<I', body, q + 4)[0]
        elif tag == b'CLID':
            typ = struct.unpack_from('<I', body, q)[0]
            q += 4 + (12 if typ == 2 else 24) + (4 if typ in (2, 3) else 0)
        p = q
    if p != len(body):
        raise Unsupported('cannot walk the %s chunk' % tag.decode('latin1'))
    return out


def _shift_nodes(tag, body, nb, nc):
    """node ids (and parents) from nb up move nc places to make room for the clone bones"""
    b = bytearray(body)
    for o in _node_offsets(tag, body):
        oid, par = struct.unpack_from('<ii', b, o + 84)
        if oid >= nb:
            struct.pack_into('<i', b, o + 84, oid + nc)
        if par >= nb:
            struct.pack_into('<i', b, o + 88, par + nc)
    return bytes(b)


def _bones_with_clones(body, nb, clones):
    names = {}
    for o in _node_offsets(b'BONE', body):
        names[struct.unpack_from('<i', body, o + 84)[0]] = body[o + 4:o + 84].split(b'\0')[0]
    out = _shift_nodes(b'BONE', body, nb, len(clones))
    for k, parent in enumerate(clones):
        nm = names[parent][:64] + b'_w%d' % k
        out += (struct.pack('<I', 96) + nm + bytes(80 - len(nm)) + struct.pack('<iiI', nb + k, parent, 0x100)
                + struct.pack('<ii', -1, -1))
    return out


def _reorder_extents(body, order):
    """GEOS of a version-800 model with the sequence extents of every geoset put in the new sequence order (a geoset
    whose extent count is not the sequence count is copied as it is)"""
    out = b''
    for g in _parse_geosets(body, 800):
        ext = g['ext']
        if struct.unpack_from('<I', ext, 28)[0] == len(order):
            ext = ext[:32] + b''.join(ext[32 + 28 * i:60 + 28 * i] for i in order)
        out += _build_geoset(dict(g, ext=ext), None)
    return out


def sort_sequences(data):
    """a version-800 model with its sequences listed in time order (by interval start; the extents every geoset keeps
    per sequence move with them).  Reforged files need not be in order: the soul models of heroes12.py listed Attack
    after Stand Channel, which starts later, and the user saw the souls fight without moving in the 1.31 game, while
    every model that animates in the maps lists its sequences in time order.  Unchanged bytes when already sorted."""
    if data[:4] != b'MDLX':
        raise Unsupported('not an MDX file')
    chunks = list(_chunks(data))
    body_of = dict(chunks)
    if struct.unpack('<I', body_of.get(b'VERS', bytes(4)))[0] != 800:
        raise Unsupported('sort_sequences needs a version-800 model')
    seqs = body_of.get(b'SEQS', b'')
    recs = [seqs[i:i + 132] for i in range(0, len(seqs), 132)]
    order = sorted(range(len(recs)), key=lambda i: (struct.unpack_from('<II', recs[i], 80), i))
    if order == list(range(len(recs))):
        return data
    out = b'MDLX'
    for tag, body in chunks:
        if tag == b'SEQS':
            body = b''.join(recs[i] for i in order)
        elif tag == b'GEOS':
            body = _reorder_extents(body, order)
        out += _chunk(tag, body)
    return out


def downgrade(data, slots=8):
    """returns version-800 bytes (unchanged if the model already is 800), sequences in time order (sort_sequences).
    The SKIN weights are kept to 1/slots with clone bones (see _weighted); slots=0 averages the main bones of each
    vertex equally instead."""
    if data[:4] != b'MDLX':
        raise Unsupported('not an MDX file')
    chunks = list(_chunks(data))
    ver = next((struct.unpack('<I', body)[0] for tag, body in chunks if tag == b'VERS'), None)
    if ver == 800:
        return data
    if ver not in (900, 1000):
        raise Unsupported('version %s' % ver)
    if any(tag == b'CORN' for tag, _ in chunks):
        raise Unsupported('popcorn emitters')
    body_of = dict(chunks)
    bone = body_of.get(b'BONE', b'')
    bone_ids = [struct.unpack_from('<i', bone, o + 84)[0] for o in _node_offsets(b'BONE', bone)] if bone else []
    nb = len(bone_ids)
    others = [struct.unpack_from('<i', body_of[t], o + 84)[0] for t in NODE_CHUNKS[1:] if t in body_of
              for o in _node_offsets(t, body_of[t])]
    geos = _parse_geosets(body_of[b'GEOS'], ver) if b'GEOS' in body_of else []
    plan = None
    if slots and bone_ids == list(range(nb)) and all(i >= nb for i in others):
        plan = _weighted(geos, nb, slots)
    if plan:
        grps, clones = plan
    else:
        grps = [None if g['skin'] is None else _groups(g['skin'], _mats(g), g['parts'][b'VRTX'][0]) for g in geos]
        clones = []
    nc = len(clones)
    out = b'MDLX'
    for tag, body in chunks:
        if tag == b'VERS':
            out += _chunk(tag, struct.pack('<I', 800))
        elif tag == b'MTLS':
            out += _chunk(tag, _materials(body, ver))
        elif tag == b'GEOS':
            out += _chunk(tag, b''.join(_build_geoset(g, grp) for g, grp in zip(geos, grps)))
        elif tag in (b'BPOS', b'FAFX'):
            continue
        elif nc and tag == b'BONE':
            out += _chunk(tag, _bones_with_clones(body, nb, clones))
        elif nc and tag in NODE_CHUNKS:
            out += _chunk(tag, _shift_nodes(tag, body, nb, nc))
        elif nc and tag == b'PIVT':
            piv = [body[12 * i:12 * i + 12] for i in range(len(body) // 12)]
            out += _chunk(tag, b''.join(piv[:nb] + [piv[p] for p in clones] + piv[nb:]))
        else:
            out += _chunk(tag, body)
    return sort_sequences(out)
