"""Drakuru and the Night Elf Blademistress: two more custom heroes for the Hall of Legends.
(Zarah'Shar lived here until 2026-12-05; he is the undead leader of zarahshar.py now.  Drakuru was reworked as the
troll racial hero on 2026-12-09: his kit and trial are in drakuru.py, this module only wires him in.)

Models (the user's own downloads, read as data only):
  Drakuru - Troll overlord        Pierziz (concept BaiyuGalan); TrollSoul.mdx from the same download
  Night Elf Blademistress         Nyctaeus & Greedy Procrastinator (may only be shared inside a map)

Spells: standard Warcraft III hero abilities where one fits (their numbers are Blizzard's, already balanced) plus
spells from the packs the user gave earlier, rewritten for 1.24 with local variables:
  Drakuru                          see drakuru.py
  Blademistress (agility, melee)   Q Slash Strike (DD Universal Pack)                W Fan of Moonblades (fan of knives)
                                   E Lunar Reflexes (evasion)                       R Moonblade Storm (bladestorm)
"""
import os

import drakuru
import maiev
from mpq import MPQ

BLADE_DIR = os.environ.get('MAPGEN_BLADEMISTRESS', r'E:\War3\Model\Night Elf Blademistress')
DD_PACK = os.environ.get('MAPGEN_DDPACK', r'E:\War3\Model\DD Universal Pack v5.1c\DD Universal Pack v5.1c.w3x')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

DRAKURU, BLADE = drakuru.HERO, 'H0BM'
HEROES = [(DRAKURU, 'Drakuru'), (BLADE, 'Blademistress')]
DUMMY = 'h0N0'
assert (maiev.HERO, maiev.DUMMY) == (BLADE, DUMMY)

OWN_FILES = {
    'war3mapImported\\Blademistress.mdx': (BLADE_DIR, 'BlademistressNE2.mdx'),
    'NEBlademistressClassic.blp': (BLADE_DIR, 'NEBlademistressClassic.blp'),
    'NEBlademistressClassicGlo.blp': (BLADE_DIR, 'NEBlademistressClassicGlo.blp'),
}
OWN_FILES.update(drakuru.OWN_FILES)
PACK_FILES = ['war3mapImported\\instantdummy.mdx', P + 'BTN_CR_Amultsrtike.tga', PD + 'DISBTN_CR_Amultsrtike.tga',
              B1.join(('Spells', 'ShadowCrossing', 'DarkPillar.mdx'))]

# (id, base, button x, hotkey, name, icon, levels, mana/level or None, cooldown/level or None, learn, text, args,
#  {field: [value per level]})  - None keeps the base ability's value
# Anayel, 2026-12-06 rework
BQ_PATH, BQ_HIT, BQ_STACK, BQ_CD, BQ_RANGE = [150, 250, 350], [200, 330, 460], 5, 8, 800.0
BW_DMG, BW_R, BW_STACK, BW_CD = [180.0, 300.0, 420.0], 500.0, 5, 6
BE_EV, BE_CRIT, BE_MULT = [0.20, 0.30, 0.40], 20, [2.0, 2.5, 3.0]
BR_DUR, BR_DPS, BR_R, BR_HEAL, BR_CD = 8.0, 250.0, 300.0, 0.25, 120
BM_MAX, BM_KEEP, BM_AS, BM_DMG, BM_LS = 20, 6.0, 0.04, 3, 0.01
BM_EDGE_N, BM_EDGE_R = 4, 250.0
BM_KILLS, BM_HERO_AGI, BM_AGI_CAP = 5, 3, 60

