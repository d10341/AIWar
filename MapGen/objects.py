"""Custom object data: war3map.w3t (items) and war3map.w3u (units), format version 1 (RoC/TFT 1.24).

file  = int version(1), table(original objects), table(custom objects)
table = int count, entries
entry = char[4] base id, char[4] new id (0 for originals), int mod count, mods
mod   = char[4] field id, int type (0 int, 1 real, 2 unreal, 3 string), value, int end marker (0)
"""
import os
import struct

# (new id, base item, name, ability list, gold, level, effect lines)
ITEMS = [
    ('I000', 'ratf', 'River Blade',               'AItx,AIsx',      1400, 7, ['+20 damage', '+15% attack speed']),
    ('I001', 'rde4', 'Aegis of the Two Kingdoms', 'AId8,AIl2',      1500, 7, ['+8 armor', '+300 hit points']),
    ('I002', 'rwiz', 'Tidecaller Staff',          'AIi6,AIrm,AIbm', 1300, 6, ['+6 intelligence', '+50% mana regeneration', '+250 mana']),
    ('I003', 'bspd', "Ferryman's Boots",          'AIms,AIa4,AIev', 1100, 6, ['+60 movement speed', '+4 agility', '15% chance to evade attacks']),
    ('I004', 'ckng', 'Crown of the Great River',  'AIx5,Arel,AIlf', 2000, 8, ['+5 to all attributes', '+2 hit points regenerated per second', '+150 hit points']),
    ('I005', 'ward', "Warlord's Banner",          'AIcd,AIad,AIs4', 1600, 7, ['Command aura: +10% damage to nearby allies', 'Devotion aura: +armor to nearby allies', '+4 strength']),
    ('I006', 'modt', 'Fang of the Deep',          'AIva,AItn',      2000, 8, ['Attacks heal the hero for 50% of damage dealt', '+10 damage']),
    ('I007', 'ofro', 'Frostfire Orb',             'AIob,AIcf',      1800, 7, ['Attacks slow the target (orb of frost)', 'Immolation burns nearby enemies']),
    ('I008', 'rhth', 'Heart of the Isle',         'AIl2,AIs6',      1500, 7, ['+300 hit points', '+6 strength']),
    ('I009', 'afac', "Ranger's Longbow",          'AIar,AIa6,AItk', 1500, 7, ['Trueshot aura: +ranged damage to nearby allies', '+6 agility', '+7 damage']),
    ('I00A', 'pmna', "Sage's Mantle",             'AIba,AIi6,AId3', 1500, 7, ['Brilliance aura: +mana regeneration to nearby allies', '+6 intelligence', '+3 armor']),
    ('I00B', 'ratc', 'Berserker Axe',             'AItc,AIs2,AIs3', 1300, 6, ['+12 damage', '+20% attack speed', '+3 strength']),
]
ITEM_IDS = [i[0] for i in ITEMS]

# stat items: part of the random item pools (pickRandom), so marketplaces and creeps offer them too
STAT_ITEMS = [
    ('I010', 'rst1', 'Bracer of Might',      'AIs4,AId1',      260, 2, ['+4 strength', '+1 armor']),
    ('I011', 'rag1', 'Swiftwind Band',       'AIa4,AId1',      260, 2, ['+4 agility', '+1 armor']),
    ('I012', 'rin1', "Scholar's Circlet",    'AIi4,AImb',      280, 2, ['+4 intelligence', '+150 mana']),
    ('I013', 'cnob', "Traveler's Pendant",   'AIx2,AIlz',      300, 2, ['+2 to all attributes', '+50 hit points']),
    ('I014', 'rat6', 'Iron Gauntlets',       'AItk,AIs3',      380, 3, ['+7 damage', '+3 strength']),
    ('I015', 'gcel', "Hunter's Gloves",      'AIsx,AIa3',      400, 3, ['+15% attack speed', '+3 agility']),
    ('I016', 'rde2', 'Guardian Plate',       'AId4,AIlf',      450, 3, ['+4 armor', '+150 hit points']),
    ('I017', 'penr', 'Mystic Robe',          'AIi6,AIrn',      420, 3, ['+6 intelligence', '+25% mana regeneration']),
    ('I018', 'bgst', 'Titan Belt',           'AIs6,AIl2',      650, 4, ['+6 strength', '+300 hit points']),
    ('I019', 'belv', 'Shadow Cloak',         'AIa6,AIev',      650, 4, ['+6 agility', '15% chance to evade attacks']),
    ('I01A', 'ciri', 'Archmage Hood',        'AIi6,AIbm,AIrm', 650, 4, ['+6 intelligence', '+250 mana', '+50% mana regeneration']),
    ('I01B', 'mcou', "Champion's Medal",     'AIx3,AItn',      750, 5, ['+3 to all attributes', '+10 damage']),
    ('I01C', 'hval', "Knight's Shield",      'AId5,AIl2,Arel', 800, 5, ['+5 armor', '+300 hit points', '+2 hit points regenerated per second']),
    ('I01D', 'hcun', 'Warlord Gauntlet',     'AItc,AIs2',      850, 5, ['+12 damage', '+20% attack speed']),
    ('I01E', 'rde3', 'Elder Talisman',       'AIx4,AIlf,AImb', 900, 6, ['+4 to all attributes', '+150 hit points', '+150 mana']),
    ('I01F', 'rlif', 'Dragonscale Mail',     'AId7,AIs6,AIl2', 1000, 6, ['+7 armor', '+6 strength', '+300 hit points']),
]

