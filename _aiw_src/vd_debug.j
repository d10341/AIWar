//===========================================================================
//  [VOID TEST] map only (vd_debug.py): chat commands and a log in CustomMapData\AIWarVoid\logN.txt
//===========================================================================

function VD_Flush takes nothing returns nothing
    local integer i = 0
    call PreloadGenClear()
    call PreloadGenStart()
    loop
        exitwhen i >= VD_LogN
        call Preload(VD_LogL[i])
        set i = i + 1
    endloop
    call PreloadGenEnd("AIWarVoid\\log" + I2S(VD_LogFile) + ".txt")
endfunction

function VD_DebugTick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if VD_Is[i] then
            call VD_Log("P" + I2S(i) + " gold " + I2S(GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD)) + " lumber " + I2S(GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER)))
        endif
        set i = i + 1
    endloop
    call VD_Flush()
    if VD_LogN >= 300 then
        set VD_LogFile = VD_LogFile + 1
        set VD_LogN = 0
    endif
endfunction

function VD_Char takes string c returns integer
    local string d = "0123456789"
    local string up = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    local string lo = "abcdefghijklmnopqrstuvwxyz"
    local integer i = 0
    loop
        exitwhen i >= 26
        if i < 10 and SubString(d, i, i + 1) == c then
            return 48 + i
        endif
        if SubString(up, i, i + 1) == c then
            return 65 + i
        endif
        if SubString(lo, i, i + 1) == c then
            return 97 + i
        endif
        set i = i + 1
    endloop
    return 0
endfunction

function VD_Id takes string s returns integer
    return ((VD_Char(SubString(s, 0, 1)) * 256 + VD_Char(SubString(s, 1, 2))) * 256 + VD_Char(SubString(s, 2, 3))) * 256 + VD_Char(SubString(s, 3, 4))
endfunction

function VD_FirstSelected takes player p returns unit
    local unit u
    call GroupEnumUnitsSelected(VD_Tmp, p, null)
    set u = FirstOfGroup(VD_Tmp)
    call GroupClear(VD_Tmp)
    set bj_lastCreatedUnit = u
    set u = null
    return bj_lastCreatedUnit
endfunction

function VD_GateInfo takes player p returns nothing
    local unit u
    local unit b
    local integer n = 0
    call GroupEnumUnitsOfPlayer(VD_Tmp, p, null)
    loop
        set u = FirstOfGroup(VD_Tmp)
        exitwhen u == null
        call GroupRemoveUnit(VD_Tmp, u)
        if VD_IsGate(u) then
            set n = n + 1
            set b = VD_Partner(u)
            if VD_Alive(b) then
                call VD_Say(p, GetUnitName(u) + " at " + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))) + " -> linked to " + I2S(R2I(GetUnitX(b))) + "," + I2S(R2I(GetUnitY(b))))
            else
                call VD_Say(p, GetUnitName(u) + " at " + I2S(R2I(GetUnitX(u))) + "," + I2S(R2I(GetUnitY(u))) + " -> not linked")
            endif
        endif
    endloop
    call VD_Say(p, I2S(n) + " gate(s); " + I2S(CountUnitsInGroup(VD_Voidlings)) + " Voidling(s) on the map")
    set b = null
endfunction

// -vall: every building of the Void around the middle of the screen (kept in VD_HT under 77)
function VD_ShowAll takes player p, real x, real y returns nothing
    local string ids = "uV20uV21uV22uV23uV24uV26uV27uV29uV30uV31uV25uV28uV32uV34"
    local integer i = 0
    local unit u
    loop
        exitwhen i >= 14
        set u = CreateUnit(p, VD_Id(SubString(ids, 4 * i, 4 * i + 4)), x + (i - i / 5 * 5 - 2) * 576.0, y + 576.0 - (i / 5) * 576.0, 270.0)
        if GetUnitTypeId(u) == 'uV23' then
            call SetResourceAmount(u, 12500)
        endif
        call SaveUnitHandle(VD_HT, 77, i, u)
        set i = i + 1
    endloop
    set u = null
endfunction

// what the buildings of -vall do now: an animation at a speed, or their death
function VD_ShowPlay takes string anim, real speed returns nothing
    local integer i = 0
    local unit u
    loop
        exitwhen i >= 14
        set u = LoadUnitHandle(VD_HT, 77, i)
        if VD_Alive(u) then
            if anim == "death" then
                call KillUnit(u)
            else
                call SetUnitTimeScale(u, speed)
                if anim != "" then
                    call SetUnitAnimation(u, anim)
                    call QueueUnitAnimation(u, "stand")
                endif
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function VD_ShowNormal takes nothing returns nothing
    call DestroyTimer(GetExpiredTimer())
    call VD_ShowPlay("", 1.0)
