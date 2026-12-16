"""Deathwing's Black Dragon form (2026-12-11), the mirror of Alexstrasza's Dragon Form (dragonform.py).  The user:
'add a Deathwing hero, the opposite of Alexstrasza, working the same way but on the motif of the seven deadly sins;
the two heroes are each other's trial'.

Model: the Black Dragon of "Deathwing [The Destroyer] - Black Dragon" by Dartz (Blizzard Entertainment) - the user's
own download, read as data only (MDX 800, sequences in time order, every texture with its mipmaps).  heroes13.py takes
the pack's Visage Form for his own form.  The pack's Classic icons (BLP) are imported as BTN/DISBTN DeathwingVisage /
DeathwingDragon.  The dragon model, read offline: the plain sequences stand and walk on the ground, the 'Alternate'
ones fly (wings spread); there is no 'Morph' (take-off) sequence, only 'Morph Alternate'.  Renamed when the map is
built: 'Attack Slam' and 'Spell Slam 1' (both 5.3 s) -> 'Cinematic ...' (never played; slim.py drops them), so Earth
Shatter plays 'Spell Slam 2' (2.0 s).

Everything runs on dragonform.py's code: jass(), load() and icon() are dragonform's own functions adopted with this
module's globals (_adopt), and the JASS is dragonform.JASS with DF_ -> BD_, AX_ -> NX_ (heroes13.py, Deathwing) and
its Lifebinder's Grace swapped for Blood of the Old Gods.  The Aspect of Death (deathwing.py, NX_Aspect) finds Black
Dragon (BTN, G) in the Sin Codex; DURATION s as the Black Dragon:
  DRAGON  on the ground: +HP life, +ARMOR armor, melee claws (RANGE) that cleave CLEAVE_PCT of each blow, the four
          skills (Q W E R) and Take Flight (F, at (1,1): his own form's Blood Covenant place; (3,1) is the
          engine's learn button); his own hero skills go with him through every morph (heroes13 lists them in every
          form) and stay hidden while he is a dragon, like the covenant and the codex
  FLYER   in the air: flies over everything, faster, a fire breath at FLY_RANGE with splash; no skills
  Q Shadowflame Breath  a cone of Q_RANGE: Q_DMG + Q_DMG_K x strength to enemies (no heal)
  W Earth Shatter       he rears up ('Spell Slam 2'); W_DELAY later enemies within W_R take W_DMG + W_DMG_K x
                        strength, are stunned (deathwing.STUN) and the ground ones are thrown W_PUSH back
  E Blood of the Old Gods  every enemy within E_R takes E_DMG + E_DMG_K x strength; he heals E_DRAIN of it all
  R Cataclysm           R_N molten rocks, one every R_EVERY s, on random spots within R_AREA: R_DMG + R_DMG_K x
                        strength within R_R each
A computer player's Deathwing (and the trial's) takes the form when enemies gather, uses the four skills and, hard
pressed with nothing ready, flies for a few seconds (dragonform's AI).
Untested in game: every part of it.
"""
import os
import re
import types

import deathwing
import dragonform

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1

PACK = os.environ.get('MAPGEN_DEATHWING_PACK', r'E:\War3\Model\Deathwing The Destroyer - Black Dragon')
DRAGON_DIR = os.path.join(PACK, 'Deathwing The Destroyer - Black Dragon')
DRAGON_MDX = 'DeathwingDragon.mdx'
ICON_DIRS = {'Visage': os.path.join(PACK, 'Deathwing Warcraft III Classic Visage Form'),
             'Dragon': os.path.join(PACK, 'Deathwing Warcraft III Classic Black Dragon')}
NS = 'war3mapImported' + B1 + 'Deathwing' + B1           # heroes13.NS (asserted there)
MODEL = NS + 'DeathwingDragon.mdx'
FALLBACK_MODEL = B1.join(('units', 'creeps', 'BlackDragon', 'BlackDragon.mdl'))
ICON_NAME = 'Deathwing'
ICON_VISAGE = P + 'BTN' + ICON_NAME + 'Visage.blp'
ICON_DRAGON = P + 'BTN' + ICON_NAME + 'Dragon.blp'
FALLBACK_ICON = P + 'BTNBlackDragon.blp'

