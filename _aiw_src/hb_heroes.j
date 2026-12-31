//===========================================================================
//  The heroes of the Highborne (hb_data.py: HERO has the numbers), in the golden age of the empire, 2026-12-27:
//    Jarod       a captain of the guard without any magic, with his glaive (made anew 2026-12-29: ranged): whom he arrests is chained to the ground, his
//                glaive goes the round of the watch and comes home, at his mark the archers loose together, and the night patrol rides everything
//                down
//    Vashj       the Queen's foremost handmaiden: whom her arrow strikes has fallen out of favour (nothing heals him); her reflection
//                shoots with her; the splendour she borrows makes blows falter; a hall of mirrors
//    Dath'Remar  a wave of his hand throws the guards against the wall; he draws a spring of the Well anywhere; Felo'melorn drinks from
//                every spell cast near him, and planted in the ground it burns like the sun
//    Illidan     the prodigy who will not wait behind the lines (made anew 2026-12-29: melee, fists of magic): he rushes along the ley lines, strikes
//                a hundred blows in one breath, his fists keep the power of every spell, and he falls from the sky with the weight of the Well
//  Keys of a unit in HB_HT: 33 / 34 nothing or little wounds him until / share it takes off, 35 charges of Felo'melorn, 36 the flame on it, 38 known to
//  HB_Hr, 39 Jarod's throws since his last mark, 40 - 43 Illidan's Spellfists, 44 the little suns around Dath'Remar, 45 Vashj's fan of light, 46 when it
//  may flare again. What their spells look like (user 2026-12-30: grander): hb_lux.py; an effect whose name ends the path after FX is one of its models, and
//  most of them play once and are gone (HB_Play). Small numbers (HB_Serial) are flights and charges, with whom they have hit.
//  Time here is VD_Now (0.1 s steps); awe goes by HB_Now like the Queen's.
//===========================================================================

//---- helpers
// a wound dealt a moment later: in the midst of another one it would spoil that one's damage
function HB_Defer takes unit s, unit v, real d returns nothing
    if HB_DfN < 400 then
        set HB_DfS[HB_DfN] = s
        set HB_DfV[HB_DfN] = v
        set HB_DfD[HB_DfN] = d
        set HB_DfN = HB_DfN + 1
    endif
endfunction

function HB_Deferred takes nothing returns nothing
    local integer n = HB_DfN
    local integer i = 0
    loop
        exitwhen i >= n
        call BZ_Hurt(HB_DfS[i], HB_DfV[i], HB_DfD[i])
        set i = i + 1
    endloop
    // (what those wounds have caused in turn waits for the next moment)
    set i = 0
    loop
        exitwhen n >= HB_DfN
        set HB_DfS[i] = HB_DfS[n]
        set HB_DfV[i] = HB_DfV[n]
        set HB_DfD[i] = HB_DfD[n]
        set i = i + 1
        set n = n + 1
    endloop
    set HB_DfN = i
endfunction

