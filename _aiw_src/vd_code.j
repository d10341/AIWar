//===========================================================================
//  The Void (vd_data.py, vd_code.j): a fifth race picked in the lobby with Handicap 90%
//  * VD_Detect (start of the melee init): a player (human or computer) with handicap 90% is Void; the handicap goes back to 100%
//  * VD_StartAll (after StartingUnitsNoHero, which skips Void players): Void-crafted Hall, Void Siphon on the
//    nearest mine, 3 Naaru Shards, 1 Voidling, blight
//  * Voidlings eat a whole tree: the tree they chop turns into a Crystalsong Tree; when it is gone they carry it
//    home (returnresources) - never part of a tree
//  * Void Gates / the Great Rift / rifts: Bind Gate links two, a unit sent into a linked gate (right-click) comes out
//    of the other; owner and allies only; each unit once per 3 s; a gate hit in the last 3 s lets no one through
//  * the spells of the Void units and heroes that need script
//  * VDM_InitVictoryDefeat replaces MeleeInitVictoryDefeat: the same rules, but a Void hall counts as a town hall,
//    so a Void player with a hall is not "crippled" and revealed
//===========================================================================

function VD_Log takes string s returns nothing
    if VD_LogN >= 400 then
        set VD_LogN = 0
    endif
    set VD_LogL[VD_LogN] = I2S(R2I(VD_Now)) + " " + s
    set VD_LogN = VD_LogN + 1
    if VD_Debug then
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 6.0, "|cffb080ff[Void]|r " + s)
    endif
endfunction

function VD_Say takes player p, string s returns nothing
    if GetLocalPlayer() == p then
        call DisplayTimedTextToPlayer(p, 0.0, 0.0, 5.0, "|cffb080ff" + s + "|r")
    endif
endfunction

function VD_IsGate takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return id == 'uV28' or id == 'uV22' or id == 'uV12'
endfunction

// a Void Gate counts once it is finished (VD_OnBuilt); the Great Rift and the rifts always do
function VD_Built takes unit u returns boolean
    return GetUnitTypeId(u) != 'uV28' or LoadBoolean(VD_HT, GetHandleId(u), 8)
endfunction

function VD_Alive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_DEAD)
endfunction

// the colour of a player's Void Teleport effects (the pack has purple and eight colours)
function VD_Col takes player p returns string
    local playercolor c = GetPlayerColor(p)
    if c == PLAYER_COLOR_RED then
        return "Red"
    elseif c == PLAYER_COLOR_BLUE or c == PLAYER_COLOR_LIGHT_BLUE then
        return "Blue"
    elseif c == PLAYER_COLOR_CYAN then
        return "Teal"
    elseif c == PLAYER_COLOR_YELLOW then
        return "Yellow"
    elseif c == PLAYER_COLOR_ORANGE or c == PLAYER_COLOR_BROWN then
        return "Orange"
    elseif c == PLAYER_COLOR_GREEN or c == PLAYER_COLOR_AQUA then
        return "Green"
    elseif c == PLAYER_COLOR_PINK then
        return "Pink"
    elseif c == PLAYER_COLOR_LIGHT_GRAY then
        return "Silver"
    endif
    return ""
endfunction

function VD_Tele takes player p, string kind returns string
    return "war3mapImported\\Void\\VoidTeleport" + VD_Col(p) + kind + ".mdl"
endfunction

// an effect that is destroyed after dur seconds (models whose only animation is Stand vanish when destroyed)
function VD_Fx takes string path, real x, real y, real dur returns nothing
    if VD_FxN >= 200 then
        call DestroyEffect(AddSpecialEffect(path, x, y))
        return
    endif
    set VD_FxE[VD_FxN] = AddSpecialEffect(path, x, y)
    set VD_FxT[VD_FxN] = VD_Now + dur
    set VD_FxN = VD_FxN + 1
endfunction

// a blast at (x, y) after delay s: d damage to the enemies of c within r (slow: BZ_Slow level for 3 s)
function VD_Blast takes unit c, real x, real y, real r, real d, real delay, integer slow, string fx returns nothing
    if VD_BlN >= 100 then
        return
    endif
    set VD_BlC[VD_BlN] = c
    set VD_BlX[VD_BlN] = x
    set VD_BlY[VD_BlN] = y
    set VD_BlR[VD_BlN] = r
    set VD_BlD[VD_BlN] = d
    set VD_BlT[VD_BlN] = VD_Now + delay
    set VD_BlS[VD_BlN] = slow
    set VD_BlFx[VD_BlN] = fx
    set VD_BlN = VD_BlN + 1
endfunction

//---------------------------------------------------------------------------  start
function VD_Detect takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set VD_Is[i] = false
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and (GetPlayerController(p) == MAP_CONTROL_USER or GetPlayerController(p) == MAP_CONTROL_COMPUTER) then
            if GetPlayerHandicap(p) > 0.85 and GetPlayerHandicap(p) < 0.95 then
                set VD_Is[i] = true
                call SetPlayerHandicap(p, 1.0)
                call VD_Log(GetPlayerName(p) + " plays the Void")
            endif
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

