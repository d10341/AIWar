import os, struct, zlib, sys, glob

# folder with the 1.31 CASC data (Data\data of a Warcraft III 1.31 install); override with AIW_CASC_DATA
DATA = os.environ.get('AIW_CASC_DATA', r"C:\Users\Admin\Downloads\Warcraft-3-131\Data\data")

def load_idx():
    idx = {}
    for b in range(16):
        files = sorted(glob.glob(os.path.join(DATA, "%02x*.idx" % b)))
        if not files:
            continue
        d = open(files[-1], 'rb').read()
        hlen = struct.unpack_from('<I', d, 0)[0]
        pos = (8 + hlen + 15) & ~15
        blen = struct.unpack_from('<I', d, pos)[0]
        pos += 8
        end = pos + blen
        while pos + 18 <= end:
            k = d[pos:pos + 9]
            hi = d[pos + 9]
            lo = struct.unpack_from('>I', d, pos + 10)[0]
            size = struct.unpack_from('<I', d, pos + 14)[0]
            arc = (hi << 2) | (lo >> 30)
            off = lo & 0x3FFFFFFF
            idx.setdefault(k, (arc, off, size))
            pos += 18
    return idx

IDX = load_idx()
_arcs = {}

def blte(b):
    assert b[:4] == b'BLTE', b[:4]
    hs = struct.unpack_from('>I', b, 4)[0]
    out = bytearray()
    if hs == 0:
        chunks = [(len(b) - 8, None)]
        pos = 8
    else:
        n = struct.unpack_from('>I', b, 8)[0] & 0xFFFFFF
        chunks = []
        p = 12
        for i in range(n):
            cs, us = struct.unpack_from('>II', b, p)
            chunks.append((cs, us))
            p += 24
        pos = hs
    for cs, us in chunks:
        c = b[pos:pos + cs]
        pos += cs
        t = c[:1]
        if t == b'N':
            out += c[1:]
        elif t == b'Z':
            out += zlib.decompress(c[1:])
        else:
            raise ValueError('chunk type %r' % t)
    return bytes(out)

def read_ekey(ekey_hex):
    k = bytes.fromhex(ekey_hex)[:9]
    arc, off, size = IDX[k]
    if arc not in _arcs:
        _arcs[arc] = open(os.path.join(DATA, 'data.%03d' % arc), 'rb')
    f = _arcs[arc]
    f.seek(off)
    raw = f.read(size)
    return blte(raw[30:])

def load_encoding(ekey):
    d = read_ekey(ekey)
    ckp, ekp = d[3], d[4]
    cpage, epage = struct.unpack_from('>HH', d, 5)
    ccount = struct.unpack_from('>I', d, 9)[0]
    especsz = struct.unpack_from('>I', d, 18)[0]
    pos = 22 + especsz + ccount * 32
    m = {}
    for i in range(ccount):
        p = pos + i * cpage * 1024
        pend = p + cpage * 1024
        while p < pend:
            kc = d[p]
            if kc == 0:
                break
            ck = d[p + 6:p + 6 + ckp]
            ek = d[p + 6 + ckp:p + 6 + ckp + ekp]
            m[ck] = ek
            p += 6 + ckp + ekp * kc
    return m

if __name__ == '__main__':
    enc = load_encoding('38edfad1c77d1304b0eebb700f102735')
    root = read_ekey(enc[bytes.fromhex('b9ff618a6151616d61ce263aabd1fbd2')].hex())
    if sys.argv[1] == 'root':
        sys.stdout.buffer.write(root[:2000])
    elif sys.argv[1] == 'grep':
        for line in root.decode('utf-8', 'replace').splitlines():
            if sys.argv[2].lower() in line.lower():
                print(line)
    elif sys.argv[1] == 'get':
        for line in root.decode('utf-8', 'replace').splitlines():
            parts = line.split('|')
            if parts[0].lower() == sys.argv[2].lower():
                data = read_ekey(enc[bytes.fromhex(parts[1])].hex())
                open(sys.argv[3], 'wb').write(data)
                print('wrote', len(data))
