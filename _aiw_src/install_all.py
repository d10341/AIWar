"""Build AIWar into every 6v6 map: regenerate the race AIs, patch each clean map, check the script.

usage: python -I install_all.py <clean maps dir> [output dir]

  <clean maps dir>  folder with the ORIGINAL (not yet AIW-patched) '(12)*_6v6_AI.w3x' maps - normally
                    ..\\backup_before_aiw, which the machine with MapGen and the models refreshes after every MapGen
                    build (MapGen is the origin of the maps: never edit these backups by hand)
  [output dir]      where the patched maps are written (default: the folder above this script)

If <clean maps dir> also has '(4)TestSandbox.w3x' (MapGen's sandbox with the cm_layer hero edits), the sandbox is
rebuilt too through build_sandbox.py (Varian, level 20, Kyrestia / Xavius, Keleseth's Gul'dan kit).

pjass (JASS syntax checker) is optional: set AIW_PJASS=<path to pjass.exe>, or put pjass on PATH.
Without it the script is checked by MapGen\\jasscheck.py (a pjass-like syntax / type checker) when MapGen is there;
the ExecuteFunc target check always runs.
"""
import os, re, sys, glob, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import patch_map

PJASS = os.environ.get('AIW_PJASS') or shutil.which('pjass') or shutil.which('pjass.exe')
REF = os.path.join(HERE, 'ref_131')

_JC = {}

def jasscheck(text):
    """fallback when pjass is missing: MapGen\\jasscheck.py against ref_131 (returns ok, status text)"""
    if text not in _JC:
        mg = os.path.join(os.path.dirname(HERE), 'MapGen')
        if not os.path.isfile(os.path.join(mg, 'jasscheck.py')):
            return True, 'pjass skipped'
        if mg not in sys.path:
            sys.path.insert(0, mg)
        import jasscheck as jc
        errs = jc.check(text, 'war3map.j', jc.load_env())
        _JC.clear()
        _JC[text] = (not errs, 'jasscheck: %d error(s)%s' % (len(errs), (' - ' + errs[0]) if errs else ''))
    return _JC[text]

def check(script_path):
    j = open(script_path, encoding='utf-8').read()
    defs = set(re.findall(r'^function (\w+)', j, re.M))
    missing = [n for n in re.findall(r'ExecuteFunc\("(\w+)"\)', j) if n not in defs]
    if not PJASS:
        ok, status = jasscheck(j)
        return ok, missing, status
    r = subprocess.run([PJASS, os.path.join(REF, 'common.j'), os.path.join(REF, 'Blizzard.j'), script_path],
                       capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1]
    return 'Parse successful' in last, missing, last

def main(src_dir, out_dir):
    # 1. Scripts\<race>.ai from Blizzard's 1.31 AIs (ref_131) -> out\*.ai
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_ai.py')], check=True)
    os.makedirs(out_dir, exist_ok=True)
    maps = sorted(glob.glob(os.path.join(src_dir, '(12)*_6v6_AI.w3x')))
    if not maps:
        sys.exit('no (12)*_6v6_AI.w3x maps in ' + src_dir)
    bad = 0
    for src in maps:
        name = os.path.basename(src)
        # 2. patch war3map.j / .w3a / .w3u / war3mapMisc.txt and add the .ai scripts
        size = patch_map.build(src, os.path.join(out_dir, name))
        # 3. verify the patched script
        ok, missing, last = check(os.path.join(HERE, 'last_war3map.j'))
        status = 'OK' if ok and not missing else 'FAIL'
        if status == 'FAIL':
            bad += 1
        print('%-34s %s  %d bytes  %s  missing=%s' % (name, status, size, last, missing))
    # 4. the Test Sandbox (no AIW layer: its own chain of sandbox layers)
    sandbox = os.path.join(src_dir, '(4)TestSandbox.w3x')
    if os.path.isfile(sandbox):
        import build_sandbox
        if build_sandbox.build(sandbox, os.path.join(out_dir, '(4)TestSandbox.w3x')):
            bad += 1
    print('failed:', bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(HERE))