function VD_StartUnits takes player p, real x, real y returns nothing
    local location l = Location(x, y)
    local unit mine = MeleeFindNearestMine(l, bj_MELEE_MINE_SEARCH_RADIUS)
    local unit u
    local integer gold
    local real a = 0.0
    local real mx = x
    local real my = y
    local real px
    local real py
    call CreateUnit(p, 'uV20', x, y, bj_UNIT_FACING)
    if mine != null then
        set mx = GetUnitX(mine)
        set my = GetUnitY(mine)
        set gold = GetResourceAmount(mine)
        call RemoveUnit(mine)
        set u = CreateUnit(p, 'uV23', mx, my, bj_UNIT_FACING)
        call SetResourceAmount(u, gold)
        set a = Atan2(y - my, x - mx)
        call VD_Log("start: Void Siphon with " + I2S(gold) + " gold")
    else
        call VD_Log("start: no gold mine near the start")
    endif
    set px = mx + 320.0 * Cos(a)
    set py = my + 320.0 * Sin(a)
    call CreateUnit(p, 'uV01', px, py + 0.5 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'uV01', px + 0.65 * 64.0, py - 0.5 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'uV01', px - 0.65 * 64.0, py - 0.5 * 64.0, bj_UNIT_FACING)
    set u = CreateUnit(p, 'uV02', x + 288.0 * Cos(a + bj_PI), y + 288.0 * Sin(a + bj_PI), bj_UNIT_FACING)
    call GroupAddUnit(VD_Voidlings, u)
    call SetBlight(p, px, py, 768.0, true)
    call SetBlight(p, x, y, 768.0, true)
    if GetLocalPlayer() == p then
        call SetCameraPosition(px, py)
        call SetCameraQuickPosition(px, py)
    endif
    call RemoveLocation(l)
    set l = null
    set mine = null
    set u = null
endfunction

function VD_StartAll takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        if VD_Is[i] then
            call VD_StartUnits(p, spawnX[i], spawnY[i])
            call SetPlayerTechMaxAllowed(p, 'HV01', 1)
            call SetPlayerTechMaxAllowed(p, 'HV02', 1)
            call SetPlayerTechMaxAllowed(p, 'HV03', 1)
            call SetPlayerTechMaxAllowed(p, 'HV04', 1)
        else
            // the Void buildings and heroes belong to the Void alone
            call SetPlayerTechMaxAllowed(p, 'uV01', 0)
            call SetPlayerTechMaxAllowed(p, 'HV01', 0)
            call SetPlayerTechMaxAllowed(p, 'HV02', 0)
            call SetPlayerTechMaxAllowed(p, 'HV03', 0)
            call SetPlayerTechMaxAllowed(p, 'HV04', 0)
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

//---------------------------------------------------------------------------  whole trees
function VD_IsTree takes integer id returns boolean
    if id == 'LTlt' or id == 'VTlt' or id == 'FTtw' or id == 'NTtw' or id == 'WTst' or id == 'ATtr' then
        return true
    endif
    if id == 'BTtw' or id == 'CTtr' or id == 'ZTtw' or id == 'YTft' or id == 'YTct' or id == 'YTwt' or id == 'YTst' or id == 'LTtc' or id == 'DTsh' or id == 'KTtw' or id == 'OTtw' then
        return true
    endif
    // Icecrown (Frozen Crown), Outland, ruins, and the canopy trees
    if id == 'ITtw' or id == 'WTtw' or id == 'JTct' or id == 'JTtw' or id == 'GTsh' then
        return true
    endif
    return id == 'ATtc' or id == 'BTtc' or id == 'CTtc' or id == 'NTtc' or id == 'ZTtc' or id == 'ITtc'
endfunction

function VD_PickTree takes nothing returns nothing
    local destructable d = GetEnumDestructable()
    local real dx = GetDestructableX(d) - VD_CX
    local real dy = GetDestructableY(d) - VD_CY
    local real dd = dx * dx + dy * dy
    if GetDestructableLife(d) > 0.405 and dd < VD_BestD and VD_IsTree(GetDestructableTypeId(d)) then
        if GetDestructableLife(d) < GetDestructableMaxLife(d) then
            set VD_Best = d
            set VD_BestD = dd
        endif
    endif
    set d = null
endfunction

// a Voidling feeding on a tree: the harvest order, or a right-click on a tree (the first trip keeps "smart")
function VD_Feeding takes unit u, integer o returns boolean
    return o == VD_OrdHarvest or (o == VD_OrdSmart and LoadBoolean(VD_HT, GetHandleId(u), 14))
endfunction

function VD_PickAny takes nothing returns nothing
    local destructable d = GetEnumDestructable()
    local real dx = GetDestructableX(d) - VD_CX
    local real dy = GetDestructableY(d) - VD_CY
    local real dd = dx * dx + dy * dy
    if GetDestructableLife(d) > 0.405 and dd < VD_BestD and (VD_IsTree(GetDestructableTypeId(d)) or GetDestructableTypeId(d) == 'VCst') then
        set VD_Best = d
        set VD_BestD = dd
    endif
    set d = null
endfunction

// the living tree nearest to (x, y) within r, or null
function VD_TreeNear takes real x, real y, real r returns destructable
    set VD_CX = x
    set VD_CY = y
    set VD_Best = null
    set VD_BestD = r * r
    call SetRect(VD_Rect, x - r, y - r, x + r, y + r)
    call EnumDestructablesInRect(VD_Rect, null, function VD_PickAny)
    return VD_Best
endfunction

function VD_ReorderNear takes destructable n, real x, real y returns nothing
    local unit u
    call GroupEnumUnitsInRange(VD_Tmp, x, y, 260.0, null)
    loop
        set u = FirstOfGroup(VD_Tmp)
        exitwhen u == null
        call GroupRemoveUnit(VD_Tmp, u)
        if GetUnitTypeId(u) == 'uV02' and VD_Feeding(u, GetUnitCurrentOrder(u)) then
            call IssueTargetOrderById(u, VD_OrdHarvest, n)
        endif
    endloop
endfunction

