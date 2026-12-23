//===========================================================================
//  Zarah'Shar (zarahshar.py): Undying Plague / Blight of the Scourge, the poison, the Risen Ghouls, the spells,
//  the trial of Sire Denathrius, the Sinstones of Revendreth
//  Hashtable ZR_HT, by unit handle:
//    any unit   0-2 attack poison (dps real, seconds real, source), 3-5 spell poison (same), 6 poison effect,
//               7 Plague Bolt caster, 8 Plague Bolt burst damage, 9 Plague Bolt half-seconds left,
//               15 max life added by the Blight
//    Zarah'Shar 10 own undead nearby, 11 Undying cooldown (half-seconds), 12 Undying invulnerable (half-seconds),
//               13 Plague of Undeath half-seconds left, 14 max life added by it, 20 state (0 none / 1 trial / 2 done /
//               3 waiting for him to rise / 4 ceremony / 5 ceremony when he rises), 21 Denathrius, 22 ceremony
//               seconds, 23 fight seconds, 24 lines said (bits), 25 reply countdown, 26 reply tier, 27 morph done,
//               28 Undying aura effect
//    Denathrius 50 Zarah'Shar, 51 tier, 53 Feeding Time effect, 54 Feeding Time
//    bearer     40-42 stats given, 43 armor given
//===========================================================================
@DATA@
function ZR_IsZs takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function ZR_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u)
endfunction

// his army: undead units of the player that are not heroes or buildings
function ZR_IsArmy takes unit u returns boolean
    return IsUnitRace(u, RACE_UNDEAD) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function ZR_Dummy takes player p, real x, real y, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function ZR_Stun takes player p, unit u, integer lv returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(ZR_Dummy(p, GetUnitX(u), GetUnitY(u), '@STUN@', lv), "thunderbolt", u)
    endif
endfunction

// spell damage of this script (the damage handler must not take it for an attack); keeps an outer busy flag
function ZR_Dmg takes unit s, unit u, real amt, boolean magic returns nothing
    local boolean b = ZR_Busy
    set ZR_Busy = true
    if magic then
        call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    else
        call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set ZR_Busy = b
endfunction

function ZR_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function ZR_Float takes unit u, string s, integer r, integer g, integer b returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.020)
    call SetTextTagPosUnit(t, u, 60.0)
    call SetTextTagColor(t, r, g, b, 255)
    call SetTextTagVelocity(t, 0.0, 0.012)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 4.0)
    call SetTextTagFadepoint(t, 3.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

// Denathrius speaks crimson, Zarah'Shar plague green: chat to everyone and floating text over the speaker
function ZR_SayD takes unit u, string s returns nothing
    call Msg("|cffd02040Sire Denathrius:|r \"" + s + "\"")
    call ZR_Float(u, s, 208, 32, 64)
endfunction

function ZR_SayZ takes unit u, string s returns nothing
    call Msg("|cff80ff60Zarah'Shar:|r \"" + s + "\"")
    call ZR_Float(u, s, 128, 255, 96)
endfunction

// a hidden armor bonus (AId1 based, 2 levels) of exactly v, kept in hashtable key slot
function ZR_SetArmor takes unit u, integer ab, integer slot, integer v returns nothing
    local integer k = GetHandleId(u)
    local ability a
    if v <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
        call RemoveSavedInteger(ZR_HT, k, slot)
        return
    endif
    if GetUnitAbilityLevel(u, ab) == 0 then
        call UnitAddAbility(u, ab)
        call UnitMakeAbilityPermanent(u, true, ab)
        call SaveInteger(ZR_HT, k, slot, -1)
    endif
    if LoadInteger(ZR_HT, k, slot) != v then
        set a = BlzGetUnitAbility(u, ab)
        call BlzSetAbilityIntegerLevelField(a, ABILITY_ILF_DEFENSE_BONUS_IDEF, 0, v)
        call BlzSetAbilityIntegerLevelField(a, ABILITY_ILF_DEFENSE_BONUS_IDEF, 1, v)
        call SetUnitAbilityLevel(u, ab, 2)
        call SetUnitAbilityLevel(u, ab, 1)
        call SaveInteger(ZR_HT, k, slot, v)
        set a = null
    endif
endfunction

function ZR_Pull takes nothing returns nothing
    call GroupAddUnit(ZR_Dst, GetEnumUnit())
endfunction

// ForGroup, not FirstOfGroup, over long-lived groups (removed units stop a FirstOfGroup loop: vw_code.j)
function ZR_Back takes group src, group dst returns nothing
    set ZR_Dst = dst
    call ForGroup(src, function ZR_Pull)
    call GroupClear(src)
endfunction

function ZR_Purge takes group g returns nothing
    call GroupClear(ZR_Swap)
    call ZR_Back(g, ZR_Swap)
    call ZR_Back(ZR_Swap, g)
endfunction

//---------------------------------------------------------------- the poison
function ZR_PoisonFx takes unit v returns nothing
    local effect f
    if LoadEffectHandle(ZR_HT, GetHandleId(v), 6) == null then
        set f = AddSpecialEffectTarget("@POISONFX@", v, "chest")
        call BlzSetSpecialEffectColor(f, 120, 255, 90)
        call SaveEffectHandle(ZR_HT, GetHandleId(v), 6, f)
        set f = null
    endif
    if not IsUnitInGroup(v, ZR_Pois) then
        call GroupAddUnit(ZR_Pois, v)
    endif
endfunction

// slot 0: attack poison, slot 1: spell poison; in each slot the bigger damage per second wins and refreshes
function ZR_Poison takes unit s, unit v, real dps, real dur, integer slot returns nothing
    local integer k = GetHandleId(v)
    local integer b = slot * 3
    if dps <= 0.0 or s == null or GetWidgetLife(v) <= 0.405 or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        return
    endif
    if LoadReal(ZR_HT, k, b + 1) <= 0.0 or dps >= LoadReal(ZR_HT, k, b) then
        call SaveReal(ZR_HT, k, b, dps)
        call SaveReal(ZR_HT, k, b + 1, dur)
        call SaveUnitHandle(ZR_HT, k, b + 2, s)
    endif
    call ZR_PoisonFx(v)
endfunction

function ZR_PoisonClear takes unit v returns nothing
    local integer k = GetHandleId(v)
    local integer i = 0
    local effect f = LoadEffectHandle(ZR_HT, k, 6)
    if f != null then
        call DestroyEffect(f)
        set f = null
    endif
    loop
        exitwhen i > 9
        call RemoveSavedReal(ZR_HT, k, i)
        call RemoveSavedInteger(ZR_HT, k, i)
        call RemoveSavedHandle(ZR_HT, k, i)
        set i = i + 1
    endloop
endfunction

// every half second
function ZR_PoisonTick takes nothing returns nothing
    local unit u
    local unit s
    local integer k
    local integer b
    local real t
    local boolean on
    local boolean busy
    call ZR_Purge(ZR_Pois)
    call GroupClear(ZR_Keep2)
    loop
        set u = FirstOfGroup(ZR_Pois)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Pois, u)
        set k = GetHandleId(u)
        if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
            call ZR_PoisonClear(u)
        else
            set on = false
            set b = 0
            loop
                exitwhen b > 3
                set t = LoadReal(ZR_HT, k, b + 1)
                if t > 0.0 then
                    set s = LoadUnitHandle(ZR_HT, k, b + 2)
                    call SaveReal(ZR_HT, k, b + 1, t - 0.5)
                    if s != null and GetUnitTypeId(s) != 0 then
                        set busy = ZR_Busy
                        set ZR_Busy = true
                        call UnitDamageTarget(s, u, LoadReal(ZR_HT, k, b) * 0.5, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_POISON, WEAPON_TYPE_WHOKNOWS)
                        set ZR_Busy = busy
                    endif
                    if t > 0.5 then
                        set on = true
                    endif
                endif
                set b = b + 3
            endloop
            if LoadInteger(ZR_HT, k, 9) > 0 then
                call SaveInteger(ZR_HT, k, 9, LoadInteger(ZR_HT, k, 9) - 1)
                if LoadInteger(ZR_HT, k, 9) > 0 then
                    set on = true
                endif
            endif
            if on and GetWidgetLife(u) > 0.405 then
                call GroupAddUnit(ZR_Keep2, u)
            else
                call ZR_PoisonClear(u)
            endif
        endif
    endloop
    call ZR_Back(ZR_Keep2, ZR_Pois)
    set u = null
    set s = null
