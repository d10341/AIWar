"""Put the hero-level-20 layer (lv_code.j, lv_data.py, Alexstrasza soul points, Void ranks) into (4)TestSandbox.w3x,
which has no AIW layer. The 12 6v6 maps get the same through patch_map.py and must NOT be fed to this script.

usage: python -I lv_sandbox.py [map.w3x] [out.w3x]       (default: ..\\(4)TestSandbox.w3x, patched in place)
Run it AFTER vw_sandbox.py, and again after every MapGen rebuild of the sandbox."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import mpqwrite
import lv_data
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')
NL = chr(10)


def sub1(s, old, new):
    old, new = old.replace('~', NL), new.replace('~', NL)
    assert s.count(old) == 1, ('anchor count', s.count(old), old[:80])
    return s.replace(old, new, 1)


def build(src, dst):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    assert 'function LV_Init' not in j, 'already patched'
    nl = '\r\n' if '\r\n' in j else '\n'
    j = j.replace('\r\n', '\n')
    assert 'function VW_Init' in j, 'run vw_sandbox.py first'
    j = sub1(j, '\nendglobals\n', '\nhashtable LV_HT = null\ngroup LV_RH = null\nendglobals\n')
    j = sub1(j, '\nfunction VR_Init takes nothing returns nothing\n',
             '\n' + open(os.path.join(HERE, 'lv_code.j'), encoding='utf-8').read() + '\nfunction VR_Init takes nothing returns nothing\n')
    j = sub1(j, '    call VW_Init()\n', '    call VW_Init()\n    call LV_Init()\n')
    j = lv_data.patch_alexstrasza(j)
    j = lv_data.soul_binder_script(j)
    replace = {'war3map.j': j.replace('\n', nl).encode('utf-8')}
    assert 'war3mapMisc.txt' not in m.listfile()
    replace['war3mapMisc.txt'] = b'[Misc]' + bytes([13, 10]) + b'MaxHeroLevel=20' + bytes([13, 10])
    replace['war3map.w3a'], replace['war3map.w3u'] = lv_data.apply(m.read('war3map.w3a'), m.read('war3map.w3u'))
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
