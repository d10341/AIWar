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
//  * THE BEASTS (Voidling, Rift Witch, Drake, Terror, Golem, Thrasher, Nether Dragon, Hydra) eat what dies near them, grow
//    through three stages, merge two into one, starve; the Great Rift lets one of them become a Manifestation of the Void.
//    Numbers: vd_data.py (code() puts them in place of the marks). Runs only once somebody plays the Void (VD_Go)
//  * units of a building whose rally point is a gate far away step out of that gate at once (VD_StepOut)
//  * VDM_InitVictoryDefeat replaces MeleeInitVictoryDefeat: the same rules, but a Void hall counts as a town hall,
//    so a Void player with a hall is not "crippled" and revealed
//===========================================================================

function VD_Log takes string s returns nothing
    if VD_LogN >= 900 then
        set VD_LogN = 0
    endif
    // (a line of the log file may not be longer than 259 letters)
    if StringLength(s) > 230 then
        set s = SubString(s, 0, 230)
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
    call VD_Log("(to P" + I2S(GetPlayerId(p)) + ") " + s)
endfunction

// an order or a spell that is refused: in the colour and with the sound of the game's own errors
function VD_Err takes player p, string s returns nothing
    if VD_ErrSnd == null then
        set VD_ErrSnd = CreateSoundFromLabel("InterfaceError", false, false, false, 10, 10)
    endif
    if GetLocalPlayer() == p then
        call DisplayTimedTextToPlayer(p, 0.0, 0.0, 7.0, "|cffffcc00" + s + "|r")
        call StartSound(VD_ErrSnd)
    endif
    call VD_Log("(refused to P" + I2S(GetPlayerId(p)) + ") " + s)
endfunction

function VD_IsGate takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return id == 'uV28' or id == 'uV22' or id == 'uV12' or id == 'uV15'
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
            call ExecuteFunc("VD_Go")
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
    if GetUnitTypeId(a) != 'uV12' and GetUnitTypeId(a) != 'uV15' then
        call SaveEffectHandle(VD_HT, GetHandleId(a), 6, AddSpecialEffect(VD_Tele(GetOwningPlayer(a), "To"), GetUnitX(a), GetUnitY(a)))
    endif
    if GetUnitTypeId(b) != 'uV12' and GetUnitTypeId(b) != 'uV15' then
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
        call VD_Err(p, "This gate is not linked to another.")
        set b = null
        set p = null
        return
    endif
    if VD_Now - LoadReal(VD_HT, GetHandleId(g), 1) < 3.0 or VD_Now - LoadReal(VD_HT, GetHandleId(b), 1) < 3.0 then
        call VD_Err(p, "The gate is under attack - no one can pass for 3 seconds.")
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

//---------------------------------------------------------------------------  things seen for a moment
function VD_Z takes real x, real y returns real
    call MoveLocation(VD_Loc, x, y)
    return GetLocationZ(VD_Loc)
endfunction

// a purple beam from (x, y) to (x2, y2), z and z2 over the ground, for dur seconds
function VD_Bolt takes string kind, real x, real y, real z, real x2, real y2, real z2, real dur returns nothing
    if VD_LiN >= 60 then
        return
    endif
    set VD_LiL[VD_LiN] = AddLightningEx(kind, true, x, y, VD_Z(x, y) + z, x2, y2, VD_Z(x2, y2) + z2)
    call SetLightningColor(VD_LiL[VD_LiN], 0.7, 0.3, 1.0, 1.0)
    set VD_LiT[VD_LiN] = VD_Now + dur
    set VD_LiN = VD_LiN + 1
endfunction

// an effect on a unit, for dur seconds
function VD_FxOn takes string path, unit u, string point, real scale, real dur returns nothing
    if VD_FxN < 200 then
        set VD_FxE[VD_FxN] = AddSpecialEffectTarget(path, u, point)
        if scale != 1.0 then
            call BlzSetSpecialEffectScale(VD_FxE[VD_FxN], scale)
        endif
        set VD_FxT[VD_FxN] = VD_Now + dur
        set VD_FxN = VD_FxN + 1
    endif
endfunction

// a word that rises over a unit, seen by its owner
function VD_Tag takes unit u, string s, real size returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, size)
    call SetTextTagPos(t, GetUnitX(u) - 20.0, GetUnitY(u), 90.0 + GetUnitFlyHeight(u))
    call SetTextTagColor(t, 195, 130, 255, 255)
    call SetTextTagVelocity(t, 0.0, 0.04)
    call SetTextTagVisibility(t, GetLocalPlayer() == GetOwningPlayer(u))
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 1.6)
    call SetTextTagFadepoint(t, 0.9)
    set t = null
endfunction

// a spell that found nothing to do: its mana comes back and its cooldown ends (a moment later: the game starts it after this)
function VD_Refund takes unit c, integer abil, real mana, string why returns nothing
    call VD_Err(GetOwningPlayer(c), why)
    if VD_CdN < 50 then
        set VD_CdU[VD_CdN] = c
        set VD_CdA[VD_CdN] = abil
        set VD_CdM[VD_CdN] = mana
        set VD_CdN = VD_CdN + 1
    endif
endfunction

//---------------------------------------------------------------------------  what pulls: black holes, tears in the world
// u may be moved to (x, y). The map knows its cliffs and its water, but not the trees and buildings on it: those stop an item, so one
// that nobody ever sees is laid there
function VD_Open takes unit u, real x, real y returns boolean
    if not RectContainsCoords(bj_mapInitialPlayableArea, x, y) then
        return false
    elseif IsUnitType(u, UNIT_TYPE_FLYING) then
        return true
    elseif IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        return false
    endif
    if VD_Probe == null then
        set VD_Probe = CreateItem('wolg', x, y)
    endif
    call SetItemPosition(VD_Probe, x, y)
    set x = x - GetItemX(VD_Probe)
    set y = y - GetItemY(VD_Probe)
    call SetItemVisible(VD_Probe, false)
    return x * x + y * y < 400.0
endfunction

// u is drawn towards (x, y); it keeps its orders and is not drawn over what cannot be walked on
function VD_Drag takes unit u, real x, real y, real step returns nothing
    local real dx = x - GetUnitX(u)
    local real dy = y - GetUnitY(u)
    local real d = SquareRoot(dx * dx + dy * dy)
    if d < 40.0 then
        return
    endif
    set step = RMinBJ(step, d - 30.0)
    set dx = GetUnitX(u) + dx / d * step
    set dy = GetUnitY(u) + dy / d * step
    if VD_Open(u, dx, dy) then
        call SetUnitX(u, dx)
        call SetUnitY(u, dy)
    endif
endfunction

