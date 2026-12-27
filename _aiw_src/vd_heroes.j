//===========================================================================
//  The heroes of the Void (vd_data.py: HERO has the numbers). Each fights the way the lore tells of him, 2026-12-27:
//    Nhallish   tears a soul out of its body, and it drifts to him unless the body catches it; calls up those who fell around him;
//               fights one enemy alone in a realm where nobody else can touch them; binds souls, so that the wound of one hurts all
//    Anomalus   makes rifts that can be torn down: they carry units, bear mana wraiths, take the blows meant for him and at last tear
//               the world apart with him
//    Azeroth    the world-soul in the hands of the Void: bleeds azerite that mends her friends, sings enemies out of their ranks, and
//               the ground she walks is blight for a while (the beasts heal and do not starve on it)
//    Dimensius  turns gravity over, swallows units and grows with all that dies near him; a dead star rolls where he points
//  Keys of a unit in VD_HT: 30 / 31 its soul is gone until / share of its damage lost, 32 its soul came back: stronger until,
//  33 / 34 alone with (handle) / until, 35 place among the bound souls + 1, 36 lifted until, 37 known to VD_Hr*, 40 / 41 / 42
//  Dimensius: food, strength it gave him, strength to be taken when he lives again. Parent 77 (no unit): corners of the ground.
//===========================================================================

//---- what flies: it follows t and strikes when it arrives
function VD_Missile takes string path, unit c, unit t, real x, real y, real speed, real d, real scale returns nothing
    if VD_MiN >= 150 then
        return
    endif
    set VD_MiE[VD_MiN] = AddSpecialEffect(path, x, y)
    if scale != 1.0 then
        call BlzSetSpecialEffectScale(VD_MiE[VD_MiN], scale)
    endif
    set VD_MiC[VD_MiN] = c
    set VD_MiU[VD_MiN] = t
    set VD_MiX[VD_MiN] = x
    set VD_MiY[VD_MiN] = y
    set VD_MiV[VD_MiN] = speed * 0.04
    set VD_MiD[VD_MiN] = d
    set VD_MiN = VD_MiN + 1
endfunction

function VD_Missiles takes nothing returns nothing
    local integer i = 0
    local real x
    local real y
    local real d
    loop
        exitwhen i >= VD_MiN
        set x = GetUnitX(VD_MiU[i]) - VD_MiX[i]
        set y = GetUnitY(VD_MiU[i]) - VD_MiY[i]
        set d = SquareRoot(x * x + y * y)
        if not VD_Alive(VD_MiU[i]) or d <= VD_MiV[i] + 20.0 then
            if VD_Alive(VD_MiU[i]) then
                call BZ_Hurt(VD_MiC[i], VD_MiU[i], VD_MiD[i])
            endif
            call DestroyEffect(VD_MiE[i])
            set VD_MiN = VD_MiN - 1
            set VD_MiE[i] = VD_MiE[VD_MiN]
            set VD_MiC[i] = VD_MiC[VD_MiN]
            set VD_MiU[i] = VD_MiU[VD_MiN]
            set VD_MiX[i] = VD_MiX[VD_MiN]
            set VD_MiY[i] = VD_MiY[VD_MiN]
            set VD_MiV[i] = VD_MiV[VD_MiN]
            set VD_MiD[i] = VD_MiD[VD_MiN]
            set VD_MiE[VD_MiN] = null
            set VD_MiC[VD_MiN] = null
            set VD_MiU[VD_MiN] = null
        else
            set VD_MiX[i] = VD_MiX[i] + x / d * VD_MiV[i]
            set VD_MiY[i] = VD_MiY[i] + y / d * VD_MiV[i]
            call BlzSetSpecialEffectPosition(VD_MiE[i], VD_MiX[i], VD_MiY[i], VD_Z(VD_MiX[i], VD_MiY[i]) + 70.0)
            call BlzSetSpecialEffectYaw(VD_MiE[i], Atan2(y, x))
            set i = i + 1
        endif
    endloop
endfunction

// BZ_Foes with a list of its own (VD_HtU): a wound can wake something that looks for enemies too
function VD_Foes takes player p, real x, real y, real r returns integer
    local integer n = IMinBJ(BZ_Foes(p, x, y, r), 400)
    local integer i = 0
    loop
        exitwhen i >= n
        set VD_HtU[i] = BZ_A[i]
        set i = i + 1
    endloop
    return n
endfunction

// a wound handed on in the midst of another: the flag of the first one stays as it was
function VD_Pass takes unit s, unit v, real d returns nothing
    local boolean b = BZ_Busy
    call BZ_Hurt(s, v, d)
    set BZ_Busy = b
endfunction

//---- u is struck down: it can do nothing for dur seconds. VD_Hd*: U, T until, E the stars over it (used by the Highborne's heroes too)
function VD_Hold takes unit u, real dur returns nothing
    local integer i = 0
    if not VD_Alive(u) or dur <= 0.0 then
        return
    endif
    loop
        exitwhen i >= VD_HdN
        if VD_HdU[i] == u then
            set VD_HdT[i] = RMaxBJ(VD_HdT[i], VD_Now + dur)
            return
        endif
        set i = i + 1
    endloop
    if VD_HdN < 100 then
        call IssueImmediateOrderById(u, VD_OrdStop)
        call PZ_Ex(u, true, "VD_Hold")
        set VD_HdU[VD_HdN] = u
        set VD_HdT[VD_HdN] = VD_Now + dur
        set VD_HdE[VD_HdN] = AddSpecialEffectTarget("Abilities\\Spells\\Human\\Thunderclap\\ThunderclapTarget.mdl", u, "overhead")
        set VD_HdN = VD_HdN + 1
    endif
endfunction

