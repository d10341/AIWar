//===========================================================================
//  The Naga (ng_data.py, ng_code.j): a seventh race picked in the lobby with Handicap 70%
//  Their units, spells and ways to fight follow the map "Playable Nerubian - High Elf - Naga Races"; the tide is our own.
//  * NG_Detect (start of the melee init): a player (human or computer) with handicap 70% is Naga; the handicap goes
//    back to 100%. NG_StartAll: Temple of Tides and 5 Mur'gul Slaves by the nearest gold mine
//  * THE TIDE: every finished Naga building (and the pools the Naga call up) floods the land round it. One sea clock
//    for the map (NG_Clock) turns between Ebb (90 s) and High Tide (60 s). In the flood the ground units of the Naga
//    and their allies heal and move faster (aura AGt1); at High Tide it reaches farther, enemy ground units in it are
//    slower (aura AGt2) and enemy buildings in it drown slowly (NG_Drown). At every Ebb the Coral Beds wash up
//    manapearls (gold). The levels of both auras come from ng_data.TIDE (size of the source, Rising Tide, high or low)
//  * the water one sees: a grid of 384 x 384 cells; a cell some source reaches has one sheet of water (an effect at the
//    height of the ground there), which rises and thickens with High Tide. Pictures only: nothing in the game asks them
//  * WATER DISGUISE (AGwd): every fighter on the ground and every hero lies down where it is wet; after 2 seconds it is
//    unseen and heals, until it gets another order (NG_LieDown, NG_LyingEach)
//  * SUBMERGE (AGsu): Myrmidons, Snap Dragons and Royal Guards dive where it is wet: Wind Walk with the swim animations
//  * SLAVES: the Slavemaster shackles weakened units (AGsh; at most 2 for each tier of the hall)
//  * SHELLS that take blows: bubbles, Energy Shield, Naj'entus' Tidal Shield (NG_Shell...); the Waverider's Retribution
//  * MINDS: a Mind Flayer holds an enemy as long as it channels (NG_Mind); SPELL EATERS stop the spells of enemies
//  * the hero spells that need script
//  * the melee rules count a Naga hall as a town hall (vd_code.j VDM_HallFilter / VDM_KeyCount)
//  What is stored for a unit (NG_HT, its handle id): 1 its number as a source of the flood + 1, 2 when it last drowned,
//  3 wet, 7 under construction, 8 when its dive takes hold, 9 swims on in deep water, 15 its shackles, 16 who has just
//  shackled it, 17 since when it lies, 18 unseen, 20-31 its shells (left, end, effect, taken), 32-35 Retribution (stored,
//  blows, end, effect), 36 last thrown back, 37 last step behind an attacker, 38 last Abnegation, 39-40 bolts of the
//  Judgment (number, until when), 41 when a Spell Eater last ate from it
//  Globals: ng_globals.j. Log: vd_code.j VD_Log.
//===========================================================================

function NG_Log takes string s returns nothing
    call VD_Log("NG: " + s)
endfunction

function NG_Detect takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set NG_Is[i] = false
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and (GetPlayerController(p) == MAP_CONTROL_USER or GetPlayerController(p) == MAP_CONTROL_COMPUTER) then
            if GetPlayerHandicap(p) > 0.65 and GetPlayerHandicap(p) < 0.75 then
                set NG_Is[i] = true
                call SetPlayerHandicap(p, 1.0)
                call NG_Log(GetPlayerName(p) + " plays the Naga")
            endif
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

// how far a thing floods the land: 0 a building or a Coral Bed, 1 the Statue of Azshara, 2-4 the halls, 5 a Tide Pool,
// 6 the Tidestone's flood, 7 a puddle or a Bubble Blockade; -1 = it does not
function NG_Size takes integer t returns integer
    if t >= 'nG23' and t <= 'nG32' then
        return 0
    elseif t == 'nG33' then
        return 1
    elseif t == 'nG34' then
        return 7
    elseif t >= 'nG20' and t <= 'nG22' then
        return 2 + t - 'nG20'
    elseif t >= 'nG40' and t <= 'nG42' then
        return 5 + t - 'nG40'
    endif
    return -1
endfunction

// the fighters on the ground and the heroes: they can lie in wait in the water
function NG_Swims takes integer t returns boolean
    return (t >= 'nG02' and t <= 'nG10') or (t >= 'HG01' and t <= 'HG04')
endfunction

function NG_IsDiver takes integer t returns boolean
    return t == 'nG04' or t == 'nG05' or t == 'nG09'
endfunction

function NG_Deep takes unit u returns boolean
    return not IsTerrainPathable(GetUnitX(u), GetUnitY(u), PATHING_TYPE_FLOATABILITY)
endfunction

// flooded land, or water deep enough to swim in
function NG_Wet takes unit u returns boolean
    return GetUnitAbilityLevel(u, 'BHG1') > 0 or NG_Deep(u)
endfunction

//---------------------------------------------------------------------------  the water one sees
// the height of the ground of a cell, or far below it where a flat sheet would hang in the air (a cliff) or where
// there is water already. Only pictures use it: GetLocationZ may differ between the players' computers
function NG_Ground takes real x, real y returns real
    local real lo = 100000.0
    local real hi = -100000.0
    local real s = 0.0
    local real z
    local integer i = 0
    if not IsTerrainPathable(x, y, PATHING_TYPE_FLOATABILITY) then
        return -5000.0
    endif
    loop
        exitwhen i > 8
        call MoveLocation(NG_Loc, x + 170.0 * I2R(ModuloInteger(i, 3) - 1), y + 170.0 * I2R(i / 3 - 1))
        set z = GetLocationZ(NG_Loc)
        set s = s + z
        if z < lo then
            set lo = z
        endif
        if z > hi then
            set hi = z
        endif
        set i = i + 1
    endloop
    if hi - lo > 110.0 then
        return -5000.0
    endif
    return s / 9.0
endfunction

function NG_CellOn takes integer c, real x, real y returns nothing
    set NG_CE[c] = AddSpecialEffect("war3mapImported\\Naga\\Flood.mdl", x, y)
    set NG_CZ[c] = NG_Ground(x, y)
    call BlzSetSpecialEffectYaw(NG_CE[c], bj_PI * 0.5 * I2R(ModuloInteger(c, 4)))
    call BlzSetSpecialEffectZ(NG_CE[c], NG_CZ[c] + 9.0 + 20.0 * NG_Lift)
    call BlzSetSpecialEffectAlpha(NG_CE[c], 165 + R2I(90.0 * NG_Lift))
    set NG_AL[NG_AN] = c
    set NG_AI[c] = NG_AN
    set NG_AN = NG_AN + 1
endfunction

function NG_CellOff takes integer c returns nothing
    call DestroyEffect(NG_CE[c])
    set NG_CE[c] = null
    set NG_AN = NG_AN - 1
    set NG_AL[NG_AI[c]] = NG_AL[NG_AN]
    set NG_AI[NG_AL[NG_AN]] = NG_AI[c]
endfunction

// one source more (d = 1) or less (-1) for the cells within r of (x, y)
function NG_Count takes real x, real y, real r, integer d returns nothing
    local integer i0 = IMaxBJ(0, R2I((x - r - NG_GX) / 384.0))
    local integer i1 = IMinBJ(NG_GW - 1, R2I((x + r - NG_GX) / 384.0))
    local integer j = IMaxBJ(0, R2I((y - r - NG_GY) / 384.0))
    local integer j1 = IMinBJ(NG_GH - 1, R2I((y + r - NG_GY) / 384.0))
    local real rr = (r + 40.0) * (r + 40.0)
    local integer i
    local integer c
    local real cx
    local real cy
    loop
        exitwhen j > j1
        set cy = NG_GY + (I2R(j) + 0.5) * 384.0
        set i = i0
        loop
            exitwhen i > i1
            set cx = NG_GX + (I2R(i) + 0.5) * 384.0
            if (cx - x) * (cx - x) + (cy - y) * (cy - y) <= rr then
                set c = j * NG_GW + i
                set NG_CN[c] = NG_CN[c] + d
                if d > 0 and NG_CN[c] == 1 then
                    call NG_CellOn(c, cx, cy)
                elseif d < 0 and NG_CN[c] == 0 then
                    call NG_CellOff(c)
                endif
            endif
            set i = i + 1
        endloop
        set j = j + 1
    endloop
endfunction

// the sheets rise with High Tide and sink with Ebb, over 5 seconds
function NG_Level takes nothing returns nothing
    local integer i = 0
    local integer a
    local real h
    if NG_High and NG_Lift < 1.0 then
        set NG_Lift = RMinBJ(1.0, NG_Lift + 0.05)
    elseif not NG_High and NG_Lift > 0.0 then
        set NG_Lift = RMaxBJ(0.0, NG_Lift - 0.05)
    else
        return
    endif
    set h = 9.0 + 20.0 * NG_Lift
    set a = 165 + R2I(90.0 * NG_Lift)
    loop
        exitwhen i >= NG_AN
        call BlzSetSpecialEffectZ(NG_CE[NG_AL[i]], NG_CZ[NG_AL[i]] + h)
        call BlzSetSpecialEffectAlpha(NG_CE[NG_AL[i]], a)
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------  what floods the land
//@@NG_TIDE@@

function NG_Drop takes integer i returns nothing
    if NG_SR[i] > 0.0 then
        call NG_Count(NG_SX[i], NG_SY[i], NG_SR[i], -1)
    endif
    call RemoveSavedInteger(NG_HT, GetHandleId(NG_SU[i]), 1)
    set NG_SN = NG_SN - 1
    if i < NG_SN then
        set NG_SU[i] = NG_SU[NG_SN]
        set NG_SX[i] = NG_SX[NG_SN]
        set NG_SY[i] = NG_SY[NG_SN]
        set NG_SR[i] = NG_SR[NG_SN]
        set NG_ST[i] = NG_ST[NG_SN]
        call SaveInteger(NG_HT, GetHandleId(NG_SU[i]), 1, i + 1)
    endif
    set NG_SU[NG_SN] = null
endfunction

