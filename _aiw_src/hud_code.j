// ===================== The console of every race (2026-12-27; hud_data.py, hud_art.py) =====================
// The game draws one of its four consoles for the race picked in the lobby and knows nothing of the five new ones. In this map
// its own pictures are empty; HUD.fdf lays the same pieces once more as frames of ours, and each player's machine puts the
// pictures of his race into them. The way is Tasyen's (CustomConsoleUI, Hive Workshop).
// Every frame is made and looked up by all machines alike; only what a frame shows differs, so nobody falls out of step.

// 1 Human, 2 Orc, 3 Undead, 4 Night Elf, 5 Void, 6 Highborne, 7 Naga, 8 Nerubians, 9 High Elves
function HU_RaceOf takes player p returns integer
    local integer i = GetPlayerId(p)
    local race r = GetPlayerRace(p)
    if HU_Pick[i] > 0 then
        return HU_Pick[i]
    elseif VD_Is[i] then
        return 5
    elseif HB_Is[i] then
        return 6
    elseif NG_Is[i] then
        return 7
    elseif NB_Is[i] then
        return 8
    elseif HE_Is[i] then
        return 9
    elseif r == RACE_ORC then
        return 2
    elseif r == RACE_UNDEAD then
        return 3
    elseif r == RACE_NIGHTELF then
        return 4
    endif
    return 1
endfunction

// the pictures of race n into the frames of this machine; the names were put together before, on every machine alike
function HU_Show takes integer n returns nothing
    local integer k = 0
    loop
        exitwhen HU_Name[k] == null
        call BlzFrameSetTexture(HU_F[k], HU_Path[10 * n + HU_Piece[k]], 0, true)
        set k = k + 1
    endloop
    call BlzFrameSetTexture(HU_LidArt, HU_Path[10 * n + 8], 0, true)
endfunction

// 32 times a second, for this machine alone: the cover lies on the bag whenever the game shows no item slots
function HU_Tick takes nothing returns nothing
    local integer n
    if not HU_On then
        return
    endif
    set n = 1
    if BlzFrameIsVisible(HU_Item) then
        set n = 0
    endif
    if n != HU_Bag then
        set HU_Bag = n
        call BlzFrameSetVisible(HU_Lid, n == 1)
    endif
    set n = HU_RaceOf(GetLocalPlayer())
    if n != HU_Seen then
        set HU_Seen = n
        call HU_Show(n)
    endif
endfunction

function HU_Make takes nothing returns nothing
    local framehandle top = BlzGetFrameByName("ConsoleUI", 0)
    local integer k = 0
    call BlzLoadTOCFile("war3mapImported\\HUD.toc")
    call BlzFrameSetLevel(BlzCreateSimpleFrame("AIWarHUD", top, 0), 0)
    loop
        exitwhen HU_Name[k] == null
        set HU_F[k] = BlzGetFrameByName(HU_Name[k], 0)
        set k = k + 1
    endloop
    set HU_Lid = BlzCreateSimpleFrame("AIWarHUDLid", top, 0)
    call BlzFrameSetLevel(HU_Lid, 4)
    set HU_LidArt = BlzGetFrameByName("AIWarHUDLidArt", 0)
    call BlzFrameSetAbsPoint(HU_LidArt, FRAMEPOINT_BOTTOMRIGHT, 0.6, 0.0)
    call BlzFrameSetAbsPoint(HU_LidArt, FRAMEPOINT_TOPLEFT, 0.472, 0.256)
    set HU_Item = BlzGetOriginFrame(ORIGIN_FRAME_ITEM_BUTTON, 0)
    set HU_Seen = 0
    set HU_Bag = -1
    set HU_On = true
    set top = null
endfunction

// frames are not kept in a saved game: made anew when one is loaded
function HU_OnLoad takes nothing returns nothing
    set HU_On = false
    call TimerStart(HU_T, 0.0, false, function HU_Make)
endfunction

function HU_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
//@@HUD_PIECES@@
    call TriggerRegisterGameEvent(t, EVENT_GAME_LOADED)
    call TriggerAddAction(t, function HU_OnLoad)
    call TimerStart(HU_T, 0.0, false, function HU_Make)
    call TimerStart(CreateTimer(), 0.03125, true, function HU_Tick)
    set t = null
endfunction
