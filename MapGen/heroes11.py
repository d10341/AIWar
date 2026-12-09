"""Winter Mage: a frost caster for the Hall of Legends II (button (3, 2), the last free slot).

Model: "Winter Mage" 2.0 by Jab1z, with its own attack missile (WinterMissile) - the user's own download, read as data
only.  MDX 800 using only textures shipped with the game (~0.6 MB).  No icon comes with it: the built-in Jaina icon.

Spells (every one ice and snow); one hero never has two abilities on the same base:
  Q Glacial Nova     Frost Nova (Blizzard numbers)
  W Winter Storm     Blizzard (Blizzard numbers)
  E Ice Armor        Frost Armor (Blizzard numbers, autocast)
  R Freezing Field   ultimate, written for 1.24: for 6 seconds, every half second a frost nova bursts on a random
                     enemy within 600 of her (70 damage in 200, slowing); she can keep moving and casting

2026-12-06 rework (user: 'an Eternal Winter innate that always slows enemies around her and +100% mana regeneration,
Frost Armor autocasts but nothing happens, W wider and impossible to interrupt, every slow lasts longer, R must root
too' - as strong as the heroes reworked the day before):
  innate Eternal Winter A1W7 (AOae with negative values on enemies: -30% move, -20% attack speed within 700) and
         A1W8 (AIrm, +100% mana regeneration)
  Q  Frost Nova 200/340/480 in 500 + 120/200/280 to the target, slow 8/10/12 s (heroes 4/5/6), cd 8
  W  she stops channelling at once and the storm runs in code (WM_Storm; a dummy's Blizzard gave only one wave in
     game): nothing can interrupt it, she moves and casts freely; 450 wide, 10 waves (1 a second) of 60/90/120 + the
     stat bonus on her own A1W2; enemies in it are slowed for 4 s (A1WA, Slow)
  E  Frost Armor +6/9/12 armor for 60 s, attackers slowed 8/10/12 s (heroes 5/6/7); the AUfu autocast only fires
     on allies being attacked, so WM_Armor also coats her and the nearest uncoated ally (heroes first) every 1.5 s
     through a dummy (A1W6)
  R  8 s, every 0.33 s a nova (150 + main attribute share, 300 wide, slow 6 s) on a random enemy within 900, and
     every enemy it hits is rooted 1.5 s (WM_Root: prop window 0 + the Ensnare model; a dummy Ensnare did not land)
"""
import os

import sindragosa