// the enemy of p nearest to (x, y) within r; null: none
function HB_Nearest takes player p, real x, real y, real r returns unit
    local unit u
    local unit best = null
    local real bd = r * r + 40000.0
    local real d
    call GroupEnumUnitsInRange(HB_G3, x, y, r, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if BZ_Foe(u, p) then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < bd then
                set bd = d
                set best = u
            endif
        endif
    endloop
    set bj_lastCreatedUnit = best
    set best = null
    return bj_lastCreatedUnit
endfunction

// it has mana (the bar of a beast of the Void is its hunger)
function HB_HasMana takes unit u returns boolean
    return GetUnitState(u, UNIT_STATE_MAX_MANA) > 0.0 and VD_Beast(u) < 0
endfunction

// an effect that plays itself out. Its +x looks along a (4.712: south, to the camera), it is so high above the ground
function HB_Play takes string path, real x, real y, real high, real a, real size returns nothing
    local effect e = AddSpecialEffect(path, x, y)
    call BlzSetSpecialEffectYaw(e, a)
    if size != 1.0 then
        call BlzSetSpecialEffectScale(e, size)
    endif
    if high != 0.0 then
        call BlzSetSpecialEffectZ(e, VD_Z(x, y) + high)
    endif
    call DestroyEffect(e)
    set e = null
endfunction

// how much the ground within r of (x, y) rises over it, 30 at most: so high a seal has to lie there, else the ground hides a part of it
function HB_Rise takes real x, real y, real r returns real
    local integer i = 0
    local real z = VD_Z(x, y)
    local real h = z
    local real a
    loop
        exitwhen i > 7
        set a = 0.25 * bj_PI * I2R(i)
        set h = RMaxBJ(h, VD_Z(x + r * Cos(a), y + r * Sin(a)))
        set h = RMaxBJ(h, VD_Z(x + 0.55 * r * Cos(a + 0.39), y + 0.55 * r * Sin(a + 0.39)))
        set i = i + 1
    endloop
    return RMinBJ(30.0, h - z)
endfunction

// an effect that flies on for some ticks of the fast clock
function HB_Fly takes string path, real x, real y, real a, real step, integer ticks, real scale returns nothing
    if HB_FyN < 60 then
        set HB_FyE[HB_FyN] = AddSpecialEffect(path, x, y)
        call BlzSetSpecialEffectScale(HB_FyE[HB_FyN], scale)
        call BlzSetSpecialEffectYaw(HB_FyE[HB_FyN], a)
        call BlzSetSpecialEffectZ(HB_FyE[HB_FyN], VD_Z(x, y) + 50.0)
        set HB_FyX[HB_FyN] = x
        set HB_FyY[HB_FyN] = y
        set HB_FyA[HB_FyN] = step * Cos(a)
        set HB_FyB[HB_FyN] = step * Sin(a)
        set HB_FyK[HB_FyN] = ticks
        set HB_FyN = HB_FyN + 1
    endif
endfunction

function HB_Flies takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_FyN
        set HB_FyK[i] = HB_FyK[i] - 1
        if HB_FyK[i] <= 0 then
            call DestroyEffect(HB_FyE[i])
            set HB_FyN = HB_FyN - 1
            set HB_FyE[i] = HB_FyE[HB_FyN]
            set HB_FyX[i] = HB_FyX[HB_FyN]
            set HB_FyY[i] = HB_FyY[HB_FyN]
            set HB_FyA[i] = HB_FyA[HB_FyN]
            set HB_FyB[i] = HB_FyB[HB_FyN]
            set HB_FyK[i] = HB_FyK[HB_FyN]
            set HB_FyE[HB_FyN] = null
        else
            set HB_FyX[i] = HB_FyX[i] + HB_FyA[i]
            set HB_FyY[i] = HB_FyY[i] + HB_FyB[i]
            call BlzSetSpecialEffectPosition(HB_FyE[i], HB_FyX[i], HB_FyY[i], VD_Z(HB_FyX[i], HB_FyY[i]) + 50.0)
            set i = i + 1
        endif
    endloop
endfunction

// the way from c to the point (x, y); where he looks when it is at his feet
function HB_Way takes unit c, real x, real y returns real
    set x = x - GetUnitX(c)
    set y = y - GetUnitY(c)
    if x * x + y * y > 400.0 then
        return Atan2(y, x)
    endif
    return GetUnitFacing(c) * bj_DEGTORAD
endfunction

// a number of its own for every flight and charge: under it HB_HT keeps whom it has hit
function HB_Serial takes nothing returns integer
    set HB_Sn = HB_Sn + 1
    return HB_Sn
endfunction

// true when the flight k meets u for the first time
function HB_Once takes integer k, unit u returns boolean
    if LoadBoolean(HB_HT, k, GetHandleId(u)) then
        return false
    endif
    call SaveBoolean(HB_HT, k, GetHandleId(u), true)
    return true
endfunction

//---- a unit is thrown. HB_Pu*: U who, A B its way each tick, K the ticks left, S how long it is stunned when something stops it
function HB_Push takes unit u, real a, real len, real stun returns nothing
    if HB_PuN < 100 then
        set HB_PuU[HB_PuN] = u
        set HB_PuA[HB_PuN] = 0.1 * len * Cos(a)
        set HB_PuB[HB_PuN] = 0.1 * len * Sin(a)
        set HB_PuK[HB_PuN] = 10
        set HB_PuS[HB_PuN] = stun
        set HB_PuN = HB_PuN + 1
    endif
endfunction

function HB_Pushes takes nothing returns nothing
    local integer i = 0
    local unit u
    local real x
    local real y
    local boolean stop
    loop
        exitwhen i >= HB_PuN
        set u = HB_PuU[i]
        set stop = not VD_Alive(u)
        if not stop then
            set x = GetUnitX(u) + HB_PuA[i]
            set y = GetUnitY(u) + HB_PuB[i]
            if VD_Open(u, x, y) then
                call SetUnitX(u, x)
                call SetUnitY(u, y)
            else
                // against the wall (whom Dath'Remar has thrown; the others only stop)
                set stop = true
                if HB_PuS[i] > 0.0 then
                    call VD_Hold(u, HB_PuS[i])
                    call HB_Play("@FX@SunWall.mdl", GetUnitX(u), GetUnitY(u), GetUnitFlyHeight(u), 4.712, 1.0)
                endif
            endif
        endif
        set HB_PuK[i] = HB_PuK[i] - 1
        if stop or HB_PuK[i] <= 0 then
            set HB_PuN = HB_PuN - 1
            set HB_PuU[i] = HB_PuU[HB_PuN]
            set HB_PuA[i] = HB_PuA[HB_PuN]
            set HB_PuB[i] = HB_PuB[HB_PuN]
            set HB_PuK[i] = HB_PuK[HB_PuN]
            set HB_PuS[i] = HB_PuS[HB_PuN]
            set HB_PuU[HB_PuN] = null
        else
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---- p sees a place for a while. HB_Fg*: M the sight, T until
function HB_Sight takes player p, real x, real y, real r, real dur returns nothing
    if HB_FgN < 200 then
        set HB_FgM[HB_FgN] = CreateFogModifierRadius(p, FOG_OF_WAR_VISIBLE, x, y, r, true, false)
        call FogModifierStart(HB_FgM[HB_FgN])
        set HB_FgT[HB_FgN] = VD_Now + dur
        set HB_FgN = HB_FgN + 1
    endif
endfunction

function HB_Sights takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_FgN
        if VD_Now >= HB_FgT[i] then
            call FogModifierStop(HB_FgM[i])
            call DestroyFogModifier(HB_FgM[i])
            set HB_FgN = HB_FgN - 1
            set HB_FgM[i] = HB_FgM[HB_FgN]
            set HB_FgT[i] = HB_FgT[HB_FgN]
            set HB_FgM[HB_FgN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Jarod Shadowsong
//---- Under Arrest, and the chains the riders bring. HB_Ar*: U the prisoner, X Y the glaive that nails the chain to the ground, T until, D how
// long a spell he begins strikes him down, S not again before, E the chains around him, G the glaive in the ground and the seal of the Watch; F the chain
// lies on the ground between them (whom Jarod himself arrests): C its two ends and four pieces, eight places for each. Else (whom the riders leave behind,
// and whoever flies) L, one bolt
function HB_ArrestEnd takes integer i returns nothing
    local integer k = 0
    if HB_ArF[i] then
        loop
            exitwhen k > 5
            call DestroyEffect(HB_ArC[i * 8 + k])
            set k = k + 1
        endloop
    else
        call DestroyLightning(HB_ArL[i])
    endif
    call DestroyEffect(HB_ArE[i])
    call DestroyEffect(HB_ArG[i])
    set HB_ArN = HB_ArN - 1
    set HB_ArU[i] = HB_ArU[HB_ArN]
    set HB_ArX[i] = HB_ArX[HB_ArN]
    set HB_ArY[i] = HB_ArY[HB_ArN]
    set HB_ArT[i] = HB_ArT[HB_ArN]
    set HB_ArD[i] = HB_ArD[HB_ArN]
    set HB_ArS[i] = HB_ArS[HB_ArN]
    set HB_ArF[i] = HB_ArF[HB_ArN]
    set HB_ArL[i] = HB_ArL[HB_ArN]
    set HB_ArE[i] = HB_ArE[HB_ArN]
    set HB_ArG[i] = HB_ArG[HB_ArN]
    set HB_ArU[HB_ArN] = null
    set HB_ArL[HB_ArN] = null
    set HB_ArE[HB_ArN] = null
    set HB_ArG[HB_ArN] = null
    set k = 0
    loop
        exitwhen k > 5
        set HB_ArC[i * 8 + k] = HB_ArC[HB_ArN * 8 + k]
        set HB_ArC[HB_ArN * 8 + k] = null
        set k = k + 1
    endloop
endfunction

function HB_Lay takes effect e, real x, real y, real a returns nothing
    call BlzSetSpecialEffectPosition(e, x, y, VD_Z(x, y))
    call BlzSetSpecialEffectYaw(e, a)
endfunction

// the chain from the glaive to the prisoner at (x, y). An end hangs down at each of them, 42 long; the four pieces between, 30 long each, fold like a rule
// while he stands near
function HB_ArrestChain takes integer i, real x, real y returns nothing
    local integer k = i * 8
    local integer n = k + 5
    local real px = HB_ArX[i]
    local real py = HB_ArY[i]
    local real a = Atan2(y - py, x - px)
    local real d = SquareRoot((x - px) * (x - px) + (y - py) * (y - py))
    local real f = Acos(RMinBJ(1.0, RMaxBJ(0.0, (d - 84.0) / 120.0)))
    call HB_Lay(HB_ArC[k], px, py, a)
    call HB_Lay(HB_ArC[k + 1], x, y, a + bj_PI)
    set d = RMinBJ(42.0, 0.5 * d)
    set px = px + d * Cos(a)
    set py = py + d * Sin(a)
    set k = k + 2
    loop
        exitwhen k > n
        call HB_Lay(HB_ArC[k], px, py, a + f)
        set px = px + 30.0 * Cos(a + f)
        set py = py + 30.0 * Sin(a + f)
        set f = -f
        set k = k + 1
    endloop
endfunction

// u is chained to the ground where it stands; the glaive goes in behind it, a is the way it came. full: by Jarod himself
function HB_Fetter takes unit u, real a, real dur, real down, boolean full returns nothing
    local integer i = 0
    local real x = GetUnitX(u) + 50.0 * Cos(a)
    local real y = GetUnitY(u) + 50.0 * Sin(a)
    if not VD_Alive(u) then
        return
    endif
    loop
        exitwhen i >= HB_ArN
        exitwhen HB_ArU[i] == u
        set i = i + 1
    endloop
    if i < HB_ArN then
        // in chains already: for longer
        set HB_ArT[i] = RMaxBJ(HB_ArT[i], VD_Now + dur)
    elseif HB_ArN < 60 then
        set HB_ArU[i] = u
        set HB_ArX[i] = x
        set HB_ArY[i] = y
        set HB_ArT[i] = VD_Now + dur
        set HB_ArD[i] = down
        set HB_ArS[i] = 0.0
        set HB_ArE[i] = AddSpecialEffectTarget("@FX@WatchBond.mdl", u, "origin")
        set HB_ArF[i] = full and not IsUnitType(u, UNIT_TYPE_FLYING)
        if HB_ArF[i] then
            set HB_ArG[i] = AddSpecialEffect("@FX@WatchSeal.mdl", x, y)
            call BlzSetSpecialEffectZ(HB_ArG[i], VD_Z(x, y) + HB_Rise(x, y, @LEASH@))
            set HB_ArC[i * 8] = AddSpecialEffect("@FX@WatchEnd.mdl", x, y)
            set HB_ArC[i * 8 + 1] = AddSpecialEffect("@FX@WatchEnd.mdl", x, y)
            set HB_ArC[i * 8 + 2] = AddSpecialEffect("@FX@WatchLeash.mdl", x, y)
            set HB_ArC[i * 8 + 3] = AddSpecialEffect("@FX@WatchLeash.mdl", x, y)
            set HB_ArC[i * 8 + 4] = AddSpecialEffect("@FX@WatchLeash.mdl", x, y)
            set HB_ArC[i * 8 + 5] = AddSpecialEffect("@FX@WatchLeash.mdl", x, y)
            call HB_ArrestChain(i, GetUnitX(u), GetUnitY(u))
        else
            set HB_ArG[i] = AddSpecialEffect("@FX@WatchStake.mdl", x, y)
            set HB_ArL[i] = AddLightningEx("LEAS", true, x, y, VD_Z(x, y) + 55.0, GetUnitX(u), GetUnitY(u), VD_Z(GetUnitX(u), GetUnitY(u)) + 50.0 + GetUnitFlyHeight(u))
        endif
        // (its broad side to the camera)
        call BlzSetSpecialEffectYaw(HB_ArG[i], 4.712)
        set HB_ArN = HB_ArN + 1
    endif
endfunction

function HB_Arrest takes unit c, unit t, integer lv returns nothing
    local real x = GetUnitX(t) - GetUnitX(c)
    local real y = GetUnitY(t) - GetUnitY(c)
    local real a = Atan2(y, x)
    call BZ_Hurt(c, t, @ARREST@ + SS_Bonus(c, 1.0))
    // (the glaive is there in a fifth of a second: then it stands in the seal)
    call HB_Fly("@FX@MoonGlaive.mdl", GetUnitX(c), GetUnitY(c), a, 0.2 * SquareRoot(x * x + y * y), 6, 1.6)
    call HB_Fetter(t, a, @ARREST_T@, @DOWN@, true)
    call HB_Log(GetUnitName(t) + " is under arrest")
endfunction

// the chain is tight: the prisoner is drawn to its end, nearer when something stands there
function HB_Yank takes unit u, real x, real y, real ax, real ay returns nothing
    local real r = @LEASH@
    loop
        exitwhen r < 20.0
        if VD_Open(u, x + r * ax, y + r * ay) then
            call SetUnitX(u, x + r * ax)
            call SetUnitY(u, y + r * ay)
            return
        endif
        set r = r - 60.0
    endloop
endfunction

// 25 times a second: the chains, and the prisoners at the ends of them
function HB_Arrests takes nothing returns nothing
    local integer i = 0
    local unit u
    local real x
    local real y
    local real d
    loop
        exitwhen i >= HB_ArN
        set u = HB_ArU[i]
        set x = GetUnitX(u) - HB_ArX[i]
        set y = GetUnitY(u) - HB_ArY[i]
        set d = SquareRoot(x * x + y * y)
        if VD_Now >= HB_ArT[i] or not VD_Alive(u) or d > 1600.0 or IsUnitHidden(u) then
            call HB_ArrestEnd(i)
        else
            if d > @LEASH@ then
                call HB_Yank(u, HB_ArX[i], HB_ArY[i], x / d, y / d)
            endif
            if HB_ArF[i] then
                call HB_ArrestChain(i, GetUnitX(u), GetUnitY(u))
            else
                call MoveLightningEx(HB_ArL[i], true, HB_ArX[i], HB_ArY[i], VD_Z(HB_ArX[i], HB_ArY[i]) + 55.0, GetUnitX(u), GetUnitY(u), VD_Z(GetUnitX(u), GetUnitY(u)) + 50.0 + GetUnitFlyHeight(u))
            endif
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

// a spell begins: not in chains
function HB_OnCast takes nothing returns boolean
    local integer i = 0
    local unit u
    if HB_ArN == 0 then
        return false
    endif
    set u = GetTriggerUnit()
    loop
        exitwhen i >= HB_ArN
        if HB_ArU[i] == u then
            call PauseUnit(u, true)
            call IssueImmediateOrderById(u, VD_OrdStop)
            call PauseUnit(u, false)
            if VD_Now >= HB_ArS[i] then
                set HB_ArS[i] = VD_Now + HB_ArD[i] + 1.5
                call VD_Hold(u, HB_ArD[i])
                call DestroyEffect(AddSpecialEffectTarget("@FX@WatchSnap.mdl", u, "origin"))
                call HB_Log(GetUnitName(u) + " struck down: a spell in chains")
            endif
            set i = HB_ArN
        endif
        set i = i + 1
    endloop
    set u = null
    return false
endfunction

//---- Round of the Watch: the glaive goes its round and comes home. HB_Gl*: C the captain, E the glaive, M the full moon around it, X Y where it is, A B its
// way each tick, K the ticks it still flies away from him (0: it comes home), H its number (whom it has cut on this way), D the damage
function HB_Glide takes integer i, real a returns nothing
    local real z = VD_Z(HB_GlX[i], HB_GlY[i]) + 60.0
    call BlzSetSpecialEffectPosition(HB_GlE[i], HB_GlX[i], HB_GlY[i], z)
    call BlzSetSpecialEffectYaw(HB_GlE[i], a)
    call BlzSetSpecialEffectPosition(HB_GlM[i], HB_GlX[i], HB_GlY[i], z)
    call BlzSetSpecialEffectYaw(HB_GlM[i], a)
endfunction

function HB_Round takes unit c, real tx, real ty, integer lv returns nothing
    local integer i = HB_GlN
    local real a = HB_Way(c, tx, ty)
    if i < 30 then
        set HB_GlC[i] = c
        set HB_GlX[i] = GetUnitX(c)
        set HB_GlY[i] = GetUnitY(c)
        set HB_GlE[i] = AddSpecialEffect("@FX@MoonGlaive.mdl", HB_GlX[i], HB_GlY[i])
        call BlzSetSpecialEffectScale(HB_GlE[i], 2.2)
        set HB_GlM[i] = AddSpecialEffect("@FX@RoundMoon.mdl", HB_GlX[i], HB_GlY[i])
        call HB_Glide(i, a)
        set HB_GlA[i] = 40.0 * Cos(a)
        set HB_GlB[i] = 40.0 * Sin(a)
        set HB_GlK[i] = R2I(@ROUND_L@ / 40.0)
        set HB_GlH[i] = HB_Serial()
        set HB_GlD[i] = @ROUND@ + SS_Bonus(c, 0.5)
        set HB_GlN = i + 1
    endif
endfunction

function HB_Rounds takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer n
    local unit c
    local real x
    local real y
    local real d
    local real a
    loop
        exitwhen i >= HB_GlN
        set c = HB_GlC[i]
        set d = 1000.0
        if HB_GlK[i] > 0 then
            set a = Atan2(HB_GlB[i], HB_GlA[i])
            set HB_GlK[i] = HB_GlK[i] - 1
            set HB_GlX[i] = HB_GlX[i] + HB_GlA[i]
            set HB_GlY[i] = HB_GlY[i] + HB_GlB[i]
            if ModuloInteger(HB_GlK[i], 5) == 0 then
                call HB_Sight(GetOwningPlayer(c), HB_GlX[i], HB_GlY[i], 350.0, 4.0)
            endif
            if HB_GlK[i] == 0 then
                // it turns, and cuts them all once more
                call FlushChildHashtable(HB_HT, HB_GlH[i])
                call HB_Play("@FX@MoonTurn.mdl", HB_GlX[i], HB_GlY[i], 0.0, 4.712, 1.0)
            endif
        else
            set x = GetUnitX(c) - HB_GlX[i]
            set y = GetUnitY(c) - HB_GlY[i]
            set a = Atan2(y, x)
            set d = SquareRoot(x * x + y * y)
            if d > 45.0 then
                set HB_GlX[i] = HB_GlX[i] + 40.0 * x / d
                set HB_GlY[i] = HB_GlY[i] + 40.0 * y / d
            endif
        endif
        if d <= 45.0 or d > 4000.0 or not VD_Alive(c) then
            call DestroyEffect(HB_GlE[i])
            call DestroyEffect(HB_GlM[i])
            call FlushChildHashtable(HB_HT, HB_GlH[i])
            set HB_GlN = HB_GlN - 1
            set HB_GlC[i] = HB_GlC[HB_GlN]
            set HB_GlE[i] = HB_GlE[HB_GlN]
            set HB_GlM[i] = HB_GlM[HB_GlN]
            set HB_GlX[i] = HB_GlX[HB_GlN]
            set HB_GlY[i] = HB_GlY[HB_GlN]
            set HB_GlA[i] = HB_GlA[HB_GlN]
            set HB_GlB[i] = HB_GlB[HB_GlN]
            set HB_GlK[i] = HB_GlK[HB_GlN]
            set HB_GlH[i] = HB_GlH[HB_GlN]
            set HB_GlD[i] = HB_GlD[HB_GlN]
            set HB_GlC[HB_GlN] = null
            set HB_GlE[HB_GlN] = null
            set HB_GlM[HB_GlN] = null
        else
            call HB_Glide(i, a)
            set n = VD_Foes(GetOwningPlayer(c), HB_GlX[i], HB_GlY[i], @ROUND_R@)
            set k = 0
            loop
                exitwhen k >= n
                if HB_Once(HB_GlH[i], VD_HtU[k]) then
                    if k < 10 then
                        call HB_Play("@FX@MoonCut.mdl", GetUnitX(VD_HtU[k]), GetUnitY(VD_HtU[k]), GetUnitFlyHeight(VD_HtU[k]), 4.712, 1.0)
                    endif
                    call BZ_Hurt(c, VD_HtU[k], HB_GlD[i])
                endif
                set k = k + 1
            endloop
            set i = i + 1
        endif
    endloop
    set c = null
endfunction

//---- On My Mark: with every third throw of his the archers near him loose at the same enemy (key 39: the throws since the last time)
function HB_Mark takes unit s, unit v, real d returns real
    local integer lv = GetUnitAbilityLevel(s, 'ABj3')
    local integer h = GetHandleId(s)
    local integer k
    local real far = 0.0
    local unit u
    if lv == 0 or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        return d
    endif
    set k = LoadInteger(HB_HT, h, 39) + 1
    if k < 3 then
        call SaveInteger(HB_HT, h, 39, k)
        return d
    endif
    call SaveInteger(HB_HT, h, 39, 0)
    set k = 0
    call GroupEnumUnitsInRange(HB_G3, GetUnitX(s), GetUnitY(s), @MARK_R@, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if k < R2I(@MARK_N@) and u != s and BZ_Friend(u, GetOwningPlayer(s)) and IsUnitType(u, UNIT_TYPE_RANGED_ATTACKER) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
            set k = k + 1
            set far = RMaxBJ(far, SquareRoot((GetUnitX(u) - GetUnitX(v)) * (GetUnitX(u) - GetUnitX(v)) + (GetUnitY(u) - GetUnitY(v)) * (GetUnitY(u) - GetUnitY(v))))
            call VD_Missile("@FX@MoonArrow.mdl", u, v, GetUnitX(u), GetUnitY(u), 1100.0, @MARK_A@, 1.0)
        endif
    endloop
    // three crescents close on it, and burst when the last of the arrows is there
    call VD_FxOn("@FX@MoonMark.mdl", v, "chest", 1.0, RMaxBJ(0.4, far / 1100.0 + 0.05))
    if k > 0 then
        call VD_HeroGo()
        call HB_Tag(s, "x" + I2S(k), 0.024)
    endif
    return d + @MARK@
endfunction

//---- The Night Patrol: seven riders in a wedge. HB_Pt*: C the captain, X Y where the first of them is, A which way they ride, K the ticks left, H its
// number (whom it has ridden down), D the damage, V how far they ride before the next piece of the night falls; E the riders, F the light they leave behind,
// eight places for each patrol
function HB_RiderX takes integer i, integer k returns real
    local real o = 90.0 * I2R(k - 3)
    return HB_PtX[i] - 0.5 * RAbsBJ(o) * Cos(HB_PtA[i]) - o * Sin(HB_PtA[i])
endfunction

function HB_RiderY takes integer i, integer k returns real
    local real o = 90.0 * I2R(k - 3)
    return HB_PtY[i] - 0.5 * RAbsBJ(o) * Sin(HB_PtA[i]) + o * Cos(HB_PtA[i])
endfunction

function HB_Patrol takes unit c, real tx, real ty returns nothing
    local integer i = HB_PtN
    local integer k = 0
    local real a = HB_Way(c, tx, ty)
    if i >= 12 then
        return
    endif
    set HB_PtC[i] = c
    set HB_PtX[i] = GetUnitX(c) - 350.0 * Cos(a)
    set HB_PtY[i] = GetUnitY(c) - 350.0 * Sin(a)
    set HB_PtA[i] = a
    set HB_PtK[i] = R2I(@PATROL_L@ / 36.0)
    set HB_PtH[i] = HB_Serial()
    set HB_PtD[i] = @PATROL@ + SS_Bonus(c, 2.0)
    set HB_PtV[i] = 0.0
    loop
        exitwhen k > 6
        set HB_PtE[i * 8 + k] = AddSpecialEffect("@RIDER@", HB_PtX[i], HB_PtY[i])
        call BlzSetSpecialEffectAlpha(HB_PtE[i * 8 + k], 0)
        call BlzSetSpecialEffectScale(HB_PtE[i * 8 + k], 1.05)
        call BlzSetSpecialEffectColorByPlayer(HB_PtE[i * 8 + k], GetOwningPlayer(c))
        call BlzSetSpecialEffectYaw(HB_PtE[i * 8 + k], a)
        // (each at a pace of its own)
        call BlzPlaySpecialEffectWithTimeScale(HB_PtE[i * 8 + k], ANIM_TYPE_WALK, 1.7 + 0.07 * I2R(ModuloInteger(k * 3, 7)))
        set HB_PtF[i * 8 + k] = null
        set k = k + 1
    endloop
    set HB_PtN = i + 1
    // the full moon rises behind him
    call HB_Play("@FX@PatrolMoon.mdl", GetUnitX(c), GetUnitY(c) + 230.0, 0.0, 4.712, 1.0)
endfunction

// the riders in their places, seen as much as alpha says
function HB_PatrolRides takes integer i, integer alpha returns nothing
    local integer k = 0
    local integer n
    local real x
    local real y
    loop
        exitwhen k > 6
        set n = i * 8 + k
        set x = HB_RiderX(i, k)
        set y = HB_RiderY(i, k)
        if RectContainsCoords(bj_mapInitialPlayableArea, x, y) then
            call BlzSetSpecialEffectPosition(HB_PtE[n], x, y, VD_Z(x, y))
            call BlzSetSpecialEffectAlpha(HB_PtE[n], alpha)
            if HB_PtF[n] == null then
                set HB_PtF[n] = AddSpecialEffect("@FX@PatrolTrail.mdl", x, y)
                call BlzSetSpecialEffectYaw(HB_PtF[n], HB_PtA[i])
            else
                call BlzSetSpecialEffectPosition(HB_PtF[n], x, y, VD_Z(x, y))
            endif
            if ModuloInteger(HB_PtK[i] + 2 * k, 8) == 0 then
                call HB_Play("@FX@PatrolPaws.mdl", x, y, 0.0, HB_PtA[i], 1.0)
            endif
        else
            call BlzSetSpecialEffectAlpha(HB_PtE[n], 0)
            if HB_PtF[n] != null then
                call DestroyEffect(HB_PtF[n])
                set HB_PtF[n] = null
            endif
        endif
        set k = k + 1
    endloop
    // the night falls over the way in front of them
    if 36.0 * I2R(R2I(@PATROL_L@ / 36.0) - HB_PtK[i]) >= HB_PtV[i] then
        set HB_PtV[i] = HB_PtV[i] + 300.0
        set x = HB_PtX[i] + 100.0 * Cos(HB_PtA[i])
        set y = HB_PtY[i] + 100.0 * Sin(HB_PtA[i])
        if RectContainsCoords(bj_mapInitialPlayableArea, x, y) then
            call HB_Play("@FX@PatrolNight.mdl", x, y, HB_Rise(x, y, 300.0), HB_PtA[i], 1.0)
        endif
    endif
endfunction

function HB_PatrolEnd takes integer i returns nothing
    local integer k = 0
    loop
        exitwhen k > 6
        call HB_Vanish(HB_PtE[i * 8 + k], HB_PtX[i], HB_PtY[i])
        if HB_PtF[i * 8 + k] != null then
            // (moon dust is all that stays)
            call HB_Play("@FX@MoonDust.mdl", HB_RiderX(i, k), HB_RiderY(i, k), 0.0, 4.712, 1.0)
            call DestroyEffect(HB_PtF[i * 8 + k])
        endif
        set HB_PtE[i * 8 + k] = HB_PtE[(HB_PtN - 1) * 8 + k]
        set HB_PtF[i * 8 + k] = HB_PtF[(HB_PtN - 1) * 8 + k]
        set HB_PtE[(HB_PtN - 1) * 8 + k] = null
        set HB_PtF[(HB_PtN - 1) * 8 + k] = null
        set k = k + 1
    endloop
    call FlushChildHashtable(HB_HT, HB_PtH[i])
    set HB_PtN = HB_PtN - 1
    set HB_PtC[i] = HB_PtC[HB_PtN]
    set HB_PtX[i] = HB_PtX[HB_PtN]
    set HB_PtY[i] = HB_PtY[HB_PtN]
    set HB_PtA[i] = HB_PtA[HB_PtN]
    set HB_PtK[i] = HB_PtK[HB_PtN]
    set HB_PtH[i] = HB_PtH[HB_PtN]
    set HB_PtD[i] = HB_PtD[HB_PtN]
    set HB_PtV[i] = HB_PtV[HB_PtN]
    set HB_PtC[HB_PtN] = null
endfunction

function HB_Patrols takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer n
    local real ca
    local real sa
    local real x
    local real y
    local real o
    local unit u
    loop
        exitwhen i >= HB_PtN
        set ca = Cos(HB_PtA[i])
        set sa = Sin(HB_PtA[i])
        set HB_PtX[i] = HB_PtX[i] + 36.0 * ca
        set HB_PtY[i] = HB_PtY[i] + 36.0 * sa
        set HB_PtK[i] = HB_PtK[i] - 1
        if HB_PtK[i] <= 0 then
            call HB_PatrolEnd(i)
        else
            call HB_PatrolRides(i, IMinBJ(235, 30 * IMinBJ(R2I(@PATROL_L@ / 36.0) - HB_PtK[i], HB_PtK[i])))
            set n = VD_Foes(GetOwningPlayer(HB_PtC[i]), HB_PtX[i], HB_PtY[i], 420.0)
            set k = 0
            loop
                exitwhen k >= n
                set u = VD_HtU[k]
                set x = GetUnitX(u) - HB_PtX[i]
                set y = GetUnitY(u) - HB_PtY[i]
                // o: how far beside the first rider, x: how far in front of the wedge there
                set o = y * ca - x * sa
                set x = x * ca + y * sa + 0.5 * RAbsBJ(o)
                if x > -90.0 and x < 80.0 and RAbsBJ(o) < @PATROL_W@ and not IsUnitType(u, UNIT_TYPE_FLYING) and HB_Once(HB_PtH[i], u) then
                    call BZ_Hurt(HB_PtC[i], u, HB_PtD[i])
                    if VD_Alive(u) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                        if IsUnitType(u, UNIT_TYPE_HERO) then
                            call HB_Fetter(u, HB_PtA[i], @PATROL_H@, @PATROL_S@, false)
                        else
                            call HB_Fetter(u, HB_PtA[i], @PATROL_T@, @PATROL_S@, false)
                        endif
                        // out of their way
                        if GetUnitDefaultMoveSpeed(u) > 0.0 then
                            if o < 0.0 then
                                call HB_Push(u, HB_PtA[i] - 1.1, 140.0, 0.0)
                            else
                                call HB_Push(u, HB_PtA[i] + 1.1, 140.0, 0.0)
                            endif
                        endif
                    endif
                endif
                set k = k + 1
            endloop
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---------------------------------------------------------------------------  Lady Vashj
//---- Out of Favour. HB_Of*: U who has fallen out of it, T until, L his life when last seen, E the crown that breaks over him, B when: the arrow is there
function HB_Disfavour takes unit u, real dur, real wait returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_OfN
        if HB_OfU[i] == u then
            set HB_OfT[i] = RMaxBJ(HB_OfT[i], VD_Now + dur)
            return
        endif
        set i = i + 1
    endloop
    if HB_OfN < 100 then
        set HB_OfU[HB_OfN] = u
        set HB_OfT[HB_OfN] = VD_Now + dur
        set HB_OfL[HB_OfN] = GetWidgetLife(u)
        set HB_OfB[HB_OfN] = VD_Now + wait
        set HB_OfE[HB_OfN] = null
        set HB_OfN = HB_OfN + 1
    endif
endfunction

function HB_Favours takes nothing returns nothing
    local integer i = 0
    local real h
    loop
        exitwhen i >= HB_OfN
        if VD_Now >= HB_OfT[i] or not VD_Alive(HB_OfU[i]) then
            if HB_OfE[i] != null then
                call DestroyEffect(HB_OfE[i])
            endif
            set HB_OfN = HB_OfN - 1
            set HB_OfU[i] = HB_OfU[HB_OfN]
            set HB_OfT[i] = HB_OfT[HB_OfN]
            set HB_OfL[i] = HB_OfL[HB_OfN]
            set HB_OfE[i] = HB_OfE[HB_OfN]
            set HB_OfB[i] = HB_OfB[HB_OfN]
            set HB_OfU[HB_OfN] = null
            set HB_OfE[HB_OfN] = null
        else
            if HB_OfE[i] == null and VD_Now >= HB_OfB[i] then
                set HB_OfE[i] = AddSpecialEffectTarget("@FX@FallenCrown.mdl", HB_OfU[i], "overhead")
            endif
            // nothing mends him: what came back since the last look goes again
            set h = GetWidgetLife(HB_OfU[i])
            if h > HB_OfL[i] then
                call SetWidgetLife(HB_OfU[i], HB_OfL[i])
            else
                set HB_OfL[i] = h
            endif
            set i = i + 1
        endif
    endloop
endfunction

//---- her reflections. HB_Mi*: C she, E the image, X Y, T until, A until when it plays the shot, H 0: it shoots when she does (The Queen's
// Mirror), else the number of its hall. M the mirror behind it, F where its glass looks: to the camera, turned by so much
function HB_Reflect takes unit c, real x, real y, real dur, integer hall, real turn returns nothing
    if HB_MiN >= 60 then
        return
    endif
    set HB_MiC[HB_MiN] = c
    set HB_MiX[HB_MiN] = x
    set HB_MiY[HB_MiN] = y
    set HB_MiT[HB_MiN] = VD_Now + dur
    set HB_MiA[HB_MiN] = 0.0
    set HB_MiH[HB_MiN] = hall
    set HB_MiE[HB_MiN] = AddSpecialEffect("@VASHJ@", x, y)
    call BlzSetSpecialEffectScale(HB_MiE[HB_MiN], 1.05)
    call BlzSetSpecialEffectColorByPlayer(HB_MiE[HB_MiN], GetOwningPlayer(c))
    call BlzSetSpecialEffectAlpha(HB_MiE[HB_MiN], 150)
    call BlzSetSpecialEffectYaw(HB_MiE[HB_MiN], GetUnitFacing(c) * bj_DEGTORAD)
    set HB_MiF[HB_MiN] = 4.712 + turn
    set HB_MiM[HB_MiN] = AddSpecialEffect("@FX@QueenMirror.mdl", x, y + 52.0)
    call BlzSetSpecialEffectYaw(HB_MiM[HB_MiN], HB_MiF[HB_MiN])
    set HB_MiN = HB_MiN + 1
endfunction

function HB_MirrorBreak takes integer i returns nothing
    call DestroyEffect(HB_MiM[i])
    call HB_Vanish(HB_MiE[i], HB_MiX[i], HB_MiY[i])
    set HB_MiN = HB_MiN - 1
    set HB_MiC[i] = HB_MiC[HB_MiN]
    set HB_MiE[i] = HB_MiE[HB_MiN]
    set HB_MiX[i] = HB_MiX[HB_MiN]
    set HB_MiY[i] = HB_MiY[HB_MiN]
    set HB_MiT[i] = HB_MiT[HB_MiN]
    set HB_MiA[i] = HB_MiA[HB_MiN]
    set HB_MiH[i] = HB_MiH[HB_MiN]
    set HB_MiM[i] = HB_MiM[HB_MiN]
    set HB_MiF[i] = HB_MiF[HB_MiN]
    set HB_MiC[HB_MiN] = null
    set HB_MiE[HB_MiN] = null
    set HB_MiM[HB_MiN] = null
endfunction

function HB_MirrorShot takes integer i, unit t, real d returns nothing
    call BlzSetSpecialEffectYaw(HB_MiE[i], Atan2(GetUnitY(t) - HB_MiY[i], GetUnitX(t) - HB_MiX[i]))
    call BlzPlaySpecialEffect(HB_MiE[i], ANIM_TYPE_ATTACK)
    set HB_MiA[i] = VD_Now + 0.7
    call HB_Play("@FX@GlassFlash.mdl", HB_MiX[i], HB_MiY[i] + 52.0, 0.0, HB_MiF[i], 1.0)
    call VD_Missile("@FX@RoseArrow.mdl", HB_MiC[i], t, HB_MiX[i], HB_MiY[i], 1100.0, d, 1.0)
endfunction

// she has struck v: her reflection strikes with her, v if it can reach it
function HB_Echoes takes unit c, unit v, real d returns nothing
    local integer i = 0
    local unit t
    loop
        exitwhen i >= HB_MiN
        if HB_MiC[i] == c and HB_MiH[i] == 0 then
            set t = v
            if not IsUnitInRangeXY(v, HB_MiX[i], HB_MiY[i], 750.0) or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
                set t = HB_Nearest(GetOwningPlayer(c), HB_MiX[i], HB_MiY[i], 700.0)
            endif
            if t != null then
                call HB_MirrorShot(i, t, d)
            endif
        endif
        set i = i + 1
    endloop
    set t = null
endfunction

//---- Hall of Mirrors. HB_Hl*: C she, X Y its middle, T until, V the next volley, H its number, E its floor
function HB_Hallway takes unit c returns nothing
    local integer i = 0
    // (light runs over the floor from mirror to mirror: the five places are always the same, the first one north of her)
    local real a = 0.5 * bj_PI
    local real turn
    if HB_HlN >= 20 then
        return
    endif
    set HB_HlC[HB_HlN] = c
    set HB_HlX[HB_HlN] = GetUnitX(c)
    set HB_HlY[HB_HlN] = GetUnitY(c)
    set HB_HlT[HB_HlN] = VD_Now + @HALL_T@
    set HB_HlV[HB_HlN] = VD_Now + 0.4
    set HB_HlK = HB_HlK + 1
    set HB_HlH[HB_HlN] = HB_HlK
    set HB_HlE[HB_HlN] = AddSpecialEffect("@FX@HallFloor.mdl", GetUnitX(c), GetUnitY(c))
    call BlzSetSpecialEffectZ(HB_HlE[HB_HlN], VD_Z(GetUnitX(c), GetUnitY(c)) + HB_Rise(GetUnitX(c), GetUnitY(c), @HALL_R@ + 50.0))
    call BlzSetSpecialEffectYaw(HB_HlE[HB_HlN], 4.712)
    set HB_HlN = HB_HlN + 1
    loop
        exitwhen i >= R2I(@HALL_N@)
        // each glass a little towards the middle
        set turn = 0.0
        if i == 1 then
            set turn = 0.349
        elseif i == 2 then
            set turn = 0.244
        elseif i == 3 then
            set turn = -0.244
        elseif i == 4 then
            set turn = -0.349
        endif
        call HB_Reflect(c, GetUnitX(c) + @HALL_R@ * Cos(a), GetUnitY(c) + @HALL_R@ * Sin(a), @HALL_T@, HB_HlK, turn)
        set a = a + 2.0 * bj_PI / @HALL_N@
        set i = i + 1
    endloop
endfunction

function HB_Volley takes integer h returns nothing
    local integer n = BZ_Foes(GetOwningPlayer(HB_HlC[h]), HB_HlX[h], HB_HlY[h], @HALL_R@ + 700.0)
    local integer i = 0
    local integer k
    local integer best
    local real d
    local real bd
    if n > 200 then
        set n = 200
    endif
    loop
        exitwhen i >= n
        set HB_HlS[i] = 0
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= HB_MiN
        if HB_MiH[i] == HB_HlH[h] then
            // the nearest enemy within 700 of it that no two others shoot at already
            set best = -1
            set bd = 490000.0
            set k = 0
            loop
                exitwhen k >= n
                if HB_HlS[k] < 2 then
                    set d = (GetUnitX(BZ_A[k]) - HB_MiX[i]) * (GetUnitX(BZ_A[k]) - HB_MiX[i]) + (GetUnitY(BZ_A[k]) - HB_MiY[i]) * (GetUnitY(BZ_A[k]) - HB_MiY[i])
                    if d < bd then
                        set bd = d
                        set best = k
                    endif
                endif
                set k = k + 1
            endloop
            if best >= 0 then
                set HB_HlS[best] = HB_HlS[best] + 1
                call HB_MirrorShot(i, BZ_A[best], @HALL_D@ + SS_Bonus(HB_HlC[h], 0.1))
            endif
        endif
        set i = i + 1
    endloop
endfunction

function HB_Mirrors takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_HlN
        if VD_Now >= HB_HlT[i] or not VD_Alive(HB_HlC[i]) then
            call DestroyEffect(HB_HlE[i])
            set HB_HlN = HB_HlN - 1
            set HB_HlC[i] = HB_HlC[HB_HlN]
            set HB_HlX[i] = HB_HlX[HB_HlN]
            set HB_HlY[i] = HB_HlY[HB_HlN]
            set HB_HlT[i] = HB_HlT[HB_HlN]
            set HB_HlV[i] = HB_HlV[HB_HlN]
            set HB_HlH[i] = HB_HlH[HB_HlN]
            set HB_HlE[i] = HB_HlE[HB_HlN]
            set HB_HlC[HB_HlN] = null
            set HB_HlE[HB_HlN] = null
        else
            if VD_Now >= HB_HlV[i] then
                set HB_HlV[i] = HB_HlV[i] + 0.8
                call HB_Volley(i)
            endif
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= HB_MiN
        if VD_Now >= HB_MiT[i] or not VD_Alive(HB_MiC[i]) then
            call HB_MirrorBreak(i)
        else
            if HB_MiA[i] > 0.0 and VD_Now >= HB_MiA[i] then
                set HB_MiA[i] = 0.0
                call BlzPlaySpecialEffect(HB_MiE[i], ANIM_TYPE_STAND)
            endif
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Dath'Remar Sunstrider
function HB_Wave takes unit c, real tx, real ty, integer lv returns nothing
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    local real b
    local integer n
    local integer i = 0
    local unit u
    if (tx - x) * (tx - x) + (ty - y) * (ty - y) > 400.0 then
        set a = Atan2(ty - y, tx - x)
    endif
    // a hand of light as great as the place it sweeps
    call HB_Play("@FX@RoyalHand.mdl", x, y, HB_Rise(x, y, 480.0), a, 1.0)
    set n = VD_Foes(GetOwningPlayer(c), x, y, 600.0)
    loop
        exitwhen i >= n
        set u = VD_HtU[i]
        set b = Atan2(GetUnitY(u) - y, GetUnitX(u) - x)
        if Cos(b - a) > 0.75 or IsUnitInRange(u, c, 110.0) then
            call BZ_Hurt(c, u, @WAVE@ + SS_Bonus(c, 1.0))
            if VD_Alive(u) and GetUnitDefaultMoveSpeed(u) > 0.0 and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                call HB_Push(u, b, @WAVE_L@, @WAVE_S@)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

//---- Wellspring. HB_Sp*: C he, U the spring, M / W mana for friends / water for the Well a second; V whom it feeds, L a thread of light to each of them,
// eight places for each spring
function HB_SpringEnd takes integer i returns nothing
    local integer k = 0
    set HB_SpN = HB_SpN - 1
    loop
        exitwhen k > 7
        if HB_SpV[i * 8 + k] != null then
            call DestroyLightning(HB_SpL[i * 8 + k])
        endif
        set HB_SpV[i * 8 + k] = HB_SpV[HB_SpN * 8 + k]
        set HB_SpL[i * 8 + k] = HB_SpL[HB_SpN * 8 + k]
        set HB_SpV[HB_SpN * 8 + k] = null
        set HB_SpL[HB_SpN * 8 + k] = null
        set k = k + 1
    endloop
    set HB_SpC[i] = HB_SpC[HB_SpN]
    set HB_SpU[i] = HB_SpU[HB_SpN]
    set HB_SpM[i] = HB_SpM[HB_SpN]
    set HB_SpW[i] = HB_SpW[HB_SpN]
    set HB_SpC[HB_SpN] = null
    set HB_SpU[HB_SpN] = null
endfunction

function HB_Spring takes unit c, real x, real y, integer lv returns nothing
    local integer i = 0
    local unit u
    // one spring for each magister
    loop
        exitwhen i >= HB_SpN
        if HB_SpC[i] == c then
            set u = HB_SpU[i]
            call HB_SpringEnd(i)
            if VD_Alive(u) then
                call KillUnit(u)
            endif
        else
            set i = i + 1
        endif
    endloop
    if HB_SpN < 30 then
        set u = CreateUnit(GetOwningPlayer(c), 'hB17', x, y, 270.0)
        if lv > 1 then
            call BZ_Scale(u, @SPRING_L@ / @SPRING_L1@, 1.0, true, false)
        endif
        call UnitApplyTimedLife(u, 'BTLF', @SPRING_T@)
        // (its basin rises out of the ground, then the water)
        call SetUnitAnimation(u, "birth")
        call QueueUnitAnimation(u, "stand")
        set HB_SpC[HB_SpN] = c
        set HB_SpU[HB_SpN] = u
        set HB_SpM[HB_SpN] = @SPRING_M@
        set HB_SpW[HB_SpN] = @SPRING_W@
        set HB_SpN = HB_SpN + 1
    endif
    set u = null
endfunction

// the threads of light of the spring i: they follow whom they feed
function HB_Threads takes integer i returns nothing
    local integer k = i * 8
    local integer n = k + 7
    local real x = GetUnitX(HB_SpU[i])
    local real y = GetUnitY(HB_SpU[i])
    local real z = VD_Z(x, y) + 118.0
    loop
        exitwhen k > n
        if GetUnitTypeId(HB_SpV[k]) != 0 then
            call MoveLightningEx(HB_SpL[k], true, x, y, z, GetUnitX(HB_SpV[k]), GetUnitY(HB_SpV[k]), VD_Z(GetUnitX(HB_SpV[k]), GetUnitY(HB_SpV[k])) + 50.0 + GetUnitFlyHeight(HB_SpV[k]))
        endif
        set k = k + 1
    endloop
endfunction

function HB_Thirsty takes integer i, unit u returns boolean
    return VD_Alive(u) and not IsUnitHidden(u) and IsUnitInRange(u, HB_SpU[i], @SPRING_R@) and GetUnitState(u, UNIT_STATE_MANA) < GetUnitState(u, UNIT_STATE_MAX_MANA) - 1.0
endfunction

// u lacks mana: a thread for it, if it has none and there is a place
function HB_ThreadTo takes integer i, unit u returns nothing
    local integer k = i * 8
    local integer n = k + 7
    local integer free = -1
    loop
        exitwhen k > n
        if HB_SpV[k] == u then
            return
        endif
        if free < 0 and HB_SpV[k] == null then
            set free = k
        endif
        set k = k + 1
    endloop
    if free >= 0 then
        set HB_SpV[free] = u
        set HB_SpL[free] = AddLightningEx("DRAM", true, GetUnitX(HB_SpU[i]), GetUnitY(HB_SpU[i]), VD_Z(GetUnitX(HB_SpU[i]), GetUnitY(HB_SpU[i])) + 118.0, GetUnitX(u), GetUnitY(u), VD_Z(GetUnitX(u), GetUnitY(u)) + 50.0 + GetUnitFlyHeight(u))
        call SetLightningColor(HB_SpL[free], 0.45, 0.8, 1.0, 0.45)
    endif
endfunction

// ten times a second; give (every fifth time): mana and water
function HB_Springs takes boolean give returns nothing
    local integer i = 0
    local integer k
    local player p
    local unit u
    loop
        exitwhen i >= HB_SpN
        if not VD_Alive(HB_SpU[i]) then
            call HB_SpringEnd(i)
        else
            if give then
                set p = GetOwningPlayer(HB_SpU[i])
                // whoever has gone or has enough lets go of his thread
                set k = i * 8
                loop
                    exitwhen k > i * 8 + 7
                    if HB_SpV[k] != null and not HB_Thirsty(i, HB_SpV[k]) then
                        call DestroyLightning(HB_SpL[k])
                        set HB_SpL[k] = null
                        set HB_SpV[k] = null
                    endif
                    set k = k + 1
                endloop
                call GroupEnumUnitsInRange(HB_G3, GetUnitX(HB_SpU[i]), GetUnitY(HB_SpU[i]), @SPRING_R@, null)
                loop
                    set u = FirstOfGroup(HB_G3)
                    exitwhen u == null
                    call GroupRemoveUnit(HB_G3, u)
                    if BZ_Friend(u, p) and HB_HasMana(u) then
                        if HB_Thirsty(i, u) then
                            call HB_ThreadTo(i, u)
                        endif
                        call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 0.5 * HB_SpM[i])
                    endif
                endloop
                set k = GetPlayerId(p)
                if HB_HaN[k] > 0 then
                    call HB_Give(k, 0.5 * HB_SpW[i])
                endif
            endif
            call HB_Threads(i)
            set i = i + 1
        endif
    endloop
    set p = null
endfunction

//---- Like the Sun. HB_Su*: C he, X Y the blade in the ground, T until, F the flares it still has, E the sun: its mosaic on the ground is as wide as it burns,
// Z so high it lies
function HB_Sunrise takes unit c, real x, real y returns nothing
    if HB_SuN < 20 then
        set HB_SuC[HB_SuN] = c
        set HB_SuX[HB_SuN] = x
        set HB_SuY[HB_SuN] = y
        set HB_SuT[HB_SuN] = VD_Now + @SUN_T@
        set HB_SuF[HB_SuN] = R2I(@FLARE_N@)
        set HB_SuZ[HB_SuN] = HB_Rise(x, y, @SUN_R@)
        set HB_SuE[HB_SuN] = AddSpecialEffect("@FX@RoyalSun.mdl", x, y)
        call BlzSetSpecialEffectZ(HB_SuE[HB_SuN], VD_Z(x, y) + HB_SuZ[HB_SuN])
        call BlzSetSpecialEffectYaw(HB_SuE[HB_SuN], 4.712)
        set HB_SuN = HB_SuN + 1
    endif
endfunction

function HB_Suns takes boolean pulse returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_SuN
        if VD_Now >= HB_SuT[i] or not VD_Alive(HB_SuC[i]) then
            call DestroyEffect(HB_SuE[i])
            set HB_SuN = HB_SuN - 1
            set HB_SuC[i] = HB_SuC[HB_SuN]
            set HB_SuX[i] = HB_SuX[HB_SuN]
            set HB_SuY[i] = HB_SuY[HB_SuN]
            set HB_SuT[i] = HB_SuT[HB_SuN]
            set HB_SuF[i] = HB_SuF[HB_SuN]
            set HB_SuZ[i] = HB_SuZ[HB_SuN]
            set HB_SuE[i] = HB_SuE[HB_SuN]
            set HB_SuC[HB_SuN] = null
            set HB_SuE[HB_SuN] = null
        else
            if pulse then
                call BZ_Blast(HB_SuC[i], HB_SuX[i], HB_SuY[i], @SUN_R@, 0.5 * @SUN_D@ + SS_Bonus(HB_SuC[i], 1.0 / @SUN_T@), 0, 0.0, null)
            endif
            set i = i + 1
        endif
    endloop
endfunction

//---- a spell of c: Felo'melorn drinks from it, a sun near it flares
function HB_CastNear takes unit c returns nothing
    local integer i = 0
    local integer k
    local integer j
    local boolean planted
    local unit u
    if IsUnitType(c, UNIT_TYPE_STRUCTURE) then
        return
    endif
    loop
        exitwhen i >= HB_SuN
        if HB_SuF[i] > 0 and IsUnitAlly(c, GetOwningPlayer(HB_SuC[i])) and IsUnitInRangeXY(c, HB_SuX[i], HB_SuY[i], 800.0) then
            set HB_SuF[i] = HB_SuF[i] - 1
            call HB_Play("@FX@SunFlare.mdl", HB_SuX[i], HB_SuY[i], HB_SuZ[i], 4.712, 1.0)
            call VD_Blast(HB_SuC[i], HB_SuX[i], HB_SuY[i], @SUN_R@, @FLARE@, 0.1, 0, null)
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= HB_HrN
        set u = HB_HrU[i]
        if GetUnitAbilityLevel(u, 'ABd3') > 0 and VD_Alive(u) and IsUnitAlly(c, GetOwningPlayer(u)) and IsUnitInRange(c, u, 800.0) then
            // (while the blade is in the ground nothing gathers in it)
            set planted = false
            set j = 0
            loop
                exitwhen j >= HB_SuN
                if HB_SuC[j] == u then
                    set planted = true
                endif
                set j = j + 1
            endloop
            set k = LoadInteger(HB_HT, GetHandleId(u), 35)
            if not planted and k < R2I(@EMBER_N@) then
                set k = k + 1
                call SaveInteger(HB_HT, GetHandleId(u), 35, k)
                if k == 1 then
                    call SaveEffectHandle(HB_HT, GetHandleId(u), 36, AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIfb\\AIfbTarget.mdl", u, "weapon"))
                else
                    call DestroyEffect(LoadEffectHandle(HB_HT, GetHandleId(u), 44))
                endif
                // as many little suns circle him (a model for each number)
                call SaveEffectHandle(HB_HT, GetHandleId(u), 44, AddSpecialEffectTarget("@FX@Suns" + I2S(k) + ".mdl", u, "origin"))
                call BlzSetSpecialEffectScale(LoadEffectHandle(HB_HT, GetHandleId(u), 36), 0.8 + 0.15 * I2R(k))
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function HB_EmberOut takes unit s returns nothing
    local integer h = GetHandleId(s)
    if LoadInteger(HB_HT, h, 35) > 0 then
        call RemoveSavedInteger(HB_HT, h, 35)
        call DestroyEffect(LoadEffectHandle(HB_HT, h, 36))
        call RemoveSavedHandle(HB_HT, h, 36)
        call DestroyEffect(LoadEffectHandle(HB_HT, h, 44))
        call RemoveSavedHandle(HB_HT, h, 44)
    endif
endfunction

// all charges at once: the wound that v takes besides (half of it for those around it)
function HB_Ember takes unit s, unit v returns real
    local integer k = LoadInteger(HB_HT, GetHandleId(s), 35)
    local integer lv = GetUnitAbilityLevel(s, 'ABd3')
    local real d
    local unit u
    if k == 0 then
        return 0.0
    endif
    call HB_EmberOut(s)
    if lv == 0 then
        return 0.0
    endif
    set d = I2R(k) * @EMBER@
    // the blow cuts a phoenix of fire out of the air, the greater the more charges it had
    call HB_Play("@FX@PhoenixSlash.mdl", GetUnitX(v), GetUnitY(v), GetUnitFlyHeight(v), Atan2(GetUnitY(v) - GetUnitY(s), GetUnitX(v) - GetUnitX(s)), 0.68 + 0.04 * I2R(k))
    call GroupEnumUnitsInRange(HB_G3, GetUnitX(v), GetUnitY(v), 200.0, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if u != v and BZ_Foe(u, GetOwningPlayer(s)) then
            call HB_Defer(s, u, 0.5 * d)
        endif
    endloop
    return d
endfunction

//---------------------------------------------------------------------------  Illidan Stormrage
// a blow of magic that sounds like a fist
function HB_Punch takes unit c, unit t, real d returns nothing
    if d > 0.0 and GetWidgetLife(t) > 0.405 then
        set BZ_Busy = true
        call UnitDamageTarget(c, t, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WOOD_MEDIUM_BASH)
        set BZ_Busy = false
    endif
endfunction

// a fist of light: it comes from where c stands and bursts on v. Violet and blue in turn: the ley lines and the Well
function HB_FistFx takes unit c, unit v, real size returns nothing
    local real a = Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c))
    local real x = GetUnitX(v) - 10.0 * Cos(a) + GetRandomReal(-10.0, 10.0)
    local real y = GetUnitY(v) - 10.0 * Sin(a) + GetRandomReal(-10.0, 10.0)
    local effect e = AddSpecialEffect("@FX@FistBlow.mdl", x, y)
    call BlzSetSpecialEffectScale(e, size)
    call BlzSetSpecialEffectYaw(e, a + GetRandomReal(-0.3, 0.3))
    call BlzSetSpecialEffectZ(e, VD_Z(x, y) + GetUnitFlyHeight(v) + GetRandomReal(32.0, 78.0))
    set HB_Blue = not HB_Blue
    if HB_Blue then
        call BlzSetSpecialEffectColor(e, 140, 204, 255)
    else
        call BlzSetSpecialEffectColor(e, 255, 184, 255)
    endif
    call DestroyEffect(e)
    set e = null
endfunction

//---- what the eye still sees of him where he has been. HB_Im*: E the image, X Y where, K the ticks it has left
function HB_Image takes unit c, subanimtype s returns nothing
    if HB_ImN < 60 then
        set HB_ImX[HB_ImN] = GetUnitX(c)
        set HB_ImY[HB_ImN] = GetUnitY(c)
        set HB_ImE[HB_ImN] = AddSpecialEffect("@ILLIDAN@", HB_ImX[HB_ImN], HB_ImY[HB_ImN])
        call BlzSetSpecialEffectScale(HB_ImE[HB_ImN], 1.05)
        call BlzSetSpecialEffectColorByPlayer(HB_ImE[HB_ImN], GetOwningPlayer(c))
        call BlzSetSpecialEffectColor(HB_ImE[HB_ImN], 160, 100, 255)
        call BlzSetSpecialEffectAlpha(HB_ImE[HB_ImN], 150)
        call BlzSetSpecialEffectYaw(HB_ImE[HB_ImN], GetUnitFacing(c) * bj_DEGTORAD)
        call BlzSetSpecialEffectZ(HB_ImE[HB_ImN], VD_Z(GetUnitX(c), GetUnitY(c)) + GetUnitFlyHeight(c))
        call BlzSpecialEffectAddSubAnimation(HB_ImE[HB_ImN], s)
        call BlzPlaySpecialEffect(HB_ImE[HB_ImN], ANIM_TYPE_SPELL)
        set HB_ImK[HB_ImN] = 11
        set HB_ImN = HB_ImN + 1
    endif
endfunction

function HB_Images takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_ImN
        set HB_ImK[i] = HB_ImK[i] - 1
        if HB_ImK[i] <= 0 then
            call HB_Vanish(HB_ImE[i], HB_ImX[i], HB_ImY[i])
            set HB_ImN = HB_ImN - 1
            set HB_ImE[i] = HB_ImE[HB_ImN]
            set HB_ImX[i] = HB_ImX[HB_ImN]
            set HB_ImY[i] = HB_ImY[HB_ImN]
            set HB_ImK[i] = HB_ImK[HB_ImN]
            set HB_ImE[HB_ImN] = null
        else
            call BlzSetSpecialEffectAlpha(HB_ImE[i], 14 * HB_ImK[i])
            set i = i + 1
        endif
    endloop
endfunction

// how far u can go from (x, y) along a, at most d: the farthest open place, 0 when there is none
function HB_Far takes unit u, real x, real y, real a, real d returns real
    loop
        exitwhen d < 40.0
        if VD_Open(u, x + d * Cos(a), y + d * Sin(a)) then
            return d
        endif
        set d = d - 32.0
    endloop
    return 0.0
endfunction

//---- Ley Rush. HB_Ru*: C he, X Y where he is, A B his way each tick, K the ticks left, W the ticks until he starts (a unit that is moved while it
// casts forgets the cooldown), -1 on his way, H its number (whom he has struck), D the damage, S how long the last one is stunned, E the light around him
function HB_Rush takes unit c, real tx, real ty, integer lv returns nothing
    local real r = 0.0
    local integer i = HB_RuN
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a = HB_Way(c, tx, ty)
    local real d = HB_Far(c, x, y, a, RMinBJ(@RUSH_R@, SquareRoot((tx - x) * (tx - x) + (ty - y) * (ty - y))))
    if i < 30 then
        set HB_RuC[i] = c
        set HB_RuX[i] = x
        set HB_RuY[i] = y
        set HB_RuK[i] = IMaxBJ(1, R2I(d / 72.0 + 0.9))
        set HB_RuA[i] = d * Cos(a) / I2R(HB_RuK[i])
        set HB_RuB[i] = d * Sin(a) / I2R(HB_RuK[i])
        set HB_RuF[i] = a
        set HB_RuW[i] = 2
        set HB_RuH[i] = HB_Serial()
        set HB_RuD[i] = @RUSH@ + SS_Bonus(c, 1.0)
        set HB_RuS[i] = @RUSH_S@
        set HB_RuE[i] = null
        set HB_RuN = i + 1
        // the ley line lights up before he starts: pieces 200 long, the last one ends where he will stand
        loop
            exitwhen r > d - 40.0
            set x = RMinBJ(r, RMaxBJ(0.0, d - 200.0))
            call HB_Play("@FX@LeyLine.mdl", HB_RuX[i] + x * Cos(a), HB_RuY[i] + x * Sin(a), HB_Rise(HB_RuX[i] + x * Cos(a), HB_RuY[i] + x * Sin(a), 150.0), a, 1.0)
            set r = r + 200.0
        endloop
    endif
endfunction

function HB_RushEnd takes integer i returns nothing
    if HB_RuW[i] < 0 then
        call PZ_Ex(HB_RuC[i], false, "HB_Rush")
        call DestroyEffect(HB_RuE[i])
    endif
    call FlushChildHashtable(HB_HT, HB_RuH[i])
    set HB_RuN = HB_RuN - 1
    set HB_RuC[i] = HB_RuC[HB_RuN]
    set HB_RuX[i] = HB_RuX[HB_RuN]
    set HB_RuY[i] = HB_RuY[HB_RuN]
    set HB_RuK[i] = HB_RuK[HB_RuN]
    set HB_RuA[i] = HB_RuA[HB_RuN]
    set HB_RuB[i] = HB_RuB[HB_RuN]
    set HB_RuF[i] = HB_RuF[HB_RuN]
    set HB_RuW[i] = HB_RuW[HB_RuN]
    set HB_RuH[i] = HB_RuH[HB_RuN]
    set HB_RuD[i] = HB_RuD[HB_RuN]
    set HB_RuS[i] = HB_RuS[HB_RuN]
    set HB_RuE[i] = HB_RuE[HB_RuN]
    set HB_RuC[HB_RuN] = null
    set HB_RuE[HB_RuN] = null
endfunction

// he is there: the enemy in front of him goes down
function HB_RushLast takes unit c, integer i returns nothing
    local unit u = HB_Nearest(GetOwningPlayer(c), HB_RuX[i] + 60.0 * Cos(HB_RuF[i]), HB_RuY[i] + 60.0 * Sin(HB_RuF[i]), 190.0)
    local real s = HB_RuS[i]
    if u != null then
        if HB_Once(HB_RuH[i], u) then
            call HB_Punch(c, u, HB_RuD[i])
        endif
        call HB_FistFx(c, u, 1.5)
    endif
    call HB_Play("@FX@LeyStop.mdl", HB_RuX[i], HB_RuY[i], HB_Rise(HB_RuX[i], HB_RuY[i], 150.0), HB_RuF[i], 1.0)
    call SetUnitPosition(c, HB_RuX[i], HB_RuY[i])
    call HB_RushEnd(i)
    call SetUnitAnimation(c, "attack slam")
    call QueueUnitAnimation(c, "stand ready")
    if u != null and VD_Alive(u) then
        if not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
            call VD_Hold(u, s)
        endif
        call IssueTargetOrder(c, "attack", u)
    endif
    set u = null
endfunction

function HB_Rushes takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer n
    local unit c
    loop
        exitwhen i >= HB_RuN
        set c = HB_RuC[i]
        if not VD_Alive(c) or not IsUnitInRangeXY(c, HB_RuX[i], HB_RuY[i], 150.0) then
            // he fell, or something carried him off
            call HB_RushEnd(i)
        elseif HB_RuW[i] > 0 then
            set HB_RuW[i] = HB_RuW[i] - 1
            if HB_RuW[i] == 0 then
                set HB_RuW[i] = -1
                call PZ_Ex(c, true, "HB_Rush")
                call SetUnitAnimation(c, "spell throw")
                set HB_RuE[i] = AddSpecialEffect("@FX@LeyRush.mdl", HB_RuX[i], HB_RuY[i])
                call BlzSetSpecialEffectYaw(HB_RuE[i], HB_RuF[i])
            endif
            set i = i + 1
        else
            set HB_RuX[i] = HB_RuX[i] + HB_RuA[i]
            set HB_RuY[i] = HB_RuY[i] + HB_RuB[i]
            call SetUnitX(c, HB_RuX[i])
            call SetUnitY(c, HB_RuY[i])
            call BlzSetSpecialEffectPosition(HB_RuE[i], HB_RuX[i], HB_RuY[i], VD_Z(HB_RuX[i], HB_RuY[i]))
            set HB_RuK[i] = HB_RuK[i] - 1
            if ModuloInteger(HB_RuK[i], 2) == 0 then
                call HB_Image(c, SUBANIM_TYPE_THROW)
                // his signs burn on behind him
                call HB_Play("@FX@LeyTrail.mdl", HB_RuX[i] - 72.0 * Cos(HB_RuF[i]), HB_RuY[i] - 72.0 * Sin(HB_RuF[i]), 0.0, HB_RuF[i], 1.0)
            endif
            set n = VD_Foes(GetOwningPlayer(c), HB_RuX[i], HB_RuY[i], 135.0)
            set k = 0
            loop
                exitwhen k >= n
                if HB_Once(HB_RuH[i], VD_HtU[k]) then
                    if k < 6 then
                        call HB_FistFx(c, VD_HtU[k], 1.0)
                    endif
                    call HB_Punch(c, VD_HtU[k], HB_RuD[i])
                endif
                set k = k + 1
            endloop
            if HB_RuK[i] <= 0 then
                call HB_RushLast(c, i)
            else
                set i = i + 1
            endif
        endif
    endloop
    set c = null
endfunction

//---- thrown into the air. HB_Up*: U who, K the ticks
function HB_Lift takes unit u returns nothing
    local integer i = 0
    if IsUnitType(u, UNIT_TYPE_FLYING) or HB_UpN >= 60 then
        return
    endif
    loop
        exitwhen i >= HB_UpN
        if HB_UpU[i] == u then
            return
        endif
        set i = i + 1
    endloop
    if UnitAddAbility(u, 'Amrf') then
        call UnitRemoveAbility(u, 'Amrf')
    endif
    set HB_UpU[HB_UpN] = u
    set HB_UpK[HB_UpN] = 0
    set HB_UpN = HB_UpN + 1
endfunction

function HB_Lifts takes nothing returns nothing
    local integer i = 0
    local real f
    loop
        exitwhen i >= HB_UpN
        set HB_UpK[i] = HB_UpK[i] + 1
        set f = I2R(HB_UpK[i]) / 20.0
        if HB_UpK[i] >= 20 or GetUnitTypeId(HB_UpU[i]) == 0 then
            call SetUnitFlyHeight(HB_UpU[i], GetUnitDefaultFlyHeight(HB_UpU[i]), 0.0)
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(HB_UpU[i]), GetUnitY(HB_UpU[i])))
            set HB_UpN = HB_UpN - 1
            set HB_UpU[i] = HB_UpU[HB_UpN]
            set HB_UpK[i] = HB_UpK[HB_UpN]
            set HB_UpU[HB_UpN] = null
        else
            call SetUnitFlyHeight(HB_UpU[i], GetUnitDefaultFlyHeight(HB_UpU[i]) + 1100.0 * f * (1.0 - f), 0.0)
            set i = i + 1
        endif
    endloop
