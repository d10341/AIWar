//===========================================================================
//  SS: hero spells grow with the hero's main attribute (ss_data.py; SS_Data above is generated from war3map.w3a)
//  field = object-editor value + coef x main attribute, set on the hero's own ability when it learns a skill,
//  when it starts a cast and every 2 seconds.  Fields whose object-editor value is 0 are never touched.
//  SS_HT: (ability id, 0) = index + 1;  (ability id, level * 4 + slot) = object-editor value of that field
//===========================================================================
function SS_Main takes unit u returns real
    local integer pa = BlzGetUnitIntegerField(u, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        return I2R(GetHeroStr(u, true))
    elseif pa == 3 then
        return I2R(GetHeroAgi(u, true))
    endif
    return I2R(GetHeroInt(u, true))
endfunction

function SS_Base takes ability ab, integer id, integer lv, integer slot, abilityreallevelfield f returns real
    local integer key = lv * 4 + slot
    local real b
    if HaveSavedReal(SS_HT, id, key) then
        return LoadReal(SS_HT, id, key)
    endif
    // first time this ability is seen at this level: the field still has its object-editor value
    set b = BlzGetAbilityRealLevelField(ab, f, lv - 1)
    call SaveReal(SS_HT, id, key, b)
    return b
endfunction

// sets the field to base x SS_Mul + add (SS_Mul: x1, or the altar / tavern hero's multiplier of this spell);
// returns new / base (1 when the field is not used)
function SS_Set takes ability ab, integer id, integer lv, integer slot, abilityreallevelfield f, real add returns real
    local real b = SS_Base(ab, id, lv, slot, f)
    if b <= 0.0 then
        return 1.0
    endif
    if BlzGetAbilityRealLevelField(ab, f, lv - 1) != b * SS_Mul + add then
        call BlzSetAbilityRealLevelField(ab, f, lv - 1, b * SS_Mul + add)
    endif
    return (b * SS_Mul + add) / b
endfunction

// a cap (max damage) grows in proportion
function SS_Cap takes ability ab, integer id, integer lv, integer slot, abilityreallevelfield f, real r returns nothing
    local real b = SS_Base(ab, id, lv, slot, f)
    if b > 0.0 and BlzGetAbilityRealLevelField(ab, f, lv - 1) != b * r then
        call BlzSetAbilityRealLevelField(ab, f, lv - 1, b * r)
    endif
endfunction

function SS_Update takes unit u, integer i returns nothing
    local integer id = SS_Id[i]
    local integer lv = GetUnitAbilityLevel(u, id)
    local integer k = SS_K[i]
    local ability ab
    local real m
    local real c = 1.0
    local real r = 1.0
    if lv <= 0 then
        return
    endif
    set ab = BlzGetUnitAbility(u, id)
    if ab == null then
        return
    endif
    set m = SS_Main(u)
    if BlzGetAbilityIntegerField(ab, ABILITY_IF_LEVELS) <= 1 or SS_Ult[i] then
        set c = 2.0
    endif
    // the altar and tavern heroes (bz_data.py): Blizzard's number x their multiplier, and a bigger share of the
    // main attribute
    set SS_Mul = 1.0
    if SS_Bz(GetUnitTypeId(u)) then
        set SS_Mul = SS_F[i]
        if c > 1.5 then
            set c = @BZ_C_ULT@
        else
            set c = @BZ_C@
        endif
    endif
//@@KINDS@@
    set ab = null
endfunction

function SS_Hero takes unit u returns nothing
    local integer i = 0
    loop
        exitwhen i >= SS_N
        call SS_Update(u, i)
        set i = i + 1
    endloop
endfunction

function SS_Sweep takes nothing returns nothing
    local unit u
    call GroupEnumUnitsInRect(SS_Enum, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(SS_Enum)
        exitwhen u == null
        call GroupRemoveUnit(SS_Enum, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and GetWidgetLife(u) > 0.405 then
            call SS_Hero(u)
        endif
    endloop
endfunction

function SS_OnCast takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer i = LoadInteger(SS_HT, GetSpellAbilityId(), 0) - 1
    if i >= 0 and IsUnitType(u, UNIT_TYPE_HERO) then
        call SS_Update(u, i)
    endif
    set u = null
endfunction

function SS_OnLearn takes nothing returns nothing
    call SS_Hero(GetTriggerUnit())
endfunction

// the line under the spell's tooltip (once per level)
function SS_Tips takes integer i returns nothing
    local integer l = 0
    local string t
    local string s = SS_Tip[i]
    local integer n = StringLength(s)
    if n == 0 then
        return
    endif
    loop
        exitwhen l > 3
        set t = BlzGetAbilityExtendedTooltip(SS_Id[i], l)
        if t != null and t != "" and SubString(t, StringLength(t) - n, StringLength(t)) != s then
            call BlzSetAbilityExtendedTooltip(SS_Id[i], t + s, l)
        endif
        set l = l + 1
    endloop
endfunction

function SS_Init takes nothing returns nothing
    local trigger t
    local integer i = 0
    set SS_HT = InitHashtable()
    set SS_Enum = CreateGroup()
    call SS_Data()
    loop
        exitwhen i >= SS_N
        call SaveInteger(SS_HT, SS_Id[i], 0, i + 1)
        call SS_Tips(i)
        set i = i + 1
    endloop
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CAST)
    call TriggerAddAction(t, function SS_OnCast)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function SS_OnLearn)
    call TimerStart(CreateTimer(), 2.0, true, function SS_Sweep)
    set t = null
endfunction
