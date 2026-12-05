"""Generates war3map.j (JASS) for the MapGen maps (Great River, Frostfall). Map specifics come from lay.cfg."""
import math
import random
import divine
from objects import XP_TOMES
from objects import ITEM_IDS, ARMORY_ID, STAT_IDS, MARKET_POOL, SUPER_POOL, SUPER_ITEMS, SUMMON_RELICS, DIVINE_IDS, SUPER_PER

MAP_TITLE = 'Great River 6v6 - AI Wars'

DEFAULT_CFG = dict(
    title=MAP_TITLE,
    desc_script='6 vs 6 on a huge map: two kingdoms on either side of a great river, 39 gold mines, five river crossings, '
                'guarded hills, harvestable forests, creep camps, shops and taverns. Up to 12 players. Host chooses an AI '
                'difficulty tier (8 levels) on top of the lobby Easy / Normal / Insane setting.',
    forces=('West Kingdom', 'East Kingdom'),
    amb_day='LordaeronSummerDay', amb_night='LordaeronSummerNight',
    fog=(3600.0, 9500.0, 0.62, 0.72, 0.85),
    weather=None,          # filled from the map size: rays of light everywhere + mist over the river
    sites=None,            # [[(x, y) * n] west half, [(x, y) * n] east half] world coords -> randomized spawns
)
BS = '\\\\'          # an escaped backslash inside a JASS string literal

# (name, hp handicap, xp handicap, income bonus, start gold, start lumber, description)
TIERS = [
    ('Rookie',     0.60, 0.50, -0.40,    0,    0, 'AI has 60% health and 40% less income'),
    ('Easy',       0.80, 0.75, -0.20,    0,    0, 'AI has 80% health and 20% less income'),
    ('Normal',     1.00, 1.00,  0.00,    0,    0, 'Standard AI'),
    ('Hard',       1.00, 1.25,  0.25,  300,  150, 'AI earns +25% resources, 1.25x hero XP'),
    ('Expert',     1.00, 1.50,  0.50,  600,  300, 'AI earns +50% resources, 1.5x hero XP'),
    ('Insane',     1.00, 2.00,  1.00, 1000,  500, 'AI earns +100% resources, 2x hero XP'),
    ('Nightmare',  1.00, 3.00,  1.75, 2000, 1000, 'AI earns +175% resources, 3x hero XP'),
    ('Hell',       1.00, 4.00,  3.00, 4000, 2000, 'AI earns +300% resources, 4x hero XP'),
]


NEW_DROP = r"""function RandomCustomItem takes nothing returns integer
    local integer r = GetRandomInt(0, %d)
%s    return 'I000'
endfunction

function Creep_DropItem takes nothing returns nothing
    local unit u = GetDyingUnit()
    local integer lvl = GetUnitLevel(u)
    local integer lv = 1 + lvl / 2
    local integer id = 0
    local integer r
    local item it = null
    if GetUnitTypeId(u) == 'nrwm' or (lvl >= 6 and GetRandomInt(1, 100) <= 12) then
        // legendary drop (only sold at the River Armory otherwise)
        set it = CreateItem(RandomCustomItem(), GetUnitX(u), GetUnitY(u))
    elseif GetRandomInt(1, 100) <= 20 + lvl * 5 then
        if lv > 8 then
            set lv = 8
        endif
        set r = GetRandomInt(1, 100)
        if r <= 40 then
            set id = ChooseRandomItemEx(ITEM_TYPE_CHARGED, lv)
        elseif r <= 75 then
            set id = ChooseRandomItemEx(ITEM_TYPE_PERMANENT, lv)
        else
            set id = ChooseRandomItemEx(ITEM_TYPE_POWERUP, lv)
        endif
        if id != 0 and id != -1 then
            set it = CreateItem(id, GetUnitX(u), GetUnitY(u))
        endif
    endif
    if it != null then
        call UpdateStockAvailability(it)
    endif
    set it = null
    set u = null
endfunction

//---------------------------------------------------------------------------
//  marketplaces / armories, starting units without heroes
//---------------------------------------------------------------------------
function RandomStatItem takes nothing returns integer
    return mkPool[GetRandomInt(0, 99)]
endfunction

// one marketplace button (slot s) holds one of the 5 items assigned to that button
function MarketSetSlot takes integer m, integer s returns nothing
    local unit u = mkUnit[m]
    local integer old = mkStock[m * 12 + s]
    local integer new = mkPool[s * 10 + GetRandomInt(0, 9)]
    local integer tries = 0
@@XPTOME@@
    loop
        exitwhen new != old or tries > 8
        set new = mkPool[s * 10 + GetRandomInt(0, 9)]
        set tries = tries + 1
    endloop
    if old != 0 then
        call RemoveItemFromStock(u, old)
    endif
    call AddItemToStock(u, new, 1, 1)
    set mkStock[m * 12 + s] = new
    set u = null
endfunction

@@SUMMON@@
// relic buttons (10 and 11): rarely filled, and an unsold relic may leave again
function MarketSuperSlot takes integer m, integer s returns nothing
    local unit u = mkUnit[m]
    local integer cur = mkStock[m * 12 + s]
    local integer id
    local integer w
    if cur == 0 then
        if GetRandomInt(1, 100) <= 4 then
            // weighted draw: summoning relics 100, other relics 40, the Infernal Scepter 10 (4x rarer than the rest)
            loop
                set id = mkSuper[(s - 10) * @@SPER@@ + GetRandomInt(0, @@SPER1@@)]
                set w = 40
                if IsSummonRelic(id) then
                    set w = 100
                elseif id == 'I058' then
                    set w = 10
                endif
                exitwhen GetRandomInt(1, 100) <= w
            endloop
            call AddItemToStock(u, id, 1, 1)
            set mkStock[m * 12 + s] = id
            call Msg("|cffff8000A relic has appeared at a Marketplace!|r  (" + GetObjectName(id) + "|cffff8000)|r")
            call PingMinimap(GetUnitX(u), GetUnitY(u), 4.0)
        endif
    elseif GetRandomInt(1, 100) <= 40 then
        call RemoveItemFromStock(u, cur)
        set mkStock[m * 12 + s] = 0
    endif
    set u = null
endfunction

// every minute: 5 random buttons of each marketplace get a new item, sold-out buttons are refilled
function MarketRotate takes nothing returns nothing
    local integer m = 0
    local integer s
    local integer k
    local integer j
    local integer tmp
    local integer array order
    loop
        exitwhen m >= mkCount
        set s = 0
        loop
            exitwhen s >= 10
            set order[s] = s
            set s = s + 1
        endloop
        set s = 9
        loop
            exitwhen s <= 0
            set j = GetRandomInt(0, s)
            set tmp = order[s]
            set order[s] = order[j]
            set order[j] = tmp
            set s = s - 1
        endloop
        set k = 0
        loop
            exitwhen k >= 10
            if k < 5 or mkStock[m * 12 + order[k]] == 0 then
                call MarketSetSlot(m, order[k])
            endif
            set k = k + 1
        endloop
        call MarketSuperSlot(m, 10)
        call MarketSuperSlot(m, 11)
        set m = m + 1
    endloop
endfunction

function MarketSold takes nothing returns nothing
    local unit u = GetSellingUnit()
    local integer id = GetItemTypeId(GetSoldItem())
    local integer m = 0
    local integer s
    loop
        exitwhen m >= mkCount
        if mkUnit[m] == u then
            set s = 0
            loop
                exitwhen s >= 12
                if mkStock[m * 12 + s] == id then
                    set mkStock[m * 12 + s] = 0
                endif
                set s = s + 1
            endloop
        endif
        set m = m + 1
    endloop
    set u = null
endfunction

function SetupShops takes nothing returns nothing
    local group g = CreateGroup()
    local unit u
    local integer m
    local integer s
    local trigger t = CreateTrigger()
    // the marketplaces are fully managed by this map: stop the default random restock
    call PauseTimer(bj_stockUpdateTimer)
    call GroupEnumUnitsOfPlayer(g, Player(PLAYER_NEUTRAL_PASSIVE), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetUnitTypeId(u) == '%s' then
            call SetItemTypeSlots(u, 12)
        elseif GetUnitTypeId(u) == 'nmrk' and mkCount < 16 then
            call SetItemTypeSlots(u, 12)
            set mkUnit[mkCount] = u
            set mkCount = mkCount + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set m = 0
    loop
        exitwhen m >= mkCount
        set s = 0
        loop
            exitwhen s >= 10
            call MarketSetSlot(m, s)
            set s = s + 1
        endloop
        set m = m + 1
    endloop
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL_ITEM, null)
    call TriggerAddAction(t, function MarketSold)
    call TimerStart(CreateTimer(), 60.0, true, function MarketRotate)
    set t = null
endfunction

function StartingUnitsNoHero takes nothing returns nothing
    local integer index = 0
    local player p
    local location loc
    local race r
    call Preloader("scripts%sSharedMelee.pld")
    loop
        set p = Player(index)
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING then
            set loc = Location(spawnX[index], spawnY[index])
            set r = GetPlayerRace(p)
            if r == RACE_HUMAN then
                call MeleeStartingUnitsHuman(p, loc, false, true, true)
            elseif r == RACE_ORC then
                call MeleeStartingUnitsOrc(p, loc, false, true, true)
            elseif r == RACE_UNDEAD then
                call MeleeStartingUnitsUndead(p, loc, false, true, true)
            elseif r == RACE_NIGHTELF then
                call MeleeStartingUnitsNightElf(p, loc, false, true, true)
            else
                call MeleeStartingUnitsUnknownRace(p, loc, false, true, true)
            endif
            call RemoveLocation(loc)
        endif
        set index = index + 1
        exitwhen index == bj_MAX_PLAYERS
    endloop
    set loc = null
endfunction

"""


