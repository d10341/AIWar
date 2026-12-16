"""Zarah'Shar (H0ZS, Hall of the Dead) - the undead leader hero (2026-12-05, user: rebuild Zarah'Shar from scratch as
the undead racial hero with the same core as Varian, Nazgrim and Azshara; the undead are about high hit points, more of
them the longer they fight, standing up to punishment and poison damage; the trial hero is Denathrius).
Replaces the old Nether Warlock kit of heroes3.py; the ids A0Z1-A0Z4 and H0ZS (hall slot, AI row 5) stay.

Two forms (one hero, a permanent morph like azshara.py / nazgrim.py; the download has one model, so the second form
is the same model, bigger, tinted plague green, with an aura cloud):
  H0ZS  Zarah'Shar, Warlord of the Scourge         levels 1..10
  H0ZT  Zarah'Shar, the Undying                    after he beats Denathrius
STR hero (STR 28 +3.4 / AGI 12 +1.2 / INT 16 +1.6), melee, armor 5, undead race.

  Innate  Undying Plague: attacks poison (10 + 0.2 x STR per second, 4 s); -1% damage taken per own undead unit
          within 900 (max 15%; the Undying: 25%, and once every 120 s a killing blow leaves him at 1 hp, invulnerable
          for 2 s, healed by 30%)
  Innate  Blight of the Scourge (while he lives): his undead units +15% max hp, -10% damage taken; his undead units
          and heroes poison with their attacks (25% of the hit over 3 s); enemies his undead kill within 1200 of him
          rise as Risen Ghouls for 30 s (max 6). Scourge Eternal (after the trial): 25%, 15%, 40%, max 10, 45 s
  Q Plague Bolt          unit: damage + poison (100/190/280 + 1 x STR in total), slow; dies poisoned -> bursts, rises
  W Grasp of the Grave   point: damage + stun in 275, 2/3/4 Risen Ghouls for 25 s
  E Plagued Flesh        passive: -8/12/16% damage taken; melee attackers are poisoned
  R Plague of Undeath    nova 600: damage + poison + slow; 15 s: +30% max hp, the dead rise without a limit, his
                         undead within 1200 heal 25% and get unholy frenzy
  Level 10: the trial of Sire Denathrius (7 food tiers like the Emperor of Mankind); loot I200..I206.

Model: Zarah'Shar by Ustanak (the user's download, read as data only). Denathrius' model and icon come from heroes6.
"""
import os
import trialrerun

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
ZS_DIR = os.path.join(M, 'ZarahShar')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
IMP = 'war3mapImported' + B1

HERO, ALT, BOSS, SKEL, GHOUL = 'H0ZS', 'H0ZT', 'n0ZD', 'n0ZK', 'n0ZR'
Q, W, E, R = 'A0Z1', 'A0Z2', 'A0Z3', 'A0Z4'
PLAGUE, UNDYING, BLIGHT, BLIGHT2, MORPH, STUN, SLOW, FRENZY, BEAR_ARM = (
    'A0Z5', 'A0Z6', 'A0Z7', 'A0Z8', 'A0Z9', 'A0ZA', 'A0ZB', 'A0ZD', 'A0ZE')
B_BLIGHT, B_BLIGHT2, B_SLOW, B_FRENZY = 'B0Z1', 'B0Z2', 'B0Z3', 'B0Z4'
DUMMY = 'h0I0'                      # heroes7's instant dummy

MODEL = IMP + 'ZarahShar.mdx'       # the same archive name heroes3 used
DEN_MODEL = IMP + 'Denathrius.mdx'  # heroes6 imports it
ICON = P + 'BTNSkeletalOrcChampion.blp'
ICON_DEN = P + 'BTNSireDenathrius.blp'   # heroes6 imports it
SOURCES = {'zs_mdx': os.path.join(ZS_DIR, "Zarah'Shar.mdx")}

