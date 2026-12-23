"""The Lich King (H0LK): the undead racial hero of frost, reworked 2026-12-09 (hero upgrade batch 2).

Sold at every tavern (top-right button) and in the Hall of the Dead.  The old kit (Maker's "Lich King Spellpack v1.03",
ported GUI triggers) is gone; everything is in this module now.

Model + icons  "The Lich King (Lord of the Scourge)" by FerSZ & Dartz (animations Kwaliti, optimisation loktar), Hive
               Workshop; licence: free for personal use, no redistribution.  Arthas uses the "Original" variant; after
               the trial of the Frozen Throne he becomes The Lich King with the "Official" variant (same download).

Two forms (one hero, a permanent morph like Nazgrim's, nazgrim.py):
  H0LK  Arthas, the Lich King                         levels 1..10
  H0LJ  The Lich King, Lord of the Scourge            after he beats Illidan at the Frozen Throne
STR hero (STR 27 +3.2 / AGI 14 +1.5 / INT 20 +2.2), melee, armor 5, undead.

  Innate  Frostmourne Hungers: his attacks chill (-25% move, -15% attack speed, 2 s); every 4th attack cleaves 50% in
          250; an enemy hero dying within 900 of him gives +2 base damage for good (at most +40, +60 as the Lich King)
  Innate  Will of the Lich King (while he lives): his own undead units (not heroes) chill with their attacks and deal
          15% more to chilled enemies (30% as the Lich King, and every 5th hit freezes for 0.5 s)
  Q Howling Blast        point: damage in 300, chills harder (-40% move, 3 s)
  W Remorseless Winter   a storm around him (600) for 6 s: damage every 0.5 s, -50% move; he takes 20% less damage
  E Harvest Soul         one enemy: damage + root; if it dies within 3 s he heals 15% and gains 1 strength (at most 20)
  R Fury of Frostmourne  damage + freeze in 800; enemies that die within 10 s rise as his ghouls (40 s); his undead
                         army within 1200 gets +30% attack speed for 10 s
  Level 10: the trial of the Frozen Throne - Illidan (7 food tiers like Thrall); loot: Shards of Domination I-VI and the
  Helm of Domination (VII).

Use:  lk = load()  ->  None when the download is missing (the maps are then built without the hero)
      prepare_terrain(t)            kept for the callers; the new kit does not freeze the ground (returns False)
      inject(script, lk, ground)    adds globals, code and LK_Init to a generated war3map.j
      w3a_entries(lk), w3h_entries(lk), units(lk), w3t_entries(), tavern_original(), files(lk)
"""
import os
import trialrerun

MODEL_DIR = os.environ.get('MAPGEN_LICHKING', r'E:\War3\Model\The Lich King (Lord of the Scourge)\The Lich King (Lord of the Scourge)')
MODEL_FILE = 'TheLichKingOriginalTeamC.mdx'      # Warcraft III look, team colour (the "playable hero" variant)
MODEL_FILE_LK = 'TheLichKingOfficialTeamC.mdx'   # the Lich King after the trial

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, ALT, HERO_NAME = 'H0LK', 'H0LJ', 'Lich King'
DUMMY = 'h0I0'                      # heroes7's instant dummy
Q, W, E, R = 'A0L1', 'A0L2', 'A0L3', 'A0L4'
HUNGER, WILL, HUNGER2, WILL2, MORPH, CHILL, STUN, LUST = 'A0L5', 'A0L6', 'A0L7', 'A0L8', 'A0L9', 'A0LA', 'A0LB', 'A0LC'
B_CHILL = 'B0L1'
BOSS, FLAME, VASHJ, KAEL, GHOUL = 'n1L1', 'n1L2', 'n1L3', 'n1L4', 'n1L5'
NAGA1, NAGA2, ELF1, ELF2 = 'nmyr', 'nnsw', 'hspt', 'nbel'

MODEL_PATH = 'war3mapImported' + B1 + 'TheLichKing.mdx'
MODEL_PATH_LK = 'war3mapImported' + B1 + 'TheLichKingOfficial.mdx'
_ASSETS = 'assets'
# key -> (asset folder, Classic variant folder, icon name)
ICONS = {
    'hero': ('Arthas Menethil - The Lich King (Unit  Hero)', 'The Lich King for Warcraft III Classic', 'TheLichKing'),
    'hunger': ('Frostmourne Hungers - The Lich King (Spell  Item)', 'Frostmourne Hungers for Warcraft III Classic', 'FrostmourneHungers'),
    'blast': ('Howling Blast - The Lich King (Spell  Ability)', 'Howling Blast for Warcraft III Classic', 'HowlingBlast'),
    'army': ('Army Of The Dead - The Lich King (Unit  Ability)', 'Army Of The Dead for Warcraft III Classic', 'ArmyOfTheDead'),
}
TAVERN_HEROES = 'Nalc,Ntin,Nfir,Nngs,Nbrn,Npbm,Nplh,Nbst'


def btn(name):
    return P + 'BTN%s.blp' % name


ICON_HERO = btn('TheLichKing')

# ---------------------------------------------------------------------------------------------- numbers
STATS = [('ustr', 0, 27), ('uagi', 0, 14), ('uint', 0, 20), ('ustp', 2, 3.2), ('uagp', 2, 1.5), ('uinp', 2, 2.2),
         ('upra', 3, 'STR'), ('ua1b', 0, 4), ('udef', 0, 5)]
CHILL_T, CLEAVE_EVERY, CLEAVE_K, CLEAVE_R = 2.0, 4, 0.50, 250.0
GROW, GROW_CAP, GROW_CAP_LK, GROW_R = 2, 40, 60, 900.0
ARMY_K, ARMY_K_LK, FREEZE_EVERY = 0.15, 0.30, 5
Q_DMG, Q_R, Q_RANGE, Q_CD, Q_MANA = (150, 250, 350), 300.0, 900.0, 9, (90, 100, 110)
W_DMG, W_K, W_R, W_TIME, W_DR, W_CD, W_MANA = (15, 22, 30), 0.10, 600.0, 6.0, 0.20, (18, 16, 14), 100
E_DMG, E_ROOT, E_RANGE, E_CD, E_MANA, E_T, E_HEAL, E_STR_CAP = (150, 250, 350), (1.5, 2.0, 2.5), 600.0, 12, (90, 100, 110), 3.0, 0.15, 20
R_DMG, R_K, R_R, R_RISE_T, R_GHOUL_T, R_GHOULS, R_ARMY, R_CD, R_MANA = 400, 2.0, 800.0, 10.0, 40.0, 12, 1200.0, 120, 200
# chill levels of CHILL: (move, attack, seconds)  1 attacks (his and his army's), 2 Howling Blast, 3 Remorseless Winter
CHILLS = [(0.25, 0.15, CHILL_T), (0.40, 0.15, 3.0), (0.50, 0.25, 1.0)]
# stun levels of STUN: (units, heroes)  1 Fury of Frostmourne, 2 the Lich King's army freeze, 3 Illidan's Flame Crash
STUNS = [(1.5, 1.0), (0.5, 0.5), (1.0, 0.75)]