def jr(v):
    s = '%.1f' % v
    return s


def _drop_code():
    ifs = ''.join("    if r == %d then\n        return '%s'\n    endif\n" % (i, iid) for i, iid in enumerate(ITEM_IDS))
    summon = 'function IsSummonRelic takes integer id returns boolean' + chr(10) + '    return ' + ' or '.join("id == '%s'" % r for r in SUMMON_RELICS) + chr(10) + 'endfunction' + chr(10)
    # experience tome buttons: the tome replaces the stat item with its chance (tries = 99 skips the re-draw loop)
    xp = ''.join("    if s == %d and GetRandomInt(1, 100) <= %d then\n        set new = '%s'\n        set tries = 99\n    endif\n"
                 % (slot, pct, iid) for (iid, ab, x, g, slot, pct, nm) in XP_TOMES)
    return ((NEW_DROP % (len(ITEM_IDS) - 1, ifs, ARMORY_ID, BS)).replace('@@SUMMON@@', summon).replace('@@XPTOME@@', xp.rstrip(chr(10)))
            .replace('@@SPER@@', str(SUPER_PER)).replace('@@SPER1@@', str(SUPER_PER - 1)))



def _shuffle_jass(count_expr):
    """JASS lines: order[0 .. count-1] = 0 .. count-1, then a Fisher-Yates shuffle"""
    return ('    set k = 0\n    loop\n        exitwhen k >= %s\n        set order[k] = k\n        set k = k + 1\n    endloop\n'
            '    set k = %s - 1\n    loop\n        exitwhen k <= 0\n        set j = GetRandomInt(0, k)\n'
            '        set tmp = order[k]\n        set order[k] = order[j]\n        set order[j] = tmp\n        set k = k - 1\n    endloop\n'
            % (count_expr, count_expr))


