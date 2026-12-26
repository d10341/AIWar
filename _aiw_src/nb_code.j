//===========================================================================
//  The Nerubians (nb_data.py, nb_code.j): an eighth race picked in the lobby with Handicap 60%
//  Their units, spells and ways to fight follow the map "Playable Nerubian - High Elf - Naga Races"; the script is new.
//  * NB_Detect (start of the melee init): a player (human or computer) with handicap 60% is Nerubian; the handicap goes
//    back to 100%. NB_StartAll: Spider Nest, a Webbed Gold Mine over the nearest mine, 3 Laborers, 2 Brood Tenders, a sac
//  * EGG SACS ('nN25', a building without a footprint): one fighter hatches out of each, then it is gone. A second order in
//    a busy sac is taken back a moment later (NB_Later). The halls lay sacs for nothing, one every 40 seconds while fewer
//    than 3 wait near them; Tenders lay them for gold (AQly); a player has 14 at most. The rally point a player gives one
//    sac becomes that of all
//  * DOMINION: a Tender goes into a hall or a production building the way a Peon goes into a Burrow (AQho, AQbt, AQsd). It
//    then shoots and lays sacs (faster). While a building works on a research or an upgrade the game switches its hold off:
//    NB_Works switches it on again, a second hold (AQhd) keeps her meanwhile - both as that map does it. NB_InEach gets
//    back a Tender that would stay hidden in a building that is gone
//  * TRAPDOOR SPIDERS (NB_Traps), DEEP TUNNELS (NB_Walk), FOOD RESERVES (a research; each level 20 more food)
//  * the young: Brood and Followers of the Behemoth, larvae, Hatching Swarm, the Queen's Spiderlings
//  * the unit and hero spells that need script: places (NB_Zone), spells on a unit (NB_Mark), blows (NB_OnDamage)
//  * the melee rules count a Spider Nest as a town hall (vd_code.j VDM_HallFilter / VDM_KeyCount); sacs alone do not keep a
//    player in the game (NB_Sweep)
//  What is stored for a unit (NB_HT, its handle id): 1 its number as a sac + 1, 2 as a building that lays + 1, 3 as a tunnel
//  + 1, 4 the tunnel it is on the way into, 5 when it last went through one, 8 under
//  construction, 10-11 a Behemoth's two followers, 12-13 when the next hatches, 20-22 the Gaping Wound (until, whose, level),
//  23 rushes until, 30-34 the building a Tender is in (the building, seconds she is missing, its place, called out at)
//  Helpers of the Naga (ng_code.j, before this): NG_Push. Globals: nb_globals.j. Log: vd_code.j VD_Log.
//===========================================================================

function NB_Log takes string s returns nothing
    call VD_Log("NB: " + s)
endfunction

function NB_Detect takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set NB_Is[i] = false
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and (GetPlayerController(p) == MAP_CONTROL_USER or GetPlayerController(p) == MAP_CONTROL_COMPUTER) then
            if GetPlayerHandicap(p) > 0.55 and GetPlayerHandicap(p) < 0.65 then
                set NB_Is[i] = true
                call SetPlayerHandicap(p, 1.0)
                call NB_Log(GetPlayerName(p) + " plays the Nerubians")
            endif
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

function NB_IsHall takes integer t returns boolean
    return t >= 'nN20' and t <= 'nN22'
endfunction

// the buildings a Brood Tender can rule from
function NB_Rules takes integer t returns boolean
    return (t >= 'nN20' and t <= 'nN22') or (t >= 'nN27' and t <= 'nN30')
endfunction

//---------------------------------------------------------------------------  what a dummy casts
function NB_Cast takes unit c, unit u, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), 'h0I0', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    if lv > 1 then
        call SetUnitAbilityLevel(d, abil, lv)
    endif
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

// lv 1: 1 second, 2: 1.5 seconds
function NB_Stun takes unit c, unit u, integer lv returns nothing
    call NB_Cast(c, u, 'AQs9', lv, "thunderbolt")
endfunction

// held in a web, flying units pulled down: 1: 4 seconds (heroes 1.5), 2: 6 (2.5), 3: 3 (1.5)
function NB_Web takes unit c, unit u, integer lv returns nothing
    call NB_Cast(c, u, 'AQsn', lv, "ensnare")
endfunction

// one of the young: id 'nN13' a Spiderling, 'nN16' a royal one
function NB_Young takes player p, integer id, real x, real y, real dur returns unit
    local unit u = CreateUnit(p, id, x + GetRandomReal(-60.0, 60.0), y + GetRandomReal(-60.0, 60.0), GetRandomReal(0.0, 360.0))
    call UnitAddType(u, UNIT_TYPE_SUMMONED)
    if dur > 0.0 then
        call UnitApplyTimedLife(u, 'BTLF', dur)
    endif
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

function NB_Hatchlings takes player p, integer id, integer n, real x, real y, real dur returns nothing
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Hatch.mdl", x, y))
    loop
        exitwhen n <= 0
        call NB_Young(p, id, x, y, dur)
        set n = n - 1
    endloop
endfunction

//---------------------------------------------------------------------------  Egg Sacs
function NB_EggAdd takes unit u returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(u))
    if NB_EN >= 1000 or LoadInteger(NB_HT, GetHandleId(u), 1) > 0 then
        return
    endif
    set NB_EU[NB_EN] = u
    set NB_EB[NB_EN] = false
    set NB_EN = NB_EN + 1
    call SaveInteger(NB_HT, GetHandleId(u), 1, NB_EN)
    if NB_RS[p] then
        set NB_Own = true
        call IssuePointOrderById(u, 851980, NB_RX[p], NB_RY[p])
        set NB_Own = false
    endif
endfunction

function NB_EggDrop takes unit u returns nothing
    local integer i = LoadInteger(NB_HT, GetHandleId(u), 1) - 1
    if i >= 0 and i < NB_EN and NB_EU[i] == u then
        set NB_EN = NB_EN - 1
        set NB_EU[i] = NB_EU[NB_EN]
        set NB_EB[i] = NB_EB[NB_EN]
        if i < NB_EN then
            call SaveInteger(NB_HT, GetHandleId(NB_EU[i]), 1, i + 1)
        endif
        set NB_EU[NB_EN] = null
        call RemoveSavedInteger(NB_HT, GetHandleId(u), 1)
    endif
endfunction

// does something grow in it?
function NB_Busy takes unit u returns boolean
    local integer i = LoadInteger(NB_HT, GetHandleId(u), 1) - 1
    return i >= 0 and i < NB_EN and NB_EU[i] == u and NB_EB[i]
endfunction

function NB_SetBusy takes unit u, boolean b returns nothing
    local integer i = LoadInteger(NB_HT, GetHandleId(u), 1) - 1
    if i >= 0 and i < NB_EN and NB_EU[i] == u then
        set NB_EB[i] = b
    endif
endfunction

function NB_Eggs takes player p returns integer
    local integer i = 0
    local integer n = 0
    loop
        exitwhen i >= NB_EN
        if GetOwningPlayer(NB_EU[i]) == p then
            set n = n + 1
        endif
        set i = i + 1
    endloop
    return n
endfunction

// the sacs of p within r in which nothing grows yet
function NB_FreeNear takes player p, real x, real y, real r returns integer
    local integer i = 0
    local integer n = 0
    local real dx
    local real dy
    loop
        exitwhen i >= NB_EN
        if not NB_EB[i] and GetOwningPlayer(NB_EU[i]) == p then
            set dx = GetUnitX(NB_EU[i]) - x
            set dy = GetUnitY(NB_EU[i]) - y
            if dx * dx + dy * dy <= r * r then
                set n = n + 1
            endif
        endif
        set i = i + 1
    endloop
    return n
endfunction

// room for a sac: ground to walk on, no other sac there
function NB_Room takes real x, real y returns boolean
    local integer i = 0
    local real dx
    local real dy
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        return false
    endif
    loop
        exitwhen i >= NB_EN
        set dx = GetUnitX(NB_EU[i]) - x
        set dy = GetUnitY(NB_EU[i]) - y
        if dx * dx + dy * dy < 90.0 * 90.0 then
            return false
        endif
        set i = i + 1
    endloop
    return true
endfunction

// room round (x, y), at least r0 away: into NB_SX, NB_SY
function NB_Spot takes real x, real y, real r0 returns boolean
    local integer k = 0
    local real a = GetRandomReal(0.0, 2.0 * bj_PI)
    local real r
    loop
        exitwhen k >= 24
        set r = r0 + 12.0 * I2R(k)
        set NB_SX = x + r * Cos(a)
        set NB_SY = y + r * Sin(a)
        if NB_Room(NB_SX, NB_SY) then
            return true
        endif
        set a = a + 2.4
        set k = k + 1
    endloop
    return false
