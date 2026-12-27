//===========================================================================
//  Computer players of the Void, the Highborne, the Naga and the Nerubians (ra_code.j; the tables come from ra_data.py)
//  Blizzard's AI scripts know the stock halls, workers and buildings by name, so these races get their economy
//  from here: one player's turn every quarter second, each player about once a second.
//  * RA_StartAI (in place of MeleeStartingAI): the stock races as before; computers of the new races start the small
//    void.ai / highborne.ai / naga.ai / nerubian.ai (gen_ai.py: hero and army only, no workers and no buildings) and this
//    module. RA_Race: 1 the Void, 2 the Highborne, 3 the Naga, 4 the Nerubians
//  * a turn: count everything once (RA_CountAll), then the race's plan (RA_PlanVoid / High / Naga / Nerub) from the top. A step
//    it cannot pay yet keeps its price back and the steps below only get what is left, so the important things come first
//  * workers: RA_Workers (gold 5 to a mine, lumber, builders), RA_WoodStep (the Voidlings that eat trees), RA_Tenders (the
//    Brood Tenders of the Nerubians: three to a mine, the others into their buildings)
//  * heroes: RA_HeroTick learns, casts (the CH_ table, rows 27-42) and revives them; what the heroes of the Void and of the Highborne
//    must choose with care: RA_VoidHero, RA_HighHero
//  * the spells of the units the game's own AI does not cast: RA_Spells, for the Naga RA_NagaMagic, for the Nerubians
//    RA_NerubMagic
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

// a building that stands on a gold mine
function RA_OnMine takes integer id returns boolean
    return id == 'uV23' or id == 'nN23'
endfunction

// does the race dig its gold from a building on the mine (else from a hall beside it)?
function RA_Digs takes integer p returns boolean
    return RA_Race[p] == 1 or RA_Race[p] == 4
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

// a building was begun: its builder's errand is over (a Naaru is free at once, a Servant or a Slave stays until it stands)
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
            set RA_Bad[p * 256 + k] = 0
            set RA_Spt[p * 256 + k] = 0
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
            // its builder is free (a Naaru has long been at something else)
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
    if RA_Ours(GetTrainedUnit()) then
        if GetUnitTypeId(GetTriggerUnit()) == 'nN25' or GetUnitTypeId(GetTriggerUnit()) == 0 then
            // (an Egg Sac is gone when it has hatched)
            call FlushChildHashtable(RA_HT, GetHandleId(GetTriggerUnit()))
        else
            call SaveInteger(RA_HT, GetHandleId(GetTriggerUnit()), 4, 0)
        endif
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
    local integer z = p * 256 + k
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
            if RA_Fm[b] > 0 then
                // a Food Reserve
                set RA_Soon = RA_Soon + RA_Fm[b]
            else
                set RA_Techs = RA_Techs + 1
            endif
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
            // idle: by class, and from 256 on by the very type
            set RA_Idle[c] = RA_Idle[c] + 1
            set RA_Idle[k + 256] = RA_Idle[k + 256] + 1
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
        set RA_Idle[i + 256] = 0
        if RA_Kd[i] == 6 then
            set RA_C[i] = GetPlayerTechCount(Player(p), RA_Id[i], true)
            set RA_D[i] = RA_C[i]
            if RA_Fm[i] == 0 then
                set RA_Techs = RA_Techs + RA_C[i]
            endif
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
                        if GetUnitTypeId(u) == 'nN02' and not IsUnitInGroup(u, RA_Work) then
                            // a Brood Tender is no soldier
                            call GroupAddUnit(RA_Work, u)
                            call RemoveGuardPosition(u)
                        endif
                        if not IsUnitInGroup(u, RA_Work) then
                            set RA_ArmyF = RA_ArmyF + RA_Fd[k]
                        endif
                        if (GetUnitTypeId(u) == 'uV02' or GetUnitTypeId(u) == 'nN02') and RA_VN < 80 then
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
            set z = p * 256 + k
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
                if (RA_Gt[k] > 0 or RA_OnMine(RA_Id[k])) and CM_Dist(RA_PdX[j], RA_PdY[j], RA_HX[p], RA_HY[p]) > 2500.0 then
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
            if RA_Tight[p * 256 + k] then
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

// the High Elves' Engineers raise the towers and nothing else: RA_Hands 0 = any other worker, 1 = an Engineer, 2 = whoever
function RA_Fits takes integer i returns boolean
    if GetUnitTypeId(RA_WU[i]) == 'hE02' then
        return RA_Hands != 0
    endif
    return RA_Hands != 1
endfunction

// a worker to spare for a building at (x, y): an idle one, else from the lumber, else from the gold
function RA_Builder takes real x, real y returns integer
    local integer i = 0
    local integer best = -1
    local real bd = 1000000.0
    local real d
    loop
        exitwhen i >= RA_WN
        if RA_WJ[i] < 3 and not IsUnitHidden(RA_WU[i]) and RA_Fits(i) then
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
    local integer z = p * 256 + k
    local integer c = RA_Spt[z]
    local integer i
    if RA_PN > RA_L or RA_Tries >= 8 then
        return false
    endif
    if RA_Id[k] >= 'hE32' and RA_Id[k] <= 'hE37' then
        set RA_Hands = 1
    endif
    set i = RA_Builder(RA_HX[p], RA_HY[p])
    set RA_Hands = 0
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
    if (exact and RA_Idle[k + 256] == 0) or (not exact and RA_Idle[k] == 0) then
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
    set RA_Idle[RA_BK[i] + 256] = RA_Idle[RA_BK[i] + 256] - 1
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
    if k == 0 or RA_C[k] >= n or RA_T < RA_Blk[RA_P * 256 + k] or not RA_Ready(k) then
        return
    endif
    if RA_Kd[k] != 4 and RA_Free(RA_Mk[k], RA_Kd[k] == 5) < 0 and RA_Gt[k] == 0 then
        // nobody free to make it: no need to save yet (for the next hall it is worth it)
        return
    endif
    if RA_Fd[k] > 0 and RA_FoodU + RA_Fd[k] > RA_FoodC then
        return
    endif
    if RA_Kd[k] == 6 and RA_Fm[k] == 0 and (RA_Save or RA_Techs * 8 > RA_ArmyF + 8 * RA_L) then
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
        elseif RA_Kd[k] == 3 and HL_Free(RA_P) then
            // the first hero is free (HL_Tokens)
            set g = 0
            set l = 0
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
        if RA_Kd[k] == 6 and RA_Fm[k] == 0 then
            set RA_Techs = RA_Techs + 1
        endif
        exitwhen RA_Kd[k] >= 4
    endloop
endfunction

// food ahead of need: another supply building (id; the Nerubians' is a research, one level at a time) when the cap, with
// what is being built, is short of what the player's buildings can train and the gold can pay in about a minute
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
    elseif RA_Kd[RA_K(id)] == 6 then
        // (a research starts later than a worker builds)
        set need = need + 6 * RA_L
        set most = most + 6 * RA_L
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
            if k > 0 and RA_Idle[RA_Mk[k]] > 0 and RA_T >= RA_Blk[p * 256 + k] and RA_Ready(k) then
                // (an Arcane Construct eats no food: it counts as four, or there would be nothing else)
                if RA_Fd[k] > 0 then
                    set s = I2R((RA_C[k] + 1) * RA_Fd[k]) / I2R(RA_MixW[m + i])
                else
                    set s = I2R((RA_C[k] + 1) * 4) / I2R(RA_MixW[m + i])
                endif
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
// the player's gold: the Void's finished siphons, the mines next to the finished halls of the others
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
        if RA_Digs(p) then
            // (an empty one falls down by itself, so a standing one has gold)
            if RA_OnMine(GetUnitTypeId(RA_BU[i])) then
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
        if m != null and GetUnitTypeId(m) != 0 and (RA_Digs(p) or GetResourceAmount(m) > 0) and RA_MN < 8 then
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
                if RA_Race[p] != 1 and LoadUnitHandle(RA_HT, GetHandleId(RA_KU[j]), 8) == u then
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
            if m < RA_MN and RA_Race[p] != 4 and GetUnitTypeId(u) != 'hE02' then
                set RA_WJ[i] = 1
                set RA_MW[m] = RA_MW[m] + 1
                call RA_ToMine(p, u, RA_MU[m])
            elseif RA_WJ[i] == 0 and RA_Race[p] != 1 then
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

// the Brood Tenders (RA_VU): three dig at each mine, one more goes into the hall and, later, into the other buildings she
// can rule from. Jobs (key 1): 1 digging, 7 on the way into a building. Runs after RA_Workers (RA_Dig)
function RA_Tenders takes integer p returns nothing
    local integer i = 0
    local integer j
    local integer h
    local integer m
    local integer job
    local real since
    local unit u
    loop
        exitwhen i >= RA_VN
        set u = RA_VU[i]
        set h = GetHandleId(u)
        set job = LoadInteger(RA_HT, h, 1)
        set since = RA_T - LoadReal(RA_HT, h, 3)
        if IsUnitLoaded(u) then
            call SaveInteger(RA_HT, h, 1, 0)
        elseif job == 1 then
            set m = 0
            loop
                exitwhen m >= RA_MN or RA_MU[m] == LoadUnitHandle(RA_HT, h, 2)
                set m = m + 1
            endloop
            if m >= RA_MN or RA_MW[m] >= 3 then
                call SaveInteger(RA_HT, h, 1, 0)
                if m >= RA_MN and since > 2.0 and CM_Dist(GetUnitX(u), GetUnitY(u), RA_HX[p], RA_HY[p]) > 1500.0 then
                    // that mine is empty, lost or not safe
                    call IssuePointOrder(u, "move", RA_HX[p], RA_HY[p] - 300.0)
                endif
            else
                set RA_MW[m] = RA_MW[m] + 1
                if GetUnitCurrentOrder(u) == 0 and since > 3.0 and (RA_Dig[p] == 0 or since > 25.0 or CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(RA_MU[m]), GetUnitY(RA_MU[m])) > 420.0) then
                    call RA_Thrash(p, u)
                    call SaveInteger(RA_HT, h, 15, LoadInteger(RA_HT, h, 15) + 1)
                    call RA_ToMine(p, u, RA_MU[m])
                endif
            endif
        elseif job == 7 and since > 12.0 then
            // she did not get in
            call SaveInteger(RA_HT, h, 1, 0)
            call SaveReal(RA_HT, h, 21, RA_T + 30.0)
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= RA_VN
        set u = RA_VU[i]
        set h = GetHandleId(u)
        if not IsUnitLoaded(u) and LoadInteger(RA_HT, h, 1) == 0 then
            set m = 0
            loop
                exitwhen m >= RA_MN or RA_MW[m] < 3
                set m = m + 1
            endloop
            if m < RA_MN then
                set RA_MW[m] = RA_MW[m] + 1
                call RA_ToMine(p, u, RA_MU[m])
            elseif RA_T >= LoadReal(RA_HT, h, 21) and CM_Dist(GetUnitX(u), GetUnitY(u), RA_HX[p], RA_HY[p]) < 2500.0 then
                // a building nobody rules from; one that has just been asked is left alone
                set j = 0
                loop
                    exitwhen j >= RA_BN
                    if NB_Rules(GetUnitTypeId(RA_BU[j])) and NB_Ruler(RA_BU[j]) == null and RA_T >= LoadReal(RA_HT, GetHandleId(RA_BU[j]), 21) then
                        call SaveReal(RA_HT, GetHandleId(RA_BU[j]), 21, RA_T + 14.0)
                        call SaveInteger(RA_HT, h, 1, 7)
                        call SaveReal(RA_HT, h, 3, RA_T)
                        call IssueTargetOrderById(u, 851971, RA_BU[j])
                        set j = RA_BN
                    endif
                    set j = j + 1
                endloop
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

// Egg Sacs for gold: as many free ones as the gold can fill (a Tender of the player has to be alive)
function RA_Sacs takes integer p, integer food returns nothing
    local integer k = RA_K('nN25')
    local integer n = RA_Idle[k]
    local integer want = IMinBJ(3 + RA_L, 1 + RA_Go / 220)
    local integer price = NB_Price(Player(p))
    if RA_VN == 0 or RA_FoodU >= food or RA_FoodU + 2 > RA_FoodC then
        return
    endif
    loop
        exitwhen n >= want or RA_Go < price + 125
        exitwhen NB_Hoard(Player(p), 1) == 0
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - price)
        set RA_Go = RA_Go - price
        set n = n + 1
    endloop