function VD_Holds takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= VD_HdN
        if VD_Now >= VD_HdT[i] or not VD_Alive(VD_HdU[i]) then
            if GetUnitTypeId(VD_HdU[i]) != 0 then
                call PZ_Ex(VD_HdU[i], false, "VD_Holds")
            endif
            call DestroyEffect(VD_HdE[i])
            set VD_HdN = VD_HdN - 1
            set VD_HdU[i] = VD_HdU[VD_HdN]
            set VD_HdT[i] = VD_HdT[VD_HdN]
            set VD_HdE[i] = VD_HdE[VD_HdN]
            set VD_HdU[VD_HdN] = null
            set VD_HdE[VD_HdN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Nhallish
//---- Soul Shred. VD_So*: V the body, C who tore the soul out, X Y where it is, S the ticks it is still flung (0: it drifts to him,
// -1: it is no longer there), A B its way while it is flung, T until, H what it heals, E the soul, W the curse on the body, L the
// line between the two
function VD_SoulOff takes integer i returns nothing
    if VD_SoS[i] >= 0 then
        call DestroyEffect(VD_SoE[i])
        call DestroyLightning(VD_SoL[i])
        set VD_SoE[i] = null
        set VD_SoL[i] = null
        set VD_SoS[i] = -1
    endif
endfunction

function VD_SoulDrop takes integer i returns nothing
    call VD_SoulOff(i)
    call DestroyEffect(VD_SoW[i])
    set VD_SoN = VD_SoN - 1
    set VD_SoV[i] = VD_SoV[VD_SoN]
    set VD_SoC[i] = VD_SoC[VD_SoN]
    set VD_SoX[i] = VD_SoX[VD_SoN]
    set VD_SoY[i] = VD_SoY[VD_SoN]
    set VD_SoS[i] = VD_SoS[VD_SoN]
    set VD_SoA[i] = VD_SoA[VD_SoN]
    set VD_SoB[i] = VD_SoB[VD_SoN]
    set VD_SoT[i] = VD_SoT[VD_SoN]
    set VD_SoH[i] = VD_SoH[VD_SoN]
    set VD_SoE[i] = VD_SoE[VD_SoN]
    set VD_SoW[i] = VD_SoW[VD_SoN]
    set VD_SoL[i] = VD_SoL[VD_SoN]
    set VD_SoV[VD_SoN] = null
    set VD_SoC[VD_SoN] = null
    set VD_SoE[VD_SoN] = null
    set VD_SoW[VD_SoN] = null
    set VD_SoL[VD_SoN] = null
endfunction

// the soul is in its body again; caught by the body itself it comes back angry
function VD_SoulBack takes integer i, boolean caught returns nothing
    local integer k = GetHandleId(VD_SoV[i])
    call SaveReal(VD_HT, k, 30, 0.0)
    if caught then
        call SaveReal(VD_HT, k, 32, VD_Now + @BACK_T@)
        set VD_GrowT = RMaxBJ(VD_GrowT, VD_Now + @BACK_T@)
        call VD_FxOn("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", VD_SoV[i], "overhead", 1.0, @BACK_T@)
        call VD_Log(GetUnitName(VD_SoV[i]) + " caught its soul")
    endif
    call VD_SoulOff(i)
    set VD_SoT[i] = 0.0
endfunction

function VD_SoulTear takes unit c, unit t, integer lv returns nothing
    local real a = bj_DEGTORAD * GetRandomReal(60.0, 120.0)
    local integer i = 0
    local integer k = GetHandleId(t)
    // (there is only one soul in a body)
    loop
        exitwhen i >= VD_SoN
        if VD_SoV[i] == t then
            call VD_SoulDrop(i)
        else
            set i = i + 1
        endif
    endloop
    call VD_Bolt("DRAL", GetUnitX(t), GetUnitY(t), 60.0, GetUnitX(c), GetUnitY(c), 80.0, 0.5)
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", t, "origin"))
    call BZ_Hurt(c, t, @SHRED@ + SS_Bonus(c, 1.0))
    if not VD_Alive(t) then
        // the body is gone: the soul is his
        call BZ_Heal(c, @SOUL_H@)
        return
    endif
    if VD_SoN >= 40 then
        return
    endif
    if GetRandomInt(0, 1) == 0 then
        set a = -a
    endif
    set a = a + Atan2(GetUnitY(c) - GetUnitY(t), GetUnitX(c) - GetUnitX(t))
    call SaveReal(VD_HT, k, 30, VD_Now + @SOUL_T@)
    call SaveReal(VD_HT, k, 31, @WEAK@)
    set VD_SoV[VD_SoN] = t
    set VD_SoC[VD_SoN] = c
    set VD_SoX[VD_SoN] = GetUnitX(t)
    set VD_SoY[VD_SoN] = GetUnitY(t)
    set VD_SoS[VD_SoN] = 10
    set VD_SoA[VD_SoN] = 0.1 * @FLUNG@ * Cos(a)
    set VD_SoB[VD_SoN] = 0.1 * @FLUNG@ * Sin(a)
    set VD_SoT[VD_SoN] = VD_Now + @SOUL_T@
    set VD_SoH[VD_SoN] = @SOUL_H@
    set VD_SoE[VD_SoN] = AddSpecialEffect("Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl", GetUnitX(t), GetUnitY(t))
    call BlzSetSpecialEffectScale(VD_SoE[VD_SoN], 1.3)
    set VD_SoW[VD_SoN] = AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Curse\\CurseTarget.mdl", t, "overhead")
    set VD_SoL[VD_SoN] = AddLightningEx("SPLK", true, GetUnitX(t), GetUnitY(t), 60.0, GetUnitX(t), GetUnitY(t), 60.0)
    call SetLightningColor(VD_SoL[VD_SoN], 0.7, 0.4, 1.0, 0.8)
    set VD_SoN = VD_SoN + 1
endfunction

function VD_SoulStep takes integer i returns nothing
    local unit c = VD_SoC[i]
    local unit v = VD_SoV[i]
    local real dx = GetUnitX(c) - VD_SoX[i]
    local real dy = GetUnitY(c) - VD_SoY[i]
    local real d = RMaxBJ(1.0, SquareRoot(dx * dx + dy * dy))
    if VD_SoS[i] > 0 then
        set VD_SoS[i] = VD_SoS[i] - 1
        set VD_SoX[i] = VD_SoX[i] + VD_SoA[i]
        set VD_SoY[i] = VD_SoY[i] + VD_SoB[i]
    elseif not VD_Alive(c) then
        // nobody calls it any more
        call VD_SoulBack(i, false)
    elseif VD_Alive(v) and IsUnitInRangeXY(v, VD_SoX[i], VD_SoY[i], 90.0) then
        call VD_SoulBack(i, true)
    elseif d < 110.0 then
        call BZ_Heal(c, VD_SoH[i])
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        call VD_Tag(c, "+" + I2S(R2I(VD_SoH[i])), 0.024)
        call VD_SoulOff(i)
    else
        set VD_SoX[i] = VD_SoX[i] + dx / d * 0.04 * @SOUL_V@
        set VD_SoY[i] = VD_SoY[i] + dy / d * 0.04 * @SOUL_V@
    endif
    if VD_SoS[i] >= 0 then
        call BlzSetSpecialEffectPosition(VD_SoE[i], VD_SoX[i], VD_SoY[i], VD_Z(VD_SoX[i], VD_SoY[i]) + 70.0)
        call BlzSetSpecialEffectYaw(VD_SoE[i], Atan2(dy, dx))
        if VD_Alive(v) then
            call MoveLightningEx(VD_SoL[i], true, VD_SoX[i], VD_SoY[i], VD_Z(VD_SoX[i], VD_SoY[i]) + 80.0, GetUnitX(v), GetUnitY(v), VD_Z(GetUnitX(v), GetUnitY(v)) + GetUnitFlyHeight(v) + 60.0)
        else
            call SetLightningColor(VD_SoL[i], 0.0, 0.0, 0.0, 0.0)
        endif
    endif
    set c = null
    set v = null
endfunction

//---- Exhume. VD_Gr*: where somebody fell and when, the last sixty
function VD_Grave takes real x, real y returns nothing
    set VD_GrX[VD_GrI] = x
    set VD_GrY[VD_GrI] = y
    set VD_GrT[VD_GrI] = VD_Now
    set VD_GrI = VD_GrI + 1
    if VD_GrI >= 60 then
        set VD_GrI = 0
    endif
endfunction

// each of those who fell near him strikes an enemy, at most three strike the same one; false: there is no enemy
function VD_Exhume takes unit c, integer lv returns boolean
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real gx
    local real gy
    local real d = @EXHUME@ + SS_Bonus(c, 0.25)
    local integer n = BZ_Foes(GetOwningPlayer(c), x, y, 1000.0)
    local integer most = IMinBJ(R2I(@EXHUME_N@), 3 * n)
    local integer k = 0
    local integer j = 0
    local integer i = VD_GrI
    if n == 0 then
        return false
    endif
    loop
        exitwhen j >= 60 or k >= most
        set i = i - 1
        if i < 0 then
            set i = 59
        endif
        if VD_GrT[i] > 0.0 and VD_Now - VD_GrT[i] < @GRAVE_T@ then
            set gx = VD_GrX[i]
            set gy = VD_GrY[i]
            if (gx - x) * (gx - x) + (gy - y) * (gy - y) < 810000.0 then
                set VD_GrT[i] = 0.0
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", gx, gy))
                call VD_Missile("Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl", c, BZ_A[ModuloInteger(k, n)], gx, gy, 550.0, d, 0.9)
                set k = k + 1
            endif
        endif
        set j = j + 1
    endloop
    // the dead are never far from him
    loop
        exitwhen k >= IMinBJ(3, most)
        set gx = GetRandomReal(0.0, 2.0 * bj_PI)
        set gy = y + 220.0 * Sin(gx)
        set gx = x + 220.0 * Cos(gx)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", gx, gy))
        call VD_Missile("Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl", c, BZ_A[ModuloInteger(k, n)], gx, gy, 550.0, d, 0.9)
        set k = k + 1
    endloop
    call VD_Log("Exhume: " + I2S(k) + " dead rise against " + I2S(n) + " enemies")
    return true
endfunction

//---- Planar Shift. VD_Sh*: C he, V the enemy, T until, G he has yet to step to it, E F the veils over the two
function VD_ShiftEnd takes integer i returns nothing
    call SaveReal(VD_HT, GetHandleId(VD_ShC[i]), 34, 0.0)
    call SaveReal(VD_HT, GetHandleId(VD_ShV[i]), 34, 0.0)
    call DestroyEffect(VD_ShE[i])
    call DestroyEffect(VD_ShF[i])
    if not VD_ShG[i] then
        call SetUnitVertexColor(VD_ShC[i], 255, 255, 255, 255)
    endif
    set VD_ShN = VD_ShN - 1
    set VD_ShC[i] = VD_ShC[VD_ShN]
    set VD_ShV[i] = VD_ShV[VD_ShN]
    set VD_ShT[i] = VD_ShT[VD_ShN]
    set VD_ShG[i] = VD_ShG[VD_ShN]
    set VD_ShE[i] = VD_ShE[VD_ShN]
    set VD_ShF[i] = VD_ShF[VD_ShN]
    set VD_ShC[VD_ShN] = null
    set VD_ShV[VD_ShN] = null
    set VD_ShE[VD_ShN] = null
    set VD_ShF[VD_ShN] = null
endfunction

function VD_Shift takes unit c, unit t, real dur returns nothing
    local integer i = 0
    // (whoever is in such a realm leaves it for the new one)
    loop
        exitwhen i >= VD_ShN
        if VD_ShC[i] == c or VD_ShC[i] == t or VD_ShV[i] == c or VD_ShV[i] == t then
            call VD_ShiftEnd(i)
        else
            set i = i + 1
        endif
    endloop
    if VD_ShN < 30 then
        set VD_ShC[VD_ShN] = c
        set VD_ShV[VD_ShN] = t
        set VD_ShT[VD_ShN] = VD_Now + dur
        set VD_ShG[VD_ShN] = true
        set VD_ShN = VD_ShN + 1
    endif
endfunction

function VD_Shifts takes nothing returns nothing
    local integer i = 0
    local unit c
    local unit t
    local real a
    loop
        exitwhen i >= VD_ShN
        set c = VD_ShC[i]
        set t = VD_ShV[i]
        if VD_Now >= VD_ShT[i] or not VD_Alive(c) or not VD_Alive(t) then
            call VD_ShiftEnd(i)
        else
            if VD_ShG[i] then
                // (a moment after the spell: a unit that is moved while it casts forgets the cooldown)
                set VD_ShG[i] = false
                set a = Atan2(GetUnitY(c) - GetUnitY(t), GetUnitX(c) - GetUnitX(t))
                call VD_Fx(VD_Tele(GetOwningPlayer(c), "Caster"), GetUnitX(c), GetUnitY(c), 1.6)
                call SetUnitPosition(c, GetUnitX(t) + 100.0 * Cos(a), GetUnitY(t) + 100.0 * Sin(a))
                call SetUnitVertexColor(c, 255, 255, 255, 130)
                call SaveInteger(VD_HT, GetHandleId(c), 33, GetHandleId(t))
                call SaveInteger(VD_HT, GetHandleId(t), 33, GetHandleId(c))
                call SaveReal(VD_HT, GetHandleId(c), 34, VD_ShT[i])
                call SaveReal(VD_HT, GetHandleId(t), 34, VD_ShT[i])
                set VD_ShE[i] = AddSpecialEffectTarget("Abilities\\Spells\\Human\\Banish\\BanishTarget.mdl", c, "chest")
                set VD_ShF[i] = AddSpecialEffectTarget("Abilities\\Spells\\Human\\Banish\\BanishTarget.mdl", t, "chest")
                call IssueTargetOrder(c, "attack", t)
            endif
            set i = i + 1
        endif
    endloop
    set c = null
    set t = null
endfunction

//---- Your Souls Are Mine. VD_Lk*: U a bound soul, C who holds it, T until, A its wounds since the last pulse, P what the others
// hand on to it, S what they have handed on so far, L the line to him, E the mark
function VD_BondDrop takes integer i returns nothing
    call RemoveSavedInteger(VD_HT, GetHandleId(VD_LkU[i]), 35)
    call DestroyLightning(VD_LkL[i])
    call DestroyEffect(VD_LkE[i])
    set VD_LkN = VD_LkN - 1
    if i < VD_LkN then
        set VD_LkU[i] = VD_LkU[VD_LkN]
        set VD_LkC[i] = VD_LkC[VD_LkN]
        set VD_LkT[i] = VD_LkT[VD_LkN]
        set VD_LkA[i] = VD_LkA[VD_LkN]
        set VD_LkS[i] = VD_LkS[VD_LkN]
        set VD_LkL[i] = VD_LkL[VD_LkN]
        set VD_LkE[i] = VD_LkE[VD_LkN]
        call SaveInteger(VD_HT, GetHandleId(VD_LkU[i]), 35, i + 1)
    endif
    set VD_LkU[VD_LkN] = null
    set VD_LkC[VD_LkN] = null
    set VD_LkL[VD_LkN] = null
    set VD_LkE[VD_LkN] = null
endfunction

// binds up to ten souls around him, heroes first; the number of them
function VD_Bind takes unit c returns integer
    local integer n = BZ_Foes(GetOwningPlayer(c), GetUnitX(c), GetUnitY(c), 600.0)
    local integer k = 0
    local integer i
    local integer pass = 0
    local unit u
    loop
        exitwhen pass > 1
        set i = 0
        loop
            exitwhen i >= n or k >= R2I(@HOLD_N@) or VD_LkN >= 120
            set u = BZ_A[i]
            if IsUnitType(u, UNIT_TYPE_HERO) == (pass == 0) and LoadInteger(VD_HT, GetHandleId(u), 35) == 0 and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                set VD_LkU[VD_LkN] = u
                set VD_LkC[VD_LkN] = c
                set VD_LkT[VD_LkN] = VD_Now + @HOLD_T@
                set VD_LkA[VD_LkN] = 0.0
                set VD_LkS[VD_LkN] = 0.0
                set VD_LkL[VD_LkN] = AddLightningEx("SPLK", true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(u), GetUnitY(u), 60.0)
                call SetLightningColor(VD_LkL[VD_LkN], 0.6, 0.2, 1.0, 1.0)
                set VD_LkE[VD_LkN] = AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\SpiritOfVengeance\\SpiritOfVengeanceOrbs1.mdl", u, "chest")
                set VD_LkN = VD_LkN + 1
                call SaveInteger(VD_HT, GetHandleId(u), 35, VD_LkN)
                set k = k + 1
            endif
            set i = i + 1
        endloop
        set pass = pass + 1
    endloop
    set u = null
    return k
endfunction

function VD_Bonds takes boolean pulse returns nothing
    local integer i = 0
    local integer j
    local real sum
    loop
        exitwhen i >= VD_LkN
        if VD_Now >= VD_LkT[i] or not VD_Alive(VD_LkC[i]) then
            call VD_BondDrop(i)
        else
            set i = i + 1
        endif
    endloop
    if not pulse then
        return
    endif
    set i = 0
    loop
        exitwhen i >= VD_LkN
        set sum = 0.0
        set j = 0
        loop
            exitwhen j >= VD_LkN
            if j != i and VD_LkC[j] == VD_LkC[i] then
                set sum = sum + VD_LkA[j]
            endif
            set j = j + 1
        endloop
        set VD_LkP[i] = RMinBJ(@HOLD_P@ * sum, @HOLD_MAX@ + SS_Bonus(VD_LkC[i], 2.0) - VD_LkS[i])
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= VD_LkN
        set VD_LkA[i] = 0.0
        set i = i + 1
    endloop
    // (the pulses of the bond itself are not handed on again)
    set VD_LkBusy = true
    set i = 0
    loop
        exitwhen i >= VD_LkN
        if VD_LkP[i] > 1.0 and VD_Alive(VD_LkU[i]) then
            set VD_LkS[i] = VD_LkS[i] + VD_LkP[i]
            call BZ_Hurt(VD_LkC[i], VD_LkU[i], VD_LkP[i])
        endif
        set i = i + 1
    endloop
    set VD_LkBusy = false
    set i = 0
    loop
        exitwhen i >= VD_LkN
        if VD_Alive(VD_LkU[i]) then
            set i = i + 1
        else
            call VD_BondDrop(i)
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Anomalus
//---- his rifts, the oldest first. VD_Rf*: U the rift, C whose it is, L the level of the spell, T when the next wraith comes, A B its
// two wraiths
function VD_Wraith takes unit c, real x, real y, integer lv returns unit
    local player p = GetOwningPlayer(c)
    local unit u = CreateUnit(p, 'uV14', x + GetRandomReal(-90.0, 90.0), y + GetRandomReal(-90.0, 90.0), GetRandomReal(0.0, 360.0))
    local integer n
    if lv > 1 then
        call BZ_Scale(u, 1.0 + @WRAITH_UP@ * I2R(lv - 1), 1.0 + @WRAITH_UP@ * I2R(lv - 1), true, true)
    endif
    call UnitAddType(u, UNIT_TYPE_SUMMONED)
    call UnitApplyTimedLife(u, 'BTLF', @WRAITH_T@)
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMinor.mdl", GetUnitX(u), GetUnitY(u)))
    // mad as it is, it goes for whoever is near
    set n = BZ_Foes(p, x, y, 900.0)
    if n > 0 then
        set n = GetRandomInt(0, n - 1)
        call IssuePointOrder(u, "attack", GetUnitX(BZ_A[n]), GetUnitY(BZ_A[n]))
    endif
    set bj_lastCreatedUnit = u
    set u = null
    set p = null
    return bj_lastCreatedUnit
endfunction

function VD_RiftDrop takes integer i returns nothing
    set VD_RfN = VD_RfN - 1
    loop
        exitwhen i >= VD_RfN
        set VD_RfU[i] = VD_RfU[i + 1]
        set VD_RfC[i] = VD_RfC[i + 1]
        set VD_RfL[i] = VD_RfL[i + 1]
        set VD_RfT[i] = VD_RfT[i + 1]
        set VD_RfA[i] = VD_RfA[i + 1]
        set VD_RfB[i] = VD_RfB[i + 1]
        set i = i + 1
    endloop
    set VD_RfU[VD_RfN] = null
    set VD_RfC[VD_RfN] = null
    set VD_RfA[VD_RfN] = null
    set VD_RfB[VD_RfN] = null
endfunction

// the two newest rifts of c lead into each other
function VD_RiftPair takes unit c returns nothing
    local integer i = VD_RfN - 1
    local unit a = null
    loop
        exitwhen i < 0
        if VD_RfC[i] == c and VD_Alive(VD_RfU[i]) then
            if a == null then
                set a = VD_RfU[i]
            else
                if VD_Partner(a) != VD_RfU[i] then
                    call VD_Link(a, VD_RfU[i])
                endif
                set i = 0
            endif
        endif
        set i = i - 1
    endloop
    set a = null
endfunction

function VD_ChaosRift takes unit c, real x, real y, integer lv returns nothing
    local integer i = 0
    local integer n = 0
    local integer old = -1
    local unit u
    if VD_RfN >= 60 then
        return
    endif
    loop
        exitwhen i >= VD_RfN
        if VD_RfC[i] == c and VD_Alive(VD_RfU[i]) then
            set n = n + 1
            if old < 0 then
                set old = i
            endif
        endif
        set i = i + 1
    endloop
    if n >= R2I(@RIFT_N@) then
        call KillUnit(VD_RfU[old])
        call VD_RiftDrop(old)
    endif
    set u = CreateUnit(GetOwningPlayer(c), 'uV15', x, y, 270.0)
    if lv > 1 then
        call BZ_Scale(u, @RIFT_L@ / @RIFT_L1@, 1.0, true, false)
    endif
    call UnitApplyTimedLife(u, 'BTLF', @RIFT_T@)
    set VD_RfU[VD_RfN] = u
    set VD_RfC[VD_RfN] = c
    set VD_RfL[VD_RfN] = lv
    set VD_RfT[VD_RfN] = VD_Now + 0.6
    set VD_RfN = VD_RfN + 1
    call VD_RiftPair(c)
    set u = null
endfunction

// twice a second: rifts that are gone leave the list, the others give birth
function VD_ChaosRifts takes nothing returns nothing
    local integer i = 0
    local unit c
    loop
        exitwhen i >= VD_RfN
        if not VD_Alive(VD_RfU[i]) then
            set c = VD_RfC[i]
            call VD_RiftDrop(i)
            call VD_RiftPair(c)
        else
            if VD_Now >= VD_RfT[i] then
                set VD_RfT[i] = VD_Now + @BIRTH@
                if not VD_Alive(VD_RfA[i]) then
                    set VD_RfA[i] = VD_Wraith(VD_RfC[i], GetUnitX(VD_RfU[i]), GetUnitY(VD_RfU[i]), VD_RfL[i])
                elseif not VD_Alive(VD_RfB[i]) then
                    set VD_RfB[i] = VD_Wraith(VD_RfC[i], GetUnitX(VD_RfU[i]), GetUnitY(VD_RfU[i]), VD_RfL[i])
                endif
            endif
            set i = i + 1
        endif
    endloop
    set c = null
endfunction

// Rift Shield: the nearest of his rifts within reach
function VD_RiftNear takes unit c returns unit
    local integer i = 0
    local real d
    local real bd = 360000.0
    set VD_RsU = null
    loop
        exitwhen i >= VD_RfN
        if VD_RfC[i] == c and VD_Alive(VD_RfU[i]) then
            set d = (GetUnitX(VD_RfU[i]) - GetUnitX(c)) * (GetUnitX(VD_RfU[i]) - GetUnitX(c)) + (GetUnitY(VD_RfU[i]) - GetUnitY(c)) * (GetUnitY(VD_RfU[i]) - GetUnitY(c))
            if d < bd then
                set bd = d
                set VD_RsU = VD_RfU[i]
            endif
        endif
        set i = i + 1
    endloop
    return VD_RsU
endfunction

//---- Chaotic Burst: it leaps on, and each of his rifts near the target strikes it too
function VD_Chaos takes unit c, unit t, integer lv returns nothing
    local real x = GetUnitX(t)
    local real y = GetUnitY(t)
    local real d = @CHAOS@ + SS_Bonus(c, 1.0)
    local integer k = R2I(@CHAOS_N@)
    local integer i = 0
    local integer n
    call VD_Bolt("CLPB", GetUnitX(c), GetUnitY(c), 90.0, x, y, 60.0, 0.5)
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMinor.mdl", x, y))
    loop
        exitwhen i >= VD_RfN
        if VD_RfC[i] == c and VD_Alive(VD_RfU[i]) and IsUnitInRangeXY(VD_RfU[i], x, y, 900.0) then
            call VD_Bolt("CLSB", GetUnitX(VD_RfU[i]), GetUnitY(VD_RfU[i]), 100.0, x, y, 60.0, 0.5)
            call BZ_Hurt(c, t, @CHAOS_R@ * d)
        endif
        set i = i + 1
    endloop
    call BZ_Hurt(c, t, d)
    set n = VD_Foes(GetOwningPlayer(c), x, y, 450.0)
    set i = 0
    loop
        exitwhen i >= n or k <= 0
        if VD_HtU[i] != t then
            call VD_Bolt("CLSB", x, y, 60.0, GetUnitX(VD_HtU[i]), GetUnitY(VD_HtU[i]), 60.0, 0.5)
            call BZ_Hurt(c, VD_HtU[i], 0.5 * d)
            set k = k - 1
        endif
        set i = i + 1
    endloop
endfunction

//---- Reality Unwoven. VD_Uw*: C he, T until, P the next pulse, M wraiths made
function VD_UnweaveEnd takes integer i returns nothing
    local integer k = VD_RfN - 1
    loop
        exitwhen k < 0
        if VD_RfC[k] == VD_UwC[i] then
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMajor.mdl", GetUnitX(VD_RfU[k]), GetUnitY(VD_RfU[k])))
            call KillUnit(VD_RfU[k])
            call VD_RiftDrop(k)
        endif
        set k = k - 1
    endloop
    set VD_UwN = VD_UwN - 1
    set VD_UwC[i] = VD_UwC[VD_UwN]
    set VD_UwT[i] = VD_UwT[VD_UwN]
    set VD_UwP[i] = VD_UwP[VD_UwN]
    set VD_UwM[i] = VD_UwM[VD_UwN]
    set VD_UwC[VD_UwN] = null
endfunction

function VD_UnweavePulse takes integer i returns nothing
    local unit c = VD_UwC[i]
    local player p = GetOwningPlayer(c)
    local real d = 0.5 * @UNWEAVE@ + SS_Bonus(c, 0.2)
    local integer lv = IMaxBJ(1, GetUnitAbilityLevel(c, 'AVa2'))
    local integer k = -1
    local integer n
    local real x
    local real y
    local boolean soft
    local unit u = c
    call GroupClear(VD_G3)
    loop
        exitwhen k >= VD_RfN
        if k < 0 or VD_RfC[k] == c then
            if k >= 0 then
                set u = VD_RfU[k]
            endif
            set x = GetUnitX(u)
            set y = GetUnitY(u)
            if ModuloInteger(VD_Ticks, 10) < 5 then
                call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", x, y, 1.0)
            endif
            set n = BZ_Foes(p, x, y, @UNWEAVE_R@)
            loop
                exitwhen n <= 0
                set n = n - 1
                call GroupAddUnit(VD_G3, BZ_A[n])
            endloop
        endif
        set k = k + 1
    endloop
    loop
        set u = FirstOfGroup(VD_G3)
        exitwhen u == null
        call GroupRemoveUnit(VD_G3, u)
        set x = GetUnitX(u)
        set y = GetUnitY(u)
        set soft = not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_MECHANICAL)
        call BZ_Hurt(c, u, d)
        if soft and VD_UwM[i] < R2I(@REBORN@) and not VD_Alive(u) then
            set VD_UwM[i] = VD_UwM[i] + 1
            call VD_Wraith(c, x, y, lv)
        endif
    endloop
    set c = null
    set p = null