endfunction

// what an Egg Sac costs that is laid for gold
function NB_Price takes player p returns integer
    return @EGGGOLD@ - IMinBJ(1, GetPlayerTechCount(p, 'RQ16', true)) * @EGGLESS@
endfunction

function NB_Lay takes player p, real x, real y returns unit
    local unit u = CreateUnit(p, 'nN25', x, y, GetRandomReal(0.0, 360.0))
    call SetUnitAnimation(u, "birth")
    call QueueUnitAnimation(u, "stand")
    call NB_EggAdd(u)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// a moment after an order or a hatching (not inside its event): a second fighter in a busy sac is taken back - the game has
// queued it if it took the gold (HL_Took) -, and the sac something has hatched out of goes
function NB_Later takes nothing returns nothing
    local integer i = 0
    local integer n
    local unit u
    local player p
    loop
        exitwhen i >= NB_ON
        set u = NB_OU[i]
        if VD_Alive(u) and NB_Busy(u) and HL_Took(u, NB_OG[i], NB_OL[i]) then
            set NB_Taking = true
            call IssueImmediateOrderById(u, 851976)
            set NB_Taking = false
            call VD_Say(GetOwningPlayer(u), "Only one fighter hatches out of an Egg Sac.")
        endif
        set NB_OU[i] = null
        set i = i + 1
    endloop
    set NB_ON = 0
    set i = 0
    loop
        exitwhen i >= NB_FN
        set u = NB_FU[i]
        set p = GetOwningPlayer(u)
        if GetUnitTypeId(NB_FH[i]) == 'nN06' then
            // the second Carrion Fly goes where the first goes
            set bj_lastCreatedUnit = CreateUnit(p, 'nN06', GetUnitX(NB_FH[i]) + 70.0, GetUnitY(NB_FH[i]) - 30.0, GetUnitFacing(NB_FH[i]))
            if NB_RS[GetPlayerId(p)] then
                call IssuePointOrderById(bj_lastCreatedUnit, NB_OrdSmart, NB_RX[GetPlayerId(p)], NB_RY[GetPlayerId(p)])
            endif
        endif
        set n = 0
        loop
            // what is left in its queue, paid back
            exitwhen n >= 6 or not IssueImmediateOrderById(u, 851976)
            set n = n + 1
        endloop
        call NB_EggDrop(u)
        call FlushChildHashtable(NB_HT, GetHandleId(u))
        call RemoveUnit(u)
        set NB_FU[i] = null
        set NB_FH[i] = null
        set i = i + 1
    endloop
    set NB_FN = 0
    set u = null
    set p = null
endfunction

function NB_Hatched takes unit egg, unit u returns nothing
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Hatch.mdl", GetUnitX(egg), GetUnitY(egg)))
    if NB_FN < 100 then
        set NB_FU[NB_FN] = egg
        set NB_FH[NB_FN] = u
        set NB_FN = NB_FN + 1
        call TimerStart(NB_Soon, 0.0, false, function NB_Later)
    endif
endfunction

// the meeting point of what hatches: one for all sacs of a player
function NB_Rally takes unit s, real x, real y returns nothing
    local player p = GetOwningPlayer(s)
    local integer i = 0
    set NB_RS[GetPlayerId(p)] = true
    set NB_RX[GetPlayerId(p)] = x
    set NB_RY[GetPlayerId(p)] = y
    set NB_Own = true
    loop
        exitwhen i >= NB_EN
        if NB_EU[i] != s and GetOwningPlayer(NB_EU[i]) == p then
            call IssuePointOrderById(NB_EU[i], 851980, x, y)
        endif
        set i = i + 1
    endloop
    set NB_Own = false
    set p = null
endfunction

//---------------------------------------------------------------------------  buildings that lay, and the Tender inside
function NB_HouseAdd takes unit u returns nothing
    if NB_BN < 400 and LoadInteger(NB_HT, GetHandleId(u), 2) == 0 then
        set NB_BU[NB_BN] = u
        set NB_BT[NB_BN] = 0.0
        set NB_BQ[NB_BN] = null
        set NB_BN = NB_BN + 1
        call SaveInteger(NB_HT, GetHandleId(u), 2, NB_BN)
    endif
endfunction

function NB_HouseDrop takes unit u returns nothing
    local integer i = LoadInteger(NB_HT, GetHandleId(u), 2) - 1
    if i >= 0 and i < NB_BN and NB_BU[i] == u then
        set NB_BN = NB_BN - 1
        set NB_BU[i] = NB_BU[NB_BN]
        set NB_BT[i] = NB_BT[NB_BN]
        set NB_BQ[i] = NB_BQ[NB_BN]
        if i < NB_BN then
            call SaveInteger(NB_HT, GetHandleId(NB_BU[i]), 2, i + 1)
        endif
        set NB_BU[NB_BN] = null
        set NB_BQ[NB_BN] = null
        call RemoveSavedInteger(NB_HT, GetHandleId(u), 2)
    endif
endfunction

// the Tender inside a building (null: nobody)
function NB_Ruler takes unit b returns unit
    local integer i = LoadInteger(NB_HT, GetHandleId(b), 2) - 1
    if i >= 0 and i < NB_BN and NB_BU[i] == b then
        return NB_BQ[i]
    endif
    return null
endfunction

function NB_House takes integer i returns nothing
    local unit b = NB_BU[i]
    local integer t = GetUnitTypeId(b)
    local player p
    local real step = 0.0
    local real need = 45.0
    local real r = 235.0
    if VD_Alive(b) then
        set p = GetOwningPlayer(b)
        if NB_IsHall(t) then
            set step = 1.0
            set need = 40.0
            set r = 300.0
        endif
        if NB_BQ[i] != null then
            set step = step + 1.0
        endif
        if step > 0.0 and NB_FreeNear(p, GetUnitX(b), GetUnitY(b), 700.0) < 3 and NB_Eggs(p) < 14 then
            if GetPlayerTechCount(p, 'RQ16', true) > 0 then
                set step = step * 1.5
            endif
            set NB_BT[i] = NB_BT[i] + step
            if NB_BT[i] >= need then
                if NB_Spot(GetUnitX(b), GetUnitY(b), r) then
                    set NB_BT[i] = 0.0
                    call NB_Lay(p, NB_SX, NB_SY)
                else
                    set NB_BT[i] = need - 5.0
                endif
            endif
        endif
        set p = null
    endif
    set b = null
endfunction

// a Tender is inside: the second hold keeps her while the building works
function NB_OnLoaded takes nothing returns boolean
    local unit t = GetLoadedUnit()
    local unit b = GetTransportUnit()
    local integer i
    if b != null and t != null and NB_Rules(GetUnitTypeId(b)) then
        call GroupAddUnit(NB_In, t)
        call SaveUnitHandle(NB_HT, GetHandleId(t), 30, b)
        call SaveInteger(NB_HT, GetHandleId(t), 31, 0)
        call SaveReal(NB_HT, GetHandleId(t), 32, GetUnitX(b))
        call SaveReal(NB_HT, GetHandleId(t), 33, GetUnitY(b))
        call NB_HouseAdd(b)
        set i = LoadInteger(NB_HT, GetHandleId(b), 2) - 1
        if i >= 0 then
            set NB_BQ[i] = t
        endif
        call UnitAddAbility(b, 'AQhd')
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Mound.mdl", GetUnitX(b), GetUnitY(b) - 150.0))
    endif
    set t = null
    set b = null
    return false
endfunction

