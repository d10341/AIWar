"""Alexstrasza the Life-Binder: an elemental soul summoner (Hall of Light).

Model (2026-12-11): the Visage of "Alexstrasza [The Life-Binder] - Red Dragon" by Dartz (Blizzard Entertainment),
the user's pick as the most beautiful model of that pack (before: "10.0 Alexstrasza" by Lazyman).  It is a melee
model (staff swings): its melee attacks become 'Cinematic ...' (never played, slim.py drops them) and three of its
throwing spells ('Spell 2', 'Spell 3', 'Spell Throw') become 'Attack 1-3', so she hurls her fire bolt at range.  The
pack's Dragon model is her Dragon Form (dragonform.py, the Queen of Dragons only).  The souls are models by Zenonoth
(Blizzard Entertainment) - Al'Akir, Wrath of Azshara, Lady Deathwhisper, Naaru (White), Neptulon, Ragnaros and
Forgeweaver Araz.  All are the user's own downloads, read as data only.  Six soul models are MDX 1000 (Reforged format): mdxdown.downgrade() rewrites them as version 800
when the map is built (the files on disk are not touched) and lists their sequences in time order (the downloads list
Attack after sequences that start later, and the souls fought without moving in the 1.31 game).  An earlier
conversion of a model from the same author (Salhadaar, its sequences out of order too) stood frozen in game, so every
soul keeps a built-in fallback model: set USE_OWN[soul] = False to use it.
Every texture is imported under war3mapImported\\Souls\\<soul>\\ (the models are patched to match), so the generic
texture names of the downloads (ember.blp, glow.blp...) never clash.

Seven souls, the six elements with 3 ranks each (points go where the player likes; rank I / II / III at hero level
1 / 3 / 5), the Void at level 10.  Warcraft III 1.24 shows at most 5 hero abilities in the skill menu (the 6th and
later are ignored), so Alexstrasza has NO hero abilities: the SOUL CODEX (a spell book on the button of the skill
menu, hotkey O) holds 7 "awaken / raise" buttons (Channel, each with its own order) and she gets one soul point per
hero level (points = level - ranks owned; the engine's own skill points are kept at 0 so its learn button never shows).
Awakening adds the summon as a unit ability (UnitAddAbility, then SetUnitAbilityLevel for ranks II / III).
Command card: Q W E R on the bottom row, D F in the middle, the codex where the learn button would be.
  Q Soul of Fire     (Summon Bear)          Ragnaros: melee bruiser, physical damage, cleaving blows
  W Soul of Water    (Water Elemental)      Neptulon: ranged caster, magic damage
  E Soul of Life     (Summon Hawk)          Naaru: healer, revives fallen allies at rank III
  D Soul of Death    (Feral Spirit, 1 unit) Lady Deathwhisper: raises skeletons and ghouls from corpses
  F Soul of Shadow   (Summon Quilbeast)     Wrath of Azshara: invisible assassin and watcher (True Sight), 90 s
  T Soul of Light    (no button)            Al'Akir: bound companion carrying auras; re-forms 30 s after he falls
  R Soul of the Void (Inferno, ultimate)    Forgeweaver Araz: 3000 hp titan, aura, autocast brand, anvil slam
Soul Bond: at most 3 souls of Fire, Water, Life, Death and Shadow at once (written for 1.24: calling a fourth
releases the oldest).  Al'Akir, Araz and the raised skeletons / ghouls are not counted.
Every soul's autocast skills are switched on when it appears; the manual ones are for the player to trigger.
A Tome of Retraining used by her returns every soul point.
Queen of Dragons (won the trial of Deathwing, deathwing.py): Dragon Form in the codex (G), 120 s as the Dragonqueen
(dragonform.py); her soul buttons and the codex wait, greyed and hidden, until she takes her own form again.
"""
import os
import struct

import deathwing
import dragonform
import heroes6

MODEL_DIR = os.environ.get('MAPGEN_ALEXSTRASZA', os.path.join(dragonform.PACK, 'Alexstrasza The Life-Binder - Visage'))
SOUL_DIR = os.environ.get('MAPGEN_SOULS', r'E:\War3\Model\Golem')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
HERO = 'H0AL'
assert (deathwing.HERO, deathwing.DUMMY) == (HERO, heroes6.DUMMY)
HEROES = [(HERO, 'Alexstrasza'), ('H0DW', 'Deathwing')]     # Deathwing: heroes13.HERO (asserted there)
NS = 'war3mapImported' + B1 + 'Alexstrasza' + B1
MODEL = NS + 'Alexstrasza.mdx'
HERO_MDX = 'AlexstraszaVisage.mdx'
assert dragonform.NS == NS and dragonform.HERO == HERO
# (sequence in the download, name in the map), in this order: the melee staff swings go, three throws are her attack
HERO_RENAMES = ([('Attack %d' % i, 'Cinematic Attack %d' % i) for i in range(1, 7)]
                + [('Attack Slam %d' % i, 'Cinematic Attack Slam %d' % i) for i in range(1, 4)]
                + [('Attack Walk Stand Spin', 'Cinematic Attack Walk Stand Spin'),
                   ('Spell 2', 'Attack 1'), ('Spell 3', 'Attack 2'), ('Spell Throw', 'Attack 3')])
SOUL_CAP = 3
RESPAWN = 30.0
GROW = (1.0, 1.08, 1.16)                       # model scale of the soul ranks I / II / III
RANK = ('I', 'II', 'III')
# Deathwing (heroes13.py) runs the same machinery: the generic functions below read only module globals, so heroes13
# adopts them (heroes13._adopt) with its own globals - keep hero-specific words in these constants, not in the code
IMPORT_DIR = 'Souls'                           # war3mapImported\<IMPORT_DIR>\<soul archive name>\
ICON_PREFIX = 'BTNSoul'                        # imported boss icons: BTN<..>/DISBTN<..> + archive name
CAP2 = deathwing.CAP2                          # bond for the trial's winner
DRAGON, FLYER = dragonform.DRAGON, dragonform.FLYER
BOOK_EXTRA = [dragonform.BTN]                  # more buttons in the codex (the Dragon Form; the AIW layer adds A4B0)
CODEX_NAME = 'Soul Codex'
CODEX_ART = P + 'BTNSpellBookBLS.blp'
BOND_NAME = 'Soul Bond'
POINT_WORD = 'soul point'
CODEX_DESC = ('Alexstrasza earns a |cffffcc00soul point|r with every level and spends it here to awaken a soul or raise '
              'it to its next rank: rank II needs hero level 3, rank III level 5, and the Soul of the Void level 10. '
              'Every elemental soul has 3 ranks - spend the points as you like.')
GHOUL_NAME, GHOUL_DESC = 'Risen Ghoul', 'A ghoul raised by Lady Deathwhisper.'
# words of the JASS messages (@T_<key>@)
TEXT = {
    'FORM': 'Alexstrasza awakens souls in her own form only.',
    'NOPTS': 'No soul points left - Alexstrasza earns one with every level.',
    'HINT1': '|cffffcc00Alexstrasza|r has ',
    'HINT2': ' soul point(s): open the |cffffcc00Soul Codex|r (O) to awaken a soul.',
    'RESET': "Alexstrasza's souls return to the codex - every soul point is free again.",
    'THE': 'The soul',
}

# soul ->(folder in SOUL_DIR, model file, archive name, icon in assets\<folder> or None, model scale,
#          built-in fallback model, fallback scale, built-in icon)
MODELS = {
    'fire': ('Ragnaros', 'ragnaros.mdx', 'Ragnaros', 'BOSSRagnaros', 1.0,
             'Units' + B1 + 'Creeps' + B1 + 'HeroFlameLord' + B1 + 'HeroFlameLord.mdl', 1.0, 'BTNHeroAvatarOfFlame'),
    'water': ('Neptulon', 'neptulon.mdx', 'Neptulon', None, 0.9,
              'Units' + B1 + 'Creeps' + B1 + 'SeaElemental' + B1 + 'SeaElemental.mdl', 1.2, 'BTNSeaElemental'),
    'life': ('Naaru COLOR VARIATIONS' + B1 + 'Naaru (White)', 'NaaruWhite.mdx', 'Naaru', None, 0.55,
             'Units' + B1 + 'NightElf' + B1 + 'Wisp' + B1 + 'Wisp.mdl', 2.0, 'BTNResurrection'),
    'death': ('Lady Deathwhisper', 'lady-deathwhisper.mdx', 'Deathwhisper', 'BOSSLadyDeathwhisper', 0.7,
              'Units' + B1 + 'Undead' + B1 + 'Banshee' + B1 + 'Banshee.mdl', 1.3, 'BTNBanshee'),
    'shadow': ('Wrath of Azshara', 'wrath-of-azshara.mdx', 'WrathOfAzshara', None, 0.85,
               'Units' + B1 + 'Undead' + B1 + 'Shade' + B1 + 'Shade.mdl', 1.3, 'BTNShade'),
    'light': ('AlAkir', 'alakir.mdx', 'AlAkir', 'BOSSALAkir', 0.9,
              'Units' + B1 + 'NightElf' + B1 + 'SpiritOfVengeance' + B1 + 'SpiritOfVengeance.mdl', 1.0,
              'BTNSpiritOfVengeance'),
    'void': ('Forgeweaver Araz', 'forgeweaver-araz.mdx', 'Araz', 'BOSSForgeweaverAraz', 1.5,
             'Units' + B1 + 'Demon' + B1 + 'Infernal' + B1 + 'Infernal.mdl', 1.3, 'BTNInfernal'),
}
USE_OWN = {k: True for k in MODELS}


def soul_model(key):
    return 'war3mapImported' + B1 + IMPORT_DIR + B1 + MODELS[key][2] + '.mdx'


def soul_icon(key, h12):
    """imported boss icon of the soul if it is there, else a built-in one"""
    own = MODELS[key][3]
    if own and (h12 or {}).get(P + ICON_PREFIX + MODELS[key][2] + '.blp'):
        return P + ICON_PREFIX + MODELS[key][2] + '.blp'
    return P + MODELS[key][7] + '.blp'