MODEL_DIR = os.environ.get('MAPGEN_WINTERMAGE', r'E:\War3\Model\Winter Mage')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
HERO, DUMMY = 'H0WM', 'h1W0'
HEROES = [(HERO, 'Winter Mage')]
assert (sindragosa.HERO, sindragosa.DUMMY) == (HERO, DUMMY)
MODEL = 'war3mapImported\\WinterMage.mdx'
MISSILE = 'war3mapImported\\WinterMissile.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, 'WinterMage2.0.mdx'), MISSILE: os.path.join(MODEL_DIR, 'WinterMissile.mdx')}
ZT = {'Htc1': 0.0, 'Htc3': 0.0, 'Htc4': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}   # no target
# (id, base, slot, hotkey, name, icon or None, levels, mana, cooldown, tips, fields)
Q_AOE, Q_TGT, Q_SLOW, Q_HSLOW = [200.0, 340.0, 480.0], [120.0, 200.0, 280.0], [8.0, 10.0, 12.0], [4.0, 5.0, 6.0]
W_R, W_WAVE, W_WAVES, W_SLOW = 450.0, [60.0, 90.0, 120.0], 10, 4.0
E_ARMOR, E_SLOW, E_HSLOW, E_DUR, E_EVERY = [6.0, 9.0, 12.0], [8.0, 10.0, 12.0], [5.0, 6.0, 7.0], 60.0, 1.5
R_DUR, R_STEP, R_RANGE, R_DMG, R_AREA, R_SLOW, R_ROOT = 8.0, 0.33, 900.0, 150.0, 300.0, 6.0, 1.5
R_N = int(R_DUR / R_STEP + 0.5)                              # 24 novas
AURA_R, AURA_MOVE, AURA_ATK, MANA_REGEN = 700.0, 0.30, 0.20, 1.0
SP = '|n|n|cffffcc00Cooldown:|r %d seconds.'
SPELLS = [
    ('A1W1', 'AUfn', 0, 'Q', 'Glacial Nova', None, 3, [125] * 3, [8] * 3, None, {}),
    ('A1W2', 'AHbz', 1, 'W', 'Winter Storm', None, 3, [100, 110, 120], [10] * 3, None, {}),
    ('A1W3', 'AUfu', 2, 'E', 'Ice Armor', None, 3, [40] * 3, [2] * 3, None, {}),
    ('A1W4', 'AHtc', 3, 'R', 'Freezing Field', P + 'BTNFreezingBreath.blp', 1, [175], [120], None, dict(ZT)),
]
Q_AOE_R = 500.0
_TIPS = {
    'A1W1': ['Blasts an enemy with ice: %d damage to it and %d to every other enemy within %d. They are slowed for %d '
             'seconds (heroes %d).' % (Q_AOE[i] + Q_TGT[i], Q_AOE[i], Q_AOE_R, Q_SLOW[i], Q_HSLOW[i]) + SP % 8
             for i in range(3)],
    'A1W2': ['A winter storm rages on the target area (%d wide): %d waves of %d damage. Nothing can interrupt it - the '
             'Winter Mage is free to move and cast at once. Every second enemies in the storm are slowed for %d '
             'seconds.' % (W_R, W_WAVES, W_WAVE[i], W_SLOW) + SP % 10 for i in range(3)],
    'A1W3': ['Coats an ally in ice for %d seconds: +%d armor, and melee attackers are slowed for %d seconds (heroes %d). '
             'The Winter Mage also coats herself and the nearest uncoated ally (heroes first) by herself every %.1f '
             'seconds.' % (E_DUR, E_ARMOR[i], E_SLOW[i], E_HSLOW[i], E_EVERY) + SP % 2 for i in range(3)],
    'A1W4': ['For %d seconds, every %.2f seconds a frost nova bursts on a random enemy within %d of the Winter Mage: '
             '%d damage to enemies within %d, which are rooted for %.1f seconds and slowed for %d seconds. She can keep '
             'moving and casting.' % (R_DUR, R_STEP, R_RANGE, R_DMG, R_AREA, R_ROOT, R_SLOW) + SP % 120],
}
_FIELDS = {
    'A1W1': {'Ufn1': Q_AOE, 'Ufn2': Q_TGT, 'aare': Q_AOE_R, 'adur': Q_SLOW, 'ahdu': Q_HSLOW},
    'A1W2': {'Hbz1': W_WAVES, 'Hbz2': W_WAVE, 'Hbz6': [w * 40 for w in W_WAVE], 'aare': W_R},
    'A1W3': {'Ufa1': E_DUR, 'Ufa2': E_ARMOR, 'adur': E_SLOW, 'ahdu': E_HSLOW},
}
SPELLS = [s[:9] + (_TIPS[s[0]], dict(s[10], **_FIELDS.get(s[0], {}))) for s in SPELLS]
_NV = {'amcs': 0, 'acdn': 0.0, 'aran': 2000.0, 'acas': 0.0}
NEW_ABILITIES = [
    ('A1W5', 'AUfn', 'Freezing Field (nova)', dict(_NV, Ufn1=R_DMG, Ufn2=0.0, aare=R_AREA, adur=R_SLOW, ahdu=R_SLOW)),
    ('A1W6', 'AUfu', 'Ice Armor (auto)', dict(_NV, Ufa1=E_DUR, Ufa2=E_ARMOR, adur=E_SLOW, ahdu=E_HSLOW)),
    ('A1W7', 'AOae', 'Eternal Winter', {
        'Oae1': -AURA_MOVE, 'Oae2': -AURA_ATK, 'aare': AURA_R, 'atar': 'air,ground,enemy,vuln,invu,neutral',
        'aart': P + 'BTNBreathOfFrost.blp', 'abpx': 3, 'abpy': 1, 'atp1': 'Eternal Winter',
        'aub1': 'Endless winter follows the Winter Mage: enemies within %d of her move %d%% slower and attack %d%% '
                'slower, and her mana regenerates %d%% faster.' % (AURA_R, AURA_MOVE * 100, AURA_ATK * 100,
                                                                  MANA_REGEN * 100)}),
    ('A1W8', 'AIrm', 'Eternal Winter (mana)', {'Imrp': MANA_REGEN}),
    # 2026-12-09 (batch 6a): the Archmage of Eternal Winter's aura after the Sindragosa trial (sindragosa.py swaps it in)
    (sindragosa.AURA2, 'AOae', 'Eternal Winter (Archmage)', {
        'Oae1': -sindragosa.AURA2_MOVE, 'Oae2': -sindragosa.AURA2_ATK, 'aare': AURA_R,
        'atar': 'air,ground,enemy,vuln,invu,neutral', 'aart': P + 'BTNBreathOfFrost.blp', 'abpx': 3, 'abpy': 1,
        'atp1': 'Eternal Winter (Archmage)', 'aub1': sindragosa.aura2_tip(AURA_R, MANA_REGEN)}),
    ('A1WA', 'Aslo', 'Winter Storm (slow)', dict(_NV, Slo1=0.5, Slo2=0.25, adur=W_SLOW, ahdu=W_SLOW, aran=1200.0)),
]
STATS = [('ustr', 0, 18), ('uagi', 0, 15), ('uint', 0, 26), ('ustp', 2, 2.2), ('uagp', 2, 1.5), ('uinp', 2, 3.6),
         ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 0)]


