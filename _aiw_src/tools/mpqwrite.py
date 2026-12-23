"""Rebuild a Warcraft III map MPQ with some files replaced/added.
build(src_map, dst_map, replace={internal_name: bytes}, delete=set())
"""
import hashlib, struct, zlib, sys, os, time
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

# 2026-12-23: with two more races every map packs the same 100 MB of models and textures; the packed form of a large file
# is kept by its content in _build\packed (ignored by git), so only the first map of the first build packs it
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '_build', 'packed')


def packed(data):
    if len(data) < 65536:
        return pack_file(data) if data else b''
    key = hashlib.sha1(b'%d|zlib 9|' % SECTOR + data).hexdigest()
    path = os.path.join(CACHE, key[:2], key)
    try:
        with open(path, 'rb') as fh:
            got = fh.read()
        os.utime(path)                                          # prune() keeps what was used lately
        return got
    except OSError:
        pass
    got = pack_file(data)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = '%s.%d.tmp' % (path, os.getpid())
        with open(tmp, 'wb') as fh:
            fh.write(got)
        os.replace(tmp, path)
    except OSError:
        pass                                                    # another process just wrote it, or no room: no cache
    return got


def prune(days=14):
    """forget packed files no build used for a while"""
    old = time.time() - 86400 * days
    for d, _, names in os.walk(CACHE):
        for n in names:
            try:
                if os.path.getmtime(os.path.join(d, n)) < old:
                    os.remove(os.path.join(d, n))
            except OSError:
                pass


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
        z = packed(d)
        flags = 0x80000200 if len(d) > 0 else 0x80000000
        blocks.append((pos, len(z), len(d), flags))
        body += z
        pos += len(z)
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
