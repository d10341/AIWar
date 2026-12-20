"""Jan-xi (H0JX), reworked 2026-12-09 (batch 4 of the hero upgrades: a solo hero with a trial).
heroes6.py carries his model (Lazyman) and Hall of Legends II button; this module holds his spells, his innate, the
trial of the Vaults (Qin-xi, his twin construct) and its trophy.  It replaces both his MapGen kit (Titan Strike, Stomp,
Mogu Might, Devastating Arc) and the AI Commander layer's bulwark kit (Titan Hide, Mogu Retribution, Stone Stance,
Colossus), which cm_layer no longer carries.

Lore: Jan-xi and Qin-xi are the two stone constructs that guard the Emperor's will in the Mogu'shan Vaults.  The
rivalry between them in the trial is this map's own telling.

Innate - Titan Construct (A0W6): attacks hurt him TITAN_DR less; every TITAN_EVERY-th attack is a Titan Strike (the
  model's Gaint Strike): TITAN_DMG + TITAN_K x strength to every enemy within TITAN_R of the target, armor -SUNDER_ARM
  for SUNDER_T s.
Spells (Q/W/E 3 levels, R 1):
  Q Devastating Combo (A0W1, Channel, unit target): three swings - front, left, right (the model's Devastating
    Front / Left / Right) - each Q_DMG + Q_K x strength to the enemies in a Q_R cone, armor -SUNDER_ARM.  Moving
    breaks the combo.  As the Will of the Emperor a fourth swing spins all around him.
  W Stomp (A0W2, Channel, no target): W_DMG + W_K x strength to every enemy within W_R, stunned W_STUN s.
  E Magnetic Armor (A0W3, Channel, no target): every enemy within E_R is magnetized for E_T s - pulled back when
    it gets more than E_LEASH from him, and he takes E_DR less damage from it.
  R Titan Gas (A0W4, Channel, no target): R_T s of burning gas around him: every second R_DMG + R_K x strength to
    every enemy within R_R; he deals R_DMGK more damage and attacks R_AS faster (A0W8).
Level 10 - the trial of the Vaults: a warning, then Qin-xi (n1W1, his own model tinted blue) comes for him.  Only
Jan-xi can hurt it (a computer player: any of its units).  Every BC_EVERY s Qin-xi stops and swings its own combo:
three marked arcs, front / left / right - only the space behind it is safe.  Every GOLEM_EVERY s a golem of the
Vaults wakes: Rage (fast and fierce), Strength (huge), Courage (while it stands Qin-xi takes COURAGE_DR less).  At
GAS_AT of its life Qin-xi fills the arena with Titan Gas (BGAS_DMG a second within BGAS_R) and attacks faster.  If
Jan-xi dies or runs more than FAR_R away for FAR_TIME s, Qin-xi withdraws and returns REST s later.  Win: Jan-xi,
Will of the Emperor - a fourth swing in the combo, and the Core of the Emperor's Will (I1W1).
"""
from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0JX', 'h0H0'
Q, W, E, R = 'A0W1', 'A0W2', 'A0W3', 'A0W4'
STUN, INNATE, SUNDER, GAS_AS = 'A0W5', 'A0W6', 'A0W7', 'A0W8'
TR_STR, TR_HP, TR_ARM, TR_AS, TR_LS, TR_MS = 'A0WD', 'A0WE', 'A0WF', 'A0WG', 'A0WH', 'A0WI'
BOSS, G_RAGE, G_STR, G_COUR, TROPHY = 'n1W1', 'n1W2', 'n1W3', 'n1W4', 'I1W1'
MODEL = 'war3mapImported' + B1 + 'Jan-xi.mdl'

# ---- numbers
TITAN_DR, TITAN_EVERY, TITAN_DMG, TITAN_K, TITAN_R = 0.20, 4, 50.0, 1.0, 250.0
SUNDER_ARM, SUNDER_T = 5, 6.0
Q_DMG, Q_K, Q_R, Q_CD, Q_MANA, Q_RANGE = (120, 190, 260), 0.6, 400.0, 10, (90, 100, 110), 250.0
Q_TIME, Q_SCALE = 2.9, 1.5                    # the channel; the swings play 1.5 times as fast
W_DMG, W_K, W_R, W_STUN, W_CD, W_MANA = (160, 260, 360), 1.0, 350.0, (1.25, 1.5, 1.75), 10, (80, 90, 100)
E_R, E_T, E_LEASH, E_PULL, E_DR, E_CD, E_MANA = 500.0, (6, 7, 8), 400.0, 500.0, (0.20, 0.30, 0.40), (16, 14, 12), 75
R_T, R_R, R_DMG, R_K, R_DMGK, R_AS, R_CD, R_MANA = 12.0, 800.0, 100.0, 0.5, 0.50, 0.30, 90, 175
WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_SCALE, BOSS_TINT = 10000, 8, (100, 120), 2.0, 1.4, (110, 170, 255)
BC_EVERY, BC_FIRST, BC_DMG, BC_R = 10, 4, 280.0, 450.0          # Qin-xi's combo: hits 1.2 / 2.0 / 2.8 s after the marks
GOLEM_EVERY, GOLEM_EVERY2, GOLEM_FIRST, GOLEM_LIFE = 20, 15, 8, 60.0
COURAGE_DR = 0.50
GAS_AT, BGAS_R, BGAS_DMG, BGAS_AS = 0.50, 1200.0, 40.0, 1.3
# (base, id, name, tint, life, armor, damage lo-hi, cooldown, speed, scale)
GOLEMS = [('ngst', G_RAGE, 'Golem of Rage', (255, 90, 60), 1200, 3, (45, 55), 1.0, 320, 1.1),
          ('nwrg', G_STR, 'Golem of Strength', (230, 190, 110), 2500, 10, (60, 75), 2.0, 220, 1.3),
          ('nsgg', G_COUR, 'Golem of Courage', (120, 200, 255), 1800, 6, (35, 45), 1.8, 240, 1.2)]
# the Core of the Emperor's Will: as strong as Azshara's Font of Power, for a strength hero
TR_STATS = (50, 2000, 20, 60)                            # strength, life, armor, speed
TR_ASK, TR_LSK, TR_SPELL = 0.40, 0.20, 0.25              # attack speed, life steal, his spells

STATS = [('ustr', 0, 36), ('uagi', 0, 10), ('uint', 0, 14), ('ustp', 2, 4.0), ('uagp', 2, 1.2), ('uinp', 2, 1.4),
         ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 5), ('uhpm', 0, 400)]
