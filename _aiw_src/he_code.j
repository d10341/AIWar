//===========================================================================
//  The High Elves (he_data.py, he_code.j): a ninth race picked in the lobby with Handicap 50%
//  Their units, spells and ways to fight follow the map "Playable Nerubian - High Elf - Naga Races"; the script is new.
//  * HE_Detect (start of the melee init): a player (human or computer) with handicap 50% is a High Elf; the handicap goes
//    back to 100%. HE_StartAll: Hall of the Sun, 5 Artisans at the nearest mine. Nothing else of this file runs in a game
//    without them (HE_Go)
//  * BLESSING OF THE SUN: by day, near a source of light, or under Carry the Light an elf has AZsn (hit points here in
//    HE_SetLit, less damage in HE_OnDamage) and may use Light Meld; otherwise it has AZsd. Each elf is looked at about once
//    a second (HE_ElfStep), more seldom when there are very many
//  * LIGHT: Captive Suns, Sunstones, and - with the research Stored Sunlight - golems and Sun Fury Towers. By night each of
//    them marks the elves near it once a second (HE_LightStep, HE_Shine) and shows its light on the ground; so does a Sun Ray
//  * SUN FURY TOWERS hit harder while they are charged: by day, or always with Stored Sunlight (AZsf / AZsy)
//  * the spells of the heroes that need script: HE_OnSpell; places (HE_Zone: Fire Wall, Sun Ray), blows (HE_OnDamage)
//  * the melee rules count a Hall of the Sun as a town hall (vd_code.j VDM_HallFilter / VDM_KeyCount)
//  What is stored for a unit (HE_HT, its handle id): 1 its number in its list + 1, 2 the hit points the sun gave it, 3 stands
//  in the light until, 4 when its Mantle of Flame may answer again, 5 when its next ring of frost comes, 8 under construction
//  Helpers of the Naga and the Nerubians (before this): NG_Push, NG_Wave, NB_Cast. Globals: he_globals.j. Log: VD_Log.
//===========================================================================

function HE_Log takes string s returns nothing
    call VD_Log("HE: " + s)
endfunction

function HE_Say takes player p, string s returns nothing
    if GetLocalPlayer() == p then
        call DisplayTimedTextToPlayer(p, 0.0, 0.0, 6.0, "|cffffd870" + s + "|r")
    endif
endfunction

function HE_Detect takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set HE_Is[i] = false
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and (GetPlayerController(p) == MAP_CONTROL_USER or GetPlayerController(p) == MAP_CONTROL_COMPUTER) then
            if GetPlayerHandicap(p) > 0.45 and GetPlayerHandicap(p) < 0.55 then
                set HE_Is[i] = true
                call SetPlayerHandicap(p, 1.0)
                call HE_Log(GetPlayerName(p) + " plays the High Elves")
            endif
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

// whom the sun blesses: the elves, not their golems, wyrms and hawks
function HE_Elf takes integer t returns boolean
    return (t >= 'hE01' and t <= 'hE08') or (t >= 'hE10' and t <= 'hE13') or (t >= 'HZ01' and t <= 'HZ04')
endfunction

// what can give light: 1 Sunstone Golem, 2 Sun Fury Tower, 3 Captive Sun, 4 Sunstone
function HE_Kind takes integer t returns integer
    if t == 'hE09' then
        return 1
    elseif t == 'hE36' then
        return 2
    elseif t == 'hE18' then
        return 3
    elseif t == 'hE39' then
        return 4
    endif
    return 0
endfunction

function HE_Reach takes integer kind returns real
    if kind == 1 then
        return @R_GOLEM@
    elseif kind == 2 then
        return @R_TOWER@
    elseif kind == 3 then
        return @R_CAPTIVE@
    endif
    return @R_STONE@
endfunction

//---------------------------------------------------------------------------  the lists
// a unit or building of ours that is ready joins its list; it stays there until the game has forgotten it (a fallen hero comes
// back as the same unit)
function HE_Know takes unit u returns nothing
    local integer t = GetUnitTypeId(u)
    local integer kind = HE_Kind(t)
    local integer k
    if (kind == 0 and not HE_Elf(t)) or IsUnitIllusion(u) then
        return
    endif
    set k = GetHandleId(u)
    if LoadInteger(HE_HT, k, 1) > 0 then
        return
    endif
    if kind == 0 then
        if HE_BN < 3000 then
            set HE_BU[HE_BN] = u
            set HE_BL[HE_BN] = false
            set HE_BM[HE_BN] = false
            set HE_BN = HE_BN + 1
            call SaveInteger(HE_HT, k, 1, HE_BN)
        endif
    elseif HE_LN < 1000 then
        set HE_LU[HE_LN] = u
        set HE_LK[HE_LN] = kind
        set HE_LB[HE_LN] = false
        set HE_LF[HE_LN] = null
        set HE_LN = HE_LN + 1
        call SaveInteger(HE_HT, k, 1, HE_LN)
        if kind == 2 then
            call UnitAddAbility(u, 'AZsy')
        endif
    endif
