"""General Nazgrim (H0NZ, Hall of the Dead) - the orc leader hero (2026-12-05, user: like Varian and Azshara, but an
orc berserker: cleaving attacks, the longer he fights the stronger and faster he gets, brutal stunning spells, a strong
leader makes his race strong; after he beats Thrall he takes the Deathlord model).

Two forms (one hero, a permanent morph like Azshara's, azshara.py):
  H0NZ  General Nazgrim, General of the Horde                       levels 1..10
  H0NY  Deathlord Nazgrim, Deathlord of the Ebon Blade             after he beats Thrall's trial
STR hero (STR 27 +3.2 / AGI 16 +1.8 / INT 15 +1.5), melee, armor 4, orc race.

  Innate  Kor'kron Fury: attacks cleave 40% around the target; every hit gives Rage (max 10): +4% damage, +5% attack
          speed, +1% move speed each; at full Rage the cleave is 60%; 4 s without hitting -> -1 Rage every 0.5 s
          Deathlord's Fury (after the trial): max 15, 8 s, life steal 1.5% per Rage
  Innate  Blood of the Horde (while he lives): his own orc units and heroes get Rage too (max 5): +3% damage, +3%
          attack speed each; Horde Eternal (after the trial): max 8 and life steal 1% per Rage
  Q Heroic Shockwave   leaps to the target point, slams: damage + stun in 275, +3 Rage
  W Kor'kron Axe       throws his axe at a unit: damage + stun, it bounces to 1/2/3 more enemies (half damage)
  E Sundering Blow     passive: every 4th/4th/3rd hit deals extra damage, stuns and takes armor away for 5 s
  R Warsong            roar: damage + stun in 600; for 15 s full Rage that does not fade, 25% life steal, 60% cleave;
                       his orc army within 1200 gets full Rage and bloodlust
  Level 10: the trial of Thrall (7 food tiers like the Emperor of Mankind); loot I190..I196.

Models (the user's downloads, read as data only):
  Nazgrim (General + Deathlord, axe missiles)   Lumi (Hive Workshop) - credits in its readme: HerrDave, Tauer,
                                                BaiyuGalan, Ustanak, kangyun
  Thrall Shadowlands (+ Dra'gora missile)       Lumi, johnwar - credits in its readme: Ujimasa Hojo, Tauer, Lefroit
"""
import os
import trialrerun

import azshara

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
NZ_DIR = os.path.join(M, 'Nazgrim')
TH_DIR = os.path.join(M, 'Thrall Shadowlands')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
IMP = 'war3mapImported' + B1

HERO, ALT, BOSS, WOLF = 'H0NZ', 'H0NY', 'n0NT', 'n0NW'
Q, W, E, R = 'A1N1', 'A1N2', 'A1N3', 'A1N4'
FURY, DFURY, HORDE, HORDE2, MORPH, STUN, SUNDER, LUST, RAGE_AS, ARMY_AS, ITEM_AS, BEAR_ARM = (
    'A1N5', 'A1N6', 'A1N7', 'A1N8', 'A1N9', 'A1NA', 'A1NB', 'A1NC', 'A1ND', 'A1NE', 'A1NF', 'A1NG')
B_HORDE, B_HORDE2, B_SUNDER, B_LUST = 'B1N1', 'B1N2', 'B1N3', 'B1N4'
DUMMY = 'h0I0'                      # heroes7's instant dummy

D = IMP + 'Nazgrim' + B1
MODEL_GEN = D + 'Nazgrim.mdx'
MODEL_DL = D + 'NazgrimDeathlord.mdx'
AXE_GEN = D + 'NazgrimAxe.mdx'
AXE_DL = D + 'NazgrimAxeDeathlord.mdx'
MODEL_TH = D + 'Thrall.mdx'
DRAGORA = D + 'Dragora.mdx'
TEX = {'nazgrimskin.blp': D + 'NazgrimSkin.blp', 'thrallshadowlands_tint.blp': D + 'ThrallTint.blp'}
ICON_GEN = P + 'BTNHellScream.blp'
ICON_DL = P + 'BTNRevenant.blp'
ICON_TH = P + 'BTNThrall.blp'

SOURCES = {
    'gen_mdx': os.path.join(NZ_DIR, 'General Nazgrim', 'General_Nazgrim.mdx'),
    'gen_tex': os.path.join(NZ_DIR, 'General Nazgrim', 'NazgrimSkin.blp'),
    'dl_mdx': os.path.join(NZ_DIR, 'Deathlord_Nazgrim.mdx'),
    'axe_mdx': os.path.join(NZ_DIR, 'General_Nazgrim_AxeMissle.mdx'),
    'dlaxe_mdx': os.path.join(NZ_DIR, 'Deathlord_Nazgrim_AxeMissle.mdx'),
    'th_mdx': os.path.join(TH_DIR, 'Thrall Shadowlands', 'ThrallShadowlands_Edit.mdx'),
    'th_tex': os.path.join(TH_DIR, 'Thrall Shadowlands', 'ThrallShadowlands_Tint.blp'),
    'drag_mdx': os.path.join(TH_DIR, "Dra'gora_Missle.mdx"),
}

# ---------------------------------------------------------------------------------------------- numbers
CAP, CAP_DL, IDLE, IDLE_DL = 10, 15, 4.0, 8.0          # Nazgrim's Rage
PCT_DMG, PCT_AS, PCT_MS, DL_STEAL = 0.04, 0.05, 0.01, 0.015
CLEAVE, CLEAVE_MAX, CLEAVE_R = 0.40, 0.60, 250.0
ACAP, ACAP_DL, APCT, ADL_STEAL = 5, 8, 0.03, 0.01      # Blood of the Horde (his orc army)
Q_DMG, Q_R, Q_RANGE = (100, 190, 280), 275.0, 700.0
W_DMG, W_BOUNCE, W_RANGE, W_JUMP = (100, 190, 280), (1, 2, 3), 700.0, 450.0
E_EVERY, E_DMG, E_ARMOR = (4, 4, 3), (40, 70, 100), (3, 4, 5)
R_DMG, R_RADIUS, R_TIME, R_STEAL, R_ARMY, R_CD = 300, 600.0, 15.0, 0.25, 1200.0, 120.0
# stun levels of STUN: (units, heroes) seconds
STUNS = [(1.0, 0.75), (1.5, 1.0), (2.0, 1.25),          # 1-3 Q
         (1.5, 1.0), (2.0, 1.25), (2.5, 1.5),           # 4-6 W
         (0.75, 0.75),                                    # 7 W bounce
         (0.5, 0.25), (0.75, 0.375), (1.0, 0.5),         # 8-10 E
         (1.5, 1.0),                                      # 11 R
         (1.5, 1.5),                                      # 12 Thrall: Dra'gora Throw
         (1.0, 1.0)]                                      # 13 Thrall: Thunder Stomp
