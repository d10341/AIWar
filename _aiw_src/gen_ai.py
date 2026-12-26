"""Generate the AIWar melee AI scripts (Scripts\\<race>.ai) from Blizzard's 1.31 race AIs.

The Blizzard build orders / hero skills are kept. What changes:
  * the attack thread is replaced by AIW_Attack: when the map's team commander takes control
    (CommandAI 7001) the army only does what the commander says (gather / attack / retreat /
    fall back to a point) and creeps on its own while it has no orders; without a commander the
    stock attack_sequence runs unchanged
  * AIW_Extra runs after the stock build order: farms ahead of supply, more production
    buildings and an army that grows with time and money instead of a fixed size

The Void, the Highborne, the Naga, the Nerubians and the High Elves (NEW_RACES) have no Blizzard script to start from, and
common.ai knows neither their halls nor their workers. Their void.ai / highborne.ai / naga.ai / nerubian.ai / highelf.ai hold
only the army part above (AIW_Attack and its commands); workers, buildings, research, heroes and units are run from the map
script (ra_code.j).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'ref_131')
OUT = os.path.join(HERE, 'out')

GLOBALS = r'''
    // ---- AIWar additions ----
    integer aiw_lvl = 2
    boolean aiw_cmd = false
    boolean aiw_solo = false
    boolean aiw_noCreep = false
    integer aiw_mode = 0
    integer aiw_tx = 0
    integer aiw_ty = 0
    integer aiw_hx = 0
    integer aiw_hy = 0
    integer aiw_sentMode = -1
    integer aiw_sentX = 0
    integer aiw_sentY = 0
    integer aiw_sentTick = 0
    integer aiw_tick = 0
    integer aiw_ecoTicks = 0
    integer array aiw_army
    integer aiw_armyN = 0
    integer array aiw_core
    integer array aiw_coreFood
    integer array aiw_coreW
    integer array aiw_coreReq
    integer aiw_coreN = 0
    integer array aiw_hero
    integer aiw_heroN = 0
    integer aiw_farm = 0
    integer aiw_farmFood = 6
    integer aiw_factory = 0
    integer aiw_peon = 0
    integer aiw_peonMax = 0
    integer aiw_keepId = 0
    integer aiw_keepN = 0
    unit aiw_creep = null
    unit aiw_target = null
    integer aiw_creepCool = 0
'''

COMMON = r'''
//============================================================================
//  AIWar: shared part (generated)
//============================================================================
function AIW_AddArmy takes integer id returns nothing
    set aiw_army[aiw_armyN] = id
    set aiw_armyN = aiw_armyN + 1
endfunction

function AIW_AddCore takes integer id, integer food, integer weight, integer req returns nothing
    set aiw_core[aiw_coreN] = id
    set aiw_coreFood[aiw_coreN] = food
    set aiw_coreW[aiw_coreN] = weight
    set aiw_coreReq[aiw_coreN] = req
    set aiw_coreN = aiw_coreN + 1
endfunction

function AIW_Decode takes integer d returns nothing
    local integer xi = d / 8192
    local integer yi = d - xi * 8192
    set aiw_tx = xi * 8 - 32768
    set aiw_ty = yi * 8 - 32768
endfunction

function AIW_HasHero takes integer id returns boolean
    local integer i = 0
    loop
        exitwhen i >= aiw_heroN
        if aiw_hero[i] == id then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

// commands from the map script (CommandAI). Data of point commands = packed x/y.
function AIW_ReadCommands takes nothing returns nothing
    local integer c
    local integer d
    loop
        exitwhen CommandsWaiting() <= 0
        set c = GetLastCommand()
        set d = GetLastData()
        call PopLastCommand()
        if c == 7001 then
            set aiw_cmd = true
        elseif c == 7002 then
            set aiw_cmd = true
            set aiw_mode = 1
            call AIW_Decode(d)
        elseif c == 7003 then
            set aiw_cmd = true
            set aiw_mode = 2
            call AIW_Decode(d)
        elseif c == 7004 then
            set aiw_cmd = true
            set aiw_mode = 3
        elseif c == 7005 then
            set aiw_mode = 0
        elseif c == 7006 then
            if aiw_heroN < 8 and not AIW_HasHero(d) then
                set aiw_hero[aiw_heroN] = d
                set aiw_heroN = aiw_heroN + 1
            endif
        elseif c == 7007 then
            set aiw_cmd = true
            set aiw_mode = 4
            call AIW_Decode(d)
        elseif c == 7008 then
            set aiw_solo = true
            set aiw_mode = 0
            set aiw_creep = null
        elseif c == 7009 then
            set aiw_solo = false
            set aiw_creep = null
        elseif c == 7010 then
            // fighting phase: the map's commander moves the army unit by unit from now on.
            // Release everything from the attack captain and never touch it again.
            set aiw_noCreep = true
            set aiw_creep = null
            call InitAssault()
            call SetGroupsFlee(false)
        endif
    endloop
endfunction

function AIW_ArmyCount takes nothing returns integer
    local integer i = 0
    local integer c = 0
    local integer n
    loop
        exitwhen i >= aiw_armyN
        set n = GetUnitCountDone(aiw_army[i])
        if aiw_army[i] == aiw_keepId then
            set n = n - aiw_keepN
        endif
        if n > 0 then
            set c = c + n
        endif
        set i = i + 1
    endloop
    return c
endfunction

// re-forming is worth the walk home only when the captain is home, empty, or has less
// than half of the army with it (the rest is idle at home and must be brought along)
function AIW_NeedForm takes nothing returns boolean
    return CaptainIsHome() or CaptainIsEmpty() or CaptainGroupSize() * 2 < AIW_ArmyCount()
endfunction

function AIW_ArmyFood takes nothing returns integer
    local integer i = 0
    local integer f = 0
    loop
        exitwhen i >= aiw_coreN
        set f = f + GetUnitCountDone(aiw_core[i]) * aiw_coreFood[i]
        set i = i + 1
    endloop
    return f
endfunction

// put every fighting unit into the attack captain (reinforcements join on the way)
function AIW_Form takes nothing returns nothing
    local integer i = 0
    local integer n
    local integer id
    call InitAssault()
    loop
        exitwhen i >= aiw_armyN
        set id = aiw_army[i]
        set n = GetUnitCountDone(id)
        if id == aiw_keepId then
            set n = n - aiw_keepN
        endif
        if n > 0 then
            call AddAssault(n, id)
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= aiw_heroN
        set n = GetUnitCountDone(aiw_hero[i])
        if n > 0 then
            call AddAssault(n, aiw_hero[i])
        endif
        set i = i + 1
    endloop
endfunction

// Captain orders work like Blizzard's own attack code: form the group ONCE, give one
// order, then leave the captain alone (it fights on its own). Re-forming every few
// seconds makes the captain walk back home to collect units, so it is only done when
// the order changes, or every ~40 s (reinforcements) while the group is not fighting.
// the enemy building (else enemy unit) closest to (x, y): attacks go at a UNIT. An
// AttackMoveXY at the centre of a town hall is not walkable, and a captain that cannot
// find a path walks back home - that was the army turning round on its way.
function AIW_FindTarget takes integer x, integer y returns unit
    local group g = CreateGroup()
    local unit u
    local unit best = null
    local unit bestUnit = null
    local real d
    local real bd = 100000000.0
    local real bu = 100000000.0
    call GroupEnumUnitsInRange(g, I2R(x), I2R(y), 1800.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if UnitAlive(u) and IsPlayerEnemy(GetOwningPlayer(u), ai_player) and GetPlayerId(GetOwningPlayer(u)) < 12 and not IsUnitHidden(u) then
            set d = (GetUnitX(u) - I2R(x)) * (GetUnitX(u) - I2R(x)) + (GetUnitY(u) - I2R(y)) * (GetUnitY(u) - I2R(y))
            if IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                if d < bd then
                    set bd = d
                    set best = u
                endif
            elseif d < bu then
                set bu = d
                set bestUnit = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if best == null then
        set best = bestUnit
    endif
    set bestUnit = null
    return best
endfunction

function AIW_Send takes integer mode, integer x, integer y returns nothing
    local boolean changed = mode != aiw_sentMode or x != aiw_sentX or y != aiw_sentY
    local integer w = 0
    if mode == 2 and (aiw_target == null or not UnitAlive(aiw_target)) then
        set changed = true
    endif
    if not changed then
        if mode == 3 or mode == 4 then
            return
        endif
        if aiw_tick - aiw_sentTick < 20 or CaptainInCombat(true) or not AIW_NeedForm() then
            return
        endif
    endif
    set aiw_sentMode = mode
    set aiw_sentX = x
    set aiw_sentY = y
    set aiw_sentTick = aiw_tick
    if mode == 3 then
        call SetCaptainHome(ATTACK_CAPTAIN, I2R(aiw_hx), I2R(aiw_hy))
        call CaptainGoHome()
    elseif mode == 4 then
        call SetCaptainHome(ATTACK_CAPTAIN, I2R(x), I2R(y))
        call CaptainGoHome()
    else
        // while attacking the commander decides retreats: no engine "group flee"
        call SetGroupsFlee(mode != 2)
        call SetCaptainHome(ATTACK_CAPTAIN, I2R(aiw_hx), I2R(aiw_hy))
        // forming makes the captain walk HOME to collect its units: only when it is home,
        // empty, or most of the army is still at home. At home, wait (max 15 s) until
        // the group has assembled so the army leaves together, like Blizzard's FormGroup.
        if AIW_NeedForm() then
            call AIW_Form()
            if mode == 1 and aiw_lvl >= 2 then
                call RemoveInjuries()
            endif
            if CaptainIsHome() then
                loop
                    exitwhen w >= 15 or CaptainIsFull() or CaptainInCombat(true) or CommandsWaiting() > 0
                    call Sleep(1)
                    set w = w + 1
                endloop
            endif
        endif
        if mode == 2 then
            set aiw_target = AIW_FindTarget(x, y)
        else
            set aiw_target = null
        endif
        if aiw_target != null then
            call AttackMoveKill(aiw_target)
        else
            call AttackMoveXY(x, y)
        endif
    endif
endfunction

// no orders from the commander: clear creep camps the army can handle (or, playing
// alone, hit an enemy). Nothing to do = stay where you are, no orders at all.
function AIW_Creep takes nothing returns nothing
    local integer food = AIW_ArmyFood()
    local integer maxl
    if aiw_noCreep and not aiw_solo then
        return
    endif
    if aiw_creepCool > 0 then
        set aiw_creepCool = aiw_creepCool - 1
        return
    endif
    if food < 6 + 4 * (3 - aiw_lvl) then
        return
    endif
    if aiw_creep != null and UnitAlive(aiw_creep) then
        // still on it: only after the fight ends and the group is hurt, go home to heal
        if not CaptainInCombat(true) and CaptainReadinessHP() <= 40 then
            set aiw_creep = null
            set aiw_creepCool = 15
            call AIW_Send(3, aiw_hx, aiw_hy)
        endif
        return
    endif
    set aiw_creep = null
    if aiw_solo and food >= 50 - 8 * aiw_lvl then
        set aiw_creep = GetMegaTarget()
        if aiw_creep == null then
            set aiw_creep = GetEnemyExpansion()
        endif
    endif
    if aiw_creep == null then
        if CaptainReadinessHP() <= 50 then
            set aiw_creepCool = 5
            return
        endif
        if aiw_lvl >= 3 then
            set maxl = food * 7 / 10 + 4
        elseif aiw_lvl == 2 then
            set maxl = food * 6 / 10 + 2
        else
            set maxl = food / 2
        endif
        set aiw_creep = GetCreepCamp(0, maxl, food >= 30)
    endif
    if aiw_creep == null then
        set aiw_creepCool = 8
        return
    endif
    if AIW_NeedForm() then
        call AIW_Form()
    endif
    call AttackMoveKill(aiw_creep)
    set aiw_sentMode = 9
    set aiw_sentTick = aiw_tick
endfunction

function AIW_Attack takes nothing returns nothing
    local boolean defending = false
    loop
        exitwhen GetUnitCountDone(hero_id) > 0
        call AIW_ReadCommands()
        call Sleep(2)
    endloop
    call AIW_ReadCommands()
    if not aiw_cmd then
        call attack_sequence()
        return
    endif
    loop
        call AIW_ReadCommands()
        call AIW_RaceTick()
        set aiw_tick = aiw_tick + 1
        if aiw_noCreep and not aiw_solo then
            // the commander gives the unit orders: keep the captain empty
            if CaptainGroupSize() > 0 then
                call InitAssault()
            endif
        elseif TownThreatened() and aiw_mode != 2 then
            if not defending then
                set defending = true
                set aiw_creep = null
                call AIW_Send(1, aiw_hx, aiw_hy)
            endif
        elseif defending then
            // threat over: forget the defence order so the next order is issued fresh
            set defending = false
            set aiw_sentMode = -1
        elseif aiw_mode == 0 then
            if aiw_sentMode != 9 and aiw_sentMode != 0 and aiw_sentMode != -1 then
                set aiw_sentMode = 0
            endif
            call AIW_Creep()
        else
            set aiw_creep = null
            call AIW_Send(aiw_mode, aiw_tx, aiw_ty)
        endif
        call Sleep(2)
    endloop
endfunction

// economy on top of the stock build order: supply ahead of need, more barracks,
// and an army that keeps growing with game time and money
function AIW_Extra takes nothing returns nothing
    local integer used = FoodUsed()
    local integer ceiling = GetPlayerState(ai_player, PLAYER_STATE_FOOD_CAP_CEILING)
    local integer minutes
    local integer target
    local integer capEst
    local integer buffer
    local integer army
    local integer i
    local integer r
    local integer n
    set aiw_ecoTicks = aiw_ecoTicks + 1
    set minutes = aiw_ecoTicks / 20
    if aiw_lvl >= 3 then
        set target = 40 + minutes * 20
        set buffer = 16
        if target > 300 then
            set target = 300
        endif
    elseif aiw_lvl == 2 then
        set target = 30 + minutes * 12
        set buffer = 10
        if target > 250 then
            set target = 250
        endif
    else
        set target = 20 + minutes * 4
        set buffer = 6
        if target > 150 then
            set target = 150
        endif
    endif
    if ceiling > 0 and target > ceiling then
        set target = ceiling
    endif
    if minutes < 3 then
        return
    endif
    // workers
    if aiw_lvl >= 2 and aiw_peonMax > 0 and GetMinesOwned() >= 2 then
        call SetBuildUnit(aiw_peonMax, aiw_peon)
    endif
    // production buildings
    if aiw_lvl >= 2 and aiw_factory != 0 then
        set n = 1 + used / 45
        if n > aiw_lvl + 1 then
            set n = aiw_lvl + 1
        endif
        call SetBuildUnit(n, aiw_factory)
    endif
    // army
    set army = target - 30
    if army < 10 then
        return
    endif
    set r = 1
    loop
        exitwhen r > 4
        set i = 0
        loop
            exitwhen i >= aiw_coreN
            if aiw_coreReq[i] == 0 or GetUnitCountDone(aiw_coreReq[i]) > 0 then
                set n = army * aiw_coreW[i] / 100 * r / 4 / aiw_coreFood[i]
                if n > 0 then
                    call SetBuildUnit(n, aiw_core[i])
                endif
            endif
            set i = i + 1
        endloop
        set r = r + 1
    endloop
endfunction
'''

SUPPLY = r"""
// supply goes FIRST in the build list (the build loop stops at the first thing it cannot
// afford, so farms placed at the end were never reached and the AI sat supply-blocked)
function AIW_Supply takes nothing returns nothing
    local integer used = FoodUsed()
    local integer capEst = FoodCap() + (TownCount(aiw_farm) - TownCountDone(aiw_farm)) * aiw_farmFood
    local integer buffer = 4 + 4 * aiw_lvl
    if aiw_farm == 0 or aiw_ecoTicks < 40 then
        return
    endif
    if capEst < used + buffer and capEst < GetPlayerState(ai_player, PLAYER_STATE_FOOD_CAP_CEILING) then
        call SetBuildUnit(TownCount(aiw_farm) + 1, aiw_farm)
    endif
