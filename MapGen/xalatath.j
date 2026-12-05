//===========================================================================
//  Xal'atath, Harbinger of the Void (xalatath.py): three forms, the Void's Judgement at level 10
//  XL_HT keys - any unit: 0 void mark until, 1 void mark owner, 2 silence until, 3 silence owner, 4 chaos mark until,
//  5 chaos mark player + 1, 6 burn dps, 7 burn until, 8 burn source, 9 shield left, 10 shield until, 11 shield max,
//  12 shield caster, 13 void mark effect, 14 chaos mark effect, 15 shield effect, 16 voidwalker burn,
//  17 voidwalker's hero, 18 chaos mark bonus, 19 Undying Pact until, 20 in her Chaos Convergence until,
//  21 Undying Pact effect, 22 chaos mark heal for allied attackers
//  Xal'atath: 30 Voidflame unlocked, 31 trial (0 none, 1 warning, 2 hunted, 3 won, 4 lost, 5 Forsaken),
//  32 creatures left, 33 trial seconds left, 34 INT gained, 35 form her spells are set for + 1, 36 hunt re-order
//  counter, 40-43 unused,
//  45 Undying Pact ready at, 60 + form * 4 + slot spell ready at, 70 + form * 4 + slot spell greyed;
//  creature: 50 its Xal'atath
//===========================================================================
@DATA@
function XL_Form takes unit u returns integer
    local integer id = GetUnitTypeId(u)
    if id == '@HERO@' then
        return 0
    elseif id == '@ALT@' then
        return 1
    elseif id == '@FS@' then
        return 2
    endif
    return -1
endfunction

function XL_Live takes unit u returns boolean
    return GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u) and not IsUnitType(u, UNIT_TYPE_STRUCTURE)
endfunction

// enemies for her spells (chaos also hits the magic immune)
function XL_Ok takes unit u, player p, boolean chaos returns boolean
    return XL_Live(u) and IsUnitEnemy(u, p) and (chaos or not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE))
endfunction

function XL_Friend takes unit u, player p returns boolean
    return XL_Live(u) and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL)
endfunction

function XL_Heal takes unit u, real x returns nothing
    if GetWidgetLife(u) > 0.405 and x > 0.0 then
        call SetWidgetLife(u, GetWidgetLife(u) + x)
    endif
endfunction

function XL_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    call UnitApplyTimedLife(d, 'BTLF', 1.0)
    set d = null
endfunction

function XL_CastAt takes player p, real x, real y, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssuePointOrder(d, order, x, y)
    call UnitApplyTimedLife(d, 'BTLF', 1.0)
    set d = null
endfunction

function XL_Track takes unit u returns nothing
    if not IsUnitInGroup(u, XL_Tracked) then
        call GroupAddUnit(XL_Tracked, u)
    endif
endfunction

// ---- marks and burns
function XL_ClearVMark takes unit t returns nothing
    local integer h = GetHandleId(t)
    call SaveReal(XL_HT, h, 0, 0.0)
    if HaveSavedHandle(XL_HT, h, 13) then
        call DestroyEffect(LoadEffectHandle(XL_HT, h, 13))
        call RemoveSavedHandle(XL_HT, h, 13)
    endif
endfunction

function XL_VMark takes unit c, unit t returns nothing
    local integer h = GetHandleId(t)
    call SaveReal(XL_HT, h, 0, XL_Clock + @MARK_T@)
    call SaveUnitHandle(XL_HT, h, 1, c)
    if not HaveSavedHandle(XL_HT, h, 13) then
        call SaveEffectHandle(XL_HT, h, 13, AddSpecialEffectTarget("@VMARK@", t, "overhead"))
    endif
    call XL_Track(t)
endfunction

function XL_ClearCMark takes unit t returns nothing
    local integer h = GetHandleId(t)
    call SaveReal(XL_HT, h, 4, 0.0)
    if HaveSavedHandle(XL_HT, h, 14) then
        call DestroyEffect(LoadEffectHandle(XL_HT, h, 14))
        call RemoveSavedHandle(XL_HT, h, 14)
    endif
endfunction

function XL_CMark takes unit c, unit t returns nothing
    local integer h = GetHandleId(t)
    local integer lv = GetUnitAbilityLevel(c, XL_S[10])
    if lv <= 0 or GetWidgetLife(t) <= 0.405 then
        return
    endif
    call SaveReal(XL_HT, h, 4, XL_Clock + @MARK_T@)
    call SaveInteger(XL_HT, h, 5, GetPlayerId(GetOwningPlayer(c)) + 1)
    call SaveReal(XL_HT, h, 18, XL_XAmp[lv])
    call SaveReal(XL_HT, h, 22, XL_XSteal[lv])
    if not HaveSavedHandle(XL_HT, h, 14) then
        call SaveEffectHandle(XL_HT, h, 14, AddSpecialEffectTarget("@CMARK@", t, "overhead"))
    endif
    call XL_Track(t)
endfunction

function XL_Burn takes unit c, unit t, real dps returns nothing
    local integer h = GetHandleId(t)
    if LoadReal(XL_HT, h, 7) <= XL_Clock or dps > LoadReal(XL_HT, h, 6) then
        call SaveReal(XL_HT, h, 6, dps)
        call SaveUnitHandle(XL_HT, h, 8, c)
    endif
    call SaveReal(XL_HT, h, 7, XL_Clock + @BURN_T@)
    call XL_Track(t)
endfunction

// Dark Heart Ritual: her spells heal her (Forsaken: the most hurt allied hero within range, or her)
function XL_Vamp takes unit c, real amt returns nothing
    local integer f = XL_Form(c)
    local group g
    local unit u
    local unit best
    local real r = 2.0
    local real q
    if f < 0 or amt <= 0.0 then
        return
    endif
    if f < 2 then
        call XL_Heal(c, amt * @VAMP@)
        return
    endif
    set best = c
    if GetWidgetLife(c) > 0.405 then
        set r = GetWidgetLife(c) / GetUnitState(c, UNIT_STATE_MAX_LIFE)
    endif
    set g = CreateGroup()
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @VAMP_FS_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and XL_Friend(u, GetOwningPlayer(c)) then
            set q = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
            if q < r then
                set r = q
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    call XL_Heal(best, amt * @VAMP_FS@)
    set g = null
    set best = null
endfunction