endfunction

function VD_Unweaves takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= VD_UwN
        // it lasts as long as he holds it
        if VD_Now >= VD_UwT[i] or not VD_Alive(VD_UwC[i]) or GetUnitCurrentOrder(VD_UwC[i]) != VD_OrdUnweave then
            call VD_UnweaveEnd(i)
        else
            if VD_Now >= VD_UwP[i] then
                set VD_UwP[i] = VD_UwP[i] + 0.5
                call VD_UnweavePulse(i)
            endif
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Azeroth
//---- azerite. VD_Cr*: E the crystal, C who bled it, X Y, T until, H what it heals
function VD_ShardDrop takes integer i returns nothing
    call DestroyEffect(VD_CrE[i])
    set VD_CrN = VD_CrN - 1
    set VD_CrE[i] = VD_CrE[VD_CrN]
    set VD_CrC[i] = VD_CrC[VD_CrN]
    set VD_CrX[i] = VD_CrX[VD_CrN]
    set VD_CrY[i] = VD_CrY[VD_CrN]
    set VD_CrT[i] = VD_CrT[VD_CrN]
    set VD_CrH[i] = VD_CrH[VD_CrN]
    set VD_CrE[VD_CrN] = null
    set VD_CrC[VD_CrN] = null
endfunction

