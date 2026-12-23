"""Magni Bronzebeard (H0MG): the dwarven racial hero of the humans, reworked 2026-12-09 (hero upgrade batch 3).

Sold in the Hall of Light.  The old kit (4 spells of the DD Universal Pack, rewritten in ddheroes.py) is gone;
ddheroes.py only forwards to this module now.

Model  Magni Bronzebeard + hammer missile by johnwar (credit: Rifleman derivatives by Ujimasa Hojo), Hive Workshop.
       The Diamond King after the trial is the same model, tinted like diamond.

Two forms (one hero, a permanent morph like Nazgrim's, nazgrim.py):
  H0MG  Magni Bronzebeard, King of Ironforge       levels 1..10
  H0MH  Magni, the Diamond King                     after he beats Dagran Thaurissan in Blackrock Depths
STR hero (STR 27 +3.2 / AGI 14 +1.5 / INT 16 +1.8), melee, armor 5, dwarf.

  Innate  Stoneform: when a hit would drop him under 30% life he turns to stone for 3 s: 80% less damage taken and
          20% of his life back (60 s; the Diamond King 90% and 30 s)
  Innate  Bronzebeard Clan (while he lives): his dwarves anywhere (Riflemen, Mortar Teams, Flying Machines, Gryphon
          Riders, Siege Engines) get +3 armor and deal 20% more damage (the Diamond King +5 / 25%)
  Q Storm Hammer         one enemy: damage + stun; 50% splashes within 250
  W Earthshatter         around him (400): damage, knocked back, slowed 50% for 3 s
  E Ironforge Rally      he and his dwarves within 900: more armor and attack speed for 8 s
  R Avatar of the Mountain  stomp (damage + stun in 700); for 15 s +1000 life, 30% less damage taken, his attacks
                         cleave 50%, his dwarves within 1200 deal 50% more damage
  Level 10: the trial of Blackrock Depths - Emperor Dagran Thaurissan (7 food tiers like Thrall); loot: Bronzebeard
  Seals I-VI and Ironfoe (VII).

Use:  mg = load()  ->  None when the download is missing (the maps are then built without the hero)
      inject(script, mg)    adds globals, code and MG_Init to a generated war3map.j
      w3a_entries(mg), w3h_entries(mg), units(mg), w3t_entries(), files(mg)
"""
import os
import trialrerun

from lichking import ability_entries, DUMMY

MODEL_DIR = os.environ.get('MAPGEN_MAGNI', r'E:\War3\Model\Magni Bronzebeard')
OWN_FILES = {   # archive path -> file in the model folder
    'war3mapImported\\Magni.mdx': (MODEL_DIR, 'MagniBronzebeardV2.mdx'),
    'war3mapImported\\MagniHammer.mdx': (MODEL_DIR, 'HammerMissileV2.mdx'),
}

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, ALT, HERO_NAME = 'H0MG', 'H0MH', 'Magni'
HEROES = [(HERO, HERO_NAME)]
Q, W, E, R = 'A0M1', 'A0M2', 'A0M3', 'A0M4'
STONE, CLAN, STONE2, CLAN2, MORPH = 'A0M5', 'A0M6', 'A0M7', 'A0M8', 'A0M9'
STUN, SLOW, ARMOR, RALLY, HASTE = 'A0MA', 'A0MB', 'A0MC', 'A0MD', 'A0ME'
BOSS, RIFLE, GUARD, LAVA, RAGNAROS = 'n1M1', 'n1M2', 'n1M3', 'n1M4', 'n1M5'
DWARVES = ['hrif', 'hmtm', 'hgyr', 'hgry', 'hmtt', 'hrtt']
DIAMOND = (170, 225, 255)


def btn(name):
    return P + 'BTN%s.blp' % name


ICON_HERO = btn('HeroMountainKing')

# ---------------------------------------------------------------------------------------------- numbers
STATS = [('ustr', 0, 27), ('uagi', 0, 14), ('uint', 0, 16), ('ustp', 2, 3.2), ('uagp', 2, 1.5), ('uinp', 2, 1.8),
         ('upra', 3, 'STR'), ('ua1b', 0, 4), ('udef', 0, 5)]
STONE_AT, STONE_T, STONE_HEAL = 0.30, 3.0, 0.20
STONE_DR, STONE_CD, STONE_DR2, STONE_CD2 = 0.80, 60.0, 0.90, 30.0
CLAN_ARMOR, CLAN_K, CLAN_ARMOR2, CLAN_K2 = 3, 0.20, 5, 0.25
Q_DMG, Q_STUN, Q_SPLASH, Q_SPLASH_R, Q_RANGE, Q_CD, Q_MANA, Q_SPEED = \
    (150, 250, 350), (1.0, 1.5, 2.0), 0.50, 250.0, 700.0, 9, (90, 100, 110), 1000
W_DMG, W_R, W_SLOW, W_SLOW_T, W_KNOCK, W_CD, W_MANA = (150, 250, 350), 400.0, 0.50, 3.0, 250.0, 12, (100, 110, 120)
E_ARMOR, E_AS, E_T, E_R, E_CD, E_MANA = (4, 6, 8), (0.20, 0.30, 0.40), 8.0, 900.0, 25, (75, 85, 95)
R_DMG, R_K, R_R, R_T, R_HP, R_DR, R_CLEAVE, R_CLEAVE_R, R_ARMY_K, R_ARMY_R, R_CD, R_MANA = \
    400, 2.0, 700.0, 15.0, 1000, 0.30, 0.50, 250.0, 0.50, 1200.0, 120, 200
R_SCALE = 1.4                          # the Avatar grows him (x his own scale, which sizes.py sets)
IRONFOE_PCT = 10
# stun levels of STUN: (units, heroes)  1 Avatar stomp, 2 Hand of Thaurissan
STUNS = [(1.5, 1.0), (1.0, 0.75)]

STR_LINE = '|n|n|cffd0b080Grows with Strength.|r'
CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
FRIEND_TARGET = 'air,ground,friend,self,vulnerable,invulnerable,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'AHtb', 0, 'Q', 'Storm Hammer', btn('StormBolt'), 3, list(Q_MANA), [Q_CD] * 3,
         ['Magni hurls his hammer at an enemy: %d plus 1 x strength damage and a %.4g second stun. Enemies within %d '
          'of it take %d%% of the damage.' % (Q_DMG[i], Q_STUN[i], Q_SPLASH_R, Q_SPLASH * 100) + STR_LINE + CD % Q_CD
          for i in range(3)],
         {'Htb1': 0.0, 'adur': list(Q_STUN), 'ahdu': list(Q_STUN), 'aran': Q_RANGE, 'amat': 'war3mapImported' + B1 +
          'MagniHammer.mdl', 'amsp': Q_SPEED, 'atar': UNIT_TARGET}),
        (W, 'ANcl', 1, 'W', 'Earthshatter', btn('GolemThunderclap'), 3, list(W_MANA), [W_CD] * 3,
         ['Magni smashes the ground: %d plus 1 x strength damage to every enemy within %d, who are knocked back and '
          'slowed by %d%% for %d seconds.' % (W_DMG[i], W_R, W_SLOW * 100, W_SLOW_T) + STR_LINE + CD % W_CD
          for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'thunderclap', 'aani': 'slam'}),
        (E, 'ANcl', 2, 'E', 'Ironforge Rally', btn('HelmOfValor'), 3, list(E_MANA), [E_CD] * 3,
         ['For Ironforge! Magni and his dwarves within %d get +%d armor and +%d%% attack speed for %d seconds.'
          % (E_R, E_ARMOR[i], E_AS[i] * 100, E_T) + CD % E_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'roar', 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Avatar of the Mountain', btn('Avatar'), 1, [R_MANA], [R_CD],
         ['Magni calls on the mountain: %d plus %d x strength damage to every enemy within %d, stunned for 1.5 '
          'seconds (heroes 1). For %d seconds he has +%d life, takes %d%% less damage and his attacks cleave %d%% '
          'within %d; his dwarves within %d deal %d%% more damage.'
          % (R_DMG, R_K, R_R, R_T, R_HP, R_DR * 100, R_CLEAVE * 100, R_CLEAVE_R, R_ARMY_R, R_ARMY_K * 100)
          + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'avatar', 'aani': 'slam'}),
    ]


