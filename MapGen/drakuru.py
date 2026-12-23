"""Drakuru (H0DK): the troll racial hero of the orcs, reworked 2026-12-09 (hero upgrade batch 3).

Sold in the Hall of the Void.  The old kit (Soul Swarm / Horn of Zul'Drak / Soul Hunger / Drakkari Uprising, standard
abilities set up in heroes3.py) is gone; heroes3.py forwards Drakuru to this module now.

Model  Drakuru - Troll overlord by Pierziz (concept BaiyuGalan), Hive Workshop: the variant without troll souls for
       Drakuru, the one with souls flying around him for Overlord Drakuru after the trial; TrollSoul.mdx (same
       download) is the Soul Swarm missile.

Two forms (one hero, a permanent morph like Nazgrim's, nazgrim.py):
  H0DK  Drakuru, the Drakkari prophet                levels 1..10
  H0DL  Overlord Drakuru                             after he drinks the blood of Rhunok at the loa's altar
STR hero (STR 27 +3.2 / AGI 14 +1.5 / INT 18 +2.0), melee, armor 4, troll.

  Innate  Soul Hoarder: an enemy dying within 900 of him, or one of his own trolls dying anywhere, gives him a soul
          (at most 20, 30 as the Overlord). Each soul: +1 damage and +2% spell damage
  Innate  Drakkari Voodoo (while he lives): his trolls (Headhunters, Berserkers, Witch Doctors, Batriders) get +20%
          attack speed and +40 movement speed; under half life they regain 2% of their life a second (3% as the
          Overlord)
  Q Soul Swarm           a line of 900: damage, slowed 30%; every enemy hit gives a soul
  W Drakuru's Elixir     he and his trolls within 800 heal and get attack speed for 10 s
  E Blood of the Loa     passive: more attack damage and life steal; every 5th attack hexes for 1.5 s
  R Scourge of Zul'Drak  spends every soul: damage in 700 (+20 a soul), raises 4 Scourge trolls (+1 per 4 souls)
                         for 40 s, his trolls within 1200 get +40% attack speed for 12 s
  Level 10: the trial of the Altar of Rhunok - the bear loa (7 food tiers like Thrall); loot: Vials of Loa Blood
  I-VI and the Heart of Rhunok (VII).

Use (through heroes3.py):  OWN_FILES, GLOBALS, jass(), units(), w3a_entries(), w3t_entries()
"""
import os
import trialrerun

from lichking import ability_entries, DUMMY

MODEL_DIR = os.environ.get('MAPGEN_DRAKURU', r'E:\War3\Model\Drakuru - Troll overlord')
OWN_FILES = {   # archive path -> (folder, file in it)
    'war3mapImported\\Drakuru.mdx': (MODEL_DIR, os.path.join('Drakuru No Troll Souls', 'Drakuru.mdx')),
    'war3mapImported\\DrakuruSouls.mdx': (MODEL_DIR, os.path.join('Drakuru - Troll overlord', 'Drakuru_TrollSouls.mdx')),
    'Textures\\Drakuru.blp': (MODEL_DIR, os.path.join('Drakuru No Troll Souls', 'Drakuru.blp')),
    'war3mapImported\\TrollSoul.mdx': (MODEL_DIR, 'TrollSoul.mdx'),
}

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, ALT, HERO_NAME = 'H0DK', 'H0DL', 'Drakuru'
Q, W, E, R = 'A0T1', 'A0T2', 'A0T3', 'A0T4'
SOULS, VOODOO, SOULS2, VOODOO2, MORPH = 'A0T5', 'A0T6', 'A0T7', 'A0T8', 'A0T9'
SLOW, HEX, LUST, VAS, VMS, STUN = 'A0TA', 'A0TB', 'A0TC', 'A0TD', 'A0TE', 'A0TF'
BOSS, SPIRIT, SCOURGE = 'n1D1', 'n1D2', 'n1D3'
GUARD1, GUARD2 = 'nitr', 'nith'
TROLLS = ['ohun', 'otbk', 'odoc', 'otbr']


def btn(name):
    return P + 'BTN%s.blp' % name


ICON_HERO = btn('IceTrollShaman')

# ---------------------------------------------------------------------------------------------- numbers
STATS = [('ustr', 0, 27), ('uagi', 0, 14), ('uint', 0, 18), ('ustp', 2, 3.2), ('uagp', 2, 1.5), ('uinp', 2, 2.0),
         ('upra', 3, 'STR'), ('ua1b', 0, 4), ('udef', 0, 4)]
SOUL_CAP, SOUL_CAP2, SOUL_R, SOUL_SPELL = 20, 30, 900.0, 0.02
V_AS, V_MS, V_AT, V_REGEN, V_REGEN2 = 0.20, 40, 0.50, 0.02, 0.03
Q_DMG, Q_LEN, Q_W0, Q_W1, Q_SPEED, Q_CD, Q_MANA = (150, 250, 350), 900.0, 150.0, 250.0, 1100, 9, (90, 100, 110)
W_HEAL, W_AS, W_T, W_R, W_CD, W_MANA = (150, 250, 350), (0.25, 0.35, 0.45), 10.0, 800.0, 18, (100, 110, 120)
E_DMG, E_K, E_STEAL, E_EVERY, E_HEX = (10, 20, 30), 0.3, (0.10, 0.15, 0.20), 5, 1.5
R_DMG, R_K, R_SOUL, R_R, R_BASE, R_PER, R_UP_T, R_AS, R_AS_T, R_ARMY, R_CD, R_MANA = \
    400, 2.0, 20, 700.0, 4, 4, 40.0, 0.40, 12.0, 1200.0, 120, 200

STR_LINE = '|n|n|cff60ff90Grows with Strength.|r'
CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
FRIEND_TARGET = 'air,ground,friend,self,vulnerable,invulnerable,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'AUcs', 0, 'Q', 'Soul Swarm', btn('CarrionSwarm'), 3, list(Q_MANA), [Q_CD] * 3,
         ['Drakuru unleashes the troll souls he hoards in a wave: %d plus 1 x strength damage to every enemy in a line '
          'of %d; they are slowed by 30%% for 3 seconds. Every enemy hit gives him a soul.'
          % (Q_DMG[i], Q_LEN) + STR_LINE + CD % Q_CD for i in range(3)],
         {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs3': Q_LEN, 'Ucs4': Q_W1, 'aare': Q_W0, 'aran': Q_LEN,
          'amat': 'war3mapImported' + B1 + 'TrollSoul.mdl', 'amsp': Q_SPEED}),
        (W, 'ANcl', 1, 'W', "Drakuru's Elixir", btn('BloodLustOn'), 3, list(W_MANA), [W_CD] * 3,
         ['Drakuru shares his elixir of loa blood: he and his trolls within %d regain %d plus 1 x strength life and '
          'get +%d%% attack speed for %d seconds.' % (W_R, W_HEAL[i], W_AS[i] * 100, W_T) + STR_LINE + CD % W_CD
          for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'battleroar', 'aani': 'spell'}),
        (E, 'AEev', 2, 'E', 'Blood of the Loa', PP + 'PASBTNVampiricAura.blp', 3, [0] * 3, [0] * 3,
         ['The stolen blood of the gods: Drakuru\'s attacks deal %d plus %.1f x strength more damage and he steals '
          '%d%% of it as life. Every %dth attack hexes the enemy for %.1f seconds.'
          % (E_DMG[i], E_K, E_STEAL[i] * 100, E_EVERY, E_HEX) + STR_LINE for i in range(3)],
         {'Eev1': 0.0}),
        (R, 'ANcl', 3, 'R', "Scourge of Zul'Drak", btn('AnimateDead'), 1, [R_MANA], [R_CD],
         ['Drakuru spends every soul he holds: %d plus %d x strength damage, plus %d a soul, to every enemy within %d. '
          'He raises %d Scourge trolls, one more for every %d souls, for %d seconds, and his trolls within %d get '
          '+%d%% attack speed for %d seconds.'
          % (R_DMG, R_K, R_SOUL, R_R, R_BASE, R_PER, R_UP_T, R_ARMY, R_AS * 100, R_AS_T) + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'stomp', 'aani': 'spell'}),
    ]


