//===========================================================================
//  Denathrius, Count of Death
//    Q Grave Call (A0N1)           passive: raises nearby corpses as skeletons
//    W Legion of the Dead (A0N2)   passive: damage for every undead unit of his owner nearby
//    E Dominion of Death (A0N3)    passive aura: allied undead nearby deal more damage and attack faster
//    R Reap (A0N4)                 target: kills lower level, drains half / a tenth of equal / higher level
//  A0NA / A0NB (aura attack speed / damage, level of A0NB = damage) and A0NC (his own damage, level = bonus) are
//  item-style dummies.  Since 2026-12-03 every part grows with his strength (SS_Bonus, MapGen statbonus.py):
//    Q skeletons +@Q_DMG@ x STR damage and +@Q_HP@ x STR life, W first undead +@W_STR@ x STR (limit +10 x that),
//    E aura +@E_STR@ x STR damage, R equal / higher level +@REAP_STR@ x STR damage
//  2026-12-05: Remornia (A0NE icon; his attacks cleave and steal life), E life steal for the undead in the aura,
//  Q every @RAISE_EVERY@ s within @RAISE_R@, R takes more and the reaped rise as skeletons (dn_data.py has the numbers)
//  W also gives +@W_AS@% attack speed per undead (A0ND, level = count), the same at every level and not tied to STR.
//  2026-12-09, the Shade of Kael'thas trial (MapGen kaelthas.py): Lord of Revendreth (KT_Won[player]) - W keeps
//  @KT_KEEP@ per further undead instead of 0.9, Reap twice per cooldown (KT_HT key 20 on him); the Ember of the Sun King
//  (@KT_TROPHY@) carried - his skeletons burn (dnBurn, their fire at KT_HT key 30).
//===========================================================================
function DN2_IsUndead takes unit u returns boolean
    return IsUnitType(u, UNIT_TYPE_UNDEAD) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// look for the player's Denathrius (done every couple of seconds while there is none)
