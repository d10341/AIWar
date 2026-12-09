"""Mor'Ladim (H0MO), reworked 2026-12-09 (batch 5 of the hero upgrades: a solo hero with a trial).
heroes8.py carries his model and Hall of Legends II button; this module holds his spells, his innates, the trial of
the Night Watch (Althea Ebonlocke) and its trophy.  The old kits are gone: MapGen's (Death Coil, Howl of Terror,
Vampiric Aura, Reincarnation with the game's numbers) and the AI Commander layer's (Soul Rend heal, Iron Plating and
Bloodbound auras for the army, Undying, +2 strength per death, half-price revival).

Lore: Morgan Ladimore, a knight of Darkshire, came home from the war to a crime he could not live with and was cursed
to walk Duskwood as Mor'Ladim.  The Night Watch under Althea Ebonlocke put a bounty on him; his daughter Sarah laid his
ring on his grave to forgive him.

Innates:
  Unresting (A0O5; A0O7 after the trial): a blow that would kill him makes him fall instead - FALL_T s on the ground,
    untouchable, then he rises with RISE_LIFE of his life (Sarah's Ring: RISE_LIFE2) and +RISE_STR strength for good
    (at most RISE_MAX times).  UNREST_CD s cooldown (UNREST_CD2 as Morgan Ladimore, who also rises in a burst of
    pale light: FORGIVE_DMG + FORGIVE_K x strength within FORGIVE_R).
  Grave Hunger (A0O6): HUNGER_LS of his attack damage comes back as life.
Spells (Q/W/E 3 levels, R 1):
  Q Soul Rend (A0O1, Channel on an enemy unit): Q_DMG + Q_K x strength; he heals Q_HEAL of the damage done.
  W Curse of Duskwood (A0O2, Channel, no target): W_DMG + W_K x strength to every enemy within W_R; they deal W_CURSE
    less damage for W_T s.
  E Bone Armor (A0O3, passive on Evasion at 0%): +E_ARMOR armor (A0O8); every E_EVERY s a bone shield that soaks
    E_SH + E_K x strength damage.
  R No Rest for the Wicked (A0O4, Channel, no target): for R_T s he cannot die, his attacks cleave R_CLEAVE within
    R_CLEAVE_R and steal R_LS more life; when it ends he bursts for R_DMG + R_K x strength within R_R.
Level 10 - the trial of the Night Watch: a warning, then the Watch comes for him: GUARDS_1 guards, then GUARDS_2
guards and MARKS_2 marksmen, then Althea Ebonlocke herself (n1O1, the Captain model).  Only Mor'Ladim can hurt Althea
(a computer player: any of its units); anyone may cut down her watchmen.  Althea throws blessed water on his spot
every HOLY_EVERY s (Unresting is sealed HALLOW_T s for him if it hits), slams her shield into him every SLAM_EVERY s,
calls two more guards every RALLY_EVERY s, and fights harder below VENG_AT of her life.  If he truly dies or runs more
than FAR_R away for FAR_TIME s, the Watch withdraws and comes back REST s later.  Win: Sarah lays his ring on the
grave - Morgan Ladimore, the Forgiven Knight, and Sarah's Ring (I1O1, as strong as the Font of Power).
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0MO', 'h0I0'
Q, W, E, R = 'A0O1', 'A0O2', 'A0O3', 'A0O4'
UNREST, HUNGER, UNREST2, ARMOR, STUN = 'A0O5', 'A0O6', 'A0O7', 'A0O8', 'A0O9'
TR_STR, TR_HP, TR_ARM, TR_AS, TR_LS, TR_MS = 'A0OA', 'A0OB', 'A0OC', 'A0OD', 'A0OE', 'A0OF'
BOSS, GUARD, MARKSMAN, SARAH, TROPHY = 'n1O1', 'n1O2', 'n1O3', 'n1O4', 'I1O1'

# ---- numbers
FALL_T, RISE_LIFE, RISE_LIFE2, RISE_STR, RISE_MAX = 3.0, 0.50, 0.75, 2, 15
UNREST_CD, UNREST_CD2, FORGIVE_DMG, FORGIVE_K, FORGIVE_R = 120.0, 60.0, 200.0, 1.0, 400.0
HUNGER_LS = 0.15
Q_DMG, Q_K, Q_HEAL, Q_RANGE, Q_CD, Q_MANA = (250, 400, 550), 1.5, 0.5, 600.0, 9, (90, 100, 110)
W_DMG, W_K, W_R, W_T, W_CURSE, W_CD, W_MANA = (150, 250, 350), 1.0, 500.0, 6.0, 0.30, 14, (100, 110, 120)
E_ARMOR, E_EVERY, E_SH, E_K = (4, 6, 8), 15.0, (150, 250, 350), 1.0
R_T, R_CLEAVE, R_CLEAVE_R, R_LS, R_DMG, R_K, R_R, R_CD, R_MANA = 12.0, 0.5, 250.0, 0.25, 800, 4.0, 450.0, 90, 150
WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
GUARDS_1, GUARDS_2, MARKS_2, WAVE_T, WAVE_MIN, ADD_LIFE = 4, 3, 2, 20, 6, 90.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_SCALE = 9000, 6, (80, 100), 1.6, 1.45
HOLY_EVERY, HOLY_EVERY2, HOLY_OFFSET, HOLY_DELAY, HOLY_DMG, HOLY_R, HALLOW_T = 9, 6, 3, 1.2, 250.0, 250.0, 8.0
SLAM_EVERY, SLAM_OFFSET, SLAM_DMG, SLAM_R, SLAM_STUN = 8, 5, 180.0, 300.0, 1.5
RALLY_EVERY, RALLY_OFFSET = 20, 10
VENG_AT, VENG_AS, VENG_DMG = 0.50, 1.3, 1.2
# (id, base, name, (r, g, b), hp, armor, (dmg lo, hi), attack cooldown, range, speed)
WATCH = [(GUARD, 'hfoo', 'Night Watch Guard', (120, 130, 200), 1100, 4, (28, 34), 1.35, 100, 270),
         (MARKSMAN, 'hrif', 'Night Watch Marksman', (120, 130, 200), 700, 2, (32, 40), 1.5, 550, 270)]
# Sarah's Ring: as strong as Azshara's Font of Power, for a strength hero
TR_STATS = (50, 1500, 15, 60)                            # strength, life, armor, speed
TR_ASK, TR_LSK, TR_SPELL = 0.40, 0.20, 0.25              # attack speed, life steal, his spells

STATS = [('ustr', 0, 27), ('uagi', 0, 14), ('uint', 0, 16), ('ustp', 2, 3.0), ('uagp', 2, 1.5), ('uinp', 2, 1.7),
         ('upra', 3, 'STR'), ('ua1b', 0, 4), ('udef', 0, 4)]
NAME, PROPER, WON_NAME, WON_PROPER = 'Knight of Duskwood', "Mor'Ladim", 'The Forgiven Knight', 'Morgan Ladimore'
BLURB = ("Mor'Ladim, the cursed knight who haunts Duskwood. He fights alone and will not stay dead: a killing blow "
         "only drops him for a moment, and every time he rises he is stronger.|n|nInnates: Unresting, Grave Hunger."
         "|nLevel 10: the trial of the Night Watch.")

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
STR_LINE = '|n|n|cffc0c8e0Grows with Strength.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'ANcl', 0, 'Q', 'Soul Rend', P + 'BTNLifeDrain.blp', 3, list(Q_MANA), [Q_CD] * 3,
         ["Mor'Ladim tears at an enemy's soul: %d damage plus %.1f times his strength, and he heals %d%% of the damage "
          'done.' % (Q_DMG[i], Q_K, Q_HEAL * 100) + STR_LINE + CD % Q_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'deathcoil', 'aran': Q_RANGE,
          'atar': UNIT_TARGET, 'aani': 'spell'}),
        (W, 'ANcl', 1, 'W', 'Curse of Duskwood', P + 'BTNCurse.blp', 3, list(W_MANA), [W_CD] * 3,
         ["The curse of Duskwood falls on every enemy within %d of Mor'Ladim: %d damage plus %.1g times his strength, "
          'and for %d seconds they deal %d%% less damage.' % (W_R, W_DMG[i], W_K, W_T, W_CURSE * 100)
          + STR_LINE + CD % W_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'howlofterror', 'aare': W_R,
          'aani': 'spell,slam'}),
        (E, 'AEev', 2, 'E', 'Bone Armor', PP + 'PASBTNResistantSkin.blp', 3, [0] * 3, [0] * 3,
         ["Passive. Mor'Ladim has +%d armor, and every %d seconds his bones close into a shield that soaks %d damage "
          'plus %.1g times his strength.' % (E_ARMOR[i], E_EVERY, E_SH[i], E_K) + STR_LINE for i in range(3)],
         {'Eev1': 0.0}),
        (R, 'ANcl', 3, 'R', 'No Rest for the Wicked', P + 'BTNUnholyFrenzy.blp', 1, [R_MANA], [R_CD],
         ["For %d seconds Mor'Ladim cannot die, his attacks cleave %d%% of their damage to enemies within %d and "
          '%d%% more of it comes back to him as life. When it ends he bursts: %d damage plus %d times his strength to '
          'every enemy within %d.' % (R_T, R_CLEAVE * 100, R_CLEAVE_R, R_LS * 100, R_DMG, R_K, R_R)
          + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'avatar', 'aani': 'spell'}),
    ]


UNREST_TIP = ('A blow that would kill Mor\'Ladim makes him fall instead: %d seconds on the ground, untouchable, then '
              'he rises with %d%% of his life and +%d strength for good (at most +%d). %d second cooldown.')
UNREST1_TIP = (UNREST_TIP % (FALL_T, RISE_LIFE * 100, RISE_STR, RISE_STR * RISE_MAX, UNREST_CD) +
               "|n|n|cffc0c8e0Level 10: the Night Watch comes for him. Only Mor'Ladim can wound Althea Ebonlocke.|r")
UNREST2_TIP = (UNREST_TIP % (FALL_T, RISE_LIFE * 100, RISE_STR, RISE_STR * RISE_MAX, UNREST_CD2) +
               ' Morgan rises in a burst of pale light: %d damage plus %.1g times his strength to every enemy within %d.'
               % (FORGIVE_DMG, FORGIVE_K, FORGIVE_R) + STR_LINE)
HUNGER_TIP = "%d%% of the damage Mor'Ladim's attacks deal comes back to him as life." % (HUNGER_LS * 100)

# (id, base, name, levels, {field: value or [per level]})
NEW_ABILITIES = [
    (UNREST, 'ACev', 'Unresting', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNReincarnation.blp', 'abpx': 1, 'abpy': 1,
                                      'atp1': 'Unresting', 'aub1': UNREST1_TIP}),
    (UNREST2, 'ACev', 'Unresting', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNReincarnation.blp', 'abpx': 1, 'abpy': 1,
                                       'atp1': 'Unresting (the Forgiven Knight)', 'aub1': UNREST2_TIP}),
    (HUNGER, 'ACev', 'Grave Hunger', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNVampiricAura.blp', 'abpx': 2, 'abpy': 1,
                                         'atp1': 'Grave Hunger', 'aub1': HUNGER_TIP}),
    (ARMOR, 'AId1', 'Bone Armor (armor)', 3, {'Idef': list(E_ARMOR)}),
    (STUN, 'AHtb', 'Althea (stun)', 1, {'Htb1': 0.0, 'adur': SLAM_STUN, 'ahdu': SLAM_STUN, 'aran': 99999.0,
                                        'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (TR_STR, 'AIa1', "Sarah's Ring (strength)", 1, {'Istr': TR_STATS[0], 'Iagi': 0, 'Iint': 0}),
    (TR_HP, 'AIlf', "Sarah's Ring (life)", 1, {'Ilif': TR_STATS[1]}),
    (TR_ARM, 'AId1', "Sarah's Ring (armor)", 1, {'Idef': TR_STATS[2]}),
    (TR_AS, 'AIsx', "Sarah's Ring (attack speed)", 1, {'Isx1': TR_ASK}),
    (TR_LS, 'AIva', "Sarah's Ring (life steal)", 1, {'Ivam': TR_LSK}),
    (TR_MS, 'AIms', "Sarah's Ring (speed)", 1, {'Imvb': TR_STATS[3]}),
]


def w3a_entries():
    return ability_entries(spells(), NEW_ABILITIES)


def hero_mods(model, icon):
    return [
        ('unam', 3, NAME), ('upro', 3, PROPER), ('utip', 3, "Hire |cffffcc00Mor'Ladim|r"), ('utub', 3, BLURB),
        ('umdl', 3, model), ('usca', 1, 0.55), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join((Q, W, E, R))), ('uabi', 3, 'AInv,%s,%s' % (UNREST, HUNGER)), ('ufoo', 0, 5),
        ('urac', 3, 'undead'), ('ubpx', 0, 1), ('ubpy', 0, 2)] + STATS


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Althea Ebonlocke'), ('utip', 3, 'Althea Ebonlocke'),
        ('ides', 3, "Commander of Darkshire's Night Watch. She comes for Mor'Ladim at level 10."),
        ('uico', 3, P + 'BTNTheCaptain.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'human'),
        ('umdl', 3, B1.join(('units', 'human', 'TheCaptain', 'TheCaptain.mdl'))), ('usca', 1, BOSS_SCALE),
        ('ussc', 1, 2.5), ('usnd', 3, 'Captain'),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 100), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'hero'), ('umvs', 0, 300), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    out = [('nbal', BOSS, boss)]
    for wid, base, name, (r, g, b), hp, arm, (wlo, whi), cd, rng, ms in WATCH:
        out.append((base, wid, [
            ('unam', 3, name), ('utip', 3, name), ('ides', 3, "A watchman of Darkshire, hunting Mor'Ladim."),
            ('uabi', 3, ''), ('upgr', 3, ''), ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b),
            ('uhpm', 0, hp), ('udef', 0, arm), ('ua1b', 0, wlo - 1), ('ua1d', 0, 1), ('ua1s', 0, whi - wlo + 1),
            ('ua1c', 2, cd), ('ua1r', 0, rng), ('uacq', 2, 900.0), ('umvs', 0, ms), ('ulev', 0, 5),
            ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]))
    out.append(('nvlw', SARAH, [
        ('unam', 3, 'Sarah Ladimore'), ('utip', 3, 'Sarah Ladimore'), ('ides', 3, "Morgan Ladimore's daughter."),
        ('uabi', 3, 'Avul,Aloc'), ('usca', 1, 1.05), ('umvs', 0, 0)]))
    return out


def w3t_entries():
    lines = ['+%d strength' % TR_STATS[0], '+%d hit points' % TR_STATS[1], '+%d armor' % TR_STATS[2],
             '+%d%% attack speed' % (TR_ASK * 100), '%d%% life steal' % (TR_LSK * 100),
             '+%d movement speed' % TR_STATS[3],
             'Carried by Mor\'Ladim: his spells deal %d%% more, and Unresting lifts him with %d%% of his life'
             % (TR_SPELL * 100, RISE_LIFE2 * 100)]
    body = '|n'.join(lines)
    name = "Sarah's Ring"
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffc0c8e0%s|r' % name), ('utip', 3, '|cffc0c8e0%s|r' % name),
        ('utub', 3, body + '|n|cffc0c8e0The ring Sarah Ladimore laid on her father\'s grave.|r'), ('ides', 3, body),
        ('iabi', 3, ','.join((TR_STR, TR_HP, TR_ARM, TR_AS, TR_LS, TR_MS))),
        ('iico', 3, P + 'BTNRingGreen.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': "Mor'Ladim. Darkshire has put a price on your head, and the Night Watch is coming to collect it.",
    'come': "Watchmen, form ranks! The dead knight walks again - cut him down!",
    'return': "Back from the grave? Then we bury you again. Watch, to arms!",
    'wave2': "Hold the line! Marksmen, aim for the gaps in his armor!",
    'althea': "Enough. Darkshire will not sleep while you walk. I will finish this myself.",
    'holy': "Blessed water from the chapel of Darkshire - get up from that!",
    'rally': "More men, to me! He does not leave this wood!",
    'veng': "For every family in Darkshire you took from us!",
    'withdraw': "He is gone back into the trees. Double the watch tonight.",
    'fall': "Enough... the Watch has bled enough. Go to your daughter, knight.",
    'sarah': "Father... I brought your ring. I forgive you. You can rest now.",
    'ascend': "Sarah... I remember my name. I am Morgan Ladimore - and I am forgiven.",
}

GLOBALS = '''    // ---- Mor'Ladim (morladim.py)
    hashtable ML_HT = null
    group ML_G = null
    group ML_Adds = null
    group ML_Cursed = null
    boolean ML_Spell = false
    trigger ML_TrgBoss = null
    real ML_Clock = 0.0
    unit ML_Cur = null
    integer ML_CntW = 0
    integer ML_Cnt = 0
    location ML_Loc = null
    integer ML_N = 0
    unit array ML_PC
    real array ML_PX
    real array ML_PY
    real array ML_PT
    effect array ML_PF
    integer ML_LN = 0
    lightning array ML_LL
    real array ML_LT
    player ML_TestP = null
    integer ML_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Mor'Ladim (morladim.py): Unresting, Grave Hunger, his spells, the trial of the Night Watch
//  hero keys (ML_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Morgan Ladimore,
//    6 pending ceremony), 1 state clock, 2 Althea, 3 far clock, 4 fight ticks, 5 lines said (bits), 6 stage (1 first
//    watch, 2 second watch, 3 Althea), 7 stage second, 8 Sarah, 10 Unresting ready at (ML_Clock), 11 fallen until,
//    12 times risen, 13 hallowed until, 14/15 where the Watch gathered, 20 bone shield, 21 next shield at, 22 its
//    effect, 23 Bone Armor level given, 30 No Rest ends at, 31 its effect, 40 Morgan's light
//  Althea / watchman keys: 50 Mor'Ladim, 51 phase (Althea: 1, 2 vengeance), 52 wave (1, 2, 3 her rallies)
//  cursed enemies: 60 curse ends at, 61 its effect (group ML_Cursed)
//===========================================================================
function ML_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function ML_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function ML_Won takes unit h returns boolean
    return LoadInteger(ML_HT, GetHandleId(h), 0) == 5
endfunction

function ML_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

// his spells: Sarah's Ring
function ML_SpellK takes unit h returns real
    if UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        return 1.0 + @TR_SPELL@
    endif
    return 1.0
endfunction

function ML_Z takes real x, real y returns real
    call MoveLocation(ML_Loc, x, y)
    return GetLocationZ(ML_Loc)
endfunction

function ML_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function ML_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

// Althea, from afar (the Watch) or in the field
function ML_SayW takes string s returns nothing
    call Msg("|cff9fb8ffAlthea Ebonlocke:|r \"" + s + "\"")
endfunction

function ML_SayA takes unit u, string s returns nothing
    call ML_SayW(s)
    call ML_Float(u, s, 159, 184, 255)
endfunction

function ML_SayS takes unit u, string s returns nothing
    call Msg("|cffffd0e0Sarah Ladimore:|r \"" + s + "\"")
    call ML_Float(u, s, 255, 208, 224)
endfunction

function ML_SayM takes unit u, string s returns nothing
    call Msg("|cffc0c8e0Morgan Ladimore:|r \"" + s + "\"")
    call ML_Float(u, s, 192, 200, 224)
endfunction

// a beam for half a second
function ML_Beam takes string kind, real x1, real y1, real z1, real x2, real y2, real z2 returns nothing
    if ML_LN >= 60 then
        return
    endif
    set ML_LL[ML_LN] = AddLightningEx(kind, true, x1, y1, ML_Z(x1, y1) + z1, x2, y2, ML_Z(x2, y2) + z2)
    set ML_LT[ML_LN] = 0.5
    set ML_LN = ML_LN + 1
endfunction

function ML_Stun takes unit c, unit u returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, '@STUN@')
    call IssueTargetOrder(d, "thunderbolt", u)
    set d = null
endfunction

// d to every foe of c within r of (x, y) but skip
function ML_Area takes unit c, real x, real y, real r, real d, unit skip returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != skip and ML_Foe(u, GetOwningPlayer(c)) then
            set ML_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set ML_Spell = false
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

function ML_Add takes unit c, real x, real y, real t, effect f returns nothing
    if ML_N >= 60 then
        call DestroyEffect(f)
        return
    endif
    set ML_PC[ML_N] = c
    set ML_PX[ML_N] = x
    set ML_PY[ML_N] = y
    set ML_PT[ML_N] = t
    set ML_PF[ML_N] = f
    set ML_N = ML_N + 1
endfunction

// Althea's blessed water lands: it burns, and seals Unresting for a while
function ML_Holy takes unit c, real x, real y returns nothing
    local group g = CreateGroup()
    local unit u
    local real m = 1.0
    if LoadInteger(ML_HT, GetHandleId(c), 51) == 2 then
        set m = @VENG_DMG@
    endif
    call ML_Fx("@HOLY@", x, y, 2.4, 255, 255, 255)
    call ML_Fx("@SPLASH@", x, y, 1.6, 200, 220, 255)
    call GroupEnumUnitsInRange(g, x, y, @HOLY_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if ML_Foe(u, GetOwningPlayer(c)) then
            call UnitDamageTarget(c, u, @HOLY_DMG@ * m, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if GetUnitTypeId(u) == '@HERO@' and ML_Clock >= LoadReal(ML_HT, GetHandleId(u), 11) then
                call SaveReal(ML_HT, GetHandleId(u), 13, ML_Clock + @HALLOW_T@)
                call ML_Float(u, "Hallowed: no Unresting for @HALLOW_I@ s", 200, 220, 255)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// 0.05 s: the clock, the blessed water in flight, the beams
function ML_Fast takes nothing returns nothing
    local integer i = 0
    set ML_Clock = ML_Clock + 0.05
    loop
        exitwhen i >= ML_N
        set ML_PT[i] = ML_PT[i] - 0.05
        if ML_PT[i] <= 0.0 then
            call DestroyEffect(ML_PF[i])
            if GetUnitTypeId(ML_PC[i]) != 0 and GetWidgetLife(ML_PC[i]) > 0.405 then
                call ML_Holy(ML_PC[i], ML_PX[i], ML_PY[i])
            endif
            set ML_N = ML_N - 1
            set ML_PC[i] = ML_PC[ML_N]
            set ML_PX[i] = ML_PX[ML_N]
            set ML_PY[i] = ML_PY[ML_N]
            set ML_PT[i] = ML_PT[ML_N]
            set ML_PF[i] = ML_PF[ML_N]
            set ML_PC[ML_N] = null
            set ML_PF[ML_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= ML_LN
        set ML_LT[i] = ML_LT[i] - 0.05
        if ML_LT[i] <= 0.0 then
            call DestroyLightning(ML_LL[i])
            set ML_LN = ML_LN - 1
            set ML_LL[i] = ML_LL[ML_LN]
            set ML_LT[i] = ML_LT[ML_LN]
            set ML_LL[ML_LN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- Unresting
function ML_Fall takes unit h returns nothing
    local integer k = GetHandleId(h)
    local real cd = @UNREST_CD@
    if GetUnitAbilityLevel(h, '@UNREST2@') > 0 then
        set cd = @UNREST_CD2@
    endif
    call SaveReal(ML_HT, k, 11, ML_Clock + @FALL_T@)
    call SaveReal(ML_HT, k, 10, ML_Clock + @FALL_T@ + cd)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    if @A_DEATH@ >= 0 then
        call SetUnitAnimationByIndex(h, @A_DEATH@)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@FALLFX@", h, "origin"))
    call ML_Float(h, "Unresting", 190, 200, 255)
endfunction

function ML_Rise takes unit h returns nothing
    local integer k = GetHandleId(h)
    local real f = @RISE_LIFE@
    local integer n = LoadInteger(ML_HT, k, 12)
    if UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        set f = @RISE_LIFE2@
    endif
    call SaveReal(ML_HT, k, 11, 0.0)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    if GetWidgetLife(h) < BlzGetUnitMaxHP(h) * f then
        call SetWidgetLife(h, BlzGetUnitMaxHP(h) * f)
    endif
    if n < @RISE_MAX@ then
        call SaveInteger(ML_HT, k, 12, n + 1)
        call SetHeroStr(h, GetHeroStr(h, false) + @RISE_STR@, true)
        call ML_Float(h, "+@RISE_STR@ strength (" + I2S((n + 1) * @RISE_STR@) + ")", 255, 90, 90)
    endif
    if @A_RISE@ >= 0 then
        call SetUnitAnimationByIndex(h, @A_RISE@)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@RISEFX@", h, "origin"))
    if ML_Won(h) then
        call ML_Fx("@HOLY@", GetUnitX(h), GetUnitY(h), 3.0, 220, 225, 255)
        call ML_Area(h, GetUnitX(h), GetUnitY(h), @FORGIVE_R@, (@FORGIVE_DMG@ + @FORGIVE_K@ * ML_Str(h)) * ML_SpellK(h), null)
    endif
endfunction

//---------------------------------------------------------------- spells
function ML_CastQ takes unit c, unit t returns nothing
    local real d
    local real before
    if t == null or GetWidgetLife(t) <= 0.405 then
        return
    endif
    set d = (@Q0@ + @Q1@ * GetUnitAbilityLevel(c, '@Q@') + @Q_K@ * ML_Str(c)) * ML_SpellK(c)
    set before = GetWidgetLife(t)
    set ML_Spell = true
    call UnitDamageTarget(c, t, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set ML_Spell = false
    set before = before - RMaxBJ(GetWidgetLife(t), 0.0)
    if before > 0.0 then
        call SetWidgetLife(c, GetWidgetLife(c) + before * @Q_HEAL@)
    endif
    call ML_Beam("DRAL", GetUnitX(t), GetUnitY(t), 60.0, GetUnitX(c), GetUnitY(c), 60.0)
    call DestroyEffect(AddSpecialEffectTarget("@COILFX@", t, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("@VAMPFX@", c, "origin"))
endfunction

function ML_CastW takes unit c returns nothing
    local group g = CreateGroup()
    local unit u
    local integer k
    local real d = (@W0@ + @W1@ * GetUnitAbilityLevel(c, '@W@') + @W_K@ * ML_Str(c)) * ML_SpellK(c)
    call ML_Fx("@HOWLFX@", GetUnitX(c), GetUnitY(c), 1.5, 140, 120, 200)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @W_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if ML_Foe(u, GetOwningPlayer(c)) then
            set ML_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set ML_Spell = false
            if GetWidgetLife(u) > 0.405 then
                set k = GetHandleId(u)
                call SaveReal(ML_HT, k, 60, ML_Clock + @W_T@)
                if LoadEffectHandle(ML_HT, k, 61) == null then
                    call SaveEffectHandle(ML_HT, k, 61, AddSpecialEffectTarget("@CURSEFX@", u, "overhead"))
                endif
                call GroupAddUnit(ML_Cursed, u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function ML_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    call SaveReal(ML_HT, k, 30, ML_Clock + @R_T@)
    if LoadEffectHandle(ML_HT, k, 31) == null then
        call SaveEffectHandle(ML_HT, k, 31, AddSpecialEffectTarget("@FRENZYFX@", c, "chest"))
    endif
    call ML_Fx("@RISEFX@", GetUnitX(c), GetUnitY(c), 1.5, 255, 80, 80)
    call ML_Float(c, "No Rest for the Wicked", 255, 90, 90)
endfunction

function ML_EndR takes unit h, boolean burst returns nothing
    local integer k = GetHandleId(h)
    local real x = GetUnitX(h)
    local real y = GetUnitY(h)
    call SaveReal(ML_HT, k, 30, 0.0)
    if LoadEffectHandle(ML_HT, k, 31) != null then
        call DestroyEffect(LoadEffectHandle(ML_HT, k, 31))
        call RemoveSavedHandle(ML_HT, k, 31)
    endif
    if burst then
        if @A_SPIN@ >= 0 then
            call SetUnitAnimationByIndex(h, @A_SPIN@)
        endif
        call ML_Fx("@COILFX@", x, y, 3.0, 255, 120, 120)
        call ML_Fx("@STOMP@", x, y, 1.4, 160, 140, 220)
        call ML_Area(h, x, y, @R_R@, (@R_DMG@ + @R_K@ * ML_Str(h)) * ML_SpellK(h), null)
    endif
endfunction

function ML_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if GetUnitTypeId(c) == '@HERO@' then
        if id == '@Q@' then
            call ML_CastQ(c, GetSpellTargetUnit())
        elseif id == '@W@' then
            call ML_CastW(c)
        elseif id == '@R@' then
            call ML_CastR(c)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------- damage
function ML_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // Althea: only Mor'Ladim hurts her (a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(ML_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (ML_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        set h = null
    endif
    // Curse of Duskwood: the cursed deal less
    if s != null and ML_Clock < LoadReal(ML_HT, GetHandleId(s), 60) then
        call BlzSetEventDamage(GetEventDamage() * (1.0 - @W_CURSE@))
    endif
    set s = null
    set v = null
endfunction

// the bone shield, No Rest, Unresting; his life steal and cleave
function ML_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local real sh
    local real ls
    local integer k
    if GetUnitTypeId(v) == '@HERO@' and d > 0.0 and not IsUnitIllusion(v) then
        set k = GetHandleId(v)
        if ML_Clock < LoadReal(ML_HT, k, 11) then
            call BlzSetEventDamage(0.0)
            set d = 0.0
        else
            set sh = LoadReal(ML_HT, k, 20)
            if sh > 0.0 then
                if sh >= d then
                    set sh = sh - d
                    set d = 0.0
                else
                    set d = d - sh
                    set sh = 0.0
                endif
                call SaveReal(ML_HT, k, 20, sh)
                call BlzSetEventDamage(d)
            endif
            if d > 0.0 and d > GetWidgetLife(v) - 0.405 then
                if ML_Clock < LoadReal(ML_HT, k, 30) then
                    call BlzSetEventDamage(RMaxBJ(GetWidgetLife(v) - 1.0, 0.0))
                elseif (GetUnitAbilityLevel(v, '@UNREST@') > 0 or GetUnitAbilityLevel(v, '@UNREST2@') > 0) and ML_Clock >= LoadReal(ML_HT, k, 10) and ML_Clock >= LoadReal(ML_HT, k, 13) then
                    call BlzSetEventDamage(0.0)
                    call ML_Fall(v)
                endif
            endif
        endif
    endif
    set d = GetEventDamage()
    if GetUnitTypeId(s) == '@HERO@' and d > 0.0 and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not ML_Spell and IsUnitEnemy(v, GetOwningPlayer(s)) then
        set ls = @HUNGER_LS@
        if ML_Clock < LoadReal(ML_HT, GetHandleId(s), 30) then
            set ls = ls + @R_LS@
            if not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
                call ML_Area(s, GetUnitX(v), GetUnitY(v), @R_CLEAVE_R@, d * @R_CLEAVE@, v)
            endif
        endif
        call SetWidgetLife(s, GetWidgetLife(s) + d * ls)
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- the trial of the Night Watch
function ML_Spot takes unit h, real d returns location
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

function ML_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(ML_HT, GetHandleId(u), 50) == ML_Cur then
        call GroupRemoveUnit(ML_Adds, u)
        call FlushChildHashtable(ML_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function ML_ClearAdds takes unit h returns nothing
    set ML_Cur = h
    call ForGroup(ML_Adds, function ML_ClearEach)
endfunction

function ML_CountEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(ML_HT, GetHandleId(u), 50) == ML_Cur and LoadInteger(ML_HT, GetHandleId(u), 52) == ML_CntW and GetWidgetLife(u) > 0.405 then
        set ML_Cnt = ML_Cnt + 1
    endif
    set u = null
endfunction

function ML_Count takes unit h, integer wave returns integer
    set ML_Cur = h
    set ML_CntW = wave
    set ML_Cnt = 0
    call ForGroup(ML_Adds, function ML_CountEach)
    return ML_Cnt
endfunction

function ML_AddUnit takes unit h, integer id, real x, real y, integer wave returns nothing
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
    call SaveUnitHandle(ML_HT, GetHandleId(n), 50, h)
    call SaveInteger(ML_HT, GetHandleId(n), 52, wave)
    call GroupAddUnit(ML_Adds, n)
    call DestroyEffect(AddSpecialEffectTarget("@ARRIVEFX@", n, "origin"))
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', @ADD_LIFE@)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function ML_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(ML_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null then
        call GroupRemoveUnit(ML_Adds, u)
        call FlushChildHashtable(ML_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

// a watch of n guards and m marksmen in a ring around (x, y)
function ML_Watch takes unit h, real x, real y, integer n, integer m, integer wave returns nothing
    local integer i = 0
    local real a
    loop
        exitwhen i >= n + m
        set a = 6.2832 * i / (n + m) + 0.4
        if i < n then
            call ML_AddUnit(h, '@GUARD@', x + 220.0 * Cos(a), y + 220.0 * Sin(a), wave)
        else
            call ML_AddUnit(h, '@MARKSMAN@', x + 320.0 * Cos(a), y + 320.0 * Sin(a), wave)
        endif
        set i = i + 1
    endloop
endfunction

function ML_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = ML_Spot(h, 450.0)
    call SaveInteger(ML_HT, k, 0, 2)
    call SaveReal(ML_HT, k, 3, 0.0)
    call SaveInteger(ML_HT, k, 4, 0)
    call SaveInteger(ML_HT, k, 5, 0)
    call SaveInteger(ML_HT, k, 6, 1)
    call SaveInteger(ML_HT, k, 7, 0)
    call SaveReal(ML_HT, k, 14, GetLocationX(l))
    call SaveReal(ML_HT, k, 15, GetLocationY(l))
    call RemoveSavedHandle(ML_HT, k, 2)
    call ML_Watch(h, GetLocationX(l), GetLocationY(l), @GUARDS_1@, 0, 1)
    call ML_Fx("@FLAREFX@", GetLocationX(l), GetLocationY(l), 1.5, 200, 220, 255)
    call PingMinimap(GetLocationX(l), GetLocationY(l), 4.0)
    call Msg("|cff9fb8ffThe Night Watch|r of Darkshire hunts " + GetPlayerName(GetOwningPlayer(h)) + "'s Mor'Ladim. Only Mor'Ladim can wound Althea Ebonlocke.")
    if again then
        call ML_SayW("@L_RETURN@")
    else
        call ML_SayW("@L_COME@")
    endif
    call RemoveLocation(l)
    set l = null
endfunction

function ML_Althea takes unit h, integer s returns nothing
    local integer k = GetHandleId(h)
    local real x = LoadReal(ML_HT, k, 14)
    local real y = LoadReal(ML_HT, k, 15)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
    call SaveUnitHandle(ML_HT, GetHandleId(e), 50, h)
    call SaveInteger(ML_HT, GetHandleId(e), 51, 1)
    call TriggerRegisterUnitEvent(ML_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveUnitHandle(ML_HT, k, 2, e)
    call SaveInteger(ML_HT, k, 6, 3)
    call SaveInteger(ML_HT, k, 7, s)
    call ML_Fx("@ARRIVEFX@", x, y, 2.0, 255, 255, 255)
    call ML_Fx("@FLAREFX@", x, y, 2.0, 200, 220, 255)
    call PingMinimap(x, y, 4.0)
    call ML_SayA(e, "@L_ALTHEA@")
    call IssueTargetOrder(e, "attack", h)
    set e = null
endfunction

function ML_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(ML_HT, k, 2)
    call ML_SayW("@L_WITHDRAW@")
    if e != null and GetUnitTypeId(e) != 0 then
        call ML_Fx("@FLAREFX@", GetUnitX(e), GetUnitY(e), 1.5, 200, 220, 255)
        call FlushChildHashtable(ML_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call ML_ClearAdds(h)
    call RemoveSavedHandle(ML_HT, k, 2)
    call SaveInteger(ML_HT, k, 0, 3)
    call SaveReal(ML_HT, k, 1, @REST@)
    call Msg("|cff9fb8ffThe Night Watch withdraws|r (" + why + "). It comes back for " + GetPlayerName(GetOwningPlayer(h)) + "'s Mor'Ladim in @REST_I@ seconds.")
    set e = null
endfunction

function ML_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    local location l = ML_Spot(h, 150.0)
    local unit g = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), '@SARAH@', GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(ML_HT, k, 8, g)
    call SaveInteger(ML_HT, k, 0, 4)
    call SaveReal(ML_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call ML_Fx("@HOLY@", GetUnitX(h), GetUnitY(h), 2.0, 220, 225, 255)
    call DestroyEffect(AddSpecialEffectTarget("@RESFX@", g, "origin"))
    call ML_SayS(g, "@L_SARAH@")
    call RemoveLocation(l)
    set l = null
    set g = null
endfunction

function ML_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local unit g = LoadUnitHandle(ML_HT, k, 8)
    local item it
    call SaveInteger(ML_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    if g != null then
        call DestroyEffect(AddSpecialEffect("@RESFX@", GetUnitX(g), GetUnitY(g)))
        call RemoveUnit(g)
        call RemoveSavedHandle(ML_HT, k, 8)
    endif
    call UnitRemoveAbility(h, '@UNREST@')
    call UnitAddAbility(h, '@UNREST2@')
    call UnitMakeAbilityPermanent(h, true, '@UNREST2@')
    call BlzSetHeroProperName(h, "@WON_PROPER@")
    call BlzSetUnitName(h, "@WON_NAME@")
    call SetUnitVertexColor(h, 225, 230, 255, 255)
    if LoadEffectHandle(ML_HT, k, 40) == null then
        call SaveEffectHandle(ML_HT, k, 40, AddSpecialEffectTarget("@WONFX@", h, "origin"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@RESFX@", h, "origin"))
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call ML_SayM(h, "@L_ASCEND@")
    call Msg("|cffc0c8e0The curse is lifted!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Mor'Ladim is |cffc0c8e0Morgan Ladimore, the Forgiven Knight|r: Unresting every @UNREST_CD2_I@ seconds and he rises in a burst of light, and Sarah's Ring.")
    set it = null
    set g = null
endfunction

function ML_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(ML_HT, GetHandleId(e), 50)
    call ML_SayA(e, "@L_FALL@")
    call ML_Fx("@HOLY@", GetUnitX(e), GetUnitY(e), 2.5, 220, 225, 255)
    call FlushChildHashtable(ML_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(ML_HT, GetHandleId(h), 2)
        call ML_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 and LoadReal(ML_HT, GetHandleId(h), 11) <= 0.0 then
            call ML_Ceremony(h)
        else
            call SaveInteger(ML_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// half life: the Watch's vengeance
function ML_Vengeance takes unit e returns nothing
    call SaveInteger(ML_HT, GetHandleId(e), 51, 2)
    call BlzSetUnitBaseDamage(e, R2I(I2R(BlzGetUnitBaseDamage(e, 0)) * @VENG_DMG@), 0)
    call BlzSetUnitAttackCooldown(e, BlzGetUnitAttackCooldown(e, 0) / @VENG_AS@, 0)
    call SetUnitVertexColor(e, 200, 215, 255, 255)
    call DestroyEffect(AddSpecialEffectTarget("@INNERFX@", e, "overhead"))
    call ML_SayA(e, "@L_VENG@")
endfunction

// one tick (0.25 s) of the hunt
function ML_Fight takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(ML_HT, k, 4) + 1
    local integer said = LoadInteger(ML_HT, k, 5)
    local integer stage = LoadInteger(ML_HT, k, 6)
    local integer st0 = LoadInteger(ML_HT, k, 7)
    local unit e = LoadUnitHandle(ML_HT, k, 2)
    local integer s
    local integer s3
    local integer every = @HOLY_EVERY@
    local boolean near
    local effect f
    call SaveInteger(ML_HT, k, 4, t)
    // the far rule: from Althea once she is here, else from where the Watch gathered
    if stage == 3 and e != null and GetUnitTypeId(e) != 0 then
        set near = IsUnitInRange(h, e, @FAR_R@)
    else
        set near = IsUnitInRangeXY(h, LoadReal(ML_HT, k, 14), LoadReal(ML_HT, k, 15), @FAR_R@)
    endif
    if near then
        call SaveReal(ML_HT, k, 3, 0.0)
    else
        call SaveReal(ML_HT, k, 3, LoadReal(ML_HT, k, 3) + 0.25)
        if LoadReal(ML_HT, k, 3) >= @FAR_TIME@ then
            call ML_Withdraw(h, "Mor'Ladim fled")
            set e = null
            return
        endif
    endif
    if ModuloInteger(t, 4) != 0 then
        set e = null
        return
    endif
    set s = t / 4
    if stage == 1 then
        if s >= @WAVE_T@ or (s >= @WAVE_MIN@ and ML_Count(h, 1) == 0) then
            call ML_Watch(h, LoadReal(ML_HT, k, 14), LoadReal(ML_HT, k, 15), @GUARDS_2@, @MARKS_2@, 2)
            call SaveInteger(ML_HT, k, 6, 2)
            call SaveInteger(ML_HT, k, 7, s)
            call ML_SayW("@L_WAVE2@")
        endif
    elseif stage == 2 then
        if s >= st0 + @WAVE_T@ or (s >= st0 + @WAVE_MIN@ and ML_Count(h, 2) == 0) then
            call ML_Althea(h, s)
        endif
    elseif e != null and GetUnitTypeId(e) != 0 and GetWidgetLife(e) > 0.405 then
        set s3 = s - st0
        if LoadInteger(ML_HT, GetHandleId(e), 51) == 1 and GetWidgetLife(e) <= BlzGetUnitMaxHP(e) * @VENG_AT@ then
            call ML_Vengeance(e)
        endif
        if LoadInteger(ML_HT, GetHandleId(e), 51) == 2 then
            set every = @HOLY_EVERY2@
        endif
        // blessed water on his spot
        if ModuloInteger(s3 + @HOLY_OFFSET@, every) == 0 then
            set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
            call BlzSetSpecialEffectScale(f, @HOLY_R@ / 100.0)
            call BlzSetSpecialEffectColor(f, 160, 200, 255)
            call ML_Add(e, GetUnitX(h), GetUnitY(h), @HOLY_DELAY@, f)
            if BlzBitAnd(said, 1) == 0 then
                set said = said + 1
                call ML_SayA(e, "@L_HOLY@")
            endif
        endif
        // her shield, if he is close
        if ModuloInteger(s3 + @SLAM_OFFSET@, @SLAM_EVERY@) == 0 and IsUnitInRange(h, e, @SLAM_R@) and LoadReal(ML_HT, k, 11) <= 0.0 then
            call DestroyEffect(AddSpecialEffectTarget("@SLAMFX@", h, "chest"))
            call UnitDamageTarget(e, h, @SLAM_DMG@, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_METAL_HEAVY_BASH)
            if GetWidgetLife(h) > 0.405 then
                call ML_Stun(e, h)
            endif
        endif
        // more of the Watch
        if s3 >= @RALLY_OFFSET@ and ModuloInteger(s3 - @RALLY_OFFSET@, @RALLY_EVERY@) == 0 then
            call ML_Watch(h, GetUnitX(e), GetUnitY(e), 2, 0, 3)
            if BlzBitAnd(said, 2) == 0 then
                set said = said + 2
                call ML_SayA(e, "@L_RALLY@")
            endif
        endif
        if ModuloInteger(t, 8) == 0 and GetUnitCurrentOrder(e) != OrderId("attack") then
            call IssueTargetOrder(e, "attack", h)
        endif
    endif
    call SaveInteger(ML_HT, k, 5, said)
    set e = null
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Mor'Ladim
function ML_Bone takes unit h, boolean alive returns nothing
    local integer k = GetHandleId(h)
    local integer lv = GetUnitAbilityLevel(h, '@E@')
    local real sh
    if lv != LoadInteger(ML_HT, k, 23) then
        if LoadInteger(ML_HT, k, 23) == 0 then
            call UnitAddAbility(h, '@ARMOR@')
            call UnitMakeAbilityPermanent(h, true, '@ARMOR@')
        endif
        call SetUnitAbilityLevel(h, '@ARMOR@', lv)
        call SaveInteger(ML_HT, k, 23, lv)
    endif
    if lv > 0 and alive and ML_Clock >= LoadReal(ML_HT, k, 21) then
        call SaveReal(ML_HT, k, 20, @E0@ + @E1@ * lv + @E_K@ * ML_Str(h))
        call SaveReal(ML_HT, k, 21, ML_Clock + @E_EVERY@)
    endif
    set sh = LoadReal(ML_HT, k, 20)
    if not alive and sh > 0.0 then
        call SaveReal(ML_HT, k, 20, 0.0)
        set sh = 0.0
    endif
    if sh > 0.0 and LoadEffectHandle(ML_HT, k, 22) == null then
        call SaveEffectHandle(ML_HT, k, 22, AddSpecialEffectTarget("@BONEFX@", h, "chest"))
    elseif sh <= 0.0 and LoadEffectHandle(ML_HT, k, 22) != null then
        call DestroyEffect(LoadEffectHandle(ML_HT, k, 22))
        call RemoveSavedHandle(ML_HT, k, 22)
    endif
endfunction

function ML_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(ML_HT, k, 0)
    local real t
    local boolean alive = GetWidgetLife(h) > 0.405
    local boolean fallen = LoadReal(ML_HT, k, 11) > 0.0
    if fallen and ML_Clock >= LoadReal(ML_HT, k, 11) then
        call ML_Rise(h)
        set fallen = false
    endif
    call ML_Bone(h, alive)
    // No Rest for the Wicked ends
    if LoadReal(ML_HT, k, 30) > 0.0 and (ML_Clock >= LoadReal(ML_HT, k, 30) or not alive) then
        call ML_EndR(h, alive)
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(ML_HT, k, 1) - 0.25
        call SaveReal(ML_HT, k, 1, t)
        if t <= 0.0 and alive and not fallen then
            call ML_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call ML_Withdraw(h, "Mor'Ladim fell for good")
        else
            call ML_Fight(h)
        endif
    elseif st == 4 then
        set t = LoadReal(ML_HT, k, 1) - 0.25
        call SaveReal(ML_HT, k, 1, t)
        if t <= 0.0 then
            call ML_Ascend(h)
        endif
    elseif st == 6 and alive and not fallen then
        call ML_Ceremony(h)
    endif
    set h = null
endfunction

function ML_CursedEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or ML_Clock >= LoadReal(ML_HT, k, 60) then
        if LoadEffectHandle(ML_HT, k, 61) != null then
            call DestroyEffect(LoadEffectHandle(ML_HT, k, 61))
            call RemoveSavedHandle(ML_HT, k, 61)
        endif
        call RemoveSavedReal(ML_HT, k, 60)
        call GroupRemoveUnit(ML_Cursed, u)
    endif
    set u = null
endfunction

function ML_Tick takes nothing returns nothing
    call ForGroup(ML_G, function ML_HeroEach)
    call ForGroup(ML_Adds, function ML_AddEach)
    call ForGroup(ML_Cursed, function ML_CursedEach)
endfunction

function ML_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(ML_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(ML_HT, GetHandleId(h), 0, 1)
        call SaveReal(ML_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff9fb8ffAlthea Ebonlocke:|r \"@L_WARN@\"|n|cff9fb8ffIn @WARN_I@ seconds the Night Watch comes for Mor'Ladim. Only Mor'Ladim can wound Althea.|r")
    endif
    set h = null
endfunction

function ML_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, ML_G) then
        call GroupAddUnit(ML_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set ML_TestP first
function ML_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(ML_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == ML_TestP and GetWidgetLife(h) > 0.405 and LoadReal(ML_HT, GetHandleId(h), 11) <= 0.0 then
        if ML_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call ML_Start(h, false)
        elseif ML_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call ML_Withdraw(h, "test")
            endif
            call ML_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function ML_TestTrial takes nothing returns nothing
    set ML_TestMode = 1
    call ForGroup(ML_G, function ML_TestEach)
endfunction

function ML_TestAscend takes nothing returns nothing
    set ML_TestMode = 2
    call ForGroup(ML_G, function ML_TestEach)
endfunction

function ML_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set ML_HT = InitHashtable()
    set ML_G = CreateGroup()
    set ML_Adds = CreateGroup()
    set ML_Cursed = CreateGroup()
    set ML_Loc = Location(0.0, 0.0)
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function ML_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function ML_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function ML_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function ML_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function ML_OnLevel)
    set ML_TrgBoss = CreateTrigger()
    call TriggerAddAction(ML_TrgBoss, function ML_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function ML_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function ML_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def seq_names(data):
    import struct
    pos = 4
    while data and pos + 8 <= len(data):
        tag, size = data[pos:pos + 4], struct.unpack_from('<I', data, pos + 4)[0]
        if tag == b'SEQS':
            body = data[pos + 8:pos + 8 + size]
            return [body[i:i + 80].split(b'\0')[0].decode('latin1') for i in range(0, size, 132)]
        pos += 8 + size
    return []


def anims(seqs):
    """{key: sequence index or -1} from the model's sequence names"""
    low = [s.lower() for s in seqs]

    def ix(name):
        return low.index(name) if name in low else -1
    return {'death': ix('death'), 'rise': ix('spell slam'), 'spin': ix('attack walk and spin')}