function VD_Wound takes unit c, real tx, real ty, integer lv returns nothing
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    local integer n = R2I(@SHARD_N@)
    local integer i = 0
    local real r
    if (tx - x) * (tx - x) + (ty - y) * (ty - y) > 400.0 then
        set a = Atan2(ty - y, tx - x)
    endif
    call BZ_Line(c, x, y, a, 800.0, @WOUND@ + SS_Bonus(c, 1.0), null, "Abilities\\Spells\\Undead\\Impale\\ImpaleMissTarget.mdl")
    loop
        exitwhen i >= n or VD_CrN >= 120
        set r = 150.0 + 650.0 * (I2R(i) + 0.5) / I2R(n)
        set VD_CrX[VD_CrN] = x + r * Cos(a) - 90.0 * Sin(a) * I2R(1 - 2 * ModuloInteger(i, 2))
        set VD_CrY[VD_CrN] = y + r * Sin(a) + 90.0 * Cos(a) * I2R(1 - 2 * ModuloInteger(i, 2))
        set VD_CrE[VD_CrN] = AddSpecialEffect("Objects\\InventoryItems\\CrystalShard\\CrystalShard.mdl", VD_CrX[VD_CrN], VD_CrY[VD_CrN])
        call BlzSetSpecialEffectScale(VD_CrE[VD_CrN], 1.4)
        set VD_CrC[VD_CrN] = c
        set VD_CrT[VD_CrN] = VD_Now + @SHARD_T@
        set VD_CrH[VD_CrN] = @SHARD@
        set VD_CrN = VD_CrN + 1
        set i = i + 1
    endloop
