import struct, sys, collections
sys.path.insert(0,'.')
from mpq import MPQ

def parse_doo(d):
    p = 0
    magic = d[:4]; ver, sub, n = struct.unpack_from('<iii', d, 4); p = 16
    docs = []
    for _ in range(n):
        did = d[p:p+4].decode('latin1'); p += 4
        var, = struct.unpack_from('<i', d, p); p += 4
        x, y, z, ang, sx, sy, sz = struct.unpack_from('<7f', d, p); p += 28
        flags, life = d[p], d[p+1]; p += 2
        extra = []
        if ver >= 8:
            tbl, = struct.unpack_from('<i', d, p); p += 4
            nsets, = struct.unpack_from('<i', d, p); p += 4
            for _ in range(nsets):
                ni, = struct.unpack_from('<i', d, p); p += 4
                for _ in range(ni):
                    extra.append((d[p:p+4], struct.unpack_from('<i', d, p+4)[0])); p += 8
        else:
            tbl = None
        cn, = struct.unpack_from('<i', d, p); p += 4
        docs.append(dict(id=did, var=var, x=x, y=y, z=z, ang=ang, sc=(sx, sy, sz), flags=flags, life=life, tbl=tbl, extra=extra, cn=cn))
    sv, ns = struct.unpack_from('<ii', d, p); p += 8
    specials = []
    for _ in range(ns):
        sid = d[p:p+4].decode('latin1'); z, x, y = struct.unpack_from('<iii', d, p+4); p += 16
        specials.append((sid, z, x, y))
    return dict(magic=magic, ver=ver, sub=sub, doodads=docs, sv=sv, specials=specials, end=(p, len(d)))

if __name__ == '__main__':
    q = MPQ(sys.argv[1]); d = q.read('war3map.doo')
    o = parse_doo(d)
    print({k: v for k, v in o.items() if k not in ('doodads', 'specials')}, 'n', len(o['doodads']), 'specials', len(o['specials']))
    c = collections.Counter(x['id'] for x in o['doodads'])
    print(c.most_common(30))
    print('flags', collections.Counter(x['flags'] for x in o['doodads']), 'life', collections.Counter(x['life'] for x in o['doodads']).most_common(4))
    print('tbl', collections.Counter(x['tbl'] for x in o['doodads']).most_common(3))
    for x in o['doodads'][:3]: print(x)
    print(o['specials'][:3])