endfunction

// -varmy: every unit and hero of the Void around the middle of the screen (kept in VD_HT under 78)
function VD_ShowArmy takes player p, real x, real y returns nothing
    local string ids = "uV01uV02uV11uV03uV07uV06uV05uV08uV13uV09uV04uV10HV01HV02HV03HV04"
    local integer i = 0
    local unit u
    loop
        exitwhen i >= 16
        set u = CreateUnit(p, VD_Id(SubString(ids, 4 * i, 4 * i + 4)), x + (i - i / 4 * 4 - 1.5) * 400.0, y + 500.0 - (i / 4) * 400.0, 270.0)
        call SaveUnitHandle(VD_HT, 78, i, u)
        set i = i + 1
    endloop
    set u = null
endfunction

// -vdo attack (walk, spell, stand ...): the animation the army of -varmy plays; -vdo death: they fall
function VD_ShowDo takes string anim returns nothing
    local integer i = 0
    local unit u
    loop
        exitwhen i >= 16
        set u = LoadUnitHandle(VD_HT, 78, i)
        if VD_Alive(u) then
            if anim == "death" then
                call KillUnit(u)
            else
                call SetUnitAnimation(u, anim)
                if anim != "walk" and anim != "stand" then
                    call QueueUnitAnimation(u, "stand")
                endif
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function VD_OnChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local string s = GetEventPlayerChatString()
    local unit u
    local real x
    local real y
    local integer id
    if s == "-vgold" then
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) + 5000)
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(p, PLAYER_STATE_RESOURCE_LUMBER) + 5000)
        call VD_Say(p, "+5000 gold, +5000 lumber")
    elseif s == "-vfast" then
        set VD_Fast = not VD_Fast
        call Cheat("warpten")
        if VD_Fast then
            call VD_Say(p, "fast build ON (buildings finish at once; training is faster in single player)")
        else
            call VD_Say(p, "fast build OFF")
        endif
    elseif s == "-vsee" then
        call FogEnable(false)
        call FogMaskEnable(false)
        call VD_Say(p, "whole map revealed")
    elseif s == "-vall" then
        call VD_ShowAll(p, GetCameraTargetPositionX(), GetCameraTargetPositionY())
        call VD_Say(p, "all buildings of the Void; -vbirth: watch them rise, -vwork: at work, -vdie: watch them fall")
    elseif s == "-varmy" then
        call VD_ShowArmy(p, GetCameraTargetPositionX(), GetCameraTargetPositionY())
        call VD_Say(p, "every unit and hero of the Void; -vdo attack, -vdo spell, -vdo walk, -vdo stand, -vdo death: what they do")
    elseif SubString(s, 0, 5) == "-vdo " then
        call VD_ShowDo(SubString(s, 5, StringLength(s)))
    elseif s == "-vbirth" then
        call VD_ShowPlay("birth", 5.0)
        call TimerStart(CreateTimer(), 12.0, false, function VD_ShowNormal)
    elseif s == "-vwork" then
        call VD_ShowPlay("stand work", 1.0)
    elseif s == "-vdie" then
        call VD_ShowPlay("death", 1.0)
    elseif s == "-vlog" then
        set VD_Debug = not VD_Debug
        if VD_Debug then
            call VD_Say(p, "Void log on screen: ON")
        else
            call VD_Say(p, "Void log on screen: OFF")
        endif
    elseif s == "-vinfo" or s == "-vgates" then
        if VD_Is[GetPlayerId(p)] then
            call VD_Say(p, "You are the Void.")
        else
            call VD_Say(p, "You are NOT the Void (set Handicap 90% in the lobby).")
        endif
        call VD_GateInfo(p)
    elseif SubString(s, 0, 6) == "-vlvl " then
        set id = S2I(SubString(s, 6, StringLength(s)))
        call GroupEnumUnitsSelected(VD_Tmp, p, null)
        loop
            set u = FirstOfGroup(VD_Tmp)
            exitwhen u == null
            call GroupRemoveUnit(VD_Tmp, u)
            if IsUnitType(u, UNIT_TYPE_HERO) and id > GetHeroLevel(u) then
                call SetHeroLevel(u, id, true)
            endif
        endloop
    elseif SubString(s, 0, 7) == "-vunit " and StringLength(s) >= 11 then
        set id = VD_Id(SubString(s, 7, 11))
        set u = VD_FirstSelected(p)
        if u != null then
            set x = GetUnitX(u)
            set y = GetUnitY(u)
        else
            set x = GetCameraTargetPositionX()
            set y = GetCameraTargetPositionY()
        endif
        set u = CreateUnit(p, id, x + 150.0, y, 270.0)
        if u == null then
            call VD_Say(p, "no unit type " + SubString(s, 7, 11))
        elseif GetUnitTypeId(u) == 'uV02' then
            call GroupAddUnit(VD_Voidlings, u)
        endif
    endif
    set p = null
    set u = null
