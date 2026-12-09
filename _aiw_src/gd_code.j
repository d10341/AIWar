//===========================================================================
//  Gul'dan, warlock of the Shadow Council: hero @HERO@ (Prince Keleseth before; object data and numbers: gd_data.py)
//
//  Q Fel Sacrifice    (A0P1, Channel)  kills one of your units; Gul'dan regains a part of its remaining life as
//                     life and as mana (the base spell gives nothing itself)
//  W Fel Flame        (A0P2, Flame Strike) a green fireball; +@FF_PCT@% damage per allied soldier near Gul'dan
//  E Demonic Pact     (A0P3, passive)      Fel stacks from allied deaths nearby: +damage (@DMG_AB@), +spell
//                     resistance (@RES_AB@); they fade once no ally has died near him for a while
//  R Skull of Gul'dan (A0P4, Channel)      your nearest soldiers become demons by their level
//  Betrayer (@BT_AB@, innate)                allied units / heroes near him: x2 critical strike chance, +30% critical
//                                          damage, doubled against night elves (GD_BetrayK in gd_early.j)
//  Kil'jaeden's trial (MapGen kiljaeden.py): the Fel Prince (KJ_Won[player]) takes @KJ_SK_MORE@ more soldiers with the
//  Skull and its demons live @KJ_SK_DUR2@ s (GD_SkDur); the Sigil of Kil'jaeden (@KJ_TROPHY@) carried: Fel Flame +@KJ_FF@
//  Computer players use Q and R through GD_AI; W stays in the AI Commander table (CH_Data, "flamestrike").
//
//  GD_HT, key = hero handle: 0 Fel stacks, 1 time of the last allied death near him, 2 life of the Fel Sacrifice
//  victim when the cast began, 3 time a stack last faded
//===========================================================================
@DATA@
function GD_Fix takes unit u, integer ab, integer lv returns nothing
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

function GD_Z takes real x, real y returns real
    call MoveLocation(GD_Loc, x, y)
    return GetLocationZ(GD_Loc)
endfunction

function GD_Text takes unit u, string s returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.022)
    call SetTextTagPos(t, GetUnitX(u), GetUnitY(u), 90.0)
    call SetTextTagColor(t, 120, 255, 60, 255)
    call SetTextTagVelocity(t, 0.0, 0.04)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 2.0)
    call SetTextTagFadepoint(t, 1.2)
    set t = null
endfunction

// an allied soldier of player p (p's own units too): alive, not a hero, not a building, not a dummy
function GD_Troop takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// a soldier the Skull may take: p's own, not a summon, worker, machine or illusion
function GD_Offer takes unit u, player p returns boolean
    return GetOwningPlayer(u) == p and GD_Troop(u, p) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_PEON) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitIllusion(u)
endfunction

//---------------------------------------------------------------- E Demonic Pact
function GD_PactSet takes unit h, integer n returns nothing
    call SaveInteger(GD_HT, GetHandleId(h), 0, n)
    call GD_Fix(h, '@DMG_AB@', n)
    call GD_Fix(h, '@RES_AB@', n)
endfunction

function GD_OnDeath takes nothing returns nothing
    local unit d = GetTriggerUnit()
    local unit h
    local integer i = 0
    local integer n
    local integer s
    local integer lv
    local integer k
    local real dx
    local real dy
    if IsUnitInGroup(d, GD_G) then
        call GD_PactSet(d, 0)
    endif
    if IsUnitType(d, UNIT_TYPE_HERO) or IsUnitType(d, UNIT_TYPE_STRUCTURE) or GetUnitAbilityLevel(d, 'Aloc') > 0 or IsUnitIllusion(d) then
        set d = null
        return
    endif
    set n = BlzGroupGetSize(GD_G)
    loop
        exitwhen i >= n
        set h = BlzGroupUnitAt(GD_G, i)
        if h != null and GetWidgetLife(h) > 0.405 and IsUnitAlly(d, GetOwningPlayer(h)) then
            set lv = GetUnitAbilityLevel(h, 'A0P3')
            set dx = GetUnitX(d) - GetUnitX(h)
            set dy = GetUnitY(d) - GetUnitY(h)
            if lv > 0 and dx * dx + dy * dy <= @DP_R@ * @DP_R@ then
                set k = GetHandleId(h)
                set s = LoadInteger(GD_HT, k, 0)
                call SaveReal(GD_HT, k, 1, GD_Now)
                if s < GD_Cap[lv] then
                    call GD_PactSet(h, s + 1)
                    call GD_Text(h, "Fel " + I2S(s + 1))
                endif
            endif
        endif
        set i = i + 1
    endloop
    set d = null
    set h = null
