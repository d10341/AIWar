"""Gathios the Shatterer (H0GA), reworked 2026-12-09 (batch 4 of the hero upgrades: a solo hero with a trial).
heroes7.py carries his model and Hall of Legends button; this module holds his spells, his innates, the trial of the
Sunwell (M'uru, who becomes Entropius) and its trophy.  The old kit (Storm Bolt with the game's numbers, a plain
Consecration, Retribution Aura for the whole army, a Carrion Swarm leap) is gone.

Lore: Gathios is the blood elf paladin of the Illidari Council, a Blood Knight - the order that drew its Light from the
captive naaru M'uru, who was drained at the Sunwell and fell into the void lord Entropius.

Innates:
  Seal of Command (A0C6; A0C8 after the trial): every SEAL_EVERY-th attack bursts with Light - SEAL_DMG + SEAL_K x
    strength to the target and every enemy within SEAL_R.  As the Light of M'uru: every second attack.
  Stolen Light (A0C7): every spell he casts gives one Light (at most LIGHT_MAX; all fade LIGHT_T s after the last
    one).  Each Light: +LIGHT_DMG of his damage (attacks and spells) and LIGHT_LS of his attack damage as life.
Spells (Q/W/E 3 levels, R 1):
  Q Hammer of Justice (A0C1, the game's Storm Bolt with no damage): when the hammer lands, Q_DMG + Q_K x strength and
    the bolt's own stun (Q_STUN).  With the Light of M'uru: it leaps on to BOUNCE_N more enemies within BOUNCE_R.
  W Consecration (A0C2, Channel, no target): W_T s of holy ground under him, every 0.5 s W_DMG + W_K x strength to
    every enemy within W_R; while he stands on his own Consecration he has +W_ARMOR armor (A0C9).
  E Blessing of Protection (A0C3, passive on Evasion at 0%): spell damage to him -E_DR; when an attack would take him
    under E_AT of his life, attacks cannot hurt him for E_IMM s (E_CD s cooldown).
  R Shattering Leap (A0C4, Channel, point): he leaps to the point; R_DMG + R_K x strength to every enemy within R_R,
    stunned R_STUN s, and a Consecration (his W level, at least 1) is left where he lands.
Level 10 - the trial of the Sunwell: a warning, then M'uru (n1C1, the white naaru model) appears in front of him.
Only Gathios can hurt it (a computer player: any of its units).  M'uru does not move: Negative Energy every NEG_EVERY
s (a beam that jumps from Gathios to NEG_N - 1 more enemies), Darkness every DARK_EVERY s on his spot, two voidwalkers
every VOID_EVERY s.  At ENT_AT of its life it falls into Entropius: dark, bigger, it moves, hits harder, and a Black
Hole opens on Gathios every HOLE_EVERY s (pulls everything within HOLE_R to it, burns its core).  If Gathios dies or
runs more than FAR_R away for FAR_TIME s, M'uru withdraws and returns REST s later.  Win: Gathios, Light of M'uru -
Seal of Command every second attack, and the Light of M'uru (I1C1, as strong as the Font of Power).
"""
import os

from lichking import ability_entries

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0GA', 'h0I0'
Q, W, E, R = 'A0C1', 'A0C2', 'A0C3', 'A0C4'
STUN, SEAL, LIGHT, SEAL2, CONSEC = 'A0C5', 'A0C6', 'A0C7', 'A0C8', 'A0C9'
TR_STR, TR_HP, TR_ARM, TR_AS, TR_LS, TR_MS = 'A0CA', 'A0CB', 'A0CC', 'A0CD', 'A0CE', 'A0CF'
BOSS, TROPHY = 'n1C1', 'I1C1'
VOID1, VOID2 = 'nvdw', 'nvdg'

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
_N = os.path.join(M, 'Golem', 'Naaru COLOR VARIATIONS', 'Naaru (White)')
NAARU = 'war3mapImported' + B1 + 'Naaru.mdl'
OWN_FILES = {'war3mapImported\\Naaru.mdx': os.path.join(_N, 'NaaruWhite.mdx')}     # Zenonoth, Blizzard Entertainment
for _t in ('LightningBoltWhite02', 'LightningBoltWhite03', 'NaaruGlowWhite', 'NaaruSkinWhite', 'fire1white', 'flare_low'):
    OWN_FILES[_t + '.blp'] = os.path.join(_N, _t + '.blp')        # the model wants them at the archive root

# ---- numbers
SEAL_EVERY, SEAL_EVERY2, SEAL_DMG, SEAL_K, SEAL_R = 3, 2, 60.0, 0.8, 200.0
LIGHT_MAX, LIGHT_DMG, LIGHT_LS, LIGHT_T = 5, 0.05, 0.05, 20.0
Q_DMG, Q_K, Q_STUN, Q_RANGE, Q_CD, Q_MANA, Q_SPEED = (250, 400, 550), 1.5, (1.5, 2.0, 2.5), 650.0, 9, (90, 100, 110), 1000
BOUNCE_N, BOUNCE_R, BOUNCE_STUN = 2, 500.0, 1.0
W_DMG, W_K, W_R, W_T, W_ARMOR, W_CD, W_MANA = (20, 30, 40), 0.2, 300.0, 8.0, 5, 14, (100, 110, 120)
E_DR, E_AT, E_IMM, E_CD = (0.15, 0.25, 0.35), 0.30, 3.0, 40.0
R_DMG, R_K, R_R, R_STUN, R_RANGE, R_CD, R_MANA, LEAP_N = 800, 4.0, 350.0, 2.0, 800.0, 75, 150, 14
WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_RANGE, BOSS_SCALE = 10000, 6, (70, 90), 1.8, 600, 0.9
NEG_EVERY, NEG_N, NEG_DMG, NEG_R = 6, 4, 150.0, 500.0                         # Negative Energy
DARK_EVERY, DARK_OFFSET, DARK_DELAY, DARK_T, DARK_DMG, DARK_R = 12, 3, 1.5, 6.0, 40.0, 250.0   # damage every 0.5 s
VOID_EVERY, VOID_OFFSET, ADD_LIFE = 25, 10, 60.0
ENT_AT, ENT_AS, ENT_DMG, ENT_SCALE, ENT_TINT = 0.50, 1.3, 1.3, 1.25, (120, 60, 170)
HOLE_EVERY, HOLE_FIRST, HOLE_DELAY, HOLE_T, HOLE_R, HOLE_PULL, HOLE_CORE, HOLE_DMG = 10, 3, 1.5, 6.0, 500.0, 180.0, 200.0, 50.0
# the Light of M'uru: as strong as Azshara's Font of Power, for a strength hero
TR_STATS = (50, 1500, 15, 60)                            # strength, life, armor, speed
TR_ASK, TR_LSK, TR_SPELL = 0.40, 0.20, 0.25              # attack speed, life steal, his spells

STATS = [('ustr', 0, 27), ('uagi', 0, 15), ('uint', 0, 18), ('ustp', 2, 3.0), ('uagp', 2, 1.6), ('uinp', 2, 2.0),
         ('upra', 3, 'STR'), ('ua1b', 0, 4), ('udef', 0, 5)]
