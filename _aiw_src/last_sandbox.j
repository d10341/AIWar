globals
    hashtable divHT = null
    trigger trgAvatarDie = null
    trigger trgDmg = null
    trigger trgMenu = null
    dialog array dlg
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
    // ---- Lich King spellpack (Maker)
    hashtable udg_CI_Hash= null
    real array udg_CI_Reals
    group udg_CI_Group= null
    group udg_CI_SFX_Group= null
    unit udg_Temp_Unit_1= null
    real udg_Temp_Real_1= 0
    real udg_Temp_Real_3= 0
    location udg_Temp_Loc_1= null
    real udg_Temp_Real_2= 0
    group udg_Temp_Group_1= null
    unit udg_Temp_Unit_2= null
    location udg_Temp_Loc_2= null
    group udg_CI_Frozen= null
    hashtable udg_DW_Hash= null
    real array udg_DW_Reals
    unit udg_Temp_Unit_3= null
    group udg_DW_Group= null
    group udg_DW_Effects= null
    location udg_Temp_Loc_3= null
    integer udg_Temp_Integer_1= 0
    real udg_Temp_Real_4= 0
    real udg_Temp_Real_5= 0
    group udg_DR_Group= null
    hashtable udg_DR_Hash= null
    real array udg_DR_Reals
    hashtable udg_FH_Hash= null
    group udg_FH_Group= null
    integer udg_Temp_Integer_2= 0
    hashtable udg_NW_Hash= null
    lightning udg_Temp_Lightning_1= null
    group udg_Temp_Group_2= null
    group udg_NW_Loop= null
    integer udg_loopA= 0
    string udg_Temp_String_1
    location udg_Temp_Loc_4= null
    real array udg_NW_Reals
    string udg_NW_Lightning
    hashtable udg_MI_Hash= null
    group udg_MI_Group= null
    string udg_MI_Lightning
    integer udg_MI_Unit_Type= 0
    real array udg_MI_Reals
    group udg_FH_Loop_Group_1= null
    real array udg_FH_Reals
    real udg_Temp_Real_6= 0
    group udg_DR_Dummy_Group= null
    group udg_FH_Charge_Group= null
    group udg_FH_Knockback_Group= null
    group udg_FH_Loop_Group_2= null
    hashtable udg_Terrain_Hash= null
    group udg_CI_Dummies= null
    integer array udg_CI_Terrain_Types
    unit udg_Teleporter= null
    integer udg_FH_Unit_Type= 0
    group udg_NW_Dummies= null
    trigger gg_trg_DW_Initialize= null
    trigger gg_trg_Distortion_Wave= null
    trigger gg_trg_DW_Ground_Effects= null
    trigger gg_trg_DW_Burn= null
    trigger gg_trg_DR_Initialize= null
    trigger gg_trg_Distort_Reality= null
    trigger gg_trg_DR_Loop= null
    trigger gg_trg_FH_Init_Hash= null
    trigger gg_trg_FH_Increase_Level= null
    trigger gg_trg_Frostmournes_Hunger= null
    trigger gg_trg_FH_Loop= null
    trigger gg_trg_FH_Knockback= null
    trigger gg_trg_FH_Freeze= null
    trigger gg_trg_FH_Attack= null
    trigger gg_trg_FH_Pick_Units= null
    trigger gg_trg_MI_Initialize= null
    trigger gg_trg_Mens_Imperium= null
    trigger gg_trg_MI_Loop= null
    trigger gg_trg_NW_Initialize= null
    trigger gg_trg_Northrends_Wrath= null
    trigger gg_trg_NW_Loop= null
    trigger gg_trg_Contages_Insanctus_Initialize= null
    trigger gg_trg_Contages_Insanctus_Activate= null
    trigger gg_trg_Contages_Insanctus_Deactivate= null
    trigger gg_trg_Contages_Insanctus_Pulse= null
    trigger gg_trg_Contages_Insanctus_SFX_Move= null
    trigger gg_trg_Contages_Insanctus_Dummy_SFX_Remove= null
    trigger gg_trg_Contages_Insanctus_Freeze= null
    trigger gg_trg_Contages_insanctus_Terrain_Change= null
    // ---- Magni / Xal'atath (DD Universal Pack spells, rewritten)
    hashtable DX_HT = null
    group DX_Algid = null
    // ---- Drakuru / Blademistress / Zarah'Shar
    hashtable H3_HT = null
    // ---- Deathrose stances
    group DR_G = null
    integer array DR_S
    integer array DR_A
    boolean array DR_Alt
    // ---- King Varian
    hashtable VR_HT = null
    timer VR_Clock = null
    // ---- Elune / Ragnok / Ysera
    hashtable H4_HT = null
    // ---- Hall of Legends II heroes
    hashtable H6_HT = null
    // ---- Hall of Legends II heroes (Anya, Gathios, Malande)
    hashtable H7_HT = null
    // ---- Alexstrasza (heroes12.py)
    hashtable AX_HT = null
    unit array AX_Soul
    unit AX_PullC = null
    group AX_Heroes = null
    // ---- Zovaal unsealing
    hashtable ZV_HT = null
    trigger trgZvShadow = null
    // ---- Xal'atath Voidflame stance
    hashtable VF_HT = null
    hashtable VF_HD = null
    trigger trgVfVoid = null
    group VF_G = null
    integer array VF_S
    integer array VF_A
    boolean array VF_Alt
    unit    moNew = null
    timer   moClock = null
    unit    array moU
    integer array moGold
    integer array moRef
    unit    jxNew = null
    timer   jxClock = null
    trigger trgJxDmg = null
    boolean jxBusy = false
    unit    array jxU
    real    array jxStance
    real    array jxCol
    // ---- VW: Varian Wrynn - Regal Presence and the trial of the Emperor of Mankind
    hashtable VW_HT = null
    group   VW_Heroes = null
    group   VW_Aura = null
    group   VW_Burn = null
    group   VW_Bear = null
    group   VW_Keep = null
    group   VW_Enum = null
    trigger VW_TrgDie = null
    integer VW_Hard = 0
    boolean VW_Busy = false
    integer VW_Phase = 0
    integer VW_NT = 0
    integer array VW_TFood
    integer array VW_TUnit
    integer array VW_TItem
    string  array VW_TIn
    string  array VW_TOut
    boolean array VW_TPure
    integer VW_NH = 0
    integer array VW_HId
    real    array VW_HArm
    real    array VW_HDmg
    real    array VW_HStr
    real    array VW_HAll
    integer array VW_HAArm
    integer array VW_HADmg
    integer array VW_HAAs
    integer array VW_HABld
    string  array VW_HName
    integer array VW_WArm
    integer array VW_WDmg
    integer array VW_WAs
    integer array VW_WBld
    integer array VW_PCode
hashtable LV_HT = null
endglobals

function Msg takes string s returns nothing
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 15.0, s)
endfunction

//---------------------------------------------------------------------------
//  divine items: a special effect on the bearer; the Heart of Dimensius transformation
//---------------------------------------------------------------------------
function Div_Detach takes item it returns nothing
    local integer h = GetHandleId(it)
    local integer k = 0
    loop
        exitwhen k > 2
        if HaveSavedHandle(divHT, h, k) then
            call DestroyEffect(LoadEffectHandle(divHT, h, k))
            call RemoveSavedHandle(divHT, h, k)
        endif
        set k = k + 1
    endloop
endfunction

function Div_Attach takes unit u, item it returns nothing
    local integer id = GetItemTypeId(it)
    local integer h = GetHandleId(it)
    if id == 'I160' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Human\\Brilliance\\Brilliance.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Other\\GeneralAuraTarget\\GeneralAuraTarget.mdl", u, "overhead"))
    elseif id == 'I161' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\TrueshotAura\\TrueshotAura.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Weapons\\PhoenixMissile\\Phoenix_Missile.mdl", u, "weapon"))
    elseif id == 'I162' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", u, "hand left"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", u, "hand right"))
        call SaveEffectHandle(divHT, h, 2, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\CommandAura\\CommandAura.mdl", u, "origin"))
    elseif id == 'I163' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Human\\DevotionAura\\DevotionAura.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", u, "overhead"))
    elseif id == 'I164' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Undead\\UnholyAura\\UnholyAura.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Other\\Doom\\DoomTarget.mdl", u, "overhead"))
    endif
endfunction

function Div_OnPick takes nothing returns nothing
    call Div_Detach(GetManipulatedItem())
    call Div_Attach(GetTriggerUnit(), GetManipulatedItem())
endfunction

function Div_OnDrop takes nothing returns nothing
    call Div_Detach(GetManipulatedItem())
endfunction

function Avatar_Restore takes unit hero, unit av, boolean survived returns nothing
    local real x = GetUnitX(hero)
    local real y = GetUnitY(hero)
    if not LoadBoolean(divHT, GetHandleId(hero), 9) then
        return
    endif
    call RemoveSavedBoolean(divHT, GetHandleId(hero), 9)
    if av != null then
        set x = GetUnitX(av)
        set y = GetUnitY(av)
        call RemoveSavedHandle(divHT, GetHandleId(av), 0)
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
    call SetUnitPosition(hero, x, y)
    call ShowUnit(hero, true)
    call PauseUnit(hero, false)
    call SetUnitInvulnerable(hero, false)
    if av != null and GetWidgetLife(av) > 0.405 then
        call RemoveUnit(av)
    endif
    if survived then
        call SelectUnitForPlayerSingle(hero, GetOwningPlayer(hero))
    else
        call KillUnit(hero)
    endif
endfunction

function Avatar_End takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    call Avatar_Restore(LoadUnitHandle(divHT, k, 0), LoadUnitHandle(divHT, k, 1), true)
    call FlushChildHashtable(divHT, k)
    call DestroyTimer(t)
    set t = null
endfunction

function Avatar_OnDeath takes nothing returns nothing
    local unit av = GetTriggerUnit()
    local unit hero = LoadUnitHandle(divHT, GetHandleId(av), 0)
    if hero != null then
        call Avatar_Restore(hero, av, false)
    endif
    set av = null
    set hero = null
endfunction

function Avatar_UnitOf takes integer abil returns integer
    if abil == 'A004' then
        return 'n005'
    elseif abil == 'A009' then
        return 'n006'
    elseif abil == 'A00A' then
        return 'n007'
    endif
    return 0
endfunction

function Avatar_NameOf takes integer abil returns string
    if abil == 'A004' then
        return "|cff9370dbDimensius|r"
    elseif abil == 'A009' then
        return "|cffc0a080a Migdol Golem|r"
    elseif abil == 'A00A' then
        return "|cffff6020Ragnaros|r"
    endif
    return ""
endfunction

function Avatar_Digit takes unit u, integer abil, integer digit returns nothing
    if digit > 0 then
        call UnitAddAbility(u, abil)
        call SetUnitAbilityLevel(u, abil, IMinBJ(digit, 9) + 1)
    endif
endfunction

// twice the bearer: exact hit points; damage and armor estimated from its attributes (no 1.24 natives for them)
function Avatar_Scale takes unit av, unit hero returns nothing
    local integer hp = (R2I(2.0 * GetUnitState(hero, UNIT_STATE_MAX_LIFE)) - R2I(GetUnitState(av, UNIT_STATE_MAX_LIFE))) / 10
    local integer s = IMaxBJ(GetHeroStr(hero, true), IMaxBJ(GetHeroAgi(hero, true), GetHeroInt(hero, true)))
    local integer dmg = 2 * (s + 8) - 1
    local integer arm = R2I(2.0 * (1.0 + 0.3 * GetHeroAgi(hero, true)) + 0.5)
    set hp = IMaxBJ(hp, 0)
    call Avatar_Digit(av, 'A0I1', ModuloInteger(hp, 10))
    call Avatar_Digit(av, 'A0I2', ModuloInteger(hp / 10, 10))
    call Avatar_Digit(av, 'A0I3', ModuloInteger(hp / 100, 10))
    call Avatar_Digit(av, 'A0I4', hp / 1000)
    call Avatar_Digit(av, 'A0I5', ModuloInteger(dmg, 10))
    call Avatar_Digit(av, 'A0I6', ModuloInteger(dmg / 10, 10))
    call Avatar_Digit(av, 'A0I7', dmg / 100)
    call Avatar_Digit(av, 'A0I8', ModuloInteger(arm, 10))
    call Avatar_Digit(av, 'A0I9', arm / 10)
    call SetUnitState(av, UNIT_STATE_LIFE, GetUnitState(av, UNIT_STATE_MAX_LIFE))
endfunction

function Avatar_IsScaled takes integer abil returns boolean
    return false
endfunction

function Avatar_OnCast takes nothing returns nothing
    local unit hero = GetTriggerUnit()
    local player p = GetOwningPlayer(hero)
    local unit av
    local timer t
    local integer uid = Avatar_UnitOf(GetSpellAbilityId())
    if uid == 0 or LoadBoolean(divHT, GetHandleId(hero), 9) then
        set hero = null
        return
    endif
    set av = CreateUnit(p, uid, GetUnitX(hero), GetUnitY(hero), GetUnitFacing(hero))
    if Avatar_IsScaled(GetSpellAbilityId()) then
        call Avatar_Scale(av, hero)
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(hero), GetUnitY(hero)))
    call SaveBoolean(divHT, GetHandleId(hero), 9, true)
    call ShowUnit(hero, false)
    call PauseUnit(hero, true)
    call SetUnitInvulnerable(hero, true)
    call SaveUnitHandle(divHT, GetHandleId(av), 0, hero)
    call TriggerRegisterUnitEvent(trgAvatarDie, av, EVENT_UNIT_DEATH)
    set t = CreateTimer()
    call SaveUnitHandle(divHT, GetHandleId(t), 0, hero)
    call SaveUnitHandle(divHT, GetHandleId(t), 1, av)
    call TimerStart(t, 60.0, false, function Avatar_End)
    call SelectUnitForPlayerSingle(av, p)
    call Msg(GetPlayerName(p) + " has become " + Avatar_NameOf(GetSpellAbilityId()) + "!")
    set hero = null
    set av = null
    set t = null
endfunction

// Fount of the Eternal (I160): besides endless mana, every spell of its bearer is ready again right after the cast.
// Only the spell that was cast, and never an item's own ability (Heart of Dimensius, relics, potions keep theirs).
// Uses the 1.31 natives (the user plays 1.31).
function Div_Fount takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if UnitHasItemOfTypeBJ(u, 'I160') and not BlzGetAbilityBooleanField(BlzGetUnitAbility(u, id), ABILITY_BF_ITEM_ABILITY) then
        call TriggerSleepAction(0.0)
        call BlzEndUnitAbilityCooldown(u, id)
    endif
    set u = null
endfunction

function SetupDivine takes nothing returns nothing
    local trigger tp = CreateTrigger()
    local trigger td = CreateTrigger()
    local trigger tc = CreateTrigger()
    local trigger tf = CreateTrigger()
    set divHT = InitHashtable()
    set trgAvatarDie = CreateTrigger()
    call TriggerAddAction(trgAvatarDie, function Avatar_OnDeath)
    call TriggerRegisterAnyUnitEventBJ(tp, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(tp, function Div_OnPick)
    call TriggerRegisterAnyUnitEventBJ(td, EVENT_PLAYER_UNIT_DROP_ITEM)
    call TriggerAddAction(td, function Div_OnDrop)
    call TriggerRegisterAnyUnitEventBJ(tc, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(tc, function Avatar_OnCast)
    call TriggerRegisterAnyUnitEventBJ(tf, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(tf, function Div_Fount)
    set tf = null
    set tp = null
    set td = null
    set tc = null
endfunction

//---------------------------------------------------------------------------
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
        exitwhen p >= 4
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
        exitwhen p >= 4
        set dmgWin[p * 10 + dmgSlot] = 0.0
        set p = p + 1
    endloop
endfunction

function Dmg_Reset takes nothing returns nothing
    local integer k = 0
    loop
        exitwhen k >= 4 * 10
        set dmgWin[k] = 0.0
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 4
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
        if p < 4 then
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
        call SpawnFoe(id, GetRandomReal(-500.0, 500.0), -2150.0 + GetRandomReal(-250.0, 250.0))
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
        set u = SpawnFoe(heroId[GetRandomInt(0, 49)], (k - 1.5) * 300.0, -2150.0)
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
        set u = CreateUnit(Player(p), heroId[k], 0.0 + (ModuloInteger(k, 8) - 3.5) * 150.0, 150.0 - (k / 8) * 150.0, 270.0)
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
    call LineUp_Label("Dwarves", -3190.0, 860.0)
    call LineUp_Add('Hmkg', -3150.0, 600.0)
    call LineUp_Add('H0MG', -3010.0, 600.0)
    call LineUp_Label("Humans and elves", -2770.0, 860.0)
    call LineUp_Add('Hpal', -2730.0, 600.0)
    call LineUp_Add('Hjai', -2590.0, 600.0)
    call LineUp_Add('Nbrn', -2450.0, 600.0)
    call LineUp_Add('Hblm', -2310.0, 600.0)
    call LineUp_Add('H0XA', -2170.0, 600.0)
    call LineUp_Add('H0VW', -2030.0, 600.0)
    call LineUp_Add('H0KL', -1890.0, 600.0)
    call LineUp_Add('H0AY', -1750.0, 600.0)
    call LineUp_Add('H0GA', -1610.0, 600.0)
    call LineUp_Add('H0MA', -1470.0, 600.0)
    call LineUp_Add('H0TY', -1330.0, 600.0)
    call LineUp_Add('H0WM', -1190.0, 600.0)
    call LineUp_Add('H0BM', -1050.0, 600.0)
    call LineUp_Label("Tall (night elf, draenei, demigod)", -810.0, 860.0)
    call LineUp_Add('Ewar', -770.0, 600.0)
    call LineUp_Add('Ulic', -630.0, 600.0)
    call LineUp_Add('Edem', -490.0, 600.0)
    call LineUp_Add('H0AL', -350.0, 600.0)
    call LineUp_Add('H0LK', -210.0, 600.0)
    call LineUp_Add('H0KY', -70.0, 600.0)
    call LineUp_Add('H0ZS', 70.0, 600.0)
    call LineUp_Add('H0DR', 210.0, 600.0)
    call LineUp_Add('H0EL', 350.0, 600.0)
    call LineUp_Add('H0YS', 490.0, 600.0)
    call LineUp_Add('H0XV', 630.0, 600.0)
    call LineUp_Add('H0YR', 770.0, 600.0)
    call LineUp_Add('H0DN', 910.0, 600.0)
    call LineUp_Add('H0MO', 1050.0, 600.0)
    call LineUp_Label("Mounted", 1290.0, 860.0)
    call LineUp_Add('Udea', 1330.0, 600.0)
    call LineUp_Add('Ofar', 1470.0, 600.0)
    call LineUp_Add('H0RB', 1610.0, 600.0)
    call LineUp_Label("Large (orc, troll, titan)", 1850.0, 860.0)
    call LineUp_Add('Obla', 1890.0, 600.0)
    call LineUp_Add('Oshd', 2030.0, 600.0)
    call LineUp_Add('Otch', 2170.0, 600.0)
    call LineUp_Add('H0DK', 2310.0, 600.0)
    call LineUp_Add('H0JX', 2450.0, 600.0)
    call LineUp_Add('H0ZV', 2590.0, 600.0)
    call LineUp_Label("Huge (demon lord)", 2830.0, 860.0)
    call LineUp_Add('Nplh', 2870.0, 600.0)
    call LineUp_Add('H0ZU', 3010.0, 600.0)
    call Msg("Size line-up: Blizzard heroes first in each group, then the custom ones. Menu again to remove.")
endfunction

function SpawnArmy takes integer p returns nothing
    local integer k = 0
    loop
        exitwhen k >= 14
        if k < 8 then
            call CreateUnit(Player(p), 'hfoo', 0.0 + GetRandomReal(-300.0, 300.0), 150.0 - 450.0, 270.0)
        elseif k < 12 then
            call CreateUnit(Player(p), 'hrif', 0.0 + GetRandomReal(-300.0, 300.0), 150.0 - 600.0, 270.0)
        else
            call CreateUnit(Player(p), 'hmpr', 0.0 + GetRandomReal(-200.0, 200.0), 150.0 - 700.0, 270.0)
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
    call DestroyGroup(g)
    set g = null
endfunction

function GiveGold takes player pl returns nothing
    call SetPlayerState(pl, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(pl, PLAYER_STATE_RESOURCE_GOLD) + 500000)
    call SetPlayerState(pl, PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(pl, PLAYER_STATE_RESOURCE_LUMBER) + 500000)
endfunction

//---------------------------------------------------------------------------
//  menu (ESC or -menu), generated by menu_code(): never more than 10 buttons on a page
//---------------------------------------------------------------------------
function Menu_Add takes integer p, string s returns nothing
    set dbtn[p * 16 + dlgCount[p]] = DialogAddButton(dlg[p], s, 0)
    set dlgCount[p] = dlgCount[p] + 1
endfunction

function SpawnOne takes integer p, integer id, integer n, boolean pick returns nothing
    local unit u = CreateUnit(Player(p), id, 0.0 + (ModuloInteger(n, 8) - 3.5) * 150.0, 150.0 - (n / 8) * 150.0, 270.0)
    if pick then
        call SelectUnitForPlayerSingle(u, Player(p))
    endif
    set u = null
endfunction

function Menu_Show takes integer p, integer page returns nothing
    call DialogClear(dlg[p])
    set dlgCount[p] = 0
    set dlgPage[p] = page
    if page == 0 then
        call DialogSetMessage(dlg[p], "Test Sandbox")
        call Menu_Add(p, "Heroes...")
        call Menu_Add(p, "Enemies: dummies and waves...")
        call Menu_Add(p, "Enemies: bosses...")
        call Menu_Add(p, "Selected heroes: levels, refresh...")
        call Menu_Add(p, "Your army: footmen, riflemen, priests")
        call Menu_Add(p, "+500000 gold and lumber")
        call Menu_Add(p, "Reset damage meter")
        call Menu_Add(p, "Size line-up (on / off)")
        call Menu_Add(p, "Close")
    elseif page == 1 then
        call DialogSetMessage(dlg[p], "Heroes")
        call Menu_Add(p, "Human / Orc")
        call Menu_Add(p, "Undead / Night Elf")
        call Menu_Add(p, "Neutral (tavern)")
        call Menu_Add(p, "Light & Alliance I")
        call Menu_Add(p, "Light & Alliance II")
        call Menu_Add(p, "Death & Shadow I")
        call Menu_Add(p, "Death & Shadow II")
        call Menu_Add(p, "Void, Demons & Wilds")
        call Menu_Add(p, "All 50 heroes")
        call Menu_Add(p, "Back")
    elseif page == 2 then
        call DialogSetMessage(dlg[p], "Selected heroes")
        call Menu_Add(p, "+1 level")
        call Menu_Add(p, "Level 10")
        call Menu_Add(p, "Refresh (HP, mana, cooldowns)")
        call Menu_Add(p, "Wound (25% HP, no mana)")
        call Menu_Add(p, "Back")
    elseif page == 3 then
        call DialogSetMessage(dlg[p], "Enemies: dummies and waves")
        call Menu_Add(p, "Training Dummy x5 (0 armor)")
        call Menu_Add(p, "Hero Dummy x3 (hero armor 10)")
        call Menu_Add(p, "Heavy Dummy x3 (armor 50)")
        call Menu_Add(p, "Infantry: footmen + grunts")
        call Menu_Add(p, "Heavies: knights, tauren, giants")
        call Menu_Add(p, "Air: gryphons, wyrms, chimaeras")
        call Menu_Add(p, "4 enemy heroes (level 10)")
        call Menu_Add(p, "Clear all enemies")
        call Menu_Add(p, "Back")
    elseif page == 4 then
        call DialogSetMessage(dlg[p], "Enemies: bosses")
        call Menu_Add(p, "Vault guardians")
        call Menu_Add(p, "Dimensius")
        call Menu_Add(p, "Migdol Golem (relic avatar)")
        call Menu_Add(p, "Ragnaros (relic avatar)")
        call Menu_Add(p, "Clear all enemies")
        call Menu_Add(p, "Back")
    elseif page == 5 then
        call DialogSetMessage(dlg[p], "Human / Orc")
        call Menu_Add(p, "Paladin")
        call Menu_Add(p, "Archmage")
        call Menu_Add(p, "Mountain King")
        call Menu_Add(p, "Blood Mage")
        call Menu_Add(p, "Blademaster")
        call Menu_Add(p, "Far Seer")
        call Menu_Add(p, "Tauren Chieftain")
        call Menu_Add(p, "Shadow Hunter")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 6 then
        call DialogSetMessage(dlg[p], "Undead / Night Elf")
        call Menu_Add(p, "Death Knight")
        call Menu_Add(p, "Lich")
        call Menu_Add(p, "Dreadlord")
        call Menu_Add(p, "Crypt Lord")
        call Menu_Add(p, "Keeper of the Grove")
        call Menu_Add(p, "Priestess of the Moon")
        call Menu_Add(p, "Demon Hunter")
        call Menu_Add(p, "Warden")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 7 then
        call DialogSetMessage(dlg[p], "Neutral (tavern)")
        call Menu_Add(p, "Naga Sea Witch")
        call Menu_Add(p, "Dark Ranger")
        call Menu_Add(p, "Pandaren Brewmaster")
        call Menu_Add(p, "Pit Lord")
        call Menu_Add(p, "Beastmaster")
        call Menu_Add(p, "Goblin Tinker")
        call Menu_Add(p, "Firelord")
        call Menu_Add(p, "Goblin Alchemist")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 8 then
        call DialogSetMessage(dlg[p], "Light & Alliance I")
        call Menu_Add(p, "Kyrestia")
        call Menu_Add(p, "Magni")
        call Menu_Add(p, "Varian")
        call Menu_Add(p, "Yrel")
        call Menu_Add(p, "Gathios")
        call Menu_Add(p, "Malande")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 9 then
        call DialogSetMessage(dlg[p], "Light & Alliance II")
        call Menu_Add(p, "Winter Mage")
        call Menu_Add(p, "Elune")
        call Menu_Add(p, "Ysera")
        call Menu_Add(p, "Tyrande")
        call Menu_Add(p, "Blademistress")
        call Menu_Add(p, "Alexstrasza")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 10 then
        call DialogSetMessage(dlg[p], "Death & Shadow I")
        call Menu_Add(p, "Lich King")
        call Menu_Add(p, "Keleseth")
        call Menu_Add(p, "Ragnok")
        call Menu_Add(p, "Mor'Ladim")
        call Menu_Add(p, "Anya")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 11 then
        call DialogSetMessage(dlg[p], "Death & Shadow II")
        call Menu_Add(p, "Denathrius")
        call Menu_Add(p, "Zarah'Shar")
        call Menu_Add(p, "Zovaal")
        call Menu_Add(p, "Zovaal Unbound")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    elseif page == 12 then
        call DialogSetMessage(dlg[p], "Void, Demons & Wilds")
        call Menu_Add(p, "Xal'atath")
        call Menu_Add(p, "Xavius")
        call Menu_Add(p, "Drakuru")
        call Menu_Add(p, "Deathrose")
        call Menu_Add(p, "Jan-xi")
        call Menu_Add(p, "All of them")
        call Menu_Add(p, "Back")
    endif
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
    if pg == 0 then
        if k == 0 then
            call Menu_Show(p, 1)
        elseif k == 1 then
            call Menu_Show(p, 3)
        elseif k == 2 then
            call Menu_Show(p, 4)
        elseif k == 3 then
            call Menu_Show(p, 2)
        elseif k == 4 then
            call SpawnArmy(p)
        elseif k == 5 then
            call GiveGold(pl)
        elseif k == 6 then
            call Dmg_Reset()
        elseif k == 7 then
            call LineUp_Toggle()
        endif
    elseif pg == 1 then
        if k == 0 then
            call Menu_Show(p, 5)
        elseif k == 1 then
            call Menu_Show(p, 6)
        elseif k == 2 then
            call Menu_Show(p, 7)
        elseif k == 3 then
            call Menu_Show(p, 8)
        elseif k == 4 then
            call Menu_Show(p, 9)
        elseif k == 5 then
            call Menu_Show(p, 10)
        elseif k == 6 then
            call Menu_Show(p, 11)
        elseif k == 7 then
            call Menu_Show(p, 12)
        elseif k == 8 then
            call SpawnHeroes(p, 0, 49)
        elseif k == 9 then
            call Menu_Show(p, 0)
        endif
    elseif pg == 2 then
        if k == 0 then
            call Sel_Do(pl, 1, 1)
        elseif k == 1 then
            call Sel_Do(pl, 2, 10)
        elseif k == 2 then
            call Sel_Do(pl, 3, 0)
        elseif k == 3 then
            call Sel_Do(pl, 4, 0)
        elseif k == 4 then
            call Menu_Show(p, 0)
        endif
    elseif pg == 3 then
        if k == 0 then
            call SpawnDummies('n020', 5, -1000.0)
        elseif k == 1 then
            call SpawnDummies('n021', 3, -1350.0)
        elseif k == 2 then
            call SpawnDummies('n022', 3, -1700.0)
        elseif k == 3 then
            call SpawnWave('hfoo', 12)
            call SpawnWave('ogru', 12)
        elseif k == 4 then
            call SpawnWave('hkni', 4)
            call SpawnWave('otau', 4)
            call SpawnWave('uabo', 3)
            call SpawnWave('emtg', 3)
        elseif k == 5 then
            call SpawnWave('hgry', 6)
            call SpawnWave('ufro', 4)
            call SpawnWave('echm', 4)
        elseif k == 6 then
            call SpawnEnemyHeroes()
        elseif k == 7 then
            call ClearEnemies()
        elseif k == 8 then
            call Menu_Show(p, 0)
        endif
    elseif pg == 4 then
        if k == 0 then
            call SpawnWave('n002', 1)
            call SpawnWave('n003', 1)
            call SpawnWave('n004', 2)
        elseif k == 1 then
            call SpawnWave('n005', 1)
        elseif k == 2 then
            call SpawnWave('n006', 1)
        elseif k == 3 then
            call SpawnWave('n007', 1)
        elseif k == 4 then
            call ClearEnemies()
        elseif k == 5 then
            call Menu_Show(p, 0)
        endif
    elseif pg == 5 then
        if k == 0 then
            call SpawnOne(p, 'Hpal', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'Hamg', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'Hmkg', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'Hblm', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'Obla', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'Ofar', 0, true)
        elseif k == 6 then
            call SpawnOne(p, 'Otch', 0, true)
        elseif k == 7 then
            call SpawnOne(p, 'Oshd', 0, true)
        elseif k == 8 then
            call SpawnOne(p, 'Hpal', 0, false)
            call SpawnOne(p, 'Hamg', 1, false)
            call SpawnOne(p, 'Hmkg', 2, false)
            call SpawnOne(p, 'Hblm', 3, false)
            call SpawnOne(p, 'Obla', 4, false)
            call SpawnOne(p, 'Ofar', 5, false)
            call SpawnOne(p, 'Otch', 6, false)
            call SpawnOne(p, 'Oshd', 7, false)
        elseif k == 9 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 6 then
        if k == 0 then
            call SpawnOne(p, 'Udea', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'Ulic', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'Udre', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'Ucrl', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'Ekee', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'Emoo', 0, true)
        elseif k == 6 then
            call SpawnOne(p, 'Edem', 0, true)
        elseif k == 7 then
            call SpawnOne(p, 'Ewar', 0, true)
        elseif k == 8 then
            call SpawnOne(p, 'Udea', 0, false)
            call SpawnOne(p, 'Ulic', 1, false)
            call SpawnOne(p, 'Udre', 2, false)
            call SpawnOne(p, 'Ucrl', 3, false)
            call SpawnOne(p, 'Ekee', 4, false)
            call SpawnOne(p, 'Emoo', 5, false)
            call SpawnOne(p, 'Edem', 6, false)
            call SpawnOne(p, 'Ewar', 7, false)
        elseif k == 9 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 7 then
        if k == 0 then
            call SpawnOne(p, 'Nngs', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'Nbrn', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'Npbm', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'Nplh', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'Nbst', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'Ntin', 0, true)
        elseif k == 6 then
            call SpawnOne(p, 'Nfir', 0, true)
        elseif k == 7 then
            call SpawnOne(p, 'Nalc', 0, true)
        elseif k == 8 then
            call SpawnOne(p, 'Nngs', 0, false)
            call SpawnOne(p, 'Nbrn', 1, false)
            call SpawnOne(p, 'Npbm', 2, false)
            call SpawnOne(p, 'Nplh', 3, false)
            call SpawnOne(p, 'Nbst', 4, false)
            call SpawnOne(p, 'Ntin', 5, false)
            call SpawnOne(p, 'Nfir', 6, false)
            call SpawnOne(p, 'Nalc', 7, false)
        elseif k == 9 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 8 then
        if k == 0 then
            call SpawnOne(p, 'H0KY', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'H0MG', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'H0VW', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'H0YR', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'H0GA', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'H0MA', 0, true)
        elseif k == 6 then
            call SpawnOne(p, 'H0KY', 0, false)
            call SpawnOne(p, 'H0MG', 1, false)
            call SpawnOne(p, 'H0VW', 2, false)
            call SpawnOne(p, 'H0YR', 3, false)
            call SpawnOne(p, 'H0GA', 4, false)
            call SpawnOne(p, 'H0MA', 5, false)
        elseif k == 7 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 9 then
        if k == 0 then
            call SpawnOne(p, 'H0WM', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'H0EL', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'H0YS', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'H0TY', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'H0BM', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'H0AL', 0, true)
        elseif k == 6 then
            call SpawnOne(p, 'H0WM', 0, false)
            call SpawnOne(p, 'H0EL', 1, false)
            call SpawnOne(p, 'H0YS', 2, false)
            call SpawnOne(p, 'H0TY', 3, false)
            call SpawnOne(p, 'H0BM', 4, false)
            call SpawnOne(p, 'H0AL', 5, false)
        elseif k == 7 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 10 then
        if k == 0 then
            call SpawnOne(p, 'H0LK', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'H0KL', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'H0RB', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'H0MO', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'H0AY', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'H0LK', 0, false)
            call SpawnOne(p, 'H0KL', 1, false)
            call SpawnOne(p, 'H0RB', 2, false)
            call SpawnOne(p, 'H0MO', 3, false)
            call SpawnOne(p, 'H0AY', 4, false)
        elseif k == 6 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 11 then
        if k == 0 then
            call SpawnOne(p, 'H0DN', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'H0ZS', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'H0ZV', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'H0ZU', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'H0DN', 0, false)
            call SpawnOne(p, 'H0ZS', 1, false)
            call SpawnOne(p, 'H0ZV', 2, false)
            call SpawnOne(p, 'H0ZU', 3, false)
        elseif k == 5 then
            call Menu_Show(p, 1)
        endif
    elseif pg == 12 then
        if k == 0 then
            call SpawnOne(p, 'H0XA', 0, true)
        elseif k == 1 then
            call SpawnOne(p, 'H0XV', 0, true)
        elseif k == 2 then
            call SpawnOne(p, 'H0DK', 0, true)
        elseif k == 3 then
            call SpawnOne(p, 'H0DR', 0, true)
        elseif k == 4 then
            call SpawnOne(p, 'H0JX', 0, true)
        elseif k == 5 then
            call SpawnOne(p, 'H0XA', 0, false)
            call SpawnOne(p, 'H0XV', 1, false)
            call SpawnOne(p, 'H0DK', 2, false)
            call SpawnOne(p, 'H0DR', 3, false)
            call SpawnOne(p, 'H0JX', 4, false)
        elseif k == 6 then
            call Menu_Show(p, 1)
        endif
    endif
    set pl = null
    set bt = null
endfunction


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
    set heroId[0] = 'Hpal'
    set heroName[0] = "Paladin"
    set heroId[1] = 'Hamg'
    set heroName[1] = "Archmage"
    set heroId[2] = 'Hmkg'
    set heroName[2] = "Mountain King"
    set heroId[3] = 'Hblm'
    set heroName[3] = "Blood Mage"
    set heroId[4] = 'Obla'
    set heroName[4] = "Blademaster"
    set heroId[5] = 'Ofar'
    set heroName[5] = "Far Seer"
    set heroId[6] = 'Otch'
    set heroName[6] = "Tauren Chieftain"
    set heroId[7] = 'Oshd'
    set heroName[7] = "Shadow Hunter"
    set heroId[8] = 'Udea'
    set heroName[8] = "Death Knight"
    set heroId[9] = 'Ulic'
    set heroName[9] = "Lich"
    set heroId[10] = 'Udre'
    set heroName[10] = "Dreadlord"
    set heroId[11] = 'Ucrl'
    set heroName[11] = "Crypt Lord"
    set heroId[12] = 'Ekee'
    set heroName[12] = "Keeper of the Grove"
    set heroId[13] = 'Emoo'
    set heroName[13] = "Priestess of the Moon"
    set heroId[14] = 'Edem'
    set heroName[14] = "Demon Hunter"
    set heroId[15] = 'Ewar'
    set heroName[15] = "Warden"
    set heroId[16] = 'Nngs'
    set heroName[16] = "Naga Sea Witch"
    set heroId[17] = 'Nbrn'
    set heroName[17] = "Dark Ranger"
    set heroId[18] = 'Npbm'
    set heroName[18] = "Pandaren Brewmaster"
    set heroId[19] = 'Nplh'
    set heroName[19] = "Pit Lord"
    set heroId[20] = 'Nbst'
    set heroName[20] = "Beastmaster"
    set heroId[21] = 'Ntin'
    set heroName[21] = "Goblin Tinker"
    set heroId[22] = 'Nfir'
    set heroName[22] = "Firelord"
    set heroId[23] = 'Nalc'
    set heroName[23] = "Goblin Alchemist"
    set heroId[24] = 'H0LK'
    set heroName[24] = "Lich King"
    set heroId[25] = 'H0KY'
    set heroName[25] = "Kyrestia"
    set heroId[26] = 'H0MG'
    set heroName[26] = "Magni"
    set heroId[27] = 'H0XA'
    set heroName[27] = "Xal'atath"
    set heroId[28] = 'H0DK'
    set heroName[28] = "Drakuru"
    set heroId[29] = 'H0BM'
    set heroName[29] = "Blademistress"
    set heroId[30] = 'H0ZS'
    set heroName[30] = "Zarah'Shar"
    set heroId[31] = 'H0DR'
    set heroName[31] = "Deathrose"
    set heroId[32] = 'H0VW'
    set heroName[32] = "Varian"
    set heroId[33] = 'H0EL'
    set heroName[33] = "Elune"
    set heroId[34] = 'H0RB'
    set heroName[34] = "Ragnok"
    set heroId[35] = 'H0YS'
    set heroName[35] = "Ysera"
    set heroId[36] = 'H0KL'
    set heroName[36] = "Keleseth"
    set heroId[37] = 'H0XV'
    set heroName[37] = "Xavius"
    set heroId[38] = 'H0YR'
    set heroName[38] = "Yrel"
    set heroId[39] = 'H0DN'
    set heroName[39] = "Denathrius"
    set heroId[40] = 'H0ZV'
    set heroName[40] = "Zovaal"
    set heroId[41] = 'H0JX'
    set heroName[41] = "Jan-xi"
    set heroId[42] = 'H0AY'
    set heroName[42] = "Anya"
    set heroId[43] = 'H0GA'
    set heroName[43] = "Gathios"
    set heroId[44] = 'H0MA'
    set heroName[44] = "Malande"
    set heroId[45] = 'H0MO'
    set heroName[45] = "Mor'Ladim"
    set heroId[46] = 'H0TY'
    set heroName[46] = "Tyrande"
    set heroId[47] = 'H0WM'
    set heroName[47] = "Winter Mage"
    set heroId[48] = 'H0AL'
    set heroName[48] = "Alexstrasza"
    set heroId[49] = 'H0ZU'
    set heroName[49] = "Zovaal Unbound"
endfunction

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
    call Shop('n011', -2240.0, 1700.0, "Stat Shop")
    call Shop('n012', -1600.0, 1700.0, "Stats & Auras")
    call Shop('n013', -960.0, 1700.0, "Orbs & Wards")
    call Shop('n014', -320.0, 1700.0, "Active Items")
    call Shop('n015', 320.0, 1700.0, "Recovery")
    call Shop('n016', 960.0, 1700.0, "Regen & Summons")
    call Shop('n017', 1600.0, 1700.0, "Speed")
    call Shop('n018', 2240.0, 1700.0, "Fun & Utility")
    call Shop('n010', -1536.0, 950.0, "Legendary Armory")
    call Shop('n019', -768.0, 950.0, "Relics I")
    call Shop('n01A', 0.0, 950.0, "Relics II")
    call Shop('n01B', 768.0, 950.0, "Divine Vault")
    call Shop('n01C', 1536.0, 950.0, "Odds & Ends")
    call Shop('n0T4', -2240.0, 2450.0, "Altar of Kings")
    call Shop('n0T5', -1600.0, 2450.0, "Altar of Storms")
    call Shop('n0T6', -960.0, 2450.0, "Altar of Darkness")
    call Shop('n0T7', -320.0, 2450.0, "Altar of Elders")
    call Shop('n0T8', 320.0, 2450.0, "Tavern")
    call Shop('n0T1', 960.0, 2450.0, "Hall of Light")
    call Shop('n0T2', 1600.0, 2450.0, "Hall of the Dead")
    call Shop('n0T3', 2240.0, 2450.0, "Hall of the Void")
endfunction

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
        exitwhen p >= 4
        set dlg[p] = DialogCreate()
        call TriggerRegisterDialogEvent(trgMenu, dlg[p])
        call TriggerRegisterPlayerEvent(te, Player(p), EVENT_PLAYER_END_CINEMATIC)
        call TriggerRegisterPlayerChatEvent(tc, Player(p), "-", false)
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, 500000)
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, 500000)
            call CreateUnit(Player(p), 'htow', -2600.0, 400.0 - p * 640.0, 270.0)
            call SetPlayerState(Player(p), PLAYER_STATE_FOOD_CAP_CEILING, 400)
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP, 400)
            if GetLocalPlayer() == Player(p) then
                call SetCameraPosition(0.0, 150.0 - 200.0)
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
        exitwhen p >= 4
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
        exitwhen p >= 4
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
    call SetPlayerStartLocation(Player(0), 0)
    call ForcePlayerStartLocation(Player(0), 0)
    call SetPlayerColor(Player(0), ConvertPlayerColor(0))
    call SetPlayerRacePreference(Player(0), RACE_PREF_HUMAN)
    call SetPlayerRaceSelectable(Player(0), true)
    call SetPlayerController(Player(0), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(1), 1)
    call ForcePlayerStartLocation(Player(1), 1)
    call SetPlayerColor(Player(1), ConvertPlayerColor(1))
    call SetPlayerRacePreference(Player(1), RACE_PREF_HUMAN)
    call SetPlayerRaceSelectable(Player(1), true)
    call SetPlayerController(Player(1), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(2), 2)
    call ForcePlayerStartLocation(Player(2), 2)
    call SetPlayerColor(Player(2), ConvertPlayerColor(2))
    call SetPlayerRacePreference(Player(2), RACE_PREF_HUMAN)
    call SetPlayerRaceSelectable(Player(2), true)
    call SetPlayerController(Player(2), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(3), 3)
    call ForcePlayerStartLocation(Player(3), 3)
    call SetPlayerColor(Player(3), ConvertPlayerColor(3))
    call SetPlayerRacePreference(Player(3), RACE_PREF_HUMAN)
    call SetPlayerRaceSelectable(Player(3), true)
    call SetPlayerController(Player(3), MAP_CONTROL_USER)