// the level of its tide: 6 a size (Rising Tide 0-2, low or high); the hall that became another, a new tide
function NG_Update takes integer i returns nothing
    local unit u = NG_SU[i]
    local integer z = NG_Size(GetUnitTypeId(u))
    local integer lv
    if z < 0 or not VD_Alive(u) then
        call NG_Drop(i)
    else
        set lv = z * 6 + IMinBJ(2, GetPlayerTechCount(GetOwningPlayer(u), 'RG10', true)) * 2 + 1
        if NG_High then
            set lv = lv + 1
        endif
        if GetUnitAbilityLevel(u, 'AGt1') != lv then
            if GetUnitAbilityLevel(u, 'AGt1') == 0 then
                call UnitAddAbility(u, 'AGt1')
                call UnitAddAbility(u, 'AGt2')
            endif
            call SetUnitAbilityLevel(u, 'AGt1', lv)
            call SetUnitAbilityLevel(u, 'AGt2', lv)
        endif
        if NG_SR[i] != NG_Rad[lv] then
            call NG_Count(NG_SX[i], NG_SY[i], NG_Rad[lv], 1)
            if NG_SR[i] > 0.0 then
                call NG_Count(NG_SX[i], NG_SY[i], NG_SR[i], -1)
            endif
            set NG_SR[i] = NG_Rad[lv]
        endif
    endif
    set u = null
endfunction

function NG_Title takes nothing returns nothing
    if NG_High then
        call TimerDialogSetTitle(NG_Dlg, "The sea ebbs in")
    else
        call TimerDialogSetTitle(NG_Dlg, "High Tide in")
    endif
endfunction

// gold for the pearls the ebbing sea leaves on the Coral Beds
function NG_Pearls takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local texttag t
    local player p
    loop
        exitwhen i >= NG_SN
        if GetUnitTypeId(NG_SU[i]) == 'nG23' and VD_Alive(NG_SU[i]) then
            set p = GetOwningPlayer(NG_SU[i])
            call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) + 10)
            set n = n + 1
            if n <= 40 then
                set t = CreateTextTag()
                call SetTextTagText(t, "+10", 0.023)
                call SetTextTagPos(t, NG_SX[i] - 20.0, NG_SY[i], 60.0)
                call SetTextTagColor(t, 255, 220, 0, 255)
                call SetTextTagVelocity(t, 0.0, 0.03)
                call SetTextTagVisibility(t, GetLocalPlayer() == p)
                call SetTextTagFadepoint(t, 2.0)
                call SetTextTagLifespan(t, 3.0)
                call SetTextTagPermanent(t, false)
            endif
            call SetUnitAnimation(NG_SU[i], "stand work")
            call QueueUnitAnimation(NG_SU[i], "stand")
        endif
        set i = i + 1
    endloop
    set t = null
    set p = null
endfunction

function NG_Turn takes nothing returns nothing
    set NG_High = not NG_High
    if NG_High then
        call TimerStart(NG_Clock, @HIGH@, false, function NG_Turn)
    else
        call TimerStart(NG_Clock, @EBB@, false, function NG_Turn)
        call NG_Pearls()
    endif
    call NG_Title()
    if NG_Is[GetPlayerId(GetLocalPlayer())] then
        if NG_High then
            call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 6.0, "|cff40e0d0High Tide!|r The flood reaches farther, slows your enemies and drowns their buildings.")
        else
            call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 6.0, "|cff40e0d0The sea ebbs.|r Manapearls wash up on your Coral Beds.")
        endif
    endif
    if NG_High then
        call NG_Log("High Tide, " + I2S(NG_SN) + " sources, " + I2S(NG_AN) + " sheets of water")
    else
        call NG_Log("Ebb")
    endif
endfunction

// the sea begins to move with the first Naga building
function NG_Begin takes nothing returns nothing
    set NG_On = true
    set NG_GX = GetRectMinX(bj_mapInitialPlayableArea)
    set NG_GY = GetRectMinY(bj_mapInitialPlayableArea)
    set NG_GW = IMinBJ(90, R2I((GetRectMaxX(bj_mapInitialPlayableArea) - NG_GX) / 384.0) + 1)
    set NG_GH = IMinBJ(90, R2I((GetRectMaxY(bj_mapInitialPlayableArea) - NG_GY) / 384.0) + 1)
    call NG_TideData()
    call TimerStart(NG_Clock, @EBB@, false, function NG_Turn)
    set NG_Dlg = CreateTimerDialog(NG_Clock)
    call NG_Title()
    call TimerDialogDisplay(NG_Dlg, false)
    if NG_Is[GetPlayerId(GetLocalPlayer())] then
        call TimerDialogDisplay(NG_Dlg, true)
    endif
endfunction

// a finished Naga building or a pool joins the flood
function NG_Add takes unit u returns nothing
    local integer k = GetHandleId(u)
    if NG_Size(GetUnitTypeId(u)) < 0 or NG_SN >= 1000 or LoadInteger(NG_HT, k, 1) > 0 then
        return
    endif
    if not NG_On then
        call NG_Begin()
    endif
    set NG_SU[NG_SN] = u
    set NG_SX[NG_SN] = GetUnitX(u)
    set NG_SY[NG_SN] = GetUnitY(u)
    set NG_SR[NG_SN] = 0.0
    set NG_ST[NG_SN] = NG_Now
    set NG_SN = NG_SN + 1
    call SaveInteger(NG_HT, k, 1, NG_SN)
    call NG_Update(NG_SN - 1)
endfunction

// a pool of the sea on dry land: size 5 a Tide Pool, 6 the Tidestone's flood, 7 a puddle
function NG_Pool takes player p, real x, real y, integer size, real dur returns nothing
    local unit u = CreateUnit(p, 'nG40' + size - 5, x, y, 270.0)
    call UnitApplyTimedLife(u, 'BTLF', dur)
    call NG_Add(u)
    set u = null
endfunction

//---------------------------------------------------------------------------  the drowning of enemy buildings
// at High Tide (the Tidestone's flood: always) every enemy building in the flood of source i loses some of its life,
// once every 2 seconds however many sources reach it. A source with none near looks again only after 10 seconds
function NG_Drown takes integer i returns nothing
    local unit s = NG_SU[i]
    local player p = GetOwningPlayer(s)
    local boolean stone = GetUnitTypeId(s) == 'nG41'
    local unit u
    local integer k
    local real d
    set NG_ST[i] = NG_Now + 10.0
    call GroupEnumUnitsInRange(NG_G, NG_SX[i], NG_SY[i], NG_SR[i], null)
    loop
        set u = FirstOfGroup(NG_G)
        exitwhen u == null
        call GroupRemoveUnit(NG_G, u)
        if IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and GetPlayerId(GetOwningPlayer(u)) < bj_MAX_PLAYERS and NG_Size(GetUnitTypeId(u)) < 0 then
            set NG_ST[i] = NG_Now + 2.0
            set k = GetHandleId(u)
            if NG_Now - LoadReal(NG_HT, k, 2) >= 1.9 then
                call SaveReal(NG_HT, k, 2, NG_Now)
                set d = 8.0 + 0.006 * GetUnitState(u, UNIT_STATE_MAX_LIFE)
                if stone then
                    set d = d * 1.25
                endif
                call UnitDamageTarget(s, u, d, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Splash.mdl", GetUnitX(u) + GetRandomReal(-90.0, 90.0), GetUnitY(u) - GetRandomReal(60.0, 130.0)))
            endif
        endif
    endloop
    set s = null
    set p = null
endfunction

//---------------------------------------------------------------------------  things that move: waves, thrown units, drops
// u is to be moved len along angle a (radians), step a twentieth of a second; swim: also over deep water
function NG_Throw takes unit u, real a, real len, real step, boolean swim returns nothing
    if NG_PN < 200 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        set NG_PU[NG_PN] = u
        set NG_PA[NG_PN] = a
        set NG_PL[NG_PN] = len
        set NG_PS[NG_PN] = step
        set NG_PW[NG_PN] = swim
        set NG_PN = NG_PN + 1
    endif
endfunction

// a drop of the Bubble Blast reaches the ground
function NG_Burst takes integer i returns nothing
    local unit c = NG_OU[i]
    local integer n = BZ_Foes(GetOwningPlayer(c), NG_OX[i], NG_OY[i], 160.0)
    local integer k = 0
    local unit u
    loop
        exitwhen k >= n
        set u = BZ_A[k]
        if not IsUnitType(u, UNIT_TYPE_FLYING) then
            call BZ_Hurt(c, u, NG_OD[i])
            if VD_Alive(u) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                call UnitRemoveBuffsEx(u, true, false, true, false, false, false, false)
                call NG_Throw(u, Atan2(GetUnitY(u) - NG_OY[i], GetUnitX(u) - NG_OX[i]), 90.0, 18.0, false)
            endif
        endif
        set k = k + 1
    endloop
    set c = null
    set u = null
endfunction

function NG_FastTick takes nothing returns nothing
    local integer i = 0
    local real x
    local real y
    local real st
    local unit u
    local player p
    // units thrown back (or a hero surging forward)
    loop
        exitwhen i >= NG_PN
        set st = RMinBJ(NG_PS[i], NG_PL[i])
        set x = GetUnitX(NG_PU[i]) + st * Cos(NG_PA[i])
        set y = GetUnitY(NG_PU[i]) + st * Sin(NG_PA[i])
        set NG_PL[i] = NG_PL[i] - st
        if VD_Alive(NG_PU[i]) and (not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) or (NG_PW[i] and not IsTerrainPathable(x, y, PATHING_TYPE_FLOATABILITY))) then
            call SetUnitX(NG_PU[i], x)
            call SetUnitY(NG_PU[i], y)
        else
            set NG_PL[i] = 0.0
        endif
        if NG_PL[i] <= 0.0 then
            set NG_PN = NG_PN - 1
            set NG_PU[i] = NG_PU[NG_PN]
            set NG_PA[i] = NG_PA[NG_PN]
            set NG_PL[i] = NG_PL[NG_PN]
            set NG_PS[i] = NG_PS[NG_PN]
            set NG_PW[i] = NG_PW[NG_PN]
            set NG_PU[NG_PN] = null
        else
            set i = i + 1
        endif
    endloop
    // waves: 1000 a second
    set i = 0
    loop
        exitwhen i >= NG_WN
        set NG_WX[i] = NG_WX[i] + 50.0 * Cos(NG_WA[i])
        set NG_WY[i] = NG_WY[i] + 50.0 * Sin(NG_WA[i])
        set NG_WL[i] = NG_WL[i] - 50.0
        call MoveLocation(NG_Loc, NG_WX[i], NG_WY[i])
        call BlzSetSpecialEffectPosition(NG_WF[i], NG_WX[i], NG_WY[i], GetLocationZ(NG_Loc))
        set p = GetOwningPlayer(NG_WU[i])
        if NG_WD[i] > 0.0 or NG_WP[i] > 0.0 then
            call GroupEnumUnitsInRange(NG_G, NG_WX[i], NG_WY[i], NG_WR[i], null)
        endif
        loop
            set u = FirstOfGroup(NG_G)
            exitwhen u == null
            call GroupRemoveUnit(NG_G, u)
            if BZ_Foe(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, NG_WG[i]) then
                call GroupAddUnit(NG_WG[i], u)
                call BZ_Hurt(NG_WU[i], u, NG_WD[i])
                if NG_WS[i] > 0.0 then
                    call BZ_Slow(u, 1, NG_WS[i])
                endif
                if NG_WP[i] > 0.0 and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                    call NG_Throw(u, NG_WA[i], NG_WP[i], 26.0, false)
                endif
            endif
        endloop
        if NG_WL[i] <= 0.0 then
            call DestroyEffect(NG_WF[i])
            call DestroyGroup(NG_WG[i])
            set NG_WN = NG_WN - 1
            set NG_WU[i] = NG_WU[NG_WN]
            set NG_WX[i] = NG_WX[NG_WN]
            set NG_WY[i] = NG_WY[NG_WN]
            set NG_WA[i] = NG_WA[NG_WN]
            set NG_WL[i] = NG_WL[NG_WN]
            set NG_WD[i] = NG_WD[NG_WN]
            set NG_WP[i] = NG_WP[NG_WN]
            set NG_WR[i] = NG_WR[NG_WN]
            set NG_WS[i] = NG_WS[NG_WN]
            set NG_WF[i] = NG_WF[NG_WN]
            set NG_WG[i] = NG_WG[NG_WN]
            set NG_WU[NG_WN] = null
            set NG_WF[NG_WN] = null
            set NG_WG[NG_WN] = null
        else
            set i = i + 1
        endif
    endloop
    // drops: they rise, hang in the air and fall
    set i = 0
    loop
        exitwhen i >= NG_OC
        set NG_OT[i] = NG_OT[i] - 0.05
        if NG_OT[i] > 0.0 then
            set NG_OH[i] = RMinBJ(250.0, NG_OH[i] + 12.0)
        else
            set NG_OH[i] = NG_OH[i] - 45.0
        endif
        call BlzSetSpecialEffectZ(NG_OF[i], NG_OZ[i] + NG_OH[i])
        if NG_OT[i] <= 0.0 and NG_OH[i] <= 50.0 then
            call DestroyEffect(NG_OF[i])
            call NG_Burst(i)
            set NG_OC = NG_OC - 1
            set NG_OU[i] = NG_OU[NG_OC]
            set NG_OX[i] = NG_OX[NG_OC]
            set NG_OY[i] = NG_OY[NG_OC]
            set NG_OZ[i] = NG_OZ[NG_OC]
            set NG_OH[i] = NG_OH[NG_OC]
            set NG_OT[i] = NG_OT[NG_OC]
            set NG_OD[i] = NG_OD[NG_OC]
            set NG_OF[i] = NG_OF[NG_OC]
            set NG_OU[NG_OC] = null
            set NG_OF[NG_OC] = null
        else
            set i = i + 1
        endif
    endloop
    if NG_PN == 0 and NG_WN == 0 and NG_OC == 0 then
        call PauseTimer(NG_Fast)
        set NG_FastOn = false
    endif
    set u = null
    set p = null