SPELLS = {
    BLADE: [
        # 2026-12-06 (user: 'a self-reliant duelist who gets better and faster the longer she fights, innate Weapon
        # Master, as strong as the heroes reworked the day before'): numbers raised, Mastery stacks from Q / W / R
        ('A0B1', 'AUfn', 0, 'Q', 'Slash Strike', P + 'BTN_CR_Amultsrtike.tga', 3, [100, 110, 125], [BQ_CD] * 3,
         'The Blademistress dashes to an enemy, slashing everything on her way.',
         'Dashes to the target enemy. Every enemy ground unit on the way takes %d damage; the target is slashed twice '
         '(%d damage each). Gives %d Mastery.|n|n|cffffcc00Cooldown:|r %d seconds.',
         [(BQ_PATH[i], BQ_HIT[i], BQ_STACK, BQ_CD) for i in range(3)],
         {'Ufn1': [0.0] * 3, 'Ufn2': [0.0] * 3, 'aare': [1.0] * 3, 'aran': [BQ_RANGE] * 3, 'adur': [0.01] * 3,
          'ahdu': [0.01] * 3, 'atar': ['enemies,ground,neutral,organic,mechanical'] * 3}),
        ('A0B2', 'AEfk', 1, 'W', 'Fan of Moonblades', P + 'BTNFanOfKnives.blp', 3, None, [BW_CD] * 3,
         'Throws a ring of moon-silvered blades around her.',
         'Throws a ring of blades that deals %d damage to every enemy within %d, with no limit on the total. Each '
         'enemy hit gives 1 Mastery (%d at most).|n|n|cffffcc00Cooldown:|r %d seconds.',
         [(BW_DMG[i], BW_R, BW_STACK, BW_CD) for i in range(3)],
         {'Efk1': BW_DMG, 'Efk2': [99999.0] * 3, 'aare': [BW_R] * 3}),
        ('A0B3', 'AEev', 2, 'E', 'Lunar Reflexes', (PP + 'PASBTNEvasion.blp', P + 'BTNEvasion.blp'), 3, None, None,
         'Years of temple dances let her slip past blows and strike back.',
         'Gives a %d%% chance to avoid an attack and a %d%% chance to deal %.1f times normal damage.',
         [(BE_EV[i] * 100, BE_CRIT, BE_MULT[i]) for i in range(3)], {'Eev1': BE_EV}),
        ('A0B4', 'AOww', 3, 'R', 'Moonblade Storm', P + 'BTNWhirlwind.blp', 1, None, [BR_CD],
         'The Blademistress becomes a whirlwind of blades.',
         'Becomes a whirlwind of blades for %d seconds: immune to magic, dealing %d damage per second to enemy ground '
         'units within %d, plus her agility every second. While it spins her Mastery stays full and she heals %d%% of '
         'the damage it deals.|n|n|cffffcc00Cooldown:|r %d seconds.', [(BR_DUR, BR_DPS, BR_R, BR_HEAL * 100, BR_CD)],
         {'Oww1': [BR_DPS], 'adur': [BR_DUR], 'ahdu': [BR_DUR], 'aare': [BR_R]}),
    ],
}
NEW_ABILITIES = [
    ('A0B5', 'ACev', 'Weapon Master', 1, {
        'Eev1': [0.0], 'aart': [PP + 'PASBTNCriticalStrike.blp'], 'abpx': [3], 'abpy': [1], 'atp1': ['Weapon Master'],
        'aub1': ['Every hit on an enemy gives Anayel 1 Mastery (at most %d, all lost after %d seconds without a hit). Each '
                 'Mastery: +%d%% attack speed, +%d damage and %d%% life steal. At full Mastery every %dth hit also '
                 'cuts every enemy within %d for the same damage (Lunar Edge).|nShe keeps learning: +1 agility for '
                 'every %d enemies she kills and +%d for each hero, up to +%d agility.'
                 % (BM_MAX, BM_KEEP, BM_AS * 100, BM_DMG, BM_LS * 100, BM_EDGE_N, BM_EDGE_R, BM_KILLS, BM_HERO_AGI,
                    BM_AGI_CAP)]}),
    # 2026-12-09 (batch 6a): Weapon Master of the Blade of Elune, after the Maiev trial (maiev.py swaps it in)
    (maiev.WEAPON2, 'ACev', 'Weapon Master (Blade of Elune)', 1, {
        'Eev1': [0.0], 'aart': [PP + 'PASBTNCriticalStrike.blp'], 'abpx': [3], 'abpy': [1],
        'atp1': ['Weapon Master (Blade of Elune)'],
        'aub1': ['Every hit on an enemy gives Anayel 1 Mastery (at most %d, all lost after %d seconds without a hit). Each '
                 'Mastery: +%d%% attack speed, +%d damage and %d%% life steal. From %d Mastery every %dth hit also '
                 'cuts every enemy within %d for the same damage (Lunar Edge). Moonblade Storm lasts %d seconds.|nShe '
                 'keeps learning: +1 agility for every %d enemies she kills and +%d for each hero, up to +%d agility.'
                 % (maiev.MASTERY2, BM_KEEP, BM_AS * 100, BM_DMG, BM_LS * 100, BM_MAX, BM_EDGE_N, BM_EDGE_R,
                    maiev.STORM_T2, BM_KILLS, BM_HERO_AGI, BM_AGI_CAP)]}),
    ('A0B6', 'AOcr', 'Lunar Reflexes (critical)', 3, {'Ocr1': [BE_CRIT * 1.0] * 3, 'Ocr2': BE_MULT, 'Ocr3': [0.0] * 3,
                                                      'Ocr4': [0.0] * 3}),
]
# (base, class name, proper name, model, icon, scale, stats, extra, blurb)
HERO_DATA = {
    BLADE: ('Ewar', 'Blademistress', 'Anayel Lunarblade', 'war3mapImported\\Blademistress.mdl', P + 'BTNHeroWarden.blp',
            1.0, [('ustr', 0, 22), ('uagi', 0, 26), ('uint', 0, 14), ('ustp', 2, 2.4), ('uagp', 2, 3.0), ('uinp', 2, 1.6),
                  ('upra', 3, 'AGI'), ('ua1b', 0, 8), ('udef', 0, 0)],
            [('ubpx', 0, 1), ('ubpy', 0, 1), ('urac', 3, 'nightelf')],
            'Anayel Lunarblade, Blademistress of the Temple of Elune. A self-reliant duelist with twin moon blades: '
            'the longer she fights, the faster and deadlier she gets.|nLevel 10: the trial of Maiev Shadowsong.'),
}


