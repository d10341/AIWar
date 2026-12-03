//===========================================================================
//  Kyrestia the Firstborne and Xavius the Nightmare Lord (object data: kx_data.py, which also fills in the numbers)
//
//  Kyrestia  attacks and spells splash; innate Guardian (+armour while allied soldiers are near). At hero level 10
//            Xavius comes to test her with twice his level-10 power; beating him makes her ascend: x1.3 main
//            attribute, Divine Guardian (+armour, +damage, soldiers Bathed in Light: their attacks burn).
//  Xavius    Q Dark Possession, W Shadow Requiem, E Nightmare Feast (critical strikes, +damage per terrified enemy),
//            R Dark Matter; innate Lord of the Night (faster at night, terrifies enemies around him). At hero level 10
//            Kyrestia comes to test him; beating her makes him fall: x1.3 main attribute, 1.2 x size, purple fire,
//            Eternal Night (even faster, stronger terror, allied soldiers Corrupted: double damage, armour 0).
//
//  KX_HT, key = unit handle:
//    hero  0 state (0 none / 1 trial running / 2 ascended or fallen / 3 waiting to rise again), 1 trial boss,
//          2 is a trial boss, 3 boss -> its hero, 4 main attribute bonus, 5..7 fire effects, 8 base scale, 9 dead ticks,
//          10 move speed last set by Lord of the Night
//    unit  20 terror level wanted this tick, 21 armour cut (Corrupted), 22 light effect, 23 corruption effect,
//          24 Shadow Requiem fear left, 25 fear effect, 26 burn ticks, 27 burn per second, 28 burn source,
//          29 first KX_Tick at which it may take Kyrestia's spell splash again
//  KX_OH, key = orb id: 0 kind (1 Dark Possession, 2 Dark Matter), 1 caster, 2 x, 3 y, 4 time left, 5 level,
//    6 radius, 7 orb effect, 10.. ring lightnings / swirl effects, 20 captured group, 21 particle delay,
//    22 swirl angle, 30.. tether lightnings, 46 tether count
//===========================================================================
@DATA@
function KX_Fix takes unit u, integer ab, integer lv returns nothing
    if lv <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
    else
        if GetUnitAbilityLevel(u, ab) == 0 then
            call UnitAddAbility(u, ab)
            call UnitMakeAbilityPermanent(u, true, ab)
        endif
        if GetUnitAbilityLevel(u, ab) != lv then
            call SetUnitAbilityLevel(u, ab, lv)
        endif
    endif
endfunction

// a bonus carried by hidden item abilities, one per decimal digit (a3 = 0: two digits); level k gives (k - 1) x step
function KX_Digits takes unit u, integer a1, integer a2, integer a3, integer v returns nothing
    if v <= 0 then
        call KX_Fix(u, a1, 0)
        call KX_Fix(u, a2, 0)
        if a3 != 0 then
            call KX_Fix(u, a3, 0)
        endif
        return
    endif
    if a3 == 0 then
        set v = IMinBJ(v, 99)
    else
        set v = IMinBJ(v, 999)
    endif
    call KX_Fix(u, a1, ModuloInteger(v, 10) + 1)
    call KX_Fix(u, a2, ModuloInteger(v / 10, 10) + 1)
    if a3 != 0 then
        call KX_Fix(u, a3, v / 100 + 1)
    endif
endfunction

function KX_Night takes nothing returns boolean
    local real t = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    return t < 6.0 or t >= 18.0
endfunction

// an enemy a spell can hit: alive, not a building, not a dummy
function KX_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// a soldier: alive, not a hero, not a building, not a dummy
function KX_Troop takes unit u returns boolean
    return GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function KX_Z takes real x, real y returns real
    call MoveLocation(KX_Loc, x, y)
    return GetLocationZ(KX_Loc)
endfunction

// copy a group into KX_A and empty it (units removed from the game come back as null)
function KX_Take takes group g returns integer
    local integer n = BlzGroupGetSize(g)
    local integer i = 0
    loop
        exitwhen i >= n
        set KX_A[i] = BlzGroupUnitAt(g, i)
        set i = i + 1
    endloop
    call GroupClear(g)
    return n
endfunction

function KX_CritText takes unit v, real d returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, I2S(R2I(d)) + "!", 0.025)
    call SetTextTagPos(t, GetUnitX(v), GetUnitY(v), 60.0)
    call SetTextTagColor(t, 190, 70, 255, 255)
    call SetTextTagVelocity(t, 0.0, 0.045)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 2.0)
    call SetTextTagFadepoint(t, 1.3)
    set t = null
endfunction

//---------------------------------------------------------------- Bathed in Light: burning
function KX_BurnAdd takes unit s, unit v, real dps returns nothing
    local integer k = GetHandleId(v)
    if dps > LoadReal(KX_HT, k, 27) or LoadInteger(KX_HT, k, 26) <= 0 then
        call SaveReal(KX_HT, k, 27, dps)
    endif
    call SaveInteger(KX_HT, k, 26, @BURN_TICKS@)
    call SaveUnitHandle(KX_HT, k, 28, s)
    if not IsUnitInGroup(v, KX_Burn) then
        call GroupAddUnit(KX_Burn, v)
    endif
endfunction