endfunction

function NG_FastGo takes nothing returns nothing
    if not NG_FastOn then
        set NG_FastOn = true
        call TimerStart(NG_Fast, 0.05, true, function NG_FastTick)
    endif
endfunction

function NG_Push takes unit u, real a, real len, real step, boolean swim returns nothing
    call NG_Throw(u, a, len, step, swim)
    call NG_FastGo()
endfunction

// a wave from (x, y) along a: d damage to the enemies on the ground it meets, each thrown push back (and slowed for the
// NG_Chill seconds set just before)
function NG_Wave takes unit c, real x, real y, real a, real len, real d, real push, real width, string fx returns nothing
    if NG_WN >= 40 then
        return
    endif
    set NG_WU[NG_WN] = c
    set NG_WX[NG_WN] = x
    set NG_WY[NG_WN] = y
    set NG_WA[NG_WN] = a
    set NG_WL[NG_WN] = len
    set NG_WD[NG_WN] = d
    set NG_WP[NG_WN] = push
    set NG_WR[NG_WN] = width
    set NG_WS[NG_WN] = NG_Chill
    set NG_Chill = 0.0
    set NG_WF[NG_WN] = AddSpecialEffect(fx, x, y)
    call BlzSetSpecialEffectYaw(NG_WF[NG_WN], a)
    set NG_WG[NG_WN] = CreateGroup()
    set NG_WN = NG_WN + 1
    call NG_FastGo()
endfunction

// a drop of water rises at (x, y) and falls after t seconds
function NG_Rise takes unit c, real x, real y, real t, real d returns nothing
    if NG_OC >= 60 then
        return
    endif
    set NG_OU[NG_OC] = c
    set NG_OX[NG_OC] = x
    set NG_OY[NG_OC] = y
    set NG_OH[NG_OC] = 70.0
    set NG_OT[NG_OC] = t
    set NG_OD[NG_OC] = d
    set NG_OF[NG_OC] = AddSpecialEffect("war3mapImported\\Naga\\WaterOrb.mdl", x, y)
    call MoveLocation(NG_Loc, x, y)
    set NG_OZ[NG_OC] = GetLocationZ(NG_Loc)
    call BlzSetSpecialEffectZ(NG_OF[NG_OC], NG_OZ[NG_OC] + 70.0)
    set NG_OC = NG_OC + 1
    call NG_FastGo()
endfunction

//---------------------------------------------------------------------------  Submerge
function NG_Dive takes unit u returns nothing
    call GroupAddUnit(NG_Under, u)
    call SaveReal(NG_HT, GetHandleId(u), 8, NG_Now + 0.8)
    call SaveBoolean(NG_HT, GetHandleId(u), 9, NG_Deep(u))
    call AddUnitAnimationProperties(u, "swim", true)
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Splash.mdl", GetUnitX(u), GetUnitY(u)))
endfunction

function NG_Surface takes unit u returns nothing
    call GroupRemoveUnit(NG_Under, u)
    if GetUnitTypeId(u) != 0 then
        call UnitRemoveAbility(u, 'BHG2')
        // in deep water it goes on swimming, until it comes ashore (NG_SwimEach)
        call SaveBoolean(NG_HT, GetHandleId(u), 9, NG_Deep(u))
        if not NG_Deep(u) then
            call AddUnitAnimationProperties(u, "swim", false)
        endif
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Splash.mdl", GetUnitX(u), GetUnitY(u)))
    endif
endfunction

// under water: 2 + 1% of its life back a second; the spell ended (it attacked, or a minute went by) or the land is dry: up
function NG_UnderEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local boolean deep
    if not VD_Alive(u) then
        call GroupRemoveUnit(NG_Under, u)
    elseif NG_Now < LoadReal(NG_HT, GetHandleId(u), 8) then
        // the spell takes hold
        set u = null
        return
    elseif GetUnitAbilityLevel(u, 'BHG2') == 0 or not NG_Wet(u) then
        call NG_Surface(u)
    else
        call BZ_Heal(u, 0.5 + 0.0025 * GetUnitState(u, UNIT_STATE_MAX_LIFE))
        // out of deep water onto flooded land the game ends its swimming; under the flood it swims on
        set deep = NG_Deep(u)
        if deep != LoadBoolean(NG_HT, GetHandleId(u), 9) then
            call SaveBoolean(NG_HT, GetHandleId(u), 9, deep)
            call AddUnitAnimationProperties(u, "swim", true)
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------------------  Water Disguise
function NG_LieDown takes unit u returns nothing
    local integer k = GetHandleId(u)
    if IsUnitInGroup(u, NG_Lying) or IsUnitInGroup(u, NG_Under) or not NG_Wet(u) then
        return
    endif
    call GroupAddUnit(NG_Lying, u)
    call SaveReal(NG_HT, k, 17, NG_Now)
    call SaveBoolean(NG_HT, k, 18, false)
    call AddUnitAnimationProperties(u, "swim", true)
endfunction

function NG_StandUp takes unit u returns nothing
    local integer k = GetHandleId(u)
    call GroupRemoveUnit(NG_Lying, u)
    if GetUnitTypeId(u) == 0 then
        return
    endif
    if LoadBoolean(NG_HT, k, 18) then
        call SaveBoolean(NG_HT, k, 18, false)
        call UnitRemoveAbility(u, 'AGhd')
        call SetUnitAcquireRange(u, GetUnitDefaultAcquireRange(u))
    endif
    if NG_Deep(u) then
        call SaveBoolean(NG_HT, k, 9, true)
    elseif not IsUnitInGroup(u, NG_Under) then
        call AddUnitAnimationProperties(u, "swim", false)
    endif
endfunction

// it lies still: unseen after 2 seconds, and then 3 hit points a second; any other order, dry land or a dive end it
function NG_LyingEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer o = GetUnitCurrentOrder(u)
    local real since = NG_Now - LoadReal(NG_HT, k, 17)
    if not VD_Alive(u) or not NG_Wet(u) or IsUnitInGroup(u, NG_Under) or (since > 0.4 and o != 0 and o != NG_OrdLie and o != VD_OrdStop) then
        call NG_StandUp(u)
    elseif LoadBoolean(NG_HT, k, 18) then
        call BZ_Heal(u, 0.75)
    elseif since >= 2.0 then
        call SaveBoolean(NG_HT, k, 18, true)
        call UnitAddAbility(u, 'AGhd')
        call BlzUnitHideAbility(u, 'AGhd', true)
        // it lets the enemies go by, unless they strike it
        call SetUnitAcquireRange(u, 0.0)
    endif
    set u = null
