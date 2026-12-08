"""Tyrande Whisperwind (H0TY), reworked 2026-12-08 (user: 'rewrite her kit close to WoW lore, as strong as the recent
custom heroes, with a trial from Queen Azshara - a solo hero').  heroes10.py carries her (model, Hall of Legends II
button); this module holds her spells, her innate, the trial of Queen Azshara and its trophy.  No auras, no army buffs.

Innate Elune's Chosen (A1T5, creep Evasion at 0% for the icon) + Shadowmeld (Ashm, night only, as in the game):
  * Moonfire: every 3rd attack calls down moonfire, MF_DMG + MF_K x agility magic damage to the target and half of it
    to the enemies within MF_R around it.
  * Hour of Elune (night): +NIGHT_AS attack speed (A1T6), +NIGHT_MS movement speed (A1T7), her spells deal and heal
    NIGHT_SPELL more.
  * Lone Sentinel: with no allied hero within ALONE_R she deals ALONE_K more damage and takes ALONE_K less.
Spells (Q/W/E 3 levels, R 1):
  Q Lunar Flare (A1T1, Channel, point): Q_DELAY s after the cast moonlight strikes the area: Q_DMG + 1 x agility to
    every enemy within Q_R, stunned Q_STUN s (dummy thunderbolt A1T8).
  W Shadowstalk (A1T2, Wind Walk): invisible W_DUR s, faster; while hidden she regenerates W_REGEN of her life per
    second; the attack out of stealth deals W_AMBUSH (+ 1 x agility from SS, the AOwk backstab rule).
  E Light of Elune (A1T3, Channel, no target): heals her E_HEAL + 1.5 x agility.  Below AUTO_HP life it casts itself
    when ready (an order to cast).
  R Starfall (A1T4, Channel, no target, not channelled): for R_TIME s stars fall around her wherever she goes, every
    0.5 s R_DMG + R_K x agility to every enemy within R_R.
Level 10 - the trial of Queen Azshara: a warning, then Azshara (n1TA, the Highborne model) appears in front of her.
Only Tyrande can hurt the queen (a computer player: any of its units).  Eruption of the Well every ERUPT_EVERY s on
Tyrande's spot, Tides of Eternity every TIDE_EVERY s, naga at 50%, Sacrificial Divinity at 25%.  If Tyrande dies or
runs more than FAR_R away for FAR_TIME s, Azshara withdraws and comes back REST s later.  Win: Tyrande, the Night
Warrior - the Hour of Elune all day, Moonfire every 2nd attack, Starfall wider and stronger, and Azshara's Font of
Power (I1T1).
"""
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0TY', 'h0I0'
Q, W, E, R = 'A1T1', 'A1T2', 'A1T3', 'A1T4'
INNATE, NIGHT_ASA, NIGHT_MSA, STUN, SIGHT = 'A1T5', 'A1T6', 'A1T7', 'A1T8', 'A1T9'
FONT_AGI, FONT_HP, FONT_ARM, FONT_AS, FONT_LS, FONT_MS = 'A1TA', 'A1TB', 'A1TC', 'A1TD', 'A1TE', 'A1TF'
BOSS, FONT = 'n1TA', 'I1T1'
MYRMIDON, SIREN = 'nmyr', 'nnsw'

# ---- numbers
MF_EVERY, MF_EVERY_NW, MF_DMG, MF_K, MF_R = 3, 2, 80.0, 1.0, 250.0
NIGHT_AS, NIGHT_MS, NIGHT_SPELL = 0.25, 30, 0.20        # +30 speed = about 10% of her 300
ALONE_R, ALONE_K = 900.0, 0.20
Q_DMG, Q_R, Q_RANGE, Q_DELAY, Q_STUN, Q_CD, Q_MANA = (300, 450, 600), 300.0, 900.0, 0.5, (1.25, 1.5, 1.75), 8, (90, 100, 110)
Q_K = 1.5
W_DUR, W_SPEED, W_AMBUSH, W_REGEN, W_CD, W_MANA = 10.0, (0.20, 0.30, 0.40), (150, 275, 400), (0.03, 0.04, 0.05), (16, 14, 12), 75
E_HEAL, E_K, E_CD, E_MANA, AUTO_HP = (250, 400, 550), 2.0, 10, (60, 75, 90), 0.30
E_BURST, E_BURST_R = 0.5, 350.0                         # half the heal as damage to the enemies around her
R_TIME, R_DMG, R_K, R_R, R_R_NW, R_NW, R_CD, R_MANA = 10.0, 90.0, 0.4, 700.0, 850.0, 1.5, 90, 200
WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD, BOSS_RANGE = 9000, 8, (80, 100), 1.8, 600
ERUPT_EVERY, ERUPT_DELAY, ERUPT_DMG, ERUPT_R, ERUPT_FREEZE = 9, 2.0, 300.0, 300.0, 1.5
TIDE_EVERY, TIDE_ORBS, TIDE_DMG, TIDE_R, TIDE_PUSH = 15, 8, 150.0, 150.0, 250.0
SEAL_R, SEAL_TIME, SEAL_DPS = 800.0, 5, 100.0
# Azshara's Font of Power: one item worth Anya's three trophies together (user 2026-12-08)
FONT_STATS = (50, 1500, 15)                              # agility, life, armor
FONT_ASK, FONT_LSK, FONT_MSK, FONT_SPELL = 0.50, 0.20, 80, 0.25   # attack speed, life steal, speed, her spells
STUNS = [(Q_STUN[0], Q_STUN[0]), (Q_STUN[1], Q_STUN[1]), (Q_STUN[2], Q_STUN[2]), (ERUPT_FREEZE, ERUPT_FREEZE)]

STATS = [('ustr', 0, 20), ('uagi', 0, 26), ('uint', 0, 18), ('ustp', 2, 2.2), ('uagp', 2, 3.0), ('uinp', 2, 2.0),
         ('upra', 3, 'AGI'), ('ua1b', 0, 6), ('udef', 0, 2)]