endfunction

// five times a second: a friend that needs it and stands on a crystal takes it
function VD_Shards takes nothing returns nothing
    local integer i = 0
    local unit u
    local boolean taken
    loop
        exitwhen i >= VD_CrN
        set taken = VD_Now >= VD_CrT[i]
        if not taken then
            call GroupEnumUnitsInRange(VD_G, VD_CrX[i], VD_CrY[i], 90.0, null)
            loop
                set u = FirstOfGroup(VD_G)
                exitwhen u == null
                call GroupRemoveUnit(VD_G, u)
                if not taken and BZ_Friend(u, GetOwningPlayer(VD_CrC[i])) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
                    if GetWidgetLife(u) < GetUnitState(u, UNIT_STATE_MAX_LIFE) - 10.0 or (VD_Beast(u) < 0 and GetUnitState(u, UNIT_STATE_MANA) < GetUnitState(u, UNIT_STATE_MAX_MANA) - 10.0) then
                        set taken = true
                        call BZ_Heal(u, VD_CrH[i])
                        // (the bar of a beast is its hunger, not mana)
                        if VD_Beast(u) < 0 then
                            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + @SHARD_M@)
                        endif
                        call VD_FxOn("Abilities\\Spells\\Items\\AIhe\\AIheTarget.mdl", u, "origin", 1.0, 1.0)
                    endif
                endif
            endloop
        endif
        if taken then
            call VD_ShardDrop(i)
        else
            set i = i + 1
        endif
    endloop
endfunction

//---- Radiant Song: they walk to her and do nothing else (VD_Flees gives the orders)
function VD_Sing takes unit c, real r, real dur returns integer
    local integer n = BZ_Foes(GetOwningPlayer(c), GetUnitX(c), GetUnitY(c), r)
    local integer i = 0
    local integer k = 0
    local real t
    loop
        exitwhen i >= n or VD_FlN >= 100
        if not IsUnitType(BZ_A[i], UNIT_TYPE_MAGIC_IMMUNE) and not IsUnitType(BZ_A[i], UNIT_TYPE_MECHANICAL) and GetUnitDefaultMoveSpeed(BZ_A[i]) > 0.0 then
            set t = dur
            if IsUnitType(BZ_A[i], UNIT_TYPE_HERO) then
                set t = 0.5 * dur
            endif
            set VD_FlU[VD_FlN] = BZ_A[i]
            set VD_FlS[VD_FlN] = c
            set VD_FlT[VD_FlN] = VD_Now + t
            set VD_FlN = VD_FlN + 1
            call VD_FxOn("Abilities\\Spells\\Other\\Charm\\CharmTarget.mdl", BZ_A[i], "overhead", 0.7, t)
            set k = k + 1
        endif
        set i = i + 1
    endloop
    return k
endfunction

//---- The Taken World. VD_Sp*: a corner of the ground (a grid of 128) that is blight because of her: X Y, T when she was last near, P whose
function VD_Spoil takes player p, real x, real y, real r returns nothing
    local integer ix = R2I((x - r) / 128.0 + 512.0) - 511
    local integer iy
    local integer k
    local integer i
    local real cx
    local real cy
    loop
        set cx = 128.0 * I2R(ix)
        exitwhen cx > x + r
        set iy = R2I((y - r) / 128.0 + 512.0) - 511
        loop
            set cy = 128.0 * I2R(iy)
            exitwhen cy > y + r
            if (cx - x) * (cx - x) + (cy - y) * (cy - y) <= r * r then
                set k = (ix + 512) * 1024 + iy + 512
                set i = LoadInteger(VD_HT, 77, k) - 1
                if i >= 0 then
                    set VD_SpT[i] = VD_Now
                elseif VD_SpN < 6000 and not IsPointBlighted(cx, cy) and RectContainsCoords(bj_mapInitialPlayableArea, cx, cy) then
                    call SetBlightPoint(p, cx, cy, true)
                    set VD_SpX[VD_SpN] = cx
                    set VD_SpY[VD_SpN] = cy
                    set VD_SpK[VD_SpN] = k
                    set VD_SpT[VD_SpN] = VD_Now
                    set VD_SpP[VD_SpN] = GetPlayerId(p)
                    set VD_SpN = VD_SpN + 1
                    call SaveInteger(VD_HT, 77, k, VD_SpN)
                endif
            endif
            set iy = iy + 1
        endloop
        set ix = ix + 1
    endloop
endfunction

// a building that spreads blight itself stands near
function VD_BlightHome takes real x, real y returns boolean
    local unit u
    local boolean b = false
    call GroupEnumUnitsInRange(VD_G, x, y, 1000.0, null)
    loop
        set u = FirstOfGroup(VD_G)
        exitwhen u == null
        call GroupRemoveUnit(VD_G, u)
        if not b and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and GetUnitRace(u) == RACE_UNDEAD then
            set b = true
        endif
    endloop
    return b