# ---------------------------------------------------------------------------------------------------------------
#  souls (unit types): per rank I / II / III
# ---------------------------------------------------------------------------------------------------------------
GHOUL = 'n3G1'
SOULS = [
    dict(key='fire', base='nlv3', ids=('n3R1', 'n3R2', 'n3R3'), name='Ragnaros', hp=(650, 900, 1150), armor=(0, 1, 2),
         dmg=((29, 1, 7), (40, 1, 9), (53, 1, 11)), cd=2.0, rng=128, atk='normal', weap='normal', dpt=0.8, bsw=0.6,
         mana=(0, 150, 150), move=300, mvt='foot', lvl=(4, 5, 6), def_='large',
         abil=(('A3R1',), ('A3R2', 'A3R4'), ('A3R3', 'A3R4', 'A3R5')), summoned=True,
         desc='Ragnaros, the soul of fire.'),
    dict(key='water', base='nsel', ids=('n3N1', 'n3N2', 'n3N3'), name='Neptulon', hp=(450, 600, 800), armor=(0, 1, 2),
         dmg=((26, 1, 8), (37, 1, 9), (50, 1, 11)), cd=2.0, rng=600, atk='magic', weap='missile', dpt=0.8, bsw=0.6,
         mana=(200, 300, 400), move=290, mvt='amph', lvl=(4, 5, 6), def_='medium',
         abil=(('A3N1',), ('A3N1', 'A3N2'), ('A3N1', 'A3N3', 'A3N4')), summoned=True,
         desc='Neptulon, the soul of water.'),
    dict(key='life', base='ewsp', ids=('n3L1', 'n3L2', 'n3L3'), name='Naaru', hp=(450, 600, 750), armor=(1, 2, 3),
         dmg=((11, 1, 4), (15, 1, 6), (19, 1, 8)), cd=2.0, rng=500, atk='magic', weap='missile', dpt=0.3, bsw=0.3,
         mana=(250, 350, 450), move=270, mvt='hover', lvl=(4, 5, 6), def_='medium',
         missile=B1.join(('Abilities', 'Weapons', 'PriestMissile', 'PriestMissile.mdl')),
         abil=(('A3L1',), ('A3L2', 'A3L3'), ('A3L2', 'A3L3', 'A3L4')), summoned=True,
         desc='A naaru, the soul of life.'),
    dict(key='death', base='uban', ids=('n3D1', 'n3D2', 'n3D3'), name='Lady Deathwhisper', hp=(500, 650, 800),
         armor=(0, 1, 2), dmg=((17, 1, 6), (24, 1, 8), (32, 1, 10)), cd=1.8, rng=550, atk='magic', weap='missile',
         dpt=0.45, bsw=0.5, mana=(250, 350, 450), move=280, mvt='hover', lvl=(4, 5, 6), def_='medium',
         abil=(('A3D1',), ('A3D2', 'A3D3'), ('A3D2', 'A3D3', 'A3D4')), summoned=True,
         desc='Lady Deathwhisper, the soul of death.'),
    dict(key='shadow', base='nmyr', ids=('n3S1', 'n3S2', 'n3S3'), name='Wrath of Azshara', hp=(400, 550, 700),
         armor=(0, 1, 2), dmg=((22, 1, 6), (32, 1, 8), (42, 1, 10)), cd=1.8, rng=128, atk='normal', weap='normal',
         dpt=0.8, bsw=0.6, mana=(0, 150, 200), move=320, mvt='amph', lvl=(4, 5, 6), def_='medium', sight=1400,
         abil=(('A3S6', 'A3S7', 'A3S1'), ('A3S6', 'A3S7', 'A3S2', 'A3S4'), ('A3S6', 'A3S7', 'A3S3', 'A3S4', 'A3S5')),
         summoned=True, desc='The Wrath of Azshara, the soul of shadow.'),
    dict(key='light', base='espv', ids=('n3A1', 'n3A2', 'n3A3'), name="Al'Akir", hp=(500, 650, 800), armor=(2, 3, 4),
         dmg=((18, 1, 6), (25, 1, 8), (33, 1, 10)), cd=2.0, rng=500, atk='normal', weap='missile', dpt=0.8, bsw=0.6,
         mana=(200, 300, 400), move=300, mvt='hover', lvl=(4, 5, 6), def_='large',
         missile=B1.join(('Abilities', 'Weapons', 'FarseerMissile', 'FarseerMissile.mdl')),
         abil=(('A3A1',), ('A3A2', 'A3A4'), ('A3A3', 'A3A4', 'A3A5')), summoned=False,
         desc="Al'Akir, the soul of light, bound to Alexstrasza."),
    dict(key='void', base='ninf', ids=('n3V1',), name='Forgeweaver Araz', hp=(3000,), armor=(8,), dmg=((70, 1, 20),),
         cd=1.6, rng=150, atk='chaos', weap='normal', dpt=0.6, bsw=0.5, mana=(300,), move=300, mvt='foot', lvl=(10,),
         def_='large', abil=(('A3V4', 'A3V1', 'A3V2', 'A3V3'),), summoned=True,
         desc='Forgeweaver Araz, the soul of the void.'),
]
SOUL_BY_KEY = {s['key']: s for s in SOULS}
TIMED = [u for s in SOULS if s['key'] not in ('light', 'void') for u in s['ids']]     # counted by the Soul Bond

# ---------------------------------------------------------------------------------------------------------------
#  abilities of the souls: (id, base, name, hotkey or '', (x, y), tip, {field: value})
# ---------------------------------------------------------------------------------------------------------------
SA = [
    # Ragnaros
    ('A3R1', 'ACce', 'Molten Hammer', '', (0, 2), 'Each blow cleaves 25% of its damage to enemies near the target.',
     {'nca1': 0.25, 'aare': 150.0}),
    ('A3R2', 'ACce', 'Molten Hammer', '', (0, 2), 'Each blow cleaves 35% of its damage to enemies near the target.',
     {'nca1': 0.35, 'aare': 150.0}),
    ('A3R3', 'ACce', 'Molten Hammer', '', (0, 2), 'Each blow cleaves 45% of its damage to enemies near the target.',
     {'nca1': 0.45, 'aare': 175.0}),
    ('A3R4', 'ACbl', "Firelord's Fury", 'W', (1, 2),
     'Sets an ally ablaze with fury (Bloodlust): +30% attack speed and +20% movement speed for 30 seconds. '
     'Autocast.', {'Blo1': 0.3, 'Blo2': 0.2, 'adur': 30.0, 'ahdu': 30.0, 'amcs': 50, 'acdn': 10.0, 'aran': 600.0}),
    ('A3R5', 'AOws', 'Sulfuras Smash', 'E', (2, 2),
     'Slams Sulfuras into the ground: 100 damage and a 2 second stun to enemies within 250 (1 second on heroes).',
     {'Wrs1': 100.0, 'aare': 250.0, 'adur': 2.0, 'ahdu': 1.0, 'amcs': 60, 'acdn': 15.0}),
    # Neptulon
    ('A3N1', 'ACsw', 'Undertow', 'Q', (0, 2),
     'Drags an enemy down: 40% slower movement and 25% slower attacks for 12 seconds (6 on heroes). Autocast.',
     {'Slo1': 0.4, 'Slo2': 0.25, 'adur': 12.0, 'ahdu': 6.0, 'amcs': 40, 'acdn': 8.0, 'aran': 600.0}),
    ('A3N2', 'ACcv', 'Crushing Wave', 'W', (1, 2),
     'Sends a wave of water through a line of enemies: 150 damage each.',
     {'Ucs1': 150.0, 'Ucs2': 1000.0, 'Ucs3': 800.0, 'Ucs4': 250.0, 'aare': 100.0, 'amcs': 75, 'acdn': 12.0,
      'aran': 700.0}),
    ('A3N3', 'ACcv', 'Crushing Wave', 'W', (1, 2),
     'Sends a wave of water through a line of enemies: 220 damage each.',
     {'Ucs1': 220.0, 'Ucs2': 1500.0, 'Ucs3': 800.0, 'Ucs4': 250.0, 'aare': 100.0, 'amcs': 75, 'acdn': 12.0,
      'aran': 700.0}),
    ('A3N4', 'ACmo', 'Maelstrom', 'E', (2, 2),
     'A storm churns over the target area for 8 seconds: 30 damage per second to enemies within 300.',
     {'Esf1': 30.0, 'Esf2': 1.0, 'aare': 300.0, 'adur': 8.0, 'ahdu': 8.0, 'amcs': 100, 'acdn': 25.0, 'aran': 600.0}),
    # Naaru
    ('A3L1', 'Ahea', 'Light of the Naaru', 'Q', (0, 2), 'Heals a wounded ally for 35 hit points. Autocast.',
     {'Hea1': 35.0, 'amcs': 5, 'acdn': 1.25, 'aran': 500.0}),
    ('A3L2', 'Ahea', 'Light of the Naaru', 'Q', (0, 2), 'Heals a wounded ally for 50 hit points. Autocast.',
     {'Hea1': 50.0, 'amcs': 5, 'acdn': 1.25, 'aran': 500.0}),
    ('A3L3', 'AChv', 'Healing Wave', 'W', (1, 2),
     'A wave of light that heals 175 hit points and jumps to 4 allies, healing 20% less each jump.',
     {'Ocl1': 175.0, 'Ocl2': 4, 'Ocl3': 0.2, 'amcs': 75, 'acdn': 10.0, 'aran': 700.0}),
    ('A3L4', 'AHre', 'Rebirth', 'E', (2, 2),
     'Brings back to life up to 2 fallen allied units (not heroes) within 600 of the Naaru, at full health.',
     {'Hre1': 2, 'aare': 600.0, 'amcs': 150, 'acdn': 60.0}),
    # Lady Deathwhisper
    ('A3D1', 'ACrd', 'Raise the Fallen', 'Q', (0, 2),
     'Raises a Skeleton Warrior and a Ghoul from a corpse; they serve for 40 seconds. Autocast.',
     {'Rai1': 1, 'Rai2': 1, 'Rai3': 'uske', 'Rai4': GHOUL, 'Raiu': 'uske', 'adur': 40.0, 'ahdu': 40.0, 'amcs': 60,
      'acdn': 10.0, 'aare': 900.0, 'aran': 600.0}),
    ('A3D2', 'ACrd', 'Raise the Fallen', 'Q', (0, 2),
     'Raises 2 Skeleton Warriors and a Ghoul from a corpse; they serve for 40 seconds. Autocast.',
     {'Rai1': 2, 'Rai2': 1, 'Rai3': 'uske', 'Rai4': GHOUL, 'Raiu': 'uske', 'adur': 40.0, 'ahdu': 40.0, 'amcs': 60,
      'acdn': 10.0, 'aare': 900.0, 'aran': 600.0}),
    ('A3D3', 'ACcs', 'Curse of Torpor', 'W', (1, 2),
     'Curses an enemy: 33% of its attacks miss for 20 seconds (10 on heroes). Autocast.',
     {'adur': 20.0, 'ahdu': 10.0, 'amcs': 40, 'acdn': 8.0, 'aran': 700.0}),
    ('A3D4', 'ACdc', 'Death Coil', 'E', (2, 2),
     'A coil of death that damages a living enemy or heals one of her undead (skeletons, ghouls): 300.',
     {'Udc1': 300.0, 'amcs': 75, 'acdn': 10.0, 'aran': 800.0}),
    # Wrath of Azshara
    ('A3S1', 'ACct', 'Assassinate', '', (0, 2), '15% chance to strike for 2.5 times the damage.',
     {'Ocr1': 15.0, 'Ocr2': 2.5}),
    ('A3S2', 'ACct', 'Assassinate', '', (0, 2), '20% chance to strike for 3 times the damage.',
     {'Ocr1': 20.0, 'Ocr2': 3.0}),
    ('A3S3', 'ACct', 'Assassinate', '', (0, 2), '25% chance to strike for 3 times the damage.',
     {'Ocr1': 25.0, 'Ocr2': 3.0}),
    ('A3S4', 'ACss', 'Shadow Strike', 'W', (1, 2),
     'Hurls a poisoned blade: 100 damage at once, then 15 damage per second for 10 seconds; the target is slowed.',
     {'Esh5': 100.0, 'Esh1': 15.0, 'adur': 10.0, 'ahdu': 10.0, 'amcs': 50, 'acdn': 10.0, 'aran': 400.0}),
    ('A3S5', 'ANbl', 'Shadow Step', 'E', (2, 2), 'Steps through the shadows to a point up to 900 away.',
     {'Ebl1': 900.0, 'Ebl2': 100.0, 'amcs': 0, 'acdn': 10.0}),
    ('A3S6', 'Apiv', 'Veil of Shadow', '', (3, 2), 'Permanently invisible to enemies without detection.', {}),
    ('A3S7', 'Adtg', 'Watcher', '', (3, 1), 'Sees invisible units within 900.', {}),
    # Al'Akir
    ('A3A1', 'ACav', 'Aura of Radiance', '', (0, 2), 'Allies within 900 gain 2 armor.', {'Had1': 2.0, 'aare': 900.0}),
    ('A3A2', 'ACav', 'Aura of Radiance', '', (0, 2), 'Allies within 900 gain 3 armor.', {'Had1': 3.0, 'aare': 900.0}),
    ('A3A3', 'ACav', 'Aura of Radiance', '', (0, 2), 'Allies within 900 gain 4 armor.', {'Had1': 4.0, 'aare': 900.0}),
    ('A3A4', 'ACif', 'Blessing of Light', 'W', (1, 2),
     'Blesses an ally (Inner Fire): +10% damage and +3 armor for 45 seconds. Autocast.',
     {'Inf1': 0.1, 'Inf2': 3, 'adur': 45.0, 'ahdu': 45.0, 'amcs': 35, 'acdn': 5.0, 'aran': 600.0}),
    ('A3A5', 'ACba', 'Aura of Clarity', '', (2, 2), 'Allies within 900 regenerate 1 extra mana per second.',
     {'Hab1': 1.0, 'aare': 900.0}),
    # Forgeweaver Araz
    ('A3V4', 'ACmi', 'Void-Forged', '', (3, 1), 'Immune to magic.', {}),
    ('A3V1', 'ACac', 'Forge Aura', '', (0, 2), 'Allies within 900 deal 20% more damage.',
     {'Cac1': 0.2, 'Ear2': 1, 'Ear3': 1, 'Ear4': 0, 'aare': 900.0}),
    ('A3V2', 'ACff', 'Void Brand', 'W', (1, 2),
     'Brands an enemy with the void: -5 armor for 20 seconds (10 on heroes). Autocast.',
     {'Fae1': 5, 'adur': 20.0, 'ahdu': 10.0, 'amcs': 25, 'acdn': 6.0, 'aran': 700.0}),
    ('A3V3', 'AOws', 'Anvil of the Void', 'E', (2, 2),
     'Drags the enemies within 400 into a slam of the void forge: 200 damage and a 2 second stun (1 second on '
     'heroes).', {'Wrs1': 200.0, 'aare': 400.0, 'adur': 2.0, 'ahdu': 1.0, 'amcs': 75, 'acdn': 15.0}),
]
ANVIL = 'A3V3'