endfunction

//---- Hundred Fists: seven blows in a second, the eighth from below. HB_Fu*: C he, T whom, K the ticks since the first, D the damage of a blow (the last
// one: two), S how long the last one stuns, E the arms of light behind him
function HB_Flurry takes unit c, unit t, integer lv returns nothing
    local integer i = HB_FuN
    if i < 30 then
        set HB_FuC[i] = c
        set HB_FuT[i] = t
        set HB_FuK[i] = 0
        set HB_FuD[i] = (@FLURRY@ + SS_Bonus(c, 1.0)) / 9.0
        set HB_FuS[i] = @FLURRY_S@
        set HB_FuE[i] = null
        set HB_FuN = i + 1
    endif
endfunction

// the enemies beside t feel half of the blow
function HB_FlurryWide takes unit c, unit t, real d returns nothing
    local real a = Atan2(GetUnitY(t) - GetUnitY(c), GetUnitX(t) - GetUnitX(c))
    local integer n = VD_Foes(GetOwningPlayer(c), GetUnitX(c) + 110.0 * Cos(a), GetUnitY(c) + 110.0 * Sin(a), @FLURRY_R@)
    local integer one = GetRandomInt(0, IMaxBJ(n - 1, 0))
    local integer k = 0
    loop
        exitwhen k >= n
        if VD_HtU[k] != t then
            if k == one then
                call HB_FistFx(c, VD_HtU[k], 0.8)
            endif
            call BZ_Hurt(c, VD_HtU[k], d)
        endif
        set k = k + 1
    endloop