// the chopped tree next to a feeding Voidling becomes a Crystalsong Tree with the life (lumber) it had left
function VD_Swap takes unit u returns nothing
    local destructable d
    local destructable n
    local real x
    local real y
    local real life
    set VD_CX = GetUnitX(u)
    set VD_CY = GetUnitY(u)
    set VD_Best = null
    set VD_BestD = 200.0 * 200.0
    call SetRect(VD_Rect, VD_CX - 220.0, VD_CY - 220.0, VD_CX + 220.0, VD_CY + 220.0)
    call EnumDestructablesInRect(VD_Rect, null, function VD_PickTree)
    set d = VD_Best
    if d == null then
        return
    endif
    set x = GetDestructableX(d)
    set y = GetDestructableY(d)
    set life = GetDestructableLife(d)
    call RemoveDestructable(d)
    set n = CreateDestructable('VCst', x, y, GetRandomReal(0.0, 360.0), GetRandomReal(0.9, 1.1), 0)
    call SetDestructableLife(n, life)
    call SetDestructableAnimation(n, "birth")
    call QueueDestructableAnimation(n, "stand")
    call TriggerRegisterDeathEvent(VD_TreeDie, n)
    call VD_ReorderNear(n, x, y)
    call VD_Log("tree -> crystal, " + I2S(R2I(life)) + " lumber left")
    set d = null
    set n = null
endfunction

function VD_CarryOff takes unit u returns nothing
    local integer k = GetHandleId(u)
    if HaveSavedHandle(VD_HT, k, 4) then
        call DestroyEffect(LoadEffectHandle(VD_HT, k, 4))
        call RemoveSavedHandle(VD_HT, k, 4)
    endif
endfunction

function VD_VoidlingEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer o
    local destructable d
    if not VD_Alive(u) then
        call VD_CarryOff(u)
        call GroupRemoveUnit(VD_Voidlings, u)
        set u = null
        return
    endif
    set o = GetUnitCurrentOrder(u)
    if VD_Trace and o != LoadInteger(VD_HT, k, 9) then
        call SaveInteger(VD_HT, k, 9, o)
        call VD_Log("Voidling " + I2S(k - 0x100000) + " now " + OrderId2String(o) + " (" + I2S(o) + ")")
    endif
    if VD_Feeding(u, o) then
        call VD_CarryOff(u)
        call RemoveSavedBoolean(VD_HT, k, 13)
        call VD_Swap(u)
    elseif o == VD_OrdReturn or o == VD_OrdResume then
        // on its way home with a tree
    elseif o == 0 and LoadBoolean(VD_HT, k, 13) then
        // the tree is home (or it could not get there): back to the trees it came from, as a worker resumes
        call VD_CarryOff(u)
        call RemoveSavedBoolean(VD_HT, k, 13)
        set d = VD_TreeNear(LoadReal(VD_HT, k, 11), LoadReal(VD_HT, k, 12), 1200.0)
        if d != null then
            call IssueTargetOrderById(u, VD_OrdHarvest, d)
            call VD_Log("Voidling " + I2S(k - 0x100000) + " goes back to the trees")
        endif
    else
        call VD_CarryOff(u)
        call RemoveSavedBoolean(VD_HT, k, 13)
    endif
    set u = null
    set d = null
endfunction

// a moment after a crystal tree died: the Voidlings that ate it carry it home
function VD_HomeEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer o = GetUnitCurrentOrder(u)
    local effect e
    if VD_Alive(u) then
        if o != VD_OrdReturn and o != VD_OrdResume then
            call IssueImmediateOrderById(u, VD_OrdReturn)
        endif
        call VD_CarryOff(u)
        set e = AddSpecialEffectTarget("war3mapImported\\Void\\CrystalsongTree.mdl", u, "overhead")
        call BlzSetSpecialEffectScale(e, 0.3)
        call SaveEffectHandle(VD_HT, k, 4, e)
        call SaveBoolean(VD_HT, k, 13, true)
        call VD_Log("Voidling " + I2S(k - 0x100000) + " carries its tree home (order was " + OrderId2String(o) + ", now " + OrderId2String(GetUnitCurrentOrder(u)) + ")")
    endif
    set u = null
    set e = null
endfunction

// what a Voidling is told: a right-click on a tree is feeding; stop / hold position ends a trip home
function VD_OnVoidlingOrder takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local integer o
    if GetUnitTypeId(u) == 'uV02' then
        set o = GetIssuedOrderId()
        call SaveBoolean(VD_HT, GetHandleId(u), 14, (o == VD_OrdSmart or o == VD_OrdHarvest) and GetOrderTargetDestructable() != null)
        if o == VD_OrdStop or o == VD_OrdHold then
            call RemoveSavedBoolean(VD_HT, GetHandleId(u), 13)
        endif
    endif
    set u = null
    return false
endfunction

// a Crystalsong Tree is gone: the Voidlings feeding on it carry it home at once
// a Crystalsong Tree is gone: the Voidlings feeding on it carry it home. No order here: an order given inside the
// harvest hit that killed the tree left those Voidlings unable to harvest again (VOID7 log, 2026-12-20);
// VD_Tick sends them home a moment later (VD_HomeEach).
function VD_OnTreeDeath takes nothing returns boolean
    local destructable d = GetTriggerDestructable()
    local real x = GetDestructableX(d)
    local real y = GetDestructableY(d)
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(VD_Tmp, x, y, 260.0, null)
    loop
        set u = FirstOfGroup(VD_Tmp)
        exitwhen u == null
        call GroupRemoveUnit(VD_Tmp, u)
        if GetUnitTypeId(u) == 'uV02' and VD_Alive(u) and VD_Feeding(u, GetUnitCurrentOrder(u)) then
            call SaveReal(VD_HT, GetHandleId(u), 11, x)
            call SaveReal(VD_HT, GetHandleId(u), 12, y)
            call GroupAddUnit(VD_Homing, u)
            set n = n + 1
        endif
    endloop
    call VD_Log("crystal tree eaten, " + I2S(n) + " Voidling(s) carry it home")
    set d = null
    return false