function NB_InEach takes nothing returns nothing
    local unit t = GetEnumUnit()
    local integer k = GetHandleId(t)
    local unit b = LoadUnitHandle(NB_HT, k, 30)
    local real out = LoadReal(NB_HT, k, 34)
    local integer i
    local unit n
    if GetUnitTypeId(t) == 0 or not VD_Alive(t) or not IsUnitLoaded(t) then
        // she has left
        if GetUnitTypeId(t) != 0 and VD_Alive(t) and IsUnitHidden(t) then
            call ShowUnit(t, true)
            call SetUnitPosition(t, LoadReal(NB_HT, k, 32), LoadReal(NB_HT, k, 33))
            call NB_Log("a Brood Tender was left hidden, shown again")
        endif
        call RemoveSavedReal(NB_HT, k, 34)
        call GroupRemoveUnit(NB_In, t)
        if GetUnitTypeId(b) != 0 then
            set i = LoadInteger(NB_HT, GetHandleId(b), 2) - 1
            if i >= 0 and i < NB_BN and NB_BU[i] == b and NB_BQ[i] == t then
                set NB_BQ[i] = null
                call UnitRemoveAbility(b, 'AQhd')
            endif
        endif
        call RemoveSavedHandle(NB_HT, k, 30)
    elseif VD_Alive(b) and (out == 0.0 or out > NB_Now) then
        call SaveInteger(NB_HT, k, 31, 0)
    else
        set i = LoadInteger(NB_HT, k, 31) + 1
        call SaveInteger(NB_HT, k, 31, i)
        if i > 2 then
            // the building is gone, or she was called out, and she is still nowhere: she comes back as she was
            set n = CreateUnit(GetOwningPlayer(t), GetUnitTypeId(t), LoadReal(NB_HT, k, 32), LoadReal(NB_HT, k, 33), 270.0)
            call SetWidgetLife(n, GetWidgetLife(t))
            call SetUnitState(n, UNIT_STATE_MANA, GetUnitState(t, UNIT_STATE_MANA))
            call NB_Log("a Brood Tender was lost in a building, brought back")
            set i = LoadInteger(NB_HT, GetHandleId(b), 2) - 1
            if VD_Alive(b) and i >= 0 and i < NB_BN and NB_BU[i] == b and NB_BQ[i] == t then
                set NB_BQ[i] = null
            endif
            call GroupRemoveUnit(NB_In, t)
            call FlushChildHashtable(NB_HT, k)
            call RemoveUnit(t)
            set n = null
        endif
    endif
    set t = null
    set b = null
endfunction

// a building with a Tender inside starts a research or an upgrade, or is done with it
function NB_Works takes unit b, boolean start returns nothing
    local integer i = LoadInteger(NB_HT, GetHandleId(b), 2) - 1
    if i >= 0 and i < NB_BN and NB_BU[i] == b and NB_BQ[i] != null then
        if start then
            call BlzUnitDisableAbility(b, 'AQho', false, true)
            call BlzUnitDisableAbility(b, 'AQhd', false, true)
        else
            call UnitAddAbility(b, 'AQhd')
            call UnitAddAbility(b, 'AQho')
        endif
    endif
endfunction

//---------------------------------------------------------------------------  Deep Tunnels
function NB_TunnelAdd takes unit u returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(u))
    if NB_TN < 400 and LoadInteger(NB_HT, GetHandleId(u), 3) == 0 then
        set NB_TU[NB_TN] = u
        set NB_TN = NB_TN + 1
        call SaveInteger(NB_HT, GetHandleId(u), 3, NB_TN)
        // the newest tunnel is the exit
        set NB_Exit0[p] = NB_Exit[p]
        set NB_Exit[p] = u
    endif
endfunction

function NB_TunnelDrop takes unit u returns nothing
    local integer i = LoadInteger(NB_HT, GetHandleId(u), 3) - 1
    if i >= 0 and i < NB_TN and NB_TU[i] == u then
        set NB_TN = NB_TN - 1
        set NB_TU[i] = NB_TU[NB_TN]
        if i < NB_TN then
            call SaveInteger(NB_HT, GetHandleId(NB_TU[i]), 3, i + 1)
        endif
        set NB_TU[NB_TN] = null
        call RemoveSavedInteger(NB_HT, GetHandleId(u), 3)
    endif
endfunction

function NB_SetExit takes unit g returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(g))
    if NB_Exit[p] != g then
        set NB_Exit0[p] = NB_Exit[p]
        set NB_Exit[p] = g
    endif
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Mound.mdl", GetUnitX(g), GetUnitY(g) - 90.0))
    call VD_Say(GetOwningPlayer(g), "Whoever crawls into another Deep Tunnel comes out here.")
endfunction

// where one comes out who goes into g: the marked exit, the one before, else the nearest other tunnel
function NB_Out takes unit g returns unit
    local player o = GetOwningPlayer(g)
    local integer p = GetPlayerId(o)
    local integer i = 0
    local real best = 0.0
    local real d
    set bj_lastCreatedUnit = null
    if NB_Exit[p] != g and VD_Alive(NB_Exit[p]) and GetOwningPlayer(NB_Exit[p]) == o then
        set bj_lastCreatedUnit = NB_Exit[p]
    elseif NB_Exit0[p] != g and VD_Alive(NB_Exit0[p]) and GetOwningPlayer(NB_Exit0[p]) == o then
        set bj_lastCreatedUnit = NB_Exit0[p]
    else
        loop
            exitwhen i >= NB_TN
            if NB_TU[i] != g and GetOwningPlayer(NB_TU[i]) == o and VD_Alive(NB_TU[i]) then
                set d = (GetUnitX(NB_TU[i]) - GetUnitX(g)) * (GetUnitX(NB_TU[i]) - GetUnitX(g)) + (GetUnitY(NB_TU[i]) - GetUnitY(g)) * (GetUnitY(NB_TU[i]) - GetUnitY(g))
                if bj_lastCreatedUnit == null or d < best then
                    set best = d
                    set bj_lastCreatedUnit = NB_TU[i]
                endif
            endif
            set i = i + 1
        endloop
    endif
    set o = null
    return bj_lastCreatedUnit
endfunction

function NB_Through takes unit u, unit g returns nothing
    local unit e = NB_Out(g)
    local real a
    if e == null then
        call VD_Say(GetOwningPlayer(u), "You have no other Deep Tunnel to come out of.")
    else
        set a = GetRandomReal(0.0, 2.0 * bj_PI)
        call SaveReal(NB_HT, GetHandleId(u), 5, NB_Now)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Mound.mdl", GetUnitX(u), GetUnitY(u)))
        call SetUnitPosition(u, GetUnitX(e) + 170.0 * Cos(a), GetUnitY(e) + 170.0 * Sin(a))
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Mound.mdl", GetUnitX(u), GetUnitY(u)))
        call IssueImmediateOrderById(u, VD_OrdStop)
    endif
    set e = null
endfunction

function NB_WalkEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local unit g = LoadUnitHandle(NB_HT, k, 4)
    local real dx
    local real dy
    if VD_Alive(u) and VD_Alive(g) then
        set dx = GetUnitX(u) - GetUnitX(g)
        set dy = GetUnitY(u) - GetUnitY(g)
        if dx * dx + dy * dy < 250.0 * 250.0 then
            call GroupRemoveUnit(NB_Walk, u)
            call RemoveSavedHandle(NB_HT, k, 4)
            if NB_Now - LoadReal(NB_HT, k, 5) >= 2.0 then
                call NB_Through(u, g)
            endif
        elseif GetUnitCurrentOrder(u) != NB_OrdSmart then
            call GroupRemoveUnit(NB_Walk, u)
            call RemoveSavedHandle(NB_HT, k, 4)
        else
            set NB_WalkN = NB_WalkN + 1
        endif
    else
        call GroupRemoveUnit(NB_Walk, u)
        call RemoveSavedHandle(NB_HT, k, 4)
    endif
    set u = null
    set g = null
endfunction

//---------------------------------------------------------------------------  orders
function NB_OnOrder takes nothing returns boolean
    local integer o = GetIssuedOrderId()
    local unit u
    if o >= 'nN03' and o <= 'nN12' then
        set u = GetTriggerUnit()
        if GetUnitTypeId(u) == 'nN25' and NB_ON < 100 and NB_Busy(u) then
            set NB_OU[NB_ON] = u
            set NB_OG[NB_ON] = GetPlayerState(GetOwningPlayer(u), PLAYER_STATE_RESOURCE_GOLD)
            set NB_OL[NB_ON] = GetPlayerState(GetOwningPlayer(u), PLAYER_STATE_RESOURCE_LUMBER)
            set NB_ON = NB_ON + 1
            call TimerStart(NB_Soon, 0.0, false, function NB_Later)
        endif
        set u = null
    elseif o == NB_OrdOut then
        // she is called out: the second hold must not keep her
        set u = GetTriggerUnit()
        if NB_Rules(GetUnitTypeId(u)) then
            call UnitRemoveAbility(u, 'AQhd')
            set o = LoadInteger(NB_HT, GetHandleId(u), 2) - 1
            if o >= 0 and o < NB_BN and NB_BU[o] == u and NB_BQ[o] != null then
                call SaveReal(NB_HT, GetHandleId(NB_BQ[o]), 34, NB_Now + 1.0)
            endif
        endif
        set u = null
    endif
    return false
endfunction

function NB_OnPoint takes nothing returns boolean
    if GetIssuedOrderId() == 851980 and not NB_Own and GetUnitTypeId(GetTriggerUnit()) == 'nN25' then
        call NB_Rally(GetTriggerUnit(), GetOrderPointX(), GetOrderPointY())
    endif
    return false
endfunction

