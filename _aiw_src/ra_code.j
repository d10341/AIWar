//===========================================================================
//  Computer players of the Void and the Highborne (ra_code.j; the tables come from ra_data.py)
//  Blizzard's AI scripts know the stock halls, workers and buildings by name, so these two races get their economy
//  from here: one player's turn every quarter second, each player about once a second.
//  * RA_StartAI (in place of MeleeStartingAI): the stock races as before; Void / Highborne computers start the small
//    void.ai / highborne.ai (gen_ai.py: hero and army only, no workers and no buildings) and this module
//  * a turn: count everything once (RA_CountAll), then the race's plan (RA_PlanVoid / RA_PlanHigh) from the top. A step
//    it cannot pay yet keeps its price back and the steps below only get what is left, so the important things come first
//  * workers: RA_Workers (gold 5 to a mine, lumber, builders), RA_WoodStep (the Voidlings that eat trees)
//  * heroes: RA_HeroTick learns, casts (the CH_ table, rows 27-34) and revives them
//  * the army itself is moved by the team commander (AW_...) like every other computer's; RA_Clear takes it to the
//    creeps on a gold mine the player wants while the commander has nothing for it
//===========================================================================

function RA_Log takes integer p, string s returns nothing
    if RA_Debug then
        set RA_Note = "P" + I2S(p) + " " + s
        call ExecuteFunc(RA_NoteFn)
    endif
endfunction

function RA_Alive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_DEAD)
endfunction

function RA_K takes integer id returns integer
    return LoadInteger(RA_HT, 1, id)
endfunction

// how many of a type (finished, begun, in training), and whether a finished one is there
function RA_Num takes integer id returns integer
    return RA_C[LoadInteger(RA_HT, 1, id)]
endfunction

function RA_Has takes integer id returns boolean
    return RA_D[LoadInteger(RA_HT, 1, id)] > 0
endfunction

//---------------------------------------------------------------------------  tables
// kinds: 1 worker, 2 fighting unit, 3 hero, 4 building, 5 building made by upgrading another, 6 technology
function RA_Row takes integer id, integer kind, integer gold, integer lumber, integer food, integer made, integer time, integer mk, integer tier, integer rq, integer size, integer gives, boolean blight returns nothing
    set RA_N = RA_N + 1
    call SaveInteger(RA_HT, 1, id, RA_N)
    set RA_Id[RA_N] = id
    set RA_Kd[RA_N] = kind
    set RA_Gd[RA_N] = gold
    set RA_Lm[RA_N] = lumber
    set RA_Gm[RA_N] = 0
    set RA_Ln[RA_N] = 0
    set RA_Fd[RA_N] = food
    set RA_Fm[RA_N] = made
    set RA_Tm[RA_N] = time
    set RA_Mk[RA_N] = LoadInteger(RA_HT, 1, mk)
    set RA_Rt[RA_N] = tier
    set RA_Rq[RA_N] = LoadInteger(RA_HT, 1, rq)
    set RA_Sz[RA_N] = size
    set RA_Gt[RA_N] = gives
    set RA_Bl[RA_N] = blight
    set RA_Cl[RA_N] = RA_N
    if kind == 5 then
        set RA_Cl[RA_N] = RA_Cl[RA_Mk[RA_N]]
    elseif kind == 2 or kind == 3 then
        set RA_Tr[RA_Mk[RA_N]] = true
    endif
endfunction

// the technology of the last row: what each further level costs on top
function RA_More takes integer gold, integer lumber returns nothing
    set RA_Gm[RA_N] = gold
    set RA_Ln[RA_N] = lumber
endfunction

function RA_Mix takes integer kin, integer style, integer id, integer weight returns nothing
    local integer m = kin * 4 + style
    set RA_MixK[m * 16 + RA_MixN[m]] = RA_K(id)
    set RA_MixW[m * 16 + RA_MixN[m]] = weight
    set RA_MixN[m] = RA_MixN[m] + 1
endfunction

//@@RA_DATA@@

//---------------------------------------------------------------------------  what happens to the buildings
function RA_Ours takes unit u returns boolean
    local integer p = GetPlayerId(GetOwningPlayer(u))
    return p < 12 and RA_Race[p] > 0
endfunction

// a building was begun: its builder's errand is over (a Naaru is free at once, a Servant stays until it stands)
function RA_OnBegun takes nothing returns nothing
    local unit u = GetConstructingStructure()
    local integer p = GetPlayerId(GetOwningPlayer(u))
    local integer h = GetHandleId(u)
    local integer k
    local integer j
    local integer best = -1
    local real bd = 1000000.0
    local real d
    if RA_Ours(u) then
        call FlushChildHashtable(RA_HT, h)
        call GroupAddUnit(RA_Cons, u)
        set k = RA_K(GetUnitTypeId(u))
        set j = p * 4
        loop
            exitwhen j > p * 4 + 3
            if RA_PdU[j] != null and RA_PdK[j] == k then
                set d = CM_Dist(RA_PdX[j], RA_PdY[j], GetUnitX(u), GetUnitY(u))
                if d < bd then
                    set bd = d
                    set best = j
                endif
            endif
            set j = j + 1
        endloop
        if best >= 0 then
            call SaveUnitHandle(RA_HT, h, 8, RA_PdU[best])
            if RA_Race[p] == 1 then
                call SaveInteger(RA_HT, GetHandleId(RA_PdU[best]), 1, 0)
            endif
            set RA_PdU[best] = null
            set RA_Bad[p * 128 + k] = 0
            set RA_Spt[p * 128 + k] = 0
        endif
        call SaveReal(RA_HT, h, 10, RA_T)
        if RA_Debug then
            call RA_Log(p, "begins " + GetUnitName(u) + " at " + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))))
        endif
    endif
    set u = null
endfunction

function RA_OnBuilt takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local unit w
    if RA_Ours(u) then
        call GroupRemoveUnit(RA_Cons, u)
        set w = LoadUnitHandle(RA_HT, GetHandleId(u), 8)
        if w != null and LoadInteger(RA_HT, GetHandleId(w), 1) == 3 then
            // its Servant is free (a Naaru has long been at something else)
            call SaveInteger(RA_HT, GetHandleId(w), 1, 0)
        endif
        if RA_Debug then
            call RA_Log(GetPlayerId(GetOwningPlayer(u)), "finished " + GetUnitName(u))
        endif
    endif
    set u = null
    set w = null
endfunction

function RA_OnCancelled takes nothing returns nothing
    if RA_Ours(GetTriggerUnit()) then
        call GroupRemoveUnit(RA_Cons, GetTriggerUnit())
    endif
endfunction

// training, research or an upgrade: the game took the order (...START), or the building is free again (...FINISH, ...CANCEL)
function RA_OnMake takes nothing returns nothing
    if RA_Ours(GetTriggerUnit()) then
        call SaveBoolean(RA_HT, GetHandleId(GetTriggerUnit()), 6, true)
    endif
endfunction

function RA_OnMade takes nothing returns nothing
    if RA_Ours(GetTriggerUnit()) then
        call SaveInteger(RA_HT, GetHandleId(GetTriggerUnit()), 4, 0)
    endif
endfunction

function RA_OnTrained takes nothing returns nothing
    if RA_Ours(GetTriggerUnit()) then
        call SaveInteger(RA_HT, GetHandleId(GetTriggerUnit()), 4, 0)
        call FlushChildHashtable(RA_HT, GetHandleId(GetTrainedUnit()))
    endif
endfunction

function RA_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if RA_Ours(u) then
        call GroupRemoveUnit(RA_Work, u)
        call GroupRemoveUnit(RA_Cons, u)
        if not IsUnitType(u, UNIT_TYPE_HERO) then
            call FlushChildHashtable(RA_HT, GetHandleId(u))
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------------------  counting
// an order the game did not carry out: three in a row and the type waits a while
function RA_Refused takes integer p, integer k, string why returns nothing
    local integer z = p * 128 + k
    set RA_Bad[z] = RA_Bad[z] + 1
    if RA_Debug then
        call RA_Log(p, GetObjectName(RA_Id[k]) + " " + why + " (" + I2S(RA_Bad[z]) + "), gold " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)) + " lumber " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)) + " food " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)) + "/" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP)))
    endif
    if RA_Bad[z] >= 3 then
        set RA_Bad[z] = 0
        set RA_Blk[z] = RA_T + 15.0
    endif
endfunction

function RA_CountBuilding takes integer p, unit u, integer k, integer h returns nothing
    local integer c = RA_Cl[k]
    local integer b
    if IsUnitInGroup(u, RA_Cons) then
        set RA_C[c] = RA_C[c] + 1
        set RA_Soon = RA_Soon + RA_Fm[k]
        if RA_KN < 24 then
            set RA_KU[RA_KN] = u
            set RA_KN = RA_KN + 1
        endif
        return
    endif
    set b = LoadInteger(RA_HT, h, 4)
    if b > 0 then
        if not LoadBoolean(RA_HT, h, 6) and RA_T - LoadReal(RA_HT, h, 7) > 2.5 then
            call SaveInteger(RA_HT, h, 4, 0)
            call RA_Refused(p, b, "was not started")
            set b = 0
        elseif RA_T > LoadReal(RA_HT, h, 5) then
            // no word that it is done: free again
            call SaveInteger(RA_HT, h, 4, 0)
            set b = 0
        endif
    endif
    if b > 0 and RA_Kd[b] == 5 then
        // on its way to the next form: the old one until then (the game may already show the new type)
        set k = RA_Mk[b]
        set RA_C[b] = RA_C[b] + 1
        set RA_Soon = RA_Soon + RA_Fm[b] - RA_Fm[k]
    elseif b > 0 then
        set RA_C[b] = RA_C[b] + 1
        if RA_Kd[b] == 6 then
            set RA_Techs = RA_Techs + 1
        endif
    endif
    set RA_C[c] = RA_C[c] + 1
    set RA_D[c] = RA_D[c] + 1
    if RA_Kd[k] == 5 then
        set RA_C[k] = RA_C[k] + 1
        set RA_D[k] = RA_D[k] + 1
    endif
    if RA_Gt[k] > 0 then
        if RA_Gt[k] > RA_Tier then
            set RA_Tier = RA_Gt[k]
        endif
        if not RA_Alive(RA_Home[p]) then
            set RA_Home[p] = u
            set RA_HX[p] = GetUnitX(u)
            set RA_HY[p] = GetUnitY(u)
        endif
    endif
    if RA_BN < 120 then
        set RA_BU[RA_BN] = u
        set RA_BK[RA_BN] = k
        set RA_BB[RA_BN] = b
        set RA_BN = RA_BN + 1
        if b == 0 then
            // idle: by class, and from 128 on by the very type
            set RA_Idle[c] = RA_Idle[c] + 1
            set RA_Idle[k + 128] = RA_Idle[k + 128] + 1
        endif
    endif
endfunction