SOULS_TIP = ('Soul Hoarder', 'An enemy dying within %d of Drakuru, or one of his own trolls dying anywhere, gives him a '
             'soul (at most %d). Each soul gives +1 damage and +%d%% spell damage; Scourge of Zul\'Drak spends them.'
             '|n|n|cff60ff90The bear loa Rhunok waits at his altar: he comes at level 10.|r'
             % (SOUL_R, SOUL_CAP, SOUL_SPELL * 100))
SOULS2_TIP = ('Soul Hoarder', 'As before, but the Overlord holds up to %d souls.' % SOUL_CAP2)
VOODOO_TIP = ('Drakkari Voodoo', 'While Drakuru lives, his trolls (Headhunters, Berserkers, Witch Doctors, Batriders) '
              'get +%d%% attack speed and +%d movement speed; under half life they regain %d%% of their life every '
              'second (more with his Vials of Loa Blood).' % (V_AS * 100, V_MS, V_REGEN * 100))
VOODOO2_TIP = ('Drakkari Voodoo', 'The Overlord\'s voodoo: as before, and his trolls under half life regain %d%% of '
               'their life every second.' % (V_REGEN2 * 100))

# (id, base, name, levels, {field: value or [per level]})
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T7'
RR = dict(prefix='DK', state_key=0, is_hero='DK_IsDk', start='DK_Start(h, false)', boss='Rhunok',
          hero='Drakuru')

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, 'Vial of Loa Blood'),
    (SOULS, 'ACev', SOULS_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('SpiritOfVengeance'), 'abpx': 1, 'abpy': 1,
                                      'atp1': SOULS_TIP[0], 'aub1': SOULS_TIP[1]}),
    (SOULS2, 'ACev', SOULS2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('SpiritOfVengeance'), 'abpx': 1, 'abpy': 1,
                                        'atp1': SOULS2_TIP[0], 'aub1': SOULS2_TIP[1]}),
    (VOODOO, 'ACev', VOODOO_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('BigBadVoodooSpell'), 'abpx': 2, 'abpy': 1,
                                        'atp1': VOODOO_TIP[0], 'aub1': VOODOO_TIP[1]}),
    (VOODOO2, 'ACev', VOODOO2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('BigBadVoodooSpell'), 'abpx': 2, 'abpy': 1,
                                          'atp1': VOODOO2_TIP[0], 'aub1': VOODOO2_TIP[1]}),
    (MORPH, 'ANrg', 'Overlord', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                    'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': ICON_HERO,
                                    'abpx': 3, 'abpy': 1, 'atp1': 'Overlord'}),
    # slow levels: 1 Soul Swarm, 2 Rhunok's Frozen Roar
    (SLOW, 'Aslo', 'Drakuru (slow)', 2, {
        'Slo1': [0.30, 0.40], 'Slo2': [0.0, 0.20], 'adur': 3.0, 'ahdu': 3.0, 'aran': 99999.0, 'amcs': 0,
        'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (HEX, 'AOhx', 'Blood of the Loa (hex)', 1, {
        'adur': E_HEX, 'ahdu': E_HEX, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'atar': UNIT_TARGET}),
    # lust levels: 1-3 Drakuru's Elixir, 4 Scourge of Zul'Drak
    (LUST, 'Ablo', 'Drakuru (frenzy)', 4, {
        'Blo1': list(W_AS) + [R_AS], 'Blo2': 0.0, 'Blo3': 0.0, 'adur': [W_T] * 3 + [R_AS_T],
        'ahdu': [W_T] * 3 + [R_AS_T], 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'atar': FRIEND_TARGET}),
    (VAS, 'AIsx', 'Drakkari Voodoo (attack speed)', 1, {'Isx1': V_AS}),
    (VMS, 'AIms', 'Drakkari Voodoo (speed)', 1, {'Imvb': V_MS}),
    (STUN, 'AHtb', 'Rhunok (stun)', 1, {
        'Htb1': 0.0, 'adur': 1.0, 'ahdu': 0.75, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000,
        'atar': UNIT_TARGET}),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - the scale of Thrall (nazgrim.py)
TIERS = [(0, 2000, 50, 60, 1.0, 3), (50, 2500, 70, 80, 1.2, 5), (100, 3000, 70, 80, 1.5, 6),
         (150, 3500, 90, 100, 1.8, 8), (200, 4500, 120, 140, 2.5, 12), (250, 5000, 180, 200, 3.0, 18),
         (300, 10000, 250, 300, 5.0, 38)]
BASE_COOLDOWN = 1.8
BOSS_MAUL = [120, 160, 200, 260, 340, 450, 650]         # Maul: every 6 s when close, 200 on his prey, stun 1 s
BOSS_ROAR = [80, 110, 140, 180, 240, 320, 480]          # Frozen Roar: every 10 s, 500 around him, slow 40%
BOSS_CHARGE = [0, 0, 150, 200, 270, 360, 550]           # Ice Charge from tier III: every 14 s, leaps on his prey
SPIRITS = [None, None, None, None, (1500, 45), (2000, 60), (3500, 90)]   # 2 Spirit Bears from tier V
GUARD_FROM = 1                                          # Ice Trolls from tier II
ANGER_AS, ANGER_DMG = 1.3, 1.25                         # Rhunok at half life
MAUL_R, ROAR_R, CHARGE_R = 200.0, 500.0, 250.0
LINES = [   # (Rhunok appears, Rhunok defeated)
    ('Another Drakkari come to drink a god dry? Come then, little troll.',
     'You drink... and still you are not full...'),
    ('My priests stand with me, Drakuru. Even they know what you are.',
     'The ice remembers... what you did here...'),
    ('Feel the cold of the north, traitor!',
     'My blood... burns in your veins now...'),
    ('You bring an army to the altar of a god? Coward.',
     'Go, then. Wear my strength. It will poison you.'),
    ('Spirits of the wild, to me! Tear the blood-drinker apart!',
     'The wild... will not forgive this...'),
    ('Zul\'Drak was ours long before your Scourge masters came!',
     'Your masters will throw you away... as you threw us away...'),
    ('I am the last of them, Drakuru. I will not fall like the others!',
     'The last loa falls... Take my heart, and choke on it.'),
]
FIGHT_LINES = {
    'reply': 'Your blood will make me a god, bear.',
    'anger': 'ENOUGH! The bear wakes!',
    'n50': 'Bleed for me, loa. Every drop.',
    'maul': 'Rraaagh!',
    'withdraw': 'Run, little troll. The altar is patient.',
    'return': 'You come back for more? Good.',
    'ascend': 'The blood of a god! Zul\'Drak bows to its Overlord!',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: strength, all stats; army: more damage for his trolls, life steal)