# (base, name, abilities, gold, level, effect lines, active?)  ids I020.. are assigned in order
_MORE = [
    # --- support: auras
    ('lhst', 'Banner of Devotion',   'AIad,AId2',      500, 4, ['Devotion aura: +armor to nearby allies', '+2 armor'], False),
    ('ward', 'River War Drums',      'AIcd,AIs3',      600, 5, ['Command aura: +10% damage to nearby allies', '+3 strength'], False),
    ('kpin', 'Pipe of Clarity',      'AIba,AIi4',      650, 5, ['Brilliance aura: +mana regeneration to nearby allies', '+4 intelligence'], False),
    ('sbch', 'Bloodhowl Chimes',     'AIav,AIa3',      600, 5, ['Vampiric aura: nearby melee allies drain life', '+3 agility'], False),
    ('afac', 'Hawkeye Flute',        'AIar,AIa4',      600, 5, ['Trueshot aura: +ranged damage to nearby allies', '+4 agility'], False),
    ('ajen', 'Drum of Endurance',    'AIae,AIs4',      650, 5, ['Endurance aura: +attack and movement speed to nearby allies', '+4 strength'], False),
    ('lgdh', 'Horn of the Damned',   'AIau,AIx2',      700, 5, ['Unholy aura: +movement speed and life regeneration to nearby allies', '+2 to all attributes'], False),
    ('penr', 'Oracle Lantern',       'AIsi,AIi3',      400, 3, ['+500 sight range', '+3 intelligence'], False),
    # --- orbs: attack effects + stats
    ('ofir', 'Orb of Embers',        'AIfb,AIs3',      450, 4, ['Attacks deal bonus fire damage in an area', '+3 strength'], False),
    ('ocor', 'Orb of Rot',           'AIcb,AIa3',      500, 4, ['Attacks reduce the target armor', '+3 agility'], False),
    ('oli2', 'Storm Orb',            'AIll,AIi3',      550, 4, ['Attacks may purge the target with lightning', '+3 intelligence'], False),
    ('oven', 'Viper Orb',            'AIpb,Apo2,AIa4', 550, 4, ['Attacks poison the target', '+4 agility'], False),
    ('odef', 'Night Orb',            'AIdf,AIs4',      700, 5, ['Attacks raise dark minions from slain enemies', '+4 strength'], False),
    ('ofro', 'Glacier Orb',          'AIob,AIi4',      750, 6, ['Attacks slow the target', '+4 intelligence'], False),
    ('ofro', 'Orb of Hexes',         'AIsb,AIx2',      600, 5, ['Attacks slow the target (orb of spells)', '+2 to all attributes'], False),
    ('odef', 'Frozen Heart Orb',     'A00C,AId3',      800, 6, ['Attacks have a 20% chance to freeze the target: 1.5 s '
                                                                '(heroes 1 s), +25 damage', '+3 armor'], False),
    ('rat9', 'Venomfang Ring',       'AIsz,AIt6',      450, 4, ['Attacks slow and poison the target', '+6 damage'], False),
    # --- active / buff items (reusable, with cooldown)
    ('desc', 'Shadowstep Dagger',    'AIbk,AIa3',      900, 6, ['Use: blink a short distance (30 s cooldown)', '+3 agility'], True),
    ('ssil', 'Rod of Silence',       'AIse,AIi4',      700, 5, ['Use: silence enemies in an area (20 s cooldown)', '+4 intelligence'], True),
    ('rde3', 'Divine Bulwark',       'AIdv,AId3',     1000, 6, ['Use: become invulnerable for a short time (60 s cooldown)', '+3 armor'], True),
    ('ratc', 'Berserker Totem',      'AIxk,AIt6',      650, 5, ['Use: +attack speed, takes more damage (30 s cooldown)', '+6 damage'], True),
    ('spsh', 'Spellward Amulet',     'ANss,AIlz',      700, 6, ['Blocks one enemy spell every 40 seconds', '+50 hit points'], False),
    ('rde2', 'Null Talisman',        'AIxs,AId2',      600, 5, ['Use: anti-magic shield on a target (30 s cooldown)', '+2 armor'], True),
    ('rwiz', 'Stormcaller Bracelet', 'AIls,AIi3',      450, 4, ['Use: lightning shield on a unit (10 s cooldown)', '+3 intelligence'], True),
    ('sneg', 'Staff of Purity',      'AIds,AIi3',      450, 4, ['Use: dispel magic in an area (short cooldown)', '+3 intelligence'], True),
    ('bspd', 'Wind Runner Boots',    'AIsa,AIa3',      700, 5, ['Use: speed up nearby allies (60 s cooldown)', '+3 agility'], True),
    ('stel', 'Rune of Recall',       'AImt,AIx1',      400, 3, ['Use: teleport to an allied building (90 s cooldown)', '+1 to all attributes'], True),
    ('crys', 'Eye of Vigilance',     'AIta,AIi3',      450, 4, ['Use: reveal an area and invisible units (60 s cooldown)', '+3 intelligence'], True),
    ('rnec', 'Lich Phylactery',      'AIrd,AIi4',      650, 5, ['Use: raise skeletons from corpses (22 s cooldown)', '+4 intelligence'], True),
    ('fgsk', 'Troll Warhorn',        'AIsh,AIa3',      700, 5, ['Use: summon two troll headhunters (60 s cooldown)', '+3 agility'], True),
    # --- defensive / misc passives
    ('brac', 'Runed Gauntlets',      'AIsr,AIs4',      550, 5, ['-33% damage taken from spells', '+4 strength'], False),
    ('clfm', 'Cloak of Embers',      'AIcf,AId2',      600, 5, ['Immolation burns nearby enemies', '+2 armor'], False),
    ('ram3', 'Ring of the Archmage', 'AIx3,AImb',      700, 5, ['+3 to all attributes', '+150 mana'], False),
    ('clsd', 'Shadowmeld Mantle',    'Ashm,AIa4',      450, 4, ['Shadowmeld: invisible while standing still at night', '+4 agility'], False),
]
STAT_ITEMS = [t + (False,) for t in STAT_ITEMS]
for n, (base, name, abil, gold, lvl, lines, active) in enumerate(_MORE):
    STAT_ITEMS.append(('I%03X' % (0x20 + n), base, name, abil, gold, lvl, lines, active))