endfunction

// what the Naaru Shards and Voidlings are told to do (gold and lumber test)
function VD_OnWorkerOrder takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local unit t = GetOrderTargetUnit()
    local destructable d = GetOrderTargetDestructable()
    local string s
    if GetUnitTypeId(u) == 'uV01' or GetUnitTypeId(u) == 'uV02' then
        set s = "Naaru order "
        if GetUnitTypeId(u) == 'uV02' then
            set s = "Voidling " + I2S(GetHandleId(u) - 0x100000) + " order "
        endif
        set s = s + OrderId2String(GetIssuedOrderId()) + " (" + I2S(GetIssuedOrderId()) + ")"
        if t != null then
            set s = s + " on " + GetUnitName(t)
        elseif d != null then
            set s = s + " on " + GetDestructableName(d) + " (" + I2S(R2I(GetDestructableLife(d))) + " hp)"
        endif
        // a group order gives one line per Naaru: log a line once until something else is logged
        if s != VD_LastOrd then
            set VD_LastOrd = s
            call VD_Log(s)
        endif
    endif
    set u = null
    set t = null
    set d = null
    return false
endfunction

// every lumber gain of a Void player (a Voidling bringing a tree home)
function VD_LumberTick takes nothing returns nothing
    local integer i = 0
    local integer l
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if VD_Is[i] then
            set l = GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER)
            if l > VD_LumLast[i] and VD_LumLast[i] > 0 and l - VD_LumLast[i] < 4000 then
                call VD_Log("P" + I2S(i) + " +" + I2S(l - VD_LumLast[i]) + " lumber")
            endif
            set VD_LumLast[i] = l
        endif
        set i = i + 1
    endloop
endfunction

function VD_OnConstruct takes nothing returns boolean
    if VD_Fast then
        call UnitSetConstructionProgress(GetConstructingStructure(), 100)
    endif
    return false
endfunction

function VD_Hello takes nothing returns nothing
    local integer i = 0
    local player p
    loop
        exitwhen i >= bj_MAX_PLAYERS
        set p = Player(i)
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(p) == MAP_CONTROL_USER then
            if VD_Is[i] then
                call VD_Say(p, "[VOID TEST] You are the Void. Chat: -varmy (every unit and hero)  -vdo attack  -vall (every building)  -vbirth  -vwork  -vdie  -vgold  -vfast  -vlvl 10  -vunit uV08  -vsee  -vinfo")
            else
                call VD_Say(p, "[VOID TEST] You are NOT the Void - set your Handicap to 90% in the lobby to play it.")
            endif
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

// hl_code.j HL_Restore: what the game still counted of a refunded hero
function VD_HLNote takes nothing returns nothing
    call VD_Log(HL_Note)
endfunction

function VD_DebugInit takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set HL_Debug = true
    set HL_NoteFn = "VD_HLNote"
    set VD_Trace = true
    loop
        exitwhen i >= bj_MAX_PLAYERS
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-v", false)
        set i = i + 1
    endloop
    call TriggerAddAction(t, function VD_OnChat)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_CONSTRUCT_START)
    call TriggerAddCondition(t, Condition(function VD_OnConstruct))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_TARGET_ORDER)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_POINT_ORDER)
    call TriggerAddCondition(t, Condition(function VD_OnWorkerOrder))
    call TimerStart(CreateTimer(), 15.0, true, function VD_DebugTick)
    call TimerStart(CreateTimer(), 1.0, true, function VD_LumberTick)
    call TimerStart(CreateTimer(), 3.0, false, function VD_Hello)
    set t = null
endfunction
