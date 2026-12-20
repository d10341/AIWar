"""Prince Keleseth's level-10 trial (hero upgrade batch 6c, 2026-12-09): Kil'jaeden comes for the Skull of Gul'dan.
heroes5.py wires it in (w3a / units / GLOBALS / jass, KJ_Init after KL_Init).  Keleseth's kit is the AIW layer's
Gul'dan kit (_aiw_src/gd_code.j); it reads what this module leaves behind:
  KJ_Won[player] = true      the Fel Prince: the Skull of Gul'dan takes SK_MORE more soldiers, its demons live SK_DUR2 s
  the trophy (I1J1) carried  Fel Flame deals TR_FF more
(_aiw_src/gd_data.py has the same numbers: KJ_SK_MORE, KJ_SK_DUR2, KJ_FF, KJ_TROPHY.)

An army trial: Keleseth and every unit of his owner can hurt Kil'jaeden (n1J1, the Kil'jaeden model; BOSS_HP).  After
a WARN s warning he comes:
  Shadow Spike         every SPIKE_EVERY s: SPIKE_N marks (one under Keleseth, the rest under his own soldiers), each
                       SPIKE_DMG within SPIKE_R after SPIKE_DELAY s
  Felguards            every FELG_EVERY s: a demon gate opens next to him and FELG_N felguards (n1J2) step out for
                       FELG_LIFE s
  Sinister Reflection  at REFL_AT of his life, once: a shadow copy of Keleseth (n1J3); while it lives Kil'jaeden takes
                       only REFL_KEEP of the damage
  Fel rain             from RAIN_AT, every RAIN_EVERY s: two fel bolts (one on Keleseth), RAIN_DMG within RAIN_R
If Keleseth dies or runs more than FAR_R from him for FAR_TIME s, he leaves and comes back REST s later.
Win: Keleseth, the Fel Prince, and the Sigil of Kil'jaeden (I1J1): +TR_INT intelligence, +TR_HP life, +TR_ARM armor.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO = 'H0KL'                                 # heroes5.HERO (asserted there)
TR_INT_A, TR_HP_A, TR_ARM_A = 'A0PA', 'A0PB', 'A0PC'
BOSS, FELG, REFL, TROPHY = 'n1J1', 'n1J2', 'n1J3', 'I1J1'
KEL_MODEL = 'war3mapImported' + B1 + 'PrinceKeleseth.mdl'      # heroes5 imports it for the hero

WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_MS, BOSS_SCALE = 15000, 6, (120, 150), 2.0, 290, 1.5
SPIKE_EVERY, SPIKE_OFFSET, SPIKE_N, SPIKE_DELAY, SPIKE_R, SPIKE_DMG = 8, 2, 4, 1.5, 200.0, 260.0
SPIKE_ARMY_R = 900.0
FELG_EVERY, FELG_OFFSET, FELG_N, FELG_LIFE, FELG_HP, FELG_DMG = 20, 10, 3, 60.0, 1000, (32, 40)
REFL_AT, REFL_HP, REFL_DMG, REFL_LIFE, REFL_KEEP = 0.50, 3000, (55, 70), 90.0, 0.5
RAIN_AT, RAIN_EVERY, RAIN_DELAY, RAIN_R, RAIN_DMG, RAIN_SPREAD = 0.25, 2, 1.2, 180.0, 220.0, 500.0
SK_N, SK_MORE, SK_DUR, SK_DUR2, TR_FF = 12, 4, 60.0, 90.0, 0.25   # the Skull: _aiw_src/gd_data.SK_N / SK_DUR
TR_INT, TR_HP, TR_ARM = 50, 1500, 15
WON_NAME = 'Fel Prince'

NEW_ABILITIES = [
    (TR_INT_A, 'AIa1', 'Sigil of Kil\'jaeden (intelligence)', 1, {'Istr': 0, 'Iagi': 0, 'Iint': TR_INT}),
    (TR_HP_A, 'AIlf', 'Sigil of Kil\'jaeden (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Sigil of Kil\'jaeden (armor)', 1, {'Idef': TR_ARM}),
]


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, "Kil'jaeden"), ('utip', 3, "Kil'jaeden"),
        ('ides', 3, 'The Deceiver, lord of the Burning Legion. He comes for the Skull of Gul\'dan when Keleseth reaches '
                    'level 10.'),
        ('uico', 3, P + 'BTNEredarRed.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'demon'),
        ('umdl', 3, B1.join(('units', 'demon', 'Kiljaeden', 'Kiljaeden.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.5), ('usnd', 3, 'Warlock'),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'missile'), ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'IllidanMissile', 'IllidanMissile.mdl'))),
        ('ua1z', 0, 900), ('ua1r', 0, 550), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, BOSS_MS), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    lo, hi = FELG_DMG
    felg = [
        ('unam', 3, 'Felguard'), ('utip', 3, 'Felguard'), ('ides', 3, "A felguard of the Legion, sent by Kil'jaeden."),
        ('uabi', 3, ''), ('usca', 1, 1.1), ('uhpm', 0, FELG_HP), ('udef', 0, 3),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('umvs', 0, 290), ('ulev', 0, 5)]
    lo, hi = REFL_DMG
    refl = [
        ('unam', 3, 'Sinister Reflection'), ('utip', 3, 'Sinister Reflection'),
        ('ides', 3, "Keleseth's own shadow, torn from him by Kil'jaeden."),
        ('uico', 3, P + 'BTNPrinceKeleseth.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'undead'),
        ('umdl', 3, KEL_MODEL), ('usca', 1, 0.85), ('ussc', 1, 1.2),
        ('uclr', 0, 120), ('uclg', 0, 255), ('uclb', 0, 120),
        ('uhpm', 0, REFL_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('udef', 0, 4),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, 1.8), ('ua1t', 3, 'magic'),
        ('ua1w', 3, 'missile'),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl'))),
        ('ua1z', 0, 1000), ('ua1r', 0, 600), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1), ('uacq', 2, 800.0), ('umvs', 0, 300),
        ('umvt', 3, 'foot'), ('ulev', 0, 8)]
    return [('nbal', BOSS, boss), ('nfgu', FELG, felg), ('nbal', REFL, refl)]


def w3t_entries():
    lines = ['+%d intelligence' % TR_INT, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
             "Carried by Keleseth: Fel Flame deals %d%% more" % (TR_FF * 100)]
    body = '|n'.join(lines)
    name = "Sigil of Kil'jaeden"
    return [('ofro', TROPHY, [
        ('unam', 3, '|cff80ff60%s|r' % name), ('utip', 3, '|cff80ff60%s|r' % name),
        ('utub', 3, body + "|n|cff80ff60The Deceiver's own seal, torn from him by the prince who kept the Skull.|r"),
        ('ides', 3, body),
        ('iabi', 3, ','.join((TR_INT_A, TR_HP_A, TR_ARM_A))),
        ('iico', 3, P + 'BTNSoulGem.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': "The Skull of Gul'dan belongs to the Legion, little prince. I am coming to collect it.",
    'come': "I am Kil'jaeden the Deceiver. You stole from the Legion - now you will pay in blood!",
    'return': 'You cannot hide from the Legion forever, prince.',
    'spike': 'Shadows, pierce them all!',
    'felg': 'Felguards! Bring me the Skull!',
    'refl': 'Look upon yourself, prince. Your reflection hungers just as you do.',
    'last': 'Enough! The sky itself will rain fel fire!',
    'withdraw': 'Run, then. The Legion never forgets a debt.',
    'fall': 'This is not... the end... The Legion is eternal...',
    'ascend': 'The Skull is mine, and so is the fire of the Deceiver. Kneel to the Fel Prince!',
}

GLOBALS = '''    // ---- Keleseth's trial: Kil'jaeden (kiljaeden.py); KJ_Won is read by the AIW Gul'dan kit (gd_code.j)
    hashtable KJ_HT = null
    group KJ_G = null
    group KJ_Adds = null
    group KJ_Pick = null
    trigger KJ_TrgBoss = null
    location KJ_Loc = null
    real KJ_Clock = 0.0
    integer KJ_Ticks = 0
    unit KJ_Cur = null
    integer KJ_N = 0
    unit array KJ_PC
    real array KJ_PX
    real array KJ_PY
    real array KJ_PT
    real array KJ_PR
    real array KJ_PD
    effect array KJ_PF
    integer array KJ_PK
    boolean array KJ_Won
    player KJ_TestP = null
    integer KJ_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Keleseth's trial: Kil'jaeden (kiljaeden.py)
//  hero keys (KJ_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 the Fel Prince, 6 pending
//    ceremony), 1 state clock, 2 Kil'jaeden, 3 far clock, 4 fight ticks, 5 lines said (bits), 12 the won effect
//  Kil'jaeden keys: 50 Keleseth, 51 phases (bits: 1 reflection, 2 fel rain), 59 the Sinister Reflection
//  felguards and the reflection: 50 Keleseth.  Falling marks: KJ_P*, kind 1 Shadow Spike, 2 fel rain
//===========================================================================
function KJ_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function KJ_Fx takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call DestroyEffect(e)
    set e = null
endfunction

function KJ_FxG takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, 90, 255, 70)
    call DestroyEffect(e)
    set e = null
endfunction

function KJ_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function KJ_SayW takes string s returns nothing
    call Msg("|cff60ff40Kil'jaeden:|r \"" + s + "\"")
endfunction

function KJ_SayB takes unit u, string s returns nothing
    call KJ_SayW(s)
    call KJ_Float(u, s, 96, 255, 64)
endfunction

function KJ_SayH takes unit u, string s returns nothing
    call Msg("|cff80ff60" + GetHeroProperName(u) + ":|r \"" + s + "\"")
    call KJ_Float(u, s, 128, 255, 96)
endfunction

// says a line once per fight (bit of hero key 5)
function KJ_Once takes unit h, unit e, integer bit, string s returns nothing
    local integer k = GetHandleId(h)
    if BlzBitAnd(LoadInteger(KJ_HT, k, 5), bit) == 0 then
        call SaveInteger(KJ_HT, k, 5, LoadInteger(KJ_HT, k, 5) + bit)
        call KJ_SayB(e, s)
    endif
endfunction

// d to every foe of c within r of (x, y)
function KJ_Area takes unit c, real x, real y, real r, real d returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if KJ_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function KJ_Marker takes real x, real y, real r returns effect
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, r / 100.0)
    call BlzSetSpecialEffectColor(f, 90, 255, 70)
    return f
endfunction

// something lands at (x, y) in t s: d within r, by kind (1 Shadow Spike, 2 fel rain)
function KJ_Mark takes unit c, real x, real y, real t, real r, real d, integer kind returns nothing
    if KJ_N >= 60 then
        return
    endif
    set KJ_PC[KJ_N] = c
    set KJ_PX[KJ_N] = x
    set KJ_PY[KJ_N] = y
    set KJ_PT[KJ_N] = t
    set KJ_PR[KJ_N] = r
    set KJ_PD[KJ_N] = d
    set KJ_PK[KJ_N] = kind
    set KJ_PF[KJ_N] = KJ_Marker(x, y, r)
    set KJ_N = KJ_N + 1
endfunction

// 0.05 s: the clock and what is falling
function KJ_Fast takes nothing returns nothing
    local integer i = 0
    set KJ_Clock = KJ_Clock + 0.05
    loop
        exitwhen i >= KJ_N
        set KJ_PT[i] = KJ_PT[i] - 0.05
        if KJ_PT[i] <= 0.0 then
            call DestroyEffect(KJ_PF[i])
            if GetUnitTypeId(KJ_PC[i]) != 0 and GetWidgetLife(KJ_PC[i]) > 0.405 then
                if KJ_PK[i] == 1 then
                    call KJ_Fx("@SPIKEFX@", KJ_PX[i], KJ_PY[i], KJ_PR[i] / 120.0)
                    call KJ_FxG("@SPIKEFX2@", KJ_PX[i], KJ_PY[i], 1.2)
                else
                    call KJ_FxG("@RAINFX@", KJ_PX[i], KJ_PY[i], 1.0)
                    call KJ_FxG("@RAINFX2@", KJ_PX[i], KJ_PY[i], 0.8)
                endif
                call KJ_Area(KJ_PC[i], KJ_PX[i], KJ_PY[i], KJ_PR[i], KJ_PD[i])
            endif
            set KJ_N = KJ_N - 1
            set KJ_PC[i] = KJ_PC[KJ_N]
            set KJ_PX[i] = KJ_PX[KJ_N]
            set KJ_PY[i] = KJ_PY[KJ_N]
            set KJ_PT[i] = KJ_PT[KJ_N]
            set KJ_PR[i] = KJ_PR[KJ_N]
            set KJ_PD[i] = KJ_PD[KJ_N]
            set KJ_PK[i] = KJ_PK[KJ_N]
            set KJ_PF[i] = KJ_PF[KJ_N]
            set KJ_PC[KJ_N] = null
            set KJ_PF[KJ_N] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- damage
function KJ_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    local unit r
    // Kil'jaeden: only Keleseth's owner (Keleseth and every unit of that player); less while the reflection lives
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(KJ_HT, GetHandleId(v), 50)
        if h == null or GetOwningPlayer(s) != GetOwningPlayer(h) then
            call BlzSetEventDamage(0.0)
        else
            set r = LoadUnitHandle(KJ_HT, GetHandleId(v), 59)
            if r != null and GetUnitTypeId(r) != 0 and GetWidgetLife(r) > 0.405 then
                call BlzSetEventDamage(GetEventDamage() * @REFL_KEEP@)
            endif
        endif
    endif
    set s = null
    set v = null
    set h = null
    set r = null
endfunction

//---------------------------------------------------------------- Kil'jaeden's attacks
// Shadow Spike: one mark under Keleseth, the others under his own soldiers near him (or around him)
function KJ_Spikes takes unit e, unit h returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(h)
    local unit u
    local integer n = 1
    local real a
    local real d
    call SetUnitAnimation(e, "spell slam")
    call QueueUnitAnimation(e, "stand")
    call KJ_Mark(e, GetUnitX(h), GetUnitY(h), @SPIKE_DELAY@, @SPIKE_R@, @SPIKE_DMG@, 1)
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @SPIKE_ARMY_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != h and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call GroupAddUnit(KJ_Pick, u)
        endif
    endloop
    loop
        exitwhen n >= @SPIKE_N@
        set u = GroupPickRandomUnit(KJ_Pick)
        if u != null then
            call GroupRemoveUnit(KJ_Pick, u)
            call KJ_Mark(e, GetUnitX(u), GetUnitY(u), @SPIKE_DELAY@, @SPIKE_R@, @SPIKE_DMG@, 1)
        else
            set a = GetRandomReal(0.0, 6.28318)
            set d = GetRandomReal(250.0, 550.0)
            call KJ_Mark(e, GetUnitX(h) + d * Cos(a), GetUnitY(h) + d * Sin(a), @SPIKE_DELAY@, @SPIKE_R@, @SPIKE_DMG@, 1)
        endif
        set n = n + 1
    endloop
    call GroupClear(KJ_Pick)
    call DestroyGroup(g)
    call KJ_Once(h, e, 1, "@L_SPIKE@")
    set g = null
    set p = null
    set u = null
endfunction

// fel rain: one bolt on Keleseth, one somewhere around him
function KJ_Rain takes unit e, unit h returns nothing
    local real a = GetRandomReal(0.0, 6.28318)
    local real d = GetRandomReal(150.0, @RAIN_SPREAD@)
    call KJ_Mark(e, GetUnitX(h), GetUnitY(h), @RAIN_DELAY@, @RAIN_R@, @RAIN_DMG@, 2)
    call KJ_Mark(e, GetUnitX(h) + d * Cos(a), GetUnitY(h) + d * Sin(a), @RAIN_DELAY@, @RAIN_R@, @RAIN_DMG@, 2)
endfunction

//---------------------------------------------------------------- the felguards and the reflection
function KJ_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(KJ_HT, GetHandleId(u), 50) == KJ_Cur then
        call GroupRemoveUnit(KJ_Adds, u)
        call FlushChildHashtable(KJ_HT, GetHandleId(u))
        call KJ_Fx("@PORTALFX@", GetUnitX(u), GetUnitY(u), 0.8)
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function KJ_ClearAdds takes unit h returns nothing
    set KJ_Cur = h
    call ForGroup(KJ_Adds, function KJ_ClearEach)
    set KJ_Cur = null
endfunction

function KJ_Join takes unit n, unit h, real life returns nothing
    call SaveUnitHandle(KJ_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(KJ_Adds, n)
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', life)
    call IssuePointOrder(n, "attack", GetUnitX(h), GetUnitY(h))
endfunction

function KJ_Felguards takes unit e, unit h returns nothing
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e)) + GetRandomReal(-1.2, 1.2)
    local real px = GetUnitX(e) + 300.0 * Cos(a)
    local real py = GetUnitY(e) + 300.0 * Sin(a)
    local integer i = 0
    local unit n
    call KJ_Fx("@PORTALFX@", px, py, 1.6)
    loop
        exitwhen i >= @FELG_N@
        set n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@FELG@', px + 120.0 * Cos(i * 2.094), py + 120.0 * Sin(i * 2.094), bj_RADTODEG * a)
        call KJ_Join(n, h, @FELG_LIFE@)
        set i = i + 1
    endloop
    call KJ_Once(h, e, 2, "@L_FELG@")
    set n = null
endfunction

function KJ_Reflect takes unit e, unit h returns nothing
    local real a = GetRandomReal(0.0, 6.28318)
    local real x = GetUnitX(h) + 350.0 * Cos(a)
    local real y = GetUnitY(h) + 350.0 * Sin(a)
    local unit r = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@REFL@', x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
    call SetUnitVertexColor(r, 120, 255, 120, 190)
    call SaveUnitHandle(KJ_HT, GetHandleId(e), 59, r)
    call KJ_Join(r, h, @REFL_LIFE@)
    call KJ_Fx("@REFLFX@", GetUnitX(r), GetUnitY(r), 1.5)
    call KJ_SayB(e, "@L_REFL@")
    call Msg("|cff60ff40A Sinister Reflection|r of Keleseth steps out of the shadows. While it lives, Kil'jaeden takes only half the damage.")
    set r = null
endfunction

function KJ_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(KJ_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(KJ_Adds, u)
        call FlushChildHashtable(KJ_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- the trial
function KJ_Spot takes unit h, real d returns location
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

function KJ_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = KJ_Spot(h, 650.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveInteger(KJ_HT, k, 0, 2)
    call SaveReal(KJ_HT, k, 3, 0.0)
    call SaveInteger(KJ_HT, k, 4, 0)
    call SaveInteger(KJ_HT, k, 5, 0)
    call SaveUnitHandle(KJ_HT, k, 2, e)
    call SaveUnitHandle(KJ_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(KJ_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call KJ_Fx("@PORTALFX@", GetLocationX(l), GetLocationY(l), 2.5)
    call KJ_FxG("@RAINFX2@", GetLocationX(l), GetLocationY(l), 1.5)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cff60ff40Kil'jaeden|r comes for " + GetPlayerName(GetOwningPlayer(h)) + "'s Keleseth. Keleseth and his army can wound him; nobody else.")
    if again then
        call KJ_SayB(e, "@L_RETURN@")
    else
        call KJ_SayB(e, "@L_COME@")
    endif
    call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function KJ_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(KJ_HT, k, 2)
    call KJ_SayW("@L_WITHDRAW@")
    call KJ_ClearAdds(h)
    if e != null and GetUnitTypeId(e) != 0 then
        call KJ_Fx("@PORTALFX@", GetUnitX(e), GetUnitY(e), 2.0)
        call FlushChildHashtable(KJ_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(KJ_HT, k, 2)
    call SaveInteger(KJ_HT, k, 0, 3)
    call SaveReal(KJ_HT, k, 1, @REST@)
    call Msg("|cff60ff40Kil'jaeden leaves|r (" + why + "). He comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Keleseth in @REST_I@ seconds.")
    set e = null
endfunction

function KJ_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(KJ_HT, k, 0, 4)
    call SaveReal(KJ_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call KJ_Fx("@PORTALFX@", GetUnitX(h), GetUnitY(h), 2.0)
    call KJ_FxG("@RAINFX2@", GetUnitX(h), GetUnitY(h), 1.5)
    call DestroyEffect(AddSpecialEffectTarget("@RISEFX@", h, "origin"))
endfunction

function KJ_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(KJ_HT, k, 0, 5)
    set KJ_Won[GetPlayerId(GetOwningPlayer(h))] = true
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(KJ_HT, k, 12) == null then
        call SaveEffectHandle(KJ_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "overhead"))
    endif
    call KJ_FxG("@RAINFX2@", GetUnitX(h), GetUnitY(h), 2.0)
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call KJ_SayH(h, "@L_ASCEND@")
    call Msg("|cff60ff40Kil'jaeden is defeated!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Keleseth is the |cff80ff60Fel Prince|r: the Skull of Gul'dan takes up to @SK_ALL@ soldiers and its demons live @SK_DUR2_I@ seconds, and he holds the Sigil of Kil'jaeden (Fel Flame +@TR_FF_PCT@%).")
    set it = null
endfunction

function KJ_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(KJ_HT, GetHandleId(e), 50)
    call KJ_SayW("@L_FALL@")
    call KJ_FxG("@RAINFX2@", GetUnitX(e), GetUnitY(e), 2.5)
    call FlushChildHashtable(KJ_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 and LoadInteger(KJ_HT, GetHandleId(h), 0) == 2 then
        call KJ_ClearAdds(h)
        call RemoveSavedHandle(KJ_HT, GetHandleId(h), 2)
        if GetWidgetLife(h) > 0.405 then
            call KJ_Ceremony(h)
        else
            call SaveInteger(KJ_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function KJ_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(KJ_HT, k, 4) + 1
    local unit e = LoadUnitHandle(KJ_HT, k, 2)
    local integer ke
    local integer s
    local integer ph
    local real life
    call SaveInteger(KJ_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        set e = null
        return
    endif
    set ke = GetHandleId(e)
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(KJ_HT, k, 3, 0.0)
    else
        call SaveReal(KJ_HT, k, 3, LoadReal(KJ_HT, k, 3) + 0.25)
        if LoadReal(KJ_HT, k, 3) >= @FAR_TIME@ then
            call KJ_Withdraw(h, "Keleseth fled")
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
    set ph = LoadInteger(KJ_HT, ke, 51)
    // the Sinister Reflection
    if BlzBitAnd(ph, 1) == 0 and life <= @REFL_AT@ then
        set ph = ph + 1
        call SaveInteger(KJ_HT, ke, 51, ph)
        call KJ_Reflect(e, h)
    endif
    // the last quarter: fel rain
    if BlzBitAnd(ph, 2) == 0 and life <= @RAIN_AT@ then
        set ph = ph + 2
        call SaveInteger(KJ_HT, ke, 51, ph)
        call KJ_SayB(e, "@L_LAST@")
    endif
    if BlzBitAnd(ph, 2) != 0 and ModuloInteger(s, @RAIN_EVERY@) == 0 then
        call KJ_Rain(e, h)
    endif
    // the felguards
    if ModuloInteger(s + @FELG_OFFSET@, @FELG_EVERY@) == 0 then
        call KJ_Felguards(e, h)
    endif
    // Shadow Spike
    if ModuloInteger(s + @SPIKE_OFFSET@, @SPIKE_EVERY@) == 0 then
        call KJ_Spikes(e, h)
    endif
    if ModuloInteger(s, 2) == 0 and GetUnitCurrentOrder(e) == 0 then
        call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Keleseth
function KJ_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(KJ_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local real t
    if st == 1 or st == 3 then
        set t = LoadReal(KJ_HT, k, 1) - 0.25
        call SaveReal(KJ_HT, k, 1, t)
        if t <= 0.0 and alive then
            call KJ_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call KJ_Withdraw(h, "Keleseth fell")
        else
            call KJ_Fight(h)
        endif
    elseif st == 4 then
        set t = LoadReal(KJ_HT, k, 1) - 0.25
        call SaveReal(KJ_HT, k, 1, t)
        if t <= 0.0 then
            call KJ_Ascend(h)
        endif
    elseif st == 6 and alive then
        call KJ_Ceremony(h)
    endif
    set h = null
endfunction

function KJ_Tick takes nothing returns nothing
    set KJ_Ticks = KJ_Ticks + 1
    call ForGroup(KJ_G, function KJ_HeroEach)
    if ModuloInteger(KJ_Ticks, 4) == 0 then
        call ForGroup(KJ_Adds, function KJ_AddEach)
    endif
endfunction

function KJ_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(KJ_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(KJ_HT, GetHandleId(h), 0, 1)
        call SaveReal(KJ_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff60ff40Kil'jaeden:|r \"@L_WARN@\"|n|cff60ff40In @WARN_I@ seconds Kil'jaeden comes for Keleseth. Keleseth and his army can wound him; nobody else.|r")
    endif
    set h = null
endfunction

function KJ_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, KJ_G) then
        call GroupAddUnit(KJ_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set KJ_TestP first
function KJ_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(KJ_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == KJ_TestP and GetWidgetLife(h) > 0.405 then
        if KJ_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call KJ_Start(h, false)
        elseif KJ_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call KJ_Withdraw(h, "test")
            endif
            call KJ_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function KJ_TestTrial takes nothing returns nothing
    set KJ_TestMode = 1
    call ForGroup(KJ_G, function KJ_TestEach)
endfunction

function KJ_TestAscend takes nothing returns nothing
    set KJ_TestMode = 2
    call ForGroup(KJ_G, function KJ_TestEach)
endfunction

function KJ_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set KJ_HT = InitHashtable()
    set KJ_G = CreateGroup()
    set KJ_Adds = CreateGroup()
    set KJ_Pick = CreateGroup()
    set KJ_Loc = Location(0.0, 0.0)
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function KJ_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function KJ_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function KJ_OnLevel)
    set KJ_TrgBoss = CreateTrigger()
    call TriggerAddAction(KJ_TrgBoss, function KJ_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function KJ_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function KJ_Fast)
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
        '@HERO@': HERO, '@BOSS@': BOSS, '@FELG@': FELG, '@REFL@': REFL, '@TROPHY@': TROPHY,
        '@WON_NAME@': WON_NAME,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@SPIKE_EVERY@': str(SPIKE_EVERY), '@SPIKE_OFFSET@': str(SPIKE_OFFSET), '@SPIKE_N@': str(SPIKE_N),
        '@SPIKE_DELAY@': '%.2f' % SPIKE_DELAY, '@SPIKE_R@': '%.1f' % SPIKE_R, '@SPIKE_DMG@': '%.1f' % SPIKE_DMG,
        '@SPIKE_ARMY_R@': '%.1f' % SPIKE_ARMY_R,
        '@FELG_EVERY@': str(FELG_EVERY), '@FELG_OFFSET@': str(FELG_OFFSET), '@FELG_N@': str(FELG_N),
        '@FELG_LIFE@': '%.1f' % FELG_LIFE,
        '@REFL_AT@': '%.2f' % REFL_AT, '@REFL_LIFE@': '%.1f' % REFL_LIFE, '@REFL_KEEP@': '%.2f' % REFL_KEEP,
        '@RAIN_AT@': '%.2f' % RAIN_AT, '@RAIN_EVERY@': str(RAIN_EVERY), '@RAIN_DELAY@': '%.2f' % RAIN_DELAY,
        '@RAIN_R@': '%.1f' % RAIN_R, '@RAIN_DMG@': '%.1f' % RAIN_DMG, '@RAIN_SPREAD@': '%.1f' % RAIN_SPREAD,
        '@SK_ALL@': str(SK_N + SK_MORE), '@SK_DUR2_I@': '%d' % SK_DUR2, '@TR_FF_PCT@': '%d' % round(TR_FF * 100),
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@SPIKEFX@': _fx('Abilities', 'Spells', 'Undead', 'Impale', 'ImpaleMissTarget.mdl'),
        '@SPIKEFX2@': _fx('Abilities', 'Spells', 'Demon', 'DemonBoltImpact', 'DemonBoltImpact.mdl'),
        '@RAINFX@': _fx('Abilities', 'Spells', 'Demon', 'RainOfFire', 'RainOfFireTarget.mdl'),
        '@RAINFX2@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@PORTALFX@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@REFLFX@': _fx('Abilities', 'Spells', 'Undead', 'Darksummoning', 'DarkSummonTarget.mdl'),
        '@RISEFX@': _fx('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl'),
        '@WONFX@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomTarget.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
