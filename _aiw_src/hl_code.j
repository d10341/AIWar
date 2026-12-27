//---------------------------------------------------------------------------
//  Hero limit, whatever the source (altar, Tavern, the three Halls, AI recruits):
//  town hall tier 1 = 1 hero, tier 2 = 2 heroes, tier 3 = 3 heroes. Dead heroes
//  waiting for revival count. A hero over the limit is removed and refunded.
//  A refunded hero is removed a moment later (HL_Remove), not inside the train /
//  sell event: removed there, the altar and the Halls never offered it again
//  (Void tests, 2026-12-20; the game's own count of the type was already 0). A
//  hero sold by a Hall goes back into that Hall's stock. Globals: hl_globals.j.
//  The refund is only the fallback now: every hero also requires the upgrade RHL1
//  "Free Hero Slot" (hl_data.py), which HL_Update gives a player while they may
//  add a hero and takes away at the limit, so the game greys the hero buttons
//  out itself. Heroes queued or training at an altar count as heroes. A hero
//  order is checked the moment it is given (HL_OnOrder): past the limit it is
//  cancelled a moment later (the game gives the gold back), so no hero is
//  trained past the limit - quick clicks had queued three (Void test 6).
//  The game calls every id with a capital first letter a hero's, so researches
//  ('R...') and items ('I...') looked like heroes to HL_OnOrder: they were counted
//  as heroes in training, or cancelled at the limit (Highborne test 1,
//  2026-12-21). Only ids starting with H, O, U, E or N are heroes here. An order
//  the game refuses (not enough gold or lumber) takes nothing from the player: it
//  is not counted, and no cancel of ours goes out for it (HL_Took).
//  A counted order does not close the slot inside the order event: the game
//  checks the hero's requirements (RHL1) after the event, so the hero that
//  filled the last slot was refused every time (Highborne test 2: no third
//  hero; the AI never got its first hero at tier 1). HL_DoVerify updates the
//  slot a moment later. Computer players' orders are not counted here: their
//  hero orders come every two seconds, often without the gold, while they spend
//  on other things in the same moment; they are checked at TRAIN_START, where a
//  hero past the limit is already paid for and is always cancelled (paid = true).
//  Heroes cost what they cost in the stock melee maps (2026-12-27): 425 gold, 100 lumber, 5 food at an altar, 425 and 135 at
//  the Tavern and the Halls (hl_data.py), and the first one is free: every player starts with the hero token the melee
//  start gives (HL_Tokens), and the game takes it instead of the gold and the lumber wherever he gets his first hero.
//  The Void halls (vd_data.py: uV21 Nethershrine, uV22 The Great Rift) and the Highborne halls (hb_data.py:
//  hB21 Spire of Eternity, hB22 Palace of Zin-Azshari) are tier 2 and 3; so are the Naga ones (ng_data.py: nG21
//  Queen's Court, nG22 The Eternal Palace) and those of the Nerubians (nb_data.py: nN21 Spider Hold, nN22 Throne of the
//  Spider King).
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
            if id == 'hcas' or id == 'ofrt' or id == 'unp2' or id == 'etoe' or id == 'uV22' or id == 'hB22' or id == 'nG22' or id == 'nN22' or id == 'hE22' then
                set tier = 3
            elseif tier < 2 and (id == 'hkee' or id == 'ostr' or id == 'unp1' or id == 'etoa' or id == 'uV21' or id == 'hB21' or id == 'nG21' or id == 'nN21' or id == 'hE21') then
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

// units of a type the player really has (a dead hero waiting for revival is still there); id 0 = every hero
function HL_Real takes integer p, integer id returns integer
    local group gr = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if GetUnitTypeId(u) == id or (id == 0 and IsUnitType(u, UNIT_TYPE_HERO)) then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return n
endfunction

