//---------------------------------------------------------------------------
//  AW: team commander. The AIWar AI scripts (Scripts\*.ai inside the map) own every
//  unit of a computer player; this code never orders their units. It only decides
//  team plans and sends them to each AI through CommandAI:
//    7001 take control  7002 gather at (x,y)  7003 attack (x,y)  7004 retreat home
//    7005 free (creep on your own)  7006 legendary hero type  7007 fall back to (x,y)
//    7008 play alone (commander off)  7009 commander back on
//  Groups: the AIs of a team are split into up to 3 groups by where their bases are.
//  Group index g = team * 3 + k.  Group states: 0 idle/creeping, 1 gathering,
//  2 attacking, 3 retreating, 4 ready and holding, 5 helping an ally.
//---------------------------------------------------------------------------
function AW_Log takes string s returns nothing
    local integer i
    if awLogN < 150 then
        set i = awLogN
        set awLogN = awLogN + 1
    else
        set i = awLogHead
        set awLogHead = ModuloInteger(awLogHead + 1, 150)
    endif
    set awLog[i] = I2S(R2I(cmT)) + "s " + s
endfunction

function AW_Flush takes nothing returns nothing
    local integer i = 0
    call PreloadGenClear()
    call PreloadGenStart()
    loop
        exitwhen i >= awLogN
        call Preload(awLog[ModuloInteger(awLogHead + i, 150)])
        set i = i + 1
    endloop
    call PreloadGenEnd("CustomMapData\\awlog.txt")
endfunction

function AW_Pack takes real x, real y returns integer
    local integer xi = R2I((x + 32768.0) / 8.0)
    local integer yi = R2I((y + 32768.0) / 8.0)
    return xi * 8192 + yi
endfunction

function AW_Send takes integer p, integer c, integer d returns nothing
    if awSentC[p] == c and awSentD[p] == d and cmT - awSentT[p] < 8.0 then
        return
    endif
    set awSentC[p] = c
    set awSentD[p] = d
    set awSentT[p] = cmT
    call CommandAI(Player(p), c, d)
endfunction

// a unit the commander may re-order (not casting, building, picking up items, ...)
function AW_UnitFree takes unit u returns boolean
    local integer o = GetUnitCurrentOrder(u)
    return o == 0 or o == cmoAtk or o == cmoMove or o == cmoSmart or o == cmoStop or o == cmoHold
endfunction

// Fighting phase: the commander moves the AI armies itself, unit by unit (the engine's
// attack captain could not be trusted to get them there). mode 2 = attack-move to (x, y),
// 3 = move home, 4 = move to (x, y). forceAll = new destination, re-order everyone free;
// otherwise only idle units (fresh reinforcements, units done fighting) are sent.
function AW_OrderGroup takes integer g, integer mode, real x, real y, boolean forceAll returns nothing
    local group gr = CreateGroup()
    local unit u
    local integer p = 0
    local real dx
    local real dy
    loop
        exitwhen p > 11
        if awGrp[p] == g and IsAIPlayer(p) and awNoCreep[p] and not awSolo then
            set dx = x
            set dy = y
            if mode == 3 then
                set dx = spawnX[p]
                set dy = spawnY[p]
            endif
            call GroupEnumUnitsOfPlayer(gr, Player(p), null)
            loop
                set u = FirstOfGroup(gr)
                exitwhen u == null
                call GroupRemoveUnit(gr, u)
                if CM_IsCombat(u) then
                    call RemoveGuardPosition(u)
                    if CM_Dist(GetUnitX(u), GetUnitY(u), dx, dy) > 450.0 and ((forceAll and AW_UnitFree(u)) or GetUnitCurrentOrder(u) == 0) then
                        if mode == 2 then
                            call IssuePointOrder(u, "attack", dx, dy)
                        else
                            call IssuePointOrder(u, "move", dx, dy)
                        endif
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(gr)
    set gr = null
    set u = null
endfunction

function AW_GroupSend takes integer g, integer c, real x, real y returns nothing
    local integer p = 0
    local integer d = AW_Pack(x, y)
    local integer mode = 0
    local boolean forceAll
    loop
        exitwhen p > 11
        if awGrp[p] == g and IsAIPlayer(p) then
            call AW_Send(p, c, d)
        endif
        set p = p + 1
    endloop
    if c == 7002 or c == 7003 then
        set mode = 2
    elseif c == 7004 then
        set mode = 3
    elseif c == 7007 then
        set mode = 4
    endif
    set forceAll = c != awGCmd[g] or RAbsBJ(x - awGCmdX[g]) > 1.0 or RAbsBJ(y - awGCmdY[g]) > 1.0
    set awGCmd[g] = c
    set awGCmdX[g] = x
    set awGCmdY[g] = y
    if mode > 0 then
        call AW_OrderGroup(g, mode, x, y, forceAll)
    endif
endfunction

// every tick: send idle units (reinforcements) after their group
function AW_Refresh takes integer g returns nothing
    local integer c = awGCmd[g]
    if awGSt[g] == 0 then
        return
    endif
    if c == 7002 or c == 7003 then
        call AW_OrderGroup(g, 2, awGCmdX[g], awGCmdY[g], false)
    elseif c == 7004 then
        call AW_OrderGroup(g, 3, 0.0, 0.0, false)
    elseif c == 7007 then
        call AW_OrderGroup(g, 4, awGCmdX[g], awGCmdY[g], false)
    endif
endfunction

