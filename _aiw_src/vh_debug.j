//===========================================================================
//  [VOID + HIGHBORNE TEST] only (vh_debug.py): chat commands for the rules of 2026-12-27, the beasts of the Void and the Well
//  of the Highborne, the heroes of both. Each works for whoever types it, whatever his race
//===========================================================================
// `each` units of every type in ids (4 letters each), a row for a type; with the strength of trained ones
function VH_Row takes player p, string ids, integer each, real x, real y returns nothing
    local integer i = 0
    local integer k
    local unit u
    loop
        exitwhen i >= StringLength(ids) / 4
        set k = 0
        loop
            exitwhen k >= each
            set u = CreateUnit(p, VD_Id(SubString(ids, 4 * i, 4 * i + 4)), x + 130.0 * k, y - 150.0 * i, 270.0)
            call BZ_ArmyAdd(u)
            if VD_Kind(GetUnitTypeId(u)) > 0 then
                call VD_BeastAdd(u)
            endif
            set k = k + 1
        endloop
        set i = i + 1
    endloop
    set u = null
endfunction

function VH_Gate takes player p, real x, real y returns nothing
    local unit g = CreateUnit(p, 'uV28', x, y, bj_UNIT_FACING)
    call SaveBoolean(VD_HT, GetHandleId(g), 8, true)
    call VD_WatchGate(g)
    set g = null
endfunction

// everything the new rules need, around (x, y): the third hall, the technologies, some units of every kind
function VH_Kit takes player p, boolean high, real x, real y returns nothing
    local integer i = GetPlayerId(p)
    if high then
        set HB_Is[i] = true
        call HB_Go()
        call SetPlayerTechResearched(p, 'RB05', 2)
        call SetPlayerTechResearched(p, 'RB06', 2)
        call SetPlayerTechResearched(p, 'RB09', 1)
        call SetPlayerTechResearched(p, 'RB11', 1)
        call SetPlayerTechResearched(p, 'RB12', 1)
        call SetPlayerTechResearched(p, 'RB13', 1)
        call CreateUnit(p, 'hB22', x - 900.0, y, bj_UNIT_FACING)
        call CreateUnit(p, 'hB26', x - 900.0, y + 750.0, bj_UNIT_FACING)
        call CreateUnit(p, 'hB23', x - 100.0, y + 700.0, bj_UNIT_FACING)
        call CreateUnit(p, 'hB23', x + 900.0, y + 700.0, bj_UNIT_FACING)
        call CreateUnit(p, 'hB23', x + 1900.0, y + 700.0, bj_UNIT_FACING)
        call VH_Row(p, "hB05hB06", 6, x - 300.0, y + 300.0)
        call VH_Row(p, "hB02hB03hB04hB07", 4, x - 300.0, y)
        call VH_Row(p, "hB08hB09hB10hB11hB14", 2, x + 400.0, y)
        call VD_Say(p, "The Highborne at the third tier. The halls hold the Heart, the Queen and Sharas'dal; the Well is their mana bar. Sharas'dal (D) needs four Arcanists or Sorceresses inside the circle, the Dome three Arcanists side by side. -vwater fills the Well, -vdry empties it, -vready ends every cooldown, -vfoes brings enemies.")
    else
        set VD_Is[i] = true
        call VD_Go()
        call SetPlayerTechResearched(p, 'RV06', 1)
        call SetPlayerTechResearched(p, 'RV07', 2)
        call SetPlayerTechResearched(p, 'RV08', 2)
        call SetPlayerTechResearched(p, 'RV09', 1)
        call SetPlayerTechResearched(p, 'RV10', 1)
        call SetPlayerTechResearched(p, 'RV11', 1)
        call SetPlayerTechResearched(p, 'RV12', 1)
        call SetPlayerTechResearched(p, 'RV13', 1)
        call CreateUnit(p, 'uV22', x - 1000.0, y, bj_UNIT_FACING)
        call CreateUnit(p, 'uV31', x - 1000.0, y - 800.0, bj_UNIT_FACING)
        call VH_Gate(p, x - 300.0, y + 700.0)
        // and one far away, towards the middle of the map: rally the Dark Shrine there
        call VH_Gate(p, x * 0.4, y * 0.4)
        call VH_Row(p, "uV03uV05uV08uV09uV13uV04uV10", 4, x - 300.0, y + 300.0)
        call VH_Row(p, "uV06uV07", 2, x + 400.0, y + 300.0)
        call VD_Say(p, "The Void at the third tier. Merge = R on two of a kind. -vfeed: the selected beasts eat 10 food, -vstarve: they starve in 3 seconds, -vready ends every cooldown, -vfoes brings enemies. A second gate stands towards the middle of the map: rally the Dark Shrine there.")
    endif
