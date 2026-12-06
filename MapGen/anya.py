"""Dark Ranger Anya (H0AY), reworked 2026-12-06 (user: 'too basic next to today's heroes - she belongs to no army, but
she needs her own innate and her own hunter's trial').  heroes7.py carries her (model, hall button); this module holds
her spells, her innate, the Great Hunt trial and its loot, and is wired in through heroes7 (w3a / w3u / JASS) and
objects.py (w3t).

Innate Nightstalker (A0A7, creep Evasion at 0% for the icon), all in JASS:
  * Mark of the Hunt: every PREY_EVERY s the nearest enemy hero within PREY_R becomes her Prey for PREY_TIME s (mark
    over its head, its spot revealed to her): her attacks and spells deal +PREY_BONUS to it.  A Prey that dies while
    marked gives her PREY_GOLD gold and +PREY_DMG base damage for good (PREY_DMG_CAP at most).
  * Focus: each attack in a row on the same target +FOCUS_STEP damage (FOCUS_MAX stacks); a new target starts over.
  * Evasive: after each of her spells she runs SPEED_K faster for SPEED_TIME s.
  * A counter over her head: Focus n/10, +n damage learnt, and the hunt while it runs.
Spells (Q/W/E 3 levels, R 1):
  Q Barrage of Shadows (A0A1, ANcl point, order carrionswarm like before so the AI table still fits): black arrows
    fall on the target area, Q_DMG + 1 x agility to every enemy within Q_R (was 7 arrows in a cone, often missed).
  W Black Arrow (A0A2, ANba): +30/50/70 per arrow, 2/3/4 Dark Minions (ndr1/2/3) for 40 s from kills; her attacks also
    strip W_SHRED armor for W_SHRED_T s while W is learnt (code: BlzSetUnitArmor, restored after).
  E Silencing Volley (A0A3, ANsi): silence E_DUR s within E_R, plus E_DMG + 1 x main and a 30% Slow (dummy A0AD).
  R Rain of Black Arrows (A0A4, Channel): R_VOLLEYS volleys of R_DMG (+ main share) within R_R; non-hero enemies
    killed by it rise as Dark Minions for her.  Huntmaster: +2 volleys.
Level 10 - the Great Hunt (no army involved, she hunts alone): three legendary beasts appear far from her (near her
when a computer plays her, which cannot go hunting across the map): Gorehowl (n0Y1, with a pack of four wolves),
Gloomfang (n0Y2, webs the nearest enemy, breeds spiderlings) and Skywrath (n0Y3, flying, evasion, chain lightning,
splashing attacks).  She has HUNT_TIME s and must land the killing blow on each herself (a computer player: any of its
units); a beast killed by someone else escapes to a new spot at full life.  If time runs out or she dies, the beasts
leave and the hunt comes back HUNT_REST s later.  Win: Huntmaster Anya (proper name), two Preys at once, Prey bonus
HM_BONUS, R +2 volleys, and the three trophies, stronger than any relic (I1Y1 Fang of Gorehowl +60 damage / +50% attack
speed / 20% life steal, I1Y2 Silk of Gloomfang +1200 life / +12 armor / frost orb +30, I1Y3 Feather of Skywrath +25
agility / +100 speed / 30% evasion).
"""
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0AY', 'h0I0'
INNATE, SLOW = 'A0A7', 'A0AD'
GOREHOWL, GLOOMFANG, SKYWRATH = 'n0Y1', 'n0Y2', 'n0Y3'
VISION = 'h0Y4'                     # invisible flyer that follows a Prey and gives Anya its sight (no fog modifiers)
VISION_R = 400
FANG, SILK, FEATHER = 'I1Y1', 'I1Y2', 'I1Y3'

# ---- numbers
PREY_EVERY, PREY_TIME, PREY_R, PREY_BONUS, HM_BONUS = 15.0, 10.0, 1500.0, 0.25, 0.50
PREY_GOLD, PREY_DMG, PREY_DMG_CAP = 150, 2, 40
FOCUS_STEP, FOCUS_MAX = 0.05, 10
SPEED_K, SPEED_TIME = 1.30, 2.0
Q_DMG, Q_R, Q_RANGE, Q_CD = (240, 360, 480), 300.0, 900.0, 8
W_BONUS, W_MINIONS, W_LIFE, W_SHRED, W_SHRED_T = (30.0, 50.0, 70.0), (2, 3, 4), 40.0, (3, 5, 7), 5.0
E_DMG, E_DUR, E_R, E_CD, E_SLOW = (120, 200, 280), (4.0, 5.0, 6.0), 350.0, 12, 0.30
R_VOLLEYS, R_DMG, R_R, R_CD, R_MINION = 10, 180.0, 450.0, 90, 40.0
HUNT_WARN, HUNT_TIME, HUNT_REST = 10.0, 240.0, 120.0
STATS = [('ustr', 0, 20), ('uagi', 0, 26), ('uint', 0, 16), ('ustp', 2, 2.2), ('uagp', 2, 3.0), ('uinp', 2, 1.7),
         ('upra', 3, 'AGI'), ('ua1b', 0, 6), ('udef', 0, 0)]
BLURB = ('Anya, a dark ranger of the Forsaken who answers to no army: a lone hunter who marks her prey and fills the sky '
         'with black arrows.|n|nInnate: Nightstalker.|nLevel 10: the Great Hunt.')

ARROW = B1.join(('Abilities', 'Weapons', 'Arrow', 'ArrowMissile.mdl'))
BLACK_ARROW = B1.join(('Abilities', 'Spells', 'Other', 'BlackArrow', 'BlackArrowMissile.mdl'))
CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'