# ---------------------------------------------------------------------------------------------------------------
#  the seven souls in codex order k = 1..7: (soul, name, hotkey, summon id or None, summon base, button (x, y),
#  mana, cooldown, duration, codex button id, codex (x, y), codex order)
# ---------------------------------------------------------------------------------------------------------------
SOUL_ORDER = [
    ('fire', 'Soul of Fire', 'Q', 'A3X1', 'ANsg', (0, 2), 125, 45, 60, 'A3C1', (0, 0), 'elementalfury'),
    ('water', 'Soul of Water', 'W', 'A3X2', 'AHwe', (1, 2), 125, 45, 60, 'A3C2', (1, 0), 'tranquility'),
    ('life', 'Soul of Life', 'E', 'A3X3', 'ANsw', (2, 2), 125, 50, 60, 'A3C3', (2, 0), 'battleroar'),
    ('death', 'Soul of Death', 'D', 'A3X4', 'AOsf', (1, 1), 125, 50, 60, 'A3C4', (0, 1), 'darkconversion'),
    ('shadow', 'Soul of Shadow', 'F', 'A3X5', 'ANsq', (2, 1), 100, 45, 90, 'A3C5', (1, 1), 'mindrot'),
    ('light', 'Soul of Light', 'T', None, None, None, 0, 0, 0, 'A3C6', (2, 1), 'magicleash'),
    ('void', 'Soul of the Void', 'R', 'A3X7', 'AUin', (3, 2), 200, 180, 75, 'A3C7', (3, 0), 'whirlwind'),
]
CODEX = 'A3C0'
LIGHT_K = 6                                   # the Light soul's rank is kept by JASS (it has no ability)
MAX_POINTS = 10
INT_TYPES = ('channelType', 'channelFlags', 'bool', 'int')       # enum fields are written as integers
BOND = ('|cffffcc00Soul Bond:|r at most 3 souls (4 for the Queen of Dragons) of Fire, Water, Life, Death and '
        'Shadow walk at her side; calling '
        'another releases the oldest.')


def _ranks(key):
    return 1 if key == 'void' else 3


def _need(key, rank):
    """hero level needed for a rank (1-based)"""
    return 10 if key == 'void' else 2 * rank - 1


def _rng(d):
    b, n, s = d
    return '%d-%d' % (b + n, b + n * s)


def _rank_text(key, lv):
    """what rank lv (0-based) of a soul brings"""
    s = SOUL_BY_KEY[key]
    hp, dmg = s['hp'][lv], _rng(s['dmg'][lv])
    g = '|cff80ff80%s|r'
    if key == 'fire':
        t = '%d hit points, %s damage, cleaves %d%% of each blow around its target.' % (hp, dmg, (25, 35, 45)[lv])
        if lv >= 1:
            t += '|n' + g % "Firelord's Fury" + ' (autocast Bloodlust): +30% attack speed, +20% movement speed.'
        if lv >= 2:
            t += '|n' + g % 'Sulfuras Smash' + ': 100 damage and a 2 second stun around him.'
    elif key == 'water':
        t = '%d hit points, %s magic damage (strong against heavy armor, weak against heroes).' % (hp, dmg)
        t += '|n' + g % 'Undertow' + ' (autocast Slow): -40% movement, -25% attack speed.'
        if lv >= 1:
            t += '|n' + g % 'Crushing Wave' + ': a wave dealing %d damage along a line.' % (150 if lv == 1 else 220)
        if lv >= 2:
            t += '|n' + g % 'Maelstrom' + ': 30 damage per second for 8 seconds in an area.'
    elif key == 'life':
        t = '%d hit points, a weak holy attack.' % hp
        t += '|n' + g % 'Light of the Naaru' + ' (autocast Heal): heals %d hit points.' % (35 if lv == 0 else 50)
        if lv >= 1:
            t += '|n' + g % 'Healing Wave' + ': heals 175 and jumps to 4 allies.'
        if lv >= 2:
            t += '|n' + g % 'Rebirth' + ': brings back up to 2 fallen allied units (once a minute).'
    elif key == 'death':
        t = '%d hit points, %s magic damage.' % (hp, dmg)
        t += '|n' + g % 'Raise the Fallen' + ' (autocast): raises %s and a Ghoul from a corpse for 40 seconds.' % (
            'a Skeleton Warrior' if lv == 0 else '2 Skeleton Warriors')
        if lv >= 1:
            t += '|n' + g % 'Curse of Torpor' + ' (autocast Curse): 33% of the target\'s attacks miss.'
        if lv >= 2:
            t += '|n' + g % 'Death Coil' + ': 300 damage to a living enemy, or heals her undead.'
    elif key == 'shadow':
        t = '%d hit points, %s damage, %s.' % (hp, dmg, ('15% chance of 2.5x damage', '20% chance of triple damage',
                                                         '25% chance of triple damage')[lv])
        t += '|n' + g % 'Veil of Shadow' + ': permanently invisible.  ' + g % 'Watcher' + ': True Sight (900).'
        if lv >= 1:
            t += '|n' + g % 'Shadow Strike' + ': 100 damage, then 15 per second for 10 seconds.'
        if lv >= 2:
            t += '|n' + g % 'Shadow Step' + ': blinks up to 900.'
    elif key == 'light':
        t = '%d hit points, %s damage.' % (hp, dmg)
        t += '|n' + g % 'Aura of Radiance' + ': allies nearby gain %d armor.' % (2, 3, 4)[lv]
        if lv >= 1:
            t += '|n' + g % 'Blessing of Light' + ' (autocast Inner Fire): +10% damage, +3 armor.'
        if lv >= 2:
            t += '|n' + g % 'Aura of Clarity' + ': allies nearby regenerate 1 extra mana per second.'
    else:
        t = ('%d hit points, %s chaos damage, 8 armor, immune to magic.|n' % (hp, dmg) + g % 'Forge Aura'
             + ': allies nearby deal 20% more damage.|n' + g % 'Void Brand' + ' (autocast): -5 armor.|n'
             + g % 'Anvil of the Void' + ': drags the enemies within 400 into a slam - 200 damage, 2 second stun.')
    return t


INTRO = {
    'fire': 'Calls |cffff8000Ragnaros|r%s, the soul of fire, to fight for 60 seconds: a melee bruiser whose hammer '
            'cleaves through crowds.',
    'water': 'Calls |cff40a0ffNeptulon|r%s, the soul of water, to fight for 60 seconds: a ranged caster whose attacks '
             'and spells deal magic damage.',
    'life': 'Calls a |cffffffc0Naaru|r%s, the soul of life, for 60 seconds: it heals her allies and, at the third '
            'level, brings the fallen back.',
    'death': 'Calls |cff80ff80Lady Deathwhisper|r%s, the soul of death, for 60 seconds: she raises skeletons and '
             'ghouls from the dead.',
    'shadow': 'Calls the |cffc080ffWrath of Azshara|r%s, the soul of shadow, for 90 seconds: an invisible assassin and '
              'watcher that sees invisible enemies.',
    'light': "Binds |cffffff80Al'Akir|r%s, the soul of light, to Alexstrasza: he follows her into battle for as long "
             'as she lives, carrying auras, and re-forms at her side 30 seconds after he falls. He is not counted by '
             'the Soul Bond.',
    'void': '|cffb080ffForgeweaver Araz|r%s, the soul of the void, crashes down at the target point (120 damage and a '
            '1 second stun) and fights for 75 seconds.',
}


