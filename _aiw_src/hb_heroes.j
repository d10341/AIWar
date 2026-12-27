//===========================================================================
//  The heroes of the Highborne (hb_data.py: HERO has the numbers), in the golden age of the empire, 2026-12-27:
//    Jarod       a captain of the guard without any magic: he puts foes in chains, takes the place of a man in danger, his men are
//                stronger side by side, and while he holds the line nobody in it falls
//    Vashj       the Queen's foremost handmaiden: whom her arrow strikes has fallen out of favour (nothing heals him); her reflection
//                shoots with her; the splendour she borrows makes blows falter; a hall of mirrors
//    Dath'Remar  a wave of his hand throws the guards against the wall; he draws a spring of the Well anywhere; Felo'melorn drinks from
//                every spell cast near him, and planted in the ground it burns like the sun
//    Illidan     the prodigy: other casters lend him their power, his amber eyes see magic through fog, he walks the ley lines, and he
//                pours the whole Well into one blow
//  Keys of a unit in HB_HT: 31 / 32 it stands in the ranks until / share of the wounds they take off, 33 / 34 the change of the guard shields
//  him until / share, 35 charges of Felo'melorn, 36 the flame on it, 37 seen by amber eyes until, 38 known to HB_Hr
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

// an effect that flies on for some ticks of the fast clock
function HB_Fly takes string path, real x, real y, real a, real step, integer ticks, real scale returns nothing
    if HB_FyN < 60 then
        set HB_FyE[HB_FyN] = AddSpecialEffect(path, x, y)
        call BlzSetSpecialEffectScale(HB_FyE[HB_FyN], scale)
        call BlzSetSpecialEffectYaw(HB_FyE[HB_FyN], a)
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

//---------------------------------------------------------------------------  Jarod Shadowsong
//---- Under Arrest. HB_Ar*: C the captain, U the prisoner, T until, D how long a spell he begins strikes him down, S not again before, L the
// chain, E the shackles
function HB_ArrestEnd takes integer i returns nothing
    call DestroyLightning(HB_ArL[i])
    call DestroyEffect(HB_ArE[i])
    set HB_ArN = HB_ArN - 1
    set HB_ArC[i] = HB_ArC[HB_ArN]
    set HB_ArU[i] = HB_ArU[HB_ArN]
    set HB_ArT[i] = HB_ArT[HB_ArN]
    set HB_ArD[i] = HB_ArD[HB_ArN]
    set HB_ArS[i] = HB_ArS[HB_ArN]
    set HB_ArL[i] = HB_ArL[HB_ArN]
    set HB_ArE[i] = HB_ArE[HB_ArN]
    set HB_ArC[HB_ArN] = null
    set HB_ArU[HB_ArN] = null
    set HB_ArL[HB_ArN] = null
    set HB_ArE[HB_ArN] = null
endfunction

function HB_Arrest takes unit c, unit t, integer lv returns nothing
    local integer i = 0
    // one prisoner for each captain, one captain for each prisoner
    loop
        exitwhen i >= HB_ArN
        if HB_ArC[i] == c or HB_ArU[i] == t then
            call HB_ArrestEnd(i)
        else
            set i = i + 1
        endif
    endloop
    call BZ_Hurt(c, t, @ARREST@ + SS_Bonus(c, 1.0))
    if VD_Alive(t) and HB_ArN < 40 then
        set HB_ArC[HB_ArN] = c
        set HB_ArU[HB_ArN] = t
        set HB_ArT[HB_ArN] = VD_Now + @ARREST_T@
        set HB_ArD[HB_ArN] = @DOWN@
        set HB_ArS[HB_ArN] = 0.0
        set HB_ArL[HB_ArN] = AddLightningEx("LEAS", true, GetUnitX(c), GetUnitY(c), VD_Z(GetUnitX(c), GetUnitY(c)) + 70.0, GetUnitX(t), GetUnitY(t), VD_Z(GetUnitX(t), GetUnitY(t)) + 50.0)
        set HB_ArE[HB_ArN] = AddSpecialEffectTarget("war3mapImported\\HighElf\\ArcaneChains.mdl", t, "origin")
        set HB_ArN = HB_ArN + 1
        call HB_Log(GetUnitName(t) + " is under arrest")
    endif
endfunction

// the chain is tight: the prisoner is drawn to its end, nearer when something stands there
function HB_Yank takes unit u, real x, real y, real ax, real ay returns nothing
    local real r = @LEASH@
    loop
        exitwhen r < 60.0
        if VD_Open(u, x + r * ax, y + r * ay) then
            call SetUnitX(u, x + r * ax)
            call SetUnitY(u, y + r * ay)
            return
        endif
        set r = r - 72.0
    endloop