endfunction

//---------------------------------------------------------------------------  who swims
// both buttons work only in the flood or in deep water; hurt warriors of a computer player hide by themselves
function NG_SwimEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local boolean wet
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(NG_Swim[NG_Part], u)
    elseif VD_Alive(u) then
        set wet = NG_Wet(u)
        if LoadBoolean(NG_HT, k, 9) and not NG_Deep(u) and not IsUnitInGroup(u, NG_Under) and not IsUnitInGroup(u, NG_Lying) then
            call SaveBoolean(NG_HT, k, 9, false)
            call AddUnitAnimationProperties(u, "swim", false)
        endif
        if wet != LoadBoolean(NG_HT, k, 3) then
            call SaveBoolean(NG_HT, k, 3, wet)
            call BlzUnitDisableAbility(u, 'AGwd', not wet, false)
            if NG_IsDiver(GetUnitTypeId(u)) then
                call BlzUnitDisableAbility(u, 'AGsu', not wet, false)
            endif
        endif
        if wet and GetWidgetLife(u) < 0.45 * GetUnitState(u, UNIT_STATE_MAX_LIFE) and GetPlayerController(GetOwningPlayer(u)) == MAP_CONTROL_COMPUTER and not IsUnitInGroup(u, NG_Under) and not IsUnitInGroup(u, NG_Lying) then
            if not NG_IsDiver(GetUnitTypeId(u)) or not IssueImmediateOrder(u, "windwalk") then
                if GetUnitCurrentOrder(u) == 0 then
                    call IssueImmediateOrder(u, "ambush")
                endif
            endif
        endif
    endif
    set u = null
endfunction

function NG_AddSwimmer takes unit u returns nothing
    local integer i = 0
    loop
        exitwhen i > 3
        if IsUnitInGroup(u, NG_Swim[i]) then
            return
        endif
        set i = i + 1
    endloop
    call GroupAddUnit(NG_Swim[NG_NextPart], u)
    set NG_NextPart = NG_NextPart + 1
    if NG_NextPart > 3 then
        set NG_NextPart = 0
    endif
    call SaveBoolean(NG_HT, GetHandleId(u), 3, false)
    call SaveBoolean(NG_HT, GetHandleId(u), 9, false)
    call BlzUnitDisableAbility(u, 'AGwd', true, false)
    if NG_IsDiver(GetUnitTypeId(u)) then
        call BlzUnitDisableAbility(u, 'AGsu', true, false)
    endif
endfunction

//---------------------------------------------------------------------------  the enslaved
function NG_SlaveEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(NG_Slaves, u)
    elseif GetOwningPlayer(u) == NG_CountP then
        set NG_Count2 = NG_Count2 + 1
    endif
    set u = null
endfunction

// the units a Slavemaster has just laid hands on
function NG_FreshEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if VD_Alive(u) and GetPlayerId(GetOwningPlayer(u)) + 1 == LoadInteger(NG_HT, k, 16) and not IsUnitInGroup(u, NG_Slaves) then
        call GroupAddUnit(NG_Slaves, u)
        call SaveEffectHandle(NG_HT, k, 15, AddSpecialEffectTarget("war3mapImported\\Naga\\Shackles.mdl", u, "origin"))
        call NG_Log(GetUnitName(u) + " is shackled by " + GetPlayerName(GetOwningPlayer(u)))
    endif
    call RemoveSavedInteger(NG_HT, k, 16)
    call GroupRemoveUnit(NG_Fresh, u)
    set u = null
endfunction

function NG_SlavesOf takes player p returns integer
    set NG_Count2 = 0
    set NG_CountP = p
    call ForGroup(NG_Slaves, function NG_SlaveEach)
    return NG_Count2
endfunction

//---------------------------------------------------------------------------  what a dummy casts
function NG_Cast takes unit c, unit u, integer abil, string order returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), 'h0I0', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

// 2 seconds, 1 on heroes
function NG_Stun takes unit c, unit u returns nothing
    call NG_Cast(c, u, 'AGs9', "thunderbolt")
endfunction

//---------------------------------------------------------------------------  buildings in the arms of the Old God
function NG_Hold takes unit u, real dur returns nothing
    local integer i = 0
    loop
        exitwhen i >= NG_KN
        if NG_KU[i] == u then
            set NG_KT[i] = RMaxBJ(NG_KT[i], NG_Now + dur)
            return
        endif
        set i = i + 1
    endloop
    if NG_KN >= 100 then
        return
    endif
    set NG_KU[NG_KN] = u
    set NG_KT[NG_KN] = NG_Now + dur
    set NG_KE[NG_KN] = AddSpecialEffect("war3mapImported\\Naga\\Gripped.mdl", GetUnitX(u), GetUnitY(u))
    call BlzSetSpecialEffectScale(NG_KE[NG_KN], RMinBJ(1.6, RMaxBJ(0.7, BlzGetUnitCollisionSize(u) / 100.0)))
    set NG_KN = NG_KN + 1
    call PZ_P(u, true, "NG")
endfunction

function NG_Holds takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NG_KN
        if NG_Now >= NG_KT[i] or not VD_Alive(NG_KU[i]) then
            if GetUnitTypeId(NG_KU[i]) != 0 then
                call PZ_P(NG_KU[i], false, "NG")
            endif
            call DestroyEffect(NG_KE[i])
            set NG_KN = NG_KN - 1
            set NG_KU[i] = NG_KU[NG_KN]
            set NG_KT[i] = NG_KT[NG_KN]
            set NG_KE[i] = NG_KE[NG_KN]
            set NG_KU[NG_KN] = null
            set NG_KE[NG_KN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  the Mind Flayer: Hypnosis
function NG_MindOff takes integer i returns nothing
    if VD_Alive(NG_YV[i]) and GetOwningPlayer(NG_YV[i]) == NG_YO[i] then
        call SetUnitOwner(NG_YV[i], NG_YP[i], true)
        call IssueImmediateOrderById(NG_YV[i], VD_OrdStop)
    endif
    call DestroyEffect(NG_YE[i])
    set NG_YN = NG_YN - 1
    set NG_YU[i] = NG_YU[NG_YN]
    set NG_YV[i] = NG_YV[NG_YN]
    set NG_YP[i] = NG_YP[NG_YN]
    set NG_YO[i] = NG_YO[NG_YN]
    set NG_YS[i] = NG_YS[NG_YN]
    set NG_YE[i] = NG_YE[NG_YN]
    set NG_YU[NG_YN] = null
    set NG_YV[NG_YN] = null
    set NG_YE[NG_YN] = null
endfunction

function NG_Mind takes unit c, unit t returns nothing
    local integer i = 0
    loop
        exitwhen i >= NG_YN
        if NG_YU[i] == c then
            call NG_MindOff(i)
        elseif NG_YV[i] == t then
            return
        else
            set i = i + 1
        endif
    endloop
    if NG_YN >= 60 or not VD_Alive(t) or not IsUnitEnemy(t, GetOwningPlayer(c)) then
        return
    endif
    set NG_YU[NG_YN] = c
    set NG_YV[NG_YN] = t
    set NG_YP[NG_YN] = GetOwningPlayer(t)
    set NG_YO[NG_YN] = GetOwningPlayer(c)
    set NG_YS[NG_YN] = false
    set NG_YE[NG_YN] = AddSpecialEffectTarget("war3mapImported\\Naga\\Confusion.mdl", t, "overhead")
    set NG_YN = NG_YN + 1
    call SetUnitOwner(t, GetOwningPlayer(c), true)
    call IssueImmediateOrderById(t, VD_OrdStop)
    call NG_Log(GetUnitName(t) + " is held by a Mind Flayer of " + GetPlayerName(GetOwningPlayer(c)))
endfunction

// it holds as long as it channels, has mana and is near
function NG_Minds takes nothing returns nothing
    local integer i = 0
    local integer o
    local unit c
    local unit t
    loop
        exitwhen i >= NG_YN
        set c = NG_YU[i]
        set t = NG_YV[i]
        set o = GetUnitCurrentOrder(c)
        if o == NG_OrdHold then
            set NG_YS[i] = true
        endif
        if not VD_Alive(c) or not VD_Alive(t) or (o != NG_OrdHold and (o != 0 or NG_YS[i])) or GetUnitState(c, UNIT_STATE_MANA) < 2.5 or GetOwningPlayer(t) != NG_YO[i] or GetOwningPlayer(c) != NG_YO[i] or not IsUnitInRange(t, c, 1500.0) then
            if VD_Alive(c) and o == NG_OrdHold then
                call IssueImmediateOrderById(c, VD_OrdStop)
            endif
            call NG_MindOff(i)
        else
            call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MANA) - 2.5)
            set i = i + 1
        endif
    endloop
    set c = null
    set t = null
endfunction

//---------------------------------------------------------------------------  the Old One: it eats the spells enemies pay for
function NG_Eaters takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NG_EN
        if VD_Alive(NG_EU[i]) then
            set i = i + 1
        else
            set NG_EN = NG_EN - 1
            set NG_EU[i] = NG_EU[NG_EN]
            set NG_EU[NG_EN] = null
        endif
    endloop
endfunction

// is the spell id that c begins eaten?
function NG_Eaten takes unit c, integer id returns boolean
    local integer i = 0
    local integer k = GetHandleId(c)
    local player p = GetOwningPlayer(c)
    if BlzGetUnitAbilityManaCost(c, id, IMaxBJ(0, GetUnitAbilityLevel(c, id) - 1)) <= 0 then
        set p = null
        return false
    endif
    loop
        exitwhen i >= NG_EN
        if VD_Alive(NG_EU[i]) and IsUnitEnemy(NG_EU[i], p) and IsUnitInRange(c, NG_EU[i], 600.0) then
            call IssueImmediateOrderById(c, VD_OrdStop)
            if NG_Now - LoadReal(NG_HT, k, 41) >= 3.0 or LoadReal(NG_HT, k, 41) == 0.0 then
                call SaveReal(NG_HT, k, 41, NG_Now)
                call DestroyEffect(AddSpecialEffectTarget("war3mapImported\\Naga\\SpellEaten.mdl", c, "origin"))
                call NG_Cast(NG_EU[i], c, 'AGs8', "soulburn")
                call BZ_Hurt(NG_EU[i], c, RMinBJ(200.0, 40.0 * I2R(IMaxBJ(1, GetUnitLevel(c)))))
                call NG_Log("a spell of " + GetUnitName(c) + " is eaten")
            endif
            set p = null
            return true
        endif
        set i = i + 1
    endloop
    set p = null
    return false
