"""Build the [VOID TEST] map: the finished 12-player Great River + the Void race (vd_data.py, vd_code.j) + the test
commands and log of vd_debug.j.  patch_map.build puts the Void into the real maps with inject(debug=False); this map adds the test commands.

usage (from _aiw_src):  python -I vd_debug.py [src.w3x] [dst.w3x]
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
sys.path.append(MAPGEN)
from mpq import MPQ
import mpqwrite
import vd_data
import hl_data
import vd_assets
import vw_data

SRC = os.path.join(os.path.dirname(HERE), '(12)GreatRiver_6v6_AI.w3x')
DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'AIWarDebug', '(12)GreatRiver_VOID12.w3x')
NAME = '[VOID TEST 12] Great River 6v6'


def sub1(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new)


def inject(j, debug=True):
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    if 'function VD_Init takes' in j:
        # a finished map already has the Void (patch_map.build): add only the test commands and log
        if not debug or 'function VD_DebugInit' in j:
            return j
        code = open(os.path.join(HERE, 'vd_debug.j'), encoding='utf-8').read().replace('\r\n', '\n')
        i = j.index('function main takes nothing returns nothing')
        j = j[:i] + code.replace('\n', nl) + nl + j[i:]
        return sub1(j, '    call ExecuteFunc("VD_Init")', '    call ExecuteFunc("VD_Init")' + nl + '    call ExecuteFunc("VD_DebugInit")')
    rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read().replace('\r\n', '\n')
    glob = rd('vd_globals.j')
    code = vd_data.code(rd('vd_code.j')) + ('\n' + rd('vd_debug.j') if debug else '')
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    j = j[:g.end()] + nl.join('    ' + x if x.strip() else x for x in glob.strip('\n').split('\n')) + nl + j[g.end():]
    i = j.index('function main takes nothing returns nothing')
    j = j[:i] + code.replace('\n', nl) + nl + j[i:]
    # Void players get their start from VD_StartAll, not from the race starts
    j = sub1(j, '            set r = GetPlayerRace(p)' + nl + '            if r == RACE_HUMAN then',
             '            set r = GetPlayerRace(p)' + nl + '            if VD_Is[index] then' + nl
             + '                // the Void (vd_code.j VD_StartAll)' + nl + '            elseif r == RACE_HUMAN then')
    j = sub1(j, 'function Trig_Melee_Initialization_Actions takes nothing returns nothing' + nl,
             'function Trig_Melee_Initialization_Actions takes nothing returns nothing' + nl
             + '    call ExecuteFunc("VD_Detect")' + nl)
    j = sub1(j, '    call StartingUnitsNoHero()' + nl,
             '    call StartingUnitsNoHero()' + nl + '    call ExecuteFunc("VD_StartAll")' + nl)
    # the melee rules count a Void hall as a town hall (vd_code.j VDM_InitVictoryDefeat)
    j = sub1(j, '    call MeleeInitVictoryDefeat()' + nl, '    call ExecuteFunc("VDM_InitVictoryDefeat")' + nl)
    # hero limit (hl_code.j): the source map has an older copy; the current one (Void halls are tier 2 and 3, a
    # refunded hero is offered again) takes its place, with its globals (hl_globals.j)
    if 'integer HL_N = 0' not in j:
        g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
        j = j[:g.end()] + nl.join('    ' + x for x in rd('hl_globals.j').strip('\n').split('\n')) + nl + j[g.end():]
    a = j.index('function HL_Allowed takes integer p returns integer')
    b = j.index('endfunction', j.index('function HL_Init takes nothing returns nothing')) + len('endfunction')
    hl = rd('hl_code.j')
    j = j[:a] + hl[hl.index('function HL_Allowed'):].rstrip('\n').replace('\n', nl) + j[b:]
    # the Void heroes are altar heroes: Racial Hero (A4R0, +main attribute with food)
    j = sub1(j, "    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar'",
             "    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar' or id == 'HV01' or id == 'HV02'"
             " or id == 'HV03' or id == 'HV04'")
    old = '    call ExecuteFunc("DMG_Init")'
    new = old + nl + '    call ExecuteFunc("VD_Init")' + (nl + '    call ExecuteFunc("VD_DebugInit")' if debug else '')
    j = sub1(j, old, new)
    return j


def unfix_players(w3i):
    """clear the w3i flag 0x20 "fixed player settings": with it the 1.31 lobby locks every Handicap at 100%,
    so nobody can pick the Void (teams also become changeable in the lobby; the default teams stay)"""
    import struct
    p = 12
    for _ in range(4):
        p = w3i.index(b'\0', p) + 1
    p += 4 * 8 + 4 * 4 + 8
    flags = struct.unpack_from('<I', w3i, p)[0]
    assert flags & 0x40, hex(flags)
    return w3i[:p] + struct.pack('<I', flags & ~0x20) + w3i[p + 4:]


def build(src=SRC, dst=DST):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
    has_void = 'function VD_Init takes' in j          # a real map built since the Void went in
    j = inject(j)
    j = sub1(j, 'call SetMapName("%s")' % old, 'call SetMapName("%s")' % NAME)
    w3i = m.read('war3map.w3i')
    assert w3i.count(old.encode() + b'\0') == 1
    w3i = w3i.replace(old.encode() + b'\0', NAME.encode() + b'\0', 1)
    if not has_void:
        w3i = unfix_players(w3i)
    # the game's parser has no exponent numbers (1.0e20): the lobby then says "error reading the map file"
    bad = [l for l in j.split('\n') if re.search(r'(?<![\w.])\d+\.?\d*[eE][+-]?\d', l.split('//')[0])]
    if bad:
        raise SystemExit('exponent numbers in the script:\n  ' + '\n  '.join(bad[:10]))
    import jasscheck
    errs = jasscheck.check(j, 'war3map.j', jasscheck.load_env())
    if errs:
        raise SystemExit('JASS errors:\n  ' + '\n  '.join(errs[:30]))
    names = m.listfile()
    w3q = m.read('war3map.w3q') if 'war3map.w3q' in names else None
    if has_void:
        a, u, q, b = m.read('war3map.w3a'), m.read('war3map.w3u'), w3q, m.read('war3map.w3b')
    else:
        a, u, q, b = vd_data.apply(m.read('war3map.w3a'), m.read('war3map.w3u'), w3q, m.read('war3map.w3b'))
    # the hero slot every hero requires (hl_data.py): the source map may predate it; apply() is idempotent
    u, q, slot_heroes = hl_data.apply(u, q)
    print('hero slot RHL1 on %d heroes' % len(slot_heroes))
    files = {} if has_void else vd_assets.files()
    probs = vd_assets.check(files)
    if probs:
        raise SystemExit('model problems:\n  ' + '\n  '.join(probs[:30]))
    imp = m.read('war3map.imp')
    for k in sorted(files):
        imp = vw_data.imp_add(imp, k)
    replace = {'war3map.j': j.encode('utf-8'), 'war3map.w3i': w3i, 'war3map.w3a': a, 'war3map.w3u': u,
               'war3map.w3q': q, 'war3map.w3b': b, 'war3map.imp': imp}
    replace.update(files)
    m.f.close()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(os.path.splitext(dst)[0] + '.j', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    return mpqwrite.build(src, dst, replace)


if __name__ == '__main__':
    args = sys.argv[1:]
    n = build(*args) if args else build()
    print('written %s (%.1f MB)' % (args[1] if len(args) > 1 else DST, n / 1048576.0))