function RA_CountAll takes integer p returns nothing
    local unit u
    local integer k
    local integer h
    local integer i = 1
    set RA_Techs = 0
    set RA_Lords = 0
    set RA_ArmyF = 0
    set RA_Save = false
    loop
        exitwhen i > RA_N
        set RA_C[i] = 0
        set RA_D[i] = 0
        set RA_Idle[i] = 0
        set RA_Idle[i + 128] = 0
        if RA_Kd[i] == 6 then
            set RA_C[i] = GetPlayerTechCount(Player(p), RA_Id[i], true)
            set RA_D[i] = RA_C[i]
            set RA_Techs = RA_Techs + RA_C[i]
        endif
        set i = i + 1
    endloop
    set RA_BN = 0
    set RA_KN = 0
    set RA_WN = 0
    set RA_VN = 0
    set RA_HN = 0
    set RA_Soon = 0
    set RA_Tier = 1
    call GroupEnumUnitsOfPlayer(RA_G, Player(p), null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null
        call GroupRemoveUnit(RA_G, u)
        set k = LoadInteger(RA_HT, 1, GetUnitTypeId(u))
        if (k == 0 or RA_Kd[k] == 3) and IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and not IsUnitHidden(u) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            // every hero counts against the slots, the hired ones too (as HL_Count sees them)
            set RA_Lords = RA_Lords + 1
        endif
        if k > 0 and not IsUnitIllusion(u) then
            set h = GetHandleId(u)
            if RA_Kd[k] == 3 then
                // a fallen hero still holds its place
                set RA_C[k] = RA_C[k] + 1
                set RA_D[k] = RA_D[k] + 1
                if RA_HN < 8 then
                    set RA_HU[RA_HN] = u
                    set RA_HK[RA_HN] = k
                    set RA_HN = RA_HN + 1
                endif
            elseif GetWidgetLife(u) > 0.405 then
                if RA_Kd[k] >= 4 then
                    call RA_CountBuilding(p, u, k, h)
                else
                    set RA_C[k] = RA_C[k] + 1
                    set RA_D[k] = RA_D[k] + 1
                    if RA_Kd[k] == 1 then
                        if RA_WN < 80 then
                            set RA_WU[RA_WN] = u
                            set RA_WJ[RA_WN] = LoadInteger(RA_HT, h, 1)
                            set RA_WN = RA_WN + 1
                        endif
                    else
                        if not IsUnitInGroup(u, RA_Work) then
                            set RA_ArmyF = RA_ArmyF + RA_Fd[k]
                        endif
                        if GetUnitTypeId(u) == 'uV02' and RA_VN < 80 then
                            set RA_VU[RA_VN] = u
                            set RA_VN = RA_VN + 1
                        endif
                    endif
                endif
            endif
        endif
    endloop
    set RA_Go = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
    set RA_Lu = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)
    set RA_FoodU = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)
    set RA_FoodC = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP)
endfunction

// the workers sent to build: still on their way, or was it for nothing?
function RA_PendCheck takes integer p returns nothing
    local integer j = p * 4
    local integer k
    local integer o
    local integer z
    local string why
    set RA_PN = 0
    loop
        exitwhen j > p * 4 + 3
        if RA_PdU[j] != null then
            set k = RA_PdK[j]
            set z = p * 128 + k
            set o = GetUnitCurrentOrder(RA_PdU[j])
            set why = null
            if not RA_Alive(RA_PdU[j]) then
                set why = "lost its builder"
                set RA_Blk[z] = RA_T + 20.0
            elseif RA_T - RA_PdT[j] > RA_PdL[j] then
                set why = "was never reached"
                call IssueImmediateOrder(RA_PdU[j], "stop")
            elseif RA_T - RA_PdT[j] > 2.0 and (o == 0 or o == 852018 or o == 851971 or o == 851972) then
                set why = "was given up by the builder"
            endif
            if why != null then
                if (RA_Gt[k] > 0 or RA_Id[k] == 'uV23') and CM_Dist(RA_PdX[j], RA_PdY[j], RA_HX[p], RA_HY[p]) > 2500.0 then
                    // a new mine nobody gets to: the next one
                    set RA_XD[p] = CM_Dist(RA_PdX[j], RA_PdY[j], RA_HX[p], RA_HY[p]) + 1.0
                    if RA_Gt[k] > 0 then
                        // (the hall stands beside its mine)
                        set RA_XD[p] = RA_XD[p] + 700.0
                    endif
                    set RA_XM[p] = null
                endif
                set RA_Spt[z] = RA_PdS[j] + 1
                if RA_Alive(RA_PdU[j]) then
                    call SaveInteger(RA_HT, GetHandleId(RA_PdU[j]), 1, 0)
                endif
                set RA_PdU[j] = null
                call RA_Refused(p, k, why)
            else
                set RA_PN = RA_PN + 1
                set RA_C[k] = RA_C[k] + 1
                set RA_Go = RA_Go - RA_Gd[k]
                set RA_Lu = RA_Lu - RA_Lm[k]
                set RA_Soon = RA_Soon + RA_Fm[k]
            endif
        endif
        set j = j + 1
    endloop
endfunction

//---------------------------------------------------------------------------  building
// spot c around the base: rings of 12, 16, 20 ... places, 192 apart, the first ones behind the hall (seen from the mine)
function RA_Spot takes integer p, integer c returns nothing
    local integer n = 12
    local real d = 512.0
    local real a
    loop
        exitwhen c < n
        set c = c - n
        set n = n + 4
        set d = d + 192.0
    endloop
    set a = I2R((c + 1) / 2) * 6.28318 / I2R(n)
    if ModuloInteger(c, 2) == 0 then
        set a = -a
    endif
    set a = a + RA_HA[p]
    set RA_SX = I2R(R2I((RA_HX[p] + d * Cos(a)) / 64.0)) * 64.0
    set RA_SY = I2R(R2I((RA_HY[p] + d * Sin(a)) / 64.0)) * 64.0
endfunction

// room for building k at (x, y)? Not on the way between hall and mine, a lane to every neighbour, the Void on its blight
function RA_SpotOk takes integer p, integer k, real x, real y returns boolean
    local real s = I2R(RA_Sz[k])
    local real dx = RA_MX[p] - RA_HX[p]
    local real dy = RA_MY[p] - RA_HY[p]
    local real t = dx * dx + dy * dy
    local boolean ok = true
    local unit u
    local integer q = p * 4
    // the places other builders are on their way to
    loop
        exitwhen q > p * 4 + 3
        if RA_PdU[q] != null then
            set t = s + I2R(RA_Sz[RA_PdK[q]]) + 64.0
            if RAbsBJ(RA_PdX[q] - x) < t and RAbsBJ(RA_PdY[q] - y) < t then
                return false
            endif
        endif
        set q = q + 1
    endloop
    set t = dx * dx + dy * dy
    if RA_Bl[k] then
        if not (IsPointBlighted(x, y) and IsPointBlighted(x - s, y - s) and IsPointBlighted(x + s, y - s) and IsPointBlighted(x - s, y + s) and IsPointBlighted(x + s, y + s)) then
            return false
        endif
    endif
    if t > 1.0 then
        set t = ((x - RA_HX[p]) * dx + (y - RA_HY[p]) * dy) / t
        if t < 0.0 then
            set t = 0.0
        elseif t > 1.0 then
            set t = 1.0
        endif
        set dx = RA_HX[p] + t * dx - x
        set dy = RA_HY[p] + t * dy - y
        if dx * dx + dy * dy < (224.0 + s) * (224.0 + s) then
            return false
        endif
    endif
    call GroupEnumUnitsInRange(RA_G2, x, y, 480.0 + s, null)
    loop
        set u = FirstOfGroup(RA_G2)
        exitwhen u == null or not ok
        call GroupRemoveUnit(RA_G2, u)
        if IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            set q = LoadInteger(RA_HT, 1, GetUnitTypeId(u))
            set t = 144.0
            if q > 0 then
                set t = I2R(RA_Sz[q])
            endif
            if RA_Tight[p * 128 + k] then
                set t = t - 32.0
            elseif s >= 128.0 or t >= 128.0 then
                set t = t + 32.0
            endif
            set t = t + s + 64.0
            if RAbsBJ(GetUnitX(u) - x) < t and RAbsBJ(GetUnitY(u) - y) < t then
                set ok = false
            endif
        endif
    endloop
    return ok
endfunction

// a worker to spare for a building at (x, y): an idle one, else from the lumber, else from the gold
function RA_Builder takes real x, real y returns integer
    local integer i = 0
    local integer best = -1
    local real bd = 1000000.0
    local real d
    loop
        exitwhen i >= RA_WN
        if RA_WJ[i] < 3 and not IsUnitHidden(RA_WU[i]) then
            set d = CM_Dist(GetUnitX(RA_WU[i]), GetUnitY(RA_WU[i]), x, y)
            if RA_WJ[i] == 1 then
                set d = d + 4000.0
            elseif RA_WJ[i] == 2 then
                set d = d + 1200.0
            endif
            if d < bd then
                set bd = d
                set best = i
            endif
        endif
        set i = i + 1
    endloop
    return best
endfunction

// worker i goes to raise k at (x, y) (on the gold mine m when it is given); false when the game refuses
function RA_Send takes integer p, integer k, integer i, real x, real y, unit m, integer spot returns boolean
    local integer j = p * 4
    local unit w = RA_WU[i]
    local boolean ok
    loop
        exitwhen j > p * 4 + 3 or RA_PdU[j] == null
        set j = j + 1
    endloop
    if j > p * 4 + 3 then
        set w = null
        return false
    endif
    if m != null then
        set ok = IssueTargetOrderById(w, RA_Id[k], m)
        if not ok then
            set ok = IssueBuildOrderById(w, RA_Id[k], x, y)
        endif
    else
        set ok = IssueBuildOrderById(w, RA_Id[k], x, y)
    endif
    if ok then
        set RA_PdU[j] = w
        set RA_PdK[j] = k
        set RA_PdS[j] = spot
        set RA_PdT[j] = RA_T
        set RA_PdL[j] = 25.0 + CM_Dist(GetUnitX(w), GetUnitY(w), x, y) / 100.0
        set RA_PdX[j] = x
        set RA_PdY[j] = y
        set RA_PN = RA_PN + 1
        set RA_WJ[i] = 3
        call SaveInteger(RA_HT, GetHandleId(w), 1, 3)
        set RA_Soon = RA_Soon + RA_Fm[k]
    endif
    set w = null
    return ok
endfunction