def load():
    if not all(os.path.isfile(p) for p in OWN_FILES.values()):
        return None
    out = {}
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    return out if all(v[:4] == b'MDLX' and v[8:12] == b'\x04\x00\x00\x00' for v in out.values()) else None


def w3a_entries(h11=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in SPELLS:
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('aher', 1), F('alev', levels), F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
        if art:
            ms += [F('aart', art), F('arar', art)]
        if tips:
            ms.append(F('arut', tips[0].split('|n')[0]))
        if levels == 1:
            ms.append(F('arlv', 6))
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v[0] if isinstance(v, list) else v))
        for lv in range(1, levels + 1):
            ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
            if tips:
                ms.append(F('aub1', tips[lv - 1], lv))
            if mana:
                ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            for fid, v in fields.items():
                if leveled(fid):
                    ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
        out.append((base, nid, ms))
    for nid, base, name, fields in NEW_ABILITIES:
        n = max([len(v) for v in fields.values() if isinstance(v, list)] or [1])
        ms = [F('anam', name), F('alev', n), F('aher', 0)]
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v[0] if isinstance(v, list) else v))
            else:
                ms += [F(fid, v[lv - 1] if isinstance(v, list) else v, lv) for lv in range(1, n + 1)]
        out.append((base, nid, ms))
    return out + sindragosa.w3a_entries()


def units(h11=None):
    icon = P + 'BTNJaina.blp'
    return [
        ('hfoo', DUMMY, [
            ('unam', 3, 'Dummy (Winter Mage)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
            ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
            ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0),
            ('umvr', 2, 3.0), ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)]),
        ('Hjai', HERO, [
            ('unam', 3, 'Winter Mage'), ('upro', 3, 'Winter Mage'), ('utip', 3, 'Hire the |cffffcc00Winter Mage|r'),
            ('utub', 3, 'A sorceress of endless winter. A ranged caster who freezes, slows and buries her enemies in '
                        'snow.|n|nInnate: Eternal Winter.|nSpells: Glacial Nova, Winter Storm, Ice Armor and Freezing Field (ultimate).'
                        '|nLevel 10: the trial of Sindragosa.'),
            ('umdl', 3, MODEL[:-4] + '.mdl'), ('ua1m', 3, MISSILE[:-4] + '.mdl'), ('usca', 1, 1.0),
            ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv,A1W7,A1W8'), ('ufoo', 0, 5), ('urac', 3, 'human'),
            ('ubpx', 0, 3), ('ubpy', 0, 2),
        ] + STATS)] + sindragosa.units()


def files(h11):
    return dict(h11)


GLOBALS = '''    // ---- Winter Mage
    group WM_G = null
    group WM_RootG = null
    hashtable WM_HT = null
'''