endfunction

//---------------------------------------------------------------------------  gates
function VD_Partner takes unit g returns unit
    return LoadUnitHandle(VD_HT, GetHandleId(g), 0)
endfunction

function VD_Unlink takes unit g returns nothing
    local integer k = GetHandleId(g)
    local unit b = LoadUnitHandle(VD_HT, k, 0)
    if HaveSavedHandle(VD_HT, k, 6) then
        call DestroyEffect(LoadEffectHandle(VD_HT, k, 6))
        call RemoveSavedHandle(VD_HT, k, 6)
    endif
    call RemoveSavedHandle(VD_HT, k, 0)
    if b != null then
        set k = GetHandleId(b)
        if HaveSavedHandle(VD_HT, k, 6) then
            call DestroyEffect(LoadEffectHandle(VD_HT, k, 6))
            call RemoveSavedHandle(VD_HT, k, 6)
        endif
        call RemoveSavedHandle(VD_HT, k, 0)
    endif
    set b = null
endfunction

function VD_WatchGate takes unit g returns nothing
    local integer k = GetHandleId(g)
    if not LoadBoolean(VD_HT, k, 7) then
        call SaveBoolean(VD_HT, k, 7, true)
        call TriggerRegisterUnitEvent(VD_GateHit, g, EVENT_UNIT_DAMAGED)
    endif
endfunction

function VD_Link takes unit a, unit b returns nothing
    local lightning l
    call VD_Unlink(a)
    call VD_Unlink(b)
    call SaveUnitHandle(VD_HT, GetHandleId(a), 0, b)
    call SaveUnitHandle(VD_HT, GetHandleId(b), 0, a)
    if GetUnitTypeId(a) != 'uV12' then
        call SaveEffectHandle(VD_HT, GetHandleId(a), 6, AddSpecialEffect(VD_Tele(GetOwningPlayer(a), "To"), GetUnitX(a), GetUnitY(a)))
    endif
    if GetUnitTypeId(b) != 'uV12' then
        call SaveEffectHandle(VD_HT, GetHandleId(b), 6, AddSpecialEffect(VD_Tele(GetOwningPlayer(b), "To"), GetUnitX(b), GetUnitY(b)))
    endif
    call VD_WatchGate(a)
    call VD_WatchGate(b)
    call VD_Fx(VD_Tele(GetOwningPlayer(a), "Target"), GetUnitX(a), GetUnitY(a), 1.6)
    call VD_Fx(VD_Tele(GetOwningPlayer(b), "Target"), GetUnitX(b), GetUnitY(b), 1.6)
endfunction

function VD_MakeRift takes player p, real x, real y, real dur returns unit
    local unit r = CreateUnit(p, 'uV12', x, y, 270.0)
    call UnitApplyTimedLife(r, 'BTLF', dur)
    set bj_lastCreatedUnit = r
    set r = null
    return bj_lastCreatedUnit
endfunction

function VD_NearestGate takes player p, real x, real y returns unit
    local unit u
    local unit best = null
    local real bd = 1000000000.0
    local real dx
    local real dy
    call GroupEnumUnitsOfPlayer(VD_Tmp, p, null)
    loop
        set u = FirstOfGroup(VD_Tmp)
        exitwhen u == null
        call GroupRemoveUnit(VD_Tmp, u)
        if (GetUnitTypeId(u) == 'uV28' or GetUnitTypeId(u) == 'uV22') and VD_Alive(u) and VD_Built(u) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            if dx * dx + dy * dy < bd then
                set bd = dx * dx + dy * dy
                set best = u
            endif
        endif
    endloop
    set bj_lastCreatedUnit = best
    set best = null
    return bj_lastCreatedUnit
endfunction

// u steps through gate g
function VD_Enter takes unit u, unit g returns nothing
    local integer k = GetHandleId(u)
    local unit b = VD_Partner(g)
    local player p = GetOwningPlayer(u)
    local real a = GetRandomReal(0.0, 2.0 * bj_PI)
    local real r = GetRandomReal(120.0, 220.0)
    local real x
    local real y
    call GroupRemoveUnit(VD_Walkers, u)
    call RemoveSavedHandle(VD_HT, k, 2)
    if not VD_Alive(b) then
        call VD_Say(p, "This gate is not linked to another.")
        set b = null
        set p = null
        return
    endif
    if VD_Now - LoadReal(VD_HT, GetHandleId(g), 1) < 3.0 or VD_Now - LoadReal(VD_HT, GetHandleId(b), 1) < 3.0 then
        call VD_Say(p, "The gate is under attack - no one can pass for 3 seconds.")
        call VD_Log("gate under attack, " + GetUnitName(u) + " turned back")
        set b = null
        set p = null
        return
    endif
    if VD_Now - LoadReal(VD_HT, k, 3) < 3.0 then
        set b = null
        set p = null
        return
    endif
    call SaveReal(VD_HT, k, 3, VD_Now)
    set x = GetUnitX(b) + r * Cos(a)
    set y = GetUnitY(b) + r * Sin(a)
    call VD_Fx(VD_Tele(p, "Caster"), GetUnitX(u), GetUnitY(u), 1.6)
    call SetUnitPosition(u, x, y)
    call VD_Fx(VD_Tele(p, "Target"), GetUnitX(u), GetUnitY(u), 1.6)
    call IssueImmediateOrderById(u, VD_OrdStop)
    call VD_Log(GetUnitName(u) + " went through a gate")
    set b = null
    set p = null
endfunction