function RA_Build takes integer p, integer k returns boolean
    local integer z = p * 128 + k
    local integer c = RA_Spt[z]
    local integer i
    if RA_PN > RA_L or RA_Tries >= 8 then
        return false
    endif
    set i = RA_Builder(RA_HX[p], RA_HY[p])
    if i < 0 then
        return false
    endif
    if RA_Gt[k] > 0 then
        // the main hall again: where it stood
        if RA_Send(p, k, i, RA_HX[p], RA_HY[p], null, -1) then
            return true
        endif
    endif
    loop
        exitwhen RA_Tries >= 8 or c >= 168
        call RA_Spot(p, c)
        if RA_SpotOk(p, k, RA_SX, RA_SY) then
            if RA_Send(p, k, i, RA_SX, RA_SY, null, c) then
                return true
            endif
        endif
        set c = c + 1
        set RA_Tries = RA_Tries + 1
    endloop
    if c >= 168 then
        // once more with narrower lanes, then a while later
        set c = 0
        if RA_Tight[z] then
            set RA_Blk[z] = RA_T + 40.0
            if RA_Debug then
                call RA_Log(p, "no room for " + GetObjectName(RA_Id[k]))
            endif
        endif
        set RA_Tight[z] = not RA_Tight[z]
    endif
    set RA_Spt[z] = c
    return false
endfunction

//---------------------------------------------------------------------------  buying
function RA_Ready takes integer k returns boolean
    local integer t = RA_Rt[k]
    if RA_Kd[k] == 6 then
        // technologies: a tier for each level (hundreds, tens, ones = level 3, 2, 1)
        if RA_C[k] == 1 then
            set t = t / 10
        elseif RA_C[k] >= 2 then
            set t = t / 100
        endif
        set t = ModuloInteger(t, 10)
        if RA_C[k] > RA_D[k] then
            return false
        endif
    endif
    if RA_Tier < t then
        return false
    endif
    return RA_Rq[k] == 0 or RA_D[RA_Rq[k]] > 0
endfunction

// a finished building of the class (exact: of the very type) with nothing to do, or -1
function RA_Free takes integer k, boolean exact returns integer
    local integer i = 0
    // (counted by class - the first of a line of halls - or, for the next hall, by the type itself)
    if (exact and RA_Idle[k + 128] == 0) or (not exact and RA_Idle[k] == 0) then
        return -1
    endif
    loop
        exitwhen i >= RA_BN
        if RA_BB[i] == 0 and (RA_BK[i] == k or (not exact and RA_Cl[RA_BK[i]] == k)) then
            return i
        endif
        set i = i + 1
    endloop
    return -1
endfunction

function RA_Make takes integer p, integer k returns boolean
    local integer i
    local integer h
    if RA_Kd[k] == 4 then
        return RA_Build(p, k)
    endif
    set i = RA_Free(RA_Mk[k], RA_Kd[k] == 5)
    if i < 0 then
        return false
    endif
    if RA_Fd[k] > 0 and RA_FoodU + RA_Fd[k] > RA_FoodC then
        return false
    endif
    // noted down before the order: the game may report the start while the order still runs
    set h = GetHandleId(RA_BU[i])
    call SaveInteger(RA_HT, h, 4, k)
    // (only a net for a lost event: the times in the table are 1.24's and 1.31's are up to 30 s longer. Taken for idle
    // too early, a building went on collecting orders behind the one it was still busy with)
    call SaveReal(RA_HT, h, 5, RA_T + 1.5 * I2R(RA_Tm[k]) + 30.0)
    call SaveBoolean(RA_HT, h, 6, false)
    call SaveReal(RA_HT, h, 7, RA_T)
    if not IssueImmediateOrderById(RA_BU[i], RA_Id[k]) then
        call SaveInteger(RA_HT, h, 4, 0)
        call RA_Refused(p, k, "was refused")
        return false
    endif
    set RA_BB[i] = k
    set RA_Idle[RA_Cl[RA_BK[i]]] = RA_Idle[RA_Cl[RA_BK[i]]] - 1
    set RA_Idle[RA_BK[i] + 128] = RA_Idle[RA_BK[i] + 128] - 1
    set RA_FoodU = RA_FoodU + RA_Fd[k]
    return true
endfunction

// is there gold g and lumber l (what costs none of one does not wait for it)
function RA_Can takes integer g, integer l returns boolean
    return (g <= 0 or RA_Go >= g) and (l <= 0 or RA_Lu >= l)
endfunction

// n of these (a technology: up to level n). Too little money: its price is kept back for it. Technologies keep step
// with the army (one for every eight food of it) and are saved for one at a time
function RA_Want takes integer id, integer n returns nothing
    local integer k = LoadInteger(RA_HT, 1, id)
    local integer g
    local integer l
    local integer more
    if k == 0 or RA_C[k] >= n or RA_T < RA_Blk[RA_P * 128 + k] or not RA_Ready(k) then
        return
    endif
    if RA_Kd[k] != 4 and RA_Free(RA_Mk[k], RA_Kd[k] == 5) < 0 and RA_Gt[k] == 0 then
        // nobody free to make it: no need to save yet (for the next hall it is worth it)
        return
    endif
    if RA_Fd[k] > 0 and RA_FoodU + RA_Fd[k] > RA_FoodC then
        return
    endif
    if RA_Kd[k] == 6 and (RA_Save or RA_Techs * 8 > RA_ArmyF + 8 * RA_L) then
        return
    endif
    loop
        exitwhen RA_C[k] >= n
        set more = 0
        if RA_Kd[k] == 6 then
            set more = RA_C[k]
        endif
        set g = RA_Gd[k] + RA_Gm[k] * more
        set l = RA_Lm[k]
        if RA_Kd[k] == 6 then
            set l = l + RA_Ln[k] * more
        endif
        if not RA_Can(g, l) then
            set RA_Go = RA_Go - g
            set RA_Lu = RA_Lu - l
            set RA_Save = RA_Save or RA_Kd[k] == 6
            return
        endif
        if not RA_Make(RA_P, k) then
            if RA_Kd[k] >= 4 and RA_Kd[k] <= 5 then
                set RA_Go = RA_Go - g
                set RA_Lu = RA_Lu - l
            endif
            return
        endif
        set RA_Go = RA_Go - g
        set RA_Lu = RA_Lu - l
        set RA_C[k] = RA_C[k] + 1
        if RA_Kd[k] == 6 then
            set RA_Techs = RA_Techs + 1
        endif
        exitwhen RA_Kd[k] >= 4
    endloop
endfunction

// food ahead of need: another supply building (id) when the cap, with what is being built, is short of what the
// player's buildings can train and the gold can pay in about a minute
function RA_Supply takes integer id returns nothing
    local integer i = 0
    local integer need = 2 + RA_L
    local integer most = 8
    local integer tries = 0
    loop
        exitwhen i >= RA_BN
        if RA_Gt[RA_BK[i]] > 0 then
            set need = need + 2
        elseif RA_Kd[RA_BB[i]] == 3 then
            // a hero is on its way (its food counts already)
        elseif RA_Tr[RA_Cl[RA_BK[i]]] then
            set need = need + 5
        endif
        set i = i + 1
    endloop
    if RA_L >= 1 then
        set most = 6 + 5 * RA_L * IMaxBJ(1, RA_MN)
    endif
    if RA_Go > 600 then
        set most = most + 8
    endif
    if RA_FoodU < 30 then
        // the first hero
        set need = need + 3
        set most = most + 3
    endif
    set need = RA_FoodU + IMinBJ(need, most)
    if need > 300 then
        set need = 300
    endif
    loop
        exitwhen tries >= 2 or RA_FoodC + RA_Soon >= need
        call RA_Want(id, RA_Num(id) + 1)
        set tries = tries + 1
    endloop
endfunction

// fighting units of the player's style until the food used reaches want
function RA_Recruit takes integer p, integer want returns nothing
    local integer m = (RA_Race[p] * 4 + RA_St[p]) * 16
    local integer n = RA_MixN[RA_Race[p] * 4 + RA_St[p]]
    local integer tries = 0
    local integer i
    local integer k
    local integer best
    local real bs
    local real s
    loop
        exitwhen tries >= 8 or RA_FoodU >= want
        set tries = tries + 1
        set best = 0
        set bs = 1000000.0
        set i = 0
        loop
            exitwhen i >= n
            set k = RA_MixK[m + i]
            if k > 0 and RA_Idle[RA_Mk[k]] > 0 and RA_T >= RA_Blk[p * 128 + k] and RA_Ready(k) then
                set s = I2R((RA_C[k] + 1) * RA_Fd[k]) / I2R(RA_MixW[m + i])
                // short of lumber alone: take what needs less of it
                if s < bs and not (RA_Lm[k] > 0 and RA_Lu < RA_Lm[k] and RA_Go >= RA_Gd[k] + 100) then
                    set bs = s
                    set best = k
                endif
            endif
            set i = i + 1
        endloop
        if best == 0 or not RA_Can(RA_Gd[best], RA_Lm[best]) or RA_FoodU + RA_Fd[best] > RA_FoodC then
            return
        endif
        if not RA_Make(p, best) then
            return
        endif
        set RA_Go = RA_Go - RA_Gd[best]
        set RA_Lu = RA_Lu - RA_Lm[best]
        set RA_C[best] = RA_C[best] + 1
    endloop
endfunction

//---------------------------------------------------------------------------  workers
// the player's gold: the Void's finished siphons, the mines next to the Highborne's finished halls
function RA_Unsafe takes integer p, unit m returns boolean
    local integer h = GetHandleId(m)
    if CM_Dist(GetUnitX(m), GetUnitY(m), RA_HX[p], RA_HY[p]) < 2500.0 then
        // at home the work goes on
        return false
    endif
    if RA_T >= LoadReal(RA_HT, h, 18) then
        call SaveReal(RA_HT, h, 18, RA_T + 4.0)
        if CM_EnemyPow(TeamOf(p), GetUnitX(m), GetUnitY(m), 1300.0) > 3.0 then
            call SaveReal(RA_HT, h, 17, RA_T + 12.0)
        endif
    endif
    return RA_T < LoadReal(RA_HT, h, 17)
endfunction

function RA_FindMines takes integer p returns nothing
    local integer i = 0
    local integer j
    local integer h
    local unit m
    local real d
    local real bd
    set RA_MN = 0
    set RA_MD = 0
    loop
        exitwhen i >= RA_BN
        set m = null
        if RA_Race[p] == 1 then
            // (an empty one falls down by itself, so a standing one has gold)
            if GetUnitTypeId(RA_BU[i]) == 'uV23' then
                set m = RA_BU[i]
            endif
        elseif RA_Gt[RA_BK[i]] > 0 then
            set h = GetHandleId(RA_BU[i])
            set m = LoadUnitHandle(RA_HT, h, 13)
            if (m == null or GetUnitTypeId(m) != 'ngol' or GetResourceAmount(m) <= 0) and RA_T >= LoadReal(RA_HT, h, 14) then
                call SaveReal(RA_HT, h, 14, RA_T + 15.0)
                set m = null
                set bd = 1400.0
                set j = 0
                loop
                    exitwhen j >= RA_NgN
                    if GetUnitTypeId(RA_Ng[j]) == 'ngol' and not IsUnitHidden(RA_Ng[j]) and GetResourceAmount(RA_Ng[j]) > 0 then
                        set d = CM_Dist(GetUnitX(RA_Ng[j]), GetUnitY(RA_Ng[j]), GetUnitX(RA_BU[i]), GetUnitY(RA_BU[i]))
                        if d < bd then
                            set bd = d
                            set m = RA_Ng[j]
                        endif
                    endif
                    set j = j + 1
                endloop
                if m != null then
                    call SaveUnitHandle(RA_HT, h, 13, m)
                endif
            endif
        endif
        if m != null and GetUnitTypeId(m) != 0 and (RA_Race[p] == 1 or GetResourceAmount(m) > 0) and RA_MN < 8 then
            if RA_Unsafe(p, m) then
                set RA_MD = RA_MD + 1
            else
                set RA_MU[RA_MN] = m
                set RA_MW[RA_MN] = 0
                set RA_MN = RA_MN + 1
            endif
        endif
        set i = i + 1
    endloop
    set m = null
