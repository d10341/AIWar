"""How a file is stored inside our map archives; used by tools/mpqwrite.py and by MapGen/mpq.py (no imports of ours: the two
folders have different modules named mpq).

2026-12-23: sectors of 1 MB instead of 4 KB, each packed with zlib or with bzip2, whichever is smaller: Great River 89.5 ->
76.7 MB with every byte of every file unchanged (models compress as a whole, and a 4 KB sector never sees more than a
hundred points). The user played such a map in 1.31.1. The archive header names the sector size (SHIFT), so readers need
nothing new. (An old note said sectors must stay 4096 because of a bug in Storm: that is not so in 1.31.)

2027-01-01: the same file must come out the same on every machine, and zlib does not do that (Python 3.14 comes with
zlib-ng, which packs differently from the zlib of 3.13 and before). So what the finished maps hold is taken from their
pieces in the repo (map_parts, see mapparts.py); only a new file is packed here.
"""
import bz2
import hashlib
import os
import struct
import time
import zlib

SHIFT = 11                          # sector size = 512 << SHIFT = 1 MB
SECTOR = 512 << SHIFT
HOW = b'%d|zlib 9, bzip2 9|' % SECTOR       # part of every name: another way of packing needs another text here
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORE = os.path.join(ROOT, 'map_parts')
# the packed form of a large file that is not in STORE yet is kept by its content in _build\packed (ignored by git): every
# map packs the same models and textures, so only the first map of the first build pays for them
CACHE = os.path.join(ROOT, '_build', 'packed')


def _sector(raw):
    best = b'\x02' + zlib.compress(raw, 9)
    if len(raw) > 2048:
        other = b'\x10' + bz2.compress(raw, 9)
        if len(other) < len(best) * .97:            # bzip2 takes longer to unpack: only where it is worth it
            best = other
    return best if len(best) < len(raw) else raw


def pack_file(data):
    """data as a sector table and its packed sectors"""
    parts = [_sector(data[i:i + SECTOR]) for i in range(0, len(data), SECTOR)]
    at = [4 * (len(parts) + 1)]
    for c in parts:
        at.append(at[-1] + len(c))
    return struct.pack('<%dI' % len(at), *at) + b''.join(parts)


def unpacked(z, size):
    """the file of `size` bytes pack_file made z of"""
    at, out = struct.unpack_from('<%dI' % ((size + SECTOR - 1) // SECTOR + 1), z), []
    for i in range(len(at) - 1):
        c = z[at[i]:at[i + 1]]
        raw = len(c) == min(SECTOR, size - i * SECTOR)
        out.append(c if raw else bz2.decompress(c[1:]) if c[0] == 16 else zlib.decompress(c[1:]))
    return b''.join(out)


def name(data):
    """what the packed form of data is called in STORE and in CACHE"""
    return hashlib.sha1(HOW + data).hexdigest()


def piece(key):
    """the piece of the finished maps with this name, or None"""
    try:
        with open(os.path.join(STORE, key[:2], key), 'rb') as fh:
            return fh.read()
    except OSError:
        return None


def packed(data):
    """pack_file(data): out of the finished maps' pieces, or from the cache when the same bytes were packed before"""
    if not data:
        return b''
    key = name(data)
    got = piece(key)
    if got is not None:
        return got
    if len(data) < 65536:
        return pack_file(data)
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