//---------------------------------------------------------------- Kyrestia: splash
function KX_Splash takes unit s, unit v, real amount, boolean spell returns nothing
    local player p = GetOwningPlayer(s)
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(KX_Spl, GetUnitX(v), GetUnitY(v), @SPLASH_R@, null)
    set KX_Busy = true
    loop
        set u = FirstOfGroup(KX_Spl)
        exitwhen u == null
        call GroupRemoveUnit(KX_Spl, u)
        if u != v and n < @SPLASH_MAX@ and KX_Foe(u, p) then
            if not spell then
                call UnitDamageTarget(s, u, amount, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                set n = n + 1
            elseif not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and LoadInteger(KX_HT, GetHandleId(u), 29) <= KX_Tick then
                // spell splash reaches a unit once per 0.48 seconds, so area spells widen instead of multiplying
                call SaveInteger(KX_HT, GetHandleId(u), 29, KX_Tick + 12)
                call UnitDamageTarget(s, u, amount, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                set n = n + 1
            endif
        endif
    endloop
    set KX_Busy = false
    set u = null
endfunction

//---------------------------------------------------------------- Xavius: critical strikes
function KX_CritChance takes unit s, integer lv returns real
    local real c = KX_CCh[lv]
    if KX_Night() then
        if LoadInteger(KX_HT, GetHandleId(s), 0) == 2 then
            set c = c * @NIGHT_CRIT2@
        else
            set c = c * @NIGHT_CRIT1@
        endif
    endif
    return c
endfunction

function KX_OnDamage takes nothing returns nothing
    local unit s
    local unit v
    local unit k
    local real d
    local integer sid
    local integer lv
    local boolean atk
    local real ch
    if KX_Busy then
        return
    endif
    set d = GetEventDamage()
    if d <= 0.0 then
        return
    endif
    set s = GetEventDamageSource()
    set v = GetTriggerUnit()
    set sid = GetUnitTypeId(s)
    set atk = BlzGetEventAttackType() != ATTACK_TYPE_NORMAL
    if sid == '@XV@' then
        set lv = GetUnitAbilityLevel(s, 'A0H3')
        if lv > 0 then
            // spells crit at the base chance; the night (Lord of the Night / Eternal Night) raises it for attacks only
            set ch = KX_CCh[lv]
            if atk then
                set ch = KX_CritChance(s, lv)
            endif
            if GetRandomReal(0.0, 1.0) < ch then
                set d = d * KX_CMul[lv]
                call BlzSetEventDamage(d)
                if atk or d >= 40.0 then
                    call KX_CritText(v, d)
                endif
            endif
        endif
    elseif sid == '@KY@' or sid == 'h0K2' then
        // her attacks and spells splash; the claps of Blessed Hammer come from dummies
        set k = s
        if sid == 'h0K2' then
            set k = KX_KyOf[GetPlayerId(GetOwningPlayer(s))]
            if k == null or GetUnitTypeId(k) == 0 then
                set k = s
            endif
        endif
        if not IsUnitType(v, UNIT_TYPE_STRUCTURE) and IsUnitEnemy(v, GetOwningPlayer(k)) then
            call KX_Splash(k, v, d * @SPLASH@, sid == 'h0K2' or not atk)
        endif
    elseif IsUnitInGroup(s, KX_CorOld) then
        call BlzSetEventDamage(d * 2.0)
        set d = d * 2.0
    endif
    if atk and IsUnitInGroup(s, KX_LitOld) then
        call KX_BurnAdd(s, v, d * @BURN_PART@)
    endif
    set s = null
    set v = null
    set k = null
endfunction

//---------------------------------------------------------------- Shadow Requiem: fear (the unit runs about)
function KX_PanicMove takes unit u returns nothing
    call IssuePointOrder(u, "move", GetUnitX(u) + GetRandomReal(-200.0, 200.0), GetUnitY(u) + GetRandomReal(-200.0, 200.0))
endfunction

function KX_PanicAdd takes unit u, real t returns nothing
    local integer k = GetHandleId(u)
    local real left = LoadReal(KX_HT, k, 24) + t
    if left > @FEAR_CAP@ then
        set left = @FEAR_CAP@
    endif
    call SaveReal(KX_HT, k, 24, left)
    if not IsUnitInGroup(u, KX_Panic) then
        call GroupAddUnit(KX_Panic, u)
        call SaveEffectHandle(KX_HT, k, 25, AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\shadowstrike\\shadowstrike.mdl", u, "overhead"))
        call KX_PanicMove(u)
    endif
endfunction

function KX_PanicStep takes real dt returns nothing
    local integer n = KX_Take(KX_Panic)
    local integer i = 0
    local integer k
    local real left
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            set k = GetHandleId(u)
            set left = LoadReal(KX_HT, k, 24) - dt
            if left > 0.0 and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                call SaveReal(KX_HT, k, 24, left)
                call GroupAddUnit(KX_Panic, u)
                call KX_PanicMove(u)
            else
                call RemoveSavedReal(KX_HT, k, 24)
                call DestroyEffect(LoadEffectHandle(KX_HT, k, 25))
                call RemoveSavedHandle(KX_HT, k, 25)
                if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                    call IssueImmediateOrder(u, "stop")
                endif
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- W Shadow Requiem: waves that spin outwards
function KX_SRMove takes integer dst, integer src returns nothing
    local group g = KX_SRg[dst]
    set KX_SRe[dst] = KX_SRe[src]
    set KX_SRc[dst] = KX_SRc[src]
    set KX_SRx[dst] = KX_SRx[src]
    set KX_SRy[dst] = KX_SRy[src]
    set KX_SRa[dst] = KX_SRa[src]
    set KX_SRr[dst] = KX_SRr[src]
    set KX_SRw[dst] = KX_SRw[src]
    set KX_SRd[dst] = KX_SRd[src]
    set KX_SRg[dst] = KX_SRg[src]
    set KX_SRg[src] = g
    set KX_SRe[src] = null
    set KX_SRc[src] = null
    set g = null
endfunction

function KX_SRCast takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, 'A0H2')
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer i = 0
    local integer w
    loop
        exitwhen i >= @SR_WAVES@
        set w = KX_SRn
        set KX_SRn = KX_SRn + 1
        set KX_SRc[w] = c
        set KX_SRx[w] = x
        set KX_SRy[w] = y
        set KX_SRa[w] = 360.0 * (i + 1) / @SR_WAVES@
        set KX_SRr[w] = 0.0
        set KX_SRw[w] = @SR_W0@
        set KX_SRd[w] = KX_SRDmg[lv] + SS_Bonus(c, 0.05)
        set KX_SRe[w] = AddSpecialEffect("@SR_SFX@", x, y)
        if KX_SRg[w] == null then
            set KX_SRg[w] = CreateGroup()
        endif
        call GroupClear(KX_SRg[w])
        set i = i + 1
    endloop
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", x, y))
endfunction

function KX_SRStep takes nothing returns nothing
    local integer i = 0
    local real a
    local real px
    local real py
    local player p
    local unit u
    loop
        exitwhen i >= KX_SRn
        set KX_SRr[i] = KX_SRr[i] + @SR_STEP@
        set KX_SRw[i] = KX_SRw[i] + @SR_GROW@
        set KX_SRa[i] = KX_SRa[i] + @SR_TURN@
        set a = KX_SRa[i] * bj_DEGTORAD
        set px = KX_SRx[i] + KX_SRr[i] * Cos(a)
        set py = KX_SRy[i] + KX_SRr[i] * Sin(a)
        call BlzSetSpecialEffectPosition(KX_SRe[i], px, py, KX_Z(px, py) + 40.0)
        call BlzSetSpecialEffectYaw(KX_SRe[i], a)
        call BlzSetSpecialEffectScale(KX_SRe[i], KX_SRw[i] / @SR_W0@)
        if GetUnitTypeId(KX_SRc[i]) != 0 then
            set p = GetOwningPlayer(KX_SRc[i])
            call GroupEnumUnitsInRange(KX_Enum2, px, py, KX_SRw[i], null)
            loop
                set u = FirstOfGroup(KX_Enum2)
                exitwhen u == null
                call GroupRemoveUnit(KX_Enum2, u)
                if not IsUnitInGroup(u, KX_SRg[i]) and KX_Foe(u, p) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                    call GroupAddUnit(KX_SRg[i], u)
                    call UnitDamageTarget(KX_SRc[i], u, KX_SRd[i], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                    if GetWidgetLife(u) > 0.405 then
                        call KX_PanicAdd(u, @SR_FEAR@)
                    endif
                endif
            endloop
        endif
        if KX_SRr[i] >= @SR_RANGE@ then
            call DestroyEffect(KX_SRe[i])
            call GroupClear(KX_SRg[i])
            set KX_SRn = KX_SRn - 1
            if i < KX_SRn then
                call KX_SRMove(i, KX_SRn)
            else
                set KX_SRe[i] = null
                set KX_SRc[i] = null
            endif
        else
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- orbs
function KX_NewOrb takes integer kind, unit c, real x, real y returns integer
    local integer id
    set KX_NextId = KX_NextId + 1
    set id = KX_NextId
    set KX_Oid[KX_On] = id
    set KX_On = KX_On + 1
    call SaveInteger(KX_OH, id, 0, kind)
    call SaveUnitHandle(KX_OH, id, 1, c)
    call SaveReal(KX_OH, id, 2, x)
    call SaveReal(KX_OH, id, 3, y)
    return id
endfunction

//---------------------------------------------------------------- Q Dark Possession: a growing orb that possesses everyone in it
function KX_DPCast takes unit c, real x, real y returns nothing
    local integer lv = GetUnitAbilityLevel(c, 'A0H1')
    local integer id = KX_NewOrb(1, c, x, y)
    local real z = KX_Z(x, y) + @DP_H@
    local effect e = AddSpecialEffect("@DP_ORB@", x, y)
    local lightning l
    local real a
    local real x2
    local real y2
    local integer i = 0
    call BlzSetSpecialEffectZ(e, z)
    call BlzSetSpecialEffectScale(e, @DP_SCALE@)
    call SaveEffectHandle(KX_OH, id, 7, e)
    call SaveReal(KX_OH, id, 4, KX_DPDur[lv])
    call SaveInteger(KX_OH, id, 5, lv)
    call SaveReal(KX_OH, id, 6, @DP_R0@)
    loop
        exitwhen i >= 12
        set a = i * 30.0 * bj_DEGTORAD
        set x2 = x + @DP_R0@ * Cos(a)
        set y2 = y + @DP_R0@ * Sin(a)
        set l = AddLightningEx("HWSB", true, x, y, z, x2, y2, KX_Z(x2, y2) + 75.0)
        call SetLightningColor(l, 1.0, 0.0, 1.0, 1.0)
        call SaveLightningHandle(KX_OH, id, 10 + i, l)
        set i = i + 1
    endloop
    set e = null
    set l = null
endfunction

function KX_Tether takes integer id, integer n, real x, real y, real z, unit u, boolean foe returns integer
    local lightning l
    if n >= 16 then
        return n
    endif
    set l = AddLightningEx("CLSB", true, x, y, z, GetUnitX(u), GetUnitY(u), KX_Z(GetUnitX(u), GetUnitY(u)) + GetUnitFlyHeight(u) + 75.0)
    if foe then
        call SetLightningColor(l, 1.0, 1.0, 0.0, 1.0)
    else
        call SetLightningColor(l, 0.0, 0.0, 1.0, 1.0)
    endif
    call SaveLightningHandle(KX_OH, id, 30 + n, l)
    set l = null
    return n + 1
endfunction

function KX_DPStep takes integer id, real dt returns boolean
    local unit c = LoadUnitHandle(KX_OH, id, 1)
    local real x = LoadReal(KX_OH, id, 2)
    local real y = LoadReal(KX_OH, id, 3)
    local real t = LoadReal(KX_OH, id, 4) - dt
    local real r = LoadReal(KX_OH, id, 6)
    local integer lv = LoadInteger(KX_OH, id, 5)
    local integer nt = LoadInteger(KX_OH, id, 46)
    local integer na = 0
    local integer ne = 0
    local integer i = 0
    local real z = KX_Z(x, y) + @DP_H@
    local real dmg
    local real mana
    local real a
    local real x2
    local real y2
    local player p
    local unit u
    loop
        exitwhen i >= nt
        call DestroyLightning(LoadLightningHandle(KX_OH, id, 30 + i))
        set i = i + 1
    endloop
    if t <= 0.0 or GetUnitTypeId(c) == 0 then
        set i = 0
        loop
            exitwhen i >= 12
            call DestroyLightning(LoadLightningHandle(KX_OH, id, 10 + i))
            set i = i + 1
        endloop
        call DestroyEffect(LoadEffectHandle(KX_OH, id, 7))
        call FlushChildHashtable(KX_OH, id)
        set c = null
        return false
    endif
    set p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(KX_Enum2, x, y, r, null)
    loop
        set u = FirstOfGroup(KX_Enum2)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum2, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            if IsUnitEnemy(u, p) then
                call GroupAddUnit(KX_DPE, u)
                set ne = ne + 1
            else
                call GroupAddUnit(KX_DPA, u)
                set na = na + 1
            endif
        endif
    endloop
    // enemies take damage for every ally in the orb, allies regain mana for every enemy in it
    set dmg = KX_DPDmg[lv] * IMinBJ(na, @DP_CAP@) * dt + SS_Bonus(c, dt / KX_DPDur[lv])
    set mana = KX_DPMana[lv] * IMinBJ(ne, @DP_CAP@) * dt
    set nt = 0
    loop
        set u = FirstOfGroup(KX_DPE)
        exitwhen u == null
        call GroupRemoveUnit(KX_DPE, u)
        if dmg > 0.0 then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        set nt = KX_Tether(id, nt, x, y, z, u, true)
    endloop
    loop
        set u = FirstOfGroup(KX_DPA)
        exitwhen u == null
        call GroupRemoveUnit(KX_DPA, u)
        if mana > 0.0 and GetUnitState(u, UNIT_STATE_MAX_MANA) > 0.0 then
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + mana)
        endif
        set nt = KX_Tether(id, nt, x, y, z, u, false)
    endloop
    // a unit removed by a death trigger inside the loops would stop FirstOfGroup early: never leave anything behind
    call GroupClear(KX_DPE)
    call GroupClear(KX_DPA)
    call SaveInteger(KX_OH, id, 46, nt)
    set r = r + @DP_GROW@ * dt
    call SaveReal(KX_OH, id, 6, r)
    call SaveReal(KX_OH, id, 4, t)
    set i = 0
    loop
        exitwhen i >= 12
        set a = i * 30.0 * bj_DEGTORAD
        set x2 = x + r * Cos(a)
        set y2 = y + r * Sin(a)
        call MoveLightningEx(LoadLightningHandle(KX_OH, id, 10 + i), true, x, y, z, x2, y2, KX_Z(x2, y2) + 75.0)
        if ModuloInteger(KX_Tick, 12) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", x2, y2))
        endif
        set i = i + 1
    endloop
    set c = null
    set u = null
    return true
endfunction

//---------------------------------------------------------------- R Dark Matter: particles
function KX_PMove takes integer dst, integer src returns nothing
    set KX_Pe[dst] = KX_Pe[src]
    set KX_Pc[dst] = KX_Pc[src]
    set KX_Pt[dst] = KX_Pt[src]
    set KX_Px[dst] = KX_Px[src]
    set KX_Py[dst] = KX_Py[src]
    set KX_Pa[dst] = KX_Pa[src]
    set KX_Pdc[dst] = KX_Pdc[src]
    set KX_Pe[src] = null
    set KX_Pc[src] = null
    set KX_Pt[src] = null
endfunction

function KX_PLaunch takes unit c, unit t, real ox, real oy returns nothing
    local integer i = KX_Pn
    set KX_Pn = KX_Pn + 1
    set KX_Pc[i] = c
    set KX_Pt[i] = t
    set KX_Px[i] = ox + GetRandomReal(-125.0, 125.0)
    set KX_Py[i] = oy + GetRandomReal(-125.0, 125.0)
    set KX_Pa[i] = GetRandomReal(-bj_PI, bj_PI)
    set KX_Pdc[i] = 0.0
    set KX_Pe[i] = AddSpecialEffect("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", KX_Px[i], KX_Py[i])
    call BlzSetSpecialEffectScale(KX_Pe[i], @DM_PSCALE@)
    call BlzSetSpecialEffectZ(KX_Pe[i], KX_Z(KX_Px[i], KX_Py[i]) + 100.0)
endfunction

function KX_PStep takes nothing returns nothing
    local integer i = 0
    local real v
    local real a
    local real x
    local real y
    local real ux
    local real uy
    local real h
    local integer rand
    local boolean done
    local player p
    local unit t
    local unit u
    loop
        exitwhen i >= KX_Pn
        set done = true
        set KX_Pdc[i] = KX_Pdc[i] + @DM_PSPD@
        set KX_Px[i] = KX_Px[i] + @DM_PSPD@ * Cos(KX_Pa[i])
        set KX_Py[i] = KX_Py[i] + @DM_PSPD@ * Sin(KX_Pa[i])
        set x = KX_Px[i]
        set y = KX_Py[i]
        // a parabola over the width of the spell
        set v = 4.0 * (@DM_AOE@ - KX_Pdc[i]) * (KX_Pdc[i] / @DM_AOE@) + 100.0
        if v > 0.0 and GetUnitTypeId(KX_Pc[i]) != 0 and GetWidgetLife(KX_Pc[i]) > 0.405 then
            set done = false
            call BlzSetSpecialEffectPosition(KX_Pe[i], x, y, KX_Z(x, y) + v)
            set t = KX_Pt[i]
            if GetUnitTypeId(t) != 0 and GetWidgetLife(t) > 0.405 then
                set a = Atan2(GetUnitY(t) - y, GetUnitX(t) - x)
                if Cos(KX_Pa[i] - a) < Cos(0.1) then
                    if Sin(a - KX_Pa[i]) >= 0.0 then
                        set KX_Pa[i] = KX_Pa[i] + 0.1
                    else
                        set KX_Pa[i] = KX_Pa[i] - 0.1
                    endif
                else
                    set KX_Pa[i] = a
                endif
            endif
            // hit: a random enemy within 70 (3D)
            set p = GetOwningPlayer(KX_Pc[i])
            set t = null
            set rand = 0
            call GroupEnumUnitsInRange(KX_Enum2, x, y, 70.0, null)
            loop
                set u = FirstOfGroup(KX_Enum2)
                exitwhen u == null
                call GroupRemoveUnit(KX_Enum2, u)
                if KX_Foe(u, p) then
                    set ux = GetUnitX(u) - x
                    set uy = GetUnitY(u) - y
                    set h = GetUnitFlyHeight(u) + 50.0 - v
                    if ux * ux + uy * uy + h * h <= 4900.0 then
                        set rand = rand + 1
                        if GetRandomInt(1, rand) == 1 then
                            set t = u
                        endif
                    endif
                endif
            endloop
            if t != null then
                call UnitDamageTarget(KX_Pc[i], t, @DM_DMG@ + SS_Bonus(KX_Pc[i], 0.04), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                set done = true
            endif
        endif
        if done then
            call DestroyEffect(KX_Pe[i])
            set KX_Pn = KX_Pn - 1
            if i < KX_Pn then
                call KX_PMove(i, KX_Pn)
            else
                set KX_Pe[i] = null
                set KX_Pc[i] = null
                set KX_Pt[i] = null
            endif
        else
            set i = i + 1
        endif
    endloop
    set t = null
    set u = null
endfunction

//---------------------------------------------------------------- R Dark Matter: the orb pulls the enemies in
function KX_DMRelease takes unit u returns nothing
    if GetUnitTypeId(u) != 0 then
        call SetUnitPathing(u, true)
        if GetWidgetLife(u) > 0.405 and IsUnitType(u, UNIT_TYPE_GROUND) then
            call SetUnitPosition(u, GetUnitX(u), GetUnitY(u))
        endif
    endif
endfunction

function KX_DMCast takes unit c, real x, real y returns nothing
    local integer id = KX_NewOrb(2, c, x, y)
    local real z = KX_Z(x, y)
    local real a0 = GetRandomReal(-bj_PI, bj_PI)
    local real a
    local effect e = AddSpecialEffect("@DM_ORB@", x, y)
    local integer i = 0
    call BlzSetSpecialEffectScale(e, @DM_OSCALE@)
    call SaveEffectHandle(KX_OH, id, 7, e)
    call SaveReal(KX_OH, id, 4, @DM_DUR@)
    call SaveReal(KX_OH, id, 21, 0.0)
    call SaveReal(KX_OH, id, 22, a0)
    call SaveGroupHandle(KX_OH, id, 20, CreateGroup())
    loop
        exitwhen i >= 9
        set a = a0 + i * 2.0 * bj_PI / 9.0
        set e = AddSpecialEffect("@DM_SWIRL@", x + 125.0 * Cos(a), y + 125.0 * Sin(a))
        call BlzSetSpecialEffectScale(e, 1.25)
        call BlzSetSpecialEffectTimeScale(e, 0.1)
        call BlzSetSpecialEffectZ(e, z + 100.0)
        call BlzSetSpecialEffectYaw(e, a)
        call SaveEffectHandle(KX_OH, id, 10 + i, e)
        set i = i + 1
    endloop
    set e = null
endfunction

function KX_DMStep takes integer id returns boolean
    local unit c = LoadUnitHandle(KX_OH, id, 1)
    local real x = LoadReal(KX_OH, id, 2)
    local real y = LoadReal(KX_OH, id, 3)
    local real t = LoadReal(KX_OH, id, 4) - 0.04
    local real delay = LoadReal(KX_OH, id, 21) - 0.04
    local real ang = LoadReal(KX_OH, id, 22) + @DM_ROT@
    local group g = LoadGroupHandle(KX_OH, id, 20)
    local real z = KX_Z(x, y) + 100.0
    local real a
    local real d
    local real pow
    local real ux
    local real uy
    local integer i = 0
    local integer n
    local integer rand = 0
    local player p
    local unit u
    local unit tgt = null
    if t <= 0.0 or GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 then
        set n = KX_Take(g)
        loop
            exitwhen i >= n
            call KX_DMRelease(KX_A[i])
            set i = i + 1
        endloop
        call DestroyGroup(g)
        set i = 0
        loop
            exitwhen i >= 9
            call DestroyEffect(LoadEffectHandle(KX_OH, id, 10 + i))
            set i = i + 1
        endloop
        call DestroyEffect(LoadEffectHandle(KX_OH, id, 7))
        call FlushChildHashtable(KX_OH, id)
        set c = null
        set g = null
        return false
    endif
    loop
        exitwhen i >= 9
        set a = ang + i * 2.0 * bj_PI / 9.0
        call BlzSetSpecialEffectPosition(LoadEffectHandle(KX_OH, id, 10 + i), x + 125.0 * Cos(a), y + 125.0 * Sin(a), z)
        call BlzSetSpecialEffectYaw(LoadEffectHandle(KX_OH, id, 10 + i), a)
        set i = i + 1
    endloop
    set p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(KX_Enum2, x, y, @DM_AOE@, null)
    loop
        set u = FirstOfGroup(KX_Enum2)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum2, u)
        if KX_Foe(u, p) then
            set ux = GetUnitX(u)
            set uy = GetUnitY(u)
            set d = SquareRoot((x - ux) * (x - ux) + (y - uy) * (y - uy))
            // the pull is weaker at the edge and spirals a little
            set pow = @DM_POW@ - @DM_POW@ * (d / @DM_AOE@) * 0.375
            set a = Atan2(y - uy, x - ux) - (bj_PI / 2.0) * (d / @DM_AOE@) * @DM_ROT@
            if not IsUnitInGroup(u, g) then
                call GroupAddUnit(g, u)
                call SetUnitPathing(u, false)
            endif
            if delay <= 0.0 then
                set rand = rand + 1
                if GetRandomInt(1, rand) == 1 then
                    set tgt = u
                endif
            endif
            if d > pow then
                call SetUnitX(u, ux + pow * Cos(a))
                call SetUnitY(u, uy + pow * Sin(a))
            else
                call SetUnitX(u, x)
                call SetUnitY(u, y)
            endif
        endif
    endloop
    // units that escaped or died get their pathing back
    set n = KX_Take(g)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            if KX_Foe(u, p) and IsUnitInRangeXY(u, x, y, @DM_AOE@) then
                call GroupAddUnit(g, u)
            else
                call KX_DMRelease(u)
            endif
        endif
        set i = i + 1
    endloop
    if delay <= 0.0 and tgt != null then
        call KX_PLaunch(c, tgt, x, y)
        set delay = GetRandomReal(0.0, @DM_DELAY@)
    endif
    call SaveReal(KX_OH, id, 4, t)
    call SaveReal(KX_OH, id, 21, delay)
    call SaveReal(KX_OH, id, 22, ang)
    set c = null
    set g = null
    set u = null
    set tgt = null
    return true
endfunction

function KX_Orbs takes nothing returns nothing
    local integer i = 0
    local integer id
    local boolean keep
    loop
        exitwhen i >= KX_On
        set id = KX_Oid[i]
        set keep = true
        if LoadInteger(KX_OH, id, 0) == 2 then
            set keep = KX_DMStep(id)
        elseif ModuloInteger(KX_Tick, 3) == 0 then
            set keep = KX_DPStep(id, 0.12)
        endif
        if keep then
            set i = i + 1
        else
            set KX_On = KX_On - 1
            set KX_Oid[i] = KX_Oid[KX_On]
        endif
    endloop
endfunction

function KX_PanicTick takes nothing returns nothing
    call KX_PanicStep(0.24)
endfunction

function KX_Fast takes nothing returns nothing
    set KX_Tick = KX_Tick + 1
    if KX_SRn > 0 then
        call ExecuteFunc("KX_SRStep")
    endif
    if KX_On > 0 then
        call ExecuteFunc("KX_Orbs")
    endif
    if KX_Pn > 0 then
        call ExecuteFunc("KX_PStep")
    endif
    if ModuloInteger(KX_Tick, 6) == 0 then
        call ExecuteFunc("KX_PanicTick")
    endif
endfunction

function KX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0H1' then
        call KX_DPCast(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY())
    elseif id == 'A0H2' then
        call KX_SRCast(GetTriggerUnit())
    elseif id == 'A0H4' then
        call KX_DMCast(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY())
    endif
endfunction

//---------------------------------------------------------------- ascension / fall
// main attribute x1.3: a tracked bonus on the hero's base attribute, so it follows levels and other bonuses
function KX_Primary takes unit h returns nothing
    local integer key = GetHandleId(h)
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    local integer old = LoadInteger(KX_HT, key, 4)
    local integer want
    if pa == 1 then
        set want = R2I((GetHeroStr(h, false) - old) * @EVO_EXTRA@)
        if want != old then
            call SetHeroStr(h, GetHeroStr(h, false) + want - old, true)
        endif
    elseif pa == 3 then
        set want = R2I((GetHeroAgi(h, false) - old) * @EVO_EXTRA@)
        if want != old then
            call SetHeroAgi(h, GetHeroAgi(h, false) + want - old, true)
        endif
    else
        set want = R2I((GetHeroInt(h, false) - old) * @EVO_EXTRA@)
        if want != old then
            call SetHeroInt(h, GetHeroInt(h, false) + want - old, true)
        endif
    endif
    call SaveInteger(KX_HT, key, 4, want)
endfunction

function KX_Evolve takes unit h returns nothing
    local integer key = GetHandleId(h)
    local string who = GetPlayerName(GetOwningPlayer(h))
    local real s
    call SaveInteger(KX_HT, key, 0, 2)
    if GetUnitTypeId(h) == '@KY@' then
        call UnitRemoveAbility(h, 'A5K0')
        call UnitRemoveAbility(h, 'A5K1')
        call UnitAddAbility(h, 'A5K5')
        call UnitMakeAbilityPermanent(h, true, 'A5K5')
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", h, "origin"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", h, "origin"))
        call Msg("|cffffd700Kyrestia|r (" + who + ") has overcome Xavius and ascends: |cffffcc00Divine Guardian|r - her soldiers are Bathed in Light.")
    else
        call UnitRemoveAbility(h, 'A5X0')
        call UnitAddAbility(h, 'A5X5')
        call UnitMakeAbilityPermanent(h, true, 'A5X5')
        set s = BlzGetUnitRealField(h, UNIT_RF_SCALING_VALUE)
        if s < 0.1 then
            set s = 1.0
        endif
        call SaveReal(KX_HT, key, 8, s)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", h, "origin"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", h, "origin"))
        call Msg("|cffa040ffXavius|r (" + who + ") has slain Kyrestia and falls into darkness: |cffa040ffEternal Night|r - his army is Corrupted.")
    endif
    call KX_Primary(h)
