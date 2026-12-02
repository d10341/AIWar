"""Put the Kyrestia / Xavius block (kx_globals.j, kx_code.j, kx_data.py) into (4)TestSandbox.w3x, which has no AIW layer.
The 12 6v6 maps get the same through patch_map.py (patch_kx) and must NOT be fed to this script.

usage: python -I kx_sandbox.py [map.w3x] [out.w3x]       (default: ..\\(4)TestSandbox.w3x, patched in place)
Run it AFTER vw_sandbox.py and lv_sandbox.py, and again after every MapGen rebuild of the sandbox."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import mpqwrite
import kx_data
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')
CRLF = bytes([13, 10])


def build(src, dst):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    assert 'function AW_Init' not in j, 'this is an AIW map - use install_all.py / patch_map.py instead'
    assert 'function VW_Init' in j and 'function LV_Init' in j, 'run vw_sandbox.py and lv_sandbox.py first'
    nl = '\r\n' if '\r\n' in j else '\n'
    j = kx_data.inject(j.replace('\r\n', '\n'), ai=False)
    replace = {'war3map.j': j.replace('\n', nl).encode('utf-8')}
    misc = m.read('war3mapMisc.txt')
    if b'MaxUnitSpeed=' not in misc:
        if not misc.endswith(CRLF):
            misc += CRLF
        misc += b'MaxUnitSpeed=%d' % kx_data.MAX_UNIT_SPEED + CRLF
    replace['war3mapMisc.txt'] = misc
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3h'], replace['war3map.imp'], add) = kx_data.apply(
        m.read('war3map.w3a'), m.read('war3map.w3u'), m.read('war3map.w3h'), m.read('war3map.imp'))
    replace.update(add)
    if not kx_data.have_files():
        print('note: the spell maps in %s are missing - Xavius\'s spells use built-in models' % kx_data.SKILL)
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
