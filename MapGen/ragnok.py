"""Ragnok Bloodreaver (H0RB), reworked 2026-12-08 (batch 1 of the hero upgrades: a solo hero with a trial).  heroes4.py
carries his model and Hall of Legends button; this module holds his spells, his innate, the trial of the Tomb of
Sargeras and its trophy.  Old kit (Death Coil, Taste of Death, Unholy Aura, Death and Decay with the game's numbers)
is gone, with Taste of Death's blood rampage (A0G5/A0G6).

Innate Bloodreaver (A1R1, creep Evasion at 0% for the icon):
  * his attacks steal LS of their damage as life;
  * an enemy he has hurt that dies within KILL_T s heals him KILL_HEAL of his life (a hero: KILL_HEAL_H) and takes
    KILL_CUT s off all his cooldowns (a hero: KILL_CUT_H).  1.31 has no native to shorten a running cooldown: the cut
    piles up per spell and BlzEndUnitAbilityCooldown ends it once the pile reaches what is left.
Spells (Q/W/E 3 levels, R 1):
  Q Death Coil (A0G1, the game's Death Coil): Q_DMG + Q_K x strength to an enemy - the coil's own damage is replaced
    when it lands (DAMAGING) - or twice the base as healing to a friendly undead (Udc1).  His next COIL_HITS attacks
    on that enemy steal COIL_LS more life.  Kept out of SS (ss_data EXCLUDE) because the numbers are his.
  W Unholy Armor (A0G2, Channel, no target): he pays W_PAY of his current life; attacks cannot hurt him for W_IMMUNE
    s and a shield of W_SHIELD x the paid life soaks other damage for W_SHIELD_T s.
  E Death and Decay (A0G3, Channel, point): E_TIME s, every 0.5 s E_DMG + E_K x strength to every enemy within E_R.
    Trees are not destroyed (the game's Death and Decay does that; a Channel cannot).
  R Whirlwind (A0G4, Channel, no target): a whirlwind (n1R2) for R_TIME s that hunts the enemies within R_SEEK of
    him: every 0.5 s R_DMG + R_K x strength to every enemy within R_R, every R_TOSS s non-heroes in it are thrown
    up (stunned R_TOSS_T s).  As the Bearer of the Scepter: two whirlwinds.
Level 10 - the trial of the Tomb of Sargeras: a warning, then the Tomb Warden (n1R1, the Pit Lord model, BOSS_HP
life) rises in front of him.  Only Ragnok can hurt it (a computer player: any of its units).  It cleaves, Rain of
Fire every RAIN_EVERY s, Howl of Terror every HOWL_EVERY s (his damage -HOWL_K for HOWL_T s), felhounds at 66%, a Doom
Guard at 33%, below 25% a Fel Eruption on his spot every ERUPT_EVERY s.  If Ragnok dies or runs more than FAR_R away
for FAR_TIME s, the Warden withdraws and returns REST s later.  Win: Ragnok, Bearer of the Scepter - two whirlwinds,
and the Jeweled Scepter of Sargeras (I1R1) with Open Rift (A1R3: a blink of RIFT_RANGE that blasts both ends).
"""
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0RB', 'h0I0'
Q, W, E, R = 'A0G1', 'A0G2', 'A0G3', 'A0G4'
INNATE, STUN, RIFT = 'A1R1', 'A1R2', 'A1R3'
SC_STR, SC_HP, SC_ARM, SC_AS, SC_LS, SC_MS = 'A1R4', 'A1R5', 'A1R6', 'A1R7', 'A1R8', 'A1R9'
BOSS, TORNADO, SCEPTER = 'n1R1', 'n1R2', 'I1R1'
FELHOUND, DOOMGUARD = 'nfel', 'nbal'

# ---- numbers
LS, KILL_T, KILL_HEAL, KILL_HEAL_H, KILL_CUT, KILL_CUT_H = 0.15, 3.0, 0.05, 0.25, 1.0, 5.0
Q_DMG, Q_K, Q_RANGE, Q_CD, Q_MANA, COIL_HITS, COIL_LS = (250, 400, 550), 1.5, 800.0, 8, (80, 90, 100), 3, 0.50
W_PAY, W_IMMUNE, W_SHIELD, W_SHIELD_T, W_CD, W_MANA = 0.20, (2.0, 2.5, 3.0), 2.0, 8.0, (20, 18, 16), 50
E_DMG, E_K, E_R, E_RANGE, E_TIME, E_CD, E_MANA = (25, 38, 50), 0.25, 400.0, 900.0, 6.0, 14, (100, 110, 120)
R_TIME, R_DMG, R_K, R_R, R_SEEK, R_SPEED, R_TOSS, R_TOSS_T = 15.0, 60.0, 0.3, 250.0, 900.0, 350.0, 3, 1.0
R_CD, R_MANA = 100, 200
WARN, REST, FAR_R, FAR_TIME = 10.0, 120.0, 2500.0, 15.0
BOSS_HP, BOSS_ARM, BOSS_DMG, BOSS_CD = 9000, 8, (90, 110), 1.8
CLEAVE_R, CLEAVE_K = 250.0, 0.5
RAIN_EVERY, RAIN_N, RAIN_DELAY, RAIN_DMG, RAIN_R = 10, 3, 1.5, 200.0, 200.0
HOWL_EVERY, HOWL_OFFSET, HOWL_R, HOWL_T, HOWL_K = 15, 5, 700.0, 5.0, 0.30
ERUPT_HP, ERUPT_EVERY, ERUPT_DELAY, ERUPT_DMG, ERUPT_R = 0.25, 6, 2.0, 400.0, 350.0
ADD_LIFE = 90.0
# the Jeweled Scepter of Sargeras: as strong as Azshara's Font of Power, for a strength hero
SC_STATS = (50, 1500, 15, 60)                            # strength, life, armor, speed
SC_ASK, SC_LSK, SC_SPELL = 0.40, 0.20, 0.25              # attack speed, life steal, his spells
RIFT_RANGE, RIFT_CD, RIFT_DMG, RIFT_K, RIFT_R = 1500.0, 30, 300.0, 1.0, 350.0

STATS = [('ustr', 0, 27), ('uagi', 0, 15), ('uint', 0, 18), ('ustp', 2, 3.0), ('uagp', 2, 1.6), ('uinp', 2, 2.0),
         ('upra', 3, 'STR'), ('ua1b', 0, 6), ('udef', 0, 4)]