def _intro(key, lv=None):
    return INTRO[key] % ('' if lv is None else ' (rank %s)' % RANK[lv])


def _tips(key, cd):
    """per-rank tooltips of a soul's summon (or of the bond, for the Light soul)"""
    levels = _ranks(key)
    tail = '' if key == 'light' else '|n|n' + (BOND + '|n' if key != 'void' else 'Not counted by the %s.|n' % BOND_NAME)
    cdt = '' if key == 'light' else '|cffffcc00Cooldown:|r %d seconds.' % cd
    return [_intro(key, lv if levels > 1 else None) + '|n|n' + _rank_text(key, lv) + tail + cdt for lv in range(levels)]


def _codex_tips(key, name, hot, cd):
    """codex button tooltips: level L <= ranks = the next rank to awaken, the last level = fully awakened"""
    per = _tips(key, cd)
    n = _ranks(key)
    out = []
    for lv in range(1, n + 1):
        verb = 'Awaken' if lv == 1 else 'Raise'
        title = '%s %s [|cffffcc00%s|r]%s' % (verb, name, hot, '' if n == 1 else ' - rank %s' % RANK[lv - 1])
        out.append((title, per[lv - 1] + '|n|n|cffffcc00Costs 1 %s. Needs hero level %d.|r' % (POINT_WORD, _need(key, lv))))
    out.append(('%s [|cffffcc00%s|r] - fully awakened' % (name, hot), per[-1]))
    return out


# ---------------------------------------------------------------------------------------------------------------
#  model preparation (the downloads are read as data only)
# ---------------------------------------------------------------------------------------------------------------
def _chunks(b):
    pos = 4
    while pos + 8 <= len(b):
        size = struct.unpack_from('<I', b, pos + 4)[0]
        yield bytes(b[pos:pos + 4]), pos + 8, size
        pos += 8 + size


def _is_blp1(path):
    with open(path, 'rb') as fh:
        return fh.read(4) == b'BLP1'


def blp_mips(data):
    """A palette BLP1 with only its full-size picture -> the same texture with the whole mipmap chain.
    1.24 draws the smaller mipmaps when a model is seen from afar; the soul textures (Reforged exports) have none, so
    the souls turned black at a distance.  Each level is the full picture shrunk (box filter on premultiplied
    colours) and mapped back onto the texture's own palette; alpha is kept at 8 bits.  Other textures are returned
    unchanged (also when PIL is missing)."""
    if data[:4] != b'BLP1' or len(data) < 1180:
        return data
    comp, abits, w, h = struct.unpack_from('<4I', data, 4)
    offs = struct.unpack_from('<16I', data, 28)
    want = min(16, max(w, h).bit_length())
    if comp != 1 or sum(1 for o in offs if o) >= want or w < 1 or h < 1:
        return data
    try:
        from PIL import Image
    except ImportError:
        return data
    n = w * h
    pal = data[156:156 + 1024]
    idx = data[offs[0]:offs[0] + n]
    raw = data[offs[0] + n:]
    if abits == 8:
        alpha = raw[:n]
    elif abits == 4:
        alpha = bytes(((raw[i >> 1] >> (4 * (i & 1))) & 15) * 17 for i in range(n))
    elif abits == 1:
        alpha = bytes(255 if raw[i >> 3] >> (i & 7) & 1 else 0 for i in range(n))
    else:
        alpha = bytes([255]) * n
    if len(idx) < n or len(alpha) < n:
        return data
    chan = [Image.frombytes('L', (w, h), idx.translate(bytes(pal[4 * i + c] for i in range(256)))) for c in (2, 1, 0)]
    img = Image.merge('RGBA', chan + [Image.frombytes('L', (w, h), alpha)]).convert('RGBa')
    palimg = Image.new('P', (1, 1))
    palimg.putpalette([pal[4 * i + c] for i in range(256) for c in (2, 1, 0)])
    levels = [idx + alpha]
    for lv in range(1, want):
        m = img.resize((max(1, w >> lv), max(1, h >> lv)), getattr(Image, 'Resampling', Image).BOX).convert('RGBA')
        q = m.convert('RGB').quantize(palette=palimg, dither=0)
        levels.append(q.tobytes() + m.getchannel('A').tobytes())
    pos = 156 + 1024
    o, s = [], []
    for lv in levels:
        o.append(pos)
        s.append(len(lv))
        pos += len(lv)
    o += [0] * (16 - len(o))
    s += [0] * (16 - len(s))
    return (b'BLP1' + struct.pack('<6I', 1, 8, w, h, 4, 1) + struct.pack('<16I', *o) + struct.pack('<16I', *s)
            + pal + b''.join(levels))


