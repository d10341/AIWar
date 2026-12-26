//===========================================================================
//  [AI TEST] and the test maps of the later races only (ra_debug.py): the computers of the new races write down what they do in
//  CustomMapData\AIWarAI\logN.txt. Chat: -vgo (camera to the next of them)  -vai (how they do)  -vpause (their
//  Blizzard AI script off / on, the map's own part goes on)
//===========================================================================
function RAD_Note takes nothing returns nothing
    call VD_Log(RA_Note)
endfunction

function RAD_Line takes string s returns nothing
    call VD_Log(s)
    if RAD_Show then
        call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 20.0, "|cffffcc00" + s + "|r")
    endif
endfunction

// the races as RA_Race numbers them
function RAD_Kin takes integer r returns string
    if r == 1 then
        return "the Void"
    elseif r == 2 then
        return "the Highborne"
    elseif r == 3 then
        return "the Naga"
    elseif r == 4 then
        return "the Nerubians"
    elseif r == 5 then
        return "the High Elves"
    endif
    return "none of the new races"
endfunction

function RAD_IsNew takes integer i returns boolean
    return VD_Is[i] or HB_Is[i] or NG_Is[i] or NB_Is[i] or HE_Is[i]
endfunction

function RAD_Give takes integer i, integer r returns nothing
    if r == 1 then
        set VD_Is[i] = true
    elseif r == 2 then
        set HB_Is[i] = true
    elseif r == 3 then
        set NG_Is[i] = true
    elseif r == 5 then
        set HE_Is[i] = true
    else
        set NB_Is[i] = true
    endif
endfunction

// what the lobby gave each slot, before the races are read from the handicaps
function RAD_Before takes nothing returns nothing
    local integer i = 0
    local string s
    loop
        exitwhen i > 11
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set s = "human"
            if GetPlayerController(Player(i)) == MAP_CONTROL_COMPUTER then
                set s = "computer, difficulty " + I2S(GetHandleId(GetAIDifficulty(Player(i))))
            endif
            call VD_Log("slot " + I2S(i) + " " + s + ", handicap " + R2S(GetPlayerHandicap(Player(i))) + ", race " + I2S(GetHandleId(GetPlayerRace(Player(i)))) + ", team " + I2S(GetPlayerTeam(Player(i))))
        endif
        set i = i + 1
    endloop
endfunction

function RAD_IsComp takes integer i returns boolean
    return GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(i)) == MAP_CONTROL_COMPUTER
endfunction

// no computer got one of the new races in the lobby: RAD_Most of them do here, enemies of the first human first
function RAD_Force takes nothing returns nothing
    local integer i = 0
    local integer pass = 0
    local integer team = -1
    local integer n = 0
    loop
        exitwhen i > 11
        if RAD_IsComp(i) then
            if RAD_IsNew(i) then
                call VD_Log("the lobby's Handicap chose the computers of the new races")
                return
            endif
        elseif team < 0 and GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            set team = GetPlayerTeam(Player(i))
        endif
        set i = i + 1
    endloop
    loop
        exitwhen pass > 1
        set i = 0
        loop
            exitwhen i > 11 or n >= RAD_Most
            if RAD_IsComp(i) and not RAD_IsNew(i) and (pass == 1 or GetPlayerTeam(Player(i)) != team) then
                call RAD_Give(i, ModuloInteger(RAD_First - 1 + n, RAD_Kins) + 1)
                set n = n + 1
            endif
            set i = i + 1
        endloop
        set pass = pass + 1
    endloop
    set RAD_Forced = true
    call VD_Log("no computer with a new race's Handicap: this test map gave the new races to " + I2S(n) + " computer(s)")
endfunction

function RAD_Order takes unit u returns string
    local integer o = GetUnitCurrentOrder(u)
    if o == 0 then
        return "none"
    endif
    return OrderId2String(o) + "=" + I2S(o)
endfunction

