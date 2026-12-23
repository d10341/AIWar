"""Down-convert an MDX 900/1000 model (Reforged editor format) to version 800, the only one Warcraft III 1.24 reads.

Supported: models whose materials are plain SD layers (no HD shader set).  Changes:
  MTLS  drop the material shader name and the layer emissive / fresnel fields and their tracks
  GEOS  drop lod index + name, tangents (TANG); rebuild GNDX / MTGC / MATS from the 4-bone SKIN weights.
        1.24 averages the bones of a vertex group equally, so each weight is kept to 1/8 by listing a bone several
        times - itself plus static child "clone" bones (added at the end of BONE; the ids of the other nodes, their
        parents and PIVT move up to match).  Without this a vertex with 2% on a second bone moved 50% with it.
  BPOS, FAFX, CORN chunks are dropped (CORN only when it would not shift node ids - else the model is refused)
  SEQS  listed in time order, the per-sequence extents of every geoset moved to match (sort_sequences)
  LITE  drop the shadow intensity (mend, which also puts right what authors and exporters left broken)
Everything else is copied byte for byte.
"""
import math
import struct


class Unsupported(Exception):
    pass


def _chunks(b):
    """(tag, body) of every chunk.  A size that runs past the end of the file means the walk has lost its way: it used
    to be cut to the file and written back so, which broke a broken effect further (Supernova Pulse, see mend)."""
    pos = 4
    while pos + 8 <= len(b):
        tag = b[pos:pos + 4]
        size = struct.unpack_from('<I', b, pos + 4)[0]
        if pos + 8 + size > len(b):
            raise Unsupported('chunk %r at byte %d ends past the file (sizes that do not add up?)' % (tag, pos))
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


# ------------------------------------------------------------------------------------------------------ tracks
# value size of every animated track a version-800 model holds
TRACK_SIZE = {b'KGTR': 12, b'KGRT': 16, b'KGSC': 12, b'KGAO': 4, b'KGAC': 12, b'KMTA': 4, b'KMTF': 4, b'KTAT': 12,
              b'KTAR': 16, b'KTAS': 12, b'KATV': 4, b'KLAS': 4, b'KLAE': 4, b'KLAC': 12, b'KLAI': 4, b'KLBI': 4,
              b'KLBC': 12, b'KLAV': 4, b'KPEE': 4, b'KPEG': 4, b'KPLN': 4, b'KPLT': 4, b'KPEL': 4, b'KPES': 4,
              b'KPEV': 4, b'KP2S': 4, b'KP2R': 4, b'KP2L': 4, b'KP2G': 4, b'KP2E': 4, b'KP2N': 4, b'KP2W': 4,
              b'KP2V': 4, b'KRHA': 4, b'KRHB': 4, b'KRAL': 4, b'KRCO': 12, b'KRTX': 4, b'KRVS': 4, b'KCTR': 12,
              b'KTTR': 12, b'KCRL': 4}
# bytes between the node (or the item's size field) and the tracks
_ITEM_FIXED = {b'TXAN': 0, b'GEOA': 24, b'CAMS': 116, b'ATCH': 264, b'LITE': 44, b'PREM': 284, b'PRE2': 171,
               b'RIBB': 52}


def _track_list(body, p, end):
    out = []
    while p < end:
        tg = body[p:p + 4]
        if tg not in TRACK_SIZE:
            raise Unsupported('unknown track %r' % tg)
        cnt, it = struct.unpack_from('<II', body, p + 4)
        ln = 16 + cnt * (4 + TRACK_SIZE[tg] * (1 if it < 2 else 3))
        out.append((tg, body[p:p + ln]))
        p += ln
    if p != end:
        raise Unsupported('track sizes do not add up')
    return out


def _node_edit(body, p, fn):
    inc = struct.unpack_from('<I', body, p)[0]
    tracks = b''.join(fn(tg, raw) for tg, raw in _track_list(body, p + 96, p + inc))
    return struct.pack('<I', 96 + len(tracks)) + body[p + 4:p + 96] + tracks, p + inc


