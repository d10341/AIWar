//===========================================================================
//  The Highborne (hb_data.py, hb_code.j): a sixth race picked in the lobby with Handicap 80%
//  * HB_Detect (start of the melee init): a player (human or computer) with handicap 80% is Highborne; the handicap goes back to
//    100%
//  * HB_StartAll (after StartingUnitsNoHero, which skips Highborne players as it skips Void players): Highborne
//    Sanctum and 5 Servants by the nearest gold mine, like a Human start
//  * the hero spells that need script: Shadowsong Charge (Jarod steps next to his target), Hold the Line (30%
//    attack speed for 15 s on the units Roar reaches), Handmaiden's Grace (move speed with each level), Arrow Storm
//    (a storm of stars over the area while the arrows fall)
//  * script art comes from the Nightborne map (hb_assets.MAP_FX, war3mapImported\Highborne\FX_*); HB_TimedFx keeps
//    an effect for a while (the one-shot ones play once and stop)
//  * the melee rules count a Highborne hall as a town hall (vd_code.j VDM_HallFilter / VDM_KeyCount)
//  Globals: hb_globals.j. Log: vd_code.j VD_Log.
//===========================================================================

function HB_Log takes string s returns nothing
    call VD_Log("HB: " + s)
endfunction

function HB_Detect takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set HB_Is[i] = false
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and (GetPlayerController(p) == MAP_CONTROL_USER or GetPlayerController(p) == MAP_CONTROL_COMPUTER) then
            if GetPlayerHandicap(p) > 0.75 and GetPlayerHandicap(p) < 0.85 then
                set HB_Is[i] = true
                call SetPlayerHandicap(p, 1.0)
                call HB_Log(GetPlayerName(p) + " plays the Highborne")
            endif
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

function HB_StartUnits takes player p, real x, real y returns nothing
    local location l = Location(x, y)
    local unit mine = MeleeFindNearestMine(l, bj_MELEE_MINE_SEARCH_RADIUS)
    local real a
    local real px = x
    local real py = y - 256.0
    call CreateUnit(p, 'hB20', x, y, bj_UNIT_FACING)
    if mine != null then
        set a = Atan2(y - GetUnitY(mine), x - GetUnitX(mine))
        set px = GetUnitX(mine) + 320.0 * Cos(a)
        set py = GetUnitY(mine) + 320.0 * Sin(a)
    else
        call HB_Log("start: no gold mine near the start")
    endif
    call CreateUnit(p, 'hB01', px, py + 0.5 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hB01', px + 1.0 * 64.0, py + 0.15 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hB01', px - 1.0 * 64.0, py + 0.15 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hB01', px + 0.6 * 64.0, py - 1.0 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hB01', px - 0.6 * 64.0, py - 1.0 * 64.0, bj_UNIT_FACING)
    if GetLocalPlayer() == p then
        call SetCameraPosition(px, py)
        call SetCameraQuickPosition(px, py)
    endif
    call RemoveLocation(l)
    set l = null
    set mine = null
endfunction

function HB_StartAll takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        if HB_Is[i] then
            call HB_StartUnits(p, spawnX[i], spawnY[i])
            call SetPlayerTechMaxAllowed(p, 'HH01', 1)
            call SetPlayerTechMaxAllowed(p, 'HH02', 1)
            call SetPlayerTechMaxAllowed(p, 'HH03', 1)
            call SetPlayerTechMaxAllowed(p, 'HH04', 1)
        else
            // the Highborne buildings and heroes belong to the Highborne alone
            call SetPlayerTechMaxAllowed(p, 'hB01', 0)
            call SetPlayerTechMaxAllowed(p, 'HH01', 0)
            call SetPlayerTechMaxAllowed(p, 'HH02', 0)
            call SetPlayerTechMaxAllowed(p, 'HH03', 0)
            call SetPlayerTechMaxAllowed(p, 'HH04', 0)
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

//---------------------------------------------------------------------------  effects that last a while
function HB_TimedFx takes string path, real x, real y, real dur returns nothing
    if HB_FxN >= 60 then
        call DestroyEffect(AddSpecialEffect(path, x, y))
        return
    endif
    set HB_Fx[HB_FxN] = AddSpecialEffect(path, x, y)
    set HB_FxEnd[HB_FxN] = HB_Now + dur
    set HB_FxN = HB_FxN + 1
endfunction