endfunction

//---------------------------------------------------------------- the Risen Ghouls
function ZR_Life takes integer pid returns real
    if ZR_Und[pid] then
        return @GHOUL_LIFE_UN@
    endif
    return @GHOUL_LIFE@
endfunction

function ZR_Cap takes integer pid returns integer
    if ZR_Und[pid] then
        return @GHOUL_CAP_UN@ + ZR_WCap[pid]
    endif
    return @GHOUL_CAP@ + ZR_WCap[pid]
endfunction

function ZR_Raise takes integer pid, real x, real y, real life returns nothing
    local unit g = CreateUnit(Player(pid), '@GHOUL@', x, y, GetRandomReal(0.0, 360.0))
    call UnitApplyTimedLife(g, 'BTLF', life)
    call SetUnitAnimation(g, "birth")
    call QueueUnitAnimation(g, "stand")
    call ZR_Fx("@ANIMATE@", x, y, 0.8, 140, 255, 120)
    call ZR_Fx("@RAISE@", x, y, 0.8, 140, 255, 120)
    call GroupAddUnit(ZR_Ghouls, g)
    set ZR_GCount[pid] = ZR_GCount[pid] + 1
    set g = null
endfunction

// organic enemies only: no heroes, buildings, machines, summons, illusions or units of this script
function ZR_Risable takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitIllusion(u) and id != '@GHOUL@' and id != '@BOSS@' and id != '@SKEL@' and id != '@DUMMY@' and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function ZR_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local unit kk = GetKillingUnit()
    local integer k = GetHandleId(u)
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local unit c = LoadUnitHandle(ZR_HT, k, 7)
    local boolean risen = false
    local boolean ok = ZR_Risable(u)
    local integer pid
    local integer i
    local real dmg
    local unit h
    local unit w
    local group g
    // Plague Bolt: it bursts and rises
    if c != null and LoadInteger(ZR_HT, k, 9) > 0 and GetUnitTypeId(c) != 0 then
        set pid = GetPlayerId(GetOwningPlayer(c))
        set dmg = LoadReal(ZR_HT, k, 8)
        call ZR_Fx("@ACID@", x, y, 1.6, 120, 255, 90)
        call ZR_Fx("@GORE@", x, y, 1.0, 120, 255, 90)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, @Q_BURST_R@, null)
        loop
            set w = FirstOfGroup(g)
            exitwhen w == null
            call GroupRemoveUnit(g, w)
            if w != u and ZR_Ok(w, GetOwningPlayer(c)) then
                call ZR_Dmg(c, w, dmg, true)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
        if pid <= 11 and ok and IsUnitEnemy(u, Player(pid)) then
            call ZR_Raise(pid, x, y, ZR_Life(pid))
            set risen = true
        endif
    endif
    call ZR_PoisonClear(u)
    if ok and not risen then
        // Plague of Undeath: every enemy dying near him rises, no limit
        set i = 0
        loop
            exitwhen i > 11 or risen
            set h = ZR_HeroOf[i]
            if h != null and GetWidgetLife(h) > 0.405 and LoadInteger(ZR_HT, GetHandleId(h), 13) > 0 and IsUnitEnemy(u, Player(i)) and IsUnitInRangeXY(h, x, y, @R_RISE@) then
                call ZR_Raise(i, x, y, ZR_Life(i))
                set risen = true
            endif
            set i = i + 1
        endloop
        // Blight of the Scourge: killed by his undead near him, up to the limit
        if not risen and kk != null then
            set pid = GetPlayerId(GetOwningPlayer(kk))
            if pid <= 11 and ZR_Lead[pid] and IsUnitRace(kk, RACE_UNDEAD) and IsUnitEnemy(u, Player(pid)) then
                set h = ZR_HeroOf[pid]
                if h != null and GetWidgetLife(h) > 0.405 and IsUnitInRangeXY(h, x, y, @GHOUL_R@) and ZR_GCount[pid] < ZR_Cap(pid) then
                    call ZR_Raise(pid, x, y, ZR_Life(pid))
                endif
            endif
        endif
    endif
    if not IsUnitType(u, UNIT_TYPE_HERO) and GetUnitTypeId(u) != '@BOSS@' then
        call FlushChildHashtable(ZR_HT, k)
    endif
    set u = null
    set kk = null
    set c = null
    set h = null