function DN2_Find takes integer i returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsOfPlayer(g, Player(i), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if dnH[i] == null and GetUnitTypeId(u) == 'H0DN' and GetWidgetLife(u) > 0.405 then
            set dnH[i] = u
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

// one Skeleton Warrior for c at (x, y), with the strength bonus of Grave Call
function DN2_Skel takes unit c, real x, real y returns nothing
    local unit s = CreateUnit(GetOwningPlayer(c), 'uske', x, y, GetUnitFacing(c))
    call UnitApplyTimedLife(s, 'BTLF', @SKEL_LIFE@)
    call BlzSetUnitBaseDamage(s, BlzGetUnitBaseDamage(s, 0) + R2I(SS_Bonus(c, @Q_DMG@)), 0)
    call BlzSetUnitMaxHP(s, BlzGetUnitMaxHP(s) + R2I(SS_Bonus(c, @Q_HP@)))
    call SetWidgetLife(s, I2R(BlzGetUnitMaxHP(s)))
    if UnitHasItemOfTypeBJ(c, '@KT_TROPHY@') then
        call SaveEffectHandle(KT_HT, GetHandleId(s), 30, AddSpecialEffectTarget("Abilities\\Spells\\Other\\ImmolationRed\\ImmolationRedTarget.mdl", s, "origin"))
        call GroupAddUnit(dnBurn, s)
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\RaiseSkeletonWarrior\\RaiseSkeleton.mdl", x, y))
    set s = null
endfunction

// raise up to n corpses around c as skeletons; returns how many were raised
function DN2_Raise takes unit c, integer n returns integer
    local group g = CreateGroup()
    local unit u
    local integer made = 0
    local integer id
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @RAISE_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or made >= n
        call GroupRemoveUnit(g, u)
        set id = GetUnitTypeId(u)
        if GetWidgetLife(u) <= 0.405 and IsUnitType(u, UNIT_TYPE_DEAD) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and GetUnitAbilityLevel(u, 'Aloc') == 0 and id != 'uske' and id != 'uskm' then
            call DN2_Skel(c, GetUnitX(u), GetUnitY(u))
            call RemoveUnit(u)
            set made = made + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
    return made
endfunction

// aura: attack speed and damage for an allied undead unit (stamped so the strip pass knows it is still covered)
function DN2_Buff takes unit u, integer lv, integer dmg returns nothing
    local integer h = GetHandleId(u)
    if dmg > @E_MAX@ then
        set dmg = @E_MAX@
    endif
    if LoadInteger(H6_HT, h, 7) == dnTick and GetUnitAbilityLevel(u, 'A0NA') >= lv and GetUnitAbilityLevel(u, 'A0NB') >= dmg then
        return
    endif
    if GetUnitAbilityLevel(u, 'A0NA') == 0 then
        call UnitAddAbility(u, 'A0NA')
        call UnitAddAbility(u, 'A0NB')
        call GroupAddUnit(dnBuf, u)
    endif
    if GetUnitAbilityLevel(u, 'A0NA') != lv then
        call SetUnitAbilityLevel(u, 'A0NA', lv)
    endif
    if GetUnitAbilityLevel(u, 'A0NB') != dmg then
        call SetUnitAbilityLevel(u, 'A0NB', dmg)
    endif
    call SaveInteger(H6_HT, h, 7, dnTick)
endfunction

// take the aura off units that nobody covers any more (out of range, hero dead, unit dead)
function DN2_Strip takes nothing returns nothing
    local group g = CreateGroup()
    local unit u
    local integer h
    call GroupAddGroup(dnBuf, g)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set h = GetHandleId(u)
        if LoadInteger(H6_HT, h, 7) != dnTick or GetWidgetLife(u) <= 0.405 then
            call UnitRemoveAbility(u, 'A0NA')
            call UnitRemoveAbility(u, 'A0NB')
            call RemoveSavedInteger(H6_HT, h, 7)
            call GroupRemoveUnit(dnBuf, u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

// his own damage: level of A0NC = bonus damage
function DN2_SetDamage takes unit c, integer d returns nothing
    if d <= 0 then
        call UnitRemoveAbility(c, 'A0NC')
        return
    endif
    if d > @W_MAX@ then
        set d = @W_MAX@
    endif
    if GetUnitAbilityLevel(c, 'A0NC') == 0 then
        call UnitAddAbility(c, 'A0NC')
    endif
    if GetUnitAbilityLevel(c, 'A0NC') != d then
        call SetUnitAbilityLevel(c, 'A0NC', d)
    endif
endfunction

// W attack speed: level of A0ND = number of undead (+@W_AS@% each, not tied to strength)
function DN2_SetSpeed takes unit c, integer n returns nothing
    if n <= 0 then
        call UnitRemoveAbility(c, 'A0ND')
        return
    endif
    if n > @W_AS_MAX@ then
        set n = @W_AS_MAX@
    endif
    if GetUnitAbilityLevel(c, 'A0ND') == 0 then
        call UnitAddAbility(c, 'A0ND')
    endif
    if GetUnitAbilityLevel(c, 'A0ND') != n then
        call SetUnitAbilityLevel(c, 'A0ND', n)
    endif
endfunction

// the Ember of the Sun King: every second each burning skeleton hurts the enemies around it
function DN2_BurnEach takes nothing returns nothing
    local unit s = GetEnumUnit()
    local group g
    local unit u
    local player p
    if GetWidgetLife(s) <= 0.405 then
        call DestroyEffect(LoadEffectHandle(KT_HT, GetHandleId(s), 30))
        call RemoveSavedHandle(KT_HT, GetHandleId(s), 30)
        call GroupRemoveUnit(dnBurn, s)
        set s = null
        return
    endif
    set p = GetOwningPlayer(s)
    set g = CreateGroup()
    call GroupEnumUnitsInRange(g, GetUnitX(s), GetUnitY(s), @KT_BURN_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call UnitDamageTarget(s, u, @KT_BURN_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set s = null
    set u = null
    set p = null
endfunction

function DN2_Tick takes nothing returns nothing
    local integer i = 0
    local integer lq
    local integer lw
    local integer le
    local integer cnt
    local integer k
    local integer edmg = 0
    local real bonus
    local real term
    local real keep
    local group g
    local unit c
    local unit u
    local player p
    set dnTick = dnTick + 1
    loop
        exitwhen i > 11
        if dnH[i] != null and (GetWidgetLife(dnH[i]) <= 0.405 or GetUnitTypeId(dnH[i]) != 'H0DN') then
            set dnH[i] = null
            set dnRaise[i] = 0.0
        endif
        if dnH[i] == null and ModuloInteger(dnTick, 4) == 0 then
            call DN2_Find(i)
        endif
        set c = dnH[i]
        if c != null then
            set p = GetOwningPlayer(c)
            set lq = GetUnitAbilityLevel(c, 'A0N1')
            set lw = GetUnitAbilityLevel(c, 'A0N2')
            if GetUnitAbilityLevel(c, 'A0NE') == 0 then
                call UnitAddAbility(c, 'A0NE')
                call UnitMakeAbilityPermanent(c, true, 'A0NE')
            endif
            set le = GetUnitAbilityLevel(c, 'A0N3')
            // Q: raise the dead
            if lq > 0 then
                set dnRaise[i] = dnRaise[i] + 0.5
                if dnRaise[i] >= @RAISE_EVERY@ then
                    if DN2_Raise(c, lq + 1) > 0 then
                        set dnRaise[i] = 0.0
                    else
                        set dnRaise[i] = @RAISE_EVERY@
                    endif
                endif
            endif
            // W and E: look at the undead around him
            if le > 0 then
                set edmg = @E_BASE@ + R2I(SS_Bonus(c, @E_STR@) + 0.5)
            endif
            if lw > 0 or le > 0 then
                set g = CreateGroup()
                set cnt = 0
                call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 900.0, null)
                loop
                    set u = FirstOfGroup(g)
                    exitwhen u == null
                    call GroupRemoveUnit(g, u)
                    if u != c and DN2_IsUndead(u) and IsUnitAlly(u, p) then
                        if GetOwningPlayer(u) == p then
                            set cnt = cnt + 1
                        endif
                        if le > 0 then
                            call DN2_Buff(u, le, edmg)
                        endif
                    endif
                endloop
                call DestroyGroup(g)
                set g = null
                if lw > 0 then
                    // first undead gives (2 + level) + @W_STR@ x STR, each further one 10% less than the one before
                    set bonus = 0.0
                    set term = 2.0 + lw + SS_Bonus(c, @W_STR@)
                    set keep = 0.9
                    if KT_Won[i] then
                        set keep = @KT_KEEP@
                    endif
                    set k = 0
                    loop
                        exitwhen k >= cnt
                        set bonus = bonus + term
                        set term = term * keep
                        set k = k + 1
                    endloop
                    call DN2_SetDamage(c, R2I(bonus + 0.5))
                    call DN2_SetSpeed(c, cnt)
                endif
            endif
        endif
        set i = i + 1
    endloop
    if ModuloInteger(dnTick, 2) == 0 then
        call ForGroup(dnBurn, function DN2_BurnEach)
    endif
    call DN2_Strip()
    set c = null
    set u = null
    set p = null
endfunction

// R: Reap
function DN2_Reap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local integer hl = GetHeroLevel(c)
    local integer tl = GetUnitLevel(t)
    local real life = GetWidgetLife(t)
    local real take
    local real x = GetUnitX(t)
    local real y = GetUnitY(t)
    local boolean rise = not IsUnitType(t, UNIT_TYPE_HERO) and not IsUnitType(t, UNIT_TYPE_STRUCTURE) and not IsUnitType(t, UNIT_TYPE_MECHANICAL) and not IsUnitType(t, UNIT_TYPE_SUMMONED) and not IsUnitIllusion(t)
    local lightning l
    if t == null or life <= 0.405 then
        set c = null
        set t = null
        return
    endif
    set l = AddLightningEx("DRAL", true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(t), GetUnitY(t), 80.0)
    if tl < hl then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", t, "origin"))
        call UnitDamageTarget(c, t, life + 100000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
        call Msg(GetPlayerName(GetOwningPlayer(c)) + "'s Denathrius reaps " + GetUnitName(t) + "!")
    else
        if tl == hl then
            set take = life * @REAP_EQ@
        else
            set take = life * @REAP_HI@
        endif
        set take = RMinBJ(life, take + SS_Bonus(c, @REAP_STR@))
        call UnitDamageTarget(c, t, take, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
        set take = RMaxBJ(0.0, life - RMaxBJ(0.0, GetWidgetLife(t)))
        if GetWidgetLife(c) > 0.405 then
            call SetWidgetLife(c, RMinBJ(GetUnitState(c, UNIT_STATE_MAX_LIFE), GetWidgetLife(c) + take))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", t, "origin"))
    endif
    if rise and GetWidgetLife(t) <= 0.405 then
        call DN2_Skel(c, x, y)
    endif
    call TriggerSleepAction(0.5)
    // Lord of Revendreth: every cooldown gives two Reaps (KT_HT key 20 = the second one is used up next)
    if KT_Won[GetPlayerId(GetOwningPlayer(c))] then
        if LoadInteger(KT_HT, GetHandleId(c), 20) == 0 then
            call SaveInteger(KT_HT, GetHandleId(c), 20, 1)
            call BlzEndUnitAbilityCooldown(c, 'A0N4')
        else
            call SaveInteger(KT_HT, GetHandleId(c), 20, 0)
        endif
    endif
    call DestroyLightning(l)
    set c = null
    set t = null
    set l = null
endfunction

// Remornia (Denathrius' attacks: cleave + life steal) and the life steal of Dominion of Death
function DN2_OnDamage takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local real steal = 0.0
    local integer lv
    local player p
    local group g
    local unit u
    if dnBusy or s == null or d <= 0.0 or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
        set s = null
        set v = null
        return
    endif
    set p = GetOwningPlayer(s)
    if not IsUnitEnemy(v, p) or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set s = null
        set v = null
        return
    endif
    set lv = GetUnitAbilityLevel(s, 'A0NA')
    if lv == 1 then
        set steal = @STEAL1@
    elseif lv == 2 then
        set steal = @STEAL2@
    elseif lv >= 3 then
        set steal = @STEAL3@
    endif
    if GetUnitTypeId(s) == 'H0DN' then
        set steal = steal + @REM_STEAL@
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), @REM_R@, null)
        set dnBusy = true
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if u != v and GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                call UnitDamageTarget(s, u, d * @REM_CLEAVE@, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Cleave\\CleaveDamageTarget.mdl", u, "chest"))
            endif
        endloop
        set dnBusy = false
        call DestroyGroup(g)
        set g = null
    endif
    if steal > 0.0 and GetWidgetLife(s) > 0.405 then
        call SetWidgetLife(s, GetWidgetLife(s) + d * steal)
    endif
    set s = null
    set v = null
    set u = null
endfunction

function DN2_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    set dnBuf = CreateGroup()
    set dnBurn = CreateGroup()
    call TimerStart(CreateTimer(), 0.5, true, function DN2_Tick)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function DN2_OnDamage)
    set t = null
endfunction