NAME, PROPER, NW_NAME, NW_PROPER = 'High Priestess of Elune', 'Tyrande Whisperwind', 'Night Warrior', 'Tyrande, the Night Warrior'
BLURB = ('Tyrande Whisperwind, High Priestess of Elune: a lone sentinel of the night who calls down moonfire, walks '
         'unseen and heals by the light of the moon.|n|nInnate: Elune' + "'" + 's Chosen.|nLevel 10: the trial of Queen '
         'Azshara.')

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
AGI_LINE = '|n|n|cff99ccffGrows with Agility.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """her four learnable spells: (id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'ANcl', 0, 'Q', 'Lunar Flare', P + 'BTNMoonStone.blp', 3, list(Q_MANA), [Q_CD] * 3,
         ['Calls the light of the moon down on the target area: %.1f seconds later every enemy within %d takes %d '
          'damage plus %.1f times her agility and is stunned for %.2g seconds.' % (Q_DELAY, Q_R, Q_DMG[i], Q_K, Q_STUN[i])
          + AGI_LINE + CD % Q_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'flamestrike', 'aare': Q_R,
          'aran': Q_RANGE, 'aani': 'spell'}),
        (W, 'AOwk', 1, 'W', 'Shadowstalk', P + 'BTNAmbush.blp', 3, [W_MANA] * 3, list(W_CD),
         ['She fades into the shadows for %d seconds and moves %d%% faster. While hidden she regains %d%% of her life '
          'every second. Her first attack out of the shadows deals %d bonus damage plus her agility and calls down Moonfire at once.'
          % (W_DUR, W_SPEED[i] * 100, W_REGEN[i] * 100, W_AMBUSH[i]) + CD % W_CD[i] for i in range(3)],
         {'Owk1': 0.6, 'Owk2': list(W_SPEED), 'Owk3': [float(x) for x in W_AMBUSH], 'Owk4': 1, 'adur': W_DUR,
          'ahdu': W_DUR}),
        (E, 'ANcl', 2, 'E', 'Light of Elune', P + 'BTNElunesBlessing.blp', 3, list(E_MANA), [E_CD] * 3,
         ['Elune' + "'" + 's light heals her for %d plus %.1f times her agility and burns the enemies within %d for '
          'half of it. Below %d%% life she calls it by herself when it is ready.'
          % (E_HEAL[i], E_K, E_BURST_R, AUTO_HP * 100) + AGI_LINE + CD % E_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'rejuvination', 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Starfall', P + 'BTNStarfall.blp', 1, [R_MANA], [R_CD],
         ['For %d seconds stars fall around her wherever she goes: every half second %d damage plus %.2g times her '
          'agility to every enemy within %d. She does not need to stand still. As the Night Warrior: within %d and '
          '%d%% stronger.' % (R_TIME, R_DMG, R_K, R_R, R_R_NW, (R_NW - 1) * 100) + AGI_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'starfall', 'aani': 'spell'}),
    ]


INNATE_TIP = ('Moonfire: every %d attacks she calls down moonfire on her target, %d damage plus %.1f times her agility, '
              'and half of it to the enemies within %d (every %d attacks as the Night Warrior; the first attack out of '
              'Shadowstalk always does).|n'
              'Hour of Elune: at night she attacks %d%% faster, runs %d faster and her spells deal and heal %d%% more. '
              'Shadowmeld hides her at night.|n'
              'Lone Sentinel: with no allied hero within %d she deals %d%% more damage and takes %d%% less.|n'
              'Level 10: the trial of Queen Azshara.'
              % (MF_EVERY, MF_DMG, MF_K, MF_R, MF_EVERY_NW, NIGHT_AS * 100, NIGHT_MS, NIGHT_SPELL * 100, ALONE_R,
                 ALONE_K * 100, ALONE_K * 100))

# (id, base, name, levels, {field: [per level] or value})
NEW_ABILITIES = [
    (INNATE, 'ACev', "Elune's Chosen", 1, {
        'Eev1': [0.0], 'aart': PP + 'PASBTNElunesBlessing.blp', 'abpx': 1, 'abpy': 1, 'atp1': ["Elune's Chosen"],
        'aub1': [INNATE_TIP]}),
    (NIGHT_ASA, 'AIsx', 'Hour of Elune (attack speed)', 1, {'Isx1': [NIGHT_AS]}),
    (NIGHT_MSA, 'AIms', 'Hour of Elune (speed)', 1, {'Imvb': [NIGHT_MS]}),
    (STUN, 'AHtb', 'Tyrande (stun)', len(STUNS), {
        'Htb1': [0.0] * len(STUNS), 'adur': [s[0] for s in STUNS], 'ahdu': [s[1] for s in STUNS],
        'aran': [99999.0] * len(STUNS), 'amcs': [0] * len(STUNS), 'acdn': [0.0] * len(STUNS), 'amat': '',
        'amsp': 5000, 'atar': [UNIT_TARGET] * len(STUNS)}),
    (SIGHT, 'Atru', 'Queen Azshara (true sight)', 1, {'aare': [900.0]}),
    (FONT_AGI, 'AIa1', "Azshara's Font of Power (agility)", 1, {'Iagi': [FONT_STATS[0]], 'Istr': [0], 'Iint': [0]}),
    (FONT_HP, 'AIlf', "Azshara's Font of Power (life)", 1, {'Ilif': [FONT_STATS[1]]}),
    (FONT_ARM, 'AId1', "Azshara's Font of Power (armor)", 1, {'Idef': [FONT_STATS[2]]}),
    (FONT_AS, 'AIsx', "Azshara's Font of Power (attack speed)", 1, {'Isx1': [FONT_ASK]}),
    (FONT_LS, 'AIva', "Azshara's Font of Power (life steal)", 1, {'Ivam': [FONT_LSK]}),
    (FONT_MS, 'AIms', "Azshara's Font of Power (speed)", 1, {'Imvb': [FONT_MSK]}),
]

