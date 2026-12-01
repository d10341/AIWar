"""Rebuild a Warcraft III map MPQ with some files replaced/added.
build(src_map, dst_map, replace={internal_name: bytes}, delete=set())
"""
import struct, zlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq import MPQ, hash_str, decrypt, CT

def encrypt(data, key):
    n = len(data) // 4
    vals = struct.unpack('<%dI' % n, data[:n * 4])
    out = []
    seed = 0xEEEEEEEE
    for v in vals:
        seed = (seed + CT[0x400 + (key & 0xFF)]) & 0xFFFFFFFF
        c = (v ^ (key + seed)) & 0xFFFFFFFF
        key = ((((~key) << 0x15) + 0x11111111) | (key >> 0x0B)) & 0xFFFFFFFF
        seed = (v + seed + (seed << 5) + 3) & 0xFFFFFFFF
        out.append(c)
    return struct.pack('<%dI' % n, *out)

SECTOR = 4096


def _write(dst, data, tries=6):
    """write through a .tmp and rename: on Windows an antivirus / sync client / editor that still holds the
    freshly written map makes a truncating open fail with errno 22 (install_all.py writes 12 maps in a row)"""
    import time
    for attempt in range(tries):
        try:
            with open(dst + '.tmp', 'wb') as fh:
                fh.write(data)
            os.replace(dst + '.tmp', dst)
            return
        except OSError:
            if attempt == tries - 1:
                raise
            time.sleep(0.5)

def pack_file(data):
    n = (len(data) + SECTOR - 1) // SECTOR
    chunks = []
    for i in range(n):
        raw = data[i * SECTOR:(i + 1) * SECTOR]
        z = b'\x02' + zlib.compress(raw, 9)
        chunks.append(z if len(z) < len(raw) else raw)
    table = 4 * (n + 1)
    offs = [table]
    for c in chunks:
        offs.append(offs[-1] + len(c))
    return struct.pack('<%dI' % (n + 1), *offs) + b''.join(chunks)

def build(src, dst, replace=None, delete=None):
    replace = dict(replace or {})
    delete = set(delete or ())
    m = MPQ(src)
    files = {}
    for n in m.listfile():
        if n in delete:
            continue
        files[n] = m.read(n)
    for n, d in replace.items():
        files[n] = d
    names = [n for n in files if n != '(listfile)']
    names.append('(listfile)')
    files['(listfile)'] = ('\r\n'.join(n for n in names if n != '(listfile)') + '\r\n').encode('utf-8')
    hsize = 1024
    while hsize < len(names) * 2:
        hsize *= 2
    body = bytearray()
    blocks = []
    pos = 32
    for n in names:
        d = files[n]
        packed = pack_file(d) if len(d) > 0 else b''
        flags = 0x80000200 if len(d) > 0 else 0x80000000
        blocks.append((pos, len(packed), len(d), flags))
        body += packed
        pos += len(packed)
    hashes = [(0xFFFFFFFF, 0xFFFFFFFF, 0xFFFF, 0xFFFF, 0xFFFFFFFF)] * hsize
    hashes = list(hashes)
    for bi, n in enumerate(names):
        h = hash_str(n, 0) % hsize
        while hashes[h][4] != 0xFFFFFFFF:
            h = (h + 1) % hsize
        hashes[h] = (hash_str(n, 1), hash_str(n, 2), 0, 0, bi)
    ht = b''.join(struct.pack('<IIHHI', *e) for e in hashes)
    bt = b''.join(struct.pack('<IIII', *b) for b in blocks)
    ht = encrypt(ht, hash_str('(hash table)', 3))
    bt = encrypt(bt, hash_str('(block table)', 3))
    ht_pos = pos
    bt_pos = ht_pos + len(ht)
    arc_size = bt_pos + len(bt)
    hdr = struct.pack('<4sIIHHIIII', b'MPQ\x1a', 32, arc_size, 0, 3, ht_pos, bt_pos, hsize, len(blocks))
    out = m.data[:m.base] + hdr + bytes(body) + ht + bt
    _write(dst, out)
    # verify
    v = MPQ(dst)
    for n in names:
        assert v.read(n) == files[n], n
    return len(out)

if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2]))