endfunction

//---------------------------------------------------------------- Q Fel Sacrifice
// Fel Sacrifice: the victim bursts, d damage to the enemies within @FS_BLAST_R@ of it
function GD_Burst takes unit c, real x, real y, real d returns nothing
    local unit u
    local group g = CreateGroup()
    call DestroyEffect(AddSpecialEffect("@FF_BOOM@", x, y))
    call GroupEnumUnitsInRange(g, x, y, @FS_BLAST_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function GD_Sacrifice takes unit c, unit t returns nothing
    local integer lv = GetUnitAbilityLevel(c, 'A0P1')
    local real life = GetWidgetLife(t)
    local real gain
    if life <= 0.405 then
        set life = LoadReal(GD_HT, GetHandleId(c), 2)
    endif
    set gain = life * GD_FSPart[lv]
    // the spell is a Channel now (Dark Ritual only ever took undead units): the code takes the victim
    if GetWidgetLife(t) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("@FS_KILL@", t, "origin"))
        call GD_Burst(c, GetUnitX(t), GetUnitY(t), gain * @FS_BLAST@)
        call KillUnit(t)
    endif
    if gain < 1.0 then
        return
    endif
    call SetWidgetLife(c, GetWidgetLife(c) + gain)
    call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MANA) + gain)
    call DestroyEffect(AddSpecialEffectTarget("@FS_FX@", c, "origin"))
    call GD_Text(c, "+" + I2S(R2I(gain)))
endfunction

//---------------------------------------------------------------- W Fel Flame
function GD_Flame takes unit c, real tx, real ty returns nothing
    local integer lv = GetUnitAbilityLevel(c, 'A0P2')
    local player p = GetOwningPlayer(c)
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer n = 0
    local integer i
    local unit u
    call GroupEnumUnitsInRange(GD_Enum, x, y, @FF_ALLY_R@, null)
    loop
        set u = FirstOfGroup(GD_Enum)
        exitwhen u == null
        call GroupRemoveUnit(GD_Enum, u)
        if u != c and GD_Troop(u, p) then
            set n = n + 1
        endif
    endloop
    if n > @FF_MAXN@ then
        set n = @FF_MAXN@
    endif
    if n > 0 then
        call GD_Text(c, "+" + I2S(n * @FF_PCT@) + "%")
    endif
    set i = GD_Fn
    set GD_Fn = GD_Fn + 1
    set GD_Fc[i] = c
    set GD_Fd[i] = (GD_FFDmg[lv] + SS_Bonus(c, 1.0)) * (1.0 + @FF_BONUS@ * n)
    if UnitHasItemOfTypeBJ(c, '@KJ_TROPHY@') then
        set GD_Fd[i] = GD_Fd[i] * (1.0 + @KJ_FF@)
    endif
    set GD_Fx[i] = x
    set GD_Fy[i] = y
    set GD_Ftx[i] = tx
    set GD_Fty[i] = ty
    set GD_Fs[i] = R2I(SquareRoot((tx - x) * (tx - x) + (ty - y) * (ty - y)) / @FF_STEP@) + 1
    set GD_Fdx[i] = (tx - x) / GD_Fs[i]
    set GD_Fdy[i] = (ty - y) / GD_Fs[i]
    set GD_Fe[i] = AddSpecialEffect("@FF_BALL@", x, y)
    call BlzSetSpecialEffectScale(GD_Fe[i], 1.8)
    call BlzSetSpecialEffectYaw(GD_Fe[i], Atan2(ty - y, tx - x))
    call BlzSetSpecialEffectZ(GD_Fe[i], GD_Z(x, y) + 90.0)
    set u = null
endfunction

