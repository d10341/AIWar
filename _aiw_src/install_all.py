"""Build AIWar into every 6v6 map: regenerate the race AIs, patch each clean map, check the script.

usage: python -I install_all.py <clean maps dir> [output dir]

  <clean maps dir>  folder with the ORIGINAL (not yet AIW-patched) '(12)*_6v6_AI.w3x' maps - normally
                    ..\\backup_before_aiw, which the machine with MapGen and the models refreshes after every MapGen
                    build (MapGen is the origin of the maps: never edit these backups by hand)
  [output dir]      where the patched maps are written (default: the folder above this script)

The maps are built side by side (up to 4 at a time, some 1.4 GB of memory each; AIW_JOBS=1 for one after another).
If <clean maps dir> also has '(4)TestSandbox.w3x' (MapGen's sandbox with the cm_layer hero edits), the sandbox is
rebuilt too through build_sandbox.py (Varian, level 20, Kyrestia / Xavius, Keleseth's Gul'dan kit, the Void and the Highborne ...).

pjass (JASS syntax checker) is optional: set AIW_PJASS=<path to pjass.exe>, or put pjass on PATH.
Without it the script is checked by MapGen\\jasscheck.py (a pjass-like syntax / type checker) when MapGen is there;
the ExecuteFunc target check always runs.
"""
import contextlib, io, os, re, sys, glob, shutil, subprocess
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import patch_map

GITHUB_MAX = 100 * 1024 * 1024      # the repo keeps the built maps and GitHub refuses larger files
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

def _map_job(src, dst, last):
    """one map in a process of its own: (size, script ok, missing functions, checker's line, notes printed)"""
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        size = patch_map.build(src, dst, last=last)
        ok, missing, line = check(last)
    return size, ok, missing, line, said.getvalue()

def _sandbox_job(src, dst):
    import build_sandbox
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        code = build_sandbox.build(src, dst)
    return code, said.getvalue()

def main(src_dir, out_dir):
    # 1. Scripts\<race>.ai from Blizzard's 1.31 AIs (ref_131) -> out\*.ai
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_ai.py')], check=True)
    os.makedirs(out_dir, exist_ok=True)
    maps = sorted(glob.glob(os.path.join(src_dir, '(12)*_6v6_AI.w3x')))
    if not maps:
        sys.exit('no (12)*_6v6_AI.w3x maps in ' + src_dir)
    # the races' vendored files are made here, once, before several maps read them
    import vd_assets, hb_assets, ng_assets, nb_assets, he_assets, mpqwrite
    vd_assets.files()
    hb_assets.files()
    ng_assets.files()
    nb_assets.files()
    he_assets.files()
    mpqwrite.prune()
    scripts = os.path.join(os.path.dirname(HERE), '_build', 'scripts')
    os.makedirs(scripts, exist_ok=True)
    jobs = int(os.environ.get('AIW_JOBS') or max(1, min(4, (os.cpu_count() or 4) // 3)))
    sandbox = os.path.join(src_dir, '(4)TestSandbox.w3x')
    bad = 0
    with ProcessPoolExecutor(jobs) as pool:
        # 2. patch war3map.j / .w3a / .w3u / war3mapMisc.txt, add the races and the .ai scripts; 3. verify the script
        got = [(src, pool.submit(_map_job, src, os.path.join(out_dir, os.path.basename(src)),
                                 os.path.join(scripts, os.path.basename(src)[:-4] + '.j'))) for src in maps]
        # 4. the Test Sandbox (no AIW layer: its own chain of sandbox layers)
        box = pool.submit(_sandbox_job, sandbox, os.path.join(out_dir, '(4)TestSandbox.w3x')) if os.path.isfile(sandbox) else None
        for src, job in got:
            size, ok, missing, last, said = job.result()
            status = 'OK' if ok and not missing else 'FAIL'
            if status == 'FAIL':
                bad += 1
            print(said, end='')
            print('%-34s %s  %d bytes  %s  missing=%s' % (os.path.basename(src), status, size, last, missing), flush=True)
        if box:
            code, said = box.result()
            print(said, end='')
            bad += 1 if code else 0
    for name in [os.path.basename(x) for x in maps] + ['(4)TestSandbox.w3x']:
        p = os.path.join(out_dir, name)
        if os.path.isfile(p) and os.path.getsize(p) > GITHUB_MAX:
            print('TOO BIG FOR GITHUB (100 MB per file): %s, %d bytes' % (name, os.path.getsize(p)))
            bad += 1
    shutil.copyfile(os.path.join(scripts, os.path.basename(maps[-1])[:-4] + '.j'), os.path.join(HERE, 'last_war3map.j'))
    print('failed:', bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(HERE))
