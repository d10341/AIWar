//===========================================================================
//  Hero level 20 (lv_data.py raises the cap). From level 11 every level gives one ATTRIBUTE POINT: the hero gets a
//  hidden spell book (A4S0) with three buttons, A4S1 str / A4S2 agi / A4S3 int (2026-12-05, user: spend the point on
//  any attribute, not only the main one); each click adds +2 to that attribute for good. The buttons' level is the
//  number of points left. Computer players spend theirs at once, on the main attribute.
//  Alexstrasza earns soul points instead (her Soul Codex), so she is left out.
//  Also the Racial Hero passive of the altar heroes (see LV_IsAltar below).
//  Hashtable: hero 0 = highest level already counted, 1 = points spent, 2 = Racial Hero bonus applied
//===========================================================================
function LV_AddMain takes unit h, integer n returns nothing
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        call SetHeroStr(h, GetHeroStr(h, false) + n, true)
    elseif pa == 3 then
        call SetHeroAgi(h, GetHeroAgi(h, false) + n, true)
    else
        call SetHeroInt(h, GetHeroInt(h, false) + n, true)
    endif
endfunction

function LV_Spend takes unit h returns nothing
    call LV_AddMain(h, 2)
endfunction

// a = the button clicked: A4S1 / A4S2 / A4S3
function LV_SpendOn takes unit h, integer a returns nothing
    if a == 'A4S1' then
        call SetHeroStr(h, GetHeroStr(h, false) + 2, true)
    elseif a == 'A4S2' then
        call SetHeroAgi(h, GetHeroAgi(h, false) + 2, true)
    else
        call SetHeroInt(h, GetHeroInt(h, false) + 2, true)
    endif
endfunction

function LV_SetButton takes unit h, integer ab, integer pts returns nothing
    if pts > 0 then
        if GetUnitAbilityLevel(h, ab) == 0 then
            call UnitAddAbility(h, ab)
            call UnitMakeAbilityPermanent(h, true, ab)
        endif
        if GetUnitAbilityLevel(h, ab) != pts then
            call SetUnitAbilityLevel(h, ab, pts)
        endif
    else
        call UnitRemoveAbility(h, ab)
    endif
endfunction

//---------------------------------------------------------------------------
//  Racial Hero: every hero of the 16 altar types (not an illusion) carries the passive A4R0 and gets +1 to its
//  main attribute for every 5 food its owner uses (0.2 per food; lv_data.RH_FOOD), applied as a tracked delta on
//  the base stat once a second, so it rises and falls with the food in use.  Hashtable: hero 2 = bonus applied
//---------------------------------------------------------------------------
function LV_IsAltar takes integer id returns boolean
    if id == 'Hpal' or id == 'Hamg' or id == 'Hmkg' or id == 'Hblm' then
        return true
    elseif id == 'Obla' or id == 'Ofar' or id == 'Otch' or id == 'Oshd' then
        return true
    elseif id == 'Udea' or id == 'Ulic' or id == 'Udre' or id == 'Ucrl' then
        return true
    endif
    return id == 'Edem' or id == 'Ekee' or id == 'Emoo' or id == 'Ewar'
endfunction

// 2026-12-12: the 8 tavern heroes get the same food bonus as 'Legendary Mercenary' (A4R1, lv_data.py)
function LV_IsTavern takes integer id returns boolean
    if id == 'Nalc' or id == 'Ntin' or id == 'Nfir' or id == 'Nngs' then
        return true
    endif
    return id == 'Nbrn' or id == 'Npbm' or id == 'Nplh' or id == 'Nbst'
endfunction

function LV_RHAdd takes unit u returns nothing
    local integer ab = 'A4R0'
    if u == null or IsUnitIllusion(u) or IsUnitInGroup(u, LV_RH) then
        return
    endif
    if LV_IsTavern(GetUnitTypeId(u)) then
        set ab = 'A4R1'
    elseif not LV_IsAltar(GetUnitTypeId(u)) then
        return
    endif
    call GroupAddUnit(LV_RH, u)
    if GetUnitAbilityLevel(u, ab) == 0 then
        call UnitAddAbility(u, ab)
        call UnitMakeAbilityPermanent(u, true, ab)
    endif
endfunction

function LV_RHOnEnter takes nothing returns nothing
    call LV_RHAdd(GetTriggerUnit())
endfunction

function LV_RHEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer key = GetHandleId(u)
    local integer d
    if GetUnitTypeId(u) == 0 then
        // removed from the game
        call GroupRemoveUnit(LV_RH, u)
        call FlushChildHashtable(LV_HT, key)
    elseif not IsUnitType(u, UNIT_TYPE_DEAD) then
        // (2026-12-23: Strength given to a fallen hero raised his life above 0, so the computer took him for alive and
        // never revived him; he now gets what is due when he is back)
        set d = GetPlayerState(GetOwningPlayer(u), PLAYER_STATE_RESOURCE_FOOD_USED) / 5 - LoadInteger(LV_HT, key, 2)
        if d != 0 then
            call LV_AddMain(u, d)
            call SaveInteger(LV_HT, key, 2, LoadInteger(LV_HT, key, 2) + d)
        endif
    endif
    set u = null
endfunction

function LV_RHTick takes nothing returns nothing
    call ForGroup(LV_RH, function LV_RHEach)
endfunction

function LV_RHFirst takes nothing returns nothing
    call LV_RHAdd(GetEnumUnit())
endfunction

function LV_Refresh takes unit h returns nothing
    local integer key = GetHandleId(h)
    local integer pts = IMinBJ(GetHeroLevel(h), 20) - 10 - LoadInteger(LV_HT, key, 1)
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
    endif
    call LV_SetButton(h, 'A4S1', pts)
    call LV_SetButton(h, 'A4S2', pts)
    call LV_SetButton(h, 'A4S3', pts)
    if pts <= 0 then
        call UnitRemoveAbility(h, 'A4S0')
    endif
endfunction

function LV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer key = GetHandleId(h)
    local integer lv = GetHeroLevel(h)
    local integer done = LoadInteger(LV_HT, key, 0)
    local integer n
    // Alexstrasza (and her dragon forms H0AD / H0AF: MapGen dragonform.py) spends her points in the Soul Codex.
    // Deathwing (MapGen heroes13.py, 2026-12-11 rework) learns hero skills like every hero: attribute points from 11
    if GetUnitTypeId(h) != 'H0AL' and GetUnitTypeId(h) != 'H0AD' and GetUnitTypeId(h) != 'H0AF' then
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
            call LV_SpendOn(h, a)
            call SaveInteger(LV_HT, GetHandleId(h), 1, LoadInteger(LV_HT, GetHandleId(h), 1) + 1)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Levelup\\LevelupCaster.mdl", h, "origin"))
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local group g
    set LV_HT = InitHashtable()
    // Xal'atath's swap to a new Forsaken hero (MapGen xalatath.j XL_FsSwap) moves her keys 0 / 1 through this
    set XL_LvHT = LV_HT
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function LV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function LV_OnSpell)
    // Racial Hero: heroes trained from now on, those already on the map, and the once-a-second food tick
    set LV_RH = CreateGroup()
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function LV_RHOnEnter)
    set g = CreateGroup()
    call GroupEnumUnitsInRect(g, GetPlayableMapRect(), null)
    call ForGroup(g, function LV_RHFirst)
    call DestroyGroup(g)
    call TimerStart(CreateTimer(), 1.0, true, function LV_RHTick)
    set g = null
    set t = null
endfunction
