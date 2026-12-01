"""Put the Varian Wrynn block (Regal Presence + the Emperor of Mankind trial) into a map that has Varian but
no AIW layer - that is MapGen's (4)TestSandbox.w3x, which is built by MapGen\\testmap.py only.

usage: python -I vw_sandbox.py [map.w3x] [out.w3x]
       defaults: ..\\(4)TestSandbox.w3x, patched in place (through a .tmp file)

The 12 6v6 maps get the same block from patch_map.py (patch_varian) and must NOT be fed to this script.
Run this again after every MapGen rebuild of the sandbox: the generator does not know about this layer.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import mpqwrite
import vw_data
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')


def build(src, dst):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    assert 'function AW_Init' not in j, 'this is an AIW map - use install_all.py / patch_map.py instead'
    nl = '\r\n' if '\r\n' in j else '\n'
    j = vw_data.inject(j.replace('\r\n', '\n')).replace('\n', nl)
    replace = {'war3map.j': j.encode('utf-8')}
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3t'], replace['war3map.imp']) = vw_data.apply(
        m.read('war3map.w3a'), m.read('war3map.w3u'), m.read('war3map.w3t'), m.read('war3map.imp'))
    if vw_data.have_model():
        replace[vw_data.MODEL_ARC] = vw_data.model_bytes()
    else:
        print('note: %s is missing - the Emperor keeps the model of his base unit' % vw_data.MODEL_SRC)
    last = os.path.join(HERE, 'last_sandbox.j')
    with open(last + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    os.replace(last + '.tmp', last)
    tmp = dst + '.patched'
    size = mpqwrite.build(src, tmp, replace)
    m.f.close()                      # patching in place: let go of the source before the rename
    os.replace(tmp, dst)
    ok, missing, pj = check(last)
    print('%-28s %s  %d bytes  %s  missing=%s' % (os.path.basename(dst), 'OK' if ok and not missing else 'FAIL',
                                                  size, pj, missing))
    return 0 if ok and not missing else 1


if __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    sys.exit(build(s, sys.argv[2] if len(sys.argv) > 2 else s))