function GD_Blast takes integer i returns nothing
    local unit c = GD_Fc[i]
    local player p
    local real x = GD_Ftx[i]
    local real y = GD_Fty[i]
    local integer k = 0
    local unit u
    call BlzSetSpecialEffectPosition(GD_Fe[i], x, y, GD_Z(x, y) + 40.0)
    call DestroyEffect(GD_Fe[i])
    set GD_Fe[i] = null
    call DestroyEffect(AddSpecialEffect("@FF_BOOM@", x, y))
    loop
        exitwhen k >= 6
        call DestroyEffect(AddSpecialEffect("@FF_RING@", x + @FF_AOE@ * 0.6 * Cos(k * 1.0472), y + @FF_AOE@ * 0.6 * Sin(k * 1.0472)))
        set k = k + 1
    endloop
    if c != null then
        set p = GetOwningPlayer(c)
        call GroupEnumUnitsInRange(GD_Enum, x, y, @FF_AOE@, null)
        loop
            set u = FirstOfGroup(GD_Enum)
            exitwhen u == null
            call GroupRemoveUnit(GD_Enum, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                call UnitDamageTarget(c, u, GD_Fd[i], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
    endif
    set GD_Fc[i] = null
    set c = null
    set u = null
endfunction

function GD_Fast takes nothing returns nothing
    local integer i = 0
    local integer j
    loop
        exitwhen i >= GD_Fn
        set GD_Fs[i] = GD_Fs[i] - 1
        set GD_Fx[i] = GD_Fx[i] + GD_Fdx[i]
        set GD_Fy[i] = GD_Fy[i] + GD_Fdy[i]
        if GD_Fs[i] <= 0 then
            call GD_Blast(i)
            set GD_Fn = GD_Fn - 1
            set j = GD_Fn
            if i < j then
                set GD_Fe[i] = GD_Fe[j]
                set GD_Fc[i] = GD_Fc[j]
                set GD_Fx[i] = GD_Fx[j]
                set GD_Fy[i] = GD_Fy[j]
                set GD_Ftx[i] = GD_Ftx[j]
                set GD_Fty[i] = GD_Fty[j]
                set GD_Fdx[i] = GD_Fdx[j]
                set GD_Fdy[i] = GD_Fdy[j]
                set GD_Fs[i] = GD_Fs[j]
                set GD_Fd[i] = GD_Fd[j]
            endif
            set GD_Fe[j] = null
            set GD_Fc[j] = null
        else
            call BlzSetSpecialEffectPosition(GD_Fe[i], GD_Fx[i], GD_Fy[i], GD_Z(GD_Fx[i], GD_Fy[i]) + 90.0)
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- R Skull of Gul'dan
// the nearest soldiers the Skull may take (at most @SK_N@) into GD_A[0 .. n - 1]; returns n
function GD_Gather takes unit c returns integer
    local player p = GetOwningPlayer(c)
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer m = 0
    local integer i = 0
    local integer j
    local integer b
    local real r
    local unit u
    local integer cap = @SK_N@
    if KJ_Won[GetPlayerId(p)] then
        set cap = cap + @KJ_SK_MORE@
    endif
    call GroupEnumUnitsInRange(GD_Enum, x, y, @SK_R@, null)
    loop
        set u = FirstOfGroup(GD_Enum)
        exitwhen u == null
        call GroupRemoveUnit(GD_Enum, u)
        if GD_Offer(u, p) then
            set GD_A[m] = u
            set GD_D[m] = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            set m = m + 1
        endif
    endloop
    // partial selection sort: the nearest first
    loop
        exitwhen i >= m or i >= cap
        set b = i
        set j = i + 1
        loop
            exitwhen j >= m
            if GD_D[j] < GD_D[b] then
                set b = j
            endif
            set j = j + 1
        endloop
        set u = GD_A[i]
        set GD_A[i] = GD_A[b]
        set GD_A[b] = u
        set r = GD_D[i]
        set GD_D[i] = GD_D[b]
        set GD_D[b] = r
        set i = i + 1
    endloop
    set u = null
    return i
endfunction

// how long the Skull's demons live: longer for the Fel Prince (Kil'jaeden's trial, MapGen kiljaeden.py)
function GD_SkDur takes unit c returns real
    if KJ_Won[GetPlayerId(GetOwningPlayer(c))] then
        return @KJ_SK_DUR2@
    endif
    return @SK_DUR@
endfunction

// Skull of Gul'dan with no soldier near him: he pays @SK_BLOOD@ of his maximum life (never below 1) and an Infernal and
// two Felguards rise from his blood
function GD_Blood takes unit c returns nothing
    local player p = GetOwningPlayer(c)
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real cost = @SK_BLOOD@ * GetUnitState(c, UNIT_STATE_MAX_LIFE)
    local unit d
    local integer k = 0
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) - cost))
    call DestroyEffect(AddSpecialEffectTarget("@SK_KILL@", c, "origin"))
    call GD_Text(c, "-" + I2S(R2I(cost)))
    loop
        exitwhen k > 2
        if k == 1 then
            set d = CreateUnit(p, '@INF@', x + 220.0 * Cos(a), y + 220.0 * Sin(a), GetUnitFacing(c))
            call DestroyEffect(AddSpecialEffect("@SK_INF@", GetUnitX(d), GetUnitY(d)))
        else
            set d = CreateUnit(p, '@FELG@', x + 200.0 * Cos(a + (k - 1) * 1.2), y + 200.0 * Sin(a + (k - 1) * 1.2), GetUnitFacing(c))
            call DestroyEffect(AddSpecialEffect("@SK_RISE@", GetUnitX(d), GetUnitY(d)))
        endif
        call UnitApplyTimedLife(d, 'BTLF', GD_SkDur(c))
        set k = k + 1
    endloop
    set d = null
    set p = null
