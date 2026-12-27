"""The Highborne in the war3map.j of the 12-player maps (inject, used by patch_map.build), the search for ids that differ
only in letter case (case_clashes, used by patch_map.build and rc_sandbox.py), and the [HIGHBORNE TEST] map: a finished
12-player map - it has the Void and the Highborne since 2026-12-23 - with the test commands and log of vd_debug.j
(-vgold, -vfast, -vsee, -vlvl N, -vunit XXXX, -vinfo, -vlog); its commands that show a race (-vall, -varmy and what they
play: -vbirth, -vwork, -vdie, -vdo) show the Highborne here.

usage (from _aiw_src):  python -I hb_debug.py [finished map.w3x] [dst.w3x]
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

SRC = os.path.join(os.path.dirname(HERE), '(12)GreatRiver_6v6_AI.w3x')
DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'AIWarDebug', '(12)GreatRiver_HB7.w3x')
NAME = '[HIGHBORNE TEST 7] Great River 6v6'

# what -vall and -varmy show, in rows of five and of four
BUILDINGS = 'hB20 hB21 hB22 hB23 hB24 hB26 hB25 hB27 hB29 hB28 hB30 hB33 hB32 hB31 hB34'.split()
ARMY = ['hB%02d' % i for i in range(1, 17)] + ['HH%02d' % i for i in range(1, 5)]

sub1 = vd_debug.sub1


def shown(j):
    """the commands of vd_debug.j that show the race of the Void show the Highborne"""
    for made, plays, ids in (('VD_ShowAll', 'VD_ShowPlay', BUILDINGS), ('VD_ShowArmy', 'VD_ShowDo', ARMY)):
        a = j.index('function %s takes' % made)
        old = re.search(r'local string ids = "(\w+)"', j[a:]).group(1)
        j = sub1(j, 'local string ids = "%s"' % old, 'local string ids = "%s"' % ''.join(ids))
        for name in (made, plays):
            a = j.index('function %s takes' % name)
            b = j.index('endfunction', a)
            j = j[:a] + sub1(j[a:b], 'exitwhen i >= %d' % (len(old) // 4), 'exitwhen i >= %d' % len(ids)) + j[b:]
    j = sub1(j, '"all buildings of the Void; ', '"all buildings of the Highborne; ')
    return sub1(j, '"every unit and hero of the Void; ', '"every unit and hero of the Highborne; ')


def inject(j):
    """the Highborne script into a map that has the Void (vd_debug.inject)"""
    if 'function HB_Init takes' in j:
        return j
    assert 'function VD_Init takes' in j, 'the Highborne go into a map that has the Void'
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read().replace('\r\n', '\n')
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    glob = rd('hb_globals.j')
    j = j[:g.end()] + nl.join('    ' + x if x.strip() else x for x in glob.strip('\n').split('\n')) + nl + j[g.end():]
    i = j.index('function main takes nothing returns nothing')
    import hb_data
    j = j[:i] + hb_data.code(rd('hb_code.j')).replace('\n', nl) + nl + j[i:]
    # Highborne players get their start from HB_StartAll, like Void players from VD_StartAll
    j = sub1(j, '            if VD_Is[index] then' + nl,
             '            if VD_Is[index] or HB_Is[index] then' + nl)
    j = sub1(j, '    call ExecuteFunc("VD_Detect")' + nl,
             '    call ExecuteFunc("VD_Detect")' + nl + '    call ExecuteFunc("HB_Detect")' + nl)
    j = sub1(j, '    call ExecuteFunc("VD_StartAll")' + nl,
             '    call ExecuteFunc("VD_StartAll")' + nl + '    call ExecuteFunc("HB_StartAll")' + nl)
    # the melee rules count a Highborne hall as a town hall
    j = sub1(j, "(t == 'uV20' or t == 'uV21' or t == 'uV22')",
             "(t == 'uV20' or t == 'uV21' or t == 'uV22' or t == 'hB20' or t == 'hB21' or t == 'hB22')")
    j = sub1(j, '            if VD_Is[i] then' + nl + '                set VDM_N = 0',
             '            if VD_Is[i] or HB_Is[i] then' + nl + '                set VDM_N = 0')
    # hero limit (hl_code.j): the current copy counts the Highborne halls as tier 2 and 3
    a = j.index('function HL_Allowed takes integer p returns integer')
    b = j.index('endfunction', j.index('function HL_Init takes nothing returns nothing')) + len('endfunction')
    hl = rd('hl_code.j')
    j = j[:a] + hl[hl.index('function HL_Allowed'):].rstrip('\n').replace('\n', nl) + j[b:]
    # with the globals the source map's older copy did not have
    decl = re.compile(r'^\s*(?:constant\s+)?\w+\s+(?:array\s+)?(\w+)')
    have = {m.group(1) for m in (decl.match(x) for x in j[:j.index('endglobals')].split('\n')) if m}
    new = [x for x in rd('hl_globals.j').strip('\n').split('\n')
           if x.strip() and not x.lstrip().startswith('//') and decl.match(x).group(1) not in have]
    if new:
        g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
        j = j[:g.end()] + nl.join('    ' + x for x in new) + nl + j[g.end():]
    # the Highborne heroes are altar heroes: Racial Hero (A4R0, +main attribute with food)
    j = sub1(j, " or id == 'HV03' or id == 'HV04'",
             " or id == 'HV03' or id == 'HV04' or id == 'HH01' or id == 'HH02' or id == 'HH03' or id == 'HH04'")
    j = sub1(j, '    call ExecuteFunc("VD_Init")' + nl,
             '    call ExecuteFunc("VD_Init")' + nl + '    call ExecuteFunc("HB_Init")' + nl)
    return j


def case_clashes(w3u, w3a, w3q, w3t=None, w3h=None):
    """object ids (stock and the map's own) equal but for letter case. The game keeps one set of names, tips, icons
    and requirements for such a pair: with the Servant hB01 and Jarod HB01 the Servant needed the Free Hero Slot
    (Highborne test 1, 2026-12-21). Returns one line per pair that has a custom object in it."""
    import w3o, w3a as w3a_mod, slk
    seen = {}
    for f, col in (('Units/UnitData.slk', 'unitID'), ('Units/ItemData.slk', 'itemID'), ('Units/AbilityData.slk', 'alias'),
                   ('Units/UpgradeData.slk', 'upgradeid'), ('Units/AbilityBuffData.slk', 'alias')):
        for r in slk.load(f)[1]:
            if r.get(col):
                seen.setdefault(r[col], 'stock')
    for data, mod in ((w3u, w3o), (w3t, w3o), (w3h, w3o), (w3a, w3a_mod), (w3q, w3a_mod)):
        if data:
            for o in mod.parse(data)['_order']:
                seen[o] = 'custom'
    groups = {}
    for k, v in seen.items():
        groups.setdefault(k.lower(), []).append((k, v))
    return ['%s' % ', '.join('%s (%s)' % x for x in sorted(g)) for g in groups.values()
            if len(g) > 1 and any(v == 'custom' for _, v in g)]


def build(src=SRC, dst=DST):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
    assert 'function HB_Init takes' in j, 'not a finished map: the Highborne are missing'
    j = shown(vd_debug.inject(j))   # the test commands and log (the map already has the Void)
    # the test map's greeting and -vinfo know the Highborne
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    j = sub1(j, '            else' + nl + '                call VD_Say(p, "[VOID TEST] You are NOT the Void - set your '
             'Handicap to 90% in the lobby to play it.")' + nl,
             '            elseif HB_Is[i] then' + nl + '                call VD_Say(p, "[HIGHBORNE TEST] You are the '
             'Highborne. Chat: -vall (every building)  -vbirth  -vwork  -vdie  -varmy (every unit and hero)  -vdo attack  '
             '-vgold  -vfast  -vlvl 10  -vunit HH01  -vsee  -vinfo")' + nl + '            else' + nl
             + '                call VD_Say(p, "[TEST] Handicap 90% = the Void, 80% = the Highborne (set it in the '
             'lobby).")' + nl)
    j = sub1(j, '        else' + nl + '            call VD_Say(p, "You are NOT the Void (set Handicap 90% in the lobby).")'
             + nl, '        elseif HB_Is[GetPlayerId(p)] then' + nl + '            call VD_Say(p, "You are the '
             'Highborne.")' + nl + '        else' + nl + '            call VD_Say(p, "You are neither the Void (Handicap '
             '90%) nor the Highborne (80%).")' + nl)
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


if __name__ == '__main__':
    args = sys.argv[1:]
    n = build(*args) if args else build()
    print('written %s (%.1f MB)' % (args[1] if len(args) > 1 else DST, n / 1048576.0))