endfunction

"""

# per race: init (after PickMeleeHero) and race tick
RACES = {
    'human': dict(
        init=r'''
    set aiw_farm = HOUSE
    set aiw_farmFood = 6
    set aiw_factory = BARRACKS
    set aiw_peon = PEASANT
    set aiw_peonMax = 22
    call AIW_AddArmy(FOOTMAN)
    call AIW_AddArmy(RIFLEMAN)
    call AIW_AddArmy(KNIGHT)
    call AIW_AddArmy(PRIEST)
    call AIW_AddArmy(SORCERESS)
    call AIW_AddArmy(SPELL_BREAKER)
    call AIW_AddArmy(MORTAR)
    call AIW_AddArmy(COPTER)
    call AIW_AddArmy(GRYPHON)
    call AIW_AddArmy(DRAGON_HAWK)
    call AIW_AddCore(FOOTMAN, 2, 20, 0)
    call AIW_AddCore(RIFLEMAN, 3, 25, BLACKSMITH)
    call AIW_AddCore(PRIEST, 2, 8, SANCTUM)
    call AIW_AddCore(SORCERESS, 2, 7, SANCTUM)
    call AIW_AddCore(MORTAR, 3, 8, WORKSHOP)
    call AIW_AddCore(KNIGHT, 4, 22, CASTLE)
    call AIW_AddCore(GRYPHON, 4, 10, AVIARY)
''', tick=''),
    'orc': dict(
        init=r'''
    set aiw_farm = BURROW
    set aiw_farmFood = 10
    set aiw_factory = ORC_BARRACKS
    set aiw_peon = PEON
    set aiw_peonMax = 20
    call AIW_AddArmy(GRUNT)
    call AIW_AddArmy(HEAD_HUNTER)
    call AIW_AddArmy(RAIDER)
    call AIW_AddArmy(CATAPULT)
    call AIW_AddArmy(SHAMAN)
    call AIW_AddArmy(WITCH_DOCTOR)
    call AIW_AddArmy(SPIRIT_WALKER)
    call AIW_AddArmy(KODO_BEAST)
    call AIW_AddArmy(WYVERN)
    call AIW_AddArmy(TAUREN)
    call AIW_AddCore(GRUNT, 3, 30, 0)
    call AIW_AddCore(HEAD_HUNTER, 2, 15, FORGE)
    call AIW_AddCore(SHAMAN, 2, 8, LODGE)
    call AIW_AddCore(RAIDER, 3, 12, BESTIARY)
    call AIW_AddCore(CATAPULT, 3, 5, FORGE)
    call AIW_AddCore(WYVERN, 4, 15, BESTIARY)
    call AIW_AddCore(TAUREN, 5, 15, TOTEM)
''', tick=''),
    'undead': dict(
        init=r'''
    set aiw_farm = ZIGGURAT_1
    set aiw_farmFood = 10
    set aiw_factory = CRYPT
    set aiw_peon = 0
    set aiw_peonMax = 0
    set aiw_keepId = GHOUL
    set aiw_keepN = 4
    call AIW_AddArmy(GHOUL)
    call AIW_AddArmy(CRYPT_FIEND)
    call AIW_AddArmy(GARGOYLE)
    call AIW_AddArmy(ABOMINATION)
    call AIW_AddArmy(MEAT_WAGON)
    call AIW_AddArmy(NECRO)
    call AIW_AddArmy(BANSHEE)
    call AIW_AddArmy(FROST_WYRM)
    call AIW_AddCore(GHOUL, 2, 20, 0)
    call AIW_AddCore(CRYPT_FIEND, 3, 30, GRAVEYARD)
    call AIW_AddCore(NECRO, 2, 8, DAMNED_TEMPLE)
    call AIW_AddCore(ABOMINATION, 4, 22, SLAUGHTERHOUSE)
    call AIW_AddCore(MEAT_WAGON, 2, 5, SLAUGHTERHOUSE)
    call AIW_AddCore(FROST_WYRM, 7, 15, BONEYARD)
''', tick=r'''
    if aiw_cmd then
        set AG = GetUnitCountDone(GHOUL) - aiw_keepN
        if AG < 0 then
            set AG = 0
        endif
    endif
'''),
    'elf': dict(
        init=r'''
    set aiw_farm = MOON_WELL
    set aiw_farmFood = 10
    set aiw_factory = ANCIENT_WAR
    set aiw_peon = WISP
    set aiw_peonMax = 20
    call AIW_AddArmy(ARCHER)
    call AIW_AddArmy(HUNTRESS)
    call AIW_AddArmy(BALLISTA)
    call AIW_AddArmy(DRYAD)
    call AIW_AddArmy(DRUID_CLAW)
    call AIW_AddArmy(DRUID_TALON)
    call AIW_AddArmy(MOUNTAIN_GIANT)
    call AIW_AddArmy(HIPPO)
    call AIW_AddArmy(HIPPO_RIDER)
    call AIW_AddArmy(CHIMAERA)
    call AIW_AddCore(ARCHER, 2, 20, 0)
    call AIW_AddCore(HUNTRESS, 3, 25, HUNTERS_HALL)
    call AIW_AddCore(DRYAD, 3, 10, ANCIENT_LORE)
    call AIW_AddCore(DRUID_CLAW, 4, 20, ANCIENT_LORE)
    call AIW_AddCore(MOUNTAIN_GIANT, 7, 10, ANCIENT_LORE)
    call AIW_AddCore(CHIMAERA, 5, 15, CHIMAERA_ROOST)
''', tick=''),
}

INIT_TAIL = r'''
    set aiw_lvl = MeleeDifficulty()
    set aiw_hx = R2I(GetStartLocationX(GetPlayerStartLocation(Player(GetAiPlayer()))))
    set aiw_hy = R2I(GetStartLocationY(GetPlayerStartLocation(Player(GetAiPlayer()))))
    call AIW_AddArmy(hero_id)
    call AIW_AddArmy(hero_id2)
    call AIW_AddArmy(hero_id3)
'''

# the new races: their heroes and fighting units (id, food). The Void's Voidlings are missing on purpose:
# they eat trees, and the attack captain would take them along
NEW_RACES = {
    'void': (('HV01', 'HV02', 'HV03', 'HV04'),
             (('uV03', 3), ('uV04', 2), ('uV05', 4), ('uV06', 2), ('uV07', 2), ('uV08', 5), ('uV09', 4), ('uV10', 7),
              ('uV13', 5))),
    'highborne': (('HH01', 'HH02', 'HH03', 'HH04'),
                  (('hB02', 2), ('hB03', 2), ('hB04', 3), ('hB05', 2), ('hB06', 2), ('hB07', 3), ('hB08', 3), ('hB09', 5),
                   ('hB10', 2), ('hB11', 5), ('hB14', 4), ('hB15', 3))),
    'naga': (('HG01', 'HG02', 'HG03', 'HG04'),
             (('nG02', 2), ('nG03', 3), ('nG04', 4), ('nG05', 3), ('nG06', 2), ('nG07', 2), ('nG08', 3), ('nG09', 8), ('nG10', 5),
              ('nG11', 3), ('nG12', 4))),
    'nerubian': (('HN01', 'HN02', 'HN03', 'HN04'),
                 (('nN03', 2), ('nN04', 3), ('nN05', 3), ('nN06', 1), ('nN07', 2), ('nN08', 2), ('nN09', 5), ('nN10', 3), ('nN11', 5),
                  ('nN12', 5))),
    'highelf': (('HZ01', 'HZ02', 'HZ03', 'HZ04'),
                (('hE03', 2), ('hE04', 2), ('hE05', 3), ('hE06', 3), ('hE07', 3), ('hE08', 3), ('hE09', 5), ('hE10', 2), ('hE11', 2),
                 ('hE12', 3), ('hE13', 3), ('hE14', 4))),
}

NEW_MAIN = r'''
//============================================================================
//  the race has no build order here: ra_code.j in the map script runs its economy
//============================================================================
function AIW_NoSkills takes nothing returns integer
    // the map script learns the heroes' skills
    return 0
endfunction

function AIW_NoPeons takes nothing returns nothing
    call SleepForever()
endfunction

function main takes nothing returns nothing
    call AIW_Init()
    call StandardAI(function AIW_NoSkills, function AIW_NoPeons, function AIW_Attack)
    // the workers belong to the map script, repairs too
    call SetPeonsRepair(false)
    call SleepForever()
endfunction
'''


def gen_new(race):
    heroes, army = NEW_RACES[race]
    block = COMMON[:COMMON.index('// economy on top of the stock build order')]
    old = """    loop
        exitwhen GetUnitCountDone(hero_id) > 0
        call AIW_ReadCommands()
        call Sleep(2)
    endloop
    call AIW_ReadCommands()
    if not aiw_cmd then
        call attack_sequence()
        return
    endif
