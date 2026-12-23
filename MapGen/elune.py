"""Elune (H0EL): the night elf racial hero of the moon, reworked 2026-12-09 (hero upgrade batch 2).

Hired in the Hall of Light (heroes4.py keeps her model, Hall button and wiring; everything else is here).

Models  "Elune The Night Goddess" by Missing Shadowsong, YourArthas, Zorrot (Hive Workshop): "Fixed Elune" for the
        goddess, "Fixed Shadow Elune" for Elune, Mother Moon after the trial of Mount Hyjal.

Two forms (one hero, a permanent morph like the Lich King's, lichking.py):
  H0EL  Elune, the Night Goddess        levels 1..10
  H0EM  Elune, Mother Moon               after she beats Archimonde on Mount Hyjal
INT hero (STR 18 +2.0 / AGI 16 +1.6 / INT 27 +3.2), ranged, night elf.

  Innate  Phases of the Moon: by day her heals are 30% stronger; at night her spells deal 30% more damage and she
          regains 2 mana per second
  Innate  Elune's Grace (while she lives): her own night elf units (not heroes) deal 20% more damage and have +3 armor
          at night, and regain 1.5 life per second by day; as Mother Moon they keep half of it by day (+10%, +2 armor)
  Q Lunar Strike      point: damage in 250 + silence 2 s; at night it also heals her allies there
  W Tears of Elune    heals every ally within 800 and removes their negative buffs
  E Moonlight Ward    an ally gets a shield for 8 s; if the shield breaks it bursts in 300
  R Eternal Night     night falls at once (map-wide); her night elf army heals 30% and deals 30% more for 15 s;
                      12 moonbeams fall on the enemies within 700
  Level 10: the trial of Mount Hyjal - Archimonde (7 food tiers like Thrall); loot: Moonstones I-VI and the Tear of
  Elune (VII).

Use (through heroes4.py):  units(), w3a_entries(), w3t_entries(), GLOBALS, jass() (EL_Init)
"""
import os
import trialrerun
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO, ALT, HERO_NAME = 'H0EL', 'H0EM', 'Elune'
DUMMY = 'h0I0'                      # heroes7's instant dummy
Q, W, E, R = 'A0E1', 'A0E2', 'A0E3', 'A0E4'
PHASES, GRACE, PHASES2, GRACE2, MORPH, SILENCE, ARMOR, STUN = 'A0E5', 'A0E6', 'A0E7', 'A0E8', 'A0E9', 'A0EA', 'A0EB', 'A0EC'
BOSS, AZGALOR, KAZROGAL = 'n1E1', 'n1E2', 'n1E3'
FELGUARD, FELHOUND, INFERNAL = 'nfgu', 'nfel', 'ninf'

MODEL = 'war3mapImported' + B1 + 'Elune.mdl'
MODEL_ALT = 'war3mapImported' + B1 + 'EluneShadow.mdl'
_EL = os.path.join(os.environ.get('MAPGEN_MODELS', r'E:\War3\Model'), 'Elune The Night Goddess')
# archive path -> file (heroes4.OWN_FILES takes these; texture paths are the ones the models ask for)
OWN_FILES = {
    'war3mapImported' + B1 + 'Elune.mdx': os.path.join(_EL, 'Fixed Elune', 'Elune-10xxg.mdx'),
    'war3mapImported' + B1 + 'EluneShadow.mdx': os.path.join(_EL, 'Fixed Shadow Elune', 'Elune-6xxg.mdx'),
}
for _n in ('01', '02', '03'):
    OWN_FILES['RS1_ale%s.blp' % _n] = os.path.join(_EL, 'Fixed Elune', 'RS1_ale%s.blp' % _n)
    OWN_FILES['RS_ale%s.blp' % _n] = os.path.join(_EL, 'Fixed Shadow Elune', 'RS_ale%s.blp' % _n)


def btn(name):
    return P + 'BTN%s.blp' % name


ICON_HERO = btn('HeroMoonPriestess')

# ---------------------------------------------------------------------------------------------- numbers
STATS = [('ustr', 0, 18), ('uagi', 0, 16), ('uint', 0, 27), ('ustp', 2, 2.0), ('uagp', 2, 1.6), ('uinp', 2, 3.2),
         ('upra', 3, 'INT'), ('ua1b', 0, 2), ('udef', 0, 1)]
DAY_HEAL, NIGHT_DMG, NIGHT_MANA = 0.30, 0.30, 2.0
ARMY_K, ARMY_ARMOR, ARMY_ARMOR_DAY, ARMY_REGEN = 0.20, 3, 2, 1.5
Q_DMG, Q_K, Q_R, Q_RANGE, Q_SIL, Q_HEAL, Q_CD, Q_MANA = (150, 250, 350), 1.2, 250.0, 900.0, 2.0, 0.5, 8, (90, 100, 110)
W_HEAL, W_K, W_R, W_CD, W_MANA = (150, 250, 350), 1.0, 800.0, 14, (100, 115, 130)
E_SHIELD, E_K, E_T, E_BURST, E_BURST_R, E_RANGE, E_CD, E_MANA = (200, 350, 500), 2.0, 8.0, (100, 150, 200), 300.0, 700.0, 12, (80, 90, 100)
R_TIME, R_ARMY_K, R_ARMY_HEAL, R_ARMY_R, R_BEAMS, R_BEAM, R_BEAM_K, R_BEAM_R, R_RANGE, R_CD, R_MANA = \
    15.0, 0.30, 0.30, 1500.0, 12, 100, 0.5, 200.0, 700.0, 120, 200

INT_LINE = '|n|n|cff80c0ffGrows with Intelligence.|r'
CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
ALLY_TARGET = 'air,ground,friend,self,vulnerable,invulnerable,organic,mechanical,hero,nonhero'
FOE_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'ANcl', 0, 'Q', 'Lunar Strike', btn('Starfall'), 3, list(Q_MANA), [Q_CD] * 3,
         ['Moonlight strikes the target point: %d plus %.1f x intelligence damage to every enemy within %d, silenced '
          'for %d seconds. At night it also heals her allies there for half the damage.'
          % (Q_DMG[i], Q_K, Q_R, Q_SIL) + INT_LINE + CD % Q_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'flamestrike', 'aare': Q_R,
          'aran': Q_RANGE, 'aani': 'spell'}),
        (W, 'ANcl', 1, 'W', 'Tears of Elune', btn('Tranquility'), 3, list(W_MANA), [W_CD] * 3,
         ['Elune weeps for her children: every ally within %d is healed for %d plus %.0f x intelligence, and their '
          'negative buffs are removed.' % (W_R, W_HEAL[i], W_K) + INT_LINE + CD % W_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'tranquility', 'aani': 'spell'}),
        (E, 'ANcl', 2, 'E', 'Moonlight Ward', btn('NeutralManaShield'), 3, list(E_MANA), [E_CD] * 3,
         ['A ward of moonlight on an ally: it absorbs %d plus %.0f x intelligence damage for %d seconds. If the ward '
          'breaks it bursts for %d plus 1 x intelligence damage to the enemies within %d.'
          % (E_SHIELD[i], E_K, E_T, E_BURST[i], E_BURST_R) + INT_LINE + CD % E_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'innerfire', 'aran': E_RANGE,
          'atar': ALLY_TARGET, 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Eternal Night', btn('ShadowMeld'), 1, [R_MANA], [R_CD],
         ['Night falls at once, everywhere. Her night elf units within %d heal %d%% of their life and deal %d%% more '
          'damage for %d seconds, and %d moonbeams fall on the enemies within %d: %d plus %.1f x intelligence damage '
          'each in %d.' % (R_ARMY_R, R_ARMY_HEAL * 100, R_ARMY_K * 100, R_TIME, R_BEAMS, R_RANGE, R_BEAM, R_BEAM_K,
                           R_BEAM_R) + INT_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'starfall', 'aani': 'spell'}),
    ]