endfunction

//---------------------------------------------------------------- the trials
function KX_Double takes unit e returns nothing
    local integer hp = BlzGetUnitMaxHP(e)
    local integer mp = BlzGetUnitMaxMana(e)
    call SetHeroStr(e, GetHeroStr(e, false) * 2, true)
    call SetHeroAgi(e, GetHeroAgi(e, false) * 2, true)
    call SetHeroInt(e, GetHeroInt(e, false) * 2, true)
    call BlzSetUnitMaxHP(e, hp * 2)
    call BlzSetUnitMaxMana(e, mp * 2)
    call SetUnitState(e, UNIT_STATE_LIFE, hp * 2)
    call SetUnitState(e, UNIT_STATE_MANA, mp * 2)
endfunction

function KX_Learn takes unit e, integer q, integer w, integer x, integer r returns nothing
    local integer i = 0
    loop
        exitwhen i >= 3
        call SelectHeroSkill(e, q)
        call SelectHeroSkill(e, w)
        call SelectHeroSkill(e, x)
        set i = i + 1
    endloop
    call SelectHeroSkill(e, r)
endfunction

function KX_Start takes unit h returns nothing
    local boolean ky = GetUnitTypeId(h) == '@KY@'
    local player p = GetOwningPlayer(h)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer bt = '@KY@'
    local rect r = bj_mapInitialPlayableArea
    local unit e
    if ky then
        set bt = '@XV@'
    endif
    // stay inside the playable area (a unit outside it is never tracked)
    set x = RMaxBJ(GetRectMinX(r) + 128.0, RMinBJ(GetRectMaxX(r) - 128.0, x))
    set y = RMaxBJ(GetRectMinY(r) + 128.0, RMinBJ(GetRectMaxY(r) - 128.0, y))
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), bt, x, y, a * bj_RADTODEG + 180.0)
    call SaveBoolean(KX_HT, GetHandleId(e), 2, true)
    call SaveUnitHandle(KX_HT, GetHandleId(e), 3, h)
    call SetHeroLevel(e, 10, false)
    if ky then
        call KX_Learn(e, 'A0H1', 'A0H2', 'A0H3', 'A0H4')
    else
        call KX_Learn(e, 'A0K1', 'A0K2', 'A0K4', 'A0K6')
    endif
    call KX_Double(e)
    call RemoveGuardPosition(e)
    call SaveInteger(KX_HT, GetHandleId(h), 0, 1)
    call SaveUnitHandle(KX_HT, GetHandleId(h), 1, e)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    if ky then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
        call Msg("|cffa040ffXavius the Nightmare Lord|r rises to test " + GetPlayerName(p) + "'s Kyrestia: \"Your light will drown in my Nightmare!\"")
    else
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x, y))
        call Msg("|cffffd700Kyrestia the Firstborne|r descends to judge " + GetPlayerName(p) + "'s Xavius: \"Your nightmare ends here.\"")
    endif
    set e = null
    set r = null