endfunction

// a hero of level 10 with every spell; ids: his own id and those of his four spells
function VH_Hero takes player p, string ids, real x, real y returns nothing
    local unit u = CreateUnit(p, VD_Id(SubString(ids, 0, 4)), x, y, 270.0)
    local integer k = 0
    local integer n
    call SetHeroLevel(u, 10, false)
    loop
        exitwhen k > 9
        set n = 4 + 4 * ModuloInteger(k, 3)
        if k == 9 then
            set n = 16
        endif
        call SelectHeroSkill(u, VD_Id(SubString(ids, n, n + 4)))
        set k = k + 1
    endloop
    set u = null
endfunction

// the four heroes of the race
function VH_Heroes takes player p, boolean high, real x, real y returns nothing
    local string ids = "HV01AVn1AVn2AVn3AVn4HV02AVa1AVa2AVa3AVa4HV03AVh1AVh2AVh3AVh4HV04AVd1AVd2AVd3AVd4"
    local integer i = 0
    if high then
        set ids = "HH01ABj1ABj2ABj3ABj4HH02ABv1ABv2ABv3ABv4HH03ABd1ABd2ABd3ABd4HH04ABi1ABi2ABi3ABi4"
        set HB_Is[GetPlayerId(p)] = true
        call HB_Go()
    else
        set VD_Is[GetPlayerId(p)] = true
        call VD_Go()
    endif
    loop
        exitwhen i > 3
        call VH_Hero(p, SubString(ids, 20 * i, 20 * i + 20), x - 300.0 + 200.0 * I2R(i), y)
        set i = i + 1
    endloop
    call VD_Say(p, "Four heroes of level 10. -vready ends their cooldowns, -vfoes brings enemies, -vfoes heroes brings a Paladin and an Archmage.")
endfunction

// the casters of p around (x, y) have used up their mana: the Wellspring has somebody to feed
function VH_Dry takes player p, real x, real y returns nothing
    local unit u
    call GroupEnumUnitsInRange(VH_G, x, y, 700.0, null)
    loop
        set u = FirstOfGroup(VH_G)
        exitwhen u == null
        call GroupRemoveUnit(VH_G, u)
        if GetOwningPlayer(u) == p and not IsUnitType(u, UNIT_TYPE_HERO) then
            call SetUnitState(u, UNIT_STATE_MANA, 0.0)
        endif
    endloop
endfunction