ITEMS = [
    ('I1D1', 'Vial of Loa Blood (I)',   'BTNPotionRed',           0.05, 0.0, 0.10, 0.00),
    ('I1D2', 'Vial of Loa Blood (II)',  'BTNLesserRejuvPotion',   0.10, 0.0, 0.15, 0.00),
    ('I1D3', 'Vial of Loa Blood (III)', 'BTNPotionOfVampirism',   0.15, 0.0, 0.20, 0.00),
    ('I1D4', 'Vial of Loa Blood (IV)',  'BTNGreaterRejuvPotion',  0.20, 0.0, 0.25, 0.00),
    ('I1D5', 'Vial of Loa Blood (V)',   'BTNPotionOfRestoration', 0.25, 0.0, 0.30, 0.00),
    ('I1D6', 'Vial of Loa Blood (VI)',  'BTNPotionPurple',        0.30, 0.0, 0.35, 0.00),
    ('I1D7', 'Heart of Rhunok',         'BTNHeartOfAszune',       0.0, 0.50, 0.50, 0.15),
]
HEART = ITEMS[-1][0]


def _item_text(it):
    (iid, name, icon, st, al, dmg, steal) = it
    own = ('+%.2g Strength' % st) if st else ('+%.2g to all attributes' % al)
    army = '+%d%% damage' % round(dmg * 100)
    if steal:
        army += ', %d%% life steal' % round(steal * 100)
    return ['|cff60ff90The bearer:|r %s per food its owner uses (follows the food).' % own,
            '|cff60ff90The trolls|r of a player with Drakuru (the best item of the player counts): %s.' % army]


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffffcc00%s|r' if iid == HEART else '|cff60ff90%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cff60ff90Drawn from Rhunok, the bear loa, at his altar in Zul\'Drak.|r'),
            ('ides', 3, body), ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


# ---------------------------------------------------------------------------------------------- object data
def w3a_entries():
    return ability_entries(spells(), NEW_ABILITIES)


def _hero_mods(alt):
    sp = spells()
    names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
    mods = [
        ('upro', 3, 'Drakuru'), ('uico', 3, ICON_HERO), ('ussi', 3, ICON_HERO),
        ('umdl', 3, 'war3mapImported' + B1 + ('DrakuruSouls.mdl' if alt else 'Drakuru.mdl')), ('usca', 1, 1.0),
        ('uhab', 3, ','.join(s[0] for s in sp)),
        ('uabi', 3, 'AInv,' + (SOULS2 + ',' + VOODOO2 if alt else SOULS + ',' + VOODOO)), ('ufoo', 0, 5),
        ('urac', 3, 'orc'), ('usnd', 3, 'HeroShadowHunter'), ('ua1t', 3, 'hero'), ('umvs', 0, 300),
    ] + STATS
    if alt:
        mods += [('unam', 3, 'Overlord of Zul\'Drak'), ('utip', 3, 'Overlord Drakuru'),
                 ('utub', 3, 'Drakuru drank the blood of Rhunok, the last bear loa. The souls of slain trolls now '
                             'circle him.|n|nSpells: ' + names + '.')]
    else:
        mods += [('unam', 3, 'Troll Overlord'), ('utip', 3, 'Hire |cff60ff90Drakuru|r'),
                 ('utub', 3, 'Drakuru, the Drakkari prophet who sold Zul\'Drak to the Scourge. A melee hero who '
                             'hoards the souls of the dead and drives the trolls of the Horde: his Headhunters, '
                             'Berserkers, Witch Doctors and Batriders fight faster while he lives. At level 10 the '
                             'bear loa Rhunok waits at his altar - drink his blood and Drakuru becomes the Overlord.'
                             '|n|nSpells: ' + names + '.'),
                 ('ubpx', 0, 0), ('ubpy', 0, 1)]
    return mods