function AW_StateName takes integer s returns string
    if s == 1 then
        return "gather"
    elseif s == 2 then
        return "attack"
    elseif s == 3 then
        return "retreat"
    elseif s == 4 then
        return "hold"
    elseif s == 5 then
        return "help"
    endif
    return "idle"
endfunction

// food (or hero value) a group must have before it is sent out
function AW_Launch takes integer g returns real
    local real per = 34.0
    if awGLvl[g] >= 2 then
        set per = 24.0
    elseif awGLvl[g] == 1 then
        set per = 28.0
    endif
    return per * I2R(awGN[g])
endfunction

function AW_MinTime takes integer L returns real
    if L >= 2 then
        return 220.0
    elseif L == 1 then
        return 380.0
    endif
    return 600.0
endfunction

function AW_Cooldown takes integer L returns real
    if L >= 2 then
        return 35.0
    elseif L == 1 then
        return 60.0
    endif
    return 90.0
endfunction

// power, weighted centre and power near the group's reference point (rally or target)
function AW_Measure takes integer g returns nothing
    local group gr = CreateGroup()
    local unit u
    local integer p = 0
    local real pow = 0.0
    local real sx = 0.0
    local real sy = 0.0
    local real near = 0.0
    local real w
    loop
        exitwhen p > 11
        if awGrp[p] == g and IsAIPlayer(p) then
            call GroupEnumUnitsOfPlayer(gr, Player(p), null)
            loop
                set u = FirstOfGroup(gr)
                exitwhen u == null
                call GroupRemoveUnit(gr, u)
                if CM_IsCombat(u) then
                    set w = CM_Pow(u)
                    set pow = pow + w
                    set sx = sx + GetUnitX(u) * w
                    set sy = sy + GetUnitY(u) * w
                    if CM_Dist(GetUnitX(u), GetUnitY(u), awGRX[g], awGRY[g]) < 1600.0 then
                        set near = near + w
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    set awGPow[g] = pow
    if pow > 0.0 then
        set awGCX[g] = sx / pow
        set awGCY[g] = sy / pow
    endif
    set awGNear[g] = near
    call DestroyGroup(gr)
    set gr = null
    set u = null
endfunction