endfunction

function InitCustomTeams takes nothing returns nothing
    call SetPlayerTeam(Player(0), 0)
    call SetPlayerState(Player(0), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(1), 0)
    call SetPlayerState(Player(1), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(2), 0)
    call SetPlayerState(Player(2), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(3), 0)
    call SetPlayerState(Player(3), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(2), true)
endfunction

//===========================================================================
//  The Lich King - spells from "Lich King Spellpack v1.03" by Maker (ported, ids remapped)
//===========================================================================
function LK_InitGlobals takes nothing returns nothing
    local integer i= 0
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_CI_Reals[i]=0
        set i=i + 1
    endloop

    set udg_CI_Group=CreateGroup()
    set udg_CI_SFX_Group=CreateGroup()
    set udg_Temp_Real_1=0
    set udg_Temp_Real_3=0
    set udg_Temp_Real_2=0
    set udg_Temp_Group_1=CreateGroup()
    set udg_CI_Frozen=CreateGroup()
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_DW_Reals[i]=0
        set i=i + 1
    endloop

    set udg_DW_Group=CreateGroup()
    set udg_DW_Effects=CreateGroup()
    set udg_Temp_Integer_1=0
    set udg_Temp_Real_4=0
    set udg_Temp_Real_5=0
    set udg_DR_Group=CreateGroup()
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_DR_Reals[i]=0
        set i=i + 1
    endloop

    set udg_FH_Group=CreateGroup()
    set udg_Temp_Integer_2=0
    set udg_Temp_Group_2=CreateGroup()
    set udg_NW_Loop=CreateGroup()
    set udg_loopA=0
    set udg_Temp_String_1=""
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_NW_Reals[i]=0
        set i=i + 1
    endloop

    set udg_NW_Lightning=""
    set udg_MI_Group=CreateGroup()
    set udg_MI_Lightning=""
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_MI_Reals[i]=0
        set i=i + 1
    endloop

    set udg_FH_Loop_Group_1=CreateGroup()
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_FH_Reals[i]=0
        set i=i + 1
    endloop

    set udg_Temp_Real_6=0
    set udg_DR_Dummy_Group=CreateGroup()
    set udg_FH_Charge_Group=CreateGroup()
    set udg_FH_Knockback_Group=CreateGroup()
    set udg_FH_Loop_Group_2=CreateGroup()
    set udg_CI_Dummies=CreateGroup()
    set udg_NW_Dummies=CreateGroup()
endfunction

//===========================================================================
// Trigger: DW Initialize
//===========================================================================
function Trig_DW_Initialize_Actions takes nothing returns nothing
    // --------------------
    call InitHashtableBJ()
    set udg_DW_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // Range
    set udg_DW_Reals[0]=700.00
    // --------------------
    // Base damage per second
    set udg_DW_Reals[1]=18.00
    // --------------------
    // Ability level bonus damage per second
    set udg_DW_Reals[2]=12.00
    // --------------------
    // Damage over time duration
    set udg_DW_Reals[3]=6.00
    // --------------------
    // Angle of effects, the width of the cone is this times two in angles
    set udg_DW_Reals[4]=30.00
    // --------------------
    // Damage intelligence modifier
    // 1 means every point in int increases the damage by 1 %.
    set udg_DW_Reals[5]=1.00
    // --------------------
    // Chance to confuse, base
    set udg_DW_Reals[6]=15.00
    // --------------------
    // Chance to confuse, ability level bonus
    set udg_DW_Reals[7]=5.00
    // --------------------
    // Don't change these
    set udg_DW_Reals[1]=( udg_DW_Reals[1] / 10.00 )
    set udg_DW_Reals[2]=( udg_DW_Reals[2] / 10.00 )
endfunction

//===========================================================================
function InitTrig_DW_Initialize takes nothing returns nothing
    set gg_trg_DW_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_DW_Initialize, 0.00)
    call TriggerAddAction(gg_trg_DW_Initialize, function Trig_DW_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Distortion Wave
//===========================================================================
function Trig_Distortion_Wave_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L1' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Distortion_Wave_Func012002003001 takes nothing returns boolean
    return ( IsPlayerEnemy(GetOwningPlayer(GetFilterUnit()), GetOwningPlayer(udg_Temp_Unit_1)) == true )
endfunction

function Trig_Distortion_Wave_Func012002003002 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_Distortion_Wave_Func012002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_Distortion_Wave_Func012002003001(), Trig_Distortion_Wave_Func012002003002())
endfunction

function Trig_Distortion_Wave_Func013Func006C takes nothing returns boolean
    if ( not ( CosBJ(( udg_Temp_Real_1 - AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_3) )) > CosBJ(udg_DW_Reals[4]) ) ) then
        return false
    endif
    return true
endfunction

function Trig_Distortion_Wave_Func013A takes nothing returns nothing
    set udg_Temp_Unit_2=GetEnumUnit()
    set udg_Temp_Loc_3=GetUnitLoc(udg_Temp_Unit_2)
    // --------------------
    // Check if the units are inside the cone
    // --------------------
    if ( Trig_Distortion_Wave_Func013Func006C() ) then
        // --------------------
        // Create dummy and order it to cast slow on picked units
        // --------------------
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
        set udg_Temp_Unit_3=GetLastCreatedUnit()
        call UnitAddAbilityBJ('A0L2', udg_Temp_Unit_3)
        call SetUnitAbilityLevelSwapped('A0L2', udg_Temp_Unit_3, udg_Temp_Integer_1)
        call IssueTargetOrderBJ(udg_Temp_Unit_3, "cripple", udg_Temp_Unit_2)
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', udg_Temp_Unit_3)
        // --------------------
        call SaveRealBJ(0.00, StringHashBJ("time"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        call SaveRealBJ(udg_DW_Reals[3], StringHashBJ("loops"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        call SaveUnitHandleBJ(udg_Temp_Unit_1, StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        call GroupAddUnitSimple(udg_Temp_Unit_2, udg_DW_Group)
    else
    endif
    call RemoveLocation(udg_Temp_Loc_3)
endfunction

function Trig_Distortion_Wave_Func020A takes nothing returns nothing
    set udg_Temp_Group_2=CreateGroup()
    call GroupAddGroup(udg_Temp_Group_1, udg_Temp_Group_2)
    call GroupRemoveUnitSimple(GetEnumUnit(), udg_Temp_Group_2)
    call IssueTargetOrderBJ(GetEnumUnit(), "attackonce", GroupPickRandomUnit(udg_Temp_Group_2))
    call DestroyGroup(udg_Temp_Group_2)
endfunction

function Trig_Distortion_Wave_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Loc_2=GetSpellTargetLoc()
    set udg_Temp_Real_1=AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
    set udg_Temp_Integer_1=GetUnitAbilityLevelSwapped('A0L1', udg_Temp_Unit_1)
    // --------------------
    // Calculate damage
    set udg_Temp_Real_2=( ( udg_DW_Reals[1] + ( I2R(udg_Temp_Integer_1) * udg_DW_Reals[2] ) ) * ( 1 + ( I2R(GetHeroStatBJ(bj_HEROSTAT_INT, udg_Temp_Unit_1, true)) / ( 100.00 / udg_DW_Reals[5] ) ) ) )
    // --------------------
    set udg_Temp_Group_1=GetUnitsInRangeOfLocMatching(udg_DW_Reals[0], udg_Temp_Loc_1, Condition(function Trig_Distortion_Wave_Func012002003))
    call ForGroupBJ(udg_Temp_Group_1, function Trig_Distortion_Wave_Func013A)
    // --------------------
    // These are used to create the effects on ground
    // --------------------
    call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetTriggerUnit()), udg_DW_Hash)
    call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("angle"), GetHandleIdBJ(GetTriggerUnit()), udg_DW_Hash)
    // --------------------
    call ForGroupBJ(udg_DW_Group, function Trig_Distortion_Wave_Func020A)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_DW_Effects)
    // --------------------
    call EnableTrigger(gg_trg_DW_Ground_Effects)
    // --------------------
    call DestroyGroup(udg_Temp_Group_1)
    call RemoveLocation(udg_Temp_Loc_1)
    call RemoveLocation(udg_Temp_Loc_2)
endfunction

//===========================================================================
function InitTrig_Distortion_Wave takes nothing returns nothing
    set gg_trg_Distortion_Wave=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Distortion_Wave, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Distortion_Wave, Condition(function Trig_Distortion_Wave_Conditions))
    call TriggerAddAction(gg_trg_Distortion_Wave, function Trig_Distortion_Wave_Actions)
endfunction

