//===========================================================================
//  The Highborne (hb_data.py, hb_code.j): a sixth race picked in the lobby with Handicap 80%
//  * HB_Detect (start of the melee init): a player (human or computer) with handicap 80% is Highborne; the handicap goes back to
//    100%
//  * HB_StartAll (after StartingUnitsNoHero, which skips Highborne players as it skips Void players): Highborne
//    Sanctum and 5 Servants by the nearest gold mine, like a Human start
//  * the four heroes: hb_heroes.j (hb_data.py code() puts it in the place of its mark)
//  * script art comes from the Nightborne map (hb_assets.MAP_FX, war3mapImported\Highborne\FX_*); HB_TimedFx keeps
//    an effect for a while (the one-shot ones play once and stop)
//  * the melee rules count a Highborne hall as a town hall (vd_code.j VDM_HallFilter / VDM_KeyCount)
//  * THE WELL OF ETERNITY (2026-12-27): one pool of water for each player, the mana bar of the halls. It grows with the halls and
//    with every Font that a road of light links to them; the fuller it is, the faster all units move and fight; the casters
//    drink from it. Three treasures of the halls spend it: the Heart of Zin-Azshari, the image of the Queen, Sharas'dal.
//    Each unit has its own way with it: HB_Blow, HB_Keep, HB_OnDamage, HB_Domes, HB_Runes. Numbers: hb_data.py code()
//    Runs only once somebody plays the Highborne (HB_Go)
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
    set HB_W[GetPlayerId(p)] = 150.0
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
    if HB_FxN >= 150 then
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

//---------------------------------------------------------------------------  Borrowed Splendour (Vashj): move speed
// the fan of light behind her while she lives (HB_HT 45)
function HB_GraceFan takes unit h, boolean on returns nothing
    local integer k = GetHandleId(h)
    if on then
        if not HaveSavedHandle(HB_HT, k, 45) then
            call SaveEffectHandle(HB_HT, k, 45, AddSpecialEffectTarget("@FX@PeacockFan.mdl", h, "origin"))
        endif
    elseif HaveSavedHandle(HB_HT, k, 45) then
        call DestroyEffect(LoadEffectHandle(HB_HT, k, 45))
        call RemoveSavedHandle(HB_HT, k, 45)
    endif
endfunction

function HB_GraceSync takes unit h returns nothing
    local integer lv = GetUnitAbilityLevel(h, 'ABv3')
    call HB_GraceFan(h, lv > 0 and VD_Alive(h))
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
    call HB_FxTick()
    if ModuloInteger(R2I(HB_Now * 4.0), 4) == 0 then
        call ForGroup(HB_Graced, function HB_GraceEach)
    endif
    if HB_On then
        call ExecuteFunc("HB_WellTick")
    endif
endfunction

// heroes with a passive skill that needs a clock (hb_heroes.j HB_HeroTick)
function HB_HeroAdd takes unit u returns nothing
    if HB_HrN < 100 and not IsUnitIllusion(u) and not LoadBoolean(HB_HT, GetHandleId(u), 38) then
        call SaveBoolean(HB_HT, GetHandleId(u), 38, true)
        set HB_HrU[HB_HrN] = u
        set HB_HrN = HB_HrN + 1
    endif
endfunction

function HB_OnLearn takes nothing returns boolean
    local unit h
    local integer id = GetLearnedSkill()
    if id == 'ABv3' then
        set h = GetTriggerUnit()
        call GroupAddUnit(HB_Graced, h)
        call HB_GraceSync(h)
        set h = null
    elseif id == 'ABd3' or id == 'ABi3' then
        call HB_HeroAdd(GetTriggerUnit())
    endif
    return false
endfunction

//---------------------------------------------------------------------------  small helpers of the Well
function HB_Hall takes integer t returns integer
    if t >= 'hB20' and t <= 'hB22' then
        return t - 'hB20' + 1
    endif
    return 0
endfunction

// the tier of a hall; while it is being raised to the next one it still is what it was (HB_HT 18: raised now, 19: its tier)
function HB_Tier takes unit u returns integer
    local integer k = GetHandleId(u)
    if not LoadBoolean(HB_HT, k, 18) then
        call SaveInteger(HB_HT, k, 19, HB_Hall(GetUnitTypeId(u)))
    endif
    return LoadInteger(HB_HT, k, 19)
endfunction

// it stands: not being built (HB_HT 10), not fallen
function HB_Stands takes unit u returns boolean
    return VD_Alive(u) and not LoadBoolean(HB_HT, GetHandleId(u), 10)
endfunction

// an effect of another size, for a while
function HB_BigFx takes string path, real x, real y, real size, real dur returns nothing
    if HB_FxN < 150 then
        set HB_Fx[HB_FxN] = AddSpecialEffect(path, x, y)
        call BlzSetSpecialEffectScale(HB_Fx[HB_FxN], size)
        set HB_FxEnd[HB_FxN] = HB_Now + dur
        set HB_FxN = HB_FxN + 1
    endif
endfunction

// the image of a unit at (x, y) is taken away. An effect that ends plays the death of its model, with the cry and the blood on the ground: not here,
// but in the farthest corner of the map, too small to be seen and under the ground
function HB_Vanish takes effect e, real x, real y returns nothing
    if x > GetRectCenterX(bj_mapInitialPlayableArea) then
        set x = GetRectMinX(bj_mapInitialPlayableArea) + 64.0
    else
        set x = GetRectMaxX(bj_mapInitialPlayableArea) - 64.0
    endif
    if y > GetRectCenterY(bj_mapInitialPlayableArea) then
        set y = GetRectMinY(bj_mapInitialPlayableArea) + 64.0
    else
        set y = GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
    endif
    call BlzSetSpecialEffectAlpha(e, 0)
    call BlzSetSpecialEffectScale(e, 0.01)
    call BlzSetSpecialEffectPosition(e, x, y, -1000.0)
    call DestroyEffect(e)
endfunction

// a blue beam for a moment
function HB_Beam takes string kind, unit a, unit b, real dur returns nothing
    if HB_LiN < 60 then
        set HB_LiL[HB_LiN] = AddLightningEx(kind, true, GetUnitX(a), GetUnitY(a), VD_Z(GetUnitX(a), GetUnitY(a)) + 60.0 + GetUnitFlyHeight(a), GetUnitX(b), GetUnitY(b), VD_Z(GetUnitX(b), GetUnitY(b)) + 60.0 + GetUnitFlyHeight(b))
        call SetLightningColor(HB_LiL[HB_LiN], 0.55, 0.8, 1.0, 0.9)
        set HB_LiT[HB_LiN] = HB_Now + dur
        set HB_LiN = HB_LiN + 1
    endif
endfunction

// blue words over a unit, seen by its owner
function HB_Tag takes unit u, string s, real size returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, size)
    call SetTextTagPos(t, GetUnitX(u) - 20.0, GetUnitY(u), 90.0 + GetUnitFlyHeight(u))
    call SetTextTagColor(t, 130, 205, 255, 255)
    call SetTextTagVelocity(t, 0.0, 0.04)
    call SetTextTagVisibility(t, GetLocalPlayer() == GetOwningPlayer(u))
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 1.6)
    call SetTextTagFadepoint(t, 0.9)
    set t = null
endfunction

// mana comes back, or a cooldown ends - a moment later: the game takes the one and starts the other after this
function HB_Later takes unit c, integer abil, real mana, boolean cool returns nothing
    if HB_CdN < 200 then
        set HB_CdU[HB_CdN] = c
        set HB_CdA[HB_CdN] = abil
        set HB_CdM[HB_CdN] = mana
        set HB_CdC[HB_CdN] = cool
        set HB_CdN = HB_CdN + 1
    endif
endfunction

function HB_Refuse takes unit c, integer abil, real mana, string why returns nothing
    call VD_Err(GetOwningPlayer(c), why)
    call HB_Later(c, abil, mana, true)
endfunction

//---------------------------------------------------------------------------  the Well of Eternity
// takes w from the Well of player i; false: there was not enough
function HB_Take takes integer i, real w returns boolean
    if HB_W[i] < w then
        return false
    endif
    set HB_W[i] = HB_W[i] - w
    return true