function VH_OnChat takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local integer k
    local string s = GetEventPlayerChatString()
    local real x = GetCameraTargetPositionX()
    local real y = GetCameraTargetPositionY()
    local unit u
    call VD_Log("P" + I2S(i) + " typed " + s)
    if s == "-vkit void" or (s == "-vkit" and VD_Is[i]) then
        call VH_Kit(p, false, x, y)
    elseif s == "-vkit high" or (s == "-vkit" and HB_Is[i]) then
        call VH_Kit(p, true, x, y)
    elseif s == "-vkit" then
        call VD_Say(p, "-vkit void   or   -vkit high")
    elseif s == "-vheroes void" or (s == "-vheroes" and VD_Is[i]) then
        call VH_Heroes(p, false, x, y)
    elseif s == "-vheroes high" or (s == "-vheroes" and HB_Is[i]) then
        call VH_Heroes(p, true, x, y)
    elseif s == "-vheroes" then
        call VD_Say(p, "-vheroes void   or   -vheroes high   or one of them: -vjarod, -vvashj, -vdath, -villidan")
    elseif s == "-villidan" or s == "-vjarod" or s == "-vvashj" or s == "-vdath" then
        call HB_Go()
        if s == "-vjarod" then
            call VH_Hero(p, "HH01ABj1ABj2ABj3ABj4", x, y)
            // (the archers and Rangers who shoot at the mark)
            call VH_Row(p, "hB03", 4, x - 200.0, y - 200.0)
        elseif s == "-vvashj" then
            call VH_Hero(p, "HH02ABv1ABv2ABv3ABv4", x, y)
        elseif s == "-vdath" then
            call VH_Hero(p, "HH03ABd1ABd2ABd3ABd4", x, y)
            // (casters without mana, for the Wellspring)
            call VH_Row(p, "hB05hB06", 3, x - 200.0, y - 250.0)
            call VH_Dry(p, x, y)
        else
            call VH_Hero(p, "HH04ABi1ABi2ABi3ABi4", x, y)
        endif
        call VD_Say(p, "Level 10 with every spell. -vfoes brings enemies, -vfoes heroes a Paladin and an Archmage, -vready ends the cooldowns.")
    elseif s == "-valtar" then
        // the first place of -vall: -vbirth, -vwork and -vdie play on it
        set u = CreateUnit(p, 'hB26', x, y, bj_UNIT_FACING)
        call SaveUnitHandle(VD_HT, 77, 0, u)
        set u = null
        call VD_Say(p, "The Altar of the Queen. -vbirth: it is built (faster than in a game), -vwork: it works, -vdie: it falls.")
    elseif s == "-vfoes heroes" then
        call VH_Row(Player(PLAYER_NEUTRAL_AGGRESSIVE), "HpalHamg", 1, x, y)
    elseif s == "-vfoes" then
        call VH_Row(Player(PLAYER_NEUTRAL_AGGRESSIVE), "hfoohkni", 5, x - 260.0, y)
        call VH_Row(Player(PLAYER_NEUTRAL_AGGRESSIVE), "hrifhsorhmpr", 3, x - 130.0, y + 450.0)
    elseif s == "-vfeed" or s == "-vstarve" then
        call GroupEnumUnitsSelected(VD_Tmp, p, null)
        loop
            set u = FirstOfGroup(VD_Tmp)
            exitwhen u == null
            call GroupRemoveUnit(VD_Tmp, u)
            set k = VD_Beast(u)
            if k >= 0 then
                if s == "-vfeed" then
                    call VD_Eat(k, 10.0, true)
                else
                    set VD_BeH[k] = 3.0
                endif
            endif
        endloop
    elseif s == "-vwater" then
        set HB_W[i] = HB_WM[i]
    elseif s == "-vdry" then
        set HB_W[i] = 0.0
    elseif s == "-vready" then
        set k = 0
        loop
            exitwhen k > 2
            set HB_WRest[i * 4 + k] = 0.0
            set k = k + 1
        endloop
        call GroupEnumUnitsOfPlayer(VD_Tmp, p, null)
        loop
            set u = FirstOfGroup(VD_Tmp)
            exitwhen u == null
            call GroupRemoveUnit(VD_Tmp, u)
            call UnitResetCooldown(u)
            if IsUnitType(u, UNIT_TYPE_HERO) then
                call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MAX_MANA))
            endif
        endloop
    endif
    set p = null
    set u = null
endfunction

//---- the report, every half minute for each player: the army, what it has lost and slain (in food), the Well, the beasts
function VH_OnDeath takes nothing returns boolean
    local unit u = GetTriggerUnit()
    local unit k = GetKillingUnit()
    local integer p = GetPlayerId(GetOwningPlayer(u))
    local integer f = GetFoodUsed(GetUnitTypeId(u))
    if p < bj_MAX_PLAYERS and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitIllusion(u) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
        if GetUnitTypeId(u) == 'hB14' then
            set f = 4
        endif
        set VH_LostN[p] = VH_LostN[p] + 1
        set VH_LostF[p] = VH_LostF[p] + f
        if k != null and GetOwningPlayer(k) != GetOwningPlayer(u) then
            set p = GetPlayerId(GetOwningPlayer(k))
            set VH_WonN[p] = VH_WonN[p] + 1
            set VH_WonF[p] = VH_WonF[p] + f
        endif
    endif
    set u = null
    set k = null
    return false