NAME, PROPER, BR_NAME, BR_PROPER = 'Death Knight', 'Ragnok Bloodreaver', 'Bearer of the Scepter', 'Ragnok, Bearer of the Scepter'
BLURB = ('Ragnok Bloodreaver, death knight of the Horde, riding into battle on his dread steed: he lives on the blood '
         'of the fallen, pays in his own blood for unholy armor and looses whirlwinds of death.|n|nInnate: '
         'Bloodreaver.|nLevel 10: the trial of the Tomb of Sargeras.')

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
STR_LINE = '|n|n|cffff9999Grows with Strength.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """his four learnable spells: (id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'AUdc', 0, 'Q', 'Death Coil', P + 'BTNDeathCoil.blp', 3, list(Q_MANA), [Q_CD] * 3,
         ['Ragnok hurls a coil of death: %d damage plus %.1f times his strength to an enemy, or %d healing to a '
          'friendly undead. His next %d attacks on the struck enemy steal %d%% more life.'
          % (Q_DMG[i], Q_K, 2 * Q_DMG[i], COIL_HITS, COIL_LS * 100) + STR_LINE + CD % Q_CD for i in range(3)],
         {'Udc1': [2.0 * d for d in Q_DMG], 'aran': Q_RANGE}),
        (W, 'ANcl', 1, 'W', 'Unholy Armor', P + 'BTNUnholyArmor.blp', 3, [W_MANA] * 3, list(W_CD),
         ['Ragnok pays %d%% of his current life: for %.1f seconds attacks cannot hurt him, and for %d seconds a shield '
          'of %d times the life he paid soaks up other damage.' % (W_PAY * 100, W_IMMUNE[i], W_SHIELD_T, W_SHIELD)
          + CD % W_CD[i] for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'divineshield', 'aani': 'spell'}),
        (E, 'ANcl', 2, 'E', 'Death and Decay', P + 'BTNDeathAndDecay.blp', 3, list(E_MANA), [E_CD] * 3,
         ['Death and decay rot the target area for %d seconds: every half second %d damage plus %.2g times his '
          'strength to every enemy within %d. Trees are left standing.' % (E_TIME, E_DMG[i], E_K, E_R)
          + STR_LINE + CD % E_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'deathanddecay', 'aare': E_R,
          'aran': E_RANGE, 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Whirlwind', P + 'BTNTornado.blp', 1, [R_MANA], [R_CD],
         ['A whirlwind of death rises at his side for %d seconds and hunts the enemies within %d of him: every half '
          'second %d damage plus %.1f times his strength to every enemy within %d, and every %d seconds it throws the '
          'non-heroes in it into the air for %d second. As the Bearer of the Scepter: two whirlwinds.'
          % (R_TIME, R_SEEK, R_DMG, R_K, R_R, R_TOSS, R_TOSS_T) + STR_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'whirlwind', 'aani': 'spell'}),
    ]


INNATE_TIP = ('Bloodreaver: his attacks steal %d%% of their damage as life. An enemy he has hurt that dies within %d '
              'seconds heals him %d%% of his life (a hero: %d%%) and takes %d second off all his cooldowns (a hero: '
              '%d seconds).|nLevel 10: the trial of the Tomb of Sargeras.'
              % (LS * 100, KILL_T, KILL_HEAL * 100, KILL_HEAL_H * 100, KILL_CUT, KILL_CUT_H))

# (id, base, name, levels, {field: [per level] or value})
NEW_ABILITIES = [
    (INNATE, 'ACev', 'Bloodreaver', 1, {
        'Eev1': [0.0], 'aart': PP + 'PASBTNVampiricAura.blp', 'abpx': 1, 'abpy': 1, 'atp1': ['Bloodreaver'],
        'aub1': [INNATE_TIP]}),
    (STUN, 'AHtb', 'Ragnok (whirlwind toss)', 1, {
        'Htb1': [0.0], 'adur': [R_TOSS_T], 'ahdu': [R_TOSS_T], 'aran': [99999.0], 'amcs': [0], 'acdn': [0.0], 'amat': '',
        'amsp': 5000, 'atar': [UNIT_TARGET]}),
    (RIFT, 'AIbk', 'Open Rift', 1, {'Ebl1': [RIFT_RANGE], 'acdn': [float(RIFT_CD)]}),
    (SC_STR, 'AIa1', 'Jeweled Scepter of Sargeras (strength)', 1, {'Istr': [SC_STATS[0]], 'Iagi': [0], 'Iint': [0]}),
    (SC_HP, 'AIlf', 'Jeweled Scepter of Sargeras (life)', 1, {'Ilif': [SC_STATS[1]]}),
    (SC_ARM, 'AId1', 'Jeweled Scepter of Sargeras (armor)', 1, {'Idef': [SC_STATS[2]]}),
    (SC_AS, 'AIsx', 'Jeweled Scepter of Sargeras (attack speed)', 1, {'Isx1': [SC_ASK]}),
    (SC_LS, 'AIva', 'Jeweled Scepter of Sargeras (life steal)', 1, {'Ivam': [SC_LSK]}),
    (SC_MS, 'AIms', 'Jeweled Scepter of Sargeras (speed)', 1, {'Imvb': [SC_STATS[3]]}),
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
        ('unam', 3, NAME), ('upro', 3, PROPER), ('utip', 3, 'Hire |cffffcc00Ragnok Bloodreaver|r'), ('utub', 3, BLURB),
        ('umdl', 3, model), ('usca', 1, 1.0), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join((Q, W, E, R))), ('uabi', 3, 'AInv,' + INNATE), ('ufoo', 0, 5),
        ('urac', 3, 'orc'), ('ubpx', 0, 2), ('ubpy', 0, 2)] + STATS