def edit_tracks(data, fn, events=None):
    """a version-800 model with every animated track (bones, helpers, attachments, lights, emitters, ribbons,
    cameras, layers, texture and geoset animations) passed through fn(tag, track bytes) -> track bytes, and every
    event object's KEVT frames through events(frames, global sequence id) -> frames.  fn = identity gives the same
    bytes back.  Unsupported for a layout it does not know."""
    if struct.unpack('<I', dict(_chunks(data)).get(b'VERS', bytes(4)))[0] != 800:
        raise Unsupported('edit_tracks needs a version-800 model')
    out = b'MDLX'
    for tag, body in _chunks(data):
        nb, p = b'', 0
        if tag == b'MTLS':
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                q = p + 12
                if body[q:q + 4] != b'LAYS':
                    raise Unsupported('material without LAYS')
                n = struct.unpack_from('<I', body, q + 4)[0]
                q += 8
                lays = b''
                for _ in range(n):
                    linc = struct.unpack_from('<I', body, q)[0]
                    tr = b''.join(fn(tg, raw) for tg, raw in _track_list(body, q + 28, q + linc))
                    lays += struct.pack('<I', 28 + len(tr)) + body[q + 4:q + 28] + tr
                    q += linc
                if q != p + inc:
                    raise Unsupported('material size')
                m = body[p + 4:p + 12] + b'LAYS' + struct.pack('<I', n) + lays
                nb += struct.pack('<I', 4 + len(m)) + m
                p += inc
        elif tag in (b'TXAN', b'GEOA', b'CAMS'):
            fixed = _ITEM_FIXED[tag]
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                tr = b''.join(fn(tg, raw) for tg, raw in _track_list(body, p + 4 + fixed, p + inc))
                nb += struct.pack('<I', 4 + fixed + len(tr)) + body[p + 4:p + 4 + fixed] + tr
                p += inc
        elif tag in (b'BONE', b'HELP'):
            while p < len(body):
                node, p = _node_edit(body, p, fn)
                if tag == b'BONE':
                    node += body[p:p + 8]
                    p += 8
                nb += node
        elif tag in (b'ATCH', b'LITE', b'PREM', b'PRE2', b'RIBB'):
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                node, q = _node_edit(body, p + 4, fn)
                fixed = _ITEM_FIXED[tag]
                if tag == b'LITE' and q + fixed < p + inc and body[q + fixed:q + fixed + 4] not in TRACK_SIZE:
                    fixed += 4                          # a light downgrade() copied from 900+ keeps its shadow intensity
                tr = b''.join(fn(tg, raw) for tg, raw in _track_list(body, q + fixed, p + inc))
                item = node + body[q:q + fixed] + tr
                nb += struct.pack('<I', 4 + len(item)) + item
                p += inc
        elif tag == b'EVTS':
            while p < len(body):
                node, p = _node_edit(body, p, fn)
                if body[p:p + 4] == b'KEVT':
                    cnt, gs = struct.unpack_from('<Ii', body, p + 4)
                    frames = list(struct.unpack_from('<%di' % cnt, body, p + 12))     # signed: some say -100
                    p += 12 + 4 * cnt
                    if events is not None:
                        frames = events(frames, gs)
                    node += b'KEVT' + struct.pack('<Ii', len(frames), gs) + struct.pack('<%di' % len(frames), *frames)
                nb += node
        else:
            nb = body
        out += _chunk(tag, nb)
    return out


def _last_frame(data):
    top = [0]

    def see(tg, raw):
        cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
        rec = 4 + TRACK_SIZE[tg] * (1 if it < 2 else 3)
        for i in range(cnt):
            top[0] = max(top[0], struct.unpack_from('<i', raw, 16 + i * rec)[0])
        return raw

    def ev(frames, gs):
        if frames:
            top[0] = max(top[0], max(frames))
        return frames
    edit_tracks(data, see, ev)
    return top[0]