// an altar's hero queue (HL_HT, by the altar's handle): 0 = heroes queued or training there, 1 = cancels of ours not
// back yet as TRAIN_CANCEL, 2 = HL_Ticks of the last hero order or train event, 3 = 1 when a hero started training
// there since the last counted order
function HL_TrainEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
        call GroupRemoveUnit(HL_Altars, u)
        call FlushChildHashtable(HL_HT, k)
    elseif GetPlayerId(GetOwningPlayer(u)) == HL_UP then
        if LoadInteger(HL_HT, k, 0) > 0 and HL_Ticks - LoadInteger(HL_HT, k, 2) > 2400 then
            // four minutes without a hero event there: an order that never made it into the queue
            call SaveInteger(HL_HT, k, 0, 0)
        endif
        set HL_UN = HL_UN + LoadInteger(HL_HT, k, 0)
    endif
    set u = null
endfunction

function HL_InTraining takes integer p returns integer
    set HL_UP = p
    set HL_UN = 0
    call ForGroup(HL_Altars, function HL_TrainEach)
    return HL_UN
endfunction

// a free place for one hero more (one in training has taken his already)
function HL_CanAdd takes integer p returns boolean
    return HL_Count(p) + HL_InTraining(p) < HL_Allowed(p)
endfunction

// the hero token of the melee start: one hero without gold or lumber, whatever the race and wherever he comes from
function HL_Tokens takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS, bj_MELEE_STARTING_HERO_TOKENS)
        endif
        set HL_Tok[p] = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS)
        set p = p + 1
    endloop
endfunction

function HL_Free takes integer p returns boolean
    return GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS) > 0
endfunction

// has the player an altar? (a Tavern hires to nobody without one, and a fallen hero comes back there)
function HL_Altar takes integer p returns boolean
    local group gr = CreateGroup()
    local unit u
    local integer id
    local boolean ok = false
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set id = GetUnitTypeId(u)
        if (id == 'halt' or id == 'oalt' or id == 'eate' or id == 'uaod' or id == 'uV26' or id == 'hB26' or id == 'nG26' or id == 'nN24' or id == 'hE24') and GetWidgetLife(u) > 0.405 then
            set ok = true
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return ok
endfunction

// the hero slot (hl_data.py, RHL1): researched while the player may add a hero; at the limit the game greys out
// the hero buttons of the altar and the Halls
function HL_Update takes integer p returns nothing
    local integer n
    local integer t
    local integer tier
    local integer lv
    if p < 0 or p >= 12 then
        return
    endif
    set n = HL_Count(p)
    set t = HL_InTraining(p)
    set tier = HL_Allowed(p)
    set lv = GetPlayerTechCount(Player(p), 'RHL1', true)
    if n + t < tier then
        if lv < 1 then
            call SetPlayerTechResearched(Player(p), 'RHL1', 1)
        endif
    elseif lv > 0 then
        call BlzDecPlayerTechResearched(Player(p), 'RHL1', lv)
    endif
    set HL_Tok[p] = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS)
    if HL_Tok[p] > 0 then
        // (a token in hand: no free hero is in training)
        set HL_Gift[p] = false
    endif
    if HL_Debug and (lv > 0) != (n + t < tier) then
        set HL_Note = "hero slot p" + I2S(p) + " now " + I2S(GetPlayerTechCount(Player(p), 'RHL1', true)) + " (heroes " + I2S(n) + ", queued " + I2S(t) + ", tier " + I2S(tier) + ")"
        call ExecuteFunc(HL_NoteFn)
    endif
endfunction

// one player every 0.1 s: the slot follows hall upgrades, lost halls and heroes other scripts add or remove
function HL_Tick takes nothing returns nothing
    set HL_Ticks = HL_Ticks + 1
    call HL_Update(HL_Next)
    set HL_Next = HL_Next + 1
    if HL_Next >= 12 then
        set HL_Next = 0
    endif
endfunction

// the debug map's check, half a second after a refund: with the slot open for a moment, can the altar train that
// hero again? If not, can it with the type limit one higher (the game still counting the removed hero)?
function HL_ProbeTry takes unit a, integer id returns boolean
    local boolean ok = IssueImmediateOrderById(a, id)
    if ok then
        call SaveInteger(HL_HT, GetHandleId(a), 1, LoadInteger(HL_HT, GetHandleId(a), 1) + 1)
        call GroupAddUnit(HL_Altars, a)
        call IssueImmediateOrderById(a, 851976)
    endif
    return ok
endfunction