function VD_WalkerEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit g = LoadUnitHandle(VD_HT, GetHandleId(u), 2)
    local real dx
    local real dy
    if not VD_Alive(u) or not VD_Alive(g) then
        call GroupRemoveUnit(VD_Walkers, u)
        call RemoveSavedHandle(VD_HT, GetHandleId(u), 2)
    else
        set dx = GetUnitX(u) - GetUnitX(g)
        set dy = GetUnitY(u) - GetUnitY(g)
        if dx * dx + dy * dy < 250.0 * 250.0 then
            call VD_Enter(u, g)
        elseif GetUnitCurrentOrder(u) != VD_OrdSmart then
            call GroupRemoveUnit(VD_Walkers, u)
            call RemoveSavedHandle(VD_HT, GetHandleId(u), 2)
        endif
    endif
    set u = null
    set g = null
endfunction

function VD_OnOrder takes nothing returns boolean
    local unit u
    local unit g
    if GetIssuedOrderId() != VD_OrdSmart then
        return false
    endif
    set g = GetOrderTargetUnit()
    if g == null or not VD_IsGate(g) then
        return false
    endif
    set u = GetTriggerUnit()
    // a worker right-clicks the Great Rift (a hall that is also a gate) to bring its load home, not to step through
    if GetUnitTypeId(g) == 'uV22' and (GetUnitTypeId(u) == 'uV01' or GetUnitTypeId(u) == 'uV02') then
        set u = null
        set g = null
        return false
    endif
    if u == g or IsUnitType(u, UNIT_TYPE_STRUCTURE) or not IsUnitAlly(u, GetOwningPlayer(g)) then
        set u = null
        set g = null
        return false
    endif
    if not VD_Built(g) then
        set u = null
        set g = null
        return false
    endif
    call SaveUnitHandle(VD_HT, GetHandleId(u), 2, g)
    call GroupAddUnit(VD_Walkers, u)
    set u = null
    set g = null
    return false
endfunction

function VD_OnGateHit takes nothing returns boolean
    if GetEventDamage() > 0.0 then
        call SaveReal(VD_HT, GetHandleId(GetTriggerUnit()), 1, VD_Now)
    endif
    return false
endfunction

//---------------------------------------------------------------------------  spells
function VD_Pull takes unit t, real x, real y, real step returns nothing
    local real dx = x - GetUnitX(t)
    local real dy = y - GetUnitY(t)
    local real d = SquareRoot(dx * dx + dy * dy)
    if d < 80.0 or IsUnitType(t, UNIT_TYPE_STRUCTURE) then
        return
    endif
    if step > d - 60.0 then
        set step = d - 60.0
    endif
    call SetUnitPosition(t, GetUnitX(t) + dx / d * step, GetUnitY(t) + dy / d * step)
endfunction

