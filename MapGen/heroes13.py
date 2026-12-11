"""Deathwing the Destroyer: a summoner of the Seven Deadly Sins (Hall of the Dead), the mirror of Alexstrasza.

The user (2026-12-11): 'add a Deathwing hero, the opposite of Alexstrasza, working the same way, but on the motif of
the seven deadly sins - his look and his name already tell which side he is on; the two heroes are each other's
trial, and both the trial and the AI use and show the full kit of both heroes.'

Models: "Deathwing [The Destroyer] - Black Dragon" by Dartz (Blizzard Entertainment) - its Visage Form is his own
form, its Black Dragon his dragon form (blackdragon.py).  The sins are the user's own downloads in E:\\War3\\Model\\
DeathWing: Lord Overheat, Ner'zhul (Shadowlands unit), Nhal'ish, Lord Marrowgar, Viscidus (Warcraft III Classic
packs with icons), a Macula Holder and the Savior of Warcraft (no icons).  All MDX 800, sequences already in time
order, read as data only.  Every texture is imported under war3mapImported\\Sins\\<sin>\\.

He works exactly like Alexstrasza (heroes12.py): the generic functions of heroes12 (codex_w3a, soul_units, jass...)
are adopted with this module's globals (_adopt), and his JASS is heroes12.JASS with AX_ -> NX_.  No hero abilities;
the SIN CODEX (O) holds 7 "awaken / raise" buttons and he gets one sin point per hero level (three at level 20).
  Q Sin of Wrath     (Summon Bear)        Lord Overheat: melee brute, cleaving blows, Battle Fury, Molten Eruption
  W Sin of Envy      (Water Elemental)    Ner'zhul: ranged caster, magic damage, curse, Wave of Spite, a storm
  E Sin of Greed     (Summon Hawk)        Nhal'ish: heals, a life-stealing aura, brings the fallen back
  D Sin of Gluttony  (Feral Spirit)       Lord Marrowgar: raises skeletons and ghouls, devours, bone spikes
  F Sin of Lust      (Summon Quilbeast)   a Macula Holder: invisible seductress - sleep, charm, critical blows
  T Sin of Sloth     (no button)          Viscidus: bound companion, a slowing aura, re-forms 30 s after he falls
  R Sin of Pride     (Inferno, ultimate)  the Savior: 3 ranks at hero level 6 / 8 / 10, magic immune, aura, Kneel!
Sin Bond: at most 3 sins of Wrath, Envy, Greed, Gluttony and Lust at once (4 for the Aspect of Death).
Sin Binder (B, in the codex from hero level 10, the mirror of the AIW layer's Soul Binder): every awakened sin is
called bound to him with no time limit, and the damage he takes is shared with his living bound sins.
Aspect of Death (won the trial of Alexstrasza, deathwing.py): Black Dragon in the codex (G), 120 s as the Black
Dragon (blackdragon.py); his sin buttons and the codex wait, greyed and hidden, until he takes his mortal guise.
A computer player's Deathwing (heroes12's AI: AX_AI -> NX_AI) spends his points (Pride first), calls his sins, makes
them use their spells, binds them at level 10 and takes the dragon form when enemies gather.
Untested in game: every part of it.
"""
import os
import re
import types

import blackdragon
import deathwing
import heroes12

B1, BS, P, PD = heroes12.B1, heroes12.BS, heroes12.P, heroes12.PD
PACK = blackdragon.PACK
MODEL_DIR = os.environ.get('MAPGEN_DEATHWING', os.path.join(PACK, 'Deathwing The Destroyer - Visage Form'))
SIN_DIR = os.environ.get('MAPGEN_SINS', r'E:\War3\Model\DeathWing')
HERO = 'H0DW'
assert (HERO, 'Deathwing') in heroes12.HEROES and blackdragon.HERO == HERO
NS = 'war3mapImported' + B1 + 'Deathwing' + B1
assert blackdragon.NS == NS
MODEL = NS + 'Deathwing.mdx'
HERO_MDX = 'DeathwingVisage.mdx'
HERO_RENAMES = [('Attack Walk Stand Spin', 'Cinematic Attack Walk Stand Spin')]
FALLBACK_HERO = B1.join(('units', 'undead', 'HeroDreadLord', 'HeroDreadLord.mdl'))
SOUL_CAP = 3
RESPAWN = 30.0
GROW = heroes12.GROW
RANK = heroes12.RANK
IMPORT_DIR = 'Sins'
ICON_PREFIX = 'BTNSin'
CAP2 = deathwing.CAP2
DRAGON, FLYER = blackdragon.DRAGON, blackdragon.FLYER
BINDER = 'A7B0'                                # Sin Binder (B), inside the codex
BINDER_LEVEL, BINDER_CD, BINDER_MANA, BINDER_ORDER = 10, 60, 100, 'spiritlink'
BOOK_EXTRA = [blackdragon.BTN, BINDER]
CODEX_NAME = 'Sin Codex'
CODEX_ART = P + 'BTNBookOfTheDead.blp'
BOND_NAME = 'Sin Bond'
POINT_WORD = 'sin point'
CODEX_DESC = ('Deathwing earns a |cffffcc00sin point|r with every level (three at level 20) and spends it here to awaken '
              'a sin or raise it to its next rank: rank II needs hero level 3, rank III level 5, and the Sin of Pride '
              'needs level 6, 8 and 10. Every sin has 3 ranks - spend the points as you like.')
GHOUL_NAME, GHOUL_DESC = 'Gorging Ghoul', 'A ghoul raised by Lord Marrowgar, the Sin of Gluttony.'
TEXT = {
    'FORM': 'Deathwing awakens sins in his mortal guise only.',
    'NOPTS': 'No sin points left - Deathwing earns one with every level.',
    'HINT1': '|cffffcc00Deathwing|r has ',
    'HINT2': ' sin point(s): open the |cffffcc00Sin Codex|r (O) to awaken a sin.',
    'RESET': "Deathwing's sins return to the codex - every sin point is free again.",
    'THE': 'The sin',
}