endfunction

// 25 times a second: the chain, and the prisoner at the end of it (where Jarod goes, he goes)
function HB_Arrests takes nothing returns nothing
    local integer i = 0
    local unit c
    local unit u
    local real x
    local real y
    local real d
    loop
        exitwhen i >= HB_ArN
        set c = HB_ArC[i]
        set u = HB_ArU[i]
        set x = GetUnitX(u) - GetUnitX(c)
        set y = GetUnitY(u) - GetUnitY(c)
        set d = SquareRoot(x * x + y * y)
        if VD_Now >= HB_ArT[i] or not VD_Alive(c) or not VD_Alive(u) or d > 1600.0 or IsUnitHidden(u) or IsUnitHidden(c) then
            call HB_ArrestEnd(i)
        else
            if d > @LEASH@ then
                call HB_Yank(u, GetUnitX(c), GetUnitY(c), x / d, y / d)
            endif
            call MoveLightningEx(HB_ArL[i], true, GetUnitX(c), GetUnitY(c), VD_Z(GetUnitX(c), GetUnitY(c)) + 70.0 + GetUnitFlyHeight(c), GetUnitX(u), GetUnitY(u), VD_Z(GetUnitX(u), GetUnitY(u)) + 50.0 + GetUnitFlyHeight(u))
            set i = i + 1
        endif
    endloop
    set c = null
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
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(u), GetUnitY(u)))
                call HB_Log(GetUnitName(u) + " struck down: a spell in chains")
            endif
            set i = HB_ArN
        endif
        set i = i + 1
    endloop
    set u = null
    return false
endfunction

//---- Changing of the Guard (a moment after the spell: a unit that is moved while it casts forgets the cooldown)
function HB_Changes takes nothing returns nothing
    local integer n = HB_SwN
    local integer k
    local integer m
    local real x
    local real y
    local unit c
    local unit u
    loop
        exitwhen n <= 0
        set n = n - 1
        set c = HB_SwC[n]
        set u = HB_SwU[n]
        if VD_Alive(c) and VD_Alive(u) then
            set x = GetUnitX(u)
            set y = GetUnitY(u)
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(c), GetUnitY(c)))
            call SetUnitPosition(u, GetUnitX(c), GetUnitY(c))
            call SetUnitPosition(c, x, y)
            call SaveReal(HB_HT, GetHandleId(c), 33, VD_Now + @RELIEF_T@)
            call SaveReal(HB_HT, GetHandleId(c), 34, HB_SwR[n])
            call VD_FxOn("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", c, "overhead", 1.0, @RELIEF_T@)
            // whoever was at the other's throat is now at his
            set m = VD_Foes(GetOwningPlayer(c), x, y, 350.0)
            set k = 0
            loop
                exitwhen k >= m
                if not IsUnitType(VD_HtU[k], UNIT_TYPE_HERO) and GetUnitLevel(VD_HtU[k]) <= 10 then
                    call IssueTargetOrder(VD_HtU[k], "attack", c)
                endif
                set k = k + 1
            endloop
            call HB_Log("Jarod takes the place of " + GetUnitName(u) + ", " + I2S(m) + " enemies there")
        endif
        set HB_SwC[n] = null
        set HB_SwU[n] = null
    endloop
    set HB_SwN = 0
    set c = null
    set u = null
endfunction

