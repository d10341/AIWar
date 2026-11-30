"""Minimal read-only MPQ reader for Warcraft III maps (format v0/v1).
Usage: python -I mpq.py <map.w3x> list
       python -I mpq.py <map.w3x> extract <internal name> <out file>
"""
import struct, sys, zlib, bz2

def _crypt_table():
    t = [0] * 0x500
    seed = 0x00100001
    for i in range(0x100):
        idx = i
        for _ in range(5):
            seed = (seed * 125 + 3) % 0x2AAAAB
            hi = (seed & 0xFFFF) << 16
            seed = (seed * 125 + 3) % 0x2AAAAB
            lo = seed & 0xFFFF
            t[idx] = hi | lo
            idx += 0x100
    return t

CT = _crypt_table()

def hash_str(s, htype):
    s1, s2 = 0x7FED7FED, 0xEEEEEEEE
    for ch in s.upper().replace('/', '\\'):
        c = ord(ch)
        s1 = (CT[(htype << 8) + c] ^ (s1 + s2)) & 0xFFFFFFFF
        s2 = (c + s1 + s2 + (s2 << 5) + 3) & 0xFFFFFFFF
    return s1

def decrypt(data, key):
    n = len(data) // 4
    vals = struct.unpack('<%dI' % n, data[:n * 4])
    out = []
    seed = 0xEEEEEEEE
    for v in vals:
        seed = (seed + CT[0x400 + (key & 0xFF)]) & 0xFFFFFFFF
        d = (v ^ (key + seed)) & 0xFFFFFFFF
        key = ((((~key) << 0x15) + 0x11111111) | (key >> 0x0B)) & 0xFFFFFFFF
        seed = (d + seed + (seed << 5) + 3) & 0xFFFFFFFF
        out.append(d)
    return struct.pack('<%dI' % n, *out) + data[n * 4:]

class MPQ:
    def __init__(self, path):
        self.f = open(path, 'rb')
        data = self.f.read()
        self.data = data
        off = 0
        while True:
            off = data.find(b'MPQ\x1a', off)
            if off < 0:
                raise ValueError('no MPQ header')
            if off % 512 == 0:
                break
            off += 1
        self.base = off
        (hdr_size, arc_size, fmt, sec_shift, ht_pos, bt_pos, ht_n, bt_n) = struct.unpack_from('<IIHHIIII', data, off + 4)
        self.sector = 512 << sec_shift
        ht = decrypt(data[off + ht_pos: off + ht_pos + ht_n * 16], hash_str('(hash table)', 3))
        bt = decrypt(data[off + bt_pos: off + bt_pos + bt_n * 16], hash_str('(block table)', 3))
        self.hashes = [struct.unpack_from('<IIHHI', ht, i * 16) for i in range(ht_n)]
        self.blocks = [struct.unpack_from('<IIII', bt, i * 16) for i in range(bt_n)]
        self.ht_n = ht_n

    def find(self, name):
        h = hash_str(name, 0) % self.ht_n
        a, b = hash_str(name, 1), hash_str(name, 2)
        for i in range(self.ht_n):
            e = self.hashes[(h + i) % self.ht_n]
            if e[4] == 0xFFFFFFFF:
                return None
            if e[0] == a and e[1] == b and e[4] != 0xFFFFFFFE:
                return e[4]
        return None

    def _decomp(self, chunk, out_size):
        if len(chunk) == out_size:
            return chunk
        mask = chunk[0]
        body = chunk[1:]
        if mask & 0x10:
            body = bz2.decompress(body)
        if mask & 0x02:
            body = zlib.decompress(body)
        if mask & 0x08:
            raise NotImplementedError('PKWARE implode')
        if mask & 0x01 or mask & 0x40 or mask & 0x80:
            raise NotImplementedError('huffman/adpcm mask %x' % mask)
        return body

    def read(self, name):
        bi = self.find(name)
        if bi is None:
            raise KeyError(name)
        pos, csize, fsize, flags = self.blocks[bi]
        if not flags & 0x80000000:
            raise KeyError('not a file')
        start = self.base + pos
        raw = self.data[start:start + csize]
        key = None
        if flags & 0x00010000:
            base = name.replace('/', '\\').split('\\')[-1]
            key = hash_str(base, 3)
            if flags & 0x00020000:
                key = ((key + pos) ^ fsize) & 0xFFFFFFFF
        if flags & 0x01000000:  # single unit
            if key is not None:
                raw = decrypt(raw, key)
            if flags & 0x00000200 and csize < fsize:
                return self._decomp(raw, fsize)
            return raw[:fsize]
        if not (flags & 0x00000200 or flags & 0x00000100):
            if key is not None:
                out = b''
                n = (fsize + self.sector - 1) // self.sector
                for i in range(n):
                    out += decrypt(raw[i * self.sector:(i + 1) * self.sector], key + i)
                return out
            return raw[:fsize]
        n = (fsize + self.sector - 1) // self.sector
        nofs = n + 1 + (1 if flags & 0x04000000 else 0)
        otab = raw[:nofs * 4]
        if key is not None:
            otab = decrypt(otab, key - 1)
        offs = struct.unpack('<%dI' % nofs, otab)
        out = bytearray()
        for i in range(n):
            chunk = raw[offs[i]:offs[i + 1]]
            if key is not None:
                chunk = decrypt(chunk, key + i)
            want = min(self.sector, fsize - i * self.sector)
            out += self._decomp(chunk, want)
        return bytes(out)

    def listfile(self):
        try:
            return [l for l in self.read('(listfile)').decode('utf-8', 'replace').replace('\r', '').split('\n') if l]
        except KeyError:
            return []

if __name__ == '__main__':
    m = MPQ(sys.argv[1])
    if sys.argv[2] == 'list':
        for n in m.listfile():
            bi = m.find(n)
            sz = m.blocks[bi][2] if bi is not None else -1
            print('%10d  %s' % (sz, n))
    elif sys.argv[2] == 'extract':
        d = m.read(sys.argv[3])
        open(sys.argv[4], 'wb').write(d)
        print('wrote', len(d), 'bytes')