endfunction

//---- the heroes: how often each spell was cast, the damage of their spells and of their blows. VH_Sp*: I the spell (4 for each hero, the
// Void's first), C by player * 32 + spell; VH_Hd*: S / B the damage by player * 8 + hero
function VH_HeroOf takes integer t returns integer
    if t >= 'HV01' and t <= 'HV04' then
        return t - 'HV01'
    elseif t >= 'HH01' and t <= 'HH04' then
        return t - 'HH01' + 4
    endif
    return -1
endfunction

function VH_OnSpell takes nothing returns boolean
    local integer h = VH_HeroOf(GetUnitTypeId(GetTriggerUnit()))
    local integer p = GetPlayerId(GetTriggerPlayer())
    local integer id = GetSpellAbilityId()
    local integer k = 0
    if h >= 0 and p < bj_MAX_PLAYERS then
        loop
            exitwhen k > 3
            if VH_SpI[h * 4 + k] == id then
                set VH_SpC[p * 32 + h * 4 + k] = VH_SpC[p * 32 + h * 4 + k] + 1
            endif
            set k = k + 1
        endloop
    endif
    return false
endfunction

function VH_OnWound takes nothing returns boolean
    local integer h = VH_HeroOf(GetUnitTypeId(GetEventDamageSource()))
    local integer p
    if h >= 0 then
        set p = GetPlayerId(GetOwningPlayer(GetEventDamageSource()))
        if p < bj_MAX_PLAYERS then
            if BlzGetEventAttackType() == ATTACK_TYPE_NORMAL then
                set VH_HdS[p * 8 + h] = VH_HdS[p * 8 + h] + GetEventDamage()
            else
                set VH_HdB[p * 8 + h] = VH_HdB[p * 8 + h] + GetEventDamage()
            endif
        endif
    endif
    return false
endfunction

function VH_HeroSay takes string q, integer p, integer h, unit u returns nothing
    local string s = ""
    local integer k = 0
    loop
        exitwhen k > 3
        if VH_SpC[p * 32 + h * 4 + k] > 0 then
            set s = s + ", " + I2S(VH_SpC[p * 32 + h * 4 + k]) + "x " + GetObjectName(VH_SpI[h * 4 + k])
        endif
        set k = k + 1
    endloop
    call VD_Log(q + "hero " + GetHeroProperName(u) + " level " + I2S(GetHeroLevel(u)) + ": spells " + I2S(R2I(VH_HdS[p * 8 + h])) + " damage, blows " + I2S(R2I(VH_HdB[p * 8 + h])) + s)
endfunction

