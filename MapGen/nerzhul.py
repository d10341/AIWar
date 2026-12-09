"""Yrel's level-10 trial (hero upgrade batch 6b, 2026-12-09): Ner'zhul at Karabor.
heroes6.py keeps Yrel's kit (and reads the won flag: H6_HT key 16 on Yrel); this module only adds the trial, the won
form and the trophy, and is wired in by heroes6 (w3a / units / GLOBALS / jass, NR_Init after JN_Init).

An army trial: Yrel and every unit of her owner can hurt Ner'zhul (n1N1, the orc warlock model; BOSS_HP).  After a
WARN s warning he rises next to her:
  Malevolence      every MALV_EVERY s (if Yrel is within MALV_R): MALV_DELAY s wind-up, then a cone of MALV_HALF x 2
                   degrees toward her: MALV_DMG and Cripple (A0JB)
  Ritual of Bones  every BONES_EVERY s (BONES_EVERY2 in the last quarter): a wall of skeletons BONES_HALF x 2 wide
                   rises at Ner'zhul for BONES_RISE s, then marches BONES_TRAVEL toward Yrel; one gap of BONES_GAP in it;
                   every ground unit it crosses takes BONES_DMG and a stun (A0JA)
  Shadowmoon       from CULT_AT of his life, every CULT_EVERY s: CULT_N cultists (n1N2) for CULT_LIFE s
  Omen of Death    from OMEN_AT, every OMEN_EVERY s: a mark under Yrel, OMEN_DMG within OMEN_R after OMEN_DELAY s
If Yrel dies or runs more than FAR_R from him for FAR_TIME s, he leaves and comes back REST s later.
Win: Yrel, Lightbound Exarch (heroes6: Astral Sanctuary lasts SANCT_T2 s and heals SANCT_HEAL of max life, Valor
charges VALOR_N2 attacks that deal VALOR_X2 times as much) and the Hammer of the Exarch (I1N1, as strong as the Font of
Power): +TR_STR strength, +TR_HP life, +TR_ARM armor; carried by Yrel her spells heal and deal TR_SPELL more and
Bulwark Bond holds two allies.
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, DUMMY = 'H0YR', 'h0H0'                 # heroes6.YREL / DUMMY (asserted there)
STUN, CRIPPLE = 'A0JA', 'A0JB'
TR_STR_A, TR_HP_A, TR_ARM_A = 'A0JC', 'A0JD', 'A0JE'
BOSS, CULT, TROPHY = 'n1N1', 'n1N2', 'I1N1'
WON_KEY = 16                                  # H6_HT key on Yrel: 1 = Lightbound Exarch

WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_MS, BOSS_SCALE = 15000, 5, (110, 140), 2.0, 280, 2.2
MALV_EVERY, MALV_OFFSET, MALV_DELAY, MALV_DMG, MALV_R, MALV_HALF = 9, 4, 1.0, 240.0, 750.0, 30.0
CRIP_MOVE, CRIP_ATK, CRIP_DMG, CRIP_T, CRIP_HT = 0.40, 0.25, 0.20, 4.0, 2.0
BONES_EVERY, BONES_EVERY2, BONES_OFFSET, BONES_RISE = 16, 8, 8, 1.5
BONES_SPEED, BONES_TRAVEL, BONES_HALF, BONES_GAP, BONES_N = 400.0, 1600.0, 700.0, 280.0, 12
BONES_DMG, BONES_STUN, BONES_HSTUN = 220.0, 1.5, 1.0
CULT_AT, CULT_EVERY, CULT_N, CULT_LIFE, CULT_HP, CULT_DMG = 0.75, 20, 4, 60.0, 600, (26, 34)
OMEN_AT, OMEN_EVERY, OMEN_DELAY, OMEN_DMG, OMEN_R = 0.50, 12, 2.5, 450.0, 300.0
LAST_AT = 0.25
SANCT_T, SANCT_T2, SANCT_HEAL, VALOR_N, VALOR_N2, VALOR_X2 = 4.0, 6.0, 0.30, 3, 5, 1.5
TR_STR, TR_HP, TR_ARM, TR_SPELL = 50, 1500, 15, 0.25
WON_NAME = 'Lightbound Exarch'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'

NEW_ABILITIES = [
    (STUN, 'AHtb', 'Ritual of Bones (stun)', 1, {'Htb1': 0.0, 'adur': BONES_STUN, 'ahdu': BONES_HSTUN,
                                                 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000,
                                                 'atar': UNIT_TARGET}),
    (CRIPPLE, 'Acri', 'Malevolence (cripple)', 1, {'Cri1': CRIP_MOVE, 'Cri2': CRIP_ATK, 'Cri3': CRIP_DMG,
                                                   'adur': CRIP_T, 'ahdu': CRIP_HT, 'aran': 99999.0, 'amcs': 0,
                                                   'acdn': 0.0, 'atar': UNIT_TARGET}),
    (TR_STR_A, 'AIa1', 'Hammer of the Exarch (strength)', 1, {'Istr': TR_STR, 'Iagi': 0, 'Iint': 0}),
    (TR_HP_A, 'AIlf', 'Hammer of the Exarch (life)', 1, {'Ilif': TR_HP}),
    (TR_ARM_A, 'AId1', 'Hammer of the Exarch (armor)', 1, {'Idef': TR_ARM}),
]


def w3a_entries():
    return ability_entries([], NEW_ABILITIES)


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, "Ner'zhul"), ('utip', 3, "Ner'zhul"),
        ('ides', 3, 'Elder shaman of the Shadowmoon clan, master of the dead. He comes for Yrel at level 10.'),
        ('uico', 3, P + 'BTNOrcWarlock.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'orc'),
        ('umdl', 3, B1.join(('units', 'creeps', 'OrcWarlock', 'OrcWarlock.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.0), ('usnd', 3, 'ShamanX'), ('uclr', 0, 175), ('uclg', 0, 120), ('uclb', 0, 255),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'missile'), ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'))),
        ('ua1z', 0, 900), ('ua1r', 0, 600), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, BOSS_MS), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    lo, hi = CULT_DMG
    cult = [
        ('unam', 3, 'Shadowmoon Cultist'), ('utip', 3, 'Shadowmoon Cultist'),
        ('ides', 3, "A warlock of the Shadowmoon clan, sworn to Ner'zhul."), ('uabi', 3, ''),
        ('uclr', 0, 190), ('uclg', 0, 140), ('uclb', 0, 255), ('usca', 1, 1.1),
        ('uhpm', 0, CULT_HP), ('udef', 0, 2), ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1),
        ('ua1t', 3, 'magic'), ('ua1w', 3, 'missile'),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'NecromancerMissile', 'NecromancerMissile.mdl'))),
        ('ua1r', 0, 500), ('umvs', 0, 280), ('ulev', 0, 4)]
    return [('nbal', BOSS, boss), ('nsrh', CULT, cult)]


def w3t_entries():
    lines = ['+%d strength' % TR_STR, '+%d hit points' % TR_HP, '+%d armor' % TR_ARM,
             'Carried by Yrel: her spells heal and deal %d%% more, and Bulwark Bond holds two allies at once (binding '
             'a new ally keeps the last one bound too)' % (TR_SPELL * 100)]
    body = '|n'.join(lines)
    name = 'Hammer of the Exarch'
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffffe080%s|r' % name), ('utip', 3, '|cffffe080%s|r' % name),
        ('utub', 3, body + "|n|cffffe080The hammer that broke Ner'zhul's hold on Karabor. It still hums with starlight.|r"),
        ('ides', 3, body),
        ('iabi', 3, ','.join((TR_STR_A, TR_HP_A, TR_ARM_A))),
        ('iico', 3, P + 'BTNHammer.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': "The draenei's shining hope... Karabor fell to me once. Its exarch will fall as well.",
    'come': "I am Ner'zhul, master of the Shadowmoon. Your light ends here, little exarch!",
    'return': 'Back again? The dead are patient - and so am I.',
    'bones': 'Rise, bones of the fallen! Crush the light beneath you!',
    'cult': 'Shadowmoon, to me! Drown her in darkness!',
    'omen': 'The omen of your death is written beneath your feet.',
    'last': 'Enough! The dead will bury you all!',
    'withdraw': "Flee, then. Karabor's shadow will wait for you.",
    'fall': 'No... the light... it burns...',
    'ascend': 'Karabor stands in the Light again. I will be its shield - and yours.',
}

GLOBALS = '''    // ---- Yrel's trial: Ner'zhul (nerzhul.py)
    hashtable NR_HT = null
    group NR_G = null
    group NR_Adds = null
    trigger NR_TrgBoss = null
    location NR_Loc = null
    real NR_Clock = 0.0
    integer NR_Ticks = 0
    unit NR_Cur = null
    integer NR_N = 0
    unit array NR_PC
    real array NR_PX
    real array NR_PY
    real array NR_PT
    real array NR_PR
    real array NR_PD
    effect array NR_PF
    boolean array NR_WOn
    unit array NR_WC
    real array NR_WX
    real array NR_WY
    real array NR_WA
    real array NR_WD
    real array NR_WT
    real array NR_WG
    integer array NR_WK
    group array NR_WHit
    effect array NR_WF
    real array NR_WL
    player NR_TestP = null
    integer NR_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Yrel's trial: Ner'zhul (nerzhul.py)
//  hero keys (NR_HT): 0 state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Lightbound Exarch, 6 pending
//    ceremony), 1 state clock, 2 Ner'zhul, 3 far clock, 4 fight ticks, 5 lines said (bits), 12 the won effect
//  Ner'zhul keys: 50 Yrel, 51 phases (bits: 1 cultists, 2 omen, 4 last quarter), 53 first cultist second,
//    54 first omen second, 57 Malevolence angle, 58 Malevolence lands at
//  cultists: 50 Yrel.  Walls of bones: slots 0..11 (NR_W*), effects at slot * 16 + i
//===========================================================================
function NR_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function NR_Fx takes string m, real x, real y, real sc returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call DestroyEffect(e)
    set e = null
endfunction

function NR_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function NR_SayW takes string s returns nothing
    call Msg("|cffb080ffNer'zhul:|r \"" + s + "\"")
endfunction

function NR_SayB takes unit u, string s returns nothing
    call NR_SayW(s)
    call NR_Float(u, s, 176, 128, 255)
endfunction

function NR_SayH takes unit u, string s returns nothing
    call Msg("|cffffe080" + GetHeroProperName(u) + ":|r \"" + s + "\"")
    call NR_Float(u, s, 255, 224, 128)
endfunction

// says a line once per fight (bit of hero key 5)
function NR_Once takes unit h, unit e, integer bit, string s returns nothing
    local integer k = GetHandleId(h)
    if BlzBitAnd(LoadInteger(NR_HT, k, 5), bit) == 0 then
        call SaveInteger(NR_HT, k, 5, LoadInteger(NR_HT, k, 5) + bit)
        call NR_SayB(e, s)
    endif
endfunction

// a dummy owned by p casts abil on u
function NR_Cast takes player p, unit u, integer abil, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

// d to every foe of c within r of (x, y)
function NR_Area takes unit c, real x, real y, real r, real d returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NR_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// something lands at (x, y) in t s: d within r (d = 0: only a marker that goes away)
function NR_Add takes unit c, real x, real y, real t, real r, real d, effect f returns nothing
    if NR_N >= 60 then
        call DestroyEffect(f)
        return
    endif
    set NR_PC[NR_N] = c
    set NR_PX[NR_N] = x
    set NR_PY[NR_N] = y
    set NR_PT[NR_N] = t
    set NR_PR[NR_N] = r
    set NR_PD[NR_N] = d
    set NR_PF[NR_N] = f
    set NR_N = NR_N + 1
endfunction

function NR_Marker takes real x, real y, real r returns effect
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, r / 100.0)
    call BlzSetSpecialEffectColor(f, 170, 80, 255)
    return f
endfunction

//---------------------------------------------------------------- the Ritual of Bones: a marching wall
function NR_WallEnd takes integer w returns nothing
    local integer i = 0
    loop
        exitwhen i >= NR_WK[w]
        call DestroyEffect(NR_WF[w * 16 + i])
        set NR_WF[w * 16 + i] = null
        set i = i + 1
    endloop
    call GroupClear(NR_WHit[w])
    set NR_WK[w] = 0
    set NR_WC[w] = null
    set NR_WOn[w] = false
endfunction

function NR_Bones takes unit e, unit h returns nothing
    local integer w = 0
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    local real gap = GetRandomReal(-@BONES_GAP_RANGE@, @BONES_GAP_RANGE@)
    local real lat
    local integer i = 0
    local integer n = 0
    local effect f
    loop
        exitwhen w > 11 or not NR_WOn[w]
        set w = w + 1
    endloop
    if w > 11 then
        return
    endif
    set NR_WOn[w] = true
    set NR_WC[w] = e
    set NR_WX[w] = GetUnitX(e)
    set NR_WY[w] = GetUnitY(e)
    set NR_WA[w] = a
    set NR_WD[w] = 0.0
    set NR_WT[w] = @BONES_RISE@
    set NR_WG[w] = gap
    loop
        exitwhen i >= @BONES_N@
        set lat = -@BONES_HALF@ + i * @BONES_STEPW@
        if RAbsBJ(lat - gap) > @BONES_GAP_HALF@ then
            call MoveLocation(NR_Loc, NR_WX[w] - lat * Sin(a), NR_WY[w] + lat * Cos(a))
            set f = AddSpecialEffect("@SKELETON@", GetLocationX(NR_Loc), GetLocationY(NR_Loc))
            call BlzSetSpecialEffectYaw(f, a)
            call BlzSetSpecialEffectColor(f, 190, 150, 255)
            call NR_Fx("@RAISE@", GetLocationX(NR_Loc), GetLocationY(NR_Loc), 1.0)
            set NR_WF[w * 16 + n] = f
            set NR_WL[w * 16 + n] = lat
            set n = n + 1
        endif
        set i = i + 1
    endloop
    set NR_WK[w] = n
    call NR_Once(h, e, 1, "@L_BONES@")
    set f = null
endfunction

function NR_WallStep takes integer w returns nothing
    local real a = NR_WA[w]
    local real ca = Cos(a)
    local real sa = Sin(a)
    local real cx
    local real cy
    local real dx
    local real dy
    local real lat
    local integer i = 0
    local group g
    local unit u
    if GetUnitTypeId(NR_WC[w]) == 0 or GetWidgetLife(NR_WC[w]) <= 0.405 then
        call NR_WallEnd(w)
        return
    endif
    if NR_WT[w] > 0.0 then
        set NR_WT[w] = NR_WT[w] - 0.05
        if NR_WT[w] <= 0.0 then
            loop
                exitwhen i >= NR_WK[w]
                call BlzPlaySpecialEffect(NR_WF[w * 16 + i], ANIM_TYPE_WALK)
                set i = i + 1
            endloop
        endif
        return
    endif
    set NR_WD[w] = NR_WD[w] + @BONES_STEP@
    if NR_WD[w] >= @BONES_TRAVEL@ then
        call NR_WallEnd(w)
        return
    endif
    set cx = NR_WX[w] + NR_WD[w] * ca
    set cy = NR_WY[w] + NR_WD[w] * sa
    loop
        exitwhen i >= NR_WK[w]
        call MoveLocation(NR_Loc, cx - NR_WL[w * 16 + i] * sa, cy + NR_WL[w * 16 + i] * ca)
        call BlzSetSpecialEffectPosition(NR_WF[w * 16 + i], GetLocationX(NR_Loc), GetLocationY(NR_Loc), GetLocationZ(NR_Loc))
        set i = i + 1
    endloop
    set g = CreateGroup()
    call GroupEnumUnitsInRange(g, cx, cy, @BONES_HALF@ + 80.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NR_Foe(u, GetOwningPlayer(NR_WC[w])) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, NR_WHit[w]) then
            set dx = GetUnitX(u) - cx
            set dy = GetUnitY(u) - cy
            set lat = dy * ca - dx * sa
            if RAbsBJ(dx * ca + dy * sa) <= 70.0 and RAbsBJ(lat) <= @BONES_HALF@ and RAbsBJ(lat - NR_WG[w]) > @BONES_GAP_HALF@ then
                call GroupAddUnit(NR_WHit[w], u)
                call DestroyEffect(AddSpecialEffectTarget("@BONEHIT@", u, "origin"))
                call UnitDamageTarget(NR_WC[w], u, @BONES_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                if GetWidgetLife(u) > 0.405 then
                    call NR_Cast(GetOwningPlayer(NR_WC[w]), u, '@STUN@', "thunderbolt")
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// 0.05 s: the clock, what is falling, the walls
function NR_Fast takes nothing returns nothing
    local integer i = 0
    set NR_Clock = NR_Clock + 0.05
    loop
        exitwhen i >= NR_N
        set NR_PT[i] = NR_PT[i] - 0.05
        if NR_PT[i] <= 0.0 then
            call DestroyEffect(NR_PF[i])
            if NR_PD[i] > 0.0 and GetUnitTypeId(NR_PC[i]) != 0 and GetWidgetLife(NR_PC[i]) > 0.405 then
                call NR_Fx("@OMENFX@", NR_PX[i], NR_PY[i], NR_PR[i] / 150.0)
                call NR_Area(NR_PC[i], NR_PX[i], NR_PY[i], NR_PR[i], NR_PD[i])
            endif
            set NR_N = NR_N - 1
            set NR_PC[i] = NR_PC[NR_N]
            set NR_PX[i] = NR_PX[NR_N]
            set NR_PY[i] = NR_PY[NR_N]
            set NR_PT[i] = NR_PT[NR_N]
            set NR_PR[i] = NR_PR[NR_N]
            set NR_PD[i] = NR_PD[NR_N]
            set NR_PF[i] = NR_PF[NR_N]
            set NR_PC[NR_N] = null
            set NR_PF[NR_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i > 11
        if NR_WOn[i] then
            call NR_WallStep(i)
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------- damage
function NR_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // Ner'zhul: only Yrel's owner (Yrel and every unit of that player)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(NR_HT, GetHandleId(v), 50)
        if h == null or GetOwningPlayer(s) != GetOwningPlayer(h) then
            call BlzSetEventDamage(0.0)
        endif
    endif
    // the Hammer of the Exarch: her spells deal more
    if GetUnitTypeId(s) == '@HERO@' and BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL and UnitHasItemOfTypeBJ(s, '@TROPHY@') then
        call BlzSetEventDamage(GetEventDamage() * (1.0 + @TR_SPELL@))
    endif
    set s = null
    set v = null
    set h = null
endfunction

//---------------------------------------------------------------- Ner'zhul's attacks
function NR_MalvGo takes unit e, unit h returns nothing
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    local integer i = 1
    call SetUnitFacing(e, a * bj_RADTODEG)
    call SaveReal(NR_HT, GetHandleId(e), 57, a)
    call SaveReal(NR_HT, GetHandleId(e), 58, NR_Clock + @MALV_DELAY@)
    call BlzPauseUnitEx(e, true)
    call SetUnitAnimation(e, "spell")
    loop
        exitwhen i > 3
        call NR_Add(null, GetUnitX(e) + 220.0 * i * Cos(a), GetUnitY(e) + 220.0 * i * Sin(a), @MALV_DELAY@, 0.0, 0.0, NR_Marker(GetUnitX(e) + 220.0 * i * Cos(a), GetUnitY(e) + 220.0 * i * Sin(a), 75.0 * i))
        set i = i + 1
    endloop
endfunction

function NR_Malv takes unit e returns nothing
    local real a = LoadReal(NR_HT, GetHandleId(e), 57)
    local real bx = GetUnitX(e)
    local real by = GetUnitY(e)
    local group g = CreateGroup()
    local unit u
    local real d
    local integer i = 1
    local integer j
    call RemoveSavedReal(NR_HT, GetHandleId(e), 58)
    call BlzPauseUnitEx(e, false)
    loop
        exitwhen i > 3
        set j = -1
        loop
            exitwhen j > 1
            call NR_Fx("@MALVFX@", bx + 220.0 * i * Cos(a + j * 0.35), by + 220.0 * i * Sin(a + j * 0.35), 1.2)
            set j = j + 1
        endloop
        set i = i + 1
    endloop
    call GroupEnumUnitsInRange(g, bx, by, @MALV_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NR_Foe(u, GetOwningPlayer(e)) then
            set d = Atan2(GetUnitY(u) - by, GetUnitX(u) - bx) - a
            loop
                exitwhen d <= 3.14159
                set d = d - 6.28318
            endloop
            loop
                exitwhen d >= -3.14159
                set d = d + 6.28318
            endloop
            if RAbsBJ(d) <= @MALV_HALF@ or IsUnitInRange(u, e, 150.0) then
                call UnitDamageTarget(e, u, @MALV_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                if GetWidgetLife(u) > 0.405 then
                    call NR_Cast(GetOwningPlayer(e), u, '@CRIPPLE@', "cripple")
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function NR_Omen takes unit e, unit h returns nothing
    call NR_Add(e, GetUnitX(h), GetUnitY(h), @OMEN_DELAY@, @OMEN_R@, @OMEN_DMG@, NR_Marker(GetUnitX(h), GetUnitY(h), @OMEN_R@))
    call DestroyEffect(AddSpecialEffectTarget("@OMENMARK@", h, "overhead"))
    call NR_Once(h, e, 4, "@L_OMEN@")
endfunction

//---------------------------------------------------------------- the cultists
function NR_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(NR_HT, GetHandleId(u), 50) == NR_Cur then
        call GroupRemoveUnit(NR_Adds, u)
        call FlushChildHashtable(NR_HT, GetHandleId(u))
        call NR_Fx("@SUMMONFX@", GetUnitX(u), GetUnitY(u), 0.8)
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function NR_ClearAdds takes unit h returns nothing
    set NR_Cur = h
    call ForGroup(NR_Adds, function NR_ClearEach)
    set NR_Cur = null
endfunction

function NR_Cultists takes unit e, unit h returns nothing
    local integer i = 0
    local real a = GetRandomReal(0.0, 6.28318)
    local real x
    local real y
    local unit n
    loop
        exitwhen i >= @CULT_N@
        set x = GetUnitX(e) + 350.0 * Cos(a + i * 6.28318 / @CULT_N@)
        set y = GetUnitY(e) + 350.0 * Sin(a + i * 6.28318 / @CULT_N@)
        set n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@CULT@', x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
        call SaveUnitHandle(NR_HT, GetHandleId(n), 50, h)
        call GroupAddUnit(NR_Adds, n)
        call NR_Fx("@SUMMONFX@", x, y, 1.0)
        call RemoveGuardPosition(n)
        call UnitApplyTimedLife(n, 'BTLF', @CULT_LIFE@)
        call IssuePointOrder(n, "attack", GetUnitX(h), GetUnitY(h))
        set i = i + 1
    endloop
    call NR_Once(h, e, 2, "@L_CULT@")
    set n = null
endfunction

function NR_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(NR_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(NR_Adds, u)
        call FlushChildHashtable(NR_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssuePointOrder(u, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- the trial
function NR_Spot takes unit h, real d returns location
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

function NR_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = NR_Spot(h, 600.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), bj_RADTODEG * Atan2(GetUnitY(h) - GetLocationY(l), GetUnitX(h) - GetLocationX(l)))
    call SaveInteger(NR_HT, k, 0, 2)
    call SaveReal(NR_HT, k, 3, 0.0)
    call SaveInteger(NR_HT, k, 4, 0)
    call SaveInteger(NR_HT, k, 5, 0)
    call SaveUnitHandle(NR_HT, k, 2, e)
    call SaveUnitHandle(NR_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(NR_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call NR_Fx("@SUMMONFX@", GetLocationX(l), GetLocationY(l), 2.0)
    call NR_Fx("@OMENFX@", GetLocationX(l), GetLocationY(l), 1.5)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cffb080ffNer'zhul|r rises against " + GetPlayerName(GetOwningPlayer(h)) + "'s Yrel. Yrel and her army can wound him; nobody else.")
    if again then
        call NR_SayB(e, "@L_RETURN@")
    else
        call NR_SayB(e, "@L_COME@")
    endif
    call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function NR_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(NR_HT, k, 2)
    call NR_SayW("@L_WITHDRAW@")
    call NR_ClearAdds(h)
    if e != null and GetUnitTypeId(e) != 0 then
        call NR_Fx("@SUMMONFX@", GetUnitX(e), GetUnitY(e), 2.0)
        call FlushChildHashtable(NR_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(NR_HT, k, 2)
    call SaveInteger(NR_HT, k, 0, 3)
    call SaveReal(NR_HT, k, 1, @REST@)
    call Msg("|cffb080ffNer'zhul leaves|r (" + why + "). He comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Yrel in @REST_I@ seconds.")
    set e = null
endfunction

function NR_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(NR_HT, k, 0, 4)
    call SaveReal(NR_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call NR_Fx("@LIGHTFX@", GetUnitX(h), GetUnitY(h), 2.0)
    call NR_Fx("@STARFX@", GetUnitX(h), GetUnitY(h), 1.5)
    call DestroyEffect(AddSpecialEffectTarget("@HOLYFX@", h, "origin"))
endfunction

function NR_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(NR_HT, k, 0, 5)
    call SaveInteger(H6_HT, k, @WON_KEY@, 1)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(NR_HT, k, 12) == null then
        call SaveEffectHandle(NR_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "origin"))
    endif
    call NR_Fx("@LIGHTFX@", GetUnitX(h), GetUnitY(h), 2.5)
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call NR_SayH(h, "@L_ASCEND@")
    call Msg("|cffb080ffNer'zhul is defeated!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Yrel is the |cffffe080Lightbound Exarch|r: Astral Sanctuary lasts @SANCT_T2_I@ seconds and heals, Valor charges @VALOR_N2@ attacks, and she holds the Hammer of the Exarch.")
    set it = null
endfunction

function NR_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(NR_HT, GetHandleId(e), 50)
    call NR_SayW("@L_FALL@")
    call NR_Fx("@OMENFX@", GetUnitX(e), GetUnitY(e), 2.5)
    call FlushChildHashtable(NR_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 and LoadInteger(NR_HT, GetHandleId(h), 0) == 2 then
        call NR_ClearAdds(h)
        call RemoveSavedHandle(NR_HT, GetHandleId(h), 2)
        if GetWidgetLife(h) > 0.405 then
            call NR_Ceremony(h)
        else
            call SaveInteger(NR_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function NR_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(NR_HT, k, 4) + 1
    local unit e = LoadUnitHandle(NR_HT, k, 2)
    local integer ke
    local integer s
    local integer ph
    local integer every
    local real life
    call SaveInteger(NR_HT, k, 4, t)
    if e == null or GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        set e = null
        return
    endif
    set ke = GetHandleId(e)
    if LoadReal(NR_HT, ke, 58) > 0.0 and NR_Clock >= LoadReal(NR_HT, ke, 58) then
        call NR_Malv(e)
    endif
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(NR_HT, k, 3, 0.0)
    else
        call SaveReal(NR_HT, k, 3, LoadReal(NR_HT, k, 3) + 0.25)
        if LoadReal(NR_HT, k, 3) >= @FAR_TIME@ then
            call NR_Withdraw(h, "Yrel fled")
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
    set ph = LoadInteger(NR_HT, ke, 51)
    // the Shadowmoon cultists
    if BlzBitAnd(ph, 1) == 0 and life <= @CULT_AT@ then
        set ph = ph + 1
        call SaveInteger(NR_HT, ke, 51, ph)
        call SaveInteger(NR_HT, ke, 53, s)
        call NR_Cultists(e, h)
    elseif BlzBitAnd(ph, 1) != 0 and s > LoadInteger(NR_HT, ke, 53) and ModuloInteger(s - LoadInteger(NR_HT, ke, 53), @CULT_EVERY@) == 0 then
        call NR_Cultists(e, h)
    endif
    // Omen of Death
    if BlzBitAnd(ph, 2) == 0 and life <= @OMEN_AT@ then
        set ph = ph + 2
        call SaveInteger(NR_HT, ke, 51, ph)
        call SaveInteger(NR_HT, ke, 54, s)
        call NR_Omen(e, h)
    elseif BlzBitAnd(ph, 2) != 0 and s > LoadInteger(NR_HT, ke, 54) and ModuloInteger(s - LoadInteger(NR_HT, ke, 54), @OMEN_EVERY@) == 0 then
        call NR_Omen(e, h)
    endif
    // the last quarter: the walls come twice as often
    if BlzBitAnd(ph, 4) == 0 and life <= @LAST_AT@ then
        set ph = ph + 4
        call SaveInteger(NR_HT, ke, 51, ph)
        call NR_SayB(e, "@L_LAST@")
    endif
    // the Ritual of Bones
    set every = @BONES_EVERY@
    if BlzBitAnd(ph, 4) != 0 then
        set every = @BONES_EVERY2@
    endif
    if ModuloInteger(s + @BONES_OFFSET@, every) == 0 then
        call NR_Bones(e, h)
    endif
    // Malevolence
    if ModuloInteger(s + @MALV_OFFSET@, @MALV_EVERY@) == 0 and LoadReal(NR_HT, ke, 58) <= 0.0 and IsUnitInRange(h, e, @MALV_R@) then
        call NR_MalvGo(e, h)
    endif
    if ModuloInteger(s, 2) == 0 and GetUnitCurrentOrder(e) == 0 then
        call IssuePointOrder(e, "attack", GetUnitX(h), GetUnitY(h))
    endif
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Yrel
function NR_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(NR_HT, k, 0)
    local boolean alive = GetWidgetLife(h) > 0.405
    local real t
    if st == 1 or st == 3 then
        set t = LoadReal(NR_HT, k, 1) - 0.25
        call SaveReal(NR_HT, k, 1, t)
        if t <= 0.0 and alive then
            call NR_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call NR_Withdraw(h, "Yrel fell")
        else
            call NR_Fight(h)
        endif
    elseif st == 4 then
        set t = LoadReal(NR_HT, k, 1) - 0.25
        call SaveReal(NR_HT, k, 1, t)
        if t <= 0.0 then
            call NR_Ascend(h)
        endif
    elseif st == 6 and alive then
        call NR_Ceremony(h)
    endif
    set h = null
endfunction

function NR_Tick takes nothing returns nothing
    set NR_Ticks = NR_Ticks + 1
    call ForGroup(NR_G, function NR_HeroEach)
    if ModuloInteger(NR_Ticks, 4) == 0 then
        call ForGroup(NR_Adds, function NR_AddEach)
    endif
endfunction

function NR_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(NR_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(NR_HT, GetHandleId(h), 0, 1)
        call SaveReal(NR_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffb080ffNer'zhul:|r \"@L_WARN@\"|n|cffb080ffIn @WARN_I@ seconds Ner'zhul rises against Yrel. Yrel and her army can wound him; nobody else.|r")
    endif
    set h = null
endfunction

function NR_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, NR_G) then
        call GroupAddUnit(NR_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set NR_TestP first
function NR_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(NR_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == NR_TestP and GetWidgetLife(h) > 0.405 then
        if NR_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call NR_Start(h, false)
        elseif NR_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call NR_Withdraw(h, "test")
            endif
            call NR_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function NR_TestTrial takes nothing returns nothing
    set NR_TestMode = 1
    call ForGroup(NR_G, function NR_TestEach)
endfunction

function NR_TestAscend takes nothing returns nothing
    set NR_TestMode = 2
    call ForGroup(NR_G, function NR_TestEach)
endfunction

function NR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set NR_HT = InitHashtable()
    set NR_G = CreateGroup()
    set NR_Adds = CreateGroup()
    set NR_Loc = Location(0.0, 0.0)
    loop
        exitwhen i > 11
        set NR_WHit[i] = CreateGroup()
        set i = i + 1
    endloop
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function NR_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function NR_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function NR_OnLevel)
    set NR_TrgBoss = CreateTrigger()
    call TriggerAddAction(NR_TrgBoss, function NR_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function NR_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function NR_Fast)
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
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@BOSS@': BOSS, '@CULT@': CULT, '@TROPHY@': TROPHY,
        '@STUN@': STUN, '@CRIPPLE@': CRIPPLE, '@WON_NAME@': WON_NAME, '@WON_KEY@': str(WON_KEY),
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@MALV_EVERY@': str(MALV_EVERY), '@MALV_OFFSET@': str(MALV_OFFSET), '@MALV_DELAY@': '%.2f' % MALV_DELAY,
        '@MALV_DMG@': '%.1f' % MALV_DMG, '@MALV_R@': '%.1f' % MALV_R,
        '@MALV_HALF@': '%.4f' % (MALV_HALF * 3.14159265 / 180.0),
        '@BONES_EVERY@': str(BONES_EVERY), '@BONES_EVERY2@': str(BONES_EVERY2), '@BONES_OFFSET@': str(BONES_OFFSET),
        '@BONES_RISE@': '%.2f' % BONES_RISE, '@BONES_STEP@': '%.2f' % (BONES_SPEED * 0.05),
        '@BONES_TRAVEL@': '%.1f' % BONES_TRAVEL, '@BONES_HALF@': '%.1f' % BONES_HALF,
        '@BONES_GAP_HALF@': '%.1f' % (BONES_GAP / 2.0), '@BONES_GAP_RANGE@': '%.1f' % (BONES_HALF / 2.0),
        '@BONES_N@': str(BONES_N), '@BONES_STEPW@': '%.3f' % (2.0 * BONES_HALF / (BONES_N - 1)),
        '@BONES_DMG@': '%.1f' % BONES_DMG,
        '@CULT_AT@': '%.2f' % CULT_AT, '@CULT_EVERY@': str(CULT_EVERY), '@CULT_N@': str(CULT_N),
        '@CULT_LIFE@': '%.1f' % CULT_LIFE,
        '@OMEN_AT@': '%.2f' % OMEN_AT, '@OMEN_EVERY@': str(OMEN_EVERY), '@OMEN_DELAY@': '%.2f' % OMEN_DELAY,
        '@OMEN_DMG@': '%.1f' % OMEN_DMG, '@OMEN_R@': '%.1f' % OMEN_R, '@LAST_AT@': '%.2f' % LAST_AT,
        '@TR_SPELL@': '%.2f' % TR_SPELL, '@SANCT_T2_I@': '%d' % SANCT_T2, '@VALOR_N2@': str(VALOR_N2),
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@SKELETON@': _fx('units', 'creeps', 'SkeletonOrc', 'SkeletonOrc.mdl'),
        '@RAISE@': _fx('Abilities', 'Spells', 'Undead', 'RaiseSkeletonWarrior', 'RaiseSkeleton.mdl'),
        '@BONEHIT@': _fx('Abilities', 'Spells', 'Undead', 'Impale', 'ImpaleHitTarget.mdl'),
        '@MALVFX@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
        '@OMENFX@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
        '@OMENMARK@': _fx('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
        '@SUMMONFX@': _fx('Abilities', 'Spells', 'Undead', 'Darksummoning', 'DarkSummonTarget.mdl'),
        '@LIGHTFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        '@STARFX@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
        '@HOLYFX@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
        '@WONFX@': _fx('Abilities', 'Spells', 'Human', 'DevotionAura', 'DevotionAura.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