PHASES_TIP = ('Phases of the Moon', 'By day her heals are %d%% stronger. At night her spells deal %d%% more damage and '
              'she regains %d mana per second.|n|n|cff80c0ffArchimonde comes to Mount Hyjal when she reaches level '
              '10.|r' % (DAY_HEAL * 100, NIGHT_DMG * 100, NIGHT_MANA))
GRACE_TIP = ('Elune\'s Grace', 'While she lives, her own night elf units (not heroes) deal %d%% more damage and have +%d '
             'armor at night, and regain %.1f life per second by day (more with her Moonstones).'
             % (ARMY_K * 100, ARMY_ARMOR, ARMY_REGEN))
GRACE2_TIP = ('Elune\'s Grace', 'Mother Moon watches by day too: her night elf units keep +%d%% damage and +%d armor by '
              'day, on top of the day regeneration.' % (ARMY_K * 50, ARMY_ARMOR_DAY))

# (id, base, name, levels, {field: value or [per level]})
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T5'
RR = dict(prefix='EL', state_key=0, is_hero='EL_IsEl', start='EL_Start(h, false)', boss='Archimonde',
          hero='Elune')

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, 'Moonstone'),
    (PHASES, 'ACev', PHASES_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('Ultravision'), 'abpx': 1, 'abpy': 1,
                                        'atp1': PHASES_TIP[0], 'aub1': PHASES_TIP[1]}),
    (PHASES2, 'ACev', PHASES_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('Ultravision'), 'abpx': 1, 'abpy': 1,
                                         'atp1': PHASES_TIP[0], 'aub1': PHASES_TIP[1].split('|n')[0]}),
    (GRACE, 'ACev', GRACE_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('ElunesBlessing'), 'abpx': 2, 'abpy': 1,
                                      'atp1': GRACE_TIP[0], 'aub1': GRACE_TIP[1]}),
    (GRACE2, 'ACev', GRACE2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('ElunesBlessing'), 'abpx': 2, 'abpy': 1,
                                        'atp1': GRACE2_TIP[0], 'aub1': GRACE_TIP[1] + '|n' + GRACE2_TIP[1]}),
    (MORPH, 'ANrg', 'Mother Moon', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                       'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': ICON_HERO,
                                       'abpx': 3, 'abpy': 1, 'atp1': 'Mother Moon'}),
    (SILENCE, 'ANsi', 'Lunar Strike (silence)', 1, {
        'adur': Q_SIL, 'ahdu': Q_SIL, 'aare': Q_R, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'amat': '',
        'atar': FOE_TARGET}),
    (ARMOR, 'AId1', 'Elune\'s Grace (armor)', 2, {'Idef': [ARMY_ARMOR, ARMY_ARMOR_DAY]}),
    (STUN, 'AHtb', 'Archimonde (stun)', 1, {
        'Htb1': 0.0, 'adur': 1.0, 'ahdu': 0.75, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000,
        'atar': FOE_TARGET}),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - the scale of Thrall (nazgrim.py)
TIERS = [(0, 2000, 50, 60, 1.0, 3), (50, 2500, 70, 80, 1.2, 5), (100, 3000, 70, 80, 1.5, 6),
         (150, 3500, 90, 100, 1.8, 8), (200, 4500, 120, 140, 2.5, 12), (250, 5000, 180, 200, 3.0, 18),
         (300, 10000, 250, 300, 5.0, 38)]
BASE_COOLDOWN = 1.8
FINGER = [150, 200, 260, 330, 420, 560, 800]          # Finger of Death: every 10 s, a warning on her spot, 150
DOOMFIRE = [0, 0, 40, 55, 75, 100, 150]                # Doomfire from tier III: every 9 s, a burning zone 200, 6 s
AIR = [0, 0, 0, 180, 240, 320, 480]                    # Air Burst from tier IV: every 12 s around him, 400 + stun
INFERNALS_FROM, ADDS_FROM, LIEUT_HP, LIEUT_DMG = 4, 2, 4000, 75   # infernals from V, the Legion from III, VII: lords
RAGE_AS, RAGE_DMG = 1.3, 1.25                          # at half life
FINGER_R, DOOM_R, DOOM_T, AIR_R = 150.0, 200.0, 6.0, 400.0
LINES = [   # (Archimonde appears, Archimonde defeated)
    ('A goddess who hides behind the moon. Come down, Elune, and burn with your forest.',
     'This world is not ready to fall... not yet.'),
    ('Your little sentinels will not save the World Tree.',
     'The Legion remembers every wound, goddess.'),
    ('Felguards, tear down her shrines!',
     'Moonlight... how it stings.'),
    ('All of Hyjal will burn, and you will watch every tree of it.',
     'I have broken a thousand worlds. Why not this one?'),
    ('Infernals, fall! Crush her children!',
     'The night... it does not end...'),
    ('I am the Defiler. No light of yours reaches this summit!',
     'Sargeras... she is beyond us...'),
    ("Azgalor! Kaz'rogal! Bring the whole Legion to the summit!",
     'Then rise, goddess. The night is yours.'),
]
FIGHT_LINES = {
    'reply': 'The moon sees you, demon. So does every star.',
    'rage': 'Enough! Feel the fury of the Legion!',
    'n50': 'Night falls on you, Archimonde.',
    'finger': 'Die!',
    'withdraw': 'Your light went out. I will wait at the summit.',
    'return': 'Back from the dark? Then we finish this.',
    'ascend': 'The night is eternal, and every star in it is mine.',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: intelligence, all stats; army: night damage, day regeneration, life steal)
ITEMS = [
    ('I1E1', 'Moonstone (I)',   'BTNMoonStone',          0.05, 0.0, 0.05, 0.5, 0.00),
    ('I1E2', 'Moonstone (II)',  'BTNManaStone',          0.10, 0.0, 0.08, 1.0, 0.00),
    ('I1E3', 'Moonstone (III)', 'BTNPendantOfMana',      0.15, 0.0, 0.10, 1.5, 0.00),
    ('I1E4', 'Moonstone (IV)',  'BTNMoonKey',            0.20, 0.0, 0.12, 2.0, 0.00),
    ('I1E5', 'Moonstone (V)',   'BTNStaffOfSanctuary',   0.25, 0.0, 0.15, 2.5, 0.00),
    ('I1E6', 'Moonstone (VI)',  'BTNAdvancedMoonArmor',  0.30, 0.0, 0.18, 3.0, 0.00),
    ('I1E7', 'Tear of Elune',   'BTNWispSplode',         0.0, 0.50, 0.25, 4.0, 0.15),
]
TEAR = ITEMS[-1][0]


