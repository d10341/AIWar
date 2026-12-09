"""Deathrose: a custom hero with two stances (Hall of Legends), reworked 2026-12-09 (batch 5 of the hero upgrades: a
solo hero with a trial).

Model: "Deathrose" by Khil (made by Judash137), the user's own download - read as data only.  It carries a full second
set of animations ("... Alternate", plus "Morph"/"Morph Alternate"), the same way Illidan's demon form works.

Lore (the map's own - Warcraft has no Deathrose): a rose that grew out of the fel-poisoned soil of Felwood, where
Tichondrius once held the Skull of Gul'dan.  Her level-10 trial is the dreadlord himself, come to take back the
corruption she drinks from.

The stance switch is the one players have used since 2026-11-20: Thorn (H0DR, melee) <-> Bloom (H0DS, ranged,
'alternate' animations) by a Robo-Goblin style morph (A0R0, D, no time limit, 5 s cooldown).  The Thorn spells are the
learned ones; the Bloom spells are not learned - a trigger gives each the level of the Thorn spell in the same button
and hides the set that does not belong to the stance.  The old kit (Entangling Roots, Critical Strike, Thorns Aura,
Avatar / Shadow Strike, Acid Bomb, Trueshot Aura, Starfall with the game's numbers, two auras for the army) is gone.

Innate Cursed Bloom (A0R9; A0RK after the trial): while she fights (dealt or took damage in the last COMBAT_T s) she
  grows a petal every PETAL_EVERY s (at most PETAL_MAX; PETAL_MAX2 after the trial); out of a fight they wither, one a
  second.  Thorn: each petal -PETAL_DR damage taken.  Bloom: each petal +PETAL_SP spell damage.  When she switches
  stance every petal bursts: BURST_DMG + BURST_K x the main attribute of the stance she leaves, to every enemy within
  BURST_R (the Heart of Felwood doubles it).
Thorn stance (Q/W/E 3 levels, R 1):
  Q Thorn Grasp (A0R1, Channel, point): TQ_DMG + TQ_K x strength within TQ_R, rooted TQ_ROOT s (dummy roots A0RA).
  W Death's Thorn (A0R2, passive on Critical Strike at 0%): every TW_EVERY-th attack bleeds the target for TW_DMG +
    TW_K x strength over TW_T s, TW_HEAL of it back to her as life.
  E Bramble Hide (A0R3, passive on Evasion at 0%): +TE_ARMOR armor (A0RC); melee attackers take TE_REFLECT of the
    damage they deal her back.
  R Rose Ascendant (A0R4, Channel, no target): thorns burst for TR_DMG + TR_K x strength within TR_R, then for TR_T s
    +TR_HP life (A0RL), +TR_ARMOR armor (A0RM), bigger, and her attacks cleave TR_CLEAVE within TR_CLEAVE_R.  No stance
    switch then.
Bloom stance:
  Q Venom Barb (A0R5, Shadow Strike with no numbers): BQ_DMG + BQ_K x intelligence when the barb lands, then BQ_POI +
    BQ_POI_K x intelligence of poison over BQ_POI_T s.
  W Spore Bomb (A0R6, Channel, point): BW_DMG + BW_K x intelligence within BW_R; the enemies hit take BW_MARK more
    damage from her for BW_MARK_T s.
  E Pollen Veil (A0R7, passive on Bash at 0%): +BE_AS attack speed (A0RB), and her attacks splash BE_SPLASH within
    BE_SPLASH_R.
  R Petal Storm (A0R8, Channel, no target): for BR_T s, every half second up to BR_N enemies within BR_R of her take
    BR_DMG + BR_K x intelligence.
Level 10 - the Heart of Felwood: a warning, then Tichondrius (n1F1) appears in front of her.  Only Deathrose can hurt
him (a computer player: any of its units).  Carrion Swarm down a line at her every SWARM_EVERY s, Sleep every
SLEEP_EVERY s; at ADDS_AT of his life corrupted treants and satyrs wake (more every ADDS_EVERY s), at FIRE_AT fel fire
opens under her every FIRE_EVERY s, at INF_AT two infernals fall.  If she dies or runs more than FAR_R away for
FAR_TIME s, he withdraws and returns REST s later.  Win: Deathrose, Heart of Felwood - up to PETAL_MAX2 petals - and the
Heart of Felwood (I1F1).
"""
import os

from lichking import ability_entries

MODEL_DIR = os.environ.get('MAPGEN_DEATHROSE', r'E:\War3\Model\Deathrose')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
MODEL_PATH = 'war3mapImported\\Deathrose.mdx'

HERO, ALT, DUMMY = 'H0DR', 'H0DS', 'h0I0'
HEROES = [(HERO, 'Deathrose')]
MORPH = 'A0R0'
TQ, TW, TE, TR = 'A0R1', 'A0R2', 'A0R3', 'A0R4'
BQ, BW, BE, BR = 'A0R5', 'A0R6', 'A0R7', 'A0R8'
CURSED, ROOT, POLLEN, BRAMBLE, SLEEP, CURSED2 = 'A0R9', 'A0RA', 'A0RB', 'A0RC', 'A0RD', 'A0RK'
ASC_HP, ASC_ARM = 'A0RL', 'A0RM'
TR_STR, TR_HPA, TR_ARM, TR_AS, TR_LS, TR_MS = 'A0RE', 'A0RF', 'A0RG', 'A0RH', 'A0RI', 'A0RJ'
BOSS, TREANT, SATYR, INFERNAL, TROPHY = 'n1F1', 'n1F2', 'n1F3', 'ninf', 'I1F1'

# ---- numbers
PETAL_EVERY, PETAL_MAX, PETAL_MAX2, COMBAT_T, PETAL_DR, PETAL_SP = 3.0, 10, 15, 5.0, 0.03, 0.04
BURST_DMG, BURST_K, BURST_R = 40.0, 0.4, 400.0
TQ_DMG, TQ_K, TQ_ROOT, TQ_R, TQ_RANGE, TQ_CD, TQ_MANA = (250, 400, 550), 1.5, (1.5, 2.0, 2.5), 250.0, 700.0, 10, (90, 100, 110)
TW_EVERY, TW_DMG, TW_K, TW_T, TW_HEAL = 3, (90, 150, 210), 0.8, 3.0, 0.5
TE_ARMOR, TE_REFLECT = (4, 6, 8), (0.30, 0.40, 0.50)
TR_T, TR_HP, TR_ARMOR, TR_CLEAVE, TR_CLEAVE_R, TR_SCALE = 15.0, 1000, 15, 0.5, 250.0, 1.3
TR_DMG, TR_K, TR_R, TR_CD, TR_MANA = 400, 2.0, 400.0, 100, 150
BQ_DMG, BQ_K, BQ_POI, BQ_POI_K, BQ_POI_T = (250, 400, 550), 1.5, (60, 100, 140), 0.4, 4.0
BQ_RANGE, BQ_SPEED, BQ_CD, BQ_MANA = 650.0, 1200, 8, (85, 95, 105)
BW_DMG, BW_K, BW_R, BW_RANGE, BW_MARK, BW_MARK_T, BW_CD, BW_MANA = (250, 400, 550), 1.5, 250.0, 800.0, 0.20, 8.0, 12, (100, 110, 120)
BE_AS, BE_SPLASH, BE_SPLASH_R = (0.15, 0.20, 0.25), 0.40, 200.0
BR_T, BR_N, BR_DMG, BR_K, BR_R, BR_CD, BR_MANA = 10.0, 3, 80.0, 0.4, 700.0, 100, 175
WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_SCALE = 10000, 6, (80, 100), 1.7, 1.6
SWARM_EVERY, SWARM_OFFSET, SWARM_LEN, SWARM_W, SWARM_DMG, SWARM_DELAY = 8, 3, 800.0, 200.0, 220.0, 0.6
SLEEP_EVERY, SLEEP_OFFSET, SLEEP_T, SLEEP_HT = 15, 7, 3.0, 2.5
ADDS_AT, ADDS_EVERY, ADD_LIFE = 0.75, 25, 60.0
FIRE_AT, FIRE_EVERY, FIRE_DELAY, FIRE_T, FIRE_DMG, FIRE_R = 0.50, 7, 1.5, 6.0, 45.0, 250.0   # damage every 0.5 s
INF_AT, INF_DMG, INF_R, INF_DELAY = 0.25, 200.0, 250.0, 1.0
# (id, base, name, hp, armor, (dmg lo, hi), attack cooldown, speed, icon)
ADDS = [(TREANT, 'nenc', 'Corrupted Treant', 1400, 3, (30, 40), 1.5, 250, 'BTNCorruptedEnt.blp'),
        (SATYR, 'nsts', 'Felwood Satyr', 900, 2, (30, 40), 1.3, 300, 'BTNSatyr.blp')]
# the Heart of Felwood: the Font of Power's worth for a hero with two main attributes
TR_STATS = (40, 40, 1200, 12, 50)                        # strength, intelligence, life, armor, speed
TR_ASK, TR_LSK, TR_SPELL = 0.30, 0.15, 0.25              # attack speed, life steal, her spells

STATS = [('ustr', 0, 25), ('uagi', 0, 16), ('uint', 0, 25), ('ustp', 2, 2.8), ('uagp', 2, 1.6), ('uinp', 2, 2.8),
         ('ua1b', 0, 3), ('udef', 0, 4), ('umvs', 0, 300)]