// number of enemy structures of team t within r of a point
function AW_EnemyStructs takes integer t, real x, real y, real r returns integer
    local group gr = CreateGroup()
    local unit u
    local integer p
    local integer n = 0
    call GroupEnumUnitsInRange(gr, x, y, r, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return n
endfunction

// next building of the same base: the nearest enemy structure within r of (x, y)
function AW_NearestStruct takes integer t, integer g, real x, real y, real r returns boolean
    local group gr = CreateGroup()
    local unit u
    local integer p
    local real bd = r
    local real d
    local boolean found = false
    call GroupEnumUnitsInRange(gr, x, y, r, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            set d = CM_Dist(GetUnitX(u), GetUnitY(u), x, y)
            if d <= bd then
                set bd = d
                set awGTX[g] = GetUnitX(u)
                set awGTY[g] = GetUnitY(u)
                set found = true
            endif
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return found
endfunction

// every 10 s (own thread): remember all town halls, so choosing a target stays cheap
function AW_Scan takes nothing returns nothing
    local group gr = CreateGroup()
    local unit u
    set awHallN = 0
    call GroupEnumUnitsInRect(gr, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if awHallN < 200 and IsUnitType(u, UNIT_TYPE_TOWNHALL) and GetPlayerId(GetOwningPlayer(u)) < 12 and GetWidgetLife(u) > 0.405 then
            set awHall[awHallN] = u
            set awHallN = awHallN + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
endfunction

// choose an enemy town hall for group g, scored by distance and defenders.
// Targets within avoidR of (ax, ay) are skipped. Returns false when nothing is left.
function AW_PickTarget takes integer t, integer g, real ax, real ay, real avoidR returns boolean
    local group gr
    local unit u
    local integer p
    local integer i = 0
    local real best = 1000000000.0
    local real bestAny = 1000000000.0
    local real s
    local real d
    local real tx = 0.0
    local real ty = 0.0
    local boolean found = false
    loop
        exitwhen i >= awHallN
        set u = awHall[i]
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and GetWidgetLife(u) > 0.405 and CM_Dist(GetUnitX(u), GetUnitY(u), ax, ay) >= avoidR then
            set s = CM_Dist(GetUnitX(u), GetUnitY(u), awGCX[g], awGCY[g]) + CM_DefW(awGLvl[g]) * CM_EnemyPow(t, GetUnitX(u), GetUnitY(u), 1500.0)
            if s < best then
                set best = s
                set tx = GetUnitX(u)
                set ty = GetUnitY(u)
                set found = true
            endif
        endif
        set i = i + 1
    endloop
    if not found then
        // no town hall left: any building
        set gr = CreateGroup()
        call GroupEnumUnitsInRect(gr, bj_mapInitialPlayableArea, null)
        loop
            set u = FirstOfGroup(gr)
            exitwhen u == null
            call GroupRemoveUnit(gr, u)
            set p = GetPlayerId(GetOwningPlayer(u))
            if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and CM_Dist(GetUnitX(u), GetUnitY(u), ax, ay) >= avoidR then
                set d = CM_Dist(GetUnitX(u), GetUnitY(u), awGCX[g], awGCY[g])
                if d < bestAny then
                    set bestAny = d
                    set tx = GetUnitX(u)
                    set ty = GetUnitY(u)
                    set found = true
                endif
            endif
        endloop
        call DestroyGroup(gr)
        set gr = null
    endif
    set u = null
    if found then
        set awGTX[g] = tx
        set awGTY[g] = ty
    endif
    return found
endfunction

// rally point: 2300 short of the target, on the side the group comes from
// nearest walkable spot around (x, y) (IsTerrainPathable is true when NOT walkable)
function AW_Walkable takes real x, real y returns boolean
    return not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY)
endfunction

function AW_FixPoint takes integer g returns nothing
    local real r = 150.0
    local real a
    local integer k
    if AW_Walkable(awGRX[g], awGRY[g]) then
        return
    endif
    loop
        exitwhen r > 1500.0
        set k = 0
        loop
            exitwhen k >= 12
            set a = I2R(k) * 0.5236
            if AW_Walkable(awGRX[g] + r * Cos(a), awGRY[g] + r * Sin(a)) then
                set awGRX[g] = awGRX[g] + r * Cos(a)
                set awGRY[g] = awGRY[g] + r * Sin(a)
                return
            endif
            set k = k + 1
        endloop
        set r = r + 150.0
    endloop
endfunction

// rally point: 2300 short of the target, on the side the group comes from, on walkable ground
// (a captain that cannot path to its point turns round and walks home)
function AW_SetRally takes integer g returns nothing
    local real dx = awGCX[g] - awGTX[g]
    local real dy = awGCY[g] - awGTY[g]
    local real d = SquareRoot(dx * dx + dy * dy)
    if d < 2600.0 then
        set awGRX[g] = awGCX[g]
        set awGRY[g] = awGCY[g]
    else
        set awGRX[g] = awGTX[g] + dx / d * 2300.0
        set awGRY[g] = awGTY[g] + dy / d * 2300.0
    endif
    call AW_FixPoint(g)
endfunction

function AW_GoIdle takes integer g returns nothing
    set awGSt[g] = 0
    set awGRole[g] = 0
    set awGSince[g] = cmT
    call AW_GroupSend(g, 7005, 0.0, 0.0)
endfunction

function AW_Attack takes integer g returns nothing
    set awGSt[g] = 2
    set awGSince[g] = cmT
    set awGRX[g] = awGTX[g]
    set awGRY[g] = awGTY[g]
    call AW_GroupSend(g, 7003, awGTX[g], awGTY[g])
    call AW_Log("T" + I2S(g / 3) + ".g" + I2S(ModuloInteger(g, 3)) + " ATTACK pow" + I2S(R2I(awGPow[g])) + " tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ") role" + I2S(awGRole[g]))
endfunction

// pull back; an Insane group falls back onto another group of its team (bait)
function AW_Retreat takes integer g, string why returns nothing
    local integer t = g / 3
    local integer k = 0
    local integer o
    local integer best = -1
    local real bd = 7000.0
    local real d
    if awGLvl[g] >= 2 then
        loop
            exitwhen k > 2
            set o = t * 3 + k
            if o != g and awGN[o] > 0 and awGPow[o] >= 10.0 and (awGSt[o] == 1 or awGSt[o] == 2 or awGSt[o] == 4) then
                set d = CM_Dist(awGCX[g], awGCY[g], awGCX[o], awGCY[o])
                if d < bd then
                    set bd = d
                    set best = o
                endif
            endif
            set k = k + 1
        endloop
    endif
    set awGSt[g] = 3
    set awGSince[g] = cmT
    set awRetreats = awRetreats + 1
    if best >= 0 then
        call AW_GroupSend(g, 7007, awGCX[best], awGCY[best])
        call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " RETREAT-TO-ALLY g" + I2S(ModuloInteger(best, 3)) + " " + why)
    else
        call AW_GroupSend(g, 7004, 0.0, 0.0)
        call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " RETREAT-HOME " + why)
    endif
endfunction

// a base of the team (AI or human) under attack: the nearest idle group helps
function AW_EnemyUnitNear takes integer t, real x, real y, real r returns unit
    local group gr = CreateGroup()
    local unit u
    local unit found = null
    local integer p
    call GroupEnumUnitsInRange(gr, x, y, r, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null or found != null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and CM_IsCombat(u) then
            set found = u
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    set u = null
    return found
endfunction

function AW_Defend takes integer t returns nothing
    local unit v
    local integer q = t * 6
    local integer k
    local integer g
    local integer best
    local real bd
    local real d
    local real e
    local real range
    loop
        exitwhen q > t * 6 + 5
        if GetPlayerSlotState(Player(q)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerStructureCount(Player(q), true) > 0 then
            set e = CM_EnemyPow(t, spawnX[q], spawnY[q], 1300.0)
            if e >= 8.0 then
                set best = -1
                set bd = 1000000.0
                set k = 0
                loop
                    exitwhen k > 2
                    set g = t * 3 + k
                    if awGN[g] > 0 and (awGSt[g] == 0 or awGSt[g] == 1 or awGSt[g] == 4 or (awGSt[g] == 2 and awGNear[g] < awGPow[g] * 0.2)) and awGPow[g] >= e * 0.6 then
                        set range = 4000.0
                        if awGLvl[g] >= 2 then
                            set range = 11000.0
                        elseif awGLvl[g] == 1 then
                            set range = 7000.0
                        endif
                        set d = CM_Dist(awGCX[g], awGCY[g], spawnX[q], spawnY[q])
                        if d < range and d < bd then
                            set bd = d
                            set best = g
                        endif
                    endif
                    set k = k + 1
                endloop
                if best >= 0 then
                    set awGSt[best] = 5
                    set awGSince[best] = cmT
                    set awGTX[best] = spawnX[q]
                    set awGTY[best] = spawnY[q]
                    set awGRX[best] = spawnX[q]
                    set awGRY[best] = spawnY[q]
                    set awHelps = awHelps + 1
                    set v = AW_EnemyUnitNear(t, spawnX[q], spawnY[q], 1300.0)
                    if v != null then
                        set awGTX[best] = GetUnitX(v)
                        set awGTY[best] = GetUnitY(v)
                    endif
                    call AW_GroupSend(best, 7003, awGTX[best], awGTY[best])
                    call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(best, 3)) + " HELP P" + I2S(q) + " enemy" + I2S(R2I(e)))
                endif
            endif
        endif
        set q = q + 1
    endloop