def _item_text(it):
    (iid, name, icon, it_int, al, night, regen, steal) = it
    own = ('+%.2g Intelligence' % it_int) if it_int else ('+%.2g to all attributes' % al)
    army = '+%d%% damage at night, +%.1f life per second by day' % (round(night * 100), regen)
    if steal:
        army += ', %d%% life steal' % round(steal * 100)
    return ['|cff80c0ffThe bearer:|r %s per food its owner uses (follows the food).' % own,
            '|cff80c0ffThe night elf army|r of a player with Elune (units, not heroes; the best item of the player '
            'counts): %s.' % army]


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffffcc00%s|r' if iid == TEAR else '|cff80c0ff%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cff80c0ffLeft behind by Archimonde on Mount Hyjal.|r'), ('ides', 3, body),
            ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


def w3a_entries():
    return ability_entries(spells(), NEW_ABILITIES)


def _hero_mods(alt):
    sp = spells()
    names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
    mods = [
        ('upro', 3, 'Elune'), ('uico', 3, ICON_HERO), ('ussi', 3, ICON_HERO),
        ('umdl', 3, MODEL_ALT if alt else MODEL), ('usca', 1, 1.0),
        ('uhab', 3, ','.join(s[0] for s in sp)),
        ('uabi', 3, 'AInv,' + (PHASES2 + ',' + GRACE2 if alt else PHASES + ',' + GRACE)), ('ufoo', 0, 5),
        ('urac', 3, 'nightelf'), ('usnd', 3, 'HeroMoonPriestess'),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'MoonPriestessMissile', 'MoonPriestessMissile.mdl'))),
    ] + STATS
    if alt:
        mods += [('unam', 3, 'Mother Moon'), ('utip', 3, 'Elune, Mother Moon'),
                 ('utub', 3, 'Archimonde fell on Mount Hyjal, and the night answers only to Elune.|n|nSpells: ' +
                  names + '.')]
    else:
        mods += [('unam', 3, 'Night Goddess'), ('utip', 3, 'Hire |cffffcc00Elune|r'),
                 ('utub', 3, 'Elune, goddess of the moon and mother of the night elves. A ranged caster: by day she '
                             'heals, at night she strikes, and her night elf army fights harder under her moon. At '
                             'level 10 Archimonde climbs Mount Hyjal - beat him and she becomes Mother Moon.|n|n'
                             'Spells: ' + names + '.'),
                 ('ubpx', 0, 1), ('ubpy', 0, 2)]           # Hall of Light button
    return mods


def units():
    t0 = TIERS[0]
    boss = [
        ('unam', 3, 'Archimonde'), ('utip', 3, 'Archimonde'), ('upro', 3, 'Archimonde'),
        ('ides', 3, 'Archimonde the Defiler climbs Mount Hyjal. He comes to test Elune at level 10.'),
        ('uico', 3, btn('Archimonde')), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'demon'),
        ('umdl', 3, B1.join(('units', 'demon', 'Warlock', 'Warlock.mdl'))), ('usca', 1, 1.5),
        ('uhpm', 0, t0[1]), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, t0[2] - 1), ('ua1d', 0, 1), ('ua1s', 0, t0[3] - t0[2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'), ('ua1r', 0, 150),
        ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),  # one weapon: nbal's weapon 1 hits air only
        ('uacq', 2, 900.0), ('udef', 0, t0[5]), ('udty', 3, 'large'), ('umvs', 0, 300),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    azgalor = [('unam', 3, 'Azgalor'), ('utip', 3, 'Azgalor'), ('uabi', 3, ''), ('upgr', 3, ''),
               ('umdl', 3, B1.join(('units', 'demon', 'PitLord', 'PitLord.mdl'))), ('usca', 1, 1.2),
               ('uico', 3, btn('PitLord')), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
               ('ulev', 0, 9),
               ('ua1w', 3, 'normal'), ('ua1r', 0, 128), ('ua1c', 2, 1.35), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1)]
    kazrogal = [('unam', 3, "Kaz'rogal"), ('utip', 3, "Kaz'rogal"), ('uabi', 3, ''), ('upgr', 3, ''),
                ('usca', 1, 1.4), ('uico', 3, btn('DoomGuard')), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0),
                ('ubsi', 0, 0), ('ulev', 0, 9),
                ('ua1w', 3, 'normal'), ('ua1r', 0, 128), ('ua1c', 2, 1.35), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1)]
    return [('Ekee', HERO, _hero_mods(False)), ('Ekee', ALT, _hero_mods(True)), ('nbal', BOSS, boss),
            ('nbal', AZGALOR, azgalor), ('nbal', KAZROGAL, kazrogal)]


# ---------------------------------------------------------------------------------------------- JASS
def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _fx(*p):
    return BS.join(p)