endfunction

//---------------------------------------------------------------- damage
// attacks (damage type normal) poison; his army and he take less; Plagued Flesh; Denathrius cleaves and feeds
function ZR_OnDamage takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local boolean atk = BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not ZR_Busy and s != null
    local integer vid = GetPlayerId(GetOwningPlayer(v))
    local real m = 1.0
    local real part
    local player p
    local integer pid
    local integer lv
    local integer n
    local boolean busy
    local unit u
    if d <= 0.0 then
        set s = null
        set v = null
        return
    endif
    // what Zarah'Shar and his army take
    if vid <= 11 and IsUnitRace(v, RACE_UNDEAD) and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        if ZR_IsZs(v) then
            set n = LoadInteger(ZR_HT, GetHandleId(v), 10)
            if GetUnitTypeId(v) == '@ALT@' then
                set n = IMinBJ(n, @MINION_CAP_UN@)
            else
                set n = IMinBJ(n, @MINION_CAP@)
            endif
            set m = 1.0 - n * 0.01
            set lv = GetUnitAbilityLevel(v, '@E@')
            if lv > 0 then
                set m = m * (1.0 - ZR_EDr[lv])
                if atk and IsUnitEnemy(s, GetOwningPlayer(v)) and IsUnitType(s, UNIT_TYPE_MELEE_ATTACKER) then
                    call ZR_Poison(v, s, ZR_EThorn[lv] + SS_Bonus(v, 0.1), @E_TIME@, 1)
                endif
            endif
        elseif ZR_Lead[vid] and not IsUnitType(v, UNIT_TYPE_HERO) then
            if ZR_Und[vid] then
                set m = 1.0 - @ARMY_DR_UN@
            else
                set m = 1.0 - @ARMY_DR@
            endif
        endif
    endif
    set d = d * m
    if atk then
        set p = GetOwningPlayer(s)
        set pid = GetPlayerId(p)
        if IsUnitEnemy(v, p) and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
            if GetUnitTypeId(s) == '@BOSS@' then
                // Ravage: cleave
                set busy = ZR_Busy
                set ZR_Busy = true
                call GroupEnumUnitsInRange(ZR_Enum, GetUnitX(v), GetUnitY(v), 250.0, null)
                loop
                    set u = FirstOfGroup(ZR_Enum)
                    exitwhen u == null
                    call GroupRemoveUnit(ZR_Enum, u)
                    if u != v and ZR_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) then
                        call UnitDamageTarget(s, u, d * @BOSS_CLEAVE@, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                        call DestroyEffect(AddSpecialEffectTarget("@CLEAVEFX@", u, "chest"))
                    endif
                endloop
                set ZR_Busy = busy
                // Feeding Time: life steal
                if LoadBoolean(ZR_HT, GetHandleId(s), 54) and GetWidgetLife(s) > 0.405 then
                    call SetWidgetLife(s, GetWidgetLife(s) + d * @BOSS_FEED@)
                endif
            elseif pid <= 11 and IsUnitRace(s, RACE_UNDEAD) and not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
                if ZR_IsZs(s) then
                    call ZR_Poison(s, v, @PLAGUE_BASE@ + SS_Bonus(s, @PLAGUE_STR@), @PLAGUE_TIME@, 0)
                endif
                set part = ZR_WPoison[pid]
                if ZR_Lead[pid] then
                    if ZR_Und[pid] then
                        set part = part + @ARMY_POISON_UN@
                    else
                        set part = part + @ARMY_POISON@
                    endif
                endif
                if part > 0.0 then
                    call ZR_Poison(s, v, d * part / @POISON_TIME@, @POISON_TIME@, 0)
                endif
            endif
        endif
    endif
    if m != 1.0 then
        call BlzSetEventDamage(d)
    endif
    set s = null
    set v = null
    set u = null
endfunction

// the Undying: once every 120 s a killing blow leaves him at 1 life, invulnerable, healed
function ZR_OnDamaged takes nothing returns nothing
    local unit v = GetTriggerUnit()
    local integer k = GetHandleId(v)
    if GetUnitTypeId(v) == '@ALT@' and GetWidgetLife(v) > 0.405 and GetEventDamage() >= GetWidgetLife(v) - 0.405 and LoadInteger(ZR_HT, k, 11) <= 0 then
        call BlzSetEventDamage(0.0)
        call SetWidgetLife(v, 1.0 + GetUnitState(v, UNIT_STATE_MAX_LIFE) * @CHEAT_HEAL@)
        call SetUnitInvulnerable(v, true)
        call SaveInteger(ZR_HT, k, 12, @CHEAT_INV@)
        call SaveInteger(ZR_HT, k, 11, @CHEAT_CD@)
        call DestroyEffect(AddSpecialEffectTarget("@PACT@", v, "origin"))
        call ZR_Fx("@DARK@", GetUnitX(v), GetUnitY(v), 1.4, 140, 255, 120)
        call ZR_Float(v, "Undying!", 128, 255, 96)
    endif
    set v = null
endfunction

//---------------------------------------------------------------- moving things (every 0.03 s)
// kinds: 1 Night Hunter (Denathrius drags Zarah'Shar in), 2 Hand of Destruction (lands 1 s after its mark)
function ZR_New takes integer kind, unit u, unit v, effect f, real x, real y, integer t returns integer
    local integer i = ZR_N
    if i >= 100 then
        return -1
    endif
    set ZR_N = ZR_N + 1
    set ZR_PK[i] = kind
    set ZR_PU[i] = u
    set ZR_PV[i] = v
    set ZR_PF[i] = f
    set ZR_PX[i] = x
    set ZR_PY[i] = y
    set ZR_PT[i] = 0.0
    set ZR_PL[i] = t
    set ZR_PN[i] = 0
    return i
endfunction

function ZR_Del takes integer i returns nothing
    local integer j = ZR_N - 1
    if i != j then
        set ZR_PK[i] = ZR_PK[j]
        set ZR_PU[i] = ZR_PU[j]
        set ZR_PV[i] = ZR_PV[j]
        set ZR_PF[i] = ZR_PF[j]
        set ZR_PX[i] = ZR_PX[j]
        set ZR_PY[i] = ZR_PY[j]
        set ZR_PT[i] = ZR_PT[j]
        set ZR_PL[i] = ZR_PL[j]
        set ZR_PN[i] = ZR_PN[j]
    endif
    set ZR_PU[j] = null
    set ZR_PV[j] = null
    set ZR_PF[j] = null
    set ZR_N = j
endfunction

// Night Hunter arrives: a burst of blood around Denathrius, Zarah'Shar stunned
function ZR_Hunt takes unit e, unit h, integer t returns nothing
    local player p = Player(PLAYER_NEUTRAL_AGGRESSIVE)
    local unit u
    call ZR_Fx("@GORE@", GetUnitX(h), GetUnitY(h), 1.4, 255, 60, 60)
    call ZR_Fx("@VAMP@", GetUnitX(e), GetUnitY(e), 1.6, 255, 60, 60)
    call GroupEnumUnitsInRange(ZR_Enum, GetUnitX(e), GetUnitY(e), 300.0, null)
    loop
        set u = FirstOfGroup(ZR_Enum)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Enum, u)
        if ZR_Ok(u, p) then
            call ZR_Dmg(e, u, ZR_THunt[t], true)
        endif
    endloop
    call ZR_Stun(p, h, 4)