endfunction

function GD_Skull takes unit c returns nothing
    local integer n = GD_Gather(c)
    local integer i = 0
    local integer t
    local integer lv
    local player o
    local real x
    local real y
    local real f
    local unit u
    local unit d
    call DestroyEffect(AddSpecialEffectTarget("@SK_FX@", c, "origin"))
    if n == 0 then
        call GD_Blood(c)
        return
    endif
    loop
        exitwhen i >= n
        set u = GD_A[i]
        set o = GetOwningPlayer(u)
        set x = GetUnitX(u)
        set y = GetUnitY(u)
        set f = GetUnitFacing(u)
        set lv = GetUnitLevel(u)
        if lv <= @T1@ then
            set t = '@IMP@'
        elseif lv <= @T2@ then
            set t = '@FELG@'
        else
            set t = '@INF@'
        endif
        call DestroyEffect(AddSpecialEffect("@SK_KILL@", x, y))
        call SetUnitExploded(u, true)
        call KillUnit(u)
        set d = CreateUnit(o, t, x, y, f)
        call UnitApplyTimedLife(d, 'BTLF', GD_SkDur(c))
        if t == '@INF@' then
            call DestroyEffect(AddSpecialEffect("@SK_INF@", x, y))
        else
            call DestroyEffect(AddSpecialEffect("@SK_RISE@", x, y))
        endif
        set i = i + 1
    endloop
    set u = null
    set d = null
endfunction

//---------------------------------------------------------------- Betrayer (innate)
// The critical strike abilities (GD_CritAb) roll their own chance when the attack lands, so when an attack starts the
// attacker's current level of each one is set for that target: base, or chance x GD_BtCh[k] (at most 100) and
// multiplier + GD_BtAdd[k]. GD_HT, key = attacker, per ability slot i (c = 100 + 4 i): c base chance, c + 1 base
// multiplier, c + 2 the level these belong to, c + 3 the k now written into the ability.
function GD_CritSet takes unit a, integer slot, integer k returns nothing
    local integer id = GD_CritAb[slot]
    local integer lv = GetUnitAbilityLevel(a, id)
    local integer h = GetHandleId(a)
    local integer c = 100 + 4 * slot
    local integer old
    local ability ab
    if lv <= 0 then
        return
    endif
    set ab = BlzGetUnitAbility(a, id)
    if ab == null then
        return
    endif
    set old = LoadInteger(GD_HT, h, c + 2)
    if old != lv then
        // the level changed (learned, retrained): put the old level back, then take the new level's own numbers
        if old > 0 then
            call BlzSetAbilityRealLevelField(ab, ABILITY_RLF_CHANCE_TO_CRITICAL_STRIKE, old - 1, LoadReal(GD_HT, h, c))
            call BlzSetAbilityRealLevelField(ab, ABILITY_RLF_DAMAGE_MULTIPLIER_OCR2, old - 1, LoadReal(GD_HT, h, c + 1))
        endif
        call SaveReal(GD_HT, h, c, BlzGetAbilityRealLevelField(ab, ABILITY_RLF_CHANCE_TO_CRITICAL_STRIKE, lv - 1))
        call SaveReal(GD_HT, h, c + 1, BlzGetAbilityRealLevelField(ab, ABILITY_RLF_DAMAGE_MULTIPLIER_OCR2, lv - 1))
        call SaveInteger(GD_HT, h, c + 2, lv)
        call SaveInteger(GD_HT, h, c + 3, 0)
    endif
    if LoadInteger(GD_HT, h, c + 3) != k then
        call SaveInteger(GD_HT, h, c + 3, k)
        call BlzSetAbilityRealLevelField(ab, ABILITY_RLF_CHANCE_TO_CRITICAL_STRIKE, lv - 1, RMinBJ(100.0, LoadReal(GD_HT, h, c) * GD_BtCh[k]))
        call BlzSetAbilityRealLevelField(ab, ABILITY_RLF_DAMAGE_MULTIPLIER_OCR2, lv - 1, LoadReal(GD_HT, h, c + 1) + GD_BtAdd[k])
    endif
    set ab = null