// all her spell damage: silence / mark bonuses, detonation, chaos marks, the ritual's heal
function XL_Dmg takes unit c, unit t, real amt, boolean chaos returns nothing
    local integer h = GetHandleId(t)
    local integer lv
    local real det = 0.0
    local boolean prev = XL_Busy
    if GetWidgetLife(t) <= 0.405 or amt <= 0.0 then
        return
    endif
    if LoadReal(XL_HT, h, 2) > XL_Clock and LoadUnitHandle(XL_HT, h, 3) == c then
        set amt = amt * (1.0 + @WAMP@)
    endif
    if LoadReal(XL_HT, h, 0) > XL_Clock and LoadUnitHandle(XL_HT, h, 1) == c then
        set lv = GetUnitAbilityLevel(c, XL_S[2])
        if lv > 0 then
            set amt = amt * (1.0 + XL_EAmp[lv])
            set det = XL_EDet[lv] + SS_Bonus(c, @EV_K@)
            call DestroyEffect(AddSpecialEffectTarget("@ORB@", t, "chest"))
        endif
        call XL_ClearVMark(t)
    endif
    if LoadReal(XL_HT, h, 4) > XL_Clock and IsUnitAlly(c, Player(LoadInteger(XL_HT, h, 5) - 1)) then
        set amt = amt * (1.0 + LoadReal(XL_HT, h, 18))
    endif
    if XL_Form(c) == 2 then
        call XL_CMark(c, t)
    endif
    set XL_Busy = true
    if chaos then
        call UnitDamageTarget(c, t, amt + det, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
    else
        call UnitDamageTarget(c, t, amt + det, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    endif
    set XL_Busy = prev
    call XL_Vamp(c, amt + det)
endfunction

// ---- jobs (0.03 s): 1 hit, 2 heal, 3 bolt, 4 eruption, 5 step blast, 6 convergence, 7 consumption, 8 chaos field
function XL_JNew takes integer k, unit c, real x, real y, real t returns integer
    local integer i = XL_N
    set XL_N = XL_N + 1
    set XL_JK[i] = k
    set XL_JU[i] = c
    set XL_JV[i] = null
    set XL_JD[i] = null
    set XL_JX[i] = x
    set XL_JY[i] = y
    set XL_JT[i] = t
    set XL_JR[i] = 0.0
    set XL_JA[i] = 0.0
    set XL_JL[i] = 0
    set XL_JN[i] = 0
    set XL_JF[i] = null
    set XL_JB[i] = null
    return i
endfunction

function XL_JDel takes integer i returns nothing
    local integer j = XL_N - 1
    if XL_JF[i] != null then
        call DestroyEffect(XL_JF[i])
    endif
    if XL_JB[i] != null then
        call DestroyLightning(XL_JB[i])
    endif
    if XL_JD[i] != null then
        call RemoveUnit(XL_JD[i])
    endif
    set XL_JK[i] = XL_JK[j]
    set XL_JU[i] = XL_JU[j]
    set XL_JV[i] = XL_JV[j]
    set XL_JD[i] = XL_JD[j]
    set XL_JX[i] = XL_JX[j]
    set XL_JY[i] = XL_JY[j]
    set XL_JT[i] = XL_JT[j]
    set XL_JR[i] = XL_JR[j]
    set XL_JA[i] = XL_JA[j]
    set XL_JL[i] = XL_JL[j]
    set XL_JN[i] = XL_JN[j]
    set XL_JF[i] = XL_JF[j]
    set XL_JB[i] = XL_JB[j]
    set XL_JU[j] = null
    set XL_JV[j] = null
    set XL_JD[j] = null
    set XL_JF[j] = null
    set XL_JB[j] = null
    set XL_N = j
endfunction

function XL_Bolt takes unit c, real a, string model returns nothing
    local integer i = XL_JNew(3, c, GetUnitX(c), GetUnitY(c), 5.0)
    set XL_JD[i] = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(c) + 40.0 * Cos(a), GetUnitY(c) + 40.0 * Sin(a), a * bj_RADTODEG)
    call SetUnitFlyHeight(XL_JD[i], 70.0, 0.0)
    set XL_JF[i] = AddSpecialEffectTarget(model, XL_JD[i], "origin")
    set XL_JA[i] = a
    set XL_JR[i] = @QRANGE@
endfunction

// area hit at a point: damage, and a burn when burn > 0
function XL_Area takes unit c, real x, real y, real r, real dmg, real burn, boolean chaos returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if XL_Ok(u, p, chaos) then
            call XL_Dmg(c, u, dmg, chaos)
            if burn > 0.0 and GetWidgetLife(u) > 0.405 then
                call XL_Burn(c, u, burn)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function XL_Pull takes integer i returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(XL_JU[i])
    local real dx
    local real dy
    local real d
    local real nx
    local real ny
    call GroupEnumUnitsInRange(g, XL_JX[i], XL_JY[i], @RV_R@ + 50.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if XL_Ok(u, p, false) and not IsUnitType(u, UNIT_TYPE_FLYING) then
            set dx = XL_JX[i] - GetUnitX(u)
            set dy = XL_JY[i] - GetUnitY(u)
            set d = SquareRoot(dx * dx + dy * dy)
            if d > 40.0 then
                set nx = GetUnitX(u) + dx / d * RMinBJ(10.0, d - 40.0)
                set ny = GetUnitY(u) + dy / d * RMinBJ(10.0, d - 40.0)
                if not IsTerrainPathable(nx, ny, PATHING_TYPE_WALKABILITY) then
                    call SetUnitX(u, nx)
                    call SetUnitY(u, ny)
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function XL_Implode takes integer i returns nothing
    local group g = CreateGroup()
    local unit u
    local unit c = XL_JU[i]
    local player p = GetOwningPlayer(c)
    local integer k = 0
    call DestroyEffect(AddSpecialEffect("@DISSIPATE@", XL_JX[i], XL_JY[i]))
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("@ORB@", XL_JX[i] + 180.0 * Cos(k * 0.7854), XL_JY[i] + 180.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call GroupEnumUnitsInRange(g, XL_JX[i], XL_JY[i], @RV_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if XL_Ok(u, p, false) then
            call XL_Dmg(c, u, XL_JR[i], false)
            if GetWidgetLife(u) > 0.405 then
                call XL_Cast(p, u, '@STUN@', 1, "thunderbolt")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set p = null
endfunction

function XL_Feed takes integer i returns boolean
    local unit c = XL_JU[i]
    local unit v = XL_JV[i]
    local real dx = GetUnitX(v) - GetUnitX(c)
    local real dy = GetUnitY(v) - GetUnitY(c)
    local real pct = @RF_PCT@
    local real amt
    local real before
    if GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405 or GetUnitCurrentOrder(c) != OrderId("drain") or dx * dx + dy * dy > 1000000.0 then
        set c = null
        set v = null
        return false
    endif
    if IsUnitType(v, UNIT_TYPE_HERO) then
        set pct = @RF_PCTH@
    endif
    set amt = (pct * GetUnitState(v, UNIT_STATE_MAX_LIFE) + SS_Bonus(c, @RF_K@)) * 0.5
    set before = GetWidgetLife(v)
    call XL_Dmg(c, v, amt, false)
    call XL_Heal(c, before - RMaxBJ(GetWidgetLife(v), 0.0))
    call DestroyEffect(AddSpecialEffectTarget("@BURN@", v, "chest"))
    if GetWidgetLife(v) <= 0.405 then
        call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MANA) + @RF_REFUND@ * GetUnitState(c, UNIT_STATE_MAX_MANA))
        call BlzEndUnitAbilityCooldown(c, '@WSTEP@')
        call DestroyEffect(AddSpecialEffectTarget("@ORB@", c, "chest"))
        set c = null
        set v = null
        return false
    endif
    call XL_Cast(GetOwningPlayer(c), v, '@SLOW@', 2, "slow")
    set c = null
    set v = null
    return true
endfunction

function XL_Field takes integer i returns nothing
    local group g = CreateGroup()
    local unit u
    local unit c = XL_JU[i]
    local player p = GetOwningPlayer(c)
    local real heal = SS_Bonus(c, @RX_K@)
    local real dmg = @RX_DMG@ + SS_Bonus(c, @RX_DK@)
    call DestroyEffect(AddSpecialEffect("@PACT@", XL_JX[i], XL_JY[i]))
    call GroupEnumUnitsInRange(g, XL_JX[i], XL_JY[i], @RX_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if XL_Friend(u, p) then
            call XL_Heal(u, @RX_HEAL@ * GetUnitState(u, UNIT_STATE_MAX_LIFE) + heal)
            call SaveReal(XL_HT, GetHandleId(u), 20, XL_Clock + 1.1)
            call XL_Cast(p, u, '@FRENZY@', 1, "bloodlust")
        elseif XL_Ok(u, p, true) then
            call XL_Dmg(c, u, dmg, true)
            if GetWidgetLife(u) > 0.405 then
                call XL_Cast(p, u, '@SLOW@', 3, "slow")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set p = null
endfunction

function XL_Fast takes nothing returns nothing
    local integer i = XL_N - 1
    local integer k
    local boolean done
    loop
        exitwhen i < 0
        set k = XL_JK[i]
        set XL_JT[i] = XL_JT[i] - 0.03
        set done = XL_JT[i] <= 0.0
        if k == 1 then
            if done and GetWidgetLife(XL_JV[i]) > 0.405 then
                call XL_Dmg(XL_JU[i], XL_JV[i], XL_JR[i], XL_JL[i] == 2)
                if XL_JL[i] == 1 and GetWidgetLife(XL_JV[i]) > 0.405 then
                    call XL_Cast(GetOwningPlayer(XL_JU[i]), XL_JV[i], '@SLOW@', 1, "slow")
                endif
            endif
        elseif k == 2 then
            if done then
                call XL_Heal(XL_JV[i], XL_JR[i])
                call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", XL_JV[i], "origin"))
            endif
        elseif k == 3 then
            set XL_JR[i] = XL_JR[i] - 33.0
            call SetUnitX(XL_JD[i], GetUnitX(XL_JD[i]) + 33.0 * Cos(XL_JA[i]))
            call SetUnitY(XL_JD[i], GetUnitY(XL_JD[i]) + 33.0 * Sin(XL_JA[i]))
            set done = XL_JR[i] <= 0.0
        elseif k == 4 then
            if done then
                call DestroyEffect(AddSpecialEffect("@ERUPT@", XL_JX[i], XL_JY[i]))
                call DestroyEffect(AddSpecialEffect("@ORB@", XL_JX[i], XL_JY[i]))
                call XL_Area(XL_JU[i], XL_JX[i], XL_JY[i], @QF_R@, XL_JR[i], XL_QBurn[XL_JL[i]], false)
            endif
        elseif k == 5 then
            if done then
                call DestroyEffect(AddSpecialEffect("@ORB@", XL_JX[i], XL_JY[i]))
                call DestroyEffect(AddSpecialEffect("@ERUPT@", XL_JX[i], XL_JY[i]))
                call XL_Area(XL_JU[i], XL_JX[i], XL_JY[i], @WF_R@, XL_JR[i], 0.0, false)
            endif
        elseif k == 6 then
            call XL_Pull(i)
            set XL_JA[i] = XL_JA[i] + 0.03
            if XL_JA[i] >= 0.3 then
                set XL_JA[i] = 0.0
                call DestroyEffect(AddSpecialEffect("@SUMMONFX@", XL_JX[i], XL_JY[i]))
            endif
            if done then
                call XL_Implode(i)
            endif
        elseif k == 7 then
            if XL_JB[i] != null then
                call MoveLightningEx(XL_JB[i], true, GetUnitX(XL_JU[i]), GetUnitY(XL_JU[i]), 60.0, GetUnitX(XL_JV[i]), GetUnitY(XL_JV[i]), 60.0)
            endif
            set XL_JA[i] = XL_JA[i] + 0.03
            if XL_JA[i] >= 0.5 then
                set XL_JA[i] = 0.0
                if not XL_Feed(i) then
                    set done = true
                endif
            elseif GetWidgetLife(XL_JU[i]) <= 0.405 or GetUnitCurrentOrder(XL_JU[i]) != OrderId("drain") then
                set done = true
            endif
        elseif k == 8 then
            set XL_JA[i] = XL_JA[i] + 0.03
            if XL_JA[i] >= 1.0 then
                set XL_JA[i] = 0.0
                set XL_JN[i] = XL_JN[i] - 1
                call XL_Field(i)
                set done = XL_JN[i] <= 0
            else
                set done = false
            endif
        endif
        if done then
            call XL_JDel(i)
        endif
        set i = i - 1
    endloop
endfunction

// ---- the spells
function XL_Volley takes unit c, integer lv, real x, real y, boolean chaos returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real a = Atan2(y - cy, x - cx)
    local real ca = Cos(a)
    local real sa = Sin(a)
    local real dx
    local real dy
    local real d
    local real dmg
    local real heal = XL_QXH[lv] + SS_Bonus(c, @QX_K@)
    local integer k = 0
    local integer i
    local string model = "@VBOLT@"
    if chaos then
        set dmg = XL_QX[lv] + SS_Bonus(c, @QX_K@)
        set model = "@CBOLT@"
    else
        set dmg = XL_QV[lv] + SS_Bonus(c, @QV_K@)
    endif
    loop
        exitwhen k > 4
        call XL_Bolt(c, a + (k - 2) * 0.2, model)
        set k = k + 1
    endloop
    call GroupEnumUnitsInRange(g, cx, cy, @QRANGE@ + 50.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set dx = GetUnitX(u) - cx
        set dy = GetUnitY(u) - cy
        set d = SquareRoot(dx * dx + dy * dy)
        if u != c and (d <= 150.0 or (dx * ca + dy * sa) / d >= 0.9) then
            if XL_Ok(u, p, chaos) then
                set i = XL_JNew(1, c, 0.0, 0.0, d / 1100.0)
                set XL_JV[i] = u
                set XL_JR[i] = dmg
                if chaos then
                    set XL_JL[i] = 2
                else
                    set XL_JL[i] = 1
                endif
            elseif chaos and XL_Friend(u, p) then
                set i = XL_JNew(2, c, 0.0, 0.0, d / 1100.0)
                set XL_JV[i] = u
                set XL_JR[i] = heal
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function XL_Silence takes unit c, integer lv, real x, real y returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    local real dmg = XL_WV[lv] + SS_Bonus(c, @WV_K@)
    call DestroyEffect(AddSpecialEffect("@SILFX@", x, y))
    call XL_CastAt(p, x, y, '@SILENCE@', lv, "silence")
    call GroupEnumUnitsInRange(g, x, y, @WV_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if XL_Ok(u, p, false) then
            call SaveReal(XL_HT, GetHandleId(u), 2, XL_Clock + XL_WSil[lv])
            call SaveUnitHandle(XL_HT, GetHandleId(u), 3, c)
            call XL_Dmg(c, u, dmg, false)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function XL_Step takes unit c, integer lv, real x, real y returns nothing
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local real dx = x - x0
    local real dy = y - y0
    local real d = SquareRoot(dx * dx + dy * dy)
    local real dmg = XL_WF[lv] + SS_Bonus(c, @WF_K@)
    local integer i
    call DestroyEffect(AddSpecialEffect("@BLINK1@", x0, y0))
    call SetUnitPosition(c, x, y)
    call DestroyEffect(AddSpecialEffectTarget("@BLINK2@", c, "origin"))
    set i = XL_JNew(5, c, x0, y0, @WF_DELAY@)
    set XL_JR[i] = dmg
    call DestroyEffect(AddSpecialEffect("@WARN@", x0, y0))
    set i = XL_JNew(5, c, GetUnitX(c), GetUnitY(c), @WF_DELAY@)
    set XL_JR[i] = dmg
    call DestroyEffect(AddSpecialEffect("@WARN@", GetUnitX(c), GetUnitY(c)))
endfunction

function XL_Summon takes unit c, integer lv returns nothing
    local integer k = 0
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    local real x
    local real y
    local unit s
    loop
        exitwhen k >= XL_EN[lv]
        set x = GetUnitX(c) + 150.0 * Cos(a + (k - 1) * 0.9)
        set y = GetUnitY(c) + 150.0 * Sin(a + (k - 1) * 0.9)
        set s = CreateUnit(GetOwningPlayer(c), XL_EType[lv], x, y, GetUnitFacing(c))
        call UnitApplyTimedLife(s, 'BTLF', @EF_LIFE@)
        call BlzSetUnitMaxHP(s, BlzGetUnitMaxHP(s) + R2I(SS_Bonus(c, @EF_HP@)))
        call SetWidgetLife(s, GetUnitState(s, UNIT_STATE_MAX_LIFE))
        call BlzSetUnitBaseDamage(s, BlzGetUnitBaseDamage(s, 0) + R2I(SS_Bonus(c, @EF_DMG@)), 0)
        call SaveReal(XL_HT, GetHandleId(s), 16, XL_EBurn[lv])
        call SaveUnitHandle(XL_HT, GetHandleId(s), 17, c)
        call DestroyEffect(AddSpecialEffect("@SUMMONFX@", x, y))
        set k = k + 1
    endloop
    set s = null
endfunction

// a Sigil shield (keys 9-12, 15); a stronger one still up stays
function XL_Shield takes unit c, unit t, real amt returns nothing
    local integer h = GetHandleId(t)
    if LoadReal(XL_HT, h, 10) > XL_Clock and LoadReal(XL_HT, h, 9) >= amt then
        return
    endif
    call SaveReal(XL_HT, h, 9, amt)
    call SaveReal(XL_HT, h, 10, XL_Clock + @WX_TIME@)
    call SaveReal(XL_HT, h, 11, amt)
    call SaveUnitHandle(XL_HT, h, 12, c)
    if not HaveSavedHandle(XL_HT, h, 15) then
        call SaveEffectHandle(XL_HT, h, 15, AddSpecialEffectTarget("@SHIELDFX@", t, "origin"))
    endif
    call XL_Track(t)
endfunction

// Sigil of the Lamb: the target is cleansed and shielded, the allied heroes near it get half a shield
function XL_Sigil takes unit c, integer lv, unit t returns nothing
    local real amt = XL_WX[lv] + SS_Bonus(c, @WX_K@)
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call UnitRemoveBuffs(t, false, true)
    call DestroyEffect(AddSpecialEffectTarget("@DISPEL@", t, "origin"))
    call SaveReal(XL_HT, GetHandleId(t), 10, 0.0)
    call XL_Shield(c, t, amt)
    call GroupEnumUnitsInRange(g, GetUnitX(t), GetUnitY(t), @WX_SPLASH_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != t and IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and XL_Friend(u, p) then
            call XL_Shield(c, u, amt * @WX_SPLASH@)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function XL_Burst takes unit t returns nothing
    local integer h = GetHandleId(t)
    local unit c = LoadUnitHandle(XL_HT, h, 12)
    local real dmg = LoadReal(XL_HT, h, 11) * @WX_BURST@
    call SaveReal(XL_HT, h, 9, 0.0)
    call SaveReal(XL_HT, h, 11, 0.0)
    if HaveSavedHandle(XL_HT, h, 15) then
        call DestroyEffect(LoadEffectHandle(XL_HT, h, 15))
        call RemoveSavedHandle(XL_HT, h, 15)
    endif
    if c != null and GetWidgetLife(t) > 0.405 then
        call DestroyEffect(AddSpecialEffect("@SILFX@", GetUnitX(t), GetUnitY(t)))
        call DestroyEffect(AddSpecialEffect("@ORB@", GetUnitX(t), GetUnitY(t)))
        call XL_CastAt(GetOwningPlayer(c), GetUnitX(t), GetUnitY(t), '@SILENCE@', 4, "silence")
        call XL_Area(c, GetUnitX(t), GetUnitY(t), @WX_R@, dmg, 0.0, true)
    endif
    set c = null
endfunction

function XL_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, id)
    local integer i
    if XL_Form(c) < 0 then
        set c = null
        return
    endif
    if id == XL_S[0] then
        call XL_Volley(c, lv, GetSpellTargetX(), GetSpellTargetY(), false)
    elseif id == XL_S[1] then
        call XL_Silence(c, lv, GetSpellTargetX(), GetSpellTargetY())
    elseif id == XL_S[3] then
        set i = XL_JNew(6, c, GetSpellTargetX(), GetSpellTargetY(), @RV_PULL@)
        set XL_JR[i] = @RV@ + SS_Bonus(c, @RV_K@)
        call DestroyEffect(AddSpecialEffect("@PORTAL@", XL_JX[i], XL_JY[i]))
    elseif id == XL_S[4] then
        set i = XL_JNew(4, c, GetSpellTargetX(), GetSpellTargetY(), @QF_DELAY@)
        set XL_JR[i] = XL_QF[lv] + SS_Bonus(c, @QF_K@)
        set XL_JL[i] = lv
        call DestroyEffect(AddSpecialEffect("@WARN@", XL_JX[i], XL_JY[i]))
    elseif id == XL_S[5] then
        call XL_Step(c, lv, GetSpellTargetX(), GetSpellTargetY())
    elseif id == XL_S[6] then
        call XL_Summon(c, lv)
    elseif id == XL_S[7] then
        set i = XL_JNew(7, c, 0.0, 0.0, @RF_TIME@ + 0.3)
        set XL_JV[i] = GetSpellTargetUnit()
        set XL_JB[i] = AddLightningEx("DRAL", true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(XL_JV[i]), GetUnitY(XL_JV[i]), 60.0)
    elseif id == XL_S[8] then
        call XL_Volley(c, lv, GetSpellTargetX(), GetSpellTargetY(), true)
    elseif id == XL_S[9] then
        call XL_Sigil(c, lv, GetSpellTargetUnit())
    elseif id == XL_S[11] then
        set i = XL_JNew(8, c, GetSpellTargetX(), GetSpellTargetY(), 99.0)
        set XL_JN[i] = @RX_TIME@
        set XL_JA[i] = 1.0
        set XL_JF[i] = AddSpecialEffect("@ZONE@", XL_JX[i], XL_JY[i])
    endif
    set c = null
endfunction

// ---- attacks: Shadow Mark, voidwalker burns, Chaos Mark; Undying Pact and Chaos Convergence cut damage, Sigil
// shields soak every hit
function XL_OnDamage takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit t = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local integer h = GetHandleId(t)
    local integer lv
    local unit o
    local real sh
    local boolean atk = BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL
    if d <= 0.0 or t == null then
        set s = null
        set t = null
        return
    endif
    if LoadReal(XL_HT, h, 19) > XL_Clock then
        call BlzSetEventDamage(0.0)
        set s = null
        set t = null
        return
    endif
    if not XL_Busy and s != null then
        if atk and XL_Form(s) == 0 and IsUnitEnemy(t, GetOwningPlayer(s)) then
            set lv = GetUnitAbilityLevel(s, XL_S[2])
            if lv > 0 then
                if LoadReal(XL_HT, h, 0) > XL_Clock and LoadUnitHandle(XL_HT, h, 1) == s then
                    set d = d * (1.0 + XL_EAmp[lv])
                endif
                call XL_VMark(s, t)
            endif
        elseif atk and LoadReal(XL_HT, GetHandleId(s), 16) > 0.0 and IsUnitEnemy(t, GetOwningPlayer(s)) then
            set o = LoadUnitHandle(XL_HT, GetHandleId(s), 17)
            set lv = GetUnitAbilityLevel(o, XL_S[2])
            if lv > 0 and LoadReal(XL_HT, h, 0) > XL_Clock and LoadUnitHandle(XL_HT, h, 1) == o then
                set d = d * (1.0 + XL_EAmp[lv])
            endif
            if not IsUnitType(t, UNIT_TYPE_STRUCTURE) then
                call XL_Burn(s, t, LoadReal(XL_HT, GetHandleId(s), 16))
            endif
        endif
        if LoadReal(XL_HT, h, 4) > XL_Clock and IsUnitAlly(s, Player(LoadInteger(XL_HT, h, 5) - 1)) then
            set d = d * (1.0 + LoadReal(XL_HT, h, 18))
            if atk then
                call XL_Heal(s, d * LoadReal(XL_HT, h, 22))
            endif
        endif
        // Chaos Mark: Forsaken's attacks mark as well (after the bonus: the marking hit is not amplified twice)
        if atk and XL_Form(s) == 2 and IsUnitEnemy(t, GetOwningPlayer(s)) and not IsUnitType(t, UNIT_TYPE_STRUCTURE) then
            call XL_CMark(s, t)
        endif
    endif
    if LoadReal(XL_HT, h, 20) > XL_Clock then
        set d = d * (1.0 - @RX_DR@)
    endif
    set sh = LoadReal(XL_HT, h, 9)
    if sh > 0.0 and LoadReal(XL_HT, h, 10) > XL_Clock then
        if d < sh then
            call SaveReal(XL_HT, h, 9, sh - d)
            set d = 0.0
        else
            call SaveReal(XL_HT, h, 9, 0.0)
            call SaveReal(XL_HT, h, 10, 0.0)
            set d = d - sh
        endif
    endif
    call BlzSetEventDamage(d)
    set s = null
    set t = null
    set o = null
endfunction

// ---- Undying Pact (Forsaken Heart): the first allied hero near a Forsaken Xal'atath that would die keeps 1 life,
// heals and ignores damage for a moment; once per PACT_CD for each Xal'atath (key 45)
function XL_PactFind takes nothing returns nothing
    local unit x = GetEnumUnit()
    if XL_Pact == null and XL_Form(x) == 2 and GetWidgetLife(x) > 0.405 and LoadReal(XL_HT, GetHandleId(x), 45) <= XL_Clock and IsUnitAlly(XL_PactT, GetOwningPlayer(x)) and IsUnitInRange(XL_PactT, x, @PACT_R@) then
        set XL_Pact = x
    endif
    set x = null
endfunction

function XL_OnDamaged takes nothing returns nothing
    local unit t = BlzGetEventDamageTarget()
    local integer h = GetHandleId(t)
    local real life = GetWidgetLife(t)
    local texttag tt
    if t == null or GetEventDamage() <= 0.0 or life <= 0.405 then
        set t = null
        return
    endif
    if LoadReal(XL_HT, h, 19) > XL_Clock then
        call BlzSetEventDamage(0.0)
    elseif GetEventDamage() >= life - 0.405 and IsUnitType(t, UNIT_TYPE_HERO) and not IsUnitIllusion(t) then
        set XL_PactT = t
        set XL_Pact = null
        call ForGroup(XL_G, function XL_PactFind)
        if XL_Pact != null then
            call SaveReal(XL_HT, GetHandleId(XL_Pact), 45, XL_Clock + @PACT_CD@)
            call BlzSetEventDamage(0.0)
            call SetWidgetLife(t, 1.0 + @PACT_HEAL@ * GetUnitState(t, UNIT_STATE_MAX_LIFE))
            call SaveReal(XL_HT, h, 19, XL_Clock + @PACT_T@)
            if not HaveSavedHandle(XL_HT, h, 21) then
                call SaveEffectHandle(XL_HT, h, 21, AddSpecialEffectTarget("@GODFX@", t, "origin"))
            endif
            call XL_Track(t)
            call DestroyEffect(AddSpecialEffectTarget("@PACT@", t, "origin"))
            call DestroyEffect(AddSpecialEffectTarget("@ANIMATE@", XL_Pact, "origin"))
            set tt = CreateTextTag()
            call SetTextTagText(tt, "Undying Pact!", 0.024)
            call SetTextTagPosUnit(tt, t, 40.0)
            call SetTextTagColor(tt, 128, 224, 255, 255)
            call SetTextTagVelocity(tt, 0.0, 0.04)
            call SetTextTagPermanent(tt, false)
            call SetTextTagLifespan(tt, 2.0)
            call SetTextTagFadepoint(tt, 1.4)
            set tt = null
        endif
        set XL_PactT = null
        set XL_Pact = null
    endif
    set t = null
endfunction

// ---- 0.25 s: marks, burns (every 0.5 s), shields
function XL_TrackEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer h = GetHandleId(u)
    local boolean live = GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405
    local boolean keep = false
    if HaveSavedHandle(XL_HT, h, 13) then
        if live and LoadReal(XL_HT, h, 0) > XL_Clock then
            set keep = true
        else
            call XL_ClearVMark(u)
        endif
    endif
    if HaveSavedHandle(XL_HT, h, 14) then
        if live and LoadReal(XL_HT, h, 4) > XL_Clock then
            set keep = true
        else
            call XL_ClearCMark(u)
        endif
    endif
    if live and LoadReal(XL_HT, h, 7) > XL_Clock then
        set keep = true
        if XL_Half then
            call DestroyEffect(AddSpecialEffectTarget("@BURN@", u, "chest"))
            call XL_Dmg(LoadUnitHandle(XL_HT, h, 8), u, LoadReal(XL_HT, h, 6) * 0.5, false)
        endif
    endif
    if LoadReal(XL_HT, h, 11) > 0.0 then
        if live and LoadReal(XL_HT, h, 10) > XL_Clock and LoadReal(XL_HT, h, 9) > 0.0 then
            set keep = true
        else
            call XL_Burst(u)
        endif
    endif
    if HaveSavedHandle(XL_HT, h, 21) then
        if live and LoadReal(XL_HT, h, 19) > XL_Clock then
            set keep = true
        else
            call DestroyEffect(LoadEffectHandle(XL_HT, h, 21))
            call RemoveSavedHandle(XL_HT, h, 21)
        endif
    endif
    if not keep then
        call GroupRemoveUnit(XL_Tracked, u)
    endif
    set u = null
endfunction

// ---- the Void's Judgement
function XL_ClearEach takes nothing returns nothing
    local unit c = GetEnumUnit()
    if LoadUnitHandle(XL_HT, GetHandleId(c), 50) == XL_Cur then
        call GroupAddUnit(XL_Swap, c)
    endif
    set c = null
endfunction

function XL_ClearSiege takes unit h returns nothing
    local unit c
    set XL_Cur = h
    call GroupClear(XL_Swap)
    call ForGroup(XL_SiegeG, function XL_ClearEach)
    loop
        set c = FirstOfGroup(XL_Swap)
        exitwhen c == null
        call GroupRemoveUnit(XL_Swap, c)
        call GroupRemoveUnit(XL_SiegeG, c)
        call FlushChildHashtable(XL_HT, GetHandleId(c))
        call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(c), GetUnitY(c)))
        call RemoveUnit(c)
    endloop
    call SaveInteger(XL_HT, GetHandleId(h), 32, 0)
endfunction

function XL_HuntEach takes nothing returns nothing
    local unit c = GetEnumUnit()
    if LoadUnitHandle(XL_HT, GetHandleId(c), 50) == XL_Cur and GetWidgetLife(XL_Cur) > 0.405 then
        call IssueTargetOrder(c, "attack", XL_Cur)
    endif
    set c = null
endfunction

function XL_SpawnSiege takes unit h returns nothing
    local integer k = 0
    local real a
    local real x
    local real y
    local unit c
    loop
        exitwhen k >= @NSIEGE@
        set a = k * 6.2832 / @NSIEGE@
        set x = GetUnitX(h) + 500.0 * Cos(a)
        set y = GetUnitY(h) + 500.0 * Sin(a)
        set c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), XL_SiegeId[k], x, y, a * bj_RADTODEG + 180.0)
        call DestroyEffect(AddSpecialEffect("@PORTAL@", x, y))
        call RemoveGuardPosition(c)
        call BlzSetUnitMaxHP(c, R2I(BlzGetUnitMaxHP(c) * @SIEGE_HP@))
        call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
        call BlzSetUnitBaseDamage(c, R2I(BlzGetUnitBaseDamage(c, 0) * @SIEGE_DMG@ + 0.5), 0)
        call SaveUnitHandle(XL_HT, GetHandleId(c), 50, h)
        call GroupAddUnit(XL_SiegeG, c)
        call TriggerRegisterUnitEvent(XL_TrgVoid, c, EVENT_UNIT_DEATH)
        call IssueTargetOrder(c, "attack", h)
        set k = k + 1
    endloop
    call SaveInteger(XL_HT, GetHandleId(h), 32, @NSIEGE@)
    call SaveInteger(XL_HT, GetHandleId(h), 31, 2)
    call SaveReal(XL_HT, GetHandleId(h), 33, @TIMEOUT@)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffcc66ffThe Void judges " + GetPlayerName(GetOwningPlayer(h)) + "'s Xal'atath!|r Defeat its ten creatures within @TIMEOUT@ seconds to claim the Voidflame - die, and she is cast out.")
    set c = null
endfunction

function XL_Win takes unit h, real x, real y returns nothing
    local item it
    call SaveInteger(XL_HT, GetHandleId(h), 31, 3)
    call DestroyEffect(AddSpecialEffect("@PORTAL@", x, y))
    call DestroyEffect(AddSpecialEffect("@ORB@", x, y))
    if GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER then
        call SaveBoolean(XL_HT, GetHandleId(h), 30, true)
        set it = CreateItem('@EMBER@', GetUnitX(h), GetUnitY(h))
        call UnitAddItem(h, it)
    else
        call CreateItem('@EMBER@', x, y)
        call PingMinimap(x, y, 4.0)
    endif
    call Msg("The last void creature falls - " + GetPlayerName(GetOwningPlayer(h)) + "'s Xal'atath has passed the Void's judgement: the |cffcc66ffVoidflame Ember|r is hers.")
    set it = null
endfunction

function XL_Fail takes unit h returns nothing
    call XL_ClearSiege(h)
    call SaveInteger(XL_HT, GetHandleId(h), 31, 4)
    call DestroyEffect(AddSpecialEffect("@DISSIPATE@", GetUnitX(h), GetUnitY(h)))
    call Msg("|cff80e0ffThe Void casts out " + GetPlayerName(GetOwningPlayer(h)) + "'s Xal'atath.|r She returns as |cff80e0ffForsaken Xal'atath|r, a mistress of chaos magic.")
endfunction

// ---- Forsaken for good: a NEW Forsaken Xal'atath (@FS@) takes her place.  (A morph to the Forsaken type left her
// without spells in game, twice, so there is no morph any more.)  Same owner, spot, facing, level, experience,
// attributes (+@FS_STR@ STR), items, life / mana share and selection; the skill points she had spent come back and buy the
// same levels of the Forsaken skills.  Her XL_HT data (keys 30+) and LV_HT data (levels counted / attribute points
// spent, via XL_LvHT = LV_HT set by the AIW layer's lv_code) move to the new hero first, so its level-up gives nothing twice.  Her innate and armor come with the type.
function XL_FsSwap takes unit u returns nothing
    local integer k = GetHandleId(u)
    local player p = GetOwningPlayer(u)
    local unit n
    local integer kn
    local integer i = 30
    local integer lv = 0
    local item it
    local real lf = GetWidgetLife(u) / RMaxBJ(1.0, GetUnitState(u, UNIT_STATE_MAX_LIFE))
    local real mf = GetUnitState(u, UNIT_STATE_MANA) / RMaxBJ(1.0, GetUnitState(u, UNIT_STATE_MAX_MANA))
    local integer pts = GetHeroSkillPoints(u)
    local boolean sel = IsUnitSelected(u, GetLocalPlayer())
    set n = CreateUnit(p, '@FS@', GetUnitX(u), GetUnitY(u), GetUnitFacing(u))
    set kn = GetHandleId(n)
    loop
        exitwhen i > 99
        if HaveSavedInteger(XL_HT, k, i) then
            call SaveInteger(XL_HT, kn, i, LoadInteger(XL_HT, k, i))
        endif
        if HaveSavedReal(XL_HT, k, i) then
            call SaveReal(XL_HT, kn, i, LoadReal(XL_HT, k, i))
        endif
        if HaveSavedBoolean(XL_HT, k, i) then
            call SaveBoolean(XL_HT, kn, i, LoadBoolean(XL_HT, k, i))
        endif
        set i = i + 1
    endloop
    call SaveInteger(XL_HT, kn, 31, 5)
    call SaveInteger(XL_HT, kn, 35, 3)
    if XL_LvHT != null then
        call SaveInteger(XL_LvHT, kn, 0, LoadInteger(XL_LvHT, k, 0))
        call SaveInteger(XL_LvHT, kn, 1, LoadInteger(XL_LvHT, k, 1))
    endif
    if not IsUnitInGroup(n, XL_G) then
        call GroupAddUnit(XL_G, n)
    endif
    if GetHeroLevel(u) > 1 then
        call SetHeroLevel(n, GetHeroLevel(u), false)
    endif
    call SetHeroXP(n, GetHeroXP(u), false)
    call SetHeroStr(n, GetHeroStr(u, false) + @FS_STR@, true)
    call SetHeroAgi(n, GetHeroAgi(u, false), true)
    call SetHeroInt(n, GetHeroInt(u, false), true)
    set i = 0
    loop
        exitwhen i > 5
        set it = UnitItemInSlot(u, i)
        if it != null then
            call UnitRemoveItem(u, it)
            call UnitAddItem(n, it)
            call UnitDropItemSlot(n, it, i)
        endif
        set i = i + 1
    endloop
    // her points: the unspent ones + the ones in the slots, then the same levels of the Forsaken skills
    set i = 0
    loop
        exitwhen i > 3
        set lv = lv + GetUnitAbilityLevel(u, XL_Slot[i])
        set i = i + 1
    endloop
    call UnitModifySkillPoints(n, pts + lv - GetHeroSkillPoints(n))
    set i = 0
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, XL_Slot[i])
        loop
            exitwhen lv <= 0
            call SelectHeroSkill(n, XL_S[8 + i])
            set lv = lv - 1
        endloop
        set i = i + 1
    endloop
    call SetWidgetLife(n, RMaxBJ(1.0, lf * GetUnitState(n, UNIT_STATE_MAX_LIFE)))
    call SetUnitState(n, UNIT_STATE_MANA, mf * GetUnitState(n, UNIT_STATE_MAX_MANA))
    call SetPlayerTechMaxAllowed(p, '@HERO@', 0)
    call GroupRemoveUnit(XL_G, u)
    call FlushChildHashtable(XL_HT, k)
    if XL_LvHT != null then
        call FlushChildHashtable(XL_LvHT, k)
    endif
    call ShowUnit(u, false)
    call RemoveUnit(u)
    if sel then
        call SelectUnit(n, true)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@ANIMATE@", n, "origin"))
    call DestroyEffect(AddSpecialEffect("@DISSIPATE@", GetUnitX(n), GetUnitY(n)))
    call DisplayTextToPlayer(p, 0, 0, "|cff80e0ffForsaken Xal'atath|r has her own skills (Chaos Volley, Sigil of the Lamb, Chaos Mark, Chaos Convergence): the points you had spent were moved to them.")
    set n = null
    set it = null
    set p = null