def units():
    lo, hi = BOSS_DMG
    boss = [
        ('unam', 3, 'Tomb Warden'), ('utip', 3, 'Tomb Warden'),
        ('ides', 3, 'The keeper of the Tomb of Sargeras. It comes to try Ragnok Bloodreaver at level 10.'),
        ('uico', 3, P + 'BTNPitLord.blp'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'demon'),
        ('umdl', 3, B1.join(('units', 'demon', 'PitLord', 'PitLord.mdl'))), ('usca', 1, 1.15),
        ('uhpm', 0, BOSS_HP), ('uhpr', 2, 0.0), ('umpm', 0, 0),
        ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('ua1c', 2, BOSS_CD), ('ua1t', 3, 'chaos'),
        ('ua1w', 3, 'normal'), ('ua1r', 0, 150), ('ua1g', 3, 'ground,structure,debris,item,ward'), ('uaen', 0, 1),
        ('uacq', 2, 900.0), ('udef', 0, BOSS_ARM), ('udty', 3, 'large'), ('umvs', 0, 300),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    tornado = [
        ('unam', 3, 'Whirlwind of Death'), ('uabi', 3, 'Aloc,Avul'), ('usca', 1, 0.8), ('umvt', 3, 'fly'),
        ('ucol', 2, 0.0), ('uaen', 0, 0), ('ufoo', 0, 0), ('umvs', 0, 0), ('upgr', 3, ''), ('utar', 3, ''),
        ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]
    return [('nbal', BOSS, boss), ('ntor', TORNADO, tornado)]


def w3t_entries():
    lines = ['+%d strength' % SC_STATS[0], '+%d hit points' % SC_STATS[1], '+%d armor' % SC_STATS[2],
             '+%d%% attack speed' % (SC_ASK * 100), '%d%% life steal' % (SC_LSK * 100),
             '+%d movement speed' % SC_STATS[3],
             'Use: Open Rift - blink up to %d away; both ends blast the enemies within %d for %d plus the strength of '
             'the bearer (%d seconds cooldown)' % (RIFT_RANGE, RIFT_R, RIFT_DMG, RIFT_CD),
             'Carried by Ragnok: his spells deal %d%% more' % (SC_SPELL * 100)]
    body = '|n'.join(lines)
    name = 'Jeweled Scepter of Sargeras'
    return [('ofro', SCEPTER, [
        ('unam', 3, '|cffff6020%s|r' % name), ('utip', 3, '|cffff6020%s|r' % name),
        ('utub', 3, body + '|n|cffff6020Won from the Tomb Warden by the Bearer of the Scepter.|r'), ('ides', 3, body),
        ('iabi', 3, ','.join((RIFT, SC_STR, SC_HP, SC_ARM, SC_AS, SC_LS, SC_MS))),
        ('iico', 3, P + 'BTNScepterOfMastery.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
        ('iusa', 0, 1), ('iuse', 0, 0), ('iper', 0, 0), ('icid', 3, RIFT)])]


LINES = {
    'warn': 'Rider of the dead... you smell of the Tomb. Its keeper has woken, and it hungers.',
    'come': 'You came for the Scepter, little rider? The Tomb keeps everything it takes.',
    'return': 'Back again? The Tomb has nothing but time.',
    'rain': 'The fel sky burns for you!',
    'hounds': 'Felhounds! Drink his dead magic dry!',
    'guard': 'Doom walks at my side!',
    'erupt': 'The Tomb itself rises against you!',
    'withdraw': 'Run, rider. The Tomb will wait for you.',
    'fall': 'The Scepter... was never... meant for...',
    'ascend': 'The Scepter of Sargeras is mine. Let every enemy of the Horde feel its weight!',
}

GLOBALS = '''    // ---- Ragnok (ragnok.py)
    hashtable RG_HT = null
    group RG_G = null
    group RG_Adds = null
    boolean RG_Spell = false
    trigger RG_TrgBoss = null
    real RG_Clock = 0.0
    unit RG_Best = null
    unit RG_Cur = null
    integer RG_N = 0
    integer array RG_PK
    unit array RG_PC
    real array RG_PX
    real array RG_PY
    real array RG_PT
    integer array RG_PL
    effect array RG_PF
    integer RG_ZN = 0
    unit array RG_ZC
    real array RG_ZX
    real array RG_ZY
    real array RG_ZT
    integer array RG_ZK
    integer array RG_ZL
    effect array RG_ZF
    integer RG_TN = 0
    unit array RG_TU
    unit array RG_TH
    unit array RG_TT
    real array RG_TL
    integer array RG_TC
    player RG_TestP = null
    integer RG_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Ragnok Bloodreaver (ragnok.py): Bloodreaver, his spells, the trial of the Tomb of Sargeras
//  hero keys (RG_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Bearer, 6 pending
//    ceremony), 1 state clock, 2 Tomb Warden, 3 far clock, 4 fight ticks, 5 lines said (bits), 6 eruption start,
//    10 coil-marked enemy, 11 its attacks left, 12 attack immunity until (RG_Clock), 13 shield left, 14 shield until,
//    15 armor effect, 16 coil on the way (target), 17 its deadline, 18 its level, 26/27 Bearer effects,
//    30 Howl of Terror until, 40-43 cooldown cut piled up for Q/W/E/R
//  enemies he hurt: 60 last hit (RG_Clock), 61 Ragnok
//  Warden / add keys: 50 Ragnok
//  pending list (RG_P*): kind 1 Rain of Fire, 2 Fel Eruption, 3 Open Rift (the far end)
//===========================================================================
function RG_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function RG_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function RG_Bearer takes unit h returns boolean
    return LoadInteger(RG_HT, GetHandleId(h), 0) == 5
endfunction

function RG_Str takes unit h returns real
    return I2R(GetHeroStr(h, true))
endfunction

// his spells: the Scepter
function RG_SpellK takes unit h returns real
    if UnitHasItemOfTypeBJ(h, '@SCEPTER@') then
        return 1.0 + @SC_SPELL@
    endif
    return 1.0
endfunction

function RG_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function RG_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function RG_SayB takes unit u, string s returns nothing
    call Msg("|cffff6020Tomb Warden:|r \"" + s + "\"")
    call RG_Float(u, s, 255, 96, 32)
endfunction

function RG_SayR takes unit u, string s returns nothing
    call Msg("|cffff9999Ragnok:|r \"" + s + "\"")
    call RG_Float(u, s, 255, 153, 153)
endfunction

function RG_Stun takes unit c, unit u returns nothing
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, '@STUN@')
    call IssueTargetOrder(d, "thunderbolt", u)
    set d = null
endfunction

// d to every foe of c within r of (x, y) but skip; toss: throw the non-heroes up
function RG_Area takes unit c, real x, real y, real r, real d, boolean toss, unit skip returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != skip and RG_Foe(u, GetOwningPlayer(c)) then
            set RG_Spell = true
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set RG_Spell = false
            set n = n + 1
            if toss and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) then
                call RG_Stun(c, u)
                call DestroyEffect(AddSpecialEffectTarget("@TOSSFX@", u, "origin"))
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

function RG_Add takes integer kind, unit c, real x, real y, real t, integer lv, effect f returns nothing
    if RG_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set RG_PK[RG_N] = kind
    set RG_PC[RG_N] = c
    set RG_PX[RG_N] = x
    set RG_PY[RG_N] = y
    set RG_PT[RG_N] = t
    set RG_PL[RG_N] = lv
    set RG_PF[RG_N] = f
    set RG_N = RG_N + 1
endfunction

function RG_Land takes integer i returns nothing
    local unit c = RG_PC[i]
    local real x = RG_PX[i]
    local real y = RG_PY[i]
    call DestroyEffect(RG_PF[i])
    if GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 then
        set c = null
        return
    endif
    if RG_PK[i] == 1 then
        call RG_Fx("@RAINFX@", x, y, 1.2, 255, 255, 255)
        call RG_Fx("@FELBOOM@", x, y, 1.2, 255, 160, 60)
        call RG_Area(c, x, y, @RAIN_R@, @RAIN_DMG@, false, null)
    elseif RG_PK[i] == 2 then
        call RG_Fx("@FELBOOM@", x, y, 2.5, 140, 255, 60)
        call RG_Fx("@BIGBOOM@", x, y, 1.2, 140, 255, 60)
        call RG_Area(c, x, y, @ERUPT_R@, @ERUPT_DMG@, false, null)
    else
        // Open Rift: the far end, where the bearer stands now
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        call RG_Fx("@RIFTFX@", x, y, 1.2, 255, 255, 255)
        call RG_Fx("@FELBOOM@", x, y, 1.5, 255, 120, 60)
        call RG_Area(c, x, y, @RIFT_R@, (@RIFT_DMG@ + @RIFT_K@ * RG_Str(c)) * RG_SpellK(c), false, null)
    endif
    set c = null
endfunction

function RG_EDmg takes integer lv returns real
    if lv <= 1 then
        return @E_L1@
    elseif lv == 2 then
        return @E_L2@
    endif
    return @E_L3@
endfunction

// the nearest enemy of h (within R_SEEK of him) to (x, y), not avoid unless it is the only one
function RG_Seek takes unit h, real x, real y, unit avoid returns unit
    local group g = CreateGroup()
    local unit u
    local real bd = 99999999.0
    local real dx
    local real dy
    set RG_Best = null
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @R_SEEK@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != avoid and RG_Foe(u, GetOwningPlayer(h)) and IsUnitVisible(u, GetOwningPlayer(h)) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            if dx * dx + dy * dy < bd then
                set bd = dx * dx + dy * dy
                set RG_Best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if RG_Best == null and avoid != null and GetWidgetLife(avoid) > 0.405 and IsUnitInRange(avoid, h, @R_SEEK@) then
        set RG_Best = avoid
    endif
    return RG_Best
endfunction

// one whirlwind, every 0.05 s
function RG_Whirl takes integer i returns nothing
    local unit w = RG_TU[i]
    local unit h = RG_TH[i]
    local unit t
    local unit avoid = null
    local real x = GetUnitX(w)
    local real y = GetUnitY(w)
    local real tx
    local real ty
    local real d
    local integer j = 0
    if ModuloInteger(RG_TC[i], 10) == 0 then
        // every half second: the damage, a new prey; every few seconds the toss
        call RG_Area(h, x, y, @R_R@, (@R_DMG@ + @R_K@ * RG_Str(h)) * RG_SpellK(h), ModuloInteger(RG_TC[i], @R_TOSS_TICKS@) == 0, null)
        loop
            exitwhen j >= RG_TN
            if j != i and RG_TH[j] == h then
                set avoid = RG_TT[j]
            endif
            set j = j + 1
        endloop
        set RG_TT[i] = RG_Seek(h, x, y, avoid)
    endif
    set t = RG_TT[i]
    if t != null and GetWidgetLife(t) > 0.405 then
        set tx = GetUnitX(t)
        set ty = GetUnitY(t)
    else
        set tx = GetUnitX(h)
        set ty = GetUnitY(h)
    endif
    set d = SquareRoot((tx - x) * (tx - x) + (ty - y) * (ty - y))
    if d > 20.0 and (t != null or d > 250.0) then
        call SetUnitX(w, x + (tx - x) / d * @R_STEP@)
        call SetUnitY(w, y + (ty - y) / d * @R_STEP@)
    endif
    set w = null
    set h = null
    set t = null
    set avoid = null
endfunction

// 0.05 s: the clock, the pending strikes, the decay zones and the whirlwinds
function RG_Fast takes nothing returns nothing
    local integer i = 0
    set RG_Clock = RG_Clock + 0.05
    loop
        exitwhen i >= RG_N
        set RG_PT[i] = RG_PT[i] - 0.05
        if RG_PT[i] <= 0.0 then
            call RG_Land(i)
            set RG_N = RG_N - 1
            set RG_PK[i] = RG_PK[RG_N]
            set RG_PC[i] = RG_PC[RG_N]
            set RG_PX[i] = RG_PX[RG_N]
            set RG_PY[i] = RG_PY[RG_N]
            set RG_PT[i] = RG_PT[RG_N]
            set RG_PL[i] = RG_PL[RG_N]
            set RG_PF[i] = RG_PF[RG_N]
            set RG_PC[RG_N] = null
            set RG_PF[RG_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= RG_ZN
        set RG_ZT[i] = RG_ZT[i] - 0.05
        set RG_ZK[i] = RG_ZK[i] - 1
        if RG_ZK[i] <= 0 then
            set RG_ZK[i] = 10
            if GetUnitTypeId(RG_ZC[i]) != 0 then
                call RG_Area(RG_ZC[i], RG_ZX[i], RG_ZY[i], @E_R@, (RG_EDmg(RG_ZL[i]) + @E_K@ * RG_Str(RG_ZC[i])) * RG_SpellK(RG_ZC[i]), false, null)
            endif
        endif
        if RG_ZT[i] <= 0.0 then
            call DestroyEffect(RG_ZF[i])
            set RG_ZN = RG_ZN - 1
            set RG_ZC[i] = RG_ZC[RG_ZN]
            set RG_ZX[i] = RG_ZX[RG_ZN]
            set RG_ZY[i] = RG_ZY[RG_ZN]
            set RG_ZT[i] = RG_ZT[RG_ZN]
            set RG_ZK[i] = RG_ZK[RG_ZN]
            set RG_ZL[i] = RG_ZL[RG_ZN]
            set RG_ZF[i] = RG_ZF[RG_ZN]
            set RG_ZC[RG_ZN] = null
            set RG_ZF[RG_ZN] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= RG_TN
        set RG_TL[i] = RG_TL[i] - 0.05
        set RG_TC[i] = RG_TC[i] + 1
        if RG_TL[i] <= 0.0 or GetUnitTypeId(RG_TH[i]) == 0 then
            call RG_Fx("@TORNADOFX@", GetUnitX(RG_TU[i]), GetUnitY(RG_TU[i]), 0.5, 255, 255, 255)
            call RemoveUnit(RG_TU[i])
            set RG_TN = RG_TN - 1
            set RG_TU[i] = RG_TU[RG_TN]
            set RG_TH[i] = RG_TH[RG_TN]
            set RG_TT[i] = RG_TT[RG_TN]
            set RG_TL[i] = RG_TL[RG_TN]
            set RG_TC[i] = RG_TC[RG_TN]
            set RG_TU[RG_TN] = null
            set RG_TH[RG_TN] = null
            set RG_TT[RG_TN] = null
        else
            call RG_Whirl(i)
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- cooldowns: the Bloodreaver's cut
function RG_Cd1 takes unit h, integer id, integer key returns nothing
    local real rem = BlzGetUnitAbilityCooldownRemaining(h, id)
    local real acc = LoadReal(RG_HT, GetHandleId(h), key)
    if rem <= 0.0 then
        if acc != 0.0 then
            call SaveReal(RG_HT, GetHandleId(h), key, 0.0)
        endif
    elseif acc >= rem then
        call BlzEndUnitAbilityCooldown(h, id)
        call SaveReal(RG_HT, GetHandleId(h), key, 0.0)
    endif
endfunction

function RG_CdCheck takes unit h returns nothing
    call RG_Cd1(h, '@Q@', 40)
    call RG_Cd1(h, '@W@', 41)
    call RG_Cd1(h, '@E@', 42)
    call RG_Cd1(h, '@R@', 43)
endfunction

function RG_Cut takes unit h, real sec returns nothing
    local integer k = GetHandleId(h)
    local integer i = 40
    loop
        exitwhen i > 43
        call SaveReal(RG_HT, k, i, LoadReal(RG_HT, k, i) + sec)
        set i = i + 1
    endloop
    call RG_CdCheck(h)
endfunction

//---------------------------------------------------------------- spells
function RG_CastQ takes unit c, unit t returns nothing
    local integer k = GetHandleId(c)
    if t != null and IsUnitEnemy(t, GetOwningPlayer(c)) then
        call SaveUnitHandle(RG_HT, k, 16, t)
        call SaveReal(RG_HT, k, 17, RG_Clock + 3.0)
        call SaveInteger(RG_HT, k, 18, GetUnitAbilityLevel(c, '@Q@'))
        call SaveUnitHandle(RG_HT, k, 10, t)
        call SaveInteger(RG_HT, k, 11, @COIL_HITS@)
    endif
    call SaveReal(RG_HT, k, 40, 0.0)
endfunction

function RG_CastW takes unit c returns nothing
    local integer k = GetHandleId(c)
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local real pay = GetWidgetLife(c) * @W_PAY@
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) - pay))
    call SaveReal(RG_HT, k, 12, RG_Clock + @W_I0@ + @W_I1@ * lv)
    call SaveReal(RG_HT, k, 13, pay * @W_SHIELD@ * RG_SpellK(c))
    call SaveReal(RG_HT, k, 14, RG_Clock + @W_SHIELD_T@)
    if LoadEffectHandle(RG_HT, k, 15) == null then
        call SaveEffectHandle(RG_HT, k, 15, AddSpecialEffectTarget("@SHELL@", c, "origin"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@PACT@", c, "origin"))
    call RG_Float(c, "-" + I2S(R2I(pay)), 255, 80, 80)
    call SaveReal(RG_HT, k, 41, 0.0)
endfunction

function RG_CastE takes unit c returns nothing
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local effect f
    call SaveReal(RG_HT, GetHandleId(c), 42, 0.0)
    if RG_ZN >= 40 then
        return
    endif
    set f = AddSpecialEffect("@DND@", x, y)
    call BlzSetSpecialEffectScale(f, @E_R@ / 400.0)
    set RG_ZC[RG_ZN] = c
    set RG_ZX[RG_ZN] = x
    set RG_ZY[RG_ZN] = y
    set RG_ZT[RG_ZN] = @E_TIME@
    set RG_ZK[RG_ZN] = 1
    set RG_ZL[RG_ZN] = GetUnitAbilityLevel(c, '@E@')
    set RG_ZF[RG_ZN] = f
    set RG_ZN = RG_ZN + 1
    set f = null
endfunction

function RG_Tornado takes unit c, real x, real y returns nothing
    local unit w
    if RG_TN >= 20 then
        return
    endif
    set w = CreateUnit(GetOwningPlayer(c), '@TORNADO@', x, y, 0.0)
    call UnitApplyTimedLife(w, 'BTLF', @R_TIME@ + 1.0)
    call RG_Fx("@TORNADOFX@", x, y, 0.6, 255, 255, 255)
    set RG_TU[RG_TN] = w
    set RG_TH[RG_TN] = c
    set RG_TT[RG_TN] = null
    set RG_TL[RG_TN] = @R_TIME@
    set RG_TC[RG_TN] = 0
    set RG_TN = RG_TN + 1
    set w = null
endfunction

function RG_CastR takes unit c returns nothing
    local real a = GetUnitFacing(c) * bj_DEGTORAD
    call SaveReal(RG_HT, GetHandleId(c), 43, 0.0)
    call DestroyEffect(AddSpecialEffectTarget("@DECAY@", c, "origin"))
    if RG_Bearer(c) then
        call RG_Tornado(c, GetUnitX(c) + 150.0 * Cos(a + 1.5708), GetUnitY(c) + 150.0 * Sin(a + 1.5708))
        call RG_Tornado(c, GetUnitX(c) + 150.0 * Cos(a - 1.5708), GetUnitY(c) + 150.0 * Sin(a - 1.5708))
    else
        call RG_Tornado(c, GetUnitX(c) + 150.0 * Cos(a), GetUnitY(c) + 150.0 * Sin(a))
    endif
endfunction

// Open Rift (the Scepter): the near end now, the far end once the bearer has blinked
function RG_CastRift takes unit c returns nothing
    local effect f = AddSpecialEffect("@RIFTFX@", GetUnitX(c), GetUnitY(c))
    call RG_Fx("@FELBOOM@", GetUnitX(c), GetUnitY(c), 1.5, 255, 120, 60)
    call RG_Area(c, GetUnitX(c), GetUnitY(c), @RIFT_R@, (@RIFT_DMG@ + @RIFT_K@ * RG_Str(c)) * RG_SpellK(c), false, null)
    call RG_Add(3, c, 0.0, 0.0, 0.10, 0, f)
    set f = null
endfunction

function RG_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if id == '@RIFT@' then
        call RG_CastRift(c)
    elseif GetUnitTypeId(c) == '@HERO@' then
        if id == '@Q@' then
            call RG_CastQ(c, GetSpellTargetUnit())
        elseif id == '@W@' then
            call RG_CastW(c)
        elseif id == '@E@' then
            call RG_CastE(c)
        elseif id == '@R@' then
            call RG_CastR(c)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------- damage
function RG_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    local integer k
    local real d
    local real sh
    // the Tomb Warden: only Ragnok hurts it (a computer player: any of its units)
    if GetUnitTypeId(v) == '@BOSS@' then
        set h = LoadUnitHandle(RG_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (RG_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        set h = null
    endif
    if GetUnitTypeId(s) == '@HERO@' then
        set k = GetHandleId(s)
        // the coil lands: his numbers instead of the game's
        if v == LoadUnitHandle(RG_HT, k, 16) and not RG_Spell and (BlzGetEventAttackType() == ATTACK_TYPE_NORMAL or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL) and RG_Clock <= LoadReal(RG_HT, k, 17) then
            call RemoveSavedHandle(RG_HT, k, 16)
            call BlzSetEventDamage((@Q0@ + @Q1@ * LoadInteger(RG_HT, k, 18) + @Q_K@ * RG_Str(s)) * RG_SpellK(s))
        endif
        // Howl of Terror
        if RG_Clock < LoadReal(RG_HT, k, 30) then
            call BlzSetEventDamage(GetEventDamage() * (1.0 - @HOWL_K@))
        endif
    endif
    // Unholy Armor: attacks cannot hurt him, the shield soaks the rest
    if GetUnitTypeId(v) == '@HERO@' then
        set k = GetHandleId(v)
        if BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not RG_Spell and RG_Clock < LoadReal(RG_HT, k, 12) then
            call BlzSetEventDamage(0.0)
        elseif RG_Clock < LoadReal(RG_HT, k, 14) and LoadReal(RG_HT, k, 13) > 0.0 then
            set d = GetEventDamage()
            set sh = LoadReal(RG_HT, k, 13)
            if d >= sh then
                call BlzSetEventDamage(d - sh)
                call SaveReal(RG_HT, k, 13, 0.0)
            else
                call BlzSetEventDamage(0.0)
                call SaveReal(RG_HT, k, 13, sh - d)
            endif
        endif
    endif
    set s = null
    set v = null
endfunction

// Bloodreaver (life steal, the last hit for the kill), the Warden's cleave
function RG_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer k
    local real d = GetEventDamage()
    local real ls
    local boolean atk = BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and not RG_Spell
    if GetUnitTypeId(s) == '@HERO@' and d > 0.0 and IsUnitEnemy(v, GetOwningPlayer(s)) and not IsUnitType(v, UNIT_TYPE_STRUCTURE) then
        set k = GetHandleId(s)
        call SaveReal(RG_HT, GetHandleId(v), 60, RG_Clock)
        call SaveUnitHandle(RG_HT, GetHandleId(v), 61, s)
        if atk then
            set ls = @LS@
            if v == LoadUnitHandle(RG_HT, k, 10) and LoadInteger(RG_HT, k, 11) > 0 then
                set ls = ls + @COIL_LS@
                call SaveInteger(RG_HT, k, 11, LoadInteger(RG_HT, k, 11) - 1)
                call DestroyEffect(AddSpecialEffectTarget("@COILHIT@", v, "chest"))
            endif
            call SetWidgetLife(s, GetWidgetLife(s) + d * ls)
        endif
    endif
    if GetUnitTypeId(s) == '@BOSS@' and atk and d > 0.0 then
        call RG_Area(s, GetUnitX(v), GetUnitY(v), @CLEAVE_R@, d * @CLEAVE_K@, false, v)
    endif
    set s = null
    set v = null
endfunction

// an enemy he hurt dies: Bloodreaver
function RG_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetHandleId(u)
    local unit h = LoadUnitHandle(RG_HT, id, 61)
    if h != null then
        if RG_Clock - LoadReal(RG_HT, id, 60) <= @KILL_T@ and GetUnitTypeId(h) != 0 and GetWidgetLife(h) > 0.405 and not IsUnitIllusion(u) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                call SetWidgetLife(h, GetWidgetLife(h) + BlzGetUnitMaxHP(h) * @KILL_HEAL_H@)
                call RG_Cut(h, @KILL_CUT_H@)
                call DestroyEffect(AddSpecialEffectTarget("@VAMPFX@", h, "origin"))
            else
                call SetWidgetLife(h, GetWidgetLife(h) + BlzGetUnitMaxHP(h) * @KILL_HEAL@)
                call RG_Cut(h, @KILL_CUT@)
                call DestroyEffect(AddSpecialEffectTarget("@VAMPFX@", h, "chest"))
            endif
        endif
        call RemoveSavedHandle(RG_HT, id, 61)
        call RemoveSavedReal(RG_HT, id, 60)
    endif
    set u = null
    set h = null
endfunction

//---------------------------------------------------------------- the trial of the Tomb of Sargeras
function RG_Spot takes unit h, real d returns location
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

function RG_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(RG_HT, GetHandleId(u), 50) == RG_Cur then
        call GroupRemoveUnit(RG_Adds, u)
        call FlushChildHashtable(RG_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function RG_ClearAdds takes unit h returns nothing
    set RG_Cur = h
    call ForGroup(RG_Adds, function RG_ClearEach)
endfunction

function RG_AddUnit takes unit h, unit e, integer id, real a returns nothing
    local real x = GetUnitX(e) + 200.0 * Cos(a)
    local real y = GetUnitY(e) + 200.0 * Sin(a)
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, a * bj_RADTODEG)
    call SaveUnitHandle(RG_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(RG_Adds, n)
    call RG_Fx("@RIFTFX@", x, y, 1.0, 255, 255, 255)
    call RemoveGuardPosition(n)
    call UnitApplyTimedLife(n, 'BTLF', @ADD_LIFE@)
    call IssueTargetOrder(n, "attack", h)
    set n = null
endfunction

function RG_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(RG_HT, GetHandleId(u), 50)
    if GetWidgetLife(u) <= 0.405 or h == null then
        call GroupRemoveUnit(RG_Adds, u)
        call FlushChildHashtable(RG_HT, GetHandleId(u))
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
endfunction

function RG_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    local location l = RG_Spot(h, 450.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(RG_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(RG_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(RG_HT, k, 0, 2)
    call SaveUnitHandle(RG_HT, k, 2, e)
    call SaveReal(RG_HT, k, 3, 0.0)
    call SaveInteger(RG_HT, k, 4, 0)
    call SaveInteger(RG_HT, k, 5, 0)
    call SaveInteger(RG_HT, k, 6, 0)
    call RG_Fx("@RIFTFX@", GetUnitX(e), GetUnitY(e), 1.6, 255, 255, 255)
    call RG_Fx("@FELBOOM@", GetUnitX(e), GetUnitY(e), 2.0, 140, 255, 60)
    call PingMinimap(GetUnitX(e), GetUnitY(e), 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cffff6020The Tomb Warden|r rises to try " + GetPlayerName(GetOwningPlayer(h)) + "'s Ragnok Bloodreaver. Only Ragnok can wound it.")
    if again then
        call RG_SayB(e, "@L_RETURN@")
    else
        call RG_SayB(e, "@L_COME@")
    endif
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function RG_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(RG_HT, k, 2)
    if e != null and GetUnitTypeId(e) != 0 then
        call RG_SayB(e, "@L_WITHDRAW@")
        call RG_Fx("@RIFTFX@", GetUnitX(e), GetUnitY(e), 1.6, 255, 255, 255)
        call FlushChildHashtable(RG_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RG_ClearAdds(h)
    call RemoveSavedHandle(RG_HT, k, 2)
    call SaveInteger(RG_HT, k, 0, 3)
    call SaveReal(RG_HT, k, 1, @REST@)
    call Msg("|cffff6020The Tomb Warden withdraws|r (" + why + "). It returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Ragnok in @REST_I@ seconds.")
    set e = null
endfunction

function RG_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(RG_HT, k, 0, 4)
    call SaveReal(RG_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call RG_Fx("@RIFTFX@", GetUnitX(h), GetUnitY(h), 1.8, 255, 255, 255)
    call RG_Fx("@DECAY@", GetUnitX(h), GetUnitY(h), 2.0, 255, 255, 255)
    call RG_SayR(h, "@L_ASCEND@")
endfunction

function RG_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(RG_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetHeroProperName(h, "@BR_PROPER@")
    call BlzSetUnitName(h, "@BR_NAME@")
    if LoadEffectHandle(RG_HT, k, 26) == null then
        call SaveEffectHandle(RG_HT, k, 26, AddSpecialEffectTarget("@BRFX@", h, "hand left"))
        call SaveEffectHandle(RG_HT, k, 27, AddSpecialEffectTarget("@BRFX@", h, "hand right"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@WIN@", h, "origin"))
    set it = CreateItem('@SCEPTER@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffff6020The Tomb Warden is destroyed!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Ragnok rises as |cffff6020the Bearer of the Scepter|r: two whirlwinds, and the Jeweled Scepter of Sargeras with Open Rift.")
    set it = null
endfunction

function RG_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(RG_HT, GetHandleId(e), 50)
    call RG_SayB(e, "@L_FALL@")
    call RG_Fx("@BIGBOOM@", GetUnitX(e), GetUnitY(e), 1.3, 140, 255, 60)
    call FlushChildHashtable(RG_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(RG_HT, GetHandleId(h), 2)
        call RG_ClearAdds(h)
        if GetWidgetLife(h) > 0.405 then
            call RG_Ceremony(h)
        else
            call SaveInteger(RG_HT, GetHandleId(h), 0, 6)
        endif
    endif
    set e = null
    set h = null
endfunction

// one tick (0.25 s) of the fight
function RG_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(RG_HT, k, 4) + 1
    local integer said = LoadInteger(RG_HT, k, 5)
    local integer s
    local integer j
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real a
    local real r
    local real x
    local real y
    local effect f
    call SaveInteger(RG_HT, k, 4, t)
    // the far rule
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(RG_HT, k, 3, 0.0)
    else
        call SaveReal(RG_HT, k, 3, LoadReal(RG_HT, k, 3) + 0.25)
        if LoadReal(RG_HT, k, 3) >= @FAR_TIME@ then
            call RG_Withdraw(h, "Ragnok fled")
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
    // Rain of Fire: one on him, the rest around him
    if ModuloInteger(s, @RAIN_EVERY@) == 0 then
        set j = 0
        loop
            exitwhen j >= @RAIN_N@
            set x = GetUnitX(h)
            set y = GetUnitY(h)
            if j > 0 then
                set a = GetRandomReal(0.0, 6.2832)
                set r = GetRandomReal(150.0, 350.0)
                set x = x + r * Cos(a)
                set y = y + r * Sin(a)
            endif
            set f = AddSpecialEffect("@MARKER@", x, y)
            call BlzSetSpecialEffectScale(f, @RAIN_R@ / 100.0)
            call BlzSetSpecialEffectColor(f, 255, 120, 40)
            call RG_Add(1, e, x, y, @RAIN_DELAY@ + 0.2 * j, 0, f)
            set j = j + 1
        endloop
        if s == @RAIN_EVERY@ then
            call RG_SayB(e, "@L_RAIN@")
        endif
    endif
    // Howl of Terror
    if ModuloInteger(s + @HOWL_OFFSET@, @HOWL_EVERY@) == 0 then
        call RG_Fx("@HOWL@", GetUnitX(e), GetUnitY(e), 1.5, 255, 255, 255)
        if IsUnitInRange(h, e, @HOWL_R@) then
            call SaveReal(RG_HT, k, 30, RG_Clock + @HOWL_T@)
            call DestroyEffect(AddSpecialEffectTarget("@TERROR@", h, "overhead"))
            call RG_Float(h, "Terrified", 200, 120, 255)
        endif
    endif
    set a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    // 66%: felhounds
    if pct <= 0.66 and BlzBitAnd(said, 1) == 0 then
        set said = said + 1
        call RG_SayB(e, "@L_HOUNDS@")
        call RG_AddUnit(h, e, '@FELHOUND@', a + 1.2)
        call RG_AddUnit(h, e, '@FELHOUND@', a - 1.2)
        call RG_AddUnit(h, e, '@FELHOUND@', a + 3.1416)
    endif
    // 33%: a Doom Guard and felhounds
    if pct <= 0.33 and BlzBitAnd(said, 2) == 0 then
        set said = said + 2
        call RG_SayB(e, "@L_GUARD@")
        call RG_AddUnit(h, e, '@DOOMGUARD@', a + 3.1416)
        call RG_AddUnit(h, e, '@FELHOUND@', a + 1.2)
        call RG_AddUnit(h, e, '@FELHOUND@', a - 1.2)
    endif
    // below a quarter: Fel Eruption on his spot
    if pct <= @ERUPT_HP@ then
        if BlzBitAnd(said, 4) == 0 then
            set said = said + 4
            call RG_SayB(e, "@L_ERUPT@")
            call SaveInteger(RG_HT, k, 6, s)
        endif
        if ModuloInteger(s - LoadInteger(RG_HT, k, 6), @ERUPT_EVERY@) == 0 then
            set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
            call BlzSetSpecialEffectScale(f, @ERUPT_R@ / 100.0)
            call BlzSetSpecialEffectColor(f, 120, 255, 60)
            call RG_Add(2, e, GetUnitX(h), GetUnitY(h), @ERUPT_DELAY@, 0, f)
        endif
    endif
    call SaveInteger(RG_HT, k, 5, said)
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Ragnok
function RG_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(RG_HT, k, 0)
    local real t
    local unit e
    local boolean alive = GetWidgetLife(h) > 0.405
    call RG_CdCheck(h)
    // Unholy Armor ends
    if LoadEffectHandle(RG_HT, k, 15) != null and RG_Clock >= LoadReal(RG_HT, k, 12) and (RG_Clock >= LoadReal(RG_HT, k, 14) or LoadReal(RG_HT, k, 13) <= 0.0 or not alive) then
        call DestroyEffect(LoadEffectHandle(RG_HT, k, 15))
        call RemoveSavedHandle(RG_HT, k, 15)
        call SaveReal(RG_HT, k, 13, 0.0)
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(RG_HT, k, 1) - 0.25
        call SaveReal(RG_HT, k, 1, t)
        if t <= 0.0 and alive then
            call RG_Start(h, st == 3)
        endif
    elseif st == 2 then
        set e = LoadUnitHandle(RG_HT, k, 2)
        if not alive then
            call RG_Withdraw(h, "Ragnok fell")
        elseif e == null or GetUnitTypeId(e) == 0 then
            call SaveInteger(RG_HT, k, 0, 3)
            call SaveReal(RG_HT, k, 1, @REST@)
        else
            call RG_Fight(h, e)
        endif
    elseif st == 4 then
        set t = LoadReal(RG_HT, k, 1) - 0.25
        call SaveReal(RG_HT, k, 1, t)
        if t <= 0.0 then
            call RG_Ascend(h)
        endif
    elseif st == 6 and alive then
        call RG_Ceremony(h)
    endif
    set h = null
    set e = null
endfunction

function RG_Tick takes nothing returns nothing
    call ForGroup(RG_G, function RG_HeroEach)
    call ForGroup(RG_Adds, function RG_AddEach)
endfunction

function RG_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(RG_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(RG_HT, GetHandleId(h), 0, 1)
        call SaveReal(RG_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffff6020Tomb Warden:|r \"@L_WARN@\"|n|cffff6020In @WARN_I@ seconds the Tomb Warden comes for Ragnok. Only Ragnok can wound it.|r")
    endif
    set h = null
endfunction

function RG_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, RG_G) then
        call GroupAddUnit(RG_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set RG_TestP first
function RG_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(RG_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == RG_TestP and GetWidgetLife(h) > 0.405 then
        if RG_TestMode == 1 and st != 2 and st != 4 and st != 5 then
            call RG_Start(h, false)
        elseif RG_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 then
                call RG_Withdraw(h, "test")
            endif
            call RG_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function RG_TestTrial takes nothing returns nothing
    set RG_TestMode = 1
    call ForGroup(RG_G, function RG_TestEach)
endfunction

function RG_TestAscend takes nothing returns nothing
    set RG_TestMode = 2
    call ForGroup(RG_G, function RG_TestEach)
endfunction

function RG_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set RG_HT = InitHashtable()
    set RG_G = CreateGroup()
    set RG_Adds = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function RG_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function RG_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function RG_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function RG_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function RG_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function RG_OnLevel)
    set RG_TrgBoss = CreateTrigger()
    call TriggerAddAction(RG_TrgBoss, function RG_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function RG_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function RG_Fast)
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
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@STUN@': STUN, '@RIFT@': RIFT,
        '@BOSS@': BOSS, '@TORNADO@': TORNADO, '@SCEPTER@': SCEPTER, '@FELHOUND@': FELHOUND, '@DOOMGUARD@': DOOMGUARD,
        '@BR_NAME@': BR_NAME, '@BR_PROPER@': BR_PROPER, '@SC_SPELL@': '%.2f' % SC_SPELL,
        '@LS@': '%.2f' % LS, '@KILL_T@': '%.2f' % KILL_T, '@KILL_HEAL@': '%.2f' % KILL_HEAL,
        '@KILL_HEAL_H@': '%.2f' % KILL_HEAL_H, '@KILL_CUT@': '%.2f' % KILL_CUT, '@KILL_CUT_H@': '%.2f' % KILL_CUT_H,
        '@Q0@': '%.1f' % (2 * Q_DMG[0] - Q_DMG[1]), '@Q1@': '%.1f' % (Q_DMG[1] - Q_DMG[0]), '@Q_K@': '%.2f' % Q_K,
        '@COIL_HITS@': str(COIL_HITS), '@COIL_LS@': '%.2f' % COIL_LS,
        '@W_PAY@': '%.2f' % W_PAY, '@W_I0@': '%.2f' % (2 * W_IMMUNE[0] - W_IMMUNE[1]),
        '@W_I1@': '%.2f' % (W_IMMUNE[1] - W_IMMUNE[0]), '@W_SHIELD@': '%.2f' % W_SHIELD, '@W_SHIELD_T@': '%.1f' % W_SHIELD_T,
        '@E_L1@': '%.1f' % E_DMG[0], '@E_L2@': '%.1f' % E_DMG[1], '@E_L3@': '%.1f' % E_DMG[2], '@E_K@': '%.2f' % E_K,
        '@E_R@': '%.1f' % E_R, '@E_TIME@': '%.1f' % E_TIME,
        '@R_TIME@': '%.1f' % R_TIME, '@R_DMG@': '%.1f' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R,
        '@R_SEEK@': '%.1f' % R_SEEK, '@R_STEP@': '%.2f' % (R_SPEED * 0.05), '@R_TOSS_TICKS@': str(R_TOSS * 20),
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME,
        '@CLEAVE_R@': '%.1f' % CLEAVE_R, '@CLEAVE_K@': '%.2f' % CLEAVE_K,
        '@RAIN_EVERY@': str(RAIN_EVERY), '@RAIN_N@': str(RAIN_N), '@RAIN_DELAY@': '%.2f' % RAIN_DELAY,
        '@RAIN_DMG@': '%.1f' % RAIN_DMG, '@RAIN_R@': '%.1f' % RAIN_R,
        '@HOWL_EVERY@': str(HOWL_EVERY), '@HOWL_OFFSET@': str(HOWL_OFFSET), '@HOWL_R@': '%.1f' % HOWL_R,
        '@HOWL_T@': '%.1f' % HOWL_T, '@HOWL_K@': '%.2f' % HOWL_K,
        '@ERUPT_HP@': '%.2f' % ERUPT_HP, '@ERUPT_EVERY@': str(ERUPT_EVERY), '@ERUPT_DELAY@': '%.2f' % ERUPT_DELAY,
        '@ERUPT_DMG@': '%.1f' % ERUPT_DMG, '@ERUPT_R@': '%.1f' % ERUPT_R, '@ADD_LIFE@': '%.1f' % ADD_LIFE,
        '@RIFT_DMG@': '%.1f' % RIFT_DMG, '@RIFT_K@': '%.2f' % RIFT_K, '@RIFT_R@': '%.1f' % RIFT_R,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@TOSSFX@': _fx('Abilities', 'Spells', 'NightElf', 'Cyclone', 'CycloneTarget.mdl'),
        '@TORNADOFX@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
        '@RAINFX@': _fx('Abilities', 'Spells', 'Demon', 'RainOfFire', 'RainOfFireTarget.mdl'),
        '@FELBOOM@': _fx('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl'),
        '@BIGBOOM@': _fx('Objects', 'Spawnmodels', 'Other', 'NeutralBuildingExplosion', 'NeutralBuildingExplosion.mdl'),
        '@RIFTFX@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
        '@SHELL@': _fx('Abilities', 'Spells', 'Undead', 'AntiMagicShell', 'AntiMagicShell.mdl'),
        '@PACT@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
        '@DND@': _fx('Abilities', 'Spells', 'Undead', 'DeathandDecay', 'DeathandDecayTarget.mdl'),
        '@DECAY@': _fx('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl'),
        '@COILHIT@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
        '@VAMPFX@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
        '@HOWL@': _fx('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlCaster.mdl'),
        '@TERROR@': _fx('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlTarget.mdl'),
        '@BRFX@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilMissile.mdl'),
        '@WIN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