endfunction

// start a wave: same target for everybody (Normal), feint or two prongs (Insane), each on its own (Easy)
function AW_PlanWave takes integer t returns nothing
    local integer L = cmTLvl[t]
    local integer k = 0
    local integer g
    local integer strong = -1
    local integer weak = -1
    local integer n = 0
    local boolean feint = false
    local boolean split = false
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGSt[g] == 0 and awGPow[g] >= 6.0 then
            set n = n + 1
            if strong < 0 or awGPow[g] > awGPow[strong] then
                set strong = g
            endif
            if weak < 0 or awGPow[g] < awGPow[weak] then
                set weak = g
            endif
        endif
        set k = k + 1
    endloop
    if strong < 0 then
        return
    endif
    if not AW_PickTarget(t, strong, 0.0, 0.0, -1.0) then
        return
    endif
    if L >= 2 and n >= 2 then
        if GetRandomInt(1, 100) <= 55 then
            set feint = true
        else
            set split = true
        endif
    endif
    set k = 0
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGSt[g] == 0 and awGPow[g] >= 6.0 then
            set awGRole[g] = 0
            if g != strong then
                if feint and g == weak then
                    // the decoy hits a different base, far from the real target
                    if not AW_PickTarget(t, g, awGTX[strong], awGTY[strong], 4000.0) then
                        set awGTX[g] = awGTX[strong]
                        set awGTY[g] = awGTY[strong]
                    else
                        set awGRole[g] = 1
                    endif
                elseif split then
                    if not AW_PickTarget(t, g, awGTX[strong], awGTY[strong], 3500.0) then
                        set awGTX[g] = awGTX[strong]
                        set awGTY[g] = awGTY[strong]
                    endif
                elseif L == 0 then
                    if not AW_PickTarget(t, g, 0.0, 0.0, -1.0) then
                        set awGTX[g] = awGTX[strong]
                        set awGTY[g] = awGTY[strong]
                    endif
                else
                    set awGTX[g] = awGTX[strong]
                    set awGTY[g] = awGTY[strong]
                endif
            endif
            call AW_SetRally(g)
            set awGSince[g] = cmT
            if L == 0 then
                call AW_Attack(g)
            else
                set awGSt[g] = 1
                call AW_GroupSend(g, 7002, awGRX[g], awGRY[g])
                call AW_Log("T" + I2S(t) + ".g" + I2S(k) + " GATHER pow" + I2S(R2I(awGPow[g])) + " rally(" + I2S(R2I(awGRX[g])) + "," + I2S(R2I(awGRY[g])) + ") tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ") role" + I2S(awGRole[g]))
            endif
        endif
        set k = k + 1
    endloop
    if feint then
        set awFeints = awFeints + 1
    endif
    set awWave[t] = 1
    set awWaveT[t] = cmT
    set awWaves = awWaves + 1
endfunction