# second wave: 50 more marketplace items (recovery, regeneration, summons, attack speed, movement, fun), ids I100-I149
_MORE2 = [
    # recovery
    ('rlif', 'Ring of Mending',        'A030,AId1',  450, 3, ['+4 hit points regenerated per second', '+1 armor'], False),
    ('rlif', 'Band of Vigor',          'A031,AIlz',  850, 4, ['+8 hit points regenerated per second', '+50 hit points'], False),
    ('penr', 'Amulet of Clarity',      'A032,AIi3',  700, 4, ['+100% mana regeneration', '+3 intelligence'], False),
    ('whwd', 'Healing Totem',          'A033,AIx1',  750, 5, ['Use: healing ward for 30 s (60 s cooldown)', '+1 to all attributes'], True),
    ('pghe', 'Flask of Mending',       'A034,AIs3',  600, 4, ['Use: heal 400 hit points (25 s cooldown)', '+3 strength'], True),
    ('pres', 'Chalice of Restoration', 'A035,AIi3',  650, 4, ['Use: restore 300 hit points and 150 mana (35 s cooldown)', '+3 intelligence'], True),
    ('rat9', 'Bloodthirst Fang',       'A036,AItk',  900, 5, ['Attacks heal the hero for 15% of the damage dealt', '+7 damage'], False),
    ('shea', 'Healer Horn',            'A037,AIx1',  700, 5, ['Use: heal nearby allies for 250 (30 s cooldown)', '+1 to all attributes'], True),
    ('rhth', 'Troll Blood Mask',       'A038,AIs3', 1100, 6, ['+12 hit points regenerated per second', '+3 strength'], False),
    ('rwiz', 'Sage Stone',             'A039,AImb',  650, 4, ['+75% mana regeneration', '+150 mana'], False),
    # regeneration speed
    ('rlif', 'Mossy Ring',             'A03A,A03B',  500, 3, ['+3 hit points regenerated per second', '+30% mana regeneration'], False),
    ('rlif', 'Spring Water Charm',     'A03C,AId1',  650, 4, ['+6 hit points regenerated per second', '+1 armor'], False),
    ('penr', 'Twin Font Pendant',      'A03D,A03E',  950, 5, ['+5 hit points regenerated per second', '+60% mana regeneration'], False),
    ('rwiz', 'Wellspring Mask',        'A032,A03C', 1200, 6, ['+100% mana regeneration', '+6 hit points regenerated per second'], False),
    ('rlif', 'Lesser Ring of Life',    'A03A,AIlz',  300, 2, ['+3 hit points regenerated per second', '+50 hit points'], False),
    # summons
    ('fgsk', 'Bone Dice',              'A040,AIi3',  400, 3, ['Use: raise 2 skeleton warriors for 40 s (60 s cooldown)', '+3 intelligence'], True),
    ('totw', 'Wolf Whistle',           'A041,AIa3',  500, 4, ['Use: call 2 timber wolves for 45 s (60 s cooldown)', '+3 agility'], True),
    ('fgrg', 'Golem Core',             'A042,AIs3',  800, 5, ['Use: wake a rock golem for 60 s (90 s cooldown)', '+3 strength'], True),
    ('fgfh', 'Fel Leash',              'A043,AIa3',  650, 5, ['Use: summon a fel hound for 60 s (70 s cooldown)', '+3 agility'], True),
    ('sror', 'Spider Sac',             'A044,AIx1',  450, 3, ['Use: hatch 4 spiders for 40 s (60 s cooldown)', '+1 to all attributes'], True),
    ('ches', 'Murloc Bag',             'A045,AIx1',  350, 3, ['Use: release 3 murlocs for 45 s (45 s cooldown)', '+1 to all attributes'], True),
    ('wild', 'Treant Seed',            'A046,AIi3',  500, 4, ['Use: grow 2 treants for 40 s (50 s cooldown)', '+3 intelligence'], True),
    ('fgrd', 'Whelp Egg',              'A047,AIa3',  700, 5, ['Use: hatch 2 black dragon whelps for 40 s (70 s cooldown)', '+3 agility'], True),
    ('rnec', 'Soul Lantern',           'A048,AIi4',  600, 5, ['Use: raise skeletons from nearby corpses (30 s cooldown)', '+4 intelligence'], True),
    # attack speed
    ('gcel', 'Quickdraw Gloves',       'A050',       450, 3, ['+25% attack speed'], False),
    ('gcel', 'Frenzy Band',            'A051,AIa3',  800, 5, ['+35% attack speed', '+3 agility'], False),
    ('ratc', 'Lightning Gauntlets',    'A050,AItk',  900, 5, ['+25% attack speed', '+7 damage'], False),
    ('gcel', 'Hasted Bracers',         'A052,AIa3',  300, 2, ['+10% attack speed', '+3 agility'], False),
    ('belv', 'Cyclone Charm',          'A051,AIa4', 1000, 6, ['+35% attack speed', '+4 agility'], False),
    ('ratf', 'Berserker Ring',         'A053',      1200, 6, ['+50% attack speed'], False),
    # movement
    ('bspd', 'Light Sandals',          'A060',       200, 1, ['+30 movement speed'], False),
    ('bspd', 'Courier Boots',          'A061,AId2',  450, 3, ['+45 movement speed', '+2 armor'], False),
    ('bspd', 'Windwalker Boots',       'A062,AIa3',  800, 5, ['+75 movement speed', '+3 agility'], False),
    ('pspd', 'Sprint Charm',           'A063,AIa3',  400, 3, ['Use: +50% movement speed for 8 s (30 s cooldown)', '+3 agility'], True),
    ('shas', 'Rally Horn',             'A064,AIx1',  700, 4, ['Use: nearby allies run faster for 8 s (45 s cooldown)', '+1 to all attributes'], True),
    # fun
    ('mcri', 'Party Sheep Bell',       'A070',       150, 1, ['Use: four party sheep follow you for 30 s (30 s cooldown)', 'Utterly useless. Very important.'], True),
    ('ches', 'Chicken Coop',           'A071',       150, 1, ['Use: release six chickens for 30 s (30 s cooldown)', 'They will not fight for you.'], True),
    ('will', 'Mirror of Vanity',       'A072',       350, 2, ['Use: two handsome copies of the hero for 30 s (20 s cooldown)', 'The copies deal no damage at all.'], True),
    ('clsd', 'Lurker Cloak',           'Ashm,AIsi',  300, 2, ['Shadowmeld: hide while standing still at night', '+500 sight range'], False),
    ('gemt', 'Owl Feather',            'A073',       400, 3, ['+1200 sight range'], False),
    ('pinv', 'Vanishing Cloak',        'A074,AIa3',  800, 5, ['Use: invisible for 20 s (60 s cooldown)', '+3 agility'], True),
    ('stwp', 'Recall Rune',            'A075',       600, 4, ['Use: teleport to a friendly town hall (120 s cooldown)'], True),
    ('wcyc', 'Bottled Tornado',        'A076',       500, 4, ['Use: lift an enemy into a cyclone (30 s cooldown)'], True),
    ('fgun', 'Flare Pistol',           'A077',       250, 2, ['Use: reveal an area of the map (20 s cooldown)'], True),
    ('lure', 'Monster Lure Bell',      'A078',       200, 2, ['Use: place a lure that pulls nearby creeps (60 s cooldown)'], True),
    ('tsct', 'Tower Kit',              'A079',       300, 3, ['Use: build a scout tower (90 s cooldown)'], True),
    ('mcri', 'Critter Box',            'A07A',       100, 1, ['Use: a clockwork critter scouts for you (30 s cooldown)'], True),
    ('dust', 'Dust Pouch',             'A07B',       300, 3, ['Use: reveal invisible units nearby (30 s cooldown)'], True),
    # misc
    ('rhth', 'Giant Blood Vial',       'A080,AIs3',  900, 5, ['+500 hit points', '+3 strength'], False),
    ('brac', 'Runic Gauntlet',         'AIsr,AIsx',  800, 5, ['-33% damage taken from spells', '+15% attack speed'], False),
]
for n, (base, name, abil, gold, lvl, lines, active) in enumerate(_MORE2):
    STAT_ITEMS.append(('I1%02d' % n, base, name, abil, gold, lvl, lines, active))