endfunction

function XL_FsEach takes nothing returns nothing
    call XL_FsSwap(GetEnumUnit())
endfunction

function XL_OnVoidDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit h = LoadUnitHandle(XL_HT, GetHandleId(c), 50)
    local integer n
    if h == null or not IsUnitInGroup(c, XL_SiegeG) then
        set c = null
        return
    endif
    call GroupRemoveUnit(XL_SiegeG, c)
    call FlushChildHashtable(XL_HT, GetHandleId(c))
    set n = LoadInteger(XL_HT, GetHandleId(h), 32) - 1
    call SaveInteger(XL_HT, GetHandleId(h), 32, n)
    if n <= 0 and LoadInteger(XL_HT, GetHandleId(h), 31) == 2 then
        call XL_Win(h, GetUnitX(c), GetUnitY(c))
    endif
    set c = null
    set h = null
endfunction

function XL_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == '@EMBER@' then
        if XL_Form(u) < 0 then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only Xal'atath can carry the Voidflame Ember.")
        elseif LoadInteger(XL_HT, GetHandleId(u), 31) < 4 and not LoadBoolean(XL_HT, GetHandleId(u), 30) then
            call SaveBoolean(XL_HT, GetHandleId(u), 30, true)
            call DestroyEffect(AddSpecialEffectTarget("@ORB@", u, "chest"))
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffcc66ffVoidflame Ascension unlocked|r - press D to become the Voidflame.")
        endif
    endif
    set u = null
    set it = null
