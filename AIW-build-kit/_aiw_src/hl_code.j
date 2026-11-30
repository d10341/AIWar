//---------------------------------------------------------------------------
//  Hero limit, whatever the source (altar, Tavern, the three Halls, AI recruits):
//  town hall tier 1 = 1 hero, tier 2 = 2 heroes, tier 3 = 3 heroes. Dead heroes
//  waiting for revival count. A hero over the limit is removed and refunded.
//---------------------------------------------------------------------------
function HL_Allowed takes integer p returns integer
    local group gr = CreateGroup()
    local unit u
    local integer id
    local integer tier = 1
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if GetWidgetLife(u) > 0.405 then
            set id = GetUnitTypeId(u)
            if id == 'hcas' or id == 'ofrt' or id == 'unp2' or id == 'etoe' then
                set tier = 3
            elseif tier < 2 and (id == 'hkee' or id == 'ostr' or id == 'unp1' or id == 'etoa') then
                set tier = 2
            endif
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return tier
endfunction

function HL_Count takes integer p returns integer
    local group gr = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and not IsUnitHidden(u) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return n
endfunction

function HL_CanAdd takes integer p returns boolean
    return HL_Count(p) < HL_Allowed(p)
endfunction

function HL_Check takes unit u returns nothing
    local integer p
    local integer allowed
    if u == null or not IsUnitType(u, UNIT_TYPE_HERO) or IsUnitIllusion(u) then
        return
    endif
    set p = GetPlayerId(GetOwningPlayer(u))
    if p >= 12 then
        return
    endif
    set allowed = HL_Allowed(p)
    if HL_Count(p) > allowed then
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) + 425)
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER) + 100)
        call MsgTo(Player(p), "|cffff4040Hero limit:|r your town hall tier allows |cffffcc00" + I2S(allowed) + "|r hero(es) (tier 1 = 1, tier 2 = 2, tier 3 = 3, dead heroes count). " + GetUnitName(u) + " was refunded (425 gold, 100 lumber).")
        call RemoveUnit(u)
    endif
endfunction

function HL_OnSell takes nothing returns nothing
    call HL_Check(GetSoldUnit())
endfunction

function HL_OnTrain takes nothing returns nothing
    call HL_Check(GetTrainedUnit())
endfunction

function HL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function HL_OnSell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerAddAction(t, function HL_OnTrain)
    set t = null
endfunction
