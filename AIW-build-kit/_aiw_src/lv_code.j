//===========================================================================
//  Hero level 20 (lv_data.py raises the cap). From level 11 every level gives one ATTRIBUTE POINT: the hero gets a
//  hidden spell book (A4S0) with one button for its main attribute (A4S1 str / A4S2 agi / A4S3 int); each click
//  adds +2 to it for good. The button's level is the number of points left. Computer players spend theirs at once.
//  Alexstrasza earns soul points instead (her Soul Codex), so she is left out.
//  Hashtable: hero 0 = highest level already counted, 1 = points spent
//===========================================================================
function LV_Attr takes unit h returns integer
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        return 'A4S1'
    elseif pa == 3 then
        return 'A4S2'
    endif
    return 'A4S3'
endfunction

function LV_Spend takes unit h returns nothing
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        call SetHeroStr(h, GetHeroStr(h, false) + 2, true)
    elseif pa == 3 then
        call SetHeroAgi(h, GetHeroAgi(h, false) + 2, true)
    else
        call SetHeroInt(h, GetHeroInt(h, false) + 2, true)
    endif
endfunction

function LV_Refresh takes unit h returns nothing
    local integer key = GetHandleId(h)
    local integer pts = IMinBJ(GetHeroLevel(h), 20) - 10 - LoadInteger(LV_HT, key, 1)
    local integer ab = LV_Attr(h)
    if pts > 0 and GetPlayerController(GetOwningPlayer(h)) != MAP_CONTROL_USER then
        loop
            exitwhen pts <= 0
            call LV_Spend(h)
            set pts = pts - 1
        endloop
        call SaveInteger(LV_HT, key, 1, IMinBJ(GetHeroLevel(h), 20) - 10)
    endif
    if pts > 0 then
        if GetUnitAbilityLevel(h, 'A4S0') == 0 then
            call UnitAddAbility(h, 'A4S0')
            call UnitMakeAbilityPermanent(h, true, 'A4S0')
        endif
        if GetUnitAbilityLevel(h, ab) == 0 then
            call UnitAddAbility(h, ab)
            call UnitMakeAbilityPermanent(h, true, ab)
        endif
        if GetUnitAbilityLevel(h, ab) != pts then
            call SetUnitAbilityLevel(h, ab, pts)
        endif
    else
        call UnitRemoveAbility(h, ab)
        call UnitRemoveAbility(h, 'A4S0')
    endif
endfunction

function LV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer key = GetHandleId(h)
    local integer lv = GetHeroLevel(h)
    local integer done = LoadInteger(LV_HT, key, 0)
    local integer n
    if GetUnitTypeId(h) != 'H0AL' then
        if done < 10 then
            set done = 10
        endif
        if lv > done then
            // the engine's skill points of these levels are not needed: nothing is left to learn
            set n = IMinBJ(GetHeroSkillPoints(h), lv - done)
            if n > 0 then
                call UnitModifySkillPoints(h, -n)
            endif
            call SaveInteger(LV_HT, key, 0, lv)
        endif
        if lv > 10 then
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_OnSpell takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer a = GetSpellAbilityId()
    if a == 'A4S1' or a == 'A4S2' or a == 'A4S3' then
        if GetUnitAbilityLevel(h, a) > 0 then
            call LV_Spend(h)
            call SaveInteger(LV_HT, GetHandleId(h), 1, LoadInteger(LV_HT, GetHandleId(h), 1) + 1)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Levelup\\LevelupCaster.mdl", h, "origin"))
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    set LV_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function LV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function LV_OnSpell)
    set t = null
endfunction