def retex(data, folder, ns):
    """texture paths that name a file of the model's folder -> ns + file name; returns (data, {archive: disk path})"""
    b = bytearray(data)
    names = {f.lower(): f for f in os.listdir(folder)}
    files = {}
    for tag, body, size in _chunks(b):
        if tag != b'TEXS':
            continue
        assert size % 268 == 0
        for i in range(size // 268):
            p = body + i * 268 + 4
            path = bytes(b[p:p + 260]).split(bytes(1))[0].decode('latin1')
            base = path.replace('/', B1).split(B1)[-1]
            real = names.get(base.lower()) if base else None
            if real is None:
                continue                                    # a texture of the game
            new = (ns + real).encode('latin1')
            assert len(new) < 260
            b[p:p + 260] = new + bytes(260 - len(new))
            files[ns + real] = os.path.join(folder, real)
    return bytes(b), files


def mask_shading(data):
    """MDX 800: drop layer shading flags 1.24 does not know (Reforged bits above 0x80)"""
    b = bytearray(data)
    for tag, body, size in _chunks(b):
        if tag != b'MTLS':
            continue
        p = body
        while p < body + size:
            inc = struct.unpack_from('<I', b, p)[0]
            q = p + 12
            assert b[q:q + 4] == b'LAYS'
            n = struct.unpack_from('<I', b, q + 4)[0]
            q += 8
            for _ in range(n):
                linc, fm, sh = struct.unpack_from('<III', b, q)
                struct.pack_into('<I', b, q + 8, sh & 0xFF)
                q += linc
            p += inc
    return bytes(b)


def shrink_pre2(data, f):
    """MDX 800: particle emitters ignore the unit scale - multiply speed, gravity, sizes (and their tracks) by f"""
    b = bytearray(data)
    scaled = (b'KP2S', b'KP2G', b'KP2W', b'KP2N')
    n = 0
    for tag, body, size in _chunks(b):
        if tag != b'PRE2':
            continue
        p = body
        while p < body + size:
            inc = struct.unpack_from('<I', b, p)[0]
            q = p + 4 + struct.unpack_from('<I', b, p + 4)[0]
            for off in (0, 12, 24, 28):
                struct.pack_into('<f', b, q + off, struct.unpack_from('<f', b, q + off)[0] * f)
            seg = q + 95
            for k in range(3):
                struct.pack_into('<f', b, seg + 4 * k, struct.unpack_from('<f', b, seg + 4 * k)[0] * f)
            t = seg + 12 + 48 + 16
            while t < p + inc:
                tg = bytes(b[t:t + 4])
                if tg[:3] != b'KP2':
                    raise ValueError('unexpected PRE2 track %r' % tg)
                cnt, it = struct.unpack_from('<II', b, t + 4)
                rec = 8 if it < 2 else 16
                if tg in scaled:
                    for i in range(cnt):
                        for k in range(1 if it < 2 else 3):
                            o = t + 16 + i * rec + 4 + 4 * k
                            struct.pack_into('<f', b, o, struct.unpack_from('<f', b, o)[0] * f)
                t += 16 + cnt * rec
            if t != p + inc:
                raise ValueError('PRE2 emitter size mismatch')
            p += inc
            n += 1
    return bytes(b), n


def rename_sequence(data, old, new):
    """sequence old under the name new, e.g. a slam that becomes the attack of a model that has none.  Renamed, not
    copied: a copy would share the interval of its source (the classic game may not play both, see
    mdxdown.sort_sequences) and would have no extents in the geosets (one per sequence)."""
    out = bytearray(data[:4])
    done = False
    for tag, body, size in _chunks(data):
        chunk = bytearray(data[body:body + size])
        if tag == b'SEQS' and not done:
            for i in range(size // 132):
                if chunk[i * 132:i * 132 + 80].split(bytes(1))[0].decode('latin1') == old:
                    nm = new.encode('latin1')
                    chunk[i * 132:i * 132 + 80] = nm + bytes(80 - len(nm))
                    done = True
                    break
        out += tag + struct.pack('<I', len(chunk)) + chunk
    if not done:
        raise ValueError('no sequence %r' % old)
    return bytes(out)


def _soul_files(key):
    """converted model + textures (+ icons) of one soul, or {} when it cannot be used"""
    import mdxdown
    folder, mdx, arc, icon, scale = MODELS[key][:5]
    d = os.path.join(SOUL_DIR, folder)
    src = os.path.join(d, mdx)
    if not USE_OWN[key] or not os.path.isfile(src):
        return {}
    with open(src, 'rb') as fh:
        data = fh.read()
    try:
        data = mdxdown.downgrade(data)
    except mdxdown.Unsupported:
        return {}
    data, tex = retex(data, d, 'war3mapImported' + B1 + 'Souls' + B1 + arc + B1)
    if not all(_is_blp1(p) for p in tex.values()):
        return {}
    data = mask_shading(data)
    if scale < 0.95:
        try:
            data, _ = shrink_pre2(data, scale)
        except ValueError:
            pass
    if key == 'void':
        # the model has only a spin attack: its slam becomes the attack (Anvil of the Void, a War Stomp, then plays
        # one of its other spell animations)
        data = rename_sequence(data, 'Spell Slam 1', 'Attack 1')
    data = mdxdown.sort_sequences(data)
    out = {soul_model(key): data}
    for a, p in tex.items():
        with open(p, 'rb') as fh:
            out[a] = blp_mips(fh.read())
    if icon:
        a = os.path.join(d, 'assets', folder)
        for pre, arcdir in (('BTN', P), ('DISBTN', PD)):
            p = os.path.join(a, pre + icon + '.blp')
            if os.path.isfile(p) and _is_blp1(p):
                with open(p, 'rb') as fh:
                    out[arcdir + pre + 'Soul' + arc + '.blp'] = fh.read()
    return out


def load():
    """Alexstrasza's model + textures and every soul that could be prepared; None without her model"""
    src = os.path.join(MODEL_DIR, HERO_MDX)
    if not os.path.isfile(src):
        return None
    with open(src, 'rb') as fh:
        data = fh.read()
    if data[:4] != b'MDLX' or data[8:12] != b'\x04\x00\x00\x00':
        return None
    import mdxdown
    import sizes
    data = mdxdown.downgrade(data)
    data, tex = retex(data, MODEL_DIR, NS)
    if not all(_is_blp1(p) for p in tex.values()):
        return None
    z = sizes.head_z(data)
    if z:
        try:
            data, _ = shrink_pre2(data, sizes.CLASSES['tall'][0] / z)
        except ValueError:
            pass
    for old, new in HERO_RENAMES:
        data = rename_sequence(data, old, new)
    data = mdxdown.sort_sequences(data)
    out = {MODEL: data}
    for a, p in tex.items():
        with open(p, 'rb') as fh:
            out[a] = blp_mips(fh.read())
    out.update(dragonform.load())
    for key in MODELS:
        out.update(_soul_files(key))
    import heroes13
    out.update(heroes13.load())          # Deathwing, his sins and his Black Dragon form (the other Aspect)
    return out


def own_souls(h12):
    return [k for k in MODELS if (h12 or {}).get(soul_model(k))]


# ---------------------------------------------------------------------------------------------------------------
#  object data
# ---------------------------------------------------------------------------------------------------------------
def w3a_entries(h12=None):
    """Alexstrasza, her trial (deathwing.py), her Dragon Form and Deathwing (heroes13.py: his sins, his Black Dragon
    form, his trophy)"""
    import heroes13
    return codex_w3a(h12) + deathwing.w3a_entries() + dragonform.w3a_entries() + heroes13.w3a_entries(h12)


def codex_w3a(h12=None):
    """the summons, the codex buttons, the codex and the souls' own abilities (generic: heroes13 adopts it)"""
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        typ = 0 if m['type'] in INT_TYPES else abilities.TYPE.get(m['type'], 3)
        return (fid, typ, lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    # the summons: unit abilities the codex adds to her (rank = ability level)
    for key, name, hot, nid, base, pos, mana, cd, dur, cid, cpos, order in SOUL_ORDER:
        if not nid:
            continue
        levels = _ranks(key)
        per = _tips(key, cd)
        art = soul_icon(key, h12)
        ms = [F('anam', name), F('ahky', hot), F('abpx', pos[0]), F('abpy', pos[1]), F('aher', 0), F('alev', levels),
              F('aart', art)]
        s = SOUL_BY_KEY[key]
        for lv in range(1, levels + 1):
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Rank %s|r]' % (name, hot, RANK[lv - 1]), lv),
                   F('aub1', per[lv - 1], lv), F('amcs', mana, lv), F('acdn', float(cd), lv)]
            uid = s['ids'][lv - 1]
            if base == 'AUin':          # Inferno: duration = the impact stun; Uin2 = how long the summon stays
                ms += [F('Uin1', 120.0, lv), F('Uin2', float(dur), lv), F('Uin3', 1.0, lv), F('Uin4', uid, lv),
                       F('adur', 1.0, lv), F('ahdu', 1.0, lv), F('aare', 250.0, lv), F('aran', 900.0, lv)]
                continue
            ms += [F('adur', float(dur), lv), F('ahdu', float(dur), lv)]
            if base == 'AOsf':
                ms += [F('Osf1', uid, lv), F('Osf2', 1, lv)]
            else:
                ms += [F('Hwe1', uid, lv), F('Hwe2', 1, lv)]
        out.append((base, nid, ms))
    # the codex buttons (Channel, no target, visible, each with its own order); level = next rank to awaken
    for key, name, hot, nid, base, pos, mana, cd, dur, cid, cpos, order in SOUL_ORDER:
        tips = _codex_tips(key, name, hot, cd)
        art = soul_icon(key, h12)
        ms = [F('anam', 'Codex: ' + name), F('ahky', hot), F('abpx', cpos[0]), F('abpy', cpos[1]), F('aher', 0),
              F('alev', len(tips)), F('aart', art), F('aani', '')]
        for lv, (title, tip) in enumerate(tips, 1):
            ms += [F('atp1', title, lv), F('aub1', tip, lv), F('amcs', 0, lv), F('acdn', 0.0, lv),
                   F('Ncl1', 0.0, lv), F('Ncl2', 0, lv), F('Ncl3', 1, lv), F('Ncl4', 0.0, lv), F('Ncl5', 0, lv),
                   F('Ncl6', order, lv)]
        out.append(('ANcl', cid, ms))
    # the codex itself: a spell book on the learn button; its level shows the soul points (level - 1)
    book = ','.join([s[9] for s in SOUL_ORDER] + BOOK_EXTRA)
    ms = [F('anam', CODEX_NAME), F('ahky', 'O'), F('abpx', 3), F('abpy', 1), F('aher', 0),
          F('alev', MAX_POINTS + 1), F('aart', CODEX_ART)]
    for lv in range(1, MAX_POINTS + 2):
        n = lv - 1
        ms += [F('atp1', '%s [|cffffcc00O|r] - |cffffcc00%d|r %s%s' % (CODEX_NAME, n, POINT_WORD, '' if n == 1 else 's'),
                 lv),
               F('aub1', CODEX_DESC + '|n|n' + BOND, lv),
               F('spb1', book, lv), F('spb2', 0, lv), F('spb3', book.count(',') + 1, lv),
               F('spb4', book.count(',') + 1, lv),
               F('spb5', 'spellbook', lv)]
    out.append(('Aspb', CODEX, ms))
    for nid, base, name, hot, (x, y), tip, fields in SA:
        ms = [F('anam', name), F('alev', 1), F('aher', 0), F('abpx', x), F('abpy', y),
              F('atp1', name + (' [|cffffcc00%s|r]' % hot if hot else ''), 1), F('aub1', tip, 1)]
        if hot:
            ms.append(F('ahky', hot))
        for fid, v in fields.items():
            ms.append(F(fid, v, 1) if leveled(fid) else F(fid, v))
        out.append((base, nid, ms))
    return out


def soul_units(h12=None):
    """the souls of every rank and the ghoul (generic: heroes13 adopts it)"""
    h12 = h12 or {}
    out = []
    for s in SOULS:
        key = s['key']
        own = bool(h12.get(soul_model(key)))
        mdl = soul_model(key)[:-4] + '.mdl' if own else MODELS[key][5]
        scale = MODELS[key][4] if own else MODELS[key][6]
        icon = soul_icon(key, h12)
        for lv, uid in enumerate(s['ids']):
            b, n, sd = s['dmg'][lv]
            name = s['name'] + ('' if len(s['ids']) == 1 else ' (rank %s)' % RANK[lv])
            ms = [('unam', 3, name), ('utip', 3, name), ('ides', 3, s['desc']), ('umdl', 3, mdl),
                  ('usca', 1, round(scale * GROW[lv], 3)), ('uico', 3, icon), ('uhpm', 0, s['hp'][lv]),
                  ('udef', 0, s['armor'][lv]), ('udty', 3, s['def_']), ('ua1b', 0, b), ('ua1d', 0, n), ('ua1s', 0, sd),
                  ('ua1c', 2, s['cd']), ('ua1r', 0, s['rng']), ('uacq', 2, float(max(s['rng'], 500))),
                  ('ua1t', 3, s['atk']), ('ua1w', 3, s['weap']), ('udp1', 2, s['dpt']), ('ubs1', 2, s['bsw']),
                  ('umpm', 0, s['mana'][lv]), ('umpi', 0, s['mana'][lv]),
                  ('umpr', 2, (2.0 if key == 'void' else 1.0) if s['mana'][lv] else 0.0),
                  ('umvs', 0, s['move']), ('umvt', 3, s['mvt']), ('uabi', 3, ','.join(s['abil'][lv])), ('ufoo', 0, 0),
                  ('ulev', 0, s['lvl'][lv]), ('uhrt', 3, 'always'), ('ucpt', 2, 0.4), ('ucbs', 2, 0.5)]
            if s.get('missile'):
                ms += [('ua1m', 3, s['missile']), ('ua1z', 0, 900)]
            if s['summoned']:
                ms.append(('utyp', 3, 'summoned'))
            if s.get('sight'):
                ms += [('usid', 0, s['sight']), ('usin', 0, s['sight'])]
            if key == 'life':        # wisp base: give it an attack
                ms += [('uaen', 0, 1), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('umvh', 2, 0.0)]
            out.append((s['base'], uid, ms))
    out.append(('ugho', GHOUL, [('unam', 3, GHOUL_NAME), ('utip', 3, GHOUL_NAME), ('ufoo', 0, 0),
                                ('uabi', 3, 'Acan'), ('uhrt', 3, 'always'), ('ides', 3, GHOUL_DESC)]))
    return out


def units(h12=None):
    """Alexstrasza, her souls, her trial's units, her dragon forms and Deathwing (heroes13.py)"""
    import heroes13
    h12 = h12 or {}
    out = soul_units(h12)
    icon = dragonform.icon(h12, 'Visage')
    stats = [('ustr', 0, 17), ('uagi', 0, 14), ('uint', 0, 21), ('ustp', 2, 2.0), ('uagp', 2, 1.3), ('uinp', 2, 2.8),
             ('upra', 3, 'INT')]
    hero = [
        ('unam', 3, 'Life-Binder'), ('upro', 3, 'Alexstrasza'), ('utip', 3, 'Hire |cffffcc00Alexstrasza|r'),
        ('utub', 3, 'Alexstrasza the Life-Binder calls the souls of the elements to fight beside her: a ranged '
                    'summoner with seven souls, each fighting its own way. She learns them from her |cffffcc00Soul '
                    'Codex|r (O) with a soul point per level; every elemental soul has 3 ranks - spend the points as '
                    'you like. At most 3 souls of Fire, Water, Life, Death and Shadow at once.|n|nSouls: Fire '
                    "(Ragnaros), Water (Neptulon), Life (Naaru), Death (Lady Deathwhisper), Shadow (Wrath of Azshara), "
                    "Light (Al'Akir, bound to her) and the Void (Forgeweaver Araz, ultimate).|nLevel 10: the "
                    'trial of Deathwing - the Queen of Dragons can take her true shape (Dragon Form, 120 seconds).'),
        ('umdl', 3, MODEL[:-4] + '.mdl'), ('usca', 1, 0.45), ('uico', 3, icon), ('ussi', 3, icon),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'RedDragonBreath', 'RedDragonMissile.mdl'))), ('ua1z', 0, 900),
        ('uhab', 3, ''), ('uabi', 3, 'AInv,' + CODEX), ('ufoo', 0, 5), ('urac', 3, 'human'),
        ('ubpx', 0, 0), ('ubpy', 0, 0),
        ('ua1b', 0, 0), ('udef', 0, 0),
        # the throws of the Visage model let go of the bolt at ~0.2 s, from the right hand
        ('udp1', 2, 0.2), ('ubs1', 2, 0.45), ('ulpx', 2, 30.0), ('ulpz', 2, 85.0),
        # her walk covers 370 a second at scale 1 (0.9 in game)
        ('uwal', 1, 333.0), ('urun', 1, 333.0)] + stats
    out.append(('Hjai', HERO, hero))
    return out + dragonform.units(h12, stats) + heroes13.units(h12)