"""
    assert block.count(old) == 1
    block = block.replace(old, """    // any hero, or a fair number of units
    loop
        exitwhen AIW_HeroOut() or AIW_ArmyFood() >= 20 or aiw_noCreep
        call AIW_ReadCommands()
        call Sleep(2)
    endloop
    call AIW_ReadCommands()
    if not aiw_cmd then
        // no commander: play alone
        set aiw_solo = true
    endif
""")
    block = block.replace('        call AIW_RaceTick()\n', '')
    head = 'function AIW_Attack takes'
    assert block.count(head) == 1
    block = block.replace(head, '''function AIW_HeroOut takes nothing returns boolean
    local integer i = 0
    loop
        exitwhen i >= aiw_heroN
        if GetUnitCountDone(aiw_hero[i]) > 0 then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

''' + head)
    init = ''.join("    set aiw_hero[%d] = '%s'\n" % x for x in enumerate(heroes))
    init += '    set aiw_heroN = %d\n' % len(heroes)
    init += ''.join("    call AIW_AddArmy('%s')\n    call AIW_AddCore('%s', %d, 0, 0)\n" % (u, u, f) for u, f in army)
    init += """    set aiw_lvl = MeleeDifficulty()
    set aiw_hx = R2I(GetStartLocationX(GetPlayerStartLocation(Player(GetAiPlayer()))))
    set aiw_hy = R2I(GetStartLocationY(GetPlayerStartLocation(Player(GetAiPlayer()))))