endfunction

function XL_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if XL_Form(h) == 0 and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and LoadInteger(XL_HT, GetHandleId(h), 31) == 0 then
        call SaveInteger(XL_HT, GetHandleId(h), 31, 1)
        call SaveReal(XL_HT, GetHandleId(h), 33, @WARNSEC@)
        call DestroyEffect(AddSpecialEffectTarget("@SUMMONFX@", h, "origin"))
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffcc66ffThe Void stirs around Xal'atath... in @WARNSEC@ seconds it comes to judge her.|r")
    endif
    set h = null
endfunction

// Dark Heart Ritual (INT) and the trial lost when she dies
function XL_GainEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer n = LoadInteger(XL_HT, GetHandleId(u), 34)
    if GetWidgetLife(u) > 0.405 and n < @INT_MAX@ and IsUnitEnemy(XL_Dead, GetOwningPlayer(u)) and IsUnitInRange(u, XL_Dead, @INT_R@) then
        call SaveInteger(XL_HT, GetHandleId(u), 34, n + @INT_GAIN@)
        call SetHeroInt(u, GetHeroInt(u, false) + @INT_GAIN@, true)
        call DestroyEffect(AddSpecialEffectTarget("@ORB@", u, "overhead"))
    endif
    set u = null
endfunction