endfunction

// Trapdoor Spiders on the ways into the base: now and then a Laborer buries one
function RA_Bury takes integer p returns nothing
    local integer i = 0
    local real a
    local real d
    local real x
    local real y
    if RA_L == 0 or RA_T < RA_TrapT[p] or not RA_Has('nN26') then
        return
    endif
    set RA_TrapT[p] = RA_T + 45.0 - 10.0 * I2R(RA_L)
    loop
        exitwhen i >= RA_WN
        if RA_WJ[i] == 2 and not IsUnitHidden(RA_WU[i]) and BlzGetUnitAbilityCooldownRemaining(RA_WU[i], 'AQtr') <= 0.0 and CM_Dist(GetUnitX(RA_WU[i]), GetUnitY(RA_WU[i]), RA_HX[p], RA_HY[p]) < 2200.0 then
            // where the enemies come from: the side of the middle of the map
            set a = Atan2(-RA_HY[p], -RA_HX[p]) + GetRandomReal(-0.8, 0.8)
            set d = GetRandomReal(1000.0, 1700.0)
            set x = RA_HX[p] + d * Cos(a)
            set y = RA_HY[p] + d * Sin(a)
            if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) and IssuePointOrder(RA_WU[i], "stasistrap", x, y) then
                call SaveReal(RA_HT, GetHandleId(RA_WU[i]), 3, RA_T)
            endif
            return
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
        // (an Egg Sac mends itself, and hatches soon)
        if GetUnitTypeId(b) != 'nN25' and GetWidgetLife(b) < 0.8 * GetUnitState(b, UNIT_STATE_MAX_LIFE) and RA_T >= LoadReal(RA_HT, GetHandleId(b), 11) then
            call SaveReal(RA_HT, GetHandleId(b), 11, RA_T + 25.0)
            if CM_EnemyPow(TeamOf(p), GetUnitX(b), GetUnitY(b), 1400.0) <= 0.0 then
                set RA_Hands = 2
                set w = RA_Builder(GetUnitX(b), GetUnitY(b))
                set RA_Hands = 0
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

// buildings somebody has to raise (not the Void's): when the walls stop growing a worker goes (back) to them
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
                    set RA_Hands = 2
                    set w = RA_Builder(GetUnitX(u), GetUnitY(u))
                    set RA_Hands = 0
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
                        call RA_Log(p, "sends a worker to " + GetUnitName(u))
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
        if RA_PdU[j] != null and (RA_Gt[RA_PdK[j]] > 0 or RA_OnMine(RA_Id[RA_PdK[j]])) and CM_Dist(RA_PdX[j], RA_PdY[j], GetUnitX(m), GetUnitY(m)) < 1500.0 then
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
            if GetOwningPlayer(u) != Player(p) or RA_OnMine(id) or RA_Gt[RA_K(id)] > 0 then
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

// another gold mine: the Void and the Nerubians build on it, the others raise a hall beside it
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
    elseif RA_Race[p] == 3 then
        set k = RA_K('nG20')
    elseif RA_Race[p] == 5 then
        set k = RA_K('hE20')
    elseif RA_Race[p] == 4 then
        set k = RA_K('nN23')
    endif
    // what is being built already counts
    set i = RA_C[k] - RA_D[k]
    if RA_MN + RA_MD + i >= mines or RA_T < RA_Blk[p * 256 + k] then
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
        if RA_Digs(p) then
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
        set RA_Lu = RA_Lu - 135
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
            elseif RA_T - RA_HrT[s] >= CH_ReviveTime(h) and GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) >= CH_ReviveCost(h) and RA_Alive(RA_Home[p]) and HL_Altar(p) then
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

//---------------------------------------------------------------------------  where a player fights
// the enemies around (x, y) that belong to players, not creeps: RA_FoeN of them, RA_FoeU one in their midst
function RA_Crowd takes player me, real x, real y, real r returns nothing
    local integer n = BZ_Foes(me, x, y, r)
    local integer i = 0
    set RA_FoeN = 0
    set RA_FoeU = null
    loop
        exitwhen i >= n
        if GetPlayerId(GetOwningPlayer(BZ_A[i])) < bj_MAX_PLAYERS then
            set BZ_A[RA_FoeN] = BZ_A[i]
            set RA_FoeN = RA_FoeN + 1
        endif
        set i = i + 1
    endloop
    if RA_FoeN > 0 then
        set RA_FoeU = BZ_A[RA_FoeN / 2]
    endif
endfunction

// RA_FN enemies where the player fights (0: nowhere), RA_FX / RA_FY the middle of its own ranks there (its base, if the raid is
// there), RA_FU an enemy in the midst of them; RA_AN of its fighters are far from home, RA_AX / RA_AY their middle.
// The centre the commander keeps (awGCX) will not do: it lies between the players that march together and between the front and
// those who follow. In the game of 2026-12-27 that was up to 4900 from the Void's army, where nobody stood. So the
// fighters are asked, one for all that stand within 600 of it: the one with the most enemies within 900 is the front.
// (RA_Fc*: what was found is good for the player's next turn too, the search is the dearest part of it)
function RA_Front takes integer p returns nothing
    local player me = Player(p)
    local unit u
    local integer spots = 0
    local integer i
    local real x
    local real y
    if RA_T < RA_FcT[p] and (RA_FcN[p] == 0 or GetUnitTypeId(RA_FcU[p]) != 0) then
        set RA_FN = RA_FcN[p]
        set RA_FU = RA_FcU[p]
        set RA_FX = RA_FcX[p]
        set RA_FY = RA_FcY[p]
        set RA_AN = RA_FcA[p]
        set RA_AX = RA_FcV[p]
        set RA_AY = RA_FcW[p]
        set me = null
        return
    endif
    set RA_FN = 0
    set RA_FU = null
    set RA_FX = RA_HX[p]
    set RA_FY = RA_HY[p]
    set RA_AN = 0
    set RA_AX = 0.0
    set RA_AY = 0.0
    call GroupEnumUnitsOfPlayer(RA_GF, me, null)
    loop
        set u = FirstOfGroup(RA_GF)
        exitwhen u == null
        call GroupRemoveUnit(RA_GF, u)
        if CM_IsCombat(u) then
            set x = GetUnitX(u)
            set y = GetUnitY(u)
            if CM_Dist(x, y, RA_HX[p], RA_HY[p]) > 4500.0 then
                set RA_AN = RA_AN + 1
                set RA_AX = RA_AX + x
                set RA_AY = RA_AY + y
            endif
            // (twelve enemies at one place: no need to look further)
            if spots < 14 and RA_FN < 12 then
                set i = 0
                loop
                    exitwhen i >= spots
                    exitwhen (x - RA_SpX[i]) * (x - RA_SpX[i]) + (y - RA_SpY[i]) * (y - RA_SpY[i]) < 360000.0
                    set i = i + 1
                endloop
                if i >= spots then
                    set RA_SpX[spots] = x
                    set RA_SpY[spots] = y
                    set spots = spots + 1
                    call RA_Crowd(me, x, y, 900.0)
                    if RA_FoeN > RA_FN then
                        set RA_FN = RA_FoeN
                        set RA_FU = RA_FoeU
                        set RA_FX = x
                        set RA_FY = y
                    endif
                endif
            endif
        endif
    endloop
    if RA_AN > 0 then
        set RA_AX = RA_AX / I2R(RA_AN)
        set RA_AY = RA_AY / I2R(RA_AN)
    endif
    if RA_FN > 0 then
        set i = 0
        set x = 0.0
        set y = 0.0
        call GroupEnumUnitsInRange(RA_GF, RA_FX, RA_FY, 900.0, null)
        loop
            set u = FirstOfGroup(RA_GF)
            exitwhen u == null
            call GroupRemoveUnit(RA_GF, u)
            if GetOwningPlayer(u) == me and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
                set i = i + 1
                set x = x + GetUnitX(u)
                set y = y + GetUnitY(u)
            endif
        endloop
        if i > 0 then
            set RA_FX = x / I2R(i)
            set RA_FY = y / I2R(i)
        endif
    endif
    if RA_FN < 4 then
        call RA_Crowd(me, RA_HX[p], RA_HY[p], 1500.0)
        if RA_FoeN > RA_FN then
            set RA_FN = RA_FoeN
            set RA_FU = RA_FoeU
            set RA_FX = RA_HX[p]
            set RA_FY = RA_HY[p]
        endif
    endif
    set RA_FcT[p] = RA_T + 1.8
    set RA_FcN[p] = RA_FN
    set RA_FcU[p] = RA_FU
    set RA_FcX[p] = RA_FX
    set RA_FcY[p] = RA_FY
    set RA_FcA[p] = RA_AN
    set RA_FcV[p] = RA_AX
    set RA_FcW[p] = RA_AY
    set me = null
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
    // (RA_Front has just been asked)
    if RA_FN > 0 and CM_Dist(RA_FX, RA_FY, RA_HX[p], RA_HY[p]) > 4500.0 then
        set x = RA_FX
        set y = RA_FY
    elseif RA_AN >= 6 then
        set x = RA_AX
        set y = RA_AY
    else
        set x = RA_HX[p]
        set y = RA_HY[p]
    endif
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
        if id == 'hB05' and not LoadBoolean(RA_HT, GetHandleId(u), 16) then
            call SaveBoolean(RA_HT, GetHandleId(u), 16, true)
            call IssueImmediateOrder(u, "healon")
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

