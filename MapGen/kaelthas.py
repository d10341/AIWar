"""Denathrius's level-10 trial (hero upgrade batch 6c, 2026-12-09): the Shade of Kael'thas in Castle Nathria.
heroes6.py wires it in (w3a / units / GLOBALS / jass, KT_Init after NR_Init).  Denathrius's kit is the AIW layer's
Count of Death (_aiw_src/dn_code.j); it reads what this module leaves behind:
  KT_Won[player] = true      Lord of Revendreth: Legion of the Dead loses W_DECAY2 per further undead instead of 10%
                             (the limit doubles), and Reap can be cast twice per cooldown (KT_HT key 20 on him)
  the trophy (I1U1) carried  every skeleton he raises burns: BURN_DMG per second to enemies within BURN_R
(_aiw_src/dn_data.py has the same numbers: KT_DECAY2, KT_TROPHY, KT_BURN_DMG, KT_BURN_R.)

An army trial: Denathrius and every unit of his owner can hurt the shade (n1T1, the Kael model in fire red; BOSS_HP)
and his phoenix egg.  After a WARN s warning he comes:
  Flame Strike   every FS_EVERY s (FS_EVERY2 after the egg): a mark under Denathrius and one under one of his soldiers,
                 FS_DMG within FS_R after FS_DELAY s
  Al'ar          every PHX_EVERY s: a phoenix (n1T2) for PHX_LIFE s
  Rebels         from REB_AT of his life, every REB_EVERY s: REB_N venthyr rebels (n1T3) for REB_LIFE s
  Ashes          at EGG_AT, once: he burns to ashes (untouchable) and a phoenix egg (n1T4, EGG_HP) lies there.  Break
                 it within EGG_T s and he reforms dazed for EGG_DAZE s; if it hatches he is reborn with EGG_HEAL of his
                 life and a nova of EGG_NOVA within EGG_NOVA_R
If Denathrius dies or runs more than FAR_R from him for FAR_TIME s, he leaves and comes back REST s later.
Win: Sire Denathrius, Lord of Revendreth, and the Ember of the Sun King (I1U1): +TR_STR strength, +TR_HP life, +TR_ARM
armor.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO = 'H0DN'                                 # heroes6.DENATHRIUS (asserted there)
TR_STR_A, TR_HP_A, TR_ARM_A = 'A0NF', 'A0NG', 'A0NH'
BOSS, PHX, REBEL, EGG, TROPHY = 'n1T1', 'n1T2', 'n1T3', 'n1T4', 'I1U1'

WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_MS, BOSS_SCALE = 15000, 5, (115, 145), 2.0, 300, 1.5
TINT = (255, 110, 70)
FS_EVERY, FS_EVERY2, FS_OFFSET, FS_DELAY, FS_R, FS_DMG, FS_ARMY_R = 9, 5, 3, 1.5, 250.0, 300.0, 900.0
PHX_EVERY, PHX_OFFSET, PHX_LIFE, PHX_HP, PHX_DMG = 25, 12, 45.0, 1200, (40, 50)
REB_AT, REB_EVERY, REB_N, REB_LIFE, REB_HP, REB_DMG = 0.50, 20, 4, 60.0, 800, (30, 40)
EGG_AT, EGG_T, EGG_HP, EGG_HEAL, EGG_NOVA, EGG_NOVA_R, EGG_DAZE = 0.25, 15.0, 2500, 0.20, 400.0, 600.0, 4.0
W_DECAY2, BURN_DMG, BURN_R = 0.05, 20, 200.0      # the AIW kit: _aiw_src/dn_data.KT_DECAY2 / KT_BURN_DMG / KT_BURN_R
TR_STR, TR_HP, TR_ARM = 50, 1500, 15
WON_NAME = 'Lord of Revendreth'

NEW_ABILITIES = [
    (TR_STR_A, 'AIa1', 'Ember of the Sun King (strength)', 1, {'Istr': TR_STR, 'Iagi': 0, 'Iint': 0}),
    (TR_HP_A, 'AIlf', 'Ember of the Sun King (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Ember of the Sun King (armor)', 1, {'Idef': TR_ARM}),
]


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, "Shade of Kael'thas"), ('utip', 3, "Shade of Kael'thas"),
        ('ides', 3, "The shade of Kael'thas Sunstrider, freed from the crypts of Castle Nathria. He comes for "
                    'Denathrius at level 10.'),
        ('uico', 3, P + 'BTNHeroBloodElfPrince.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'human'),
        ('umdl', 3, B1.join(('units', 'human', 'Kael', 'Kael.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.0), ('usnd', 3, 'Kael'), ('uclr', 0, TINT[0]), ('uclg', 0, TINT[1]), ('uclb', 0, TINT[2]),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'missile'), ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'PhoenixMissile', 'Phoenix_Missile.mdl'))),
        ('ua1z', 0, 900), ('ua1r', 0, 600), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, BOSS_MS), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    lo, hi = PHX_DMG
    phx = [
        ('unam', 3, "Al'ar"), ('utip', 3, "Al'ar"), ('ides', 3, "The phoenix of Kael'thas."),
        ('uabi', 3, ''), ('upgr', 3, ''), ('ufoo', 0, 0), ('uhpm', 0, PHX_HP), ('udef', 0, 2),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ulev', 0, 6)]
    lo, hi = REB_DMG
    rebel = [
        ('unam', 3, 'Venthyr Rebel'), ('utip', 3, 'Venthyr Rebel'),
        ('ides', 3, "A venthyr who turned on the Sire and follows the Sun King's shade."),
        ('uabi', 3, ''), ('upgr', 3, ''), ('uclr', 0, 170), ('uclg', 0, 90), ('uclb', 0, 190),
        ('uhpm', 0, REB_HP), ('udef', 0, 3), ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1),
        ('umvs', 0, 290), ('ulev', 0, 4)]
    egg = [
        ('unam', 3, 'Phoenix Egg'), ('utip', 3, 'Phoenix Egg'),
        ('ides', 3, "Kael'thas will be reborn from it. Break it before it hatches."),
        ('uico', 3, P + 'BTNPhoenixEgg.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'human'),
        ('umdl', 3, B1.join(('units', 'human', 'phoenix', 'PhoenixEgg.mdl'))), ('usca', 1, 1.6), ('ussc', 1, 1.5),
        ('usnd', 3, 'Phoenix'), ('uhpm', 0, EGG_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('udef', 0, 3),
        ('uaen', 0, 0), ('umvs', 0, 0), ('ulev', 0, 6), ('ubba', 0, 0), ('ubdi', 0, 0),
        ('ubsi', 0, 0)]
    return [('nbal', BOSS, boss), ('hphx', PHX, phx), ('nbel', REBEL, rebel), ('nbal', EGG, egg)]


def w3t_entries():
    lines = ['+%d strength' % TR_STR, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
             'Carried by Denathrius: every skeleton he raises burns, dealing %d damage per second to enemies within %d'
             % (BURN_DMG, BURN_R)]
    body = '|n'.join(lines)
    name = 'Ember of the Sun King'
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffff9040%s|r' % name), ('utip', 3, '|cffff9040%s|r' % name),
        ('utub', 3, body + "|n|cffff9040The last spark of Kael'thas, kept in the crypts of Castle Nathria.|r"),
        ('ides', 3, body),
        ('iabi', 3, ','.join((TR_STR_A, TR_HP_A, TR_ARM_A))),
        ('iico', 3, P + 'BTNMarkOfFire.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': "Denathrius... you chained my soul in your crypts. The Sun King is coming to burn them open.",
    'come': "I am Kael'thas Sunstrider! Even as a shade, my fire answers to no Sire!",
    'return': 'Did you think a shade could be put out so easily?',
    'flame': 'Feel the fury of the Sunwell!',
    'phoenix': "Rise, Al'ar! Burn his legion to ash!",
    'rebels': 'Rebels of Revendreth, rise against your Sire!',
    'ashes': 'Ashes... are only the beginning!',
    'reborn': 'From the ashes, I rise again!',
    'broken': 'The egg... no... my flame falters...',
    'withdraw': 'I will return, Denathrius. Fire always does.',
    'fall': "Quel'Thalas... forgive me...",
    'ascend': 'Even the Sun King burns out in Castle Nathria. Revendreth is mine, and so is his fire.',
}

GLOBALS = '''    // ---- Denathrius's trial: the Shade of Kael'thas (kaelthas.py); KT_Won / KT_HT are read by the AIW kit (dn_code.j)
    hashtable KT_HT = null
    group KT_G = null
    group KT_Adds = null
    group KT_Pick = null
    trigger KT_TrgBoss = null
    real KT_Clock = 0.0
    integer KT_Ticks = 0
    unit KT_Cur = null
    integer KT_N = 0
    unit array KT_PC
    real array KT_PX
    real array KT_PY
    real array KT_PT
    real array KT_PR
    real array KT_PD
    effect array KT_PF
    boolean array KT_Won
    player KT_TestP = null
    integer KT_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Denathrius's trial: the Shade of Kael'thas (kaelthas.py)
//  hero keys (KT_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Lord of Revendreth, 6 pending
//    ceremony), 1 state clock, 2 the shade, 3 far clock, 4 fight ticks, 5 lines said (bits), 12 the won effect,
//    20 the second Reap is ready (dn_code.j)
//  shade keys: 50 Denathrius, 51 phases (bits: 1 rebels, 2 ashes, 4 reborn), 53 first rebel second, 59 the egg,
//    60 the egg hatches at, 61 dazed until
//  phoenix, rebels, egg: 50 Denathrius.  Burning skeletons (dn_code.j): 30 their fire
//===========================================================================
function KT_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function KT_Fx takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call DestroyEffect(e)
    set e = null
endfunction

function KT_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function KT_SayW takes string s returns nothing
    call Msg("|cffff8040Kael'thas:|r \"" + s + "\"")
endfunction

function KT_SayB takes unit u, string s returns nothing
    call KT_SayW(s)
    call KT_Float(u, s, 255, 128, 64)
endfunction

function KT_SayH takes unit u, string s returns nothing
    call Msg("|cffff6060" + GetHeroProperName(u) + ":|r \"" + s + "\"")
    call KT_Float(u, s, 255, 96, 96)
endfunction

// says a line once per fight (bit of hero key 5)
function KT_Once takes unit h, unit e, integer bit, string s returns nothing
    local integer k = GetHandleId(h)
    if BlzBitAnd(LoadInteger(KT_HT, k, 5), bit) == 0 then
        call SaveInteger(KT_HT, k, 5, LoadInteger(KT_HT, k, 5) + bit)
        call KT_SayB(e, s)
    endif
endfunction

// d to every foe of c within r of (x, y)
function KT_Area takes unit c, real x, real y, real r, real d returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if KT_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// a Flame Strike lands at (x, y) in t s: d within r
function KT_Mark takes unit c, real x, real y, real t, real r, real d returns nothing
    local effect f
    if KT_N >= 60 then
        return
    endif
    set f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, r / 100.0)
    call BlzSetSpecialEffectColor(f, 255, 120, 40)
    set KT_PC[KT_N] = c
    set KT_PX[KT_N] = x
    set KT_PY[KT_N] = y
    set KT_PT[KT_N] = t
    set KT_PR[KT_N] = r
    set KT_PD[KT_N] = d
    set KT_PF[KT_N] = f
    set KT_N = KT_N + 1
    set f = null
endfunction

// 0.05 s: the clock and the Flame Strikes
function KT_Fast takes nothing returns nothing
    local integer i = 0
    set KT_Clock = KT_Clock + 0.05
    loop
        exitwhen i >= KT_N
        set KT_PT[i] = KT_PT[i] - 0.05
        if KT_PT[i] <= 0.0 then
            call DestroyEffect(KT_PF[i])
            if GetUnitTypeId(KT_PC[i]) != 0 and GetWidgetLife(KT_PC[i]) > 0.405 then
                call KT_Fx("@FSFX@", KT_PX[i], KT_PY[i], KT_PR[i] / 200.0)
                call KT_Area(KT_PC[i], KT_PX[i], KT_PY[i], KT_PR[i], KT_PD[i])
            endif
            set KT_N = KT_N - 1
            set KT_PC[i] = KT_PC[KT_N]
            set KT_PX[i] = KT_PX[KT_N]
            set KT_PY[i] = KT_PY[KT_N]
            set KT_PT[i] = KT_PT[KT_N]
            set KT_PR[i] = KT_PR[KT_N]
            set KT_PD[i] = KT_PD[KT_N]
            set KT_PF[i] = KT_PF[KT_N]
            set KT_PC[KT_N] = null
            set KT_PF[KT_N] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- damage
function KT_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer id = GetUnitTypeId(v)
    local unit h
    // the shade and his egg: only Denathrius's owner (Denathrius and every unit of that player)
    if id == '@BOSS@' or id == '@EGG@' then
        set h = LoadUnitHandle(KT_HT, GetHandleId(v), 50)
        if h == null or GetOwningPlayer(s) != GetOwningPlayer(h) then
            call BlzSetEventDamage(0.0)
        endif
    endif
    set s = null
    set v = null
    set h = null
endfunction

//---------------------------------------------------------------- the shade's attacks
// Flame Strike: one under Denathrius, one under one of his soldiers near him (or beside him)
function KT_Flames takes unit e, unit h returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(h)
    local unit u
    local real a
    call SetUnitAnimation(e, "spell")
    call QueueUnitAnimation(e, "stand")
    call KT_Mark(e, GetUnitX(h), GetUnitY(h), @FS_DELAY@, @FS_R@, @FS_DMG@)
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @FS_ARMY_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != h and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitInRange(u, h, @FS_R@) then
            call GroupAddUnit(KT_Pick, u)
        endif
    endloop
    set u = GroupPickRandomUnit(KT_Pick)
    if u != null then
        call KT_Mark(e, GetUnitX(u), GetUnitY(u), @FS_DELAY@, @FS_R@, @FS_DMG@)
    else
        set a = GetRandomReal(0.0, 6.28318)
        call KT_Mark(e, GetUnitX(h) + 450.0 * Cos(a), GetUnitY(h) + 450.0 * Sin(a), @FS_DELAY@, @FS_R@, @FS_DMG@)
    endif
    call GroupClear(KT_Pick)
    call DestroyGroup(g)
    call KT_Once(h, e, 1, "@L_FLAME@")
    set g = null
    set p = null
    set u = null
endfunction

//---------------------------------------------------------------- Al'ar, the rebels, the egg
function KT_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(KT_HT, GetHandleId(u), 50) == KT_Cur then
        call GroupRemoveUnit(KT_Adds, u)
        call FlushChildHashtable(KT_HT, GetHandleId(u))
        call KT_Fx("@ASHFX@", GetUnitX(u), GetUnitY(u), 0.8)
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function KT_ClearAdds takes unit h returns nothing
    set KT_Cur = h
    call ForGroup(KT_Adds, function KT_ClearEach)
    set KT_Cur = null
endfunction

function KT_Join takes unit n, unit h, real life returns nothing
    call SaveUnitHandle(KT_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(KT_Adds, n)
    call RemoveGuardPosition(n)
    if life > 0.0 then
        call UnitApplyTimedLife(n, 'BTLF', life)
        call IssuePointOrder(n, "attack", GetUnitX(h), GetUnitY(h))
    endif
endfunction

function KT_Phoenix takes unit e, unit h returns nothing
    local real a = GetRandomReal(0.0, 6.28318)
    local real x = GetUnitX(e) + 200.0 * Cos(a)
    local real y = GetUnitY(e) + 200.0 * Sin(a)
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@PHX@', x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
    call KT_Join(n, h, @PHX_LIFE@)
    call KT_Fx("@ASHFX@", x, y, 1.2)
    call KT_Once(h, e, 2, "@L_PHOENIX@")
    set n = null
endfunction

function KT_Rebels takes unit e, unit h returns nothing
    local integer i = 0
    local real a = GetRandomReal(0.0, 6.28318)
    local real x
    local real y
    local unit n
    loop
        exitwhen i >= @REB_N@
        set x = GetUnitX(e) + 350.0 * Cos(a + i * 6.28318 / @REB_N@)
        set y = GetUnitY(e) + 350.0 * Sin(a + i * 6.28318 / @REB_N@)
        set n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@REBEL@', x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
        call KT_Join(n, h, @REB_LIFE@)
        call KT_Fx("@REBELFX@", x, y, 1.0)
        set i = i + 1
    endloop
    call KT_Once(h, e, 4, "@L_REBELS@")
    set n = null
endfunction

// at a quarter of his life: ashes and an egg
function KT_Ashes takes unit e, unit h returns nothing
    local integer ke = GetHandleId(e)
    local unit g
    call BlzPauseUnitEx(e, true)
    call SetUnitInvulnerable(e, true)
    call SetUnitVertexColor(e, @TINT_R@, @TINT_G@, @TINT_B@, 0)
    call KT_Fx("@ASHFX@", GetUnitX(e), GetUnitY(e), 2.0)
    set g = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@EGG@', GetUnitX(e), GetUnitY(e), 270.0)
    call KT_Join(g, h, 0.0)
    call SaveUnitHandle(KT_HT, ke, 59, g)
    call SaveReal(KT_HT, ke, 60, KT_Clock + @EGG_T@)
    call KT_SayB(e, "@L_ASHES@")
    call Msg("|cffff8040Kael'thas burns to ashes!|r Break the Phoenix Egg within @EGG_T_I@ seconds, or he is reborn with fire and fresh life.")
    set g = null
endfunction

// the egg is gone: hatched (reborn: heals, a nova) or broken (dazed)
function KT_Reform takes unit e, unit h, boolean hatched returns nothing
    local integer ke = GetHandleId(e)
    local unit g = LoadUnitHandle(KT_HT, ke, 59)
    call SaveInteger(KT_HT, ke, 51, LoadInteger(KT_HT, ke, 51) + 4)
    call RemoveSavedHandle(KT_HT, ke, 59)
    if g != null and GetUnitTypeId(g) != 0 then
        call GroupRemoveUnit(KT_Adds, g)
        call FlushChildHashtable(KT_HT, GetHandleId(g))
        if GetWidgetLife(g) > 0.405 then
            call KT_Fx("@ASHFX@", GetUnitX(g), GetUnitY(g), 1.5)
            call RemoveUnit(g)
        endif
    endif
    call SetUnitVertexColor(e, @TINT_R@, @TINT_G@, @TINT_B@, 255)
    call SetUnitInvulnerable(e, false)
    if hatched then
        call BlzPauseUnitEx(e, false)
        call SetWidgetLife(e, GetWidgetLife(e) + @EGG_HEAL@ * BlzGetUnitMaxHP(e))
        call KT_Fx("@NOVAFX@", GetUnitX(e), GetUnitY(e), 2.5)
        call KT_Fx("@ASHFX@", GetUnitX(e), GetUnitY(e), 2.5)
        call KT_Area(e, GetUnitX(e), GetUnitY(e), @EGG_NOVA_R@, @EGG_NOVA@)
        call KT_SayB(e, "@L_REBORN@")
    else
        // he stays paused until key 61
        call SaveReal(KT_HT, ke, 61, KT_Clock + @EGG_DAZE@)
        call DestroyEffect(AddSpecialEffectTarget("@DAZEFX@", e, "overhead"))
        call KT_SayB(e, "@L_BROKEN@")
        call KT_Float(h, "Kael'thas is dazed!", 255, 220, 100)
    endif
    set g = null
endfunction

function KT_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(KT_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        if GetUnitTypeId(u) != '@EGG@' then
            call GroupRemoveUnit(KT_Adds, u)
            call FlushChildHashtable(KT_HT, GetHandleId(u))
        endif
    elseif GetUnitCurrentOrder(u) == 0 and GetUnitTypeId(u) != '@EGG@' then
        call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- the trial
function KT_Spot takes unit h, real d returns location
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

function KT_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = KT_Spot(h, 600.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveInteger(KT_HT, k, 0, 2)
    call SaveReal(KT_HT, k, 3, 0.0)
    call SaveInteger(KT_HT, k, 4, 0)
    call SaveInteger(KT_HT, k, 5, 0)
    call SaveUnitHandle(KT_HT, k, 2, e)
    call SaveUnitHandle(KT_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(KT_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call KT_Fx("@ASHFX@", GetLocationX(l), GetLocationY(l), 2.0)
    call KT_Fx("@FSFX@", GetLocationX(l), GetLocationY(l), 1.2)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cffff8040The Shade of Kael'thas|r rises against " + GetPlayerName(GetOwningPlayer(h)) + "'s Denathrius. Denathrius and his army can wound him; nobody else.")
    if again then
        call KT_SayB(e, "@L_RETURN@")
    else
        call KT_SayB(e, "@L_COME@")
    endif
    call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function KT_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(KT_HT, k, 2)
    call KT_SayW("@L_WITHDRAW@")
    call KT_ClearAdds(h)
    if e != null and GetUnitTypeId(e) != 0 then
        call KT_Fx("@ASHFX@", GetUnitX(e), GetUnitY(e), 2.0)
        call FlushChildHashtable(KT_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(KT_HT, k, 2)
    call SaveInteger(KT_HT, k, 0, 3)
    call SaveReal(KT_HT, k, 1, @REST@)
    call Msg("|cffff8040Kael'thas leaves|r (" + why + "). He comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Denathrius in @REST_I@ seconds.")
    set e = null
endfunction

function KT_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(KT_HT, k, 0, 4)
    call SaveReal(KT_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call KT_Fx("@ASHFX@", GetUnitX(h), GetUnitY(h), 2.0)
    call KT_Fx("@RISEFX@", GetUnitX(h), GetUnitY(h), 1.5)
    call DestroyEffect(AddSpecialEffectTarget("@PACTFX@", h, "origin"))
endfunction

function KT_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(KT_HT, k, 0, 5)
    set KT_Won[GetPlayerId(GetOwningPlayer(h))] = true
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(KT_HT, k, 12) == null then
        call SaveEffectHandle(KT_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "origin"))
    endif
    call KT_Fx("@RISEFX@", GetUnitX(h), GetUnitY(h), 2.0)
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call KT_SayH(h, "@L_ASCEND@")
    call Msg("|cffff8040Kael'thas is defeated!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Denathrius is the |cffff6060Lord of Revendreth|r: Legion of the Dead grows twice as far, Reap can be cast twice per cooldown, and he holds the Ember of the Sun King (his skeletons burn).")
    set it = null
endfunction

function KT_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(KT_HT, GetHandleId(e), 50)
    call KT_SayW("@L_FALL@")
    call KT_Fx("@ASHFX@", GetUnitX(e), GetUnitY(e), 2.5)
    call FlushChildHashtable(KT_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 and LoadInteger(KT_HT, GetHandleId(h), 0) == 2 then
        call KT_ClearAdds(h)
        call RemoveSavedHandle(KT_HT, GetHandleId(h), 2)
        if GetWidgetLife(h) > 0.405 then
            call KT_Ceremony(h)
        else
            call SaveInteger(KT_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function KT_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(KT_HT, k, 4) + 1
    local unit e = LoadUnitHandle(KT_HT, k, 2)
    local unit g
    local integer ke
    local integer s
    local integer ph
    local integer every
    local real life
    call SaveInteger(KT_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        set e = null
        return
    endif
    set ke = GetHandleId(e)
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(KT_HT, k, 3, 0.0)
    else
        call SaveReal(KT_HT, k, 3, LoadReal(KT_HT, k, 3) + 0.25)
        if LoadReal(KT_HT, k, 3) >= @FAR_TIME@ then
            call KT_Withdraw(h, "Denathrius fled")
            set e = null
            return
        endif
    endif
    set ph = LoadInteger(KT_HT, ke, 51)
    // ashes: wait for the egg
    if BlzBitAnd(ph, 2) != 0 and BlzBitAnd(ph, 4) == 0 then
        set g = LoadUnitHandle(KT_HT, ke, 59)
        if g == null or GetUnitTypeId(g) == 0 or GetWidgetLife(g) <= 0.405 then
            call KT_Reform(e, h, false)
        elseif KT_Clock >= LoadReal(KT_HT, ke, 60) then
            call KT_Reform(e, h, true)
        endif
        set e = null
        set g = null
        return
    endif
    // dazed after a broken egg
    if LoadReal(KT_HT, ke, 61) > 0.0 then
        if KT_Clock < LoadReal(KT_HT, ke, 61) then
            set e = null
            return
        endif
        call RemoveSavedReal(KT_HT, ke, 61)
        call BlzPauseUnitEx(e, false)
    endif
    if ModuloInteger(t, 4) != 0 then
        set e = null
        return
    endif
    set s = t / 4
    set life = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    // ashes and the egg
    if BlzBitAnd(ph, 2) == 0 and life <= @EGG_AT@ then
        call SaveInteger(KT_HT, ke, 51, ph + 2)
        call KT_Ashes(e, h)
        set e = null
        return
    endif
    // the venthyr rebels
    if BlzBitAnd(ph, 1) == 0 and life <= @REB_AT@ then
        set ph = ph + 1
        call SaveInteger(KT_HT, ke, 51, ph)
        call SaveInteger(KT_HT, ke, 53, s)
        call KT_Rebels(e, h)
    elseif BlzBitAnd(ph, 1) != 0 and s > LoadInteger(KT_HT, ke, 53) and ModuloInteger(s - LoadInteger(KT_HT, ke, 53), @REB_EVERY@) == 0 then
        call KT_Rebels(e, h)
    endif
    // Al'ar
    if ModuloInteger(s + @PHX_OFFSET@, @PHX_EVERY@) == 0 then
        call KT_Phoenix(e, h)
    endif
    // Flame Strike (faster after the egg)
    set every = @FS_EVERY@
    if BlzBitAnd(ph, 4) != 0 then
        set every = @FS_EVERY2@
    endif
    if ModuloInteger(s + @FS_OFFSET@, every) == 0 then
        call KT_Flames(e, h)
    endif
    if ModuloInteger(s, 2) == 0 and GetUnitCurrentOrder(e) == 0 then
        call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Denathrius
function KT_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(KT_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local real t
    if st == 1 or st == 3 then
        set t = LoadReal(KT_HT, k, 1) - 0.25
        call SaveReal(KT_HT, k, 1, t)
        if t <= 0.0 and alive then
            call KT_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call KT_Withdraw(h, "Denathrius fell")
        else
            call KT_Fight(h)
        endif
    elseif st == 4 then
        set t = LoadReal(KT_HT, k, 1) - 0.25
        call SaveReal(KT_HT, k, 1, t)
        if t <= 0.0 then
            call KT_Ascend(h)
        endif
    elseif st == 6 and alive then
        call KT_Ceremony(h)
    endif
    set h = null
endfunction

function KT_Tick takes nothing returns nothing
    set KT_Ticks = KT_Ticks + 1
    call ForGroup(KT_G, function KT_HeroEach)
    if ModuloInteger(KT_Ticks, 4) == 0 then
        call ForGroup(KT_Adds, function KT_AddEach)
    endif
endfunction

function KT_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(KT_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(KT_HT, GetHandleId(h), 0, 1)
        call SaveReal(KT_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffff8040Kael'thas:|r \"@L_WARN@\"|n|cffff8040In @WARN_I@ seconds the Shade of Kael'thas rises against Denathrius. Denathrius and his army can wound him; nobody else.|r")
    endif
    set h = null
endfunction

function KT_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, KT_G) then
        call GroupAddUnit(KT_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set KT_TestP first
function KT_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(KT_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == KT_TestP and GetWidgetLife(h) > 0.405 then
        if KT_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call KT_Start(h, false)
        elseif KT_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call KT_Withdraw(h, "test")
            endif
            call KT_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function KT_TestTrial takes nothing returns nothing
    set KT_TestMode = 1
    call ForGroup(KT_G, function KT_TestEach)
endfunction

function KT_TestAscend takes nothing returns nothing
    set KT_TestMode = 2
    call ForGroup(KT_G, function KT_TestEach)
endfunction

function KT_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set KT_HT = InitHashtable()
    set KT_G = CreateGroup()
    set KT_Adds = CreateGroup()
    set KT_Pick = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function KT_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function KT_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function KT_OnLevel)
    set KT_TrgBoss = CreateTrigger()
    call TriggerAddAction(KT_TrgBoss, function KT_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function KT_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function KT_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def jass():
    import azshara
    rep = {
        '@HERO@': HERO, '@BOSS@': BOSS, '@PHX@': PHX, '@REBEL@': REBEL, '@EGG@': EGG, '@TROPHY@': TROPHY,
        '@WON_NAME@': WON_NAME, '@TINT_R@': str(TINT[0]), '@TINT_G@': str(TINT[1]), '@TINT_B@': str(TINT[2]),
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@FS_EVERY@': str(FS_EVERY), '@FS_EVERY2@': str(FS_EVERY2), '@FS_OFFSET@': str(FS_OFFSET),
        '@FS_DELAY@': '%.2f' % FS_DELAY, '@FS_R@': '%.1f' % FS_R, '@FS_DMG@': '%.1f' % FS_DMG,
        '@FS_ARMY_R@': '%.1f' % FS_ARMY_R,
        '@PHX_EVERY@': str(PHX_EVERY), '@PHX_OFFSET@': str(PHX_OFFSET), '@PHX_LIFE@': '%.1f' % PHX_LIFE,
        '@REB_AT@': '%.2f' % REB_AT, '@REB_EVERY@': str(REB_EVERY), '@REB_N@': str(REB_N),
        '@REB_LIFE@': '%.1f' % REB_LIFE,
        '@EGG_AT@': '%.2f' % EGG_AT, '@EGG_T@': '%.1f' % EGG_T, '@EGG_T_I@': '%d' % EGG_T,
        '@EGG_HEAL@': '%.2f' % EGG_HEAL, '@EGG_NOVA@': '%.1f' % EGG_NOVA, '@EGG_NOVA_R@': '%.1f' % EGG_NOVA_R,
        '@EGG_DAZE@': '%.1f' % EGG_DAZE,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@FSFX@': _fx('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrike1.mdl'),
        '@ASHFX@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@NOVAFX@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoDeath.mdl'),
        '@REBELFX@': _fx('Abilities', 'Spells', 'Undead', 'Darksummoning', 'DarkSummonTarget.mdl'),
        '@DAZEFX@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
        '@RISEFX@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
        '@PACTFX@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
        '@WONFX@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAura.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