//---- Close Ranks: fighters with two comrades beside them
function HB_Ranks takes unit c, integer lv returns nothing
    local player p = GetOwningPlayer(c)
    local integer n = 0
    local integer i = 0
    local integer j
    local integer k
    local unit u
    call GroupEnumUnitsInRange(HB_G3, GetUnitX(c), GetUnitY(c), @RANK_R@, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if n < 40 and BZ_Friend(u, p) and IsUnitType(u, UNIT_TYPE_MELEE_ATTACKER) then
            set HB_RkU[n] = u
            set n = n + 1
        endif
    endloop
    loop
        exitwhen i >= n
        set k = 0
        set j = 0
        loop
            exitwhen j >= n or k >= 2
            if i != j and IsUnitInRange(HB_RkU[i], HB_RkU[j], @RANK_NEAR@) then
                set k = k + 1
            endif
            set j = j + 1
        endloop
        if k >= 2 then
            call SaveReal(HB_HT, GetHandleId(HB_RkU[i]), 31, VD_Now + 0.7)
            call SaveReal(HB_HT, GetHandleId(HB_RkU[i]), 32, @RANK@)
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

//---- Hold the Line. HB_Ln*: C the captain, T until, E the circle; HB_Sv*: U who would have fallen, C the captain, E the sign on him
function HB_LineOf takes unit v returns integer
    local integer i = 0
    loop
        exitwhen i >= HB_LnN
        if VD_Alive(HB_LnC[i]) and IsUnitAlly(v, GetOwningPlayer(HB_LnC[i])) and IsUnitInRange(v, HB_LnC[i], @LINE_R@) then
            return i
        endif
        set i = i + 1
    endloop
    return -1
endfunction

// v would fall: not in the line. What is left of the wound
function HB_LineHolds takes unit v, real d returns real
    local integer i
    local integer k = 0
    if GetWidgetLife(v) - d >= 1.0 or IsUnitType(v, UNIT_TYPE_STRUCTURE) or IsUnitIllusion(v) then
        return d
    endif
    set i = HB_LineOf(v)
    if i < 0 then
        return d
    endif
    loop
        exitwhen k >= HB_SvN
        if HB_SvU[k] == v then
            return RMaxBJ(0.0, GetWidgetLife(v) - 1.0)
        endif
        set k = k + 1
    endloop
    if HB_SvN < 200 then
        set HB_SvU[HB_SvN] = v
        set HB_SvC[HB_SvN] = HB_LnC[i]
        set HB_SvE[HB_SvN] = AddSpecialEffectTarget("war3mapImported\\Highborne\\FX_FatedPathBuff.mdl", v, "origin")
        set HB_SvN = HB_SvN + 1
    endif
    return RMaxBJ(0.0, GetWidgetLife(v) - 1.0)
endfunction

// (HB_OnDamage asks HB_LineHolds as well; this one is made when the first line stands, after every other trigger of the map, so it sees
// what they have made of the wound)
function HB_OnLine takes nothing returns boolean
    local real d = GetEventDamage()
    local real x
    if HB_LnN > 0 and d > 0.0 then
        set x = HB_LineHolds(GetTriggerUnit(), d)
        if x != d then
            call BlzSetEventDamage(x)
        endif
    endif
    return false
endfunction

function HB_LineEnd takes integer i returns nothing
    local integer k = HB_SvN - 1
    local integer n = 0
    loop
        exitwhen k < 0
        if HB_SvC[k] == HB_LnC[i] then
            if VD_Alive(HB_SvU[k]) then
                set n = n + 1
                call BZ_Heal(HB_SvU[k], @LINE_H@ * GetUnitState(HB_SvU[k], UNIT_STATE_MAX_LIFE) - GetWidgetLife(HB_SvU[k]))
            endif
            call DestroyEffect(HB_SvE[k])
            set HB_SvN = HB_SvN - 1
            set HB_SvU[k] = HB_SvU[HB_SvN]
            set HB_SvC[k] = HB_SvC[HB_SvN]
            set HB_SvE[k] = HB_SvE[HB_SvN]
            set HB_SvU[HB_SvN] = null
            set HB_SvC[HB_SvN] = null
            set HB_SvE[HB_SvN] = null
        endif
        set k = k - 1
    endloop
    call DestroyEffect(HB_LnE[i])
    set HB_LnN = HB_LnN - 1
    set HB_LnC[i] = HB_LnC[HB_LnN]
    set HB_LnT[i] = HB_LnT[HB_LnN]
    set HB_LnE[i] = HB_LnE[HB_LnN]
    set HB_LnC[HB_LnN] = null
    set HB_LnE[HB_LnN] = null
    if HB_LnN == 0 then
        call DisableTrigger(HB_LnG)
    endif
    call HB_Log("the line has held: " + I2S(n) + " would have fallen")
endfunction

function HB_Line takes unit c returns nothing
    if HB_LnN < 20 then
        set HB_LnC[HB_LnN] = c
        set HB_LnT[HB_LnN] = VD_Now + @LINE_T@
        set HB_LnE[HB_LnN] = AddSpecialEffect("war3mapImported\\Highborne\\FX_ConcordanceAura.mdl", GetUnitX(c), GetUnitY(c))
        call BlzSetSpecialEffectScale(HB_LnE[HB_LnN], @LINE_R@ / 110.0)
        set HB_LnN = HB_LnN + 1
        if HB_LnG == null then
            set HB_LnG = CreateTrigger()
            call TriggerRegisterAnyUnitEventBJ(HB_LnG, EVENT_PLAYER_UNIT_DAMAGED)
            call TriggerAddCondition(HB_LnG, Condition(function HB_OnLine))
        endif
        call EnableTrigger(HB_LnG)
        call HB_BigFx("war3mapImported\\Highborne\\FX_SoulDischargeBlue.mdl", GetUnitX(c), GetUnitY(c), 1.0, 2.0)
    endif
endfunction

function HB_Lines takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= HB_LnN
        if VD_Now >= HB_LnT[i] or not VD_Alive(HB_LnC[i]) then
            call HB_LineEnd(i)
        else
            call BlzSetSpecialEffectPosition(HB_LnE[i], GetUnitX(HB_LnC[i]), GetUnitY(HB_LnC[i]), VD_Z(GetUnitX(HB_LnC[i]), GetUnitY(HB_LnC[i])) + 5.0)
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  Lady Vashj
//---- Out of Favour. HB_Of*: U who has fallen out of it, T until, L his life when last seen, E the sign over him
function HB_Disfavour takes unit u, real dur returns nothing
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
        set HB_OfE[HB_OfN] = AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\FaerieFire\\FaerieFireTarget.mdl", u, "head")
        set HB_OfN = HB_OfN + 1
    endif
endfunction

function HB_Favours takes nothing returns nothing
    local integer i = 0
    local real h
    loop
        exitwhen i >= HB_OfN
        if VD_Now >= HB_OfT[i] or not VD_Alive(HB_OfU[i]) then
            call DestroyEffect(HB_OfE[i])
            set HB_OfN = HB_OfN - 1
            set HB_OfU[i] = HB_OfU[HB_OfN]
            set HB_OfT[i] = HB_OfT[HB_OfN]
            set HB_OfL[i] = HB_OfL[HB_OfN]
            set HB_OfE[i] = HB_OfE[HB_OfN]
            set HB_OfU[HB_OfN] = null
            set HB_OfE[HB_OfN] = null
        else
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
// Mirror), else the number of its hall
function HB_Reflect takes unit c, real x, real y, real dur, integer hall returns nothing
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
    call HB_TimedFx("war3mapImported\\Highborne\\FX_BlinkBlueTarget.mdl", x, y, 2.0)
    set HB_MiN = HB_MiN + 1
endfunction

function HB_MirrorBreak takes integer i returns nothing
    // (the model would play its death: the image is made too small to be seen first)
    call HB_TimedFx("war3mapImported\\Highborne\\FX_WarpInnonloop.mdl", HB_MiX[i], HB_MiY[i], 1.5)
    call BlzSetSpecialEffectAlpha(HB_MiE[i], 0)
    call BlzSetSpecialEffectScale(HB_MiE[i], 0.01)
    call DestroyEffect(HB_MiE[i])
    set HB_MiN = HB_MiN - 1
    set HB_MiC[i] = HB_MiC[HB_MiN]
    set HB_MiE[i] = HB_MiE[HB_MiN]
    set HB_MiX[i] = HB_MiX[HB_MiN]
    set HB_MiY[i] = HB_MiY[HB_MiN]
    set HB_MiT[i] = HB_MiT[HB_MiN]
    set HB_MiA[i] = HB_MiA[HB_MiN]
    set HB_MiH[i] = HB_MiH[HB_MiN]
    set HB_MiC[HB_MiN] = null
    set HB_MiE[HB_MiN] = null
endfunction

function HB_MirrorShot takes integer i, unit t, real d returns nothing
    call BlzSetSpecialEffectYaw(HB_MiE[i], Atan2(GetUnitY(t) - HB_MiY[i], GetUnitX(t) - HB_MiX[i]))
    call BlzPlaySpecialEffect(HB_MiE[i], ANIM_TYPE_ATTACK)
    set HB_MiA[i] = VD_Now + 0.7
    call VD_Missile("war3mapImported\\Highborne\\FX_ArrowMissile.mdl", HB_MiC[i], t, HB_MiX[i], HB_MiY[i], 1100.0, d, 1.0)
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

//---- Hall of Mirrors. HB_Hl*: C she, X Y its middle, T until, V the next volley, H its number
function HB_Hallway takes unit c returns nothing
    local integer i = 0
    local real a = GetRandomReal(0.0, 1.2)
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
    set HB_HlN = HB_HlN + 1
    loop
        exitwhen i >= R2I(@HALL_N@)
        call HB_Reflect(c, GetUnitX(c) + @HALL_R@ * Cos(a), GetUnitY(c) + @HALL_R@ * Sin(a), @HALL_T@, HB_HlK)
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
            set HB_HlN = HB_HlN - 1
            set HB_HlC[i] = HB_HlC[HB_HlN]
            set HB_HlX[i] = HB_HlX[HB_HlN]
            set HB_HlY[i] = HB_HlY[HB_HlN]
            set HB_HlT[i] = HB_HlT[HB_HlN]
            set HB_HlV[i] = HB_HlV[HB_HlN]
            set HB_HlH[i] = HB_HlH[HB_HlN]
            set HB_HlC[HB_HlN] = null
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
                // against the wall
                set stop = true
                call VD_Hold(u, HB_PuS[i])
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(u), GetUnitY(u)))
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
    loop
        exitwhen i > 4
        call HB_Fly("war3mapImported\\Highborne\\FX_ValiantChargeRoyal.mdl", x, y, a + 0.3 * I2R(i - 2), 45.0, 14, 0.8)
        set i = i + 1
    endloop
    set n = VD_Foes(GetOwningPlayer(c), x, y, 600.0)
    set i = 0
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