function XL_OnDeath takes nothing returns nothing
    set XL_Dead = GetTriggerUnit()
    if IsUnitType(XL_Dead, UNIT_TYPE_HERO) and not IsUnitIllusion(XL_Dead) then
        call ForGroup(XL_G, function XL_GainEach)
        if XL_Form(XL_Dead) >= 0 and LoadInteger(XL_HT, GetHandleId(XL_Dead), 31) == 2 then
            call XL_Fail(XL_Dead)
        endif
    endif
    set XL_Dead = null
endfunction

// ---- her spells follow her form (per unit: no player-wide hiding).  Void / Voidflame: the spells of the current form
// at the levels of the hidden slots; the other form's spells are REMOVED when the form changes, and one that left
// while cooling down comes back greyed until its time is up (keys 60+ / 70+).  Forsaken: her own hero skills, nothing
// to do here (XL_FsSwap sets her up once).
function XL_Sync takes unit u returns nothing
    local integer h = GetHandleId(u)
    local integer f = XL_Form(u)
    local integer was = LoadInteger(XL_HT, h, 35) - 1
    local integer i = 0
    local integer a
    local integer lv
    local real r
    if f < 0 then
        return
    endif
    if f != was then
        call SaveInteger(XL_HT, h, 35, f + 1)
        if was == 0 or was == 1 then
            loop
                exitwhen i > 3
                set a = XL_S[was * 4 + i]
                if GetUnitAbilityLevel(u, a) > 0 then
                    set r = XL_Clock + BlzGetUnitAbilityCooldownRemaining(u, a)
                    if r > LoadReal(XL_HT, h, 60 + was * 4 + i) then
                        call SaveReal(XL_HT, h, 60 + was * 4 + i, r)
                    endif
                    call UnitRemoveAbility(u, a)
                endif
                call SaveBoolean(XL_HT, h, 70 + was * 4 + i, false)
                set i = i + 1
            endloop
            call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(u), GetUnitY(u)))
        endif
        if f == 0 then
            call SetPlayerTechMaxAllowed(GetOwningPlayer(u), '@HERO@', 1)
        else
            call SetPlayerTechMaxAllowed(GetOwningPlayer(u), '@HERO@', 0)
        endif
    endif
    if f == 2 then
        return
    endif
    set i = 0
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, XL_Slot[i])
        set a = XL_S[f * 4 + i]
        if lv > 0 then
            if GetUnitAbilityLevel(u, a) == 0 then
                call UnitAddAbility(u, a)
                call UnitMakeAbilityPermanent(u, true, a)
                if LoadReal(XL_HT, h, 60 + f * 4 + i) > XL_Clock + 0.25 then
                    call BlzUnitDisableAbility(u, a, true, false)
                    call SaveBoolean(XL_HT, h, 70 + f * 4 + i, true)
                endif
            endif
            if GetUnitAbilityLevel(u, a) != lv then
                call SetUnitAbilityLevel(u, a, lv)
            endif
            if LoadBoolean(XL_HT, h, 70 + f * 4 + i) and LoadReal(XL_HT, h, 60 + f * 4 + i) <= XL_Clock then
                call SaveBoolean(XL_HT, h, 70 + f * 4 + i, false)
                call BlzUnitDisableAbility(u, a, false, false)
            endif
        endif
        set i = i + 1
    endloop
    if LoadBoolean(XL_HT, h, 30) and LoadInteger(XL_HT, h, 31) < 4 and GetUnitAbilityLevel(u, '@VMORPH@') == 0 then
        call UnitAddAbility(u, '@VMORPH@')
        call UnitMakeAbilityPermanent(u, true, '@VMORPH@')
    endif