endfunction

function HB_Flurries takes nothing returns nothing
    local integer i = 0
    local integer k
    local unit c
    local unit t
    loop
        exitwhen i >= HB_FuN
        set c = HB_FuC[i]
        set k = HB_FuK[i] + 1
        set HB_FuK[i] = k
        if VD_Alive(c) and k <= 36 and GetUnitCurrentOrder(c) == HB_OrdFists and (not VD_Alive(HB_FuT[i]) or IsUnitHidden(HB_FuT[i]) or not IsUnitInRange(c, HB_FuT[i], 350.0)) then
            // whoever stands nearest gets the rest
            set HB_FuT[i] = HB_Nearest(GetOwningPlayer(c), GetUnitX(c) + 60.0 * Cos(GetUnitFacing(c) * bj_DEGTORAD), GetUnitY(c) + 60.0 * Sin(GetUnitFacing(c) * bj_DEGTORAD), 220.0)
            if HB_FuT[i] == null then
                call IssueImmediateOrderById(c, VD_OrdStop)
            endif
        endif
        set t = HB_FuT[i]
        if k > 36 or t == null or not VD_Alive(c) or GetUnitCurrentOrder(c) != HB_OrdFists then
            if k > 100 and GetUnitCurrentOrder(c) == HB_OrdFists then
                call IssueImmediateOrderById(c, VD_OrdStop)
            endif
            if HB_FuE[i] != null then
                call DestroyEffect(HB_FuE[i])
            endif
            set HB_FuN = HB_FuN - 1
            set HB_FuE[i] = HB_FuE[HB_FuN]
            set HB_FuE[HB_FuN] = null
            set HB_FuC[i] = HB_FuC[HB_FuN]
            set HB_FuT[i] = HB_FuT[HB_FuN]
            set HB_FuK[i] = HB_FuK[HB_FuN]
            set HB_FuD[i] = HB_FuD[HB_FuN]
            set HB_FuS[i] = HB_FuS[HB_FuN]
            set HB_FuC[HB_FuN] = null
            set HB_FuT[HB_FuN] = null
        else
            if k == 1 then
                // (from its first blow: the clock below strikes with it)
                call SetUnitAnimation(c, "spell channel")
                set HB_FuE[i] = AddSpecialEffectTarget("@FX@FistFan.mdl", c, "origin")
            elseif k == 28 then
                call SetUnitAnimation(c, "attack slam")
            elseif k == 36 then
                // from below: the ley line under them breaks out of the ground
                call HB_Play("@FX@LeyGeyser.mdl", GetUnitX(t), GetUnitY(t), HB_Rise(GetUnitX(t), GetUnitY(t), 120.0), 0.0, 1.0)
                call HB_FlurryWide(c, t, HB_FuD[i])
                call HB_Punch(c, t, 2.0 * HB_FuD[i])
                if VD_Alive(t) and not IsUnitType(t, UNIT_TYPE_MAGIC_IMMUNE) then
                    call VD_Hold(t, HB_FuS[i])
                    call HB_Lift(t)
                endif
            elseif k < 28 and ModuloInteger(k, 4) == 2 then
                call HB_FistFx(c, t, 1.0)
                call HB_FlurryWide(c, t, 0.5 * HB_FuD[i])
                call HB_Punch(c, t, HB_FuD[i])
                if not IsUnitType(t, UNIT_TYPE_MAGIC_IMMUNE) then
                    call VD_Hold(t, 0.5)
                endif
            endif
            set i = i + 1
        endif
    endloop
    set c = null
    set t = null