STONE_TIP = ('Stoneform', 'When a hit would drop Magni under %d%% life he turns to stone for %d seconds: he takes %d%% '
             'less damage and gets %d%% of his life back. %d second cooldown.'
             '|n|n|cffd0b080Dagran Thaurissan waits in Blackrock Depths: he comes at level 10.|r'
             % (STONE_AT * 100, STONE_T, STONE_DR * 100, STONE_HEAL * 100, STONE_CD))
STONE2_TIP = ('Diamond Skin', 'As Stoneform, but %d%% less damage and a %d second cooldown.' % (STONE_DR2 * 100, STONE_CD2))
CLAN_TIP = ('Bronzebeard Clan', 'While Magni lives, his dwarves anywhere on the map (Riflemen, Mortar Teams, Flying '
            'Machines, Gryphon Riders, Siege Engines) get +%d armor and deal %d%% more damage (more with his '
            'Bronzebeard Seals).' % (CLAN_ARMOR, CLAN_K * 100))
CLAN2_TIP = ('Bronzebeard Clan', 'The Diamond King leads: his dwarves get +%d armor and deal %d%% more damage.'
             % (CLAN_ARMOR2, CLAN_K2 * 100))

# (id, base, name, levels, {field: value or [per level]})
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T6'
RR = dict(prefix='MG', state_key=0, is_hero='MG_IsMg', start='MG_Start(h, false)', boss='Dagran Thaurissan',
          hero='Magni')

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, 'Bronzebeard Seal'),
    (STONE, 'ACev', STONE_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('StoneForm'), 'abpx': 1, 'abpy': 1,
                                      'atp1': STONE_TIP[0], 'aub1': STONE_TIP[1]}),
    (STONE2, 'ACev', STONE2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('StoneForm'), 'abpx': 1, 'abpy': 1,
                                        'atp1': STONE2_TIP[0], 'aub1': STONE2_TIP[1]}),
    (CLAN, 'ACev', CLAN_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('DwarvenLongRifle'), 'abpx': 2, 'abpy': 1,
                                    'atp1': CLAN_TIP[0], 'aub1': CLAN_TIP[1]}),
    (CLAN2, 'ACev', CLAN2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('DwarvenLongRifle'), 'abpx': 2, 'abpy': 1,
                                      'atp1': CLAN2_TIP[0], 'aub1': CLAN2_TIP[1]}),
    (MORPH, 'ANrg', 'Diamond King', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                        'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': ICON_HERO,
                                        'abpx': 3, 'abpy': 1, 'atp1': 'Diamond King'}),
    (STUN, 'AHtb', 'Magni (stun)', len(STUNS), {
        'Htb1': 0.0, 'adur': [s[0] for s in STUNS], 'ahdu': [s[1] for s in STUNS], 'aran': 99999.0, 'amcs': 0,
        'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (SLOW, 'Aslo', 'Earthshatter (slow)', 1, {
        'Slo1': W_SLOW, 'Slo2': 0.0, 'adur': W_SLOW_T, 'ahdu': W_SLOW_T, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
        'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (ARMOR, 'AId1', 'Bronzebeard Clan (armor)', 2, {'Idef': [CLAN_ARMOR, CLAN_ARMOR2]}),
    (RALLY, 'Ainf', 'Ironforge Rally (armor)', 3, {
        'Inf1': 0.0, 'Inf2': list(E_ARMOR), 'Inf3': 0.0, 'Inf4': 0.0, 'adur': E_T, 'ahdu': E_T, 'aran': 99999.0,
        'amcs': 0, 'acdn': 0.0, 'atar': FRIEND_TARGET}),
    (HASTE, 'Ablo', 'Ironforge Rally (speed)', 3, {
        'Blo1': list(E_AS), 'Blo2': 0.0, 'Blo3': 0.0, 'adur': E_T, 'ahdu': E_T, 'aran': 99999.0, 'amcs': 0,
        'acdn': 0.0, 'atar': FRIEND_TARGET}),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - the scale of Thrall (nazgrim.py)
TIERS = [(0, 2000, 50, 60, 1.0, 3), (50, 2500, 70, 80, 1.2, 5), (100, 3000, 70, 80, 1.5, 6),
         (150, 3500, 90, 100, 1.8, 8), (200, 4500, 120, 140, 2.5, 12), (250, 5000, 180, 200, 3.0, 18),
         (300, 10000, 250, 300, 5.0, 38)]
BASE_COOLDOWN = 1.8
BOSS_HAND = [100, 140, 180, 230, 300, 400, 600]         # Hand of Thaurissan: every 8 s on his spot, 250, stun 1 s
BOSS_FIRE = [0, 0, 120, 160, 220, 300, 450]             # Avatar of Flame from tier III: every 12 s, a ring of 450
IRON_FROM, LAVA_FROM = 1, 4                             # Dark Iron from II, Lava Spawn from V, Ragnaros at VII
RAG_HP, RAG_DMG = 5000, 90
ANGER_AS, ANGER_DMG = 1.3, 1.25                         # Dagran at half life
HAND_R, FIRE_R = 250.0, 450.0
LINES = [   # (Dagran appears, Dagran defeated)
    ('The Bronzebeard king walks into the Depths with a handful of beardlings. Bold.',
     'Take your trinket and go... the Black Forge will remember this.'),
    ('Dark Iron, to arms! Show these Ironforge pups how a real dwarf fights!',
     'You hit harder than your brothers ever did...'),
    ('Moira stays with me, Magni. She is an empress now, not your little girl.',
     'Tell Moira... her emperor did not run.'),
    ('The fire under the mountain answers to me, not to you!',
     'The flame... is going out...'),
    ('Lava and iron! Burn the beards off their chins!',
     'I took the Bronzebeards for fools. No Thaurissan makes that mistake twice.'),
    ('Your whole army in my throne room? Then my whole empire answers!',
     'Ironfoe... is yours... for now.'),
    ('Firelord! Your servant calls - rise and melt Ironforge to slag!',
     'Even the Firelord turns his back on me... Take the hammer, Bronzebeard.'),
]
FIGHT_LINES = {
    'reply': 'Where is my daughter, Thaurissan?',
    'anger': 'Enough! Feel the heat of the Black Forge!',
    'n50': 'Stone does not burn, lad.',
    'hand': 'Kneel!',
    'ragnaros': 'Who dares wake the Firelord? Burn, little dwarves!',
    'withdraw': 'Run home to your mountain, Bronzebeard. The Depths are patient.',
    'return': 'Back on your feet? Then let us finish this.',
    'ascend': 'Stone and diamond, the mountain and I are one. Ironforge endures!',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: strength, all stats; army: more damage for his dwarves)
ITEMS = [
    ('I1M1', 'Bronzebeard Seal (I)',   'BTNHumanArmorUpOne',      0.05, 0.0, 0.10),
    ('I1M2', 'Bronzebeard Seal (II)',  'BTNRunedBracers',         0.10, 0.0, 0.15),
    ('I1M3', 'Bronzebeard Seal (III)', 'BTNThoriumMelee',         0.15, 0.0, 0.20),
    ('I1M4', 'Bronzebeard Seal (IV)',  'BTNGauntletsOfOgrePower', 0.20, 0.0, 0.25),
    ('I1M5', 'Bronzebeard Seal (V)',   'BTNArcaniteMelee',        0.25, 0.0, 0.30),
    ('I1M6', 'Bronzebeard Seal (VI)',  'BTNHumanArmorUpThree',    0.30, 0.0, 0.35),
    ('I1M7', 'Ironfoe',                'BTNHammer',               0.0, 0.50, 0.50),
]
IRONFOE = ITEMS[-1][0]


def _item_text(it):
    (iid, name, icon, st, al, dmg) = it
    own = ('+%.2g Strength' % st) if st else ('+%.2g to all attributes' % al)
    out = ['|cffd0b080The bearer:|r %s per food its owner uses (follows the food).' % own]
    if iid == IRONFOE:
        out.append('|cffd0b080The bearer\'s attacks:|r %d%% chance to strike three times at once.' % IRONFOE_PCT)
    out.append('|cffd0b080The dwarves|r of a player with Magni (the best item of the player counts): +%d%% damage.'
               % round(dmg * 100))
    return out


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffffcc00%s|r' if iid == IRONFOE else '|cffd0b080%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cffd0b080Taken from Emperor Dagran Thaurissan in Blackrock Depths.|r'),
            ('ides', 3, body), ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


# ---------------------------------------------------------------------------------------------- files
def load():
    """read the download (as data); None if anything is missing"""
    mg = {}
    for arc, (d, f) in OWN_FILES.items():
        p = os.path.join(d, f)
        if not os.path.isfile(p):
            return None
        with open(p, 'rb') as fh:
            mg[arc] = fh.read()
        if mg[arc][:4] != b'MDLX':
            return None
    return mg


def files(mg):
    return dict(mg)


# ---------------------------------------------------------------------------------------------- object data
def w3a_entries(mg=None):
    return ability_entries(spells(), NEW_ABILITIES)


def w3h_entries(mg=None):
    return []


def _hero_mods(alt):
    sp = spells()
    names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
    mods = [
        ('upro', 3, 'Magni Bronzebeard'), ('uico', 3, ICON_HERO), ('ussi', 3, ICON_HERO),
        ('umdl', 3, 'war3mapImported' + B1 + 'Magni.mdl'), ('usca', 1, 1.15),
        ('uhab', 3, ','.join(s[0] for s in sp)),
        ('uabi', 3, 'AInv,' + (STONE2 + ',' + CLAN2 if alt else STONE + ',' + CLAN)), ('ufoo', 0, 5),
        ('urac', 3, 'human'), ('ua1t', 3, 'hero'), ('umvs', 0, 290),
    ] + STATS
    if alt:
        mods += [('unam', 3, 'The Diamond King'), ('utip', 3, 'Magni, the Diamond King'),
                 ('uclr', 0, DIAMOND[0]), ('uclg', 0, DIAMOND[1]), ('uclb', 0, DIAMOND[2]),
                 ('utub', 3, 'Magni took Ironfoe from the Dark Iron emperor; the mountain answered and turned his '
                             'skin to diamond.|n|nSpells: ' + names + '.')]
    else:
        mods += [('unam', 3, 'King of Ironforge'), ('utip', 3, 'Hire |cffffcc00Magni Bronzebeard|r'),
                 ('utub', 3, 'Magni Bronzebeard, King of Ironforge. A melee hero of stone and thunder who leads the '
                             'dwarves of the Alliance: his Riflemen, Mortar Teams, Flying Machines, Gryphon Riders '
                             'and Siege Engines fight harder while he lives. At level 10 Emperor Dagran Thaurissan '
                             'waits in Blackrock Depths - beat him and Magni becomes the Diamond King.'
                             '|n|nSpells: ' + names + '.'),
                 ('ubpx', 0, 1), ('ubpy', 0, 0)]
    return mods


def units(mg=None):
    t0 = TIERS[0]
    boss = [
        ('unam', 3, 'Emperor Dagran Thaurissan'), ('utip', 3, 'Emperor Dagran Thaurissan'), ('upro', 3, 'Dagran'),
        ('ides', 3, 'The Dark Iron emperor holds Blackrock Depths and Magni\'s daughter. He comes to test Magni at '
                    'level 10.'),
        ('uico', 3, btn('HeroMountainKing')), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'human'),
        ('umdl', 3, B1.join(('units', 'human', 'HeroMountainKing', 'HeroMountainKing.mdl'))), ('usca', 1, 1.45),
        ('uclr', 0, 150), ('uclg', 0, 80), ('uclb', 0, 70), ('usnd', 3, 'HeroMountainKing'),
        ('uhpm', 0, t0[1]), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, t0[2] - 1), ('ua1d', 0, 1), ('ua1s', 0, t0[3] - t0[2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'), ('ua1r', 0, 128),
        ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),  # one weapon: nbal's weapon 1 hits air only
        ('uacq', 2, 900.0), ('udef', 0, t0[5]), ('udty', 3, 'large'), ('umvs', 0, 300),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    common = [('uabi', 3, ''), ('upgr', 3, ''), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]
    rifle = [('unam', 3, 'Dark Iron Rifleman'), ('utip', 3, 'Dark Iron Rifleman'), ('uclr', 0, 150), ('uclg', 0, 90),
             ('uclb', 0, 80), ('ulev', 0, 4)] + common
    guard = [('unam', 3, 'Dark Iron Guard'), ('utip', 3, 'Dark Iron Guard'), ('upro', 3, ''),
             ('umdl', 3, B1.join(('units', 'human', 'HeroMountainKing', 'HeroMountainKing.mdl'))), ('usca', 1, 0.8),
             ('uclr', 0, 130), ('uclg', 0, 80), ('uclb', 0, 70), ('usnd', 3, 'HeroMountainKing'), ('uhpm', 0, 900),
             ('ua1b', 0, 30), ('udef', 0, 4), ('ulev', 0, 5), ('uico', 3, btn('HeroMountainKing')),
             ('ua1w', 3, 'normal'), ('ua1r', 0, 128), ('ua1c', 2, 1.35), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1)] + common
    lava = [('unam', 3, 'Molten Spawn'), ('utip', 3, 'Molten Spawn'), ('ulev', 0, 5)] + common
    rag = [('unam', 3, 'Ragnaros the Firelord'), ('utip', 3, 'Ragnaros the Firelord'),
           ('umdl', 3, B1.join(('Units', 'Creeps', 'HeroFlameLord', 'HeroFlameLord.mdl'))), ('usca', 1, 1.7),
           ('uico', 3, btn('HeroAvatarOfFlame')), ('ulev', 0, 10), ('udty', 3, 'large')] + common
    return [('Hmkg', HERO, _hero_mods(False)), ('Hmkg', ALT, _hero_mods(True)), ('nbal', BOSS, boss),
            ('hrif', RIFLE, rifle), ('nbal', GUARD, guard), ('nlv2', LAVA, lava), ('nlv3', RAGNAROS, rag)]


# ---------------------------------------------------------------------------------------------- JASS
def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _fx(*p):
    return BS.join(p)


def _data():
    L = ['function MG_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        L.append('    set MG_TFood[%d] = %d\n    set MG_THp[%d] = %d\n    set MG_TDmin[%d] = %d\n    set MG_TDmax[%d] = %d\n'
                 '    set MG_TCd[%d] = %.4f\n    set MG_TArm[%d] = %d\n    set MG_THand[%d] = %d.0\n'
                 '    set MG_TFire[%d] = %d.0\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm, t, BOSS_HAND[t],
                    t, BOSS_FIRE[t]))
        a, b = LINES[t]
        L.append('    set MG_LIn[%d] = "%s"\n    set MG_LOut[%d] = "%s"\n' % (t, _jstr(a), t, _jstr(b)))
    for k, (iid, name, icon, st, al, dmg) in enumerate(ITEMS):
        L.append("    set MG_IId[%d] = '%s'\n    set MG_IName[%d] = \"%s\"\n    set MG_IStr[%d] = %.3f\n"
                 "    set MG_IAll[%d] = %.3f\n    set MG_IDmg[%d] = %.3f\n"
                 % (k, iid, k, _jstr(name), k, st, k, al, k, dmg))
    for k in range(3):
        L.append('    set MG_QDmg[%d] = %d.0\n    set MG_WDmg[%d] = %d.0\n' % (k + 1, Q_DMG[k], k + 1, W_DMG[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


GLOBALS = '''    // ---- Magni Bronzebeard (magni.py)
    hashtable MG_HT = null
    group MG_G = null
    group MG_Bear = null
    group MG_Adds = null
    group MG_Knock = null
    group MG_Enum = null
    trigger MG_TrgDie = null
    boolean MG_Busy = false
    real MG_Clock = 0.0
    unit MG_Cur = null
    player MG_TestP = null
    integer MG_TestMode = 0
    integer MG_CurP = 0
    integer MG_N = 0
    integer array MG_PK
    unit array MG_PC
    unit array MG_PU
    real array MG_PX
    real array MG_PY
    real array MG_PT
    real array MG_PD
    effect array MG_PF
    boolean array MG_Lead
    boolean array MG_Won
    boolean array MG_HadArm
    real array MG_ArmyDmg
    integer array MG_TFood
    integer array MG_THp
    integer array MG_TDmin
    integer array MG_TDmax
    real array MG_TCd
    integer array MG_TArm
    real array MG_THand
    real array MG_TFire
    string array MG_LIn
    string array MG_LOut
    integer array MG_IId
    string array MG_IName
    real array MG_IStr
    real array MG_IAll
    real array MG_IDmg
    real array MG_QDmg
    real array MG_WDmg
'''

JASS = r'''//===========================================================================
//  Magni Bronzebeard (magni.py): Stoneform, Bronzebeard Clan, his spells, the trial of Blackrock Depths
//  (Dagran Thaurissan), the Bronzebeard Seals and Ironfoe
//  Hashtable MG_HT, by unit handle:
//    Magni     0 trial state (0 none, 1 fight, 2 done (morph), 3 waiting for him to rise, 4 ceremony, 5 ceremony when
//              he rises), 1 Dagran, 2 ceremony seconds, 3 fight seconds, 4 lines said (bits), 7 morph done,
//              10 stone until, 11 stone ready again at, 12 stone tint on, 13 Avatar until, 14 Avatar life added,
//              15 Avatar effect, 16 his scale before the Avatar, 40-42 stats given by his items
//    any unit  20 knock-back angle, 21 knock-back steps left, 30 clan armor level, 80 Avatar's dwarf bonus until
//    Dagran    50 Magni, 51 tier; adds: 50 Magni
//  pending list (MG_P*): kind 1 Storm Hammer lands on MG_PU, 2 Hand of Thaurissan, 3 Avatar of Flame ring
//===========================================================================
@DATA@
function MG_IsMg takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function MG_Dwarf takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return id == 'hrif' or id == 'hmtm' or id == 'hgyr' or id == 'hgry' or id == 'hmtt' or id == 'hrtt'
endfunction

function MG_Army takes unit u, player p returns boolean
    return GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and MG_Dwarf(u) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function MG_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u)
endfunction

function MG_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

function MG_Dummy takes player p, real x, real y, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function MG_Stun takes player p, unit u, integer lv returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(MG_Dummy(p, GetUnitX(u), GetUnitY(u), '@STUN@', lv), "thunderbolt", u)
    endif
endfunction

// spell damage of this script (the damage handler must not take it for an attack)
function MG_Dmg takes unit s, unit u, real amt returns nothing
    set MG_Busy = true
    call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set MG_Busy = false
endfunction

function MG_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function MG_Float takes unit u, string s, integer r, integer g, integer b returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.020)
    call SetTextTagPosUnit(t, u, 60.0)
    call SetTextTagColor(t, r, g, b, 255)
    call SetTextTagVelocity(t, 0.0, 0.012)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 4.0)
    call SetTextTagFadepoint(t, 3.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

// Dagran speaks red, Magni gold: chat to everyone and floating text over the speaker
function MG_SayD takes unit u, string s returns nothing
    call Msg("|cffff6040Dagran Thaurissan:|r \"" + s + "\"")
    call MG_Float(u, s, 255, 96, 64)
endfunction

function MG_SayM takes unit u, string s returns nothing
    call Msg("|cffd0b080Magni:|r \"" + s + "\"")
    call MG_Float(u, s, 208, 176, 128)
endfunction

// d to every foe of c within r of (x, y) except skip; returns the count
function MG_Area takes unit c, real x, real y, real r, real d, unit skip returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != skip and MG_Foe(u, GetOwningPlayer(c)) then
            call MG_Dmg(c, u, d)
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

//---------------------------------------------------------------- pending strikes and knock-back (every 0.05 s)
function MG_Add takes integer kind, unit c, unit t, real x, real y, real dt, real d, effect f returns nothing
    if MG_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set MG_PK[MG_N] = kind
    set MG_PC[MG_N] = c
    set MG_PU[MG_N] = t
    set MG_PX[MG_N] = x
    set MG_PY[MG_N] = y
    set MG_PT[MG_N] = dt
    set MG_PD[MG_N] = d
    set MG_PF[MG_N] = f
    set MG_N = MG_N + 1
endfunction

function MG_Land takes integer i returns nothing
    local unit c = MG_PC[i]
    local unit t = MG_PU[i]
    local real x = MG_PX[i]
    local real y = MG_PY[i]
    local group g
    local unit u
    call DestroyEffect(MG_PF[i])
    if GetUnitTypeId(c) == 0 or (MG_PK[i] != 1 and GetWidgetLife(c) <= 0.405) then
        set c = null
        set t = null
        return
    endif
    if MG_PK[i] == 1 then
        // Storm Hammer: the bolt's own stun has landed; damage and splash
        if t != null and GetUnitTypeId(t) != 0 then
            call DestroyEffect(AddSpecialEffectTarget("@CLAPFX@", t, "origin"))
            if MG_Foe(t, GetOwningPlayer(c)) then
                call MG_Dmg(c, t, MG_PD[i])
            endif
            call MG_Area(c, GetUnitX(t), GetUnitY(t), @Q_SPLASH_R@, MG_PD[i] * @Q_SPLASH@, t)
        endif
    elseif MG_PK[i] == 2 then
        call MG_Fx("@HANDFX@", x, y, 1.2, 255, 120, 80)
        call MG_Fx("@FIREBOOM@", x, y, 1.0, 255, 160, 100)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, @HAND_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if MG_Foe(u, GetOwningPlayer(c)) then
                call MG_Dmg(c, u, MG_PD[i])
                call MG_Stun(GetOwningPlayer(c), u, 2)
            endif
        endloop
        call DestroyGroup(g)
    else
        call MG_Fx("@FLAMEFX@", x, y, 2.4, 255, 140, 60)
        call MG_Fx("@FIREBOOM@", x, y, 1.6, 255, 140, 60)
        call MG_Area(c, x, y, @FIRE_R@, MG_PD[i], null)
    endif
    set g = null
    set u = null
    set c = null
    set t = null
endfunction

function MG_KnockEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer n = LoadInteger(MG_HT, k, 21)
    local real a = LoadReal(MG_HT, k, 20)
    local real x
    local real y
    if n <= 0 or GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
        call GroupRemoveUnit(MG_Knock, u)
        call RemoveSavedInteger(MG_HT, k, 21)
    else
        set x = GetUnitX(u) + @KNOCK_STEP@ * Cos(a)
        set y = GetUnitY(u) + @KNOCK_STEP@ * Sin(a)
        if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call SetUnitX(u, x)
            call SetUnitY(u, y)
        else
            set n = 1
        endif
        call SaveInteger(MG_HT, k, 21, n - 1)
    endif
    set u = null
endfunction

function MG_Fast takes nothing returns nothing
    local integer i = 0
    set MG_Clock = MG_Clock + 0.05
    loop
        exitwhen i >= MG_N
        set MG_PT[i] = MG_PT[i] - 0.05
        if MG_PT[i] <= 0.0 then
            call MG_Land(i)
            set MG_N = MG_N - 1
            set MG_PK[i] = MG_PK[MG_N]
            set MG_PC[i] = MG_PC[MG_N]
            set MG_PU[i] = MG_PU[MG_N]
            set MG_PX[i] = MG_PX[MG_N]
            set MG_PY[i] = MG_PY[MG_N]
            set MG_PT[i] = MG_PT[MG_N]
            set MG_PD[i] = MG_PD[MG_N]
            set MG_PF[i] = MG_PF[MG_N]
            set MG_PC[MG_N] = null
            set MG_PU[MG_N] = null
            set MG_PF[MG_N] = null
        else
            set i = i + 1
        endif
    endloop
    call ForGroup(MG_Knock, function MG_KnockEach)
endfunction

//---------------------------------------------------------------- Stoneform, the Avatar's end
function MG_Tint takes unit h returns nothing
    if GetUnitTypeId(h) == '@ALT@' then
        call SetUnitVertexColor(h, @DIA_R@, @DIA_G@, @DIA_B@, 255)
    else
        call SetUnitVertexColor(h, 255, 255, 255, 255)
    endif
endfunction

function MG_Stone takes unit h returns nothing
    local integer k = GetHandleId(h)
    if GetUnitTypeId(h) == '@ALT@' then
        call SaveReal(MG_HT, k, 11, MG_Clock + @STONE_CD2@)
    else
        call SaveReal(MG_HT, k, 11, MG_Clock + @STONE_CD@)
    endif
    call SaveReal(MG_HT, k, 10, MG_Clock + @STONE_T@)
    call SaveBoolean(MG_HT, k, 12, true)
    call SetWidgetLife(h, GetWidgetLife(h) + BlzGetUnitMaxHP(h) * @STONE_HEAL@)
    if GetUnitTypeId(h) == '@ALT@' then
        call SetUnitVertexColor(h, 220, 245, 255, 255)
        call DestroyEffect(AddSpecialEffectTarget("@DIAFX@", h, "origin"))
    else
        call SetUnitVertexColor(h, 120, 120, 120, 255)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@STONEFX@", h, "origin"))
    call MG_Float(h, "Stoneform", 208, 176, 128)
endfunction

function MG_AvatarEnd takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer add = LoadInteger(MG_HT, k, 14)
    local real life
    if add > 0 then
        set life = GetWidgetLife(h)
        call BlzSetUnitMaxHP(h, BlzGetUnitMaxHP(h) - add)
        if life > 0.405 then
            call SetWidgetLife(h, RMaxBJ(1.0, RMinBJ(life, I2R(BlzGetUnitMaxHP(h)))))
        endif
        call RemoveSavedInteger(MG_HT, k, 14)
    endif
    call SaveReal(MG_HT, k, 13, 0.0)
    if LoadReal(MG_HT, k, 16) > 0.0 then
        call SetUnitScale(h, LoadReal(MG_HT, k, 16), LoadReal(MG_HT, k, 16), LoadReal(MG_HT, k, 16))
        call RemoveSavedReal(MG_HT, k, 16)
    endif
    if LoadEffectHandle(MG_HT, k, 15) != null then
        call DestroyEffect(LoadEffectHandle(MG_HT, k, 15))
        call RemoveSavedHandle(MG_HT, k, 15)
    endif
endfunction

function MG_HalfEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if LoadBoolean(MG_HT, k, 12) and MG_Clock >= LoadReal(MG_HT, k, 10) then
        call SaveBoolean(MG_HT, k, 12, false)
        call MG_Tint(h)
    endif
    if LoadInteger(MG_HT, k, 14) > 0 and (MG_Clock >= LoadReal(MG_HT, k, 13) or GetWidgetLife(h) <= 0.405) then
        call MG_AvatarEnd(h)
    endif
    set h = null
endfunction

function MG_Half takes nothing returns nothing
    call ForGroup(MG_G, function MG_HalfEach)
endfunction

//---------------------------------------------------------------- damage: Stoneform, Avatar, the clan, Ironfoe
function MG_Cleave takes unit s, unit v, real amt returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), @R_CLEAVE_R@, null)
    set MG_Busy = true
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != v and MG_Foe(u, GetOwningPlayer(s)) and not IsUnitType(u, UNIT_TYPE_FLYING) then
            call UnitDamageTarget(s, u, amt, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call DestroyEffect(AddSpecialEffectTarget("@CLEAVEFX@", u, "chest"))
        endif
    endloop
    set MG_Busy = false
    call DestroyGroup(g)
    set g = null
endfunction

function MG_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local player p
    local integer pid
    local integer kv = GetHandleId(v)
    local real k
    // Magni hurt: Stoneform (turns on when the hit would take him under the line), the Avatar
    if MG_IsMg(v) and d > 0.0 and GetWidgetLife(v) > 0.405 and not IsUnitIllusion(v) then
        if MG_Clock >= LoadReal(MG_HT, kv, 10) and MG_Clock >= LoadReal(MG_HT, kv, 11) and GetWidgetLife(v) - d < BlzGetUnitMaxHP(v) * @STONE_AT@ then
            call MG_Stone(v)
        endif
        if MG_Clock < LoadReal(MG_HT, kv, 10) then
            if GetUnitTypeId(v) == '@ALT@' then
                set d = d * (1.0 - @STONE_DR2@)
            else
                set d = d * (1.0 - @STONE_DR@)
            endif
        endif
        if MG_Clock < LoadReal(MG_HT, kv, 13) then
            set d = d * (1.0 - @R_DR@)
        endif
        call BlzSetEventDamage(d)
    endif
    if MG_Busy or d <= 0.0 or s == null or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
        set s = null
        set v = null
        return
    endif
    set p = GetOwningPlayer(s)
    set pid = GetPlayerId(p)
    if pid > 11 or not IsUnitEnemy(v, p) or IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set s = null
        set v = null
        return
    endif
    if MG_IsMg(s) then
        if MG_Clock < LoadReal(MG_HT, GetHandleId(s), 13) then
            call MG_Cleave(s, v, d * @R_CLEAVE@)
        endif
    elseif MG_Lead[pid] and MG_Dwarf(s) then
        set k = MG_ArmyDmg[pid]
        if MG_Won[pid] then
            set k = k + @CLAN_K2@
        else
            set k = k + @CLAN_K@
        endif
        if MG_Clock < LoadReal(MG_HT, GetHandleId(s), 80) then
            set k = k + @R_ARMY_K@
        endif
        set d = d * (1.0 + k)
        call BlzSetEventDamage(d)
    endif
    // Ironfoe: the bearer's attack strikes three times
    if IsUnitInGroup(s, MG_Bear) and GetRandomInt(1, 100) <= @IRONFOE_PCT@ and UnitHasItemOfTypeBJ(s, '@IRONFOE@') then
        set d = d * 3.0
        call BlzSetEventDamage(d)
        call DestroyEffect(AddSpecialEffectTarget("@CLAPFX@", v, "origin"))
        call MG_Float(s, "Ironfoe!", 255, 204, 0)
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- spells
function MG_CastQ takes unit c, unit t returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@Q@')
    local real dist
    if t == null then
        return
    endif
    set dist = SquareRoot((GetUnitX(t) - GetUnitX(c)) * (GetUnitX(t) - GetUnitX(c)) + (GetUnitY(t) - GetUnitY(c)) * (GetUnitY(t) - GetUnitY(c)))
    call MG_Add(1, c, t, 0.0, 0.0, dist / @Q_SPEED@, MG_QDmg[lv] + MG_Str(c), null)
endfunction

function MG_CastW takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local group g = CreateGroup()
    local unit u
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer k
    call MG_Fx("@CLAPFX@", x, y, 1.6, 255, 220, 160)
    call MG_Fx("@QUAKEFX@", x, y, 1.2, 255, 255, 255)
    call GroupEnumUnitsInRange(g, x, y, @W_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if MG_Foe(u, GetOwningPlayer(c)) then
            call MG_Dmg(c, u, MG_WDmg[lv] + MG_Str(c))
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                call IssueTargetOrder(MG_Dummy(GetOwningPlayer(c), GetUnitX(u), GetUnitY(u), '@SLOW@', 1), "slow", u)
            endif
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_FLYING) and GetUnitTypeId(u) != '@BOSS@' and GetUnitTypeId(u) != '@RAGNAROS@' then
                set k = GetHandleId(u)
                call SaveReal(MG_HT, k, 20, Atan2(GetUnitY(u) - y, GetUnitX(u) - x))
                call SaveInteger(MG_HT, k, 21, @KNOCK_N@)
                call GroupAddUnit(MG_Knock, u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function MG_CastE takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@E@')
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call MG_Fx("@ROARFX@", GetUnitX(c), GetUnitY(c), 1.5, 255, 220, 160)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @E_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u == c or MG_Army(u, p) then
            call IssueTargetOrder(MG_Dummy(p, GetUnitX(u), GetUnitY(u), '@RALLY@', lv), "innerfire", u)
            call IssueTargetOrder(MG_Dummy(p, GetUnitX(u), GetUnitY(u), '@HASTE@', lv), "bloodlust", u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function MG_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    local group g = CreateGroup()
    local unit u
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local player p = GetOwningPlayer(c)
    call MG_Fx("@STOMPFX@", x, y, 2.2, 255, 220, 160)
    call MG_Fx("@QUAKEFX@", x, y, 2.0, 255, 255, 255)
    call GroupEnumUnitsInRange(g, x, y, @R_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if MG_Foe(u, p) then
            call MG_Dmg(c, u, @R_DMG@ + @R_K@ * MG_Str(c))
            call MG_Stun(p, u, 1)
        endif
    endloop
    // the Avatar: life, size, damage taken (the damage handler), cleave
    if LoadInteger(MG_HT, k, 14) == 0 then
        call BlzSetUnitMaxHP(c, BlzGetUnitMaxHP(c) + @R_HP@)
        call SaveInteger(MG_HT, k, 14, @R_HP@)
    endif
    if LoadReal(MG_HT, k, 16) <= 0.0 then
        // his own scale (sizes.py sets it per model), put back when the Avatar ends
        call SaveReal(MG_HT, k, 16, BlzGetUnitRealField(c, UNIT_RF_SCALING_VALUE))
    endif
    call SetWidgetLife(c, GetWidgetLife(c) + @R_HP@)
    call SaveReal(MG_HT, k, 13, MG_Clock + @R_T@)
    call SetUnitScale(c, LoadReal(MG_HT, k, 16) * @R_SCALE@, LoadReal(MG_HT, k, 16) * @R_SCALE@, LoadReal(MG_HT, k, 16) * @R_SCALE@)
    if LoadEffectHandle(MG_HT, k, 15) == null then
        call SaveEffectHandle(MG_HT, k, 15, AddSpecialEffectTarget("@AVATARFX@", c, "origin"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@AVATARCAST@", c, "origin"))
    // his dwarves nearby hit harder for the same time
    call GroupEnumUnitsInRange(g, x, y, @R_ARMY_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if MG_Army(u, p) then
            call SaveReal(MG_HT, GetHandleId(u), 80, MG_Clock + @R_T@)
            call DestroyEffect(AddSpecialEffectTarget("@ROARFX@", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function MG_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if MG_IsMg(c) then
        if id == '@Q@' then
            call MG_CastQ(c, GetSpellTargetUnit())
        elseif id == '@W@' then
            call MG_CastW(c)
        elseif id == '@E@' then
            call MG_CastE(c)
        elseif id == '@R@' then
            call MG_CastR(c)
        endif
    endif
    set c = null
endfunction

function MG_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        call GroupRemoveUnit(MG_Knock, u)
        // the boss keeps its data: MG_OnBossDeath (its own trigger) may run after this one
        if GetUnitTypeId(u) != '@BOSS@' then
            call FlushChildHashtable(MG_HT, k)
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the clan's armor (every second)
function MG_ArmyEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer want = 0
    local integer have = LoadInteger(MG_HT, k, 30)
    if MG_Lead[MG_CurP] and MG_Army(u, Player(MG_CurP)) then
        set want = 1
        if MG_Won[MG_CurP] then
            set want = 2
        endif
    endif
    if want != have then
        if want == 0 then
            call UnitRemoveAbility(u, '@ARMOR@')
            call RemoveSavedInteger(MG_HT, k, 30)
        else
            if have == 0 then
                call UnitAddAbility(u, '@ARMOR@')
            endif
            call SetUnitAbilityLevel(u, '@ARMOR@', want)
            call SaveInteger(MG_HT, k, 30, want)
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the Bronzebeard Seals and Ironfoe
// attribute bonus as a tracked delta on the hero's base stats (like nazgrim NZ_Stats)
function MG_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(MG_HT, id, 40)
    local integer da = a - LoadInteger(MG_HT, id, 41)
    local integer dn = n - LoadInteger(MG_HT, id, 42)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(MG_HT, id, 40, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(MG_HT, id, 41, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(MG_HT, id, 42, n)
    endif
endfunction

function MG_BearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(MG_Bear, u)
        set u = null
        return
    endif
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, MG_IId[i]) then
            set any = true
            set st = st + MG_IStr[i] * food
            set al = al + MG_IAll[i] * food
            if pid <= 11 then
                set MG_ArmyDmg[pid] = RMaxBJ(MG_ArmyDmg[pid], MG_IDmg[i])
            endif
        endif
        set i = i + 1
    endloop
    call MG_Stats(u, R2I(st + al), R2I(al), R2I(al))
    if not any then
        call GroupRemoveUnit(MG_Bear, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the trial of Blackrock Depths
function MG_AddUnit takes unit h, unit e, integer id, real a, integer hp, integer dmg returns nothing
    local real x = GetUnitX(e) + 250.0 * Cos(a)
    local real y = GetUnitY(e) + 250.0 * Sin(a)
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, a * bj_RADTODEG)
    if hp > 0 then
        call BlzSetUnitMaxHP(n, hp)
        call SetUnitState(n, UNIT_STATE_LIFE, I2R(hp))
    endif
    if dmg > 0 then
        call BlzSetUnitBaseDamage(n, dmg, 0)
    endif
    call SaveUnitHandle(MG_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(MG_Adds, n)
    call MG_Fx("@FIREBOOM@", x, y, 0.8, 255, 140, 60)
    call RemoveGuardPosition(n)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function MG_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(MG_HT, GetHandleId(u), 50) == MG_Cur then
        call GroupRemoveUnit(MG_Adds, u)
        call FlushChildHashtable(MG_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function MG_ClearAdds takes unit h returns nothing
    set MG_Cur = h
    call ForGroup(MG_Adds, function MG_ClearEach)
endfunction

function MG_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(MG_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(MG_Adds, u)
        call FlushChildHashtable(MG_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function MG_Start takes unit h, boolean again returns nothing
    local player p = GetOwningPlayer(h)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 450.0 * Cos(a)
    local real y = GetUnitY(h) + 450.0 * Sin(a)
    local integer t = 0
    local integer i = 0
    local integer k = GetHandleId(h)
    local unit e
    loop
        exitwhen i >= @NT@
        if food >= MG_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h)
        set y = GetUnitY(h)
    endif
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, MG_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(MG_THp[t]))
    call BlzSetUnitBaseDamage(e, MG_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, MG_TDmax[t] - MG_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, MG_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(MG_TArm[t]))
    call SaveUnitHandle(MG_HT, GetHandleId(e), 50, h)
    call SaveInteger(MG_HT, GetHandleId(e), 51, t)
    call TriggerRegisterUnitEvent(MG_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(MG_HT, k, 0, 1)
    call SaveUnitHandle(MG_HT, k, 1, e)
    call SaveInteger(MG_HT, k, 3, 0)
    call SaveInteger(MG_HT, k, 4, 0)
    call MG_Fx("@FIREBOOM@", x, y, 1.6, 255, 140, 60)
    call MG_Fx("@HANDFX@", x, y, 1.5, 255, 120, 80)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    if t >= @IRON_FROM@ then
        call MG_AddUnit(h, e, '@RIFLE@', a + 2.0, 0, 0)
        call MG_AddUnit(h, e, '@RIFLE@', a - 2.0, 0, 0)
        call MG_AddUnit(h, e, '@GUARD@', a + 3.1416, 0, 0)
    endif
    if t >= @LAVA_FROM@ then
        call MG_AddUnit(h, e, '@LAVA@', a + 1.2, 0, 0)
        call MG_AddUnit(h, e, '@LAVA@', a - 1.2, 0, 0)
    endif
    call Msg("|cffff6040Emperor Dagran Thaurissan|r rises from Blackrock Depths to face " + GetPlayerName(p) + "'s Magni (" + I2S(food) + " food).")
    if again then
        call MG_SayD(e, "@L_RETURN@")
    else
        call MG_SayD(e, MG_LIn[t])
        call MG_SayM(h, "@L_REPLY@")
    endif
    set e = null
endfunction

function MG_Withdraw takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(MG_HT, k, 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call MG_SayD(e, "@L_WITHDRAW@")
            call MG_Fx("@FIREBOOM@", GetUnitX(e), GetUnitY(e), 1.5, 255, 140, 60)
            call FlushChildHashtable(MG_HT, GetHandleId(e))
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(MG_HT, k, 1)
    endif
    call MG_ClearAdds(h)
    call SaveInteger(MG_HT, k, 0, 3)
    set e = null
endfunction

function MG_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call MG_AvatarEnd(h)
    if LoadBoolean(MG_HT, k, 12) then
        call SaveBoolean(MG_HT, k, 12, false)
        call SaveReal(MG_HT, k, 10, 0.0)
        call MG_Tint(h)
    endif
    call SaveInteger(MG_HT, k, 0, 4)
    call SaveInteger(MG_HT, k, 2, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call MG_Fx("@QUAKEFX@", GetUnitX(h), GetUnitY(h), 2.5, 255, 255, 255)
    call MG_Fx("@DIAFX@", GetUnitX(h), GetUnitY(h), 2.0, 170, 225, 255)
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    call MG_SayM(h, "@L_ASCEND@")
endfunction

function MG_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(MG_HT, k, 50)
    local integer t = LoadInteger(MG_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call FlushChildHashtable(MG_HT, k)
    call CreateItem(MG_IId[t], x, y)
    call MG_Fx("@FIREBOOM@", x, y, 1.5, 255, 140, 60)
    call PingMinimap(x, y, 4.0)
    call MG_SayD(e, MG_LOut[t])
    call Msg("Dagran Thaurissan leaves the |cffd0b080" + MG_IName[t] + "|r behind.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(MG_HT, GetHandleId(h), 1)
        call MG_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call MG_Ceremony(h)
        else
            call SaveInteger(MG_HT, GetHandleId(h), 0, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// one second of the fight: Hand of Thaurissan, Avatar of Flame, his anger at half life, Ragnaros, the lines
function MG_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer ke = GetHandleId(e)
    local integer t = LoadInteger(MG_HT, ke, 51)
    local integer s = LoadInteger(MG_HT, k, 3) + 1
    local integer said = LoadInteger(MG_HT, k, 4)
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local effect f
    call SaveInteger(MG_HT, k, 3, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    // half life: the forge's anger (and the Firelord at the top tier)
    if pct <= 0.50 and BlzBitAnd(said, 1) == 0 then
        set said = said + 1
        call MG_Fx("@FLAMEFX@", GetUnitX(e), GetUnitY(e), 1.6, 255, 140, 60)
        call BlzSetUnitAttackCooldown(e, MG_TCd[t] / @ANGER_AS@, 0)
        call BlzSetUnitBaseDamage(e, R2I((MG_TDmin[t] - 1) * @ANGER_DMG@), 0)
        call SetUnitVertexColor(e, 255, 90, 60, 255)
        call MG_SayD(e, "@L_ANGER@")
        call MG_SayM(h, "@L_N50@")
        set a = GetUnitFacing(e) * bj_DEGTORAD
        if t >= @LAVA_FROM@ then
            call MG_AddUnit(h, e, '@LAVA@', a + 1.6, 0, 0)
            call MG_AddUnit(h, e, '@LAVA@', a - 1.6, 0, 0)
        endif
        if t >= @NT@ - 1 then
            call MG_AddUnit(h, e, '@RAGNAROS@', a + 3.1416, @RAG_HP@, @RAG_DMG@)
            call MG_Fx("@VOLCANO@", GetUnitX(e) + 250.0 * Cos(a + 3.1416), GetUnitY(e) + 250.0 * Sin(a + 3.1416), 1.5, 255, 255, 255)
            call Msg("|cffff8000Ragnaros:|r \"@L_RAGNAROS@\"")
        endif
    endif
    call SaveInteger(MG_HT, k, 4, said)
    // Hand of Thaurissan: every 8 s on Magni's spot
    if ModuloInteger(s, 8) == 3 and IsUnitInRange(e, h, 1200.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @HAND_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 255, 120, 80)
        call MG_Add(2, e, null, GetUnitX(h), GetUnitY(h), 1.5, MG_THand[t], f)
        if s == 3 then
            call MG_Float(e, "@L_HAND@", 255, 96, 64)
        endif
    endif
    // Avatar of Flame: every 12 s from tier III, a ring of fire around Dagran
    if MG_TFire[t] > 0.0 and ModuloInteger(s, 12) == 7 then
        call SetUnitAnimation(e, "slam")
        call QueueUnitAnimation(e, "stand ready")
        set f = AddSpecialEffect("@MARKER@", GetUnitX(e), GetUnitY(e))
        call BlzSetSpecialEffectScale(f, @FIRE_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 255, 140, 60)
        call MG_Add(3, e, null, GetUnitX(e), GetUnitY(e), 1.2, MG_TFire[t], f)
    endif
    set f = null
endfunction

function MG_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(MG_HT, k, 0)
    local integer pid = GetPlayerId(GetOwningPlayer(h))
    local unit e
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set MG_Lead[pid] = true
            if GetUnitTypeId(h) == '@ALT@' then
                set MG_Won[pid] = true
            endif
        endif
        if st == 1 then
            set e = LoadUnitHandle(MG_HT, k, 1)
            if e != null and GetWidgetLife(e) > 0.405 then
                call MG_Fight(h, e)
            elseif e == null or GetUnitTypeId(e) == 0 then
                call SaveInteger(MG_HT, k, 0, 3)
            endif
        elseif st == 4 then
            call SaveInteger(MG_HT, k, 2, LoadInteger(MG_HT, k, 2) - 1)
            if LoadInteger(MG_HT, k, 2) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(MG_HT, k, 0, 2)
                call Msg("|cffd0b080Magni Bronzebeard|r (" + GetPlayerName(GetOwningPlayer(h)) + ") becomes |cffaae1ffthe Diamond King|r.")
            endif
        elseif st == 5 then
            call MG_Ceremony(h)
        elseif st == 2 then
            // the morph to the Diamond King (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(MG_HT, k, 7) then
                call SaveBoolean(MG_HT, k, 7, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
                call MG_Tint(h)
                call MG_Fx("@DIAFX@", GetUnitX(h), GetUnitY(h), 2.5, 170, 225, 255)
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and not IsUnitIllusion(h) then
            call MG_Start(h, st == 3)
        endif
    elseif st == 1 then
        call MG_Withdraw(h)
    endif
    set e = null
endfunction

function MG_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(MG_G, h)
    else
        call MG_Hero(h)
    endif
    set h = null
endfunction

function MG_Tick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        set MG_Lead[i] = false
        set MG_Won[i] = false
        set MG_ArmyDmg[i] = 0.0
        set i = i + 1
    endloop
    call ForGroup(MG_G, function MG_HeroEach)
    call ForGroup(MG_Bear, function MG_BearEach)
    call ForGroup(MG_Adds, function MG_AddEach)
    set i = 0
    loop
        exitwhen i > 11
        if MG_Lead[i] or MG_HadArm[i] then
            set MG_CurP = i
            call GroupEnumUnitsOfPlayer(MG_Enum, Player(i), null)
            call ForGroup(MG_Enum, function MG_ArmyEach)
            call GroupClear(MG_Enum)
        endif
        set MG_HadArm[i] = MG_Lead[i]
        set i = i + 1
    endloop
endfunction

function MG_Track takes unit u returns nothing
    if MG_IsMg(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, MG_G) then
        call GroupAddUnit(MG_G, u)
    endif
endfunction

function MG_OnEnter takes nothing returns nothing
    call MG_Track(GetTriggerUnit())
endfunction

function MG_OnSold takes nothing returns nothing
    call MG_Track(GetSoldUnit())
endfunction

function MG_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == MG_IId[i] and not IsUnitInGroup(GetTriggerUnit(), MG_Bear) then
            call GroupAddUnit(MG_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set MG_TestP first
function MG_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == MG_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if MG_TestMode == 1 and LoadInteger(MG_HT, k, 0) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call MG_Start(h, false)
        elseif MG_TestMode == 2 then
            if LoadInteger(MG_HT, k, 0) == 1 then
                call MG_Withdraw(h)
            endif
            call MG_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function MG_TestTrial takes nothing returns nothing
    set MG_TestMode = 1
    call ForGroup(MG_G, function MG_TestEach)
endfunction

function MG_TestAscend takes nothing returns nothing
    set MG_TestMode = 2
    call ForGroup(MG_G, function MG_TestEach)
endfunction

function MG_Init takes nothing returns nothing
    local trigger t
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set MG_HT = InitHashtable()
    set MG_G = CreateGroup()
    set MG_Bear = CreateGroup()
    set MG_Adds = CreateGroup()
    set MG_Knock = CreateGroup()
    set MG_Enum = CreateGroup()
    call MG_Data()
    set MG_TrgDie = CreateTrigger()
    call TriggerAddAction(MG_TrgDie, function MG_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function MG_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function MG_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function MG_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function MG_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function MG_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function MG_OnDamaging)
    call TimerStart(CreateTimer(), 1.0, true, function MG_Tick)
    call TimerStart(CreateTimer(), 0.5, true, function MG_Half)
    call TimerStart(CreateTimer(), 0.05, true, function MG_Fast)
    set t = null
endfunction

'''

KNOCK_N = 7


def jass():
    import azshara
    rep = {
        '@HERO@': HERO, '@ALT@': ALT, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH,
        '@STUN@': STUN, '@SLOW@': SLOW, '@ARMOR@': ARMOR, '@RALLY@': RALLY, '@HASTE@': HASTE, '@BOSS@': BOSS,
        '@RIFLE@': RIFLE, '@GUARD@': GUARD, '@LAVA@': LAVA, '@RAGNAROS@': RAGNAROS, '@IRONFOE@': IRONFOE,
        '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
        '@DIA_R@': str(DIAMOND[0]), '@DIA_G@': str(DIAMOND[1]), '@DIA_B@': str(DIAMOND[2]),
        '@STONE_AT@': '%.2f' % STONE_AT, '@STONE_T@': '%.1f' % STONE_T, '@STONE_HEAL@': '%.2f' % STONE_HEAL,
        '@STONE_DR@': '%.2f' % STONE_DR, '@STONE_CD@': '%.1f' % STONE_CD, '@STONE_DR2@': '%.2f' % STONE_DR2,
        '@STONE_CD2@': '%.1f' % STONE_CD2, '@CLAN_K@': '%.2f' % CLAN_K, '@CLAN_K2@': '%.2f' % CLAN_K2,
        '@Q_SPLASH@': '%.2f' % Q_SPLASH, '@Q_SPLASH_R@': '%.1f' % Q_SPLASH_R, '@Q_SPEED@': '%d.0' % Q_SPEED,
        '@W_R@': '%.1f' % W_R, '@KNOCK_N@': str(KNOCK_N), '@KNOCK_STEP@': '%.2f' % (W_KNOCK / KNOCK_N),
        '@E_R@': '%.1f' % E_R,
        '@R_DMG@': '%d.0' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R, '@R_T@': '%.1f' % R_T,
        '@R_HP@': str(R_HP), '@R_DR@': '%.2f' % R_DR, '@R_CLEAVE@': '%.2f' % R_CLEAVE,
        '@R_CLEAVE_R@': '%.1f' % R_CLEAVE_R, '@R_ARMY_K@': '%.2f' % R_ARMY_K, '@R_ARMY_R@': '%.1f' % R_ARMY_R,
        '@R_SCALE@': '%.2f' % R_SCALE, '@IRONFOE_PCT@': str(IRONFOE_PCT),
        '@IRON_FROM@': str(IRON_FROM), '@LAVA_FROM@': str(LAVA_FROM), '@RAG_HP@': str(RAG_HP),
        '@RAG_DMG@': str(RAG_DMG), '@ANGER_AS@': '%.2f' % ANGER_AS, '@ANGER_DMG@': '%.2f' % ANGER_DMG,
        '@HAND_R@': '%.1f' % HAND_R, '@FIRE_R@': '%.1f' % FIRE_R,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@CLAPFX@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@QUAKEFX@': _fx('Abilities', 'Spells', 'Orc', 'EarthQuake', 'EarthQuakeTarget.mdl'),
        '@STOMPFX@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@ROARFX@': _fx('Abilities', 'Spells', 'NightElf', 'BattleRoar', 'RoarCaster.mdl'),
        '@AVATARCAST@': _fx('Abilities', 'Spells', 'Human', 'Avatar', 'AvatarCaster.mdl'),
        '@AVATARFX@': _fx('Abilities', 'Spells', 'Human', 'InnerFire', 'InnerFireTarget.mdl'),
        '@STONEFX@': _fx('Abilities', 'Spells', 'Human', 'Defend', 'DefendCaster.mdl'),
        '@DIAFX@': _fx('Abilities', 'Spells', 'Items', 'AIam', 'AIamTarget.mdl'),
        '@CLEAVEFX@': _fx('Abilities', 'Spells', 'Other', 'Cleave', 'CleaveDamageTarget.mdl'),
        '@HANDFX@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoDeath.mdl'),
        '@VOLCANO@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoMissile.mdl'),
        '@FLAMEFX@': _fx('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrike1.mdl'),
        '@FIREBOOM@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
    }
    for key, v in FIGHT_LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = trialrerun.patch(JASS, **RR).replace('@DATA@', _data())
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s


def inject(script, mg):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call MG_Init()\n', 1)
