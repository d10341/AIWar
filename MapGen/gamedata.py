import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq import MPQ
GAME = r"E:\War3\Warcraft-3\Warcraft-3"
_ORDER = ['War3Patch.mpq', 'war3xlocal.mpq', 'War3x.mpq', 'War3.mpq']
_arch = None
# The tables that the _aiw_src steps read (hl_data, vd_data, hb_data, hb_debug.case_clashes) are kept there, so that
# install_all.py also runs on a machine without the game: with keep on (patch_map.build, rc_sandbox.build) a table read
# from the game is copied, without the game the copy is read.
KEPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_aiw_src', 'ref_124')
keep = False
def _kept(name, data=None):
    p = os.path.join(KEPT, *name.replace('/', '\\').split('\\'))
    have = None
    if os.path.isfile(p):
        with open(p, 'rb') as fh:
            have = fh.read()
    if data is not None and (have is None or have.replace(b'\r', b'') != data.replace(b'\r', b'')):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = '%s.%d.tmp' % (p, os.getpid())
        with open(tmp, 'wb') as fh:
            fh.write(data)
        try:
            os.replace(tmp, p)
        except OSError:                 # another map of the same build is writing the same copy
            os.remove(tmp)
    return have
def archives():
    global _arch
    if _arch is None:
        _arch = []
        if not os.path.isfile(os.path.join(GAME, _ORDER[-1])):
            print('no game at %s: its tables are read from _aiw_src\\ref_124' % GAME)
            return _arch
        for n in _ORDER:
            try:
                _arch.append((n, MPQ(os.path.join(GAME, n))))
            except Exception as e:
                print('cannot open', n, e)
    return _arch
def read(name):
    for n, q in archives():
        try:
            d = q.read(name)
        except Exception as e:
            print('ERR reading', name, 'from', n, repr(e)); d = None
        if d is not None:
            if keep and name.lower().replace('/', '\\').startswith('units\\'):
                _kept(name, d)
            return d
    return None if archives() else _kept(name)
def which(name):
    return [n for n, q in archives() if q.find(name) is not None]