STAT_IDS = [i[0] for i in STAT_ITEMS]

# marketplace layout: 10 shop buttons, 10 interchangeable items per button (no two items of a market share a button)
MARKET_SLOTS = 10
_order = list(range(len(STAT_ITEMS)))
import random as _random
_random.Random(7).shuffle(_order)
MARKET_SLOT_OF = {STAT_ITEMS[i][0]: rank % MARKET_SLOTS for rank, i in enumerate(_order)}
MARKET_POOL = [[iid for iid in STAT_IDS if MARKET_SLOT_OF[iid] == s] for s in range(MARKET_SLOTS)]

# experience tomes (2026-12-05 user: 'high chance, several kinds: 100, 1000 and 10000 experience'): each has its own
# marketplace button; whenever that button is restocked it holds the tome with PCT percent chance, else a stat item
# (id, ability, experience, gold, button 0-9, chance %, name)
XP_TOMES = [
    ('I1X1', 'A081', 100,    75,   7, 60, 'Tome of Experience'),
    ('I1X2', 'A082', 1000,   500,  8, 40, 'Greater Tome of Experience'),
    ('I1X3', 'A083', 10000,  3000, 9, 20, 'Ancient Tome of Experience'),
]
XP_IDS = [t[0] for t in XP_TOMES]

ARMORY_ID = 'n000'
ARMORY_BASE = 'ngme'
ARMORY_NAME = 'River Armory'


# relics: very strong, expensive, rarely offered in the two extra marketplace buttons (slots 10 and 11)
# (id, base, name, abilities (max 4), gold, lumber, effect lines, active?)
SUPER_ITEMS = [
    ('I050', 'ckng', 'Crown of the Titan King',  'AIx5,AIx4,AIl2',      4500,  600, ['+9 to all attributes', '+300 hit points'], False),
    ('I051', 'ratf', 'Godslayer Blade',          'AItx,AItf,AIs2,AIsx', 5000,  800, ['+35 damage', '+35% attack speed'], False),
    ('I052', 'rde4', 'Aegis of Immortality',     'AId0,AId8,AIl2,AIdv', 5000,  800, ['+18 armor', '+300 hit points', 'Use: divine shield, invulnerable (60 s cooldown)'], True),
    ('I053', 'ciri', 'Archon Staff',             'AIi6,AIi4,AIx5,AIbm', 4500,  600, ['+15 intelligence', '+5 strength and agility', '+250 mana'], False),
    ('I054', 'odef', 'Doombringer',              'AIdf,AItx,AIx4',      4800,  700, ['Attacks raise dark minions from slain enemies', '+20 damage', '+4 to all attributes'], False),
    ('I055', 'desc', 'Wings of the Storm',       'AIbk,AIaz,AIms,AIev', 5000,  700, ['Use: blink (30 s cooldown)', '+10 agility', '+60 movement speed', '15% evasion'], True),
    ('I056', 'lgdh', 'Horn of the Endless Legion', 'AIau,AIcd,AIad,AIae', 6000, 1000, ['Four auras for all nearby allies:', 'Unholy, Command, Devotion and Endurance'], False),
    ('I057', 'rhth', 'Dragonheart',              'AIl2,AIlf,AIl1,AId5', 4500,  600, ['+650 hit points', '+5 armor'], False),
    ('I058', 'infs', 'Infernal Scepter',         'AIin,AIi6,AIx3',      6000, 1000, ['Use: call down an Infernal (cooldown)', '+6 intelligence', '+3 to all attributes'], True),
    ('I059', 'spsh', 'Cloak of the Void',        'AIxs,ANss,AIsr,AId5', 4500,  600, ['Blocks a spell every 40 s, -33% spell damage', 'Use: anti-magic shield (30 s cooldown)', '+5 armor'], True),
]
SUPER_IDS = [i[0] for i in SUPER_ITEMS]