function VD_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    local player p
    local real x
    local real y
    local integer lv
    local integer n
    local integer i
    if id == 'AVbg' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        set p = GetOwningPlayer(c)
        if t == c or not VD_IsGate(t) or GetOwningPlayer(t) != p then
            call VD_Say(p, "Bind Gate needs another of your Void Gates (or a Great Rift).")
        elseif not VD_Built(t) or not VD_Built(c) then
            call VD_Say(p, "That gate is not finished yet.")
        else
            call VD_Link(c, t)
            call VD_Say(p, "Gates linked.")
            call VD_Log("gates linked")
        endif
    elseif id == 'AVsv' then
        set c = GetTriggerUnit()
        call VD_Unlink(c)
        call VD_Say(GetOwningPlayer(c), "Link severed.")
    elseif id == 'AVgw' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        if t == null or (GetUnitTypeId(t) != 'uV28' and GetUnitTypeId(t) != 'uV22') or not VD_Built(t) then
            call VD_Say(GetOwningPlayer(c), "Gate Walker needs one of your Void Gates or a Great Rift.")
            call IssueImmediateOrderById(c, VD_OrdStop)
            call BlzEndUnitAbilityCooldown(c, 'AVgw')
        else
            call SaveUnitHandle(VD_HT, GetHandleId(c), 5, t)
            call VD_Fx(VD_Tele(GetOwningPlayer(c), "Caster"), GetUnitX(c), GetUnitY(c), 1.6)
        endif
    elseif id == 'AVa2' or id == 'AVvr' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        set x = 12.0
        if id == 'AVa2' then
            set x = 8.0 + 4.0 * GetUnitAbilityLevel(c, id)
        endif
        set t = VD_MakeRift(p, GetUnitX(c) + 120.0 * Cos(GetUnitFacing(c) * bj_DEGTORAD), GetUnitY(c) + 120.0 * Sin(GetUnitFacing(c) * bj_DEGTORAD), x)
        call VD_Link(t, VD_MakeRift(p, GetSpellTargetX(), GetSpellTargetY(), x))
        call VD_Log("rifts opened for " + I2S(R2I(x)) + " s")
    elseif id == 'AVar' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        set t = VD_NearestGate(p, GetUnitX(c), GetUnitY(c))
        if t == null then
            call VD_Say(p, "Anchor Rift needs a Void Gate (or a Great Rift) of yours to link to.")
            call BlzEndUnitAbilityCooldown(c, id)
        else
            call VD_Link(VD_MakeRift(p, GetUnitX(c), GetUnitY(c), 60.0), t)
            call VD_Say(p, "A rift is anchored to your nearest gate for 60 seconds.")
        endif
    elseif id == 'AVn1' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        call VD_Pull(t, GetUnitX(c), GetUnitY(c), 200.0)
    elseif id == 'AVn2' then
        set c = GetTriggerUnit()
        set lv = GetUnitAbilityLevel(c, id)
        call BZ_Blast(c, GetUnitX(c), GetUnitY(c), 500.0, 10.0 + 90.0 * lv + SS_Bonus(c, 1.0), 0, 0.0, null)
        call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", GetUnitX(c), GetUnitY(c), 2.0)
    elseif id == 'AVh2' or id == 'AVpc' then
        set c = GetTriggerUnit()
        set x = GetSpellTargetX()
        set y = GetSpellTargetY()
        if id == 'AVh2' then
            call VD_Blast(c, x, y, 250.0, 10.0 + 90.0 * GetUnitAbilityLevel(c, id) + SS_Bonus(c, 1.0), 0.05, 0, "war3mapImported\\Void\\VoidballMajor.mdl")
        else
            call VD_Blast(c, x, y, 200.0, 60.0, 0.05, 0, "war3mapImported\\Void\\VoidballMinor.mdl")
        endif
    elseif id == 'AVh4' then
        // Heart of Azeroth: after 1 s, 600 (+2x intelligence) to enemies within 600, 500 life to friends within 600
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        call VD_Blast(c, x, y, 600.0, 600.0 + SS_Bonus(c, 2.0), 1.0, 0, "Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl")
        call GroupEnumUnitsInRange(VD_Tmp, x, y, 600.0, null)
        loop
            set t = FirstOfGroup(VD_Tmp)
            exitwhen t == null
            call GroupRemoveUnit(VD_Tmp, t)
            if VD_Alive(t) and IsUnitAlly(t, p) and not IsUnitType(t, UNIT_TYPE_STRUCTURE) then
                call BZ_Heal(t, 500.0)
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", t, "origin"))
            endif
        endloop
    elseif id == 'AVd1' then
        set c = GetTriggerUnit()
        set x = GetSpellTargetX()
        set y = GetSpellTargetY()
        call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", x, y, 1.2)
        call VD_Blast(c, x, y, 250.0, 10.0 + 90.0 * GetUnitAbilityLevel(c, id) + SS_Bonus(c, 1.0), 1.0, 1, "war3mapImported\\Void\\VoidballMajor.mdl")
    elseif id == 'AVd2' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        set x = GetSpellTargetX()
        set y = GetSpellTargetY()
        set lv = GetUnitAbilityLevel(c, id)
        set n = BZ_Foes(p, x, y, 400.0)
        set i = 0
        loop
            exitwhen i >= n
            call VD_Pull(BZ_A[i], x, y, 200.0)
            call BZ_Hurt(c, BZ_A[i], 10.0 + 90.0 * lv + SS_Bonus(c, 1.0))
            set i = i + 1
        endloop
        call VD_Fx("war3mapImported\\Void\\VoidballMajor.mdl", x, y, 1.0)
    elseif id == 'AVd4' then
        set c = GetTriggerUnit()
        set x = GetSpellTargetX()
        set y = GetSpellTargetY()
        call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", x, y, 2.0)
        call VD_Blast(c, x, y, 400.0, 600.0 + SS_Bonus(c, 2.0), 1.5, 0, "war3mapImported\\Void\\VoidballMajor.mdl")
    endif
    set c = null
    set t = null
    set p = null
    return false
endfunction

// Gate Walker: the channel ran its 1.5 s
function VD_OnFinish takes nothing returns boolean
    local unit c
    local unit g
    local real a
    if GetSpellAbilityId() != 'AVgw' then
        return false
    endif
    set c = GetTriggerUnit()
    set g = LoadUnitHandle(VD_HT, GetHandleId(c), 5)
    call RemoveSavedHandle(VD_HT, GetHandleId(c), 5)
    if VD_Alive(g) and GetOwningPlayer(g) == GetOwningPlayer(c) then
        call VD_Fx(VD_Tele(GetOwningPlayer(c), "Caster"), GetUnitX(c), GetUnitY(c), 1.6)
        set a = GetRandomReal(0.0, 2.0 * bj_PI)
        call SetUnitPosition(c, GetUnitX(g) + 180.0 * Cos(a), GetUnitY(g) + 180.0 * Sin(a))
        call VD_Fx(VD_Tele(GetOwningPlayer(c), "Target"), GetUnitX(c), GetUnitY(c), 1.6)
        call VD_Log(GetUnitName(c) + " walked to a gate")
    endif
    set c = null
    set g = null
    return false
endfunction

function VD_OnDeath takes nothing returns boolean
    local unit u = GetTriggerUnit()
    if VD_IsGate(u) then
        call VD_Unlink(u)
    endif
    set u = null
    return false
endfunction

function VD_OnBuilt takes nothing returns boolean
    local unit u = GetTriggerUnit()
    if GetTriggerEventId() == EVENT_PLAYER_UNIT_TRAIN_FINISH then
        set u = GetTrainedUnit()
    elseif GetTriggerEventId() == EVENT_PLAYER_UNIT_CONSTRUCT_FINISH then
        set u = GetConstructedStructure()
    endif
    if GetUnitTypeId(u) == 'uV02' then
        call GroupAddUnit(VD_Voidlings, u)
    elseif VD_IsGate(u) then
        call SaveBoolean(VD_HT, GetHandleId(u), 8, true)
        call VD_WatchGate(u)
    endif
    set u = null
    return false
endfunction

//---------------------------------------------------------------------------  town halls for the melee rules
// Blizzard.j counts only the four stock town halls (MeleeGetAllyKeyStructureCount), so a Void player with a hall was
// "crippled" and revealed.  These are copies of the melee victory / defeat functions with the Void halls counted.
function VDM_HallFilter takes nothing returns boolean
    local unit u = GetFilterUnit()
    local integer t = GetUnitTypeId(u)
    if u != VDM_Skip and (t == 'uV20' or t == 'uV21' or t == 'uV22') and GetWidgetLife(u) > 0.405 then
        set VDM_N = VDM_N + 1
    endif
    set u = null
    return false