def load():
    need = [os.path.join(d, f) for d, f in OWN_FILES.values()] + [DD_PACK]
    if not all(os.path.isfile(p) for p in need):
        return None
    q = MPQ(DD_PACK)
    h3 = {n: q.read(n) for n in PACK_FILES}
    if any(v is None for v in h3.values()):
        return None
    for arc, (d, f) in OWN_FILES.items():
        with open(os.path.join(d, f), 'rb') as fh:
            h3[arc] = fh.read()
    if any(h3[a][:4] != b'MDLX' for a in OWN_FILES if a.endswith('.mdx')):
        return None
    return h3


def w3a_entries(h3=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    out = []
    for hid, spells in SPELLS.items():
        for (nid, base, x, key, name, art, levels, mana, cd, learn, text, args, fields) in spells:
            art, rart = art if isinstance(art, tuple) else (art, art)
            ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                  F('aart', art), F('arar', rart), F('alev', levels), F('aher', 1),
                  F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)), F('arut', learn)]
            if levels == 1:
                ms.append(F('arlv', 6))
            else:
                ms += [F('arlv', 1), F('alsk', 2)]
            for lv in range(1, levels + 1):
                a = args[lv - 1]
                tip = text if a is None else text % (a if isinstance(a, tuple) else (a,))
                ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv), F('aub1', tip, lv)]
                if mana:
                    ms.append(F('amcs', mana[lv - 1], lv))
                if cd:
                    ms.append(F('acdn', float(cd[lv - 1]), lv))
                for fid, vals in fields.items():
                    if lv == 1 or int(meta[fid].get('repeat') or 0) > 0:
                        ms.append(F(fid, vals[lv - 1], lv))
            out.append((base, nid, ms))
    out += drakuru.w3a_entries() + maiev.w3a_entries()
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            for lv, v in enumerate(vals, 1):
                ms.append(F(fid, v, lv))
        out.append((base, nid, ms))
    return out