function AW_Step takes integer g returns nothing
    local integer t = g / 3
    local integer L = awGLvl[g]
    local integer st = awGSt[g]
    local integer k
    local integer o
    local boolean gathering = false
    local boolean decoyBusy = false
    local boolean decoyEngaged = false
    local real ratio
    local real e
    if st == 1 then
        // gathering: go once most of the army is at the rally point
        if awGNear[g] >= awGPow[g] * 0.6 or cmT - awGSince[g] >= 60.0 - 7.5 * I2R(L) then
            if awGRole[g] == 1 then
                set awFeintPow[t] = CM_EnemyPow(t, awGTX[g], awGTY[g], 1800.0)
                call AW_Attack(g)
            else
                set awGSt[g] = 4
                set awGSince[g] = cmT
            endif
        endif
    elseif st == 4 then
        // holding: wait for the other groups of the wave, and for the decoy to draw defenders
        set k = 0
        loop
            exitwhen k > 2
            set o = t * 3 + k
            if o != g and awGN[o] > 0 then
                if awGSt[o] == 1 and awGRole[o] == 0 then
                    set gathering = true
                endif
                if awGRole[o] == 1 and (awGSt[o] == 1 or awGSt[o] == 2) then
                    set decoyBusy = true
                    if awGSt[o] == 2 and (cmT - awGSince[o] >= 14.0 or CM_EnemyPow(t, awGTX[o], awGTY[o], 1800.0) >= awFeintPow[t] + 8.0) then
                        set decoyEngaged = true
                    endif
                endif
            endif
            set k = k + 1
        endloop
        if decoyBusy then
            if decoyEngaged or cmT - awGSince[g] >= 40.0 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " MAIN-STRIKE after decoy")
                call AW_Attack(g)
            endif
        elseif not gathering or cmT - awGSince[g] >= 25.0 then
            call AW_Attack(g)
        endif
    elseif st == 2 then
        set e = CM_EnemyPow(t, awGTX[g], awGTY[g], 1600.0)
        set ratio = 0.0
        if L >= 2 then
            set ratio = 0.5
        elseif L == 1 then
            set ratio = 0.4
        endif
        if awGPow[g] < 4.0 then
            call AW_GoIdle(g)
            call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " WIPED")
        elseif cmT - awGSince[g] >= 150.0 and awGNear[g] < awGPow[g] * 0.15 then
            // 2.5 minutes on the same target and still nobody there: give it up
            call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " STUCK, never reached tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ") pow" + I2S(R2I(awGPow[g])))
            call AW_GoIdle(g)
        elseif awGRole[g] == 2 then
            // vault raid: done when the guardians are dead (the key pick-up is handled by Vault_Tick)
            if vaultAlive[awGVault[g]] <= 0 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " VAULT CLEARED v" + I2S(awGVault[g]))
                set awGSt[g] = 3
                set awGSince[g] = cmT - 8.0
            elseif awGPow[g] < awGStartPow[g] * 0.45 then
                call AW_Retreat(g, "vault too strong")
            elseif cmT - awGSince[g] >= 180.0 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " VAULT GIVE UP after 3 min")
                call AW_GoIdle(g)
            else
                call AW_GroupSend(g, 7003, awGTX[g], awGTY[g])
            endif
        elseif ratio > 0.0 and awGNear[g] >= 6.0 and awGNear[g] < ratio * e then
            call AW_Retreat(g, "near" + I2S(R2I(awGNear[g])) + " enemy" + I2S(R2I(e)))
        elseif awGRole[g] == 1 and cmT - awGSince[g] >= 30.0 then
            // the decoy has done its job: run, preferably into an ally
            call AW_Retreat(g, "decoy done")
        elseif AW_EnemyStructs(t, awGTX[g], awGTY[g], 700.0) == 0 then
            // target gone: next building of the same base, then the next base
            if awGPow[g] < AW_Launch(g) * 0.4 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " DONE, too weak to go on")
                call AW_Retreat(g, "weak")
            elseif AW_NearestStruct(t, g, awGTX[g], awGTY[g], 2200.0) then
                call AW_Attack(g)
            elseif AW_PickTarget(t, g, 0.0, 0.0, -1.0) then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " NEXT BASE")
                call AW_Attack(g)
            else
                call AW_GoIdle(g)
            endif
        else
            // keep the order fresh (reinforcements, re-pathing)
            call AW_GroupSend(g, 7003, awGTX[g], awGTY[g])
        endif
    elseif st == 3 then
        if cmT - awGSince[g] >= 20.0 then
            call AW_GoIdle(g)
        endif
    elseif st == 5 then
        if cmT - awGSince[g] >= 25.0 or CM_EnemyPow(t, awGTX[g], awGTY[g], 1500.0) < 4.0 then
            call AW_GoIdle(g)
        endif
    endif
endfunction

// the strongest group of its team (it goes after the opponents, not the vaults)
function AW_IsStrongest takes integer g returns boolean
    local integer t = g / 3
    local integer k = 0
    loop
        exitwhen k > 2
        if t * 3 + k != g and awGN[t * 3 + k] > 0 and awGPow[t * 3 + k] > awGPow[g] then
            return false
        endif
        set k = k + 1
    endloop
    return true
endfunction

// a strong idle group of a Normal/Insane team raids a closed vault (guardians still alive)
function AW_TryVault takes integer t returns nothing
    local integer k = 0
    local integer g
    local integer v
    local integer bv
    local real need
    local real bd
    local real d
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGRole[g] == 2 and (awGSt[g] == 2 or awGSt[g] == 3) then
            return
        endif
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGLvl[g] >= 1 and awGSt[g] == 0 and not AW_IsStrongest(g) then
            if awGLvl[g] >= 2 then
                set need = 100.0
            else
                set need = 140.0
            endif
            if awGPow[g] >= need and cmT >= 1020.0 - 300.0 * I2R(awGLvl[g]) then
                set bv = -1
                set bd = 1000000000.0
                set v = 0
                loop
                    exitwhen v >= vaultCount
                    if vaultAlive[v] > 0 then
                        set d = CM_Dist(awGCX[g], awGCY[g], vaultX[v], vaultY[v])
                        if d < bd then
                            set bd = d
                            set bv = v
                        endif
                    endif
                    set v = v + 1
                endloop
                if bv >= 0 then
                    set awGVault[g] = bv
                    set awGRole[g] = 2
                    set awGTX[g] = vaultX[bv]
                    set awGTY[g] = vaultY[bv]
                    set awGStartPow[g] = awGPow[g]
                    set awVaultRaids = awVaultRaids + 1
                    call AW_Attack(g)
                    call AW_Log("T" + I2S(t) + ".g" + I2S(k) + " VAULT RAID v" + I2S(bv) + " pow" + I2S(R2I(awGPow[g])))
                    return
                endif
            endif
        endif
        set k = k + 1
    endloop
endfunction

function AW_Team takes integer t returns nothing
    local integer k = 0
    local integer g
    local integer L = cmTLvl[t]
    local integer busy = 0
    local real pow = 0.0
    local real need = 0.0
    if L < 0 then
        return
    endif
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 then
            if awGSt[g] == 2 or awGSt[g] == 5 then
                set awGRX[g] = awGTX[g]
                set awGRY[g] = awGTY[g]
            endif
            call AW_Measure(g)
        endif
        set k = k + 1
    endloop
    call AW_Defend(t)
    set k = 0
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 then
            call AW_Step(g)
            call AW_Refresh(g)
            if awGSt[g] == 1 or awGSt[g] == 2 or awGSt[g] == 4 then
                set busy = busy + 1
            endif
            if awGSt[g] == 0 then
                set pow = pow + awGPow[g]
                set need = need + AW_Launch(g)
            endif
        endif
        set k = k + 1
    endloop
    if awWave[t] == 0 and L >= 1 then
        call AW_TryVault(t)
    endif
    if awWave[t] == 1 and busy == 0 then
        set awWave[t] = 0
        set awCool[t] = cmT + AW_Cooldown(L)
        call AW_Log("T" + I2S(t) + " wave over")
    endif
    if awWave[t] == 0 and cmT >= AW_MinTime(L) and cmT >= awCool[t] and need > 0.0 then
        call AW_PlanWave(t)
    endif