HERO, DUMMY, STUN = 'H0DW', deathwing.DUMMY, deathwing.STUN
DRAGON, FLYER = 'H0DX', 'H0DY'
BTN, MORPH, FLY, Q, W, E, R, BREATH, CLEAVE = 'A7F0', 'A7F1', 'A7F2', 'A7F3', 'A7F4', 'A7F5', 'A7F6', 'A7F7', 'A7F8'
BTN_ORDER = 'metamorphosis'
ORDERS = {Q: 'breathoffire', W: 'thunderclap', E: 'rejuvination', R: 'flamestrike'}
WON_NAME = deathwing.WON_NAME2
ATTR = 'Str'
AI_FLY = 6.0

DURATION, COOLDOWN, MANA, WARN_AT = 120.0, 240.0, 150, 10.0
GIVE_UP = 10.0
HP, ARMOR, SCALE = 1800, 8, 1.2        # its head is at 125 at scale 1 (the red dragon's 163 x 0.9)
DMG_BASE, DMG_DICE, DMG_SIDES, ATK_CD, RANGE = 45, 2, 10, 1.8, 200
CLEAVE_PCT, CLEAVE_R = 0.4, 200.0
FLY_RANGE = 450
SPLASH = (75, 150, 200, 0.5, 0.25)
SPEED, FLY_SPEED, FLY_HEIGHT = 300, 380, 320.0
MISSILE = B1.join(('Abilities', 'Weapons', 'RedDragonBreath', 'RedDragonMissile.mdl'))

Q_RANGE, Q_COS, Q_DMG, Q_DMG_K, Q_HEAL, Q_HEAL_K, Q_MANA, Q_CD = 700.0, 0.85, 200, 1.6, 0, 0.0, 70, 8
W_R, W_DMG, W_DMG_K, W_PUSH, W_STEPS, W_MANA, W_CD = 450.0, 160, 1.2, 300.0, 12, 90, 14
W_DELAY = 0.7
E_R, E_DMG, E_DMG_K, E_DRAIN, E_MANA, E_CD = 600.0, 120, 1.2, 0.5, 110, 18
E_HEAL, E_HEAL_K = E_DMG, E_DMG_K                     # dragonform.jass() fills @E_HEAL@ / @E_HEAL_K@ with these
R_RANGE, R_AREA, R_N, R_EVERY, R_R, R_DMG, R_DMG_K, R_MANA, R_CD = 900.0, 300.0, 8, 0.4, 200.0, 120, 0.8, 150, 25

RENAMES = [('Attack Slam', 'Cinematic Attack Slam'), ('Spell Slam 1', 'Cinematic Spell Slam 1')]


def _n(x):
    return ('%.2f' % x).rstrip('0').rstrip('.')


def _k(x):
    return _n(x) + ' x strength'


BTN_TIP = (
    'Deathwing tears off his mortal guise for |cffffcc00%d|r seconds: the |cff9070ffBlack Dragon|r, with '
    '|cffffcc00+%d|r hit points, |cffffcc00+%d|r armor and claws that cleave %d%% of every blow around their target.|n'
    'As a dragon he has his own skills - |cffffcc00Shadowflame Breath|r (Q), |cffffcc00Earth Shatter|r (W), '
    '|cffffcc00Blood of the Old Gods|r (E), |cffffcc00Cataclysm|r (R) - and can |cffffcc00Take Flight|r (F): in the '
    'air he flies over everything, out of reach of melee, faster, breathing fire at range %d, but with no skills. '
    'When the time is up he lands and takes his mortal guise again; his own skills, the Blood Covenant and the Sin '
    'Codex wait for him (the sin bound to him stays at his side).|n|n'
    '|cffffcc00The Aspect of Death only|r (won the trial of Alexstrasza). Cooldown: %d seconds.'
    % (DURATION, HP, ARMOR, CLEAVE_PCT * 100, FLY_RANGE, COOLDOWN))
FLY_TIP = ('Deathwing takes to the sky: he flies over cliffs, water and trees, melee attackers cannot reach him, he '
           'moves faster (%d instead of %d) and breathes fire at range %d. He cannot use his dragon skills until he '
           'lands.' % (FLY_SPEED, SPEED, FLY_RANGE))
LAND_TIP = 'Deathwing lands: his claws and his dragon skills are his again.'
Q_TIP = ('A cone of black and violet flame, %d long: every enemy in it takes |cffffcc00%d + %s|r magic damage.|n|n'
         'Cooldown: %d seconds.' % (Q_RANGE, Q_DMG, _k(Q_DMG_K), Q_CD))