// The Naga's units and Queen Azshara: the sea called up where they fight, bubbles and shields for friends, an Old One
// against the spells of a hero, minds held, enemies lifted, netted, shackled; the Tidestone where the army (or the base)
// is hard pressed. A unit looks round every four seconds, a few of them each turn
function RA_NagaMagic takes integer p returns nothing
    local player me = Player(p)
    local unit u
    local unit v
    local unit near
    local unit big
    local unit weak
    local unit mind
    local unit hurt
    local integer id
    local integer h
    local integer foes
    local integer auto
    local integer looks = 0
    local integer st = GetPlayerTechCount(me, 'RG05', true)
    local integer ft = GetPlayerTechCount(me, 'RG06', true)
    local integer gt = GetPlayerTechCount(me, 'RG14', true)
    local boolean nets = GetPlayerTechCount(me, 'RG08', true) > 0
    local boolean lash = GetPlayerTechCount(me, 'RG09', true) > 0
    local boolean deep = GetPlayerTechCount(me, 'RG18', true) > 0
    local boolean wash = GetPlayerTechCount(me, 'RG19', true) > 0
    local boolean chain = NG_SlavesOf(me) < 2 * HL_Allowed(p)
    local boolean ready
    local boolean plain
    local real mana
    local real x
    local real y
    local real d
    local real nd
    local real bl
    local real wl
    local real ml
    local real hl
    call GroupEnumUnitsOfPlayer(RA_G, me, null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null or looks >= 12
        call GroupRemoveUnit(RA_G, u)
        set id = GetUnitTypeId(u)
        set h = GetHandleId(u)
        // the spells that cast themselves (one a unit: the last switched on)
        set auto = LoadInteger(RA_HT, h, 16)
        if id == 'nG06' then
            if st > 0 and auto < 2 then
                call SaveInteger(RA_HT, h, 16, 2)
                call IssueImmediateOrder(u, "frostarmoron")
            elseif auto == 0 then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "parasiteon")
            endif
        elseif auto == 0 then
            if id == 'nG03' then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "innerfireon")
            elseif id == 'nG07' and ft > 0 then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "curseon")
            elseif id == 'nG08' and lash then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "bloodluston")
            elseif id == 'nG11' and wash then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "autodispelon")
            endif
        endif
        if id == 'nG08' and not LoadBoolean(RA_HT, h, 20) and RA_T >= LoadReal(RA_HT, h, 19) then
            // the game's own AI would try the shackles on units that are not weakened, be stopped (NG_OnChannel) and do
            // nothing else: the spell is locked but for the seconds after an order below
            call SaveBoolean(RA_HT, h, 20, true)
            call BlzUnitDisableAbility(u, 'AGsh', true, false)
        endif
        set ready = false
        set mana = GetUnitState(u, UNIT_STATE_MANA)
        if ((id < 'nG03' or id > 'nG22') and id != 'HG02') or GetWidgetLife(u) <= 0.405 or RA_T < LoadReal(RA_HT, h, 19) then
            // nothing to cast, or it has just looked
        elseif id == 'nG22' then
            set ready = BlzGetUnitAbilityCooldownRemaining(u, 'AGgt') <= 0.0
        elseif not CM_Free(u) then
            // busy with an order of the commander
        elseif id == 'HG02' then
            set ready = GetUnitAbilityLevel(u, 'AGa1') > 0 and mana >= 110.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGa1') <= 0.0
        elseif id == 'nG03' then
            set ready = (gt >= 1 and mana >= 100.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGes') <= 0.0) or (gt >= 2 and mana >= 200.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGse') <= 0.0)
        elseif id == 'nG04' then
            set ready = nets and BlzGetUnitAbilityCooldownRemaining(u, 'AGen') <= 0.0
        elseif id == 'nG06' then
            set ready = mana >= 75.0
        elseif id == 'nG07' then
            set ready = ft >= 2 and mana >= 80.0 and GetUnitCurrentOrder(u) != NG_OrdHold and BlzGetUnitAbilityCooldownRemaining(u, 'AGhy') <= 0.0
        elseif id == 'nG08' then
            set ready = chain and mana >= 120.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGsh') <= 0.0
        elseif id == 'nG09' then
            set ready = (mana >= 100.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGcw') <= 0.0) or (deep and mana >= 150.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGel') <= 0.0)
        endif
        if ready then
            set looks = looks + 1
            call SaveReal(RA_HT, h, 19, RA_T + 4.0)
            set x = GetUnitX(u)
            set y = GetUnitY(u)
            if id == 'nG22' then
                // where the army fights, or on a raid of the base
                call RA_Front(p)
                set foes = RA_FN
                if foes >= 4 then
                    // on the one in the middle of the list: among them, not at the edge
                    set v = RA_FU
                    if IssuePointOrder(u, "volcano", GetUnitX(v), GetUnitY(v)) and RA_Debug then
                        call RA_Log(p, "the Tidestone against " + I2S(foes) + " enemies at " + I2S(R2I(GetUnitX(v))) + "," + I2S(R2I(GetUnitY(v))))
                    endif
                endif
            else
                // near the nearest enemy, big the greatest, weak one for the shackles, mind one to hold, hurt the friend worst off
                set near = null
                set big = null
                set weak = null
                set mind = null
                set hurt = null
                set foes = 0
                set nd = 1000000.0
                set bl = 0.0
                set wl = 0.0
                set ml = 1.0
                set hl = 0.7
                call GroupEnumUnitsInRange(RA_G2, x, y, 800.0, null)
                loop
                    set v = FirstOfGroup(RA_G2)
                    exitwhen v == null
                    call GroupRemoveUnit(RA_G2, v)
                    if GetWidgetLife(v) > 0.405 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(v, 'Aloc') == 0 and not IsUnitHidden(v) then
                        if IsUnitEnemy(v, me) then
                            if GetOwningPlayer(v) != Player(PLAYER_NEUTRAL_PASSIVE) and IsUnitVisible(v, me) then
                                set foes = foes + 1
                                set d = CM_Dist(x, y, GetUnitX(v), GetUnitY(v))
                                if d < nd then
                                    set nd = d
                                    set near = v
                                endif
                                set plain = not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) and not IsUnitType(v, UNIT_TYPE_MECHANICAL)
                                set d = I2R(GetUnitLevel(v))
                                if IsUnitType(v, UNIT_TYPE_HERO) then
                                    set d = d + 100.0
                                endif
                                if d > bl and plain then
                                    set bl = d
                                    set big = v
                                endif
                                if plain and d <= 5.0 and not IsUnitType(v, UNIT_TYPE_PEON) then
                                    if d > ml then
                                        set ml = d
                                        set mind = v
                                    endif
                                    if d > wl and not IsUnitType(v, UNIT_TYPE_SUMMONED) and GetWidgetLife(v) < 0.48 * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                                        set wl = d
                                        set weak = v
                                    endif
                                endif
                            endif
                        elseif IsUnitAlly(v, me) and GetWidgetLife(v) < hl * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                            set hl = GetWidgetLife(v) / GetUnitState(v, UNIT_STATE_MAX_LIFE)
                            set hurt = v
                        endif
                    endif
                endloop
                if near == null then
                    // no fight here
                elseif id == 'HG02' then
                    if hurt != null then
                        call IssuePointOrder(u, "rainoffire", GetUnitX(hurt), GetUnitY(hurt))
                    endif
                elseif id == 'nG03' then
                    if gt >= 2 and bl >= 100.0 and mana >= 200.0 and RA_T >= RA_EyeT[p] and BlzGetUnitAbilityCooldownRemaining(u, 'AGse') <= 0.0 then
                        // half way to the hero whose spells it is to eat; one a player at a time
                        if IssuePointOrder(u, "stasistrap", (x + GetUnitX(big)) * 0.5, (y + GetUnitY(big)) * 0.5) then
                            set RA_EyeT[p] = RA_T + 14.0
                        endif
                    elseif hurt != null and BlzGetUnitAbilityCooldownRemaining(u, 'AGes') <= 0.0 and mana >= 100.0 then
                        call IssueTargetOrder(u, "antimagicshell", hurt)
                    endif
                elseif id == 'nG04' then
                    if IsUnitType(near, UNIT_TYPE_FLYING) then
                        call IssueTargetOrder(u, "ensnare", near)
                    elseif bl >= 100.0 then
                        call IssueTargetOrder(u, "ensnare", big)
                    endif
                elseif id == 'nG06' then
                    if GetUnitAbilityLevel(u, 'BHG1') == 0 and foes >= 2 and RA_T >= RA_PoolT[p] and BlzGetUnitAbilityCooldownRemaining(u, 'AGtp') <= 0.0 then
                        // half way to the enemy: both sides stand in it
                        if IssuePointOrder(u, "rainofchaos", (x + GetUnitX(near)) * 0.5, (y + GetUnitY(near)) * 0.5) then
                            set RA_PoolT[p] = RA_T + 6.0
                        endif
                    elseif st >= 2 and big != null and foes >= 3 and mana >= 100.0 and not IsUnitType(big, UNIT_TYPE_FLYING) and BlzGetUnitAbilityCooldownRemaining(u, 'AGgy') <= 0.0 then
                        call IssueTargetOrder(u, "cyclone", big)
                    elseif st >= 1 and mind != null and GetUnitAbilityLevel(mind, 'BNpa') == 0 then
                        // (her Ice Armor casts itself then, the parasites do not)
                        call IssueTargetOrder(u, "parasite", mind)
                    endif
                elseif id == 'nG07' then
                    if mind != null and foes >= 2 then
                        call IssueTargetOrder(u, "doom", mind)
                    endif
                elseif id == 'nG08' then
                    if weak != null then
                        call SaveBoolean(RA_HT, h, 20, false)
                        call BlzUnitDisableAbility(u, 'AGsh', false, false)
                        if IssueTargetOrder(u, "charm", weak) then
                            // one at a time: the next turn counts again
                            set chain = false
                        endif
                    endif
                elseif id == 'nG09' then
                    if deep and mana >= 150.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGel') <= 0.0 then
                        call IssueImmediateOrder(u, "waterelemental")
                    elseif foes >= 2 and nd <= 600.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AGcw') <= 0.0 then
                        call IssuePointOrder(u, "carrionswarm", GetUnitX(near), GetUnitY(near))
                    endif
                endif
            endif
        endif
    endloop
    call GroupClear(RA_G)
    set me = null
    set u = null
    set v = null
    set near = null
    set big = null
    set weak = null
    set mind = null
    set hurt = null
endfunction

// what is around a unit: RA_Foes enemies, RA_Near the nearest (RA_NearD away), RA_Big the greatest that a spell can hold
// (RA_BigL: its level, heroes + 100), RA_Hurt the friend worst off, if below 70% (not the unit itself)
function RA_Look takes player me, unit u, real r returns nothing
    local unit v
    local real d
    local real hl = 0.7
    set RA_Near = null
    set RA_Big = null
    set RA_Hurt = null
    set RA_Foes = 0
    set RA_NearD = 1000000.0
    set RA_BigL = 0.0
    call GroupEnumUnitsInRange(RA_G2, GetUnitX(u), GetUnitY(u), r, null)
    loop
        set v = FirstOfGroup(RA_G2)
        exitwhen v == null
        call GroupRemoveUnit(RA_G2, v)
        if GetWidgetLife(v) > 0.405 and v != u and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(v, 'Aloc') == 0 and not IsUnitHidden(v) then
            if IsUnitEnemy(v, me) then
                if GetOwningPlayer(v) != Player(PLAYER_NEUTRAL_PASSIVE) and IsUnitVisible(v, me) then
                    set RA_Foes = RA_Foes + 1
                    set d = CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(v), GetUnitY(v))
                    if d < RA_NearD then
                        set RA_NearD = d
                        set RA_Near = v
                    endif
                    if not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) and not IsUnitType(v, UNIT_TYPE_MECHANICAL) then
                        set d = I2R(GetUnitLevel(v))
                        if IsUnitType(v, UNIT_TYPE_HERO) then
                            set d = d + 100.0
                        endif
                        if d > RA_BigL then
                            set RA_BigL = d
                            set RA_Big = v
                        endif
                    endif
                endif
            elseif IsUnitAlly(v, me) and not IsUnitType(v, UNIT_TYPE_MECHANICAL) and GetWidgetLife(v) < hl * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                set hl = GetWidgetLife(v) / GetUnitState(v, UNIT_STATE_MAX_LIFE)
                set RA_Hurt = v
            endif
        endif
    endloop
endfunction

// The Nerubians' units: Warriors that rush, Tenders that feed the wounded, souls shut in silk, bile poured out, hisses; the
// Grand Vizier pulls friends out of a fight and enemy heroes into it
function RA_NerubMagic takes integer p returns nothing
    local player me = Player(p)
    local unit u
    local integer id
    local integer h
    local integer auto
    local integer looks = 0
    local boolean rush = GetPlayerTechCount(me, 'RQ08', true) > 0
    local boolean gush = GetPlayerTechCount(me, 'RQ13', true) > 0
    local integer seer = GetPlayerTechCount(me, 'RQ15', true)
    local integer wise = GetPlayerTechCount(me, 'RQ14', true)
    local boolean ready
    local real mana
    call GroupEnumUnitsOfPlayer(RA_G, me, null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null or looks >= 12
        call GroupRemoveUnit(RA_G, u)
        set id = GetUnitTypeId(u)
        if ((id >= 'nN02' and id <= 'nN11') or id == 'HN03') and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) then
            set h = GetHandleId(u)
            // the spells that cast themselves (one a unit: the last switched on); once they know how, every second Scholar
            // quickens instead of healing
            set auto = LoadInteger(RA_HT, h, 16)
            if id == 'nN08' and auto == 0 then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "parasiteon")
            elseif id == 'nN07' and auto < 2 and wise >= 2 and ModuloInteger(h, 2) == 0 then
                call SaveInteger(RA_HT, h, 16, 2)
                call IssueImmediateOrder(u, "bloodluston")
            elseif id == 'nN07' and auto == 0 then
                call SaveInteger(RA_HT, h, 16, 1)
                call IssueImmediateOrder(u, "healon")
            endif
            set mana = GetUnitState(u, UNIT_STATE_MANA)
            set ready = false
            if RA_T < LoadReal(RA_HT, h, 19) or not CM_Free(u) then
                // it has just looked, or is busy with an order of the commander
            elseif id == 'nN02' then
                set ready = mana >= 50.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AQnc') <= 0.0
            elseif id == 'nN03' then
                set ready = rush and BlzGetUnitAbilityCooldownRemaining(u, 'AQru') <= 0.0
            elseif id == 'nN08' then
                set ready = seer >= 2 and mana >= 110.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AQpr') <= 0.0
            elseif id == 'nN09' then
                set ready = BlzGetUnitAbilityCooldownRemaining(u, 'AQhs') <= 0.0
            elseif id == 'nN11' then
                set ready = gush and BlzGetUnitAbilityCooldownRemaining(u, 'AQgu') <= 0.0
            elseif id == 'HN03' then
                set ready = GetUnitAbilityLevel(u, 'AQv1') > 0 and mana >= 85.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AQv1') <= 0.0
            endif
            if ready then
                set looks = looks + 1
                call SaveReal(RA_HT, h, 19, RA_T + 3.0)
                call RA_Look(me, u, 800.0)
                if id == 'nN02' then
                    if RA_Hurt != null and CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(RA_Hurt), GetUnitY(RA_Hurt)) < 700.0 and GetUnitAbilityLevel(RA_Hurt, 'BHQA') == 0 then
                        call IssueTargetOrder(u, "rejuvination", RA_Hurt)
                    endif
                elseif RA_Near == null then
                    // no fight here
                elseif id == 'HN03' then
                    if RA_Hurt != null and GetWidgetLife(RA_Hurt) < 0.45 * GetUnitState(RA_Hurt, UNIT_STATE_MAX_LIFE) and not IsUnitType(RA_Hurt, UNIT_TYPE_PEON) then
                        call IssueTargetOrder(u, "spiritlink", RA_Hurt)
                    elseif RA_BigL >= 100.0 and CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(RA_Big), GetUnitY(RA_Big)) > 300.0 then
                        call IssueTargetOrder(u, "spiritlink", RA_Big)
                    endif
                elseif id == 'nN03' then
                    if RA_NearD > 220.0 and not IsUnitType(RA_Near, UNIT_TYPE_FLYING) then
                        call IssueImmediateOrder(u, "berserk")
                        call IssueTargetOrder(u, "attack", RA_Near)
                    endif
                elseif id == 'nN08' then
                    if RA_Big != null and (RA_BigL >= 100.0 or RA_BigL >= 4.0) and GetUnitAbilityLevel(RA_Big, 'BHQ1') == 0 then
                        call IssueTargetOrder(u, "soulburn", RA_Big)
                    endif
                elseif id == 'nN09' then
                    if RA_Foes >= 2 and RA_NearD < 350.0 then
                        call IssueImmediateOrder(u, "taunt")
                    endif
                elseif RA_Foes >= 2 and not IsUnitType(RA_Near, UNIT_TYPE_FLYING) then
                    call IssuePointOrder(u, "acidbomb", GetUnitX(RA_Near), GetUnitY(RA_Near))
                endif
            endif
        endif
    endloop
    call GroupClear(RA_G)
    set me = null
    set u = null
