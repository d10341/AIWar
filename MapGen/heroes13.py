"""Deathwing the Destroyer, the Soulshackler (Hall of the Dead): the mirror of Alexstrasza (heroes12.py).

The user (2026-12-11): 'add a Deathwing hero, the opposite of Alexstrasza, ... on the motif of the seven deadly sins;
the two heroes are each other's trial, and both the trial and the AI use and show the full kit of both heroes.'
Reworked the same day: 'Alexstrasza is the soul binder - she shares; Deathwing enslaves souls (find a better name):
only one at a time, with no time limit, so each is much stronger than one of hers - ranks x1 / x1.5 / x2, Pride the
ultimate x1 / x2 / x3; every sin gets its own kit, unlike hers (Wrath, Envy, Greed, Gluttony, Lust, Sloth, Pride as
listed); a contract needs a sacrifice - 10 / 20 / 30% of his life, Pride 40 / 50 / 60%; Deathwing's real strength is
still himself, so he has skills and attribute points; at level 20 a skill devours the sin and adds its stats to him
for 60 s.'

Models: "Deathwing [The Destroyer] - Black Dragon" by Dartz (Blizzard Entertainment) - its Visage Form is his own
form, its Black Dragon his dragon form (blackdragon.py).  The sins are the user's own downloads in E:\\War3\\Model\\
DeathWing: Lord Overheat, Ner'zhul (Shadowlands unit), Nhal'ish, Lord Marrowgar, Viscidus (Warcraft III Classic
packs with icons), a Macula Holder and the Savior of Warcraft (no icons).  All MDX 800, sequences already in time
order, read as data only.  Every texture is imported under war3mapImported\\Sins\\<sin>\\.

Deathwing (H0DW, strength, melee): his own skills on the engine's skill points (the normal rule: Q W E 3 levels, R 1)
  Q Shadowflame Lance  (A7H1)  a line Q_LEN long: Q_DMG + Q_K x strength, then Q_BURN a second for Q_T s
  W Molten Hide        (A7H2)  Spiked Carapace: +W_ARM armor, melee attackers take W_RET of their damage
  E Blood Tithe        (A7H3)  every enemy within E_R takes E_DMG + E_K x strength; he heals E_HEAL of it
  R Destroyer Unbound  (A7H4)  Avatar for R_T s (+R_ARM armor, +R_HP life, +R_DMG damage, half magic damage) and
                               his blows cleave R_CLEAVE and steal R_STEAL as life (A7H5 / A7H6 while it lasts)
  Levels 11-20 give him attribute points like every other hero (the AIW layer, lv_code.j).
Sin Codex (A7C0, O): a sin point per level, two more at level 20, awakens or raises a sin (3 ranks: hero level 1 /
  3 / 5, Pride 6 / 8 / 10).  The Aspect of Death's Black Dragon (G) is in it too.
Blood Covenant (A7V0, C) - the Soulshackler: ONE sin at a time, bound with no time limit, for a pact of blood:
  10 / 20 / 30% of his maximum life by rank, Pride 40 / 50 / 60% (half for the Aspect of Death).  Calling another
  sin releases the one at his side; a sin that rises a rank at his side takes its new shape at once.
  2026-12-16 (user): the pact is no longer paid out of his life once - while the sin serves him his MAXIMUM life is
  lower by it (NX_PactSet / NX_PactKeep; his own form only, see the Black Dragon), it grows when the sin rises a rank
  at his side and comes back when the sin falls, is released or devoured, or he dies.  The trial's boss still pays
  the old way.  Sin armor is half of what it was (ARMOR_F).
  Ranks scale a sin's life, armor and damage x1 / x1.5 / x2 (Pride x1 / x2 / x3), its spells by their levels.
  Q Wrath     Lord Overheat      melee: Searing Rage (cleave), Mounting Fury (every blow faster and harder), Berserk
  W Envy      Ner'zhul           ranged magic: Covetous Gaze (curse), Tempest of Envy (storm), Covet (copies an
                                 enemy hero's finest item for Deathwing - no divine items - while Envy lives)
  E Greed     Nhal'ish           Ill-Gotten Mending (heal), Hunger of Greed (life-stealing aura), Hoarded Souls
                                 (raises the fallen), Plunder (every attack steals gold, like a pillager)
  R Gluttony  Lord Marrowgar     Feast of Bones (skeletons and ghouls), Devour, Gorge (a hero it kills gives
                                 Deathwing part of its strongest attribute, for good)
  A Lust      a Macula Holder    Fatal Embrace (critical strike), Veil of Desire (invisible), Seduction (sleep),
                                 Enthrall (charm)
  S Sloth     Viscidus           Aura of Torpor (slow), Miasma (poison around it by rank), Hardened Hide; huge life
                                 and armor, slow feet
  D Pride     the Savior         Unworthy (descends: every enemy around crippled and cowering), Beneath Me (enemies
                                 near it deal less), Kneel! (stomp), Humiliation, Unyielding (it and Deathwing are
                                 immune to magic; it takes half damage from all but heroes)
  F Devour Sin (A7V8, hero level 20): the sin is consumed; for DEV_T s its life, armor and damage are his.
A computer player's Deathwing (NX_AI) learns his skills, spends his sin points (Pride first, then the sin it builds
on), keeps a sin at his side (Pride for big fights), casts his skills, makes the sin fight its own way and devours
it at level 20; the trial's Deathwing (deathwing.py) runs the same AI with every sin at rank III.
Untested in game: every part of it.
"""
import os
import types

import blackdragon
import deathwing
import heroes12

B1, BS, P, PD = heroes12.B1, heroes12.BS, heroes12.P, heroes12.PD
PAS = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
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
GROW = heroes12.GROW
RANK = heroes12.RANK
IMPORT_DIR = 'Sins'
ICON_PREFIX = 'BTNSin'
DRAGON, FLYER = blackdragon.DRAGON, blackdragon.FLYER
INT_TYPES = heroes12.INT_TYPES
DUMMY = deathwing.DUMMY

# sin (heroes12's soul keys) -> (folder in SIN_DIR, model file, archive name, icon stem or None, model scale,
#   built-in fallback model, fallback scale, built-in icon)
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
#  numbers
# ---------------------------------------------------------------------------------------------------------------
MULT, MULT_PRIDE = (1.0, 1.5, 2.0), (1.0, 2.0, 3.0)   # a sin's life, armor and damage by rank
# 2026-12-16 (user: 'the summons never go away, so they are too strong - lower their armor, they are too hard to
# kill'; halving was the user's pick): a sin's armor is half the old number at every rank (Sloth 4 / 6 / 8, Pride
# 3 / 6 / 9).
# The trial boss's Pride keeps BOSS_PRIDE_ARMOR (it mirrors Araz rank III).
ARMOR_F = 0.5
COST_N, COST_P0, COST_P, ASPECT_F = 0.10, 0.30, 0.10, 0.5   # the pact: 10 r % of his max life, Pride 30 + 10 r %
PACT_CAP = 0.75          # 2026-12-16: a pact (now on his maximum life) never takes more than this share of it
assert PACT_CAP > COST_P0 + 3 * COST_P
COV_CD, PRIDE_CD = 10.0, 45.0
DEV_T, DEV_CD, DEV_LEVEL = 60.0, 90.0, 20
MAX_POINTS = 22                                   # one sin point per level, two more at level 20
# his own skills
Q_LEN, Q_W, Q_DMG, Q_K, Q_BURN, Q_T, Q_MANA, Q_CD = 900.0, 175.0, (90, 160, 230), 1.0, (10, 20, 30), 3.0, (90, 100, 110), 10
W_RET, W_ARM = (0.20, 0.30, 0.40), (2, 4, 6)
E_R, E_DMG, E_K, E_HEAL, E_MANA, E_CD = 500.0, (80, 140, 200), 0.8, 0.5, (110, 120, 130), 14
R_ARM, R_HP, R_DMG, R_MAG, R_T, R_CD, R_MANA = 8, 1000, 40, 0.5, 25.0, 100, 150
R_CLEAVE, R_CLEAVE_R, R_STEAL = 0.5, 250.0, 0.25
# the sins
FURY_D, FURY_S, FURY_0, FURY_R, FURY_FADE = 0.05, 0.08, 3, 3, 3.0
CLEAVE, CLEAVE_R = (0.30, 0.45, 0.60), (200.0, 225.0, 250.0)
BSK_MOVE, BSK_ATK, BSK_TAKE, BSK_T, BSK_CD = (0.15, 0.22, 0.30), (0.40, 0.60, 0.80), 0.25, 12.0, 25.0
MISS, CURSE_T, CURSE_HT, CURSE_CD, CURSE_MANA = (0.20, 0.30, 0.40), 20.0, 10.0, 8.0, 40
STORM, STORM_R, STORM_T, STORM_CD, STORM_MANA = (30.0, 45.0, 60.0), 300.0, 8.0, 20.0, 100
COVET_CD, COVET_MANA, COVET_RANGE = (60.0, 50.0, 40.0), 75, 600.0
HEAL = (40.0, 60.0, 80.0)
VAMP = (0.15, 0.22, 0.30)
RAISE, RAISE_CD, RAISE_MANA = (2, 3, 4), 60.0, 150
PL_UNIT, PL_BLD = (0.10, 0.15, 0.20), (0.25, 0.375, 0.50)
SKEL, GHOULS, BONES_T = (2, 3, 4), (1, 1, 2), 40.0
DEV, DEV_CD_U = (4, 6, 8), 20.0
GORGE, GORGE_F, GORGE_CD, GORGE_MANA = (200.0, 300.0, 400.0), (0.10, 0.15, 0.20), (20.0, 16.0, 12.0), 75
CRIT, CRIT_X = (15.0, 22.0, 30.0), (2.5, 3.0, 3.5)
SLEEP, SLEEP_H, SLEEP_CD, SLEEP_MANA = (8.0, 12.0, 16.0), (4.0, 6.0, 8.0), 12.0, 75
CHARM, CHARM_CD, CHARM_MANA = (5, 6, 8), (60.0, 50.0, 40.0), 125
SLOW, SLOW_R = (0.15, 0.22, 0.30), 600.0
MIASMA, MIASMA_R = (20.0, 30.0, 40.0), (400.0, 600.0, 800.0)
HIDE = (8.0, 12.0, 16.0)
UNWORTHY_R, CRIP_MOVE, CRIP_ATK, CRIP_DMG, CRIP_T = (900.0, 1100.0, 1300.0), (0.20, 0.40, 0.60), (0.20, 0.40, 0.60), \
    (0.15, 0.30, 0.45), 6.0
BENEATH, BENEATH_R = 0.10, 900.0                  # 10 / 20 / 30 %
KNEEL, KNEEL_R, KNEEL_CD, KNEEL_MANA = (150.0, 300.0, 450.0), 400.0, 15.0, 75
DISDAIN = 0.5
# 2026-12-11 (user): the trial boss's Pride (Neutral Hostile, Alexstrasza's trial) is weaker than a player's: the stats
# of Araz rank III, Alexstrasza's void soul (lv_data.VOID_UNITS[3]: 6000 life, 12 armor, 115+1d30), and no Disdain
BOSS_PRIDE_HP, BOSS_PRIDE_ARMOR, BOSS_PRIDE_DMG = 6000, 12, (115, 30)
HUMBLE_T, HUMBLE_LESS, HUMBLE_MORE, HUMBLE_CD, HUMBLE_MANA = 8.0, (0.20, 0.40, 0.60), (0.15, 0.30, 0.45), 18.0, 100

# ---------------------------------------------------------------------------------------------------------------
#  the sins (unit types): rank I / II / III; k = 1..7 is the place in the codex and the covenant
# ---------------------------------------------------------------------------------------------------------------
GHOUL = 'n7K1'
_M = lambda *p: B1.join(('Abilities', 'Weapons') + p)
SOULS = [
    dict(key='fire', k=1, ids=('n7W1', 'n7W2', 'n7W3'), name='Wrath', base='nlv3', hp=1000, armor=3, dmg=(35, 10),
         cd=1.6, rng=128, atk='normal', weap='normal', mana=0, move=310, mvt='foot', def_='large', lvl=7, typ='',
         abil=('A7W1', 'A7W2', 'A7W3'), hot='Q', order='frenzy', corder='elementalfury', pos=(0, 0),
         desc='Lord Overheat, the Sin of Wrath, bound to Deathwing by a pact of blood.'),
    dict(key='water', k=2, ids=('n7E1', 'n7E2', 'n7E3'), name='Envy', base='unec', hp=700, armor=1, dmg=(30, 8),
         cd=1.8, rng=700, atk='magic', weap='missile', missile=_M('NecromancerMissile', 'NecromancerMissile.mdl'),
         mana=300, move=290, mvt='foot', def_='medium', lvl=7, typ='undead',
         abil=('A7E1', 'A7E2', 'A7E3'), hot='W', order='transmute', corder='tranquility', pos=(1, 0),
         desc="The spirit of Ner'zhul, the Sin of Envy, bound to Deathwing by a pact of blood."),
    dict(key='life', k=3, ids=('n7G1', 'n7G2', 'n7G3'), name='Greed', base='nvdw', hp=800, armor=2, dmg=(26, 8),
         cd=1.8, rng=500, atk='normal', weap='missile', missile=_M('VoidWalkerMissile', 'VoidWalkerMissile.mdl'),
         mana=300, move=290, mvt='hover', def_='medium', lvl=7, typ='',
         abil=('A7G1', 'A7G2', 'A7G3', 'A7G4'), hot='E', order='possession', corder='battleroar', pos=(2, 0),
         dpt=0.4, bsw=0.4,
         desc="Nhal'ish, the Sin of Greed, bound to Deathwing by a pact of blood."),
    dict(key='death', k=4, ids=('n7U1', 'n7U2', 'n7U3'), name='Gluttony', base='uabo', hp=1300, armor=3, dmg=(33, 10),
         cd=1.9, rng=128, atk='normal', weap='normal', mana=300, move=280, mvt='foot', def_='large', lvl=7,
         typ='undead', abil=('A7U1', 'A7U2', 'A7U3'), hot='R', order='stoneform', corder='darkconversion',
         pos=(3, 0), desc='Lord Marrowgar, the Sin of Gluttony, bound to Deathwing by a pact of blood.'),
    dict(key='shadow', k=5, ids=('n7L1', 'n7L2', 'n7L3'), name='Lust', base='ndqt', hp=750, armor=1, dmg=(31, 10),
         cd=1.5, rng=128, atk='normal', weap='normal', mana=300, move=320, mvt='foot', def_='medium', lvl=7, typ='',
         abil=('A7L1', 'A7L2', 'A7L3', 'A7L4'), hot='A', order='soulburn', corder='mindrot', pos=(0, 1),
         desc='A Macula Holder, the Sin of Lust, bound to Deathwing by a pact of blood.'),
    dict(key='light', k=6, ids=('n7S1', 'n7S2', 'n7S3'), name='Sloth', base='nsln', hp=1800, armor=8, dmg=(20, 8),
         cd=2.2, rng=128, atk='normal', weap='normal', mana=0, move=200, mvt='foot', def_='large', lvl=7, typ='',
         abil=('A7S1', 'A7S2', 'A7S3'), hot='S', order='unsummon', corder='magicleash', pos=(1, 1),
         desc='Viscidus, the Sin of Sloth, bound to Deathwing by a pact of blood.'),
    # 2026-12-11: base 3000 life / 75+1d15 (was 2000 / 55+1d10) so that every rank beats Araz, Alexstrasza's void
    # soul (3000 / 4500 / 6000 life, 71-90 / 91-115 / 116-145): Pride 3000 / 6000 / 9000, 76-90 / 152-181 / 227-271.
    # The Doom Guard (nbal) has two weapons and its first one hits only air: targs makes weapon 1 hit everything.
    dict(key='void', k=7, ids=('n7P1', 'n7P2', 'n7P3'), name='Pride', base='nbal', hp=3000, armor=6, dmg=(75, 15),
         targs='ground,structure,debris,air,item,ward',
         cd=1.6, rng=150, atk='chaos', weap='normal', mana=300, move=300, mvt='hover', def_='large', lvl=10, typ='',
         abil=('A7P1', 'A7P2', 'A7P3', 'A7P5', 'A7P4'), hot='D', order='summonphoenix', corder='whirlwind',
         pos=(2, 1), desc='The Savior, the Sin of Pride, bound to Deathwing by a pact of blood.'),
]
SOUL_BY_KEY = {s['key']: s for s in SOULS}
assert [s['k'] for s in SOULS] == list(range(1, 8))
for _s in SOULS:
    assert all(_s['ids'][i][:3] == _s['ids'][0][:3] and ord(_s['ids'][i][3]) == ord(_s['ids'][0][3]) + i
               for i in range(3)), _s['ids']


def _mult(s):
    return MULT_PRIDE if s['key'] == 'void' else MULT