endfunction

function VDM_KeyCount takes player whichPlayer returns integer
    local integer i = 0
    local player q
    local integer n = 0
    loop
        set q = Player(i)
        if PlayersAreCoAllied(whichPlayer, q) then
            set n = n + GetPlayerTypedUnitCount(q, "townhall", true, true)
            set n = n + GetPlayerTypedUnitCount(q, "greathall", true, true)
            set n = n + GetPlayerTypedUnitCount(q, "treeoflife", true, true)
            set n = n + GetPlayerTypedUnitCount(q, "necropolis", true, true)
            if VD_Is[i] then
                set VDM_N = 0
                call GroupEnumUnitsOfPlayer(VDM_G, q, Filter(function VDM_HallFilter))
                set n = n + VDM_N
            endif
        endif
        set i = i + 1
        exitwhen i == bj_MAX_PLAYERS
    endloop
    set q = null
    return n
endfunction

function VDM_IsCrippled takes player whichPlayer returns boolean
    return MeleeGetAllyStructureCount(whichPlayer) > 0 and VDM_KeyCount(whichPlayer) <= 0
endfunction

function VDM_CheckCrippled takes nothing returns nothing
    local integer i
    local player p
    local boolean now
    if bj_finishSoonAllExposed then
        return
    endif
    set i = 0
    loop
        set p = Player(i)
        set now = VDM_IsCrippled(p)
        if not bj_playerIsCrippled[i] and now then
            set bj_playerIsCrippled[i] = true
            call TimerStart(bj_crippledTimer[i], bj_MELEE_CRIPPLE_TIMEOUT, false, function MeleeCrippledPlayerTimeout)
            if GetLocalPlayer() == p then
                call TimerDialogDisplay(bj_crippledTimerWindows[i], true)
                call DisplayTimedTextToPlayer(p, 0, 0, bj_MELEE_CRIPPLE_MSG_DURATION, MeleeGetCrippledWarningMessage(p))
            endif
        elseif bj_playerIsCrippled[i] and not now then
            set bj_playerIsCrippled[i] = false
            call PauseTimer(bj_crippledTimer[i])
            if GetLocalPlayer() == p then
                call TimerDialogDisplay(bj_crippledTimerWindows[i], false)
                if MeleeGetAllyStructureCount(p) > 0 then
                    if bj_playerIsExposed[i] then
                        call DisplayTimedTextToPlayer(p, 0, 0, bj_MELEE_CRIPPLE_MSG_DURATION, GetLocalizedString("CRIPPLE_UNREVEALED"))
                    else
                        call DisplayTimedTextToPlayer(p, 0, 0, bj_MELEE_CRIPPLE_MSG_DURATION, GetLocalizedString("CRIPPLE_UNCRIPPLED"))
                    endif
                endif
            endif
            call MeleeExposePlayer(p, false)
        endif
        set i = i + 1
        exitwhen i == bj_MAX_PLAYERS
    endloop
    set p = null
endfunction

function VDM_CheckLostUnit takes unit lostUnit returns nothing
    if GetPlayerStructureCount(GetOwningPlayer(lostUnit), true) <= 0 then
        call MeleeCheckForLosersAndVictors()
    endif
    call VDM_CheckCrippled()
endfunction

function VDM_OnCancel takes nothing returns nothing
    set VDM_Skip = GetCancelledStructure()
    call VDM_CheckLostUnit(VDM_Skip)
    set VDM_Skip = null
endfunction

function VDM_OnDeath takes nothing returns nothing
    if IsUnitType(GetDyingUnit(), UNIT_TYPE_STRUCTURE) then
        call VDM_CheckLostUnit(GetDyingUnit())
    endif
endfunction

function VDM_OnConstructStart takes nothing returns nothing
    if bj_playerIsCrippled[GetPlayerId(GetOwningPlayer(GetConstructingStructure()))] then
        call VDM_CheckCrippled()
    endif
endfunction

function VDM_OnAllianceChange takes nothing returns nothing
    call MeleeCheckForLosersAndVictors()
    call VDM_CheckCrippled()
endfunction