endfunction

// The High Elves: a Captive Sun where the army fights or the base is raided, a Sunlancer from a tower that is attacked; the
// units' own spells: suppression and chains, hawks, shackles for what flies, glare for towers, shields up against arrows
function RA_ElfMagic takes integer p returns nothing
    local player me = Player(p)
    local unit u
    local unit v
    local integer id
    local integer h
    local integer auto
    local integer foes
    local integer looks = 0
    local integer light = GetPlayerTechCount(me, 'RZ17', true)
    local integer chain = GetPlayerTechCount(me, 'RZ16', true)
    local boolean hawk = GetPlayerTechCount(me, 'RZ09', true) > 0
    local boolean glare = GetPlayerTechCount(me, 'RZ20', true) > 0
    local boolean shield = GetPlayerTechCount(me, 'RZ05', true) > 0
    local boolean touch = GetPlayerTechCount(me, 'RZ19', true) > 0
    local boolean ready
    local real mana
    local real d
    local real nd
    call GroupEnumUnitsOfPlayer(RA_G, me, null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null or looks >= 12
        call GroupRemoveUnit(RA_G, u)
        set id = GetUnitTypeId(u)
        if ((id >= 'hE03' and id <= 'hE14') or id == 'hE20' or id == 'hE21' or id == 'hE22' or id == 'hE36') and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) then
            set h = GetHandleId(u)
            // the spells that cast themselves (one a unit: the last switched on); once they know how, every second Priest
            // carries the light instead of healing
            set auto = LoadInteger(RA_HT, h, 16)
            if id == 'hE10' and auto < 2 and light >= 2 and ModuloInteger(h, 2) == 0 then
                call SaveInteger(RA_HT, h, 16, 2)
                call IssueImmediateOrder(u, "innerfireon")
            elseif auto == 0 then
                if id == 'hE10' then
                    call SaveInteger(RA_HT, h, 16, 1)
                    call IssueImmediateOrder(u, "healon")
                elseif id == 'hE11' then
                    call SaveInteger(RA_HT, h, 16, 1)
                    call IssueImmediateOrder(u, "slowon")
                elseif id == 'hE12' then
                    call SaveInteger(RA_HT, h, 16, 1)
                    call IssueImmediateOrder(u, "spellstealon")
                elseif id == 'hE08' then
                    call SaveInteger(RA_HT, h, 16, 1)
                    call IssueImmediateOrder(u, "curseon")
                elseif id == 'hE14' and touch then
                    call SaveInteger(RA_HT, h, 16, 1)
                    call IssueImmediateOrder(u, "replenishmanaon")
                endif
            endif
            set mana = GetUnitState(u, UNIT_STATE_MANA)
            set ready = false
            if RA_T < LoadReal(RA_HT, h, 19) then
                // it has just looked
            elseif id >= 'hE20' and id <= 'hE22' then
                set ready = RA_Tier >= 2 and BlzGetUnitAbilityCooldownRemaining(u, 'AZev') <= 0.0
            elseif id == 'hE36' then
                set ready = BlzGetUnitAbilityCooldownRemaining(u, 'AZsl') <= 0.0
            elseif not CM_Free(u) then
                // busy with an order of the commander
            elseif id == 'hE03' then
                set ready = shield
            elseif id == 'hE05' then
                set ready = hawk and BlzGetUnitAbilityCooldownRemaining(u, 'AZhk') <= 0.0
            elseif id == 'hE08' then
                set ready = chain >= 2 and mana >= 100.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AZbi') <= 0.0
            elseif id == 'hE13' then
                set ready = (mana >= 75.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AZsh') <= 0.0) or (glare and mana >= 100.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AZbs') <= 0.0)
            endif
            if ready then
                set looks = looks + 1
                call SaveReal(RA_HT, h, 19, RA_T + 3.0)
                if id >= 'hE20' and id <= 'hE22' then
                    // where the army fights, or on a raid of the base
                    call RA_Front(p)
                    set foes = RA_FN
                    if foes >= 4 then
                        set v = RA_FU
                        if IsUnitVisible(v, me) and IssuePointOrder(u, "rainoffire", GetUnitX(v), GetUnitY(v)) and RA_Debug then
                            call RA_Log(p, "evokes the sun against " + I2S(foes) + " enemies at " + I2S(R2I(GetUnitX(v))) + "," + I2S(R2I(GetUnitY(v))))
                        endif
                    endif
                elseif id == 'hE36' then
                    if BZ_Foes(me, GetUnitX(u), GetUnitY(u), 800.0) >= 3 then
                        call IssueImmediateOrder(u, "waterelemental")
                    endif
                elseif id == 'hE13' then
                    // the best enemy that flies, else a tower
                    set v = null
                    set nd = 0.0
                    set foes = BZ_Foes(me, GetUnitX(u), GetUnitY(u), 700.0)
                    loop
                        exitwhen foes <= 0
                        set foes = foes - 1
                        if IsUnitType(BZ_A[foes], UNIT_TYPE_FLYING) and IsUnitVisible(BZ_A[foes], me) and not IsUnitType(BZ_A[foes], UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(BZ_A[foes], 'BHZ8') == 0 then
                            set d = I2R(GetUnitLevel(BZ_A[foes])) + 1.0
                            if d > nd then
                                set nd = d
                                set v = BZ_A[foes]
                            endif
                        endif
                    endloop
                    if v != null and mana >= 75.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AZsh') <= 0.0 then
                        call IssueTargetOrder(u, "magicleash", v)
                    elseif glare and mana >= 100.0 and RA_T >= RA_EyeT[p] then
                        call GroupEnumUnitsInRange(RA_G2, GetUnitX(u), GetUnitY(u), 800.0, null)
                        loop
                            set v = FirstOfGroup(RA_G2)
                            exitwhen v == null
                            call GroupRemoveUnit(RA_G2, v)
                            if GetWidgetLife(v) > 0.405 and IsUnitType(v, UNIT_TYPE_STRUCTURE) and IsUnitEnemy(v, me) and IsUnitType(v, UNIT_TYPE_ATTACKS_FLYING) then
                                if IssuePointOrder(u, "cloudoffog", GetUnitX(v), GetUnitY(v)) then
                                    set RA_EyeT[p] = RA_T + 12.0
                                endif
                                call GroupClear(RA_G2)
                                exitwhen true
                            endif
                        endloop
                    endif
                else
                    call RA_Look(me, u, 800.0)
                    if id == 'hE03' then
                        // shields up on the way through arrows, down in the melee
                        if RA_Near != null and RA_NearD > 260.0 and IsUnitType(RA_Near, UNIT_TYPE_RANGED_ATTACKER) then
                            if auto == 0 then
                                call SaveInteger(RA_HT, h, 16, 1)
                                call IssueImmediateOrder(u, "defend")
                            endif
                        elseif auto != 0 then
                            call SaveInteger(RA_HT, h, 16, 0)
                            call IssueImmediateOrder(u, "undefend")
                        endif
                    elseif RA_Near == null then
                        // no fight here
                    elseif id == 'hE05' then
                        call IssueImmediateOrder(u, "summonwareagle")
                    elseif RA_Big != null and RA_BigL < 100.0 and RA_BigL >= 3.0 and not IsUnitType(RA_Big, UNIT_TYPE_FLYING) and GetUnitAbilityLevel(RA_Big, 'BHZ8') == 0 then
                        call IssueTargetOrder(u, "magicleash", RA_Big)
                    endif
                endif
            endif
        endif
    endloop
    call GroupClear(RA_G)
    set me = null
    set u = null
    set v = null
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
        // (all but the Void feed more workers)
        set t = 6 + 5 * IMinBJ(2, RA_Race[RA_P]) + R2I(m * 3.0)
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
    if RA_Num('hB02') >= 3 and RA_Num('hB05') + RA_Num('hB06') >= 2 then
        call RA_Want('RB12', 1)
    endif
    if RA_Num('hB04') >= 3 then
        call RA_Want('RB13', 1)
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

// The Naga: an economy like the Highborne's; the food comes from Coral Beds, which also bring gold at every ebb. Mur'gul
// Reavers and Snap Dragons open for all three armies: 0 the queen's court (myrmidons, sirens, flayers and gardeners), 1 the
// chained host (slaves under the whip, shackled creeps), 2 the beasts of the deep. Two Royal Guards join any of them
function RA_PlanNaga takes nothing returns nothing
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
    // Slaves: five to a mine, the rest cut wood
    set w = 5 * n + IMinBJ(5 + RA_L + R2I(m / 1.5), 7 + RA_L + 3 * n)
    if RA_Lu > 800 and RA_Go < 1500 then
        set w = IMaxBJ(5 * n + 3, IMinBJ(w, RA_Num('nG01')))
    elseif RA_L >= 1 and RA_Lu < 200 and RA_Go > 600 then
        set w = w + 3
    endif
    call RA_Want('nG20', 1)
    call RA_Want('nG01', 6)
    call RA_Want('nG26', 1)
    // a Slave is busy for as long as a building takes, so the first ones go up one after the other
    if RA_Num('nG01') >= 6 or m >= 1.0 then
        call RA_Supply('nG23')
    endif
    if RA_Num('nG01') >= 7 or m >= 1.0 then
        call RA_Want('nG25', 1)
    endif
    if RA_MN == 0 then
        call RA_Grow(p, 1)
    endif
    if RA_Tier == 1 and m >= RA_By(6.0, 3.0, 2.0) and f >= 14 then
        set hall = 'nG21'
    elseif RA_Tier == 2 and m >= RA_By(15.0, 8.0, 5.2) and f >= 30 then
        set hall = 'nG22'
    endif
    call RA_HallWork('nG01', 5 * n + 4, w, hall)
    call RA_Heroes(p, 'nG26', 'HG01')
    call RA_Want('nG02', 2)
    if RA_Num('nG02') >= 1 or m >= 2.0 then
        call RA_Want('nG24', 1)
    endif
    if s == 1 then
        call RA_Want('nG02', 3 + RA_L)
    else
        call RA_Want('nG05', 1 + RA_L)
        if RA_Tier == 1 then
            // the great ones come with the second hall
            call RA_Want('nG02', 2 + RA_L)
        endif
    endif
    if f >= 18 or m >= 3.0 then
        call RA_Want('nG27', 1)
    endif
    if RA_Tier >= 2 then
        if s == 2 then
            call RA_Want('nG29', 1)
            if f >= 45 then
                call RA_Want('nG28', 1)
            endif
        else
            call RA_Want('nG28', 1)
            if s == 0 then
                call RA_Want('nG04', 2)
            endif
        endif
        if s == 1 then
            // the whip that drives the slaves on
            call RA_Want('nG08', 1)
            call RA_Want('RG09', 1)
        elseif f >= 36 then
            // the Coral Gardeners need a market
            call RA_Want('nG32', 1)
        endif
        if RA_Tier >= 3 and f >= 50 then
            // no more than two of them
            call RA_Want('nG09', 2)
        endif
        if f >= 50 then
            // the queen's likeness: far more flooded land round the base
            call RA_Want('nG33', 1)
        endif
        if f >= 40 then
            call RA_Want('RG10', RA_Tier - 1)
        endif
        call RA_Want('RG12', RA_Tier - 1)
    endif
    // technologies
    if f >= 24 then
        if s != 1 then
            call RA_Want('RG01', RA_Tier)
        endif
        if s != 0 then
            call RA_Want('RG02', RA_Tier)
        endif
        if s == 1 then
            call RA_Want('RG04', RA_Tier)
        else
            call RA_Want('RG03', RA_Tier)
        endif
    endif
    if RA_Num('nG02') + RA_Num('nG04') >= 5 then
        call RA_Want('RG11', 1)
    endif
    if RA_Num('nG04') + RA_Num('nG05') + RA_Num('nG09') >= 3 then
        call RA_Want('RG07', 1)
    endif
    if RA_L >= 1 and RA_Num('nG04') >= 3 then
        call RA_Want('RG08', 1)
    endif
    if RA_Num('nG08') >= 1 then
        call RA_Want('RG09', 1)
    endif
    if RA_Num('nG09') >= 1 then
        call RA_Want('RG18', 1)
    endif
    if RA_Num('nG06') >= 1 then
        call RA_Want('RG05', RA_Tier - 1)
    endif
    if RA_Num('nG07') >= 1 then
        call RA_Want('RG06', RA_Tier - 1)
    endif
    if RA_Num('nG03') >= 1 then
        call RA_Want('RG14', RA_Tier - 1)
    endif
    if RA_Num('nG05') + RA_Num('nG10') >= 4 then
        call RA_Want('RG15', 1)
    endif
    if RA_Num('nG03') + RA_Num('nG10') >= 3 then
        call RA_Want('RG16', 1)
    endif
    if RA_Num('nG12') >= 1 then
        call RA_Want('RG17', 1)
    endif
    if RA_Num('nG11') >= 2 then
        call RA_Want('RG19', 1)
    endif
    if f >= 80 then
        call RA_Want('RG13', RA_Tier)
    endif
    // towers (each floods the land round it, too), more gold
    if m >= RA_By(12.0, 7.0, 5.0) then
        call RA_Want('nG30', 2)
        call RA_Want('nG31', 1)
    endif
    if RA_MN > 0 then
        call RA_Grow(p, mines)
    endif
    call RA_Recruit(p, RA_Target())
    if RA_Go > 500 and RA_L >= 1 then
        if f >= 22 then
            if s == 1 then
                call RA_Want('nG25', 2)
            else
                call RA_Want('nG24', 2)
            endif
        endif
        if RA_Tier >= 2 and f >= 60 then
            if s == 0 then
                call RA_Want('nG28', RA_L)
            elseif s == 1 then
                call RA_Want('nG25', RA_L + 1)
            else
                call RA_Want('nG29', RA_L + 1)
            endif
        endif
        if RA_Tier >= 3 and f >= 90 then
            call RA_Want('nG29', 1)
        endif
        if m >= RA_By(20.0, 12.0, 9.0) then
            call RA_Want('nG30', 2 + 2 * RA_L)
            call RA_Want('nG31', 1 + 2 * RA_L)
        endif
    endif
endfunction

// The Nerubians: Laborers cut wood and build, Tenders dig (three to a mine), food is a research of the Silk Works, and every
// fighter hatches out of an Egg Sac (RA_Sacs), so the army grows as fast as the gold comes in. Warriors and Webspinners open
// for all three armies: 0 the host of the kingdom (warriors, seers, scholars, worms), 1 the beasts of the Warren, 2 the
// winged ones of the Mausoleum
function RA_PlanNerub takes nothing returns nothing
    local integer p = RA_P
    local integer s = RA_St[p]
    local real m = RA_T / 60.0
    local integer mines = RA_Mines()
    local integer n = RA_MN
    local integer f = RA_FoodU
    local integer hall = 0
    local integer w
    local integer food = RA_Target()
    if n < 1 then
        set n = 1
    elseif n > mines then
        set n = mines
    endif
    // (a brood needs no barracks: in the first minutes it is held to about what the other races can field)
    if m < 9.0 then
        set food = IMinBJ(food, R2I(4.0 + 11.0 * m))
    endif
    set w = IMinBJ(5 + RA_L + R2I(m / 1.5), 7 + RA_L + 2 * n)
    if RA_Lu > 700 and RA_Go < 1500 then
        set w = IMaxBJ(4, IMinBJ(w, RA_Num('nN01')))
    elseif RA_L >= 1 and RA_Lu < 150 and RA_Go > 500 then
        set w = w + 3
    endif
    call RA_Want('nN20', 1)
    call RA_Want('nN02', 3)
    call RA_Want('nN01', 5)
    call RA_Want('nN24', 1)
    call RA_Want('nN26', 1)
    call RA_Supply('RQ05')
    if RA_Num('nN01') >= 5 or m >= 1.0 then
        call RA_Want('nN27', 1)
    endif
    if RA_MN == 0 then
        call RA_Grow(p, 1)
    endif
    if RA_Tier == 1 and m >= RA_By(6.0, 3.0, 2.0) and f >= 14 then
        set hall = 'nN21'
    elseif RA_Tier == 2 and m >= RA_By(15.0, 8.0, 5.2) and f >= 30 then
        set hall = 'nN22'
    endif
    // (a Tender more for the hall, two for an Insane player's other buildings)
    if m >= RA_By(1000.0, 4.0, 3.0) then
        call RA_Want('nN02', 3 * n + RA_L)
    else
        call RA_Want('nN02', 3 * n)
    endif
    call RA_HallWork('nN01', IMinBJ(w, 7), w, hall)
    call RA_Heroes(p, 'nN24', 'HN01')
    call RA_Sacs(p, food)
    call RA_Want('nN03', 2 + RA_L)
    call RA_Want('nN04', 2)
    if RA_Tier >= 2 then
        if s == 0 then
            call RA_Want('nN29', 1)
            call RA_Want('nN32', 1)
            if f >= 50 then
                call RA_Want('nN30', 1)
            endif
        elseif s == 1 then
            call RA_Want('nN30', 1)
            call RA_Want('nN32', 1)
            if f >= 60 then
                call RA_Want('nN29', 1)
            endif
        else
            call RA_Want('nN28', 1)
            if f >= 60 then
                call RA_Want('nN29', 1)
            endif
        endif
        call RA_Want('RQ16', 1)
        if f >= 40 then
            call RA_Want('RQ06', RA_Tier - 1)
        endif
        if f >= 50 then
            // one for the food, one for the shells and claws
            call RA_Want('nN26', 2)
        endif
    endif
    // technologies
    if f >= 24 then
        if s != 2 then
            call RA_Want('RQ01', RA_Tier)
            call RA_Want('RQ03', RA_Tier)
        endif
        call RA_Want('RQ02', RA_Tier)
        if s == 2 then
            call RA_Want('RQ04', RA_Tier)
        endif
    endif
    if RA_Num('nN03') >= 4 then
        call RA_Want('RQ08', 1)
    endif
    if RA_Num('nN04') >= 3 then
        call RA_Want('RQ09', 1)
        call RA_Want('RQ07', 1)
    endif
    if RA_Num('nN05') >= 2 then
        call RA_Want('RQ10', 1)
    endif
    if RA_Num('nN08') >= 1 then
        call RA_Want('RQ15', RA_Tier - 1)
    endif
    if RA_Num('nN07') >= 1 then
        call RA_Want('RQ14', RA_Tier - 1)
    endif
    if RA_Num('nN08') >= 3 then
        call RA_Want('RQ17', 1)
    endif
    if RA_Num('nN09') >= 2 then
        call RA_Want('RQ19', 1)
    endif
    if RA_Num('nN12') >= 1 then
        call RA_Want('RQ18', 1)
    endif
    if RA_Num('nN10') >= 2 then
        call RA_Want('RQ12', 1)
    endif
    if RA_Num('nN11') >= 1 then
        call RA_Want('RQ13', 1)
    endif
    if RA_L >= 1 and RA_Num('nN06') >= 3 then
        call RA_Want('RQ11', 1)
    endif
    if RA_MN > 0 then
        call RA_Grow(p, mines)
    endif
    call RA_Recruit(p, food)
    if RA_Go > 500 and RA_L >= 1 and RA_Tier >= 2 and f >= 70 then
        // money to spare: what the other armies hatch from, too
        call RA_Want('nN30', 1)
        call RA_Want('nN29', 1)
        call RA_Want('nN32', 1)
        if RA_Tier >= 3 then
            call RA_Want('nN28', 1)
        endif
    endif
endfunction

// The High Elves: an economy like the Highborne's, with two Engineers for the lumber and the towers. Swordsmen and Archers open
// for all three armies: 0 the Sunguard (swordsmen, archers, priests and adepts, then ballistae and golems), 1 the hunt
// (Farstriders, Lynx Riders and Spellblades), 2 the sky (Sunhawks and Mana Wyrms)
function RA_PlanElves takes nothing returns nothing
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
    // Artisans: five to a mine, the rest cut wood beside the Engineers
    set w = 5 * n + IMinBJ(4 + RA_L + R2I(m / 1.7), 5 + RA_L + 3 * n)
    if RA_Lu > 800 and RA_Go < 1500 then
        set w = IMaxBJ(5 * n + 2, IMinBJ(w, RA_Num('hE01')))
    elseif RA_L >= 1 and RA_Lu < 200 and RA_Go > 600 then
        set w = w + 3
    endif
    call RA_Want('hE20', 1)
    call RA_Want('hE01', 6)
    call RA_Want('hE24', 1)
    // an Artisan is busy for as long as a building takes, so the first ones go up one after the other
    if RA_Num('hE01') >= 6 or m >= 1.0 then
        call RA_Supply('hE23')
    endif
    if RA_Num('hE01') >= 7 or m >= 1.0 then
        call RA_Want('hE25', 1)
    endif
    if RA_MN == 0 then
        call RA_Grow(p, 1)
    endif
    if RA_Num('hE01') >= 8 then
        call RA_Want('hE02', 1)
    endif
    if RA_Tier == 1 and m >= RA_By(6.0, 3.0, 2.0) and f >= 14 then
        set hall = 'hE21'
    elseif RA_Tier == 2 and m >= RA_By(15.0, 8.0, 5.2) and f >= 30 then
        set hall = 'hE22'
    endif
    call RA_HallWork('hE01', 5 * n + 3, w, hall)
    call RA_Heroes(p, 'hE24', 'HZ01')
    call RA_Want('hE03', 2)
    call RA_Want('hE26', 1)
    call RA_Want('hE04', 2 + RA_L)
    if f >= 20 or m >= 3.0 then
        call RA_Want('hE27', 1)
    endif
    if f >= 26 then
        call RA_Want('hE02', 2)
    endif
    if RA_Tier >= 2 then
        if s == 0 then
            call RA_Want('hE29', 1)
            if f >= 45 then
                call RA_Want('hE28', 1)
            endif
        elseif s == 1 then
            call RA_Want('hE05', 2)
            call RA_Want('hE28', 1)
            if f >= 55 then
                call RA_Want('hE29', 1)
            endif
        else
            call RA_Want('hE30', 1)
            if f >= 55 then
                call RA_Want('hE29', 1)
            endif
        endif
    endif
    // technologies
    if f >= 24 then
        if s != 0 or RA_Num('hE04') >= 4 then
            call RA_Want('RZ02', RA_Tier)
        endif
        if s != 2 then
            call RA_Want('RZ01', RA_Tier)
        endif
        if s == 0 then
            call RA_Want('RZ03', RA_Tier)
        else
            call RA_Want('RZ04', RA_Tier)
        endif
        if RA_Tier >= 2 then
            call RA_Want('RZ10', RA_Tier - 1)
        endif
    endif
    if RA_Num('hE04') + RA_Num('hE05') >= 4 then
        call RA_Want('RZ07', 1)
        call RA_Want('RZ08', 1)
    endif
    if RA_Num('hE05') >= 2 then
        call RA_Want('RZ09', 1)
    endif
    if RA_Num('hE06') >= 2 then
        call RA_Want('RZ06', 1)
    endif
    if RA_L >= 1 and RA_Num('hE03') >= 5 then
        call RA_Want('RZ05', 1)
    endif
    if RA_Num('hE08') >= 1 then
        call RA_Want('RZ16', RA_Tier - 1)
    endif
    if RA_Num('hE10') >= 1 then
        call RA_Want('RZ17', RA_Tier - 1)
    endif
    if RA_Num('hE11') >= 1 then
        call RA_Want('RZ18', RA_Tier - 1)
    endif
    if RA_Num('hE07') >= 2 then
        call RA_Want('RZ12', 1)
    endif
    if RA_Num('hE07') + RA_Num('hE09') >= 3 then
        call RA_Want('RZ15', 1)
    endif
    if RA_Num('hE09') >= 1 then
        call RA_Want('RZ14', 1)
    endif
    if RA_Num('hE09') + RA_Num('hE36') >= 2 then
        call RA_Want('RZ13', 1)
    endif
    if RA_Num('hE13') >= 3 then
        call RA_Want('RZ20', 1)
    endif
    if RA_Num('hE14') >= 2 then
        call RA_Want('RZ19', 1)
    endif
    if f >= 80 then
        call RA_Want('RZ11', RA_Tier)
    endif
    // towers (the work of the Engineers), more gold
    if m >= RA_By(12.0, 7.0, 5.0) then
        call RA_Want('hE32', 2)
        call RA_Want('hE36', 1)
    endif
    if RA_MN > 0 then
        call RA_Grow(p, mines)
    endif
    call RA_Recruit(p, RA_Target())
    if RA_Go > 500 and RA_L >= 1 then
        if f >= 22 then
            call RA_Want('hE25', 2)
        endif
        if RA_Tier >= 2 and f >= 60 then
            if s == 0 then
                call RA_Want('hE29', RA_L)
                call RA_Want('hE28', RA_L)
            elseif s == 1 then
                call RA_Want('hE25', RA_L + 1)
                call RA_Want('hE28', RA_L)
            else
                call RA_Want('hE30', RA_L + 1)
            endif
        endif
        if RA_Tier >= 3 and f >= 90 then
            call RA_Want('hE28', 1)
        endif
        if m >= RA_By(20.0, 12.0, 9.0) then
            call RA_Want('hE32', 2 + RA_L)
            call RA_Want('hE33', 1 + RA_L)
            call RA_Want('hE36', 1 + RA_L)
            call RA_Want('hE34', 1)
        endif
    endif
endfunction

//---------------------------------------------------------------------------  turns
//---------------------------------------------------------------------------  the Void's beasts and the Well
// RA_Pick: among the enemies within r of u the most wounded one below 40% (hurt), or the greatest that is no hero, not above
// level 10 and open to spells; null if there is none
function RA_Prey takes player me, unit u, real r, boolean hurt returns nothing
    local unit v
    local real d
    local real best = 0.0
    set RA_Pick = null
    call GroupEnumUnitsInRange(RA_G2, GetUnitX(u), GetUnitY(u), r, null)
    loop
        set v = FirstOfGroup(RA_G2)
        exitwhen v == null
        call GroupRemoveUnit(RA_G2, v)
        if BZ_Foe(v, me) and IsUnitVisible(v, me) and not IsUnitType(v, UNIT_TYPE_HERO) and not IsUnitType(v, UNIT_TYPE_SUMMONED) then
            set d = 0.0
            if hurt then
                if GetWidgetLife(v) < 0.4 * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                    set d = 2.0 - GetWidgetLife(v) / GetUnitState(v, UNIT_STATE_MAX_LIFE)
                endif
            elseif GetUnitLevel(v) >= 4 and GetUnitLevel(v) <= 10 and not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) then
                set d = I2R(GetUnitLevel(v))
            endif
            if d > best then
                set best = d
                set RA_Pick = v
            endif
        endif
    endloop