endfunction

//---- Spellfists: after a spell his next three blows are fast, and the third shakes the ground (keys 40 the blows left, 41 until, 42 43 the light on
// his hands)
function HB_FistsOut takes unit c returns nothing
    local integer h = GetHandleId(c)
    if HaveSavedInteger(HB_HT, h, 40) then
        call RemoveSavedInteger(HB_HT, h, 40)
        call DestroyEffect(LoadEffectHandle(HB_HT, h, 42))
        call DestroyEffect(LoadEffectHandle(HB_HT, h, 43))
        call RemoveSavedHandle(HB_HT, h, 42)
        call RemoveSavedHandle(HB_HT, h, 43)
        call UnitRemoveAbility(c, 'ABih')
        call AddUnitAnimationProperties(c, "slam", false)
    endif
endfunction

function HB_FistsOn takes unit c returns nothing
    local integer h = GetHandleId(c)
    local integer lv = GetUnitAbilityLevel(c, 'ABi3')
    if lv == 0 then
        return
    endif
    if not HaveSavedInteger(HB_HT, h, 40) then
        call SaveEffectHandle(HB_HT, h, 42, AddSpecialEffectTarget("@FX@FistLight.mdl", c, "hand left"))
        call SaveEffectHandle(HB_HT, h, 43, AddSpecialEffectTarget("@FX@FistLight.mdl", c, "hand right"))
        call UnitAddAbility(c, 'ABih')
    endif
    call SetUnitAbilityLevel(c, 'ABih', lv)
    call SaveInteger(HB_HT, h, 40, 3)
    call SaveReal(HB_HT, h, 41, VD_Now + @FIST_T@)
    call AddUnitAnimationProperties(c, "slam", false)