function VD_QuickTick takes nothing returns nothing
    local integer i = 0
    local unit u
    local player p
    loop
        exitwhen i >= VD_PuN
        if VD_Alive(VD_PuU[i]) then
            call VD_Drag(VD_PuU[i], VD_PuX[i], VD_PuY[i], RMinBJ(16.0, VD_PuL[i]))
        endif
        set VD_PuL[i] = VD_PuL[i] - 16.0
        if VD_PuL[i] <= 0.0 then
            set VD_PuN = VD_PuN - 1
            set VD_PuU[i] = VD_PuU[VD_PuN]
            set VD_PuX[i] = VD_PuX[VD_PuN]
            set VD_PuY[i] = VD_PuY[VD_PuN]
            set VD_PuL[i] = VD_PuL[VD_PuN]
            set VD_PuU[VD_PuN] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= VD_HoN
        if VD_Now >= VD_HoT[i] then
            call DestroyEffect(VD_HoE[i])
            call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", VD_HoX[i], VD_HoY[i], 1.5)
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMajor.mdl", VD_HoX[i], VD_HoY[i]))
            call BZ_Blast(VD_HoU[i], VD_HoX[i], VD_HoY[i], VD_HoA[i], VD_HoD[i], 0, 0.0, null)
            set VD_HoN = VD_HoN - 1
            set VD_HoU[i] = VD_HoU[VD_HoN]
            set VD_HoX[i] = VD_HoX[VD_HoN]
            set VD_HoY[i] = VD_HoY[VD_HoN]
            set VD_HoT[i] = VD_HoT[VD_HoN]
            set VD_HoR[i] = VD_HoR[VD_HoN]
            set VD_HoP[i] = VD_HoP[VD_HoN]
            set VD_HoA[i] = VD_HoA[VD_HoN]
            set VD_HoD[i] = VD_HoD[VD_HoN]
            set VD_HoE[i] = VD_HoE[VD_HoN]
            set VD_HoU[VD_HoN] = null
            set VD_HoE[VD_HoN] = null
        else
            set p = GetOwningPlayer(VD_HoU[i])
            call GroupEnumUnitsInRange(VD_G, VD_HoX[i], VD_HoY[i], VD_HoR[i], null)
            loop
                set u = FirstOfGroup(VD_G)
                exitwhen u == null
                call GroupRemoveUnit(VD_G, u)
                if BZ_Foe(u, p) then
                    call VD_Drag(u, VD_HoX[i], VD_HoY[i], VD_HoP[i])
                endif
            endloop
            set i = i + 1
        endif
    endloop
    if VD_PuN == 0 and VD_HoN == 0 then
        call PauseTimer(VD_Quick)
        set VD_QuickOn = false
    endif
    set p = null
endfunction

function VD_QuickGo takes nothing returns nothing
    if not VD_QuickOn then
        set VD_QuickOn = true
        call TimerStart(VD_Quick, 0.04, true, function VD_QuickTick)
    endif
endfunction

function VD_Throw takes unit u, real x, real y, real len returns nothing
    if VD_PuN < 200 then
        set VD_PuU[VD_PuN] = u
        set VD_PuX[VD_PuN] = x
        set VD_PuY[VD_PuN] = y
        set VD_PuL[VD_PuN] = len
        set VD_PuN = VD_PuN + 1
        call VD_QuickGo()
    endif
endfunction

// a black hole of p at (x, y): for dur seconds it draws the enemies within r in (pull a second), then it bursts: d damage within a
function VD_Hole takes player p, real x, real y, real dur, real r, real pull, real a, real d returns nothing
    if VD_HoN >= 20 then
        return
    endif
    set VD_HoU[VD_HoN] = CreateUnit(p, 'h0I0', x, y, 0.0)
    call UnitApplyTimedLife(VD_HoU[VD_HoN], 'BTLF', dur + 2.0)
    set VD_HoX[VD_HoN] = x
    set VD_HoY[VD_HoN] = y
    set VD_HoT[VD_HoN] = VD_Now + dur
    set VD_HoR[VD_HoN] = r
    set VD_HoP[VD_HoN] = pull * 0.04
    set VD_HoA[VD_HoN] = a
    set VD_HoD[VD_HoN] = d
    set VD_HoE[VD_HoN] = AddSpecialEffect("war3mapImported\\KX\\BlackHoleSpell.mdl", x, y)
    call BlzSetSpecialEffectScale(VD_HoE[VD_HoN], r / 350.0)
    call BlzSetSpecialEffectZ(VD_HoE[VD_HoN], VD_Z(x, y) + 90.0)
    set VD_HoN = VD_HoN + 1
    call VD_QuickGo()
endfunction

// the breath of a Nether Dragon leaves a tear in the world: d damage each half second to the enemies in it
function VD_Tear takes unit c, real x, real y, real d returns nothing
    if VD_ZoN < 60 then
        set VD_ZoU[VD_ZoN] = c
        set VD_ZoX[VD_ZoN] = x
        set VD_ZoY[VD_ZoN] = y
        set VD_ZoT[VD_ZoN] = VD_Now + @TEAR_T@
        set VD_ZoD[VD_ZoN] = d
        set VD_ZoN = VD_ZoN + 1
        if VD_FxN < 200 then
            set VD_FxE[VD_FxN] = AddSpecialEffect(VD_Tele(GetOwningPlayer(c), "To"), x, y)
            call BlzSetSpecialEffectScale(VD_FxE[VD_FxN], 0.7)
            set VD_FxT[VD_FxN] = VD_Now + @TEAR_T@
            set VD_FxN = VD_FxN + 1
        endif
    endif
endfunction

function VD_Tears takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= VD_ZoN
        if VD_Now >= VD_ZoT[i] or not VD_Alive(VD_ZoU[i]) then
            set VD_ZoN = VD_ZoN - 1
            set VD_ZoU[i] = VD_ZoU[VD_ZoN]
            set VD_ZoX[i] = VD_ZoX[VD_ZoN]
            set VD_ZoY[i] = VD_ZoY[VD_ZoN]
            set VD_ZoT[i] = VD_ZoT[VD_ZoN]
            set VD_ZoD[i] = VD_ZoD[VD_ZoN]
            set VD_ZoU[VD_ZoN] = null
        else
            call BZ_Blast(VD_ZoU[i], VD_ZoX[i], VD_ZoY[i], @TEAR_R@, VD_ZoD[i], 0, 0.0, null)
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  the beasts: they eat, grow, merge and starve
// VD_Be*: U the unit, K its kind (vd_data.BEASTS), S its stage 1..3, M the food it has eaten, H the seconds until it starves
// (full grown), T the end of its time as a Manifestation (0: none), F its next tear, Q until when its bar is left alone.
// VD_HT: 20 number in this list + 1, 25 a Rift Witch marked it until, 26 / 27 marked for Collapse until / by which player + 1
function VD_Kind takes integer t returns integer
    if t < 'uV02' or t > 'uV13' then
        return 0
    elseif t <= 'uV05' then
        return t - 'uV02' + 1
    elseif t == 'uV08' then
        return 5
    elseif t == 'uV09' then
        return 6
    elseif t == 'uV10' then
        return 7
    elseif t == 'uV13' then
        return 8
    endif
    return 0
endfunction