endfunction

function HE_ElfDrop takes integer i returns nothing
    call FlushChildHashtable(HE_HT, GetHandleId(HE_BU[i]))
    set HE_BN = HE_BN - 1
    if i < HE_BN then
        set HE_BU[i] = HE_BU[HE_BN]
        set HE_BL[i] = HE_BL[HE_BN]
        set HE_BM[i] = HE_BM[HE_BN]
        call SaveInteger(HE_HT, GetHandleId(HE_BU[i]), 1, i + 1)
    endif
    set HE_BU[HE_BN] = null
endfunction

function HE_LightDrop takes integer i returns nothing
    if HE_LF[i] != null then
        call DestroyEffect(HE_LF[i])
    endif
    call FlushChildHashtable(HE_HT, GetHandleId(HE_LU[i]))
    set HE_LN = HE_LN - 1
    if i < HE_LN then
        set HE_LU[i] = HE_LU[HE_LN]
        set HE_LK[i] = HE_LK[HE_LN]
        set HE_LB[i] = HE_LB[HE_LN]
        set HE_LF[i] = HE_LF[HE_LN]
        call SaveInteger(HE_HT, GetHandleId(HE_LU[i]), 1, i + 1)
    endif
    set HE_LU[HE_LN] = null
    set HE_LF[HE_LN] = null
endfunction

//---------------------------------------------------------------------------  the Blessing of the Sun
// it comes to an elf or leaves it. More hit points (not for heroes), the share that is left stays
function HE_SetLit takes integer i, boolean lit returns nothing
    local unit u = HE_BU[i]
    local integer k = GetHandleId(u)
    local integer more = LoadInteger(HE_HT, k, 2)
    local integer most
    local real share
    set HE_BL[i] = lit
    if lit then
        call UnitRemoveAbility(u, 'AZsd')
        call UnitAddAbility(u, 'AZsn')
    else
        call UnitRemoveAbility(u, 'AZsn')
        call UnitAddAbility(u, 'AZsd')
    endif
    if not IsUnitType(u, UNIT_TYPE_HERO) and lit == (more == 0) then
        set most = BlzGetUnitMaxHP(u)
        set share = GetWidgetLife(u) / RMaxBJ(1.0, I2R(most))
        if lit then
            set more = R2I(@LIFE@ * I2R(most) + 0.5)
            call SaveInteger(HE_HT, k, 2, more)
            call BlzSetUnitMaxHP(u, most + more)
        else
            call RemoveSavedInteger(HE_HT, k, 2)
            call BlzSetUnitMaxHP(u, most - more)
        endif
        call SetWidgetLife(u, RMaxBJ(1.0, share * I2R(BlzGetUnitMaxHP(u))))
    endif
    set u = null
endfunction

function HE_ElfStep takes integer i returns nothing
    local unit u = HE_BU[i]
    local boolean lit
    if VD_Alive(u) then
        set lit = HE_Day or LoadReal(HE_HT, GetHandleId(u), 3) > HE_Now or GetUnitAbilityLevel(u, 'BHZ1') > 0
        if lit != HE_BL[i] or GetUnitAbilityLevel(u, 'AZsn') + GetUnitAbilityLevel(u, 'AZsd') == 0 then
            call HE_SetLit(i, lit)
        endif
        // Light Meld only works in the sun (the game counts the locks: asked for once at each change)
        if HE_BM[i] == lit and GetUnitAbilityLevel(u, 'AZlm') > 0 then
            set HE_BM[i] = not lit
            call BlzUnitDisableAbility(u, 'AZlm', not lit, false)
        endif
    endif
    set u = null
endfunction

function HE_Elves takes nothing returns nothing
    local integer n = IMinBJ(160, HE_BN / 4 + 1)
    loop
        exitwhen n <= 0 or HE_BN == 0
        if HE_BNext >= HE_BN then
            set HE_BNext = 0
        endif
        if GetUnitTypeId(HE_BU[HE_BNext]) == 0 then
            call HE_ElfDrop(HE_BNext)
        else
            call HE_ElfStep(HE_BNext)
            set HE_BNext = HE_BNext + 1
        endif
        set n = n - 1
    endloop
endfunction