//---- Wellspring. HB_Sp*: C he, U the spring, M / W mana for friends / water for the Well a second, E its glow
function HB_SpringEnd takes integer i returns nothing
    call DestroyEffect(HB_SpE[i])
    set HB_SpN = HB_SpN - 1
    set HB_SpC[i] = HB_SpC[HB_SpN]
    set HB_SpU[i] = HB_SpU[HB_SpN]
    set HB_SpM[i] = HB_SpM[HB_SpN]
    set HB_SpW[i] = HB_SpW[HB_SpN]
    set HB_SpE[i] = HB_SpE[HB_SpN]
    set HB_SpC[HB_SpN] = null
    set HB_SpU[HB_SpN] = null
    set HB_SpE[HB_SpN] = null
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
        set HB_SpC[HB_SpN] = c
        set HB_SpU[HB_SpN] = u
        set HB_SpM[HB_SpN] = @SPRING_M@
        set HB_SpW[HB_SpN] = @SPRING_W@
        set HB_SpE[HB_SpN] = AddSpecialEffect("war3mapImported\\Highborne\\FX_ManaAura.mdl", x, y)
        call BlzSetSpecialEffectScale(HB_SpE[HB_SpN], 2.2)
        set HB_SpN = HB_SpN + 1
        call HB_BigFx("war3mapImported\\Highborne\\FX_SupernovaPulse.mdl", x, y, 0.35, 2.0)
    endif
    set u = null