endfunction

// the ground she has left recovers
function VD_Ground takes nothing returns nothing
    local integer n = 40
    local integer i
    loop
        exitwhen n == 0 or VD_SpN == 0
        if VD_SpI >= VD_SpN then
            set VD_SpI = 0
        endif
        set i = VD_SpI
        if VD_Now - VD_SpT[i] > @SPOIL_T@ then
            if not VD_BlightHome(VD_SpX[i], VD_SpY[i]) then
                call SetBlightPoint(Player(VD_SpP[i]), VD_SpX[i], VD_SpY[i], false)
            endif
            call RemoveSavedInteger(VD_HT, 77, VD_SpK[i])
            set VD_SpN = VD_SpN - 1
            if i < VD_SpN then
                set VD_SpX[i] = VD_SpX[VD_SpN]
                set VD_SpY[i] = VD_SpY[VD_SpN]
                set VD_SpK[i] = VD_SpK[VD_SpN]
                set VD_SpT[i] = VD_SpT[VD_SpN]
                set VD_SpP[i] = VD_SpP[VD_SpN]
                call SaveInteger(VD_HT, 77, VD_SpK[i], i + 1)
            endif
        else
            set VD_SpI = VD_SpI + 1
        endif
        set n = n - 1
    endloop
endfunction

//---- Heart of Azeroth: the heart beats once, and with it every crystal she has bled near her
function VD_Heart takes unit c returns nothing
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local player p = GetOwningPlayer(c)
    local integer i = 0
    local unit u
    call VD_Blast(c, x, y, 600.0, @HEART@ + SS_Bonus(c, 2.0), 1.0, 0, "Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl")
    call GroupEnumUnitsInRange(VD_Tmp, x, y, 600.0, null)
    loop
        set u = FirstOfGroup(VD_Tmp)
        exitwhen u == null
        call GroupRemoveUnit(VD_Tmp, u)
        if BZ_Friend(u, p) then
            call BZ_Heal(u, @HEART_H@)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", u, "origin"))
        endif
    endloop
    loop
        exitwhen i >= VD_CrN
        if VD_CrC[i] == c and IsUnitInRangeXY(c, VD_CrX[i], VD_CrY[i], 1500.0) then
            call VD_Blast(c, VD_CrX[i], VD_CrY[i], 200.0, @SHARD_D@, 1.0, 0, "war3mapImported\\Void\\VoidballMajor.mdl")
            call VD_ShardDrop(i)
        else
            set i = i + 1
        endif
    endloop
    set p = null
endfunction

//---------------------------------------------------------------------------  Dimensius
//---- Reverse Gravity. VD_Gv*: U who hangs in the air, C whose spell it is, T when it lands, D what the fall costs, F it falls already
function VD_Lift takes unit c, real x, real y, integer lv returns integer
    local integer n = BZ_Foes(GetOwningPlayer(c), x, y, @LIFT_R@)
    local integer i = 0
    local integer k = 0
    local unit u
    call VD_Fx(VD_Tele(GetOwningPlayer(c), "To"), x, y, @LIFT_T@)
    loop
        exitwhen i >= n or VD_GvN >= 100
        set u = BZ_A[i]
        if not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and LoadReal(VD_HT, GetHandleId(u), 36) <= VD_Now then
            set VD_GvU[VD_GvN] = u
            set VD_GvC[VD_GvN] = c
            set VD_GvT[VD_GvN] = VD_Now + @LIFT_T@
            set VD_GvD[VD_GvN] = @LIFT@ + SS_Bonus(c, 1.0)
            set VD_GvF[VD_GvN] = false
            set VD_GvN = VD_GvN + 1
            call SaveReal(VD_HT, GetHandleId(u), 36, VD_Now + @LIFT_T@ + 0.2)
            if IsUnitType(u, UNIT_TYPE_HERO) then
                // (whatever he was channeling is over)
                call IssueImmediateOrderById(u, VD_OrdStop)
            endif
            call PZ_Ex(u, true, "VD_Lift")
            if UnitAddAbility(u, 'Amrf') then
                call UnitRemoveAbility(u, 'Amrf')
            endif
            call SetUnitFlyHeight(u, GetRandomReal(280.0, 360.0), 800.0)
            set k = k + 1
        endif
        set i = i + 1
    endloop
    set u = null
    return k
endfunction

function VD_Lifted takes nothing returns nothing
    local integer i = 0
    local unit u
    loop
        exitwhen i >= VD_GvN
        set u = VD_GvU[i]
        if VD_Now >= VD_GvT[i] or not VD_Alive(u) then
            if GetUnitTypeId(u) != 0 then
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 3000.0)
                call PZ_Ex(u, false, "VD_Lifted")
            endif
            if VD_Alive(u) then
                call BZ_Hurt(VD_GvC[i], u, VD_GvD[i])
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\Impale\\ImpaleHitTarget.mdl", GetUnitX(u), GetUnitY(u)))
            endif
            set VD_GvN = VD_GvN - 1
            set VD_GvU[i] = VD_GvU[VD_GvN]
            set VD_GvC[i] = VD_GvC[VD_GvN]
            set VD_GvT[i] = VD_GvT[VD_GvN]
            set VD_GvD[i] = VD_GvD[VD_GvN]
            set VD_GvF[i] = VD_GvF[VD_GvN]
            set VD_GvU[VD_GvN] = null
            set VD_GvC[VD_GvN] = null
        else
            if not VD_GvF[i] and VD_GvT[i] - VD_Now <= 0.25 then
                set VD_GvF[i] = true
                call SetUnitFlyHeight(u, GetUnitDefaultFlyHeight(u), 1500.0)
            endif
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---- The All-Devouring: strength from what dies near him
function VD_FoodOf takes unit d returns real
    return RMaxBJ(I2R(GetFoodUsed(GetUnitTypeId(d))), 0.5 * I2R(GetUnitLevel(d) + 1))
endfunction

function VD_Girth takes unit u returns nothing
    local real z = @GIRTH@ * (1.0 + @GIRTH_UP@ * I2R(LoadInteger(VD_HT, GetHandleId(u), 41)))
    call SetUnitScale(u, z, z, z)
endfunction

function VD_Grow takes unit u, real food returns nothing
    local integer k = GetHandleId(u)
    local integer lv = GetUnitAbilityLevel(u, 'AVd3')
    local integer had = LoadInteger(VD_HT, k, 41)
    local integer m
    local real f
    if lv == 0 or food <= 0.0 or LoadInteger(VD_HT, k, 42) > 0 then
        return
    endif
    set f = RMaxBJ(LoadReal(VD_HT, k, 40), RMinBJ(LoadReal(VD_HT, k, 40) + food, @MASS_F@ * (@MASS@)))
    set m = R2I(f / @MASS_F@ + 0.01)
    call SaveReal(VD_HT, k, 40, f)
    if m > had then
        call SaveInteger(VD_HT, k, 41, m)
        call SetHeroStr(u, GetHeroStr(u, false) + m - had, true)
        call VD_Girth(u)
        call VD_Tag(u, "mass " + I2S(m), 0.027)
    endif
endfunction

// d has fallen: whoever is of the Void and all-devouring near it takes his part (the beasts have eaten theirs)
function VD_GrowNear takes unit d returns nothing
    local integer i = 0
    local unit u
    if IsUnitType(d, UNIT_TYPE_HERO) or IsUnitType(d, UNIT_TYPE_STRUCTURE) or IsUnitType(d, UNIT_TYPE_SUMMONED) or IsUnitIllusion(d) or GetUnitAbilityLevel(d, 'Aloc') > 0 or d == VD_Mine then
        return
    endif
    loop
        exitwhen i >= VD_HrN
        set u = VD_HrU[i]
        if GetUnitTypeId(u) == 'HV04' and VD_Alive(u) and IsUnitInRange(d, u, @REACH@) then
            if GetOwningPlayer(u) == GetOwningPlayer(d) then
                call VD_Grow(u, 0.5 * VD_FoodOf(d))
            elseif IsUnitEnemy(d, GetOwningPlayer(u)) then
                call VD_Grow(u, VD_FoodOf(d))
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