W_TIP = ('He crashes down on the earth: enemies within %d take |cffffcc00%d + %s|r damage, are stunned for 1 second '
         '(heroes 0.5) and the ones on the ground are thrown %d away.|n|nCooldown: %d seconds.'
         % (W_R, W_DMG, _k(W_DMG_K), W_PUSH, W_CD))
E_TIP = ('The blood of the Old Gods boils in his veins: every enemy within %d takes |cffffcc00%d + %s|r magic damage, '
         'and Deathwing heals |cffffcc00%d%%|r of all the damage dealt.|n|nCooldown: %d seconds.'
         % (E_R, E_DMG, _k(E_DMG_K), E_DRAIN * 100, E_CD))
R_TIP = ('%d molten rocks fall on the target area, one every %s second: each crushes every enemy within %d of where it '
         'lands for |cffffcc00%d + %s|r damage.|n|nCooldown: %d seconds.'
         % (R_N, _n(R_EVERY), R_R, R_DMG, _k(R_DMG_K), R_CD))


def _btn(name):
    return P + name + '.blp'


NEW_ABILITIES = [
    (BTN, 'ANcl', 'Black Dragon', 1, {
        'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': BTN_ORDER, 'aani': 'spell',
        'aart': ICON_DRAGON, 'abpx': 0, 'abpy': 2, 'ahky': 'G', 'atp1': 'Black Dragon [|cffffcc00G|r]',
        'aub1': BTN_TIP, 'amcs': MANA, 'acdn': COOLDOWN}),
    (MORPH, 'ANrg', 'Black Dragon (morph)', 1, {
        'Eme1': HERO, 'Emeu': DRAGON, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0, 'adur': 0.5, 'ahdu': 0.0,
        'acdn': 0.0, 'amcs': 0, 'aart': ICON_DRAGON, 'abpx': 0, 'abpy': -11, 'aubx': 0, 'auby': -11,
        'atp1': 'Black Dragon'}),
    (FLY, 'Amrf', 'Take Flight', 1, {
        'Eme1': DRAGON, 'Emeu': FLYER, 'acas': 0.0, 'acdn': 0.0, 'amcs': 0, 'achd': 0,
        'aart': _btn('BTNBlackDragon'), 'auar': ICON_DRAGON, 'abpx': 1, 'abpy': 1, 'aubx': 1, 'auby': 1,
        'ahky': 'F', 'auhk': 'F', 'atp1': 'Take Flight [|cffffcc00F|r]', 'aub1': FLY_TIP,
        'aut1': 'Land [|cffffcc00F|r]', 'auu1': LAND_TIP}),
    (Q, 'ANcl', 'Shadowflame Breath', 1, {
        'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[Q], 'aran': Q_RANGE,
        'aani': 'spell', 'aart': _btn('BTNBreathOfFire'), 'abpx': 0, 'abpy': 2, 'ahky': 'Q',
        'atp1': 'Shadowflame Breath [|cffffcc00Q|r]', 'aub1': Q_TIP, 'amcs': Q_MANA, 'acdn': float(Q_CD)}),
    (W, 'ANcl', 'Earth Shatter', 1, {
        'Ncl1': 1.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[W], 'aani': 'spell,slam',
        'aart': _btn('BTNEarthquake'), 'abpx': 1, 'abpy': 2, 'ahky': 'W', 'atp1': 'Earth Shatter [|cffffcc00W|r]',
        'aub1': W_TIP, 'amcs': W_MANA, 'acdn': float(W_CD)}),
    (E, 'ANcl', 'Blood of the Old Gods', 1, {
        'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[E], 'aani': 'spell',
        'aart': _btn('BTNLifeDrain'), 'abpx': 2, 'abpy': 2, 'ahky': 'E',
        'atp1': 'Blood of the Old Gods [|cffffcc00E|r]', 'aub1': E_TIP, 'amcs': E_MANA, 'acdn': float(E_CD)}),
    (R, 'ANcl', 'Cataclysm', 1, {
        'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[R], 'aran': R_RANGE,
        'aare': R_AREA, 'aani': 'spell', 'aart': _btn('BTNVolcano'), 'abpx': 3, 'abpy': 2, 'ahky': 'R',
        'atp1': 'Cataclysm [|cffffcc00R|r]', 'aub1': R_TIP, 'amcs': R_MANA, 'acdn': float(R_CD)}),
    (BREATH, 'ANbf', 'Shadowflame Breath (wave)', 1, {
        'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs3': Q_RANGE, 'Ucs4': 300.0, 'Nbf5': 0.0, 'aare': 150.0, 'aran': 99999.0,
        'amcs': 0, 'acdn': 0.0, 'adur': 0.01, 'ahdu': 0.01}),
    # the ground dragon's claws (a unit-type ability of H0DX)
    (CLEAVE, 'ACce', 'Claws of the Destroyer', 1, {
        'nca1': CLEAVE_PCT, 'aare': CLEAVE_R, 'abpx': 2, 'abpy': 1, 'aart': _btn('BTNCleavingAttack'),
        'atp1': 'Claws of the Destroyer',
        'aub1': 'Each blow cleaves %d%% of its damage to the enemies near the target.' % (CLEAVE_PCT * 100)}),
]