def _stats(s, lv):
    """life, armor and damage of a sin at rank lv (0-based)"""
    m = _mult(s)[lv]
    b, sd = s['dmg']
    sides = max(1, int(sd * m + 0.5))
    avg = (b + (1 + sd) / 2.0) * m
    base = int(avg - (1 + sides) / 2.0 + 0.5)
    return dict(hp=int(s['hp'] * m + 0.5), armor=int(s['armor'] * m * ARMOR_F + 0.5), base=base, sides=sides,
                lo=base + 1, hi=base + sides, lvl=s['lvl'] + lv)


def _need(key, rank):
    """hero level needed for a rank (1-based): Pride at 6 / 8 / 10"""
    return 2 * rank + 4 if key == 'void' else 2 * rank - 1


def _cost(key, rank):
    return COST_P0 + COST_P * rank if key == 'void' else COST_N * rank


def _pc(x):
    return '%d%%' % round(x * 100)


def _pf(x):
    """_pc for a text that is a format string itself"""
    return _pc(x).replace('%', '%%')


def _n(x):
    return ('%d' % x) if float(x) == int(x) else ('%g' % x)


def _ranks3(fmt, *cols):
    """three per-rank strings: fmt % (col[0], ...), (col[1], ...), ..."""
    return [fmt % tuple(c[i] for c in cols) for i in range(3)]


# ---------------------------------------------------------------------------------------------------------------
#  the sins' abilities: every one has 3 levels = the rank of its sin (set by JASS when the sin comes)
#  (id, base, name, hotkey or '', (x, y), art, short per rank, tooltip per rank, {field: value or [3 values]})
# ---------------------------------------------------------------------------------------------------------------
_TG_HERO = 'enemies,ground,air,hero'
_TG_ANY = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
TORPOR_TARGETS = 'air,ground,enemy,vuln,invu'
_CL = lambda o: {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': o}
SA = [
    # Wrath
    ('A7W1', 'ACce', 'Searing Rage', '', (0, 2), PAS + 'PASBTNCleavingAttack.blp',
     _ranks3('cleaves %s of each blow within %d of its target', [_pc(x) for x in CLEAVE], CLEAVE_R),
     _ranks3('Each blow cleaves |cffffcc00%s|r of its damage to the enemies within %d of its target.',
             [_pc(x) for x in CLEAVE], CLEAVE_R),
     {'nca1': list(CLEAVE), 'aare': list(CLEAVE_R)}),
    ('A7W2', 'ACev', 'Mounting Fury', '', (1, 2), P + 'BTNUnholyFrenzy.blp',
     _ranks3('+%s attack speed and +%s damage per blow, up to %d blows', [_pc(FURY_S)] * 3, [_pc(FURY_D)] * 3,
             [FURY_0 + FURY_R * r for r in (1, 2, 3)]),
     _ranks3('Every blow feeds his fury: |cffffcc00+%s|r attack speed and |cffffcc00+%s|r damage each, up to '
             '|cffffcc00%d|r blows. The fury fades ' + _n(FURY_FADE) + ' seconds after his last blow.',
             [_pc(FURY_S)] * 3, [_pc(FURY_D)] * 3, [FURY_0 + FURY_R * r for r in (1, 2, 3)]),
     {'Eev1': 0.0}),
    ('A7W3', 'Absk', 'Berserk', 'E', (2, 2), P + 'BTNBerserkForTrolls.blp',
     _ranks3('+%s attack speed, +%s movement for ' + _n(BSK_T) + ' s', [_pc(x) for x in BSK_ATK],
             [_pc(x) for x in BSK_MOVE]),
     _ranks3('He goes berserk for ' + _n(BSK_T) + ' seconds: |cffffcc00+%s|r attack speed and +%s movement speed, '
             'but he takes ' + _pf(BSK_TAKE) + ' more damage.|n|nCooldown: ' + _n(BSK_CD) + ' seconds.',
             [_pc(x) for x in BSK_ATK], [_pc(x) for x in BSK_MOVE]),
     {'bsk1': list(BSK_MOVE), 'bsk2': list(BSK_ATK), 'bsk3': BSK_TAKE, 'adur': BSK_T, 'ahdu': BSK_T,
      'acdn': BSK_CD, 'amcs': 0}),
    # Envy
    ('A7E1', 'ACcs', 'Covetous Gaze', 'Q', (0, 2), P + 'BTNCurse.blp',
     _ranks3('(autocast curse) %s of the target\'s attacks miss', [_pc(x) for x in MISS]),
     _ranks3('Envy clouds an enemy\'s eyes: |cffffcc00%s|r of its attacks miss for ' + _n(CURSE_T) + ' seconds ('
             + _n(CURSE_HT) + ' on heroes). Autocast.|n|nCooldown: ' + _n(CURSE_CD) + ' seconds.',
             [_pc(x) for x in MISS]),
     {'Crs': list(MISS), 'adur': CURSE_T, 'ahdu': CURSE_HT, 'amcs': CURSE_MANA, 'acdn': CURSE_CD, 'aran': 700.0}),
    ('A7E2', 'ACmo', 'Tempest of Envy', 'W', (1, 2), P + 'BTNMonsoon.blp',
     _ranks3('a storm of %s damage a second for ' + _n(STORM_T) + ' s', [_n(x) for x in STORM]),
     _ranks3('A storm of envious souls churns over the target area for ' + _n(STORM_T) + ' seconds: |cffffcc00%s|r '
             'damage per second to the enemies within ' + _n(STORM_R) + '.|n|nCooldown: ' + _n(STORM_CD) + ' seconds.',
             [_n(x) for x in STORM]),
     {'Esf1': list(STORM), 'Esf2': 1.0, 'aare': STORM_R, 'adur': STORM_T, 'ahdu': STORM_T, 'amcs': STORM_MANA,
      'acdn': STORM_CD, 'aran': 650.0}),
    ('A7E3', 'ANcl', 'Covet', 'E', (2, 2), P + 'BTNSpellSteal.blp',
     _ranks3('copies an enemy hero\'s finest item for Deathwing, at most %d at a time', [1, 2, 3]),
     _ranks3('Envy covets an enemy hero\'s finest item: Deathwing gets a copy of it (no divine items, no trophies) '
             'for as long as Envy lives - at most |cffffcc00%d|r at a time. A coveted copy cannot be sold or dropped.'
             '|n|nCooldown: %s seconds.', [1, 2, 3], [_n(x) for x in COVET_CD]),
     dict(_CL('spellsteal'), atar=_TG_HERO, aran=COVET_RANGE, amcs=COVET_MANA, acdn=list(COVET_CD), aani='spell')),
    # Greed
    ('A7G1', 'Ahea', 'Ill-Gotten Mending', 'Q', (0, 2), P + 'BTNHeal.blp',
     _ranks3('(autocast) heals an ally for %s', [_n(x) for x in HEAL]),
     _ranks3('Heals a wounded ally for |cffffcc00%s|r hit points. Autocast.', [_n(x) for x in HEAL]),
     {'Hea1': list(HEAL), 'amcs': 5, 'acdn': 1.25, 'aran': 500.0}),
    ('A7G2', 'ACvp', 'Hunger of Greed', '', (1, 2), PAS + 'PASBTNVampiricAura.blp',
     _ranks3('melee allies around steal %s of their damage as life', [_pc(x) for x in VAMP]),
     _ranks3('Melee allies within 900 steal |cffffcc00%s|r of the damage of their attacks as hit points.',
             [_pc(x) for x in VAMP]),
     {'Uav1': list(VAMP), 'aare': 900.0}),
    ('A7G3', 'AHre', 'Hoarded Souls', 'E', (2, 2), P + 'BTNResurrection.blp',
     _ranks3('brings back %d fallen allied units', RAISE),
     _ranks3('Brings back to life up to |cffffcc00%d|r fallen allied units (not heroes) within 600 of Greed, at full '
             'health.|n|nCooldown: ' + _n(RAISE_CD) + ' seconds.', RAISE),
     {'Hre1': list(RAISE), 'aare': 600.0, 'amcs': RAISE_MANA, 'acdn': RAISE_CD}),
    ('A7G4', 'ACev', 'Plunder', '', (3, 2), PAS + 'PASBTNPillage.blp',
     _ranks3('every attack steals gold: %s of the damage on units, %s on buildings', [_pc(x) for x in PL_UNIT],
             [_pc(x) for x in PL_BLD]),
     _ranks3('Every attack of Greed plunders the owner of what it hits: gold worth |cffffcc00%s|r of the damage on '
             'units and |cffffcc00%s|r on buildings, taken from the enemy player (creeps give half, taken from no '
             'one).', [_pc(x) for x in PL_UNIT], [_pc(x) for x in PL_BLD]),
     {'Eev1': 0.0}),
    # Gluttony
    ('A7U1', 'ACrd', 'Feast of Bones', 'Q', (0, 2), P + 'BTNRaiseDeadOn.blp',
     _ranks3('(autocast) raises %d skeletons and %d ghoul(s) from a corpse', SKEL, GHOULS),
     _ranks3('Raises |cffffcc00%d|r Skeleton Warriors and |cffffcc00%d|r Gorging Ghoul(s) from a corpse; they serve '
             'for ' + _n(BONES_T) + ' seconds. Autocast.|n|nCooldown: 10 seconds.', SKEL, GHOULS),
     {'Rai1': list(SKEL), 'Rai2': list(GHOULS), 'Rai3': 'uske', 'Rai4': GHOUL, 'Raiu': 'uske', 'adur': BONES_T,
      'ahdu': BONES_T, 'amcs': 60, 'acdn': 10.0, 'aare': 900.0, 'aran': 600.0}),
    ('A7U2', 'ACdv', 'Devour', 'W', (1, 2), P + 'BTNDevour.blp',
     _ranks3('swallows an enemy unit of level %d or less whole', DEV),
     _ranks3('Swallows an enemy unit of level |cffffcc00%d|r or less (not a hero) whole and digests it until it dies.'
             '|n|nCooldown: ' + _n(DEV_CD_U) + ' seconds.', DEV),
     {'Dev1': list(DEV), 'amcs': 75, 'acdn': DEV_CD_U}),
    ('A7U3', 'ANcl', 'Gorge', 'E', (2, 2), P + 'BTNCannibalize.blp',
     _ranks3('%s damage; a hero it kills gives Deathwing %s of its strongest attribute', [_n(x) for x in GORGE],
             [_pc(x) for x in GORGE_F]),
     _ranks3('Gluttony tears into an enemy: |cffffcc00%s|r damage. A hero it gorges to death feeds Deathwing: he '
             'keeps |cffffcc00%s|r of that hero\'s strongest attribute, for good.|n|nCooldown: %s seconds.',
             [_n(x) for x in GORGE], [_pc(x) for x in GORGE_F], [_n(x) for x in GORGE_CD]),
     dict(_CL('cannibalize'), atar=_TG_ANY, aran=200.0, amcs=GORGE_MANA, acdn=list(GORGE_CD), aani='spell')),
    # Lust
    ('A7L1', 'ACct', 'Fatal Embrace', '', (0, 2), PAS + 'PASBTNCriticalStrike.blp',
     _ranks3('%s chance of %sx damage', [_n(x) + '%' for x in CRIT], [_n(x) for x in CRIT_X]),
     _ranks3('|cffffcc00%s%%|r chance to strike for |cffffcc00%s|r times the damage.', [_n(x) for x in CRIT],
             [_n(x) for x in CRIT_X]),
     {'Ocr1': list(CRIT), 'Ocr2': list(CRIT_X)}),
    ('A7L2', 'Apiv', 'Veil of Desire', '', (1, 2), P + 'BTNInvisibility.blp',
     ['permanently invisible'] * 3,
     ['Permanently invisible to enemies that cannot detect her.'] * 3,
     {'Gho1': 1}),
    ('A7L3', 'ACsl', 'Seduction', 'E', (2, 2), P + 'BTNSleep.blp',
     _ranks3('puts an enemy to sleep for %s s (%s on heroes)', [_n(x) for x in SLEEP], [_n(x) for x in SLEEP_H]),
     _ranks3('Lulls an enemy into a sweet sleep for |cffffcc00%s|r seconds (%s on heroes); a blow wakes it.|n|n'
             'Cooldown: ' + _n(SLEEP_CD) + ' seconds.', [_n(x) for x in SLEEP], [_n(x) for x in SLEEP_H]),
     {'adur': list(SLEEP), 'ahdu': list(SLEEP_H), 'amcs': SLEEP_MANA, 'acdn': SLEEP_CD, 'aran': 600.0}),
    ('A7L4', 'ACch', 'Enthrall', 'R', (3, 2), P + 'BTNCharm.blp',
     _ranks3('takes an enemy unit of level %d or less for good', CHARM),
     _ranks3('Takes an enemy unit of level |cffffcc00%d|r or less (not a hero) for Deathwing, for good.|n|n'
             'Cooldown: %s seconds.', CHARM, [_n(x) for x in CHARM_CD]),
     {'Nch1': list(CHARM), 'amcs': CHARM_MANA, 'acdn': list(CHARM_CD), 'aran': 700.0}),
    # Sloth
    # 2026-12-11: a negative Endurance Aura for enemies only; the Tornado's Slow Aura (Aasl) slowed allies as well
    ('A7S1', 'AOae', 'Aura of Torpor', '', (0, 2), P + 'BTNSlow.blp',
     _ranks3('enemies around move and attack %s slower', [_pc(x) for x in SLOW]),
     _ranks3('Enemies within ' + _n(SLOW_R) + ' move and attack |cffffcc00%s|r slower.', [_pc(x) for x in SLOW]),
     {'Oae1': [-x for x in SLOW], 'Oae2': [-x for x in SLOW], 'aare': SLOW_R, 'atar': TORPOR_TARGETS,
      'abuf': 'Basl'}),
    ('A7S2', 'ACev', 'Miasma', '', (1, 2), PAS + 'PASBTNPlagueCloud.blp',
     _ranks3('%s poison damage a second to every enemy within %s', [_n(x) for x in MIASMA],
             [_n(x) for x in MIASMA_R]),
     _ranks3('Sloth oozes poison: every enemy within |cffffcc00%s|r takes |cffffcc00%s|r poison damage per second.',
             [_n(x) for x in MIASMA_R], [_n(x) for x in MIASMA]),
     {'Eev1': 0.0}),
    ('A7S3', 'Assk', 'Hardened Hide', '', (2, 2), PAS + 'PASBTNHardenedSkin.blp',
     _ranks3('every blow against it is %s damage weaker', [_n(x) for x in HIDE]),
     _ranks3('Every blow against Sloth is |cffffcc00%s|r damage weaker (at least 3 gets through).',
             [_n(x) for x in HIDE]),
     {'Ssk1': 100.0, 'Ssk2': 3.0, 'Ssk3': list(HIDE), 'Ssk4': 1, 'Ssk5': 1}),
    # Pride
    ('A7P1', 'ACev', 'Unworthy', '', (0, 2), P + 'BTNHowlOfTerror.blp',
     _ranks3('when it descends, enemies within %s are crippled for ' + _n(CRIP_T) + ' s (%s slower, %s less damage)',
             [_n(x) for x in UNWORTHY_R], [_pc(x) for x in CRIP_MOVE], [_pc(x) for x in CRIP_DMG]),
     _ranks3('When Pride descends every enemy within |cffffcc00%s|r cowers before it for ' + _n(CRIP_T) + ' seconds: '
             '|cffffcc00%s|r slower movement and attacks, |cffffcc00%s|r less damage.',
             [_n(x) for x in UNWORTHY_R], [_pc(x) for x in CRIP_MOVE], [_pc(x) for x in CRIP_DMG]),
     {'Eev1': 0.0}),
    ('A7P2', 'ACev', 'Beneath Me', '', (1, 2), PAS + 'PASBTNCommand.blp',
     _ranks3('enemies within ' + _n(BENEATH_R) + ' deal %s less damage', [_pc(BENEATH * r) for r in (1, 2, 3)]),
     _ranks3('Enemies within ' + _n(BENEATH_R) + ' of Pride deal |cffffcc00%s|r less damage.',
             [_pc(BENEATH * r) for r in (1, 2, 3)]),
     {'Eev1': 0.0}),
    ('A7P3', 'AOws', 'Kneel!', 'E', (2, 2), P + 'BTNWarStomp.blp',
     _ranks3('%s damage and a 2 s stun within ' + _n(KNEEL_R), [_n(x) for x in KNEEL]),
     _ranks3('Pride commands the enemies within ' + _n(KNEEL_R) + ' to kneel: |cffffcc00%s|r damage and a 2 second '
             'stun (1 second on heroes).|n|nCooldown: ' + _n(KNEEL_CD) + ' seconds.', [_n(x) for x in KNEEL]),
     {'Wrs1': list(KNEEL), 'aare': KNEEL_R, 'adur': 2.0, 'ahdu': 1.0, 'amcs': KNEEL_MANA, 'acdn': KNEEL_CD}),
    ('A7P5', 'ANcl', 'Humiliation', 'R', (3, 2), P + 'BTNHex.blp',
     _ranks3('an enemy deals %s less and takes %s more for ' + _n(HUMBLE_T) + ' s',
             [_pc(x) for x in HUMBLE_LESS], [_pc(x) for x in HUMBLE_MORE]),
     _ranks3('Pride humiliates an enemy for ' + _n(HUMBLE_T) + ' seconds: it deals |cffffcc00%s|r less damage and '
             'takes |cffffcc00%s|r more.|n|nCooldown: ' + _n(HUMBLE_CD) + ' seconds.',
             [_pc(x) for x in HUMBLE_LESS], [_pc(x) for x in HUMBLE_MORE]),
     dict(_CL('hex'), atar=_TG_ANY, aran=700.0, amcs=HUMBLE_MANA, acdn=HUMBLE_CD, aani='spell')),
    ('A7P4', 'ACmi', 'Unyielding', '', (3, 1), PAS + 'PASBTNMagicImmunity.blp',
     ['immune to magic, and so is Deathwing while it lives; half damage from all but heroes'] * 3,
     ['Immune to magic, and so is Deathwing while Pride lives. |cffffcc00Disdain:|r Pride takes ' + _pc(1 - DISDAIN)
      + ' less damage from anything that is not a hero.'] * 3,
     {}),
]
SA_BY_ID = {a[0]: a for a in SA}
assert all(a in SA_BY_ID for s in SOULS for a in s['abil']) and len(SA) == sum(len(s['abil']) for s in SOULS)
COVET, GORGE_ID, HUMBLE_ID = 'A7E3', 'A7U3', 'A7P5'
UNYIELD, CRIPPLE = 'A7P6', 'A7P7'                 # hidden: Deathwing's immunity while Pride lives, Unworthy's cripple

# ---------------------------------------------------------------------------------------------------------------
#  Deathwing's own skills
# ---------------------------------------------------------------------------------------------------------------
SKILL_Q, SKILL_W, SKILL_E, SKILL_R = 'A7H1', 'A7H2', 'A7H3', 'A7H4'
UNBOUND_CLEAVE, UNBOUND_STEAL = 'A7H5', 'A7H6'
UHAB = ','.join((SKILL_Q, SKILL_W, SKILL_E, SKILL_R))
BUFF_R = 'BHav'
SKILLS = [
    (SKILL_Q, 'ANcl', 0, 'Q', 'Shadowflame Lance', P + 'BTNIncinerate.blp', P + 'BTNIncinerate.blp', 3, Q_MANA,
     (Q_CD,) * 3,
     _ranks3('Deathwing hurls a lance of shadowflame ' + _n(Q_LEN) + ' long: every enemy in its path takes |cffffcc00%d '
             '+ strength|r magic damage and burns for |cffffcc00%d|r damage per second for ' + _n(Q_T) + ' seconds.'
             '|n|nCooldown: ' + _n(Q_CD) + ' seconds.', Q_DMG, Q_BURN),
     'Hurls a lance of shadowflame through a line of enemies; they burn.|n|n' + '|n'.join(
         _ranks3('|cffffcc00Level %d|r - %d + strength damage, %d burn per second.', (1, 2, 3), Q_DMG, Q_BURN)),
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'carrionswarm', 'aran': Q_LEN,
      'aani': 'spell'}),
    (SKILL_W, 'AUts', 1, 'W', 'Molten Hide', PAS + 'PASBTNThornShield.blp', P + 'BTNThornShield.blp', 3, (0, 0, 0),
     (0, 0, 0),
     _ranks3('Molten scales cover his hide: |cffffcc00+%d|r armor, and melee attackers take |cffffcc00%s|r of the '
             'damage they deal him.', W_ARM, [_pc(x) for x in W_RET]),
     'Molten scales: more armor, and melee attackers burn on them.|n|n' + '|n'.join(
         _ranks3('|cffffcc00Level %d|r - +%d armor, %s returned.', (1, 2, 3), W_ARM, [_pc(x) for x in W_RET])),
     {'Uts1': list(W_RET), 'Uts2': 1.0, 'Uts3': [float(x) for x in W_ARM]}),
    (SKILL_E, 'ANcl', 2, 'E', 'Blood Tithe', P + 'BTNDeathPact.blp', P + 'BTNDeathPact.blp', 3, E_MANA, (E_CD,) * 3,
     _ranks3('Every enemy within ' + _n(E_R) + ' pays a tithe of blood: |cffffcc00%d + ' + _n(E_K) + ' x strength|r '
             'magic damage, and Deathwing heals |cffffcc00' + _pf(E_HEAL) + '|r of all the damage dealt.|n|n'
             'Cooldown: ' + _n(E_CD) + ' seconds.', E_DMG),
     'Every enemy around pays a tithe of blood; Deathwing drinks half of it.|n|n' + '|n'.join(
         _ranks3('|cffffcc00Level %d|r - %d + ' + _n(E_K) + ' x strength damage.', (1, 2, 3), E_DMG)),
     {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'howlofterror', 'aani': 'spell'}),
    (SKILL_R, 'AHav', 3, 'R', 'Destroyer Unbound', P + 'BTNAvatar.blp', P + 'BTNAvatar.blp', 1, (R_MANA,), (R_CD,),
     ['The Destroyer breaks his bonds for ' + _n(R_T) + ' seconds: |cffffcc00+%d|r armor, |cffffcc00+%d|r hit points, '
      '|cffffcc00+%d|r damage and half damage from spells; his blows cleave |cffffcc00%s|r of their damage within %s '
      'and steal |cffffcc00%s|r as life.|n|nCooldown: %d seconds.'
      % (R_ARM, R_HP, R_DMG, _pc(R_CLEAVE), _n(R_CLEAVE_R), _pc(R_STEAL), R_CD)],
     'The Destroyer breaks his bonds: more armor, life and damage, cleaving blows that steal life (%s s).|n|n'
     '|cffffcc00Needs hero level 6.|r' % _n(R_T),
     {'Hav1': float(R_ARM), 'Hav2': float(R_HP), 'Hav3': float(R_DMG), 'Hav4': R_MAG, 'adur': R_T, 'ahdu': R_T}),
]