endfunction

function RA_ToTree takes unit u returns nothing
    local destructable d = VD_TreeNear(GetUnitX(u), GetUnitY(u), 1300.0)
    if d == null then
        set d = VD_TreeNear(GetUnitX(u), GetUnitY(u), 3200.0)
    endif
    if d == null then
        // no tree near: ask again in a while
        call SaveReal(RA_HT, GetHandleId(u), 3, RA_T + 20.0)
    else
        call IssueTargetOrderById(u, 852018, d)
        call SaveReal(RA_HT, GetHandleId(u), 3, RA_T)
    endif
    set d = null
endfunction

function RA_ToMine takes integer p, unit u, unit m returns nothing
    local integer h = GetHandleId(u)
    local integer way = LoadInteger(RA_HT, h, 15)
    local integer n = 0
    local boolean ok = false
    // "harvest"; when that is refused, or did not keep the worker busy the last time, like a right-click
    loop
        exitwhen ok or n >= 3
        if ModuloInteger(way, 3) == 0 then
            set ok = IssueTargetOrderById(u, 852018, m)
        elseif ModuloInteger(way, 3) == 1 then
            set ok = IssueTargetOrderById(u, 851971, m)
        else
            set ok = IssueTargetOrder(u, "acolyteharvest", m)
        endif
        if not ok then
            set way = way + 1
        endif
        set n = n + 1
    endloop
    call SaveInteger(RA_HT, h, 15, way)
    call SaveInteger(RA_HT, h, 1, 1)
    call SaveUnitHandle(RA_HT, h, 2, m)
    call SaveReal(RA_HT, h, 3, RA_T)
endfunction

// something keeps taking the workers away from what they were told: the player's AI thread gives way
function RA_Thrash takes integer p, unit u returns nothing
    if RA_T - LoadReal(RA_HT, GetHandleId(u), 3) > 9.0 then
        // it worked for a while: nothing wrong
        return
    endif
    if RA_T - RA_ThrT[p] > 20.0 then
        set RA_ThrT[p] = RA_T
        set RA_Thr[p] = 0
    endif
    set RA_Thr[p] = RA_Thr[p] + 1
    if RA_Thr[p] >= 24 and not RA_Paus[p] then
        set RA_Paus[p] = true
        call PauseCompAI(Player(p), true)
        call RA_Log(p, "workers keep stopping: the AI script is paused, orders come from the map alone")
    endif
endfunction

function RA_Workers takes integer p returns nothing
    local integer i = 0
    local integer j
    local integer h
    local integer m
    local unit u
    local boolean ok
    if RA_T - RA_GathT[p] >= 5.0 then
        set RA_GathT[p] = RA_T
        set RA_Dig[p] = GetPlayerState(Player(p), PLAYER_STATE_GOLD_GATHERED) - RA_Gath[p]
        set RA_Gath[p] = RA_Gath[p] + RA_Dig[p]
    endif
    // who does what
    loop
        exitwhen i >= RA_WN
        set u = RA_WU[i]
        set h = GetHandleId(u)
        if not LoadBoolean(RA_HT, h, 12) then
            call SaveBoolean(RA_HT, h, 12, true)
            call RemoveGuardPosition(u)
        endif
        if RA_WJ[i] == 3 then
            // still a builder?
            set ok = false
            set j = p * 4
            loop
                exitwhen j > p * 4 + 3
                if RA_PdU[j] == u then
                    set ok = true
                endif
                set j = j + 1
            endloop
            set j = 0
            loop
                exitwhen j >= RA_KN or ok
                if RA_Race[p] == 2 and LoadUnitHandle(RA_HT, GetHandleId(RA_KU[j]), 8) == u then
                    set ok = true
                endif
                set j = j + 1
            endloop
            if not ok then
                set RA_WJ[i] = 0
            endif
        elseif RA_WJ[i] == 4 then
            // mending: until the building is whole, gone, or the worker stopped
            if (GetUnitCurrentOrder(u) == 0 and RA_T - LoadReal(RA_HT, h, 3) > 2.0) or RA_T - LoadReal(RA_HT, h, 3) > 40.0 or not RA_Alive(LoadUnitHandle(RA_HT, h, 2)) then
                set RA_WJ[i] = 0
            endif
        elseif RA_WJ[i] == 6 then
            // on its way to a new mine (RA_Grow), for so long
            if RA_XW[p] != u or RA_T > RA_XWT[p] + 5.0 then
                set RA_WJ[i] = 0
                if RA_XW[p] == u then
                    set RA_XW[p] = null
                endif
            endif
        elseif RA_WJ[i] == 5 then
            // running home
            if CM_Dist(GetUnitX(u), GetUnitY(u), RA_HX[p], RA_HY[p]) < 1200.0 or RA_T - LoadReal(RA_HT, h, 3) > 40.0 then
                set RA_WJ[i] = 0
            endif
        elseif RA_WJ[i] == 1 then
            set m = 0
            loop
                exitwhen m >= RA_MN or RA_MU[m] == LoadUnitHandle(RA_HT, h, 2)
                set m = m + 1
            endloop
            if m >= RA_MN and RA_T < LoadReal(RA_HT, GetHandleId(LoadUnitHandle(RA_HT, h, 2)), 17) and not IsUnitHidden(u) then
                // enemies there: home first
                set RA_WJ[i] = 5
                call SaveInteger(RA_HT, h, 1, 5)
                call SaveReal(RA_HT, h, 3, RA_T)
                call IssuePointOrder(u, "move", RA_HX[p], RA_HY[p] - 300.0)
            elseif m >= RA_MN or RA_MW[m] >= 5 then
                set RA_WJ[i] = 0
            else
                set RA_MW[m] = RA_MW[m] + 1
            endif
        endif
        set i = i + 1
    endloop
    // free hands: gold first, then lumber (a Naaru waits at home to build)
    set i = 0
    loop
        exitwhen i >= RA_WN
        set u = RA_WU[i]
        if RA_WJ[i] == 0 or (RA_WJ[i] == 2 and not IsUnitHidden(u)) then
            set m = 0
            loop
                exitwhen m >= RA_MN or RA_MW[m] < 5
                set m = m + 1
            endloop
            if m < RA_MN then
                set RA_WJ[i] = 1
                set RA_MW[m] = RA_MW[m] + 1
                call RA_ToMine(p, u, RA_MU[m])
            elseif RA_WJ[i] == 0 and RA_Race[p] == 2 then
                set RA_WJ[i] = 2
                call SaveInteger(RA_HT, GetHandleId(u), 1, 2)
                call RA_ToTree(u)
            elseif RA_WJ[i] == 0 then
                call SaveInteger(RA_HT, GetHandleId(u), 1, 0)
                set m = GetUnitCurrentOrder(u)
                if m == 852018 or (m != 0 and m == OrderId("acolyteharvest")) then
                    call IssuePointOrder(u, "move", RA_HX[p] - 200.0, RA_HY[p] - 300.0)
                endif
            endif
        elseif RA_WJ[i] == 1 and GetUnitCurrentOrder(u) == 0 and not IsUnitHidden(u) and RA_T - LoadReal(RA_HT, GetHandleId(u), 3) > 3.0 then
            // it stopped: back to work, unless it stands at the mine and the gold keeps coming (then it digs)
            if RA_Dig[p] == 0 or RA_T - LoadReal(RA_HT, GetHandleId(u), 3) > 25.0 or CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(LoadUnitHandle(RA_HT, GetHandleId(u), 2)), GetUnitY(LoadUnitHandle(RA_HT, GetHandleId(u), 2))) > 420.0 then
                call RA_Thrash(p, u)
                call SaveInteger(RA_HT, GetHandleId(u), 15, LoadInteger(RA_HT, GetHandleId(u), 15) + 1)
                call RA_ToMine(p, u, LoadUnitHandle(RA_HT, GetHandleId(u), 2))
            endif
        endif
        if RA_WJ[i] == 2 and GetUnitCurrentOrder(u) == 0 and not IsUnitHidden(u) and RA_T - LoadReal(RA_HT, GetHandleId(u), 3) > 3.0 then
            call RA_Thrash(p, u)
            call RA_ToTree(u)
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

// the Voidlings that eat trees: RA_Wood of them; the commander leaves them alone (CM_IsCombat), VD_Tick keeps them eating
function RA_WoodStep takes integer p returns nothing
    local integer have = 0
    local integer i = 0
    local integer h
    loop
        exitwhen i >= RA_VN
        if IsUnitInGroup(RA_VU[i], RA_Work) then
            set have = have + 1
            set h = GetHandleId(RA_VU[i])
            if GetUnitCurrentOrder(RA_VU[i]) == 0 and not LoadBoolean(VD_HT, h, 13) and RA_T - LoadReal(RA_HT, h, 3) > 3.0 then
                call RA_Thrash(p, RA_VU[i])
                call RA_ToTree(RA_VU[i])
            endif
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= RA_VN or have <= RA_Wood[p] + 1
        // more than needed (or plenty in store): into the army
        if IsUnitInGroup(RA_VU[i], RA_Work) and not LoadBoolean(VD_HT, GetHandleId(RA_VU[i]), 13) then
            call GroupRemoveUnit(RA_Work, RA_VU[i])
            call IssueImmediateOrder(RA_VU[i], "stop")
            set have = have - 1
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= RA_VN or have >= RA_Wood[p]
        if not IsUnitInGroup(RA_VU[i], RA_Work) and CM_Free(RA_VU[i]) and CM_Dist(GetUnitX(RA_VU[i]), GetUnitY(RA_VU[i]), RA_HX[p], RA_HY[p]) < 2600.0 then
            call GroupAddUnit(RA_Work, RA_VU[i])
            call RemoveGuardPosition(RA_VU[i])
            call RA_ToTree(RA_VU[i])
            set have = have + 1
        endif
        set i = i + 1
    endloop
endfunction

