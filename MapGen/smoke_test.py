"""Smoke test: tiny 96x96 map to check that the game loads our files and how pathing behaves."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq import write_w3x
from wc3map import Terrain, Doodads, w3i_bytes

OUT = sys.argv[1] if len(sys.argv) > 1 else r'C:\temp\smoke.w3x'
USE_WPM = len(sys.argv) > 2 and sys.argv[2] == 'wpm'
random.seed(7)
W = H = 96
GROUND = ['Lgrs', 'Lgrd', 'Ldrt', 'Ldro', 'Ldrg', 'Lrok', 'Zsan', 'Vcbp', 'Vstp']
t = Terrain(W, H, 'L', GROUND, ['CLdi', 'CLgr'], (6, 6, 6, 6))
for k in range(len(t.tex)):
    t.tex[k] = 0
    t.det[k] = random.choice([0, 4, 8, 12])

# plateau (layer 3): points x in [34,58], y in [34,58]
for y in range(34, 59):
    for x in range(34, 59):
        t.layer[t.i(x, y)] = 3
# ramp on the south side of the plateau, strip x = 44..50 (7 points), high row y=34, low rows 33,32
for x in range(44, 51):
    t.ramp[t.i(x, 34)] = True
    t.ramp[t.i(x, 33)] = True
    t.ramp[t.i(x, 32)] = True
# pond around (72, 60)
for y in range(40, 80):
    for x in range(52, 92):
        d = math.hypot(x - 72, y - 62)
        if d < 9:
            s = 1 - d / 9.0
            s = s * s * (3 - 2 * s)
            k = t.i(x, y)
            t.off[k] = -230.0 * s
            t.tex[k] = 6 if s < 0.5 else 1
for k in range(len(t.water)):
    t.water[k] = -89.6 if t.off[k] < -40 else None


def zbil(wx, wy):
    px = wx / 128.0 + W / 2.0
    py = wy / 128.0 + H / 2.0
    x0, y0 = int(math.floor(px)), int(math.floor(py))
    fx, fy = px - x0, py - y0
    h = lambda a, b: t.height(min(max(a, 0), W), min(max(b, 0), H))
    return (h(x0, y0) * (1 - fx) * (1 - fy) + h(x0 + 1, y0) * fx * (1 - fy) +
            h(x0, y0 + 1) * (1 - fx) * fy + h(x0 + 1, y0 + 1) * fx * fy)


doo = Doodads()
for _ in range(220):
    px = random.uniform(8, W - 8)
    py = random.uniform(8, H - 8)
    wx, wy = t.world(px, py)
    # keep away from the plateau centre, ramp and pond
    if 30 < px < 62 and 28 < py < 62:
        continue
    if math.hypot(px - 72, py - 62) < 11:
        continue
    doo.add('LTlt', wx, wy, zbil(wx, wy), 4.71239, random.uniform(0.85, 1.2), random.randint(0, 9))

# world coordinates of the test points
def P(px, py):
    return t.world(px, py)

start0 = P(46, 46)
mine0 = (start0[0], start0[1] + 704)
tests = [
    ('plateau-open', P(46.5, 40.5)),
    ('ground-open', P(20.5, 20.5)),
    ('cliff-west-edge-cell', P(33.5, 46.5)),
    ('cliff-east-edge-cell', P(58.5, 46.5)),
    ('ramp-middle', P(47.5, 33.5)),
    ('ramp-high-end', P(47.5, 34.5)),
    ('ramp-low-end', P(47.5, 32.5)),
    ('pond-shallow', P(72 + 6.0, 62.0)),
    ('pond-deep', P(72.0, 62.0)),
    ('border-cell', P(3.5, 40.5)),
    ('outside-playable-edge', P(6.5, 40.5)),
    ('tree-near', None),
]
tests = [x for x in tests if x[1] is not None]
tour = [('plateau', P(46, 46)), ('ramp', P(47, 34)), ('west cliff', P(34, 46)), ('pond', P(72, 62)), ('forest', P(20, 20)), ('corner', P(10, 10))]

starts = []
for i in range(12):
    ang = i * math.pi / 6.0
    starts.append((math.cos(ang) * 1800 + 0, math.sin(ang) * 1800 + 0))
starts[0] = start0

j = []
j.append('''globals
    trigger gg_trg_Melee_Initialization = null
    timer tmTest = null
    timer tmTour = null
    integer tourIdx = 0
    location tmpLoc = null
    real array tourX
    real array tourY
endglobals

function InitGlobals takes nothing returns nothing
endfunction

function LogLine takes string s returns nothing
    call DisplayTimedTextToPlayer(Player(0), 0.0, 0.0, 600.0, s)
    call Preload(s)
endfunction

function ZAt takes real x, real y returns real
    call MoveLocation(tmpLoc, x, y)
    return GetLocationZ(tmpLoc)
endfunction

function B2S takes boolean b returns string
    if b then
        return "T"
    endif
    return "F"
endfunction

function TestPoint takes string label, real x, real y returns nothing
    call LogLine(label + " z=" + R2S(ZAt(x, y)) + " walkBlocked=" + B2S(IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY)) + " buildBlocked=" + B2S(IsTerrainPathable(x, y, PATHING_TYPE_BUILDABILITY)) + " flyBlocked=" + B2S(IsTerrainPathable(x, y, PATHING_TYPE_FLYABILITY)) + " floatBlocked=" + B2S(IsTerrainPathable(x, y, PATHING_TYPE_FLOATABILITY)))
endfunction

function RunTests takes nothing returns nothing
    call PreloadGenClear()
    call PreloadGenStart()
''')
for label, (x, y) in tests:
    j.append('    call TestPoint("%s", %.1f, %.1f)\n' % (label, x, y))
j.append('''    call PreloadGenEnd("MapGen\\\\smoke_log.txt")
endfunction

function TourStep takes nothing returns nothing
    call PanCameraToTimed(tourX[tourIdx], tourY[tourIdx], 0.0)
    set tourIdx = tourIdx + 1
    if tourIdx > %d then
        set tourIdx = 0
    endif
endfunction

function CreateMines takes nothing returns nothing
    local unit u = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'ngol', %.1f, %.1f, 270.0)
    call SetResourceAmount(u, 20000)
endfunction

function Trig_Melee_Initialization_Actions takes nothing returns nothing
    call MeleeStartingVisibility()
    call MeleeStartingHeroLimit()
    call MeleeGrantHeroItems()
    call MeleeStartingResources()
    call MeleeClearExcessUnits()
    call MeleeStartingUnits()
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

function main takes nothing returns nothing
    call SetCameraBounds(%.1f + GetCameraMargin(CAMERA_MARGIN_LEFT), %.1f + GetCameraMargin(CAMERA_MARGIN_BOTTOM), %.1f - GetCameraMargin(CAMERA_MARGIN_RIGHT), %.1f - GetCameraMargin(CAMERA_MARGIN_TOP), %.1f + GetCameraMargin(CAMERA_MARGIN_LEFT), %.1f - GetCameraMargin(CAMERA_MARGIN_TOP), %.1f - GetCameraMargin(CAMERA_MARGIN_RIGHT), %.1f + GetCameraMargin(CAMERA_MARGIN_BOTTOM))
    call SetDayNightModels("Environment\\\\DNC\\\\DNCLordaeron\\\\DNCLordaeronTerrain\\\\DNCLordaeronTerrain.mdl", "Environment\\\\DNC\\\\DNCLordaeron\\\\DNCLordaeronUnit\\\\DNCLordaeronUnit.mdl")
    call NewSoundEnvironment("Default")
    call SetAmbientDaySound("LordaeronSummerDay")
    call SetAmbientNightSound("LordaeronSummerNight")
    call SetMapMusic("Music", true, 0)
    set tmpLoc = Location(0.0, 0.0)
    call CreateMines()
    call InitBlizzard()
    call InitGlobals()
    call InitCustomTriggers()
    call RunInitializationTriggers()
    set tmTest = CreateTimer()
    call TimerStart(tmTest, 3.0, false, function RunTests)
    set tmTour = CreateTimer()
    call TimerStart(tmTour, 5.0, true, function TourStep)
''' % ((len(tour) - 1, mine0[0], mine0[1]) + (-W * 64 + 10 * 128, -H * 64 + 8 * 128, W * 64 - 10 * 128, H * 64 - 8 * 128) * 2))
for i, (label, (x, y)) in enumerate(tour):
    j.append('    set tourX[%d] = %.1f\n    set tourY[%d] = %.1f\n' % (i, x, i, y))
j.append('''endfunction

function config takes nothing returns nothing
    call SetMapName("Smoke Test")
    call SetMapDescription("test")
    call SetPlayers(12)
    call SetTeams(2)
    call SetGamePlacement(MAP_PLACEMENT_USE_MAP_SETTINGS)
''')
for i, (x, y) in enumerate(starts):
    j.append('    call DefineStartLocation(%d, %.1f, %.1f)\n' % (i, x, y))
j.append('    call InitCustomPlayerSlots()\n    call InitCustomTeams()\n')
for i in range(12):
    j.append('    call SetPlayerSlotAvailable(Player(%d), MAP_CONTROL_USER)\n' % i)
j.append('    call InitGenericPlayerSlots()\nendfunction\n')
# player slot / team functions must be defined BEFORE config -> insert before 'function config'
body = ''.join(j)
slots = ['function InitCustomPlayerSlots takes nothing returns nothing\n']
for i in range(12):
    slots.append('    call SetPlayerStartLocation(Player(%d), %d)\n    call SetPlayerColor(Player(%d), ConvertPlayerColor(%d))\n'
                 '    call SetPlayerRacePreference(Player(%d), RACE_PREF_HUMAN)\n    call SetPlayerRaceSelectable(Player(%d), true)\n'
                 '    call SetPlayerController(Player(%d), MAP_CONTROL_USER)\n' % (i, i, i, i, i, i, i))
slots.append('endfunction\n\nfunction InitCustomTeams takes nothing returns nothing\n')
for i in range(12):
    slots.append('    call SetPlayerTeam(Player(%d), %d)\n' % (i, 0 if i < 6 else 1))
slots.append('endfunction\n\n')
body = body.replace('function config takes', ''.join(slots) + 'function config takes')
script = body

players = [dict(id=i, type=1, race=1, fixed=0, name='Player %d' % (i + 1), x=starts[i][0], y=starts[i][1]) for i in range(12)]
forces = [(0x0E, sum(1 << i for i in range(6)), 'Team 1'), (0x0E, sum(1 << i for i in range(6, 12)), 'Team 2')]
w3i = w3i_bytes('Smoke Test', 'test', 'test', '12', t, None, (6, 6, 6, 6), forces, players, 'L', 0x0004 | 0x0010 | 0x0020 | 0x0040 | 0x0400 | 0x0800 | 0x1000)

files = {
    'war3map.w3e': t.to_w3e(),
    'war3map.w3i': w3i,
    'war3map.doo': doo.to_bytes(),
    'war3map.j': script.encode('latin1'),
}
if USE_WPM:
    pass
os.makedirs(os.path.dirname(OUT), exist_ok=True)
n = write_w3x(OUT, files, 'Smoke Test', 12, 0x0004)
print('wrote', OUT, n, 'bytes')
print('tests:', [(l, round(x), round(y)) for l, (x, y) in tests])
