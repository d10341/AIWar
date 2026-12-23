"""Minimal MPQ (v1) reader/writer for Warcraft III maps.  Standard library only.

Reader  : MPQ(path).read(name) / .names()      (zlib, bzip2, PKWARE implode)
Writer  : write_w3x(path, {name: bytes}, ...)  (1 MB sectors of zlib or bzip2: mpqpack.py; HM3W header)
"""
import bz2
import os
import struct
import zlib

F_IMPLODE = 0x100
F_COMPRESS = 0x200
F_ENCRYPTED = 0x10000
F_FIX_KEY = 0x20000
F_SINGLE_UNIT = 0x1000000
F_DELETE = 0x2000000
F_SECTOR_CRC = 0x4000000
F_EXISTS = 0x80000000
M32 = 0xFFFFFFFF


def _crypt_table():
    table = [0] * 0x500
    seed = 0x00100001
    for i1 in range(0x100):
        i2 = i1
        for _ in range(5):
            seed = (seed * 125 + 3) % 0x2AAAAB
            t1 = (seed & 0xFFFF) << 16
            seed = (seed * 125 + 3) % 0x2AAAAB
            t2 = seed & 0xFFFF
            table[i2] = t1 | t2
            i2 += 0x100
    return table


CRYPT = _crypt_table()


def hash_string(s, htype):
    seed1, seed2 = 0x7FED7FED, 0xEEEEEEEE
    for ch in s.upper().replace('/', '\\'):
        c = ord(ch)
        seed1 = CRYPT[(htype << 8) + c] ^ ((seed1 + seed2) & M32)
        seed2 = (c + seed1 + seed2 + (seed2 << 5) + 3) & M32
    return seed1


def decrypt_block(data, key):
    n = len(data) // 4
    words = list(struct.unpack('<%dI' % n, data[:n * 4]))
    seed = 0xEEEEEEEE
    for i in range(n):
        seed = (seed + CRYPT[0x400 + (key & 0xFF)]) & M32
        ch = words[i] ^ ((key + seed) & M32)
        key = ((((~key & M32) << 0x15) & M32) + 0x11111111 & M32) | (key >> 0x0B)
        seed = (ch + seed + ((seed << 5) & M32) + 3) & M32
        words[i] = ch
    return struct.pack('<%dI' % n, *words) + data[n * 4:]


def encrypt_block(data, key):
    n = len(data) // 4
    words = list(struct.unpack('<%dI' % n, data[:n * 4]))
    seed = 0xEEEEEEEE
    for i in range(n):
        seed = (seed + CRYPT[0x400 + (key & 0xFF)]) & M32
        ch = words[i]
        words[i] = ch ^ ((key + seed) & M32)
        key = ((((~key & M32) << 0x15) & M32) + 0x11111111 & M32) | (key >> 0x0B)
        seed = (ch + seed + ((seed << 5) & M32) + 3) & M32
    return struct.pack('<%dI' % n, *words) + data[n * 4:]


# ---------------------------------------------------------------- PKWARE DCL
_MAXBITS = 13
_LITLEN = [11, 124, 8, 7, 28, 7, 188, 13, 76, 4, 10, 8, 12, 10, 12, 10, 8, 23, 8,
           9, 7, 6, 7, 8, 7, 6, 55, 8, 23, 24, 12, 11, 7, 9, 11, 12, 6, 7, 22, 5,
           7, 24, 6, 11, 9, 6, 7, 22, 7, 11, 38, 7, 9, 8, 25, 11, 8, 11, 9, 12,
           8, 12, 5, 38, 5, 38, 5, 11, 7, 5, 6, 21, 6, 10, 53, 8, 7, 24, 10, 27,
           44, 253, 253, 253, 252, 252, 252, 13, 12, 45, 12, 45, 12, 61, 12, 45,
           44, 173]
_LENLEN = [2, 35, 36, 53, 38, 23]
_DISTLEN = [2, 20, 53, 230, 247, 151, 248]
_LBASE = [3, 2, 4, 5, 6, 7, 8, 9, 10, 12, 16, 24, 40, 72, 136, 264]
_LEXTRA = [0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8]


def _construct(rep):
    length = []
    for b in rep:
        length.extend([b & 15] * ((b >> 4) + 1))
    count = [0] * (_MAXBITS + 1)
    for l in length:
        count[l] += 1
    offs = [0] * (_MAXBITS + 2)
    for l in range(1, _MAXBITS):
        offs[l + 1] = offs[l] + count[l]
    symbol = [0] * len(length)
    for s, l in enumerate(length):
        if l:
            symbol[offs[l]] = s
            offs[l] += 1
    return count, symbol, len(length)