def retime(data, decay=()):
    """a version-800 model whose sequences each own their stretch of the timeline.  The 1.31 game finds a sequence's
    keys by walking forward through each track, sequence by sequence in time order, so a sequence that starts
    inside (or at the end of) one listed before it finds none and shows the bind pose: the Highborne Archer
    (Reforged) stood and shot in a T-pose in its Stand 5, Stand Hit 1 and Attack 2, which share Stand 1's and
    Attack 1's frames (test 3, 2026-12-22); Decay sequences laid over Death's last frame did the same.  Such a
    sequence gets a copy of its keys (every track and event) after the last frame of the model.  Keys listed out of
    time order (a Nightborne building had a Birth key after its Death ones) are sorted for the same reason.
    decay: names (units: Decay Flesh, Decay Bone; buildings: Decay) added when the model has a Death sequence and no
    Decay one, each holding Death's last pose on a stretch of its own (the game plays them while a corpse or ruin
    decays; without them it showed the bind pose).  Unchanged bytes when there is nothing to do."""
    chunks = list(_chunks(data))
    body_of = dict(chunks)
    if struct.unpack('<I', body_of.get(b'VERS', bytes(4)))[0] != 800:
        raise Unsupported('retime needs a version-800 model')
    seqs = body_of.get(b'SEQS', b'')
    recs = [bytearray(seqs[i:i + 132]) for i in range(0, len(seqs), 132)]
    low = [bytes(r[:80]).split(b'\0')[0].decode('latin1').lower() for r in recs]
    iv = [struct.unpack_from('<II', r, 80) for r in recs]
    order = sorted(range(len(recs)), key=lambda i: (iv[i], i))
    moves, end = [], -1
    for i in order:
        s, e = iv[i]
        if s <= end:
            moves.append(i)
        else:
            end = max(end, e)
    deaths = [i for i in order if low[i].startswith('death')]
    add = list(decay) if decay and deaths and not any('decay' in n for n in low) else []
    at = max(_last_frame(data), max(e for s, e in iv) if iv else 0) + 1000 if moves or add else 0
    spans = []                                          # (from, to, new start, copy every key / hold the last one)
    for i in moves:
        s, e = iv[i]
        spans.append((s, e, at, True))
        struct.pack_into('<II', recs[i], 80, at, at + e - s)
        at += e - s + 1000
    extra = []
    if add:
        di = deaths[0]
        s, e = struct.unpack_from('<II', recs[di], 80)       # after a move, Death's keys are at its new place
        for name in add:
            spans.append((s, e, at, False))
            extra.append(name.encode('latin1').ljust(80, b'\0') + struct.pack('<II', at, at + 100)
                         + bytes(recs[di][88:92]) + struct.pack('<I', 1) + bytes(recs[di][96:132]))
            at += 1100

    def fn(tg, raw):
        cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
        if not cnt:
            return raw
        rec = 4 + TRACK_SIZE[tg] * (1 if it < 2 else 3)
        keys = [raw[16 + k * rec:16 + (k + 1) * rec] for k in range(cnt)]
        frame = lambda k: struct.unpack_from('<i', k, 0)[0]
        new = []
        for s, e, to, copy in (spans if gs < 0 else ()):
            inside = [k for k in keys if s <= frame(k) <= e]
            if copy:
                new += [struct.pack('<i', frame(k) - s + to) + k[4:] for k in inside]
            elif inside:                                # one key: the pose holds without interpolation
                new.append(struct.pack('<i', to) + inside[-1][4:])
        allk = sorted(keys + new, key=frame)            # keys out of time order are missed by the same walk
        if allk == keys:
            return raw
        return raw[:4] + struct.pack('<IIi', len(allk), it, gs) + b''.join(allk)

    def ev(frames, gs):
        if gs >= 0:
            return frames
        new = [f - s + to for s, e, to, copy in spans if copy for f in frames if s <= f <= e]
        return sorted(frames + new) if new else frames

    d = edit_tracks(data, fn, ev)
    out = b'MDLX'
    for tag, body in _chunks(d):
        if tag == b'SEQS':
            body = b''.join(bytes(r) for r in recs) + b''.join(extra)
        elif tag == b'GEOS' and extra:
            geos = b''
            for g in _parse_geosets(body, 800):
                ext = g['ext']
                ne = struct.unpack_from('<I', ext, 28)[0]
                if ne == len(recs):
                    one = ext[32 + 28 * deaths[0]:60 + 28 * deaths[0]]
                    ext = ext[:28] + struct.pack('<I', ne + len(extra)) + ext[32:] + one * len(extra)
                geos += _build_geoset(dict(g, ext=ext), None)
            body = geos
        out += _chunk(tag, body)
    return sort_sequences(out)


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
    return mend(sort_sequences(out))


# ------------------------------------------------------------------------------------------------------ mending
def _mend_sizes(data):
    """tracks that stand behind the end of their light, emitter ... (its size and the chunk's leave them out) taken in"""
    out, p, grown = [], 4, False
    while p + 8 <= len(data):
        tag, n = data[p:p + 4], struct.unpack_from('<I', data, p + 4)[0]
        if tag in TRACK_SIZE and out:
            it = struct.unpack_from('<I', data, p + 8)[0]
            ln = 16 + n * (4 + TRACK_SIZE[tag] * (1 if it < 2 else 3))
            owner, body = out[-1]
            if owner not in _ITEM_FIXED or p + ln > len(data):
                raise Unsupported('track %r outside of its chunk' % tag)
            q = last = 0
            while q < len(body):
                last = q
                q += struct.unpack_from('<I', body, q)[0]
            struct.pack_into('<I', body, last, struct.unpack_from('<I', body, last)[0] + ln)
            body += data[p:p + ln]
            p, grown = p + ln, True
            continue
        if p + 8 + n > len(data):
            raise Unsupported('chunk %r at byte %d ends past the file' % (tag, p))
        out.append((tag, bytearray(data[p + 8:p + 8 + n])))
        p += 8 + n
    return b'MDLX' + b''.join(_chunk(t, bytes(b)) for t, b in out) if grown else data