function VD_Beast takes unit u returns integer
    return LoadInteger(VD_HT, GetHandleId(u), 20) - 1
endfunction

function VD_Life takes integer s returns real
    if s == 2 then
        return @LIFE2@
    elseif s == 3 then
        return @LIFE3@
    endif
    return 1.0
endfunction

function VD_Might takes integer s returns real
    if s == 2 then
        return @HIT2@
    elseif s == 3 then
        return @HIT3@
    endif
    return 1.0
endfunction

// the food a beast of kind k must have eaten to grow out of stage s
function VD_Need takes integer k, integer s returns real
    if s == 1 then
        return @NEED2@ * VD_KF[k]
    endif
    return @NEED3@ * VD_KF[k]
endfunction

// the mana bar shows what a beast has eaten; full grown, the seconds until it starves. A friend's Moon Well may have filled
// it: then it is left alone for ten seconds, or the well would run dry on it
function VD_Bar takes integer i, boolean now returns nothing
    local integer m = @HUNGER@
    local real v = VD_BeH[i]
    if VD_BeT[i] > 0.0 then
        set m = @MANIFEST@
        set v = VD_BeT[i] - VD_Now
    elseif VD_BeS[i] < 3 then
        set m = R2I(VD_Need(VD_BeK[i], VD_BeS[i]))
        set v = VD_BeM[i]
    endif
    if BlzGetUnitMaxMana(VD_BeU[i]) != m then
        call BlzSetUnitMaxMana(VD_BeU[i], m)
    endif
    if not now and GetUnitState(VD_BeU[i], UNIT_STATE_MANA) > v + 3.0 then
        if VD_BeQ[i] <= 0.0 then
            set VD_BeQ[i] = VD_Now + 10.0
        endif
        if VD_Now < VD_BeQ[i] then
            return
        endif
    endif
    set VD_BeQ[i] = 0.0
    call SetUnitState(VD_BeU[i], UNIT_STATE_MANA, RMaxBJ(0.0, v))
endfunction

function VD_SetStage takes integer i, integer s returns nothing
    local unit u = VD_BeU[i]
    local integer o = VD_BeS[i]
    local string name = GetObjectName(GetUnitTypeId(u))
    local real z = VD_KS[VD_BeK[i]] * (1.0 + @SIZE@ * I2R(s - 1))
    if s != o then
        set VD_BeS[i] = s
        call BZ_Scale(u, VD_Life(s) / VD_Life(o), VD_Might(s) / VD_Might(o), true, true)
        call SetUnitScale(u, z, z, z)
        call SetUnitAbilityLevel(u, 'AVs0' + VD_BeK[i], s)
        if s == 2 then
            set name = name + " II"
        elseif s == 3 then
            set name = name + " III"
            set VD_BeH[i] = I2R(@HUNGER@)
        endif
        call BlzSetUnitName(u, name)
        if s == 3 then
            call UnitRemoveAbility(u, 'AVmg')
        elseif GetUnitAbilityLevel(u, 'AVmg') == 0 then
            call UnitAddAbility(u, 'AVmg')
        endif
        if s > o then
            call VD_Fx(VD_Tele(GetOwningPlayer(u), "Target"), GetUnitX(u), GetUnitY(u), 1.6)
            call VD_Tag(u, name, 0.027)
        endif
    endif
    call VD_Bar(i, true)
    set u = null
endfunction

// the beast eats food worth d: it is sated, heals and, while it can still grow, grows
function VD_Eat takes integer i, real d, boolean grow returns nothing
    local integer k = VD_BeK[i]
    set VD_BeH[i] = I2R(@HUNGER@)
    call BZ_Heal(VD_BeU[i], @MEAL@ * d)
    if grow and VD_BeS[i] < 3 then
        set VD_BeM[i] = RMinBJ(VD_BeM[i] + d, VD_Need(k, 2))
        if VD_BeM[i] >= VD_Need(k, 2) then
            call VD_SetStage(i, 3)
            call VD_Log(GetUnitName(VD_BeU[i]) + ": grown by eating")
        elseif VD_BeS[i] == 1 and VD_BeM[i] >= VD_Need(k, 1) then
            call VD_SetStage(i, 2)
            call VD_Log(GetUnitName(VD_BeU[i]) + ": grown by eating")
        endif
    endif
    call VD_Bar(i, true)
endfunction

// a beast joins the list; it stays there until the game has forgotten it (it may be raised again)
function VD_BeastAdd takes unit u returns nothing
    local integer k = VD_Kind(GetUnitTypeId(u))
    if k == 0 or VD_BeN >= 3000 or IsUnitIllusion(u) or LoadInteger(VD_HT, GetHandleId(u), 20) > 0 then
        return
    endif
    set VD_BeU[VD_BeN] = u
    set VD_BeK[VD_BeN] = k
    set VD_BeS[VD_BeN] = 1
    set VD_BeM[VD_BeN] = 0.0
    set VD_BeH[VD_BeN] = I2R(@HUNGER@)
    set VD_BeT[VD_BeN] = 0.0
    set VD_BeF[VD_BeN] = 0.0
    set VD_BeQ[VD_BeN] = 0.0
    set VD_BeN = VD_BeN + 1
    call SaveInteger(VD_HT, GetHandleId(u), 20, VD_BeN)
    call VD_Bar(VD_BeN - 1, true)
endfunction

function VD_BeastDrop takes integer i returns nothing
    call RemoveSavedInteger(VD_HT, GetHandleId(VD_BeU[i]), 20)
    set VD_BeN = VD_BeN - 1
    if i < VD_BeN then
        set VD_BeU[i] = VD_BeU[VD_BeN]
        set VD_BeK[i] = VD_BeK[VD_BeN]
        set VD_BeS[i] = VD_BeS[VD_BeN]
        set VD_BeM[i] = VD_BeM[VD_BeN]
        set VD_BeH[i] = VD_BeH[VD_BeN]
        set VD_BeT[i] = VD_BeT[VD_BeN]
        set VD_BeF[i] = VD_BeF[VD_BeN]
        set VD_BeQ[i] = VD_BeQ[VD_BeN]
        call SaveInteger(VD_HT, GetHandleId(VD_BeU[i]), 20, i + 1)
    endif
    set VD_BeU[VD_BeN] = null
endfunction

