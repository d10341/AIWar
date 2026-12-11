//===========================================================================
//  Alexstrasza at hero level @SB_LEVEL@ (lv_data.SB_LEVEL): Soul Binder (A4B0, a Channel button inside the Soul Codex; object data:
//  lv_data._soul_binder). No skill point: the button is hidden for every player (SetPlayerAbilityAvailable) until
//  that player's Alexstrasza reaches level @SB_LEVEL@. Each cast calls every awakened soul (k = 1 fire .. 7 void) that has
//  no living bound copy, at its current rank and with no time limit; k = 6 (Al'Akir) is the bound soul AX_LightMake
//  already keeps, it is only remade at once. Once she has cast it, the damage she takes is split evenly between her
//  and her living bound souls (life taken straight from the souls, so no damage event or armour runs twice).
//  Goes in front of AX_Init (uses AX_Rank, AX_LightMake, AX_Wake, AX_Fx, AX_HT, AX_Heroes).
//  Hashtable SB_HT, key = hero:  0 = has bound souls (cast once), 1 = told about the skill, k (1..7) = bound soul
//===========================================================================
function SB_Type takes integer k, integer r returns integer
    if r <= 0 then
        return 0
    elseif k == 1 then
        return 'n3R1' + r - 1
    elseif k == 2 then
        return 'n3N1' + r - 1
    elseif k == 3 then
        return 'n3L1' + r - 1
    elseif k == 4 then
        return 'n3D1' + r - 1
    elseif k == 5 then
        return 'n3S1' + r - 1
    elseif k == 7 then
        return 'n3V1' + r - 1
    endif
    return 0
endfunction

function SB_Alive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405
endfunction

// the bound soul k of a hero (k = 6: her Al'Akir)
function SB_Soul takes unit h, integer k returns unit
    if k == 6 then
        return LoadUnitHandle(AX_HT, GetHandleId(h), 0)
    endif
    return LoadUnitHandle(SB_HT, GetHandleId(h), k)
endfunction

function SB_Make takes unit h, integer k, real x, real y, real f returns nothing
    local unit s = CreateUnit(GetOwningPlayer(h), SB_Type(k, AX_Rank(h, k)), x, y, GetUnitFacing(h))
    call SetWidgetLife(s, RMaxBJ(1.0, f * GetUnitState(s, UNIT_STATE_MAX_LIFE)))
    if k == 7 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
    else
        call DestroyEffect(AddSpecialEffect(AX_Fx(GetUnitTypeId(s)), x, y))
    endif
    call SaveUnitHandle(SB_HT, GetHandleId(h), k, s)
    call AX_Wake(s)
    set s = null
endfunction

// true when an awakened soul has no living bound copy
function SB_Missing takes unit h returns boolean
    local integer k = 1
    loop
        exitwhen k > 7
        if AX_Rank(h, k) > 0 and not SB_Alive(SB_Soul(h, k)) then
            return true
        endif
        set k = k + 1
    endloop
    return false
endfunction

function SB_Call takes unit h returns nothing
    local integer k = 1
    local real a
    if GetWidgetLife(h) <= 0.405 then
        return
    endif
    call SaveBoolean(SB_HT, GetHandleId(h), 0, true)
    loop
        exitwhen k > 7
        if AX_Rank(h, k) > 0 and not SB_Alive(SB_Soul(h, k)) then
            if k == 6 then
                call AX_LightMake(h)
            else
                set a = (GetUnitFacing(h) + 51.4 * k) * bj_DEGTORAD
                call SB_Make(h, k, GetUnitX(h) + 220.0 * Cos(a), GetUnitY(h) + 220.0 * Sin(a), 1.0)
            endif
        endif
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl", h, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl", h, "origin"))
endfunction

function SB_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A4B0' then
        call SB_Call(GetTriggerUnit())
    endif
endfunction

