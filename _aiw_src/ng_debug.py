"""The Naga in the war3map.j of the 12-player maps (inject, used by patch_map.build) and the [NAGA TEST] map: a finished
12-player map - it has the three races - with the test commands and log of vd_debug.j (-vgold, -vfast, -vsee, -vlvl N,
-vunit XXXX, -vinfo, -vlog); its commands that show a race (-vall, -varmy and what they play: -vbirth, -vwork, -vdie,
-vdo) show the Naga here, and -vtide turns the sea at once. It watches the computers like the [AI TEST] map (ra_debug.py:
-vgo, -vai): when no computer has a new race from the lobby, one enemy computer gets the Naga. Its log is
CustomMapData\\AIWarNaga\\logN.txt.

usage (from _aiw_src):  python -I ng_debug.py [finished map.w3x] [dst.w3x]
To test a change of the race, make the finished map first:  python -I patch_map.py ..\\backup_before_aiw\\<map> <out.w3x>
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
sys.path.append(MAPGEN)
from mpq import MPQ
import mpqwrite
import vd_debug
import ra_debug

SRC = os.path.join(os.path.dirname(HERE), '(12)GreatRiver_6v6_AI.w3x')
DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'AIWarDebug', '(12)GreatRiver_NG2.w3x')
NAME = '[NAGA TEST 2] Great River 6v6'

# what -vall and -varmy show, in rows of five and of four
BUILDINGS = 'nG20 nG21 nG22 nG23 nG24 nG26 nG25 nG27 nG28 nG29 nG30 nG31 nG33 nG32 nG34'.split()
ARMY = ['nG%02d' % i for i in range(1, 18)] + ['HG%02d' % i for i in range(1, 5)]

sub1 = vd_debug.sub1


def shown(j):
    """the commands of vd_debug.j that show the race of the Void show the Naga"""
    for made, plays, ids in (('VD_ShowAll', 'VD_ShowPlay', BUILDINGS), ('VD_ShowArmy', 'VD_ShowDo', ARMY)):
        a = j.index('function %s takes' % made)
        old = re.search(r'local string ids = "(\w+)"', j[a:]).group(1)
        j = sub1(j, 'local string ids = "%s"' % old, 'local string ids = "%s"' % ''.join(ids))
        for name in (made, plays):
            a = j.index('function %s takes' % name)
            b = j.index('endfunction', a)
            j = j[:a] + sub1(j[a:b], 'exitwhen i >= %d' % (len(old) // 4), 'exitwhen i >= %d' % len(ids)) + j[b:]
    j = sub1(j, '"all buildings of the Void; ', '"all buildings of the Naga; ')
    return sub1(j, '"every unit and hero of the Void; ', '"every unit and hero of the Naga; ')


def inject(j):
    """the Naga script into a map that has the Void and the Highborne (vd_debug.inject, hb_debug.inject)"""
    if 'function NG_Init takes' in j:
        return j
    assert 'function HB_Init takes' in j, 'the Naga go into a map that has the Highborne'
    import ng_data
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read().replace('\r\n', '\n')
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    glob = rd('ng_globals.j')
    j = j[:g.end()] + nl.join('    ' + x if x.strip() else x for x in glob.strip('\n').split('\n')) + nl + j[g.end():]
    # Naga players get their start from NG_StartAll, like Void players from VD_StartAll
    j = sub1(j, '            if VD_Is[index] or HB_Is[index] then' + nl,
             '            if VD_Is[index] or HB_Is[index] or NG_Is[index] then' + nl)
    j = sub1(j, '    call ExecuteFunc("HB_Detect")' + nl,
             '    call ExecuteFunc("HB_Detect")' + nl + '    call ExecuteFunc("NG_Detect")' + nl)
    j = sub1(j, '    call ExecuteFunc("HB_StartAll")' + nl,
             '    call ExecuteFunc("HB_StartAll")' + nl + '    call ExecuteFunc("NG_StartAll")' + nl)
    # the melee rules count a Naga hall as a town hall
    j = sub1(j, "or t == 'hB20' or t == 'hB21' or t == 'hB22')",
             "or t == 'hB20' or t == 'hB21' or t == 'hB22' or t == 'nG20' or t == 'nG21' or t == 'nG22')")
    j = sub1(j, '            if VD_Is[i] or HB_Is[i] then' + nl + '                set VDM_N = 0',
             '            if VD_Is[i] or HB_Is[i] or NG_Is[i] then' + nl + '                set VDM_N = 0')
    # the Naga heroes are altar heroes: Racial Hero (A4R0, +main attribute with food)
    j = sub1(j, " or id == 'HH03' or id == 'HH04'",
             " or id == 'HH03' or id == 'HH04' or id == 'HG01' or id == 'HG02' or id == 'HG03' or id == 'HG04'")
    j = sub1(j, '    call ExecuteFunc("HB_Init")' + nl,
             '    call ExecuteFunc("HB_Init")' + nl + '    call ExecuteFunc("NG_Init")' + nl)
    # the hero limit (hl_code.j, put in by hb_debug.inject) knows the Naga halls
    assert "id == 'nG22'" in j and "id == 'nG21'" in j, 'hl_code.j without the Naga halls'
    i = j.index('function main takes nothing returns nothing')
    return j[:i] + ng_data.code(rd('ng_code.j')).replace('\n', nl) + nl + j[i:]


def build(src=SRC, dst=DST):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
    assert 'function NG_Init takes' in j, 'not a finished map: the Naga are missing'
    j = shown(ra_debug.inject(j, 1, 3))    # the test commands and log, and the report of the computers
    j = sub1(j, 'call PreloadGenEnd("AIWarAI\\\\log"', 'call PreloadGenEnd("AIWarNaga\\\\log"')
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    # the test map's greeting and -vinfo know the Naga
    j = sub1(j, '    call TimerStart(CreateTimer(), 10.0, false, function RAD_Hello)' + nl,
             '    call TimerStart(CreateTimer(), 10.0, false, function RAD_Hello)' + nl
             + '    call TimerStart(CreateTimer(), 3.0, false, function VD_Hello)' + nl)
    j = sub1(j, '            else' + nl + '                call VD_Say(p, "[VOID TEST] You are NOT the Void - set your '
             'Handicap to 90% in the lobby to play it.")' + nl,
             '            elseif NG_Is[i] then' + nl + '                call VD_Say(p, "[NAGA TEST] You are the '
             'Naga. Chat: -vall (every building)  -vbirth  -vwork  -vdie  -varmy (every unit and hero)  -vdo attack  '
             '-vtide (turn the sea)  -vgold  -vfast  -vlvl 10  -vunit HG01  -vsee  -vinfo")' + nl + '            else' + nl
             + '                call VD_Say(p, "[TEST] Handicap 90% = the Void, 80% = the Highborne, 70% = the Naga (set it in '
             'the lobby).")' + nl)
    j = sub1(j, '        else' + nl + '            call VD_Say(p, "You are NOT the Void (set Handicap 90% in the lobby).")'
             + nl, '        elseif NG_Is[GetPlayerId(p)] then' + nl + '            call VD_Say(p, "You are the '
             'Naga. The flood has " + I2S(NG_SN) + " sources and " + I2S(NG_AN) + " sheets of water.")' + nl + '        else' + nl
             + '            call VD_Say(p, "You are none of the new races (Handicap 90%, 80%, 70%).")' + nl)
    j = tide_command(j, nl)
    j = sub1(j, 'call SetMapName("%s")' % old, 'call SetMapName("%s")' % NAME)
    w3i = m.read('war3map.w3i')
    assert w3i.count(old.encode() + b'\0') == 1
    w3i = w3i.replace(old.encode() + b'\0', NAME.encode() + b'\0', 1)
    bad = [l for l in j.split('\n') if re.search(r'(?<![\w.])\d+\.?\d*[eE][+-]?\d', l.split('//')[0])]
    if bad:
        raise SystemExit('exponent numbers in the script:\n  ' + '\n  '.join(bad[:10]))
    import jasscheck
    errs = jasscheck.check(j, 'war3map.j', jasscheck.load_env())
    if errs:
        raise SystemExit('JASS errors:\n  ' + '\n  '.join(errs[:30]))
    replace = {'war3map.j': j.encode('utf-8'), 'war3map.w3i': w3i}
    m.f.close()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(os.path.splitext(dst)[0] + '.j', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    return mpqwrite.build(src, dst, replace)


def tide_command(j, nl):
    """-vtide: the sea turns at once"""
    a = j.index('function VD_OnChat takes')
    b = j.index('endfunction', a)
    body = j[a:b]
    m = re.search(r'^( *)if s == "-vgold" then', body, re.M) or re.search(r'^( *)if \w+ == "-v\w+" then', body, re.M)
    pad, line = m.group(1), m.group(0)
    var = re.search(r'if (\w+) ==', line).group(1)
    body = body.replace(line, '%sif %s == "-vtide" then%s%s    call NG_Turn()%s%sendif%s%s' % (
        pad, var, nl, pad, nl, pad, nl, line), 1)
    return j[:a] + body + j[b:]


if __name__ == '__main__':
    args = sys.argv[1:]
    n = build(*args) if args else build()
    print('written %s (%.1f MB)' % (args[1] if len(args) > 1 else DST, n / 1048576.0))