def randomize_starts_code(cfg):
    """config-time spawn randomization: every slot gets its base site as its real start location"""
    corners = cfg.get('corners')
    sites = cfg.get('sites')
    if not corners and not sites:
        return ''
    L = ['//---------------------------------------------------------------------------\n'
         '//  random spawns, decided while the game sets up the players (so the AI knows its real home)\n'
         '//---------------------------------------------------------------------------\n'
         'function RandomizeStarts takes nothing returns nothing\n'
         '    local real array sx\n    local real array sy\n    local integer array order\n    local integer array pick\n'
         '    local integer array cs\n    local integer i\n    local integer j\n    local integer k\n    local integer tmp\n    local integer h\n']
    pts = [p for (_, lst) in corners for p in lst] if corners else [p for half in sites for p in half]
    for n, (x, y) in enumerate(pts):
        L.append('    set sx[%d] = %s\n    set sy[%d] = %s\n' % (n, jr(x), n, jr(y)))
    if corners:
        # corners 0 SW, 1 SE, 2 NE, 3 NW, three sites each; pairing at random: diagonal, south/north, west/east
        L.append('    set h = GetRandomInt(0, 2)\n'
                 '    if h == 0 then\n        set cs[0] = 0\n        set cs[1] = 2\n        set cs[2] = 1\n        set cs[3] = 3\n'
                 '    elseif h == 1 then\n        set cs[0] = 0\n        set cs[1] = 1\n        set cs[2] = 2\n        set cs[3] = 3\n'
                 '    else\n        set cs[0] = 0\n        set cs[1] = 3\n        set cs[2] = 1\n        set cs[3] = 2\n    endif\n'
                 '    if GetRandomInt(0, 1) == 1 then\n        set tmp = cs[0]\n        set cs[0] = cs[2]\n        set cs[2] = tmp\n'
                 '        set tmp = cs[1]\n        set cs[1] = cs[3]\n        set cs[3] = tmp\n    endif\n')
        for team in (0, 1):
            L.append(_shuffle_jass('6'))
            L.append('    set i = 0\n    loop\n        exitwhen i > 5\n'
                     '        set pick[%d + i] = cs[%d + order[i] / 3] * 3 + ModuloInteger(order[i], 3)\n'
                     '        set i = i + 1\n    endloop\n' % (team * 6, team * 2))
    elif cfg.get('spawn_any'):
        L.append(_shuffle_jass('%d' % len(pts)))
        L.append('    set i = 0\n    loop\n        exitwhen i > 11\n        set pick[i] = order[i]\n        set i = i + 1\n    endloop\n')
    else:
        n = len(sites[0])
        L.append('    set h = GetRandomInt(0, 1)\n')
        for team in (0, 1):
            L.append(_shuffle_jass('%d' % n))
            half = 'h' if team == 0 else '(1 - h)'
            L.append('    set i = 0\n    loop\n        exitwhen i > 5\n        set pick[%d + i] = %s * %d + order[i]\n'
                     '        set i = i + 1\n    endloop\n' % (team * 6, half, n))
    L.append('    set i = 0\n    loop\n        exitwhen i > 11\n        call DefineStartLocation(i, sx[pick[i]], sy[pick[i]])\n'
             '        set i = i + 1\n    endloop\nendfunction\n\n')
    return ''.join(L)



def vault_code(lay):
    """JASS for the ancient vaults: guards with damage bookkeeping, rewards, the random key and the chest"""
    from objects import VAULT_CHEST, VAULT_KEY, VAULT_SQUAD
    vaults = [lay.world(x, y) for (x, y) in getattr(lay, 'vaults', [])]
    fx = 'Abilities' + BS + 'Spells' + BS + 'Human' + BS + 'Resurrect' + BS + 'ResurrectTarget.mdl'
    L = ["""//---------------------------------------------------------------------------
//  ancient vaults: super guardians, damage race, random key, relic chest
//---------------------------------------------------------------------------
function Vault_FindHero takes player p, real x, real y returns unit
    local group g = CreateGroup()
    local unit u
    local unit best = null
    local real bd = 1000000000.0
    local real d
    call GroupEnumUnitsOfPlayer(g, p, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < bd then
                set bd = d
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return best
endfunction

function Vault_Open takes integer v, player p, unit hero returns nothing
    local integer id = mkDivine[GetRandomInt(0, 5)]
    local item it
    set vaultReady[v] = false
    call DestroyEffect(AddSpecialEffect("%s", vaultX[v], vaultY[v]))
    call RemoveUnit(vaultChest[v])
    if hero == null then
        set hero = Vault_FindHero(p, vaultX[v], vaultY[v])
    endif
    set it = CreateItem(id, vaultX[v], vaultY[v])
    if hero != null then
        call UnitAddItem(hero, it)
    endif
    call Msg(GetPlayerName(p) + " opened an |cffff8000Ancient Vault|r and claimed the divine " + GetObjectName(id) + "|r!")
    set it = null
endfunction

function Vault_Resolve takes integer v returns nothing
    local integer i = 0
    local integer top = -1
    local integer n = 0
    local integer r
    local real best = 0.0
    local unit hero
    local item it
    loop
        exitwhen i > 11
        if vaultDmg[v * 12 + i] > 0.0 then
            set n = n + 1
            if vaultDmg[v * 12 + i] > best then
                set best = vaultDmg[v * 12 + i]
                set top = i
            endif
        endif
        set i = i + 1
    endloop
    set vaultReady[v] = true
    if top < 0 then
        return
    endif
    call SetPlayerState(Player(top), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(top), PLAYER_STATE_RESOURCE_GOLD) + 1500)
    call SetPlayerState(Player(top), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(top), PLAYER_STATE_RESOURCE_LUMBER) + 800)
    call Msg("|cffff8000Vault guardians slain!|r " + GetPlayerName(Player(top)) + " dealt the most damage (" + I2S(R2I(best)) + ") and earns |cffffcc001500 gold + 800 lumber|r.")
    // the key goes to a random player among everyone who hurt the guardians
    set r = GetRandomInt(1, n)
    set i = 0
    loop
        exitwhen i > 11
        if vaultDmg[v * 12 + i] > 0.0 then
            set r = r - 1
            if r == 0 then
                if GetPlayerController(Player(i)) == MAP_CONTROL_COMPUTER then
                    call Msg(GetPlayerName(Player(i)) + " wins the |cffffcc00Vault Key|r.")
                    call Vault_Open(v, Player(i), null)
                else
                    set hero = Vault_FindHero(Player(i), vaultX[v], vaultY[v])
                    set it = CreateItem('%s', vaultX[v], vaultY[v])
                    if hero != null then
                        call UnitAddItem(hero, it)
                    endif
                    call Msg(GetPlayerName(Player(i)) + " wins the |cffffcc00Vault Key|r - bring it to an opened vault!")
                    call PingMinimapForPlayer(Player(i), vaultX[v], vaultY[v], 6.0)
                endif
            endif
        endif
        set i = i + 1
    endloop
    set hero = null
    set it = null
endfunction

function Vault_OnHit takes nothing returns nothing
    local unit src = GetEventDamageSource()
    local integer v = GetUnitUserData(GetTriggerUnit()) - 1
    local integer p
    if src != null and v >= 0 then
        set p = GetPlayerId(GetOwningPlayer(src))
        if p < 12 then
            set vaultDmg[v * 12 + p] = vaultDmg[v * 12 + p] + GetEventDamage()
        endif
    endif
    set src = null
endfunction

function Vault_OnDeath takes nothing returns nothing
    local integer v = GetUnitUserData(GetTriggerUnit()) - 1
    if v >= 0 then
        set vaultAlive[v] = vaultAlive[v] - 1
        if vaultAlive[v] == 0 then
            call Vault_Resolve(v)
        endif
    endif
endfunction

function Vault_OnApproach takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer v = 0
    local integer s
    local item it
    loop
        exitwhen v >= vaultCount
        if vaultReady[v] and IsUnitInRange(u, vaultChest[v], 340.0) then
            set s = 0
            loop
                exitwhen s > 5
                set it = UnitItemInSlot(u, s)
                if it != null and GetItemTypeId(it) == '%s' then
                    call RemoveItem(it)
                    call Vault_Open(v, GetOwningPlayer(u), u)
                    set it = null
                    set u = null
                    return
                endif
                set s = s + 1
            endloop
        endif
        set v = v + 1
    endloop
    set it = null
    set u = null
endfunction

function CreateVaults takes nothing returns nothing
    local unit u
    set trgVaultHit = CreateTrigger()
    set trgVaultDie = CreateTrigger()
    set trgVaultOpen = CreateTrigger()
    call TriggerAddAction(trgVaultHit, function Vault_OnHit)
    call TriggerAddAction(trgVaultDie, function Vault_OnDeath)
    call TriggerAddAction(trgVaultOpen, function Vault_OnApproach)
""" % (fx, VAULT_KEY, VAULT_KEY)]
    for v, (x, y) in enumerate(vaults):
        L.append("    set vaultX[%d] = %s\n    set vaultY[%d] = %s\n" % (v, jr(x), v, jr(y)))
        L.append("    set vaultChest[%d] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), '%s', %s, %s, 270.0)\n"
                 "    call SetUnitInvulnerable(vaultChest[%d], true)\n"
                 "    call TriggerRegisterUnitInRange(trgVaultOpen, vaultChest[%d], 300.0, null)\n"
                 "    set vaultAlive[%d] = %d\n" % (v, VAULT_CHEST, jr(x), jr(y), v, v, v, len(VAULT_SQUAD)))
        for k, uid in enumerate(VAULT_SQUAD):
            a = math.radians(45 + 90 * k)
            gx, gy = x + math.cos(a) * 330.0, y + math.sin(a) * 330.0
            L.append("    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '%s', %s, %s, %s)\n"
                     "    call SetUnitUserData(u, %d)\n    call SetUnitAcquireRange(u, 500.0)\n"
                     "    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)\n"
                     "    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)\n"
                     % (uid, jr(gx), jr(gy), jr(math.degrees(a) + 180.0), v + 1))
    L.append("    set vaultCount = %d\n    set u = null\nendfunction\n\n" % len(vaults))
    return ''.join(L)


