"""The Highborne: a sixth race, picked in the lobby with Handicap 80% (object data; the script is hb_code.j).

apply(w3a, w3u, w3q, w3h) -> (w3a, w3u, w3q, w3h)     files() -> the imports (hb_assets.py)

Plan approved 2026-12-21 (memory project-highborne-race): the buildings of the Nightborne map, the units and heroes of
the user's Highborne folder. The Highborne play like the Human race they mirror - Servants harvest and build like
peasants, the buildings take the places of the Human ones they are made from (the Arcane Forge is the Lumber Mill
and the Blacksmith in one, the Font of Eternity is a farm with a mana pool) - and the numbers follow the Human units.

Lore: Queen Azshara's court before the Sundering. The Palace Guard and the Queen's Champion keep Zin-Azshari; the
Arcanists and Sorceresses draw on the Well of Eternity; the heroes are Jarod Shadowsong (captain of the guard), Lady
Vashj (the queen's handmaiden), Dath'Remar Sunstrider (the magister who would found Quel'Thalas) and the young
Illidan Stormrage.

ids: units hB01..hB17, buildings hB20..hB34, heroes HH01..HH04, abilities AB**, upgrades RB01..RB13, buffs BHB*.

Jarod and Illidan were made anew 2026-12-29 (the user: the young Illidan is a fighter, with magic fists; Jarod throws his glaive from afar):
Illidan is melee now, Jarod ranged. Their models for it: hb_fists.py. What the spells of all four look like (user 2026-12-30: grander, and
buttons like the original game's): hb_lux.py and the modules it names, hb_icons.py.

Test 3 (2026-12-22, the user: an empty place in the build menu wants a lore building; grander, nobler attack and
spell art): the Sanctum of Artifice takes the Blacksmith's place - the sorcerers of Zin-Azshari bind the power of the
Well into stone and crystal there, the Highborne's siege the Human Workshop's (Crystal Bombard for the Mortar Team,
Arcane Construct for the Siege Engine; the units of the Nightborne map); the missiles and spell art come from the
Nightborne map too (hb_assets.MAP_FX).
The game treats ids that differ only in letter case as one object (their names, tips, requirements mix): the
heroes were HB01..HB04 at first and the Servant took Jarod's Free Hero Slot requirement (Highborne test 1).
hb_debug.case_clashes() stops a build with such a pair.
The stock researches Magic Sentry, Backpack, Lumber Harvesting and Masonry are used as they are; their Keep / Castle /
Arcane Vault requirements are met by the Highborne halls and Emporium (udep on hkee, hcas, hvlt).

THE WELL OF ETERNITY (asked 2026-12-27, memory project-void-highborne-redesign: the Highborne must not fight like the Human
race with other names, and they stand at the height of their empire, BEFORE the fall: no Legion, no portal, no withering).
Lore: Zin-Azshari on the shore of the Well, roads that shone under the moon, the Heart of Zin-Azshari that made their magic
stronger, Azshara the Light of Lights whom nobody could look at and still raise a hand, her scepter Sharas'dal that commanded
the waters and what lives in them, the academy of Nar'thalas with its wands and runes, the Queen's Royal Guard = Keepers of
Eternity.
  * one pool of water for the player, shown as the mana of the halls; it grows with the hall and with every Font of Eternity that
    a road of light links to a hall. Friends run faster on the roads; a Font that falls cuts off what lies behind it
  * the fuller the Well, the greater the radiance over all units (ABrd, an aura of the halls over the whole map); the casters
    drink from it, so spells cost the army its radiance
  * three treasures of the halls spend it: the Heart (tier 1), the image of the Queen (2), Sharas'dal (3)
  * the units each have their way with the Well: Keepers, arrows of the Well, Spellbreakers and dispels that fill it, the Dome,
    the runes of the Sorceress, the Champion it protects, the Construct that stands still without it
The script (hb_code.j) gets the numbers from here: code().
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import w3a
import w3o
import vd_data as VD
import hb_assets as HA

Y = VD.Y
BTN = VD.BTN
tips, learn = VD.tips, VD.learn


def _coerce(meta, fields):
    """values as the field types want them (an int field given 5.0 would not pack)"""
    out = {}
    for k, v in fields.items():
        t = VD._type(meta[k]['type']) if k in meta else 3
        conv = int if t == 0 else float if t in (1, 2) else (lambda x: x)
        out[k] = [conv(x) for x in v] if isinstance(v, list) else conv(v)
    return out


def ability(recs, nid, base, fields):
    VD.ability(recs, nid, base, _coerce(VD._meta('AbilityMetaData'), fields))


def upgrade(recs, nid, base, fields):
    VD.upgrade(recs, nid, base, _coerce(VD._meta('UpgradeMetaData'), fields))


M = HA.model_path
I = HA.icon_path
FX = HA.fx_path
CD = Y % 'Cooldown:'

# --------------------------------------------------------------------------- ids
SERVANT, GUARD, ARCHER, BREAKER, ARCANIST, SORC, RIDER, WARDEN, CHAMPION, FAERIE, WYRM, PHOENIX, EGG = (
    'hB01', 'hB02', 'hB03', 'hB04', 'hB05', 'hB06', 'hB07', 'hB08', 'hB09', 'hB10', 'hB11', 'hB12', 'hB13')
CONSTRUCT, BOMBARD, ARTIFICE = 'hB14', 'hB15', 'hB34'
HALL1, HALL2, HALL3, FONT, BARRACKS, FORGE, ALTAR, CONCLAVE, CHAMPIONS, GARDEN, TOWER, SHOP, ATOWER, MTOWER = (
    'hB20', 'hB21', 'hB22', 'hB23', 'hB24', 'hB25', 'hB26', 'hB27', 'hB28', 'hB29', 'hB30', 'hB31', 'hB32',
    'hB33')
JAROD, VASHJ, DATHREMAR, ILLIDAN = 'HH01', 'HH02', 'HH03', 'HH04'
HEROES = [JAROD, VASHJ, DATHREMAR, ILLIDAN]
HALLS = [HALL1, HALL2, HALL3]
MELEE, RANGED, PLATE, SILK, ARC_TRAIN, SORC_TRAIN, BOWS, VIGOR, BREATH, CRYSTALS, EXPULSION, KEEPERS, THIRST = (
    'RB01', 'RB02', 'RB03', 'RB04', 'RB05', 'RB06', 'RB07', 'RB08', 'RB09', 'RB10', 'RB11', 'RB12', 'RB13')
GIANT = 'hB16'                      # the sea giant in the chains of Sharas'dal
# the Arcanist's heal with its own art, the Construct's cleave; the buff that carries the new art
HEAL, CLEAVE = 'ABhe', 'ABce'
SPRING, SPRING_BUFF, SPRING_SHINE = 'hB17', 'BHB9', 10     # Dath'Remar's spring, its aura's buff, percent faster
# the radiance of the Well: a buff for each grade
SHINE_BUFFS = ['BHB4', 'BHB5', 'BHB6', 'BHB7', 'BHB8']
# hidden ability hb_code.j adds: Borrowed Splendour's move speed
GRACE_SPEED = 'ABvm'
# and the speed of Illidan's blows after a spell (Spellfists)
FIST_SPEED = 'ABih'
TIERS = ['', HALL2, HALL3]

# --------------------------------------------------------------------------- the Well of Eternity (code() gives these to hb_code.j)
CAP, FLOW = (300, 600, 1000), (1.0, 1.6, 2.4)       # what it holds and what flows in a second, by the tier of the best hall
CAP_FONT, FLOW_FONT, LINK, ROAD_WIDE, ROAD_SPEED = 25, 0.35, 1200, 170, 70    # each linked Font; reach and width of a road
GRADES = (0, 5, 10, 15, 25)                         # percent faster: low, a third, two thirds, full, while the Heart burns
DRINK, DRINK2 = 2.0, 1.0                            # water a second into the mana of a caster; of a hero, Warden, Faerie Dragon
CONSTRUCT_DRINK = 0.5
HEART_W, HEART_T, HEART_CD, HEART_HIT = 200, 20, 120, 40
QUEEN_W, QUEEN_T, QUEEN_CD, QUEEN_R = 300, 7, 150, 650
GIANT_W, GIANT_F, GIANT_T, GIANT_CD, GIANT_R, GIANT_WILD = 300, 5, 60, 180, 900, 20
DOME_R, DOME_W, DOME_T = 450, 12, 30                # radius, damage one water stops, longest channel
WEIGHT_R, WEIGHT_T, RETURN_T, ECHO_T, ECHO_HIT = 250, 8, 30, 20, 40
ARROW_W, ARROW_HIT, DISPEL_W, STEAL, STEAL2 = 0.3, 20, 12, 20, 35
RUN_DOWN, BURST, BURST_MAX, KEEP_R, CHAMPION_W = 40, 25, 120, 300, 10
# each Channel spell of a unit needs an order of its own (Ncl6); ra_code.j RA_HighMagic gives these orders too
ORDERS = {'ABhz': 'thunderclap', 'ABll': 'blizzard', 'ABsd': 'earthquake', 'ABdm': 'tranquility', 'ABch': 'starfall',
          'ABrw': 'flamestrike', 'ABre': 'innerfire', 'ABrr': 'invisibility',
          'ABj1': 'thunderbolt', 'ABj2': 'shockwave', 'ABj4': 'carrionswarm', 'ABv1': 'shadowstrike', 'ABv2': 'healingward', 'ABv4': 'starfall',
          'ABd1': 'shockwave', 'ABd2': 'healingward', 'ABd4': 'monsoon', 'ABi1': 'shockwave', 'ABi2': 'thunderbolt',
          'ABi4': 'flamestrike'}

# what they fight with: Jarod's glaive flies, Illidan strikes with his fists (his blows meet at 0.35 s: hb_fists.ILLIDAN)
JAROD_ARMS = {'ua1w': 'missile', 'ua1m': FX('MoonGlaive'), 'ua1z': 900, 'ua1r': 600, 'uacq': 600.0, 'ua1c': 2.2, 'ua1d': 2, 'ua1s': 6, 'ua1b': 0, 'udp1': 0.45,
              'ubs1': 0.5, 'ucpt': 0.4, 'ucbs': 0.5, 'ulpx': 0.0, 'ulpy': 30.0, 'ulpz': 66.0, 'umvs': 300}
ILLIDAN_ARMS = {'ua1w': 'normal', 'ua1m': '', 'ua1r': 100, 'ua1c': 1.7, 'ua1d': 2, 'ua1s': 8, 'ua1b': 2, 'udp1': 0.35, 'ubs1': 0.4, 'ucs1': 'WoodMediumBash',
                'ucpt': 0.1, 'ucbs': 0.4, 'umvs': 310}

# --------------------------------------------------------------------------- the heroes (hb_heroes.j gets these too; three numbers: levels 1, 2, 3)
HERO = {
    # Jarod - Under Arrest: damage, seconds, how far the chain reaches, seconds a spell in chains strikes him down; Round of the Watch: damage
    # each way, how far it flies, how wide it cuts; On My Mark: more damage, archers, the damage of each, how near they are; The Night Patrol:
    # damage, seconds in chains (heroes), seconds a spell strikes them down, how far they ride, half the front
    'ARREST': (80, 150, 220), 'ARREST_T': (4, 5, 6), 'LEASH': 200, 'DOWN': (1.0, 1.25, 1.5), 'ARREST_M': 75, 'ROUND': (60, 100, 140),
    'ROUND_L': 800, 'ROUND_R': 125, 'MARK': (12, 20, 28), 'MARK_N': (2, 3, 4), 'MARK_A': (12, 18, 24), 'MARK_R': 700, 'PATROL': 300,
    'PATROL_T': 5, 'PATROL_H': 3, 'PATROL_S': 1.5, 'PATROL_L': 1700, 'PATROL_W': 310,
    # Vashj - Out of Favour: damage, seconds; The Queen's Mirror: share of her damage, seconds; Borrowed Splendour: share of the blows, seconds
    # of awe; Hall of Mirrors: seconds, size of the ring, damage of an arrow, reflections
    'FAVOUR': (100, 190, 280), 'FAVOUR_T': (5, 6, 7), 'FAVOUR_M': 75, 'MIRROR': (0.5, 0.7, 0.9), 'MIRROR_T': (12, 15, 18),
    'SPLENDOUR': (0.14, 0.20, 0.26), 'AWE_T': 1.5, 'HALL_T': 8, 'HALL_R': 375, 'HALL_D': 30, 'HALL_N': 5,
    # Dath'Remar - Wave of the Hand: damage, how far they fly, seconds against a wall; Wellspring: hit points, seconds, mana and water a second,
    # reach; Felo'melorn: damage of a charge, charges; Like the Sun: seconds, reach, damage a second, a flare, flares
    'WAVE': (90, 165, 240), 'WAVE_L': (300, 350, 400), 'WAVE_S': (1.0, 1.25, 1.5), 'SPRING_L': (250, 350, 450), 'SPRING_L1': 250,
    'SPRING_T': (30, 40, 50), 'SPRING_M': (1.5, 2.5, 3.5), 'SPRING_W': (0.6, 1.0, 1.4), 'SPRING_R': 500, 'EMBER': (8, 12, 16), 'EMBER_N': 8,
    'SUN_T': 8, 'SUN_R': 500, 'SUN_D': 50, 'FLARE': 40, 'FLARE_N': 8,
    # Illidan - Ley Rush: damage, reach, seconds the last one is stunned; Hundred Fists: damage in all, reach beside the target, seconds it is
    # stunned; Spellfists: more damage, seconds they wait, percent faster, the shock: damage, reach, seconds it slows; Fist of Eternity: damage, water
    # it takes, damage of one water, reach, seconds stunned (heroes)
    'RUSH': (70, 130, 190), 'RUSH_R': (600, 700, 800), 'RUSH_S': (0.75, 1.0, 1.25), 'FLURRY': (120, 220, 320), 'FLURRY_M': 85, 'FLURRY_R': 150,
    'FLURRY_S': 1.0, 'FIST': (10, 18, 26), 'FIST_T': 8, 'FIST_F': (0.5, 0.7, 0.9), 'SHOCK': (50, 85, 120), 'SHOCK_R': 250, 'SHOCK_T': 3,
    'ETERNITY': 350, 'ETERNITY_W': 300, 'ETERNITY_F': 0.5, 'ETERNITY_R': 400, 'ETERNITY_S': 1.5, 'ETERNITY_H': 1.0}


def code(j):
    """hb_code.j, with hb_heroes.j in its place and the numbers of this file"""
    heroes = open(os.path.join(HERE, 'hb_heroes.j'), encoding='utf-8').read().replace('\r\n', '\n')
    assert j.count('//@@HB_HEROES@@') == 1
    j = j.replace('//@@HB_HEROES@@', heroes.rstrip('\n'))
    real = lambda v: '%.3f' % v
    marks = {'CAP1': CAP[0], 'CAP2': CAP[1], 'CAP3': CAP[2], 'CAPF': CAP_FONT, 'FLOW1': FLOW[0], 'FLOW2': FLOW[1], 'FLOW3': FLOW[2],
             'FLOWF': FLOW_FONT, 'LINK': LINK, 'ROADWIDE': ROAD_WIDE, 'DRINK': DRINK, 'DRINK2': DRINK2, 'CONSTRUCT': CONSTRUCT_DRINK,
             'HEART_W': HEART_W, 'HEART_T': HEART_T, 'HEART_CD': HEART_CD, 'HEART': 1 + HEART_HIT / 100.0, 'QUEEN_W': QUEEN_W,
             'QUEEN_T': QUEEN_T, 'QUEEN_CD': QUEEN_CD, 'QUEEN_R': QUEEN_R, 'GIANT_W': GIANT_W, 'GIANT_F': GIANT_F, 'GIANT_T': GIANT_T,
             'GIANT_CD': GIANT_CD, 'GIANT_R': GIANT_R, 'GIANT_WILD': GIANT_WILD, 'DOME_R': DOME_R, 'DOME_W': DOME_W,
             'WEIGHT_R': WEIGHT_R, 'WEIGHT_T': WEIGHT_T, 'RETURN_T': RETURN_T, 'ARROW_W': ARROW_W, 'ARROW': 1 + ARROW_HIT / 100.0,
             'DISPEL': DISPEL_W, 'STEAL': STEAL, 'STEAL2': STEAL2, 'RUNDOWN': 1 + RUN_DOWN / 100.0, 'BURST': BURST / 100.0,
             'BURST_MAX': BURST_MAX, 'KEEP_R': KEEP_R, 'CHAMPION': CHAMPION_W}
    marks = {k: real(v) for k, v in marks.items()}
    path = lambda s: s.replace('\\', '\\\\')
    marks.update(HOLD=ORDERS['ABch'], DOME=ORDERS['ABdm'], FISTS=ORDERS['ABi2'], VASHJ=path(M('vashj')), ILLIDAN=path(M('illidan')),
                 RIDER=path(M('rider')), FX=path(HA.IMP + 'FX_'))
    for mark, text in VD.numbers(HERO).items():
        assert mark[1:-1] not in marks, mark
        marks[mark[1:-1]] = text
    for mark, text in marks.items():
        assert '@%s@' % mark in j or mark in HERO, mark         # (some of the heroes' numbers are for the object data alone)
        j = j.replace('@%s@' % mark, text)
    shown = set(re.findall(r'HA_FX_(\w+)', j.replace(marks['FX'], 'HA_FX_'))) - {HA._fx_name(k)[3:] for k in HA.MAP_FX}
    want = {n for n in HA.OWN_FX if not n.startswith('Suns')} | {'Suns'}
    assert shown == want, ('spell art without a model, or a model without a spell', shown ^ want)
    left = re.findall('@[A-Z0-9_]+@', j)
    assert not left, left
    return j


# --------------------------------------------------------------------------- abilities
def _abilities(recs):
    def hero(nid, base, name, key, x, icon, lines, learn_text, fields):
        f = dict(fields)
        bare = HA.passive_path(icon) if base == 'ACev' else I(icon)     # (the game shows a skill that works by itself without a frame, but where one learns it)
        f.update({'anam': name, 'aher': 1, 'abpx': x, 'abpy': 2, 'aart': bare, 'arar': I(icon)})
        f.update(tips(name, key, lines))
        f.update(learn(name, key, learn_text, x))
        if len(lines) == 1:
            f.update({'alev': 1, 'arlv': 6})
        else:
            f.update({'alev': 3, 'arlv': 1, 'alsk': 2})
        ability(recs, nid, base, f)

    H = HERO
    ENEMY = 'air,ground,enemy,neutral,organic,mechanical'

    def channel(nid, target, wait, mana, reach=0.0, area=0.0, targets=None):
        """target: 0 none, 1 a unit, 2 a point (with its area shown)"""
        f = {'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 3 if area else 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[nid], 'aani': 'spell', 'acdn': wait,
             'amcs': mana, 'aran': reach}
        if area:
            f['aare'] = area
        if targets:
            f['atar'] = targets
        return f
    skill = {'Eev1': [0.0, 0.0, 0.0]}
    secs = lambda s: '1 second' if s == 1 else '%g seconds' % s
    pct = lambda p: round(p * 100)
    # ---- Jarod Shadowsong: a captain of the guard, no mage; his glaive, his archers, his riders
    hero('ABj1', 'ANcl', 'Under Arrest', 'Q', 0, 'sk_arrest',
         ['Jarod nails an enemy to the ground where it stands, with a glaive and a chain: %d damage (more with agility), and for %d seconds it cannot get '
          'farther than %d from the glaive. A spell it begins in chains fails, and it is struck down for %s.|n|n%s 12 seconds.'
          % (d, s, H['LEASH'], secs(w), CD) for d, s, w in zip(H['ARREST'], H['ARREST_T'], H['DOWN'])],
         'Chains an enemy to the ground: it cannot get away, and its spells fail.',
         channel('ABj1', 1, 12.0, H['ARREST_M'], 700.0, targets=ENEMY))
    hero('ABj2', 'ANcl', 'Round of the Watch', 'W', 1, 'sk_round',
         ['Throws a great glaive that flies %d far and comes home to him wherever he is. It cuts every enemy on the way out and once more on the way back: %d '
          'damage each time (more with agility). What it passes stays in sight for 4 seconds.|n|n%s 10 seconds.' % (H['ROUND_L'], d, CD) for d in H['ROUND']],
         'A glaive that cuts all enemies on its way, out and back.',
         dict(channel('ABj2', 2, 10.0, 85, float(H['ROUND_L'])), aani='attack'))
    hero('ABj3', 'ACev', 'On My Mark', 'E', 2, 'sk_mark',
         ['Every third throw of Jarod marks its target: %d more damage, and up to %d friendly archers or other ranged units within %d of him loose at it '
          'at once, %d damage each. (Not at buildings; heroes and machines do not join in.)' % (d, n, H['MARK_R'], x)
          for d, n, x in zip(H['MARK'], H['MARK_N'], H['MARK_A'])],
         'With every third throw of his the archers near him loose together.', skill)
    hero('ABj4', 'ANcl', 'The Night Patrol', 'R', 3, 'sk_patrol',
         ['Seven riders of the night patrol charge from behind Jarod, %d far, through everything on the ground in their way: %d damage (more with agility). '
          'Whom they ride down is thrown aside and lies in chains like those of Under Arrest for %d seconds (heroes %d).|n|n%s 120 seconds.'
          % (H['PATROL_L'], H['PATROL'], H['PATROL_T'], H['PATROL_H'], CD)],
         'Riders charge through the enemies and leave them in chains.',
         channel('ABj4', 2, 120.0, 150, 1200.0))
    # ---- Lady Vashj: the Queen's handmaiden, her favour and her mirrors
    hero('ABv1', 'ANcl', 'Out of Favour', 'Q', 0, 'sk_favour',
         ['An arrow that tells the whole court: %d damage (more with agility), and for %d seconds nothing mends the enemy - no spell, no potion, no fountain, '
          'no rest.|n|n%s 10 seconds.' % (d, s, CD) for d, s in zip(H['FAVOUR'], H['FAVOUR_T'])],
         'An arrow; nothing heals whom it strikes for a while.',
         channel('ABv1', 1, 10.0, H['FAVOUR_M'], 900.0, targets=ENEMY))
    hero('ABv2', 'ANcl', "The Queen's Mirror", 'W', 1, 'sk_mirror',
         ['Sets her reflection at a point up to 800 away for %d seconds. Whenever Vashj strikes an enemy, the reflection looses an arrow too, at the same '
          'enemy or at the one nearest to it within 700, for %d%% of the damage. Nothing can touch it.|n|n%s 18 seconds.' % (s, pct(p), CD)
          for s, p in zip(H['MIRROR_T'], H['MIRROR'])],
         'Her reflection shoots whenever she does.',
         channel('ABv2', 2, 18.0, 90, 800.0))
    hero('ABv3', 'ACev', 'Borrowed Splendour', 'E', 2, 'sk_splendour',
         ['She wears what the Queen wore: %d%% of the attacks on Vashj falter, and whoever struck stands in awe and cannot attack for %g seconds (heroes %g). '
          'She moves %d faster.' % (pct(p), H['AWE_T'], H['AWE_T'] / 2, m) for p, m in zip(H['SPLENDOUR'], (20, 30, 40))],
         'Some attacks on Vashj falter and leave the attacker in awe; she moves faster.', skill)
    ability(recs, GRACE_SPEED, 'AIms', {'anam': 'Borrowed Splendour (speed)', 'alev': 3, 'Imvb': [20, 30, 40]})
    hero('ABv4', 'ANcl', 'Hall of Mirrors', 'R', 3, 'sk_hall',
         ['%d reflections of Vashj stand in a ring around her for %d seconds. Every 0.8 seconds each looses an arrow of %d damage (more with agility) at an enemy '
          'within 700 of it, at most two at the same one. Nothing can touch them.|n|n%s 90 seconds.' % (H['HALL_N'], H['HALL_T'], H['HALL_D'], CD)],
         'A ring of reflections shoots at her enemies.',
         channel('ABv4', 0, 90.0, 150))
    # ---- Dath'Remar Sunstrider
    hero('ABd1', 'ANcl', 'Wave of the Hand', 'Q', 0, 'sk_wave',
         ['He waves his hand, and the enemies in front of him within 600 fly %d away: %d damage (more with intelligence). Whoever is thrown against a wall, a '
          'cliff or anything else that stops him is stunned for %s.|n|n%s 9 seconds.' % (l, d, secs(s), CD)
          for d, l, s in zip(H['WAVE'], H['WAVE_L'], H['WAVE_S'])],
         'Throws the enemies in front of him away.',
         channel('ABd1', 2, 9.0, 90, 600.0))
    hero('ABd2', 'ANcl', 'Wellspring', 'W', 1, 'sk_spring',
         ['Draws a spring of the Well at a point up to 700 away: %d hit points, %d seconds. Friendly units within %d move and attack %d%% faster on top of the '
          'radiance of the Well and regain %g mana a second, and %g water a second flows into the Well. He keeps one spring at a time.|n|n%s 25 seconds.'
          % (l, s, H['SPRING_R'], SPRING_SHINE, m, w, CD) for l, s, m, w in zip(H['SPRING_L'], H['SPRING_T'], H['SPRING_M'], H['SPRING_W'])],
         'A small well anywhere: speed, mana, and water for the Well of Eternity.',
         channel('ABd2', 2, 25.0, 100, 700.0, float(H['SPRING_R'])))
    hero('ABd3', 'ACev', "Felo'melorn", 'E', 2, 'sk_felo',
         ['The blade of the Sunstriders drinks from magic: each spell he or a friendly unit within 800 casts gives it a charge (at most %d). His next attack '
          'spends them all: %d more damage for each, and half as much to the enemies within 200 of the target.' % (H['EMBER_N'], d) for d in H['EMBER']],
         'Spells cast near him feed the fire of his next attack.', skill)
    hero('ABd4', 'ANcl', 'Like the Sun', 'R', 3, 'sk_sun',
         ["Plants Felo'melorn in the ground at a point up to 700 away, and for %d seconds it burns like the sun: %d damage a second (more with intelligence) to the "
          "enemies within %d. Each spell of a friendly unit within 800 makes it flare for %d damage more, %d times at most. Meanwhile the blade gathers no "
          'charges.|n|n%s 120 seconds.' % (H['SUN_T'], H['SUN_D'], H['SUN_R'], H['FLARE'], H['FLARE_N'], CD)],
         'His blade burns like the sun; spells make it flare.',
         channel('ABd4', 2, 120.0, 175, 700.0, float(H['SUN_R'])))
    # ---- Illidan Stormrage: the prodigy who fights with his fists and the magic of the Well
    hero('ABi1', 'ANcl', 'Ley Rush', 'Q', 0, 'sk_ley',
         ['Illidan rushes along a ley line to a point up to %d away and strikes every enemy on his way: %d damage (more with intelligence). The enemy he '
          'stops at is stunned for %s.|n|n%s %d seconds.' % (r, d, secs(s), CD, c) for r, d, s, c in zip(H['RUSH_R'], H['RUSH'], H['RUSH_S'], (9, 8, 7))],
         'Rushes through the enemies and stuns the last one.',
         dict(channel('ABi1', 2, [9.0, 8.0, 7.0], 70, [float(r) for r in H['RUSH_R']]), aani='spell,throw'))
    hero('ABi2', 'ANcl', 'Hundred Fists', 'W', 1, 'sk_hundred',
         ['Seven blows in one breath and an uppercut: %d damage in all (more with intelligence). The target cannot do anything meanwhile; the uppercut throws it '
          'into the air and stuns it for %s. The enemies beside it take half of every blow.|n|n%s %d seconds.' % (d, secs(H['FLURRY_S']), CD, c)
          for d, c in zip(H['FLURRY'], (12, 11, 10))],
         'A storm of blows on one enemy; the last one throws it into the air.',
         dict(channel('ABi2', 1, [12.0, 11.0, 10.0], H['FLURRY_M'], 140.0, targets=ENEMY), aani='spell,channel', Ncl1=1.7))
    hero('ABi3', 'ACev', 'Spellfists', 'E', 2, 'sk_spell',
         ['The magic of the Well burns on his fists: each blow deals %d more damage. After each of his spells his next three blows within %d seconds come '
          '%d%% faster, and the third shakes the ground: %d damage (more with intelligence) to all enemies within %d, and they move slower for %d seconds.'
          % (d, H['FIST_T'], pct(f), s, H['SHOCK_R'], H['SHOCK_T']) for d, f, s in zip(H['FIST'], H['FIST_F'], H['SHOCK'])],
         'Stronger blows; after a spell the next three are fast, and the third shakes the ground.', skill)
    ability(recs, FIST_SPEED, 'AIsx', {'anam': 'Spellfists (speed)', 'alev': 3, 'Isx1': list(H['FIST_F'])})
    hero('ABi4', 'ANcl', 'Fist of Eternity', 'R', 3, 'sk_eternity',
         ['Illidan leaps to a point up to 700 away and comes down with a fist of light as great as a tower: %d damage (more with intelligence) to all enemies '
          'within %d, and they are thrown back and stunned for %s (heroes %s). The Well lends him up to %d water, 1 more damage for each %d. Nothing '
          'wounds him in the air.|n|n%s 110 seconds.' % (H['ETERNITY'], H['ETERNITY_R'], secs(H['ETERNITY_S']), secs(H['ETERNITY_H']), H['ETERNITY_W'],
                                                         round(1 / H['ETERNITY_F']), CD)],
         'Falls from the sky with the weight of the Well.',
         dict(channel('ABi4', 2, 110.0, 150, 700.0, float(H['ETERNITY_R'])), aani='stand,ready'))
    # (what the spring gives: an aura with a buff of its own, so it comes on top of the radiance of the halls)
    ability(recs, 'ABsw', 'AOae', {
        'anam': 'Radiance of the Spring', 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': I('sk_spring'), 'abpx': 0, 'abpy': 2, 'areq': '', 'atat': '',
        'Oae1': SPRING_SHINE / 100.0, 'Oae2': SPRING_SHINE / 100.0, 'aare': float(H['SPRING_R']),
        'atar': 'air,ground,friend,self,player,vulnerable,invulnerable', 'abuf': SPRING_BUFF, 'atp1': 'Radiance of the Spring',
        'aub1': 'Friendly units within %d move and attack %d%% faster and regain mana.' % (H['SPRING_R'], SPRING_SHINE)})
    # the Arcane Phoenix: no hero of theirs calls it any more, the High Elves' does (he_data.py)
    ability(recs, 'ABpx', 'Aphx', {'anam': 'Arcane Phoenix', 'Eme1': PHOENIX, 'Emeu': EGG})

    # ---- the Well of Eternity: what the halls show and cast (hb_code.j does the work)
    def spell(nid, name, key, x, icon, target, reach, wait, mana, targets, text, fields=None):
        """target: 0 none, 1 a unit, 2 a point (with its area shown)"""
        i = name.lower().find(key.lower())
        tip = name[:i] + Y % name[i] + name[i + 1:] if i >= 0 else '%s [%s]' % (name, Y % key)
        ability(recs, nid, 'ANcl', dict({
            'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 3 if target == 2 else 1, 'Ncl4': 0.0, 'Ncl5': 0,
            'Ncl6': ORDERS[nid], 'aran': reach, 'acdn': wait, 'amcs': mana, 'atar': targets, 'aart': icon, 'abpx': x, 'abpy': 2,
            'ahky': key, 'aani': 'spell', 'areq': '', 'atp1': tip, 'aub1': text + ('' if wait < 5 else '|n|n%s %d seconds.' % (CD, wait))},
            **(fields or {})))

    def passive(nid, name, x, y, icon, text, fields=None):
        ability(recs, nid, 'ACev', dict({'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'Eev1': 0.0,
                                         'atp1': name, 'aub1': text, 'areq': ''}, **(fields or {})))
    well = ('The water of the Well is the mana of your halls, one pool for all of them. It holds %d / %d / %d with the tier of your best '
            'hall, and %d more for every Font of Eternity that a road of light links to a hall; those Fonts also feed it. Your casters, '
            'and heroes, fill their mana from it wherever they are.' % (CAP + (CAP_FONT,)))
    shine = ['The Well is low: your people have no radiance.'] + [
        'The Well is %s: all your units move and attack %d%% faster.' % (how, g)
        for how, g in zip(('a third full', 'two thirds full', 'full'), GRADES[1:])] + [
        'The Heart of Zin-Azshari burns: all your units move and attack %d%% faster, spells cost nothing.' % GRADES[4]]
    ability(recs, 'ABrd', 'AOae', {
        'anam': 'Radiance of the Well', 'aher': 0, 'alev': 5, 'arlv': 0, 'aart': I('sk_font'), 'abpx': 1, 'abpy': 1, 'areq': '',
        'Oae1': [g / 100.0 for g in GRADES], 'Oae2': [g / 100.0 for g in GRADES], 'aare': [99999.0] * 5, 'atat': '',
        'atar': ['air,ground,self,player,vulnerable,invulnerable'] * 5, 'abuf': list(SHINE_BUFFS),
        'atp1': ['Radiance of the Well'] * 5,
        'aub1': ['%s|n|n%s|n|nRadiance: +%d%% at a third, +%d%% at two thirds, +%d%% when it is full.' % ((x, well) + GRADES[1:4]) for x in shine]})
    spell('ABhz', 'Heart of Zin-Azshari', 'Z', 1, BTN % 'BTNHeartOfAszune', 0, 0.0, HEART_CD, HEART_W, '',
          'The relic that made the magic of the empire what it was. For %d seconds the spells of all your units cost nothing and deal %d%% more '
          'damage, and your army has the greatest radiance: %d%% faster.' % (HEART_T, HEART_HIT, GRADES[4]))
    spell('ABll', 'Light of Lights', 'L', 2, 'ReplaceableTextures\\CommandButtons\\BTNHeroAzshara.blp', 2, 99999.0, QUEEN_CD, QUEEN_W, '',
          'The image of Queen Azshara appears at a place your people can see, for %d seconds. Enemies within %d who look at her cannot '
          'attack; whoever turns away is free. She holds heroes half as long, and the greatest creeps and towers not at all.'
          % (QUEEN_T, QUEEN_R), {'aare': float(QUEEN_R)})
    # (the circle that is shown for the place is the one the four casters must stand in)
    spell('ABsd', "Sharas'dal", 'D', 3, BTN % 'BTNSeaGiant', 2, 99999.0, GIANT_CD, GIANT_W, 'ground,player,nonhero',
          "The Scepter of Tides calls a sea giant, and four of your Arcanists or Sorceresses hold it in chains. |cffffcc00Four of them must stand "
          "inside the circle of %d around the place.|r It fights for you for %d seconds and never goes farther than that from them. The chains "
          'drink %d water a second. When one of the four falls or moves, the nearest free caster takes the chain. If there is none, the '
          'chains break, and the giant turns on everyone.' % (GIANT_R, GIANT_T, GIANT_F), {'aare': float(GIANT_R)})
    # (whoever holds a chain has this on his card meanwhile: the script orders it, and an order for a hidden channel may be refused)
    spell('ABch', "Chains of Sharas'dal", 'S', 3, BTN % 'BTNSeaGiant', 0, 0.0, 0.0, 0, '',
          'This caster holds one of the four chains of the sea giant. Ordered to do anything else it lets go; another Arcanist or '
          'Sorceress near the giant must then take the chain, or the giant breaks loose.',
          {'Ncl1': GIANT_T + 5.0, 'aani': 'spell,channel'})
    passive('ABfr', 'Road of Light', 0, 2, I('sk_infusion'),
            'A Font within %d of a hall, or of another linked Font, gets a road of light. Linked, it feeds the Well (+%d water it can hold, +%g '
            'a second); friends on the road run %d faster. When a Font falls, the ones behind it lose their road.'
            % (LINK, CAP_FONT, FLOW_FONT, ROAD_SPEED))
    ability(recs, 'ABrs', 'AIms', {'anam': 'Road of Light (speed)', 'Imvb': ROAD_SPEED})
    ability(recs, 'ABcu', 'Abun', {'anam': 'Light of Lights (cannot attack)', 'Car1': 1, 'achd': 0, 'atar': 'ground,invu,player,vuln'})
    # ---- unit abilities (casters' spells come with their training, like the Human casters')
    passive('ABkp', 'Keeper of Eternity', 0, 2, I('sk_devotion'),
            'Half of the damage that would strike an Arcanist or Sorceress of yours within %d falls on the nearest Palace Guard instead.' % KEEP_R,
            {'areq': KEEPERS})
    passive('ABda', 'Arrows of the Well', 0, 2, BTN % 'BTNColdArrows',
            'While the Well is at least a third full each arrow drinks %g water and deals %d%% more damage.' % (ARROW_W, ARROW_HIT))
    passive('ABsb', 'Drink Magic', 0, 2, BTN % 'BTNManaBurn',
            'Each blow takes the magic blessings off the target (%d water for the Well) and %d of its mana (half from heroes), which flows '
            'into the Well.|n|nWith Thirst for Magic: %d mana, and as much more damage.' % (DISPEL_W, STEAL, STEAL2))
    ability(recs, 'ABad', 'Adis', {
        'areq': ARC_TRAIN, 'arqa': '1',
        'aub1': 'Removes all magic from the units in an area of 200 and deals 200 damage to summoned units. Each enemy that loses a blessing '
                'by it, and each friend that loses a curse, gives the Well %d water.' % DISPEL_W})
    spell('ABdm', 'Dome of Eternity', 'O', 2, I('sk_shield'), 0, 0.0, 0.0, 40, '',
          'Three Arcanists channeling within 500 of each other raise a dome of %d around them, for up to %d seconds. No blow and no spell '
          'from outside reaches your units and allies in it; the Well pays 1 water for every %d damage it stops. Whoever walks into the '
          'dome can strike.' % (DOME_R, DOME_T, DOME_W),
          {'areq': ARC_TRAIN, 'arqa': '2', 'Ncl1': float(DOME_T), 'aani': 'spell,channel'})
    spell('ABrw', 'Rune of Weight', 'W', 0, BTN % 'BTNGlyph', 2, 700.0, 6.0, 50, '',
          'Writes a rune of Nar\'thalas on the ground for %d seconds: enemies within %d of it move 50%% and attack 25%% slower.'
          % (WEIGHT_T, WEIGHT_R), {'aare': float(WEIGHT_R)})
    spell('ABre', 'Rune of Echo', 'E', 1, BTN % 'BTNRune', 1, 600.0, 12.0, 75, 'air,ground,friend,nonhero,organic,mechanical',
          'An echo of a friendly unit fights beside it for %d seconds. The echo deals %d%% of its damage and takes twice as much. Not of '
          'heroes.' % (ECHO_T, ECHO_HIT), {'areq': SORC_TRAIN, 'arqa': '1'})
    spell('ABrr', 'Rune of Return', 'R', 2, BTN % 'BTNStaffOfTeleportation', 1, 600.0, 15.0, 100,
          'air,ground,friend,organic,mechanical,hero,nonhero',
          'Writes a rune where a friendly unit stands. If a blow in the next %d seconds would leave the unit with less than 25%% of its hit '
          'points, the blow is undone and the unit stands on its rune again, with at least 40%% of them (heroes are not mended).' % RETURN_T,
          {'areq': SORC_TRAIN, 'arqa': '2'})
    ability(recs, 'ABei', 'AIil', {'anam': 'Rune of Echo (illusion)', 'Iild': ECHO_HIT / 100.0, 'Iilw': 2.0, 'adur': float(ECHO_T), 'ahdu': float(ECHO_T),
                                   'acdn': 0.0, 'aran': 99999.0, 'atar': 'air,ground,friend,self,organic,mechanical'})
    passive('ABhn', 'Run Down', 0, 2, BTN % 'BTNAmbush',
            'Deals %d%% more damage to an enemy that shows its back: one that flees, or fights somebody else.' % RUN_DOWN)
    passive('ABcw', 'Chosen of the Queen', 0, 2, BTN % 'BTNManaShield',
            'The Well takes half of all damage dealt to her: 1 water for every %d damage. When it is dry she stands alone.' % CHAMPION_W)
    passive('ABwm', 'Mana Burst', 1, 2, BTN % 'BTNFeedBack',
            'Its breath makes the mana of the target burst: damage of %d%% of that mana (at most %d) to the target and the enemies within 200 '
            'of it. The mana stays.' % (BURST, BURST_MAX))
    passive('ABcd', 'Body of Water', 1, 2, BTN % 'BTNSummonWaterElemental',
            'Needs no food: it lives on the Well, %g water a second. When the Well is dry it stands still like a statue until the water '
            'comes back.' % CONSTRUCT_DRINK)
    ability(recs, 'ABwb', 'AEbl', {
        'anam': 'Shadow Step', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ebl1': 600.0, 'Ebl2': 100.0, 'acdn': 12.0,
        'amcs': 40, 'abpx': 0, 'abpy': 2, 'ahky': 'B', 'aart': I('sk_wblink'), 'acat': FX('blink_out'),
        'atat': FX('blink_in'),
        'atp1': 'Shadow Step [%s]' % (Y % 'B'),
        'aub1': 'Steps to a point up to 600 away.|n|n%s 12 seconds.' % CD})
    ability(recs, 'ABwf', 'AEfk', {
        'anam': 'Moonglaive Flurry', 'aher': 0, 'alev': 1, 'arlv': 0, 'Efk1': 40.0, 'Efk2': 200.0, 'aare': 300.0,
        'acdn': 12.0, 'amcs': 60, 'abpx': 1, 'abpy': 2, 'ahky': 'F', 'aart': I('sk_knives'), 'amat': FX('glaive'),
        'acat': FX('claws'),
        'atp1': 'Moonglaive Flurry [%s]' % (Y % 'F'),
        'aub1': 'Throws blades all around: 40 damage to each enemy within 300.|n|n%s 12 seconds.' % CD})
    ability(recs, 'ABcb', 'Acor', {'anam': 'Arcane Breath', 'areq': BREATH, 'aart': I('sk_breath'),
                                   'atp1': 'Arcane Breath',
                                   'aub1': 'Breathes raw arcane on buildings, dealing damage over time.'})
    ability(recs, HEAL, 'Ahea', {
        'anam': 'Restoring Rays', 'aart': I('sk_heal'), 'auar': I('sk_heal'), 'atat': FX('rays'), 'ahky': 'E',
        'atp1': 'Restoring Rays [%s]' % (Y % 'E'), 'aut1': 'Restoring Rays [%s]' % (Y % 'E'),
        'aub1': 'Rays of the Well heal a friendly living unit for 25 hit points.|n|nRight-click to cast it by itself.',
        'auu1': 'Rays of the Well heal a friendly living unit for 25 hit points.|n|nRight-click to stop casting it '
                'by itself.'})
    ability(recs, CLEAVE, 'ACce', {
        'anam': 'Arcane Expulsion', 'nca1': 0.4, 'aare': 200.0, 'areq': EXPULSION, 'arqa': '1',
        'aart': I('rs_expulsion'),
        'abpx': 0, 'abpy': 2, 'atp1': 'Arcane Expulsion',
        'aub1': 'Each blow of the Construct expels raw arcane: 40% of its damage strikes the enemies within 200 of '
                'its target.'})


# --------------------------------------------------------------------------- units
def _unit(recs, nid, base, name, model, icon, x, y, key, tip, fields):
    meta = VD._meta('UnitMetaData')
    text = fields.pop('_text', '')
    f = _coerce(meta, fields)
    f['_text'] = text
    VD._unit(recs, nid, base, name, model, icon, x, y, key, tip, f)


# the night elf bases heal only at night; the Highborne heal like the Human units
DAY = {'uhrt': 'always', 'uhpr': 0.25}


def _units(recs):
    inv = 'Aihn'
    pack = 'Rhpm'
    # ---- workers and units (each in the place of the Human unit it is made from)
    _unit(recs, SERVANT, 'hpea', 'Servant', M('servant'), I('servant'), 0, 0, 'S', 'Train @Servant', {
        'uabi': 'Ahar,Ahrp', 'usnd': 'BloodElfWorker', 'ureq': '',
        'ubui': ','.join([HALL1, BARRACKS, FORGE, ARTIFICE, FONT, ALTAR, CONCLAVE, CHAMPIONS, TOWER, GARDEN, SHOP]),
        '_text': 'A servant of the court. Gathers gold and lumber, raises and mends the Highborne buildings.'})
    _unit(recs, GUARD, 'hfoo', 'Palace Guard', M('guard'), I('guard'), 0, 0, 'G', 'Train Palace @Guard', {
        'uabi': 'ABkp,' + inv, 'usnd': 'Huntress', 'usca': 1.0, 'upgr': ','.join([MELEE, PLATE, KEEPERS, pack]),
        '_text': 'A guard of Zin-Azshari. Melee; as a Keeper of Eternity he takes half of the damage aimed at the casters beside '
                 'him.'})
    _unit(recs, ARCHER, 'earc', 'Highborne Archer', M('archer'), I('archer'), 1, 0, 'A', 'Train Highborne @Archer', {
        'uabi': 'ABda,' + inv, 'usca': 0.85, 'ureq': FORGE, 'upgr': ','.join([RANGED, SILK, BOWS, pack]), **DAY,
        'uhpm': 400, 'ugol': 150, 'ulum': 20, 'ufoo': 2, 'ua1b': 17, 'ua1d': 2, 'ua1s': 3, 'ua1r': 500,
        'uacq': 600.0, 'ua1m': FX('arrow'),
        '_text': 'A ranged fighter. Shoots land and air units; her arrows drink from the Well to strike harder.'})
    _unit(recs, BREAKER, 'hspt', 'Spellbreaker', M('spellbreaker'), I('spellbreaker'), 2, 0, 'B',
          'Train Spell@breaker', {
              'uabi': 'ABsb,Amim,' + inv, 'usca': 0.9, 'ureq': HALL2,
              'upgr': ','.join([MELEE, PLATE, THIRST, pack]), 'ua1m': FX('spellblade'),
              '_text': 'A warrior who feeds on magic. Immune to spells; each blow takes blessings and mana from the enemy and '
                       'pours them into the Well.'})
    _unit(recs, ARCANIST, 'hmpr', 'Arcanist', M('arcanist'), I('arcanist'), 1, 0, 'A', 'Train @Arcanist', {
        'uabi': HEAL + ',ABad,ABdm,' + inv, 'usnd': 'Sorceress', 'usca': 1.0, 'ureq': '', 'umpr': 0.33,
        'upgr': ','.join([ARC_TRAIN, pack]), 'ua1m': FX('counsel_bolt'),
        '_text': 'A caster that heals and drinks from the Well; once trained it turns magic into water (Adept), and three together '
                 'raise the Dome of Eternity (Master).'})
    _unit(recs, SORC, 'hsor', 'Sorceress', M('sorceress'), I('sorceress'), 0, 0, 'S', 'Train @Sorceress', {
        'uabi': 'ABrw,ABre,ABrr,' + inv, 'udaa': '', 'usca': 1.0, 'ureq': '', 'umpr': 0.33,
        'upgr': ','.join([SORC_TRAIN, pack]), 'ua1m': FX('astro_bolt'),
        '_text': "A caster of the academy of Nar'thalas that drinks from the Well and writes runes: one that weighs enemies down; once "
                 'trained, one that echoes a friend (Adept) and one that calls a friend back from death (Master).'})
    _unit(recs, RIDER, 'hkni', 'Nightsaber Rider', M('rider'), I('rider'), 0, 0, 'R', 'Train Nightsaber @Rider', {
        'uabi': 'ABhn,' + inv, 'usnd': 'Shandris', 'usca': 1.0, 'ureq': '', 'upgr': ','.join([MELEE, PLATE, VIGOR, pack]),
        'uhpm': 700, 'udef': 3, 'ua1b': 19, 'ua1d': 2, 'ua1s': 5, 'umvs': 360, 'ugol': 200, 'ulum': 50, 'ufoo': 3,
        'ubld': 35,
        '_text': 'A fast rider on a nightsaber. Melee; runs down those who show their back.'})
    _unit(recs, WARDEN, 'hfoo', 'Highborne Warden', M('warden'), I('warden'), 1, 0, 'W', 'Train Highborne @Warden', {
        'uabi': 'ABwb,ABwf,' + inv, 'usnd': 'Maiev', 'usca': 0.9, 'ureq': '', 'upgr': ','.join([MELEE, SILK, pack]),
        'uhpm': 650, 'udef': 3, 'udty': 'medium', 'ua1b': 18, 'ua1d': 2, 'ua1s': 4, 'ua1c': 1.2, 'umvs': 320,
        'umpm': 200, 'umpi': 100, 'umpr': 0.75, 'ugol': 190, 'ulum': 40, 'ufoo': 3, 'ubld': 35,
        '_text': 'A warden of the queen. Melee; steps through shadows and throws a flurry of moonglaives.'})
    _unit(recs, CHAMPION, 'hkni', "Queen's Champion", M('champion'), I('champion'), 2, 0, 'C',
          "Train Queen's @Champion", {
              'uabi': 'ABcw,' + inv, 'usnd': 'HeroMoonPriestess', 'usca': 1.1, 'ureq': HALL3,
              'upgr': ','.join([MELEE, PLATE, VIGOR, pack]), 'uhpm': 1200, 'udef': 5, 'ua1b': 30, 'ua1d': 2,
              'ua1s': 5, 'ua1c': 1.5, 'umvs': 320, 'ugol': 300, 'ulum': 80, 'ufoo': 5, 'ubld': 50,
              '_text': "The queen's own champion. Heavy melee; the Well takes half of all damage dealt to her."})
    _unit(recs, FAERIE, 'efdr', 'Faerie Dragon', M('faerie'), BTN % 'BTNFaerieDragon', 0, 0, 'F',
          'Train @Faerie Dragon', {
              'uabi': 'Amim,Amfl,Apsh,' + inv, 'usca': 0.75, 'ureq': '', 'upgr': ','.join([RANGED, SILK, pack]), **DAY,
              '_text': 'A small dragon of the arcane. Immune to spells, shifts out of harm and flares the mana of '
                       'enemy casters.'})
    _unit(recs, WYRM, 'echm', 'Arcane Wyrm', M('wyrm'), BTN % 'BTNGreenDragon', 1, 0, 'W', 'Train Arcane @Wyrm', {
        'uabi': 'ABcb,ABwm,Alit,' + inv, 'usca': 1.4, 'ureq': HALL3, 'upgr': ','.join([RANGED, SILK, VIGOR, BREATH, pack]),
        **DAY, 'ua1m': FX('verdict'), 'ua2m': FX('verdict'),
        '_text': 'A great dragon of the arcane. Attacks land units and makes their mana burst; once trained it breathes on '
                 'buildings.'})
    _unit(recs, PHOENIX, 'hphx', 'Arcane Phoenix', M('phoenix'), I('phoenix'), 0, 0, None, '', {
        'uabi': 'ABpx,ACmi,ACrk,Apxf', 'usca': 1.0,
        '_text': 'The bird of the Sunstriders. Burns its foes; reborn from its egg.'})
    _unit(recs, EGG, 'hpxe', 'Arcane Phoenix Egg', M('egg'), I('egg'), 0, 0, None, '', {
        'uabi': 'ABpx,ACrk,ACmi', 'usca': 1.0, '_text': 'An Arcane Phoenix will hatch from it.'})

    # ---- the spring Dath'Remar draws (hb_heroes.j)
    _unit(recs, SPRING, 'ohwd', 'Wellspring', M('spring'), I('sk_spring'), 0, 0, None, '', {
        'uabi': 'ABsw', 'usca': 1.0, 'ussc': 2.0, 'ureq': '', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'uhpm': HERO['SPRING_L'][0], 'uhpr': 0.0, 'ulev': 3,
        'usid': 900, 'usin': 900, 'ubdg': 0, 'udea': 0, 'udtm': 1.4, 'ucol': 32.0, 'usnd': '', 'uimz': 60.0,
        '_text': "A spring of the Well of Eternity, drawn by Dath'Remar. Friendly units near it are faster and regain mana, and its water flows into "
                 'the Well.'})

    # ---- the siege of the Sanctum of Artifice (the Human Workshop's: Mortar Team, Siege Engine). Mechanical, so
    # the Servants repair them; one weapon each (see uaen in memory wc3-two-weapon-units)
    _unit(recs, BOMBARD, 'ebal', 'Crystal Bombard', M('bombard'), I('bombard'), 0, 0, 'B', 'Build Crystal @Bombard', {
        'usca': 0.8, 'ussc': 2.4, 'uabi': '', 'ureq': '', 'upgr': ','.join([RANGED, CRYSTALS]), 'uhpm': 380, 'udef': 2,
        'ugol': 200, 'ulum': 70, 'ufoo': 3, 'ubld': 40, 'umvs': 240, 'uaen': 1,
        'ua1g': 'ground,structure,debris,tree,wall,item,ward', 'ua1t': 'siege', 'ua1w': 'artillery', 'ua1b': 51,
        'ua1d': 1, 'ua1s': 13, 'ua1c': 3.5, 'ua1r': 1150, 'uamn': 250, 'uacq': 1150.0, 'ua1f': 25, 'ua1h': 150,
        'ua1q': 250, 'uhd1': 0.4, 'uqd1': 0.1, 'ua1p': 'ground,structure,debris,tree,wall', 'ua1m': FX('crystal_shot'),
        'ua1z': 900, 'uma1': 0.25,
        '_text': 'A wagon of Well-charged crystals that bombards from afar. Long range, damages an area, best against '
                 'buildings. Cannot hit air units.'})
    _unit(recs, CONSTRUCT, 'hmtt', 'Arcane Construct', M('construct'), I('construct'), 1, 0, 'C',
          'Build Arcane @Construct', {
              'usca': 1.0, 'ussc': 2.0, 'uabi': CLEAVE + ',ABcd', 'ureq': HALL3,
              # a being of magic: resonant voice, no steam engine when it moves; hits on it ring like hits on spirits
              'usnd': 'ObsidianStatue', 'umsl': '', 'uarm': 'Ethereal',
              'upgr': ','.join([MELEE, PLATE, EXPULSION]), 'uhpm': 850, 'udef': 3, 'ugol': 220, 'ulum': 80, 'ufoo': 0,
              'ubld': 50, 'umvs': 230, 'uaen': 1, 'ua1g': 'ground,structure,debris,item,ward', 'ua1t': 'siege',
              'ua1w': 'normal', 'ua1b': 40, 'ua1d': 1, 'ua1s': 10, 'ua1c': 2.2, 'ua1r': 128, 'uacq': 500.0,
              '_text': 'A towering being of gathered magic, streams of the Well bound to a human shape on four legs. '
                       'Slow and hard to break; its blows crush buildings. Needs no food but the water of the Well. Cannot hit '
                       'air units.'})
    # called by Sharas'dal (hb_code.j HB_Scepter), never trained: its numbers are those of three or four units of the army
    _unit(recs, GIANT, 'nsgb', "Giant of Lathar'Lazal", 'Units\\Creeps\\SeaGiant\\SeaGiant', BTN % 'BTNSeaGiant', 0, 0, None, '', {
        'uabi': 'ACpv,ACrk', 'usca': 1.9, 'ussc': 4.0, 'uhpm': 4500, 'udef': 6, 'ua1b': 115, 'ua1d': 2, 'ua1s': 15, 'ua1c': 1.6, 'umvs': 250,
        'ulev': 9, 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'upgr': '', 'ureq': '',
        '_text': "A sea giant that performed for the court at Lathar'Lazal, bound by the Scepter of Tides."})

    # ---- buildings: the Human build menu (Town Hall 0,0 / Barracks 1,0 / Lumber Mill 2,0 / Farm 0,1 / Altar 1,1 /
    # Arcane Sanctum 2,1 / Workshop 3,1 / Scout Tower 0,2 / Gryphon Aviary 1,2 / Arcane Vault 2,2)
    # their models (hb_halls.py) have one look per unit type: no animation names for a tier; they take 2.8 seconds to fall
    B = lambda nid, base, name, mk, icon, x, y, key, tip, f: _unit(recs, nid, base, name, M(mk), icon, x, y, key, tip,
                                                                   f if mk == 'artifice' else dict({'udtm': 2.8}, **f))
    # (the mana bar of a hall is the Well: hb_code.j HB_Show)
    hall = lambda tier: {'utra': SERVANT, 'ures': pack, 'usca': 0.9, 'umpm': CAP[tier - 1], 'umpi': 0, 'umpr': 0.0,
                         'uabi': ','.join(['Abdl,Argl,ABrd'] + ['ABhz', 'ABll', 'ABsd'][:tier])}
    B(HALL1, 'htow', 'Highborne Sanctum', 'hall1', I('hall1'), 0, 0, 'H', 'Build @Highborne Sanctum', dict(hall(1), **{
        'uupt': HALL2, 'udep': HALL2 + ',' + HALL3, 'ureq': '',
        '_text': 'The heart of a Highborne base. Trains Servants, takes in gold and lumber, and holds the Well of Eternity: its '
                 'mana bar is the water all your people draw on.'}))
    B(HALL2, 'hkee', 'Spire of Eternity', 'hall2', I('hall2'), 0, 2, 'U', '@Upgrade to Spire of Eternity', dict(hall(2), **{
        'uani': '', 'uupt': HALL3, 'udep': HALL3, 'ureq': '',
        '_text': 'The second tier of the Highborne: the Well holds twice as much, and the image of Queen Azshara can be shown.'}))
    B(HALL3, 'hcas', 'Palace of Zin-Azshari', 'hall3', I('hall3'), 0, 2, 'U', '@Upgrade to Palace of Zin-Azshari',
      dict(hall(3), **{'uani': '', 'uupt': '', 'ureq': ALTAR,
                       '_text': "The third tier of the Highborne, the palace of the queen. Here Sharas'dal, the Scepter of Tides, is kept."}))
    B(BARRACKS, 'hbar', 'Guard Barracks', 'barracks', I('barracks'), 1, 0, 'B', 'Build Guard @Barracks', {
        'utra': ','.join([GUARD, ARCHER, BREAKER]), 'ures': ','.join([KEEPERS, BOWS, THIRST]), 'usca': 0.78, 'ureq': '',
        '_text': 'Trains Palace Guards, Highborne Archers and Spellbreakers.'})
    B(FORGE, 'hlum', 'Arcane Forge', 'forge', I('forge'), 2, 0, 'F', 'Build Arcane @Forge', {
        'ures': ','.join(['Rhlh', 'Rhac', MELEE, RANGED, PLATE, SILK]), 'usca': 0.9, 'ureq': '',
        '_text': 'Takes in lumber and forges the weapons and armor of the Highborne.'})
    # the Blacksmith's place (3,0), with a model of its own (hb_artifice.py: all ten buildings of the Nightborne map
    # have their roles already, and the Arcane Forge in gold was too easily taken for the Arcane Forge)
    B(ARTIFICE, 'hbla', 'Sanctum of Artifice', 'artifice', I('artifice'), 3, 0, 'S', 'Build @Sanctum of Artifice', {
        'utra': BOMBARD + ',' + CONSTRUCT, 'ures': CRYSTALS + ',' + EXPULSION, 'ureq': HALL2 + ',' + FORGE,
        'ugol': 160, 'ulum': 120, 'ubld': 60, 'uhpm': 1200, 'udef': 5, 'usca': 1.0,
        'upat': 'PathTextures\\10x10SimpleSolid.tga', 'ushb': 'ShadowHumanLumberMill',
        '_text': 'Here the sorcerers of Zin-Azshari bind the power of the Well into stone and crystal. Builds Crystal '
                 'Bombards and Arcane Constructs.'})
    B(FONT, 'hhou', 'Font of Eternity', 'font', I('font'), 0, 1, 'E', 'Build Font of @Eternity', {
        'uabi': 'Abds,ABfr', 'ufma': 10, 'ugol': 180, 'ulum': 40, 'ubld': 50, 'uhpm': 600, 'umpm': 0, 'umpi': 0,
        'umpr': 0.0, 'usca': 0.95, 'ureq': '',
        '_text': 'A font of the Well of Eternity. Gives 10 food. Within %d of a hall or of another linked Font a road of light joins it '
                 'to the Well: the Well grows and friends run faster on the road.' % LINK})
    B(ALTAR, 'halt', 'Altar of the Queen', 'altar', I('altar'), 1, 1, 'A', 'Build @Altar of the Queen', {
        'utra': ','.join(HEROES), 'usca': 0.86, 'ureq': '', '_text': 'Summons and revives the heroes of the Highborne.'})
    B(CONCLAVE, 'hars', 'Arcane Conclave', 'conclave', I('conclave'), 2, 1, 'R', 'Build A@rcane Conclave', {
        'utra': SORC + ',' + ARCANIST, 'ures': ','.join([SORC_TRAIN, ARC_TRAIN, 'Rhse']), 'usca': 0.9, 'ureq': HALL2,
        '_text': 'Trains the Sorceresses and Arcanists of the Highborne.'})
    B(CHAMPIONS, 'harm', 'Hall of Champions', 'champions', I('champions'), 3, 1, 'C', 'Build Hall of @Champions', {
        'utra': ','.join([RIDER, WARDEN, CHAMPION]), 'ures': VIGOR, 'usca': 0.88, 'ureq': HALL2 + ',' + FORGE,
        '_text': "Trains Nightsaber Riders, Highborne Wardens and the Queen's Champions."})
    B(GARDEN, 'hgra', 'Jeweled Garden', 'garden', I('garden'), 1, 2, 'G', 'Build Jeweled @Garden', {
        'utra': FAERIE + ',' + WYRM, 'ures': BREATH, 'usca': 0.88, 'ureq': HALL2 + ',' + FORGE,
        '_text': 'Calls Faerie Dragons and Arcane Wyrms.'})
    B(TOWER, 'hwtw', 'Sentinel Tower', 'tower', I('tower'), 0, 2, 'T', 'Build Sentinel @Tower', {
        'uupt': MTOWER + ',' + ATOWER, 'usca': 1.0, 'ureq': '',
        '_text': 'A watch tower. Can become a Moonfire Tower or an Arcane Tower.'})
    B(MTOWER, 'hgtw', 'Moonfire Tower', 'tower2', I('tower2'), 0, 2, 'M', 'Upgrade to @Moonfire Tower', {
        'uani': '', 'ulpz': 237.0, 'usca': 1.0, 'ureq': FORGE, 'ua1m': M('towermis'), '_text': 'A tower that shoots land and air units.'})
    B(ATOWER, 'hatw', 'Arcane Tower', 'tower3', I('tower3'), 2, 2, 'A', 'Upgrade to @Arcane Tower', {
        'uani': '', 'ulpz': 196.0, 'usca': 1.0, 'ureq': '', 'ua1m': M('towermis'),
        '_text': 'A tower that burns the mana of the units it hits and reveals the unseen.'})
    B(SHOP, 'hvlt', 'Highborne Emporium', 'shop', I('shop'), 2, 2, 'M', 'Build Highborne E@mporium', {
        'usca': 0.9, 'ureq': '', '_text': 'Sells items.'})

    # ---- heroes
    hero_base = {'ureq': '', 'urq1': HALL2, 'urq2': HALL3, 'urqc': 3, 'upru': 1}

    def H(nid, base, cls, proper, mk, icon, x, key, tip, prim, st, ag, it, abil, f):
        g = dict(hero_base)
        g.update({'upro': proper, 'upra': prim, 'ustr': st[0], 'ustp': st[1], 'uagi': ag[0], 'uagp': ag[1],
                  'uint': it[0], 'uinp': it[1], 'uhab': abil, 'uabi': 'AInv'})
        g.update(f)
        _unit(recs, nid, base, cls, M(mk), icon, x, 0, key, tip, g)
    H(JAROD, 'Hblm', 'Captain of the Guard', 'Jarod Shadowsong', 'jarod', I('jarod'), 0, 'J',
      'Summon @Jarod Shadowsong', 'AGI', (19, 2.1), (22, 2.0), (15, 1.7), 'ABj1,ABj2,ABj3,ABj4', {
          'usnd': 'Furion', 'usca': 1.0, **JAROD_ARMS,
          '_text': 'Ranged hero, a captain of the Guard of Suramar who needs no magic. Chains enemies to the ground, sends his glaive on its round, and '
                   'the archers near him loose at his mark. |n|nCan learn Under Arrest, Round of the Watch, On My Mark and The Night Patrol.'})
    H(VASHJ, 'Emoo', "Handmaiden of the Queen", 'Lady Vashj', 'vashj', I('vashj'), 1, 'V', 'Summon Lady @Vashj',
      'AGI', (17, 1.9), (20, 1.6), (16, 2.4), 'ABv1,ABv2,ABv3,ABv4', {
          'usnd': 'SeaWitch', 'usca': 1.05, **DAY, 'ua1m': FX('arrow'),
          '_text': "Ranged hero, the foremost of Queen Azshara's handmaidens. Nothing heals whom she lets fall out of favour; her reflections "
                   "shoot with her. |n|nCan learn Out of Favour, The Queen's Mirror, Borrowed Splendour and Hall of Mirrors."})
    H(DATHREMAR, 'Hblm', 'Highborne Magister', "Dath'Remar Sunstrider", 'mage', I('mage'), 2, 'D',
      "Summon @Dath'Remar Sunstrider", 'INT', (16, 2.0), (14, 1.2), (21, 3.0), 'ABd1,ABd2,ABd3,ABd4', {
          'usnd': 'Kael', 'usca': 1.05, 'ua1m': FX('magister_bolt'),
          '_text': "Ranged caster of the elite circle of the Highborne. Throws enemies away with a wave of his hand and draws springs of the Well; "
                   "his blade feeds on the spells of his people. |n|nCan learn Wave of the Hand, Wellspring, Felo'melorn and Like the Sun."})
    H(ILLIDAN, 'Hpal', 'Spellfist', 'Illidan Stormrage', 'illidan', I('illidan'), 3, 'I',
      'Summon @Illidan Stormrage', 'INT', (21, 2.5), (17, 1.6), (21, 2.7), 'ABi1,ABi2,ABi3,ABi4', {
          'usnd': 'Illidan', 'usca': 1.05, **ILLIDAN_ARMS,
          '_text': 'Melee hero, the young prodigy with the amber eyes, who will not wait behind the lines: his fists strike with the magic of the Well. '
                   'Rushes through the enemies, strikes a hundred blows in one breath and falls from the sky. |n|nCan learn Ley Rush, Hundred Fists, '
                   'Spellfists and Fist of Eternity.'})


# --------------------------------------------------------------------------- upgrades
def _upgrades(recs):
    for nid, base, name, text, icons in (
            (MELEE, 'Rhme', 'Moonsteel Blades', 'melee attack damage of the Highborne', 'melee'),
            (RANGED, 'Rhra', 'Arcane Fletching', 'ranged attack damage of the Highborne', 'ranged'),
            (PLATE, 'Rhar', 'Moonguard Plate', 'armor of the Palace Guards, Spellbreakers, Riders and Champions',
             'armor'),
            (SILK, 'Rhla', 'Silkweave Armor', 'armor of the Archers, Wardens and dragons of the Highborne', 'silk')):
        names = [name, 'Improved ' + name, 'Advanced ' + name]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s' % n for n in names], 'gub1': ['Increases the %s.' % text] * 3,
            'greq': TIERS, 'gar1': [I('%s%d' % (icons, i)) for i in (1, 2, 3)],
            'gbpx': {MELEE: 0, RANGED: 1, PLATE: 2, SILK: 3}[nid], 'gbpy': 1})
    for nid, base, unit, key, x, icons, texts in (
            (SORC_TRAIN, 'Rhst', 'Sorceress', 'S', 0, ('rs_sor1', 'rs_sor2'),
             ('Sorceresses learn the Rune of Echo, and gain mana and hit points.',
              'Sorceresses learn the Rune of Return, and gain more mana and hit points.')),
            (ARC_TRAIN, 'Rhpt', 'Arcanist', 'A', 1, ('rs_arc1', 'rs_arc2'),
             ('Arcanists learn Dispel Magic, which turns magic into water for the Well, and gain mana and hit points.',
              'Arcanists learn the Dome of Eternity, and gain more mana and hit points.'))):
        names = ['%s Adept Training' % unit, '%s Master Training' % unit]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % key) for n in names], 'ghk1': [key, key],
            'gub1': list(texts), 'gar1': [I(i) for i in icons], 'gbpx': x, 'gbpy': 2, 'greq': ['', HALL3]})
    one = lambda nid, base, name, key, x, y, icon, text, req, f=None: upgrade(
        recs, nid, base, dict({'gnam': name, 'gtp1': 'Research %s [%s]' % (name, Y % key), 'ghk1': key, 'gub1': text,
                               'gar1': icon, 'gbpx': x, 'gbpy': y, 'greq': req, 'glvl': 1}, **(f or {})))
    one(BOWS, 'Rhri', 'Highborne Longbows', 'L', 1, 2, BTN % 'BTNImprovedBows',
        'Highborne Archers shoot 150 farther.', HALL2, {'gba1': 150.0})
    # in the places of Defend and Control Magic, which the Highborne no longer have
    one(KEEPERS, 'Rhde', 'Keepers of Eternity', 'K', 0, 2, I('sk_devotion'),
        'Palace Guards take half of the damage aimed at the Arcanists and Sorceresses within %d of them.' % KEEP_R, '')
    one(THIRST, 'Rhss', 'Thirst for Magic', 'T', 2, 1, BTN % 'BTNSpellSteal',
        'Spellbreakers drink %d mana with each blow (%d before), and deal as much more damage.' % (STEAL2, STEAL), HALL3)
    one(VIGOR, 'Rhan', 'Highborne Vigor', 'V', 0, 2, I('vigor'),
        "Nightsaber Riders, Queen's Champions and Arcane Wyrms gain 150 hit points.", HALL3)
    one(BREATH, 'Recb', 'Arcane Breath', 'B', 0, 2, I('sk_breath'),
        'Arcane Wyrms breathe raw arcane on buildings.', HALL3)
    one(CRYSTALS, 'Rhme', 'Starfire Crystals', 'R', 0, 2, I('rs_crystals'),
        'Crystal Bombards load crystals charged with starfire: 2 more damage dice (about 14 more damage).', '',
        {'gba1': 2.0, 'gmo1': 0.0, 'gef1': 'ratd'})
    one(EXPULSION, 'Rhfs', 'Arcane Expulsion', 'X', 1, 2, I('rs_expulsion'),
        "Arcane Constructs expel raw arcane with each blow: 40% of the damage strikes enemies within 200 of the "
        "target.", HALL3)


# --------------------------------------------------------------------------- the stock requirements
def _equivalents(u):
    """the stock researches the Highborne use need a Keep / Castle / Arcane Vault: their halls and Emporium count"""
    for sid, extra in (('hkee', [HALL2, HALL3]), ('hcas', [HALL3]), ('hvlt', [SHOP])):
        rec = u.get(sid)
        if rec is None:
            rec = u[sid] = {'base': sid, 'table': 0, 'mods': []}
            u['_order'].append(sid)
        have = {m[0]: m[2] for m in rec['mods']}
        cur = [x for x in (have.get('udep') or '').split(',') if x and x != '_']
        w3o.set_field(u, sid, 'udep', 3, ','.join(cur + [x for x in extra if x not in cur]))


# --------------------------------------------------------------------------- buffs
def _buffs(h):
    """the five grades of the Well's radiance, and the spring's"""
    w3o.new_object(h, SPRING_BUFF, 'BOae', [
        ('fnam', 3, 'Wellspring'), ('ftip', 3, 'Wellspring'), ('fart', 3, I('sk_spring')), ('ftat', 3, ''), ('fta0', 3, 'origin'),
        ('fube', 3, 'A spring of the Well is near: this unit moves and attacks %d%% faster and regains mana.' % SPRING_SHINE)])
    for bid, grade, name in zip(SHINE_BUFFS, GRADES, ('The Well is low', 'Radiance I', 'Radiance II', 'Radiance III', 'The Heart burns')):
        w3o.new_object(h, bid, 'BOae', [
            ('fnam', 3, name), ('ftip', 3, name), ('fart', 3, I('sk_font') if grade else BTN % 'BTNManaBurn'),
            ('fube', 3, 'The Well of Eternity shines on this unit: it moves and attacks %d%% faster.' % grade if grade else
             'The Well of Eternity is less than a third full: it gives this unit no radiance.'),
            ('ftat', 3, FX('concordance') if grade == GRADES[4] else ''), ('fta0', 3, 'origin')])


# --------------------------------------------------------------------------- apply
def apply(w3a_bytes, w3u_bytes, w3q_bytes, w3h_bytes):
    a = w3a.parse(w3a_bytes)
    u = w3o.parse(w3u_bytes)
    q = VD._parse(w3q_bytes, w3a)
    h = w3o.parse(w3h_bytes)
    _abilities(a)
    _units(u)
    _upgrades(q)
    _equivalents(u)
    _buffs(h)
    return w3a.write(a), w3o.write(u), w3a.write(q), w3o.write(h)


def files():
    return HA.files()