endfunction

function AW_Team0 takes nothing returns nothing
    call AW_Team(0)
endfunction

function AW_Team1 takes nothing returns nothing
    call AW_Team(1)
endfunction

//---------------------------------------------------------------------------
//  shopping: computer heroes cannot walk to a shop and click, so a hero that is
//  at home (Insane: anywhere out of combat) buys from the map's own item lists:
//  marketplace items, and River Armory legendaries later in the game.
//  The list (id, gold, lumber) is generated from war3map.w3t by patch_map.py.
//---------------------------------------------------------------------------
function AW_AddItem takes integer id, integer gold, integer lum returns nothing
    set awItem[awItemN] = id
    set awItemGold[awItemN] = gold
    set awItemLum[awItemN] = lum
    set awItemN = awItemN + 1
endfunction

function AW_ItemInit takes nothing returns nothing
//@@ITEMS@@
endfunction

function AW_HeroHas takes unit h, integer id returns boolean
    local integer s = 0
    loop
        exitwhen s > 5
        if GetItemTypeId(UnitItemInSlot(h, s)) == id then
            return true
        endif
        set s = s + 1
    endloop
    return false
endfunction

function AW_FreeSlot takes unit h returns boolean
    local integer s = 0
    local integer n = UnitInventorySize(h)
    loop
        exitwhen s >= n
        if UnitItemInSlot(h, s) == null then
            return true
        endif
        set s = s + 1
    endloop
    return false
endfunction

function AW_BuyFor takes integer p, unit h returns boolean
    local integer L = cmLvl[p]
    local integer reserve = 1400
    local integer gold = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
    local integer lum = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)
    local integer tries = 0
    local integer i
    local integer pick = -1
    local real cool = 120.0
    if L >= 2 then
        set reserve = 600
        set cool = 45.0
    elseif L == 1 then
        set reserve = 900
        set cool = 75.0
    endif
    // the army and the economy come first: no shopping while supply-blocked, and not too often
    if cmT < awBuyT[p] + cool then
        return false
    endif
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED) >= GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP) - 2 then
        return false
    endif
    loop
        exitwhen tries >= 14
        set i = GetRandomInt(0, awItemN - 1)
        if i >= awLegendN or (L >= 1 and cmT >= 600.0) then
            if gold - awItemGold[i] >= reserve and lum >= awItemLum[i] and not AW_HeroHas(h, awItem[i]) then
                if pick < 0 then
                    set pick = i
                elseif L >= 2 and awItemGold[i] > awItemGold[pick] then
                    set pick = i
                elseif L == 0 and awItemGold[i] < awItemGold[pick] then
                    set pick = i
                endif
            endif
        endif
        set tries = tries + 1
    endloop
    if pick < 0 then
        return false
    endif
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, gold - awItemGold[pick])
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, lum - awItemLum[pick])
    call UnitAddItemById(h, awItem[pick])
    set awBuyT[p] = cmT
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIem\\AIemTarget.mdl", h, "origin"))
    set awBuys = awBuys + 1
    call AW_Log("P" + I2S(p) + " BUY " + GetObjectName(awItem[pick]) + " for " + GetUnitName(h) + " (" + I2S(awItemGold[pick]) + "g)")
    return true
endfunction

function AW_Shop takes nothing returns nothing
    local group gr = CreateGroup()
    local unit u
    local integer p = 0
    local boolean done
    if cmT < 300.0 or awItemN == 0 then
        call DestroyGroup(gr)
        set gr = null
        return
    endif
    loop
        exitwhen p > 11
        if IsAIPlayer(p) then
            set done = false
            call GroupEnumUnitsOfPlayer(gr, Player(p), null)
            loop
                set u = FirstOfGroup(gr)
                exitwhen u == null
                call GroupRemoveUnit(gr, u)
                if not done and IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and AW_FreeSlot(u) then
                    if CM_Dist(GetUnitX(u), GetUnitY(u), spawnX[p], spawnY[p]) < 2500.0 or (cmLvl[p] >= 2 and CM_EnemyPow(TeamOf(p), GetUnitX(u), GetUnitY(u), 1000.0) < 1.0) then
                        set done = AW_BuyFor(p, u)
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(gr)
    set gr = null
endfunction

//---------------------------------------------------------------------------
//  micro: focus fire. Inside a fight, every AI unit near a "battle centre" is told to
//  attack the same victim: an enemy hero that is low on life first, otherwise the enemy
//  unit closest to dying. Ranged units always switch; melee units only if the victim is
//  next to them (no chasing). Only "attack unit" orders, never movement, and never on a
//  unit that is casting or fleeing, so the captain keeps moving the army.
//  Normal every 2 s, Insane every second, Easy none. "-cmd micro" switches it on/off.
//---------------------------------------------------------------------------
function AW_MicroVictim takes integer t, real x, real y returns unit
    local group gr = CreateGroup()
    local unit u
    local unit best = null
    local integer p
    local real s
    local real bs = 1000000.0
    call GroupEnumUnitsInRange(gr, x, y, 850.0, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitHidden(u) and GetUnitAbilityLevel(u, 'Avul') == 0 and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitType(u, UNIT_TYPE_ETHEREAL) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                // a hero under 60% life is the best possible victim
                set s = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE) * 1000.0 - 400.0
            else
                set s = GetWidgetLife(u)
            endif
            if s < bs then
                set bs = s
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    set u = null
    return best
