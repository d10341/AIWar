"""Test Sandbox: a flat, empty map to try every item and hero and to measure damage.

    python testmap.py [output.w3x] [--clean]   -> AIWar/(4)TestSandbox.w3x
    (then _aiw_src/build_sandbox.py adds the hero edits of the AI Commander layer and the sandbox layers of
    _aiw_src: Varian, level 20, Kyrestia / Xavius, Keleseth's Gul'dan kit; --clean leaves all of that out)

- 13 neutral shops sell all 137 custom items (12 legendary, 100 market items, 20 relics, 5 divine), instant restock
- ESC (or -menu) opens a dialog: spawn any of the 24 heroes, enemy waves / training dummies, level up, refresh, ...
- every hit on a spawned enemy shows a floating number; a multiboard tracks total damage, DPS, biggest hit per player
"""
import os
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw

import objects
import trialrerun
import divine
from abilities import w3a_bytes
import lichking
import kyrestia
import ddheroes
import heroes3
import deathrose
import varian
import heroes4
import heroes5
import heroes6
import heroes7
import heroes8
import heroes9
import heroes10
import heroes11
import heroes12
import slim
import squeeze
import modelcheck
import avatars
import sizes
import zovaal
import guardians
from jasscheck import check, load_env
from minimap import make_blp1, build_wpm
from mpq import write_w3x, MPQ
from wc3map import Terrain, Doodads, w3i_bytes

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DEFAULT = os.path.join(os.path.dirname(HERE), '(4)TestSandbox.w3x')     # AIWar repo root
TITLE = 'Test Sandbox'
FLAGS = 0xDC70
W = H = 64
MARGIN = 6
NPLAYERS = 4
BS = chr(92) * 2                      # escaped backslash inside a JASS string

HERO_X, HERO_Y = 0.0, 150.0           # where heroes / your army appear
ENEMY_Y = -2150.0                     # enemy waves
DUMMY_ROWS = {'n020': -1000.0, 'n021': -1350.0, 'n022': -1700.0}

HEROES = [
    ('Hpal', 'Paladin'), ('Hamg', 'Archmage'), ('Hmkg', 'Mountain King'), ('Hblm', 'Blood Mage'),
    ('Obla', 'Blademaster'), ('Ofar', 'Far Seer'), ('Otch', 'Tauren Chieftain'), ('Oshd', 'Shadow Hunter'),
    ('Udea', 'Death Knight'), ('Ulic', 'Lich'), ('Udre', 'Dreadlord'), ('Ucrl', 'Crypt Lord'),
    ('Ekee', 'Keeper of the Grove'), ('Emoo', 'Priestess of the Moon'), ('Edem', 'Demon Hunter'), ('Ewar', 'Warden'),
    ('Nngs', 'Naga Sea Witch'), ('Nbrn', 'Dark Ranger'), ('Npbm', 'Pandaren Brewmaster'), ('Nplh', 'Pit Lord'),
    ('Nbst', 'Beastmaster'), ('Ntin', 'Goblin Tinker'), ('Nfir', 'Firelord'), ('Nalc', 'Goblin Alchemist'),
]


# ---------------------------------------------------------------- shops: every custom item, grouped by kind
def _span(lo, hi):
    return [i for i in objects.STAT_IDS if lo <= i <= hi]


# (unit id, name, items, tint)
SHOPS_FAR = [       # back row
    ('n011', 'Stat Shop', _span('I010', 'I01B'), (255, 255, 255)),
    ('n012', 'Stats & Auras', _span('I01C', 'I027'), (200, 230, 255)),
    ('n013', 'Orbs & Wards', _span('I028', 'I030') + _span('I03E', 'I040'), (180, 160, 255)),
    ('n014', 'Active Items', _span('I031', 'I03C'), (255, 200, 160)),
    ('n015', 'Recovery', _span('I100', 'I111'), (150, 255, 150)),
    ('n016', 'Regen & Summons', _span('I112', 'I123'), (120, 220, 200)),
    ('n017', 'Speed', _span('I124', 'I134') + ['I149'], (160, 220, 255)),
    ('n018', 'Fun & Utility', _span('I135', 'I146'), (255, 160, 220)),
]
SHOPS_NEAR = [      # front row, next to the hero spot
    ('n010', 'Legendary Armory', list(objects.ITEM_IDS), (255, 215, 120)),
    ('n019', 'Relics I', list(objects.SUPER_POOL[0]), (255, 140, 60)),
    ('n01A', 'Relics II', list(objects.SUPER_POOL[1]), (255, 110, 40)),
    ('n01B', 'Divine Vault', list(objects.DIVINE_IDS), (255, 240, 90)),
    ('n01C', 'Odds & Ends', ['I147', 'I148', 'I03D', 'I041'], (200, 200, 200)),
]
SHOPS = SHOPS_FAR + SHOPS_NEAR

# hero houses (test map only): a row behind the item shops; custom heroes grouped by theme, not by the order added
# (group name, house id, house name, hero ids, tint)
import halls
CUSTOM_GROUPS = [(g, tid, name, ids, tint) for (g, name, ids, tint), tid in zip(halls.GROUPS, ('n0T1', 'n0T2', 'n0T3'))]
B1_ = chr(92)
ALTARS = [   # (house id, name, model, heroes) - the Blizzard heroes; the tavern sells the 8 neutral ones
    ('n0T4', 'Altar of Kings', B1_.join(('buildings', 'human', 'AltarofKings', 'AltarofKings.mdl')), ['Hpal', 'Hamg', 'Hmkg', 'Hblm']),
    ('n0T5', 'Altar of Storms', B1_.join(('buildings', 'orc', 'AltarofStorms', 'AltarofStorms.mdl')), ['Obla', 'Ofar', 'Otch', 'Oshd']),
    ('n0T6', 'Altar of Darkness', B1_.join(('buildings', 'undead', 'AltarOfDarkness', 'AltarOfDarkness.mdl')), ['Udea', 'Ulic', 'Udre', 'Ucrl']),
    ('n0T7', 'Altar of Elders', B1_.join(('buildings', 'nightelf', 'AltarOfElders', 'AltarOfElders.mdl')), ['Ekee', 'Emoo', 'Edem', 'Ewar']),
    ('n0T8', 'Tavern', None, ['Nngs', 'Nbrn', 'Npbm', 'Nplh', 'Nbst', 'Ntin', 'Nfir', 'Nalc']),
]
HOUSE_Y = 2450.0
HOUSE_X = [-2688.0 + 448.0 * k for k in range(13)]      # the row of hero houses, west to east
RACE_PLACES = (4, 5, 6, 7, 8)   # left free here: the altars of the five new races (_aiw_src rc_sandbox.py)
# the heroes of these five races: units, altars, spells and models come with rc_sandbox.py, only the menu is here
NEW_RACES = ('Void', 'Highborne', 'Naga', 'Nerubians', 'High Elves')
RACE_HEROES = [('HV01', 'Nhallish'), ('HV02', 'Anomalus'), ('HV03', 'Azeroth'), ('HV04', 'Dimensius'),
               ('HH01', 'Jarod Shadowsong'), ('HH02', 'Lady Vashj'), ('HH03', "Dath'Remar Sunstrider"),
               ('HH04', 'Illidan Stormrage'),
               ('HG01', 'Lady Vashj (naga)'), ('HG02', 'Queen Azshara (naga)'), ('HG03', 'Shayra Starfin'),
               ('HG04', "Naj'entus"),
               ('HN01', "Akh'zerat"), ('HN02', "Neth'ira"), ('HN03', "Zir'kahn"), ('HN04', "Ysk'ara"),
               ('HZ01', 'Ilvaren Emberlight'), ('HZ02', 'Daruun Brightedge'), ('HZ03', 'Quelorian Frostquill'),
               ('HZ04', 'Lysara Dawnfeather')]
FAR_BUY = 'A0TS'     # "select unit" with an 8000 activation radius: heroes can be bought from anywhere in the sandbox


def custom_groups():
    """CUSTOM_GROUPS with only the heroes that are loaded; every loaded custom hero is in exactly one group"""
    have = [h for h, _ in HEROES[24:]]
    out = [(g, hid, name, [h for h in ids if h in have], tint) for (g, hid, name, ids, tint) in CUSTOM_GROUPS]
    grouped = [h for _, _, _, ids, _ in out for h in ids]
    assert sorted(grouped) == sorted(have), (set(have) - set(grouped), set(grouped) - set(have))
    assert all(len(ids) <= 12 for _, _, _, ids, _ in out)
    return out


def house_units():
    out = []
    for (hid, name, model, heroes) in ALTARS:
        mods = [('unam', 3, name), ('utip', 3, name), ('useu', 3, ','.join(heroes)), ('ides', 3, 'Test: hire heroes.'),
                ('uabi', 3, FAR_BUY + ',Avul,Aawa')]
        if model:
            mods.append(('umdl', 3, model))
        out.append(('ntav', hid, mods))
    for (_, hid, name, ids, (r, g, b)) in custom_groups():
        out.append(('ntav', hid, [('unam', 3, name), ('utip', 3, name), ('useu', 3, ','.join(ids)),
                                  ('ides', 3, 'Test: hire custom heroes.'), ('uabi', 3, FAR_BUY + ',Avul,Aawa'),
                                  ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b), ('usca', 1, 1.1)]))
    return out