endfunction

// twice a second
function HB_Springs takes nothing returns nothing
    local integer i = 0
    local integer k
    local player p
    local unit u
    loop
        exitwhen i >= HB_SpN
        if not VD_Alive(HB_SpU[i]) then
            call HB_SpringEnd(i)
        else
            set p = GetOwningPlayer(HB_SpU[i])
            call GroupEnumUnitsInRange(HB_G3, GetUnitX(HB_SpU[i]), GetUnitY(HB_SpU[i]), @SPRING_R@, null)
            loop
                set u = FirstOfGroup(HB_G3)
                exitwhen u == null
                call GroupRemoveUnit(HB_G3, u)
                if BZ_Friend(u, p) and HB_HasMana(u) then
                    call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + 0.5 * HB_SpM[i])
                endif
            endloop
            set k = GetPlayerId(p)
            if HB_HaN[k] > 0 then
                call HB_Give(k, 0.5 * HB_SpW[i])
            endif
            set i = i + 1
        endif
    endloop
    set p = null
endfunction

//---- Like the Sun. HB_Su*: C he, X Y the blade in the ground, T until, F the flares it still has, A until when it plays the flare, E the sun
function HB_Sunrise takes unit c, real x, real y returns nothing
    if HB_SuN < 20 then
        set HB_SuC[HB_SuN] = c
        set HB_SuX[HB_SuN] = x
        set HB_SuY[HB_SuN] = y
        set HB_SuT[HB_SuN] = VD_Now + @SUN_T@
        set HB_SuF[HB_SuN] = R2I(@FLARE_N@)
        set HB_SuA[HB_SuN] = 0.0
        set HB_SuE[HB_SuN] = AddSpecialEffect("war3mapImported\\HighElf\\CaptiveSun.mdl", x, y)
        call BlzSetSpecialEffectScale(HB_SuE[HB_SuN], 1.3)
        call BlzSetSpecialEffectZ(HB_SuE[HB_SuN], VD_Z(x, y) + 170.0)
        set HB_SuN = HB_SuN + 1
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Flare\\FlareCaster.mdl", x, y))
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
            set HB_SuA[i] = HB_SuA[HB_SuN]
            set HB_SuE[i] = HB_SuE[HB_SuN]
            set HB_SuC[HB_SuN] = null
            set HB_SuE[HB_SuN] = null
        else
            if HB_SuA[i] > 0.0 and VD_Now >= HB_SuA[i] then
                set HB_SuA[i] = 0.0
                call BlzPlaySpecialEffect(HB_SuE[i], ANIM_TYPE_STAND)
            endif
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
            set HB_SuA[i] = VD_Now + 0.7
            call BlzPlaySpecialEffect(HB_SuE[i], ANIM_TYPE_ATTACK)
            call VD_Blast(HB_SuC[i], HB_SuX[i], HB_SuY[i], @SUN_R@, @FLARE@, 0.1, 0, "Abilities\\Spells\\Human\\Flare\\FlareCaster.mdl")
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
                endif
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
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Flare\\FlareCaster.mdl", GetUnitX(v), GetUnitY(v)))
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
// Amber Eyes: his spells strike harder where there is magic
function HB_Amber takes unit c, unit t, real d returns real
    local integer lv = GetUnitAbilityLevel(c, 'ABi2')
    if lv > 0 and HB_HasMana(t) then
        return d * (1.0 + @EYES@)
    endif
    return d