def w3a_entries():
    from lichking import ability_entries
    return ability_entries([], NEW_ABILITIES)


def _adopt(name):
    """dragonform's function `name`, reading this module's globals"""
    f = getattr(dragonform, name)
    g = types.FunctionType(f.__code__, globals(), name, f.__defaults__, f.__closure__)
    g.__kwdefaults__ = f.__kwdefaults__
    g.__doc__ = f.__doc__
    globals()[name] = g


for _name in ('load', 'icon', 'jass'):
    _adopt(_name)


def units(h12, stats, uhab=''):
    """the two dragon forms; stats = his own form's attribute fields (heroes13), the same in every form; uhab = his
    hero skills (heroes13): every form lists them, so what he learned goes with him (hidden while he is a dragon)"""
    own = bool((h12 or {}).get(MODEL))
    mdl = MODEL[:-4] + '.mdl' if own else FALLBACK_MODEL
    ic = icon(h12, 'Dragon')
    full, med, small, fmed, fsmall = SPLASH
    blurb = ('Deathwing in his true shape, the Black Dragon: cleaving claws and his own skills on the ground; in the '
             'air he flies over everything and breathes fire, with no skills.')
    common = [
        ('unam', 3, 'Black Dragon'), ('upro', 3, 'Deathwing'), ('utip', 3, 'Deathwing, the Black Dragon'),
        ('utub', 3, blurb), ('ides', 3, blurb),
        ('umdl', 3, mdl), ('usca', 1, SCALE if own else 1.4), ('ussc', 1, 2.5), ('uico', 3, ic), ('ussi', 3, ic),
        ('usnd', 3, 'AzureDragon'), ('uhab', 3, uhab), ('ufoo', 0, 5), ('urac', 3, 'undead'),
        ('ubpx', 0, 0), ('ubpy', 0, 0),
        ('uhpm', 0, 100 + HP), ('udef', 0, ARMOR),
        ('ua1t', 3, 'hero'), ('ua1z', 0, 900),
        ('ua1p', 3, 'ground,structure,debris,air,enemy'), ('ua1g', 3, 'ground,structure,debris,air,item,ward'),
        ('ucpt', 2, 0.3), ('ucbs', 2, 0.5), ('uimz', 2, 60.0),
        ('ushw', 1, 320.0), ('ushh', 1, 320.0), ('ushx', 1, 160.0), ('ushy', 1, 160.0),
        ('uept', 0, 2), ('uerd', 1, 100.0), ('umxp', 1, 25.0), ('umxr', 1, 20.0),
    ] + list(stats)
    ground = common + [
        ('uabi', 3, 'AInv,' + CLEAVE),
        ('ua1w', 3, 'normal'), ('ua1m', 3, ''),
        ('ua1b', 0, DMG_BASE - DMG_DICE), ('ua1d', 0, DMG_DICE), ('ua1s', 0, DMG_SIDES), ('ua1c', 2, ATK_CD),
        ('ua1r', 0, RANGE), ('uacq', 2, 500.0),
        ('umvt', 3, 'foot'), ('umvs', 0, SPEED), ('uani', 3, ''), ('ushu', 3, 'Shadow'),
        ('uwal', 1, round(270.0 * SCALE, 1)), ('urun', 1, round(270.0 * SCALE, 1)),
        ('udp1', 2, 0.6), ('ubs1', 2, 0.6)]
    air = [m for m in common if m[0] not in ('unam', 'utip')] + [
        ('unam', 3, 'Black Dragon (flying)'), ('utip', 3, 'Deathwing, the Black Dragon (flying)'),
        ('uabi', 3, 'AInv'),
        ('ua1w', 3, 'msplash'), ('ua1m', 3, MISSILE),
        ('ua1b', 0, DMG_BASE - 10 - DMG_DICE), ('ua1d', 0, DMG_DICE), ('ua1s', 0, DMG_SIDES), ('ua1c', 2, 1.6),
        ('ua1r', 0, FLY_RANGE), ('uacq', 2, float(FLY_RANGE + 150)),
        ('ua1f', 0, full), ('ua1h', 0, med), ('ua1q', 0, small), ('uhd1', 2, fmed), ('uqd1', 2, fsmall),
        ('umvt', 3, 'fly'), ('umvh', 2, FLY_HEIGHT), ('umvs', 0, FLY_SPEED), ('uani', 3, 'alternate'),
        ('ushu', 3, 'ShadowFlyer'), ('udp1', 2, 0.45), ('ubs1', 2, 0.45), ('ulpx', 2, 60.0), ('ulpz', 2, 0.0)]
    return [('Hpal', DRAGON, ground), ('Hpal', FLYER, air)]