# ---------------------------------------------------------------------------------------------------------------
#  the Sin Codex (learn) and the Blood Covenant (call)
# ---------------------------------------------------------------------------------------------------------------
CODEX, COV = 'A7C0', 'A7V0'
DEVOUR = COV[:3] + '8'
CODEX_ART = P + 'BTNBookOfTheDead.blp'
COV_ART = P + 'BTNSacrifice.blp'
DEVOUR_ART = P + 'BTNDarkRitual.blp'
CODEX_ORDER, COV_ORDER, DEVOUR_ORDER = 'replenish', 'magicdefense', 'restoration'
CODEX_DESC = ('Deathwing earns a |cffffcc00sin point|r with every level (two more at level 20) and spends it here to '
              'awaken a sin or raise it to its next rank: rank II needs hero level 3, rank III level 5, and the Sin '
              'of Pride needs level 6, 8 and 10. He calls his sins from the |cffffcc00Blood Covenant|r (C).')
COV_DESC = ('The Soulshackler binds |cffffcc00one sin at a time|r with a pact of blood: it serves him with no time '
            'limit until it falls, he calls another or he dies. While it serves him his |cffffcc00maximum hit '
            'points|r are lower by its pact - 10 / 20 / 30%% for a sin of rank I / II / III, 40 / 50 / 60%% for Pride '
            '(half for the Aspect of Death; not in the Black Dragon form) - and they come back when it falls, is '
            'released or devoured. A sin raised a rank while at his side takes its new shape at once, and its pact '
            'grows with it.|n'
            'Ranks make a sin x1 / x1.5 / x2 as strong (Pride x1 / x2 / x3).|n|n'
            'At hero level %d: |cffffcc00Devour Sin|r (F).' % DEV_LEVEL)
DEVOUR_TIP = ('Deathwing devours the sin bound to him: for |cffffcc00%d|r seconds its maximum hit points, armor and '
              'damage are added to his own, and he heals as much life as it had left. The sin is gone - a new pact '
              'calls it back.|n|n|cffffcc00Hero level %d.|r Cooldown: %d seconds.' % (DEV_T, DEV_LEVEL, DEV_CD))
INTRO = {
    'fire': '|cffff4020Wrath|r, Lord Overheat: a melee brute whose burning blows cleave through crowds - the longer he '
            'fights, the faster and harder he strikes.',
    'water': "|cff60ff60Envy|r, the spirit of Ner'zhul: a ranged caster whose attacks are magic; he curses, raises a "
             'storm and covets the finest items of enemy heroes for his master.',
    'life': "|cffffd700Greed|r, Nhal'ish: he heals, lets his allies drink the life they take, brings the fallen back "
            'and plunders gold with every blow.',
    'death': '|cffc0c0a0Gluttony|r, Lord Marrowgar: he raises skeletons and ghouls, swallows the living whole and '
             'gorges on heroes - a hero he gorges to death feeds Deathwing its strongest attribute.',
    'shadow': '|cffff60c0Lust|r, a Macula Holder: an invisible seductress whose fatal embrace strikes for many times '
              'the damage; she lulls her prey to sleep and enthralls it.',
    'light': '|cff80a060Sloth|r, Viscidus: slow and all but unbreakable - a mountain of life and armor whose torpor '
             'slows every enemy around and whose miasma poisons them.',
    'void': '|cffb050ffPride|r, the Savior: the ultimate sin. When he descends every enemy around cowers; foes near '
            'him deal less damage, he and Deathwing are immune to magic, and he scorns all but heroes.',
}
TEXT = {
    'FORM': 'Deathwing makes his pacts in his mortal guise only.',
    'NOPTS': 'No sin points left - Deathwing earns one with every level.',
    'HINT1': '|cffffcc00Deathwing|r has ',
    'HINT2': ' sin point(s): open the |cffffcc00Sin Codex|r (O) to awaken a sin, then call it from the '
             '|cffffcc00Blood Covenant|r (C).',
    'RESET': "Deathwing's pacts are broken - every sin point is free again.",
    'DEVOUR': '|cffffcc00Deathwing|r reached level 20: |cff9070ffDevour Sin|r (Blood Covenant, F) - he can devour the '
              'sin bound to him and take its strength for 60 seconds.',
}


def _title(s):
    return 'Sin of ' + s['name']


def _rank_text(s, lv):
    """what rank lv (0-based) of a sin is: its numbers and what its spells do"""
    st = _stats(s, lv)
    kind = {'magic': 'magic ', 'chaos': 'chaos '}.get(s['atk'], '')
    reach = 'melee' if s['rng'] <= 200 else 'range %d' % s['rng']
    head = '%d hit points, %d armor, %d-%d %sdamage (%s)' % (st['hp'], st['armor'], st['lo'], st['hi'], kind, reach)
    if s['key'] == 'light':
        head += ', slow on its feet'
    parts = [head + '.']
    for a in s['abil']:
        e = SA_BY_ID[a]
        parts.append('|cff80ff80%s|r: %s.' % (e[2], e[6][lv]))
    return '|n'.join(parts)


def _pact(s, r):
    c = _cost(s['key'], r)
    return ('|cffff4040Pact of blood:|r his maximum hit points are %s lower while it serves him (%s for the Aspect of '
            'Death). One sin at a time, with no time limit - calling another releases it.' % (_pc(c), _pc(c * ASPECT_F)))


def _codex_tips(s):
    out = []
    for r in (1, 2, 3):
        verb = 'Awaken' if r == 1 else 'Raise'
        out.append(('%s %s [|cffffcc00%s|r] - rank %s' % (verb, _title(s), s['hot'], RANK[r - 1]),
                    INTRO[s['key']] + '|n|n' + _rank_text(s, r - 1)
                    + '|n|n|cffffcc00Costs 1 sin point. Needs hero level %d.|r' % _need(s['key'], r)))
    out.append(('%s [|cffffcc00%s|r] - fully awakened' % (_title(s), s['hot']),
                INTRO[s['key']] + '|n|n' + _rank_text(s, 2)))
    return out


def _cov_tips(s):
    cd = PRIDE_CD if s['key'] == 'void' else COV_CD
    out = [('%s [|cffffcc00%s|r] - not awakened' % (_title(s), s['hot']),
            'Awaken it in the |cffffcc00Sin Codex|r (O) first.|n|n' + INTRO[s['key']])]
    for r in (1, 2, 3):
        out.append(('Call %s [|cffffcc00%s|r] - rank %s' % (_title(s), s['hot'], RANK[r - 1]),
                    INTRO[s['key']] + '|n|n' + _rank_text(s, r - 1) + '|n|n' + _pact(s, r)
                    + '|n|cffffcc00Cooldown:|r %s seconds.' % _n(cd)))
    return out


# ---------------------------------------------------------------------------------------------------------------
#  heroes12's model helpers, reading this module's globals
# ---------------------------------------------------------------------------------------------------------------
def _adopt(name):
    f = getattr(heroes12, name)
    g = types.FunctionType(f.__code__, globals(), name, f.__defaults__, f.__closure__)
    g.__kwdefaults__ = f.__kwdefaults__
    g.__doc__ = f.__doc__
    globals()[name] = g


for _name in ('soul_model', 'soul_icon'):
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
def _field_maker():
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        typ = 0 if m['type'] in INT_TYPES else abilities.TYPE.get(m['type'], 3)
        # a field id is 4 bytes in the file: Curse's 'Crs' is written 'Crs\0'
        return (fid.ljust(4, '\0'), typ, lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0
    return F, leveled


def _put(F, leveled, ms, fields, levels, nid):
    for fid, v in fields.items():
        if leveled(fid):
            vals = v if isinstance(v, list) else [v] * levels
            assert len(vals) == levels, (nid, fid)
            ms += [F(fid, x, lv) for lv, x in enumerate(vals, 1)]
        else:
            assert not isinstance(v, list), (nid, fid)
            ms.append(F(fid, v))


def _skill_entries(F, leveled):
    """his four hero skills (learn tooltips list every level)"""
    out = []
    for nid, base, x, key, name, art, rart, levels, mana, cd, tips, rtip, fields in SKILLS:
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('alev', levels), F('aher', 1), F('aart', art), F('arar', rart), F('arut', rtip),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        _put(F, leveled, ms, fields, levels, nid)
        for lv in range(1, levels + 1):
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv),
                   F('aub1', tips[lv - 1], lv), F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
        out.append((base, nid, ms))
    return out


def _sin_ability_entries(F, leveled):
    out = []
    for nid, base, name, hot, (x, y), art, short, tips, fields in SA:
        ms = [F('anam', name), F('alev', 3), F('aher', 0), F('abpx', x), F('abpy', y), F('aart', art)]
        if hot:
            ms.append(F('ahky', hot))
        _put(F, leveled, ms, fields, 3, nid)
        for lv in range(1, 4):
            ms += [F('atp1', '%s%s - [|cffffcc00Rank %s|r]' % (name, ' [|cffffcc00%s|r]' % hot if hot else '',
                                                               RANK[lv - 1]), lv),
                   F('aub1', tips[lv - 1], lv)]
        out.append((base, nid, ms))
    return out


def _book_entries(F, leveled, h12):
    """the codex and covenant buttons, Devour Sin and the two spell books"""
    out = []
    for s in SOULS:
        art = soul_icon(s['key'], h12)
        cd = PRIDE_CD if s['key'] == 'void' else COV_CD
        for book, tips, order, aani, cdn in ((CODEX, _codex_tips(s), s['corder'], '', 0.0),
                                              (COV, _cov_tips(s), s['order'], 'spell', cd)):
            nid = book[:3] + str(s['k'])
            ms = [F('anam', ('Codex: ' if book == CODEX else 'Covenant: ') + _title(s)), F('ahky', s['hot']),
                  F('abpx', s['pos'][0]), F('abpy', s['pos'][1]), F('aher', 0), F('alev', 4), F('aart', art),
                  F('aani', aani)]
            for lv, (title, tip) in enumerate(tips, 1):
                ms += [F('atp1', title, lv), F('aub1', tip, lv), F('amcs', 0, lv), F('acdn', cdn, lv),
                       F('Ncl1', 0.0, lv), F('Ncl2', 0, lv), F('Ncl3', 1, lv), F('Ncl4', 0.0, lv), F('Ncl5', 0, lv),
                       F('Ncl6', order, lv)]
            out.append(('ANcl', nid, ms))
    ms = [F('anam', 'Devour Sin'), F('ahky', 'F'), F('abpx', 3), F('abpy', 1), F('aher', 0), F('alev', 1),
          F('aart', DEVOUR_ART), F('aani', 'spell'), F('atp1', 'Devour Sin [|cffffcc00F|r]', 1),
          F('aub1', DEVOUR_TIP, 1), F('amcs', 0, 1), F('acdn', DEV_CD, 1), F('Ncl1', 0.0, 1), F('Ncl2', 0, 1),
          F('Ncl3', 1, 1), F('Ncl4', 0.0, 1), F('Ncl5', 0, 1), F('Ncl6', DEVOUR_ORDER, 1)]
    out.append(('ANcl', DEVOUR, ms))
    # the codex: its level shows the free sin points (level - 1)
    book = ','.join([CODEX[:3] + str(s['k']) for s in SOULS] + [blackdragon.BTN])
    ms = [F('anam', 'Sin Codex'), F('ahky', 'O'), F('abpx', 2), F('abpy', 1), F('aher', 0), F('alev', MAX_POINTS + 1),
          F('aart', CODEX_ART)]
    for lv in range(1, MAX_POINTS + 2):
        n = lv - 1
        ms += [F('atp1', 'Sin Codex [|cffffcc00O|r] - |cffffcc00%d|r sin point%s' % (n, '' if n == 1 else 's'), lv),
               F('aub1', CODEX_DESC, lv), F('spb1', book, lv), F('spb2', 0, lv),
               F('spb3', book.count(',') + 1, lv), F('spb4', book.count(',') + 1, lv), F('spb5', CODEX_ORDER, lv)]
    out.append(('Aspb', CODEX, ms))
    book = ','.join([COV[:3] + str(s['k']) for s in SOULS] + [DEVOUR])
    ms = [F('anam', 'Blood Covenant'), F('ahky', 'C'), F('abpx', 1), F('abpy', 1), F('aher', 0), F('alev', 1),
          F('aart', COV_ART), F('atp1', 'Blood Covenant [|cffffcc00C|r]', 1), F('aub1', COV_DESC, 1),
          F('spb1', book, 1), F('spb2', 0, 1), F('spb3', book.count(',') + 1, 1), F('spb4', book.count(',') + 1, 1),
          F('spb5', COV_ORDER, 1)]
    out.append(('Aspb', COV, ms))
    return out


