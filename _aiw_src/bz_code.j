//===========================================================================
//  BZ: the 16 altar heroes and the 8 tavern heroes raised to the level of the custom heroes, and armies made stronger
//  (bz_data.py fills in the numbers; the spell numbers of these heroes are raised in ss_code.j)
//
//  Heroes (index = BZ_Index(unit type), 1..24, the order of bz_data.HEROES):
//    1 Paladin  2 Archmage  3 Mountain King  4 Blood Mage  5 Blademaster  6 Far Seer  7 Tauren Chieftain
//    8 Shadow Hunter  9 Death Knight  10 Lich  11 Dreadlord  12 Crypt Lord  13 Demon Hunter  14 Keeper of the Grove
//    15 Priestess of the Moon  16 Warden  17 Alchemist  18 Tinker  19 Firelord  20 Naga Sea Witch  21 Dark Ranger
//    22 Pandaren Brewmaster  23 Pit Lord  24 Beastmaster
//  Every one (not illusions): main attribute +@MAIN_B@ and the others +@OTHER_B@ at once, +@MAIN_G@ / +@OTHER_G@ per level after,
//  +@ARMOR@ armor (A6Z0), and an innate passive of its own (A6H*, slot (2,1)). Their summons: x@SU_HP@ life, x@SU_DMG@ damage.
//  Armies: units trained or bought by a player (not workers, heroes, summons) and the creeps on the map at the start:
//  x@AR_HP@ life and x@AR_DMG@ damage, applied again if the unit changes form.
//
//  BZ_HT: (unit type, 0) = hero index (other forms too: Metamorphosis, Chemical Rage, Robo-Goblin); (ability id, 1) =
//    index of the hero whose spell it is (the Tinker's upgraded spells too); (index, 2) = innate id
//    hero  1 attack count, 2 levels counted, 3..5 growth left over (str, agi, int), 6 pulse timer, 7 charges,
//          8 buff end (BZ_Now), 9 Pit Lord strength won, 10 set up
//    unit  20 slow end (BZ_Now); 30 form, 31 max life, 32 / 33 base damage the army bonus left; 40 index of the hero
//          that summoned it (or whose summon summoned it)
//===========================================================================
@DATA@
function BZ_Index takes integer t returns integer
    return LoadInteger(BZ_HT, t, 0)
endfunction