function HL_Probe takes nothing returns nothing
    local integer i = 0
    local integer p
    local integer id
    local integer mx
    local string r
    set HL_Probing = true
    loop
        exitwhen i >= HL_QN
        set p = HL_QP[i]
        set id = HL_QId[i]
        set r = ""
        if HL_QA[i] != null and GetWidgetLife(HL_QA[i]) > 0.405 then
            call SetPlayerTechResearched(Player(p), 'RHL1', 1)
            if HL_ProbeTry(HL_QA[i], id) then
                set r = "; " + GetUnitName(HL_QA[i]) + " can train it again"
            else
                set mx = GetPlayerTechMaxAllowed(Player(p), id)
                call SetPlayerTechMaxAllowed(Player(p), id, mx + 1)
                if HL_ProbeTry(HL_QA[i], id) then
                    set r = "; " + GetUnitName(HL_QA[i]) + " could not train it, with type max " + I2S(mx + 1) + " it can (kept)"
                else
                    call SetPlayerTechMaxAllowed(Player(p), id, mx)
                    set r = "; " + GetUnitName(HL_QA[i]) + " cannot train it, not even with type max " + I2S(mx + 1)
                endif
            endif
        endif
        set HL_Note = "refund " + GetObjectName(id) + " p" + I2S(p) + ": game count " + I2S(GetPlayerTechCount(Player(p), id, true)) + ", real " + I2S(HL_Real(p, id)) + ", type max " + I2S(GetPlayerTechMaxAllowed(Player(p), id)) + ", heroes " + I2S(HL_Real(p, 0)) + ", food " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)) + "/" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP)) + r
        call ExecuteFunc(HL_NoteFn)
        set HL_QA[i] = null
        set i = i + 1
    endloop
    set HL_Probing = false
    set i = 0
    loop
        exitwhen i >= HL_QN
        call HL_Update(HL_QP[i])
        set i = i + 1
    endloop
    set HL_QN = 0
endfunction

// a moment after the refund: the hero goes, a Hall gets it back in stock
function HL_Remove takes nothing returns nothing
    local integer i = 0
    local integer id
    loop
        exitwhen i >= HL_N
        set id = GetUnitTypeId(HL_U[i])
        call RemoveUnit(HL_U[i])
        if HL_Shop[i] and HL_Src[i] != null then
            call AddUnitToStock(HL_Src[i], HL_Id[i], 1, 1)
        endif
        if HL_Debug and HL_QN < 64 then
            set HL_QP[HL_QN] = HL_P[i]
            set HL_QId[HL_QN] = HL_Id[i]
            set HL_QA[HL_QN] = null
            if not HL_Shop[i] then
                set HL_QA[HL_QN] = HL_Src[i]
            endif
            set HL_QN = HL_QN + 1
        endif
        set HL_U[i] = null
        set HL_Src[i] = null
        call HL_Update(HL_P[i])
        set i = i + 1
    endloop
    set HL_N = 0
    if HL_Debug then
        if HL_T2 == null then
            set HL_T2 = CreateTimer()
        endif
        call TimerStart(HL_T2, 0.5, false, function HL_Probe)
    endif
endfunction

function HL_Check takes unit u returns nothing
    local integer p
    local integer allowed
    local integer l = 100
    local string back
    if u == null or not IsUnitType(u, UNIT_TYPE_HERO) or IsUnitIllusion(u) then
        return
    endif
    set p = GetPlayerId(GetOwningPlayer(u))
    if p >= 12 then
        return
    endif
    set allowed = HL_Allowed(p)
    if HL_Count(p) > allowed then
        // he gets back what the hero took: the token of the free hero, or the price of an altar / of a Tavern
        if HL_Gift[p] then
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS) + 1)
            set back = "the next hero is free"
        else
            if HL_Sold then
                set l = 135
            endif
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) + 425)
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER) + l)
            set back = "425 gold, " + I2S(l) + " lumber"
        endif
        call MsgTo(Player(p), "|cffff4040Hero limit:|r your town hall tier allows |cffffcc00" + I2S(allowed) + "|r hero(es) (tier 1 = 1, tier 2 = 2, tier 3 = 3, dead heroes count). " + GetUnitName(u) + " was refunded (" + back + ").")
        if HL_N < 64 then
            set HL_U[HL_N] = u
            set HL_P[HL_N] = p
            set HL_Id[HL_N] = GetUnitTypeId(u)
            set HL_Src[HL_N] = HL_From
            set HL_Shop[HL_N] = HL_Sold
            set HL_N = HL_N + 1
            if HL_T == null then
                set HL_T = CreateTimer()
            endif
            call TimerStart(HL_T, 0.0, false, function HL_Remove)
        else
            call RemoveUnit(u)
        endif
    endif