endfunction

// every death: a beaten challenger makes its hero ascend / fall; any unit drops its effects and timers here, because
// units that explode are removed before the next tick could see them (and a recycled handle must start clean)
function KX_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    local unit h
    if LoadBoolean(KX_HT, k, 2) then
        set h = LoadUnitHandle(KX_HT, k, 3)
        if h != null and GetUnitTypeId(h) != 0 then
            if LoadInteger(KX_HT, GetHandleId(h), 0) == 1 and LoadUnitHandle(KX_HT, GetHandleId(h), 1) == u then
                call RemoveSavedHandle(KX_HT, GetHandleId(h), 1)
                call KX_Evolve(h)
            endif
        endif
    endif
    if HaveSavedHandle(KX_HT, k, 22) then
        call DestroyEffect(LoadEffectHandle(KX_HT, k, 22))
        call RemoveSavedHandle(KX_HT, k, 22)
    endif
    if HaveSavedHandle(KX_HT, k, 23) then
        call DestroyEffect(LoadEffectHandle(KX_HT, k, 23))
        call RemoveSavedHandle(KX_HT, k, 23)
    endif
    if HaveSavedHandle(KX_HT, k, 25) then
        call DestroyEffect(LoadEffectHandle(KX_HT, k, 25))
        call RemoveSavedHandle(KX_HT, k, 25)
    endif
    if HaveSavedInteger(KX_HT, k, 21) then
        call KX_Digits(u, 'A5XA', 'A5XB', 0, 0)
        call RemoveSavedInteger(KX_HT, k, 21)
    endif
    if GetUnitAbilityLevel(u, 'A5X2') > 0 then
        call UnitRemoveAbility(u, 'A5X2')
        call UnitRemoveAbility(u, 'A5X3')
        call UnitRemoveAbility(u, 'B5X0')
    endif
    call RemoveSavedInteger(KX_HT, k, 20)
    call RemoveSavedReal(KX_HT, k, 24)
    call RemoveSavedInteger(KX_HT, k, 26)
    call RemoveSavedReal(KX_HT, k, 27)
    call RemoveSavedHandle(KX_HT, k, 28)
    call RemoveSavedInteger(KX_HT, k, 29)
    set u = null
    set h = null