# sin (heroes12's soul keys, so the shared code finds them) -> (folder in SIN_DIR, model file, archive name, icon stem
#   or None, model scale, built-in fallback model, fallback scale, built-in icon)
_U = lambda *p: B1.join(p)
MODELS = {
    'fire': (_U('Lord Overheat Stormwind Stockade Boss - Fire Elemental', 'Lord Overheat Stormwind Stockade Fire Elemental'),
             'LordOverheat.mdx', 'Wrath', 'LordOverheat', 0.8,
             _U('Units', 'Creeps', 'LavaSpawn', 'LavaSpawn.mdl'), 1.6, 'BTNLavaSpawn'),
    'water': (_U('Nerzhul Shadowlands', 'Nerzhul Shadowlands Unit'), 'nerzhulshadowlands_unit.mdx', 'Envy', 'portrait11',
              0.8, _U('units', 'undead', 'Necromancer', 'Necromancer.mdl'), 1.3, 'BTNNecromancer'),
    'life': (_U('Nhallish Shadowmoon Burial Grounds Boss - Undead Void Revenant',
                'Nhallish Shadowmoon Burial Grounds Void Revenant'), 'Nhallish.mdx', 'Greed', 'Nhallish', 0.8,
             _U('units', 'creeps', 'VoidWalker', 'VoidWalker.mdl'), 1.0, 'BTNVoidWalker'),
    'death': (_U('Lord Marrowgar Icecrown Citadel Boss - Bone Wraith', 'Lord Marrowgar Icecrown Citadel - Bone Wraith'),
              'LordMarrowgar.mdx', 'Gluttony', 'LordMarrowgar', 1.1,
              _U('units', 'undead', 'Abomination', 'Abomination.mdl'), 1.0, 'BTNAbomination'),
    'shadow': ('Macula Holder', 'maculaholder.mdx', 'Lust', None, 0.85,
               _U('units', 'demon', 'Demoness', 'Demoness.mdl'), 1.0, 'BTNDemoness'),
    'light': (_U('Viscidus Temple of AhnQiraj Boss - Ooze', 'Viscidus Temple of AhnQiraj Boss - Ooze'), 'Viscidus.mdx',
              'Sloth', 'Viscidus', 1.2, _U('units', 'creeps', 'SludgeMonster', 'SludgeMonster.mdl'), 1.3,
              'BTNSludgeCreature'),
    'void': ('Savior of Warcraft', 'saviorofwarcraft.mdx', 'Pride', None, 1.1,
             _U('units', 'demon', 'DoomGuard', 'DoomGuard.mdl'), 1.0, 'BTNDoomGuard'),
}
# the Classic icon folder of each pack that has one (BTN<stem>.blp / DISBTN<stem>.blp)
ICON_DIRS = {
    'fire': _U('Lord Overheat Stormwind Stockade Boss - Fire Elemental', 'Lord Overheat Warcraft III Classic - Elemental'),
    'water': _U('Nerzhul Shadowlands', 'Nerzhul Shadowlands'),
    'life': _U('Nhallish Shadowmoon Burial Grounds Boss - Undead Void Revenant',
               'Nhallish Warcraft III Classic - Void Revenant'),
    'death': _U('Lord Marrowgar Icecrown Citadel Boss - Bone Wraith', 'Lord Marrowgar Warcraft III Classic Bone Wraith'),
    'light': _U('Viscidus Temple of AhnQiraj Boss - Ooze', 'Viscidus Warcraft III Classic - Ooze'),
}
USE_OWN = {k: True for k in MODELS}
# sequences renamed when the map is built: odd spin attacks and the Macula Holder's 3.2 s attack go
SIN_RENAMES = {
    'water': [('Attack Walk Stand Spin 1', 'Cinematic Attack Walk Stand Spin 1')],
    'life': [('Attack Walk Stand Spin', 'Cinematic Attack Walk Stand Spin')],
    'death': [('Attack Walk Stand Spin', 'Cinematic Attack Walk Stand Spin')],
    'shadow': [('Attack 03', 'Cinematic Attack 03')],
}

# ---------------------------------------------------------------------------------------------------------------
#  sins (unit types): per rank I / II / III
# ---------------------------------------------------------------------------------------------------------------
GHOUL = 'n7K1'
_M = lambda *p: B1.join(('Abilities', 'Weapons') + p)
SOULS = [
    dict(key='fire', base='nlv3', ids=('n7W1', 'n7W2', 'n7W3'), name='Wrath', hp=(700, 950, 1200), armor=(0, 1, 2),
         dmg=((31, 1, 7), (43, 1, 9), (56, 1, 11)), cd=2.0, rng=128, atk='normal', weap='normal', dpt=0.5, bsw=0.5,
         mana=(0, 150, 200), move=300, mvt='foot', lvl=(4, 5, 6), def_='large',
         abil=(('A7W1',), ('A7W2', 'A7W4'), ('A7W3', 'A7W4', 'A7W5')), summoned=True,
         desc='Lord Overheat, the Sin of Wrath.'),
    dict(key='water', base='unec', ids=('n7E1', 'n7E2', 'n7E3'), name='Envy', hp=(450, 600, 800), armor=(0, 1, 2),
         dmg=((26, 1, 8), (37, 1, 9), (50, 1, 11)), cd=2.0, rng=600, atk='magic', weap='missile', dpt=0.5, bsw=0.5,
         mana=(200, 300, 400), move=290, mvt='foot', lvl=(4, 5, 6), def_='medium',
         missile=_M('NecromancerMissile', 'NecromancerMissile.mdl'),
         abil=(('A7E1',), ('A7E1', 'A7E2'), ('A7E1', 'A7E3', 'A7E4')), summoned=True,
         desc="The spirit of Ner'zhul, the Sin of Envy."),
    dict(key='life', base='nvdw', ids=('n7G1', 'n7G2', 'n7G3'), name='Greed', hp=(450, 600, 750), armor=(1, 2, 3),
         dmg=((15, 1, 5), (20, 1, 7), (25, 1, 9)), cd=2.0, rng=500, atk='magic', weap='missile', dpt=0.4, bsw=0.4,
         mana=(250, 350, 450), move=270, mvt='hover', lvl=(4, 5, 6), def_='medium',
         missile=_M('VoidWalkerMissile', 'VoidWalkerMissile.mdl'),
         abil=(('A7G1',), ('A7G2', 'A7G3'), ('A7G2', 'A7G3', 'A7G4')), summoned=True,
         desc="Nhal'ish, the Sin of Greed."),
    dict(key='death', base='uabo', ids=('n7U1', 'n7U2', 'n7U3'), name='Gluttony', hp=(650, 850, 1050), armor=(1, 2, 3),
         dmg=((24, 1, 7), (33, 1, 9), (44, 1, 11)), cd=1.8, rng=128, atk='normal', weap='normal', dpt=0.5, bsw=0.5,
         mana=(250, 350, 450), move=280, mvt='foot', lvl=(4, 5, 6), def_='large',
         abil=(('A7U1',), ('A7U2', 'A7U3'), ('A7U2', 'A7U3', 'A7U4')), summoned=True,
         desc='Lord Marrowgar, the Sin of Gluttony.'),
    dict(key='shadow', base='ndqt', ids=('n7L1', 'n7L2', 'n7L3'), name='Lust', hp=(400, 550, 700), armor=(0, 1, 2),
         dmg=((22, 1, 6), (32, 1, 8), (42, 1, 10)), cd=1.8, rng=128, atk='normal', weap='normal', dpt=0.5, bsw=0.5,
         mana=(0, 150, 300), move=320, mvt='foot', lvl=(4, 5, 6), def_='medium', sight=1400,
         abil=(('A7L6', 'A7L7', 'A7L1'), ('A7L6', 'A7L7', 'A7L2', 'A7L4'), ('A7L6', 'A7L7', 'A7L3', 'A7L4', 'A7L5')),
         summoned=True, desc='A Macula Holder, the Sin of Lust.'),
    dict(key='light', base='nsln', ids=('n7S1', 'n7S2', 'n7S3'), name='Sloth', hp=(600, 800, 1000), armor=(2, 3, 4),
         dmg=((18, 1, 6), (25, 1, 8), (33, 1, 10)), cd=2.2, rng=128, atk='normal', weap='normal', dpt=0.5, bsw=0.5,
         mana=(200, 300, 400), move=270, mvt='foot', lvl=(4, 5, 6), def_='large',
         abil=(('A7S1',), ('A7S2', 'A7S4'), ('A7S3', 'A7S4', 'A7S5')), summoned=False,
         desc='Viscidus, the Sin of Sloth, bound to Deathwing.'),
    dict(key='void', base='nbal', ids=('n7P1', 'n7P2', 'n7P3'), name='Pride', hp=(3000, 4500, 6000), armor=(8, 10, 12),
         dmg=((70, 1, 20), (90, 1, 25), (115, 1, 30)), cd=1.6, rng=150, atk='chaos', weap='normal', dpt=0.5, bsw=0.5,
         mana=(300, 300, 300), move=300, mvt='hover', lvl=(10, 11, 12), def_='large',
         abil=(('A7P4', 'A7P1', 'A7P2', 'A7P3'),) * 3, summoned=True,
         desc='The Savior, the Sin of Pride.'),
]
SOUL_BY_KEY = {s['key']: s for s in SOULS}
TIMED = [u for s in SOULS if s['key'] not in ('light', 'void') for u in s['ids']]     # counted by the Sin Bond

