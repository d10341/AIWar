"""No mesh of a model may have a list of corners that is too long: the game (1.31) cannot take it in and draws the mesh with the
list of the one before it, so that its gold, coral and shells turn into sheets and beams from anywhere to anywhere.

Found 2027-01-01 on the user's screenshot of the Naga's Eternal Palace: its mesh 5 (52977 corners) drawn with the 33186 corners of
mesh 4 is the picture on the screen, feature by feature. The file was right, every check before this one passed it. Meshes of
33186, 36930 and 38712 corners were drawn well on the same screenshot; MOST stays below all of them.

    longest(data)            the most corners one mesh of an MDX has
    split(data, most=MOST)   the model with such meshes cut into shorter ones (the same triangles, points and animations)

tight.files() does it to every model of a finished map, and mdxstrict.py looks for what is left in one."""
import struct

import mdxsmall as S

MOST = 30000                    # another number needs another VERSION in _aiw_src/tight.py too


def longest(data):
    if data[:4] != b'MDLX':
        return 0
    p, most = 4, 0
    while p + 8 <= len(data):
        tag, size = data[p:p + 4], struct.unpack_from('<I', data, p + 4)[0]
        q, end = p + 8, p + 8 + size
        while tag == b'GEOS' and q < end:
            r = q + 4
            for t, w in S.GEO:                                  # only the counts are read: a map has hundreds of models
                n = struct.unpack_from('<I', data, r + 4)[0]
                if data[r:r + 4] != t:
                    raise ValueError('geoset layout')
                if t == b'PVTX':
                    most = max(most, n)
                    break
                r += 8 + n * w
            q += struct.unpack_from('<I', data, q)[0]
        p = end
    return most


def _cut(g, most):
    """a mesh as several: each keeps the points, the groups of bones and the corners it needs, in their order"""
    n = g[b'PVTX'][0]
    corners = struct.unpack('<%dH' % n, g[b'PVTX'][1])
    parts = -(-n // most)
    size = -(-(n // 3) // parts) * 3
    counts = struct.unpack('<%dI' % g[b'MTGC'][0], g[b'MTGC'][1])
    bones = struct.unpack('<%dI' % g[b'MATS'][0], g[b'MATS'][1])
    groups, at = [], 0
    for k in counts:
        groups.append(bones[at:at + k])
        at += k
    of, out = g[b'GNDX'][1], []
    for a in range(0, n, size):
        part = corners[a:a + size]
        new, old = {}, []                                       # the points of this part, in the order the corners meet them
        for i in part:
            if i not in new:
                new[i] = len(old)
                old.append(i)
        held = sorted({of[i] for i in old})
        put = {k: j for j, k in enumerate(held)}
        flat = [b for k in held for b in groups[k]]
        pick = lambda raw, w: b''.join(raw[w * i:w * i + w] for i in old)
        points = pick(g[b'VRTX'][1], 12)
        xyz = struct.unpack('<%df' % (3 * len(old)), points)
        lo, hi = [min(xyz[k::3]) for k in range(3)], [max(xyz[k::3]) for k in range(3)]
        far = max(x * x + y * y + z * z for x, y, z in zip(xyz[::3], xyz[1::3], xyz[2::3])) ** .5
        q = {b'VRTX': (len(old), points), b'NRMS': (len(old), pick(g[b'NRMS'][1], 12)),
             b'PTYP': (1, struct.pack('<I', 4)), b'PCNT': (1, struct.pack('<I', len(part))),
             b'PVTX': (len(part), struct.pack('<%dH' % len(part), *[new[i] for i in part])),
             b'GNDX': (len(old), bytes(put[of[i]] for i in old)),
             b'MTGC': (len(held), struct.pack('<%dI' % len(held), *[len(groups[k]) for k in held])),
             b'MATS': (len(flat), struct.pack('<%dI' % len(flat), *flat)),
             'mat': g['mat'], 'head': g['head'], 'uv': [pick(u, 8) for u in g['uv']],
             # its own box; those of the sequences stay those of the whole mesh
             'ext': struct.pack('<7f', far, *(lo + hi)) + g['ext'][28:]}
        out.append(q)
    return out


def split(data, most=MOST):
    if data[:4] != b'MDLX' or longest(data) <= most:
        return data
    ch = S._chunks(data)
    first, more, geos = {}, {}, []                              # {old number: new number}, {old number: the numbers of its other parts}
    for t, c in ch:
        if t != b'GEOS':
            continue
        for i, g in enumerate(S.geosets(c)):
            if g[b'PVTX'][0] > most and any(x != 4 for x in struct.unpack('<%dI' % g[b'PTYP'][0], g[b'PTYP'][1])):
                raise ValueError('a long mesh that is not made of triangles')
            parts = _cut(g, most) if g[b'PVTX'][0] > most else [g]
            first[i] = len(geos)
            more[i] = [len(geos) + k for k in range(1, len(parts))]
            geos += parts
    out = []
    for t, c in ch:
        if t == b'GEOS':
            c = b''.join(S._geo_bytes(g) for g in geos)
        elif t == b'GEOA':                                      # what fades a mesh fades every part of it
            p, same, new = 0, [], []
            while p < len(c):
                size = struct.unpack_from('<I', c, p)[0]
                i = struct.unpack_from('<i', c, p + 24)[0]
                e = c[p:p + size]
                same.append(e[:24] + struct.pack('<i', first.get(i, i)) + e[28:])
                new += [e[:24] + struct.pack('<i', k) + e[28:] for k in more.get(i, ())]
                p += size
            c = b''.join(same + new)                            # bones name these by their place: the new ones come last
        elif t == b'BONE':
            b = bytearray(c)
            for p, n, e, q in S._entries(b'BONE', c):           # the mesh a bone moves: -1 when there are several
                i = struct.unpack_from('<i', c, e)[0]
                if i in first:
                    struct.pack_into('<i', b, e, -1 if more[i] else first[i])
            c = bytes(b)
        out.append(t + struct.pack('<I', len(c)) + c)
    return data[:4] + b''.join(out)