def files(h12):
    return dict(h12)


# ---------------------------------------------------------------------------------------------------------------
#  JASS
# ---------------------------------------------------------------------------------------------------------------
FX = {
    'fire': B1.join(('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrike1.mdl')),
    'water': B1.join(('Objects', 'Spawnmodels', 'Naga', 'NagaDeath', 'NagaDeath.mdl')),
    'life': B1.join(('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectTarget.mdl')),
    'death': B1.join(('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl')),
    'shadow': B1.join(('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl')),
    'light': B1.join(('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl')),
    'void': B1.join(('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl')),
    'release': B1.join(('Abilities', 'Spells', 'Human', 'DispelMagic', 'DispelMagicTarget.mdl')),
    'pull': B1.join(('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl')),
    'learn': B1.join(('Abilities', 'Spells', 'Other', 'Levelup', 'LevelupCaster.mdl')),
}
WAKE = {'bloodluston': ('n3R2', 'n3R3'), 'slowon': SOUL_BY_KEY['water']['ids'], 'healon': SOUL_BY_KEY['life']['ids'],
        'raisedeadon': SOUL_BY_KEY['death']['ids'], 'curseon': ('n3D2', 'n3D3'), 'innerfireon': ('n3A2', 'n3A3'),
        'faeriefireon': SOUL_BY_KEY['void']['ids']}
# a computer player's (and the trial's) hero: the summon order of each base
SUMMON_ORDERS = {'ANsg': 'summongrizzly', 'AHwe': 'waterelemental', 'ANsw': 'summonwareagle', 'AOsf': 'spiritwolf',
                 'ANsq': 'summonquillbeast', 'AUin': 'inferno'}
# ... and the soul spells its souls cast by themselves (the autocast ones are switched on by AX_Wake):
# (ability, order, how, range, n).  how: 'stomp' no target when n+ enemy points (a hero 3) are within range;
# 'line' a point at / 'unit' the nearest enemy; 'hero' the nearest enemy, heroes first; 'small' the nearest enemy that
# is no hero, summon, flyer or machine, of level n or less; 'area' a point at an enemy with n+ points within 300 of it;
# 'ally' the most hurt ally (below 70%); 'raise' when n+ allied bodies lie within range; 'blink' next to an enemy hero
AI_SPELLS = [
    ('A3R5', 'stomp', 'stomp', 250.0, 3),
    ('A3N2', 'carrionswarm', 'line', 700.0, 0),
    ('A3N3', 'carrionswarm', 'line', 700.0, 0),
    ('A3N4', 'monsoon', 'area', 600.0, 4),
    ('A3L3', 'healingwave', 'ally', 700.0, 0),
    ('A3L4', 'resurrection', 'raise', 600.0, 1),
    ('A3D4', 'deathcoil', 'unit', 800.0, 0),
    ('A3S4', 'shadowstrike', 'unit', 400.0, 0),
    ('A3S5', 'blink', 'blink', 900.0, 0),
    ('A3V3', 'stomp', 'stomp', 400.0, 3),
]


def _ai_soul_code():
    """JASS body of AX_AISoul from AI_SPELLS (one order a second at most)"""
    out = ''
    done = '            set e = null\n            set p = null\n            return\n'
    for aid, order, how, rng, n in AI_SPELLS:
        if how in ('stomp', 'raise'):
            test = ('AX_AICount(p, x, y, %.1f) >= %d' % (rng, n) if how == 'stomp'
                    else 'AX_AIFallen(p, x, y, %.1f) >= %d' % (rng, n))
            out += ('    if AX_AIReady(u, \'%s\') and %s then\n        call IssueImmediateOrder(u, "%s")\n'
                    '        set e = null\n        set p = null\n        return\n    endif\n' % (aid, test, order))
            continue
        if how == 'ally':
            find = 'AX_AIHurt(p, x, y, %.1f)' % rng
        else:
            mode = {'line': 0, 'unit': 0, 'area': 0, 'hero': 2, 'blink': 2, 'small': 1}[how]
            find = 'AX_AINear(p, x, y, %.1f, %d, %d)' % (rng, mode, n if how == 'small' else 0)
        cond = 'e != null'
        if how == 'area':
            cond += ' and AX_AICount(p, GetUnitX(e), GetUnitY(e), 300.0) >= %d' % n
        elif how == 'blink':
            cond += ' and IsUnitType(e, UNIT_TYPE_HERO) and not IsUnitInRange(u, e, 300.0)'
        if how in ('line', 'area', 'blink'):
            act = 'call IssuePointOrder(u, "%s", GetUnitX(e), GetUnitY(e))' % order
        else:
            act = 'call IssueTargetOrder(u, "%s", e)' % order
        out += ('    if AX_AIReady(u, \'%s\') then\n        set e = %s\n        if %s then\n            %s\n%s'
                '        endif\n    endif\n' % (aid, find, cond, act, done))
    return out