// a damaged building at peace gets a worker to mend it (one at a time, two for an Insane player)
function RA_Mend takes integer p returns nothing
    local integer i = 0
    local integer w
    local integer busy = 0
    local unit b
    if RA_T < RA_MendT[p] then
        return
    endif
    set RA_MendT[p] = RA_T + 6.0
    loop
        exitwhen i >= RA_WN
        if RA_WJ[i] == 4 then
            set busy = busy + 1
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= RA_BN or busy > RA_L / 2
        set b = RA_BU[i]
        if GetWidgetLife(b) < 0.8 * GetUnitState(b, UNIT_STATE_MAX_LIFE) and RA_T >= LoadReal(RA_HT, GetHandleId(b), 11) then
            call SaveReal(RA_HT, GetHandleId(b), 11, RA_T + 25.0)
            if CM_EnemyPow(TeamOf(p), GetUnitX(b), GetUnitY(b), 1400.0) <= 0.0 then
                set w = RA_Builder(GetUnitX(b), GetUnitY(b))
                if w >= 0 and RA_WJ[w] != 4 then
                    set RA_WJ[w] = 4
                    call SaveInteger(RA_HT, GetHandleId(RA_WU[w]), 1, 4)
                    call SaveUnitHandle(RA_HT, GetHandleId(RA_WU[w]), 2, b)
                    call SaveReal(RA_HT, GetHandleId(RA_WU[w]), 3, RA_T)
                    if RA_Race[p] == 1 then
                        call IssueTargetOrder(RA_WU[w], "renew", b)
                    else
                        call IssueTargetOrder(RA_WU[w], "repair", b)
                    endif
                    set busy = busy + 1
                endif
            endif
        endif
        set i = i + 1
    endloop
    set b = null
endfunction

// Highborne buildings somebody has to raise: when the walls stop growing a Servant goes (back) to them
function RA_Sites takes integer p returns nothing
    local integer i = 0
    local integer h
    local integer w
    local unit u
    local unit b
    loop
        exitwhen i >= RA_KN
        set u = RA_KU[i]
        set h = GetHandleId(u)
        if RA_T - LoadReal(RA_HT, h, 10) >= 5.0 then
            if GetWidgetLife(u) <= LoadReal(RA_HT, h, 9) + 0.5 then
                set b = LoadUnitHandle(RA_HT, h, 8)
                if not RA_Alive(b) then
                    set b = null
                    set w = RA_Builder(GetUnitX(u), GetUnitY(u))
                    if w >= 0 then
                        set b = RA_WU[w]
                        set RA_WJ[w] = 3
                        call SaveUnitHandle(RA_HT, h, 8, b)
                    endif
                endif
                if b != null then
                    call SaveInteger(RA_HT, GetHandleId(b), 1, 3)
                    call IssueTargetOrder(b, "repair", u)
                    if RA_Debug then
                        call RA_Log(p, "sends a Servant to " + GetUnitName(u))
                    endif
                endif
            endif
            call SaveReal(RA_HT, h, 9, GetWidgetLife(u))
            call SaveReal(RA_HT, h, 10, RA_T)
        endif
        set i = i + 1
    endloop
    set u = null
    set b = null
endfunction

//---------------------------------------------------------------------------  more gold
// the strength of the creeps around (x, y): their levels; RA_SX, RA_SY = where the nearest one stands
function RA_Camp takes real x, real y returns real
    local unit u
    local real s = 0.0
    local real bd = 1000000.0
    call GroupEnumUnitsInRange(RA_G2, x, y, 1000.0, null)
    loop
        set u = FirstOfGroup(RA_G2)
        exitwhen u == null
        call GroupRemoveUnit(RA_G2, u)
        if GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_AGGRESSIVE) and GetWidgetLife(u) > 0.405 then
            set s = s + I2R(GetUnitLevel(u))
            if CM_Dist(x, y, GetUnitX(u), GetUnitY(u)) < bd then
                set bd = CM_Dist(x, y, GetUnitX(u), GetUnitY(u))
                set RA_SX = GetUnitX(u)
                set RA_SY = GetUnitY(u)
            endif
        endif
    endloop
    return s
endfunction

// a mine somebody lives at, or one that an own worker is on the way to
function RA_Taken takes integer p, unit m returns boolean
    local integer j = p * 4
    local integer id
    local boolean taken = false
    local unit u
    loop
        exitwhen j > p * 4 + 3
        if RA_PdU[j] != null and (RA_Gt[RA_PdK[j]] > 0 or RA_Id[RA_PdK[j]] == 'uV23') and CM_Dist(RA_PdX[j], RA_PdY[j], GetUnitX(m), GetUnitY(m)) < 1500.0 then
            return true
        endif
        set j = j + 1
    endloop
    call GroupEnumUnitsInRange(RA_G2, GetUnitX(m), GetUnitY(m), 1500.0, null)
    loop
        set u = FirstOfGroup(RA_G2)
        exitwhen u == null
        call GroupRemoveUnit(RA_G2, u)
        if GetPlayerId(GetOwningPlayer(u)) < 12 and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            // (an own tower or supply building near it does no harm)
            set id = GetUnitTypeId(u)
            if GetOwningPlayer(u) != Player(p) or id == 'uV23' or RA_Gt[RA_K(id)] > 0 then
                set taken = true
            endif
        endif
    endloop
    return taken
endfunction

// the nearest mine nobody has built at
function RA_PickMine takes integer p returns nothing
    local integer i = 0
    local unit m
    local real d
    local real bd = 11000.0
    set RA_XM[p] = null
    set RA_XC[p] = RA_T
    loop
        exitwhen i >= RA_NgN
        set m = RA_Ng[i]
        if GetUnitTypeId(m) == 'ngol' and not IsUnitHidden(m) and GetResourceAmount(m) > 1500 then
            set d = CM_Dist(GetUnitX(m), GetUnitY(m), RA_HX[p], RA_HY[p])
            if d < bd and d > RA_XD[p] and not RA_Taken(p, m) then
                set bd = d
                set RA_XM[p] = m
            endif
        endif
        set i = i + 1
    endloop
    set m = null
endfunction