WON_NAME, WON_PROPER = 'Bloom of Felwood', 'Deathrose, Heart of Felwood'

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
STR_LINE = '|n|n|cffb0ff80Grows with Strength.|r'
INT_LINE = '|n|n|cffb0ff80Grows with Intelligence.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
THORN_TAG, BLOOM_TAG = '|cff99cc66Thorn stance.|r ', '|cffff99ccBloom stance.|r '


def thorn():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields) - the learned spells"""
    return [
        (TQ, 'ANcl', 0, 'Q', 'Thorn Grasp', P + 'BTNEntanglingRoots.blp', 3, list(TQ_MANA), [TQ_CD] * 3,
         [THORN_TAG + 'Thorns tear out of the ground: %d damage plus %.1f times her strength to every enemy within %d '
          'of the target point, rooted for %.4g seconds.' % (TQ_DMG[i], TQ_K, TQ_R, TQ_ROOT[i]) + STR_LINE + CD % TQ_CD
          for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'entanglingroots', 'aare': TQ_R,
          'aran': TQ_RANGE, 'aani': 'spell'}),
        (TW, 'AOcr', 1, 'W', "Death's Thorn", PP + 'PASBTNCriticalStrike.blp', 3, [0] * 3, [0] * 3,
         [THORN_TAG + 'Passive. Every third attack bleeds the target: %d damage plus %.1f times her strength over %d '
          'seconds, and %d%% of it comes back to her as life.' % (TW_DMG[i], TW_K, TW_T, TW_HEAL * 100) + STR_LINE
          for i in range(3)],
         {'Ocr1': 0.0, 'Ocr2': 2.0, 'Ocr3': 0.0, 'Ocr4': 0.0}),
        (TE, 'AEev', 2, 'E', 'Bramble Hide', PP + 'PASBTNThornShield.blp', 3, [0] * 3, [0] * 3,
         [THORN_TAG + 'Passive. Deathrose has +%d armor, and melee attackers take %d%% of the damage they deal her '
          'back.' % (TE_ARMOR[i], TE_REFLECT[i] * 100) for i in range(3)],
         {'Eev1': 0.0}),
        (TR, 'ANcl', 3, 'R', 'Rose Ascendant', P + 'BTNNatureTouchGrow.blp', 1, [TR_MANA], [TR_CD],
         [THORN_TAG + 'Thorns burst around Deathrose (%d damage plus %d times her strength within %d), then for %d '
          'seconds she has +%d hit points, +%d armor and her attacks cleave %d%% of their damage to enemies within %d. '
          'She cannot switch stance until it ends.'
          % (TR_DMG, TR_K, TR_R, TR_T, TR_HP, TR_ARMOR, TR_CLEAVE * 100, TR_CLEAVE_R) + STR_LINE + CD % TR_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'avatar', 'aani': 'spell'}),
    ]


def bloom():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields) - added by the trigger, never learned"""
    return [
        (BQ, 'AEsh', 0, 'Q', 'Venom Barb', P + 'BTNShadowStrike.blp', 3, list(BQ_MANA), [BQ_CD] * 3,
         [BLOOM_TAG + 'A poisoned barb: %d damage plus %.1f times her intelligence when it lands, then %d plus %.1g '
          'times her intelligence of poison over %d seconds.' % (BQ_DMG[i], BQ_K, BQ_POI[i], BQ_POI_K, BQ_POI_T)
          + INT_LINE + CD % BQ_CD for i in range(3)],
         {'Esh1': 0.0, 'Esh2': 0.0, 'Esh3': 0.0, 'Esh4': 0.0, 'Esh5': 0.0, 'adur': 0.1, 'ahdu': 0.1,
          'aran': BQ_RANGE, 'amsp': BQ_SPEED, 'atar': UNIT_TARGET}),
        (BW, 'ANcl', 1, 'W', 'Spore Bomb', P + 'BTNAcidBomb.blp', 3, list(BW_MANA), [BW_CD] * 3,
         [BLOOM_TAG + 'Spores burst at the target point: %d damage plus %.1f times her intelligence to every enemy '
          'within %d, and for %d seconds they take %d%% more damage from her.'
          % (BW_DMG[i], BW_K, BW_R, BW_MARK_T, BW_MARK * 100) + INT_LINE + CD % BW_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'acidbomb', 'aare': BW_R,
          'aran': BW_RANGE, 'aani': 'spell,throw'}),
        (BE, 'AHbh', 2, 'E', 'Pollen Veil', PP + 'PASBTNTrueShot.blp', 3, [0] * 3, [0] * 3,
         [BLOOM_TAG + 'Passive. Deathrose attacks %d%% faster, and her barbs splash %d%% of their damage to enemies '
          'within %d.' % (BE_AS[i] * 100, BE_SPLASH * 100, BE_SPLASH_R) for i in range(3)],
         {'Hbh1': 0.0, 'Hbh2': 0.0, 'Hbh3': 0.0, 'Hbh4': 0.0, 'adur': 0.0, 'ahdu': 0.0}),
        (BR, 'ANcl', 3, 'R', 'Petal Storm', P + 'BTNStarfall.blp', 1, [BR_MANA], [BR_CD],
         [BLOOM_TAG + 'For %d seconds a storm of petals follows Deathrose: every half second up to %d enemies within '
          '%d take %d damage plus %.1g times her intelligence.' % (BR_T, BR_N, BR_R, BR_DMG, BR_K)
          + INT_LINE + CD % BR_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'starfall', 'aani': 'spell'}),
    ]


CURSED_TIP = ('While Deathrose fights she grows a petal every %d seconds (at most %d); out of a fight they wither, one '
              'a second. Thorn stance: each petal, %d%% less damage taken. Bloom stance: each petal, +%d%% spell '
              'damage. When she switches stance every petal bursts: %d damage plus %.1g times the main attribute of '
              'the stance she leaves, to every enemy within %d.')
CURSED1_TIP = (CURSED_TIP % (PETAL_EVERY, PETAL_MAX, PETAL_DR * 100, PETAL_SP * 100, BURST_DMG, BURST_K, BURST_R) +
               '|n|n|cffb0ff80Level 10: Tichondrius comes to the Heart of Felwood. Only Deathrose can wound him.|r')
CURSED2_TIP = CURSED_TIP % (PETAL_EVERY, PETAL_MAX2, PETAL_DR * 100, PETAL_SP * 100, BURST_DMG, BURST_K, BURST_R)