NAME, PROPER, WON_NAME, WON_PROPER = 'Illidari Council', 'Gathios the Shatterer', 'Champion of the Naaru', "Gathios, Light of M'uru"
BLURB = ('Gathios the Shatterer, Blood Knight of the Illidari Council. He fights alone with stolen Light: his hammer '
         'stuns, his ground burns his foes and every spell he casts makes him stronger.|n|nInnates: Seal of Command, '
         'Stolen Light.|nLevel 10: the trial of the Sunwell.')

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
STR_LINE = '|n|n|cffffe080Grows with Strength.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """(id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'AHtb', 0, 'Q', 'Hammer of Justice', P + 'BTNHammer.blp', 3, list(Q_MANA), [Q_CD] * 3,
         ['Gathios hurls a hammer of Light at an enemy: %d damage plus %.1f times his strength and a %.4g second stun. '
          "As the Light of M'uru it leaps on to %d more enemies within %d (the same damage, a %d second stun)."
          % (Q_DMG[i], Q_K, Q_STUN[i], BOUNCE_N, BOUNCE_R, BOUNCE_STUN) + STR_LINE + CD % Q_CD for i in range(3)],
         {'Htb1': 0.0, 'adur': list(Q_STUN), 'ahdu': list(Q_STUN), 'aran': Q_RANGE, 'atar': UNIT_TARGET,
          'aani': 'spell,throw'}),
        (W, 'ANcl', 1, 'W', 'Consecration', P + 'BTNHolyBolt.blp', 3, list(W_MANA), [W_CD] * 3,
         ['The ground under Gathios burns with Light for %d seconds: every half second %d damage plus %.1g times his '
          'strength to every enemy within %d. While he stands on his Consecration he has +%d armor.'
          % (W_T, W_DMG[i], W_K, W_R, W_ARMOR) + STR_LINE + CD % W_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'thunderclap', 'aani': 'spell,slam'}),
        (E, 'AEev', 2, 'E', 'Blessing of Protection', PP + 'PASBTNDevotion.blp', 3, [0] * 3, [0] * 3,
         ['Passive. Gathios takes %d%% less damage from spells. When an attack would take him under %d%% of his life, '
          'attacks cannot hurt him for %d seconds (%d second cooldown).' % (E_DR[i] * 100, E_AT * 100, E_IMM, E_CD)
          for i in range(3)],
         {'Eev1': 0.0}),
        (R, 'ANcl', 3, 'R', 'Shattering Leap', P + 'BTNSeaGiantWarStomp.blp', 1, [R_MANA], [R_CD],
         ['Gathios leaps to the target point and shatters the ground: %d damage plus %d times his strength to every '
          'enemy within %d, stunned for %d seconds. A Consecration (of his Consecration level, at least 1) is left '
          'where he lands.' % (R_DMG, R_K, R_R, R_STUN) + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'shockwave', 'aare': R_R,
          'aran': R_RANGE, 'aani': ''}),
    ]


SEAL_TIP = ('Every %s attack of Gathios bursts with Light: %d damage plus %.1f times his strength to the target and '
            'every enemy within %d.')
SEAL1_TIP = (SEAL_TIP % ('third', SEAL_DMG, SEAL_K, SEAL_R) + STR_LINE +
             "|n|n|cffffe080Level 10: M'uru waits at the Sunwell. Only Gathios can wound it.|r")
SEAL2_TIP = SEAL_TIP % ('second', SEAL_DMG, SEAL_K, SEAL_R) + STR_LINE
LIGHT_TIP = ('Every spell Gathios casts gives him one Light (at most %d; they all fade %d seconds after the last one). '
             'Each Light: +%d%% damage (attacks and spells) and %d%% of his attack damage back as life.'
             % (LIGHT_MAX, LIGHT_T, LIGHT_DMG * 100, LIGHT_LS * 100))

# (id, base, name, levels, {field: value or [per level]})
NEW_ABILITIES = [
    (SEAL, 'ACev', 'Seal of Command', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNCommand.blp', 'abpx': 1, 'abpy': 1,
                                          'atp1': 'Seal of Command', 'aub1': SEAL1_TIP}),
    (SEAL2, 'ACev', 'Seal of Command', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNCommand.blp', 'abpx': 1, 'abpy': 1,
                                           'atp1': "Seal of Command (Light of M'uru)", 'aub1': SEAL2_TIP}),
    (LIGHT, 'ACev', 'Stolen Light', 1, {'Eev1': 0.0, 'aart': PP + 'PASBTNBrilliance.blp', 'abpx': 2, 'abpy': 1,
                                        'atp1': 'Stolen Light', 'aub1': LIGHT_TIP}),
    (STUN, 'AHtb', 'Gathios (stun)', 2, {'Htb1': 0.0, 'adur': [R_STUN, BOUNCE_STUN], 'ahdu': [R_STUN, BOUNCE_STUN],
                                         'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'amat': '', 'amsp': 5000,
                                         'atar': UNIT_TARGET}),
    (CONSEC, 'AId1', 'Consecration (armor)', 1, {'Idef': W_ARMOR}),
    (TR_STR, 'AIa1', "Light of M'uru (strength)", 1, {'Istr': TR_STATS[0], 'Iagi': 0, 'Iint': 0}),
    (TR_HP, 'AIlf', "Light of M'uru (life)", 1, {'Ilif': TR_STATS[1]}),
    (TR_ARM, 'AId1', "Light of M'uru (armor)", 1, {'Idef': TR_STATS[2]}),
    (TR_AS, 'AIsx', "Light of M'uru (attack speed)", 1, {'Isx1': TR_ASK}),
    (TR_LS, 'AIva', "Light of M'uru (life steal)", 1, {'Ivam': TR_LSK}),
    (TR_MS, 'AIms', "Light of M'uru (speed)", 1, {'Imvb': TR_STATS[3]}),
]


def w3a_entries():
    return ability_entries(spells(), NEW_ABILITIES)


def hero_mods(model, icon):
    return [
        ('unam', 3, NAME), ('upro', 3, PROPER), ('utip', 3, 'Hire |cffffcc00Gathios the Shatterer|r'), ('utub', 3, BLURB),
        ('umdl', 3, model), ('usca', 1, 0.7), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join((Q, W, E, R))), ('uabi', 3, 'AInv,%s,%s' % (SEAL, LIGHT)), ('ufoo', 0, 5),
        ('urac', 3, 'human'), ('ubpx', 0, 3), ('ubpy', 0, 1)] + STATS


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, "M'uru"), ('utip', 3, "M'uru"),
        ('ides', 3, "The naaru of the Sunwell, drained by the Blood Knights. It comes to try Gathios at level 10."),
        ('uico', 3, P + 'BTNOrbOfLightning.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'other'),
        ('umdl', 3, NAARU), ('usca', 1, BOSS_SCALE), ('usnd', 3, ''), ('ucol', 2, 48.0), ('ussc', 1, 3.0),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'missile'), ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'PriestMissile', 'PriestMissile.mdl'))),
        ('ua1z', 0, 900), ('ua1r', 0, BOSS_RANGE), ('ua1g', 3, 'ground,structure,debris,item,ward,air'),
        ('uaen', 0, 1), ('ulpz', 2, 220.0), ('uimz', 2, 200.0),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'large'), ('umvs', 0, 200), ('umvt', 3, 'hover'),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    return [('nfsh', BOSS, boss)]