NAME, PROPER, WON_NAME, WON_PROPER = 'Mogu Titan', 'Jan-xi', 'Will of the Emperor', 'Jan-xi, Will of the Emperor'
BLURB = ("Jan-xi, a colossal stone guardian of the mogu emperor. He fights alone: his blade swings in great arcs, his "
         "stomp stuns, his magnetic armor keeps his prey close and his Titan Gas burns everything around him."
         "|n|nInnate: Titan Construct.|nLevel 10: the trial of the Vaults.")

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
STR_LINE = '|n|n|cffffe080Grows with Strength.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'ANcl', 0, 'Q', 'Devastating Combo', P + 'BTNCleavingAttack.blp', 3, list(Q_MANA), [Q_CD] * 3,
         ['Jan-xi swings his blade three times - front, left, right: each swing deals %d damage plus %.1f times his '
          'strength to the enemies in front of it within %d and lowers their armor by %d for %d seconds. Moving '
          'breaks the combo. As the Will of the Emperor a fourth swing spins all around him.'
          % (Q_DMG[i], Q_K, Q_R, SUNDER_ARM, SUNDER_T) + STR_LINE + CD % Q_CD for i in range(3)],
         {'Ncl1': Q_TIME, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'shadowstrike', 'aran': Q_RANGE,
          'atar': UNIT_TARGET, 'aani': ''}),
        (W, 'ANcl', 1, 'W', 'Stomp', P + 'BTNGolemThunderclap.blp', 3, list(W_MANA), [W_CD] * 3,
         ['Jan-xi stomps the ground: %d damage plus %d times his strength to every enemy within %d, stunned for %.4g '
          'seconds.' % (W_DMG[i], W_K, W_R, W_STUN[i]) + STR_LINE + CD % W_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'stomp', 'aani': 'spell,slam'}),
        (E, 'ANcl', 2, 'E', 'Magnetic Armor', P + 'BTNSpellShieldAmulet.blp', 3, [E_MANA] * 3, list(E_CD),
         ['Every enemy within %d is magnetized to Jan-xi for %d seconds: when it gets more than %d away it is pulled '
          'back to him, and he takes %d%% less damage from it.' % (E_R, E_T[i], E_LEASH, E_DR[i] * 100)
          + CD % E_CD[i] for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'roar', 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Titan Gas', P + 'BTNPlagueCloud.blp', 1, [R_MANA], [R_CD],
         ['Jan-xi vents the titan gas of the Vaults for %d seconds: every second %d damage plus %.1g times his '
          'strength to every enemy within %d. While it burns he deals %d%% more damage and attacks %d%% faster.'
          % (R_T, R_DMG, R_K, R_R, R_DMGK * 100, R_AS * 100) + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'avatar', 'aani': 'spell'}),
    ]


INNATE_TIP = ('Attacks hurt Jan-xi %d%% less. Every %s attack is a Titan Strike: %d damage plus %d times his strength '
              'to every enemy within %d of the target, and their armor drops by %d for %d seconds.'
              % (TITAN_DR * 100, 'fourth', TITAN_DMG, TITAN_K, TITAN_R, SUNDER_ARM, SUNDER_T) + STR_LINE +
              '|n|n|cffffe080Level 10: Qin-xi wakes in the Vaults. Only Jan-xi can break it.|r')

# (id, base, name, levels, {field: value or [per level]})
NEW_ABILITIES = [
    (INNATE, 'ACev', 'Titan Construct', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNHardenedSkin.blp', 'abpx': 1, 'abpy': 1,
                                            'atp1': 'Titan Construct', 'aub1': INNATE_TIP}),
    (STUN, 'AHtb', 'Jan-xi (stun)', 3, {'Htb1': 0.0, 'adur': list(W_STUN), 'ahdu': list(W_STUN), 'aran': 99999.0,
                                        'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000, 'atar': UNIT_TARGET}),
    (SUNDER, 'Afae', 'Jan-xi (sunder)', 1, {'Fae1': SUNDER_ARM, 'adur': SUNDER_T, 'ahdu': SUNDER_T, 'amcs': 0,
                                            'acdn': 0.0, 'aran': 99999.0, 'atar': UNIT_TARGET}),
    (GAS_AS, 'AIsx', 'Titan Gas (attack speed)', 1, {'Isx1': R_AS}),
    (TR_STR, 'AIa1', "Core of the Emperor's Will (strength)", 1, {'Istr': TR_STATS[0], 'Iagi': 0, 'Iint': 0}),
    (TR_HP, 'AIlf', "Core of the Emperor's Will (life)", 1, {'Ilif': TR_STATS[1]}),
    (TR_ARM, 'AId1', "Core of the Emperor's Will (armor)", 1, {'Idef': TR_STATS[2]}),
    (TR_AS, 'AIsx', "Core of the Emperor's Will (attack speed)", 1, {'Isx1': TR_ASK}),
    (TR_LS, 'AIva', "Core of the Emperor's Will (life steal)", 1, {'Ivam': TR_LSK}),
    (TR_MS, 'AIms', "Core of the Emperor's Will (speed)", 1, {'Imvb': TR_STATS[3]}),
]


def w3a_entries():
    return ability_entries(spells(), NEW_ABILITIES)


def hero_mods(model, icon):
    return [
        ('unam', 3, NAME), ('upro', 3, PROPER), ('utip', 3, 'Hire |cffffcc00Jan-xi|r'), ('utub', 3, BLURB),
        ('umdl', 3, model), ('usca', 1, 1.2), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join((Q, W, E, R))), ('uabi', 3, 'AInv,' + INNATE), ('ufoo', 0, 5),
        ('urac', 3, 'other'), ('ubpx', 0, 1), ('ubpy', 0, 1)] + STATS


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Qin-xi'), ('utip', 3, 'Qin-xi'),
        ('ides', 3, "The other stone guardian of the Emperor's will. It comes to try Jan-xi at level 10."),
        ('uico', 3, P + 'BTNArmorGolem.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'other'),
        ('umdl', 3, MODEL), ('usca', 1, BOSS_SCALE), ('ussc', 1, 3.0), ('usnd', 3, 'HeroTaurenChieftain'),
        ('uclr', 0, BOSS_TINT[0]), ('uclg', 0, BOSS_TINT[1]), ('uclb', 0, BOSS_TINT[2]),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 150), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'large'), ('umvs', 0, 290), ('umvt', 3, 'foot'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    out = [('nbal', BOSS, boss)]
    for base, gid, name, (r, g, b), hp, arm, (glo, ghi), cd, ms, sc in GOLEMS:
        out.append((base, gid, [
            ('unam', 3, name), ('utip', 3, name), ('ides', 3, "A golem of the Vaults, woken by Qin-xi."),
            ('uabi', 3, ''), ('upgr', 3, ''), ('usca', 1, sc), ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b),
            ('uhpm', 0, hp), ('udef', 0, arm), ('ua1b', 0, glo - 1), ('ua1d', 0, 1), ('ua1s', 0, ghi - glo + 1),
            ('ua1c', 2, cd), ('ua1w', 3, 'normal'), ('ua1r', 0, 128), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
            ('umvs', 0, ms), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]))
    return out


