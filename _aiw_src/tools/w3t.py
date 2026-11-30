"""Parse war3map.w3t (item object data): returns {id: {field: value}}"""
import struct
def parse(d, has_levels=False):
    pos = 4
    out = {}
    for table in range(2):
        n = struct.unpack_from('<I', d, pos)[0]; pos += 4
        for _ in range(n):
            orig = d[pos:pos+4].decode('latin-1'); new = d[pos+4:pos+8].decode('latin-1'); pos += 8
            oid = new if new != '\0\0\0\0' else orig
            mods = struct.unpack_from('<I', d, pos)[0]; pos += 4
            rec = {'_base': orig}
            for _ in range(mods):
                fid = d[pos:pos+4].decode('latin-1'); pos += 4
                if has_levels:
                    pos += 8
                t = struct.unpack_from('<I', d, pos)[0]; pos += 4
                if t == 0:
                    v = struct.unpack_from('<i', d, pos)[0]; pos += 4
                elif t in (1, 2):
                    v = struct.unpack_from('<f', d, pos)[0]; pos += 4
                else:
                    e = d.index(b'\0', pos); v = d[pos:e].decode('utf-8', 'replace'); pos = e + 1
                pos += 4
                rec[fid] = v
            out[oid] = rec
    return out