def units(h3=None):
    out = [('hfoo', DUMMY, [
        ('unam', 3, 'Dummy (H3)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
        ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
        ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0), ('umvr', 2, 3.0),
        ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)])]
    for hid, (base, cls, proper, model, icon, scale, stats, extra, blurb) in HERO_DATA.items():
        sp = SPELLS[hid]
        names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
        out.append((base, hid, [
            ('unam', 3, cls), ('upro', 3, proper), ('utip', 3, 'Hire |cffffcc00%s|r' % proper),
            ('utub', 3, blurb + '|n|n' + ('Innate: Weapon Master.|n' if hid == BLADE else '') + 'Spells: ' + names + '.'),
            ('umdl', 3, model), ('usca', 1, scale), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in sp)), ('uabi', 3, 'AInv,A0B5' if hid == BLADE else 'AInv'), ('ufoo', 0, 5),
        ] + stats + extra))
    return out + drakuru.units() + maiev.units()


def files(h3):
    return {n: h3[n] for n in PACK_FILES + list(OWN_FILES)}


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@BLINK@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl'),
    '@MIRROR@': _fx('Abilities', 'Spells', 'Orc', 'MirrorImage', 'MirrorImageCaster.mdl'),
    '@BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'BloodElfSpellThiefBlood.mdl'),
    '@DRAKURU@': DRAKURU, '@BLADE@': BLADE,
    '@EDGE_FX@': _fx('Abilities', 'Spells', 'NightElf', 'FanOfKnives', 'FanOfKnivesCaster.mdl'),
    '@AGI_FX@': _fx('Abilities', 'Spells', 'Items', 'AIam', 'AIamTarget.mdl'),
    '@BQ_P1@': '%.1f' % (BQ_PATH[1] - BQ_PATH[0]), '@BQ_P0@': '%.1f' % (2 * BQ_PATH[0] - BQ_PATH[1]),
    '@BQ_H1@': '%.1f' % (BQ_HIT[1] - BQ_HIT[0]), '@BQ_H0@': '%.1f' % (2 * BQ_HIT[0] - BQ_HIT[1]),
    '@BQ_STACK@': str(BQ_STACK), '@BW_R@': '%.1f' % BW_R, '@BW_STACK@': str(BW_STACK),
    '@BR_HEAL@': '%.2f' % BR_HEAL, '@BR_R@': '%.1f' % BR_R,
    '@BM_MAX@': str(BM_MAX), '@BM_KEEP@': '%.1f' % BM_KEEP, '@BM_AS@': '%.3f' % BM_AS, '@BM_DMG@': str(BM_DMG),
    '@BM_LS@': '%.3f' % BM_LS, '@BM_EDGE_N@': str(BM_EDGE_N), '@BM_EDGE_R@': '%.1f' % BM_EDGE_R,
    '@BM_KILLS@': str(BM_KILLS), '@BM_HERO_AGI@': str(BM_HERO_AGI), '@BM_AGI_CAP@': str(BM_AGI_CAP),
    '@BM_WON@': maiev.WEAPON2, '@BM_MAX2@': str(maiev.MASTERY2), '@BTROPHY@': maiev.TROPHY,
    '@BTR_Q@': '%.2f' % (1.0 + maiev.TR_Q), '@BTR_BOUNCE@': str(maiev.TR_BOUNCE), '@BTR_BR@': '%.1f' % maiev.TR_BR,
}
assert BQ_PATH[2] - BQ_PATH[1] == BQ_PATH[1] - BQ_PATH[0] and BQ_HIT[2] - BQ_HIT[1] == BQ_HIT[1] - BQ_HIT[0]