# ---------------------------------------------------------------------------------------------- numbers
PLAGUE_BASE, PLAGUE_STR, PLAGUE_TIME = 10.0, 0.2, 4.0        # his own attack poison, per second
MINION_R, MINION_CAP, MINION_CAP_UN = 900.0, 15, 25          # -1% damage taken per own undead unit nearby
CHEAT_CD, CHEAT_INV, CHEAT_HEAL = 120, 2.0, 0.30             # the Undying
ARMY_HP, ARMY_HP_UN = 0.15, 0.25
ARMY_DR, ARMY_DR_UN = 0.10, 0.15
ARMY_POISON, ARMY_POISON_UN, POISON_TIME = 0.25, 0.40, 3.0   # part of the hit, dealt over POISON_TIME
GHOUL_R, GHOUL_CAP, GHOUL_CAP_UN, GHOUL_LIFE, GHOUL_LIFE_UN = 1200.0, 6, 10, 30.0, 45.0
Q_HIT, Q_POISON, Q_TIME, Q_RANGE, Q_BURST_R = (60, 115, 170), (40, 75, 110), 4.0, 700.0, 250.0
W_DMG, W_R, W_RANGE, W_GHOULS, W_LIFE = (100, 190, 280), 275.0, 700.0, (2, 3, 4), 25.0
E_DR, E_THORN, E_TIME = (0.08, 0.12, 0.16), (10, 20, 30), 3.0
R_DMG, R_RADIUS, R_POISON, R_PTIME, R_TIME, R_HP, R_RISE, R_ARMY, R_HEAL, R_CD = (
    300, 600.0, 30.0, 5.0, 15.0, 0.30, 900.0, 1200.0, 0.25, 120)
# stun levels of STUN: (units, heroes) seconds
STUNS = [(1.5, 1.0), (2.0, 1.25), (2.5, 1.5),           # 1-3 W
         (1.2, 1.2),                                      # 4 Denathrius: Night Hunter
         (1.5, 1.5)]                                      # 5 Denathrius: Hand of Destruction