endfunction

function ZR_Hand takes unit e, real x, real y, integer t returns nothing
    local player p = Player(PLAYER_NEUTRAL_AGGRESSIVE)
    local unit u
    if GetUnitTypeId(e) == 0 or GetWidgetLife(e) <= 0.405 then
        return
    endif
    call ZR_Fx("@STOMP@", x, y, 2.0, 255, 60, 60)
    call ZR_Fx("@DOOM@", x, y, 1.2, 255, 60, 60)
    call TerrainDeformCrater(x, y, 300.0, 50.0, 400, false)
    call GroupEnumUnitsInRange(ZR_Enum, x, y, 400.0, null)
    loop
        set u = FirstOfGroup(ZR_Enum)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Enum, u)
        if ZR_Ok(u, p) then
            call ZR_Dmg(e, u, ZR_THand[t], false)
            call ZR_Stun(p, u, 5)
        endif
    endloop
endfunction

function ZR_Fast takes nothing returns nothing
    local integer i = 0
    local boolean done
    local unit u
    local unit v
    local real dx
    local real dy
    local real d
    local real st
    loop
        exitwhen i >= ZR_N
        set ZR_PT[i] = ZR_PT[i] + 0.03
        set done = false
        set u = ZR_PU[i]
        set v = ZR_PV[i]
        if ZR_PK[i] == 1 then
            if GetUnitTypeId(u) == 0 or GetUnitTypeId(v) == 0 or GetWidgetLife(u) <= 0.405 or GetWidgetLife(v) <= 0.405 or ZR_PT[i] > 2.5 then
                set done = true
            else
                set dx = GetUnitX(u) - GetUnitX(v)
                set dy = GetUnitY(u) - GetUnitY(v)
                set d = SquareRoot(dx * dx + dy * dy)
                if d <= 150.0 then
                    call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
                    call ZR_Hunt(u, v, ZR_PL[i])
                    set done = true
                else
                    set st = RMinBJ(28.0, d - 140.0)
                    call SetUnitX(v, GetUnitX(v) + dx / d * st)
                    call SetUnitY(v, GetUnitY(v) + dy / d * st)
                    set ZR_PN[i] = ZR_PN[i] + 1
                    if ModuloInteger(ZR_PN[i], 5) == 0 then
                        call ZR_Fx("@DUST@", GetUnitX(v), GetUnitY(v), 0.7, 255, 80, 80)
                    endif
                endif
            endif
        elseif ZR_PK[i] == 2 then
            if ZR_PT[i] >= 1.0 then
                call DestroyEffect(ZR_PF[i])
                call ZR_Hand(u, ZR_PX[i], ZR_PY[i], ZR_PL[i])
                set done = true
            endif
        else
            set done = true
        endif
        if done then
            call ZR_Del(i)
        else
            set i = i + 1
        endif
    endloop
    set u = null
    set v = null
endfunction

//---------------------------------------------------------------- the spells
function ZR_CastQ takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, '@Q@')
    local real hit
    local integer k
    if v == null or lv <= 0 then
        set c = null
        set v = null
        return
    endif
    set hit = ZR_QHit[lv] + SS_Bonus(c, 0.6)
    set k = GetHandleId(v)
    // the mark first: a bolt that kills bursts too
    call SaveUnitHandle(ZR_HT, k, 7, c)
    call SaveReal(ZR_HT, k, 8, hit * 0.5)
    call SaveInteger(ZR_HT, k, 9, R2I(@Q_TIME@ * 2.0))
    call ZR_PoisonFx(v)
    call DestroyEffect(AddSpecialEffectTarget("@COIL@", v, "chest"))
    call ZR_Dmg(c, v, hit, true)
    if GetWidgetLife(v) > 0.405 then
        call ZR_Poison(c, v, (ZR_QPoison[lv] + SS_Bonus(c, 0.4)) / @Q_TIME@, @Q_TIME@, 1)
        call IssueTargetOrder(ZR_Dummy(GetOwningPlayer(c), GetUnitX(v), GetUnitY(v), '@SLOW@', 1), "slow", v)
    endif
    set c = null
    set v = null