# ---------------------------------------------------------------------------------------------------------------
#  abilities of the sins: (id, base, name, hotkey or '', (x, y), tip, {field: value})
# ---------------------------------------------------------------------------------------------------------------
SA = [
    # Wrath
    ('A7W1', 'ACce', 'Searing Rage', '', (0, 2), 'Each blow cleaves 25% of its damage to enemies near the target.',
     {'nca1': 0.25, 'aare': 150.0}),
    ('A7W2', 'ACce', 'Searing Rage', '', (0, 2), 'Each blow cleaves 35% of its damage to enemies near the target.',
     {'nca1': 0.35, 'aare': 150.0}),
    ('A7W3', 'ACce', 'Searing Rage', '', (0, 2), 'Each blow cleaves 45% of its damage to enemies near the target.',
     {'nca1': 0.45, 'aare': 175.0}),
    ('A7W4', 'ACro', 'Battle Fury', 'W', (1, 2),
     'A roar of wrath: Wrath and the allies within 500 deal 25% more damage for 20 seconds.',
     {'Roa1': 0.25, 'aare': 500.0, 'adur': 20.0, 'ahdu': 20.0, 'amcs': 50, 'acdn': 20.0}),
    ('A7W5', 'AOws', 'Molten Eruption', 'E', (2, 2),
     'The ground erupts around him: 120 damage and a 2 second stun to enemies within 250 (1 second on heroes).',
     {'Wrs1': 120.0, 'aare': 250.0, 'adur': 2.0, 'ahdu': 1.0, 'amcs': 60, 'acdn': 15.0}),
    # Envy
    ('A7E1', 'ACcs', 'Covetous Gaze', 'Q', (0, 2),
     "Envy clouds an enemy's eyes: 33% of its attacks miss for 20 seconds (10 on heroes). Autocast.",
     {'adur': 20.0, 'ahdu': 10.0, 'amcs': 40, 'acdn': 8.0, 'aran': 700.0}),
    ('A7E2', 'ACcv', 'Wave of Spite', 'W', (1, 2),
     'A wave of bitter spirits tears through a line of enemies: 150 damage each.',
     {'Ucs1': 150.0, 'Ucs2': 1000.0, 'Ucs3': 800.0, 'Ucs4': 250.0, 'aare': 100.0, 'amcs': 75, 'acdn': 12.0,
      'aran': 700.0}),
    ('A7E3', 'ACcv', 'Wave of Spite', 'W', (1, 2),
     'A wave of bitter spirits tears through a line of enemies: 220 damage each.',
     {'Ucs1': 220.0, 'Ucs2': 1500.0, 'Ucs3': 800.0, 'Ucs4': 250.0, 'aare': 100.0, 'amcs': 75, 'acdn': 12.0,
      'aran': 700.0}),
    ('A7E4', 'ACmo', 'Tempest of Envy', 'E', (2, 2),
     'A storm of envious souls churns over the target area for 8 seconds: 30 damage per second to enemies within 300.',
     {'Esf1': 30.0, 'Esf2': 1.0, 'aare': 300.0, 'adur': 8.0, 'ahdu': 8.0, 'amcs': 100, 'acdn': 25.0, 'aran': 600.0}),
    # Greed
    ('A7G1', 'Ahea', 'Ill-Gotten Mending', 'Q', (0, 2), 'Heals a wounded ally for 35 hit points. Autocast.',
     {'Hea1': 35.0, 'amcs': 5, 'acdn': 1.25, 'aran': 500.0}),
    ('A7G2', 'Ahea', 'Ill-Gotten Mending', 'Q', (0, 2), 'Heals a wounded ally for 50 hit points. Autocast.',
     {'Hea1': 50.0, 'amcs': 5, 'acdn': 1.25, 'aran': 500.0}),
    ('A7G3', 'ACvp', 'Hunger of Greed', '', (1, 2),
     'Melee allies within 900 steal 15% of the damage of their attacks as hit points.',
     {'Uav1': 0.15, 'aare': 900.0}),
    ('A7G4', 'AHre', 'Hoarded Souls', 'E', (2, 2),
     'Brings back to life up to 2 fallen allied units (not heroes) within 600 of Greed, at full health.',
     {'Hre1': 2, 'aare': 600.0, 'amcs': 150, 'acdn': 60.0}),
    # Gluttony
    ('A7U1', 'ACrd', 'Feast of Bones', 'Q', (0, 2),
     'Raises a Skeleton Warrior and a Gorging Ghoul from a corpse; they serve for 40 seconds. Autocast.',
     {'Rai1': 1, 'Rai2': 1, 'Rai3': 'uske', 'Rai4': GHOUL, 'Raiu': 'uske', 'adur': 40.0, 'ahdu': 40.0, 'amcs': 60,
      'acdn': 10.0, 'aare': 900.0, 'aran': 600.0}),
    ('A7U2', 'ACrd', 'Feast of Bones', 'Q', (0, 2),
     'Raises 2 Skeleton Warriors and a Gorging Ghoul from a corpse; they serve for 40 seconds. Autocast.',
     {'Rai1': 2, 'Rai2': 1, 'Rai3': 'uske', 'Rai4': GHOUL, 'Raiu': 'uske', 'adur': 40.0, 'ahdu': 40.0, 'amcs': 60,
      'acdn': 10.0, 'aare': 900.0, 'aran': 600.0}),
    ('A7U3', 'ACdv', 'Devour', 'W', (1, 2),
     'Swallows an enemy unit of level 5 or less (not a hero) whole and digests it until it dies.',
     {'Dev1': 5, 'amcs': 75, 'acdn': 20.0}),
    ('A7U4', 'ACmp', 'Bone Spikes', 'E', (2, 2),
     'Spikes of bone burst from the ground along a line: 100 damage, and the enemies are thrown up for 1 second.',
     {'Uim1': 600.0, 'Uim2': 0.3, 'Uim3': 100.0, 'Uim4': 1.0, 'aare': 200.0, 'amcs': 100, 'acdn': 20.0,
      'aran': 700.0}),
    # Lust
    ('A7L1', 'ACct', 'Fatal Embrace', '', (0, 2), '15% chance to strike for 2.5 times the damage.',
     {'Ocr1': 15.0, 'Ocr2': 2.5}),
    ('A7L2', 'ACct', 'Fatal Embrace', '', (0, 2), '20% chance to strike for 3 times the damage.',
     {'Ocr1': 20.0, 'Ocr2': 3.0}),
    ('A7L3', 'ACct', 'Fatal Embrace', '', (0, 2), '25% chance to strike for 3 times the damage.',
     {'Ocr1': 25.0, 'Ocr2': 3.0}),
    ('A7L4', 'ACsl', 'Seduction', 'W', (1, 2),
     'Lulls an enemy into a sweet sleep for 10 seconds (5 on heroes); a blow wakes it.',
     {'adur': 10.0, 'ahdu': 5.0, 'amcs': 75, 'acdn': 12.0, 'aran': 600.0}),
    ('A7L5', 'ACch', 'Enthrall', 'E', (2, 2),
     'Takes an enemy unit of level 5 or less (not a hero) for Deathwing, for good.',
     {'Nch1': 5, 'amcs': 125, 'acdn': 60.0, 'aran': 700.0}),
    ('A7L6', 'Apiv', 'Veil of Desire', '', (3, 2), 'Permanently invisible to enemies without detection.', {}),
    ('A7L7', 'Adtg', 'Watchful Eyes', '', (3, 1), 'Sees invisible units within 900.', {}),
    # Sloth
    ('A7S1', 'Aasl', 'Aura of Torpor', '', (0, 2), 'Enemies within 600 move and attack 10% slower.',
     {'Slo1': -0.10, 'Slo2': -0.10, 'aare': 600.0}),
    ('A7S2', 'Aasl', 'Aura of Torpor', '', (0, 2), 'Enemies within 600 move and attack 15% slower.',
     {'Slo1': -0.15, 'Slo2': -0.15, 'aare': 600.0}),
    ('A7S3', 'Aasl', 'Aura of Torpor', '', (0, 2), 'Enemies within 600 move and attack 20% slower.',
     {'Slo1': -0.20, 'Slo2': -0.20, 'aare': 600.0}),
    ('A7S4', 'ACsw', 'Lethargy', 'W', (1, 2),
     'Weighs an enemy down: 40% slower movement and 25% slower attacks for 12 seconds (6 on heroes). Autocast.',
     {'Slo1': 0.4, 'Slo2': 0.25, 'adur': 12.0, 'ahdu': 6.0, 'amcs': 40, 'acdn': 8.0, 'aran': 600.0}),
    ('A7S5', 'Aoar', 'Idle Rest', '', (2, 2),
     'Allies within 600 regenerate 0.5% of their maximum hit points per second.',
     {'Oar1': 0.005, 'Oar2': 1, 'aare': 600.0}),
    # Pride
    ('A7P4', 'ACmi', 'Unyielding', '', (3, 1), 'Immune to magic.', {}),
    ('A7P1', 'ACac', 'Aura of Pride', '', (0, 2), 'Allies within 900 deal 20% more damage.',
     {'Cac1': 0.2, 'Ear2': 1, 'Ear3': 1, 'Ear4': 0, 'aare': 900.0}),
    ('A7P2', 'ACff', 'Humble', 'W', (1, 2),
     'Humbles an enemy: -5 armor for 20 seconds (10 on heroes). Autocast.',
     {'Fae1': 5, 'adur': 20.0, 'ahdu': 10.0, 'amcs': 25, 'acdn': 6.0, 'aran': 700.0}),
    ('A7P3', 'AOws', 'Kneel!', 'E', (2, 2),
     'Drags the enemies within 400 to their knees before Pride: 200 damage and a 2 second stun (1 second on heroes).',
     {'Wrs1': 200.0, 'aare': 400.0, 'adur': 2.0, 'ahdu': 1.0, 'amcs': 75, 'acdn': 15.0}),
]
ANVIL = 'A7P3'