endfunction

// every 0.03 s: a form change is handled at once (no moment with both forms' spells)
function XL_FormEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer f = XL_Form(u)
    if f >= 0 and f != LoadInteger(XL_HT, GetHandleId(u), 35) - 1 then
        call XL_Sync(u)
    endif
    set u = null
endfunction

function XL_FormTick takes nothing returns nothing
    call ForGroup(XL_G, function XL_FormEach)
endfunction

// a skill learned: her spell shows up at once
function XL_OnSkill takes nothing returns nothing
    if XL_Form(GetTriggerUnit()) >= 0 then
        call XL_Sync(GetTriggerUnit())
    endif
endfunction

// Forsaken Heart: allies around her regenerate (every 0.5 s)
function XL_Aura takes unit c returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    local real x = (@AURA_REGEN@ + SS_Bonus(c, @AURA_K@)) * 0.5
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @AURA_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if XL_Friend(u, p) then
            call XL_Heal(u, x)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

function XL_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer h = GetHandleId(u)
    local integer st = LoadInteger(XL_HT, h, 31)
    local boolean live = GetWidgetLife(u) > 0.405
    local real t
    local integer n
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(XL_G, u)
        set u = null
        return
    endif
    call XL_Sync(u)
    if live and XL_Half and XL_Form(u) == 2 then
        call XL_Aura(u)
    endif
    if st == 1 and live then
        set t = LoadReal(XL_HT, h, 33) - 0.25
        call SaveReal(XL_HT, h, 33, t)
        if t <= 0.0 then
            call XL_SpawnSiege(u)
        endif
    elseif st == 2 and live then
        set t = LoadReal(XL_HT, h, 33) - 0.25
        call SaveReal(XL_HT, h, 33, t)
        set n = LoadInteger(XL_HT, h, 36) + 1
        if n >= 12 then
            set n = 0
            set XL_Cur = u
            call ForGroup(XL_SiegeG, function XL_HuntEach)
        endif
        call SaveInteger(XL_HT, h, 36, n)
        if t <= 0.0 then
            call XL_Fail(u)
        endif
    elseif st == 4 and live then
        // lost the trial: swapped for a new Forsaken Xal'atath after this pass over XL_G (XL_Tick)
        if XL_Form(u) != 2 and not IsUnitPaused(u) then
            call GroupAddUnit(XL_FsG, u)
        endif
    elseif live and XL_Form(u) == 0 and LoadBoolean(XL_HT, h, 30) and st < 4 and GetPlayerController(GetOwningPlayer(u)) == MAP_CONTROL_COMPUTER and GetUnitCurrentOrder(u) != OrderId("drain") then
        call IssueImmediateOrder(u, "robogoblin")
    endif
    set u = null
