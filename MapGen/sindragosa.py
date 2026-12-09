"""The Winter Mage's level-10 trial (hero upgrade batch 6a, 2026-12-09): Sindragosa of Icecrown.
heroes11.py keeps the Winter Mage's kit; this module only adds the trial, the won form and the trophy, and is wired in
by heroes11 (w3a / units / GLOBALS / jass, SG_Init after WM_Init).

A duel: only the Winter Mage can hurt Sindragosa (a computer player: any of its units; her own dummies too - her
Freezing Field novas are cast by them).  After a WARN s warning Sindragosa (n1G1, the Frost Wyrm model) lands next to
her:
  Frost Breath   every BREATH_EVERY s (if the mage is within BREATH_R): BREATH_DELAY s wind-up, then a cone of
                 BREATH_HALF x 2 degrees: BREATH_DMG and a slow
  Ice Tomb       from TOMB_AT of her life, every TOMB_EVERY s: the mage is sealed in ice for TOMB_T s (paused, nothing
                 can hurt her); killing the tomb (n1G2, TOMB_HP) frees her early
  the skies      at AIR_AT, once: Sindragosa rises (untouchable) for AIR_T s and drops a frost bomb on the mage every
                 BOMB_EVERY s (BOMB_DELAY s warning, BOMB_DMG within BOMB_R, slow)
  Blistering Cold from COLD_AT, every COLD_EVERY s: she stops, COLD_DELAY s warning, COLD_DMG within COLD_R of her
If the mage dies or runs more than FAR_R from Sindragosa for FAR_TIME s, the dragon leaves and comes back REST s later.
Win: the mage takes the frozen heart - Archmage of Eternal Winter: Eternal Winter grows (A1WB: -AURA2_MOVE move,
-AURA2_ATK attack speed, an enemy that stays FREEZE_AFTER s in it is frozen FREEZE_T s, heroes FREEZE_HT) and the
Frozen Heart of Sindragosa (I1G1, as strong as the Font of Power): +TR_INT intelligence, +TR_HP life, +TR_ARM armor,
+TR_MANA mana a second, her spells deal TR_SPELL more and Freezing Field roots R_ROOT2 s.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, DUMMY = 'H0WM', 'h1W0'                  # heroes11.HERO / DUMMY (asserted there)
AURA1, SLOW = 'A1W7', 'A1WA'                  # heroes11: Eternal Winter, Winter Storm's slow
AURA2, FREEZE = 'A1WB', 'A1WC'                # A1WB is written by heroes11 (its numbers), A1WC here
TR_INT_A, TR_HP_A, TR_ARM_A = 'A1WD', 'A1WE', 'A1WF'
BOSS, TOMB, TROPHY = 'n1G1', 'n1G2', 'I1G1'

WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_MS, BOSS_SCALE = 10000, 3, (90, 110), 2.0, 270, 1.5
BREATH_EVERY, BREATH_OFFSET, BREATH_DELAY, BREATH_DMG, BREATH_R, BREATH_HALF = 8, 3, 1.0, 250.0, 700.0, 30.0
TOMB_AT, TOMB_EVERY, TOMB_T, TOMB_HP = 0.75, 15, 2.0, 400
AIR_AT, AIR_T, AIR_Z, BOMB_EVERY, BOMB_DELAY, BOMB_DMG, BOMB_R = 0.50, 15.0, 450.0, 2, 1.5, 300.0, 250.0
COLD_AT, COLD_EVERY, COLD_DELAY, COLD_DMG, COLD_R = 0.25, 20, 3.0, 600.0, 600.0
AURA2_MOVE, AURA2_ATK, FREEZE_AFTER, FREEZE_T, FREEZE_HT = 0.45, 0.30, 3.0, 1.0, 0.5
TR_INT, TR_HP, TR_ARM, TR_MANA, TR_SPELL, R_ROOT2 = 50, 1500, 15, 4.0, 0.25, 2.5
WON_NAME, WON_PROPER = 'Winter Mage', 'Archmage of Eternal Winter'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'

NEW_ABILITIES = [
    (FREEZE, 'AHtb', 'Eternal Winter (freeze)', 1, {'Htb1': 0.0, 'adur': FREEZE_T, 'ahdu': FREEZE_HT, 'aran': 99999.0,
                                                    'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000,
                                                    'atar': UNIT_TARGET}),
    (TR_INT_A, 'AIa1', 'Frozen Heart (intelligence)', 1, {'Istr': 0, 'Iagi': 0, 'Iint': TR_INT}),
    (TR_HP_A, 'AIlf', 'Frozen Heart (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Frozen Heart (armor)', 1, {'Idef': TR_ARM}),
]


def aura2_tip(aura_r, mana_regen):
    return ('Endless winter follows the Archmage: enemies within %d of her move %d%% slower and attack %d%% slower, '
            'and one that stays in it for %d seconds is frozen solid for %d second (heroes %.1f). Her mana '
            'regenerates %d%% faster.' % (aura_r, AURA2_MOVE * 100, AURA2_ATK * 100, FREEZE_AFTER, FREEZE_T,
                                          FREEZE_HT, mana_regen * 100))


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Sindragosa'), ('utip', 3, 'Sindragosa'),
        ('ides', 3, 'Queen of the frost wyrms of Icecrown. She comes for the Winter Mage at level 10.'),
        ('uico', 3, P + 'BTNFrostWyrm.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'undead'),
        ('umdl', 3, B1.join(('units', 'undead', 'FrostWyrm', 'FrostWyrm.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.5), ('usnd', 3, 'FrostWyrm'), ('uclr', 0, 205), ('uclg', 0, 232), ('uclb', 0, 255),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 250), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, BOSS_MS), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    tomb = [
        ('unam', 3, 'Ice Tomb'), ('utip', 3, 'Ice Tomb'), ('ides', 3, 'Sindragosa froze the Winter Mage. Break it!'),
        ('uico', 3, P + 'BTNFreezingBreath.blp'), ('uabi', 3, ''), ('upgr', 3, ''),
        ('umdl', 3, B1.join(('Abilities', 'Spells', 'Undead', 'FreezingBreath', 'FreezingBreathTargetArt.mdl'))),
        ('usca', 1, 1.6), ('ushu', 3, ''), ('usnd', 3, ''), ('uhpm', 0, TOMB_HP), ('uhpr', 2, 0.0), ('udef', 0, 0),
        ('uaen', 0, 0), ('umvs', 0, 0), ('ucol', 2, 0.0), ('ufoo', 0, 0), ('ulev', 0, 1),
        ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]
    return [('nbal', BOSS, boss), ('hfoo', TOMB, tomb)]


def w3t_entries():
    lines = ['+%d intelligence' % TR_INT, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
             'Carried by the Winter Mage: +%d mana a second, her spells deal %d%% more, and Freezing Field roots '
             'for %.1f seconds' % (TR_MANA, TR_SPELL * 100, R_ROOT2)]
    body = '|n'.join(lines)
    name = 'Frozen Heart of Sindragosa'
    return [('ofro', TROPHY, [
        ('unam', 3, '|cff9fd8ff%s|r' % name), ('utip', 3, '|cff9fd8ff%s|r' % name),
        ('utub', 3, body + '|n|cff9fd8ffThe heart of the frost queen of Icecrown. It never thaws.|r'), ('ides', 3, body),
        ('iabi', 3, ','.join((TR_INT_A, TR_HP_A, TR_ARM_A))),
        ('iico', 3, P + 'BTNOrbOfFrost.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': 'Another mage who thinks the cold obeys her. I am the cold. Come, little one, and learn the difference.',
    'come': 'The queen of Icecrown answers your arrogance. Kneel in the snow!',
    'return': 'You crawled back to the cold? Then let it finish what it began.',
    'tomb': 'Be still. Ice keeps everything... forever.',
    'air': 'Your storms are nothing. Feel the frost of the skies!',
    'land': 'Enough games. Face me on the ground!',
    'cold': 'Run, little mage. Nothing near me survives the blistering cold!',
    'withdraw': 'Hide, then. Winter always finds its way back.',
    'fall': 'The cold... betrays me... Take it, then. Take all of it...',
    'ascend': 'Her frozen heart beats in mine now. Every winter answers to me.',
}

GLOBALS = '''    // ---- the Winter Mage's trial: Sindragosa (sindragosa.py)
    hashtable SG_HT = null
    group SG_G = null
    group SG_Chill = null
    trigger SG_TrgBoss = null
    real SG_Clock = 0.0
    integer SG_Ticks = 0
    unit array SG_ByP
    integer SG_N = 0
    unit array SG_PC
    real array SG_PX
    real array SG_PY
    real array SG_PT
    real array SG_PR
    real array SG_PD
    effect array SG_PF
    player SG_TestP = null
    integer SG_TestMode = 0
'''

JASS = r'''//===========================================================================
//  The Winter Mage's trial: Sindragosa (sindragosa.py)
//  hero keys (SG_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Archmage, 6 pending ceremony),
//    1 state clock, 2 Sindragosa, 3 far clock, 4 fight ticks, 5 lines said (bits), 8 Ice Tomb, 9 tomb ends at,
//    12 the Archmage's effect
//  Sindragosa keys: 50 the mage, 51 phases (bits: 1 tombs, 2 skies, 4 cold), 52 skies end at, 54 first cold second,
//    56 cold lands at, 57 breath angle, 58 breath lands at, 59 first tomb second
//  chilled enemies (SG_Chill): 70 seconds in Eternal Winter, 71 last seen at
//===========================================================================
function SG_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function SG_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function SG_Fx takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call DestroyEffect(e)
    set e = null
endfunction

function SG_Float takes unit u, string s, integer r, integer g, integer b returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.020)
    call SetTextTagPosUnit(t, u, 60.0)
    call SetTextTagColor(t, r, g, b, 255)
    call SetTextTagVelocity(t, 0.0, 0.012)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 4.0)
    call SetTextTagFadepoint(t, 3.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

function SG_SayW takes string s returns nothing
    call Msg("|cff9fd8ffSindragosa:|r \"" + s + "\"")
endfunction

function SG_SayB takes unit u, string s returns nothing
    call SG_SayW(s)
    call SG_Float(u, s, 159, 216, 255)
endfunction

function SG_SayH takes unit u, string s returns nothing
    call Msg("|cffc8e8ff" + GetHeroProperName(u) + ":|r \"" + s + "\"")
    call SG_Float(u, s, 200, 232, 255)
endfunction

// a dummy owned by p casts abil on u
function SG_Cast takes player p, unit u, integer abil, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

// d to every foe of c within r of (x, y), slowed
function SG_Area takes unit c, real x, real y, real r, real d returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if SG_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if GetWidgetLife(u) > 0.405 then
                call SG_Cast(GetOwningPlayer(c), u, '@SLOW@', "slow")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// something lands at (x, y) in t s: d within r (d = 0: only a marker that goes away)
function SG_Add takes unit c, real x, real y, real t, real r, real d, effect f returns nothing
    if SG_N >= 60 then
        call DestroyEffect(f)
        return
    endif
    set SG_PC[SG_N] = c
    set SG_PX[SG_N] = x
    set SG_PY[SG_N] = y
    set SG_PT[SG_N] = t
    set SG_PR[SG_N] = r
    set SG_PD[SG_N] = d
    set SG_PF[SG_N] = f
    set SG_N = SG_N + 1
endfunction

function SG_Marker takes real x, real y, real r returns effect
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, r / 100.0)
    call BlzSetSpecialEffectColor(f, 140, 200, 255)
    return f
endfunction

// 0.05 s: the clock, what is falling
function SG_Fast takes nothing returns nothing
    local integer i = 0
    set SG_Clock = SG_Clock + 0.05
    loop
        exitwhen i >= SG_N
        set SG_PT[i] = SG_PT[i] - 0.05
        if SG_PT[i] <= 0.0 then
            call DestroyEffect(SG_PF[i])
            if SG_PD[i] > 0.0 and GetUnitTypeId(SG_PC[i]) != 0 and GetWidgetLife(SG_PC[i]) > 0.405 then
                call SG_Fx("@NOVA@", SG_PX[i], SG_PY[i], SG_PR[i] / 200.0)
                call SG_Fx("@SHARD@", SG_PX[i], SG_PY[i], 1.3)
                call SG_Area(SG_PC[i], SG_PX[i], SG_PY[i], SG_PR[i], SG_PD[i])
            endif
            set SG_N = SG_N - 1
            set SG_PC[i] = SG_PC[SG_N]
            set SG_PX[i] = SG_PX[SG_N]
            set SG_PY[i] = SG_PY[SG_N]
            set SG_PT[i] = SG_PT[SG_N]
            set SG_PR[i] = SG_PR[SG_N]
            set SG_PD[i] = SG_PD[SG_N]
            set SG_PF[i] = SG_PF[SG_N]
            set SG_PC[SG_N] = null
            set SG_PF[SG_N] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- damage
function SG_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // Sindragosa: only the Winter Mage (her dummies; a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(SG_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (GetOwningPlayer(s) == GetOwningPlayer(h) and (GetUnitTypeId(s) == '@DUMMY@' or SG_IsAI(h)))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
    endif
    // the Frozen Heart: her spells deal more
    if (GetUnitTypeId(s) == '@HERO@' or GetUnitTypeId(s) == '@DUMMY@') and BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
        set h = SG_ByP[GetPlayerId(GetOwningPlayer(s))]
        if h != null and UnitHasItemOfTypeBJ(h, '@TROPHY@') then
            call BlzSetEventDamage(GetEventDamage() * (1.0 + @TR_SPELL@))
        endif
    endif
    set s = null
    set v = null
    set h = null
endfunction

//---------------------------------------------------------------- Sindragosa's attacks
function SG_BreathGo takes unit e, unit h returns nothing
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    local integer i = 1
    call SetUnitFacing(e, a * bj_RADTODEG)
    call SaveReal(SG_HT, GetHandleId(e), 57, a)
    call SaveReal(SG_HT, GetHandleId(e), 58, SG_Clock + @BREATH_DELAY@)
    call BlzPauseUnitEx(e, true)
    loop
        exitwhen i > 3
        call SG_Add(null, GetUnitX(e) + 200.0 * i * Cos(a), GetUnitY(e) + 200.0 * i * Sin(a), @BREATH_DELAY@, 0.0, 0.0, SG_Marker(GetUnitX(e) + 200.0 * i * Cos(a), GetUnitY(e) + 200.0 * i * Sin(a), 70.0 * i))
        set i = i + 1
    endloop
endfunction

function SG_Breath takes unit e returns nothing
    local real a = LoadReal(SG_HT, GetHandleId(e), 57)
    local real bx = GetUnitX(e)
    local real by = GetUnitY(e)
    local group g = CreateGroup()
    local unit u
    local real d
    local integer i = 1
    call RemoveSavedReal(SG_HT, GetHandleId(e), 58)
    call BlzPauseUnitEx(e, false)
    call SetUnitAnimation(e, "attack")
    loop
        exitwhen i > 6
        call SG_Fx("@BREATHFX@", bx + 110.0 * i * Cos(a), by + 110.0 * i * Sin(a), 1.0 + 0.25 * i)
        set i = i + 1
    endloop
    call GroupEnumUnitsInRange(g, bx, by, @BREATH_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if SG_Foe(u, GetOwningPlayer(e)) then
            set d = Atan2(GetUnitY(u) - by, GetUnitX(u) - bx) - a
            loop
                exitwhen d <= 3.14159
                set d = d - 6.28318
            endloop
            loop
                exitwhen d >= -3.14159
                set d = d + 6.28318
            endloop
            if RAbsBJ(d) <= @BREATH_HALF@ or IsUnitInRange(u, e, 150.0) then
                call UnitDamageTarget(e, u, @BREATH_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                if GetWidgetLife(u) > 0.405 then
                    call SG_Cast(GetOwningPlayer(e), u, '@SLOW@', "slow")
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function SG_Tomb takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local unit t
    if LoadUnitHandle(SG_HT, k, 8) != null then
        return
    endif
    set t = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@TOMB@', GetUnitX(h), GetUnitY(h), 270.0)
    call SetUnitPathing(t, false)
    call SetUnitX(t, GetUnitX(h))
    call SetUnitY(t, GetUnitY(h))
    call SaveUnitHandle(SG_HT, k, 8, t)
    call SaveReal(SG_HT, k, 9, SG_Clock + @TOMB_T@)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call SG_Fx("@NOVA@", GetUnitX(h), GetUnitY(h), 1.2)
    if BlzBitAnd(LoadInteger(SG_HT, k, 5), 1) == 0 then
        call SaveInteger(SG_HT, k, 5, LoadInteger(SG_HT, k, 5) + 1)
        call SG_SayB(e, "@L_TOMB@")
    endif
    set t = null
endfunction

function SG_Free takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit t = LoadUnitHandle(SG_HT, k, 8)
    if t != null then
        if GetUnitTypeId(t) != 0 then
            call SG_Fx("@NOVA@", GetUnitX(t), GetUnitY(t), 1.0)
            call RemoveUnit(t)
        endif
        call RemoveSavedHandle(SG_HT, k, 8)
        call RemoveSavedReal(SG_HT, k, 9)
        call BlzPauseUnitEx(h, false)
        call SetUnitInvulnerable(h, false)
    endif
    set t = null
endfunction

function SG_Air takes unit e returns nothing
    local integer ke = GetHandleId(e)
    call SaveReal(SG_HT, ke, 52, SG_Clock + @AIR_T@)
    call SetUnitInvulnerable(e, true)
    call BlzPauseUnitEx(e, true)
    call UnitAddAbility(e, 'Amrf')
    call UnitRemoveAbility(e, 'Amrf')
    call SetUnitFlyHeight(e, @AIR_Z@, 300.0)
    call SG_Fx("@SHARD@", GetUnitX(e), GetUnitY(e), 2.0)
    call SG_SayB(e, "@L_AIR@")
endfunction

function SG_Ground takes unit e returns nothing
    call SaveReal(SG_HT, GetHandleId(e), 52, 0.0)
    call SetUnitFlyHeight(e, 0.0, 450.0)
    call SetUnitInvulnerable(e, false)
    call BlzPauseUnitEx(e, false)
    call SG_SayB(e, "@L_LAND@")
endfunction

function SG_Cold takes unit e returns nothing
    call SG_Add(e, GetUnitX(e), GetUnitY(e), @COLD_DELAY@, @COLD_R@, @COLD_DMG@, SG_Marker(GetUnitX(e), GetUnitY(e), @COLD_R@))
    call SaveReal(SG_HT, GetHandleId(e), 56, SG_Clock + @COLD_DELAY@)
    call BlzPauseUnitEx(e, true)
    call SG_SayB(e, "@L_COLD@")
endfunction

//---------------------------------------------------------------- the trial
function SG_Spot takes unit h, real d returns location
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + d * Cos(a)
    local real y = GetUnitY(h) + d * Sin(a)
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h) - d * Cos(a)
        set y = GetUnitY(h) - d * Sin(a)
        if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            set x = GetUnitX(h)
            set y = GetUnitY(h)
        endif
    endif
    return Location(x, y)
endfunction

function SG_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = SG_Spot(h, 500.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveInteger(SG_HT, k, 0, 2)
    call SaveReal(SG_HT, k, 3, 0.0)
    call SaveInteger(SG_HT, k, 4, 0)
    call SaveInteger(SG_HT, k, 5, 0)
    call SaveUnitHandle(SG_HT, k, 2, e)
    call SaveUnitHandle(SG_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(SG_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SG_Fx("@SHARD@", GetLocationX(l), GetLocationY(l), 2.2)
    call SG_Fx("@NOVA@", GetLocationX(l), GetLocationY(l), 2.5)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cff9fd8ffSindragosa|r descends on " + GetPlayerName(GetOwningPlayer(h)) + "'s Winter Mage. Only the Winter Mage can wound her.")
    if again then
        call SG_SayB(e, "@L_RETURN@")
    else
        call SG_SayB(e, "@L_COME@")
    endif
    call IssueTargetOrder(e, "attack", h)
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function SG_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(SG_HT, k, 2)
    call SG_Free(h)
    call SG_SayW("@L_WITHDRAW@")
    if e != null and GetUnitTypeId(e) != 0 then
        call SG_Fx("@SHARD@", GetUnitX(e), GetUnitY(e), 2.0)
        call FlushChildHashtable(SG_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(SG_HT, k, 2)
    call SaveInteger(SG_HT, k, 0, 3)
    call SaveReal(SG_HT, k, 1, @REST@)
    call Msg("|cff9fd8ffSindragosa leaves|r (" + why + "). She comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Winter Mage in @REST_I@ seconds.")
    set e = null
endfunction

function SG_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(SG_HT, k, 0, 4)
    call SaveReal(SG_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call SG_Fx("@NOVA@", GetUnitX(h), GetUnitY(h), 2.5)
    call SG_Fx("@SHARD@", GetUnitX(h), GetUnitY(h), 2.0)
    call DestroyEffect(AddSpecialEffectTarget("@ICEFX@", h, "origin"))
endfunction

function SG_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(SG_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call UnitRemoveAbility(h, '@AURA1@')
    call UnitAddAbility(h, '@AURA2@')
    call UnitMakeAbilityPermanent(h, true, '@AURA2@')
    call BlzSetUnitName(h, "@WON_NAME@")
    call BlzSetHeroProperName(h, "@WON_PROPER@")
    call SetUnitVertexColor(h, 205, 232, 255, 255)
    if LoadEffectHandle(SG_HT, k, 12) == null then
        call SaveEffectHandle(SG_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "origin"))
    endif
    call SG_Fx("@NOVA@", GetUnitX(h), GetUnitY(h), 3.0)
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call SG_SayH(h, "@L_ASCEND@")
    call Msg("|cff9fd8ffSindragosa has fallen!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Winter Mage is the |cff9fd8ffArchmage of Eternal Winter|r: her winter freezes enemies solid, and she holds the Frozen Heart of Sindragosa.")
    set it = null
endfunction

function SG_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(SG_HT, GetHandleId(e), 50)
    call SG_SayW("@L_FALL@")
    call SG_Fx("@NOVA@", GetUnitX(e), GetUnitY(e), 3.0)
    call FlushChildHashtable(SG_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 and LoadInteger(SG_HT, GetHandleId(h), 0) == 2 then
        call SG_Free(h)
        call RemoveSavedHandle(SG_HT, GetHandleId(h), 2)
        if GetWidgetLife(h) > 0.405 then
            call SG_Ceremony(h)
        else
            call SaveInteger(SG_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function SG_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(SG_HT, k, 4) + 1
    local unit e = LoadUnitHandle(SG_HT, k, 2)
    local integer ke
    local integer s
    local integer ph
    local real life
    call SaveInteger(SG_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        set e = null
        return
    endif
    set ke = GetHandleId(e)
    if LoadReal(SG_HT, ke, 58) > 0.0 and SG_Clock >= LoadReal(SG_HT, ke, 58) then
        call SG_Breath(e)
    endif
    if LoadReal(SG_HT, ke, 56) > 0.0 and SG_Clock >= LoadReal(SG_HT, ke, 56) then
        call SaveReal(SG_HT, ke, 56, 0.0)
        call BlzPauseUnitEx(e, false)
    endif
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(SG_HT, k, 3, 0.0)
    else
        call SaveReal(SG_HT, k, 3, LoadReal(SG_HT, k, 3) + 0.25)
        if LoadReal(SG_HT, k, 3) >= @FAR_TIME@ then
            call SG_Withdraw(h, "the Winter Mage fled")
            set e = null
            return
        endif
    endif
    if ModuloInteger(t, 4) != 0 then
        set e = null
        return
    endif
    set s = t / 4
    set life = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    set ph = LoadInteger(SG_HT, ke, 51)
    // the skies: untouchable, frost bombs on the mage
    if LoadReal(SG_HT, ke, 52) > 0.0 then
        if SG_Clock >= LoadReal(SG_HT, ke, 52) then
            call SG_Ground(e)
        elseif ModuloInteger(s, @BOMB_EVERY@) == 0 then
            call SG_Add(e, GetUnitX(h), GetUnitY(h), @BOMB_DELAY@, @BOMB_R@, @BOMB_DMG@, SG_Marker(GetUnitX(h), GetUnitY(h), @BOMB_R@))
        endif
        set e = null
        return
    endif
    if BlzBitAnd(ph, 2) == 0 and life <= @AIR_AT@ and LoadReal(SG_HT, ke, 58) <= 0.0 and LoadReal(SG_HT, ke, 56) <= 0.0 then
        call SaveInteger(SG_HT, ke, 51, ph + 2)
        call SG_Air(e)
        set e = null
        return
    endif
    // Ice Tomb
    if BlzBitAnd(ph, 1) == 0 and life <= @TOMB_AT@ then
        set ph = ph + 1
        call SaveInteger(SG_HT, ke, 51, ph)
        call SaveInteger(SG_HT, ke, 59, s)
        call SG_Tomb(h, e)
    elseif BlzBitAnd(ph, 1) != 0 and s > LoadInteger(SG_HT, ke, 59) and ModuloInteger(s - LoadInteger(SG_HT, ke, 59), @TOMB_EVERY@) == 0 then
        call SG_Tomb(h, e)
    endif
    // Blistering Cold
    if BlzBitAnd(ph, 4) == 0 and life <= @COLD_AT@ then
        call SaveInteger(SG_HT, ke, 51, ph + 4)
        call SaveInteger(SG_HT, ke, 54, s)
        call SG_Cold(e)
    elseif BlzBitAnd(ph, 4) != 0 and s > LoadInteger(SG_HT, ke, 54) and ModuloInteger(s - LoadInteger(SG_HT, ke, 54), @COLD_EVERY@) == 0 then
        call SG_Cold(e)
    endif
    // Frost Breath
    if ModuloInteger(s + @BREATH_OFFSET@, @BREATH_EVERY@) == 0 and LoadReal(SG_HT, ke, 58) <= 0.0 and LoadReal(SG_HT, ke, 56) <= 0.0 and IsUnitInRange(h, e, @BREATH_R@) then
        call SG_BreathGo(e, h)
    endif
    if ModuloInteger(s, 2) == 0 and GetUnitCurrentOrder(e) != OrderId("attack") then
        call IssueTargetOrder(e, "attack", h)
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the Archmage: Eternal Winter freezes
function SG_Freeze takes unit h returns nothing
    local group g = CreateGroup()
    local unit u
    local integer ku
    local real tm
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @AURA_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if SG_Foe(u, GetOwningPlayer(h)) and IsUnitVisible(u, GetOwningPlayer(h)) then
            set ku = GetHandleId(u)
            set tm = LoadReal(SG_HT, ku, 70) + 0.5
            if tm >= @FREEZE_AFTER@ then
                set tm = 0.0
                call DestroyEffect(AddSpecialEffectTarget("@NOVA@", u, "origin"))
                call SG_Cast(GetOwningPlayer(h), u, '@FREEZE@', "thunderbolt")
            endif
            call SaveReal(SG_HT, ku, 70, tm)
            call SaveReal(SG_HT, ku, 71, SG_Clock)
            call GroupAddUnit(SG_Chill, u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function SG_ChillEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or SG_Clock - LoadReal(SG_HT, GetHandleId(u), 71) > 0.8 then
        call RemoveSavedReal(SG_HT, GetHandleId(u), 70)
        call RemoveSavedReal(SG_HT, GetHandleId(u), 71)
        call GroupRemoveUnit(SG_Chill, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Winter Mage
function SG_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(SG_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local unit tb = LoadUnitHandle(SG_HT, k, 8)
    local real t
    if tb != null and (SG_Clock >= LoadReal(SG_HT, k, 9) or GetWidgetLife(tb) <= 0.405 or not alive) then
        call SG_Free(h)
    endif
    // the Frozen Heart: +@TR_MANA_I@ mana a second
    if alive and UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        call SetUnitState(h, UNIT_STATE_MANA, GetUnitState(h, UNIT_STATE_MANA) + @TR_MANA_TICK@)
    endif
    if st == 1 or st == 3 then
        set t = LoadReal(SG_HT, k, 1) - 0.25
        call SaveReal(SG_HT, k, 1, t)
        if t <= 0.0 and alive then
            call SG_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call SG_Withdraw(h, "the Winter Mage fell")
        else
            call SG_Fight(h)
        endif
    elseif st == 4 then
        set t = LoadReal(SG_HT, k, 1) - 0.25
        call SaveReal(SG_HT, k, 1, t)
        if t <= 0.0 then
            call SG_Ascend(h)
        endif
    elseif st == 5 then
        if alive and ModuloInteger(SG_Ticks, 2) == 0 and not IsUnitHidden(h) then
            call SG_Freeze(h)
        endif
    elseif st == 6 and alive then
        call SG_Ceremony(h)
    endif
    set h = null
    set tb = null
endfunction

function SG_Tick takes nothing returns nothing
    set SG_Ticks = SG_Ticks + 1
    call ForGroup(SG_G, function SG_HeroEach)
    if ModuloInteger(SG_Ticks, 2) == 0 then
        call ForGroup(SG_Chill, function SG_ChillEach)
    endif
endfunction

function SG_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(SG_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(SG_HT, GetHandleId(h), 0, 1)
        call SaveReal(SG_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff9fd8ffSindragosa:|r \"@L_WARN@\"|n|cff9fd8ffIn @WARN_I@ seconds Sindragosa comes for the Winter Mage. Only the Winter Mage can wound her.|r")
    endif
    set h = null
endfunction

function SG_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, SG_G) then
        call GroupAddUnit(SG_G, u)
        set SG_ByP[GetPlayerId(GetOwningPlayer(u))] = u
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set SG_TestP first
function SG_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(SG_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == SG_TestP and GetWidgetLife(h) > 0.405 then
        if SG_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call SG_Start(h, false)
        elseif SG_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call SG_Withdraw(h, "test")
            endif
            call SG_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function SG_TestTrial takes nothing returns nothing
    set SG_TestMode = 1
    call ForGroup(SG_G, function SG_TestEach)
endfunction

function SG_TestAscend takes nothing returns nothing
    set SG_TestMode = 2
    call ForGroup(SG_G, function SG_TestEach)
endfunction

function SG_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set SG_HT = InitHashtable()
    set SG_G = CreateGroup()
    set SG_Chill = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function SG_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function SG_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function SG_OnLevel)
    set SG_TrgBoss = CreateTrigger()
    call TriggerAddAction(SG_TrgBoss, function SG_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function SG_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function SG_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def jass(aura_r):
    import azshara
    rep = {
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@BOSS@': BOSS, '@TOMB@': TOMB, '@TROPHY@': TROPHY,
        '@AURA1@': AURA1, '@AURA2@': AURA2, '@SLOW@': SLOW, '@FREEZE@': FREEZE,
        '@WON_NAME@': WON_NAME, '@WON_PROPER@': WON_PROPER,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@BREATH_EVERY@': str(BREATH_EVERY), '@BREATH_OFFSET@': str(BREATH_OFFSET),
        '@BREATH_DELAY@': '%.2f' % BREATH_DELAY, '@BREATH_DMG@': '%.1f' % BREATH_DMG, '@BREATH_R@': '%.1f' % BREATH_R,
        '@BREATH_HALF@': '%.4f' % (BREATH_HALF * 3.14159265 / 180.0),
        '@TOMB_AT@': '%.2f' % TOMB_AT, '@TOMB_EVERY@': str(TOMB_EVERY), '@TOMB_T@': '%.2f' % TOMB_T,
        '@AIR_AT@': '%.2f' % AIR_AT, '@AIR_T@': '%.1f' % AIR_T, '@AIR_Z@': '%.1f' % AIR_Z,
        '@BOMB_EVERY@': str(BOMB_EVERY), '@BOMB_DELAY@': '%.2f' % BOMB_DELAY, '@BOMB_DMG@': '%.1f' % BOMB_DMG,
        '@BOMB_R@': '%.1f' % BOMB_R,
        '@COLD_AT@': '%.2f' % COLD_AT, '@COLD_EVERY@': str(COLD_EVERY), '@COLD_DELAY@': '%.2f' % COLD_DELAY,
        '@COLD_DMG@': '%.1f' % COLD_DMG, '@COLD_R@': '%.1f' % COLD_R,
        '@AURA_R@': '%.1f' % aura_r, '@FREEZE_AFTER@': '%.2f' % FREEZE_AFTER,
        '@TR_SPELL@': '%.2f' % TR_SPELL, '@TR_MANA_TICK@': '%.2f' % (TR_MANA * 0.25), '@TR_MANA_I@': '%d' % TR_MANA,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@NOVA@': _fx('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl'),
        '@SHARD@': _fx('Abilities', 'Spells', 'Human', 'Blizzard', 'BlizzardTarget.mdl'),
        '@BREATHFX@': _fx('Abilities', 'Spells', 'Other', 'BreathOfFrost', 'BreathOfFrostTarget.mdl'),
        '@ICEFX@': _fx('Abilities', 'Spells', 'Undead', 'FreezingBreath', 'FreezingBreathTargetArt.mdl'),
        '@WONFX@': _fx('Abilities', 'Spells', 'Human', 'Brilliance', 'Brilliance.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