def spells(ZC):
    """her four learnable spells in heroes7.SPELLS format"""
    return [
        ('A0A1', 'ANcl', 0, 'Q', 'Barrage of Shadows', P + 'BTNImprovedBows.blp', 3, [90] * 3, [Q_CD] * 3,
         ['A barrage of shadow arrows falls on the target area: every enemy within %d takes %d damage plus her '
          'agility.' % (Q_R, d) + CD % Q_CD for d in Q_DMG],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'carrionswarm', 'aare': Q_R,
          'aran': Q_RANGE}),
        ('A0A2', 'ANba', 1, 'W', 'Black Arrow', None, 3, None, None,
         ['Black arrows deal %d bonus damage; a unit killed by one rises as %d Dark Minions for %d seconds. While she '
          'knows Black Arrow, every attack also strips %d armor from its target for %d seconds.'
          % (W_BONUS[i], W_MINIONS[i], W_LIFE, W_SHRED[i], W_SHRED_T) for i in range(3)],
         {'Nba1': list(W_BONUS), 'Nba2': list(W_MINIONS), 'Nba3': [W_LIFE] * 3, 'Nbau': ['ndr1', 'ndr2', 'ndr3']}),
        ('A0A3', 'ANsi', 2, 'E', 'Silencing Volley', None, 3, [75] * 3, [E_CD] * 3,
         ['A volley over the target area: enemies within %d take %d damage plus her agility, are silenced for %d '
          'seconds and slowed by %d%%.' % (E_R, E_DMG[i], E_DUR[i], E_SLOW * 100) + CD % E_CD for i in range(3)],
         {'aare': [E_R] * 3, 'adur': list(E_DUR), 'ahdu': list(E_DUR)}),
        ('A0A4', 'ANcl', 3, 'R', 'Rain of Black Arrows', P + 'BTNTheBlackArrow.blp', 1, [150], [R_CD],
         ['Black arrows rain on the target area: %d volleys in %d seconds, each dealing %d damage to the enemies within '
          '%d. Enemies (not heroes) killed by them rise as Dark Minions for her for %d seconds. As Huntmaster: %d '
          'volleys.' % (R_VOLLEYS, R_VOLLEYS / 2, R_DMG, R_R, R_MINION, R_VOLLEYS + 2) + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'rainoffire', 'aare': R_R, 'aran': 800.0}),
    ]


INNATE_TIP = ('Mark of the Hunt: every %d seconds the nearest enemy hero within %d becomes her Prey for %d seconds - '
              'marked and revealed to her, it takes %d%% more damage from her (%d%% and two Preys at once as '
              'Huntmaster). A Prey that dies while marked gives her %d gold and +%d damage for good (+%d at most).|n'
              'Focus: every attack in a row on the same target deals %d%% more (%d at most); a new target starts over.|n'
              'Evasive: after each of her spells she runs %d%% faster for %d seconds.|n'
              'Level 10: the Great Hunt - three legendary beasts to kill by her own hand within %d seconds.'
              % (PREY_EVERY, PREY_R, PREY_TIME, PREY_BONUS * 100, HM_BONUS * 100, PREY_GOLD, PREY_DMG, PREY_DMG_CAP,
                 FOCUS_STEP * 100, FOCUS_MAX, (SPEED_K - 1) * 100, SPEED_TIME, HUNT_TIME))

# heroes7.NEW_ABILITIES format: (id, base, name, levels, {field: [per level] or value})
NEW_ABILITIES = [
    ('A0A5', 'ANcs', 'Barrage of Shadows (volley)', 1, {
        'Ncs1': [0.0], 'Ncs3': [8], 'Ncs4': [0.0], 'aare': [Q_R], 'amcs': [0], 'acdn': [0.0], 'aran': [3000.0],
        'amat': BLACK_ARROW, 'amsp': 1200, 'amac': 0.25}),
    ('A0A6', 'ANcs', 'Rain of Black Arrows (volley)', 1, {
        'Ncs1': [0.0], 'Ncs3': [10], 'Ncs4': [0.0], 'aare': [R_R], 'amcs': [0], 'acdn': [0.0], 'aran': [3000.0],
        'amat': BLACK_ARROW, 'amsp': 900, 'amac': 0.35}),
    (INNATE, 'ACev', 'Nightstalker', 1, {
        'Eev1': [0.0], 'aart': PP + 'PASBTNMarksmanship.blp', 'abpx': 3, 'abpy': 1, 'atp1': ['Nightstalker'],
        'aub1': [INNATE_TIP]}),
    (SLOW, 'Aslo', 'Silencing Volley (slow)', 3, {
        'Slo1': [E_SLOW] * 3, 'Slo2': [0.0] * 3, 'adur': list(E_DUR), 'ahdu': list(E_DUR), 'amcs': [0] * 3,
        'acdn': [0.0] * 3, 'aran': [1500.0] * 3, 'acas': [0.0] * 3}),
    # trophies
    # trophies: raised the same day (user: 'about as useless as shop items') above the relics
    ('A0A8', 'AIsx', 'Fang of Gorehowl (speed)', 1, {'Isx1': [0.50]}),
    ('A0A9', 'AIva', 'Fang of Gorehowl (life steal)', 1, {'Ivam': [0.20]}),
    ('A0AE', 'AItc', 'Fang of Gorehowl (damage)', 1, {'Iatt': [60]}),
    ('A0AA', 'AIob', 'Silk of Gloomfang (frost)', 1, {'Idam': [30.0], 'adur': [4.0], 'ahdu': [3.0]}),
    ('A0AF', 'AIlf', 'Silk of Gloomfang (life)', 1, {'Ilif': [1200]}),
    ('A0AG', 'AId1', 'Silk of Gloomfang (armor)', 1, {'Idef': [12]}),
    ('A0AB', 'AIms', 'Feather of Skywrath (speed)', 1, {'Imvb': [100]}),
    ('A0AC', 'AIev', 'Feather of Skywrath (evasion)', 1, {'Eev1': [0.30]}),
    ('A0AH', 'AIa1', 'Feather of Skywrath (agility)', 1, {'Iagi': [25], 'Istr': [0], 'Iint': [0]}),
]

# (id, base, name, hp, (damage, dice, sides), armor, scale, abilities, tint)
BEASTS = [
    (GOREHOWL, 'nwld', 'Gorehowl, the Pack Alpha', 7000, (110, 1, 20), 10, 2.2, 'ACvs,ACro', (255, 160, 160)),
    (GLOOMFANG, 'nsbm', 'Gloomfang, the Spider Queen', 8000, (120, 1, 20), 12, 2.0, 'ACvs', (190, 140, 255)),
    (SKYWRATH, 'nthr', 'Skywrath, the Storm Hawk', 6000, (100, 1, 20), 8, 1.8, 'ACev,ACcl', (160, 220, 255)),
]