// creeps on the mine: the army goes there while its group has no orders from the commander
function RA_Clear takes integer p, real camp returns nothing
    local unit u
    local real x = RA_SX
    local real y = RA_SY
    local real pow = 0.0
    if awGrp[p] < 0 or awGSt[awGrp[p]] != 0 or not awNoCreep[p] or RA_T < RA_ClrT[p] then
        return
    endif
    set RA_ClrT[p] = RA_T + 7.0
    call GroupEnumUnitsOfPlayer(RA_G, Player(p), null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null
        call GroupRemoveUnit(RA_G, u)
        if CM_IsCombat(u) then
            set pow = pow + CM_Pow(u)
            call GroupAddUnit(RA_G2, u)
        endif
    endloop
    if pow >= camp * 1.1 + 12.0 then
        if RA_Debug then
            call RA_Log(p, "army " + I2S(R2I(pow)) + " clears the mine at " + I2S(R2I(x)) + "," + I2S(R2I(y)) + " (camp " + I2S(R2I(camp)) + ")")
        endif
        loop
            set u = FirstOfGroup(RA_G2)
            exitwhen u == null
            call GroupRemoveUnit(RA_G2, u)
            if CM_Free(u) and GetUnitCurrentOrder(u) != cmoAtk and CM_Dist(GetUnitX(u), GetUnitY(u), x, y) > 350.0 then
                call RemoveGuardPosition(u)
                call IssuePointOrder(u, "attack", x, y)
            endif
        endloop
    endif
    call GroupClear(RA_G2)
endfunction

// another gold mine: the Void raises a siphon on it, the Highborne a hall beside it
function RA_Grow takes integer p, integer mines returns nothing
    local integer k = RA_K('uV23')
    local integer i = 0
    local integer w
    local unit m
    local real x
    local real y
    local real a
    local real b
    local real d
    local real camp
    if RA_Race[p] == 2 then
        set k = RA_K('hB20')
    endif
    // what is being built already counts
    set i = RA_C[k] - RA_D[k]
    if RA_MN + RA_MD + i >= mines or RA_T < RA_Blk[p * 128 + k] then
        return
    endif
    set m = RA_XM[p]
    if m == null or GetUnitTypeId(m) != 'ngol' or IsUnitHidden(m) then
        if RA_T < RA_XT[p] then
            set m = null
            return
        endif
        set RA_XT[p] = RA_T + 20.0
        call RA_PickMine(p)
        set m = RA_XM[p]
        if m == null then
            // start again with the nearest one
            set RA_XD[p] = 1500.0
            return
        endif
        if RA_Debug then
            call RA_Log(p, "wants the mine at " + I2S(R2I(GetUnitX(m))) + "," + I2S(R2I(GetUnitY(m))))
        endif
    endif
    set x = GetUnitX(m)
    set y = GetUnitY(m)
    set camp = RA_Camp(x, y)
    if camp > 0.0 then
        if RA_T - RA_XC[p] > 300.0 then
            // still held after five minutes: the next mine
            set RA_XD[p] = CM_Dist(x, y, RA_HX[p], RA_HY[p]) + 1.0
            set RA_XM[p] = null
            set RA_XT[p] = RA_T
        else
            call RA_Clear(p, camp)
        endif
        set m = null
        return
    endif
    if CM_EnemyPow(TeamOf(p), x, y, 1600.0) > 0.0 then
        set m = null
        return
    endif
    if not RA_Can(RA_Gd[k], RA_Lm[k]) then
        set RA_Go = RA_Go - RA_Gd[k]
        set RA_Lu = RA_Lu - RA_Lm[k]
        set m = null
        return
    endif
    if RA_Taken(p, m) then
        // somebody was faster
        set RA_XM[p] = null
        set RA_XT[p] = RA_T
        set m = null
        return
    endif
    set a = Atan2(RA_HY[p] - y, RA_HX[p] - x)
    if RA_XW[p] != null then
        // one of them is walking there
        set d = CM_Dist(GetUnitX(RA_XW[p]), GetUnitY(RA_XW[p]), x, y)
        set w = 0
        loop
            exitwhen w >= RA_WN or RA_WU[w] == RA_XW[p]
            set w = w + 1
        endloop
        if w < RA_WN and d > 800.0 and RA_T < RA_XWT[p] then
            if GetUnitCurrentOrder(RA_XW[p]) == 0 then
                call IssuePointOrder(RA_XW[p], "move", x + 450.0 * Cos(a), y + 450.0 * Sin(a))
            endif
            set RA_Go = RA_Go - RA_Gd[k]
            set RA_Lu = RA_Lu - RA_Lm[k]
            set m = null
            return
        endif
        set RA_XW[p] = null
        if w >= RA_WN or d > 800.0 then
            // it never got there: the next mine
            set RA_XD[p] = CM_Dist(x, y, RA_HX[p], RA_HY[p]) + 1.0
            set RA_XM[p] = null
            set m = null
            return
        endif
        set RA_WJ[w] = 0
        call SaveInteger(RA_HT, GetHandleId(RA_WU[w]), 1, 0)
    else
        set w = RA_Builder(x, y)
        if w >= 0 and IsMaskedToPlayer(x, y, Player(p)) then
            // the game builds nothing where nobody has been: the worker walks there first
            set RA_XW[p] = RA_WU[w]
            set RA_XWT[p] = RA_T + 30.0 + CM_Dist(GetUnitX(RA_WU[w]), GetUnitY(RA_WU[w]), x, y) / 80.0
            set RA_WJ[w] = 6
            call SaveInteger(RA_HT, GetHandleId(RA_WU[w]), 1, 6)
            call IssuePointOrder(RA_WU[w], "move", x + 450.0 * Cos(a), y + 450.0 * Sin(a))
            if RA_Debug then
                call RA_Log(p, "a worker walks to the new mine first (nobody has been there)")
            endif
            set RA_Go = RA_Go - RA_Gd[k]
            set RA_Lu = RA_Lu - RA_Lm[k]
            set m = null
            return
        endif
    endif
    if w >= 0 then
        if RA_Race[p] == 1 then
            if RA_Send(p, k, w, x, y, m, 0) then
                set RA_XM[p] = null
                set RA_XT[p] = RA_T + 10.0
            else
                call RA_Refused(p, k, "on the mine was refused")
            endif
        else
            // beside the mine, on the side of the old base first
            set i = 0
            loop
                exitwhen i >= 36
                set d = 704.0 + 128.0 * I2R(i / 12)
                set b = a + I2R((ModuloInteger(i, 12) + 1) / 2) * 0.5236 * I2R(1 - 2 * ModuloInteger(i, 2))
                if RA_Send(p, k, w, I2R(R2I((x + d * Cos(b)) / 64.0)) * 64.0, I2R(R2I((y + d * Sin(b)) / 64.0)) * 64.0, null, 0) then
                    set i = 100
                endif
                set i = i + 1
            endloop
            if i >= 100 then
                set RA_XM[p] = null
                set RA_XT[p] = RA_T + 10.0
            else
                call RA_Refused(p, k, "found no place at the new mine")
            endif
        endif
        set RA_Go = RA_Go - RA_Gd[k]
        set RA_Lu = RA_Lu - RA_Lm[k]
    endif
    set m = null
endfunction

//---------------------------------------------------------------------------  heroes
// one of the race's own heroes at the altar whenever a hero slot is free. The second slot waits a minute for one of the
// legendary heroes the commander hires (CH_Hire)
function RA_Heroes takes integer p, integer altar, integer first returns nothing
    local integer a = RA_K(altar)
    local integer f = RA_K(first)
    local integer i = 0
    local integer have = 0
    local integer k = 0
    local integer r
    if RA_D[a] == 0 or RA_Free(a, false) < 0 then
        return
    endif
    loop
        exitwhen i > 3
        if RA_C[f + i] > 0 then
            set have = have + 1
        endif
        set i = i + 1
    endloop
    if have >= 4 or (RA_L == 0 and have >= 1) or RA_Lords + HL_InTraining(p) >= RA_Tier then
        set RA_SlotT[p] = RA_T
        return
    endif
    if have >= 1 and CH_Count(p) == 0 and RA_L >= 1 and RA_T - RA_SlotT[p] < 60.0 then
        // money for the hire
        set RA_Go = RA_Go - 600
        return
    endif
    if GetPlayerTechCount(Player(p), 'RHL1', true) < 1 then
        return
    endif
    set r = RA_St[p] + p + have
    set i = 0
    loop
        exitwhen i > 3 or k != 0
        if RA_C[f + ModuloInteger(r + i, 4)] == 0 then
            set k = f + ModuloInteger(r + i, 4)
        endif
        set i = i + 1
    endloop
    if k > 0 then
        call RA_Want(RA_Id[k], 1)
    endif
endfunction

function RA_HeroTick takes nothing returns nothing
    local integer s = 0
    local integer p
    local integer hi
    local unit h
    loop
        exitwhen s >= 48
        set h = RA_Hr[s]
        set p = s / 4
        if h != null and RA_Race[p] > 0 then
            if GetUnitTypeId(h) == 0 then
                set RA_Hr[s] = null
            elseif RA_Alive(h) then
                set RA_HrT[s] = 0.0
                set hi = CH_Idx(GetUnitTypeId(h))
                if hi >= 0 then
                    call CH_Learn(h, hi)
                    if RA_Lv[p] >= 1 or GetRandomInt(0, 4) == 0 then
                        call CH_Cast(h, hi, 24 + s)
                    endif
                endif
            elseif RA_HrT[s] == 0.0 then
                set RA_HrT[s] = RA_T
            elseif RA_T - RA_HrT[s] >= 30.0 + 5.0 * I2R(GetHeroLevel(h)) and GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) >= CH_ReviveCost(h) and RA_Alive(RA_Home[p]) then
                if ReviveHero(h, RA_HX[p], RA_HY[p] - 300.0, true) then
                    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - CH_ReviveCost(h))
                    set RA_HrT[s] = 0.0
                    if RA_Debug then
                        call RA_Log(p, "revives " + GetUnitName(h))
                    endif
                endif
            endif
        endif
        set s = s + 1
    endloop
    set h = null
endfunction