endfunction

//---- Borrowed Power
function HB_Borrow takes unit c, unit t, integer lv returns nothing
    local integer k = 0
    local unit u
    call GroupEnumUnitsInRange(HB_G3, GetUnitX(c), GetUnitY(c), 800.0, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if k < R2I(@LEND_N@) and u != c and BZ_Friend(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_HERO) and HB_HasMana(u) and GetUnitState(u, UNIT_STATE_MANA) >= @LEND_M@ then
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) - @LEND_M@)
            call HB_Beam("DRAM", u, c, 0.6)
            set k = k + 1
        endif
    endloop
    call HB_Beam("CLPB", c, t, 0.5)
    call HB_TimedFx("war3mapImported\\Highborne\\FX_NullBomb.mdl", GetUnitX(t), GetUnitY(t), 2.0)
    call BZ_Hurt(c, t, HB_Amber(c, t, @BORROW@ + I2R(k) * @LEND@ + SS_Bonus(c, 1.0)))
    if k > 0 then
        call HB_Tag(c, "x" + I2S(k), 0.026)
    endif
endfunction

//---- Amber Eyes: enemies with mana far around him are seen through the fog. HB_Fg*: M the sight, T until
function HB_Eyes takes unit c, integer lv returns nothing
    local player p = GetOwningPlayer(c)
    local integer n = 0
    local unit u
    call GroupEnumUnitsInRange(HB_G3, GetUnitX(c), GetUnitY(c), @EYES_R@, null)
    loop
        set u = FirstOfGroup(HB_G3)
        exitwhen u == null
        call GroupRemoveUnit(HB_G3, u)
        if n < 12 and HB_FgN < 200 and BZ_Foe(u, p) and HB_HasMana(u) and GetUnitState(u, UNIT_STATE_MANA) > 0.0 and (not IsUnitVisible(u, p) or LoadReal(HB_HT, GetHandleId(u), 37) > VD_Now) then
            call SaveReal(HB_HT, GetHandleId(u), 37, VD_Now + 1.8)
            set HB_FgM[HB_FgN] = CreateFogModifierRadius(p, FOG_OF_WAR_VISIBLE, GetUnitX(u), GetUnitY(u), 300.0, true, false)
            call FogModifierStart(HB_FgM[HB_FgN])
            set HB_FgT[HB_FgN] = VD_Now + 1.8
            set HB_FgN = HB_FgN + 1
            set n = n + 1
        endif
    endloop
    set p = null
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

//---- Ley Walk: the blink is the game's; whoever stands on the way gives him mana
function HB_LeyWalk takes unit c, real tx, real ty, integer lv returns nothing
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real len = SquareRoot((tx - x) * (tx - x) + (ty - y) * (ty - y))
    local real ax
    local real ay
    local real along
    local real off
    local real m
    local real got = 0.0
    local integer n
    local integer i = 0
    local unit u
    if len < 1.0 then
        return
    endif
    set ax = (tx - x) / len
    set ay = (ty - y) / len
    // (a point beyond his reach: he goes as far as he can)
    set len = RMinBJ(len, @LEY_R@)
    set tx = x + len * ax
    set ty = y + len * ay
    set n = VD_Foes(GetOwningPlayer(c), x + 0.5 * len * ax, y + 0.5 * len * ay, 0.5 * len + 160.0)
    loop
        exitwhen i >= n
        set u = VD_HtU[i]
        set along = (GetUnitX(u) - x) * ax + (GetUnitY(u) - y) * ay
        set off = (GetUnitY(u) - y) * ax - (GetUnitX(u) - x) * ay
        if along > -60.0 and along < len + 60.0 and off < 140.0 and off > -140.0 and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
            if HB_HasMana(u) then
                set m = RMinBJ(@LEY_M@, GetUnitState(u, UNIT_STATE_MANA))
                call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) - m)
                set got = got + m
                call HB_Beam("DRAM", u, c, 0.5)
            endif
            call BZ_Hurt(c, u, HB_Amber(c, u, @LEY@ + SS_Bonus(c, 0.5)))
        endif
        set i = i + 1
    endloop
    if got > 0.0 then
        call HB_Later(c, 'ABi3', got, false)
        call HB_Tag(c, "+" + I2S(R2I(got)), 0.024)
    endif
    if HB_LiN < 60 then
        set HB_LiL[HB_LiN] = AddLightningEx("CLPB", true, x, y, VD_Z(x, y) + 60.0, tx, ty, VD_Z(tx, ty) + 60.0)
        set HB_LiT[HB_LiN] = HB_Now + 0.5
        set HB_LiN = HB_LiN + 1
    endif
    set u = null