_LIT = _construct(_LITLEN)
_LEN = _construct(_LENLEN)
_DIST = _construct(_DISTLEN)
assert _LIT[2] == 256 and _LEN[2] == 16 and _DIST[2] == 64


def explode(data):
    pos = [0, 0, 0]  # byte pos, bitbuf, bitcnt

    def bits(n):
        val = pos[1]
        cnt = pos[2]
        while cnt < n:
            val |= data[pos[0]] << cnt
            pos[0] += 1
            cnt += 8
        pos[1] = val >> n
        pos[2] = cnt - n
        return val & ((1 << n) - 1)

    def decode(tab):
        count, symbol, _ = tab
        code = first = index = 0
        for ln in range(1, _MAXBITS + 1):
            code |= bits(1) ^ 1
            c = count[ln]
            if code < first + c:
                return symbol[index + (code - first)]
            index += c
            first = (first + c) << 1
            code <<= 1
        raise ValueError('bad implode stream')

    lit = bits(8)
    dic = bits(8)
    if lit > 1 or dic < 4 or dic > 6:
        raise ValueError('bad implode header')
    out = bytearray()
    while True:
        if bits(1):
            sym = decode(_LEN)
            ln = _LBASE[sym] + bits(_LEXTRA[sym])
            if ln == 519:
                break
            nb = 2 if ln == 2 else dic
            dist = (decode(_DIST) << nb) + bits(nb) + 1
            for _ in range(ln):
                out.append(out[-dist])
        else:
            out.append(decode(_LIT) if lit else bits(8))
    return bytes(out)


def decompress_sector(raw, out_size):
    if len(raw) >= out_size:
        return raw[:out_size]
    mask = raw[0]
    buf = raw[1:]
    if mask & 0x10:
        buf = bz2.decompress(buf)
        mask &= ~0x10
    if mask & 0x08:
        buf = explode(buf)
        mask &= ~0x08
    if mask & 0x02:
        buf = zlib.decompress(buf)
        mask &= ~0x02
    if mask:
        raise NotImplementedError('compression mask 0x%02X' % mask)
    return buf


# -------------------------------------------------------------------- reader
class MPQ:
    def __init__(self, path):
        self.f = open(path, 'rb')
        self.base = None
        for off in range(0, 0x10000, 0x200):
            self.f.seek(off)
            if self.f.read(4) == b'MPQ\x1a':
                self.base = off
                break
        if self.base is None:
            raise ValueError('no MPQ header in ' + path)
        self.f.seek(self.base)
        h = struct.unpack('<4sIIHHIIII', self.f.read(32))
        (_, hsize, asize, ver, shift, hpos, bpos, hcount, bcount) = h
        self.sector = 512 << shift
        self.f.seek(self.base + hpos)
        raw = decrypt_block(self.f.read(hcount * 16), hash_string('(hash table)', 3))
        self.hash = [struct.unpack_from('<IIHHI', raw, i * 16) for i in range(hcount)]
        self.f.seek(self.base + bpos)
        raw = decrypt_block(self.f.read(bcount * 16), hash_string('(block table)', 3))
        self.block = [struct.unpack_from('<IIII', raw, i * 16) for i in range(bcount)]
        self.hmask = hcount - 1

    def find(self, name):
        a, b = hash_string(name, 1), hash_string(name, 2)
        idx = hash_string(name, 0) & self.hmask
        for _ in range(len(self.hash)):
            ha, hb, loc, plat, blk = self.hash[idx]
            if blk == 0xFFFFFFFF:
                return None
            if ha == a and hb == b and blk != 0xFFFFFFFE:
                return blk
            idx = (idx + 1) & self.hmask
        return None

    def has(self, name):
        return self.find(name) is not None

    def read(self, name):
        blk = self.find(name)
        if blk is None:
            return None
        off, csize, fsize, flags = self.block[blk]
        if not flags & F_EXISTS:
            return None
        self.f.seek(self.base + off)
        data = self.f.read(csize)
        key = 0
        if flags & F_ENCRYPTED:
            key = hash_string(os.path.basename(name.replace('\\', '/')), 3)
            if flags & F_FIX_KEY:
                key = ((key + off) ^ fsize) & M32
        if flags & (F_COMPRESS | F_IMPLODE):
            if flags & F_SINGLE_UNIT:
                if flags & F_ENCRYPTED:
                    data = decrypt_block(data, key)
                if csize >= fsize:
                    return data[:fsize]
                if flags & F_IMPLODE:
                    return explode(data)
                return decompress_sector(data, fsize)
            nsec = (fsize + self.sector - 1) // self.sector
            nent = nsec + 1 + (1 if flags & F_SECTOR_CRC else 0)
            tab = data[:nent * 4]
            if flags & F_ENCRYPTED:
                tab = decrypt_block(tab, (key - 1) & M32)
            offs = struct.unpack('<%dI' % nent, tab)
            out = []
            for i in range(nsec):
                raw = data[offs[i]:offs[i + 1]]
                if flags & F_ENCRYPTED:
                    raw = decrypt_block(raw, (key + i) & M32)
                want = min(self.sector, fsize - i * self.sector)
                if len(raw) >= want:
                    out.append(raw[:want])
                elif flags & F_IMPLODE:
                    out.append(explode(raw))
                else:
                    out.append(decompress_sector(raw, want))
            return b''.join(out)
        if flags & F_ENCRYPTED:
            data = decrypt_block(data, key)
        return data[:fsize]

    def names(self):
        lf = self.read('(listfile)')
        if not lf:
            return []
        return [x for x in lf.decode('latin1').replace('\r', '').split('\n') if x]

    def close(self):
        self.f.close()