endfunction

function ZR_CastW takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer pid = GetPlayerId(p)
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real dmg = ZR_WDmg[lv] + SS_Bonus(c, 1.0)
    local integer n = 0
    local real a
    local unit u
    call ZR_Fx("@DARK@", x, y, 1.5, 140, 255, 120)
    call ZR_Fx("@DUST@", x, y, 1.6, 140, 255, 120)
    call GroupEnumUnitsInRange(ZR_Enum, x, y, @W_R@, null)
    loop
        set u = FirstOfGroup(ZR_Enum)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Enum, u)
        if ZR_Ok(u, p) then
            call DestroyEffect(AddSpecialEffectTarget("@IMPALE@", u, "origin"))
            call ZR_Dmg(c, u, dmg, false)
            call ZR_Stun(p, u, lv)
        endif
    endloop
    if pid <= 11 then
        loop
            exitwhen n >= ZR_WGhouls[lv]
            set a = n * 6.2832 / ZR_WGhouls[lv]
            call ZR_Raise(pid, x + 110.0 * Cos(a), y + 110.0 * Sin(a), @W_LIFE@)
            set n = n + 1
        endloop
    endif
    set c = null
endfunction

function ZR_CastR takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer k = GetHandleId(c)
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real dmg = @R_DMG@ + SS_Bonus(c, 2.0)
    local real pd = @R_POISON@ + SS_Bonus(c, 0.3)
    local integer add
    local unit u
    call ZR_Fx("@HOWL@", x, y, 1.6, 120, 255, 90)
    call ZR_Fx("@DND@", x, y, 1.5, 120, 255, 90)
    call ZR_Fx("@NOVA@", x, y, 1.8, 120, 255, 90)
    call GroupEnumUnitsInRange(ZR_Enum, x, y, @R_RAD@, null)
    loop
        set u = FirstOfGroup(ZR_Enum)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Enum, u)
        if ZR_Ok(u, p) then
            call ZR_Dmg(c, u, dmg, true)
            if GetWidgetLife(u) > 0.405 then
                call ZR_Poison(c, u, pd, @R_PTIME@, 1)
                call IssueTargetOrder(ZR_Dummy(p, GetUnitX(u), GetUnitY(u), '@SLOW@', 2), "slow", u)
            endif
        endif
    endloop
    // more life for 15 s
    if LoadInteger(ZR_HT, k, 13) <= 0 then
        set add = R2I(BlzGetUnitMaxHP(c) * @R_HP@)
        call BlzSetUnitMaxHP(c, BlzGetUnitMaxHP(c) + add)
        call SetWidgetLife(c, GetWidgetLife(c) + add)
        call SaveInteger(ZR_HT, k, 14, add)
    endif
    call SaveInteger(ZR_HT, k, 13, @R_HALF@)
    call DestroyEffect(AddSpecialEffectTarget("@PACT@", c, "origin"))
    // his undead nearby: heal and unholy frenzy
    call GroupEnumUnitsInRange(ZR_Enum, x, y, @R_ARMY@, null)
    loop
        set u = FirstOfGroup(ZR_Enum)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Enum, u)
        if u != c and GetOwningPlayer(u) == p and IsUnitRace(u, RACE_UNDEAD) and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call SetWidgetLife(u, GetWidgetLife(u) + GetUnitState(u, UNIT_STATE_MAX_LIFE) * @R_HEAL@)
            call IssueTargetOrder(ZR_Dummy(p, GetUnitX(u), GetUnitY(u), '@FRENZY@', 1), "bloodlust", u)
        endif
    endloop
    set c = null
endfunction

function ZR_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == '@Q@' then
        call ZR_CastQ()
    elseif id == '@W@' then
        call ZR_CastW()
    elseif id == '@R@' then
        call ZR_CastR()
    endif
endfunction

//---------------------------------------------------------------- the Sinstones of Revendreth
function ZR_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(ZR_HT, id, 40)
    local integer da = a - LoadInteger(ZR_HT, id, 41)
    local integer dn = n - LoadInteger(ZR_HT, id, 42)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(ZR_HT, id, 40, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(ZR_HT, id, 41, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(ZR_HT, id, 42, n)
    endif
endfunction

function ZR_Bearer takes unit u returns boolean
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real arm = 0.0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, ZR_IId[i]) and pid <= 11 then
            set any = true
            set arm = arm + ZR_IArm[i] * food
            set st = st + ZR_IStr[i] * food
            set al = al + ZR_IAll[i] * food
            set ZR_WHp[pid] = RMaxBJ(ZR_WHp[pid], ZR_IHp[i])
            set ZR_WPoison[pid] = RMaxBJ(ZR_WPoison[pid], ZR_IPoison[i])
            set ZR_WCap[pid] = IMaxBJ(ZR_WCap[pid], ZR_ICap[i])
        endif
        set i = i + 1
    endloop
    if GetWidgetLife(u) > 0.405 or any then
        call ZR_SetArmor(u, '@BEARARM@', 43, R2I(arm))
        call ZR_Stats(u, R2I(st + al), R2I(al), R2I(al))
    endif
    return any
endfunction

// the max life of the player's undead units (not heroes): Blight of the Scourge + the best Sinstone
function ZR_Sweep takes integer pid returns nothing
    local unit u
    local real pct = ZR_WHp[pid]
    local integer k
    local integer old
    local integer want
    local integer base
    local real f
    if ZR_Lead[pid] then
        if ZR_Und[pid] then
            set pct = pct + @ARMY_HP_UN@
        else
            set pct = pct + @ARMY_HP@
        endif
    endif
    call GroupEnumUnitsOfPlayer(ZR_Enum, Player(pid), null)
    loop
        set u = FirstOfGroup(ZR_Enum)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Enum, u)
        if ZR_IsArmy(u) then
            set k = GetHandleId(u)
            set old = LoadInteger(ZR_HT, k, 15)
            set base = BlzGetUnitMaxHP(u) - old
            set want = R2I(base * pct)
            if want != old and base > 0 then
                set f = GetWidgetLife(u) / I2R(BlzGetUnitMaxHP(u))
                call BlzSetUnitMaxHP(u, base + want)
                call SetWidgetLife(u, RMaxBJ(1.0, f * I2R(base + want)))
                call SaveInteger(ZR_HT, k, 15, want)
            endif
        endif
    endloop
