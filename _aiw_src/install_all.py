"""Install AIWar into every 6v6 map: build from <backup dir>, write over the map in AIWar\\,
check each script with pjass and that every ExecuteFunc target exists.
usage: python -I install_all.py <backup dir>
"""
import os, re, sys, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import patch_map

PJASS = r'C:\Users\Admin\Downloads\Warcraft-3-131\x86\JassHelper\pjass.exe'
MAPS = os.path.dirname(HERE)
REF = os.path.join(HERE, 'ref_131')

def check(script_path):
    r = subprocess.run([PJASS, os.path.join(REF, 'common.j'), os.path.join(REF, 'Blizzard.j'), script_path],
                       capture_output=True, text=True)
    ok = 'Parse successful' in r.stdout.splitlines()[-1]
    j = open(script_path, encoding='utf-8').read()
    defs = set(re.findall(r'^function (\w+)', j, re.M))
    missing = [n for n in re.findall(r'ExecuteFunc\("(\w+)"\)', j) if n not in defs]
    return ok, missing, r.stdout.strip().splitlines()[-1]

def main(backup):
    bad = 0
    for src in sorted(glob.glob(os.path.join(backup, '(12)*_6v6_AI.w3x'))):
        name = os.path.basename(src)
        dst = os.path.join(MAPS, name)
        size = patch_map.build(src, dst)
        ok, missing, last = check(os.path.join(HERE, 'last_war3map.j'))
        status = 'OK' if ok and not missing else 'FAIL'
        if status == 'FAIL':
            bad += 1
        print('%-34s %s  %d bytes  %s  missing=%s' % (name, status, size, last, missing))
    print('failed:', bad)

if __name__ == '__main__':
    main(sys.argv[1])