endfunction

function XL_Tick takes nothing returns nothing
    set XL_Clock = XL_Clock + 0.25
    set XL_Half = not XL_Half
    call ForGroup(XL_G, function XL_Each)
    call ForGroup(XL_FsG, function XL_FsEach)
    call GroupClear(XL_FsG)
    call ForGroup(XL_Tracked, function XL_TrackEach)
endfunction

function XL_Enter takes nothing returns nothing
    if XL_Form(GetTriggerUnit()) >= 0 and not IsUnitInGroup(GetTriggerUnit(), XL_G) then
        call GroupAddUnit(XL_G, GetTriggerUnit())
    endif
endfunction

// ---- sandbox buttons (selected heroes of XL_TestP)
function XL_TestTrialEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetOwningPlayer(h) == XL_TestP and IsUnitSelected(h, XL_TestP) and LoadInteger(XL_HT, GetHandleId(h), 31) <= 1 then
        call SaveInteger(XL_HT, GetHandleId(h), 31, 1)
        call SaveReal(XL_HT, GetHandleId(h), 33, 1.0)
    endif
    set h = null
endfunction

function XL_TestWinEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetOwningPlayer(h) == XL_TestP and IsUnitSelected(h, XL_TestP) and LoadInteger(XL_HT, GetHandleId(h), 31) < 3 then
        call XL_ClearSiege(h)
        call XL_Win(h, GetUnitX(h) + 100.0, GetUnitY(h))
    endif
    set h = null