endfunction

function HB_Shock takes unit s, unit v, integer lv returns nothing
    local unit u
    call HB_Play("@FX@FistShock.mdl", GetUnitX(v), GetUnitY(v), HB_Rise(GetUnitX(v), GetUnitY(v), @SHOCK_R@), 4.712, 1.0)
    call GroupEnumUnitsInRange(HB_G3, GetUnitX(v), GetUnitY(v), @SHOCK_R@, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if BZ_Foe(u, GetOwningPlayer(s)) then
            call HB_Defer(s, u, @SHOCK@ + SS_Bonus(s, 0.5))
            call BZ_Slow(u, 1, @SHOCK_T@)
        endif
    endloop
endfunction

// a blow of his
function HB_Fist takes unit s, unit v, real d returns real
    local integer lv = GetUnitAbilityLevel(s, 'ABi3')
    local integer h = GetHandleId(s)
    local integer k = LoadInteger(HB_HT, h, 40)
    if lv == 0 then
        return d
    endif
    if k > 0 then
        call HB_FistFx(s, v, 0.9)
        if k == 1 then
            call HB_FistsOut(s)
            call HB_Shock(s, v, lv)
        else
            call SaveInteger(HB_HT, h, 40, k - 1)
            if k == 2 then
                // the third comes from below
                call AddUnitAnimationProperties(s, "slam", true)
            endif
        endif
    endif
    return d + @FIST@
endfunction

//---- Fist of Eternity. HB_Lp*: C he, X Y where he leaps from, A B the way to the place, K the ticks (he leaves the ground at 0 and strikes it at 22), D
// the damage
function HB_Eternity takes unit c, real tx, real ty returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(c))
    local integer i = HB_LpN
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a = HB_Way(c, tx, ty)
    local real d = HB_Far(c, x, y, a, SquareRoot((tx - x) * (tx - x) + (ty - y) * (ty - y)))
    local real w = 0.0
    if i >= 20 then
        return
    endif
    if HB_HaN[p] > 0 then
        // the Well gives what it can
        set w = RMinBJ(HB_W[p], @ETERNITY_W@)
        set HB_W[p] = HB_W[p] - w
        call HB_Show(p)
        call HB_Tag(c, "+" + I2S(R2I(@ETERNITY_F@ * w)), 0.026)
        call HB_BigFx("war3mapImported\\Highborne\\FX_SoulDischargeBlue.mdl", x, y, 1.2, 2.0)
    endif
    set HB_LpC[i] = c
    set HB_LpX[i] = x
    set HB_LpY[i] = y
    set HB_LpA[i] = d * Cos(a)
    set HB_LpB[i] = d * Sin(a)
    set HB_LpK[i] = -2
    set HB_LpD[i] = @ETERNITY@ + @ETERNITY_F@ * w + SS_Bonus(c, 2.0)
    set HB_LpN = i + 1
    // nothing touches him before he is down again
    call HB_HeroAdd(c)
    call SaveReal(HB_HT, GetHandleId(c), 33, VD_Now + 1.4)
    call SaveReal(HB_HT, GetHandleId(c), 34, 1.0)
    call HB_Log("Fist of Eternity: " + R2S(w) + " water, " + R2S(HB_LpD[i]) + " damage")
