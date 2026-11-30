import struct, sys, os
sys.path.insert(0,'.')
from mpq import MPQ

class R:
    def __init__(s, d): s.d = d; s.p = 0
    def i32(s):
        v = struct.unpack_from('<i', s.d, s.p)[0]; s.p += 4; return v
    def f32(s):
        v = struct.unpack_from('<f', s.d, s.p)[0]; s.p += 4; return v
    def b(s, n=1):
        v = s.d[s.p:s.p+n]; s.p += n; return v
    def s_(s):
        e = s.d.index(b'\0', s.p); v = s.d[s.p:e].decode('latin1'); s.p = e+1; return v

def parse(d):
    r = R(d); o = {}
    o['version'] = ver = r.i32(); o['saves'] = r.i32(); o['editor'] = r.i32()
    o['name'] = r.s_(); o['author'] = r.s_(); o['desc'] = r.s_(); o['rec'] = r.s_()
    o['camera'] = [r.f32() for _ in range(8)]
    o['compl'] = [r.i32() for _ in range(4)]
    o['pw'] = r.i32(); o['ph'] = r.i32(); o['flags'] = r.i32()
    o['tileset'] = chr(r.b()[0]); o['bg'] = r.i32()
    if ver >= 25: o['lmodel'] = r.s_()
    o['ltext'] = r.s_(); o['ltitle'] = r.s_(); o['lsub'] = r.s_()
    if ver >= 25:
        o['gamedata'] = r.i32()
        o['pro'] = [r.s_() for _ in range(4)]
        o['fog'] = (r.i32(), r.f32(), r.f32(), r.f32(), tuple(r.b(4)))
        o['weather'] = r.b(4)
        o['sndenv'] = r.s_(); o['light'] = chr(r.b()[0]); o['water'] = tuple(r.b(4))
    else:
        o['lnum'] = r.i32(); o['pro'] = [r.s_() for _ in range(4)]
    n = r.i32(); o['players'] = []
    for _ in range(n):
        pid, typ, race, fixed = r.i32(), r.i32(), r.i32(), r.i32()
        nm = r.s_(); x = r.f32(); y = r.f32(); lo = r.i32(); hi = r.i32()
        o['players'].append((pid, typ, race, fixed, nm, round(x,1), round(y,1), lo, hi))
    nf = r.i32(); o['forces'] = []
    for _ in range(nf):
        fl = r.i32(); mask = r.i32(); nm = r.s_(); o['forces'].append((fl, mask, nm))
    nu = r.i32(); o['upgr'] = []
    for _ in range(nu):
        pf = r.i32(); uid = r.b(4); lv = r.i32(); av = r.i32(); o['upgr'].append((pf, uid, lv, av))
    nt = r.i32(); o['tech'] = []
    for _ in range(nt):
        pf = r.i32(); tid = r.b(4); o['tech'].append((pf, tid))
    ng = r.i32(); o['rug'] = []
    for _ in range(ng):
        num = r.i32(); nm = r.s_(); pc = r.i32(); types = [r.i32() for _ in range(pc)]
        lc = r.i32(); lines = []
        for _ in range(lc):
            ch = r.i32(); ids = [r.b(4) for _ in range(pc)]; lines.append((ch, ids))
        o['rug'].append((num, nm, types, lines))
    if ver >= 25:
        ni = r.i32(); o['rit'] = []
        for _ in range(ni):
            num = r.i32(); nm = r.s_(); sc = r.i32(); sets = []
            for _ in range(sc):
                ic = r.i32(); items = [(r.i32(), r.b(4)) for _ in range(ic)]; sets.append(items)
            o['rit'].append((num, nm, sets))
    o['_end'] = (r.p, len(d))
    return o

if __name__ == '__main__':
    for f in sys.argv[1:]:
        q = MPQ(f); d = q.read('war3map.w3i')
        try:
            o = parse(d)
            print(os.path.basename(f), 'ver', o['version'], 'end', o['_end'])
        except Exception as e:
            print(os.path.basename(f), 'ERR', repr(e))