// one computer's report (RAD_P), about every 30 s and with -vai
function RAD_One takes nothing returns nothing
    local integer p = RAD_P
    local integer i = 0
    local integer k = 0
    local integer idle = 0
    local integer array n
    local real x = 0.0
    local real y = 0.0
    local string s
    local string q
    local unit u
    set RA_P = p
    set RA_L = RA_Lv[p]
    call RA_CountAll(p)
    call RA_FindMines(p)
    set q = "P" + I2S(p) + " "
    set s = ""
    loop
        exitwhen i >= RA_WN
        set n[RA_WJ[i]] = n[RA_WJ[i]] + 1
        if RA_WJ[i] == 1 and k < 10 then
            set k = k + 1
            set u = LoadUnitHandle(RA_HT, GetHandleId(RA_WU[i]), 2)
            set s = s + " " + RAD_Order(RA_WU[i]) + "/" + I2S(R2I(CM_Dist(GetUnitX(RA_WU[i]), GetUnitY(RA_WU[i]), GetUnitX(u), GetUnitY(u))))
            if IsUnitHidden(RA_WU[i]) then
                set s = s + "h"
            endif
        endif
        set i = i + 1
    endloop
    set i = GetPlayerState(Player(p), PLAYER_STATE_GOLD_GATHERED)
    set k = GetPlayerState(Player(p), PLAYER_STATE_LUMBER_GATHERED)
    call RAD_Line(q + "gold " + I2S(RA_Go) + " lumber " + I2S(RA_Lu) + " (gathered +" + I2S(i - RAD_G[p]) + " +" + I2S(k - RAD_W[p]) + ") food " + I2S(RA_FoodU) + "/" + I2S(RA_FoodC) + " army " + I2S(RA_ArmyF) + " hall " + I2S(RA_Tier) + " techs " + I2S(RA_Techs) + " buildings " + I2S(RA_BN) + "+" + I2S(RA_KN) + " mines " + I2S(RA_MN) + "/" + I2S(RA_MD))
    set RAD_G[p] = i
    set RAD_W[p] = k
    set k = 0
    set i = 0
    loop
        exitwhen i >= RA_VN
        if IsUnitInGroup(RA_VU[i], RA_Work) then
            set k = k + 1
        endif
        set i = i + 1
    endloop
    call RAD_Line(q + "workers " + I2S(RA_WN) + ": free " + I2S(n[0]) + " gold " + I2S(n[1]) + " lumber " + I2S(n[2]) + " build " + I2S(n[3]) + " mend " + I2S(n[4]) + " fleeing " + I2S(n[5]) + " walking to a new mine " + I2S(n[6]) + "; Voidlings or Tenders " + I2S(RA_VN) + " (" + I2S(k) + " at work)")
    if s != "" then
        call RAD_Line(q + "miners (order/distance):" + s)
    endif
    set i = 0
    loop
        exitwhen i >= RA_HN
        set u = RA_HU[i]
        call RAD_Line(q + GetUnitName(u) + " level " + I2S(GetHeroLevel(u)) + " points " + I2S(GetHeroSkillPoints(u)) + " life " + I2S(R2I(GetWidgetLife(u))) + " mana " + I2S(R2I(GetUnitState(u, UNIT_STATE_MANA))) + " " + RAD_Order(u) + " at " + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))))
        set i = i + 1
    endloop
    // the army as the commander sees it
    set k = 0
    set s = ""
    call GroupEnumUnitsOfPlayer(RA_G, Player(p), null)
    loop
        set u = FirstOfGroup(RA_G)
        exitwhen u == null
        call GroupRemoveUnit(RA_G, u)
        if CM_IsCombat(u) then
            set k = k + 1
            set x = x + GetUnitX(u)
            set y = y + GetUnitY(u)
            if GetUnitCurrentOrder(u) == 0 then
                set idle = idle + 1
            elseif s == "" then
                set s = RAD_Order(u)
            endif
        endif
    endloop
    if k > 0 then
        set x = x / I2R(k)
        set y = y / I2R(k)
    endif
    set i = awGrp[p]
    call RAD_Line(q + "army of " + I2S(k) + " (" + I2S(idle) + " idle, one does " + s + ") around " + I2S(R2I(x)) + "," + I2S(R2I(y)) + "; group " + I2S(i) + " " + AW_StateName(awGSt[i]) + " power " + I2S(R2I(awGPow[i])) + "; spells " + I2S(RAD_S[p]))
    set RAD_S[p] = 0
    set u = null