function NB_OnTarget takes nothing returns boolean
    local integer o = GetIssuedOrderId()
    local unit g
    local unit u
    if o == 851980 then
        if not NB_Own and GetUnitTypeId(GetTriggerUnit()) == 'nN25' and GetOrderTarget() != null then
            call NB_Rally(GetTriggerUnit(), GetWidgetX(GetOrderTarget()), GetWidgetY(GetOrderTarget()))
        endif
        return false
    endif
    if o != NB_OrdSmart then
        return false
    endif
    set g = GetOrderTargetUnit()
    if g != null and GetUnitTypeId(g) == 'nN32' then
        set u = GetTriggerUnit()
        if not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING) and IsUnitAlly(u, GetOwningPlayer(g)) and LoadInteger(NB_HT, GetHandleId(g), 3) > 0 then
            call SaveUnitHandle(NB_HT, GetHandleId(u), 4, g)
            call GroupAddUnit(NB_Walk, u)
            set NB_WalkN = NB_WalkN + 1
        endif
        set u = null
    endif
    set g = null
    return false
endfunction

//---------------------------------------------------------------------------  Trapdoor Spiders
function NB_TrapDrop takes integer i returns nothing
    set NB_SN = NB_SN - 1
    loop
        // the oldest stays in front
        exitwhen i >= NB_SN
        set NB_SU[i] = NB_SU[i + 1]
        set i = i + 1
    endloop
    set NB_SU[NB_SN] = null
endfunction

function NB_Bury takes player p, real x, real y returns nothing
    local integer i = 0
    local integer n = 0
    local integer old = -1
    loop
        exitwhen i >= NB_SN
        if GetOwningPlayer(NB_SU[i]) == p then
            set n = n + 1
            if old < 0 then
                set old = i
            endif
        endif
        set i = i + 1
    endloop
    if n >= 8 then
        call RemoveUnit(NB_SU[old])
        call NB_TrapDrop(old)
    endif
    if NB_SN < 300 then
        set NB_SU[NB_SN] = CreateUnit(p, 'nN14', x, y, GetRandomReal(200.0, 340.0))
        call UnitApplyTimedLife(NB_SU[NB_SN], 'BTLF', 240.0)
        call SetUnitAnimation(NB_SU[NB_SN], "birth")
        call QueueUnitAnimation(NB_SU[NB_SN], "stand")
        set NB_SN = NB_SN + 1
    endif
endfunction

// true = it sprang
function NB_Spring takes unit s returns boolean
    local real x = GetUnitX(s)
    local real y = GetUnitY(s)
    local player p = GetOwningPlayer(s)
    local integer n = BZ_Foes(p, x, y, 200.0)
    local integer i = 0
    local boolean near = false
    loop
        exitwhen i >= n or near
        set near = not IsUnitType(BZ_A[i], UNIT_TYPE_FLYING)
        set i = i + 1
    endloop
    if near then
        set n = BZ_Foes(p, x, y, 300.0)
        set i = 0
        loop
            exitwhen i >= n
            call NB_Stun(s, BZ_A[i], 1)
            call NB_Web(s, BZ_A[i], 2)
            set i = i + 1
        endloop
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Bite.mdl", x, y))
        call VD_Fx("war3mapImported\\Nerubian\\Web.mdl", x, y, 5.0)
        call UnitRemoveAbility(s, 'Apiv')
        call KillUnit(s)
    endif
    set p = null
    return near
endfunction

function NB_Traps takes nothing returns nothing
    local integer n = NB_SN / 2 + 1
    loop
        exitwhen n <= 0 or NB_SN == 0
        if NB_SNext >= NB_SN then
            set NB_SNext = 0
        endif
        if not VD_Alive(NB_SU[NB_SNext]) then
            call NB_TrapDrop(NB_SNext)
        elseif NB_Spring(NB_SU[NB_SNext]) then
            call NB_TrapDrop(NB_SNext)
        else
            set NB_SNext = NB_SNext + 1
        endif
        set n = n - 1
    endloop
endfunction

//---------------------------------------------------------------------------  places a spell lies on
// kind 1 Regurgitate, 2 Sea of Bile, 3 Whiteout, 4 Grave Frost; d damage each period; aura: level of the slowing ground
// (AQza, 0 = none) a dummy holds there
function NB_Zone takes integer kind, unit c, real x, real y, real r, real d, real period, real dur, integer aura, effect fx returns nothing
    local unit u
    if aura > 0 then
        set u = CreateUnit(GetOwningPlayer(c), 'h0I0', x, y, 0.0)
        call UnitAddAbility(u, 'AQza')
        call SetUnitAbilityLevel(u, 'AQza', aura)
        call UnitApplyTimedLife(u, 'BTLF', dur)
        set u = null
    endif
    if kind == 0 or NB_ZN >= 100 then
        call DestroyEffect(fx)
        return
    endif
    set NB_ZK[NB_ZN] = kind
    set NB_ZU[NB_ZN] = c
    set NB_ZX[NB_ZN] = x
    set NB_ZY[NB_ZN] = y
    set NB_ZR[NB_ZN] = r
    set NB_ZD[NB_ZN] = d
    set NB_ZP[NB_ZN] = period
    set NB_ZT[NB_ZN] = NB_Now + 0.5
    set NB_ZE[NB_ZN] = NB_Now + dur + 0.1
    set NB_ZF[NB_ZN] = fx
    set NB_ZN = NB_ZN + 1
endfunction

