import struct, sys, os, collections
sys.path.insert(0,'.')
from mpq import MPQ

def parse_w3e(d):
    p = 0
    magic = d[:4]; ver = struct.unpack_from('<i', d, 4)[0]; tile = chr(d[8]); custom = struct.unpack_from('<i', d, 9)[0]
    p = 13
    ng = struct.unpack_from('<i', d, p)[0]; p += 4
    ground = [d[p+4*i:p+4*i+4].decode() for i in range(ng)]; p += 4*ng
    nc = struct.unpack_from('<i', d, p)[0]; p += 4
    cliff = [d[p+4*i:p+4*i+4].decode() for i in range(nc)]; p += 4*nc
    w, h = struct.unpack_from('<ii', d, p); p += 8
    ox, oy = struct.unpack_from('<ff', d, p); p += 8
    pts = []
    for i in range(w*h):
        gh, wl, b4, b5, b6 = struct.unpack_from('<hhBBB', d, p); p += 7
        pts.append((gh, wl, b4, b5, b6))
    return dict(magic=magic, ver=ver, tile=tile, custom=custom, ground=ground, cliff=cliff, w=w, h=h, ox=ox, oy=oy, pts=pts, end=(p, len(d)))

if __name__ == '__main__':
    f = sys.argv[1]
    q = MPQ(f); d = q.read('war3map.w3e')
    o = parse_w3e(d)
    print({k: v for k, v in o.items() if k != 'pts'})
    pts = o['pts']; w = o['w']; h = o['h']
    print('b4 low nibble (tex) counts', collections.Counter(p[2] & 15 for p in pts))
    print('b4 high nibble (flags) counts', collections.Counter(p[2] >> 4 for p in pts))
    print('b5 (details) counts', sorted(collections.Counter(p[3] for p in pts).items())[:40])
    print('b6 low (layer) counts', collections.Counter(p[4] & 15 for p in pts))
    print('b6 high (cliff tex) counts', collections.Counter(p[4] >> 4 for p in pts))
    print('water word high bits', collections.Counter(p[1] >> 14 for p in pts))
    print('gh range', min(p[0] for p in pts), max(p[0] for p in pts))
    print('water low range', min(p[1] & 0x3FFF for p in pts), max(p[1] & 0x3FFF for p in pts))
    # print a row near the centre
    mid = h//2
    print('row', mid, [(pts[mid*w+x][0], pts[mid*w+x][1], pts[mid*w+x][2], pts[mid*w+x][3], pts[mid*w+x][4]) for x in range(0, 12)])