// the elves of p and of p's friends within r stand in the light for the next second
function HE_Shine takes player p, real x, real y, real r returns nothing
    local unit u
    call GroupEnumUnitsInRange(HE_G, x, y, r, null)
    loop
        set u = FirstOfGroup(HE_G)
        exitwhen u == null
        call GroupRemoveUnit(HE_G, u)
        if HE_Elf(GetUnitTypeId(u)) and IsUnitAlly(u, p) then
            call SaveReal(HE_HT, GetHandleId(u), 3, HE_Now + 1.8)
        endif
    endloop
endfunction

function HE_Stored takes player p returns boolean
    return GetPlayerTechCount(p, 'RZ13', true) > 0
endfunction

// once a second: a tower is charged or spent; by night what has sunlight in it shines
function HE_LightStep takes integer i returns nothing
    local unit u = HE_LU[i]
    local integer kind = HE_LK[i]
    local player p = GetOwningPlayer(u)
    local boolean b = kind > 2 or HE_Stored(p)
    local real r
    if kind == 2 and VD_Alive(u) and HE_LB[i] != (HE_Day or b) then
        set HE_LB[i] = HE_Day or b
        if HE_LB[i] then
            call UnitRemoveAbility(u, 'AZsy')
            call UnitAddAbility(u, 'AZsf')
        else
            call UnitRemoveAbility(u, 'AZsf')
            call UnitAddAbility(u, 'AZsy')
        endif
        call AddUnitAnimationProperties(u, "upgrade", HE_LB[i])
        call AddUnitAnimationProperties(u, "first", HE_LB[i])
    endif
    set b = b and not HE_Day and VD_Alive(u) and not IsUnitHidden(u) and not IsUnitLoaded(u)
    if b then
        set r = HE_Reach(kind)
        call HE_Shine(p, GetUnitX(u), GetUnitY(u), r)
        if HE_LF[i] == null then
            if kind == 1 then
                set HE_LF[i] = AddSpecialEffectTarget("war3mapImported\\HighElf\\SunLight.mdl", u, "origin")
                call BlzSetSpecialEffectScale(HE_LF[i], 1.5)
            else
                set HE_LF[i] = AddSpecialEffect("war3mapImported\\HighElf\\SunLight.mdl", GetUnitX(u), GetUnitY(u))
                call BlzSetSpecialEffectScale(HE_LF[i], r / 400.0)
            endif
        endif
    elseif HE_LF[i] != null then
        call DestroyEffect(HE_LF[i])
        set HE_LF[i] = null
    endif
    set u = null
    set p = null
endfunction

function HE_Lights takes integer part returns nothing
    local integer i = part
    loop
        exitwhen i >= HE_LN
        if GetUnitTypeId(HE_LU[i]) == 0 then
            // (the last of the list takes its place and is looked at the next time)
            call HE_LightDrop(i)
        else
            call HE_LightStep(i)
        endif
        set i = i + 4
    endloop
endfunction

// day and night
function HE_Sky takes nothing returns nothing
    local boolean day = not BZ_Night()
    local integer i = 0
    if day == HE_Day then
        return
    endif
    set HE_Day = day
    if not day then
        set HE_Nights = HE_Nights + 1
    endif
    loop
        exitwhen i >= bj_MAX_PLAYERS or HE_Nights > 3
        if HE_Is[i] then
            if day then
                call HE_Say(Player(i), "The sun rises: your elves have its Blessing everywhere.")
            else
                call HE_Say(Player(i), "Night falls: your elves keep the Blessing of the Sun only near a source of light.")
            endif
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------  places a spell lies on
// spell damage, also to buildings
function HE_Burn takes unit c, unit u, real d returns nothing
    set BZ_Busy = true
    call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set BZ_Busy = false
endfunction

// d damage to all enemies of c within r, half of it to buildings
function HE_Scorch takes unit c, real x, real y, real r, real d returns nothing
    local player p = GetOwningPlayer(c)
    local unit u
    call GroupEnumUnitsInRange(HE_G, x, y, r + 60.0, null)
    loop
        set u = FirstOfGroup(HE_G)
        exitwhen u == null
        call GroupRemoveUnit(HE_G, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u) then
            if IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                call HE_Burn(c, u, 0.5 * d)
            elseif IsUnitInRangeXY(u, x, y, r) then
                call HE_Burn(c, u, d)
            endif
        endif
    endloop
    set p = null
endfunction

// the Sun Ray creeps on, 120 a second
function HE_FastTick takes nothing returns nothing
    local integer i = 0
    local integer n = 0
    local real st
    loop
        exitwhen i >= HE_ZN
        if HE_ZK[i] == 2 then
            set n = n + 1
            if HE_ZG[i] > 0.0 then
                set st = RMinBJ(4.8, HE_ZG[i])
                set HE_ZG[i] = HE_ZG[i] - st
                set HE_ZX[i] = HE_ZX[i] + st * Cos(HE_ZA[i])
                set HE_ZY[i] = HE_ZY[i] + st * Sin(HE_ZA[i])
                call MoveLocation(NG_Loc, HE_ZX[i], HE_ZY[i])
                call BlzSetSpecialEffectPosition(HE_ZF[i], HE_ZX[i], HE_ZY[i], GetLocationZ(NG_Loc))
            endif
        endif
        set i = i + 1
    endloop
    if n == 0 then
        call PauseTimer(HE_Fast)
        set HE_FastOn = false
    endif