STR_LINE = '|n|n|cffff9060Grows with Strength.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
SPELLS = [
    (Q, 'ANcl', 0, 'Q', 'Plague Bolt', P + 'BTNDeathCoil.blp', 3, [85, 95, 105], [9, 8, 7],
     ['Zarah\'Shar hurls a bolt of plague at an enemy: %d + 0.6 x STR damage, then %d + 0.4 x STR poison damage over '
      '%d seconds, and it is slowed by 30%%. If it dies while poisoned it bursts (half the first hit to enemies within '
      '%d) and rises as a Risen Ghoul.%s|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (Q_HIT[k], Q_POISON[k], Q_TIME, Q_BURST_R, STR_LINE, (9, 8, 7)[k]) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'deathcoil', 'aran': Q_RANGE,
      'atar': UNIT_TARGET, 'aani': 'spell,throw'}),
    (W, 'ANcl', 1, 'W', 'Grasp of the Grave', P + 'BTNRaiseDead.blp', 3, [100, 115, 130], [14, 13, 12],
     ['Hands of the dead burst from the ground: enemies within %d take %d + 1 x STR damage and are held for %.4g '
      'seconds (heroes %.4g). %d Risen Ghouls claw their way out and fight for him for %d seconds.%s'
      '|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (W_R, W_DMG[k], STUNS[k][0], STUNS[k][1], W_GHOULS[k], W_LIFE, STR_LINE, (14, 13, 12)[k]) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'impale', 'aare': W_R, 'aran': W_RANGE,
      'aani': 'spell,slam'}),
    (E, 'AEev', 2, 'E', 'Plagued Flesh', (PP + 'PASBTNPlagueCloud.blp', P + 'BTNPlagueCloud.blp'), 3, None, None,
     ['Zarah\'Shar takes %d%% less damage. Every enemy that hits him in melee is poisoned: %d + 0.1 x STR damage per '
      'second for %d seconds.%s' % (E_DR[k] * 100, E_THORN[k], E_TIME, STR_LINE) for k in range(3)], {'Eev1': 0.0}),
    (R, 'ANcl', 3, 'R', 'Plague of Undeath', P + 'BTNDeathAndDecay.blp', 1, [175], [R_CD],
     ['A wave of plague: enemies within %d take %d + 2 x STR damage, %d + 0.3 x STR poison damage per second for %d '
      'seconds and are slowed by 40%% for 3 seconds. For %d seconds Zarah\'Shar has %d%% more maximum life, every enemy '
      'that dies within %d rises as a Risen Ghoul (no limit), and his undead within %d heal %d%% of their life and get '
      'unholy frenzy (+25%% attack and move speed).%s|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (R_RADIUS, R_DMG, R_POISON, R_PTIME, R_TIME, R_HP * 100, R_RISE, R_ARMY, R_HEAL * 100, STR_LINE, R_CD)],
     {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'howlofterror', 'aani': 'spell'}),
]
PLAGUE_TIP = ('Undying Plague', 'His attacks poison: %d + %g x STR damage per second for %d seconds. For every undead '
              'unit of his within %d he takes 1%% less damage (at most %d%%).'
              '|n|n|cff80ff80Sire Denathrius comes to test him at level 10.|r'
              % (PLAGUE_BASE, PLAGUE_STR, PLAGUE_TIME, MINION_R, MINION_CAP))
UNDYING_TIP = ('Undying', 'Everything of Undying Plague, his undead shield him up to %d%%, and once every %d seconds a '
               'killing blow leaves him at 1 life instead: he is invulnerable for %d seconds and heals %d%% of his life.'
               % (MINION_CAP_UN, CHEAT_CD, CHEAT_INV, CHEAT_HEAL * 100))
BLIGHT_TIP = ('Blight of the Scourge', 'While Zarah\'Shar lives, his undead units have %d%% more life and take %d%% less '
              'damage, and his undead units and heroes poison with their attacks (%d%% of the hit over %d seconds). '
              'Enemies his undead kill within %d of him rise as Risen Ghouls for %d seconds (at most %d at a time, more '
              'with his Sinstones).'
              % (ARMY_HP * 100, ARMY_DR * 100, ARMY_POISON * 100, POISON_TIME, GHOUL_R, GHOUL_LIFE, GHOUL_CAP))
BLIGHT2_TIP = ('Scourge Eternal', 'Blight of the Scourge after the trial: %d%% more life, %d%% less damage, %d%% poison, '
               'up to %d Risen Ghouls that last %d seconds.'
               % (ARMY_HP_UN * 100, ARMY_DR_UN * 100, ARMY_POISON_UN * 100, GHOUL_CAP_UN, GHOUL_LIFE_UN))
ICON_ALT = P + 'BTNAnimateDead.blp'
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T3'
RR = dict(prefix='ZR', state_key=20, is_hero='ZR_IsZs', start='ZR_Start(h, false)', boss='Sire Denathrius',
          hero="Zarah'Shar")

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, 'Sinstone of Revendreth'),
    (PLAGUE, 'ACev', PLAGUE_TIP[0], 1, {'Eev1': 0.0, 'aart': P + 'BTNUnholyAura.blp', 'abpx': 1, 'abpy': 1,
                                        'atp1': PLAGUE_TIP[0], 'aub1': PLAGUE_TIP[1]}),
    (UNDYING, 'ACev', UNDYING_TIP[0], 1, {'Eev1': 0.0, 'aart': ICON_ALT, 'abpx': 1, 'abpy': 1,
                                          'atp1': UNDYING_TIP[0], 'aub1': UNDYING_TIP[1]}),
    (BLIGHT, 'AOae', BLIGHT_TIP[0], 1, {'Oae1': 0.0, 'Oae2': 0.0, 'aare': 99999.0, 'abuf': B_BLIGHT,
                                        'aart': P + 'BTNGhoul.blp',
                                        'atar': 'air,ground,self,player,vulnerable,invulnerable', 'abpx': 2, 'abpy': 1,
                                        'atp1': BLIGHT_TIP[0], 'aub1': BLIGHT_TIP[1], 'atat': ''}),
    (BLIGHT2, 'AOae', BLIGHT2_TIP[0], 1, {'Oae1': 0.0, 'Oae2': 0.0, 'aare': 99999.0, 'abuf': B_BLIGHT2,
                                          'aart': P + 'BTNGhoulFrenzy.blp',
                                          'atar': 'air,ground,self,player,vulnerable,invulnerable', 'abpx': 2,
                                          'abpy': 1, 'atp1': BLIGHT2_TIP[0], 'aub1': BLIGHT2_TIP[1], 'atat': ''}),
    (MORPH, 'ANrg', 'Rise as the Undying', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0,
                                               'Eme4': 0.0, 'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0,
                                               'aart': ICON_ALT, 'abpx': 3, 'abpy': 1,
                                               'atp1': 'Rise as the Undying'}),
    (STUN, 'AHtb', "Zarah'Shar (stun)", len(STUNS), {'Htb1': 0.0, 'adur': [s[0] for s in STUNS],
                                                     'ahdu': [s[1] for s in STUNS], 'aran': 99999.0, 'amcs': 0,
                                                     'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (SLOW, 'Aslo', 'Plague (slow)', 2, {'Slo1': [0.30, 0.40], 'Slo2': [0.0, 0.0], 'adur': [Q_TIME, 3.0],
                                        'ahdu': [Q_TIME, 3.0], 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
                                        'abuf': B_SLOW, 'atar': UNIT_TARGET}),
    (FRENZY, 'Ablo', 'Plague of Undeath (frenzy)', 1, {'Blo1': 0.25, 'Blo2': 0.25, 'Blo3': 0.0, 'adur': R_TIME,
                                                       'ahdu': R_TIME, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
                                                       'abuf': B_FRENZY,
                                                       'atar': 'air,ground,friend,self,vulnerable,invulnerable,'
                                                               'organic,mechanical,hero,nonhero'}),
    (BEAR_ARM, 'AId1', 'Sinstone (armor)', 2, {'Idef': 0}),
]
_FX = lambda *p: B1.join(p)
NEW_BUFFS = [
    ('BOae', B_BLIGHT, [('fnam', 3, BLIGHT_TIP[0]), ('ftip', 3, BLIGHT_TIP[0]), ('fart', 3, P + 'BTNGhoul.blp'),
                        ('fube', 3, "Zarah'Shar leads this undead: more life, less damage taken, poisoned attacks.")]),
    ('BOae', B_BLIGHT2, [('fnam', 3, BLIGHT2_TIP[0]), ('ftip', 3, BLIGHT2_TIP[0]), ('fart', 3, P + 'BTNGhoulFrenzy.blp'),
                         ('fube', 3, 'The Undying leads this undead: even more life and poison.')]),
    ('Bslo', B_SLOW, [('fnam', 3, 'Plague'), ('ftip', 3, 'Plague'), ('fart', 3, P + 'BTNDeathCoil.blp'),
                      ('fube', 3, 'Rotting from the plague: moves slower.')]),
    ('Bblo', B_FRENZY, [('fnam', 3, 'Unholy Frenzy'), ('ftip', 3, 'Unholy Frenzy'), ('fart', 3, P + 'BTNUnholyFrenzy.blp'),
                        ('fube', 3, 'The plague drives this undead: faster attacks and movement.'),
                        ('ftat', 3, _FX('Abilities', 'Spells', 'Undead', 'UnholyFrenzy', 'UnholyFrenzyTarget.mdl'))]),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - the scale of the Emperor of Mankind
TIERS = [(0, 2000, 50, 60, 1.0, 3), (50, 2500, 70, 80, 1.2, 5), (100, 3000, 70, 80, 1.5, 6),
         (150, 3500, 90, 100, 1.8, 8), (200, 4500, 120, 140, 2.5, 12), (250, 5000, 180, 200, 3.0, 18),
         (300, 10000, 250, 300, 5.0, 38)]
BASE_COOLDOWN = 1.8
BOSS_CLEAVE, BOSS_FEED = 0.50, 0.20                      # Ravage (always), Feeding Time (from 50%) life steal
BOSS_HUNT = [100, 140, 180, 230, 300, 400, 600]          # Night Hunter: drags Zarah'Shar in, blood burst, every 10 s
BOSS_PAIN = [80, 110, 140, 180, 240, 320, 500]           # Cleansing Pain: poison over 4 s, every 8 s
BOSS_HAND = [0, 0, 0, 0, 200, 280, 450]                  # Hand of Destruction from tier V, every 12 s, 400 radius
SKELETONS = [None, None, (500, 20), (650, 28), (800, 36), (1000, 48), (1600, 80)]   # Grave Call from tier III
LINES = [   # (Denathrius appears, Zarah'Shar replies, Denathrius defeated)
    ('A warlord with no army? How quaint. Let us see what is left of you.',
     'The dead are patient, Sire. So am I.',
     'Hmph. Bones and rot... but too few of them.'),
    ('A handful of corpses, dragging their feet. This is your Scourge?',
     'Every corpse you leave becomes mine.',
     'You are learning. Slowly. Like the dead.'),
    ('Your plague spreads, warlord. I have tasted worse... but not by much.',
     'Then taste it again, Denathrius.',
     'Interesting. Your rot runs deeper than I thought.'),
    ('An army that will not stay dead. I could use one of those.',
     'You will not use it. You will join it.',
     'Remornia is weeping, warlord. You have earned that much.'),
    ('So many servants of death... Revendreth would have fed for centuries.',
     'Revendreth will feed on you.',
     'The sins of the Sire... are yours to carry now.'),
    ('The living fear you. I find that charming. Let us see if death does.',
     'Death does not fear. Death waits.',
     'Go then, Undying. My court is yours.'),
    ('KNEEL BEFORE THE SIRE OF REVENDRETH, AND I MAY LET YOUR DEAD REST!',
     'THE SCOURGE KNEELS TO NO ONE!',
     'Impossible... the sins... of all Revendreth... are YOURS!'),
]
FIGHT_LINES = {
    't75': 'You are dripping on my floor, warlord.',
    't50': 'Enough games! It is feeding time!',
    'n50': 'Feed, then. Every drop you spill rises for me.',
    't25': 'Remornia... thirsts...',
    'hunt': 'Come here!',
    'hand': 'Kneel!',
    'withdraw': 'Rot a while, warlord. I will be waiting.',
    'return': 'Back from the grave already? How tiresome.',
    'nreturn': 'The grave does not keep me, Sire.',
    'ascend': 'Death is not my end. It is my army.',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: armor, STR, all stats;
#  army (undead units, not heroes; best value per player): max life, poison part, extra Risen Ghouls)
ITEMS = [
    ('I200', 'Sinstone of Revendreth (I)',   'BTNGem',            0.10, 0.00, 0.00, 0.05, 0.05, 0),
    ('I201', 'Sinstone of Revendreth (II)',  'BTNUsedSoulGem',    0.00, 0.10, 0.00, 0.07, 0.05, 0),
    ('I202', 'Sinstone of Revendreth (III)', 'BTNSoulGem',        0.00, 0.15, 0.00, 0.10, 0.08, 1),
    ('I203', 'Sinstone of Revendreth (IV)',  'BTNOrbOfCorruption', 0.00, 0.20, 0.00, 0.13, 0.10, 1),
    ('I204', 'Sinstone of Revendreth (V)',   'BTNOrbOfDeath',     0.00, 0.25, 0.00, 0.16, 0.12, 2),
    ('I205', 'Sinstone of Revendreth (VI)',  'BTNUrnOfKelThuzad', 0.00, 0.30, 0.00, 0.20, 0.15, 2),
    ('I206', 'Remornia, Blade of the Sire',  'BTNFrostMourne',    0.00, 0.00, 0.50, 0.30, 0.20, 4),
]
REMORNIA = ITEMS[-1][0]


def _item_text(it):
    (iid, name, icon, arm, st, alls, hp, poison, cap) = it
    own = []
    if arm:
        own.append('+%.2g armor' % arm)
    if st:
        own.append('+%.2g Strength' % st)
    if alls:
        own.append('+%.2g to all attributes' % alls)
    army = '+%d%% life, +%d%% of every hit as poison' % (round(hp * 100), round(poison * 100))
    if cap:
        army += ', +%d Risen %s at a time' % (cap, 'Ghoul' if cap == 1 else 'Ghouls')
    return ['|cff80ff80The bearer:|r %s per food its owner uses (follows the food).' % ' and '.join(own),
            '|cff80ff80His undead army|r (units, not heroes; the best Sinstone of the player counts): %s.' % army]


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffff4040%s|r' if iid == REMORNIA else '|cff80ff80%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cffff4040Left behind by Sire Denathrius.|r'), ('ides', 3, body),
            ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


# ---------------------------------------------------------------------------------------------- files
VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_aiw_src', 'assets', 'zarahshar')


def _vendored(key):
    return os.path.join(VENDOR, key + os.path.splitext(SOURCES[key])[1])


def load_missing():
    return [p for k, p in SOURCES.items() if not os.path.isfile(p) and not os.path.isfile(_vendored(k))]


def _read(key):
    p, v = SOURCES[key], _vendored(key)
    if os.path.isfile(p):
        with open(p, 'rb') as fh:
            data = fh.read()
        if not os.path.isfile(v) or open(v, 'rb').read() != data:
            os.makedirs(VENDOR, exist_ok=True)
            with open(v, 'wb') as fh:
                fh.write(data)
        return data
    with open(v, 'rb') as fh:
        return fh.read()


def load():
    """every file Zarah'Shar needs (archive name -> bytes) plus '__missing__'"""
    missing = load_missing()
    if missing:
        return {'__missing__': missing}
    out = {MODEL: _read('zs_mdx')}
    out['__missing__'] = [n for n, v in out.items() if not v or v[:4] != b'MDLX']
    return out


def files(zs):
    return {k: v for k, v in zs.items() if not k.startswith('__')}


# ---------------------------------------------------------------------------------------------- object data
def w3a_entries(zs=None):
    import abilities
    meta = abilities._meta()
    INT_TYPES = ('channelType', 'channelFlags', 'bool', 'int', 'attackBits')

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        typ = 0 if m['type'] in INT_TYPES else abilities.TYPE.get(m['type'], 3)
        return (fid, typ, lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    def put(ms, fields, levels):
        for fid, v in fields.items():
            if leveled(fid):
                for lv in range(1, levels + 1):
                    ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
            else:
                assert not isinstance(v, list), fid
                ms.append(F(fid, v))

    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in SPELLS:
        art, rart = art if isinstance(art, tuple) else (art, art)
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('alev', levels), F('aher', 1), F('aart', art), F('arar', rart),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
              F('arut', tips[0].split('|n')[0])]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        put(ms, fields, levels)
        for lv in range(1, levels + 1):
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv), F('aub1', tips[lv - 1], lv)]
            if mana:
                ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        put(ms, dict(fields), levels)
        out.append((base, nid, ms))
    return out