endfunction

function AW_MicroOk takes unit u returns boolean
    local integer o = GetUnitCurrentOrder(u)
    return o == 0 or o == cmoAtk or o == cmoSmart
endfunction

function AW_MicroPlayer takes nothing returns nothing
    local integer p = awMicroP
    local integer t = TeamOf(p)
    local group gr = CreateGroup()
    local group mine = CreateGroup()
    local unit u
    local unit v
    local integer n = 0
    local integer i
    local integer checks = 0
    local boolean near
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if CM_IsCombat(u) and not IsUnitType(u, UNIT_TYPE_HERO) then
            call GroupAddUnit(mine, u)
            // find up to 3 separate fights
            if n < 3 and checks < 30 then
                set near = false
                set i = 0
                loop
                    exitwhen i >= n
                    if CM_Dist(GetUnitX(u), GetUnitY(u), awMcX[p * 3 + i], awMcY[p * 3 + i]) < 900.0 then
                        set near = true
                    endif
                    set i = i + 1
                endloop
                if not near then
                    set checks = checks + 1
                    set v = AW_MicroVictim(t, GetUnitX(u), GetUnitY(u))
                    if v != null then
                        set awMcX[p * 3 + n] = GetUnitX(u)
                        set awMcY[p * 3 + n] = GetUnitY(u)
                        set awMcT[p * 3 + n] = v
                        set n = n + 1
                    endif
                endif
            endif
        endif
    endloop
    if n > 0 then
        loop
            set u = FirstOfGroup(mine)
            exitwhen u == null
            call GroupRemoveUnit(mine, u)
            set i = 0
            loop
                exitwhen i >= n
                if CM_Dist(GetUnitX(u), GetUnitY(u), awMcX[p * 3 + i], awMcY[p * 3 + i]) < 900.0 then
                    set v = awMcT[p * 3 + i]
                    if AW_MicroOk(u) and (IsUnitType(u, UNIT_TYPE_RANGED_ATTACKER) or CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(v), GetUnitY(v)) < 260.0) then
                        call IssueTargetOrder(u, "attack", v)
                        set awFocus = awFocus + 1
                    endif
                    set i = n
                endif
                set i = i + 1
            endloop
        endloop
    endif
    call DestroyGroup(gr)
    call DestroyGroup(mine)
    set gr = null
    set mine = null
    set u = null
    set v = null
endfunction

function AW_MicroTick takes nothing returns nothing
    local integer p = 0
    set awMicroTick = awMicroTick + 1
    if not awMicro or not cmOn then
        return
    endif
    loop
        exitwhen p > 11
        if IsAIPlayer(p) and (cmLvl[p] >= 2 or (cmLvl[p] == 1 and ModuloInteger(awMicroTick, 2) == 0)) then
            set awMicroP = p
            call ExecuteFunc("AW_MicroPlayer")
        endif
        set p = p + 1
    endloop
endfunction

function AW_ToggleMicro takes nothing returns nothing
    set awMicro = not awMicro
    if awMicro then
        call Msg("|cffffcc00AI micro|r (focus fire) |cff80ff80ON|r")
    else
        call Msg("|cffffcc00AI micro|r (focus fire) |cffff8040OFF|r")
    endif
endfunction

function AW_Snapshot takes nothing returns nothing
    local integer g = 0
    local integer p = 0
    loop
        exitwhen g > 5
        if awGN[g] > 0 then
            call AW_Log("T" + I2S(g / 3) + ".g" + I2S(ModuloInteger(g, 3)) + " n" + I2S(awGN[g]) + " L" + I2S(awGLvl[g]) + " " + AW_StateName(awGSt[g]) + " pow" + I2S(R2I(awGPow[g])) + "/" + I2S(R2I(AW_Launch(g))) + " near" + I2S(R2I(awGNear[g])) + " c(" + I2S(R2I(awGCX[g])) + "," + I2S(R2I(awGCY[g])) + ") tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ")")
        endif
        set g = g + 1
    endloop
    loop
        exitwhen p > 11
        if IsAIPlayer(p) then
            call AW_Log("P" + I2S(p) + " L" + I2S(cmLvl[p]) + " food" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)) + "/" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP)) + " ceil" + I2S(GetPlayerState(Player(p), PLAYER_STATE_FOOD_CAP_CEILING)) + " gold" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)) + " lum" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)) + " bld" + I2S(GetPlayerStructureCount(Player(p), true)) + " cmd" + I2S(awSentC[p]))
        endif
        set p = p + 1
    endloop
    call AW_Log("waves" + I2S(awWaves) + " feints" + I2S(awFeints) + " retreats" + I2S(awRetreats) + " helps" + I2S(awHelps) + " vault-raids" + I2S(awVaultRaids) + " items-bought" + I2S(awBuys) + " focus-orders" + I2S(awFocus))
    call AW_Flush()
endfunction

