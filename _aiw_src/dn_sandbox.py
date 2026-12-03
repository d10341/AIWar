"""Put Denathrius' Count of Death kit (dn_globals.j, dn_code.j, dn_data.py) into (4)TestSandbox.w3x, which has no AIW
layer. The 12 6v6 maps get the same through patch_map.py (patch_denathrius, with the AI table) and must NOT be fed
to this script.

usage: python -I dn_sandbox.py [map.w3x] [out.w3x]       (default: ..\(4)TestSandbox.w3x, patched in place)
Run it BEFORE ss_sandbox.py (that one reads the final ability data), and again after every MapGen rebuild."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import mpqwrite
import dn_data
from patch_map import patch_denathrius, sub1
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')


def build(src, dst):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    assert 'function AW_Init' not in j, 'this is an AIW map - use install_all.py / patch_map.py instead'
    assert 'function DN2_Init' not in j, 'already patched'
    nl = '\r\n' if '\r\n' in j else '\n'
    j = j.replace('\r\n', '\n')
    j = sub1(j, '\nendglobals\n', '\n' + open(os.path.join(HERE, 'dn_globals.j')).read() + 'endglobals\n')
    j = patch_denathrius(j, ai=False)
    replace = {'war3map.j': j.replace('\n', nl).encode('utf-8')}
    replace['war3map.w3a'], replace['war3map.w3u'] = dn_data.apply(m.read('war3map.w3a'), m.read('war3map.w3u'))
    last = os.path.join(HERE, 'last_sandbox.j')
    with open(last + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    os.replace(last + '.tmp', last)
    tmp = dst + '.patched'
    size = mpqwrite.build(src, tmp, replace)
    m.f.close()
    os.replace(tmp, dst)
    ok, missing, pj = check(last)
    print('%-28s %s  %d bytes  %s  missing=%s' % (os.path.basename(dst), 'OK' if ok and not missing else 'FAIL',
                                                  size, pj, missing))
    return 0 if ok and not missing else 1


if __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    sys.exit(build(s, sys.argv[2] if len(sys.argv) > 2 else s))