endfunction

function HB_LeapEnd takes integer i returns nothing
    if HB_LpK[i] >= 0 then
        call SetUnitFlyHeight(HB_LpC[i], GetUnitDefaultFlyHeight(HB_LpC[i]), 0.0)
        call PZ_Ex(HB_LpC[i], false, "HB_Leap")
    endif
    set HB_LpN = HB_LpN - 1
    set HB_LpC[i] = HB_LpC[HB_LpN]
    set HB_LpX[i] = HB_LpX[HB_LpN]
    set HB_LpY[i] = HB_LpY[HB_LpN]
    set HB_LpA[i] = HB_LpA[HB_LpN]
    set HB_LpB[i] = HB_LpB[HB_LpN]
    set HB_LpK[i] = HB_LpK[HB_LpN]
    set HB_LpD[i] = HB_LpD[HB_LpN]
    set HB_LpC[HB_LpN] = null
endfunction

// his fist strikes the ground at (x, y)
function HB_LeapDown takes unit c, real x, real y, real d returns nothing
    local integer n = VD_Foes(GetOwningPlayer(c), x, y, @ETERNITY_R@)
    local integer k = 0
    local unit u
    call SetUnitX(c, x)
    call SetUnitY(c, y)
    call SetUnitFlyHeight(c, GetUnitDefaultFlyHeight(c), 0.0)
    call SaveReal(HB_HT, GetHandleId(c), 33, 0.0)
    call TerrainDeformCrater(x, y, @ETERNITY_R@, 45.0, 450, false)
    loop
        exitwhen k >= n
        set u = VD_HtU[k]
        call BZ_Hurt(c, u, d)
        if VD_Alive(u) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                call VD_Hold(u, @ETERNITY_H@)
            else
                call VD_Hold(u, @ETERNITY_S@)
            endif
            if GetUnitDefaultMoveSpeed(u) > 0.0 then
                call HB_Push(u, Atan2(GetUnitY(u) - y, GetUnitX(u) - x), 180.0, 0.0)
            endif
        endif
        set k = k + 1
    endloop
    set u = null
