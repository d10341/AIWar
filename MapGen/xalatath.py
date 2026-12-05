"""Xal'atath, Harbinger of the Void (H0XA, Hall of the Void) - rebuilt 2026-12-05 (user: 'switch Xal'atath to this skill
set (the Harbinger of the Void icon pack), a bit stronger to balance her with the heroes made or reworked lately', and
'if the level 10 trial fails she becomes Forsaken Xal'atath, turned to support chaos magic').  Replaces her old kit
in ddheroes.py (Shadow Crossing, Summon Voidwalkers, Void Blades, Black Magic) and voidflame.py (the old Voidflame set).

Three forms (one hero; H0XA <-> H0XB is a toggle after the trial is won, H0XA -> H0XC is permanent):
  H0XA  Xal'atath, Harbinger of the Void       start
  H0XB  Xal'atath, the Voidflame               won the trial (Voidflame Ember): D switches between H0XA and H0XB
  H0XC  Forsaken Xal'atath                     lost the trial: support chaos magic, for good
INT hero (STR 20 +2.5 / AGI 14 +1.4 / INT 24 +3.2), ranged, armor 3.

Learning (fixed 2026-12-05 after the user's test: 'Forsaken Xal'atath has no spells, a point went into the old skill
set, and Forsaken is too weak - she must stay a strong support with a support innate'):
  Void / Voidflame share four hidden learnable slots (A0X1-A0X4, button 0,-11) whose learn tooltips describe both
  forms; a trigger gives her the spells of her current form at the slot levels the moment the form changes (0.03 s
  check) and REMOVES the other form's spells.  No SetPlayerAbilityAvailable any more: hiding by player was the weak
  point.  A spell that was still cooling down when it left comes back greyed (BlzUnitDisableAbility) until its time
  is up (1.31 cannot restart a cooldown).
  Forsaken (H0XC) has the Chaos spells A0XD-A0XG as her OWN hero skills (uhab), so her learn menu shows them.
  Second test (same day): learned Forsaken skills still did not show after the morph, so there is NO morph to
  Forsaken any more: XL_FsSwap creates a new H0XC in her place (level, XP, attributes, items, life/mana share,
  selection, XL_HT / LV_HT data) and buys back the levels she had in the slots (SelectHeroSkill).  A0XK (the old
  morph) is unused.  Each form's innate (and Forsaken's armor) is in the unit type's 'uabi'.

  Innate     Void / Voidflame - Dark Heart Ritual: +2 INT for good per enemy hero that dies within 1000 (max +30);
             her spells heal her for 10% of their damage.
             Forsaken - Forsaken Heart: allies within 900 regenerate 3 + 0.1 x INT life per second; Undying Pact (60 s):
             the first allied hero within 900 that would die keeps 1 life, heals 25% and ignores damage for 1.5 s;
             20% of her spell damage heals the most hurt allied hero within 700; the same INT gain; +8 STR, +4 armor.
  Void       Q Void Volley (cone), W Silence of the Lamb (area silence, +15% spell damage), E Shadow Mark (attacks
             mark, spells detonate), R Void Convergence (pull, implode, stun)
  Voidflame  Q Void Eruption (delayed blast + burn), W Void Step (blink, both ends explode), E Void Summoner
             (voidwalkers that burn), R Harbinger's Consumption (3 s drain of max life)
  Forsaken   Q Chaos Volley (cone: chaos damage to enemies, heals allies), W Sigil of the Lamb (ally shield + half
             shields on allied heroes near it, cleanse, silencing burst), E Chaos Mark (her spells and attacks mark:
             +% damage from her whole side, allied attackers heal), R Chaos Convergence (10 s field: allies heal,
             attack faster and take less damage, enemies take chaos damage and slow)
  Chaos damage = ATTACK_TYPE_CHAOS + DAMAGE_TYPE_UNIVERSAL (hits magic immune units, full damage on every armor type).
  Level 10: The Void's Judgement - 5 s warning, then 10 void creatures hunt her.  All dead: the Voidflame Ember (+4
  all stats, splash + burn; unlocks D).  She dies first, or 150 s pass (6 Greater + 4 Elder Voidwalkers, 2.5 x hp, 2 x damage): they vanish and she becomes Forsaken.

Assets (the user's downloads, read as data only, vendored to _aiw_src/assets/xalatath): Xal'atath (HotS) and
Xal'atath-Voidflame (HotS) - Missing Shadowsong, Blizzard Entertainment, YC_Lianyi / ONI; Forsaken Xal'atath -
Missing Shadowsong, Changshafendou, textures by ONI; icons 'Xalatath - The Harbinger of the Void' - Dartz / Blizzard.
"""
import os

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
IMP = 'war3mapImported' + B1

HERO, ALT, FORSAKEN = 'H0XA', 'H0XB', 'H0XC'
VW1, VW2 = 'n0X1', 'n0X2'
SLOTS = ['A0X1', 'A0X2', 'A0X3', 'A0X4']                  # learnable, hidden
VOID = ['A0X5', 'A0X6', 'A0X7', 'A0X8']
FLAME = ['A0X9', 'A0XA', 'A0XB', 'A0XC']
CHAOS = ['A0XD', 'A0XE', 'A0XF', 'A0XG']
INNATE = ['A0XH', 'A0XI', 'A0XJ']                         # per form
FMORPH, STUN, SLOW, SILENCE, FRENZY, ARMOR = 'A0XK', 'A0XL', 'A0XM', 'A0XN', 'A0XO', 'A0XP'
VMORPH = 'A2V0'                                           # Voidflame Ascension (the old id)
B_SLOW, B_FRENZY = 'B0X1', 'B0X2'
EMBER = 'I0VF'                                            # objects.py (and its splash A2V5 in abilities.py)
DUMMY = 'h0I0'                                            # heroes7's instant dummy
# 2026-12-05 user: harder (her Void Step crosses the whole map now): 6 Greater + 4 Elder Voidwalkers (was 6 Voidwalkers,
# 3 Greater, 1 Elder) with 2.5 x hit points and 2 x damage, 150 s (was 180)
SIEGE = ['nvdg'] * 6 + ['nvde'] * 4
SIEGE_HP, SIEGE_DMG = 2.5, 2.0