def _bloom_abilities():
    """the Bloom spells as unlearned abilities (ability_entries' second list)"""
    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in bloom():
        f = dict(fields)
        f.update({'ahky': key, 'abpx': x, 'abpy': 2, 'aart': art,
                  'atp1': ['%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv) for lv in range(1, levels + 1)],
                  'aub1': list(tips), 'amcs': list(mana), 'acdn': [float(c) for c in cd]})
        out.append((nid, base, name, levels, f))
    return out


NEW_ABILITIES = [
    (CURSED, 'ACev', 'Cursed Bloom', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNPlagueCloud.blp', 'abpx': 1, 'abpy': 1,
                                         'atp1': 'Cursed Bloom', 'aub1': CURSED1_TIP}),
    (CURSED2, 'ACev', 'Cursed Bloom', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNPlagueCloud.blp', 'abpx': 1, 'abpy': 1,
                                          'atp1': 'Cursed Bloom (Heart of Felwood)', 'aub1': CURSED2_TIP}),
    (ROOT, 'AEer', 'Thorn Grasp (roots)', 3, {'Eer1': 0.0, 'adur': list(TQ_ROOT), 'ahdu': list(TQ_ROOT),
                                              'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'atar': UNIT_TARGET}),
    (POLLEN, 'AIsx', 'Pollen Veil (attack speed)', 3, {'Isx1': list(BE_AS)}),
    (BRAMBLE, 'AId1', 'Bramble Hide (armor)', 3, {'Idef': list(TE_ARMOR)}),
    (ASC_HP, 'AIlf', 'Rose Ascendant (life)', 1, {'Ilif': TR_HP}),
    (ASC_ARM, 'AId1', 'Rose Ascendant (armor)', 1, {'Idef': TR_ARMOR}),
    (SLEEP, 'AUsl', 'Tichondrius (sleep)', 1, {'adur': SLEEP_T, 'ahdu': SLEEP_HT, 'aran': 99999.0, 'amcs': 0,
                                               'acdn': 0.0, 'atar': UNIT_TARGET}),
    (TR_STR, 'AIa1', 'Heart of Felwood (attributes)', 1, {'Istr': TR_STATS[0], 'Iagi': 0, 'Iint': TR_STATS[1]}),
    (TR_HPA, 'AIlf', 'Heart of Felwood (life)', 1, {'Ilif': TR_STATS[2]}),
    (TR_ARM, 'AId1', 'Heart of Felwood (armor)', 1, {'Idef': TR_STATS[3]}),
    (TR_AS, 'AIsx', 'Heart of Felwood (attack speed)', 1, {'Isx1': TR_ASK}),
    (TR_LS, 'AIva', 'Heart of Felwood (life steal)', 1, {'Ivam': TR_LSK}),
    (TR_MS, 'AIms', 'Heart of Felwood (speed)', 1, {'Imvb': TR_STATS[4]}),
]


def load():
    p = os.path.join(MODEL_DIR, 'Deathrose.mdx')
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        data = fh.read()
    return {'model': data} if data[:4] == b'MDLX' else None


def w3a_entries(dr=None):
    import abilities
    out = ability_entries(thorn(), _bloom_abilities() + NEW_ABILITIES)
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    # the stance switch: Robo-Goblin style morph, kept forever, no bonuses
    ms = [F('anam', 'Bloom'), F('ahky', 'D'), F('abpx', 2), F('abpy', 1), F('alev', 1), F('aher', 0),
          F('aart', P + 'BTNMetamorphosis.blp'), F('auar', P + 'BTNMetamorphosis.blp'),
          F('Eme1', HERO, 1), F('Emeu', ALT, 1), F('Nrg5', 0, 1), F('Nrg6', 0, 1), F('Eme3', 0.0, 1), F('Eme4', 0.0, 1),
          # heroes use the hero duration as the LIFETIME of the alternate form: 0 = permanent (Robo-Goblin default)
          F('adur', 1.5, 1), F('ahdu', 0.0, 1), F('acdn', 5.0, 1), F('amcs', 0, 1),
          F('atp1', 'Bloom Stance [|cffffcc00D|r]', 1), F('aut1', 'Thorn Stance [|cffffcc00D|r]', 1),
          F('aub1', 'Deathrose blooms into a ranged caster: her attacks become acid barbs (range 600) and her spells '
                    'change to Venom Barb, Spore Bomb, Pollen Veil and Petal Storm, at the levels of the spells in the '
                    'same buttons. Her petals burst as she changes. No time limit.|n|n|cffffcc00Cooldown:|r 5 seconds.', 1),
          F('auu1', "Deathrose returns to her melee Thorn stance (Thorn Grasp, Death's Thorn, Bramble Hide, Rose "
                    'Ascendant). Her petals burst as she changes.|n|n|cffffcc00Cooldown:|r 5 seconds.', 1)]
    out.append(('ANrg', MORPH, ms))
    return out


def units(dr=None):
    uhab = ','.join(a[0] for a in thorn())
    common = [('upro', 3, 'Deathrose'), ('umdl', 3, MODEL_PATH[:-4] + '.mdl'), ('usca', 1, 1.0),
              ('uico', 3, P + 'BTNDryad.blp'), ('ussi', 3, P + 'BTNDryad.blp'), ('uhab', 3, uhab),
              ('uabi', 3, 'AInv,%s,%s' % (MORPH, CURSED)), ('ufoo', 0, 5), ('usnd', 3, 'Dryad'),
              ('urac', 3, 'nightelf'), ('ubpx', 0, 3), ('ubpy', 0, 1)] + STATS
    blurb = ('Deathrose, a cursed bloom of the Felwood. She fights alone and switches at will between a melee Thorn '
             'stance and a ranged Bloom stance, each with its own four spells; the petals she grows in a fight burst '
             'when she changes.|n|nInnate: Cursed Bloom.|nLevel 10: the Heart of Felwood.')
    thorn_u = ('Ewar', HERO, [('unam', 3, 'Deathrose (Thorn)'), ('utip', 3, 'Hire |cffffcc00Deathrose|r'),
                              ('utub', 3, blurb), ('upra', 3, 'STR')] + common)
    bloom_u = ('Ewar', ALT, [('unam', 3, 'Deathrose (Bloom)'), ('utip', 3, 'Deathrose (Bloom)'), ('utub', 3, blurb),
                             ('upra', 3, 'INT'), ('uani', 3, 'alternate'), ('ualp', 3, 'alternate'),
                             ('ubpr', 3, 'alternate'), ('ua1w', 3, 'missile'), ('ua1r', 0, 600), ('uacq', 2, 600.0),
                             ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'ChimaeraAcidMissile', 'ChimaeraAcidMissile.mdl'))),
                             ('ua1z', 0, 900)] + common)
    lo, hi = BOSS_DMG
    boss = ('nbal', BOSS, [
        ('unam', 3, 'Tichondrius'), ('utip', 3, 'Tichondrius'),
        ('ides', 3, 'The dreadlord whose fel poisoned Felwood. He comes for Deathrose at level 10.'),
        ('uico', 3, P + 'BTNTichondrius.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'demon'),
        ('umdl', 3, B1.join(('units', 'undead', 'Tichondrius', 'Tichondrius.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.5), ('usnd', 3, 'Tichondrius'),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 100), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, 300), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)])
    out = [thorn_u, bloom_u, boss]
    for aid, base, name, hp, arm, (alo, ahi), cd, ms, icon in ADDS:
        out.append((base, aid, [
            ('unam', 3, name), ('utip', 3, name), ('ides', 3, 'Woken by Tichondrius in the Heart of Felwood.'),
            ('uico', 3, P + icon), ('uabi', 3, ''), ('upgr', 3, ''), ('uhpm', 0, hp), ('udef', 0, arm),
            ('ua1b', 0, alo - 1), ('ua1d', 0, 1), ('ua1s', 0, ahi - alo + 1), ('ua1c', 2, cd), ('uacq', 2, 900.0),
            ('umvs', 0, ms), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]))
    return out


def w3t_entries():
    lines = ['+%d strength, +%d intelligence' % TR_STATS[:2], '+%d hit points' % TR_STATS[2], '+%d armor' % TR_STATS[3],
             '+%d%% attack speed' % (TR_ASK * 100), '%d%% life steal' % (TR_LSK * 100),
             '+%d movement speed' % TR_STATS[4],
             'Carried by Deathrose: her spells deal %d%% more, and her petals burst for double' % (TR_SPELL * 100)]
    body = '|n'.join(lines)
    name = 'Heart of Felwood'
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffb0ff80%s|r' % name), ('utip', 3, '|cffb0ff80%s|r' % name),
        ('utub', 3, body + '|n|cffb0ff80The fel-soaked heart of the forest, torn from Tichondrius by Deathrose.|r'),
        ('ides', 3, body), ('iabi', 3, ','.join((TR_STR, TR_HPA, TR_ARM, TR_AS, TR_LS, TR_MS))),
        ('iico', 3, P + 'BTNHeartOfAszune.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


def files(dr):
    return {MODEL_PATH: dr['model']}


LINES = {
    'warn': "Little flower of Felwood... you grew from my corruption. Did you think you could bloom without my leave?",
    'come': "Every root in this forest drinks my fel. Kneel, Deathrose, and wither.",
    'return': "Back in my garden? Then I will prune you again.",
    'swarm': "Feed, my children!",
    'sleep': "Sleep, little rose. Dream of the rot.",
    'adds': "Rise, my corrupted ones! Tear her out of the soil!",
    'fire': "Let Felwood burn, as it was always meant to!",
    'inf': "The Legion's fire falls on you!",
    'withdraw': "Run back into the thorns. The rot is patient.",
    'fall': "Impossible... a weed... strangling the gardener...",
    'ascend': "The heart of Felwood beats in me now. Let the corruption bloom - for me alone.",
}

GLOBALS = '''    // ---- Deathrose (deathrose.py)
    hashtable DR_HT = null
    group DR_G = null
    group DR_Adds = null
    boolean DR_Spell = false
    trigger DR_TrgBoss = null
    real DR_Clock = 0.0
    unit DR_Cur = null
    location DR_Loc = null
    integer array DR_S
    integer array DR_A
    boolean array DR_Alt
    integer DR_N = 0
    integer array DR_PK
    unit array DR_PC
    unit array DR_PU
    real array DR_PX
    real array DR_PY
    real array DR_PA
    real array DR_PT
    integer array DR_PL
    effect array DR_PF
    integer DR_DN = 0
    unit array DR_DU
    unit array DR_DC
    real array DR_DD
    integer array DR_DT
    real array DR_DW
    real array DR_DH
    integer DR_ZN = 0
    unit array DR_ZC
    real array DR_ZX
    real array DR_ZY
    real array DR_ZT
    integer array DR_ZI
    effect array DR_ZF
    player DR_TestP = null
    integer DR_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Deathrose (deathrose.py): Thorn (@HERO@) / Bloom (@ALT@) stances, Cursed Bloom, her spells, the Heart of Felwood.
//  The Bloom spells copy the levels of the Thorn spells in the same buttons; the set that does not belong to the
//  current stance is hidden for its owner.
//  hero keys (DR_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Heart of Felwood,
//    6 pending ceremony), 1 state clock, 2 Tichondrius, 3 far clock, 4 fight ticks, 5 lines said (bits), 6 phases
//    done (bits: 1 adds, 2 fel fire, 4 infernals), 7 second the adds woke, 10 attacks counted for Death's Thorn,
//    11 last fight (DR_Clock), 12 petals, 13 next petal at, 14 Rose Ascendant ends at, 15 her scale before it,
//    16 its effect, 17 Petal Storm ends at, 18 storm ticks, 21 stance seen (1 Thorn, 2 Bloom), 26/27 won effects
//  Tichondrius / add keys: 50 Deathrose;  spored enemies: 60 mark ends at
//  pending (DR_P*): 1 a Venom Barb lands, 2 Carrion Swarm, 3 fel fire opens, 4 an infernal lands, 5 a marker only
//  bleeds and poisons (DR_D*), fel fire zones (DR_Z*)
//===========================================================================
function DR_Is takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function DR_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function DR_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function DR_Won takes unit h returns boolean
    return LoadInteger(DR_HT, GetHandleId(h), 0) == 5
endfunction

function DR_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

function DR_Int takes unit h returns real
    return I2R(GetHeroInt(h, true))
endfunction

// her spells: Bloom petals, the Heart of Felwood
function DR_SpellK takes unit h returns real
    local real k = 1.0
    if UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        set k = 1.0 + @TR_SPELL@
    endif
    if GetUnitTypeId(h) == '@ALT@' then
        set k = k * (1.0 + @PETAL_SP@ * LoadInteger(DR_HT, GetHandleId(h), 12))
    endif
    return k
endfunction

function DR_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function DR_Float takes unit u, string s, integer r, integer g, integer b returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.020)
    call SetTextTagPosUnit(t, u, 60.0)
    call SetTextTagColor(t, r, g, b, 255)
    call SetTextTagVelocity(t, 0.0, 0.012)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 3.0)
    call SetTextTagFadepoint(t, 2.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

function DR_SayT takes unit u, string s returns nothing
    call Msg("|cff80ff60Tichondrius:|r \"" + s + "\"")
    call DR_Float(u, s, 128, 255, 96)
endfunction

function DR_SayD takes unit u, string s returns nothing
    call Msg("|cffff99ccDeathrose:|r \"" + s + "\"")
    call DR_Float(u, s, 255, 153, 204)
endfunction

// d to every foe of c within r of (x, y) but skip
function DR_Area takes unit c, real x, real y, real r, real d, unit skip returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != skip and DR_Foe(u, GetOwningPlayer(c)) then
            set DR_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set DR_Spell = false
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

function DR_Cast takes unit c, unit u, integer aid, integer lv, string ord returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, aid)
    call SetUnitAbilityLevel(d, aid, lv)
    call IssueTargetOrder(d, ord, u)
    set d = null
endfunction

function DR_Add takes integer kind, unit c, unit u, real x, real y, real a, real t, integer lv, effect f returns nothing
    if DR_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set DR_PK[DR_N] = kind
    set DR_PC[DR_N] = c
    set DR_PU[DR_N] = u
    set DR_PX[DR_N] = x
    set DR_PY[DR_N] = y
    set DR_PA[DR_N] = a
    set DR_PT[DR_N] = t
    set DR_PL[DR_N] = lv
    set DR_PF[DR_N] = f
    set DR_N = DR_N + 1
endfunction

// a bleed or a poison: total over n half-second ticks, heal = the part of it she gets back
function DR_Dot takes unit c, unit u, real total, integer n, real heal returns nothing
    if DR_DN >= 80 or n <= 0 then
        return
    endif
    set DR_DU[DR_DN] = u
    set DR_DC[DR_DN] = c
    set DR_DD[DR_DN] = total / n
    set DR_DT[DR_DN] = n
    set DR_DW[DR_DN] = 0.5
    set DR_DH[DR_DN] = heal
    set DR_DN = DR_DN + 1
endfunction

function DR_Zone takes unit c, real x, real y returns nothing
    local effect f
    if DR_ZN >= 30 then
        return
    endif
    set f = AddSpecialEffect("@FIREFX@", x, y)
    call BlzSetSpecialEffectScale(f, @FIRE_R@ / 150.0)
    call BlzSetSpecialEffectColor(f, 90, 255, 60)
    set DR_ZC[DR_ZN] = c
    set DR_ZX[DR_ZN] = x
    set DR_ZY[DR_ZN] = y
    set DR_ZT[DR_ZN] = @FIRE_T@
    set DR_ZI[DR_ZN] = 0
    set DR_ZF[DR_ZN] = f
    set DR_ZN = DR_ZN + 1
    set f = null
endfunction

// Carrion Swarm: every foe within SWARM_W of the line from (x, y) at angle a
function DR_Swarm takes unit c, real x, real y, real a returns nothing
    local group g = CreateGroup()
    local unit u
    local real dx
    local real dy
    local real along
    local real side
    local integer i = 1
    loop
        exitwhen i > 8
        call DR_Fx("@SWARMFX@", x + @SWARM_LEN@ * i / 8.0 * Cos(a), y + @SWARM_LEN@ * i / 8.0 * Sin(a), 1.2, 255, 255, 255)
        set i = i + 1
    endloop
    call GroupEnumUnitsInRange(g, x + @SWARM_LEN@ / 2.0 * Cos(a), y + @SWARM_LEN@ / 2.0 * Sin(a), @SWARM_LEN@ / 2.0 + @SWARM_W@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set dx = GetUnitX(u) - x
        set dy = GetUnitY(u) - y
        set along = dx * Cos(a) + dy * Sin(a)
        set side = RAbsBJ(dy * Cos(a) - dx * Sin(a))
        if along >= -50.0 and along <= @SWARM_LEN@ and side <= @SWARM_W@ and DR_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, @SWARM_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function DR_Land takes integer i returns nothing
    local unit c = DR_PC[i]
    local unit u = DR_PU[i]
    local unit n
    local real d
    call DestroyEffect(DR_PF[i])
    if GetUnitTypeId(c) == 0 or DR_PK[i] == 5 then
        set c = null
        set u = null
        return
    endif
    if DR_PK[i] == 1 then
        if GetWidgetLife(u) > 0.405 then
            set d = (@BQ0@ + @BQ1@ * DR_PL[i] + @BQ_K@ * DR_Int(c)) * DR_SpellK(c)
            set DR_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set DR_Spell = false
            call DestroyEffect(AddSpecialEffectTarget("@POISONFX@", u, "chest"))
            call DR_Dot(c, u, (@BP0@ + @BP1@ * DR_PL[i] + @BQ_POI_K@ * DR_Int(c)) * DR_SpellK(c), @BQ_POI_N@, 0.0)
        endif
    elseif GetWidgetLife(c) <= 0.405 then
        // Tichondrius is gone: nothing of his lands
    elseif DR_PK[i] == 2 then
        call DR_Swarm(c, DR_PX[i], DR_PY[i], DR_PA[i])
    elseif DR_PK[i] == 3 then
        call DR_Zone(c, DR_PX[i], DR_PY[i])
    else
        call DR_Fx("@INFLANDFX@", DR_PX[i], DR_PY[i], 1.2, 255, 255, 255)
        call DR_Area(c, DR_PX[i], DR_PY[i], @INF_R@, @INF_DMG@, null)
        set n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@INFERNAL@', DR_PX[i], DR_PY[i], 0.0)
        call SaveUnitHandle(DR_HT, GetHandleId(n), 50, LoadUnitHandle(DR_HT, GetHandleId(c), 50))
        call GroupAddUnit(DR_Adds, n)
        call RemoveGuardPosition(n)
        call UnitApplyTimedLife(n, 'BTLF', @ADD_LIFE@)
        call IssueTargetOrder(n, "attack", LoadUnitHandle(DR_HT, GetHandleId(c), 50))
    endif
    set c = null
    set u = null
    set n = null
endfunction

// 0.05 s: the clock, what is in flight, bleeds and poisons, fel fire
function DR_Fast takes nothing returns nothing
    local integer i = 0
    local real before
    set DR_Clock = DR_Clock + 0.05
    loop
        exitwhen i >= DR_N
        set DR_PT[i] = DR_PT[i] - 0.05
        if DR_PT[i] <= 0.0 then
            call DR_Land(i)
            set DR_N = DR_N - 1
            set DR_PK[i] = DR_PK[DR_N]
            set DR_PC[i] = DR_PC[DR_N]
            set DR_PU[i] = DR_PU[DR_N]
            set DR_PX[i] = DR_PX[DR_N]
            set DR_PY[i] = DR_PY[DR_N]
            set DR_PA[i] = DR_PA[DR_N]
            set DR_PT[i] = DR_PT[DR_N]
            set DR_PL[i] = DR_PL[DR_N]
            set DR_PF[i] = DR_PF[DR_N]
            set DR_PC[DR_N] = null
            set DR_PU[DR_N] = null
            set DR_PF[DR_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= DR_DN
        set DR_DW[i] = DR_DW[i] - 0.05
        if DR_DW[i] <= 0.0 then
            set DR_DW[i] = 0.5
            set DR_DT[i] = DR_DT[i] - 1
            if GetWidgetLife(DR_DU[i]) > 0.405 and GetUnitTypeId(DR_DC[i]) != 0 then
                set before = GetWidgetLife(DR_DU[i])
                set DR_Spell = true
                call UnitDamageTarget(DR_DC[i], DR_DU[i], DR_DD[i], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                set DR_Spell = false
                set before = before - RMaxBJ(GetWidgetLife(DR_DU[i]), 0.0)
                if DR_DH[i] > 0.0 and before > 0.0 and GetWidgetLife(DR_DC[i]) > 0.405 then
                    call SetWidgetLife(DR_DC[i], GetWidgetLife(DR_DC[i]) + before * DR_DH[i])
                endif
            else
                set DR_DT[i] = 0
            endif
        endif
        if DR_DT[i] <= 0 then
            set DR_DN = DR_DN - 1
            set DR_DU[i] = DR_DU[DR_DN]
            set DR_DC[i] = DR_DC[DR_DN]
            set DR_DD[i] = DR_DD[DR_DN]
            set DR_DT[i] = DR_DT[DR_DN]
            set DR_DW[i] = DR_DW[DR_DN]
            set DR_DH[i] = DR_DH[DR_DN]
            set DR_DU[DR_DN] = null
            set DR_DC[DR_DN] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= DR_ZN
        set DR_ZT[i] = DR_ZT[i] - 0.05
        if GetUnitTypeId(DR_ZC[i]) == 0 or GetWidgetLife(DR_ZC[i]) <= 0.405 then
            set DR_ZT[i] = 0.0
        endif
        if DR_ZT[i] > 0.0 then
            if ModuloInteger(DR_ZI[i], 10) == 0 then
                call DR_Area(DR_ZC[i], DR_ZX[i], DR_ZY[i], @FIRE_R@, @FIRE_DMG@, null)
            endif
            set DR_ZI[i] = DR_ZI[i] + 1
            set i = i + 1
        else
            call DestroyEffect(DR_ZF[i])
            set DR_ZN = DR_ZN - 1
            set DR_ZC[i] = DR_ZC[DR_ZN]
            set DR_ZX[i] = DR_ZX[DR_ZN]
            set DR_ZY[i] = DR_ZY[DR_ZN]
            set DR_ZT[i] = DR_ZT[DR_ZN]
            set DR_ZI[i] = DR_ZI[DR_ZN]
            set DR_ZF[i] = DR_ZF[DR_ZN]
            set DR_ZC[DR_ZN] = null
            set DR_ZF[DR_ZN] = null
        endif
    endloop
endfunction

//---------------------------------------------------------------- spells
function DR_Grasp takes unit c, real x, real y returns nothing
    local group g = CreateGroup()
    local unit u
    local integer lv = GetUnitAbilityLevel(c, '@TQ@')
    local real d = (@TQ0@ + @TQ1@ * lv + @TQ_K@ * DR_Str(c)) * DR_SpellK(c)
    call DR_Fx("@ROOTFX@", x, y, 2.0, 160, 255, 120)
    call GroupEnumUnitsInRange(g, x, y, @TQ_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DR_Foe(u, GetOwningPlayer(c)) then
            set DR_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set DR_Spell = false
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_FLYING) then
                call DR_Cast(c, u, '@ROOT@', lv, "entanglingroots")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function DR_Ascendant takes unit c returns nothing
    local integer k = GetHandleId(c)
    local real sc = BlzGetUnitRealField(c, UNIT_RF_SCALING_VALUE)
    if LoadReal(DR_HT, k, 14) > 0.0 then
        return
    endif
    call SaveReal(DR_HT, k, 14, DR_Clock + @TR_T@)
    call SaveReal(DR_HT, k, 15, sc)
    call SetPlayerAbilityAvailable(GetOwningPlayer(c), '@MORPH@', false)
    call SetUnitScale(c, sc * @TR_SCALE@, sc * @TR_SCALE@, sc * @TR_SCALE@)
    call UnitAddAbility(c, '@ASC_HP@')
    call UnitMakeAbilityPermanent(c, true, '@ASC_HP@')
    call UnitAddAbility(c, '@ASC_ARM@')
    call UnitMakeAbilityPermanent(c, true, '@ASC_ARM@')
    call SetWidgetLife(c, GetWidgetLife(c) + @TR_HP@)
    call SaveEffectHandle(DR_HT, k, 16, AddSpecialEffectTarget("@ASCFX@", c, "origin"))
    call DR_Fx("@ROOTFX@", GetUnitX(c), GetUnitY(c), 3.0, 160, 255, 120)
    call DR_Fx("@STOMP@", GetUnitX(c), GetUnitY(c), 1.4, 120, 255, 120)
    call DR_Area(c, GetUnitX(c), GetUnitY(c), @TR_R@, (@TR_DMG@ + @TR_K@ * DR_Str(c)) * DR_SpellK(c), null)
endfunction

function DR_EndAscendant takes unit c returns nothing
    local integer k = GetHandleId(c)
    local real sc = LoadReal(DR_HT, k, 15)
    call SaveReal(DR_HT, k, 14, 0.0)
    call UnitRemoveAbility(c, '@ASC_HP@')
    call UnitRemoveAbility(c, '@ASC_ARM@')
    if sc > 0.0 then
        call SetUnitScale(c, sc, sc, sc)
    endif
    if LoadEffectHandle(DR_HT, k, 16) != null then
        call DestroyEffect(LoadEffectHandle(DR_HT, k, 16))
        call RemoveSavedHandle(DR_HT, k, 16)
    endif
endfunction

function DR_Spore takes unit c, real x, real y returns nothing
    local group g = CreateGroup()
    local unit u
    local real d = (@BW0@ + @BW1@ * GetUnitAbilityLevel(c, '@BW@') + @BW_K@ * DR_Int(c)) * DR_SpellK(c)
    call DR_Fx("@SPOREFX@", x, y, 2.2, 200, 255, 120)
    call DR_Fx("@ACIDFX@", x, y, 1.6, 255, 255, 255)
    call GroupEnumUnitsInRange(g, x, y, @BW_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DR_Foe(u, GetOwningPlayer(c)) then
            set DR_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set DR_Spell = false
            call SaveReal(DR_HT, GetHandleId(u), 60, DR_Clock + @BW_MARK_T@)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// Petal Storm: up to BR_N enemies around her every half second
function DR_Storm takes unit c returns nothing
    local group g = CreateGroup()
    local group ok = CreateGroup()
    local unit u
    local integer n = 0
    local real d = (@BR_DMG@ + @BR_K@ * DR_Int(c)) * DR_SpellK(c)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @BR_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DR_Foe(u, GetOwningPlayer(c)) and IsUnitVisible(u, GetOwningPlayer(c)) then
            call GroupAddUnit(ok, u)
        endif
    endloop
    loop
        exitwhen n >= @BR_N@
        set u = GroupPickRandomUnit(ok)
        exitwhen u == null
        call GroupRemoveUnit(ok, u)
        call DR_Fx("@STARFX@", GetUnitX(u), GetUnitY(u), 0.8, 255, 120, 200)
        set DR_Spell = true
        call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        set DR_Spell = false
        set n = n + 1
    endloop
    call DestroyGroup(g)
    call DestroyGroup(ok)
    set g = null
    set ok = null
endfunction

function DR_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t
    local integer id = GetSpellAbilityId()
    local real dx
    local real dy
    if DR_Is(c) then
        if id == '@TQ@' then
            call DR_Grasp(c, GetSpellTargetX(), GetSpellTargetY())
        elseif id == '@TR@' then
            call DR_Ascendant(c)
        elseif id == '@BQ@' then
            set t = GetSpellTargetUnit()
            if t != null then
                set dx = GetUnitX(t) - GetUnitX(c)
                set dy = GetUnitY(t) - GetUnitY(c)
                call DR_Add(1, c, t, 0.0, 0.0, 0.0, SquareRoot(dx * dx + dy * dy) / @BQ_SPEED@ + 0.05, GetUnitAbilityLevel(c, '@BQ@'), null)
            endif
        elseif id == '@BW@' then
            call DR_Spore(c, GetSpellTargetX(), GetSpellTargetY())
        elseif id == '@BR@' then
            call SaveReal(DR_HT, GetHandleId(c), 17, DR_Clock + @BR_T@)
            call DR_Float(c, "Petal Storm", 255, 153, 204)
        endif
    endif
    set c = null
    set t = null
endfunction

//---------------------------------------------------------------- damage
function DR_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // Tichondrius: only Deathrose hurts him (a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(DR_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (DR_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        set h = null
    endif
    // Spore Bomb: the spored take more from her
    if DR_Is(s) and DR_Clock < LoadReal(DR_HT, GetHandleId(v), 60) then
        call BlzSetEventDamage(GetEventDamage() * (1.0 + @BW_MARK@))
    endif
    set s = null
    set v = null
endfunction

// petals in Thorn, Bramble Hide; Death's Thorn, Pollen Veil, Rose Ascendant's cleave; the fight clock
function DR_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local integer k
    local integer c
    local integer lv
    local boolean atk = BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not DR_Spell
    if DR_Is(v) and d > 0.0 then
        set k = GetHandleId(v)
        call SaveReal(DR_HT, k, 11, DR_Clock)
        if GetUnitTypeId(v) == '@HERO@' then
            if LoadInteger(DR_HT, k, 12) > 0 then
                set d = d * (1.0 - @PETAL_DR@ * LoadInteger(DR_HT, k, 12))
                call BlzSetEventDamage(d)
            endif
            set lv = GetUnitAbilityLevel(v, '@TE@')
            if lv > 0 and atk and s != null and IsUnitType(s, UNIT_TYPE_MELEE_ATTACKER) and IsUnitEnemy(s, GetOwningPlayer(v)) and not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
                set DR_Spell = true
                call UnitDamageTarget(v, s, d * (@TE_R1@ + @TE_R2@ * lv), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                set DR_Spell = false
            endif
        endif
    endif
    if DR_Is(s) and d > 0.0 and IsUnitEnemy(v, GetOwningPlayer(s)) then
        set k = GetHandleId(s)
        call SaveReal(DR_HT, k, 11, DR_Clock)
        if atk and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
            if GetUnitTypeId(s) == '@HERO@' then
                set lv = GetUnitAbilityLevel(s, '@TW@')
                if lv > 0 then
                    set c = LoadInteger(DR_HT, k, 10) + 1
                    if c >= @TW_EVERY@ then
                        set c = 0
                        call DestroyEffect(AddSpecialEffectTarget("@BLOODFX@", v, "chest"))
                        call DR_Dot(s, v, (@TW0@ + @TW1@ * lv + @TW_K@ * DR_Str(s)) * DR_SpellK(s), @TW_N@, @TW_HEAL@)
                    endif
                    call SaveInteger(DR_HT, k, 10, c)
                endif
                if DR_Clock < LoadReal(DR_HT, k, 14) then
                    call DR_Area(s, GetUnitX(v), GetUnitY(v), @TR_CLEAVE_R@, d * @TR_CLEAVE@, v)
                endif
            elseif GetUnitAbilityLevel(s, '@BE@') > 0 then
                call DR_Area(s, GetUnitX(v), GetUnitY(v), @BE_SPLASH_R@, d * @BE_SPLASH@, v)
            endif
        endif
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- the Heart of Felwood
function DR_Spot takes unit h, real d returns location
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + d * Cos(a)
    local real y = GetUnitY(h) + d * Sin(a)
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h) - d * Cos(a)
        set y = GetUnitY(h) - d * Sin(a)
        if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            set x = GetUnitX(h)
            set y = GetUnitY(h)
        endif
    endif
    return Location(x, y)
endfunction

function DR_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(DR_HT, GetHandleId(u), 50) == DR_Cur then
        call GroupRemoveUnit(DR_Adds, u)
        call FlushChildHashtable(DR_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function DR_ClearAdds takes unit h returns nothing
    set DR_Cur = h
    call ForGroup(DR_Adds, function DR_ClearEach)
endfunction

function DR_AddUnit takes unit h, unit e, integer id, real a returns nothing
    local real x = GetUnitX(e) + 250.0 * Cos(a)
    local real y = GetUnitY(e) + 250.0 * Sin(a)
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, a * bj_RADTODEG)
    call SaveUnitHandle(DR_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(DR_Adds, n)
    call DR_Fx("@WAKEFX@", x, y, 1.0, 120, 255, 90)
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', @ADD_LIFE@)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function DR_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(DR_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null then
        call GroupRemoveUnit(DR_Adds, u)
        call FlushChildHashtable(DR_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function DR_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = DR_Spot(h, 500.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(DR_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(DR_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(DR_HT, k, 0, 2)
    call SaveUnitHandle(DR_HT, k, 2, e)
    call SaveReal(DR_HT, k, 3, 0.0)
    call SaveInteger(DR_HT, k, 4, 0)
    call SaveInteger(DR_HT, k, 5, 0)
    call SaveInteger(DR_HT, k, 6, 0)
    call SaveInteger(DR_HT, k, 7, 0)
    call DR_Fx("@ARRIVEFX@", GetUnitX(e), GetUnitY(e), 1.6, 120, 255, 90)
    call DR_Fx("@FIREFX@", GetUnitX(e), GetUnitY(e), 2.0, 90, 255, 60)
    call PingMinimap(GetUnitX(e), GetUnitY(e), 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cff80ff60Tichondrius|r comes to the Heart of Felwood for " + GetPlayerName(GetOwningPlayer(h)) + "'s Deathrose. Only Deathrose can wound him.")
    if again then
        call DR_SayT(e, "@L_RETURN@")
    else
        call DR_SayT(e, "@L_COME@")
    endif
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function DR_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(DR_HT, k, 2)
    if e != null and GetUnitTypeId(e) != 0 then
        call DR_SayT(e, "@L_WITHDRAW@")
        call DR_Fx("@ARRIVEFX@", GetUnitX(e), GetUnitY(e), 1.6, 120, 255, 90)
        call FlushChildHashtable(DR_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call DR_ClearAdds(h)
    call RemoveSavedHandle(DR_HT, k, 2)
    call SaveInteger(DR_HT, k, 0, 3)
    call SaveReal(DR_HT, k, 1, @REST@)
    call Msg("|cff80ff60Tichondrius withdraws|r (" + why + "). He returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Deathrose in @REST_I@ seconds.")
    set e = null
endfunction

function DR_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(DR_HT, k, 0, 4)
    call SaveReal(DR_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call DR_Fx("@ROOTFX@", GetUnitX(h), GetUnitY(h), 3.0, 160, 255, 120)
    call DR_Fx("@FIREFX@", GetUnitX(h), GetUnitY(h), 2.0, 90, 255, 60)
    call DR_SayD(h, "@L_ASCEND@")
endfunction

// her look as the Heart of Felwood (again after every stance switch)
function DR_WonLook takes unit h returns nothing
    local integer k = GetHandleId(h)
    if GetUnitAbilityLevel(h, '@CURSED@') > 0 then
        call UnitRemoveAbility(h, '@CURSED@')
    endif
    if GetUnitAbilityLevel(h, '@CURSED2@') == 0 then
        call UnitAddAbility(h, '@CURSED2@')
        call UnitMakeAbilityPermanent(h, true, '@CURSED2@')
    endif
    call BlzSetHeroProperName(h, "@WON_PROPER@")
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(DR_HT, k, 26) != null then
        call DestroyEffect(LoadEffectHandle(DR_HT, k, 26))
    endif
    if LoadEffectHandle(DR_HT, k, 27) != null then
        call DestroyEffect(LoadEffectHandle(DR_HT, k, 27))
    endif
    call SaveEffectHandle(DR_HT, k, 26, AddSpecialEffectTarget("@WONFX@", h, "hand,left"))
    call SaveEffectHandle(DR_HT, k, 27, AddSpecialEffectTarget("@WONFX@", h, "hand,right"))
endfunction

function DR_Ascend takes unit h returns nothing
    local item it
    call SaveInteger(DR_HT, GetHandleId(h), 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call DR_WonLook(h)
    call DestroyEffect(AddSpecialEffectTarget("@WAKEFX@", h, "origin"))
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cff80ff60Tichondrius is slain!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Deathrose is |cffb0ff80the Heart of Felwood|r: up to @PETAL_MAX2@ petals, and the Heart of Felwood.")
    set it = null
endfunction

function DR_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(DR_HT, GetHandleId(e), 50)
    call DR_SayT(e, "@L_FALL@")
    call DR_Fx("@FIREFX@", GetUnitX(e), GetUnitY(e), 2.5, 90, 255, 60)
    call FlushChildHashtable(DR_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(DR_HT, GetHandleId(h), 2)
        call DR_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call DR_Ceremony(h)
        else
            call SaveInteger(DR_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function DR_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(DR_HT, k, 4) + 1
    local integer said = LoadInteger(DR_HT, k, 5)
    local integer done = LoadInteger(DR_HT, k, 6)
    local integer s
    local integer i
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local real x
    local real y
    local effect f
    call SaveInteger(DR_HT, k, 4, t)
    // the far rule
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(DR_HT, k, 3, 0.0)
    else
        call SaveReal(DR_HT, k, 3, LoadReal(DR_HT, k, 3) + 0.25)
        if LoadReal(DR_HT, k, 3) >= @FAR_TIME@ then
            call DR_Withdraw(h, "Deathrose fled")
            return
        endif
    endif
    if ModuloInteger(t, 8) == 0 and GetUnitCurrentOrder(e) != OrderId("attack") then
        call IssueTargetOrder(e, "attack", h)
    endif
    if ModuloInteger(t, 4) != 0 then
        return
    endif
    set s = t / 4
    set a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    // Carrion Swarm down a line at her
    if ModuloInteger(s + @SWARM_OFFSET@, @SWARM_EVERY@) == 0 then
        set i = 1
        loop
            exitwhen i > 4
            set f = AddSpecialEffect("@MARKER@", GetUnitX(e) + @SWARM_LEN@ * (i - 0.5) / 4.0 * Cos(a), GetUnitY(e) + @SWARM_LEN@ * (i - 0.5) / 4.0 * Sin(a))
            call BlzSetSpecialEffectScale(f, @SWARM_W@ / 100.0)
            call BlzSetSpecialEffectColor(f, 120, 255, 90)
            if i == 1 then
                call DR_Add(2, e, null, GetUnitX(e), GetUnitY(e), a, @SWARM_DELAY@, 0, f)
            else
                call DR_Add(5, e, null, 0.0, 0.0, 0.0, @SWARM_DELAY@, 0, f)
            endif
            set i = i + 1
        endloop
        if BlzBitAnd(said, 1) == 0 then
            set said = said + 1
            call DR_SayT(e, "@L_SWARM@")
        endif
    endif
    // Sleep
    if ModuloInteger(s + @SLEEP_OFFSET@, @SLEEP_EVERY@) == 0 and IsUnitInRange(h, e, 1200.0) then
        call DR_Cast(e, h, '@SLEEP@', 1, "sleep")
        if BlzBitAnd(said, 2) == 0 then
            set said = said + 2
            call DR_SayT(e, "@L_SLEEP@")
        endif
    endif
    // three quarters: the corrupted wake
    if BlzBitAnd(done, 1) == 0 and pct <= @ADDS_AT@ then
        set done = done + 1
        call SaveInteger(DR_HT, k, 7, s)
        call DR_AddUnit(h, e, '@TREANT@', a + 1.3)
        call DR_AddUnit(h, e, '@TREANT@', a - 1.3)
        call DR_AddUnit(h, e, '@SATYR@', a + 2.2)
        call DR_AddUnit(h, e, '@SATYR@', a - 2.2)
        call DR_SayT(e, "@L_ADDS@")
    elseif BlzBitAnd(done, 1) != 0 and s > LoadInteger(DR_HT, k, 7) and ModuloInteger(s - LoadInteger(DR_HT, k, 7), @ADDS_EVERY@) == 0 then
        call DR_AddUnit(h, e, '@TREANT@', a + 1.3)
        call DR_AddUnit(h, e, '@SATYR@', a - 1.3)
    endif
    // half: fel fire under her
    if BlzBitAnd(done, 2) == 0 and pct <= @FIRE_AT@ then
        set done = done + 2
        call DR_SayT(e, "@L_FIRE@")
    endif
    if BlzBitAnd(done, 2) != 0 and ModuloInteger(s, @FIRE_EVERY@) == 0 then
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @FIRE_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 90, 255, 60)
        call DR_Add(3, e, null, GetUnitX(h), GetUnitY(h), 0.0, @FIRE_DELAY@, 0, f)
    endif
    // a quarter: two infernals fall
    if BlzBitAnd(done, 4) == 0 and pct <= @INF_AT@ then
        set done = done + 4
        call DR_SayT(e, "@L_INF@")
        set i = 0
        loop
            exitwhen i > 1
            set x = GetUnitX(h) + 250.0 * Cos(a + 1.57 + 3.14 * i)
            set y = GetUnitY(h) + 250.0 * Sin(a + 1.57 + 3.14 * i)
            call DR_Fx("@INFFX@", x, y, 1.0, 255, 255, 255)
            set f = AddSpecialEffect("@MARKER@", x, y)
            call BlzSetSpecialEffectScale(f, @INF_R@ / 100.0)
            call BlzSetSpecialEffectColor(f, 255, 120, 40)
            call DR_Add(4, e, null, x, y, 0.0, @INF_DELAY@, 0, f)
            set i = i + 1
        endloop
    endif
    call SaveInteger(DR_HT, k, 5, said)
    call SaveInteger(DR_HT, k, 6, done)
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Deathrose
function DR_Hidden takes unit u, integer aid, integer want returns nothing
    local integer have = GetUnitAbilityLevel(u, aid)
    if want == have then
        return
    endif
    if want == 0 then
        call UnitRemoveAbility(u, aid)
    else
        if have == 0 then
            call UnitAddAbility(u, aid)
            call UnitMakeAbilityPermanent(u, true, aid)
        endif
        call SetUnitAbilityLevel(u, aid, want)
    endif
endfunction

// petals burst when she switches stance
function DR_Burst takes unit u, boolean leftThorn returns nothing
    local integer k = GetHandleId(u)
    local integer n = LoadInteger(DR_HT, k, 12)
    local real m
    if n <= 0 or GetWidgetLife(u) <= 0.405 then
        call SaveInteger(DR_HT, k, 12, 0)
        return
    endif
    if leftThorn then
        set m = DR_Str(u)
    else
        set m = DR_Int(u)
    endif
    set m = n * (@BURST_DMG@ + @BURST_K@ * m)
    if UnitHasItemOfTypeBJ(u, '@TROPHY@') then
        set m = m * 2.0
    endif
    call SaveInteger(DR_HT, k, 12, 0)
    call DR_Fx("@PETALFX@", GetUnitX(u), GetUnitY(u), 2.0, 255, 120, 200)
    call DR_Fx("@STARFX@", GetUnitX(u), GetUnitY(u), 1.5, 255, 120, 200)
    call DR_Area(u, GetUnitX(u), GetUnitY(u), @BURST_R@, m, null)
    call DR_Float(u, I2S(n) + " petals burst", 255, 153, 204)
endfunction

function DR_HeroEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer k = GetHandleId(u)
    local boolean alt = GetUnitTypeId(u) == '@ALT@'
    local boolean alive = GetWidgetLife(u) > 0.405
    local integer st = LoadInteger(DR_HT, k, 0)
    local integer i = 0
    local integer lv
    local integer n
    local integer cap = @PETAL_MAX@
    local real t
    local unit e
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(DR_G, u)
        set u = null
        return
    endif
    // the Bloom spells follow the Thorn levels
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, DR_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, DR_A[i]) == 0 then
                call UnitAddAbility(u, DR_A[i])
                call UnitMakeAbilityPermanent(u, true, DR_A[i])
                call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, DR_A[i]) != lv then
                call SetUnitAbilityLevel(u, DR_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    // no stance switch while Rose Ascendant lasts: the Bloom button is hidden until it ends
    if not alt then
        call SetPlayerAbilityAvailable(p, '@MORPH@', LoadReal(DR_HT, k, 14) <= 0.0)
    endif
    if alt != DR_Alt[pid] then
        set DR_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, DR_S[i], not alt)
            call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            set i = i + 1
        endloop
        if alt then
            call SetPlayerTechMaxAllowed(p, '@HERO@', 0)
        else
            call SetPlayerTechMaxAllowed(p, '@HERO@', 1)
        endif
    endif
    // a stance switch: the petals burst; the Heart of Felwood keeps her look
    if alt then
        set n = 2
    else
        set n = 1
    endif
    if LoadInteger(DR_HT, k, 21) != n then
        if LoadInteger(DR_HT, k, 21) != 0 then
            call DR_Burst(u, alt)
        endif
        call SaveInteger(DR_HT, k, 21, n)
        if DR_Won(u) then
            call DR_WonLook(u)
        endif
    endif
    // the stance passives: Bramble Hide's armor in Thorn, Pollen Veil's speed in Bloom
    if alt then
        call DR_Hidden(u, '@BRAMBLE@', 0)
        call DR_Hidden(u, '@POLLEN@', GetUnitAbilityLevel(u, '@TE@'))
    else
        call DR_Hidden(u, '@POLLEN@', 0)
        call DR_Hidden(u, '@BRAMBLE@', GetUnitAbilityLevel(u, '@TE@'))
    endif
    // Cursed Bloom: a petal every few seconds of fighting; out of a fight they wither, one a second
    if DR_Won(u) then
        set cap = @PETAL_MAX2@
    endif
    set n = LoadInteger(DR_HT, k, 12)
    if not alive then
        call SaveInteger(DR_HT, k, 12, 0)
    elseif DR_Clock - LoadReal(DR_HT, k, 11) > @COMBAT_T@ or LoadReal(DR_HT, k, 11) <= 0.0 then
        if n <= 0 then
            call SaveReal(DR_HT, k, 13, DR_Clock + @PETAL_EVERY@)
        elseif DR_Clock >= LoadReal(DR_HT, k, 13) then
            call SaveReal(DR_HT, k, 13, DR_Clock + 1.0)
            call SaveInteger(DR_HT, k, 12, n - 1)
        endif
    elseif DR_Clock >= LoadReal(DR_HT, k, 13) then
        call SaveReal(DR_HT, k, 13, DR_Clock + @PETAL_EVERY@)
        if n < cap then
            call SaveInteger(DR_HT, k, 12, n + 1)
            call DR_Float(u, "Petals " + I2S(n + 1), 255, 153, 204)
        endif
    endif
    // Rose Ascendant ends
    if LoadReal(DR_HT, k, 14) > 0.0 and (DR_Clock >= LoadReal(DR_HT, k, 14) or not alive) then
        call DR_EndAscendant(u)
    endif
    // Petal Storm
    if LoadReal(DR_HT, k, 17) > 0.0 then
        if DR_Clock >= LoadReal(DR_HT, k, 17) or not alive then
            call SaveReal(DR_HT, k, 17, 0.0)
        else
            call SaveInteger(DR_HT, k, 18, LoadInteger(DR_HT, k, 18) + 1)
            if ModuloInteger(LoadInteger(DR_HT, k, 18), 2) == 0 then
                call DR_Storm(u)
            endif
        endif
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(DR_HT, k, 1) - 0.25
        call SaveReal(DR_HT, k, 1, t)
        if t <= 0.0 and alive then
            call DR_Start(u, st == 3)
        endif
    elseif st == 2 then
        set e = LoadUnitHandle(DR_HT, k, 2)
        if not alive then
            call DR_Withdraw(u, "Deathrose fell")
        elseif e == null or GetUnitTypeId(e) == 0 then
            call SaveInteger(DR_HT, k, 0, 3)
            call SaveReal(DR_HT, k, 1, @REST@)
        else
            call DR_Fight(u, e)
        endif
    elseif st == 4 then
        set t = LoadReal(DR_HT, k, 1) - 0.25
        call SaveReal(DR_HT, k, 1, t)
        if t <= 0.0 then
            call DR_Ascend(u)
        endif
    elseif st == 6 and alive then
        call DR_Ceremony(u)
    endif
    set u = null
    set p = null
    set e = null
endfunction

function DR_Tick takes nothing returns nothing
    call ForGroup(DR_G, function DR_HeroEach)
    call ForGroup(DR_Adds, function DR_AddEach)
endfunction

function DR_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if DR_Is(h) and GetHeroLevel(h) >= 10 and LoadInteger(DR_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(DR_HT, GetHandleId(h), 0, 1)
        call SaveReal(DR_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80ff60Tichondrius:|r \"@L_WARN@\"|n|cff80ff60In @WARN_I@ seconds Tichondrius comes for Deathrose. Only Deathrose can wound him.|r")
    endif
    set h = null
endfunction

function DR_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if DR_Is(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, DR_G) then
        call GroupAddUnit(DR_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set DR_TestP first
function DR_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(DR_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == DR_TestP and GetWidgetLife(h) > 0.405 then
        if DR_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call DR_Start(h, false)
        elseif DR_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call DR_Withdraw(h, "test")
            endif
            call DR_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function DR_TestTrial takes nothing returns nothing
    set DR_TestMode = 1
    call ForGroup(DR_G, function DR_TestEach)
endfunction

function DR_TestAscend takes nothing returns nothing
    set DR_TestMode = 2
    call ForGroup(DR_G, function DR_TestEach)
endfunction

function DR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set DR_HT = InitHashtable()
    set DR_G = CreateGroup()
    set DR_Adds = CreateGroup()
    set DR_Loc = Location(0.0, 0.0)
@IDS@    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function DR_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function DR_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function DR_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function DR_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function DR_OnLevel)
    set DR_TrgBoss = CreateTrigger()
    call TriggerAddAction(DR_TrgBoss, function DR_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function DR_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function DR_Fast)
    loop
        exitwhen i > 11
        set DR_Alt[i] = false
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def jass():
    import azshara
    lin = lambda t: ('%.1f' % (2 * t[0] - t[1]), '%.1f' % (t[1] - t[0]))
    ids = ''.join("    set DR_S[%d] = '%s'\n    set DR_A[%d] = '%s'\n" % (k, thorn()[k][0], k, bloom()[k][0])
                  for k in range(4))
    rep = {
        '@IDS@': ids, '@HERO@': HERO, '@ALT@': ALT, '@MORPH@': MORPH, '@DUMMY@': DUMMY,
        '@TQ@': TQ, '@TW@': TW, '@TE@': TE, '@TR@': TR, '@BQ@': BQ, '@BW@': BW, '@BE@': BE, '@BR@': BR,
        '@CURSED@': CURSED, '@CURSED2@': CURSED2, '@ROOT@': ROOT, '@POLLEN@': POLLEN, '@BRAMBLE@': BRAMBLE,
        '@ASC_HP@': ASC_HP, '@ASC_ARM@': ASC_ARM,
        '@SLEEP@': SLEEP, '@BOSS@': BOSS, '@TREANT@': TREANT, '@SATYR@': SATYR, '@INFERNAL@': INFERNAL,
        '@TROPHY@': TROPHY, '@WON_NAME@': WON_NAME, '@WON_PROPER@': WON_PROPER, '@TR_SPELL@': '%.2f' % TR_SPELL,
        '@PETAL_EVERY@': '%.1f' % PETAL_EVERY, '@PETAL_MAX@': str(PETAL_MAX), '@PETAL_MAX2@': str(PETAL_MAX2),
        '@COMBAT_T@': '%.1f' % COMBAT_T, '@PETAL_DR@': '%.3f' % PETAL_DR, '@PETAL_SP@': '%.3f' % PETAL_SP,
        '@BURST_DMG@': '%.1f' % BURST_DMG, '@BURST_K@': '%.2f' % BURST_K, '@BURST_R@': '%.1f' % BURST_R,
        '@TQ0@': lin(TQ_DMG)[0], '@TQ1@': lin(TQ_DMG)[1], '@TQ_K@': '%.2f' % TQ_K, '@TQ_R@': '%.1f' % TQ_R,
        '@TW_EVERY@': str(TW_EVERY), '@TW0@': lin(TW_DMG)[0], '@TW1@': lin(TW_DMG)[1], '@TW_K@': '%.2f' % TW_K,
        '@TW_N@': str(int(TW_T * 2)), '@TW_HEAL@': '%.2f' % TW_HEAL,
        '@TE_R1@': '%.2f' % (2 * TE_REFLECT[0] - TE_REFLECT[1]), '@TE_R2@': '%.2f' % (TE_REFLECT[1] - TE_REFLECT[0]),
        '@TR_T@': '%.1f' % TR_T, '@TR_HP@': str(TR_HP), '@TR_SCALE@': '%.2f' % TR_SCALE,
        '@TR_CLEAVE@': '%.2f' % TR_CLEAVE, '@TR_CLEAVE_R@': '%.1f' % TR_CLEAVE_R,
        '@TR_DMG@': '%.1f' % TR_DMG, '@TR_K@': '%.2f' % TR_K, '@TR_R@': '%.1f' % TR_R,
        '@BQ0@': lin(BQ_DMG)[0], '@BQ1@': lin(BQ_DMG)[1], '@BQ_K@': '%.2f' % BQ_K,
        '@BP0@': lin(BQ_POI)[0], '@BP1@': lin(BQ_POI)[1], '@BQ_POI_K@': '%.2f' % BQ_POI_K,
        '@BQ_POI_N@': str(int(BQ_POI_T * 2)), '@BQ_SPEED@': '%.1f' % BQ_SPEED,
        '@BW0@': lin(BW_DMG)[0], '@BW1@': lin(BW_DMG)[1], '@BW_K@': '%.2f' % BW_K, '@BW_R@': '%.1f' % BW_R,
        '@BW_MARK@': '%.2f' % BW_MARK, '@BW_MARK_T@': '%.1f' % BW_MARK_T,
        '@BE_SPLASH@': '%.2f' % BE_SPLASH, '@BE_SPLASH_R@': '%.1f' % BE_SPLASH_R,
        '@BR_T@': '%.1f' % BR_T, '@BR_N@': str(BR_N), '@BR_DMG@': '%.1f' % BR_DMG, '@BR_K@': '%.2f' % BR_K,
        '@BR_R@': '%.1f' % BR_R,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@SWARM_EVERY@': str(SWARM_EVERY), '@SWARM_OFFSET@': str(SWARM_OFFSET), '@SWARM_LEN@': '%.1f' % SWARM_LEN,
        '@SWARM_W@': '%.1f' % SWARM_W, '@SWARM_DMG@': '%.1f' % SWARM_DMG, '@SWARM_DELAY@': '%.2f' % SWARM_DELAY,
        '@SLEEP_EVERY@': str(SLEEP_EVERY), '@SLEEP_OFFSET@': str(SLEEP_OFFSET),
        '@ADDS_AT@': '%.2f' % ADDS_AT, '@ADDS_EVERY@': str(ADDS_EVERY), '@ADD_LIFE@': '%.1f' % ADD_LIFE,
        '@FIRE_AT@': '%.2f' % FIRE_AT, '@FIRE_EVERY@': str(FIRE_EVERY), '@FIRE_DELAY@': '%.2f' % FIRE_DELAY,
        '@FIRE_T@': '%.1f' % FIRE_T, '@FIRE_DMG@': '%.1f' % FIRE_DMG, '@FIRE_R@': '%.1f' % FIRE_R,
        '@INF_AT@': '%.2f' % INF_AT, '@INF_DMG@': '%.1f' % INF_DMG, '@INF_R@': '%.1f' % INF_R,
        '@INF_DELAY@': '%.2f' % INF_DELAY,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@ROOTFX@': _fx('Abilities', 'Spells', 'NightElf', 'EntanglingRoots', 'EntanglingRootsTarget.mdl'),
        '@ASCFX@': _fx('Abilities', 'Spells', 'NightElf', 'ThornsAura', 'ThornsAura.mdl'),
        '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@SPOREFX@': _fx('Abilities', 'Spells', 'Other', 'AcidBomb', 'BottleImpact.mdl'),
        '@ACIDFX@': _fx('Abilities', 'Weapons', 'ChimaeraAcidMissile', 'ChimaeraAcidMissile.mdl'),
        '@POISONFX@': _fx('Abilities', 'Weapons', 'PoisonSting', 'PoisonStingTarget.mdl'),
        '@BLOODFX@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'HumanBloodFootman.mdl'),
        '@STARFX@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
        '@PETALFX@': _fx('Abilities', 'Spells', 'NightElf', 'Tranquility', 'TranquilityTarget.mdl'),
        '@SWARMFX@': _fx('Abilities', 'Spells', 'Undead', 'CarrionSwarm', 'CarrionSwarmDamage.mdl'),
        '@FIREFX@': _fx('Abilities', 'Spells', 'Demon', 'RainOfFire', 'RainOfFireTarget.mdl'),
        '@INFFX@': _fx('Units', 'Demon', 'Infernal', 'InfernalBirth.mdl'),
        '@INFLANDFX@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
        '@WAKEFX@': _fx('Abilities', 'Spells', 'NightElf', 'Rejuvenation', 'RejuvenationTarget.mdl'),
        '@ARRIVEFX@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@WONFX@': _fx('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s


def inject(script, dr):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call DR_Init()\n', 1)
