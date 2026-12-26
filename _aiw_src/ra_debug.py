"""The [AI TEST] map: a finished 12-player map with the test commands and log of vd_debug.j, plus ra_debug.j for the
computers of the new races (ra_code.j). When no computer got one of them in the lobby (their Handicaps), the map gives
them to the first enemy computers (RAD_Most of them, the first gets race RAD_First of RA_Race, the next the race after
it). The log is CustomMapData\\AIWarAI\\logN.txt. ng_debug.py and nb_debug.py put the same into the test maps of their
races.

usage (from _aiw_src):  python -I ra_debug.py <finished map.w3x> <dst.w3x> [number of the test]
The finished map comes from  python -I patch_map.py ..\\backup_before_aiw\\<map> <out.w3x>
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(os.path.dirname(HERE), 'MapGen'))
from mpq import MPQ
import mpqwrite
import vd_debug

sub1 = vd_debug.sub1

GLOBALS = '''integer RAD_P = 0
integer RAD_I = 0
integer RAD_Go = 0
integer array RAD_G
integer array RAD_W
integer array RAD_S
boolean RAD_Show = false
boolean RAD_Pause = false
boolean RAD_Forced = false
integer RAD_Most = 3
integer RAD_First = 1
integer RAD_Kins = 5'''


def inject(j, most=4, first=1):
    assert 'function RA_StartAI takes' in j, 'not a finished map: the computers of the new races are missing'
    j = vd_debug.inject(j)
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    j = j[:g.end()] + nl.join('    ' + x for x in GLOBALS.replace('RAD_Most = 3', 'RAD_Most = %d' % most)
                                 .replace('RAD_First = 1', 'RAD_First = %d' % first).split('\n')) + nl + j[g.end():]
    code = open(os.path.join(HERE, 'ra_debug.j'), encoding='utf-8').read().replace('\r\n', '\n')
    i = j.index('function main takes nothing returns nothing')
    j = j[:i] + code.replace('\n', nl) + nl + j[i:]
    j = sub1(j, 'boolean RA_Debug = false', 'boolean RA_Debug = true')
    j = sub1(j, 'string RA_NoteFn = ""', 'string RA_NoteFn = "RAD_Note"')
    detect = ''.join('    call ExecuteFunc("%s_Detect")' % x + nl for x in ('VD', 'HB', 'NG', 'NB'))
    j = sub1(j, detect, '    call ExecuteFunc("RAD_Before")' + nl + detect + '    call ExecuteFunc("RAD_Force")' + nl)
    j = sub1(j, '    call ExecuteFunc("VD_DebugInit")' + nl,
             '    call ExecuteFunc("VD_DebugInit")' + nl + '    call ExecuteFunc("RAD_Init")' + nl)
    j = sub1(j, 'call PreloadGenEnd("AIWarVoid\\\\log"', 'call PreloadGenEnd("AIWarAI\\\\log"')
    # the greeting is RAD_Hello's; the worker and lumber lines of vd_debug.j are for people (computers: four minutes)
    j = sub1(j, '    call TimerStart(CreateTimer(), 3.0, false, function VD_Hello)' + nl, '')
    j = sub1(j, "    if GetUnitTypeId(u) == 'uV01' or GetUnitTypeId(u) == 'uV02' then" + nl + '        set s = "Naaru order "',
             "    if (GetUnitTypeId(u) == 'uV01' or GetUnitTypeId(u) == 'uV02') and (RA_T < 240.0 or "
             "RA_Race[GetPlayerId(GetOwningPlayer(u))] == 0) then" + nl + '        set s = "Naaru order "')
    j = sub1(j, 'if l > VD_LumLast[i] and VD_LumLast[i] > 0', 'if RA_Race[i] == 0 and l > VD_LumLast[i] and VD_LumLast[i] > 0')
    return j


def build(src, dst, number='1'):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
    name = '[AI TEST %s] Great River 6v6' % number
    if 'GreatRiver' not in os.path.basename(src):
        name = '[AI TEST %s] ' % number + re.sub(r'\s*\(.*$', '', old)
    j = sub1(inject(j), 'call SetMapName("%s")' % old, 'call SetMapName("%s")' % name)
    w3i = m.read('war3map.w3i')
    assert w3i.count(old.encode() + b'\0') == 1
    w3i = w3i.replace(old.encode() + b'\0', name.encode() + b'\0', 1)
    import jasscheck
    errs = jasscheck.check(j, 'war3map.j', jasscheck.load_env())
    if errs:
        raise SystemExit('JASS errors:\n  ' + '\n  '.join(errs[:30]))
    replace = {'war3map.j': j.encode('utf-8'), 'war3map.w3i': w3i}
    m.f.close()
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(os.path.splitext(dst)[0] + '.j', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    return mpqwrite.build(src, dst, replace)


if __name__ == '__main__':
    n = build(*sys.argv[1:4])
    print('written %s (%.1f MB)' % (sys.argv[2], n / 1048576.0))
