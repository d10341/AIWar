//===========================================================================
//  Varian Wrynn: Regal Presence (innate) and the trial of the Emperor of Mankind at hero level 10.
//  Object data: vw_data.py, which also generates the VW_Data table of tiers and rewards below.
//
//  Hashtable keys:  hero   0 state (0 none / 1 trial running / 2 done / 3 waiting for him to rise), 1 Emperor,
//                          90 a called-back trial runs, 91 the Heart he gets when he rises (VW_Rr*)
//                   Emperor 5 hero, 6 tier, 7 pure damage
//                   burning unit 10 ticks left, 11 damage per second, 12 source
//===========================================================================
@DATA@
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

function VW_Pull takes nothing returns nothing
    call GroupAddUnit(VW_Dst, GetEnumUnit())
endfunction

// moves every unit of src into dst. ForGroup, not FirstOfGroup: a unit removed from the game while it sits in a
// group (an expired illusion, a decayed corpse) makes FirstOfGroup return null although the group is not empty,
// so a FirstOfGroup loop over a long-lived group stops there for good (2026-12-03: the Emperor never came in the
// 6v6 maps). ForGroup skips such units and GroupClear drops them.
function VW_Back takes group src, group dst returns nothing
    set VW_Dst = dst
    call ForGroup(src, function VW_Pull)
    call GroupClear(src)
endfunction

// drops the removed units out of a long-lived group before a FirstOfGroup loop runs over it
function VW_Purge takes group g returns nothing
    call GroupClear(VW_Swap)
    call VW_Back(g, VW_Swap)
    call VW_Back(VW_Swap, g)
endfunction

function VW_Track takes unit u returns nothing
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) then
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
    call SaveInteger(VW_HT, k, 10, @BURN_TICKS@)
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
            call VW_BurnAdd(s, v, d * @BURN_PART@)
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

function VW_IsVw takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@'
endfunction

//---------------------------------------------------------------- trial items I-VI call the trial back (MapGen\trialrerun.py, written out for VW)
// Use - or a computer's hero on its own - once the owner's food stands at a higher tier than the item: the item is gone
// and The Emperor of Mankind comes back at the new tier; the item of that tier goes into the hero's bag, with no second ceremony.
// Hero keys: 90 a called-back trial runs, 91 the item he gets when he rises.
function VW_RrTier takes player p returns integer
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer t = 0
    local integer i = 1
    loop
        exitwhen i >= 7
        if food >= VW_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    return t
endfunction

// the tier of a trial item below the top one, else -1
function VW_RrRank takes integer id returns integer
    local integer i = 0
    loop
        exitwhen i >= 6
        if VW_HId[i] == id then
            return i
        endif
        set i = i + 1
    endloop
    return -1
endfunction

// "" when hero h may call the trial back with an item of tier t, else why not
function VW_RrWhy takes unit h, integer t returns string
    local player p = GetOwningPlayer(h)
    local integer st = LoadInteger(VW_HT, GetHandleId(h), 0)
    local string why = ""
    if not VW_IsVw(h) or IsUnitIllusion(h) then
        set why = "Only Varian Wrynn can call the Emperor of Mankind back with it."
    elseif st == 0 then
        set why = "The Emperor of Mankind has not been beaten yet."
    elseif st != 2 then
        set why = "Not now: the trial is still under way."
    elseif VW_RrTier(p) <= t then
        set why = "The Emperor of Mankind comes back at the next food tier: " + I2S(VW_TFood[t + 1]) + " food (now " + I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)) + ")."
    endif
    set p = null
    return why
endfunction

function VW_RrGive takes unit h, integer id returns nothing
    call UnitAddItem(h, CreateItem(id, GetUnitX(h), GetUnitY(h)))
endfunction

// a computer's hero calls its trial back only with most of its life and no enemy near
function VW_RrSafe takes unit h returns boolean
    local group g
    local unit u
    local boolean ok = GetWidgetLife(h) >= 0.80 * GetUnitState(h, UNIT_STATE_MAX_LIFE) and not IsUnitPaused(h)
    if ok then
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), 900.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null or not ok
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                set ok = false
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set u = null
    return ok
endfunction

// the item goes and the trial comes back
function VW_RrCall takes unit h, item it returns nothing
    call RemoveItem(it)
    call SaveBoolean(VW_HT, GetHandleId(h), 90, true)
    call VW_Start(h)
endfunction

function VW_RrOnUse takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    local integer t = VW_RrRank(GetItemTypeId(it))
    local string why
    if t >= 0 then
        set why = VW_RrWhy(u, t)
        if why != "" then
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffffcc00" + why + "|r")
        elseif GetPlayerController(GetOwningPlayer(u)) != MAP_CONTROL_COMPUTER or VW_RrSafe(u) then
            call VW_RrCall(u, it)
        endif
    endif
    set u = null
    set it = null
endfunction