endfunction

function GD_OnAttack takes nothing returns nothing
    local unit a = GetAttacker()
    local integer i = 0
    local integer k = -1
    loop
        exitwhen i >= GD_CritN
        if GetUnitAbilityLevel(a, GD_CritAb[i]) > 0 then
            if k < 0 then
                set k = GD_BetrayK(a, GetTriggerUnit())
            endif
            call GD_CritSet(a, i, k)
        endif
        set i = i + 1
    endloop
    set a = null
endfunction

//---------------------------------------------------------------- events
// before the cost: remember the Fel Sacrifice victim's life; cancel a cast with nothing to take
function GD_OnCast takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    local unit c = GetTriggerUnit()
    local unit t
    local boolean bad = false
    if id == 'A0P1' then
        set t = GetSpellTargetUnit()
        if t == null or GetOwningPlayer(t) != GetOwningPlayer(c) or IsUnitType(t, UNIT_TYPE_HERO) or IsUnitType(t, UNIT_TYPE_STRUCTURE) then
            set bad = true
        else
            call SaveReal(GD_HT, GetHandleId(c), 2, GetWidgetLife(t))
        endif
        set t = null
    endif
    if bad then
        call PauseUnit(c, true)
        call IssueImmediateOrder(c, "stop")
        call PauseUnit(c, false)
    endif
    set c = null
endfunction

function GD_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0P1' then
        call GD_Sacrifice(GetTriggerUnit(), GetSpellTargetUnit())
    elseif id == 'A0P2' then
        call GD_Flame(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY())
    elseif id == 'A0P4' then
        call GD_Skull(GetTriggerUnit())
    endif
endfunction

//---------------------------------------------------------------- computer players: Q and R
function GD_Free takes unit u returns boolean
    local integer o = GetUnitCurrentOrder(u)
    return o == 0 or o == GD_oAtk or o == GD_oSmart or o == GD_oStop or o == GD_oMove or o == GD_oHold
endfunction

function GD_Ready takes unit h, integer ab returns boolean
    local integer lv = GetUnitAbilityLevel(h, ab)
    if lv <= 0 or BlzGetUnitAbilityCooldownRemaining(h, ab) > 0.0 then
        return false
    endif
    return GetUnitState(h, UNIT_STATE_MANA) >= BlzGetUnitAbilityManaCost(h, ab, lv - 1)
endfunction