def units():
    t0 = TIERS[0]
    common = [('uabi', 3, ''), ('upgr', 3, ''), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]
    boss = [
        ('unam', 3, 'Rhunok, the Bear Loa'), ('utip', 3, 'Rhunok, the Bear Loa'), ('upro', 3, 'Rhunok'),
        ('ides', 3, 'The last bear loa of Zul\'Drak guards his altar. He comes to test Drakuru at level 10.'),
        ('uico', 3, btn('GrizzlyBear')), ('urac', 3, 'creeps'),
        ('umdl', 3, B1.join(('units', 'creeps', 'PolarBear', 'PolarBear.mdl'))), ('usca', 1, 2.3),
        ('uclr', 0, 215), ('uclg', 0, 235), ('uclb', 0, 255),
        ('uhpm', 0, t0[1]), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, t0[2] - 1), ('ua1d', 0, 1), ('ua1s', 0, t0[3] - t0[2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'), ('ua1r', 0, 150),
        ('uacq', 2, 900.0), ('udef', 0, t0[5]), ('udty', 3, 'large'), ('umvs', 0, 320), ('ulev', 0, 10),
    ] + common
    spirit = [('unam', 3, 'Spirit Bear'), ('utip', 3, 'Spirit Bear'), ('usca', 1, 1.4),
              ('uclr', 0, 150), ('uclg', 0, 210), ('uclb', 0, 255), ('ulev', 0, 8)] + common
    scourge = [('unam', 3, 'Drakkari Scourge Troll'), ('utip', 3, 'Drakkari Scourge Troll'),
               ('uclr', 0, 140), ('uclg', 0, 220), ('uclb', 0, 150), ('ulev', 0, 3)] + common
    return [('Otch', HERO, _hero_mods(False)), ('Otch', ALT, _hero_mods(True)), ('nplg', BOSS, boss),
            ('ngz3', SPIRIT, spirit), ('nitr', SCOURGE, scourge)]


# ---------------------------------------------------------------------------------------------- JASS
def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _fx(*p):
    return BS.join(p)


def _data():
    L = ['function DK_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        sh, sd = SPIRITS[t] or (0, 0)
        L.append('    set DK_TFood[%d] = %d\n    set DK_THp[%d] = %d\n    set DK_TDmin[%d] = %d\n    set DK_TDmax[%d] = %d\n'
                 '    set DK_TCd[%d] = %.4f\n    set DK_TArm[%d] = %d\n    set DK_TMaul[%d] = %d.0\n'
                 '    set DK_TRoar[%d] = %d.0\n    set DK_TCharge[%d] = %d.0\n    set DK_TSpHp[%d] = %d\n'
                 '    set DK_TSpDmg[%d] = %d\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm, t, BOSS_MAUL[t],
                    t, BOSS_ROAR[t], t, BOSS_CHARGE[t], t, sh, t, sd))
        a, b = LINES[t]
        L.append('    set DK_LIn[%d] = "%s"\n    set DK_LOut[%d] = "%s"\n' % (t, _jstr(a), t, _jstr(b)))
    for k, (iid, name, icon, st, al, dmg, steal) in enumerate(ITEMS):
        L.append("    set DK_IId[%d] = '%s'\n    set DK_IName[%d] = \"%s\"\n    set DK_IStr[%d] = %.3f\n"
                 "    set DK_IAll[%d] = %.3f\n    set DK_IDmg[%d] = %.3f\n    set DK_ISteal[%d] = %.3f\n"
                 % (k, iid, k, _jstr(name), k, st, k, al, k, dmg, k, steal))
    for k in range(3):
        L.append('    set DK_QDmg[%d] = %d.0\n    set DK_WHeal[%d] = %d.0\n    set DK_EDmg[%d] = %d.0\n'
                 '    set DK_ESteal[%d] = %.2f\n'
                 % (k + 1, Q_DMG[k], k + 1, W_HEAL[k], k + 1, E_DMG[k], k + 1, E_STEAL[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


GLOBALS = '''    // ---- Drakuru (drakuru.py)
    hashtable DK_HT = null
    group DK_G = null
    group DK_Bear = null
    group DK_Adds = null
    group DK_Enum = null
    trigger DK_TrgDie = null
    boolean DK_Busy = false
    real DK_Clock = 0.0
    unit DK_Cur = null
    unit DK_Dead = null
    player DK_TestP = null
    integer DK_TestMode = 0
    integer DK_CurP = 0
    integer DK_N = 0
    integer array DK_PK
    unit array DK_PC
    unit array DK_PU
    real array DK_PX
    real array DK_PY
    real array DK_PT
    real array DK_PD
    effect array DK_PF
    boolean array DK_Lead
    boolean array DK_Won
    boolean array DK_HadV
    real array DK_ArmyDmg
    real array DK_ArmySteal
    integer array DK_TFood
    integer array DK_THp
    integer array DK_TDmin
    integer array DK_TDmax
    real array DK_TCd
    integer array DK_TArm
    real array DK_TMaul
    real array DK_TRoar
    real array DK_TCharge
    integer array DK_TSpHp
    integer array DK_TSpDmg
    string array DK_LIn
    string array DK_LOut
    integer array DK_IId
    string array DK_IName
    real array DK_IStr
    real array DK_IAll
    real array DK_IDmg
    real array DK_ISteal
    real array DK_QDmg
    real array DK_WHeal
    real array DK_EDmg
    real array DK_ESteal
'''

JASS = r'''//===========================================================================
//  Drakuru (drakuru.py): Soul Hoarder, Drakkari Voodoo, his spells, the trial of the Altar of Rhunok (the bear
//  loa), the Vials of Loa Blood and the Heart of Rhunok
//  Hashtable DK_HT, by unit handle:
//    Drakuru   0 trial state (0 none, 1 fight, 2 done (morph), 3 waiting for him to rise, 4 ceremony, 5 ceremony when
//              he rises), 1 Rhunok, 2 ceremony seconds, 3 fight seconds, 4 lines said (bits), 5 attack counter,
//              6 souls, 7 morph done, 8 base damage before the morph, 9 soul damage applied, 40-42 stats from items
//    any unit  30 voodoo applied
//    Rhunok    50 Drakuru, 51 tier; adds: 50 Drakuru
//  pending list (DK_P*): kind 1 Soul Swarm reaches DK_PU, 2 Maul, 3 Ice Charge
//===========================================================================
@DATA@
function DK_IsDk takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function DK_Troll takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return id == 'ohun' or id == 'otbk' or id == 'odoc' or id == 'otbr'
endfunction

function DK_Army takes unit u, player p returns boolean
    return GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and (DK_Troll(u) or GetUnitTypeId(u) == '@SCOURGE@') and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function DK_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u)
endfunction

function DK_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

function DK_Dummy takes player p, real x, real y, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function DK_Stun takes player p, unit u returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(DK_Dummy(p, GetUnitX(u), GetUnitY(u), '@STUN@', 1), "thunderbolt", u)
    endif
endfunction

function DK_Slow takes player p, unit u, integer lv returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
        call IssueTargetOrder(DK_Dummy(p, GetUnitX(u), GetUnitY(u), '@SLOW@', lv), "slow", u)
    endif
endfunction

// spell damage of this script (the damage handler must not take it for an attack); Drakuru's souls add to it
function DK_Dmg takes unit s, unit u, real amt returns nothing
    if DK_IsDk(s) then
        set amt = amt * (1.0 + @SOUL_SPELL@ * LoadInteger(DK_HT, GetHandleId(s), 6))
    endif
    set DK_Busy = true
    call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set DK_Busy = false
endfunction

function DK_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function DK_Float takes unit u, string s, integer r, integer g, integer b, boolean all returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.020)
    call SetTextTagPosUnit(t, u, 60.0)
    call SetTextTagColor(t, r, g, b, 255)
    call SetTextTagVelocity(t, 0.0, 0.012)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 3.0)
    call SetTextTagFadepoint(t, 2.0)
    call SetTextTagVisibility(t, all or GetLocalPlayer() == GetOwningPlayer(u))
    set t = null
endfunction

// Rhunok speaks ice blue, Drakuru green: chat to everyone and floating text over the speaker
function DK_SayR takes unit u, string s returns nothing
    call Msg("|cffa0d8ffRhunok:|r \"" + s + "\"")
    call DK_Float(u, s, 160, 216, 255, true)
endfunction

function DK_SayD takes unit u, string s returns nothing
    call Msg("|cff60ff90Drakuru:|r \"" + s + "\"")
    call DK_Float(u, s, 96, 255, 144, true)
endfunction

//---------------------------------------------------------------- souls
function DK_SetSouls takes unit h, integer n returns nothing
    local integer k = GetHandleId(h)
    local integer old = LoadInteger(DK_HT, k, 9)
    call SaveInteger(DK_HT, k, 6, n)
    call BlzSetUnitBaseDamage(h, BlzGetUnitBaseDamage(h, 0) + n - old, 0)
    call SaveInteger(DK_HT, k, 9, n)
endfunction

function DK_AddSoul takes unit h, integer d returns nothing
    local integer cap = @SOUL_CAP@
    local integer n = LoadInteger(DK_HT, GetHandleId(h), 6)
    if GetUnitTypeId(h) == '@ALT@' then
        set cap = @SOUL_CAP2@
    endif
    if GetWidgetLife(h) <= 0.405 or n >= cap then
        return
    endif
    set n = IMinBJ(cap, n + d)
    call DK_SetSouls(h, n)
    call DK_Float(h, "Souls " + I2S(n), 96, 255, 144, false)
endfunction

//---------------------------------------------------------------- pending strikes (every 0.05 s)
function DK_Add takes integer kind, unit c, unit t, real x, real y, real dt, real d, effect f returns nothing
    if DK_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set DK_PK[DK_N] = kind
    set DK_PC[DK_N] = c
    set DK_PU[DK_N] = t
    set DK_PX[DK_N] = x
    set DK_PY[DK_N] = y
    set DK_PT[DK_N] = dt
    set DK_PD[DK_N] = d
    set DK_PF[DK_N] = f
    set DK_N = DK_N + 1
endfunction

function DK_Land takes integer i returns nothing
    local unit c = DK_PC[i]
    local unit t = DK_PU[i]
    local real x = DK_PX[i]
    local real y = DK_PY[i]
    local group g
    local unit u
    call DestroyEffect(DK_PF[i])
    if GetUnitTypeId(c) == 0 or (DK_PK[i] != 1 and GetWidgetLife(c) <= 0.405) then
        set c = null
        set t = null
        return
    endif
    if DK_PK[i] == 1 then
        // Soul Swarm reaches an enemy
        if t != null and DK_Foe(t, GetOwningPlayer(c)) then
            call DestroyEffect(AddSpecialEffectTarget("@SOULHIT@", t, "chest"))
            call DK_Dmg(c, t, DK_PD[i])
            call DK_Slow(GetOwningPlayer(c), t, 1)
            call DK_AddSoul(c, 1)
        endif
    else
        if DK_PK[i] == 3 then
            // Ice Charge: Rhunok leaps onto the mark
            call SetUnitPosition(c, x, y)
            call DK_Fx("@NOVA@", x, y, 1.5, 200, 230, 255)
            call DK_Fx("@STOMPFX@", x, y, 1.3, 200, 230, 255)
        else
            call DK_Fx("@MAULFX@", x, y, 1.4, 255, 255, 255)
        endif
        set g = CreateGroup()
        if DK_PK[i] == 3 then
            call GroupEnumUnitsInRange(g, x, y, @CHARGE_R@, null)
        else
            call GroupEnumUnitsInRange(g, x, y, @MAUL_R@, null)
        endif
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if DK_Foe(u, GetOwningPlayer(c)) then
                call DK_Dmg(c, u, DK_PD[i])
                call DK_Stun(GetOwningPlayer(c), u)
            endif
        endloop
        call DestroyGroup(g)
    endif
    set g = null
    set u = null
    set c = null
    set t = null
endfunction

function DK_Fast takes nothing returns nothing
    local integer i = 0
    set DK_Clock = DK_Clock + 0.05
    loop
        exitwhen i >= DK_N
        set DK_PT[i] = DK_PT[i] - 0.05
        if DK_PT[i] <= 0.0 then
            call DK_Land(i)
            set DK_N = DK_N - 1
            set DK_PK[i] = DK_PK[DK_N]
            set DK_PC[i] = DK_PC[DK_N]
            set DK_PU[i] = DK_PU[DK_N]
            set DK_PX[i] = DK_PX[DK_N]
            set DK_PY[i] = DK_PY[DK_N]
            set DK_PT[i] = DK_PT[DK_N]
            set DK_PD[i] = DK_PD[DK_N]
            set DK_PF[i] = DK_PF[DK_N]
            set DK_PC[DK_N] = null
            set DK_PU[DK_N] = null
            set DK_PF[DK_N] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- attacks: Blood of the Loa, the trolls' items
function DK_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local player p
    local integer pid
    local integer k
    local integer lv
    local integer n
    local real steal = 0.0
    if DK_Busy or d <= 0.0 or s == null or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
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
    set k = GetHandleId(s)
    if DK_IsDk(s) then
        set lv = GetUnitAbilityLevel(s, '@E@')
        if lv > 0 then
            set d = d + DK_EDmg[lv] + @E_K@ * DK_Str(s)
            call BlzSetEventDamage(d)
            set steal = DK_ESteal[lv]
            set n = LoadInteger(DK_HT, k, 5) + 1
            if n >= @E_EVERY@ then
                set n = 0
                if GetWidgetLife(v) > 0.405 and not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) then
                    call IssueTargetOrder(DK_Dummy(p, GetUnitX(v), GetUnitY(v), '@HEX@', 1), "hex", v)
                endif
            endif
            call SaveInteger(DK_HT, k, 5, n)
        endif
    elseif DK_Lead[pid] and DK_Army(s, p) and DK_ArmyDmg[pid] > 0.0 then
        set d = d * (1.0 + DK_ArmyDmg[pid])
        call BlzSetEventDamage(d)
        set steal = DK_ArmySteal[pid]
    endif
    if steal > 0.0 and GetWidgetLife(s) > 0.405 then
        call SetWidgetLife(s, GetWidgetLife(s) + d * steal)
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- spells
function DK_CastQ takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@Q@')
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local real a = Atan2(GetSpellTargetY() - y0, GetSpellTargetX() - x0)
    local real ca = Cos(a)
    local real sa = Sin(a)
    local real dmg = DK_QDmg[lv] + DK_Str(c)
    local group g = CreateGroup()
    local unit u
    local real dx
    local real dy
    local real along
    local real side
    call GroupEnumUnitsInRange(g, x0, y0, @Q_LEN@ + 150.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DK_Foe(u, GetOwningPlayer(c)) then
            set dx = GetUnitX(u) - x0
            set dy = GetUnitY(u) - y0
            set along = dx * ca + dy * sa
            set side = RAbsBJ(dy * ca - dx * sa)
            if along > 0.0 and along <= @Q_LEN@ + 50.0 and side <= @Q_W0@ + (@Q_W1@ - @Q_W0@) * along / @Q_LEN@ then
                call DK_Add(1, c, u, 0.0, 0.0, along / @Q_SPEED@, dmg, null)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function DK_CastW takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local real heal = DK_WHeal[lv] + DK_Str(c)
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call DK_Fx("@ELIXIRFX@", GetUnitX(c), GetUnitY(c), 1.6, 120, 255, 140)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @W_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u == c or DK_Army(u, p) then
            call SetWidgetLife(u, GetWidgetLife(u) + heal)
            call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", u, "origin"))
            call IssueTargetOrder(DK_Dummy(p, GetUnitX(u), GetUnitY(u), '@LUST@', lv), "bloodlust", u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function DK_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    local integer n = LoadInteger(DK_HT, k, 6)
    local integer m = @R_BASE@ + n / @R_PER@
    local integer i = 0
    local group g = CreateGroup()
    local unit u
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a
    local player p = GetOwningPlayer(c)
    // the souls are spent after the blast (they still add their spell damage to it)
    call DK_Fx("@NOVAFX@", x, y, 2.5, 120, 255, 140)
    call DK_Fx("@DISSIPATE@", x, y, 2.0, 120, 255, 140)
    call GroupEnumUnitsInRange(g, x, y, @R_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DK_Foe(u, p) then
            call DK_Dmg(c, u, @R_DMG@ + @R_K@ * DK_Str(c) + @R_SOUL@ * n)
            call DestroyEffect(AddSpecialEffectTarget("@SOULHIT@", u, "chest"))
        endif
    endloop
    call DK_SetSouls(c, 0)
    loop
        exitwhen i >= m
        set a = 6.2832 * i / m
        set u = CreateUnit(p, '@SCOURGE@', x + 200.0 * Cos(a), y + 200.0 * Sin(a), a * bj_RADTODEG)
        call UnitApplyTimedLife(u, 'BTLF', @R_UP_T@)
        call DestroyEffect(AddSpecialEffectTarget("@RAISEFX@", u, "origin"))
        set i = i + 1
    endloop
    call GroupEnumUnitsInRange(g, x, y, @R_ARMY@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DK_Army(u, p) then
            call IssueTargetOrder(DK_Dummy(p, GetUnitX(u), GetUnitY(u), '@LUST@', 4), "bloodlust", u)
        endif
    endloop
    call DK_Float(c, "Scourge of Zul'Drak! (" + I2S(n) + " souls)", 96, 255, 144, true)
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function DK_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if DK_IsDk(c) then
        if id == '@Q@' then
            call DK_CastQ(c)
        elseif id == '@W@' then
            call DK_CastW(c)
        elseif id == '@R@' then
            call DK_CastR(c)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------- deaths feed the souls
function DK_SoulEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local player p = GetOwningPlayer(h)
    if GetWidgetLife(h) > 0.405 and DK_Dead != h then
        if IsUnitEnemy(DK_Dead, p) and IsUnitInRange(h, DK_Dead, @SOUL_R@) then
            call DK_AddSoul(h, 1)
        elseif GetOwningPlayer(DK_Dead) == p and DK_Troll(DK_Dead) then
            call DK_AddSoul(h, 1)
        endif
    endif
    set h = null
endfunction

function DK_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    if not IsUnitIllusion(u) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and GetUnitTypeId(u) != '@SCOURGE@' then
        set DK_Dead = u
        call ForGroup(DK_G, function DK_SoulEach)
        set DK_Dead = null
    endif
    // the boss keeps its data: DK_OnBossDeath (its own trigger) may run after this one
    if not IsUnitType(u, UNIT_TYPE_HERO) and GetUnitTypeId(u) != '@BOSS@' then
        call FlushChildHashtable(DK_HT, k)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- Drakkari Voodoo (every second)
function DK_ArmyEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local boolean want = DK_Lead[DK_CurP] and DK_Army(u, Player(DK_CurP))
    local real mx
    if want != LoadBoolean(DK_HT, k, 30) then
        if want then
            call UnitAddAbility(u, '@VAS@')
            call UnitAddAbility(u, '@VMS@')
            call SaveBoolean(DK_HT, k, 30, true)
        else
            call UnitRemoveAbility(u, '@VAS@')
            call UnitRemoveAbility(u, '@VMS@')
            call RemoveSavedBoolean(DK_HT, k, 30)
        endif
    endif
    if want then
        set mx = I2R(BlzGetUnitMaxHP(u))
        if GetWidgetLife(u) < mx * @V_AT@ then
            if DK_Won[DK_CurP] then
                call SetWidgetLife(u, GetWidgetLife(u) + mx * @V_REGEN2@)
            else
                call SetWidgetLife(u, GetWidgetLife(u) + mx * @V_REGEN@)
            endif
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the Vials of Loa Blood, the Heart of Rhunok
// attribute bonus as a tracked delta on the hero's base stats (like nazgrim NZ_Stats)
function DK_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(DK_HT, id, 40)
    local integer da = a - LoadInteger(DK_HT, id, 41)
    local integer dn = n - LoadInteger(DK_HT, id, 42)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(DK_HT, id, 40, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(DK_HT, id, 41, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(DK_HT, id, 42, n)
    endif
endfunction

function DK_BearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(DK_Bear, u)
        set u = null
        return
    endif
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, DK_IId[i]) then
            set any = true
            set st = st + DK_IStr[i] * food
            set al = al + DK_IAll[i] * food
            if pid <= 11 then
                set DK_ArmyDmg[pid] = RMaxBJ(DK_ArmyDmg[pid], DK_IDmg[i])
                set DK_ArmySteal[pid] = RMaxBJ(DK_ArmySteal[pid], DK_ISteal[i])
            endif
        endif
        set i = i + 1
    endloop
    call DK_Stats(u, R2I(st + al), R2I(al), R2I(al))
    if not any then
        call GroupRemoveUnit(DK_Bear, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the trial of the Altar of Rhunok
function DK_AddUnit takes unit h, unit e, integer id, real a, integer hp, integer dmg returns nothing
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
    call SaveUnitHandle(DK_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(DK_Adds, n)
    call DK_Fx("@SPIRITFX@", x, y, 1.0, 200, 230, 255)
    call RemoveGuardPosition(n)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function DK_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(DK_HT, GetHandleId(u), 50) == DK_Cur then
        call GroupRemoveUnit(DK_Adds, u)
        call FlushChildHashtable(DK_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function DK_ClearAdds takes unit h returns nothing
    set DK_Cur = h
    call ForGroup(DK_Adds, function DK_ClearEach)
endfunction

function DK_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(DK_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(DK_Adds, u)
        call FlushChildHashtable(DK_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function DK_Start takes unit h, boolean again returns nothing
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
        if food >= DK_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h)
        set y = GetUnitY(h)
    endif
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, DK_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(DK_THp[t]))
    call BlzSetUnitBaseDamage(e, DK_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, DK_TDmax[t] - DK_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, DK_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(DK_TArm[t]))
    call SaveUnitHandle(DK_HT, GetHandleId(e), 50, h)
    call SaveInteger(DK_HT, GetHandleId(e), 51, t)
    call TriggerRegisterUnitEvent(DK_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(DK_HT, k, 0, 1)
    call SaveUnitHandle(DK_HT, k, 1, e)
    call SaveInteger(DK_HT, k, 3, 0)
    call SaveInteger(DK_HT, k, 4, 0)
    call DK_Fx("@SPIRITFX@", x, y, 1.8, 200, 230, 255)
    call DK_Fx("@NOVA@", x, y, 1.5, 200, 230, 255)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    if t >= @GUARD_FROM@ then
        call DK_AddUnit(h, e, '@GUARD1@', a + 2.0, 0, 0)
        call DK_AddUnit(h, e, '@GUARD1@', a - 2.0, 0, 0)
        call DK_AddUnit(h, e, '@GUARD2@', a + 3.1416, 0, 0)
    endif
    if DK_TSpHp[t] > 0 then
        call DK_AddUnit(h, e, '@SPIRIT@', a + 1.2, DK_TSpHp[t], DK_TSpDmg[t])
        call DK_AddUnit(h, e, '@SPIRIT@', a - 1.2, DK_TSpHp[t], DK_TSpDmg[t])
    endif
    call Msg("|cffa0d8ffRhunok, the bear loa|r wakes at his altar to face " + GetPlayerName(p) + "'s Drakuru (" + I2S(food) + " food).")
    if again then
        call DK_SayR(e, "@L_RETURN@")
    else
        call DK_SayR(e, DK_LIn[t])
        call DK_SayD(h, "@L_REPLY@")
    endif
    set e = null
endfunction

function DK_Withdraw takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(DK_HT, k, 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call DK_SayR(e, "@L_WITHDRAW@")
            call DK_Fx("@SPIRITFX@", GetUnitX(e), GetUnitY(e), 1.5, 200, 230, 255)
            call FlushChildHashtable(DK_HT, GetHandleId(e))
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(DK_HT, k, 1)
    endif
    call DK_ClearAdds(h)
    call SaveInteger(DK_HT, k, 0, 3)
    set e = null
endfunction

function DK_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(DK_HT, k, 0, 4)
    call SaveInteger(DK_HT, k, 2, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call DK_Fx("@NOVAFX@", GetUnitX(h), GetUnitY(h), 3.0, 120, 255, 140)
    call DK_Fx("@RAISEFX@", GetUnitX(h), GetUnitY(h), 2.0, 120, 255, 140)
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    call DK_SayD(h, "@L_ASCEND@")
endfunction

function DK_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(DK_HT, k, 50)
    local integer t = LoadInteger(DK_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call FlushChildHashtable(DK_HT, k)
    call CreateItem(DK_IId[t], x, y)
    call DK_Fx("@SPIRITFX@", x, y, 1.5, 200, 230, 255)
    call PingMinimap(x, y, 4.0)
    call DK_SayR(e, DK_LOut[t])
    call Msg("Rhunok's blood fills the |cff60ff90" + DK_IName[t] + "|r.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(DK_HT, GetHandleId(h), 1)
        call DK_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call DK_Ceremony(h)
        else
            call SaveInteger(DK_HT, GetHandleId(h), 0, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// one second of the fight: Maul, Frozen Roar, Ice Charge, his anger at half life, the lines
function DK_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer ke = GetHandleId(e)
    local integer t = LoadInteger(DK_HT, ke, 51)
    local integer s = LoadInteger(DK_HT, k, 3) + 1
    local integer said = LoadInteger(DK_HT, k, 4)
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local group g
    local unit u
    local effect f
    call SaveInteger(DK_HT, k, 3, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    // half life: the bear wakes (and more spirits from tier V)
    if pct <= 0.50 and BlzBitAnd(said, 1) == 0 then
        set said = said + 1
        call DK_Fx("@ROARFX@", GetUnitX(e), GetUnitY(e), 2.0, 200, 230, 255)
        call BlzSetUnitAttackCooldown(e, DK_TCd[t] / @ANGER_AS@, 0)
        call BlzSetUnitBaseDamage(e, R2I((DK_TDmin[t] - 1) * @ANGER_DMG@), 0)
        call SetUnitVertexColor(e, 255, 200, 200, 255)
        call DK_SayR(e, "@L_ANGER@")
        call DK_SayD(h, "@L_N50@")
        if DK_TSpHp[t] > 0 then
            set a = GetUnitFacing(e) * bj_DEGTORAD
            call DK_AddUnit(h, e, '@SPIRIT@', a + 1.6, DK_TSpHp[t], DK_TSpDmg[t])
            call DK_AddUnit(h, e, '@SPIRIT@', a - 1.6, DK_TSpHp[t], DK_TSpDmg[t])
            if t >= @NT@ - 1 then
                call DK_AddUnit(h, e, '@SPIRIT@', a + 3.1416, DK_TSpHp[t], DK_TSpDmg[t])
            endif
        endif
    endif
    call SaveInteger(DK_HT, k, 4, said)
    // Maul: every 6 s when he is close to Drakuru
    if ModuloInteger(s, 6) == 2 and IsUnitInRange(e, h, 400.0) then
        call SetUnitAnimation(e, "attack slam")
        call QueueUnitAnimation(e, "stand ready")
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @MAUL_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 255, 80, 80)
        call DK_Add(2, e, null, GetUnitX(h), GetUnitY(h), 0.8, DK_TMaul[t], f)
        if s == 2 then
            call DK_Float(e, "@L_MAUL@", 160, 216, 255, true)
        endif
    endif
    // Frozen Roar: every 10 s, around him
    if ModuloInteger(s, 10) == 5 then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        call DK_Fx("@ROARFX@", GetUnitX(e), GetUnitY(e), 2.0, 160, 216, 255)
        call DK_Fx("@NOVA@", GetUnitX(e), GetUnitY(e), 2.0, 200, 230, 255)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(e), GetUnitY(e), @ROAR_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if DK_Foe(u, GetOwningPlayer(e)) then
                call DK_Dmg(e, u, DK_TRoar[t])
                call DK_Slow(GetOwningPlayer(e), u, 2)
            endif
        endloop
        call DestroyGroup(g)
    endif
    // Ice Charge: every 14 s from tier III, he leaps on Drakuru's spot
    if DK_TCharge[t] > 0.0 and ModuloInteger(s, 14) == 9 and IsUnitInRange(e, h, 1400.0) then
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @CHARGE_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 160, 216, 255)
        call DK_Add(3, e, null, GetUnitX(h), GetUnitY(h), 1.2, DK_TCharge[t], f)
    endif
    set g = null
    set u = null
    set f = null
endfunction

function DK_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(DK_HT, k, 0)
    local integer pid = GetPlayerId(GetOwningPlayer(h))
    local integer cur
    local unit e
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set DK_Lead[pid] = true
            if GetUnitTypeId(h) == '@ALT@' then
                set DK_Won[pid] = true
            endif
        endif
        if st == 1 then
            set e = LoadUnitHandle(DK_HT, k, 1)
            if e != null and GetWidgetLife(e) > 0.405 then
                call DK_Fight(h, e)
            elseif e == null or GetUnitTypeId(e) == 0 then
                call SaveInteger(DK_HT, k, 0, 3)
            endif
        elseif st == 4 then
            call SaveInteger(DK_HT, k, 2, LoadInteger(DK_HT, k, 2) - 1)
            if LoadInteger(DK_HT, k, 2) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(DK_HT, k, 0, 2)
                call Msg("|cff60ff90Drakuru|r (" + GetPlayerName(GetOwningPlayer(h)) + ") drinks the blood of Rhunok: |cff60ff90Overlord Drakuru|r rules Zul'Drak.")
            endif
        elseif st == 5 then
            call DK_Ceremony(h)
        elseif st == 2 then
            // the morph to the Overlord (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if not HaveSavedInteger(DK_HT, k, 8) then
                    call SaveInteger(DK_HT, k, 8, BlzGetUnitBaseDamage(h, 0))
                endif
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(DK_HT, k, 7) then
                call SaveBoolean(DK_HT, k, 7, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
                // the souls' damage: put it back if the morph reset the base damage
                set cur = BlzGetUnitBaseDamage(h, 0)
                if HaveSavedInteger(DK_HT, k, 8) and cur != LoadInteger(DK_HT, k, 8) then
                    call BlzSetUnitBaseDamage(h, cur + LoadInteger(DK_HT, k, 9), 0)
                endif
                call DK_Fx("@NOVAFX@", GetUnitX(h), GetUnitY(h), 2.5, 120, 255, 140)
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and not IsUnitIllusion(h) then
            call DK_Start(h, st == 3)
        endif
    elseif st == 1 then
        call DK_Withdraw(h)
    endif
    set e = null
endfunction

function DK_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(DK_G, h)
    else
        call DK_Hero(h)
    endif
    set h = null
endfunction

function DK_Tick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        set DK_Lead[i] = false
        set DK_Won[i] = false
        set DK_ArmyDmg[i] = 0.0
        set DK_ArmySteal[i] = 0.0
        set i = i + 1
    endloop
    call ForGroup(DK_G, function DK_HeroEach)
    call ForGroup(DK_Bear, function DK_BearEach)
    call ForGroup(DK_Adds, function DK_AddEach)
    set i = 0
    loop
        exitwhen i > 11
        if DK_Lead[i] or DK_HadV[i] then
            set DK_CurP = i
            call GroupEnumUnitsOfPlayer(DK_Enum, Player(i), null)
            call ForGroup(DK_Enum, function DK_ArmyEach)
            call GroupClear(DK_Enum)
        endif
        set DK_HadV[i] = DK_Lead[i]
        set i = i + 1
    endloop
endfunction

function DK_Track takes unit u returns nothing
    if DK_IsDk(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, DK_G) then
        call GroupAddUnit(DK_G, u)
    endif
endfunction

function DK_OnEnter takes nothing returns nothing
    call DK_Track(GetTriggerUnit())
endfunction

function DK_OnSold takes nothing returns nothing
    call DK_Track(GetSoldUnit())
endfunction

function DK_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == DK_IId[i] and not IsUnitInGroup(GetTriggerUnit(), DK_Bear) then
            call GroupAddUnit(DK_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set DK_TestP first
function DK_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == DK_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if DK_TestMode == 1 and LoadInteger(DK_HT, k, 0) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call DK_Start(h, false)
        elseif DK_TestMode == 2 then
            if LoadInteger(DK_HT, k, 0) == 1 then
                call DK_Withdraw(h)
            endif
            call DK_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function DK_TestTrial takes nothing returns nothing
    set DK_TestMode = 1
    call ForGroup(DK_G, function DK_TestEach)
endfunction

function DK_TestAscend takes nothing returns nothing
    set DK_TestMode = 2
    call ForGroup(DK_G, function DK_TestEach)
endfunction

function DK_Init takes nothing returns nothing
    local trigger t
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set DK_HT = InitHashtable()
    set DK_G = CreateGroup()
    set DK_Bear = CreateGroup()
    set DK_Adds = CreateGroup()
    set DK_Enum = CreateGroup()
    call DK_Data()
    set DK_TrgDie = CreateTrigger()
    call TriggerAddAction(DK_TrgDie, function DK_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function DK_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function DK_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function DK_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function DK_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function DK_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function DK_OnDamaging)
    call TimerStart(CreateTimer(), 1.0, true, function DK_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function DK_Fast)
    set t = null
endfunction

'''


def jass():
    import azshara
    rep = {
        '@HERO@': HERO, '@ALT@': ALT, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH,
        '@SLOW@': SLOW, '@HEX@': HEX, '@LUST@': LUST, '@VAS@': VAS, '@VMS@': VMS, '@STUN@': STUN,
        '@BOSS@': BOSS, '@SPIRIT@': SPIRIT, '@SCOURGE@': SCOURGE, '@GUARD1@': GUARD1, '@GUARD2@': GUARD2,
        '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
        '@SOUL_CAP@': str(SOUL_CAP), '@SOUL_CAP2@': str(SOUL_CAP2), '@SOUL_R@': '%.1f' % SOUL_R,
        '@SOUL_SPELL@': '%.3f' % SOUL_SPELL, '@V_AT@': '%.2f' % V_AT, '@V_REGEN@': '%.3f' % V_REGEN,
        '@V_REGEN2@': '%.3f' % V_REGEN2,
        '@Q_LEN@': '%.1f' % Q_LEN, '@Q_W0@': '%.1f' % Q_W0, '@Q_W1@': '%.1f' % Q_W1, '@Q_SPEED@': '%d.0' % Q_SPEED,
        '@W_R@': '%.1f' % W_R, '@E_K@': '%.2f' % E_K, '@E_EVERY@': str(E_EVERY),
        '@R_DMG@': '%d.0' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_SOUL@': '%d.0' % R_SOUL, '@R_R@': '%.1f' % R_R,
        '@R_BASE@': str(R_BASE), '@R_PER@': str(R_PER), '@R_UP_T@': '%.1f' % R_UP_T, '@R_ARMY@': '%.1f' % R_ARMY,
        '@GUARD_FROM@': str(GUARD_FROM), '@ANGER_AS@': '%.2f' % ANGER_AS, '@ANGER_DMG@': '%.2f' % ANGER_DMG,
        '@MAUL_R@': '%.1f' % MAUL_R, '@ROAR_R@': '%.1f' % ROAR_R, '@CHARGE_R@': '%.1f' % CHARGE_R,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@SOULHIT@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
        '@ELIXIRFX@': _fx('Abilities', 'Spells', 'Orc', 'Voodoo', 'VoodooAura.mdl'),
        '@HEALFX@': _fx('Abilities', 'Spells', 'Items', 'AIre', 'AIreTarget.mdl'),
        '@NOVAFX@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
        '@DISSIPATE@': _fx('Objects', 'Spawnmodels', 'Undead', 'UndeadDissipate', 'UndeadDissipate.mdl'),
        '@RAISEFX@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
        '@NOVA@': _fx('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl'),
        '@STOMPFX@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@MAULFX@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'HumanBloodLarge0.mdl'),
        '@ROARFX@': _fx('Abilities', 'Spells', 'NightElf', 'BattleRoar', 'RoarCaster.mdl'),
        '@SPIRITFX@': _fx('Abilities', 'Spells', 'Orc', 'FeralSpirit', 'feralspirittarget.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
    }
    for key, v in FIGHT_LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = trialrerun.patch(JASS, **RR).replace('@DATA@', _data())
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