STR_LINE = '|n|n|cffff9060Grows with Strength.|r'
SPELLS = [
    (Q, 'ANcl', 0, 'Q', 'Heroic Shockwave', P + 'BTNShockWave.blp', 3, [90, 100, 110], [12, 11, 10],
     ['Nazgrim leaps to the target point and slams the ground: enemies within %d take %d + 1 x STR damage and are '
      'stunned for %.4g seconds (heroes %.4g). He gains 3 Rage.%s|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (Q_R, Q_DMG[k], STUNS[k][0], STUNS[k][1], STR_LINE, (12, 11, 10)[k]) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'shockwave', 'aare': Q_R, 'aran': Q_RANGE,
      'aani': 'spell,slam'}),
    (W, 'ANcl', 1, 'W', "Kor'kron Axe", P + 'BTNBerserkForTrolls.blp', 3, [75, 90, 105], [10, 9, 8],
     ['Nazgrim hurls his axe at an enemy: %d + 1 x STR damage and a %.4g second stun (heroes %.4g). The axe bounces '
      'to %d more %s within %d for half the damage and a 0.75 second stun.%s|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (W_DMG[k], STUNS[3 + k][0], STUNS[3 + k][1], W_BOUNCE[k], 'enemy' if W_BOUNCE[k] == 1 else 'enemies',
         W_JUMP, STR_LINE, (10, 9, 8)[k]) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'thunderbolt', 'aran': W_RANGE,
      'atar': 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero', 'aani': 'spell,throw'}),
    (E, 'AEev', 2, 'E', 'Sundering Blow', (PP + 'PASBTNBash.blp', P + 'BTNBash.blp'), 3, None, None,
     ['Every %s hit of Nazgrim is a Sundering Blow: %d + 0.5 x STR extra damage, a %.4g second stun (heroes %.4g) '
      'and -%d armor for 5 seconds.%s' % (('4th', '4th', '3rd')[k], E_DMG[k], STUNS[7 + k][0], STUNS[7 + k][1],
                                          E_ARMOR[k], STR_LINE) for k in range(3)], {'Eev1': 0.0}),
    (R, 'ANcl', 3, 'R', 'Warsong', P + 'BTNBattleRoar.blp', 1, [150], [R_CD],
     ['Nazgrim roars the war song of the Horde: enemies within %d take %d + 2 x STR damage and are stunned for 1.5 '
      'seconds (heroes 1). For %d seconds his Rage is full and does not fade, he steals %d%% of his attack damage as '
      'life and cleaves %d%%; his orc units and heroes within %d get full Rage and bloodlust (+30%% attack speed, '
      '+25%% move speed).%s|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (R_RADIUS, R_DMG, R_TIME, R_STEAL * 100, CLEAVE_MAX * 100, R_ARMY, STR_LINE, R_CD)],
     {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'roar', 'aani': 'spell'}),
]
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
FURY_TIP = ("Kor'kron Fury", 'His attacks cleave %d%% of their damage to enemies within %d of the target. Every hit '
            'gives him 1 Rage (at most %d): +%d%% damage, +%d%% attack speed and +%d%% move speed each. At full Rage '
            'he cleaves %d%%. After %d seconds without a hit he loses 1 Rage every half second.'
            '|n|n|cffff6040Thrall comes to test him at level 10.|r'
            % (CLEAVE * 100, CLEAVE_R, CAP, PCT_DMG * 100, PCT_AS * 100, PCT_MS * 100, CLEAVE_MAX * 100, IDLE))
DFURY_TIP = ("Deathlord's Fury", "Everything of Kor'kron Fury, but Rage goes up to %d, fades only after %d seconds "
             'without a hit, and every Rage steals %.3g%% of his attack damage as life.'
             % (CAP_DL, IDLE_DL, DL_STEAL * 100))
HORDE_TIP = ('Blood of the Horde', 'While Nazgrim lives, his own orc units and heroes fight with Rage too: every hit '
             'gives 1 Rage (at most %d, more with his Marks of the Kor\'kron): +%d%% damage and +%d%% attack speed '
             'each, lost after %d seconds without a hit.' % (ACAP, APCT * 100, APCT * 100, IDLE))
HORDE2_TIP = ('Horde Eternal', 'Blood of the Horde after the trial: his orc army holds up to %d Rage, and every Rage '
              'steals %d%% of its attack damage as life.' % (ACAP_DL, ADL_STEAL * 100))
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T2'
RR = dict(prefix='NZ', state_key=20, is_hero='NZ_IsNz', start='NZ_Start(h, false)', boss='Thrall',
          hero='General Nazgrim')

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, "Mark of the Kor'kron"),
    (FURY, 'ACev', FURY_TIP[0], 1, {'Eev1': 0.0, 'aart': P + 'BTNBerserk.blp', 'abpx': 1, 'abpy': 1,
                                    'atp1': FURY_TIP[0], 'aub1': FURY_TIP[1]}),
    (DFURY, 'ACev', DFURY_TIP[0], 1, {'Eev1': 0.0, 'aart': P + 'BTNUnholyFrenzy.blp', 'abpx': 1, 'abpy': 1,
                                      'atp1': DFURY_TIP[0], 'aub1': DFURY_TIP[1]}),
    (HORDE, 'AOae', HORDE_TIP[0], 1, {'Oae1': 0.0, 'Oae2': 0.0, 'aare': 99999.0, 'abuf': B_HORDE,
                                      'aart': P + 'BTNOrcBattleStandard.blp',
                                      'atar': 'air,ground,self,player,vulnerable,invulnerable', 'abpx': 2, 'abpy': 1,
                                      'atp1': HORDE_TIP[0], 'aub1': HORDE_TIP[1], 'atat': ''}),
    (HORDE2, 'AOae', HORDE2_TIP[0], 1, {'Oae1': 0.0, 'Oae2': 0.0, 'aare': 99999.0, 'abuf': B_HORDE2,
                                        'aart': P + 'BTNDeathPact.blp',
                                        'atar': 'air,ground,self,player,vulnerable,invulnerable', 'abpx': 2, 'abpy': 1,
                                        'atp1': HORDE2_TIP[0], 'aub1': HORDE2_TIP[1], 'atat': ''}),
    (MORPH, 'ANrg', 'Rise as Deathlord', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                             'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': ICON_DL,
                                             'abpx': 3, 'abpy': 1, 'atp1': 'Rise as Deathlord'}),
    (STUN, 'AHtb', 'Nazgrim (stun)', len(STUNS), {'Htb1': 0.0, 'adur': [s[0] for s in STUNS],
                                                  'ahdu': [s[1] for s in STUNS], 'aran': 99999.0, 'amcs': 0,
                                                  'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (SUNDER, 'Afae', 'Sundering Blow (armor)', 3, {'Fae1': list(E_ARMOR), 'Fae2': 0, 'adur': 5.0, 'ahdu': 5.0,
                                                   'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'abuf': B_SUNDER,
                                                   'amat': '', 'atar': UNIT_TARGET}),
    (LUST, 'Ablo', 'Warsong (bloodlust)', 1, {'Blo1': 0.30, 'Blo2': 0.25, 'Blo3': 0.15, 'adur': R_TIME,
                                              'ahdu': R_TIME, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
                                              'abuf': B_LUST,
                                              'atar': 'air,ground,friend,self,vulnerable,invulnerable,organic,'
                                                      'mechanical,hero,nonhero'}),
    (RAGE_AS, 'AIsx', "Kor'kron Fury (attack speed)", CAP_DL, {'Isx1': [round(PCT_AS * k, 3) for k in range(1, CAP_DL + 1)]}),
    (ARMY_AS, 'AIsx', 'Blood of the Horde (attack speed)', ACAP_DL + 3,
     {'Isx1': [round(APCT * k, 3) for k in range(1, ACAP_DL + 4)]}),
    (ITEM_AS, 'AIsx', "Mark of the Kor'kron (attack speed)", 7, {'Isx1': [0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.50]}),
    (BEAR_ARM, 'AId1', "Mark of the Kor'kron (armor)", 2, {'Idef': 0}),
]
_FX = lambda *p: B1.join(p)
NEW_BUFFS = [
    ('BOae', B_HORDE, [('fnam', 3, HORDE_TIP[0]), ('ftip', 3, HORDE_TIP[0]), ('fart', 3, P + 'BTNOrcBattleStandard.blp'),
                       ('fube', 3, 'General Nazgrim leads this warrior: Rage on every hit.')]),
    ('BOae', B_HORDE2, [('fnam', 3, HORDE2_TIP[0]), ('ftip', 3, HORDE2_TIP[0]), ('fart', 3, P + 'BTNDeathPact.blp'),
                        ('fube', 3, 'The Deathlord leads this warrior: more Rage, and Rage steals life.')]),
    ('Bfae', B_SUNDER, [('fnam', 3, 'Sundered'), ('ftip', 3, 'Sundered'), ('fart', 3, P + 'BTNBash.blp'),
                        ('fube', 3, 'Sundered by Nazgrim: less armor.')]),
    ('Bblo', B_LUST, [('fnam', 3, 'Warsong'), ('ftip', 3, 'Warsong'), ('fart', 3, P + 'BTNBattleRoar.blp'),
                      ('fube', 3, 'The war song of the Horde: faster attacks and movement.')]),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - the scale of the Emperor of Mankind
TIERS = [(0, 2000, 50, 60, 1.0, 3), (50, 2500, 70, 80, 1.2, 5), (100, 3000, 70, 80, 1.5, 6),
         (150, 3500, 90, 100, 1.8, 8), (200, 4500, 120, 140, 2.5, 12), (250, 5000, 180, 200, 3.0, 18),
         (300, 10000, 250, 300, 5.0, 38)]
BASE_COOLDOWN = 1.8
BOSS_THROW = [100, 140, 180, 230, 300, 400, 600]       # Dra'gora Throw, every 10 s, stun 1.5 s
BOSS_CHAIN = [80, 110, 140, 180, 240, 320, 500]        # Chain Lightning, every 8 s, 3 more bounces at 75%
BOSS_STOMP = [0, 0, 0, 0, 200, 280, 450]               # Thunder Stomp from tier V, every 12 s, stun 1 s
WOLVES = [None, None, (500, 20), (650, 28), (800, 36), (1000, 48), (1600, 80)]   # Feral Spirit from tier III
LINES = [   # (Thrall appears, Nazgrim replies, Thrall defeated)
    ('A general without an army is just an orc with an axe. Show me what is left of you, Nazgrim.',
     'An orc with an axe is all the Horde ever needed.',
     'Strong arms... but a general needs warriors behind him.'),
    ('A handful of warriors. Garrosh had more when he led us to ruin.',
     'I am not Garrosh. Watch and learn, Warchief.',
     'Your blade is honest. Your warband is still small.'),
    ('Your war drums carry far. Let us see if your heart matches them.',
     'My heart beats for the Horde. Lok\'tar!',
     'The ancestors hear your drums, General. Keep beating them.'),
    ('An army worthy of the Kor\'kron. Now prove you can lead it without breaking it.',
     'I lead from the front. Always.',
     'You fight like Broxigar. The Horde will follow you.'),
    ('So many orcs under one banner... I have seen where that road ends.',
     'Then stand aside and see where it ends this time.',
     'Perhaps the Horde needs a fist, not a shaman. Lead it well.'),
    ('The earth trembles under your march. Do you hear the elements weep?',
     'I hear only war drums.',
     'Go then, General. Carry the Horde where I could not.'),
    ('THE HORDE STANDS BEHIND YOU! NOW SHOW ME WHY THEY FOLLOW!',
     'FOR THE HORDE! LOK\'TAR OGAR!',
     'Victory or death... you have chosen both. LOK\'TAR, GENERAL!'),
]
FIGHT_LINES = {
    't75': 'The spirits of the earth answer me, General. Do yours?',
    't50': 'Enough! Dra\'gora, drink his blood!',
    'n50': 'Is that the Warchief\'s strength? I have felt more from a peon!',
    't25': 'You fight like a true son of Durotar...',
    'throw': 'Dra\'gora!',
    'withdraw': 'Rise again, General. The trial waits for you.',
    'return': 'You stand again. So does your trial.',
    'nreturn': 'Again, Warchief. Until one of us falls.',
    'ascend': 'Death did not stop me before. It will not stop me now.',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: armor, STR, all stats;
#  army (orc units, not heroes; best value per player): ITEM_AS level, damage, life steal, extra Rage)
ITEMS = [
    ('I190', "Mark of the Kor'kron (I)",   'BTNSteelMelee',      0.10, 0.00, 0.00, 1, 0.05, 0.08, 0),
    ('I191', "Mark of the Kor'kron (II)",  'BTNThoriumMelee',    0.00, 0.10, 0.00, 2, 0.06, 0.07, 0),
    ('I192', "Mark of the Kor'kron (III)", 'BTNArcaniteMelee',   0.00, 0.15, 0.00, 3, 0.08, 0.06, 1),
    ('I193', "Mark of the Kor'kron (IV)",  'BTNOrcMeleeUpOne',   0.00, 0.20, 0.00, 4, 0.10, 0.05, 1),
    ('I194', "Mark of the Kor'kron (V)",   'BTNOrcMeleeUpTwo',   0.00, 0.25, 0.00, 5, 0.12, 0.04, 2),
    ('I195', "Mark of the Kor'kron (VI)",  'BTNOrcMeleeUpThree', 0.00, 0.30, 0.00, 6, 0.15, 0.03, 2),
    ('I196', "Dra'gora, the Warchief's Axe", 'BTNBerserkForTrolls', 0.00, 0.00, 0.50, 7, 0.20, 0.08, 3),
]
DRAGORA_ITEM = ITEMS[-1][0]
AS_PCT = [10, 12, 15, 20, 25, 30, 50]


def _item_text(it):
    (iid, name, icon, arm, st, alls, asl, dmg, steal, cap) = it
    own = []
    if arm:
        own.append('+%.2g armor' % arm)
    if st:
        own.append('+%.2g Strength' % st)
    if alls:
        own.append('+%.2g to all attributes' % alls)
    army = '+%d%% attack speed, +%d%% damage, %d%% life steal' % (AS_PCT[asl - 1], round(dmg * 100), round(steal * 100))
    if cap:
        army += ', +%d Rage for Blood of the Horde' % cap
    return ['|cffff6040The bearer:|r %s per food its owner uses (follows the food).' % ' and '.join(own),
            '|cffff6040His orc army|r (units, not heroes; the best Mark of the player counts): %s.' % army]


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffffcc00%s|r' if iid == DRAGORA_ITEM else '|cffff6040%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cffff6040Left behind by Thrall.|r'), ('ides', 3, body),
            ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


# ---------------------------------------------------------------------------------------------- files
# a copy of every source file is kept in the repo (like azshara.VENDOR)
VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_aiw_src', 'assets', 'nazgrim')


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
    """every file Nazgrim needs (archive name -> bytes) plus '__missing__'"""
    missing = load_missing()
    if missing:
        return {'__missing__': missing}
    out = {
        MODEL_GEN: azshara.retexture(_read('gen_mdx'), TEX)[0],
        MODEL_DL: _read('dl_mdx'),
        AXE_GEN: _read('axe_mdx'),
        AXE_DL: _read('dlaxe_mdx'),
        MODEL_TH: azshara.retexture(_read('th_mdx'), TEX)[0],
        DRAGORA: _read('drag_mdx'),
        TEX['nazgrimskin.blp']: azshara.fix_abits(_read('gen_tex')),
        TEX['thrallshadowlands_tint.blp']: azshara.fix_abits(_read('th_tex')),
    }
    out['__missing__'] = [n for n, v in out.items() if not v]
    return out


def files(nz):
    return {k: v for k, v in nz.items() if not k.startswith('__')}


# ---------------------------------------------------------------------------------------------- object data
def w3a_entries(nz=None):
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


def w3h_entries(nz=None):
    return list(NEW_BUFFS)


def _hero_mods(alt):
    names = ', '.join(s[4] for s in SPELLS[:3]) + ' and ' + SPELLS[3][4] + ' (ultimate)'
    icon = ICON_DL if alt else ICON_GEN
    mods = [
        ('upro', 3, 'Nazgrim'),
        ('umdl', 3, (MODEL_DL if alt else MODEL_GEN)[:-4] + '.mdl'), ('usca', 1, 1.0),
        ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join(s[0] for s in SPELLS)),
        ('uabi', 3, 'AInv,' + (DFURY + ',' + HORDE2 if alt else FURY + ',' + HORDE)), ('ufoo', 0, 5),
        ('ustr', 0, 27), ('uagi', 0, 16), ('uint', 0, 15), ('ustp', 2, 3.2), ('uagp', 2, 1.8), ('uinp', 2, 1.5),
        ('upra', 3, 'STR'), ('ua1b', 0, 1), ('ua1d', 0, 2), ('ua1s', 0, 6), ('ua1c', 2, 1.8), ('udef', 0, 4),
        ('urac', 3, 'orc'), ('umvs', 0, 300), ('uwal', 2, 240.0),
    ]
    if alt:
        mods += [('unam', 3, 'Deathlord of the Ebon Blade'), ('utip', 3, 'Deathlord Nazgrim'),
                 ('utub', 3, 'Nazgrim beat Thrall and rose as a Deathlord of the Ebon Blade: his fury never dies.'
                             '|n|nSpells: ' + names + '.')]
    else:
        mods += [('unam', 3, 'General of the Horde'), ('utip', 3, 'Hire |cffffcc00General Nazgrim|r'),
                 ('utub', 3, 'General Nazgrim of the Kor\'kron, the fist of the Horde. A melee berserker: his blows '
                             'cleave, every hit makes him faster and stronger, and his orcs fight with his Rage. At '
                             'level 10 Thrall comes to test him - beat him and Nazgrim rises as a Deathlord.'
                             '|n|nSpells: ' + names + '.'),
                 ('ubpx', 0, 0), ('ubpy', 0, 2)]
    return mods


def units(nz=None):
    t0 = TIERS[0]
    boss = [
        ('unam', 3, 'Thrall'), ('utip', 3, 'Thrall'), ('upro', 3, 'Thrall'),
        ('ides', 3, 'Thrall, son of Durotan. He comes to test General Nazgrim at level 10.'),
        ('uico', 3, ICON_TH), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'other'),
        ('umdl', 3, MODEL_TH[:-4] + '.mdl'), ('usca', 1, 1.2), ('ussc', 1, 1.8),
        ('uhpm', 0, t0[1]), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, t0[2] - 1), ('ua1d', 0, 1), ('ua1s', 0, t0[3] - t0[2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'), ('ua1r', 0, 128),
        ('uacq', 2, 900.0), ('udef', 0, t0[5]), ('udty', 3, 'Large'), ('umvs', 0, 300), ('ucol', 2, 32.0),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    wolf = [
        ('unam', 3, 'Feral Spirit'), ('utip', 3, 'Feral Spirit'), ('uabi', 3, ''), ('upgr', 3, ''),
        ('urac', 3, 'other'), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('ulev', 0, 6),
    ]
    return [('Obla', HERO, _hero_mods(False)), ('Obla', ALT, _hero_mods(True)), ('ogru', BOSS, boss),
            ('osw3', WOLF, wolf)]


# ---------------------------------------------------------------------------------------------- JASS
def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _data():
    L = ['function NZ_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        L.append('    set NZ_TFood[%d] = %d\n    set NZ_THp[%d] = %d\n    set NZ_TDmin[%d] = %d\n    set NZ_TDmax[%d] = %d\n'
                 '    set NZ_TCd[%d] = %.4f\n    set NZ_TArm[%d] = %d\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm))
        wh, wd = WOLVES[t] or (0, 0)
        L.append('    set NZ_TThrow[%d] = %d.0\n    set NZ_TChain[%d] = %d.0\n    set NZ_TStomp[%d] = %d.0\n'
                 '    set NZ_TWHp[%d] = %d\n    set NZ_TWDmg[%d] = %d\n'
                 % (t, BOSS_THROW[t], t, BOSS_CHAIN[t], t, BOSS_STOMP[t], t, wh, t, wd))
        a, b, c = LINES[t]
        L.append('    set NZ_LIn[%d] = "%s"\n    set NZ_LRe[%d] = "%s"\n    set NZ_LOut[%d] = "%s"\n'
                 % (t, _jstr(a), t, _jstr(b), t, _jstr(c)))
    for k, it in enumerate(ITEMS):
        (iid, name, icon, arm, st, alls, asl, dmg, steal, cap) = it
        L.append("    set NZ_IId[%d] = '%s'\n    set NZ_IName[%d] = \"%s\"\n    set NZ_IArm[%d] = %.3f\n"
                 "    set NZ_IStr[%d] = %.3f\n    set NZ_IAll[%d] = %.3f\n    set NZ_IAs[%d] = %d\n"
                 "    set NZ_IDmg[%d] = %.3f\n    set NZ_ISteal[%d] = %.3f\n    set NZ_ICap[%d] = %d\n"
                 % (k, iid, k, _jstr(name), k, arm, k, st, k, alls, k, asl, k, dmg, k, steal, k, cap))
    for k in range(3):
        L.append('    set NZ_QDmg[%d] = %d.0\n    set NZ_WAxe[%d] = %d.0\n    set NZ_WBounce[%d] = %d\n'
                 '    set NZ_EEvery[%d] = %d\n    set NZ_EDmg[%d] = %d.0\n'
                 % (k + 1, Q_DMG[k], k + 1, W_DMG[k], k + 1, W_BOUNCE[k], k + 1, E_EVERY[k], k + 1, E_DMG[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


def _mdl(path):
    return path.replace(B1, BS)[:-4] + '.mdl'


FX = {
    '@STOMP@': BS.join(('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl')),
    '@CLAP@': BS.join(('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl')),
    '@SMASH@': BS.join(('Abilities', 'Spells', 'Other', 'Stampede', 'StampedeMissileDeath.mdl')),
    '@CLEAVEFX@': BS.join(('Abilities', 'Spells', 'Other', 'Cleave', 'CleaveDamageTarget.mdl')),
    '@ROAR@': BS.join(('Abilities', 'Spells', 'NightElf', 'BattleRoar', 'RoarCaster.mdl')),
    '@LUSTFX@': BS.join(('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl')),
    '@BLOOD@': BS.join(('Objects', 'Spawnmodels', 'Orc', 'Orcblood', 'BattrollBlood.mdl')),
    '@ANIMATE@': BS.join(('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl')),
    '@DEATHPACT@': BS.join(('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl')),
    '@NOVA@': BS.join(('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl')),
    '@SPIRIT@': BS.join(('Abilities', 'Spells', 'Orc', 'FeralSpirit', 'feralspirittarget.mdl')),
    '@LIGHTNING@': BS.join(('Abilities', 'Weapons', 'Bolt', 'BoltImpact.mdl')),
    '@AXE@': _mdl(AXE_GEN), '@AXEDL@': _mdl(AXE_DL), '@DRAGORA@': _mdl(DRAGORA),
    '@HERO@': HERO, '@ALT@': ALT, '@BOSS@': BOSS, '@WOLF@': WOLF, '@DUMMY@': DUMMY,
    '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH, '@STUN@': STUN, '@SUNDER@': SUNDER, '@LUST@': LUST,
    '@RAGEAS@': RAGE_AS, '@ARMYAS@': ARMY_AS, '@ITEMAS@': ITEM_AS, '@BEARARM@': BEAR_ARM,
    '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
    '@CAP@': str(CAP), '@CAP_DL@': str(CAP_DL), '@IDLE@': str(int(IDLE * 2)), '@IDLE_DL@': str(int(IDLE_DL * 2)),
    '@PCT_DMG@': '%.3f' % PCT_DMG, '@PCT_MS@': '%.3f' % PCT_MS, '@DL_STEAL@': '%.4f' % DL_STEAL,
    '@CLEAVE@': '%.2f' % CLEAVE, '@CLEAVE_MAX@': '%.2f' % CLEAVE_MAX, '@CLEAVE_R@': '%.1f' % CLEAVE_R,
    '@ACAP@': str(ACAP), '@ACAP_DL@': str(ACAP_DL), '@APCT@': '%.3f' % APCT, '@ADL_STEAL@': '%.4f' % ADL_STEAL,
    '@Q_R@': '%.1f' % Q_R, '@W_JUMP@': '%.1f' % W_JUMP,
    '@R_DMG@': '%d.0' % R_DMG, '@R_RAD@': '%.1f' % R_RADIUS, '@R_HALF@': str(int(R_TIME * 2)),
    '@R_STEAL@': '%.2f' % R_STEAL, '@R_ARMY@': '%.1f' % R_ARMY,
}
for _k, _v in FIGHT_LINES.items():
    FX['@L_%s@' % _k.upper()] = _jstr(_v)

JASS = r'''//===========================================================================
//  General Nazgrim (nazgrim.py): Kor'kron Fury / Blood of the Horde (Rage), spells, the trial of Thrall, the Marks
//  Hashtable NZ_HT, by unit handle:
//    any orc  0 Rage, 1 half-seconds without a hit, 2 Warsong half-seconds left
//    Nazgrim  5 Sundering Blow counter, 20 state (0 none / 1 trial / 2 done / 3 waiting for him to rise / 4 ceremony /
//             5 ceremony when he rises), 21 Thrall, 22 ceremony seconds, 23 fight seconds, 24 lines said (bits),
//             25 reply countdown, 26 reply tier, 27 morph disabled
//    Thrall   50 Nazgrim, 51 tier, 53 bloodlust effect
//    bearer   40-42 stats given, 43 armor given
//===========================================================================
@DATA@
function NZ_IsNz takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function NZ_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u)
endfunction

function NZ_Dummy takes player p, real x, real y, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function NZ_Stun takes player p, unit u, integer lv returns nothing
    if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(NZ_Dummy(p, GetUnitX(u), GetUnitY(u), '@STUN@', lv), "thunderbolt", u)
    endif
endfunction

// spell damage of this script (the damage handler must not take it for an attack)
function NZ_Dmg takes unit s, unit u, real amt, boolean magic returns nothing
    set NZ_Busy = true
    if magic then
        call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    else
        call UnitDamageTarget(s, u, amt, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set NZ_Busy = false
endfunction

function NZ_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function NZ_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

// Thrall speaks blue, Nazgrim red: chat to everyone and floating text over the speaker
function NZ_SayT takes unit u, string s returns nothing
    call Msg("|cff60a0ffThrall:|r \"" + s + "\"")
    call NZ_Float(u, s, 96, 160, 255)
endfunction

function NZ_SayN takes unit u, string s returns nothing
    call Msg("|cffff6040Nazgrim:|r \"" + s + "\"")
    call NZ_Float(u, s, 255, 96, 64)
endfunction

function NZ_Fix takes unit u, integer ab, integer lv returns nothing
    if lv <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
    else
        if GetUnitAbilityLevel(u, ab) == 0 then
            call UnitAddAbility(u, ab)
            call UnitMakeAbilityPermanent(u, true, ab)
        endif
        if GetUnitAbilityLevel(u, ab) != lv then
            call SetUnitAbilityLevel(u, ab, lv)
        endif
    endif
endfunction

// a hidden armor bonus (AId1 based, 2 levels) of exactly v, kept in hashtable key slot
function NZ_SetArmor takes unit u, integer ab, integer slot, integer v returns nothing
    local integer k = GetHandleId(u)
    local ability a
    if v <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
        call RemoveSavedInteger(NZ_HT, k, slot)
        return
    endif
    if GetUnitAbilityLevel(u, ab) == 0 then
        call UnitAddAbility(u, ab)
        call UnitMakeAbilityPermanent(u, true, ab)
        call SaveInteger(NZ_HT, k, slot, -1)
    endif
    if LoadInteger(NZ_HT, k, slot) != v then
        set a = BlzGetUnitAbility(u, ab)
        call BlzSetAbilityIntegerLevelField(a, ABILITY_ILF_DEFENSE_BONUS_IDEF, 0, v)
        call BlzSetAbilityIntegerLevelField(a, ABILITY_ILF_DEFENSE_BONUS_IDEF, 1, v)
        call SetUnitAbilityLevel(u, ab, 2)
        call SetUnitAbilityLevel(u, ab, 1)
        call SaveInteger(NZ_HT, k, slot, v)
        set a = null
    endif
endfunction

function NZ_Pull takes nothing returns nothing
    call GroupAddUnit(NZ_Dst, GetEnumUnit())
endfunction

// ForGroup, not FirstOfGroup, over long-lived groups (removed units stop a FirstOfGroup loop: vw_code.j)
function NZ_Back takes group src, group dst returns nothing
    set NZ_Dst = dst
    call ForGroup(src, function NZ_Pull)
    call GroupClear(src)
endfunction

function NZ_Purge takes group g returns nothing
    call GroupClear(NZ_Swap)
    call NZ_Back(g, NZ_Swap)
    call NZ_Back(NZ_Swap, g)
endfunction

function NZ_Z takes real x, real y returns real
    call MoveLocation(NZ_Loc, x, y)
    return GetLocationZ(NZ_Loc)
endfunction

//---------------------------------------------------------------- Rage
function NZ_Cap takes unit u returns integer
    local integer pid = GetPlayerId(GetOwningPlayer(u))
    if pid > 11 then
        return 0
    endif
    if NZ_IsNz(u) then
        if GetUnitTypeId(u) == '@ALT@' then
            return @CAP_DL@
        endif
        return @CAP@
    endif
    if not NZ_Lead[pid] then
        return 0
    endif
    if NZ_Dl[pid] then
        return @ACAP_DL@ + NZ_WCap[pid]
    endif
    return @ACAP@ + NZ_WCap[pid]
endfunction

function NZ_SetRage takes unit u, integer st returns nothing
    local integer old = LoadInteger(NZ_HT, GetHandleId(u), 0)
    if st < 0 then
        set st = 0
    endif
    call SaveInteger(NZ_HT, GetHandleId(u), 0, st)
    if NZ_IsNz(u) then
        call NZ_Fix(u, '@RAGEAS@', st)
        call SetUnitMoveSpeed(u, GetUnitDefaultMoveSpeed(u) * (1.0 + @PCT_MS@ * st))
        if st > 0 and st >= NZ_Cap(u) then
            if old < st then
                call DestroyEffect(AddSpecialEffectTarget("@LUSTFX@", u, "overhead"))
            endif
            call SetUnitVertexColor(u, 255, 120, 110, 255)
        else
            call SetUnitVertexColor(u, 255, 255, 255, 255)
        endif
    else
        call NZ_Fix(u, '@ARMYAS@', st)
    endif
endfunction

function NZ_AddRage takes unit u, integer n returns nothing
    local integer cap = NZ_Cap(u)
    local integer k = GetHandleId(u)
    local integer st = LoadInteger(NZ_HT, k, 0)
    if cap <= 0 then
        return
    endif
    call SaveInteger(NZ_HT, k, 1, 0)
    if st < cap then
        call NZ_SetRage(u, IMinBJ(cap, st + n))
    endif
    if not IsUnitInGroup(u, NZ_Rg) then
        call GroupAddUnit(NZ_Rg, u)
    endif
endfunction

// every half second: Rage fades after the idle time, Warsong keeps it full
function NZ_Half takes nothing returns nothing
    local unit u
    local integer k
    local integer st
    local integer cap
    local integer un
    local integer lim
    call NZ_Purge(NZ_Rg)
    call GroupClear(NZ_Keep2)
    loop
        set u = FirstOfGroup(NZ_Rg)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Rg, u)
        set k = GetHandleId(u)
        if GetWidgetLife(u) <= 0.405 then
            call NZ_SetRage(u, 0)
            call SaveInteger(NZ_HT, k, 2, 0)
        else
            set st = LoadInteger(NZ_HT, k, 0)
            set cap = NZ_Cap(u)
            set un = LoadInteger(NZ_HT, k, 2)
            if un > 0 and cap > 0 then
                call SaveInteger(NZ_HT, k, 2, un - 1)
                call SaveInteger(NZ_HT, k, 1, 0)
                if st != cap then
                    call NZ_SetRage(u, cap)
                endif
            elseif st > cap then
                call NZ_SetRage(u, cap)
            else
                call SaveInteger(NZ_HT, k, 1, LoadInteger(NZ_HT, k, 1) + 1)
                set lim = @IDLE@
                if GetUnitTypeId(u) == '@ALT@' then
                    set lim = @IDLE_DL@
                endif
                if LoadInteger(NZ_HT, k, 1) >= lim then
                    call NZ_SetRage(u, st - 1)
                endif
            endif
            if LoadInteger(NZ_HT, k, 0) > 0 or LoadInteger(NZ_HT, k, 2) > 0 then
                call GroupAddUnit(NZ_Keep2, u)
            endif
        endif
    endloop
    call NZ_Back(NZ_Keep2, NZ_Rg)
    set u = null
endfunction

function NZ_Cleave takes unit s, unit v, real amt returns nothing
    local player p = GetOwningPlayer(s)
    local unit u
    if amt < 1.0 then
        return
    endif
    call GroupEnumUnitsInRange(NZ_Enum, GetUnitX(v), GetUnitY(v), @CLEAVE_R@, null)
    set NZ_Busy = true
    loop
        set u = FirstOfGroup(NZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Enum, u)
        if u != v and NZ_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) then
            call UnitDamageTarget(s, u, amt, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call DestroyEffect(AddSpecialEffectTarget("@CLEAVEFX@", u, "chest"))
        endif
    endloop
    set NZ_Busy = false
endfunction

// attacks of orc units (damage type normal): Rage, Sundering Blow, cleave, life steal, the Marks
function NZ_OnDamage takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local player p
    local integer pid
    local integer k
    local integer st
    local integer lv
    local integer n
    local real steal = 0.0
    local real cl
    if NZ_Busy or d <= 0.0 or s == null or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL then
        set s = null
        set v = null
        return
    endif
    if not IsUnitRace(s, RACE_ORC) or IsUnitType(s, UNIT_TYPE_STRUCTURE) then
        set s = null
        set v = null
        return
    endif
    set p = GetOwningPlayer(s)
    set pid = GetPlayerId(p)
    if pid > 11 or not IsUnitEnemy(v, p) then
        set s = null
        set v = null
        return
    endif
    set k = GetHandleId(s)
    if NZ_IsNz(s) then
        call NZ_AddRage(s, 1)
        set st = LoadInteger(NZ_HT, k, 0)
        set d = d * (1.0 + @PCT_DMG@ * st)
        set lv = GetUnitAbilityLevel(s, '@E@')
        if lv > 0 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
            set n = LoadInteger(NZ_HT, k, 5) + 1
            if n >= NZ_EEvery[lv] then
                set n = 0
                set d = d + NZ_EDmg[lv] + SS_Bonus(s, 0.5)
                call NZ_Fx("@SMASH@", GetUnitX(v), GetUnitY(v), 0.8, 255, 255, 255)
                call NZ_Stun(p, v, 7 + lv)
                call IssueTargetOrder(NZ_Dummy(p, GetUnitX(v), GetUnitY(v), '@SUNDER@', lv), "faeriefire", v)
            endif
            call SaveInteger(NZ_HT, k, 5, n)
        endif
        if GetUnitTypeId(s) == '@ALT@' then
            set steal = @DL_STEAL@ * st
        endif
        set cl = @CLEAVE@
        if LoadInteger(NZ_HT, k, 2) > 0 then
            set steal = steal + @R_STEAL@
            set cl = @CLEAVE_MAX@
        elseif st >= NZ_Cap(s) then
            set cl = @CLEAVE_MAX@
        endif
        call NZ_Cleave(s, v, d * cl)
    else
        call NZ_AddRage(s, 1)
        set st = LoadInteger(NZ_HT, k, 0)
        set d = d * (1.0 + @APCT@ * st)
        if NZ_Dl[pid] then
            set steal = @ADL_STEAL@ * st
        endif
        if not IsUnitType(s, UNIT_TYPE_HERO) then
            set d = d * (1.0 + NZ_WDmg[pid])
            set steal = steal + NZ_WSteal[pid]
        endif
    endif
    call BlzSetEventDamage(d)
    if steal > 0.0 and GetWidgetLife(s) > 0.405 then
        call SetWidgetLife(s, GetWidgetLife(s) + d * steal)
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- moving things (every 0.03 s)
// kinds: 1 Q leap, 2 W axe, 3 Dra'gora Throw (Thrall), 4 chain lightning bolt
function NZ_New takes integer kind, unit u, effect f, real x, real y, real dur returns integer
    local integer i = NZ_N
    if i >= 300 then
        return -1
    endif
    set NZ_N = NZ_N + 1
    set NZ_PK[i] = kind
    set NZ_PU[i] = u
    set NZ_PV[i] = null
    set NZ_PF[i] = f
    set NZ_PX[i] = x
    set NZ_PY[i] = y
    set NZ_PSX[i] = x
    set NZ_PSY[i] = y
    set NZ_PT[i] = 0.0
    set NZ_PD[i] = dur
    set NZ_PM[i] = 1.0
    set NZ_PL[i] = 0
    set NZ_PN[i] = 0
    set NZ_PG[i] = null
    set NZ_PB[i] = null
    return i
endfunction

function NZ_Del takes integer i returns nothing
    local integer j = NZ_N - 1
    if i != j then
        set NZ_PK[i] = NZ_PK[j]
        set NZ_PU[i] = NZ_PU[j]
        set NZ_PV[i] = NZ_PV[j]
        set NZ_PF[i] = NZ_PF[j]
        set NZ_PX[i] = NZ_PX[j]
        set NZ_PY[i] = NZ_PY[j]
        set NZ_PSX[i] = NZ_PSX[j]
        set NZ_PSY[i] = NZ_PSY[j]
        set NZ_PT[i] = NZ_PT[j]
        set NZ_PD[i] = NZ_PD[j]
        set NZ_PM[i] = NZ_PM[j]
        set NZ_PL[i] = NZ_PL[j]
        set NZ_PN[i] = NZ_PN[j]
        set NZ_PG[i] = NZ_PG[j]
        set NZ_PB[i] = NZ_PB[j]
    endif
    set NZ_PU[j] = null
    set NZ_PV[j] = null
    set NZ_PF[j] = null
    set NZ_PG[j] = null
    set NZ_PB[j] = null
    set NZ_N = j
endfunction

// Q lands
function NZ_Slam takes unit c, real x, real y, integer lv returns nothing
    local player p = GetOwningPlayer(c)
    local real dmg = NZ_QDmg[lv] + SS_Bonus(c, 1.0)
    local unit u
    if GetUnitTypeId(c) == '@ALT@' then
        call NZ_Fx("@STOMP@", x, y, 1.3, 120, 200, 255)
        call NZ_Fx("@NOVA@", x, y, 1.2, 160, 220, 255)
    else
        call NZ_Fx("@STOMP@", x, y, 1.3, 255, 200, 160)
        call NZ_Fx("@CLAP@", x, y, 1.0, 255, 140, 90)
    endif
    call TerrainDeformCrater(x, y, 250.0, 40.0, 400, false)
    call GroupEnumUnitsInRange(NZ_Enum, x, y, @Q_R@, null)
    loop
        set u = FirstOfGroup(NZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Enum, u)
        if NZ_Ok(u, p) then
            call NZ_Dmg(c, u, dmg, false)
            call NZ_Stun(p, u, lv)
        endif
    endloop
    call NZ_AddRage(c, 3)
endfunction

// the nearest visible enemy of p within W_JUMP of (x, y) that is not in hit
function NZ_Next takes player p, real x, real y, group hit returns unit
    local unit u
    local unit best = null
    local real bd = 999999999.0
    local real dd
    call GroupEnumUnitsInRange(NZ_Enum, x, y, @W_JUMP@, null)
    loop
        set u = FirstOfGroup(NZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Enum, u)
        if NZ_Ok(u, p) and not IsUnitInGroup(u, hit) and IsUnitVisible(u, p) then
            set dd = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if dd < bd then
                set bd = dd
                set best = u
            endif
        endif
    endloop
    set bj_lastCreatedUnit = best
    set best = null
    return bj_lastCreatedUnit
endfunction

// moves NZ_PF[i] from (PX, PY) toward its target unit NZ_PV[i]; true when it arrived
function NZ_Fly takes integer i, real step returns boolean
    local unit v = NZ_PV[i]
    local real dx = GetUnitX(v) - NZ_PX[i]
    local real dy = GetUnitY(v) - NZ_PY[i]
    local real d = SquareRoot(dx * dx + dy * dy)
    set v = null
    if d <= step then
        set NZ_PX[i] = NZ_PX[i] + dx
        set NZ_PY[i] = NZ_PY[i] + dy
        call BlzSetSpecialEffectPosition(NZ_PF[i], NZ_PX[i], NZ_PY[i], NZ_Z(NZ_PX[i], NZ_PY[i]) + 70.0)
        return true
    endif
    set NZ_PX[i] = NZ_PX[i] + dx / d * step
    set NZ_PY[i] = NZ_PY[i] + dy / d * step
    call BlzSetSpecialEffectPosition(NZ_PF[i], NZ_PX[i], NZ_PY[i], NZ_Z(NZ_PX[i], NZ_PY[i]) + 70.0)
    call BlzSetSpecialEffectYaw(NZ_PF[i], Atan2(dy, dx))
    return false
endfunction

function NZ_Fast takes nothing returns nothing
    local integer i = 0
    local integer k
    local boolean done
    local real f
    local real x
    local real y
    local unit u
    local unit v
    loop
        exitwhen i >= NZ_N
        set k = NZ_PK[i]
        set NZ_PT[i] = NZ_PT[i] + 0.03
        set done = false
        set u = NZ_PU[i]
        if k == 1 then
            if GetWidgetLife(u) <= 0.405 or GetUnitTypeId(u) == 0 then
                call SetUnitFlyHeight(u, 0.0, 0.0)
                set done = true
            else
                set f = RMinBJ(1.0, NZ_PT[i] / NZ_PD[i])
                set x = NZ_PSX[i] + (NZ_PX[i] - NZ_PSX[i]) * f
                set y = NZ_PSY[i] + (NZ_PY[i] - NZ_PSY[i]) * f
                call SetUnitX(u, x)
                call SetUnitY(u, y)
                call SetUnitFlyHeight(u, 1400.0 * f * (1.0 - f) * RMinBJ(1.0, NZ_PD[i] / 0.5), 0.0)
                if f >= 1.0 then
                    call SetUnitFlyHeight(u, 0.0, 0.0)
                    call SetUnitPosition(u, x, y)
                    call SetUnitAnimation(u, "spell slam")
                    call QueueUnitAnimation(u, "stand ready")
                    call NZ_Slam(u, GetUnitX(u), GetUnitY(u), NZ_PL[i])
                    set done = true
                endif
            endif
        elseif k == 2 then
            set v = NZ_PV[i]
            if GetUnitTypeId(v) == 0 or GetWidgetLife(v) <= 0.405 or NZ_PT[i] > 6.0 then
                set done = true
            elseif NZ_Fly(i, 36.0) then
                call GroupAddUnit(NZ_PG[i], v)
                call NZ_Dmg(u, v, NZ_PM[i] * (NZ_WAxe[NZ_PL[i]] + SS_Bonus(u, 1.0)), false)
                if NZ_PM[i] >= 1.0 then
                    call NZ_Stun(GetOwningPlayer(u), v, 3 + NZ_PL[i])
                else
                    call NZ_Stun(GetOwningPlayer(u), v, 7)
                endif
                call DestroyEffect(AddSpecialEffectTarget("@SMASH@", v, "chest"))
                call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
                set v = null
                if NZ_PN[i] > 0 then
                    set v = NZ_Next(GetOwningPlayer(u), NZ_PX[i], NZ_PY[i], NZ_PG[i])
                endif
                if v == null then
                    set done = true
                else
                    set NZ_PN[i] = NZ_PN[i] - 1
                    set NZ_PV[i] = v
                    set NZ_PM[i] = 0.5
                    set NZ_PT[i] = 0.0
                endif
            endif
            if done then
                call DestroyEffect(NZ_PF[i])
                call DestroyGroup(NZ_PG[i])
            endif
        elseif k == 3 then
            set v = NZ_PV[i]
            if GetUnitTypeId(v) == 0 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(u) <= 0.405 or NZ_PT[i] > 6.0 then
                set done = true
            elseif NZ_Fly(i, 30.0) then
                call NZ_Dmg(u, v, NZ_TThrow[NZ_PL[i]], false)
                call NZ_Stun(GetOwningPlayer(u), v, 12)
                call DestroyEffect(AddSpecialEffectTarget("@LIGHTNING@", v, "chest"))
                set done = true
            endif
            if done then
                call DestroyEffect(NZ_PF[i])
            endif
        elseif k == 4 then
            if NZ_PT[i] >= NZ_PD[i] then
                call DestroyLightning(NZ_PB[i])
                set done = true
            endif
        else
            set done = true
        endif
        if done then
            call NZ_Del(i)
        else
            set i = i + 1
        endif
    endloop
    set u = null
    set v = null
endfunction

//---------------------------------------------------------------- the spells
function NZ_CastQ takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real tx = GetSpellTargetX()
    local real ty = GetSpellTargetY()
    local real d = SquareRoot((tx - GetUnitX(c)) * (tx - GetUnitX(c)) + (ty - GetUnitY(c)) * (ty - GetUnitY(c)))
    local integer i = NZ_New(1, c, null, GetUnitX(c), GetUnitY(c), RMaxBJ(0.35, d / 1400.0))
    if i >= 0 then
        set NZ_PX[i] = tx
        set NZ_PY[i] = ty
        set NZ_PL[i] = GetUnitAbilityLevel(c, '@Q@')
        call UnitAddAbility(c, 'Amrf')
        call UnitRemoveAbility(c, 'Amrf')
        call SetUnitAnimation(c, "attack slam")
    endif
    set c = null
endfunction

function NZ_CastW takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local string m = "@AXE@"
    local integer i
    if GetUnitTypeId(c) == '@ALT@' then
        set m = "@AXEDL@"
    endif
    set i = NZ_New(2, c, AddSpecialEffect(m, GetUnitX(c), GetUnitY(c)), GetUnitX(c), GetUnitY(c), 6.0)
    if i >= 0 then
        set NZ_PV[i] = GetSpellTargetUnit()
        set NZ_PL[i] = GetUnitAbilityLevel(c, '@W@')
        set NZ_PN[i] = NZ_WBounce[NZ_PL[i]]
        set NZ_PG[i] = CreateGroup()
        call BlzSetSpecialEffectScale(NZ_PF[i], 1.2)
    endif
    set c = null
endfunction

function NZ_CastR takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local real dmg = @R_DMG@ + SS_Bonus(c, 2.0)
    local unit u
    call NZ_Fx("@ROAR@", x, y, 2.0, 255, 120, 90)
    call NZ_Fx("@STOMP@", x, y, 2.0, 255, 160, 120)
    call GroupEnumUnitsInRange(NZ_Enum, x, y, @R_RAD@, null)
    loop
        set u = FirstOfGroup(NZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Enum, u)
        if NZ_Ok(u, p) then
            call NZ_Dmg(c, u, dmg, false)
            call NZ_Stun(p, u, 11)
        endif
    endloop
    // Nazgrim: full Rage that does not fade
    call SaveInteger(NZ_HT, GetHandleId(c), 2, @R_HALF@)
    call NZ_AddRage(c, 99)
    call DestroyEffect(AddSpecialEffectTarget("@LUSTFX@", c, "hand right"))
    call DestroyEffect(AddSpecialEffectTarget("@LUSTFX@", c, "hand left"))
    // his orc army nearby: full Rage and bloodlust
    call GroupEnumUnitsInRange(NZ_Enum, x, y, @R_ARMY@, null)
    loop
        set u = FirstOfGroup(NZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Enum, u)
        if u != c and GetOwningPlayer(u) == p and IsUnitRace(u, RACE_ORC) and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call NZ_AddRage(u, 99)
            call IssueTargetOrder(NZ_Dummy(p, GetUnitX(u), GetUnitY(u), '@LUST@', 1), "bloodlust", u)
        endif
    endloop
    set c = null
endfunction

function NZ_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == '@Q@' then
        call NZ_CastQ()
    elseif id == '@W@' then
        call NZ_CastW()
    elseif id == '@R@' then
        call NZ_CastR()
    endif
endfunction

//---------------------------------------------------------------- the Marks of the Kor'kron
// attribute bonus as a tracked delta on the hero's base stats (like azshara AZ_Stats)
function NZ_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(NZ_HT, id, 40)
    local integer da = a - LoadInteger(NZ_HT, id, 41)
    local integer dn = n - LoadInteger(NZ_HT, id, 42)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(NZ_HT, id, 40, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(NZ_HT, id, 41, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(NZ_HT, id, 42, n)
    endif
endfunction

function NZ_Bearer takes unit u returns boolean
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real arm = 0.0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, NZ_IId[i]) and pid <= 11 then
            set any = true
            set arm = arm + NZ_IArm[i] * food
            set st = st + NZ_IStr[i] * food
            set al = al + NZ_IAll[i] * food
            set NZ_WAs[pid] = IMaxBJ(NZ_WAs[pid], NZ_IAs[i])
            set NZ_WDmg[pid] = RMaxBJ(NZ_WDmg[pid], NZ_IDmg[i])
            set NZ_WSteal[pid] = RMaxBJ(NZ_WSteal[pid], NZ_ISteal[i])
            set NZ_WCap[pid] = IMaxBJ(NZ_WCap[pid], NZ_ICap[i])
        endif
        set i = i + 1
    endloop
    call NZ_SetArmor(u, '@BEARARM@', 43, R2I(arm))
    call NZ_Stats(u, R2I(st + al), R2I(al), R2I(al))
    return any
endfunction

// the attack speed of the best Mark on the player's orc units (not heroes)
function NZ_Sweep takes integer pid returns nothing
    local unit u
    call GroupEnumUnitsOfPlayer(NZ_Enum, Player(pid), null)
    loop
        set u = FirstOfGroup(NZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Enum, u)
        if IsUnitRace(u, RACE_ORC) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call NZ_Fix(u, '@ITEMAS@', NZ_WAs[pid])
        endif
    endloop
endfunction

//---------------------------------------------------------------- the trial of Thrall
function NZ_Wolves takes unit e, unit h, integer t returns nothing
    local integer n = 0
    local unit w
    local real a
    if NZ_TWHp[t] <= 0 then
        return
    endif
    loop
        exitwhen n >= 2
        set a = GetUnitFacing(e) * bj_DEGTORAD + (n * 2 - 1) * 1.2
        set w = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@WOLF@', GetUnitX(e) + 150.0 * Cos(a), GetUnitY(e) + 150.0 * Sin(a), GetUnitFacing(e))
        call BlzSetUnitMaxHP(w, NZ_TWHp[t])
        call SetUnitState(w, UNIT_STATE_LIFE, I2R(NZ_TWHp[t]))
        call BlzSetUnitBaseDamage(w, NZ_TWDmg[t], 0)
        call UnitApplyTimedLife(w, 'BTLF', 40.0)
        call RemoveGuardPosition(w)
        call DestroyEffect(AddSpecialEffectTarget("@SPIRIT@", w, "origin"))
        call IssueTargetOrder(w, "attack", h)
        set n = n + 1
    endloop
    set w = null
endfunction

function NZ_Start takes unit h, boolean again returns nothing
    local player p = GetOwningPlayer(h)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer t = 0
    local integer i = 0
    local integer k = GetHandleId(h)
    local unit e
    loop
        exitwhen i >= @NT@
        if food >= NZ_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, NZ_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(NZ_THp[t]))
    call BlzSetUnitBaseDamage(e, NZ_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, NZ_TDmax[t] - NZ_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, NZ_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(NZ_TArm[t]))
    call SaveUnitHandle(NZ_HT, GetHandleId(e), 50, h)
    call SaveInteger(NZ_HT, GetHandleId(e), 51, t)
    call TriggerRegisterUnitEvent(NZ_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(NZ_HT, k, 20, 1)
    call SaveUnitHandle(NZ_HT, k, 21, e)
    call SaveInteger(NZ_HT, k, 23, 0)
    call SaveInteger(NZ_HT, k, 24, 0)
    call SaveInteger(NZ_HT, k, 25, 2)
    call SaveInteger(NZ_HT, k, 26, t)
    call NZ_Fx("@SPIRIT@", x, y, 1.5, 120, 180, 255)
    call NZ_Fx("@STOMP@", x, y, 1.0, 120, 180, 255)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    call NZ_Wolves(e, h, t)
    call Msg("|cff60a0ffThrall|r comes to test " + GetPlayerName(p) + "'s General Nazgrim (" + I2S(food) + " food).")
    if again then
        call SaveInteger(NZ_HT, k, 26, -1)
        call NZ_SayT(e, "@L_RETURN@")
    else
        call NZ_SayT(e, NZ_LIn[t])
    endif
    set e = null
endfunction

function NZ_BossGone takes unit e returns nothing
    local integer k = GetHandleId(e)
    if LoadEffectHandle(NZ_HT, k, 53) != null then
        call DestroyEffect(LoadEffectHandle(NZ_HT, k, 53))
    endif
    call FlushChildHashtable(NZ_HT, k)
endfunction

function NZ_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(NZ_HT, GetHandleId(h), 21)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call NZ_SayT(e, "@L_WITHDRAW@")
            call NZ_Fx("@SPIRIT@", GetUnitX(e), GetUnitY(e), 1.5, 120, 180, 255)
            call NZ_BossGone(e)
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(NZ_HT, GetHandleId(h), 21)
    endif
    call SaveInteger(NZ_HT, GetHandleId(h), 20, 3)
    set e = null
endfunction

function NZ_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(NZ_HT, k, 20, 4)
    call SaveInteger(NZ_HT, k, 22, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call NZ_Fx("@ANIMATE@", GetUnitX(h), GetUnitY(h), 2.0, 140, 210, 255)
    call NZ_Fx("@NOVA@", GetUnitX(h), GetUnitY(h), 1.6, 140, 210, 255)
    call DestroyEffect(AddSpecialEffectTarget("@DEATHPACT@", h, "origin"))
    call NZ_SayN(h, "@L_ASCEND@")
endfunction

function NZ_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(NZ_HT, k, 50)
    local integer t = LoadInteger(NZ_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call NZ_BossGone(e)
    call CreateItem(NZ_IId[t], x, y)
    call NZ_Fx("@SPIRIT@", x, y, 1.5, 120, 180, 255)
    call PingMinimap(x, y, 4.0)
    call NZ_SayT(e, NZ_LOut[t])
    call Msg("Thrall leaves the |cffff6040" + NZ_IName[t] + "|r behind.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(NZ_HT, GetHandleId(h), 21)
        if GetWidgetLife(h) > 0.405 then
            call NZ_Ceremony(h)
        else
            call SaveInteger(NZ_HT, GetHandleId(h), 20, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// Chain Lightning from Thrall: Nazgrim, then 3 more enemies near him, 75% each time
function NZ_Chain takes unit e, unit h, integer t returns nothing
    local unit a = e
    local unit b = h
    local real dmg = NZ_TChain[t]
    local integer n = 0
    local integer i
    local player p = Player(PLAYER_NEUTRAL_AGGRESSIVE)
    call GroupClear(NZ_Hit)
    loop
        exitwhen b == null or n >= 4
        set i = NZ_New(4, null, null, 0.0, 0.0, 0.35)
        if i >= 0 then
            set NZ_PB[i] = AddLightningEx("CLPB", true, GetUnitX(a), GetUnitY(a), NZ_Z(GetUnitX(a), GetUnitY(a)) + 80.0, GetUnitX(b), GetUnitY(b), NZ_Z(GetUnitX(b), GetUnitY(b)) + 60.0)
        endif
        call DestroyEffect(AddSpecialEffectTarget("@LIGHTNING@", b, "chest"))
        call NZ_Dmg(e, b, dmg, true)
        call GroupAddUnit(NZ_Hit, b)
        set dmg = dmg * 0.75
        set n = n + 1
        set a = b
        set b = NZ_Next(p, GetUnitX(a), GetUnitY(a), NZ_Hit)
    endloop
    call GroupClear(NZ_Hit)
    set a = null
    set b = null
endfunction

// one second of the fight: Dra'gora Throw, Chain Lightning, Thunder Stomp, Feral Spirit, bloodlust, the lines
function NZ_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer ke = GetHandleId(e)
    local integer t = LoadInteger(NZ_HT, ke, 51)
    local integer s = LoadInteger(NZ_HT, k, 23) + 1
    local integer said = LoadInteger(NZ_HT, k, 24)
    local integer n
    local integer i
    local real pct = GetWidgetLife(e) / GetUnitState(e, UNIT_STATE_MAX_LIFE)
    local unit u
    call SaveInteger(NZ_HT, k, 23, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    set n = LoadInteger(NZ_HT, k, 25)
    if n > 0 then
        set n = n - 1
        call SaveInteger(NZ_HT, k, 25, n)
        if n == 0 then
            if LoadInteger(NZ_HT, k, 26) < 0 then
                call NZ_SayN(h, "@L_NRETURN@")
            else
                call NZ_SayN(h, NZ_LRe[LoadInteger(NZ_HT, k, 26)])
            endif
        endif
    endif
    if pct <= 0.75 and ModuloInteger(said, 2) == 0 then
        set said = said + 1
        call NZ_SayT(e, "@L_T75@")
    endif
    if pct <= 0.50 and ModuloInteger(said / 2, 2) == 0 then
        set said = said + 2
        call NZ_SayT(e, "@L_T50@")
        call NZ_SayN(h, "@L_N50@")
        // bloodlust and a second pair of wolves
        call BlzSetUnitAttackCooldown(e, NZ_TCd[t] / 1.4, 0)
        call SetUnitScale(e, 1.35, 1.35, 1.35)
        call SaveEffectHandle(NZ_HT, ke, 53, AddSpecialEffectTarget("@LUSTFX@", e, "hand right"))
        call NZ_Wolves(e, h, t)
    endif
    if pct <= 0.25 and ModuloInteger(said / 4, 2) == 0 then
        set said = said + 4
        call NZ_SayT(e, "@L_T25@")
    endif
    call SaveInteger(NZ_HT, k, 24, said)
    // Dra'gora Throw: every 10 s
    if ModuloInteger(s, 10) == 4 and IsUnitInRange(e, h, 1000.0) then
        call SetUnitAnimation(e, "spell throw")
        call QueueUnitAnimation(e, "stand ready")
        call NZ_Float(e, "@L_THROW@", 96, 160, 255)
        set i = NZ_New(3, e, AddSpecialEffect("@DRAGORA@", GetUnitX(e), GetUnitY(e)), GetUnitX(e), GetUnitY(e), 6.0)
        if i >= 0 then
            set NZ_PV[i] = h
            set NZ_PL[i] = t
        endif
    endif
    // Chain Lightning: every 8 s
    if ModuloInteger(s, 8) == 2 and IsUnitInRange(e, h, 900.0) then
        call SetUnitAnimation(e, "spell")
        call QueueUnitAnimation(e, "stand ready")
        call NZ_Chain(e, h, t)
    endif
    // Thunder Stomp: every 12 s from tier V
    if NZ_TStomp[t] > 0.0 and ModuloInteger(s, 12) == 7 then
        call SetUnitAnimation(e, "spell slam")
        call QueueUnitAnimation(e, "stand ready")
        call NZ_Fx("@STOMP@", GetUnitX(e), GetUnitY(e), 1.6, 120, 180, 255)
        call NZ_Fx("@CLAP@", GetUnitX(e), GetUnitY(e), 1.2, 120, 180, 255)
        call GroupEnumUnitsInRange(NZ_Enum, GetUnitX(e), GetUnitY(e), 350.0, null)
        loop
            set u = FirstOfGroup(NZ_Enum)
            exitwhen u == null
            call GroupRemoveUnit(NZ_Enum, u)
            if NZ_Ok(u, Player(PLAYER_NEUTRAL_AGGRESSIVE)) then
                call NZ_Dmg(e, u, NZ_TStomp[t], false)
                call NZ_Stun(Player(PLAYER_NEUTRAL_AGGRESSIVE), u, 13)
            endif
        endloop
    endif
    set u = null
endfunction

function NZ_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(NZ_HT, k, 20)
    local integer pid = GetPlayerId(GetOwningPlayer(h))
    local unit e
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set NZ_Lead[pid] = true
            if GetUnitTypeId(h) == '@ALT@' then
                set NZ_Dl[pid] = true
            endif
        endif
        if st == 1 then
            set e = LoadUnitHandle(NZ_HT, k, 21)
            if e != null and GetWidgetLife(e) > 0.405 then
                call NZ_Fight(h, e)
            endif
        elseif st == 4 then
            call SaveInteger(NZ_HT, k, 22, LoadInteger(NZ_HT, k, 22) - 1)
            if LoadInteger(NZ_HT, k, 22) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(NZ_HT, k, 20, 2)
                call Msg("|cffff6040General Nazgrim|r (" + GetPlayerName(GetOwningPlayer(h)) + ") rises as |cff80c0ffDeathlord of the Ebon Blade.|r")
            endif
        elseif st == 5 then
            call NZ_Ceremony(h)
        elseif st == 2 then
            // the morph to the Deathlord form (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(NZ_HT, k, 27) then
                call SaveBoolean(NZ_HT, k, 27, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
                call NZ_Fx("@ANIMATE@", GetUnitX(h), GetUnitY(h), 1.5, 140, 210, 255)
                call NZ_SetRage(h, LoadInteger(NZ_HT, k, 0))
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 then
            call NZ_Start(h, st == 3)
        endif
    elseif st == 1 then
        call NZ_Withdraw(h)
    endif
    set e = null
endfunction

//---------------------------------------------------------------- one second
function NZ_Track takes unit u returns nothing
    if NZ_IsNz(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, NZ_Heroes) then
        call GroupAddUnit(NZ_Heroes, u)
    endif
endfunction

function NZ_OnEnter takes nothing returns nothing
    call NZ_Track(GetTriggerUnit())
endfunction

function NZ_OnSold takes nothing returns nothing
    call NZ_Track(GetSoldUnit())
endfunction

function NZ_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == NZ_IId[i] and not IsUnitInGroup(GetTriggerUnit(), NZ_Bear) then
            call GroupAddUnit(NZ_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

function NZ_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if not IsUnitType(u, UNIT_TYPE_HERO) and HaveSavedInteger(NZ_HT, GetHandleId(u), 0) then
        call FlushChildHashtable(NZ_HT, GetHandleId(u))
    endif
    set u = null
endfunction

function NZ_Tick takes nothing returns nothing
    local unit u
    local integer i = 0
    local boolean on
    call NZ_Purge(NZ_Heroes)
    call NZ_Purge(NZ_Bear)
    loop
        exitwhen i > 11
        set NZ_Lead[i] = false
        set NZ_Dl[i] = false
        set NZ_WAs[i] = 0
        set NZ_WDmg[i] = 0.0
        set NZ_WSteal[i] = 0.0
        set NZ_WCap[i] = 0
        set i = i + 1
    endloop
    call GroupClear(NZ_Keep)
    loop
        set u = FirstOfGroup(NZ_Heroes)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Heroes, u)
        if GetUnitTypeId(u) != 0 then
            call GroupAddUnit(NZ_Keep, u)
            call NZ_Hero(u)
        endif
    endloop
    call NZ_Back(NZ_Keep, NZ_Heroes)
    loop
        set u = FirstOfGroup(NZ_Bear)
        exitwhen u == null
        call GroupRemoveUnit(NZ_Bear, u)
        if GetUnitTypeId(u) != 0 then
            if NZ_Bearer(u) then
                call GroupAddUnit(NZ_Keep, u)
            endif
        endif
    endloop
    call NZ_Back(NZ_Keep, NZ_Bear)
    set i = 0
    loop
        exitwhen i > 11
        set on = NZ_WAs[i] > 0
        if on or NZ_WOn[i] then
            call NZ_Sweep(i)
        endif
        set NZ_WOn[i] = on
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set NZ_TestP first
function NZ_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == NZ_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if NZ_TestMode == 1 and LoadInteger(NZ_HT, k, 20) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call NZ_Start(h, false)
        elseif NZ_TestMode == 2 then
            if LoadInteger(NZ_HT, k, 20) == 1 then
                call NZ_Withdraw(h)
            endif
            call NZ_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function NZ_TestTrial takes nothing returns nothing
    set NZ_TestMode = 1
    call ForGroup(NZ_Heroes, function NZ_TestEach)
endfunction

function NZ_TestAscend takes nothing returns nothing
    set NZ_TestMode = 2
    call ForGroup(NZ_Heroes, function NZ_TestEach)
endfunction

function NZ_Init takes nothing returns nothing
    local trigger t
    set NZ_HT = InitHashtable()
    set NZ_Heroes = CreateGroup()
    set NZ_Bear = CreateGroup()
    set NZ_Keep = CreateGroup()
    set NZ_Keep2 = CreateGroup()
    set NZ_Rg = CreateGroup()
    set NZ_Enum = CreateGroup()
    set NZ_Hit = CreateGroup()
    set NZ_Swap = CreateGroup()
    set NZ_Loc = Location(0.0, 0.0)
    call NZ_Data()
    set NZ_TrgDie = CreateTrigger()
    call TriggerAddAction(NZ_TrgDie, function NZ_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function NZ_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function NZ_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function NZ_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function NZ_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function NZ_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function NZ_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function NZ_Tick)
    call TimerStart(CreateTimer(), 0.5, true, function NZ_Half)
    call TimerStart(CreateTimer(), 0.03, true, function NZ_Fast)
    set t = null
endfunction

'''

GLOBALS = '''    // ---- General Nazgrim (nazgrim.py)
    hashtable NZ_HT = null
    group NZ_Heroes = null
    group NZ_Bear = null
    group NZ_Keep = null
    group NZ_Keep2 = null
    group NZ_Rg = null
    group NZ_Enum = null
    group NZ_Hit = null
    group NZ_Swap = null
    group NZ_Dst = null
    location NZ_Loc = null
    trigger NZ_TrgDie = null
    boolean NZ_Busy = false
    player NZ_TestP = null
    integer NZ_TestMode = 0
    integer NZ_N = 0
    integer array NZ_PK
    unit array NZ_PU
    unit array NZ_PV
    effect array NZ_PF
    real array NZ_PX
    real array NZ_PY
    real array NZ_PSX
    real array NZ_PSY
    real array NZ_PT
    real array NZ_PD
    real array NZ_PM
    integer array NZ_PL
    integer array NZ_PN
    group array NZ_PG
    lightning array NZ_PB
    boolean array NZ_Lead
    boolean array NZ_Dl
    boolean array NZ_WOn
    integer array NZ_WAs
    real array NZ_WDmg
    real array NZ_WSteal
    integer array NZ_WCap
    integer array NZ_TFood
    integer array NZ_THp
    integer array NZ_TDmin
    integer array NZ_TDmax
    real array NZ_TCd
    integer array NZ_TArm
    real array NZ_TThrow
    real array NZ_TChain
    real array NZ_TStomp
    integer array NZ_TWHp
    integer array NZ_TWDmg
    string array NZ_LIn
    string array NZ_LRe
    string array NZ_LOut
    integer array NZ_IId
    string array NZ_IName
    real array NZ_IArm
    real array NZ_IStr
    real array NZ_IAll
    integer array NZ_IAs
    real array NZ_IDmg
    real array NZ_ISteal
    integer array NZ_ICap
    real array NZ_QDmg
    real array NZ_WAxe
    integer array NZ_WBounce
    integer array NZ_EEvery
    real array NZ_EDmg
'''


def jass():
    s = trialrerun.patch(JASS, **RR).replace('@DATA@', _data())
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 60]
    return s