# the seven sins in codex order k = 1..7 (the same keys, hotkeys, places and codex orders as Alexstrasza's souls)
SOUL_ORDER = [
    ('fire', 'Sin of Wrath', 'Q', 'A7X1', 'ANsg', (0, 2), 125, 45, 60, 'A7C1', (0, 0), 'elementalfury'),
    ('water', 'Sin of Envy', 'W', 'A7X2', 'AHwe', (1, 2), 125, 45, 60, 'A7C2', (1, 0), 'tranquility'),
    ('life', 'Sin of Greed', 'E', 'A7X3', 'ANsw', (2, 2), 125, 50, 60, 'A7C3', (2, 0), 'battleroar'),
    ('death', 'Sin of Gluttony', 'D', 'A7X4', 'AOsf', (1, 1), 125, 50, 60, 'A7C4', (0, 1), 'darkconversion'),
    ('shadow', 'Sin of Lust', 'F', 'A7X5', 'ANsq', (2, 1), 100, 45, 90, 'A7C5', (1, 1), 'mindrot'),
    ('light', 'Sin of Sloth', 'T', None, None, None, 0, 0, 0, 'A7C6', (2, 1), 'magicleash'),
    ('void', 'Sin of Pride', 'R', 'A7X7', 'AUin', (3, 2), 200, 180, 75, 'A7C7', (3, 0), 'whirlwind'),
]
assert [s[0] for s in SOUL_ORDER] == [s[0] for s in heroes12.SOUL_ORDER]
CODEX = 'A7C0'
LIGHT_K = 6
MAX_POINTS = 22                                # one point per level, two more at level 20 (as the AIW layer does)
INT_TYPES = heroes12.INT_TYPES
BOND = ('|cffffcc00Sin Bond:|r at most 3 sins (4 for the Aspect of Death) of Wrath, Envy, Greed, Gluttony and Lust '
        'walk at his side; calling another releases the oldest.')
VOID_EXTRA = ()                                # Pride has its 3 ranks here already


def _ranks(key):
    return 3


def _need(key, rank):
    """hero level needed for a rank (1-based): Pride at 6 / 8 / 10"""
    return 2 * rank + 4 if key == 'void' else 2 * rank - 1


def _rng(d):
    b, n, s = d
    return '%d-%d' % (b + n, b + n * s)