//===========================================================================
// Trigger: DW Ground Effects
//===========================================================================
function Trig_DW_Ground_Effects_Func001Func003Func020C takes nothing returns boolean
    if ( not ( CountUnitsInGroup(udg_DW_Effects) == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Ground_Effects_Func001Func003C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 < 10 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Ground_Effects_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
    if ( Trig_DW_Ground_Effects_Func001Func003C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        // --------------------
        set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, 128.00, udg_Temp_Real_1)
        // --------------------
        call SaveRealBJ(( udg_Temp_Real_2 + 1 ), StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        // Create effects
        // --------------------
        set bj_forLoopAIndex=0
        set bj_forLoopAIndexEnd=( R2I(udg_DW_Reals[4]) / 2 )
        loop
            exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
            set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_2, ( udg_Temp_Real_2 * 70.00 ), ( ( udg_Temp_Real_1 - udg_DW_Reals[4] ) + ( I2R(GetForLoopIndexA()) * 4.00 ) ))
            // --------------------
            call AddSpecialEffectLocBJ(udg_Temp_Loc_3, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayTarget.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectLocBJ(udg_Temp_Loc_3, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // --------------------
            call RemoveLocation(udg_Temp_Loc_3)
            set bj_forLoopAIndex=bj_forLoopAIndex + 1
        endloop
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DW_Effects)
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        call EnableTrigger(gg_trg_DW_Burn)
        // --------------------
        if ( Trig_DW_Ground_Effects_Func001Func003Func020C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DW_Ground_Effects_Actions takes nothing returns nothing
    call ForGroupBJ(udg_DW_Effects, function Trig_DW_Ground_Effects_Func001A)
endfunction

//===========================================================================
function InitTrig_DW_Ground_Effects takes nothing returns nothing
    set gg_trg_DW_Ground_Effects=CreateTrigger()
    call DisableTrigger(gg_trg_DW_Ground_Effects)
    call TriggerRegisterTimerEventPeriodic(gg_trg_DW_Ground_Effects, 0.05)
    call TriggerAddAction(gg_trg_DW_Ground_Effects, function Trig_DW_Ground_Effects_Actions)
endfunction

//===========================================================================
// Trigger: DW Burn
//===========================================================================
function Trig_DW_Burn_Func001Func005Func005C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005Func006Func014C takes nothing returns boolean
    if ( not ( GetRandomReal(1.00, 100.00) <= ( udg_DW_Reals[6] + ( udg_DW_Reals[7] * I2R(GetUnitAbilityLevelSwapped('A0L1', udg_Temp_Unit_2)) ) ) ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005Func010C takes nothing returns boolean
    if ( not ( CountUnitsInGroup(udg_DW_Group) == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    // --------------------
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("loops"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
    // --------------------
    if ( Trig_DW_Burn_Func001Func005C() ) then
        // --------------------
        set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("time"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        if ( Trig_DW_Burn_Func001Func005Func005C() ) then
            call UnitDamageTargetBJ(udg_Temp_Unit_2, udg_Temp_Unit_1, LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash), ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        else
            call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_1, LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash), ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        endif
        if ( Trig_DW_Burn_Func001Func005Func006C() ) then
            set udg_Temp_Real_2=0.00
            // --------------------
            call SaveRealBJ(( udg_Temp_Real_1 - 1 ), StringHashBJ("loops"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
            // --------------------
            call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectTargetUnitBJ("left hand", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectTargetUnitBJ("right hand", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // --------------------
            if ( Trig_DW_Burn_Func001Func005Func006Func014C() ) then
                set udg_Temp_Group_1=CreateGroup()
                call GroupAddGroup(udg_DW_Group, udg_Temp_Group_1)
                call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_Temp_Group_1)
                call IssueTargetOrderBJ(udg_Temp_Unit_1, "attackonce", GroupPickRandomUnit(udg_Temp_Group_1))
                call DestroyGroup(udg_Temp_Group_1)
            else
            endif
        else
            set udg_Temp_Real_2=( udg_Temp_Real_2 + 0.10 )
        endif
        call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("time"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DW_Group)
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        if ( Trig_DW_Burn_Func001Func005Func010C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DW_Burn_Actions takes nothing returns nothing
    call ForGroupBJ(udg_DW_Group, function Trig_DW_Burn_Func001A)
endfunction

//===========================================================================
function InitTrig_DW_Burn takes nothing returns nothing
    set gg_trg_DW_Burn=CreateTrigger()
    call DisableTrigger(gg_trg_DW_Burn)
    call TriggerRegisterTimerEventPeriodic(gg_trg_DW_Burn, 0.10)
    call TriggerAddAction(gg_trg_DW_Burn, function Trig_DW_Burn_Actions)
endfunction

//===========================================================================
// Trigger: DR Initialize
//===========================================================================
function Trig_DR_Initialize_Func080C takes nothing returns boolean
    if ( not ( udg_DR_Reals[13] < udg_DR_Reals[12] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Initialize_Actions takes nothing returns nothing
    // --------------------
    call InitHashtableBJ()
    set udg_DR_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    set bj_forLoopAIndex=1
    set bj_forLoopAIndexEnd=12
    loop
        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
        call SetPlayerAbilityAvailableBJ(false, 'A0LC', ConvertedPlayer(GetForLoopIndexA()))
        set bj_forLoopAIndex=bj_forLoopAIndex + 1
    endloop
    // --------------------
    // Number of lightning effects
    // --------------------
    set udg_DR_Reals[0]=8.00
    // --------------------
    // Lightning initial offset
    // --------------------
    set udg_DR_Reals[1]=350.00
    // --------------------
    // Lightning rotation speed
    // --------------------
    set udg_DR_Reals[2]=10.00
    // --------------------
    // Lightning converging/diverging speed
    // --------------------
    set udg_DR_Reals[3]=10.50
    // --------------------
    // Level 1 evasion chance
    // --------------------
    set udg_DR_Reals[4]=40.00
    // --------------------
    // Lightning damage, base
    // --------------------
    set udg_DR_Reals[5]=5.00
    // --------------------
    // Lightning damage, ability level bonus
    // --------------------
    set udg_DR_Reals[6]=5.00
    // --------------------
    // Spell duration
    // --------------------
    set udg_DR_Reals[7]=10.00
    // --------------------
    // Blinking speed
    // --------------------
    set udg_DR_Reals[8]=6.00
    // --------------------
    // Lightning damage radius
    // --------------------
    set udg_DR_Reals[9]=48.00
    // --------------------
    // Damage intelligence modifier; 1 means 1 point in int gives 1 % boost to spell damage
    // --------------------
    set udg_DR_Reals[10]=1.00
    // --------------------
    // Lightning speed 2
    // --------------------
    set udg_DR_Reals[11]=30.00
    // --------------------
    // Spirit appearance interval, min
    // --------------------
    set udg_DR_Reals[12]=0.25
    // --------------------
    // Spirit appearance interval, max
    // --------------------
    set udg_DR_Reals[13]=0.50
    // --------------------
    // Turn unit collision off when spell is enabled
    // This allows the unit to pass through anything
    // 1 = collision is turned off, other values = collision stays on
    // --------------------
    set udg_DR_Reals[14]=1.00
    // --------------------
    // Max values of the map
    // --------------------
    set udg_DR_Reals[15]=GetRectMinX(GetPlayableMapRect())
    set udg_DR_Reals[16]=GetRectMaxX(GetPlayableMapRect())
    set udg_DR_Reals[17]=GetRectMinY(GetPlayableMapRect())
    set udg_DR_Reals[18]=GetRectMaxY(GetPlayableMapRect())
    // --------------------
    // Offset of moving the unit when out of map area
    // --------------------
    set udg_DR_Reals[19]=16.00
    // --------------------
    if ( Trig_DR_Initialize_Func080C() ) then
        set udg_DR_Reals[13]=udg_DR_Reals[12]
    else
    endif
endfunction

//===========================================================================
function InitTrig_DR_Initialize takes nothing returns nothing
    set gg_trg_DR_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_DR_Initialize, 0.00)
    call TriggerAddAction(gg_trg_DR_Initialize, function Trig_DR_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Distort Reality
//===========================================================================
function Trig_Distort_Reality_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L3' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Distort_Reality_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Real_1=I2R(GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1))
    // --------------------
    set udg_Temp_Real_2=GetRandomDirectionDeg()
    // --------------------
    // Calculate damage
    // --------------------
    set udg_Temp_Real_3=( ( udg_DR_Reals[5] + ( I2R(GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1)) * udg_DR_Reals[6] ) ) * ( 1 + ( I2R(GetHeroStatBJ(bj_HEROSTAT_INT, udg_Temp_Unit_1, true)) / ( 100.00 / udg_DR_Reals[10] ) ) ) )
    // --------------------
    call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("orig_angle"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    // --------------------
    // Create lightning effects
    // --------------------
    set bj_forLoopAIndex=1
    set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
    loop
        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_DR_Reals[1], udg_Temp_Real_2)
        // --------------------
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
        set udg_Temp_Unit_2=GetLastCreatedUnit()
        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_2)
        // --------------------
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Human\\ManaFlare\\ManaFlareBoltImpact.mdl")
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl")
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
        // --------------------
        call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
        // --------------------
        set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
        // --------------------
        call RemoveLocation(udg_Temp_Loc_2)
        set bj_forLoopAIndex=bj_forLoopAIndex + 1
    endloop
    // --------------------
    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("starfall"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    // --------------------
    call SaveRealBJ(0.00, StringHashBJ("transparency"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_DR_Reals[1], StringHashBJ("offset"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_DR_Reals[7], StringHashBJ("timer"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_DR_Reals[0], StringHashBJ("effects"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_Temp_Real_3, StringHashBJ("damage"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(( udg_DR_Reals[4] / ( udg_DR_Reals[1] / udg_DR_Reals[3] ) ), StringHashBJ("trans_speed"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_DR_Group)
    // --------------------
    call EnableTrigger(gg_trg_DR_Loop)
    // --------------------
    call RemoveLocation(udg_Temp_Loc_1)
endfunction

//===========================================================================
function InitTrig_Distort_Reality takes nothing returns nothing
    set gg_trg_Distort_Reality=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Distort_Reality, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Distort_Reality, Condition(function Trig_Distort_Reality_Conditions))
    call TriggerAddAction(gg_trg_Distort_Reality, function Trig_Distort_Reality_Actions)
endfunction

//===========================================================================
// Trigger: DR Loop
//===========================================================================
function Trig_DR_Loop_Func004Func006Func001C takes nothing returns boolean
    if ( not ( udg_DR_Reals[14] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008Func002C() ) then
        call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_3, udg_Temp_Real_6, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_3, "Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorDamage.mdl")
        call DestroyEffectBJ(GetLastCreatedEffectBJ())
    else
    endif
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004Func011C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_1 - udg_DR_Reals[3] ) < udg_DR_Reals[1] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004C takes nothing returns boolean
    if ( not ( LoadBooleanBJ(StringHashBJ("phase3"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func008C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_4 - udg_DR_Reals[8] ) < 360.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015Func013Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015Func013A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_DR_Loop_Func004Func006Func005Func004Func015Func013Func002C() ) then
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_3, udg_Temp_Group_1)
    endif
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015Func017C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_Temp_Group_1) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 <= 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_5 - 0.03 ) > 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func004C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 < udg_DR_Reals[15] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > udg_DR_Reals[16] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 < udg_DR_Reals[17] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func007C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 > udg_DR_Reals[18] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005C takes nothing returns boolean
    if ( not ( RectContainsUnit(GetPlayableMapRect(), udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func018Func008Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func018Func008A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_DR_Loop_Func004Func006Func005Func018Func008Func002C() ) then
        call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_3, udg_Temp_Real_6, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_3, "Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorDamage.mdl")
        call DestroyEffectBJ(GetLastCreatedEffectBJ())
    else
    endif
endfunction

function Trig_DR_Loop_Func004Func006Func005Func022Func015C takes nothing returns boolean
    if ( not ( udg_DR_Reals[14] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func022C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_1 - udg_DR_Reals[3] ) > 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Real_5 >= udg_DR_Reals[7] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func015C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Group) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Dummy_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Real_5 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004A takes nothing returns nothing
    // -------------------------
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    set udg_Temp_Real_5=LoadRealBJ(StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    // -------------------------
    if ( Trig_DR_Loop_Func004Func006C() ) then
        // -------------------------
        // Test for phase 1; lightnings converging
        // -------------------------
        if ( Trig_DR_Loop_Func004Func006Func005C() ) then
            set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
            set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            set udg_Temp_Real_3=udg_Temp_Real_2
            set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            set udg_Temp_Real_6=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            // -------------------------
            // This makes the caster blink
            // -------------------------
            call SetUnitVertexColorBJ(udg_Temp_Unit_1, 100, 100, 100, udg_Temp_Real_4)
            // -------------------------
            // Update lightning positions and damage targets
            // -------------------------
            set bj_forLoopAIndex=1
            set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // -------------------------
                set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_1, udg_Temp_Real_2)
                // -------------------------
                call SetUnitPositionLoc(udg_Temp_Unit_2, udg_Temp_Loc_2)
                // -------------------------
                set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_DR_Reals[9], udg_Temp_Loc_2)
                call ForGroupBJ(udg_Temp_Group_1, function Trig_DR_Loop_Func004Func006Func005Func018Func008A)
                call DestroyGroup(udg_Temp_Group_1)
                // -------------------------
                set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
                // -------------------------
                call RemoveLocation(udg_Temp_Loc_2)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
            // -------------------------
            // Checks whether we should progress to next phase or not
            // -------------------------
            if ( Trig_DR_Loop_Func004Func006Func005Func022C() ) then
                call SaveRealBJ(( udg_Temp_Real_1 - udg_DR_Reals[3] ), StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call SaveRealBJ(( udg_Temp_Real_3 + udg_DR_Reals[2] ), StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call SaveRealBJ(( udg_Temp_Real_4 + LoadRealBJ(StringHashBJ("trans_speed"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            else
                // -------------------------
                // Add Evasion to caster
                // -------------------------
                call UnitAddAbilityBJ('A0LC', udg_Temp_Unit_1)
                call SetUnitAbilityLevelSwapped('A0LD', udg_Temp_Unit_1, GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1))
                // -------------------------
                set bj_forLoopAIndex=1
                set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
                loop
                    exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
                    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
                    set bj_forLoopAIndex=bj_forLoopAIndex + 1
                endloop
                // -------------------------
                call SaveRealBJ(( udg_DR_Reals[7] - 0.01 ), StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // Convert current transparency percentage to radians so we can continue from there in the next phase
                call SaveRealBJ(( ( udg_Temp_Real_4 / 90.00 ) * 360.00 ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call SaveRealBJ(GetRandomReal(udg_DR_Reals[12], udg_DR_Reals[13]), StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("starfall"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
                // -------------------------
                if ( Trig_DR_Loop_Func004Func006Func005Func022Func015C() ) then
                    call SetUnitPathing(udg_Temp_Unit_1, false)
                else
                endif
                // -------------------------
                call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
                call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
                call UnitAddAbilityBJ('A0LE', GetLastCreatedUnit())
                call SetUnitAbilityLevelSwapped('A0LE', GetLastCreatedUnit(), GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1))
                call IssueTargetOrderBJ(GetLastCreatedUnit(), "innerfire", udg_Temp_Unit_1)
            endif
            call RemoveLocation(udg_Temp_Loc_1)
        else
            // -------------------------
            // Phase 2
            // -------------------------
            if ( Trig_DR_Loop_Func004Func006Func005Func004C() ) then
                set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // Calculate new transparency value
                call SetUnitVertexColorBJ(udg_Temp_Unit_1, 100, 100, 100, ( udg_DR_Reals[4] + ( ( ( 90.00 - udg_DR_Reals[4] ) * ( 1 + SinBJ(udg_Temp_Real_4) ) ) / 2.00 ) ))
                if ( Trig_DR_Loop_Func004Func006Func005Func004Func008C() ) then
                    call SaveRealBJ(( udg_Temp_Real_4 + udg_DR_Reals[8] ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                else
                    call SaveRealBJ(0.00, StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                endif
                call SaveRealBJ(( udg_Temp_Real_5 - 0.03 ), StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // -------------------------
                set udg_Temp_Real_5=LoadRealBJ(StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // -------------------------
                // Create spirit
                // -------------------------
                if ( Trig_DR_Loop_Func004Func006Func005Func004Func015C() ) then
                    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                    set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, GetRandomReal(1024.00, 1536.00), GetRandomDirectionDeg())
                    // -------------------------
                    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, udg_Temp_Real_4)
                    set udg_Temp_Unit_2=GetLastCreatedUnit()
                    // --------------------
                    call UnitAddAbilityBJ('Arav', udg_Temp_Unit_2)
                    call UnitRemoveAbilityBJ('Arav', udg_Temp_Unit_2)
                    // --------------------
                    call SetUnitFlyHeightBJ(udg_Temp_Unit_2, 2000.00, 0.00)
                    // -------------------------
                    set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(600.00, udg_Temp_Loc_1)
                    call ForGroupBJ(udg_Temp_Group_1, function Trig_DR_Loop_Func004Func006Func005Func004Func015Func013A)
                    // -------------------------
                    // Pick a random target for the wisp
                    // -------------------------
                    if ( Trig_DR_Loop_Func004Func006Func005Func004Func015Func017C() ) then
                        set udg_Temp_Unit_3=GroupPickRandomUnit(udg_Temp_Group_1)
                        // -------------------------
                        set udg_Temp_Loc_3=GetUnitLoc(udg_Temp_Unit_3)
                        set udg_Temp_Real_6=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // -------------------------
                        call SetUnitFacingTimed(GetLastCreatedUnit(), AngleBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3), 0)
                        // -------------------------
                        call SaveRealBJ(GetRandomDirectionDeg(), StringHashBJ("angle"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveRealBJ(udg_Temp_Real_6, StringHashBJ("damage"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveUnitHandleBJ(udg_Temp_Unit_3, StringHashBJ("target"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveUnitHandleBJ(udg_Temp_Unit_1, StringHashBJ("caster"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveRealBJ(DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3), StringHashBJ("distance"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        // -------------------------
                        call RemoveLocation(udg_Temp_Loc_3)
                    else
                    endif
                    call DestroyGroup(udg_Temp_Group_1)
                    // -------------------------
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\ZigguratFrostMissile\\ZigguratFrostMissile.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\FaerieDragonMissile\\FaerieDragonMissile.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect3"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                    // -------------------------
                    call GroupAddUnitSimple(GetLastCreatedUnit(), udg_DR_Dummy_Group)
                    // -------------------------
                    call SaveRealBJ(GetRandomReal(0.09, 0.27), StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    // -------------------------
                    call RemoveLocation(udg_Temp_Loc_1)
                    call RemoveLocation(udg_Temp_Loc_2)
                else
                    call SaveRealBJ(( udg_Temp_Real_5 - 0.03 ), StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                endif
            else
                // -------------------------
                // Checks whether we should progres to phase 3
                // -------------------------
                if ( Trig_DR_Loop_Func004Func006Func005Func004Func004C() ) then
                    call SaveBooleanBJ(true, StringHashBJ("phase3"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(1.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(udg_DR_Reals[0], StringHashBJ("effects"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(( ( udg_Temp_Real_4 / 360.00 ) * 90.00 ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(( LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) / ( udg_DR_Reals[1] / udg_DR_Reals[3] ) ), StringHashBJ("trans_speed"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    // --------------------
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("starfall"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    // --------------------
                    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                    set bj_forLoopAIndex=1
                    set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
                    loop
                        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, 0.00, udg_Temp_Real_2)
                        // --------------------
                        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
                        set udg_Temp_Unit_2=GetLastCreatedUnit()
                        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_2)
                        // --------------------
                        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Human\\ManaFlare\\ManaFlareBoltImpact.mdl")
                        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl")
                        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // --------------------
                        call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // --------------------
                        set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
                        // --------------------
                        call RemoveLocation(udg_Temp_Loc_2)
                        set bj_forLoopAIndex=bj_forLoopAIndex + 1
                    endloop
                    call RemoveLocation(udg_Temp_Loc_1)
                else
                    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                    set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    set udg_Temp_Real_3=udg_Temp_Real_2
                    set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    set udg_Temp_Real_6=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SetUnitVertexColorBJ(udg_Temp_Unit_1, 100, 100, 100, udg_Temp_Real_4)
                    set bj_forLoopAIndex=1
                    set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
                    loop
                        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                        set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // -------------------------
                        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_1, udg_Temp_Real_2)
                        // -------------------------
                        call SetUnitPositionLoc(udg_Temp_Unit_2, udg_Temp_Loc_2)
                        // -------------------------
                        set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_DR_Reals[9], udg_Temp_Loc_2)
                        call ForGroupBJ(udg_Temp_Group_1, function Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008A)
                        call DestroyGroup(udg_Temp_Group_1)
                        // -------------------------
                        set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
                        // -------------------------
                        call RemoveLocation(udg_Temp_Loc_2)
                        set bj_forLoopAIndex=bj_forLoopAIndex + 1
                    endloop
                    // -------------------------
                    // Checks whether we should progress to ending the spell
                    // -------------------------
                    if ( Trig_DR_Loop_Func004Func006Func005Func004Func004Func011C() ) then
                        call SaveRealBJ(( udg_Temp_Real_1 + udg_DR_Reals[3] ), StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        call SaveRealBJ(( udg_Temp_Real_3 - udg_DR_Reals[2] ), StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        call SaveRealBJ(( udg_Temp_Real_4 - LoadRealBJ(StringHashBJ("trans_speed"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    else
                        call SaveRealBJ(- 1.00, StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    endif
                endif
            endif
            if ( Trig_DR_Loop_Func004Func006Func005Func005C() ) then
            else
                set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                set udg_Temp_Real_1=GetLocationX(udg_Temp_Loc_1)
                set udg_Temp_Real_2=GetLocationY(udg_Temp_Loc_1)
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func004C() ) then
                    call SetUnitX(udg_Temp_Unit_1, udg_DR_Reals[15] + udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func005C() ) then
                    call SetUnitX(udg_Temp_Unit_1, udg_DR_Reals[16] - udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func006C() ) then
                    call SetUnitY(udg_Temp_Unit_1, udg_DR_Reals[17] + udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func007C() ) then
                    call SetUnitY(udg_Temp_Unit_1, udg_DR_Reals[18] - udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                call RemoveLocation(udg_Temp_Loc_1)
            endif
        endif
    else
        if ( Trig_DR_Loop_Func004Func006Func001C() ) then
            call SetUnitPathing(udg_Temp_Unit_1, true)
        else
        endif
        call UnitRemoveAbilityBJ('A0LC', udg_Temp_Unit_1)
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DR_Group)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("starfall"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        set bj_forLoopAIndex=1
        set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
        loop
            exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
            set bj_forLoopAIndex=bj_forLoopAIndex + 1
        endloop
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        // -------------------------
        if ( Trig_DR_Loop_Func004Func006Func015C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DR_Loop_Func008Func006Func009C takes nothing returns boolean
    if ( not ( GetUnitFlyHeight(udg_Temp_Unit_1) > 50.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008Func006Func010C takes nothing returns boolean
    if ( not ( GetUnitFlyHeight(udg_Temp_Unit_1) < 50.00 ) ) then
        return false
    endif
    if ( not ( DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3) <= 48.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008Func006Func024C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Group) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Dummy_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 < 2000.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008A takes nothing returns nothing
    // -------------------------
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("distance"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    // -------------------------
    if ( Trig_DR_Loop_Func008Func006C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
        // -------------------------
        set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_1, udg_DR_Reals[11], AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2))
        // -------------------------
        call SetUnitPositionLoc(udg_Temp_Unit_1, udg_Temp_Loc_3)
        // -------------------------
        if ( Trig_DR_Loop_Func008Func006Func009C() ) then
            call SetUnitFlyHeightBJ(udg_Temp_Unit_1, ( GetUnitFlyHeight(udg_Temp_Unit_1) * 0.90 ), 0.00)
        else
        endif
        if ( Trig_DR_Loop_Func008Func006Func010C() ) then
            set udg_Temp_Unit_3=LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            // -------------------------
            call UnitDamageTargetBJ(udg_Temp_Unit_3, udg_Temp_Unit_2, udg_Temp_Real_3, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
            // This makes the unit to be removed from the group during the next loop
            call SaveRealBJ(10000.00, StringHashBJ("distance"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        else
            call SaveRealBJ(DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3), StringHashBJ("distance"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        endif
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        call RemoveLocation(udg_Temp_Loc_3)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DR_Dummy_Group)
        // -------------------------
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', udg_Temp_Unit_1)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        // -------------------------
        if ( Trig_DR_Loop_Func008Func006Func024C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DR_Loop_Actions takes nothing returns nothing
    // -------------------------
    // The caster loop
    // -------------------------
    call ForGroupBJ(udg_DR_Group, function Trig_DR_Loop_Func004A)
    // -------------------------
    // The dummy loop
    // -------------------------
    call ForGroupBJ(udg_DR_Dummy_Group, function Trig_DR_Loop_Func008A)
endfunction

//===========================================================================
function InitTrig_DR_Loop takes nothing returns nothing
    set gg_trg_DR_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_DR_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_DR_Loop, 0.03)
    call TriggerAddAction(gg_trg_DR_Loop, function Trig_DR_Loop_Actions)
endfunction

//===========================================================================
// Trigger: FH Init Hash
//===========================================================================
function Trig_FH_Init_Hash_Func037002002 takes nothing returns boolean
    return ( GetUnitTypeId(GetFilterUnit()) == udg_FH_Unit_Type )
endfunction

function Trig_FH_Init_Hash_Func038A takes nothing returns nothing
    call SetUnitAbilityLevelSwapped('A0LF', GetEnumUnit(), GetUnitLevel(GetEnumUnit()))
endfunction

function Trig_FH_Init_Hash_Actions takes nothing returns nothing
    call InitHashtableBJ()
    set udg_FH_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // --------------------
    // Charge speed, initial
    // --------------------
    set udg_FH_Reals[0]=8.00
    // --------------------
    // Charge speed, max
    // --------------------
    set udg_FH_Reals[1]=22.00
    // --------------------
    // Charge acceleration
    // --------------------
    set udg_FH_Reals[2]=1.10
    // --------------------
    // Charge knockback radius
    // --------------------
    set udg_FH_Reals[3]=256.00
    // --------------------
    // Charge final knockback radius
    // --------------------
    set udg_FH_Reals[4]=400.00
    // --------------------
    // Angle of charge knockback
    // --------------------
    set udg_FH_Reals[5]=45.00
    // --------------------
    // Freeze time
    // --------------------
    set udg_FH_Reals[6]=3.00
    // --------------------
    // Lich King unit type
    // --------------------
    set udg_FH_Unit_Type='H0LK'
    // --------------------
    set udg_Temp_Group_1=GetUnitsInRectMatching(GetPlayableMapRect(), Condition(function Trig_FH_Init_Hash_Func037002002))
    call ForGroupBJ(udg_Temp_Group_1, function Trig_FH_Init_Hash_Func038A)
    call DestroyGroup(udg_Temp_Group_1)
endfunction

//===========================================================================
function InitTrig_FH_Init_Hash takes nothing returns nothing
    set gg_trg_FH_Init_Hash=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_FH_Init_Hash, 0.00)
    call TriggerAddAction(gg_trg_FH_Init_Hash, function Trig_FH_Init_Hash_Actions)
endfunction

//===========================================================================
// Trigger: FH Increase Level
//===========================================================================
function Trig_FH_Increase_Level_Conditions takes nothing returns boolean
    if ( not ( GetUnitTypeId(GetTriggerUnit()) == udg_FH_Unit_Type ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Increase_Level_Actions takes nothing returns nothing
    call SetUnitAbilityLevelSwapped('A0LF', GetTriggerUnit(), GetUnitLevel(GetTriggerUnit()))
endfunction

//===========================================================================
function InitTrig_FH_Increase_Level takes nothing returns nothing
    set gg_trg_FH_Increase_Level=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_FH_Increase_Level, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddCondition(gg_trg_FH_Increase_Level, Condition(function Trig_FH_Increase_Level_Conditions))
    call TriggerAddAction(gg_trg_FH_Increase_Level, function Trig_FH_Increase_Level_Actions)
endfunction

//===========================================================================
// Trigger: Frostmournes Hunger
//===========================================================================
function Trig_Frostmournes_Hunger_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0LF' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Frostmournes_Hunger_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Unit_2=GetSpellTargetUnit()
    // -------------------------
    call AddSpecialEffectTargetUnitBJ("left foot", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("left hand", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("right foot", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect3"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("right hand", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect4"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\Orc\\Shockwave\\ShockwaveMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect5"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    // -------------------------
    // The target that gets pwned
    // -------------------------
    call SaveRealBJ(udg_FH_Reals[0], StringHashBJ("speed"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ("target"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    // -------------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Charge_Group)
    // -------------------------
    call PauseUnitBJ(true, udg_Temp_Unit_1)
    // -------------------------
    call EnableTrigger(gg_trg_FH_Loop)
    call EnableTrigger(gg_trg_FH_Knockback)
endfunction

//===========================================================================
function InitTrig_Frostmournes_Hunger takes nothing returns nothing
    set gg_trg_Frostmournes_Hunger=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Frostmournes_Hunger, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Frostmournes_Hunger, Condition(function Trig_Frostmournes_Hunger_Conditions))
    call TriggerAddAction(gg_trg_Frostmournes_Hunger, function Trig_Frostmournes_Hunger_Actions)
endfunction

//===========================================================================
// Trigger: FH Loop
//===========================================================================
function Trig_FH_Loop_Func001Func003Func018C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Charge_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func029C takes nothing returns boolean
    if ( not ( udg_Temp_Real_3 < ( udg_FH_Reals[1] / udg_FH_Reals[2] ) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003Func002Func011Func013C takes nothing returns boolean
    if ( not ( CosBJ(( ( udg_Temp_Real_3 - 45.00 ) - AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_4) )) > CosBJ(45.00) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003Func002Func011C takes nothing returns boolean
    if ( not ( CosBJ(( ( udg_Temp_Real_3 + 45.00 ) - AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_4) )) > CosBJ(45.00) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( udg_Temp_Unit_3 != udg_Temp_Unit_2 ) ) then
        return false
    endif
    if ( not ( IsUnitType(udg_Temp_Unit_3, UNIT_TYPE_STRUCTURE) == false ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_FH_Loop_Group_2) == false ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_FH_Knockback_Group) == false ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_FH_Loop_Func001Func003Func033Func003Func002C() ) then
        set udg_Temp_Loc_4=GetUnitLoc(udg_Temp_Unit_3)
        // -------------------------
        // Picks units that are on front left of the caster
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func033Func003Func002Func011C() ) then
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Spells\\Other\\Tornado\\Tornado_Target.mdl")
            // -------------------------
            call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveRealBJ(1000.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveRealBJ(( udg_Temp_Real_2 + udg_FH_Reals[5] ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // -------------------------
            call GroupAddUnitSimple(udg_Temp_Unit_3, udg_FH_Knockback_Group)
        else
            // -------------------------
            // Picks units that are on front right of the caster
            // -------------------------
            if ( Trig_FH_Loop_Func001Func003Func033Func003Func002Func011Func013C() ) then
                call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
                call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Spells\\Other\\Tornado\\Tornado_Target.mdl")
                // -------------------------
                call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                call SaveRealBJ(1000.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                call SaveRealBJ(( udg_Temp_Real_2 - udg_FH_Reals[5] ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                // -------------------------
                call GroupAddUnitSimple(udg_Temp_Unit_3, udg_FH_Knockback_Group)
            else
            endif
        endif
        call RemoveLocation(udg_Temp_Loc_4)
    else
    endif
endfunction

function Trig_FH_Loop_Func001Func003Func033Func011Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( udg_Temp_Unit_3 != udg_Temp_Unit_2 ) ) then
        return false
    endif
    if ( not ( IsUnitType(udg_Temp_Unit_3, UNIT_TYPE_STRUCTURE) == false ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func011A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_FH_Loop_Func001Func003Func033Func011Func002C() ) then
        set udg_Temp_Loc_4=GetUnitLoc(udg_Temp_Unit_3)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Spells\\Other\\Tornado\\Tornado_Target.mdl")
        // -------------------------
        call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(1000.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_4), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // -------------------------
        call GroupAddUnitSimple(udg_Temp_Unit_3, udg_FH_Knockback_Group)
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_4)
    else
    endif
endfunction

function Trig_FH_Loop_Func001Func003Func033C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 192.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( LoadBooleanBJ(StringHashBJ("boolean"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash) != true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    if ( Trig_FH_Loop_Func001Func003C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
        // -------------------------
        set udg_Temp_Real_1=DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        set udg_Temp_Real_2=AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_3, udg_Temp_Real_2)
        // -------------------------
        // Set new speed
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func029C() ) then
            call SaveRealBJ(( udg_Temp_Real_3 * udg_FH_Reals[2] ), StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        else
            call SaveRealBJ(udg_FH_Reals[1], StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        endif
        // -------------------------
        // Have we not arrived at the target
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func033C() ) then
            set udg_Temp_Real_3=GetUnitFacing(udg_Temp_Unit_1)
            set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_FH_Reals[3], udg_Temp_Loc_3)
            call ForGroupBJ(udg_Temp_Group_1, function Trig_FH_Loop_Func001Func003Func033Func003A)
            // -------------------------
            call EnableTrigger(gg_trg_FH_Knockback)
            // -------------------------
            call DestroyGroup(udg_Temp_Group_1)
        else
            call SaveBooleanBJ(true, StringHashBJ("boolean"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // -------------------------
            set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_FH_Reals[4], udg_Temp_Loc_3)
            call ForGroupBJ(udg_Temp_Group_1, function Trig_FH_Loop_Func001Func003Func033Func011A)
            call EnableTrigger(gg_trg_FH_Knockback)
            call DestroyGroup(udg_Temp_Group_1)
        endif
        // -------------------------
        set udg_Temp_Real_3=GetLocationX(udg_Temp_Loc_3)
        set udg_Temp_Real_4=GetLocationY(udg_Temp_Loc_3)
        // -------------------------
        call SetUnitX(udg_Temp_Unit_1, udg_Temp_Real_3)
        call SetUnitY(udg_Temp_Unit_1, udg_Temp_Real_4)
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        call RemoveLocation(udg_Temp_Loc_3)
    else
        call SaveBooleanBJ(false, StringHashBJ("boolean"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(udg_FH_Reals[0], StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect4"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect5"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Charge_Group)
        call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Group)
        // -------------------------
        call EnableTrigger(gg_trg_FH_Attack)
        // -------------------------
        call PauseUnitBJ(false, udg_Temp_Unit_1)
        call IssueTargetOrderBJ(udg_Temp_Unit_1, "attack", udg_Temp_Unit_2)
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func018C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_FH_Loop_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Charge_Group, function Trig_FH_Loop_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Loop takes nothing returns nothing
    set gg_trg_FH_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Loop, 0.03)
    call TriggerAddAction(gg_trg_FH_Loop, function Trig_FH_Loop_Actions)
endfunction

//===========================================================================
// Trigger: FH Knockback
//===========================================================================
function Trig_FH_Knockback_Func001Func006Func006C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006Func008C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Knockback_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006Func024C takes nothing returns boolean
    if ( not ( RAbsBJ(( udg_Temp_Real_1 - udg_Temp_Real_3 )) < 6.00 ) ) then
        return false
    endif
    if ( not ( RAbsBJ(( udg_Temp_Real_2 - udg_Temp_Real_4 )) < 6.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006Func028C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( udg_Temp_Real_3 >= 2.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // -------------------------
    if ( Trig_FH_Knockback_Func001Func006C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Real_4=( 30.00 * Pow(0.90, udg_Temp_Real_1) )
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_4, udg_Temp_Real_2)
        // -------------------------
        call SaveRealBJ(udg_Temp_Real_4, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(( udg_Temp_Real_1 + 1 ), StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // -------------------------
        // Pathability check
        // -------------------------
        call CreateItemLoc('ratf', udg_Temp_Loc_2)
        set udg_Temp_Loc_3=GetItemLoc(GetLastCreatedItem())
        set udg_Temp_Real_1=GetLocationX(udg_Temp_Loc_2)
        set udg_Temp_Real_2=GetLocationY(udg_Temp_Loc_2)
        set udg_Temp_Real_3=GetLocationX(udg_Temp_Loc_3)
        set udg_Temp_Real_4=GetLocationY(udg_Temp_Loc_3)
        if ( Trig_FH_Knockback_Func001Func006Func024C() ) then
            call SetUnitX(udg_Temp_Unit_1, udg_Temp_Real_3)
            call SetUnitY(udg_Temp_Unit_1, udg_Temp_Real_4)
        else
        endif
        call RemoveItem(GetLastCreatedItem())
        // -------------------------
        set udg_Temp_Integer_1=GetRandomInt(1, 4)
        if ( Trig_FH_Knockback_Func001Func006Func028C() ) then
            call SetUnitFacingTimed(udg_Temp_Unit_1, ( GetUnitFacing(udg_Temp_Unit_1) - 180.00 ), 0.00)
        else
        endif
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        call RemoveLocation(udg_Temp_Loc_3)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Knockback_Group)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        // -------------------------
        if ( Trig_FH_Knockback_Func001Func006Func006C() ) then
            call PauseUnitBJ(true, udg_Temp_Unit_1)
            call SetUnitTimeScalePercent(udg_Temp_Unit_1, 0.00)
            // -------------------------
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl")
            // -------------------------
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveRealBJ(udg_FH_Reals[6], StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // -------------------------
            call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_2)
            // -------------------------
            call EnableTrigger(gg_trg_FH_Freeze)
        else
            call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        endif
        // -------------------------
        if ( Trig_FH_Knockback_Func001Func006Func008C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_FH_Knockback_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Knockback_Group, function Trig_FH_Knockback_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Knockback takes nothing returns nothing
    set gg_trg_FH_Knockback=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Knockback)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Knockback, 0.03)
    call TriggerAddAction(gg_trg_FH_Knockback, function Trig_FH_Knockback_Actions)
endfunction

//===========================================================================
// Trigger: FH Freeze
//===========================================================================
function Trig_FH_Freeze_Func001Func004Func011C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Loop_Group_2) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Freeze_Func001Func004C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Freeze_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // --------------------
    if ( Trig_FH_Freeze_Func001Func004C() ) then
        call SaveRealBJ(( udg_Temp_Real_1 - 0.25 ), StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_2)
        // --------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        // --------------------
        call PauseUnitBJ(false, udg_Temp_Unit_1)
        call SetUnitTimeScalePercent(udg_Temp_Unit_1, 100.00)
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // --------------------
        if ( Trig_FH_Freeze_Func001Func004Func011C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_FH_Freeze_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Loop_Group_2, function Trig_FH_Freeze_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Freeze takes nothing returns nothing
    set gg_trg_FH_Freeze=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Freeze)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Freeze, 0.25)
    call TriggerAddAction(gg_trg_FH_Freeze, function Trig_FH_Freeze_Actions)
endfunction

//===========================================================================
// Trigger: FH Attack
//===========================================================================
function Trig_FH_Attack_Conditions takes nothing returns boolean
    if ( not ( IsUnitInGroup(GetAttacker(), udg_FH_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func003C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func010C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 < 10 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Integer_1 < GetUnitLevel(udg_Temp_Unit_1) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func024C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 < 10 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Integer_1 < GetUnitLevel(udg_Temp_Unit_1) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func034C takes nothing returns boolean
    if ( not ( IsUnitInGroup(udg_Temp_Unit_1, udg_FH_Loop_Group_1) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func035C takes nothing returns boolean
    if ( not ( IsUnitInGroup(udg_Temp_Unit_2, udg_FH_Loop_Group_1) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func036C takes nothing returns boolean
    if ( not ( IsTriggerEnabled(gg_trg_FH_Pick_Units) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005C takes nothing returns boolean
    if ( not ( GetAttackedUnitBJ() == LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetAttacker()
    // --------------------
    // Check if the attacked unit is the original spell target
    // --------------------
    if ( Trig_FH_Attack_Func005C() ) then
        set udg_Temp_Unit_2=GetTriggerUnit()
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        // --------------------
        set udg_Temp_Integer_1=LoadIntegerBJ(StringHashBJ("buff_lvl"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash)
        // --------------------
        // Check/increase spell level for caster
        // --------------------
        if ( Trig_FH_Attack_Func005Func010C() ) then
            set udg_Temp_Integer_1=( udg_Temp_Integer_1 + 1 )
        else
        endif
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
        call UnitAddAbilityBJ('A0L5', GetLastCreatedUnit())
        call SetUnitAbilityLevelSwapped('A0L5', GetLastCreatedUnit(), udg_Temp_Integer_1)
        call IssueTargetOrderBJ(GetLastCreatedUnit(), "cripple", udg_Temp_Unit_1)
        // --------------------
        call SaveIntegerBJ(4, StringHashBJ("timer"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash)
        call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("buff_lvl"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash)
        // --------------------
        set udg_Temp_Integer_1=LoadIntegerBJ(StringHashBJ("buff_lvl"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
        // --------------------
        // Check/increase spell level for target
        // --------------------
        if ( Trig_FH_Attack_Func005Func024C() ) then
            set udg_Temp_Integer_1=( udg_Temp_Integer_1 + 1 )
        else
        endif
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
        call UnitAddAbilityBJ('A0LA', GetLastCreatedUnit())
        call SetUnitAbilityLevelSwapped('A0LA', GetLastCreatedUnit(), udg_Temp_Integer_1)
        call IssueTargetOrderBJ(GetLastCreatedUnit(), "cripple", udg_Temp_Unit_2)
        // --------------------
        call SaveIntegerBJ(4, StringHashBJ("timer"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
        call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("buff_lvl"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
        // --------------------
        if ( Trig_FH_Attack_Func005Func034C() ) then
            call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_1)
        else
        endif
        if ( Trig_FH_Attack_Func005Func035C() ) then
            call GroupAddUnitSimple(udg_Temp_Unit_2, udg_FH_Loop_Group_1)
        else
        endif
        if ( Trig_FH_Attack_Func005Func036C() ) then
            call EnableTrigger(gg_trg_FH_Pick_Units)
        else
        endif
        // --------------------
        call RemoveLocation(udg_Temp_Loc_1)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Group)
        if ( Trig_FH_Attack_Func005Func003C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

//===========================================================================
function InitTrig_FH_Attack takes nothing returns nothing
    set gg_trg_FH_Attack=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Attack)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_FH_Attack, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddCondition(gg_trg_FH_Attack, Condition(function Trig_FH_Attack_Conditions))
    call TriggerAddAction(gg_trg_FH_Attack, function Trig_FH_Attack_Actions)
endfunction

//===========================================================================
// Trigger: FH Pick Units
//===========================================================================
function Trig_FH_Pick_Units_Func001Func008Func005Func008Func001C takes nothing returns boolean
    if ( ( UnitHasBuffBJ(udg_Temp_Unit_1, 'B0L2') == true ) ) then
        return true
    endif
    if ( ( HaveSavedValue(StringHashBJ("unit"), bj_HASHTABLE_HANDLE, GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash) == true ) ) then
        return true
    endif
    return false
endfunction

function Trig_FH_Pick_Units_Func001Func008Func005Func008C takes nothing returns boolean
    if ( not Trig_FH_Pick_Units_Func001Func008Func005Func008Func001C() ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001Func008Func005Func019C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Loop_Group_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001Func008Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 > 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001Func008C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_2 > 0 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Integer_2=LoadIntegerBJ(StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // --------------------
    set udg_Temp_Integer_2=( udg_Temp_Integer_2 - 1 )
    // --------------------
    call SaveIntegerBJ(udg_Temp_Integer_2, StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // --------------------
    if ( Trig_FH_Pick_Units_Func001Func008C() ) then
    else
        set udg_Temp_Integer_1=LoadIntegerBJ(StringHashBJ("buff_lvl"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        set udg_Temp_Integer_1=( udg_Temp_Integer_1 - 1 )
        if ( Trig_FH_Pick_Units_Func001Func008Func005C() ) then
            set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
            // --------------------
            call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
            call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
            // --------------------
            // Boost caster, nerf target
            // --------------------
            if ( Trig_FH_Pick_Units_Func001Func008Func005Func008C() ) then
                call UnitAddAbilityBJ('A0L5', GetLastCreatedUnit())
                call SetUnitAbilityLevelSwapped('A0L5', GetLastCreatedUnit(), udg_Temp_Integer_1)
            else
                call UnitAddAbilityBJ('A0LA', GetLastCreatedUnit())
                call SetUnitAbilityLevelSwapped('A0LA', GetLastCreatedUnit(), udg_Temp_Integer_1)
            endif
            // --------------------
            call IssueTargetOrderBJ(GetLastCreatedUnit(), "cripple", GetEnumUnit())
            // --------------------
            call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("buff_lvl"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // --------------------
            call RemoveLocation(udg_Temp_Loc_1)
        else
            call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_1)
            // --------------------
            call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // --------------------
            if ( Trig_FH_Pick_Units_Func001Func008Func005Func019C() ) then
                call DisableTrigger(GetTriggeringTrigger())
            else
            endif
        endif
    endif
endfunction

function Trig_FH_Pick_Units_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Loop_Group_1, function Trig_FH_Pick_Units_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Pick_Units takes nothing returns nothing
    set gg_trg_FH_Pick_Units=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Pick_Units)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Pick_Units, 1.00)
    call TriggerAddAction(gg_trg_FH_Pick_Units, function Trig_FH_Pick_Units_Actions)
endfunction

//===========================================================================
// Trigger: MI Initialize
//===========================================================================
function Trig_MI_Initialize_Actions takes nothing returns nothing
    call InitHashtableBJ()
    set udg_MI_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // Base duration, hero
    // --------------------
    set udg_MI_Reals[0]=3.00
    // --------------------
    // Ability level bonus duration, hero
    // --------------------
    set udg_MI_Reals[1]=3.00
    // --------------------
    // Base duration, unit
    // --------------------
    set udg_MI_Reals[2]=5.00
    // --------------------
    // Ability level bonus duration, unit
    // --------------------
    set udg_MI_Reals[3]=5.00
    // --------------------
    // Base damage / heal per second
    // --------------------
    set udg_MI_Reals[4]=7.00
    // --------------------
    // Ability level bonus damage / heal per second
    // --------------------
    set udg_MI_Reals[5]=3.00
    // --------------------
    // Create units when target dies, 1 = yes, others = no
    // --------------------
    set udg_MI_Reals[6]=1.00
    // --------------------
    // Max distance between target and caster
    // --------------------
    set udg_MI_Reals[7]=1000.00
    // --------------------
    // Health/mana ratio, returns mana also. 0 = no mana returned
    // --------------------
    set udg_MI_Reals[8]=0.25
    // --------------------
    // Lightning type
    // --------------------
    set udg_MI_Lightning="DRAB"
    // --------------------
    // Unit type to create when target dies
    // --------------------
    set udg_MI_Unit_Type='uske'
    // --------------------
    // --------------------
    // Don't touch these
    set udg_MI_Reals[4]=( udg_MI_Reals[4] * 0.03 )
    set udg_MI_Reals[5]=( udg_MI_Reals[5] * 0.03 )
endfunction

//===========================================================================
function InitTrig_MI_Initialize takes nothing returns nothing
    set gg_trg_MI_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_MI_Initialize, 0.00)
    call TriggerAddAction(gg_trg_MI_Initialize, function Trig_MI_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Mens Imperium
//===========================================================================
function Trig_Mens_Imperium_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L8' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func008Func002C takes nothing returns boolean
    if ( not ( IsUnitType(udg_Temp_Unit_3, UNIT_TYPE_HERO) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func008Func003C takes nothing returns boolean
    if ( not ( udg_MI_Reals[6] == 1.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func008C takes nothing returns boolean
    if ( not ( udg_Temp_Unit_3 != null ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func016C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_MI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func031C takes nothing returns boolean
    if ( not ( IsUnitType(udg_Temp_Unit_2, UNIT_TYPE_HERO) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Unit_2=GetSpellTargetUnit()
    // --------------------
    // Clear stuff from previuos cast
    // Just a precaution if someone messes up with cooldowns
    // --------------------
    set udg_Temp_Unit_3=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    if ( Trig_Mens_Imperium_Func008C() ) then
        if ( Trig_Mens_Imperium_Func008Func002C() ) then
            call SetUnitOwner(udg_Temp_Unit_3, ConvertedPlayer(LoadIntegerBJ(StringHashBJ("owner"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)), true)
        else
        endif
        if ( Trig_Mens_Imperium_Func008Func003C() ) then
            set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_3)
            set bj_forLoopAIndex=1
            set bj_forLoopAIndexEnd=LoadIntegerBJ(StringHashBJ("level"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                call CreateNUnitsAtLoc(1, udg_MI_Unit_Type, GetOwningPlayer(udg_Temp_Unit_1), udg_Temp_Loc_2, GetRandomDirectionDeg())
                call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl")
                call UnitApplyTimedLifeBJ(30.00, 'BUan', GetLastCreatedUnit())
                call IssueTargetOrderBJ(GetLastCreatedUnit(), "smart", udg_Temp_Unit_1)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
            call RemoveLocation(udg_Temp_Loc_2)
        else
        endif
    else
    endif
    call DestroyLightningBJ(LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect4"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_MI_Group)
    if ( Trig_Mens_Imperium_Func016C() ) then
        call DisableTrigger(gg_trg_MI_Loop)
    else
    endif
    // ------------------------------------------------------------
    // ------------------------------------------------------------
    // THE REAL SPELL BEGINS HERE
    // ------------------------------------------------------------
    // ------------------------------------------------------------
    // --------------------
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
    // --------------------
    set udg_Temp_Integer_1=GetUnitAbilityLevelSwapped('A0L8', udg_Temp_Unit_1)
    // --------------------
    set udg_Temp_Lightning_1=AddLightningEx(udg_MI_Lightning, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 60, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 60)
    call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 1.00, 1, 0.30)
    // --------------------
    if ( Trig_Mens_Imperium_Func031C() ) then
        set udg_Temp_Real_1=( udg_MI_Reals[0] + ( udg_MI_Reals[1] * I2R(udg_Temp_Integer_1) ) )
    else
        set udg_Temp_Real_1=( udg_MI_Reals[2] + ( udg_MI_Reals[3] * I2R(udg_Temp_Integer_1) ) )
        call SaveIntegerBJ(GetConvertedPlayerId(GetOwningPlayer(udg_Temp_Unit_2)), StringHashBJ("owner"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
        call SetUnitOwner(udg_Temp_Unit_2, GetOwningPlayer(udg_Temp_Unit_1), true)
    endif
    // --------------------
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_1, "Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_2, "Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_1, "Abilities\\Spells\\NightElf\\Rejuvenation\\RejuvenationTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect3"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_2, "Abilities\\Spells\\NightElf\\Rejuvenation\\RejuvenationTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect4"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    // --------------------
    call SaveRealBJ(0.30, StringHashBJ("alpha"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("timer"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveRealBJ(1.00, StringHashBJ("effect_timer"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("level"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ("target"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveLightningHandleBJ(udg_Temp_Lightning_1, StringHashBJ("lightning"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveRealBJ(( udg_MI_Reals[4] + ( udg_MI_Reals[5] + I2R(udg_Temp_Integer_1) ) ), StringHashBJ("damage"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    // --------------------
    call RemoveLocation(udg_Temp_Loc_1)
    call RemoveLocation(udg_Temp_Loc_2)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_MI_Group)
    call EnableTrigger(gg_trg_MI_Loop)
endfunction

//===========================================================================
function InitTrig_Mens_Imperium takes nothing returns nothing
    set gg_trg_Mens_Imperium=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Mens_Imperium, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Mens_Imperium, Condition(function Trig_Mens_Imperium_Conditions))
    call TriggerAddAction(gg_trg_Mens_Imperium, function Trig_Mens_Imperium_Actions)
endfunction

//===========================================================================
// Trigger: MI Loop
//===========================================================================
function Trig_MI_Loop_Func001Func010Func001C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( IsUnitType(udg_Temp_Unit_2, UNIT_TYPE_HERO) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func002C takes nothing returns boolean
    if ( not ( udg_MI_Reals[6] == 1.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func008C takes nothing returns boolean
    if ( not ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_2) >= ( udg_Temp_Real_2 * udg_MI_Reals[8] ) ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func010C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.30 ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func011C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 < 0.99 ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func012C takes nothing returns boolean
    if ( not ( udg_Temp_Real_4 >= 1.50 ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016C takes nothing returns boolean
    if ( not ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_1) < GetUnitStateSwap(UNIT_STATE_MAX_LIFE, udg_Temp_Unit_1) ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func025C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_MI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010C takes nothing returns boolean
    if ( not ( udg_Temp_Real_3 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2) < udg_MI_Reals[7] ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
    set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
    // --------------------
    set udg_Temp_Lightning_1=LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
    // --------------------
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
    // --------------------
    if ( Trig_MI_Loop_Func001Func010C() ) then
        set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("alpha"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
        // --------------------
        if ( Trig_MI_Loop_Func001Func010Func016C() ) then
            set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("effect_timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            // --------------------
            call SetUnitLifeBJ(udg_Temp_Unit_1, ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_1) + udg_Temp_Real_1 ))
            // --------------------
            call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_2, udg_Temp_Real_1, ATTACK_TYPE_MAGIC, DAMAGE_TYPE_MIND)
            // --------------------
            if ( Trig_MI_Loop_Func001Func010Func016Func008C() ) then
                call SetUnitManaBJ(udg_Temp_Unit_1, ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) + ( udg_Temp_Real_2 * udg_MI_Reals[8] ) ))
                call SetUnitManaBJ(udg_Temp_Unit_2, ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_2) - ( udg_Temp_Real_2 * udg_MI_Reals[8] ) ))
            else
            endif
            // --------------------
            if ( Trig_MI_Loop_Func001Func010Func016Func011C() ) then
                set udg_Temp_Real_1=( udg_Temp_Real_1 + 0.01 )
                // --------------------
                call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 1.00, 1, udg_Temp_Real_1)
                // --------------------
                call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("alpha"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            else
            endif
            if ( Trig_MI_Loop_Func001Func010Func016Func012C() ) then
                call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, AngleBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_1))
                call UnitApplyTimedLifeBJ(2.00, 'BTLF', GetLastCreatedUnit())
                call SetUnitAnimationByIndex(GetLastCreatedUnit(), 0)
                // --------------------
                call AddSpecialEffectTargetUnitBJ("chest", GetLastCreatedUnit(), "Abilities\\Spells\\Items\\AIil\\AIilTarget.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                call AddSpecialEffectTargetUnitBJ("chest", GetLastCreatedUnit(), "Abilities\\Spells\\Items\\AIre\\AIreTarget.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                call AddSpecialEffectTargetUnitBJ("chest", GetLastCreatedUnit(), "Abilities\\Spells\\Items\\AIma\\AImaTarget.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                // --------------------
                call SaveRealBJ(0.00, StringHashBJ("effect_timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            else
                call SaveRealBJ(( udg_Temp_Real_4 + 0.03 ), StringHashBJ("effect_timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            endif
        else
            if ( Trig_MI_Loop_Func001Func010Func016Func010C() ) then
                set udg_Temp_Real_1=( udg_Temp_Real_1 - 0.01 )
                call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 1.00, 1, udg_Temp_Real_1)
                call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("alpha"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            else
            endif
        endif
        call MoveLightningEx(udg_Temp_Lightning_1, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 60, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 60)
        // --------------------
        call SaveRealBJ(( udg_Temp_Real_3 - 0.03 ), StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
        // --------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
    else
        if ( Trig_MI_Loop_Func001Func010Func001C() ) then
            call SetUnitOwner(udg_Temp_Unit_2, ConvertedPlayer(LoadIntegerBJ(StringHashBJ("owner"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)), true)
        else
        endif
        if ( Trig_MI_Loop_Func001Func010Func002C() ) then
            set bj_forLoopAIndex=1
            set bj_forLoopAIndexEnd=LoadIntegerBJ(StringHashBJ("level"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                call CreateNUnitsAtLoc(1, udg_MI_Unit_Type, GetOwningPlayer(udg_Temp_Unit_1), udg_Temp_Loc_2, GetRandomDirectionDeg())
                call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl")
                call UnitApplyTimedLifeBJ(30.00, 'BUan', GetLastCreatedUnit())
                call IssueTargetOrderBJ(GetLastCreatedUnit(), "smart", udg_Temp_Unit_1)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
        else
        endif
        // --------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        // --------------------
        call DestroyLightningBJ(udg_Temp_Lightning_1)
        // --------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect4"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
        // --------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_MI_Group)
        // --------------------
        if ( Trig_MI_Loop_Func001Func010Func025C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_MI_Loop_Actions takes nothing returns nothing
    call ForGroupBJ(udg_MI_Group, function Trig_MI_Loop_Func001A)
endfunction

//===========================================================================
function InitTrig_MI_Loop takes nothing returns nothing
    set gg_trg_MI_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_MI_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_MI_Loop, 0.03)
    call TriggerAddAction(gg_trg_MI_Loop, function Trig_MI_Loop_Actions)
endfunction

//===========================================================================
// Trigger: NW Initialize
//===========================================================================
function Trig_NW_Initialize_Func069C takes nothing returns boolean
    if ( not ( udg_NW_Reals[3] < udg_NW_Reals[2] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Initialize_Func070C takes nothing returns boolean
    if ( not ( udg_NW_Reals[5] < udg_NW_Reals[4] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Initialize_Actions takes nothing returns nothing
    call InitHashtableBJ()
    set udg_NW_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // How often a new lightning is created
    // --------------------
    set udg_NW_Reals[0]=1.00
    // --------------------
    // Duration of the ability
    // --------------------
    set udg_NW_Reals[1]=12.00
    // --------------------
    // Min legtnh of lightning
    // --------------------
    set udg_NW_Reals[2]=192.00
    // --------------------
    // Max length of lightning
    // --------------------
    set udg_NW_Reals[3]=512.00
    // --------------------
    // Min speed of lightning
    // --------------------
    set udg_NW_Reals[4]=0.50
    // --------------------
    // Max speed of lightning
    // --------------------
    set udg_NW_Reals[5]=2.00
    // --------------------
    // Angle width from caster to target, lightning width
    // --------------------
    set udg_NW_Reals[6]=2.00
    // --------------------
    // Base damage, lightning
    // --------------------
    set udg_NW_Reals[7]=4.00
    // --------------------
    // Ability level bonus damage, lightning
    // --------------------
    set udg_NW_Reals[8]=1.00
    // --------------------
    // Heal factor, percentage of damage done add to HP of the caster
    // --------------------
    set udg_NW_Reals[9]=0.50
    // --------------------
    // Drags units, 1 = yes, others = no
    // --------------------
    set udg_NW_Reals[10]=1.00
    // --------------------
    // Lightning disappears, 1 = yes, others = no
    // --------------------
    set udg_NW_Reals[11]=0.00
    // --------------------
    // Base damage, cone
    // --------------------
    set udg_NW_Reals[12]=8.00
    // --------------------
    // Ability level bonus damage, cone
    // --------------------
    set udg_NW_Reals[13]=2.00
    // --------------------
    // Dragging speed
    // --------------------
    set udg_NW_Reals[14]=6.00
    // --------------------
    // Lightning type
    // --------------------
    set udg_NW_Lightning="AFOD"
    // --------------------
    if ( Trig_NW_Initialize_Func069C() ) then
        set udg_DW_Reals[3]=udg_NW_Reals[2]
    else
    endif
    if ( Trig_NW_Initialize_Func070C() ) then
        set udg_DW_Reals[5]=udg_NW_Reals[4]
    else
    endif
endfunction

//===========================================================================
function InitTrig_NW_Initialize takes nothing returns nothing
    set gg_trg_NW_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_NW_Initialize, 0.00)
    call TriggerAddAction(gg_trg_NW_Initialize, function Trig_NW_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Northrends Wrath
//===========================================================================
function Trig_Northrends_Wrath_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L6' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Northrends_Wrath_Func003C takes nothing returns boolean
    if ( not ( HaveSavedValue(StringHashBJ("effect"), bj_HASHTABLE_HANDLE, GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Northrends_Wrath_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    // --------------------
    if ( Trig_Northrends_Wrath_Func003C() ) then
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\Orc\\Voodoo\\VoodooAura.mdl")
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect"), GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash)
    else
    endif
    // --------------------
    call SaveRealBJ(udg_NW_Reals[0], StringHashBJ("interval"), GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash)
    call SaveRealBJ(udg_NW_Reals[1], StringHashBJ("duration"), GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_NW_Loop)
    // --------------------
    call EnableTrigger(gg_trg_NW_Loop)
endfunction

//===========================================================================
function InitTrig_Northrends_Wrath takes nothing returns nothing
    set gg_trg_Northrends_Wrath=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Northrends_Wrath, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Northrends_Wrath, Condition(function Trig_Northrends_Wrath_Conditions))
    call TriggerAddAction(gg_trg_Northrends_Wrath, function Trig_Northrends_Wrath_Actions)
endfunction

//===========================================================================
// Trigger: NW Loop
//===========================================================================
function Trig_NW_Loop_Func004Func002Func010C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Loop) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002Func012Func045C takes nothing returns boolean
    if ( not ( GetRandomInt(1, 2) == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002Func012C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 == udg_NW_Reals[0] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002Func017C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 <= 0.02 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( GetUnitCurrentOrder(udg_Temp_Unit_1) == String2OrderIdBJ("chemicalrage") ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    if ( Trig_NW_Loop_Func004Func002C() ) then
        set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("interval"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        if ( Trig_NW_Loop_Func004Func002Func012C() ) then
            // -------------------------
            // Every once during interval, create an extra lightning
            // -------------------------
            set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
            set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, GetRandomReal(udg_NW_Reals[2], udg_NW_Reals[3]), GetRandomDirectionDeg())
            // --------------------
            call AddSpecialEffectLocBJ(udg_Temp_Loc_1, "Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectLocBJ(udg_Temp_Loc_2, "Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // --------------------
            call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
            set udg_Temp_Unit_2=GetLastCreatedUnit()
            // --------------------
            call UnitAddAbilityBJ('Arav', udg_Temp_Unit_2)
            call UnitRemoveAbilityBJ('Arav', udg_Temp_Unit_2)
            // --------------------
            call GroupAddUnitSimple(udg_Temp_Unit_2, udg_NW_Dummies)
            // --------------------
            call SetUnitScalePercent(udg_Temp_Unit_2, 200.00, 200.00, 200.00)
            call SetUnitFlyHeightBJ(udg_Temp_Unit_2, 40.00, 0.00)
            // --------------------
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\ProcMissile\\ProcMissile.mdl")
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Other\\Drain\\ManaDrainTarget.mdl")
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            set udg_Temp_Group_1=CreateGroup()
            call SaveGroupHandleBJ(udg_Temp_Group_1, StringHashBJ("group"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            set udg_Temp_Lightning_1=AddLightningEx(udg_NW_Lightning, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 100, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 40)
            call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 0.80, 1, 0.80)
            call SaveLightningHandleBJ(udg_Temp_Lightning_1, StringHashBJ("lightning"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            call SaveUnitHandleBJ(udg_Temp_Unit_1, StringHashBJ("caster"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveLocationHandleBJ(udg_Temp_Loc_1, StringHashBJ("center"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2), StringHashBJ("angle"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2), StringHashBJ("radius"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(GetRandomReal(udg_NW_Reals[4], udg_NW_Reals[5]), StringHashBJ("speed"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(( udg_NW_Reals[7] + ( udg_NW_Reals[8] * I2R(GetUnitAbilityLevelSwapped('A0L6', udg_Temp_Unit_1)) ) ), StringHashBJ("damage"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(( udg_NW_Reals[12] + ( udg_NW_Reals[13] * I2R(GetUnitAbilityLevelSwapped('A0L6', udg_Temp_Unit_1)) ) ), StringHashBJ("cone_damage"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            // Randomize rotaion direction (clockwise or counter-clockwise)
            // --------------------
            if ( Trig_NW_Loop_Func004Func002Func012Func045C() ) then
                call SaveBooleanBJ(true, StringHashBJ("direction"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            else
            endif
            call RemoveLocation(udg_Temp_Loc_2)
        else
        endif
        // -------------------------
        // Reduce interval time / reset interval
        // -------------------------
        set udg_Temp_Real_2=( udg_Temp_Real_2 - 0.03 )
        if ( Trig_NW_Loop_Func004Func002Func017C() ) then
            set udg_Temp_Real_2=udg_NW_Reals[0]
        else
        endif
        call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("interval"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
    else
        // -------------------------
        // Clear caster data
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_NW_Loop)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        // -------------------------
        if ( Trig_NW_Loop_Func004Func002Func010C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_NW_Loop_Func008Func003Func021C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Loop) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func026C takes nothing returns boolean
    if ( not ( LoadBooleanBJ(StringHashBJ("direction"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func038002003001 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func038002003002001 takes nothing returns boolean
    return ( IsUnitType(GetFilterUnit(), UNIT_TYPE_STRUCTURE) == false )
endfunction

function Trig_NW_Loop_Func008Func003Func038002003002002 takes nothing returns boolean
    return ( IsUnitEnemy(GetFilterUnit(), GetOwningPlayer(udg_Temp_Unit_2)) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func038002003002 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func038002003002001(), Trig_NW_Loop_Func008Func003Func038002003002002())
endfunction

function Trig_NW_Loop_Func008Func003Func038002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func038002003001(), Trig_NW_Loop_Func008Func003Func038002003002())
endfunction

function Trig_NW_Loop_Func008Func003Func039Func002C takes nothing returns boolean
    if ( not ( CosBJ(( udg_Temp_Real_4 - AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_3) )) > CosBJ(udg_NW_Reals[6]) ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func039A takes nothing returns nothing
    set udg_Temp_Loc_3=GetUnitLoc(GetEnumUnit())
    if ( Trig_NW_Loop_Func008Func003Func039Func002C() ) then
        call AddSpecialEffectTargetUnitBJ("chest", GetEnumUnit(), "Abilities\\Weapons\\FaerieDragonMissile\\FaerieDragonMissile.mdl")
        call DestroyEffectBJ(GetLastCreatedEffectBJ())
        // -------------------------
        call UnitDamageTargetBJ(udg_Temp_Unit_2, GetEnumUnit(), udg_Temp_Real_1, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_COLD)
        // -------------------------
        call SetUnitLifeBJ(udg_Temp_Unit_2, ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_2) + ( udg_Temp_Real_1 * udg_NW_Reals[9] ) ))
    else
    endif
    call RemoveLocation(udg_Temp_Loc_3)
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003001 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003002001 takes nothing returns boolean
    return ( IsUnitType(GetFilterUnit(), UNIT_TYPE_STRUCTURE) == false )
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003002002 takes nothing returns boolean
    return ( IsUnitEnemy(GetFilterUnit(), GetOwningPlayer(udg_Temp_Unit_2)) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003002 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func042Func001002003002001(), Trig_NW_Loop_Func008Func003Func042Func001002003002002())
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func042Func001002003001(), Trig_NW_Loop_Func008Func003Func042Func001002003002())
endfunction

function Trig_NW_Loop_Func008Func003Func042Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func042Func005C takes nothing returns boolean
    if ( ( udg_Temp_Unit_3 == null ) ) then
        return true
    endif
    if ( ( udg_Temp_Unit_3 == udg_Temp_Unit_1 ) ) then
        return true
    endif
    return false
endfunction

function Trig_NW_Loop_Func008Func003Func042C takes nothing returns boolean
    if ( not Trig_NW_Loop_Func008Func003Func042Func005C() ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func007Func004C takes nothing returns boolean
    if ( not ( udg_NW_Reals[11] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func007C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 < 64.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func008Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 < udg_NW_Reals[14] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func008Func015C takes nothing returns boolean
    if ( not ( RAbsBJ(( udg_Temp_Real_1 - udg_Temp_Real_3 )) < 6.00 ) ) then
        return false
    endif
    if ( not ( RAbsBJ(( udg_Temp_Real_2 - udg_Temp_Real_4 )) < 6.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func008C takes nothing returns boolean
    if ( not ( udg_NW_Reals[10] == 1.00 ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_CI_Frozen) == false ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_FH_Loop_Group_2) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 < 192.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044C takes nothing returns boolean
    if ( not ( udg_Temp_Unit_3 != null ) ) then
        return false
    endif
    if ( not ( udg_Temp_Unit_3 != udg_Temp_Unit_1 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( GetUnitCurrentOrder(udg_Temp_Unit_2) == String2OrderIdBJ("chemicalrage") ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
    if ( Trig_NW_Loop_Func008Func003C() ) then
        set udg_Temp_Unit_3=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        set udg_Temp_Loc_1=LoadLocationHandleBJ(StringHashBJ("center"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, LoadRealBJ(StringHashBJ("radius"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash), udg_Temp_Real_3)
        if ( Trig_NW_Loop_Func008Func003Func026C() ) then
            call SaveRealBJ(( udg_Temp_Real_3 + LoadRealBJ(StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash) ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        else
            call SaveRealBJ(( udg_Temp_Real_3 - LoadRealBJ(StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash) ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        endif
        call SetUnitPositionLoc(udg_Temp_Unit_1, udg_Temp_Loc_2)
        set udg_Temp_Lightning_1=LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        call MoveLightningEx(udg_Temp_Lightning_1, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 100, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 40)
        // -------------------------
        set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        // Position of casting unit and the end point of lightning
        set udg_Temp_Real_3=DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        set udg_Temp_Real_4=AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        // -------------------------
        // Picks unit withing the lightning's range of the caster
        // -------------------------
        set udg_Temp_Group_2=GetUnitsInRangeOfLocMatching(udg_Temp_Real_3, udg_Temp_Loc_1, Condition(function Trig_NW_Loop_Func008Func003Func038002003))
        call ForGroupBJ(udg_Temp_Group_2, function Trig_NW_Loop_Func008Func003Func039A)
        call DestroyGroup(udg_Temp_Group_2)
        // -------------------------
        if ( Trig_NW_Loop_Func008Func003Func042C() ) then
            set udg_Temp_Group_2=GetUnitsInRangeOfLocMatching(192.00, udg_Temp_Loc_2, Condition(function Trig_NW_Loop_Func008Func003Func042Func001002003))
            set udg_Temp_Unit_3=GroupPickRandomUnit(udg_Temp_Group_2)
            if ( Trig_NW_Loop_Func008Func003Func042Func003C() ) then
                call GroupAddUnitSimple(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                call SaveUnitHandleBJ(udg_Temp_Unit_3, StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
            else
            endif
            call DestroyGroup(udg_Temp_Group_2)
        else
        endif
        // -------------------------
        if ( Trig_NW_Loop_Func008Func003Func044C() ) then
            set udg_Temp_Loc_3=GetUnitLoc(udg_Temp_Unit_3)
            set udg_Temp_Real_5=DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3)
            if ( Trig_NW_Loop_Func008Func003Func044Func003C() ) then
                if ( Trig_NW_Loop_Func008Func003Func044Func003Func007C() ) then
                    call UnitDamageTargetBJ(udg_Temp_Unit_2, udg_Temp_Unit_3, LoadRealBJ(StringHashBJ("cone_damage"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash), ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL)
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl")
                    call DestroyEffectBJ(GetLastCreatedEffectBJ())
                    if ( Trig_NW_Loop_Func008Func003Func044Func003Func007Func004C() ) then
                        call GroupRemoveUnitSimple(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        // -------------------------
                        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_2)
                        // -------------------------
                        set udg_Temp_Loc_1=LoadLocationHandleBJ(StringHashBJ("center"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
                        // -------------------------
                        call RemoveLocation(udg_Temp_Loc_1)
                        // -------------------------
                        call DestroyLightningBJ(LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        // -------------------------
                        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        // -------------------------
                        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
                    else
                    endif
                else
                endif
                if ( Trig_NW_Loop_Func008Func003Func044Func003Func008C() ) then
                    set udg_Temp_Real_3=AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_2)
                    if ( Trig_NW_Loop_Func008Func003Func044Func003Func008Func005C() ) then
                        set udg_Temp_Loc_4=PolarProjectionBJ(udg_Temp_Loc_3, udg_Temp_Real_5, udg_Temp_Real_3)
                    else
                        set udg_Temp_Loc_4=PolarProjectionBJ(udg_Temp_Loc_3, udg_NW_Reals[14], udg_Temp_Real_3)
                    endif
                    // -------------------------
                    // Pathability check
                    // -------------------------
                    call CreateItemLoc('ratf', udg_Temp_Loc_4)
                    set udg_Temp_Loc_1=GetItemLoc(GetLastCreatedItem())
                    set udg_Temp_Real_1=GetLocationX(udg_Temp_Loc_1)
                    set udg_Temp_Real_2=GetLocationY(udg_Temp_Loc_1)
                    set udg_Temp_Real_3=GetLocationX(udg_Temp_Loc_4)
                    set udg_Temp_Real_4=GetLocationY(udg_Temp_Loc_4)
                    if ( Trig_NW_Loop_Func008Func003Func044Func003Func008Func015C() ) then
                        call SetUnitX(udg_Temp_Unit_3, udg_Temp_Real_3)
                        call SetUnitY(udg_Temp_Unit_3, udg_Temp_Real_4)
                    else
                    endif
                    call RemoveItem(GetLastCreatedItem())
                    call RemoveLocation(udg_Temp_Loc_1)
                    call RemoveLocation(udg_Temp_Loc_4)
                else
                endif
            else
                // -------------------------
                // If dragged unit is too far from the spirit, it stops being dragged. A new unit can the n be chosen to be dragged
                // If the caster (Tem_Unit_1) is saved as the unit, a new unit can be chose to be dragged
                // -------------------------
                call GroupRemoveUnitSimple(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
            endif
            call RemoveLocation(udg_Temp_Loc_2)
            call RemoveLocation(udg_Temp_Loc_3)
        else
        endif
    else
        // -------------------------
        // Clear dummy data
        // -------------------------
        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_1)
        // -------------------------
        set udg_Temp_Loc_1=LoadLocationHandleBJ(StringHashBJ("center"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        call RemoveLocation(udg_Temp_Loc_1)
        // -------------------------
        set udg_Temp_Group_1=LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        call DestroyGroup(udg_Temp_Group_1)
        // -------------------------
        call DestroyLightningBJ(LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_NW_Dummies)
        // -------------------------
        if ( Trig_NW_Loop_Func008Func003Func021C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_NW_Loop_Actions takes nothing returns nothing
    // -------------------------
    // The caster loop
    // -------------------------
    call ForGroupBJ(udg_NW_Loop, function Trig_NW_Loop_Func004A)
    // -------------------------
    // The projectile loop
    // -------------------------
    call ForGroupBJ(udg_NW_Dummies, function Trig_NW_Loop_Func008A)
endfunction

//===========================================================================
function InitTrig_NW_Loop takes nothing returns nothing
    set gg_trg_NW_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_NW_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_NW_Loop, 0.03)
    call TriggerAddAction(gg_trg_NW_Loop, function Trig_NW_Loop_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Initialize
//===========================================================================
function Trig_Contages_Insanctus_Initialize_Actions takes nothing returns nothing
    // -------------------------
    call InitHashtableBJ()
    set udg_CI_Hash=GetLastCreatedHashtableBJ()
    call InitHashtableBJ()
    set udg_Terrain_Hash=GetLastCreatedHashtableBJ()
    // -------------------------
    // Define the terain types in your map here
    // -------------------------
    set udg_CI_Terrain_Types[0]='Lgrs'
    set udg_CI_Terrain_Types[1]='Ldrt'
    set udg_CI_Terrain_Types[2]='Ldro'
    set udg_CI_Terrain_Types[3]='Lgrd'
    set udg_CI_Terrain_Types[4]='Nice'
    set udg_CI_Terrain_Types[5]='Nsnw'
    set udg_CI_Terrain_Types[6]='Nsnr'
    // -------------------------
    // Terrain Types (insert highest index)
    // -------------------------
    set udg_CI_Reals[12]=6.00
    // -------------------------
    // Change terrain, 1 = yes, other values = no
    // -------------------------
    set udg_CI_Reals[13]=1.00
    // --------------------------------------------------
    // --------------------------------------------------
    // -------------------------
    // Mana cost, base
    // -------------------------
    set udg_CI_Reals[0]=2.00
    // -------------------------
    // Mana cost, bonus per level
    // -------------------------
    set udg_CI_Reals[1]=1.00
    // -------------------------
    // AoE, base
    // -------------------------
    set udg_CI_Reals[2]=250.00
    // -------------------------
    // AoE, bonus per level
    // -------------------------
    set udg_CI_Reals[3]=50.00
    // -------------------------
    // Damage, base
    // -------------------------
    set udg_CI_Reals[4]=8.00
    // -------------------------
    // Damage, bonus per level
    // -------------------------
    set udg_CI_Reals[5]=2.00
    // -------------------------
    // Effect 1 spawn (yellow spirits), 1 = spawn, other values = no
    // -------------------------
    set udg_CI_Reals[6]=1.00
    // -------------------------
    // Effect 2 spawn (white spirits), 1 = spawn, other values = no
    // -------------------------
    set udg_CI_Reals[7]=1.00
    // -------------------------
    // Chance to freeze, base
    // -------------------------
    set udg_CI_Reals[8]=4.00
    // -------------------------
    // Chance to freeze, ability level bonus
    // -------------------------
    set udg_CI_Reals[9]=1.00
    // -------------------------
    // Freeze time
    // -------------------------
    set udg_CI_Reals[10]=2.00
    // -------------------------
    // Move aura (0 = Don't move, other values = move)
    // -------------------------
    set udg_CI_Reals[11]=1.00
    // -------------------------
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Initialize takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_Contages_Insanctus_Initialize, 0.00)
    call TriggerAddAction(gg_trg_Contages_Insanctus_Initialize, function Trig_Contages_Insanctus_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Activate
//===========================================================================
function Trig_Contages_Insanctus_Activate_Conditions takes nothing returns boolean
    if ( not ( GetIssuedOrderIdBJ() == String2OrderIdBJ("defend") ) ) then
        return false
    endif
    if ( not ( GetUnitAbilityLevelSwapped('A0L0', GetTriggerUnit()) > 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Activate_Func008C takes nothing returns boolean
    if ( not ( udg_CI_Reals[11] != 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Activate_Func019C takes nothing returns boolean
    if ( not ( udg_CI_Reals[11] != 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Activate_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    // -------------------------
    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
    call GroupAddUnitSimple(GetLastCreatedUnit(), udg_CI_SFX_Group)
    call SetUnitScalePercent(GetLastCreatedUnit(), 133.00, 133.00, 133.00)
    // -------------------------
    if ( Trig_Contages_Insanctus_Activate_Func008C() ) then
        call SaveUnitHandleBJ(GetTriggerUnit(), StringHashBJ("caster"), GetHandleIdBJ(GetLastCreatedUnit()), udg_CI_Hash)
        call SaveUnitHandleBJ(GetLastCreatedUnit(), StringHashBJ("dummy"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    else
    endif
    call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    call SaveRealBJ(( udg_CI_Reals[0] + ( I2R(GetUnitAbilityLevelSwapped('A0L0', udg_Temp_Unit_1)) * udg_CI_Reals[1] ) ), StringHashBJ("mana_cost"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    // -------------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_CI_Group)
    // -------------------------
    call EnableTrigger(gg_trg_Contages_Insanctus_Pulse)
    call EnableTrigger(gg_trg_Contages_Insanctus_Dummy_SFX_Remove)
    // -------------------------
    call RemoveLocation(udg_Temp_Loc_1)
    // -------------------------
    if ( Trig_Contages_Insanctus_Activate_Func019C() ) then
        call EnableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    else
    endif
    call EnableTrigger(gg_trg_Contages_Insanctus_Deactivate)
    // -------------------------
    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
    // -------------------------
    call TriggerSleepAction(0.00)
    // -------------------------
    call SetUnitAnimation(GetTriggerUnit(), "spell")
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Activate takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Activate=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_Insanctus_Activate, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(gg_trg_Contages_Insanctus_Activate, Condition(function Trig_Contages_Insanctus_Activate_Conditions))
    call TriggerAddAction(gg_trg_Contages_Insanctus_Activate, function Trig_Contages_Insanctus_Activate_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Deactivate
//===========================================================================
function Trig_Contages_Insanctus_Deactivate_Conditions takes nothing returns boolean
    if ( not ( GetIssuedOrderIdBJ() == String2OrderIdBJ("undefend") ) ) then
        return false
    endif
    if ( not ( GetUnitAbilityLevelSwapped('A0L0', GetTriggerUnit()) > 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Deactivate_Func004C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Deactivate_Func005C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_SFX_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Deactivate_Actions takes nothing returns nothing
    call GroupRemoveUnitSimple(GetTriggerUnit(), udg_CI_Group)
    call KillUnit(LoadUnitHandleBJ(StringHashBJ("dummy"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash))
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    if ( Trig_Contages_Insanctus_Deactivate_Func004C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
    if ( Trig_Contages_Insanctus_Deactivate_Func005C() ) then
        call DisableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    else
    endif
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Deactivate takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Deactivate=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Deactivate)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_Insanctus_Deactivate, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(gg_trg_Contages_Insanctus_Deactivate, Condition(function Trig_Contages_Insanctus_Deactivate_Conditions))
    call TriggerAddAction(gg_trg_Contages_Insanctus_Deactivate, function Trig_Contages_Insanctus_Deactivate_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Pulse
//===========================================================================
function Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func001C takes nothing returns boolean
    if ( not ( udg_CI_Reals[7] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func002C takes nothing returns boolean
    if ( not ( udg_CI_Reals[6] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func007C takes nothing returns boolean
    if ( not ( GetRandomInt(1, 2) == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003001 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002001 takes nothing returns boolean
    return ( IsUnitEnemy(GetFilterUnit(), GetOwningPlayer(udg_Temp_Unit_1)) == true )
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002002 takes nothing returns boolean
    return ( IsUnitType(GetFilterUnit(), UNIT_TYPE_MAGIC_IMMUNE) == false )
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002 takes nothing returns boolean
    return GetBooleanAnd(Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002001(), Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002002())
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003001(), Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002())
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012Func020C takes nothing returns boolean
    if ( not ( IsUnitInGroup(udg_Temp_Unit_2, udg_CI_Frozen) == false ) ) then
        return false
    endif
    if ( not ( GetRandomReal(1.00, 100.00) <= udg_Temp_Real_4 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012A takes nothing returns nothing
    set udg_Temp_Unit_2=GetEnumUnit()
    set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
    // -------------------------
    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
    set udg_Temp_Unit_3=GetLastCreatedUnit()
    call UnitApplyTimedLifeBJ(1.00, 'BTLF', udg_Temp_Unit_3)
    call UnitAddAbilityBJ('A0L4', udg_Temp_Unit_3)
    call SetUnitAbilityLevelSwapped('A0L4', udg_Temp_Unit_3, R2I(udg_Temp_Real_1))
    call IssueTargetOrderBJ(udg_Temp_Unit_3, "cripple", udg_Temp_Unit_2)
    call SetUnitScalePercent(udg_Temp_Unit_3, 66.00, 66.00, 66.00)
    // -------------------------
    call SetUnitLifeBJ(udg_Temp_Unit_2, ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_2) - ( udg_CI_Reals[4] + ( udg_CI_Reals[5] * udg_Temp_Real_1 ) ) ))
    // -------------------------
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_3, "Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl")
    call DestroyEffectBJ(GetLastCreatedEffectBJ())
    // -------------------------
    call RemoveLocation(udg_Temp_Loc_2)
    // -------------------------
    set udg_Temp_Real_4=( udg_CI_Reals[8] + ( udg_CI_Reals[9] * I2R(GetUnitAbilityLevelSwapped('A0L0', udg_Temp_Unit_1)) ) )
    if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012Func020C() ) then
        // -------------------------
        // Freeze picked unit
        // -------------------------
        call PauseUnitBJ(true, udg_Temp_Unit_2)
        call SetUnitTimeScalePercent(udg_Temp_Unit_2, 0.00)
        // -------------------------
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl")
        // -------------------------
        call SaveRealBJ(udg_CI_Reals[10], StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        // -------------------------
        call GroupAddUnitSimple(udg_Temp_Unit_2, udg_CI_Frozen)
        // -------------------------
        call EnableTrigger(gg_trg_Contages_Insanctus_Freeze)
    else
    endif
    // -------------------------
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014C takes nothing returns boolean
    if ( not ( udg_Temp_Real_3 == 2.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func005Func001C takes nothing returns boolean
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) == udg_CI_Terrain_Types[udg_loopA] ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007Func001C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 == 2 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005C takes nothing returns boolean
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) != 'Nice' ) ) then
        return false
    endif
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) != 'Nsnw' ) ) then
        return false
    endif
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) != 'Nsnr' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018C takes nothing returns boolean
    if ( not ( udg_CI_Reals[13] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func023C takes nothing returns boolean
    if ( not ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) > udg_Temp_Real_3 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) > udg_Temp_Real_3 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("mana_cost"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
    if ( Trig_Contages_Insanctus_Pulse_Func001Func003C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Real_1=I2R(GetUnitAbilityLevelSwapped('A0L0', udg_Temp_Unit_1))
        // -------------------------
        set udg_Temp_Real_2=GetRandomDirectionDeg()
        // -------------------------
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func007C() ) then
            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func002C() ) then
                set bj_forLoopAIndex=1
                set bj_forLoopAIndexEnd=2
                loop
                    exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                    // -------------------------
                    // Create effect 1, yellow spirits
                    // -------------------------
                    set udg_Temp_Real_3=GetRandomReal(32.00, 96.00)
                    set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_3, udg_Temp_Real_2)
                    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, GetRandomDirectionDeg())
                    set udg_Temp_Real_4=( 125.00 - ( 100.00 * ( udg_Temp_Real_3 / 256.00 ) ) )
                    call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Abilities\\Spells\\Orc\\EtherealForm\\SpiritWalkerChange.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect"), GetHandleIdBJ(GetLastCreatedUnit()), udg_CI_Hash)
                    call SetUnitScalePercent(GetLastCreatedUnit(), udg_Temp_Real_4, udg_Temp_Real_4, udg_Temp_Real_4)
                    call UnitApplyTimedLifeBJ(4.00, 'BTLF', GetLastCreatedUnit())
                    call RemoveLocation(udg_Temp_Loc_2)
                    set udg_Temp_Real_2=( udg_Temp_Real_2 + GetRandomReal(- 160.00, 160.00) )
                    set bj_forLoopAIndex=bj_forLoopAIndex + 1
                endloop
            else
            endif
        else
            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func001C() ) then
                // -------------------------
                // Create effect 2, yellow spirits
                // -------------------------
                set udg_Temp_Real_3=GetRandomReal(0.00, 48.00)
                set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_3, udg_Temp_Real_2)
                call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, GetRandomDirectionDeg())
                set udg_Temp_Real_4=( 50.00 - ( 100.00 * ( udg_Temp_Real_3 / 256.00 ) ) )
                call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Objects\\Spawnmodels\\Undead\\UndeadDissipate\\UndeadDissipate.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                call SetUnitScalePercent(GetLastCreatedUnit(), udg_Temp_Real_4, udg_Temp_Real_4, udg_Temp_Real_4)
                call UnitApplyTimedLifeBJ(4.00, 'BTLF', GetLastCreatedUnit())
                call RemoveLocation(udg_Temp_Loc_2)
            else
            endif
        endif
        // -------------------------
        set udg_Temp_Real_3=( udg_CI_Reals[0] + ( udg_CI_Reals[1] * udg_Temp_Real_1 ) )
        call SetUnitManaBJ(udg_Temp_Unit_1, ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) - ( udg_Temp_Real_3 / 4.00 ) ))
        // -------------------------
        set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        // -------------------------
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func014C() ) then
            // -------------------------
            // Every two seconds, damage enemies in range
            // -------------------------
            call AddSpecialEffectTargetUnitBJ("chest", LoadUnitHandleBJ(StringHashBJ("dummy"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash), "Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // -------------------------
            set udg_Temp_Real_2=( udg_CI_Reals[4] + ( udg_CI_Reals[5] * udg_Temp_Real_1 ) )
            set udg_Temp_Group_1=GetUnitsInRangeOfLocMatching(( udg_CI_Reals[2] + ( udg_CI_Reals[3] * udg_Temp_Real_1 ) ), udg_Temp_Loc_1, Condition(function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003))
            // -------------------------
            call ForGroupBJ(udg_Temp_Group_1, function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012A)
            call DestroyGroup(udg_Temp_Group_1)
            call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        else
            call SaveRealBJ(( udg_Temp_Real_3 + 0.50 ), StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        endif
        // -------------------------
        // Terrain changing system
        // -------------------------
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018C() ) then
            set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, ( 1 * SquareRoot(( 2.00 * Pow(128.00, 2.00) )) ), 225.00)
            set bj_forLoopAIndex=0
            set bj_forLoopAIndexEnd=2
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_2, ( I2R(GetForLoopIndexA()) * 128.00 ), 90.00)
                set bj_forLoopBIndex=0
                set bj_forLoopBIndexEnd=2
                loop
                    exitwhen bj_forLoopBIndex > bj_forLoopBIndexEnd
                    set udg_Temp_Loc_4=PolarProjectionBJ(udg_Temp_Loc_3, ( I2R(GetForLoopIndexB()) * 128.00 ), 0)
                    // -------------------------
                    // If terrain already changed, no changes
                    // -------------------------
                    if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005C() ) then
                        set udg_Temp_Integer_1=GetTerrainVarianceBJ(udg_Temp_Loc_4)
                        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_4, bj_UNIT_FACING)
                        call GroupAddUnitSimple(GetLastCreatedUnit(), udg_CI_Dummies)
                        call UnitApplyTimedLifeBJ(GetRandomReal(3.00, 7.00), 'BTLF', GetLastCreatedUnit())
                        set udg_loopA=0
                        loop
                            exitwhen udg_loopA > R2I(udg_CI_Reals[12])
                            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func005Func001C() ) then
                                // -------------------------
                                // Save original terrain type and variation
                                // -------------------------
                                call SaveIntegerBJ(udg_loopA, StringHashBJ("terrain_type"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
                                call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("terrain_variation"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
                            else
                            endif
                            set udg_loopA=udg_loopA + 1
                        endloop
                        set udg_Temp_Integer_1=GetRandomInt(1, 3)
                        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007C() ) then
                            call SetTerrainTypeBJ(udg_Temp_Loc_4, 'Nice', - 1, 1, 0)
                        else
                            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007Func001C() ) then
                                call SetTerrainTypeBJ(udg_Temp_Loc_4, 'Nsnw', - 1, 1, 0)
                            else
                                call SetTerrainTypeBJ(udg_Temp_Loc_4, 'Nsnr', - 1, 1, 0)
                            endif
                        endif
                        call EnableTrigger(gg_trg_Contages_insanctus_Terrain_Change)
                    else
                    endif
                    call RemoveLocation(udg_Temp_Loc_4)
                    set bj_forLoopBIndex=bj_forLoopBIndex + 1
                endloop
                call RemoveLocation(udg_Temp_Loc_3)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
            call RemoveLocation(udg_Temp_Loc_2)
        else
        endif
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_1)
    else
        call KillUnit(LoadUnitHandleBJ(StringHashBJ("dummy"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash))
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_Group)
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func023C() ) then
            call IssueImmediateOrderBJ(udg_Temp_Unit_1, "undefend")
        else
        endif
    endif
endfunction

function Trig_Contages_Insanctus_Pulse_Func002C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func003C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_SFX_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Actions takes nothing returns nothing
    call ForGroupBJ(udg_CI_Group, function Trig_Contages_Insanctus_Pulse_Func001A)
    if ( Trig_Contages_Insanctus_Pulse_Func002C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
    if ( Trig_Contages_Insanctus_Pulse_Func003C() ) then
        call DisableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    else
    endif
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Pulse takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Pulse=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Pulse)
    call TriggerRegisterTimerEventPeriodic(gg_trg_Contages_Insanctus_Pulse, 0.50)
    call TriggerAddAction(gg_trg_Contages_Insanctus_Pulse, function Trig_Contages_Insanctus_Pulse_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus SFX Move
//===========================================================================
function Trig_Contages_Insanctus_SFX_Move_Func001Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_SFX_Move_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    if ( Trig_Contages_Insanctus_SFX_Move_Func001Func002C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash))
        call SetUnitX(udg_Temp_Unit_1, GetLocationX(udg_Temp_Loc_1))
        call SetUnitY(udg_Temp_Unit_1, GetLocationY(udg_Temp_Loc_1))
        call RemoveLocation(udg_Temp_Loc_1)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_SFX_Group)
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        call UnitApplyTimedLifeBJ(0.01, 'BTLF', udg_Temp_Unit_1)
    endif
endfunction

function Trig_Contages_Insanctus_SFX_Move_Actions takes nothing returns nothing
    call ForGroupBJ(udg_CI_SFX_Group, function Trig_Contages_Insanctus_SFX_Move_Func001A)
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_SFX_Move takes nothing returns nothing
    set gg_trg_Contages_Insanctus_SFX_Move=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    call TriggerRegisterTimerEventPeriodic(gg_trg_Contages_Insanctus_SFX_Move, 0.03)
    call TriggerAddAction(gg_trg_Contages_Insanctus_SFX_Move, function Trig_Contages_Insanctus_SFX_Move_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Dummy SFX Remove
//===========================================================================
function Trig_Contages_Insanctus_Dummy_SFX_Remove_Conditions takes nothing returns boolean
    if ( not ( GetUnitTypeId(GetTriggerUnit()) == 'h0LD' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002001 takes nothing returns boolean
    return ( GetUnitTypeId(GetFilterUnit()) == 'h0LD' )
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002002 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002 takes nothing returns boolean
    return GetBooleanAnd(Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002001(), Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002002())
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func004C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_Temp_Group_1) == true ) ) then
        return false
    endif
    if ( not ( IsTriggerEnabled(gg_trg_Contages_Insanctus_Pulse) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Actions takes nothing returns nothing
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash))
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    set udg_Temp_Group_1=GetUnitsInRectMatching(GetPlayableMapRect(), Condition(function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002))
    if ( Trig_Contages_Insanctus_Dummy_SFX_Remove_Func004C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
    call DestroyGroup(udg_Temp_Group_1)
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Dummy_SFX_Remove takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Dummy_SFX_Remove=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Dummy_SFX_Remove)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_Insanctus_Dummy_SFX_Remove, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(gg_trg_Contages_Insanctus_Dummy_SFX_Remove, Condition(function Trig_Contages_Insanctus_Dummy_SFX_Remove_Conditions))
    call TriggerAddAction(gg_trg_Contages_Insanctus_Dummy_SFX_Remove, function Trig_Contages_Insanctus_Dummy_SFX_Remove_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Freeze
//===========================================================================
function Trig_Contages_Insanctus_Freeze_Func001Func004Func011C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Frozen) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Freeze_Func001Func004C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Freeze_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
    // --------------------
    if ( Trig_Contages_Insanctus_Freeze_Func001Func004C() ) then
        call SaveRealBJ(( udg_Temp_Real_1 - 0.25 ), StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_Frozen)
        // --------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash))
        // --------------------
        call PauseUnitBJ(false, udg_Temp_Unit_1)
        call SetUnitTimeScalePercent(udg_Temp_Unit_1, 100.00)
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        // --------------------
        if ( Trig_Contages_Insanctus_Freeze_Func001Func004Func011C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_Contages_Insanctus_Freeze_Actions takes nothing returns nothing
    call ForGroupBJ(udg_CI_Frozen, function Trig_Contages_Insanctus_Freeze_Func001A)
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Freeze takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Freeze=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Freeze)
    call TriggerRegisterTimerEventPeriodic(gg_trg_Contages_Insanctus_Freeze, 0.25)
    call TriggerAddAction(gg_trg_Contages_Insanctus_Freeze, function Trig_Contages_Insanctus_Freeze_Actions)
endfunction

//===========================================================================
// Trigger: Contages insanctus Terrain Change
//===========================================================================
function Trig_Contages_insanctus_Terrain_Change_Conditions takes nothing returns boolean
    if ( not ( IsUnitInGroup(GetTriggerUnit(), udg_CI_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_insanctus_Terrain_Change_Func003002003 takes nothing returns boolean
    return ( IsUnitInGroup(GetFilterUnit(), udg_CI_Group) == true )
endfunction

function Trig_Contages_insanctus_Terrain_Change_Func007C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_Temp_Group_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_insanctus_Terrain_Change_Func015C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_insanctus_Terrain_Change_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Group_1=GetUnitsInRangeOfLocMatching(400.00, udg_Temp_Loc_1, Condition(function Trig_Contages_insanctus_Terrain_Change_Func003002003))
    // --------------------
    // Checks that there are no Lich Kings freezing the area
    // --------------------
    if ( Trig_Contages_insanctus_Terrain_Change_Func007C() ) then
        call SetTerrainTypeBJ(udg_Temp_Loc_1, udg_CI_Terrain_Types[LoadIntegerBJ(StringHashBJ("terrain_type"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash)], LoadIntegerBJ(StringHashBJ("terrain_variation"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash), 1, 0)
    else
        // --------------------
        // If there is a LIch KIng nearby, then renew the timer
        // --------------------
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
        call UnitApplyTimedLifeBJ(GetRandomReal(3.00, 7.00), 'BTLF', GetLastCreatedUnit())
        // --------------------
        call GroupAddUnitSimple(GetLastCreatedUnit(), udg_CI_Dummies)
        // --------------------
        call SaveIntegerBJ(LoadIntegerBJ(StringHashBJ("terrain_type"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash), StringHashBJ("terrain_type"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
        call SaveIntegerBJ(LoadIntegerBJ(StringHashBJ("terrain_variation"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash), StringHashBJ("terrain_variation"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
    endif
    call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_Dummies)
    // --------------------
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash)
    // --------------------
    call DestroyGroup(udg_Temp_Group_1)
    call RemoveLocation(udg_Temp_Loc_1)
    // --------------------
    if ( Trig_Contages_insanctus_Terrain_Change_Func015C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
endfunction

//===========================================================================
function InitTrig_Contages_insanctus_Terrain_Change takes nothing returns nothing
    set gg_trg_Contages_insanctus_Terrain_Change=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_insanctus_Terrain_Change)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_insanctus_Terrain_Change, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(gg_trg_Contages_insanctus_Terrain_Change, Condition(function Trig_Contages_insanctus_Terrain_Change_Conditions))
    call TriggerAddAction(gg_trg_Contages_insanctus_Terrain_Change, function Trig_Contages_insanctus_Terrain_Change_Actions)
endfunction

function LK_InitTriggers takes nothing returns nothing
    call InitTrig_DW_Initialize()
    call InitTrig_Distortion_Wave()
    call InitTrig_DW_Ground_Effects()
    call InitTrig_DW_Burn()
    call InitTrig_DR_Initialize()
    call InitTrig_Distort_Reality()
    call InitTrig_DR_Loop()
    call InitTrig_FH_Init_Hash()
    call InitTrig_FH_Increase_Level()
    call InitTrig_Frostmournes_Hunger()
    call InitTrig_FH_Loop()
    call InitTrig_FH_Knockback()
    call InitTrig_FH_Freeze()
    call InitTrig_FH_Attack()
    call InitTrig_FH_Pick_Units()
    call InitTrig_MI_Initialize()
    call InitTrig_Mens_Imperium()
    call InitTrig_MI_Loop()
    call InitTrig_NW_Initialize()
    call InitTrig_Northrends_Wrath()
    call InitTrig_NW_Loop()
    call InitTrig_Contages_Insanctus_Initialize()
    call InitTrig_Contages_Insanctus_Activate()
    call InitTrig_Contages_Insanctus_Deactivate()
    call InitTrig_Contages_Insanctus_Pulse()
    call InitTrig_Contages_Insanctus_SFX_Move()
    call InitTrig_Contages_Insanctus_Dummy_SFX_Remove()
    call InitTrig_Contages_Insanctus_Freeze()
    call InitTrig_Contages_insanctus_Terrain_Change()
endfunction

function LK_Limit takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0LK', 1)
        set i = i + 1
    endloop
endfunction


//===========================================================================
//  Kyrestia the Firstborne - spells from "Forbidden Spell Pack 2.5" by -Berz- (rewritten with locals)
//===========================================================================
function KY_HammersWrath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local real dmg = 4.0 * GetUnitAbilityLevel(c, 'A0K1') * GetHeroInt(c, true)
    local unit h = CreateUnit(GetOwningPlayer(c), 'h0K1', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(h, 'BTLF', 0.85)
    call SetUnitVertexColor(h, 255, 255, 0, 76)
    call SetUnitFlyHeight(h, 75.0, 800.0)
    call SetUnitFacingTimed(h, 180.0, 0.20)
    call PauseUnit(t, true)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\ReviveHuman\\ReviveHuman.mdl", GetUnitX(t), GetUnitY(t)))
    call TriggerSleepAction(0.80)
    call PauseUnit(t, false)
    if GetWidgetLife(t) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", t, "origin"))
        call UnitDamageTarget(c, t, dmg, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set c = null
    set t = null
    set h = null
endfunction

function KY_SilentShout takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0K2')
    local unit d
    call TriggerSleepAction(0.0)
    set d = CreateUnit(GetOwningPlayer(c), 'h0K0', GetUnitX(c), GetUnitY(c), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, 'A0K3')
    call SetUnitAbilityLevel(d, 'A0K3', lv)
    call IssuePointOrder(d, "silence", GetUnitX(c), GetUnitY(c))
    set c = null
    set d = null
endfunction

function KY_BlessedHammer takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0K4')
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local real a = Atan2(GetSpellTargetY() - y0, GetSpellTargetX() - x0)
    local integer k = 1
    local real x
    local real y
    local unit d
    call SetUnitFacing(c, a * bj_RADTODEG)
    loop
        exitwhen k > 10
        call TriggerSleepAction(0.0)
        set x = x0 + 100.0 * k * Cos(a)
        set y = y0 + 100.0 * k * Sin(a)
        set d = CreateUnit(p, 'h0K2', x, y, 0.0)
        call UnitApplyTimedLife(d, 'BTLF', 1.0)
        call UnitAddAbility(d, 'A0K5')
        call SetUnitAbilityLevel(d, 'A0K5', lv)
        call IssueImmediateOrder(d, "thunderclap")
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl", x, y))
        set k = k + 1
    endloop
    set c = null
    set d = null
endfunction

function KY_GodsBlessing takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local boolean holy = GetRandomInt(1, 100) <= 50
    local effect e = null
    local group g = CreateGroup()
    local unit u
    if holy then
        call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
        call SetUnitInvulnerable(c, true)
        set e = AddSpecialEffectTarget("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", c, "origin")
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", c, "origin"))
    endif
    call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_LIFE) + 400.0)
    call UnitRemoveBuffs(c, false, true)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 400.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != c and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(c)) then
            call SetUnitState(u, UNIT_STATE_LIFE, GetUnitState(u, UNIT_STATE_LIFE) + 90.0)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\FaerieDragonMissile\\FaerieDragonMissile.mdl", u, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Transmute\\GoldBottleMissile.mdl", u, "chest"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if holy then
        call TriggerSleepAction(7.0)
        call SetUnitInvulnerable(c, false)
        call DestroyEffect(e)
    endif
    set c = null
    set e = null
endfunction

function KY_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0K1' then
        call KY_HammersWrath()
    elseif id == 'A0K2' then
        call KY_SilentShout()
    elseif id == 'A0K4' then
        call KY_BlessedHammer()
    elseif id == 'A0K6' then
        call KY_GodsBlessing()
    endif
endfunction

function KY_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KY_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0KY', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Magni Bronzebeard and Xal'atath - spells from "DD Universal Pack v5.1c" by Dark_Dragon,
//  rewritten for 1.24 (the pack itself needs the 1.30 natives)
//===========================================================================
function DX_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function DX_InMap takes real x, real y returns boolean
    return x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
endfunction

function DX_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, 'h0D0', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function DX_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

//---------------------------------------------------------------- Magni: Instinct Flash
function MG_FlashTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group hit = LoadGroupHandle(DX_HT, k, 1)
    local real vx = LoadReal(DX_HT, k, 2)
    local real vy = LoadReal(DX_HT, k, 3)
    local real dmg = LoadReal(DX_HT, k, 4)
    local integer n = LoadInteger(DX_HT, k, 5)
    local real x = GetUnitX(c) + vx
    local real y = GetUnitY(c) + vy
    local player p = GetOwningPlayer(c)
    local group g
    local unit u
    if n <= 0 or GetWidgetLife(c) <= 0.405 or not DX_InMap(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call SetUnitPathing(c, true)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        call SetUnitTimeScale(c, 1.0)
        call DestroyEffect(LoadEffectHandle(DX_HT, k, 6))
        call DestroyGroup(hit)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SetUnitX(c, x)
        call SetUnitY(c, y)
        call SaveInteger(DX_HT, k, 5, n - 1)
        if ModuloInteger(n, 3) == 0 then
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
        endif
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, 135.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                call GroupAddUnit(hit, u)
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", u, "chest"))
                call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set t = null
    set c = null
    set hit = null
endfunction

function MG_Flash takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0M1')
    local real dx = GetSpellTargetX() - GetUnitX(c)
    local real dy = GetSpellTargetY() - GetUnitY(c)
    local real d = SquareRoot(dx * dx + dy * dy)
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real dmg = 175.0
    if lv == 2 then
        set dmg = 285.0
    elseif lv >= 3 then
        set dmg = 400.0
    endif
    if d < 1.0 then
        set d = 1.0
    endif
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, CreateGroup())
    call SaveReal(DX_HT, k, 2, dx / d * 75.0)
    call SaveReal(DX_HT, k, 3, dy / d * 75.0)
    call SaveReal(DX_HT, k, 4, dmg)
    call SaveInteger(DX_HT, k, 5, R2I(d / 75.0))
    call SaveEffectHandle(DX_HT, k, 6, AddSpecialEffectTarget("Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl", c, "origin"))
    call SetUnitPathing(c, false)
    call SetUnitFacing(c, Atan2(dy, dx) * bj_RADTODEG)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 1.5)
    call TimerStart(t, 0.03, true, function MG_FlashTick)
    set c = null
    set t = null
endfunction

//---------------------------------------------------------------- Magni: Nature Blessing
function MG_BlessTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit u = LoadUnitHandle(DX_HT, k, 0)
    local integer h = GetHandleId(u)
    local integer n = LoadInteger(DX_HT, h, 21) - 1
    local real life = GetWidgetLife(u)
    if n <= 0 or life <= 0.405 then
        call UnitRemoveAbility(u, 'A0M6')
        call DestroyEffect(LoadEffectHandle(DX_HT, h, 23))
        call RemoveSavedInteger(DX_HT, h, 21)
        call RemoveSavedReal(DX_HT, h, 22)
        call RemoveSavedHandle(DX_HT, h, 23)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SaveInteger(DX_HT, h, 21, n)
        call SetWidgetLife(u, life + (GetUnitState(u, UNIT_STATE_MAX_LIFE) - life) * LoadReal(DX_HT, h, 22))
    endif
    set t = null
    set u = null
endfunction

function MG_Bless takes unit u, integer lv returns nothing
    local integer h = GetHandleId(u)
    local timer t
    if LoadInteger(DX_HT, h, 21) > 0 then
        call SaveInteger(DX_HT, h, 21, 20)
        if lv > GetUnitAbilityLevel(u, 'A0M6') then
            call SetUnitAbilityLevel(u, 'A0M6', lv)
            call SaveReal(DX_HT, h, 22, (3.0 + 2.0 * lv) * 0.005)
        endif
        return
    endif
    call UnitAddAbility(u, 'A0M6')
    call SetUnitAbilityLevel(u, 'A0M6', lv)
    call SaveInteger(DX_HT, h, 21, 20)
    call SaveReal(DX_HT, h, 22, (3.0 + 2.0 * lv) * 0.005)
    call SaveEffectHandle(DX_HT, h, 23, AddSpecialEffectTarget("Spells\\NatureBlessing\\GaiaShield.mdx", u, "origin"))
    set t = CreateTimer()
    call SaveUnitHandle(DX_HT, GetHandleId(t), 0, u)
    call TimerStart(t, 0.5, true, function MG_BlessTick)
    set t = null
endfunction

function MG_MissileTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group ms = LoadGroupHandle(DX_HT, k, 1)
    local integer n = LoadInteger(DX_HT, k, 2) + 1
    local integer lv = LoadInteger(DX_HT, k, 3)
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local group g = CreateGroup()
    local unit u
    call SaveInteger(DX_HT, k, 2, n)
    if n > 12 and n < 37 then
        call GroupAddGroup(ms, g)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if n == 13 then
                call SetUnitFlyHeight(u, 150.0, 200.0)
            endif
            call SetUnitX(u, GetUnitX(u) + (cx - GetUnitX(u)) / (37 - n))
            call SetUnitY(u, GetUnitY(u) + (cy - GetUnitY(u)) / (37 - n))
        endloop
    elseif n >= 37 then
        loop
            set u = FirstOfGroup(ms)
            exitwhen u == null
            call GroupRemoveUnit(ms, u)
            call RemoveUnit(u)
        endloop
        call DestroyGroup(ms)
        call DestroyEffect(AddSpecialEffect("Spells\\NatureBlessing\\NatureExplosion.mdx", cx, cy))
        call GroupEnumUnitsInRange(g, cx, cy, 250.0 + 50.0 * lv, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                call MG_Bless(u, lv)
            endif
        endloop
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    set g = null
    set t = null
    set c = null
    set ms = null
endfunction

function MG_Blessing takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group ms = CreateGroup()
    local integer i = 0
    local real a
    local real r
    local real x
    local real y
    local unit m
    loop
        exitwhen i >= 12
        set a = GetRandomReal(0.0, 6.2832)
        set r = GetRandomReal(400.0, 600.0)
        set x = GetUnitX(c) + r * Cos(a)
        set y = GetUnitY(c) + r * Sin(a)
        if not DX_InMap(x, y) then
            set x = GetUnitX(c)
            set y = GetUnitY(c)
        endif
        set m = CreateUnit(GetOwningPlayer(c), 'h0D1', x, y, a * bj_RADTODEG + 180.0)
        call SetUnitFlyHeight(m, GetRandomReal(50.0, 250.0), 500.0)
        call GroupAddUnit(ms, m)
        set i = i + 1
    endloop
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, ms)
    call SaveInteger(DX_HT, k, 2, 0)
    call SaveInteger(DX_HT, k, 3, GetUnitAbilityLevel(c, 'A0M2'))
    call TimerStart(t, 0.03, true, function MG_MissileTick)
    set c = null
    set t = null
    set ms = null
    set m = null
endfunction

//---------------------------------------------------------------- Magni: Algid Aura (passive)
function MG_AlgidPulse takes unit h, integer lv returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(h)
    local real aoe = 600.0
    local real dmg = 15.0
    if lv == 2 then
        set aoe = 650.0
        set dmg = 25.0
    elseif lv >= 3 then
        set aoe = 725.0
        set dmg = 35.0
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), aoe, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\ZigguratFrostMissile\\ZigguratFrostMissile.mdl", u, "head"))
            call DX_Cast(p, u, 'A0M7', lv, "slow")
            call DX_Spell(h, u, dmg)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function MG_AlgidTick takes nothing returns nothing
    local group g = CreateGroup()
    local unit h
    local integer lv
    local real tm
    local real per
    call GroupAddGroup(DX_Algid, g)
    loop
        set h = FirstOfGroup(g)
        exitwhen h == null
        call GroupRemoveUnit(g, h)
        set lv = GetUnitAbilityLevel(h, 'A0M3')
        if GetWidgetLife(h) > 0.405 and lv > 0 then
            set tm = LoadReal(DX_HT, GetHandleId(h), 30) + 0.5
            set per = 5.0
            if lv >= 3 then
                set per = 4.0
            endif
            if tm >= per then
                set tm = 0.0
                call MG_AlgidPulse(h, lv)
            endif
            call SaveReal(DX_HT, GetHandleId(h), 30, tm)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function MG_Learn takes nothing returns nothing
    if GetLearnedSkill() == 'A0M3' then
        call GroupAddUnit(DX_Algid, GetTriggerUnit())
    endif
endfunction

//---------------------------------------------------------------- Magni: Electrolix Zap (ultimate)
function MG_Zap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real aoe = 650.0
    local group g = CreateGroup()
    local group z = CreateGroup()
    local unit u
    local effect bolt = null
    local lightning array ls
    local integer m = 0
    local integer i = 0
    local real r
    local real a
    local real dmg = 300.0
    call DestroyEffect(AddSpecialEffect("Lightning\\Great Lightning.mdx", x, y))
    call DestroyEffect(AddSpecialEffect("war3mapImported\\MagniHammer.mdx", x, y))
    call TerrainDeformCrater(x, y, aoe, 200.0, 1000, false)
    loop
        exitwhen i >= 14
        set r = SquareRoot(GetRandomReal(0.0, aoe * aoe))
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(bolt)
        set bolt = AddSpecialEffect("Doodads\\Cinematic\\Lightningbolt\\Lightningbolt.mdl", x + r * Cos(a), y + r * Sin(a))
        if i == 4 then
            call GroupEnumUnitsInRange(g, x, y, aoe, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and IsUnitVisible(u, p) then
                    call GroupAddUnit(z, u)
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\LightningShield\\LightningShieldTarget.mdl", u, "origin"))
                endif
            endloop
        elseif i == 8 then
            if CountUnitsInGroup(z) > 0 then
                set dmg = RMinBJ(2400.0 / CountUnitsInGroup(z), 300.0)
            endif
            loop
                set u = FirstOfGroup(z)
                exitwhen u == null
                call GroupRemoveUnit(z, u)
                if GetWidgetLife(u) > 0.405 then
                    set ls[m] = AddLightningEx("CLPB", true, GetUnitX(u) + GetRandomReal(-250.0, 250.0), GetUnitY(u) + GetRandomReal(-250.0, 250.0), 1000.0, GetUnitX(u), GetUnitY(u), 60.0)
                    set m = m + 1
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", u, "origin"))
                    if dmg >= GetWidgetLife(u) and not IsUnitType(u, UNIT_TYPE_HERO) then
                        call SetUnitExploded(u, true)
                    endif
                    call DX_Spell(c, u, dmg)
                    if GetWidgetLife(u) > 0.405 then
                        call DX_Cast(p, u, 'Apg2', 1, "purge")
                    endif
                endif
            endloop
        elseif i == 11 then
            loop
                exitwhen m <= 0
                set m = m - 1
                call DestroyLightning(ls[m])
                set ls[m] = null
            endloop
        endif
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    loop
        exitwhen m <= 0
        set m = m - 1
        call DestroyLightning(ls[m])
        set ls[m] = null
    endloop
    call DestroyEffect(bolt)
    call DestroyGroup(g)
    call DestroyGroup(z)
    set g = null
    set z = null
    set bolt = null
    set c = null
endfunction

//---------------------------------------------------------------- Xal'atath: Shadow Crossing
function XA_Clone takes unit c, unit t, integer lv returns nothing
    local unit k = CreateUnit(GetOwningPlayer(c), GetUnitTypeId(t), GetUnitX(t), GetUnitY(t), GetUnitFacing(t))
    call SetUnitVertexColor(k, 120, 60, 200, 170)
    call UnitAddType(k, UNIT_TYPE_SUMMONED)
    call UnitApplyTimedLife(k, 'BTLF', 20.0)
    call UnitAddAbility(k, 'A0X6')
    call SetUnitAbilityLevel(k, 'A0X6', lv)
    call DX_Cast(GetOwningPlayer(c), k, 'A0X5', 1, "cripple")
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", k, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Spells\\ShadowCrossing\\SkullBuff.mdx", k, "overhead"))
    set k = null
endfunction

function XA_Shadow takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0X1')
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real aoe = 375.0
    local real dmg = 60.0
    local real mul = 2.25
    local real d
    local integer i = 0
    local group g = CreateGroup()
    local unit u
    if lv == 2 then
        set aoe = 425.0
        set dmg = 100.0
        set mul = 3.0
    elseif lv >= 3 then
        set aoe = 485.0
        set dmg = 160.0
        set mul = 4.0
    endif
    call DestroyEffect(AddSpecialEffect("Spells\\ShadowCrossing\\DarkNova.mdx", x, y))
    loop
        exitwhen i >= 8
        call DestroyEffect(AddSpecialEffect("Spells\\ShadowCrossing\\DarkPillar.mdx", x + aoe * 0.7 * Cos(i * 0.7854), y + aoe * 0.7 * Sin(i * 0.7854)))
        set i = i + 1
    endloop
    call TriggerSleepAction(0.35)
    call GroupEnumUnitsInRange(g, x, y, aoe, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DX_Ok(u, p) then
            set d = dmg
            if IsUnitType(u, UNIT_TYPE_HERO) and GetHeroInt(c, true) > GetHeroInt(u, true) then
                set d = d + mul * (GetHeroInt(c, true) - GetHeroInt(u, true))
            endif
            call DestroyEffect(AddSpecialEffectTarget("Spells\\ShadowCrossing\\DeathMark.MDX", u, "origin"))
            call DX_Spell(c, u, d)
            if GetWidgetLife(u) <= 0.405 then
                if not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
                    call XA_Clone(c, u, lv)
                endif
            else
                call DX_Cast(p, u, 'A0X4', lv, "slow")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//---------------------------------------------------------------- Xal'atath: Summon Voidwalkers
function XA_Summon takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0X2')
    local integer i = 0
    local integer id
    local real a
    local real r
    local real x
    local real y
    local unit u
    loop
        exitwhen i >= 3
        set id = 'n0X1'
        if lv == 2 then
            set id = 'n0X2'
        elseif lv >= 3 then
            set id = 'n0X2'
            if i == 0 then
                set id = 'n0X3'
            endif
        endif
        set a = GetRandomReal(0.0, 6.2832)
        set r = GetRandomReal(100.0, 300.0)
        set x = GetUnitX(c) + r * Cos(a)
        set y = GetUnitY(c) + r * Sin(a)
        if not DX_InMap(x, y) then
            set x = GetUnitX(c)
            set y = GetUnitY(c)
        endif
        set u = CreateUnit(GetOwningPlayer(c), id, x, y, GetUnitFacing(c))
        call UnitAddType(u, UNIT_TYPE_SUMMONED)
        call UnitApplyTimedLife(u, 'BTLF', 40.0)
        call DestroyEffect(AddSpecialEffect("Spells\\SummonSkeletons\\NecroticBlast.mdx", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
        set i = i + 1
    endloop
    set c = null
    set u = null
endfunction

//---------------------------------------------------------------- Xal'atath: Void Blades
function XA_BladeTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group bl = LoadGroupHandle(DX_HT, k, 1)
    local real vx = LoadReal(DX_HT, k, 2)
    local real vy = LoadReal(DX_HT, k, 3)
    local integer n = LoadInteger(DX_HT, k, 4) - 1
    local real dmg = LoadReal(DX_HT, k, 5)
    local integer lv = LoadInteger(DX_HT, k, 6)
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local group e = CreateGroup()
    local group hit
    local unit b
    local unit u
    local real x
    local real y
    call SaveInteger(DX_HT, k, 4, n)
    call GroupAddGroup(bl, g)
    loop
        set b = FirstOfGroup(g)
        exitwhen b == null
        call GroupRemoveUnit(g, b)
        set hit = LoadGroupHandle(DX_HT, GetHandleId(b), 40)
        set x = GetUnitX(b) + vx
        set y = GetUnitY(b) + vy
        if n <= 0 or not DX_InMap(x, y) then
            call GroupRemoveUnit(bl, b)
            call DestroyGroup(hit)
            call FlushChildHashtable(DX_HT, GetHandleId(b))
            call RemoveUnit(b)
        else
            call SetUnitX(b, x)
            call SetUnitY(b, y)
            call GroupEnumUnitsInRange(e, x, y, 100.0, null)
            loop
                set u = FirstOfGroup(e)
                exitwhen u == null
                call GroupRemoveUnit(e, u)
                if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                    call GroupAddUnit(hit, u)
                    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", u, "chest"))
                    call DX_Spell(c, u, dmg)
                    if GetWidgetLife(u) > 0.405 then
                        call SetUnitPosition(u, GetUnitX(u) + vx * 1.5, GetUnitY(u) + vy * 1.5)
                        call DX_Cast(p, u, 'A0X4', lv, "slow")
                    endif
                endif
            endloop
        endif
    endloop
    if FirstOfGroup(bl) == null then
        call DestroyGroup(bl)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    call DestroyGroup(e)
    set g = null
    set e = null
    set t = null
    set c = null
    set bl = null
    set hit = null
endfunction

function XA_Blades takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0X3')
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real a = Atan2(GetSpellTargetY() - cy, GetSpellTargetX() - cx)
    local integer n = 4 + lv
    local integer i = 0
    local real off
    local real x
    local real y
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group bl = CreateGroup()
    local unit b
    loop
        exitwhen i >= n
        set off = -225.0 + 450.0 * i / (n - 1)
        set x = cx + off * Cos(a + 1.5708) + 50.0 * Cos(a)
        set y = cy + off * Sin(a + 1.5708) + 50.0 * Sin(a)
        if DX_InMap(x, y) then
            set b = CreateUnit(GetOwningPlayer(c), 'h0D2', x, y, a * bj_RADTODEG)
            call SetUnitVertexColor(b, 170, 80, 255, 255)
            call SetUnitFlyHeight(b, 60.0, 0.0)
            call SaveGroupHandle(DX_HT, GetHandleId(b), 40, CreateGroup())
            call GroupAddUnit(bl, b)
        endif
        set i = i + 1
    endloop
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, bl)
    call SaveReal(DX_HT, k, 2, 30.0 * Cos(a))
    call SaveReal(DX_HT, k, 3, 30.0 * Sin(a))
    call SaveInteger(DX_HT, k, 4, 40)
    call SaveReal(DX_HT, k, 5, 20.0 + 40.0 * lv)
    call SaveInteger(DX_HT, k, 6, lv)
    call TimerStart(t, 0.03, true, function XA_BladeTick)
    set c = null
    set t = null
    set bl = null
    set b = null
endfunction

//---------------------------------------------------------------- Xal'atath: Black Magic (ultimate)
function XA_StabTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local unit v = LoadUnitHandle(DX_HT, k, 1)
    local group sw = LoadGroupHandle(DX_HT, k, 2)
    local integer n = LoadInteger(DX_HT, k, 3) + 1
    local group g = CreateGroup()
    local unit s
    call SaveInteger(DX_HT, k, 3, n)
    call GroupAddGroup(sw, g)
    loop
        set s = FirstOfGroup(g)
        exitwhen s == null
        call GroupRemoveUnit(g, s)
        if n > 20 and n < 30 then
            call SetUnitX(s, GetUnitX(s) + (GetUnitX(v) - GetUnitX(s)) / (30 - n))
            call SetUnitY(s, GetUnitY(s) + (GetUnitY(v) - GetUnitY(s)) / (30 - n))
        elseif n >= 30 then
            call GroupRemoveUnit(sw, s)
            call RemoveUnit(s)
            if GetWidgetLife(v) > 0.405 then
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
                call DX_Spell(c, v, 60.0)
            endif
        endif
    endloop
    if n >= 30 then
        call DestroyGroup(sw)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    set g = null
    set t = null
    set c = null
    set v = null
    set sw = null
endfunction

function XA_MagicHit takes unit c, unit v returns nothing
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group sw = CreateGroup()
    local integer i = 0
    local real a = GetRandomReal(0.0, 6.2832)
    local real x
    local real y
    local unit s
    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
    call DX_Spell(c, v, GetUnitState(v, UNIT_STATE_MAX_LIFE) * 0.25)
    if GetWidgetLife(v) > 0.405 then
        call DX_Cast(GetOwningPlayer(c), v, 'A0X8', 1, "entanglingroots")
        loop
            exitwhen i >= 3
            set x = GetUnitX(v) + 300.0 * Cos(a + i * 2.0944)
            set y = GetUnitY(v) + 300.0 * Sin(a + i * 2.0944)
            if not DX_InMap(x, y) then
                set x = GetUnitX(v)
                set y = GetUnitY(v)
            endif
            set s = CreateUnit(GetOwningPlayer(c), 'h0D2', x, y, (a + i * 2.0944) * bj_RADTODEG + 180.0)
            call SetUnitVertexColor(s, 170, 80, 255, 255)
            call SetUnitFlyHeight(s, 120.0, 0.0)
            call GroupAddUnit(sw, s)
            set i = i + 1
        endloop
    endif
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveUnitHandle(DX_HT, k, 1, v)
    call SaveGroupHandle(DX_HT, k, 2, sw)
    call SaveInteger(DX_HT, k, 3, 0)
    call TimerStart(t, 0.03, true, function XA_StabTick)
    set t = null
    set sw = null
    set s = null
endfunction

function XA_MagicTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local unit s = LoadUnitHandle(DX_HT, k, 1)
    local unit v = LoadUnitHandle(DX_HT, k, 2)
    local integer n = LoadInteger(DX_HT, k, 3) + 1
    local real dx = GetUnitX(v) - GetUnitX(s)
    local real dy = GetUnitY(v) - GetUnitY(s)
    local real d = SquareRoot(dx * dx + dy * dy)
    call SaveInteger(DX_HT, k, 3, n)
    if GetWidgetLife(v) <= 0.405 or n > 300 or d <= 35.0 then
        call RemoveUnit(s)
        if d <= 35.0 and GetWidgetLife(v) > 0.405 then
            call XA_MagicHit(c, v)
        endif
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SetUnitX(s, GetUnitX(s) + dx / d * 30.0)
        call SetUnitY(s, GetUnitY(s) + dy / d * 30.0)
        call SetUnitFacing(s, Atan2(dy, dx) * bj_RADTODEG)
    endif
    set t = null
    set c = null
    set s = null
    set v = null
endfunction

function XA_Magic takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real a = Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c))
    local unit s = CreateUnit(GetOwningPlayer(c), 'h0D2', GetUnitX(c) + 60.0 * Cos(a), GetUnitY(c) + 60.0 * Sin(a), a * bj_RADTODEG)
    call SetUnitVertexColor(s, 170, 80, 255, 255)
    call SetUnitFlyHeight(s, 70.0, 0.0)
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveUnitHandle(DX_HT, k, 1, s)
    call SaveUnitHandle(DX_HT, k, 2, v)
    call SaveInteger(DX_HT, k, 3, 0)
    call TimerStart(t, 0.03, true, function XA_MagicTick)
    set c = null
    set v = null
    set t = null
    set s = null
endfunction

//---------------------------------------------------------------- dispatch
function DX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0M1' then
        call MG_Flash()
    elseif id == 'A0M2' then
        call MG_Blessing()
    elseif id == 'A0M4' then
        call MG_Zap()
    elseif id == 'A0X1' then
        call XA_Shadow()
    elseif id == 'A0X2' then
        call XA_Summon()
    elseif id == 'A0X3' then
        call XA_Blades()
    elseif id == 'A0X7' then
        call XA_Magic()
    endif
endfunction

function DX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger l = CreateTrigger()
    local integer i = 0
    set DX_HT = InitHashtable()
    set DX_Algid = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function DX_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(l, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(l, function MG_Learn)
    call TimerStart(CreateTimer(), 0.5, true, function MG_AlgidTick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0MG', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0XA', 1)
        set i = i + 1
    endloop
    set t = null
    set l = null
endfunction


//===========================================================================
//  Blademistress and Zarah'Shar spells (Slash Strike from DD Universal Pack, the rest from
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

//---------------------------------------------------------------- Blademistress: Slash Strike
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
            call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", c, "origin"))
            call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call IssueTargetOrder(c, "attack", v)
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
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", u, "chest"))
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
    call SaveReal(H3_HT, k, 3, 20.0 + 40.0 * lv)
    call SaveInteger(H3_HT, k, 4, 0)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl", GetUnitX(c), GetUnitY(c)))
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 2.0)
    call TimerStart(t, 0.03, true, function BM_SlashTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Bite of Death
function ZS_Bite takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z1')
    local real before = GetWidgetLife(v)
    local real dealt
    local unit d = CreateUnit(GetOwningPlayer(c), 'h0N0', GetUnitX(v), GetUnitY(v), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, 'A0Z5')
    call SetUnitAbilityLevel(d, 'A0Z5', lv)
    call IssueTargetOrder(d, "faeriefire", v)
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", v, "origin"))
    call H3_Spell(c, v, 75.0 * lv)
    set dealt = before - RMaxBJ(GetWidgetLife(v), 0.0)
    if dealt > 0.0 then
        call SetWidgetLife(c, GetWidgetLife(c) + dealt)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
    endif
    set c = null
    set v = null
    set d = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Nether Chains
function ZS_Chains takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z2')
    local integer n = 0
    local integer i
    local unit u
    local group g = CreateGroup()
    local group pick = CreateGroup()
    local player p = GetOwningPlayer(c)
    local lightning array ls
    local integer m
    loop
        exitwhen n >= 6 or GetWidgetLife(c) <= 0.405
        call DestroyEffect(AddSpecialEffect("Spells\\ShadowCrossing\\DarkPillar.mdx", x, y))
        call GroupEnumUnitsInRange(g, x, y, 450.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if H3_Ok(u, p) then
                call GroupAddUnit(pick, u)
            endif
        endloop
        set i = 0
        set m = 0
        loop
            exitwhen i >= lv
            set u = GroupPickRandomUnit(pick)
            exitwhen u == null
            call GroupRemoveUnit(pick, u)
            set ls[m] = AddLightningEx("AFOD", true, x, y, 120.0, GetUnitX(u), GetUnitY(u), 60.0)
            set m = m + 1
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "chest"))
            call H3_Spell(c, u, 25.0 + 10.0 * lv)
            set i = i + 1
        endloop
        call GroupClear(pick)
        call TriggerSleepAction(0.35)
        loop
            exitwhen m <= 0
            set m = m - 1
            call DestroyLightning(ls[m])
            set ls[m] = null
        endloop
        call TriggerSleepAction(0.65)
        set n = n + 1
    endloop
    call DestroyGroup(g)
    call DestroyGroup(pick)
    set g = null
    set pick = null
    set c = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Nether Pulse
function ZS_Pulse takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z3')
    local real amt = 10.0 + 40.0 * lv
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Feedback\\SpellBreakerAttack.mdl", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 350.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H3_Ok(u, p) then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", u, "overhead"))
            call SetUnitState(u, UNIT_STATE_MANA, RMaxBJ(0.0, GetUnitState(u, UNIT_STATE_MANA) - amt))
            call H3_Spell(c, u, amt)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Unholy Execution (ultimate)
function ZS_Execute takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) * 0.85))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", v, "origin"))
    call H3_Spell(c, v, 300.0)
    if GetWidgetLife(v) > 0.405 and GetWidgetLife(v) < GetUnitState(v, UNIT_STATE_MAX_LIFE) * 0.2 then
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Undead\\UndeadDissipate\\UndeadDissipate.mdl", v, "origin"))
        call UnitDamageTarget(c, v, GetWidgetLife(v) + 1000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set c = null
    set v = null
endfunction

//---------------------------------------------------------------- dispatch
function H3_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0B1' then
        call BM_Slash()
    elseif id == 'A0Z1' then
        call ZS_Bite()
    elseif id == 'A0Z2' then
        call ZS_Chains()
    elseif id == 'A0Z3' then
        call ZS_Pulse()
    elseif id == 'A0Z4' then
        call ZS_Execute()
    endif
endfunction

function H3_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H3_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H3_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0DK', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0BM', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0ZS', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Deathrose: Thorn (H0DR) / Bloom (H0DS) stance switch.  The Bloom spells copy the levels of the Thorn
//  spells in the same buttons; the set that does not belong to the current stance is hidden for its owner.
//===========================================================================
function DR_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local boolean alt = GetUnitTypeId(u) == 'H0DS'
    local integer i = 0
    local integer lv
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(DR_G, u)
        set u = null
        return
    endif
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, DR_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, DR_A[i]) == 0 then
                call UnitAddAbility(u, DR_A[i])
                call UnitMakeAbilityPermanent(u, true, DR_A[i])
                call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, DR_A[i]) != lv then
                call SetUnitAbilityLevel(u, DR_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    // no stance switch while Rose Ascendant (Avatar) lasts: the Bloom button is hidden until it ends
    if not alt then
        call SetPlayerAbilityAvailable(p, 'A0R0', GetUnitAbilityLevel(u, 'BHav') == 0)
    endif
    if alt != DR_Alt[pid] then
        set DR_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, DR_S[i], not alt)
            call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            set i = i + 1
        endloop
        if alt then
            call SetPlayerTechMaxAllowed(p, 'H0DR', 0)
        else
            call SetPlayerTechMaxAllowed(p, 'H0DR', 1)
        endif
    endif
    set u = null
endfunction

function DR_Tick takes nothing returns nothing
    call ForGroup(DR_G, function DR_Each)
endfunction

function DR_Enter takes nothing returns nothing
    local integer id = GetUnitTypeId(GetTriggerUnit())
    if id == 'H0DR' or id == 'H0DS' then
        call GroupAddUnit(DR_G, GetTriggerUnit())
    endif
endfunction

function DR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set DR_G = CreateGroup()
    set DR_S[0] = 'A0R1'
    set DR_A[0] = 'A0R5'
    set DR_S[1] = 'A0R2'
    set DR_A[1] = 'A0R6'
    set DR_S[2] = 'A0R3'
    set DR_A[2] = 'A0R7'
    set DR_S[3] = 'A0R4'
    set DR_A[3] = 'A0R8'
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function DR_Enter)
    call TimerStart(CreateTimer(), 0.25, true, function DR_Tick)
    loop
        exitwhen i > 11
        set DR_Alt[i] = false
        call SetPlayerTechMaxAllowed(Player(i), 'H0DR', 1)
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction


//===========================================================================
//  King Varian Wrynn - spells from Forbidden Spell Pack 2.5 (Double Edge, Heroic Strike, Blade Fury,
//  Quick Blades), rewritten for 1.24 with local variables
//===========================================================================
function VR_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, 'h0V0', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function VR_Wave takes player p, real x, real y, real a, integer lv returns nothing
    local unit d = CreateUnit(p, 'h0V0', x, y, a * bj_RADTODEG)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, 'A0V6')
    call SetUnitAbilityLevel(d, 'A0V6', lv)
    call IssuePointOrder(d, "shockwave", x + 500.0 * Cos(a), y + 500.0 * Sin(a))
    set d = null
endfunction

//---------------------------------------------------------------- Q Charge (Double Edge)
function VR_ChargeTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(VR_HT, k, 0)
    local unit v = LoadUnitHandle(VR_HT, k, 1)
    local integer lv = LoadInteger(VR_HT, k, 2)
    local integer n = LoadInteger(VR_HT, k, 3)
    local real a = LoadReal(VR_HT, k, 4)
    local real mx = LoadReal(VR_HT, k, 5)
    local real my = LoadReal(VR_HT, k, 6)
    local player p = GetOwningPlayer(c)
    if n > 0 and GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
        call SetUnitX(c, GetUnitX(c) + (mx - 45.0 * Cos(a) - GetUnitX(c)) / n)
        call SetUnitY(c, GetUnitY(c) + (my - 45.0 * Sin(a) - GetUnitY(c)) / n)
        call SetUnitX(v, GetUnitX(v) + (mx + 45.0 * Cos(a) - GetUnitX(v)) / n)
        call SetUnitY(v, GetUnitY(v) + (my + 45.0 * Sin(a) - GetUnitY(v)) / n)
        if ModuloInteger(n, 2) == 0 then
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(v), GetUnitY(v)))
        endif
        call SaveInteger(VR_HT, k, 3, n - 1)
    else
        call SetUnitPathing(c, true)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        if GetWidgetLife(v) > 0.405 then
            call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
        endif
        if GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", mx, my))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", mx, my))
            call TerrainDeformCrater(mx, my, 250.0, 40.0, 500, false)
            call UnitDamageTarget(c, v, 25.0 + 50.0 * lv, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call VR_Cast(p, v, 'A0V5', lv, "thunderbolt")
            call VR_Wave(p, mx, my, a + 1.5708, lv)
            call VR_Wave(p, mx, my, a - 1.5708, lv)
        endif
        call FlushChildHashtable(VR_HT, k)
        call DestroyTimer(t)
    endif
    set t = null
    set c = null
    set v = null
endfunction

function VR_Charge takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real a = Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c))
    call SaveUnitHandle(VR_HT, k, 0, c)
    call SaveUnitHandle(VR_HT, k, 1, v)
    call SaveInteger(VR_HT, k, 2, GetUnitAbilityLevel(c, 'A0V1'))
    call SaveInteger(VR_HT, k, 3, 10)
    call SaveReal(VR_HT, k, 4, a)
    call SaveReal(VR_HT, k, 5, (GetUnitX(c) + GetUnitX(v)) * 0.5)
    call SaveReal(VR_HT, k, 6, (GetUnitY(c) + GetUnitY(v)) * 0.5)
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call TimerStart(t, 0.03, true, function VR_ChargeTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- W Heroic Strike
function VR_Disabled takes unit v returns boolean
    return GetUnitAbilityLevel(v, 'BPSE') > 0 or GetUnitAbilityLevel(v, 'BSTN') > 0 or GetUnitAbilityLevel(v, 'BHtc') > 0 or GetUnitAbilityLevel(v, 'Bslo') > 0 or GetUnitAbilityLevel(v, 'Bfro') > 0 or GetUnitAbilityLevel(v, 'BEer') > 0 or GetUnitAbilityLevel(v, 'Bcri') > 0 or GetUnitAbilityLevel(v, 'BUfa') > 0
endfunction

function VR_Strike takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local real dmg = 80.0 * GetUnitAbilityLevel(c, 'A0V2') + GetHeroStr(c, true)
    if VR_Disabled(v) then
        set dmg = dmg * 1.5
    endif
    call SetUnitAnimation(c, "attack slam")
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Stampede\\StampedeMissileDeath.mdl", v, "origin"))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(v), GetUnitY(v)))
    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", v, "chest"))
    call TerrainDeformCrater(GetUnitX(v), GetUnitY(v), 180.0, 30.0, 400, false)
    call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    set c = null
    set v = null
endfunction

//---------------------------------------------------------------- E Blade Fury (passive)
function VR_Attacked takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit a = GetAttacker()
    local integer lv = GetUnitAbilityLevel(c, 'A0V3')
    local real x
    local real y
    local real ang
    if lv > 0 and a != null and IsUnitEnemy(a, GetOwningPlayer(c)) and GetWidgetLife(c) > 0.405 and GetWidgetLife(a) > 0.405 and not IsUnitType(a, UNIT_TYPE_STRUCTURE) and not IsUnitType(a, UNIT_TYPE_FLYING) and GetRandomInt(1, 100) <= 10 + 5 * lv and TimerGetElapsed(VR_Clock) >= LoadReal(VR_HT, GetHandleId(c), 1) then
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        set ang = Atan2(GetUnitY(a) - y, GetUnitX(a) - x)
        if (GetUnitX(a) - x) * (GetUnitX(a) - x) + (GetUnitY(a) - y) * (GetUnitY(a) - y) <= 700.0 * 700.0 then
            call SaveReal(VR_HT, GetHandleId(c), 1, TimerGetElapsed(VR_Clock) + 2.0)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", x, y))
            call SetUnitX(c, GetUnitX(a) - 70.0 * Cos(ang))
            call SetUnitY(c, GetUnitY(a) - 70.0 * Sin(ang))
            call SetUnitFacing(c, ang * bj_RADTODEG)
            call SetUnitAnimation(c, "attack slam")
            call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", a, "chest"))
            call UnitDamageTarget(c, a, 40.0 * lv, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call TriggerSleepAction(0.2)
            if GetWidgetLife(c) > 0.405 then
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", GetUnitX(c), GetUnitY(c)))
                call SetUnitX(c, x)
                call SetUnitY(c, y)
            endif
        endif
    endif
    set c = null
    set a = null
endfunction

function VR_Learn takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if GetLearnedSkill() == 'A0V3' then
        if GetUnitAbilityLevel(c, 'A0V7') == 0 then
            call UnitAddAbility(c, 'A0V7')
            call UnitMakeAbilityPermanent(c, true, 'A0V7')
        endif
        call SetUnitAbilityLevel(c, 'A0V7', GetUnitAbilityLevel(c, 'A0V3'))
    endif
    set c = null
endfunction

//---------------------------------------------------------------- R Twin Blades of Fury (Quick Blades)
function VR_Fury takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local player p = GetOwningPlayer(c)
    local integer i = 0
    local real a
    local effect e1
    local effect e2
    call AddUnitAnimationProperties(c, "upgrade", true)
    call AddUnitAnimationProperties(c, "two", true)
    call VR_Cast(p, v, 'A0V5', 4, "thunderbolt")
    loop
        exitwhen i >= 10 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", GetUnitX(v) + 90.0 * Cos(a), GetUnitY(v) + 90.0 * Sin(a)))
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", v, "chest"))
        call SetUnitFacing(c, Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c)) * bj_RADTODEG)
        call SetUnitAnimation(c, "attack")
        call UnitDamageTarget(c, v, 50.0, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    call UnitAddAbility(c, 'A0V8')
    set e1 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand left")
    set e2 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand right")
    call TriggerSleepAction(20.0)
    call UnitRemoveAbility(c, 'A0V8')
    call DestroyEffect(e1)
    call DestroyEffect(e2)
    call AddUnitAnimationProperties(c, "two", false)
    call AddUnitAnimationProperties(c, "upgrade", false)
    set c = null
    set v = null
    set e1 = null
    set e2 = null
endfunction

//---------------------------------------------------------------- dispatch
function VR_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0V1' then
        call VR_Charge()
    elseif id == 'A0V2' then
        call VR_Strike()
    elseif id == 'A0V4' then
        call VR_Fury()
    endif
endfunction

//===========================================================================
//  Varian Wrynn: Regal Presence (innate) and the trial of the Emperor of Mankind at hero level 10.
//  Object data: vw_data.py, which also generates the VW_Data table of tiers and rewards below.
//
//  Hashtable keys:  hero   0 state (0 none / 1 trial running / 2 done / 3 waiting for him to rise), 1 Emperor
//                   Emperor 5 hero, 6 tier, 7 pure damage
//                   burning unit 10 ticks left, 11 damage per second, 12 source
//===========================================================================
function VW_Data takes nothing returns nothing
    set VW_NT = 7
    set VW_TFood[0] = 0
    set VW_TUnit[0] = 'n0E1'
    set VW_TItem[0] = 'I170'
    set VW_TIn[0] = "How disappointing."
    set VW_TOut[0] = "Be better."
    set VW_TPure[0] = false
    set VW_TFood[1] = 50
    set VW_TUnit[1] = 'n0E2'
    set VW_TItem[1] = 'I171'
    set VW_TIn[1] = "You have made a start."
    set VW_TOut[1] = "You must try harder."
    set VW_TPure[1] = false
    set VW_TFood[2] = 100
    set VW_TUnit[2] = 'n0E3'
    set VW_TItem[2] = 'I172'
    set VW_TIn[2] = "Your first step has succeeded."
    set VW_TOut[2] = "Keep growing."
    set VW_TPure[2] = false
    set VW_TFood[3] = 150
    set VW_TUnit[3] = 'n0E4'
    set VW_TItem[3] = 'I173'
    set VW_TIn[3] = "Mankind is growing."
    set VW_TOut[3] = "Believe in the path you have chosen."
    set VW_TPure[3] = false
    set VW_TFood[4] = 200
    set VW_TUnit[4] = 'n0E5'
    set VW_TItem[4] = 'I174'
    set VW_TIn[4] = "The age of mankind."
    set VW_TOut[4] = "Mankind is fortunate to have you."
    set VW_TPure[4] = true
    set VW_TFood[5] = 250
    set VW_TUnit[5] = 'n0E6'
    set VW_TItem[5] = 'I175'
    set VW_TIn[5] = "The dominion of mankind."
    set VW_TOut[5] = "Young king, you were born to lead mankind - obey your destiny."
    set VW_TPure[5] = true
    set VW_TFood[6] = 300
    set VW_TUnit[6] = 'n0E7'
    set VW_TItem[6] = 'I176'
    set VW_TIn[6] = "BEHOLD THE GLORY OF MANKIND, YOU FALSE GODS!"
    set VW_TOut[6] = "THE GLORY OF MANKIND!"
    set VW_TPure[6] = true
    set VW_NH = 7
    set VW_HId[0] = 'I170'
    set VW_HArm[0] = 0.100
    set VW_HDmg[0] = 0.000
    set VW_HStr[0] = 0.000
    set VW_HAll[0] = 0.000
    set VW_HAArm[0] = 0
    set VW_HADmg[0] = 0
    set VW_HAAs[0] = 0
    set VW_HABld[0] = 2
    set VW_HName[0] = "|cffffcc00Heart of Mankind (I)|r"
    set VW_HId[1] = 'I171'
    set VW_HArm[1] = 0.150
    set VW_HDmg[1] = 0.000
    set VW_HStr[1] = 0.000
    set VW_HAll[1] = 0.000
    set VW_HAArm[1] = 0
    set VW_HADmg[1] = 0
    set VW_HAAs[1] = 0
    set VW_HABld[1] = 1
    set VW_HName[1] = "|cffffcc00Heart of Mankind (II)|r"
    set VW_HId[2] = 'I172'
    set VW_HArm[2] = 0.000
    set VW_HDmg[2] = 0.200
    set VW_HStr[2] = 0.000
    set VW_HAll[2] = 0.000
    set VW_HAArm[2] = 2
    set VW_HADmg[2] = 2
    set VW_HAAs[2] = 0
    set VW_HABld[2] = 0
    set VW_HName[2] = "|cffffcc00Heart of Mankind (III)|r"
    set VW_HId[3] = 'I173'
    set VW_HArm[3] = 0.000
    set VW_HDmg[3] = 0.250
    set VW_HStr[3] = 0.000
    set VW_HAll[3] = 0.000
    set VW_HAArm[3] = 4
    set VW_HADmg[3] = 4
    set VW_HAAs[3] = 0
    set VW_HABld[3] = 0
    set VW_HName[3] = "|cffffcc00Heart of Mankind (IV)|r"
    set VW_HId[4] = 'I174'
    set VW_HArm[4] = 0.000
    set VW_HDmg[4] = 0.000
    set VW_HStr[4] = 0.250
    set VW_HAll[4] = 0.000
    set VW_HAArm[4] = 4
    set VW_HADmg[4] = 4
    set VW_HAAs[4] = 2
    set VW_HABld[4] = 0
    set VW_HName[4] = "|cffffcc00Heart of Mankind (V)|r"
    set VW_HId[5] = 'I175'
    set VW_HArm[5] = 0.000
    set VW_HDmg[5] = 0.000
    set VW_HStr[5] = 0.300
    set VW_HAll[5] = 0.000
    set VW_HAArm[5] = 6
    set VW_HADmg[5] = 6
    set VW_HAAs[5] = 3
    set VW_HABld[5] = 0
    set VW_HName[5] = "|cffffcc00Heart of Mankind (VI)|r"
    set VW_HId[6] = 'I176'
    set VW_HArm[6] = 0.000
    set VW_HDmg[6] = 0.000
    set VW_HStr[6] = 0.000
    set VW_HAll[6] = 0.500
    set VW_HAArm[6] = 10
    set VW_HADmg[6] = 10
    set VW_HAAs[6] = 5
    set VW_HABld[6] = 4
    set VW_HName[6] = "|cffff8000Soul of Mankind|r"
endfunction


function VW_Fix takes unit u, integer ab, integer lv returns nothing
    if lv <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
    else
        if GetUnitAbilityLevel(u, ab) == 0 then
            call UnitAddAbility(u, ab)
            call UnitMakeAbilityPermanent(u, true, ab)
        endif
        if GetUnitAbilityLevel(u, ab) != lv then
            call SetUnitAbilityLevel(u, ab, lv)
        endif
    endif
endfunction

// a bonus of 0..999 carried by three hidden item abilities (ones, tens, hundreds); level k gives (k - 1) x step
function VW_Digits takes unit u, integer a1, integer a2, integer a3, integer v returns nothing
    if v <= 0 then
        call VW_Fix(u, a1, 0)
        call VW_Fix(u, a2, 0)
        call VW_Fix(u, a3, 0)
    else
        call VW_Fix(u, a1, ModuloInteger(v, 10) + 1)
        call VW_Fix(u, a2, ModuloInteger(v / 10, 10) + 1)
        call VW_Fix(u, a3, IMinBJ(v / 100, 9) + 1)
    endif
endfunction

function VW_Back takes group src, group dst returns nothing
    local unit u
    loop
        set u = FirstOfGroup(src)
        exitwhen u == null
        call GroupRemoveUnit(src, u)
        call GroupAddUnit(dst, u)
    endloop
endfunction

function VW_Track takes unit u returns nothing
    if GetUnitTypeId(u) == 'H0VW' then
        if not IsUnitInGroup(u, VW_Heroes) then
            call GroupAddUnit(VW_Heroes, u)
        endif
    endif
endfunction

function VW_OnEnter takes nothing returns nothing
    call VW_Track(GetTriggerUnit())
endfunction

function VW_OnSold takes nothing returns nothing
    call VW_Track(GetSoldUnit())
endfunction

function VW_OnLevel takes nothing returns nothing
    call VW_Track(GetTriggerUnit())
endfunction

function VW_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= VW_NH
        if id == VW_HId[i] then
            if not IsUnitInGroup(u, VW_Bear) then
                call GroupAddUnit(VW_Bear, u)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- tier 200+: pure damage and burning
function VW_BurnAdd takes unit s, unit v, real dps returns nothing
    local integer k = GetHandleId(v)
    if dps > LoadReal(VW_HT, k, 11) then
        call SaveReal(VW_HT, k, 11, dps)
    endif
    call SaveInteger(VW_HT, k, 10, 3)
    call SaveUnitHandle(VW_HT, k, 12, s)
    if not IsUnitInGroup(v, VW_Burn) then
        call GroupAddUnit(VW_Burn, v)
    endif
endfunction

function VW_OnDamage takes nothing returns nothing
    local unit s
    local unit v
    local real d
    if VW_Hard <= 0 then
        return
    endif
    if VW_Busy then
        return
    endif
    set s = GetEventDamageSource()
    if LoadBoolean(VW_HT, GetHandleId(s), 7) then
        set v = GetTriggerUnit()
        set d = GetEventDamage()
        if d > 0.0 and GetWidgetLife(v) > 0.405 then
            set VW_Busy = true
            call BlzSetEventDamage(0.0)
            call UnitDamageTarget(s, v, d, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            call VW_BurnAdd(s, v, d * 0.150)
            set VW_Busy = false
        endif
        set v = null
    endif
    set s = null
endfunction

//---------------------------------------------------------------- the trial
function VW_Clear takes unit e returns nothing
    local integer k = GetHandleId(e)
    if LoadBoolean(VW_HT, k, 7) then
        set VW_Hard = VW_Hard - 1
        call RemoveSavedBoolean(VW_HT, k, 7)
    endif
    call RemoveSavedHandle(VW_HT, k, 5)
    call RemoveSavedInteger(VW_HT, k, 6)
endfunction

function VW_Start takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer t = 0
    local integer i = 0
    local unit e
    loop
        exitwhen i >= VW_NT
        if food >= VW_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), VW_TUnit[t], x, y, a * bj_RADTODEG + 180.0)
    call SaveUnitHandle(VW_HT, GetHandleId(e), 5, h)
    call SaveInteger(VW_HT, GetHandleId(e), 6, t)
    if VW_TPure[t] then
        call SaveBoolean(VW_HT, GetHandleId(e), 7, true)
        set VW_Hard = VW_Hard + 1
    endif
    call TriggerRegisterUnitEvent(VW_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(VW_HT, GetHandleId(h), 0, 1)
    call SaveUnitHandle(VW_HT, GetHandleId(h), 1, e)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", x, y))
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cffffcc00Emperor of Mankind|r comes to test " + GetPlayerName(p) + "'s Varian Wrynn (" + I2S(food) + " food): \"" + VW_TIn[t] + "\"")
    set e = null
endfunction

function VW_OnEmpDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(VW_HT, k, 5)
    local integer t = LoadInteger(VW_HT, k, 6)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call VW_Clear(e)
    if h != null then
        call SaveInteger(VW_HT, GetHandleId(h), 0, 2)
        call RemoveSavedHandle(VW_HT, GetHandleId(h), 1)
    endif
    call CreateItem(VW_TItem[t], x, y)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", x, y))
    call PingMinimap(x, y, 4.0)
    call Msg("|cffffcc00Emperor of Mankind:|r \"" + VW_TOut[t] + "\"  -  he leaves the " + VW_HName[t] + " behind.")
    set e = null
    set h = null
endfunction

// Varian fell during the trial: the Emperor withdraws and comes back when the king rises again
function VW_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(VW_HT, GetHandleId(h), 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", GetUnitX(e), GetUnitY(e)))
            call VW_Clear(e)
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(VW_HT, GetHandleId(h), 1)
    endif
    call SaveInteger(VW_HT, GetHandleId(h), 0, 3)
    call Msg("|cffffcc00Emperor of Mankind|r withdraws - the trial waits for " + GetPlayerName(GetOwningPlayer(h)) + "'s Varian Wrynn to rise again.")
    set e = null
endfunction

//---------------------------------------------------------------- the rewards
// the bearer's own bonus (follows the owner's food); also collects the army bonus of every player
function VW_Bearer takes unit u returns boolean
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real arm = 0.0
    local real dmg = 0.0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    loop
        exitwhen i >= VW_NH
        if UnitHasItemOfTypeBJ(u, VW_HId[i]) then
            set any = true
            set arm = arm + VW_HArm[i] * food
            set dmg = dmg + VW_HDmg[i] * food
            set st = st + VW_HStr[i] * food
            set al = al + VW_HAll[i] * food
            if VW_HAArm[i] > VW_WArm[pid] then
                set VW_WArm[pid] = VW_HAArm[i]
            endif
            if VW_HADmg[i] > VW_WDmg[pid] then
                set VW_WDmg[pid] = VW_HADmg[i]
            endif
            if VW_HAAs[i] > VW_WAs[pid] then
                set VW_WAs[pid] = VW_HAAs[i]
            endif
            if VW_HABld[i] > VW_WBld[pid] then
                set VW_WBld[pid] = VW_HABld[i]
            endif
        endif
        set i = i + 1
    endloop
    call VW_Digits(u, 'A4A1', 'A4A2', 'A4A3', R2I(arm))
    call VW_Digits(u, 'A4B1', 'A4B2', 'A4B3', R2I(dmg))
    call VW_Digits(u, 'A4C1', 'A4C2', 'A4C3', R2I(st))
    call VW_Digits(u, 'A4D1', 'A4D2', 'A4D3', R2I(al))
    return any
endfunction

// the army bonus: every human unit (not heroes) and every human building of that player
function VW_Sweep takes integer pid returns nothing
    local unit u
    local integer arm = VW_WArm[pid]
    local integer dmg = VW_WDmg[pid]
    local integer spd = VW_WAs[pid]
    local integer bld = VW_WBld[pid]
    call GroupEnumUnitsOfPlayer(VW_Enum, Player(pid), null)
    loop
        set u = FirstOfGroup(VW_Enum)
        exitwhen u == null
        call GroupRemoveUnit(VW_Enum, u)
        if IsUnitRace(u, RACE_HUMAN) and GetWidgetLife(u) > 0.405 then
            if IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                call VW_Fix(u, 'A4E4', bld)
            elseif not IsUnitType(u, UNIT_TYPE_HERO) then
                call VW_Fix(u, 'A4E1', arm)
                call VW_Fix(u, 'A4E2', dmg)
                call VW_Fix(u, 'A4E3', spd)
            endif
        endif
    endloop
endfunction

//---------------------------------------------------------------- one second
function VW_Tick takes nothing returns nothing
    local unit u
    local unit h
    local unit s
    local integer i
    local integer k
    local integer n
    local real dps
    // Regal Presence is rebuilt from scratch every tick
    loop
        set u = FirstOfGroup(VW_Aura)
        exitwhen u == null
        call GroupRemoveUnit(VW_Aura, u)
        call UnitRemoveAbility(u, 'A4V1')
        call UnitRemoveAbility(u, 'A4V2')
    endloop
    loop
        set h = FirstOfGroup(VW_Heroes)
        exitwhen h == null
        call GroupRemoveUnit(VW_Heroes, h)
        if GetUnitTypeId(h) != 0 then
            call GroupAddUnit(VW_Keep, h)
            if GetWidgetLife(h) > 0.405 then
                call GroupEnumUnitsInRange(VW_Enum, GetUnitX(h), GetUnitY(h), 1200.0, null)
                loop
                    set u = FirstOfGroup(VW_Enum)
                    exitwhen u == null
                    call GroupRemoveUnit(VW_Enum, u)
                    if u != h and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                        if not IsUnitInGroup(u, VW_Aura) then
                            call GroupAddUnit(VW_Aura, u)
                            call UnitAddAbility(u, 'A4V1')
                            call UnitAddAbility(u, 'A4V2')
                        endif
                    endif
                endloop
                set k = LoadInteger(VW_HT, GetHandleId(h), 0)
                if k == 1 then
                    // the trial is running: a neutral hostile unit walks home when it goes idle, so send it back
                    set s = LoadUnitHandle(VW_HT, GetHandleId(h), 1)
                    if GetWidgetLife(s) > 0.405 and GetUnitCurrentOrder(s) == 0 then
                        call IssueTargetOrder(s, "attack", h)
                    endif
                elseif k != 2 and GetHeroLevel(h) >= 10 then
                    call VW_Start(h)
                endif
            else
                if LoadInteger(VW_HT, GetHandleId(h), 0) == 1 then
                    call VW_Withdraw(h)
                endif
            endif
        endif
    endloop
    call VW_Back(VW_Keep, VW_Heroes)
    // burning (tier 200+)
    loop
        set u = FirstOfGroup(VW_Burn)
        exitwhen u == null
        call GroupRemoveUnit(VW_Burn, u)
        set k = GetHandleId(u)
        set n = LoadInteger(VW_HT, k, 10) - 1
        set dps = LoadReal(VW_HT, k, 11)
        set s = LoadUnitHandle(VW_HT, k, 12)
        if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and s != null and dps > 0.0 then
            set VW_Busy = true
            call UnitDamageTarget(s, u, dps, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            set VW_Busy = false
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", u, "chest"))
        endif
        if n > 0 and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
            call SaveInteger(VW_HT, k, 10, n)
            call GroupAddUnit(VW_Keep, u)
        else
            call RemoveSavedInteger(VW_HT, k, 10)
            call RemoveSavedReal(VW_HT, k, 11)
            call RemoveSavedHandle(VW_HT, k, 12)
        endif
    endloop
    call VW_Back(VW_Keep, VW_Burn)
    // the Hearts: the bearer's own bonus, then the army bonus of every player that changed
    set VW_Phase = VW_Phase + 1
    set i = 0
    loop
        exitwhen i > 11
        set VW_WArm[i] = 0
        set VW_WDmg[i] = 0
        set VW_WAs[i] = 0
        set VW_WBld[i] = 0
        set i = i + 1
    endloop
    loop
        set u = FirstOfGroup(VW_Bear)
        exitwhen u == null
        call GroupRemoveUnit(VW_Bear, u)
        if GetUnitTypeId(u) != 0 then
            if VW_Bearer(u) then
                call GroupAddUnit(VW_Keep, u)
            endif
        endif
    endloop
    call VW_Back(VW_Keep, VW_Bear)
    set i = 0
    loop
        exitwhen i > 11
        set k = VW_WArm[i] + 100 * VW_WDmg[i] + 10000 * VW_WAs[i] + 1000000 * VW_WBld[i]
        if k != VW_PCode[i] then
            set VW_PCode[i] = k
            call VW_Sweep(i)
        else
            if k > 0 and ModuloInteger(VW_Phase, 2) == 0 then
                call VW_Sweep(i)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
    set h = null
    set s = null
endfunction

function VW_Init takes nothing returns nothing
    local trigger t
    set VW_HT = InitHashtable()
    set VW_Heroes = CreateGroup()
    set VW_Aura = CreateGroup()
    set VW_Burn = CreateGroup()
    set VW_Bear = CreateGroup()
    set VW_Keep = CreateGroup()
    set VW_Enum = CreateGroup()
    call VW_Data()
    set VW_TrgDie = CreateTrigger()
    call TriggerAddAction(VW_TrgDie, function VW_OnEmpDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function VW_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function VW_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function VW_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function VW_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function VW_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function VW_Tick)
    set t = null
endfunction


//===========================================================================
//  Hero level 20 (lv_data.py raises the cap). From level 11 every level gives one ATTRIBUTE POINT: the hero gets a
//  hidden spell book (A4S0) with one button for its main attribute (A4S1 str / A4S2 agi / A4S3 int); each click
//  adds +2 to it for good. The button's level is the number of points left. Computer players spend theirs at once.
//  Alexstrasza earns soul points instead (her Soul Codex), so she is left out.
//  Hashtable: hero 0 = highest level already counted, 1 = points spent
//===========================================================================
function LV_Attr takes unit h returns integer
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        return 'A4S1'
    elseif pa == 3 then
        return 'A4S2'
    endif
    return 'A4S3'
endfunction

function LV_Spend takes unit h returns nothing
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        call SetHeroStr(h, GetHeroStr(h, false) + 2, true)
    elseif pa == 3 then
        call SetHeroAgi(h, GetHeroAgi(h, false) + 2, true)
    else
        call SetHeroInt(h, GetHeroInt(h, false) + 2, true)
    endif
endfunction

function LV_Refresh takes unit h returns nothing
    local integer key = GetHandleId(h)
    local integer pts = IMinBJ(GetHeroLevel(h), 20) - 10 - LoadInteger(LV_HT, key, 1)
    local integer ab = LV_Attr(h)
    if pts > 0 and GetPlayerController(GetOwningPlayer(h)) != MAP_CONTROL_USER then
        loop
            exitwhen pts <= 0
            call LV_Spend(h)
            set pts = pts - 1
        endloop
        call SaveInteger(LV_HT, key, 1, IMinBJ(GetHeroLevel(h), 20) - 10)
    endif
    if pts > 0 then
        if GetUnitAbilityLevel(h, 'A4S0') == 0 then
            call UnitAddAbility(h, 'A4S0')
            call UnitMakeAbilityPermanent(h, true, 'A4S0')
        endif
        if GetUnitAbilityLevel(h, ab) == 0 then
            call UnitAddAbility(h, ab)
            call UnitMakeAbilityPermanent(h, true, ab)
        endif
        if GetUnitAbilityLevel(h, ab) != pts then
            call SetUnitAbilityLevel(h, ab, pts)
        endif
    else
        call UnitRemoveAbility(h, ab)
        call UnitRemoveAbility(h, 'A4S0')
    endif
endfunction

function LV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer key = GetHandleId(h)
    local integer lv = GetHeroLevel(h)
    local integer done = LoadInteger(LV_HT, key, 0)
    local integer n
    if GetUnitTypeId(h) != 'H0AL' then
        if done < 10 then
            set done = 10
        endif
        if lv > done then
            // the engine's skill points of these levels are not needed: nothing is left to learn
            set n = IMinBJ(GetHeroSkillPoints(h), lv - done)
            if n > 0 then
                call UnitModifySkillPoints(h, -n)
            endif
            call SaveInteger(LV_HT, key, 0, lv)
        endif
        if lv > 10 then
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_OnSpell takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer a = GetSpellAbilityId()
    if a == 'A4S1' or a == 'A4S2' or a == 'A4S3' then
        if GetUnitAbilityLevel(h, a) > 0 then
            call LV_Spend(h)
            call SaveInteger(LV_HT, GetHandleId(h), 1, LoadInteger(LV_HT, GetHandleId(h), 1) + 1)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Levelup\\LevelupCaster.mdl", h, "origin"))
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    set LV_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function LV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function LV_OnSpell)
    set t = null
endfunction

function VR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger a = CreateTrigger()
    local trigger l = CreateTrigger()
    local integer i = 0
    set VR_HT = InitHashtable()
    call VW_Init()
    call LV_Init()
    set VR_Clock = CreateTimer()
    call TimerStart(VR_Clock, 1000000.0, false, null)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function VR_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(a, function VR_Attacked)
    call TriggerRegisterAnyUnitEventBJ(l, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(l, function VR_Learn)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0VW', 1)
        set i = i + 1
    endloop
    set t = null
    set a = null
    set l = null
endfunction


//===========================================================================
//  Ragnok Bloodreaver: Taste of Death (Forbidden Spell Pack 2.5, rewritten for 1.24)
//===========================================================================
function RG_Taste takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0G2')
    local player p = GetOwningPlayer(c)
    local integer h = GetHandleId(c)
    local group g = CreateGroup()
    local unit u
    local effect e1
    local effect e2
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) - (50.0 + 50.0 * lv)))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 450.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "chest"))
            call UnitDamageTarget(c, u, 25.0 + 75.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if GetWidgetLife(c) > 0.405 and GetWidgetLife(c) < GetUnitState(c, UNIT_STATE_MAX_LIFE) * 0.35 then
        call SaveInteger(H4_HT, h, 0, LoadInteger(H4_HT, h, 0) + 1)
        if GetUnitAbilityLevel(c, 'A0G5') == 0 then
            call UnitAddAbility(c, 'A0G5')
            call UnitAddAbility(c, 'A0G6')
        endif
        set e1 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand left")
        set e2 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand right")
        call TriggerSleepAction(8.0)
        call DestroyEffect(e1)
        call DestroyEffect(e2)
        call SaveInteger(H4_HT, h, 0, LoadInteger(H4_HT, h, 0) - 1)
        if LoadInteger(H4_HT, h, 0) <= 0 then
            call UnitRemoveAbility(c, 'A0G5')
            call UnitRemoveAbility(c, 'A0G6')
        endif
    endif
    set c = null
    set e1 = null
    set e2 = null
endfunction

function H4_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0G2' then
        call RG_Taste()
    endif
endfunction

function H4_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H4_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H4_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0EL', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0RB', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0YS', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Prince Keleseth: Shadow Corruption (Terror Blade, DD Universal Pack) and Blood Feast (Desolate,
//  Forbidden Spell Pack 2.5), rewritten for 1.24
//===========================================================================
function KL_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, 'h0KD', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function KL_Attacked takes nothing returns nothing
    local unit a = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(a, 'A0P3')
    local integer chance = 30
    if lv == 1 then
        set chance = 25
    endif
    if lv > 0 and IsUnitEnemy(v, GetOwningPlayer(a)) and GetWidgetLife(v) > 0.405 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(v, 'B0P1') == 0 and GetRandomInt(1, 100) <= chance then
        call KL_Cast(GetOwningPlayer(a), v, 'A0P5', lv, "cripple")
        call KL_Cast(GetOwningPlayer(a), v, 'A0P6', lv, "faeriefire")
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Curse\\CurseTarget.mdl", v, "overhead"))
        call UnitDamageTarget(a, v, 5.0 + 15.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    endif
    set a = null
    set v = null
endfunction

function KL_Feast takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local integer i = 0
    local real a
    local real x
    local real y
    call SetUnitInvulnerable(c, true)
    loop
        exitwhen i >= 8 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = GetRandomReal(0.0, 6.2832)
        set x = GetUnitX(v) + 110.0 * Cos(a)
        set y = GetUnitY(v) + 110.0 * Sin(a)
        if x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", GetUnitX(c), GetUnitY(c)))
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
        call SetUnitFacing(c, (a + 3.1416) * bj_RADTODEG)
        call SetUnitAnimation(c, "attack")
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        call UnitDamageTarget(c, v, 75.0, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call SetWidgetLife(c, GetWidgetLife(c) + 37.5)
        call TriggerSleepAction(0.12)
        set i = i + 1
    endloop
    call SetUnitInvulnerable(c, false)
    call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
    set c = null
    set v = null
endfunction

function KL_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0P4' then
        call KL_Feast()
    endif
endfunction

function KL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger a = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KL_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(a, function KL_Attacked)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0KL', 1)
        set i = i + 1
    endloop
    set t = null
    set a = null
endfunction


//===========================================================================
//  Hall of Legends II heroes: Xavius, Yrel, Denathrius, Jan-xi (pack spells rewritten for 1.24)
//===========================================================================
function H6_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H6_Dummy takes player p, real x, real y, real face, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, 'h0H0', x, y, face)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function H6_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

function H6_Area takes unit c, real x, real y, real r, real dmg, integer stun returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H6_Ok(u, p) then
            call H6_Spell(c, u, dmg)
            if stun > 0 and GetWidgetLife(u) > 0.405 then
                call IssueTargetOrder(H6_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0N8', 1), "thunderbolt", u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- Xavius
function XV_Blades takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0H1')
    local real tx = GetSpellTargetX()
    local real ty = GetSpellTargetY()
    local real f = Atan2(ty - GetUnitY(c), tx - GetUnitX(c))
    local integer s = -1
    local real x
    local real y
    loop
        exitwhen s > 1
        set x = GetUnitX(c) + 300.0 * Cos(f + s * 1.5708)
        set y = GetUnitY(c) + 300.0 * Sin(f + s * 1.5708)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", x, y))
        call IssuePointOrder(H6_Dummy(GetOwningPlayer(c), x, y, f * bj_RADTODEG, 'A0H5', lv), "carrionswarm", tx + (x - GetUnitX(c)) * 0.5, ty + (y - GetUnitY(c)) * 0.5)
        set s = s + 2
    endloop
    set c = null
endfunction

function XV_Link takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0H2')
    local real dps = 5.0 + 15.0 * lv
    local integer i = 0
    local lightning l = AddLightningEx("DRAL", true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(v), GetUnitY(v), 80.0)
    call IssueTargetOrder(H6_Dummy(GetOwningPlayer(c), GetUnitX(v), GetUnitY(v), 0.0, 'A0H6', 1), "slow", v)
    call UnitAddAbility(c, 'A0H7')
    call UnitAddAbility(c, 'A0H9')
    call SetUnitAbilityLevel(c, 'A0H9', lv)
    loop
        exitwhen i >= 30 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405
        exitwhen (GetUnitX(v) - GetUnitX(c)) * (GetUnitX(v) - GetUnitX(c)) + (GetUnitY(v) - GetUnitY(c)) * (GetUnitY(v) - GetUnitY(c)) > 900.0 * 900.0
        call MoveLightningEx(l, true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(v), GetUnitY(v), 80.0)
        if ModuloInteger(i, 5) == 0 then
            call H6_Spell(c, v, dps)
        endif
        call TriggerSleepAction(0.2)
        set i = i + 1
    endloop
    call DestroyLightning(l)
    call UnitRemoveAbility(c, 'A0H7')
    call UnitRemoveAbility(c, 'A0H9')
    set c = null
    set v = null
    set l = null
endfunction

//---------------------------------------------------------------- Yrel (star knight, Taric-like)
//  H6_HT keys on Yrel: 10 bond partner, 11 bond token, 12 Valor charges, 13 Valor token
//  on a unit: 20 bonds holding it, 21 shield token, 30 Astral Sanctuary effect
function YR_Partner takes unit c returns unit
    local unit p = LoadUnitHandle(H6_HT, GetHandleId(c), 10)
    if p != null and (GetWidgetLife(p) <= 0.405 or IsUnitHidden(p)) then
        set p = null
    endif
    return p
endfunction

function YR_Unlink takes unit c returns nothing
    local unit p = LoadUnitHandle(H6_HT, GetHandleId(c), 10)
    local integer n
    if p != null then
        set n = LoadInteger(H6_HT, GetHandleId(p), 20) - 1
        call SaveInteger(H6_HT, GetHandleId(p), 20, n)
        if n <= 0 then
            call UnitRemoveAbility(p, 'A0J7')
            // another Yrel keeps her own passive armor
            if GetUnitAbilityLevel(p, 'A0J2') > 0 then
                call UnitAddAbility(p, 'A0J7')
                call SetUnitAbilityLevel(p, 'A0J7', GetUnitAbilityLevel(p, 'A0J2'))
            endif
        endif
    endif
    call RemoveSavedHandle(H6_HT, GetHandleId(c), 10)
    set p = null
endfunction

function YR_HealAt takes unit c, real x, real y, real amt, group done returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Starfall\\StarfallTarget.mdl", x, y))
    call GroupEnumUnitsInRange(g, x, y, 600.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if not IsUnitInGroup(u, done) and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call GroupAddUnit(done, u)
            call SetWidgetLife(u, GetWidgetLife(u) + amt)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", u, "origin"))
        elseif not IsUnitInGroup(u, done) and H6_Ok(u, p) then
            call GroupAddUnit(done, u)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", u, "origin"))
            call H6_Spell(c, u, amt * 0.5)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function YR_Star takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit p = YR_Partner(c)
    local real amt = 60.0 + 70.0 * GetUnitAbilityLevel(c, 'A0J1')
    local group done = CreateGroup()
    if 19 >= 0 then
        call SetUnitAnimationByIndex(c, 19)
    endif
    call YR_HealAt(c, GetUnitX(c), GetUnitY(c), amt, done)
    if p != null then
        call YR_HealAt(c, GetUnitX(p), GetUnitY(p), amt, done)
    endif
    call DestroyGroup(done)
    call TriggerSleepAction(0.6)
    call SetUnitAnimation(c, "stand")
    set c = null
    set p = null
    set done = null
endfunction

function YR_Bond takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0J2')
    local integer h = GetHandleId(c)
    local integer tok = LoadInteger(H6_HT, h, 11) + 1
    local integer stok = LoadInteger(H6_HT, GetHandleId(t), 21) + 1
    local lightning l
    local effect e
    local integer i = 0
    local real dx
    local real dy
    call YR_Unlink(c)
    call SaveInteger(H6_HT, h, 11, tok)
    call SaveUnitHandle(H6_HT, h, 10, t)
    call SaveInteger(H6_HT, GetHandleId(t), 20, LoadInteger(H6_HT, GetHandleId(t), 20) + 1)
    if GetUnitAbilityLevel(t, 'A0J7') < lv then
        call UnitAddAbility(t, 'A0J7')
        call SetUnitAbilityLevel(t, 'A0J7', lv)
    endif
    // the holy shield: +armor for 5 seconds (a newer shield on the same unit takes over)
    call SaveInteger(H6_HT, GetHandleId(t), 21, stok)
    call UnitAddAbility(t, 'A0J8')
    call SetUnitAbilityLevel(t, 'A0J8', lv)
    set e = AddSpecialEffectTarget("Abilities\\Spells\\Human\\ManaShield\\ManaShieldCaster.mdl", t, "origin")
    set l = AddLightningEx("HWSB", true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(t), GetUnitY(t), 60.0)
    loop
        exitwhen LoadInteger(H6_HT, h, 11) != tok or GetWidgetLife(c) <= 0.405 or GetWidgetLife(t) <= 0.405
        set dx = GetUnitX(t) - GetUnitX(c)
        set dy = GetUnitY(t) - GetUnitY(c)
        exitwhen dx * dx + dy * dy > 1600.0 * 1600.0
        call MoveLightningEx(l, true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(t), GetUnitY(t), 60.0)
        if i == 25 and e != null then
            call DestroyEffect(e)
            set e = null
            if LoadInteger(H6_HT, GetHandleId(t), 21) == stok then
                call UnitRemoveAbility(t, 'A0J8')
            endif
        endif
        call TriggerSleepAction(0.2)
        set i = i + 1
    endloop
    call DestroyLightning(l)
    if e != null then
        call DestroyEffect(e)
        if LoadInteger(H6_HT, GetHandleId(t), 21) == stok then
            call UnitRemoveAbility(t, 'A0J8')
        endif
    endif
    if LoadInteger(H6_HT, h, 11) == tok then
        call YR_Unlink(c)
    endif
    set c = null
    set t = null
    set l = null
    set e = null
endfunction

function YR_Beam takes unit c, real x0, real y0, real f, integer lv, group done returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    local real dx
    local real dy
    local real along
    local integer k = 1
    loop
        exitwhen k > 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x0 + 105.0 * k * Cos(f), y0 + 105.0 * k * Sin(f)))
        set k = k + 1
    endloop
    call GroupEnumUnitsInRange(g, x0 + 425.0 * Cos(f), y0 + 425.0 * Sin(f), 600.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H6_Ok(u, p) and not IsUnitInGroup(u, done) then
            set dx = GetUnitX(u) - x0
            set dy = GetUnitY(u) - y0
            set along = dx * Cos(f) + dy * Sin(f)
            if along >= -60.0 and along <= 880.0 and RAbsBJ(dy * Cos(f) - dx * Sin(f)) <= 150.0 then
                call GroupAddUnit(done, u)
                call H6_Spell(c, u, 60.0 + 80.0 * lv)
                if GetWidgetLife(u) > 0.405 then
                    call IssueTargetOrder(H6_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0J5', lv), "thunderbolt", u)
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function YR_Lance takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit p = YR_Partner(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0J3')
    local real tx = GetSpellTargetX()
    local real ty = GetSpellTargetY()
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real px = 0.0
    local real py = 0.0
    local group done = CreateGroup()
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", c, "weapon"))
    if p != null then
        set px = GetUnitX(p)
        set py = GetUnitY(p)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", p, "origin"))
    endif
    call TriggerSleepAction(1.0)
    call YR_Beam(c, cx, cy, Atan2(ty - cy, tx - cx), lv, done)
    if p != null and (tx - px) * (tx - px) + (ty - py) * (ty - py) > 100.0 then
        call YR_Beam(c, px, py, Atan2(ty - py, tx - px), lv, done)
    endif
    call DestroyGroup(done)
    set c = null
    set p = null
    set done = null
endfunction

function YR_Shelter takes unit c, real x, real y, group done returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, 700.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if not IsUnitInGroup(u, done) and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and GetUnitAbilityLevel(u, 'Avul') == 0 then
            call GroupAddUnit(done, u)
            call UnitAddAbility(u, 'Avul')
            call SaveEffectHandle(H6_HT, GetHandleId(u), 30, AddSpecialEffectTarget("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function YR_Sanctuary takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit p
    local group done = CreateGroup()
    local unit u
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl", GetUnitX(c), GetUnitY(c)))
    if YR_Partner(c) != null then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl", GetUnitX(YR_Partner(c)), GetUnitY(YR_Partner(c))))
    endif
    call TriggerSleepAction(2.0)
    set p = YR_Partner(c)
    if GetWidgetLife(c) > 0.405 then
        call YR_Shelter(c, GetUnitX(c), GetUnitY(c), done)
    endif
    if p != null then
        call YR_Shelter(c, GetUnitX(p), GetUnitY(p), done)
    endif
    call TriggerSleepAction(4.0)
    loop
        set u = FirstOfGroup(done)
        exitwhen u == null
        call GroupRemoveUnit(done, u)
        call UnitRemoveAbility(u, 'Avul')
        call DestroyEffect(LoadEffectHandle(H6_HT, GetHandleId(u), 30))
        call RemoveSavedHandle(H6_HT, GetHandleId(u), 30)
    endloop
    call DestroyGroup(done)
    set c = null
    set p = null
    set done = null
endfunction

// Valor: every spell of hers charges her next 3 attacks (5 seconds)
function YR_OnCast takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    local integer h = GetHandleId(c)
    local integer tok
    if id == 'A0J1' or id == 'A0J2' or id == 'A0J3' or id == 'A0J4' then
        set tok = LoadInteger(H6_HT, h, 13) + 1
        call SaveInteger(H6_HT, h, 13, tok)
        call SaveInteger(H6_HT, h, 12, 3)
        call UnitAddAbility(c, 'A0J6')
        call TriggerSleepAction(5.0)
        if LoadInteger(H6_HT, h, 13) == tok then
            call SaveInteger(H6_HT, h, 12, 0)
            call UnitRemoveAbility(c, 'A0J6')
        endif
    endif
    set c = null
endfunction

function YR_OnAttack takes nothing returns nothing
    local unit c = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer h = GetHandleId(c)
    local real dmg
    if GetUnitTypeId(c) == 'H0YR' and LoadInteger(H6_HT, h, 12) > 0 then
        call SaveInteger(H6_HT, h, 12, LoadInteger(H6_HT, h, 12) - 1)
        if LoadInteger(H6_HT, h, 12) <= 0 then
            call UnitRemoveAbility(c, 'A0J6')
        endif
        call TriggerSleepAction(0.3)
        if GetWidgetLife(v) > 0.405 and GetWidgetLife(c) > 0.405 and IsUnitEnemy(v, GetOwningPlayer(c)) then
            set dmg = 40.0 + 8.0 * GetHeroLevel(c)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", v, "origin"))
            call H6_Spell(c, v, dmg * 0.5)
            call H6_Area(c, GetUnitX(v), GetUnitY(v), 250.0, dmg * 0.5, 0)
        endif
    endif
    set c = null
    set v = null
endfunction

// her own Bulwark Bond passive armor follows the learned level
function YR_OnLearn takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if GetLearnedSkill() == 'A0J2' then
        call UnitAddAbility(c, 'A0J7')
        call SetUnitAbilityLevel(c, 'A0J7', GetUnitAbilityLevel(c, 'A0J2'))
    endif
    set c = null
endfunction

function YR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function YR_OnCast)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function YR_OnAttack)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function YR_OnLearn)
    set t = null
endfunction

//---------------------------------------------------------------- Denathrius
function DN_Hunter takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N1')
    local integer n = 15
    local real a
    local real d
    call UnitAddAbility(c, 'Apiv')
    loop
        exitwhen n <= 0 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = Atan2(GetUnitY(c) - GetUnitY(v), GetUnitX(c) - GetUnitX(v))
        set d = SquareRoot((GetUnitX(c) - GetUnitX(v)) * (GetUnitX(c) - GetUnitX(v)) + (GetUnitY(c) - GetUnitY(v)) * (GetUnitY(c) - GetUnitY(v))) - 90.0
        if d > 0.0 then
            call SetUnitX(v, GetUnitX(v) + d / n * Cos(a))
            call SetUnitY(v, GetUnitY(v) + d / n * Sin(a))
        endif
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(v), GetUnitY(v)))
        call TriggerSleepAction(0.1)
        set n = n - 1
    endloop
    call UnitRemoveAbility(c, 'Apiv')
    if GetWidgetLife(v) > 0.405 then
        call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", GetUnitX(v), GetUnitY(v)))
        call H6_Area(c, GetUnitX(v), GetUnitY(v), 300.0, 75.0 * lv, 0)
    endif
    set c = null
    set v = null
endfunction

function DN_Pain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N2')
    local real tick = (25.0 + 75.0 * lv) / 10.0
    local integer i = 0
    loop
        exitwhen i >= 10 or GetWidgetLife(v) <= 0.405
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
        call H6_Spell(c, v, tick)
        if GetWidgetLife(v) <= 0.405 then
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", GetUnitX(v), GetUnitY(v)))
            call H6_Area(c, GetUnitX(v), GetUnitY(v), 250.0, 50.0 + 50.0 * lv, 0)
        endif
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
    set v = null
endfunction

function DN_Ravage takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N3')
    local integer h = GetHandleId(c)
    local effect e1 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand left")
    local effect e2 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand right")
    call SaveInteger(H6_HT, h, 0, LoadInteger(H6_HT, h, 0) + 1)
    call UnitAddAbility(c, 'A0N5')
    call UnitAddAbility(c, 'A0N6')
    call UnitAddAbility(c, 'A0N7')
    call SetUnitAbilityLevel(c, 'A0N5', lv)
    call SetUnitAbilityLevel(c, 'A0N6', lv)
    call TriggerSleepAction(12.0)
    call DestroyEffect(e1)
    call DestroyEffect(e2)
    call SaveInteger(H6_HT, h, 0, LoadInteger(H6_HT, h, 0) - 1)
    if LoadInteger(H6_HT, h, 0) <= 0 then
        call UnitRemoveAbility(c, 'A0N5')
        call UnitRemoveAbility(c, 'A0N6')
        call UnitRemoveAbility(c, 'A0N7')
    endif
    set c = null
    set e1 = null
    set e2 = null
endfunction

function DN_Hand takes nothing returns nothing
    local unit c = GetTriggerUnit()
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) * 0.9))
    if 9 >= 0 then
        call SetUnitAnimationByIndex(c, 9)
    endif
    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", c, "origin"))
    call TriggerSleepAction(1.0)
    if GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(c), GetUnitY(c)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(c), GetUnitY(c)))
        call TerrainDeformCrater(GetUnitX(c), GetUnitY(c), 400.0, 60.0, 600, false)
        call H6_Area(c, GetUnitX(c), GetUnitY(c), 400.0, 300.0, 1)
    endif
    set c = null
endfunction

//---------------------------------------------------------------- Jan-xi
//---------------------------------------------------------------- Jan-xi, the Mogu bulwark
//    Q Titan Hide (A0W1)         passive: armor (item-armor ability, level 1-3)
//    W Mogu Retribution (A0W2)   passive: reflects 15 / 25 / 35 % of the damage he takes, plus maximum life
//    E Stone Stance (A0W3)       8 s: more armor (A0WA) and 2 / 3 / 4 % life regeneration per second
//    R Colossus (A0W4)           15 s: huge, +15 armor (A0WB), +800 maximum life (A0WC), a shockwave when it starts
//  nothing here makes him invulnerable
function JX_Now takes nothing returns real
    return TimerGetElapsed(jxClock)
endfunction

function JX_Reg takes unit h returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(h))
    if p > 11 or jxU[p] == h then
        return
    endif
    set jxU[p] = h
    set jxStance[p] = 0.0
    set jxCol[p] = 0.0
    call TriggerRegisterUnitEvent(trgJxDmg, h, EVENT_UNIT_DAMAGED)
endfunction

function JX_RegisterNew takes nothing returns nothing
    call JX_Reg(jxNew)
endfunction

function JX_OnSell takes nothing returns nothing
    if GetUnitTypeId(GetSoldUnit()) == 'H0JX' then
        call JX_Reg(GetSoldUnit())
    endif
endfunction

function JX_OnSkill takes nothing returns nothing
    if GetUnitTypeId(GetLearningUnit()) == 'H0JX' then
        call JX_Reg(GetLearningUnit())
    endif
endfunction

// Mogu Retribution: part of every hit comes back to whoever dealt it
function JX_OnDamage takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local unit s = GetEventDamageSource()
    local integer lv = GetUnitAbilityLevel(h, 'A0W2')
    local real d = GetEventDamage()
    if lv > 0 and not jxBusy and d > 0.0 and s != null and s != h then
        if IsUnitEnemy(s, GetOwningPlayer(h)) and GetWidgetLife(s) > 0.405 then
            set jxBusy = true
            call UnitDamageTarget(h, s, d * (0.05 + 0.1 * I2R(lv)), false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            set jxBusy = false
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl", s, "chest"))
        endif
    endif
    set h = null
    set s = null
endfunction

function JX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    local unit c
    local unit u
    local group g
    local integer lv
    local integer p
    if id == 'A0W3' then
        set c = GetTriggerUnit()
        call JX_Reg(c)
        set p = GetPlayerId(GetOwningPlayer(c))
        set lv = GetUnitAbilityLevel(c, 'A0W3')
        if p <= 11 then
            call UnitAddAbility(c, 'A0WA')
            call SetUnitAbilityLevel(c, 'A0WA', lv)
            set jxStance[p] = JX_Now() + 8.0
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", c, "origin"))
        endif
    elseif id == 'A0W4' then
        set c = GetTriggerUnit()
        call JX_Reg(c)
        set p = GetPlayerId(GetOwningPlayer(c))
        if p <= 11 then
            call UnitAddAbility(c, 'A0WB')
            call UnitAddAbility(c, 'A0WC')
            call SetWidgetLife(c, GetWidgetLife(c) + 800.0)
            call SetUnitScale(c, 1.65, 1.65, 1.65)
            set jxCol[p] = JX_Now() + 15.0
        endif
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(c), GetUnitY(c)))
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 350.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if IsUnitEnemy(u, GetOwningPlayer(c)) and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and GetOwningPlayer(u) != Player(PLAYER_NEUTRAL_PASSIVE) then
                call UnitDamageTarget(c, u, 200.0, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set c = null
    set u = null
endfunction

// every 0.5 s: stance regeneration, effects that have run out
function JX_Tick takes nothing returns nothing
    local integer p = 0
    local unit h
    local real now = JX_Now()
    loop
        exitwhen p > 11
        set h = jxU[p]
        if h != null then
            if jxStance[p] > 0.0 then
                if now >= jxStance[p] then
                    call UnitRemoveAbility(h, 'A0WA')
                    set jxStance[p] = 0.0
                elseif GetWidgetLife(h) > 0.405 then
                    call SetWidgetLife(h, GetWidgetLife(h) + GetUnitState(h, UNIT_STATE_MAX_LIFE) * 0.005 * I2R(GetUnitAbilityLevel(h, 'A0W3') + 1))
                endif
            endif
            if jxCol[p] > 0.0 and now >= jxCol[p] then
                call UnitRemoveAbility(h, 'A0WB')
                call UnitRemoveAbility(h, 'A0WC')
                call SetUnitScale(h, 1.18, 1.18, 1.18)
                set jxCol[p] = 0.0
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

function JX_Init takes nothing returns nothing
    local trigger t
    set jxClock = CreateTimer()
    call TimerStart(jxClock, 3600000.0, false, null)
    set trgJxDmg = CreateTrigger()
    call TriggerAddAction(trgJxDmg, function JX_OnDamage)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function JX_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function JX_OnSkill)
    set t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function JX_OnSell)
    call TimerStart(CreateTimer(), 0.5, true, function JX_Tick)
    set t = null
endfunction

//---------------------------------------------------------------- dispatch
function H6_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0H1' then
        call XV_Blades()
    elseif id == 'A0H2' then
        call XV_Link()
    elseif id == 'A0J1' then
        call YR_Star()
    elseif id == 'A0J2' then
        call YR_Bond()
    elseif id == 'A0J3' then
        call YR_Lance()
    elseif id == 'A0J4' then
        call YR_Sanctuary()
    elseif id == 'A0N1' then
        call DN_Hunter()
    elseif id == 'A0N2' then
        call DN_Pain()
    elseif id == 'A0N3' then
        call DN_Ravage()
    elseif id == 'A0N4' then
        call DN_Hand()
    endif
endfunction

function H6_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H6_HT = InitHashtable()
    call JX_Init()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H6_OnSpell)
    call YR_Init()
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0XV', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0YR', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0DN', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0ZV', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0JX', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Hall of Legends II heroes: Anya, Gathios, Malande
//===========================================================================
function H7_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H7_Ally takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H7_Dummy takes player p, real x, real y, real face, integer abil returns unit
    local unit d = CreateUnit(p, 'h0I0', x, y, face)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

// damage (and an optional stun) to the enemies in a circle; heal > 0 also heals the friendly units there
function H7_Area takes unit c, real x, real y, real r, real dmg, boolean stun, real heal returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if dmg > 0.0 and H7_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if stun and GetWidgetLife(u) > 0.405 then
                call IssueTargetOrder(H7_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0C5'), "thunderbolt", u)
            endif
        elseif heal > 0.0 and H7_Ally(u, p) then
            call SetWidgetLife(u, GetWidgetLife(u) + heal)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIhe\\AIheTarget.mdl", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- Anya
function AY_Multi takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real dmg = 25.0 + 45.0 * GetUnitAbilityLevel(c, 'A0A1')
    local real f = Atan2(GetSpellTargetY() - GetUnitY(c), GetSpellTargetX() - GetUnitX(c))
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    if 17 >= 0 then
        call SetUnitAnimationByIndex(c, 17)
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 800.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or n >= 5
        call GroupRemoveUnit(g, u)
        if H7_Ok(u, p) and IsUnitVisible(u, p) and Cos(Atan2(GetUnitY(u) - GetUnitY(c), GetUnitX(u) - GetUnitX(c)) - f) >= 0.64 then
            call IssueTargetOrder(H7_Dummy(p, GetUnitX(c), GetUnitY(c), f * bj_RADTODEG, 'A0A5'), "shadowstrike", u)
            call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

function AY_Rain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer i = 0
    loop
        exitwhen i >= 8
        call IssuePointOrder(H7_Dummy(p, GetUnitX(c), GetUnitY(c), 0.0, 'A0A6'), "clusterrockets", x, y)
        call TriggerSleepAction(0.5)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\BlackArrow\\BlackArrowMissile.mdl", x + GetRandomReal(-200.0, 200.0), y + GetRandomReal(-200.0, 200.0)))
        call H7_Area(c, x, y, 350.0, 50.0, false, 0.0)
        set i = i + 1
    endloop
    set c = null
endfunction

//---------------------------------------------------------------- Gathios
function GT_Consecrate takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real dps = 5.0 + 10.0 * GetUnitAbilityLevel(c, 'A0C2')
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer i = 0
    local integer k
    local real a
    loop
        exitwhen i >= 16
        set k = 0
        loop
            exitwhen k >= 3
            set a = GetRandomReal(0.0, 6.2832)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x + GetRandomReal(0.0, 280.0) * Cos(a), y + GetRandomReal(0.0, 280.0) * Sin(a)))
            set k = k + 1
        endloop
        call H7_Area(c, x, y, 300.0, dps * 0.5, false, 0.0)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
endfunction

function GT_LeapTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(H7_HT, k, 0)
    local integer n = LoadInteger(H7_HT, k, 1) + 1
    local real sx = LoadReal(H7_HT, k, 2)
    local real sy = LoadReal(H7_HT, k, 3)
    local real tx = LoadReal(H7_HT, k, 4)
    local real ty = LoadReal(H7_HT, k, 5)
    local real f = n / 20.0
    if GetWidgetLife(c) > 0.405 then
        call SetUnitX(c, sx + (tx - sx) * f)
        call SetUnitY(c, sy + (ty - sy) * f)
        call SetUnitFlyHeight(c, 1000.0 * f * (1.0 - f), 0.0)
    endif
    if n >= 20 or GetWidgetLife(c) <= 0.405 then
        call SetUnitFlyHeight(c, 0.0, 0.0)
        call SetUnitPathing(c, true)
        call PauseUnit(c, false)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        if GetWidgetLife(c) > 0.405 then
            if 16 >= 0 then
                call SetUnitAnimationByIndex(c, 16)
            endif
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(c), GetUnitY(c)))
            call TerrainDeformCrater(GetUnitX(c), GetUnitY(c), 300.0, 50.0, 500, false)
            call H7_Area(c, GetUnitX(c), GetUnitY(c), 300.0, 300.0, true, 0.0)
        endif
        call FlushChildHashtable(H7_HT, k)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(H7_HT, k, 1, n)
    endif
    set t = null
    set c = null
endfunction

function GT_Leap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    call SaveUnitHandle(H7_HT, k, 0, c)
    call SaveInteger(H7_HT, k, 1, 0)
    call SaveReal(H7_HT, k, 2, GetUnitX(c))
    call SaveReal(H7_HT, k, 3, GetUnitY(c))
    call SaveReal(H7_HT, k, 4, GetSpellTargetX())
    call SaveReal(H7_HT, k, 5, GetSpellTargetY())
    call UnitAddAbility(c, 'Amrf')
    call UnitRemoveAbility(c, 'Amrf')
    call SetUnitPathing(c, false)
    call PauseUnit(c, true)
    if 17 >= 0 then
        call SetUnitAnimationByIndex(c, 17)
    endif
    call TimerStart(t, 0.03, true, function GT_LeapTick)
    set t = null
    set c = null
endfunction

//---------------------------------------------------------------- Malande
function ML_Wrath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0D1')
    local integer i = 0
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", v, "origin"))
    call UnitDamageTarget(c, v, 10.0 + 50.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    loop
        exitwhen i >= 4 or GetWidgetLife(v) <= 0.405
        call TriggerSleepAction(1.0)
        if GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", v, "overhead"))
            call UnitDamageTarget(c, v, 5.0 + 10.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        set i = i + 1
    endloop
    set c = null
    set v = null
endfunction

function ML_Circle takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if 20 >= 0 then
        call SetUnitAnimationByIndex(c, 20)
    endif
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", c, "origin"))
    call H7_Area(c, GetUnitX(c), GetUnitY(c), 450.0, 0.0, false, 30.0 + 60.0 * GetUnitAbilityLevel(c, 'A0D2'))
    set c = null
endfunction

function ML_Judgement takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer k = 0
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x + 330.0 * Cos(k * 0.7854), y + 330.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.5)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    call H7_Area(c, x, y, 350.0, 350.0, false, 350.0)
    set c = null
endfunction

//---------------------------------------------------------------- dispatch
function H7_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0A1' then
        call AY_Multi()
    elseif id == 'A0A4' then
        call AY_Rain()
    elseif id == 'A0C2' then
        call GT_Consecrate()
    elseif id == 'A0C4' then
        call GT_Leap()
    elseif id == 'A0D1' then
        call ML_Wrath()
    elseif id == 'A0D2' then
        call ML_Circle()
    elseif id == 'A0D4' then
        call ML_Judgement()
    endif
endfunction

function H7_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H7_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H7_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0AY', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0GA', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0MA', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Mor'Ladim, the Immortal Knight
//    Q Soul Rend (A0O1)         enemy unit: heavy damage, heals him 80 / 160 / 240
//    W Iron Plating (A0O2)      passive armor aura (Devotion Aura base)
//    E Bloodbound Aura (A0O3)   life steal aura; below half health he regenerates 2 / 3 / 4 % of his life per second
//    R Undying (A0O4)           reincarnates after death, 180 s cooldown
//    every death:               +2 Strength for good, revival costs half
//===========================================================================
function MO_Now takes nothing returns real
    return TimerGetElapsed(moClock)
endfunction

function MO_Reg takes unit h returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(h))
    if p > 11 or moU[p] == h then
        return
    endif
    set moU[p] = h
    set moRef[p] = 0
endfunction

function MO_RegisterNew takes nothing returns nothing
    call MO_Reg(moNew)
endfunction

function MO_OnSell takes nothing returns nothing
    if GetUnitTypeId(GetSoldUnit()) == 'H0MO' then
        call MO_Reg(GetSoldUnit())
    endif
endfunction

function MO_OnSkill takes nothing returns nothing
    if GetUnitTypeId(GetLearningUnit()) == 'H0MO' then
        call MO_Reg(GetLearningUnit())
    endif
endfunction

function MO_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    if id == 'A0O1' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        if t != null and IsUnitEnemy(t, GetOwningPlayer(c)) then
            call SetWidgetLife(c, GetWidgetLife(c) + 80.0 * I2R(GetUnitAbilityLevel(c, 'A0O1')))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        endif
    endif
    set c = null
    set t = null
endfunction

// every death: +2 Strength
function MO_OnDeath takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local texttag tt
    if GetUnitTypeId(h) == 'H0MO' then
        call SetHeroStr(h, GetHeroStr(h, false) + 2, true)
        set tt = CreateTextTag()
        call SetTextTagText(tt, "+2 STR", 0.025)
        call SetTextTagPos(tt, GetUnitX(h), GetUnitY(h), 40.0)
        call SetTextTagColor(tt, 255, 70, 70, 255)
        call SetTextTagVelocity(tt, 0.0, 0.03)
        call SetTextTagPermanent(tt, false)
        call SetTextTagLifespan(tt, 3.0)
        call SetTextTagFadepoint(tt, 2.0)
        call DisplayTimedTextToPlayer(GetOwningPlayer(h), 0.0, 0.0, 6.0, "|cffff4040The Immortal Knight|r has fallen - and rises stronger: |cffffcc00+2 Strength|r (now " + I2S(GetHeroStr(h, false)) + ")")
        set tt = null
    endif
    set h = null
endfunction

// revival costs half: the engine has taken the full price when the revival starts, half of it is given back
function MO_OnReviveStart takes nothing returns nothing
    local unit h = GetRevivingUnit()
    local integer p
    local integer paid
    if GetUnitTypeId(h) == 'H0MO' then
        set p = GetPlayerId(GetOwningPlayer(h))
        set paid = moGold[p] - GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
        if paid > 0 then
            set moRef[p] = paid / 2
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) + moRef[p])
        else
            set moRef[p] = 0
        endif
    endif
    set h = null
endfunction

function MO_OnReviveCancel takes nothing returns nothing
    local unit h = GetRevivingUnit()
    local integer p
    if GetUnitTypeId(h) == 'H0MO' then
        set p = GetPlayerId(GetOwningPlayer(h))
        if moRef[p] > 0 then
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - moRef[p])
            set moRef[p] = 0
        endif
    endif
    set h = null
endfunction

function MO_OnReviveEnd takes nothing returns nothing
    if GetUnitTypeId(GetRevivingUnit()) == 'H0MO' then
        set moRef[GetPlayerId(GetOwningPlayer(GetRevivingUnit()))] = 0
    endif
endfunction

function MO_GoldTick takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        set moGold[p] = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
        set p = p + 1
    endloop
endfunction

// every 0.5 s: regeneration below half health
function MO_Tick takes nothing returns nothing
    local integer p = 0
    local integer lv
    local unit h
    loop
        exitwhen p > 11
        set h = moU[p]
        if h != null and GetWidgetLife(h) > 0.405 then
            set lv = GetUnitAbilityLevel(h, 'A0O3')
            if lv > 0 and GetWidgetLife(h) < 0.5 * GetUnitState(h, UNIT_STATE_MAX_LIFE) then
                call SetWidgetLife(h, GetWidgetLife(h) + GetUnitState(h, UNIT_STATE_MAX_LIFE) * (0.005 + 0.005 * I2R(lv)))
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

function MO_Init takes nothing returns nothing
    local integer i = 0
    local trigger t
    set moClock = CreateTimer()
    call TimerStart(moClock, 3600000.0, false, null)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function MO_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function MO_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function MO_OnSkill)
    set t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function MO_OnSell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_START)
    call TriggerAddAction(t, function MO_OnReviveStart)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_CANCEL)
    call TriggerAddAction(t, function MO_OnReviveCancel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_FINISH)
    call TriggerAddAction(t, function MO_OnReviveEnd)
    call TimerStart(CreateTimer(), 0.5, true, function MO_Tick)
    call TimerStart(CreateTimer(), 0.2, true, function MO_GoldTick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0MO', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


function TY_Init takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0TY', 1)
        set i = i + 1
    endloop
endfunction


//===========================================================================
//  Winter Mage: Freezing Field
//===========================================================================
function WM_Field takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    local unit pick
    local unit d
    local integer i = 0
    local integer n
    loop
        exitwhen i >= 12 or GetWidgetLife(c) <= 0.405
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 600.0, null)
        set pick = null
        set n = 0
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and IsUnitVisible(u, p) then
                set n = n + 1
                if GetRandomInt(1, n) == 1 then
                    set pick = u
                endif
            endif
        endloop
        if pick != null then
            set d = CreateUnit(p, 'h1W0', GetUnitX(pick), GetUnitY(pick), 0.0)
            call UnitApplyTimedLife(d, 'BTLF', 2.0)
            call UnitAddAbility(d, 'A1W5')
            call IssueTargetOrder(d, "frostnova", pick)
        else
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", GetUnitX(c) + GetRandomReal(-500.0, 500.0), GetUnitY(c) + GetRandomReal(-500.0, 500.0)))
        endif
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set pick = null
    set d = null
endfunction

function WM_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A1W4' then
        call WM_Field()
    endif
endfunction

function WM_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function WM_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0WM', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Alexstrasza: soul summons, Soul Bond, the bound Al'Akir, Anvil of the Void (heroes12.py)
//===========================================================================
function AX_IsSoul takes integer id returns boolean
    return id == 'n3R1' or id == 'n3R2' or id == 'n3R3' or id == 'n3N1' or id == 'n3N2' or id == 'n3N3' or id == 'n3L1' or id == 'n3L2' or id == 'n3L3' or id == 'n3D1' or id == 'n3D2' or id == 'n3D3' or id == 'n3S1' or id == 'n3S2' or id == 'n3S3'
endfunction

function AX_Fx takes integer id returns string
    if id == 'n3R1' or id == 'n3R2' or id == 'n3R3' then
        return "Abilities\\Spells\\Human\\FlameStrike\\FlameStrike1.mdl"
    endif
    if id == 'n3N1' or id == 'n3N2' or id == 'n3N3' then
        return "Objects\\Spawnmodels\\Naga\\NagaDeath\\NagaDeath.mdl"
    endif
    if id == 'n3L1' or id == 'n3L2' or id == 'n3L3' then
        return "Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl"
    endif
    if id == 'n3D1' or id == 'n3D2' or id == 'n3D3' then
        return "Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl"
    endif
    if id == 'n3S1' or id == 'n3S2' or id == 'n3S3' then
        return "Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl"
    endif
    return "Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl"
endfunction

function AX_Wake takes unit s returns nothing
    local integer id = GetUnitTypeId(s)
    if id == 'n3R2' or id == 'n3R3' then
        call IssueImmediateOrder(s, "bloodluston")
    endif
    if id == 'n3N1' or id == 'n3N2' or id == 'n3N3' then
        call IssueImmediateOrder(s, "slowon")
    endif
    if id == 'n3L1' or id == 'n3L2' or id == 'n3L3' then
        call IssueImmediateOrder(s, "healon")
    endif
    if id == 'n3D1' or id == 'n3D2' or id == 'n3D3' then
        call IssueImmediateOrder(s, "raisedeadon")
    endif
    if id == 'n3D2' or id == 'n3D3' then
        call IssueImmediateOrder(s, "curseon")
    endif
    if id == 'n3A2' or id == 'n3A3' then
        call IssueImmediateOrder(s, "innerfireon")
    endif
    if (id == 'n3V1' or id == 'n3V2' or id == 'n3V3') then
        call IssueImmediateOrder(s, "faeriefireon")
    endif
endfunction

// at most 3 timed souls per player: the oldest is released when another one comes
function AX_Bind takes unit s returns nothing
    local integer b = GetPlayerId(GetOwningPlayer(s)) * 4
    local integer i = 0
    local integer n = 0
    local unit o
    loop
        exitwhen i > 3
        set o = AX_Soul[b + i]
        set AX_Soul[b + i] = null
        if o != null and GetWidgetLife(o) > 0.405 then
            set AX_Soul[b + n] = o
            set n = n + 1
        endif
        set i = i + 1
    endloop
    if n >= 3 then
        set o = AX_Soul[b]
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DispelMagic\\DispelMagicTarget.mdl", GetUnitX(o), GetUnitY(o)))
        call KillUnit(o)
        set i = 0
        loop
            exitwhen i >= n - 1
            set AX_Soul[b + i] = AX_Soul[b + i + 1]
            set i = i + 1
        endloop
        set n = n - 1
        set AX_Soul[b + n] = null
    endif
    set AX_Soul[b + n] = s
    set o = null
endfunction

function AX_OnSummon takes nothing returns nothing
    local unit s = GetSummonedUnit()
    local integer id = GetUnitTypeId(s)
    if AX_IsSoul(id) then
        call DestroyEffect(AddSpecialEffect(AX_Fx(id), GetUnitX(s), GetUnitY(s)))
        call AX_Bind(s)
        call AX_Wake(s)
    elseif (id == 'n3V1' or id == 'n3V2' or id == 'n3V3') then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(s), GetUnitY(s)))
        call AX_Wake(s)
    endif
    set s = null
endfunction

function AX_LightType takes integer lv returns integer
    if lv >= 3 then
        return 'n3A3'
    elseif lv == 2 then
        return 'n3A2'
    endif
    return 'n3A1'
endfunction

// (re)creates the bound Al'Akir of a hero at the rank of her Soul of Light (kept in AX_HT, key 3)
function AX_LightMake takes unit h returns nothing
    local integer hid = GetHandleId(h)
    local unit old = LoadUnitHandle(AX_HT, hid, 0)
    local integer lv = LoadInteger(AX_HT, hid, 3)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) - 150.0 * Cos(a)
    local real y = GetUnitY(h) - 150.0 * Sin(a)
    local real f = 1.0
    local unit c
    if lv <= 0 or GetWidgetLife(h) <= 0.405 then
        set old = null
        return
    endif
    if old != null then
        call RemoveSavedHandle(AX_HT, GetHandleId(old), 1)
        if GetWidgetLife(old) > 0.405 then
            set x = GetUnitX(old)
            set y = GetUnitY(old)
            set f = GetWidgetLife(old) / GetUnitState(old, UNIT_STATE_MAX_LIFE)
            call RemoveUnit(old)
        endif
    endif
    set c = CreateUnit(GetOwningPlayer(h), AX_LightType(lv), x, y, GetUnitFacing(h))
    call SetWidgetLife(c, RMaxBJ(1.0, f * GetUnitState(c, UNIT_STATE_MAX_LIFE)))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x, y))
    call SaveUnitHandle(AX_HT, hid, 0, c)
    call SaveUnitHandle(AX_HT, GetHandleId(c), 1, h)
    call AX_Wake(c)
    set old = null
    set c = null
endfunction

// ---- the Soul Codex (1.24 shows at most 5 hero abilities): k = 1 fire, 2 water, 3 life, 4 death, 5 shadow,
//      6 light, 7 void; one soul point per hero level
function AX_SoulAbil takes integer k returns integer
    if k == 1 then
        return 'A3X1'
    endif
    if k == 2 then
        return 'A3X2'
    endif
    if k == 3 then
        return 'A3X3'
    endif
    if k == 4 then
        return 'A3X4'
    endif
    if k == 5 then
        return 'A3X5'
    endif
    if k == 7 then
        return 'A3X7'
    endif
    return 0
endfunction

function AX_CodexAbil takes integer k returns integer
    return 'A3C0' + k
endfunction

function AX_Name takes integer k returns string
    if k == 1 then
        return "Soul of Fire"
    endif
    if k == 2 then
        return "Soul of Water"
    endif
    if k == 3 then
        return "Soul of Life"
    endif
    if k == 4 then
        return "Soul of Death"
    endif
    if k == 5 then
        return "Soul of Shadow"
    endif
    if k == 6 then
        return "Soul of Light"
    endif
    if k == 7 then
        return "Soul of the Void"
    endif
    return "The soul"
endfunction

function AX_MaxRank takes integer k returns integer
    return 3
endfunction

function AX_NeedLevel takes integer k, integer r returns integer
    if k == 7 then
        return 4 + 2 * r
    endif
    return 2 * r - 1
endfunction

function AX_Rank takes unit h, integer k returns integer
    if k == 6 then
        return LoadInteger(AX_HT, GetHandleId(h), 3)
    endif
    return GetUnitAbilityLevel(h, AX_SoulAbil(k))
endfunction

function AX_Points takes unit h returns integer
    local integer k = 1
    local integer s = 0
    loop
        exitwhen k > 7
        set s = s + AX_Rank(h, k)
        set k = k + 1
    endloop
    if GetHeroLevel(h) >= 20 then
        return GetHeroLevel(h) + 2 - s
    endif
    return GetHeroLevel(h) - s
endfunction

// the engine's own skill points stay at 0 (its learn button would cover the codex); the codex level shows the points
function AX_Refresh takes unit h returns nothing
    local integer n = GetHeroSkillPoints(h)
    if n > 0 then
        call UnitModifySkillPoints(h, -n)
    endif
    set n = AX_Points(h)
    if n < 0 then
        set n = 0
    elseif n > 22 then
        set n = 22
    endif
    if GetUnitAbilityLevel(h, 'A3C0') != n + 1 then
        call SetUnitAbilityLevel(h, 'A3C0', n + 1)
    endif
endfunction

function AX_Learn takes unit h, integer k returns nothing
    local player p = GetOwningPlayer(h)
    local integer r = AX_Rank(h, k)
    local integer need = AX_NeedLevel(k, r + 1)
    if r >= AX_MaxRank(k) then
        call DisplayTextToPlayer(p, 0, 0, AX_Name(k) + " is already fully awakened.")
    elseif AX_Points(h) <= 0 then
        call DisplayTextToPlayer(p, 0, 0, "No soul points left - Alexstrasza earns one with every level.")
    elseif GetHeroLevel(h) < need then
        call DisplayTextToPlayer(p, 0, 0, AX_Name(k) + " rank " + I2S(r + 1) + " needs hero level " + I2S(need) + ".")
    else
        set r = r + 1
        if k == 6 then
            call SaveInteger(AX_HT, GetHandleId(h), 3, r)
            call AX_LightMake(h)
        elseif r == 1 then
            call UnitAddAbility(h, AX_SoulAbil(k))
            call UnitMakeAbilityPermanent(h, true, AX_SoulAbil(k))
        else
            call SetUnitAbilityLevel(h, AX_SoulAbil(k), r)
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), r + 1)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Levelup\\LevelupCaster.mdl", h, "origin"))
        call AX_Refresh(h)
    endif
    set p = null
endfunction

// Tome of Retraining: every soul point comes back
function AX_Reset takes unit h returns nothing
    local integer k = 1
    local unit c = LoadUnitHandle(AX_HT, GetHandleId(h), 0)
    loop
        exitwhen k > 7
        if k != 6 then
            call UnitRemoveAbility(h, AX_SoulAbil(k))
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), 1)
        set k = k + 1
    endloop
    call SaveInteger(AX_HT, GetHandleId(h), 3, 0)
    if c != null and GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", GetUnitX(c), GetUnitY(c)))
        call KillUnit(c)
    endif
    call AX_Refresh(h)
    set c = null
endfunction

function AX_Hint takes unit h returns nothing
    local integer n = AX_Points(h)
    if n > 0 then
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffffcc00Alexstrasza|r has " + I2S(n) + " soul point(s): open the |cffffcc00Soul Codex|r (O) to awaken a soul.")
    endif
endfunction

function AX_Register takes unit h returns nothing
    if not IsUnitInGroup(h, AX_Heroes) then
        call GroupAddUnit(AX_Heroes, h)
    endif
    call AX_Refresh(h)
endfunction

function AX_OnEnter takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0AL' and not IsUnitInGroup(h, AX_Heroes) then
        call AX_Register(h)
        call AX_Hint(h)
    endif
    set h = null
endfunction

function AX_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0AL' then
        call AX_Register(h)
        call AX_Hint(h)
    endif
    set h = null
endfunction

function AX_TickOne takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(AX_Heroes, h)
    else
        call AX_Refresh(h)
    endif
    set h = null
endfunction

function AX_Tick takes nothing returns nothing
    call ForGroup(AX_Heroes, function AX_TickOne)
endfunction

function AX_OnItem takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetItemTypeId(GetManipulatedItem()) == 'tret' and GetUnitTypeId(h) == 'H0AL' then
        call AX_Reset(h)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "Alexstrasza's souls return to the codex - every soul point is free again.")
    endif
    set h = null
endfunction

function AX_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetUnitTypeId(u)
    local unit h = null
    local unit c = null
    if id == 'n3A1' or id == 'n3A2' or id == 'n3A3' then
        set h = LoadUnitHandle(AX_HT, GetHandleId(u), 1)
        if h != null then
            call TriggerSleepAction(30.0)
            if LoadUnitHandle(AX_HT, GetHandleId(h), 0) == u and GetWidgetLife(h) > 0.405 then
                call AX_LightMake(h)
            endif
        endif
    elseif id == 'H0AL' then
        set c = LoadUnitHandle(AX_HT, GetHandleId(u), 0)
        if c != null and GetWidgetLife(c) > 0.405 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", GetUnitX(c), GetUnitY(c)))
            call KillUnit(c)
        endif
    elseif id == 'n3L1' or id == 'n3L2' or id == 'n3L3' then
        // the naaru model has no death animation: it fades in a burst of light
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", GetUnitX(u), GetUnitY(u)))
        call ShowUnit(u, false)
    endif
    set u = null
    set h = null
    set c = null
endfunction

function AX_OnRevive takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0AL' then
        call AX_LightMake(h)
    endif
    set h = null
endfunction

function AX_PullOne takes nothing returns nothing
    local unit u = GetEnumUnit()
    local real dx = GetUnitX(AX_PullC) - GetUnitX(u)
    local real dy = GetUnitY(AX_PullC) - GetUnitY(u)
    local real d = SquareRoot(dx * dx + dy * dy)
    local real m
    if d > 160.0 and GetWidgetLife(u) > 0.405 then
        set m = RMinBJ(45.0, d - 160.0) / d
        call SetUnitX(u, GetUnitX(u) + dx * m)
        call SetUnitY(u, GetUnitY(u) + dy * m)
    endif
    set u = null
endfunction

function AX_PullTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    local integer n = LoadInteger(AX_HT, id, 2) - 1
    local group g = LoadGroupHandle(AX_HT, id, 1)
    set AX_PullC = LoadUnitHandle(AX_HT, id, 0)
    if GetWidgetLife(AX_PullC) > 0.405 then
        call ForGroup(g, function AX_PullOne)
    endif
    if n <= 0 or GetWidgetLife(AX_PullC) <= 0.405 then
        call DestroyGroup(g)
        call FlushChildHashtable(AX_HT, id)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(AX_HT, id, 2, n)
    endif
    set AX_PullC = null
    set t = null
    set g = null
endfunction

// Anvil of the Void: the stomp stuns, the void drags the enemies around Araz into it
function AX_Anvil takes unit c returns nothing
    local group g = CreateGroup()
    local group keep = CreateGroup()
    local player p = GetOwningPlayer(c)
    local timer t = CreateTimer()
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 450.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call GroupAddUnit(keep, u)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    call SaveUnitHandle(AX_HT, GetHandleId(t), 0, c)
    call SaveGroupHandle(AX_HT, GetHandleId(t), 1, keep)
    call SaveInteger(AX_HT, GetHandleId(t), 2, 8)
    call TimerStart(t, 0.03, true, function AX_PullTick)
    set g = null
    set keep = null
    set t = null
    set p = null
endfunction

function AX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A3V3' then
        call AX_Anvil(GetTriggerUnit())
    elseif id > 'A3C0' and id <= 'A3C0' + 7 then
        call AX_Learn(GetTriggerUnit(), id - 'A3C0')
    endif
endfunction

function AX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set AX_HT = InitHashtable()
    set AX_Heroes = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SUMMON)
    call TriggerAddAction(t, function AX_OnSummon)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function AX_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_USE_ITEM)
    call TriggerAddAction(t, function AX_OnItem)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function AX_OnEnter)
    call TimerStart(CreateTimer(), 1.0, true, function AX_Tick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function AX_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_FINISH)
    call TriggerAddAction(t, function AX_OnRevive)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function AX_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0AL', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


function ZV_Sentence takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local group g = CreateGroup()
    local unit u
    local integer k = 0
    local integer lv = GetUnitAbilityLevel(c, 'A1Z3')
    local real dmg = 40.0 + 60.0 * lv
    local real cut = 0.05 + 0.05 * lv
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", x + 280.0 * Cos(k * 0.7854), y + 280.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.0)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
    call GroupEnumUnitsInRange(g, x, y, 300.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) < cut * GetUnitState(u, UNIT_STATE_MAX_LIFE) then
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "origin"))
                call UnitDamageTarget(c, u, GetWidgetLife(u) + 10.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//===========================================================================
//  Zovaal: the shadow at level 10, the Seal of the Jailer and the unsealing (zovaal.py)
//===========================================================================
function ZV_Spawn takes unit h returns nothing
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local unit c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'H0ZV', GetUnitX(h) + 350.0 * Cos(a), GetUnitY(h) + 350.0 * Sin(a), GetUnitFacing(h) + 180.0)
    local integer k = 0
    local integer n
    local item it
    local item ni
    call SetHeroLevel(c, GetHeroLevel(h), false)
    call SetHeroStr(c, 3 * GetHeroStr(h, true) + GetHeroStr(h, false), true)
    call SetHeroAgi(c, 3 * GetHeroAgi(h, true) + GetHeroAgi(h, false), true)
    call SetHeroInt(c, 3 * GetHeroInt(h, true) + GetHeroInt(h, false), true)
    set n = GetUnitAbilityLevel(h, 'A0Q1')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q1')
        set n = n - 1
    endloop
    set n = GetUnitAbilityLevel(h, 'A0Q2')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q2')
        set n = n - 1
    endloop
    set n = GetUnitAbilityLevel(h, 'A0Q3')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q3')
        set n = n - 1
    endloop
    set n = GetUnitAbilityLevel(h, 'A0Q4')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q4')
        set n = n - 1
    endloop
    loop
        exitwhen k > 5
        set it = UnitItemInSlot(h, k)
        if it != null then
            set ni = CreateItem(GetItemTypeId(it), GetUnitX(c), GetUnitY(c))
            call SetItemCharges(ni, GetItemCharges(it))
            call SetItemDropOnDeath(ni, false)
            call SetItemDroppable(ni, false)
            call UnitAddItem(c, ni)
        endif
        set k = k + 1
    endloop
    call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
    call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MAX_MANA))
    call SetUnitVertexColor(c, 90, 60, 150, 200)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(c), GetUnitY(c)))
    call TriggerRegisterUnitEvent(trgZvShadow, c, EVENT_UNIT_DEATH)
    call IssueTargetOrder(c, "attack", h)
    call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
    call Msg("|cff9370dbThe Shadow of Zovaal|r tears itself free from " + GetPlayerName(GetOwningPlayer(h)) + "'s Jailer - four times his might! Destroy it to claim the Seal of the Jailer.")
    set c = null
    set it = null
    set ni = null
endfunction

function ZV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0ZV' and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not LoadBoolean(ZV_HT, GetHandleId(h), 0) then
        call SaveBoolean(ZV_HT, GetHandleId(h), 0, true)
        call ZV_Spawn(h)
    endif
    set h = null
endfunction

function ZV_OnShadowDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer k = 0
    loop
        exitwhen k > 5
        if UnitItemInSlot(c, k) != null then
            call RemoveItem(UnitItemInSlot(c, k))
        endif
        set k = k + 1
    endloop
    call CreateItem('I0ZS', GetUnitX(c), GetUnitY(c))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", GetUnitX(c), GetUnitY(c)))
    call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
    call Msg("The Shadow of Zovaal is destroyed - the |cff9370dbSeal of the Jailer|r lies on the ground.")
    call ShowUnit(c, false)
    set c = null
endfunction

function ZV_Line takes string s, unit u, real z, integer row returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.024)
    call SetTextTagPos(t, GetUnitX(u) - 160.0, GetUnitY(u), z + 30.0 * row)
    call SetTextTagColor(t, 200, 160, 255, 255)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 8.0)
    call SetTextTagFadepoint(t, 6.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

function ZV_Unseal takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer s0 = GetHeroStr(h, false)
    local integer a0 = GetHeroAgi(h, false)
    local integer i0 = GetHeroInt(h, false)
    local real hp0 = GetUnitState(h, UNIT_STATE_MAX_LIFE)
    local real mp0 = GetUnitState(h, UNIT_STATE_MAX_MANA)
    local integer k = 0
    local effect e = AddSpecialEffectTarget("Abilities\\Spells\\Other\\Doom\\DoomTarget.mdl", h, "overhead")
    local unit n
    call SetUnitInvulnerable(h, true)
    call PauseUnit(h, true)
    call SetUnitAnimation(h, "spell")
    call Msg(GetPlayerName(p) + "'s Zovaal breaks the |cff9370dbSeal of the Jailer|r...")
    loop
        exitwhen k >= 5
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", GetUnitX(h) + GetRandomReal(-150.0, 150.0), GetUnitY(h) + GetRandomReal(-150.0, 150.0)))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", h, "chest"))
        call TriggerSleepAction(0.6)
        set k = k + 1
    endloop
    call DestroyEffect(e)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(h), GetUnitY(h)))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", GetUnitX(h), GetUnitY(h)))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(h), GetUnitY(h)))
    call TerrainDeformCrater(GetUnitX(h), GetUnitY(h), 350.0, 60.0, 600, false)
    call PauseUnit(h, false)
    call SetUnitInvulnerable(h, false)
    set n = ReplaceUnitBJ(h, 'H0ZU', bj_UNIT_STATE_METHOD_MAXIMUM)
    // strength and intelligence trade places: the unbound caster's intelligence is his highest attribute
    call SetHeroStr(n, R2I(3.5 * i0 + 0.5), true)
    call SetHeroAgi(n, R2I(3.5 * a0 + 0.5), true)
    call SetHeroInt(n, R2I(3.5 * s0 + 0.5), true)
    call SetUnitState(n, UNIT_STATE_LIFE, GetUnitState(n, UNIT_STATE_MAX_LIFE))
    call SetUnitState(n, UNIT_STATE_MANA, GetUnitState(n, UNIT_STATE_MAX_MANA))
    call SetPlayerTechMaxAllowed(p, 'H0ZV', 0)
    call SetUnitInvulnerable(n, true)
    if 24 >= 0 then
        call SetUnitAnimationByIndex(n, 24)
    endif
    call ZV_Line("Mana  " + I2S(R2I(mp0)) + "  ->  " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_MANA))), n, 260.0, 0)
    call ZV_Line("Hit points  " + I2S(R2I(hp0)) + "  ->  " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_LIFE))), n, 260.0, 1)
    call ZV_Line("Intelligence  " + I2S(i0) + "  ->  " + I2S(GetHeroInt(n, false)), n, 260.0, 2)
    call ZV_Line("Agility  " + I2S(a0) + "  ->  " + I2S(GetHeroAgi(n, false)), n, 260.0, 3)
    call ZV_Line("Strength  " + I2S(s0) + "  ->  " + I2S(GetHeroStr(n, false)), n, 260.0, 4)
    call Msg("|cff9370dbZOVAAL IS UNBOUND!|r  Strength " + I2S(s0) + " -> " + I2S(GetHeroStr(n, false)) + ", agility " + I2S(a0) + " -> " + I2S(GetHeroAgi(n, false)) + ", intelligence " + I2S(i0) + " -> " + I2S(GetHeroInt(n, false)) + ", hit points " + I2S(R2I(hp0)) + " -> " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_LIFE))) + ", mana " + I2S(R2I(mp0)) + " -> " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_MANA))) + ". Learn his new death skills.")
    call SelectUnitForPlayerSingle(n, p)
    call TriggerSleepAction(2.0)
    call SetUnitInvulnerable(n, false)
    set n = null
    set e = null
endfunction

function ZV_OnUse takes nothing returns nothing
    if GetSpellAbilityId() == 'A00B' then
        if GetUnitTypeId(GetTriggerUnit()) == 'H0ZV' then
            call ZV_Unseal(GetTriggerUnit())
        endif
    elseif GetSpellAbilityId() == 'A1Z3' then
        call ZV_Sentence()
    endif
endfunction

function ZV_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == 'I0ZS' then
        if GetUnitTypeId(u) != 'H0ZV' then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only the sealed Zovaal can carry the Seal of the Jailer.")
        elseif GetPlayerController(GetOwningPlayer(u)) == MAP_CONTROL_COMPUTER then
            call UnitUseItem(u, it)
        endif
    endif
    set u = null
    set it = null
endfunction

function ZV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set ZV_HT = InitHashtable()
    set trgZvShadow = CreateTrigger()
    call TriggerAddAction(trgZvShadow, function ZV_OnShadowDeath)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function ZV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function ZV_OnUse)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function ZV_OnPick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0ZU', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Xal'atath: Voidflame stance (voidflame.py)
//===========================================================================
function VF_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function VF_Area takes unit c, real x, real y, real r, real dmg returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if VF_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// voidflame burn: one burn per target; a new one refreshes the time and keeps the higher damage
function VF_Burn takes unit a, unit v, real dps, integer ticks returns nothing
    local integer h = GetHandleId(v)
    local boolean running = LoadInteger(VF_HT, h, 0) > 0
    call SaveInteger(VF_HT, h, 0, IMaxBJ(ticks, LoadInteger(VF_HT, h, 0)))
    if not running or dps > LoadReal(VF_HT, h, 1) then
        call SaveReal(VF_HT, h, 1, RMaxBJ(dps, LoadReal(VF_HT, h, 1)))
    endif
    if running then
        return
    endif
    loop
        exitwhen LoadInteger(VF_HT, h, 0) <= 0 or GetWidgetLife(v) <= 0.405
        call TriggerSleepAction(1.0)
        if GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", v, "chest"))
            call UnitDamageTarget(a, v, LoadReal(VF_HT, h, 1), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        call SaveInteger(VF_HT, h, 0, LoadInteger(VF_HT, h, 0) - 1)
    endloop
    call FlushChildHashtable(VF_HT, h)
endfunction

function VF_Lance takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A2V1')
    local real d = SquareRoot((GetUnitX(v) - GetUnitX(c)) * (GetUnitX(v) - GetUnitX(c)) + (GetUnitY(v) - GetUnitY(c)) * (GetUnitY(v) - GetUnitY(c)))
    call TriggerSleepAction(RMinBJ(0.8, d / 900.0))
    if GetWidgetLife(v) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", v, "chest"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Feedback\\SpellBreakerAttack.mdl", v, "origin"))
        call UnitDamageTarget(c, v, 10.0 + 60.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        call VF_Burn(c, v, 5.0 + 10.0 * lv, 4)
    endif
    set c = null
    set v = null
endfunction

function VF_Eruption takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real dmg = 15.0 + 30.0 * GetUnitAbilityLevel(c, 'A2V2')
    local integer i = 0
    local integer k
    loop
        exitwhen i >= 3
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", x, y))
        set k = 0
        loop
            exitwhen k >= 6
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", x + (120.0 + 60.0 * i) * Cos(k * 1.0472 + i * 0.5), y + (120.0 + 60.0 * i) * Sin(k * 1.0472 + i * 0.5)))
            set k = k + 1
        endloop
        call VF_Area(c, x, y, 275.0, dmg)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
endfunction

function VF_Cataclysm takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer i = 0
    local integer k
    local real a
    local real r
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
    loop
        exitwhen i >= 10
        set k = 0
        loop
            exitwhen k >= 4
            set a = GetRandomReal(0.0, 6.2832)
            set r = GetRandomReal(40.0, 330.0)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", x + r * Cos(a), y + r * Sin(a)))
            set k = k + 1
        endloop
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", x + 200.0 * Cos(a), y + 200.0 * Sin(a)))
        call VF_Area(c, x, y, 350.0, 25.0)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", x + 250.0 * Cos(k * 0.7854), y + 250.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", x, y))
    call TerrainDeformCrater(x, y, 350.0, 50.0, 500, false)
    call VF_Area(c, x, y, 350.0, 250.0)
    set c = null
endfunction

function VF_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A2V1' then
        call VF_Lance()
    elseif id == 'A2V2' then
        call VF_Eruption()
    elseif id == 'A2V4' then
        call VF_Cataclysm()
    endif
endfunction

function VF_OnAttack takes nothing returns nothing
    local unit a = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(a, 'A2V3')
    local real dps = 0.0
    if UnitHasItemOfTypeBJ(a, 'I0VF') then
        set dps = 12.0
    endif
    if lv > 0 and GetUnitTypeId(a) == 'H0XB' then
        set dps = RMaxBJ(dps, 2.0 + 6.0 * lv)
    endif
    if dps > 0.0 and VF_Ok(v, GetOwningPlayer(a)) then
        call VF_Burn(a, v, dps, 3)
    endif
    set a = null
    set v = null
endfunction

function VF_Siege_Type takes integer k returns integer
    if k == 0 then
        return 'nvdw'
    elseif k == 1 then
        return 'nvdw'
    elseif k == 2 then
        return 'nvdw'
    elseif k == 3 then
        return 'nvdw'
    elseif k == 4 then
        return 'nvdw'
    elseif k == 5 then
        return 'nvdw'
    elseif k == 6 then
        return 'nvdg'
    elseif k == 7 then
        return 'nvdg'
    elseif k == 8 then
        return 'nvdg'
    elseif k == 9 then
        return 'nvde'
    endif
    return 'nvdw'
endfunction

// the stance switch is refused until she has carried the Voidflame Ember
function VF_OnOrder takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetIssuedOrderId() == OrderId("robogoblin") and GetUnitTypeId(u) == 'H0XA' and not LoadBoolean(VF_HD, GetHandleId(u), 2) then
        call PauseUnit(u, true)
        call IssueImmediateOrder(u, "stop")
        call PauseUnit(u, false)
        call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffff6060Voidflame Ascension is locked: at level 10 the Void comes for her - defeat its ten creatures and take the Voidflame Ember.|r")
    endif
    set u = null
endfunction

// level 10: ten void creatures appear around her at once
function VF_Siege takes unit h returns nothing
    local integer k = 0
    local real a
    local real x
    local real y
    local unit c
    loop
        exitwhen k >= 10
        set a = k * 6.2832 / 10
        set x = GetUnitX(h) + 500.0 * Cos(a)
        set y = GetUnitY(h) + 500.0 * Sin(a)
        set c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), VF_Siege_Type(k), x, y, a * bj_RADTODEG + 180.0)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
        call SaveUnitHandle(VF_HD, GetHandleId(c), 0, h)
        call TriggerRegisterUnitEvent(trgVfVoid, c, EVENT_UNIT_DEATH)
        call IssueTargetOrder(c, "attack", h)
        set k = k + 1
    endloop
    call SaveInteger(VF_HD, GetHandleId(h), 1, 10)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffcc66ffThe Void comes for " + GetPlayerName(GetOwningPlayer(h)) + "'s Xal'atath!|r Defeat its ten creatures to claim the Voidflame Ember.")
    set c = null
endfunction

function VF_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer id = GetUnitTypeId(h)
    if (id == 'H0XA' or id == 'H0XB') and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not LoadBoolean(VF_HD, GetHandleId(h), 3) then
        call SaveBoolean(VF_HD, GetHandleId(h), 3, true)
        call VF_Siege(h)
    endif
    set h = null
endfunction

function VF_OnVoidDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit h = LoadUnitHandle(VF_HD, GetHandleId(c), 0)
    local integer n = LoadInteger(VF_HD, GetHandleId(h), 1) - 1
    call FlushChildHashtable(VF_HD, GetHandleId(c))
    call SaveInteger(VF_HD, GetHandleId(h), 1, n)
    if n == 0 then
        call CreateItem('I0VF', GetUnitX(c), GetUnitY(c))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(c), GetUnitY(c)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", GetUnitX(c), GetUnitY(c)))
        call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
        call Msg("The last void creature falls - the |cffcc66ffVoidflame Ember|r lies on the ground.")
    endif
    set c = null
    set h = null
endfunction

function VF_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == 'I0VF' then
        if GetUnitTypeId(u) != 'H0XA' and GetUnitTypeId(u) != 'H0XB' then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only Xal'atath can carry the Voidflame Ember.")
        elseif not LoadBoolean(VF_HD, GetHandleId(u), 2) then
            call SaveBoolean(VF_HD, GetHandleId(u), 2, true)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", u, "chest"))
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffcc66ffVoidflame Ascension unlocked|r - press D to become the Voidflame.")
        endif
    endif
    set u = null
    set it = null
endfunction

function VF_Flare takes unit u returns nothing
    local integer k = 0
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(u), GetUnitY(u)))
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", GetUnitX(u) + 160.0 * Cos(k * 0.7854), GetUnitY(u) + 160.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", u, "chest"))
endfunction

function VF_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local boolean alt = GetUnitTypeId(u) == 'H0XB'
    local integer i = 0
    local integer lv
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(VF_G, u)
        set u = null
        return
    endif
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, VF_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, VF_A[i]) == 0 then
                call UnitAddAbility(u, VF_A[i])
                call UnitMakeAbilityPermanent(u, true, VF_A[i])
                call SetPlayerAbilityAvailable(p, VF_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, VF_A[i]) != lv then
                call SetUnitAbilityLevel(u, VF_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    if alt != VF_Alt[pid] then
        set VF_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, VF_S[i], not alt)
            call SetPlayerAbilityAvailable(p, VF_A[i], alt)
            set i = i + 1
        endloop
        call VF_Flare(u)
        if alt then
            call SetPlayerTechMaxAllowed(p, 'H0XA', 0)
            call DisplayTextToPlayer(p, 0, 0, "|cffcc66ffXal'atath becomes the Voidflame.|r")
        else
            call SetPlayerTechMaxAllowed(p, 'H0XA', 1)
        endif
    endif
    set u = null
endfunction

function VF_Tick takes nothing returns nothing
    call ForGroup(VF_G, function VF_Each)
endfunction

function VF_Enter takes nothing returns nothing
    local integer id = GetUnitTypeId(GetTriggerUnit())
    if id == 'H0XA' or id == 'H0XB' then
        call GroupAddUnit(VF_G, GetTriggerUnit())
    endif
endfunction

function VF_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set VF_HT = InitHashtable()
    set VF_HD = InitHashtable()
    set VF_G = CreateGroup()
    set VF_S[0] = 'A0X1'
    set VF_A[0] = 'A2V1'
    set VF_S[1] = 'A0X2'
    set VF_A[1] = 'A2V2'
    set VF_S[2] = 'A0X3'
    set VF_A[2] = 'A2V3'
    set VF_S[3] = 'A0X7'
    set VF_A[3] = 'A2V4'
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function VF_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function VF_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function VF_OnAttack)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddAction(t, function VF_OnOrder)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function VF_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function VF_OnPick)
    set trgVfVoid = CreateTrigger()
    call TriggerAddAction(trgVfVoid, function VF_OnVoidDeath)
    call TimerStart(CreateTimer(), 0.25, true, function VF_Tick)
    loop
        exitwhen i > 11
        set VF_Alt[i] = false
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction


function main takes nothing returns nothing
    call SetCameraBounds(-2816.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), -3072.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 2816.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 3072.0 - GetCameraMargin(CAMERA_MARGIN_TOP), -2816.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 3072.0 - GetCameraMargin(CAMERA_MARGIN_TOP), 2816.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), -3072.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM))
    call SetDayNightModels("Environment\\DNC\\DNCLordaeron\\DNCLordaeronTerrain\\DNCLordaeronTerrain.mdl", "Environment\\DNC\\DNCLordaeron\\DNCLordaeronUnit\\DNCLordaeronUnit.mdl")
    call NewSoundEnvironment("Default")
    call SetMapMusic("Music", true, 0)
    call InitBlizzard()
    call VF_Init()
    call ZV_Init()
    call AX_Init()
    call WM_Init()
    call TY_Init()
    call MO_Init()
    call H7_Init()
    call H6_Init()
    call KL_Init()
    call H4_Init()
    call VR_Init()
    call DR_Init()
    call H3_Init()
    call DX_Init()
    call KY_Init()
    call LK_InitGlobals()
    call LK_InitTriggers()
    call LK_Limit()
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 12.0)
    call SuspendTimeOfDay(true)
    call InitHeroes()
    call SetupPlayers()
    call CreateShops()
    call SetupDivine()
    call TimerStart(CreateTimer(), 1.0, false, function Begin)
endfunction

function config takes nothing returns nothing
    call SetMapName("Test Sandbox")
    call SetMapDescription("Every custom item and hero, training dummies and a damage meter.")
    call SetPlayers(4)
    call SetTeams(1)
    call SetGamePlacement(MAP_PLACEMENT_USE_MAP_SETTINGS)
    call DefineStartLocation(0, -450.0, 150.0)
    call DefineStartLocation(1, -150.0, 150.0)
    call DefineStartLocation(2, 150.0, 150.0)
    call DefineStartLocation(3, 450.0, 150.0)
    call InitCustomPlayerSlots()
    call InitCustomTeams()
endfunction