endfunction

// a Void Lord: when a beast of stage II or III near it is about to die, its stage goes to the greatest that can still grow
function RA_PassOn takes unit c returns nothing
    local player me = GetOwningPlayer(c)
    local unit v
    local unit low = null
    local unit up = null
    local real ll = 0.35
    local real ul = 0.0
    local real r
    local integer i
    call GroupEnumUnitsInRange(RA_G2, GetUnitX(c), GetUnitY(c), 650.0, null)
    loop
        set v = FirstOfGroup(RA_G2)
        exitwhen v == null
        call GroupRemoveUnit(RA_G2, v)
        set i = VD_Beast(v)
        if i >= 0 and GetOwningPlayer(v) == me and GetWidgetLife(v) > 0.405 and VD_BeT[i] <= 0.0 and not IsUnitHidden(v) then
            set r = GetWidgetLife(v) / GetUnitState(v, UNIT_STATE_MAX_LIFE)
            if VD_BeS[i] > 1 and r < ll then
                set ll = r
                set low = v
            elseif VD_BeS[i] < 3 and r > 0.4 and r * I2R(VD_KF[VD_BeK[i]]) > ul then
                set ul = r * I2R(VD_KF[VD_BeK[i]])
                set up = v
            endif
        endif
    endloop
    if low != null and up != null and IsUnitInRange(low, up, 680.0) then
        call IssueTargetOrder(c, "deathpact", up)
    endif
    set me = null
    set low = null
    set up = null