GLOBALS_TEXT = re.sub(r'\bDF_', 'BD_', dragonform.GLOBALS).replace("Alexstrasza's Dragon Form (dragonform.py)",
                                                                   "Deathwing's Black Dragon (blackdragon.py)")

_GRACE_HEAD = "//---------------------------------------------------------------- Lifebinder's Grace (E)"
_RAIN_HEAD = '//---------------------------------------------------------------- Dragonfire Rain (R)'
_DRAIN = '''//---------------------------------------------------------------- Blood of the Old Gods (E): a drain around him
function DF_Grace takes unit c returns nothing
    local group g = CreateGroup()
    local player p = GetOwningPlayer(c)
    local real dmg = @E_HEAL@ + @E_HEAL_K@ * DF_Int(c)
    local real got = 0.0
    local real before
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), @E_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DF_Foe(u, p) then
            set before = GetWidgetLife(u)
            call DF_Hit(c, u, dmg)
            set got = got + RMaxBJ(0.0, before - RMaxBJ(0.0, GetWidgetLife(u)))
            call DestroyEffect(AddSpecialEffectTarget("@GRACEFX@", u, "chest"))
        endif
    endloop
    call DestroyGroup(g)
    if got > 0.0 and GetWidgetLife(c) > 0.405 then
        call SetWidgetLife(c, GetWidgetLife(c) + @E_DRAIN@ * got)
        call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", c, "origin"))
    endif
    set g = null
    set p = null
endfunction

'''


_BD_ONLY = [
    # Devour Sin (heroes13.py) ends before he takes the dragon form: its life, armor and damage stay with his own form
    ("function DF_Begin takes unit h returns nothing\n    local timer t = CreateTimer()\n",
     "function DF_Begin takes unit h returns nothing\n    local timer t = CreateTimer()\n    call AX_Unglut(h)\n"),
    # 2026-12-16: the pact of blood on his maximum life (heroes13 NX_PactKeep) is lifted while he changes shape and is
    # off in the dragon form (the morphs would not keep a changed maximum); it is on again the moment he is himself
    ("    call DF_SetState(h, 1)\n    call SaveReal(DF_HT, GetHandleId(h), 1, @DUR@)\n",
     "    call DF_SetState(h, 1)\n    call AX_PactKeep(h)\n    call SaveReal(DF_HT, GetHandleId(h), 1, @DUR@)\n"),
    ("function DF_Leave takes unit h returns nothing\n    call DF_SetState(h, 0)\n",
     "function DF_Leave takes unit h returns nothing\n    call DF_SetState(h, 0)\n    call AX_PactKeep(h)\n"),
    # his Blood Covenant is a spell book of his own form too: made anew with the codex when he is himself again
    ("    call UnitAddAbility(h, '@CODEX@')\n    call DF_Sync(h)\n",
     "    call UnitAddAbility(h, '@CODEX@')\n    call AX_Rebook(h)\n    call DF_Sync(h)\n"),
    # his hero skills go with him through every morph (all forms list them): a skill the morph made anew, or one he
    # learned as a dragon, is hidden again on the next tick
    ("    elseif hide and GetUnitAbilityLevel(h, a) > 0 and not LoadBoolean(DF_HT, k, key) then\n",
     "    elseif hide and GetUnitAbilityLevel(h, a) > 0 and (not LoadBoolean(DF_HT, k, key) or BlzGetUnitAbility(h, a) != LoadAbilityHandle(DF_HT, k, key + 10)) then\n"),
    ("            call DF_ShowSkills(h, id == '@DRAGON@')\n",
     "            call DF_ShowSkills(h, id == '@DRAGON@')\n            call DF_HideSouls(h, true)\n"),
]