# second wave of relics (summons, recovery, one huge stat)
SUPER_ITEMS += [
    ('I150', 'fgsk', 'Tome of the Undying Legion', 'A010,AIi6,AIl2', 4800,  700, ['Use: raise 8 skeleton warriors for 60 s (45 s cooldown)', '+6 intelligence', '+300 hit points'], True),
    ('I151', 'fgrd', 'Horn of the Drake Lords',    'A011,AIx3,AId3', 5000,  800, ['Use: call 2 red drakes for 75 s (75 s cooldown)', '+3 to all attributes', '+3 armor'], True),
    ('I152', 'fgdg', 'Doom Gate Shard',            'A012,AIx4,AIl2', 5500,  900, ['Use: open a doom gate - a Doom Guard fights for 90 s (120 s cooldown)', '+4 to all attributes', '+300 hit points'], True),
    ('I153', 'wild', 'Ursa Warband Totem',         'A013,AIs6,AIl2', 5000,  800, ['Use: 3 ursa warriors join you for 75 s (75 s cooldown)', '+6 strength', '+300 hit points'], True),
    ('I154', 'rhth', 'Phoenix Heart',              'A014,A015,AIl2', 5000,  800, ['+40 hit points regenerated per second', 'Use: heal 1500 hit points (25 s cooldown)', '+300 hit points'], True),
    ('I155', 'pres', 'Font of Eternity',           'A016,AIrm,AIbm', 4800,  700, ['Use: restore 1200 hit points and 600 mana (30 s cooldown)', '+50% mana regeneration', '+250 mana'], True),
    ('I156', 'whwd', 'Lifebinder Totem',           'A018,A031,AId5', 4800,  700, ['Use: heal all nearby allies for 600 (30 s cooldown)', '+8 hit points regenerated per second', '+5 armor'], True),
    ('I157', 'rhth', 'Heart of the Titan',         'A019',           5000,  800, ['+2000 hit points'], False),
    ('I158', 'ratf', 'Wraithblade',                'A01A',           5500,  900, ['+80 damage'], False),
    ('I159', 'ciri', 'Mantle of a Thousand Minds', 'A01B',           5000,  800, ['+60 intelligence'], False),
]
# third wave: transformation relics (avatars.py; same mechanism as the Heart of Dimensius, 1/5 of a Vault Titan)
SUPER_ITEMS += [
    ('I15A', 'rhth', 'Heart of the Migdol Golem', 'A009,AIl2,AId5', 6000, 1000,
     ['Use: summon a Migdol Golem for 60 s - 7000 hit points, 149-170 damage, 12 armor (10 min cooldown)',
      'The golem casts Boulder Toss, Seismic Slam, Crushing Blows and Fissure', '+300 hit points', '+5 armor'], True),
    ('I15B', 'ofir', 'Core of Ragnaros', 'A00A,AIx3,AIl2', 6000, 1000,
     ['Use: summon Ragnaros the Firelord for 60 s - 7000 hit points, 149-170 damage, 12 armor, hurls fire (10 min cooldown)',
      'Ragnaros casts Wrath of Ragnaros, Lava Wave, Molten Aura and Fury of the Firelord', '+3 to all attributes',
      '+300 hit points'], True),
]
# 2026-12-03, user: every relic at half price (the gold and lumber in the three tables above are the old prices)
SUPER_ITEMS = [(t[0], t[1], t[2], t[3], t[4] // 2, t[5] // 2) + tuple(t[6:]) for t in SUPER_ITEMS]
SUPER_ICONS = {'I15A': 'ReplaceableTextures\\CommandButtons\\BTNRockGolem.blp',
               'I15B': 'ReplaceableTextures\\CommandButtons\\BTNHeroAvatarOfFlame.blp'}
SUPER_IDS = [i[0] for i in SUPER_ITEMS]
SUPER_POOL = [SUPER_IDS[0::2], SUPER_IDS[1::2]]       # button 10 -> (2,2), button 11 -> (3,2); 11 relics each
SUPER_PER = len(SUPER_POOL[0])
SUMMON_RELICS = ['I150', 'I151', 'I152', 'I153']        # favoured by the relic draw (the Infernal Scepter stays rare)

# divine items: only from the Ancient Vaults; each shows a special effect on its bearer (see script_gen)
# (id, base, name, ability, effect lines, active?)
DIVINE_ITEMS = [
    ('I160', 'pmna', 'Fount of the Eternal',  'A003', ['Mana regeneration x100 - practically endless mana',
                                                    'No cooldowns: every spell of the bearer is ready again right after the cast (item abilities keep theirs)'], False),
    ('I161', 'ckng', 'Crown of the Ascended', 'A000', ['+200 to all attributes'], False),
    ('I162', 'ratf', 'Tempest Blades',        'A001', ['+500% attack speed'], False),
    ('I163', 'rde4', 'Bulwark of the Gods',   'A002', ['+200 armor'], False),
    ('I164', 'dsum', 'Heart of Dimensius',    'A004', ['Use: summon Dimensius for 60 s - a ranged colossus with three times the might of a Vault Titan (15 min cooldown)',
                                                                   'Dimensius casts Dark Matter, Gravity Collapse, Consume and Stellar Collapse'], True),
    ('I165', 'ward', 'Eternal Warbanner',     'A6D1', ['Aura over the whole map: every unit of yours and of your allies deals double damage (+100% base damage)',
                                                    'and has triple armor (+5 armor if its armor is 0 or less)',
                                                    'Affected units show the Eternal Warbanner buff'], False),
]
DIVINE_IDS = [i[0] for i in DIVINE_ITEMS]


# ---------------------------------------------------------------- ancient vaults (guarded treasure chests)
VAULT_CHEST = 'n001'
VAULT_KEY = 'I060'
# (new id, base unit, name, hit points, base damage, armor, model scale)
VAULT_GUARDS = [
    ('n002', 'nggr', 'Vault Titan', 14000, 240, 18, 1.7),
    ('n003', 'nbwm', 'Vault Wyrm', 9000, 170, 12, 1.35),
    ('n004', 'nsgg', 'Vault Warden', 5000, 110, 12, 1.25),
]
VAULT_SQUAD = ['n002', 'n003', 'n004', 'n004']          # one vault's guards

# ---------------------------------------------------------------- Dimensius (Heart of Dimensius avatar)
# "Dimensius Classic" by Missing Shadowsong & Bad man (Hive Workshop), downloaded by the user.  Imported as-is when the
# folder exists; otherwise the avatar keeps the Eredar model of its base unit.
DIMENSIUS_DIR = os.environ.get('MAPGEN_DIMENSIUS', r'E:\War3\Model\Dimensius Classic\Dimensius Classic')
DIMENSIUS_UNIT = 'n005'
DIMENSIUS_MODEL = 'war3mapImported\\Dimensius.mdx'
DIMENSIUS_ICON = 'ReplaceableTextures\\CommandButtons\\BTNDimensius.blp'
# archive path -> file in DIMENSIUS_DIR  (the model looks for its two textures at the archive root)
DIMENSIUS_FILES = {
    DIMENSIUS_MODEL: 'Dimensius.mdx',
    'DMXS 512.blp': 'DMXS 512.blp',
    'Xingpanliudong.blp': 'Xingpanliudong.blp',
    DIMENSIUS_ICON: os.path.join('assets', 'Dimensius the All-Devouring', 'BTNBOSSDimensius.blp'),
    'ReplaceableTextures\\CommandButtonsDisabled\\DISBTNDimensius.blp':
        os.path.join('assets', 'Dimensius the All-Devouring', 'DISBTNBOSSDimensius.blp'),
}


def dimensius_files():
    """{archive path: bytes} of the Dimensius import, or {} when the model folder is missing"""
    out = {}
    for arc, rel in DIMENSIUS_FILES.items():
        p = os.path.join(DIMENSIUS_DIR, rel)
        if not os.path.isfile(p):
            return {}
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    if out[DIMENSIUS_MODEL][:4] != b'MDLX':
        return {}
    return out


def imp_bytes(paths):
    """war3map.imp (World Editor import list, version 1): 13 = custom path"""
    out = struct.pack('<ii', 1, len(paths))
    for p in paths:
        out += b'\x0d' + p.encode('latin1') + b'\0'
    return out


def dimensius_unit(have_model):
    # twice a Vault Titan: 28000 hp, 480 base damage, 36 armor; ranged (600 -> 700) splash, chaos
    # 2026-12-05 (user): a summon now, 1.5 x the old stats -> 3 x a Vault Titan: 42000 hp, 720 damage, 54 armor
    hp, dmg, armor = [3 * v for v in VAULT_GUARDS[0][3:6]]
    mods = [
        ('unam', 3, 'Dimensius'),
        ('utip', 3, 'Dimensius'),
        ('ides', 3, 'Dimensius the All-Devouring.'),
        ('uhpm', 0, hp), ('ua1b', 0, dmg), ('ua1s', 0, 8), ('udef', 0, armor), ('ua1c', 2, 1.35),
        ('ua1r', 0, 700), ('uacq', 2, 800.0), ('ua1w', 3, 'msplash'), ('ua1t', 3, 'chaos'),
        ('ua1m', 3, 'Abilities\\Weapons\\VoidWalkerMissile\\VoidWalkerMissile.mdl'), ('ua1z', 0, 1100),
        ('uhpr', 2, 15.0), ('umvs', 0, 320), ('ufoo', 0, 0), ('ucol', 2, 48.0),
        ('uabi', 3, 'ACmi,A005,A006,A007,A008'),          # spell immunity + Dark Matter, Gravity Collapse, Consume, Stellar Collapse
        ('umpm', 0, 600), ('umpi', 0, 600), ('umpr', 2, 3.0),
        ('usca', 1, 1.6), ('ussc', 1, 3.5),
    ]
    if have_model:
        mods += [('umdl', 3, DIMENSIUS_MODEL[:-4] + '.mdl'), ('uico', 3, DIMENSIUS_ICON)]
    return ('nerd', DIMENSIUS_UNIT, mods)


def vault_units():
    out = [('ncop', VAULT_CHEST, [
        ('unam', 3, 'Ancient Vault'),
        ('umdl', 3, 'Objects\\InventoryItems\\TreasureChest\\treasurechest.mdl'),
        ('usca', 1, 2.6),
        ('utip', 3, 'Ancient Vault'),
        ('ides', 3, 'Sealed treasure. Slay its guardians, then bring the Vault Key here.'),
    ])]
    for (nid, base, name, hp, dmg, armor, scale) in VAULT_GUARDS:
        out.append((base, nid, [
            ('unam', 3, name), ('uhpm', 0, hp), ('ua1b', 0, dmg), ('udef', 0, armor), ('usca', 1, scale),
            ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
        ]))
    return out


def seal_items():
    """the Seal of the Jailer: dropped by the Shadow of Zovaal, unseals the sealed Zovaal (zovaal.py)"""
    return [('ankh', 'I0ZS', [
        ('unam', 3, '|cff9370dbSeal of the Jailer|r'),
        ('utip', 3, '|cff9370dbSeal of the Jailer|r'),
        ('utub', 3, 'Use: break the seal - Zovaal returns to his true form with 3.5 times his attributes and new '
                    'death spells. Only the sealed Zovaal can carry it.'),
        ('ides', 3, 'Breaks the seal on Zovaal.'),
        ('iabi', 3, 'A00B'), ('iico', 3, 'ReplaceableTextures\\CommandButtons\\BTNSoulGem.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
        ('iusa', 0, 1), ('iuse', 0, 1), ('iper', 0, 1), ('icid', 3, 'A00B'),
    ]),
        # the Voidflame Ember: dropped when the 10 void creatures that besiege Xal'atath at level 10 are dead
        ('ofir', 'I0VF', [
        ('unam', 3, '|cffcc66ffVoidflame Ember|r'),
        ('utip', 3, '|cffcc66ffVoidflame Ember|r'),
        ('utub', 3, '+4 to all attributes|nAttacks splash violet flame on enemies around the target (+12 damage, '
                    'radius 200) and burn them for 12 damage per second for 3 seconds|nXal\'atath only: unlocks '
                    'Voidflame Ascension.'),
        ('ides', 3, 'The ember of the Voidflame.'),
        ('iabi', 3, 'A2V5,AIx4'), ('iico', 3, 'ReplaceableTextures\\CommandButtons\\BTNOrbOfDarkness.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0),
    ])]


def vault_items():
    return [('kygh', VAULT_KEY, [
        ('unam', 3, 'Vault Key'),
        ('utip', 3, '|cffffcc00Vault Key|r'),
        ('utub', 3, 'Opens an Ancient Vault: bring the hero that carries it next to a vault whose guardians are dead.'),
        ('ides', 3, 'Opens an Ancient Vault.'),
        ('iprn', 0, 0), ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 1), ('iper', 0, 0), ('iusa', 0, 0),
    ])]


def _mod(fid, typ, val, end=bytes(4)):
    out = fid.encode('ascii') + struct.pack('<i', typ)
    if typ == 0:
        out += struct.pack('<i', int(val))
    elif typ in (1, 2):
        out += struct.pack('<f', float(val))
    else:
        out += val.encode('latin1') + b'\0'
    return out + end


def _table(entries):
    out = struct.pack('<i', len(entries))
    for base, new, mods in entries:
        out += base.encode('ascii') + (new.encode('ascii') if new else b'\0\0\0\0') + struct.pack('<i', len(mods))
        for m in mods:
            out += _mod(*m, end=(new or base).encode('ascii'))
    return out


def _cooldown_group(abil):
    for a in abil.split(','):
        if a.startswith('A0'):
            return [('icid', 3, a)]
    return []


def w3t_bytes(have_model=False, override=None):
    """override: {item id: {field: (type, value)}} replaces/adds fields (the test sandbox: instant stock, own buttons)"""
    custom = []
    for n, rec in enumerate([t + (False,) for t in ITEMS] + STAT_ITEMS):
        iid, base, name, abil, gold, lvl, lines, active = rec
        legendary = n < len(ITEMS)
        if legendary:
            bx, by = n % 4, (n // 4) % 3
        else:
            slot = MARKET_SLOT_OF[iid]
            bx, by = slot % 4, slot // 4
        body = '|n'.join(lines)
        mods = [
            ('unam', 3, name),
            ('utip', 3, 'Purchase |cffffcc00%s|r' % name),
            ('utub', 3, body + ('|n|cff99ccffForged on the Great River.|r' if legendary else '|n|cffaaaaaaSold at marketplaces.|r')),
            ('ides', 3, body),
            ('iabi', 3, abil),
            ('igol', 0, gold),
            ('ilum', 0, 0),
            ('ilev', 0, lvl),
            ('iprn', 0, 0 if legendary else 1),   # stat items join the random pools (marketplace restock, drops)
            ('icla', 3, 'Artifact' if (legendary and lvl >= 7) else 'Permanent'),
            ('isel', 0, 1),
            ('ipaw', 0, 1),
            ('isto', 0, 1),
            ('istr', 0, 90),
            ('isst', 0, 60 if legendary else 0),
            ('ubpx', 0, bx),
            ('ubpy', 0, by),
            ('iusa', 0, 1 if active else 0),     # active items: reusable, never used up
            ('iuse', 0, 0),
            ('iper', 0, 0),
        ] + (_cooldown_group(abil) if active else [])
        custom.append((base, iid, mods))
    for n, (iid, base, name, abil, gold, lumber, lines, active) in enumerate(SUPER_ITEMS):
        body = '|n'.join(lines)
        mods = [
            ('unam', 3, '|cffff8000' + name + '|r'),
            ('utip', 3, 'Purchase |cffff8000%s|r |cffff4040(Relic)|r' % name),
            ('utub', 3, body + '|n|cffff8000A relic of the Great River - rarely offered at marketplaces.|r'),
            ('ides', 3, body),
            ('iabi', 3, abil),
            ('igol', 0, gold),
            ('ilum', 0, lumber),
            ('ilev', 0, 8),
            ('iprn', 0, 0),
            ('icla', 3, 'Artifact'),
            ('isel', 0, 1),
            ('ipaw', 0, 1),
            ('isto', 0, 1),
            ('istr', 0, 90),
            ('isst', 0, 0),
            ('ubpx', 0, 2 + (0 if iid in SUPER_POOL[0] else 1)),
            ('ubpy', 0, 2),
            ('iusa', 0, 1 if active else 0),
            ('iuse', 0, 0),
            ('iper', 0, 0),
        ] + (_cooldown_group(abil) if active else []) + ([('iico', 3, SUPER_ICONS[iid])] if iid in SUPER_ICONS else [])
        custom.append((base, iid, mods))
    for (iid, base, name, abil, lines, active) in DIVINE_ITEMS:
        body = '|n'.join(lines)
        custom.append((base, iid, [
            ('unam', 3, '|cffffd700' + name + '|r'),
            ('utip', 3, '|cffffd700%s|r |cffffd700(Divine)|r' % name),
            ('utub', 3, body + '|n|cffffd700A divine treasure from an Ancient Vault.|r'),
            ('ides', 3, body),
            ('iabi', 3, abil),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 8), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 1 if active else 0), ('iuse', 0, 0), ('iper', 0, 0),
        ] + (_cooldown_group(abil) if active else [])
          + ([('iico', 3, DIMENSIUS_ICON)] if (have_model and abil == 'A004') else [])))
    for (iid, abil, xp, gold, slot, pct, name) in XP_TOMES:
        body = 'Gives the hero who picks it up %d experience.' % xp
        custom.append(('texp', iid, [
            ('unam', 3, '|cff80ff80' + name + '|r'), ('utip', 3, 'Purchase |cff80ff80%s|r (%d experience)' % (name, xp)),
            ('utub', 3, body + '|n|cffaaaaaaOften sold at marketplaces.|r'), ('ides', 3, body),
            ('iabi', 3, abil), ('igol', 0, gold), ('ilum', 0, 0), ('ilev', 0, 1), ('iprn', 0, 0),
            ('icla', 3, 'PowerUp'), ('isel', 0, 1), ('isto', 0, 1), ('istr', 0, 90), ('isst', 0, 0),
            ('ubpx', 0, slot % 4), ('ubpy', 0, slot // 4)]))
    import azshara
    import nazgrim
    import anya
    custom += anya.w3t_entries()               # the Great Hunt's trophies (Fang, Silk, Feather)
    custom += nazgrim.w3t_entries()            # Thrall's loot (Marks of the Kor'kron, Dra'gora)
    import zarahshar
    custom += zarahshar.w3t_entries()          # Denathrius' loot (Sinstones of Revendreth, Remornia)
    custom += azshara.w3t_entries()            # Lady Malande's loot (Shards of Eternity, Crown of Zin-Azshari)
    import tyrande
    custom += tyrande.w3t_entries()            # Queen Azshara's trial (Azshara's Font of Power)
    import ragnok
    import ysera
    custom += ragnok.w3t_entries()             # the Tomb Warden's trial (Jeweled Scepter of Sargeras)
    custom += ysera.w3t_entries()              # the Emerald Nightmare's trial (Emerald Dreamheart)
    import lichking
    import elune
    custom += lichking.w3t_entries()          # Illidan's loot (Shards of Domination, Helm of Domination)
    custom += elune.w3t_entries()             # Archimonde's loot (Moonstones, Tear of Elune)
    import magni
    import drakuru
    custom += magni.w3t_entries()             # Dagran Thaurissan's loot (Bronzebeard Seals, Ironfoe)
    custom += drakuru.w3t_entries()           # Rhunok's loot (Vials of Loa Blood, Heart of Rhunok)
    import gathios
    import janxi
    custom += gathios.w3t_entries()           # the Sunwell's trial (Light of M'uru)
    custom += janxi.w3t_entries()             # the Vaults' trial (Core of the Emperor's Will)
    import morladim
    import deathrose
    custom += morladim.w3t_entries()          # the Night Watch's trial (Sarah's Ring)
    custom += deathrose.w3t_entries()         # the Heart of Felwood's trial (Heart of Felwood)
    import sindragosa
    import maiev
    custom += sindragosa.w3t_entries()        # the Winter Mage's trial (Frozen Heart of Sindragosa)
    custom += maiev.w3t_entries()             # Anayel's trial (Umbra Crescent)
    import nerzhul
    import deathwing
    custom += nerzhul.w3t_entries()           # Yrel's trial (Hammer of the Exarch)
    custom += deathwing.w3t_entries()         # the Aspects' trials (Ruby Heart of the Dragonqueen, Demon Soul)
    import kiljaeden
    import kaelthas
    custom += kiljaeden.w3t_entries()         # Keleseth's trial (Sigil of Kil'jaeden)
    custom += kaelthas.w3t_entries()          # Denathrius's trial (Ember of the Sun King)
    import guardians
    custom += guardians.w3t_entries()         # the Guardians event (relics, Sigil of Origin, Spark of Creation)
    if override:
        custom = [(b, i, [m for m in mods if m[0] not in override.get(i, {})] +
                   [(f, t, v) for f, (t, v) in override.get(i, {}).items()]) for (b, i, mods) in custom]
    return struct.pack('<i', 2) + _table([]) + _table(custom + vault_items() + seal_items())


def w3u_bytes(originals=None, have_model=False, extra=()):
    """originals: [(unit id, mods)] changes to standard units (the Iron Legions map)"""
    mods = [
        ('unam', 3, ARMORY_NAME),
        ('usei', 3, ','.join(ITEM_IDS)),
        ('usca', 1, 1.35),
        ('utip', 3, ARMORY_NAME),
        ('ides', 3, 'Sells the legendary items of the Great River.'),
    ]
    orig = [(uid, None, m) for (uid, m) in (originals or [])]
    return struct.pack('<i', 2) + _table(orig) + _table([(ARMORY_BASE, ARMORY_ID, mods)] + vault_units() + [dimensius_unit(have_model)] + list(extra))


def parse(data):
    """reader used for round-trip checks"""
    p = 4
    ver = struct.unpack_from('<i', data, 0)[0]
    tables = []
    for _ in range(2):
        n = struct.unpack_from('<i', data, p)[0]
        p += 4
        ents = []
        for _ in range(n):
            base, new = data[p:p + 4].decode(), data[p + 4:p + 8]
            nm = struct.unpack_from('<i', data, p + 8)[0]
            p += 12
            mods = []
            for _ in range(nm):
                fid = data[p:p + 4].decode()
                typ = struct.unpack_from('<i', data, p + 4)[0]
                p += 8
                if typ == 0:
                    v = struct.unpack_from('<i', data, p)[0]
                    p += 4
                elif typ in (1, 2):
                    v = struct.unpack_from('<f', data, p)[0]
                    p += 4
                else:
                    e = data.index(b'\0', p)
                    v = data[p:e].decode('latin1')
                    p = e + 1
                end = struct.unpack_from('<i', data, p)[0]
                p += 4
                pass
                mods.append((fid, typ, v))
            ents.append((base, new, mods))
        tables.append(ents)
    assert p == len(data), (p, len(data))
    return ver, tables


if __name__ == '__main__':
    import slk
    _, items = slk.load('Units/ItemData.slk')
    known_items = {r['itemID'] for r in items}
    _, abil = slk.load('Units/AbilityData.slk')
    known_ab = {r['alias'] for r in abil}
    import abilities as _ab
    known_ab |= set(_ab.ABILITY_IDS)
    _, meta = slk.load('Units/UnitMetaData.slk')
    known_f = {r['ID'] for r in meta}
    _, units = slk.load('Units/UnitData.slk')
    known_units = {r['unitID'] for r in units}
    for (iid, base, name, abil_, gold, lvl, lines, *_x) in ITEMS + STAT_ITEMS:
        assert base in known_items, base
        for a in abil_.split(','):
            assert a in known_ab, a
    assert ARMORY_BASE in known_units
    for data in (w3t_bytes(True), w3u_bytes(None, True), w3t_bytes(), w3u_bytes()):
        v, tabs = parse(data)
        for base, new, mods in tabs[1]:
            for fid, typ, val in mods:
                assert fid in known_f, fid
    assert len(set(STAT_IDS)) == len(STAT_IDS) == 100, len(STAT_IDS)
    assert len(set(SUPER_IDS)) == 22 and len(set(DIVINE_IDS)) == 6
    for (base, nid, mods) in vault_units() + [dimensius_unit(True)]:
        assert base in known_units, base
        for fid, typ, val in mods:
            assert fid in known_f, fid
    for (base, nid, mods) in vault_items():
        assert base in known_items, base
        for fid, typ, val in mods:
            assert fid in known_f, fid
    for (iid, base, name, abil_, gold, lum, lines, act) in SUPER_ITEMS:
        assert base in known_items, base
        assert len(abil_.split(',')) <= 4
        for a in abil_.split(','):
            assert a in known_ab, a
    assert not set(SUPER_IDS) & (set(STAT_IDS) | set(ITEM_IDS))
    assert all(len(p) == 10 for p in MARKET_POOL), [len(p) for p in MARKET_POOL]
    assert all(len(p) == SUPER_PER == 11 for p in SUPER_POOL)
    allids = STAT_IDS + SUPER_IDS + DIVINE_IDS + ITEM_IDS + XP_IDS
    assert 'texp' in known_items and len({t[4] for t in XP_TOMES}) == len(XP_TOMES)
    for (iid, base, name, abil_, lines, act) in DIVINE_ITEMS:
        assert base in known_items, base
        for a in abil_.split(','):
            assert a in known_ab, a
    assert len(allids) == len(set(allids))
    assert not set(STAT_IDS) & set(ITEM_IDS)
    print('objects ok: %d legendary + %d stat items, armory %s' % (len(ITEMS), len(STAT_ITEMS), ARMORY_ID))
