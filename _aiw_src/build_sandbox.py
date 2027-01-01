"""Finish the Test Sandbox: AI Commander hero edits (cm_layer) -> Varian (vw) -> level 20 (lv) -> Kyrestia / Xavius (kx) -> altar / tavern heroes and armies (bz)
-> Keleseth's Gul'dan kit (gd) -> Denathrius' Count of Death (dn) -> spells grow with the main attribute (ss)
-> the damage triggers merged into a few dispatchers (dm) -> the five new races (rc), each step checked like
install_all.  The sandbox has no AIW layer.

usage: python -I build_sandbox.py <sandbox.w3x> [out.w3x]
  <sandbox.w3x>  MapGen's own sandbox (MapGen\\testmap.py, or backup_original\\(4)TestSandbox.w3x), or the sandbox
                 that already has the cm_layer hero edits (backup_before_aiw\\(4)TestSandbox.w3x) - detected, the layer
                 is then not applied twice
  [out.w3x]      default: ..\\(4)TestSandbox.w3x

MapGen\\testmap.py runs this after every build; install_all.py runs it when its source folder has a sandbox.
The base with the hero edits is kept in ..\\_build\\base\\(4)TestSandbox.w3x (= backup_before_aiw).
Exit code 1 if a step fails.
"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import cm_layer
import vw_sandbox, lv_sandbox, kx_sandbox, bz_sandbox, gd_sandbox, dn_sandbox, ss_sandbox, dm_sandbox, rc_sandbox

ROOT = os.path.dirname(HERE)
SANDBOX = cm_layer.SANDBOX
STEPS = [('vw', vw_sandbox), ('lv', lv_sandbox), ('kx', kx_sandbox), ('bz', bz_sandbox), ('gd', gd_sandbox),
         ('dn', dn_sandbox), ('ss', ss_sandbox), ('dm', dm_sandbox), ('rc', rc_sandbox)]


def has_layer(path):
    m = MPQ(path)
    j = m.read('war3map.j').decode('utf-8', 'replace')
    m.f.close()
    assert 'function VW_Init' not in j, path + ' is already patched - give the MapGen sandbox or its cm_layer base'
    # 2026-12-09: the cm_layer has no script edits for the sandbox any more (its Jan-xi and Mor'Ladim reworks moved
    # into MapGen), only object records, and those are placed by id - applying them again changes nothing
    return False


def build(src, dst):
    work = os.path.join(ROOT, '_build', 'base')
    os.makedirs(work, exist_ok=True)
    base = os.path.join(work, SANDBOX)
    if has_layer(src):
        if os.path.abspath(src) != os.path.abspath(base):
            shutil.copyfile(src, base)
    else:
        cm_layer.apply(src, base)                         # writes base; the name picks the sandbox edits
    tmp = os.path.join(work, 'sandbox_steps.w3x')
    shutil.copyfile(base, tmp)
    for name, step in STEPS:
        if step.build(tmp, tmp):
            print('sandbox step %s failed' % name)
            return 1
    import tight, mpqwrite                                # the art stored a little tighter, as in the big maps (tight.py)
    m = MPQ(tmp)
    small = tight.into(m, {}, m.read('war3map.w3u'))
    m.f.close()
    mpqwrite.build(tmp, tmp + '.small', small)
    os.replace(tmp + '.small', tmp)
    shutil.copyfile(tmp, dst + '.tmp')
    os.replace(dst + '.tmp', dst)
    os.remove(tmp)
    print("sandbox: %s written (cm_layer + vw + lv + kx + bz + gd + dn + ss + dm + rc)" % dst)
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    to = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, SANDBOX)
    code = build(sys.argv[1], to)
    if not code:
        import mapparts
        mapparts.done(to)                                 # what GitHub carries instead of the map
    sys.exit(code)
