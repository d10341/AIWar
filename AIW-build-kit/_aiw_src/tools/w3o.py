"""Parse / write the level-less object files war3map.w3u (units) and war3map.w3t (items), lossless.

Same container as war3map.w3a (see w3a.py), but a mod has no level / data-pointer pair:
    mod = char[4] field, int type (0 int, 1 real, 2 unreal, 3 string), value, char[4] end

parse(d) -> {id: {'base': original id, 'table': 0|1, 'mods': [[fid, type, value, end], ...]}, '_order': [ids]}
write(recs) -> bytes          (parse -> write is byte-for-byte for every map in this repo)
new_object(recs, oid, base, mods)   add a custom object;  mods = [(fid, type, value), ...]
set_field(recs, oid, fid, type, value)   replace one field (or append it if the record has none)
"""
import struct


def _val(d, pos, t):
    if t == 0:
        return struct.unpack_from('<i', d, pos)[0], pos + 4
    if t in (1, 2):
        return struct.unpack_from('<f', d, pos)[0], pos + 4
    e = d.index(b'\0', pos)
    return d[pos:e].decode('utf-8', 'replace'), e + 1


def parse(d):
    pos = 4
    out = {}
    order = []
    for table in range(2):
        n = struct.unpack_from('<I', d, pos)[0]
        pos += 4
        for _ in range(n):
            orig = d[pos:pos + 4].decode('latin-1')
            new = d[pos + 4:pos + 8].decode('latin-1')
            pos += 8
            nm = struct.unpack_from('<I', d, pos)[0]
            pos += 4
            mods = []
            for _ in range(nm):
                fid = d[pos:pos + 4].decode('latin-1')
                t = struct.unpack_from('<I', d, pos + 4)[0]
                pos += 8
                v, pos = _val(d, pos, t)
                end = d[pos:pos + 4]
                pos += 4
                mods.append([fid, t, v, end])
            oid = new if new != '\0\0\0\0' else orig
            out[oid] = {'base': orig, 'table': table, 'mods': mods}
            order.append(oid)
    out['_order'] = order
    assert pos == len(d), (pos, len(d))
    return out


def new_object(recs, oid, base, mods):
    """add a custom object; mods = [(fid, type, value), ...]"""
    assert oid not in recs, oid
    e = oid.encode('latin-1')
    recs[oid] = {'base': base, 'table': 1, 'mods': [[f, t, v, e] for f, t, v in mods]}
    recs['_order'].append(oid)


def set_field(recs, oid, fid, typ, value):
    """replace the value of one field of an existing object, or append the field if it is not there yet"""
    r = recs[oid]
    end = r['mods'][0][3] if r['mods'] else oid.encode('latin-1')
    for m in r['mods']:
        if m[0] == fid:
            m[1], m[2] = typ, value
            return
    r['mods'].append([fid, typ, value, end])


def write(recs):
    tabs = [[], []]
    for oid in recs['_order']:
        tabs[recs[oid]['table']].append(oid)
    b = struct.pack('<I', 2)
    for t in range(2):
        b += struct.pack('<I', len(tabs[t]))
        for oid in tabs[t]:
            r = recs[oid]
            if t == 0:
                b += r['base'].encode('latin-1') + b'\0\0\0\0'
            else:
                b += r['base'].encode('latin-1') + oid.encode('latin-1')
            b += struct.pack('<I', len(r['mods']))
            for m in r['mods']:
                fid, ty, v = m[:3]
                end = m[3] if len(m) > 3 else oid.encode('latin-1')
                b += fid.encode('latin-1') + struct.pack('<I', ty)
                if ty == 0:
                    b += struct.pack('<i', v)
                elif ty in (1, 2):
                    b += struct.pack('<f', v)
                else:
                    b += v.encode('utf-8') + b'\0'
                b += end
    return b