endfunction

function HB_Give takes integer i, real w returns nothing
    set HB_W[i] = RMinBJ(HB_W[i] + w, HB_WM[i])
endfunction

function HB_Grade takes integer i returns integer
    if HB_HaN[i] == 0 then
        return 0
    elseif HB_WHeart[i] > HB_Now then
        return 4
    elseif HB_W[i] >= 0.95 * HB_WM[i] then
        return 3
    elseif HB_W[i] >= 0.6666 * HB_WM[i] then
        return 2
    elseif HB_W[i] >= 0.3333 * HB_WM[i] then
        return 1
    endif
    return 0
endfunction

// every hall shows the Well as its mana and carries the radiance: an aura over all units of its player, wherever they are
function HB_Show takes integer i returns nothing
    local integer k = 0
    local integer g = HB_Grade(i)
    local integer m = R2I(HB_WM[i])
    local unit h
    loop
        exitwhen k >= HB_HaN[i]
        set h = HB_Ha[i * 8 + k]
        if VD_Alive(h) then
            if BlzGetUnitMaxMana(h) != m then
                call BlzSetUnitMaxMana(h, m)
            endif
            call SetUnitState(h, UNIT_STATE_MANA, HB_W[i])
            if GetUnitAbilityLevel(h, 'ABrd') != g + 1 then
                call SetUnitAbilityLevel(h, 'ABrd', g + 1)
            endif
        endif
        set k = k + 1
    endloop
    if g == 0 and HB_WG[i] > 0 and HB_HaN[i] > 0 and HB_Now > HB_WSay[i] then
        set HB_WSay[i] = HB_Now + 45.0
        call VD_Say(Player(i), "The Well of Eternity runs low - its radiance leaves your people.")
    endif
    set HB_WG[i] = g
    set h = null
endfunction

// water a second a unit drinks until its mana is full
function HB_Thirst takes unit u, integer t returns real
    if t == 'hB05' or t == 'hB06' then
        return @DRINK@
    elseif t == 'hB08' or t == 'hB10' or IsUnitType(u, UNIT_TYPE_HERO) then
        return @DRINK2@
    endif
    return 0.0
endfunction

// a Construct without water stands still like a statue
function HB_Still takes unit u, boolean still returns nothing
    local integer k = GetHandleId(u)
    if still and not LoadBoolean(HB_HT, k, 14) then
        call SaveBoolean(HB_HT, k, 14, true)
        call IssueImmediateOrderById(u, VD_OrdStop)
        call SetUnitPropWindow(u, 0.0)
        call UnitAddAbility(u, 'ABcu')
        call SetUnitTimeScale(u, 0.0)
        call SetUnitVertexColor(u, 105, 105, 130, 255)
    elseif not still and LoadBoolean(HB_HT, k, 14) then
        call RemoveSavedBoolean(HB_HT, k, 14)
        call SetUnitPropWindow(u, 60.0 * bj_DEGTORAD)
        call UnitRemoveAbility(u, 'ABcu')
        call SetUnitTimeScale(u, 1.0)
        call SetUnitVertexColor(u, 255, 255, 255, 255)
    endif
endfunction

//---------------------------------------------------------------------------  the roads of light
// HB_HT: 11 the beam of a Font, 12 the building its road comes from; g null: the Font has no road
function HB_Road1 takes unit f, unit g returns boolean
    local integer k = GetHandleId(f)
    local lightning l = LoadLightningHandle(HB_HT, k, 11)
    local boolean had = l != null
    if had then
        call DestroyLightning(l)
    endif
    if g == null then
        call RemoveSavedHandle(HB_HT, k, 11)
        call RemoveSavedHandle(HB_HT, k, 12)
        call SetUnitVertexColor(f, 120, 120, 155, 255)
    else
        set l = AddLightningEx("DRAM", true, GetUnitX(g), GetUnitY(g), VD_Z(GetUnitX(g), GetUnitY(g)) + 45.0, GetUnitX(f), GetUnitY(f), VD_Z(GetUnitX(f), GetUnitY(f)) + 45.0)
        call SetLightningColor(l, 0.6, 0.82, 1.0, 0.7)
        call SaveLightningHandle(HB_HT, k, 11, l)
        call SaveUnitHandle(HB_HT, k, 12, g)
        call SetUnitVertexColor(f, 255, 255, 255, 255)
    endif
    set l = null
    return had
endfunction

// from the halls of player i a road goes to every Font (HB_Fo) within reach, and on from there, always to the nearest one
function HB_Roads takes integer i, integer fonts returns nothing
    local integer n = 0
    local integer lost = 0
    local integer k = 0
    local integer j
    local integer best
    local real d
    local real bd
    local unit f
    loop
        exitwhen k >= fonts
        set HB_FoI[k] = false
        set HB_FoP[k] = null
        set HB_FoD[k] = @LINK@ * @LINK@
        set j = 0
        loop
            exitwhen j >= HB_HaN[i]
            set f = HB_Ha[i * 8 + j]
            set d = (GetUnitX(f) - GetUnitX(HB_Fo[k])) * (GetUnitX(f) - GetUnitX(HB_Fo[k])) + (GetUnitY(f) - GetUnitY(HB_Fo[k])) * (GetUnitY(f) - GetUnitY(HB_Fo[k]))
            if d <= HB_FoD[k] then
                set HB_FoD[k] = d
                set HB_FoP[k] = f
            endif
            set j = j + 1
        endloop
        set k = k + 1
    endloop
    loop
        set best = -1
        set bd = 1000000000.0
        set k = 0
        loop
            exitwhen k >= fonts
            if not HB_FoI[k] and HB_FoP[k] != null and HB_FoD[k] < bd then
                set bd = HB_FoD[k]
                set best = k
            endif
            set k = k + 1
        endloop
        exitwhen best < 0
        set f = HB_Fo[best]
        set HB_FoI[best] = true
        set HB_RX1[i * 64 + n] = GetUnitX(HB_FoP[best])
        set HB_RY1[i * 64 + n] = GetUnitY(HB_FoP[best])
        set HB_RX2[i * 64 + n] = GetUnitX(f)
        set HB_RY2[i * 64 + n] = GetUnitY(f)
        set n = n + 1
        if LoadUnitHandle(HB_HT, GetHandleId(f), 12) != HB_FoP[best] then
            call HB_Road1(f, HB_FoP[best])
        endif
        set k = 0
        loop
            exitwhen k >= fonts
            if not HB_FoI[k] then
                set d = (GetUnitX(f) - GetUnitX(HB_Fo[k])) * (GetUnitX(f) - GetUnitX(HB_Fo[k])) + (GetUnitY(f) - GetUnitY(HB_Fo[k])) * (GetUnitY(f) - GetUnitY(HB_Fo[k]))
                if d < HB_FoD[k] then
                    set HB_FoD[k] = d
                    set HB_FoP[k] = f
                endif
            endif
            set k = k + 1
        endloop
    endloop
    set k = 0
    loop
        exitwhen k >= fonts
        if not HB_FoI[k] then
            if HB_Road1(HB_Fo[k], null) then
                set lost = lost + 1
            endif
        endif
        set HB_FoP[k] = null
        set k = k + 1
    endloop
    set HB_RSum = HB_RSum + n - HB_RN[i]
    set HB_RN[i] = n
    set HB_FoN[i] = n
    if lost > 0 then
        call VD_Say(Player(i), I2S(lost) + " of your Fonts lost their road to the Well: they give it no water until a Font links them again.")
    endif
    set f = null
endfunction

// friends on a road of light run faster (HB_HT 13: until when)
function HB_OnRoad takes unit u returns nothing
    call SaveReal(HB_HT, GetHandleId(u), 13, HB_Now + 1.6)
    if not IsUnitInGroup(u, HB_Road) then
        call GroupAddUnit(HB_Road, u)
        call UnitAddAbility(u, 'ABrs')
    endif
endfunction

function HB_RoadEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == 0 or LoadReal(HB_HT, GetHandleId(u), 13) <= HB_Now then
        call UnitRemoveAbility(u, 'ABrs')
        call RemoveSavedReal(HB_HT, GetHandleId(u), 13)
        call GroupRemoveUnit(HB_Road, u)
    endif
    set u = null
