"""Put the five races of _aiw_src - the Void (vd_data.py, vd_code.j, vd_assets.py), the Highborne (hb_*), the Naga (ng_*,
since 2026-12-24), the Nerubians (nb_*) and the High Elves (he_*, both since 2026-12-26) - into (4)TestSandbox.w3x
(2026-12-23, user: the new hero halls were missing there):
  * their altars stand in the row of hero houses, at the places testmap.py leaves free (RACE_PLACES); each hero is
    hired there like in the other houses, without the hall tier a second and third hero needs in a real game
  * Handicap 90% / 80% / 70% / 60% / 50% in the lobby starts with a Void / Highborne / Naga / Nerubian / High Elf base,
    and the menu has all five under "Race bases" and "Heroes" (testmap.py: Race_Base r = 4 to 8, RACE_HEROES)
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
import ng_assets, ng_data
import nb_assets, nb_data
import he_assets, he_data
import hl_data, hud_data, lf_data, lv_data
import vw_data
from install_all import check

DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')
sub1 = vd_debug.sub1
VOID_HEROES = [vd_data.NHALLISH, vd_data.ANOMALUS, vd_data.AZEROTH, vd_data.DIMENSIUS]
NAGA_HEROES = [ng_data.VASHJ, ng_data.AZSHARA, ng_data.WAVERIDER, ng_data.NAJENTUS]
# house id, name, model, scale, heroes, x and y (testmap.py HOUSE_X[4..8], HOUSE_Y)
HOUSES = [
    ('n0T9', 'Altar of the Abyss', vd_assets.model_path('altar'), 0.9, VOID_HEROES, -896.0, 2450.0),
    ('n0TA', 'Altar of the Queen', hb_assets.model_path('altar'), 0.86, hb_data.HEROES, -448.0, 2450.0),
    ('n0TB', 'Altar of the Depths', ng_assets.model_path('altar'), 1.0, NAGA_HEROES, 0.0, 2450.0),
    ('n0TC', 'Altar of Azjol', nb_assets.model_path('altar'), 1.0, nb_data.HEROES, 448.0, 2450.0),
    ('n0TD', 'Altar of Dawn', he_assets.model_path('altar'), 1.0, he_data.HEROES, 896.0, 2450.0),
]


def inject(j):
    """the five race scripts into the sandbox script (it has no melee start, no hero limit and no AIW layer)"""
    rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read().replace('\r\n', '\n')
    # the real maps' start points: only VD_StartAll, HB_StartAll and so on read them, which the sandbox never calls
    glob = '\n'.join([rd(n + '_globals.j').strip('\n') for n in ('vd', 'hb', 'ng', 'nb', 'he')]
                     + ['real array spawnX', 'real array spawnY']).split('\n')
    g = re.search(r'^globals[ \t]*\n', j, re.M)
    j = j[:g.end()] + '\n'.join('    ' + x if x.strip() else x for x in glob) + '\n' + j[g.end():]
    i = j.index('function main takes nothing returns nothing')
    # the sandbox has no hero limit (hl_code.j): a Slavemaster may hold as many slaves as with the greatest hall
    allowed = 'function HL_Allowed takes integer p returns integer\n    return 3\nendfunction\n'
    # the Egg Sacs of the Nerubians ask whether an order was paid for (hl_code.j HL_Took)
    hl = rd('hl_code.j')
    k = hl.index('function HL_Took takes')
    allowed += hl[k:hl.index('endfunction', k)] + 'endfunction\n'
    j = (j[:i] + vd_data.code(rd('vd_code.j')) + '\n' + hb_data.code(rd('hb_code.j')) + '\n' + allowed + ng_data.code(rd('ng_code.j')) + '\n'
         + nb_data.code(rd('nb_code.j')) + '\n' + he_data.code(rd('he_code.j')) + '\n' + j[i:])
    # Handicap 90% = the Void, 80% the Highborne, 70% the Naga, 60% the Nerubians, 50% the High Elves: read before the
    # start bases are made
    j = sub1(j, '    call InitHeroes()\n    call SetupPlayers()\n',
             '    call InitHeroes()\n' + ''.join('    call ExecuteFunc("%s_Detect")\n' % x for x in ('VD', 'HB', 'NG', 'NB', 'HE'))
             + '    call SetupPlayers()\n')
    j = sub1(j, 'function Race_Of takes player pl returns integer\n    local race r = GetPlayerRace(pl)\n',
             'function Race_Of takes player pl returns integer\n    local race r = GetPlayerRace(pl)\n'
             '    if VD_Is[GetPlayerId(pl)] then\n        return 4\n'
             + ''.join('    elseif %s_Is[GetPlayerId(pl)] then\n        return %d\n' % x for x in (('HB', 5), ('NG', 6), ('NB', 7), ('HE', 8)))
             + '    endif\n')
    # two of a Void base's five workers are Voidlings (they eat the trees), two of a Nerubian one are Brood Tenders
    old = '        call CreateUnit(Player(p), peon, x - 240.0 + 120.0 * k, y - 380.0, 270.0)\n'
    j = sub1(j, old, "        if r == 4 and k >= 3 then\n            call GroupAddUnit(VD_Voidlings, CreateUnit(Player(p), '%s', "
             "x - 240.0 + 120.0 * k, y - 380.0, 270.0))\n        elseif r == 7 and k >= 3 then\n            call CreateUnit(Player(p), '%s', "
             "x - 240.0 + 120.0 * k, y - 380.0, 270.0)\n        else\n    %s        endif\n" % (vd_data.VOIDLING, nb_data.TENDER, old))
    # whoever has a Naga base sees the clock of the tide, also when the base came from the menu
    j = sub1(j, "        set hall = 'nG20'\n",
             "        set hall = 'nG20'\n        set NG_Is[p] = true\n        if NG_On and GetLocalPlayer() == Player(p) then\n"
             '            call TimerDialogDisplay(NG_Dlg, true)\n        endif\n')
    # a base from the menu brings the console of its race (hud_code.j)
    j = sub1(j, "    if r == 1 then\n        set hall = 'ogre'\n", "    set HU_Pick[p] = r + 1\n    if r == 1 then\n        set hall = 'ogre'\n")
    # a base from the menu makes its player one of the race: the last eggs of the Nerubians, two Engineers for the elves
    j = sub1(j, "        set hall = 'nN20'\n", "        set hall = 'nN20'\n        set NB_Is[p] = true\n")
    j = sub1(j, "        set hall = 'hE20'\n", "        set hall = 'hE20'\n        set HE_Is[p] = true\n"
             "        call SetPlayerTechMaxAllowed(Player(p), 'hE02', 2)\n")
    # their altars in the row of hero houses
    a = j.index('function CreateShops takes nothing returns nothing')
    b = j.index('endfunction', a)
    j = j[:b] + ''.join("    call Shop('%s', %.1f, %.1f, \"%s\")\n" % (h[0], h[5], h[6], h[1]) for h in HOUSES) + j[b:]
    # altar heroes: Racial Hero (A4R0, + main attribute with food)
    j = sub1(j, "    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar'",
             "    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar'"
             + ''.join(" or id == '%s'" % h for h in VOID_HEROES + hb_data.HEROES + NAGA_HEROES + nb_data.HEROES + he_data.HEROES))
    # (HE_Go: the elven heroes of the houses have their Blessing and spells also when no player is a High Elf; VD_GoAll: the
    # beasts of the Void eat and grow whoever has them; HB_GoAll: every player with a Highborne hall has a Well)
    return sub1(j, '    call ExecuteFunc("DMG_Init")\n', '    call ExecuteFunc("DMG_Init")\n'
                + ''.join('    call ExecuteFunc("%s")\n' % x for x in ('VD_Init', 'VD_GoAll', 'HB_Init', 'HB_GoAll', 'NG_Init', 'NB_Init', 'HE_Init', 'HE_Go')))


def houses(w3u_bytes, far_buy):
    """the five altars as hero houses (testmap.py house_units), and heroes that need no hall"""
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
    a, u, q, h, t = ng_data.apply(a, u, q, h, rd('war3map.w3t'))
    a, u, q, h, t = nb_data.apply(a, u, q, h, t)
    a, u, q, h, t = he_data.apply(a, u, q, h, t)
    # the prices of the big maps (hl_data.py); the houses here go on hiring without an altar
    u = hl_data.tavern(u, False, ('n0T1', 'n0T2', 'n0T3'))
    a = lf_data.apply(a)                                        # every level filled in, no timer of 0 (2026-12-26)
    u = houses(u, far_buy)
    j = lv_data.skills(j, u, a)                                 # what every hero can learn (lv_code.j, 2026-12-27)
    j = hud_data.inject(j)                                      # every race has a console of its own (2026-12-27)
    clash = hb_debug.case_clashes(u, a, q, t, h)
    assert not clash, clash                                     # ids that differ only in letter case mix their data
    files = dict(vd_assets.files())
    files.update(hb_assets.files())
    files.update(ng_assets.files())
    files.update(nb_assets.files())
    files.update(he_assets.files())
    files.update(hud_data.files())
    probs = vd_assets.check(files)
    if probs:
        raise SystemExit('race model problems:\n  ' + '\n  '.join(probs[:30]))
    imp = rd('war3map.imp')
    for k in sorted(files):
        imp = vw_data.imp_add(imp, k)
    replace = {'war3map.j': j.replace('\n', nl).encode('utf-8'), 'war3map.w3a': a, 'war3map.w3u': u, 'war3map.w3q': q,
               'war3mapMisc.txt': hl_data.misc(rd('war3mapMisc.txt')),
               'war3map.w3b': b, 'war3map.w3h': h, 'war3map.w3t': t, 'war3map.imp': imp, 'war3map.w3i': vd_debug.unfix_players(rd('war3map.w3i'))}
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
    print('%-28s %s  %d bytes  %s  missing=%s  (Void, Highborne, Naga, Nerubians, High Elves, consoles: %d files)' % (
        os.path.basename(dst), 'OK' if ok and not missing else 'FAIL', size, pj, missing, len(files)))
    return 0 if ok and not missing else 1


if __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    sys.exit(build(s, sys.argv[2] if len(sys.argv) > 2 else s))