def _rank_text(key, lv):
    """what rank lv (0-based) of a sin brings"""
    s = SOUL_BY_KEY[key]
    hp, dmg = s['hp'][lv], _rng(s['dmg'][lv])
    g = '|cff80ff80%s|r'
    if key == 'fire':
        t = '%d hit points, %s damage, cleaves %d%% of each blow around its target.' % (hp, dmg, (25, 35, 45)[lv])
        if lv >= 1:
            t += '|n' + g % 'Battle Fury' + ': he and his allies around deal 25% more damage for 20 seconds.'
        if lv >= 2:
            t += '|n' + g % 'Molten Eruption' + ': 120 damage and a 2 second stun around him.'
    elif key == 'water':
        t = '%d hit points, %s magic damage (strong against heavy armor, weak against heroes).' % (hp, dmg)
        t += '|n' + g % 'Covetous Gaze' + ' (autocast Curse): 33% of the target\'s attacks miss.'
        if lv >= 1:
            t += '|n' + g % 'Wave of Spite' + ': a wave dealing %d damage along a line.' % (150 if lv == 1 else 220)
        if lv >= 2:
            t += '|n' + g % 'Tempest of Envy' + ': 30 damage per second for 8 seconds in an area.'
    elif key == 'life':
        t = '%d hit points, %s magic damage.' % (hp, dmg)
        t += '|n' + g % 'Ill-Gotten Mending' + ' (autocast Heal): heals %d hit points.' % (35 if lv == 0 else 50)
        if lv >= 1:
            t += '|n' + g % 'Hunger of Greed' + ': melee allies nearby steal 15% of their damage as life.'
        if lv >= 2:
            t += '|n' + g % 'Hoarded Souls' + ': brings back up to 2 fallen allied units (once a minute).'
    elif key == 'death':
        t = '%d hit points, %s damage.' % (hp, dmg)
        t += '|n' + g % 'Feast of Bones' + ' (autocast): raises %s and a Gorging Ghoul from a corpse for 40 seconds.' % (
            'a Skeleton Warrior' if lv == 0 else '2 Skeleton Warriors')
        if lv >= 1:
            t += '|n' + g % 'Devour' + ': swallows an enemy unit of level 5 or less whole.'
        if lv >= 2:
            t += '|n' + g % 'Bone Spikes' + ': 100 damage along a line, the enemies thrown up for 1 second.'
    elif key == 'shadow':
        t = '%d hit points, %s damage, %s.' % (hp, dmg, ('15% chance of 2.5x damage', '20% chance of triple damage',
                                                         '25% chance of triple damage')[lv])
        t += '|n' + g % 'Veil of Desire' + ': permanently invisible.  ' + g % 'Watchful Eyes' + ': True Sight (900).'
        if lv >= 1:
            t += '|n' + g % 'Seduction' + ': puts an enemy to sleep for 10 seconds (5 on heroes).'
        if lv >= 2:
            t += '|n' + g % 'Enthrall' + ': takes an enemy unit of level 5 or less for good.'
    elif key == 'light':
        t = '%d hit points, %s damage.' % (hp, dmg)
        t += '|n' + g % 'Aura of Torpor' + ': enemies nearby move and attack %d%% slower.' % (10, 15, 20)[lv]
        if lv >= 1:
            t += '|n' + g % 'Lethargy' + ' (autocast Slow): -40% movement, -25% attack speed.'
        if lv >= 2:
            t += '|n' + g % 'Idle Rest' + ': allies nearby regenerate 0.5% of their hit points per second.'
    else:
        t = ('%d hit points, %s chaos damage, %d armor, immune to magic.|n' % (hp, dmg, s['armor'][lv])
             + g % 'Aura of Pride' + ': allies nearby deal 20% more damage.|n' + g % 'Humble'
             + ' (autocast): -5 armor.|n' + g % 'Kneel!'
             + ': drags the enemies within 400 to their knees - 200 damage, 2 second stun.')
    return t


INTRO = {
    'fire': 'Unleashes |cffff4020Wrath|r%s, Lord Overheat, for 60 seconds: a melee brute whose burning blows cleave '
            'through crowds.',
    'water': "Unleashes |cff60ff60Envy|r%s, the spirit of Ner'zhul, for 60 seconds: a ranged caster who covets every "
             'power; his attacks and spells deal magic damage.',
    'life': "Unleashes |cffffd700Greed|r%s, Nhal'ish, for 60 seconds: he hoards life for Deathwing's army - heals, "
            'steals life and, at the third rank, brings the fallen back.',
    'death': 'Unleashes |cffc0c0a0Gluttony|r%s, Lord Marrowgar, for 60 seconds: he feasts on the dead, raising '
             'skeletons and ghouls, and devours the living.',
    'shadow': 'Unleashes |cffff60c0Lust|r%s, a Macula Holder, for 90 seconds: an invisible seductress who lulls and '
              'enthralls her prey and sees invisible enemies.',
    'light': 'Binds |cff80a060Sloth|r%s, Viscidus, to Deathwing: he oozes after him into battle for as long as '
             'Deathwing lives, slowing every enemy around him, and re-forms at his side 30 seconds after he falls. He '
             'is not counted by the Sin Bond.',
    'void': '|cffb050ffPride|r%s, the Savior, descends at the target point (120 damage and a 1 second stun) and fights '
            'for 75 seconds.',
}

# ---------------------------------------------------------------------------------------------------------------
#  heroes12's generic functions, reading this module's globals
# ---------------------------------------------------------------------------------------------------------------
def _adopt(name):
    f = getattr(heroes12, name)
    g = types.FunctionType(f.__code__, globals(), name, f.__defaults__, f.__closure__)
    g.__kwdefaults__ = f.__kwdefaults__
    g.__doc__ = f.__doc__
    globals()[name] = g


for _name in ('soul_model', 'soul_icon', '_intro', '_tips', '_codex_tips', 'codex_w3a', 'soul_units', '_ai_soul_code',
              'jass'):
    _adopt(_name)


# ---------------------------------------------------------------------------------------------------------------
#  models (the downloads are read as data only)
# ---------------------------------------------------------------------------------------------------------------
def _sin_files(key):
    """model + textures (+ icons) of one sin, or {} when it cannot be used"""
    import mdxdown
    folder, mdx, arc, icon, scale = MODELS[key][:5]
    d = os.path.join(SIN_DIR, folder)
    src = os.path.join(d, mdx)
    if not USE_OWN[key] or not os.path.isfile(src):
        return {}
    with open(src, 'rb') as fh:
        data = fh.read()
    try:
        data = mdxdown.downgrade(data)
    except mdxdown.Unsupported:
        return {}
    data, tex = heroes12.retex(data, d, 'war3mapImported' + B1 + IMPORT_DIR + B1 + arc + B1)
    if not all(heroes12._is_blp1(p) for p in tex.values()):
        return {}
    data = heroes12.mask_shading(data)
    if scale < 0.95:
        try:
            data, _ = heroes12.shrink_pre2(data, scale)
        except ValueError:
            pass
    try:
        for old, new in SIN_RENAMES.get(key, ()):
            data = heroes12.rename_sequence(data, old, new)
    except ValueError:
        return {}
    data = mdxdown.sort_sequences(data)
    out = {soul_model(key): data}
    for a, p in tex.items():
        with open(p, 'rb') as fh:
            out[a] = heroes12.blp_mips(fh.read())
    if icon and key in ICON_DIRS:
        a = os.path.join(SIN_DIR, ICON_DIRS[key])
        for pre, arcdir in (('BTN', P), ('DISBTN', PD)):
            p = os.path.join(a, pre + icon + '.blp')
            if os.path.isfile(p) and heroes12._is_blp1(p):
                with open(p, 'rb') as fh:
                    out[arcdir + pre + 'Sin' + arc + '.blp'] = fh.read()
    return out