endfunction

//---------------------------------------------------------------------------  zones and marks
function NG_Zone takes integer kind, unit c, real x, real y, real r, real d, real first, real dur, real period, effect fx returns nothing
    if NG_ZN >= 100 then
        call DestroyEffect(fx)
        return
    endif
    set NG_ZK[NG_ZN] = kind
    set NG_ZU[NG_ZN] = c
    set NG_ZX[NG_ZN] = x
    set NG_ZY[NG_ZN] = y
    set NG_ZR[NG_ZN] = r
    set NG_ZD[NG_ZN] = d
    set NG_ZT[NG_ZN] = NG_Now + first
    set NG_ZE[NG_ZN] = NG_Now + dur
    set NG_ZP[NG_ZN] = period
    set NG_ZS[NG_ZN] = 0
    set NG_ZF[NG_ZN] = fx
    set NG_ZN = NG_ZN + 1
endfunction

// a bolt of the Judgment: it falls on an enemy that fewer than 3 have struck, else beside them
function NG_Bolt takes integer i returns nothing
    local unit c = NG_ZU[i]
    local integer n = BZ_Foes(GetOwningPlayer(c), NG_ZX[i], NG_ZY[i], NG_ZR[i])
    local unit u = null
    local integer j
    local integer k
    local real a
    loop
        exitwhen n <= 0 or u != null
        set j = GetRandomInt(0, n - 1)
        set u = BZ_A[j]
        set k = GetHandleId(u)
        if LoadReal(NG_HT, k, 40) < NG_Now then
            call SaveReal(NG_HT, k, 40, NG_ZE[i])
            call SaveInteger(NG_HT, k, 39, 0)
        endif
        if LoadInteger(NG_HT, k, 39) >= 3 then
            set u = null
            set n = n - 1
            set BZ_A[j] = BZ_A[n]
        endif
    endloop
    if u != null then
        call SaveInteger(NG_HT, k, 39, LoadInteger(NG_HT, k, 39) + 1)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Judgment.mdl", GetUnitX(u), GetUnitY(u)))
        call BZ_Hurt(c, u, NG_ZD[i])
    else
        set a = GetRandomReal(0.0, 2.0 * bj_PI)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Judgment.mdl", NG_ZX[i] + GetRandomReal(150.0, 550.0) * Cos(a), NG_ZY[i] + GetRandomReal(150.0, 550.0) * Sin(a)))
    endif
    set c = null
    set u = null
endfunction

function NG_ZoneStep takes integer i returns nothing
    local unit c = NG_ZU[i]
    local player p = GetOwningPlayer(c)
    local integer n = 0
    local integer k = 0
    local unit u
    set NG_ZS[i] = NG_ZS[i] + 1
    if NG_ZK[i] == 1 then
        // the Tempest: lightning strikes one enemy in it
        set n = BZ_Foes(p, NG_ZX[i], NG_ZY[i], NG_ZR[i])
        if n > 0 then
            set u = BZ_A[GetRandomInt(0, n - 1)]
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", GetUnitX(u), GetUnitY(u)))
            call BZ_Hurt(c, u, NG_ZD[i])
            call BZ_Slow(u, 1, 1.5)
        else
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", NG_ZX[i] + GetRandomReal(-300.0, 300.0), NG_ZY[i] + GetRandomReal(-300.0, 300.0)))
        endif
    elseif NG_ZK[i] == 2 then
        // Ocean Healing: a wave over the friends
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\WaveRing.mdl", NG_ZX[i], NG_ZY[i]))
        call GroupEnumUnitsInRange(NG_G, NG_ZX[i], NG_ZY[i], NG_ZR[i], null)
        loop
            set u = FirstOfGroup(NG_G)
            exitwhen u == null
            call GroupRemoveUnit(NG_G, u)
            if BZ_Friend(u, p) and GetWidgetLife(u) < GetUnitState(u, UNIT_STATE_MAX_LIFE) then
                call BZ_Heal(u, NG_ZD[i])
                set n = n + 1
                if n <= 20 then
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", u, "origin"))
                endif
            endif
        endloop
    elseif NG_ZK[i] == 3 then
        // the Touch of N'Zoth: the arms strike, and hold the buildings
        set n = BZ_Foes(p, NG_ZX[i], NG_ZY[i], NG_ZR[i])
        loop
            exitwhen k >= n
            if not IsUnitType(BZ_A[k], UNIT_TYPE_FLYING) then
                call BZ_Hurt(c, BZ_A[k], NG_ZD[i])
            endif
            set k = k + 1
        endloop
        call GroupEnumUnitsInRange(NG_G, NG_ZX[i], NG_ZY[i], NG_ZR[i], null)
        loop
            set u = FirstOfGroup(NG_G)
            exitwhen u == null
            call GroupRemoveUnit(NG_G, u)
            if IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and GetPlayerId(GetOwningPlayer(u)) < bj_MAX_PLAYERS then
                call NG_Hold(u, 8.0)
            endif
        endloop
    else
        // the Judgment of the Queen: 20 bolts in 12 steps, round her
        set NG_ZX[i] = GetUnitX(c)
        set NG_ZY[i] = GetUnitY(c)
        if NG_ZS[i] == 1 then
            set n = BZ_Foes(p, NG_ZX[i], NG_ZY[i], NG_ZR[i])
            loop
                exitwhen k >= n
                call BZ_Slow(BZ_A[k], 1, 3.0)
                set k = k + 1
            endloop
        endif
        set k = (NG_ZS[i] * 20) / 12 - ((NG_ZS[i] - 1) * 20) / 12
        loop
            exitwhen k <= 0
            call NG_Bolt(i)
            set k = k - 1
        endloop
    endif
    set u = null
    set c = null
    set p = null
endfunction

