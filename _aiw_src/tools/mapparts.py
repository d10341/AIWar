"""The finished maps in pieces (2027-01-01): what the repo carries instead of the 13 .w3x files.

GitHub takes no file over 100 MB, and a finished map is as large as that; and as nearly everything in the maps is the same
art, 13 of them were 1356 MB in every commit for 115 MB of different files. So the repo holds

    map_parts\\ab\\ab12...      a file as it lies packed in the maps, called by what it holds (mpqpack.name), or a stretch of a
                              map that is no file (its head, its tables) as it is
    map_parts\\<map>.w3x.txt   a map: its size and SHA-256, then its pieces in order, each with its unpacked size (0: as it is)

GhepMap.bat puts the maps together again, byte for byte, with nothing but Windows (ghep_map.ps1). A commit carries only the
pieces that changed.

The pieces also make a build from the sources the same everywhere: mpqpack.packed() takes the packed form of a file from
them (zlib is not the same in every Python), and tight.py the pictures and models the machine did not make itself.

    split(paths)        writes the pieces and the lists of finished maps and throws away the pieces no list names any more:
                        install_all.py does that after a build into the repo, build_one.py and build_sandbox.py through done()
    python -X utf8 -I mapparts.py           checks that every list has its pieces and that the pieces hold what their names say
"""
import glob
import hashlib
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpqpack
from mpqpack import ROOT, STORE

FIRST = 'AIWar map list 1'


class Turn:
    """with Turn(path): one process at a time; path is a file that exists as long as it lasts"""

    def __init__(self, path):
        self.path = path

    def __enter__(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        while True:
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_EXCL))
                return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - os.path.getmtime(self.path) > 900:         # left by a build that was stopped
                        os.remove(self.path)
                        continue
                except OSError:
                    pass
                time.sleep(.5)

    def __exit__(self, *_):
        try:
            os.remove(self.path)
        except OSError:
            pass


def _write(path, data):
    """data as the file path, which is there as a whole or not at all"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = '%s.%d.tmp' % (path, os.getpid())
    with open(tmp, 'wb') as fh:
        fh.write(data)
    os.replace(tmp, path)


def lists():
    """{map file: [(piece, unpacked size), ...]} of every list there is"""
    out = {}
    for path in sorted(glob.glob(os.path.join(glob.escape(STORE), '*.w3x.txt'))):
        with open(path, encoding='ascii') as fh:
            rows = fh.read().split('\n')
        if rows[0] != FIRST or rows[-1]:
            raise SystemExit('%s is damaged: take it from git again, or build the maps anew' % path)
        out[os.path.basename(path)[:-4]] = [(k, int(n)) for k, n in (r.split(' ') for r in rows[2:-1])]
    return out


def _cut(path):
    """a finished map -> (its bytes, [(start, end, unpacked size)] over all of it; size 0: no packed file)"""
    from mpq import MPQ
    m = MPQ(path)
    m.f.close()
    out, at = [], 0
    for pos, size, whole, flags in sorted(set(m.blocks)):
        if size and flags & 0x200:
            a = m.base + pos
            if a < at:
                raise SystemExit('%s: files lie over each other' % path)
            if a > at:
                out.append((at, a, 0))
            at = a + size
            out.append((a, at, whole))
    return m.data, out + [(at, len(m.data), 0)]


def split(paths, log=print):
    """finished maps -> their pieces and lists in STORE"""
    with Turn(os.path.join(ROOT, '_build', 'map_parts.busy')):
        others = lists()
        for p in paths:
            others.pop(os.path.basename(p), None)
        others = {k for rows in others.values() for k, _ in rows}
        named, new = {}, 0                              # sha1 of a piece as it lies in a map -> its name

        def call(job):
            z, size = job
            return mpqpack.name(mpqpack.unpacked(z, size)) if size else hashlib.sha1(b'as it is|' + z).hexdigest()
        with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 1))) as pool:
            for p in paths:
                data, cut = _cut(p)
                sums = list(pool.map(lambda c: hashlib.sha1(data[c[0]:c[1]]).digest() + b'%d' % c[2], cut))
                fresh = {s: (data[a:b], n) for s, (a, b, n) in zip(sums, cut) if s not in named}
                for s, key in zip(fresh, pool.map(call, fresh.values())):
                    named[s] = key
                    z = fresh[s][0]
                    old = mpqpack.piece(key)
                    if old != z:
                        if old is not None and key in others:
                            raise SystemExit('%s: a file is packed in another way than in the other maps; build them all' % p)
                        _write(os.path.join(STORE, key[:2], key), z)
                        new += 1
                text = '\n'.join([FIRST, '%d %s' % (len(data), hashlib.sha256(data).hexdigest())]
                                 + ['%s %d' % (named[s], n) for s, (_, _, n) in zip(sums, cut)]) + '\n'
                _write(os.path.join(STORE, os.path.basename(p) + '.txt'), text.encode('ascii'))
        used = {k for rows in lists().values() for k, _ in rows}
        gone = [q for q in glob.glob(os.path.join(glob.escape(STORE), '[0-9a-f][0-9a-f]', '*')) if os.path.basename(q) not in used]
        for q in gone:
            os.remove(q)
    log('map_parts: %d maps, %d pieces, %d new, %d thrown away' % (len(paths), len(used), new, len(gone)))
    return used


def done(path):
    """a build of one map ends with this: when it went into the repo, its pieces go there too"""
    if os.path.normcase(os.path.dirname(os.path.abspath(path))) == os.path.normcase(ROOT):
        import tight
        split([path])
        tight.index(tight.ROWS)


def check(log=print):
    """every piece holds what its name says and every list has its pieces; the number of bad ones"""
    size, bad = {}, []
    for m, rows in lists().items():
        size.update(rows)

    def one(job):
        key, n = job
        z = mpqpack.piece(key)
        try:
            return key if z is None or key != (mpqpack.name(mpqpack.unpacked(z, n)) if n else hashlib.sha1(b'as it is|' + z).hexdigest()) else None
        except Exception:
            return key
    with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 1))) as pool:
        bad = [k for k in pool.map(one, size.items()) if k]
    there = sum(1 for q in glob.glob(os.path.join(glob.escape(STORE), '[0-9a-f][0-9a-f]', '*')) if re.fullmatch('[0-9a-f]{40}', os.path.basename(q)))
    log('%d pieces named by the lists, %d there, %d missing or damaged%s' % (len(size), there, len(bad), ': ' + ', '.join(bad[:5]) if bad else ''))
    return len(bad)


if __name__ == '__main__':
    sys.exit(1 if check() else 0)