STR_LINE = '|n|n|cff80c0ffGrows with Strength.|r'
CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'ANcl', 0, 'Q', 'Howling Blast', btn('HowlingBlast'), 3, list(Q_MANA), [Q_CD] * 3,
         ['A blast of icy wind: %d plus 1 x strength damage to every enemy within %d of the target point; they are '
          'chilled for 3 seconds (-40%% movement speed, -15%% attack speed).' % (Q_DMG[i], Q_R) + STR_LINE + CD % Q_CD
          for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'blizzard', 'aare': Q_R, 'aran': Q_RANGE,
          'aani': 'spell'}),
        (W, 'ANcl', 1, 'W', 'Remorseless Winter', btn('Blizzard'), 3, [W_MANA] * 3, list(W_CD),
         ['A winter storm rages around the Lich King for %d seconds: every half second %d plus %.1f x strength damage '
          'to every enemy within %d, who are slowed by 50%%. In the storm he takes %d%% less damage.'
          % (W_TIME, W_DMG[i], W_K, W_R, W_DR * 100) + STR_LINE + CD % W_CD[i] for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'thunderclap', 'aani': 'spell'}),
        (E, 'ANcl', 2, 'E', 'Harvest Soul', btn('DarkRitual'), 3, list(E_MANA), [E_CD] * 3,
         ['Frostmourne reaches for an enemy\'s soul: %d plus 1 x strength damage, and it is rooted for %.4g seconds. '
          'If it dies within %d seconds the Lich King heals %d%% of his life and gains 1 strength for good (at most '
          '%d).' % (E_DMG[i], E_ROOT[i], E_T, E_HEAL * 100, E_STR_CAP) + STR_LINE + CD % E_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'frostnova', 'aran': E_RANGE,
          'atar': UNIT_TARGET, 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Fury of Frostmourne', btn('FrostMourne'), 1, [R_MANA], [R_CD],
         ['Frostmourne unleashes its fury: %d plus %d x strength damage to every enemy within %d, frozen for 1.5 '
          'seconds (heroes 1). Enemy units that die within %d seconds rise as his ghouls for %d seconds (at most %d). '
          'His undead army within %d gets +30%% attack speed for 10 seconds.'
          % (R_DMG, R_K, R_R, R_RISE_T, R_GHOUL_T, R_GHOULS, R_ARMY) + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'stomp', 'aani': 'spell'}),
    ]


HUNGER_TIP = ('Frostmourne Hungers', 'His attacks chill the enemy for %d seconds (-25%% movement speed, -15%% attack '
              'speed), and every %dth attack cleaves %d%% of its damage to the enemies within %d. Each enemy hero that '
              'dies within %d of him feeds Frostmourne: +%d base damage for good (at most +%d).'
              '|n|n|cff80c0ffIllidan waits at the Frozen Throne: he comes at level 10.|r'
              % (CHILL_T, CLEAVE_EVERY, CLEAVE_K * 100, CLEAVE_R, GROW_R, GROW, GROW_CAP))
HUNGER2_TIP = ('Frostmourne Hungers', 'As before, but Frostmourne feeds up to +%d base damage.' % GROW_CAP_LK)
WILL_TIP = ('Will of the Lich King', 'While he lives, the attacks of his own undead units (not heroes) chill their '
            'enemies and deal %d%% more damage to chilled enemies (more with his Shards of Domination).'
            % (ARMY_K * 100))
WILL2_TIP = ('Will of the Lich King', 'The Lich King commands: his undead units deal %d%% more damage to chilled '
             'enemies, and every %dth hit of each freezes its enemy for 0.5 seconds.' % (ARMY_K_LK * 100, FREEZE_EVERY))

# (id, base, name, levels, {field: value or [per level]})
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T4'
RR = dict(prefix='LK', state_key=0, is_hero='LK_IsLk', start='LK_Start(h, false)', boss='Illidan',
          hero='the Lich King')

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, 'Shard of Domination'),
    (HUNGER, 'ACev', HUNGER_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('FrostmourneHungers'), 'abpx': 1, 'abpy': 1,
                                        'atp1': HUNGER_TIP[0], 'aub1': HUNGER_TIP[1]}),
    (HUNGER2, 'ACev', HUNGER2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('FrostmourneHungers'), 'abpx': 1, 'abpy': 1,
                                          'atp1': HUNGER2_TIP[0], 'aub1': HUNGER2_TIP[1]}),
    (WILL, 'ACev', WILL_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('ArmyOfTheDead'), 'abpx': 2, 'abpy': 1,
                                    'atp1': WILL_TIP[0], 'aub1': WILL_TIP[1]}),
    (WILL2, 'ACev', WILL2_TIP[0], 1, {'Eev1': 0.0, 'aart': btn('ArmyOfTheDead'), 'abpx': 2, 'abpy': 1,
                                      'atp1': WILL2_TIP[0], 'aub1': WILL2_TIP[1]}),
    (MORPH, 'ANrg', 'Take the Throne', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                           'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': ICON_HERO,
                                           'abpx': 3, 'abpy': 1, 'atp1': 'Take the Throne'}),
    (CHILL, 'Aslo', 'Lich King (chill)', len(CHILLS), {
        'Slo1': [c[0] for c in CHILLS], 'Slo2': [c[1] for c in CHILLS], 'adur': [c[2] for c in CHILLS],
        'ahdu': [c[2] for c in CHILLS], 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'abuf': B_CHILL, 'amat': '',
        'amsp': 5000, 'atar': UNIT_TARGET}),
    (STUN, 'AHtb', 'Lich King (freeze)', len(STUNS), {
        'Htb1': 0.0, 'adur': [s[0] for s in STUNS], 'ahdu': [s[1] for s in STUNS], 'aran': 99999.0, 'amcs': 0,
        'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (LUST, 'Ablo', 'Fury of Frostmourne (army)', 1, {
        'Blo1': 0.30, 'Blo2': 0.0, 'Blo3': 0.0, 'adur': 10.0, 'ahdu': 10.0, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
        'atar': 'air,ground,friend,self,vulnerable,invulnerable,organic,mechanical,hero,nonhero'}),
]
NEW_BUFFS = [
    ('Bfro', B_CHILL, [('fnam', 3, 'Chilled'), ('ftip', 3, 'Chilled'), ('fart', 3, btn('Frost')),
                       ('fube', 3, 'Chilled by the Lich King: slower movement and attacks.')]),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - the scale of Thrall (nazgrim.py)
TIERS = [(0, 2000, 50, 60, 1.0, 3), (50, 2500, 70, 80, 1.2, 5), (100, 3000, 70, 80, 1.5, 6),
         (150, 3500, 90, 100, 1.8, 8), (200, 4500, 120, 140, 2.5, 12), (250, 5000, 180, 200, 3.0, 18),
         (300, 10000, 250, 300, 5.0, 38)]
BASE_COOLDOWN = 1.8
BOSS_FLAME = [100, 140, 180, 230, 300, 400, 600]        # Flame Crash: every 8 s on his spot, 250, stun 1 s
BOSS_EYE = [0, 0, 120, 160, 220, 300, 450]              # Eye Blast from tier III: every 12 s, a line of 8 bursts
AZZINOTH = [None, None, None, None, (1500, 40), (2000, 55), (3500, 90)]   # 2 Flames of Azzinoth from tier V
NAGA_FROM, ELVES_FROM, LIEUT_HP, LIEUT_DMG = 2, 4, 4000, 75   # naga from III, blood elves from V, Vashj + Kael at VII
DEMON_AS, DEMON_DMG = 1.3, 1.25                         # Illidan's demon form at half life
FLAME_R, EYE_N, EYE_STEP, EYE_R = 250.0, 8, 150.0, 150.0
LINES = [   # (Illidan appears, Illidan defeated)
    ('So the Scourge sends a prince with a borrowed sword. Turn back, Arthas.',
     'You have only begun to understand that blade...'),
    ('A handful of walking corpses. Your master must be desperate.',
     'The Throne may yet be yours. Keeping it is another matter.'),
    ('Naga, to me! The ice will crack before we do.',
     'Cold... I feel it in my bones.'),
    ('Your dead fill the glacier, death knight. They will thaw with you.',
     'Even my hatred cannot burn through this cold.'),
    ('Kael\'thas, now! Burn this rotting army to ash!',
     'You were always the stronger prince, Arthas...'),
    ('I have fought the Legion itself. Your Scourge is nothing to me!',
     'I will not... kneel...'),
    ('Vashj! Kael! Everything we have - here, at the Throne!',
     'It is over. The Throne is yours... Lich King.'),
]
FIGHT_LINES = {
    'reply': 'Frostmourne hungers, Illidan.',
    'demon': 'You will face what I truly am!',
    'n50': 'Your demon blood will freeze like any other.',
    'flame': 'Burn!',
    'withdraw': 'Crawl back to your grave, death knight. I will be here.',
    'return': 'Risen again? Then so is the fight.',
    'ascend': 'The Helm is mine. Now every dead thing answers to one king.',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: strength, all stats; army: more damage on chilled enemies, life steal)
ITEMS = [
    ('I1L1', 'Shard of Domination (I)',   'BTNIceShard',   0.05, 0.0, 0.10, 0.00),
    ('I1L2', 'Shard of Domination (II)',  'BTNGem',        0.10, 0.0, 0.15, 0.00),
    ('I1L3', 'Shard of Domination (III)', 'BTNRune',       0.15, 0.0, 0.20, 0.00),
    ('I1L4', 'Shard of Domination (IV)',  'BTNSoulGem',    0.20, 0.0, 0.25, 0.00),
    ('I1L5', 'Shard of Domination (V)',   'BTNGlyph',      0.25, 0.0, 0.30, 0.00),
    ('I1L6', 'Shard of Domination (VI)',  'BTNOrbOfFrost', 0.30, 0.0, 0.35, 0.00),
    ('I1L7', 'Helm of Domination',        'BTNHelmutPurple', 0.0, 0.50, 0.50, 0.15),
]
HELM = ITEMS[-1][0]


def _item_text(it):
    (iid, name, icon, st, al, cold, steal) = it
    own = ('+%.2g Strength' % st) if st else ('+%.2g to all attributes' % al)
    army = '+%d%% damage to chilled enemies' % round(cold * 100)
    if steal:
        army += ', %d%% life steal' % round(steal * 100)
    return ['|cff80c0ffThe bearer:|r %s per food its owner uses (follows the food).' % own,
            '|cff80c0ffThe undead army|r of a player with the Lich King (units, not heroes; the best item of the '
            'player counts): %s.' % army]


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffffcc00%s|r' if iid == HELM else '|cff80c0ff%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cff80c0ffLeft behind by Illidan at the Frozen Throne.|r'), ('ides', 3, body),
            ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


# ---------------------------------------------------------------------------------------------- files
def _icon_file(key, dis=False):
    folder, variant, name = ICONS[key]
    return os.path.join(MODEL_DIR, _ASSETS, folder, variant, ('DISBTN' if dis else 'BTN') + name + '.blp')


def load():
    """read the download (as data); None if anything is missing"""
    need = [os.path.join(MODEL_DIR, MODEL_FILE), os.path.join(MODEL_DIR, MODEL_FILE_LK)] + \
        [_icon_file(k, d) for k in ICONS for d in (False, True)]
    if not all(os.path.isfile(p) for p in need):
        return None
    lk = {}
    for key, fn in (('model', MODEL_FILE), ('model_lk', MODEL_FILE_LK)):
        with open(os.path.join(MODEL_DIR, fn), 'rb') as fh:
            lk[key] = fh.read()
        if lk[key][:4] != b'MDLX':
            return None
    return lk


def files(lk):
    out = {MODEL_PATH: lk['model'], MODEL_PATH_LK: lk['model_lk']}
    for key, (folder, variant, name) in ICONS.items():
        for dis in (False, True):
            with open(_icon_file(key, dis), 'rb') as fh:
                data = fh.read()
            out[(PD + 'DISBTN%s.blp' if dis else P + 'BTN%s.blp') % name] = data
    return out


def prepare_terrain(t):
    """the old kit froze the ground with Northrend tiles; the new one does not"""
    return False


# ---------------------------------------------------------------------------------------------- object data
INT_TYPES = ('channelType', 'channelFlags', 'silenceFlags', 'morphFlags', 'attackBits', 'bool', 'int')


def ability_entries(spell_list, new_abilities):
    """w3a entries for a hero's learnable spells and helper abilities (shared with elune.py)"""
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
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in spell_list:
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('alev', levels), F('aher', 1),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
              F('aart', art), F('arar', art), F('arut', tips[0].split('|n')[0])]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v[0] if isinstance(v, list) else v))
        for lv in range(1, levels + 1):
            ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
            ms.append(F('aub1', tips[lv - 1], lv))
            ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            for fid, v in fields.items():
                if leveled(fid):
                    ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in new_abilities:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            if not leveled(fid):
                assert not isinstance(vals, list), (nid, fid)
                ms.append(F(fid, vals))
            else:
                vals = vals if isinstance(vals, list) else [vals] * levels
                assert len(vals) == levels, (nid, fid)
                ms += [F(fid, v, lv) for lv, v in enumerate(vals, 1)]
        out.append((base, nid, ms))
    return out