endfunction

// a Void Sorceress: whoever is on top of her (or a hero) runs, the greatest enemy is thrown through a gate, one that is about
// to die becomes a black hole in the midst of its friends
function RA_Whispers takes integer p, unit u, real mana, integer lore returns nothing
    local player me = Player(p)
    local boolean fear = BlzGetUnitAbilityCooldownRemaining(u, 'AVpn') <= 0.0
    call RA_Look(me, u, 750.0)
    if RA_Near != null then
        set RA_Pick = null
        if lore >= 2 and mana >= 100.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AVex') <= 0.0 and VD_NearestGate(me, GetUnitX(u), GetUnitY(u)) != null then
            call RA_Prey(me, u, 650.0, false)
        endif
        if fear and RA_NearD < 300.0 and not IsUnitType(RA_Near, UNIT_TYPE_MECHANICAL) and not IsUnitType(RA_Near, UNIT_TYPE_MAGIC_IMMUNE) then
            call IssueTargetOrder(u, "howlofterror", RA_Near)
        elseif RA_Pick != null then
            call IssueTargetOrder(u, "banish", RA_Pick)
        elseif fear and RA_BigL >= 100.0 then
            call IssueTargetOrder(u, "howlofterror", RA_Big)
        elseif lore >= 1 and mana >= 75.0 and RA_Foes >= 3 and BlzGetUnitAbilityCooldownRemaining(u, 'AVcl') <= 0.0 then
            call RA_Prey(me, u, 700.0, true)
            if RA_Pick != null then
                call IssueTargetOrder(u, "unstableconcoction", RA_Pick)
            endif
        endif
    endif
    set me = null
endfunction

//---------------------------------------------------------------------------  the heroes of the Void and of the Highborne
// (what only wants the nearest enemy is cast by RA_HeroTick; these want more: enough enemies, the dead around them, a friend about to
// fall, water in the Well)
// u has learnt it, it is ready and he has the mana for it
function RA_HasSpell takes unit u, integer abil, real mana returns boolean
    return GetUnitAbilityLevel(u, abil) > 0 and GetUnitState(u, UNIT_STATE_MANA) >= mana and BlzGetUnitAbilityCooldownRemaining(u, abil) <= 0.0
endfunction

// how much of his mana a smaller spell must leave for abil: it is ready, its moment is near (now), and he has half of what it costs
function RA_Keep takes unit u, integer abil, real mana, boolean now returns real
    if now and GetUnitAbilityLevel(u, abil) > 0 and BlzGetUnitAbilityCooldownRemaining(u, abil) <= 0.0 and GetUnitState(u, UNIT_STATE_MANA) >= 0.5 * mana and GetUnitState(u, UNIT_STATE_MAX_MANA) >= mana + 100.0 then
        return mana
    endif
    return 0.0
endfunction

function RA_VoidHero takes integer p, unit u, integer id returns nothing
    local player me = Player(p)
    local real life = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local integer i = 0
    local integer n = 0
    local real d
    local unit v
    call RA_Look(me, u, 800.0)
    if RA_Near == null then
        set me = null
        return
    endif
    if id == 'HV01' then
        // the dead around him
        loop
            exitwhen i >= 60
            if VD_GrT[i] > 0.0 and VD_Now - VD_GrT[i] < 25.0 and CM_Dist(VD_GrX[i], VD_GrY[i], x, y) < 900.0 then
                set n = n + 1
            endif
            set i = i + 1
        endloop
        if RA_Foes >= 5 and RA_NearD < 500.0 and RA_HasSpell(u, 'AVn4', 150.0) then
            call IssueImmediateOrder(u, "avatar")
        elseif RA_BigL >= 100.0 and RA_HasSpell(u, 'AVn3', 100.0) and IsUnitInRange(u, RA_Big, 500.0 + 100.0 * I2R(GetUnitAbilityLevel(u, 'AVn3'))) and ((life < 0.35 and RA_Foes >= 3) or (life > 0.5 and life > 0.1 + GetWidgetLife(RA_Big) / GetUnitState(RA_Big, UNIT_STATE_MAX_LIFE))) then
            // alone with a hero: to get out of a crowd, or because he is the stronger of the two
            call IssueTargetOrder(u, "banish", RA_Big)
        elseif n >= 4 and RA_Foes >= 2 and RA_HasSpell(u, 'AVn2', 90.0) then
            call IssueImmediateOrder(u, "howlofterror")
        elseif RA_Big != null and RA_HasSpell(u, 'AVn1', 75.0 + RMaxBJ(RA_Keep(u, 'AVn2', 90.0, n >= 4), RA_Keep(u, 'AVn4', 150.0, RA_Foes >= 5))) and IsUnitInRange(u, RA_Big, 700.0) then
            call IssueTargetOrder(u, "soulburn", RA_Big)
        endif
    elseif id == 'HV02' then
        loop
            exitwhen i >= VD_RfN
            if VD_RfC[i] == u and VD_Alive(VD_RfU[i]) and IsUnitInRange(u, VD_RfU[i], 900.0) then
                set n = n + 1
            endif
            set i = i + 1
        endloop
        if n >= 2 and RA_Foes >= 4 and RA_HasSpell(u, 'AVa4', 150.0) then
            call IssueImmediateOrder(u, "stampede")
        elseif n <= GetUnitAbilityLevel(u, 'AVa2') and RA_HasSpell(u, 'AVa2', 80.0) then
            // between him and them: near enough to shelter him, and its wraiths are where the fight is
            set d = RMinBJ(0.5 * RA_NearD, 400.0) / RMaxBJ(1.0, RA_NearD)
            call IssuePointOrder(u, "carrionswarm", x + (GetUnitX(RA_Near) - x) * d, y + (GetUnitY(RA_Near) - y) * d)
        elseif RA_Big != null and RA_HasSpell(u, 'AVa1', 85.0 + RA_Keep(u, 'AVa4', 150.0, n > 0 and RA_Foes >= 4)) and IsUnitInRange(u, RA_Big, 800.0) then
            call IssueTargetOrder(u, "chainlightning", RA_Big)
        endif
    elseif id == 'HV03' then
        if RA_HasSpell(u, 'AVh4', 200.0) and ((RA_Foes >= 4 and RA_NearD < 400.0) or life < 0.35) then
            call IssueImmediateOrder(u, "doom")
        endif
    elseif RA_Foes >= 4 and RA_HasSpell(u, 'AVd4', 200.0) then
        call IssuePointOrder(u, "earthquake", GetUnitX(RA_Near), GetUnitY(RA_Near))
    elseif RA_HasSpell(u, 'AVd2', 75.0 + RA_Keep(u, 'AVd4', 200.0, RA_Foes >= 4)) then
        // the greatest he can swallow whole; hurt himself he bites whoever is near
        set RA_Pick = null
        set d = 100.0 + 200.0 * I2R(GetUnitAbilityLevel(u, 'AVd2'))
        call GroupEnumUnitsInRange(RA_G2, x, y, 500.0, null)
        loop
            set v = FirstOfGroup(RA_G2)
            exitwhen v == null
            call GroupRemoveUnit(RA_G2, v)
            if BZ_Foe(v, me) and IsUnitVisible(v, me) and GetWidgetLife(v) <= d and GetUnitLevel(v) > n and GetUnitLevel(v) <= 10 and not IsUnitType(v, UNIT_TYPE_HERO) then
                set n = GetUnitLevel(v)
                set RA_Pick = v
            endif
        endloop
        if RA_Pick == null and life < 0.6 and RA_NearD < 450.0 then
            set RA_Pick = RA_Near
        endif
        if RA_Pick != null then
            call IssueTargetOrder(u, "devour", RA_Pick)
        endif
    endif
    set me = null