endfunction

// each tick some of the roads, so that every road is looked at about once a second
function HB_Walk takes nothing returns nothing
    local integer n = HB_RSum / 5 + 1
    local integer c
    local integer j
    local real x
    local real y
    local real dx
    local real dy
    local real l
    local real t
    local unit u
    local player p
    if HB_RSum > 0 then
        loop
            exitwhen n <= 0
            set n = n - 1
            set HB_RK = HB_RK + 1
            set c = 0
            loop
                exitwhen HB_RK < HB_RN[HB_RP] or c > bj_MAX_PLAYERS
                set HB_RK = 0
                set c = c + 1
                set HB_RP = HB_RP + 1
                if HB_RP >= bj_MAX_PLAYERS then
                    set HB_RP = 0
                endif
            endloop
            exitwhen c > bj_MAX_PLAYERS
            set p = Player(HB_RP)
            set j = HB_RP * 64 + HB_RK
            set x = HB_RX1[j]
            set y = HB_RY1[j]
            set dx = HB_RX2[j] - x
            set dy = HB_RY2[j] - y
            set l = RMaxBJ(dx * dx + dy * dy, 1.0)
            call GroupEnumUnitsInRange(HB_G, x + 0.5 * dx, y + 0.5 * dy, 0.5 * SquareRoot(l) + 170.0, null)
            loop
                set u = FirstOfGroup(HB_G)
                exitwhen u == null
                call GroupRemoveUnit(HB_G, u)
                if BZ_Friend(u, p) then
                    set t = RMaxBJ(0.0, RMinBJ(1.0, ((GetUnitX(u) - x) * dx + (GetUnitY(u) - y) * dy) / l))
                    if IsUnitInRangeXY(u, x + t * dx, y + t * dy, @ROADWIDE@) then
                        call HB_OnRoad(u)
                    endif
                endif
            endloop
        endloop
    endif
    call ForGroup(HB_Road, function HB_RoadEach)
    set u = null
    set p = null
endfunction

//---------------------------------------------------------------------------  one look at everything a Highborne player has
function HB_Sweep takes integer i returns nothing
    local real dt = RMinBJ(HB_Now - HB_WS[i], 8.0)
    local integer tier = 0
    local integer halls = 0
    local integer fonts = 0
    local integer n = 0
    local integer t
    local integer k
    local real m
    local unit u
    set HB_WS[i] = HB_Now
    call GroupEnumUnitsOfPlayer(HB_G, Player(i), null)
    loop
        set u = FirstOfGroup(HB_G)
        exitwhen u == null
        call GroupRemoveUnit(HB_G, u)
        if VD_Alive(u) then
            set t = GetUnitTypeId(u)
            if t == 'hB23' then
                if fonts < 60 and HB_Stands(u) then
                    set HB_Fo[fonts] = u
                    set fonts = fonts + 1
                endif
            elseif HB_Hall(t) > 0 then
                if halls < 8 and HB_Stands(u) then
                    if HB_Ha[i * 8 + halls] != u then
                        set HB_WDirty[i] = true
                    endif
                    set HB_Ha[i * 8 + halls] = u
                    set halls = halls + 1
                    set tier = IMaxBJ(tier, HB_Tier(u))
                endif
            elseif n < 300 and not IsUnitIllusion(u) and (t == 'hB14' or HB_Thirst(u, t) > 0.0) then
                set HB_Dr[n] = u
                set n = n + 1
                if t == 'HH03' or t == 'HH04' then
                    call HB_HeroAdd(u)
                endif
            endif
        endif
    endloop
    if halls != HB_HaN[i] or fonts != HB_FoA[i] then
        set HB_WDirty[i] = true
    endif
    set HB_HaN[i] = halls
    set HB_FoA[i] = fonts
    if HB_WDirty[i] then
        set HB_WDirty[i] = false
        call HB_Roads(i, fonts)
    endif
    set HB_WT[i] = tier
    set HB_WM[i] = 0.0
    set HB_WF[i] = 0.0
    if tier == 1 then
        set HB_WM[i] = @CAP1@
        set HB_WF[i] = @FLOW1@
    elseif tier == 2 then
        set HB_WM[i] = @CAP2@
        set HB_WF[i] = @FLOW2@
    elseif tier == 3 then
        set HB_WM[i] = @CAP3@
        set HB_WF[i] = @FLOW3@
    endif
    if tier > 0 then
        set HB_WM[i] = HB_WM[i] + @CAPF@ * HB_FoN[i]
        set HB_WF[i] = HB_WF[i] + @FLOWF@ * HB_FoN[i]
    endif
    // (without a hall the water is lost)
    set HB_W[i] = RMinBJ(HB_W[i], HB_WM[i])
    // who drinks
    set k = 0
    loop
        exitwhen k >= n
        set u = HB_Dr[k]
        if GetUnitTypeId(u) == 'hB14' then
            // (a map where anybody may have one: without a hall it needs no Well)
            if tier == 0 then
                call HB_Still(u, not HB_All)
            elseif HB_W[i] <= 0.0 or (LoadBoolean(HB_HT, GetHandleId(u), 14) and HB_W[i] < 20.0) then
                call HB_Still(u, true)
            else
                call HB_Still(u, false)
                set HB_W[i] = RMaxBJ(0.0, HB_W[i] - @CONSTRUCT@ * dt)
            endif
        elseif tier > 0 then
            set m = GetUnitState(u, UNIT_STATE_MAX_MANA) - GetUnitState(u, UNIT_STATE_MANA)
            set m = RMinBJ(RMinBJ(m, HB_Thirst(u, GetUnitTypeId(u)) * dt), HB_W[i])
            if m > 0.0 then
                call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + m)
                set HB_W[i] = HB_W[i] - m
            endif
        endif
        set HB_Dr[k] = null
        set k = k + 1
    endloop
    set u = null
endfunction

// the next Highborne player
function HB_SweepNext takes nothing returns nothing
    local integer n = 0
    loop
        set HB_Turn = HB_Turn + 1
        if HB_Turn >= bj_MAX_PLAYERS then
            set HB_Turn = 0
        endif
        set n = n + 1
        exitwhen HB_All or HB_Is[HB_Turn] or n >= bj_MAX_PLAYERS
    endloop
    if HB_All or HB_Is[HB_Turn] then
        call HB_Sweep(HB_Turn)
    endif
endfunction

//---------------------------------------------------------------------------  the three treasures (the halls cast them)
// k: 0 the Heart, 1 the Light of Lights, 2 Sharas'dal. True: the treasure of this player may be used now
function HB_May takes unit hall, integer abil, integer k, real cost returns boolean
    local integer i = GetPlayerId(GetOwningPlayer(hall))
    if HB_WRest[i * 4 + k] > HB_Now then
        call HB_Refuse(hall, abil, 0.0, "It still rests: " + I2S(R2I(HB_WRest[i * 4 + k] - HB_Now) + 1) + " seconds.")
        return false
    elseif HB_W[i] < cost then
        call HB_Refuse(hall, abil, 0.0, "The Well holds too little water: " + I2S(R2I(cost)) + " is needed.")
        return false
    endif
    return true
endfunction

// the Heart of Zin-Azshari: for a while spells cost nothing and strike harder
function HB_Heart takes unit hall returns nothing
    local integer i = GetPlayerId(GetOwningPlayer(hall))
    local integer k = 0
    if HB_May(hall, 'ABhz', 0, @HEART_W@) then
        set HB_W[i] = HB_W[i] - @HEART_W@
        set HB_WHeart[i] = HB_Now + @HEART_T@
        set HB_WRest[i * 4] = HB_Now + @HEART_CD@
        loop
            exitwhen k >= HB_HaN[i]
            call HB_BigFx("war3mapImported\\Highborne\\FX_SupernovaPulse.mdl", GetUnitX(HB_Ha[i * 8 + k]), GetUnitY(HB_Ha[i * 8 + k]), 0.7, 2.0)
            call HB_BigFx("war3mapImported\\Highborne\\FX_ManaAura.mdl", GetUnitX(HB_Ha[i * 8 + k]), GetUnitY(HB_Ha[i * 8 + k]), 4.5, @HEART_T@)
            set k = k + 1
        endloop
        call HB_Show(i)
        call HB_Log(GetPlayerName(Player(i)) + ": the Heart of Zin-Azshari burns")
    endif
