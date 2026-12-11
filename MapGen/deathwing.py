"""The two Aspects' level-10 trials (2026-12-11; was Alexstrasza's Deathwing at Grim Batol, hero upgrade batch 6b):
Alexstrasza (heroes12.py) meets Deathwing and Deathwing (heroes13.py) meets Alexstrasza.  The user: 'the two heroes
are each other's trial, and both the trial and the AI use and show the full kit of both heroes'.
heroes12 / heroes13 keep the kits (Alexstrasza's Soul Bond reads AX_Queen[player] for the bigger cap, Deathwing's
Blood Covenant reads NX_Aspect[player] for the cheaper pact); this module only adds the trials, the won titles and the trophies, and is wired in by heroes12 (w3a / GLOBALS / jass,
DW_Init after AX_Init and NX_Init).

An army trial: the challenger and every unit of its owner (souls or sins first of all) can hurt the boss; nobody
else can.  After a WARN s warning the other Aspect lands next to the challenger: the real hero (H0DW for Alexstrasza,
H0AL for Deathwing) at level BOSS_LEVEL, owned by Neutral Hostile, every soul or sin at its last rank (AX_Full /
NX_Full), BOSS_* more life, armor, damage, mana and mana regeneration, the won title of its own trial (4 souls in
her bond / half the blood for his pacts), and the computer's AI of its hero module: Alexstrasza calls her souls,
Deathwing binds one sin at a time (Pride as soon as the challenger is near) and casts his own skills; both make their
army cast its spells, take the dragon form when enemies gather (dragonform.py / blackdragon.py, three enemy points
are enough) and, from BIND_AT of their life, Alexstrasza's Soul Binder (the AIW layer, sb_code.j - her whole army
bound to her, sharing the hits she takes) or Deathwing's Destroyer Unbound (heroes13.py).  Every second its army near
it (HERD_R) is sent on the challenger and kept out of sleep.
If the challenger dies or runs more than FAR_R from the boss for FAR_TIME s, the boss leaves with its army and comes
back REST s later.
Win - Alexstrasza: Queen of Dragons (AX_Queen: the Soul Bond holds CAP2 souls, Dragon Form) and the Ruby Heart of the
Dragonqueen (I1K1: +TR_INT intelligence, +TR_HP life, +TR_ARM armor, her souls SOUL_BONUS more life and damage).
Win - Deathwing: Aspect of Death (NX_Aspect: his pacts of blood cost half, Black Dragon) and the Demon Soul (I1K2: +TR2_STR strength,
+TR_HP life, +TR_ARM armor, his sins SOUL_BONUS more life and damage).
Untested in game: every part of the new trials.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, HERO2, DUMMY = 'H0AL', 'H0DW', 'h0H0'      # heroes12.HERO, heroes13.HERO, heroes6.DUMMY (asserted there)
TR_INT_A, TR_HP_A, TR_ARM_A, STUN = 'A3Q1', 'A3Q2', 'A3Q3', 'A3Q4'
B_HP_A, B_ARM_A, B_DMG_A, B_MANA_A, B_REG_A = 'A3Q5', 'A3Q6', 'A3Q7', 'A3Q8', 'A3Q9'
TR2_STR_A, TR2_HP_A, TR2_ARM_A = 'A7Q1', 'A7Q2', 'A7Q3'
TROPHY, TROPHY2 = 'I1K1', 'I1K2'
CAP2 = 4

WARN, REST, FAR_R, FAR_TIME, HERD_R = 10.0, 120.0, 2500.0, 15.0, 2500.0
BOSS_LEVEL, BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_MANA, BOSS_REG = 10, 3000, 6, 30, 300, 1.0
BIND_AT = 0.5                    # the boss's Soul Binder / Destroyer Unbound from this much of its life
TR_INT, TR2_STR, TR_HP, TR_ARM, SOUL_BONUS = 50, 50, 1500, 15, 0.25
WON_NAME = 'Queen of Dragons'
WON_NAME2 = 'Aspect of Death'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'

NEW_ABILITIES = [
    # the stun of both dragons' W (dragonform.py / blackdragon.py, cast by a dummy: DW_Cast)
    (STUN, 'AHtb', 'Wing Buffet (stun)', 1, {'Htb1': 0.0, 'adur': 1.0, 'ahdu': 0.5, 'aran': 99999.0, 'amcs': 0,
                                             'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (TR_INT_A, 'AIa1', 'Ruby Heart (intelligence)', 1, {'Istr': 0, 'Iagi': 0, 'Iint': TR_INT}),
    (TR_HP_A, 'AIlf', 'Ruby Heart (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Ruby Heart (armor)', 1, {'Idef': TR_ARM}),
    (TR2_STR_A, 'AIa1', 'Demon Soul (strength)', 1, {'Istr': TR2_STR, 'Iagi': 0, 'Iint': 0}),
    (TR2_HP_A, 'AIlf', 'Demon Soul (life)', 1, {'Ilif': TR_HP}),
    (TR2_ARM_A, 'AId1', 'Demon Soul (armor)', 1, {'Idef': TR_ARM}),
    # the boss of a trial: unit abilities (permanent, kept through its dragon form)
    (B_HP_A, 'AIlf', 'Aspect (life)', 1, {'Ilif': BOSS_HP}),
    (B_ARM_A, 'AId1', 'Aspect (armor)', 1, {'Idef': BOSS_ARM}),
    (B_DMG_A, 'AItg', 'Aspect (damage)', 1, {'Iatt': BOSS_DMG}),
    (B_MANA_A, 'AImb', 'Aspect (mana)', 1, {'Iman': BOSS_MANA}),
    (B_REG_A, 'AIrm', 'Aspect (mana regeneration)', 1, {'Imrp': BOSS_REG}),
]


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def _trophy(iid, name, color, lines, lore, abil, icon):
    body = '|n'.join(lines)
    return ('ofro', iid, [
        ('unam', 3, '|cff%s%s|r' % (color, name)), ('utip', 3, '|cff%s%s|r' % (color, name)),
        ('utub', 3, body + '|n|cff%s%s|r' % (color, lore)), ('ides', 3, body),
        ('iabi', 3, ','.join(abil)), ('iico', 3, P + icon),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])


def w3t_entries():
    pct = SOUL_BONUS * 100
    return [
        _trophy(TROPHY, 'Ruby Heart of the Dragonqueen', 'ff6040',
                ['+%d intelligence' % TR_INT, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
                 'Carried by Alexstrasza: every soul of hers has %d%% more hit points and deals %d%% more damage'
                 % (pct, pct)],
                'The burning heart of the red flight, taken back from the Destroyer.',
                (TR_INT_A, TR_HP_A, TR_ARM_A), 'BTNGem.blp'),
        _trophy(TROPHY2, 'Demon Soul', '9070ff',
                ['+%d strength' % TR2_STR, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
                 'Carried by Deathwing: every sin of his has %d%% more hit points and deals %d%% more damage'
                 % (pct, pct)],
                'The Dragon Soul, the disc that drank the might of every flight - torn from the Life-Binder.',
                (TR2_STR_A, TR2_HP_A, TR2_ARM_A), 'BTNSoulGem.blp'),
    ]


def units():
    """the trials have no units of their own any more (the bosses are the heroes themselves)"""
    return []


# the boss speaks: LINES = Deathwing (Alexstrasza's trial), LINES2 = Alexstrasza (Deathwing's trial); 'ascend' is
# said by the winner
KEYS = ['warn', 'come', 'return', 'bind', 'dragon', 'withdraw', 'fall', 'ascend']
LINES = {
    'warn': 'Life-Binder... I have waited an age to break the queen of the red. Soon, sister.',
    'come': 'I am Deathwing, the Destroyer! Your souls will burn with you, Life-Binder!',
    'return': 'You return to the fire? Then burn twice.',
    'bind': 'Enough! Behold the Destroyer - unbound!',
    'dragon': 'Behold the Aspect of Death in his true shape!',
    'withdraw': 'Run, Life-Binder. Grim Batol will wait for your ashes.',
    'fall': 'This... is not... the end...',
    'ascend': 'The black flight is broken. Every soul under the sky will rise at my call.',
}
LINES2 = {
    'warn': 'Neltharion... I can feel the Old Gods whispering in your blood. I will burn them out of this world.',
    'come': 'I am Alexstrasza, the Life-Binder! Every soul of this world stands against you, Destroyer!',
    'return': 'Back again? Life does not tire, Neltharion.',
    'bind': 'Souls of fire and water, of life and death, of shadow, storm and void - bind yourselves to me!',
    'dragon': 'Then face the Queen of Dragons as she truly is!',
    'withdraw': 'Flee, Destroyer. Life will find you again.',
    'fall': 'Life... always... endures...',
    'ascend': 'The Life-Binder is ash. Every sin under the sky now answers to the Aspect of Death.',
}

GLOBALS = '''    // ---- the Aspects' trials: Deathwing for Alexstrasza, Alexstrasza for Deathwing (deathwing.py)
    hashtable DW_HT = null
    group DW_G = null
    group DW_Adds = null
    group DW_Ruby = null
    trigger DW_TrgBoss = null
    unit DW_Cur = null
    integer DW_Ticks = 0
    player DW_TestP = null
    integer DW_TestMode = 0
    integer DW_TestKind = 0
'''

JASS = r'''//===========================================================================
//  The Aspects' trials (deathwing.py): at level 10 Alexstrasza meets Deathwing and Deathwing meets Alexstrasza - the
//  other Aspect as a level-@LEVEL@ hero of Neutral Hostile with its whole kit (heroes12 AX_ / heroes13 NX_ code: every
//  soul or sin at its last rank, the computer's AI, its dragon form, its Soul Binder / Destroyer Unbound from @BIND_PCT@%)
//  hero keys (DW_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 won, 6 pending ceremony),
//    1 state clock, 2 the boss, 3 far clock, 4 fight ticks, 5 lines said (bits), 12 the won effect
//  boss keys: 49 true (a trial's boss), 50 the challenger.  Its army (DW_Adds): 50 the challenger
//===========================================================================
function DW_IsSoul takes integer id returns boolean
    return @ISSOUL@
endfunction

function DW_IsSin takes integer id returns boolean
    return @ISSIN@
endfunction

// a unit of a trial boss's army: a soul or a sin of any rank, a ghoul, a raised skeleton
function DW_IsArmy takes integer id returns boolean
    return AX_IsAnySoul(id) or NX_IsAnySoul(id) or id == '@GHOUL@' or id == '@GHOUL2@' or id == 'uske'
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

// line n (@KEYS_DOC@) of the boss: alex = Alexstrasza is the boss (Deathwing's trial)
@LINEFN@
// an Aspect speaks (the boss, or the winner)
function DW_Say takes unit u, string s returns nothing
    if AX_IsAlex(u) then
        call Msg("|cffff6040Alexstrasza:|r \"" + s + "\"")
        call DW_Float(u, s, 255, 96, 64)
    else
        call Msg("|cff9070ffDeathwing:|r \"" + s + "\"")
        call DW_Float(u, s, 160, 112, 255)
    endif
endfunction

// says a line of the boss once per fight (bit of hero key 5)
function DW_Once takes unit h, unit e, integer bit, integer n returns nothing
    local integer k = GetHandleId(h)
    if BlzBitAnd(LoadInteger(DW_HT, k, 5), bit) == 0 then
        call SaveInteger(DW_HT, k, 5, LoadInteger(DW_HT, k, 5) + bit)
        call DW_Say(e, DW_Line(AX_IsAlex(e), n))
    endif
endfunction

// a spell of a dummy on u (the dragons' stun: dragonform.py / blackdragon.py)
function DW_Cast takes player p, unit u, integer abil, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

//---------------------------------------------------------------- damage
function DW_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // a trial's boss: only its challenger's owner (the hero, its souls or sins and every unit of that player)
    if LoadBoolean(DW_HT, GetHandleId(v), 49) then
        set h = LoadUnitHandle(DW_HT, GetHandleId(v), 50)
        if h == null or GetOwningPlayer(s) != GetOwningPlayer(h) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
    endif
    // the Ruby Heart / the Demon Soul: the souls or sins of their bearer deal more
    if IsUnitInGroup(s, DW_Ruby) then
        call BlzSetEventDamage(GetEventDamage() * (1.0 + @SOUL_BONUS@))
    endif
    set s = null
    set v = null
    set h = null
endfunction

//---------------------------------------------------------------- the trophies: the souls or sins grow (every second)
function DW_RubyHero takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer kind = 0
    local group g
    local unit u
    local integer id
    local integer m
    local real f
    if GetWidgetLife(h) > 0.405 then
        if AX_IsAlex(h) and UnitHasItemOfTypeBJ(h, '@TROPHY@') then
            set kind = 1
        elseif NX_IsWing(h) and UnitHasItemOfTypeBJ(h, '@TROPHY2@') then
            set kind = 2
        endif
    endif
    if kind > 0 then
        set g = CreateGroup()
        call GroupEnumUnitsOfPlayer(g, GetOwningPlayer(h), null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            set id = GetUnitTypeId(u)
            if ((kind == 1 and DW_IsSoul(id)) or (kind == 2 and DW_IsSin(id))) and GetWidgetLife(u) > 0.405 and not IsUnitInGroup(u, DW_Ruby) then
                set m = BlzGetUnitMaxHP(u)
                set f = GetWidgetLife(u) / I2R(m)
                call BlzSetUnitMaxHP(u, R2I(m * (1.0 + @SOUL_BONUS@)))
                call SetWidgetLife(u, f * BlzGetUnitMaxHP(u))
                call GroupAddUnit(DW_Ruby, u)
                if kind == 1 then
                    call DestroyEffect(AddSpecialEffectTarget("@RUBYFX@", u, "origin"))
                else
                    call DestroyEffect(AddSpecialEffectTarget("@DEMONFX@", u, "origin"))
                endif
            endif
        endloop
        call DestroyGroup(g)
    endif
    set h = null
    set g = null
    set u = null
endfunction

function DW_RubyClean takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
        call GroupRemoveUnit(DW_Ruby, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the boss's army
// every unit of the boss's army near it (its souls or sins, bound or not, their ghouls and skeletons) joins DW_Adds:
// no guard post, no sleep, sent on the challenger
function DW_Herd takes unit e, unit h returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(e)
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(e), GetUnitY(e), @HERD_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != e and GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitInGroup(u, DW_Adds) and DW_IsArmy(GetUnitTypeId(u)) then
            call SaveUnitHandle(DW_HT, GetHandleId(u), 50, h)
            call GroupAddUnit(DW_Adds, u)
            call RemoveGuardPosition(u)
            call UnitAddSleep(u, false)
            call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function DW_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(DW_HT, GetHandleId(u), 50)
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(DW_Adds, u)
        call FlushChildHashtable(DW_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set u = null
    set h = null
endfunction

function DW_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(DW_HT, GetHandleId(u), 50) == DW_Cur then
        call GroupRemoveUnit(DW_Adds, u)
        call FlushChildHashtable(DW_HT, GetHandleId(u))
        if GetWidgetLife(u) > 0.405 then
            call DW_Fx("@LEAVEFX@", GetUnitX(u), GetUnitY(u), 1.0)
        endif
        call RemoveUnit(u)
    endif
    set u = null
endfunction

// the boss's army goes with it (e = the boss, or null)
function DW_ClearAdds takes unit h, unit e returns nothing
    local unit c = null
    if e != null and GetUnitTypeId(e) != 0 then
        call DW_Herd(e, h)
        // her bound Al'Akir (re-made 30 s after it falls) or the sin bound to him
        if AX_IsAlex(e) then
            set c = LoadUnitHandle(AX_HT, GetHandleId(e), 0)
            if c != null and GetUnitTypeId(c) != 0 then
                call RemoveUnit(c)
            endif
        elseif NX_IsWing(e) then
            call NX_Release(e, true)
        endif
    endif
    set DW_Cur = h
    call ForGroup(DW_Adds, function DW_ClearEach)
    set DW_Cur = null
    set c = null
endfunction

//---------------------------------------------------------------- the boss
// the boss goes: its won look and its hashtable keys first
function DW_Remove takes unit e returns nothing
    local effect f = LoadEffectHandle(DW_HT, GetHandleId(e), 12)
    if f != null then
        call DestroyEffect(f)
    endif
    call FlushChildHashtable(DW_HT, GetHandleId(e))
    if NX_IsWing(e) then
        call NX_Unglut(e)
        call NX_Release(e, false)
        call FlushChildHashtable(NX_HT, GetHandleId(e))
    endif
    call RemoveUnit(e)
    set f = null
endfunction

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

function DW_Bonus takes unit e, integer a returns nothing
    call UnitAddAbility(e, a)
    call UnitMakeAbilityPermanent(e, true, a)
endfunction

function DW_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = DW_Spot(h, 600.0)
    local player n = Player(PLAYER_NEUTRAL_AGGRESSIVE)
    local boolean alex = NX_IsWing(h)
    local integer bt = '@HERO2@'
    local unit e
    if alex then
        set bt = '@HERO@'
    endif
    set e = CreateUnit(n, bt, GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveBoolean(DW_HT, GetHandleId(e), 49, true)
    call SaveUnitHandle(DW_HT, GetHandleId(e), 50, h)
    call SetHeroLevel(e, @LEVEL@, false)
    call SuspendHeroXP(e, true)
    call RemoveGuardPosition(e)
    call UnitAddSleep(e, false)
    call DW_Bonus(e, '@B_HP@')
    call DW_Bonus(e, '@B_ARM@')
    call DW_Bonus(e, '@B_DMG@')
    call DW_Bonus(e, '@B_MANA@')
    call DW_Bonus(e, '@B_REG@')
    // the whole kit: the won title of its own trial (the bigger bond, the dragon form) and every soul or sin
    if alex then
        set AX_Queen[GetPlayerId(n)] = true
        call AX_Register(e)
        call AX_Full(e)
    else
        set NX_Aspect[GetPlayerId(n)] = true
        call NX_Register(e)
        call NX_Full(e)
    endif
    call SetWidgetLife(e, GetUnitState(e, UNIT_STATE_MAX_LIFE))
    call SetUnitState(e, UNIT_STATE_MANA, GetUnitState(e, UNIT_STATE_MAX_MANA))
    call SaveInteger(DW_HT, k, 0, 2)
    call SaveReal(DW_HT, k, 3, 0.0)
    call SaveInteger(DW_HT, k, 4, 0)
    call SaveInteger(DW_HT, k, 5, 0)
    call SaveUnitHandle(DW_HT, k, 2, e)
    call TriggerRegisterUnitEvent(DW_TrgBoss, e, EVENT_UNIT_DEATH)
    call DW_Fx("@COMEFX@", GetLocationX(l), GetLocationY(l), 2.0)
    call DW_Fx("@COMEFX2@", GetLocationX(l), GetLocationY(l), 2.0)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    if alex then
        call Msg("|cffff6040Alexstrasza|r descends before " + GetPlayerName(GetOwningPlayer(h)) + "'s Deathwing with all her souls. Deathwing, his sins and his army can wound her; nobody else.")
    else
        call Msg("|cff9070ffDeathwing|r lands before " + GetPlayerName(GetOwningPlayer(h)) + "'s Alexstrasza with all his sins. Alexstrasza, her souls and her army can wound him; nobody else.")
    endif
    if again then
        call DW_Say(e, DW_Line(alex, 2))
    else
        call DW_Say(e, DW_Line(alex, 1))
    endif
    call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    call RemoveLocation(l)
    set l = null
    set e = null
    set n = null
endfunction

function DW_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(DW_HT, k, 2)
    local boolean alex = NX_IsWing(h)
    if e != null and GetUnitTypeId(e) != 0 then
        call DW_Say(e, DW_Line(alex, 5))
        call DW_ClearAdds(h, e)
        call DW_Fx("@COMEFX@", GetUnitX(e), GetUnitY(e), 1.5)
        call DW_Remove(e)
    else
        call DW_ClearAdds(h, null)
    endif
    call RemoveSavedHandle(DW_HT, k, 2)
    call SaveInteger(DW_HT, k, 0, 3)
    call SaveReal(DW_HT, k, 1, @REST@)
    if alex then
        call Msg("|cffff6040Alexstrasza leaves|r (" + why + "). She comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Deathwing in @REST_I@ seconds.")
    else
        call Msg("|cff9070ffDeathwing leaves|r (" + why + "). He comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Alexstrasza in @REST_I@ seconds.")
    endif
    set e = null
endfunction

function DW_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(DW_HT, k, 0, 4)
    call SaveReal(DW_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call DW_Fx("@CEREFX@", GetUnitX(h), GetUnitY(h), 1.5)
    if NX_IsWing(h) then
        call DW_Fx("@CEREFX2@", GetUnitX(h), GetUnitY(h), 2.0)
        call DestroyEffect(AddSpecialEffectTarget("@DEMONFX@", h, "origin"))
    else
        call DW_Fx("@LIGHTFX@", GetUnitX(h), GetUnitY(h), 2.0)
        call DestroyEffect(AddSpecialEffectTarget("@RUBYFX@", h, "origin"))
    endif
endfunction

function DW_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local boolean wing = NX_IsWing(h)
    local item it
    call SaveInteger(DW_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    if wing then
        set NX_Aspect[GetPlayerId(GetOwningPlayer(h))] = true
        call BlzSetUnitName(h, "@WON_NAME2@")
        if LoadEffectHandle(DW_HT, k, 12) == null then
            call SaveEffectHandle(DW_HT, k, 12, AddSpecialEffectTarget("@WONFX2@", h, "origin"))
        endif
        set it = CreateItem('@TROPHY2@', GetUnitX(h), GetUnitY(h))
    else
        set AX_Queen[GetPlayerId(GetOwningPlayer(h))] = true
        call BlzSetUnitName(h, "@WON_NAME@")
        if LoadEffectHandle(DW_HT, k, 12) == null then
            call SaveEffectHandle(DW_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "origin"))
        endif
        set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    endif
    call DW_Fx("@CEREFX@", GetUnitX(h), GetUnitY(h), 2.0)
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call DW_Say(h, DW_Line(wing, 7))
    if wing then
        call Msg("|cffff6040Alexstrasza is driven off!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Deathwing is the |cff9070ffAspect of Death|r: his pacts of blood cost him half, he can take his true shape (Black Dragon, Sin Codex G), and he holds the Demon Soul.")
    else
        call Msg("|cff9070ffDeathwing is driven off!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Alexstrasza is the |cffff6040Queen of Dragons|r: her Soul Bond holds @CAP2@ souls, she can take her true shape (Dragon Form, Soul Codex G), and she holds the Ruby Heart of the Dragonqueen.")
    endif
    set it = null
endfunction

function DW_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(DW_HT, GetHandleId(e), 50)
    call DW_Say(e, DW_Line(AX_IsAlex(e), 6))
    call DW_Fx("@COMEFX@", GetUnitX(e), GetUnitY(e), 2.0)
    if h != null and GetUnitTypeId(h) != 0 then
        call DW_ClearAdds(h, e)
        if LoadInteger(DW_HT, GetHandleId(h), 0) == 2 and LoadUnitHandle(DW_HT, GetHandleId(h), 2) == e then
            call RemoveSavedHandle(DW_HT, GetHandleId(h), 2)
            if GetWidgetLife(h) > 0.405 then
                call DW_Ceremony(h)
            else
                call SaveInteger(DW_HT, GetHandleId(h), 0, 6)
            endif
        endif
    endif
    // a fallen hero stays on the ground (it could be revived): the boss's body goes once it has fallen
    call TriggerSleepAction(4.0)
    if GetUnitTypeId(e) != 0 then
        call DW_Remove(e)
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function DW_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(DW_HT, k, 4) + 1
    local unit e = LoadUnitHandle(DW_HT, k, 2)
    local integer id
    call SaveInteger(DW_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        set e = null
        return
    endif
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(DW_HT, k, 3, 0.0)
    else
        call SaveReal(DW_HT, k, 3, LoadReal(DW_HT, k, 3) + 0.25)
        if LoadReal(DW_HT, k, 3) >= @FAR_TIME@ then
            call DW_Withdraw(h, GetHeroProperName(h) + " fled")
            set e = null
            return
        endif
    endif
    if ModuloInteger(t, 4) != 0 then
        set e = null
        return
    endif
    // every second: its army marches on the challenger
    call DW_Herd(e, h)
    // its Soul Binder / Destroyer Unbound (its AI casts it from @BIND_PCT@% of its life) and its dragon form
    if GetWidgetLife(e) <= @BIND_AT@ * GetUnitState(e, UNIT_STATE_MAX_LIFE) then
        call DW_Once(h, e, 1, 3)
    endif
    set id = GetUnitTypeId(e)
    if id != '@HERO@' and id != '@HERO2@' then
        call DW_Once(h, e, 2, 4)
    endif
    if ModuloInteger(t / 4, 2) == 0 and GetUnitCurrentOrder(e) == 0 then
        call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every challenger
function DW_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(DW_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local real t
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(DW_G, h)
        set h = null
        return
    endif
    if st == 1 or st == 3 then
        set t = LoadReal(DW_HT, k, 1) - 0.25
        call SaveReal(DW_HT, k, 1, t)
        if t <= 0.0 and alive then
            call DW_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call DW_Withdraw(h, GetHeroProperName(h) + " fell")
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

// a player's Alexstrasza or Deathwing (not a trial's boss, not an illusion)
function DW_Challenger takes unit h returns boolean
    local integer id = GetUnitTypeId(h)
    return (id == '@HERO@' or id == '@HERO2@') and not IsUnitIllusion(h) and GetPlayerId(GetOwningPlayer(h)) < bj_MAX_PLAYERS and not LoadBoolean(DW_HT, GetHandleId(h), 49)
endfunction

function DW_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if DW_Challenger(h) and GetHeroLevel(h) >= 10 and LoadInteger(DW_HT, GetHandleId(h), 0) == 0 then
        if not IsUnitInGroup(h, DW_G) then
            call GroupAddUnit(DW_G, h)
        endif
        call SaveInteger(DW_HT, GetHandleId(h), 0, 1)
        call SaveReal(DW_HT, GetHandleId(h), 1, @WARN@)
        if NX_IsWing(h) then
            call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffff6040Alexstrasza:|r \"" + DW_Line(true, 0) + "\"|n|cffff6040In @WARN_I@ seconds Alexstrasza comes for Deathwing with all her souls. Deathwing, his sins and his army can wound her; nobody else.|r")
        else
            call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff9070ffDeathwing:|r \"" + DW_Line(false, 0) + "\"|n|cff9070ffIn @WARN_I@ seconds Deathwing comes for Alexstrasza with all his sins. Alexstrasza, her souls and her army can wound him; nobody else.|r")
        endif
    endif
    set h = null
endfunction

function DW_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if DW_Challenger(u) and not IsUnitInGroup(u, DW_G) then
        call GroupAddUnit(DW_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set DW_TestP first
function DW_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(DW_HT, GetHandleId(h), 0)
    local boolean mine = (DW_TestKind == 1 and AX_IsAlex(h)) or (DW_TestKind == 2 and NX_IsWing(h))
    if GetOwningPlayer(h) == DW_TestP and GetWidgetLife(h) > 0.405 and mine then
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

function DW_Test takes integer kind, integer mode returns nothing
    set DW_TestKind = kind
    set DW_TestMode = mode
    call ForGroup(DW_G, function DW_TestEach)
endfunction

function DW_TestTrial takes nothing returns nothing
    call DW_Test(1, 1)
endfunction

function DW_TestAscend takes nothing returns nothing
    call DW_Test(1, 2)
endfunction

function DW_TestTrial2 takes nothing returns nothing
    call DW_Test(2, 1)
endfunction

function DW_TestAscend2 takes nothing returns nothing
    call DW_Test(2, 2)
endfunction

function DW_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set DW_HT = InitHashtable()
    set DW_G = CreateGroup()
    set DW_Adds = CreateGroup()
    set DW_Ruby = CreateGroup()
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


def _line_fn():
    out = 'function DW_Line takes boolean alex, integer n returns string\n'
    for first, lines in ((True, LINES2), (False, LINES)):
        out += '    %s\n' % ('if alex then' if first else 'else')
        for i, key in enumerate(KEYS):
            out += '        %s n == %d then\n            return "%s"\n' % ('if' if i == 0 else 'elseif', i, _jstr(lines[key]))
        out += '        endif\n'
    return out + '    endif\n    return ""\nendfunction\n'


def jass(soul_ids):
    import heroes12
    import heroes13
    assert soul_ids and all(len(i) == 4 for i in soul_ids)
    assert heroes12.HERO == HERO and heroes13.HERO == HERO2
    ids = list(soul_ids) + [i for i in VOID_RANKS if i not in soul_ids]
    sins = [u for s in heroes13.SOULS for u in s['ids']]
    rep = {
        # written 'n3V1' == id: lv_data.patch_alexstrasza counts the "id == 'n3V1'" of heroes12.py
        '@ISSOUL@': ' or '.join("'%s' == id" % i for i in ids),
        '@ISSIN@': ' or '.join("'%s' == id" % i for i in sins),
        '@GHOUL@': heroes12.GHOUL, '@GHOUL2@': heroes13.GHOUL,
        '@HERO@': HERO, '@HERO2@': HERO2, '@DUMMY@': DUMMY, '@TROPHY@': TROPHY, '@TROPHY2@': TROPHY2,
        '@B_HP@': B_HP_A, '@B_ARM@': B_ARM_A, '@B_DMG@': B_DMG_A, '@B_MANA@': B_MANA_A, '@B_REG@': B_REG_A,
        '@WON_NAME@': WON_NAME, '@WON_NAME2@': WON_NAME2, '@CAP2@': str(CAP2), '@LEVEL@': str(BOSS_LEVEL),
        '@BIND_AT@': '%.2f' % BIND_AT, '@BIND_PCT@': '%d' % (BIND_AT * 100),
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME, '@HERD_R@': '%.1f' % HERD_R,
        '@SOUL_BONUS@': '%.2f' % SOUL_BONUS,
        '@LINEFN@': _line_fn(), '@KEYS_DOC@': ', '.join('%d %s' % (i, k) for i, k in enumerate(KEYS)),
        '@COMEFX@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoDeath.mdl'),
        '@COMEFX2@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@LEAVEFX@': _fx('Abilities', 'Spells', 'Human', 'DispelMagic', 'DispelMagicTarget.mdl'),
        '@RUBYFX@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
        '@DEMONFX@': _fx('Abilities', 'Spells', 'Undead', 'UnholyFrenzy', 'UnholyFrenzyTarget.mdl'),
        '@CEREFX@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@CEREFX2@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@LIGHTFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        # the same won looks as dragonform.py / blackdragon.py put back after a dragon form (DF_Look / BD_Look)
        '@WONFX@': _fx('Abilities', 'Spells', 'Other', 'ImmolationRed', 'ImmolationRedTarget.mdl'),
        '@WONFX2@': _fx('Abilities', 'Spells', 'Undead', 'UnholyAura', 'UnholyAura.mdl'),
    }
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