endfunction

function RA_HighHero takes integer p, unit u, integer id returns nothing
    local player me = Player(p)
    local real life = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local integer i = 0
    local integer n = 0
    local real d
    local unit v
    call RA_Look(me, u, 900.0)
    if RA_Near == null then
        set me = null
        return
    endif
    if id == 'HH01' then
        if RA_Foes >= 4 and RA_NearD < 600.0 and RA_HasSpell(u, 'ABj4', 125.0) then
            // when he or three around him are about to fall
            call GroupEnumUnitsInRange(RA_G2, x, y, 700.0, null)
            loop
                set v = FirstOfGroup(RA_G2)
                exitwhen v == null
                call GroupRemoveUnit(RA_G2, v)
                if BZ_Friend(v, me) and GetWidgetLife(v) < 0.4 * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                    set n = n + 1
                endif
            endloop
        endif
        if n >= 3 or (n > 0 and life < 0.35) then
            call IssueImmediateOrder(u, "roar")
        elseif life > 0.55 and RA_Hurt != null and not IsUnitType(RA_Hurt, UNIT_TYPE_FLYING) and RA_HasSpell(u, 'ABj2', 60.0) and IsUnitInRange(u, RA_Hurt, 500.0 + 200.0 * I2R(GetUnitAbilityLevel(u, 'ABj2'))) and GetWidgetLife(RA_Hurt) < 0.35 * GetUnitState(RA_Hurt, UNIT_STATE_MAX_LIFE) and (IsUnitType(RA_Hurt, UNIT_TYPE_HERO) or GetUnitFoodUsed(RA_Hurt) >= 3) and BZ_Foes(me, GetUnitX(RA_Hurt), GetUnitY(RA_Hurt), 400.0) > 0 then
            call IssueTargetOrder(u, "innerfire", RA_Hurt)
        elseif RA_Big != null and RA_HasSpell(u, 'ABj1', 75.0 + RA_Keep(u, 'ABj4', 125.0, RA_Foes >= 4)) and IsUnitInRange(u, RA_Big, 700.0) then
            call IssueTargetOrder(u, "thunderbolt", RA_Big)
        endif
    elseif id == 'HH02' then
        if RA_Foes >= 4 and RA_NearD < 600.0 and RA_HasSpell(u, 'ABv4', 150.0) then
            call IssueImmediateOrder(u, "starfall")
        elseif RA_Big != null and RA_HasSpell(u, 'ABv1', 75.0 + RA_Keep(u, 'ABv4', 150.0, RA_Foes >= 4)) then
            call IssueTargetOrder(u, "shadowstrike", RA_Big)
        endif
    elseif id == 'HH03' then
        if RA_Foes >= 4 and RA_NearD < 800.0 and RA_HasSpell(u, 'ABd4', 175.0) then
            call IssuePointOrder(u, "monsoon", GetUnitX(RA_Near), GetUnitY(RA_Near))
        elseif RA_Foes >= 2 and RA_HasSpell(u, 'ABd2', 100.0 + RA_Keep(u, 'ABd4', 175.0, RA_Foes >= 4)) then
            // a spring behind him, where the casters stand
            loop
                exitwhen i >= HB_SpN
                if HB_SpC[i] == u and VD_Alive(HB_SpU[i]) and IsUnitInRange(u, HB_SpU[i], 700.0) then
                    set n = 1
                endif
                set i = i + 1
            endloop
            if n == 0 then
                set d = 150.0 / RMaxBJ(1.0, RA_NearD)
                call IssuePointOrder(u, "healingward", x - (GetUnitX(RA_Near) - x) * d, y - (GetUnitY(RA_Near) - y) * d)
            endif
        endif
    else
        set d = CM_Dist(x, y, RA_HX[p], RA_HY[p])
        if life < 0.3 and RA_NearD < 500.0 and d > 1500.0 and RA_HasSpell(u, 'ABi3', 60.0) then
            // homeward, out of the fight
            set d = (700.0 + 100.0 * I2R(GetUnitAbilityLevel(u, 'ABi3'))) / d
            call IssuePointOrder(u, "blink", x + (RA_HX[p] - x) * d, y + (RA_HY[p] - y) * d)
        elseif RA_Foes >= 5 and HB_W[p] >= 300.0 and HB_GiU[p] == null and RA_NearD < 850.0 and RA_HasSpell(u, 'ABi4', 150.0) and BZ_Foes(me, GetUnitX(RA_Near), GetUnitY(RA_Near), 450.0) >= 4 then
            // (not while a giant hangs in chains that need the water)
            call IssuePointOrder(u, "flamestrike", GetUnitX(RA_Near), GetUnitY(RA_Near))
        elseif RA_Big != null and RA_HasSpell(u, 'ABi1', 80.0 + RA_Keep(u, 'ABi4', 150.0, RA_Foes >= 5 and HB_W[p] >= 200.0)) and IsUnitInRange(u, RA_Big, 800.0) then
            call IssueTargetOrder(u, "manaburn", RA_Big)
        endif
    endif
    set me = null
endfunction

function RA_HeroWork takes integer p returns nothing
    local integer i = p * 4
    local unit u
    if RA_L == 0 and GetRandomInt(0, 4) > 0 then
        return
    endif
    loop
        exitwhen i >= p * 4 + 4
        set u = RA_Hr[i]
        if u != null and RA_Alive(u) and not IsUnitHidden(u) and CM_Free(u) then
            if RA_Race[p] == 1 then
                call RA_VoidHero(p, u, GetUnitTypeId(u))
            else
                call RA_HighHero(p, u, GetUnitTypeId(u))
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