def w3h_entries(zs=None):
    return list(NEW_BUFFS)


def _hero_mods(alt):
    names = ', '.join(s[4] for s in SPELLS[:3]) + ' and ' + SPELLS[3][4] + ' (ultimate)'
    mods = [
        ('upro', 3, "Zarah'Shar"),
        ('umdl', 3, MODEL[:-4] + '.mdl'), ('usca', 1, 1.0), ('uico', 3, ICON), ('ussi', 3, ICON),
        ('uhab', 3, ','.join(s[0] for s in SPELLS)),
        ('uabi', 3, 'AInv,' + (UNDYING + ',' + BLIGHT2 if alt else PLAGUE + ',' + BLIGHT)), ('ufoo', 0, 5),
        ('ustr', 0, 28), ('uagi', 0, 12), ('uint', 0, 16), ('ustp', 2, 3.4), ('uagp', 2, 1.2), ('uinp', 2, 1.6),
        ('upra', 3, 'STR'), ('ua1b', 0, 2), ('ua1d', 0, 2), ('ua1s', 0, 6), ('ua1c', 2, 2.0), ('udef', 0, 5),
        ('urac', 3, 'undead'), ('umvs', 0, 290), ('ua1m', 3, ''), ('ua1r', 0, 128), ('uwal', 2, 240.0),
    ]
    if alt:
        mods += [('unam', 3, 'the Undying'), ('utip', 3, "Zarah'Shar the Undying"),
                 ('uclr', 0, 170), ('uclg', 0, 255), ('uclb', 0, 150),
                 ('utub', 3, "Zarah'Shar beat Sire Denathrius and took the sins of Revendreth: death no longer holds "
                             'him, and his Scourge never stops growing.|n|nSpells: ' + names + '.')]
    else:
        mods += [('unam', 3, 'Warlord of the Scourge'), ('utip', 3, "Hire |cffffcc00Zarah'Shar|r"),
                 ('utub', 3, "Zarah'Shar, undead warlord of the Scourge. A melee hero who will not fall: his attacks "
                             'and his army poison, his undead have more life and take less damage, and the enemies '
                             'they kill rise to fight for him. At level 10 Sire Denathrius comes to test him - beat him '
                             'and Zarah\'Shar becomes the Undying.|n|nSpells: ' + names + '.'),
                 ('ubpx', 0, 2), ('ubpy', 0, 1)]
    return mods