def load():
    """Deathwing's model + textures, his Black Dragon and every sin that could be prepared ({} without his model:
    built-in models then)"""
    import mdxdown
    import sizes
    out = {}
    src = os.path.join(MODEL_DIR, HERO_MDX)
    if os.path.isfile(src):
        with open(src, 'rb') as fh:
            data = fh.read()
        if data[:4] == b'MDLX':
            try:
                data = mdxdown.downgrade(data)
                data, tex = heroes12.retex(data, MODEL_DIR, NS)
                if all(heroes12._is_blp1(p) for p in tex.values()):
                    z = sizes.head_z(data)
                    if z:
                        try:
                            data, _ = heroes12.shrink_pre2(data, sizes.CLASSES['tall'][0] / z)
                        except ValueError:
                            pass
                    for old, new in HERO_RENAMES:
                        data = heroes12.rename_sequence(data, old, new)
                    data = mdxdown.sort_sequences(data)
                    out[MODEL] = data
                    for a, p in tex.items():
                        with open(p, 'rb') as fh:
                            out[a] = heroes12.blp_mips(fh.read())
            except (mdxdown.Unsupported, ValueError):
                out = {}
    out.update(blackdragon.load())
    for key in MODELS:
        out.update(_sin_files(key))
    return out


# ---------------------------------------------------------------------------------------------------------------
#  object data
# ---------------------------------------------------------------------------------------------------------------
BINDER_TIP = ('|cffffcc00Hero level %d, no sin point.|r Breaks the limits of the Sin Codex: every sin Deathwing has '
              'awakened is called forth at its current rank and stays bound to him with |cffffcc00no time limit|r (the '
              'limit of 3 sins does not count them). Once bound, every hit he takes is shared evenly between him and '
              'his living bound sins: with 7 sins each of the 8 takes 1/8 of it, with 6 sins 1/7, and so on. Cast it '
              'again to call back the bound sins that have fallen.|n|nCooldown: %d seconds.' % (BINDER_LEVEL, BINDER_CD))


def w3a_entries(h12=None):
    from lichking import ability_entries
    binder = [(BINDER, 'ANcl', 'Sin Binder', 1, {
        'ahky': 'B', 'abpx': 3, 'abpy': 1, 'aart': P + 'BTNDeathPact.blp', 'aani': 'spell',
        'atp1': 'Sin Binder [|cffffcc00B|r]', 'aub1': BINDER_TIP, 'amcs': BINDER_MANA, 'acdn': float(BINDER_CD),
        'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': BINDER_ORDER})]
    return codex_w3a(h12) + ability_entries([], binder) + blackdragon.w3a_entries()


STATS = [('ustr', 0, 21), ('uagi', 0, 13), ('uint', 0, 18), ('ustp', 2, 2.7), ('uagp', 2, 1.2), ('uinp', 2, 2.2),
         ('upra', 3, 'STR')]


def units(h12=None):
    """the sins, Deathwing and his dragon forms"""
    h12 = h12 or {}
    out = soul_units(h12)
    icon = blackdragon.icon(h12, 'Visage')
    own = bool(h12.get(MODEL))
    hero = [
        ('unam', 3, 'Destroyer'), ('upro', 3, 'Deathwing'), ('utip', 3, 'Hire |cffffcc00Deathwing|r'),
        ('utub', 3, 'Deathwing the Destroyer calls the Seven Deadly Sins to fight beside him: a melee summoner with '
                    'seven sins, each fighting its own way. He learns them from his |cffffcc00Sin Codex|r (O) with a '
                    'sin point per level; every sin has 3 ranks - spend the points as you like. At most 3 sins of '
                    'Wrath, Envy, Greed, Gluttony and Lust at once.|n|nSins: Wrath (Lord Overheat), Envy '
                    "(Ner'zhul), Greed (Nhal'ish), Gluttony (Lord Marrowgar), Lust (a Macula Holder), Sloth "
                    '(Viscidus, bound to him) and Pride (the Savior, ultimate).|nLevel 10: the Sin Binder, and the '
                    'trial of Alexstrasza - the Aspect of Death can take his true shape (Black Dragon, 120 '
                    'seconds).'),
        ('umdl', 3, MODEL[:-4] + '.mdl' if own else FALLBACK_HERO), ('usca', 1, 0.8 if own else 1.0),
        ('uico', 3, icon), ('ussi', 3, icon),
        ('usnd', 3, 'HeroDreadLord'), ('uhab', 3, ''), ('uabi', 3, 'AInv,' + CODEX), ('ufoo', 0, 5),
        ('urac', 3, 'undead'), ('ubpx', 0, 0), ('ubpy', 0, 0),
        ('ua1t', 3, 'hero'), ('ua1w', 3, 'normal'), ('ua1m', 3, ''),
        ('ua1b', 0, 2), ('ua1d', 0, 2), ('ua1s', 0, 6), ('ua1c', 2, 2.0), ('ua1r', 0, 128), ('uacq', 2, 500.0),
        ('udef', 0, 2), ('umvs', 0, 290),
        # the mace swings ('Attack 1/2', 1.33 s): the blow lands about a third in
        ('udp1', 2, 0.45), ('ubs1', 2, 0.6),
        # 'Walk' covers 270 a second at scale 1 (MoveSpeed of the model); his head is at 145, so sizes.py ('tall', 125)
        # shows him at about 0.86
        ('uwal', 1, 233.0), ('urun', 1, 233.0)] + STATS
    out.append(('Hpal', HERO, hero))
    return out + blackdragon.units(h12, STATS)


# ---------------------------------------------------------------------------------------------------------------
#  JASS: heroes12.JASS with Deathwing's numbers, AX_ -> NX_ (and the Sin Binder, SN_)
# ---------------------------------------------------------------------------------------------------------------
B = B1.join
FX = {
    'fire': B(('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl')),
    'water': B(('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl')),
    'life': B(('Abilities', 'Spells', 'Other', 'Transmute', 'PileofGold.mdl')),
    'death': B(('Objects', 'Spawnmodels', 'Human', 'HumanLargeDeathExplode', 'HumanLargeDeathExplode.mdl')),
    'shadow': B(('Abilities', 'Spells', 'Other', 'Charm', 'CharmTarget.mdl')),
    'light': B(('Abilities', 'Spells', 'Undead', 'DeathandDecay', 'DeathandDecayTarget.mdl')),
    'void': B(('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl')),
    'release': B(('Abilities', 'Spells', 'Human', 'DispelMagic', 'DispelMagicTarget.mdl')),
    'pull': B(('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl')),
    'learn': B(('Abilities', 'Spells', 'Other', 'Levelup', 'LevelupCaster.mdl')),
}
WAKE = {'healon': SOUL_BY_KEY['life']['ids'], 'raisedeadon': SOUL_BY_KEY['death']['ids'],
        'curseon': SOUL_BY_KEY['water']['ids'], 'slowon': SOUL_BY_KEY['light']['ids'][1:],
        'faeriefireon': SOUL_BY_KEY['void']['ids']}