//---------------------------------------------------------------------------  the Void's rifts
// A Void Shade follows an army that is fighting far from home and anchors a rift there (its own spell, linked to the
// gate at home): fresh units step through it instead of walking across the map. The commander leaves the shades alone.
function RA_Rifts takes integer p returns nothing
    local integer g = awGrp[p]
    local unit u
    local unit shade = null
    local unit rift = null
    local unit gate
    local integer n = 0
    local real x
    local real y
    if g < 0 or not RA_Has('uV28') or (RA_Num('uV11') == 0 and RA_RiftT[p] < RA_T) then
        return
    endif
    set x = awGCX[g]
    set y = awGCY[g]
    call GroupEnumUnitsOfPlayer(RA_G, Player(p), null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null
        call GroupRemoveUnit(RA_G, u)
        if GetWidgetLife(u) > 0.405 then
            if GetUnitTypeId(u) == 'uV11' then
                if not IsUnitInGroup(u, RA_Work) then
                    call GroupAddUnit(RA_Work, u)
                    call RemoveGuardPosition(u)
                endif
                if shade == null or CM_Dist(GetUnitX(u), GetUnitY(u), x, y) < CM_Dist(GetUnitX(shade), GetUnitY(shade), x, y) then
                    set shade = u
                endif
            elseif GetUnitTypeId(u) == 'uV12' and CM_Dist(GetUnitX(u), GetUnitY(u), x, y) < 3500.0 then
                set rift = u
            elseif RA_RiftT[p] >= RA_T and awGSt[g] == 2 and CM_Dist(GetUnitX(u), GetUnitY(u), RA_HX[p], RA_HY[p]) < 2600.0 and CM_IsCombat(u) then
                call GroupAddUnit(RA_G2, u)
            endif
        endif
    endloop
    if awGSt[g] == 2 and CM_Dist(x, y, RA_HX[p], RA_HY[p]) > 4500.0 then
        if rift != null then
            // the way is open: whoever is still at home takes it
            set gate = VD_Partner(rift)
            if RA_Alive(gate) and CM_Dist(GetUnitX(gate), GetUnitY(gate), RA_HX[p], RA_HY[p]) < 2600.0 then
                loop
                    set u = FirstOfGroup(RA_G2)
                    exitwhen u == null
                    call GroupRemoveUnit(RA_G2, u)
                    if CM_Free(u) and GetUnitCurrentOrder(u) != 851971 then
                        call IssueTargetOrderById(u, 851971, gate)
                        set n = n + 1
                    endif
                endloop
                if n > 0 and RA_Debug then
                    call RA_Log(p, I2S(n) + " unit(s) take the rift to the front")
                endif
            endif
        elseif shade != null and GetPlayerTechCount(Player(p), 'RV13', true) > 0 then
            if CM_Dist(GetUnitX(shade), GetUnitY(shade), x, y) > 900.0 then
                call IssuePointOrder(shade, "move", x, y)
            elseif BlzGetUnitAbilityCooldownRemaining(shade, 'AVar') <= 0.0 then
                call IssueImmediateOrder(shade, "animatedead")
                set RA_RiftT[p] = RA_T + 65.0
            endif
        endif
    elseif shade != null and awGSt[g] != 2 and CM_Dist(GetUnitX(shade), GetUnitY(shade), RA_HX[p], RA_HY[p]) > 1500.0 then
        call IssuePointOrder(shade, "move", RA_HX[p] - 250.0, RA_HY[p] - 250.0)
    endif
    call GroupClear(RA_G2)
    set u = null
    set shade = null
    set rift = null
    set gate = null
endfunction

//---------------------------------------------------------------------------  spells of the units
// the computer's own casting does not know these: Phase Charge, Abyssal Breath, Moonglaive Flurry
function RA_Spells takes integer p returns nothing
    local unit u
    local unit v
    local unit near
    local integer id
    local integer n = 0
    local real d
    local real nd
    call GroupEnumUnitsOfPlayer(RA_G, Player(p), null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null or n >= 8
        call GroupRemoveUnit(RA_G, u)
        set id = GetUnitTypeId(u)
        if id != 'uV03' and id != 'hB03' and (id == 'uV06' or id == 'uV07' or id == 'hB04' or id == 'hB05' or id == 'hB06') and not LoadBoolean(RA_HT, GetHandleId(u), 16) then
            call SaveBoolean(RA_HT, GetHandleId(u), 16, true)
            if id == 'uV07' then
                call IssueImmediateOrder(u, "curseon")
            elseif id == 'hB04' then
                call IssueImmediateOrder(u, "spellstealon")
            elseif id == 'hB06' then
                call IssueImmediateOrder(u, "slowon")
            else
                call IssueImmediateOrder(u, "healon")
            endif
        endif
        if (id == 'uV05' or id == 'uV13' or id == 'hB08') and GetWidgetLife(u) > 0.405 and CM_Free(u) and ((id == 'uV05' and GetPlayerTechCount(Player(p), 'RV09', true) > 0 and BlzGetUnitAbilityCooldownRemaining(u, 'AVpc') <= 0.0) or (id == 'uV13' and BlzGetUnitAbilityCooldownRemaining(u, 'AVhy') <= 0.0) or (id == 'hB08' and GetUnitState(u, UNIT_STATE_MANA) >= 60.0 and BlzGetUnitAbilityCooldownRemaining(u, 'ABwf') <= 0.0)) then
            set near = null
            set nd = 1000000.0
            call GroupEnumUnitsInRange(RA_G2, GetUnitX(u), GetUnitY(u), 650.0, null)
            loop
                set v = FirstOfGroup(RA_G2)
                exitwhen v == null
                call GroupRemoveUnit(RA_G2, v)
                if GetWidgetLife(v) > 0.405 and IsUnitEnemy(v, Player(p)) and GetOwningPlayer(v) != Player(PLAYER_NEUTRAL_PASSIVE) and not IsUnitHidden(v) and GetUnitAbilityLevel(v, 'Aloc') == 0 and IsUnitVisible(v, Player(p)) then
                    set d = CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(v), GetUnitY(v))
                    if d < nd then
                        set nd = d
                        set near = v
                    endif
                endif
            endloop
            if near != null then
                set n = n + 1
                if id == 'uV05' then
                    if nd > 280.0 then
                        call IssuePointOrder(u, "blink", GetUnitX(near), GetUnitY(near))
                    endif
                elseif id == 'uV13' then
                    if nd < 420.0 then
                        call IssuePointOrder(u, "breathoffire", GetUnitX(near), GetUnitY(near))
                    endif
                elseif nd < 270.0 then
                    call IssueImmediateOrder(u, "fanofknives")
                endif
            endif
        endif
    endloop
    call GroupClear(RA_G)
    set u = null
    set v = null
    set near = null
endfunction

//---------------------------------------------------------------------------  the plans
// the food the player goes for: like AIW_Extra of the stock races (gen_ai.py)
function RA_Target takes nothing returns integer
    local real m = RA_T / 60.0
    local integer t
    if RA_L >= 2 then
        set t = 40 + R2I(m * 20.0)
        if t > 300 then
            set t = 300
        endif
    elseif RA_L == 1 then
        set t = 30 + R2I(m * 12.0)
        if t > 250 then
            set t = 250
        endif
    else
        // (an easy computer of the old races has about 4 * minutes - 10 food of army)
        // (the Highborne feed more workers)
        set t = 6 + 5 * RA_Race[RA_P] + R2I(m * 3.0)
        if t > 150 then
            set t = 150
        endif
    endif
    return t
endfunction

// by level: easy, normal, insane
function RA_By takes real easy, real normal, real insane returns real
    if RA_L >= 2 then
        return insane
    elseif RA_L == 1 then
        return normal
    endif
    return easy
endfunction

function RA_Mines takes nothing returns integer
    local real m = RA_T / 60.0
    local integer n = 1
    if m >= RA_By(1000.0, 9.0, 5.5) then
        set n = 2
    endif
    if m >= RA_By(1000.0, 18.0, 11.0) then
        set n = 3
    endif
    // the home mine runs out: the next one in time
    if n == 1 and RA_MN > 0 and GetResourceAmount(RA_MU[0]) < 2500 then
        set n = 2
    endif
    return n
endfunction

// workers (up to n of them) and the next main hall (0 = not yet). The hall can only do one of them at a time: with
// few workers they come first, else the hall does. When a raid took nearly all of them, an upgrade is given up for them
function RA_HallWork takes integer worker, integer enough, integer n, integer hall returns nothing
    local integer i = 0
    if RA_WN < 3 and RA_C[RA_K(worker)] < 3 and RA_T > 150.0 and RA_Free(RA_Mk[RA_K(worker)], false) < 0 then
        loop
            exitwhen i >= RA_BN
            if RA_Kd[RA_BB[i]] == 5 and RA_Gt[RA_BB[i]] > 0 then
                call RA_Log(RA_P, "gives up the next hall: workers first")
                call IssueImmediateOrderById(RA_BU[i], 851976)
                return
            endif
            set i = i + 1
        endloop
    endif
    if hall != 0 and RA_Num(worker) >= enough then
        call RA_Want(hall, 1)
        call RA_Want(worker, n)
    else
        call RA_Want(worker, n)
        if hall != 0 then
            call RA_Want(hall, 1)
        endif
    endif
endfunction

function RA_PlanVoid takes nothing returns nothing
    local integer p = RA_P
    local integer s = RA_St[p]
    local real m = RA_T / 60.0
    local integer mines = RA_Mines()
    local integer n = RA_MN
    local integer f = RA_FoodU
    local integer hall = 0
    if n < 1 then
        set n = 1
    elseif n > mines then
        set n = mines
    endif
    // a Voidling brings about 40 lumber a minute; with plenty in store some of them go to the army
    set RA_Wood[p] = IMinBJ(4 + RA_L + R2I(m / 1.5), 6 + RA_L + 2 * n)
    if RA_Lu > 700 then
        set RA_Wood[p] = IMaxBJ(3, RA_Wood[p] - (RA_Lu - 600) / 100)
    elseif RA_L >= 1 and RA_Lu < 200 and RA_Go > 600 then
        set RA_Wood[p] = RA_Wood[p] + 3
    endif
    // the base
    call RA_Want('uV20', 1)
    call RA_Want('uV01', 5)
    call RA_Want('uV26', 1)
    call RA_Supply('uV24')
    call RA_Want('uV27', 1)
    if RA_MN == 0 then
        // no siphon left: gold before anything else
        call RA_Grow(p, 1)
    endif
    if RA_Tier == 1 and m >= RA_By(6.0, 3.0, 1.8) and f >= 14 then
        set hall = 'uV21'
    elseif RA_Tier == 2 and m >= RA_By(15.0, 8.0, 5.0) and f >= 30 then
        call RA_Want('uV31', 1)
        if RA_Has('uV31') then
            set hall = 'uV22'
        endif
    endif
    call RA_HallWork('uV01', 5 * n, 5 * n + 1 + RA_L, hall)
    call RA_Heroes(p, 'uV26', 'HV01')
    call RA_Want('uV02', RA_Wood[p])
    call RA_Want('uV03', 2 + RA_L)
    if f >= 13 or m >= 2.0 then
        call RA_Want('uV29', 1)
    endif
    // the buildings of the style
    if RA_Tier >= 2 then
        if s == 0 then
            call RA_Want('uV30', 1)
            call RA_Want('uV31', 1)
        elseif s == 1 then
            call RA_Want('uV31', 1)
            if f >= 60 then
                call RA_Want('uV30', 1)
            endif
        else
            call RA_Want('uV32', 1)
            call RA_Want('uV31', 1)
        endif
        if f >= 45 then
            // a gate at home and a Void Shade that opens the way from it to the front
            call RA_Want('uV28', 1)
            call RA_Want('RV13', 1)
            if RA_L >= 1 then
                call RA_Want('uV11', 1)
            endif
        endif
    endif
    // technologies
    if f >= 24 and s != 2 then
        call RA_Want('RV03', RA_Tier)
        call RA_Want('RV01', RA_Tier)
    endif
    if f >= 24 then
        call RA_Want('RV02', RA_Tier)
    endif
    if RA_Num('uV04') + RA_Num('uV10') >= 3 then
        call RA_Want('RV04', RA_Tier)
        call RA_Want('RV12', 1)
    endif
    if RA_Num('uV02') >= 8 then
        call RA_Want('RV05', 1)
    endif
    if RA_Num('uV06') >= 2 then
        call RA_Want('RV07', RA_Tier - 1)
    endif
    if RA_Num('uV07') >= 2 then
        call RA_Want('RV08', RA_Tier - 1)
    endif
    if RA_Num('uV05') >= 2 then
        call RA_Want('RV09', 1)
    endif
    if RA_Num('uV08') >= 1 then
        call RA_Want('RV10', 1)
    endif
    if RA_Num('uV09') >= 1 then
        call RA_Want('RV11', 1)
    endif
    // towers, more gold
    if m >= RA_By(12.0, 7.0, 5.0) then
        call RA_Want('uV25', 2)
    endif
    if RA_MN > 0 then
        call RA_Grow(p, mines)
    endif
    call RA_Recruit(p, RA_Target())
    // money to spare: more buildings to train in
    if RA_Go > 500 and RA_L >= 1 then
        if f >= 22 then
            call RA_Want('uV27', 2)
        endif
        if RA_Tier >= 2 and f >= 60 then
            if s == 2 then
                call RA_Want('uV32', RA_L + 1)
            else
                call RA_Want('uV31', RA_L + 1)
            endif
        endif
        if RA_Tier >= 3 and f >= 90 then
            call RA_Want('uV30', 1)
            call RA_Want('uV32', 1)
        endif
        if m >= RA_By(20.0, 12.0, 9.0) then
            call RA_Want('uV25', 2 + 2 * RA_L)
        endif
    endif
endfunction

function RA_PlanHigh takes nothing returns nothing
    local integer p = RA_P
    local integer s = RA_St[p]
    local real m = RA_T / 60.0
    local integer mines = RA_Mines()
    local integer n = RA_MN
    local integer f = RA_FoodU
    local integer hall = 0
    local integer w
    if n < 1 then
        set n = 1
    elseif n > mines then
        set n = mines
    endif
    // Servants: five to a mine, the rest cut wood (about 30 lumber a minute each)
    set w = 5 * n + IMinBJ(5 + RA_L + R2I(m / 1.5), 7 + RA_L + 3 * n)
    if RA_Lu > 800 and RA_Go < 1500 then
        // wood enough for now: gold goes to the army first
        set w = IMaxBJ(5 * n + 3, IMinBJ(w, RA_Num('hB01')))
    elseif RA_L >= 1 and RA_Lu < 200 and RA_Go > 600 then
        set w = w + 3
    endif
    call RA_Want('hB20', 1)
    call RA_Want('hB01', 6)
    call RA_Want('hB26', 1)
    // a Servant is busy for as long as a building takes, so the first ones go up one after the other
    if RA_Num('hB01') >= 6 or m >= 1.0 then
        call RA_Supply('hB23')
    endif
    if RA_Num('hB01') >= 7 or m >= 1.0 then
        call RA_Want('hB24', 1)
    endif
    if RA_MN == 0 then
        call RA_Grow(p, 1)
    endif
    if RA_Tier == 1 and m >= RA_By(6.0, 3.0, 2.0) and f >= 14 then
        set hall = 'hB21'
    elseif RA_Tier == 2 and m >= RA_By(15.0, 8.0, 5.2) and f >= 30 then
        set hall = 'hB22'
    endif
    call RA_HallWork('hB01', 5 * n + 4, w, hall)
    call RA_Heroes(p, 'hB26', 'HH01')
    call RA_Want('hB25', 1)
    call RA_Want('hB02', 2)
    call RA_Want('hB03', 2 + RA_L)
    if RA_Tier >= 2 then
        if s == 0 then
            call RA_Want('hB27', 1)
            call RA_Want('hB34', 1)
        elseif s == 1 then
            call RA_Want('hB28', 1)
            call RA_Want('hB27', 1)
        else
            call RA_Want('hB29', 1)
            if f >= 60 then
                call RA_Want('hB27', 1)
            endif
        endif
    endif
    if f >= 24 then
        call RA_Want('RB02', RA_Tier)
        if s == 1 then
            call RA_Want('RB01', RA_Tier)
            call RA_Want('RB03', RA_Tier)
        else
            call RA_Want('RB04', RA_Tier)
        endif
        if RA_Tier >= 2 then
            call RA_Want('Rhlh', RA_Tier - 1)
        endif
    endif
    if RA_Num('hB03') >= 4 then
        call RA_Want('RB07', 1)
    endif
    if RA_L >= 1 and RA_Num('hB02') >= 4 then
        call RA_Want('Rhde', 1)
    endif
    if RA_Num('hB06') >= 1 then
        call RA_Want('RB06', RA_Tier - 1)
    endif
    if RA_Num('hB05') >= 1 then
        call RA_Want('RB05', RA_Tier - 1)
    endif
    if RA_Num('hB07') + RA_Num('hB09') >= 3 then
        call RA_Want('RB08', 1)
    endif
    if RA_Num('hB11') >= 1 then
        call RA_Want('RB09', 1)
    endif
    if RA_Num('hB15') >= 1 then
        call RA_Want('RB10', 1)
    endif
    if RA_Num('hB14') >= 1 then
        call RA_Want('RB11', 1)
    endif
    if m >= RA_By(12.0, 7.0, 5.0) then
        call RA_Want('hB30', 2)
        call RA_Want('hB33', 1)
        call RA_Want('hB32', 1)
    endif
    if RA_MN > 0 then
        call RA_Grow(p, mines)
    endif
    call RA_Recruit(p, RA_Target())
    if RA_Go > 500 and RA_L >= 1 then
        if f >= 22 then
            call RA_Want('hB24', 2)
        endif
        if RA_Tier >= 2 and f >= 60 then
            if s == 0 then
                call RA_Want('hB27', RA_L)
                call RA_Want('hB34', RA_L)
            elseif s == 1 then
                call RA_Want('hB28', RA_L + 1)
            else
                call RA_Want('hB29', RA_L + 1)
            endif
            call RA_Want('hB34', 1)
        endif
        if RA_Tier >= 3 and f >= 90 then
            call RA_Want('hB28', 1)
        endif
        if m >= RA_By(20.0, 12.0, 9.0) then
            call RA_Want('hB30', 2 + 2 * RA_L)
            call RA_Want('hB33', 1 + RA_L)
            call RA_Want('hB32', 1 + RA_L)
        endif
    endif
endfunction

//---------------------------------------------------------------------------  turns
function RA_Turn takes nothing returns nothing
    local integer p = RA_P
    local integer i = 0
    set RA_Tries = 0
    call RA_CountAll(p)
    set RA_Step = 2
    if RA_BN + RA_KN + RA_WN == 0 then
        call RA_Log(p, "has nothing left")
        set RA_Race[p] = 0
        return
    endif
    // the heroes for RA_HeroTick: the first hero row of the race is number 0
    loop
        exitwhen i >= RA_HN
        if RA_Race[p] == 1 then
            set RA_Hr[p * 4 + RA_HK[i] - RA_K('HV01')] = RA_HU[i]
        else
            set RA_Hr[p * 4 + RA_HK[i] - RA_K('HH01')] = RA_HU[i]
        endif
        set i = i + 1
    endloop
    call RA_PendCheck(p)
    call RA_FindMines(p)
    set RA_Step = 3
    if RA_Race[p] == 1 then
        call RA_PlanVoid()
    else
        call RA_PlanHigh()
    endif
    set RA_Step = 4
    call RA_Workers(p)
    set RA_Step = 5
    if RA_Race[p] == 1 then
        call RA_WoodStep(p)
    else
        call RA_Sites(p)
    endif
    set RA_Step = 6
    call RA_Mend(p)
    set RA_Step = 7
endfunction

function RA_Fight takes nothing returns nothing
    set RA_Beat[RA_P] = ModuloInteger(RA_Beat[RA_P] + 1, 6)
    if RA_L >= 1 and RA_Race[RA_P] == 1 and ModuloInteger(RA_Beat[RA_P], 3) == 0 then
        call RA_Rifts(RA_P)
    endif
    set RA_Step = 8
    if ModuloInteger(RA_Beat[RA_P], 2) == 1 then
        call RA_Spells(RA_P)
    endif
    set RA_Step = 9
endfunction

function RA_Tick takes nothing returns nothing
    local integer n = 0
    set RA_T = RA_T + 0.25
    if not RA_On then
        return
    endif
    // the next of our players whose last turn is a second old
    loop
        exitwhen n >= 12
        set RA_Next = ModuloInteger(RA_Next + 1, 12)
        if RA_Race[RA_Next] > 0 and RA_T - RA_Last[RA_Next] >= 0.95 then
            set RA_P = RA_Next
            set RA_L = RA_Lv[RA_P]
            set RA_Last[RA_P] = RA_T
            if RA_Step != 9 then
                call RA_Log(RA_P, "THE LAST TURN BROKE OFF after step " + I2S(RA_Step))
            endif
            set RA_Step = 1
            call ExecuteFunc("RA_Turn")
            call ExecuteFunc("RA_Fight")
            return
        endif
        set n = n + 1
    endloop
endfunction

function RA_AddMine takes nothing returns nothing
    if GetUnitTypeId(GetEnumUnit()) == 'ngol' and RA_NgN < 100 then
        set RA_Ng[RA_NgN] = GetEnumUnit()
        set RA_NgN = RA_NgN + 1
    endif
endfunction

function RA_Begin takes integer p, integer kin returns nothing
    local integer i = 0
    local unit m = null
    local real d
    local real bd = 1000000.0
    set RA_Race[p] = kin
    set RA_Lv[p] = 0
    if GetAIDifficulty(Player(p)) == AI_DIFFICULTY_NORMAL then
        set RA_Lv[p] = 1
    elseif GetAIDifficulty(Player(p)) == AI_DIFFICULTY_INSANE then
        set RA_Lv[p] = 2
    endif
    set RA_St[p] = GetRandomInt(0, 2)
    set RA_XD[p] = 1500.0
    set RA_XW[p] = null
    set RA_Last[p] = 0.0
    set RA_HX[p] = spawnX[p]
    set RA_HY[p] = spawnY[p]
    set RA_MX[p] = spawnX[p]
    set RA_MY[p] = spawnY[p]
    // the home mine (the Void's is a siphon already): buildings go behind the hall
    call GroupEnumUnitsInRange(RA_G, spawnX[p], spawnY[p], 1500.0, null)
    loop
        set m = FirstOfGroup(RA_G)
        exitwhen m == null
        call GroupRemoveUnit(RA_G, m)
        if GetUnitTypeId(m) == 'ngol' or GetUnitTypeId(m) == 'uV23' then
            set d = CM_Dist(GetUnitX(m), GetUnitY(m), spawnX[p], spawnY[p])
            if d < bd then
                set bd = d
                set RA_MX[p] = GetUnitX(m)
                set RA_MY[p] = GetUnitY(m)
            endif
        endif
    endloop
    set RA_HA[p] = Atan2(RA_HY[p] - RA_MY[p], RA_HX[p] - RA_MX[p])
    set i = 0
    loop
        exitwhen i > 3
        set RA_PdU[p * 4 + i] = null
        set RA_Hr[p * 4 + i] = null
        set i = i + 1
    endloop
    if RA_Debug then
        if kin == 1 then
            call RA_Log(p, "is the Void, level " + I2S(RA_Lv[p]) + ", style " + I2S(RA_St[p]))
        else
            call RA_Log(p, "is the Highborne, level " + I2S(RA_Lv[p]) + ", style " + I2S(RA_St[p]))
        endif
    endif
endfunction

function RA_Watch takes playerunitevent e, code c returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, e)
    call TriggerAddAction(t, c)
    set t = null