endfunction

// the hero fell during the trial: the challenger leaves and comes back when the hero rises again
function KX_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(KX_HT, GetHandleId(h), 1)
    if e != null and GetUnitTypeId(e) != 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(e), GetUnitY(e)))
        call FlushChildHashtable(KX_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(KX_HT, GetHandleId(h), 1)
    call SaveInteger(KX_HT, GetHandleId(h), 0, 3)
    if GetUnitTypeId(h) == '@KY@' then
        call Msg("|cffa040ffXavius|r fades back into the Nightmare - he will return when " + GetPlayerName(GetOwningPlayer(h)) + "'s Kyrestia rises again.")
    else
        call Msg("|cffffd700Kyrestia|r withdraws - she will return when " + GetPlayerName(GetOwningPlayer(h)) + "'s Xavius rises again.")
    endif
    set e = null
endfunction

function KX_Ready takes unit e, integer ab returns boolean
    local integer lv = GetUnitAbilityLevel(e, ab)
    if lv <= 0 or BlzGetUnitAbilityCooldownRemaining(e, ab) > 0.0 then
        return false
    endif
    return GetUnitState(e, UNIT_STATE_MANA) >= BlzGetUnitAbilityManaCost(e, ab, lv - 1)
endfunction

// the challenger fights with its full kit
function KX_BossAI takes unit e, unit h returns nothing
    local integer o = GetUnitCurrentOrder(e)
    local real hx = GetUnitX(h)
    local real hy = GetUnitY(h)
    local real d = SquareRoot((hx - GetUnitX(e)) * (hx - GetUnitX(e)) + (hy - GetUnitY(e)) * (hy - GetUnitY(e)))
    if o != 0 and o != OrderId("attack") and o != OrderId("move") and o != OrderId("smart") then
        return
    endif
    if GetUnitTypeId(e) == '@XV@' then
        if KX_Ready(e, 'A0H4') and d <= 800.0 then
            call IssuePointOrder(e, "channel", hx, hy)
            return
        elseif KX_Ready(e, 'A0H2') and d <= 450.0 then
            call IssueImmediateOrder(e, "thunderclap")
            return
        elseif KX_Ready(e, 'A0H1') and d <= 900.0 then
            call IssuePointOrder(e, "carrionswarm", hx, hy)
            return
        endif
    else
        if KX_Ready(e, 'A0K6') and GetWidgetLife(e) < 0.5 * GetUnitState(e, UNIT_STATE_MAX_LIFE) then
            call IssueImmediateOrder(e, "summongrizzly")
            return
        elseif KX_Ready(e, 'A0K2') and d > 350.0 and d <= 1000.0 then
            call IssuePointOrder(e, "blink", hx, hy)
            return
        elseif KX_Ready(e, 'A0K1') and d <= 700.0 then
            call IssueTargetOrder(e, "chainlightning", h)
            return
        elseif KX_Ready(e, 'A0K4') and d <= 900.0 then
            call IssuePointOrder(e, "carrionswarm", hx, hy)
            return
        endif
    endif
    // a neutral hostile unit walks home when it goes idle: send it back
    if o == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
endfunction

//---------------------------------------------------------------- every second: the heroes
function KX_KyTick takes unit h returns nothing
    local integer key = GetHandleId(h)
    local boolean evo = LoadInteger(KX_HT, key, 0) == 2
    local player p = GetOwningPlayer(h)
    local real r = @GUARD_R@
    local integer n = 0
    local unit u
    set KX_KyOf[GetPlayerId(p)] = h
    if GetWidgetLife(h) <= 0.405 then
        return
    endif
    if evo then
        set r = @DIVINE_R@
        call KX_Primary(h)
    endif
    call GroupEnumUnitsInRange(KX_Enum, GetUnitX(h), GetUnitY(h), r, null)
    loop
        set u = FirstOfGroup(KX_Enum)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum, u)
        if KX_Troop(u) and IsUnitAlly(u, p) then
            set n = n + 1
            if evo then
                call GroupAddUnit(KX_LitNew, u)
            endif
        endif
    endloop
    if evo then
        call KX_Fix(h, 'A5K1', 0)
        if n > 0 then
            call KX_Fix(h, 'A5K2', 1)
            call KX_Fix(h, 'A5K3', 1)
        else
            call KX_Fix(h, 'A5K2', 0)
            call KX_Fix(h, 'A5K3', 0)
        endif
    elseif n > 0 then
        call KX_Fix(h, 'A5K1', 1)
    else
        call KX_Fix(h, 'A5K1', 0)
    endif
    set u = null