"""
    src = ('//============================================================================\n'
           '//  %s, AIWar melee AI script (generated by gen_ai.py)\n'
           '//============================================================================\n'
           'globals\n' % race + GLOBALS + 'endglobals\n' + block
           + '\nfunction AIW_Init takes nothing returns nothing\n' + init + 'endfunction\n' + NEW_MAIN)
    return src.replace('\n', '\r\n')


def gen(race):
    src = open(os.path.join(REF, race + '_ai.txt'), encoding='latin-1').read()
    cfg = RACES[race]
    assert src.count('endglobals') == 1
    src = src.replace('endglobals', GLOBALS + 'endglobals', 1)
    block = COMMON.replace('function AIW_Attack takes', 'AIW_RACE_TICK\nfunction AIW_Attack takes')
    block = block.replace('AIW_RACE_TICK', 'function AIW_RaceTick takes nothing returns nothing\n' + cfg['tick'] + 'endfunction\n')
    block += '\nfunction AIW_Init takes nothing returns nothing\n' + cfg['init'] + INIT_TAIL + 'endfunction\n\n'
    marker = 'function peon_assignment takes'
    assert src.count(marker) == 1, race
    src = src.replace(marker, block + marker, 1)
    # supply check right at the top of the build list
    assert src.count('function build_sequence takes') == 1, race
    src = src.replace('function build_sequence takes', SUPPLY + 'function build_sequence takes', 1)
    bs = src.index('function build_sequence takes')
    k = src.index('call InitBuildArray()', bs)
    e = src.index(chr(10), k)
    src = src[:e + 1] + '    call AIW_Supply()' + chr(10) + src[e + 1:]
    # extras after the stock build order
    n = len(re.findall(r'\n(\s*)call build_sequence\(\)\n', src))
    assert n == 1, (race, n)
    src = re.sub(r'\n(\s*)call build_sequence\(\)\n', r'\n\1call build_sequence()\n\1call AIW_Extra()\n', src, count=1)
    # main: init + our attack thread
    assert src.count('function attack_sequence)') == 1, race
    src = src.replace('function attack_sequence)', 'function AIW_Attack)')
    m = re.search(r'\n(\s*)call set_skills\(\)\n', src)
    assert m, race
    src = src[:m.end()] + m.group(1) + 'call AIW_Init()\n' + src[m.end():]
    return src.replace('\n', '\r\n')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for r in RACES:
        open(os.path.join(OUT, r + '.ai'), 'w', encoding='latin-1', newline='').write(gen(r))
        print('ok', r)
    for r in NEW_RACES:
        open(os.path.join(OUT, r + '.ai'), 'w', encoding='latin-1', newline='').write(gen_new(r))
        print('ok', r)