GLOBALS = '''    // ---- Drakuru / Blademistress
    hashtable H3_HT = null
    group BM_G = null
    boolean BM_Busy = false
'''

JASS = r'''//===========================================================================
//  Blademistress spells (Slash Strike from DD Universal Pack, the rest from
//  Forbidden Spell Pack 2.5), rewritten for 1.24 with local variables
//===========================================================================
function H3_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H3_InMap takes real x, real y returns boolean
    return x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
endfunction

function H3_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

//---------------------------------------------------------------- Blademistress: Weapon Master (2026-12-06)
// per hero (H3_HT, key = hero handle): 10 Mastery, 11 seconds left, 12 damage bonus applied, 13 base attack cooldown,
// 14 hits at full Mastery, 15 kills, 16 agility learnt
function BM_Apply takes unit u returns nothing
    local integer k = GetHandleId(u)
    local integer n = LoadInteger(H3_HT, k, 10)
    local integer old = LoadInteger(H3_HT, k, 12)
    if not HaveSavedReal(H3_HT, k, 13) then
        call SaveReal(H3_HT, k, 13, BlzGetUnitAttackCooldown(u, 0))
    endif
    call BlzSetUnitBaseDamage(u, BlzGetUnitBaseDamage(u, 0) - old + n * @BM_DMG@, 0)
    call SaveInteger(H3_HT, k, 12, n * @BM_DMG@)
    call BlzSetUnitAttackCooldown(u, LoadReal(H3_HT, k, 13) / (1.0 + @BM_AS@ * n), 0)
endfunction

// the Mastery cap: @BM_MAX2@ for the Blade of Elune (Weapon Master @BM_WON@, maiev.py)
function BM_Max takes unit u returns integer
    if GetUnitAbilityLevel(u, '@BM_WON@') > 0 then
        return @BM_MAX2@
    endif
    return @BM_MAX@
endfunction

function BM_Add takes unit u, integer d returns nothing
    local integer k = GetHandleId(u)
    local integer n = IMinBJ(BM_Max(u), LoadInteger(H3_HT, k, 10) + d)
    if not IsUnitInGroup(u, BM_G) then
        call GroupAddUnit(BM_G, u)
    endif
    call SaveReal(H3_HT, k, 11, @BM_KEEP@)
    if n != LoadInteger(H3_HT, k, 10) then
        call SaveInteger(H3_HT, k, 10, n)
        call BM_Apply(u)
    endif
endfunction

// 0.5 s: Mastery runs out after @BM_KEEP@ s without a hit; Moonblade Storm keeps it full and cuts for half her agility
function BM_TickEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local real t
    local group g
    local unit v
    local real d
    if GetWidgetLife(u) <= 0.405 then
        if LoadInteger(H3_HT, k, 10) > 0 then
            call SaveInteger(H3_HT, k, 10, 0)
            call BM_Apply(u)
        endif
    elseif GetUnitAbilityLevel(u, 'BOww') > 0 then
        call BM_Add(u, BM_Max(u))
        set d = 0.5 * I2R(GetHeroAgi(u, true))
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(u), GetUnitY(u), @BR_R@, null)
        loop
            set v = FirstOfGroup(g)
            exitwhen v == null
            call GroupRemoveUnit(g, v)
            if H3_Ok(v, GetOwningPlayer(u)) and not IsUnitType(v, UNIT_TYPE_FLYING) then
                call UnitDamageTarget(u, v, d, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    else
        set t = LoadReal(H3_HT, k, 11) - 0.5
        call SaveReal(H3_HT, k, 11, t)
        if t <= 0.0 and LoadInteger(H3_HT, k, 10) > 0 then
            call SaveInteger(H3_HT, k, 10, 0)
            call SaveInteger(H3_HT, k, 14, 0)
            call BM_Apply(u)
        endif
    endif
    set u = null
    set v = null
endfunction

function BM_Tick takes nothing returns nothing
    call ForGroup(BM_G, function BM_TickEach)
endfunction

// Mastery counter over her head (2026-12-06, user: hard to follow without one), seen by everyone; key 17 = texttag
function BM_TagEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer n = LoadInteger(H3_HT, k, 10)
    local texttag tt = LoadTextTagHandle(H3_HT, k, 17)
    local string col = "|cff9fd4ff"
    local string agi = ""
    if LoadInteger(H3_HT, k, 16) > 0 then
        set agi = "  |cff80ff80+" + I2S(LoadInteger(H3_HT, k, 16)) + " AGI|r"
    endif
    if tt == null then
        set tt = CreateTextTag()
        call SetTextTagPermanent(tt, true)
        call SaveTextTagHandle(H3_HT, k, 17, tt)
    endif
    if n > 0 and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) then
        if n >= BM_Max(u) then
            set col = "|cffffd700"
        endif
        call SetTextTagText(tt, col + "Mastery " + I2S(n) + "/" + I2S(BM_Max(u)) + "|r" + agi, 0.023)
        call SetTextTagPosUnit(tt, u, 230.0)
        call SetTextTagVisibility(tt, true)
    else
        call SetTextTagVisibility(tt, false)
    endif
    set u = null
    set tt = null
endfunction

function BM_Tags takes nothing returns nothing
    call ForGroup(BM_G, function BM_TagEach)
endfunction

function BM_OnDamage takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local integer k
    local integer n
    local real heal = 0.0
    local group g
    local unit w
    if BM_Busy or GetUnitTypeId(s) != '@BLADE@' or d <= 0.0 or not IsUnitEnemy(v, GetOwningPlayer(s)) then
        set s = null
        set v = null
        return
    endif
    set k = GetHandleId(s)
    if GetUnitAbilityLevel(s, 'BOww') > 0 then
        // Moonblade Storm (its own blades and the agility cuts): heal, no Lunar Edge
        set heal = d * @BR_HEAL@
    elseif BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL then
        // an attack (1.31 has no BlzGetEventIsAttack; Slash Strike's cuts count as hits too)
        call BM_Add(s, 1)
        set n = LoadInteger(H3_HT, k, 10)
        set heal = d * @BM_LS@ * n
        if n >= @BM_MAX@ then
            call SaveInteger(H3_HT, k, 14, LoadInteger(H3_HT, k, 14) + 1)
            if LoadInteger(H3_HT, k, 14) >= @BM_EDGE_N@ then
                call SaveInteger(H3_HT, k, 14, 0)
                set BM_Busy = true
                call DestroyEffect(AddSpecialEffect("@EDGE_FX@", GetUnitX(v), GetUnitY(v)))
                set g = CreateGroup()
                call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), @BM_EDGE_R@, null)
                loop
                    set w = FirstOfGroup(g)
                    exitwhen w == null
                    call GroupRemoveUnit(g, w)
                    if H3_Ok(w, GetOwningPlayer(s)) then
                        call UnitDamageTarget(s, w, d, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                        set heal = heal + d * @BM_LS@ * n
                    endif
                endloop
                call DestroyGroup(g)
                set g = null
                set BM_Busy = false
            endif
        endif
    endif
    if heal > 0.0 and GetWidgetLife(s) > 0.405 then
        call SetWidgetLife(s, GetWidgetLife(s) + heal)
    endif
    set s = null
    set v = null
    set w = null
endfunction

// she keeps learning: +1 agility every @BM_KILLS@ kills, +@BM_HERO_AGI@ for a hero, @BM_AGI_CAP@ at most
function BM_OnDeath takes nothing returns nothing
    local unit s = GetKillingUnit()
    local unit v = GetTriggerUnit()
    local integer k
    local integer add = 0
    local integer have
    if s == null or GetUnitTypeId(s) != '@BLADE@' or not IsUnitEnemy(v, GetOwningPlayer(s)) or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set s = null
        set v = null
        return
    endif
    set k = GetHandleId(s)
    set have = LoadInteger(H3_HT, k, 16)
    if IsUnitType(v, UNIT_TYPE_HERO) then
        set add = @BM_HERO_AGI@
    else
        call SaveInteger(H3_HT, k, 15, LoadInteger(H3_HT, k, 15) + 1)
        if LoadInteger(H3_HT, k, 15) >= @BM_KILLS@ then
            call SaveInteger(H3_HT, k, 15, 0)
            set add = 1
        endif
    endif
    set add = IMinBJ(add, @BM_AGI_CAP@ - have)
    if add > 0 then
        call SaveInteger(H3_HT, k, 16, have + add)
        call SetHeroAgi(s, GetHeroAgi(s, false) + add, true)
        call DestroyEffect(AddSpecialEffectTarget("@AGI_FX@", s, "origin"))
    endif
    set s = null
    set v = null
endfunction

// Lunar Reflexes: the hidden critical strike follows the skill's level
function BM_OnLearn takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetLearnedSkill() == 'A0B3' then
        if GetUnitAbilityLevel(u, 'A0B6') == 0 then
            call UnitAddAbility(u, 'A0B6')
            call UnitMakeAbilityPermanent(u, true, 'A0B6')
            call BlzUnitHideAbility(u, 'A0B6', true)
        endif
        call SetUnitAbilityLevel(u, 'A0B6', GetUnitAbilityLevel(u, 'A0B3'))
    endif
    set u = null
endfunction

function BM_Fan takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @BW_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H3_Ok(u, GetOwningPlayer(c)) then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    if n > 0 then
        call BM_Add(c, IMinBJ(n, @BW_STACK@))
    endif
    set g = null
    set c = null
endfunction

//---------------------------------------------------------------- Blademistress: Slash Strike
// the Umbra Crescent: the two cuts echo on the @BTR_BOUNCE@ enemies nearest to the target (within @BTR_BR@)
function BM_Echo takes unit c, unit v, real d returns nothing
    local group g = CreateGroup()
    local group done = CreateGroup()
    local unit u
    local unit best
    local real bd
    local real dd
    local integer i = 0
    call GroupAddUnit(done, v)
    loop
        exitwhen i >= @BTR_BOUNCE@
        set best = null
        set bd = 999999999.0
        call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), @BTR_BR@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if H3_Ok(u, GetOwningPlayer(c)) and not IsUnitInGroup(u, done) and IsUnitVisible(u, GetOwningPlayer(c)) then
                set dd = (GetUnitX(u) - GetUnitX(v)) * (GetUnitX(u) - GetUnitX(v)) + (GetUnitY(u) - GetUnitY(v)) * (GetUnitY(u) - GetUnitY(v))
                if dd < bd then
                    set bd = dd
                    set best = u
                endif
            endif
        endloop
        exitwhen best == null
        call GroupAddUnit(done, best)
        call DestroyEffect(AddSpecialEffectTarget("@MIRROR@", best, "origin"))
        call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", best, "chest"))
        call UnitDamageTarget(c, best, d, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call UnitDamageTarget(c, best, d, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        set i = i + 1
    endloop
    call DestroyGroup(g)
    call DestroyGroup(done)
    set g = null
    set done = null
    set best = null
endfunction

function BM_SlashTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(H3_HT, k, 0)
    local unit v = LoadUnitHandle(H3_HT, k, 1)
    local group hit = LoadGroupHandle(H3_HT, k, 2)
    local real dmg = LoadReal(H3_HT, k, 3)
    local integer n = LoadInteger(H3_HT, k, 4) + 1
    local player p = GetOwningPlayer(c)
    local real dx = GetUnitX(v) - GetUnitX(c)
    local real dy = GetUnitY(v) - GetUnitY(c)
    local real d = SquareRoot(dx * dx + dy * dy)
    local real x
    local real y
    local group g
    local unit u
    call SaveInteger(H3_HT, k, 4, n)
    if d <= 90.0 or n > 40 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405 then
        if d <= 90.0 and GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("@MIRROR@", c, "origin"))
            call UnitDamageTarget(c, v, LoadReal(H3_HT, k, 5), true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call UnitDamageTarget(c, v, LoadReal(H3_HT, k, 5), true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call IssueTargetOrder(c, "attack", v)
            if UnitHasItemOfTypeBJ(c, '@BTROPHY@') then
                call BM_Echo(c, v, LoadReal(H3_HT, k, 5))
            endif
        endif
        call SetUnitPathing(c, true)
        call SetUnitTimeScale(c, 1.0)
        call DestroyGroup(hit)
        call FlushChildHashtable(H3_HT, k)
        call DestroyTimer(t)
    else
        set x = GetUnitX(c) + dx / d * 60.0
        set y = GetUnitY(c) + dy / d * 60.0
        if H3_InMap(x, y) then
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
        call SetUnitFacing(c, Atan2(dy, dx) * bj_RADTODEG)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, 120.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if u != v and H3_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                call GroupAddUnit(hit, u)
                call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", u, "chest"))
                call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set t = null
    set c = null
    set v = null
    set hit = null
endfunction

function BM_Slash takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local integer lv = GetUnitAbilityLevel(c, 'A0B1')
    call SaveUnitHandle(H3_HT, k, 0, c)
    call SaveUnitHandle(H3_HT, k, 1, v)
    call SaveGroupHandle(H3_HT, k, 2, CreateGroup())
    call SaveReal(H3_HT, k, 3, @BQ_P0@ + @BQ_P1@ * lv)
    call SaveReal(H3_HT, k, 5, @BQ_H0@ + @BQ_H1@ * lv)
    if UnitHasItemOfTypeBJ(c, '@BTROPHY@') then
        call SaveReal(H3_HT, k, 3, LoadReal(H3_HT, k, 3) * @BTR_Q@)
        call SaveReal(H3_HT, k, 5, LoadReal(H3_HT, k, 5) * @BTR_Q@)
    endif
    call BM_Add(c, @BQ_STACK@)
    call SaveInteger(H3_HT, k, 4, 0)
    call DestroyEffect(AddSpecialEffect("@BLINK@", GetUnitX(c), GetUnitY(c)))
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 2.0)
    call TimerStart(t, 0.03, true, function BM_SlashTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- dispatch
function H3_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0B1' then
        call BM_Slash()
    elseif id == 'A0B2' then
        call BM_Fan()
    endif
endfunction

function H3_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H3_HT = InitHashtable()
    set BM_G = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H3_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function BM_OnDamage)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function BM_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function BM_OnLearn)
    call TimerStart(CreateTimer(), 0.5, true, function BM_Tick)
    call TimerStart(CreateTimer(), 0.04, true, function BM_Tags)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@BLADE@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''


def jass():
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h3):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + drakuru.GLOBALS + maiev.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + drakuru.jass() + maiev.jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call H3_Init()\n    call DK_Init()\n    call MV_Init()\n', 1)


# ---------------------------------------------------------------- the Hall of Legends (sells every custom hero)
HALL = 'n0HL'


def hall_unit(heroes):
    return ('ntav', HALL, [
        ('unam', 3, 'Hall of Legends'), ('utip', 3, 'Hall of Legends'), ('useu', 3, ','.join(heroes)),
        ('ides', 3, 'Hire legendary heroes.'), ('uclr', 0, 255), ('uclg', 0, 200), ('uclb', 0, 120), ('usca', 1, 1.1),
    ])