MODEL = IMP + 'XalatathHotS.mdx'
MODEL_VF = IMP + 'XalatathVoidflame.mdx'
MODEL_FS = IMP + 'XalatathForsaken.mdx'
TEX_FS = IMP + 'XalatathForsaken.tga'
ICON = P + 'BTNXalatath.blp'

# ---------------------------------------------------------------------------------------------- numbers
INT_GAIN, INT_MAX, INT_R = 2, 30, 1000.0
VAMP, VAMP_FS, VAMP_FS_R = 0.10, 0.20, 700.0
Q_V, Q_V_K, Q_RANGE, Q_SLOW_T = (110, 200, 290), 1.0, 800.0, 2.0
W_V, W_V_K, W_V_R, W_V_RANGE, W_SIL, W_AMP = (100, 180, 260), 0.8, 300.0, 750.0, (2.0, 2.5, 3.0), 0.15
E_V_AMP, E_V_DET, E_V_K, MARK_T = (0.08, 0.12, 0.16), (40, 70, 100), 0.4, 6.0
R_V, R_V_K, R_V_R, R_V_PULL = 400, 2.0, 450.0, 1.5
Q_F, Q_F_K, Q_F_R, Q_F_DELAY, Q_F_BURN, BURN_T = (130, 230, 330), 1.1, 250.0, 0.6, (15, 25, 35), 3.0
W_F, W_F_K, W_F_RANGE, W_F_R, W_F_DELAY = (80, 150, 220), 0.6, 650.0, 250.0, 1.0
W_F_MAX = 99999.0                        # 2026-12-05 user: Void Step reaches anywhere on the map (no limit)
E_F_N, E_F_TYPE, E_F_LIFE, E_F_HP, E_F_DMG, E_F_BURN = (2, 2, 3), (VW1, VW2, VW2), 40.0, 8.0, 0.4, (10, 15, 20)
R_F_PCT, R_F_PCT_H, R_F_K, R_F_TIME, R_F_RANGE, R_F_REFUND = 0.12, 0.08, 0.6, 3.0, 600.0, 0.30
# Forsaken: a strong support (2026-12-05 second pass, the first one was too weak)
Q_X, Q_X_HEAL, Q_X_K, Q_X_MANA, Q_X_CD = (100, 190, 280), (100, 180, 260), 1.0, [85, 95, 105], 7
W_X, W_X_K, W_X_TIME, W_X_BURST, W_X_R = (150, 275, 400), 1.5, 8.0, 0.5, 300.0
W_X_SPLASH, W_X_SPLASH_R = 0.5, 400.0
E_X_AMP, E_X_STEAL = (0.10, 0.14, 0.18), (0.10, 0.15, 0.20)
R_X_R, R_X_TIME, R_X_HEAL, R_X_K, R_X_DMG, R_X_DK = 600.0, 10, 0.04, 0.5, 50, 0.5
R_X_AS, R_X_DR = 0.30, 0.15
AURA_R, AURA_REGEN, AURA_K = 900.0, 3.0, 0.1
PACT_R, PACT_CD, PACT_HEAL, PACT_T = 900.0, 60.0, 0.25, 1.5
WARN, TIMEOUT, FS_STR, FS_ARMOR = 5, 150, 8, 4

INT_LINE = '|n|n|cff9f80ffGrows with Intelligence.|r'
CHAOS_LINE = '|n|cff80e0ffChaos damage: hits magic immune units and every armor type in full.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'
ALLY_TARGET = 'air,ground,friend,self,vulnerable,invulnerable,organic,mechanical,hero,nonhero'


def _icon(spell, n):
    return P + 'BTN%s%d.blp' % (spell, n)


def _pas(spell, n):
    return P + 'PAS%s%d.blp' % (spell, n)


# (id, x, hotkey, name, art, levels, mana, cooldown, tips, ANcl/other fields, base)
def _lv(x, k):
    return x[k] if isinstance(x, (tuple, list)) else x


