//===========================================================================
//  Denathrius, Count of Death
//    Q Grave Call (A0N1)           passive: raises nearby corpses as skeletons
//    W Legion of the Dead (A0N2)   passive: damage for every undead unit of his owner nearby
//    E Dominion of Death (A0N3)    passive aura: allied undead nearby deal more damage and attack faster
//    R Reap (A0N4)                 target: kills lower level, drains half / a tenth of equal / higher level
//  A0NA / A0NB (aura attack speed / damage) and A0NC (his own damage, level = bonus) are item-style dummies.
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

// raise up to n corpses around c as skeletons; returns how many were raised
function DN2_Raise takes unit c, integer n returns integer
    local group g = CreateGroup()
    local unit u
    local unit s
    local player p = GetOwningPlayer(c)
    local integer made = 0
    local integer id
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 800.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or made >= n
        call GroupRemoveUnit(g, u)
        set id = GetUnitTypeId(u)
        if GetWidgetLife(u) <= 0.405 and IsUnitType(u, UNIT_TYPE_DEAD) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and GetUnitAbilityLevel(u, 'Aloc') == 0 and id != 'uske' and id != 'uskm' then
            set s = CreateUnit(p, 'uske', GetUnitX(u), GetUnitY(u), GetUnitFacing(c))
            call UnitApplyTimedLife(s, 'BTLF', 45.0)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\RaiseSkeletonWarrior\\RaiseSkeleton.mdl", GetUnitX(u), GetUnitY(u)))
            call RemoveUnit(u)
            set made = made + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
    set s = null
    set p = null
    return made
endfunction

// aura: attack speed and damage for an allied undead unit (stamped so the strip pass knows it is still covered)
function DN2_Buff takes unit u, integer lv returns nothing
    local integer h = GetHandleId(u)
    if LoadInteger(H6_HT, h, 7) == dnTick and GetUnitAbilityLevel(u, 'A0NA') >= lv then
        return
    endif
    if GetUnitAbilityLevel(u, 'A0NA') == 0 then
        call UnitAddAbility(u, 'A0NA')
        call UnitAddAbility(u, 'A0NB')
        call GroupAddUnit(dnBuf, u)
    endif
    if GetUnitAbilityLevel(u, 'A0NA') != lv then
        call SetUnitAbilityLevel(u, 'A0NA', lv)
        call SetUnitAbilityLevel(u, 'A0NB', lv)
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
    if d > 40 then
        set d = 40
    endif
    if GetUnitAbilityLevel(c, 'A0NC') == 0 then
        call UnitAddAbility(c, 'A0NC')
    endif
    if GetUnitAbilityLevel(c, 'A0NC') != d then
        call SetUnitAbilityLevel(c, 'A0NC', d)
    endif
endfunction

function DN2_Tick takes nothing returns nothing
    local integer i = 0
    local integer lq
    local integer lw
    local integer le
    local integer cnt
    local integer k
    local real bonus
    local real term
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
            set le = GetUnitAbilityLevel(c, 'A0N3')
            // Q: raise the dead
            if lq > 0 then
                set dnRaise[i] = dnRaise[i] + 0.5
                if dnRaise[i] >= 5.0 then
                    if DN2_Raise(c, lq) > 0 then
                        set dnRaise[i] = 0.0
                    else
                        set dnRaise[i] = 5.0
                    endif
                endif
            endif
            // W and E: look at the undead around him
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
                            call DN2_Buff(u, le)
                        endif
                    endif
                endloop
                call DestroyGroup(g)
                set g = null
                if lw > 0 then
                    // first undead gives (1 + level), each further one 10% less than the one before
                    set bonus = 0.0
                    set term = 1.0 + lw
                    set k = 0
                    loop
                        exitwhen k >= cnt
                        set bonus = bonus + term
                        set term = term * 0.9
                        set k = k + 1
                    endloop
                    call DN2_SetDamage(c, R2I(bonus + 0.5))
                endif
            endif
        endif
        set i = i + 1
    endloop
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
            set take = life * 0.5
        else
            set take = life * 0.1
        endif
        call UnitDamageTarget(c, t, take, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
        set take = RMaxBJ(0.0, life - RMaxBJ(0.0, GetWidgetLife(t)))
        if GetWidgetLife(c) > 0.405 then
            call SetWidgetLife(c, RMinBJ(GetUnitState(c, UNIT_STATE_MAX_LIFE), GetWidgetLife(c) + take))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", t, "origin"))
    endif
    call TriggerSleepAction(0.5)
    call DestroyLightning(l)
    set c = null
    set t = null
    set l = null
endfunction

function DN2_Init takes nothing returns nothing
    set dnBuf = CreateGroup()
    call TimerStart(CreateTimer(), 0.5, true, function DN2_Tick)
endfunction