function AW_Tick takes nothing returns nothing
    local integer p = 0
    if cmT < 90.0 then
        // the AI scripts may start after the first commands, so keep repeating "take control"
        loop
            exitwhen p > 11
            if IsAIPlayer(p) and awOn then
                call CommandAI(Player(p), 7001, 0)
            endif
            set p = p + 1
        endloop
    endif
    if not awOn or not cmOn then
        return
    endif
    if awHallN == 0 or ModuloInteger(R2I(cmT), 10) < 2 then
        call ExecuteFunc("AW_Scan")
    endif
    set p = 0
    loop
        exitwhen p > 11
        if IsAIPlayer(p) and not awNoCreep[p] and cmT >= AW_MinTime(cmTLvl[TeamOf(p)]) then
            set awNoCreep[p] = true
            call CommandAI(Player(p), 7010, 0)
        endif
        set p = p + 1
    endloop
    call ExecuteFunc("AW_Team0")
    call ExecuteFunc("AW_Team1")
    if ModuloInteger(R2I(cmT), 14) < 2 then
        call ExecuteFunc("AW_Shop")
    endif
    if ModuloInteger(R2I(cmT), 16) < 2 then
        call ExecuteFunc("AW_Snapshot")
    endif
endfunction

// split the AIs of each team into up to 3 groups of neighbouring bases
function AW_Init takes nothing returns nothing
    local integer p = 0
    local integer t
    local integer k
    local integer g
    local integer best
    local real bd
    local real d
    call AW_ItemInit()
    call ExecuteFunc("HL_Init")
    loop
        exitwhen p > 5
        set awGN[p] = 0
        set awGLvl[p] = 0
        set awGSt[p] = 0
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 11
        set awGrp[p] = -1
        set awSentC[p] = 0
        if IsAIPlayer(p) then
            set t = TeamOf(p)
            set best = -1
            set bd = 9000.0
            set k = 0
            loop
                exitwhen k > 2
                set g = t * 3 + k
                if awGN[g] > 0 and awGN[g] < 3 then
                    set d = CM_Dist(spawnX[p], spawnY[p], awGRX[g], awGRY[g])
                    if d < bd then
                        set bd = d
                        set best = g
                    endif
                endif
                set k = k + 1
            endloop
            if best < 0 then
                set k = 0
                loop
                    exitwhen k > 2 or best >= 0
                    if awGN[t * 3 + k] == 0 then
                        set best = t * 3 + k
                    endif
                    set k = k + 1
                endloop
            endif
            if best < 0 then
                // all three groups exist: join the nearest
                set bd = 1000000.0
                set k = 0
                loop
                    exitwhen k > 2
                    set g = t * 3 + k
                    set d = CM_Dist(spawnX[p], spawnY[p], awGRX[g], awGRY[g])
                    if d < bd then
                        set bd = d
                        set best = g
                    endif
                    set k = k + 1
                endloop
            endif
            if awGN[best] == 0 then
                set awGRX[best] = spawnX[p]
                set awGRY[best] = spawnY[p]
                set awGCX[best] = spawnX[p]
                set awGCY[best] = spawnY[p]
            endif
            set awGrp[p] = best
            set awGN[best] = awGN[best] + 1
            // the AI always knows where everybody is: full map vision for this computer only
            // (useSharedVision = false, so human allies do not get it through shared vision)
            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, bj_mapInitialPlayableArea, false, false))
            if cmLvl[p] > awGLvl[best] then
                set awGLvl[best] = cmLvl[p]
            endif
            call CommandAI(Player(p), 7001, 0)
        endif
        set p = p + 1
    endloop
    set g = 0
    loop
        exitwhen g > 5
        if awGN[g] > 0 then
            call AW_Log("init T" + I2S(g / 3) + ".g" + I2S(ModuloInteger(g, 3)) + " members " + I2S(awGN[g]) + " level " + I2S(awGLvl[g]))
        endif
        set g = g + 1
    endloop
    call TimerStart(CreateTimer(), 2.0, true, function AW_Tick)
    call TimerStart(CreateTimer(), 1.0, true, function AW_MicroTick)
endfunction

// -cmd off / on: the AIs play alone (stock-like attacks) or follow the commander again
function AW_SetSolo takes boolean solo returns nothing
    local integer p = 0
    local integer g = 0
    set awSolo = solo
    set awOn = not solo
    loop
        exitwhen p > 11
        if IsAIPlayer(p) then
            if solo then
                call CommandAI(Player(p), 7008, 0)
                call CommandAI(Player(p), 7005, 0)
            else
                call CommandAI(Player(p), 7009, 0)
            endif
            set awSentC[p] = 0
        endif
        set p = p + 1
    endloop
    loop
        exitwhen g > 5
        set awGSt[g] = 0
        set awGRole[g] = 0
        set g = g + 1
    endloop
    set awWave[0] = 0
    set awWave[1] = 0
endfunction

function AW_Status takes nothing returns nothing
    local integer g = 0
    loop
        exitwhen g > 5
        if awGN[g] > 0 then
            call Msg("|cffffcc00AW|r team " + I2S(g / 3 + 1) + " group " + I2S(ModuloInteger(g, 3) + 1) + ": " + I2S(awGN[g]) + " AI, " + AW_StateName(awGSt[g]) + ", army " + I2S(R2I(awGPow[g])) + "/" + I2S(R2I(AW_Launch(g))))
        endif
        set g = g + 1
    endloop
    call Msg("|cffffcc00AW|r waves " + I2S(awWaves) + ", feints " + I2S(awFeints) + ", retreats " + I2S(awRetreats) + ", ally help " + I2S(awHelps) + ".  Log: Documents\\Warcraft III\\CustomMapData\\CustomMapData\\awlog.txt")
endfunction