//---- Devour: what is weak enough, and any beast of his own, is swallowed whole; a hero or a giant loses a piece. False: not to be eaten
function VD_Devour takes unit c, unit t, integer lv returns boolean
    local integer i = VD_Beast(t)
    local real life = GetWidgetLife(t)
    local real food = VD_FoodOf(t)
    if GetOwningPlayer(t) == GetOwningPlayer(c) then
        if i < 0 or t == c or VD_BeT[i] > 0.0 then
            return false
        endif
        set food = food + VD_BeM[i]
        call VD_Bolt("DRAL", GetUnitX(t), GetUnitY(t), 60.0, GetUnitX(c), GetUnitY(c), 120.0, 0.6)
        call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMajor.mdl", GetUnitX(t), GetUnitY(t)))
        call RemoveUnit(t)
        call BZ_Heal(c, life)
        call VD_Grow(c, @EAT_F@ * food)
        call VD_Log("Dimensius swallowed a beast of his own")
        return true
    endif
    if not IsUnitEnemy(t, GetOwningPlayer(c)) then
        return false
    endif
    call VD_Bolt("DRAL", GetUnitX(t), GetUnitY(t), 60.0, GetUnitX(c), GetUnitY(c), 120.0, 0.6)
    if IsUnitType(t, UNIT_TYPE_HERO) or GetUnitLevel(t) > 10 or life > @SWALLOW_L@ then
        // (he gains what the bite has really taken: nothing from whoever is immune to spells)
        call BZ_Hurt(c, t, @BITE@ + SS_Bonus(c, 1.0))
        call BZ_Heal(c, life - RMaxBJ(0.0, GetWidgetLife(t)))
        return true
    endif
    call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMajor.mdl", GetUnitX(t), GetUnitY(t)))
    // (this one is his: the beasts do not get it)
    set VD_Mine = t
    set BZ_Busy = true
    call UnitDamageTarget(c, t, 10.0 * GetUnitState(t, UNIT_STATE_MAX_LIFE) + 1000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
    set BZ_Busy = false
    set VD_Mine = null
    if not VD_Alive(t) then
        call BZ_Heal(c, life)
        if not IsUnitType(t, UNIT_TYPE_SUMMONED) and not IsUnitIllusion(t) then
            call VD_Grow(c, @EAT_F@ * food)
        endif
        if VD_CoN < 200 then
            set VD_CoU[VD_CoN] = t
            set VD_CoT[VD_CoN] = VD_Now + 0.1
            set VD_CoN = VD_CoN + 1
        endif
        call VD_Log("Dimensius swallowed " + GetUnitName(t))
    endif
    return true
endfunction

//---- Stellar Collapse. VD_St*: E the dead star, C whose it is, X Y where it is, A B its way each tick, N the ticks left
function VD_Star takes unit c, real tx, real ty returns nothing
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    if VD_StN >= 20 then
        return
    endif
    if (tx - x) * (tx - x) + (ty - y) * (ty - y) > 400.0 then
        set a = Atan2(ty - y, tx - x)
    endif
    set VD_StC[VD_StN] = c
    set VD_StX[VD_StN] = x + 120.0 * Cos(a)
    set VD_StY[VD_StN] = y + 120.0 * Sin(a)
    set VD_StA[VD_StN] = 12.0 * Cos(a)
    set VD_StB[VD_StN] = 12.0 * Sin(a)
    set VD_StK[VD_StN] = 100
    set VD_StE[VD_StN] = AddSpecialEffect("war3mapImported\\KX\\BlackHoleSpell.mdl", VD_StX[VD_StN], VD_StY[VD_StN])
    call BlzSetSpecialEffectScale(VD_StE[VD_StN], 0.9)
    set VD_StN = VD_StN + 1
endfunction

function VD_Stars takes nothing returns nothing
    local integer i = 0
    local integer n
    local real x
    local real y
    loop
        exitwhen i >= VD_StN
        set x = VD_StX[i] + VD_StA[i]
        set y = VD_StY[i] + VD_StB[i]
        set VD_StK[i] = VD_StK[i] - 1
        if VD_StK[i] <= 0 or not RectContainsCoords(bj_mapInitialPlayableArea, x, y) then
            call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", x, y, 2.0)
            call DestroyEffect(AddSpecialEffect("war3mapImported\\Void\\VoidballMajor.mdl", x, y))
            call DestroyEffect(VD_StE[i])
            call BZ_Blast(VD_StC[i], x, y, 350.0, @STAR_B@ + SS_Bonus(VD_StC[i], 0.8), 0, 0.0, null)
            set VD_StN = VD_StN - 1
            set VD_StC[i] = VD_StC[VD_StN]
            set VD_StX[i] = VD_StX[VD_StN]
            set VD_StY[i] = VD_StY[VD_StN]
            set VD_StA[i] = VD_StA[VD_StN]
            set VD_StB[i] = VD_StB[VD_StN]
            set VD_StK[i] = VD_StK[VD_StN]
            set VD_StE[i] = VD_StE[VD_StN]
            set VD_StC[VD_StN] = null
            set VD_StE[VD_StN] = null
        else
            set VD_StX[i] = x
            set VD_StY[i] = y
            call BlzSetSpecialEffectPosition(VD_StE[i], x, y, VD_Z(x, y) + 90.0)
            // whoever it touches is carried along
            set n = BZ_Foes(GetOwningPlayer(VD_StC[i]), x, y, 250.0)
            loop
                exitwhen n <= 0
                set n = n - 1
                call VD_Drag(BZ_A[n], x + 60.0 * VD_StA[i] / 12.0, y + 60.0 * VD_StB[i] / 12.0, 14.0)
            endloop
            if ModuloInteger(VD_StK[i], 12) == 0 then
                call BZ_Blast(VD_StC[i], x, y, 250.0, 0.48 * @STAR_D@ + SS_Bonus(VD_StC[i], 0.15), 0, 0.0, null)
            endif
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  their clocks
// 25 times a second, only while something flies
function VD_HeroFast takes nothing returns nothing
    local integer i = 0
    local real x
    local real y
    if VD_MiN > 0 then
        call VD_Missiles()
    endif
    loop
        exitwhen i >= VD_SoN
        if VD_SoS[i] >= 0 then
            call VD_SoulStep(i)
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= VD_LkN
        if VD_Alive(VD_LkU[i]) then
            set x = GetUnitX(VD_LkC[i])
            set y = GetUnitY(VD_LkC[i])
            call MoveLightningEx(VD_LkL[i], true, x, y, VD_Z(x, y) + 90.0, GetUnitX(VD_LkU[i]), GetUnitY(VD_LkU[i]), VD_Z(GetUnitX(VD_LkU[i]), GetUnitY(VD_LkU[i])) + GetUnitFlyHeight(VD_LkU[i]) + 60.0)
        endif
        set i = i + 1
    endloop
    if VD_StN > 0 then
        call VD_Stars()
    endif
    if VD_MiN + VD_SoN + VD_LkN + VD_StN == 0 then
        call PauseTimer(VD_Hq)
        set VD_HqOn = false
    endif
endfunction

function VD_HeroGo takes nothing returns nothing
    if not VD_HqOn and VD_MiN + VD_SoN + VD_LkN + VD_StN > 0 then
        set VD_HqOn = true
        call TimerStart(VD_Hq, 0.04, true, function VD_HeroFast)
    endif
endfunction

// twice a second: what Azeroth and Dimensius do by walking
function VD_HeroesWalk takes nothing returns nothing
    local integer i = 0
    local integer n
    local integer lv
    local integer k
    local unit u
    local unit v
    local real a
    loop
        exitwhen i >= VD_HrN
        set u = VD_HrU[i]
        if GetUnitTypeId(u) == 0 then
            set VD_HrN = VD_HrN - 1
            set VD_HrU[i] = VD_HrU[VD_HrN]
            set VD_HrU[VD_HrN] = null
        else
            if VD_Alive(u) and not IsUnitHidden(u) then
                if GetUnitTypeId(u) == 'HV03' then
                    set lv = GetUnitAbilityLevel(u, 'AVh3')
                    if lv > 0 then
                        call VD_Spoil(GetOwningPlayer(u), GetUnitX(u), GetUnitY(u), @SPOIL_R@)
                    endif
                else
                    set k = GetHandleId(u)
                    set n = LoadInteger(VD_HT, k, 42)
                    if n > 0 then
                        // he lives again, with half of what he had swallowed (not while he is dead: that would raise his life)
                        call SaveInteger(VD_HT, k, 42, 0)
                        set lv = LoadInteger(VD_HT, k, 41) - n
                        call SaveInteger(VD_HT, k, 41, lv)
                        call SaveReal(VD_HT, k, 40, @MASS_F@ * I2R(lv))
                        call SetHeroStr(u, GetHeroStr(u, false) - n, true)
                        call VD_Girth(u)
                    endif
                    set lv = GetUnitAbilityLevel(u, 'AVd3')
                    if lv > 0 then
                        // whoever turns away from him is held back
                        set n = BZ_Foes(GetOwningPlayer(u), GetUnitX(u), GetUnitY(u), @GRAV_R@)
                        loop
                            exitwhen n <= 0
                            set n = n - 1
                            set v = BZ_A[n]
                            if GetUnitCurrentOrder(v) != 0 and GetUnitDefaultMoveSpeed(v) > 0.0 then
                                set a = Atan2(GetUnitY(v) - GetUnitY(u), GetUnitX(v) - GetUnitX(u))
                                if Cos(a - GetUnitFacing(v) * bj_DEGTORAD) > 0.35 then
                                    call BZ_Slow(v, 1, 0.8)
                                endif
                            endif
                        endloop
                    endif
                endif
            endif
            set i = i + 1
        endif
    endloop
    set u = null
    set v = null
endfunction

// ten times a second while somebody plays the Void
function VD_HeroTick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= VD_SoN
        if VD_Now >= VD_SoT[i] then
            call VD_SoulDrop(i)
        else
            set i = i + 1
        endif
    endloop
    if VD_ShN > 0 then
        call VD_Shifts()
    endif
    if VD_LkN > 0 then
        call VD_Bonds(ModuloInteger(VD_Ticks, 5) == 0)
    endif
    if VD_UwN > 0 then
        call VD_Unweaves()
    endif
    if VD_RfN > 0 and ModuloInteger(VD_Ticks, 5) == 1 then
        call VD_ChaosRifts()
    endif
    if VD_CrN > 0 and ModuloInteger(VD_Ticks, 2) == 0 then
        call VD_Shards()
    endif
    if VD_GvN > 0 then
        call VD_Lifted()
    endif
    if VD_SpN > 0 then
        call VD_Ground()
    endif
    if VD_HrN > 0 and ModuloInteger(VD_Ticks, 5) == 3 then
        call VD_HeroesWalk()
    endif
    call VD_HeroGo()
endfunction

//---------------------------------------------------------------------------  what they change in a wound, what a death gives them
function VD_HeroWound takes unit s, unit v, real d returns real
    local integer hs = GetHandleId(s)
    local integer hv = GetHandleId(v)
    local integer lv
    local integer i
    local real was = d
    local real part
    local unit r
    if VD_RsBusy then
        return d
    endif
    if VD_ShN > 0 then
        if (LoadReal(VD_HT, hs, 34) > VD_Now and LoadInteger(VD_HT, hs, 33) != hv) or (LoadReal(VD_HT, hv, 34) > VD_Now and LoadInteger(VD_HT, hv, 33) != hs) then
            call BlzSetEventDamage(0.0)
            return 0.0
        endif
    endif
    if LoadReal(VD_HT, hs, 30) > VD_Now then
        set d = d * (1.0 - LoadReal(VD_HT, hs, 31))
    elseif LoadReal(VD_HT, hs, 32) > VD_Now then
        set d = d * @BACK@
    endif
    if VD_RfN > 0 and GetUnitTypeId(v) == 'HV02' then
        set lv = GetUnitAbilityLevel(v, 'AVa3')
        if lv > 0 then
            set r = VD_RiftNear(v)
            if r != null then
                set part = d * @RIFT_S@
                set d = d - part
                call BlzSetEventDamage(d)
                set was = d
                set VD_RsBusy = true
                call VD_Pass(s, r, part)
                set VD_RsBusy = false
                if VD_Now >= VD_RsT then
                    set VD_RsT = VD_Now + 0.4
                    call VD_Bolt("CLSB", GetUnitX(v), GetUnitY(v), 80.0, GetUnitX(r), GetUnitY(r), 90.0, 0.3)
                endif
                set r = null
            endif
        endif
    endif
    if VD_LkN > 0 and not VD_LkBusy then
        set i = LoadInteger(VD_HT, hv, 35) - 1
        if i >= 0 then
            set VD_LkA[i] = VD_LkA[i] + RMinBJ(d, GetWidgetLife(v))
        endif
    endif
    if d != was then
        call BlzSetEventDamage(d)
    endif
    return d
endfunction

function VD_HeroDied takes unit d returns nothing
    local integer k
    if IsUnitType(d, UNIT_TYPE_STRUCTURE) or IsUnitIllusion(d) or GetUnitAbilityLevel(d, 'Aloc') > 0 then
        return
    endif
    if GetUnitDefaultMoveSpeed(d) > 0.0 then
        call VD_Grave(GetUnitX(d), GetUnitY(d))
    endif
    if GetUnitTypeId(d) == 'HV04' then
        set k = GetHandleId(d)
        call SaveInteger(VD_HT, k, 42, (LoadInteger(VD_HT, k, 41) + 1) / 2)
    elseif VD_HrN > 0 then
        call VD_GrowNear(d)
    endif
endfunction

//---------------------------------------------------------------------------  their spells
// true: it was one of these
function VD_HeroSpell takes integer id returns boolean
    local unit c
    local unit t
    local integer lv
    local real x
    local real y
    if id != 'AVn1' and id != 'AVn2' and id != 'AVn3' and id != 'AVn4' and id != 'AVa1' and id != 'AVa2' and id != 'AVa4' and id != 'AVh1' and id != 'AVh2' and id != 'AVh4' and id != 'AVd1' and id != 'AVd2' and id != 'AVd4' then
        return false
    endif
    set c = GetTriggerUnit()
    set t = GetSpellTargetUnit()
    set lv = GetUnitAbilityLevel(c, id)
    set x = GetSpellTargetX()
    set y = GetSpellTargetY()
    if (id == 'AVn1' or id == 'AVn3' or id == 'AVa1') and IsUnitType(t, UNIT_TYPE_MAGIC_IMMUNE) then
        set x = @SHRED_M@
        if id == 'AVn3' then
            set x = @SHIFT_M@
        elseif id == 'AVa1' then
            set x = @CHAOS_M@
        endif
        call VD_Refund(c, id, x, "It is immune to spells.")
    elseif id == 'AVn1' then
        call VD_SoulTear(c, t, lv)
    elseif id == 'AVn2' then
        if not VD_Exhume(c, lv) then
            call VD_Refund(c, id, @EXHUME_M@, "No enemy is near for the dead to strike.")
        endif
    elseif id == 'AVn3' then
        call VD_Shift(c, t, @SHIFT_T@)
    elseif id == 'AVn4' then
        if VD_Bind(c) == 0 then
            call VD_Refund(c, id, @HOLD_M@, "There is no soul within 600 to be bound.")
        else
            call VD_Fx("war3mapImported\\Void\\VoidRain.mdl", GetUnitX(c), GetUnitY(c), 2.0)
        endif
    elseif id == 'AVa1' then
        call VD_Chaos(c, t, lv)
    elseif id == 'AVa2' then
        call VD_ChaosRift(c, x, y, lv)
    elseif id == 'AVa4' then
        if VD_UwN < 20 then
            set VD_UwC[VD_UwN] = c
            set VD_UwT[VD_UwN] = VD_Now + @UNWEAVE_T@ + 0.05
            set VD_UwP[VD_UwN] = VD_Now + 0.1
            set VD_UwM[VD_UwN] = 0
            set VD_UwN = VD_UwN + 1
        endif
    elseif id == 'AVh1' then
        call VD_Wound(c, x, y, lv)
    elseif id == 'AVh2' then
        if VD_Sing(c, @SONG_R@, @SONG_T@) == 0 then
            call VD_Refund(c, id, @SONG_M@, "Nobody near can hear her.")
        endif
    elseif id == 'AVh4' then
        call VD_Heart(c)
    elseif id == 'AVd1' then
        call VD_Lift(c, x, y, lv)
    elseif id == 'AVd2' then
        if not VD_Devour(c, t, lv) then
            call VD_Refund(c, id, @EAT_M@, "Dimensius swallows enemies and beasts of the Void, nothing else.")
        endif
    elseif id == 'AVd4' then
        call VD_Star(c, x, y)
    endif
    call VD_HeroGo()
    set c = null
    set t = null
    return true
endfunction