endfunction

// Light of Lights: the image of the Queen. Who looks at her cannot strike; who turns away is free
function HB_Queen takes unit hall, real x, real y returns nothing
    local integer i = GetPlayerId(GetOwningPlayer(hall))
    if not IsVisibleToPlayer(x, y, Player(i)) then
        call HB_Refuse(hall, 'ABll', 0.0, "The Queen shows herself only where your people can see.")
    elseif HB_QuN < 20 and HB_May(hall, 'ABll', 1, @QUEEN_W@) then
        set HB_W[i] = HB_W[i] - @QUEEN_W@
        set HB_WRest[i * 4 + 1] = HB_Now + @QUEEN_CD@
        set HB_QuP[HB_QuN] = i
        set HB_QuX[HB_QuN] = x
        set HB_QuY[HB_QuN] = y
        set HB_QuT[HB_QuN] = HB_Now + @QUEEN_T@
        set HB_QuH[HB_QuN] = HB_Now + 0.5 * @QUEEN_T@
        set HB_QuE[HB_QuN] = AddSpecialEffect("war3mapImported\\Azshara\\AzsharaHB.mdl", x, y)
        call BlzSetSpecialEffectScale(HB_QuE[HB_QuN], 2.6)
        call BlzSetSpecialEffectAlpha(HB_QuE[HB_QuN], 200)
        call BlzSetSpecialEffectColorByPlayer(HB_QuE[HB_QuN], Player(i))
        call BlzSetSpecialEffectYaw(HB_QuE[HB_QuN], 270.0 * bj_DEGTORAD)
        set HB_QuR[HB_QuN] = AddSpecialEffect("war3mapImported\\Highborne\\FX_ConcordanceAura.mdl", x, y)
        call BlzSetSpecialEffectScale(HB_QuR[HB_QuN], @QUEEN_R@ / 110.0)
        call HB_BigFx("war3mapImported\\Highborne\\FX_SupernovaPulse.mdl", x, y, 0.6, 2.0)
        set HB_QuN = HB_QuN + 1
        call HB_Show(i)
        call HB_Log(GetPlayerName(Player(i)) + ": the Queen shows herself")
    endif
endfunction

// u cannot attack for dur seconds: it stands in awe (HB_HT 15 until, 22 the sign over it)
function HB_Awe takes unit u, real dur, string sign returns nothing
    local integer k = GetHandleId(u)
    call SaveReal(HB_HT, k, 15, RMaxBJ(LoadReal(HB_HT, k, 15), HB_Now + dur))
    if not IsUnitInGroup(u, HB_Awed) then
        call GroupAddUnit(HB_Awed, u)
        call UnitAddAbility(u, 'ABcu')
        call SaveEffectHandle(HB_HT, k, 22, AddSpecialEffectTarget(sign, u, "overhead"))
    endif
endfunction

function HB_AweEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 or not VD_Alive(u) or LoadReal(HB_HT, k, 15) <= HB_Now then
        // (a Construct without water keeps it: HB_Still)
        if not LoadBoolean(HB_HT, k, 14) then
            call UnitRemoveAbility(u, 'ABcu')
        endif
        call DestroyEffect(LoadEffectHandle(HB_HT, k, 22))
        call RemoveSavedHandle(HB_HT, k, 22)
        call RemoveSavedReal(HB_HT, k, 15)
        call GroupRemoveUnit(HB_Awed, u)
    endif
    set u = null
endfunction

function HB_Queens takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer n
    local real a
    local unit u
    loop
        exitwhen i >= HB_QuN
        if HB_Now >= HB_QuT[i] then
            call HB_BigFx("war3mapImported\\Highborne\\FX_WarpInnonloop.mdl", HB_QuX[i], HB_QuY[i], 2.5, 1.5)
            call HB_Vanish(HB_QuE[i], HB_QuX[i], HB_QuY[i])
            call DestroyEffect(HB_QuR[i])
            set HB_QuN = HB_QuN - 1
            set HB_QuP[i] = HB_QuP[HB_QuN]
            set HB_QuX[i] = HB_QuX[HB_QuN]
            set HB_QuY[i] = HB_QuY[HB_QuN]
            set HB_QuT[i] = HB_QuT[HB_QuN]
            set HB_QuH[i] = HB_QuH[HB_QuN]
            set HB_QuE[i] = HB_QuE[HB_QuN]
            set HB_QuR[i] = HB_QuR[HB_QuN]
            set HB_QuE[HB_QuN] = null
            set HB_QuR[HB_QuN] = null
        else
            set n = BZ_Foes(Player(HB_QuP[i]), HB_QuX[i], HB_QuY[i], @QUEEN_R@)
            set k = 0
            loop
                exitwhen k >= n
                set u = BZ_A[k]
                set a = bj_RADTODEG * Atan2(HB_QuY[i] - GetUnitY(u), HB_QuX[i] - GetUnitX(u)) - GetUnitFacing(u)
                if a < -180.0 then
                    set a = a + 360.0
                endif
                if a < -180.0 then
                    set a = a + 360.0
                endif
                if RAbsBJ(a) <= 75.0 and ((IsUnitType(u, UNIT_TYPE_HERO) and HB_Now < HB_QuH[i]) or (not IsUnitType(u, UNIT_TYPE_HERO) and GetUnitLevel(u) <= 10)) then
                    call HB_Awe(u, 0.3, "Abilities\\Spells\\Other\\Silence\\SilenceTarget.mdl")
                endif
                set k = k + 1
            endloop
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---- Sharas'dal, the Scepter of Tides: a sea giant in chains, held by four casters
function HB_IsCaster takes unit u returns boolean
    return GetUnitTypeId(u) == 'hB05' or GetUnitTypeId(u) == 'hB06'
endfunction

function HB_IsHolder takes integer i, unit u returns boolean
    return HB_GiU[i] != null and (HB_GiH[i * 4] == u or HB_GiH[i * 4 + 1] == u or HB_GiH[i * 4 + 2] == u or HB_GiH[i * 4 + 3] == u)
endfunction

// the caster of player i nearest to (x, y) within r who can still take a chain
function HB_NextHolder takes integer i, real x, real y, real r returns unit
    local unit u
    local real d
    local real bd = r * r
    set bj_lastCreatedUnit = null
    call GroupEnumUnitsInRange(HB_G2, x, y, r, null)
    loop
        set u = FirstOfGroup(HB_G2)
        exitwhen u == null
        call GroupRemoveUnit(HB_G2, u)
        if GetOwningPlayer(u) == Player(i) and HB_IsCaster(u) and VD_Alive(u) and not IsUnitIllusion(u) and not HB_IsHolder(i, u) and GetUnitCurrentOrder(u) != HB_OrdDome and LoadReal(HB_HT, GetHandleId(u), 17) <= HB_Now then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < bd then
                set bd = d
                set bj_lastCreatedUnit = u
            endif
        endif
    endloop
    return bj_lastCreatedUnit
endfunction

function HB_Chain takes integer i, integer k, unit u returns nothing
    local unit g = HB_GiU[i]
    set HB_GiH[i * 4 + k] = u
    set HB_GiS[i * 4 + k] = HB_Now
    call UnitAddAbility(u, 'ABch')
    call IssueImmediateOrderById(u, HB_OrdHold)
    set HB_GiL[i * 4 + k] = AddLightningEx("LEAS", true, GetUnitX(u), GetUnitY(u), VD_Z(GetUnitX(u), GetUnitY(u)) + 70.0, GetUnitX(g), GetUnitY(g), VD_Z(GetUnitX(g), GetUnitY(g)) + 150.0)
    call SetLightningColor(HB_GiL[i * 4 + k], 0.5, 0.8, 1.0, 1.0)
    set g = null
endfunction

