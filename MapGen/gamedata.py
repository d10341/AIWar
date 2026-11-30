import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq import MPQ
GAME = r"E:\War3\Warcraft-3\Warcraft-3"
_ORDER = ['War3Patch.mpq', 'war3xlocal.mpq', 'War3x.mpq', 'War3.mpq']
_arch = None
def archives():
    global _arch
    if _arch is None:
        _arch = []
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
            return d
    return None
def which(name):
    return [n for n, q in archives() if q.find(name) is not None]