endfunction

// did an order take gold or lumber since the moment it was given (g, l)? A queued hero is paid at once; an order
// the game refused (not enough gold, lumber or food, a full queue) took nothing
function HL_Took takes unit a, integer g, integer l returns boolean
    local player pl = GetOwningPlayer(a)
    local boolean took = GetPlayerState(pl, PLAYER_STATE_RESOURCE_GOLD) < g or GetPlayerState(pl, PLAYER_STATE_RESOURCE_LUMBER) < l
    set pl = null
    return took
endfunction

// the same for a hero: the first one takes the token (t of them at the order) and neither gold nor lumber
function HL_Paid takes unit a, integer g, integer l, integer t returns boolean
    return GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_HERO_TOKENS) < t or HL_Took(a, g, l)
endfunction

// a hero ordered past the limit: cancelled a moment later - the newest item of a queue is the one a cancel takes.
// An order the game refused queued nothing: a cancel would take another item, so none goes out
function HL_DoCancel takes nothing returns nothing
    local integer i = 0
    local integer k
    loop
        exitwhen i >= HL_CN
        if HL_CA[i] != null and GetWidgetLife(HL_CA[i]) > 0.405 then
            if HL_Paid(HL_CA[i], HL_CG[i], HL_CL[i], HL_CT[i]) then
                call IssueImmediateOrderById(HL_CA[i], 851976)
                call MsgTo(GetOwningPlayer(HL_CA[i]), "|cffff4040Hero limit:|r your town hall tier allows no more heroes (tier 1 = 1, tier 2 = 2, tier 3 = 3, dead heroes and heroes in training count). The extra hero was cancelled.")
            else
                set k = GetHandleId(HL_CA[i])
                if LoadInteger(HL_HT, k, 1) > 0 then
                    call SaveInteger(HL_HT, k, 1, LoadInteger(HL_HT, k, 1) - 1)
                endif
            endif
        endif
        set HL_CA[i] = null
        set i = i + 1
    endloop
    set HL_CN = 0
endfunction

// paid: the hero is already in the queue (TRAIN_START), so the cancel always goes out; otherwise (an order past the
// limit) it goes out only if the game took the order all the same
function HL_Cancel takes unit a, boolean paid returns nothing
    local integer k = GetHandleId(a)
    if HL_CN < 64 then
        call SaveInteger(HL_HT, k, 1, LoadInteger(HL_HT, k, 1) + 1)
        call GroupAddUnit(HL_Altars, a)
        set HL_CA[HL_CN] = a
        set HL_CG[HL_CN] = GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_GOLD)
        if paid then
            set HL_CG[HL_CN] = 2147483647
        endif
        set HL_CL[HL_CN] = GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_LUMBER)
        set HL_CT[HL_CN] = GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_HERO_TOKENS)
        set HL_CN = HL_CN + 1
        if HL_T3 == null then
            set HL_T3 = CreateTimer()
        endif
        call TimerStart(HL_T3, 0.0, false, function HL_DoCancel)
    endif
endfunction

function HL_Event takes string what, unit a, integer id returns nothing
    local integer k = GetHandleId(a)
    if HL_Debug then
        set HL_Note = what + " " + GetObjectName(id) + " at " + GetUnitName(a) + " p" + I2S(GetPlayerId(GetOwningPlayer(a))) + ": slot " + I2S(GetPlayerTechCount(GetOwningPlayer(a), 'RHL1', true)) + ", queued here " + I2S(LoadInteger(HL_HT, k, 0)) + ", our cancels due " + I2S(LoadInteger(HL_HT, k, 1))
        call ExecuteFunc(HL_NoteFn)
    endif
endfunction