// hidden units (in a transport, the Brewmaster while split) are neither hit nor healed
function BZ_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitHidden(u) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function BZ_Friend takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitHidden(u) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function BZ_Main takes unit u returns real
    local integer pa = BlzGetUnitIntegerField(u, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        return I2R(GetHeroStr(u, true))
    elseif pa == 3 then
        return I2R(GetHeroAgi(u, true))
    endif
    return I2R(GetHeroInt(u, true))
endfunction

function BZ_Night takes nothing returns boolean
    local real t = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    return t < 6.0 or t >= 18.0
endfunction

function BZ_Fix takes unit u, integer ab, integer lv returns nothing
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

// damage of an innate: a spell hit, so it never counts as an attack and never triggers BZ_OnDamage again
function BZ_Hurt takes unit s, unit v, real d returns nothing
    if d > 0.0 and GetWidgetLife(v) > 0.405 then
        set BZ_Busy = true
        call UnitDamageTarget(s, v, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        set BZ_Busy = false
    endif
endfunction

function BZ_Heal takes unit u, real a returns nothing
    if a > 0.0 and GetWidgetLife(u) > 0.405 then
        call SetWidgetLife(u, RMinBJ(GetUnitState(u, UNIT_STATE_MAX_LIFE), GetWidgetLife(u) + a))
    endif
endfunction

// slowed (A6Z1: level 1 -@SLOW1@% movement, level 2 -@SLOW2@%) until BZ_Now + dur
function BZ_Slow takes unit u, integer lv, real dur returns nothing
    local integer k = GetHandleId(u)
    if GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
        return
    endif
    if GetUnitAbilityLevel(u, 'A6Z1') < lv then
        call BZ_Fix(u, 'A6Z1', lv)
    endif
    if BZ_Now + dur > LoadReal(BZ_HT, k, 20) then
        call SaveReal(BZ_HT, k, 20, BZ_Now + dur)
    endif
    if not IsUnitInGroup(u, BZ_Slowed) then
        call GroupAddUnit(BZ_Slowed, u)
    endif
endfunction

// the enemies of p within r of (x, y), into BZ_A; returns how many
function BZ_Foes takes player p, real x, real y, real r returns integer
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(BZ_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(BZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(BZ_Enum, u)
        if BZ_Foe(u, p) then
            set BZ_A[n] = u
            set n = n + 1
        endif
    endloop
    set u = null
    return n
endfunction

function BZ_Blast takes unit s, real x, real y, real r, real d, integer slow, real sdur, unit skip returns nothing
    local integer n = BZ_Foes(GetOwningPlayer(s), x, y, r)
    local integer i = 0
    local unit u
    loop
        exitwhen i >= n
        set u = BZ_A[i]
        if u != skip then
            call BZ_Hurt(s, u, d)
            if slow > 0 then
                call BZ_Slow(u, slow, sdur)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

// every enemy in a line from (x0, y0), angle a (radians), len long and 200 wide
function BZ_Line takes unit s, real x0, real y0, real a, real len, real d, unit skip, string fx returns nothing
    local player p = GetOwningPlayer(s)
    local real t = 0.0
    local integer n = 0
    local integer i = 0
    local unit u
    loop
        exitwhen t > len
        call GroupEnumUnitsInRange(BZ_Enum, x0 + t * Cos(a), y0 + t * Sin(a), 100.0, null)
        loop
            set u = FirstOfGroup(BZ_Enum)
            exitwhen u == null
            call GroupRemoveUnit(BZ_Enum, u)
            if u != skip and BZ_Foe(u, p) and not IsUnitInGroup(u, BZ_Hit) then
                call GroupAddUnit(BZ_Hit, u)
                set BZ_A[n] = u
                set n = n + 1
            endif
        endloop
        call DestroyEffect(AddSpecialEffect(fx, x0 + t * Cos(a), y0 + t * Sin(a)))
        set t = t + 150.0
    endloop
    call GroupClear(BZ_Hit)
    loop
        exitwhen i >= n
        call BZ_Hurt(s, BZ_A[i], d)
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- armies, creeps and summons
// x hp life (keeping the share of life left) and x dmg average damage on both weapons; remembers what it set so a
// change of form (druids, statues, burrow...) can be told from a form that kept the bonus
function BZ_Scale takes unit u, real hp, real dmg, boolean life, boolean hit returns nothing
    local integer k = GetHandleId(u)
    local integer mx = BlzGetUnitMaxHP(u)
    local real share = GetWidgetLife(u) / RMaxBJ(1.0, I2R(mx))
    local integer i = 0
    local integer b
    local integer dn
    local integer ds
    local integer nb
    if life and mx > 0 then
        call BlzSetUnitMaxHP(u, R2I(mx * hp + 0.5))
        call SetWidgetLife(u, RMaxBJ(1.0, share * BlzGetUnitMaxHP(u)))
    endif
    if hit then
        loop
            exitwhen i > 1
            set b = BlzGetUnitBaseDamage(u, i)
            set dn = BlzGetUnitDiceNumber(u, i)
            set ds = BlzGetUnitDiceSides(u, i)
            set nb = R2I(b + (dmg - 1.0) * (b + dn * (ds + 1) * 0.5) + 0.5)
            if nb != b then
                call BlzSetUnitBaseDamage(u, nb, i)
            endif
            call SaveInteger(BZ_HT, k, 32 + i, BlzGetUnitBaseDamage(u, i))
            set i = i + 1
        endloop
    endif
    call SaveInteger(BZ_HT, k, 30, GetUnitTypeId(u))
    call SaveInteger(BZ_HT, k, 31, BlzGetUnitMaxHP(u))
endfunction

function BZ_Troop takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_PEON) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitIllusion(u) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function BZ_ArmyAdd takes unit u returns nothing
    if BZ_Troop(u) and not IsUnitInGroup(u, BZ_Army) then
        call GroupAddUnit(BZ_Army, u)
        call BZ_Scale(u, @AR_HP@, @AR_DMG@, true, true)
    endif
endfunction

//---------------------------------------------------------------- the heroes
function BZ_Grow takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer lv = GetHeroLevel(h)
    local integer n = lv - LoadInteger(BZ_HT, k, 2)
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    local real a
    if n <= 0 then
        return
    endif
    call SaveInteger(BZ_HT, k, 2, lv)
    // strength
    if pa == 1 then
        set a = LoadReal(BZ_HT, k, 3) + n * @MAIN_G@
    else
        set a = LoadReal(BZ_HT, k, 3) + n * @OTHER_G@
    endif
    if a >= 1.0 then
        call SetHeroStr(h, GetHeroStr(h, false) + R2I(a), true)
        set a = a - R2I(a)
    endif
    call SaveReal(BZ_HT, k, 3, a)
    // agility
    if pa == 3 then
        set a = LoadReal(BZ_HT, k, 4) + n * @MAIN_G@
    else
        set a = LoadReal(BZ_HT, k, 4) + n * @OTHER_G@
    endif
    if a >= 1.0 then
        call SetHeroAgi(h, GetHeroAgi(h, false) + R2I(a), true)
        set a = a - R2I(a)
    endif
    call SaveReal(BZ_HT, k, 4, a)
    // intelligence
    if pa != 1 and pa != 3 then
        set a = LoadReal(BZ_HT, k, 5) + n * @MAIN_G@
    else
        set a = LoadReal(BZ_HT, k, 5) + n * @OTHER_G@
    endif
    if a >= 1.0 then
        call SetHeroInt(h, GetHeroInt(h, false) + R2I(a), true)
        set a = a - R2I(a)
    endif
    call SaveReal(BZ_HT, k, 5, a)
endfunction

function BZ_Track takes unit h returns nothing
    local integer i
    local integer k
    local integer pa
    if h == null or IsUnitIllusion(h) then
        return
    endif
    set i = BZ_Index(GetUnitTypeId(h))
    set k = GetHandleId(h)
    if i == 0 or LoadBoolean(BZ_HT, k, 10) then
        return
    endif
    call SaveBoolean(BZ_HT, k, 10, true)
    call GroupAddUnit(BZ_Heroes, h)
    set pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        call SetHeroStr(h, GetHeroStr(h, false) + @MAIN_B@, true)
        call SetHeroAgi(h, GetHeroAgi(h, false) + @OTHER_B@, true)
        call SetHeroInt(h, GetHeroInt(h, false) + @OTHER_B@, true)
    elseif pa == 3 then
        call SetHeroStr(h, GetHeroStr(h, false) + @OTHER_B@, true)
        call SetHeroAgi(h, GetHeroAgi(h, false) + @MAIN_B@, true)
        call SetHeroInt(h, GetHeroInt(h, false) + @OTHER_B@, true)
    else
        call SetHeroStr(h, GetHeroStr(h, false) + @OTHER_B@, true)
        call SetHeroAgi(h, GetHeroAgi(h, false) + @OTHER_B@, true)
        call SetHeroInt(h, GetHeroInt(h, false) + @MAIN_B@, true)
    endif
    call BZ_Fix(h, 'A6Z0', 1)
    call BZ_Fix(h, LoadInteger(BZ_HT, i, 2), 1)
    call SaveInteger(BZ_HT, k, 2, 1)
    call BZ_Grow(h)
    call SaveReal(BZ_HT, k, 6, 2.0)
    if i == 23 then
        call GroupAddUnit(BZ_Pit, h)
    endif
endfunction

//---------------------------------------------------------------- damage: the innates that work on hits
function BZ_OnDamage takes nothing returns nothing
    local unit s
    local unit v
    local real d
    local real b
    local real a
    local integer si
    local integer vi
    local integer k
    local integer n
    local boolean atk
    set d = GetEventDamage()
    if d <= 0.0 then
        return
    endif
    set s = GetEventDamageSource()
    set v = GetTriggerUnit()
    set si = BZ_Index(GetUnitTypeId(s))
    set vi = BZ_Index(GetUnitTypeId(v))
    set atk = BlzGetEventAttackType() != ATTACK_TYPE_NORMAL
    // ---- damage taken (from anything, the innates and burns too)
    if vi > 0 and not IsUnitIllusion(v) then
        if vi == 7 then
            set d = d * (1.0 - @TC_DR@)
            call BlzSetEventDamage(d)
        elseif vi == 12 and atk then
            set d = d * (1.0 - @CL_DR@)
            call BlzSetEventDamage(d)
        elseif vi == 22 then
            if GetWidgetLife(v) < 0.5 * GetUnitState(v, UNIT_STATE_MAX_LIFE) then
                set d = d * (1.0 - @BR_DR2@)
            else
                set d = d * (1.0 - @BR_DR@)
            endif
            call BlzSetEventDamage(d)
        elseif vi == 24 then
            set d = d * (1.0 - @BM_DR@)
            call BlzSetEventDamage(d)
        endif
    elseif LoadInteger(BZ_HT, GetHandleId(v), 40) == 24 then
        // a beast of the Beastmaster
        set d = d * (1.0 - @BM_DR@)
        call BlzSetEventDamage(d)
    endif
    // ---- what follows deals damage of its own: not on our own hits, not on the burns / splashes of the KX block (a
    // Blood Mage burn tick must not light a new burn), and only against enemies (no procs on a denied ally)
    if BZ_Busy or KX_Busy or s == null or not IsUnitEnemy(v, GetOwningPlayer(s)) then
        set s = null
        set v = null
        return
    endif
    // ---- damage dealt by a summon: the Archmage's elementals and the Beastmaster's beasts hit harder
    if si == 0 then
        set k = LoadInteger(BZ_HT, GetHandleId(s), 40)
        if k == 2 then
            call BlzSetEventDamage(d * (1.0 + @AM_AMP@))
        elseif k == 24 then
            call BlzSetEventDamage(d * (1.0 + @BM_AMP@))
        endif
        set s = null
        set v = null
        return
    endif
    if IsUnitIllusion(s) then
        set s = null
        set v = null
        return
    endif
    // ---- damage dealt by the hero
    set k = GetHandleId(s)
    if si == 2 then
        set d = d * (1.0 + @AM_AMP@)
        call BlzSetEventDamage(d)
    elseif si == 24 then
        set d = d * (1.0 + @BM_AMP@)
        call BlzSetEventDamage(d)
    elseif si == 10 then
        if IsUnitInGroup(v, BZ_Slowed) then
            set d = d * (1.0 + @LI_AMP@)
            call BlzSetEventDamage(d)
        endif
        if not atk then
            call BZ_Slow(v, 1, @LI_DUR@)
        endif
    elseif si == 4 then
        if not atk then
            call KX_BurnAdd(s, v, d * @BL_BURN@)
        endif
    elseif si == 11 then
        if BZ_Night() then
            call BZ_Heal(s, d * @DL_NIGHT@)
        else
            call BZ_Heal(s, d * @DL_DAY@)
        endif
    elseif si == 19 then
        if atk then
            call KX_BurnAdd(s, v, d * @FL_BURN@)
        endif
    elseif si == 16 then
        if atk then
            set n = LoadInteger(BZ_HT, k, 7)
            if n > 0 then
                set d = d + @WD_K@ * BZ_Main(s)
                call BlzSetEventDamage(d)
                set n = n - 1
                call SaveInteger(BZ_HT, k, 7, n)
                if n <= 0 then
                    call BZ_Fix(s, 'A6Z4', 0)
                endif
            endif
        endif
    endif
    if not atk or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set s = null
        set v = null
        return
    endif
    // ---- every n-th attack
    set n = LoadInteger(BZ_HT, k, 1) + 1
    set b = BZ_Main(s)
    if si == 3 then
        if n >= @MK_N@ then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(v), GetUnitY(v)))
            call BZ_Blast(s, GetUnitX(v), GetUnitY(v), @MK_R@, @MK_D@ + @MK_K@ * b, 1, 2.0, null)
            set n = 0
        endif
    elseif si == 5 then
        if n >= @WB_N@ then
            set a = Atan2(GetUnitY(v) - GetUnitY(s), GetUnitX(v) - GetUnitX(s))
            call BZ_Line(s, GetUnitX(s), GetUnitY(s), a, @WB_LEN@, @WB_D@ + @WB_K@ * b, null, "Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl")
            set n = 0
        endif
    elseif si == 7 then
        if n >= @TC_N@ then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(s), GetUnitY(s)))
            call BZ_Blast(s, GetUnitX(s), GetUnitY(s), @TC_R@, @TC_D@ + @TC_K@ * b, 2, 2.0, null)
            set n = 0
        endif
    elseif si == 9 then
        if n >= @DK_N@ then
            set a = @DK_D@ + @DK_K@ * b
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", v, "chest"))
            call BZ_Hurt(s, v, a)
            call BZ_Heal(s, a)
            set n = 0
        endif
    elseif si == 12 then
        if n >= @CL_N@ then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Impale\\ImpaleHitTarget.mdl", v, "origin"))
            call BZ_Hurt(s, v, @CL_D@ + @CL_K@ * b)
            call BZ_Slow(v, 2, 2.0)
            set n = 0
        endif
    elseif si == 13 then
        if n >= @DH_N@ then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\DemonHunterMissile\\DemonHunterMissile.mdl", v, "chest"))
            call BZ_Hurt(s, v, d)
            call BZ_Blast(s, GetUnitX(v), GetUnitY(v), @DH_R@, d * @DH_SPLASH@, 0, 0.0, v)
            set n = 0
        endif
    elseif si == 15 then
        if n >= @PM_N@ then
            set a = @PM_D@ + @PM_K@ * b
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\MoonPriestessMissile\\MoonPriestessMissile.mdl", v, "chest"))
            call BZ_Hurt(s, v, a)
            call BZ_Slow(v, 2, 2.0)
            if BZ_Night() then
                call BZ_Blast(s, GetUnitX(v), GetUnitY(v), @PM_R@, (d + a) * @PM_SPLASH@, 0, 0.0, v)
            endif
            set n = 0
        endif
    elseif si == 20 then
        if n >= @NG_N@ then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\CrushingWave\\CrushingWaveDamage.mdl", GetUnitX(v), GetUnitY(v)))
            call BZ_Blast(s, GetUnitX(v), GetUnitY(v), @NG_R@, @NG_D@ + @NG_K@ * b, 1, 2.0, null)
            set n = 0
        endif
    elseif si == 21 then
        if n >= @DR_N@ then
            set a = Atan2(GetUnitY(v) - GetUnitY(s), GetUnitX(v) - GetUnitX(s))
            call BZ_Hurt(s, v, @DR_D@ + @DR_K@ * b)
            call BZ_Line(s, GetUnitX(v), GetUnitY(v), a, @DR_LEN@, @DR_D@ + @DR_K@ * b, v, "Abilities\\Spells\\Other\\BlackArrow\\BlackArrowMissile.mdl")
            set n = 0
        endif
    endif
    call SaveInteger(BZ_HT, k, 1, n)
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- spells: the innates that work on casts
// Paladin, Lightbringer: Holy Light also reaches the others around its target
function BZ_Lightbringer takes unit c, unit t, real a returns nothing
    local player p = GetOwningPlayer(c)
    local unit u
    local integer n = 0
    local integer i = 0
    call GroupEnumUnitsInRange(BZ_Enum, GetUnitX(t), GetUnitY(t), @PA_R@, null)
    loop
        set u = FirstOfGroup(BZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(BZ_Enum, u)
        if u != t then
            if BZ_Friend(u, p) and not IsUnitType(u, UNIT_TYPE_UNDEAD) then
                call BZ_Heal(u, a)
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", u, "origin"))
            elseif BZ_Foe(u, p) and IsUnitType(u, UNIT_TYPE_UNDEAD) then
                set BZ_A[n] = u
                set n = n + 1
            endif
        endif
    endloop
    loop
        exitwhen i >= n
        call BZ_Hurt(c, BZ_A[i], a)
        set i = i + 1
    endloop
    set u = null
endfunction

function BZ_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    local integer ci = BZ_Index(GetUnitTypeId(c))
    local integer k = GetHandleId(c)
    local integer lv
    local unit t
    if ci == 0 or IsUnitIllusion(c) or LoadInteger(BZ_HT, id, 1) != ci then
        set c = null
        return
    endif
    set lv = GetUnitAbilityLevel(c, id)
    if ci == 1 then
        if id == 'AHhb' then
            set t = GetSpellTargetUnit()
            if t != null then
                call BZ_Lightbringer(c, t, BlzGetAbilityRealLevelField(BlzGetUnitAbility(c, id), ABILITY_RLF_AMOUNT_HEALED_DAMAGED_HHB1, lv - 1) * @PA_PART@)
            endif
        endif
    elseif ci == 2 then
        call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MANA) + @AM_REFUND@ * BlzGetUnitAbilityManaCost(c, id, lv - 1))
    elseif ci == 16 then
        call SaveInteger(BZ_HT, k, 7, @WD_N@)
        call SaveReal(BZ_HT, k, 8, BZ_Now + @WD_T@)
        call BZ_Fix(c, 'A6Z4', 1)
    elseif ci == 18 then
        call SaveReal(BZ_HT, k, 8, BZ_Now + @TK_T@)
        call BZ_Fix(c, 'A6Z2', 1)
        call BZ_Fix(c, 'A6Z3', 1)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIsp\\SpeedTarget.mdl", c, "origin"))
    endif
    set c = null
    set t = null