function HB_Unchain takes integer i, integer k returns nothing
    local unit u = HB_GiH[i * 4 + k]
    if u != null then
        if VD_Alive(u) and GetUnitCurrentOrder(u) == HB_OrdHold then
            call IssueImmediateOrderById(u, VD_OrdStop)
        endif
        call UnitRemoveAbility(u, 'ABch')
        call DestroyLightning(HB_GiL[i * 4 + k])
        set HB_GiL[i * 4 + k] = null
        set HB_GiH[i * 4 + k] = null
    endif
    set u = null
endfunction

function HB_UnchainAll takes integer i returns nothing
    call HB_Unchain(i, 0)
    call HB_Unchain(i, 1)
    call HB_Unchain(i, 2)
    call HB_Unchain(i, 3)
endfunction

// back into the sea
function HB_GiantGoes takes integer i returns nothing
    local unit g = HB_GiU[i]
    call HB_UnchainAll(i)
    if VD_Alive(g) then
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Naga\\NagaDeath\\NagaDeath.mdl", GetUnitX(g), GetUnitY(g)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\CrushingWave\\CrushingWaveDamage.mdl", GetUnitX(g), GetUnitY(g)))
        call RemoveUnit(g)
    endif
    set HB_GiU[i] = null
    set HB_GiW[i] = 0.0
    set HB_GiN = HB_GiN - 1
    if HB_GiN <= 0 then
        call PauseTimer(HB_GiClock)
    endif
    set g = null
endfunction

// the chains follow the giant
function HB_ChainsMove takes nothing returns nothing
    local integer i = 0
    local integer k
    local real x
    local real y
    local real z
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if HB_GiU[i] != null and HB_GiW[i] <= 0.0 then
            set x = GetUnitX(HB_GiU[i])
            set y = GetUnitY(HB_GiU[i])
            set z = VD_Z(x, y) + 150.0
            set k = i * 4
            loop
                exitwhen k > i * 4 + 3
                if HB_GiL[k] != null then
                    call MoveLightningEx(HB_GiL[k], true, GetUnitX(HB_GiH[k]), GetUnitY(HB_GiH[k]), VD_Z(GetUnitX(HB_GiH[k]), GetUnitY(HB_GiH[k])) + 70.0, x, y, z)
                endif
                set k = k + 1
            endloop
        endif
        set i = i + 1
    endloop
endfunction

function HB_Scepter takes unit hall, real x, real y returns nothing
    local integer i = GetPlayerId(GetOwningPlayer(hall))
    local integer k = 0
    local string s = " are there now."
    local unit u
    if HB_GiU[i] != null then
        call HB_Refuse(hall, 'ABsd', 0.0, "Sharas'dal binds one giant at a time.")
        return
    elseif not HB_May(hall, 'ABsd', 2, @GIANT_W@) then
        return
    endif
    // are there four to hold the chains? (where they stand the player sees the place as well)
    set HB_GiU[i] = hall
    set k = 0
    loop
        exitwhen k > 3
        set u = HB_NextHolder(i, x, y, @GIANT_R@)
        exitwhen u == null
        set HB_GiH[i * 4 + k] = u
        set k = k + 1
    endloop
    if k < 4 then
        if k == 1 then
            set s = " is there now."
        endif
        set s = "Sharas'dal needs four of your Arcanists or Sorceresses inside the circle of 900 to hold the chains: " + I2S(k) + s
        loop
            exitwhen k < 0
            set HB_GiH[i * 4 + k] = null
            set k = k - 1
        endloop
        set HB_GiU[i] = null
        call HB_Refuse(hall, 'ABsd', 0.0, s)
        return
    endif
    set HB_W[i] = HB_W[i] - @GIANT_W@
    set HB_WRest[i * 4 + 2] = HB_Now + @GIANT_CD@
    set HB_GiU[i] = CreateUnit(Player(i), 'hB16', x, y, 270.0)
    call UnitAddType(HB_GiU[i], UNIT_TYPE_SUMMONED)
    set HB_GiT[i] = HB_Now + @GIANT_T@
    set HB_GiW[i] = 0.0
    set HB_GiN = HB_GiN + 1
    call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Naga\\NagaDeath\\NagaDeath.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\CrushingWave\\CrushingWaveDamage.mdl", x, y))
    set k = 0
    loop
        exitwhen k > 3
        call HB_Chain(i, k, HB_GiH[i * 4 + k])
        set k = k + 1
    endloop
    call TimerStart(HB_GiClock, 0.05, true, function HB_ChainsMove)
    call HB_Show(i)
    call HB_Log(GetPlayerName(Player(i)) + ": a sea giant walks in the chains of Sharas'dal")
    set u = null
endfunction

function HB_Giants takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer j
    local boolean broken
    local real x
    local real y
    local unit g
    local unit u
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set g = HB_GiU[i]
        if g != null then
            if not VD_Alive(g) or HB_Now >= HB_GiT[i] then
                call HB_GiantGoes(i)
            elseif HB_GiW[i] <= 0.0 then
                set HB_W[i] = HB_W[i] - 0.25 * @GIANT_F@
                if HB_W[i] <= 0.0 then
                    set HB_W[i] = 0.0
                    call VD_Say(Player(i), "The Well is dry - the giant goes back to the sea.")
                    call HB_GiantGoes(i)
                else
                    set broken = false
                    set x = 0.0
                    set y = 0.0
                    set k = 0
                    loop
                        exitwhen k > 3 or broken
                        set j = i * 4 + k
                        set u = HB_GiH[j]
                        if not VD_Alive(u) or (HB_Now > HB_GiS[j] + 0.6 and GetUnitCurrentOrder(u) != HB_OrdHold) then
                            // another caster near takes the chain (not this one again, if it was sent away)
                            call HB_Log(GetPlayerName(Player(i)) + ": a chain is let go by " + GetUnitName(u) + ", order " + I2S(GetUnitCurrentOrder(u)))
                            call HB_Unchain(i, k)
                            if VD_Alive(u) then
                                call SaveReal(HB_HT, GetHandleId(u), 17, HB_Now + 10.0)
                            endif
                            set u = HB_NextHolder(i, GetUnitX(g), GetUnitY(g), @GIANT_R@ + 100.0)
                            if u == null then
                                set broken = true
                            else
                                call HB_Chain(i, k, u)
                            endif
                        endif
                        if u != null then
                            set x = x + 0.25 * GetUnitX(u)
                            set y = y + 0.25 * GetUnitY(u)
                        endif
                        set k = k + 1
                    endloop
                    if broken then
                        call HB_UnchainAll(i)
                        set HB_GiW[i] = HB_Now
                        set HB_GiT[i] = HB_Now + @GIANT_WILD@
                        call SetUnitOwner(g, Player(PLAYER_NEUTRAL_AGGRESSIVE), true)
                        call RemoveGuardPosition(g)
                        call IssuePointOrder(g, "attack", GetUnitX(HB_Ha[i * 8]), GetUnitY(HB_Ha[i * 8]))
                        call HB_BigFx("war3mapImported\\Highborne\\FX_SupernovaPulse.mdl", GetUnitX(g), GetUnitY(g), 0.5, 2.0)
                        call VD_Say(Player(i), "The chains of Sharas'dal are broken: the giant turns on everyone!")
                        call HB_Log(GetPlayerName(Player(i)) + ": the chains are broken, the giant is wild")
                    elseif not IsUnitInRangeXY(g, x, y, @GIANT_R@ + 100.0) then
                        // the chains are taut
                        call IssuePointOrder(g, "move", x, y)
                    endif
                endif
            endif
        endif
        set i = i + 1
    endloop
    set g = null
    set u = null
endfunction