SUMMON_ORDERS = heroes12.SUMMON_ORDERS
AI_SPELLS = [
    ('A7W4', 'roar', 'stomp', 450.0, 3),
    ('A7W5', 'stomp', 'stomp', 250.0, 3),
    ('A7E2', 'carrionswarm', 'line', 700.0, 0),
    ('A7E3', 'carrionswarm', 'line', 700.0, 0),
    ('A7E4', 'monsoon', 'area', 600.0, 4),
    ('A7G4', 'resurrection', 'raise', 600.0, 1),
    ('A7U3', 'creepdevour', 'small', 400.0, 5),
    ('A7U4', 'impale', 'line', 700.0, 0),
    ('A7L4', 'sleep', 'hero', 600.0, 0),
    ('A7L5', 'charm', 'small', 700.0, 5),
    ('A7P3', 'stomp', 'stomp', 400.0, 3),
]

# the AIW layer patches these texts of Alexstrasza's script once each (lv_data.patch_alexstrasza,
# lv_data.soul_binder_script): Deathwing's script must not contain them
AIW_ANCHORS = ['    return GetHeroLevel(h) - s\nendfunction', '    elseif n > 10 then\n        set n = 10\n',
               '    if k == 7 then\n        return 10\n    endif\n    return 2 * r - 1',
               '    if k == 7 then\n        return 1\n    endif\n    return 3', "id == 'n3V1'",
               '\nfunction AX_Init takes nothing returns nothing\n', '    call TriggerAddAction(t, function AX_OnSpell)\n']


def _sub1(s, old, new):
    assert s.count(old) == 1, ('heroes13 anchor', s.count(old), old[:70])
    return s.replace(old, new, 1)


def _template():
    """heroes12.JASS for Deathwing: what the AIW layer does to Alexstrasza is built in (3 ranks of Pride at 6 / 8 / 10,
    two more points at level 20), written so that none of the AIW anchors appears; no fading naaru"""
    s = heroes12.JASS
    a = s.index('//===')
    b = s.index('\n', s.index('//===', s.index('\n', a) + 1)) + 1
    s = s[:a] + ('//===========================================================================\n'
                 '//  Deathwing: sin summons, Sin Bond, the bound Sloth, Kneel! (heroes13.py: heroes12.py, AX_ -> NX_)\n'
                 '//===========================================================================\n') + s[b:]
    s = _sub1(s, 'function AX_MaxRank takes integer k returns integer\n    if k == @VOIDK@ then\n        return 1\n'
                 '    endif\n    return 3\nendfunction',
              'function AX_MaxRank takes integer k returns integer\n    return 3\nendfunction')
    s = _sub1(s, '    if k == @VOIDK@ then\n        return 10\n    endif\n    return 2 * r - 1\n',
              '    if k == @VOIDK@ then\n        return 2 * r + 4\n    endif\n    return 2 * r - 1\n')
    s = _sub1(s, '    return GetHeroLevel(h) - s\nendfunction',
              '    set s = GetHeroLevel(h) - s\n    if GetHeroLevel(h) >= 20 then\n        set s = s + 2\n    endif\n'
              '    return s\nendfunction')
    s = _sub1(s, "    elseif id == '@N1@' or id == '@N2@' or id == '@N3@' then\n"
                 '        // the naaru model has no death animation: it fades in a burst of light\n'
                 '        call DestroyEffect(AddSpecialEffect("@FX_LIFE@", GetUnitX(u), GetUnitY(u)))\n'
                 '        call ShowUnit(u, false)\n', '')
    return s


JASS = _template()
_COMMENT_WORDS = [('Alexstrasza', 'Deathwing'), ("Al'Akir", 'Sloth'), ('Queen of Dragons', 'Aspect of Death'),
                  ('Soul Codex', 'Sin Codex'), ('Soul Bond', 'Sin Bond'), ('Anvil of the Void', 'Kneel!'),
                  ('Araz', 'Pride'), ('dragonform.py', 'blackdragon.py'), ('heroes12.py', 'heroes13.py'),
                  ('souls', 'sins'), ('soul', 'sin'), (' her ', ' his '), (' she ', ' he ')]


def _rename(s):
    """AX_ -> NX_ (AX_Queen -> NX_Aspect, AX_IsAlex -> NX_IsWing); the comments speak of him"""
    s = re.sub(r'\bAX_', 'NX_', s).replace('NX_Queen', 'NX_Aspect').replace('NX_IsAlex', 'NX_IsWing')
    out = []
    for ln in s.split('\n'):
        if ln.lstrip().startswith('//'):
            for a, b in _COMMENT_WORDS:
                ln = ln.replace(a, b)
        out.append(ln)
    return '\n'.join(out)