function NB_ZoneStep takes integer i returns nothing
    local unit c = NB_ZU[i]
    local player p = GetOwningPlayer(c)
    local integer kind = NB_ZK[i]
    local integer n
    local integer k = 0
    local real x = NB_ZX[i]
    local real y = NB_ZY[i]
    local real a
    local real r = NB_ZR[i]
    local unit u
    if kind == 4 then
        // Grave Frost: a burst somewhere in the area
        set a = GetRandomReal(0.0, 2.0 * bj_PI)
        set r = r * SquareRoot(GetRandomReal(0.0, 1.0))
        set x = x + r * Cos(a)
        set y = y + r * Sin(a)
        set r = 150.0
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\FrostBurst.mdl", x, y))
    endif
    set n = BZ_Foes(p, x, y, r)
    loop
        exitwhen k >= n
        set u = BZ_A[k]
        if kind == 3 or not IsUnitType(u, UNIT_TYPE_FLYING) then
            call BZ_Hurt(c, u, NB_ZD[i])
            if kind == 4 then
                call BZ_Slow(u, 1, 3.0)
            endif
        endif
        set k = k + 1
    endloop
    if kind == 2 then
        call GroupEnumUnitsInRange(NB_G, x, y, r + 100.0, null)
        set BZ_Busy = true
        loop
            set u = FirstOfGroup(NB_G)
            exitwhen u == null
            call GroupRemoveUnit(NB_G, u)
            if IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) then
                call UnitDamageTarget(c, u, 40.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        set BZ_Busy = false
    endif
    set c = null
    set p = null
    set u = null
endfunction

function NB_Zones takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NB_ZN
        if NB_ZT[i] <= NB_Now and GetUnitTypeId(NB_ZU[i]) != 0 then
            set NB_ZT[i] = NB_ZT[i] + NB_ZP[i]
            call NB_ZoneStep(i)
        endif
        if NB_ZE[i] <= NB_Now then
            call DestroyEffect(NB_ZF[i])
            set NB_ZN = NB_ZN - 1
            set NB_ZK[i] = NB_ZK[NB_ZN]
            set NB_ZU[i] = NB_ZU[NB_ZN]
            set NB_ZX[i] = NB_ZX[NB_ZN]
            set NB_ZY[i] = NB_ZY[NB_ZN]
            set NB_ZR[i] = NB_ZR[NB_ZN]
            set NB_ZD[i] = NB_ZD[NB_ZN]
            set NB_ZT[i] = NB_ZT[NB_ZN]
            set NB_ZP[i] = NB_ZP[NB_ZN]
            set NB_ZE[i] = NB_ZE[NB_ZN]
            set NB_ZF[i] = NB_ZF[NB_ZN]
            set NB_ZU[NB_ZN] = null
            set NB_ZF[NB_ZN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  spells that last on a unit
// kind 1 Host: d damage a second to t and the enemies within 200, then lv + 1 Royal Spiderlings; 2 nectar: d hit points a
// second; 3 Soul Prison: d damage and 10 mana a second, broken when t gets 400 away
function NB_Mark takes integer kind, unit c, unit t, real d, real dur, integer lv, effect fx returns nothing
    if NB_MN >= 200 then
        call DestroyEffect(fx)
        return
    endif
    set NB_MK[NB_MN] = kind
    set NB_MU[NB_MN] = c
    set NB_MV[NB_MN] = t
    set NB_MD[NB_MN] = d
    set NB_MT[NB_MN] = NB_Now + 1.0
    set NB_ME[NB_MN] = NB_Now + dur + 0.1
    set NB_MX[NB_MN] = GetUnitX(t)
    set NB_MY[NB_MN] = GetUnitY(t)
    set NB_ML[NB_MN] = lv
    set NB_MF[NB_MN] = fx
    set NB_MN = NB_MN + 1
endfunction

function NB_MarkStep takes integer i returns nothing
    local unit c = NB_MU[i]
    local unit t = NB_MV[i]
    local integer kind = NB_MK[i]
    if kind == 1 then
        set NB_MX[i] = GetUnitX(t)
        set NB_MY[i] = GetUnitY(t)
        call BZ_Blast(c, NB_MX[i], NB_MY[i], 200.0, NB_MD[i], 0, 0.0, null)
    elseif kind == 2 then
        call BZ_Heal(t, NB_MD[i])
    elseif (GetUnitX(t) - NB_MX[i]) * (GetUnitX(t) - NB_MX[i]) + (GetUnitY(t) - NB_MY[i]) * (GetUnitY(t) - NB_MY[i]) > 160000.0 then
        set NB_ME[i] = NB_Now
    else
        call BZ_Hurt(c, t, NB_MD[i])
        call SetUnitState(t, UNIT_STATE_MANA, RMaxBJ(0.0, GetUnitState(t, UNIT_STATE_MANA) - 10.0))
        call BZ_Slow(t, 2, 1.5)
    endif
    set c = null
    set t = null
endfunction

function NB_Marks takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NB_MN
        if NB_MT[i] <= NB_Now and VD_Alive(NB_MV[i]) and GetUnitTypeId(NB_MU[i]) != 0 then
            set NB_MT[i] = NB_MT[i] + 1.0
            call NB_MarkStep(i)
        endif
        if NB_ME[i] <= NB_Now or not VD_Alive(NB_MV[i]) then
            if NB_MK[i] == 1 and GetUnitTypeId(NB_MU[i]) != 0 then
                call NB_Hatchlings(GetOwningPlayer(NB_MU[i]), 'nN16', NB_ML[i] + 1, NB_MX[i], NB_MY[i], 40.0)
            endif
            call DestroyEffect(NB_MF[i])
            set NB_MN = NB_MN - 1
            set NB_MK[i] = NB_MK[NB_MN]
            set NB_MU[i] = NB_MU[NB_MN]
            set NB_MV[i] = NB_MV[NB_MN]
            set NB_MD[i] = NB_MD[NB_MN]
            set NB_MT[i] = NB_MT[NB_MN]
            set NB_ME[i] = NB_ME[NB_MN]
            set NB_MX[i] = NB_MX[NB_MN]
            set NB_MY[i] = NB_MY[NB_MN]
            set NB_ML[i] = NB_ML[NB_MN]
            set NB_MF[i] = NB_MF[NB_MN]
            set NB_MU[NB_MN] = null
            set NB_MV[NB_MN] = null
            set NB_MF[NB_MN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

// the sacs of a Royal Clutch: a Spiderling every 2 seconds
function NB_Clutches takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NB_CN
        if NB_CT[i] <= NB_Now and NB_CL[i] > 0 and VD_Alive(NB_CU[i]) then
            set NB_CT[i] = NB_CT[i] + 2.0
            set NB_CL[i] = NB_CL[i] - 1
            call NB_Hatchlings(GetOwningPlayer(NB_CU[i]), 'nN16', 1, GetUnitX(NB_CU[i]), GetUnitY(NB_CU[i]), 40.0)
        endif
        if NB_CL[i] <= 0 or not VD_Alive(NB_CU[i]) then
            set NB_CN = NB_CN - 1
            set NB_CU[i] = NB_CU[NB_CN]
            set NB_CL[i] = NB_CL[NB_CN]
            set NB_CT[i] = NB_CT[NB_CN]
            set NB_CU[NB_CN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

function NB_Views takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NB_VN
        if NB_VT[i] <= NB_Now then
            call DestroyFogModifier(NB_VF[i])
            set NB_VN = NB_VN - 1
            set NB_VF[i] = NB_VF[NB_VN]
            set NB_VT[i] = NB_VT[NB_VN]
            set NB_VF[NB_VN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  blows
function NB_RushOff takes unit u returns nothing
    call GroupRemoveUnit(NB_Rush, u)
    call UnitRemoveAbility(u, 'AQrs')
    call RemoveSavedReal(NB_HT, GetHandleId(u), 23)
endfunction

function NB_RushEach takes nothing returns nothing
    if not VD_Alive(GetEnumUnit()) or LoadReal(NB_HT, GetHandleId(GetEnumUnit()), 23) <= NB_Now then
        call NB_RushOff(GetEnumUnit())
    else
        set NB_RushN = NB_RushN + 1
    endif
endfunction

// a blow of the Devourer that dealt d
function NB_DevourerHits takes unit s, unit v, real d returns nothing
    local integer lv = GetUnitAbilityLevel(s, 'AQd2')
    local integer k = GetHandleId(v)
    local integer w
    if lv > 0 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        call BZ_Heal(s, d * (0.06 + 0.06 * I2R(lv)))
    endif
    if LoadReal(NB_HT, k, 20) > NB_Now and LoadInteger(NB_HT, k, 21) == GetHandleId(s) then
        set w = LoadInteger(NB_HT, k, 22)
        call BZ_Heal(s, RMinBJ(15.0 + 15.0 * I2R(w), (0.02 + 0.01 * I2R(w)) * GetUnitState(v, UNIT_STATE_MAX_LIFE)))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", s, "origin"))
    endif
    if GetUnitAbilityLevel(s, 'BHav') > 0 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and GetRandomInt(1, 100) <= 35 then
        call BZ_Hurt(s, v, 45.0)
        call NB_Stun(s, v, 1)
    endif
endfunction

function NB_OnDamage takes nothing returns boolean
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local real a = d
    local integer t
    local integer lv
    if d <= 0.0 or s == null then
        set s = null
        set v = null
        return false
    endif
    if GetUnitTypeId(v) == 'HN01' and GetUnitAbilityLevel(v, 'BHav') > 0 and GetWidgetLife(v) < 0.15 * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
        set a = a * 0.4
    endif
    if not BZ_Busy and BlzGetEventAttackType() != ATTACK_TYPE_NORMAL and IsUnitEnemy(v, GetOwningPlayer(s)) then
        // a blow
        if NB_RushN > 0 then
            if IsUnitInGroup(v, NB_Rush) then
                set a = a * 0.5
            endif
            if IsUnitInGroup(s, NB_Rush) then
                set a = a + 30.0
                call NB_RushOff(s)
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Devour\\DevourEffectArt.mdl", v, "chest"))
            endif
        endif
        set t = GetUnitTypeId(s)
        if t == 'nN04' then
            if not IsUnitType(v, UNIT_TYPE_STRUCTURE) and GetRandomInt(1, 8) == 1 and GetPlayerTechCount(GetOwningPlayer(s), 'RQ09', true) > 0 then
                call NB_Web(s, v, 1)
            endif
        elseif t == 'HN01' then
            call NB_DevourerHits(s, v, a)
        endif
        if GetUnitAbilityLevel(s, 'BHQ7') > 0 and GetUnitState(s, UNIT_STATE_MAX_MANA) > 0.0 then
            set lv = NB_Mind[GetPlayerId(GetOwningPlayer(s))]
            if lv > 0 then
                call SetUnitState(s, UNIT_STATE_MANA, GetUnitState(s, UNIT_STATE_MANA) + a * (0.02 + 0.04 * I2R(lv)))
            endif
        endif
    endif
    if a != d then
        call BlzSetEventDamage(a)
    endif
    set s = null
    set v = null
    return false
endfunction

//---------------------------------------------------------------------------  spells
// a spell that may not be cast is stopped before it costs anything
function NB_OnChannel takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local player p
    local string s = null
    if id == 'AQly' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        if GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) < NB_Price(p) then
            set s = "Not enough gold for an Egg Sac."
        elseif NB_Eggs(p) >= 14 then
            set s = "You have 14 Egg Sacs already."
        elseif not NB_Room(GetSpellTargetX(), GetSpellTargetY()) then
            set s = "There is no room for an Egg Sac there."
        endif
    elseif id == 'AQtu' then
        set c = GetTriggerUnit()
        set p = GetOwningPlayer(c)
        if not NB_IsHall(GetUnitTypeId(GetSpellTargetUnit())) or GetOwningPlayer(GetSpellTargetUnit()) != p then
            set s = "The tunnels lead only to your own Spider Nests."
        endif
    endif
    if s != null then
        call IssueImmediateOrderById(c, VD_OrdStop)
        call VD_Say(p, s)
    endif
    set c = null
    set p = null
    return false
endfunction

// the Queen, the Vizier and the Frostspinner
function NB_HeroSpell takes integer id, unit c, unit t, player p, integer lv, real x, real y returns nothing
    local integer i = 0
    local integer n
    local unit u
    local real a
    local real d
    if id == 'AQd1' then
        // Gaping Wound (the bolt does the damage and the stun)
        set n = GetHandleId(t)
        call SaveReal(NB_HT, n, 20, NB_Now + 12.0)
        call SaveInteger(NB_HT, n, 21, GetHandleId(c))
        call SaveInteger(NB_HT, n, 22, lv)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Bite.mdl", GetUnitX(t), GetUnitY(t)))
    elseif id == 'AQq1' then
        if IsUnitAlly(t, p) then
            call NB_Mark(2, c, t, (60.0 + 100.0 * I2R(lv) + SS_Bonus(c, 1.0)) / 8.0, 8.0, lv, AddSpecialEffectTarget("war3mapImported\\Nerubian\\Nectar.mdl", t, "origin"))
        else
            call NB_Mark(1, c, t, 5.0 + 5.0 * I2R(lv) + SS_Bonus(c, 0.1), 8.0, lv, AddSpecialEffectTarget("Abilities\\Spells\\Other\\Parasite\\ParasiteTarget.mdl", t, "overhead"))
        endif
    elseif id == 'AQq2' then
        // Royal Clutch
        set u = NB_Lay(p, x, y)
        if NB_CN < 50 then
            set NB_CU[NB_CN] = u
            set NB_CL[NB_CN] = 2 + lv
            set NB_CT[NB_CN] = NB_Now + 1.5
            set NB_CN = NB_CN + 1
        endif
    elseif id == 'AQq3' then
        // Molt
        call BZ_Heal(c, 30.0 + 70.0 * I2R(lv) + SS_Bonus(c, 0.8))
        call BZ_Blast(c, GetUnitX(c), GetUnitY(c), 300.0, 30.0 + 50.0 * I2R(lv) + SS_Bonus(c, 0.6), 1, 2.0, null)
        call NB_Hatchlings(p, 'nN16', lv, GetUnitX(c), GetUnitY(c), 40.0)
    elseif id == 'AQq4' then
        call NB_Zone(2, c, x, y, 400.0, 30.0 + SS_Bonus(c, 0.15), 1.0, 12.0, 2, AddSpecialEffect("war3mapImported\\Nerubian\\BilePool.mdl", x, y))
        call BlzSetSpecialEffectScale(NB_ZF[NB_ZN - 1], 2.1)
        call NB_Log("Sea of Bile")
    elseif id == 'AQv1' then
        // Silken Pull
        set a = Atan2(GetUnitY(c) - GetUnitY(t), GetUnitX(c) - GetUnitX(t))
        set d = RMaxBJ(0.0, SquareRoot((GetUnitY(c) - GetUnitY(t)) * (GetUnitY(c) - GetUnitY(t)) + (GetUnitX(c) - GetUnitX(t)) * (GetUnitX(c) - GetUnitX(t))) - 130.0)
        call VD_Fx("war3mapImported\\Nerubian\\Snare.mdl", GetUnitX(t), GetUnitY(t), 0.6)
        if IsUnitAlly(t, p) then
            call BZ_Heal(t, 80.0 + 100.0 * I2R(lv) + SS_Bonus(c, 1.0))
        else
            call BZ_Hurt(c, t, 40.0 + 60.0 * I2R(lv) + SS_Bonus(c, 0.6))
            set d = RMinBJ(d, 175.0 + 75.0 * I2R(lv))
        endif
        if d > 0.0 then
            call NG_Push(t, a, d, 60.0, IsUnitType(t, UNIT_TYPE_FLYING))
        endif
    elseif id == 'AQv3' then
        call NB_Zone(4, c, x, y, 300.0, 10.0 + 20.0 * I2R(lv) + SS_Bonus(c, 0.25), 0.45, 4.1, 0, null)
    elseif id == 'AQv4' then
        // the Heart of the Web
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Pull.mdl", GetUnitX(c), GetUnitY(c)))
        set n = BZ_Foes(p, GetUnitX(c), GetUnitY(c), 500.0)
        loop
            exitwhen i >= n
            set u = BZ_A[i]
            set a = Atan2(GetUnitY(c) - GetUnitY(u), GetUnitX(c) - GetUnitX(u))
            set d = SquareRoot((GetUnitY(c) - GetUnitY(u)) * (GetUnitY(c) - GetUnitY(u)) + (GetUnitX(c) - GetUnitX(u)) * (GetUnitX(c) - GetUnitX(u)))
            call BZ_Hurt(c, u, 150.0 + RMinBJ(150.0, 0.3 * d) + SS_Bonus(c, 0.8))
            call NB_Stun(c, u, 2)
            if d > 150.0 then
                call NG_Push(u, a, d - 130.0, 60.0, IsUnitType(u, UNIT_TYPE_FLYING))
            endif
            set i = i + 1
        endloop
        call NB_Log("the Heart of the Web draws in " + I2S(n))
    elseif id == 'AQf2' then
        // Ice Web
        set d = 150.0 + 50.0 * I2R(lv)
        set n = BZ_Foes(p, x, y, d)
        loop
            exitwhen i >= n
            call NB_Web(c, BZ_A[i], 3)
            set i = i + 1
        endloop
        call NB_Zone(0, c, x, y, d, 0.0, 1.0, 8.0, 3 + lv, null)
        call VD_Fx("war3mapImported\\Nerubian\\IceWeb.mdl", x, y, 8.0)
        call BlzSetSpecialEffectScale(VD_FxE[VD_FxN - 1], d / 200.0)
    elseif id == 'AQf4' then
        call NB_Zone(3, c, x, y, 450.0, 35.0 + SS_Bonus(c, 0.2), 1.0, 10.0, 3, AddSpecialEffect("war3mapImported\\Nerubian\\Whiteout.mdl", x, y))
        call BlzSetSpecialEffectScale(NB_ZF[NB_ZN - 1], 1.5)
        call NB_Log("Whiteout")
    endif
    set u = null
endfunction

function NB_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    local player p
    local integer lv
    local integer n
    local integer i
    local real x
    local real y
    local unit d
    if id < 'AQa0' or id > 'AQzz' then
        return false
    endif
    set c = GetTriggerUnit()
    set t = GetSpellTargetUnit()
    set p = GetOwningPlayer(c)
    set lv = GetUnitAbilityLevel(c, id)
    set x = GetSpellTargetX()
    set y = GetSpellTargetY()
    if id == 'AQly' then
        // an Egg Sac for gold
        set n = NB_Price(p)
        if GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) >= n and NB_Eggs(p) < 14 then
            call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) - n)
            call NB_Lay(p, x, y)
        endif
    elseif id == 'AQtr' then
        call NB_Bury(p, x, y)
    elseif id == 'AQtu' then
        if t != null and NB_Spot(GetUnitX(t), GetUnitY(t), 280.0) then
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Mound.mdl", GetUnitX(c), GetUnitY(c)))
            call SetUnitPosition(c, NB_SX, NB_SY)
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Nerubian\\Mound.mdl", GetUnitX(c), GetUnitY(c)))
        endif
    elseif id == 'AQex' then
        call NB_SetExit(c)
    elseif id == 'AQru' then
        // Wild Rush
        call UnitAddAbility(c, 'AQrs')
        call SaveReal(NB_HT, GetHandleId(c), 23, NB_Now + 8.0)
        call GroupAddUnit(NB_Rush, c)
        set NB_RushN = NB_RushN + 1
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", c, "origin"))
    elseif id == 'AQsu' then
        // Shared Flesh: a share for the others near the target
        call GroupEnumUnitsInRange(NB_G, GetUnitX(t), GetUnitY(t), 250.0, null)
        loop
            set d = FirstOfGroup(NB_G)
            exitwhen d == null
            call GroupRemoveUnit(NB_G, d)
            if d != t and BZ_Friend(d, p) and not IsUnitType(d, UNIT_TYPE_MECHANICAL) then
                call BZ_Heal(d, 12.0)
            endif
        endloop
    elseif id == 'AQpv' then
        // Perceive
        if NB_VN < 60 then
            set NB_VF[NB_VN] = CreateFogModifierRadius(p, FOG_OF_WAR_VISIBLE, x, y, 800.0, true, false)
            call FogModifierStart(NB_VF[NB_VN])
            set NB_VT[NB_VN] = NB_Now + 12.0
            set NB_VN = NB_VN + 1
        endif
        set d = CreateUnit(p, 'h0I0', x, y, 0.0)
        call UnitAddAbility(d, 'AQts')
        call UnitApplyTimedLife(d, 'BTLF', 12.0)
        if IsPlayerAlly(GetLocalPlayer(), p) then
            call PingMinimap(x, y, 2.0)
        endif
    elseif id == 'AQpr' then
        call NB_Mark(3, c, t, 15.0, 10.0, 1, AddSpecialEffectTarget("war3mapImported\\Nerubian\\Snare.mdl", t, "origin"))
        call BZ_Slow(t, 2, 1.5)
    elseif id == 'AQgu' then
        call NB_Zone(1, c, x, y, 300.0, 12.0, 1.0, 8.0, 1, AddSpecialEffect("war3mapImported\\Nerubian\\BilePool.mdl", x, y))
        call BlzSetSpecialEffectScale(NB_ZF[NB_ZN - 1], 1.55)
    else
        call NB_HeroSpell(id, c, t, p, lv, x, y)
    endif
    set c = null
    set t = null
    set p = null
    set d = null
    return false
endfunction

//---------------------------------------------------------------------------  units come and go
// a unit or building of ours that is ready joins its list
function NB_Know takes unit u returns nothing
    local integer t = GetUnitTypeId(u)
    if t == 'nN25' then
        call NB_EggAdd(u)
    elseif NB_Rules(t) then
        call NB_HouseAdd(u)
    elseif t == 'nN32' then
        call NB_TunnelAdd(u)
    elseif t == 'nN12' then
        call GroupAddUnit(NB_Beh, u)
    elseif t == 'HN01' then
        if not IsUnitInGroup(u, NB_Dev) and not IsUnitIllusion(u) then
            call GroupAddUnit(NB_Dev, u)
            set NB_DevN = NB_DevN + 1
        endif
    elseif t == 'HN03' and not IsUnitIllusion(u) then
        call GroupAddUnit(NB_Viz, u)
    endif
endfunction

function NB_OnBuilt takes nothing returns boolean
    local eventid e = GetTriggerEventId()
    local unit u = GetTriggerUnit()
    local integer t = GetUnitTypeId(u)
    if e == EVENT_PLAYER_UNIT_TRAIN_START then
        if t == 'nN25' then
            call NB_SetBusy(u, true)
        endif
    elseif e == EVENT_PLAYER_UNIT_TRAIN_CANCEL then
        if t == 'nN25' then
            // (a sac wrongly taken for free only means that what is left in it is paid back when the first one hatches)
            if not NB_Taking then
                call NB_SetBusy(u, false)
            endif
        endif
    elseif e == EVENT_PLAYER_UNIT_TRAIN_FINISH then
        if t == 'nN25' then
            call NB_Hatched(u, GetTrainedUnit())
        endif
        call NB_Know(GetTrainedUnit())
    elseif e == EVENT_PLAYER_UNIT_CONSTRUCT_START then
        set u = GetConstructingStructure()
        set t = GetUnitTypeId(u)
        if t >= 'nN20' and t <= 'nN32' then
            call SaveBoolean(NB_HT, GetHandleId(u), 8, true)
        endif
    elseif e == EVENT_PLAYER_UNIT_CONSTRUCT_FINISH then
        set u = GetConstructedStructure()
        call RemoveSavedBoolean(NB_HT, GetHandleId(u), 8)
        call NB_Know(u)
    elseif e == EVENT_PLAYER_UNIT_UPGRADE_START or e == EVENT_PLAYER_UNIT_RESEARCH_START then
        if NB_Rules(t) then
            call NB_Works(u, true)
        endif
    elseif e == EVENT_PLAYER_UNIT_RESEARCH_FINISH then
        if GetResearched() == 'RQ05' then
            call SetPlayerState(GetOwningPlayer(u), PLAYER_STATE_RESOURCE_FOOD_CAP, GetPlayerState(GetOwningPlayer(u), PLAYER_STATE_RESOURCE_FOOD_CAP) + @FOODSTEP@)
        endif
    else
        // an upgrade is finished or called off
        if NB_Rules(t) then
            call NB_Works(u, false)
        endif
    endif
    set e = null
    set u = null
    return false
endfunction

// Carrion Feast: the dead near a Devourer
function NB_FeastEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer lv = GetUnitAbilityLevel(h, 'AQd3')
    local real a
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(NB_Dev, h)
        set NB_DevN = NB_DevN - 1
    elseif lv > 0 and h != NB_Dead and VD_Alive(h) and IsUnitInRange(h, NB_Dead, 600.0) then
        set a = RMinBJ(15.0 + 30.0 * I2R(lv), (0.02 + 0.03 * I2R(lv)) * GetUnitState(NB_Dead, UNIT_STATE_MAX_LIFE))
        call BZ_Heal(h, a)
        call SetUnitState(h, UNIT_STATE_MANA, GetUnitState(h, UNIT_STATE_MANA) + 0.5 * a)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", h, "origin"))
    endif
    set h = null
endfunction

function NB_OnDeath takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local unit s = GetKillingUnit()
    local integer t = GetUnitTypeId(u)
    local integer k = GetHandleId(u)
    local player p
    if t == 'nN12' and not IsUnitIllusion(u) then
        // Brood
        set p = GetOwningPlayer(u)
        call NB_Hatchlings(p, 'nN13', 3 + 2 * IMinBJ(1, GetPlayerTechCount(p, 'RQ18', true)), GetUnitX(u), GetUnitY(u), 45.0)
        if VD_Alive(LoadUnitHandle(NB_HT, k, 10)) then
            call UnitApplyTimedLife(LoadUnitHandle(NB_HT, k, 10), 'BTLF', 45.0)
        endif
        if VD_Alive(LoadUnitHandle(NB_HT, k, 11)) then
            call UnitApplyTimedLife(LoadUnitHandle(NB_HT, k, 11), 'BTLF', 45.0)
        endif
        call GroupRemoveUnit(NB_Beh, u)
    elseif s != null and GetUnitTypeId(s) == 'nN06' and IsUnitType(u, UNIT_TYPE_FLYING) and IsUnitEnemy(u, GetOwningPlayer(s)) and GetPlayerTechCount(GetOwningPlayer(s), 'RQ11', true) > 0 then
        // Hatching Swarm
        call NB_Hatchlings(GetOwningPlayer(s), 'nN13', 1, GetUnitX(u), GetUnitY(u), 40.0)
    endif
    if NB_DevN > 0 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
        set NB_Dead = u
        call ForGroup(NB_Dev, function NB_FeastEach)
        set NB_Dead = null
    endif
    if t >= 'nN01' and t <= 'nN32' then
        if t == 'nN25' then
            call NB_EggDrop(u)
        elseif NB_Rules(t) then
            call NB_HouseDrop(u)
        elseif t == 'nN32' then
            call NB_TunnelDrop(u)
        endif
        call FlushChildHashtable(NB_HT, k)
    endif
    set u = null
    set s = null
    set p = null
    return false
endfunction

// what no event told of (units made by a script, taken over, bought): one player each time. A Nerubian whose only buildings
// are Egg Sacs loses them: they are no kingdom
function NB_Sweep takes player p returns nothing
    local unit u
    local integer t
    local integer n = 0
    local integer eggs = 0
    call GroupEnumUnitsOfPlayer(NB_G, p, null)
    loop
        set u = FirstOfGroup(NB_G)
        exitwhen u == null
        call GroupRemoveUnit(NB_G, u)
        set t = GetUnitTypeId(u)
        if GetWidgetLife(u) > 0.405 then
            if ((t >= 'nN12' and t <= 'nN32') or t == 'HN01' or t == 'HN03') and not LoadBoolean(NB_HT, GetHandleId(u), 8) then
                call NB_Know(u)
            endif
            if t == 'nN25' then
                set eggs = eggs + 1
            elseif IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                set n = n + 1
            endif
        endif
    endloop
    if n == 0 and eggs > 0 and NB_Is[GetPlayerId(p)] and NB_Now > 60.0 then
        set t = NB_EN - 1
        loop
            exitwhen t < 0
            if t < NB_EN and GetOwningPlayer(NB_EU[t]) == p then
                call KillUnit(NB_EU[t])
            endif
            set t = t - 1
        endloop
    endif
endfunction

//---------------------------------------------------------------------------  the young of the Behemoths
function NB_Follow takes unit b, integer key returns nothing
    local integer k = GetHandleId(b)
    local unit y = LoadUnitHandle(NB_HT, k, 10 + key)
    local real t = LoadReal(NB_HT, k, 12 + key)
    local real d
    local real a
    if not VD_Alive(y) then
        if t <= 0.0 then
            // the first ones come with it
            set t = NB_Now + 30.0
            if not HaveSavedHandle(NB_HT, k, 10 + key) then
                set t = NB_Now
            endif
            call SaveReal(NB_HT, k, 12 + key, t)
        endif
        if t <= NB_Now then
            set y = NB_Young(GetOwningPlayer(b), 'nN15', GetUnitX(b), GetUnitY(b), 0.0)
            call SaveUnitHandle(NB_HT, k, 10 + key, y)
            call SaveReal(NB_HT, k, 12 + key, 0.0)
        endif
    else
        if GetOwningPlayer(y) != GetOwningPlayer(b) then
            call SetUnitOwner(y, GetOwningPlayer(b), true)
        endif
        set d = SquareRoot((GetUnitX(y) - GetUnitX(b)) * (GetUnitX(y) - GetUnitX(b)) + (GetUnitY(y) - GetUnitY(b)) * (GetUnitY(y) - GetUnitY(b)))
        if d > 700.0 or (d > 330.0 and GetUnitCurrentOrder(y) == 0) then
            set a = GetUnitFacing(b) * bj_DEGTORAD + 2.2 + 1.9 * I2R(key)
            call IssuePointOrderById(y, NB_OrdAttack, GetUnitX(b) + 170.0 * Cos(a), GetUnitY(b) + 170.0 * Sin(a))
        endif
    endif
    set y = null
endfunction

function NB_BehemothEach takes nothing returns nothing
    local unit b = GetEnumUnit()
    if not VD_Alive(b) then
        call GroupRemoveUnit(NB_Beh, b)
    elseif not IsUnitHidden(b) and not IsUnitLoaded(b) then
        call NB_Follow(b, 0)
        call NB_Follow(b, 1)
    endif
    set b = null
endfunction

// the best Mind-Eater Aura of each player's own and allied Viziers
function NB_VizierEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer lv = GetUnitAbilityLevel(h, 'AQv2')
    local integer i = 0
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(NB_Viz, h)
    elseif lv > 0 and VD_Alive(h) then
        loop
            exitwhen i >= bj_MAX_PLAYERS
            if lv > NB_Mind2[i] and IsUnitAlly(h, Player(i)) then
                set NB_Mind2[i] = lv
            endif
            set i = i + 1
        endloop
    endif
    set h = null
endfunction

//---------------------------------------------------------------------------  the clock
function NB_Tick takes nothing returns nothing
    local integer n
    local integer part
    set NB_Now = NB_Now + 0.25
    set NB_Ticks = NB_Ticks + 1
    set part = ModuloInteger(NB_Ticks, 4)
    set NB_Sweeps = NB_Sweeps + 1
    if NB_Sweeps >= bj_MAX_PLAYERS then
        set NB_Sweeps = 0
    endif
    call NB_Sweep(Player(NB_Sweeps))
    // each building once a second
    set n = part
    loop
        exitwhen n >= NB_BN
        call NB_House(n)
        set n = n + 4
    endloop
    if part == 0 then
        call ForGroup(NB_In, function NB_InEach)
    elseif part == 1 then
        call ForGroup(NB_Beh, function NB_BehemothEach)
    elseif part == 2 then
        set n = 0
        loop
            exitwhen n >= bj_MAX_PLAYERS
            set NB_Mind2[n] = 0
            set n = n + 1
        endloop
        call ForGroup(NB_Viz, function NB_VizierEach)
        set n = 0
        loop
            exitwhen n >= bj_MAX_PLAYERS
            set NB_Mind[n] = NB_Mind2[n]
            set n = n + 1
        endloop
    endif
    if NB_WalkN > 0 then
        set NB_WalkN = 0
        call ForGroup(NB_Walk, function NB_WalkEach)
    endif
    if NB_RushN > 0 then
        set NB_RushN = 0
        call ForGroup(NB_Rush, function NB_RushEach)
    endif
    if NB_SN > 0 then
        call NB_Traps()
    endif
    if NB_ZN > 0 then
        call NB_Zones()
    endif
    if NB_MN > 0 then
        call NB_Marks()
    endif
    if NB_CN > 0 then
        call NB_Clutches()
    endif
    if NB_VN > 0 then
        call NB_Views()
    endif
endfunction

// up to n more sacs round one of p's halls (or, without one, any building of p that lays)
function NB_Hoard takes player p, integer n returns integer
    local integer i = 0
    local integer k = 0
    local unit b = null
    loop
        exitwhen i >= NB_BN
        if GetOwningPlayer(NB_BU[i]) == p and VD_Alive(NB_BU[i]) and (b == null or NB_IsHall(GetUnitTypeId(NB_BU[i]))) then
            set b = NB_BU[i]
        endif
        set i = i + 1
    endloop
    loop
        exitwhen k >= n or b == null or NB_Eggs(p) >= 14
        exitwhen not NB_Spot(GetUnitX(b), GetUnitY(b), 300.0)
        call NB_Lay(p, NB_SX, NB_SY)
        set k = k + 1
    endloop
    set b = null
    return k
endfunction

//---------------------------------------------------------------------------  start
function NB_StartUnits takes player p, real x, real y returns nothing
    local location l = Location(x, y)
    local unit mine = MeleeFindNearestMine(l, bj_MELEE_MINE_SEARCH_RADIUS)
    local unit u
    local integer gold
    local real a = 0.0
    local real mx = x
    local real my = y
    local real px
    local real py
    call CreateUnit(p, 'nN20', x, y, bj_UNIT_FACING)
    if mine != null then
        set mx = GetUnitX(mine)
        set my = GetUnitY(mine)
        set gold = GetResourceAmount(mine)
        call RemoveUnit(mine)
        set u = CreateUnit(p, 'nN23', mx, my, bj_UNIT_FACING)
        call SetResourceAmount(u, gold)
        set a = Atan2(y - my, x - mx)
    else
        call NB_Log("start: no gold mine near the start")
    endif
    set px = mx + 320.0 * Cos(a)
    set py = my + 320.0 * Sin(a)
    call CreateUnit(p, 'nN02', px, py + 0.8 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nN02', px + 1.2 * 64.0, py - 0.6 * 64.0, bj_UNIT_FACING)
    // the Laborers wait on the other side of the nest
    set mx = x + 320.0 * Cos(a + bj_PI)
    set my = y + 320.0 * Sin(a + bj_PI)
    call CreateUnit(p, 'nN01', mx, my + 0.6 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nN01', mx + 64.0, my - 0.5 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nN01', mx - 64.0, my - 0.5 * 64.0, bj_UNIT_FACING)
    if NB_Spot(x, y, 330.0) then
        call NB_Lay(p, NB_SX, NB_SY)
    endif
    if GetLocalPlayer() == p then
        call SetCameraPosition(px, py)
        call SetCameraQuickPosition(px, py)
    endif
    call RemoveLocation(l)
    set l = null
    set mine = null
    set u = null
endfunction

function NB_StartAll takes nothing returns nothing
    local integer i = 0
    local integer n
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set n = 0
        if NB_Is[i] then
            call NB_StartUnits(p, spawnX[i], spawnY[i])
            set n = 1
        else
            // the Nerubian buildings and heroes belong to the Nerubians alone
            call SetPlayerTechMaxAllowed(p, 'nN01', 0)
        endif
        call SetPlayerTechMaxAllowed(p, 'HN01', n)
        call SetPlayerTechMaxAllowed(p, 'HN02', n)
        call SetPlayerTechMaxAllowed(p, 'HN03', n)
        call SetPlayerTechMaxAllowed(p, 'HN04', n)
        set i = i + 1
    endloop
    set p = null
endfunction

function NB_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    set NB_OrdOut = OrderId("standdown")
    set NB_OrdSmart = OrderId("smart")
    set NB_OrdAttack = OrderId("attack")
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CHANNEL)
    call TriggerAddCondition(t, Condition(function NB_OnChannel))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function NB_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t, Condition(function NB_OnDamage))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_CANCEL)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_CANCEL)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_RESEARCH_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_RESEARCH_FINISH)
    call TriggerAddCondition(t, Condition(function NB_OnBuilt))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(t, Condition(function NB_OnDeath))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_LOADED)
    call TriggerAddCondition(t, Condition(function NB_OnLoaded))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(t, Condition(function NB_OnOrder))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_POINT_ORDER)
    call TriggerAddCondition(t, Condition(function NB_OnPoint))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_TARGET_ORDER)
    call TriggerAddCondition(t, Condition(function NB_OnTarget))
    call TimerStart(CreateTimer(), 0.25, true, function NB_Tick)
    set t = null
endfunction