// d has fallen: the nearest beast within reach swallows it. Enemies of the beast's player and creeps are worth their food (creeps
// half their level), one's own dead half of it; a fallen beast hands on half of what it had eaten. A full-grown beast is only
// sated and healed: the food goes on to the nearest one that can still grow
function VD_Feast takes unit d returns nothing
    local real x = GetUnitX(d)
    local real y = GetUnitY(d)
    local integer di = VD_Beast(d)
    local real food = RMaxBJ(I2R(GetFoodUsed(GetUnitTypeId(d))), 0.5 * I2R(GetUnitLevel(d) + 1))
    local real had = 0.0
    local real nd = 100000000.0
    local real sd = 100000000.0
    local real r
    local integer near = -1
    local integer small = -1
    local integer i
    local unit u
    local player p
    // (VD_Mine: Dimensius has swallowed it himself)
    if IsUnitType(d, UNIT_TYPE_HERO) or IsUnitType(d, UNIT_TYPE_STRUCTURE) or IsUnitType(d, UNIT_TYPE_SUMMONED) or IsUnitIllusion(d) or GetUnitAbilityLevel(d, 'Aloc') > 0 or d == VD_Mine then
        return
    endif
    if di >= 0 then
        set had = 0.5 * VD_BeM[di]
    endif
    call GroupEnumUnitsInRange(VD_G2, x, y, @REACH@, null)
    loop
        set u = FirstOfGroup(VD_G2)
        exitwhen u == null
        call GroupRemoveUnit(VD_G2, u)
        set i = VD_Beast(u)
        if i >= 0 and u != d and VD_Alive(u) and VD_BeT[i] <= 0.0 and (GetOwningPlayer(u) == GetOwningPlayer(d) or IsUnitEnemy(d, GetOwningPlayer(u))) then
            set r = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if r < nd then
                set nd = r
                set near = i
            endif
            if r < sd and VD_BeS[i] < 3 then
                set sd = r
                set small = i
            endif
        endif
    endloop
    if near < 0 then
        return
    endif
    set p = GetOwningPlayer(VD_BeU[near])
    if p == GetOwningPlayer(d) then
        set food = 0.5 * food + had
    else
        set food = food + had
        if LoadReal(VD_HT, GetHandleId(d), 25) > VD_Now then
            set food = 2.0 * food
        endif
    endif
    call VD_Bolt("DRAL", x, y, 30.0, GetUnitX(VD_BeU[near]), GetUnitY(VD_BeU[near]), 70.0 + GetUnitFlyHeight(VD_BeU[near]), 0.6)
    call VD_Tag(VD_BeU[near], "+" + I2S(R2I(food + 0.5)), 0.021)
    if small >= 0 and small != near and VD_BeS[near] == 3 and GetOwningPlayer(VD_BeU[small]) == p then
        call VD_Eat(small, food, true)
    endif
    call VD_Eat(near, food, true)
    // the greatest creeps are too big to be swallowed whole, and who rises again by himself (Reincarnation) does so
    if VD_CoN < 200 and GetUnitLevel(d) <= 10 and GetUnitAbilityLevel(d, 'ACrn') == 0 then
        set VD_CoU[VD_CoN] = d
        set VD_CoT[VD_CoN] = VD_Now + 0.9
        set VD_CoN = VD_CoN + 1
    endif
    set p = null
endfunction