VOID_SPELLS = [
    (VOID[0], 0, 'Q', 'Void Volley', _icon('VoidVolley', 1), 3, [90, 100, 110], [8] * 3,
     ['Xal\'atath looses a volley of void bolts in a cone of %d: %d + 1 x INT damage to every enemy in it, slowed by '
      '25%% for %d seconds.%s|n|n|cffffcc00Cooldown:|r 8 seconds.' % (Q_RANGE, Q_V[k], Q_SLOW_T, INT_LINE)
      for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl6': 'carrionswarm', 'aran': Q_RANGE, 'aani': 'spell'}, 'ANcl'),
    (VOID[1], 1, 'W', 'Silence of the Lamb', _icon('SilenceOfTheLamb', 1), 3, [110, 120, 130], [14, 13, 12],
     ['A sigil of silence: enemies within %d take %d + 0.8 x INT damage and are silenced for %.4g seconds; while '
      'silenced they take %d%% more damage from her spells.%s|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (W_V_R, W_V[k], W_SIL[k], W_AMP * 100, INT_LINE, (14, 13, 12)[k]) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl6': 'silence', 'aare': W_V_R, 'aran': W_V_RANGE, 'aani': 'spell'}, 'ANcl'),
    (VOID[2], 2, 'E', 'Shadow Mark', _pas('ShadowMark', 1), 3, None, None,
     ['Her attacks mark the target for %d seconds: it takes %d%% more damage from her and her summons. Her next spell '
      'that hits it detonates the mark for %d + 0.4 x INT more damage.%s'
      % (MARK_T, E_V_AMP[k] * 100, E_V_DET[k], INT_LINE) for k in range(3)], {'Eev1': 0.0}, 'ACev'),
    (VOID[3], 3, 'R', 'Void Convergence', _icon('VoidConvergence', 1), 1, [200], [110],
     ['The Void collapses on the target point: enemies within %d are dragged to its heart for %.4g seconds, then it '
      'implodes for %d + 2 x INT damage and stuns them for 1.5 seconds (heroes 1).%s|n|n|cffffcc00Cooldown:|r 110 '
      'seconds.' % (R_V_R, R_V_PULL, R_V, INT_LINE)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl6': 'stampede', 'aare': R_V_R, 'aran': 800.0, 'aani': 'spell'}, 'ANcl'),
]
FLAME_SPELLS = [
    (FLAME[0], 0, 'Q', 'Void Eruption', _icon('VoidEruption', 3), 3, [100, 110, 120], [7] * 3,
     ['Voidflame gathers at the target point and erupts after %.4g seconds: %d + 1.1 x INT damage to enemies within %d, '
      'which burn for %d damage per second for %d seconds.%s|n|n|cffffcc00Cooldown:|r 7 seconds.'
      % (Q_F_DELAY, Q_F[k], Q_F_R, Q_F_BURN[k], BURN_T, INT_LINE) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl6': 'blizzard', 'aare': Q_F_R, 'aran': 800.0, 'aani': 'spell'}, 'ANcl'),
    (FLAME[1], 1, 'W', 'Void Step', _icon('VoidStep', 3), 3, [80] * 3, [12, 11, 10],
     ['She steps through the Void to the target point, anywhere on the map. %.4g second later both the place she left and the '
      'place she arrived explode: %d + 0.6 x INT damage to enemies within %d of each.%s'
      '|n|n|cffffcc00Cooldown:|r %d seconds.' % (W_F_DELAY, W_F[k], W_F_R, INT_LINE, (12, 11, 10)[k])
      for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl6': 'blink', 'aran': W_F_MAX, 'aani': 'spell'}, 'ANcl'),
    (FLAME[2], 2, 'E', 'Void Summoner', _icon('VoidSummoner', 3), 3, [125] * 3, [30] * 3,
     ['Opens the Void and calls %s for %d seconds. They have 8 x INT more life and 0.4 x INT more damage, and their '
      'attacks burn for %d damage per second for %d seconds.%s|n|n|cffffcc00Cooldown:|r 30 seconds.'
      % (('2 Voidwalkers', '2 Greater Voidwalkers', '3 Greater Voidwalkers')[k], E_F_LIFE, E_F_BURN[k], BURN_T,
         INT_LINE) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl6': 'spiritwolf', 'aani': 'spell'}, 'ANcl'),
    (FLAME[3], 3, 'R', "Harbinger's Consumption", _icon('ConsumptionOfHarbinger', 3), 1, [175], [100],
     ['She feeds on an enemy for up to %d seconds (channeled): every second it loses %d%% of its maximum life (heroes '
      '%d%%) + 0.6 x INT, she heals as much, and it is slowed by 50%%. If it dies while she feeds she gets back %d%% of '
      'her mana and Void Step is ready again.%s|n|n|cffffcc00Cooldown:|r 100 seconds.'
      % (R_F_TIME, R_F_PCT * 100, R_F_PCT_H * 100, R_F_REFUND * 100, INT_LINE)],
     {'Ncl1': R_F_TIME, 'Ncl2': 1, 'Ncl3': 1, 'Ncl6': 'drain', 'aran': R_F_RANGE, 'atar': UNIT_TARGET,
      'aani': 'spell,channel'}, 'ANcl'),
]
# Forsaken: her own hero skills (learned in her learn menu), so 'tips' are the per-level tooltips and LEARN_FS the
# learn-menu text
CHAOS_SPELLS = [
    (CHAOS[0], 0, 'Q', 'Chaos Volley', _icon('VoidVolley', 3), 3, Q_X_MANA, [Q_X_CD] * 3,
     ['A volley of chaos in a cone of %d: enemies in it take %d + 1 x INT chaos damage, allies in it heal %d + 1 x INT '
      'life.%s%s|n|n|cffffcc00Cooldown:|r %d seconds.' % (Q_RANGE, Q_X[k], Q_X_HEAL[k], CHAOS_LINE, INT_LINE, Q_X_CD)
      for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl6': 'shockwave', 'aran': Q_RANGE, 'aani': 'spell'}, 'ANcl'),
    (CHAOS[1], 1, 'W', 'Sigil of the Lamb', _icon('SilenceOfTheLamb', 2), 3, [100, 110, 120], [12, 11, 10],
     ['Shields an ally (or herself) within 700: its negative buffs are removed and it absorbs %d + 1.5 x INT damage for '
      '%d seconds; the other allied heroes within %d of it get a shield half as strong. When a shield breaks or fades '
      'it bursts: enemies within %d are silenced for 2 seconds and take chaos damage equal to half of that shield.%s%s'
      '|n|n|cffffcc00Cooldown:|r %d seconds.'
      % (W_X[k], W_X_TIME, W_X_SPLASH_R, W_X_R, CHAOS_LINE, INT_LINE, (12, 11, 10)[k]) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl6': 'innerfire', 'aran': 700.0, 'atar': ALLY_TARGET, 'aani': 'spell'},
     'ANcl'),
    (CHAOS[2], 2, 'E', 'Chaos Mark', _pas('ShadowMark', 2), 3, None, None,
     ['Her spells and her attacks mark enemies for %d seconds: marked enemies take %d%% more damage from her whole '
      'side, and allies that hit them with attacks heal %d%% of the damage.'
      % (MARK_T, E_X_AMP[k] * 100, E_X_STEAL[k] * 100) for k in range(3)],
     {'Eev1': 0.0}, 'ACev'),
    (CHAOS[3], 3, 'R', 'Chaos Convergence', _icon('VoidConvergence', 2), 1, [200], [110],
     ['A field of chaos (radius %d) for %d seconds. Every second allies in it heal %d%% of their maximum life + %.4g x '
      'INT, attack %d%% faster and take %d%% less damage; enemies in it take %d + %.4g x INT chaos damage and are '
      'slowed by 30%%.%s%s|n|n|cffffcc00Cooldown:|r 110 seconds.'
      % (R_X_R, R_X_TIME, R_X_HEAL * 100, R_X_K, R_X_AS * 100, R_X_DR * 100, R_X_DMG, R_X_DK, CHAOS_LINE, INT_LINE)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl6': 'rainoffire', 'aare': R_X_R, 'aran': 800.0, 'aani': 'spell'}, 'ANcl'),
]
_L = '|n|cffffcc00Level %d|r - '
LEARN_FS = {
    CHAOS[0]: 'A volley of chaos in a cone of %d: chaos damage to enemies, a heal for allies.|n' % Q_RANGE + ''.join(
        _L % (k + 1) + '%d + 1 x INT damage, heals %d + 1 x INT.' % (Q_X[k], Q_X_HEAL[k]) for k in range(3)),
    CHAOS[1]: 'Shields an ally and, half as strong, the allied heroes near it; cleanses it. The shields burst into a '
              'silencing chaos blast when they break or fade.|n' + ''.join(
        _L % (k + 1) + 'a %d + 1.5 x INT shield for %d seconds.' % (W_X[k], W_X_TIME) for k in range(3)),
    CHAOS[2]: 'Her spells and attacks mark enemies: her whole side hurts them more, and allied attackers heal.|n' + ''.join(
        _L % (k + 1) + '+%d%% damage taken, %d%% heal.' % (E_X_AMP[k] * 100, E_X_STEAL[k] * 100) for k in range(3)),
    CHAOS[3]: 'A field of chaos (radius %d, %d seconds) that heals her allies, makes them attack faster and take less '
              'damage, while it burns and slows her enemies.' % (R_X_R, R_X_TIME),
}
FORMS = (('Void', VOID_SPELLS), ('Voidflame', FLAME_SPELLS), ('Forsaken', CHAOS_SPELLS))
SLOT_NAMES = ('Void Volley', 'Silence of the Lamb', 'Shadow Mark', 'Void Convergence')

INNATE_TIP = ('Dark Heart Ritual', 'Every enemy hero that dies within %d of her gives her %d Intelligence for good (at '
              'most %d). Her spells heal her for %d%% of the damage they deal.'
              '|n|n|cffcc66ffAt level 10 the Void judges her: defeat its ten creatures to win the Voidflame - die or '
              'take too long, and she is cast out as Forsaken Xal\'atath.|r'
              % (INT_R, INT_GAIN, INT_MAX, VAMP * 100))
INNATE_VF_TIP = ('Dark Heart Ritual', 'Every enemy hero that dies within %d of her gives her %d Intelligence for good '
                 '(at most %d). Her spells heal her for %d%% of the damage they deal.' % (INT_R, INT_GAIN, INT_MAX, VAMP * 100))
INNATE_FS_TIP = ('Forsaken Heart', 'Allies within %d of her regenerate %d + %.4g x INT life per second.|n|n'
                 '|cffffcc00Undying Pact:|r once every %d seconds, the first allied hero within %d of her (herself too) '
                 'that would die keeps 1 life, heals %d%% of its maximum life and ignores all damage for %.4g seconds.'
                 '|n|n%d%% of her spell damage heals the most hurt allied hero within %d (or herself). Every enemy hero '
                 'that dies within %d of her gives her %d Intelligence for good (at most %d). Her Forsaken body has %d '
                 'more Strength and %d more armor.%s'
                 % (AURA_R, AURA_REGEN, AURA_K, PACT_CD, PACT_R, PACT_HEAL * 100, PACT_T, VAMP_FS * 100, VAMP_FS_R,
                    INT_R, INT_GAIN, INT_MAX, FS_STR, FS_ARMOR, INT_LINE))
NEW_ABILITIES = [
    (INNATE[0], 'ACev', INNATE_TIP[0], 1, {'Eev1': 0.0, 'aart': _pas('DarkHeartRitual', 1), 'abpx': 3, 'abpy': 1,
                                           'atp1': INNATE_TIP[0], 'aub1': INNATE_TIP[1]}),
    (INNATE[1], 'ACev', INNATE_VF_TIP[0], 1, {'Eev1': 0.0, 'aart': _pas('DarkHeartRitual', 2), 'abpx': 3, 'abpy': 1,
                                              'atp1': INNATE_VF_TIP[0], 'aub1': INNATE_VF_TIP[1]}),
    (INNATE[2], 'ACev', INNATE_FS_TIP[0], 1, {'Eev1': 0.0, 'aart': _pas('DarkHeartRitual', 4), 'abpx': 3, 'abpy': 1,
                                              'atp1': INNATE_FS_TIP[0], 'aub1': INNATE_FS_TIP[1]}),
    # trigger-ordered only: both of its buttons off the card
    (FMORPH, 'ANrg', 'Forsaken', 1, {'Eme1': HERO, 'Emeu': FORSAKEN, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                     'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': _icon('DarkHeartRitual', 4),
                                     'abpx': 0, 'abpy': -11, 'aubx': 0, 'auby': -11, 'atp1': 'Forsaken'}),
    (VMORPH, 'ANrg', 'Voidflame Ascension', 1, {
        'ahky': 'D', 'abpx': 2, 'abpy': 1, 'aher': 0, 'aart': _icon('DarkHeartRitual', 2), 'auar': ICON,
        'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
        # a hero's 'ahdu' is the LIFETIME of the alternate form: 0 = permanent (the Deathrose lesson)
        'adur': 1.5, 'ahdu': 0.0, 'acdn': 5.0, 'amcs': 0,
        'atp1': 'Voidflame Ascension [|cffffcc00D|r]', 'aut1': 'Return to the Void [|cffffcc00D|r]',
        'aub1': "Xal'atath ignites the Void within her and becomes the Voidflame: her spells change to Void Eruption, "
                "Void Step, Void Summoner and Harbinger's Consumption, at the levels of her skills. No time limit; "
                'switch back at any time (a spell still cooling down stays dark until it is ready).'
                '|n|n|cffffcc00Cooldown:|r 5 seconds.',
        'auu1': "Xal'atath returns to the Void (Void Volley, Silence of the Lamb, Shadow Mark, Void Convergence)."
                '|n|n|cffffcc00Cooldown:|r 5 seconds.'}),
    (STUN, 'AHtb', "Xal'atath (stun)", 1, {'Htb1': 0.0, 'adur': 1.5, 'ahdu': 1.0, 'aran': 99999.0, 'amcs': 0,
                                           'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (SLOW, 'Aslo', 'Void Slow', 3, {'Slo1': [0.25, 0.50, 0.30], 'Slo2': [0.0, 0.0, 0.0], 'adur': [Q_SLOW_T, 1.0, 1.5],
                                    'ahdu': [Q_SLOW_T, 1.0, 1.5], 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
                                    'abuf': B_SLOW, 'atar': UNIT_TARGET}),
    (SILENCE, 'ANsi', "Xal'atath (silence)", 4, {'adur': list(W_SIL) + [2.0], 'ahdu': list(W_SIL) + [2.0],
                                                 'aare': [W_V_R, W_V_R, W_V_R, W_X_R], 'aran': 99999.0, 'amcs': 0,
                                                 'acdn': 0.0}),
    (FRENZY, 'Ablo', 'Chaos Frenzy', 1, {'Blo1': R_X_AS, 'Blo2': 0.0, 'Blo3': 0.0, 'adur': 1.5, 'ahdu': 1.5,
                                         'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'abuf': B_FRENZY, 'atar': ALLY_TARGET}),
    (ARMOR, 'AId1', 'Forsaken (armor)', 1, {'Idef': FS_ARMOR}),
]
_FX = lambda *p: B1.join(p)
NEW_BUFFS = [
    ('Bslo', B_SLOW, [('fnam', 3, 'Void Slow'), ('ftip', 3, 'Void Slow'), ('fart', 3, _icon('VoidVolley', 1)),
                      ('fube', 3, "Xal'atath's magic slows this unit.")]),
    ('Bblo', B_FRENZY, [('fnam', 3, 'Chaos Frenzy'), ('ftip', 3, 'Chaos Frenzy'), ('fart', 3, _icon('VoidConvergence', 2)),
                        ('fube', 3, 'Chaos Convergence: attacks %d%% faster.' % (R_X_AS * 100)), ('ftat', 3, '')]),
]

# ---------------------------------------------------------------------------------------------- files
ICON_FILES = [('Dark Heart Ritual', 'DarkHeartRitual', n, True) for n in (1, 2, 4)] + [
    ('Void Valley', 'VoidVolley', 1, False), ('Silence of the Lamb', 'SilenceOfTheLamb', 1, False),
    ('Shadow Mark', 'ShadowMark', 1, True), ('Void Convergence', 'VoidConvergence', 1, False),
    ('Void Eruption', 'VoidEruption', 3, False), ('Void Step', 'VoidStep', 3, False),
    ('Void Summoner', 'VoidSummoner', 3, False), ('Harbingers Consumption', 'ConsumptionOfHarbinger', 3, False),
    ('Void Valley', 'VoidVolley', 3, False), ('Silence of the Lamb', 'SilenceOfTheLamb', 2, False),
    ('Shadow Mark', 'ShadowMark', 2, True), ('Void Convergence', 'VoidConvergence', 2, False)]
ICON_DIR = os.path.join(M, 'Xalatath - The Harbinger of the Void (Ability  Talent Icons)')
HOTS_DIR = os.environ.get('MAPGEN_XALATATH_HOTS', os.path.join(M, 'Xalatath(HotS)'))
VF_DIR = os.environ.get('MAPGEN_XALATATH_VOIDFLAME', os.path.join(M, 'Xalatath-Voidflame(HotS)'))
FS_DIR = os.path.join(M, 'Forsaken Xalatath')
SOURCES = {     # archive path -> source file
    MODEL: os.path.join(HOTS_DIR, 'Xalatath.mdx'),
    MODEL_VF: os.path.join(VF_DIR, "VoidFlame-Xal'atath.mdx"),
    '__fs_mdx': os.path.join(FS_DIR, 'Xalatath.mdx'),
    TEX_FS: os.path.join(FS_DIR, 'Storm_Hero_Xalatath_Base_1_complete.tga'),
    ICON: os.path.join(M, 'Xalatath', 'assets', 'Xalatath', "BTNXal'atath.blp"),
    PD + 'DISBTNXalatath.blp': os.path.join(M, 'Xalatath', 'assets', 'Xalatath', "DISBTNXal'atath.blp"),
}
for _t in ('fm-bkgjkxaa', 'fm-bkgjkxaa2', 'fm-bkgjkxaa3', 'fm-bkgjkxaa4x4', 'lizixsaadfsf',
           'storm_hero_xalatath_base_diff', "Xal'atathQueen_Ball"):          # HotS + Forsaken (same bytes): root
    SOURCES[_t + '.blp'] = os.path.join(HOTS_DIR, _t + '.blp')
for _t in ('Storm_Hero_Xalatath_Voidflame_1', 'Storm_Hero_Xalatath_Voidflame_2'):
    SOURCES[_t + '.blp'] = os.path.join(VF_DIR, _t + '.blp')
for _folder, _name, _n, _pas_too in ICON_FILES:
    _d = os.path.join(ICON_DIR, '%s - Xalatath (Spell  Ability)' % _folder,
                      '%s %d for Warcraft III Classic' % (_folder, _n))
    for _pre, _dir in (('BTN', P), ('DISBTN', PD)) + ((('PAS', P), ('DISPAS', PD)) if _pas_too else ()):
        SOURCES[_dir + '%s%s%d.blp' % (_pre, _name, _n)] = os.path.join(_d, '%s%s%d.blp' % (_pre, _name, _n))
VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_aiw_src', 'assets', 'xalatath')


def _vendored(arc):
    return os.path.join(VENDOR, arc.replace(B1, '__').replace("'", ''))


def load_missing():
    return [p for a, p in SOURCES.items() if not os.path.isfile(p) and not os.path.isfile(_vendored(a))]


def _read(arc):
    p, v = SOURCES[arc], _vendored(arc)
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
    """every file Xal'atath needs (archive name -> bytes) plus '__missing__'"""
    missing = load_missing()
    if missing:
        return {'__missing__': missing}
    import azshara
    out = {a: _read(a) for a in SOURCES}
    fs, _ = azshara.retexture(out.pop('__fs_mdx'), {'storm_hero_xalatath_base_1_complete.tga': TEX_FS})
    out[MODEL_FS] = fs
    out['__missing__'] = [n for n in (MODEL, MODEL_VF, MODEL_FS) if out[n][:4] != b'MDLX']
    return out


def files(xl):
    return {k: v for k, v in xl.items() if not k.startswith('__')}


# ---------------------------------------------------------------------------------------------- object data
def _slot_tip(i):
    """learn text of slot i: the Void and the Voidflame spell (Forsaken Xal'atath has her own skills)"""
    lines = []
    for form, spells in FORMS[:2]:
        s = spells[i]
        lines.append('|cffffcc00%s:|r %s - %s' % (form, s[3], s[8][0].split('|n')[0]))
    return '|n|n'.join(lines) + '|n|n|cff808080Voidflame: after winning the trial at level 10.|r'


def w3a_entries(xl=None):
    import abilities
    meta = abilities._meta()
    INT_TYPES = ('channelType', 'channelFlags', 'bool', 'int', 'attackBits', 'silenceFlags')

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

    def learn(levels):
        return [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]

    out = []
    # the learnable slots of the Void / Voidflame forms: hidden on the command card (0,-11), the learn tooltips tell
    # both forms
    for i, sid in enumerate(SLOTS):
        key = 'QWER'[i]
        levels = 3 if i < 3 else 1
        art = VOID_SPELLS[i][4].replace('PAS', 'BTN')
        ms = [F('anam', SLOT_NAMES[i]), F('ahky', ''), F('arhk', key), F('abpx', 0), F('abpy', -11), F('arpx', i),
              F('arpy', 0), F('alev', levels), F('aher', 1), F('aart', art), F('arar', art),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]'
                % (' / '.join(s[i][3] for _, s in FORMS[:2]), key)),
              F('arut', _slot_tip(i))] + learn(levels)
        put(ms, {'Eev1': 0.0}, levels)
        for lv in range(1, levels + 1):
            ms += [F('atp1', SLOT_NAMES[i], lv), F('aub1', '', lv)]
        out.append(('AEev', sid, ms))
    for fi, (form, spells) in enumerate(FORMS):
        own = fi == 2                    # Forsaken: real hero skills of H0XC
        for (nid, x, key, name, art, levels, mana, cd, tips, fields, base) in spells:
            ms = [F('anam', name), F('ahky', key), F('abpx', x), F('abpy', 2), F('alev', levels),
                  F('aher', 1 if own else 0), F('aart', art)]
            if own:
                ms += [F('arhk', key), F('arpx', x), F('arpy', 0), F('arar', art.replace('PAS', 'BTN')),
                       F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
                       F('arut', LEARN_FS[nid])] + learn(levels)
            put(ms, fields, levels)
            for lv in range(1, levels + 1):
                ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv) if mana else
                         '%s - [|cffffcc00Level %d|r]' % (name, lv), lv),
                       F('aub1', '|cffcc66ff%s form.|r ' % form + tips[lv - 1], lv)]
                if mana:
                    ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        fields = dict(fields)
        ms = [F('anam', name), F('alev', levels)] + ([] if 'aher' in fields else [F('aher', 0)])
        put(ms, fields, levels)
        out.append((base, nid, ms))
    return out


def w3h_entries(xl=None):
    return list(NEW_BUFFS)


def _hero_mods(form):
    # each form's innate (and Forsaken's armor) sits in the unit type, so the morph swaps them; Forsaken learns her
    # own skills, the two other forms share the hidden slots
    mods = [
        ('upro', 3, "Xal'atath"), ('usca', 1, 0.85), ('uico', 3, ICON), ('ussi', 3, ICON),
        ('uhab', 3, ','.join(CHAOS if form == 2 else SLOTS)),
        ('uabi', 3, 'AInv,' + INNATE[form] + (',' + ARMOR if form == 2 else '')), ('ufoo', 0, 5),
        ('ustr', 0, 20), ('uagi', 0, 14), ('uint', 0, 24), ('ustp', 2, 2.5), ('uagp', 2, 1.4), ('uinp', 2, 3.2),
        ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 3), ('urac', 3, 'undead'), ('usnd', 3, 'HeroNagaSeaWitch'),
        ('ua1z', 0, 900),
    ]
    if form == 0:
        mods += [('unam', 3, 'Harbinger of the Void'), ('utip', 3, "Hire |cffffcc00Xal'atath|r"),
                 ('umdl', 3, MODEL[:-4] + '.mdl'), ('ubpx', 0, 0), ('ubpy', 0, 0),
                 ('ua1m', 3, _FX('Abilities', 'Weapons', 'VoidWalkerMissile', 'VoidWalkerMissile.mdl')),
                 ('utub', 3, "Xal'atath, the voice of the Void. A ranged caster who bursts her enemies down: void "
                             'volleys, silence, marks that detonate and a convergence that drags them together. At '
                             'level 10 the Void judges her - win and she becomes the Voidflame, fail and she is cast '
                             "out as Forsaken Xal'atath, a support of chaos magic.|n|nSpells: Void Volley, Silence of "
                             'the Lamb, Shadow Mark and Void Convergence (ultimate).')]
    elif form == 1:
        mods += [('unam', 3, 'Voidflame Harbinger'), ('utip', 3, "Xal'atath, the Voidflame"),
                 ('umdl', 3, MODEL_VF[:-4] + '.mdl'),
                 ('ua1m', 3, _FX('Abilities', 'Spells', 'Undead', 'OrbOfDeath', 'OrbOfDeathMissile.mdl')),
                 ('utub', 3, "Xal'atath ablaze with voidflame.|n|nSpells: Void Eruption, Void Step, Void Summoner and "
                             "Harbinger's Consumption (ultimate).")]
    else:
        mods += [('unam', 3, 'Forsaken Harbinger'), ('utip', 3, "Forsaken Xal'atath"),
                 ('umdl', 3, MODEL_FS[:-4] + '.mdl'),
                 ('ua1m', 3, _FX('Abilities', 'Weapons', 'SpiritOfVengeanceMissile', 'SpiritOfVengeanceMissile.mdl')),
                 ('utub', 3, "Cast out by the Void, Xal'atath turned its magic into chaos that mends her allies and "
                             'unravels her enemies.|n|nSpells: Chaos Volley, Sigil of the Lamb, Chaos Mark and Chaos '
                             'Convergence (ultimate).')]
    return mods


def units(xl=None):
    vw = [('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('ugol', 0, 0), ('ulum', 0, 0)]
    return [('Hjai', HERO, _hero_mods(0)), ('Hjai', ALT, _hero_mods(1)), ('Hjai', FORSAKEN, _hero_mods(2)),
            ('nvdw', VW1, vw + [('unam', 3, 'Voidwalker'), ('utip', 3, 'Voidwalker')]),
            ('nvdg', VW2, vw + [('unam', 3, 'Greater Voidwalker'), ('utip', 3, 'Greater Voidwalker')])]


# ---------------------------------------------------------------------------------------------- JASS
CODE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xalatath.j')
GLOBALS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xalatath_globals.j')


def _mdl(*p):
    return BS.join(p)


def _data():
    L = ['function XL_Data takes nothing returns nothing\n']
    for i in range(4):
        L.append("    set XL_Slot[%d] = '%s'\n" % (i, SLOTS[i]))
        for f, ids in enumerate((VOID, FLAME, CHAOS)):
            L.append("    set XL_S[%d] = '%s'\n" % (f * 4 + i, ids[i]))
    for f in range(3):
        L.append("    set XL_Inn[%d] = '%s'\n" % (f, INNATE[f]))
    for k, uid in enumerate(SIEGE):
        L.append("    set XL_SiegeId[%d] = '%s'\n" % (k, uid))
    for k in range(3):
        lv = k + 1
        L.append('    set XL_QV[%d] = %d.0\n    set XL_WV[%d] = %d.0\n    set XL_WSil[%d] = %.2f\n'
                 '    set XL_EAmp[%d] = %.3f\n    set XL_EDet[%d] = %d.0\n    set XL_QF[%d] = %d.0\n'
                 '    set XL_QBurn[%d] = %d.0\n    set XL_WF[%d] = %d.0\n    set XL_EN[%d] = %d\n'
                 "    set XL_EType[%d] = '%s'\n    set XL_EBurn[%d] = %d.0\n    set XL_QX[%d] = %d.0\n"
                 '    set XL_QXH[%d] = %d.0\n    set XL_WX[%d] = %d.0\n    set XL_XAmp[%d] = %.3f\n'
                 '    set XL_XSteal[%d] = %.3f\n'
                 % (lv, Q_V[k], lv, W_V[k], lv, W_SIL[k], lv, E_V_AMP[k], lv, E_V_DET[k], lv, Q_F[k], lv, Q_F_BURN[k],
                    lv, W_F[k], lv, E_F_N[k], lv, E_F_TYPE[k], lv, E_F_BURN[k], lv, Q_X[k], lv, Q_X_HEAL[k], lv, W_X[k],
                    lv, E_X_AMP[k], lv, E_X_STEAL[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


FX = {
    '@VBOLT@': _mdl('Abilities', 'Weapons', 'VoidWalkerMissile', 'VoidWalkerMissile.mdl'),
    '@CBOLT@': _mdl('Abilities', 'Weapons', 'SpiritOfVengeanceMissile', 'SpiritOfVengeanceMissile.mdl'),
    '@ORB@': _mdl('Abilities', 'Spells', 'Undead', 'OrbOfDeath', 'AnnihilationMissile.mdl'),
    '@BURN@': _mdl('Abilities', 'Spells', 'NightElf', 'ManaBurn', 'ManaBurnTarget.mdl'),
    '@PORTAL@': _mdl('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
    '@SILFX@': _mdl('Abilities', 'Spells', 'Other', 'Silence', 'SilenceAreaBirth.mdl'),
    '@VMARK@': _mdl('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
    '@CMARK@': _mdl('Abilities', 'Spells', 'Other', 'Doom', 'DoomTarget.mdl'),
    '@SUMMONFX@': _mdl('Abilities', 'Spells', 'Undead', 'Darksummoning', 'DarkSummonTarget.mdl'),
    '@DISSIPATE@': _mdl('Objects', 'Spawnmodels', 'Undead', 'UndeadDissipate', 'UndeadDissipate.mdl'),
    '@WARN@': _mdl('Abilities', 'Spells', 'Undead', 'Unsummon', 'UnsummonTarget.mdl'),
    '@ERUPT@': _mdl('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
    '@BLINK1@': _mdl('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl'),
    '@BLINK2@': _mdl('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkTarget.mdl'),
    '@HEALFX@': _mdl('Abilities', 'Spells', 'Items', 'AIhe', 'AIheTarget.mdl'),
    '@SHIELDFX@': _mdl('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'),
    '@DISPEL@': _mdl('Abilities', 'Spells', 'Human', 'DispelMagic', 'DispelMagicTarget.mdl'),
    '@ZONE@': _mdl('Abilities', 'Spells', 'NightElf', 'Tranquility', 'Tranquility.mdl'),
    '@PACT@': _mdl('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
    '@ANIMATE@': _mdl('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
    '@GODFX@': _mdl('Abilities', 'Spells', 'Human', 'DivineShield', 'DivineShieldTarget.mdl'),
    '@HERO@': HERO, '@ALT@': ALT, '@FS@': FORSAKEN, '@DUMMY@': DUMMY, '@EMBER@': EMBER,
    '@FMORPH@': FMORPH, '@VMORPH@': VMORPH, '@STUN@': STUN, '@SLOW@': SLOW, '@SILENCE@': SILENCE,
    '@FRENZY@': FRENZY, '@ARMOR@': ARMOR, '@NSIEGE@': str(len(SIEGE)), '@SIEGE_HP@': '%.2f' % SIEGE_HP, '@SIEGE_DMG@': '%.2f' % SIEGE_DMG,
    '@WSTEP@': FLAME[1], '@QV_K@': '%.2f' % Q_V_K, '@QRANGE@': '%.1f' % Q_RANGE,
    '@WV_K@': '%.2f' % W_V_K, '@WV_R@': '%.1f' % W_V_R, '@WAMP@': '%.3f' % W_AMP, '@EV_K@': '%.2f' % E_V_K,
    '@MARK_T@': '%.1f' % MARK_T, '@RV@': '%d.0' % R_V, '@RV_K@': '%.2f' % R_V_K, '@RV_R@': '%.1f' % R_V_R,
    '@RV_PULL@': '%.2f' % R_V_PULL, '@QF_K@': '%.2f' % Q_F_K, '@QF_R@': '%.1f' % Q_F_R, '@QF_DELAY@': '%.2f' % Q_F_DELAY,
    '@BURN_T@': '%.1f' % BURN_T, '@WF_K@': '%.2f' % W_F_K, '@WF_RANGE@': '%.1f' % W_F_RANGE,  '@WF_R@': '%.1f' % W_F_R,
    '@WF_DELAY@': '%.2f' % W_F_DELAY, '@EF_LIFE@': '%.1f' % E_F_LIFE, '@EF_HP@': '%.2f' % E_F_HP,
    '@EF_DMG@': '%.2f' % E_F_DMG, '@RF_PCT@': '%.3f' % R_F_PCT, '@RF_PCTH@': '%.3f' % R_F_PCT_H, '@RF_K@': '%.2f' % R_F_K,
    '@RF_TIME@': '%.2f' % R_F_TIME, '@RF_REFUND@': '%.2f' % R_F_REFUND, '@QX_K@': '%.2f' % Q_X_K,
    '@WX_K@': '%.2f' % W_X_K, '@WX_TIME@': '%.1f' % W_X_TIME, '@WX_BURST@': '%.2f' % W_X_BURST, '@WX_R@': '%.1f' % W_X_R,
    '@WX_SPLASH@': '%.2f' % W_X_SPLASH, '@WX_SPLASH_R@': '%.1f' % W_X_SPLASH_R,
    '@RX_R@': '%.1f' % R_X_R, '@RX_TIME@': str(R_X_TIME), '@RX_HEAL@': '%.3f' % R_X_HEAL,
    '@RX_K@': '%.2f' % R_X_K, '@RX_DMG@': '%d.0' % R_X_DMG, '@RX_DK@': '%.2f' % R_X_DK, '@RX_DR@': '%.2f' % R_X_DR,
    '@AURA_R@': '%.1f' % AURA_R, '@AURA_REGEN@': '%.2f' % AURA_REGEN, '@AURA_K@': '%.2f' % AURA_K,
    '@PACT_R@': '%.1f' % PACT_R, '@PACT_CD@': '%.1f' % PACT_CD, '@PACT_HEAL@': '%.2f' % PACT_HEAL,
    '@PACT_T@': '%.2f' % PACT_T,
    '@INT_GAIN@': str(INT_GAIN), '@INT_MAX@': str(INT_MAX), '@INT_R@': '%.1f' % INT_R, '@VAMP@': '%.2f' % VAMP,
    '@VAMP_FS@': '%.2f' % VAMP_FS, '@VAMP_FS_R@': '%.1f' % VAMP_FS_R,
    '@WARNSEC@': str(WARN), '@TIMEOUT@': str(TIMEOUT), '@FS_STR@': str(FS_STR),
}


def _globals():
    with open(GLOBALS_FILE, encoding='utf-8') as fh:
        return fh.read()


def jass():
    with open(CODE, encoding='utf-8') as fh:
        s = fh.read()
    s = s.replace('@DATA@', _data())
    for k in sorted(FX, key=len, reverse=True):
        s = s.replace(k, FX[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 60]
    return s


GLOBALS = None
if os.path.isfile(GLOBALS_FILE):
    GLOBALS = _globals()