endfunction

function RAD_Tick takes nothing returns nothing
    set RAD_I = ModuloInteger(RAD_I + 1, 12)
    if RA_Race[RAD_I] > 0 then
        set RAD_P = RAD_I
        call ExecuteFunc("RAD_One")
    endif
endfunction

function RAD_OnSpell takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local integer p = GetPlayerId(GetOwningPlayer(u))
    if p < 12 and RA_Race[p] > 0 then
        set RAD_S[p] = RAD_S[p] + 1
        if IsUnitType(u, UNIT_TYPE_HERO) then
            call VD_Log("P" + I2S(p) + " " + GetUnitName(u) + " casts " + GetObjectName(GetSpellAbilityId()))
        endif
    endif
    set u = null
    return false
endfunction

function RAD_OnChat takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local player q = GetTriggerPlayer()
    local integer n = 0
    if s == "-vai" then
        set RAD_Show = true
        loop
            exitwhen n > 11
            if RA_Race[n] > 0 then
                set RAD_P = n
                call ExecuteFunc("RAD_One")
            endif
            set n = n + 1
        endloop
        set RAD_Show = false
    elseif s == "-vgo" then
        loop
            set RAD_Go = ModuloInteger(RAD_Go + 1, 12)
            set n = n + 1
            exitwhen n > 12 or RA_Race[RAD_Go] > 0
        endloop
        if RA_Race[RAD_Go] > 0 then
            if GetLocalPlayer() == q then
                call PanCameraToTimed(RA_HX[RAD_Go], RA_HY[RAD_Go], 0.0)
            endif
            call VD_Say(q, "P" + I2S(RAD_Go) + " " + GetPlayerName(Player(RAD_Go)) + ": " + RAD_Kin(RA_Race[RAD_Go]))
        else
            call VD_Say(q, "no computer plays one of the new races")
        endif
    elseif s == "-vpause" then
        set RAD_Pause = not RAD_Pause
        loop
            exitwhen n > 11
            if RA_Race[n] > 0 then
                call PauseCompAI(Player(n), RAD_Pause)
            endif
            set n = n + 1
        endloop
        if RAD_Pause then
            call RAD_Line("the AI scripts of the new races are paused")
            call VD_Say(q, "the AI scripts of the new races are paused")
        else
            call RAD_Line("the AI scripts of the new races run again")
            call VD_Say(q, "the AI scripts of the new races run again")
        endif
    endif
    set q = null
endfunction

function RAD_Hello takes nothing returns nothing
    local integer i = 0
    local string s = "[AI TEST] Computers of the new races:"
    loop
        exitwhen i > 11
        if RA_Race[i] > 0 then
            set s = s + "  " + GetPlayerName(Player(i)) + " (P" + I2S(i) + ") " + RAD_Kin(RA_Race[i])
        endif
        set i = i + 1
    endloop
    if RAD_Forced then
        set s = s + "  (no computer had the Handicap of a new race, so the map chose)"
    endif
    call VD_Log(s)
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 40.0, "|cffb080ff" + s + "|r")
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 40.0, "|cffb080ffChat: -vgo = look at the next one, -vsee = whole map, -vai = how they do. Every 15 s a log is written.|r")
endfunction

function RAD_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set RA_NoteFn = "RAD_Note"
    loop
        exitwhen i > 11
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-v", false)
        set i = i + 1
    endloop
    call TriggerAddAction(t, function RAD_OnChat)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function RAD_OnSpell))
    call TimerStart(CreateTimer(), 2.5, true, function RAD_Tick)
    call TimerStart(CreateTimer(), 10.0, false, function RAD_Hello)
    set t = null
endfunction