//---------------------------------------------------------------------------  the Dome of Eternity: three Arcanists channel together
function HB_Domes takes nothing returns nothing
    local integer i = 0
    local integer j
    local integer n
    local integer p
    local real x
    local real y
    loop
        exitwhen i >= HB_ChN
        if not VD_Alive(HB_ChU[i]) or (HB_Now > HB_ChT[i] + 0.4 and GetUnitCurrentOrder(HB_ChU[i]) != HB_OrdDome) then
            set HB_ChN = HB_ChN - 1
            set HB_ChU[i] = HB_ChU[HB_ChN]
            set HB_ChT[i] = HB_ChT[HB_ChN]
            set HB_ChU[HB_ChN] = null
        else
            set HB_ChD[i] = false
            set i = i + 1
        endif
    endloop
    // the domes that stand
    set i = 0
    loop
        exitwhen i >= HB_DoN
        set n = 0
        set j = 0
        loop
            exitwhen j >= HB_ChN
            if GetOwningPlayer(HB_ChU[j]) == Player(HB_DoP[i]) and IsUnitInRangeXY(HB_ChU[j], HB_DoX[i], HB_DoY[i], 520.0) then
                set HB_ChD[j] = true
                set n = n + 1
            endif
            set j = j + 1
        endloop
        if n < 3 or HB_W[HB_DoP[i]] <= 0.0 then
            if n >= 3 then
                call VD_Say(Player(HB_DoP[i]), "The Well is dry - the dome falls.")
            endif
            call DestroyEffect(HB_DoE[i])
            set HB_DoN = HB_DoN - 1
            set HB_DoP[i] = HB_DoP[HB_DoN]
            set HB_DoX[i] = HB_DoX[HB_DoN]
            set HB_DoY[i] = HB_DoY[HB_DoN]
            set HB_DoE[i] = HB_DoE[HB_DoN]
            set HB_DoE[HB_DoN] = null
        else
            set i = i + 1
        endif
    endloop
    // new ones
    set i = 0
    loop
        exitwhen i >= HB_ChN
        if not HB_ChD[i] and HB_DoN < 24 then
            set p = GetPlayerId(GetOwningPlayer(HB_ChU[i]))
            set n = 0
            set x = 0.0
            set y = 0.0
            set j = 0
            loop
                exitwhen j >= HB_ChN
                if not HB_ChD[j] and GetOwningPlayer(HB_ChU[j]) == Player(p) and IsUnitInRange(HB_ChU[j], HB_ChU[i], 500.0) then
                    set n = n + 1
                    set x = x + GetUnitX(HB_ChU[j])
                    set y = y + GetUnitY(HB_ChU[j])
                endif
                set j = j + 1
            endloop
            if n >= 3 and HB_W[p] >= 20.0 then
                set HB_DoP[HB_DoN] = p
                set HB_DoX[HB_DoN] = x / n
                set HB_DoY[HB_DoN] = y / n
                set HB_DoE[HB_DoN] = AddSpecialEffect("war3mapImported\\Naga\\EnergyShield.mdl", x / n, y / n)
                call BlzSetSpecialEffectScale(HB_DoE[HB_DoN], @DOME_R@ / 97.0)
                call BlzSetSpecialEffectColor(HB_DoE[HB_DoN], 190, 160, 255)
                set HB_DoN = HB_DoN + 1
                set j = 0
                loop
                    exitwhen j >= HB_ChN
                    if GetOwningPlayer(HB_ChU[j]) == Player(p) and IsUnitInRangeXY(HB_ChU[j], x / n, y / n, 520.0) then
                        set HB_ChD[j] = true
                    endif
                    set j = j + 1
                endloop
                call HB_Log(GetPlayerName(Player(p)) + ": a dome rises")
            elseif HB_Now > HB_ChT[i] + 1.5 then
                call IssueImmediateOrderById(HB_ChU[i], VD_OrdStop)
                if HB_Now > HB_WSay[p + 32] then
                    set HB_WSay[p + 32] = HB_Now + 5.0
                    call VD_Err(Player(p), "The Dome of Eternity needs three Arcanists channeling within 500 of each other, and water in the Well.")
                endif
            endif
        endif
        set i = i + 1
    endloop
endfunction

// what a dome lets through of a blow d of s against v: nothing from outside, as long as there is water
function HB_Cover takes unit s, unit v, real d returns real
    local integer k = 0
    local integer p
    loop
        exitwhen k >= HB_DoN
        set p = HB_DoP[k]
        if IsUnitInRangeXY(v, HB_DoX[k], HB_DoY[k], @DOME_R@) and IsUnitAlly(v, Player(p)) and IsUnitEnemy(s, Player(p)) and not IsUnitInRangeXY(s, HB_DoX[k], HB_DoY[k], @DOME_R@ + 40.0) then
            if HB_W[p] * @DOME_W@ >= d then
                set HB_W[p] = HB_W[p] - d / @DOME_W@
                return 0.0
            endif
            set d = d - HB_W[p] * @DOME_W@
            set HB_W[p] = 0.0
            return d
        endif
        set k = k + 1
    endloop
    return d
endfunction

//---------------------------------------------------------------------------  the runes of Nar'thalas (Sorceress)
function HB_Runes takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer n
    loop
        exitwhen i >= HB_ZoN
        if HB_Now >= HB_ZoT[i] then
            set HB_ZoN = HB_ZoN - 1
            set HB_ZoP[i] = HB_ZoP[HB_ZoN]
            set HB_ZoX[i] = HB_ZoX[HB_ZoN]
            set HB_ZoY[i] = HB_ZoY[HB_ZoN]
            set HB_ZoT[i] = HB_ZoT[HB_ZoN]
        else
            set n = BZ_Foes(Player(HB_ZoP[i]), HB_ZoX[i], HB_ZoY[i], @WEIGHT_R@)
            set k = 0
            loop
                exitwhen k >= n
                call BZ_Slow(BZ_A[k], 2, 0.6)
                set k = k + 1
            endloop
            set i = i + 1
        endif
    endloop
endfunction

// HB_HT 16: number in the list of marked friends + 1
function HB_ReDrop takes integer i returns nothing
    call RemoveSavedInteger(HB_HT, GetHandleId(HB_ReU[i]), 16)
    call DestroyEffect(HB_ReE[i])
    call DestroyEffect(HB_ReG[i])
    set HB_ReN = HB_ReN - 1
    if i < HB_ReN then
        set HB_ReU[i] = HB_ReU[HB_ReN]
        set HB_ReT[i] = HB_ReT[HB_ReN]
        set HB_ReX[i] = HB_ReX[HB_ReN]
        set HB_ReY[i] = HB_ReY[HB_ReN]
        set HB_ReE[i] = HB_ReE[HB_ReN]
        set HB_ReG[i] = HB_ReG[HB_ReN]
        call SaveInteger(HB_HT, GetHandleId(HB_ReU[i]), 16, i + 1)
    endif
    set HB_ReU[HB_ReN] = null
    set HB_ReE[HB_ReN] = null
    set HB_ReG[HB_ReN] = null
endfunction

function HB_ReMark takes unit u returns nothing
    local integer i = LoadInteger(HB_HT, GetHandleId(u), 16) - 1
    if i >= 0 then
        call HB_ReDrop(i)
    endif
    if HB_ReN < 200 then
        set HB_ReU[HB_ReN] = u
        set HB_ReT[HB_ReN] = HB_Now + @RETURN_T@
        set HB_ReX[HB_ReN] = GetUnitX(u)
        set HB_ReY[HB_ReN] = GetUnitY(u)
        set HB_ReE[HB_ReN] = AddSpecialEffectTarget("war3mapImported\\Highborne\\FX_FocusingBand.mdl", u, "origin")
        set HB_ReG[HB_ReN] = AddSpecialEffect("war3mapImported\\Highborne\\FX_ConcordanceAura.mdl", GetUnitX(u), GetUnitY(u))
        call BlzSetSpecialEffectScale(HB_ReG[HB_ReN], 0.9)
        set HB_ReN = HB_ReN + 1
        call SaveInteger(HB_HT, GetHandleId(u), 16, HB_ReN)
    endif
endfunction

function HB_ReEach takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_ReN
        if HB_Now >= HB_ReT[i] or not VD_Alive(HB_ReU[i]) then
            call HB_ReDrop(i)
        else
            set i = i + 1
        endif
    endloop
endfunction

// the marked one would fall: the rune calls it back (heroes are not mended)
function HB_Recall takes integer i returns nothing
    local unit u = HB_ReU[i]
    call HB_TimedFx("war3mapImported\\Highborne\\FX_BlinkBlueTarget.mdl", GetUnitX(u), GetUnitY(u), 2.0)
    call SetUnitPosition(u, HB_ReX[i], HB_ReY[i])
    call HB_TimedFx("war3mapImported\\Highborne\\FX_WarpInnonloop.mdl", GetUnitX(u), GetUnitY(u), 1.5)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        call SetWidgetLife(u, RMaxBJ(GetWidgetLife(u), 0.4 * GetUnitState(u, UNIT_STATE_MAX_LIFE)))
    endif
    call IssueImmediateOrderById(u, VD_OrdStop)
    call HB_ReDrop(i)
    call HB_Log(GetUnitName(u) + " was called back by its rune")
    set u = null