// the boss of a called-back trial fell (VW_OnBossDeath): the trial is done again and the item goes into the bag (at
// his feet when it is full; when he rises if he is dead).  false: it was not a called-back trial
function VW_RrLoot takes unit h, integer t returns boolean
    local integer k
    if h == null or GetUnitTypeId(h) == 0 then
        return false
    endif
    set k = GetHandleId(h)
    if not LoadBoolean(VW_HT, k, 90) then
        return false
    endif
    call RemoveSavedBoolean(VW_HT, k, 90)
    call SaveInteger(VW_HT, k, 0, 2)
    if GetWidgetLife(h) > 0.405 then
        call VW_RrGive(h, VW_HId[t])
    else
        call SaveInteger(VW_HT, k, 91, VW_HId[t])
    endif
    call Msg("The Emperor of Mankind is beaten again: Varian Wrynn (" + GetPlayerName(GetOwningPlayer(h)) + ") takes the " + VW_HName[t] + ".")
    return true
endfunction

// every second while his trial is done (VW_Hero): the item he waits for; a computer's hero calls its trial back
function VW_RrTick takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer id = LoadInteger(VW_HT, k, 91)
    local integer i = 0
    local integer t
    local item it
    if id != 0 then
        call RemoveSavedInteger(VW_HT, k, 91)
        call VW_RrGive(h, id)
    endif
    if GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER then
        loop
            exitwhen i >= bj_MAX_INVENTORY
            set it = UnitItemInSlot(h, i)
            set t = VW_RrRank(GetItemTypeId(it))
            if t >= 0 and VW_RrWhy(h, t) == "" then
                if VW_RrSafe(h) then
                    call VW_RrCall(h, it)
                endif
                set i = bj_MAX_INVENTORY
            endif
            set i = i + 1
        endloop
    endif
    set it = null
endfunction

function VW_OnEmpDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(VW_HT, k, 5)
    local integer t = LoadInteger(VW_HT, k, 6)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    local boolean again = false
    call VW_Clear(e)
    // a called-back trial (VW_RrLoot): the Heart goes into his bag, not on the ground
    set again = VW_RrLoot(h, t)
    if h != null then
        call SaveInteger(VW_HT, GetHandleId(h), 0, 2)
        call RemoveSavedHandle(VW_HT, GetHandleId(h), 1)
    endif
    if not again then
        call CreateItem(VW_TItem[t], x, y)
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", x, y))
    call PingMinimap(x, y, 4.0)
    if not again then
        call Msg("|cffffcc00Emperor of Mankind:|r \"" + VW_TOut[t] + "\"  -  he leaves the " + VW_HName[t] + " behind.")
    else
        call Msg("|cffffcc00Emperor of Mankind:|r \"" + VW_TOut[t] + "\"")
    endif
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
// attribute bonus: applied as a tracked delta on the hero's base stats (hidden item abilities did not stack reliably)
function VW_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(VW_HT, id, 20)
    local integer da = a - LoadInteger(VW_HT, id, 21)
    local integer dn = n - LoadInteger(VW_HT, id, 22)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(VW_HT, id, 20, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(VW_HT, id, 21, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(VW_HT, id, 22, n)
    endif
endfunction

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
    call VW_Stats(u, R2I(st + al), R2I(al), R2I(al))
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
    call VW_Purge(VW_Aura)
    call VW_Purge(VW_Heroes)
    call VW_Purge(VW_Burn)
    call VW_Purge(VW_Bear)
    call GroupClear(VW_Keep)
    // Regal Presence is rebuilt from scratch every tick
    loop
        set u = FirstOfGroup(VW_Aura)
        exitwhen u == null
        call GroupRemoveUnit(VW_Aura, u)
        call UnitRemoveAbility(u, 'A4V1')
        call UnitRemoveAbility(u, 'A4V2')
        call UnitRemoveAbility(u, 'A4V3')
    endloop
    loop
        set h = FirstOfGroup(VW_Heroes)
        exitwhen h == null
        call GroupRemoveUnit(VW_Heroes, h)
        if GetUnitTypeId(h) != 0 then
            call GroupAddUnit(VW_Keep, h)
            if GetWidgetLife(h) > 0.405 then
                call GroupEnumUnitsInRange(VW_Enum, GetUnitX(h), GetUnitY(h), @AURA_R@, null)
                loop
                    set u = FirstOfGroup(VW_Enum)
                    exitwhen u == null
                    call GroupRemoveUnit(VW_Enum, u)
                    if u != h and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                        if not IsUnitInGroup(u, VW_Aura) then
                            call GroupAddUnit(VW_Aura, u)
                            call UnitAddAbility(u, 'A4V1')
                            call UnitAddAbility(u, 'A4V2')
                            call UnitAddAbility(u, 'A4V3')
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
                elseif k == 2 then
                    call VW_RrTick(h)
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
    set VW_Swap = CreateGroup()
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
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_USE_ITEM)
    call TriggerAddAction(t, function VW_RrOnUse)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function VW_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function VW_Tick)
    set t = null
endfunction

