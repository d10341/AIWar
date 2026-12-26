"""The map the races of rf_*.py learn from: "Playable Nerubian - High Elf - Naga races (Reforged HD only)" of the Hive
Workshop, which the user put into E:\\War3\\Model\\Naga\\Reforge map (2026-12-24). Only its data files are read, a file at a time,
into MapGen\\_cache\\rfmap; nothing in it is run.

Two bodies the game's own HD art had in that map come from other maps that lie on this machine (MAPS): their names start with
the map's short name and a colon.

have()          is the map on this machine (else the vendored models are used)?
get(name)       the path of a file of the map by its name (with or without folders), or None"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
NAGA = r'E:\War3\Model\Naga'                                     # the user's folder: more Naga models lie in Unit and Hero
FILE = NAGA + r'\Reforge map\POLAT G (12) ce Crown Version HD.w3x'
MAPS = {'hd': FILE, 'deadlands': r'E:\War3\1.31\Warcraft-3-131\Maps\1.29\(10)DeadlandsV7.3.8.w3x'}
CACHE = os.path.join(os.path.dirname(HERE), 'MapGen', '_cache', 'rfmap')
_open, _names = {}, {}


def have():
    return os.path.isfile(FILE)


def _archive(which):
    if which not in _open:
        from mpq import MPQ
        _open[which] = MPQ(MAPS[which])
    return _open[which]


def _index(which):
    """{file name in lower case: [names in the map]}; kept beside the files, so that not every process reads the whole map"""
    if which not in _names:
        lst = os.path.join(CACHE, '%s_%d.txt' % (which, os.path.getsize(MAPS[which])))
        if os.path.isfile(lst):
            names = open(lst, encoding='utf-8').read().split('\n')
        else:
            names = [n for n in _archive(which).listfile() if n and '\n' not in n]
            os.makedirs(CACHE, exist_ok=True)
            tmp = '%s.%d.tmp' % (lst, os.getpid())
            open(tmp, 'w', encoding='utf-8', newline='\n').write('\n'.join(names))
            try:
                os.replace(tmp, lst)
            except OSError:
                os.remove(tmp)
        idx = _names[which] = {}
        for n in names:
            idx.setdefault(n.replace('/', '\\').split('\\')[-1].lower(), []).append(n)
    return _names[which]


def split(name):
    a, _, b = name.partition(':')
    return (a, b) if b and a in MAPS else ('hd', name)


def get(name):
    which, name = split(name)
    names = _index(which)
    low = name.replace('/', '\\').lower()
    found = names.get(low.split('\\')[-1], [])
    if not found:
        return None
    n = next((f for f in found if f.replace('/', '\\').lower() == low), None) or sorted(found, key=len)[0]
    # the map's own folders would leave ours if a name went up with ..
    parts = [p for p in n.replace('/', '\\').split('\\') if p not in ('', '.', '..') and ':' not in p]
    path = os.path.join(CACHE, which, *parts)
    if not os.path.isfile(path):
        d = _archive(which).read(n)
        if d is None:
            return None
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = '%s.%d.tmp' % (path, os.getpid())
        open(tmp, 'wb').write(d)
        try:
            os.replace(tmp, path)
        except OSError:                                             # another process has just put it there
            if not os.path.isfile(path):
                raise
            os.remove(tmp)
    return path