def units():
    out = [('hfoo', VISION, [
        ('unam', 3, 'Prey Sight (Anya)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
        ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('umvt', 3, 'fly'), ('ucol', 2, 0.0), ('ufoo', 0, 0),
        ('usid', 0, VISION_R), ('usin', 0, VISION_R), ('umvs', 0, 0), ('usnd', 3, ''), ('upgr', 3, ''),
        ('utar', 3, ''), ('ulev', 0, 10), ('uhom', 0, 1)])]
    for (uid, base, name, hp, (dmg, dice, sides), armor, scale, abil, (r, g, b)) in BEASTS:
        out.append((base, uid, [
            ('unam', 3, '|cffffcc00' + name + '|r'), ('uhpm', 0, hp), ('ua1b', 0, dmg), ('ua1d', 0, dice),
            ('ua1s', 0, sides), ('udef', 0, armor), ('usca', 1, scale), ('ulev', 0, 10), ('uabi', 3, abil),
            ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b), ('ubba', 0, 300), ('ubdi', 0, 1), ('ubsi', 0, 50),
            ('uhpr', 2, 5.0)]))
    return out


TROPHIES = [
    (FANG, 'ofro', 'Fang of Gorehowl', 'A0AE,A0A8,A0A9', ['+60 damage', '+50% attack speed', '20% life steal'],
     'BTNSpiritWolf'),
    (SILK, 'gcel', 'Silk of Gloomfang', 'A0AF,A0AG,A0AA', ['+1200 hit points', '+12 armor',
                                                          '+30 damage, attacks slow the target'], 'BTNWeb'),
    (FEATHER, 'stwp', 'Feather of Skywrath', 'A0AH,A0AB,A0AC', ['+25 agility', '+100 movement speed', '30% evasion'],
     'BTNWarEagle'),
]


