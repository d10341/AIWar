"""Alexstrasza's Dragon Form (2026-12-11).  The user: 'change Alexstrasza's model to the most beautiful one of the
Alexstrasza The Life-Binder - Red Dragon pack and her fighting a little; at level 10, after she beats her trial, she
gets a dragon form skill: as a dragon she can both walk and fly, it lasts 120 s, it should be fairly strong, it has
its own skills; flying, no skills.'

Models: "Alexstrasza [The Life-Binder] - Red Dragon" by Dartz (Blizzard Entertainment) - the user's own download,
read as data only (MDX 800, sequences in time order, every texture with its mipmaps).  heroes12.py takes its Visage
model for her own form; this module adds the Dragon model and the form.  The pack's Classic icons (BLP) are imported
as BTN/DISBTN AlexstraszaVisage / AlexstraszaDragon.

The dragon model, measured offline (posed mesh): the plain sequences are a dragon on the ground (wings folded), the
'Alternate' ones fly (wings spread), 'Morph' takes off and 'Morph Alternate' lands.  Renamed when the map is built:
  'Spell Throw' (a 0.5 s head thrust) -> 'Attack 1': the ground dragon breathes fire at range instead of biting
  'Attack 1-3', 'Attack Slam 1/2', 'Attack Slam Alternate', 'Spell Slam 2' (5.3 s) -> 'Cinematic ...' (never
  played; slim.py drops them), so the attack and Wing Buffet ('Spell Slam 1', rearing up and beating the wings)
  always play the right one.

The form: Dragon Form (BTN, a no-target Channel in the Soul Codex at (0,2), G) shows up for the player whose
Alexstrasza is the Queen of Dragons (deathwing.py, AX_Queen).  DURATION s, then she lands and turns back:
  DRAGON  the Dragonqueen on the ground: +HP life, +ARMOR armor, a fire breath attack at range RANGE with splash,
          her own four skills (Q W E R) and Take Flight (F)
  FLYER   the Dragonqueen in the air (Raven Form morph FLY): flies over everything, out of reach of melee, faster,
          the same attack; no skills (they are greyed and hidden while she flies, their cooldowns keep running) -
          Land (F) brings the ground form back
The morphs: MORPH (Robo-Goblin style, as azshara.py / drakuru.py; hidden button, no cooldown so the way back always
works) HERO <-> DRAGON and FLY (Raven Form) DRAGON <-> FLYER, both kept through every form
(UnitMakeAbilityPermanent); the Dragon Form button holds the cooldown.  In the dragon forms her soul buttons and the
Soul Codex are greyed and hidden (BlzUnitDisableAbility); the codex, a unit-type ability of her own form, is made
permanent before the morph so its buttons and cooldowns go with her.  Not known offline whether the engine honours
that for a unit-type ability, so: a button is enabled again only if it is the same ability object that was hidden
(BlzGetUnitAbility, kept with SaveAbilityHandle), the codex buttons get their ranks back after the form (DF_Sync), and
if the Dragon Form cooldown was lost with a rebuilt codex the button is held back until the 240 s are over.  The dragon
skills are added for the form and removed after it.  Hiring another Alexstrasza is blocked while she is a dragon (like
Deathrose's and Xal'atath's forms).  If she falls as a dragon the form ends: she lands / turns back when she rises.
  Q Flame Breath    a cone of Q_RANGE: Q_DMG + Q_DMG_K x INT to enemies, Q_HEAL + Q_HEAL_K x INT to allies
  W Wing Buffet     she rears up ('Spell Slam 1'); when the wings come down (W_DELAY after the cast point) enemies
                    within W_R take W_DMG + W_DMG_K x INT, are stunned (deathwing.STUN: 1 s, heroes 0.5 s) and the
                    ground ones are thrown W_PUSH back
  E Lifebinder's Grace  she and the allies within E_R heal E_HEAL + E_HEAL_K x INT
  R Dragonfire Rain R_N fireballs, one every R_EVERY s, on random spots within R_AREA of the target point: each
                    R_DMG + R_DMG_K x INT within R_R
A computer player's Alexstrasza takes the form when enemies gather around her and uses the dragon skills (never
flies).  Sandbox (testmap.py, Hero trials 6): 'Alexstrasza: Dragon Form now' / 'Dragon Form ends now'.
Untested in game: every part of it.
"""
import os

import deathwing

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1

PACK = os.environ.get('MAPGEN_ALEXSTRASZA_PACK', os.path.join(
    r'E:\War3\Model\Alexstrasza The Life-Binder - Red Dragon', 'Alexstrasza The Life-Binder - Red Dragon'))
DRAGON_DIR = os.path.join(PACK, 'Alexstrasza The Life-Binder - Dragon')
DRAGON_MDX = 'AlexstraszaDragon.mdx'
ICON_DIRS = {'Visage': os.path.join(PACK, 'Alexstrasza Warcraft III Classic - Visage'),
             'Dragon': os.path.join(PACK, 'Alexstrasza Warcraft III Classic - Dragon')}
NS = 'war3mapImported' + B1 + 'Alexstrasza' + B1          # heroes12.NS (asserted there)
MODEL = NS + 'AlexstraszaDragon.mdx'
FALLBACK_MODEL = B1.join(('units', 'creeps', 'RedDragon', 'RedDragon.mdl'))
ICON_NAME = 'Alexstrasza'                              # the pack's icons: BTN<ICON_NAME><Visage|Dragon>.blp
ICON_VISAGE = P + 'BTN' + ICON_NAME + 'Visage.blp'
ICON_DRAGON = P + 'BTN' + ICON_NAME + 'Dragon.blp'
FALLBACK_ICON = P + 'BTNRedDragon.blp'
WON_NAME = deathwing.WON_NAME
ATTR = 'Int'                                          # the attribute her dragon skills grow with (GetHero<ATTR>)
AI_FLY = 6.0                                          # a computer's dragon, hard pressed: seconds in the air

HERO, DUMMY, STUN = deathwing.HERO, deathwing.DUMMY, deathwing.STUN
DRAGON, FLYER = 'H0AD', 'H0AF'
BTN, MORPH, FLY, Q, W, E, R, BREATH = 'A3F0', 'A3F1', 'A3F2', 'A3F3', 'A3F4', 'A3F5', 'A3F6', 'A3F7'
BTN_ORDER = 'metamorphosis'
ORDERS = {Q: 'breathoffire', W: 'thunderclap', E: 'rejuvination', R: 'flamestrike'}

DURATION, COOLDOWN, MANA, WARN_AT = 120.0, 240.0, 150, 10.0
GIVE_UP = 10.0                                        # s to wait for the first morph before the form is given back
HP, ARMOR, SCALE = 1500, 6, 0.9
DMG_BASE, DMG_DICE, DMG_SIDES, ATK_CD, RANGE = 35, 2, 10, 1.5, 450
SPLASH = (75, 150, 200, 0.5, 0.25)                     # full / medium / small area, medium / small factor
SPEED, FLY_SPEED, FLY_HEIGHT = 300, 380, 300.0
MISSILE = B1.join(('Abilities', 'Weapons', 'RedDragonBreath', 'RedDragonMissile.mdl'))