endfunction

// the fallen Xavius: purple fire in his hands and on his chest
function KX_XvLook takes unit h, boolean on returns nothing
    local integer key = GetHandleId(h)
    if on then
        if not HaveSavedHandle(KX_HT, key, 5) then
            call SaveEffectHandle(KX_HT, key, 5, AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", h, "hand,left"))
            call SaveEffectHandle(KX_HT, key, 6, AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", h, "hand,right"))
            call SaveEffectHandle(KX_HT, key, 7, AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", h, "chest"))
        endif
    elseif HaveSavedHandle(KX_HT, key, 5) then
        call DestroyEffect(LoadEffectHandle(KX_HT, key, 5))
        call DestroyEffect(LoadEffectHandle(KX_HT, key, 6))
        call DestroyEffect(LoadEffectHandle(KX_HT, key, 7))
        call RemoveSavedHandle(KX_HT, key, 5)
        call RemoveSavedHandle(KX_HT, key, 6)
        call RemoveSavedHandle(KX_HT, key, 7)
    endif
endfunction

function KX_XvTick takes unit h returns nothing
    local integer key = GetHandleId(h)
    local boolean evo = LoadInteger(KX_HT, key, 0) == 2
    local boolean night = KX_Night()
    local player p = GetOwningPlayer(h)
    local integer lvl = 1
    local integer n = 0
    local integer k
    local real spd = GetUnitDefaultMoveSpeed(h)
    local real sc
    local unit u
    if evo then
        set lvl = 2
    endif
    if GetWidgetLife(h) <= 0.405 then
        call KX_Fix(h, 'A5X4', 0)
        call KX_XvLook(h, false)
        return
    endif
    if evo then
        call KX_Primary(h)
        call KX_XvLook(h, true)
        set sc = LoadReal(KX_HT, key, 8) * @XV_SCALE@
        call SetUnitScale(h, sc, sc, sc)
        call SetUnitVertexColor(h, 175, 120, 230, 255)
    endif
    // Lord of the Night / Eternal Night: faster at night
    if night then
        if evo then
            set spd = spd * @NIGHT_SPD2@
        else
            set spd = spd * @NIGHT_SPD1@
        endif
        call KX_Fix(h, 'A5X4', lvl)
    else
        call KX_Fix(h, 'A5X4', 0)
    endif
    if RAbsBJ(LoadReal(KX_HT, key, 10) - spd) > 0.5 then
        call SetUnitMoveSpeed(h, spd)
        call SaveReal(KX_HT, key, 10, spd)
    endif
    // at night every enemy around him is terrified; the fallen Xavius also corrupts the allied soldiers
    call GroupEnumUnitsInRange(KX_Enum, GetUnitX(h), GetUnitY(h), @FEAR_R@, null)
    loop
        set u = FirstOfGroup(KX_Enum)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            if IsUnitEnemy(u, p) then
                if night then
                    set n = n + 1
                    set k = GetHandleId(u)
                    if LoadInteger(KX_HT, k, 20) < lvl then
                        call SaveInteger(KX_HT, k, 20, lvl)
                    endif
                    call GroupAddUnit(KX_FearNew, u)
                elseif IsUnitInGroup(u, KX_Panic) then
                    set n = n + 1
                endif
            elseif evo and night and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_HERO) then
                call GroupAddUnit(KX_CorNew, u)
            endif
        endif
    endloop
    // Nightmare Feast: damage for every terrified enemy
    if GetUnitAbilityLevel(h, 'A0H3') > 0 then
        call KX_Digits(h, 'A5XD', 'A5XE', 'A5XF', n * @FEAST_DMG@)
    else
        call KX_Digits(h, 'A5XD', 'A5XE', 'A5XF', 0)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- every second: who is terrified, corrupted, bathed in light
function KX_ApplyFear takes nothing returns nothing
    local integer n = KX_Take(KX_FearOld)
    local integer i = 0
    local integer lv
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            if IsUnitInGroup(u, KX_FearNew) then
                call GroupAddUnit(KX_FearOld, u)
            else
                call UnitRemoveAbility(u, 'A5X2')
                call UnitRemoveAbility(u, 'A5X3')
                call UnitRemoveAbility(u, 'B5X0')
            endif
        endif
        set i = i + 1
    endloop
    // KX_Take, not FirstOfGroup: a unit removed since it was queued must not stall the group for good
    set n = KX_Take(KX_FearNew)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            set lv = LoadInteger(KX_HT, GetHandleId(u), 20)
            call RemoveSavedInteger(KX_HT, GetHandleId(u), 20)
            if not IsUnitInGroup(u, KX_FearOld) then
                call GroupAddUnit(KX_FearOld, u)
            endif
            call KX_Fix(u, 'A5X2', lv)
            call KX_Fix(u, 'A5X3', lv)
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function KX_ApplyCor takes nothing returns nothing
    local integer n = KX_Take(KX_CorOld)
    local integer i = 0
    local integer k
    local integer cut
    local integer want
    local real a
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            set k = GetHandleId(u)
            if GetUnitTypeId(u) != 0 and IsUnitInGroup(u, KX_CorNew) then
                call GroupAddUnit(KX_CorOld, u)
            else
                if GetUnitTypeId(u) != 0 then
                    call KX_Digits(u, 'A5XA', 'A5XB', 0, 0)
                endif
                call DestroyEffect(LoadEffectHandle(KX_HT, k, 23))
                call RemoveSavedHandle(KX_HT, k, 23)
                call RemoveSavedInteger(KX_HT, k, 21)
            endif
        endif
        set i = i + 1
    endloop
    set n = KX_Take(KX_CorNew)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            set k = GetHandleId(u)
            if not IsUnitInGroup(u, KX_CorOld) then
                call GroupAddUnit(KX_CorOld, u)
                call SaveEffectHandle(KX_HT, k, 23, AddSpecialEffectTarget("Abilities\\Spells\\Undead\\UnholyFrenzy\\UnholyFrenzyTarget.mdl", u, "overhead"))
            endif
            // its armour goes down to 0: the cut follows the armour it would have without it
            set cut = LoadInteger(KX_HT, k, 21)
            set a = BlzGetUnitArmor(u) + cut
            set want = 0
            if a > 0.0 then
                set want = IMinBJ(R2I(a), 99)
            endif
            if want != cut then
                call KX_Digits(u, 'A5XA', 'A5XB', 0, want)
                call SaveInteger(KX_HT, k, 21, want)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function KX_ApplyLit takes nothing returns nothing
    local integer n = KX_Take(KX_LitOld)
    local integer i = 0
    local integer k
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            if GetUnitTypeId(u) != 0 and IsUnitInGroup(u, KX_LitNew) then
                call GroupAddUnit(KX_LitOld, u)
            else
                set k = GetHandleId(u)
                call DestroyEffect(LoadEffectHandle(KX_HT, k, 22))
                call RemoveSavedHandle(KX_HT, k, 22)
            endif
        endif
        set i = i + 1
    endloop
    set n = KX_Take(KX_LitNew)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 and not IsUnitInGroup(u, KX_LitOld) then
            call GroupAddUnit(KX_LitOld, u)
            call SaveEffectHandle(KX_HT, GetHandleId(u), 22, AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", u, "overhead"))
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function KX_BurnTick takes nothing returns nothing
    local integer n = KX_Take(KX_Burn)
    local integer i = 0
    local integer k
    local integer left
    local real dps
    local unit s
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            set k = GetHandleId(u)
            set left = LoadInteger(KX_HT, k, 26) - 1
            set dps = LoadReal(KX_HT, k, 27)
            set s = LoadUnitHandle(KX_HT, k, 28)
            if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and GetUnitTypeId(s) != 0 and dps > 0.0 then
                set KX_Busy = true
                call UnitDamageTarget(s, u, dps, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
                set KX_Busy = false
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\ImmolationRed\\ImmolationRedDamage.mdl", u, "chest"))
            endif
            if left > 0 and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                call SaveInteger(KX_HT, k, 26, left)
                call GroupAddUnit(KX_Burn, u)
            else
                call RemoveSavedInteger(KX_HT, k, 26)
                call RemoveSavedReal(KX_HT, k, 27)
                call RemoveSavedHandle(KX_HT, k, 28)
            endif
        endif
        set i = i + 1
    endloop
    set s = null
    set u = null
endfunction

function KX_Heroes takes group g, boolean ky returns nothing
    local integer n = KX_Take(g)
    local integer i = 0
    local integer key
    local integer st
    local unit h
    local unit e
    loop
        exitwhen i >= n
        set h = KX_A[i]
        if h != null and GetUnitTypeId(h) != 0 then
            set key = GetHandleId(h)
            set e = null
            if LoadBoolean(KX_HT, key, 2) and GetWidgetLife(h) > 0.405 then
                set e = LoadUnitHandle(KX_HT, key, 3)
                if e != null and GetUnitTypeId(e) != 0 and LoadUnitHandle(KX_HT, GetHandleId(e), 1) != h then
                    set e = null
                endif
            endif
            if LoadBoolean(KX_HT, key, 2) and GetWidgetLife(h) > 0.405 and (e == null or GetUnitTypeId(e) == 0) then
                // a challenger whose hero is gone (removed, left the game): it leaves too
                call FlushChildHashtable(KX_HT, key)
                call RemoveUnit(h)
            elseif LoadBoolean(KX_HT, key, 2) and GetWidgetLife(h) <= 0.405 then
                // a beaten challenger: cleared away a few seconds later
                call SaveInteger(KX_HT, key, 9, LoadInteger(KX_HT, key, 9) + 1)
                if LoadInteger(KX_HT, key, 9) >= 3 then
                    call KX_XvLook(h, false)
                    call FlushChildHashtable(KX_HT, key)
                    call RemoveUnit(h)
                else
                    call GroupAddUnit(g, h)
                endif
            else
                call GroupAddUnit(g, h)
                if ky then
                    call KX_KyTick(h)
                else
                    call KX_XvTick(h)
                endif
                if not LoadBoolean(KX_HT, key, 2) then
                    set st = LoadInteger(KX_HT, key, 0)
                    if GetWidgetLife(h) > 0.405 then
                        if st == 1 then
                            set e = LoadUnitHandle(KX_HT, key, 1)
                            if e == null or GetUnitTypeId(e) == 0 then
                                call SaveInteger(KX_HT, key, 0, 3)
                            elseif GetWidgetLife(e) > 0.405 then
                                call KX_BossAI(e, h)
                            endif
                        elseif st != 2 and GetHeroLevel(h) >= 10 and GetPlayerId(GetOwningPlayer(h)) < 12 then
                            call KX_Start(h)
                        endif
                    elseif st == 1 then
                        call KX_Withdraw(h)
                    endif
                endif
            endif
        endif
        set i = i + 1
    endloop
    set h = null
    set e = null
endfunction

function KX_TickKy takes nothing returns nothing
    call KX_Heroes(KX_Ky, true)
endfunction

function KX_TickXv takes nothing returns nothing
    call KX_Heroes(KX_Xv, false)
endfunction

// every phase in a thread of its own: a big 6v6 fight must not run one thread into the operation limit
function KX_Second takes nothing returns nothing
    call ExecuteFunc("KX_TickKy")
    call ExecuteFunc("KX_TickXv")
    call ExecuteFunc("KX_ApplyFear")
    call ExecuteFunc("KX_ApplyCor")
    call ExecuteFunc("KX_ApplyLit")
    call ExecuteFunc("KX_BurnTick")
endfunction

//---------------------------------------------------------------- set-up
function KX_Track takes unit u returns nothing
    local integer t = GetUnitTypeId(u)
    // illusions (Mirror of Vanity...) are not heroes for this block: they would start trials of their own
    if IsUnitIllusion(u) then
        return
    endif
    if t == '@KY@' then
        if not IsUnitInGroup(u, KX_Ky) then
            call GroupAddUnit(KX_Ky, u)
        endif
    elseif t == '@XV@' then
        if not IsUnitInGroup(u, KX_Xv) then
            call GroupAddUnit(KX_Xv, u)
        endif
    endif
endfunction

function KX_OnEnter takes nothing returns nothing
    call KX_Track(GetTriggerUnit())
endfunction

function KX_OnSold takes nothing returns nothing
    call KX_Track(GetSoldUnit())
endfunction

function KX_Init takes nothing returns nothing
    local trigger t
    local unit u
    set KX_HT = InitHashtable()
    set KX_OH = InitHashtable()
    set KX_Ky = CreateGroup()
    set KX_Xv = CreateGroup()
    set KX_Enum = CreateGroup()
    set KX_Enum2 = CreateGroup()
    set KX_Spl = CreateGroup()
    set KX_DPA = CreateGroup()
    set KX_DPE = CreateGroup()
    set KX_FearOld = CreateGroup()
    set KX_FearNew = CreateGroup()
    set KX_CorOld = CreateGroup()
    set KX_CorNew = CreateGroup()
    set KX_LitOld = CreateGroup()
    set KX_LitNew = CreateGroup()
    set KX_Panic = CreateGroup()
    set KX_Burn = CreateGroup()
    set KX_Loc = Location(0.0, 0.0)
    call KX_Data()
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function KX_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function KX_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function KX_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function KX_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KX_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function KX_OnDamage)
    call GroupEnumUnitsInRect(KX_Enum, GetPlayableMapRect(), null)
    loop
        set u = FirstOfGroup(KX_Enum)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum, u)
        call KX_Track(u)
    endloop
    call TimerStart(CreateTimer(), 1.0, true, function KX_Second)
    call TimerStart(CreateTimer(), 0.04, true, function KX_Fast)
    set t = null
endfunction