def units(zs=None):
    t0 = TIERS[0]
    boss = [
        ('unam', 3, 'Sire Denathrius'), ('utip', 3, 'Sire Denathrius'), ('upro', 3, 'Denathrius'),
        ('ides', 3, "Sire Denathrius of Revendreth. He comes to test Zarah'Shar at level 10."),
        ('uico', 3, ICON_DEN), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'other'),
        ('umdl', 3, DEN_MODEL[:-4] + '.mdl'), ('usca', 1, 0.85), ('ussc', 1, 1.6),
        ('uhpm', 0, t0[1]), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, t0[2] - 1), ('ua1d', 0, 1), ('ua1s', 0, t0[3] - t0[2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'), ('ua1r', 0, 128),
        ('uacq', 2, 900.0), ('udef', 0, t0[5]), ('udty', 3, 'Large'), ('umvs', 0, 300), ('ucol', 2, 32.0),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    skel = [
        ('unam', 3, 'Grave Skeleton'), ('utip', 3, 'Grave Skeleton'), ('uabi', 3, ''), ('upgr', 3, ''),
        ('urac', 3, 'other'), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('ulev', 0, 6),
        ('uclr', 0, 255), ('uclg', 0, 140), ('uclb', 0, 140),
    ]
    ghoul = [
        ('unam', 3, 'Risen Ghoul'), ('utip', 3, 'Risen Ghoul'), ('uabi', 3, ''), ('ufoo', 0, 0),
        ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('ubld', 0, 1), ('ugol', 0, 0), ('ulum', 0, 0),
        ('uclr', 0, 170), ('uclg', 0, 255), ('uclb', 0, 150),
        ('ides', 3, "A fallen enemy, risen by Zarah'Shar's plague. It crumbles after a while."),
    ]
    return [('Ucrl', HERO, _hero_mods(False)), ('Ucrl', ALT, _hero_mods(True)), ('uabo', BOSS, boss),
            ('uske', SKEL, skel), ('ugho', GHOUL, ghoul)]


# ---------------------------------------------------------------------------------------------- JASS
CODE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zarahshar.j')
GLOBALS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zarahshar_globals.j')


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _data():
    L = ['function ZR_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        L.append('    set ZR_TFood[%d] = %d\n    set ZR_THp[%d] = %d\n    set ZR_TDmin[%d] = %d\n    set ZR_TDmax[%d] = %d\n'
                 '    set ZR_TCd[%d] = %.4f\n    set ZR_TArm[%d] = %d\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm))
        sh, sd = SKELETONS[t] or (0, 0)
        L.append('    set ZR_THunt[%d] = %d.0\n    set ZR_TPain[%d] = %d.0\n    set ZR_THand[%d] = %d.0\n'
                 '    set ZR_TSHp[%d] = %d\n    set ZR_TSDmg[%d] = %d\n'
                 % (t, BOSS_HUNT[t], t, BOSS_PAIN[t], t, BOSS_HAND[t], t, sh, t, sd))
        a, b, c = LINES[t]
        L.append('    set ZR_LIn[%d] = "%s"\n    set ZR_LRe[%d] = "%s"\n    set ZR_LOut[%d] = "%s"\n'
                 % (t, _jstr(a), t, _jstr(b), t, _jstr(c)))
    for k, it in enumerate(ITEMS):
        (iid, name, icon, arm, st, alls, hp, poison, cap) = it
        L.append("    set ZR_IId[%d] = '%s'\n    set ZR_IName[%d] = \"%s\"\n    set ZR_IArm[%d] = %.3f\n"
                 "    set ZR_IStr[%d] = %.3f\n    set ZR_IAll[%d] = %.3f\n    set ZR_IHp[%d] = %.3f\n"
                 "    set ZR_IPoison[%d] = %.3f\n    set ZR_ICap[%d] = %d\n"
                 % (k, iid, k, _jstr(name), k, arm, k, st, k, alls, k, hp, k, poison, k, cap))
    for k in range(3):
        L.append('    set ZR_QHit[%d] = %d.0\n    set ZR_QPoison[%d] = %d.0\n    set ZR_WDmg[%d] = %d.0\n'
                 '    set ZR_WGhouls[%d] = %d\n    set ZR_EDr[%d] = %.3f\n    set ZR_EThorn[%d] = %d.0\n'
                 % (k + 1, Q_HIT[k], k + 1, Q_POISON[k], k + 1, W_DMG[k], k + 1, W_GHOULS[k], k + 1, E_DR[k],
                    k + 1, E_THORN[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


def _mdl(*p):
    return BS.join(p)


FX = {
    '@COIL@': _mdl('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    '@POISONFX@': _mdl('Abilities', 'Spells', 'NightElf', 'shadowstrike', 'shadowstrike.mdl'),
    '@ACID@': _mdl('Abilities', 'Spells', 'Other', 'AcidBomb', 'BottleImpact.mdl'),
    '@DND@': _mdl('Abilities', 'Spells', 'Undead', 'DeathandDecay', 'DeathandDecayTarget.mdl'),
    '@IMPALE@': _mdl('Abilities', 'Spells', 'Undead', 'Impale', 'ImpaleHitTarget.mdl'),
    '@DUST@': _mdl('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
    '@RAISE@': _mdl('Abilities', 'Spells', 'Undead', 'RaiseSkeletonWarrior', 'RaiseSkeleton.mdl'),
    '@ANIMATE@': _mdl('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
    '@FRENZYFX@': _mdl('Abilities', 'Spells', 'Undead', 'UnholyFrenzy', 'UnholyFrenzyTarget.mdl'),
    '@AURA@': _mdl('Abilities', 'Spells', 'Undead', 'UnholyAura', 'UnholyAura.mdl'),
    '@HOWL@': _mdl('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlCaster.mdl'),
    '@GORE@': _mdl('Objects', 'Spawnmodels', 'Human', 'HumanLargeDeathExplode', 'HumanLargeDeathExplode.mdl'),
    '@VAMP@': _mdl('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
    '@PACT@': _mdl('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
    '@NOVA@': _mdl('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl'),
    '@STOMP@': _mdl('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
    '@DISSIPATE@': _mdl('Objects', 'Spawnmodels', 'Undead', 'UndeadDissipate', 'UndeadDissipate.mdl'),
    '@DOOM@': _mdl('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
    '@MARK@': _mdl('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
    '@CLEAVEFX@': _mdl('Abilities', 'Spells', 'Other', 'Cleave', 'CleaveDamageTarget.mdl'),
    '@DARK@': _mdl('Abilities', 'Spells', 'Undead', 'Darksummoning', 'DarkSummonTarget.mdl'),
    '@HERO@': HERO, '@ALT@': ALT, '@BOSS@': BOSS, '@SKEL@': SKEL, '@GHOUL@': GHOUL, '@DUMMY@': DUMMY,
    '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH, '@STUN@': STUN, '@SLOW@': SLOW, '@FRENZY@': FRENZY,
    '@BEARARM@': BEAR_ARM, '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
    '@PLAGUE_BASE@': '%.1f' % PLAGUE_BASE, '@PLAGUE_STR@': '%.2f' % PLAGUE_STR, '@PLAGUE_TIME@': '%.1f' % PLAGUE_TIME,
    '@MINION_R@': '%.1f' % MINION_R, '@MINION_CAP@': str(MINION_CAP), '@MINION_CAP_UN@': str(MINION_CAP_UN),
    '@CHEAT_CD@': str(CHEAT_CD * 2), '@CHEAT_INV@': str(int(CHEAT_INV * 2)), '@CHEAT_HEAL@': '%.2f' % CHEAT_HEAL,
    '@ARMY_HP@': '%.3f' % ARMY_HP, '@ARMY_HP_UN@': '%.3f' % ARMY_HP_UN,
    '@ARMY_DR@': '%.3f' % ARMY_DR, '@ARMY_DR_UN@': '%.3f' % ARMY_DR_UN,
    '@ARMY_POISON@': '%.3f' % ARMY_POISON, '@ARMY_POISON_UN@': '%.3f' % ARMY_POISON_UN,
    '@POISON_TIME@': '%.1f' % POISON_TIME,
    '@GHOUL_R@': '%.1f' % GHOUL_R, '@GHOUL_CAP@': str(GHOUL_CAP), '@GHOUL_CAP_UN@': str(GHOUL_CAP_UN),
    '@GHOUL_LIFE@': '%.1f' % GHOUL_LIFE, '@GHOUL_LIFE_UN@': '%.1f' % GHOUL_LIFE_UN,
    '@Q_TIME@': '%.1f' % Q_TIME, '@Q_BURST_R@': '%.1f' % Q_BURST_R,
    '@W_R@': '%.1f' % W_R, '@W_LIFE@': '%.1f' % W_LIFE, '@E_TIME@': '%.1f' % E_TIME,
    '@R_DMG@': '%d.0' % R_DMG, '@R_RAD@': '%.1f' % R_RADIUS, '@R_POISON@': '%.1f' % R_POISON,
    '@R_PTIME@': '%.1f' % R_PTIME, '@R_HALF@': str(int(R_TIME * 2)), '@R_HP@': '%.2f' % R_HP,
    '@R_RISE@': '%.1f' % R_RISE, '@R_ARMY@': '%.1f' % R_ARMY, '@R_HEAL@': '%.2f' % R_HEAL,
    '@BOSS_CLEAVE@': '%.2f' % BOSS_CLEAVE, '@BOSS_FEED@': '%.2f' % BOSS_FEED,
}
for _k, _v in FIGHT_LINES.items():
    FX['@L_%s@' % _k.upper()] = _jstr(_v)


def _globals():
    with open(GLOBALS_FILE, encoding='utf-8') as fh:
        return fh.read()


def jass():
    with open(CODE, encoding='utf-8') as fh:
        s = fh.read()
    s = trialrerun.patch(s, **RR).replace('@DATA@', _data())
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 60]
    return s


GLOBALS = None      # filled below (read once at import, like the other modules' GLOBALS strings)
if os.path.isfile(GLOBALS_FILE):
    GLOBALS = _globals()