endfunction

function RA_Init takes nothing returns nothing
    if RA_On then
        return
    endif
    set RA_On = true
    call RA_Data()
    call GroupEnumUnitsOfPlayer(RA_G, Player(PLAYER_NEUTRAL_PASSIVE), null)
    call ForGroup(RA_G, function RA_AddMine)
    call GroupClear(RA_G)
    call RA_Watch(EVENT_PLAYER_UNIT_CONSTRUCT_START, function RA_OnBegun)
    call RA_Watch(EVENT_PLAYER_UNIT_CONSTRUCT_FINISH, function RA_OnBuilt)
    call RA_Watch(EVENT_PLAYER_UNIT_CONSTRUCT_CANCEL, function RA_OnCancelled)
    call RA_Watch(EVENT_PLAYER_UNIT_TRAIN_START, function RA_OnMake)
    call RA_Watch(EVENT_PLAYER_UNIT_RESEARCH_START, function RA_OnMake)
    call RA_Watch(EVENT_PLAYER_UNIT_UPGRADE_START, function RA_OnMake)
    call RA_Watch(EVENT_PLAYER_UNIT_TRAIN_FINISH, function RA_OnTrained)
    call RA_Watch(EVENT_PLAYER_UNIT_TRAIN_CANCEL, function RA_OnMade)
    call RA_Watch(EVENT_PLAYER_UNIT_RESEARCH_FINISH, function RA_OnMade)
    call RA_Watch(EVENT_PLAYER_UNIT_RESEARCH_CANCEL, function RA_OnMade)
    call RA_Watch(EVENT_PLAYER_UNIT_UPGRADE_FINISH, function RA_OnMade)
    call RA_Watch(EVENT_PLAYER_UNIT_UPGRADE_CANCEL, function RA_OnMade)
    call RA_Watch(EVENT_PLAYER_UNIT_DEATH, function RA_OnDeath)
    call TimerStart(CreateTimer(), 0.25, true, function RA_Tick)
    call TimerStart(CreateTimer(), 0.75, true, function RA_HeroTick)
endfunction

// Blizzard's MeleeStartingAI, plus the Void and the Highborne
function RA_StartAI takes nothing returns nothing
    local integer index = 0
    local player indexPlayer
    local race indexRace
    loop
        exitwhen index >= bj_MAX_PLAYERS
        set indexPlayer = Player(index)
        if GetPlayerSlotState(indexPlayer) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(indexPlayer) == MAP_CONTROL_COMPUTER then
            set indexRace = GetPlayerRace(indexPlayer)
            if index < 12 and (VD_Is[index] or HB_Is[index]) then
                call RA_Init()
                if VD_Is[index] then
                    call RA_Begin(index, 1)
                    call StartMeleeAI(indexPlayer, "void.ai")
                else
                    call RA_Begin(index, 2)
                    call StartMeleeAI(indexPlayer, "highborne.ai")
                endif
            elseif indexRace == RACE_HUMAN then
                call PickMeleeAI(indexPlayer, "human.ai", null, null)
            elseif indexRace == RACE_ORC then
                call PickMeleeAI(indexPlayer, "orc.ai", null, null)
            elseif indexRace == RACE_UNDEAD then
                call PickMeleeAI(indexPlayer, "undead.ai", null, null)
                call RecycleGuardPosition(bj_ghoul[index])
            elseif indexRace == RACE_NIGHTELF then
                call PickMeleeAI(indexPlayer, "elf.ai", null, null)
            endif
            call ShareEverythingWithTeamAI(indexPlayer)
        endif
        set index = index + 1
    endloop
    set indexPlayer = null
    set indexRace = null
endfunction