JASS = r'''//===========================================================================
//  Alexstrasza: soul summons, Soul Bond, the bound Al'Akir, Anvil of the Void (heroes12.py)
//===========================================================================
// her own form or one of her dragon forms (dragonform.py)
function AX_IsAlex takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return id == '@HERO@' or id == '@DRAGON@' or id == '@FLYER@'
endfunction

function AX_IsSoul takes integer id returns boolean
    return @ISSOUL@
endfunction

function AX_Fx takes integer id returns string
@FXSEL@    return "@FX_LIGHT@"
endfunction

function AX_Wake takes unit s returns nothing
    local integer id = GetUnitTypeId(s)
@WAKE@endfunction

// at most @CAP@ timed souls per player (@CAP2@ for the Queen of Dragons, deathwing.py): the oldest is released when
// another one comes
function AX_Bind takes unit s returns nothing
    local integer b = GetPlayerId(GetOwningPlayer(s)) * 4
    local integer i = 0
    local integer n = 0
    local unit o
    local integer cap = @CAP@
    if AX_Queen[GetPlayerId(GetOwningPlayer(s))] then
        set cap = @CAP2@
    endif
    loop
        exitwhen i > 3
        set o = AX_Soul[b + i]
        set AX_Soul[b + i] = null
        if o != null and GetWidgetLife(o) > 0.405 then
            set AX_Soul[b + n] = o
            set n = n + 1
        endif
        set i = i + 1
    endloop
    if n >= cap then
        set o = AX_Soul[b]
        call DestroyEffect(AddSpecialEffect("@FX_RELEASE@", GetUnitX(o), GetUnitY(o)))
        call KillUnit(o)
        set i = 0
        loop
            exitwhen i >= n - 1
            set AX_Soul[b + i] = AX_Soul[b + i + 1]
            set i = i + 1
        endloop
        set n = n - 1
        set AX_Soul[b + n] = null
    endif
    set AX_Soul[b + n] = s
    set o = null
endfunction

function AX_OnSummon takes nothing returns nothing
    local unit s = GetSummonedUnit()
    local integer id = GetUnitTypeId(s)
    if AX_IsSoul(id) then
        call DestroyEffect(AddSpecialEffect(AX_Fx(id), GetUnitX(s), GetUnitY(s)))
        call AX_Bind(s)
        call AX_Wake(s)
    elseif id == '@VOID@' then
        call DestroyEffect(AddSpecialEffect("@FX_VOID@", GetUnitX(s), GetUnitY(s)))
        call AX_Wake(s)
    endif
    set s = null
endfunction

function AX_LightType takes integer lv returns integer
    if lv >= 3 then
        return '@L3@'
    elseif lv == 2 then
        return '@L2@'
    endif
    return '@L1@'
endfunction

// (re)creates the bound Al'Akir of a hero at the rank of her Soul of Light (kept in AX_HT, key 3)
function AX_LightMake takes unit h returns nothing
    local integer hid = GetHandleId(h)
    local unit old = LoadUnitHandle(AX_HT, hid, 0)
    local integer lv = LoadInteger(AX_HT, hid, 3)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) - 150.0 * Cos(a)
    local real y = GetUnitY(h) - 150.0 * Sin(a)
    local real f = 1.0
    local unit c
    if lv <= 0 or GetWidgetLife(h) <= 0.405 then
        set old = null
        return
    endif
    if old != null then
        call RemoveSavedHandle(AX_HT, GetHandleId(old), 1)
        if GetWidgetLife(old) > 0.405 then
            set x = GetUnitX(old)
            set y = GetUnitY(old)
            set f = GetWidgetLife(old) / GetUnitState(old, UNIT_STATE_MAX_LIFE)
            call RemoveUnit(old)
        endif
    endif
    set c = CreateUnit(GetOwningPlayer(h), AX_LightType(lv), x, y, GetUnitFacing(h))
    call SetWidgetLife(c, RMaxBJ(1.0, f * GetUnitState(c, UNIT_STATE_MAX_LIFE)))
    call DestroyEffect(AddSpecialEffect("@FX_LIGHT@", x, y))
    call SaveUnitHandle(AX_HT, hid, 0, c)
    call SaveUnitHandle(AX_HT, GetHandleId(c), 1, h)
    call AX_Wake(c)
    set old = null
    set c = null
endfunction

// ---- the Soul Codex (1.24 shows at most 5 hero abilities): k = 1 fire, 2 water, 3 life, 4 death, 5 shadow,
//      6 light, 7 void; one soul point per hero level
function AX_SoulAbil takes integer k returns integer
@SOULABIL@    return 0
endfunction

function AX_CodexAbil takes integer k returns integer
    return '@C0@' + k
endfunction

function AX_Name takes integer k returns string
@NAMES@    return "@T_THE@"
endfunction

function AX_MaxRank takes integer k returns integer
    if k == @VOIDK@ then
        return 1
    endif
    return 3
endfunction

function AX_NeedLevel takes integer k, integer r returns integer
    if k == @VOIDK@ then
        return 10
    endif
    return 2 * r - 1
endfunction

function AX_Rank takes unit h, integer k returns integer
    if k == @LIGHTK@ then
        return LoadInteger(AX_HT, GetHandleId(h), 3)
    endif
    return GetUnitAbilityLevel(h, AX_SoulAbil(k))
endfunction

function AX_Points takes unit h returns integer
    local integer k = 1
    local integer s = 0
    loop
        exitwhen k > 7
        set s = s + AX_Rank(h, k)
        set k = k + 1
    endloop
    return GetHeroLevel(h) - s
endfunction

// the engine's own skill points stay at 0 (its learn button would cover the codex); the codex level shows the points
function AX_Refresh takes unit h returns nothing
    local integer n = GetHeroSkillPoints(h)
    if n > 0 then
        call UnitModifySkillPoints(h, -n)
    endif
    set n = AX_Points(h)
    if n < 0 then
        set n = 0
    elseif n > @MAXP@ then
        set n = @MAXP@
    endif
    if GetUnitAbilityLevel(h, '@CODEX@') != n + 1 then
        call SetUnitAbilityLevel(h, '@CODEX@', n + 1)
    endif
endfunction

function AX_Learn takes unit h, integer k returns nothing
    local player p = GetOwningPlayer(h)
    local integer r = AX_Rank(h, k)
    local integer need = AX_NeedLevel(k, r + 1)
    if GetUnitTypeId(h) != '@HERO@' then
        call DisplayTextToPlayer(p, 0, 0, "@T_FORM@")
    elseif r >= AX_MaxRank(k) then
        call DisplayTextToPlayer(p, 0, 0, AX_Name(k) + " is already fully awakened.")
    elseif AX_Points(h) <= 0 then
        call DisplayTextToPlayer(p, 0, 0, "@T_NOPTS@")
    elseif GetHeroLevel(h) < need then
        call DisplayTextToPlayer(p, 0, 0, AX_Name(k) + " rank " + I2S(r + 1) + " needs hero level " + I2S(need) + ".")
    else
        set r = r + 1
        if k == @LIGHTK@ then
            call SaveInteger(AX_HT, GetHandleId(h), 3, r)
            call AX_LightMake(h)
        elseif r == 1 then
            call UnitAddAbility(h, AX_SoulAbil(k))
            call UnitMakeAbilityPermanent(h, true, AX_SoulAbil(k))
        else
            call SetUnitAbilityLevel(h, AX_SoulAbil(k), r)
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), r + 1)
        call DestroyEffect(AddSpecialEffectTarget("@FX_LEARN@", h, "origin"))
        call AX_Refresh(h)
    endif
    set p = null
endfunction

// Tome of Retraining: every soul point comes back
function AX_Reset takes unit h returns nothing
    local integer k = 1
    local unit c = LoadUnitHandle(AX_HT, GetHandleId(h), 0)
    loop
        exitwhen k > 7
        if k != @LIGHTK@ then
            call UnitRemoveAbility(h, AX_SoulAbil(k))
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), 1)
        set k = k + 1
    endloop
    call SaveInteger(AX_HT, GetHandleId(h), 3, 0)
    if c != null and GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("@FX_LIGHT@", GetUnitX(c), GetUnitY(c)))
        call KillUnit(c)
    endif
    call AX_Refresh(h)
    set c = null
endfunction

function AX_Hint takes unit h returns nothing
    local integer n = AX_Points(h)
    if n > 0 then
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "@T_HINT1@" + I2S(n) + "@T_HINT2@")
    endif
endfunction

function AX_Register takes unit h returns nothing
    if not IsUnitInGroup(h, AX_Heroes) then
        call GroupAddUnit(AX_Heroes, h)
    endif
    call AX_Refresh(h)
endfunction

function AX_OnEnter takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and not IsUnitInGroup(h, AX_Heroes) then
        call AX_Register(h)
        call AX_Hint(h)
    endif
    set h = null
endfunction

function AX_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if AX_IsAlex(h) then
        call AX_Register(h)
        call AX_Hint(h)
    endif
    set h = null
endfunction

//---------------------------------------------------------------- a computer player's hero (and the trial's, deathwing.py)
// the timed soul kind (1..5) of a unit type, 0 for any other
function AX_Kind takes integer id returns integer
@KIND@    return 0
endfunction

// any soul of hers: the timed ones, the bound one of every rank, the ultimate of every rank
function AX_IsAnySoul takes integer id returns boolean
    return @ANYSOUL@
endfunction

function AX_SummonOrder takes integer k returns string
@SUMMONORD@    return ""
endfunction

// a learnt ability of u that is cooled down and paid for
function AX_AIReady takes unit u, integer a returns boolean
    local integer lv
    if a == 0 then
        return false
    endif
    set lv = GetUnitAbilityLevel(u, a)
    if lv <= 0 then
        return false
    endif
    return BlzGetUnitAbilityCooldownRemaining(u, a) <= 0.0 and GetUnitState(u, UNIT_STATE_MANA) >= I2R(BlzGetUnitAbilityManaCost(u, a, lv - 1))
endfunction

function AX_AIFoe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and IsUnitVisible(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitHidden(u) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// enemies within r of (x, y): a hero counts 3
function AX_AICount takes player p, real x, real y, real r returns integer
    local group g = CreateGroup()
    local integer n = 0
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if AX_AIFoe(u, p) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                set n = n + 3
            else
                set n = n + 1
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

// the nearest enemy within r of (x, y); mode 1: no hero, summon, flyer, machine or magic-immune unit above level lv;
// mode 2: heroes first
function AX_AINear takes player p, real x, real y, real r, integer mode, integer lv returns unit
    local group g = CreateGroup()
    local unit u
    local real d
    local real bd = r * r + 1.0
    set AX_AIU = null
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if AX_AIFoe(u, p) and (mode != 1 or (not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitLevel(u) <= lv)) then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if mode == 2 and IsUnitType(u, UNIT_TYPE_HERO) then
                set d = d - 100000000.0
            endif
            if d < bd then
                set bd = d
                set AX_AIU = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return AX_AIU
endfunction

// the most hurt ally (below 70% of its life) within r of (x, y)
function AX_AIHurt takes player p, real x, real y, real r returns unit
    local group g = CreateGroup()
    local unit u
    local real f
    local real bf = 0.7
    set AX_AIU = null
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitHidden(u) then
            set f = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
            if f < bf then
                set bf = f
                set AX_AIU = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return AX_AIU
endfunction

// bodies of fallen allied units (no heroes, no summons) within r of (x, y)
function AX_AIFallen takes player p, real x, real y, real r returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if IsUnitType(u, UNIT_TYPE_DEAD) and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

// one soul of a computer's hero: its spells that are not autocast (one order a second at most)
function AX_AISoul takes unit u returns nothing
    local player p = GetOwningPlayer(u)
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local unit e = null
@AISOUL@    set e = null
    set p = null
endfunction

function AX_AISouls takes unit h returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(h)
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), 1600.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and not IsUnitPaused(u) and AX_IsAnySoul(GetUnitTypeId(u)) then
            call AX_AISoul(u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

// her points: the ultimate as soon as it is allowed, otherwise the lowest rank that can go up (codex order)
function AX_AILearn takes unit h returns nothing
    local integer tries = 0
    local integer k
    local integer r
    local integer best
    local integer br
    if GetUnitTypeId(h) != '@HERO@' then
        return
    endif
    loop
        exitwhen AX_Points(h) <= 0 or tries > 8
        set tries = tries + 1
        set best = 0
        set br = 99
        set k = 1
        loop
            exitwhen k > 7
            set r = AX_Rank(h, k)
            if r < AX_MaxRank(k) and GetHeroLevel(h) >= AX_NeedLevel(k, r + 1) then
                if k == @VOIDK@ then
                    set best = k
                    set br = -1
                elseif r < br then
                    set best = k
                    set br = r
                endif
            endif
            set k = k + 1
        endloop
        exitwhen best == 0
        call AX_Learn(h, best)
    endloop
endfunction

// living timed souls of her owner's bond
function AX_AIBond takes unit h returns integer
    local integer b = GetPlayerId(GetOwningPlayer(h)) * 4
    local integer i = 0
    local integer n = 0
    loop
        exitwhen i > 3
        if AX_Soul[b + i] != null and GetUnitTypeId(AX_Soul[b + i]) != 0 and GetWidgetLife(AX_Soul[b + i]) > 0.405 then
            set n = n + 1
        endif
        set i = i + 1
    endloop
    return n
endfunction

function AX_AIHas takes unit h, integer k returns boolean
    local integer b = GetPlayerId(GetOwningPlayer(h)) * 4
    local integer i = 0
    loop
        exitwhen i > 3
        if AX_Soul[b + i] != null and GetWidgetLife(AX_Soul[b + i]) > 0.405 and AX_Kind(GetUnitTypeId(AX_Soul[b + i])) == k then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

// with enemies near: the ultimate on a crowd, else a soul whose kind is not at her side while the bond has room
function AX_AISummon takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer cap = @CAP@
    local integer k = 1
    local integer a
    local unit e
    if GetUnitTypeId(h) != '@HERO@' then
        set p = null
        return
    endif
    set e = AX_AINear(p, GetUnitX(h), GetUnitY(h), 1000.0, 0, 0)
    if e == null then
        set p = null
        return
    endif
    set a = AX_SoulAbil(@VOIDK@)
    if AX_AIReady(h, a) and AX_AICount(p, GetUnitX(e), GetUnitY(e), 400.0) >= 5 then
        call IssuePointOrder(h, AX_SummonOrder(@VOIDK@), GetUnitX(e), GetUnitY(e))
        set p = null
        set e = null
        return
    endif
    if AX_Queen[GetPlayerId(p)] then
        set cap = @CAP2@
    endif
    if AX_AIBond(h) < cap then
        loop
            exitwhen k > 5
            set a = AX_SoulAbil(k)
            if AX_AIReady(h, a) and not AX_AIHas(h, k) then
                call IssueImmediateOrder(h, AX_SummonOrder(k))
                set k = 5
            endif
            set k = k + 1
        endloop
    endif
    set p = null
    set e = null
endfunction

function AX_AI takes unit h returns nothing
    if GetWidgetLife(h) <= 0.405 or IsUnitPaused(h) or IsUnitIllusion(h) then
        return
    endif
    call AX_AILearn(h)
    call AX_AISummon(h)
    call AX_AISouls(h)
endfunction

// every soul at its last rank: the trial's hero (deathwing.py)
function AX_Full takes unit h returns nothing
    local integer k = 1
    local integer m
    loop
        exitwhen k > 7
        set m = AX_MaxRank(k)
        if k == @LIGHTK@ then
            call SaveInteger(AX_HT, GetHandleId(h), 3, m)
        else
            if GetUnitAbilityLevel(h, AX_SoulAbil(k)) == 0 then
                call UnitAddAbility(h, AX_SoulAbil(k))
                call UnitMakeAbilityPermanent(h, true, AX_SoulAbil(k))
            endif
            call SetUnitAbilityLevel(h, AX_SoulAbil(k), m)
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), m + 1)
        set k = k + 1
    endloop
    call AX_LightMake(h)
    call AX_Refresh(h)
endfunction

function AX_TickOne takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(AX_Heroes, h)
    else
        call AX_Refresh(h)
        if GetPlayerController(GetOwningPlayer(h)) != MAP_CONTROL_USER then
            call AX_AI(h)
        endif
    endif
    set h = null
endfunction

function AX_Tick takes nothing returns nothing
    call ForGroup(AX_Heroes, function AX_TickOne)
endfunction

function AX_OnItem takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetItemTypeId(GetManipulatedItem()) == 'tret' and AX_IsAlex(h) then
        call AX_Reset(h)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "@T_RESET@")
    endif
    set h = null
endfunction

function AX_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetUnitTypeId(u)
    local unit h = null
    local unit c = null
    if id == '@L1@' or id == '@L2@' or id == '@L3@' then
        set h = LoadUnitHandle(AX_HT, GetHandleId(u), 1)
        if h != null then
            call TriggerSleepAction(@RESPAWN@)
            if LoadUnitHandle(AX_HT, GetHandleId(h), 0) == u and GetWidgetLife(h) > 0.405 then
                call AX_LightMake(h)
            endif
        endif
    elseif id == '@HERO@' or id == '@DRAGON@' or id == '@FLYER@' then
        set c = LoadUnitHandle(AX_HT, GetHandleId(u), 0)
        if c != null and GetWidgetLife(c) > 0.405 then
            call DestroyEffect(AddSpecialEffect("@FX_LIGHT@", GetUnitX(c), GetUnitY(c)))
            call KillUnit(c)
        endif
    elseif id == '@N1@' or id == '@N2@' or id == '@N3@' then
        // the naaru model has no death animation: it fades in a burst of light
        call DestroyEffect(AddSpecialEffect("@FX_LIFE@", GetUnitX(u), GetUnitY(u)))
        call ShowUnit(u, false)
    endif
    set u = null
    set h = null
    set c = null
endfunction

function AX_OnRevive takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if AX_IsAlex(h) then
        call AX_LightMake(h)
    endif
    set h = null
endfunction

function AX_PullOne takes nothing returns nothing
    local unit u = GetEnumUnit()
    local real dx = GetUnitX(AX_PullC) - GetUnitX(u)
    local real dy = GetUnitY(AX_PullC) - GetUnitY(u)
    local real d = SquareRoot(dx * dx + dy * dy)
    local real m
    if d > 160.0 and GetWidgetLife(u) > 0.405 then
        set m = RMinBJ(45.0, d - 160.0) / d
        call SetUnitX(u, GetUnitX(u) + dx * m)
        call SetUnitY(u, GetUnitY(u) + dy * m)
    endif
    set u = null
endfunction

function AX_PullTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    local integer n = LoadInteger(AX_HT, id, 2) - 1
    local group g = LoadGroupHandle(AX_HT, id, 1)
    set AX_PullC = LoadUnitHandle(AX_HT, id, 0)
    if GetWidgetLife(AX_PullC) > 0.405 then
        call ForGroup(g, function AX_PullOne)
    endif
    if n <= 0 or GetWidgetLife(AX_PullC) <= 0.405 then
        call DestroyGroup(g)
        call FlushChildHashtable(AX_HT, id)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(AX_HT, id, 2, n)
    endif
    set AX_PullC = null
    set t = null
    set g = null
endfunction

// Anvil of the Void: the stomp stuns, the void drags the enemies around Araz into it
function AX_Anvil takes unit c returns nothing
    local group g = CreateGroup()
    local group keep = CreateGroup()
    local player p = GetOwningPlayer(c)
    local timer t = CreateTimer()
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 450.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call GroupAddUnit(keep, u)
            call DestroyEffect(AddSpecialEffectTarget("@FX_PULL@", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    call SaveUnitHandle(AX_HT, GetHandleId(t), 0, c)
    call SaveGroupHandle(AX_HT, GetHandleId(t), 1, keep)
    call SaveInteger(AX_HT, GetHandleId(t), 2, 8)
    call TimerStart(t, 0.03, true, function AX_PullTick)
    set g = null
    set keep = null
    set t = null
    set p = null
endfunction

function AX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == '@ANVIL@' then
        call AX_Anvil(GetTriggerUnit())
    elseif id > '@C0@' and id <= '@C0@' + 7 then
        call AX_Learn(GetTriggerUnit(), id - '@C0@')
    endif
endfunction

function AX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set AX_HT = InitHashtable()
    set AX_Heroes = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SUMMON)
    call TriggerAddAction(t, function AX_OnSummon)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function AX_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_USE_ITEM)
    call TriggerAddAction(t, function AX_OnItem)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function AX_OnEnter)
    call TimerStart(CreateTimer(), 1.0, true, function AX_Tick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function AX_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_FINISH)
    call TriggerAddAction(t, function AX_OnRevive)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function AX_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''

GLOBALS = '''    // ---- Alexstrasza (heroes12.py)
    hashtable AX_HT = null
    unit AX_AIU = null
    unit array AX_Soul
    unit AX_PullC = null
    group AX_Heroes = null
    boolean array AX_Queen