HIDDEN = [
    (UNBOUND_CLEAVE, 'ACce', 'Destroyer Unbound (cleave)', 1,
     {'nca1': R_CLEAVE, 'aare': R_CLEAVE_R, 'abpx': 0, 'abpy': -11}),
    (UNBOUND_STEAL, 'SCva', 'Destroyer Unbound (life steal)', 1, {'Ivam': R_STEAL, 'abpx': 0, 'abpy': -11}),
    (UNYIELD, 'ACmi', 'Unyielding (Pride)', 1, {'abpx': 0, 'abpy': -11}),
    (CRIPPLE, 'ACcr', 'Unworthy (cripple)', 3,
     {'Cri1': list(CRIP_MOVE), 'Cri2': list(CRIP_ATK), 'Cri3': list(CRIP_DMG), 'adur': CRIP_T, 'ahdu': CRIP_T,
      'amcs': 0, 'acdn': 0.0, 'aran': 500.0, 'atar': _TG_ANY, 'abpx': 0, 'abpy': -11}),
]


def w3a_entries(h12=None):
    from lichking import ability_entries
    F, leveled = _field_maker()
    return (_skill_entries(F, leveled) + _sin_ability_entries(F, leveled) + _book_entries(F, leveled, h12)
            + ability_entries([], HIDDEN) + blackdragon.w3a_entries())


STATS = [('ustr', 0, 21), ('uagi', 0, 13), ('uint', 0, 18), ('ustp', 2, 2.7), ('uagp', 2, 1.2), ('uinp', 2, 2.2),
         ('upra', 3, 'STR')]


def sin_units(h12=None):
    """the sins of every rank and Gluttony's ghoul"""
    h12 = h12 or {}
    out = []
    for s in SOULS:
        key = s['key']
        own = bool(h12.get(soul_model(key)))
        mdl = soul_model(key)[:-4] + '.mdl' if own else MODELS[key][5]
        scale = MODELS[key][4] if own else MODELS[key][6]
        icon = soul_icon(key, h12)
        for lv, uid in enumerate(s['ids']):
            st = _stats(s, lv)
            name = '%s (rank %s)' % (s['name'], RANK[lv])
            ms = [('unam', 3, name), ('utip', 3, name), ('ides', 3, s['desc']), ('umdl', 3, mdl),
                  ('usca', 1, round(scale * GROW[lv], 3)), ('uico', 3, icon), ('uhpm', 0, st['hp']),
                  ('udef', 0, st['armor']), ('udty', 3, s['def_']), ('ua1b', 0, st['base']), ('ua1d', 0, 1),
                  ('ua1s', 0, st['sides']), ('ua1c', 2, s['cd']), ('ua1r', 0, s['rng']),
                  ('uacq', 2, float(max(s['rng'], 500))), ('ua1t', 3, s['atk']), ('ua1w', 3, s['weap']),
                  ('udp1', 2, s.get('dpt', 0.5)), ('ubs1', 2, s.get('bsw', 0.5)), ('umpm', 0, s['mana']),
                  ('umpi', 0, s['mana']),
                  ('umpr', 2, (2.0 if key == 'void' else 1.0) if s['mana'] else 0.0),
                  ('umvs', 0, s['move']), ('umvt', 3, s['mvt']), ('uabi', 3, ','.join(s['abil'])), ('ufoo', 0, 0),
                  ('ulev', 0, st['lvl']), ('uhrt', 3, 'always'), ('ucpt', 2, 0.4), ('ucbs', 2, 0.5),
                  ('utyp', 3, s['typ'])]
            if s.get('missile'):
                ms += [('ua1m', 3, s['missile']), ('ua1z', 0, 900)]
            # only weapon 1 is ever set up: the Doom Guard's second weapon (34+1d8 on the ground) must stay off
            ms.append(('uaen', 0, 1))
            if s.get('targs'):
                ms.append(('ua1g', 3, s['targs']))
            out.append((s['base'], uid, ms))
    out.append(('ugho', GHOUL, [('unam', 3, 'Gorging Ghoul'), ('utip', 3, 'Gorging Ghoul'), ('ufoo', 0, 0),
                                ('uabi', 3, 'Acan'), ('uhrt', 3, 'always'),
                                ('ides', 3, 'A ghoul raised by Lord Marrowgar, the Sin of Gluttony.')]))
    return out