Q_RANGE, Q_COS, Q_DMG, Q_DMG_K, Q_HEAL, Q_HEAL_K, Q_MANA, Q_CD = 700.0, 0.85, 180, 1.5, 100, 1.0, 70, 8
W_R, W_DMG, W_DMG_K, W_PUSH, W_STEPS, W_MANA, W_CD = 400.0, 150, 1.0, 300.0, 12, 90, 14
W_DELAY = 0.9                                         # the effect at the cast point (0.3 s), the wings come down 0.9 s later
E_R, E_HEAL, E_HEAL_K, E_MANA, E_CD = 700.0, 250, 2.0, 110, 18
R_RANGE, R_AREA, R_N, R_EVERY, R_R, R_DMG, R_DMG_K, R_MANA, R_CD = 900.0, 300.0, 6, 0.5, 200.0, 100, 0.6, 150, 25

# (sequence in the download, name in the map); applied in this order
RENAMES = [('Attack 1', 'Cinematic Attack 1'), ('Attack 2', 'Cinematic Attack 2'), ('Attack 3', 'Cinematic Attack 3'),
           ('Attack Slam 1', 'Cinematic Attack Slam 1'), ('Attack Slam 2', 'Cinematic Attack Slam 2'),
           ('Attack Slam Alternate', 'Cinematic Attack Slam Alternate'), ('Spell Slam 2', 'Cinematic Spell Slam 2'),
           ('Spell Throw', 'Attack 1')]


def _n(x):
    return ('%.2f' % x).rstrip('0').rstrip('.')


def _k(x):
    return _n(x) + ' x intelligence'


BTN_TIP = (
    'Alexstrasza takes her true shape for |cffffcc00%d|r seconds: the |cffff6040Dragonqueen|r, with |cffffcc00+%d|r '
    'hit points, |cffffcc00+%d|r armor and a fire breath at range %d that burns everything around its target.|n'
    'As a dragon she has her own skills - |cffffcc00Flame Breath|r (Q), |cffffcc00Wing Buffet|r (W), '
    "|cffffcc00Lifebinder's Grace|r (E), |cffffcc00Dragonfire Rain|r (R) - and can |cffffcc00Take Flight|r (F): in "
    'the air she flies over everything, out of reach of melee, faster, but with no skills. When the time is up she '
    'lands and takes her elven form again; her souls and the Soul Codex wait for her.|n|n'
    '|cffffcc00The Queen of Dragons only|r (won the trial of Deathwing). Cooldown: %d seconds.'
    % (DURATION, HP, ARMOR, RANGE, COOLDOWN))
FLY_TIP = ('Alexstrasza takes to the sky: she flies over cliffs, water and trees, melee attackers cannot reach her '
           'and she moves faster (%d instead of %d). Her fire breath still burns, but she cannot use her dragon skills '
           'until she lands.' % (FLY_SPEED, SPEED))
LAND_TIP = 'Alexstrasza lands and can use her dragon skills again.'
Q_TIP = ('A cone of red flame, %d long: enemies in it take |cffffcc00%d + %s|r magic damage, allies in it (her '
         'souls too) heal |cffffcc00%d + %s|r.|n|nCooldown: %d seconds.'
         % (Q_RANGE, Q_DMG, _k(Q_DMG_K), Q_HEAL, _k(Q_HEAL_K), Q_CD))
W_TIP = ('She beats her wings: enemies within %d take |cffffcc00%d + %s|r damage, are stunned for 1 second (heroes '
         '0.5) and the ones on the ground are thrown %d away.|n|nCooldown: %d seconds.'
         % (W_R, W_DMG, _k(W_DMG_K), W_PUSH, W_CD))
E_TIP = ('The Life-Binder\'s gift: she and every ally within %d (her souls too) heal |cffffcc00%d + %s|r.|n|n'
         'Cooldown: %d seconds.' % (E_R, E_HEAL, _k(E_HEAL_K), E_CD))
R_TIP = ('%d fireballs fall on the target area, one every %s second: each burns every enemy within %d of where it '
         'lands for |cffffcc00%d + %s|r damage.|n|nCooldown: %d seconds.'
         % (R_N, _n(R_EVERY), R_R, R_DMG, _k(R_DMG_K), R_CD))


def _btn(name):
    return P + name + '.blp'


NEW_ABILITIES = [
    (BTN, 'ANcl', 'Dragon Form', 1, {
        'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': BTN_ORDER, 'aani': 'spell',
        'aart': ICON_DRAGON, 'abpx': 0, 'abpy': 2, 'ahky': 'G', 'atp1': 'Dragon Form [|cffffcc00G|r]',
        'aub1': BTN_TIP, 'amcs': MANA, 'acdn': COOLDOWN}),
    (MORPH, 'ANrg', 'Dragon Form (morph)', 1, {
        'Eme1': HERO, 'Emeu': DRAGON, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0, 'adur': 0.5, 'ahdu': 0.0,
        'acdn': 0.0, 'amcs': 0, 'aart': ICON_DRAGON, 'abpx': 0, 'abpy': -11, 'aubx': 0, 'auby': -11,
        'atp1': 'Dragon Form'}),
    (FLY, 'Amrf', 'Take Flight', 1, {
        'Eme1': DRAGON, 'Emeu': FLYER, 'acas': 0.0, 'acdn': 0.0, 'amcs': 0, 'achd': 0,
        'aart': _btn('BTNRedDragon'), 'auar': ICON_DRAGON, 'abpx': 3, 'abpy': 1, 'aubx': 3, 'auby': 1,
        'ahky': 'F', 'auhk': 'F', 'atp1': 'Take Flight [|cffffcc00F|r]', 'aub1': FLY_TIP,
        'aut1': 'Land [|cffffcc00F|r]', 'auu1': LAND_TIP}),
    (Q, 'ANcl', 'Flame Breath', 1, {
        'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[Q], 'aran': Q_RANGE,
        'aani': 'spell', 'aart': _btn('BTNBreathOfFire'), 'abpx': 0, 'abpy': 2, 'ahky': 'Q',
        'atp1': 'Flame Breath [|cffffcc00Q|r]', 'aub1': Q_TIP, 'amcs': Q_MANA, 'acdn': float(Q_CD)}),
    (W, 'ANcl', 'Wing Buffet', 1, {
        'Ncl1': 1.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[W], 'aani': 'spell,slam',
        'aart': _btn('BTNCyclone'), 'abpx': 1, 'abpy': 2, 'ahky': 'W', 'atp1': 'Wing Buffet [|cffffcc00W|r]',
        'aub1': W_TIP, 'amcs': W_MANA, 'acdn': float(W_CD)}),
    (E, 'ANcl', "Lifebinder's Grace", 1, {
        'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[E], 'aani': 'spell',
        'aart': _btn('BTNHealingWave'), 'abpx': 2, 'abpy': 2, 'ahky': 'E',
        'atp1': "Lifebinder's Grace [|cffffcc00E|r]", 'aub1': E_TIP, 'amcs': E_MANA, 'acdn': float(E_CD)}),
    (R, 'ANcl', 'Dragonfire Rain', 1, {
        'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[R], 'aran': R_RANGE,
        'aare': R_AREA, 'aani': 'spell', 'aart': _btn('BTNRainOfFire'), 'abpx': 3, 'abpy': 2, 'ahky': 'R',
        'atp1': 'Dragonfire Rain [|cffffcc00R|r]', 'aub1': R_TIP, 'amcs': R_MANA, 'acdn': float(R_CD)}),
    # the flame of Flame Breath, cast by a dummy: the wave only (no damage, the script deals it)
    (BREATH, 'ANbf', 'Flame Breath (wave)', 1, {
        'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs3': Q_RANGE, 'Ucs4': 300.0, 'Nbf5': 0.0, 'aare': 150.0, 'aran': 99999.0,
        'amcs': 0, 'acdn': 0.0, 'adur': 0.01, 'ahdu': 0.01}),
]