'''


VOID_EXTRA = deathwing.VOID_RANKS          # the AIW layer's Void ranks II / III (lv_data.VOID_UNITS)


def jass():
    """the hero's JASS from JASS (generic: heroes13 adopts it and renames AX_ to NX_)"""
    ids = lambda key: SOUL_BY_KEY[key]['ids']
    issoul = ' or '.join("id == '%s'" % u for u in TIMED)
    fxsel = ''.join('    if %s then\n        return "%s"\n    endif\n'
                    % (' or '.join("id == '%s'" % u for u in ids(k)), FX[k].replace(B1, BS))
                    for k in ('fire', 'water', 'life', 'death', 'shadow'))
    wake = ''.join('    if %s then\n        call IssueImmediateOrder(s, "%s")\n    endif\n'
                   % (' or '.join("id == '%s'" % u for u in us), order) for order, us in WAKE.items())
    l1, l2, l3 = ids('light')
    n1, n2, n3 = ids('life')
    keys = [s_[0] for s_ in SOUL_ORDER]
    codex = [s_[9] for s_ in SOUL_ORDER]
    c0 = codex[0][:3] + chr(ord(codex[0][3]) - 1)
    assert c0 == CODEX and all(c == c0[:3] + chr(ord(c0[3]) + k) for k, c in enumerate(codex, 1)), codex
    soulabil = ''.join('    if k == %d then\n        return \'%s\'\n    endif\n' % (k, s_[3])
                       for k, s_ in enumerate(SOUL_ORDER, 1) if s_[3])
    names = ''.join('    if k == %d then\n        return "%s"\n    endif\n' % (k, s_[1]) for k, s_ in enumerate(SOUL_ORDER, 1))
    isvoid = ' or '.join("id == '%s'" % u for u in ids('void'))
    if len(ids('void')) > 1:
        isvoid = '(' + isvoid + ')'
    # written 'xxxx' == id: the AIW layer counts the "id == 'n3V1'" of this script (lv_data.patch_alexstrasza)
    anysoul = ' or '.join("'%s' == id" % u for u in [u for s_ in SOULS for u in s_['ids']] + list(VOID_EXTRA))
    kind = ''.join('    if %s then\n        return %d\n    endif\n' % (' or '.join("'%s' == id" % u for u in ids(key)), k)
                   for k, key in enumerate(keys, 1) if key not in ('light', 'void'))
    summonord = ''.join('    if k == %d then\n        return "%s"\n    endif\n' % (k, SUMMON_ORDERS[s_[4]])
                        for k, s_ in enumerate(SOUL_ORDER, 1) if s_[4])
    s = (JASS.replace('@ISSOUL@', issoul).replace('@FXSEL@', fxsel).replace('@WAKE@', wake)
         .replace('@CAP@', str(SOUL_CAP)).replace('@CAP2@', str(CAP2)).replace('@RESPAWN@', '%.1f' % RESPAWN)
         .replace("id == '@VOID@'", isvoid).replace('@L1@', l1).replace('@L2@', l2).replace('@L3@', l3)
         .replace('@N1@', n1).replace('@N2@', n2).replace('@N3@', n3)
         .replace('@SOULABIL@', soulabil).replace('@NAMES@', names).replace('@C0@', c0).replace('@CODEX@', CODEX)
         .replace('@LIGHTK@', str(keys.index('light') + 1)).replace('@VOIDK@', str(keys.index('void') + 1))
         .replace('@MAXP@', str(MAX_POINTS)).replace('@ANVIL@', ANVIL).replace('@HERO@', HERO)
         .replace('@DRAGON@', DRAGON).replace('@FLYER@', FLYER)
         .replace('@KIND@', kind).replace('@ANYSOUL@', anysoul).replace('@SUMMONORD@', summonord)
         .replace('@AISOUL@', _ai_soul_code()))
    assert keys.index('light') + 1 == LIGHT_K
    for k in ('light', 'void', 'release', 'pull', 'life', 'learn'):
        s = s.replace('@FX_%s@' % k.upper(), FX[k].replace(B1, BS))
    for k, v in TEXT.items():
        assert '"' not in v and B1 not in v, v
        s = s.replace('@T_%s@' % k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h12):
    """Alexstrasza (AX_), Deathwing (heroes13: NX_ and his Sin Binder SN_), their trials (deathwing.py: DW_) and their
    dragon forms (dragonform.py: DF_, blackdragon.py: BD_), in the order the functions call each other"""
    import heroes13
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + heroes13.globals_text() + deathwing.GLOBALS
                            + dragonform.GLOBALS + heroes13.dragon_globals() + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    souls = [u for s_ in SOULS for u in s_['ids']]
    script = (script[:k] + '\n' + jass() + heroes13.jass_text() + deathwing.jass(souls) + dragonform.jass(CODEX)
              + heroes13.dragon_jass() + script[k:])
    return script.replace('    call InitBlizzard()\n',
                          '    call InitBlizzard()\n    call AX_Init()\n' + heroes13.INIT + '    call DW_Init()\n'
                          '    call DF_Init()\n' + heroes13.DRAGON_INIT, 1)