JASS = r'''//===========================================================================
//  Winter Mage (2026-12-06 rework): Freezing Field, Winter Storm, Ice Armor
//===========================================================================
function WM_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function WM_Dummy takes player p, real x, real y, integer abil, integer lv, real life returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', life)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    return d
endfunction

// root: the unit cannot move (prop window 0) for t seconds; it can still attack and cast
function WM_Root takes unit u, real t returns nothing
    local integer k = GetHandleId(u)
    if not IsUnitInGroup(u, WM_RootG) then
        call GroupAddUnit(WM_RootG, u)
        call SetUnitPropWindow(u, 0.0)
        call IssueImmediateOrder(u, "stop")
        call SaveEffectHandle(WM_HT, k, 1, AddSpecialEffectTarget("@ROOT_FX@", u, "origin"))
    endif
    call SaveReal(WM_HT, k, 0, RMaxBJ(t, LoadReal(WM_HT, k, 0)))
endfunction

function WM_RootEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local real t = LoadReal(WM_HT, k, 0) - 0.1
    if t <= 0.0 or GetWidgetLife(u) <= 0.405 then
        call SetUnitPropWindow(u, GetUnitDefaultPropWindow(u) * bj_DEGTORAD)
        call DestroyEffect(LoadEffectHandle(WM_HT, k, 1))
        call FlushChildHashtable(WM_HT, k)
        call GroupRemoveUnit(WM_RootG, u)
    else
        call SaveReal(WM_HT, k, 0, t)
    endif
    set u = null
endfunction

function WM_RootTick takes nothing returns nothing
    call ForGroup(WM_RootG, function WM_RootEach)
endfunction

// R: every @R_STEP@ s a nova on a random enemy within @R_RANGE@; everything it hits is rooted
function WM_Field takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    local unit pick
    local unit d
    local integer i = 0
    local integer n
    local real rt = @R_ROOT@
    if UnitHasItemOfTypeBJ(c, '@TROPHY@') then
        set rt = @R_ROOT2@
    endif
    loop
        exitwhen i >= @R_N@ or GetWidgetLife(c) <= 0.405
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @R_RANGE@, null)
        set pick = null
        set n = 0
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if WM_Foe(u, p) and IsUnitVisible(u, p) then
                set n = n + 1
                if GetRandomInt(1, n) == 1 then
                    set pick = u
                endif
            endif
        endloop
        if pick != null then
            set d = WM_Dummy(p, GetUnitX(pick), GetUnitY(pick), 'A1W5', 1, 2.0)
            call BlzSetAbilityRealLevelField(BlzGetUnitAbility(d, 'A1W5'), ABILITY_RLF_AREA_OF_EFFECT_DAMAGE, 0, BlzGetAbilityRealLevelField(BlzGetUnitAbility(d, 'A1W5'), ABILITY_RLF_AREA_OF_EFFECT_DAMAGE, 0) + SS_Bonus(c, @R_K@))
            call IssueTargetOrder(d, "frostnova", pick)
            call GroupEnumUnitsInRange(g, GetUnitX(pick), GetUnitY(pick), @R_AREA@, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if WM_Foe(u, p) then
                    call WM_Root(u, rt)
                endif
            endloop
        else
            call DestroyEffect(AddSpecialEffect("@SNOW@", GetUnitX(c) + GetRandomReal(-700.0, 700.0), GetUnitY(c) + GetRandomReal(-700.0, 700.0)))
        endif
        call TriggerSleepAction(@R_STEP@)
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set pick = null
    set d = null
endfunction

// W: the storm is done in code (a dummy's Blizzard gave only one wave in game): the hero stops channelling at once,
// then @W_WAVES@ waves, one a second, of the hero's own (stat-scaled) wave damage to every enemy within @W_R@, half to
// buildings, and a @W_SLOW@ s Slow on every enemy unit in it
function WM_Storm takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer lv = GetUnitAbilityLevel(c, 'A1W2')
    local real dmg = BlzGetAbilityRealLevelField(BlzGetUnitAbility(c, 'A1W2'), ABILITY_RLF_DAMAGE_HBZ2, lv - 1)
    local group g = CreateGroup()
    local unit u
    local unit s
    local integer i = 0
    local integer j
    local real a
    local real r
    call IssueImmediateOrder(c, "stop")
    loop
        exitwhen i >= @W_WAVES@
        set j = 0
        loop
            exitwhen j >= 7
            set a = GetRandomReal(0.0, 6.2832)
            set r = GetRandomReal(0.0, @W_R@ * 0.85)
            call DestroyEffect(AddSpecialEffect("@SHARD@", x + r * Cos(a), y + r * Sin(a)))
            set j = j + 1
        endloop
        call GroupEnumUnitsInRange(g, x, y, @W_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                if IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                    call UnitDamageTarget(c, u, dmg * 0.5, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                elseif not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                    call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                    set s = WM_Dummy(p, GetUnitX(u), GetUnitY(u), 'A1WA', 1, 2.0)
                    call IssueTargetOrder(s, "slow", u)
                endif
            endif
        endloop
        call TriggerSleepAction(1.0)
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set s = null
endfunction

// E: she coats herself, then the nearest uncoated ally (heroes first), every @E_EVERY@ s
function WM_ArmorEach takes nothing returns nothing
    local unit c = GetEnumUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A1W3')
    local group g
    local unit u
    local unit best = null
    local real bd = 999999.0
    local real dd
    local boolean bh = false
    local boolean h
    local unit d
    if lv <= 0 or GetWidgetLife(c) <= 0.405 or IsUnitHidden(c) then
        set c = null
        return
    endif
    if GetUnitAbilityLevel(c, 'BUfa') == 0 then
        set best = c
    else
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 800.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and GetUnitAbilityLevel(u, 'BUfa') == 0 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u) then
                set h = IsUnitType(u, UNIT_TYPE_HERO)
                set dd = (GetUnitX(u) - GetUnitX(c)) * (GetUnitX(u) - GetUnitX(c)) + (GetUnitY(u) - GetUnitY(c)) * (GetUnitY(u) - GetUnitY(c))
                if (h and not bh) or (h == bh and dd < bd) then
                    set best = u
                    set bd = dd
                    set bh = h
                endif
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    if best != null then
        set d = WM_Dummy(p, GetUnitX(best), GetUnitY(best), 'A1W6', lv, 2.0)
        call IssueTargetOrder(d, "frostarmor", best)
    endif
    set c = null
    set best = null
    set d = null
endfunction

function WM_Armor takes nothing returns nothing
    call ForGroup(WM_G, function WM_ArmorEach)
endfunction

function WM_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A1W4' then
        call WM_Field()
    elseif id == 'A1W2' then
        call WM_Storm()
    endif
endfunction

function WM_OnLearn takes nothing returns nothing
    if GetUnitTypeId(GetTriggerUnit()) == '@HERO@' then
        call GroupAddUnit(WM_G, GetTriggerUnit())
    endif
endfunction

function WM_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set WM_G = CreateGroup()
    set WM_RootG = CreateGroup()
    set WM_HT = InitHashtable()
    call TimerStart(CreateTimer(), 0.1, true, function WM_RootTick)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function WM_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function WM_OnLearn)
    call TimerStart(CreateTimer(), @E_EVERY@, true, function WM_Armor)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''


def jass():
    rep = {'@DUMMY@': DUMMY, '@HERO@': HERO, '@R_STEP@': '%.2f' % R_STEP, '@R_RANGE@': '%.1f' % R_RANGE,
           '@R_N@': str(R_N), '@R_K@': '%.4f' % (2.0 / R_N), '@R_AREA@': '%.1f' % R_AREA, '@W_WAVES@': str(W_WAVES),
           '@W_R@': '%.1f' % W_R, '@E_EVERY@': '%.1f' % E_EVERY, '@R_ROOT@': '%.2f' % R_ROOT, '@W_SLOW@': '%d' % W_SLOW,
           '@TROPHY@': sindragosa.TROPHY, '@R_ROOT2@': '%.2f' % sindragosa.R_ROOT2,
           '@ROOT_FX@': BS.join(('Abilities', 'Spells', 'Orc', 'Ensnare', 'ensnareTarget.mdl')),
           '@SHARD@': BS.join(('Abilities', 'Spells', 'Human', 'Blizzard', 'BlizzardTarget.mdl')),
           '@SNOW@': BS.join(('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl'))}
    s = JASS
    for k, v in rep.items():
        s = s.replace(k, v)
    assert '@' not in s
    return s


def inject(script, h11):
    assert script.count('    call InitBlizzard()\n') == 1 and script.count('\nendglobals\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + sindragosa.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + sindragosa.jass(AURA_R) + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call WM_Init()\n    call SG_Init()\n', 1)
