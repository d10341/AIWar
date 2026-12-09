"""Anayel's level-10 trial (hero upgrade batch 6a, 2026-12-09): Maiev Shadowsong and the Watchers.
heroes3.py keeps Anayel's kit (the Blademistress, H0BM); this module only adds the trial, the won form and the trophy,
and is wired in by heroes3 (w3a / units / GLOBALS / jass, MV_Init after DK_Init).  The hooks inside her kit (the
Mastery cap, Slash Strike's echo) stay in heroes3 and read the ids from here.

Lore: Anayel left the Temple of Elune to walk her own path; Maiev Shadowsong will not let a blade of that skill go
unwatched.  A duel: only Anayel can hurt Maiev (a computer player: any of its units); anyone may cut down the
Watchers.  After a WARN s warning Maiev (n1V1) comes:
  Fan of Knives  every FAN_EVERY s: FAN_DMG to enemies within FAN_R of her
  Shadow Strike  from STRIKE_AT of her life, every STRIKE_EVERY s: she blinks behind Anayel - STRIKE_DMG and poison
                 (POISON_DPS a second for POISON_T s)
  the Watchers   at WATCH_AT: WATCHERS Watchers (n1V2) join her
  Vengeance      at VENG_AT: the Spirit of Vengeance (n1V3) rises, Maiev attacks VENG_AS x faster for VENG_DMG x
                 damage and vaults over Anayel every VAULT_EVERY s (VAULT_DMG within VAULT_R where she lands, stun)
Maiev does not die: the blow that would kill her makes her yield.  If Anayel dies or runs more than FAR_R from Maiev
for FAR_TIME s, the Watchers withdraw and come back REST s later.
Win: Elune's light - Anayel, Blade of Elune (Weapon Master A0B7 in heroes3: Mastery up to MASTERY2, Moonblade Storm
lasts STORM_T2 s) and the Umbra Crescent (I1V1, as strong as the Font of Power): +TR_AGI agility, +TR_HP life,
+TR_ARM armor, +TR_ASK attack speed, TR_LSK life steal, +TR_MS speed; Slash Strike deals TR_Q more and echoes on
TR_BOUNCE more enemies within TR_BR.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, DUMMY = 'H0BM', 'h0N0'                  # heroes3.BLADE / DUMMY (asserted there)
WEAPON1, WEAPON2, STORM = 'A0B5', 'A0B7', 'A0B4'   # Weapon Master, its won form (heroes3), Moonblade Storm
STUN = 'A0B8'
TR_AGI_A, TR_HP_A, TR_ARM_A, TR_AS_A, TR_LS_A, TR_MS_A = 'A0BA', 'A0BB', 'A0BC', 'A0BD', 'A0BE', 'A0BF'
BOSS, WATCHER, SPIRIT, TROPHY = 'n1V1', 'n1V2', 'n1V3', 'I1V1'

WARN, REST, FAR_R, FAR_TIME, ADD_LIFE = 10.0, 120.0, 2500.0, 15.0, 90.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_MS, BOSS_SCALE = 10000, 6, (75, 95), 1.5, 320, 1.3
FAN_EVERY, FAN_OFFSET, FAN_DMG, FAN_R = 7, 2, 180.0, 400.0
STRIKE_AT, STRIKE_EVERY, STRIKE_DMG, POISON_DPS, POISON_T = 0.75, 12, 150.0, 25.0, 8.0
WATCH_AT, WATCHERS = 0.50, 3
VENG_AT, VENG_AS, VENG_DMG = 0.25, 1.3, 1.2
VAULT_EVERY, VAULT_DMG, VAULT_R, VAULT_STUN = 10, 200.0, 250.0, 1.0
# (id, base, name, model, scale, (r, g, b), hp, armor, (lo, hi), cooldown, range, speed, level, sound, icon)
ADDS = [(WATCHER, 'hfoo', 'Watcher', B1.join(('units', 'nightelf', 'HeroWarden', 'HeroWarden.mdl')), 0.85,
         (160, 170, 210), 900, 3, (26, 32), 1.35, 100, 300, 5, 'HeroWarden', 'BTNHeroWarden.blp'),
        (SPIRIT, 'espv', 'Spirit of Vengeance', None, 1.1, (255, 255, 255), 1600, 2, (40, 50), 1.6, 500, 300, 6,
         None, 'BTNSpiritOfVengeance.blp')]
MASTERY2, STORM_T2 = 30, 12.0
TR_AGI, TR_HP, TR_ARM, TR_ASK, TR_LSK, TR_MS = 50, 1500, 15, 0.30, 0.15, 60
TR_Q, TR_BOUNCE, TR_BR = 0.25, 2, 500.0
WON_NAME, WON_PROPER = 'Blade of Elune', 'Anayel, Blade of Elune'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'

NEW_ABILITIES = [
    (STUN, 'AHtb', 'Maiev (stun)', 1, {'Htb1': 0.0, 'adur': VAULT_STUN, 'ahdu': VAULT_STUN, 'aran': 99999.0,
                                       'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (TR_AGI_A, 'AIa1', 'Umbra Crescent (agility)', 1, {'Istr': 0, 'Iagi': TR_AGI, 'Iint': 0}),
    (TR_HP_A, 'AIlf', 'Umbra Crescent (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Umbra Crescent (armor)', 1, {'Idef': TR_ARM}),
    (TR_AS_A, 'AIsx', 'Umbra Crescent (attack speed)', 1, {'Isx1': TR_ASK}),
    (TR_LS_A, 'AIva', 'Umbra Crescent (life steal)', 1, {'Ivam': TR_LSK}),
    (TR_MS_A, 'AIms', 'Umbra Crescent (speed)', 1, {'Imvb': TR_MS}),
]


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Maiev Shadowsong'), ('utip', 3, 'Maiev Shadowsong'),
        ('ides', 3, 'Warden of the Watchers. She comes for Anayel at level 10.'),
        ('uico', 3, P + 'BTNWarden2.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'nightelf'),
        ('umdl', 3, B1.join(('units', 'nightelf', 'Maiev', 'Maiev.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.0), ('usnd', 3, 'Maiev'),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 128), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, BOSS_MS), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    out = [('nbal', BOSS, boss)]
    for (wid, base, name, model, sc, (r, g, b), hp, arm, (wlo, whi), cd, rng, ms, lv, snd, icon) in ADDS:
        mods = [('unam', 3, name), ('utip', 3, name), ('ides', 3, 'A Watcher of Maiev Shadowsong.'),
                ('uico', 3, P + icon), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'nightelf'), ('usca', 1, sc),
                ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b),
                ('uhpm', 0, hp), ('udef', 0, arm), ('ua1b', 0, wlo - 1), ('ua1d', 0, 1), ('ua1s', 0, whi - wlo + 1),
                ('ua1c', 2, cd), ('ua1r', 0, rng), ('uacq', 2, 900.0), ('umvs', 0, ms), ('ulev', 0, lv),
                ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]
        if model:
            mods.append(('umdl', 3, model))
        if snd:
            mods.append(('usnd', 3, snd))
        out.append((base, wid, mods))
    return out


def w3t_entries():
    lines = ['+%d agility' % TR_AGI, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
             '+%d%% attack speed' % (TR_ASK * 100), '%d%% life steal' % (TR_LSK * 100), '+%d movement speed' % TR_MS,
             'Carried by Anayel: Slash Strike deals %d%% more and echoes on %d more enemies within %d'
             % (TR_Q * 100, TR_BOUNCE, TR_BR)]
    body = '|n'.join(lines)
    name = 'Umbra Crescent'
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffd0c8ff%s|r' % name), ('utip', 3, '|cffd0c8ff%s|r' % name),
        ('utub', 3, body + '|n|cffd0c8ffMaiev\'s own glaive, given to the blade she could not break.|r'),
        ('ides', 3, body), ('iabi', 3, ','.join((TR_AGI_A, TR_HP_A, TR_ARM_A, TR_AS_A, TR_LS_A, TR_MS_A))),
        ('iico', 3, P + 'BTNUpgradeMoonGlaive.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': 'Anayel Lunarblade. You left the temple to walk your own path. The Watchers do not allow such freedom.',
    'come': 'In the name of the Watchers, you will stand judgement, blademistress!',
    'return': 'Did you think the Watchers forget? I have come back for you.',
    'strike': 'From the shadows. Always from the shadows.',
    'watchers': 'Watchers, to me! Surround her!',
    'veng': 'Vengeance rises with me. You will not escape!',
    'vault': 'Nowhere to run!',
    'withdraw': 'She slipped away... The hunt is never over.',
    'yield': 'Enough! You fight with the light of Elune herself. Go, Blade of Elune - the Watchers will not hunt you again.',
    'ascend': 'Elune guides my blades. I am her blade now, and I walk my own path.',
}

GLOBALS = '''    // ---- Anayel's trial: Maiev Shadowsong (maiev.py)
    hashtable MV_HT = null
    group MV_G = null
    group MV_Adds = null
    real MV_Clock = 0.0
    unit MV_Cur = null
    player MV_TestP = null
    integer MV_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Anayel's trial: Maiev Shadowsong (maiev.py)
//  hero keys (MV_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Blade of Elune, 6 pending
//    ceremony, 7 Maiev yields), 1 state clock, 2 Maiev, 3 far clock, 4 fight ticks, 5 lines said (bits),
//    20 poisoned until, 21 the poisoner, 30 / 31 the moonlight on her blades, 32 Moonblade Storm lengthened
//  Maiev keys: 50 Anayel, 51 phases (bits: 1 strikes, 2 Watchers, 4 vengeance), 52 yielded, 53 first strike second,
//    54 first vault second;  Watcher / spirit keys: 50 Anayel
//===========================================================================
function MV_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function MV_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function MV_Fx takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call DestroyEffect(e)
    set e = null
endfunction

function MV_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function MV_SayW takes string s returns nothing
    call Msg("|cff9fe0b0Maiev Shadowsong:|r \"" + s + "\"")
endfunction

function MV_SayM takes unit u, string s returns nothing
    call MV_SayW(s)
    call MV_Float(u, s, 159, 224, 176)
endfunction

function MV_SayA takes unit u, string s returns nothing
    call Msg("|cffd0c8ffAnayel:|r \"" + s + "\"")
    call MV_Float(u, s, 208, 200, 255)
endfunction

function MV_Stun takes unit c, unit u returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, '@STUN@')
    call IssueTargetOrder(d, "thunderbolt", u)
    set d = null
endfunction

// d to every foe of c within r of (x, y); stun: Maiev's vault
function MV_Area takes unit c, real x, real y, real r, real d, boolean stun returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if MV_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if stun and GetWidgetLife(u) > 0.405 then
                call MV_Stun(c, u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- damage
function MV_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // Maiev: only Anayel (a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(MV_HT, GetHandleId(v), 50)
        if h == null or LoadInteger(MV_HT, GetHandleId(v), 52) != 0 or not (s == h or (MV_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
        endif
    endif
    set s = null
    set v = null
    set h = null
endfunction

// Maiev does not die: the killing blow makes her yield (the next tick ends the trial)
function MV_OnDamaged takes nothing returns nothing
    local unit v = BlzGetEventDamageTarget()
    local unit h
    if GetUnitTypeId(v) == '@BOSS@' and LoadInteger(MV_HT, GetHandleId(v), 52) == 0 and GetEventDamage() > 0.0 and GetEventDamage() >= GetWidgetLife(v) - 1.0 then
        call BlzSetEventDamage(0.0)
        call SaveInteger(MV_HT, GetHandleId(v), 52, 1)
        call SetUnitInvulnerable(v, true)
        call BlzPauseUnitEx(v, true)
        set h = LoadUnitHandle(MV_HT, GetHandleId(v), 50)
        if h != null and LoadInteger(MV_HT, GetHandleId(h), 0) == 2 then
            call SaveInteger(MV_HT, GetHandleId(h), 0, 7)
        endif
    endif
    set v = null
    set h = null
endfunction

//---------------------------------------------------------------- the Watchers
function MV_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(MV_HT, GetHandleId(u), 50) == MV_Cur then
        call GroupRemoveUnit(MV_Adds, u)
        call FlushChildHashtable(MV_HT, GetHandleId(u))
        call MV_Fx("@BLINKFX@", GetUnitX(u), GetUnitY(u), 1.0)
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function MV_ClearAdds takes unit h returns nothing
    set MV_Cur = h
    call ForGroup(MV_Adds, function MV_ClearEach)
endfunction

function MV_AddUnit takes unit h, integer id, real x, real y returns nothing
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
    call SaveUnitHandle(MV_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(MV_Adds, n)
    call DestroyEffect(AddSpecialEffectTarget("@ARRIVEFX@", n, "origin"))
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', @ADD_LIFE@)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function MV_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(MV_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null then
        call GroupRemoveUnit(MV_Adds, u)
        call FlushChildHashtable(MV_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- Maiev's attacks
function MV_Fan takes unit e returns nothing
    call SetUnitAnimation(e, "spell")
    call MV_Fx("@FANFX@", GetUnitX(e), GetUnitY(e), 1.6)
    call MV_Area(e, GetUnitX(e), GetUnitY(e), @FAN_R@, @FAN_DMG@, false)
endfunction

// a spot d behind u (her back), or u's own spot
function MV_Behind takes unit u, real d returns location
    local real a = GetUnitFacing(u) * bj_DEGTORAD
    local real x = GetUnitX(u) - d * Cos(a)
    local real y = GetUnitY(u) - d * Sin(a)
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(u)
        set y = GetUnitY(u)
    endif
    return Location(x, y)
endfunction

function MV_Strike takes unit e, unit h returns nothing
    local integer k = GetHandleId(h)
    local location l = MV_Behind(h, 110.0)
    call MV_Fx("@BLINKFX@", GetUnitX(e), GetUnitY(e), 1.2)
    call SetUnitX(e, GetLocationX(l))
    call SetUnitY(e, GetLocationY(l))
    call SetUnitFacing(e, bj_RADTODEG * Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e)))
    call MV_Fx("@BLINKIN@", GetUnitX(e), GetUnitY(e), 1.2)
    call SetUnitAnimation(e, "attack")
    call DestroyEffect(AddSpecialEffectTarget("@STRIKEFX@", h, "chest"))
    call UnitDamageTarget(e, h, @STRIKE_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    call SaveReal(MV_HT, k, 20, MV_Clock + @POISON_T@)
    call SaveUnitHandle(MV_HT, k, 21, e)
    call MV_Float(h, "Poisoned", 140, 220, 120)
    if BlzBitAnd(LoadInteger(MV_HT, k, 5), 1) == 0 then
        call SaveInteger(MV_HT, k, 5, LoadInteger(MV_HT, k, 5) + 1)
        call MV_SayM(e, "@L_STRIKE@")
    endif
    call IssueTargetOrder(e, "attack", h)
    call RemoveLocation(l)
    set l = null
endfunction

function MV_Watch takes unit e, unit h returns nothing
    local integer i = 0
    local real a
    loop
        exitwhen i >= @WATCHERS@
        set a = 6.2832 * i / @WATCHERS@ + 0.5
        call MV_AddUnit(h, '@WATCHER@', GetUnitX(e) + 250.0 * Cos(a), GetUnitY(e) + 250.0 * Sin(a))
        set i = i + 1
    endloop
    call MV_SayM(e, "@L_WATCHERS@")
endfunction

function MV_Vengeance takes unit e, unit h returns nothing
    call BlzSetUnitBaseDamage(e, R2I(I2R(BlzGetUnitBaseDamage(e, 0)) * @VENG_DMG@), 0)
    call BlzSetUnitAttackCooldown(e, BlzGetUnitAttackCooldown(e, 0) / @VENG_AS@, 0)
    call SetUnitVertexColor(e, 190, 255, 210, 255)
    call DestroyEffect(AddSpecialEffectTarget("@VENGFX@", e, "origin"))
    call MV_AddUnit(h, '@SPIRIT@', GetUnitX(e) + 150.0, GetUnitY(e))
    call MV_SayM(e, "@L_VENG@")
endfunction

// she leaps over Anayel and lands on the far side
function MV_Vault takes unit e, unit h returns nothing
    local integer k = GetHandleId(h)
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    local real x = GetUnitX(h) + 150.0 * Cos(a)
    local real y = GetUnitY(h) + 150.0 * Sin(a)
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h)
        set y = GetUnitY(h)
    endif
    call MV_Fx("@BLINKFX@", GetUnitX(e), GetUnitY(e), 1.2)
    call SetUnitX(e, x)
    call SetUnitY(e, y)
    call SetUnitFacing(e, a * bj_RADTODEG + 180.0)
    call SetUnitAnimation(e, "attack slam")
    call MV_Fx("@SLAMFX@", x, y, 1.3)
    call MV_Area(e, x, y, @VAULT_R@, @VAULT_DMG@, true)
    if BlzBitAnd(LoadInteger(MV_HT, k, 5), 2) == 0 then
        call SaveInteger(MV_HT, k, 5, LoadInteger(MV_HT, k, 5) + 2)
        call MV_SayM(e, "@L_VAULT@")
    endif
    call IssueTargetOrder(e, "attack", h)
endfunction

//---------------------------------------------------------------- the trial
function MV_Spot takes unit h, real d returns location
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

function MV_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = MV_Spot(h, 400.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveInteger(MV_HT, k, 0, 2)
    call SaveReal(MV_HT, k, 3, 0.0)
    call SaveInteger(MV_HT, k, 4, 0)
    call SaveInteger(MV_HT, k, 5, 0)
    call SaveUnitHandle(MV_HT, k, 2, e)
    call SaveUnitHandle(MV_HT, GetHandleId(e), 50, h)
    call RemoveGuardPosition(e)
    call MV_Fx("@BLINKIN@", GetLocationX(l), GetLocationY(l), 1.6)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cff9fe0b0Maiev Shadowsong|r hunts " + GetPlayerName(GetOwningPlayer(h)) + "'s Anayel. Only Anayel can wound Maiev.")
    if again then
        call MV_SayM(e, "@L_RETURN@")
    else
        call MV_SayM(e, "@L_COME@")
    endif
    call IssueTargetOrder(e, "attack", h)
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function MV_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(MV_HT, k, 2)
    call MV_SayW("@L_WITHDRAW@")
    if e != null and GetUnitTypeId(e) != 0 then
        call MV_Fx("@BLINKFX@", GetUnitX(e), GetUnitY(e), 1.4)
        call FlushChildHashtable(MV_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call MV_ClearAdds(h)
    call RemoveSavedHandle(MV_HT, k, 2)
    call SaveReal(MV_HT, k, 20, 0.0)
    call SaveInteger(MV_HT, k, 0, 3)
    call SaveReal(MV_HT, k, 1, @REST@)
    call Msg("|cff9fe0b0The Watchers withdraw|r (" + why + "). Maiev comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Anayel in @REST_I@ seconds.")
    set e = null
endfunction

function MV_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer i = 0
    call SaveInteger(MV_HT, k, 0, 4)
    call SaveReal(MV_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    loop
        exitwhen i >= 5
        call MV_Fx("@STARFX@", GetUnitX(h) + 160.0 * Cos(1.2566 * i), GetUnitY(h) + 160.0 * Sin(1.2566 * i), 1.0)
        set i = i + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("@MOONFX@", h, "origin"))
endfunction

// the killing blow landed: Maiev yields and leaves
function MV_Yield takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(MV_HT, k, 2)
    if e != null and GetUnitTypeId(e) != 0 then
        call MV_SayM(e, "@L_YIELD@")
        call MV_Fx("@BLINKFX@", GetUnitX(e), GetUnitY(e), 1.6)
        call FlushChildHashtable(MV_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call MV_ClearAdds(h)
    call RemoveSavedHandle(MV_HT, k, 2)
    call SaveReal(MV_HT, k, 20, 0.0)
    if GetWidgetLife(h) > 0.405 then
        call MV_Ceremony(h)
    else
        call SaveInteger(MV_HT, k, 0, 6)
    endif
    set e = null
endfunction

// her Moonblade Storm, once she is the Blade of Elune
function MV_Storm takes unit h returns nothing
    local ability a = BlzGetUnitAbility(h, '@STORM@')
    if a != null then
        call BlzSetAbilityRealLevelField(a, ABILITY_RLF_DURATION_NORMAL, 0, @STORM_T2@)
        call BlzSetAbilityRealLevelField(a, ABILITY_RLF_DURATION_HERO, 0, @STORM_T2@)
        call SaveInteger(MV_HT, GetHandleId(h), 32, 1)
    endif
    set a = null
endfunction

function MV_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(MV_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call UnitRemoveAbility(h, '@WEAPON1@')
    call UnitAddAbility(h, '@WEAPON2@')
    call UnitMakeAbilityPermanent(h, true, '@WEAPON2@')
    call MV_Storm(h)
    call BlzSetUnitName(h, "@WON_NAME@")
    call BlzSetHeroProperName(h, "@WON_PROPER@")
    call SetUnitVertexColor(h, 215, 220, 255, 255)
    if LoadEffectHandle(MV_HT, k, 30) == null then
        call SaveEffectHandle(MV_HT, k, 30, AddSpecialEffectTarget("@GLOWFX@", h, "hand,left"))
        call SaveEffectHandle(MV_HT, k, 31, AddSpecialEffectTarget("@GLOWFX@", h, "hand,right"))
    endif
    call MV_Fx("@STARFX@", GetUnitX(h), GetUnitY(h), 1.6)
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call MV_SayA(h, "@L_ASCEND@")
    call Msg("|cffd0c8ffMaiev yields!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Anayel is the |cffd0c8ffBlade of Elune|r: Mastery up to @MASTERY2@, a longer Moonblade Storm, and Maiev's Umbra Crescent.")
    set it = null
endfunction

// one tick (0.25 s) of the hunt
function MV_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(MV_HT, k, 4) + 1
    local unit e = LoadUnitHandle(MV_HT, k, 2)
    local integer ke
    local integer s
    local integer ph
    local real life
    call SaveInteger(MV_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 or LoadInteger(MV_HT, GetHandleId(e), 52) != 0 then
        set e = null
        return
    endif
    set ke = GetHandleId(e)
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(MV_HT, k, 3, 0.0)
    else
        call SaveReal(MV_HT, k, 3, LoadReal(MV_HT, k, 3) + 0.25)
        if LoadReal(MV_HT, k, 3) >= @FAR_TIME@ then
            call MV_Withdraw(h, "Anayel fled")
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
    set ph = LoadInteger(MV_HT, ke, 51)
    if ModuloInteger(s + @FAN_OFFSET@, @FAN_EVERY@) == 0 then
        call MV_Fan(e)
    endif
    if BlzBitAnd(ph, 1) == 0 and life <= @STRIKE_AT@ then
        set ph = ph + 1
        call SaveInteger(MV_HT, ke, 53, s)
        call MV_Strike(e, h)
    elseif BlzBitAnd(ph, 1) != 0 and s > LoadInteger(MV_HT, ke, 53) and ModuloInteger(s - LoadInteger(MV_HT, ke, 53), @STRIKE_EVERY@) == 0 then
        call MV_Strike(e, h)
    endif
    if BlzBitAnd(ph, 2) == 0 and life <= @WATCH_AT@ then
        set ph = ph + 2
        call MV_Watch(e, h)
    endif
    if BlzBitAnd(ph, 4) == 0 and life <= @VENG_AT@ then
        set ph = ph + 4
        call SaveInteger(MV_HT, ke, 54, s)
        call MV_Vengeance(e, h)
    elseif BlzBitAnd(ph, 4) != 0 and s > LoadInteger(MV_HT, ke, 54) and ModuloInteger(s - LoadInteger(MV_HT, ke, 54), @VAULT_EVERY@) == 0 then
        call MV_Vault(e, h)
    endif
    call SaveInteger(MV_HT, ke, 51, ph)
    if ModuloInteger(s, 2) == 0 and GetUnitCurrentOrder(e) != OrderId("attack") then
        call IssueTargetOrder(e, "attack", h)
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Anayel
function MV_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(MV_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local unit p
    local real t
    // Shadow Strike's poison
    if alive and MV_Clock < LoadReal(MV_HT, k, 20) then
        set p = LoadUnitHandle(MV_HT, k, 21)
        if p != null and GetUnitTypeId(p) != 0 and GetWidgetLife(p) > 0.405 then
            call UnitDamageTarget(p, h, @POISON_TICK@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_POISON, WEAPON_TYPE_WHOKNOWS)
        endif
    endif
    if st == 1 or st == 3 then
        set t = LoadReal(MV_HT, k, 1) - 0.25
        call SaveReal(MV_HT, k, 1, t)
        if t <= 0.0 and alive then
            call MV_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call MV_Withdraw(h, "Anayel fell")
        else
            call MV_Fight(h)
        endif
    elseif st == 7 then
        call MV_Yield(h)
    elseif st == 4 then
        set t = LoadReal(MV_HT, k, 1) - 0.25
        call SaveReal(MV_HT, k, 1, t)
        if t <= 0.0 then
            call MV_Ascend(h)
        endif
    elseif st == 5 then
        if LoadInteger(MV_HT, k, 32) == 0 then
            call MV_Storm(h)
        endif
    elseif st == 6 and alive then
        call MV_Ceremony(h)
    endif
    set h = null
    set p = null
endfunction

function MV_Tick takes nothing returns nothing
    set MV_Clock = MV_Clock + 0.25
    call ForGroup(MV_G, function MV_HeroEach)
    call ForGroup(MV_Adds, function MV_AddEach)
endfunction

function MV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(MV_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(MV_HT, GetHandleId(h), 0, 1)
        call SaveReal(MV_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff9fe0b0Maiev Shadowsong:|r \"@L_WARN@\"|n|cff9fe0b0In @WARN_I@ seconds Maiev comes for Anayel. Only Anayel can wound Maiev.|r")
    endif
    set h = null
endfunction

function MV_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, MV_G) then
        call GroupAddUnit(MV_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set MV_TestP first
function MV_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(MV_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == MV_TestP and GetWidgetLife(h) > 0.405 then
        if MV_TestMode == 1 and st != 2 and st != 4 and st != 5 and st != 7 then
            call MV_Start(h, false)
        elseif MV_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 or st == 7 then
                call MV_Withdraw(h, "test")
            endif
            call MV_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function MV_TestTrial takes nothing returns nothing
    set MV_TestMode = 1
    call ForGroup(MV_G, function MV_TestEach)
endfunction

function MV_TestAscend takes nothing returns nothing
    set MV_TestMode = 2
    call ForGroup(MV_G, function MV_TestEach)
endfunction

function MV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set MV_HT = InitHashtable()
    set MV_G = CreateGroup()
    set MV_Adds = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function MV_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function MV_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function MV_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function MV_OnLevel)
    call TimerStart(CreateTimer(), 0.25, true, function MV_Tick)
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
    rep = {
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@BOSS@': BOSS, '@WATCHER@': WATCHER, '@SPIRIT@': SPIRIT,
        '@TROPHY@': TROPHY, '@STUN@': STUN, '@WEAPON1@': WEAPON1, '@WEAPON2@': WEAPON2, '@STORM@': STORM,
        '@WON_NAME@': WON_NAME, '@WON_PROPER@': WON_PROPER, '@MASTERY2@': str(MASTERY2),
        '@STORM_T2@': '%.1f' % STORM_T2,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME, '@ADD_LIFE@': '%.1f' % ADD_LIFE,
        '@FAN_EVERY@': str(FAN_EVERY), '@FAN_OFFSET@': str(FAN_OFFSET), '@FAN_DMG@': '%.1f' % FAN_DMG,
        '@FAN_R@': '%.1f' % FAN_R,
        '@STRIKE_AT@': '%.2f' % STRIKE_AT, '@STRIKE_EVERY@': str(STRIKE_EVERY), '@STRIKE_DMG@': '%.1f' % STRIKE_DMG,
        '@POISON_T@': '%.1f' % POISON_T, '@POISON_TICK@': '%.2f' % (POISON_DPS * 0.25),
        '@WATCH_AT@': '%.2f' % WATCH_AT, '@WATCHERS@': str(WATCHERS),
        '@VENG_AT@': '%.2f' % VENG_AT, '@VENG_AS@': '%.2f' % VENG_AS, '@VENG_DMG@': '%.2f' % VENG_DMG,
        '@VAULT_EVERY@': str(VAULT_EVERY), '@VAULT_DMG@': '%.1f' % VAULT_DMG, '@VAULT_R@': '%.1f' % VAULT_R,
        '@FANFX@': _fx('Abilities', 'Spells', 'NightElf', 'FanOfKnives', 'FanOfKnivesCaster.mdl'),
        '@BLINKFX@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl'),
        '@BLINKIN@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkTarget.mdl'),
        '@ARRIVEFX@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkTarget.mdl'),
        '@STRIKEFX@': _fx('Abilities', 'Spells', 'NightElf', 'shadowstrike', 'shadowstrikemissile.mdl'),
        '@VENGFX@': _fx('Abilities', 'Spells', 'NightElf', 'SpiritOfVengeance', 'SpiritOfVengeanceBirthMissile.mdl'),
        '@SLAMFX@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@STARFX@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
        '@MOONFX@': _fx('Abilities', 'Spells', 'NightElf', 'MoonWell', 'MoonWellCasterArt.mdl'),
        '@GLOWFX@': _fx('Abilities', 'Weapons', 'MoonPriestessMissile', 'MoonPriestessMissile.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