def w3t_entries():
    lines = ['+%d strength' % TR_STATS[0], '+%d hit points' % TR_STATS[1], '+%d armor' % TR_STATS[2],
             '+%d%% attack speed' % (TR_ASK * 100), '%d%% life steal' % (TR_LSK * 100),
             '+%d movement speed' % TR_STATS[3],
             'Carried by Gathios: his spells deal %d%% more, and Hammer of Justice leaps on to %d more enemies'
             % (TR_SPELL * 100, BOUNCE_N)]
    body = '|n'.join(lines)
    name = "Light of M'uru"
    return [('ofro', TROPHY, [
        ('unam', 3, '|cffffe080%s|r' % name), ('utip', 3, '|cffffe080%s|r' % name),
        ('utub', 3, body + "|n|cffffe080What was left of M'uru's Light, won at the Sunwell by Gathios.|r"),
        ('ides', 3, body),
        ('iabi', 3, ','.join((TR_STR, TR_HP, TR_ARM, TR_AS, TR_LS, TR_MS))),
        ('iico', 3, P + 'BTNOrbOfLightning.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iusa', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': "Blood Knight... you still carry what you stole from me. The Sunwell remembers, and so do I.",
    'come': "Gathios. Every Light you ever wielded was torn from me. Come and pay for it.",
    'return': "You ran. The Light does not forget a thief.",
    'neg': "Feel what you left of me!",
    'void': "From the emptiness you made, they come.",
    'ent': "The Light... is gone. Only hunger remains. I am ENTROPIUS!",
    'hole': "All things fall inward.",
    'withdraw': "Flee, then. The void will keep.",
    'fall': "At last... the Light... returns...",
    'ascend': "M'uru's Light is mine again - and this time it was given, not taken!",
}

GLOBALS = '''    // ---- Gathios (gathios.py)
    hashtable GA_HT = null
    group GA_G = null
    group GA_Adds = null
    boolean GA_Spell = false
    trigger GA_TrgBoss = null
    real GA_Clock = 0.0
    unit GA_Cur = null
    unit GA_Best = null
    location GA_Loc = null
    integer GA_N = 0
    integer array GA_PK
    unit array GA_PC
    unit array GA_PU
    real array GA_PX
    real array GA_PY
    real array GA_PT
    integer array GA_PL
    effect array GA_PF
    integer GA_ZN = 0
    integer array GA_ZK
    unit array GA_ZC
    real array GA_ZX
    real array GA_ZY
    real array GA_ZT
    integer array GA_ZI
    integer array GA_ZL
    effect array GA_ZF
    effect array GA_ZG
    integer GA_LN = 0
    lightning array GA_LL
    real array GA_LT
    integer GA_JN = 0
    unit array GA_JU
    real array GA_JSX
    real array GA_JSY
    real array GA_JTX
    real array GA_JTY
    integer array GA_JI
    player GA_TestP = null
    integer GA_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Gathios the Shatterer (gathios.py): Seal of Command, Stolen Light, his spells, the trial of the Sunwell
//  hero keys (GA_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Light of M'uru,
//    6 pending ceremony), 1 state clock, 2 M'uru, 3 far clock, 4 fight ticks, 5 lines said (bits), 6 first Black Hole
//    second, 10 attacks counted for the Seal, 11 attack immunity until (GA_Clock), 12 Blessing ready at, 13 its effect,
//    14 Consecration armor on, 20 Light, 21 its last gain, 26/27 Light of M'uru effects
//  M'uru / add keys: 50 Gathios, 51 phase (1 M'uru, 2 Entropius)
//  pending list (GA_P*): kind 1 the hammer lands (GA_PU), 2 Darkness opens, 3 a Black Hole opens
//  zones (GA_Z*): kind 1 Consecration (GA_ZC Gathios), 2 Darkness, 3 Black Hole (GA_ZC M'uru)
//===========================================================================
function GA_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function GA_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function GA_Won takes unit h returns boolean
    return LoadInteger(GA_HT, GetHandleId(h), 0) == 5
endfunction

function GA_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

// his spells: the Light of M'uru
function GA_SpellK takes unit h returns real
    if UnitHasItemOfTypeBJ(h, '@TROPHY@') then
        return 1.0 + @TR_SPELL@
    endif
    return 1.0
endfunction

function GA_Z takes real x, real y returns real
    call MoveLocation(GA_Loc, x, y)
    return GetLocationZ(GA_Loc)
endfunction

function GA_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function GA_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function GA_SayM takes unit u, string s returns nothing
    call Msg("|cffd8c8ff" + GetUnitName(u) + ":|r \"" + s + "\"")
    call GA_Float(u, s, 216, 200, 255)
endfunction

function GA_SayG takes unit u, string s returns nothing
    call Msg("|cffffe080Gathios:|r \"" + s + "\"")
    call GA_Float(u, s, 255, 224, 128)
endfunction

// a beam for half a second
function GA_Beam takes string kind, real x1, real y1, real z1, real x2, real y2, real z2 returns nothing
    if GA_LN >= 60 then
        return
    endif
    set GA_LL[GA_LN] = AddLightningEx(kind, true, x1, y1, GA_Z(x1, y1) + z1, x2, y2, GA_Z(x2, y2) + z2)
    set GA_LT[GA_LN] = 0.5
    set GA_LN = GA_LN + 1
endfunction

function GA_Stun takes unit c, unit u, integer lv returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, '@STUN@')
    call SetUnitAbilityLevel(d, '@STUN@', lv)
    call IssueTargetOrder(d, "thunderbolt", u)
    set d = null
endfunction

// d to every foe of c within r of (x, y) but skip; stun > 0: that stun level
function GA_Area takes unit c, real x, real y, real r, real d, integer stun, unit skip returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != skip and GA_Foe(u, GetOwningPlayer(c)) then
            set GA_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set GA_Spell = false
            set n = n + 1
            if stun > 0 and GetWidgetLife(u) > 0.405 then
                call GA_Stun(c, u, stun)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

// the nearest foe of c within r of (x, y) that is not in done
function GA_Next takes unit c, real x, real y, real r, group done returns unit
    local group g = CreateGroup()
    local unit u
    local real bd = 99999999.0
    local real dx
    local real dy
    set GA_Best = null
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if not IsUnitInGroup(u, done) and GA_Foe(u, GetOwningPlayer(c)) and IsUnitVisible(u, GetOwningPlayer(c)) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            if dx * dx + dy * dy < bd then
                set bd = dx * dx + dy * dy
                set GA_Best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return GA_Best
endfunction

function GA_Add takes integer kind, unit c, unit u, real x, real y, real t, integer lv, effect f returns nothing
    if GA_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set GA_PK[GA_N] = kind
    set GA_PC[GA_N] = c
    set GA_PU[GA_N] = u
    set GA_PX[GA_N] = x
    set GA_PY[GA_N] = y
    set GA_PT[GA_N] = t
    set GA_PL[GA_N] = lv
    set GA_PF[GA_N] = f
    set GA_N = GA_N + 1
endfunction

function GA_WDmg takes integer lv returns real
    if lv <= 1 then
        return @W_L1@
    elseif lv == 2 then
        return @W_L2@
    endif
    return @W_L3@
endfunction

function GA_EDr takes integer lv returns real
    if lv <= 1 then
        return @E_D1@
    elseif lv == 2 then
        return @E_D2@
    endif
    return @E_D3@
endfunction

// a zone: 1 Consecration (c = Gathios, lv = its level), 2 Darkness, 3 Black Hole (c = M'uru)
function GA_Zone takes integer kind, unit c, real x, real y, real t, integer lv returns nothing
    local effect f = null
    local effect g = null
    if GA_ZN >= 40 then
        return
    endif
    if kind == 1 then
        set f = AddSpecialEffect("@CONSFX@", x, y)
        call BlzSetSpecialEffectScale(f, @W_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 255, 220, 120)
    elseif kind == 2 then
        set f = AddSpecialEffect("@DND@", x, y)
        call BlzSetSpecialEffectScale(f, @DARK_R@ / 400.0)
        call BlzSetSpecialEffectColor(f, 70, 20, 110)
    else
        set f = AddSpecialEffect("@DND@", x, y)
        call BlzSetSpecialEffectScale(f, @HOLE_R@ / 400.0)
        call BlzSetSpecialEffectColor(f, 40, 0, 70)
        set g = AddSpecialEffect("@HOLEFX@", x, y)
        call BlzSetSpecialEffectScale(g, 2.2)
        call BlzSetSpecialEffectColor(g, 50, 0, 80)
    endif
    set GA_ZK[GA_ZN] = kind
    set GA_ZC[GA_ZN] = c
    set GA_ZX[GA_ZN] = x
    set GA_ZY[GA_ZN] = y
    set GA_ZT[GA_ZN] = t
    set GA_ZI[GA_ZN] = 0
    set GA_ZL[GA_ZN] = lv
    set GA_ZF[GA_ZN] = f
    set GA_ZG[GA_ZN] = g
    set GA_ZN = GA_ZN + 1
    set f = null
    set g = null
endfunction

// the Black Hole pulls every foe of M'uru within reach towards its heart
function GA_Pull takes unit c, real x, real y returns nothing
    local group g = CreateGroup()
    local unit u
    local real dx
    local real dy
    local real d
    local real nx
    local real ny
    call GroupEnumUnitsInRange(g, x, y, @HOLE_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GA_Foe(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_FLYING) then
            set dx = x - GetUnitX(u)
            set dy = y - GetUnitY(u)
            set d = SquareRoot(dx * dx + dy * dy)
            if d > 40.0 then
                set nx = GetUnitX(u) + dx / d * @HOLE_STEP@
                set ny = GetUnitY(u) + dy / d * @HOLE_STEP@
                if not IsTerrainPathable(nx, ny, PATHING_TYPE_WALKABILITY) then
                    call SetUnitX(u, nx)
                    call SetUnitY(u, ny)
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// the hammer lands: his numbers; the Light of M'uru sends it on
function GA_Hammer takes unit c, unit t, integer lv returns nothing
    local real d = (@Q0@ + @Q1@ * lv + @Q_K@ * GA_Str(c)) * GA_SpellK(c)
    local group done
    local unit u
    local unit prev = t
    local integer n = 0
    if GetWidgetLife(t) <= 0.405 then
        return
    endif
    set GA_Spell = true
    call UnitDamageTarget(c, t, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set GA_Spell = false
    call DestroyEffect(AddSpecialEffectTarget("@HOLY@", t, "origin"))
    if not UnitHasItemOfTypeBJ(c, '@TROPHY@') then
        return
    endif
    set done = CreateGroup()
    call GroupAddUnit(done, t)
    loop
        exitwhen n >= @BOUNCE_N@
        set u = GA_Next(c, GetUnitX(prev), GetUnitY(prev), @BOUNCE_R@, done)
        exitwhen u == null
        call GroupAddUnit(done, u)
        call GA_Beam("HWPB", GetUnitX(prev), GetUnitY(prev), 60.0, GetUnitX(u), GetUnitY(u), 60.0)
        set GA_Spell = true
        call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        set GA_Spell = false
        call DestroyEffect(AddSpecialEffectTarget("@HOLY@", u, "origin"))
        if GetWidgetLife(u) > 0.405 then
            call GA_Stun(c, u, 2)
        endif
        set prev = u
        set n = n + 1
    endloop
    call DestroyGroup(done)
    set done = null
    set u = null
    set prev = null
endfunction

function GA_Land takes integer i returns nothing
    local unit c = GA_PC[i]
    call DestroyEffect(GA_PF[i])
    if GetUnitTypeId(c) == 0 then
        set c = null
        return
    endif
    if GA_PK[i] == 1 then
        call GA_Hammer(c, GA_PU[i], GA_PL[i])
    elseif GA_PK[i] == 2 then
        call GA_Zone(2, c, GA_PX[i], GA_PY[i], @DARK_T@, 0)
    else
        call GA_Zone(3, c, GA_PX[i], GA_PY[i], @HOLE_T@, 0)
        call GA_Fx("@RIFTFX@", GA_PX[i], GA_PY[i], 1.6, 120, 60, 170)
    endif
    set c = null
endfunction

// a zone every 0.05 s (the damage every half second)
function GA_ZoneTick takes integer i returns nothing
    local unit c = GA_ZC[i]
    local real a
    local real r
    if GA_ZK[i] == 3 then
        call GA_Pull(c, GA_ZX[i], GA_ZY[i])
    endif
    if ModuloInteger(GA_ZI[i], 10) == 0 then
        if GA_ZK[i] == 1 then
            call GA_Area(c, GA_ZX[i], GA_ZY[i], @W_R@, (GA_WDmg(GA_ZL[i]) + @W_K@ * GA_Str(c)) * GA_SpellK(c), 0, null)
            set a = GetRandomReal(0.0, 6.2832)
            set r = GetRandomReal(0.0, @W_R@ - 40.0)
            call DestroyEffect(AddSpecialEffect("@HOLY@", GA_ZX[i] + r * Cos(a), GA_ZY[i] + r * Sin(a)))
        elseif GA_ZK[i] == 2 then
            call GA_Area(c, GA_ZX[i], GA_ZY[i], @DARK_R@, @DARK_DMG@, 0, null)
        else
            call GA_Area(c, GA_ZX[i], GA_ZY[i], @HOLE_CORE@, @HOLE_DMG@, 0, null)
        endif
    endif
    set c = null
endfunction

// one leap step (0.05 s)
function GA_Leap takes integer i returns boolean
    local unit c = GA_JU[i]
    local integer n = GA_JI[i] + 1
    local real f = n / @LEAP_N@.0
    local real x
    local real y
    local integer lv
    set GA_JI[i] = n
    if GetWidgetLife(c) > 0.405 then
        call SetUnitX(c, GA_JSX[i] + (GA_JTX[i] - GA_JSX[i]) * f)
        call SetUnitY(c, GA_JSY[i] + (GA_JTY[i] - GA_JSY[i]) * f)
        call SetUnitFlyHeight(c, 900.0 * f * (1.0 - f), 0.0)
    endif
    if n < @LEAP_N@ and GetWidgetLife(c) > 0.405 then
        set c = null
        return false
    endif
    call SetUnitFlyHeight(c, 0.0, 0.0)
    call SetUnitPathing(c, true)
    call PauseUnit(c, false)
    call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
    if GetWidgetLife(c) > 0.405 then
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        if @A_LAND@ >= 0 then
            call SetUnitAnimationByIndex(c, @A_LAND@)
        endif
        call DestroyEffect(AddSpecialEffect("@CLAP@", x, y))
        call DestroyEffect(AddSpecialEffect("@STOMP@", x, y))
        call DestroyEffect(AddSpecialEffect("@DUST@", x, y))
        call GA_Fx("@HOLY@", x, y, 2.5, 255, 230, 150)
        call TerrainDeformCrater(x, y, @R_R@, 50.0, 500, false)
        call GA_Area(c, x, y, @R_R@, (@R_DMG@ + @R_K@ * GA_Str(c)) * GA_SpellK(c), 1, null)
        set lv = IMaxBJ(GetUnitAbilityLevel(c, '@W@'), 1)
        call GA_Zone(1, c, x, y, @W_T@, lv)
    endif
    set c = null
    return true
endfunction

// 0.05 s: the clock, the pending strikes, the zones, the beams, the leaps
function GA_Fast takes nothing returns nothing
    local integer i = 0
    set GA_Clock = GA_Clock + 0.05
    loop
        exitwhen i >= GA_N
        set GA_PT[i] = GA_PT[i] - 0.05
        if GA_PT[i] <= 0.0 then
            call GA_Land(i)
            set GA_N = GA_N - 1
            set GA_PK[i] = GA_PK[GA_N]
            set GA_PC[i] = GA_PC[GA_N]
            set GA_PU[i] = GA_PU[GA_N]
            set GA_PX[i] = GA_PX[GA_N]
            set GA_PY[i] = GA_PY[GA_N]
            set GA_PT[i] = GA_PT[GA_N]
            set GA_PL[i] = GA_PL[GA_N]
            set GA_PF[i] = GA_PF[GA_N]
            set GA_PC[GA_N] = null
            set GA_PU[GA_N] = null
            set GA_PF[GA_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= GA_ZN
        set GA_ZT[i] = GA_ZT[i] - 0.05
        if GetUnitTypeId(GA_ZC[i]) == 0 or (GA_ZK[i] > 1 and GetWidgetLife(GA_ZC[i]) <= 0.405) then
            set GA_ZT[i] = 0.0
        endif
        if GA_ZT[i] > 0.0 then
            call GA_ZoneTick(i)
            set GA_ZI[i] = GA_ZI[i] + 1
            set i = i + 1
        else
            call DestroyEffect(GA_ZF[i])
            if GA_ZG[i] != null then
                call DestroyEffect(GA_ZG[i])
            endif
            set GA_ZN = GA_ZN - 1
            set GA_ZK[i] = GA_ZK[GA_ZN]
            set GA_ZC[i] = GA_ZC[GA_ZN]
            set GA_ZX[i] = GA_ZX[GA_ZN]
            set GA_ZY[i] = GA_ZY[GA_ZN]
            set GA_ZT[i] = GA_ZT[GA_ZN]
            set GA_ZI[i] = GA_ZI[GA_ZN]
            set GA_ZL[i] = GA_ZL[GA_ZN]
            set GA_ZF[i] = GA_ZF[GA_ZN]
            set GA_ZG[i] = GA_ZG[GA_ZN]
            set GA_ZC[GA_ZN] = null
            set GA_ZF[GA_ZN] = null
            set GA_ZG[GA_ZN] = null
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= GA_LN
        set GA_LT[i] = GA_LT[i] - 0.05
        if GA_LT[i] <= 0.0 then
            call DestroyLightning(GA_LL[i])
            set GA_LN = GA_LN - 1
            set GA_LL[i] = GA_LL[GA_LN]
            set GA_LT[i] = GA_LT[GA_LN]
            set GA_LL[GA_LN] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= GA_JN
        if GA_Leap(i) then
            set GA_JN = GA_JN - 1
            set GA_JU[i] = GA_JU[GA_JN]
            set GA_JSX[i] = GA_JSX[GA_JN]
            set GA_JSY[i] = GA_JSY[GA_JN]
            set GA_JTX[i] = GA_JTX[GA_JN]
            set GA_JTY[i] = GA_JTY[GA_JN]
            set GA_JI[i] = GA_JI[GA_JN]
            set GA_JU[GA_JN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- Stolen Light
function GA_Light takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer n = IMinBJ(LoadInteger(GA_HT, k, 20) + 1, @LIGHT_MAX@)
    call SaveInteger(GA_HT, k, 20, n)
    call SaveReal(GA_HT, k, 21, GA_Clock)
    call GA_Float(h, "Light " + I2S(n), 255, 230, 140)
endfunction

//---------------------------------------------------------------- spells
function GA_CastQ takes unit c, unit t returns nothing
    local real dx
    local real dy
    if t == null then
        return
    endif
    set dx = GetUnitX(t) - GetUnitX(c)
    set dy = GetUnitY(t) - GetUnitY(c)
    call GA_Add(1, c, t, 0.0, 0.0, SquareRoot(dx * dx + dy * dy) / @Q_SPEED@ + 0.05, GetUnitAbilityLevel(c, '@Q@'), null)
endfunction

function GA_CastW takes unit c returns nothing
    call GA_Fx("@HOLY@", GetUnitX(c), GetUnitY(c), 2.0, 255, 230, 150)
    call GA_Zone(1, c, GetUnitX(c), GetUnitY(c), @W_T@, GetUnitAbilityLevel(c, '@W@'))
endfunction

function GA_CastR takes unit c returns nothing
    if GA_JN >= 20 then
        return
    endif
    set GA_JU[GA_JN] = c
    set GA_JSX[GA_JN] = GetUnitX(c)
    set GA_JSY[GA_JN] = GetUnitY(c)
    set GA_JTX[GA_JN] = GetSpellTargetX()
    set GA_JTY[GA_JN] = GetSpellTargetY()
    set GA_JI[GA_JN] = 0
    set GA_JN = GA_JN + 1
    call UnitAddAbility(c, 'Amrf')
    call UnitRemoveAbility(c, 'Amrf')
    call SetUnitPathing(c, false)
    call PauseUnit(c, true)
    if @A_LEAP@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_LEAP@)
    endif
endfunction

function GA_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if GetUnitTypeId(c) == '@HERO@' then
        if id == '@Q@' then
            call GA_CastQ(c, GetSpellTargetUnit())
            call GA_Light(c)
        elseif id == '@W@' then
            call GA_CastW(c)
            call GA_Light(c)
        elseif id == '@R@' then
            call GA_CastR(c)
            call GA_Light(c)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------- damage
function GA_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    local integer k
    local integer n
    local integer lv
    // M'uru: only Gathios hurts it (a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(GA_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (GA_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        set h = null
    endif
    // Stolen Light: more damage
    if GetUnitTypeId(s) == '@HERO@' then
        set n = LoadInteger(GA_HT, GetHandleId(s), 20)
        if n > 0 then
            call BlzSetEventDamage(GetEventDamage() * (1.0 + @LIGHT_DMG@ * n))
        endif
    endif
    // Blessing of Protection
    if GetUnitTypeId(v) == '@HERO@' and GetEventDamage() > 0.0 then
        set k = GetHandleId(v)
        set lv = GetUnitAbilityLevel(v, '@E@')
        if BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL then
            if GA_Clock < LoadReal(GA_HT, k, 11) then
                call BlzSetEventDamage(0.0)
            elseif lv > 0 and GA_Clock >= LoadReal(GA_HT, k, 12) and GetWidgetLife(v) - GetEventDamage() < BlzGetUnitMaxHP(v) * @E_AT@ then
                call SaveReal(GA_HT, k, 11, GA_Clock + @E_IMM@)
                call SaveReal(GA_HT, k, 12, GA_Clock + @E_CD@)
                if LoadEffectHandle(GA_HT, k, 13) == null then
                    call SaveEffectHandle(GA_HT, k, 13, AddSpecialEffectTarget("@DIVINE@", v, "origin"))
                endif
                call GA_Float(v, "Blessing of Protection", 255, 240, 160)
                call BlzSetEventDamage(0.0)
            endif
        elseif lv > 0 then
            call BlzSetEventDamage(GetEventDamage() * (1.0 - GA_EDr(lv)))
        endif
    endif
    set s = null
    set v = null
endfunction

// Seal of Command, the Light's life steal
function GA_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer k
    local integer c
    local integer every = @SEAL_EVERY@
    local real d = GetEventDamage()
    if GetUnitTypeId(s) == '@HERO@' and d > 0.0 and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not GA_Spell and IsUnitEnemy(v, GetOwningPlayer(s)) and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set k = GetHandleId(s)
        if LoadInteger(GA_HT, k, 20) > 0 then
            call SetWidgetLife(s, GetWidgetLife(s) + d * @LIGHT_LS@ * LoadInteger(GA_HT, k, 20))
        endif
        if GA_Won(s) then
            set every = @SEAL_EVERY2@
        endif
        set c = LoadInteger(GA_HT, k, 10) + 1
        if c >= every then
            set c = 0
            call GA_Fx("@HOLY@", GetUnitX(v), GetUnitY(v), 1.4, 255, 230, 150)
            call DestroyEffect(AddSpecialEffectTarget("@SEALFX@", v, "chest"))
            call GA_Area(s, GetUnitX(v), GetUnitY(v), @SEAL_R@, @SEAL_DMG@ + @SEAL_K@ * GA_Str(s), 0, null)
        endif
        call SaveInteger(GA_HT, k, 10, c)
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- the trial of the Sunwell
function GA_Spot takes unit h, real d returns location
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

function GA_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(GA_HT, GetHandleId(u), 50) == GA_Cur then
        call GroupRemoveUnit(GA_Adds, u)
        call FlushChildHashtable(GA_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function GA_ClearAdds takes unit h returns nothing
    set GA_Cur = h
    call ForGroup(GA_Adds, function GA_ClearEach)
endfunction

function GA_AddUnit takes unit h, unit e, integer id, real a returns nothing
    local real x = GetUnitX(e) + 250.0 * Cos(a)
    local real y = GetUnitY(e) + 250.0 * Sin(a)
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, a * bj_RADTODEG)
    call SaveUnitHandle(GA_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(GA_Adds, n)
    call GA_Fx("@RIFTFX@", x, y, 1.0, 120, 60, 170)
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', @ADD_LIFE@)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function GA_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(GA_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null then
        call GroupRemoveUnit(GA_Adds, u)
        call FlushChildHashtable(GA_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function GA_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = GA_Spot(h, 500.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(GA_HT, GetHandleId(e), 50, h)
    call SaveInteger(GA_HT, GetHandleId(e), 51, 1)
    call TriggerRegisterUnitEvent(GA_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SetUnitPropWindow(e, 0.0)
    call SaveInteger(GA_HT, k, 0, 2)
    call SaveUnitHandle(GA_HT, k, 2, e)
    call SaveReal(GA_HT, k, 3, 0.0)
    call SaveInteger(GA_HT, k, 4, 0)
    call SaveInteger(GA_HT, k, 5, 0)
    call SaveInteger(GA_HT, k, 6, 0)
    call GA_Fx("@WIN@", GetUnitX(e), GetUnitY(e), 1.5, 255, 255, 255)
    call GA_Fx("@HOLY@", GetUnitX(e), GetUnitY(e), 3.0, 255, 255, 255)
    call PingMinimap(GetUnitX(e), GetUnitY(e), 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cffd8c8ffM'uru|r descends to try " + GetPlayerName(GetOwningPlayer(h)) + "'s Gathios at the Sunwell. Only Gathios can wound it.")
    if again then
        call GA_SayM(e, "@L_RETURN@")
    else
        call GA_SayM(e, "@L_COME@")
    endif
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function GA_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(GA_HT, k, 2)
    if e != null and GetUnitTypeId(e) != 0 then
        call GA_SayM(e, "@L_WITHDRAW@")
        call GA_Fx("@RIFTFX@", GetUnitX(e), GetUnitY(e), 1.6, 120, 60, 170)
        call FlushChildHashtable(GA_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call GA_ClearAdds(h)
    call RemoveSavedHandle(GA_HT, k, 2)
    call SaveInteger(GA_HT, k, 0, 3)
    call SaveReal(GA_HT, k, 1, @REST@)
    call Msg("|cffd8c8ffM'uru withdraws|r (" + why + "). It returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Gathios in @REST_I@ seconds.")
    set e = null
endfunction

function GA_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(GA_HT, k, 0, 4)
    call SaveReal(GA_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call GA_Fx("@WIN@", GetUnitX(h), GetUnitY(h), 1.5, 255, 240, 180)
    call GA_Fx("@HOLY@", GetUnitX(h), GetUnitY(h), 3.0, 255, 240, 180)
    call GA_SayG(h, "@L_ASCEND@")
endfunction

function GA_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(GA_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call UnitRemoveAbility(h, '@SEAL@')
    call UnitAddAbility(h, '@SEAL2@')
    call UnitMakeAbilityPermanent(h, true, '@SEAL2@')
    call BlzSetHeroProperName(h, "@WON_PROPER@")
    call BlzSetUnitName(h, "@WON_NAME@")
    if LoadEffectHandle(GA_HT, k, 26) == null then
        call SaveEffectHandle(GA_HT, k, 26, AddSpecialEffectTarget("@WONFX@", h, "hand left"))
        call SaveEffectHandle(GA_HT, k, 27, AddSpecialEffectTarget("@WONFX@", h, "hand right"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@RESFX@", h, "origin"))
    set it = CreateItem('@TROPHY@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffd8c8ffEntropius is undone!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Gathios rises as |cffffe080the Light of M'uru|r: Seal of Command every second attack, and the Light of M'uru - his hammer leaps on to two more enemies.")
    set it = null
endfunction

function GA_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(GA_HT, GetHandleId(e), 50)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call GA_SayM(e, "@L_FALL@")
    call GA_Fx("@WIN@", x, y, 2.0, 255, 255, 255)
    call GA_Fx("@HOLY@", x, y, 4.0, 255, 255, 255)
    call GA_Fx("@RIFTFX@", x, y, 2.0, 120, 60, 170)
    call FlushChildHashtable(GA_HT, GetHandleId(e))
    call ShowUnit(e, false)
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(GA_HT, GetHandleId(h), 2)
        call GA_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call GA_Ceremony(h)
        else
            call SaveInteger(GA_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// Negative Energy: a beam from M'uru that jumps from Gathios to more of his side
function GA_Negative takes unit h, unit e, real mult returns nothing
    local group done = CreateGroup()
    local unit u = null
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    local real z = 250.0
    local integer n = 0
    if GetWidgetLife(h) > 0.405 and IsUnitInRange(h, e, 1500.0) then
        set u = h
    else
        set u = GA_Next(e, x, y, 900.0, done)
    endif
    loop
        exitwhen u == null or n >= @NEG_N@
        call GroupAddUnit(done, u)
        call GA_Beam("AFOD", x, y, z, GetUnitX(u), GetUnitY(u), 60.0)
        call UnitDamageTarget(e, u, @NEG_DMG@ * mult, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        call DestroyEffect(AddSpecialEffectTarget("@NEGFX@", u, "chest"))
        set x = GetUnitX(u)
        set y = GetUnitY(u)
        set z = 60.0
        set n = n + 1
        set u = GA_Next(e, x, y, @NEG_R@, done)
    endloop
    call DestroyGroup(done)
    set done = null
    set u = null
endfunction

// half life: M'uru falls into Entropius
function GA_Entropius takes unit h, unit e, integer s returns nothing
    call SaveInteger(GA_HT, GetHandleId(e), 51, 2)
    call SaveInteger(GA_HT, GetHandleId(h), 6, s + @HOLE_FIRST@)
    call BlzSetUnitName(e, "Entropius")
    call SetUnitVertexColor(e, @ENT_R@, @ENT_G@, @ENT_B@, 255)
    call SetUnitScale(e, @ENT_SCALE@, @ENT_SCALE@, @ENT_SCALE@)
    call BlzSetUnitBaseDamage(e, R2I(I2R(BlzGetUnitBaseDamage(e, 0)) * @ENT_DMG@), 0)
    call BlzSetUnitAttackCooldown(e, BlzGetUnitAttackCooldown(e, 0) / @ENT_AS@, 0)
    call SetUnitPropWindow(e, GetUnitDefaultPropWindow(e) * bj_DEGTORAD)
    call GA_Fx("@RIFTFX@", GetUnitX(e), GetUnitY(e), 2.5, 120, 60, 170)
    call GA_Fx("@DOOMFX@", GetUnitX(e), GetUnitY(e), 2.0, 120, 60, 170)
    call GA_SayM(e, "@L_ENT@")
    call IssueTargetOrder(e, "attack", h)
endfunction

// one tick (0.25 s) of the fight
function GA_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(GA_HT, k, 4) + 1
    local integer said = LoadInteger(GA_HT, k, 5)
    local integer phase = LoadInteger(GA_HT, GetHandleId(e), 51)
    local integer s
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local real mult = 1.0
    local effect f
    call SaveInteger(GA_HT, k, 4, t)
    // the far rule
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(GA_HT, k, 3, 0.0)
    else
        call SaveReal(GA_HT, k, 3, LoadReal(GA_HT, k, 3) + 0.25)
        if LoadReal(GA_HT, k, 3) >= @FAR_TIME@ then
            call GA_Withdraw(h, "Gathios fled")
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
    if phase == 2 then
        set mult = @ENT_DMG@
    endif
    // half life: Entropius
    if phase == 1 and pct <= @ENT_AT@ then
        call GA_Entropius(h, e, s)
        set phase = 2
        set mult = @ENT_DMG@
    endif
    // Negative Energy
    if ModuloInteger(s, @NEG_EVERY@) == 0 then
        call GA_Negative(h, e, mult)
        if BlzBitAnd(said, 1) == 0 then
            set said = said + 1
            call GA_SayM(e, "@L_NEG@")
        endif
    endif
    // Darkness on his spot
    if ModuloInteger(s + @DARK_OFFSET@, @DARK_EVERY@) == 0 then
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @DARK_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 150, 60, 220)
        call GA_Add(2, e, null, GetUnitX(h), GetUnitY(h), @DARK_DELAY@, 0, f)
    endif
    // voidwalkers
    if s >= @VOID_OFFSET@ and ModuloInteger(s - @VOID_OFFSET@, @VOID_EVERY@) == 0 then
        set a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
        if BlzBitAnd(said, 2) == 0 then
            set said = said + 2
            call GA_SayM(e, "@L_VOID@")
        endif
        if phase == 2 then
            call GA_AddUnit(h, e, '@VOID2@', a + 1.3)
            call GA_AddUnit(h, e, '@VOID2@', a - 1.3)
        else
            call GA_AddUnit(h, e, '@VOID1@', a + 1.3)
            call GA_AddUnit(h, e, '@VOID1@', a - 1.3)
        endif
    endif
    // Entropius: a Black Hole on his spot
    if phase == 2 and s >= LoadInteger(GA_HT, k, 6) and ModuloInteger(s - LoadInteger(GA_HT, k, 6), @HOLE_EVERY@) == 0 then
        if BlzBitAnd(said, 4) == 0 then
            set said = said + 4
            call GA_SayM(e, "@L_HOLE@")
        endif
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @HOLE_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 90, 20, 140)
        call GA_Add(3, e, null, GetUnitX(h), GetUnitY(h), @HOLE_DELAY@, 0, f)
    endif
    call SaveInteger(GA_HT, k, 5, said)
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Gathios
function GA_OnOwnZone takes unit h returns boolean
    local integer i = 0
    loop
        exitwhen i >= GA_ZN
        if GA_ZK[i] == 1 and GA_ZC[i] == h and IsUnitInRangeXY(h, GA_ZX[i], GA_ZY[i], @W_R@) then
            return true
        endif
        set i = i + 1
    endloop
    return false
endfunction

function GA_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(GA_HT, k, 0)
    local real t
    local unit e
    local boolean alive = GetWidgetLife(h) > 0.405
    // Stolen Light fades
    if LoadInteger(GA_HT, k, 20) > 0 and (GA_Clock - LoadReal(GA_HT, k, 21) >= @LIGHT_T@ or not alive) then
        call SaveInteger(GA_HT, k, 20, 0)
    endif
    // Blessing of Protection ends
    if LoadEffectHandle(GA_HT, k, 13) != null and GA_Clock >= LoadReal(GA_HT, k, 11) then
        call DestroyEffect(LoadEffectHandle(GA_HT, k, 13))
        call RemoveSavedHandle(GA_HT, k, 13)
    endif
    // standing on his Consecration
    if alive and GA_OnOwnZone(h) then
        if LoadInteger(GA_HT, k, 14) == 0 then
            call UnitAddAbility(h, '@CONSEC@')
            call SaveInteger(GA_HT, k, 14, 1)
        endif
    elseif LoadInteger(GA_HT, k, 14) != 0 then
        call UnitRemoveAbility(h, '@CONSEC@')
        call SaveInteger(GA_HT, k, 14, 0)
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(GA_HT, k, 1) - 0.25
        call SaveReal(GA_HT, k, 1, t)
        if t <= 0.0 and alive then
            call GA_Start(h, st == 3)
        endif
    elseif st == 2 then
        set e = LoadUnitHandle(GA_HT, k, 2)
        if not alive then
            call GA_Withdraw(h, "Gathios fell")
        elseif e == null or GetUnitTypeId(e) == 0 then
            call SaveInteger(GA_HT, k, 0, 3)
            call SaveReal(GA_HT, k, 1, @REST@)
        else
            call GA_Fight(h, e)
        endif
    elseif st == 4 then
        set t = LoadReal(GA_HT, k, 1) - 0.25
        call SaveReal(GA_HT, k, 1, t)
        if t <= 0.0 then
            call GA_Ascend(h)
        endif
    elseif st == 6 and alive then
        call GA_Ceremony(h)
    endif
    set h = null
    set e = null
endfunction

function GA_Tick takes nothing returns nothing
    call ForGroup(GA_G, function GA_HeroEach)
    call ForGroup(GA_Adds, function GA_AddEach)
endfunction

function GA_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(GA_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(GA_HT, GetHandleId(h), 0, 1)
        call SaveReal(GA_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffd8c8ffM'uru:|r \"@L_WARN@\"|n|cffd8c8ffIn @WARN_I@ seconds M'uru comes for Gathios. Only Gathios can wound it.|r")
    endif
    set h = null
endfunction

function GA_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, GA_G) then
        call GroupAddUnit(GA_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set GA_TestP first
function GA_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(GA_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == GA_TestP and GetWidgetLife(h) > 0.405 then
        if GA_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call GA_Start(h, false)
        elseif GA_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call GA_Withdraw(h, "test")
            endif
            call GA_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function GA_TestTrial takes nothing returns nothing
    set GA_TestMode = 1
    call ForGroup(GA_G, function GA_TestEach)
endfunction

function GA_TestAscend takes nothing returns nothing
    set GA_TestMode = 2
    call ForGroup(GA_G, function GA_TestEach)
endfunction

function GA_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set GA_HT = InitHashtable()
    set GA_G = CreateGroup()
    set GA_Adds = CreateGroup()
    set GA_Loc = Location(0.0, 0.0)
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function GA_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function GA_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function GA_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function GA_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function GA_OnLevel)
    set GA_TrgBoss = CreateTrigger()
    call TriggerAddAction(GA_TrgBoss, function GA_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function GA_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function GA_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def jass(anim=None):
    """anim: {sequence name: index} from heroes7 (Attack Slam 2 = the leap, Spell Slam 2 = the landing)"""
    import azshara
    anim = anim or {'Attack Slam 2': -1, 'Spell Slam 2': -1}
    rep = {
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@STUN@': STUN,
        '@SEAL@': SEAL, '@SEAL2@': SEAL2, '@CONSEC@': CONSEC, '@BOSS@': BOSS, '@TROPHY@': TROPHY,
        '@VOID1@': VOID1, '@VOID2@': VOID2, '@WON_NAME@': WON_NAME, '@WON_PROPER@': WON_PROPER,
        '@A_LEAP@': str(anim['Attack Slam 2']), '@A_LAND@': str(anim['Spell Slam 2']),
        '@TR_SPELL@': '%.2f' % TR_SPELL,
        '@SEAL_EVERY@': str(SEAL_EVERY), '@SEAL_EVERY2@': str(SEAL_EVERY2), '@SEAL_DMG@': '%.1f' % SEAL_DMG,
        '@SEAL_K@': '%.2f' % SEAL_K, '@SEAL_R@': '%.1f' % SEAL_R,
        '@LIGHT_MAX@': str(LIGHT_MAX), '@LIGHT_DMG@': '%.2f' % LIGHT_DMG, '@LIGHT_LS@': '%.2f' % LIGHT_LS,
        '@LIGHT_T@': '%.1f' % LIGHT_T,
        '@Q0@': '%.1f' % (2 * Q_DMG[0] - Q_DMG[1]), '@Q1@': '%.1f' % (Q_DMG[1] - Q_DMG[0]), '@Q_K@': '%.2f' % Q_K,
        '@Q_SPEED@': '%.1f' % Q_SPEED, '@BOUNCE_N@': str(BOUNCE_N), '@BOUNCE_R@': '%.1f' % BOUNCE_R,
        '@W_L1@': '%.1f' % W_DMG[0], '@W_L2@': '%.1f' % W_DMG[1], '@W_L3@': '%.1f' % W_DMG[2], '@W_K@': '%.2f' % W_K,
        '@W_R@': '%.1f' % W_R, '@W_T@': '%.1f' % W_T,
        '@E_D1@': '%.2f' % E_DR[0], '@E_D2@': '%.2f' % E_DR[1], '@E_D3@': '%.2f' % E_DR[2], '@E_AT@': '%.2f' % E_AT,
        '@E_IMM@': '%.1f' % E_IMM, '@E_CD@': '%.1f' % E_CD,
        '@R_DMG@': '%.1f' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R, '@LEAP_N@': str(LEAP_N),
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@NEG_EVERY@': str(NEG_EVERY), '@NEG_N@': str(NEG_N), '@NEG_DMG@': '%.1f' % NEG_DMG, '@NEG_R@': '%.1f' % NEG_R,
        '@DARK_EVERY@': str(DARK_EVERY), '@DARK_OFFSET@': str(DARK_OFFSET), '@DARK_DELAY@': '%.2f' % DARK_DELAY,
        '@DARK_T@': '%.1f' % DARK_T, '@DARK_DMG@': '%.1f' % DARK_DMG, '@DARK_R@': '%.1f' % DARK_R,
        '@VOID_EVERY@': str(VOID_EVERY), '@VOID_OFFSET@': str(VOID_OFFSET), '@ADD_LIFE@': '%.1f' % ADD_LIFE,
        '@ENT_AT@': '%.2f' % ENT_AT, '@ENT_AS@': '%.2f' % ENT_AS, '@ENT_DMG@': '%.2f' % ENT_DMG,
        '@ENT_SCALE@': '%.3f' % (BOSS_SCALE * ENT_SCALE),
        '@ENT_R@': str(ENT_TINT[0]), '@ENT_G@': str(ENT_TINT[1]), '@ENT_B@': str(ENT_TINT[2]),
        '@HOLE_EVERY@': str(HOLE_EVERY), '@HOLE_FIRST@': str(HOLE_FIRST), '@HOLE_DELAY@': '%.2f' % HOLE_DELAY,
        '@HOLE_T@': '%.1f' % HOLE_T, '@HOLE_R@': '%.1f' % HOLE_R, '@HOLE_STEP@': '%.2f' % (HOLE_PULL * 0.05),
        '@HOLE_CORE@': '%.1f' % HOLE_CORE, '@HOLE_DMG@': '%.1f' % HOLE_DMG,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@HOLY@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
        '@CONSFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        '@SEALFX@': _fx('Abilities', 'Spells', 'Human', 'InnerFire', 'InnerFireTarget.mdl'),
        '@DIVINE@': _fx('Abilities', 'Spells', 'Human', 'DivineShield', 'DivineShieldTarget.mdl'),
        '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@DUST@': _fx('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
        '@DND@': _fx('Abilities', 'Spells', 'Undead', 'DeathandDecay', 'DeathandDecayTarget.mdl'),
        '@HOLEFX@': _fx('Abilities', 'Spells', 'NightElf', 'Cyclone', 'CycloneTarget.mdl'),
        '@RIFTFX@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@DOOMFX@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
        '@NEGFX@': _fx('Abilities', 'Spells', 'Undead', 'Possession', 'PossessionMissile.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Human', 'Avatar', 'AvatarCaster.mdl'),
        '@RESFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
        '@WONFX@': _fx('Abilities', 'Weapons', 'PriestMissile', 'PriestMissile.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