// the damage Alexstrasza takes is split evenly between her and her living bound souls
function SB_OnDamage takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer k
    local integer n = 0
    local real d
    local real share
    local unit s
    // her Dragon Form (H0AD on the ground, H0AF in the air; MapGen dragonform.py) shares the hits the same way
    if (GetUnitTypeId(h) != 'H0AL' and GetUnitTypeId(h) != 'H0AD' and GetUnitTypeId(h) != 'H0AF') or not LoadBoolean(SB_HT, GetHandleId(h), 0) then
        set h = null
        return
    endif
    set d = GetEventDamage()
    if d > 0.0 then
        set k = 1
        loop
            exitwhen k > 7
            if SB_Alive(SB_Soul(h, k)) then
                set n = n + 1
            endif
            set k = k + 1
        endloop
    endif
    if n > 0 then
        set share = d / I2R(n + 1)
        call BlzSetEventDamage(share)
        set k = 1
        loop
            exitwhen k > 7
            set s = SB_Soul(h, k)
            if SB_Alive(s) then
                if GetWidgetLife(s) - share > 0.405 then
                    call SetWidgetLife(s, GetWidgetLife(s) - share)
                else
                    call KillUnit(s)
                endif
            endif
            set k = k + 1
        endloop
    endif
    set h = null
    set s = null
endfunction

// once a second for every Alexstrasza: unlock the button at level @SB_LEVEL@, keep the bound souls at her current ranks,
// and let a computer player call its fallen souls back by itself
function SB_TickOne takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer hid = GetHandleId(h)
    local player p = GetOwningPlayer(h)
    local integer k = 1
    local integer want
    local unit s
    if GetUnitTypeId(h) == 0 or GetHeroLevel(h) < @SB_LEVEL@ then
        set h = null
        set p = null
        return
    endif
    call SetPlayerAbilityAvailable(p, 'A4B0', true)
    if not LoadBoolean(SB_HT, hid, 1) then
        call SaveBoolean(SB_HT, hid, 1, true)
        call DisplayTextToPlayer(p, 0, 0, "|cffffcc00Alexstrasza|r has become the |cffff8000Soul Binder|r: open the |cffffcc00Soul Codex|r (O) to free her souls for good.")
    endif
    loop
        exitwhen k > 7
        if k != 6 then
            set s = LoadUnitHandle(SB_HT, hid, k)
            set want = SB_Type(k, AX_Rank(h, k))
            if SB_Alive(s) and GetUnitTypeId(s) != want then
                // a new rank (or the codex was reset): the bound soul follows it
                if want != 0 then
                    call SB_Make(h, k, GetUnitX(s), GetUnitY(s), GetWidgetLife(s) / GetUnitState(s, UNIT_STATE_MAX_LIFE))
                else
                    call RemoveSavedHandle(SB_HT, hid, k)
                endif
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DispelMagic\\DispelMagicTarget.mdl", GetUnitX(s), GetUnitY(s)))
                call RemoveUnit(s)
            endif
        endif
        set k = k + 1
    endloop
    // (the trial's Alexstrasza, Neutral Hostile - MapGen deathwing.py: from half her life, as Deathwing's Sin Binder)
    if GetPlayerController(p) != MAP_CONTROL_USER and GetWidgetLife(h) > 0.405 and GetUnitTypeId(h) == 'H0AL' and SB_Missing(h) then
        if BlzGetUnitAbilityCooldownRemaining(h, 'A4B0') <= 0.0 and (GetPlayerId(p) < bj_MAX_PLAYERS or GetWidgetLife(h) <= 0.5 * GetUnitState(h, UNIT_STATE_MAX_LIFE)) then
            call IssueImmediateOrder(h, "spiritlink")
        endif
    endif
    set h = null
    set p = null
    set s = null
endfunction

function SB_Tick takes nothing returns nothing
    call ForGroup(AX_Heroes, function SB_TickOne)
endfunction

function SB_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set SB_HT = InitHashtable()
    loop
        exitwhen i > 11
        call SetPlayerAbilityAvailable(Player(i), 'A4B0', false)
        set i = i + 1
    endloop
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function SB_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function SB_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function SB_Tick)
    set t = null
endfunction