endfunction

function HB_Leaps takes nothing returns nothing
    local integer i = 0
    local integer k
    local real f
    local real x
    local real y
    local unit c
    loop
        exitwhen i >= HB_LpN
        set c = HB_LpC[i]
        set k = HB_LpK[i] + 1
        if not VD_Alive(c) then
            call HB_LeapEnd(i)
        elseif k > 29 then
            call HB_LeapEnd(i)
            call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        else
            set HB_LpK[i] = k
            set x = HB_LpX[i] + HB_LpA[i]
            set y = HB_LpY[i] + HB_LpB[i]
            if k == 0 then
                call PZ_Ex(c, true, "HB_Leap")
                if UnitAddAbility(c, 'Amrf') then
                    call UnitRemoveAbility(c, 'Amrf')
                endif
                call SetUnitAnimation(c, "spell slam")
                call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(c), GetUnitY(c)))
            elseif k == 22 then
                call HB_LeapDown(c, x, y, HB_LpD[i])
            elseif k > 0 and k < 22 then
                set f = I2R(k) / 22.0
                call SetUnitX(c, HB_LpX[i] + HB_LpA[i] * f)
                call SetUnitY(c, HB_LpY[i] + HB_LpB[i] * f)
                call SetUnitFlyHeight(c, GetUnitDefaultFlyHeight(c) + 1800.0 * f * (1.0 - f), 0.0)
                if ModuloInteger(k, 4) == 1 then
                    call HB_Image(c, SUBANIM_TYPE_SLAM)
                endif
                if k == 11 then
                    // the Well turns in the sky above him, and the great fist comes out of it: it is down when he is (its back to the camera)
                    call HB_Play("@FX@Eternity.mdl", x, y, HB_Rise(x, y, @ETERNITY_R@), 4.712, 1.0)
                endif
            endif
            set i = i + 1
        endif
    endloop
    set c = null
endfunction

//---------------------------------------------------------------------------  their clocks
// what the fast clock has to do
function HB_Moving takes nothing returns integer
    return HB_ArN + HB_PuN + HB_FyN + HB_GlN + HB_PtN + HB_RuN + HB_FuN + HB_LpN + HB_UpN + HB_ImN
endfunction

// 25 times a second, only while somebody is in chains, thrown, on his way, or something flies
function HB_HeroFast takes nothing returns nothing
    if HB_RuN > 0 then
        call HB_Rushes()
    endif
    if HB_FuN > 0 then
        call HB_Flurries()
    endif
    if HB_LpN > 0 then
        call HB_Leaps()
    endif
    if HB_PtN > 0 then
        call HB_Patrols()
    endif
    if HB_GlN > 0 then
        call HB_Rounds()
    endif
    if HB_PuN > 0 then
        call HB_Pushes()
    endif
    if HB_UpN > 0 then
        call HB_Lifts()
    endif
    if HB_ArN > 0 then
        call HB_Arrests()
    endif
    if HB_FyN > 0 then
        call HB_Flies()
    endif
    if HB_ImN > 0 then
        call HB_Images()
    endif
    if HB_Moving() == 0 then
        call PauseTimer(HB_Hq)
        set HB_HqOn = false
    endif
endfunction

function HB_HeroGo takes nothing returns nothing
    if not HB_HqOn and HB_Moving() > 0 then
        set HB_HqOn = true
        call TimerStart(HB_Hq, 0.04, true, function HB_HeroFast)
    endif
endfunction

// ten times a second while somebody plays the Highborne
function HB_HeroTick takes nothing returns nothing
    local integer i = 0
    local unit u
    set HB_HrK = HB_HrK + 1
    if HB_DfN > 0 then
        call HB_Deferred()
    endif
    if HB_OfN > 0 then
        call HB_Favours()
    endif
    if HB_MiN + HB_HlN > 0 then
        call HB_Mirrors()
        // (the arrows fly on the clock of the Void's heroes)
        call VD_HeroGo()
    endif
    if HB_SuN > 0 then
        call HB_Suns(ModuloInteger(HB_HrK, 5) == 0)
    endif
    if HB_FgN > 0 then
        call HB_Sights()
    endif
    if HB_SpN > 0 then
        call HB_Springs(ModuloInteger(HB_HrK, 5) == 1)
    endif
    if ModuloInteger(HB_HrK, 5) == 2 then
        loop
            exitwhen i >= HB_HrN
            set u = HB_HrU[i]
            if GetUnitTypeId(u) == 0 then
                set HB_HrN = HB_HrN - 1
                set HB_HrU[i] = HB_HrU[HB_HrN]
                set HB_HrU[HB_HrN] = null
            else
                // the Spellfists do not wait for ever
                if LoadInteger(HB_HT, GetHandleId(u), 40) > 0 and VD_Now > LoadReal(HB_HT, GetHandleId(u), 41) then
                    call HB_FistsOut(u)
                endif
                set i = i + 1
            endif
        endloop
        set u = null
    endif
    call HB_HeroGo()
endfunction

//---------------------------------------------------------------------------  what they change in a wound
// a blow of one of the four
function HB_HeroBlow takes unit s, unit v, integer t, real d returns real
    local integer lv
    if t == 'HH01' then
        return HB_Mark(s, v, d)
    elseif t == 'HH03' then
        return d + HB_Ember(s, v)
    elseif t == 'HH04' then
        return HB_Fist(s, v, d)
    elseif HB_MiN > 0 then
        set lv = GetUnitAbilityLevel(s, 'ABv2')
        if lv > 0 then
            call HB_Echoes(s, v, d * @MIRROR@)
            call VD_HeroGo()
        endif
    endif
    return d
endfunction

// Borrowed Splendour: some blows falter, and whoever struck stands in awe
function HB_Splendour takes unit s, unit v, real d returns real
    local integer lv = GetUnitAbilityLevel(v, 'ABv3')
    if lv == 0 or not IsUnitEnemy(s, GetOwningPlayer(v)) or GetRandomReal(0.0, 1.0) >= @SPLENDOUR@ then
        return d
    endif
    if not IsUnitType(s, UNIT_TYPE_STRUCTURE) and VD_Alive(s) then
        if IsUnitType(s, UNIT_TYPE_HERO) then
            call HB_Awe(s, 0.5 * @AWE_T@, "@FX@AweStars.mdl")
        else
            call HB_Awe(s, @AWE_T@, "@FX@AweStars.mdl")
        endif
    endif
    // the fan of light behind her flares up, twice a second at most
    if VD_Now >= LoadReal(HB_HT, GetHandleId(v), 46) then
        call SaveReal(HB_HT, GetHandleId(v), 46, VD_Now + 0.5)
        call DestroyEffect(AddSpecialEffectTarget("@FX@FanFlare.mdl", v, "origin"))
    endif
    return 0.0
endfunction

// Illidan in the air: nothing wounds him
function HB_Shielded takes unit v, real d returns real
    local integer k = GetHandleId(v)
    if LoadReal(HB_HT, k, 33) > VD_Now then
        set d = d * (1.0 - LoadReal(HB_HT, k, 34))
    endif
    return d
endfunction

//---------------------------------------------------------------------------  their spells
// true: it was one of these
function HB_HeroSpell takes integer id returns boolean
    local unit c
    local unit t
    local integer lv
    local real x
    local real y
    if id != 'ABj1' and id != 'ABj2' and id != 'ABj4' and id != 'ABv1' and id != 'ABv2' and id != 'ABv4' and id != 'ABd1' and id != 'ABd2' and id != 'ABd4' and id != 'ABi1' and id != 'ABi2' and id != 'ABi4' then
        return false
    endif
    set c = GetTriggerUnit()
    set t = GetSpellTargetUnit()
    set lv = GetUnitAbilityLevel(c, id)
    set x = GetSpellTargetX()
    set y = GetSpellTargetY()
    if (id == 'ABj1' or id == 'ABv1' or id == 'ABi2') and IsUnitType(t, UNIT_TYPE_MAGIC_IMMUNE) then
        set x = @ARREST_M@
        if id == 'ABv1' then
            set x = @FAVOUR_M@
        elseif id == 'ABi2' then
            set x = @FLURRY_M@
            // (a moment later he stops striking at nothing)
            if HB_FuN < 30 then
                call HB_Flurry(c, t, lv)
                set HB_FuK[HB_FuN - 1] = 100
            endif
        endif
        call HB_Refuse(c, id, x, "It is immune to spells.")
    elseif id == 'ABj1' then
        call HB_Arrest(c, t, lv)
    elseif id == 'ABj2' then
        call HB_Round(c, x, y, lv)
    elseif id == 'ABj4' then
        call HB_Patrol(c, x, y)
    elseif id == 'ABv1' then
        set x = GetUnitX(t) - GetUnitX(c)
        set y = GetUnitY(t) - GetUnitY(c)
        call HB_Disfavour(t, @FAVOUR_T@, SquareRoot(x * x + y * y) / 1300.0)
        call VD_Missile("@FX@RoseArrow.mdl", c, t, GetUnitX(c), GetUnitY(c), 1300.0, @FAVOUR@ + SS_Bonus(c, 1.0), 1.3)
        call VD_HeroGo()
    elseif id == 'ABv2' then
        call HB_Reflect(c, x, y, @MIRROR_T@, 0, 0.0)
    elseif id == 'ABv4' then
        call HB_Hallway(c)
    elseif id == 'ABd1' then
        call HB_Wave(c, x, y, lv)
    elseif id == 'ABd2' then
        call HB_Spring(c, x, y, lv)
    elseif id == 'ABd4' then
        call HB_Sunrise(c, x, y)
    else
        // Illidan: his fists keep something of each of his spells
        call HB_FistsOn(c)
        if id == 'ABi1' then
            call HB_Rush(c, x, y, lv)
        elseif id == 'ABi2' then
            call HB_Flurry(c, t, lv)
        else
            call HB_Eternity(c, x, y)
        endif
    endif
    call HB_HeroGo()
    set c = null
    set t = null
    return true
endfunction