endfunction

// Rune of Echo: a dummy uses the wand of illusions on the friend
function HB_Echo takes unit c, unit t returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), 'h0I0', GetUnitX(t), GetUnitY(t), GetUnitFacing(t))
    call UnitAddAbility(d, 'ABei')
    if not IssueTargetOrderById(d, 852274, t) then
        call HB_Log("Rune of Echo: the order was refused for " + GetUnitName(t))
    endif
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    set d = null
endfunction

//@@HB_HEROES@@

//---------------------------------------------------------------------------  blows
// does v show its back to s?
function HB_Behind takes unit s, unit v returns boolean
    local real a = bj_RADTODEG * Atan2(GetUnitY(v) - GetUnitY(s), GetUnitX(v) - GetUnitX(s)) - GetUnitFacing(v)
    if a < -180.0 then
        set a = a + 360.0
    endif
    if a < -180.0 then
        set a = a + 360.0
    endif
    return RAbsBJ(a) <= 70.0
endfunction

// a blow of the Highborne: what each kind does besides
function HB_Blow takes unit s, unit v, integer t, integer i, real d returns real
    local boolean unitary = not IsUnitType(v, UNIT_TYPE_STRUCTURE)
    local real m
    local integer n
    local integer k
    if t == 'hB03' then
        // Archer: the arrow drinks from the Well
        if HB_WG[i] > 0 and HB_Take(i, @ARROW_W@) then
            return d * @ARROW@
        endif
    elseif t == 'hB04' and unitary then
        // Spellbreaker: takes the magic off its foe and its mana, both go into the Well
        if UnitCountBuffsEx(v, true, false, true, false, false, false, false) > 0 then
            call UnitRemoveBuffsEx(v, true, false, true, false, false, false, false)
            call HB_Give(i, @DISPEL@)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Feedback\\SpellBreakerAttack.mdl", v, "origin"))
        endif
        // (the bar of a beast of the Void is its food)
        if VD_Beast(v) < 0 then
            set m = @STEAL@
            if GetPlayerTechCount(Player(i), 'RB13', true) > 0 then
                set m = @STEAL2@
            endif
            if IsUnitType(v, UNIT_TYPE_HERO) then
                set m = 0.5 * m
            endif
            set m = RMinBJ(m, GetUnitState(v, UNIT_STATE_MANA))
            if m > 0.0 then
                call SetUnitState(v, UNIT_STATE_MANA, GetUnitState(v, UNIT_STATE_MANA) - m)
                call HB_Give(i, m)
                if GetPlayerTechCount(Player(i), 'RB13', true) > 0 then
                    return d + m
                endif
            endif
        endif
    elseif t == 'hB07' and unitary then
        // Nightsaber Rider: runs down those who show their back
        if HB_Behind(s, v) then
            call DestroyEffect(AddSpecialEffectTarget("war3mapImported\\Highborne\\FX_ReapersClawsBlue.mdl", v, "chest"))
            return d * @RUNDOWN@
        endif
    elseif t == 'hB11' and unitary and VD_Beast(v) < 0 then
        // Arcane Wyrm: the mana of its foe bursts
        set m = RMinBJ(@BURST@ * GetUnitState(v, UNIT_STATE_MANA), @BURST_MAX@)
        if m >= 5.0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", GetUnitX(v), GetUnitY(v)))
            set n = BZ_Foes(GetOwningPlayer(s), GetUnitX(v), GetUnitY(v), 200.0)
            set k = 0
            loop
                exitwhen k >= n
                call BZ_Hurt(s, BZ_A[k], m)
                set k = k + 1
            endloop
        endif
    endif
    return d
endfunction