def w3t_entries():
    lines = ['+%d strength' % TR_STATS[0], '+%d hit points' % TR_STATS[1], '+%d armor' % TR_STATS[2],
             '+%d%% attack speed' % (TR_ASK * 100), '%d%% life steal' % (TR_LSK * 100),
             '+%d movement speed' % TR_STATS[3],
             'Carried by Jan-xi: his spells deal %d%% more' % (TR_SPELL * 100)]
    body = '|n'.join(lines)
    name = "Core of the Emperor's Will"
    return [('ofro', TROPHY, [
        ('unam', 3, '|cff80c0ff%s|r' % name), ('utip', 3, '|cff80c0ff%s|r' % name),
        ('utub', 3, body + '|n|cff80c0ffThe heart of Qin-xi, won in the Vaults by Jan-xi.|r'), ('ides', 3, body),
        ('iabi', 3, ','.join((TR_STR, TR_HP, TR_ARM, TR_AS, TR_LS, TR_MS))),
        ('iico', 3, P + 'BTNEnchantedGemstone.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': "Jan-xi. The Emperor made two of us. Only one will stand at his side.",
    'come': "Your stone is cracked, brother. I will grind it to dust.",
    'return': "You ran. A guardian of the Emperor does not run.",
    'combo': "Feel the full weight of the Emperor's will!",
    'rage': "Rage! Tear him apart!",
    'strength': "Strength! Hold him down!",
    'courage': "Courage! Stand before me!",
    'gas': "The Vaults breathe fire. Burn with me!",
    'withdraw': "Hide, then. Stone is patient.",
    'fall': "The Emperor's will... is yours...",
    'ascend': "Only one guardian stands beside the Emperor. It is me.",
}

GLOBALS = '''    // ---- Jan-xi (janxi.py)
    hashtable JN_HT = null
    group JN_G = null
    group JN_Adds = null
    group JN_Mag = null
    boolean JN_Spell = false
    trigger JN_TrgBoss = null
    real JN_Clock = 0.0
    unit JN_Cur = null
    integer JN_CN = 0
    unit array JN_CU
    integer array JN_CK
    real array JN_CT
    real array JN_CA
    integer array JN_CL
    effect array JN_CF
    player JN_TestP = null
    integer JN_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Jan-xi (janxi.py): Titan Construct, his spells, the trial of the Vaults (Qin-xi)
//  hero keys (JN_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Will of the Emperor,
//    6 pending ceremony), 1 state clock, 2 Qin-xi, 3 far clock, 4 fight ticks, 5 lines said (bits), 6 next golem
//    second, 7 next combo second, 8 golems woken, 10 attacks counted, 11 the next attack is a Titan Strike,
//    20 Titan Gas until (JN_Clock), 21 its cloud, 22 next burn, 26/27 Will of the Emperor effects
//  magnetized unit keys: 40 until (JN_Clock), 41 the Jan-xi, 42 its effect
//  Qin-xi keys: 50 Jan-xi, 51 phase (1, 2 = the gas), 52 its gas cloud, 53 Golems of Courage standing
//  golem keys: 50 Jan-xi, 55 kind (1 Rage, 2 Strength, 3 Courage), 56 Qin-xi
//  combos (JN_C*): kind 0 Jan-xi's Devastating Combo, 1 Qin-xi's; JN_CT time since it began, JN_CA facing (rad),
//    JN_CL his Q level, JN_CF[3 i + k] Qin-xi's marks
//===========================================================================
function JN_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function JN_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function JN_Won takes unit h returns boolean
    return LoadInteger(JN_HT, GetHandleId(h), 0) == 5
endfunction

function JN_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

// his spells: the Core of the Emperor's Will
function JN_SpellK takes unit h returns real
    if UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        return 1.0 + @TR_SPELL@
    endif
    return 1.0
endfunction

function JN_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function JN_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function JN_SayQ takes unit u, string s returns nothing
    call Msg("|cff80c0ffQin-xi:|r \"" + s + "\"")
    call JN_Float(u, s, 128, 192, 255)
endfunction

function JN_SayJ takes unit u, string s returns nothing
    call Msg("|cffffd080Jan-xi:|r \"" + s + "\"")
    call JN_Float(u, s, 255, 208, 128)
endfunction

function JN_Cast takes unit c, unit u, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, u)
    set d = null
endfunction

// d to every foe of c within r of (x, y) whose angle from a is within the cone (cosmin -2: all around);
// sunder: armor down; stun > 0: that stun level
function JN_Cone takes unit c, real x, real y, real a, real r, real cosmin, real d, boolean sunder, integer stun returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if JN_Foe(u, GetOwningPlayer(c)) and (cosmin < -1.0 or Cos(Atan2(GetUnitY(u) - y, GetUnitX(u) - x) - a) >= cosmin) then
            set JN_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set JN_Spell = false
            set n = n + 1
            call DestroyEffect(AddSpecialEffectTarget("@SMASH@", u, "origin"))
            if GetWidgetLife(u) > 0.405 then
                if sunder then
                    call JN_Cast(c, u, '@SUNDER@', 1, "faeriefire")
                endif
                if stun > 0 then
                    call JN_Cast(c, u, '@STUN@', stun, "thunderbolt")
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

// dust along a swing
function JN_Dust takes real x, real y, real a, real r returns nothing
    local integer k = 1
    loop
        exitwhen k > 3
        call DestroyEffect(AddSpecialEffect("@DUST@", x + r * k / 3.0 * Cos(a), y + r * k / 3.0 * Sin(a)))
        set k = k + 1
    endloop
endfunction

//---------------------------------------------------------------- the combos
function JN_Mark takes integer i, integer k, real x, real y, real a, integer r, integer g, integer b returns nothing
    local effect f = AddSpecialEffect("@MARKER@", x + @MARK_D@ * Cos(a), y + @MARK_D@ * Sin(a))
    call BlzSetSpecialEffectScale(f, @MARK_S@)
    call BlzSetSpecialEffectColor(f, r, g, b)
    set JN_CF[3 * i + k] = f
    set f = null
endfunction

function JN_Unmark takes integer i, integer k returns nothing
    if JN_CF[3 * i + k] != null then
        call DestroyEffect(JN_CF[3 * i + k])
        set JN_CF[3 * i + k] = null
    endif
endfunction

function JN_ComboAdd takes unit u, integer kind, real a, integer lv returns nothing
    local integer i = JN_CN
    if i >= 30 then
        return
    endif
    set JN_CU[i] = u
    set JN_CK[i] = kind
    set JN_CT[i] = 0.0
    set JN_CA[i] = a
    set JN_CL[i] = lv
    set JN_CF[3 * i] = null
    set JN_CF[3 * i + 1] = null
    set JN_CF[3 * i + 2] = null
    set JN_CN = i + 1
    if kind == 0 then
        call SetUnitTimeScale(u, @Q_SCALE@)
        if @A_FRONT@ >= 0 then
            call SetUnitAnimationByIndex(u, @A_FRONT@)
        endif
    else
        call PauseUnit(u, true)
        call JN_Mark(i, 0, GetUnitX(u), GetUnitY(u), a, 255, 60, 40)
        call JN_Mark(i, 1, GetUnitX(u), GetUnitY(u), a + 1.5708, 255, 150, 40)
        call JN_Mark(i, 2, GetUnitX(u), GetUnitY(u), a - 1.5708, 255, 230, 60)
    endif
endfunction

// the end of a combo (done or broken)
function JN_ComboEnd takes integer i returns nothing
    local unit u = JN_CU[i]
    call JN_Unmark(i, 0)
    call JN_Unmark(i, 1)
    call JN_Unmark(i, 2)
    if GetUnitTypeId(u) != 0 then
        if JN_CK[i] == 0 then
            call SetUnitTimeScale(u, 1.0)
        else
            call PauseUnit(u, false)
            if LoadUnitHandle(JN_HT, GetHandleId(u), 50) != null then
                call IssueTargetOrder(u, "attack", LoadUnitHandle(JN_HT, GetHandleId(u), 50))
            endif
        endif
        if GetWidgetLife(u) > 0.405 then
            call SetUnitAnimation(u, "stand")
        endif
    endif
    set JN_CN = JN_CN - 1
    set JN_CU[i] = JN_CU[JN_CN]
    set JN_CK[i] = JN_CK[JN_CN]
    set JN_CT[i] = JN_CT[JN_CN]
    set JN_CA[i] = JN_CA[JN_CN]
    set JN_CL[i] = JN_CL[JN_CN]
    set JN_CF[3 * i] = JN_CF[3 * JN_CN]
    set JN_CF[3 * i + 1] = JN_CF[3 * JN_CN + 1]
    set JN_CF[3 * i + 2] = JN_CF[3 * JN_CN + 2]
    set JN_CU[JN_CN] = null
    set JN_CF[3 * JN_CN] = null
    set JN_CF[3 * JN_CN + 1] = null
    set JN_CF[3 * JN_CN + 2] = null
    set u = null
endfunction

function JN_Cross takes real t0, real t1, real at returns boolean
    return t0 < at and t1 >= at
endfunction

// one swing: k 0 front, 1 left, 2 right, 3 all around
function JN_Swing takes integer i, integer k returns nothing
    local unit u = JN_CU[i]
    local real a = JN_CA[i]
    local real x = GetUnitX(u)
    local real y = GetUnitY(u)
    local real d
    if k == 1 then
        set a = a + 1.5708
    elseif k == 2 then
        set a = a - 1.5708
    endif
    if JN_CK[i] == 1 then
        call JN_Unmark(i, k)
        call JN_Dust(x, y, a, @BC_R@)
        call JN_Cone(u, x, y, a, @BC_R@, 0.5, @BC_DMG@, false, 0)
    elseif k == 3 then
        set d = (@Q0@ + @Q1@ * JN_CL[i] + @Q_K@ * JN_Str(u)) * JN_SpellK(u)
        call JN_Fx("@CLAP@", x, y, 1.6, 255, 255, 255)
        call JN_Cone(u, x, y, a, @Q_R@, -2.0, d, true, 0)
    else
        set d = (@Q0@ + @Q1@ * JN_CL[i] + @Q_K@ * JN_Str(u)) * JN_SpellK(u)
        call JN_Dust(x, y, a, @Q_R@)
        call JN_Cone(u, x, y, a, @Q_R@, 0.5, d, true, 0)
    endif
    set u = null
endfunction

// a combo every 0.05 s; true when it is over
function JN_ComboStep takes integer i returns boolean
    local unit u = JN_CU[i]
    local real t0 = JN_CT[i]
    local real t1 = t0 + 0.05
    set JN_CT[i] = t1
    if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
        set u = null
        return true
    endif
    if JN_CK[i] == 0 then
        // Jan-xi: the swings at 1.5 times their speed
        if JN_Cross(t0, t1, 0.35) then
            call JN_Swing(i, 0)
        endif
        if JN_Cross(t0, t1, 0.67) and @A_LEFT@ >= 0 then
            call SetUnitAnimationByIndex(u, @A_LEFT@)
        endif
        if JN_Cross(t0, t1, 1.15) then
            call JN_Swing(i, 1)
        endif
        if JN_Cross(t0, t1, 1.67) and @A_RIGHT@ >= 0 then
            call SetUnitAnimationByIndex(u, @A_RIGHT@)
        endif
        if JN_Cross(t0, t1, 2.15) then
            call JN_Swing(i, 2)
        endif
        if JN_Won(u) then
            if JN_Cross(t0, t1, 2.6) and @A_SPIN@ >= 0 then
                call SetUnitAnimationByIndex(u, @A_SPIN@)
            endif
            if JN_Cross(t0, t1, 2.7) then
                call JN_Swing(i, 3)
            endif
        endif
        set u = null
        return t1 >= @Q_TIME@
    endif
    // Qin-xi: marked arcs, then the swings
    if JN_Cross(t0, t1, 0.7) and @A_FRONT@ >= 0 then
        call SetUnitAnimationByIndex(u, @A_FRONT@)
    endif
    if JN_Cross(t0, t1, 1.2) then
        call JN_Swing(i, 0)
    endif
    if JN_Cross(t0, t1, 1.5) and @A_LEFT@ >= 0 then
        call SetUnitAnimationByIndex(u, @A_LEFT@)
    endif
    if JN_Cross(t0, t1, 2.0) then
        call JN_Swing(i, 1)
    endif
    if JN_Cross(t0, t1, 2.3) and @A_RIGHT@ >= 0 then
        call SetUnitAnimationByIndex(u, @A_RIGHT@)
    endif
    if JN_Cross(t0, t1, 2.8) then
        call JN_Swing(i, 2)
    endif
    set u = null
    return t1 >= 3.3
endfunction

//---------------------------------------------------------------- Magnetic Armor, Titan Gas (every 0.05 s)
function JN_MagEnd takes unit u returns nothing
    local integer k = GetHandleId(u)
    call DestroyEffect(LoadEffectHandle(JN_HT, k, 42))
    call RemoveSavedReal(JN_HT, k, 40)
    call RemoveSavedHandle(JN_HT, k, 41)
    call RemoveSavedHandle(JN_HT, k, 42)
    call GroupRemoveUnit(JN_Mag, u)
endfunction

function JN_MagEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local unit c = LoadUnitHandle(JN_HT, k, 41)
    local real dx
    local real dy
    local real d
    local real nx
    local real ny
    if c == null or GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(u) <= 0.405 or JN_Clock >= LoadReal(JN_HT, k, 40) then
        call JN_MagEnd(u)
    else
        set dx = GetUnitX(c) - GetUnitX(u)
        set dy = GetUnitY(c) - GetUnitY(u)
        set d = SquareRoot(dx * dx + dy * dy)
        if d > @E_LEASH@ then
            set nx = GetUnitX(u) + dx / d * @E_STEP@
            set ny = GetUnitY(u) + dy / d * @E_STEP@
            if IsUnitType(u, UNIT_TYPE_FLYING) or not IsTerrainPathable(nx, ny, PATHING_TYPE_WALKABILITY) then
                call SetUnitX(u, nx)
                call SetUnitY(u, ny)
            endif
        endif
    endif
    set u = null
    set c = null
endfunction

function JN_GasMove takes nothing returns nothing
    local unit h = GetEnumUnit()
    local effect f = LoadEffectHandle(JN_HT, GetHandleId(h), 21)
    if f != null then
        call BlzSetSpecialEffectPosition(f, GetUnitX(h), GetUnitY(h), BlzGetUnitZ(h) + 20.0)
    endif
    set h = null
    set f = null
endfunction

function JN_Fast takes nothing returns nothing
    local integer i = 0
    set JN_Clock = JN_Clock + 0.05
    loop
        exitwhen i >= JN_CN
        if JN_ComboStep(i) then
            call JN_ComboEnd(i)
        else
            set i = i + 1
        endif
    endloop
    call ForGroup(JN_Mag, function JN_MagEach)
    call ForGroup(JN_G, function JN_GasMove)
endfunction

//---------------------------------------------------------------- spells
function JN_CastQ takes unit c, unit t returns nothing
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    if t != null then
        set a = Atan2(GetUnitY(t) - GetUnitY(c), GetUnitX(t) - GetUnitX(c))
    endif
    call JN_ComboAdd(c, 0, a, GetUnitAbilityLevel(c, '@Q@'))
endfunction

function JN_CastW takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    call DestroyEffect(AddSpecialEffect("@STOMP@", x, y))
    call JN_Fx("@CLAP@", x, y, 1.3, 255, 255, 255)
    call TerrainDeformCrater(x, y, @W_R@, 30.0, 400, false)
    call JN_Cone(c, x, y, 0.0, @W_R@, -2.0, (@W0@ + @W1@ * lv + @W_K@ * JN_Str(c)) * JN_SpellK(c), false, lv)
endfunction

function JN_CastE takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@E@')
    local real t = @E_T0@ + @E_T1@ * lv
    local group g = CreateGroup()
    local unit u
    local integer k
    call DestroyEffect(AddSpecialEffectTarget("@MAGFX@", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @E_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if JN_Foe(u, GetOwningPlayer(c)) then
            set k = GetHandleId(u)
            if LoadEffectHandle(JN_HT, k, 42) == null then
                call SaveEffectHandle(JN_HT, k, 42, AddSpecialEffectTarget("@MAGBUFF@", u, "overhead"))
            endif
            call SaveReal(JN_HT, k, 40, JN_Clock + t)
            call SaveUnitHandle(JN_HT, k, 41, c)
            call GroupAddUnit(JN_Mag, u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function JN_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    local effect f
    call SaveReal(JN_HT, k, 20, JN_Clock + @R_T@)
    call SaveReal(JN_HT, k, 22, JN_Clock + 1.0)
    if LoadEffectHandle(JN_HT, k, 21) == null then
        set f = AddSpecialEffect("@GAS@", GetUnitX(c), GetUnitY(c))
        call BlzSetSpecialEffectScale(f, @R_R@ / 250.0)
        call BlzSetSpecialEffectColor(f, 255, 200, 70)
        call SaveEffectHandle(JN_HT, k, 21, f)
        call UnitAddAbility(c, '@GAS_AS@')
    endif
    call DestroyEffect(AddSpecialEffectTarget("@FURY@", c, "origin"))
    set f = null
endfunction

function JN_GasEnd takes unit c returns nothing
    local integer k = GetHandleId(c)
    if LoadEffectHandle(JN_HT, k, 21) != null then
        call DestroyEffect(LoadEffectHandle(JN_HT, k, 21))
        call RemoveSavedHandle(JN_HT, k, 21)
    endif
    call UnitRemoveAbility(c, '@GAS_AS@')
    call SaveReal(JN_HT, k, 20, 0.0)
endfunction

function JN_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if GetUnitTypeId(c) == '@HERO@' then
        if id == '@Q@' then
            call JN_CastQ(c, GetSpellTargetUnit())
        elseif id == '@W@' then
            call JN_CastW(c)
        elseif id == '@E@' then
            call JN_CastE(c)
        elseif id == '@R@' then
            call JN_CastR(c)
        endif
    endif
    set c = null
endfunction

// the channel ends before the swings are done: he moved, the combo breaks
function JN_OnEndCast takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer i = 0
    if GetSpellAbilityId() == '@Q@' then
        loop
            exitwhen i >= JN_CN
            if JN_CU[i] == c and JN_CK[i] == 0 and JN_CT[i] < @Q_BREAK@ then
                call JN_ComboEnd(i)
            else
                set i = i + 1
            endif
        endloop
    endif
    set c = null
endfunction

//---------------------------------------------------------------- damage
function JN_EDr takes integer lv returns real
    if lv <= 1 then
        return @E_D1@
    elseif lv == 2 then
        return @E_D2@
    endif
    return @E_D3@
endfunction

function JN_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    local real k = 1.0
    // Qin-xi: only Jan-xi hurts it (a computer player: any of its units); Golems of Courage shield it
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(JN_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (JN_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        if LoadInteger(JN_HT, GetHandleId(v), 53) > 0 then
            set k = k * (1.0 - @COURAGE_DR@)
        endif
        set h = null
    endif
    // Titan Gas: more damage
    if GetUnitTypeId(s) == '@HERO@' and LoadReal(JN_HT, GetHandleId(s), 20) > JN_Clock then
        set k = k * (1.0 + @R_DMGK@)
    endif
    if GetUnitTypeId(v) == '@HERO@' then
        // Titan Construct
        if BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL then
            set k = k * (1.0 - @TITAN_DR@)
        endif
        // Magnetic Armor
        if LoadUnitHandle(JN_HT, GetHandleId(s), 41) == v and LoadReal(JN_HT, GetHandleId(s), 40) > JN_Clock then
            set k = k * (1.0 - JN_EDr(GetUnitAbilityLevel(v, '@E@')))
        endif
    endif
    if k != 1.0 then
        call BlzSetEventDamage(GetEventDamage() * k)
    endif
    set s = null
    set v = null
endfunction

// Titan Construct: every fourth attack is a Titan Strike
function JN_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer k
    local integer c
    if GetUnitTypeId(s) == '@HERO@' and GetEventDamage() > 0.0 and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not JN_Spell and IsUnitEnemy(v, GetOwningPlayer(s)) and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set k = GetHandleId(s)
        set c = LoadInteger(JN_HT, k, 10) + 1
        if LoadInteger(JN_HT, k, 11) != 0 then
            set c = 0
            call SaveInteger(JN_HT, k, 11, 0)
            call JN_Fx("@STOMP@", GetUnitX(v), GetUnitY(v), 0.8, 255, 255, 255)
            call JN_Cone(s, GetUnitX(v), GetUnitY(v), 0.0, @TITAN_R@, -2.0, @TITAN_DMG@ + @TITAN_K@ * JN_Str(s), true, 0)
        elseif c >= @TITAN_EVERY@ - 1 then
            call SaveInteger(JN_HT, k, 11, 1)
        endif
        call SaveInteger(JN_HT, k, 10, c)
    endif
    set s = null
    set v = null
endfunction

// the Titan Strike swing (the model's Gaint Strike)
function JN_OnAttacked takes nothing returns nothing
    local unit a = GetAttacker()
    if GetUnitTypeId(a) == '@HERO@' and LoadInteger(JN_HT, GetHandleId(a), 11) != 0 and @A_STRIKE@ >= 0 then
        call SetUnitAnimationByIndex(a, @A_STRIKE@)
    endif
    set a = null
endfunction

//---------------------------------------------------------------- the trial of the Vaults
function JN_Spot takes unit h, real d returns location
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

function JN_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(JN_HT, GetHandleId(u), 50) == JN_Cur then
        if LoadEffectHandle(JN_HT, GetHandleId(u), 57) != null then
            call DestroyEffect(LoadEffectHandle(JN_HT, GetHandleId(u), 57))
        endif
        call GroupRemoveUnit(JN_Adds, u)
        call FlushChildHashtable(JN_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function JN_ClearAdds takes unit h returns nothing
    set JN_Cur = h
    call ForGroup(JN_Adds, function JN_ClearEach)
endfunction

function JN_Golem takes unit h, unit e, integer kind returns nothing
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e)) + GetRandomReal(-1.4, 1.4)
    local real x = GetUnitX(e) + 300.0 * Cos(a)
    local real y = GetUnitY(e) + 300.0 * Sin(a)
    local integer id = '@G_RAGE@'
    local unit n
    if kind == 2 then
        set id = '@G_STR@'
    elseif kind == 3 then
        set id = '@G_COUR@'
    endif
    if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        set x = GetUnitX(e)
        set y = GetUnitY(e)
    endif
    set n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, a * bj_RADTODEG)
    call SaveUnitHandle(JN_HT, GetHandleId(n), 50, h)
    call SaveInteger(JN_HT, GetHandleId(n), 55, kind)
    call SaveUnitHandle(JN_HT, GetHandleId(n), 56, e)
    call GroupAddUnit(JN_Adds, n)
    call DestroyEffect(AddSpecialEffect("@RISE@", x, y))
    call JN_Fx("@STOMP@", x, y, 0.8, 255, 255, 255)
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', @GOLEM_LIFE@)
    call IssueTargetOrder(n, "attack", h)
    if kind == 3 then
        call SaveInteger(JN_HT, GetHandleId(e), 53, LoadInteger(JN_HT, GetHandleId(e), 53) + 1)
        call SaveEffectHandle(JN_HT, GetHandleId(n), 57, AddSpecialEffectTarget("@SHIELDFX@", e, "origin"))
        call JN_SayQ(e, "@L_COURAGE@")
    elseif kind == 2 then
        call JN_SayQ(e, "@L_STRENGTH@")
    else
        call JN_SayQ(e, "@L_RAGE@")
    endif
    set n = null
endfunction

function JN_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local unit h = LoadUnitHandle(JN_HT, k, 50)
    local unit e = LoadUnitHandle(JN_HT, k, 56)
    if GetWidgetLife(u) <= 0.405 or h == null then
        if LoadInteger(JN_HT, k, 55) == 3 then
            call DestroyEffect(LoadEffectHandle(JN_HT, k, 57))
            if e != null and GetUnitTypeId(e) != 0 then
                call SaveInteger(JN_HT, GetHandleId(e), 53, IMaxBJ(LoadInteger(JN_HT, GetHandleId(e), 53) - 1, 0))
            endif
        endif
        call GroupRemoveUnit(JN_Adds, u)
        call FlushChildHashtable(JN_HT, k)
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
    set e = null
endfunction

function JN_BossClean takes unit e returns nothing
    if LoadEffectHandle(JN_HT, GetHandleId(e), 52) != null then
        call DestroyEffect(LoadEffectHandle(JN_HT, GetHandleId(e), 52))
    endif
    call FlushChildHashtable(JN_HT, GetHandleId(e))
endfunction

function JN_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = JN_Spot(h, 500.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(JN_HT, GetHandleId(e), 50, h)
    call SaveInteger(JN_HT, GetHandleId(e), 51, 1)
    call TriggerRegisterUnitEvent(JN_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(JN_HT, k, 0, 2)
    call SaveUnitHandle(JN_HT, k, 2, e)
    call SaveReal(JN_HT, k, 3, 0.0)
    call SaveInteger(JN_HT, k, 4, 0)
    call SaveInteger(JN_HT, k, 5, 0)
    call SaveInteger(JN_HT, k, 6, @GOLEM_FIRST@)
    call SaveInteger(JN_HT, k, 7, @BC_FIRST@)
    call SaveInteger(JN_HT, k, 8, 0)
    call JN_Fx("@STOMP@", GetUnitX(e), GetUnitY(e), 1.5, 255, 255, 255)
    call JN_Fx("@WIN@", GetUnitX(e), GetUnitY(e), 1.2, 120, 180, 255)
    call PingMinimap(GetUnitX(e), GetUnitY(e), 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cff80c0ffQin-xi|r wakes in the Vaults to try " + GetPlayerName(GetOwningPlayer(h)) + "'s Jan-xi. Only Jan-xi can break it.")
    if again then
        call JN_SayQ(e, "@L_RETURN@")
    else
        call JN_SayQ(e, "@L_COME@")
    endif
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function JN_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(JN_HT, k, 2)
    if e != null and GetUnitTypeId(e) != 0 then
        call JN_SayQ(e, "@L_WITHDRAW@")
        call JN_Fx("@STOMP@", GetUnitX(e), GetUnitY(e), 1.2, 120, 180, 255)
        call JN_BossClean(e)
        call RemoveUnit(e)
    endif
    call JN_ClearAdds(h)
    call RemoveSavedHandle(JN_HT, k, 2)
    call SaveInteger(JN_HT, k, 0, 3)
    call SaveReal(JN_HT, k, 1, @REST@)
    call Msg("|cff80c0ffQin-xi withdraws|r (" + why + "). It returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Jan-xi in @REST_I@ seconds.")
    set e = null
endfunction

function JN_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(JN_HT, k, 0, 4)
    call SaveReal(JN_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call JN_Fx("@WIN@", GetUnitX(h), GetUnitY(h), 1.5, 255, 220, 140)
    call JN_SayJ(h, "@L_ASCEND@")
endfunction

function JN_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(JN_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetHeroProperName(h, "@WON_PROPER@")
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(JN_HT, k, 26) == null then
        call SaveEffectHandle(JN_HT, k, 26, AddSpecialEffectTarget("@WONFX@", h, "hand left"))
        call SaveEffectHandle(JN_HT, k, 27, AddSpecialEffectTarget("@WONFX@", h, "hand right"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@RESFX@", h, "origin"))
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cff80c0ffQin-xi is broken!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Jan-xi rises as |cffffd080the Will of the Emperor|r: a fourth swing in Devastating Combo, and the Core of the Emperor's Will.")
    set it = null
endfunction

function JN_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(JN_HT, GetHandleId(e), 50)
    call JN_SayQ(e, "@L_FALL@")
    call JN_Fx("@WIN@", GetUnitX(e), GetUnitY(e), 1.5, 120, 180, 255)
    call JN_BossClean(e)
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(JN_HT, GetHandleId(h), 2)
        call JN_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call JN_Ceremony(h)
        else
            call SaveInteger(JN_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// half life: the Vaults fill with titan gas
function JN_Phase2 takes unit e returns nothing
    local effect f = AddSpecialEffect("@GAS@", GetUnitX(e), GetUnitY(e))
    call SaveInteger(JN_HT, GetHandleId(e), 51, 2)
    call BlzSetSpecialEffectScale(f, @BGAS_R@ / 250.0)
    call BlzSetSpecialEffectColor(f, 255, 200, 70)
    call SaveEffectHandle(JN_HT, GetHandleId(e), 52, f)
    call BlzSetUnitAttackCooldown(e, BlzGetUnitAttackCooldown(e, 0) / @BGAS_AS@, 0)
    call DestroyEffect(AddSpecialEffectTarget("@FURY@", e, "origin"))
    call JN_SayQ(e, "@L_GAS@")
    set f = null
endfunction

// one tick (0.25 s) of the fight
function JN_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(JN_HT, k, 4) + 1
    local integer said = LoadInteger(JN_HT, k, 5)
    local integer phase = LoadInteger(JN_HT, GetHandleId(e), 51)
    local integer s
    local integer n
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local effect f
    call SaveInteger(JN_HT, k, 4, t)
    // the far rule
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(JN_HT, k, 3, 0.0)
    else
        call SaveReal(JN_HT, k, 3, LoadReal(JN_HT, k, 3) + 0.25)
        if LoadReal(JN_HT, k, 3) >= @FAR_TIME@ then
            call JN_Withdraw(h, "Jan-xi fled")
            return
        endif
    endif
    set f = LoadEffectHandle(JN_HT, GetHandleId(e), 52)
    if f != null then
        call BlzSetSpecialEffectPosition(f, GetUnitX(e), GetUnitY(e), BlzGetUnitZ(e) + 20.0)
    endif
    if ModuloInteger(t, 4) != 0 then
        set f = null
        return
    endif
    set s = t / 4
    if not IsUnitPaused(e) and GetUnitCurrentOrder(e) != OrderId("attack") then
        call IssueTargetOrder(e, "attack", h)
    endif
    // half life: the gas
    if phase == 1 and pct <= @GAS_AT@ then
        call JN_Phase2(e)
        set phase = 2
    endif
    if phase == 2 then
        call JN_Cone(e, GetUnitX(e), GetUnitY(e), 0.0, @BGAS_R@, -2.0, @BGAS_DMG@, false, 0)
    endif
    // the combo
    if s >= LoadInteger(JN_HT, k, 7) and not IsUnitPaused(e) then
        call SaveInteger(JN_HT, k, 7, s + @BC_EVERY@)
        if BlzBitAnd(said, 1) == 0 then
            set said = said + 1
            call JN_SayQ(e, "@L_COMBO@")
        endif
        call SetUnitFacing(e, Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e)) * bj_RADTODEG)
        call JN_ComboAdd(e, 1, Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e)), 0)
    endif
    // the golems: Rage, Strength, Courage, ...
    if s >= LoadInteger(JN_HT, k, 6) then
        set n = LoadInteger(JN_HT, k, 8)
        call SaveInteger(JN_HT, k, 8, n + 1)
        if phase == 2 then
            call SaveInteger(JN_HT, k, 6, s + @GOLEM_EVERY2@)
        else
            call SaveInteger(JN_HT, k, 6, s + @GOLEM_EVERY@)
        endif
        call JN_Golem(h, e, ModuloInteger(n, 3) + 1)
    endif
    call SaveInteger(JN_HT, k, 5, said)
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Jan-xi
function JN_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(JN_HT, k, 0)
    local real t
    local unit e
    local boolean alive = GetWidgetLife(h) > 0.405
    // Titan Gas
    if LoadReal(JN_HT, k, 20) > 0.0 then
        if not alive or JN_Clock >= LoadReal(JN_HT, k, 20) then
            call JN_GasEnd(h)
        elseif JN_Clock >= LoadReal(JN_HT, k, 22) then
            call SaveReal(JN_HT, k, 22, LoadReal(JN_HT, k, 22) + 1.0)
            call JN_Cone(h, GetUnitX(h), GetUnitY(h), 0.0, @R_R@, -2.0, (@R_DMG@ + @R_K@ * JN_Str(h)) * JN_SpellK(h), false, 0)
        endif
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(JN_HT, k, 1) - 0.25
        call SaveReal(JN_HT, k, 1, t)
        if t <= 0.0 and alive then
            call JN_Start(h, st == 3)
        endif
    elseif st == 2 then
        set e = LoadUnitHandle(JN_HT, k, 2)
        if not alive then
            call JN_Withdraw(h, "Jan-xi fell")
        elseif e == null or GetUnitTypeId(e) == 0 then
            call SaveInteger(JN_HT, k, 0, 3)
            call SaveReal(JN_HT, k, 1, @REST@)
        else
            call JN_Fight(h, e)
        endif
    elseif st == 4 then
        set t = LoadReal(JN_HT, k, 1) - 0.25
        call SaveReal(JN_HT, k, 1, t)
        if t <= 0.0 then
            call JN_Ascend(h)
        endif
    elseif st == 6 and alive then
        call JN_Ceremony(h)
    endif
    set h = null
    set e = null
endfunction

function JN_Tick takes nothing returns nothing
    call ForGroup(JN_G, function JN_HeroEach)
    call ForGroup(JN_Adds, function JN_AddEach)
endfunction

function JN_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(JN_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(JN_HT, GetHandleId(h), 0, 1)
        call SaveReal(JN_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80c0ffQin-xi:|r \"@L_WARN@\"|n|cff80c0ffIn @WARN_I@ seconds Qin-xi comes for Jan-xi. Only Jan-xi can break it.|r")
    endif
    set h = null
endfunction

function JN_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, JN_G) then
        call GroupAddUnit(JN_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set JN_TestP first
function JN_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(JN_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == JN_TestP and GetWidgetLife(h) > 0.405 then
        if JN_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call JN_Start(h, false)
        elseif JN_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call JN_Withdraw(h, "test")
            endif
            call JN_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function JN_TestTrial takes nothing returns nothing
    set JN_TestMode = 1
    call ForGroup(JN_G, function JN_TestEach)
endfunction

function JN_TestAscend takes nothing returns nothing
    set JN_TestMode = 2
    call ForGroup(JN_G, function JN_TestEach)
endfunction

function JN_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set JN_HT = InitHashtable()
    set JN_G = CreateGroup()
    set JN_Adds = CreateGroup()
    set JN_Mag = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function JN_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function JN_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_ENDCAST)
    call TriggerAddAction(t, function JN_OnEndCast)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function JN_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function JN_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function JN_OnAttacked)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function JN_OnLevel)
    set JN_TrgBoss = CreateTrigger()
    call TriggerAddAction(JN_TrgBoss, function JN_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function JN_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function JN_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def anims(seqs):
    """{name: index} of the model's sequences we play (seqs: the names, in order; -1 when one is missing)"""
    low = [s.lower() for s in seqs]
    names = ('Gaint Strike', 'Devastating Front', 'Devastating Left', 'Devastating Right', 'Attack Walk Stand Spin')
    return {n: (low.index(n.lower()) if n.lower() in low else -1) for n in names}


def jass(anim=None):
    """anim: anims() of Jan-xi.mdx (heroes6 reads the model)"""
    import azshara
    anim = anim or anims([])
    rep = {
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@STUN@': STUN,
        '@SUNDER@': SUNDER, '@GAS_AS@': GAS_AS, '@BOSS@': BOSS, '@TROPHY@': TROPHY,
        '@G_RAGE@': G_RAGE, '@G_STR@': G_STR, '@G_COUR@': G_COUR,
        '@WON_NAME@': WON_NAME, '@WON_PROPER@': WON_PROPER,
        '@A_STRIKE@': str(anim['Gaint Strike']), '@A_FRONT@': str(anim['Devastating Front']),
        '@A_LEFT@': str(anim['Devastating Left']), '@A_RIGHT@': str(anim['Devastating Right']),
        '@A_SPIN@': str(anim['Attack Walk Stand Spin']),
        '@TR_SPELL@': '%.2f' % TR_SPELL,
        '@TITAN_DR@': '%.2f' % TITAN_DR, '@TITAN_EVERY@': str(TITAN_EVERY), '@TITAN_DMG@': '%.1f' % TITAN_DMG,
        '@TITAN_K@': '%.2f' % TITAN_K, '@TITAN_R@': '%.1f' % TITAN_R,
        '@Q0@': '%.1f' % (2 * Q_DMG[0] - Q_DMG[1]), '@Q1@': '%.1f' % (Q_DMG[1] - Q_DMG[0]), '@Q_K@': '%.2f' % Q_K,
        '@Q_R@': '%.1f' % Q_R, '@Q_TIME@': '%.2f' % Q_TIME, '@Q_SCALE@': '%.2f' % Q_SCALE,
        '@Q_BREAK@': '%.2f' % (Q_TIME - 0.25),
        '@W0@': '%.1f' % (2 * W_DMG[0] - W_DMG[1]), '@W1@': '%.1f' % (W_DMG[1] - W_DMG[0]), '@W_K@': '%.2f' % W_K,
        '@W_R@': '%.1f' % W_R,
        '@E_R@': '%.1f' % E_R, '@E_T0@': '%.1f' % (2 * E_T[0] - E_T[1]), '@E_T1@': '%.1f' % (E_T[1] - E_T[0]),
        '@E_LEASH@': '%.1f' % E_LEASH, '@E_STEP@': '%.2f' % (E_PULL * 0.05),
        '@E_D1@': '%.2f' % E_DR[0], '@E_D2@': '%.2f' % E_DR[1], '@E_D3@': '%.2f' % E_DR[2],
        '@R_T@': '%.1f' % R_T, '@R_R@': '%.1f' % R_R, '@R_DMG@': '%.1f' % R_DMG, '@R_K@': '%.2f' % R_K,
        '@R_DMGK@': '%.2f' % R_DMGK,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@BC_EVERY@': str(BC_EVERY), '@BC_FIRST@': str(BC_FIRST), '@BC_DMG@': '%.1f' % BC_DMG, '@BC_R@': '%.1f' % BC_R,
        '@MARK_D@': '%.1f' % (BC_R * 0.5), '@MARK_S@': '%.2f' % (BC_R * 0.5 / 100.0),
        '@GOLEM_EVERY@': str(GOLEM_EVERY), '@GOLEM_EVERY2@': str(GOLEM_EVERY2), '@GOLEM_FIRST@': str(GOLEM_FIRST),
        '@GOLEM_LIFE@': '%.1f' % GOLEM_LIFE, '@COURAGE_DR@': '%.2f' % COURAGE_DR,
        '@GAS_AT@': '%.2f' % GAS_AT, '@BGAS_R@': '%.1f' % BGAS_R, '@BGAS_DMG@': '%.1f' % BGAS_DMG,
        '@BGAS_AS@': '%.2f' % BGAS_AS,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@SMASH@': _fx('Abilities', 'Spells', 'Other', 'Stampede', 'StampedeMissileDeath.mdl'),
        '@DUST@': _fx('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
        '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@MAGFX@': _fx('Abilities', 'Spells', 'Human', 'MagicSentry', 'MagicSentryCaster.mdl'),
        '@MAGBUFF@': _fx('Abilities', 'Spells', 'Orc', 'Purge', 'PurgeBuffTarget.mdl'),
        '@GAS@': _fx('Units', 'Undead', 'PlagueCloud', 'PlagueCloud.mdl'),
        '@FURY@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
        '@RISE@': _fx('Objects', 'Spawnmodels', 'Other', 'NeutralBuildingExplosion', 'NeutralBuildingExplosion.mdl'),
        '@SHIELDFX@': _fx('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Human', 'Avatar', 'AvatarCaster.mdl'),
        '@RESFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        '@WONFX@': _fx('Abilities', 'Weapons', 'ChimaeraLightningMissile', 'ChimaeraLightningMissile.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
