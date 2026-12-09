"""Alexstrasza's level-10 trial (hero upgrade batch 6b, 2026-12-09): Deathwing at Grim Batol.
heroes12.py keeps Alexstrasza's kit (its Soul Bond reads AX_Queen[player] for the bigger cap); this module only adds
the trial, the won form and the trophy, and is wired in by heroes12 (w3a / units / GLOBALS / jass, DW_Init after
AX_Init).

An army trial: Alexstrasza and every unit of her owner (her souls first of all) can hurt Deathwing (n1K1, the black
dragon model; BOSS_HP).  After a WARN s warning he lands next to her:
  Cataclysm         every CATA_EVERY s: CATA_N fire marks (one on her, the rest within CATA_SPREAD of her), CATA_DMG
                    within CATA_R after CATA_DELAY s
  the black flight  every WHELP_EVERY s: WHELP_N whelps (n1K2) for ADD_LIFE s; at DRAKE_AT of his life, once:
                    DRAKE_N drakes (n1K3)
  Elementium Meteor from METEOR_AT, every METEOR_EVERY s: METEOR_DELAY s of marks on a line toward her, then the
                    meteor rolls METEOR_TRAVEL along it: METEOR_DMG and a stun (A3Q4) to every ground unit it touches
If she dies or runs more than FAR_R from him for FAR_TIME s, he leaves and comes back REST s later.
Win: Alexstrasza, Queen of Dragons (the Soul Bond holds CAP2 souls instead of 3) and the Ruby Heart of the Dragonqueen
(I1K1, as strong as the Font of Power): +TR_INT intelligence, +TR_HP life, +TR_ARM armor; while she carries it every
soul of hers gets SOUL_BONUS more life and deals SOUL_BONUS more damage.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, DUMMY = 'H0AL', 'h0H0'                 # heroes12.HERO, heroes6.DUMMY (asserted in heroes12)
TR_INT_A, TR_HP_A, TR_ARM_A, STUN = 'A3Q1', 'A3Q2', 'A3Q3', 'A3Q4'
BOSS, WHELP, DRAKE, TROPHY = 'n1K1', 'n1K2', 'n1K3', 'I1K1'
CAP2 = 4

WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_MS, BOSS_SCALE = 15000, 6, (130, 160), 2.0, 300, 2.6
CATA_EVERY, CATA_OFFSET, CATA_N, CATA_SPREAD, CATA_DELAY, CATA_DMG, CATA_R = 10, 2, 5, 550.0, 1.5, 220.0, 200.0
WHELP_EVERY, WHELP_OFFSET, WHELP_N, WHELP_HP, WHELP_DMG = 20, 14, 3, 450, (20, 28)
DRAKE_AT, DRAKE_N, DRAKE_HP, DRAKE_DMG, ADD_LIFE = 0.25, 2, 1400, (45, 60), 60.0
METEOR_AT, METEOR_EVERY, METEOR_DELAY, METEOR_SPEED, METEOR_TRAVEL = 0.50, 15, 1.5, 700.0, 1600.0
METEOR_R, METEOR_DMG, METEOR_STUN, METEOR_HSTUN = 170.0, 400.0, 1.0, 0.5
TR_INT, TR_HP, TR_ARM, SOUL_BONUS = 50, 1500, 15, 0.25
WON_NAME = 'Queen of Dragons'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'

NEW_ABILITIES = [
    (STUN, 'AHtb', 'Elementium Meteor (stun)', 1, {'Htb1': 0.0, 'adur': METEOR_STUN, 'ahdu': METEOR_HSTUN,
                                                   'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000,
                                                   'atar': UNIT_TARGET}),
    (TR_INT_A, 'AIa1', 'Ruby Heart (intelligence)', 1, {'Istr': 0, 'Iagi': 0, 'Iint': TR_INT}),
    (TR_HP_A, 'AIlf', 'Ruby Heart (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Ruby Heart (armor)', 1, {'Idef': TR_ARM}),
]


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Deathwing'), ('utip', 3, 'Deathwing'),
        ('ides', 3, 'Deathwing the Destroyer, Aspect of the black dragonflight. He comes for Alexstrasza at level 10.'),
        ('uico', 3, P + 'BTNBlackDragon.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'creeps'),
        ('umdl', 3, B1.join(('units', 'creeps', 'BlackDragon', 'BlackDragon.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 3.0), ('usnd', 3, 'AzureDragon'), ('uclr', 0, 200), ('uclg', 0, 130), ('uclb', 0, 110),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 250), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, BOSS_MS), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    lo, hi = WHELP_DMG
    whelp = [
        ('unam', 3, 'Black Whelp'), ('utip', 3, 'Black Whelp'), ('ides', 3, 'A whelp of the black dragonflight.'),
        ('uhpm', 0, WHELP_HP), ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ulev', 0, 3)]
    lo, hi = DRAKE_DMG
    drake = [
        ('unam', 3, 'Black Drake'), ('utip', 3, 'Black Drake'),
        ('ides', 3, 'A drake of the black dragonflight, sworn to Deathwing.'), ('usca', 1, 1.2),
        ('uhpm', 0, DRAKE_HP), ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('udef', 0, 3),
        ('ulev', 0, 6)]
    return [('nbal', BOSS, boss), ('nbdr', WHELP, whelp), ('nbdk', DRAKE, drake)]


def w3t_entries():
    lines = ['+%d intelligence' % TR_INT, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
             'Carried by Alexstrasza: every soul of hers has %d%% more hit points and deals %d%% more damage'
             % (SOUL_BONUS * 100, SOUL_BONUS * 100)]
    body = '|n'.join(lines)
    name = 'Ruby Heart of the Dragonqueen'
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffff6040%s|r' % name), ('utip', 3, '|cffff6040%s|r' % name),
        ('utub', 3, body + '|n|cffff6040The burning heart of the red flight, taken back from the Destroyer.|r'),
        ('ides', 3, body),
        ('iabi', 3, ','.join((TR_INT_A, TR_HP_A, TR_ARM_A))),
        ('iico', 3, P + 'BTNGem.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': 'Life-Binder... I have waited an age to break the queen of the red. Soon, sister.',
    'come': 'I am Deathwing, the Destroyer! Your souls will burn with you, Life-Binder!',
    'return': 'You return to the fire? Then burn twice.',
    'cata': 'The world itself breaks beneath you!',
    'whelps': 'Children of the black flight - feast!',
    'meteor': 'Elementium cannot be stopped!',
    'drakes': 'My drakes! Tear her apart!',
    'withdraw': 'Run, Life-Binder. Grim Batol will wait for your ashes.',
    'fall': 'This... is not... the end...',
    'ascend': 'The black flight is broken. Every soul under the sky will rise at my call.',
}

GLOBALS = '''    // ---- Alexstrasza's trial: Deathwing (deathwing.py)
    hashtable DW_HT = null
    group DW_G = null
    group DW_Adds = null
    group DW_Ruby = null
    trigger DW_TrgBoss = null
    location DW_Loc = null
    real DW_Clock = 0.0
    integer DW_Ticks = 0
    unit DW_Cur = null
    integer DW_N = 0
    unit array DW_PC
    real array DW_PX
    real array DW_PY
    real array DW_PT
    real array DW_PR
    real array DW_PD
    effect array DW_PF
    boolean array DW_MOn
    unit array DW_MC
    real array DW_MX
    real array DW_MY
    real array DW_MA
    real array DW_MD
    real array DW_MT
    effect array DW_MF
    group array DW_MHit
    player DW_TestP = null
    integer DW_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Alexstrasza's trial: Deathwing (deathwing.py)
//  hero keys (DW_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Queen of Dragons, 6 pending
//    ceremony), 1 state clock, 2 Deathwing, 3 far clock, 4 fight ticks, 5 lines said (bits), 12 the won effect
//  Deathwing keys: 50 Alexstrasza, 51 phases (bits: 1 meteor, 2 drakes), 53 first meteor second
//  whelps / drakes: 50 Alexstrasza.  Meteors: slots 0..11 (DW_M*)
//===========================================================================
function DW_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function DW_IsSoul takes integer id returns boolean
    return @ISSOUL@
endfunction

function DW_Fx takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call DestroyEffect(e)
    set e = null
endfunction

function DW_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function DW_SayW takes string s returns nothing
    call Msg("|cffff8040Deathwing:|r \"" + s + "\"")
endfunction

function DW_SayB takes unit u, string s returns nothing
    call DW_SayW(s)
    call DW_Float(u, s, 255, 128, 64)
endfunction

function DW_SayH takes unit u, string s returns nothing
    call Msg("|cffff6040" + GetHeroProperName(u) + ":|r \"" + s + "\"")
    call DW_Float(u, s, 255, 96, 64)
endfunction

// says a line once per fight (bit of hero key 5)
function DW_Once takes unit h, unit e, integer bit, string s returns nothing
    local integer k = GetHandleId(h)
    if BlzBitAnd(LoadInteger(DW_HT, k, 5), bit) == 0 then
        call SaveInteger(DW_HT, k, 5, LoadInteger(DW_HT, k, 5) + bit)
        call DW_SayB(e, s)
    endif
endfunction

function DW_Cast takes player p, unit u, integer abil, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

function DW_Area takes unit c, real x, real y, real r, real d returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DW_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// something lands at (x, y) in t s: d within r (d = 0: only a marker that goes away)
function DW_Add takes unit c, real x, real y, real t, real r, real d, effect f returns nothing
    if DW_N >= 80 then
        call DestroyEffect(f)
        return
    endif
    set DW_PC[DW_N] = c
    set DW_PX[DW_N] = x
    set DW_PY[DW_N] = y
    set DW_PT[DW_N] = t
    set DW_PR[DW_N] = r
    set DW_PD[DW_N] = d
    set DW_PF[DW_N] = f
    set DW_N = DW_N + 1
endfunction

function DW_Marker takes real x, real y, real r returns effect
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, r / 100.0)
    call BlzSetSpecialEffectColor(f, 255, 110, 40)
    return f
endfunction

//---------------------------------------------------------------- the Elementium Meteor: a rolling rock
function DW_MeteorEnd takes integer i returns nothing
    call DestroyEffect(DW_MF[i])
    set DW_MF[i] = null
    call GroupClear(DW_MHit[i])
    set DW_MC[i] = null
    set DW_MOn[i] = false
endfunction

function DW_Meteor takes unit e, unit h returns nothing
    local integer i = 0
    local integer j = 1
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    local real x
    local real y
    loop
        exitwhen i > 11 or not DW_MOn[i]
        set i = i + 1
    endloop
    if i > 11 then
        return
    endif
    set DW_MOn[i] = true
    set DW_MC[i] = e
    set DW_MX[i] = GetUnitX(e) + 150.0 * Cos(a)
    set DW_MY[i] = GetUnitY(e) + 150.0 * Sin(a)
    set DW_MA[i] = a
    set DW_MD[i] = 0.0
    set DW_MT[i] = @METEOR_DELAY@
    call MoveLocation(DW_Loc, DW_MX[i], DW_MY[i])
    set DW_MF[i] = AddSpecialEffect("@METEORFX@", DW_MX[i], DW_MY[i])
    call BlzSetSpecialEffectScale(DW_MF[i], 2.2)
    call BlzSetSpecialEffectColor(DW_MF[i], 200, 150, 255)
    call BlzSetSpecialEffectPosition(DW_MF[i], DW_MX[i], DW_MY[i], GetLocationZ(DW_Loc) + 60.0)
    loop
        exitwhen j > 6
        set x = DW_MX[i] + @METEOR_MARKSTEP@ * j * Cos(a)
        set y = DW_MY[i] + @METEOR_MARKSTEP@ * j * Sin(a)
        call DW_Add(null, x, y, @METEOR_DELAY@, 0.0, 0.0, DW_Marker(x, y, @METEOR_R@))
        set j = j + 1
    endloop
    call DW_Once(h, e, 4, "@L_METEOR@")
endfunction

function DW_MeteorStep takes integer i returns nothing
    local real a = DW_MA[i]
    local real mx
    local real my
    local group g
    local unit u
    if GetUnitTypeId(DW_MC[i]) == 0 or GetWidgetLife(DW_MC[i]) <= 0.405 then
        call DW_MeteorEnd(i)
        return
    endif
    if DW_MT[i] > 0.0 then
        set DW_MT[i] = DW_MT[i] - 0.05
        return
    endif
    set DW_MD[i] = DW_MD[i] + @METEOR_STEP@
    set mx = DW_MX[i] + DW_MD[i] * Cos(a)
    set my = DW_MY[i] + DW_MD[i] * Sin(a)
    if DW_MD[i] >= @METEOR_TRAVEL@ then
        call DW_Fx("@METEORHIT@", mx, my, 1.5)
        call DW_MeteorEnd(i)
        return
    endif
    call MoveLocation(DW_Loc, mx, my)
    call BlzSetSpecialEffectPosition(DW_MF[i], mx, my, GetLocationZ(DW_Loc) + 60.0)
    if ModuloInteger(R2I(DW_MD[i] / @METEOR_STEP@), 4) == 0 then
        call DW_Fx("@TRAILFX@", mx, my, 1.0)
    endif
    set g = CreateGroup()
    call GroupEnumUnitsInRange(g, mx, my, @METEOR_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DW_Foe(u, GetOwningPlayer(DW_MC[i])) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, DW_MHit[i]) then
            call GroupAddUnit(DW_MHit[i], u)
            call UnitDamageTarget(DW_MC[i], u, @METEOR_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
            if GetWidgetLife(u) > 0.405 then
                call DW_Cast(GetOwningPlayer(DW_MC[i]), u, '@STUN@', "thunderbolt")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// 0.05 s: the clock, what is falling, the meteors
function DW_Fast takes nothing returns nothing
    local integer i = 0
    set DW_Clock = DW_Clock + 0.05
    loop
        exitwhen i >= DW_N
        set DW_PT[i] = DW_PT[i] - 0.05
        if DW_PT[i] <= 0.0 then
            call DestroyEffect(DW_PF[i])
            if DW_PD[i] > 0.0 and GetUnitTypeId(DW_PC[i]) != 0 and GetWidgetLife(DW_PC[i]) > 0.405 then
                call DW_Fx("@CATAFX@", DW_PX[i], DW_PY[i], DW_PR[i] / 150.0)
                call DW_Area(DW_PC[i], DW_PX[i], DW_PY[i], DW_PR[i], DW_PD[i])
            endif
            set DW_N = DW_N - 1
            set DW_PC[i] = DW_PC[DW_N]
            set DW_PX[i] = DW_PX[DW_N]
            set DW_PY[i] = DW_PY[DW_N]
            set DW_PT[i] = DW_PT[DW_N]
            set DW_PR[i] = DW_PR[DW_N]
            set DW_PD[i] = DW_PD[DW_N]
            set DW_PF[i] = DW_PF[DW_N]
            set DW_PC[DW_N] = null
            set DW_PF[DW_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i > 11
        if DW_MOn[i] then
            call DW_MeteorStep(i)
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------- damage
function DW_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // Deathwing: only Alexstrasza's owner (Alexstrasza, her souls and every unit of that player)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(DW_HT, GetHandleId(v), 50)
        if h == null or GetOwningPlayer(s) != GetOwningPlayer(h) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
    endif
    // the Ruby Heart: her souls deal more
    if IsUnitInGroup(s, DW_Ruby) then
        call BlzSetEventDamage(GetEventDamage() * (1.0 + @SOUL_BONUS@))
    endif
    set s = null
    set v = null
    set h = null
endfunction

//---------------------------------------------------------------- the Ruby Heart: her souls grow (checked every second)
function DW_RubyHero takes nothing returns nothing
    local unit h = GetEnumUnit()
    local group g
    local unit u
    local integer m
    local real f
    if GetWidgetLife(h) > 0.405 and UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        set g = CreateGroup()
        call GroupEnumUnitsOfPlayer(g, GetOwningPlayer(h), null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if DW_IsSoul(GetUnitTypeId(u)) and GetWidgetLife(u) > 0.405 and not IsUnitInGroup(u, DW_Ruby) then
                set m = BlzGetUnitMaxHP(u)
                set f = GetWidgetLife(u) / I2R(m)
                call BlzSetUnitMaxHP(u, R2I(m * (1.0 + @SOUL_BONUS@)))
                call SetWidgetLife(u, f * BlzGetUnitMaxHP(u))
                call GroupAddUnit(DW_Ruby, u)
                call DestroyEffect(AddSpecialEffectTarget("@RUBYFX@", u, "origin"))
            endif
        endloop
        call DestroyGroup(g)
    endif
    set h = null
    set g = null
endfunction

function DW_RubyClean takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
        call GroupRemoveUnit(DW_Ruby, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- Deathwing's attacks
function DW_Cata takes unit e, unit h returns nothing
    local integer i = 1
    local real a
    local real d
    local real x = GetUnitX(h)
    local real y = GetUnitY(h)
    call DW_Add(e, x, y, @CATA_DELAY@, @CATA_R@, @CATA_DMG@, DW_Marker(x, y, @CATA_R@))
    loop
        exitwhen i >= @CATA_N@
        set a = GetRandomReal(0.0, 6.28318)
        set d = GetRandomReal(150.0, @CATA_SPREAD@)
        set x = GetUnitX(h) + d * Cos(a)
        set y = GetUnitY(h) + d * Sin(a)
        call DW_Add(e, x, y, @CATA_DELAY@, @CATA_R@, @CATA_DMG@, DW_Marker(x, y, @CATA_R@))
        set i = i + 1
    endloop
    call DW_Once(h, e, 1, "@L_CATA@")
endfunction

function DW_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(DW_HT, GetHandleId(u), 50) == DW_Cur then
        call GroupRemoveUnit(DW_Adds, u)
        call FlushChildHashtable(DW_HT, GetHandleId(u))
        call DW_Fx("@ARRIVEFX@", GetUnitX(u), GetUnitY(u), 0.8)
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function DW_ClearAdds takes unit h returns nothing
    set DW_Cur = h
    call ForGroup(DW_Adds, function DW_ClearEach)
    set DW_Cur = null
endfunction

function DW_Spawn takes unit e, unit h, integer id, integer n returns nothing
    local integer i = 0
    local real a = GetRandomReal(0.0, 6.28318)
    local real x
    local real y
    local unit u
    loop
        exitwhen i >= n
        set x = GetUnitX(e) + 300.0 * Cos(a + i * 6.28318 / n)
        set y = GetUnitY(e) + 300.0 * Sin(a + i * 6.28318 / n)
        set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
        call SaveUnitHandle(DW_HT, GetHandleId(u), 50, h)
        call GroupAddUnit(DW_Adds, u)
        call DW_Fx("@ARRIVEFX@", x, y, 1.0)
        call RemoveGuardPosition(u)
        call UnitApplyTimedLife(u, 'BTLF', @ADD_LIFE@)
        call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
        set i = i + 1
    endloop
    set u = null
endfunction

function DW_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(DW_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(DW_Adds, u)
        call FlushChildHashtable(DW_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- the trial
function DW_Spot takes unit h, real d returns location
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

function DW_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = DW_Spot(h, 600.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveInteger(DW_HT, k, 0, 2)
    call SaveReal(DW_HT, k, 3, 0.0)
    call SaveInteger(DW_HT, k, 4, 0)
    call SaveInteger(DW_HT, k, 5, 0)
    call SaveUnitHandle(DW_HT, k, 2, e)
    call SaveUnitHandle(DW_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(DW_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call DW_Fx("@CATAFX@", GetLocationX(l), GetLocationY(l), 2.5)
    call DW_Fx("@METEORHIT@", GetLocationX(l), GetLocationY(l), 2.0)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cffff8040Deathwing|r lands before " + GetPlayerName(GetOwningPlayer(h)) + "'s Alexstrasza. Alexstrasza, her souls and her army can wound him; nobody else.")
    if again then
        call DW_SayB(e, "@L_RETURN@")
    else
        call DW_SayB(e, "@L_COME@")
    endif
    call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function DW_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(DW_HT, k, 2)
    call DW_SayW("@L_WITHDRAW@")
    call DW_ClearAdds(h)
    if e != null and GetUnitTypeId(e) != 0 then
        call DW_Fx("@CATAFX@", GetUnitX(e), GetUnitY(e), 2.0)
        call FlushChildHashtable(DW_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(DW_HT, k, 2)
    call SaveInteger(DW_HT, k, 0, 3)
    call SaveReal(DW_HT, k, 1, @REST@)
    call Msg("|cffff8040Deathwing leaves|r (" + why + "). He comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Alexstrasza in @REST_I@ seconds.")
    set e = null
endfunction

function DW_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(DW_HT, k, 0, 4)
    call SaveReal(DW_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call DW_Fx("@CEREFX@", GetUnitX(h), GetUnitY(h), 1.5)
    call DW_Fx("@LIGHTFX@", GetUnitX(h), GetUnitY(h), 2.0)
    call DestroyEffect(AddSpecialEffectTarget("@RUBYFX@", h, "origin"))
endfunction

function DW_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(DW_HT, k, 0, 5)
    set AX_Queen[GetPlayerId(GetOwningPlayer(h))] = true
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(DW_HT, k, 12) == null then
        call SaveEffectHandle(DW_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "origin"))
    endif
    call DW_Fx("@CEREFX@", GetUnitX(h), GetUnitY(h), 2.0)
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call DW_SayH(h, "@L_ASCEND@")
    call Msg("|cffff8040Deathwing is driven off!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Alexstrasza is the |cffff6040Queen of Dragons|r: her Soul Bond holds @CAP2@ souls, and she holds the Ruby Heart of the Dragonqueen.")
    set it = null
endfunction

function DW_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(DW_HT, GetHandleId(e), 50)
    call DW_SayW("@L_FALL@")
    call DW_Fx("@METEORHIT@", GetUnitX(e), GetUnitY(e), 2.5)
    call FlushChildHashtable(DW_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 and LoadInteger(DW_HT, GetHandleId(h), 0) == 2 then
        call DW_ClearAdds(h)
        call RemoveSavedHandle(DW_HT, GetHandleId(h), 2)
        if GetWidgetLife(h) > 0.405 then
            call DW_Ceremony(h)
        else
            call SaveInteger(DW_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function DW_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(DW_HT, k, 4) + 1
    local unit e = LoadUnitHandle(DW_HT, k, 2)
    local integer ke
    local integer s
    local integer ph
    local real life
    call SaveInteger(DW_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        set e = null
        return
    endif
    set ke = GetHandleId(e)
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(DW_HT, k, 3, 0.0)
    else
        call SaveReal(DW_HT, k, 3, LoadReal(DW_HT, k, 3) + 0.25)
        if LoadReal(DW_HT, k, 3) >= @FAR_TIME@ then
            call DW_Withdraw(h, "Alexstrasza fled")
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
    set ph = LoadInteger(DW_HT, ke, 51)
    // Cataclysm
    if ModuloInteger(s + @CATA_OFFSET@, @CATA_EVERY@) == 0 then
        call DW_Cata(e, h)
    endif
    // the whelps
    if ModuloInteger(s + @WHELP_OFFSET@, @WHELP_EVERY@) == 0 then
        call DW_Spawn(e, h, '@WHELP@', @WHELP_N@)
        call DW_Once(h, e, 2, "@L_WHELPS@")
    endif
    // the Elementium Meteor
    if BlzBitAnd(ph, 1) == 0 and life <= @METEOR_AT@ then
        set ph = ph + 1
        call SaveInteger(DW_HT, ke, 51, ph)
        call SaveInteger(DW_HT, ke, 53, s)
        call DW_Meteor(e, h)
    elseif BlzBitAnd(ph, 1) != 0 and s > LoadInteger(DW_HT, ke, 53) and ModuloInteger(s - LoadInteger(DW_HT, ke, 53), @METEOR_EVERY@) == 0 then
        call DW_Meteor(e, h)
    endif
    // the drakes, once
    if BlzBitAnd(ph, 2) == 0 and life <= @DRAKE_AT@ then
        set ph = ph + 2
        call SaveInteger(DW_HT, ke, 51, ph)
        call DW_Spawn(e, h, '@DRAKE@', @DRAKE_N@)
        call DW_Once(h, e, 8, "@L_DRAKES@")
    endif
    if ModuloInteger(s, 2) == 0 and GetUnitCurrentOrder(e) == 0 then
        call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Alexstrasza
function DW_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(DW_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local real t
    if st == 1 or st == 3 then
        set t = LoadReal(DW_HT, k, 1) - 0.25
        call SaveReal(DW_HT, k, 1, t)
        if t <= 0.0 and alive then
            call DW_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call DW_Withdraw(h, "Alexstrasza fell")
        else
            call DW_Fight(h)
        endif
    elseif st == 4 then
        set t = LoadReal(DW_HT, k, 1) - 0.25
        call SaveReal(DW_HT, k, 1, t)
        if t <= 0.0 then
            call DW_Ascend(h)
        endif
    elseif st == 6 and alive then
        call DW_Ceremony(h)
    endif
    set h = null
endfunction

function DW_Tick takes nothing returns nothing
    set DW_Ticks = DW_Ticks + 1
    call ForGroup(DW_G, function DW_HeroEach)
    if ModuloInteger(DW_Ticks, 4) == 0 then
        call ForGroup(DW_Adds, function DW_AddEach)
        call ForGroup(DW_G, function DW_RubyHero)
        call ForGroup(DW_Ruby, function DW_RubyClean)
    endif
endfunction

function DW_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(DW_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(DW_HT, GetHandleId(h), 0, 1)
        call SaveReal(DW_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffff8040Deathwing:|r \"@L_WARN@\"|n|cffff8040In @WARN_I@ seconds Deathwing comes for Alexstrasza. Alexstrasza, her souls and her army can wound him; nobody else.|r")
    endif
    set h = null
endfunction

function DW_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, DW_G) then
        call GroupAddUnit(DW_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set DW_TestP first
function DW_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(DW_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == DW_TestP and GetWidgetLife(h) > 0.405 then
        if DW_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call DW_Start(h, false)
        elseif DW_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call DW_Withdraw(h, "test")
            endif
            call DW_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function DW_TestTrial takes nothing returns nothing
    set DW_TestMode = 1
    call ForGroup(DW_G, function DW_TestEach)
endfunction

function DW_TestAscend takes nothing returns nothing
    set DW_TestMode = 2
    call ForGroup(DW_G, function DW_TestEach)
endfunction

function DW_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set DW_HT = InitHashtable()
    set DW_G = CreateGroup()
    set DW_Adds = CreateGroup()
    set DW_Ruby = CreateGroup()
    set DW_Loc = Location(0.0, 0.0)
    loop
        exitwhen i > 11
        set DW_MHit[i] = CreateGroup()
        set i = i + 1
    endloop
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function DW_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function DW_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function DW_OnLevel)
    set DW_TrgBoss = CreateTrigger()
    call TriggerAddAction(DW_TrgBoss, function DW_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function DW_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function DW_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


VOID_RANKS = ('n3V2', 'n3V3')     # the AIW layer (_aiw_src/lv_data.VOID_UNITS) gives the Soul of the Void 2 more ranks


def jass(soul_ids):
    import azshara
    assert soul_ids and all(len(i) == 4 for i in soul_ids)
    ids = list(soul_ids) + [i for i in VOID_RANKS if i not in soul_ids]
    rep = {
        # written 'n3V1' == id: lv_data.patch_alexstrasza counts the "id == 'n3V1'" of heroes12.py
        '@ISSOUL@': ' or '.join("'%s' == id" % i for i in ids),
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@BOSS@': BOSS, '@WHELP@': WHELP, '@DRAKE@': DRAKE, '@TROPHY@': TROPHY,
        '@STUN@': STUN, '@WON_NAME@': WON_NAME, '@CAP2@': str(CAP2),
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@CATA_EVERY@': str(CATA_EVERY), '@CATA_OFFSET@': str(CATA_OFFSET), '@CATA_N@': str(CATA_N),
        '@CATA_SPREAD@': '%.1f' % CATA_SPREAD, '@CATA_DELAY@': '%.2f' % CATA_DELAY, '@CATA_DMG@': '%.1f' % CATA_DMG,
        '@CATA_R@': '%.1f' % CATA_R,
        '@WHELP_EVERY@': str(WHELP_EVERY), '@WHELP_OFFSET@': str(WHELP_OFFSET), '@WHELP_N@': str(WHELP_N),
        '@DRAKE_AT@': '%.2f' % DRAKE_AT, '@DRAKE_N@': str(DRAKE_N), '@ADD_LIFE@': '%.1f' % ADD_LIFE,
        '@METEOR_AT@': '%.2f' % METEOR_AT, '@METEOR_EVERY@': str(METEOR_EVERY),
        '@METEOR_DELAY@': '%.2f' % METEOR_DELAY, '@METEOR_STEP@': '%.2f' % (METEOR_SPEED * 0.05),
        '@METEOR_TRAVEL@': '%.1f' % METEOR_TRAVEL, '@METEOR_R@': '%.1f' % METEOR_R,
        '@METEOR_DMG@': '%.1f' % METEOR_DMG, '@METEOR_MARKSTEP@': '%.1f' % (METEOR_TRAVEL / 6.0),
        '@SOUL_BONUS@': '%.2f' % SOUL_BONUS,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@METEORFX@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoMissile.mdl'),
        '@METEORHIT@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoDeath.mdl'),
        '@TRAILFX@': _fx('Abilities', 'Spells', 'Other', 'BreathOfFire', 'BreathOfFireDamage.mdl'),
        '@CATAFX@': _fx('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrike1.mdl'),
        '@ARRIVEFX@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@RUBYFX@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
        '@CEREFX@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@LIGHTFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        '@WONFX@': _fx('Abilities', 'Spells', 'Other', 'ImmolationRed', 'ImmolationRedTarget.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