// Palace Guards take half of what strikes a caster beside them
function HB_Keep takes unit s, unit v, real d returns real
    local player p = GetOwningPlayer(v)
    local unit best = null
    local unit u
    local real bd = 1000000.0
    local real r
    local boolean b
    if GetPlayerTechCount(p, 'RB12', true) > 0 then
        call GroupEnumUnitsInRange(HB_G2, GetUnitX(v), GetUnitY(v), @KEEP_R@, null)
        loop
            set u = FirstOfGroup(HB_G2)
            exitwhen u == null
            call GroupRemoveUnit(HB_G2, u)
            if GetUnitTypeId(u) == 'hB02' and VD_Alive(u) and GetOwningPlayer(u) == p and u != s then
                set r = (GetUnitX(u) - GetUnitX(v)) * (GetUnitX(u) - GetUnitX(v)) + (GetUnitY(u) - GetUnitY(v)) * (GetUnitY(u) - GetUnitY(v))
                if r < bd then
                    set bd = r
                    set best = u
                endif
            endif
        endloop
        if best != null then
            set d = 0.5 * d
            // (before the other wound: afterwards the game no longer knows this one)
            call BlzSetEventDamage(d)
            set b = BZ_Busy
            set HB_Busy = true
            set BZ_Busy = true
            call UnitDamageTarget(s, best, d, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            set BZ_Busy = b
            set HB_Busy = false
            set best = null
        endif
    endif
    set p = null
    return d
endfunction

function HB_OnDamage takes nothing returns boolean
    local real d = GetEventDamage()
    local real x = d
    local unit s
    local unit v
    local integer i
    local integer t
    if HB_Busy or d <= 0.0 then
        return false
    endif
    set s = GetEventDamageSource()
    set v = GetTriggerUnit()
    if s != null then
        set i = GetPlayerId(GetOwningPlayer(s))
        set t = GetUnitTypeId(s)
        if BlzGetEventAttackType() == ATTACK_TYPE_NORMAL then
            // a spell: harder while the Heart burns
            if HB_WHeart[i] > HB_Now then
                set x = x * @HEART@
            endif
        elseif not BZ_Busy then
            if GetUnitTypeId(v) == 'HH02' and not IsUnitIllusion(v) then
                set x = HB_Splendour(s, v, x)
            endif
            if x > 0.0 and IsUnitEnemy(v, GetOwningPlayer(s)) and not IsUnitIllusion(s) then
                if t >= 'hB03' and t <= 'hB11' then
                    set x = HB_Blow(s, v, t, i, x)
                elseif t >= 'HH01' and t <= 'HH04' then
                    set x = HB_HeroBlow(s, v, t, x)
                endif
            endif
        endif
        if HB_DoN > 0 then
            set x = HB_Cover(s, v, x)
        endif
    endif
    if x > 0.0 then
        set t = GetUnitTypeId(v)
        if s != null and (t == 'hB05' or t == 'hB06') then
            set x = HB_Keep(s, v, x)
        elseif t == 'hB09' and not IsUnitIllusion(v) then
            // the Queen's Champion: the Well takes half
            if HB_Take(GetPlayerId(GetOwningPlayer(v)), 0.5 * x / @CHAMPION@) then
                set x = 0.5 * x
            endif
        endif
        if HB_HrN > 0 then
            set x = HB_Shielded(v, x)
        endif
        if HB_ReN > 0 then
            set i = LoadInteger(HB_HT, GetHandleId(v), 16) - 1
            if i >= 0 and GetWidgetLife(v) - x < 0.25 * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                set x = 0.0
                call HB_Recall(i)
            endif
        endif
    endif
    if x != d then
        call BlzSetEventDamage(x)
    endif
    set s = null
    set v = null
    return false
endfunction

//---------------------------------------------------------------------------  the spells of the units and halls
// a dispel: every unit in it that carried magic the caster wanted gone gives water
function HB_Gather takes unit c, real x, real y returns nothing
    local player p = GetOwningPlayer(c)
    local integer n = 0
    local boolean foe
    local unit u
    call GroupEnumUnitsInRange(HB_G2, x, y, 200.0, null)
    loop
        set u = FirstOfGroup(HB_G2)
        exitwhen u == null
        call GroupRemoveUnit(HB_G2, u)
        if VD_Alive(u) then
            set foe = IsUnitEnemy(u, p)
            if UnitCountBuffsEx(u, foe, not foe, true, false, false, false, false) > 0 then
                set n = n + 1
            endif
        endif
    endloop
    if n > 0 then
        call HB_Give(GetPlayerId(p), @DISPEL@ * n)
        call HB_Tag(c, "+" + I2S(R2I(@DISPEL@) * n), 0.022)
    endif
    set p = null
endfunction

// true: it was one of these
function HB_UnitSpell takes integer id returns boolean
    local unit c
    local integer i
    if id != 'ABhz' and id != 'ABll' and id != 'ABsd' and id != 'ABad' and id != 'ABdm' and id != 'ABrw' and id != 'ABre' and id != 'ABrr' then
        return false
    endif
    set c = GetTriggerUnit()
    if id == 'ABhz' then
        call HB_Heart(c)
    elseif id == 'ABll' then
        call HB_Queen(c, GetSpellTargetX(), GetSpellTargetY())
    elseif id == 'ABsd' then
        call HB_Scepter(c, GetSpellTargetX(), GetSpellTargetY())
    elseif id == 'ABad' then
        call HB_Gather(c, GetSpellTargetX(), GetSpellTargetY())
    elseif id == 'ABdm' then
        if HB_ChN < 200 then
            set HB_ChU[HB_ChN] = c
            set HB_ChT[HB_ChN] = HB_Now
            set HB_ChD[HB_ChN] = false
            set HB_ChN = HB_ChN + 1
        endif
    elseif id == 'ABrw' then
        if HB_ZoN < 200 then
            set HB_ZoP[HB_ZoN] = GetPlayerId(GetOwningPlayer(c))
            set HB_ZoX[HB_ZoN] = GetSpellTargetX()
            set HB_ZoY[HB_ZoN] = GetSpellTargetY()
            set HB_ZoT[HB_ZoN] = HB_Now + @WEIGHT_T@
            set HB_ZoN = HB_ZoN + 1
            call HB_BigFx("war3mapImported\\Highborne\\FX_ConcordanceAura.mdl", GetSpellTargetX(), GetSpellTargetY(), @WEIGHT_R@ / 110.0, @WEIGHT_T@)
        endif
    elseif id == 'ABre' then
        call HB_Echo(c, GetSpellTargetUnit())
    else
        call HB_ReMark(GetSpellTargetUnit())
    endif
    set c = null
    return true
endfunction

// while the Heart burns the mana of every spell comes back
function HB_Free takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    local integer m
    if HB_WHeart[GetPlayerId(GetOwningPlayer(c))] > HB_Now and not IsUnitType(c, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(c, id) > 0 then
        set m = BlzGetUnitAbilityManaCost(c, id, GetUnitAbilityLevel(c, id) - 1)
        if m > 0 then
            call HB_Later(c, id, I2R(m), false)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------------------  the clock of the Well: four times a second
function HB_WellTick takes nothing returns nothing
    local integer i = 0
    call ExecuteFunc("HB_SweepNext")
    call ExecuteFunc("HB_Walk")
    if HB_QuN > 0 then
        call ExecuteFunc("HB_Queens")
    endif
    call ForGroup(HB_Awed, function HB_AweEach)
    if HB_GiN > 0 then
        call ExecuteFunc("HB_Giants")
    endif
    if HB_ChN > 0 or HB_DoN > 0 then
        call ExecuteFunc("HB_Domes")
    endif
    if HB_ZoN > 0 then
        call ExecuteFunc("HB_Runes")
    endif
    if HB_ReN > 0 then
        call HB_ReEach()
    endif
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if HB_HaN[i] > 0 then
            set HB_W[i] = RMinBJ(HB_W[i] + 0.25 * HB_WF[i], HB_WM[i])
            call HB_Show(i)
        else
            set HB_WG[i] = 0
        endif
        set i = i + 1
    endloop
    loop
        exitwhen HB_CdN == 0
        set HB_CdN = HB_CdN - 1
        if HB_CdC[HB_CdN] then
            call BlzEndUnitAbilityCooldown(HB_CdU[HB_CdN], HB_CdA[HB_CdN])
        endif
        if HB_CdM[HB_CdN] > 0.0 and VD_Alive(HB_CdU[HB_CdN]) then
            call SetUnitState(HB_CdU[HB_CdN], UNIT_STATE_MANA, GetUnitState(HB_CdU[HB_CdN], UNIT_STATE_MANA) + HB_CdM[HB_CdN])
        endif
        set HB_CdU[HB_CdN] = null
    endloop
    set i = 0
    loop
        exitwhen i >= HB_LiN
        if HB_Now >= HB_LiT[i] then
            call DestroyLightning(HB_LiL[i])
            set HB_LiN = HB_LiN - 1
            set HB_LiL[i] = HB_LiL[HB_LiN]
            set HB_LiT[i] = HB_LiT[HB_LiN]
            set HB_LiL[HB_LiN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  buildings rise and fall
function HB_OnBuilt takes nothing returns boolean
    local eventid e = GetTriggerEventId()
    local unit u = GetTriggerUnit()
    local integer t = GetUnitTypeId(u)
    if t == 'hB23' or HB_Hall(t) > 0 then
        if e == EVENT_PLAYER_UNIT_CONSTRUCT_START then
            call SaveBoolean(HB_HT, GetHandleId(u), 10, true)
        elseif e == EVENT_PLAYER_UNIT_UPGRADE_START then
            call SaveBoolean(HB_HT, GetHandleId(u), 18, true)
        else
            call RemoveSavedBoolean(HB_HT, GetHandleId(u), 10)
            call RemoveSavedBoolean(HB_HT, GetHandleId(u), 18)
            set HB_WDirty[GetPlayerId(GetOwningPlayer(u))] = true
        endif
    endif
    set e = null
    set u = null
    return false
endfunction

function HB_OnDeath takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local integer t = GetUnitTypeId(u)
    if t == 'hB23' or HB_Hall(t) > 0 then
        if LoadLightningHandle(HB_HT, GetHandleId(u), 11) != null then
            call HB_Road1(u, null)
        endif
        call FlushChildHashtable(HB_HT, GetHandleId(u))
        set HB_WDirty[GetPlayerId(GetOwningPlayer(u))] = true
    elseif t == 'hB14' then
        call HB_Still(u, false)
    elseif t == 'HH03' then
        call HB_EmberOut(u)
    elseif t == 'HH04' then
        call HB_FistsOut(u)
    endif
    set u = null
    return false
endfunction

//---------------------------------------------------------------------------  spells
function HB_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    if HB_On then
        call HB_Free()
        // (first what the others make of the spell: Felo'melorn, the sun it becomes)
        if HB_HrN + HB_SuN > 0 then
            call HB_CastNear(GetTriggerUnit())
        endif
        if not HB_UnitSpell(id) then
            call HB_HeroSpell(id)
        endif
    endif
    return false
endfunction

// somebody plays the Highborne: the Well flows
function HB_Go takes nothing returns nothing
    local trigger t
    if HB_On then
        return
    endif
    set HB_On = true
    set HB_OrdHold = OrderId("@HOLD@")
    set HB_OrdDome = OrderId("@DOME@")
    set HB_OrdFists = OrderId("@FISTS@")
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t, Condition(function HB_OnDamage))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_CANCEL)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_CANCEL)
    call TriggerAddCondition(t, Condition(function HB_OnBuilt))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(t, Condition(function HB_OnDeath))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CHANNEL)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CAST)
    call TriggerAddCondition(t, Condition(function HB_OnCast))
    call TimerStart(CreateTimer(), 0.1, true, function HB_HeroTick)
    set t = null
endfunction

// the same where Highborne units come from anywhere (sandbox, test map)
function HB_GoAll takes nothing returns nothing
    set HB_All = true
    call HB_Go()
endfunction

function HB_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function HB_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddCondition(t, Condition(function HB_OnLearn))
    call TimerStart(CreateTimer(), 0.25, true, function HB_Tick)
    set t = null
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if HB_Is[i] then
            call HB_Go()
        endif
        set i = i + 1
    endloop
endfunction