def units(h12=None):
    """the sins, Deathwing and his dragon forms"""
    h12 = h12 or {}
    out = sin_units(h12)
    icon = blackdragon.icon(h12, 'Visage')
    own = bool(h12.get(MODEL))
    hero = [
        ('unam', 3, 'Destroyer'), ('upro', 3, 'Deathwing'), ('utip', 3, 'Hire |cffffcc00Deathwing|r'),
        ('utub', 3, 'Deathwing the Destroyer, the Soulshackler: a melee strength hero who fights with his own skills '
                    'and enslaves one of the Seven Deadly Sins at a time with a pact of blood.|n|n'
                    'Skills: Shadowflame Lance (Q), Molten Hide (W), Blood Tithe (E), Destroyer Unbound (R).|n'
                    'Sin Codex (O): a sin point per level awakens or raises a sin. Blood Covenant (C): one sin at '
                    'his side, with no time limit, for a share of his life.|nSins: Wrath (Lord Overheat), Envy '
                    "(Ner'zhul), Greed (Nhal'ish), Gluttony (Lord Marrowgar), Lust (a Macula Holder), Sloth "
                    '(Viscidus) and Pride (the Savior, ultimate).|nLevel 10: the trial of Alexstrasza - the Aspect of '
                    'Death pays half the blood and can take his true shape (Black Dragon). Level 20: Devour Sin.'),
        ('umdl', 3, MODEL[:-4] + '.mdl' if own else FALLBACK_HERO), ('usca', 1, 0.8 if own else 1.0),
        ('uico', 3, icon), ('ussi', 3, icon),
        ('usnd', 3, 'HeroDreadLord'), ('uhab', 3, UHAB), ('uabi', 3, 'AInv,%s,%s' % (CODEX, COV)), ('ufoo', 0, 5),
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
    return out + blackdragon.units(h12, STATS, UHAB)


# ---------------------------------------------------------------------------------------------------------------
#  JASS (NX_): after heroes12's AX_ code, before the trial's DW_ code (deathwing.py) and the Black Dragon's BD_ code
# ---------------------------------------------------------------------------------------------------------------
JASS = r'''//===========================================================================
//  Deathwing the Destroyer, the Soulshackler (heroes13.py): his skills (@H1@ .. @H4@), the Sin Codex (@CODEX@, O),
//  the Blood Covenant (@COV@, C: one sin at a time for a pact of blood; Devour Sin @DEVOUR@ at level 20) and the sins
//  NX_HT, key = Deathwing: 0 his sin, 100 + k the rank of sin k (1 Wrath .. 7 Pride), 21 Devour Sin until, 22 its
//    life, 23 its armor, 24 its damage, 31..33 Envy's coveted copies
//  key = a sin: 0 its master, 1 its kind k, 2 its rank, 10 fury, 11 last blow, 12 own damage, 13 own cooldown
//  key = any unit: 4 humiliation effect, 5 humiliated until, 9 deals less, 19 takes more, 6 burns until, 7 burn a
//    second, 8 burned by; key = a timer: 0 unit, 1 ability (a cooldown ended right after the cast)
//===========================================================================
// his own form or one of his dragon forms (blackdragon.py)
function NX_IsWing takes unit u returns boolean
    local integer id = GetUnitTypeId(u)
    return (id == '@HERO@' or id == '@DRAGON@' or id == '@FLYER@') and not IsUnitIllusion(u)
endfunction

function NX_Now takes nothing returns real
    return TimerGetElapsed(NX_Watch)
endfunction

function NX_Pick takes integer r, real a, real b, real c returns real
    if r >= 3 then
        return c
    elseif r == 2 then
        return b
    endif
    return a
endfunction

// the sin kind (1 Wrath .. 7 Pride) of a unit type, 0 for any other
function NX_Kind takes integer id returns integer
@KIND@    return 0
endfunction

// any sin of his, of any rank (the trial's army, deathwing.py)
function NX_IsAnySoul takes integer id returns boolean
    return NX_Kind(id) > 0
endfunction

function NX_SinType takes integer k, integer r returns integer
    if r < 1 or r > 3 then
        return 0
    endif
@TYPES@    return 0
endfunction

function NX_Alive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405
endfunction

function NX_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitHidden(u) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function NX_Hit takes unit c, unit u, real amt returns nothing
    call UnitDamageTarget(c, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

// the buttons the Black Dragon hides (blackdragon.py): his four skills and the covenant
function NX_SoulAbil takes integer i returns integer
    if i == 1 then
        return '@H1@'
    elseif i == 2 then
        return '@H2@'
    elseif i == 3 then
        return '@H3@'
    elseif i == 4 then
        return '@H4@'
    elseif i == 5 then
        return '@COV@'
    endif
    return 0
endfunction

function NX_CodexAbil takes integer k returns integer
    return '@CODEX@' + k
endfunction

function NX_CovAbil takes integer k returns integer
    return '@COV@' + k
endfunction

function NX_Name takes integer k returns string
@NAMES@    return "the sin"
endfunction

function NX_CovOrder takes integer k returns string
@ORDERS@    return ""
endfunction

function NX_NeedLevel takes integer k, integer r returns integer
    if k == 7 then
        return 2 * r + 4
    endif
    return 2 * r - 1
endfunction

function NX_Rank takes unit h, integer k returns integer
    return LoadInteger(NX_HT, GetHandleId(h), 100 + k)
endfunction

// free sin points: one per level, two more at level 20
function NX_Points takes unit h returns integer
    local integer k = 1
    local integer s = GetHeroLevel(h)
    if s >= 20 then
        set s = s + 2
    endif
    loop
        exitwhen k > 7
        set s = s - NX_Rank(h, k)
        set k = k + 1
    endloop
    return s
endfunction

function NX_SetLevel takes unit h, integer a, integer lv returns nothing
    if GetUnitAbilityLevel(h, a) > 0 and GetUnitAbilityLevel(h, a) != lv then
        call SetUnitAbilityLevel(h, a, lv)
    endif
endfunction

// the codex level shows the free sin points (level - 1), every codex and covenant button the rank of its sin (level - 1).
// His engine skill points are his own skills' (Q W E R): they are left alone.
function NX_Refresh takes unit h returns nothing
    local integer k = 1
    local integer n = NX_Points(h)
    if n < 0 then
        set n = 0
    elseif n > @MAXP@ then
        set n = @MAXP@
    endif
    call NX_SetLevel(h, '@CODEX@', n + 1)
    loop
        exitwhen k > 7
        call NX_SetLevel(h, NX_CodexAbil(k), NX_Rank(h, k) + 1)
        call NX_SetLevel(h, NX_CovAbil(k), NX_Rank(h, k) + 1)
        set k = k + 1
    endloop
endfunction

//---------------------------------------------------------------- the sins
function NX_SinOf takes unit h returns unit
    return LoadUnitHandle(NX_HT, GetHandleId(h), 0)
endfunction

function NX_Master takes unit s returns unit
    return LoadUnitHandle(NX_HT, GetHandleId(s), 0)
endfunction

// every ability of a sin has 3 levels: the rank of the sin
function NX_SetRank takes unit s, integer k, integer r returns nothing
@SETRANK@endfunction

function NX_Fx takes integer k returns string
@FXSEL@    return "@FX_RELEASE@"
endfunction

function NX_Wake takes unit s, integer k returns nothing
    if k == 2 then
        call IssueImmediateOrder(s, "curseon")
    elseif k == 3 then
        call IssueImmediateOrder(s, "healon")
    elseif k == 4 then
        call IssueImmediateOrder(s, "raisedeadon")
    endif
endfunction

// sin k at rank r for Deathwing at (x, y) with the fraction f of its life: his sin from now on (-> NX_Last)
function NX_Make takes unit h, integer k, integer r, real x, real y, real f returns unit
    local unit s = CreateUnit(GetOwningPlayer(h), NX_SinType(k, r), x, y, GetUnitFacing(h))
    local integer sid = GetHandleId(s)
    call SaveUnitHandle(NX_HT, sid, 0, h)
    call SaveInteger(NX_HT, sid, 1, k)
    call SaveInteger(NX_HT, sid, 2, r)
    call SaveUnitHandle(NX_HT, GetHandleId(h), 0, s)
    call NX_SetRank(s, k, r)
    if k == 7 and GetPlayerId(GetOwningPlayer(h)) >= bj_MAX_PLAYERS then
        // the trial boss's Pride: Araz rank III (heroes13.BOSS_PRIDE_*)
        call BlzSetUnitMaxHP(s, @BP_HP@)
        call BlzSetUnitArmor(s, @BP_ARM@)
        call BlzSetUnitBaseDamage(s, @BP_BASE@, 0)
        call BlzSetUnitDiceSides(s, @BP_SIDES@, 0)
    endif
    call SetWidgetLife(s, RMaxBJ(1.0, f * GetUnitState(s, UNIT_STATE_MAX_LIFE)))
    call GroupAddUnit(NX_Sins, s)
    if k == 1 then
        call SaveInteger(NX_HT, sid, 12, BlzGetUnitBaseDamage(s, 0))
        call SaveReal(NX_HT, sid, 13, BlzGetUnitAttackCooldown(s, 0))
    elseif k == 7 then
        call GroupAddUnit(NX_Prides, s)
    endif
    call NX_Wake(s, k)
    call DestroyEffect(AddSpecialEffect(NX_Fx(k), x, y))
    set NX_Last = s
    set s = null
    return NX_Last
endfunction

//---------------------------------------------------------------- Envy's coveted copies (in Deathwing's inventory)
function NX_Uncopy takes unit h returns nothing
    local integer hid = GetHandleId(h)
    local integer i = 31
    local item it
    loop
        exitwhen i > 33
        set it = LoadItemHandle(NX_HT, hid, i)
        if it != null then
            if GetItemTypeId(it) != 0 then
                call RemoveItem(it)
            endif
            call RemoveSavedHandle(NX_HT, hid, i)
        endif
        set i = i + 1
    endloop
    set it = null
endfunction

// living copies (a copy that is gone frees its key)
function NX_Copies takes unit h returns integer
    local integer hid = GetHandleId(h)
    local integer i = 31
    local integer n = 0
    local item it
    loop
        exitwhen i > 33
        set it = LoadItemHandle(NX_HT, hid, i)
        if it != null and GetItemTypeId(it) != 0 and UnitHasItem(h, it) then
            set n = n + 1
        elseif it != null then
            if GetItemTypeId(it) != 0 then
                call RemoveItem(it)
            endif
            call RemoveSavedHandle(NX_HT, hid, i)
        endif
        set i = i + 1
    endloop
    set it = null
    return n
endfunction

// BlzSetUnitArmor may set the base armor under the bonuses BlzGetUnitArmor counts: the reading is checked and set
// right, so it moves by exactly d (the same for the maximum life)
function NX_AddArmor takes unit u, real d returns nothing
    local real a = BlzGetUnitArmor(u)
    local real e
    call BlzSetUnitArmor(u, a + d)
    set e = BlzGetUnitArmor(u) - (a + d)
    if e > 0.01 or e < -0.01 then
        call BlzSetUnitArmor(u, a + d - e)
    endif
endfunction

function NX_AddMaxLife takes unit u, integer d returns nothing
    local integer m = BlzGetUnitMaxHP(u)
    local integer e
    call BlzSetUnitMaxHP(u, m + d)
    set e = BlzGetUnitMaxHP(u) - (m + d)
    if e != 0 then
        call BlzSetUnitMaxHP(u, m + d - e)
    endif
endfunction

//---------------------------------------------------------------- the pact of blood on his maximum life
// the maximum life a player's pact is a share of: without the pact he pays now, and without the life Devour Sin and
// Destroyer Unbound only lend him (a pact made while they last would take too much once they end)
function NX_PactBase takes unit h returns real
    local integer hid = GetHandleId(h)
    local real m = GetUnitState(h, UNIT_STATE_MAX_LIFE) + I2R(LoadInteger(NX_HT, hid, 26))
    if LoadReal(NX_HT, hid, 21) > 0.0 then
        set m = m - I2R(LoadInteger(NX_HT, hid, 22))
    endif
    if GetUnitAbilityLevel(h, '@BUFF_R@') > 0 and GetUnitAbilityLevel(h, '@H4@') > 0 then
        set m = m - BlzGetAbilityRealLevelField(BlzGetUnitAbility(h, '@H4@'), ABILITY_RLF_HIT_POINT_BONUS, 0)
    endif
    return RMaxBJ(m, 1.0)
endfunction

// the pact: a share of his maximum life (half for the Aspect of Death); the trial's boss pays it out of its life
function NX_Cost takes unit h, integer k, integer r returns real
    local real f = @COST_N@ * I2R(r)
    if k == 7 then
        set f = @COST_P0@ + @COST_P@ * I2R(r)
    endif
    if NX_Aspect[GetPlayerId(GetOwningPlayer(h))] then
        set f = f * @ASPECT_F@
    endif
    if GetPlayerId(GetOwningPlayer(h)) >= bj_MAX_PLAYERS then
        return f * GetUnitState(h, UNIT_STATE_MAX_LIFE)
    endif
    return f * NX_PactBase(h)
endfunction

// 2026-12-16 (user: the pact takes from his maximum life, not from the life he has): while a sin serves him his
// maximum life is lower by its pact.  NX_HT hero 25: what the pact takes, 26: what is taken off now.  His life is
// kept, only cut down to the new maximum, so nothing of it heals back; it comes back when the sin falls, is released
// or devoured, or he dies.  Only his own form carries it: it is lifted before the Black Dragon's morph (blackdragon.py,
// the morphs would not keep a changed maximum) and set again when he is himself.  The trial's boss pays the old way.
function NX_PactSet takes unit h, integer d returns nothing
    local integer hid = GetHandleId(h)
    local integer now = LoadInteger(NX_HT, hid, 26)
    local real l = GetWidgetLife(h)
    if d == now or GetUnitTypeId(h) == 0 then
        return
    endif
    call NX_AddMaxLife(h, now - d)
    call SaveInteger(NX_HT, hid, 26, d)
    if l > 0.405 then
        call SetWidgetLife(h, RMinBJ(l, GetUnitState(h, UNIT_STATE_MAX_LIFE)))
    endif
endfunction

// the pact is over: his maximum life comes back (not the life)
function NX_PactEnd takes unit h returns nothing
    call SaveInteger(NX_HT, GetHandleId(h), 25, 0)
    if GetUnitTypeId(h) == '@HERO@' then
        call NX_PactSet(h, 0)
    else
        // the Black Dragon: it was lifted before the morph
        call SaveInteger(NX_HT, GetHandleId(h), 26, 0)
    endif
endfunction

// every tick, the Black Dragon's start and end: on in his own form, off while he changes shape.  It never takes more
// than @PACT_CAP@ of his maximum life (Pride's pact is 60%): if he loses life-giving items afterwards, it takes less
function NX_PactKeep takes unit h returns nothing
    local integer hid = GetHandleId(h)
    local integer cap
    if LoadInteger(NX_HT, hid, 25) > 0 and not NX_Alive(NX_SinOf(h)) then
        call NX_PactEnd(h)
    elseif GetUnitTypeId(h) == '@HERO@' then
        if LoadInteger(BD_HT, hid, 0) == 0 then
            set cap = R2I(@PACT_CAP@ * (GetUnitState(h, UNIT_STATE_MAX_LIFE) + I2R(LoadInteger(NX_HT, hid, 26))))
            call NX_PactSet(h, IMinBJ(LoadInteger(NX_HT, hid, 25), cap))
        else
            call NX_PactSet(h, 0)
        endif
    endif
endfunction

// a pact is made, or its sin rises a rank at his side (after NX_Make): what it takes from now on
function NX_PactBind takes unit h, integer k, integer r returns nothing
    if GetPlayerId(GetOwningPlayer(h)) < bj_MAX_PLAYERS then
        call SaveInteger(NX_HT, GetHandleId(h), 25, R2I(NX_Cost(h, k, r) + 0.5))
        call NX_PactKeep(h)
    endif
endfunction

// the sin bound to Deathwing goes (fx: in a burst)
function NX_Release takes unit h, boolean fx returns nothing
    local unit s = NX_SinOf(h)
    call RemoveSavedHandle(NX_HT, GetHandleId(h), 0)
    call NX_PactEnd(h)
    call NX_Uncopy(h)
    if GetUnitAbilityLevel(h, '@P6@') > 0 then
        call UnitRemoveAbility(h, '@P6@')
    endif
    if s != null and GetUnitTypeId(s) != 0 then
        call GroupRemoveUnit(NX_Sins, s)
        call GroupRemoveUnit(NX_Prides, s)
        if fx and GetWidgetLife(s) > 0.405 then
            call DestroyEffect(AddSpecialEffect("@FX_RELEASE@", GetUnitX(s), GetUnitY(s)))
        endif
        call FlushChildHashtable(NX_HT, GetHandleId(s))
        call RemoveUnit(s)
    endif
    set s = null
endfunction

// a new rank of the sin at his side: it takes its new shape where it stands, as hurt as it was (Envy keeps its
// copies); its pact grows to the new rank's share of his maximum life
function NX_Swap takes unit h, integer k returns nothing
    local unit s = NX_SinOf(h)
    local boolean sel
    local real f
    if not NX_Alive(s) or LoadInteger(NX_HT, GetHandleId(s), 1) != k then
        set s = null
        return
    endif
    set f = GetWidgetLife(s) / GetUnitState(s, UNIT_STATE_MAX_LIFE)
    set sel = IsUnitSelected(s, GetOwningPlayer(s))
    call GroupRemoveUnit(NX_Sins, s)
    call GroupRemoveUnit(NX_Prides, s)
    call FlushChildHashtable(NX_HT, GetHandleId(s))
    call NX_Make(h, k, NX_Rank(h, k), GetUnitX(s), GetUnitY(s), f)
    call NX_PactBind(h, k, NX_Rank(h, k))
    call SetUnitFacing(NX_Last, GetUnitFacing(s))
    if sel and GetLocalPlayer() == GetOwningPlayer(s) then
        call SelectUnit(NX_Last, true)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@FX_LEARN@", NX_Last, "origin"))
    call RemoveUnit(s)
    set s = null
endfunction

// a codex button: a sin point awakens sin k or raises it a rank (the sin at his side follows)
function NX_Learn takes unit h, integer k returns nothing
    local player p = GetOwningPlayer(h)
    local integer r = NX_Rank(h, k)
    local integer need = NX_NeedLevel(k, r + 1)
    if GetUnitTypeId(h) != '@HERO@' then
        call DisplayTextToPlayer(p, 0, 0, "@T_FORM@")
    elseif r >= 3 then
        call DisplayTextToPlayer(p, 0, 0, NX_Name(k) + " is already fully awakened.")
    elseif NX_Points(h) <= 0 then
        call DisplayTextToPlayer(p, 0, 0, "@T_NOPTS@")
    elseif GetHeroLevel(h) < need then
        call DisplayTextToPlayer(p, 0, 0, NX_Name(k) + " rank " + I2S(r + 1) + " needs hero level " + I2S(need) + ".")
    else
        call SaveInteger(NX_HT, GetHandleId(h), 100 + k, r + 1)
        call DestroyEffect(AddSpecialEffectTarget("@FX_LEARN@", h, "origin"))
        call NX_Refresh(h)
        call NX_Swap(h, k)
    endif
    set p = null
endfunction

// Tome of Retraining: the pact is broken, every sin point comes back (the engine gives his skill points back itself)
function NX_Reset takes unit h returns nothing
    local integer k = 1
    call NX_Release(h, true)
    loop
        exitwhen k > 7
        call RemoveSavedInteger(NX_HT, GetHandleId(h), 100 + k)
        set k = k + 1
    endloop
    call NX_Refresh(h)
endfunction

function NX_Hint takes unit h returns nothing
    local integer n = NX_Points(h)
    if n > 0 and GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_USER then
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "@T_HINT1@" + I2S(n) + "@T_HINT2@")
    endif
endfunction

function NX_Register takes unit h returns nothing
    if not IsUnitInGroup(h, NX_Heroes) then
        call GroupAddUnit(NX_Heroes, h)
    endif
    call NX_Refresh(h)
endfunction

function NX_OnEnter takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and not IsUnitIllusion(h) and not IsUnitInGroup(h, NX_Heroes) then
        call NX_Register(h)
        call NX_Hint(h)
    endif
    set h = null
endfunction

function NX_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if NX_IsWing(h) then
        call NX_Register(h)
        call NX_Hint(h)
    endif
    set h = null
endfunction

//---------------------------------------------------------------- Pride descends: Unworthy
// every enemy within reach is crippled (slower, weaker) and cowers
function NX_Unworthy takes unit s returns nothing
    local integer r = LoadInteger(NX_HT, GetHandleId(s), 2)
    local player p = GetOwningPlayer(s)
    local group g = CreateGroup()
    local unit u
    local unit d
    call DestroyEffect(AddSpecialEffect("@FX_HOWL@", GetUnitX(s), GetUnitY(s)))
    call GroupEnumUnitsInRange(g, GetUnitX(s), GetUnitY(s), NX_Pick(r, @UW_R1@, @UW_R2@, @UW_R3@), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NX_Foe(u, p) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
            set d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
            call UnitApplyTimedLife(d, 'BTLF', 2.0)
            call UnitAddAbility(d, '@CRIP@')
            call SetUnitAbilityLevel(d, '@CRIP@', r)
            call IssueTargetOrder(d, "cripple", u)
            call DestroyEffect(AddSpecialEffectTarget("@FX_FEAR@", u, "overhead"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
    set d = null
endfunction

//---------------------------------------------------------------- the Blood Covenant
// why the covenant button k cannot be used now ("" = it can)
function NX_Why takes unit h, integer k returns string
    local integer r = NX_Rank(h, k)
    local unit s = NX_SinOf(h)
    local string why = ""
    if GetUnitTypeId(h) != '@HERO@' then
        set why = "@T_FORM@"
    elseif r <= 0 then
        set why = NX_Name(k) + " has not been awakened yet - open the Sin Codex (O)."
    elseif NX_Alive(s) and LoadInteger(NX_HT, GetHandleId(s), 1) == k then
        set why = NX_Name(k) + " is already bound to Deathwing."
    elseif GetPlayerId(GetOwningPlayer(h)) >= bj_MAX_PLAYERS and GetWidgetLife(h) <= NX_Cost(h, k, r) + 1.0 then
        // only the trial's boss pays out of the life it has (a player's pact lowers his maximum life)
        set why = "Not enough blood: the pact of " + NX_Name(k) + " asks for " + I2S(R2I(NX_Cost(h, k, r))) + " hit points."
    endif
    set s = null
    return why
endfunction

function NX_RefundGo takes nothing returns nothing
    local timer t = GetExpiredTimer()
    call BlzEndUnitAbilityCooldown(LoadUnitHandle(NX_HT, GetHandleId(t), 0), LoadInteger(NX_HT, GetHandleId(t), 1))
    call FlushChildHashtable(NX_HT, GetHandleId(t))
    call DestroyTimer(t)
    set t = null
endfunction

// a cast that did nothing: its cooldown ends right after the cast (it starts after the effect event)
function NX_Refund takes unit h, integer a returns nothing
    local timer t = CreateTimer()
    call SaveUnitHandle(NX_HT, GetHandleId(t), 0, h)
    call SaveInteger(NX_HT, GetHandleId(t), 1, a)
    call TimerStart(t, 0.0, false, function NX_RefundGo)
    set t = null
endfunction

// covenant button k: the sin at his side goes and sin k comes; its pact of blood lowers his maximum life while it
// serves him (the trial's boss pays the old way: the blood once, out of the life it has)
function NX_Summon takes unit h, integer k returns nothing
    local string why = NX_Why(h, k)
    local integer r = NX_Rank(h, k)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    if why != "" then
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, why)
        call NX_Refund(h, NX_CovAbil(k))
        return
    endif
    if GetPlayerId(GetOwningPlayer(h)) >= bj_MAX_PLAYERS then
        call SetWidgetLife(h, GetWidgetLife(h) - NX_Cost(h, k, r))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@FX_BLOOD@", h, "chest"))
    call DestroyEffect(AddSpecialEffectTarget("@FX_PACT@", h, "origin"))
    call NX_Release(h, true)
    call NX_Make(h, k, r, GetUnitX(h) + 160.0 * Cos(a), GetUnitY(h) + 160.0 * Sin(a), 1.0)
    call NX_PactBind(h, k, r)
    if k == 7 then
        call NX_Unworthy(NX_Last)
    endif
endfunction

//---------------------------------------------------------------- his own skills
function NX_Burn takes unit c, unit u, real dps, real dur returns nothing
    local integer k = GetHandleId(u)
    if dps <= 0.0 then
        return
    endif
    call SaveReal(NX_HT, k, 6, NX_Now() + dur)
    call SaveReal(NX_HT, k, 7, dps)
    call SaveUnitHandle(NX_HT, k, 8, c)
    call GroupAddUnit(NX_Burning, u)
endfunction

// Shadowflame Lance (Q): a line @Q_LEN@ long from him towards the target point
function NX_Lance takes unit h, real tx, real ty returns nothing
    local real x = GetUnitX(h)
    local real y = GetUnitY(h)
    local real a = Atan2(ty - y, tx - x)
    local real c
    local real sn
    local integer lv = GetUnitAbilityLevel(h, '@H1@')
    local real dmg = NX_Pick(lv, @Q_D1@, @Q_D2@, @Q_D3@) + @Q_K@ * I2R(GetHeroStr(h, true))
    local real burn = NX_Pick(lv, @Q_B1@, @Q_B2@, @Q_B3@)
    local player p = GetOwningPlayer(h)
    local group g = CreateGroup()
    local unit u
    local real d = 90.0
    local real dx
    local real dy
    local real along
    if RAbsBJ(tx - x) < 1.0 and RAbsBJ(ty - y) < 1.0 then
        set a = GetUnitFacing(h) * bj_DEGTORAD
    endif
    set c = Cos(a)
    set sn = Sin(a)
    loop
        exitwhen d > @Q_LEN@
        call DestroyEffect(AddSpecialEffect("@FX_LANCE@", x + d * c, y + d * sn))
        set d = d + 120.0
    endloop
    call GroupEnumUnitsInRange(g, x + 0.5 * @Q_LEN@ * c, y + 0.5 * @Q_LEN@ * sn, 0.5 * @Q_LEN@ + @Q_W@ + 50.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set dx = GetUnitX(u) - x
        set dy = GetUnitY(u) - y
        set along = dx * c + dy * sn
        if along >= -50.0 and along <= @Q_LEN@ + 50.0 and RAbsBJ(dy * c - dx * sn) <= @Q_W@ and NX_Foe(u, p) then
            call NX_Hit(h, u, dmg)
            call NX_Burn(h, u, burn, @Q_T@)
            call DestroyEffect(AddSpecialEffectTarget("@FX_BURN@", u, "chest"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

// Blood Tithe (E): every enemy around pays in blood; Deathwing drinks a share of it
function NX_Tithe takes unit h returns nothing
    local integer lv = GetUnitAbilityLevel(h, '@H3@')
    local real dmg = NX_Pick(lv, @E_D1@, @E_D2@, @E_D3@) + @E_K@ * I2R(GetHeroStr(h, true))
    local player p = GetOwningPlayer(h)
    local group g = CreateGroup()
    local real got = 0.0
    local real before
    local unit u
    call DestroyEffect(AddSpecialEffectTarget("@FX_PACT@", h, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @E_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NX_Foe(u, p) then
            set before = GetWidgetLife(u)
            call NX_Hit(h, u, dmg)
            set got = got + RMaxBJ(0.0, before - RMaxBJ(0.0, GetWidgetLife(u)))
            call DestroyEffect(AddSpecialEffectTarget("@FX_TITHE@", u, "chest"))
        endif
    endloop
    call DestroyGroup(g)
    if got > 0.0 and GetWidgetLife(h) > 0.405 then
        call SetWidgetLife(h, GetWidgetLife(h) + @E_HEAL@ * got)
        call DestroyEffect(AddSpecialEffectTarget("@FX_HEAL@", h, "origin"))
    endif
    set g = null
    set p = null
endfunction

//---------------------------------------------------------------- Devour Sin (hero level @DEV_LEVEL@)
// Devour Sin is over (also before the Black Dragon, blackdragon.py, and when he dies): what the sin gave him goes
function NX_Unglut takes unit h returns nothing
    local integer hid = GetHandleId(h)
    if LoadReal(NX_HT, hid, 21) <= 0.0 then
        return
    endif
    call SaveReal(NX_HT, hid, 21, 0.0)
    if GetUnitTypeId(h) != 0 then
        call NX_AddMaxLife(h, 0 - LoadInteger(NX_HT, hid, 22))
        call NX_AddArmor(h, 0.0 - LoadReal(NX_HT, hid, 23))
        call BlzSetUnitBaseDamage(h, BlzGetUnitBaseDamage(h, 0) - LoadInteger(NX_HT, hid, 24), 0)
        call DestroyEffect(AddSpecialEffectTarget("@FX_RELEASE@", h, "origin"))
    endif
    call RemoveSavedInteger(NX_HT, hid, 22)
    call RemoveSavedReal(NX_HT, hid, 23)
    call RemoveSavedInteger(NX_HT, hid, 24)
endfunction

// the sin bound to him is consumed: for @DEV_T@ s its maximum life, armor and damage are his, and he heals the life it had
function NX_Devour takes unit h returns nothing
    local integer hid = GetHandleId(h)
    local unit s = NX_SinOf(h)
    local integer hp
    local real arm
    local integer dmg
    if not NX_Alive(s) then
        call NX_Refund(h, '@DEVOUR@')
        set s = null
        return
    endif
    call NX_Unglut(h)
    // the pact ends first, so his whole maximum life is there for the life he drinks
    call NX_PactEnd(h)
    set hp = BlzGetUnitMaxHP(s)
    set arm = BlzGetUnitArmor(s)
    set dmg = BlzGetUnitBaseDamage(s, 0) + BlzGetUnitDiceNumber(s, 0) * (BlzGetUnitDiceSides(s, 0) + 1) / 2
    call NX_AddMaxLife(h, hp)
    call SetWidgetLife(h, GetWidgetLife(h) + GetWidgetLife(s))
    call NX_AddArmor(h, arm)
    call BlzSetUnitBaseDamage(h, BlzGetUnitBaseDamage(h, 0) + dmg, 0)
    call SaveReal(NX_HT, hid, 21, NX_Now() + @DEV_T@)
    call SaveInteger(NX_HT, hid, 22, hp)
    call SaveReal(NX_HT, hid, 23, arm)
    call SaveInteger(NX_HT, hid, 24, dmg)
    call DestroyEffect(AddSpecialEffect("@FX_DEVOUR@", GetUnitX(s), GetUnitY(s)))
    call DestroyEffect(AddSpecialEffectTarget("@FX_DEVOUR_H@", h, "origin"))
    call NX_Release(h, false)
    set s = null
endfunction

//---------------------------------------------------------------- Envy: Covet
// an item Envy can covet: a permanent or artifact item a merchant would take (no divine items, no trophies, no
// copies) whose kind Deathwing holds no copy of
function NX_Covetable takes unit h, item it returns boolean
    local integer id = GetItemTypeId(it)
    local itemtype t
    local integer i = 31
    if it == null or id == 0 then
        return false
    endif
    set t = GetItemType(it)
    if t != ITEM_TYPE_PERMANENT and t != ITEM_TYPE_ARTIFACT then
        return false
    endif
    if not BlzGetItemBooleanField(it, ITEM_BF_CAN_BE_SOLD_TO_MERCHANTS) or @DIVINE@ then
        return false
    endif
    loop
        exitwhen i > 33
        if GetItemTypeId(LoadItemHandle(NX_HT, GetHandleId(h), i)) == id then
            return false
        endif
        set i = i + 1
    endloop
    return true
endfunction

// the finest item Envy can covet from t (the highest level) -> NX_It
function NX_Finest takes unit h, unit t returns nothing
    local integer i = 0
    local integer bl = -1
    local item it
    set NX_It = null
    loop
        exitwhen i >= bj_MAX_INVENTORY
        set it = UnitItemInSlot(t, i)
        if NX_Covetable(h, it) and GetItemLevel(it) > bl then
            set NX_It = it
            set bl = GetItemLevel(it)
        endif
        set i = i + 1
    endloop
    set it = null
endfunction

// why Envy cannot covet from t now ("" = it can; NX_It = the item)
function NX_CovetWhy takes unit s, unit t returns string
    local unit h = NX_Master(s)
    local string why = ""
    if not NX_Alive(h) or not IsUnitType(h, UNIT_TYPE_HERO) then
        set why = "Envy covets for Deathwing, and he is not there."
    elseif t == null or not IsUnitType(t, UNIT_TYPE_HERO) then
        set why = "Envy covets the items of enemy heroes only."
    elseif NX_Copies(h) >= LoadInteger(NX_HT, GetHandleId(s), 2) then
        set why = "Deathwing holds as many coveted items as Envy's rank allows."
    elseif UnitInventoryCount(h) >= UnitInventorySize(h) then
        set why = "Deathwing has no free slot for a coveted item."
    else
        call NX_Finest(h, t)
        if NX_It == null then
            set why = "That hero carries nothing worth coveting."
        endif
    endif
    set h = null
    return why
endfunction

function NX_Covet takes unit s, unit t returns nothing
    local unit h = NX_Master(s)
    local integer hid = GetHandleId(h)
    local integer i = 31
    local item it
    local string why = NX_CovetWhy(s, t)
    if why != "" then
        call DisplayTextToPlayer(GetOwningPlayer(s), 0, 0, why)
        call NX_Refund(s, '@COVET@')
        set h = null
        return
    endif
    set it = CreateItem(GetItemTypeId(NX_It), GetUnitX(h), GetUnitY(h))
    call BlzSetItemBooleanField(it, ITEM_BF_CAN_BE_SOLD_TO_MERCHANTS, false)
    call BlzSetItemBooleanField(it, ITEM_BF_CAN_BE_DROPPED, false)
    call BlzSetItemBooleanField(it, ITEM_BF_DROPPED_WHEN_CARRIER_DIES, false)
    call BlzSetItemName(it, "Coveted " + GetItemName(NX_It))
    call UnitAddItem(h, it)
    loop
        exitwhen i > 33
        if LoadItemHandle(NX_HT, hid, i) == null then
            call SaveItemHandle(NX_HT, hid, i, it)
            set i = 33
        endif
        set i = i + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("@FX_COVET_T@", t, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("@FX_COVET@", h, "origin"))
    set NX_It = null
    set it = null
    set h = null
endfunction

//---------------------------------------------------------------- Gluttony: Gorge
// a hero it gorges to death gives Deathwing a share of its strongest attribute, for good
function NX_Gorge takes unit s, unit t returns nothing
    local unit h = NX_Master(s)
    local player p = GetOwningPlayer(s)
    local integer r = LoadInteger(NX_HT, GetHandleId(s), 2)
    local boolean hero = IsUnitType(t, UNIT_TYPE_HERO) and not IsUnitIllusion(t)
    local real f = NX_Pick(r, @GO_F1@, @GO_F2@, @GO_F3@)
    local integer a
    local integer b
    local integer c
    local integer n
    call NX_Hit(s, t, NX_Pick(r, @GO_D1@, @GO_D2@, @GO_D3@))
    call DestroyEffect(AddSpecialEffectTarget("@FX_BLOOD@", t, "chest"))
    if hero and GetWidgetLife(t) <= 0.405 and NX_Alive(h) and IsUnitType(h, UNIT_TYPE_HERO) then
        set a = GetHeroStr(t, true)
        set b = GetHeroAgi(t, true)
        set c = GetHeroInt(t, true)
        if a >= b and a >= c then
            set n = R2I(f * I2R(a) + 0.5)
            call SetHeroStr(h, GetHeroStr(h, false) + n, true)
            call DestroyEffect(AddSpecialEffectTarget("@FX_STR@", h, "origin"))
            call DisplayTextToPlayer(p, 0, 0, "|cffc0c0a0Gluttony|r gorged on " + GetHeroProperName(t) + ": Deathwing keeps |cffffcc00+" + I2S(n) + "|r strength.")
        elseif b >= c then
            set n = R2I(f * I2R(b) + 0.5)
            call SetHeroAgi(h, GetHeroAgi(h, false) + n, true)
            call DestroyEffect(AddSpecialEffectTarget("@FX_AGI@", h, "origin"))
            call DisplayTextToPlayer(p, 0, 0, "|cffc0c0a0Gluttony|r gorged on " + GetHeroProperName(t) + ": Deathwing keeps |cffffcc00+" + I2S(n) + "|r agility.")
        else
            set n = R2I(f * I2R(c) + 0.5)
            call SetHeroInt(h, GetHeroInt(h, false) + n, true)
            call DestroyEffect(AddSpecialEffectTarget("@FX_INT@", h, "origin"))
            call DisplayTextToPlayer(p, 0, 0, "|cffc0c0a0Gluttony|r gorged on " + GetHeroProperName(t) + ": Deathwing keeps |cffffcc00+" + I2S(n) + "|r intelligence.")
        endif
    endif
    set h = null
    set p = null
endfunction

//---------------------------------------------------------------- Pride: Humiliation
function NX_Unhumble takes unit u returns nothing
    local integer k = GetHandleId(u)
    local effect e = LoadEffectHandle(NX_HT, k, 4)
    if e != null then
        call DestroyEffect(e)
    endif
    call RemoveSavedHandle(NX_HT, k, 4)
    call RemoveSavedReal(NX_HT, k, 5)
    call RemoveSavedReal(NX_HT, k, 9)
    call RemoveSavedReal(NX_HT, k, 19)
    call GroupRemoveUnit(NX_Humbled, u)
    set e = null
endfunction

function NX_Humiliate takes unit s, unit t returns nothing
    local integer r = LoadInteger(NX_HT, GetHandleId(s), 2)
    local integer k = GetHandleId(t)
    local effect e
    if t == null or GetWidgetLife(t) <= 0.405 then
        return
    endif
    set e = LoadEffectHandle(NX_HT, k, 4)
    if e != null then
        call DestroyEffect(e)
    endif
    call SaveEffectHandle(NX_HT, k, 4, AddSpecialEffectTarget("@FX_HUMBLE@", t, "overhead"))
    call SaveReal(NX_HT, k, 5, NX_Now() + @HU_T@)
    call SaveReal(NX_HT, k, 9, NX_Pick(r, @HU_L1@, @HU_L2@, @HU_L3@))
    call SaveReal(NX_HT, k, 19, NX_Pick(r, @HU_M1@, @HU_M2@, @HU_M3@))
    call GroupAddUnit(NX_Humbled, t)
    call DestroyEffect(AddSpecialEffectTarget("@FX_HUMBLE_HIT@", t, "origin"))
    set e = null
endfunction

//---------------------------------------------------------------- Wrath: Mounting Fury
function NX_FuryApply takes unit s, integer n returns nothing
    local integer sid = GetHandleId(s)
    call SaveInteger(NX_HT, sid, 10, n)
    call BlzSetUnitBaseDamage(s, R2I(I2R(LoadInteger(NX_HT, sid, 12)) * (1.0 + @FURY_D@ * I2R(n))), 0)
    call BlzSetUnitAttackCooldown(s, LoadReal(NX_HT, sid, 13) / (1.0 + @FURY_S@ * I2R(n)), 0)
endfunction

// a blow of Wrath (its cleave's hits come in the same instant and are not counted)
function NX_Fury takes unit s returns nothing
    local integer sid = GetHandleId(s)
    local real now = NX_Now()
    local integer n = LoadInteger(NX_HT, sid, 10)
    local integer cap = @FURY_0@ + @FURY_R@ * LoadInteger(NX_HT, sid, 2)
    if now - LoadReal(NX_HT, sid, 11) < 0.3 then
        return
    endif
    call SaveReal(NX_HT, sid, 11, now)
    if n < cap then
        call NX_FuryApply(s, n + 1)
        if n + 1 == cap then
            call DestroyEffect(AddSpecialEffectTarget("@FX_FURY@", s, "overhead"))
        endif
    endif
endfunction

//---------------------------------------------------------------- Greed: Plunder
function NX_Plunder takes unit s, unit v, real d returns nothing
    local player p = GetOwningPlayer(s)
    local player o = GetOwningPlayer(v)
    local integer r = LoadInteger(NX_HT, GetHandleId(s), 2)
    local integer g
    local texttag tt
    if v == null or not IsUnitEnemy(v, p) or GetPlayerId(p) >= bj_MAX_PLAYERS then
        set p = null
        set o = null
        return
    endif
    if IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set g = R2I(d * NX_Pick(r, @PB1@, @PB2@, @PB3@))
    else
        set g = R2I(d * NX_Pick(r, @PU1@, @PU2@, @PU3@))
    endif
    if GetPlayerId(o) < bj_MAX_PLAYERS then
        set g = IMinBJ(g, GetPlayerState(o, PLAYER_STATE_RESOURCE_GOLD))
        if g > 0 then
            call SetPlayerState(o, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(o, PLAYER_STATE_RESOURCE_GOLD) - g)
        endif
    else
        set g = g / 2
    endif
    if g > 0 then
        call SetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(p, PLAYER_STATE_RESOURCE_GOLD) + g)
        set tt = CreateTextTag()
        call SetTextTagText(tt, "+" + I2S(g), 0.023)
        call SetTextTagPos(tt, GetUnitX(v), GetUnitY(v), 80.0)
        call SetTextTagColor(tt, 255, 220, 0, 255)
        call SetTextTagVelocity(tt, 0.0, 0.03)
        call SetTextTagPermanent(tt, false)
        call SetTextTagLifespan(tt, 2.0)
        call SetTextTagFadepoint(tt, 1.0)
        call SetTextTagVisibility(tt, GetLocalPlayer() == p)
        set tt = null
    endif
    set p = null
    set o = null
endfunction

//---------------------------------------------------------------- damage
// Beneath Me: the strongest living Pride that is an enemy of the source and near it
function NX_BeneathOne takes nothing returns nothing
    local unit s = GetEnumUnit()
    local real dx
    local real dy
    local real b
    if GetUnitTypeId(s) != 0 and GetWidgetLife(s) > 0.405 and IsUnitEnemy(NX_DmgSrc, GetOwningPlayer(s)) then
        set dx = GetUnitX(s) - GetUnitX(NX_DmgSrc)
        set dy = GetUnitY(s) - GetUnitY(NX_DmgSrc)
        if dx * dx + dy * dy <= @BM_R@ * @BM_R@ then
            set b = @BM_F@ * I2R(LoadInteger(NX_HT, GetHandleId(s), 2))
            if b > NX_Beneath then
                set NX_Beneath = b
            endif
        endif
    endif
    set s = null
endfunction

// before the armor: Humiliation, Beneath Me, Pride's disdain
function NX_OnDamaging takes nothing returns nothing
    local unit src = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local real f = 1.0
    local real now
    if d <= 0.0 or src == null or v == null then
        set src = null
        set v = null
        return
    endif
    set now = NX_Now()
    if IsUnitInGroup(src, NX_Humbled) and LoadReal(NX_HT, GetHandleId(src), 5) > now then
        set f = f * (1.0 - LoadReal(NX_HT, GetHandleId(src), 9))
    endif
    if IsUnitInGroup(v, NX_Humbled) and LoadReal(NX_HT, GetHandleId(v), 5) > now then
        set f = f * (1.0 + LoadReal(NX_HT, GetHandleId(v), 19))
    endif
    set NX_DmgSrc = src
    set NX_Beneath = 0.0
    call ForGroup(NX_Prides, function NX_BeneathOne)
    set f = f * (1.0 - NX_Beneath)
    set NX_DmgSrc = null
    if NX_Kind(GetUnitTypeId(v)) == 7 and not IsUnitType(src, UNIT_TYPE_HERO) and GetPlayerId(GetOwningPlayer(v)) < bj_MAX_PLAYERS then
        // Disdain (not on the trial boss's Pride)
        set f = f * @DISDAIN@
    endif
    if f != 1.0 then
        call BlzSetEventDamage(d * f)
    endif
    set src = null
    set v = null
endfunction

// after it: an attack of Wrath feeds its fury, an attack of Greed plunders
function NX_OnDamaged takes nothing returns nothing
    local unit src = GetEventDamageSource()
    local integer k
    if src == null or GetEventDamage() <= 0.0 or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
        set src = null
        return
    endif
    set k = NX_Kind(GetUnitTypeId(src))
    if k == 1 then
        call NX_Fury(src)
    elseif k == 3 then
        call NX_Plunder(src, BlzGetEventDamageTarget(), GetEventDamage())
    endif
    set src = null
endfunction

// a fresh covenant: a spell book kept through a morph keeps none of its buttons; the Black Dragon calls this when he
// takes his mortal guise again (blackdragon.py), the tick when the book is gone
function NX_Rebook takes unit h returns nothing
    if GetUnitAbilityLevel(h, '@COV@') > 0 then
        call UnitRemoveAbility(h, '@COV@')
    endif
    call UnitAddAbility(h, '@COV@')
    call NX_Refresh(h)
endfunction

//---------------------------------------------------------------- a computer player's Deathwing (and the trial's, deathwing.py)
function NX_AIReady takes unit u, integer a returns boolean
    local integer lv = GetUnitAbilityLevel(u, a)
    if lv <= 0 then
        return false
    endif
    return BlzGetUnitAbilityCooldownRemaining(u, a) <= 0.0 and GetUnitState(u, UNIT_STATE_MANA) >= I2R(BlzGetUnitAbilityManaCost(u, a, lv - 1))
endfunction

function NX_AIFoe takes unit u, player p returns boolean
    return NX_Foe(u, p) and IsUnitVisible(u, p)
endfunction

// enemies within r of (x, y): a hero counts 3
function NX_AICount takes player p, real x, real y, real r returns integer
    local group g = CreateGroup()
    local integer n = 0
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NX_AIFoe(u, p) then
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

// the nearest enemy within r of (x, y) (-> NX_AIU); mode 1: a unit (no hero, summon, flyer, machine or magic-immune
// unit) of level lv or less; mode 2: heroes first; mode 3: heroes only
function NX_AINear takes player p, real x, real y, real r, integer mode, integer lv returns unit
    local group g = CreateGroup()
    local unit u
    local real d
    local real bd = r * r + 1.0
    set NX_AIU = null
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if NX_AIFoe(u, p) and (mode != 3 or IsUnitType(u, UNIT_TYPE_HERO)) and (mode != 1 or (not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitLevel(u) <= lv)) then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if mode == 2 and IsUnitType(u, UNIT_TYPE_HERO) then
                set d = d - 100000000.0
            endif
            if d < bd then
                set bd = d
                set NX_AIU = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return NX_AIU
endfunction

// bodies of fallen allied units (no heroes, no summons) within r of (x, y)
function NX_AIFallen takes player p, real x, real y, real r returns integer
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

// the sin of a computer player: its spells (the autocast ones cast themselves), and back to its master when idle
function NX_AISin takes unit s returns nothing
    local player p = GetOwningPlayer(s)
    local integer k = LoadInteger(NX_HT, GetHandleId(s), 1)
    local integer r = LoadInteger(NX_HT, GetHandleId(s), 2)
    local unit h = NX_Master(s)
    local real x = GetUnitX(s)
    local real y = GetUnitY(s)
    local unit e = null
    local real dx
    local real dy
    if IsUnitPaused(s) then
        set p = null
        set h = null
        return
    endif
    if k == 1 then
        if NX_AIReady(s, '@W3@') and NX_AINear(p, x, y, 300.0, 0, 0) != null then
            call IssueImmediateOrder(s, "berserk")
        endif
    elseif k == 2 then
        set e = NX_AINear(p, x, y, 650.0, 3, 0)
        if e != null and NX_AIReady(s, '@COVET@') and NX_CovetWhy(s, e) == "" then
            call IssueTargetOrder(s, "spellsteal", e)
        else
            set e = NX_AINear(p, x, y, 700.0, 0, 0)
            if e != null and NX_AIReady(s, '@E2@') and NX_AICount(p, GetUnitX(e), GetUnitY(e), 300.0) >= 4 then
                call IssuePointOrder(s, "monsoon", GetUnitX(e), GetUnitY(e))
            endif
        endif
    elseif k == 3 then
        if NX_AIReady(s, '@G3@') and NX_AIFallen(p, x, y, 600.0) >= 2 then
            call IssueImmediateOrder(s, "resurrection")
        endif
    elseif k == 4 then
        set e = NX_AINear(p, x, y, 400.0, 3, 0)
        if e != null and NX_AIReady(s, '@GORGE@') then
            call IssueTargetOrder(s, "cannibalize", e)
        else
            set e = NX_AINear(p, x, y, 400.0, 1, R2I(NX_Pick(r, @DV1@, @DV2@, @DV3@)))
            if e != null and NX_AIReady(s, '@U2@') then
                call IssueTargetOrder(s, "creepdevour", e)
            endif
        endif
    elseif k == 5 then
        set e = NX_AINear(p, x, y, 650.0, 3, 0)
        if e != null and NX_AIReady(s, '@L3@') then
            call IssueTargetOrder(s, "sleep", e)
        else
            set e = NX_AINear(p, x, y, 700.0, 1, R2I(NX_Pick(r, @CH1@, @CH2@, @CH3@)))
            if e != null and NX_AIReady(s, '@L4@') then
                call IssueTargetOrder(s, "charm", e)
            endif
        endif
    elseif k == 7 then
        if NX_AIReady(s, '@P3@') and NX_AICount(p, x, y, @KNEEL_R@) >= 3 then
            call IssueImmediateOrder(s, "stomp")
        else
            set e = NX_AINear(p, x, y, 700.0, 3, 0)
            if e != null and NX_AIReady(s, '@HUMBLE@') then
                call IssueTargetOrder(s, "hex", e)
            endif
        endif
    endif
    if NX_Alive(h) and GetUnitCurrentOrder(s) == 0 then
        set dx = GetUnitX(h) - x
        set dy = GetUnitY(h) - y
        if dx * dx + dy * dy > 700.0 * 700.0 then
            call IssuePointOrder(s, "attack", GetUnitX(h), GetUnitY(h))
        endif
    endif
    set p = null
    set h = null
    set e = null
endfunction

function NX_AITry takes unit h, integer a returns boolean
    local integer n = GetHeroSkillPoints(h)
    call SelectHeroSkill(h, a)
    return GetHeroSkillPoints(h) < n
endfunction

// his skill points: the ultimate as soon as it can be had, then the lowest of Q, E and W
function NX_AISkills takes unit h returns nothing
    local integer tries = 0
    local integer q
    local integer w
    local integer e
    local boolean ok
    loop
        exitwhen GetHeroSkillPoints(h) <= 0 or tries > 6
        set tries = tries + 1
        set q = GetUnitAbilityLevel(h, '@H1@')
        set w = GetUnitAbilityLevel(h, '@H2@')
        set e = GetUnitAbilityLevel(h, '@H3@')
        set ok = NX_AITry(h, '@H4@')
        if not ok and q <= e and q <= w then
            set ok = NX_AITry(h, '@H1@')
        endif
        if not ok and e <= w then
            set ok = NX_AITry(h, '@H3@')
        endif
        if not ok then
            set ok = NX_AITry(h, '@H2@')
        endif
        if not ok then
            set ok = NX_AITry(h, '@H1@')
        endif
        if not ok then
            set ok = NX_AITry(h, '@H3@')
        endif
        exitwhen not ok
    endloop
endfunction

function NX_AICan takes unit h, integer k returns boolean
    local integer r = NX_Rank(h, k)
    return k > 0 and r < 3 and GetHeroLevel(h) >= NX_NeedLevel(k, r + 1)
endfunction

// the sin a computer's Deathwing builds on (by player): Wrath, Gluttony, Sloth, Greed, Envy, Lust
function NX_AIMain takes unit h returns integer
    local integer i = ModuloInteger(GetPlayerId(GetOwningPlayer(h)), 6)
    if i == 1 then
        return 4
    elseif i == 2 then
        return 6
    elseif i == 3 then
        return 3
    elseif i == 4 then
        return 2
    elseif i == 5 then
        return 5
    endif
    return 1
endfunction

// his sin points: Pride as soon as it can rise, then the sin he builds on, then the lowest of the others
function NX_AILearn takes unit h returns nothing
    local integer tries = 0
    local integer main = NX_AIMain(h)
    local integer k
    local integer best
    local integer br
    if GetUnitTypeId(h) != '@HERO@' then
        return
    endif
    loop
        exitwhen NX_Points(h) <= 0 or tries > 8
        set tries = tries + 1
        set best = 0
        if NX_AICan(h, 7) then
            set best = 7
        elseif NX_AICan(h, main) then
            set best = main
        else
            set br = 99
            set k = 1
            loop
                exitwhen k > 6
                if NX_AICan(h, k) and NX_Rank(h, k) < br then
                    set best = k
                    set br = NX_Rank(h, k)
                endif
                set k = k + 1
            endloop
        endif
        exitwhen best == 0
        call NX_Learn(h, best)
    endloop
endfunction

// the sin to call: the one he builds on, else the highest rank (Pride is called on its own)
function NX_AIBest takes unit h returns integer
    local integer main = NX_AIMain(h)
    local integer k = 1
    local integer best = 0
    local integer br = 0
    if NX_Rank(h, main) > 0 and NX_AIReady(h, NX_CovAbil(main)) then
        return main
    endif
    loop
        exitwhen k > 6
        if NX_Rank(h, k) > br and NX_AIReady(h, NX_CovAbil(k)) then
            set best = k
            set br = NX_Rank(h, k)
        endif
        set k = k + 1
    endloop
    return best
endfunction

// a sin at his side: Pride for a big fight (the trial's boss: as soon as its challenger is near), else another one
function NX_AISummon takes unit h returns boolean
    local player p = GetOwningPlayer(h)
    local unit s = NX_SinOf(h)
    local real life = GetWidgetLife(h)
    local real max = GetUnitState(h, UNIT_STATE_MAX_LIFE)
    local integer near = NX_AICount(p, GetUnitX(h), GetUnitY(h), 900.0)
    local integer k = 0
    local boolean done = false
    local boolean boss = GetPlayerId(p) >= bj_MAX_PLAYERS
    local real need = 0.55
    local real keep = 0.25
    if boss then
        // the trial's boss fights to the end: it binds a sin with less blood left
        set need = 0.3
        set keep = 0.1
    endif
    if NX_Rank(h, 7) > 0 and NX_AIReady(h, NX_CovAbil(7)) and life >= 0.7 * max and (near >= 8 or (boss and near >= 3)) and not (NX_Alive(s) and LoadInteger(NX_HT, GetHandleId(s), 1) == 7) then
        set k = 7
    elseif not NX_Alive(s) and life >= need * max then
        set k = NX_AIBest(h)
    endif
    // the boss pays out of its life; a player's pact lowers his maximum life instead (nothing to keep back)
    if k > 0 and (not boss or life > NX_Cost(h, k, NX_Rank(h, k)) + keep * max) then
        set done = IssueImmediateOrder(h, NX_CovOrder(k))
    endif
    set p = null
    set s = null
    return done
endfunction

// Devour Sin (level @DEV_LEVEL@): when his sin is about to fall, or he is hard pressed
function NX_AIDevour takes unit h returns boolean
    local unit s = NX_SinOf(h)
    local boolean done = false
    if NX_DevOpen[GetPlayerId(GetOwningPlayer(h))] and NX_Alive(s) and NX_AIReady(h, '@DEVOUR@') then
        if GetWidgetLife(s) < 0.3 * GetUnitState(s, UNIT_STATE_MAX_LIFE) or (GetWidgetLife(h) < 0.4 * GetUnitState(h, UNIT_STATE_MAX_LIFE) and NX_AICount(GetOwningPlayer(h), GetUnitX(h), GetUnitY(h), 700.0) >= 3) then
            set done = IssueImmediateOrder(h, "@DEVOUR_ORDER@")
        endif
    endif
    set s = null
    return done
endfunction

// his own skills: R in a big fight (the trial's boss from @BIND_PCT@% of its life), E in a crowd or hurt, Q at a hero
// or a cluster
function NX_AICast takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local real x = GetUnitX(h)
    local real y = GetUnitY(h)
    local real max = GetUnitState(h, UNIT_STATE_MAX_LIFE)
    local real life = GetWidgetLife(h)
    local unit e
    if NX_AIReady(h, '@H4@') and GetUnitAbilityLevel(h, '@BUFF_R@') == 0 then
        if GetPlayerId(p) >= bj_MAX_PLAYERS then
            if life <= @BIND_AT@ * max then
                call IssueImmediateOrder(h, "avatar")
                set p = null
                return
            endif
        elseif NX_AICount(p, x, y, 700.0) >= 8 or NX_AINear(p, x, y, 700.0, 3, 0) != null or (life < 0.6 * max and NX_AICount(p, x, y, 600.0) >= 1) then
            call IssueImmediateOrder(h, "avatar")
            set p = null
            return
        endif
    endif
    if NX_AIReady(h, '@H3@') and (NX_AICount(p, x, y, @E_R@) >= 3 or (life < 0.7 * max and NX_AICount(p, x, y, @E_R@) >= 1)) then
        call IssueImmediateOrder(h, "howlofterror")
        set p = null
        return
    endif
    if NX_AIReady(h, '@H1@') then
        set e = NX_AINear(p, x, y, 800.0, 2, 0)
        if e != null and (IsUnitType(e, UNIT_TYPE_HERO) or NX_AICount(p, GetUnitX(e), GetUnitY(e), 300.0) >= 3) then
            call IssuePointOrder(h, "carrionswarm", GetUnitX(e), GetUnitY(e))
        endif
    endif
    set p = null
    set e = null
endfunction

function NX_AI takes unit h returns nothing
    if GetWidgetLife(h) <= 0.405 or IsUnitPaused(h) or IsUnitIllusion(h) or GetUnitTypeId(h) != '@HERO@' then
        return
    endif
    call NX_AISkills(h)
    call NX_AILearn(h)
    if NX_AIDevour(h) then
        return
    endif
    if NX_AISummon(h) then
        return
    endif
    call NX_AICast(h)
endfunction

// every sin at rank III and every skill his points can buy: the trial's Deathwing (deathwing.py), the sandbox
function NX_Full takes unit h returns nothing
    local integer k = 1
    local unit s
    loop
        exitwhen k > 7
        call SaveInteger(NX_HT, GetHandleId(h), 100 + k, 3)
        set k = k + 1
    endloop
    call NX_AISkills(h)
    call NX_Refresh(h)
    set s = NX_SinOf(h)
    if NX_Alive(s) then
        call NX_Swap(h, LoadInteger(NX_HT, GetHandleId(s), 1))
    endif
    set s = null
endfunction

//---------------------------------------------------------------- the tick (0.5 s; spells, the AI and burns every second)
function NX_SinEach takes nothing returns nothing
    local unit s = GetEnumUnit()
    local integer sid = GetHandleId(s)
    local integer k = LoadInteger(NX_HT, sid, 1)
    local integer r = LoadInteger(NX_HT, sid, 2)
    local unit h = NX_Master(s)
    local player p
    local group g
    local unit u
    local real dmg
    if GetUnitTypeId(s) == 0 or GetWidgetLife(s) <= 0.405 then
        call GroupRemoveUnit(NX_Sins, s)
        call GroupRemoveUnit(NX_Prides, s)
        set s = null
        set h = null
        return
    endif
    if h == null or GetUnitTypeId(h) == 0 or NX_SinOf(h) != s then
        // its master is gone: the pact is broken
        call GroupRemoveUnit(NX_Sins, s)
        call GroupRemoveUnit(NX_Prides, s)
        call DestroyEffect(AddSpecialEffect("@FX_RELEASE@", GetUnitX(s), GetUnitY(s)))
        call FlushChildHashtable(NX_HT, sid)
        call RemoveUnit(s)
        set s = null
        set h = null
        return
    endif
    if k == 1 then
        if LoadInteger(NX_HT, sid, 10) > 0 and NX_Now() - LoadReal(NX_HT, sid, 11) > @FURY_FADE@ then
            call NX_FuryApply(s, 0)
        endif
    elseif k == 6 and NX_Second then
        // Miasma: poison all around Sloth
        set p = GetOwningPlayer(s)
        set dmg = NX_Pick(r, @MI_D1@, @MI_D2@, @MI_D3@)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(s), GetUnitY(s), NX_Pick(r, @MI_R1@, @MI_R2@, @MI_R3@), null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if NX_Foe(u, p) then
                call UnitDamageTarget(s, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_POISON, WEAPON_TYPE_WHOKNOWS)
                call DestroyEffect(AddSpecialEffectTarget("@FX_POISON@", u, "chest"))
            endif
        endloop
        call DestroyGroup(g)
        set g = null
        set p = null
    elseif k == 7 then
        // Unyielding: his master is immune to magic while Pride lives
        if GetUnitAbilityLevel(h, '@P6@') == 0 then
            call UnitAddAbility(h, '@P6@')
        endif
    endif
    if NX_Second and GetPlayerController(GetOwningPlayer(s)) != MAP_CONTROL_USER then
        call NX_AISin(s)
    endif
    set s = null
    set h = null
endfunction

function NX_HumbleEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or LoadReal(NX_HT, GetHandleId(u), 5) <= NX_Now() then
        call NX_Unhumble(u)
    endif
    set u = null
endfunction

function NX_BurnEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local unit c = LoadUnitHandle(NX_HT, k, 8)
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or LoadReal(NX_HT, k, 6) <= NX_Now() or c == null or GetUnitTypeId(c) == 0 then
        call GroupRemoveUnit(NX_Burning, u)
        call RemoveSavedReal(NX_HT, k, 6)
        call RemoveSavedReal(NX_HT, k, 7)
        call RemoveSavedHandle(NX_HT, k, 8)
    else
        call NX_Hit(c, u, LoadReal(NX_HT, k, 7))
        call DestroyEffect(AddSpecialEffectTarget("@FX_BURN@", u, "chest"))
    endif
    set u = null
    set c = null
endfunction

function NX_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer hid = GetHandleId(h)
    local player p = GetOwningPlayer(h)
    local integer pid = GetPlayerId(p)
    local unit s
    local integer k = 0
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(NX_Heroes, h)
        set h = null
        set p = null
        return
    endif
    // Destroyer Unbound: cleaving, life-stealing blows while the avatar lasts
    if GetUnitAbilityLevel(h, '@BUFF_R@') > 0 then
        if GetUnitAbilityLevel(h, '@H5@') == 0 then
            call UnitAddAbility(h, '@H5@')
            call UnitAddAbility(h, '@H6@')
        endif
    elseif GetUnitAbilityLevel(h, '@H5@') > 0 then
        call UnitRemoveAbility(h, '@H5@')
        call UnitRemoveAbility(h, '@H6@')
    endif
    if LoadReal(NX_HT, hid, 21) > 0.0 and LoadReal(NX_HT, hid, 21) <= NX_Now() then
        call NX_Unglut(h)
    endif
    call NX_PactKeep(h)
    set s = NX_SinOf(h)
    if NX_Alive(s) then
        set k = LoadInteger(NX_HT, GetHandleId(s), 1)
    endif
    if k != 7 and GetUnitAbilityLevel(h, '@P6@') > 0 then
        call UnitRemoveAbility(h, '@P6@')
    endif
    if k != 2 and (LoadItemHandle(NX_HT, hid, 31) != null or LoadItemHandle(NX_HT, hid, 32) != null or LoadItemHandle(NX_HT, hid, 33) != null) then
        call NX_Uncopy(h)
    endif
    if NX_Second then
        if GetHeroLevel(h) >= @DEV_LEVEL@ and not NX_DevOpen[pid] then
            set NX_DevOpen[pid] = true
            call SetPlayerAbilityAvailable(p, '@DEVOUR@', true)
            if GetPlayerController(p) == MAP_CONTROL_USER then
                call DisplayTextToPlayer(p, 0, 0, "@T_DEVOUR@")
            endif
        endif
        // the covenant is a spell book of his own form: made anew if it went or lost its buttons
        if GetUnitTypeId(h) == '@HERO@' and (GetUnitAbilityLevel(h, '@COV@') == 0 or GetUnitAbilityLevel(h, NX_CovAbil(1)) == 0) then
            call NX_Rebook(h)
        endif
        call NX_Refresh(h)
        if GetPlayerController(p) != MAP_CONTROL_USER then
            call NX_AI(h)
        endif
    endif
    set h = null
    set p = null
    set s = null
endfunction

function NX_Tick takes nothing returns nothing
    set NX_Ticks = NX_Ticks + 1
    set NX_Second = ModuloInteger(NX_Ticks, 2) == 0
    call ForGroup(NX_Heroes, function NX_HeroEach)
    call ForGroup(NX_Sins, function NX_SinEach)
    call ForGroup(NX_Humbled, function NX_HumbleEach)
    if NX_Second then
        call ForGroup(NX_Burning, function NX_BurnEach)
    endif
endfunction

//---------------------------------------------------------------- events
function NX_OnItem takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetItemTypeId(GetManipulatedItem()) == 'tret' and NX_IsWing(h) then
        call NX_Reset(h)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "@T_RESET@")
    endif
    set h = null
endfunction

// Deathwing dies: the pact breaks; a sin dies: he is free to make another
function NX_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = NX_Kind(GetUnitTypeId(u))
    local unit h = null
    if NX_IsWing(u) then
        call NX_Unglut(u)
        call NX_Release(u, true)
    elseif k > 0 then
        set h = NX_Master(u)
        if h != null and NX_SinOf(h) == u then
            call RemoveSavedHandle(NX_HT, GetHandleId(h), 0)
            call NX_PactEnd(h)
            call NX_Uncopy(h)
            if GetUnitAbilityLevel(h, '@P6@') > 0 then
                call UnitRemoveAbility(h, '@P6@')
            endif
        endif
        call GroupRemoveUnit(NX_Sins, u)
        call GroupRemoveUnit(NX_Prides, u)
        call FlushChildHashtable(NX_HT, GetHandleId(u))
    endif
    if IsUnitInGroup(u, NX_Humbled) then
        call NX_Unhumble(u)
    endif
    set u = null
    set h = null
endfunction

function NX_Cancel takes unit u, string why returns nothing
    call PauseUnit(u, true)
    call IssueImmediateOrder(u, "stop")
    call PauseUnit(u, false)
    if GetPlayerController(GetOwningPlayer(u)) == MAP_CONTROL_USER then
        call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, why)
    endif
endfunction

// before the cost: a pact that cannot be made, Devour Sin with no sin, Covet with nothing to covet
function NX_OnCast takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    local string why = ""
    if id > '@COV@' and id <= '@COV@' + 7 then
        set why = NX_Why(u, id - '@COV@')
    elseif id == '@DEVOUR@' then
        if not NX_Alive(NX_SinOf(u)) then
            set why = "No sin is bound to Deathwing - there is nothing to devour."
        endif
    elseif id == '@COVET@' then
        set why = NX_CovetWhy(u, GetSpellTargetUnit())
    endif
    if why != "" then
        call NX_Cancel(u, why)
    endif
    set u = null
endfunction

function NX_OnSpell takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if id > '@CODEX@' and id <= '@CODEX@' + 7 then
        call NX_Learn(u, id - '@CODEX@')
    elseif id > '@COV@' and id <= '@COV@' + 7 then
        call NX_Summon(u, id - '@COV@')
    elseif id == '@DEVOUR@' then
        call NX_Devour(u)
    elseif id == '@H1@' then
        call NX_Lance(u, GetSpellTargetX(), GetSpellTargetY())
    elseif id == '@H3@' then
        call NX_Tithe(u)
    elseif id == '@COVET@' then
        call NX_Covet(u, GetSpellTargetUnit())
    elseif id == '@GORGE@' then
        call NX_Gorge(u, GetSpellTargetUnit())
    elseif id == '@HUMBLE@' then
        call NX_Humiliate(u, GetSpellTargetUnit())
    endif
    set u = null
endfunction

// the sandbox (testmap.py): every sin of NX_TestP's Deathwing at rank III
function NX_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetOwningPlayer(h) == NX_TestP and NX_IsWing(h) then
        call NX_Full(h)
        call DisplayTextToPlayer(NX_TestP, 0, 0, "|cff9070ffDeathwing|r: every sin is awakened to rank III.")
    endif
    set h = null
endfunction

function NX_TestFull takes nothing returns nothing
    call ForGroup(NX_Heroes, function NX_TestEach)
endfunction

function NX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set NX_HT = InitHashtable()
    set NX_Heroes = CreateGroup()
    set NX_Sins = CreateGroup()
    set NX_Prides = CreateGroup()
    set NX_Humbled = CreateGroup()
    set NX_Burning = CreateGroup()
    set NX_Watch = CreateTimer()
    call TimerStart(NX_Watch, 1000000.0, false, null)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function NX_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_USE_ITEM)
    call TriggerAddAction(t, function NX_OnItem)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function NX_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function NX_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_CAST)
    call TriggerAddAction(t, function NX_OnCast)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function NX_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function NX_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function NX_OnDamaged)
    loop
        exitwhen i >= bj_MAX_PLAYER_SLOTS
        call SetPlayerAbilityAvailable(Player(i), '@DEVOUR@', false)
        if i < bj_MAX_PLAYERS then
            call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        endif
        set i = i + 1
    endloop
    call TimerStart(CreateTimer(), 0.5, true, function NX_Tick)
    set t = null
endfunction

'''

GLOBALS = '''    // ---- Deathwing (heroes13.py)
    hashtable NX_HT = null
    group NX_Heroes = null
    group NX_Sins = null
    group NX_Prides = null
    group NX_Humbled = null
    group NX_Burning = null
    boolean array NX_Aspect
    boolean array NX_DevOpen
    timer NX_Watch = null
    unit NX_Last = null
    unit NX_AIU = null
    unit NX_DmgSrc = null
    item NX_It = null
    real NX_Beneath = 0.0
    integer NX_Ticks = 0
    boolean NX_Second = false
    player NX_TestP = null
'''

# the AIW layer patches these texts of Alexstrasza's script once each (lv_data.patch_alexstrasza,
# lv_data.soul_binder_script): Deathwing's script must not contain them
AIW_ANCHORS = ['    return GetHeroLevel(h) - s\nendfunction', '    elseif n > 10 then\n        set n = 10\n',
               '    if k == 7 then\n        return 10\n    endif\n    return 2 * r - 1',
               '    if k == 7 then\n        return 1\n    endif\n    return 3', "id == 'n3V1'",
               '\nfunction AX_Init takes nothing returns nothing\n', '    call TriggerAddAction(t, function AX_OnSpell)\n']


def _fx(*p):
    return BS.join(p)


ARRIVE = {
    'fire': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
    'water': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    'life': _fx('Abilities', 'Spells', 'Other', 'Transmute', 'PileofGold.mdl'),
    'death': _fx('Objects', 'Spawnmodels', 'Undead', 'UndeadLargeDeathExplode', 'UndeadLargeDeathExplode.mdl'),
    'shadow': _fx('Abilities', 'Spells', 'Other', 'Charm', 'CharmTarget.mdl'),
    'light': _fx('Abilities', 'Spells', 'Undead', 'DeathandDecay', 'DeathandDecayTarget.mdl'),
    'void': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
}
FXS = {
    '@FX_RELEASE@': _fx('Abilities', 'Spells', 'Human', 'DispelMagic', 'DispelMagicTarget.mdl'),
    '@FX_LEARN@': _fx('Abilities', 'Spells', 'Other', 'Levelup', 'LevelupCaster.mdl'),
    '@FX_BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'HumanBloodLarge0.mdl'),
    '@FX_PACT@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactCaster.mdl'),
    '@FX_LANCE@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
    '@FX_BURN@': _fx('Abilities', 'Spells', 'Other', 'BreathOfFire', 'BreathOfFireDamage.mdl'),
    '@FX_TITHE@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
    '@FX_HEAL@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
    '@FX_DEVOUR@': _fx('Abilities', 'Spells', 'Undead', 'Unsummon', 'UnsummonTarget.mdl'),
    '@FX_DEVOUR_H@': _fx('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl'),
    '@FX_HOWL@': _fx('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlCaster.mdl'),
    '@FX_FEAR@': _fx('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlTarget.mdl'),
    '@FX_HUMBLE@': _fx('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
    '@FX_HUMBLE_HIT@': _fx('Abilities', 'Spells', 'Other', 'Silence', 'SilenceTarget.mdl'),
    '@FX_COVET@': _fx('Abilities', 'Spells', 'Orc', 'MirrorImage', 'MirrorImageCaster.mdl'),
    '@FX_COVET_T@': _fx('Abilities', 'Spells', 'Human', 'Feedback', 'SpellBreakerAttack.mdl'),
    '@FX_STR@': _fx('Abilities', 'Spells', 'Items', 'AIsm', 'AIsmTarget.mdl'),
    '@FX_AGI@': _fx('Abilities', 'Spells', 'Items', 'AIam', 'AIamTarget.mdl'),
    '@FX_INT@': _fx('Abilities', 'Spells', 'Items', 'AIim', 'AIimTarget.mdl'),
    '@FX_POISON@': _fx('Abilities', 'Weapons', 'PoisonSting', 'PoisonStingTarget.mdl'),
    '@FX_FURY@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
}


def _r(x):
    return '%.3f' % x


def _three(prefix, vals):
    return {'@%s1@' % prefix: _r(vals[0]), '@%s2@' % prefix: _r(vals[1]), '@%s3@' % prefix: _r(vals[2])}


def jass_text():
    """the NX_ JASS (after heroes12's AX_ code, before deathwing.py's DW_ code)"""
    import objects
    kind = ''.join("    if id >= '%s' and id <= '%s' then\n        return %d\n    endif\n" % (s['ids'][0], s['ids'][2], s['k'])
                   for s in SOULS)
    types_ = ''.join("    if k == %d then\n        return '%s' + r - 1\n    endif\n" % (s['k'], s['ids'][0]) for s in SOULS)
    names = ''.join('    if k == %d then\n        return "%s"\n    endif\n' % (s['k'], s['name']) for s in SOULS)
    orders = ''.join('    if k == %d then\n        return "%s"\n    endif\n' % (s['k'], s['order']) for s in SOULS)
    setrank = ''.join('    if k == %d then\n%s    endif\n' % (s['k'], ''.join(
        "        call SetUnitAbilityLevel(s, '%s', r)\n" % a for a in s['abil'])) for s in SOULS)
    fxsel = ''.join('    if k == %d then\n        return "%s"\n    endif\n' % (s['k'], ARRIVE[s['key']]) for s in SOULS)
    divine = '(' + ' or '.join("id == '%s'" % d for d in objects.DIVINE_IDS) + ')'
    rep = {
        '@KIND@': kind, '@TYPES@': types_, '@NAMES@': names, '@ORDERS@': orders, '@SETRANK@': setrank,
        '@FXSEL@': fxsel, '@DIVINE@': divine,
        '@HERO@': HERO, '@DRAGON@': DRAGON, '@FLYER@': FLYER, '@CODEX@': CODEX, '@COV@': COV, '@DEVOUR@': DEVOUR,
        '@DEVOUR_ORDER@': DEVOUR_ORDER, '@DUMMY@': DUMMY, '@CRIP@': CRIPPLE, '@P6@': UNYIELD, '@BUFF_R@': BUFF_R,
        '@H1@': SKILL_Q, '@H2@': SKILL_W, '@H3@': SKILL_E, '@H4@': SKILL_R, '@H5@': UNBOUND_CLEAVE,
        '@H6@': UNBOUND_STEAL, '@W3@': 'A7W3', '@E2@': 'A7E2', '@COVET@': COVET, '@G3@': 'A7G3', '@U2@': 'A7U2',
        '@GORGE@': GORGE_ID, '@L3@': 'A7L3', '@L4@': 'A7L4', '@P3@': 'A7P3', '@HUMBLE@': HUMBLE_ID,
        '@MAXP@': str(MAX_POINTS), '@COST_N@': _r(COST_N), '@COST_P0@': _r(COST_P0), '@COST_P@': _r(COST_P),
        '@ASPECT_F@': _r(ASPECT_F), '@PACT_CAP@': _r(PACT_CAP), '@DEV_T@': _r(DEV_T), '@DEV_LEVEL@': str(DEV_LEVEL),
        '@Q_LEN@': _r(Q_LEN), '@Q_W@': _r(Q_W), '@Q_K@': _r(Q_K), '@Q_T@': _r(Q_T), '@E_R@': _r(E_R),
        '@E_K@': _r(E_K), '@E_HEAL@': _r(E_HEAL), '@FURY_D@': _r(FURY_D), '@FURY_S@': _r(FURY_S),
        '@FURY_0@': str(FURY_0), '@FURY_R@': str(FURY_R), '@FURY_FADE@': _r(FURY_FADE), '@BM_R@': _r(BENEATH_R),
        '@BM_F@': _r(BENEATH), '@DISDAIN@': _r(DISDAIN), '@BP_HP@': str(BOSS_PRIDE_HP), '@BP_ARM@': _r(BOSS_PRIDE_ARMOR), '@BP_BASE@': str(BOSS_PRIDE_DMG[0]), '@BP_SIDES@': str(BOSS_PRIDE_DMG[1]), '@HU_T@': _r(HUMBLE_T), '@KNEEL_R@': _r(KNEEL_R),
        '@BIND_AT@': _r(deathwing.BIND_AT), '@BIND_PCT@': '%d' % (deathwing.BIND_AT * 100),
        '@T_FORM@': TEXT['FORM'], '@T_NOPTS@': TEXT['NOPTS'], '@T_HINT1@': TEXT['HINT1'], '@T_HINT2@': TEXT['HINT2'],
        '@T_RESET@': TEXT['RESET'], '@T_DEVOUR@': TEXT['DEVOUR'],
    }
    for prefix, vals in (('Q_D', Q_DMG), ('Q_B', Q_BURN), ('E_D', E_DMG), ('UW_R', UNWORTHY_R), ('GO_F', GORGE_F),
                         ('GO_D', GORGE), ('HU_L', HUMBLE_LESS), ('HU_M', HUMBLE_MORE), ('PB', PL_BLD),
                         ('PU', PL_UNIT), ('MI_D', MIASMA), ('MI_R', MIASMA_R), ('DV', DEV), ('CH', CHARM)):
        rep.update(_three(prefix, vals))
    rep.update(FXS)
    for v in TEXT.values():
        assert '"' not in v and B1 not in v, v
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    for a in AIW_ANCHORS:
        assert a not in s, ('AIW anchor in the NX_ script', a[:60])
    assert 'AX_' not in s.replace('MAX_', '') and 'Alexstrasza' not in s
    return s


def globals_text():
    return GLOBALS


INIT = '    call NX_Init()\n'


def dragon_globals():
    return blackdragon.GLOBALS_TEXT


def dragon_jass():
    return blackdragon.dragon_jass(CODEX)


DRAGON_INIT = blackdragon.INIT