endfunction

function XL_TestFailEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetOwningPlayer(h) == XL_TestP and IsUnitSelected(h, XL_TestP) and LoadInteger(XL_HT, GetHandleId(h), 31) < 4 then
        call XL_Fail(h)
    endif
    set h = null
endfunction

function XL_TestTrial takes nothing returns nothing
    call ForGroup(XL_G, function XL_TestTrialEach)
endfunction

function XL_TestWin takes nothing returns nothing
    call ForGroup(XL_G, function XL_TestWinEach)
endfunction

function XL_TestFail takes nothing returns nothing
    call ForGroup(XL_G, function XL_TestFailEach)
endfunction

function XL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set XL_HT = InitHashtable()
    set XL_G = CreateGroup()
    set XL_Tracked = CreateGroup()
    set XL_SiegeG = CreateGroup()
    set XL_Swap = CreateGroup()
    set XL_FsG = CreateGroup()
    call XL_Data()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function XL_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function XL_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function XL_OnDamage)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function XL_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function XL_OnSkill)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function XL_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function XL_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function XL_OnDeath)
    set XL_TrgVoid = CreateTrigger()
    call TriggerAddAction(XL_TrgVoid, function XL_OnVoidDeath)
    call TimerStart(CreateTimer(), 0.25, true, function XL_Tick)
    call TimerStart(CreateTimer(), 0.03, true, function XL_Fast)
    call TimerStart(CreateTimer(), 0.03, true, function XL_FormTick)
    set t = null
    set r = null
endfunction