# -------------------------------------------------------------------- writer
def _packer():
    """_aiw_src/tools/mpqpack.py: both archive writers store files the same way (loaded by path: that folder has a mpq.py
    of its own)"""
    import importlib.util
    import sys
    if 'mpqpack' not in sys.modules:
        here = os.path.dirname(os.path.abspath(__file__))
        spec = importlib.util.spec_from_file_location('mpqpack', os.path.join(os.path.dirname(here), '_aiw_src', 'tools', 'mpqpack.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        sys.modules['mpqpack'] = mod
    return sys.modules['mpqpack']


def build_mpq(files):
    """files: ordered dict name -> bytes.  Returns the bytes of an MPQ v1 archive."""
    pack = _packer()
    names = list(files.keys())
    body = bytearray()
    blocks = []
    for name in names:
        data = files[name]
        start = 32 + len(body)
        if not data:
            blocks.append((start, 0, 0, F_EXISTS))
            continue
        blob = pack.packed(data)
        if len(blob) < len(data):
            blocks.append((start, len(blob), len(data), F_EXISTS | F_COMPRESS))
            body += blob
        else:
            blocks.append((start, len(data), len(data), F_EXISTS))
            body += data
    hsize = 16
    while hsize < len(names) * 2:
        hsize *= 2
    hashes = [(M32, M32, 0xFFFF, 0xFFFF, M32)] * hsize
    for bi, name in enumerate(names):
        idx = hash_string(name, 0) & (hsize - 1)
        while hashes[idx][4] != M32:
            idx = (idx + 1) & (hsize - 1)
        hashes[idx] = (hash_string(name, 1), hash_string(name, 2), 0, 0, bi)
    htab = b''.join(struct.pack('<IIHHI', *h) for h in hashes)
    btab = b''.join(struct.pack('<IIII', *b) for b in blocks)
    htab = encrypt_block(htab, hash_string('(hash table)', 3))
    btab = encrypt_block(btab, hash_string('(block table)', 3))
    hpos = 32 + len(body)
    bpos = hpos + len(htab)
    total = bpos + len(btab)
    hdr = struct.pack('<4sIIHHIIII', b'MPQ\x1a', 32, total, 0, pack.SHIFT, hpos, bpos, hsize, len(blocks))
    return hdr + bytes(body) + htab + btab


def write_w3x(path, files, map_name, max_players, flags=0):
    """Write a .w3x: 512 byte HM3W header followed by the MPQ archive."""
    files = dict(files)
    listing = '\r\n'.join(list(files.keys()) + ['(listfile)']) + '\r\n'
    ordered = {'(listfile)': listing.encode('latin1')}
    ordered.update(files)
    hdr = b'HM3W' + struct.pack('<I', 0) + map_name.encode('latin1') + b'\0'
    hdr += struct.pack('<II', flags, max_players)
    hdr += b'\0' * (512 - len(hdr))
    blob = hdr + build_mpq(ordered)
    with open(path, 'wb') as fh:
        fh.write(blob)
    return len(blob)