endfunction

//---- The Whole Well. HB_Wh*: C he, X Y, T when it strikes, D how hard
function HB_WholeWell takes unit c, real x, real y returns nothing
    local integer i = GetPlayerId(GetOwningPlayer(c))
    local integer k = 0
    local real w = 0.0
    if HB_WhN >= 20 then
        return
    endif
    if HB_HaN[i] > 0 then
        set w = HB_W[i]
        set HB_W[i] = 0.0
        loop
            exitwhen k >= HB_HaN[i]
            call HB_BigFx("war3mapImported\\Highborne\\FX_SoulDischargeBlue.mdl", GetUnitX(HB_Ha[i * 8 + k]), GetUnitY(HB_Ha[i * 8 + k]), 2.0, 2.0)
            set k = k + 1
        endloop
        call HB_Show(i)
    endif
    set HB_WhC[HB_WhN] = c
    set HB_WhX[HB_WhN] = x
    set HB_WhY[HB_WhN] = y
    set HB_WhT[HB_WhN] = VD_Now + 1.0
    set HB_WhD[HB_WhN] = RMinBJ(@WHOLE@ + @WHOLE_W@ * w, @WHOLE_MAX@) + SS_Bonus(c, 2.0)
    call HB_BigFx("war3mapImported\\Highborne\\FX_ConcordanceAura.mdl", x, y, @WHOLE_R@ / 110.0, 1.2)
    call HB_BigFx("war3mapImported\\Highborne\\FX_Cometstorm.mdl", x, y, 1.2, 3.3)
    call HB_Log("the whole Well in one blow: " + R2S(w) + " water, " + R2S(HB_WhD[HB_WhN]) + " damage")
    set HB_WhN = HB_WhN + 1
endfunction

