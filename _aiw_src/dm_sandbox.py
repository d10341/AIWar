"""Put the damage dispatchers (dm_data.py: the modules' damage triggers become a few dispatcher triggers) into
(4)TestSandbox.w3x, which has no AIW layer, and then the shared map-wide region (rg_data.py: every "a unit enters
the map" trigger uses one region instead of a region of its own) and the pause guard (pz_data.py: no hold of a
player's unit lasts for ever). The 12 6v6 maps get the same through
patch_map.py (build) and must NOT be fed to this script.

usage: python -I dm_sandbox.py [map.w3x] [out.w3x]       (default: ..\\(4)TestSandbox.w3x, patched in place)
Run it after ss_sandbox.py and before rc_sandbox.py (build_sandbox.py does): it only moves damage triggers that exist
by then."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import mpqwrite
import dm_data
import rg_data
import pz_data
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')


def build(src, dst):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    assert 'function AW_Init' not in j, 'this is an AIW map - use install_all.py / patch_map.py instead'
    assert 'function SS_Init' in j, 'run ss_sandbox.py first'
    left = []
    j, n = dm_data.merge(j, left)
    for line in left:
        print('note: damage dispatcher: ' + line)
    # 2026-12-18: the modules' "a unit enters the map" triggers share ONE map-wide region (rg_data.py), as on the 12 maps
    rg_left = []
    j, n_rg = rg_data.merge(j, rg_left)
    for line in rg_left:
        print('note: map-wide region: ' + line)
    # 2026-12-20: every pause goes through PZ_Ex / PZ_P and no hold of a player's unit lasts for ever (pz_data.py)
    pz_left = []
    j, n_pz = pz_data.merge(j, pz_left)
    for line in pz_left:
        print('note: pause guard: ' + line)
    replace = {'war3map.j': j.encode('utf-8')}
    last = os.path.join(HERE, 'last_sandbox.j')
    with open(last + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    os.replace(last + '.tmp', last)
    tmp = dst + '.patched'
    size = mpqwrite.build(src, tmp, replace)
    m.f.close()
    os.replace(tmp, dst)
    ok, missing, pj = check(last)
    print('%-28s %s  %d bytes  %s  missing=%s  (%d damage handlers in the dispatchers, %d map-wide regions shared, %d pause calls guarded)' % (
        os.path.basename(dst), 'OK' if ok and not missing else 'FAIL', size, pj, missing, n, n_rg, n_pz))
    return 0 if ok and not missing else 1


if __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    sys.exit(build(s, sys.argv[2] if len(sys.argv) > 2 else s))