// a counted hero order, checked a moment later: refused by the game (it took no gold, lumber or token), it is not counted
function HL_DoVerify takes nothing returns nothing
    local integer i = 0
    local integer k
    loop
        exitwhen i >= HL_VN
        set k = GetHandleId(HL_VA[i])
        if HL_VA[i] != null and GetPlayerState(GetOwningPlayer(HL_VA[i]), PLAYER_STATE_RESOURCE_HERO_TOKENS) < HL_VT[i] then
            set HL_Gift[GetPlayerId(GetOwningPlayer(HL_VA[i]))] = true
        endif
        if HL_VA[i] != null and not HL_Paid(HL_VA[i], HL_VG[i], HL_VL[i], HL_VT[i]) and LoadInteger(HL_HT, k, 3) == 0 then
            if LoadInteger(HL_HT, k, 0) > 0 then
                call SaveInteger(HL_HT, k, 0, LoadInteger(HL_HT, k, 0) - 1)
            endif
            call HL_Event("hero order refused by the game (gold, lumber or food), not counted", HL_VA[i], HL_VId[i])
        endif
        if HL_VA[i] != null then
            call HL_Update(GetPlayerId(GetOwningPlayer(HL_VA[i])))
        endif
        set HL_VA[i] = null
        set i = i + 1
    endloop
    set HL_VN = 0
endfunction

function HL_Verify takes unit a, integer id returns nothing
    if HL_VN < 64 then
        set HL_VA[HL_VN] = a
        set HL_VId[HL_VN] = id
        set HL_VG[HL_VN] = GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_GOLD)
        set HL_VL[HL_VN] = GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_LUMBER)
        set HL_VT[HL_VN] = GetPlayerState(GetOwningPlayer(a), PLAYER_STATE_RESOURCE_HERO_TOKENS)
        set HL_VN = HL_VN + 1
        if HL_T4 == null then
            set HL_T4 = CreateTimer()
        endif
        call TimerStart(HL_T4, 0.0, false, function HL_DoVerify)
    endif
endfunction

function HL_OnSell takes nothing returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(GetSoldUnit()))
    local boolean gift = HL_Gift[p]
    set HL_From = GetSellingUnit()
    set HL_Sold = true
    // hired with the token? (HL_Tok is what he had before the sale)
    set HL_Gift[p] = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS) < HL_Tok[p]
    call HL_Check(GetSoldUnit())
    set HL_Gift[p] = gift
    set HL_From = null
    if IsUnitType(GetSoldUnit(), UNIT_TYPE_HERO) then
        call HL_Update(p)
    endif
endfunction

function HL_OnTrain takes nothing returns nothing
    local unit u = GetTrainedUnit()
    local integer k
    set HL_From = GetTriggerUnit()
    set HL_Sold = false
    if IsUnitType(u, UNIT_TYPE_HERO) then
        set k = GetHandleId(HL_From)
        if LoadInteger(HL_HT, k, 0) > 0 then
            call SaveInteger(HL_HT, k, 0, LoadInteger(HL_HT, k, 0) - 1)
        endif
        call SaveInteger(HL_HT, k, 2, HL_Ticks)
        call HL_Event("hero train finish", HL_From, GetUnitTypeId(u))
    endif
    call HL_Check(u)
    if IsUnitType(u, UNIT_TYPE_HERO) then
        set HL_Gift[GetPlayerId(GetOwningPlayer(u))] = false
        call HL_Update(GetPlayerId(GetOwningPlayer(u)))
    endif
    set HL_From = null
    set u = null
endfunction