def house_buttons(units):
    """custom heroes get the button of their place in their themed hall"""
    place = {}
    for (_, _, _, ids, _) in custom_groups():
        for k, h in enumerate(ids):
            place[h] = (k % 4, k // 4)
    out = []
    for (base, nid, mods) in units:
        if nid in place:
            mods = [m for m in mods if m[0] not in ('ubpx', 'ubpy')] + [('ubpx', 0, place[nid][0]), ('ubpy', 0, place[nid][1])]
        out.append((base, nid, mods))
    return out


def far_buy_ability():
    import abilities
    meta = abilities._meta()
    ms = [('anam', 3, 0, 0, 'Select Hero (sandbox)')]
    m = meta['Neu1']
    ms.append(('Neu1', 2, 1, int(m.get('data') or 0), 8000.0))
    return [('Ane2', FAR_BUY, ms)]


def shop_positions():
    pos = {}
    for k, s in enumerate(SHOPS_FAR):
        pos[s[0]] = (-2240.0 + 640.0 * k, 1700.0)
    for k, s in enumerate(SHOPS_NEAR):
        pos[s[0]] = (-1536.0 + 768.0 * k, 950.0)
    return pos


def check_shops():
    sold = [i for s in SHOPS for i in s[2]]
    want = objects.ITEM_IDS + objects.STAT_IDS + objects.SUPER_IDS + objects.DIVINE_IDS
    assert len(sold) == len(set(sold)), 'item in two shops'
    assert sorted(sold) == sorted(want), (set(want) - set(sold), set(sold) - set(want))
    assert all(len(s[2]) <= 12 for s in SHOPS)
    return len(sold)


def item_override():
    """instant, plentiful stock; each item gets its own button inside its shop"""
    o = {}
    for (_, _, ids, _) in SHOPS:
        for k, iid in enumerate(ids):
            o[iid] = {'isto': (0, 5), 'istr': (0, 1), 'isst': (0, 0), 'isel': (0, 1),
                      'ubpx': (0, k % 4), 'ubpy': (0, k // 4)}
    return o


# ---------------------------------------------------------------- units
def dummy(nid, name, armor, dtype, desc, tint, scale):
    r, g, b = tint
    return ('narg', nid, [
        ('unam', 3, name), ('utip', 3, name), ('ides', 3, desc),
        ('uhpm', 0, 100000), ('uhpr', 2, 0.0), ('uhrt', 3, 'none'),
        ('udef', 0, armor), ('udty', 3, dtype),
        ('uaen', 0, 0), ('uabi', 3, ''), ('umvs', 0, 0),
        ('usca', 1, scale), ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b),
    ])


DUMMIES = [
    dummy('n020', 'Training Dummy', 0, 'none', 'Unarmored, 0 armor, 100000 hit points. Never fights back.', (255, 230, 180), 0.9),
    dummy('n021', 'Hero Dummy', 10, 'hero', 'Hero armor type, 10 armor - hits it like an enemy hero.', (150, 200, 255), 1.0),
    dummy('n022', 'Heavy Dummy', 50, 'large', 'Heavy armor type, 50 armor.', (150, 150, 150), 1.15),
]


LINEUP_Y = 600.0


def lineup_code():
    """JASS lines: one row of heroes, grouped by size class (Blizzard references first), with a label per class"""
    have = {h for h, _ in HEROES}
    groups = []
    for cls in sizes.CLASS_ORDER:
        ids = list(sizes.CLASSES[cls][1]) + [h for h, c in sizes.HERO_CLASS.items() if c == cls and h in have]
        groups.append((cls, ids))
    step = 140.0
    width = step * (sum(len(g) for _, g in groups) + len(groups) - 1)
    x = -width / 2.0
    out = []
    for cls, ids in groups:
        out.append('    call LineUp_Label("%s", %s, %s)\n' % (sizes.CLASS_NAMES[cls], jr(x - 40.0), jr(LINEUP_Y + 260.0)))
        for h in ids:
            out.append("    call LineUp_Add('%s', %s, %s)\n" % (h, jr(x), jr(LINEUP_Y)))
            x += step
        x += step
    return ''.join(out)



MENU_MAX = 11      # buttons per dialog page: more than ~12 overflow the dialog box in 1.24


def menu_code():
    # JASS: Menu_Add, SpawnOne, Menu_Show and Menu_Click from a table of pages (ESC or -menu)
    names = dict(HEROES + RACE_HEROES)
    pages = []                                   # [title, [(label, action)]]

    def page(title):
        pages.append([title, []])
        return len(pages) - 1

    def btn(pg, label, action):
        pages[pg][1].append((label, action))

    def hero_page(title, ids, back):
        pg = page(title)
        for h in ids:
            btn(pg, names[h], "call SpawnOne(p, '%s', 0, true)" % h)
        btn(pg, 'All of them', ''.join("call SpawnOne(p, '%s', %d, false)\n" % (h, n) for n, h in enumerate(ids)).rstrip('\n'))
        btn(pg, 'Back', 'call Menu_Show(p, %d)' % back)
        return pg

    main = page('Test Sandbox')
    heroes = page('Heroes')
    sel = page('Selected heroes')
    races = page('Race bases')
    en1 = page('Enemies: dummies and waves')
    en2 = page('Enemies: bosses')
    trials = page('Hero trials (selected heroes)')
    trials2 = page('Hero trials 2 (selected heroes)')
    trials3 = page('Hero trials 3 (selected heroes)')
    trials4 = page('Hero trials 4 (selected heroes)')
    trials5 = page('Hero trials 5 (selected heroes)')
    trials6 = page('Hero trials 6 (selected heroes)')
    trials7 = page('Hero trials 7 (selected heroes)')
    guard = page('Guardians event')
    guard2 = page('Guardians event: sigil and Progenitor')
    btn(main, 'Heroes...', 'call Menu_Show(p, %d)' % heroes)
    btn(main, 'Enemies: dummies and waves...', 'call Menu_Show(p, %d)' % en1)
    btn(main, 'Enemies: bosses...', 'call Menu_Show(p, %d)' % en2)
    btn(main, 'Selected heroes: lv 10 / 20, refresh...', 'call Menu_Show(p, %d)' % sel)
    btn(main, 'Your army: footmen, riflemen, priests', 'call SpawnArmy(p)')
    btn(main, 'Race bases: any race...', 'call Menu_Show(p, %d)' % races)
    btn(main, '+500000 gold and lumber', 'call GiveGold(pl)')
    btn(main, 'Reset damage meter', 'call Dmg_Reset()')
    btn(main, 'Size line-up (on / off)', 'call LineUp_Toggle()')
    btn(main, 'Close', '')
    btn(sel, '+1 level', 'call Sel_Do(pl, 1, 1)')
    btn(sel, 'Level 10', 'call Sel_Do(pl, 2, 10)')
    btn(sel, 'Level 20', 'call Sel_Do(pl, 2, 20)')          # max level 20 comes from _aiw_src lv_sandbox
    btn(sel, 'Refresh (HP, mana, cooldowns)', 'call Sel_Do(pl, 3, 0)')
    btn(sel, 'Wound (25% HP, no mana)', 'call Sel_Do(pl, 4, 0)')
    btn(sel, 'Hero trials (level 10 bosses)...','call Menu_Show(p, %d)' % trials)
    # 2026-12-16 (trialrerun.py): items I-VI call the trial back - the selected heroes of the seven MapGen food
    # trials (a computer's too) win them (no ceremony) and get the item of tier I; raise the food (Your army), use it
    btn(sel, 'Trial items: tier I + trial won', trialrerun.test_action())
    btn(trials, 'Azshara: Lady Malande comes now', 'set AZ_TestP = pl' + chr(10) + 'call ExecuteFunc("AZ_TestTrial")')
    btn(trials, 'Azshara: ascend the throne now', 'set AZ_TestP = pl' + chr(10) + 'call ExecuteFunc("AZ_TestAscend")')
    btn(trials, 'Nazgrim: Thrall comes now', 'set NZ_TestP = pl' + chr(10) + 'call ExecuteFunc("NZ_TestTrial")')
    btn(trials, 'Nazgrim: rise as Deathlord now', 'set NZ_TestP = pl' + chr(10) + 'call ExecuteFunc("NZ_TestAscend")')
    btn(trials, "Zarah'Shar: Denathrius comes now", 'set ZR_TestP = pl' + chr(10) + 'call ExecuteFunc("ZR_TestTrial")')
    btn(trials, "Zarah'Shar: rise as the Undying now", 'set ZR_TestP = pl' + chr(10) + 'call ExecuteFunc("ZR_TestAscend")')
    btn(trials2, "Xal'atath: the Void comes now", 'set XL_TestP = pl' + chr(10) + 'call ExecuteFunc("XL_TestTrial")')
    btn(trials2, "Xal'atath: win the trial (Ember)", 'set XL_TestP = pl' + chr(10) + 'call ExecuteFunc("XL_TestWin")')
    btn(trials2, "Xal'atath: fail it (Forsaken)", 'set XL_TestP = pl' + chr(10) + 'call ExecuteFunc("XL_TestFail")')
    btn(trials2, 'Tyrande: Queen Azshara comes now', 'set TY_TestP = pl' + chr(10) + 'call ExecuteFunc("TY_TestTrial")')
    btn(trials2, 'Tyrande: become the Night Warrior now', 'set TY_TestP = pl' + chr(10) + 'call ExecuteFunc("TY_TestAscend")')
    btn(trials2, 'Ragnok: the Tomb Warden comes now', 'set RG_TestP = pl' + chr(10) + 'call ExecuteFunc("RG_TestTrial")')
    btn(trials2, 'Ragnok: bear the Scepter now', 'set RG_TestP = pl' + chr(10) + 'call ExecuteFunc("RG_TestAscend")')
    btn(trials2, 'Ysera: the Emerald Nightmare comes now', 'set YS_TestP = pl' + chr(10) + 'call ExecuteFunc("YS_TestTrial")')
    btn(trials2, 'Ysera: awaken now', 'set YS_TestP = pl' + chr(10) + 'call ExecuteFunc("YS_TestAscend")')
    btn(trials2, 'Back', 'call Menu_Show(p, %d)' % trials)
    btn(trials3, 'Lich King: Illidan comes now', 'set LK_TestP = pl' + chr(10) + 'call ExecuteFunc("LK_TestTrial")')
    btn(trials3, 'Lich King: take the Throne now', 'set LK_TestP = pl' + chr(10) + 'call ExecuteFunc("LK_TestAscend")')
    btn(trials3, 'Elune: Archimonde comes now', 'set EL_TestP = pl' + chr(10) + 'call ExecuteFunc("EL_TestTrial")')
    btn(trials3, 'Elune: become Mother Moon now', 'set EL_TestP = pl' + chr(10) + 'call ExecuteFunc("EL_TestAscend")')
    btn(trials3, 'Magni: Dagran Thaurissan comes now', 'set MG_TestP = pl' + chr(10) + 'call ExecuteFunc("MG_TestTrial")')
    btn(trials3, 'Magni: become the Diamond King now', 'set MG_TestP = pl' + chr(10) + 'call ExecuteFunc("MG_TestAscend")')
    btn(trials3, 'Drakuru: Rhunok comes now', 'set DK_TestP = pl' + chr(10) + 'call ExecuteFunc("DK_TestTrial")')
    btn(trials3, 'Drakuru: become the Overlord now', 'set DK_TestP = pl' + chr(10) + 'call ExecuteFunc("DK_TestAscend")')
    btn(trials3, 'Back', 'call Menu_Show(p, %d)' % trials)
    btn(trials4, "Gathios: M'uru comes now", 'set GA_TestP = pl' + chr(10) + 'call ExecuteFunc("GA_TestTrial")')
    btn(trials4, "Gathios: become the Light of M'uru now", 'set GA_TestP = pl' + chr(10) + 'call ExecuteFunc("GA_TestAscend")')
    btn(trials4, 'Jan-xi: Qin-xi comes now', 'set JN_TestP = pl' + chr(10) + 'call ExecuteFunc("JN_TestTrial")')
    btn(trials4, 'Jan-xi: be the Will of the Emperor now', 'set JN_TestP = pl' + chr(10) + 'call ExecuteFunc("JN_TestAscend")')
    btn(trials4, "Mor'Ladim: the Night Watch comes now", 'set ML_TestP = pl' + chr(10) + 'call ExecuteFunc("ML_TestTrial")')
    btn(trials4, "Mor'Ladim: be Morgan Ladimore now", 'set ML_TestP = pl' + chr(10) + 'call ExecuteFunc("ML_TestAscend")')
    btn(trials4, 'Deathrose: Tichondrius comes now', 'set DR_TestP = pl' + chr(10) + 'call ExecuteFunc("DR_TestTrial")')
    btn(trials4, 'Deathrose: be the Heart of Felwood now', 'set DR_TestP = pl' + chr(10) + 'call ExecuteFunc("DR_TestAscend")')
    btn(trials4, 'More trials (4 more heroes)...', 'call Menu_Show(p, %d)' % trials5)
    btn(trials4, 'Back', 'call Menu_Show(p, %d)' % trials)
    btn(trials5, 'Winter Mage: Sindragosa comes now', 'set SG_TestP = pl' + chr(10) + 'call ExecuteFunc("SG_TestTrial")')
    btn(trials5, 'Winter Mage: be the Archmage now', 'set SG_TestP = pl' + chr(10) + 'call ExecuteFunc("SG_TestAscend")')
    btn(trials5, 'Anayel: Maiev comes now', 'set MV_TestP = pl' + chr(10) + 'call ExecuteFunc("MV_TestTrial")')
    btn(trials5, 'Anayel: be the Blade of Elune now', 'set MV_TestP = pl' + chr(10) + 'call ExecuteFunc("MV_TestAscend")')
    btn(trials5, "Yrel: Ner'zhul comes now", 'set NR_TestP = pl' + chr(10) + 'call ExecuteFunc("NR_TestTrial")')
    btn(trials5, 'Yrel: be the Lightbound Exarch now', 'set NR_TestP = pl' + chr(10) + 'call ExecuteFunc("NR_TestAscend")')
    btn(trials5, 'Alexstrasza: Deathwing comes now', 'set DW_TestP = pl' + chr(10) + 'call ExecuteFunc("DW_TestTrial")')
    btn(trials5, 'Alexstrasza: be Queen of Dragons now', 'set DW_TestP = pl' + chr(10) + 'call ExecuteFunc("DW_TestAscend")')
    btn(trials5, 'More trials (2 more heroes)...', 'call Menu_Show(p, %d)' % trials6)
    btn(trials5, 'Back', 'call Menu_Show(p, %d)' % trials4)
    btn(trials6, "Keleseth: Kil'jaeden comes now", 'set KJ_TestP = pl' + chr(10) + 'call ExecuteFunc("KJ_TestTrial")')
    btn(trials6, 'Keleseth: be the Fel Prince now', 'set KJ_TestP = pl' + chr(10) + 'call ExecuteFunc("KJ_TestAscend")')
    btn(trials6, "Denathrius: Kael'thas comes now", 'set KT_TestP = pl' + chr(10) + 'call ExecuteFunc("KT_TestTrial")')
    btn(trials6, 'Denathrius: be Lord of Revendreth now', 'set KT_TestP = pl' + chr(10) + 'call ExecuteFunc("KT_TestAscend")')
    btn(trials6, 'Alexstrasza: Dragon Form now (Queen)', 'set DF_TestP = pl' + chr(10) + 'call ExecuteFunc("DF_TestNow")')
    btn(trials6, 'Alexstrasza: end the Dragon Form now', 'set DF_TestP = pl' + chr(10) + 'call ExecuteFunc("DF_TestEnd")')
    btn(trials6, 'More trials (Deathwing)...', 'call Menu_Show(p, %d)' % trials7)
    btn(trials6, 'Back', 'call Menu_Show(p, %d)' % trials5)
    btn(trials7, 'Deathwing: Alexstrasza comes now', 'set DW_TestP = pl' + chr(10) + 'call ExecuteFunc("DW_TestTrial2")')
    btn(trials7, 'Deathwing: be Aspect of Death now', 'set DW_TestP = pl' + chr(10) + 'call ExecuteFunc("DW_TestAscend2")')
    btn(trials7, 'Deathwing: Black Dragon now (Aspect)', 'set BD_TestP = pl' + chr(10) + 'call ExecuteFunc("BD_TestNow")')
    btn(trials7, 'Deathwing: end the Black Dragon now', 'set BD_TestP = pl' + chr(10) + 'call ExecuteFunc("BD_TestEnd")')
    btn(trials7, 'Deathwing: awaken every sin now', 'set NX_TestP = pl' + chr(10) + 'call ExecuteFunc("NX_TestFull")')
    btn(trials7, 'Back', 'call Menu_Show(p, %d)' % trials6)
    btn(trials, "More trials (Xal'atath to Ysera)...", 'call Menu_Show(p, %d)' % trials2)
    btn(trials, 'More trials (Lich King to Drakuru)...', 'call Menu_Show(p, %d)' % trials3)
    btn(trials, 'More trials (Gathios to Deathrose)...', 'call Menu_Show(p, %d)' % trials4)
    btn(trials, 'Back', 'call Menu_Show(p, %d)' % sel)
    btn(sel, 'Back', 'call Menu_Show(p, %d)' % main)
    for r, rname in enumerate(('Human', 'Orc', 'Undead', 'Night Elf')):
        btn(races, '%s: town hall + 5 workers' % rname, 'call Race_Base(p, %d, true)' % r)
    btn(races, 'Void: hall, 3 Shards, 2 Voidlings', 'call Race_Base(p, 4, true)')
    btn(races, 'Highborne: town hall + 5 workers', 'call Race_Base(p, 5, true)')
    btn(races, "Naga: town hall + 5 Mur'gul Slaves", 'call Race_Base(p, 6, true)')
    btn(races, 'Nerubians: nest, 3 Laborers, 2 Tenders', 'call Race_Base(p, 7, true)')
    btn(races, 'High Elves: town hall + 5 Artisans', 'call Race_Base(p, 8, true)')
    btn(races, 'Back', 'call Menu_Show(p, %d)' % main)
    btn(en1, 'Training Dummy x5 (0 armor)', "call SpawnDummies('n020', 5, @D0@)")
    btn(en1, 'Hero Dummy x3 (hero armor 10)', "call SpawnDummies('n021', 3, @D1@)")
    btn(en1, 'Heavy Dummy x3 (armor 50)', "call SpawnDummies('n022', 3, @D2@)")
    btn(en1, 'Infantry: footmen + grunts', "call SpawnWave('hfoo', 12)\ncall SpawnWave('ogru', 12)")
    btn(en1, 'Heavies: knights, tauren, giants', "call SpawnWave('hkni', 4)\ncall SpawnWave('otau', 4)\n"
                                                 "call SpawnWave('uabo', 3)\ncall SpawnWave('emtg', 3)")
    btn(en1, 'Air: gryphons, wyrms, chimaeras', "call SpawnWave('hgry', 6)\ncall SpawnWave('ufro', 4)\ncall SpawnWave('echm', 4)")
    btn(en1, '4 enemy heroes (level 10)', 'call SpawnEnemyHeroes()')
    btn(en1, 'Clear all enemies', 'call ClearEnemies()')
    btn(en1, 'Back', 'call Menu_Show(p, %d)' % main)
    btn(en2, 'Vault guardians', "call SpawnWave('n002', 1)\ncall SpawnWave('n003', 1)\ncall SpawnWave('n004', 2)")
    btn(en2, 'Dimensius', "call SpawnWave('@AV@', 1)")
    btn(en2, 'Migdol Golem (relic avatar)', "call SpawnWave('@AVG@', 1)")
    btn(en2, 'Ragnaros (relic avatar)', "call SpawnWave('@AVR@', 1)")
    btn(en2, 'Guardians event...', 'call Menu_Show(p, %d)' % guard)
    btn(en2, 'Clear all enemies', 'call ClearEnemies()')
    btn(en2, 'Back', 'call Menu_Show(p, %d)' % main)
    for k, label in ((0, 'Guardian now (random)'), (1, 'Guardian of Life now'), (2, 'Guardian of Chaos now'),
                     (3, 'Guardian of Order now'), (4, 'Guardian of Death now')):
        btn(guard, label, 'set GV_TestP = pl' + chr(10) + 'set GV_TestKind = %d' % k + chr(10) + 'call ExecuteFunc("GV_TestGo")')
    btn(guard, 'Kill the guardian', 'call ExecuteFunc("GV_TestKill")')
    btn(guard, 'Guardian leaves now', 'call ExecuteFunc("GV_TestLeave")')
    btn(guard, 'Next guardian in 5 s (event clock)', 'call ExecuteFunc("GV_TestNext")')
    btn(guard, 'Sigil of Origin and Progenitor...', 'call Menu_Show(p, %d)' % guard2)
    btn(guard, 'Back', 'call Menu_Show(p, %d)' % en2)
    btn(guard2, 'Give the Sigil of Origin 4/4', 'set GV_TestP = pl' + chr(10) + 'call ExecuteFunc("GV_TestSigil")')
    btn(guard2, 'Progenitor now (ritual)', 'set GV_TestP = pl' + chr(10) + 'call ExecuteFunc("GV_TestProg")')
    btn(guard2, 'Reset: all four guardians back', 'call ExecuteFunc("GV_TestReset")')
    btn(guard2, 'Back', 'call Menu_Show(p, %d)' % guard)
    # heroes: Blizzard ones by race pairs, custom ones by theme, at most 8 per page
    blizz = [h for h, _ in HEROES[:24]]
    groups = [('Human / Orc', blizz[0:8]), ('Undead / Night Elf', blizz[8:16]), ('Neutral (tavern)', blizz[16:24])]
    new_races = page('Heroes of the new races')
    btn(heroes, 'New races (Void to High Elves)...', 'call Menu_Show(p, %d)' % new_races)
    for k, label in enumerate(NEW_RACES):
        btn(new_races, label, 'call Menu_Show(p, %d)' % hero_page(label, [h for h, _ in RACE_HEROES[k * 4:k * 4 + 4]], new_races))
    btn(new_races, 'Back', 'call Menu_Show(p, %d)' % heroes)
    for (gname, _, _, ids, _) in custom_groups():
        n = (len(ids) + 7) // 8
        size = (len(ids) + n - 1) // n if n else 0
        for k in range(n):
            groups.append((gname + (' %s' % ('I' * (k + 1)) if n > 1 else ''), ids[k * size:(k + 1) * size]))
    for label, ids in groups:
        btn(heroes, label, 'call Menu_Show(p, %d)' % hero_page(label, ids, heroes))
    btn(heroes, 'All %d heroes' % len(HEROES + RACE_HEROES), 'call SpawnHeroes(p, 0, @LH@)')
    btn(heroes, 'Back', 'call Menu_Show(p, %d)' % main)
    for title, buttons in pages:
        assert len(buttons) <= MENU_MAX, (title, len(buttons))
        assert all(len(lb) <= 40 for lb, _ in buttons), title

    L = ['''//---------------------------------------------------------------------------
//  menu (ESC or -menu), generated by menu_code(): never more than %d buttons on a page
//---------------------------------------------------------------------------
function Menu_Add takes integer p, string s returns nothing
    set dbtn[p * 16 + dlgCount[p]] = DialogAddButton(dlg[p], s, 0)
    set dlgCount[p] = dlgCount[p] + 1
endfunction

function SpawnOne takes integer p, integer id, integer n, boolean pick returns nothing
    local unit u = CreateUnit(Player(p), id, @HX@ + (ModuloInteger(n, 8) - 3.5) * 150.0, @HY@ - (n / 8) * 150.0, 270.0)
    if pick then
        call SelectUnitForPlayerSingle(u, Player(p))
    endif
    set u = null
endfunction

function Menu_Show takes integer p, integer page returns nothing
    call DialogClear(dlg[p])
    set dlgCount[p] = 0
    set dlgPage[p] = page
''' % MENU_MAX]
    for i, (title, buttons) in enumerate(pages):
        L.append('    %s page == %d then\n        call DialogSetMessage(dlg[p], "%s")\n' % ('if' if i == 0 else 'elseif', i, title))
        for label, _ in buttons:
            L.append('        call Menu_Add(p, "%s")\n' % label)
    L.append('''    endif
    call DialogDisplay(Player(p), dlg[p], true)
endfunction

function Menu_Click takes nothing returns nothing
    local player pl = GetTriggerPlayer()
    local integer p = GetPlayerId(pl)
    local button bt = GetClickedButton()
    local integer pg = dlgPage[p]
    local integer k = 0
    loop
        exitwhen k >= dlgCount[p]
        exitwhen dbtn[p * 16 + k] == bt
        set k = k + 1
    endloop
''')
    for i, (title, buttons) in enumerate(pages):
        L.append('    %s pg == %d then\n' % ('if' if i == 0 else 'elseif', i))
        first = True
        for k, (label, action) in enumerate(buttons):
            if not action:
                continue
            L.append('        %s k == %d then\n' % ('if' if first else 'elseif', k))
            L.append(''.join('            %s\n' % line for line in action.split('\n')))
            first = False
        if not first:
            L.append('        endif\n')
    L.append('''    endif
    set pl = null
    set bt = null
endfunction
''')
    return ''.join(L)


def w3u_bytes(have_model, lk=None, ky=None, dd=None, h3=None, dr=None, vr=None, h4=None, h5=None, h6=None, h7=None, av=None, h8=None, h9=None, h10=None, h11=None, zv=None, vf=None, h12=None, gv=None):
    shops = []
    for (uid, name, ids, (r, g, b)) in SHOPS:
        shops.append(('ngme', uid, [
            ('unam', 3, name), ('utip', 3, name), ('usei', 3, ','.join(ids)),
            ('ides', 3, 'Test shop: %d items.' % len(ids)),
            ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b), ('usca', 1, 1.1),
        ]))
    custom = shops + DUMMIES + objects.vault_units() + [objects.dimensius_unit(have_model)] + (lichking.units(lk) if lk else []) + (kyrestia.units(ky) if ky else []) + (ddheroes.units(dd) if dd else []) + (heroes3.units(h3) if h3 else []) + (deathrose.units(dr) if dr else []) + (varian.units(vr) if vr else []) + (heroes4.units(h4) if h4 else []) + (heroes5.units(h5) if h5 else []) + (heroes6.units(h6) if h6 else []) + (heroes7.units(h7) if h7 else []) + (heroes8.units(h8) if h8 else []) + (heroes9.units(h9) if h9 else []) + (heroes10.units(h10) if h10 else []) + (heroes11.units(h11) if h11 else []) + (heroes12.units(h12) if h12 else []) + (zovaal.units(zv) if h6 else []) + (guardians.units(gv) if gv else []) + avatars.units(av)
    custom = house_buttons(custom) + house_units()
    return struct.pack('<i', 2) + objects._table([]) + objects._table(custom)


# ---------------------------------------------------------------- script
def jr(v):
    return '%.1f' % v


def script():
    L = []
    A = L.append
    A('''globals
    hashtable divHT = null
    trigger trgAvatarDie = null
    trigger trgDmg = null
    trigger trgMenu = null
    dialog array dlg
    unit array raceHall
    button array dbtn
    integer array dlgPage
    integer array dlgCount
    real array dmgTotal
    real array dmgMax
    integer array dmgHits
    real array dmgWin
    integer dmgSlot = 0
    multiboard mb = null
    integer array mbRow
    integer array heroId
    string array heroName
    group lineG = null
    texttag array lineTT
    integer lineN = 0
endglobals

function Msg takes string s returns nothing
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 15.0, s)
endfunction

''')
    A(divine.divine_code())
    A('''//---------------------------------------------------------------------------
//  damage meter: floating numbers on hit, per-player totals on a multiboard
//---------------------------------------------------------------------------
function MB_Set takes integer r, integer c, string s returns nothing
    local multiboarditem it = MultiboardGetItem(mb, r, c)
    call MultiboardSetItemValue(it, s)
    call MultiboardReleaseItem(it)
    set it = null
endfunction

function Dmg_Refresh takes nothing returns nothing
    local integer p = 0
    local integer k
    local real s
    if mb == null then
        return
    endif
    loop
        exitwhen p >= @NP@
        if mbRow[p] > 0 then
            set s = 0.0
            set k = 0
            loop
                exitwhen k > 9
                set s = s + dmgWin[p * 10 + k]
                set k = k + 1
            endloop
            call MB_Set(mbRow[p], 1, I2S(R2I(dmgTotal[p])))
            call MB_Set(mbRow[p], 2, I2S(R2I(s / 10.0)))
            call MB_Set(mbRow[p], 3, I2S(R2I(dmgMax[p])))
            call MB_Set(mbRow[p], 4, I2S(dmgHits[p]))
        endif
        set p = p + 1
    endloop
endfunction

function Dmg_Tick takes nothing returns nothing
    local integer p = 0
    call Dmg_Refresh()
    set dmgSlot = dmgSlot + 1
    if dmgSlot > 9 then
        set dmgSlot = 0
    endif
    loop
        exitwhen p >= @NP@
        set dmgWin[p * 10 + dmgSlot] = 0.0
        set p = p + 1
    endloop
endfunction

function Dmg_Reset takes nothing returns nothing
    local integer k = 0
    loop
        exitwhen k >= @NP@ * 10
        set dmgWin[k] = 0.0
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k >= @NP@
        set dmgTotal[k] = 0.0
        set dmgMax[k] = 0.0
        set dmgHits[k] = 0
        set k = k + 1
    endloop
    call Dmg_Refresh()
    call Msg("Damage meter reset.")
endfunction

function Dmg_OnHit takes nothing returns nothing
    local real a = GetEventDamage()
    local unit src = GetEventDamageSource()
    local unit t = GetTriggerUnit()
    local integer p
    local texttag tt
    if a > 0.0 and src != null then
        set p = GetPlayerId(GetOwningPlayer(src))
        if p < @NP@ then
            set dmgTotal[p] = dmgTotal[p] + a
            set dmgWin[p * 10 + dmgSlot] = dmgWin[p * 10 + dmgSlot] + a
            set dmgHits[p] = dmgHits[p] + 1
            if a > dmgMax[p] then
                set dmgMax[p] = a
            endif
        endif
        set tt = CreateTextTag()
        call SetTextTagText(tt, I2S(R2I(a + 0.5)), 0.024)
        call SetTextTagPos(tt, GetUnitX(t) + GetRandomReal(-40.0, 20.0), GetUnitY(t), 80.0 + GetRandomReal(0.0, 60.0))
        if IsUnitType(src, UNIT_TYPE_HERO) then
            call SetTextTagColor(tt, 255, 220, 40, 255)
        else
            call SetTextTagColor(tt, 160, 210, 255, 255)
        endif
        call SetTextTagVelocity(tt, 0.0, 0.04)
        call SetTextTagPermanent(tt, false)
        call SetTextTagLifespan(tt, 1.6)
        call SetTextTagFadepoint(tt, 1.0)
        set tt = null
    endif
    set src = null
    set t = null
endfunction

//---------------------------------------------------------------------------
//  spawning
//---------------------------------------------------------------------------
function SpawnFoe takes integer id, real x, real y returns unit
    local unit u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, 90.0)
    call TriggerRegisterUnitEvent(trgDmg, u, EVENT_UNIT_DAMAGED)
    return u
endfunction

function SpawnWave takes integer id, integer n returns nothing
    local integer k = 0
    loop
        exitwhen k >= n
        call SpawnFoe(id, GetRandomReal(-500.0, 500.0), @EY@ + GetRandomReal(-250.0, 250.0))
        set k = k + 1
    endloop
endfunction

function SpawnDummies takes integer id, integer n, real y returns nothing
    local integer k = 0
    loop
        exitwhen k >= n
        call SpawnFoe(id, (k - (n - 1) * 0.5) * 300.0, y)
        set k = k + 1
    endloop
endfunction

function SpawnEnemyHeroes takes nothing returns nothing
    local integer k = 0
    local unit u
    loop
        exitwhen k >= 4
        set u = SpawnFoe(heroId[GetRandomInt(0, @LH@)], (k - 1.5) * 300.0, @EY@)
        call SetHeroLevel(u, 10, false)
        set k = k + 1
    endloop
    set u = null
endfunction

function ClearEnemies takes nothing returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsOfPlayer(g, Player(PLAYER_NEUTRAL_AGGRESSIVE), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        call RemoveUnit(u)
    endloop
    call DestroyGroup(g)
    set g = null
    call Msg("All enemies removed.")
endfunction

function SpawnHeroes takes integer p, integer a, integer b returns nothing
    local integer k = a
    local unit u = null
    loop
        exitwhen k > b
        set u = CreateUnit(Player(p), heroId[k], @HX@ + (ModuloInteger(k, 8) - 3.5) * 150.0, @HY@ - (k / 8) * 150.0, 270.0)
        set k = k + 1
    endloop
    if a == b and u != null then
        call SelectUnitForPlayerSingle(u, Player(p))
    endif
    set u = null
endfunction

// size line-up (main menu): every custom hero next to the Blizzard heroes of its size class (sizes.py)
function LineUp_Add takes integer id, real x, real y returns nothing
    local unit u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, 270.0)
    call SetUnitInvulnerable(u, true)
    call GroupAddUnit(lineG, u)
    set u = null
endfunction

function LineUp_Label takes string s, real x, real y returns nothing
    set lineTT[lineN] = CreateTextTag()
    call SetTextTagText(lineTT[lineN], s, 0.022)
    call SetTextTagPos(lineTT[lineN], x, y, 0.0)
    call SetTextTagColor(lineTT[lineN], 255, 220, 0, 255)
    call SetTextTagPermanent(lineTT[lineN], true)
    call SetTextTagVisibility(lineTT[lineN], true)
    set lineN = lineN + 1
endfunction

function LineUp_Toggle takes nothing returns nothing
    local integer k = 0
    local unit u
    if lineG == null then
        set lineG = CreateGroup()
    endif
    if FirstOfGroup(lineG) != null then
        loop
            set u = FirstOfGroup(lineG)
            exitwhen u == null
            call GroupRemoveUnit(lineG, u)
            call RemoveUnit(u)
        endloop
        loop
            exitwhen k >= lineN
            call DestroyTextTag(lineTT[k])
            set k = k + 1
        endloop
        set lineN = 0
        return
    endif
@LINEUP@    call Msg("Size line-up: Blizzard heroes first in each group, then the custom ones. Menu again to remove.")
endfunction

// race bases (2026-12-03, user: the sandbox only gave a Human town hall, so the other races could not be tried):
// r = 0 Human, 1 Orc, 2 Undead, 3 Night Elf.  The start base goes to the left column (x -2600, one row per player);
// the menu ones to the right, one column per race and one row per player, replacing that race's earlier menu base.
function Race_Of takes player pl returns integer
    local race r = GetPlayerRace(pl)
    if r == RACE_ORC then
        return 1
    elseif r == RACE_UNDEAD then
        return 2
    elseif r == RACE_NIGHTELF then
        return 3
    endif
    return 0
endfunction

function Race_Base takes integer p, integer r, boolean menu returns nothing
    local integer hall = 'htow'
    local integer peon = 'hpea'
    local real x = -2600.0
    local real y = 400.0 - p * 640.0
    local integer k = 0
    if r == 1 then
        set hall = 'ogre'
        set peon = 'opeo'
    elseif r == 2 then
        set hall = 'unpl'
        set peon = 'uaco'
    elseif r == 3 then
        set hall = 'etol'
        set peon = 'ewsp'
    elseif r == 4 then
        // the five new races: their units and scripts come with _aiw_src rc_sandbox.py
        set hall = 'uV20'
        set peon = 'uV01'
    elseif r == 5 then
        set hall = 'hB20'
        set peon = 'hB01'
    elseif r == 6 then
        set hall = 'nG20'
        set peon = 'nG01'
    elseif r == 7 then
        set hall = 'nN20'
        set peon = 'nN01'
    elseif r == 8 then
        set hall = 'hE20'
        set peon = 'hE01'
    endif
    if menu then
        set x = 1000.0 + 560.0 * r
        set y = 200.0 - p * 600.0
        if r >= 7 then
            // no room left beside the heroes: south of the arena, two places for each player
            set x = -2750.0 + 1400.0 * p + 700.0 * (r - 7)
            set y = -2700.0
        elseif r >= 4 then
            // no room left on the right: next to the player's own base
            set x = -2040.0 + 560.0 * (r - 4)
        endif
        if raceHall[p * 16 + r] != null and GetWidgetLife(raceHall[p * 16 + r]) > 0.405 then
            call Msg("You already have that base.")
            if GetLocalPlayer() == Player(p) then
                call PanCameraToTimed(x, y - 300.0, 0.5)
            endif
            return
        endif
    endif
    if r == 2 or r == 4 then
        call SetBlight(Player(p), x, y, 900.0, true)
    endif
    set raceHall[p * 16 + r] = CreateUnit(Player(p), hall, x, y, 270.0)
    loop
        exitwhen k >= 5
        call CreateUnit(Player(p), peon, x - 240.0 + 120.0 * k, y - 380.0, 270.0)
        set k = k + 1
    endloop
    if menu and GetLocalPlayer() == Player(p) then
        call PanCameraToTimed(x, y - 300.0, 0.5)
    endif
endfunction

function SpawnArmy takes integer p returns nothing
    local integer k = 0
    loop
        exitwhen k >= 14
        if k < 8 then
            call CreateUnit(Player(p), 'hfoo', @HX@ + GetRandomReal(-300.0, 300.0), @HY@ - 450.0, 270.0)
        elseif k < 12 then
            call CreateUnit(Player(p), 'hrif', @HX@ + GetRandomReal(-300.0, 300.0), @HY@ - 600.0, 270.0)
        else
            call CreateUnit(Player(p), 'hmpr', @HX@ + GetRandomReal(-200.0, 200.0), @HY@ - 700.0, 270.0)
        endif
        set k = k + 1
    endloop
endfunction

// mode 1: +n levels, 2: set level n, 3: refresh, 4: wound
function Sel_Do takes player pl, integer mode, integer n returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsSelected(g, pl, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if mode == 1 and IsUnitType(u, UNIT_TYPE_HERO) then
            call SetHeroLevel(u, GetHeroLevel(u) + n, true)
        elseif mode == 2 and IsUnitType(u, UNIT_TYPE_HERO) and n > 0 then
            if n > GetHeroLevel(u) then
                call SetHeroLevel(u, n, true)
            elseif n < GetHeroLevel(u) then
                call UnitStripHeroLevel(u, GetHeroLevel(u) - n)
            endif
        elseif mode == 3 then
            call SetUnitState(u, UNIT_STATE_LIFE, GetUnitState(u, UNIT_STATE_MAX_LIFE))
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MAX_MANA))
            call UnitResetCooldown(u)
        elseif mode == 4 then
            call SetUnitState(u, UNIT_STATE_LIFE, GetUnitState(u, UNIT_STATE_MAX_LIFE) * 0.25)
            call SetUnitState(u, UNIT_STATE_MANA, 0.0)
        endif
    endloop
@ZV_SYNC@    call DestroyGroup(g)
    set g = null
endfunction

function GiveGold takes player pl returns nothing
    call SetPlayerState(pl, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(pl, PLAYER_STATE_RESOURCE_GOLD) + 500000)
    call SetPlayerState(pl, PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(pl, PLAYER_STATE_RESOURCE_LUMBER) + 500000)
endfunction

@MENU@

function OnEsc takes nothing returns nothing
    call Menu_Show(GetPlayerId(GetTriggerPlayer()), 0)
endfunction

function OnChat takes nothing returns nothing
    local player pl = GetTriggerPlayer()
    local string s = StringCase(GetEventPlayerChatString(), false)
    if s == "-menu" then
        call Menu_Show(GetPlayerId(pl), 0)
    elseif SubString(s, 0, 5) == "-lvl " then
        call Sel_Do(pl, 2, S2I(SubString(s, 5, StringLength(s))))
    elseif s == "-r" or s == "-refresh" then
        call Sel_Do(pl, 3, 0)
    elseif s == "-wound" then
        call Sel_Do(pl, 4, 0)
    elseif s == "-gold" then
        call GiveGold(pl)
    elseif s == "-clear" then
        call ClearEnemies()
    elseif s == "-reset" then
        call Dmg_Reset()
    elseif s == "-day" then
        call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.0)
    elseif s == "-night" then
        call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 0.0)
    endif
    set pl = null
endfunction

//---------------------------------------------------------------------------
//  setup
//---------------------------------------------------------------------------
function InitHeroes takes nothing returns nothing
''')
    for k, (hid, name) in enumerate(HEROES + RACE_HEROES):
        A("    set heroId[%d] = '%s'\n    set heroName[%d] = \"%s\"\n" % (k, hid, k, name))
    A('''endfunction

function Shop takes integer id, real x, real y, string label returns nothing
    local texttag tt = CreateTextTag()
    call CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), id, x, y, 270.0)
    call SetTextTagText(tt, label, 0.026)
    call SetTextTagPos(tt, x - StringLength(label) * 6.0, y + 120.0, 260.0)
    call SetTextTagColor(tt, 255, 230, 120, 255)
    call SetTextTagPermanent(tt, true)
    set tt = null
endfunction

function CreateShops takes nothing returns nothing
''')
    pos = shop_positions()
    for (uid, name, ids, _) in SHOPS:
        x, y = pos[uid]
        A("    call Shop('%s', %s, %s, \"%s\")\n" % (uid, jr(x), jr(y), name))
    houses = [(a[0], a[1]) for a in ALTARS[:4]] + [(ALTARS[4][0], ALTARS[4][1])] + [(g[1], g[2]) for g in custom_groups()]
    places = [k for k in range(len(HOUSE_X)) if k not in RACE_PLACES]
    assert len(houses) == len(places)
    for k, (uid, name) in zip(places, houses):
        A("    call Shop('%s', %s, %s, \"%s\")\n" % (uid, jr(HOUSE_X[k]), jr(HOUSE_Y), name))
    A('''endfunction

function SetupPlayers takes nothing returns nothing
    local integer p = 0
    local trigger te = CreateTrigger()
    local trigger tc = CreateTrigger()
    set trgDmg = CreateTrigger()
    call TriggerAddAction(trgDmg, function Dmg_OnHit)
    set trgMenu = CreateTrigger()
    call TriggerAddAction(trgMenu, function Menu_Click)
    call TriggerAddAction(te, function OnEsc)
    call TriggerAddAction(tc, function OnChat)
    loop
        exitwhen p >= @NP@
        set dlg[p] = DialogCreate()
        call TriggerRegisterDialogEvent(trgMenu, dlg[p])
        call TriggerRegisterPlayerEvent(te, Player(p), EVENT_PLAYER_END_CINEMATIC)
        call TriggerRegisterPlayerChatEvent(tc, Player(p), "-", false)
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, 500000)
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, 500000)
            call Race_Base(p, Race_Of(Player(p)), false)
            call SetPlayerState(Player(p), PLAYER_STATE_FOOD_CAP_CEILING, 400)
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP, 400)
            if GetLocalPlayer() == Player(p) then
                call SetCameraPosition(@HX@, @HY@ - 200.0)
            endif
        endif
        set p = p + 1
    endloop
    set te = null
    set tc = null
endfunction

function Begin takes nothing returns nothing
    local integer p = 0
    local integer rows = 1
    local integer r
    local multiboarditem it
    call FogEnable(false)
    call FogMaskEnable(false)
    loop
        exitwhen p >= @NP@
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            set mbRow[p] = rows
            set rows = rows + 1
        endif
        set p = p + 1
    endloop
    set mb = CreateMultiboard()
    call MultiboardSetRowCount(mb, rows)
    call MultiboardSetColumnCount(mb, 5)
    call MultiboardSetTitleText(mb, "Damage meter")
    call MultiboardSetItemsStyle(mb, true, false)
    call MultiboardSetItemsWidth(mb, 0.05)
    set r = 0
    loop
        exitwhen r >= rows
        set it = MultiboardGetItem(mb, r, 0)
        call MultiboardSetItemWidth(it, 0.09)
        call MultiboardReleaseItem(it)
        set r = r + 1
    endloop
    set it = null
    call MB_Set(0, 0, "Player")
    call MB_Set(0, 1, "Total")
    call MB_Set(0, 2, "DPS 10s")
    call MB_Set(0, 3, "Max hit")
    call MB_Set(0, 4, "Hits")
    set p = 0
    loop
        exitwhen p >= @NP@
        if mbRow[p] > 0 then
            call MB_Set(mbRow[p], 0, GetPlayerName(Player(p)))
        endif
        set p = p + 1
    endloop
    call MultiboardDisplay(mb, true)
    call Dmg_Refresh()
    call TimerStart(CreateTimer(), 1.0, true, function Dmg_Tick)
    call Msg("|cffffcc00Test Sandbox|r - press |cff00ff00ESC|r (or type -menu) for heroes, enemies and tools.")
    call Msg("Shops sell every item (gold and lumber: 500000). Chat: -lvl N, -r (refresh), -wound, -gold, -clear, -reset, -day, -night")
    call Msg("Floating numbers: |cffffdc28yellow|r = hero damage, |cffa0d2ffblue|r = other units. The board counts damage to enemies only.")
endfunction

function InitCustomPlayerSlots takes nothing returns nothing
''')
    for i in range(NPLAYERS):
        A('    call SetPlayerStartLocation(Player(%d), %d)\n    call ForcePlayerStartLocation(Player(%d), %d)\n'
          '    call SetPlayerColor(Player(%d), ConvertPlayerColor(%d))\n    call SetPlayerRacePreference(Player(%d), RACE_PREF_HUMAN)\n'
          '    call SetPlayerRaceSelectable(Player(%d), true)\n    call SetPlayerController(Player(%d), MAP_CONTROL_USER)\n'
          % (i, i, i, i, i, i, i, i, i))
    A('endfunction\n\nfunction InitCustomTeams takes nothing returns nothing\n')
    for i in range(NPLAYERS):
        A('    call SetPlayerTeam(Player(%d), 0)\n    call SetPlayerState(Player(%d), PLAYER_STATE_ALLIED_VICTORY, 1)\n' % (i, i))
    for i in range(NPLAYERS):
        for j in range(NPLAYERS):
            if i != j:
                A('    call SetPlayerAllianceStateAllyBJ(Player(%d), Player(%d), true)\n'
                  '    call SetPlayerAllianceStateVisionBJ(Player(%d), Player(%d), true)\n' % (i, j, i, j))
    xmin, ymin, xmax, ymax = -W * 64.0 + (MARGIN + 4) * 128.0, -H * 64.0 + (MARGIN + 2) * 128.0, W * 64.0 - (MARGIN + 4) * 128.0, H * 64.0 - (MARGIN + 2) * 128.0
    dnc = BS.join(['Environment', 'DNC', 'DNCLordaeron', 'DNCLordaeron%s', 'DNCLordaeron%s.mdl'])
    A('''endfunction

function main takes nothing returns nothing
    call SetCameraBounds(%s + GetCameraMargin(CAMERA_MARGIN_LEFT), %s + GetCameraMargin(CAMERA_MARGIN_BOTTOM), %s - GetCameraMargin(CAMERA_MARGIN_RIGHT), %s - GetCameraMargin(CAMERA_MARGIN_TOP), %s + GetCameraMargin(CAMERA_MARGIN_LEFT), %s - GetCameraMargin(CAMERA_MARGIN_TOP), %s - GetCameraMargin(CAMERA_MARGIN_RIGHT), %s + GetCameraMargin(CAMERA_MARGIN_BOTTOM))
    call SetDayNightModels("%s", "%s")
    call NewSoundEnvironment("Default")
    call SetMapMusic("Music", true, 0)
    call InitBlizzard()
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.0)
    call SuspendTimeOfDay(true)
    call InitHeroes()
    call SetupPlayers()
    call CreateShops()
    call SetupDivine()
    call TimerStart(CreateTimer(), 1.0, false, function Begin)
endfunction

function config takes nothing returns nothing
    call SetMapName("%s")
    call SetMapDescription("Every custom item and hero, training dummies and a damage meter.")
    call SetPlayers(%d)
    call SetTeams(1)
    call SetGamePlacement(MAP_PLACEMENT_USE_MAP_SETTINGS)
''' % (jr(xmin), jr(ymin), jr(xmax), jr(ymax), jr(xmin), jr(ymax), jr(xmax), jr(ymin),
       dnc % ('Terrain', 'Terrain'), dnc % ('Unit', 'Unit'), TITLE, NPLAYERS))
    for i in range(NPLAYERS):
        A('    call DefineStartLocation(%d, %s, %s)\n' % (i, jr(HERO_X - 450 + 300 * i), jr(HERO_Y)))
    A('    call InitCustomPlayerSlots()\n    call InitCustomTeams()\nendfunction\n')
    s = ''.join(L)
    # the sealed Zovaal's Straining the Seal (zovaal.py) must not triple the levels these buttons give
    zv_sync = '    if mode <= 2 then\n        set ZV_Sync = true\n    endif\n'
    s = s.replace('@ZV_SYNC@', zv_sync if any(h[0] == zovaal.UNBOUND for h in HEROES) else '')
    for k, v in {'@MENU@': menu_code(), '@LINEUP@': lineup_code(), '@NP@': str(NPLAYERS), '@HX@': jr(HERO_X), '@HY@': jr(HERO_Y), '@EY@': jr(ENEMY_Y),
                 '@D0@': jr(DUMMY_ROWS['n020']), '@D1@': jr(DUMMY_ROWS['n021']), '@D2@': jr(DUMMY_ROWS['n022']),
                 '@AV@': divine.AVATAR_UNIT, '@AVG@': avatars.GOLEM, '@AVR@': avatars.RAGNAROS, '@LH@': str(len(HEROES + RACE_HEROES) - 1), '@NH@': str(len(HEROES + RACE_HEROES))}.items():
        s = s.replace(k, v)
    return s


# ---------------------------------------------------------------- terrain, minimap
GROUND = ['Lgrs', 'Ldrt', 'Ldro', 'Lgrd']
ZONES = [   # (tile index, x0, y0, x1, y1) in world units
    (1, -2500.0, -2700.0, 2500.0, -800.0),        # arena: dirt
    (2, -2750.0, 700.0, 2750.0, 2000.0),           # shop street: rough dirt
    (3, -700.0, -500.0, 700.0, 500.0),             # hero spot: dark grass
]


def terrain():
    t = Terrain(W, H, 'L', GROUND, ['CLdi', 'CLgr'], (MARGIN,) * 4)
    for y in range(t.ny):
        for x in range(t.nx):
            wx, wy = t.world(x, y)
            for (tex, x0, y0, x1, y1) in ZONES:
                if x0 <= wx <= x1 and y0 <= wy <= y1:
                    t.tex[t.i(x, y)] = tex
    return t


def minimap(t):
    img = Image.new('RGB', (256, 256), (40, 110, 40))
    d = ImageDraw.Draw(img)

    def px(wx, wy):
        return (wx / 128.0 + W / 2.0) / W * 256, 256 - (wy / 128.0 + H / 2.0) / H * 256
    cols = {1: (120, 90, 50), 2: (100, 85, 60), 3: (30, 80, 30)}
    for (tex, x0, y0, x1, y1) in ZONES:
        a, b = px(x0, y1)
        c, e = px(x1, y0)
        d.rectangle([a, b, c, e], fill=cols[tex])
    edge = MARGIN / W * 256
    d.rectangle([0, 0, 255, edge], fill=(0, 0, 0))
    d.rectangle([0, 256 - edge, 255, 255], fill=(0, 0, 0))
    d.rectangle([0, 0, edge, 255], fill=(0, 0, 0))
    d.rectangle([256 - edge, 0, 255, 255], fill=(0, 0, 0))
    return img, px


def mmp(px):
    ents = []
    for (x, y) in shop_positions().values():
        a, b = px(x, y)
        ents.append((1, int(a), int(b), (255, 255, 255, 255)))
    out = struct.pack('<ii', 0, len(ents))
    for tp, x, y, c in ents:
        out += struct.pack('<iii4B', tp, x, y, *c)
    return out


def main():
    t0 = time.time()
    args = [a for a in sys.argv[1:] if a != '--clean']
    clean_only = '--clean' in sys.argv[1:]
    allow_missing = '--allow-missing' in sys.argv[1:]
    args = [a for a in args if a != '--allow-missing']
    final = args[0] if args else OUT_DEFAULT
    # MapGen's own sandbox goes to _build\clean\ first; the layer (object records) then writes final
    out = final if clean_only else os.path.join(os.path.dirname(HERE), '_build', 'clean', os.path.basename(final))
    n_items = check_shops()
    lk = lichking.load()
    if lk and (lichking.HERO, lichking.HERO_NAME) not in HEROES:
        HEROES.append((lichking.HERO, lichking.HERO_NAME))      # neutral page: 8 tavern heroes + the custom ones
    ky = kyrestia.load()
    if ky and (kyrestia.HERO, kyrestia.HERO_NAME) not in HEROES:
        HEROES.append((kyrestia.HERO, kyrestia.HERO_NAME))
    dd = ddheroes.load()
    if dd:
        HEROES.extend(h for h in ddheroes.HEROES if h not in HEROES)
    h3 = heroes3.load()
    if h3:
        HEROES.extend(h for h in heroes3.HEROES if h not in HEROES)
    dr = deathrose.load()
    if dr:
        HEROES.extend(h for h in deathrose.HEROES if h not in HEROES)
    vr = varian.load()
    if vr:
        HEROES.extend(h for h in varian.HEROES if h not in HEROES)
    h4 = heroes4.load()
    if h4:
        HEROES.extend(h for h in heroes4.HEROES if h not in HEROES)
    h5 = heroes5.load()
    if h5:
        HEROES.extend(h for h in heroes5.HEROES if h not in HEROES)
    h6 = heroes6.load()
    if h6:
        HEROES.extend(h for h in heroes6.HEROES if h not in HEROES)
    h7 = heroes7.load()
    if h7:
        HEROES.extend(h for h in heroes7.HEROES if h not in HEROES)
    h8 = heroes8.load()
    if h8:
        HEROES.extend(h for h in heroes8.HEROES if h not in HEROES)
    h9 = None                     # Salhadaar removed by the user
    h10 = heroes10.load()
    if h10:
        HEROES.extend(h for h in heroes10.HEROES if h not in HEROES)
    h11 = heroes11.load()
    if h11:
        HEROES.extend(h for h in heroes11.HEROES if h not in HEROES)
    h12 = heroes12.load()
    if h12:
        HEROES.extend(h for h in heroes12.HEROES if h not in HEROES)
    zv = zovaal.load() if h6 else None
    if h6:
        HEROES.extend(h for h in zovaal.HEROES if h not in HEROES)
    av = avatars.load()
    gv = guardians.load()             # the Guardians event (no clock in the sandbox: the menu starts it)
    modelcheck.require([('lichking', lk), ('kyrestia', ky), ('ddheroes', dd), ('heroes3', h3), ('deathrose', dr), ('varian', vr),
                        ('heroes4', h4), ('heroes5', h5), ('heroes6', h6), ('heroes7', h7), ('heroes8', h8), ('heroes10', h10),
                        ('heroes11', h11), ('heroes12', h12), ('zovaal', zv), ('guardians', gv)], allow_missing)
    t = terrain()
    lk_freeze = lichking.prepare_terrain(t) if lk else False
    src = script()
    if lk:
        src = lichking.inject(src, lk, t.ground)
    if ky:
        src = kyrestia.inject(src, ky)
    if dd:
        src = ddheroes.inject(src, dd)
    if h3:
        src = heroes3.inject(src, h3)
    if dr:
        src = deathrose.inject(src, dr)
    if vr:
        src = varian.inject(src, vr)
    if h4:
        src = heroes4.inject(src, h4)
    if h5:
        src = heroes5.inject(src, h5)
    if h6:
        src = heroes6.inject(src, h6)
    if h7:
        src = heroes7.inject(src, h7)
    if h8:
        src = heroes8.inject(src, h8)
    if h9:
        src = heroes9.inject(src, h9)
    if h10:
        src = heroes10.inject(src, h10)
    if h11:
        src = heroes11.inject(src, h11)
    if h12:
        src = heroes12.inject(src, h12)
    if h6:
        src = zovaal.inject(src, zv)
    if gv:
        src = guardians.inject(src, gv, auto=False)
    import statbonus
    src = statbonus.inject(src)        # SS_Bonus: custom spells grow with the main attribute
    errs = check(src, 'war3map.j', load_env())
    if errs:
        print('\n'.join(errs[:40]))
        raise SystemExit('JASS check failed')
    print('JASS check ok (%d lines), %d items in %d shops, %d heroes' % (src.count('\n'), n_items, len(SHOPS), len(HEROES)))
    players = [dict(id=i, type=1, race=0, fixed=2, name='Player %d' % (i + 1), x=HERO_X - 450 + 300 * i, y=HERO_Y)
               for i in range(NPLAYERS)]
    forces = [(0x0B, (1 << NPLAYERS) - 1, 'Testers')]
    w3i = w3i_bytes(TITLE, 'MapGen', 'Every custom item and hero, training dummies and a damage meter. Press ESC in game.',
                    '1-4 players', t, None, (MARGIN,) * 4, forces, players, 'L', FLAGS)
    img, px = minimap(t)
    model = objects.dimensius_files()
    print('Dimensius model:', 'imported' if model else 'folder missing - default model')
    files = {
        'war3map.w3e': t.to_w3e(),
        'war3map.w3i': w3i,
        'war3map.doo': Doodads().to_bytes(),
        'war3map.wpm': build_wpm(t),
        'war3map.j': src.encode('latin1'),
        'war3mapMap.blp': make_blp1(img),
        'war3map.mmp': mmp(px),
        'war3map.shd': bytes(W * 4 * H * 4),
        'war3map.w3r': struct.pack('<ii', 5, 0),
        'war3map.w3c': struct.pack('<ii', 0, 0),
        'war3map.w3t': objects.w3t_bytes(bool(model), item_override()),
        'war3map.w3u': w3u_bytes(bool(model), lk, ky, dd, h3, dr, vr, h4, h5, h6, h7, av, h8, h9, h10, h11, zv, None, h12, gv),
        'war3map.w3a': w3a_bytes(extra=(lichking.w3a_entries(lk) if lk else []) + (kyrestia.w3a_entries(ky) if ky else []) + (ddheroes.w3a_entries(dd) if dd else []) + (heroes3.w3a_entries(h3) if h3 else []) + (deathrose.w3a_entries(dr) if dr else []) + (varian.w3a_entries(vr) if vr else []) + (heroes4.w3a_entries(h4) if h4 else []) + (heroes5.w3a_entries(h5) if h5 else []) + (heroes6.w3a_entries(h6) if h6 else []) + (heroes7.w3a_entries(h7) if h7 else []) + (heroes8.w3a_entries(h8) if h8 else []) + (heroes9.w3a_entries(h9) if h9 else []) + (heroes10.w3a_entries(h10) if h10 else []) + (heroes11.w3a_entries(h11) if h11 else []) + (heroes12.w3a_entries(h12) if h12 else []) + (zovaal.w3a_entries(zv) if h6 else []) + guardians.w3a_entries() + avatars.w3a_entries(av) + far_buy_ability()),
    }
    imports = dict(model)
    buffs = (lichking.w3h_entries(lk) if lk else []) + (ddheroes.w3h_entries(dd) if dd else []) + (heroes5.w3h_entries(h5) if h5 else []) + (heroes7.w3h_entries(h7) if h7 else []) + divine.w3h_entries()
    if buffs:
        files['war3map.w3h'] = struct.pack('<i', 2) + objects._table([]) + objects._table(buffs)
    if lk:
        modelcheck.merge(imports, lichking.files(lk), 'lichking.files(lk)')
    if ky:
        modelcheck.merge(imports, kyrestia.files(ky), 'kyrestia.files(ky)')
    if dd:
        modelcheck.merge(imports, ddheroes.files(dd), 'ddheroes.files(dd)')
    if h3:
        modelcheck.merge(imports, heroes3.files(h3), 'heroes3.files(h3)')
    if dr:
        modelcheck.merge(imports, deathrose.files(dr), 'deathrose.files(dr)')
    if vr:
        modelcheck.merge(imports, varian.files(vr), 'varian.files(vr)')
    if h4:
        modelcheck.merge(imports, heroes4.files(h4), 'heroes4.files(h4)')
    if h5:
        modelcheck.merge(imports, heroes5.files(h5), 'heroes5.files(h5)')
    if h6:
        modelcheck.merge(imports, heroes6.files(h6), 'heroes6.files(h6)')
    if h7:
        modelcheck.merge(imports, heroes7.files(h7), 'heroes7.files(h7)')
    if h8:
        modelcheck.merge(imports, heroes8.files(h8), 'heroes8.files(h8)')
    if h9:
        modelcheck.merge(imports, heroes9.files(h9), 'heroes9.files(h9)')
    if h10:
        modelcheck.merge(imports, heroes10.files(h10), 'heroes10.files(h10)')
    if h11:
        modelcheck.merge(imports, heroes11.files(h11), 'heroes11.files(h11)')
    if h12:
        modelcheck.merge(imports, heroes12.files(h12), 'heroes12.files(h12)')
    if h6:
        modelcheck.merge(imports, zovaal.files(zv), 'zovaal.files(zv)')
    modelcheck.merge(imports, avatars.files(av), 'avatars.files(av)')
    if gv:
        modelcheck.merge(imports, guardians.files(gv), 'guardians.files(gv)')
    modelcheck.stop_on_problems(imports)      # broken / missing models and textures stop the build (modelcheck.py)
    imports = slim.slim_imports(imports, files['war3map.w3u'])     # smaller textures / models (slim.py)
    print('hero sizes (head height -> class target):')
    files['war3map.w3u'] = sizes.rescale_w3u(files['war3map.w3u'], imports)
    if imports:
        # the same art in fewer bytes; needs the final unit sizes, and a TGA changes its name (squeeze.py)
        imports = squeeze.files(imports, squeeze.scales(files['war3map.w3u']))
        files['war3map.imp'] = objects.imp_bytes(list(imports))
        files.update(imports)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    n = write_w3x(out, files, TITLE, NPLAYERS, FLAGS)
    q = MPQ(out)
    for name, data in files.items():
        assert q.read(name) == data, 'round-trip mismatch for ' + name
    print('wrote %s (%.2f MB, %.1fs), round-trip ok for %d files' % (os.path.abspath(out), n / 1048576.0, time.time() - t0, len(files)))
    if not clean_only:
        # cm_layer hero edits + the _aiw_src sandbox layers (vw, lv, kx, gd), in that order
        steps = os.path.join(os.path.dirname(HERE), '_aiw_src', 'build_sandbox.py')
        r = subprocess.run([sys.executable, '-I', steps, os.path.abspath(out), os.path.abspath(final)])
        if r.returncode:
            raise SystemExit('sandbox layers failed for ' + final)
        print('wrote %s (with the cm_layer hero edits and the _aiw_src sandbox layers)' % os.path.abspath(final))
        if not args:
            # MapGen is the origin: machines without it rebuild the sandbox from backup_before_aiw (install_all.py)
            import shutil
            root = os.path.dirname(HERE)
            name = os.path.basename(final)
            shutil.copyfile(out, os.path.join(root, 'backup_original', name))
            shutil.copyfile(os.path.join(root, '_build', 'base', name), os.path.join(root, 'backup_before_aiw', name))
            print('backups refreshed: backup_original and backup_before_aiw \\ %s' % name)


if __name__ == '__main__':
    main()