SN = r'''//===========================================================================
//  Deathwing at hero level @LEVEL@: Sin Binder (@BINDER@, a Channel button inside the Sin Codex; heroes13.py, the mirror
//  of the AIW layer's Soul Binder, _aiw_src/sb_code.j).  Hidden for every player (SetPlayerAbilityAvailable) until that
//  player's Deathwing reaches level @LEVEL@.  Each cast calls every awakened sin (k = 1 wrath .. 7 pride) that has no
//  living bound copy, at its current rank and with no time limit; k = 6 (Sloth) is the bound sin NX_LightMake already
//  keeps, it is only remade at once.  Once he has cast it, the damage he takes is split evenly between him and his
//  living bound sins (life taken straight from the sins, so no damage event or armour runs twice).
//  SN_HT, key = hero:  0 = has bound sins (cast once), 1 = told about the skill, k (1..7) = bound sin
//===========================================================================
function SN_Type takes integer k, integer r returns integer
    if r <= 0 then
        return 0
@TYPES@    endif
    return 0
endfunction

function SN_Alive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405
endfunction

// the bound sin k of a hero (k = 6: his Sloth)
function SN_Soul takes unit h, integer k returns unit
    if k == 6 then
        return LoadUnitHandle(NX_HT, GetHandleId(h), 0)
    endif
    return LoadUnitHandle(SN_HT, GetHandleId(h), k)
endfunction

function SN_Make takes unit h, integer k, real x, real y, real f returns nothing
    local unit s = CreateUnit(GetOwningPlayer(h), SN_Type(k, NX_Rank(h, k)), x, y, GetUnitFacing(h))
    call SetWidgetLife(s, RMaxBJ(1.0, f * GetUnitState(s, UNIT_STATE_MAX_LIFE)))
    if k == 7 then
        call DestroyEffect(AddSpecialEffect("@FX_VOID@", x, y))
    else
        call DestroyEffect(AddSpecialEffect(NX_Fx(GetUnitTypeId(s)), x, y))
    endif
    call SaveUnitHandle(SN_HT, GetHandleId(h), k, s)
    call NX_Wake(s)
    set s = null
endfunction

// true when an awakened sin has no living bound copy
function SN_Missing takes unit h returns boolean
    local integer k = 1
    loop
        exitwhen k > 7
        if NX_Rank(h, k) > 0 and not SN_Alive(SN_Soul(h, k)) then
            return true
        endif
        set k = k + 1
    endloop
    return false
endfunction

function SN_Call takes unit h returns nothing
    local integer k = 1
    local real a
    if GetWidgetLife(h) <= 0.405 then
        return
    endif
    call SaveBoolean(SN_HT, GetHandleId(h), 0, true)
    loop
        exitwhen k > 7
        if NX_Rank(h, k) > 0 and not SN_Alive(SN_Soul(h, k)) then
            if k == 6 then
                call NX_LightMake(h)
            else
                set a = (GetUnitFacing(h) + 51.4 * k) * bj_DEGTORAD
                call SN_Make(h, k, GetUnitX(h) + 220.0 * Cos(a), GetUnitY(h) + 220.0 * Sin(a), 1.0)
            endif
        endif
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("@FX_LINK@", h, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("@FX_CALL@", h, "origin"))
endfunction

function SN_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == '@BINDER@' then
        call SN_Call(GetTriggerUnit())
    endif
endfunction

// the damage Deathwing takes (in every form) is split evenly between him and his living bound sins
function SN_OnDamage takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer k
    local integer n = 0
    local real d
    local real share
    local unit s
    if not NX_IsWing(h) or not LoadBoolean(SN_HT, GetHandleId(h), 0) then
        set h = null
        return
    endif
    set d = GetEventDamage()
    if d > 0.0 then
        set k = 1
        loop
            exitwhen k > 7
            if SN_Alive(SN_Soul(h, k)) then
                set n = n + 1
            endif
            set k = k + 1
        endloop
    endif
    if n > 0 then
        set share = d / I2R(n + 1)
        call BlzSetEventDamage(share)
        set k = 1
        loop
            exitwhen k > 7
            set s = SN_Soul(h, k)
            if SN_Alive(s) then
                if GetWidgetLife(s) - share > 0.405 then
                    call SetWidgetLife(s, GetWidgetLife(s) - share)
                else
                    call KillUnit(s)
                endif
            endif
            set k = k + 1
        endloop
    endif
    set h = null
    set s = null
endfunction

// once a second for every Deathwing: unlock the button at level @LEVEL@, keep the bound sins at his current ranks, and
// let a computer player (or the trial's Deathwing) call his fallen sins back by himself
function SN_TickOne takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer hid = GetHandleId(h)
    local player p = GetOwningPlayer(h)
    local integer k = 1
    local integer want
    local unit s
    if GetUnitTypeId(h) == 0 or GetHeroLevel(h) < @LEVEL@ then
        set h = null
        set p = null
        return
    endif
    call SetPlayerAbilityAvailable(p, '@BINDER@', true)
    if not LoadBoolean(SN_HT, hid, 1) then
        call SaveBoolean(SN_HT, hid, 1, true)
        call DisplayTextToPlayer(p, 0, 0, "@MSG_OPEN@")
    endif
    loop
        exitwhen k > 7
        if k != 6 then
            set s = LoadUnitHandle(SN_HT, hid, k)
            set want = SN_Type(k, NX_Rank(h, k))
            if SN_Alive(s) and GetUnitTypeId(s) != want then
                // a new rank (or the codex was reset): the bound sin follows it
                if want != 0 then
                    call SN_Make(h, k, GetUnitX(s), GetUnitY(s), GetWidgetLife(s) / GetUnitState(s, UNIT_STATE_MAX_LIFE))
                else
                    call RemoveSavedHandle(SN_HT, hid, k)
                endif
                call DestroyEffect(AddSpecialEffect("@FX_RELEASE@", GetUnitX(s), GetUnitY(s)))
                call RemoveUnit(s)
            endif
        endif
        set k = k + 1
    endloop
    // (a trial's Deathwing, Neutral Hostile - deathwing.py: from @BIND_PCT@% of his life)
    if GetPlayerController(p) != MAP_CONTROL_USER and GetWidgetLife(h) > 0.405 and GetUnitTypeId(h) == '@HERO@' and SN_Missing(h) then
        if BlzGetUnitAbilityCooldownRemaining(h, '@BINDER@') <= 0.0 and (GetPlayerId(p) < bj_MAX_PLAYERS or GetWidgetLife(h) <= @BIND_AT@ * GetUnitState(h, UNIT_STATE_MAX_LIFE)) then
            call IssueImmediateOrder(h, "@ORDER@")
        endif
    endif
    set h = null
    set p = null
    set s = null
endfunction

function SN_Tick takes nothing returns nothing
    call ForGroup(NX_Heroes, function SN_TickOne)
endfunction

function SN_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set SN_HT = InitHashtable()
    loop
        exitwhen i >= bj_MAX_PLAYERS
        call SetPlayerAbilityAvailable(Player(i), '@BINDER@', false)
        set i = i + 1
    endloop
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function SN_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function SN_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function SN_Tick)
    set t = null
endfunction

'''


def _sn_jass():
    types_ = ''.join("    elseif k == %d then\n        return '%s' + r - 1\n" % (k, SOUL_BY_KEY[s_[0]]['ids'][0])
                     for k, s_ in enumerate(SOUL_ORDER, 1) if s_[0] != 'light')
    for s_ in SOULS:
        ids = s_['ids']
        assert all(ids[i][:3] == ids[0][:3] and ord(ids[i][3]) == ord(ids[0][3]) + i for i in range(len(ids))), ids
    rep = {
        '@TYPES@': types_, '@LEVEL@': str(BINDER_LEVEL), '@BINDER@': BINDER, '@HERO@': HERO, '@ORDER@': BINDER_ORDER,
        '@BIND_AT@': '%.2f' % deathwing.BIND_AT, '@BIND_PCT@': '%d' % (deathwing.BIND_AT * 100),
        '@FX_VOID@': FX['void'].replace(B1, BS), '@FX_RELEASE@': FX['release'].replace(B1, BS),
        '@FX_LINK@': BS.join(('Abilities', 'Spells', 'Orc', 'SpiritLink', 'SpiritLinkTarget.mdl')),
        '@FX_CALL@': BS.join(('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl')),
        '@MSG_OPEN@': '|cffffcc00Deathwing|r has become the |cff9070ffSin Binder|r: open the |cffffcc00Sin Codex|r '
                      '(O) to unleash his sins for good.',
    }
    s = SN
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s


def jass_text():
    """NX_ (Deathwing) and SN_ (Sin Binder); after heroes12's AX_ code, before deathwing.py's DW_ code"""
    s = _rename(jass()) + _sn_jass()
    for a in AIW_ANCHORS:
        assert a not in s, ('AIW anchor in the NX_ script', a[:60])
    bad = [ln for ln in s.splitlines() if re.search(r'\bAX_', ln) or 'Alexstrasza' in ln]
    assert not bad, bad[:5]
    return s


def globals_text():
    g = re.sub(r'\bAX_', 'NX_', heroes12.GLOBALS).replace('NX_Queen', 'NX_Aspect')
    g = g.replace('Alexstrasza (heroes12.py)', 'Deathwing (heroes13.py)')
    return g + '    hashtable SN_HT = null\n'


INIT = '    call NX_Init()\n    call SN_Init()\n'


def dragon_globals():
    return blackdragon.GLOBALS_TEXT


def dragon_jass():
    return blackdragon.dragon_jass(CODEX)


DRAGON_INIT = blackdragon.INIT