def w3a_entries(lk=None):
    return ability_entries(spells(), NEW_ABILITIES)


def w3h_entries(lk=None):
    return list(NEW_BUFFS)


def _hero_mods(alt):
    sp = spells()
    names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
    mods = [
        ('upro', 3, 'Arthas'), ('uico', 3, ICON_HERO), ('ussi', 3, ICON_HERO),
        ('umdl', 3, (MODEL_PATH_LK if alt else MODEL_PATH)[:-4] + '.mdl'), ('usca', 1, 1.0),
        ('uhab', 3, ','.join(s[0] for s in sp)),
        ('uabi', 3, 'AInv,' + (HUNGER2 + ',' + WILL2 if alt else HUNGER + ',' + WILL)), ('ufoo', 0, 5),
        ('urac', 3, 'undead'), ('ua1t', 3, 'hero'), ('umvs', 0, 300),
    ] + STATS
    if alt:
        mods += [('unam', 3, 'Lord of the Scourge'), ('utip', 3, 'The Lich King'),
                 ('utub', 3, 'Arthas took the Helm of Domination at the Frozen Throne: he and the Lich King are one.'
                             '|n|nSpells: ' + names + '.')]
    else:
        mods += [('unam', 3, HERO_NAME), ('utip', 3, 'Hire |cff9370dbThe Lich King|r'),
                 ('utub', 3, 'Arthas Menethil, the death knight who carries Frostmourne north to the Frozen Throne. A '
                             'melee fighter of frost: his blade chills and grows on the souls of heroes, and his '
                             'undead army chills with him. At level 10 Illidan bars the way to the Throne - beat him '
                             'and Arthas becomes the Lich King.|n|nSpells: ' + names + '.'),
                 ('ubpx', 0, 3), ('ubpy', 0, 0)]       # top-right button of the tavern (the 8 others use rows 2-3)
    return mods