endfunction

//---------------------------------------------------------------- every second: the innates that pulse
// Far Seer, Storm Caller: the nearest enemy he can see within @FS_R@, then 2 more within @FS_J@ of it for half
function BZ_StormCall takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer n = BZ_Foes(p, GetUnitX(h), GetUnitY(h), @FS_R@)
    local integer i = 0
    local integer j = 0
    local real best = 99999999.0
    local real dx
    local real dy
    local real dmg = @FS_D@ + @FS_K@ * BZ_Main(h)
    local unit t = null
    local unit u
    loop
        exitwhen i >= n
        set u = BZ_A[i]
        if IsUnitVisible(u, p) then
            set dx = GetUnitX(u) - GetUnitX(h)
            set dy = GetUnitY(u) - GetUnitY(h)
            if dx * dx + dy * dy < best then
                set best = dx * dx + dy * dy
                set t = u
            endif
        endif
        set i = i + 1
    endloop
    if t == null then
        set u = null
        return
    endif
    call GroupAddUnit(BZ_Hit, t)
    loop
        exitwhen j > 2 or t == null
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl", t, "origin"))
        call BZ_Hurt(h, t, dmg)
        if j == 0 then
            set dmg = dmg * 0.5
        endif
        set j = j + 1
        // the next: the nearest enemy within @FS_J@ of this one not struck yet
        set n = BZ_Foes(p, GetUnitX(t), GetUnitY(t), @FS_J@)
        set best = 99999999.0
        set u = t
        set t = null
        set i = 0
        loop
            exitwhen i >= n
            if not IsUnitInGroup(BZ_A[i], BZ_Hit) then
                set dx = GetUnitX(BZ_A[i]) - GetUnitX(u)
                set dy = GetUnitY(BZ_A[i]) - GetUnitY(u)
                if dx * dx + dy * dy < best then
                    set best = dx * dx + dy * dy
                    set t = BZ_A[i]
                endif
            endif
            set i = i + 1
        endloop
        if t != null then
            call GroupAddUnit(BZ_Hit, t)
        endif
    endloop
    call GroupClear(BZ_Hit)
    set t = null
    set u = null