endfunction

// kind 1 Fire Wall: a its angle (the way it was cast), r half of its length; 2 Sun Ray: r its reach. d damage each half second
function HE_Zone takes integer kind, unit c, real x, real y, real a, real r, real d, real dur, effect fx returns nothing
    if HE_ZN >= 100 then
        call DestroyEffect(fx)
        return
    endif
    set HE_ZK[HE_ZN] = kind
    set HE_ZU[HE_ZN] = c
    set HE_ZX[HE_ZN] = x
    set HE_ZY[HE_ZN] = y
    set HE_ZA[HE_ZN] = a
    set HE_ZR[HE_ZN] = r
    set HE_ZD[HE_ZN] = d
    set HE_ZT[HE_ZN] = HE_Now + 0.5
    set HE_ZE[HE_ZN] = HE_Now + dur + 0.1
    set HE_ZG[HE_ZN] = 0.0
    set HE_ZF[HE_ZN] = fx
    set HE_ZN = HE_ZN + 1
    if kind == 2 and not HE_FastOn then
        set HE_FastOn = true
        call TimerStart(HE_Fast, 0.04, true, function HE_FastTick)
    endif
endfunction

function HE_ZoneStep takes integer i returns nothing
    local unit c = HE_ZU[i]
    local player p = GetOwningPlayer(c)
    local real x = HE_ZX[i]
    local real y = HE_ZY[i]
    local real dx
    local real dy
    local real a = HE_ZA[i]
    local real best = 0.0
    local integer n
    local integer k = 0
    local unit u
    if HE_ZK[i] == 1 then
        // the fire stands 80 to both sides of its line
        set n = BZ_Foes(p, x, y, HE_ZR[i] + 120.0)
        loop
            exitwhen k >= n
            set u = BZ_A[k]
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            if not IsUnitType(u, UNIT_TYPE_FLYING) and RAbsBJ(dx * Cos(a) + dy * Sin(a)) <= 80.0 and RAbsBJ(dy * Cos(a) - dx * Sin(a)) <= HE_ZR[i] + 40.0 then
                call BZ_Hurt(c, u, HE_ZD[i])
            endif
            set k = k + 1
        endloop
    else
        call HE_Scorch(c, x, y, HE_ZR[i], HE_ZD[i])
        if not HE_Day then
            call HE_Shine(p, x, y, @R_RAY@)
        endif
        // on to the nearest enemy that can be seen
        set HE_ZG[i] = 0.0
        set n = BZ_Foes(p, x, y, 900.0)
        loop
            exitwhen k >= n
            set u = BZ_A[k]
            if IsUnitVisible(u, p) and not IsUnitInvisible(u, p) then
                set dx = GetUnitX(u) - x
                set dy = GetUnitY(u) - y
                set a = SquareRoot(dx * dx + dy * dy)
                if best == 0.0 or a < best then
                    set best = a
                    set HE_ZG[i] = a
                    set HE_ZA[i] = Atan2(dy, dx)
                endif
            endif
            set k = k + 1
        endloop
    endif
    set c = null
    set p = null
    set u = null
endfunction