def _data():
    L = ['function EL_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        L.append('    set EL_TFood[%d] = %d\n    set EL_THp[%d] = %d\n    set EL_TDmin[%d] = %d\n    set EL_TDmax[%d] = %d\n'
                 '    set EL_TCd[%d] = %.4f\n    set EL_TArm[%d] = %d\n    set EL_TFinger[%d] = %d.0\n'
                 '    set EL_TDoom[%d] = %d.0\n    set EL_TAir[%d] = %d.0\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm, t, FINGER[t],
                    t, DOOMFIRE[t], t, AIR[t]))
        a, b = LINES[t]
        L.append('    set EL_LIn[%d] = "%s"\n    set EL_LOut[%d] = "%s"\n' % (t, _jstr(a), t, _jstr(b)))
    for k, (iid, name, icon, it_int, al, night, regen, steal) in enumerate(ITEMS):
        L.append("    set EL_IId[%d] = '%s'\n    set EL_IName[%d] = \"%s\"\n    set EL_IInt[%d] = %.3f\n"
                 "    set EL_IAll[%d] = %.3f\n    set EL_INight[%d] = %.3f\n    set EL_IRegen[%d] = %.3f\n"
                 "    set EL_ISteal[%d] = %.3f\n"
                 % (k, iid, k, _jstr(name), k, it_int, k, al, k, night, k, regen, k, steal))
    for k in range(3):
        L.append('    set EL_QDmg[%d] = %d.0\n    set EL_WHeal[%d] = %d.0\n    set EL_EShield[%d] = %d.0\n'
                 '    set EL_EBurst[%d] = %d.0\n'
                 % (k + 1, Q_DMG[k], k + 1, W_HEAL[k], k + 1, E_SHIELD[k], k + 1, E_BURST[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


GLOBALS = '''    // ---- Elune (elune.py)
    hashtable EL_HT = null
    group EL_G = null
    group EL_Bear = null
    group EL_Adds = null
    group EL_Wards = null
    group EL_Enum = null
    trigger EL_TrgDie = null
    boolean EL_Busy = false
    real EL_Clock = 0.0
    unit EL_Cur = null
    integer EL_CurP = 0
    player EL_TestP = null
    integer EL_TestMode = 0
    integer EL_N = 0
    integer array EL_PK
    unit array EL_PC
    real array EL_PX
    real array EL_PY
    real array EL_PT
    real array EL_PD
    effect array EL_PF
    boolean array EL_Lead
    boolean array EL_Won
    boolean array EL_HadArm
    real array EL_WNight
    real array EL_WRegen
    real array EL_WSteal
    real array EL_RUntil
    integer array EL_TFood
    integer array EL_THp
    integer array EL_TDmin
    integer array EL_TDmax
    real array EL_TCd
    integer array EL_TArm
    real array EL_TFinger
    real array EL_TDoom
    real array EL_TAir
    string array EL_LIn
    string array EL_LOut
    integer array EL_IId
    string array EL_IName
    real array EL_IInt
    real array EL_IAll
    real array EL_INight
    real array EL_IRegen
    real array EL_ISteal
    real array EL_QDmg
    real array EL_WHeal
    real array EL_EShield
    real array EL_EBurst
'''

JASS = r'''//===========================================================================
//  Elune (elune.py): Phases of the Moon, Elune's Grace, her spells, the trial of Mount Hyjal (Archimonde), the
//  Moonstones
//  Hashtable EL_HT, by unit handle:
//    Elune      0 trial state (0 none, 1 fight, 2 done (morph), 3 waiting for her to rise, 4 ceremony, 5 ceremony
//               when she rises), 1 Archimonde, 2 ceremony seconds, 3 fight seconds, 4 lines said (bits), 7 morph
//               done, 40-42 stats given by her items
//    any unit   20 ward left, 21 ward until, 22 ward burst damage, 23 its Elune, 24 ward effect, 30 Grace armor level
//    Archimonde 50 Elune, 51 tier; adds: 50 Elune
//  pending list (EL_P*): kind 1 moonbeam, 2 Finger of Death, 3 Doomfire tick, 4 Air Burst, 5 ward burst
//===========================================================================
@DATA@
function EL_IsEl takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function EL_Night takes nothing returns boolean
    local real t = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    return t < 6.0 or t >= 18.0
endfunction

function EL_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u)
endfunction

function EL_Friend takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// her own night elf units (not heroes, not buildings)
function EL_Army takes unit u, player p returns boolean
    return GetOwningPlayer(u) == p and GetWidgetLife(u) > 0.405 and IsUnitRace(u, RACE_NIGHTELF) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function EL_Int takes unit h returns real
    return I2R(GetHeroInt(h, true))
endfunction

function EL_Dummy takes player p, real x, real y, integer abil returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, abil)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function EL_Stun takes player p, unit u returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(EL_Dummy(p, GetUnitX(u), GetUnitY(u), '@STUN@'), "thunderbolt", u)
    endif
endfunction

// damage of this script (the damage handler must not take it for an attack)
function EL_Dmg takes unit s, unit u, real amt returns nothing
    set EL_Busy = true
    call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set EL_Busy = false
endfunction

// Phases of the Moon: her spell damage at night, her heals by day
function EL_Spell takes real amt returns real
    if EL_Night() then
        return amt * (1.0 + @NIGHT_DMG@)
    endif
    return amt
endfunction

function EL_Heal takes unit u, real amt returns nothing
    if not EL_Night() then
        set amt = amt * (1.0 + @DAY_HEAL@)
    endif
    call SetWidgetLife(u, GetWidgetLife(u) + amt)
endfunction

function EL_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function EL_Mark takes real x, real y, real r, integer cr, integer cg, integer cb returns effect
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, r / 100.0)
    call BlzSetSpecialEffectColor(f, cr, cg, cb)
    set bj_lastCreatedEffect = f
    set f = null
    return bj_lastCreatedEffect
endfunction

function EL_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

// Archimonde speaks green, Elune silver-blue: chat to everyone and floating text over the speaker
function EL_SayA takes unit u, string s returns nothing
    call Msg("|cff40ff40Archimonde:|r \"" + s + "\"")
    call EL_Float(u, s, 64, 255, 64)
endfunction

function EL_SayE takes unit u, string s returns nothing
    call Msg("|cffc0d0ffElune:|r \"" + s + "\"")
    call EL_Float(u, s, 192, 208, 255)
endfunction

// d to every foe of c within r of (x, y); returns the count
function EL_Area takes unit c, real x, real y, real r, real d returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if EL_Foe(u, GetOwningPlayer(c)) then
            call EL_Dmg(c, u, d)
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

//---------------------------------------------------------------- pending strikes (every 0.05 s)
function EL_Add takes integer kind, unit c, real x, real y, real t, real d, effect f returns nothing
    if EL_N >= 150 then
        call DestroyEffect(f)
        return
    endif
    set EL_PK[EL_N] = kind
    set EL_PC[EL_N] = c
    set EL_PX[EL_N] = x
    set EL_PY[EL_N] = y
    set EL_PT[EL_N] = t
    set EL_PD[EL_N] = d
    set EL_PF[EL_N] = f
    set EL_N = EL_N + 1
endfunction

function EL_Land takes integer i returns nothing
    local unit c = EL_PC[i]
    local integer kind = EL_PK[i]
    local real x = EL_PX[i]
    local real y = EL_PY[i]
    local group g
    local unit u
    if EL_PF[i] != null then
        call DestroyEffect(EL_PF[i])
    endif
    // her moonbeams and wards land even if she fell; Archimonde's attacks need him alive
    if GetUnitTypeId(c) == 0 or (kind >= 2 and kind <= 4 and GetWidgetLife(c) <= 0.405) then
        set c = null
        return
    endif
    if kind == 1 then
        call EL_Fx("@STARFX@", x, y, 1.0, 255, 255, 255)
        call EL_Area(c, x, y, @R_BEAM_R@, EL_PD[i])
    elseif kind == 2 then
        call EL_Fx("@BOLTFX@", x, y, 1.6, 90, 255, 90)
        call EL_Fx("@DOOMFX@", x, y, 0.8, 90, 255, 90)
        call EL_Area(c, x, y, @FINGER_R@, EL_PD[i])
    elseif kind == 3 then
        call EL_Fx("@EMBERS@", x + GetRandomReal(-120.0, 120.0), y + GetRandomReal(-120.0, 120.0), 1.0, 255, 160, 80)
        call EL_Area(c, x, y, @DOOM_R@, EL_PD[i])
    elseif kind == 4 then
        call EL_Fx("@CLAP@", x, y, 2.4, 140, 255, 140)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, @AIR_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if EL_Foe(u, GetOwningPlayer(c)) then
                call EL_Dmg(c, u, EL_PD[i])
                call EL_Stun(GetOwningPlayer(c), u)
            endif
        endloop
        call DestroyGroup(g)
    else
        call EL_Fx("@STARFX@", x, y, 1.4, 190, 210, 255)
        call EL_Fx("@BURSTFX@", x, y, 1.5, 190, 210, 255)
        call EL_Area(c, x, y, @E_BURST_R@, EL_PD[i])
    endif
    set g = null
    set u = null
    set c = null
endfunction

// Moonlight Ward ends after its time
function EL_WardEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or EL_Clock >= LoadReal(EL_HT, k, 21) or LoadReal(EL_HT, k, 20) <= 0.0 then
        call GroupRemoveUnit(EL_Wards, u)
        if LoadEffectHandle(EL_HT, k, 24) != null then
            call DestroyEffect(LoadEffectHandle(EL_HT, k, 24))
            call RemoveSavedHandle(EL_HT, k, 24)
        endif
        call SaveReal(EL_HT, k, 20, 0.0)
    endif
    set u = null
endfunction

function EL_Fast takes nothing returns nothing
    local integer i = 0
    set EL_Clock = EL_Clock + 0.05
    loop
        exitwhen i >= EL_N
        set EL_PT[i] = EL_PT[i] - 0.05
        if EL_PT[i] <= 0.0 then
            call EL_Land(i)
            set EL_N = EL_N - 1
            set EL_PK[i] = EL_PK[EL_N]
            set EL_PC[i] = EL_PC[EL_N]
            set EL_PX[i] = EL_PX[EL_N]
            set EL_PY[i] = EL_PY[EL_N]
            set EL_PT[i] = EL_PT[EL_N]
            set EL_PD[i] = EL_PD[EL_N]
            set EL_PF[i] = EL_PF[EL_N]
            set EL_PC[EL_N] = null
            set EL_PF[EL_N] = null
        else
            set i = i + 1
        endif
    endloop
    call ForGroup(EL_Wards, function EL_WardEach)
endfunction

//---------------------------------------------------------------- damage: Moonlight Ward, Elune's Grace
function EL_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local integer kv = GetHandleId(v)
    local real w = LoadReal(EL_HT, kv, 20)
    local player p
    local integer pid
    local real k
    // Moonlight Ward soaks up damage; when it breaks it bursts
    if w > 0.0 and d > 0.0 and EL_Clock < LoadReal(EL_HT, kv, 21) then
        if d >= w then
            set d = d - w
            call SaveReal(EL_HT, kv, 20, 0.0)
            call EL_Add(5, LoadUnitHandle(EL_HT, kv, 23), GetUnitX(v), GetUnitY(v), 0.05, LoadReal(EL_HT, kv, 22), null)
        else
            call SaveReal(EL_HT, kv, 20, w - d)
            set d = 0.0
        endif
        call BlzSetEventDamage(d)
    endif
    if EL_Busy or d <= 0.0 or s == null or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
        set s = null
        set v = null
        return
    endif
    set p = GetOwningPlayer(s)
    set pid = GetPlayerId(p)
    if pid > 11 or not EL_Lead[pid] or not IsUnitEnemy(v, p) or not EL_Army(s, p) then
        set s = null
        set v = null
        return
    endif
    set k = 0.0
    if EL_Night() then
        set k = @ARMY_K@ + EL_WNight[pid]
    elseif EL_Won[pid] then
        set k = (@ARMY_K@ + EL_WNight[pid]) * 0.5
    endif
    if EL_Clock < EL_RUntil[pid] then
        set k = k + @R_ARMY_K@
    endif
    if k > 0.0 then
        set d = d * (1.0 + k)
        call BlzSetEventDamage(d)
        if EL_WSteal[pid] > 0.0 then
            call SetWidgetLife(s, GetWidgetLife(s) + d * EL_WSteal[pid])
        endif
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- spells
function EL_CastQ takes unit c returns nothing
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer lv = GetUnitAbilityLevel(c, '@Q@')
    local real d = EL_QDmg[lv] + @Q_K@ * EL_Int(c)
    local group g
    local unit u
    call EL_Fx("@STARFX@", x, y, 1.6, 200, 220, 255)
    call EL_Fx("@SILFX@", x, y, 1.0, 200, 220, 255)
    call EL_Area(c, x, y, @Q_R@, EL_Spell(d))
    call IssuePointOrder(EL_Dummy(GetOwningPlayer(c), x, y, '@SILENCE@'), "silence", x, y)
    if EL_Night() then
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, @Q_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if EL_Friend(u, GetOwningPlayer(c)) then
                call EL_Heal(u, d * @Q_HEAL@)
                call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", u, "origin"))
            endif
        endloop
        call DestroyGroup(g)
    endif
    set g = null
    set u = null
endfunction

function EL_CastW takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local real h = EL_WHeal[lv] + @W_K@ * EL_Int(c)
    local group g = CreateGroup()
    local unit u
    call EL_Fx("@MOONFX@", GetUnitX(c), GetUnitY(c), 1.5, 200, 220, 255)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @W_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if EL_Friend(u, GetOwningPlayer(c)) then
            call EL_Heal(u, h)
            call UnitRemoveBuffsEx(u, false, true, false, false, false, false, false)
            call DestroyEffect(AddSpecialEffectTarget("@TEARFX@", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function EL_CastE takes unit c, unit t returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@E@')
    local integer k
    local effect f
    if t == null or not EL_Friend(t, GetOwningPlayer(c)) then
        return
    endif
    set k = GetHandleId(t)
    call SaveReal(EL_HT, k, 20, EL_EShield[lv] + @E_K@ * EL_Int(c))
    call SaveReal(EL_HT, k, 21, EL_Clock + @E_T@)
    call SaveReal(EL_HT, k, 22, EL_Spell(EL_EBurst[lv] + EL_Int(c)))
    call SaveUnitHandle(EL_HT, k, 23, c)
    if LoadEffectHandle(EL_HT, k, 24) == null then
        set f = AddSpecialEffectTarget("@WARDFX@", t, "origin")
        call BlzSetSpecialEffectColor(f, 190, 210, 255)
        call SaveEffectHandle(EL_HT, k, 24, f)
    endif
    call GroupAddUnit(EL_Wards, t)
    set f = null
endfunction

function EL_CastR takes unit c returns nothing
    local player p = GetOwningPlayer(c)
    local integer pid = GetPlayerId(p)
    local group g = CreateGroup()
    local group foes = CreateGroup()
    local unit u
    local integer j = 0
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real a
    local real d
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 0.0)
    call EL_Fx("@MOONFX@", x, y, 3.0, 160, 180, 255)
    if pid <= 11 then
        set EL_RUntil[pid] = EL_Clock + @R_TIME@
    endif
    call GroupEnumUnitsInRange(g, x, y, @R_ARMY_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if EL_Army(u, p) then
            call SetWidgetLife(u, GetWidgetLife(u) + BlzGetUnitMaxHP(u) * @R_ARMY_HEAL@)
            call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", u, "origin"))
        elseif EL_Foe(u, p) and IsUnitInRange(u, c, @R_RANGE@) then
            call GroupAddUnit(foes, u)
        endif
    endloop
    set d = EL_Spell(@R_BEAM@ + @R_BEAM_K@ * EL_Int(c))
    loop
        exitwhen j >= @R_BEAMS@
        set u = GroupPickRandomUnit(foes)
        if u != null then
            call EL_Add(1, c, GetUnitX(u) + GetRandomReal(-60.0, 60.0), GetUnitY(u) + GetRandomReal(-60.0, 60.0), 0.3 + 0.25 * j, d, null)
        else
            set a = GetRandomReal(0.0, 6.2832)
            call EL_Add(1, c, x + GetRandomReal(100.0, @R_RANGE@) * Cos(a), y + GetRandomReal(100.0, @R_RANGE@) * Sin(a), 0.3 + 0.25 * j, d, null)
        endif
        set j = j + 1
    endloop
    call Msg("|cffc0d0ffElune|r calls the |cffc0d0ffEternal Night|r.")
    call DestroyGroup(g)
    call DestroyGroup(foes)
    set g = null
    set foes = null
    set u = null
endfunction

function EL_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if EL_IsEl(c) then
        if id == '@Q@' then
            call EL_CastQ(c)
        elseif id == '@W@' then
            call EL_CastW(c)
        elseif id == '@E@' then
            call EL_CastE(c, GetSpellTargetUnit())
        elseif id == '@R@' then
            call EL_CastR(c)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------- Elune's Grace on her army (every second)
function EL_ArmyEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer want = 0
    local integer have = LoadInteger(EL_HT, k, 30)
    if EL_Army(u, Player(EL_CurP)) then
        if EL_Lead[EL_CurP] then
            if EL_Night() then
                set want = 1
            else
                call SetWidgetLife(u, GetWidgetLife(u) + @ARMY_REGEN@ + EL_WRegen[EL_CurP])
                if EL_Won[EL_CurP] then
                    set want = 2
                endif
            endif
        endif
    endif
    if want != have then
        if want == 0 then
            call UnitRemoveAbility(u, '@ARMOR@')
            call RemoveSavedInteger(EL_HT, k, 30)
        else
            if have == 0 then
                call UnitAddAbility(u, '@ARMOR@')
            endif
            call SetUnitAbilityLevel(u, '@ARMOR@', want)
            call SaveInteger(EL_HT, k, 30, want)
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the Moonstones
// attribute bonus as a tracked delta on the hero's base stats (like nazgrim NZ_Stats)
function EL_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(EL_HT, id, 40)
    local integer da = a - LoadInteger(EL_HT, id, 41)
    local integer dn = n - LoadInteger(EL_HT, id, 42)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(EL_HT, id, 40, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(EL_HT, id, 41, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(EL_HT, id, 42, n)
    endif
endfunction

function EL_BearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real it = 0.0
    local real al = 0.0
    local boolean any = false
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(EL_Bear, u)
        set u = null
        return
    endif
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, EL_IId[i]) then
            set any = true
            set it = it + EL_IInt[i] * food
            set al = al + EL_IAll[i] * food
            if pid <= 11 then
                set EL_WNight[pid] = RMaxBJ(EL_WNight[pid], EL_INight[i])
                set EL_WRegen[pid] = RMaxBJ(EL_WRegen[pid], EL_IRegen[i])
                set EL_WSteal[pid] = RMaxBJ(EL_WSteal[pid], EL_ISteal[i])
            endif
        endif
        set i = i + 1
    endloop
    call EL_Stats(u, R2I(al), R2I(al), R2I(it + al))
    if not any then
        call GroupRemoveUnit(EL_Bear, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the trial of Mount Hyjal
function EL_AddUnit takes unit h, unit e, integer id, real a, integer hp, integer dmg returns nothing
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
    call SaveUnitHandle(EL_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(EL_Adds, n)
    call EL_Fx("@PORTAL@", x, y, 1.0, 90, 255, 90)
    call RemoveGuardPosition(n)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

// two infernals crash down next to her
function EL_Infernals takes unit h, unit e returns nothing
    local integer j = 0
    local real a
    local real x
    local real y
    local unit n
    loop
        exitwhen j >= 2
        set a = GetRandomReal(0.0, 6.2832)
        set x = GetUnitX(h) + 300.0 * Cos(a)
        set y = GetUnitY(h) + 300.0 * Sin(a)
        if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call DestroyEffect(AddSpecialEffect("@INFBIRTH@", x, y))
            set n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@INFERNAL@', x, y, a * bj_RADTODEG + 180.0)
            call SaveUnitHandle(EL_HT, GetHandleId(n), 50, h)
            call GroupAddUnit(EL_Adds, n)
            call RemoveGuardPosition(n)
            call IssueTargetOrder(n, "attack", h)
        endif
        set j = j + 1
    endloop
    set n = null
endfunction

function EL_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(EL_HT, GetHandleId(u), 50) == EL_Cur then
        call GroupRemoveUnit(EL_Adds, u)
        call FlushChildHashtable(EL_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function EL_ClearAdds takes unit h returns nothing
    set EL_Cur = h
    call ForGroup(EL_Adds, function EL_ClearEach)
endfunction

function EL_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(EL_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(EL_Adds, u)
        call FlushChildHashtable(EL_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function EL_Start takes unit h, boolean again returns nothing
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
        if food >= EL_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h)
        set y = GetUnitY(h)
    endif
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, EL_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(EL_THp[t]))
    call BlzSetUnitBaseDamage(e, EL_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, EL_TDmax[t] - EL_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, EL_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(EL_TArm[t]))
    call SaveUnitHandle(EL_HT, GetHandleId(e), 50, h)
    call SaveInteger(EL_HT, GetHandleId(e), 51, t)
    call TriggerRegisterUnitEvent(EL_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(EL_HT, k, 0, 1)
    call SaveUnitHandle(EL_HT, k, 1, e)
    call SaveInteger(EL_HT, k, 3, 0)
    call SaveInteger(EL_HT, k, 4, 0)
    call EL_Fx("@PORTAL@", x, y, 1.8, 90, 255, 90)
    call EL_Fx("@DOOMFX@", x, y, 1.5, 90, 255, 90)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    if t >= @ADDS_FROM@ then
        call EL_AddUnit(h, e, '@FELGUARD@', a + 2.0, 0, 0)
        call EL_AddUnit(h, e, '@FELGUARD@', a - 2.0, 0, 0)
        call EL_AddUnit(h, e, '@FELHOUND@', a + 3.1416, 0, 0)
    endif
    if t >= @INFERNALS_FROM@ then
        call EL_Infernals(h, e)
    endif
    if t >= @NT@ - 1 then
        call EL_AddUnit(h, e, '@AZGALOR@', a + 2.6, @LIEUT_HP@, @LIEUT_DMG@)
        call EL_AddUnit(h, e, '@KAZROGAL@', a - 2.6, @LIEUT_HP@, @LIEUT_DMG@)
    endif
    call Msg("|cff40ff40Archimonde|r climbs Mount Hyjal for " + GetPlayerName(p) + "'s Elune (" + I2S(food) + " food).")
    if again then
        call EL_SayA(e, "@L_RETURN@")
    else
        call EL_SayA(e, EL_LIn[t])
        call EL_SayE(h, "@L_REPLY@")
    endif
    set e = null
endfunction

function EL_Withdraw takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(EL_HT, k, 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call EL_SayA(e, "@L_WITHDRAW@")
            call EL_Fx("@PORTAL@", GetUnitX(e), GetUnitY(e), 1.5, 90, 255, 90)
            call FlushChildHashtable(EL_HT, GetHandleId(e))
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(EL_HT, k, 1)
    endif
    call EL_ClearAdds(h)
    call SaveInteger(EL_HT, k, 0, 3)
    set e = null
endfunction

function EL_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(EL_HT, k, 0, 4)
    call SaveInteger(EL_HT, k, 2, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 0.0)
    call EL_Fx("@MOONFX@", GetUnitX(h), GetUnitY(h), 3.0, 160, 180, 255)
    call EL_Fx("@STARFX@", GetUnitX(h), GetUnitY(h), 2.0, 200, 220, 255)
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    call EL_SayE(h, "@L_ASCEND@")
endfunction

function EL_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(EL_HT, k, 50)
    local integer t = LoadInteger(EL_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call FlushChildHashtable(EL_HT, k)
    call CreateItem(EL_IId[t], x, y)
    call EL_Fx("@PORTAL@", x, y, 1.5, 90, 255, 90)
    call PingMinimap(x, y, 4.0)
    call EL_SayA(e, EL_LOut[t])
    call Msg("Archimonde leaves the |cff80c0ff" + EL_IName[t] + "|r behind.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(EL_HT, GetHandleId(h), 1)
        call EL_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call EL_Ceremony(h)
        else
            call SaveInteger(EL_HT, GetHandleId(h), 0, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// one second of the fight: Finger of Death, Doomfire, Air Burst, his rage, the lines
function EL_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer ke = GetHandleId(e)
    local integer t = LoadInteger(EL_HT, ke, 51)
    local integer s = LoadInteger(EL_HT, k, 3) + 1
    local integer said = LoadInteger(EL_HT, k, 4)
    local integer j
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local effect f
    call SaveInteger(EL_HT, k, 3, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    // half life: his rage
    if pct <= 0.50 and BlzBitAnd(said, 1) == 0 then
        set said = said + 1
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        call EL_Fx("@DOOMFX@", GetUnitX(e), GetUnitY(e), 1.6, 90, 255, 90)
        call SetUnitVertexColor(e, 160, 255, 160, 255)
        call BlzSetUnitAttackCooldown(e, EL_TCd[t] / @RAGE_AS@, 0)
        call BlzSetUnitBaseDamage(e, R2I((EL_TDmin[t] - 1) * @RAGE_DMG@), 0)
        call EL_SayA(e, "@L_RAGE@")
        call EL_SayE(h, "@L_N50@")
        if t >= @INFERNALS_FROM@ then
            call EL_Infernals(h, e)
        endif
    endif
    call SaveInteger(EL_HT, k, 4, said)
    // Finger of Death: every 10 s on her spot
    if ModuloInteger(s, 10) == 5 and IsUnitInRange(e, h, 1400.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        call EL_Add(2, e, GetUnitX(h), GetUnitY(h), 1.5, EL_TFinger[t], EL_Mark(GetUnitX(h), GetUnitY(h), @FINGER_R@, 90, 255, 90))
        if s == 5 then
            call EL_Float(e, "@L_FINGER@", 64, 255, 64)
        endif
    endif
    // Doomfire: every 9 s from tier III, a burning zone where she stands
    if EL_TDoom[t] > 0.0 and ModuloInteger(s, 9) == 2 and IsUnitInRange(e, h, 1400.0) then
        set f = EL_Mark(GetUnitX(h), GetUnitY(h), @DOOM_R@, 255, 120, 40)
        set j = 1
        loop
            exitwhen j > @DOOM_TICKS@
            if j == @DOOM_TICKS@ then
                call EL_Add(3, e, GetUnitX(h), GetUnitY(h), 0.5 + 0.5 * j, EL_TDoom[t] * 0.5, f)
            else
                call EL_Add(3, e, GetUnitX(h), GetUnitY(h), 0.5 + 0.5 * j, EL_TDoom[t] * 0.5, null)
            endif
            set j = j + 1
        endloop
    endif
    // Air Burst: every 12 s from tier IV, around him
    if EL_TAir[t] > 0.0 and ModuloInteger(s, 12) == 8 then
        call EL_Add(4, e, GetUnitX(e), GetUnitY(e), 1.2, EL_TAir[t], EL_Mark(GetUnitX(e), GetUnitY(e), @AIR_R@, 140, 255, 140))
    endif
    set f = null
endfunction

function EL_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(EL_HT, k, 0)
    local integer pid = GetPlayerId(GetOwningPlayer(h))
    local unit e
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set EL_Lead[pid] = true
            if GetUnitTypeId(h) == '@ALT@' then
                set EL_Won[pid] = true
            endif
        endif
        if EL_Night() then
            call SetUnitState(h, UNIT_STATE_MANA, GetUnitState(h, UNIT_STATE_MANA) + @NIGHT_MANA@)
        endif
        if st == 1 then
            set e = LoadUnitHandle(EL_HT, k, 1)
            if e != null and GetWidgetLife(e) > 0.405 then
                call EL_Fight(h, e)
            elseif e == null or GetUnitTypeId(e) == 0 then
                call SaveInteger(EL_HT, k, 0, 3)
            endif
        elseif st == 4 then
            call SaveInteger(EL_HT, k, 2, LoadInteger(EL_HT, k, 2) - 1)
            if LoadInteger(EL_HT, k, 2) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(EL_HT, k, 0, 2)
                call Msg("|cffc0d0ffElune|r (" + GetPlayerName(GetOwningPlayer(h)) + ") rises as |cffc0d0ffMother Moon|r: the night is hers.")
            endif
        elseif st == 5 then
            call EL_Ceremony(h)
        elseif st == 2 then
            // the morph to Mother Moon (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(EL_HT, k, 7) then
                call SaveBoolean(EL_HT, k, 7, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
                call EL_Fx("@MOONFX@", GetUnitX(h), GetUnitY(h), 2.5, 160, 180, 255)
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and not IsUnitIllusion(h) then
            call EL_Start(h, st == 3)
        endif
    elseif st == 1 then
        call EL_Withdraw(h)
    endif
    set e = null
endfunction

function EL_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(EL_G, h)
    else
        call EL_Hero(h)
    endif
    set h = null
endfunction

function EL_Tick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        set EL_Lead[i] = false
        set EL_Won[i] = false
        set EL_WNight[i] = 0.0
        set EL_WRegen[i] = 0.0
        set EL_WSteal[i] = 0.0
        set i = i + 1
    endloop
    call ForGroup(EL_G, function EL_HeroEach)
    call ForGroup(EL_Bear, function EL_BearEach)
    call ForGroup(EL_Adds, function EL_AddEach)
    set i = 0
    loop
        exitwhen i > 11
        if EL_Lead[i] or EL_HadArm[i] then
            set EL_CurP = i
            call GroupEnumUnitsOfPlayer(EL_Enum, Player(i), null)
            call ForGroup(EL_Enum, function EL_ArmyEach)
            call GroupClear(EL_Enum)
        endif
        set EL_HadArm[i] = EL_Lead[i]
        set i = i + 1
    endloop
endfunction

function EL_Track takes unit u returns nothing
    if EL_IsEl(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, EL_G) then
        call GroupAddUnit(EL_G, u)
    endif
endfunction

function EL_OnEnter takes nothing returns nothing
    call EL_Track(GetTriggerUnit())
endfunction

function EL_OnSold takes nothing returns nothing
    call EL_Track(GetSoldUnit())
endfunction

function EL_OnTrain takes nothing returns nothing
    call EL_Track(GetTrainedUnit())
endfunction

function EL_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == EL_IId[i] and not IsUnitInGroup(GetTriggerUnit(), EL_Bear) then
            call GroupAddUnit(EL_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

function EL_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        if LoadEffectHandle(EL_HT, k, 24) != null then
            call DestroyEffect(LoadEffectHandle(EL_HT, k, 24))
        endif
        call GroupRemoveUnit(EL_Wards, u)
        // the boss keeps its data: EL_OnBossDeath (its own trigger) may run after this one
        if GetUnitTypeId(u) != '@BOSS@' then
            call FlushChildHashtable(EL_HT, k)
        endif
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set EL_TestP first
function EL_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == EL_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if EL_TestMode == 1 and LoadInteger(EL_HT, k, 0) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call EL_Start(h, false)
        elseif EL_TestMode == 2 then
            if LoadInteger(EL_HT, k, 0) == 1 then
                call EL_Withdraw(h)
            endif
            call EL_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function EL_TestTrial takes nothing returns nothing
    set EL_TestMode = 1
    call ForGroup(EL_G, function EL_TestEach)
endfunction

function EL_TestAscend takes nothing returns nothing
    set EL_TestMode = 2
    call ForGroup(EL_G, function EL_TestEach)
endfunction

function EL_Init takes nothing returns nothing
    local trigger t
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set EL_HT = InitHashtable()
    set EL_G = CreateGroup()
    set EL_Bear = CreateGroup()
    set EL_Adds = CreateGroup()
    set EL_Wards = CreateGroup()
    set EL_Enum = CreateGroup()
    call EL_Data()
    set EL_TrgDie = CreateTrigger()
    call TriggerAddAction(EL_TrgDie, function EL_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function EL_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function EL_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerAddAction(t, function EL_OnTrain)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function EL_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function EL_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function EL_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function EL_OnDamaging)
    call TimerStart(CreateTimer(), 1.0, true, function EL_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function EL_Fast)
    set t = null
endfunction

'''


def jass():
    import azshara
    rep = {
        '@HERO@': HERO, '@ALT@': ALT, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH,
        '@SILENCE@': SILENCE, '@ARMOR@': ARMOR, '@STUN@': STUN, '@BOSS@': BOSS, '@AZGALOR@': AZGALOR,
        '@KAZROGAL@': KAZROGAL, '@FELGUARD@': FELGUARD, '@FELHOUND@': FELHOUND, '@INFERNAL@': INFERNAL,
        '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
        '@DAY_HEAL@': '%.2f' % DAY_HEAL, '@NIGHT_DMG@': '%.2f' % NIGHT_DMG, '@NIGHT_MANA@': '%.1f' % NIGHT_MANA,
        '@ARMY_K@': '%.2f' % ARMY_K, '@ARMY_REGEN@': '%.2f' % ARMY_REGEN,
        '@Q_K@': '%.2f' % Q_K, '@Q_R@': '%.1f' % Q_R, '@Q_HEAL@': '%.2f' % Q_HEAL,
        '@W_K@': '%.2f' % W_K, '@W_R@': '%.1f' % W_R, '@E_K@': '%.2f' % E_K, '@E_T@': '%.1f' % E_T,
        '@E_BURST_R@': '%.1f' % E_BURST_R,
        '@R_TIME@': '%.1f' % R_TIME, '@R_ARMY_K@': '%.2f' % R_ARMY_K, '@R_ARMY_HEAL@': '%.2f' % R_ARMY_HEAL,
        '@R_ARMY_R@': '%.1f' % R_ARMY_R, '@R_BEAMS@': str(R_BEAMS), '@R_BEAM@': '%d.0' % R_BEAM,
        '@R_BEAM_K@': '%.2f' % R_BEAM_K, '@R_BEAM_R@': '%.1f' % R_BEAM_R, '@R_RANGE@': '%.1f' % R_RANGE,
        '@INFERNALS_FROM@': str(INFERNALS_FROM), '@ADDS_FROM@': str(ADDS_FROM), '@LIEUT_HP@': str(LIEUT_HP),
        '@LIEUT_DMG@': str(LIEUT_DMG), '@RAGE_AS@': '%.2f' % RAGE_AS, '@RAGE_DMG@': '%.2f' % RAGE_DMG,
        '@FINGER_R@': '%.1f' % FINGER_R, '@DOOM_R@': '%.1f' % DOOM_R, '@DOOM_TICKS@': str(int(DOOM_T / 0.5)),
        '@AIR_R@': '%.1f' % AIR_R,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@STARFX@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
        '@SILFX@': _fx('Abilities', 'Spells', 'Other', 'Silence', 'SilenceAreaBirth.mdl'),
        '@HEALFX@': _fx('Abilities', 'Spells', 'NightElf', 'Rejuvenation', 'RejuvenationTarget.mdl'),
        '@TEARFX@': _fx('Abilities', 'Spells', 'Human', 'Heal', 'HealTarget.mdl'),
        '@MOONFX@': _fx('Abilities', 'Spells', 'NightElf', 'MoonWell', 'MoonWellCasterArt.mdl'),
        '@WARDFX@': _fx('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'),
        '@BURSTFX@': _fx('Abilities', 'Spells', 'Human', 'DispelMagic', 'DispelMagicTarget.mdl'),
        '@BOLTFX@': _fx('Abilities', 'Spells', 'Other', 'Monsoon', 'MonsoonBoltTarget.mdl'),
        '@DOOMFX@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
        '@EMBERS@': _fx('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrikeEmbers.mdl'),
        '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@INFBIRTH@': _fx('Units', 'Demon', 'Infernal', 'InfernalBirth.mdl'),
        '@PORTAL@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectTarget.mdl'),
    }
    for key, v in FIGHT_LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = trialrerun.patch(JASS, **RR).replace('@DATA@', _data())
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