def units(lk=None):
    t0 = TIERS[0]
    boss = [
        ('unam', 3, 'Illidan Stormrage'), ('utip', 3, 'Illidan Stormrage'), ('upro', 3, 'Illidan'),
        ('ides', 3, 'Illidan Stormrage bars the way to the Frozen Throne. He comes to test Arthas at level 10.'),
        ('uico', 3, btn('EvilIllidan')), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'demon'),
        ('umdl', 3, B1.join(('units', 'nightelf', 'EvilIllidan', 'IllidanEvil.mdl'))), ('usca', 1, 1.25),
        ('uhpm', 0, t0[1]), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, t0[2] - 1), ('ua1d', 0, 1), ('ua1s', 0, t0[3] - t0[2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'), ('ua1r', 0, 128),
        ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),  # one weapon: nbal's weapon 1 hits air only
        ('uacq', 2, 900.0), ('udef', 0, t0[5]), ('udty', 3, 'large'), ('umvs', 0, 320),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    flame = [('unam', 3, 'Flame of Azzinoth'), ('utip', 3, 'Flame of Azzinoth'), ('uabi', 3, ''), ('upgr', 3, ''),
             ('urac', 3, 'demon'), ('ufoo', 0, 0), ('uclr', 0, 120), ('uclg', 0, 255), ('uclb', 0, 90),
             ('usca', 1, 1.3), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('ulev', 0, 8)]
    vashj = [('unam', 3, 'Lady Vashj'), ('utip', 3, 'Lady Vashj'), ('uabi', 3, ''), ('upgr', 3, ''),
             ('umdl', 3, B1.join(('units', 'naga', 'LadyVashj', 'LadyVashj.mdl'))), ('usca', 1, 1.1),
             ('uico', 3, btn('NagaSeaWitch')), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
             ('ulev', 0, 9)]
    kael = [('unam', 3, "Prince Kael'thas"), ('utip', 3, "Prince Kael'thas"), ('uabi', 3, ''), ('upgr', 3, ''),
            ('umdl', 3, B1.join(('units', 'human', 'Kael', 'Kael.mdl'))), ('usca', 1, 1.1),
            ('uico', 3, btn('HeroBloodElfPrince')), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
            ('ulev', 0, 9)]
    ghoul = [('unam', 3, 'Risen Ghoul'), ('utip', 3, 'Risen Ghoul'), ('ufoo', 0, 0), ('upgr', 3, ''),
             ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('uclr', 0, 170), ('uclg', 0, 210), ('uclb', 0, 255)]
    return [('Uear', HERO, _hero_mods(False)), ('Uear', ALT, _hero_mods(True)), ('nbal', BOSS, boss),
            ('nlv3', FLAME, flame), ('nnsw', VASHJ, vashj), ('nbel', KAEL, kael), ('ugho', GHOUL, ghoul)]


def tavern_original(extra=(HERO,)):
    """standard tavern: the 8 neutral heroes + the custom ones"""
    return ('ntav', [('useu', 3, ','.join([TAVERN_HEROES] + list(extra)))])


# ---------------------------------------------------------------------------------------------- JASS
def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _fx(*p):
    return BS.join(p)


def _data():
    L = ['function LK_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        ah, ad = AZZINOTH[t] or (0, 0)
        L.append('    set LK_TFood[%d] = %d\n    set LK_THp[%d] = %d\n    set LK_TDmin[%d] = %d\n    set LK_TDmax[%d] = %d\n'
                 '    set LK_TCd[%d] = %.4f\n    set LK_TArm[%d] = %d\n    set LK_TFlame[%d] = %d.0\n'
                 '    set LK_TEye[%d] = %d.0\n    set LK_TAzHp[%d] = %d\n    set LK_TAzDmg[%d] = %d\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm, t, BOSS_FLAME[t],
                    t, BOSS_EYE[t], t, ah, t, ad))
        a, b = LINES[t]
        L.append('    set LK_LIn[%d] = "%s"\n    set LK_LOut[%d] = "%s"\n' % (t, _jstr(a), t, _jstr(b)))
    for k, (iid, name, icon, st, al, cold, steal) in enumerate(ITEMS):
        L.append("    set LK_IId[%d] = '%s'\n    set LK_IName[%d] = \"%s\"\n    set LK_IStr[%d] = %.3f\n"
                 "    set LK_IAll[%d] = %.3f\n    set LK_ICold[%d] = %.3f\n    set LK_ISteal[%d] = %.3f\n"
                 % (k, iid, k, _jstr(name), k, st, k, al, k, cold, k, steal))
    for k in range(3):
        L.append('    set LK_QDmg[%d] = %d.0\n    set LK_WDmg[%d] = %d.0\n    set LK_EDmg[%d] = %d.0\n'
                 '    set LK_ERoot[%d] = %.2f\n'
                 % (k + 1, Q_DMG[k], k + 1, W_DMG[k], k + 1, E_DMG[k], k + 1, E_ROOT[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


GLOBALS = '''    // ---- The Lich King (lichking.py)
    hashtable LK_HT = null
    group LK_G = null
    group LK_Bear = null
    group LK_Adds = null
    group LK_Roots = null
    group LK_Keep = null
    group LK_Enum = null
    trigger LK_TrgDie = null
    boolean LK_Busy = false
    real LK_Clock = 0.0
    unit LK_Cur = null
    unit LK_Dead = null
    player LK_TestP = null
    integer LK_TestMode = 0
    integer LK_N = 0
    integer array LK_PK
    unit array LK_PC
    real array LK_PX
    real array LK_PY
    real array LK_PT
    real array LK_PD
    effect array LK_PF
    boolean array LK_Lead
    boolean array LK_Won
    real array LK_WCold
    real array LK_WSteal
    integer array LK_TFood
    integer array LK_THp
    integer array LK_TDmin
    integer array LK_TDmax
    real array LK_TCd
    integer array LK_TArm
    real array LK_TFlame
    real array LK_TEye
    integer array LK_TAzHp
    integer array LK_TAzDmg
    string array LK_LIn
    string array LK_LOut
    integer array LK_IId
    string array LK_IName
    real array LK_IStr
    real array LK_IAll
    real array LK_ICold
    real array LK_ISteal
    real array LK_QDmg
    real array LK_WDmg
    real array LK_EDmg
    real array LK_ERoot
'''

JASS = r'''//===========================================================================
//  The Lich King (lichking.py): Frostmourne Hungers, Will of the Lich King, his spells, the trial of the Frozen
//  Throne (Illidan), the Shards of Domination
//  Hashtable LK_HT, by unit handle:
//    Lich King 0 trial state (0 none, 1 fight, 2 done (morph), 3 waiting for him to rise, 4 ceremony, 5 ceremony when
//              he rises), 1 Illidan, 2 ceremony seconds, 3 fight seconds, 4 lines said (bits), 5 attack counter,
//              6 Frostmourne bonus damage, 7 morph done, 8 base damage before the morph, 10 Remorseless Winter until,
//              11 its level, 12 strength from Harvest Soul, 13 Fury until, 14 ghouls raised, 15 winter effect,
//              16 Lich King weapon effect, 40-42 stats given by his items
//    any unit  70 chilled until, 71 next chill cast, 72 army hit counter, 73 rooted until, 74 root effect,
//              75 Harvest Soul until, 76 its Lich King
//    Illidan   50 the Lich King, 51 tier; adds: 50 the Lich King
//  pending list (LK_P*): kind 1 Flame Crash, 2 Eye Blast burst
//===========================================================================
@DATA@
function LK_IsLk takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function LK_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u)
endfunction

function LK_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

function LK_Dummy takes player p, real x, real y, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function LK_Stun takes player p, unit u, integer lv returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(LK_Dummy(p, GetUnitX(u), GetUnitY(u), '@STUN@', lv), "thunderbolt", u)
        call DestroyEffect(AddSpecialEffectTarget("@FREEZE@", u, "chest"))
    endif
endfunction

// spell damage of this script (the damage handler must not take it for an attack)
function LK_Dmg takes unit s, unit u, real amt returns nothing
    set LK_Busy = true
    call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set LK_Busy = false
endfunction

function LK_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function LK_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

// Illidan speaks green, the Lich King blue: chat to everyone and floating text over the speaker
function LK_SayI takes unit u, string s returns nothing
    call Msg("|cff60ff60Illidan:|r \"" + s + "\"")
    call LK_Float(u, s, 96, 255, 96)
endfunction

function LK_SayL takes unit u, string s returns nothing
    call Msg("|cff80c0ffArthas:|r \"" + s + "\"")
    call LK_Float(u, s, 128, 192, 255)
endfunction

//---------------------------------------------------------------- chill and root
function LK_Cold takes unit u returns boolean
    return LK_Clock < LoadReal(LK_HT, GetHandleId(u), 70) or GetUnitAbilityLevel(u, '@BCHILL@') > 0 or GetUnitAbilityLevel(u, 'Bfro') > 0
endfunction

// chill u (level lv of CHILL); a cast at most every 0.75 s per unit unless hard (the spells)
function LK_Chill takes unit c, unit u, integer lv, real dur, boolean hard returns nothing
    local integer k = GetHandleId(u)
    if GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_STRUCTURE) or IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
        return
    endif
    if LoadReal(LK_HT, k, 70) < LK_Clock + dur then
        call SaveReal(LK_HT, k, 70, LK_Clock + dur)
    endif
    if hard or LK_Clock >= LoadReal(LK_HT, k, 71) then
        call SaveReal(LK_HT, k, 71, LK_Clock + 0.75)
        call IssueTargetOrder(LK_Dummy(GetOwningPlayer(c), GetUnitX(u), GetUnitY(u), '@CHILL@', lv), "slow", u)
    endif
endfunction

function LK_Root takes unit u, real dur returns nothing
    local integer k = GetHandleId(u)
    if GetWidgetLife(u) <= 0.405 or IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        return
    endif
    call SetUnitPropWindow(u, 0.0)
    if LoadReal(LK_HT, k, 73) < LK_Clock + dur then
        call SaveReal(LK_HT, k, 73, LK_Clock + dur)
    endif
    if LoadEffectHandle(LK_HT, k, 74) == null then
        call SaveEffectHandle(LK_HT, k, 74, AddSpecialEffectTarget("@ROOTFX@", u, "origin"))
    endif
    call GroupAddUnit(LK_Roots, u)
endfunction

function LK_RootEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or LK_Clock >= LoadReal(LK_HT, k, 73) then
        call GroupRemoveUnit(LK_Roots, u)
        if GetUnitTypeId(u) != 0 then
            call SetUnitPropWindow(u, GetUnitDefaultPropWindow(u) * bj_DEGTORAD)
        endif
        if LoadEffectHandle(LK_HT, k, 74) != null then
            call DestroyEffect(LoadEffectHandle(LK_HT, k, 74))
            call RemoveSavedHandle(LK_HT, k, 74)
        endif
    endif
    set u = null
endfunction

// d to every foe of c within r of (x, y); chill level cl (0: none) for ct seconds; returns the count
function LK_Area takes unit c, real x, real y, real r, real d, integer cl, real ct returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if LK_Foe(u, GetOwningPlayer(c)) then
            call LK_Dmg(c, u, d)
            set n = n + 1
            if cl > 0 then
                call LK_Chill(c, u, cl, ct, cl != 3)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

//---------------------------------------------------------------- pending strikes (every 0.05 s)
function LK_Add takes integer kind, unit c, real x, real y, real t, real d, effect f returns nothing
    if LK_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set LK_PK[LK_N] = kind
    set LK_PC[LK_N] = c
    set LK_PX[LK_N] = x
    set LK_PY[LK_N] = y
    set LK_PT[LK_N] = t
    set LK_PD[LK_N] = d
    set LK_PF[LK_N] = f
    set LK_N = LK_N + 1
endfunction

function LK_Land takes integer i returns nothing
    local unit c = LK_PC[i]
    local real x = LK_PX[i]
    local real y = LK_PY[i]
    local group g
    local unit u
    call DestroyEffect(LK_PF[i])
    if GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 then
        set c = null
        return
    endif
    if LK_PK[i] == 1 then
        call LK_Fx("@FLAMEFX@", x, y, 1.3, 120, 255, 90)
        call LK_Fx("@FIREBOOM@", x, y, 1.0, 120, 255, 90)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, @FLAME_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if LK_Foe(u, GetOwningPlayer(c)) then
                call LK_Dmg(c, u, LK_PD[i])
                call LK_Stun(GetOwningPlayer(c), u, 3)
            endif
        endloop
        call DestroyGroup(g)
    else
        call LK_Fx("@EYEFX@", x, y, 1.4, 120, 255, 90)
        call LK_Area(c, x, y, @EYE_R@, LK_PD[i], 0, 0.0)
    endif
    set g = null
    set u = null
    set c = null
endfunction

function LK_Fast takes nothing returns nothing
    local integer i = 0
    set LK_Clock = LK_Clock + 0.05
    loop
        exitwhen i >= LK_N
        set LK_PT[i] = LK_PT[i] - 0.05
        if LK_PT[i] <= 0.0 then
            call LK_Land(i)
            set LK_N = LK_N - 1
            set LK_PK[i] = LK_PK[LK_N]
            set LK_PC[i] = LK_PC[LK_N]
            set LK_PX[i] = LK_PX[LK_N]
            set LK_PY[i] = LK_PY[LK_N]
            set LK_PT[i] = LK_PT[LK_N]
            set LK_PD[i] = LK_PD[LK_N]
            set LK_PF[i] = LK_PF[LK_N]
            set LK_PC[LK_N] = null
            set LK_PF[LK_N] = null
        else
            set i = i + 1
        endif
    endloop
    call ForGroup(LK_Roots, function LK_RootEach)
endfunction

//---------------------------------------------------------------- attacks: Frostmourne Hungers, Will of the Lich King
function LK_Cleave takes unit s, unit v, real amt returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), @CLEAVE_R@, null)
    set LK_Busy = true
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != v and LK_Foe(u, GetOwningPlayer(s)) and not IsUnitType(u, UNIT_TYPE_FLYING) then
            call UnitDamageTarget(s, u, amt, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call DestroyEffect(AddSpecialEffectTarget("@CLEAVEFX@", u, "chest"))
        endif
    endloop
    set LK_Busy = false
    call DestroyGroup(g)
    set g = null
endfunction

function LK_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local player p
    local integer pid
    local integer k
    local integer n
    local real steal
    // Remorseless Winter: he takes less damage in his storm
    if LK_IsLk(v) and LK_Clock < LoadReal(LK_HT, GetHandleId(v), 10) then
        set d = d * (1.0 - @W_DR@)
        call BlzSetEventDamage(d)
    endif
    if LK_Busy or d <= 0.0 or s == null or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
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
    if LK_IsLk(s) then
        call LK_Chill(s, v, 1, @CHILL_T@, false)
        set n = LoadInteger(LK_HT, k, 5) + 1
        if n >= @CLEAVE_EVERY@ then
            set n = 0
            call LK_Cleave(s, v, d * @CLEAVE_K@)
        endif
        call SaveInteger(LK_HT, k, 5, n)
    elseif LK_Lead[pid] and IsUnitRace(s, RACE_UNDEAD) and not IsUnitType(s, UNIT_TYPE_HERO) and not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
        set steal = 0.0
        if LK_Cold(v) then
            if LK_Won[pid] then
                set d = d * (1.0 + @ARMY_K_LK@ + LK_WCold[pid])
            else
                set d = d * (1.0 + @ARMY_K@ + LK_WCold[pid])
            endif
            set steal = LK_WSteal[pid]
            call BlzSetEventDamage(d)
        endif
        call LK_Chill(s, v, 1, @CHILL_T@, false)
        if LK_Won[pid] then
            set n = LoadInteger(LK_HT, k, 72) + 1
            if n >= @FREEZE_EVERY@ then
                set n = 0
                call LK_Stun(p, v, 2)
            endif
            call SaveInteger(LK_HT, k, 72, n)
        endif
        if steal > 0.0 and GetWidgetLife(s) > 0.405 then
            call SetWidgetLife(s, GetWidgetLife(s) + d * steal)
        endif
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- spells
function LK_CastQ takes unit c returns nothing
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer lv = GetUnitAbilityLevel(c, '@Q@')
    call LK_Fx("@NOVA@", x, y, 1.6, 255, 255, 255)
    call LK_Fx("@BLIZ@", x, y, 1.2, 255, 255, 255)
    call LK_Area(c, x, y, @Q_R@, LK_QDmg[lv] + LK_Str(c), 2, 3.0)
endfunction

function LK_CastW takes unit c returns nothing
    local integer k = GetHandleId(c)
    call SaveReal(LK_HT, k, 10, LK_Clock + @W_TIME@)
    call SaveInteger(LK_HT, k, 11, GetUnitAbilityLevel(c, '@W@'))
    if LoadEffectHandle(LK_HT, k, 15) == null then
        call SaveEffectHandle(LK_HT, k, 15, AddSpecialEffectTarget("@WINTERFX@", c, "origin"))
    endif
    call LK_Fx("@NOVA@", GetUnitX(c), GetUnitY(c), 2.0, 200, 230, 255)
endfunction

function LK_CastE takes unit c, unit t returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@E@')
    local integer kt
    if t == null or not LK_Foe(t, GetOwningPlayer(c)) then
        return
    endif
    set kt = GetHandleId(t)
    call DestroyEffect(AddSpecialEffectTarget("@SOUL@", t, "origin"))
    call SaveReal(LK_HT, kt, 75, LK_Clock + @E_T@)
    call SaveUnitHandle(LK_HT, kt, 76, c)
    call LK_Root(t, LK_ERoot[lv])
    call LK_Dmg(c, t, LK_EDmg[lv] + LK_Str(c))
endfunction

function LK_LustEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetOwningPlayer(u) == GetOwningPlayer(LK_Cur) and IsUnitRace(u, RACE_UNDEAD) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0 then
        call IssueTargetOrder(LK_Dummy(GetOwningPlayer(u), GetUnitX(u), GetUnitY(u), '@LUST@', 1), "bloodlust", u)
    endif
    set u = null
endfunction

function LK_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    local group g = CreateGroup()
    local unit u
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    call LK_Fx("@NOVA@", x, y, 3.0, 200, 230, 255)
    call LK_Fx("@SHOCK@", x, y, 2.0, 140, 200, 255)
    call GroupEnumUnitsInRange(g, x, y, @R_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if LK_Foe(u, GetOwningPlayer(c)) then
            call LK_Dmg(c, u, @R_DMG@ + @R_K@ * LK_Str(c))
            call LK_Stun(GetOwningPlayer(c), u, 1)
        endif
    endloop
    call SaveReal(LK_HT, k, 13, LK_Clock + @R_RISE_T@)
    call SaveInteger(LK_HT, k, 14, 0)
    set LK_Cur = c
    call GroupEnumUnitsInRange(g, x, y, @R_ARMY@, null)
    call ForGroup(g, function LK_LustEach)
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function LK_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if LK_IsLk(c) then
        if id == '@Q@' then
            call LK_CastQ(c)
        elseif id == '@W@' then
            call LK_CastW(c)
        elseif id == '@E@' then
            call LK_CastE(c, GetSpellTargetUnit())
        elseif id == '@R@' then
            call LK_CastR(c)
        endif
    endif
    set c = null
endfunction

// every half second: Remorseless Winter
function LK_HalfEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer lv
    local real a
    if LoadEffectHandle(LK_HT, k, 15) != null then
        if LK_Clock >= LoadReal(LK_HT, k, 10) or GetWidgetLife(h) <= 0.405 then
            call DestroyEffect(LoadEffectHandle(LK_HT, k, 15))
            call RemoveSavedHandle(LK_HT, k, 15)
        else
            set lv = LoadInteger(LK_HT, k, 11)
            set a = GetRandomReal(0.0, 6.2832)
            call LK_Fx("@BLIZ@", GetUnitX(h) + GetRandomReal(100.0, @W_R@) * Cos(a), GetUnitY(h) + GetRandomReal(100.0, @W_R@) * Sin(a), 0.8, 255, 255, 255)
            call LK_Area(h, GetUnitX(h), GetUnitY(h), @W_R@, LK_WDmg[lv] + @W_K@ * LK_Str(h), 3, 1.0)
        endif
    endif
    set h = null
endfunction

function LK_Half takes nothing returns nothing
    call ForGroup(LK_G, function LK_HalfEach)
endfunction

//---------------------------------------------------------------- deaths: Harvest Soul, ghouls, Frostmourne feeds
function LK_FeedEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer cap = @GROW_CAP@
    local integer b
    if GetUnitTypeId(h) == '@ALT@' then
        set cap = @GROW_CAP_LK@
    endif
    set b = LoadInteger(LK_HT, k, 6)
    if GetWidgetLife(h) > 0.405 and b < cap and IsUnitEnemy(LK_Dead, GetOwningPlayer(h)) and IsUnitInRange(h, LK_Dead, @GROW_R@) then
        set b = IMinBJ(cap, b + @GROW@)
        call BlzSetUnitBaseDamage(h, BlzGetUnitBaseDamage(h, 0) + b - LoadInteger(LK_HT, k, 6), 0)
        call SaveInteger(LK_HT, k, 6, b)
        call DestroyEffect(AddSpecialEffectTarget("@SOUL@", h, "weapon"))
        call LK_Float(h, "Frostmourne +" + I2S(b), 128, 192, 255)
    endif
    set h = null
endfunction

function LK_RiseEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local unit g
    if LK_Dead != null and GetWidgetLife(h) > 0.405 and LK_Clock < LoadReal(LK_HT, k, 13) and LoadInteger(LK_HT, k, 14) < @R_GHOULS@ and IsUnitEnemy(LK_Dead, GetOwningPlayer(h)) and IsUnitInRange(h, LK_Dead, @R_ARMY@) then
        call SaveInteger(LK_HT, k, 14, LoadInteger(LK_HT, k, 14) + 1)
        set g = CreateUnit(GetOwningPlayer(h), '@GHOUL@', GetUnitX(LK_Dead), GetUnitY(LK_Dead), GetUnitFacing(LK_Dead))
        call UnitApplyTimedLife(g, 'BTLF', @R_GHOUL_T@)
        call DestroyEffect(AddSpecialEffectTarget("@ANIMATE@", g, "origin"))
        set LK_Dead = null
    endif
    set h = null
    set g = null
endfunction

function LK_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    local unit h = LoadUnitHandle(LK_HT, k, 76)
    local integer b
    // Harvest Soul
    if h != null and LK_Clock <= LoadReal(LK_HT, k, 75) and GetWidgetLife(h) > 0.405 then
        call SetWidgetLife(h, GetWidgetLife(h) + BlzGetUnitMaxHP(h) * @E_HEAL@)
        call DestroyEffect(AddSpecialEffectTarget("@SOUL@", h, "origin"))
        set b = LoadInteger(LK_HT, GetHandleId(h), 12)
        if b < @E_STR_CAP@ then
            call SaveInteger(LK_HT, GetHandleId(h), 12, b + 1)
            call SetHeroStr(h, GetHeroStr(h, false) + 1, true)
            call LK_Float(h, "+1 Strength", 128, 192, 255)
        endif
    endif
    if IsUnitType(u, UNIT_TYPE_HERO) then
        if not IsUnitIllusion(u) then
            set LK_Dead = u
            call ForGroup(LK_G, function LK_FeedEach)
        endif
    else
        if not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitTypeId(u) != '@GHOUL@' then
            set LK_Dead = u
            call ForGroup(LK_G, function LK_RiseEach)
        endif
        if LoadEffectHandle(LK_HT, k, 74) != null then
            call DestroyEffect(LoadEffectHandle(LK_HT, k, 74))
        endif
        call GroupRemoveUnit(LK_Roots, u)
        // the boss keeps its data: LK_OnBossDeath (its own trigger) may run after this one
        if GetUnitTypeId(u) != '@BOSS@' then
            call FlushChildHashtable(LK_HT, k)
        endif
    endif
    set LK_Dead = null
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- the Shards of Domination
// attribute bonus as a tracked delta on the hero's base stats (like nazgrim NZ_Stats)
function LK_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(LK_HT, id, 40)
    local integer da = a - LoadInteger(LK_HT, id, 41)
    local integer dn = n - LoadInteger(LK_HT, id, 42)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(LK_HT, id, 40, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(LK_HT, id, 41, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(LK_HT, id, 42, n)
    endif
endfunction

function LK_BearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(LK_Bear, u)
        set u = null
        return
    endif
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, LK_IId[i]) then
            set any = true
            set st = st + LK_IStr[i] * food
            set al = al + LK_IAll[i] * food
            if pid <= 11 then
                set LK_WCold[pid] = RMaxBJ(LK_WCold[pid], LK_ICold[i])
                set LK_WSteal[pid] = RMaxBJ(LK_WSteal[pid], LK_ISteal[i])
            endif
        endif
        set i = i + 1
    endloop
    call LK_Stats(u, R2I(st + al), R2I(al), R2I(al))
    if not any then
        call GroupRemoveUnit(LK_Bear, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- the trial of the Frozen Throne
function LK_AddUnit takes unit h, unit e, integer id, real a, integer hp, integer dmg returns nothing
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
    call SaveUnitHandle(LK_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(LK_Adds, n)
    call LK_Fx("@PORTAL@", x, y, 1.0, 120, 255, 90)
    call RemoveGuardPosition(n)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function LK_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(LK_HT, GetHandleId(u), 50) == LK_Cur then
        call GroupRemoveUnit(LK_Adds, u)
        call FlushChildHashtable(LK_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function LK_ClearAdds takes unit h returns nothing
    set LK_Cur = h
    call ForGroup(LK_Adds, function LK_ClearEach)
endfunction

function LK_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(LK_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null or GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(LK_Adds, u)
        call FlushChildHashtable(LK_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function LK_Start takes unit h, boolean again returns nothing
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
        if food >= LK_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(h)
        set y = GetUnitY(h)
    endif
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, LK_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(LK_THp[t]))
    call BlzSetUnitBaseDamage(e, LK_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, LK_TDmax[t] - LK_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, LK_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(LK_TArm[t]))
    call SaveUnitHandle(LK_HT, GetHandleId(e), 50, h)
    call SaveInteger(LK_HT, GetHandleId(e), 51, t)
    call TriggerRegisterUnitEvent(LK_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(LK_HT, k, 0, 1)
    call SaveUnitHandle(LK_HT, k, 1, e)
    call SaveInteger(LK_HT, k, 3, 0)
    call SaveInteger(LK_HT, k, 4, 0)
    call LK_Fx("@PORTAL@", x, y, 1.6, 120, 255, 90)
    call LK_Fx("@NOVA@", x, y, 1.5, 200, 230, 255)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    if t >= @NAGA_FROM@ then
        call LK_AddUnit(h, e, '@NAGA1@', a + 2.0, 0, 0)
        call LK_AddUnit(h, e, '@NAGA1@', a - 2.0, 0, 0)
        call LK_AddUnit(h, e, '@NAGA2@', a + 3.1416, 0, 0)
    endif
    if LK_TAzHp[t] > 0 then
        call LK_AddUnit(h, e, '@FLAME@', a + 1.2, LK_TAzHp[t], LK_TAzDmg[t])
        call LK_AddUnit(h, e, '@FLAME@', a - 1.2, LK_TAzHp[t], LK_TAzDmg[t])
    endif
    if t >= @NT@ - 1 then
        call LK_AddUnit(h, e, '@VASHJ@', a + 2.6, @LIEUT_HP@, @LIEUT_DMG@)
        call LK_AddUnit(h, e, '@KAEL@', a - 2.6, @LIEUT_HP@, @LIEUT_DMG@)
    endif
    call Msg("|cff60ff60Illidan|r bars the way to the Frozen Throne for " + GetPlayerName(p) + "'s Lich King (" + I2S(food) + " food).")
    if again then
        call LK_SayI(e, "@L_RETURN@")
    else
        call LK_SayI(e, LK_LIn[t])
        call LK_SayL(h, "@L_REPLY@")
    endif
    set e = null
endfunction

function LK_Withdraw takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(LK_HT, k, 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call LK_SayI(e, "@L_WITHDRAW@")
            call LK_Fx("@PORTAL@", GetUnitX(e), GetUnitY(e), 1.5, 120, 255, 90)
            call FlushChildHashtable(LK_HT, GetHandleId(e))
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(LK_HT, k, 1)
    endif
    call LK_ClearAdds(h)
    call SaveInteger(LK_HT, k, 0, 3)
    set e = null
endfunction

function LK_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(LK_HT, k, 0, 4)
    call SaveInteger(LK_HT, k, 2, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call LK_Fx("@NOVA@", GetUnitX(h), GetUnitY(h), 3.0, 200, 230, 255)
    call LK_Fx("@ANIMATE@", GetUnitX(h), GetUnitY(h), 2.0, 140, 200, 255)
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    call LK_SayL(h, "@L_ASCEND@")
endfunction

function LK_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(LK_HT, k, 50)
    local integer t = LoadInteger(LK_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call FlushChildHashtable(LK_HT, k)
    call CreateItem(LK_IId[t], x, y)
    call LK_Fx("@PORTAL@", x, y, 1.5, 120, 255, 90)
    call PingMinimap(x, y, 4.0)
    call LK_SayI(e, LK_LOut[t])
    call Msg("Illidan leaves the |cff80c0ff" + LK_IName[t] + "|r behind.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(LK_HT, GetHandleId(h), 1)
        call LK_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call LK_Ceremony(h)
        else
            call SaveInteger(LK_HT, GetHandleId(h), 0, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// one second of the fight: Flame Crash, Eye Blast, the demon form, the lines
function LK_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer ke = GetHandleId(e)
    local integer t = LoadInteger(LK_HT, ke, 51)
    local integer s = LoadInteger(LK_HT, k, 3) + 1
    local integer said = LoadInteger(LK_HT, k, 4)
    local integer j
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local real x
    local real y
    local effect f
    call SaveInteger(LK_HT, k, 3, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    // half life: the demon form
    if pct <= 0.50 and BlzBitAnd(said, 1) == 0 then
        set said = said + 1
        call AddUnitAnimationProperties(e, "alternate", true)
        call SetUnitAnimation(e, "morph")
        call QueueUnitAnimation(e, "stand")
        call LK_Fx("@DEMONFX@", GetUnitX(e), GetUnitY(e), 1.6, 120, 255, 90)
        call BlzSetUnitAttackCooldown(e, LK_TCd[t] / @DEMON_AS@, 0)
        call BlzSetUnitBaseDamage(e, R2I((LK_TDmin[t] - 1) * @DEMON_DMG@), 0)
        call LK_SayI(e, "@L_DEMON@")
        call LK_SayL(h, "@L_N50@")
        if t >= @ELVES_FROM@ then
            set a = GetUnitFacing(e) * bj_DEGTORAD
            call LK_AddUnit(h, e, '@ELF1@', a + 1.6, 0, 0)
            call LK_AddUnit(h, e, '@ELF1@', a - 1.6, 0, 0)
            call LK_AddUnit(h, e, '@ELF2@', a + 3.1416, 0, 0)
        endif
    endif
    call SaveInteger(LK_HT, k, 4, said)
    // Flame Crash: every 8 s on his spot
    if ModuloInteger(s, 8) == 3 and IsUnitInRange(e, h, 1200.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @FLAME_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 120, 255, 90)
        call LK_Add(1, e, GetUnitX(h), GetUnitY(h), 1.5, LK_TFlame[t], f)
        if s == 3 then
            call LK_Float(e, "@L_FLAME@", 96, 255, 96)
        endif
    endif
    // Eye Blast: every 12 s from tier III, a line from him through the Lich King
    if LK_TEye[t] > 0.0 and ModuloInteger(s, 12) == 7 and IsUnitInRange(e, h, 1200.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        set a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
        set j = 1
        loop
            exitwhen j > @EYE_N@
            set x = GetUnitX(e) + j * @EYE_STEP@ * Cos(a)
            set y = GetUnitY(e) + j * @EYE_STEP@ * Sin(a)
            set f = AddSpecialEffect("@MARKER@", x, y)
            call BlzSetSpecialEffectScale(f, @EYE_R@ / 100.0)
            call BlzSetSpecialEffectColor(f, 120, 255, 90)
            call LK_Add(2, e, x, y, 1.0 + 0.08 * j, LK_TEye[t], f)
            set j = j + 1
        endloop
    endif
    set f = null
endfunction

function LK_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(LK_HT, k, 0)
    local integer pid = GetPlayerId(GetOwningPlayer(h))
    local integer cur
    local unit e
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set LK_Lead[pid] = true
            if GetUnitTypeId(h) == '@ALT@' then
                set LK_Won[pid] = true
            endif
        endif
        if st == 1 then
            set e = LoadUnitHandle(LK_HT, k, 1)
            if e != null and GetWidgetLife(e) > 0.405 then
                call LK_Fight(h, e)
            elseif e == null or GetUnitTypeId(e) == 0 then
                call SaveInteger(LK_HT, k, 0, 3)
            endif
        elseif st == 4 then
            call SaveInteger(LK_HT, k, 2, LoadInteger(LK_HT, k, 2) - 1)
            if LoadInteger(LK_HT, k, 2) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(LK_HT, k, 0, 2)
                call Msg("|cff80c0ffArthas|r (" + GetPlayerName(GetOwningPlayer(h)) + ") takes the Helm of Domination: |cff80c0ffThe Lich King|r rules the Scourge.")
            endif
        elseif st == 5 then
            call LK_Ceremony(h)
        elseif st == 2 then
            // the morph to the Lich King (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if not HaveSavedInteger(LK_HT, k, 8) then
                    call SaveInteger(LK_HT, k, 8, BlzGetUnitBaseDamage(h, 0))
                endif
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(LK_HT, k, 7) then
                call SaveBoolean(LK_HT, k, 7, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
                // Frostmourne's bonus: put it back if the morph reset the base damage
                set cur = BlzGetUnitBaseDamage(h, 0)
                if HaveSavedInteger(LK_HT, k, 8) and cur != LoadInteger(LK_HT, k, 8) then
                    call BlzSetUnitBaseDamage(h, cur + LoadInteger(LK_HT, k, 6), 0)
                endif
                if LoadEffectHandle(LK_HT, k, 16) == null then
                    call SaveEffectHandle(LK_HT, k, 16, AddSpecialEffectTarget("@HELMFX@", h, "weapon"))
                endif
                call LK_Fx("@NOVA@", GetUnitX(h), GetUnitY(h), 2.5, 200, 230, 255)
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and not IsUnitIllusion(h) then
            call LK_Start(h, st == 3)
        endif
    elseif st == 1 then
        call LK_Withdraw(h)
    endif
    set e = null
endfunction

function LK_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(LK_G, h)
    else
        call LK_Hero(h)
    endif
    set h = null
endfunction

function LK_Tick takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        set LK_Lead[i] = false
        set LK_Won[i] = false
        set LK_WCold[i] = 0.0
        set LK_WSteal[i] = 0.0
        set i = i + 1
    endloop
    call ForGroup(LK_G, function LK_HeroEach)
    call ForGroup(LK_Bear, function LK_BearEach)
    call ForGroup(LK_Adds, function LK_AddEach)
endfunction

function LK_Track takes unit u returns nothing
    if LK_IsLk(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, LK_G) then
        call GroupAddUnit(LK_G, u)
    endif
endfunction

function LK_OnEnter takes nothing returns nothing
    call LK_Track(GetTriggerUnit())
endfunction

function LK_OnSold takes nothing returns nothing
    call LK_Track(GetSoldUnit())
endfunction

function LK_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == LK_IId[i] and not IsUnitInGroup(GetTriggerUnit(), LK_Bear) then
            call GroupAddUnit(LK_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set LK_TestP first
function LK_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == LK_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if LK_TestMode == 1 and LoadInteger(LK_HT, k, 0) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call LK_Start(h, false)
        elseif LK_TestMode == 2 then
            if LoadInteger(LK_HT, k, 0) == 1 then
                call LK_Withdraw(h)
            endif
            call LK_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function LK_TestTrial takes nothing returns nothing
    set LK_TestMode = 1
    call ForGroup(LK_G, function LK_TestEach)
endfunction

function LK_TestAscend takes nothing returns nothing
    set LK_TestMode = 2
    call ForGroup(LK_G, function LK_TestEach)
endfunction

function LK_Init takes nothing returns nothing
    local trigger t
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set LK_HT = InitHashtable()
    set LK_G = CreateGroup()
    set LK_Bear = CreateGroup()
    set LK_Adds = CreateGroup()
    set LK_Roots = CreateGroup()
    set LK_Keep = CreateGroup()
    set LK_Enum = CreateGroup()
    call LK_Data()
    set LK_TrgDie = CreateTrigger()
    call TriggerAddAction(LK_TrgDie, function LK_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function LK_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function LK_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function LK_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function LK_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function LK_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function LK_OnDamaging)
    call TimerStart(CreateTimer(), 1.0, true, function LK_Tick)
    call TimerStart(CreateTimer(), 0.5, true, function LK_Half)
    call TimerStart(CreateTimer(), 0.05, true, function LK_Fast)
    set t = null
endfunction

'''


def jass():
    import azshara
    rep = {
        '@HERO@': HERO, '@ALT@': ALT, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH,
        '@CHILL@': CHILL, '@BCHILL@': B_CHILL, '@STUN@': STUN, '@LUST@': LUST, '@BOSS@': BOSS, '@FLAME@': FLAME,
        '@VASHJ@': VASHJ, '@KAEL@': KAEL, '@GHOUL@': GHOUL, '@NAGA1@': NAGA1, '@NAGA2@': NAGA2, '@ELF1@': ELF1,
        '@ELF2@': ELF2, '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
        '@CHILL_T@': '%.1f' % CHILL_T, '@CLEAVE_EVERY@': str(CLEAVE_EVERY), '@CLEAVE_K@': '%.2f' % CLEAVE_K,
        '@CLEAVE_R@': '%.1f' % CLEAVE_R, '@GROW@': str(GROW), '@GROW_CAP@': str(GROW_CAP),
        '@GROW_CAP_LK@': str(GROW_CAP_LK), '@GROW_R@': '%.1f' % GROW_R, '@ARMY_K@': '%.2f' % ARMY_K,
        '@ARMY_K_LK@': '%.2f' % ARMY_K_LK, '@FREEZE_EVERY@': str(FREEZE_EVERY),
        '@Q_R@': '%.1f' % Q_R, '@W_K@': '%.2f' % W_K, '@W_R@': '%.1f' % W_R, '@W_TIME@': '%.1f' % W_TIME,
        '@W_DR@': '%.2f' % W_DR, '@E_T@': '%.1f' % E_T, '@E_HEAL@': '%.2f' % E_HEAL, '@E_STR_CAP@': str(E_STR_CAP),
        '@R_DMG@': '%d.0' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R, '@R_RISE_T@': '%.1f' % R_RISE_T,
        '@R_GHOUL_T@': '%.1f' % R_GHOUL_T, '@R_GHOULS@': str(R_GHOULS), '@R_ARMY@': '%.1f' % R_ARMY,
        '@NAGA_FROM@': str(NAGA_FROM), '@ELVES_FROM@': str(ELVES_FROM), '@LIEUT_HP@': str(LIEUT_HP),
        '@LIEUT_DMG@': str(LIEUT_DMG), '@DEMON_AS@': '%.2f' % DEMON_AS, '@DEMON_DMG@': '%.2f' % DEMON_DMG,
        '@FLAME_R@': '%.1f' % FLAME_R, '@EYE_N@': str(EYE_N), '@EYE_STEP@': '%.1f' % EYE_STEP, '@EYE_R@': '%.1f' % EYE_R,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@FREEZE@': _fx('Abilities', 'Spells', 'Undead', 'FreezingBreath', 'FreezingBreathTargetArt.mdl'),
        '@ROOTFX@': _fx('Abilities', 'Spells', 'Undead', 'FrostArmor', 'FrostArmorTarget.mdl'),
        '@NOVA@': _fx('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl'),
        '@BLIZ@': _fx('Abilities', 'Spells', 'Human', 'Blizzard', 'BlizzardTarget.mdl'),
        '@WINTERFX@': _fx('Abilities', 'Spells', 'Undead', 'FrostArmor', 'FrostArmorTarget.mdl'),
        '@SOUL@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
        '@SHOCK@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@CLEAVEFX@': _fx('Abilities', 'Spells', 'Other', 'Cleave', 'CleaveDamageTarget.mdl'),
        '@ANIMATE@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
        '@FLAMEFX@': _fx('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrike1.mdl'),
        '@FIREBOOM@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
        '@EYEFX@': _fx('Abilities', 'Spells', 'Demon', 'DemonBoltImpact', 'DemonBoltImpact.mdl'),
        '@PORTAL@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@DEMONFX@': _fx('Abilities', 'Spells', 'Undead', 'Darksummoning', 'DarkSummonTarget.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
        '@HELMFX@': _fx('Abilities', 'Weapons', 'ZigguratFrostMissile', 'ZigguratFrostMissile.mdl'),
    }
    for key, v in FIGHT_LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = trialrerun.patch(JASS, **RR).replace('@DATA@', _data())
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s


def inject(script, lk, ground=None):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call LK_Init()\n', 1)