def build_script(lay):
    cfg = dict(DEFAULT_CFG)
    cfg.update(getattr(lay, 'cfg', {}) or {})
    W, H = lay.t.W, lay.t.H
    TITLE = cfg['title']
    HN = cfg.get('half_names') or ('west', 'east')
    DROP_CODE = _drop_code()
    t = lay.t
    L = []
    A = L.append
    A('''//===========================================================================
//  %s
//  Warcraft III: The Frozen Throne 1.24e  -  6 vs 6, up to 12 players
//  Generated script
//===========================================================================

globals
    trigger gg_trg_Melee_Initialization = null
    string  array tierName
    string  array tierDesc
    real    array tierHP
    real    array tierXP
    real    array tierGold
    integer array tierStartGold
    integer array tierStartLumber
    integer teamTier0 = 3
    integer teamTier1 = 3
    integer array gGathered
    integer array lGathered
    player  hostPlayer = null
    integer hostId = -1
    dialog  dlgA = null
    dialog  dlgB = null
    button  array btnA
    button  array btnB
    trigger trgA = null
    trigger trgB = null
    timer   tmDlg = null
    integer dlgStage = 0
    weathereffect wxRays = null
    real    array spawnX
    real    array spawnY
    real    array siteX
    real    array siteY
    integer siteCount = 0
    integer spawnHalf0 = 0
    weathereffect wxMist = null
    weathereffect array wxMore
    integer wxMoreCount = 0
    boolean cornerMode = false
    boolean spawnAny = false
    real    array cornX
    real    array cornY
    integer array teamCorner
    string  array cornerName
    boolean wxOn = true
    trigger trgDrop = null
    integer vaultCount = 0
    real    array vaultX
    real    array vaultY
    unit    array vaultChest
    integer array vaultAlive
    boolean array vaultReady
    real    array vaultDmg
    trigger trgVaultHit = null
    trigger trgVaultDie = null
    trigger trgVaultOpen = null
    integer array mkPool
    unit    array mkUnit
    integer mkCount = 0
    integer array mkStock
    integer array mkSuper
    integer array mkDivine
    hashtable divHT = null
    trigger trgAvatarDie = null
    unit    array wgU
    real    array wgX
    real    array wgY
endglobals

function InitGlobals takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        set gGathered[i] = 0
        set lGathered[i] = 0
        set i = i + 1
    endloop
''' % TITLE)
    for n, (name, hp, xp, gold, sg, sl, desc) in enumerate(TIERS, 1):
        A('    set tierName[%d] = "%s"\n    set tierDesc[%d] = "%s"\n    set tierHP[%d] = %s\n    set tierXP[%d] = %s\n    set tierGold[%d] = %s\n    set tierStartGold[%d] = %d\n    set tierStartLumber[%d] = %d\n'
          % (n, name, n, desc, n, jr(hp).replace('.0', '.00') if False else '%.2f' % hp, n, '%.2f' % xp, n, '%.2f' % gold, n, sg, n, sl))
    if cfg.get('corners'):
        A('    set cornerMode = true\n')
        for c_, (cname_, lst_) in enumerate(cfg['corners']):
            A('    set cornerName[%d] = "%s"\n' % (c_, cname_))
            for k_, (sx_, sy_) in enumerate(lst_):
                A('    set cornX[%d] = %s\n    set cornY[%d] = %s\n' % (c_ * 3 + k_, jr(sx_), c_ * 3 + k_, jr(sy_)))
    if cfg['sites']:
        n_ = 0
        for half in cfg['sites']:
            for (sx_, sy_) in half:
                A('    set siteX[%d] = %s\n    set siteY[%d] = %s\n' % (n_, jr(sx_), n_, jr(sy_)))
                n_ += 1
        A('    set siteCount = %d\n' % len(cfg['sites'][0]))
        if cfg.get('spawn_any'):
            A('    set spawnAny = true\n')
    for sl_, pool_ in enumerate(SUPER_POOL):
        for k_, iid_ in enumerate(pool_):
            A("    set mkSuper[%d] = '%s'\n" % (sl_ * SUPER_PER + k_, iid_))
    for sl_, pool_ in enumerate(MARKET_POOL):
        for k_, iid_ in enumerate(pool_):
            A("    set mkPool[%d] = '%s'\n" % (sl_ * 10 + k_, iid_))
    for k_, iid_ in enumerate(DIVINE_IDS):
        A("    set mkDivine[%d] = '%s'\n" % (k_, iid_))
    A('endfunction\n')

    A('''
//---------------------------------------------------------------------------
//  helpers
//---------------------------------------------------------------------------
function TeamOf takes integer id returns integer
    if id < 6 then
        return 0
    endif
    return 1
endfunction

function IsAIPlayer takes integer id returns boolean
    return GetPlayerSlotState(Player(id)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(id)) == MAP_CONTROL_COMPUTER
endfunction

function IsHumanPlayer takes integer id returns boolean
    return GetPlayerSlotState(Player(id)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(id)) == MAP_CONTROL_USER
endfunction

function TierOfTeam takes integer team returns integer
    if team == 0 then
        return teamTier0
    endif
    return teamTier1
endfunction

function Msg takes string s returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call DisplayTimedTextToPlayer(Player(i), 0.0, 0.0, 22.0, s)
        endif
        set i = i + 1
    endloop
endfunction

function MsgTo takes player p, string s returns nothing
    call DisplayTimedTextToPlayer(p, 0.0, 0.0, 15.0, s)
endfunction

function ApplyAllTiers takes nothing returns nothing
    local integer i = 0
    local integer t
    loop
        exitwhen i > 11
        if IsAIPlayer(i) then
            set t = TierOfTeam(TeamOf(i))
            call SetPlayerHandicap(Player(i), tierHP[t])
            call SetPlayerHandicapXP(Player(i), tierXP[t])
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  AI income bonus / tax: every few seconds compare "gathered" counters
//---------------------------------------------------------------------------
function EconomyTick takes nothing returns nothing
    local integer i = 0
    local integer t
    local integer g
    local integer l
    local integer bonus
    local integer cur
    loop
        exitwhen i > 11
        if IsAIPlayer(i) then
            set t = TierOfTeam(TeamOf(i))
            set g = GetPlayerState(Player(i), PLAYER_STATE_GOLD_GATHERED)
            set l = GetPlayerState(Player(i), PLAYER_STATE_LUMBER_GATHERED)
            if tierGold[t] != 0.0 then
                set bonus = R2I(I2R(g - gGathered[i]) * tierGold[t])
                set cur = GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + bonus
                if cur < 0 then
                    set cur = 0
                endif
                call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, cur)
                set bonus = R2I(I2R(l - lGathered[i]) * tierGold[t])
                set cur = GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER) + bonus
                if cur < 0 then
                    set cur = 0
                endif
                call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER, cur)
            endif
            set gGathered[i] = g
            set lGathered[i] = l
        endif
        set i = i + 1
    endloop
endfunction

function GiveTierStartBonus takes nothing returns nothing
    local integer i = 0
    local integer t
    loop
        exitwhen i > 11
        if IsAIPlayer(i) then
            set t = TierOfTeam(TeamOf(i))
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + tierStartGold[t])
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER) + tierStartLumber[t])
        endif
        set i = i + 1
    endloop
endfunction

function FinishDifficulty takes nothing returns nothing
    call ApplyAllTiers()
    call GiveTierStartBonus()
    call Msg("|cffffcc00AI difficulty set:|r enemy team = |cffff8040" + tierName[TierOfTeam(1 - TeamOf(hostId))] + "|r, your team's AI = |cff80ff80" + tierName[TierOfTeam(TeamOf(hostId))] + "|r.  Change later with |cff00ccff-ai 1-8|r (enemy) and |cff00ccff-ally 1-8|r (allies).")
endfunction

function SetEnemyTier takes integer v returns nothing
    if v < 1 then
        set v = 1
    endif
    if v > 8 then
        set v = 8
    endif
    if TeamOf(hostId) == 0 then
        set teamTier1 = v
    else
        set teamTier0 = v
    endif
endfunction

function SetAllyTier takes integer v returns nothing
    if v < 1 then
        set v = 1
    endif
    if v > 8 then
        set v = 8
    endif
    if TeamOf(hostId) == 0 then
        set teamTier0 = v
    else
        set teamTier1 = v
    endif
endfunction

//---------------------------------------------------------------------------
//  difficulty dialogs (host only)
//---------------------------------------------------------------------------
function OnDialogB takes nothing returns nothing
    local button b = GetClickedButton()
    local integer i = 1
    loop
        exitwhen i > 8
        if b == btnB[i] then
            call SetAllyTier(i)
        endif
        set i = i + 1
    endloop
    set dlgStage = 3
    call PauseTimer(tmDlg)
    call FinishDifficulty()
endfunction

function ShowAllyDialog takes nothing returns nothing
    set dlgStage = 2
    set dlgB = DialogCreate()
    call DialogSetMessage(dlgB, "AI difficulty  -  choose the level of the AI ALLIES on YOUR team (step 2 of 2)")
''')
    for n, (name, hp, xp, gold, sg, sl, desc) in enumerate(TIERS, 1):
        A('    set btnB[%d] = DialogAddButton(dlgB, "%d  -  %s   (%s)", %d)\n' % (n, n, name, desc, 48 + n))
    A('''    set trgB = CreateTrigger()
    call TriggerRegisterDialogEvent(trgB, dlgB)
    call TriggerAddAction(trgB, function OnDialogB)
    call DialogDisplay(hostPlayer, dlgB, true)
endfunction

function OnDialogA takes nothing returns nothing
    local button b = GetClickedButton()
    local integer i = 1
    loop
        exitwhen i > 8
        if b == btnA[i] then
            call SetEnemyTier(i)
        endif
        set i = i + 1
    endloop
    call ShowAllyDialog()
endfunction

function DlgTimeout takes nothing returns nothing
    if dlgStage == 1 then
        call DialogDisplay(hostPlayer, dlgA, false)
    endif
    if dlgStage == 2 then
        call DialogDisplay(hostPlayer, dlgB, false)
    endif
    if dlgStage < 3 then
        set dlgStage = 3
        call FinishDifficulty()
    endif
endfunction

function ShowEnemyDialog takes nothing returns nothing
    set dlgStage = 1
    set dlgA = DialogCreate()
    call DialogSetMessage(dlgA, "AI difficulty  -  choose the level of the ENEMY AI (step 1 of 2).  Combine with the lobby setting Easy / Normal / Insane.")
''')
    for n, (name, hp, xp, gold, sg, sl, desc) in enumerate(TIERS, 1):
        A('    set btnA[%d] = DialogAddButton(dlgA, "%d  -  %s   (%s)", %d)\n' % (n, n, name, desc, 48 + n))
    A('''    set trgA = CreateTrigger()
    call TriggerRegisterDialogEvent(trgA, dlgA)
    call TriggerAddAction(trgA, function OnDialogA)
    call DialogDisplay(hostPlayer, dlgA, true)
    set tmDlg = CreateTimer()
    call TimerStart(tmDlg, 40.0, false, function DlgTimeout)
endfunction

function FindHost takes nothing returns nothing
    local integer i = 0
    set hostId = -1
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            set hostId = i
            set hostPlayer = Player(i)
            return
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  chat commands
//---------------------------------------------------------------------------
function SetZoomFor takes player p, real d returns nothing
    if d < 800.0 then
        set d = 800.0
    endif
    if d > 3600.0 then
        set d = 3600.0
    endif
    if GetLocalPlayer() == p then
        call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, d, 0.0)
        call SetCameraField(CAMERA_FIELD_FARZ, 7000.0, 0.0)
    endif
endfunction

function Cmd_Zoom takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer v = S2I(SubString(s, 6, StringLength(s)))
    if v > 0 then
        call SetZoomFor(GetTriggerPlayer(), I2R(v))
    endif
endfunction

function Cmd_Ai takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer v = S2I(SubString(s, 4, StringLength(s)))
    if GetPlayerId(GetTriggerPlayer()) != hostId then
        call MsgTo(GetTriggerPlayer(), "|cffff4040Only the host can change the AI difficulty.|r")
        return
    endif
    if v >= 1 and v <= 8 then
        call SetEnemyTier(v)
        call ApplyAllTiers()
        call Msg("|cffffcc00Enemy AI difficulty is now|r |cffff8040" + tierName[v] + "|r  -  " + tierDesc[v])
    endif
endfunction

function Cmd_Ally takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer v = S2I(SubString(s, 6, StringLength(s)))
    if GetPlayerId(GetTriggerPlayer()) != hostId then
        call MsgTo(GetTriggerPlayer(), "|cffff4040Only the host can change the AI difficulty.|r")
        return
    endif
    if v >= 1 and v <= 8 then
        call SetAllyTier(v)
        call ApplyAllTiers()
        call Msg("|cffffcc00Allied AI difficulty is now|r |cff80ff80" + tierName[v] + "|r  -  " + tierDesc[v])
    endif
endfunction

function Cmd_Tiers takes nothing returns nothing
    local integer i = 1
    call MsgTo(GetTriggerPlayer(), "|cffffcc00AI difficulty tiers|r (host: -ai N for enemies, -ally N for allied AI):")
    loop
        exitwhen i > 8
        call MsgTo(GetTriggerPlayer(), "  |cff00ccff" + I2S(i) + "|r  " + tierName[i] + "  -  " + tierDesc[i])
        set i = i + 1
    endloop
endfunction

function Cmd_Weather takes nothing returns nothing
    local integer i
    set wxOn = not wxOn
    call EnableWeatherEffect(wxRays, wxOn)
    call EnableWeatherEffect(wxMist, wxOn)
    set i = 0
    loop
        exitwhen i >= wxMoreCount
        call EnableWeatherEffect(wxMore[i], wxOn)
        set i = i + 1
    endloop
    if wxOn then
        call Msg("Weather effects: |cff80ff80ON|r")
    else
        call Msg("Weather effects: |cffff8040OFF|r")
    endif
endfunction

function Cmd_Help takes nothing returns nothing
    call MsgTo(GetTriggerPlayer(), "|cffffcc00Commands:|r  -zoom N (camera 800-3600)   -ai N / -ally N (host, AI tier 1-8)   -tiers   -weather")
endfunction

function RegisterCommands takes nothing returns nothing
    local trigger tz = CreateTrigger()
    local trigger ta = CreateTrigger()
    local trigger tl = CreateTrigger()
    local trigger tt = CreateTrigger()
    local trigger tw = CreateTrigger()
    local trigger th = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call TriggerRegisterPlayerChatEvent(tz, Player(i), "-zoom ", false)
            call TriggerRegisterPlayerChatEvent(ta, Player(i), "-ai ", false)
            call TriggerRegisterPlayerChatEvent(tl, Player(i), "-ally ", false)
            call TriggerRegisterPlayerChatEvent(tt, Player(i), "-tiers", true)
            call TriggerRegisterPlayerChatEvent(tw, Player(i), "-weather", true)
            call TriggerRegisterPlayerChatEvent(th, Player(i), "-help", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(tz, function Cmd_Zoom)
    call TriggerAddAction(ta, function Cmd_Ai)
    call TriggerAddAction(tl, function Cmd_Ally)
    call TriggerAddAction(tt, function Cmd_Tiers)
    call TriggerAddAction(tw, function Cmd_Weather)
    call TriggerAddAction(th, function Cmd_Help)
endfunction

//---------------------------------------------------------------------------
//  creep item drops
//---------------------------------------------------------------------------
''')
    A(DROP_CODE)
    gates = getattr(lay, 'gates', None) or []
    if gates:
        A('''//---------------------------------------------------------------------------
//  Way Gates, placed like on Blizzard's Icecrown Glacier (Layout.place_gates): north 0, east 1, south 2 and west 3
//  each lead to the opposite gate; the middle gate 4 leads to a random one of the four, picked again every second
//---------------------------------------------------------------------------
function WG_Shuffle takes nothing returns nothing
    local integer r = GetRandomInt(0, 3)
    call WaygateSetDestination(wgU[4], wgX[r], wgY[r])
endfunction

''')
    A('''//---------------------------------------------------------------------------
//  neutral buildings, gold mines and creep camps
//---------------------------------------------------------------------------
function CreateNeutralPassiveBuildings takes nothing returns nothing
    local player p = Player(PLAYER_NEUTRAL_PASSIVE)
    local unit u
''')
    for (px, py, amt, tag) in lay.mines:
        wx, wy = lay.world(px, py)
        A("    set u = CreateUnit(p, 'ngol', %s, %s, 270.0)\n    call SetResourceAmount(u, %d)\n" % (jr(wx), jr(wy), amt))
    for (id_, px, py) in lay.shops:
        wx, wy = lay.world(px, py)
        A("    set u = CreateUnit(p, '%s', %s, %s, 270.0)\n" % (id_, jr(wx), jr(wy)))
    for k, (px, py) in enumerate(gates):
        wx, wy = lay.world(px, py)
        A("    set wgX[%d] = %s\n    set wgY[%d] = %s\n    set wgU[%d] = CreateUnit(p, 'nwgt', wgX[%d], wgY[%d], 270.0)\n"
          % (k, jr(wx), k, jr(wy), k, k, k))
    if gates:
        for a, b in ((0, 2), (2, 0), (1, 3), (3, 1)):         # each outer gate leads to the opposite one
            A('    call WaygateSetDestination(wgU[%d], wgX[%d], wgY[%d])\n' % (a, b, b))
        A('    call WG_Shuffle()\n')
        for k in range(len(gates)):
            A('    call WaygateActivate(wgU[%d], true)\n' % k)
        A('    call TimerStart(CreateTimer(), 1.0, true, function WG_Shuffle)\n')
    A('endfunction\n\nfunction CreateNeutralHostile takes nothing returns nothing\n    local player p = Player(PLAYER_NEUTRAL_AGGRESSIVE)\n    local unit u\n')
    rr = random.Random(99)
    for (px, py, lvl, units) in lay.camps:
        wx, wy = lay.world(px, py)
        n = len(units)
        a0 = rr.uniform(0, 6.28)
        for k, uid in enumerate(units):
            if n == 1:
                dx = dy = 0.0
            else:
                a = a0 + k * 6.2832 / n
                dx, dy = math.cos(a) * 150.0, math.sin(a) * 150.0
            A("    set u = CreateUnit(p, '%s', %s, %s, %s)\n    call SetUnitAcquireRange(u, 200.0)\n" % (uid, jr(wx + dx), jr(wy + dy), jr(rr.uniform(0, 359))))
    A('endfunction\n')

    # weather
    wx_ = cfg['weather'] or [('LRaa', (-W * 64.0 + 700, -H * 64.0 + 700, W * 64.0 - 700, H * 64.0 - 700)),
                             ('FDwl', (-1700.0, -H * 64.0 + 700, 1700.0, H * 64.0 - 700))]
    A('\nfunction CreateWeather takes nothing returns nothing\n')
    for k_, (wid_, (x0_, y0_, x1_, y1_)) in enumerate(wx_):
        var_ = ('wxRays', 'wxMist')[k_] if k_ < 2 else 'wxMore[%d]' % (k_ - 2)
        A("    set %s = AddWeatherEffect(Rect(%s, %s, %s, %s), '%s')\n    call EnableWeatherEffect(%s, true)\n" % (var_, jr(x0_), jr(y0_), jr(x1_), jr(y1_), wid_, var_))
    A('    set wxMoreCount = %d\n' % max(0, len(wx_) - 2))
    A('endfunction\n')

    A('''
//---------------------------------------------------------------------------
//  game start
//---------------------------------------------------------------------------
function SetupTeams takes nothing returns nothing
    local integer a = 0
    local integer b
    loop
        exitwhen a > 11
        call SetPlayerState(Player(a), PLAYER_STATE_ALLIED_VICTORY, 1)
        set b = 0
        loop
            exitwhen b > 11
            if a != b and TeamOf(a) == TeamOf(b) then
                call SetPlayerAllianceStateAllyBJ(Player(a), Player(b), true)
                call SetPlayerAllianceStateVisionBJ(Player(a), Player(b), true)
            endif
            set b = b + 1
        endloop
        set a = a + 1
    endloop
endfunction

// spawn points = the start locations chosen in config() (see RandomizeStarts). They are only read back here, so the
// engine and the melee AI agree on where every base is. The rest only works out which half / corners a team got.
function InitSpawns takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer c
    local boolean array seen
    loop
        exitwhen i > 11
        set spawnX[i] = GetStartLocationX(GetPlayerStartLocation(Player(i)))
        set spawnY[i] = GetStartLocationY(GetPlayerStartLocation(Player(i)))
        set i = i + 1
    endloop
    if cornerMode then
        // corners held by team 0 (slots 0-5 always cover exactly two corners)
        set i = 0
        loop
            exitwhen i > 5
            set k = 0
            loop
                exitwhen k > 11
                if RAbsBJ(cornX[k] - spawnX[i]) < 1.0 and RAbsBJ(cornY[k] - spawnY[i]) < 1.0 then
                    set seen[k / 3] = true
                endif
                set k = k + 1
            endloop
            set i = i + 1
        endloop
        set k = 0
        set i = 2
        set c = 0
        loop
            exitwhen c > 3
            if seen[c] and k < 2 then
                set teamCorner[k] = c
                set k = k + 1
            elseif not seen[c] and i < 4 then
                set teamCorner[i] = c
                set i = i + 1
            endif
            set c = c + 1
        endloop
        return
    endif
    if siteCount == 0 or spawnAny then
        return
    endif
    set spawnHalf0 = 1
    set k = 0
    loop
        exitwhen k >= siteCount
        if RAbsBJ(siteX[k] - spawnX[0]) < 1.0 and RAbsBJ(siteY[k] - spawnY[0]) < 1.0 then
            set spawnHalf0 = 0
        endif
        set k = k + 1
    endloop
endfunction

// remove the creeps that guard an empty base site when a player spawns there
function ClearSpawnAreas takes nothing returns nothing
    local integer i = 0
    local group g = CreateGroup()
    local unit u
    loop
        exitwhen i > 11
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call GroupEnumUnitsInRange(g, spawnX[i], spawnY[i], 1250.0, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_AGGRESSIVE) then
                    call RemoveUnit(u)
                endif
            endloop
        endif
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function GiveStartResources takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + 500)
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER) + 300)
        endif
        set i = i + 1
    endloop
endfunction

function Begin takes nothing returns nothing
    local integer i = 0
    local timer eco = CreateTimer()
    call FindHost()
    call SetupShops()
    call TimerStart(eco, 3.0, true, function EconomyTick)
    call RegisterCommands()
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call SetZoomFor(Player(i), 2000.0)
        endif
        set i = i + 1
    endloop
    call Msg("|cffffcc00" + "''' + TITLE + '''" + "|r   -   6 vs 6, up to 12 players.  Type |cff00ccff-help|r for commands.")
    if vaultCount > 0 then
        call Msg("|cffff8000Ancient Vaults:|r " + I2S(vaultCount) + " treasure vaults hide in remote corners. Their guardians are deadly - fight them together. The top damage dealer earns gold and lumber, the Vault Key goes to a random contributor.")
    endif
''' + ''.join('    call Msg("%s")' % line + chr(10) for line in cfg.get('intro', [])) + '''    if cornerMode then
        call Msg("|cff99ccffRandom corners:|r " + "''' + cfg['forces'][0] + '''" + " holds " + cornerName[teamCorner[0]] + " + " + cornerName[teamCorner[1]] + ",  " + "''' + cfg['forces'][1] + '''" + " holds " + cornerName[teamCorner[2]] + " + " + cornerName[teamCorner[3]] + ".")
    endif
    if spawnAny then
        call Msg("|cff99ccffSpawns are completely random:|r allies and enemies can be anywhere. Scout the woods!")
    elseif siteCount > 0 then
        if spawnHalf0 == 0 then
            call Msg("|cff99ccffRandom spawns:|r " + "''' + cfg['forces'][0] + '''" + " starts in the ''' + HN[0] + ''', " + "''' + cfg['forces'][1] + '''" + " in the ''' + HN[1] + '''.")
        else
            call Msg("|cff99ccffRandom spawns:|r " + "''' + cfg['forces'][0] + '''" + " starts in the ''' + HN[1] + ''', " + "''' + cfg['forces'][1] + '''" + " in the ''' + HN[0] + '''.")
        endif
    endif
    if hostId >= 0 then
        call ShowEnemyDialog()
    else
        call FinishDifficulty()
    endif
    set eco = null
endfunction

function Trig_Melee_Initialization_Actions takes nothing returns nothing
    call MeleeStartingVisibility()
    call MeleeStartingHeroLimit()
    call MeleeGrantHeroItems()
    call MeleeStartingResources()
    call InitSpawns()
    call MeleeClearExcessUnits()
    call ClearSpawnAreas()
    call StartingUnitsNoHero()
    call MeleeStartingAI()
    call MeleeInitVictoryDefeat()
endfunction

function InitTrig_Melee_Initialization takes nothing returns nothing
    set gg_trg_Melee_Initialization = CreateTrigger()
    call TriggerAddAction(gg_trg_Melee_Initialization, function Trig_Melee_Initialization_Actions)
endfunction

function InitCustomTriggers takes nothing returns nothing
    call InitTrig_Melee_Initialization()
endfunction

function RunInitializationTriggers takes nothing returns nothing
    call ConditionalTriggerExecute(gg_trg_Melee_Initialization)
endfunction

//---------------------------------------------------------------------------
//  players / teams / map configuration
//---------------------------------------------------------------------------
function InitCustomPlayerSlots takes nothing returns nothing
''')
    for i in range(12):
        A('    call SetPlayerStartLocation(Player(%d), %d)\n    call ForcePlayerStartLocation(Player(%d), %d)\n    call SetPlayerColor(Player(%d), ConvertPlayerColor(%d))\n'
          '    call SetPlayerRacePreference(Player(%d), RACE_PREF_RANDOM)\n    call SetPlayerRaceSelectable(Player(%d), true)\n    call SetPlayerController(Player(%d), MAP_CONTROL_USER)\n'
          % (i, i, i, i, i, i, i, i, i))
    A('endfunction\n\nfunction InitCustomTeams takes nothing returns nothing\n')
    for team in (0, 1):
        A('    // Force: %s\n' % cfg['forces'][team])
        ids = range(0, 6) if team == 0 else range(6, 12)
        for i in ids:
            A('    call SetPlayerTeam(Player(%d), %d)\n    call SetPlayerState(Player(%d), PLAYER_STATE_ALLIED_VICTORY, 1)\n' % (i, team, i))
        for i in ids:
            for j in ids:
                if i != j:
                    A('    call SetPlayerAllianceStateAllyBJ(Player(%d), Player(%d), true)\n    call SetPlayerAllianceStateVisionBJ(Player(%d), Player(%d), true)\n' % (i, j, i, j))
    A('endfunction\n')

    cx = lambda v: v
    xmin, xmax = -W * 64.0, W * 64.0
    ymin, ymax = -H * 64.0, H * 64.0
    ml = 6 + 4
    A(randomize_starts_code(cfg))
    A(vault_code(lay))
    A(divine.divine_code())
    A('''
function main takes nothing returns nothing
    local timer tb = CreateTimer()
    call SetCameraBounds(%s + GetCameraMargin(CAMERA_MARGIN_LEFT), %s + GetCameraMargin(CAMERA_MARGIN_BOTTOM), %s - GetCameraMargin(CAMERA_MARGIN_RIGHT), %s - GetCameraMargin(CAMERA_MARGIN_TOP), %s + GetCameraMargin(CAMERA_MARGIN_LEFT), %s - GetCameraMargin(CAMERA_MARGIN_TOP), %s - GetCameraMargin(CAMERA_MARGIN_RIGHT), %s + GetCameraMargin(CAMERA_MARGIN_BOTTOM))
    call SetDayNightModels("Environment%sDNC%sDNCLordaeron%sDNCLordaeronTerrain%sDNCLordaeronTerrain.mdl", "Environment%sDNC%sDNCLordaeron%sDNCLordaeronUnit%sDNCLordaeronUnit.mdl")
    call NewSoundEnvironment("Default")
    call SetAmbientDaySound("%s")
    call SetAmbientNightSound("%s")
    call SetMapMusic("Music", true, 0)
    call SetTerrainFogEx(0, %s, %s, 0.0, %s, %s, %s)
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 9.0)
    call CreateNeutralPassiveBuildings()
    call CreateNeutralHostile()
    call CreateVaults()
    call SetupDivine()
    call InitBlizzard()
    call InitGlobals()
    call InitCustomTriggers()
    call RunInitializationTriggers()
    call SetupTeams()
    call GiveStartResources()
    call CreateWeather()
    set trgDrop = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(trgDrop, Player(PLAYER_NEUTRAL_AGGRESSIVE), EVENT_PLAYER_UNIT_DEATH, null)
    call TriggerAddAction(trgDrop, function Creep_DropItem)
    call TimerStart(tb, 1.5, false, function Begin)
    set tb = null
endfunction

function config takes nothing returns nothing
    call SetMapName("%s")
    call SetMapDescription("%s")
    call SetPlayers(12)
    call SetTeams(12)
    call SetGamePlacement(MAP_PLACEMENT_TEAMS_TOGETHER)
''' % ((jr(xmin + ml * 128.0), jr(ymin + (6 + 2) * 128.0), jr(xmax - ml * 128.0), jr(ymax - (6 + 2) * 128.0),
       jr(xmin + ml * 128.0), jr(ymax - (6 + 2) * 128.0), jr(xmax - ml * 128.0), jr(ymin + (6 + 2) * 128.0),
       BS, BS, BS, BS, BS, BS, BS, BS, cfg['amb_day'], cfg['amb_night']) + tuple(jr(v) if i_ < 2 else '%.2f' % v for i_, v in enumerate(cfg['fog'])) + (TITLE, cfg['desc_script'])))
    for i in range(12):
        wx, wy = lay.starts[i]
        A('    call DefineStartLocation(%d, %s, %s)\n' % (i, jr(wx), jr(wy)))
    if cfg.get('corners') or cfg['sites']:
        A('    call RandomizeStarts()\n')
    A('    call InitCustomPlayerSlots()\n    call InitCustomTeams()\nendfunction\n')
    return ''.join(L)