def jass(anim=None):
    import azshara
    anim = anim or {'death': -1, 'rise': -1, 'spin': -1}
    lin = lambda t: ('%.1f' % (2 * t[0] - t[1]), '%.1f' % (t[1] - t[0]))
    rep = {
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@STUN@': STUN,
        '@UNREST@': UNREST, '@UNREST2@': UNREST2, '@ARMOR@': ARMOR, '@BOSS@': BOSS, '@GUARD@': GUARD,
        '@MARKSMAN@': MARKSMAN, '@SARAH@': SARAH, '@TROPHY@': TROPHY,
        '@WON_NAME@': WON_NAME, '@WON_PROPER@': WON_PROPER,
        '@A_DEATH@': str(anim['death']), '@A_RISE@': str(anim['rise']), '@A_SPIN@': str(anim['spin']),
        '@TR_SPELL@': '%.2f' % TR_SPELL,
        '@FALL_T@': '%.1f' % FALL_T, '@RISE_LIFE@': '%.2f' % RISE_LIFE, '@RISE_LIFE2@': '%.2f' % RISE_LIFE2,
        '@RISE_STR@': str(RISE_STR), '@RISE_MAX@': str(RISE_MAX),
        '@UNREST_CD@': '%.1f' % UNREST_CD, '@UNREST_CD2@': '%.1f' % UNREST_CD2, '@UNREST_CD2_I@': '%d' % UNREST_CD2,
        '@FORGIVE_DMG@': '%.1f' % FORGIVE_DMG, '@FORGIVE_K@': '%.2f' % FORGIVE_K, '@FORGIVE_R@': '%.1f' % FORGIVE_R,
        '@HUNGER_LS@': '%.2f' % HUNGER_LS,
        '@Q0@': lin(Q_DMG)[0], '@Q1@': lin(Q_DMG)[1], '@Q_K@': '%.2f' % Q_K, '@Q_HEAL@': '%.2f' % Q_HEAL,
        '@W0@': lin(W_DMG)[0], '@W1@': lin(W_DMG)[1], '@W_K@': '%.2f' % W_K, '@W_R@': '%.1f' % W_R,
        '@W_T@': '%.1f' % W_T, '@W_CURSE@': '%.2f' % W_CURSE,
        '@E0@': lin(E_SH)[0], '@E1@': lin(E_SH)[1], '@E_K@': '%.2f' % E_K, '@E_EVERY@': '%.1f' % E_EVERY,
        '@R_T@': '%.1f' % R_T, '@R_CLEAVE@': '%.2f' % R_CLEAVE, '@R_CLEAVE_R@': '%.1f' % R_CLEAVE_R,
        '@R_LS@': '%.2f' % R_LS, '@R_DMG@': '%.1f' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@GUARDS_1@': str(GUARDS_1), '@GUARDS_2@': str(GUARDS_2), '@MARKS_2@': str(MARKS_2),
        '@WAVE_T@': str(WAVE_T), '@WAVE_MIN@': str(WAVE_MIN), '@ADD_LIFE@': '%.1f' % ADD_LIFE,
        '@HOLY_EVERY@': str(HOLY_EVERY), '@HOLY_EVERY2@': str(HOLY_EVERY2), '@HOLY_OFFSET@': str(HOLY_OFFSET),
        '@HOLY_DELAY@': '%.2f' % HOLY_DELAY, '@HOLY_DMG@': '%.1f' % HOLY_DMG, '@HOLY_R@': '%.1f' % HOLY_R,
        '@HALLOW_T@': '%.1f' % HALLOW_T, '@HALLOW_I@': '%d' % HALLOW_T,
        '@SLAM_EVERY@': str(SLAM_EVERY), '@SLAM_OFFSET@': str(SLAM_OFFSET), '@SLAM_DMG@': '%.1f' % SLAM_DMG,
        '@SLAM_R@': '%.1f' % SLAM_R, '@RALLY_EVERY@': str(RALLY_EVERY), '@RALLY_OFFSET@': str(RALLY_OFFSET),
        '@VENG_AT@': '%.2f' % VENG_AT, '@VENG_AS@': '%.2f' % VENG_AS, '@VENG_DMG@': '%.2f' % VENG_DMG,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@HOLY@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
        '@SPLASH@': _fx('Abilities', 'Spells', 'Other', 'CrushingWave', 'CrushingWaveDamage.mdl'),
        '@FALLFX@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
        '@RISEFX@': _fx('Abilities', 'Spells', 'Undead', 'RaiseSkeletonWarrior', 'RaiseSkeleton.mdl'),
        '@COILFX@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
        '@VAMPFX@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
        '@HOWLFX@': _fx('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
        '@CURSEFX@': _fx('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
        '@FRENZYFX@': _fx('Abilities', 'Spells', 'Undead', 'UnholyFrenzy', 'UnholyFrenzyTarget.mdl'),
        '@BONEFX@': _fx('Abilities', 'Spells', 'Undead', 'FrostArmor', 'FrostArmorTarget.mdl'),
        '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@SLAMFX@': _fx('Abilities', 'Spells', 'Human', 'StormBolt', 'StormBoltMissile.mdl'),
        '@INNERFX@': _fx('Abilities', 'Spells', 'Human', 'InnerFire', 'InnerFireTarget.mdl'),
        '@FLAREFX@': _fx('Abilities', 'Spells', 'Human', 'Flare', 'FlareCaster.mdl'),
        '@ARRIVEFX@': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportTarget.mdl'),
        '@RESFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        '@WONFX@': _fx('Abilities', 'Spells', 'Other', 'GeneralAuraTarget', 'GeneralAuraTarget.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