function VD_Corpses takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= VD_CoN
        if VD_Now >= VD_CoT[i] then
            if GetUnitTypeId(VD_CoU[i]) != 0 and IsUnitType(VD_CoU[i], UNIT_TYPE_DEAD) then
                call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMinor.mdl", GetUnitX(VD_CoU[i]), GetUnitY(VD_CoU[i])))
                call RemoveUnit(VD_CoU[i])
            endif
            set VD_CoN = VD_CoN - 1
            set VD_CoU[i] = VD_CoU[VD_CoN]
            set VD_CoT[i] = VD_CoT[VD_CoN]
            set VD_CoU[VD_CoN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---- two of a kind become one
function VD_CanFuse takes integer a, integer b returns boolean
    return a != b and a >= 0 and b >= 0 and VD_BeK[a] == VD_BeK[b] and VD_BeS[a] == VD_BeS[b] and VD_BeS[a] < 3 and VD_BeT[b] <= 0.0 and GetOwningPlayer(VD_BeU[a]) == GetOwningPlayer(VD_BeU[b]) and VD_Alive(VD_BeU[a]) and VD_Alive(VD_BeU[b])
endfunction

// b goes into a: the next stage, the hit points of both, what both carried; the food of b is free again
function VD_Fuse takes integer a, integer b returns nothing
    local unit u = VD_BeU[a]
    local unit v = VD_BeU[b]
    local real life = GetWidgetLife(u) + GetWidgetLife(v)
    local real had = RMaxBJ(VD_BeM[a] + VD_BeM[b], VD_Need(VD_BeK[a], VD_BeS[a]))
    local integer i = 0
    local item it
    loop
        exitwhen i > 5
        set it = UnitItemInSlot(v, i)
        if it != null then
            call UnitRemoveItem(v, it)
            call UnitAddItem(u, it)
        endif
        set i = i + 1
    endloop
    call VD_Bolt("DRAL", GetUnitX(v), GetUnitY(v), 60.0, GetUnitX(u), GetUnitY(u), 60.0, 0.6)
    call VD_Fx(VD_Tele(GetOwningPlayer(u), "Caster"), GetUnitX(v), GetUnitY(v), 1.6)
    call RemoveUnit(v)
    set VD_BeM[a] = RMinBJ(had, VD_Need(VD_BeK[a], 2))
    call VD_SetStage(a, VD_BeS[a] + 1)
    call SetWidgetLife(u, RMinBJ(life, GetUnitState(u, UNIT_STATE_MAX_LIFE)))
    call VD_Log(GetUnitName(u) + ": two merged")
    set it = null
    set u = null
    set v = null
endfunction

// all that were told to merge in this moment: they pair off among themselves; one alone takes the nearest of its kind
function VD_Fusions takes nothing returns nothing
    local integer i = 0
    local integer j
    local integer a
    local integer b
    local integer best
    local integer same
    local real bd
    local real d
    local unit u
    loop
        exitwhen i >= VD_MgN
        set a = VD_Beast(VD_MgU[i])
        set VD_MgK[i] = 0
        if a >= 0 and VD_Alive(VD_MgU[i]) then
            set VD_MgK[i] = GetPlayerId(GetOwningPlayer(VD_MgU[i])) * 100 + VD_BeK[a] * 10 + VD_BeS[a]
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= VD_MgN
        set a = VD_Beast(VD_MgU[i])
        // (one that has just merged is of a higher stage than when the order came)
        if VD_MgK[i] > 0 and VD_Alive(VD_MgU[i]) and VD_BeS[a] == ModuloInteger(VD_MgK[i], 10) and VD_BeS[a] < 3 then
            set best = -1
            set bd = 600.0 * 600.0
            set same = 0
            set j = 0
            loop
                exitwhen j >= VD_MgN
                if j != i and VD_MgK[j] == VD_MgK[i] then
                    set same = same + 1
                    set b = VD_Beast(VD_MgU[j])
                    if j > i and VD_CanFuse(a, b) then
                        set d = (GetUnitX(VD_MgU[j]) - GetUnitX(VD_MgU[i])) * (GetUnitX(VD_MgU[j]) - GetUnitX(VD_MgU[i])) + (GetUnitY(VD_MgU[j]) - GetUnitY(VD_MgU[i])) * (GetUnitY(VD_MgU[j]) - GetUnitY(VD_MgU[i]))
                        if d < bd then
                            set bd = d
                            set best = b
                        endif
                    endif
                endif
                set j = j + 1
            endloop
            if best < 0 and same == 0 then
                call GroupEnumUnitsInRange(VD_G2, GetUnitX(VD_MgU[i]), GetUnitY(VD_MgU[i]), 600.0, null)
                loop
                    set u = FirstOfGroup(VD_G2)
                    exitwhen u == null
                    call GroupRemoveUnit(VD_G2, u)
                    set b = VD_Beast(u)
                    if VD_CanFuse(a, b) then
                        set d = (GetUnitX(u) - GetUnitX(VD_MgU[i])) * (GetUnitX(u) - GetUnitX(VD_MgU[i])) + (GetUnitY(u) - GetUnitY(VD_MgU[i])) * (GetUnitY(u) - GetUnitY(VD_MgU[i]))
                        if d < bd then
                            set bd = d
                            set best = b
                        endif
                    endif
                endloop
                if best < 0 then
                    call VD_Err(GetOwningPlayer(VD_MgU[i]), "Merge needs another " + GetUnitName(VD_MgU[i]) + " of yours within 600.")
                endif
            endif
            if best >= 0 then
                call VD_Fuse(a, best)
            endif
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= VD_MgN
        set VD_MgU[i] = null
        set i = i + 1
    endloop
    set VD_MgN = 0
endfunction

//---- the Great Rift lets the Void itself walk in one of its beasts
function VD_Manifest takes integer i returns nothing
    local unit u = VD_BeU[i]
    local real z = VD_KS[VD_BeK[i]] * (1.0 + 2.0 * @SIZE@) * 1.7
    set VD_BeT[i] = VD_Now + I2R(@MANIFEST@)
    call BZ_Scale(u, @GOD_LIFE@, @GOD_HIT@, true, true)
    call SetWidgetLife(u, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    call SetUnitScale(u, z, z, z)
    call BlzSetUnitName(u, "Manifestation of the Void")
    call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", GetUnitX(u), GetUnitY(u), 2.0)
    call VD_Fx(VD_Tele(GetOwningPlayer(u), "Target"), GetUnitX(u), GetUnitY(u), 1.6)
    call VD_Tag(u, "Manifestation of the Void", 0.032)
    if GetLocalPlayer() == GetOwningPlayer(u) then
        call PingMinimap(GetUnitX(u), GetUnitY(u), 4.0)
    endif
    call VD_Bar(i, true)
    call VD_Log(GetPlayerName(GetOwningPlayer(u)) + ": a Manifestation walks")
    set u = null
endfunction

// its time is over, or it was slain: it falls in on itself
function VD_Implode takes integer i returns nothing
    local unit u = VD_BeU[i]
    set VD_BeT[i] = 0.0
    call VD_Hole(GetOwningPlayer(u), GetUnitX(u), GetUnitY(u), 3.0, 700.0, 230.0, 450.0, @GOD_BLAST@)
    if VD_Alive(u) then
        call VD_Fx(VD_Tele(GetOwningPlayer(u), "Caster"), GetUnitX(u), GetUnitY(u), 1.6)
        call RemoveUnit(u)
    elseif VD_CoN < 200 then
        set VD_CoU[VD_CoN] = u
        set VD_CoT[VD_CoN] = VD_Now + 0.6
        set VD_CoN = VD_CoN + 1
    endif
    set u = null
endfunction

// once a second for every beast: hunger, the bar
function VD_BeastStep takes integer i returns nothing
    if VD_BeT[i] > 0.0 then
        if VD_Now >= VD_BeT[i] then
            call VD_Implode(i)
            return
        endif
    elseif VD_BeS[i] == 3 then
        if IsPointBlighted(GetUnitX(VD_BeU[i]), GetUnitY(VD_BeU[i])) then
            set VD_BeH[i] = I2R(@HUNGER@)
        else
            set VD_BeH[i] = VD_BeH[i] - 1.0
            if VD_BeH[i] <= 0.0 then
                set VD_BeM[i] = 0.5 * (VD_Need(VD_BeK[i], 1) + VD_Need(VD_BeK[i], 2))
                call VD_SetStage(i, 2)
                call VD_Tag(VD_BeU[i], "starving", 0.024)
                call VD_Log(GetUnitName(VD_BeU[i]) + ": starved out of stage III")
            endif
        endif
    endif
    call VD_Bar(i, false)
endfunction

function VD_Beasts takes nothing returns nothing
    local integer n = (VD_BeN + 9) / 10
    loop
        exitwhen n <= 0 or VD_BeN == 0
        if VD_BeI >= VD_BeN then
            set VD_BeI = 0
        endif
        if GetUnitTypeId(VD_BeU[VD_BeI]) == 0 then
            call VD_BeastDrop(VD_BeI)
        else
            if VD_Alive(VD_BeU[VD_BeI]) then
                call VD_BeastStep(VD_BeI)
            endif
            set VD_BeI = VD_BeI + 1
        endif
        set n = n - 1
    endloop
endfunction

// Azeroth and Dimensius do things by walking (vd_heroes.j VD_HeroesWalk): they are listed here
function VD_HeroAdd takes unit u returns nothing
    if VD_HrN < 100 and not LoadBoolean(VD_HT, GetHandleId(u), 37) then
        call SaveBoolean(VD_HT, GetHandleId(u), 37, true)
        set VD_HrU[VD_HrN] = u
        set VD_HrN = VD_HrN + 1
    endif
endfunction

// beasts that no building trained (made by script, taken over)
function VD_Sweep takes player p returns nothing
    local unit u
    call GroupEnumUnitsOfPlayer(VD_G, p, null)
    loop
        set u = FirstOfGroup(VD_G)
        exitwhen u == null
        call GroupRemoveUnit(VD_G, u)
        if VD_Kind(GetUnitTypeId(u)) > 0 and VD_Alive(u) then
            call VD_BeastAdd(u)
        elseif (GetUnitTypeId(u) == 'HV03' or GetUnitTypeId(u) == 'HV04') and not IsUnitIllusion(u) then
            call VD_HeroAdd(u)
        endif
    endloop
endfunction

//---- a building whose rally point is a gate far away: its units step out there at once (a near gate is walked to, and through)
function VD_StepOut takes unit b, unit u returns nothing
    local unit g = GetUnitRallyUnit(b)
    if g != null and g != b and VD_RaN < 60 and (GetUnitTypeId(g) == 'uV28' or GetUnitTypeId(g) == 'uV22') then
        if VD_Alive(g) and VD_Built(g) and IsUnitAlly(u, GetOwningPlayer(g)) and not IsUnitInRange(b, g, 1500.0) then
            set VD_RaU[VD_RaN] = u
            set VD_RaG[VD_RaN] = g
            set VD_RaN = VD_RaN + 1
        endif
    endif
    set g = null
endfunction

function VD_StepsOut takes nothing returns nothing
    local unit u
    local unit g
    local real a
    loop
        exitwhen VD_RaN == 0
        set VD_RaN = VD_RaN - 1
        set u = VD_RaU[VD_RaN]
        set g = VD_RaG[VD_RaN]
        if VD_Alive(u) and VD_Alive(g) then
            if VD_Now - LoadReal(VD_HT, GetHandleId(g), 1) < 3.0 then
                call VD_Say(GetOwningPlayer(u), "The gate is under attack - your new units must walk.")
            else
                call GroupRemoveUnit(VD_Walkers, u)
                call RemoveSavedHandle(VD_HT, GetHandleId(u), 2)
                call SaveReal(VD_HT, GetHandleId(u), 3, VD_Now)
                set a = GetRandomReal(0.0, 2.0 * bj_PI)
                call SetUnitPosition(u, GetUnitX(g) + 190.0 * Cos(a), GetUnitY(g) + 190.0 * Sin(a))
                call VD_Fx(VD_Tele(GetOwningPlayer(u), "Target"), GetUnitX(u), GetUnitY(u), 1.6)
                call IssueImmediateOrderById(u, VD_OrdStop)
                call VD_Log(GetUnitName(u) + " stepped out of a far gate")
            endif
        endif
        set VD_RaU[VD_RaN] = null
        set VD_RaG[VD_RaN] = null
    endloop
    set u = null
    set g = null
endfunction

//---- the spells of the units
// t runs from (x, y) for dur seconds
function VD_Panic takes unit t, real x, real y, real dur returns nothing
    if VD_FlN < 100 then
        set VD_FlU[VD_FlN] = t
        set VD_FlS[VD_FlN] = null
        set VD_FlX[VD_FlN] = x
        set VD_FlY[VD_FlN] = y
        set VD_FlT[VD_FlN] = VD_Now + dur
        set VD_FlN = VD_FlN + 1
        call VD_FxOn("Abilities\\Spells\\Other\\HowlOfTerror\\HowlTarget.mdl", t, "overhead", 1.0, dur)
    endif
endfunction

// VD_FlS: they do not run from (x, y), they walk to this singer (Azeroth)
function VD_Flees takes nothing returns nothing
    local integer i = 0
    local real a
    local real x
    local real y
    loop
        exitwhen i >= VD_FlN
        if VD_Now >= VD_FlT[i] or not VD_Alive(VD_FlU[i]) or (VD_FlS[i] != null and not VD_Alive(VD_FlS[i])) then
            set VD_FlN = VD_FlN - 1
            set VD_FlU[i] = VD_FlU[VD_FlN]
            set VD_FlS[i] = VD_FlS[VD_FlN]
            set VD_FlX[i] = VD_FlX[VD_FlN]
            set VD_FlY[i] = VD_FlY[VD_FlN]
            set VD_FlT[i] = VD_FlT[VD_FlN]
            set VD_FlU[VD_FlN] = null
            set VD_FlS[VD_FlN] = null
        elseif VD_FlS[i] != null then
            call IssuePointOrder(VD_FlU[i], "move", GetUnitX(VD_FlS[i]), GetUnitY(VD_FlS[i]))
            set i = i + 1
        else
            set a = Atan2(GetUnitY(VD_FlU[i]) - VD_FlY[i], GetUnitX(VD_FlU[i]) - VD_FlX[i])
            set x = GetUnitX(VD_FlU[i]) + 500.0 * Cos(a)
            set y = GetUnitY(VD_FlU[i]) + 500.0 * Sin(a)
            set x = RMinBJ(RMaxBJ(x, GetRectMinX(bj_mapInitialPlayableArea) + 100.0), GetRectMaxX(bj_mapInitialPlayableArea) - 100.0)
            set y = RMinBJ(RMaxBJ(y, GetRectMinY(bj_mapInitialPlayableArea) + 100.0), GetRectMaxY(bj_mapInitialPlayableArea) - 100.0)
            call IssuePointOrder(VD_FlU[i], "move", x, y)
            set i = i + 1
        endif
    endloop
endfunction

// Void Transference: the beast near t that is closest to death falls back a stage, t gains one. False: nothing was done
function VD_Transfer takes unit c, unit t returns boolean
    local integer i = VD_Beast(t)
    local integer j
    local integer best = -1
    local real low
    local real r
    local unit u
    if i < 0 or GetOwningPlayer(t) != GetOwningPlayer(c) or VD_BeS[i] >= 3 or VD_BeT[i] > 0.0 then
        return false
    endif
    set low = GetWidgetLife(t) / GetUnitState(t, UNIT_STATE_MAX_LIFE)
    call GroupEnumUnitsInRange(VD_G2, GetUnitX(t), GetUnitY(t), 700.0, null)
    loop
        set u = FirstOfGroup(VD_G2)
        exitwhen u == null
        call GroupRemoveUnit(VD_G2, u)
        set j = VD_Beast(u)
        if j >= 0 and j != i and VD_Alive(u) and GetOwningPlayer(u) == GetOwningPlayer(c) and VD_BeS[j] > 1 and VD_BeT[j] <= 0.0 then
            set r = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
            if r < low then
                set low = r
                set best = j
            endif
        endif
    endloop
    if best < 0 then
        return false
    endif
    call VD_Bolt("DRAL", GetUnitX(VD_BeU[best]), GetUnitY(VD_BeU[best]), 60.0, GetUnitX(t), GetUnitY(t), 60.0, 1.0)
    set VD_BeM[best] = 0.0
    if VD_BeS[best] == 3 then
        set VD_BeM[best] = VD_Need(VD_BeK[best], 1)
    endif
    call VD_SetStage(best, VD_BeS[best] - 1)
    set VD_BeM[i] = RMaxBJ(VD_BeM[i], VD_Need(VD_BeK[i], VD_BeS[i]))
    call VD_SetStage(i, VD_BeS[i] + 1)
    call BZ_Heal(t, 0.35 * GetUnitState(t, UNIT_STATE_MAX_LIFE))
    return true
endfunction

// true: it was one of these
function VD_UnitSpell takes integer id returns boolean
    local unit c
    local unit t
    local unit g
    local player p
    local integer i
    local real a
    if id != 'AVmg' and id != 'AVmf' and id != 'AVtf' and id != 'AVpn' and id != 'AVcl' and id != 'AVex' then
        return false
    endif
    set c = GetTriggerUnit()
    set t = GetSpellTargetUnit()
    set p = GetOwningPlayer(c)
    if id == 'AVmg' then
        if VD_MgN < 200 then
            set VD_MgU[VD_MgN] = c
            set VD_MgN = VD_MgN + 1
        endif
    elseif id == 'AVmf' then
        set i = VD_Beast(t)
        if i < 0 or GetOwningPlayer(t) != p or VD_BeS[i] < 3 or VD_BeT[i] > 0.0 then
            call VD_Refund(c, id, 0.0, "Manifestation needs a full-grown beast (stage III) of yours.")
        else
            call VD_Manifest(i)
        endif
    elseif id == 'AVtf' then
        if not VD_Transfer(c, t) then
            call VD_Refund(c, id, @TF_MANA@, "Void Transference needs a beast that can still grow, and near it a more wounded one of stage II or III.")
        endif
    elseif IsUnitType(t, UNIT_TYPE_MAGIC_IMMUNE) and id != 'AVcl' then
        set a = @PANIC_MANA@
        if id == 'AVex' then
            set a = @EXILE_MANA@
        endif
        call VD_Refund(c, id, a, "It is immune to spells.")
    elseif id == 'AVpn' then
        set a = @PANIC@
        if IsUnitType(t, UNIT_TYPE_HERO) then
            set a = 0.5 * a
        endif
        call VD_Panic(t, GetUnitX(c), GetUnitY(c), a)
    elseif id == 'AVcl' then
        call SaveReal(VD_HT, GetHandleId(t), 26, VD_Now + @MARK@)
        call SaveInteger(VD_HT, GetHandleId(t), 27, GetPlayerId(p) + 1)
        call VD_FxOn("war3mapImported\\KX\\BlackHoleSpell.mdl", t, "overhead", 0.3, @MARK@)
    else
        // Exile: out at the caster's nearest gate
        set g = VD_NearestGate(p, GetUnitX(c), GetUnitY(c))
        if IsUnitType(t, UNIT_TYPE_HERO) or GetUnitLevel(t) > 10 then
            call VD_Refund(c, id, @EXILE_MANA@, "It is too strong to be exiled.")
        elseif g == null then
            call VD_Refund(c, id, @EXILE_MANA@, "Exile needs a Void Gate (or a Great Rift) of yours.")
        else
            set a = GetRandomReal(0.0, 2.0 * bj_PI)
            call VD_Fx(VD_Tele(p, "Caster"), GetUnitX(t), GetUnitY(t), 1.6)
            call SetUnitPosition(t, GetUnitX(g) + 230.0 * Cos(a), GetUnitY(g) + 230.0 * Sin(a))
            call VD_Fx(VD_Tele(p, "Target"), GetUnitX(t), GetUnitY(t), 1.6)
            call IssueImmediateOrderById(t, VD_OrdStop)
            call VD_Log(GetUnitName(t) + " was exiled to a gate")
        endif
    endif
    set c = null
    set t = null
    set g = null
    set p = null
    return true
endfunction

//@@VD_HEROES@@

//---------------------------------------------------------------------------  wounds and deaths
// what the spells of the heroes do to a wound, then the blows of the beasts: what each kind does besides the damage
function VD_OnDamage takes nothing returns boolean
    local real d = GetEventDamage()
    local unit s
    local unit v
    local unit w
    local integer i
    local integer k
    local integer n
    if d <= 0.0 then
        return false
    endif
    if VD_ShN + VD_SoN + VD_RfN + VD_LkN > 0 or VD_Now < VD_GrowT then
        set d = VD_HeroWound(GetEventDamageSource(), GetTriggerUnit(), d)
    endif
    if BZ_Busy or d <= 0.0 or VD_BeN == 0 or BlzGetEventAttackType() == ATTACK_TYPE_NORMAL then
        return false
    endif
    set s = GetEventDamageSource()
    set i = VD_Beast(s)
    if i < 0 then
        set s = null
        return false
    endif
    set v = GetTriggerUnit()
    set k = VD_BeK[i]
    if k == 2 then
        // Rift Witch: her prey is marked, whoever swallows it gets twice the food
        if not IsUnitType(v, UNIT_TYPE_STRUCTURE) and not IsUnitType(v, UNIT_TYPE_HERO) then
            if LoadReal(VD_HT, GetHandleId(v), 25) <= VD_Now then
                call VD_FxOn("Abilities\\Spells\\NightElf\\FaerieFire\\FaerieFireTarget.mdl", v, "head", 1.0, @PREY@)
            endif
            call SaveReal(VD_HT, GetHandleId(v), 25, VD_Now + @PREY@)
        endif
    elseif k == 4 then
        // Void Terror, full grown: swallows what is nearly dead
        if VD_BeS[i] == 3 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and not IsUnitType(v, UNIT_TYPE_HERO) and GetUnitLevel(v) <= 10 and GetWidgetLife(v) - d < @SWALLOW@ * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMajor.mdl", GetUnitX(v), GetUnitY(v)))
            call BlzSetEventDamage(3.0 * GetWidgetLife(v) + 100.0)
        endif
    elseif k == 6 then
        // Void Thrasher: those one shot hits are drawn together (VD_Shots, a moment later, when all of them are known)
        if VD_ThN < 200 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and IsUnitEnemy(v, GetOwningPlayer(s)) then
            set VD_ThV[VD_ThN] = v
            set VD_ThS[VD_ThN] = s
            set VD_ThN = VD_ThN + 1
        endif
    elseif k == 7 then
        // Nether Dragon: a tear where its breath struck
        if VD_Now >= VD_BeF[i] then
            set VD_BeF[i] = VD_Now + 1.0
            call VD_Tear(s, GetUnitX(v), GetUnitY(v), @TEAR_D@ * (0.75 + 0.25 * I2R(VD_BeS[i])))
        endif
    elseif k == 8 and VD_BeS[i] > 1 then
        // Abyssal Hydra: another head for each stage, each with a prey of its own
        set n = BZ_Foes(GetOwningPlayer(s), GetUnitX(v), GetUnitY(v), 300.0)
        set k = VD_BeS[i] - 1
        set i = 0
        loop
            exitwhen i >= n or k == 0
            set w = BZ_A[i]
            if w != v and not IsUnitType(w, UNIT_TYPE_FLYING) then
                call VD_Bolt("CLSB", GetUnitX(s), GetUnitY(s), 110.0, GetUnitX(w), GetUnitY(w), 60.0, 0.35)
                call BZ_Hurt(s, w, @HEAD@ * d)
                set k = k - 1
            endif
            set i = i + 1
        endloop
        set w = null
    endif
    set s = null
    set v = null
    return false
endfunction

function VD_Shots takes nothing returns nothing
    local integer i = 0
    local integer j
    local integer n
    local integer b
    local real x
    local real y
    loop
        exitwhen i >= VD_ThN
        if VD_ThS[i] != null then
            set x = 0.0
            set y = 0.0
            set n = 0
            set j = i
            loop
                exitwhen j >= VD_ThN
                if VD_ThS[j] == VD_ThS[i] and VD_Alive(VD_ThV[j]) then
                    set x = x + GetUnitX(VD_ThV[j])
                    set y = y + GetUnitY(VD_ThV[j])
                    set n = n + 1
                endif
                set j = j + 1
            endloop
            set b = VD_Beast(VD_ThS[i])
            set j = VD_ThN - 1
            loop
                exitwhen j < i
                if VD_ThS[j] == VD_ThS[i] then
                    if n > 1 and b >= 0 and VD_Alive(VD_ThV[j]) then
                        call VD_Throw(VD_ThV[j], x / n, y / n, @GATHER@ + 20.0 * I2R(VD_BeS[b]))
                    endif
                    if j > i then
                        set VD_ThS[j] = null
                    endif
                    set VD_ThV[j] = null
                endif
                set j = j - 1
            endloop
            set VD_ThS[i] = null
        endif
        set i = i + 1
    endloop
    set VD_ThN = 0
endfunction

// somebody fell
function VD_Died takes unit d returns nothing
    local integer k = GetHandleId(d)
    local integer i = LoadInteger(VD_HT, k, 20) - 1
    if LoadReal(VD_HT, k, 26) > VD_Now and not IsUnitType(d, UNIT_TYPE_STRUCTURE) then
        // marked by a Void Sorceress: the body falls in on itself
        call SaveReal(VD_HT, k, 26, 0.0)
        call VD_Hole(Player(LoadInteger(VD_HT, k, 27) - 1), GetUnitX(d), GetUnitY(d), 2.0, 400.0, 200.0, 275.0, @COLLAPSE@)
    endif
    if i >= 0 and VD_BeT[i] > 0.0 then
        call VD_Implode(i)
    elseif VD_BeN > 0 then
        call VD_Feast(d)
    endif
    call VD_HeroDied(d)
endfunction

//---------------------------------------------------------------------------  spells
function VD_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    local player p
    if VD_UnitSpell(id) or VD_HeroSpell(id) then
        return false
    endif
    if id == 'AVbg' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        set p = GetOwningPlayer(c)
        if t == c or not VD_IsGate(t) or GetOwningPlayer(t) != p then
            call VD_Err(p, "Bind Gate needs another of your Void Gates (or a Great Rift).")
        elseif not VD_Built(t) or not VD_Built(c) then
            call VD_Err(p, "That gate is not finished yet.")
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
            call VD_Err(GetOwningPlayer(c), "Gate Walker needs one of your Void Gates or a Great Rift.")
            call IssueImmediateOrderById(c, VD_OrdStop)
            call BlzEndUnitAbilityCooldown(c, 'AVgw')
        else
            call SaveUnitHandle(VD_HT, GetHandleId(c), 5, t)
            call VD_Fx(VD_Tele(GetOwningPlayer(c), "Caster"), GetUnitX(c), GetUnitY(c), 1.6)
        endif
    elseif id == 'AVvr' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        set t = VD_MakeRift(p, GetUnitX(c) + 120.0 * Cos(GetUnitFacing(c) * bj_DEGTORAD), GetUnitY(c) + 120.0 * Sin(GetUnitFacing(c) * bj_DEGTORAD), 12.0)
        call VD_Link(t, VD_MakeRift(p, GetSpellTargetX(), GetSpellTargetY(), 12.0))
        call VD_Log("rifts opened for 12 s")
    elseif id == 'AVar' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        set t = VD_NearestGate(p, GetUnitX(c), GetUnitY(c))
        if t == null then
            call VD_Err(p, "Anchor Rift needs a Void Gate (or a Great Rift) of yours to link to.")
            call BlzEndUnitAbilityCooldown(c, id)
        else
            call VD_Link(VD_MakeRift(p, GetUnitX(c), GetUnitY(c), 60.0), t)
            call VD_Say(p, "A rift is anchored to your nearest gate for 60 seconds.")
        endif
    elseif id == 'AVpc' then
        call VD_Blast(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY(), 200.0, 60.0, 0.05, 0, "war3mapImported\\Void\\VoidballMinor.mdl")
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
    if VD_On then
        call VD_Died(u)
    endif
    set u = null
    return false
endfunction

function VD_OnBuilt takes nothing returns boolean
    local unit u = GetTriggerUnit()
    if GetTriggerEventId() == EVENT_PLAYER_UNIT_TRAIN_FINISH then
        set u = GetTrainedUnit()
        if VD_On then
            call VD_BeastAdd(u)
            call VD_StepOut(GetTriggerUnit(), u)
        endif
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
// ten times a second while somebody plays the Void
function VD_BeastTick takes nothing returns nothing
    local integer i = 0
    if VD_MgN > 0 then
        call VD_Fusions()
    endif
    if VD_RaN > 0 then
        call VD_StepsOut()
    endif
    if VD_ThN > 0 then
        call VD_Shots()
    endif
    if VD_CoN > 0 then
        call VD_Corpses()
    endif
    if VD_FlN > 0 and ModuloInteger(VD_Ticks, 2) == 0 then
        call VD_Flees()
    endif
    if VD_ZoN > 0 and ModuloInteger(VD_Ticks, 5) == 0 then
        call VD_Tears()
    endif
    loop
        exitwhen VD_CdN == 0
        set VD_CdN = VD_CdN - 1
        call BlzEndUnitAbilityCooldown(VD_CdU[VD_CdN], VD_CdA[VD_CdN])
        if VD_CdM[VD_CdN] > 0.0 and VD_Alive(VD_CdU[VD_CdN]) then
            call SetUnitState(VD_CdU[VD_CdN], UNIT_STATE_MANA, GetUnitState(VD_CdU[VD_CdN], UNIT_STATE_MANA) + VD_CdM[VD_CdN])
        endif
        set VD_CdU[VD_CdN] = null
    endloop
    loop
        exitwhen i >= VD_LiN
        if VD_Now >= VD_LiT[i] then
            call DestroyLightning(VD_LiL[i])
            set VD_LiN = VD_LiN - 1
            set VD_LiL[i] = VD_LiL[VD_LiN]
            set VD_LiT[i] = VD_LiT[VD_LiN]
            set VD_LiL[VD_LiN] = null
        else
            set i = i + 1
        endif
    endloop
    call VD_Beasts()
    call VD_HeroTick()
    // beasts that no building trained, one player a tick
    set VD_Sweeps = VD_Sweeps + 1
    if VD_Sweeps >= bj_MAX_PLAYERS then
        set VD_Sweeps = 0
    endif
    if VD_All or VD_Is[VD_Sweeps] then
        call VD_Sweep(Player(VD_Sweeps))
    endif
endfunction

function VD_Tick takes nothing returns nothing
    local integer i
    set VD_Now = VD_Now + 0.1
    set VD_Ticks = VD_Ticks + 1
    if VD_HdN > 0 then
        call VD_Holds()
    endif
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
            if VD_BlFx[i] != null then
                call DestroyEffect(AddSpecialEffect(VD_BlFx[i], VD_BlX[i], VD_BlY[i]))
            endif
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
    if VD_On then
        call VD_BeastTick()
    endif
endfunction

// somebody plays the Void: from now on the beasts eat
function VD_Go takes nothing returns nothing
    local trigger t
    if VD_On then
        return
    endif
@BEASTS@
    set VD_OrdUnweave = OrderId("@UNWEAVE_O@")
    set VD_On = true
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t, Condition(function VD_OnDamage))
    set t = null
endfunction

// the same where units of the Void come from anywhere (sandbox, test map)
function VD_GoAll takes nothing returns nothing
    set VD_All = true
    call VD_Go()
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
