"""Put the two races of _aiw_src - the Void (vd_data.py, vd_code.j, vd_assets.py) and the Highborne (hb_data.py,
hb_code.j, hb_assets.py) - into (4)TestSandbox.w3x (2026-12-23, user: the new hero halls were missing there):
  * their altars stand in the row of hero houses, at the two places testmap.py leaves free (RACE_PLACES); each hero is
    hired there like in the other houses, without the hall tier a second and third hero needs in a real game
  * Handicap 90% / 80% in the lobby starts with a Void / Highborne base, and the menu has both under "Race bases" and
    "Heroes" (testmap.py: Race_Base r = 4 / 5, RACE_HEROES)
The 12 6v6 maps get the races through patch_map.py (build) and must NOT be fed to this script.

usage: python -I rc_sandbox.py [map.w3x] [out.w3x]       (default: ..\\(4)TestSandbox.w3x, patched in place)
Run it LAST, after dm_sandbox.py (build_sandbox.py does), as patch_map.py adds the races after everything else."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
from mpq import MPQ
import mpqwrite
import w3o
import vd_assets, vd_data, vd_debug
import hb_assets, hb_data, hb_debug
import vw_data
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')
sub1 = vd_debug.sub1
VOID_HEROES = [vd_data.NHALLISH, vd_data.ANOMALUS, vd_data.AZEROTH, vd_data.DIMENSIUS]
# house id, name, model, scale, heroes, x and y (testmap.py HOUSE_X[4], HOUSE_X[5], HOUSE_Y)
HOUSES = [
    ('n0T9', 'Altar of the Abyss', vd_assets.model_path('altar'), 0.95, VOID_HEROES, -288.0, 2450.0),
    ('n0TA', 'Altar of the Queen', hb_assets.model_path('altar'), 1.0, hb_data.HEROES, 288.0, 2450.0),
]


def inject(j):
    """the two race scripts into the sandbox script (it has no melee start, no hero limit and no AIW layer)"""
    rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read().replace('\r\n', '\n')
    # the real maps' start points: only VD_StartAll / HB_StartAll read them, which the sandbox never calls
    glob = (rd('vd_globals.j').strip('\n') + '\n' + rd('hb_globals.j').strip('\n') + '\nreal array spawnX\nreal array spawnY').split('\n')
    g = re.search(r'^globals[ \t]*\n', j, re.M)
    j = j[:g.end()] + '\n'.join('    ' + x if x.strip() else x for x in glob) + '\n' + j[g.end():]
    i = j.index('function main takes nothing returns nothing')
    j = j[:i] + rd('vd_code.j') + '\n' + rd('hb_code.j') + '\n' + j[i:]
    # Handicap 90% = the Void, 80% = the Highborne: read before the start bases are made
    j = sub1(j, '    call InitHeroes()\n    call SetupPlayers()\n',
             '    call InitHeroes()\n    call ExecuteFunc("VD_Detect")\n    call ExecuteFunc("HB_Detect")\n    call SetupPlayers()\n')
    j = sub1(j, 'function Race_Of takes player pl returns integer\n    local race r = GetPlayerRace(pl)\n',
             'function Race_Of takes player pl returns integer\n    local race r = GetPlayerRace(pl)\n'
             '    if VD_Is[GetPlayerId(pl)] then\n        return 4\n    elseif HB_Is[GetPlayerId(pl)] then\n        return 5\n    endif\n')
    # two of a Void base's five workers are Voidlings (they eat the trees)
    old = '        call CreateUnit(Player(p), peon, x - 240.0 + 120.0 * k, y - 380.0, 270.0)\n'
    j = sub1(j, old, "        if r == 4 and k >= 3 then\n            call GroupAddUnit(VD_Voidlings, CreateUnit(Player(p), '%s', "
             "x - 240.0 + 120.0 * k, y - 380.0, 270.0))\n        else\n    %s        endif\n" % (vd_data.VOIDLING, old))
    # their altars in the row of hero houses
    a = j.index('function CreateShops takes nothing returns nothing')
    b = j.index('endfunction', a)
    j = j[:b] + ''.join("    call Shop('%s', %.1f, %.1f, \"%s\")\n" % (h[0], h[5], h[6], h[1]) for h in HOUSES) + j[b:]
    # altar heroes: Racial Hero (A4R0, + main attribute with food)
    j = sub1(j, "    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar'",
             "    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar'"
             + ''.join(" or id == '%s'" % h for h in VOID_HEROES + hb_data.HEROES))
    return sub1(j, '    call ExecuteFunc("DMG_Init")\n',
                '    call ExecuteFunc("DMG_Init")\n    call ExecuteFunc("VD_Init")\n    call ExecuteFunc("HB_Init")\n')


def houses(w3u_bytes, far_buy):
    """the two altars as hero houses (testmap.py house_units), and heroes that need no hall"""
    u = w3o.parse(w3u_bytes)
    for hid, name, model, scale, heroes, _, _ in HOUSES:
        assert hid not in u, hid
        w3o.new_object(u, hid, 'ntav', [
            ('unam', 3, name), ('utip', 3, name), ('ides', 3, 'Test: hire heroes.'), ('useu', 3, ','.join(heroes)),
            ('uabi', 3, far_buy), ('umdl', 3, model), ('usca', 1, scale)])
        for h in heroes:
            for f, t, v in (('ureq', 3, ''), ('urqc', 0, 1), ('urq1', 3, ''), ('urq2', 3, '')):
                w3o.set_field(u, h, f, t, v)
    return w3o.write(u)


def build(src, dst):
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    assert 'function AW_Init' not in j, 'this is an AIW map - use install_all.py / patch_map.py instead'
    assert 'function DMG_Init' in j, 'run dm_sandbox.py first'
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    j = inject(j.replace('\r\n', '\n'))
    bad = [l for l in j.split('\n') if re.search(r'(?<![\w.])\d+\.?\d*[eE][+-]?\d', l.split('//')[0])]
    assert not bad, bad[:5]                                     # the game's parser has no exponent numbers
    names = m.listfile()
    rd = lambda n: m.read(n) if n in names else None
    old = w3o.parse(rd('war3map.w3u'))
    far_buy = next(x[2] for x in old['n0T4']['mods'] if x[0] == 'uabi')
    import gamedata
    gamedata.keep = True            # the game's tables read from here on stay in ref_124 for machines without the game
    a, u, q, b = vd_data.apply(rd('war3map.w3a'), rd('war3map.w3u'), rd('war3map.w3q'), rd('war3map.w3b'))
    a, u, q, h = hb_data.apply(a, u, q, rd('war3map.w3h'))
    u = houses(u, far_buy)
    clash = hb_debug.case_clashes(u, a, q, rd('war3map.w3t'), h)
    assert not clash, clash                                     # ids that differ only in letter case mix their data
    files = dict(vd_assets.files())
    files.update(hb_assets.files())
    probs = vd_assets.check(files)
    if probs:
        raise SystemExit('race model problems:\n  ' + '\n  '.join(probs[:30]))
    imp = rd('war3map.imp')
    for k in sorted(files):
        imp = vw_data.imp_add(imp, k)
    replace = {'war3map.j': j.replace('\n', nl).encode('utf-8'), 'war3map.w3a': a, 'war3map.w3u': u, 'war3map.w3q': q,
               'war3map.w3b': b, 'war3map.w3h': h, 'war3map.imp': imp, 'war3map.w3i': vd_debug.unfix_players(rd('war3map.w3i'))}
    replace.update(files)
    last = os.path.join(HERE, 'last_sandbox.j')
    with open(last + '.tmp', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    os.replace(last + '.tmp', last)
    tmp = dst + '.patched'
    size = mpqwrite.build(src, tmp, replace)
    m.f.close()
    os.replace(tmp, dst)
    ok, missing, pj = check(last)
    print('%-28s %s  %d bytes  %s  missing=%s  (Void + Highborne, %d files)' % (
        os.path.basename(dst), 'OK' if ok and not missing else 'FAIL', size, pj, missing, len(files)))
    return 0 if ok and not missing else 1


if __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    sys.exit(build(s, sys.argv[2] if len(sys.argv) > 2 else s))
