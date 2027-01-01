"""Finish one map MapGen built: AI Commander layer (cm_layer) -> AIWar (patch_map) -> check, like install_all.
usage: python -I build_one.py <map from MapGen.w3x> <finished map.w3x>
MapGen\\build_map.py runs this after every build. Exit code 1 if the check fails.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cm_layer
import patch_map
import mapparts                     # tools\ (patch_map put it on the path)
from install_all import check


def main(src, dst):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_ai.py')], check=True, stdout=subprocess.DEVNULL)
    base = os.path.join(os.path.dirname(HERE), '_build', 'base', os.path.basename(dst))   # = backup_before_aiw
    os.makedirs(os.path.dirname(base), exist_ok=True)
    cm_layer.apply(src, base)
    size = patch_map.build(base, dst)
    ok, missing, last = check(os.path.join(HERE, 'last_war3map.j'))
    status = 'OK' if ok and not missing else 'FAIL'
    print('AIWar %-30s %s  %d bytes  %s  missing=%s' % (os.path.basename(dst), status, size, last, missing))
    if status == 'OK':
        mapparts.done(dst)          # what GitHub carries instead of the map
    return 0 if status == 'OK' else 1


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