// The Void: beasts that are nearly dead become one, and so do healthy ones once the player has all the food it goes for and gold
// to spare (never the Voidlings, they bring the wood); the Great Rift lets the Void walk in a full-grown one where it fights
function RA_VoidMagic takes integer p returns nothing
    local player me = Player(p)
    local boolean rich = RA_L >= 1 and RA_FoodU >= 60 and RA_Go >= 500 and RA_FoodU >= RA_Target() - 8 and RA_T >= RA_WelT[p]
    local integer lore = GetPlayerTechCount(me, 'RV08', true)
    local unit u
    local unit rift = null
    local unit god = null
    local real gw = 0.0
    local real w
    local integer id
    local integer i
    local integer k = 0
    local integer n = 0
    local integer looks = 0
    local unit one = null
    local unit other = null
    local real pair = 0.0
    call RA_Front(p)
    loop
        exitwhen k >= 40
        set RA_Mate[k] = null
        set k = k + 1
    endloop
    call GroupEnumUnitsOfPlayer(RA_G, me, null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null
        call GroupRemoveUnit(RA_G, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) then
            set id = GetUnitTypeId(u)
            set i = VD_Beast(u)
            if id == 'uV22' then
                if BlzGetUnitAbilityCooldownRemaining(u, 'AVmf') <= 0.0 then
                    set rift = u
                endif
            elseif i >= 0 then
                set w = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
                if VD_BeT[i] > 0.0 then
                    // the Manifestation goes where the enemies are
                    if RA_FU != null and GetUnitCurrentOrder(u) == 0 then
                        call IssuePointOrder(u, "attack", GetUnitX(RA_FU), GetUnitY(RA_FU))
                    endif
                elseif VD_BeS[i] == 3 then
                    set w = I2R(VD_KF[VD_BeK[i]]) + 2.0 * (1.0 - w)
                    if w > gw and RA_FN > 0 and IsUnitInRangeXY(u, RA_FX, RA_FY, 1200.0) then
                        set gw = w
                        set god = u
                    endif
                elseif id != 'uV02' and n < 2 and (w < 0.45 or (rich and RA_FN < 3 and w > 0.8)) and CM_Free(u) then
                    // (the wounded among themselves, the healthy among themselves)
                    set k = VD_BeK[i] * 2 + VD_BeS[i] - 1
                    if w > 0.5 then
                        set k = k + 20
                    endif
                    if RA_Mate[k] != null and IsUnitInRange(u, RA_Mate[k], 550.0) then
                        if w < 0.5 then
                            call IssueImmediateOrder(u, "battleroar")
                            call IssueImmediateOrder(RA_Mate[k], "battleroar")
                            set n = n + 1
                            if RA_Debug then
                                call RA_Log(p, "merges two wounded " + GetUnitName(u))
                            endif
                        elseif I2R(VD_KF[VD_BeK[i]]) + 0.1 * I2R(VD_BeS[i]) > pair then
                            // of the healthy ones only the biggest pair of all: that frees the most food
                            set pair = I2R(VD_KF[VD_BeK[i]]) + 0.1 * I2R(VD_BeS[i])
                            set one = u
                            set other = RA_Mate[k]
                        endif
                        set RA_Mate[k] = null
                    else
                        set RA_Mate[k] = u
                    endif
                endif
            elseif (id == 'uV06' or id == 'uV07') and looks < 8 and RA_T >= LoadReal(RA_HT, GetHandleId(u), 19) and CM_Free(u) then
                set w = GetUnitState(u, UNIT_STATE_MANA)
                if w >= 60.0 then
                    set looks = looks + 1
                    call SaveReal(RA_HT, GetHandleId(u), 19, RA_T + 3.0)
                    if id == 'uV07' then
                        call RA_Whispers(p, u, w, lore)
                    elseif w >= 75.0 and BlzGetUnitAbilityCooldownRemaining(u, 'AVtf') <= 0.0 then
                        call RA_PassOn(u)
                    endif
                endif
            endif
        endif
    endloop
    if one != null then
        call IssueImmediateOrder(one, "battleroar")
        call IssueImmediateOrder(other, "battleroar")
        set RA_WelT[p] = RA_T + 4.0
        if RA_Debug then
            call RA_Log(p, "merges two " + GetUnitName(one))
        endif
    endif
    if rift != null and god != null and RA_FN >= 5 and RA_T >= RA_ManT[p] then
        // (an order that is refused is not repeated every second)
        set RA_ManT[p] = RA_T + 10.0
        if IssueTargetOrder(rift, "metamorphosis", god) then
            if RA_Debug then
                call RA_Log(p, "lets the Void walk in a " + GetUnitName(god) + " against " + I2S(RA_FN) + " enemies")
            endif
        elseif RA_Debug then
            call RA_Log(p, "the Great Rift refused to let the Void walk in a " + GetUnitName(god))
        endif
    endif
    set me = null
    set u = null
    set rift = null
    set god = null
    set one = null
    set other = null
endfunction

// a Sorceress of the Highborne: a rune of return on whom the enemy wears down, a rune of weight under a crowd, an echo of the
// greatest friend beside her
function RA_Runes takes integer p, unit u, real mana, integer lore returns nothing
    local player me = Player(p)
    local integer i = 0
    local unit v
    call RA_Look(me, u, 750.0)
    if RA_Near == null then
        set me = null
        return
    endif
    if lore >= 2 and mana >= 100.0 and RA_Hurt != null and BlzGetUnitAbilityCooldownRemaining(u, 'ABrr') <= 0.0 then
        if GetWidgetLife(RA_Hurt) > 0.27 * GetUnitState(RA_Hurt, UNIT_STATE_MAX_LIFE) and LoadInteger(HB_HT, GetHandleId(RA_Hurt), 16) == 0 and not IsUnitType(RA_Hurt, UNIT_TYPE_PEON) and not IsUnitType(RA_Hurt, UNIT_TYPE_SUMMONED) then
            call IssueTargetOrder(u, "invisibility", RA_Hurt)
            set me = null
            return
        endif
    endif
    if RA_Foes >= 3 and not IsUnitType(RA_Near, UNIT_TYPE_FLYING) and BlzGetUnitAbilityCooldownRemaining(u, 'ABrw') <= 0.0 then
        // (not where one lies already)
        loop
            exitwhen i >= HB_ZoN
            exitwhen HB_ZoP[i] == p and IsUnitInRangeXY(RA_Near, HB_ZoX[i], HB_ZoY[i], 250.0)
            set i = i + 1
        endloop
        if i >= HB_ZoN then
            call IssuePointOrder(u, "flamestrike", GetUnitX(RA_Near), GetUnitY(RA_Near))
            set me = null
            return
        endif
    endif
    if lore >= 1 and mana >= 75.0 and RA_Foes >= 2 and BlzGetUnitAbilityCooldownRemaining(u, 'ABre') <= 0.0 then
        set RA_Pick = null
        set i = 0
        call GroupEnumUnitsInRange(RA_G2, GetUnitX(u), GetUnitY(u), 600.0, null)
        loop
            set v = FirstOfGroup(RA_G2)
            exitwhen v == null
            call GroupRemoveUnit(RA_G2, v)
            if GetOwningPlayer(v) == me and GetWidgetLife(v) > 0.405 and GetUnitFoodUsed(v) > i and not IsUnitType(v, UNIT_TYPE_HERO) and not IsUnitType(v, UNIT_TYPE_PEON) and not IsUnitIllusion(v) then
                set i = GetUnitFoodUsed(v)
                set RA_Pick = v
            endif
        endloop
        if RA_Pick != null and i >= 3 then
            call IssueTargetOrder(u, "innerfire", RA_Pick)
        endif
    endif
    set me = null
endfunction

// the treasures of the halls, one at a time and only where many enemies stand: Sharas'dal when enough casters are there for
// the chains, the image of the Queen in front of the army, the Heart
function RA_Treasures takes integer p, integer hands returns nothing
    local player me = Player(p)
    local unit hall = null
    local integer i = 0
    local integer tier
    local real x
    local real y
    local real d
    // what a dome of the player's, and a giant in its chains, still need
    local real spare = 0.0
    if HB_GiU[p] != null then
        set spare = 300.0
    endif
    loop
        exitwhen i >= HB_DoN
        if HB_DoP[i] == p then
            set spare = spare + 100.0
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= HB_HaN[p]
        if hall == null or HB_Hall(GetUnitTypeId(HB_Ha[p * 8 + i])) > HB_Hall(GetUnitTypeId(hall)) then
            set hall = HB_Ha[p * 8 + i]
        endif
        set i = i + 1
    endloop
    if hall != null then
        set tier = HB_Hall(GetUnitTypeId(hall))
        if RA_L >= 1 and tier >= 3 and hands >= 5 and HB_GiU[p] == null and HB_WRest[p * 4 + 2] <= HB_Now and HB_W[p] >= 550.0 + spare then
            set RA_WelT[p] = RA_T + 8.0
            if IssuePointOrder(hall, "earthquake", RA_FX, RA_FY) then
                if RA_Debug then
                    call RA_Log(p, "calls the sea giant, " + I2S(hands) + " casters near")
                endif
            elseif RA_Debug then
                call RA_Log(p, "the order to call the sea giant was refused")
            endif
        elseif RA_L >= 1 and tier >= 2 and RA_FN >= 6 and HB_WRest[p * 4 + 1] <= HB_Now and HB_W[p] >= 350.0 + spare then
            // between the two armies: there the enemies face her
            set x = GetUnitX(RA_FU)
            set y = GetUnitY(RA_FU)
            set d = CM_Dist(x, y, RA_FX, RA_FY)
            if d > 300.0 then
                set x = x + (RA_FX - x) * 300.0 / d
                set y = y + (RA_FY - y) * 300.0 / d
            endif
            if IsVisibleToPlayer(x, y, me) then
                set RA_WelT[p] = RA_T + 8.0
                if IssuePointOrder(hall, "blizzard", x, y) then
                    if RA_Debug then
                        call RA_Log(p, "shows the Queen to " + I2S(RA_FN) + " enemies")
                    endif
                elseif RA_Debug then
                    call RA_Log(p, "the order to show the Queen was refused")
                endif
            endif
        elseif HB_WRest[p * 4] <= HB_Now and HB_W[p] >= 230.0 + spare then
            set RA_WelT[p] = RA_T + 8.0
            if IssueImmediateOrder(hall, "thunderclap") then
                if RA_Debug then
                    call RA_Log(p, "lights the Heart against " + I2S(RA_FN) + " enemies")
                endif
            elseif RA_Debug then
                call RA_Log(p, "the order to light the Heart was refused")
            endif
        endif
    endif
    set me = null
    set hall = null
endfunction

// The Highborne: three Arcanists raise the dome where the army fights, the Sorceresses write their runes, the halls spend the Well
function RA_HighMagic takes integer p returns nothing
    local player me = Player(p)
    local integer arc = GetPlayerTechCount(me, 'RB05', true)
    local integer rune = GetPlayerTechCount(me, 'RB06', true)
    local unit u
    local unit first = null
    local integer id
    local integer i
    local integer looks = 0
    local integer hands = 0
    local integer n = 0
    local real mana
    call RA_Front(p)
    call GroupEnumUnitsOfPlayer(RA_G, me, null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null
        call GroupRemoveUnit(RA_G, u)
        set id = GetUnitTypeId(u)
        if (id == 'hB05' or id == 'hB06' or id == 'hB16') and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) then
            if id == 'hB16' then
                // the army's commander does not know the giant
                if RA_FU != null and GetUnitCurrentOrder(u) == 0 then
                    call IssuePointOrder(u, "attack", GetUnitX(RA_FU), GetUnitY(RA_FU))
                endif
            elseif id == 'hB05' and GetUnitCurrentOrder(u) == HB_OrdDome then
                // the dome comes down when nobody is there to strike at it
                if BZ_Foes(me, GetUnitX(u), GetUnitY(u), 1300.0) == 0 then
                    call IssueImmediateOrder(u, "stop")
                endif
            elseif CM_Free(u) then
                if RA_FN > 0 and IsUnitInRangeXY(u, RA_FX, RA_FY, 800.0) then
                    set hands = hands + 1
                endif
                set mana = GetUnitState(u, UNIT_STATE_MANA)
                if id == 'hB05' then
                    if arc >= 2 and RA_FN >= 5 and n < 4 and mana >= 40.0 and IsUnitInRangeXY(u, RA_FX, RA_FY, 1000.0) then
                        if first == null then
                            set first = u
                            set RA_Mate[0] = u
                            set n = 1
                        elseif IsUnitInRange(u, first, 420.0) then
                            set RA_Mate[n] = u
                            set n = n + 1
                        endif
                    endif
                elseif looks < 8 and mana >= 50.0 and RA_T >= LoadReal(RA_HT, GetHandleId(u), 19) then
                    set looks = looks + 1
                    call SaveReal(RA_HT, GetHandleId(u), 19, RA_T + 3.0)
                    call RA_Runes(p, u, mana, rune)
                endif
            endif
        endif
    endloop
    if n >= 3 and HB_W[p] >= 120.0 then
        // no second dome beside one that stands
        set i = 0
        loop
            exitwhen i >= HB_DoN
            if HB_DoP[i] == p and IsUnitInRangeXY(first, HB_DoX[i], HB_DoY[i], 900.0) then
                set n = 0
            endif
            set i = i + 1
        endloop
        if n >= 3 and RA_Debug then
            call RA_Log(p, I2S(n) + " Arcanists raise a dome")
        endif
        // (they cannot hold a chain as well)
        set hands = hands - n
        loop
            exitwhen n <= 0
            set n = n - 1
            call IssueImmediateOrder(RA_Mate[n], "tranquility")
        endloop
    endif
    if RA_FN >= 5 and RA_T >= RA_WelT[p] and HB_HaN[p] > 0 then
        call RA_Treasures(p, hands)
    endif
    set me = null
    set u = null
    set first = null
endfunction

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
        elseif RA_Race[p] == 2 then
            set RA_Hr[p * 4 + RA_HK[i] - RA_K('HH01')] = RA_HU[i]
        elseif RA_Race[p] == 4 then
            set RA_Hr[p * 4 + RA_HK[i] - RA_K('HN01')] = RA_HU[i]
        elseif RA_Race[p] == 5 then
            set RA_Hr[p * 4 + RA_HK[i] - RA_K('HZ01')] = RA_HU[i]
        else
            set RA_Hr[p * 4 + RA_HK[i] - RA_K('HG01')] = RA_HU[i]
        endif
        set i = i + 1
    endloop
    call RA_PendCheck(p)
    call RA_FindMines(p)
    set RA_Step = 3
    if RA_Race[p] == 1 then
        call RA_PlanVoid()
    elseif RA_Race[p] == 2 then
        call RA_PlanHigh()
    elseif RA_Race[p] == 4 then
        call RA_PlanNerub()
    elseif RA_Race[p] == 5 then
        call RA_PlanElves()
    else
        call RA_PlanNaga()
    endif
    set RA_Step = 4
    call RA_Workers(p)
    set RA_Step = 5
    if RA_Race[p] == 1 then
        call RA_WoodStep(p)
    else
        call RA_Sites(p)
        if RA_Race[p] == 4 then
            call RA_Tenders(p)
            call RA_Bury(p)
        endif
    endif
    set RA_Step = 6
    call RA_Mend(p)
    set RA_Step = 7
endfunction

function RA_Fight takes nothing returns nothing
    set RA_Beat[RA_P] = ModuloInteger(RA_Beat[RA_P] + 1, 6)
    set RA_Step = 8
    if RA_Race[RA_P] == 3 then
        call RA_NagaMagic(RA_P)
    elseif RA_Race[RA_P] == 4 then
        call RA_NerubMagic(RA_P)
    elseif RA_Race[RA_P] == 5 then
        call RA_ElfMagic(RA_P)
    else
        call RA_HeroWork(RA_P)
        if RA_Race[RA_P] == 1 then
            call RA_VoidMagic(RA_P)
            if RA_L >= 1 and ModuloInteger(RA_Beat[RA_P], 3) == 0 then
                call RA_Rifts(RA_P)
            endif
        else
            call RA_HighMagic(RA_P)
        endif
        if ModuloInteger(RA_Beat[RA_P], 2) == 1 then
            call RA_Spells(RA_P)
        endif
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
        if GetUnitTypeId(m) == 'ngol' or RA_OnMine(GetUnitTypeId(m)) then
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
        elseif kin == 3 then
            call RA_Log(p, "is the Naga, level " + I2S(RA_Lv[p]) + ", style " + I2S(RA_St[p]))
        elseif kin == 4 then
            call RA_Log(p, "is the Nerubians, level " + I2S(RA_Lv[p]) + ", style " + I2S(RA_St[p]))
        elseif kin == 5 then
            call RA_Log(p, "is the High Elves, level " + I2S(RA_Lv[p]) + ", style " + I2S(RA_St[p]))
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

// Blizzard's MeleeStartingAI, plus the new races
function RA_StartAI takes nothing returns nothing
    local integer index = 0
    local player indexPlayer
    local race indexRace
    loop
        exitwhen index >= bj_MAX_PLAYERS
        set indexPlayer = Player(index)
        if GetPlayerSlotState(indexPlayer) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(indexPlayer) == MAP_CONTROL_COMPUTER then
            set indexRace = GetPlayerRace(indexPlayer)
            if index < 12 and (VD_Is[index] or HB_Is[index] or NG_Is[index] or NB_Is[index] or HE_Is[index]) then
                call RA_Init()
                if VD_Is[index] then
                    call RA_Begin(index, 1)
                    call StartMeleeAI(indexPlayer, "void.ai")
                elseif NG_Is[index] then
                    call RA_Begin(index, 3)
                    call StartMeleeAI(indexPlayer, "naga.ai")
                elseif NB_Is[index] then
                    call RA_Begin(index, 4)
                    call StartMeleeAI(indexPlayer, "nerubian.ai")
                elseif HE_Is[index] then
                    call RA_Begin(index, 5)
                    call StartMeleeAI(indexPlayer, "highelf.ai")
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