def w3a_entries():
    from lichking import ability_entries
    return ability_entries([], NEW_ABILITIES)


def load():
    """the dragon model (+ texture) and the pack's icons: {archive path: bytes}; {} without the dragon model"""
    import heroes12
    import mdxdown
    out = {}
    src = os.path.join(DRAGON_DIR, DRAGON_MDX)
    if os.path.isfile(src):
        with open(src, 'rb') as fh:
            data = fh.read()
        if data[:4] == b'MDLX':
            try:
                data = mdxdown.downgrade(data)
                data, tex = heroes12.retex(data, DRAGON_DIR, NS)
                for old, new in RENAMES:
                    data = heroes12.rename_sequence(data, old, new)
                data = mdxdown.sort_sequences(data)
            except (mdxdown.Unsupported, ValueError):
                tex = None
            if tex is not None and all(heroes12._is_blp1(p) for p in tex.values()):
                out[MODEL] = data
                for a, p in tex.items():
                    with open(p, 'rb') as fh:
                        out[a] = heroes12.blp_mips(fh.read())
    for key, folder in ICON_DIRS.items():
        for pre, arcdir in (('BTN', P), ('DISBTN', PD)):
            p = os.path.join(folder, pre + ICON_NAME + key + '.blp')
            if os.path.isfile(p) and heroes12._is_blp1(p):
                with open(p, 'rb') as fh:
                    out[arcdir + pre + ICON_NAME + key + '.blp'] = fh.read()
    return out


def icon(h12, which):
    """the pack's icon if it was imported, else a built-in one"""
    own = ICON_VISAGE if which == 'Visage' else ICON_DRAGON
    return own if (h12 or {}).get(own) else FALLBACK_ICON


def units(h12, stats):
    """the two dragon forms; stats = her own form's attribute fields (heroes12), the same in every form"""
    own = bool((h12 or {}).get(MODEL))
    mdl = MODEL[:-4] + '.mdl' if own else FALLBACK_MODEL
    ic = icon(h12, 'Dragon')
    full, med, small, fmed, fsmall = SPLASH
    blurb = ('Alexstrasza in her true shape, the Queen of Dragons: a fire breath with splash, her own skills on the '
             'ground; in the air she flies over everything, with no skills.')
    common = [
        ('unam', 3, 'Dragonqueen'), ('upro', 3, 'Alexstrasza'), ('utip', 3, 'Alexstrasza, the Dragonqueen'),
        ('utub', 3, blurb), ('ides', 3, blurb),
        ('umdl', 3, mdl), ('usca', 1, SCALE if own else 1.3), ('ussc', 1, 2.5), ('uico', 3, ic), ('ussi', 3, ic),
        ('usnd', 3, 'AzureDragon'), ('uhab', 3, ''), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'human'),
        ('ubpx', 0, 0), ('ubpy', 0, 0),
        ('uhpm', 0, 100 + HP), ('udef', 0, ARMOR),
        ('ua1t', 3, 'hero'), ('ua1w', 3, 'msplash'), ('ua1m', 3, MISSILE), ('ua1z', 0, 900),
        ('ua1b', 0, DMG_BASE - DMG_DICE), ('ua1d', 0, DMG_DICE), ('ua1s', 0, DMG_SIDES), ('ua1c', 2, ATK_CD),
        ('ua1r', 0, RANGE), ('uacq', 2, float(RANGE + 150)),
        ('ua1f', 0, full), ('ua1h', 0, med), ('ua1q', 0, small), ('uhd1', 2, fmed), ('uqd1', 2, fsmall),
        ('ua1p', 3, 'ground,structure,debris,air,enemy'), ('ua1g', 3, 'ground,structure,debris,air,item,ward'),
        ('ucpt', 2, 0.3), ('ucbs', 2, 0.5), ('uimz', 2, 60.0),
        ('ushw', 1, 300.0), ('ushh', 1, 300.0), ('ushx', 1, 150.0), ('ushy', 1, 150.0),
        ('uept', 0, 2), ('uerd', 1, 100.0), ('umxp', 1, 25.0), ('umxr', 1, 20.0),
    ] + list(stats)
    ground = common + [
        ('umvt', 3, 'foot'), ('umvs', 0, SPEED), ('uani', 3, ''), ('ushu', 3, 'Shadow'),
        ('uwal', 1, round(270.0 * SCALE, 1)), ('urun', 1, round(270.0 * SCALE, 1)),
        ('udp1', 2, 0.3), ('ubs1', 2, 0.3), ('ulpx', 2, 90.0), ('ulpz', 2, 75.0)]
    air = [m for m in common if m[0] not in ('unam', 'utip')] + [
        ('unam', 3, 'Dragonqueen (flying)'), ('utip', 3, 'Alexstrasza, the Dragonqueen (flying)'),
        ('umvt', 3, 'fly'), ('umvh', 2, FLY_HEIGHT), ('umvs', 0, FLY_SPEED), ('uani', 3, 'alternate'),
        ('ushu', 3, 'ShadowFlyer'), ('udp1', 2, 0.45), ('ubs1', 2, 0.45), ('ulpx', 2, 55.0), ('ulpz', 2, 0.0)]
    return [('Hjai', DRAGON, ground), ('Hjai', FLYER, air)]


GLOBALS = '''    // ---- Alexstrasza's Dragon Form (dragonform.py)
    hashtable DF_HT = null
    boolean array DF_Open
    integer DF_Ticks = 0
    real DF_PX = 0.0
    real DF_PY = 0.0
    player DF_TestP = null
    integer DF_TestMode = 0
    unit DF_Found = null
'''