// a hero ordered at a building: counted at once (the slot closes before a second click), or cancelled past the limit
function HL_OnOrder takes nothing returns boolean
    local unit a
    local integer id = GetIssuedOrderId()
    local integer c = id / 0x1000000
    local integer p
    local integer k
    local integer n
    local integer q
    local integer tier
    // a hero id starts with H, O, U, E or N (72, 79, 85, 69, 78): a research ('R...') or an item ('I...') also has a
    // capital first letter, and IsUnitIdType called those heroes
    if HL_Probing or not (c == 72 or c == 79 or c == 85 or c == 69 or c == 78) or not IsUnitIdType(id, UNIT_TYPE_HERO) then
        return false
    endif
    set a = GetTriggerUnit()
    set p = GetPlayerId(GetOwningPlayer(a))
    if p >= 12 or GetPlayerController(Player(p)) != MAP_CONTROL_USER or not IsUnitType(a, UNIT_TYPE_STRUCTURE) or HL_Real(p, id) > 0 then
        // not a human player's building, or that hero is there (dead): a revive, not a new hero
        set a = null
        return false
    endif
    set k = GetHandleId(a)
    set n = HL_Count(p)
    set q = HL_InTraining(p)
    set tier = HL_Allowed(p)
    call GroupAddUnit(HL_Altars, a)
    call SaveInteger(HL_HT, k, 2, HL_Ticks)
    if n + q >= tier then
        // past the limit: the slot closes now, so the game itself refuses this order; a cancel goes out only if the
        // order was taken all the same (HL_DoCancel)
        call HL_Cancel(a, false)
        call HL_Event("hero order past the limit, cancel (heroes " + I2S(n) + ", queued " + I2S(q) + ", tier " + I2S(tier) + ")", a, id)
        call HL_Update(p)
    else
        // counted at once (a second click sees it), the slot updated by HL_DoVerify once the game took the order
        call SaveInteger(HL_HT, k, 0, LoadInteger(HL_HT, k, 0) + 1)
        call SaveInteger(HL_HT, k, 3, 0)
        call HL_Verify(a, id)
        call HL_Event("hero order (heroes " + I2S(n) + ", queued before " + I2S(q) + ", tier " + I2S(tier) + ")", a, id)
    endif
    set a = null
    return false
endfunction

function HL_OnTrainStart takes nothing returns nothing
    local unit a = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(a))
    local integer k = GetHandleId(a)
    if not HL_Probing and p < 12 and IsUnitIdType(GetTrainedUnitType(), UNIT_TYPE_HERO) then
        call GroupAddUnit(HL_Altars, a)
        call SaveInteger(HL_HT, k, 2, HL_Ticks)
        call SaveInteger(HL_HT, k, 3, 1)
        if LoadInteger(HL_HT, k, 0) < 1 then
            // an order HL_OnOrder did not see (a computer player's): checked now
            if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS) < HL_Tok[p] then
                set HL_Gift[p] = true
            endif
            if HL_Count(p) + HL_InTraining(p) >= HL_Allowed(p) then
                call HL_Cancel(a, true)
            else
                call SaveInteger(HL_HT, k, 0, 1)
            endif
        endif
        call HL_Event("hero train start", a, GetTrainedUnitType())
        call HL_Update(p)
    endif
    set a = null
endfunction

function HL_OnTrainCancel takes nothing returns nothing
    local unit a = GetTriggerUnit()
    local integer k = GetHandleId(a)
    if IsUnitIdType(GetTrainedUnitType(), UNIT_TYPE_HERO) then
        if LoadInteger(HL_HT, k, 1) > 0 then
            call SaveInteger(HL_HT, k, 1, LoadInteger(HL_HT, k, 1) - 1)
        elseif LoadInteger(HL_HT, k, 0) > 0 then
            call SaveInteger(HL_HT, k, 0, LoadInteger(HL_HT, k, 0) - 1)
        endif
        call SaveInteger(HL_HT, k, 2, HL_Ticks)
        call HL_Event("hero train cancel", a, GetTrainedUnitType())
        call HL_Update(GetPlayerId(GetOwningPlayer(a)))
    endif
    set a = null
endfunction

// a hall built, upgraded or lost changes the tier
function HL_OnBuilding takes nothing returns nothing
    if IsUnitType(GetTriggerUnit(), UNIT_TYPE_STRUCTURE) then
        call HL_Update(GetPlayerId(GetOwningPlayer(GetTriggerUnit())))
    endif
endfunction

function HL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function HL_OnSell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerAddAction(t, function HL_OnTrain)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(t, Condition(function HL_OnOrder))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_START)
    call TriggerAddAction(t, function HL_OnTrainStart)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_CANCEL)
    call TriggerAddAction(t, function HL_OnTrainCancel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_UPGRADE_FINISH)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function HL_OnBuilding)
    call TimerStart(CreateTimer(), 0.1, true, function HL_Tick)
    set t = null
endfunction