// MeleeInitVictoryDefeat (Blizzard.j 1.31) with the VDM_ checks above; defeat / leave / tournament stay Blizzard's
function VDM_InitVictoryDefeat takes nothing returns nothing
    local trigger trig
    local integer index
    local player indexPlayer
    set bj_finishSoonTimerDialog = CreateTimerDialog(null)
    set trig = CreateTrigger()
    call TriggerRegisterGameEvent(trig, EVENT_GAME_TOURNAMENT_FINISH_SOON)
    call TriggerAddAction(trig, function MeleeTriggerTournamentFinishSoon)
    set trig = CreateTrigger()
    call TriggerRegisterGameEvent(trig, EVENT_GAME_TOURNAMENT_FINISH_NOW)
    call TriggerAddAction(trig, function MeleeTriggerTournamentFinishNow)
    set index = 0
    loop
        set indexPlayer = Player(index)
        if GetPlayerSlotState(indexPlayer) == PLAYER_SLOT_STATE_PLAYING then
            set bj_meleeDefeated[index] = false
            set bj_meleeVictoried[index] = false
            set bj_playerIsCrippled[index] = false
            set bj_playerIsExposed[index] = false
            set bj_crippledTimer[index] = CreateTimer()
            set bj_crippledTimerWindows[index] = CreateTimerDialog(bj_crippledTimer[index])
            call TimerDialogSetTitle(bj_crippledTimerWindows[index], MeleeGetCrippledTimerMessage(indexPlayer))
            set trig = CreateTrigger()
            call TriggerRegisterPlayerUnitEvent(trig, indexPlayer, EVENT_PLAYER_UNIT_CONSTRUCT_CANCEL, null)
            call TriggerAddAction(trig, function VDM_OnCancel)
            set trig = CreateTrigger()
            call TriggerRegisterPlayerUnitEvent(trig, indexPlayer, EVENT_PLAYER_UNIT_DEATH, null)
            call TriggerAddAction(trig, function VDM_OnDeath)
            set trig = CreateTrigger()
            call TriggerRegisterPlayerUnitEvent(trig, indexPlayer, EVENT_PLAYER_UNIT_CONSTRUCT_START, null)
            call TriggerAddAction(trig, function VDM_OnConstructStart)
            set trig = CreateTrigger()
            call TriggerRegisterPlayerEvent(trig, indexPlayer, EVENT_PLAYER_DEFEAT)
            call TriggerAddAction(trig, function MeleeTriggerActionPlayerDefeated)
            set trig = CreateTrigger()
            call TriggerRegisterPlayerEvent(trig, indexPlayer, EVENT_PLAYER_LEAVE)
            call TriggerAddAction(trig, function MeleeTriggerActionPlayerLeft)
            set trig = CreateTrigger()
            call TriggerRegisterPlayerAllianceChange(trig, indexPlayer, ALLIANCE_PASSIVE)
            call TriggerRegisterPlayerStateEvent(trig, indexPlayer, PLAYER_STATE_ALLIED_VICTORY, EQUAL, 1)
            call TriggerAddAction(trig, function VDM_OnAllianceChange)
        else
            set bj_meleeDefeated[index] = true
            set bj_meleeVictoried[index] = false
            if IsPlayerObserver(indexPlayer) then
                set trig = CreateTrigger()
                call TriggerRegisterPlayerEvent(trig, indexPlayer, EVENT_PLAYER_LEAVE)
                call TriggerAddAction(trig, function MeleeTriggerActionPlayerLeft)
            endif
        endif
        set index = index + 1
        exitwhen index == bj_MAX_PLAYERS
    endloop
    call TimerStart(CreateTimer(), 2.0, false, function VDM_OnAllianceChange)
    set trig = null
    set indexPlayer = null
endfunction

//---------------------------------------------------------------------------  the clock
function VD_Tick takes nothing returns nothing
    local integer i
    set VD_Now = VD_Now + 0.1
    set VD_Ticks = VD_Ticks + 1
    call ForGroup(VD_Walkers, function VD_WalkerEach)
    if FirstOfGroup(VD_Homing) != null then
        call ForGroup(VD_Homing, function VD_HomeEach)
        call GroupClear(VD_Homing)
    endif
    if ModuloInteger(VD_Ticks, 5) == 0 then
        call ForGroup(VD_Voidlings, function VD_VoidlingEach)
    endif
    set i = 0
    loop
        exitwhen i >= VD_FxN
        if VD_FxT[i] <= VD_Now then
            call DestroyEffect(VD_FxE[i])
            set VD_FxN = VD_FxN - 1
            set VD_FxE[i] = VD_FxE[VD_FxN]
            set VD_FxT[i] = VD_FxT[VD_FxN]
            set VD_FxE[VD_FxN] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= VD_BlN
        if VD_BlT[i] <= VD_Now then
            if VD_Alive(VD_BlC[i]) then
                call BZ_Blast(VD_BlC[i], VD_BlX[i], VD_BlY[i], VD_BlR[i], VD_BlD[i], VD_BlS[i], 3.0, null)
            endif
            call DestroyEffect(AddSpecialEffect(VD_BlFx[i], VD_BlX[i], VD_BlY[i]))
            set VD_BlN = VD_BlN - 1
            set VD_BlC[i] = VD_BlC[VD_BlN]
            set VD_BlX[i] = VD_BlX[VD_BlN]
            set VD_BlY[i] = VD_BlY[VD_BlN]
            set VD_BlR[i] = VD_BlR[VD_BlN]
            set VD_BlD[i] = VD_BlD[VD_BlN]
            set VD_BlT[i] = VD_BlT[VD_BlN]
            set VD_BlS[i] = VD_BlS[VD_BlN]
            set VD_BlFx[i] = VD_BlFx[VD_BlN]
            set VD_BlC[VD_BlN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

function VD_Init takes nothing returns nothing
    local trigger t
    set VD_OrdHarvest = OrderId("harvest")
    set VD_OrdReturn = OrderId("returnresources")
    set VD_OrdSmart = OrderId("smart")
    set VD_OrdStop = OrderId("stop")
    set VD_OrdResume = OrderId("resumeharvesting")
    set VD_OrdHold = OrderId("holdposition")
    set VD_Rect = Rect(0.0, 0.0, 1.0, 1.0)
    set VD_TreeDie = CreateTrigger()
    call TriggerAddCondition(VD_TreeDie, Condition(function VD_OnTreeDeath))
    set VD_GateHit = CreateTrigger()
    call TriggerAddCondition(VD_GateHit, Condition(function VD_OnGateHit))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function VD_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_FINISH)
    call TriggerAddCondition(t, Condition(function VD_OnFinish))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_TARGET_ORDER)
    call TriggerAddCondition(t, Condition(function VD_OnOrder))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_TARGET_ORDER)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_POINT_ORDER)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(t, Condition(function VD_OnVoidlingOrder))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(t, Condition(function VD_OnDeath))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_FINISH)
    call TriggerAddCondition(t, Condition(function VD_OnBuilt))
    call TimerStart(CreateTimer(), 0.1, true, function VD_Tick)
    set t = null
endfunction