function HB_Wholes takes nothing returns nothing
    local integer i = 0
    local integer n
    local integer k
    loop
        exitwhen i >= HB_WhN
        if VD_Now >= HB_WhT[i] then
            call HB_BigFx("war3mapImported\\Highborne\\FX_SupernovaPulse.mdl", HB_WhX[i], HB_WhY[i], 1.0, 2.0)
            set n = VD_Foes(GetOwningPlayer(HB_WhC[i]), HB_WhX[i], HB_WhY[i], @WHOLE_R@)
            set k = 0
            loop
                exitwhen k >= n
                call BZ_Hurt(HB_WhC[i], VD_HtU[k], HB_Amber(HB_WhC[i], VD_HtU[k], HB_WhD[i]))
                set k = k + 1
            endloop
            set HB_WhN = HB_WhN - 1
            set HB_WhC[i] = HB_WhC[HB_WhN]
            set HB_WhX[i] = HB_WhX[HB_WhN]
            set HB_WhY[i] = HB_WhY[HB_WhN]
            set HB_WhT[i] = HB_WhT[HB_WhN]
            set HB_WhD[i] = HB_WhD[HB_WhN]
            set HB_WhC[HB_WhN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------------------  their clocks
// 25 times a second, only while somebody is in chains, thrown, or something flies
function HB_HeroFast takes nothing returns nothing
    if HB_ArN > 0 then
        call HB_Arrests()
    endif
    if HB_PuN > 0 then
        call HB_Pushes()
    endif
    if HB_FyN > 0 then
        call HB_Flies()
    endif
    if HB_ArN + HB_PuN + HB_FyN == 0 then
        call PauseTimer(HB_Hq)
        set HB_HqOn = false
    endif
endfunction

function HB_HeroGo takes nothing returns nothing
    if not HB_HqOn and HB_ArN + HB_PuN + HB_FyN > 0 then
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
    if HB_SwN > 0 then
        call HB_Changes()
    endif
    if HB_LnN > 0 then
        call HB_Lines()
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
    if HB_WhN > 0 then
        call HB_Wholes()
    endif
    if HB_FgN > 0 then
        call HB_Sights()
    endif
    if HB_SpN > 0 and ModuloInteger(HB_HrK, 5) == 1 then
        call HB_Springs()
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
                if VD_Alive(u) and not IsUnitHidden(u) then
                    if GetUnitAbilityLevel(u, 'ABj3') > 0 then
                        call HB_Ranks(u, GetUnitAbilityLevel(u, 'ABj3'))
                    endif
                    if GetUnitAbilityLevel(u, 'ABi2') > 0 and ModuloInteger(HB_HrK, 15) == 2 then
                        call HB_Eyes(u, GetUnitAbilityLevel(u, 'ABi2'))
                    endif
                endif
                set i = i + 1
            endif
        endloop
        set u = null
    endif
    call HB_HeroGo()
endfunction

//---------------------------------------------------------------------------  what they change in a wound
// a blow of Vashj or Dath'Remar
function HB_HeroBlow takes unit s, unit v, integer t, real d returns real
    local integer lv
    if t == 'HH03' then
        return d + HB_Ember(s, v)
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
            call HB_Awe(s, 0.5 * @AWE_T@)
        else
            call HB_Awe(s, @AWE_T@)
        endif
    endif
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Defend\\DefendCaster.mdl", v, "origin"))
    return 0.0
endfunction

// what the change of the guard and the ranks take off a wound of v
function HB_Shielded takes unit v, real d returns real
    local integer k = GetHandleId(v)
    if LoadReal(HB_HT, k, 33) > VD_Now then
        set d = d * (1.0 - LoadReal(HB_HT, k, 34))
    endif
    if LoadReal(HB_HT, k, 31) > VD_Now then
        set d = d * (1.0 - LoadReal(HB_HT, k, 32))
        if VD_Now > HB_RkT then
            set HB_RkT = VD_Now + 0.25
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Defend\\DefendCaster.mdl", v, "origin"))
        endif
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
    if id != 'ABj1' and id != 'ABj2' and id != 'ABj4' and id != 'ABv1' and id != 'ABv2' and id != 'ABv4' and id != 'ABd1' and id != 'ABd2' and id != 'ABd4' and id != 'ABi1' and id != 'ABi3' and id != 'ABi4' then
        return false
    endif
    set c = GetTriggerUnit()
    set t = GetSpellTargetUnit()
    set lv = GetUnitAbilityLevel(c, id)
    set x = GetSpellTargetX()
    set y = GetSpellTargetY()
    if (id == 'ABj1' or id == 'ABv1' or id == 'ABi1') and IsUnitType(t, UNIT_TYPE_MAGIC_IMMUNE) then
        set x = @ARREST_M@
        if id == 'ABv1' then
            set x = @FAVOUR_M@
        elseif id == 'ABi1' then
            set x = @BORROW_M@
        endif
        call HB_Refuse(c, id, x, "It is immune to spells.")
    elseif id == 'ABj1' then
        call HB_Arrest(c, t, lv)
    elseif id == 'ABj2' then
        if t == c or t == null then
            call HB_Refuse(c, id, @RELIEF_M@, "Jarod cannot relieve himself.")
        elseif HB_SwN < 20 then
            set HB_SwC[HB_SwN] = c
            set HB_SwU[HB_SwN] = t
            set HB_SwR[HB_SwN] = @RELIEF@
            set HB_SwN = HB_SwN + 1
        endif
    elseif id == 'ABj4' then
        call HB_Line(c)
    elseif id == 'ABv1' then
        call HB_Disfavour(t, @FAVOUR_T@)
        call VD_Missile("war3mapImported\\Highborne\\FX_DimensionalDistortMissile.mdl", c, t, GetUnitX(c), GetUnitY(c), 1300.0, @FAVOUR@ + SS_Bonus(c, 1.0), 1.2)
        call VD_HeroGo()
    elseif id == 'ABv2' then
        call HB_Reflect(c, x, y, @MIRROR_T@, 0)
    elseif id == 'ABv4' then
        call HB_Hallway(c)
    elseif id == 'ABd1' then
        call HB_Wave(c, x, y, lv)
    elseif id == 'ABd2' then
        call HB_Spring(c, x, y, lv)
    elseif id == 'ABd4' then
        call HB_Sunrise(c, x, y)
    elseif id == 'ABi1' then
        call HB_Borrow(c, t, lv)
    elseif id == 'ABi3' then
        call HB_LeyWalk(c, x, y, lv)
    else
        call HB_WholeWell(c, x, y)
    endif
    call HB_HeroGo()
    set c = null
    set t = null
    return true
endfunction
