"""The Nerubians in the war3map.j of the 12-player maps (inject, used by patch_map.build) and the [NERUBIAN TEST] map: a
finished 12-player map - it has every race - with the test commands and log of vd_debug.j (-vgold, -vfast, -vsee, -vlvl N,
-vunit XXXX, -vinfo, -vlog); its commands that show a race (-vall, -varmy and what they play: -vbirth, -vwork, -vdie,
-vdo) show the Nerubians here, and -vegg lays Egg Sacs at once. It watches the computers like the [AI TEST] map
(ra_debug.py: -vgo, -vai): when no computer has a new race from the lobby, one enemy computer gets the Nerubians. Its log
is CustomMapData\\AIWarNerubians\\logN.txt.

usage (from _aiw_src):  python -I nb_debug.py [finished map.w3x] [dst.w3x]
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
DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'AIWarDebug', '(12)GreatRiver_NB1.w3x')
NAME = '[NERUBIAN TEST 1] Great River 6v6'

# what -vall and -varmy show, in rows of five and of four
BUILDINGS = 'nN20 nN21 nN22 nN23 nN24 nN27 nN28 nN29 nN30 nN26 nN31 nN32 nN25 nN14'.split()
ARMY = ['nN%02d' % i for i in range(1, 14)] + ['nN15', 'nN16'] + ['HN%02d' % i for i in range(1, 5)]

sub1 = vd_debug.sub1


def shown(j, buildings, army, name):
    """the commands of vd_debug.j that show the race of the Void show another"""
    for made, plays, ids in (('VD_ShowAll', 'VD_ShowPlay', buildings), ('VD_ShowArmy', 'VD_ShowDo', army)):
        a = j.index('function %s takes' % made)
        old = re.search(r'local string ids = "(\w+)"', j[a:]).group(1)
        j = sub1(j, 'local string ids = "%s"' % old, 'local string ids = "%s"' % ''.join(ids))
        for fn in (made, plays):
            a = j.index('function %s takes' % fn)
            b = j.index('endfunction', a)
            j = j[:a] + sub1(j[a:b], 'exitwhen i >= %d' % (len(old) // 4), 'exitwhen i >= %d' % len(ids)) + j[b:]
    j = sub1(j, '"all buildings of the Void; ', '"all buildings of the %s; ' % name)
    return sub1(j, '"every unit and hero of the Void; ', '"every unit and hero of the %s; ' % name)


def put_in(j, pre, before, halls, heroes, glob, code):
    """the script of one more race: pre its prefix ('NB'), before that of the race put in last ('NG')"""
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    j = j[:g.end()] + nl.join('    ' + x if x.strip() else x for x in glob.strip('\n').split('\n')) + nl + j[g.end():]
    # its players get their start from XX_StartAll, like Void players from VD_StartAll
    j = sub1(j, 'or %s_Is[index] then' % before + nl, 'or %s_Is[index] or %s_Is[index] then' % (before, pre) + nl)
    for step in ('Detect', 'StartAll', 'Init'):
        j = sub1(j, '    call ExecuteFunc("%s_%s")' % (before, step) + nl,
                 '    call ExecuteFunc("%s_%s")' % (before, step) + nl + '    call ExecuteFunc("%s_%s")' % (pre, step) + nl)
    # the melee rules count its halls as town halls
    m = re.search(r"    if u != VDM_Skip and \((t == 'uV20'[^)]*)\) and GetWidgetLife\(u\) > 0\.405 then", j)
    j = sub1(j, m.group(0), m.group(0).replace(m.group(1), m.group(1) + ''.join(" or t == '%s'" % h for h in halls)))
    j = sub1(j, 'or %s_Is[i] then' % before + nl + '                set VDM_N = 0',
             'or %s_Is[i] or %s_Is[i] then' % (before, pre) + nl + '                set VDM_N = 0')
    # its heroes are altar heroes: Racial Hero (A4R0, +main attribute with food)
    m = re.search(r"    return id == 'Edem' or id == 'Ekee'[^\r\n]*", j)
    j = sub1(j, m.group(0), m.group(0) + ''.join(" or id == '%s'" % h for h in heroes))
    # the hero limit (hl_code.j, put in by hb_debug.inject) knows its halls
    for h in halls[1:]:
        assert "id == '%s'" % h in j, 'hl_code.j without the hall ' + h
    i = j.index('function main takes nothing returns nothing')
    return j[:i] + code.replace('\r\n', '\n').replace('\n', nl) + nl + j[i:]


def rd(name):
    return open(os.path.join(HERE, name), encoding='utf-8').read().replace('\r\n', '\n')


def inject(j):
    """the Nerubian script into a map that has the Naga (ng_debug.inject)"""
    if 'function NB_Init takes' in j:
        return j
    assert 'function NG_Init takes' in j, 'the Nerubians go into a map that has the Naga'
    import nb_data
    return put_in(j, 'NB', 'NG', nb_data.HALLS, nb_data.HEROES, rd('nb_globals.j'), nb_data.code(rd('nb_code.j')))


def test_map(src, dst, name, title, pre, race, handicap, buildings, army, command):
    """a finished map with the test commands showing one race (its number in RA_Race); command = (chat text, JASS, what it does)"""
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
    assert 'function %s_Init takes' % pre in j, 'not a finished map: the %s are missing' % title
    j = shown(ra_debug.inject(j, 1, race), buildings, army, title)    # the test commands and log, the report of the computers
    j = sub1(j, 'call PreloadGenEnd("AIWarAI\\\\log"', 'call PreloadGenEnd("AIWar%s\\\\log"' % title.replace(' ', ''))
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    chat, line, does = command
    # the test map's greeting and -vinfo know the race
    j = sub1(j, '    call TimerStart(CreateTimer(), 10.0, false, function RAD_Hello)' + nl,
             '    call TimerStart(CreateTimer(), 10.0, false, function RAD_Hello)' + nl
             + '    call TimerStart(CreateTimer(), 3.0, false, function VD_Hello)' + nl)
    j = sub1(j, '            else' + nl + '                call VD_Say(p, "[VOID TEST] You are NOT the Void - set your '
             'Handicap to 90% in the lobby to play it.")' + nl,
             '            elseif %s_Is[i] then' % pre + nl + '                call VD_Say(p, "[%s TEST] You are the '
             '%s. Chat: -vall (every building)  -vbirth  -vwork  -vdie  -varmy (every unit and hero)  -vdo attack  '
             '%s (%s)  -vgold  -vfast  -vlvl 10  -vunit %s  -vsee  -vinfo")' % (title.upper(), title, chat, does, army[-1]) + nl
             + '            else' + nl + '                call VD_Say(p, "[TEST] Set your Handicap in the lobby: 90% = the Void, 80% = '
             'the Highborne, 70% = the Naga, 60% = the Nerubians, 50% = the High Elves.")' + nl)
    j = sub1(j, '        else' + nl + '            call VD_Say(p, "You are NOT the Void (set Handicap 90% in the lobby).")'
             + nl, '        elseif %s_Is[GetPlayerId(p)] then' % pre + nl + '            call VD_Say(p, "You are the '
             '%s.")' % title + nl + '        else' + nl
             + '            call VD_Say(p, "You are not the %s (Handicap %s)."' % (title, handicap) + ')' + nl)
    # the race's own command
    a = j.index('function VD_OnChat takes')
    b = j.index('endfunction', a)
    body = j[a:b]
    k = re.search(r'^( *)if (\w+) == "-v\w+" then', body, re.M)
    pad = k.group(1)
    line = line.replace('\n', nl + pad + '    ')
    body = body.replace(k.group(0), '%sif %s == "%s" then%s%s    %s%s%sendif%s%s' % (
        pad, k.group(2), chat, nl, pad, line, nl, pad, nl, k.group(0)), 1)
    j = j[:a] + body + j[b:]
    j = sub1(j, 'call SetMapName("%s")' % old, 'call SetMapName("%s")' % name)
    w3i = m.read('war3map.w3i')
    assert w3i.count(old.encode() + b'\0') == 1
    w3i = w3i.replace(old.encode() + b'\0', name.encode() + b'\0', 1)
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


def build(src=SRC, dst=DST):
    return test_map(src, dst, NAME, 'Nerubians', 'NB', 4, '60%', BUILDINGS, ARMY,
                    ('-vegg', 'call NB_Hoard(GetTriggerPlayer(), 5)', 'lays 5 Egg Sacs'))


if __name__ == '__main__':
    args = sys.argv[1:]
    n = build(*args) if args else build()
    print('written %s (%.1f MB)' % (args[1] if len(args) > 1 else DST, n / 1048576.0))