INT_TYPES = ('channelType', 'channelFlags', 'silenceFlags', 'morphFlags', 'attackBits', 'bool', 'int')


def w3a_entries():
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        typ = 0 if m['type'] in INT_TYPES else abilities.TYPE.get(m['type'], 3)
        return (fid, typ, lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in spells():
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('alev', levels), F('aher', 1),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
              F('aart', art), F('arar', art), F('arut', tips[0].split('|n')[0])]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v[0] if isinstance(v, list) else v))
        for lv in range(1, levels + 1):
            ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
            ms.append(F('aub1', tips[lv - 1], lv))
            ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            for fid, v in fields.items():
                if leveled(fid):
                    ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            if not leveled(fid):
                ms.append(F(fid, vals[0] if isinstance(vals, list) else vals))
            else:
                vals = vals if isinstance(vals, list) else [vals] * levels
                ms += [F(fid, v, lv) for lv, v in enumerate(vals, 1)]
        out.append((base, nid, ms))
    return out


def hero_mods(model, icon):
    return [
        ('unam', 3, NAME), ('upro', 3, PROPER), ('utip', 3, 'Hire |cffffcc00Tyrande|r'), ('utub', 3, BLURB),
        ('umdl', 3, model), ('usca', 1, 1.4), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join((Q, W, E, R))), ('uabi', 3, 'AInv,Ashm,' + INNATE), ('ufoo', 0, 5),
        ('urac', 3, 'nightelf'), ('ubpx', 0, 2), ('ubpy', 0, 2)] + STATS


def units():
    import azshara
    model = azshara.MODEL_HB[:-4] + '.mdl'
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Queen Azshara'), ('utip', 3, 'Queen Azshara'),
        ('ides', 3, 'Queen of the Highborne. She comes to try Tyrande Whisperwind at level 10.'),
        ('uico', 3, azshara.ICON_HB), ('uabi', 3, SIGHT), ('upgr', 3, ''), ('urac', 3, 'other'),
        ('usnd', 3, 'Sorceress'), ('umdl', 3, model), ('usca', 1, 1.35), ('ussc', 1, 1.8),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1),
        ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'missile'), ('ua1r', 0, BOSS_RANGE), ('ua1z', 0, 900),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'WaterElementalMissile', 'WaterElementalMissile.mdl'))),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'Large'), ('umvs', 0, 300), ('ucol', 2, 32.0),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    return [('hsor', BOSS, boss)]