endfunction

//---------------------------------------------------------------- the trial of Sire Denathrius
// Grave Call: three skeletons
function ZR_Skel takes unit e, unit h, integer t returns nothing
    local integer n = 0
    local unit w
    local real a
    if ZR_TSHp[t] <= 0 then
        return
    endif
    loop
        exitwhen n >= 3
        set a = GetUnitFacing(e) * bj_DEGTORAD + (n - 1) * 1.0
        set w = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@SKEL@', GetUnitX(e) + 180.0 * Cos(a), GetUnitY(e) + 180.0 * Sin(a), GetUnitFacing(e))
        call BlzSetUnitMaxHP(w, ZR_TSHp[t])
        call SetUnitState(w, UNIT_STATE_LIFE, I2R(ZR_TSHp[t]))
        call BlzSetUnitBaseDamage(w, ZR_TSDmg[t], 0)
        call UnitApplyTimedLife(w, 'BTLF', 40.0)
        call RemoveGuardPosition(w)
        call ZR_Fx("@RAISE@", GetUnitX(w), GetUnitY(w), 1.0, 255, 80, 80)
        call IssueTargetOrder(w, "attack", h)
        set n = n + 1
    endloop
    set w = null
endfunction

function ZR_Start takes unit h, boolean again returns nothing
    local player p = GetOwningPlayer(h)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer t = 0
    local integer i = 0
    local integer k = GetHandleId(h)
    local unit e
    loop
        exitwhen i >= @NT@
        if food >= ZR_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, ZR_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(ZR_THp[t]))
    call BlzSetUnitBaseDamage(e, ZR_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, ZR_TDmax[t] - ZR_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, ZR_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(ZR_TArm[t]))
    call SaveUnitHandle(ZR_HT, GetHandleId(e), 50, h)
    call SaveInteger(ZR_HT, GetHandleId(e), 51, t)
    call TriggerRegisterUnitEvent(ZR_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(ZR_HT, k, 20, 1)
    call SaveUnitHandle(ZR_HT, k, 21, e)
    call SaveInteger(ZR_HT, k, 23, 0)
    call SaveInteger(ZR_HT, k, 24, 0)
    call SaveInteger(ZR_HT, k, 25, 2)
    call SaveInteger(ZR_HT, k, 26, t)
    call ZR_Fx("@DARK@", x, y, 1.6, 255, 60, 60)
    call ZR_Fx("@VAMP@", x, y, 1.6, 255, 60, 60)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    call ZR_Skel(e, h, t)
    call Msg("|cffd02040Sire Denathrius|r comes to test " + GetPlayerName(p) + "'s Zarah'Shar (" + I2S(food) + " food).")
    if again then
        call SaveInteger(ZR_HT, k, 26, -1)
        call ZR_SayD(e, "@L_RETURN@")
    else
        call ZR_SayD(e, ZR_LIn[t])
    endif
    set e = null
endfunction

function ZR_BossGone takes unit e returns nothing
    local integer k = GetHandleId(e)
    if LoadEffectHandle(ZR_HT, k, 53) != null then
        call DestroyEffect(LoadEffectHandle(ZR_HT, k, 53))
    endif
    call ZR_PoisonClear(e)
    call FlushChildHashtable(ZR_HT, k)
endfunction

function ZR_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(ZR_HT, GetHandleId(h), 21)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call ZR_SayD(e, "@L_WITHDRAW@")
            call ZR_Fx("@DARK@", GetUnitX(e), GetUnitY(e), 1.6, 255, 60, 60)
            call ZR_BossGone(e)
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(ZR_HT, GetHandleId(h), 21)
    endif
    call SaveInteger(ZR_HT, GetHandleId(h), 20, 3)
    set e = null
endfunction

function ZR_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(ZR_HT, k, 20, 4)
    call SaveInteger(ZR_HT, k, 22, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call ZR_Fx("@ANIMATE@", GetUnitX(h), GetUnitY(h), 2.0, 140, 255, 120)
    call ZR_Fx("@DARK@", GetUnitX(h), GetUnitY(h), 1.8, 140, 255, 120)
    call DestroyEffect(AddSpecialEffectTarget("@PACT@", h, "origin"))
    call ZR_SayZ(h, "@L_ASCEND@")
endfunction

function ZR_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(ZR_HT, k, 50)
    local integer t = LoadInteger(ZR_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call ZR_BossGone(e)
    call CreateItem(ZR_IId[t], x, y)
    call ZR_Fx("@DARK@", x, y, 1.6, 255, 60, 60)
    call PingMinimap(x, y, 4.0)
    call ZR_SayD(e, ZR_LOut[t])
    call Msg("Sire Denathrius leaves the |cffd02040" + ZR_IName[t] + "|r behind.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(ZR_HT, GetHandleId(h), 21)
        if GetWidgetLife(h) > 0.405 then
            call ZR_Ceremony(h)
        else
            call SaveInteger(ZR_HT, GetHandleId(h), 20, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// one second of the fight: Night Hunter, Cleansing Pain, Hand of Destruction, Feeding Time, Grave Call, the lines
function ZR_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer ke = GetHandleId(e)
    local integer t = LoadInteger(ZR_HT, ke, 51)
    local integer s = LoadInteger(ZR_HT, k, 23) + 1
    local integer said = LoadInteger(ZR_HT, k, 24)
    local integer n
    local real pct = GetWidgetLife(e) / GetUnitState(e, UNIT_STATE_MAX_LIFE)
    local player p = Player(PLAYER_NEUTRAL_AGGRESSIVE)
    local effect f
    local unit u
    call SaveInteger(ZR_HT, k, 23, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    set n = LoadInteger(ZR_HT, k, 25)
    if n > 0 then
        set n = n - 1
        call SaveInteger(ZR_HT, k, 25, n)
        if n == 0 then
            if LoadInteger(ZR_HT, k, 26) < 0 then
                call ZR_SayZ(h, "@L_NRETURN@")
            else
                call ZR_SayZ(h, ZR_LRe[LoadInteger(ZR_HT, k, 26)])
            endif
        endif
    endif
    if pct <= 0.75 and ModuloInteger(said, 2) == 0 then
        set said = said + 1
        call ZR_SayD(e, "@L_T75@")
    endif
    if pct <= 0.50 and ModuloInteger(said / 2, 2) == 0 then
        set said = said + 2
        call ZR_SayD(e, "@L_T50@")
        call ZR_SayZ(h, "@L_N50@")
        // Feeding Time: faster attacks, life steal, more skeletons
        call SaveBoolean(ZR_HT, ke, 54, true)
        call BlzSetUnitAttackCooldown(e, ZR_TCd[t] / 1.4, 0)
        call SetUnitScale(e, 1.05, 1.05, 1.05)
        call SaveEffectHandle(ZR_HT, ke, 53, AddSpecialEffectTarget("@VAMP@", e, "origin"))
        call ZR_Skel(e, h, t)
    endif
    if pct <= 0.25 and ModuloInteger(said / 4, 2) == 0 then
        set said = said + 4
        call ZR_SayD(e, "@L_T25@")
    endif
    call SaveInteger(ZR_HT, k, 24, said)
    // Night Hunter: every 10 s, drags Zarah'Shar in
    if ModuloInteger(s, 10) == 4 and IsUnitInRange(e, h, 1200.0) and not IsUnitInRange(e, h, 200.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        call ZR_Float(e, "@L_HUNT@", 208, 32, 64)
        call DestroyEffect(AddSpecialEffectTarget("@MARK@", h, "overhead"))
        call ZR_New(1, e, h, null, 0.0, 0.0, t)
    endif
    // Cleansing Pain: every 8 s, poison on Zarah'Shar and those next to him
    if ModuloInteger(s, 8) == 2 and IsUnitInRange(e, h, 900.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        call ZR_Fx("@ACID@", GetUnitX(h), GetUnitY(h), 1.5, 255, 60, 60)
        call GroupEnumUnitsInRange(ZR_Enum, GetUnitX(h), GetUnitY(h), 250.0, null)
        loop
            set u = FirstOfGroup(ZR_Enum)
            exitwhen u == null
            call GroupRemoveUnit(ZR_Enum, u)
            if ZR_Ok(u, p) then
                call ZR_Poison(e, u, ZR_TPain[t] / 4.0, 4.0, 1)
            endif
        endloop
    endif
    // Hand of Destruction: every 12 s from tier V, lands 1 s after the mark
    if ZR_THand[t] > 0.0 and ModuloInteger(s, 12) == 7 then
        call SetUnitAnimation(e, "spell slam")
        call QueueUnitAnimation(e, "stand ready")
        call ZR_Float(e, "@L_HAND@", 208, 32, 64)
        set f = AddSpecialEffect("@MARK@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, 3.0)
        call BlzSetSpecialEffectColor(f, 255, 40, 40)
        call ZR_New(2, e, null, f, GetUnitX(h), GetUnitY(h), t)
        set f = null
    endif
    set u = null
endfunction

function ZR_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(ZR_HT, k, 20)
    local player p = GetOwningPlayer(h)
    local integer pid = GetPlayerId(p)
    local integer n = 0
    local effect f
    local unit e
    local unit u
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set ZR_Lead[pid] = true
            set ZR_HeroOf[pid] = h
            if GetUnitTypeId(h) == '@ALT@' then
                set ZR_Und[pid] = true
            endif
        endif
        // Undying Plague: his undead units nearby shield him
        call GroupEnumUnitsInRange(ZR_Enum, GetUnitX(h), GetUnitY(h), @MINION_R@, null)
        loop
            set u = FirstOfGroup(ZR_Enum)
            exitwhen u == null
            call GroupRemoveUnit(ZR_Enum, u)
            if GetOwningPlayer(u) == p and ZR_IsArmy(u) then
                set n = n + 1
            endif
        endloop
        call SaveInteger(ZR_HT, k, 10, n)
        if st == 1 then
            set e = LoadUnitHandle(ZR_HT, k, 21)
            if e != null and GetWidgetLife(e) > 0.405 then
                call ZR_Fight(h, e)
            endif
        elseif st == 4 then
            call SaveInteger(ZR_HT, k, 22, LoadInteger(ZR_HT, k, 22) - 1)
            if LoadInteger(ZR_HT, k, 22) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(ZR_HT, k, 20, 2)
                call Msg("|cff80ff60Zarah'Shar|r (" + GetPlayerName(p) + ") rises as |cff80ff60the Undying.|r")
            endif
        elseif st == 5 then
            call ZR_Ceremony(h)
        elseif st == 2 then
            // the morph to the Undying (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(ZR_HT, k, 27) then
                call SaveBoolean(ZR_HT, k, 27, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(p, '@HERO@', 0)
                call ZR_Fx("@ANIMATE@", GetUnitX(h), GetUnitY(h), 1.5, 140, 255, 120)
                set f = AddSpecialEffectTarget("@AURA@", h, "origin")
                call BlzSetSpecialEffectColor(f, 120, 255, 90)
                call SaveEffectHandle(ZR_HT, k, 28, f)
                set f = null
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 then
            call ZR_Start(h, st == 3)
        endif
    elseif st == 1 then
        call ZR_Withdraw(h)
    endif
    set e = null
    set u = null
endfunction

//---------------------------------------------------------------- timers
function ZR_Track takes unit u returns nothing
    if ZR_IsZs(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, ZR_Heroes) then
        call GroupAddUnit(ZR_Heroes, u)
    endif
endfunction

function ZR_OnEnter takes nothing returns nothing
    call ZR_Track(GetTriggerUnit())
endfunction

function ZR_OnSold takes nothing returns nothing
    call ZR_Track(GetSoldUnit())
endfunction

function ZR_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == ZR_IId[i] and not IsUnitInGroup(GetTriggerUnit(), ZR_Bear) then
            call GroupAddUnit(ZR_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

// half a second: Plague of Undeath, the Undying cooldown and invulnerability
function ZR_HalfHero takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer n
    if h == null then
        return
    endif
    set n = LoadInteger(ZR_HT, k, 13)
    if n > 0 then
        set n = n - 1
        call SaveInteger(ZR_HT, k, 13, n)
        if n == 0 then
            call BlzSetUnitMaxHP(h, BlzGetUnitMaxHP(h) - LoadInteger(ZR_HT, k, 14))
            call RemoveSavedInteger(ZR_HT, k, 14)
        endif
    endif
    set n = LoadInteger(ZR_HT, k, 11)
    if n > 0 then
        call SaveInteger(ZR_HT, k, 11, n - 1)
    endif
    set n = LoadInteger(ZR_HT, k, 12)
    if n > 0 then
        set n = n - 1
        call SaveInteger(ZR_HT, k, 12, n)
        if n == 0 and LoadInteger(ZR_HT, k, 20) != 4 then
            call SetUnitInvulnerable(h, false)
        endif
    endif
    set h = null
endfunction

function ZR_Half takes nothing returns nothing
    call ZR_PoisonTick()
    call ForGroup(ZR_Heroes, function ZR_HalfHero)
endfunction

function ZR_Tick takes nothing returns nothing
    local unit u
    local integer i = 0
    local integer pid
    local boolean on
    call ZR_Purge(ZR_Heroes)
    call ZR_Purge(ZR_Bear)
    call ZR_Purge(ZR_Ghouls)
    loop
        exitwhen i > 11
        set ZR_Lead[i] = false
        set ZR_Und[i] = false
        set ZR_HeroOf[i] = null
        set ZR_WHp[i] = 0.0
        set ZR_WPoison[i] = 0.0
        set ZR_WCap[i] = 0
        set ZR_GCount[i] = 0
        set i = i + 1
    endloop
    call GroupClear(ZR_Keep)
    loop
        set u = FirstOfGroup(ZR_Heroes)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Heroes, u)
        if GetUnitTypeId(u) != 0 then
            call GroupAddUnit(ZR_Keep, u)
            call ZR_Hero(u)
        endif
    endloop
    call ZR_Back(ZR_Keep, ZR_Heroes)
    loop
        set u = FirstOfGroup(ZR_Bear)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Bear, u)
        if GetUnitTypeId(u) != 0 then
            if ZR_Bearer(u) then
                call GroupAddUnit(ZR_Keep, u)
            endif
        endif
    endloop
    call ZR_Back(ZR_Keep, ZR_Bear)
    // the Risen Ghouls of every player
    loop
        set u = FirstOfGroup(ZR_Ghouls)
        exitwhen u == null
        call GroupRemoveUnit(ZR_Ghouls, u)
        if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
            call GroupAddUnit(ZR_Keep, u)
            set pid = GetPlayerId(GetOwningPlayer(u))
            if pid <= 11 then
                set ZR_GCount[pid] = ZR_GCount[pid] + 1
            endif
        endif
    endloop
    call ZR_Back(ZR_Keep, ZR_Ghouls)
    set i = 0
    loop
        exitwhen i > 11
        set on = ZR_Lead[i] or ZR_WHp[i] > 0.0
        if on or ZR_WOn[i] then
            call ZR_Sweep(i)
        endif
        set ZR_WOn[i] = on
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set ZR_TestP first
function ZR_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == ZR_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if ZR_TestMode == 1 and LoadInteger(ZR_HT, k, 20) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call ZR_Start(h, false)
        elseif ZR_TestMode == 2 then
            if LoadInteger(ZR_HT, k, 20) == 1 then
                call ZR_Withdraw(h)
            endif
            call ZR_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function ZR_TestTrial takes nothing returns nothing
    set ZR_TestMode = 1
    call ForGroup(ZR_Heroes, function ZR_TestEach)
endfunction

function ZR_TestAscend takes nothing returns nothing
    set ZR_TestMode = 2
    call ForGroup(ZR_Heroes, function ZR_TestEach)
endfunction

function ZR_Init takes nothing returns nothing
    local trigger t
    set ZR_HT = InitHashtable()
    set ZR_Heroes = CreateGroup()
    set ZR_Bear = CreateGroup()
    set ZR_Keep = CreateGroup()
    set ZR_Keep2 = CreateGroup()
    set ZR_Pois = CreateGroup()
    set ZR_Ghouls = CreateGroup()
    set ZR_Enum = CreateGroup()
    set ZR_Swap = CreateGroup()
    call ZR_Data()
    set ZR_TrgDie = CreateTrigger()
    call TriggerAddAction(ZR_TrgDie, function ZR_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function ZR_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function ZR_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function ZR_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function ZR_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function ZR_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function ZR_OnDamage)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function ZR_OnDamaged)
    call TimerStart(CreateTimer(), 1.0, true, function ZR_Tick)
    call TimerStart(CreateTimer(), 0.5, true, function ZR_Half)
    call TimerStart(CreateTimer(), 0.03, true, function ZR_Fast)
    set t = null
endfunction