def _mend_lights(data):
    """lights without the shadow intensity (4 bytes in front of their tracks) that Reforged writes"""
    out = b'MDLX'
    for tag, body in _chunks(data):
        if tag == b'LITE':
            nb, p = b'', 0
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                q = p + 4 + struct.unpack_from('<I', body, p + 4)[0] + _ITEM_FIXED[tag]
                item = body[p:p + inc]
                if q + 4 <= p + inc and body[q:q + 4] not in TRACK_SIZE:
                    item = struct.pack('<I', inc - 4) + body[p + 4:q] + body[q + 4:p + inc]
                nb += item
                p += inc
            body = nb
        out += _chunk(tag, body)
    return out


def _mend_loops(data):
    """a global sequence of its own, as long as the last key, for every one that tracks name and the model lacks"""
    ch = dict(_chunks(data))
    have = len(ch.get(b'GLBS', b'')) // 4
    last = {}

    def see(tg, raw):
        cnt, it, gs = struct.unpack_from('<IIi', raw, 4)
        if gs >= have and cnt:
            rec = 4 + TRACK_SIZE[tg] * (1 if it < 2 else 3)
            last[gs] = max(last.get(gs, 0), struct.unpack_from('<i', raw, 16 + (cnt - 1) * rec)[0])
        return raw

    def see_ev(frames, gs):
        if gs >= have and frames:
            last[gs] = max(last.get(gs, 0), max(frames))
        return frames
    edit_tracks(data, see, see_ev)
    if not last:
        return data
    if any(v <= 0 for v in last.values()):
        raise Unsupported('a missing global sequence without a length')
    num = {gs: have + k for k, gs in enumerate(sorted(last))}
    d = edit_tracks(data, lambda tg, raw: raw[:12] + struct.pack('<i', num[struct.unpack_from('<i', raw, 12)[0]]) + raw[16:]
                    if struct.unpack_from('<i', raw, 12)[0] in num else raw)
    more = struct.pack('<%dI' % len(last), *[last[gs] for gs in sorted(last)])
    out, done = b'MDLX', False
    for tag, body in _chunks(d):
        if tag == b'GLBS':
            body, done = body + more, True
        elif not done and tag not in (b'VERS', b'MODL', b'SEQS'):
            out, done = out + _chunk(b'GLBS', more), True
        out += _chunk(tag, body)
    return out


def _mend_ids(data):
    """node ids without gaps (0 .. nodes - 1): parents, vertex groups and pivots follow"""
    ch = dict(_chunks(data))
    ids = [struct.unpack_from('<i', ch[t], o + 84)[0] for t in NODE_CHUNKS if t in ch for o in _node_offsets(t, ch[t])]
    if sorted(ids) == list(range(len(ids))):
        return data
    if len(set(ids)) != len(ids):
        raise Unsupported('a node id given twice')
    new = {old: k for k, old in enumerate(sorted(ids))}
    out = b'MDLX'
    for tag, body in _chunks(data):
        if tag in NODE_CHUNKS:
            b = bytearray(body)
            for o in _node_offsets(tag, body):
                oid, par = struct.unpack_from('<ii', b, o + 84)
                if par >= 0 and par not in new:
                    raise Unsupported('node %d hangs under node %d, which does not exist' % (oid, par))
                struct.pack_into('<ii', b, o + 84, new[oid], new.get(par, -1))
            body = bytes(b)
        elif tag == b'PIVT':
            piv = [body[i:i + 12] for i in range(0, len(body), 12)]
            if max(new) >= len(piv):
                raise Unsupported('a node without a pivot')
            body = b''.join(piv[old] for old in sorted(new))
        elif tag == b'GEOS':
            nb = b''
            for g in _parse_geosets(body, 800):
                mats = [new[m] for m in _mats(g)]
                g['parts'][b'MATS'] = (len(mats), struct.pack('<%dI' % len(mats), *mats))
                nb += _build_geoset(g, None)
            body = nb
        out += _chunk(tag, body)
    return out


def mend(data):
    """a version-800 model with the slips its author or exporter left in it put right; the same bytes when there are
    none.  The first one crashed the game, twice on 2026-12-23: casting the Highborne Magister's Arcane Explosion loads
    Supernova Pulse, whose light is written 64 bytes too short, so the game took the light's brightness keys for the
    next parts of the model and looked for a parent node numbered at random (184D770 in Warcraft III.exe 1.31.1).
      sizes   tracks behind the end of their light or emitter are taken in (Supernova Pulse)
      lights  the 4 bytes of shadow intensity Reforged adds are dropped (the portrait of Highborne Azshara)
      loops   a global sequence that tracks name and the model lacks is added (three spinning parts of Dimensius)
      ids     a gap in the node ids is closed (the missile of the Arcane Construct)"""
    if data[:4] != b'MDLX':
        raise Unsupported('not an MDX file')
    d = _mend_sizes(data)
    if struct.unpack('<I', dict(_chunks(d)).get(b'VERS', bytes(4)))[0] != 800:
        return data
    for step in (_mend_lights, _mend_loops, _mend_ids):
        d = step(d)
    return d