def w3t_entries():
    lines = ['+%d agility' % FONT_STATS[0], '+%d hit points' % FONT_STATS[1], '+%d armor' % FONT_STATS[2],
             '+%d%% attack speed' % (FONT_ASK * 100), '%d%% life steal' % (FONT_LSK * 100),
             '+%d movement speed' % FONT_MSK,
             'Carried by Tyrande: her spells deal and heal %d%% more' % (FONT_SPELL * 100)]
    body = '|n'.join(lines)
    name = "Azshara's Font of Power"
    return [('ofro', FONT, [
        ('unam', 3, '|cffc080ff%s|r' % name), ('utip', 3, '|cffc080ff%s|r' % name),
        ('utub', 3, body + '|n|cffc080ffWon from Queen Azshara by the Night Warrior.|r'), ('ides', 3, body),
        ('iabi', 3, ','.join((FONT_AGI, FONT_HP, FONT_ARM, FONT_AS, FONT_LS, FONT_MS))), ('iico', 3, P + 'BTNOrbOfFrost.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
        ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': 'Tyrande Whisperwind... the little priestess who turned the temple against her queen. I am coming for you.',
    'come': 'Kneel, child of the moon. Elune is a pale light next to the Well - and I am the Well.',
    'return': 'Did you think your queen forgets? Again, Whisperwind!',
    'erupt': 'The Well answers to me!',
    'tide': 'Drown in the tides of eternity!',
    'naga': 'The sea remembers its queen... rise, children of the deep!',
    'seal': 'Enough! Burn in the light of my divinity - your goddess cannot shield you here!',
    'withdraw': 'Run then, priestess. I shall be waiting when the stars fade.',
    'fall': 'This... is not... the end. The Well... will drink... all of you...',
    'ascend': 'Elune, Mother Moon, grant me your fury. Let the night itself be my blade!',
}

GLOBALS = '''    // ---- Tyrande (tyrande.py)
    hashtable TY_HT = null
    group TY_G = null
    group TY_Tmp = null
    boolean TY_Spell = false
    trigger TY_TrgBoss = null
    integer TY_N = 0
    integer array TY_PK
    unit array TY_PC
    real array TY_PX
    real array TY_PY
    real array TY_PT
    integer array TY_PL
    effect array TY_PF
    integer TY_KN = 0
    unit array TY_KU
    real array TY_KX
    real array TY_KY
    integer array TY_KS
    player TY_TestP = null
    integer TY_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Tyrande Whisperwind (tyrande.py): Elune's Chosen, her spells, the trial of Queen Azshara
//  hero keys (TY_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Night Warrior),
//    1 state clock, 2 Azshara, 3 far clock, 4 fight ticks, 5 lines said (bits), 6 seal seconds left, 7/8 seal x/y,
//    9 seal effect, 20 Moonfire count, 21 alone, 22 Starfall time, 23 Starfall effect, 24 night bonus given,
//    25 auto-heal wait, 26/27 Night Warrior effects, 29 Shadowstalk ambush window (Moonfire)
//  Azshara keys: 50 Tyrande
//  pending list (TY_P*): kind 1 Lunar Flare, 2 Eruption of the Well, 3 tide orb
//===========================================================================
function TY_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function TY_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function TY_NW takes unit h returns boolean
    return LoadInteger(TY_HT, GetHandleId(h), 0) == 5
endfunction

function TY_Night takes unit h returns boolean
    local real t = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    return TY_NW(h) or t < 6.0 or t >= 18.0
endfunction

// spell damage / heal multiplier: Hour of Elune
function TY_SpellK takes unit h returns real
    local real k = 1.0
    if TY_Night(h) then
        set k = k + @NIGHT_SPELL@
    endif
    if UnitHasItemOfTypeBJ(h, '@FONT@') then
        set k = k * (1.0 + @FONT_SPELL@)
    endif
    return k
endfunction

function TY_Agi takes unit h returns real
    return I2R(GetHeroAgi(h, true))
endfunction

function TY_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function TY_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function TY_SayA takes unit u, string s returns nothing
    call Msg("|cffc080ffQueen Azshara:|r \"" + s + "\"")
    call TY_Float(u, s, 192, 128, 255)
endfunction

function TY_SayT takes unit u, string s returns nothing
    call Msg("|cff9fd8ffTyrande:|r \"" + s + "\"")
    call TY_Float(u, s, 159, 216, 255)
endfunction

function TY_Stun takes unit c, unit u, integer lv returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, '@STUN@')
    call SetUnitAbilityLevel(d, '@STUN@', lv)
    call IssueTargetOrder(d, "thunderbolt", u)
    set d = null
endfunction

function TY_Hit takes unit c, unit u, real d returns nothing
    set TY_Spell = true
    call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set TY_Spell = false
endfunction

// d to every foe of c within r of (x, y), stun level st (0 none), push (0 none); returns the number hit
function TY_Area takes unit c, real x, real y, real r, real d, integer st, real push returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    local real a
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if TY_Foe(u, GetOwningPlayer(c)) then
            call TY_Hit(c, u, d)
            set n = n + 1
            if st > 0 and GetWidgetLife(u) > 0.405 then
                call TY_Stun(c, u, st)
            endif
            if push > 0.0 and GetWidgetLife(u) > 0.405 and TY_KN < 60 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                set a = Atan2(GetUnitY(u) - y, GetUnitX(u) - x)
                set TY_KU[TY_KN] = u
                set TY_KX[TY_KN] = push / 8.0 * Cos(a)
                set TY_KY[TY_KN] = push / 8.0 * Sin(a)
                set TY_KS[TY_KN] = 8
                set TY_KN = TY_KN + 1
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

function TY_Add takes integer kind, unit c, real x, real y, real t, integer lv, effect f returns nothing
    if TY_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set TY_PK[TY_N] = kind
    set TY_PC[TY_N] = c
    set TY_PX[TY_N] = x
    set TY_PY[TY_N] = y
    set TY_PT[TY_N] = t
    set TY_PL[TY_N] = lv
    set TY_PF[TY_N] = f
    set TY_N = TY_N + 1
endfunction

function TY_Land takes integer i returns nothing
    local unit c = TY_PC[i]
    local real x = TY_PX[i]
    local real y = TY_PY[i]
    local integer lv = TY_PL[i]
    call DestroyEffect(TY_PF[i])
    if GetUnitTypeId(c) == 0 then
        // the caster is gone (Azshara withdrew, a removed unit): no damage
        set c = null
        return
    endif
    if TY_PK[i] == 1 then
        call TY_Fx("@STARFX@", x, y, 2.2, 180, 200, 255)
        call TY_Fx("@CLAP@", x, y, 1.1, 150, 190, 255)
        call TY_Area(c, x, y, @Q_R@, (@Q0@ + @Q1@ * lv + @Q_K@ * TY_Agi(c)) * TY_SpellK(c), lv, 0.0)
    elseif TY_PK[i] == 2 then
        call TY_Fx("@ERUPT@", x, y, 1.3, 255, 255, 255)
        call TY_Fx("@RING@", x, y, 1.5, 255, 255, 255)
        call TY_Area(c, x, y, @ERUPT_R@, @ERUPT_DMG@, 4, 0.0)
    else
        call TY_Fx("@WBURST@", x, y, 1.2, 255, 255, 255)
        call TY_Area(c, x, y, @TIDE_R@, @TIDE_DMG@, 0, @TIDE_PUSH@)
    endif
    set c = null
endfunction

// 0.05 s: the pending strikes and the knockbacks
function TY_Fast takes nothing returns nothing
    local integer i = 0
    local real x
    local real y
    loop
        exitwhen i >= TY_N
        set TY_PT[i] = TY_PT[i] - 0.05
        if TY_PT[i] <= 0.0 then
            call TY_Land(i)
            set TY_N = TY_N - 1
            set TY_PK[i] = TY_PK[TY_N]
            set TY_PC[i] = TY_PC[TY_N]
            set TY_PX[i] = TY_PX[TY_N]
            set TY_PY[i] = TY_PY[TY_N]
            set TY_PT[i] = TY_PT[TY_N]
            set TY_PL[i] = TY_PL[TY_N]
            set TY_PF[i] = TY_PF[TY_N]
            set TY_PC[TY_N] = null
            set TY_PF[TY_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= TY_KN
        set x = GetUnitX(TY_KU[i]) + TY_KX[i]
        set y = GetUnitY(TY_KU[i]) + TY_KY[i]
        set TY_KS[i] = TY_KS[i] - 1
        if GetWidgetLife(TY_KU[i]) > 0.405 and not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call SetUnitX(TY_KU[i], x)
            call SetUnitY(TY_KU[i], y)
        else
            set TY_KS[i] = 0
        endif
        if TY_KS[i] <= 0 then
            set TY_KN = TY_KN - 1
            set TY_KU[i] = TY_KU[TY_KN]
            set TY_KX[i] = TY_KX[TY_KN]
            set TY_KY[i] = TY_KY[TY_KN]
            set TY_KS[i] = TY_KS[TY_KN]
            set TY_KU[TY_KN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- spells
function TY_CastQ takes unit c returns nothing
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, @Q_R@ / 100.0)
    call BlzSetSpecialEffectColor(f, 150, 190, 255)
    call TY_Add(1, c, x, y, @Q_DELAY@, GetUnitAbilityLevel(c, '@Q@'), f)
    call TY_Fx("@MOONBEAM@", x, y, 1.5, 200, 220, 255)
    set f = null
endfunction

function TY_CastE takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, '@E@')
    local real h = (@E0@ + @E1@ * lv + @E_K@ * TY_Agi(c)) * TY_SpellK(c)
    call SetWidgetLife(c, GetWidgetLife(c) + h)
    call DestroyEffect(AddSpecialEffectTarget("@MOONWELL@", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("@HEALFX@", c, "origin"))
    call TY_Float(c, "+" + I2S(R2I(h)), 150, 220, 255)
    call TY_Fx("@STARFX@", GetUnitX(c), GetUnitY(c), 1.6, 160, 210, 255)
    call TY_Area(c, GetUnitX(c), GetUnitY(c), @E_BURST_R@, h * @E_BURST@, 0, 0.0)
endfunction

function TY_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    local effect f = LoadEffectHandle(TY_HT, k, 23)
    if f != null then
        call DestroyEffect(f)
    endif
    call SaveEffectHandle(TY_HT, k, 23, AddSpecialEffectTarget("@STARCASTER@", c, "origin"))
    call SaveReal(TY_HT, k, 22, @R_TIME@)
    set f = null
endfunction

function TY_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if GetUnitTypeId(c) == '@HERO@' then
        if id == '@Q@' then
            call TY_CastQ(c)
        elseif id == '@E@' then
            call TY_CastE(c)
        elseif id == '@R@' then
            call TY_CastR(c)
        endif
    endif
    set c = null
endfunction

// one Starfall wave around her (every 0.5 s)
function TY_StarWave takes unit h returns nothing
    local real r = @R_R@
    local real d = (@R_DMG@ + @R_K@ * TY_Agi(h)) * TY_SpellK(h)
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    if TY_NW(h) then
        set r = @R_R_NW@
        set d = d * @R_NW@
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if TY_Foe(u, GetOwningPlayer(h)) then
            call TY_Hit(h, u, d)
            if n < 6 then
                call DestroyEffect(AddSpecialEffectTarget("@STARFX@", u, "origin"))
            endif
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- damage
function TY_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local real m = 1.0
    local unit h
    // Azshara: only Tyrande hurts her (a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(TY_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (TY_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        set h = null
    endif
    if GetUnitTypeId(s) == '@HERO@' and IsUnitEnemy(v, GetOwningPlayer(s)) then
        if LoadBoolean(TY_HT, GetHandleId(s), 21) then
            set m = m * (1.0 + @ALONE_K@)
        endif
    endif
    if GetUnitTypeId(v) == '@HERO@' and LoadBoolean(TY_HT, GetHandleId(v), 21) then
        set m = m * (1.0 - @ALONE_K@)
    endif
    if m != 1.0 then
        call BlzSetEventDamage(GetEventDamage() * m)
    endif
    set s = null
    set v = null
endfunction

// Moonfire, after the attack has landed
function TY_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer k
    local integer n
    local integer every = @MF_EVERY@
    local real d
    local group g
    local unit u
    if GetUnitTypeId(s) == '@HERO@' and not TY_Spell and BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and IsUnitEnemy(v, GetOwningPlayer(s)) and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set k = GetHandleId(s)
        if TY_NW(s) then
            set every = @MF_EVERY_NW@
        endif
        set n = LoadInteger(TY_HT, k, 20) + 1
        // the first attack out of Shadowstalk always calls Moonfire
        if LoadReal(TY_HT, k, 29) > 0.0 and GetUnitAbilityLevel(s, 'BOwk') == 0 then
            call SaveReal(TY_HT, k, 29, 0.0)
            set n = every
        endif
        if n >= every then
            set n = 0
            set d = (@MF_DMG@ + @MF_K@ * TY_Agi(s)) * TY_SpellK(s)
            call DestroyEffect(AddSpecialEffectTarget("@MOONFIRE@", v, "origin"))
            call TY_Hit(s, v, d)
            set g = CreateGroup()
            call GroupEnumUnitsInRange(g, GetUnitX(v), GetUnitY(v), @MF_R@, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if u != v and TY_Foe(u, GetOwningPlayer(s)) then
                    call TY_Hit(s, u, d * 0.5)
                endif
            endloop
            call DestroyGroup(g)
            set g = null
        endif
        call SaveInteger(TY_HT, k, 20, n)
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- the trial of Queen Azshara
function TY_Spot takes unit h, real d returns location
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

function TY_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = TY_Spot(h, 450.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(TY_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(TY_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(TY_HT, k, 0, 2)
    call SaveUnitHandle(TY_HT, k, 2, e)
    call SaveReal(TY_HT, k, 3, 0.0)
    call SaveInteger(TY_HT, k, 4, 0)
    call SaveInteger(TY_HT, k, 5, 0)
    call SaveInteger(TY_HT, k, 6, 0)
    call TY_Fx("@ARRIVE@", GetUnitX(e), GetUnitY(e), 1.3, 192, 128, 255)
    call TY_Fx("@WSPAWN@", GetUnitX(e), GetUnitY(e), 1.5, 255, 255, 255)
    call PingMinimap(GetUnitX(e), GetUnitY(e), 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cffc080ffQueen Azshara|r comes to try " + GetPlayerName(GetOwningPlayer(h)) + "'s Tyrande Whisperwind. Only Tyrande can wound her.")
    if again then
        call TY_SayA(e, "@L_RETURN@")
    else
        call TY_SayA(e, "@L_COME@")
    endif
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function TY_SealOff takes integer k returns nothing
    local effect f = LoadEffectHandle(TY_HT, k, 9)
    if f != null then
        call DestroyEffect(f)
        call RemoveSavedHandle(TY_HT, k, 9)
    endif
    call SaveInteger(TY_HT, k, 6, 0)
    set f = null
endfunction

function TY_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(TY_HT, k, 2)
    call TY_SealOff(k)
    if e != null and GetUnitTypeId(e) != 0 then
        call TY_SayA(e, "@L_WITHDRAW@")
        call TY_Fx("@ARRIVE@", GetUnitX(e), GetUnitY(e), 1.3, 192, 128, 255)
        call FlushChildHashtable(TY_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(TY_HT, k, 2)
    call SaveInteger(TY_HT, k, 0, 3)
    call SaveReal(TY_HT, k, 1, @REST@)
    call Msg("|cffc080ffQueen Azshara withdraws|r (" + why + "). She returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Tyrande in @REST_I@ seconds.")
    set e = null
endfunction

function TY_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(TY_HT, k, 0, 4)
    call SaveReal(TY_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call TY_Fx("@MOONBEAM@", GetUnitX(h), GetUnitY(h), 2.5, 160, 120, 255)
    call TY_Fx("@STARFX@", GetUnitX(h), GetUnitY(h), 2.5, 160, 120, 255)
    call TY_SayT(h, "@L_ASCEND@")
endfunction

function TY_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(TY_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetHeroProperName(h, "@NW_PROPER@")
    call BlzSetUnitName(h, "@NW_NAME@")
    call SetUnitVertexColor(h, 190, 150, 255, 255)
    if LoadEffectHandle(TY_HT, k, 26) == null then
        call SaveEffectHandle(TY_HT, k, 26, AddSpecialEffectTarget("@NWFX@", h, "hand left"))
        call SaveEffectHandle(TY_HT, k, 27, AddSpecialEffectTarget("@NWFX@", h, "hand right"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    set it = CreateItem('@FONT@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffc080ffQueen Azshara is defeated!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Tyrande rises as |cffc080ffthe Night Warrior|r: the Hour of Elune all day, Moonfire every 2nd attack, a wider and stronger Starfall, and Azshara's Font of Power.")
    set it = null
endfunction

function TY_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(TY_HT, GetHandleId(e), 50)
    call TY_SayA(e, "@L_FALL@")
    call TY_Fx("@ARRIVE@", GetUnitX(e), GetUnitY(e), 1.3, 192, 128, 255)
    call FlushChildHashtable(TY_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 then
        call TY_SealOff(GetHandleId(h))
        call RemoveSavedHandle(TY_HT, GetHandleId(h), 2)
        if GetWidgetLife(h) > 0.405 then
            call TY_Ceremony(h)
        else
            call SaveInteger(TY_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

function TY_Naga takes unit e, unit h, integer id, real a returns nothing
    local real x = GetUnitX(e) + 200.0 * Cos(a)
    local real y = GetUnitY(e) + 200.0 * Sin(a)
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, a * bj_RADTODEG)
    call TY_Fx("@WSPAWN@", x, y, 1.0, 255, 255, 255)
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', 90.0)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

// one tick (0.25 s) of the fight
function TY_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(TY_HT, k, 4) + 1
    local integer said = LoadInteger(TY_HT, k, 5)
    local integer s
    local integer i
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local real r
    local effect f
    call SaveInteger(TY_HT, k, 4, t)
    // the far rule
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(TY_HT, k, 3, 0.0)
    else
        call SaveReal(TY_HT, k, 3, LoadReal(TY_HT, k, 3) + 0.25)
        if LoadReal(TY_HT, k, 3) >= @FAR_TIME@ then
            call TY_Withdraw(h, "Tyrande fled")
            set f = null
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
    // Eruption of the Well on her spot
    if ModuloInteger(s, @ERUPT_EVERY@) == 0 then
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @ERUPT_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 120, 200, 255)
        call TY_Add(2, e, GetUnitX(h), GetUnitY(h), @ERUPT_DELAY@, 0, f)
        call TY_Fx("@FROST@", GetUnitX(h), GetUnitY(h), 1.0, 255, 255, 255)
        if s == @ERUPT_EVERY@ then
            call TY_SayA(e, "@L_ERUPT@")
        endif
    endif
    // Tides of Eternity: orbs around her
    if ModuloInteger(s, @TIDE_EVERY@) == 0 then
        set i = 0
        loop
            exitwhen i >= @TIDE_ORBS@
            set a = GetRandomReal(0.0, 6.2832)
            set r = GetRandomReal(0.0, 450.0)
            set f = AddSpecialEffect("@WORB@", GetUnitX(h) + r * Cos(a), GetUnitY(h) + r * Sin(a))
            call TY_Add(3, e, GetUnitX(h) + r * Cos(a), GetUnitY(h) + r * Sin(a), 1.0 + 0.1 * i, 0, f)
            set i = i + 1
        endloop
        if s == @TIDE_EVERY@ then
            call TY_SayA(e, "@L_TIDE@")
        endif
    endif
    // half life: the naga
    if pct <= 0.5 and BlzBitAnd(said, 1) == 0 then
        set said = said + 1
        call TY_SayA(e, "@L_NAGA@")
        set a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
        call TY_Naga(e, h, '@MYRMIDON@', a + 1.2)
        call TY_Naga(e, h, '@MYRMIDON@', a - 1.2)
        call TY_Naga(e, h, '@SIREN@', a + 3.1416)
    endif
    // a quarter: Sacrificial Divinity
    if pct <= 0.25 and BlzBitAnd(said, 2) == 0 then
        set said = said + 2
        call TY_SayA(e, "@L_SEAL@")
        call SaveInteger(TY_HT, k, 6, @SEAL_TIME@)
        call SaveReal(TY_HT, k, 7, GetUnitX(e))
        call SaveReal(TY_HT, k, 8, GetUnitY(e))
        set f = AddSpecialEffect("@MARKER@", GetUnitX(e), GetUnitY(e))
        call BlzSetSpecialEffectScale(f, @SEAL_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 255, 220, 120)
        call SaveEffectHandle(TY_HT, k, 9, f)
        call TY_Fx("@HOLY@", GetUnitX(e), GetUnitY(e), 2.0, 255, 220, 120)
    endif
    call SaveInteger(TY_HT, k, 5, said)
    // the seal burns her while she stands in it
    set i = LoadInteger(TY_HT, k, 6)
    if i > 0 then
        if IsUnitInRangeXY(h, LoadReal(TY_HT, k, 7), LoadReal(TY_HT, k, 8), @SEAL_R@) then
            call DestroyEffect(AddSpecialEffectTarget("@HOLY@", h, "origin"))
            if GetWidgetLife(h) > @SEAL_DPS@ + 1.0 then
                call SetWidgetLife(h, GetWidgetLife(h) - @SEAL_DPS@)
            else
                call UnitDamageTarget(e, h, 100000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endif
        if i == 1 then
            call TY_SealOff(k)
        else
            call SaveInteger(TY_HT, k, 6, i - 1)
        endif
    endif
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Tyrande
function TY_Alone takes unit h returns boolean
    local unit u
    local boolean ok = true
    call GroupEnumUnitsInRange(TY_Tmp, GetUnitX(h), GetUnitY(h), @ALONE_R@, null)
    loop
        set u = FirstOfGroup(TY_Tmp)
        exitwhen u == null
        call GroupRemoveUnit(TY_Tmp, u)
        if u != h and IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(h)) and not IsUnitIllusion(u) then
            set ok = false
        endif
    endloop
    return ok
endfunction

function TY_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(TY_HT, k, 0)
    local integer lv
    local real t
    local unit e
    local effect f
    local boolean alive = GetWidgetLife(h) > 0.405
    // Hour of Elune
    if alive and TY_Night(h) then
        if not LoadBoolean(TY_HT, k, 24) then
            call UnitAddAbility(h, '@NIGHT_ASA@')
            call UnitAddAbility(h, '@NIGHT_MSA@')
            call SaveBoolean(TY_HT, k, 24, true)
        endif
    elseif LoadBoolean(TY_HT, k, 24) then
        call UnitRemoveAbility(h, '@NIGHT_ASA@')
        call UnitRemoveAbility(h, '@NIGHT_MSA@')
        call SaveBoolean(TY_HT, k, 24, false)
    endif
    if alive then
        call SaveBoolean(TY_HT, k, 21, TY_Alone(h))
        // Shadowstalk: regenerate while hidden
        set lv = GetUnitAbilityLevel(h, '@W@')
        if lv > 0 and GetUnitAbilityLevel(h, 'BOwk') > 0 then
            call SetWidgetLife(h, GetWidgetLife(h) + BlzGetUnitMaxHP(h) * (0.02 + 0.01 * lv) * 0.25)
            call SaveReal(TY_HT, k, 29, 1.5)
        elseif LoadReal(TY_HT, k, 29) > 0.0 then
            call SaveReal(TY_HT, k, 29, LoadReal(TY_HT, k, 29) - 0.25)
        endif
        // Starfall
        set t = LoadReal(TY_HT, k, 22)
        if t > 0.0 then
            if ModuloInteger(R2I(t * 4.0 + 0.5), 2) == 0 then
                call TY_StarWave(h)
            endif
            set t = t - 0.25
            call SaveReal(TY_HT, k, 22, t)
            if t <= 0.0 then
                set f = LoadEffectHandle(TY_HT, k, 23)
                call DestroyEffect(f)
                call RemoveSavedHandle(TY_HT, k, 23)
            endif
        endif
        // Light of Elune by itself below 30% life
        set lv = GetUnitAbilityLevel(h, '@E@')
        set t = LoadReal(TY_HT, k, 25) - 0.25
        call SaveReal(TY_HT, k, 25, t)
        if lv > 0 and t <= 0.0 and GetWidgetLife(h) < BlzGetUnitMaxHP(h) * @AUTO_HP@ and BlzGetUnitAbilityCooldownRemaining(h, '@E@') <= 0.0 and GetUnitState(h, UNIT_STATE_MANA) >= I2R(BlzGetUnitAbilityManaCost(h, '@E@', lv - 1)) then
            call SaveReal(TY_HT, k, 25, 1.0)
            call IssueImmediateOrder(h, "rejuvination")
        endif
    else
        set t = LoadReal(TY_HT, k, 22)
        if t > 0.0 then
            call SaveReal(TY_HT, k, 22, 0.0)
            call DestroyEffect(LoadEffectHandle(TY_HT, k, 23))
            call RemoveSavedHandle(TY_HT, k, 23)
        endif
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(TY_HT, k, 1) - 0.25
        call SaveReal(TY_HT, k, 1, t)
        if t <= 0.0 and alive then
            call TY_Start(h, st == 3)
        endif
    elseif st == 2 then
        set e = LoadUnitHandle(TY_HT, k, 2)
        if not alive then
            call TY_Withdraw(h, "Tyrande fell")
        elseif e == null or GetUnitTypeId(e) == 0 then
            call SaveInteger(TY_HT, k, 0, 3)
            call SaveReal(TY_HT, k, 1, @REST@)
        else
            call TY_Fight(h, e)
        endif
    elseif st == 4 then
        set t = LoadReal(TY_HT, k, 1) - 0.25
        call SaveReal(TY_HT, k, 1, t)
        if t <= 0.0 then
            call TY_Ascend(h)
        endif
    elseif st == 6 and alive then
        call TY_Ceremony(h)
    endif
    set h = null
    set e = null
    set f = null
endfunction

function TY_Tick takes nothing returns nothing
    call ForGroup(TY_G, function TY_HeroEach)
endfunction

function TY_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(TY_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(TY_HT, GetHandleId(h), 0, 1)
        call SaveReal(TY_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffc080ffQueen Azshara:|r \"@L_WARN@\"|n|cffc080ffIn @WARN_I@ seconds the queen comes for Tyrande. Only Tyrande can wound her.|r")
    endif
    set h = null
endfunction

function TY_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, TY_G) then
        call GroupAddUnit(TY_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set TY_TestP first
function TY_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == TY_TestP and GetWidgetLife(h) > 0.405 then
        if TY_TestMode == 1 and LoadInteger(TY_HT, k, 0) != 2 and LoadInteger(TY_HT, k, 0) != 5 then
            call TY_Start(h, false)
        elseif TY_TestMode == 2 and LoadInteger(TY_HT, k, 0) != 5 then
            if LoadInteger(TY_HT, k, 0) == 2 then
                call TY_Withdraw(h, "test")
            endif
            call TY_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function TY_TestTrial takes nothing returns nothing
    set TY_TestMode = 1
    call ForGroup(TY_G, function TY_TestEach)
endfunction

function TY_TestAscend takes nothing returns nothing
    set TY_TestMode = 2
    call ForGroup(TY_G, function TY_TestEach)
endfunction

function TY_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set TY_HT = InitHashtable()
    set TY_G = CreateGroup()
    set TY_Tmp = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function TY_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function TY_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function TY_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function TY_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function TY_OnLevel)
    set TY_TrgBoss = CreateTrigger()
    call TriggerAddAction(TY_TrgBoss, function TY_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function TY_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function TY_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def jass():
    import azshara
    rep = {
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@STUN@': STUN,
        '@NIGHT_ASA@': NIGHT_ASA, '@NIGHT_MSA@': NIGHT_MSA, '@BOSS@': BOSS, '@FONT@': FONT, '@FONT_SPELL@': '%.2f' % FONT_SPELL,
        '@MYRMIDON@': MYRMIDON, '@SIREN@': SIREN,
        '@NW_NAME@': NW_NAME, '@NW_PROPER@': NW_PROPER,
        '@NIGHT_SPELL@': '%.2f' % NIGHT_SPELL, '@ALONE_R@': '%.1f' % ALONE_R, '@ALONE_K@': '%.2f' % ALONE_K,
        '@MF_EVERY@': str(MF_EVERY), '@MF_EVERY_NW@': str(MF_EVERY_NW), '@MF_DMG@': '%.1f' % MF_DMG,
        '@MF_K@': '%.2f' % MF_K, '@MF_R@': '%.1f' % MF_R,
        '@Q0@': '%.1f' % (2 * Q_DMG[0] - Q_DMG[1]), '@Q1@': '%.1f' % (Q_DMG[1] - Q_DMG[0]),
        '@Q_R@': '%.1f' % Q_R, '@Q_K@': '%.2f' % Q_K, '@Q_DELAY@': '%.2f' % Q_DELAY,
        '@E0@': '%.1f' % (2 * E_HEAL[0] - E_HEAL[1]), '@E1@': '%.1f' % (E_HEAL[1] - E_HEAL[0]), '@E_K@': '%.2f' % E_K,
        '@AUTO_HP@': '%.2f' % AUTO_HP, '@E_BURST@': '%.2f' % E_BURST, '@E_BURST_R@': '%.1f' % E_BURST_R,
        '@R_TIME@': '%.1f' % R_TIME, '@R_DMG@': '%.1f' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R,
        '@R_R_NW@': '%.1f' % R_R_NW, '@R_NW@': '%.2f' % R_NW,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@ERUPT_EVERY@': str(ERUPT_EVERY), '@ERUPT_DELAY@': '%.2f' % ERUPT_DELAY, '@ERUPT_DMG@': '%.1f' % ERUPT_DMG,
        '@ERUPT_R@': '%.1f' % ERUPT_R,
        '@TIDE_EVERY@': str(TIDE_EVERY), '@TIDE_ORBS@': str(TIDE_ORBS), '@TIDE_DMG@': '%.1f' % TIDE_DMG,
        '@TIDE_R@': '%.1f' % TIDE_R, '@TIDE_PUSH@': '%.1f' % TIDE_PUSH,
        '@SEAL_R@': '%.1f' % SEAL_R, '@SEAL_TIME@': str(SEAL_TIME), '@SEAL_DPS@': '%.1f' % SEAL_DPS,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@ERUPT@': _fx('Spells', 'FrostEruption', 'BlizzardEruption.mdx'),
        '@RING@': _fx('Spells', 'FrostEruption', 'FreezingRing.mdx'),
        '@FROST@': _fx('Spells', 'FrostEruption', 'Frost2.mdx'),
        '@WORB@': _fx('Spells', 'BubbleBlast', 'WaterOrb.mdx'),
        '@WBURST@': _fx('Spells', 'BubbleBlast', 'WaterBurst.mdx'),
        '@WSPAWN@': _fx('Spells', 'BubbleBlast', 'BubbleSpawn.mdx'),
        '@STARFX@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
        '@STARCASTER@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallCaster.mdl'),
        '@MOONFIRE@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
        '@MOONBEAM@': _fx('Abilities', 'Spells', 'NightElf', 'MoonWell', 'MoonWellCasterArt.mdl'),
        '@MOONWELL@': _fx('Abilities', 'Spells', 'NightElf', 'MoonWell', 'MoonWellCasterArt.mdl'),
        '@HEALFX@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
        '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
        '@HOLY@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
        '@ARRIVE@': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportTarget.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
        '@NWFX@': _fx('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k, v in rep.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