function VH_One takes integer p returns nothing
    local string q = "P" + I2S(p) + " "
    local string s = ""
    local integer kinds = 0
    local integer army = 0
    local integer cast = 0
    local integer cons = 0
    local integer still = 0
    local integer array st
    local integer hungry = 0
    local integer i
    local integer t
    local unit u
    set st[1] = 0
    set st[2] = 0
    set st[3] = 0
    call GroupEnumUnitsOfPlayer(VH_G, Player(p), null)
    loop
        set u = FirstOfGroup(VH_G)
        exitwhen u == null
        call GroupRemoveUnit(VH_G, u)
        // (a fallen hero too)
        if VH_HeroOf(GetUnitTypeId(u)) >= 0 and not IsUnitIllusion(u) then
            call VH_HeroSay(q, p, VH_HeroOf(GetUnitTypeId(u)), u)
        endif
        if VD_Alive(u) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_PEON) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            set t = GetUnitTypeId(u)
            set army = army + 1
            set i = 0
            loop
                exitwhen i >= kinds or VH_T[i] == t
                set i = i + 1
            endloop
            if i >= kinds then
                set VH_T[i] = t
                set VH_C[i] = 0
                set kinds = kinds + 1
            endif
            set VH_C[i] = VH_C[i] + 1
            if HB_IsCaster(u) then
                set cast = cast + 1
            elseif t == 'hB14' then
                set cons = cons + 1
                if LoadBoolean(HB_HT, GetHandleId(u), 14) then
                    set still = still + 1
                endif
            endif
            set i = VD_Beast(u)
            if i >= 0 then
                set st[VD_BeS[i]] = st[VD_BeS[i]] + 1
                if VD_BeS[i] == 3 and VD_BeH[i] < 40.0 and VD_BeT[i] <= 0.0 then
                    set hungry = hungry + 1
                endif
            endif
        endif
    endloop
    if army > 0 or VH_LostN[p] > 0 then
        call VD_Log(q + "army " + I2S(army) + ", food " + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)) + "; lost " + I2S(VH_LostN[p]) + " (" + I2S(VH_LostF[p]) + " food), slain " + I2S(VH_WonN[p]) + " (" + I2S(VH_WonF[p]) + " food)")
    endif
    set i = 0
    loop
        exitwhen i >= kinds
        set s = s + " " + I2S(VH_C[i]) + " " + GetObjectName(VH_T[i]) + ","
        set i = i + 1
        if StringLength(s) > 170 or i >= kinds then
            call VD_Log(q + "has" + s)
            set s = ""
        endif
    endloop
    if VD_Is[p] then
        call VD_Log(q + "beasts of stage I / II / III: " + I2S(st[1]) + " / " + I2S(st[2]) + " / " + I2S(st[3]) + ", starving soon " + I2S(hungry))
    endif
    if HB_Is[p] then
        set s = "no giant"
        if HB_GiU[p] != null then
            set s = "a giant in chains"
            if HB_GiW[p] > 0.0 then
                set s = "a wild giant"
            endif
        endif
        call VD_Log(q + "Well " + I2S(R2I(HB_W[p])) + " of " + I2S(R2I(HB_WM[p])) + ", +" + R2SW(HB_WF[p], 1, 1) + "/s, radiance " + I2S(HB_WG[p]) + ", halls " + I2S(HB_HaN[p]) + " (tier " + I2S(HB_WT[p]) + "), Fonts " + I2S(HB_FoN[p]) + " of " + I2S(HB_FoA[p]) + " linked, casters " + I2S(cast) + ", Constructs " + I2S(cons) + " (" + I2S(still) + " still), " + s)
    endif
    set u = null
endfunction

function VH_Tick takes nothing returns nothing
    set VH_I = ModuloInteger(VH_I + 1, 12)
    if GetPlayerSlotState(Player(VH_I)) == PLAYER_SLOT_STATE_PLAYING then
        call VH_One(VH_I)
    endif
endfunction

//---- the consoles of the nine races (hud_code.j): -hud = the next one, -hud naga = that one, -hud show = all of them, -hud own
function VH_HudSet takes integer i, integer n returns nothing
    set HU_Pick[i] = n
    if n == 0 then
        call VD_Say(Player(i), "HUD: your own race again.")
    else
        call VD_Say(Player(i), "HUD " + I2S(n) + " of 9: " + VH_HudS[n] + ".   -hud = the next, -hud show = all nine, -hud own = yours")
    endif
endfunction

function VH_OnHud takes nothing returns nothing
    local player p = GetTriggerPlayer()
    local integer i = GetPlayerId(p)
    local string s = StringCase(GetEventPlayerChatString(), false)
    local integer n = StringLength(s)
    local integer k = 1
    set VH_HudT[i] = 0
    if s == "-hud" then
        call VH_HudSet(i, ModuloInteger(HU_RaceOf(p), 9) + 1)
    elseif s == "-hud own" then
        call VH_HudSet(i, 0)
    elseif s == "-hud show" then
        set VH_HudT[i] = 9
        call VH_HudSet(i, ModuloInteger(HU_RaceOf(p), 9) + 1)
    elseif n > 5 then
        set s = SubString(s, 5, n)
        loop
            exitwhen k > 9 or s == I2S(k) or SubString(VH_HudK[k], 0, n - 5) == s or StringCase(VH_HudS[k], false) == s
            set k = k + 1
        endloop
        if k > 9 then
            call VD_Say(p, "-hud human, orc, undead, nightelf, void, highborne, naga, nerubian, highelf")
        else
            call VH_HudSet(i, k)
        endif
    endif
    set p = null
endfunction