function HE_Zones takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HE_ZN
        if HE_ZT[i] <= HE_Now and GetUnitTypeId(HE_ZU[i]) != 0 then
            set HE_ZT[i] = HE_ZT[i] + 0.5
            call HE_ZoneStep(i)
        endif
        if HE_ZE[i] <= HE_Now then
            if HE_ZF[i] != null then
                call DestroyEffect(HE_ZF[i])
            endif
            set HE_ZN = HE_ZN - 1
            set HE_ZK[i] = HE_ZK[HE_ZN]
            set HE_ZU[i] = HE_ZU[HE_ZN]
            set HE_ZX[i] = HE_ZX[HE_ZN]
            set HE_ZY[i] = HE_ZY[HE_ZN]
            set HE_ZA[i] = HE_ZA[HE_ZN]
            set HE_ZR[i] = HE_ZR[HE_ZN]
            set HE_ZD[i] = HE_ZD[HE_ZN]
            set HE_ZT[i] = HE_ZT[HE_ZN]
            set HE_ZE[i] = HE_ZE[HE_ZN]
            set HE_ZG[i] = HE_ZG[HE_ZN]
            set HE_ZF[i] = HE_ZF[HE_ZN]
            set HE_ZU[HE_ZN] = null
            set HE_ZF[HE_ZN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  effects on a unit
function HE_Hang takes effect e, real dur returns nothing
    if HE_FN >= 100 then
        call DestroyEffect(e)
        return
    endif
    set HE_FE[HE_FN] = e
    set HE_FT[HE_FN] = HE_Now + dur
    set HE_FN = HE_FN + 1
endfunction

function HE_Hangs takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HE_FN
        if HE_FT[i] <= HE_Now then
            call DestroyEffect(HE_FE[i])
            set HE_FN = HE_FN - 1
            set HE_FE[i] = HE_FE[HE_FN]
            set HE_FT[i] = HE_FT[HE_FN]
            set HE_FE[HE_FN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  blows
// Mantle of Flame: a ball of fire for the one who struck him, one in five bursts
function HE_Mantle takes unit h, unit s returns nothing
    local integer lv = GetUnitAbilityLevel(h, 'AZp3')
    local integer i = 0
    local integer n
    local real d
    if HE_Now < LoadReal(HE_HT, GetHandleId(h), 4) or GetRandomInt(1, 100) > 15 + 5 * lv then
        return
    endif
    call SaveReal(HE_HT, GetHandleId(h), 4, HE_Now + 0.5)
    set d = 15.0 + 25.0 * I2R(lv) + SS_Bonus(h, 0.2)
    if GetRandomInt(1, 5) == 1 then
        call DestroyEffect(AddSpecialEffect("war3mapImported\\HighElf\\SunFlare.mdl", GetUnitX(s), GetUnitY(s)))
        set n = BZ_Foes(GetOwningPlayer(h), GetUnitX(s), GetUnitY(s), 250.0)
        loop
            exitwhen i >= n
            if BZ_A[i] != s then
                call BZ_Hurt(h, BZ_A[i], d)
                call NB_Cast(h, BZ_A[i], 'AZfr', 4, "thunderbolt")
            endif
            set i = i + 1
        endloop
        call NB_Cast(h, s, 'AZfr', 4, "thunderbolt")
    else
        call DestroyEffect(AddSpecialEffectTarget("war3mapImported\\HighElf\\SunShot.mdl", s, "chest"))
    endif
    call BZ_Hurt(h, s, d)
endfunction

function HE_OnDamage takes nothing returns boolean
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local real a = d
    local attacktype k = BlzGetEventAttackType()
    if d <= 0.0 or s == null then
        set s = null
        set v = null
        return false
    endif
    if GetUnitAbilityLevel(v, 'AZsn') > 0 then
        set a = a * @GUARD@
    endif
    if GetUnitAbilityLevel(v, 'BHZ3') > 0 then
        set a = a * 0.8
    endif
    if GetUnitAbilityLevel(v, 'BHZ2') > 0 and (k == ATTACK_TYPE_NORMAL or k == ATTACK_TYPE_MAGIC) then
        set a = a * 1.35
    endif
    if not BZ_Busy and k != ATTACK_TYPE_NORMAL and IsUnitEnemy(v, GetOwningPlayer(s)) then
        // a blow
        if GetUnitAbilityLevel(s, 'AZsf') > 0 then
            set a = a * @FURY@
        endif
        if GetUnitTypeId(v) == 'HZ01' and GetUnitAbilityLevel(v, 'AZp3') > 0 and not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
            call HE_Mantle(v, s)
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
// a sun can be called only where the player sees something
function HE_OnChannel takes nothing returns boolean
    local unit c
    if GetSpellAbilityId() == 'AZev' then
        set c = GetTriggerUnit()
        if not IsVisibleToPlayer(GetSpellTargetX(), GetSpellTargetY(), GetOwningPlayer(c)) then
            call IssueImmediateOrderById(c, VD_OrdStop)
            call HE_Say(GetOwningPlayer(c), "The sun can only be called to a place your people can see.")
        endif
        set c = null
    endif
    return false
endfunction

function HE_Captive takes player p, real x, real y returns unit
    local unit u = CreateUnit(p, 'hE18', x, y, bj_UNIT_FACING)
    call UnitAddType(u, UNIT_TYPE_SUMMONED)
    call UnitApplyTimedLife(u, 'BTLF', @CAPTIVE@)
    call DestroyEffect(AddSpecialEffect("war3mapImported\\HighElf\\SunFlare.mdl", x, y))
    call HE_Know(u)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

// how far one can walk from (x, y) along a, at most len
function HE_Free takes real x, real y, real a, real len returns real
    local real t = 0.0
    loop
        exitwhen t >= len or IsTerrainPathable(x + (t + 32.0) * Cos(a), y + (t + 32.0) * Sin(a), PATHING_TYPE_WALKABILITY)
        set t = t + 32.0
    endloop
    return RMinBJ(t, len)
endfunction

function HE_HeroSpell takes integer id, unit c, unit t, player p, integer lv, real x, real y returns nothing
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real a = Atan2(y - cy, x - cx)
    local real d
    local real r
    local integer i = 0
    local integer n
    local unit u
    if id == 'AZp1' then
        // Fire Wall: across the way it was cast
        set d = 150.0 + 50.0 * I2R(lv)
        set n = 3 + lv
        loop
            exitwhen i >= n
            set r = (I2R(i) - 0.5 * I2R(n - 1)) * 2.0 * d / I2R(n)
            call VD_Fx("war3mapImported\\HighElf\\FireWall.mdl", x - r * Sin(a), y + r * Cos(a), 8.0)
            call BlzSetSpecialEffectYaw(VD_FxE[VD_FxN - 1], a)
            set i = i + 1
        endloop
        call HE_Zone(1, c, x, y, a, d, (15.0 + 20.0 * I2R(lv) + SS_Bonus(c, 0.25)) * 0.5, 8.0, null)
    elseif id == 'AZp2' then
        // Sunfire Elemental
        set a = GetUnitFacing(c) * bj_DEGTORAD
        set u = CreateUnit(p, 'hE38', cx + 130.0 * Cos(a), cy + 130.0 * Sin(a), GetUnitFacing(c))
        call UnitAddType(u, UNIT_TYPE_SUMMONED)
        call BlzSetUnitMaxHP(u, 300 + 200 * lv)
        call SetWidgetLife(u, I2R(300 + 200 * lv))
        call BlzSetUnitBaseDamage(u, 10 + 9 * lv, 0)
        call SetUnitScale(u, 0.85 + 0.1 * I2R(lv), 0.85 + 0.1 * I2R(lv), 0.85 + 0.1 * I2R(lv))
        call UnitApplyTimedLife(u, 'BTLF', 50.0)
        call SetUnitAnimation(u, "birth")
        call QueueUnitAnimation(u, "stand")
        call DestroyEffect(AddSpecialEffect("war3mapImported\\HighElf\\SunFlare.mdl", GetUnitX(u), GetUnitY(u)))
    elseif id == 'AZp4' then
        // Sun Ray
        call HE_Scorch(c, x, y, 250.0, 200.0 + SS_Bonus(c, 1.0))
        call HE_Zone(2, c, x, y, 0.0, 250.0, 45.0 + SS_Bonus(c, 0.15), 6.0, AddSpecialEffect("war3mapImported\\HighElf\\SunRay.mdl", x, y))
        call HE_Log("Sun Ray")
    elseif id == 'AZw1' then
        // Rush
        if x == cx and y == cy then
            set a = GetUnitFacing(c) * bj_DEGTORAD
        endif
        set d = HE_Free(cx, cy, a, RMinBJ(400.0 + 100.0 * I2R(lv), RMaxBJ(160.0, SquareRoot((x - cx) * (x - cx) + (y - cy) * (y - cy)))))
        call BZ_Line(c, cx, cy, a, RMaxBJ(d, 100.0), 20.0 + 60.0 * I2R(lv) + SS_Bonus(c, 0.8), null, "war3mapImported\\HighElf\\SwordRush.mdl")
        if d > 0.0 then
            call NG_Push(c, a, d, 60.0, false)
        endif
    elseif id == 'AZw2' then
        // Sandstorm: three whirls in a fan
        loop
            exitwhen i >= 3
            set r = a + 0.35 * I2R(i - 1)
            set NG_Chill = 3.0
            call NG_Wave(c, cx + 60.0 * Cos(r), cy + 60.0 * Sin(r), r, 700.0, 15.0 + 30.0 * I2R(lv) + SS_Bonus(c, 0.25), 150.0, 110.0, "war3mapImported\\HighElf\\SandWhirl.mdl")
            set i = i + 1
        endloop
    elseif id == 'AZw4' then
        call HE_Hang(AddSpecialEffectTarget("war3mapImported\\HighElf\\SwordStorm.mdl", c, "origin"), 6.0)
        call HE_Log("Swordstorm")
    elseif id == 'AZa1' then
        // Frost Eruption
        call DestroyEffect(AddSpecialEffect("war3mapImported\\HighElf\\FrostEruption.mdl", x, y))
        set n = BZ_Foes(p, x, y, 250.0)
        loop
            exitwhen i >= n
            set u = BZ_A[i]
            call BZ_Hurt(c, u, 25.0 + 55.0 * I2R(lv) + SS_Bonus(c, 0.6))
            if IsUnitType(u, UNIT_TYPE_FLYING) then
                call BZ_Slow(u, 1, 4.0)
            else
                call NB_Cast(c, u, 'AZfr', lv, "thunderbolt")
            endif
            set i = i + 1
        endloop
    elseif id == 'AZa2' then
        // Arcane Disruption
        call DestroyEffect(AddSpecialEffectTarget("war3mapImported\\HighElf\\ArcaneDisruption.mdl", t, "origin"))
        set d = 30.0 + 50.0 * I2R(lv)
        set r = 20.0 + 35.0 * I2R(lv) + SS_Bonus(c, 0.4)
        if IsUnitAlly(t, p) then
            call SetUnitState(t, UNIT_STATE_MANA, GetUnitState(t, UNIT_STATE_MANA) + d)
            call BZ_Heal(t, r)
        else
            set d = RMinBJ(d, GetUnitState(t, UNIT_STATE_MANA))
            call SetUnitState(t, UNIT_STATE_MANA, GetUnitState(t, UNIT_STATE_MANA) - d)
            call BZ_Hurt(c, t, r + 0.5 * d)
        endif
    endif
    set u = null
endfunction

function HE_OnSpell takes nothing returns boolean
    local integer id = GetSpellAbilityId()
    local unit c
    local player p
    local real x
    local real y
    local unit u
    if id < 'AZa0' or id > 'AZzz' then
        return false
    endif
    set c = GetTriggerUnit()
    set p = GetOwningPlayer(c)
    set x = GetSpellTargetX()
    set y = GetSpellTargetY()
    if id == 'AZev' then
        if IsVisibleToPlayer(x, y, p) then
            call HE_Captive(p, x, y)
        elseif HE_EN < 50 then
            // (the order to stop came too late: the hall may try again at once)
            set HE_EU[HE_EN] = c
            set HE_EN = HE_EN + 1
        endif
    elseif id == 'AZit' then
        // a Sunstone is put down
        set u = CreateUnit(p, 'hE39', GetUnitX(c) + 60.0 * Cos(GetUnitFacing(c) * bj_DEGTORAD), GetUnitY(c) + 60.0 * Sin(GetUnitFacing(c) * bj_DEGTORAD), bj_UNIT_FACING)
        call UnitAddType(u, UNIT_TYPE_SUMMONED)
        call UnitApplyTimedLife(u, 'BTLF', @STONE@)
        call HE_Know(u)
        set u = null
    else
        call HE_HeroSpell(id, c, GetSpellTargetUnit(), p, GetUnitAbilityLevel(c, id), x, y)
    endif
    set c = null
    set p = null
    return false
endfunction

// Algid Aura: rings of frost while an enemy is near
function HE_ColdEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer lv = GetUnitAbilityLevel(h, 'AZa3')
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(HE_Cold, h)
    elseif lv > 0 and VD_Alive(h) and HE_Now >= LoadReal(HE_HT, GetHandleId(h), 5) and not IsUnitHidden(h) then
        if BZ_Foes(GetOwningPlayer(h), GetUnitX(h), GetUnitY(h), 550.0) > 0 then
            call SaveReal(HE_HT, GetHandleId(h), 5, HE_Now + 5.5 - 0.5 * I2R(lv))
            call VD_Fx("war3mapImported\\HighElf\\ColdRing.mdl", GetUnitX(h), GetUnitY(h), 0.1)
            call BlzSetSpecialEffectScale(VD_FxE[VD_FxN - 1], 0.86)
            call BZ_Blast(h, GetUnitX(h), GetUnitY(h), 550.0, 8.0 + 12.0 * I2R(lv) + SS_Bonus(h, 0.12), 1, 2.0, null)
        endif
    endif
    set h = null
endfunction

//---------------------------------------------------------------------------  units come and go
function HE_Join takes unit u returns nothing
    call HE_Know(u)
    if GetUnitTypeId(u) == 'HZ03' and not IsUnitIllusion(u) then
        call GroupAddUnit(HE_Cold, u)
    elseif GetUnitTypeId(u) == 'hE14' then
        // a Mana Wyrm is called with its barrier up
        call IssueImmediateOrder(u, "manashieldon")
    endif
endfunction

function HE_OnBuilt takes nothing returns boolean
    local eventid e = GetTriggerEventId()
    if e == EVENT_PLAYER_UNIT_TRAIN_FINISH then
        call HE_Join(GetTrainedUnit())
    elseif e == EVENT_PLAYER_UNIT_CONSTRUCT_START then
        if GetUnitTypeId(GetConstructingStructure()) == 'hE36' then
            call SaveBoolean(HE_HT, GetHandleId(GetConstructingStructure()), 8, true)
        endif
    else
        if GetUnitTypeId(GetConstructedStructure()) == 'hE36' then
            call RemoveSavedBoolean(HE_HT, GetHandleId(GetConstructedStructure()), 8)
            call HE_Know(GetConstructedStructure())
        endif
    endif
    set e = null
    return false
endfunction

// what no event told of (units made by a script, taken over, bought): one player each time
function HE_Sweep takes player p returns nothing
    local unit u
    local integer t
    call GroupEnumUnitsOfPlayer(HE_G, p, null)
    loop
        set u = FirstOfGroup(HE_G)
        exitwhen u == null
        call GroupRemoveUnit(HE_G, u)
        set t = GetUnitTypeId(u)
        if GetWidgetLife(u) > 0.405 and (HE_Elf(t) or HE_Kind(t) > 0) and not LoadBoolean(HE_HT, GetHandleId(u), 8) then
            call HE_Know(u)
            if t == 'HZ03' and not IsUnitIllusion(u) then
                call GroupAddUnit(HE_Cold, u)
            endif
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  the clock
function HE_Tick takes nothing returns nothing
    set HE_Now = HE_Now + 0.25
    set HE_Ticks = HE_Ticks + 1
    set HE_Sweeps = HE_Sweeps + 1
    if HE_Sweeps >= bj_MAX_PLAYERS then
        set HE_Sweeps = 0
    endif
    call HE_Sweep(Player(HE_Sweeps))
    if ModuloInteger(HE_Ticks, 4) == 0 then
        call HE_Sky()
    endif
    call HE_Lights(ModuloInteger(HE_Ticks, 4))
    call HE_Elves()
    call ForGroup(HE_Cold, function HE_ColdEach)
    if HE_ZN > 0 then
        call HE_Zones()
    endif
    if HE_FN > 0 then
        call HE_Hangs()
    endif
    loop
        exitwhen HE_EN == 0
        set HE_EN = HE_EN - 1
        call BlzEndUnitAbilityCooldown(HE_EU[HE_EN], 'AZev')
        set HE_EU[HE_EN] = null
    endloop
endfunction

//---------------------------------------------------------------------------  start
function HE_StartUnits takes player p, real x, real y returns nothing
    local location l = Location(x, y)
    local unit mine = MeleeFindNearestMine(l, bj_MELEE_MINE_SEARCH_RADIUS)
    local real a
    local real px = x
    local real py = y - 256.0
    call CreateUnit(p, 'hE20', x, y, bj_UNIT_FACING)
    if mine != null then
        set a = Atan2(y - GetUnitY(mine), x - GetUnitX(mine))
        set px = GetUnitX(mine) + 320.0 * Cos(a)
        set py = GetUnitY(mine) + 320.0 * Sin(a)
    else
        call HE_Log("start: no gold mine near the start")
    endif
    call CreateUnit(p, 'hE01', px, py + 0.5 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hE01', px + 1.0 * 64.0, py + 0.15 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hE01', px - 1.0 * 64.0, py + 0.15 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hE01', px + 0.6 * 64.0, py - 1.0 * 64.0, bj_UNIT_FACING)
    call CreateUnit(p, 'hE01', px - 0.6 * 64.0, py - 1.0 * 64.0, bj_UNIT_FACING)
    if GetLocalPlayer() == p then
        call SetCameraPosition(px, py)
        call SetCameraQuickPosition(px, py)
    endif
    call RemoveLocation(l)
    set l = null
    set mine = null
endfunction

function HE_StartAll takes nothing returns nothing
    local integer i = 0
    local integer n
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        set n = 0
        // the elven buildings and heroes belong to the High Elves alone; two Engineers at a time
        call SetPlayerTechMaxAllowed(p, 'hE02', 2)
        if HE_Is[i] then
            call HE_StartUnits(p, spawnX[i], spawnY[i])
            set n = 1
        else
            call SetPlayerTechMaxAllowed(p, 'hE01', 0)
        endif
        call SetPlayerTechMaxAllowed(p, 'HZ01', n)
        call SetPlayerTechMaxAllowed(p, 'HZ02', n)
        call SetPlayerTechMaxAllowed(p, 'HZ03', n)
        call SetPlayerTechMaxAllowed(p, 'HZ04', n)
        set i = i + 1
    endloop
    set p = null
endfunction

// the triggers and the clock, once somebody plays the race
function HE_Go takes nothing returns nothing
    local trigger t
    if HE_On then
        return
    endif
    set HE_On = true
    set HE_Day = not BZ_Night()
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CHANNEL)
    call TriggerAddCondition(t, Condition(function HE_OnChannel))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function HE_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t, Condition(function HE_OnDamage))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_START)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_FINISH)
    call TriggerAddCondition(t, Condition(function HE_OnBuilt))
    call TimerStart(CreateTimer(), 0.25, true, function HE_Tick)
    set t = null
endfunction

function HE_Init takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if HE_Is[i] then
            call HE_Go()
        endif
        set i = i + 1
    endloop
endfunction