JASS = r'''//===========================================================================
//  Alexstrasza's Dragon Form (dragonform.py): the Queen of Dragons (AX_Queen) finds Dragon Form (@BTN@, G) in the
//  Soul Codex; @DUR_I@ s as the Dragonqueen (@DRAGON@ on the ground, @FLYER@ in the air), then she lands and turns
//  back.  Morphs: @MORPH@ @HERO@ <-> @DRAGON@ (hidden), @FLY@ @DRAGON@ <-> @FLYER@ (Take Flight / Land).
//  hero keys (DF_HT): 0 state (0 her own form, 1 turning into the dragon, 2 dragon, 3 turning back), 1 time left,
//    2 seconds in this state, 5 warned, 6 dragon skills hidden, 7 next try (state seconds),
//    8 landing tries, 9 Dragon Form cooldown left, 19 its button held back, 10 + k soul button k hidden,
//    30 codex hidden, 20 + k / 40 the hidden ability objects (soul k / codex)
//  timer keys: Wing Buffet 0 steps left, 1 the thrown, 2/3 centre, 4 her; Dragonfire Rain 0 her, 1 fireballs left,
//    2/3 target, 4/5 the falling fireball, 6 damage
//===========================================================================
function DF_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u)
endfunction

function DF_Friend takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u)
endfunction

function DF_Hit takes unit c, unit u, real amt returns nothing
    call UnitDamageTarget(c, u, amt, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

function DF_Heal takes unit u, real amt returns nothing
    if GetWidgetLife(u) > 0.405 then
        call SetWidgetLife(u, GetWidgetLife(u) + amt)
        call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", u, "origin"))
    endif
endfunction

function DF_Int takes unit c returns real
    return I2R(GetHero@ATTR@(c, true))
endfunction

//---------------------------------------------------------------- Flame Breath (Q): a cone, enemies burn, allies heal
function DF_Breath takes unit c, real x, real y returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(c)
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real a = Atan2(y - cy, x - cx)
    local real ca = Cos(a)
    local real sa = Sin(a)
    local real dmg = @Q_DMG@ + @Q_DMG_K@ * DF_Int(c)
    local real heal = @Q_HEAL@ + @Q_HEAL_K@ * DF_Int(c)
    local real dx
    local real dy
    local real d
    local unit u = CreateUnit(p, '@DUMMY@', cx, cy, a * bj_RADTODEG)
    call UnitApplyTimedLife(u, 'BTLF', 3.0)
    call UnitAddAbility(u, '@BREATH@')
    call IssuePointOrder(u, "breathoffire", cx + 200.0 * ca, cy + 200.0 * sa)
    call GroupEnumUnitsInRange(g, cx, cy, @Q_RANGE@ + 50.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set dx = GetUnitX(u) - cx
        set dy = GetUnitY(u) - cy
        set d = SquareRoot(dx * dx + dy * dy)
        if u != c and d <= @Q_RANGE@ and (d <= 150.0 or (dx * ca + dy * sa) / d >= @Q_COS@) then
            if DF_Foe(u, p) then
                call DF_Hit(c, u, dmg)
                call DestroyEffect(AddSpecialEffectTarget("@BURNFX@", u, "chest"))
            elseif heal > 0.0 and DF_Friend(u, p) then
                call DF_Heal(u, heal)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
endfunction

//---------------------------------------------------------------- Wing Buffet (W): damage, stun, the ground ones thrown back
function DF_PushOne takes nothing returns nothing
    local unit u = GetEnumUnit()
    local real dx = GetUnitX(u) - DF_PX
    local real dy = GetUnitY(u) - DF_PY
    local real d = SquareRoot(dx * dx + dy * dy)
    local real x
    local real y
    if d >= 1.0 and GetWidgetLife(u) > 0.405 then
        set x = GetUnitX(u) + @W_STEP@ * dx / d
        set y = GetUnitY(u) + @W_STEP@ * dy / d
        if not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call SetUnitX(u, x)
            call SetUnitY(u, y)
        endif
    endif
    set u = null
endfunction

function DF_PushTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    local integer n = LoadInteger(DF_HT, id, 0) - 1
    local group g = LoadGroupHandle(DF_HT, id, 1)
    set DF_PX = LoadReal(DF_HT, id, 2)
    set DF_PY = LoadReal(DF_HT, id, 3)
    call ForGroup(g, function DF_PushOne)
    if n <= 0 then
        call DestroyGroup(g)
        call FlushChildHashtable(DF_HT, id)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(DF_HT, id, 0, n)
    endif
    set t = null
    set g = null
endfunction

// the wings come down @W_DELAY@ s after the cast point ('Spell Slam 1'); the same timer then throws them back
function DF_BuffetGo takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local unit c = LoadUnitHandle(DF_HT, GetHandleId(t), 4)
    local group g
    local group keep
    local player p
    local real dmg
    local unit u
    if c == null or GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 then
        call FlushChildHashtable(DF_HT, GetHandleId(t))
        call DestroyTimer(t)
        set t = null
        set c = null
        return
    endif
    set g = CreateGroup()
    set keep = CreateGroup()
    set p = GetOwningPlayer(c)
    set dmg = @W_DMG@ + @W_DMG_K@ * DF_Int(c)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @W_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DF_Foe(u, p) then
            call DF_Hit(c, u, dmg)
            if GetWidgetLife(u) > 0.405 then
                call DW_Cast(p, u, '@STUN@', "thunderbolt")
                if not IsUnitType(u, UNIT_TYPE_FLYING) then
                    call GroupAddUnit(keep, u)
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    call DestroyEffect(AddSpecialEffect("@BUFFETFX@", GetUnitX(c), GetUnitY(c)))
    call SaveInteger(DF_HT, GetHandleId(t), 0, @W_STEPS@)
    call SaveGroupHandle(DF_HT, GetHandleId(t), 1, keep)
    call SaveReal(DF_HT, GetHandleId(t), 2, GetUnitX(c))
    call SaveReal(DF_HT, GetHandleId(t), 3, GetUnitY(c))
    call TimerStart(t, 0.03, true, function DF_PushTick)
    set g = null
    set keep = null
    set p = null
    set t = null
    set c = null
endfunction

function DF_Buffet takes unit c returns nothing
    local timer t = CreateTimer()
    call SaveUnitHandle(DF_HT, GetHandleId(t), 4, c)
    call TimerStart(t, @W_DELAY@, false, function DF_BuffetGo)
    set t = null
endfunction

//---------------------------------------------------------------- Lifebinder's Grace (E): she and her allies around heal
function DF_Grace takes unit c returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(c)
    local real heal = @E_HEAL@ + @E_HEAL_K@ * DF_Int(c)
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @E_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DF_Friend(u, p) then
            call DF_Heal(u, heal)
        endif
    endloop
    call DestroyGroup(g)
    call DestroyEffect(AddSpecialEffect("@GRACEFX@", GetUnitX(c), GetUnitY(c)))
    set g = null
    set p = null
endfunction

//---------------------------------------------------------------- Dragonfire Rain (R): a fireball every @R_EVERY@ s
function DF_RainStep takes timer t returns nothing
    local integer id = GetHandleId(t)
    local unit c = LoadUnitHandle(DF_HT, id, 0)
    local integer n = LoadInteger(DF_HT, id, 1)
    local player p
    local group g
    local unit u
    local real x
    local real y
    local real r
    local real a
    // the fireball in the air lands
    if HaveSavedReal(DF_HT, id, 4) then
        set x = LoadReal(DF_HT, id, 4)
        set y = LoadReal(DF_HT, id, 5)
        call RemoveSavedReal(DF_HT, id, 4)
        if c != null and GetUnitTypeId(c) != 0 then
            set p = GetOwningPlayer(c)
            set g = CreateGroup()
            call GroupEnumUnitsInRange(g, x, y, @R_R@, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if DF_Foe(u, p) then
                    call DF_Hit(c, u, LoadReal(DF_HT, id, 6))
                    call DestroyEffect(AddSpecialEffectTarget("@BURNFX@", u, "chest"))
                endif
            endloop
            call DestroyGroup(g)
        endif
    endif
    if n > 0 then
        set r = @R_AREA@ * SquareRoot(GetRandomReal(0.0, 1.0))
        set a = GetRandomReal(0.0, 6.2832)
        set x = LoadReal(DF_HT, id, 2) + r * Cos(a)
        set y = LoadReal(DF_HT, id, 3) + r * Sin(a)
        call DestroyEffect(AddSpecialEffect("@RAINFX@", x, y))
        call SaveReal(DF_HT, id, 4, x)
        call SaveReal(DF_HT, id, 5, y)
        call SaveInteger(DF_HT, id, 1, n - 1)
    elseif not HaveSavedReal(DF_HT, id, 4) then
        call FlushChildHashtable(DF_HT, id)
        call PauseTimer(t)
        call DestroyTimer(t)
    endif
    set c = null
    set p = null
    set g = null
endfunction

function DF_RainTick takes nothing returns nothing
    call DF_RainStep(GetExpiredTimer())
endfunction

function DF_Rain takes unit c, real x, real y returns nothing
    local timer t = CreateTimer()
    local integer id = GetHandleId(t)
    call SaveUnitHandle(DF_HT, id, 0, c)
    call SaveInteger(DF_HT, id, 1, @R_N@)
    call SaveReal(DF_HT, id, 2, x)
    call SaveReal(DF_HT, id, 3, y)
    call SaveReal(DF_HT, id, 6, @R_DMG@ + @R_DMG_K@ * DF_Int(c))
    call DF_RainStep(t)
    call TimerStart(t, @R_EVERY@, true, function DF_RainTick)
    set t = null
endfunction

//---------------------------------------------------------------- the forms
function DF_SetState takes unit h, integer st returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(DF_HT, k, 0, st)
    call SaveReal(DF_HT, k, 2, 0.0)
    call SaveReal(DF_HT, k, 7, 0.0)
    call SaveInteger(DF_HT, k, 8, 0)
endfunction

function DF_Skill takes integer i returns integer
    if i == 0 then
        return '@Q@'
    elseif i == 1 then
        return '@W@'
    elseif i == 2 then
        return '@E@'
    endif
    return '@R@'
endfunction

// her own form's buttons.  The soul summons are permanent abilities (AX_Learn): they stay through the morphs and are
// greyed and hidden while she is a dragon.  The Soul Codex is a unit-type ability of her own form: the morph takes it
// away with every button in it and her own form gets it back whole (DF_Sync then gives its buttons their ranks back);
// only if a codex were still there in a dragon form is it hidden too.  A button is enabled again only if it is the
// same ability object that was hidden (BlzGetUnitAbility, kept with SaveAbilityHandle): never once too often.
function DF_HideOne takes unit h, integer a, integer key, boolean hide returns nothing
    local integer k = GetHandleId(h)
    if a == 0 then
        return
    elseif hide and GetUnitAbilityLevel(h, a) > 0 and not LoadBoolean(DF_HT, k, key) then
        call BlzUnitDisableAbility(h, a, true, true)
        call SaveBoolean(DF_HT, k, key, true)
        call SaveAbilityHandle(DF_HT, k, key + 10, BlzGetUnitAbility(h, a))
    elseif not hide and LoadBoolean(DF_HT, k, key) then
        if GetUnitAbilityLevel(h, a) > 0 and BlzGetUnitAbility(h, a) == LoadAbilityHandle(DF_HT, k, key + 10) then
            call BlzUnitDisableAbility(h, a, false, false)
        endif
        call SaveBoolean(DF_HT, k, key, false)
        call RemoveSavedHandle(DF_HT, k, key + 10)
    endif
endfunction

// the Dragon Form button of a codex made anew lost its cooldown: it stays greyed (not hidden) for the rest of the
// form's own cooldown (key 9).  Same bookkeeping as DF_HideOne; a codex made anew again gets its new button greyed.
function DF_GreyOne takes unit h, integer a, integer key, boolean grey returns nothing
    local integer k = GetHandleId(h)
    local boolean same = LoadBoolean(DF_HT, k, key) and BlzGetUnitAbility(h, a) == LoadAbilityHandle(DF_HT, k, key + 10)
    if grey and not same and GetUnitAbilityLevel(h, a) > 0 then
        call BlzUnitDisableAbility(h, a, true, false)
        call SaveBoolean(DF_HT, k, key, true)
        call SaveAbilityHandle(DF_HT, k, key + 10, BlzGetUnitAbility(h, a))
    elseif not grey and LoadBoolean(DF_HT, k, key) then
        if same then
            call BlzUnitDisableAbility(h, a, false, false)
        endif
        call SaveBoolean(DF_HT, k, key, false)
        call RemoveSavedHandle(DF_HT, k, key + 10)
    endif
endfunction

function DF_HideSouls takes unit h, boolean hide returns nothing
    local integer i = 1
    loop
        exitwhen i > 7
        call DF_HideOne(h, AX_SoulAbil(i), 10 + i, hide)
        set i = i + 1
    endloop
endfunction

// the dragon skills Q W E R (permanent: they stay through Take Flight / Land)
function DF_AddSkills takes unit h returns nothing
    local integer i = 0
    loop
        exitwhen i > 3
        if GetUnitAbilityLevel(h, DF_Skill(i)) == 0 then
            call UnitAddAbility(h, DF_Skill(i))
            call UnitMakeAbilityPermanent(h, true, DF_Skill(i))
        endif
        set i = i + 1
    endloop
    call SaveBoolean(DF_HT, GetHandleId(h), 6, false)
endfunction

// in the air: no skills (greyed and hidden; their cooldowns keep running)
function DF_ShowSkills takes unit h, boolean show returns nothing
    local integer i = 0
    if show != LoadBoolean(DF_HT, GetHandleId(h), 6) then
        return
    endif
    loop
        exitwhen i > 3
        call BlzUnitDisableAbility(h, DF_Skill(i), not show, not show)
        set i = i + 1
    endloop
    call SaveBoolean(DF_HT, GetHandleId(h), 6, not show)
endfunction

function DF_RemoveSkills takes unit h returns nothing
    local integer i = 0
    call DF_ShowSkills(h, true)
    loop
        exitwhen i > 3
        call UnitRemoveAbility(h, DF_Skill(i))
        set i = i + 1
    endloop
    call UnitRemoveAbility(h, '@FLY@')
    call SaveBoolean(DF_HT, GetHandleId(h), 6, false)
endfunction

// the morph order was taken: her soul buttons go and the dragon skills come at once, not when the morph is over
function DF_Swap takes unit h returns nothing
    if not LoadBoolean(DF_HT, GetHandleId(h), 3) then
        call SaveBoolean(DF_HT, GetHandleId(h), 3, true)
        call DF_HideSouls(h, true)
        call DF_AddSkills(h)
    endif
endfunction

function DF_Unswap takes unit h returns nothing
    if LoadBoolean(DF_HT, GetHandleId(h), 3) then
        call SaveBoolean(DF_HT, GetHandleId(h), 3, false)
        call DF_RemoveSkills(h)
        call DF_HideSouls(h, false)
    endif
    call DF_HideOne(h, '@CODEX@', 30, false)
endfunction

// after a change of form: the Queen's name and the trial's fire (deathwing.py) on the new model
function DF_Look takes unit h returns nothing
    local integer k = GetHandleId(h)
    local effect e = LoadEffectHandle(DW_HT, k, 12)
    if e != null then
        call DestroyEffect(e)
        call SaveEffectHandle(DW_HT, k, 12, AddSpecialEffectTarget("@WONFX@", h, "origin"))
    endif
    if GetUnitTypeId(h) == '@HERO@' and AX_Queen[GetPlayerId(GetOwningPlayer(h))] then
        call BlzSetUnitName(h, "@WON_NAME@")
    endif
    set e = null
endfunction

function DF_Enter takes unit h returns nothing
    call DF_SetState(h, 2)
    call SaveBoolean(DF_HT, GetHandleId(h), 5, false)
    call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
    call DF_Swap(h)
    call DF_HideOne(h, '@CODEX@', 30, true)
    if GetUnitAbilityLevel(h, '@FLY@') == 0 then
        call UnitAddAbility(h, '@FLY@')
        call UnitMakeAbilityPermanent(h, true, '@FLY@')
    endif
    // a morph tags its new form 'alternate' (the stock forms share one model); on this model 'alternate' is the
    // dragon in the air, so the ground dragon drops the tag (Take Flight puts it on again, Land takes it off)
    if GetUnitTypeId(h) == '@DRAGON@' then
        call AddUnitAnimationProperties(h, "alternate", false)
        call SetUnitAnimation(h, "stand")
        call SaveReal(DF_HT, GetHandleId(h), 50, 0.8)
    endif
    call DF_Look(h)
    call DestroyEffect(AddSpecialEffect("@MORPHFX@", GetUnitX(h), GetUnitY(h)))
endfunction

// her own form again: the codex (given back whole by the morph) shows the ranks, points refreshed
function DF_Sync takes unit h returns nothing
    local integer k = 1
    loop
        exitwhen k > 7
        if GetUnitAbilityLevel(h, AX_CodexAbil(k)) != AX_Rank(h, k) + 1 then
            call SetUnitAbilityLevel(h, AX_CodexAbil(k), AX_Rank(h, k) + 1)
        endif
        set k = k + 1
    endloop
    call AX_Refresh(h)
endfunction

// a fresh Soul Codex: a codex kept through a morph keeps none of the buttons in it, so it is made anew
function DF_Codex takes unit h returns nothing
    if GetUnitAbilityLevel(h, '@CODEX@') > 0 then
        call UnitRemoveAbility(h, '@CODEX@')
    endif
    call UnitAddAbility(h, '@CODEX@')
    call DF_Sync(h)
endfunction

function DF_Leave takes unit h returns nothing
    call DF_SetState(h, 0)
    call DF_Unswap(h)
    call AddUnitAnimationProperties(h, "alternate", false)
    call DF_Codex(h)
    call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 1)
    call DF_Look(h)
    call DestroyEffect(AddSpecialEffect("@MORPHFX@", GetUnitX(h), GetUnitY(h)))
    call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "@BACK_MSG@")
endfunction

// right after the morph order: the new form is looked for every 0.02 s, so the dragon is set up the moment it is one
function DF_WatchTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    local unit h = LoadUnitHandle(DF_HT, id, 0)
    local integer n = LoadInteger(DF_HT, id, 1) + 1
    local integer ut = GetUnitTypeId(h)
    if (ut == '@DRAGON@' or ut == '@FLYER@') and LoadInteger(DF_HT, GetHandleId(h), 0) == 1 then
        call DF_Enter(h)
    endif
    if n > 150 or ut == 0 or LoadInteger(DF_HT, GetHandleId(h), 0) != 1 then
        if ut != 0 then
            call SaveBoolean(DF_HT, GetHandleId(h), 4, false)
        endif
        call FlushChildHashtable(DF_HT, id)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(DF_HT, id, 1, n)
    endif
    set t = null
    set h = null
endfunction

// one try of the morph to the dragon; true if the order was taken
function DF_Try takes unit h returns boolean
    local integer k = GetHandleId(h)
    local timer t
    if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
        call UnitAddAbility(h, '@MORPH@')
        call UnitMakeAbilityPermanent(h, true, '@MORPH@')
    endif
    if not IssueImmediateOrder(h, "robogoblin") then
        return false
    endif
    call DF_Swap(h)
    if not LoadBoolean(DF_HT, k, 4) then
        call SaveBoolean(DF_HT, k, 4, true)
        set t = CreateTimer()
        call SaveUnitHandle(DF_HT, GetHandleId(t), 0, h)
        call SaveInteger(DF_HT, GetHandleId(t), 1, 0)
        call TimerStart(t, 0.02, true, function DF_WatchTick)
        set t = null
    endif
    return true
endfunction

function DF_TryNow takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local unit h = LoadUnitHandle(DF_HT, GetHandleId(t), 0)
    if GetUnitTypeId(h) == '@HERO@' and LoadInteger(DF_HT, GetHandleId(h), 0) == 1 and GetWidgetLife(h) > 0.405 then
        call DF_Try(h)
    endif
    call FlushChildHashtable(DF_HT, GetHandleId(t))
    call DestroyTimer(t)
    set t = null
    set h = null
endfunction

// Dragon Form was cast: the morph goes out as soon as the cast is over
function DF_Begin takes unit h returns nothing
    local timer t = CreateTimer()
    call DF_SetState(h, 1)
    call SaveReal(DF_HT, GetHandleId(h), 1, @DUR@)
    call SaveUnitHandle(DF_HT, GetHandleId(t), 0, h)
    call TimerStart(t, 0.0, false, function DF_TryNow)
    set t = null
endfunction

// she cannot land where she is (water, a cliff): a walkable spot further out on every try
function DF_Spot takes unit h, integer n returns nothing
    local real r = 150.0 * I2R(n + 1)
    local real a = 0.0
    local real x
    local real y
    if not IsTerrainPathable(GetUnitX(h), GetUnitY(h), PATHING_TYPE_WALKABILITY) or r > 1500.0 then
        return
    endif
    loop
        exitwhen a > 6.2
        set x = GetUnitX(h) + r * Cos(a)
        set y = GetUnitY(h) + r * Sin(a)
        if RectContainsCoords(bj_mapInitialPlayableArea, x, y) and not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call SetUnitX(h, x)
            call SetUnitY(h, y)
            return
        endif
        set a = a + 0.5236
    endloop
endfunction

//---------------------------------------------------------------- a computer player's Alexstrasza
function DF_Count takes unit h, real x, real y, real r returns integer
    local group g = CreateGroup()
    local player p = GetOwningPlayer(h)
    local integer n = 0
    local unit u
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DF_Foe(u, p) and IsUnitVisible(u, p) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                set n = n + 3
            else
                set n = n + 1
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
    return n
endfunction

function DF_Nearest takes unit h, real r returns unit
    local group g = CreateGroup()
    local player p = GetOwningPlayer(h)
    local unit u
    local unit best = null
    local real bd = r * r
    local real dx
    local real dy
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DF_Foe(u, p) and IsUnitVisible(u, p) then
            set dx = GetUnitX(u) - GetUnitX(h)
            set dy = GetUnitY(u) - GetUnitY(h)
            if dx * dx + dy * dy <= bd then
                set bd = dx * dx + dy * dy
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set p = null
    set DF_Found = best
    set best = null
    return DF_Found
endfunction

function DF_Ready takes unit h, integer a, integer mana returns boolean
    return GetUnitAbilityLevel(h, a) > 0 and BlzGetUnitAbilityCooldownRemaining(h, a) <= 0.0 and GetUnitState(h, UNIT_STATE_MANA) >= I2R(mana)
endfunction

// once a second.  Key 60: > 0 seconds left in the air, <= 0 seconds since the last flight (down to -30)
function DF_AI takes unit h, integer st returns nothing
    local player p = GetOwningPlayer(h)
    local integer k = GetHandleId(h)
    local integer need = 5
    local real fl
    local unit e
    if GetPlayerController(p) == MAP_CONTROL_USER or GetWidgetLife(h) <= 0.405 or IsUnitPaused(h) then
        set p = null
        return
    endif
    set fl = LoadReal(DF_HT, k, 60)
    if fl > -30.0 then
        call SaveReal(DF_HT, k, 60, fl - 1.0)
    endif
    if GetPlayerId(p) >= bj_MAX_PLAYERS then
        // a trial's hero (deathwing.py, Neutral Hostile): one enemy hero is enough
        set need = 3
    endif
    if st == 0 and GetUnitTypeId(h) == '@HERO@' then
        if DF_Open[GetPlayerId(p)] and DF_Ready(h, '@BTN@', @MANA@) and LoadReal(DF_HT, k, 9) <= 0.0 and DF_Count(h, GetUnitX(h), GetUnitY(h), 800.0) >= need then
            call IssueImmediateOrder(h, "@BTN_ORDER@")
        endif
    elseif st == 2 and GetUnitTypeId(h) == '@FLYER@' then
        if fl <= 1.0 then
            call IssueImmediateOrder(h, "unravenform")
        endif
    elseif st == 2 and GetUnitTypeId(h) == '@DRAGON@' then
        set e = DF_Nearest(h, @Q_RANGE@ - 50.0)
        if e != null and DF_Ready(h, '@Q@', @Q_MANA@) then
            call IssuePointOrder(h, "@Q_ORDER@", GetUnitX(e), GetUnitY(e))
        elseif DF_Ready(h, '@W@', @W_MANA@) and DF_Count(h, GetUnitX(h), GetUnitY(h), @W_R@ - 50.0) >= 3 then
            call IssueImmediateOrder(h, "@W_ORDER@")
        elseif DF_Ready(h, '@E@', @E_MANA@) and @E_AI@ then
            call IssueImmediateOrder(h, "@E_ORDER@")
        elseif e != null and DF_Ready(h, '@R@', @R_MANA@) and DF_Count(h, GetUnitX(e), GetUnitY(e), @R_AREA@) >= 4 then
            call IssuePointOrder(h, "@R_ORDER@", GetUnitX(e), GetUnitY(e))
        elseif fl <= -20.0 and GetWidgetLife(h) < 0.4 * GetUnitState(h, UNIT_STATE_MAX_LIFE) and DF_Count(h, GetUnitX(h), GetUnitY(h), 300.0) >= 3 then
            // hard pressed with no skill ready: a few seconds in the air, out of reach of the melee
            call SaveReal(DF_HT, k, 60, @AI_FLY@)
            call IssueImmediateOrder(h, "ravenform")
        endif
    endif
    set p = null
    set e = null
endfunction

//---------------------------------------------------------------- the tick (0.1 s) for every Alexstrasza (AX_Heroes)
function DF_Each takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer id = GetUnitTypeId(h)
    local integer st = LoadInteger(DF_HT, k, 0)
    local player p = GetOwningPlayer(h)
    local integer pid = GetPlayerId(p)
    local boolean alive = GetWidgetLife(h) > 0.405
    local real t
    local real left
    local real cd
    if id == 0 or IsUnitIllusion(h) then
        set h = null
        set p = null
        return
    endif
    if AX_Queen[pid] and not DF_Open[pid] then
        set DF_Open[pid] = true
        call SetPlayerAbilityAvailable(p, '@BTN@', true)
        call DisplayTextToPlayer(p, 0, 0, "@OPEN_MSG@")
    endif
    set cd = LoadReal(DF_HT, k, 9)
    if cd > 0.0 then
        set cd = cd - 0.1
        call SaveReal(DF_HT, k, 9, cd)
    endif
    if st == 0 and id == '@HERO@' then
        // her codex was made anew on her return and its Dragon Form button lost its cooldown: greyed until it is over
        call DF_GreyOne(h, '@BTN@', 19, cd > 1.0 and BlzGetUnitAbilityCooldownRemaining(h, '@BTN@') < cd - 1.0)
    endif
    set t = LoadReal(DF_HT, k, 2) + 0.1
    call SaveReal(DF_HT, k, 2, t)
    if st == 0 and id == '@HERO@' and (GetUnitAbilityLevel(h, '@CODEX@') == 0 or GetUnitAbilityLevel(h, AX_CodexAbil(1)) == 0) then
        call DF_Codex(h)
    endif
    if st == 1 then
        // turning into the dragon (retried until it took)
        if id == '@DRAGON@' or id == '@FLYER@' then
            call DF_Enter(h)
        elseif not alive then
            call DF_SetState(h, 0)
            call DF_Unswap(h)
        elseif t > @GIVE_UP@ then
            // the morph never took (stunned or silenced the whole time): the form is not spent
            call DF_SetState(h, 0)
            call DF_Unswap(h)
            call SaveReal(DF_HT, k, 9, 0.0)
            call BlzEndUnitAbilityCooldown(h, '@BTN@')
            call DisplayTextToPlayer(p, 0, 0, "@FAIL_MSG@")
        elseif t >= LoadReal(DF_HT, k, 7) and GetUnitCurrentOrder(h) != OrderId("robogoblin") then
            call SaveReal(DF_HT, k, 7, t + 0.3)
            call DF_Try(h)
        endif
    elseif st == 2 then
        if id == '@HERO@' then
            call DF_Leave(h)
        elseif not alive then
            call DF_SetState(h, 3)
        else
            set left = LoadReal(DF_HT, k, 1) - 0.1
            call SaveReal(DF_HT, k, 1, left)
            call DF_ShowSkills(h, id == '@DRAGON@')
            if LoadReal(DF_HT, k, 50) > 0.0 then
                call SaveReal(DF_HT, k, 50, LoadReal(DF_HT, k, 50) - 0.1)
                if LoadReal(DF_HT, k, 50) <= 0.0 and id == '@DRAGON@' then
                    call AddUnitAnimationProperties(h, "alternate", false)
                endif
            endif
            if left <= @WARN_AT@ and not LoadBoolean(DF_HT, k, 5) then
                call SaveBoolean(DF_HT, k, 5, true)
                call DisplayTextToPlayer(p, 0, 0, "@WARN_MSG@")
            endif
            if left <= 0.0 then
                call DF_SetState(h, 3)
            endif
        endif
    elseif st == 3 then
        // turning back: land first, then the elven form (retried until it took)
        if id == '@HERO@' then
            call DF_Leave(h)
        elseif alive then
            if id == '@FLYER@' then
                call DF_ShowSkills(h, false)
                if t >= LoadReal(DF_HT, k, 7) then
                    call SaveReal(DF_HT, k, 7, t + 2.0)
                    if t >= 2.0 then
                        call DF_Spot(h, LoadInteger(DF_HT, k, 8))
                        call SaveInteger(DF_HT, k, 8, LoadInteger(DF_HT, k, 8) + 1)
                    endif
                    call IssueImmediateOrder(h, "unravenform")
                endif
            elseif t >= LoadReal(DF_HT, k, 7) then
                call SaveReal(DF_HT, k, 7, t + 1.0)
                call SaveInteger(DF_HT, k, 8, LoadInteger(DF_HT, k, 8) + 1)
                if ModuloInteger(LoadInteger(DF_HT, k, 8), 5) == 0 then
                    // still a dragon after 5 tries: a fresh morph ability (it reads the form from her unit type)
                    call UnitRemoveAbility(h, '@MORPH@')
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "unrobogoblin")
            endif
        endif
    endif
    if ModuloInteger(DF_Ticks + pid, 10) == 0 then
        call DF_AI(h, LoadInteger(DF_HT, k, 0))
    endif
    set h = null
    set p = null
endfunction

function DF_Tick takes nothing returns nothing
    set DF_Ticks = DF_Ticks + 1
    call ForGroup(AX_Heroes, function DF_Each)
endfunction

function DF_OnSpell takes nothing returns nothing
    local integer a = GetSpellAbilityId()
    local unit c = GetTriggerUnit()
    if a == '@BTN@' then
        if GetUnitTypeId(c) == '@HERO@' and LoadInteger(DF_HT, GetHandleId(c), 0) == 0 then
            call DF_Begin(c)
            call SaveReal(DF_HT, GetHandleId(c), 9, @COOLDOWN@)
            call DestroyEffect(AddSpecialEffectTarget("@CASTFX@", c, "origin"))
        endif
    elseif a == '@Q@' then
        call DF_Breath(c, GetSpellTargetX(), GetSpellTargetY())
    elseif a == '@W@' then
        call DF_Buffet(c)
    elseif a == '@E@' then
        call DF_Grace(c)
    elseif a == '@R@' then
        call DF_Rain(c, GetSpellTargetX(), GetSpellTargetY())
    endif
    set c = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set DF_TestP first
function DF_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == DF_TestP and GetWidgetLife(h) > 0.405 then
        if not AX_Queen[GetPlayerId(DF_TestP)] then
            call DisplayTextToPlayer(DF_TestP, 0, 0, "@NOTYET_MSG@")
        elseif DF_TestMode == 1 and LoadInteger(DF_HT, k, 0) == 0 and GetUnitTypeId(h) == '@HERO@' then
            call DF_Begin(h)
        elseif DF_TestMode == 2 and LoadInteger(DF_HT, k, 0) == 2 then
            call SaveReal(DF_HT, k, 1, 0.0)
        endif
    endif
    set h = null
endfunction

function DF_TestNow takes nothing returns nothing
    set DF_TestMode = 1
    call ForGroup(AX_Heroes, function DF_TestEach)
endfunction

function DF_TestEnd takes nothing returns nothing
    set DF_TestMode = 2
    call ForGroup(AX_Heroes, function DF_TestEach)
endfunction

function DF_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set DF_HT = InitHashtable()
    loop
        exitwhen i >= bj_MAX_PLAYERS
        call SetPlayerAbilityAvailable(Player(i), '@BTN@', false)
        set i = i + 1
    endloop
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function DF_OnSpell)
    call TimerStart(CreateTimer(), 0.1, true, function DF_Tick)
    set t = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


MSG = {
    'OPEN': '|cffff6040Dragon Form|r: the Queen of Dragons can take her true shape - open the |cffffcc00Soul Codex|r '
            '(O) and press |cffffcc00G|r.',
    'WARN': '|cffff6040Dragon Form|r: Alexstrasza takes her elven form again in %d seconds.' % WARN_AT,
    'BACK': '|cffff6040Dragon Form|r is over: Alexstrasza takes her elven form again.',
    'FAIL': '|cffff6040Dragon Form|r could not take hold - Alexstrasza can try again.',
    'NOTYET': "Alexstrasza is not the Queen of Dragons yet - use 'Alexstrasza: be Queen of Dragons now' first.",
}


FXS = {
    '@HEALFX@': _fx('Abilities', 'Spells', 'Human', 'Heal', 'HealTarget.mdl'),
    '@BURNFX@': _fx('Abilities', 'Spells', 'Other', 'BreathOfFire', 'BreathOfFireDamage.mdl'),
    '@BUFFETFX@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
    '@GRACEFX@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
    '@RAINFX@': _fx('Abilities', 'Spells', 'Demon', 'RainOfFire', 'RainOfFireTarget.mdl'),
    '@MORPHFX@': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
    '@CASTFX@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
    '@WONFX@': _fx('Abilities', 'Spells', 'Other', 'ImmolationRed', 'ImmolationRedTarget.mdl'),
}
# the AI's E: Lifebinder's Grace when she is hurt
E_AI = 'GetWidgetLife(h) < 0.6 * GetUnitState(h, UNIT_STATE_MAX_LIFE)'


def jass(codex):
    """the form's JASS from JASS (generic: blackdragon.py adopts it with its own globals)"""
    assert all('"' not in m and B1 not in m for m in MSG.values())
    rep = {
        '@HERO@': HERO, '@DRAGON@': DRAGON, '@FLYER@': FLYER, '@DUMMY@': DUMMY, '@STUN@': STUN, '@CODEX@': codex,
        '@BTN@': BTN, '@MORPH@': MORPH, '@FLY@': FLY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@BREATH@': BREATH,
        '@BTN_ORDER@': BTN_ORDER, '@Q_ORDER@': ORDERS[Q], '@W_ORDER@': ORDERS[W], '@E_ORDER@': ORDERS[E],
        '@R_ORDER@': ORDERS[R], '@WON_NAME@': WON_NAME, '@ATTR@': ATTR, '@E_AI@': E_AI, '@AI_FLY@': '%.1f' % AI_FLY,
        '@DUR@': '%.1f' % DURATION, '@COOLDOWN@': '%.1f' % COOLDOWN, '@GIVE_UP@': '%.1f' % GIVE_UP, '@W_DELAY@': '%.2f' % W_DELAY,
        '@MANA@': str(MANA), '@Q_MANA@': str(Q_MANA), '@W_MANA@': str(W_MANA), '@E_MANA@': str(E_MANA),
        '@R_MANA@': str(R_MANA), '@DUR_I@': '%d' % DURATION, '@WARN_AT@': '%.1f' % WARN_AT,
        '@Q_RANGE@': '%.1f' % Q_RANGE, '@Q_COS@': '%.2f' % Q_COS, '@Q_DMG@': '%.1f' % Q_DMG,
        '@Q_DMG_K@': '%.2f' % Q_DMG_K, '@Q_HEAL@': '%.1f' % Q_HEAL, '@Q_HEAL_K@': '%.2f' % Q_HEAL_K,
        '@W_R@': '%.1f' % W_R, '@W_DMG@': '%.1f' % W_DMG, '@W_DMG_K@': '%.2f' % W_DMG_K,
        '@W_STEP@': '%.1f' % (W_PUSH / W_STEPS), '@W_STEPS@': str(W_STEPS),
        '@E_R@': '%.1f' % E_R, '@E_HEAL@': '%.1f' % E_HEAL, '@E_HEAL_K@': '%.2f' % E_HEAL_K,
        '@R_AREA@': '%.1f' % R_AREA, '@R_N@': str(R_N), '@R_EVERY@': '%.2f' % R_EVERY, '@R_R@': '%.1f' % R_R,
        '@R_DMG@': '%.1f' % R_DMG, '@R_DMG_K@': '%.2f' % R_DMG_K,
    }
    rep.update(FXS)
    for key, v in MSG.items():
        rep['@%s_MSG@' % key] = v
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