function HB_FxTick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_FxN
        if HB_FxEnd[i] <= HB_Now then
            call DestroyEffect(HB_Fx[i])
            set HB_FxN = HB_FxN - 1
            set HB_Fx[i] = HB_Fx[HB_FxN]
            set HB_FxEnd[i] = HB_FxEnd[HB_FxN]
            set HB_Fx[HB_FxN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Hold the Line: attack speed
function HB_Haste takes unit u, real dur returns nothing
    if GetUnitAbilityLevel(u, 'ABas') == 0 then
        call UnitAddAbility(u, 'ABas')
    endif
    call SaveReal(HB_HT, GetHandleId(u), 0, HB_Now + dur)
    call GroupAddUnit(HB_Hasted, u)
endfunction

function HB_HasteEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if LoadReal(HB_HT, k, 0) <= HB_Now or GetUnitTypeId(u) == 0 then
        call UnitRemoveAbility(u, 'ABas')
        call RemoveSavedReal(HB_HT, k, 0)
        call GroupRemoveUnit(HB_Hasted, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------------------  Handmaiden's Grace: move speed
function HB_GraceSync takes unit h returns nothing
    local integer lv = GetUnitAbilityLevel(h, 'ABv3')
    if lv > 0 then
        if GetUnitAbilityLevel(h, 'ABvm') == 0 then
            call UnitAddAbility(h, 'ABvm')
            call UnitMakeAbilityPermanent(h, true, 'ABvm')
        endif
        if GetUnitAbilityLevel(h, 'ABvm') != lv then
            call SetUnitAbilityLevel(h, 'ABvm', lv)
        endif
    elseif GetUnitAbilityLevel(h, 'ABvm') > 0 then
        // the skill was unlearned (Tome of Retraining)
        call UnitRemoveAbility(h, 'ABvm')
    endif
endfunction

function HB_GraceEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(HB_Graced, h)
    else
        call HB_GraceSync(h)
    endif
    set h = null
endfunction

function HB_Tick takes nothing returns nothing
    set HB_Now = HB_Now + 0.25
    call ForGroup(HB_Hasted, function HB_HasteEach)
    call HB_FxTick()
    if ModuloInteger(R2I(HB_Now * 4.0), 4) == 0 then
        call ForGroup(HB_Graced, function HB_GraceEach)
    endif
endfunction

function HB_OnLearn takes nothing returns boolean
    local unit h
    if GetLearnedSkill() == 'ABv3' then
        set h = GetTriggerUnit()
        call GroupAddUnit(HB_Graced, h)
        call HB_GraceSync(h)
        set h = null
    endif
    return false
endfunction

//---------------------------------------------------------------------------  spells
function HB_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    local unit u
    local player p
    local real a
    if id == 'ABj1' then
        // Shadowsong Charge: Jarod steps to the side of his target (the bolt itself damages and stuns)
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        if t != null then
            set a = Atan2(GetUnitY(c) - GetUnitY(t), GetUnitX(c) - GetUnitX(t))
            call HB_TimedFx("war3mapImported\\Highborne\\FX_BlinkBlueTarget.mdl", GetUnitX(c), GetUnitY(c), 2.0)
            call SetUnitPosition(c, GetUnitX(t) + 90.0 * Cos(a), GetUnitY(t) + 90.0 * Sin(a))
            call SetUnitFacing(c, bj_RADTODEG * Atan2(GetUnitY(t) - GetUnitY(c), GetUnitX(t) - GetUnitX(c)))
            call HB_TimedFx("war3mapImported\\Highborne\\FX_WarpInnonloop.mdl", GetUnitX(c), GetUnitY(c), 1.5)
            call HB_TimedFx("war3mapImported\\Highborne\\FX_ReapersClawsBlue.mdl", GetUnitX(t), GetUnitY(t), 1.0)
        endif
        set c = null
        set t = null
    elseif id == 'ABv4' then
        // Arrow Storm: the stars of the storm over the area (4 seconds of arrows)
        call HB_TimedFx("war3mapImported\\Highborne\\FX_Cometstorm.mdl", GetSpellTargetX(), GetSpellTargetY(), 3.5)
    elseif id == 'ABj4' then
        // Hold the Line: the armor comes from Roar; the attack speed from here, on the same units
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        call GroupEnumUnitsInRange(HB_Tmp, GetUnitX(c), GetUnitY(c), 800.0, null)
        loop
            set u = FirstOfGroup(HB_Tmp)
            exitwhen u == null
            call GroupRemoveUnit(HB_Tmp, u)
            if GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                call HB_Haste(u, 15.0)
            endif
        endloop
        call HB_Log("Hold the Line: " + I2S(CountUnitsInGroup(HB_Hasted)) + " units hasted")
        set c = null
        set p = null
    endif
    return false
endfunction

function HB_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function HB_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddCondition(t, Condition(function HB_OnLearn))
    call TimerStart(CreateTimer(), 0.25, true, function HB_Tick)
    set t = null
endfunction