// five seconds for each console of -hud show
function VH_HudTick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if VH_HudT[i] > 0 then
            set VH_HudT[i] = VH_HudT[i] - 1
            if VH_HudT[i] == 0 then
                call VH_HudSet(i, 0)
            else
                call VH_HudSet(i, ModuloInteger(HU_RaceOf(Player(i)), 9) + 1)
            endif
        endif
        set i = i + 1
    endloop
endfunction

function VH_HudInit takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-hud", false)
        set i = i + 1
    endloop
    call TriggerAddAction(t, function VH_OnHud)
    set VH_HudK[1] = "human"
    set VH_HudK[2] = "orc"
    set VH_HudK[3] = "undead"
    set VH_HudK[4] = "nightelf"
    set VH_HudK[5] = "void"
    set VH_HudK[6] = "highborne"
    set VH_HudK[7] = "naga"
    set VH_HudK[8] = "nerubian"
    set VH_HudK[9] = "highelf"
    set VH_HudS[1] = "Human"
    set VH_HudS[2] = "Orc"
    set VH_HudS[3] = "Undead"
    set VH_HudS[4] = "Night Elf"
    set VH_HudS[5] = "Void"
    set VH_HudS[6] = "Highborne"
    set VH_HudS[7] = "Naga"
    set VH_HudS[8] = "Nerubian"
    set VH_HudS[9] = "High Elf"
    call TimerStart(CreateTimer(), 5.0, true, function VH_HudTick)
    set t = null
endfunction

function VH_Hello takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(i)) == MAP_CONTROL_USER then
            call VD_Say(Player(i), "[HUD TEST] -hud: the console of the next race. -hud show: all nine, five seconds each. -hud own: yours. Also -hud naga, -hud void ...")
            if VD_Is[i] then
                call VD_Say(Player(i), "[TEST] You are the Void. Type -vkit for an army and a base of the third tier where you look.")
            elseif HB_Is[i] then
                call VD_Say(Player(i), "[TEST] You are the Highborne. Type -vkit for an army and a base of the third tier where you look.")
            else
                call VD_Say(Player(i), "[TEST] Handicap 90% = the Void, 80% = the Highborne (set it in the lobby). Or type -vkit void or -vkit high here.")
            endif
            call VD_Say(Player(i), "-vheroes: the four heroes at level 10, or one: -vjarod -vvashj -vdath -villidan. Also: -vfoes  -vfoes heroes  -vready  -vgold  -vfast  -vsee   the Void: -vfeed -vstarve   the Highborne: -vwater -vdry -valtar")
        endif
        set i = i + 1
    endloop
endfunction

function VH_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        call TriggerRegisterPlayerChatEvent(t, Player(i), "-v", false)
        set i = i + 1
    endloop
    call TriggerAddAction(t, function VH_OnChat)
    call VH_HudInit()
    // (said twice: at the start many other messages come)
    call TimerStart(CreateTimer(), 4.0, false, function VH_Hello)
    call TimerStart(CreateTimer(), 25.0, false, function VH_Hello)
    set t = CreateTrigger()
    set i = 0
    loop
        exitwhen i >= bj_MAX_PLAYERS
        call TriggerRegisterPlayerUnitEvent(t, Player(i), EVENT_PLAYER_UNIT_DEATH, null)
        set i = i + 1
    endloop
    call TriggerAddCondition(t, Condition(function VH_OnDeath))
    set i = 0
    loop
        exitwhen i > 31
        set VH_SpI[i] = VD_Id(SubString("AVn1AVn2AVn3AVn4AVa1AVa2AVa3AVa4AVh1AVh2AVh3AVh4AVd1AVd2AVd3AVd4ABj1ABj2ABj3ABj4ABv1ABv2ABv3ABv4ABd1ABd2ABd3ABd4ABi1ABi2ABi3ABi4", 4 * i, 4 * i + 4))
        set i = i + 1
    endloop
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(t, Condition(function VH_OnSpell))
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddCondition(t, Condition(function VH_OnWound))
    call TimerStart(CreateTimer(), 2.5, true, function VH_Tick)
    // (the Voidlings' orders filled a third of the log)
    set VD_Trace = false
    set t = null
endfunction