endfunction

// Shadow Hunter, Voodoo Spirits: heals the most hurt ally within @SH_R@, curses the nearest enemy within @SH_R@
function BZ_Voodoo takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local real m = BZ_Main(h)
    local real best = 1.0
    local real r
    local real dx
    local real dy
    local unit w = null
    local unit t = null
    local unit u
    local integer n
    local integer i = 0
    call GroupEnumUnitsInRange(BZ_Enum, GetUnitX(h), GetUnitY(h), @SH_R@, null)
    loop
        set u = FirstOfGroup(BZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(BZ_Enum, u)
        if BZ_Friend(u, p) then
            set r = GetWidgetLife(u) / RMaxBJ(1.0, GetUnitState(u, UNIT_STATE_MAX_LIFE))
            if r < best then
                set best = r
                set w = u
            endif
        endif
    endloop
    if w != null then
        call BZ_Heal(w, @SH_HEAL@ + @SH_HK@ * m)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\HealingWave\\HealingWaveTarget.mdl", w, "origin"))
    endif
    set n = BZ_Foes(p, GetUnitX(h), GetUnitY(h), @SH_R@)
    set best = 99999999.0
    loop
        exitwhen i >= n
        if IsUnitVisible(BZ_A[i], p) then
            set dx = GetUnitX(BZ_A[i]) - GetUnitX(h)
            set dy = GetUnitY(BZ_A[i]) - GetUnitY(h)
            if dx * dx + dy * dy < best then
                set best = dx * dx + dy * dy
                set t = BZ_A[i]
            endif
        endif
        set i = i + 1
    endloop
    if t != null then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", t, "chest"))
        call BZ_Hurt(h, t, @SH_DMG@ + @SH_DK@ * m)
    endif
    set w = null
    set t = null
    set u = null
endfunction

// Keeper of the Grove, Grove's Blessing: he and his allies within @KG_R@ regain life
function BZ_Grove takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local real a = @KG_D@ + @KG_K@ * BZ_Main(h)
    local unit u
    call GroupEnumUnitsInRange(BZ_Enum, GetUnitX(h), GetUnitY(h), @KG_R@, null)
    loop
        set u = FirstOfGroup(BZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(BZ_Enum, u)
        if BZ_Friend(u, p) and GetWidgetLife(u) < GetUnitState(u, UNIT_STATE_MAX_LIFE) then
            call BZ_Heal(u, a)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIhe\\AIheTarget.mdl", u, "origin"))
        endif
    endloop
    set u = null
endfunction

function BZ_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer i = BZ_Index(GetUnitTypeId(h))
    local real t
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(BZ_Heroes, h)
        call FlushChildHashtable(BZ_HT, k)
        set h = null
        return
    endif
    // timed bonuses of the Warden and the Tinker
    if (i == 16 or i == 18) and HaveSavedReal(BZ_HT, k, 8) then
        if LoadReal(BZ_HT, k, 8) <= BZ_Now or GetWidgetLife(h) <= 0.405 then
            call RemoveSavedReal(BZ_HT, k, 8)
            call SaveInteger(BZ_HT, k, 7, 0)
            call BZ_Fix(h, 'A6Z2', 0)
            call BZ_Fix(h, 'A6Z3', 0)
            call BZ_Fix(h, 'A6Z4', 0)
        endif
    endif
    if GetWidgetLife(h) > 0.405 and i == 17 then
        if GetWidgetLife(h) < @AL_AT@ * GetUnitState(h, UNIT_STATE_MAX_LIFE) then
            call BZ_Heal(h, @AL_LOW@ * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        else
            call BZ_Heal(h, @AL_REG@ * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        endif
    endif
    // the pulses: not from inside a transport or while hidden
    if GetWidgetLife(h) > 0.405 and not IsUnitHidden(h) and not IsUnitLoaded(h) then
        if i == 6 or i == 8 or i == 14 then
            set t = LoadReal(BZ_HT, k, 6) - 1.0
            if t <= 0.0 then
                if i == 6 then
                    call BZ_StormCall(h)
                    set t = @FS_T@
                elseif i == 8 then
                    call BZ_Voodoo(h)
                    set t = @SH_T@
                else
                    call BZ_Grove(h)
                    set t = @KG_T@
                endif
            endif
            call SaveReal(BZ_HT, k, 6, t)
        elseif i == 19 then
            call BZ_Blast(h, GetUnitX(h), GetUnitY(h), @FI_R@, @FI_D@ + @FI_K@ * BZ_Main(h), 0, 0.0, null)
        endif
    endif
    set h = null
endfunction

function BZ_SlowEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(BZ_Slowed, u)
        call RemoveSavedReal(BZ_HT, k, 20)
    elseif LoadReal(BZ_HT, k, 20) <= BZ_Now or GetWidgetLife(u) <= 0.405 then
        call GroupRemoveUnit(BZ_Slowed, u)
        call RemoveSavedReal(BZ_HT, k, 20)
        call UnitRemoveAbility(u, 'A6Z1')
        call UnitRemoveAbility(u, 'B6Z1')
    endif
    set u = null
endfunction

// a unit of the army that changed form: the new form gets the bonus too, unless the engine kept it
function BZ_ArmyEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(BZ_Army, u)
        call RemoveSavedInteger(BZ_HT, k, 30)
        call RemoveSavedInteger(BZ_HT, k, 31)
        call RemoveSavedInteger(BZ_HT, k, 32)
        call RemoveSavedInteger(BZ_HT, k, 33)
    elseif GetUnitTypeId(u) != LoadInteger(BZ_HT, k, 30) and GetWidgetLife(u) > 0.405 then
        call BZ_Scale(u, @AR_HP@, @AR_DMG@, BlzGetUnitMaxHP(u) != LoadInteger(BZ_HT, k, 31), BlzGetUnitBaseDamage(u, 0) != LoadInteger(BZ_HT, k, 32))
    endif
    set u = null
endfunction

function BZ_Keep takes nothing returns nothing
    call GroupAddUnit(BZ_Swap, GetEnumUnit())
endfunction

function BZ_Back takes nothing returns nothing
    call GroupAddUnit(BZ_Dest, GetEnumUnit())
endfunction

function BZ_Refresh takes group g returns nothing
    call GroupClear(BZ_Swap)
    call ForGroup(g, function BZ_Keep)
    call GroupClear(g)
    set BZ_Dest = g
    call ForGroup(BZ_Swap, function BZ_Back)
    set BZ_Dest = null
    call GroupClear(BZ_Swap)
endfunction

function BZ_Clean takes nothing returns nothing
    call BZ_Refresh(BZ_Heroes)
    call BZ_Refresh(BZ_Slowed)
    call BZ_Refresh(BZ_Army)
    call BZ_Refresh(BZ_Pit)
endfunction

function BZ_SlowTick takes nothing returns nothing
    call ForGroup(BZ_Slowed, function BZ_SlowEach)
endfunction

function BZ_Second takes nothing returns nothing
    call ForGroup(BZ_Heroes, function BZ_HeroEach)
endfunction

function BZ_ArmyTick takes nothing returns nothing
    call ForGroup(BZ_Army, function BZ_ArmyEach)
endfunction

function BZ_Tick takes nothing returns nothing
    set BZ_Now = BZ_Now + 0.25
    set BZ_Ticks = BZ_Ticks + 1
    call ExecuteFunc("BZ_SlowTick")
    if ModuloInteger(BZ_Ticks, 4) == 0 then
        call ExecuteFunc("BZ_Second")
    endif
    if ModuloInteger(BZ_Ticks, 8) == 0 then
        call ExecuteFunc("BZ_ArmyTick")
    endif
    if ModuloInteger(BZ_Ticks, 40) == 0 then
        call ExecuteFunc("BZ_Clean")
    endif
endfunction

//---------------------------------------------------------------- deaths: the Pit Lord feeds, the dead are forgotten
function BZ_PitEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer w
    if GetWidgetLife(h) > 0.405 and IsUnitEnemy(BZ_Dead, GetOwningPlayer(h)) and IsUnitInRange(BZ_Dead, h, @PL_R@) then
        if IsUnitType(BZ_Dead, UNIT_TYPE_HERO) and not IsUnitIllusion(BZ_Dead) then
            call BZ_Heal(h, @PL_HEAL_H@ * GetUnitState(h, UNIT_STATE_MAX_LIFE))
            set w = LoadInteger(BZ_HT, k, 9)
            if w < @PL_MAX@ then
                call SetHeroStr(h, GetHeroStr(h, false) + @PL_STR@, true)
                call SaveInteger(BZ_HT, k, 9, w + @PL_STR@)
            endif
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", h, "origin"))
        else
            call BZ_Heal(h, @PL_HEAL_U@ * GetUnitState(h, UNIT_STATE_MAX_LIFE))
        endif
    endif
    set h = null
endfunction

function BZ_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    if IsUnitInGroup(u, BZ_Slowed) then
        call GroupRemoveUnit(BZ_Slowed, u)
        call RemoveSavedReal(BZ_HT, k, 20)
    endif
    if GetUnitAbilityLevel(u, 'A6Z1') > 0 then
        call UnitRemoveAbility(u, 'A6Z1')
        call UnitRemoveAbility(u, 'B6Z1')
    endif
    if IsUnitInGroup(u, BZ_Army) then
        call GroupRemoveUnit(BZ_Army, u)
        call RemoveSavedInteger(BZ_HT, k, 30)
        call RemoveSavedInteger(BZ_HT, k, 31)
        call RemoveSavedInteger(BZ_HT, k, 32)
        call RemoveSavedInteger(BZ_HT, k, 33)
    endif
    if HaveSavedInteger(BZ_HT, k, 40) then
        call RemoveSavedInteger(BZ_HT, k, 40)
    endif
    if not IsUnitType(u, UNIT_TYPE_STRUCTURE) and BlzGroupGetSize(BZ_Pit) > 0 then
        set BZ_Dead = u
        call ForGroup(BZ_Pit, function BZ_PitEach)
        set BZ_Dead = null
    endif
    set u = null
endfunction

//---------------------------------------------------------------- set-up
// BZ_Init is started with ExecuteFunc (a thread of its own): main() runs some 40 inits in one thread, and the creep
// scan must not use up that thread's operation limit
// the summons of these heroes (and what those summon in turn) get the summon bonus
function BZ_OnSummon takes nothing returns nothing
    local unit s = GetSummoningUnit()
    local unit u = GetSummonedUnit()
    local integer i = BZ_Index(GetUnitTypeId(s))
    if IsUnitIllusion(s) then
        set i = 0
    endif
    if i == 0 then
        set i = LoadInteger(BZ_HT, GetHandleId(s), 40)
    endif
    if i > 0 and u != null and not IsUnitIllusion(u) and not IsUnitType(u, UNIT_TYPE_HERO) then
        // remembered even for a building (the Tinker's factory) so what it makes gets the bonus; buildings keep theirs
        call SaveInteger(BZ_HT, GetHandleId(u), 40, i)
        if not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
            call BZ_Scale(u, @SU_HP@, @SU_DMG@, true, true)
        endif
    endif
    set s = null
    set u = null
endfunction

function BZ_OnEnter takes nothing returns nothing
    call BZ_Track(GetTriggerUnit())
endfunction

function BZ_OnSold takes nothing returns nothing
    local unit u = GetSoldUnit()
    if IsUnitType(u, UNIT_TYPE_HERO) then
        call BZ_Track(u)
    else
        call BZ_ArmyAdd(u)
    endif
    set u = null
endfunction

function BZ_OnTrain takes nothing returns nothing
    local unit u = GetTrainedUnit()
    if IsUnitType(u, UNIT_TYPE_HERO) then
        call BZ_Track(u)
    else
        call BZ_ArmyAdd(u)
    endif
    set u = null
endfunction

function BZ_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if LoadBoolean(BZ_HT, GetHandleId(h), 10) then
        call BZ_Grow(h)
    endif
    set h = null
endfunction

function BZ_Init takes nothing returns nothing
    local trigger t
    local unit u
    set BZ_HT = InitHashtable()
    set BZ_Heroes = CreateGroup()
    set BZ_Swap = CreateGroup()
    set BZ_Army = CreateGroup()
    set BZ_Slowed = CreateGroup()
    set BZ_Pit = CreateGroup()
    set BZ_Enum = CreateGroup()
    set BZ_Hit = CreateGroup()
    call BZ_Data()
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function BZ_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function BZ_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerAddAction(t, function BZ_OnTrain)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function BZ_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SUMMON)
    call TriggerAddAction(t, function BZ_OnSummon)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function BZ_OnDamage)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function BZ_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function BZ_OnDeath)
    // heroes already on the map, and the creeps placed at the start
    call GroupEnumUnitsInRect(BZ_Enum, GetPlayableMapRect(), null)
    loop
        set u = FirstOfGroup(BZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(BZ_Enum, u)
        if IsUnitType(u, UNIT_TYPE_HERO) then
            call BZ_Track(u)
        elseif GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_AGGRESSIVE) then
            call BZ_ArmyAdd(u)
        endif
    endloop
    call TimerStart(CreateTimer(), 0.25, true, function BZ_Tick)
    set t = null
endfunction