function NG_Zones takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NG_ZN
        if NG_ZT[i] <= NG_Now and NG_ZT[i] <= NG_ZE[i] and VD_Alive(NG_ZU[i]) then
            set NG_ZT[i] = NG_ZT[i] + NG_ZP[i]
            call NG_ZoneStep(i)
        endif
        if NG_ZE[i] <= NG_Now or not VD_Alive(NG_ZU[i]) then
            call DestroyEffect(NG_ZF[i])
            set NG_ZN = NG_ZN - 1
            set NG_ZK[i] = NG_ZK[NG_ZN]
            set NG_ZU[i] = NG_ZU[NG_ZN]
            set NG_ZX[i] = NG_ZX[NG_ZN]
            set NG_ZY[i] = NG_ZY[NG_ZN]
            set NG_ZR[i] = NG_ZR[NG_ZN]
            set NG_ZD[i] = NG_ZD[NG_ZN]
            set NG_ZT[i] = NG_ZT[NG_ZN]
            set NG_ZE[i] = NG_ZE[NG_ZN]
            set NG_ZP[i] = NG_ZP[NG_ZN]
            set NG_ZS[i] = NG_ZS[NG_ZN]
            set NG_ZF[i] = NG_ZF[NG_ZN]
            set NG_ZU[NG_ZN] = null
            set NG_ZF[NG_ZN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

// a mark on t: d damage every second to it and (r > 0) to the enemies of c within r of it, for dur seconds
function NG_Mark takes unit c, unit t, real r, real d, real dur, effect fx returns nothing
    if NG_MN >= 100 then
        call DestroyEffect(fx)
        return
    endif
    set NG_MU[NG_MN] = c
    set NG_MV[NG_MN] = t
    set NG_MR[NG_MN] = r
    set NG_MD[NG_MN] = d
    set NG_MT[NG_MN] = NG_Now + 1.0
    set NG_ME[NG_MN] = NG_Now + dur
    set NG_MF[NG_MN] = fx
    set NG_MN = NG_MN + 1
endfunction

function NG_Marks takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= NG_MN
        if NG_MT[i] <= NG_Now and VD_Alive(NG_MV[i]) and GetUnitTypeId(NG_MU[i]) != 0 then
            set NG_MT[i] = NG_MT[i] + 1.0
            if NG_MR[i] > 0.0 then
                call BZ_Blast(NG_MU[i], GetUnitX(NG_MV[i]), GetUnitY(NG_MV[i]), NG_MR[i], NG_MD[i], 0, 0.0, null)
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\Bolt\\BoltImpact.mdl", NG_MV[i], "origin"))
            else
                call BZ_Hurt(NG_MU[i], NG_MV[i], NG_MD[i])
            endif
        endif
        if NG_ME[i] <= NG_Now or not VD_Alive(NG_MV[i]) then
            call DestroyEffect(NG_MF[i])
            set NG_MN = NG_MN - 1
            set NG_MU[i] = NG_MU[NG_MN]
            set NG_MV[i] = NG_MV[NG_MN]
            set NG_MR[i] = NG_MR[NG_MN]
            set NG_MD[i] = NG_MD[NG_MN]
            set NG_MT[i] = NG_MT[NG_MN]
            set NG_ME[i] = NG_ME[NG_MN]
            set NG_MF[i] = NG_MF[NG_MN]
            set NG_MU[NG_MN] = null
            set NG_MV[NG_MN] = null
            set NG_MF[NG_MN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  shells that take blows
// kind 1 bubbles, 2 a shield of lightning, 3 Naj'entus' Tidal Shield. (unit, 16 + 4 * kind) what it can still take, + 1 its
// end, + 2 its effect, + 3 what it took. A shell ends with the next tick, never inside a damage event
function NG_Bubbles takes real left returns integer
    if left > 53.4 then
        return 3
    elseif left > 26.7 then
        return 2
    endif
    return 1
endfunction

function NG_ShellFx takes unit u, integer kind, string path returns nothing
    local integer k = GetHandleId(u)
    call DestroyEffect(LoadEffectHandle(NG_HT, k, 18 + 4 * kind))
    call SaveEffectHandle(NG_HT, k, 18 + 4 * kind, AddSpecialEffectTarget(path, u, "origin"))
endfunction

function NG_ShellOn takes unit u, integer kind, real left, real dur, string path returns nothing
    local integer k = GetHandleId(u)
    if not VD_Alive(u) then
        return
    endif
    if not IsUnitInGroup(u, NG_ShG[kind]) then
        call GroupAddUnit(NG_ShG[kind], u)
        set NG_ShN[kind] = NG_ShN[kind] + 1
    endif
    call SaveReal(NG_HT, k, 16 + 4 * kind, left)
    call SaveReal(NG_HT, k, 17 + 4 * kind, NG_Now + dur)
    call SaveReal(NG_HT, k, 19 + 4 * kind, 0.0)
    call NG_ShellFx(u, kind, path)
endfunction

// what the shells of v let through of d
function NG_ShellHit takes unit v, real d returns real
    local integer k = GetHandleId(v)
    local integer kind = 1
    local real left
    local real a
    loop
        exitwhen kind > 3 or d <= 0.0
        if NG_ShN[kind] > 0 and IsUnitInGroup(v, NG_ShG[kind]) then
            set left = LoadReal(NG_HT, k, 16 + 4 * kind)
            if left > 0.0 then
                set a = RMinBJ(d, left)
                set d = d - a
                call SaveReal(NG_HT, k, 16 + 4 * kind, left - a)
                call SaveReal(NG_HT, k, 19 + 4 * kind, LoadReal(NG_HT, k, 19 + 4 * kind) + a)
                if kind == 1 and left - a > 0.0 and NG_Bubbles(left - a) < NG_Bubbles(left) then
                    call NG_ShellFx(v, 1, "war3mapImported\\Naga\\BubbleGuard" + I2S(NG_Bubbles(left - a)) + ".mdl")
                endif
            endif
        endif
        set kind = kind + 1
    endloop
    return d
endfunction

// it bursts: d damage to the enemies within r of u, those on the ground thrown push back
function NG_ShellBurst takes unit u, real d, real r, real push returns nothing
    local integer n
    local integer i = 0
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\WaveRing.mdl", GetUnitX(u), GetUnitY(u)))
    set n = BZ_Foes(GetOwningPlayer(u), GetUnitX(u), GetUnitY(u), r)
    loop
        exitwhen i >= n
        call BZ_Hurt(u, BZ_A[i], d)
        if push > 0.0 and not IsUnitType(BZ_A[i], UNIT_TYPE_FLYING) then
            call NG_Push(BZ_A[i], Atan2(GetUnitY(BZ_A[i]) - GetUnitY(u), GetUnitX(BZ_A[i]) - GetUnitX(u)), push, 24.0, false)
        endif
        set i = i + 1
    endloop
endfunction

function NG_ShellOff takes unit u, integer kind returns nothing
    local integer k = GetHandleId(u)
    local real took = LoadReal(NG_HT, k, 19 + 4 * kind)
    call GroupRemoveUnit(NG_ShG[kind], u)
    call DestroyEffect(LoadEffectHandle(NG_HT, k, 18 + 4 * kind))
    call RemoveSavedHandle(NG_HT, k, 18 + 4 * kind)
    call RemoveSavedReal(NG_HT, k, 16 + 4 * kind)
    call RemoveSavedReal(NG_HT, k, 17 + 4 * kind)
    call RemoveSavedReal(NG_HT, k, 19 + 4 * kind)
    if kind == 1 then
        call UnitRemoveAbility(u, 'BHG5')
    elseif VD_Alive(u) then
        if kind == 2 then
            call NG_ShellBurst(u, 100.0, 250.0, 0.0)
        else
            call NG_ShellBurst(u, RMinBJ(500.0, RMaxBJ(150.0, 0.5 * took)), 450.0, 120.0)
            call NG_Log("Tidal Shield bursts, it took " + I2S(R2I(took)))
        endif
    endif
endfunction

function NG_ShellEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local real e = LoadReal(NG_HT, k, 17 + 4 * NG_ShK)
    if u == null then
        return
    endif
    if not VD_Alive(u) or NG_Now >= e or LoadReal(NG_HT, k, 16 + 4 * NG_ShK) <= 0.5 or (NG_ShK == 1 and NG_Now > e - 14.4 and GetUnitAbilityLevel(u, 'BHG5') == 0) then
        call NG_ShellOff(u, NG_ShK)
    else
        set NG_ShC = NG_ShC + 1
        if NG_ShK == 3 then
            call BZ_Heal(u, 10.0)
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------------------  the Waverider: Retribution, Abnegation Aura
// (hero, 32) what the belt holds, 33 the blows it took part of, 34 its end, 35 its effect. It too breaks with the next tick
function NG_RetOn takes unit h returns nothing
    local integer k = GetHandleId(h)
    if not IsUnitInGroup(h, NG_RetG) then
        call GroupAddUnit(NG_RetG, h)
        set NG_RetN = NG_RetN + 1
    endif
    call SaveReal(NG_HT, k, 32, 0.0)
    call SaveInteger(NG_HT, k, 33, 0)
    call SaveReal(NG_HT, k, 34, NG_Now + 12.0)
    call DestroyEffect(LoadEffectHandle(NG_HT, k, 35))
    call SaveEffectHandle(NG_HT, k, 35, AddSpecialEffectTarget("war3mapImported\\Naga\\Retribution.mdl", h, "origin"))
endfunction

// what the belt leaves of a blow
function NG_RetHit takes unit h, real d returns real
    local integer k = GetHandleId(h)
    if LoadReal(NG_HT, k, 34) > 0.0 then
        call SaveReal(NG_HT, k, 32, LoadReal(NG_HT, k, 32) + 0.4 * d)
        if d >= 5.0 then
            call SaveInteger(NG_HT, k, 33, LoadInteger(NG_HT, k, 33) + 1)
        endif
        set d = 0.6 * d
        if LoadInteger(NG_HT, k, 33) >= 8 or d >= GetWidgetLife(h) - 0.5 then
            call SaveReal(NG_HT, k, 34, 0.0)
        endif
    endif
    // the blow that would fell her breaks the belt instead
    if d >= GetWidgetLife(h) - 0.5 then
        return 0.0
    endif
    return d
endfunction

function NG_RetEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local real d
    if h == null then
        return
    endif
    if VD_Alive(h) and NG_Now < LoadReal(NG_HT, k, 34) then
        set NG_ShC = NG_ShC + 1
        set h = null
        return
    endif
    call GroupRemoveUnit(NG_RetG, h)
    call DestroyEffect(LoadEffectHandle(NG_HT, k, 35))
    call RemoveSavedHandle(NG_HT, k, 35)
    set d = RMinBJ(600.0, LoadReal(NG_HT, k, 32) * (0.5 + 0.5 * I2R(GetUnitAbilityLevel(h, 'AGr2'))))
    if VD_Alive(h) and d > 1.0 then
        call NG_ShellBurst(h, d, 450.0, 0.0)
        call NG_Log("Retribution breaks loose for " + I2S(R2I(d)))
    endif
    set h = null
endfunction

// a blow against her heals her friends
function NG_Abnegate takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer lv = GetUnitAbilityLevel(h, 'AGr3')
    local player p = GetOwningPlayer(h)
    local integer n = 0
    local real a
    local unit u
    if lv > 0 and (NG_Now - LoadReal(NG_HT, k, 38) >= 1.0 or LoadReal(NG_HT, k, 38) == 0.0) then
        call SaveReal(NG_HT, k, 38, NG_Now)
        set a = RMinBJ(50.0, (0.05 + 0.15 * I2R(lv)) * I2R(GetHeroStr(h, true)))
        call GroupEnumUnitsInRange(NG_G2, GetUnitX(h), GetUnitY(h), 500.0, null)
        loop
            set u = FirstOfGroup(NG_G2)
            exitwhen u == null
            call GroupRemoveUnit(NG_G2, u)
            if BZ_Friend(u, p) and GetWidgetLife(u) < GetUnitState(u, UNIT_STATE_MAX_LIFE) then
                call BZ_Heal(u, a)
                set n = n + 1
                if n <= 8 then
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Heal\\HealTarget.mdl", u, "origin"))
                endif
            endif
        endloop
    endif
    set p = null
endfunction

//---------------------------------------------------------------------------  the Mind Flayer's own two ways
// true: the blow of s against v goes wrong; and v may step behind s
function NG_Shoulder takes unit s, unit v returns boolean
    local integer k = GetHandleId(v)
    local texttag t
    local real a
    local real x
    local real y
    if (NG_Now - LoadReal(NG_HT, k, 37) >= 6.0 or LoadReal(NG_HT, k, 37) == 0.0) and IsUnitInRange(s, v, 300.0) and not IsUnitType(s, UNIT_TYPE_FLYING) and not IsUnitType(s, UNIT_TYPE_STRUCTURE) and GetUnitCurrentOrder(v) != NG_OrdHold then
        set a = GetUnitFacing(s) * bj_DEGTORAD
        set x = GetUnitX(s) - 100.0 * Cos(a)
        set y = GetUnitY(s) - 100.0 * Sin(a)
        if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call SaveReal(NG_HT, k, 37, NG_Now)
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Splash.mdl", GetUnitX(v), GetUnitY(v)))
            call SetUnitX(v, x)
            call SetUnitY(v, y)
            call SetUnitFacing(v, GetUnitFacing(s))
            call BZ_Hurt(v, s, 30.0)
            if VD_Alive(s) then
                call NG_Stun(v, s)
            endif
        endif
    endif
    if GetRandomInt(1, 100) <= 40 then
        if NG_MissT != NG_Now then
            set NG_MissT = NG_Now
            set t = CreateTextTag()
            call SetTextTagText(t, "miss!", 0.023)
            call SetTextTagPos(t, GetUnitX(s), GetUnitY(s), 20.0)
            call SetTextTagColor(t, 255, 0, 0, 255)
            call SetTextTagVelocity(t, 0.0, 0.03)
            call SetTextTagFadepoint(t, 1.0)
            call SetTextTagLifespan(t, 3.0)
            call SetTextTagPermanent(t, false)
            call SetTextTagVisibility(t, IsUnitVisible(s, GetLocalPlayer()))
            set t = null
        endif
        return true
    endif
    return false
endfunction

function NG_Transport takes unit s, unit v returns nothing
    local integer k = GetHandleId(v)
    local real len = 120.0
    if (NG_Now - LoadReal(NG_HT, k, 36) >= 4.0 or LoadReal(NG_HT, k, 36) == 0.0) and not IsUnitType(v, UNIT_TYPE_FLYING) and not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) then
        call SaveReal(NG_HT, k, 36, NG_Now)
        if IsUnitType(v, UNIT_TYPE_HERO) then
            set len = 60.0
        endif
        call NG_Push(v, Atan2(GetUnitY(v) - GetUnitY(s), GetUnitX(v) - GetUnitX(s)), len, 20.0, false)
    endif
endfunction

// Naj'entus: a quarter of his blows throw spines at 3 enemies near him
function NG_Needles takes unit s returns nothing
    local integer lv = GetUnitAbilityLevel(s, 'AGn2')
    local integer n
    local integer k = 0
    local integer i
    if lv > 0 and GetRandomInt(1, 100) <= 25 then
        set n = BZ_Foes(GetOwningPlayer(s), GetUnitX(s), GetUnitY(s), 500.0)
        loop
            exitwhen k >= 3 or n <= 0
            set i = GetRandomInt(0, n - 1)
            call DestroyEffect(AddSpecialEffectTarget("war3mapImported\\Naga\\SpineHit.mdl", BZ_A[i], "chest"))
            call BZ_Hurt(s, BZ_A[i], 20.0 * I2R(lv) + SS_Bonus(s, 0.3))
            set n = n - 1
            set BZ_A[i] = BZ_A[n]
            set k = k + 1
        endloop
        call DestroyEffect(AddSpecialEffectTarget("war3mapImported\\Naga\\SpineBurst.mdl", s, "chest"))
    endif
endfunction

//---------------------------------------------------------------------------  damage
// (a condition like the dispatchers of dm_data.py, which are made before the new races go in: no thread for each hit)
function NG_OnDamage takes nothing returns boolean
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local real a = d
    local integer t
    if d <= 0.0 then
        set s = null
        set v = null
        return false
    endif
    if s != null and not BZ_Busy and BlzGetEventAttackType() != ATTACK_TYPE_NORMAL and IsUnitEnemy(v, GetOwningPlayer(s)) then
        // a blow
        set t = GetUnitTypeId(v)
        if t == 'nG07' then
            if NG_Shoulder(s, v) then
                call BlzSetEventDamage(0.0)
                set s = null
                set v = null
                return false
            endif
        elseif t == 'HG03' then
            call NG_Abnegate(v)
        endif
        set t = GetUnitTypeId(s)
        if t == 'HG04' then
            if not IsUnitType(v, UNIT_TYPE_STRUCTURE) and not IsUnitIllusion(s) then
                call NG_Needles(s)
            endif
        elseif t == 'nG07' and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
            call NG_Transport(s, v)
        endif
        if IsUnitInGroup(s, NG_Lying) then
            call NG_StandUp(s)
        endif
    endif
    if NG_ShN[1] + NG_ShN[2] + NG_ShN[3] > 0 then
        set a = NG_ShellHit(v, a)
    endif
    if NG_RetN > 0 and a > 0.0 and IsUnitInGroup(v, NG_RetG) then
        set a = NG_RetHit(v, a)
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
function NG_OnChannel takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    local player p
    if NG_EN > 0 then
        if NG_Eaten(GetTriggerUnit(), id) then
            return false
        endif
    endif
    if id == 'AGsh' or id == 'AGhy' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        set p = GetOwningPlayer(c)
        if id == 'AGhy' then
            if GetUnitLevel(t) > 5 or IsUnitType(t, UNIT_TYPE_HERO) then
                call IssueImmediateOrderById(c, VD_OrdStop)
                call VD_Say(p, "Only the minds of units up to level 5 can be held.")
            endif
        elseif GetWidgetLife(t) > 0.5 * GetUnitState(t, UNIT_STATE_MAX_LIFE) then
            call IssueImmediateOrderById(c, VD_OrdStop)
            call VD_Say(p, "Only a unit with less than half its life can be shackled.")
        elseif NG_SlavesOf(p) >= 2 * HL_Allowed(GetPlayerId(p)) then
            call IssueImmediateOrderById(c, VD_OrdStop)
            call VD_Say(p, "You already hold " + I2S(2 * HL_Allowed(GetPlayerId(p))) + " slaves in shackles. A greater hall holds more.")
        endif
        set c = null
        set t = null
        set p = null
    endif
    return false
endfunction

function NG_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    local player p
    local integer lv
    local integer i
    local integer n
    local real x
    local real y
    local real a
    local real r
    if id < 'AGa0' or id > 'AGzz' then
        return false
    endif
    set c = GetTriggerUnit()
    set t = GetSpellTargetUnit()
    set p = GetOwningPlayer(c)
    set lv = GetUnitAbilityLevel(c, id)
    set x = GetSpellTargetX()
    set y = GetSpellTargetY()
    if id == 'AGwd' then
        call NG_LieDown(c)
    elseif id == 'AGsu' then
        call NG_Dive(c)
    elseif id == 'AGsh' then
        if t != null then
            // the shackles close (NG_FreshEach) once it has really changed sides: a spell shield may turn this aside
            call SaveInteger(NG_HT, GetHandleId(t), 16, GetPlayerId(p) + 1)
            call GroupAddUnit(NG_Fresh, t)
            set NG_FreshN = NG_FreshN + 1
        endif
    elseif id == 'AGbp' then
        call NG_ShellOn(t, 1, 80.0, 15.0, "war3mapImported\\Naga\\BubbleGuard3.mdl")
    elseif id == 'AGes' then
        call NG_ShellOn(t, 2, 200.0, 40.0, "war3mapImported\\Naga\\EnergyShield.mdl")
    elseif id == 'AGse' then
        if NG_EN < 60 then
            set NG_EU[NG_EN] = CreateUnit(p, 'nG17', x, y, 270.0)
            call UnitApplyTimedLife(NG_EU[NG_EN], 'BTLF', 15.0)
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Splash.mdl", x, y))
            set NG_EN = NG_EN + 1
        endif
    elseif id == 'AGhy' then
        call NG_Mind(c, t)
    elseif id == 'AGgy' then
        // the Geyser (Cyclone does the lifting): the water it spills stays
        call NG_Pool(p, GetUnitX(t), GetUnitY(t), 7, 10.0)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Splash.mdl", GetUnitX(t), GetUnitY(t)))
    elseif id == 'AGtp' then
        call NG_Pool(p, x, y, 5, 40.0)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Geyser.mdl", x, y))
    elseif id == 'AGgt' then
        // the Tidestone: a great wave runs in and the land is under water for 40 seconds
        set i = 0
        loop
            exitwhen i > 7
            set a = I2R(i) * bj_PI / 4.0
            call NG_Wave(c, x + 60.0 * Cos(a), y + 60.0 * Sin(a), a, 650.0, 0.0, 0.0, 130.0, "war3mapImported\\Naga\\TideWave.mdl")
            set i = i + 1
        endloop
        call BZ_Blast(c, x, y, 700.0, 80.0, 1, 3.0, null)
        call NG_Pool(p, x, y, 6, 40.0)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\Geyser.mdl", x, y))
        call NG_Log("the Tidestone floods " + I2S(R2I(x)) + "," + I2S(R2I(y)))
    elseif id == 'AGv2' then
        // Static Charge
        call NG_Mark(c, t, 200.0, 4.0 + 8.0 * I2R(lv) + SS_Bonus(c, 0.1), 8.25, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\LightningShield\\LightningShieldTarget.mdl", t, "origin"))
    elseif id == 'AGv4' then
        // Tempest of Serpentshrine
        call NG_Pool(p, x, y, 5, 12.0)
        call NG_Zone(1, c, x, y, 500.0, 60.0 + SS_Bonus(c, 0.4), 0.5, 12.0, 0.75, AddSpecialEffect("war3mapImported\\Naga\\Maelstrom.mdl", x, y))
    elseif id == 'AGa1' then
        // Ocean Healing: three waves
        set r = 375.0 + 75.0 * I2R(lv)
        call NG_Zone(2, c, x, y, r, 15.0 + 25.0 * I2R(lv), 0.0, 4.25, 2.0, AddSpecialEffect("war3mapImported\\Naga\\OceanHealing.mdl", x, y))
        call BlzSetSpecialEffectScale(NG_ZF[NG_ZN - 1], r / 600.0)
    elseif id == 'AGa2' then
        // the Touch of N'Zoth: the arms gather for 2 seconds
        set r = 325.0 + 25.0 * I2R(lv)
        call NG_Zone(3, c, x, y, r, 40.0 + 80.0 * I2R(lv) + SS_Bonus(c, 0.8), 2.0, 2.0, 5.0, AddSpecialEffect("war3mapImported\\Naga\\TouchOfNZoth.mdl", x, y))
        call BlzSetSpecialEffectScale(NG_ZF[NG_ZN - 1], r / 400.0)
    elseif id == 'AGa4' then
        // the Judgment of the Queen
        call NG_Zone(4, c, GetUnitX(c), GetUnitY(c), 700.0, 150.0 + SS_Bonus(c, 0.4), 0.25, 3.0, 0.25, AddSpecialEffectTarget("war3mapImported\\Naga\\WaveRing.mdl", c, "origin"))
        call NG_Log("Judgment of the Queen")
    elseif id == 'AGr1' then
        // Bubble Blast: the drops lie in a spiral
        set n = 5 + lv
        set a = GetRandomReal(0.0, 2.0 * bj_PI)
        set i = 0
        loop
            exitwhen i >= n
            set r = 290.0 * SquareRoot((I2R(i) + 0.3) / I2R(n))
            call NG_Rise(c, x + r * Cos(a), y + r * Sin(a), 1.4 + 0.3 * I2R(i), 20.0 + 25.0 * I2R(lv) + SS_Bonus(c, 0.3))
            set a = a + 2.4
            set i = i + 1
        endloop
    elseif id == 'AGr2' then
        call NG_RetOn(c)
    elseif id == 'AGr4' then
        // Aqua Dash: she rides a wave to the point, the water stays
        set a = Atan2(y - GetUnitY(c), x - GetUnitX(c))
        set r = SquareRoot((x - GetUnitX(c)) * (x - GetUnitX(c)) + (y - GetUnitY(c)) * (y - GetUnitY(c)))
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        call NG_Push(c, a, r, 55.0, true)
        call NG_Wave(c, x, y, a, r, 120.0 + SS_Bonus(c, 0.6), 0.0, 170.0, "war3mapImported\\Naga\\TideWave.mdl")
        set i = 0
        loop
            exitwhen i > 2
            call NG_Pool(p, x + (0.15 + 0.4 * I2R(i)) * r * Cos(a), y + (0.15 + 0.4 * I2R(i)) * r * Sin(a), 7, 10.0)
            set i = i + 1
        endloop
    elseif id == 'AGn1' then
        // the Impaling Spine: the bolt stuns, the wound bleeds
        call NG_Mark(c, t, 0.0, 5.0 + 5.0 * I2R(lv), 6.25, AddSpecialEffectTarget("war3mapImported\\Naga\\SpineStuck.mdl", t, "chest"))
    elseif id == 'AGn3' then
        // Tidal Burst (Thunder Clap does the damage): the water stays
        call NG_Pool(p, GetUnitX(c), GetUnitY(c), 7, 10.0)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Naga\\WaveRing.mdl", GetUnitX(c), GetUnitY(c)))
    elseif id == 'AGn4' then
        call NG_ShellOn(c, 3, 600.0 + SS_Bonus(c, 4.0), 12.0, "war3mapImported\\Naga\\TidalShield.mdl")
    endif
    set c = null
    set t = null
    set p = null
    return false
endfunction

//---------------------------------------------------------------------------  units come and go
function NG_OnBuilt takes nothing returns boolean
    local unit u = GetTriggerUnit()
    if GetTriggerEventId() == EVENT_PLAYER_UNIT_TRAIN_FINISH then
        set u = GetTrainedUnit()
    elseif GetTriggerEventId() == EVENT_PLAYER_UNIT_CONSTRUCT_FINISH then
        set u = GetConstructedStructure()
        call RemoveSavedBoolean(NG_HT, GetHandleId(u), 7)
    elseif GetTriggerEventId() == EVENT_PLAYER_UNIT_CONSTRUCT_START then
        set u = GetConstructingStructure()
        if NG_Size(GetUnitTypeId(u)) >= 0 then
            call SaveBoolean(NG_HT, GetHandleId(u), 7, true)
        endif
        set u = null
        return false
    endif
    if NG_Swims(GetUnitTypeId(u)) then
        call NG_AddSwimmer(u)
    elseif NG_Size(GetUnitTypeId(u)) >= 0 then
        call NG_Add(u)
    endif
    set u = null
    return false
endfunction

function NG_OnDeath takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local integer i = LoadInteger(NG_HT, GetHandleId(u), 1)
    if i > 0 and i <= NG_SN and NG_SU[i - 1] == u then
        call NG_Drop(i - 1)
    endif
    if IsUnitInGroup(u, NG_Slaves) then
        call GroupRemoveUnit(NG_Slaves, u)
        call DestroyEffect(LoadEffectHandle(NG_HT, GetHandleId(u), 15))
        call RemoveSavedHandle(NG_HT, GetHandleId(u), 15)
    endif
    if NG_Size(GetUnitTypeId(u)) >= 0 then
        call FlushChildHashtable(NG_HT, GetHandleId(u))
    endif
    set u = null
    return false
endfunction

// what no event told of (units made by a script, taken over, bought): one player each time
function NG_Sweep takes player p returns nothing
    local unit u
    local integer t
    call GroupEnumUnitsOfPlayer(NG_G, p, null)
    loop
        set u = FirstOfGroup(NG_G)
        exitwhen u == null
        call GroupRemoveUnit(NG_G, u)
        set t = GetUnitTypeId(u)
        if ((t >= 'nG02' and t <= 'nG42') or (t >= 'HG01' and t <= 'HG04')) and GetWidgetLife(u) > 0.405 then
            if NG_Swims(t) then
                call NG_AddSwimmer(u)
            elseif NG_Size(t) >= 0 and not LoadBoolean(NG_HT, GetHandleId(u), 7) then
                call NG_Add(u)
            endif
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  the clock
function NG_Tick takes nothing returns nothing
    local integer n = 0
    local integer m
    set NG_Now = NG_Now + 0.25
    set NG_Ticks = NG_Ticks + 1
    set NG_Sweeps = NG_Sweeps + 1
    if NG_Sweeps >= bj_MAX_PLAYERS then
        set NG_Sweeps = 0
    endif
    call NG_Sweep(Player(NG_Sweeps))
    if NG_On then
        // some sources each time: a new tide takes a few seconds to reach them all
        loop
            exitwhen n >= 8 or n >= NG_SN
            if NG_SNext >= NG_SN then
                set NG_SNext = 0
            endif
            call NG_Update(NG_SNext)
            set NG_SNext = NG_SNext + 1
            set n = n + 1
        endloop
        call NG_Level()
        // the drowning
        set n = 0
        set m = 2 + NG_SN / 8
        loop
            exitwhen n >= m or n >= NG_SN
            if NG_DNext >= NG_SN then
                set NG_DNext = 0
            endif
            if NG_ST[NG_DNext] <= NG_Now and (NG_High or GetUnitTypeId(NG_SU[NG_DNext]) == 'nG41') and VD_Alive(NG_SU[NG_DNext]) then
                call NG_Drown(NG_DNext)
            endif
            set NG_DNext = NG_DNext + 1
            set n = n + 1
        endloop
    endif
    set NG_Part = ModuloInteger(NG_Ticks, 4)
    call ForGroup(NG_Swim[NG_Part], function NG_SwimEach)
    call ForGroup(NG_Under, function NG_UnderEach)
    call ForGroup(NG_Lying, function NG_LyingEach)
    if NG_FreshN > 0 then
        set NG_FreshN = 0
        call ForGroup(NG_Fresh, function NG_FreshEach)
        call GroupClear(NG_Fresh)
    endif
    set NG_ShK = 1
    loop
        exitwhen NG_ShK > 3
        if NG_ShN[NG_ShK] > 0 then
            set NG_ShC = 0
            call ForGroup(NG_ShG[NG_ShK], function NG_ShellEach)
            set NG_ShN[NG_ShK] = NG_ShC
        endif
        set NG_ShK = NG_ShK + 1
    endloop
    if NG_RetN > 0 then
        set NG_ShC = 0
        call ForGroup(NG_RetG, function NG_RetEach)
        set NG_RetN = NG_ShC
    endif
    if NG_YN > 0 then
        call NG_Minds()
    endif
    if NG_EN > 0 then
        call NG_Eaters()
    endif
    if NG_KN > 0 then
        call NG_Holds()
    endif
    if NG_ZN > 0 then
        call NG_Zones()
    endif
    if NG_MN > 0 then
        call NG_Marks()
    endif
endfunction

//---------------------------------------------------------------------------  start
function NG_StartUnits takes player p, real x, real y returns nothing
    local location l = Location(x, y)
    local unit mine = MeleeFindNearestMine(l, bj_MELEE_MINE_SEARCH_RADIUS)
    local real a
    local real px = x
    local real py = y - 256.0
    call CreateUnit(p, 'nG20', x, y, bj_UNIT_FACING)
    if mine != null then
        set a = Atan2(y - GetUnitY(mine), x - GetUnitX(mine))
        set px = GetUnitX(mine) + 320.0 * Cos(a)
        set py = GetUnitY(mine) + 320.0 * Sin(a)
    else
        call NG_Log("start: no gold mine near the start")
    endif
    call CreateUnit(p, 'nG01', px, py + 0.5 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nG01', px + 1.0 * 64.0, py + 0.15 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nG01', px - 1.0 * 64.0, py + 0.15 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nG01', px + 0.6 * 64.0, py - 1.0 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'nG01', px - 0.6 * 64.0, py - 1.0 * 64.0, bj_UNIT_FACING)
    if GetLocalPlayer() == p then
        call SetCameraPosition(px, py)
        call SetCameraQuickPosition(px, py)
    endif
    call RemoveLocation(l)
    set l = null
    set mine = null
endfunction

function NG_StartAll takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        if NG_Is[i] then
            call NG_StartUnits(p, spawnX[i], spawnY[i])
            call SetPlayerTechMaxAllowed(p, 'HG01', 1)
            call SetPlayerTechMaxAllowed(p, 'HG02', 1)
            call SetPlayerTechMaxAllowed(p, 'HG03', 1)
            call SetPlayerTechMaxAllowed(p, 'HG04', 1)
            // no more than 2 Royal Guards at a time
            call SetPlayerTechMaxAllowed(p, 'nG09', 2)
        else
            // the Naga buildings and heroes belong to the Naga alone
            call SetPlayerTechMaxAllowed(p, 'nG01', 0)
            call SetPlayerTechMaxAllowed(p, 'HG01', 0)
            call SetPlayerTechMaxAllowed(p, 'HG02', 0)
            call SetPlayerTechMaxAllowed(p, 'HG03', 0)
            call SetPlayerTechMaxAllowed(p, 'HG04', 0)
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

function NG_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i > 3
        set NG_Swim[i] = CreateGroup()
        set NG_ShG[i] = CreateGroup()
        set NG_ShN[i] = 0
        set i = i + 1
    endloop
    set NG_OrdLie = OrderId("ambush")
    set NG_OrdHold = OrderId("doom")
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CHANNEL)
    call TriggerAddCondition(t, Condition(function NG_OnChannel))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function NG_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t, Condition(function NG_OnDamage))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_FINISH)
    call TriggerAddCondition(t, Condition(function NG_OnBuilt))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(t, Condition(function NG_OnDeath))
    call TimerStart(CreateTimer(), 0.25, true, function NG_Tick)
    set t = null
endfunction