def _template():
    """dragonform.JASS for the Black Dragon (still with DF_ / AX_ names, renamed by dragon_jass)"""
    s = dragonform.JASS
    for old, new in _BD_ONLY:
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    a, b = s.index(_GRACE_HEAD), s.index(_RAIN_HEAD)
    assert a < b
    s = s[:a] + _DRAIN.replace('@E_DRAIN@', '%.2f' % E_DRAIN) + s[b:]
    head = s.index('//===', 0)
    end = s.index('//===', s.index('\n', head) + 1)
    end = s.index('\n', end) + 1
    s = s[:head] + ('//===========================================================================\n'
                    "//  Deathwing's Black Dragon (blackdragon.py): dragonform.py's Dragon Form, DF_ -> BD_, AX_ -> NX_\n"
                    '//===========================================================================\n') + s[end:]
    return s


JASS = _template()
E_AI = ('(DF_Count(h, GetUnitX(h), GetUnitY(h), %.1f) >= 3 or (GetWidgetLife(h) < 0.7 * '
        'GetUnitState(h, UNIT_STATE_MAX_LIFE) and DF_Count(h, GetUnitX(h), GetUnitY(h), %.1f) >= 1))' % (E_R, E_R))
_fx = dragonform._fx
FXS = {
    '@HEALFX@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
    '@BURNFX@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    '@BUFFETFX@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoDeath.mdl'),
    '@GRACEFX@': _fx('Abilities', 'Spells', 'Other', 'Drain', 'DrainCaster.mdl'),
    '@RAINFX@': _fx('Abilities', 'Spells', 'Other', 'Volcano', 'VolcanoMissile.mdl'),
    '@MORPHFX@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
    '@CASTFX@': _fx('Abilities', 'Spells', 'Undead', 'UnholyFrenzy', 'UnholyFrenzyTarget.mdl'),
    '@WONFX@': _fx('Abilities', 'Spells', 'Undead', 'UnholyAura', 'UnholyAura.mdl'),
}
MSG = {
    'OPEN': '|cff9070ffBlack Dragon|r: the Aspect of Death can take his true shape - open the |cffffcc00Sin Codex|r '
            '(O) and press |cffffcc00G|r.',
    'WARN': '|cff9070ffBlack Dragon|r: Deathwing takes his mortal guise again in %d seconds.' % WARN_AT,
    'BACK': '|cff9070ffBlack Dragon|r is over: Deathwing takes his mortal guise again.',
    'FAIL': '|cff9070ffBlack Dragon|r could not take hold - Deathwing can try again.',
    'NOTYET': "Deathwing is not the Aspect of Death yet - use 'Deathwing: be Aspect of Death now' first.",
}
_dragon_jass = jass


def dragon_jass(codex):
    """the BD_ JASS (after heroes13's NX_ code, the trial's DW_ code and Alexstrasza's DF_ code)"""
    s = _dragon_jass(codex)
    s = re.sub(r'\bDF_', 'BD_', s)
    s = re.sub(r'\bAX_', 'NX_', s).replace('NX_Queen', 'NX_Aspect')
    # the comments of dragonform's code speak of her
    out = []
    for ln in s.split('\n'):
        if ln.lstrip().startswith('//'):
            ln = (ln.replace('Alexstrasza', 'Deathwing').replace('Queen of Dragons', 'Aspect of Death')
                  .replace('Soul Codex', 'Sin Codex').replace('elven form', 'mortal guise'))
        out.append(ln)
    s = '\n'.join(out)
    bad = [ln for ln in s.splitlines() if re.search(r'\b(DF|AX)_', ln) or 'Alexstrasza' in ln]
    assert not bad, bad[:5]
    return s


INIT = '    call BD_Init()\n'