function GD_AI takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local real x = GetUnitX(h)
    local real y = GetUnitY(h)
    local integer ne = 0
    local real hp
    local real mp
    local real l
    local real bl = 0.0
    local unit best = null
    local unit u
    if GetPlayerController(p) != MAP_CONTROL_COMPUTER or IsUnitPaused(h) or not GD_Free(h) then
        return
    endif
    call GroupEnumUnitsInRange(GD_Enum, x, y, 900.0, null)
    loop
        set u = FirstOfGroup(GD_Enum)
        exitwhen u == null
        call GroupRemoveUnit(GD_Enum, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and GetOwningPlayer(u) != Player(PLAYER_NEUTRAL_PASSIVE) and IsUnitVisible(u, p) then
            set ne = ne + 1
        endif
    endloop
    // Skull of Gul'dan: in a real fight, with soldiers around to turn
    if ne >= 4 and GD_Ready(h, 'A0P4') and (GD_Gather(h) >= 4 or (GD_Gather(h) == 0 and GetWidgetLife(h) > 0.6 * GetUnitState(h, UNIT_STATE_MAX_LIFE))) then
        call IssueImmediateOrder(h, "channel")
        return
    endif
    // Fel Sacrifice: hurt, or out of mana in a fight; the unit with the most life (a summon counts double)
    set hp = GetWidgetLife(h) / GetUnitState(h, UNIT_STATE_MAX_LIFE)
    set mp = GetUnitState(h, UNIT_STATE_MANA) / RMaxBJ(1.0, GetUnitState(h, UNIT_STATE_MAX_MANA))
    if GD_Ready(h, 'A0P1') and (hp < 0.5 or (ne > 0 and mp < 0.25)) then
        call GroupEnumUnitsInRange(GD_Enum, x, y, 700.0, null)
        loop
            set u = FirstOfGroup(GD_Enum)
            exitwhen u == null
            call GroupRemoveUnit(GD_Enum, u)
            if GetOwningPlayer(u) == p and GD_Troop(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitIllusion(u) then
                set l = GetWidgetLife(u)
                if IsUnitType(u, UNIT_TYPE_SUMMONED) then
                    set l = l * 2.0
                endif
                if l > bl then
                    set bl = l
                    set best = u
                endif
            endif
        endloop
        if best != null and bl >= 150.0 then
            call IssueTargetOrder(h, "darkritual", best)
        endif
    endif
    set u = null
    set best = null
endfunction

//---------------------------------------------------------------- every half second
function GD_Tick takes nothing returns nothing
    local integer i = 0
    local integer n = BlzGroupGetSize(GD_G)
    local integer k
    local integer s
    local integer lv
    local unit h
    set GD_Now = GD_Now + 0.5
    loop
        exitwhen i >= n
        set h = BlzGroupUnitAt(GD_G, i)
        if h != null then
            set k = GetHandleId(h)
            set s = LoadInteger(GD_HT, k, 0)
            set lv = GetUnitAbilityLevel(h, 'A0P3')
            if s > 0 then
                if GetWidgetLife(h) <= 0.405 or lv <= 0 then
                    call GD_PactSet(h, 0)
                elseif s > GD_Cap[lv] then
                    call GD_PactSet(h, GD_Cap[lv])
                elseif GD_Now - LoadReal(GD_HT, k, 1) >= @DP_HOLD@ and GD_Now - LoadReal(GD_HT, k, 3) >= @DP_STEP@ then
                    call SaveReal(GD_HT, k, 3, GD_Now)
                    call GD_PactSet(h, s - 1)
                endif
            endif
            if GetWidgetLife(h) > 0.405 then
                call GD_AI(h)
            endif
        endif
        set i = i + 1
    endloop
    set h = null
endfunction

//---------------------------------------------------------------- set-up
function GD_Track takes unit u returns nothing
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, GD_G) then
        call GroupAddUnit(GD_G, u)
    endif
endfunction

function GD_OnEnter takes nothing returns nothing
    call GD_Track(GetTriggerUnit())
endfunction

function GD_OnSold takes nothing returns nothing
    call GD_Track(GetSoldUnit())
endfunction

function GD_Init takes nothing returns nothing
    local trigger t
    local unit u
    set GD_HT = InitHashtable()
    set GD_G = CreateGroup()
    set GD_Enum = CreateGroup()
    set GD_Loc = Location(0.0, 0.0)
    set GD_oAtk = OrderId("attack")
    set GD_oSmart = OrderId("smart")
    set GD_oStop = OrderId("stop")
    set GD_oMove = OrderId("move")
    set GD_oHold = OrderId("holdposition")
    call GD_Data()
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CAST)
    call TriggerAddAction(t, function GD_OnCast)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function GD_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function GD_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function GD_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function GD_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function GD_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function GD_OnAttack)
    call GroupEnumUnitsInRect(GD_Enum, GetPlayableMapRect(), null)
    loop
        set u = FirstOfGroup(GD_Enum)
        exitwhen u == null
        call GroupRemoveUnit(GD_Enum, u)
        call GD_Track(u)
    endloop
    call TimerStart(CreateTimer(), 0.5, true, function GD_Tick)
    call TimerStart(CreateTimer(), @FAST@, true, function GD_Fast)
    set t = null
endfunction