def w3t_entries():
    out = []
    for (iid, base, name, abil, lines, icon) in TROPHIES:
        body = '|n'.join(lines)
        out.append((base, iid, [
            ('unam', 3, '|cff80ff80%s|r' % name), ('utip', 3, '|cff80ff80%s|r' % name),
            ('utub', 3, body + '|n|cff80ff80A trophy of the Great Hunt.|r'), ('ides', 3, body),
            ('iabi', 3, abil), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return out


GLOBALS = '''    // ---- Anya (anya.py)
    hashtable AY_HT = null
    group AY_G = null
    group AY_BeastG = null
    group AY_PackG = null
    group AY_RootG = null
    group AY_ShredG = null
    group AY_ShredQ = null
    boolean AY_Spell = false
    unit AY_Dead = null
    unit AY_Cur = null
    group AY_Swap = null
'''

JASS = r'''//===========================================================================
//  Dark Ranger Anya (anya.py): Nightstalker, her spells and the Great Hunt
//  hero keys (AY_HT): 0 focus target, 1 focus, 2 damage learnt, 3/4 Preys, 5 Prey time left, 6 next Prey in,
//  7 speed time left, 8 texttag, 9 hunt state (0 none, 1 warning, 2 hunting, 3 won, 4 resting, 5 won - rewards pending), 10 hunt time,
//  12 trophies still to give (state 5),
//  11 beasts left, 13/14 Prey sight units (@VISION@), 15/16 Prey marks, 17 fog clock
//  beast / pack keys: 0 hunter, 1 kind, 2 clock;  other units: 20/21 root time / model, 30/31 armor stripped / time
//===========================================================================
function AY_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function AY_Dummy takes player p, real x, real y, real face, integer abil returns unit
    set bj_lastCreatedUnit = CreateUnit(p, '@DUMMY@', x, y, face)
    call UnitApplyTimedLife(bj_lastCreatedUnit, 'BTLF', 3.0)
    call UnitAddAbility(bj_lastCreatedUnit, abil)
    return bj_lastCreatedUnit
endfunction

function AY_Hm takes unit h returns boolean
    return LoadInteger(AY_HT, GetHandleId(h), 9) == 3
endfunction

// spell damage (not an attack: no Focus, the Prey bonus still counts)
function AY_Hit takes unit c, unit u, real d returns nothing
    set AY_Spell = true
    call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set AY_Spell = false
endfunction

// ---- root (Gloomfang's web) and armor stripping (Black Arrow)
function AY_Root takes unit u, real t returns nothing
    local integer k = GetHandleId(u)
    if not IsUnitInGroup(u, AY_RootG) then
        call GroupAddUnit(AY_RootG, u)
        call SetUnitPropWindow(u, 0.0)
        call IssueImmediateOrder(u, "stop")
        call SaveEffectHandle(AY_HT, k, 21, AddSpecialEffectTarget("@WEB@", u, "origin"))
    endif
    call SaveReal(AY_HT, k, 20, RMaxBJ(t, LoadReal(AY_HT, k, 20)))
endfunction

function AY_RootEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local real t = LoadReal(AY_HT, k, 20) - 0.25
    if t <= 0.0 or GetWidgetLife(u) <= 0.405 then
        call SetUnitPropWindow(u, GetUnitDefaultPropWindow(u) * bj_DEGTORAD)
        call DestroyEffect(LoadEffectHandle(AY_HT, k, 21))
        call RemoveSavedReal(AY_HT, k, 20)
        call RemoveSavedHandle(AY_HT, k, 21)
        call GroupRemoveUnit(AY_RootG, u)
    else
        call SaveReal(AY_HT, k, 20, t)
    endif
    set u = null
endfunction

// only queued here (key 32): the armor changes in the next tick, never inside a damage event (2026-12-06: the game
// crashed in the sandbox - an access violation - and changing armor in the middle of a damage event is the suspect)
function AY_Shred takes unit u, integer a returns nothing
    local integer k = GetHandleId(u)
    if a > LoadInteger(AY_HT, k, 32) then
        call SaveInteger(AY_HT, k, 32, a)
    endif
    call GroupAddUnit(AY_ShredQ, u)
endfunction

function AY_ShredApply takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local integer a = LoadInteger(AY_HT, k, 32)
    local integer cur = LoadInteger(AY_HT, k, 30)
    call RemoveSavedInteger(AY_HT, k, 32)
    if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
        if a > cur then
            call BlzSetUnitArmor(u, BlzGetUnitArmor(u) - I2R(a - cur))
            call SaveInteger(AY_HT, k, 30, a)
        endif
        call SaveReal(AY_HT, k, 31, @W_SHRED_T@)
        call GroupAddUnit(AY_ShredG, u)
    endif
    set u = null
endfunction

function AY_ShredEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local integer k = GetHandleId(u)
    local real t = LoadReal(AY_HT, k, 31) - 0.25
    if t <= 0.0 or GetUnitTypeId(u) == 0 then
        if GetUnitTypeId(u) != 0 then
            call BlzSetUnitArmor(u, BlzGetUnitArmor(u) + I2R(LoadInteger(AY_HT, k, 30)))
        endif
        call RemoveSavedInteger(AY_HT, k, 30)
        call RemoveSavedReal(AY_HT, k, 31)
        call GroupRemoveUnit(AY_ShredG, u)
    else
        call SaveReal(AY_HT, k, 31, t)
    endif
    set u = null
endfunction

// ---- spells
function AY_Multi takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0A1')
    local real dmg = @Q0@ + @Q1@ * lv + SS_Bonus(c, 1.0)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local group g = CreateGroup()
    local unit u
    local integer i = 0
    if @A_THROW@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_THROW@)
    endif
    call IssuePointOrder(AY_Dummy(p, GetUnitX(c), GetUnitY(c), 0.0, 'A0A5'), "clusterrockets", x, y)
    call TriggerSleepAction(0.35)
    loop
        exitwhen i >= 5
        call DestroyEffect(AddSpecialEffect("@SHADOW@", x + GetRandomReal(-@Q_R@, @Q_R@) * 0.7, y + GetRandomReal(-@Q_R@, @Q_R@) * 0.7))
        set i = i + 1
    endloop
    call GroupEnumUnitsInRange(g, x, y, @Q_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if AY_Foe(u, p) then
            call DestroyEffect(AddSpecialEffectTarget("@SHADOW@", u, "chest"))
            call AY_Hit(c, u, dmg)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

function AY_Volley takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0A3')
    local real dmg = @E0@ + @E1@ * lv + SS_Bonus(c, 1.0)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local group g = CreateGroup()
    local unit u
    local unit d
    call GroupEnumUnitsInRange(g, x, y, @E_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if AY_Foe(u, p) then
            call DestroyEffect(AddSpecialEffectTarget("@SHADOW@", u, "chest"))
            call AY_Hit(c, u, dmg)
            if GetWidgetLife(u) > 0.405 then
                set d = AY_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, '@SLOW@')
                call SetUnitAbilityLevel(d, '@SLOW@', lv)
                call IssueTargetOrder(d, "slow", u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set d = null
endfunction

function AY_Rain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer n = @R_VOLLEYS@
    local integer i = 0
    local group g = CreateGroup()
    local unit u
    local unit m
    local real dmg
    if AY_Hm(c) then
        set n = n + 2
    endif
    set dmg = @R_DMG@ + SS_Bonus(c, 2.0 / I2R(n))
    loop
        exitwhen i >= n
        call IssuePointOrder(AY_Dummy(p, GetUnitX(c), GetUnitY(c), 0.0, 'A0A6'), "clusterrockets", x, y)
        call TriggerSleepAction(0.5)
        call DestroyEffect(AddSpecialEffect("@SHADOW@", x + GetRandomReal(-250.0, 250.0), y + GetRandomReal(-250.0, 250.0)))
        call GroupEnumUnitsInRange(g, x, y, @R_R@, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if AY_Foe(u, p) then
                call AY_Hit(c, u, dmg)
                if GetWidgetLife(u) <= 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
                    set m = CreateUnit(p, 'ndr2', GetUnitX(u), GetUnitY(u), GetUnitFacing(u))
                    call UnitApplyTimedLife(m, 'BTLF', @R_MINION@)
                    call DestroyEffect(AddSpecialEffect("@RAISE@", GetUnitX(u), GetUnitY(u)))
                endif
            endif
        endloop
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set m = null
endfunction

// ---- Mark of the Hunt
function AY_Unmark takes unit h, integer slot returns nothing
    local integer k = GetHandleId(h)
    if HaveSavedHandle(AY_HT, k, 15 + slot) then
        call DestroyEffect(LoadEffectHandle(AY_HT, k, 15 + slot))
        call RemoveSavedHandle(AY_HT, k, 15 + slot)
    endif
    call RemoveSavedHandle(AY_HT, k, 3 + slot)
    if HaveSavedHandle(AY_HT, k, 13 + slot) then
        call RemoveUnit(LoadUnitHandle(AY_HT, k, 13 + slot))
        call RemoveSavedHandle(AY_HT, k, 13 + slot)
    endif
endfunction

function AY_Pick takes unit h returns nothing
    local integer k = GetHandleId(h)
    local player p = GetOwningPlayer(h)
    local group g = CreateGroup()
    local unit u
    local unit b1 = null
    local unit b2 = null
    local real d1 = 99999999.0
    local real d2 = 99999999.0
    local real d
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @PREY_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and not IsUnitHidden(u) then
            set d = (GetUnitX(u) - GetUnitX(h)) * (GetUnitX(u) - GetUnitX(h)) + (GetUnitY(u) - GetUnitY(h)) * (GetUnitY(u) - GetUnitY(h))
            if d < d1 then
                set b2 = b1
                set d2 = d1
                set b1 = u
                set d1 = d
            elseif d < d2 then
                set b2 = u
                set d2 = d
            endif
        endif
    endloop
    call DestroyGroup(g)
    if b1 != null then
        call SaveUnitHandle(AY_HT, k, 3, b1)
        call SaveEffectHandle(AY_HT, k, 15, AddSpecialEffectTarget("@MARK@", b1, "overhead"))
        if b2 != null and AY_Hm(h) then
            call SaveUnitHandle(AY_HT, k, 4, b2)
            call SaveEffectHandle(AY_HT, k, 16, AddSpecialEffectTarget("@MARK@", b2, "overhead"))
        endif
        call SaveReal(AY_HT, k, 5, @PREY_TIME@)
        call SaveReal(AY_HT, k, 6, @PREY_EVERY@)
        if GetLocalPlayer() == p then
            call StartSound(bj_questHintSound)
        endif
    endif
    set g = null
    set b1 = null
    set b2 = null
endfunction

// reveal each Prey to her: an invisible sight unit of hers follows it (2026-12-06: this used to destroy and
// recreate a fog modifier every 0.25 s, and the game crashed twice right after a Prey was marked)
function AY_Reveal takes unit h, integer slot returns nothing
    local integer k = GetHandleId(h)
    local unit v = LoadUnitHandle(AY_HT, k, 3 + slot)
    local unit e = LoadUnitHandle(AY_HT, k, 13 + slot)
    if v != null and GetWidgetLife(v) > 0.405 then
        if e == null or GetUnitTypeId(e) == 0 then
            set e = CreateUnit(GetOwningPlayer(h), '@VISION@', GetUnitX(v), GetUnitY(v), 0.0)
            call SaveUnitHandle(AY_HT, k, 13 + slot, e)
        else
            call SetUnitX(e, GetUnitX(v))
            call SetUnitY(e, GetUnitY(v))
        endif
    elseif e != null then
        call RemoveUnit(e)
        call RemoveSavedHandle(AY_HT, k, 13 + slot)
    endif
    set v = null
    set e = null
endfunction

function AY_PreyDeathEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer s = 0
    local integer have
    loop
        exitwhen s > 1
        if LoadUnitHandle(AY_HT, k, 3 + s) == AY_Dead and LoadReal(AY_HT, k, 5) > 0.0 then
            call AY_Unmark(h, s)
            call SetPlayerState(GetOwningPlayer(h), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(GetOwningPlayer(h), PLAYER_STATE_RESOURCE_GOLD) + @PREY_GOLD@)
            set have = LoadInteger(AY_HT, k, 2)
            if have < @PREY_DMG_CAP@ then
                set have = IMinBJ(@PREY_DMG_CAP@, have + @PREY_DMG@)
                call BlzSetUnitBaseDamage(h, BlzGetUnitBaseDamage(h, 0) + have - LoadInteger(AY_HT, k, 2), 0)
                call SaveInteger(AY_HT, k, 2, have)
            endif
            call DestroyEffect(AddSpecialEffectTarget("@TROPHY@", h, "origin"))
            call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80ff80Prey taken:|r +@PREY_GOLD@ gold, +" + I2S(have) + " damage learnt (@PREY_DMG_CAP@ at most).")
        endif
        set s = s + 1
    endloop
    set h = null
endfunction

// ---- the Great Hunt
function AY_FarSpot takes unit h, real lo, real hi returns location
    local integer i = 0
    local real a
    local real r
    local real x
    local real y
    loop
        set a = GetRandomReal(0.0, 6.2832)
        set r = GetRandomReal(lo, hi)
        set x = GetUnitX(h) + r * Cos(a)
        set y = GetUnitY(h) + r * Sin(a)
        if x > GetRectMinX(bj_mapInitialPlayableArea) + 512.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 512.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 512.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 512.0 and not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            return Location(x, y)
        endif
        set i = i + 1
        if i == 60 then
            set lo = 300.0
            set hi = 1200.0
        endif
        exitwhen i > 120
    endloop
    return Location(GetUnitX(h), GetUnitY(h))
endfunction

function AY_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function AY_Place takes unit h, integer kind returns unit
    local location l
    local unit b
    local unit w
    local integer i = 0
    local integer id = '@GOREHOWL@'
    if kind == 2 then
        set id = '@GLOOMFANG@'
    elseif kind == 3 then
        set id = '@SKYWRATH@'
    endif
    if AY_IsAI(h) then
        set l = AY_FarSpot(h, 500.0, 900.0)
    else
        set l = AY_FarSpot(h, 3000.0, 6500.0)
    endif
    set b = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, GetLocationX(l), GetLocationY(l), GetRandomReal(0.0, 360.0))
    call DestroyEffect(AddSpecialEffect("@ARRIVE@", GetUnitX(b), GetUnitY(b)))
    call SaveUnitHandle(AY_HT, GetHandleId(b), 0, h)
    call SaveInteger(AY_HT, GetHandleId(b), 1, kind)
    call GroupAddUnit(AY_BeastG, b)
    call PingMinimapForPlayer(GetOwningPlayer(h), GetUnitX(b), GetUnitY(b), 4.0)
    if kind == 1 then
        loop
            exitwhen i >= 4
            set w = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'nwlg', GetUnitX(b) + 150.0 * Cos(i * 1.5708), GetUnitY(b) + 150.0 * Sin(i * 1.5708), GetUnitFacing(b))
            call BlzSetUnitMaxHP(w, BlzGetUnitMaxHP(w) * 2)
            call SetUnitState(w, UNIT_STATE_LIFE, GetUnitState(w, UNIT_STATE_MAX_LIFE))
            call BlzSetUnitBaseDamage(w, BlzGetUnitBaseDamage(w, 0) * 2, 0)
            call SaveUnitHandle(AY_HT, GetHandleId(w), 0, h)
            call GroupAddUnit(AY_PackG, w)
            set i = i + 1
        endloop
    endif
    if AY_IsAI(h) then
        call IssueTargetOrder(b, "attack", h)
    endif
    call RemoveLocation(l)
    set l = null
    set w = null
    set bj_lastCreatedUnit = b
    set b = null
    return bj_lastCreatedUnit
endfunction

function AY_ClearEach takes nothing returns nothing
    if LoadUnitHandle(AY_HT, GetHandleId(GetEnumUnit()), 0) == AY_Cur then
        call GroupAddUnit(AY_Swap, GetEnumUnit())
    endif
endfunction

function AY_Clear takes unit h returns nothing
    local unit u
    set AY_Cur = h
    call GroupClear(AY_Swap)
    call ForGroup(AY_BeastG, function AY_ClearEach)
    call ForGroup(AY_PackG, function AY_ClearEach)
    loop
        set u = FirstOfGroup(AY_Swap)
        exitwhen u == null
        call GroupRemoveUnit(AY_Swap, u)
        call GroupRemoveUnit(AY_BeastG, u)
        call GroupRemoveUnit(AY_PackG, u)
        call FlushChildHashtable(AY_HT, GetHandleId(u))
        if GetWidgetLife(u) > 0.405 then
            call DestroyEffect(AddSpecialEffect("@ARRIVE@", GetUnitX(u), GetUnitY(u)))
        endif
        call RemoveUnit(u)
    endloop
    set AY_Cur = null
endfunction

function AY_Start takes unit h returns nothing
    local integer k = GetHandleId(h)
    call AY_Place(h, 1)
    call AY_Place(h, 2)
    call AY_Place(h, 3)
    call SaveInteger(AY_HT, k, 9, 2)
    call SaveReal(AY_HT, k, 10, @HUNT_TIME@)
    call SaveInteger(AY_HT, k, 11, 3)
    call Msg("|cff80ff80The Great Hunt begins:|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Anya must slay Gorehowl, Gloomfang and Skywrath by her own hand within @HUNT_TIME_I@ seconds.")
endfunction

function AY_Fail takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    call AY_Clear(h)
    call SaveInteger(AY_HT, k, 9, 4)
    call SaveReal(AY_HT, k, 10, @HUNT_REST@)
    call Msg("|cff80ff80The Great Hunt fails|r (" + why + ") - the beasts of " + GetPlayerName(GetOwningPlayer(h)) + "'s Anya slip away. They return in @HUNT_REST_I@ seconds.")
endfunction

function AY_Give takes unit h, integer id returns nothing
    local item it = CreateItem(id, GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    set it = null
endfunction

function AY_Win takes unit h returns nothing
    call BlzSetHeroProperName(h, "Huntmaster Anya")
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cff80ff80The Great Hunt is won!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Anya becomes |cff80ff80Huntmaster Anya|r: two Preys at once, +@HM_PCT@% damage to them, a longer Rain of Black Arrows and three trophies.")
endfunction

// the win runs in the tick, one step at a time: clear the packs, one trophy per tick, then AY_Win (state 3).
// (2026-12-06: the game crashed at every win - the cause was Silk's armor ability A0AG based on 'AIde', which is not
// an ability id; abilities._check_bases now refuses that at build time)
function AY_WinStep takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer n = LoadInteger(AY_HT, k, 12)
    if n == 0 then
        call AY_Clear(h)
        call SaveInteger(AY_HT, k, 12, 1)
    elseif n == 1 then
        call AY_Give(h, '@FANG@')
        call SaveInteger(AY_HT, k, 12, 2)
    elseif n == 2 then
        call AY_Give(h, '@SILK@')
        call SaveInteger(AY_HT, k, 12, 3)
    elseif n == 3 then
        call AY_Give(h, '@FEATHER@')
        call SaveInteger(AY_HT, k, 12, 4)
    else
        call RemoveSavedInteger(AY_HT, k, 12)
        call SaveInteger(AY_HT, k, 9, 3)
        call AY_Win(h)
    endif
endfunction

function AY_BeastDeath takes unit b, unit killer returns nothing
    local unit h = LoadUnitHandle(AY_HT, GetHandleId(b), 0)
    local integer kind = LoadInteger(AY_HT, GetHandleId(b), 1)
    local integer k = GetHandleId(h)
    local boolean mine = killer == h or (AY_IsAI(h) and killer != null and GetOwningPlayer(killer) == GetOwningPlayer(h))
    call GroupRemoveUnit(AY_BeastG, b)
    call FlushChildHashtable(AY_HT, GetHandleId(b))
    if LoadInteger(AY_HT, k, 9) != 2 then
        set h = null
        return
    endif
    if mine then
        call SaveInteger(AY_HT, k, 11, LoadInteger(AY_HT, k, 11) - 1)
        if LoadInteger(AY_HT, k, 11) <= 0 then
            call SaveInteger(AY_HT, k, 9, 5)
            call SaveInteger(AY_HT, k, 12, 0)
        else
            call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80ff80" + GetUnitName(b) + " falls to Anya.|r " + I2S(LoadInteger(AY_HT, k, 11)) + " beasts left.")
        endif
    else
        call AY_Place(h, kind)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80ff80" + GetUnitName(b) + " was not slain by Anya - it escapes to a new lair at full strength.|r")
    endif
    set h = null
endfunction

// Gloomfang: webs the nearest enemy every 6 s, breeds 2 spiderlings every 5 s (8 alive at most)
function AY_BeastEach takes nothing returns nothing
    local unit b = GetEnumUnit()
    local integer k = GetHandleId(b)
    local real t = LoadReal(AY_HT, k, 2) + 0.25
    local group g
    local unit u
    local unit best = null
    local real bd = 490000.0
    local real d
    local integer i
    call SaveReal(AY_HT, k, 2, t)
    if LoadInteger(AY_HT, k, 1) == 2 and GetWidgetLife(b) > 0.405 then
        if ModuloReal(t, 6.0) < 0.2 then
            set g = CreateGroup()
            call GroupEnumUnitsInRange(g, GetUnitX(b), GetUnitY(b), 700.0, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, GetOwningPlayer(b)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                    set d = (GetUnitX(u) - GetUnitX(b)) * (GetUnitX(u) - GetUnitX(b)) + (GetUnitY(u) - GetUnitY(b)) * (GetUnitY(u) - GetUnitY(b))
                    if d < bd then
                        set best = u
                        set bd = d
                    endif
                endif
            endloop
            call DestroyGroup(g)
            set g = null
            if best != null then
                call AY_Root(best, 2.0)
            endif
        endif
        if ModuloReal(t, 5.0) < 0.2 and LoadInteger(AY_HT, k, 3) < 8 then
            set i = 0
            loop
                exitwhen i >= 2
                set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'nspr', GetUnitX(b) + GetRandomReal(-150.0, 150.0), GetUnitY(b) + GetRandomReal(-150.0, 150.0), GetUnitFacing(b))
                call UnitApplyTimedLife(u, 'BTLF', 30.0)
                call SaveUnitHandle(AY_HT, GetHandleId(u), 0, LoadUnitHandle(AY_HT, k, 0))
                call SaveUnitHandle(AY_HT, GetHandleId(u), 1, b)
                call GroupAddUnit(AY_PackG, u)
                call SaveInteger(AY_HT, k, 3, LoadInteger(AY_HT, k, 3) + 1)
                set i = i + 1
            endloop
        endif
    endif
    set b = null
    set u = null
    set best = null
endfunction

// ---- per hero, every 0.25 s
function AY_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(AY_HT, k, 9)
    local real t
    if LoadReal(AY_HT, k, 7) > 0.0 then
        call SaveReal(AY_HT, k, 7, LoadReal(AY_HT, k, 7) - 0.25)
        if LoadReal(AY_HT, k, 7) <= 0.0 then
            call SetUnitMoveSpeed(h, GetUnitDefaultMoveSpeed(h))
        endif
    endif
    if GetWidgetLife(h) > 0.405 and not IsUnitHidden(h) then
        // Preys
        set t = LoadReal(AY_HT, k, 5)
        if t > 0.0 then
            set t = t - 0.25
            call SaveReal(AY_HT, k, 5, t)
            if t <= 0.0 then
                call AY_Unmark(h, 0)
                call AY_Unmark(h, 1)
            else
                call AY_Reveal(h, 0)
                call AY_Reveal(h, 1)
            endif
        endif
        call SaveReal(AY_HT, k, 6, LoadReal(AY_HT, k, 6) - 0.25)
        if LoadReal(AY_HT, k, 6) <= 0.0 and LoadReal(AY_HT, k, 5) <= 0.0 then
            call AY_Pick(h)
        endif
    elseif LoadReal(AY_HT, k, 5) > 0.0 then
        call SaveReal(AY_HT, k, 5, 0.0)
        call AY_Unmark(h, 0)
        call AY_Unmark(h, 1)
    endif
    // the Great Hunt
    if st == 5 then
        if GetWidgetLife(h) > 0.405 then
            call AY_WinStep(h)
        endif
    elseif st == 1 or st == 2 or st == 4 then
        set t = LoadReal(AY_HT, k, 10) - 0.25
        call SaveReal(AY_HT, k, 10, t)
        if st == 1 and t <= 0.0 then
            call AY_Start(h)
        elseif st == 2 and t <= 0.0 then
            call AY_Fail(h, "time ran out")
        elseif st == 4 and t <= 0.0 then
            call SaveInteger(AY_HT, k, 9, 1)
            call SaveReal(AY_HT, k, 10, @HUNT_WARN@)
            call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80ff80The beasts of the Great Hunt stir again... in @HUNT_WARN_I@ seconds the hunt resumes.|r")
        endif
    endif
    set h = null
endfunction

function AY_PingEach takes nothing returns nothing
    local unit b = GetEnumUnit()
    local unit h = LoadUnitHandle(AY_HT, GetHandleId(b), 0)
    if h != null and LoadInteger(AY_HT, GetHandleId(h), 9) == 2 and ModuloReal(LoadReal(AY_HT, GetHandleId(h), 10), 15.0) < 0.2 then
        call PingMinimapForPlayer(GetOwningPlayer(h), GetUnitX(b), GetUnitY(b), 3.0)
    endif
    set b = null
    set h = null
endfunction

function AY_Tick takes nothing returns nothing
    call ForGroup(AY_G, function AY_HeroEach)
    call ForGroup(AY_BeastG, function AY_BeastEach)
    call ForGroup(AY_BeastG, function AY_PingEach)
    call ForGroup(AY_RootG, function AY_RootEach)
    call ForGroup(AY_ShredQ, function AY_ShredApply)
    call GroupClear(AY_ShredQ)
    call ForGroup(AY_ShredG, function AY_ShredEach)
endfunction

// counter over her head: Focus, damage learnt, the hunt
function AY_TagEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local texttag tt = LoadTextTagHandle(AY_HT, k, 8)
    local string s = ""
    local integer n = LoadInteger(AY_HT, k, 1)
    if tt == null then
        set tt = CreateTextTag()
        call SetTextTagPermanent(tt, true)
        call SaveTextTagHandle(AY_HT, k, 8, tt)
    endif
    if n > 0 then
        if n >= @FOCUS_MAX@ then
            set s = "|cffffd700Focus " + I2S(n) + "/@FOCUS_MAX@|r"
        else
            set s = "|cffc0a0ffFocus " + I2S(n) + "/@FOCUS_MAX@|r"
        endif
    endif
    if LoadInteger(AY_HT, k, 2) > 0 then
        set s = s + "  |cff80ff80+" + I2S(LoadInteger(AY_HT, k, 2)) + " dmg|r"
    endif
    if LoadInteger(AY_HT, k, 9) == 2 then
        set s = s + "  |cffffcc00Hunt " + I2S(LoadInteger(AY_HT, k, 11)) + " left, " + I2S(R2I(LoadReal(AY_HT, k, 10))) + "s|r"
    endif
    if LoadInteger(AY_HT, k, 9) == 3 then
        set s = "|cff80ff80Huntmaster|r  " + s
    endif
    if s != "" and GetWidgetLife(h) > 0.405 and not IsUnitHidden(h) then
        call SetTextTagText(tt, s, 0.023)
        call SetTextTagPosUnit(tt, h, 230.0)
        call SetTextTagVisibility(tt, true)
    else
        call SetTextTagVisibility(tt, false)
    endif
    set h = null
    set tt = null
endfunction

function AY_Tags takes nothing returns nothing
    call ForGroup(AY_G, function AY_TagEach)
endfunction

// ---- events
function AY_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer k
    local integer n
    local real m = 1.0
    local real d = GetEventDamage()
    local group g
    local unit u
    if GetUnitTypeId(s) != '@HERO@' or not IsUnitEnemy(v, GetOwningPlayer(s)) then
        set s = null
        set v = null
        return
    endif
    set k = GetHandleId(s)
    if not AY_Spell and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL then
        if LoadUnitHandle(AY_HT, k, 0) == v then
            set n = IMinBJ(@FOCUS_MAX@, LoadInteger(AY_HT, k, 1) + 1)
        else
            call SaveUnitHandle(AY_HT, k, 0, v)
            set n = 1
        endif
        call SaveInteger(AY_HT, k, 1, n)
        set m = 1.0 + @FOCUS_STEP@ * n
        if GetUnitAbilityLevel(s, 'A0A2') > 0 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
            call AY_Shred(v, 1 + 2 * GetUnitAbilityLevel(s, 'A0A2'))
        endif
    endif
    if LoadReal(AY_HT, k, 5) > 0.0 and (LoadUnitHandle(AY_HT, k, 3) == v or LoadUnitHandle(AY_HT, k, 4) == v) then
        if AY_Hm(s) then
            set m = m * (1.0 + @HM_BONUS@)
        else
            set m = m * (1.0 + @PREY_BONUS@)
        endif
    endif
    if m != 1.0 then
        call BlzSetEventDamage(d * m)
    endif
    set s = null
    set v = null
endfunction

// after the damage (EVENT_PLAYER_UNIT_DAMAGED), not inside DAMAGING
function AY_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real d = GetEventDamage()
    local group g
    local unit u
    // Skywrath's attacks splash half their damage within 200
    if GetUnitTypeId(s) == '@SKYWRATH@' and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not AY_Spell then
        set AY_Spell = true
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), 200.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if u != v and AY_Foe(u, GetOwningPlayer(s)) then
                call UnitDamageTarget(s, u, d * 0.5, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_LIGHTNING, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
        set AY_Spell = false
    endif
    set s = null
    set v = null
endfunction

function AY_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if GetUnitTypeId(c) == '@HERO@' and (id == 'A0A1' or id == 'A0A2' or id == 'A0A3' or id == 'A0A4') then
        call SetUnitMoveSpeed(c, GetUnitDefaultMoveSpeed(c) * @SPEED_K@)
        call SaveReal(AY_HT, GetHandleId(c), 7, @SPEED_TIME@)
    endif
    set c = null
    if id == 'A0A1' then
        call AY_Multi()
    elseif id == 'A0A3' then
        call AY_Volley()
    elseif id == 'A0A4' then
        call AY_Rain()
    endif
endfunction

function AY_OnDeath takes nothing returns nothing
    local unit d = GetTriggerUnit()
    local unit p
    if IsUnitInGroup(d, AY_BeastG) then
        call AY_BeastDeath(d, GetKillingUnit())
    elseif IsUnitInGroup(d, AY_PackG) then
        set p = LoadUnitHandle(AY_HT, GetHandleId(d), 1)
        if p != null then
            call SaveInteger(AY_HT, GetHandleId(p), 3, LoadInteger(AY_HT, GetHandleId(p), 3) - 1)
        endif
        call GroupRemoveUnit(AY_PackG, d)
        call FlushChildHashtable(AY_HT, GetHandleId(d))
    endif
    if IsUnitType(d, UNIT_TYPE_HERO) and not IsUnitIllusion(d) then
        set AY_Dead = d
        call ForGroup(AY_G, function AY_PreyDeathEach)
        set AY_Dead = null
        if GetUnitTypeId(d) == '@HERO@' and LoadInteger(AY_HT, GetHandleId(d), 9) == 2 then
            call AY_Fail(d, "Anya fell")
        endif
    endif
    set d = null
    set p = null
endfunction

function AY_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(AY_HT, GetHandleId(h), 9) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(AY_HT, GetHandleId(h), 9, 1)
        call SaveReal(AY_HT, GetHandleId(h), 10, @HUNT_WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff80ff80The Great Hunt calls Anya... in @HUNT_WARN_I@ seconds three legendary beasts will rise. Slay them by her own hand.|r")
    endif
    set h = null
endfunction

function AY_Enter takes nothing returns nothing
    if GetUnitTypeId(GetTriggerUnit()) == '@HERO@' and not IsUnitIllusion(GetTriggerUnit()) and not IsUnitInGroup(GetTriggerUnit(), AY_G) then
        call GroupAddUnit(AY_G, GetTriggerUnit())
    endif
endfunction

function AY_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    set AY_HT = InitHashtable()
    set AY_G = CreateGroup()
    set AY_BeastG = CreateGroup()
    set AY_PackG = CreateGroup()
    set AY_RootG = CreateGroup()
    set AY_ShredG = CreateGroup()
    set AY_ShredQ = CreateGroup()
    set AY_Swap = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function AY_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function AY_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function AY_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function AY_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function AY_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function AY_OnLevel)
    call TimerStart(CreateTimer(), 0.25, true, function AY_Tick)
    call TimerStart(CreateTimer(), 0.04, true, function AY_Tags)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def jass(throw_anim):
    rep = {
        '@DUMMY@': DUMMY, '@VISION@': VISION, '@HERO@': HERO, '@SLOW@': SLOW,
        '@GOREHOWL@': GOREHOWL, '@GLOOMFANG@': GLOOMFANG, '@SKYWRATH@': SKYWRATH,
        '@FANG@': FANG, '@SILK@': SILK, '@FEATHER@': FEATHER, '@A_THROW@': str(throw_anim),
        '@Q0@': '%.1f' % (2 * Q_DMG[0] - Q_DMG[1]), '@Q1@': '%.1f' % (Q_DMG[1] - Q_DMG[0]),
        '@E0@': '%.1f' % (2 * E_DMG[0] - E_DMG[1]), '@E1@': '%.1f' % (E_DMG[1] - E_DMG[0]),
        '@Q_R@': '%.1f' % Q_R, '@E_R@': '%.1f' % E_R,
        '@R_VOLLEYS@': str(R_VOLLEYS), '@R_DMG@': '%.1f' % R_DMG, '@R_R@': '%.1f' % R_R, '@R_MINION@': '%.1f' % R_MINION,
        '@W_SHRED_T@': '%.1f' % W_SHRED_T,
        '@PREY_R@': '%.1f' % PREY_R, '@PREY_TIME@': '%.1f' % PREY_TIME, '@PREY_EVERY@': '%.1f' % PREY_EVERY,
        '@PREY_GOLD@': str(PREY_GOLD), '@PREY_DMG_CAP@': str(PREY_DMG_CAP), '@PREY_DMG@': str(PREY_DMG),
        '@PREY_BONUS@': '%.2f' % PREY_BONUS, '@HM_BONUS@': '%.2f' % HM_BONUS, '@HM_PCT@': '%d' % (HM_BONUS * 100),
        '@FOCUS_MAX@': str(FOCUS_MAX), '@FOCUS_STEP@': '%.3f' % FOCUS_STEP,
        '@SPEED_K@': '%.2f' % SPEED_K, '@SPEED_TIME@': '%.1f' % SPEED_TIME,
        '@HUNT_WARN@': '%.1f' % HUNT_WARN, '@HUNT_WARN_I@': '%d' % HUNT_WARN,
        '@HUNT_TIME@': '%.1f' % HUNT_TIME, '@HUNT_TIME_I@': '%d' % HUNT_TIME,
        '@HUNT_REST@': '%.1f' % HUNT_REST, '@HUNT_REST_I@': '%d' % HUNT_REST,
        '@SHADOW@': _fx('Abilities', 'Spells', 'Other', 'BlackArrow', 'BlackArrowMissile.mdl'),
        '@RAISE@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
        '@MARK@': _fx('Abilities', 'Spells', 'NightElf', 'FaerieFire', 'FaerieFireTarget.mdl'),
        '@TROPHY@': _fx('Abilities', 'Spells', 'Items', 'AIem', 'AIemTarget.mdl'),
        '@WEB@': _fx('Abilities', 'Spells', 'Undead', 'Web', 'Web_AirTarget.mdl'),
        '@ARRIVE@': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportTarget.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
    }
    s = JASS
    for k, v in rep.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
