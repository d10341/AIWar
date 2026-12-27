"""Ysera the Dreamer (H0YS), reworked 2026-12-08 (batch 1 of the hero upgrades: a solo hero with a trial).  heroes4.py
carries her model and Hall of Legends button; this module holds her spells, her innates, the trial of the Emerald
Nightmare and its trophy.  Old kit (breath of fire, sleep, healing wave, tranquility with the game's numbers) is gone.

Innate Dreamer (A1Y1, creep Evasion at 0% for the icon):
  * Drowsy: every spell of hers makes the enemies it touches Drowsy for DROWSY_T s (dummy Slow A1Y2: DROWSY_MOVE
    slower movement and attacks); her spells deal DROWSY_K more to Drowsy (slowed) enemies.
  * Her hit on a sleeping enemy (the one that wakes it) deals WAKE_K more.
  * Dream Shelter: a blow that would kill her sends her into the Dream instead - SHELTER_T s invulnerable and
    SHELTER_HEAL of her life back; once every SHELTER_CD s (SHELTER_CD_AW as the Awakened).
Spells (Q/W/E 3 levels, R 1), all Channel so the numbers are hers:
  Q Emerald Breath (A0Y1, point): Q_DELAY s later Q_DMG + Q_K x intelligence to every enemy within Q_R.
  W Dream Fog (A0Y2, point): every enemy within W_R sleeps W_SLEEP s (heroes W_HERO) - dummy Sleep A1Y3.
  E Emerald Blossom (A0Y3, no target): heals her E_HEAL + E_K x intelligence over E_TIME s; healing past her full life
    bursts as damage to the enemies within E_BURST_R (every second).  The AI casts it when hurt.
  R Awakening (A0Y4, no target): R_DMG + R_K x intelligence to every enemy within R_R, who sleep R_SLEEP s (heroes
    R_HERO); then R_TIME s of free spells and half cooldowns (BlzSetUnitAbilityManaCost / Cooldown on Q/W/E).
Level 10 - the trial of the Emerald Nightmare: a warning, then the four Dragons of Nightmare one after another
(Ysondre, Lethon, Emeriss, Taerar - the green dragon model, tinted).  All breathe Noxious Breath on her spot and lay a
Seeping Fog that puts her to sleep.  Ysondre: a lightning wave, demented druids at 75/50/25%.  Lethon: a shadow whirl
around him; at 66/33% he pulls Ysera to him and spirit shades drift to him to heal him.  Emeriss: Volatile Infection
(damage over time) and bursting mushrooms.  Taerar: arcane blasts that knock back; at 66/33% he hides and splits into
three shades.  Only Ysera can hurt the dragons and Taerar's shades (a computer player: any of its units).  If Ysera
dies, runs more than FAR_R away for FAR_TIME s, or TRIAL_TIME s pass, the Nightmare withdraws and returns REST s
later - the dragons already beaten stay beaten.  Win: Ysera the Awakened - Drowsy spreads to the nearest other enemy,
Dream Shelter every SHELTER_CD_AW s, and the Emerald Dreamheart (I1S1).
"""
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

HERO, DUMMY = 'H0YS', 'h0I0'
Q, W, E, R = 'A0Y1', 'A0Y2', 'A0Y3', 'A0Y4'
INNATE, DROWSY, SLEEP = 'A1Y1', 'A1Y2', 'A1Y3'
HEART_INT, HEART_HP, HEART_ARM, HEART_MS = 'A1Y5', 'A1Y6', 'A1Y7', 'A1Y8'
HEART = 'I1S1'
YSONDRE, LETHON, EMERISS, TAERAR, SHADE, SPIRIT, DRUID = 'n1Y1', 'n1Y2', 'n1Y3', 'n1Y4', 'n1Y5', 'n1Y6', 'n1Y7'

# ---- numbers
DROWSY_T, DROWSY_MOVE, DROWSY_K, SPREAD_R, WAKE_K = 4.0, 0.20, 0.25, 400.0, 0.50
SHELTER_T, SHELTER_HEAL, SHELTER_CD, SHELTER_CD_AW = 2.0, 0.25, 120, 60
Q_DMG, Q_K, Q_R, Q_RANGE, Q_DELAY, Q_CD, Q_MANA = (300, 450, 600), 1.5, 300.0, 900.0, 0.3, 8, (90, 100, 110)
W_SLEEP, W_HERO, W_R, W_RANGE, W_CD, W_MANA = (2.0, 2.5, 3.0), (1.0, 1.25, 1.5), 300.0, 900.0, 14, 100
E_HEAL, E_K, E_TIME, E_TICKS, E_BURST_R, E_CD, E_MANA = (250, 400, 550), 2.0, 4.0, 16, 350.0, 12, (75, 90, 105)
R_DMG, R_K, R_R, R_SLEEP, R_HERO, R_TIME, R_CDK, R_CD, R_MANA = 500.0, 3.0, 900.0, 2.0, 1.0, 12.0, 0.5, 100, 200
WARN, REST, FAR_R, FAR_TIME, TRIAL_TIME, NEXT_T = 10.0, 120.0, 2500.0, 15.0, 300.0, 3.0
DRAGON_ARM, DRAGON_DMG, DRAGON_CD = 5, (70, 80), 1.8
# (id, name, life, tint)
DRAGONS = [(YSONDRE, 'Ysondre', 3000, (170, 255, 210)), (LETHON, 'Lethon', 3200, (150, 110, 210)),
           (EMERISS, 'Emeriss', 3400, (190, 210, 90)), (TAERAR, 'Taerar', 3600, (200, 160, 255))]
BREATH_EVERY, BREATH_DELAY, BREATH_DMG, BREATH_R, POISON_DPS, POISON_T = 10, 1.5, 200.0, 300.0, 30.0, 5.0
FOG_EVERY, FOG_OFFSET, FOG_DELAY, FOG_R = 16, 8, 1.5, 250.0
FOG_SLEEP, FOG_HERO, FOG_LOCK = 3.0, 1.5, 1.0             # Seeping Fog: she cannot be woken for FOG_LOCK s
WAVE_EVERY, WAVE_N, WAVE_STEP, WAVE_R, WAVE_DELAY, WAVE_DMG = 8, 8, 150.0, 150.0, 1.0, 250.0
DRUID_HP, DRUID_DMG, DRUID_LIFE = 600, (28, 34), 60.0
WHIRL_EVERY, WHIRL_DMG, WHIRL_R = 6, 150.0, 600.0
SPIRITS, SPIRIT_HEAL, SPIRIT_HP, SPIRIT_MS, SPIRIT_DIST = 3, 250, 200, 150, 700.0
INFECT_EVERY, INFECT_DPS, INFECT_T = 9, 40.0, 6.0
SHROOM_EVERY, SHROOM_N, SHROOM_DELAY, SHROOM_DMG, SHROOM_R = 6, 2, 2.5, 250.0, 200.0
BLAST_EVERY, BLAST_DELAY, BLAST_DMG, BLAST_R, BLAST_PUSH = 7, 1.0, 200.0, 350.0, 300.0
SHADES, SHADE_HP, SHADE_DMG, HIDE_MAX = 3, 1000, (40, 45), 30.0
# the Emerald Dreamheart: as strong as Azshara's Font of Power, for a caster
HEART_STATS = (50, 1500, 12, 60)                          # intelligence, life, armor, speed
HEART_MANA, HEART_VAMP, HEART_SPELL = 4.0, 0.20, 0.25     # mana a second, spell vamp, her spells
# Sleep levels: W 1-3, Awakening, Seeping Fog: (duration, hero duration, cannot be woken for)
# a sleep starts with a short hold in which damage does not wake the sleeper (field Usl1). 0 there is not "none" but
# "for ever": until 2026-12-26 heroes hit by Dream Fog or Awakening stood still for good after they woke up
NO_LOCK = 0.01
SLEEPS = ([(W_SLEEP[i], W_HERO[i], NO_LOCK) for i in range(3)] +
          [(R_SLEEP, R_HERO, NO_LOCK), (FOG_SLEEP, FOG_HERO, FOG_LOCK)])

STATS = [('ustr', 0, 19), ('uagi', 0, 16), ('uint', 0, 27), ('ustp', 2, 2.0), ('uagp', 2, 1.5), ('uinp', 2, 3.0),
         ('upra', 3, 'INT'), ('ua1b', 0, 4), ('udef', 0, 3)]
NAME, PROPER, AW_NAME, AW_PROPER = 'Aspect of Dreams', 'Ysera', 'Awakened Aspect', 'Ysera the Awakened'
BLURB = ('Ysera the Dreamer, Aspect of the green dragonflight: she lulls her enemies into the Dream, heals herself with '
         'its bloom and slips into it when death comes.|n|nInnate: Dreamer (Drowsy, Dream Shelter).|nLevel 10: the '
         'trial of the Emerald Nightmare.')

CD = '|n|n|cffffcc00Cooldown:|r %d seconds.'
INT_LINE = '|n|n|cff99ccffGrows with Intelligence.|r'
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'


def spells():
    """her four learnable spells: (id, base, x, key, name, art, levels, mana, cd, tips, fields)"""
    return [
        (Q, 'ANcl', 0, 'Q', 'Emerald Breath', P + 'BTNCorrosiveBreath.blp', 3, list(Q_MANA), [Q_CD] * 3,
         ['Ysera breathes the green fire of the Dream at the target area: %.1f seconds later every enemy within %d '
          'takes %d damage plus %.1f times her intelligence and grows Drowsy.' % (Q_DELAY, Q_R, Q_DMG[i], Q_K)
          + INT_LINE + CD % Q_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'breathoffire', 'aare': Q_R,
          'aran': Q_RANGE, 'aani': 'spell'}),
        (W, 'ANcl', 1, 'W', 'Dream Fog', P + 'BTNSleep.blp', 3, [W_MANA] * 3, [W_CD] * 3,
         ['A fog of the Dream settles on the target area: every enemy within %d falls asleep for %.1f seconds '
          '(heroes %.2g) and grows Drowsy. Damage wakes them, and her hit that wakes one deals %d%% more.'
          % (W_R, W_SLEEP[i], W_HERO[i], WAKE_K * 100) + CD % W_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'cloudoffog', 'aare': W_R,
          'aran': W_RANGE, 'aani': 'spell'}),
        (E, 'ANcl', 2, 'E', 'Emerald Blossom', P + 'BTNRejuvenation.blp', 3, list(E_MANA), [E_CD] * 3,
         ['The Emerald Dream blossoms around her: she heals %d plus %.1f times her intelligence over %d seconds. '
          'Healing past her full life bursts out as damage to the enemies within %d.'
          % (E_HEAL[i], E_K, E_TIME, E_BURST_R) + INT_LINE + CD % E_CD for i in range(3)],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'rejuvination', 'aani': 'spell'}),
        (R, 'ANcl', 3, 'R', 'Awakening', P + 'BTNTranquility.blp', 1, [R_MANA], [R_CD],
         ['A wave of the Dream rolls out from her: %d damage plus %d times her intelligence to every enemy within %d, '
          'who fall asleep for %d seconds (heroes %d). For %d seconds after, her spells cost no mana and their '
          'cooldowns are halved.' % (R_DMG, R_K, R_R, R_SLEEP, R_HERO, R_TIME) + INT_LINE + CD % R_CD],
         {'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'tranquility', 'aani': 'spell'}),
    ]


INNATE_TIP = ('Drowsy: her spells make the enemies they touch Drowsy for %d seconds (%d%% slower movement and attacks) '
              'and deal %d%% more to Drowsy enemies. Her hit that wakes a sleeping enemy deals %d%% more.|n'
              'Dream Shelter: a blow that would kill her sends her into the Dream instead - %d seconds untouchable and '
              '%d%% of her life back. Once every %d seconds.|n'
              'Level 10: the trial of the Emerald Nightmare.'
              % (DROWSY_T, DROWSY_MOVE * 100, DROWSY_K * 100, WAKE_K * 100, SHELTER_T, SHELTER_HEAL * 100, SHELTER_CD))

# (id, base, name, levels, {field: [per level] or value})
NEW_ABILITIES = [
    (INNATE, 'ACev', 'Dreamer', 1, {
        'Eev1': [0.0], 'aart': P + 'BTNCloudOfFog.blp', 'abpx': 1, 'abpy': 1, 'atp1': ['Dreamer'],
        'aub1': [INNATE_TIP]}),
    (DROWSY, 'Aslo', 'Ysera (Drowsy)', 1, {
        'Slo1': [DROWSY_MOVE], 'Slo2': [DROWSY_MOVE], 'adur': [DROWSY_T], 'ahdu': [DROWSY_T], 'aran': [99999.0],
        'amcs': [0], 'acdn': [0.0], 'acas': [0.0], 'atar': [UNIT_TARGET]}),
    (SLEEP, 'AUsl', 'Ysera (sleep)', len(SLEEPS), {
        'Usl1': [s[2] for s in SLEEPS], 'adur': [s[0] for s in SLEEPS], 'ahdu': [s[1] for s in SLEEPS],
        'aran': [99999.0] * len(SLEEPS), 'amcs': [0] * len(SLEEPS), 'acdn': [0.0] * len(SLEEPS),
        'acas': [0.0] * len(SLEEPS), 'amsp': 5000, 'atar': [UNIT_TARGET] * len(SLEEPS)}),
    (HEART_INT, 'AIa1', 'Emerald Dreamheart (intelligence)', 1, {'Iint': [HEART_STATS[0]], 'Iagi': [0], 'Istr': [0]}),
    (HEART_HP, 'AIlf', 'Emerald Dreamheart (life)', 1, {'Ilif': [HEART_STATS[1]]}),
    (HEART_ARM, 'AId1', 'Emerald Dreamheart (armor)', 1, {'Idef': [HEART_STATS[2]]}),
    (HEART_MS, 'AIms', 'Emerald Dreamheart (speed)', 1, {'Imvb': [HEART_STATS[3]]}),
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
    missile = B1.join(('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl'))
    return [
        ('unam', 3, NAME), ('upro', 3, PROPER), ('utip', 3, 'Hire |cffffcc00Ysera|r'), ('utub', 3, BLURB),
        ('umdl', 3, model), ('usca', 1, 1.0), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join((Q, W, E, R))), ('uabi', 3, 'AInv,' + INNATE), ('ufoo', 0, 5),
        ('urac', 3, 'nightelf'), ('usnd', 3, 'Jaina'), ('ua1m', 3, missile), ('ubpx', 0, 3), ('ubpy', 0, 2)] + STATS


def _creep(name, hp, dmg, tint, extra):
    lo, hi = dmg
    r, g, b = tint
    return [('unam', 3, name), ('utip', 3, name), ('uabi', 3, ''), ('upgr', 3, ''), ('uhpm', 0, hp), ('uhpr', 2, 0.0),
            ('ua1b', 0, lo - 1), ('ua1d', 0, 1), ('ua1s', 0, hi - lo + 1), ('uclr', 0, r), ('uclg', 0, g),
            ('uclb', 0, b), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('uacq', 2, 900.0),
            ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1)] + extra


def units():
    out = []
    for uid, name, hp, tint in DRAGONS:
        out.append(('ngrd', uid, _creep(name, hp, DRAGON_DMG, tint, [
            ('ides', 3, 'A Dragon of Nightmare. It comes to try Ysera at level 10.'), ('umpm', 0, 0),
            ('ua1c', 2, DRAGON_CD), ('udef', 0, DRAGON_ARM), ('usca', 1, 1.6), ('ulev', 0, 10)])))
    out.append(('ngrd', SHADE, _creep('Shade of Taerar', SHADE_HP, SHADE_DMG, DRAGONS[3][3], [
        ('ides', 3, 'A shade of Taerar. Only Ysera can hurt it.'), ('umpm', 0, 0), ('udef', 0, 2), ('usca', 1, 1.0),
        ('ulev', 0, 6)])))
    out.append(('ushd', SPIRIT, _creep('Spirit Shade', SPIRIT_HP, (1, 1), (170, 120, 255), [
        ('ides', 3, 'It drifts to Lethon to heal him.'), ('umvs', 0, SPIRIT_MS), ('usca', 1, 1.2)])))
    out.append(('edoc', DRUID, _creep('Demented Druid', DRUID_HP, DRUID_DMG, (150, 255, 170), [
        ('ides', 3, 'A druid lost to the Nightmare.'), ('udef', 0, 2)])))
    return out


def w3t_entries():
    lines = ['+%d intelligence' % HEART_STATS[0], '+%d hit points' % HEART_STATS[1], '+%d armor' % HEART_STATS[2],
             '+%d movement speed' % HEART_STATS[3], '+%d mana per second' % HEART_MANA,
             'Carried by Ysera: her spells deal and heal %d%% more and heal her for %d%% of their damage'
             % (HEART_SPELL * 100, HEART_VAMP * 100)]
    body = '|n'.join(lines)
    name = 'Emerald Dreamheart'
    return [('ofro', HEART, [
        ('unam', 3, '|cff60ff60%s|r' % name), ('utip', 3, '|cff60ff60%s|r' % name),
        ('utub', 3, body + '|n|cff60ff60Won from the Emerald Nightmare by Ysera the Awakened.|r'), ('ides', 3, body),
        ('iabi', 3, ','.join((HEART_INT, HEART_HP, HEART_ARM, HEART_MS))), ('iico', 3, P + 'BTNEnchantedGemstone.blp'),
        ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
        ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
        ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)])]


LINES = {
    'warn': 'Mother of Dreams... the Dream has soured, and we have drunk deep of it. Soon you will drink too.',
    'come0': 'The storm of the Nightmare breaks over you, mother! Wake - or never wake again!',
    'come1': 'Your shadow answers to me now, Ysera. Come and meet it.',
    'come2': 'Breathe deep, mother. The rot is sweet, and it is everywhere.',
    'come3': 'Which of us is real? Which is the dream? Guess wrong and sleep forever!',
    'fall0': 'The storm... is quiet... forgive me, mother...',
    'fall1': 'The shadows... let go of me... at last...',
    'fall2': 'The rot... falls away... I remember the green...',
    'fall3': 'All of me... every shade... silent now...',
    'druids': 'Rise, sleepers! Your mother has forsaken the Dream!',
    'pull': 'Come closer, mother. Let my shades feed on what is left of you.',
    'infect': 'Let the sickness bloom in you!',
    'shades': 'Strike, then! Strike at shadows!',
    'withdraw': 'Sleep a while, mother. The Nightmare is patient.',
    'ascend': 'The Nightmare is broken. I am awake - and the Dream wakes with me.',
}

GLOBALS = '''    // ---- Ysera (ysera.py)
    hashtable YS_HT = null
    group YS_G = null
    group YS_Adds = null
    boolean YS_Spell = false
    trigger YS_TrgBoss = null
    real YS_Clock = 0.0
    unit YS_Cur = null
    integer YS_CountN = 0
    integer YS_N = 0
    integer array YS_PK
    unit array YS_PC
    real array YS_PX
    real array YS_PY
    real array YS_PT
    integer array YS_PL
    effect array YS_PF
    integer YS_KN = 0
    unit array YS_KU
    real array YS_KX
    real array YS_KY
    integer array YS_KS
    player YS_TestP = null
    integer YS_TestMode = 0
'''

JASS = r'''//===========================================================================
//  Ysera the Dreamer (ysera.py): Dreamer, her spells, the trial of the Emerald Nightmare
//  hero keys (YS_HT): 0 trial state (0 none, 1 warning, 2 fight, 3 resting, 4 ceremony, 5 Awakened, 6 pending
//    ceremony, 7 between dragons), 1 state clock, 2 dragon, 3 far clock, 4 fight ticks, 5 lines said (bits),
//    6 dragon index (kept between tries), 7 trial time left, 9 poison left, 10 infection left, 11 Taerar hidden,
//    20 Dream Shelter ready at (YS_Clock), 21 Dream Shelter ends at, 22 Awakening ends at, 23 blossom ticks left,
//    24 blossom heal a tick, 25 blossom overflow, 26/27 Awakened effects, 28 blossom effect, 29 Awakening effect,
//    30 Awakening costs on
//  dragon / add keys: 50 Ysera
//  pending list (YS_P*): kind 0 an effect only, 1 Emerald Breath, 2 Noxious Breath, 3 lightning wave,
//    4 mushroom, 5 arcane blast, 6 Seeping Fog
//===========================================================================
function YS_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function YS_IsAI takes unit h returns boolean
    return GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER
endfunction

function YS_AW takes unit h returns boolean
    return LoadInteger(YS_HT, GetHandleId(h), 0) == 5
endfunction

function YS_Int takes unit h returns real
    return I2R(GetHeroInt(h, true))
endfunction

// her spells: the Emerald Dreamheart
function YS_SpellK takes unit h returns real
    if UnitHasItemOfTypeBJ(h, '@HEART@') then
        return 1.0 + @HEART_SPELL@
    endif
    return 1.0
endfunction

function YS_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function YS_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

function YS_SayD takes unit u, string who, string s returns nothing
    call Msg("|cff60ff60" + who + ":|r \"" + s + "\"")
    call YS_Float(u, s, 96, 255, 96)
endfunction

function YS_SayY takes unit u, string s returns nothing
    call Msg("|cff80ffc0Ysera:|r \"" + s + "\"")
    call YS_Float(u, s, 128, 255, 192)
endfunction

// a dummy of player p casts id (level lv) on u
function YS_Cast takes player p, unit u, integer id, integer lv, string ord returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, id)
    call SetUnitAbilityLevel(d, id, lv)
    call IssueTargetOrder(d, ord, u)
    set d = null
endfunction

// Drowsy on u; as the Awakened it spreads to the nearest other enemy within SPREAD_R
function YS_Drowse takes unit c, unit u returns nothing
    local group g
    local unit v
    local unit best = null
    local real bd = 99999999.0
    local real dx
    local real dy
    call YS_Cast(GetOwningPlayer(c), u, '@DROWSY@', 1, "slow")
    if YS_AW(c) then
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(u), GetUnitY(u), @SPREAD_R@, null)
        loop
            set v = FirstOfGroup(g)
            exitwhen v == null
            call GroupRemoveUnit(g, v)
            if v != u and YS_Foe(v, GetOwningPlayer(c)) and GetUnitAbilityLevel(v, 'Bslo') == 0 then
                set dx = GetUnitX(v) - GetUnitX(u)
                set dy = GetUnitY(v) - GetUnitY(u)
                if dx * dx + dy * dy < bd then
                    set bd = dx * dx + dy * dy
                    set best = v
                endif
            endif
        endloop
        call DestroyGroup(g)
        if best != null then
            call YS_Cast(GetOwningPlayer(c), best, '@DROWSY@', 1, "slow")
        endif
        set g = null
        set best = null
    endif
endfunction

// her spell damage: more to Drowsy (slowed) enemies
function YS_Hit takes unit c, unit u, real d returns nothing
    if GetUnitAbilityLevel(u, 'Bslo') > 0 then
        set d = d * (1.0 + @DROWSY_K@)
    endif
    set YS_Spell = true
    call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    set YS_Spell = false
endfunction

// d to every foe of c within r of (x, y); Ysera makes them Drowsy; sleep level sl (0 none); push (0 none)
function YS_Area takes unit c, real x, real y, real r, real d, integer sl, real push returns integer
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    local real a
    local boolean ys = GetUnitTypeId(c) == '@HERO@'
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if YS_Foe(u, GetOwningPlayer(c)) then
            if d > 0.0 then
                if ys then
                    call YS_Hit(c, u, d)
                else
                    call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                endif
            endif
            set n = n + 1
            if GetWidgetLife(u) > 0.405 then
                if ys then
                    call YS_Drowse(c, u)
                endif
                if sl > 0 then
                    call YS_Cast(GetOwningPlayer(c), u, '@SLEEP@', sl, "sleep")
                endif
                if push > 0.0 and YS_KN < 60 then
                    set a = Atan2(GetUnitY(u) - y, GetUnitX(u) - x)
                    set YS_KU[YS_KN] = u
                    set YS_KX[YS_KN] = push / 8.0 * Cos(a)
                    set YS_KY[YS_KN] = push / 8.0 * Sin(a)
                    set YS_KS[YS_KN] = 8
                    set YS_KN = YS_KN + 1
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return n
endfunction

function YS_Add takes integer kind, unit c, real x, real y, real t, integer lv, effect f returns nothing
    if YS_N >= 100 then
        call DestroyEffect(f)
        return
    endif
    set YS_PK[YS_N] = kind
    set YS_PC[YS_N] = c
    set YS_PX[YS_N] = x
    set YS_PY[YS_N] = y
    set YS_PT[YS_N] = t
    set YS_PL[YS_N] = lv
    set YS_PF[YS_N] = f
    set YS_N = YS_N + 1
endfunction

function YS_Land takes integer i returns nothing
    local unit c = YS_PC[i]
    local real x = YS_PX[i]
    local real y = YS_PY[i]
    local integer lv = YS_PL[i]
    local integer kind = YS_PK[i]
    local unit h
    call DestroyEffect(YS_PF[i])
    if kind == 0 or GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 then
        // an effect only, or the caster is gone (a dragon withdrew): no damage
        set c = null
        return
    endif
    if kind == 1 then
        call YS_Fx("@ACID@", x, y, 2.2, 255, 255, 255)
        call YS_Fx("@BREATHFX@", x, y, 3.0, 255, 255, 255)
        call YS_Area(c, x, y, @Q_R@, (@Q0@ + @Q1@ * lv + @Q_K@ * YS_Int(c)) * YS_SpellK(c), 0, 0.0)
    elseif kind == 2 then
        call YS_Fx("@BREATHFX@", x, y, 3.0, 120, 255, 100)
        call YS_Fx("@ACID@", x, y, 2.0, 160, 255, 120)
        call YS_Area(c, x, y, @BREATH_R@, @BREATH_DMG@, 0, 0.0)
        set h = LoadUnitHandle(YS_HT, GetHandleId(c), 50)
        if h != null and GetWidgetLife(h) > 0.405 and IsUnitInRangeXY(h, x, y, @BREATH_R@) then
            call SaveReal(YS_HT, GetHandleId(h), 9, @POISON_T@)
        endif
    elseif kind == 3 then
        call YS_Fx("@BOLT@", x, y, 1.0, 255, 255, 255)
        call YS_Area(c, x, y, @WAVE_R@, @WAVE_DMG@, 0, 0.0)
    elseif kind == 4 then
        call YS_Fx("@ACID@", x, y, 2.0, 200, 220, 90)
        call YS_Fx("@PLAGUE@", x, y, 1.0, 255, 255, 255)
        call YS_Area(c, x, y, @SHROOM_R@, @SHROOM_DMG@, 0, 0.0)
    elseif kind == 5 then
        call YS_Fx("@ARCANE@", x, y, 2.5, 255, 255, 255)
        call YS_Fx("@POOF@", x, y, 1.5, 200, 160, 255)
        call YS_Area(c, x, y, @BLAST_R@, @BLAST_DMG@, 0, @BLAST_PUSH@)
    else
        call YS_Fx("@SLEEPFX@", x, y, 2.0, 170, 120, 255)
        call YS_Fx("@FOGFX@", x, y, 1.0, 170, 120, 255)
        call YS_Area(c, x, y, @FOG_R@, 0.0, 5, 0.0)
    endif
    set c = null
    set h = null
endfunction

// 0.05 s: the clock, the pending strikes and the knockbacks
function YS_Fast takes nothing returns nothing
    local integer i = 0
    local real x
    local real y
    set YS_Clock = YS_Clock + 0.05
    loop
        exitwhen i >= YS_N
        set YS_PT[i] = YS_PT[i] - 0.05
        if YS_PT[i] <= 0.0 then
            call YS_Land(i)
            set YS_N = YS_N - 1
            set YS_PK[i] = YS_PK[YS_N]
            set YS_PC[i] = YS_PC[YS_N]
            set YS_PX[i] = YS_PX[YS_N]
            set YS_PY[i] = YS_PY[YS_N]
            set YS_PT[i] = YS_PT[YS_N]
            set YS_PL[i] = YS_PL[YS_N]
            set YS_PF[i] = YS_PF[YS_N]
            set YS_PC[YS_N] = null
            set YS_PF[YS_N] = null
        else
            set i = i + 1
        endif
    endloop
    set i = 0
    loop
        exitwhen i >= YS_KN
        set x = GetUnitX(YS_KU[i]) + YS_KX[i]
        set y = GetUnitY(YS_KU[i]) + YS_KY[i]
        set YS_KS[i] = YS_KS[i] - 1
        if GetWidgetLife(YS_KU[i]) > 0.405 and not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            call SetUnitX(YS_KU[i], x)
            call SetUnitY(YS_KU[i], y)
        else
            set YS_KS[i] = 0
        endif
        if YS_KS[i] <= 0 then
            set YS_KN = YS_KN - 1
            set YS_KU[i] = YS_KU[YS_KN]
            set YS_KX[i] = YS_KX[YS_KN]
            set YS_KY[i] = YS_KY[YS_KN]
            set YS_KS[i] = YS_KS[YS_KN]
            set YS_KU[YS_KN] = null
        else
            set i = i + 1
        endif
    endloop
endfunction

//---------------------------------------------------------------- spells
@COSTS@
function YS_CastQ takes unit c returns nothing
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real a = Atan2(y - GetUnitY(c), x - GetUnitX(c))
    local real d = SquareRoot((x - GetUnitX(c)) * (x - GetUnitX(c)) + (y - GetUnitY(c)) * (y - GetUnitY(c)))
    local integer i = 1
    local effect f = AddSpecialEffect("@MARKER@", x, y)
    call BlzSetSpecialEffectScale(f, @Q_R@ / 100.0)
    call BlzSetSpecialEffectColor(f, 80, 255, 120)
    call YS_Add(1, c, x, y, @Q_DELAY@, GetUnitAbilityLevel(c, '@Q@'), f)
    // the green fire along the way
    loop
        exitwhen i > 5
        call YS_Fx("@BREATHFX@", GetUnitX(c) + d * i / 5.0 * Cos(a), GetUnitY(c) + d * i / 5.0 * Sin(a), 1.2 + 0.3 * i, 255, 255, 255)
        set i = i + 1
    endloop
    set f = null
endfunction

function YS_CastW takes unit c returns nothing
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local effect f = AddSpecialEffect("@FOGFX@", x, y)
    call BlzSetSpecialEffectScale(f, @W_R@ / 200.0)
    call BlzSetSpecialEffectColor(f, 140, 255, 170)
    call YS_Add(0, c, x, y, 3.0, 0, f)
    call YS_Fx("@SLEEPFX@", x, y, 2.0, 140, 255, 170)
    call YS_Area(c, x, y, @W_R@, 0.0, GetUnitAbilityLevel(c, '@W@'), 0.0)
    set f = null
endfunction

function YS_CastE takes unit c returns nothing
    local integer k = GetHandleId(c)
    local integer lv = GetUnitAbilityLevel(c, '@E@')
    local real h = (@E0@ + @E1@ * lv + @E_K@ * YS_Int(c)) * YS_SpellK(c)
    call SaveInteger(YS_HT, k, 23, @E_TICKS@)
    call SaveReal(YS_HT, k, 24, h / @E_TICKS_R@)
    call SaveReal(YS_HT, k, 25, 0.0)
    if LoadEffectHandle(YS_HT, k, 28) == null then
        call SaveEffectHandle(YS_HT, k, 28, AddSpecialEffectTarget("@REJUV@", c, "origin"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@BLOOM@", c, "origin"))
    call YS_Float(c, "+" + I2S(R2I(h)), 120, 255, 150)
endfunction

function YS_CastR takes unit c returns nothing
    local integer k = GetHandleId(c)
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer i = 0
    local real a
    loop
        exitwhen i >= 16
        set a = i * 0.3927
        call YS_Fx("@BREATHFX@", x + 300.0 * Cos(a), y + 300.0 * Sin(a), 1.6, 255, 255, 255)
        call YS_Fx("@BREATHFX@", x + 600.0 * Cos(a), y + 600.0 * Sin(a), 1.8, 255, 255, 255)
        call YS_Fx("@BREATHFX@", x + 850.0 * Cos(a), y + 850.0 * Sin(a), 2.0, 255, 255, 255)
        set i = i + 1
    endloop
    call YS_Fx("@AWAKEN@", x, y, 2.0, 140, 255, 170)
    call YS_Area(c, x, y, @R_R@, (@R_DMG@ + @R_K@ * YS_Int(c)) * YS_SpellK(c), 4, 0.0)
    call SaveReal(YS_HT, k, 22, YS_Clock + @R_TIME@)
    if not LoadBoolean(YS_HT, k, 30) then
        call YS_Costs(c, true)
        call SaveEffectHandle(YS_HT, k, 29, AddSpecialEffectTarget("@TRANQ@", c, "origin"))
    endif
endfunction

function YS_OnSpell takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if GetUnitTypeId(c) == '@HERO@' then
        if id == '@Q@' then
            call YS_CastQ(c)
        elseif id == '@W@' then
            call YS_CastW(c)
        elseif id == '@E@' then
            call YS_CastE(c)
        elseif id == '@R@' then
            call YS_CastR(c)
        endif
    endif
    set c = null
endfunction

//---------------------------------------------------------------- damage
function YS_Boss takes unit u returns boolean
    local integer t = GetUnitTypeId(u)
    return t == '@YSONDRE@' or t == '@LETHON@' or t == '@EMERISS@' or t == '@TAERAR@' or t == '@SHADE@'
endfunction

function YS_OnDamaging takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local unit h
    // the Dragons of Nightmare and Taerar's shades: only Ysera hurts them (a computer player: any of its units)
    if YS_Boss(v) then
        set h = LoadUnitHandle(YS_HT, GetHandleId(v), 50)
        if h == null or not (s == h or (YS_IsAI(h) and GetOwningPlayer(s) == GetOwningPlayer(h))) then
            call BlzSetEventDamage(0.0)
            set s = null
            set v = null
            set h = null
            return
        endif
        set h = null
    endif
    // her hit that wakes a sleeper
    if GetUnitTypeId(s) == '@HERO@' and GetUnitAbilityLevel(v, 'BUsl') > 0 and IsUnitEnemy(v, GetOwningPlayer(s)) then
        call BlzSetEventDamage(GetEventDamage() * (1.0 + @WAKE_K@))
        call DestroyEffect(AddSpecialEffectTarget("@SLEEPFX@", v, "overhead"))
    endif
    set s = null
    set v = null
endfunction

// Dream Shelter, and the Dreamheart's spell vamp
function YS_OnDamaged takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = BlzGetEventDamageTarget()
    local integer k
    local real cd = @SHELTER_CD@
    if YS_Spell and GetUnitTypeId(s) == '@HERO@' and GetEventDamage() > 0.0 and UnitHasItemOfTypeBJ(s, '@HEART@') then
        call SetWidgetLife(s, GetWidgetLife(s) + GetEventDamage() * @HEART_VAMP@)
    endif
    if GetUnitTypeId(v) == '@HERO@' and not IsUnitIllusion(v) and GetEventDamage() > GetWidgetLife(v) - 0.405 and GetUnitAbilityLevel(v, '@INNATE@') > 0 then
        set k = GetHandleId(v)
        if YS_Clock >= LoadReal(YS_HT, k, 20) then
            if YS_AW(v) then
                set cd = @SHELTER_CD_AW@
            endif
            call BlzSetEventDamage(0.0)
            call SaveReal(YS_HT, k, 20, YS_Clock + cd)
            call SaveReal(YS_HT, k, 21, YS_Clock + @SHELTER_T@)
            call SetUnitInvulnerable(v, true)
            call SetWidgetLife(v, GetWidgetLife(v) + BlzGetUnitMaxHP(v) * @SHELTER_HEAL@)
            call SetUnitVertexColor(v, 150, 255, 170, 120)
            call DestroyEffect(AddSpecialEffectTarget("@SHELTERFX@", v, "origin"))
            call DestroyEffect(AddSpecialEffectTarget("@BLOOM@", v, "origin"))
            call YS_Float(v, "Dream Shelter", 120, 255, 150)
        endif
    endif
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- the trial of the Emerald Nightmare
function YS_DragonId takes integer i returns integer
    if i == 0 then
        return '@YSONDRE@'
    elseif i == 1 then
        return '@LETHON@'
    elseif i == 2 then
        return '@EMERISS@'
    endif
    return '@TAERAR@'
endfunction

function YS_DragonName takes integer i returns string
    if i == 0 then
        return "Ysondre"
    elseif i == 1 then
        return "Lethon"
    elseif i == 2 then
        return "Emeriss"
    endif
    return "Taerar"
endfunction

function YS_ComeLine takes integer i returns string
    if i == 0 then
        return "@L_COME0@"
    elseif i == 1 then
        return "@L_COME1@"
    elseif i == 2 then
        return "@L_COME2@"
    endif
    return "@L_COME3@"
endfunction

function YS_FallLine takes integer i returns string
    if i == 0 then
        return "@L_FALL0@"
    elseif i == 1 then
        return "@L_FALL1@"
    elseif i == 2 then
        return "@L_FALL2@"
    endif
    return "@L_FALL3@"
endfunction

function YS_Spot takes unit h, real d returns location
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

// an add of the dragon e against Ysera h (life: timed life, 0 none)
function YS_AddUnit takes unit h, unit e, integer id, real x, real y, real life returns nothing
    local unit n = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), id, x, y, GetUnitFacing(e))
    call SaveUnitHandle(YS_HT, GetHandleId(n), 50, h)
    call GroupAddUnit(YS_Adds, n)
    call RemoveGuardPosition(n)
    if life > 0.0 then
        call UnitApplyTimedLife(n, 'BTLF', life)
    endif
    call YS_Fx("@ARRIVE@", GetUnitX(n), GetUnitY(n), 0.8, 120, 255, 150)
    if id == '@SPIRIT@' then
        call SetUnitVertexColor(n, 170, 120, 255, 200)
        call IssueTargetOrder(n, "move", e)
    else
        if id == '@SHADE@' then
            call SetUnitVertexColor(n, @TAERAR_RGB@, 150)
        endif
        call IssueTargetOrder(n, "attack", h)
    endif
    set n = null
endfunction

function YS_ClearEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if LoadUnitHandle(YS_HT, GetHandleId(u), 50) == YS_Cur then
        call GroupRemoveUnit(YS_Adds, u)
        call FlushChildHashtable(YS_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function YS_ClearAdds takes unit h returns nothing
    set YS_Cur = h
    call ForGroup(YS_Adds, function YS_ClearEach)
endfunction

function YS_CountEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == '@SHADE@' and GetWidgetLife(u) > 0.405 and LoadUnitHandle(YS_HT, GetHandleId(u), 50) == YS_Cur then
        set YS_CountN = YS_CountN + 1
    endif
    set u = null
endfunction

function YS_ShadeOffEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    if GetUnitTypeId(u) == '@SHADE@' and LoadUnitHandle(YS_HT, GetHandleId(u), 50) == YS_Cur then
        call YS_Fx("@POOF@", GetUnitX(u), GetUnitY(u), 1.0, 200, 160, 255)
        call GroupRemoveUnit(YS_Adds, u)
        call FlushChildHashtable(YS_HT, GetHandleId(u))
        call RemoveUnit(u)
    endif
    set u = null
endfunction

function YS_Spawn takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer i = LoadInteger(YS_HT, k, 6)
    local location l = YS_Spot(h, 500.0)
    local unit e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), YS_DragonId(i), GetLocationX(l), GetLocationY(l), GetUnitFacing(h) + 180.0)
    call SaveUnitHandle(YS_HT, GetHandleId(e), 50, h)
    call TriggerRegisterUnitEvent(YS_TrgBoss, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(YS_HT, k, 0, 2)
    call SaveUnitHandle(YS_HT, k, 2, e)
    call SaveReal(YS_HT, k, 3, 0.0)
    call SaveInteger(YS_HT, k, 4, 0)
    call SaveInteger(YS_HT, k, 5, 0)
    call SaveReal(YS_HT, k, 11, 0.0)
    call YS_Fx("@ARRIVE@", GetUnitX(e), GetUnitY(e), 1.6, 120, 255, 150)
    call YS_Fx("@FOGFX@", GetUnitX(e), GetUnitY(e), 1.5, 170, 120, 255)
    call PingMinimap(GetUnitX(e), GetUnitY(e), 4.0)
    call IssueTargetOrder(e, "attack", h)
    call YS_SayD(e, YS_DragonName(i), YS_ComeLine(i))
    call RemoveLocation(l)
    set l = null
    set e = null
endfunction

function YS_Start takes unit h, boolean again returns nothing
    local integer k = GetHandleId(h)
    call SaveReal(YS_HT, k, 7, @TRIAL_TIME@)
    if again then
        call Msg("|cff60ff60The Emerald Nightmare|r returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Ysera: dragon " + I2S(LoadInteger(YS_HT, k, 6) + 1) + " of 4, the rest within @TRIAL_I@ seconds. Only Ysera can wound them.")
    else
        call Msg("|cff60ff60The Emerald Nightmare|r comes for " + GetPlayerName(GetOwningPlayer(h)) + "'s Ysera: Ysondre, Lethon, Emeriss and Taerar, one after another, all within @TRIAL_I@ seconds. Only Ysera can wound them.")
    endif
    call YS_Spawn(h)
endfunction

function YS_Withdraw takes unit h, string why returns nothing
    local integer k = GetHandleId(h)
    local unit e = LoadUnitHandle(YS_HT, k, 2)
    if e != null and GetUnitTypeId(e) != 0 then
        call YS_SayD(e, YS_DragonName(LoadInteger(YS_HT, k, 6)), "@L_WITHDRAW@")
        call YS_Fx("@ARRIVE@", GetUnitX(e), GetUnitY(e), 1.6, 120, 255, 150)
        call FlushChildHashtable(YS_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call YS_ClearAdds(h)
    call RemoveSavedHandle(YS_HT, k, 2)
    call SaveReal(YS_HT, k, 9, 0.0)
    call SaveReal(YS_HT, k, 10, 0.0)
    call SaveReal(YS_HT, k, 11, 0.0)
    call SaveInteger(YS_HT, k, 0, 3)
    call SaveReal(YS_HT, k, 1, @REST@)
    call Msg("|cff60ff60The Emerald Nightmare withdraws|r (" + why + "). It returns for " + GetPlayerName(GetOwningPlayer(h)) + "'s Ysera in @REST_I@ seconds; the dragons she has beaten stay beaten.")
    set e = null
endfunction

function YS_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(YS_HT, k, 0, 4)
    call SaveReal(YS_HT, k, 1, 3.0)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call YS_Fx("@AWAKEN@", GetUnitX(h), GetUnitY(h), 2.5, 140, 255, 170)
    call YS_Fx("@BLOOMFX@", GetUnitX(h), GetUnitY(h), 2.0, 140, 255, 170)
    call YS_SayY(h, "@L_ASCEND@")
endfunction

function YS_Ascend takes unit h returns nothing
    local integer k = GetHandleId(h)
    local item it
    call SaveInteger(YS_HT, k, 0, 5)
    call BlzPauseUnitEx(h, false)
    call SetUnitInvulnerable(h, false)
    call BlzSetHeroProperName(h, "@AW_PROPER@")
    call BlzSetUnitName(h, "@AW_NAME@")
    if LoadEffectHandle(YS_HT, k, 26) == null then
        call SaveEffectHandle(YS_HT, k, 26, AddSpecialEffectTarget("@AWFX@", h, "hand left"))
        call SaveEffectHandle(YS_HT, k, 27, AddSpecialEffectTarget("@AWFX@", h, "hand right"))
    endif
    call DestroyEffect(AddSpecialEffectTarget("@AWAKEN@", h, "origin"))
    set it = CreateItem('@HEART@', GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cff60ff60The Emerald Nightmare is broken!|r " + GetPlayerName(GetOwningPlayer(h)) + "'s Ysera awakens as |cff60ff60Ysera the Awakened|r: Drowsy spreads to the nearest other enemy, Dream Shelter every @SHELTER_CD_AW_I@ seconds, and the Emerald Dreamheart.")
    set it = null
endfunction

function YS_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local unit h = LoadUnitHandle(YS_HT, GetHandleId(e), 50)
    local integer k
    local integer i
    call FlushChildHashtable(YS_HT, GetHandleId(e))
    if h != null and GetUnitTypeId(h) != 0 then
        set k = GetHandleId(h)
        set i = LoadInteger(YS_HT, k, 6)
        call YS_SayD(e, YS_DragonName(i), YS_FallLine(i))
        call YS_Fx("@ARRIVE@", GetUnitX(e), GetUnitY(e), 1.6, 120, 255, 150)
        call RemoveSavedHandle(YS_HT, k, 2)
        call YS_ClearAdds(h)
        call SaveReal(YS_HT, k, 9, 0.0)
        call SaveReal(YS_HT, k, 10, 0.0)
        call SaveReal(YS_HT, k, 11, 0.0)
        if i >= 3 then
            if GetWidgetLife(h) > 0.405 then
                call YS_Ceremony(h)
            else
                call SaveInteger(YS_HT, k, 0, 6)
            endif
        else
            call Msg("|cff60ff60" + YS_DragonName(i) + "|r falls (" + I2S(i + 1) + " of 4). The next Dragon of Nightmare comes for " + GetPlayerName(GetOwningPlayer(h)) + "'s Ysera.")
            call SaveInteger(YS_HT, k, 6, i + 1)
            call SaveInteger(YS_HT, k, 0, 7)
            call SaveReal(YS_HT, k, 1, @NEXT_T@)
        endif
    endif
    set e = null
    set h = null
endfunction

// Ysondre: demented druids
function YS_Druids takes unit h, unit e returns nothing
    local real a = GetRandomReal(0.0, 6.2832)
    call YS_AddUnit(h, e, '@DRUID@', GetUnitX(h) + 350.0 * Cos(a), GetUnitY(h) + 350.0 * Sin(a), @DRUID_LIFE@)
    call YS_AddUnit(h, e, '@DRUID@', GetUnitX(h) - 350.0 * Cos(a), GetUnitY(h) - 350.0 * Sin(a), @DRUID_LIFE@)
    call YS_SayD(e, "Ysondre", "@L_DRUIDS@")
endfunction

// Lethon: the shadow whirl
function YS_Whirl takes unit e returns nothing
    local integer i = 0
    local real a
    loop
        exitwhen i >= 10
        set a = i * 0.6283
        call YS_Fx("@SHADOW@", GetUnitX(e) + 250.0 * Cos(a), GetUnitY(e) + 250.0 * Sin(a), 1.5, 255, 255, 255)
        call YS_Fx("@SHADOW@", GetUnitX(e) + 500.0 * Cos(a + 0.3), GetUnitY(e) + 500.0 * Sin(a + 0.3), 1.5, 255, 255, 255)
        set i = i + 1
    endloop
    call YS_Area(e, GetUnitX(e), GetUnitY(e), @WHIRL_R@, @WHIRL_DMG@, 0, 0.0)
endfunction

// Lethon: he pulls her in, the spirit shades drift to him
function YS_Pull takes unit h, unit e returns nothing
    local real a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
    local integer j = 0
    call YS_Fx("@ARRIVE@", GetUnitX(h), GetUnitY(h), 1.0, 170, 120, 255)
    call SetUnitPosition(h, GetUnitX(e) + 250.0 * Cos(a), GetUnitY(e) + 250.0 * Sin(a))
    call YS_Fx("@ARRIVE@", GetUnitX(h), GetUnitY(h), 1.0, 170, 120, 255)
    loop
        exitwhen j >= @SPIRITS@
        set a = a + 2.0944
        call YS_AddUnit(h, e, '@SPIRIT@', GetUnitX(e) + @SPIRIT_DIST@ * Cos(a), GetUnitY(e) + @SPIRIT_DIST@ * Sin(a), 30.0)
        set j = j + 1
    endloop
    call YS_SayD(e, "Lethon", "@L_PULL@")
endfunction

// Taerar: hides among his shades
function YS_Hide takes unit h, unit e returns nothing
    local integer j = 0
    local real a = GetRandomReal(0.0, 6.2832)
    call SaveReal(YS_HT, GetHandleId(h), 11, @HIDE_MAX@)
    call SetUnitInvulnerable(e, true)
    call BlzPauseUnitEx(e, true)
    call SetUnitVertexColor(e, @TAERAR_RGB@, 50)
    call YS_Fx("@POOF@", GetUnitX(e), GetUnitY(e), 2.0, 200, 160, 255)
    loop
        exitwhen j >= @SHADES@
        call YS_AddUnit(h, e, '@SHADE@', GetUnitX(e) + 350.0 * Cos(a), GetUnitY(e) + 350.0 * Sin(a), 0.0)
        set a = a + 2.0944
        set j = j + 1
    endloop
    call YS_SayD(e, "Taerar", "@L_SHADES@")
endfunction

function YS_Unhide takes unit h, unit e returns nothing
    set YS_Cur = h
    call ForGroup(YS_Adds, function YS_ShadeOffEach)
    call SetUnitInvulnerable(e, false)
    call BlzPauseUnitEx(e, false)
    call SetUnitVertexColor(e, @TAERAR_RGB@, 255)
    call YS_Fx("@POOF@", GetUnitX(e), GetUnitY(e), 2.0, 200, 160, 255)
    call IssueTargetOrder(e, "attack", h)
endfunction

// 0.25 s: the adds (dead ones out of the group, the spirit shades heal Lethon)
function YS_AddEach takes nothing returns nothing
    local unit u = GetEnumUnit()
    local unit h = LoadUnitHandle(YS_HT, GetHandleId(u), 50)
    local unit e = null
    if GetWidgetLife(u) <= 0.405 or h == null then
        call GroupRemoveUnit(YS_Adds, u)
        call FlushChildHashtable(YS_HT, GetHandleId(u))
    elseif GetUnitTypeId(u) == '@SPIRIT@' then
        set e = LoadUnitHandle(YS_HT, GetHandleId(h), 2)
        if e == null or GetWidgetLife(e) <= 0.405 then
            call KillUnit(u)
        elseif IsUnitInRange(u, e, 200.0) then
            call SetWidgetLife(e, GetWidgetLife(e) + @SPIRIT_HEAL@.0)
            call DestroyEffect(AddSpecialEffectTarget("@SPIRITHEAL@", e, "origin"))
            call YS_Float(e, "+@SPIRIT_HEAL@", 120, 255, 150)
            call GroupRemoveUnit(YS_Adds, u)
            call FlushChildHashtable(YS_HT, GetHandleId(u))
            call RemoveUnit(u)
        elseif GetUnitCurrentOrder(u) != OrderId("move") then
            call IssueTargetOrder(u, "move", e)
        endif
    elseif GetUnitCurrentOrder(u) == 0 then
        call IssueTargetOrder(u, "attack", h)
    endif
    set u = null
    set h = null
    set e = null
endfunction

// one tick (0.25 s) of the fight
function YS_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(YS_HT, k, 4) + 1
    local integer said = LoadInteger(YS_HT, k, 5)
    local integer i = LoadInteger(YS_HT, k, 6)
    local integer s
    local integer j
    local real pct = GetWidgetLife(e) / BlzGetUnitMaxHP(e)
    local real hid = LoadReal(YS_HT, k, 11)
    local real x
    local real y
    local real a
    local real r
    local effect f
    call SaveInteger(YS_HT, k, 4, t)
    // the clock of the whole trial
    call SaveReal(YS_HT, k, 7, LoadReal(YS_HT, k, 7) - 0.25)
    if LoadReal(YS_HT, k, 7) <= 0.0 then
        call YS_Withdraw(h, "time ran out")
        return
    endif
    // the far rule
    if IsUnitInRange(h, e, @FAR_R@) then
        call SaveReal(YS_HT, k, 3, 0.0)
    else
        call SaveReal(YS_HT, k, 3, LoadReal(YS_HT, k, 3) + 0.25)
        if LoadReal(YS_HT, k, 3) >= @FAR_TIME@ then
            call YS_Withdraw(h, "Ysera fled")
            return
        endif
    endif
    // Taerar hidden among his shades: back when they are gone (or after HIDE_MAX)
    if hid > 0.0 then
        set YS_Cur = h
        set YS_CountN = 0
        call ForGroup(YS_Adds, function YS_CountEach)
        set hid = hid - 0.25
        if hid <= 0.0 or YS_CountN == 0 then
            set hid = 0.0
            call YS_Unhide(h, e)
        endif
        call SaveReal(YS_HT, k, 11, hid)
        return
    endif
    if ModuloInteger(t, 8) == 0 and GetUnitCurrentOrder(e) != OrderId("attack") then
        call IssueTargetOrder(e, "attack", h)
    endif
    if ModuloInteger(t, 4) != 0 then
        return
    endif
    set s = t / 4
    // all four: Noxious Breath on her spot
    if ModuloInteger(s, @BREATH_EVERY@) == 0 then
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @BREATH_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 90, 220, 90)
        call YS_Add(2, e, GetUnitX(h), GetUnitY(h), @BREATH_DELAY@, 0, f)
        call YS_Fx("@BREATHFX@", GetUnitX(e), GetUnitY(e), 3.0, 140, 255, 120)
    endif
    // all four: Seeping Fog (she sleeps if she stays in it)
    if ModuloInteger(s + @FOG_OFFSET@, @FOG_EVERY@) == 0 then
        set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
        call BlzSetSpecialEffectScale(f, @FOG_R@ / 100.0)
        call BlzSetSpecialEffectColor(f, 170, 120, 255)
        call YS_Add(6, e, GetUnitX(h), GetUnitY(h), @FOG_DELAY@, 0, f)
    endif
    if i == 0 then
        // Ysondre: the lightning wave rolls from her through Ysera
        if ModuloInteger(s, @WAVE_EVERY@) == 0 then
            set a = Atan2(GetUnitY(h) - GetUnitY(e), GetUnitX(h) - GetUnitX(e))
            set j = 1
            loop
                exitwhen j > @WAVE_N@
                set x = GetUnitX(e) + j * @WAVE_STEP@ * Cos(a)
                set y = GetUnitY(e) + j * @WAVE_STEP@ * Sin(a)
                set f = AddSpecialEffect("@MARKER@", x, y)
                call BlzSetSpecialEffectScale(f, @WAVE_R@ / 100.0)
                call BlzSetSpecialEffectColor(f, 160, 200, 255)
                call YS_Add(3, e, x, y, @WAVE_DELAY@ + 0.1 * j, 0, f)
                set j = j + 1
            endloop
        endif
        if pct <= 0.75 and BlzBitAnd(said, 1) == 0 then
            set said = said + 1
            call YS_Druids(h, e)
        endif
        if pct <= 0.5 and BlzBitAnd(said, 2) == 0 then
            set said = said + 2
            call YS_Druids(h, e)
        endif
        if pct <= 0.25 and BlzBitAnd(said, 4) == 0 then
            set said = said + 4
            call YS_Druids(h, e)
        endif
    elseif i == 1 then
        // Lethon
        if ModuloInteger(s, @WHIRL_EVERY@) == 0 then
            call YS_Whirl(e)
        endif
        if pct <= 0.66 and BlzBitAnd(said, 1) == 0 then
            set said = said + 1
            call YS_Pull(h, e)
        endif
        if pct <= 0.33 and BlzBitAnd(said, 2) == 0 then
            set said = said + 2
            call YS_Pull(h, e)
        endif
    elseif i == 2 then
        // Emeriss
        if ModuloInteger(s, @INFECT_EVERY@) == 0 then
            call SaveReal(YS_HT, k, 10, @INFECT_T@)
            call DestroyEffect(AddSpecialEffectTarget("@PLAGUE@", h, "origin"))
            if s == @INFECT_EVERY@ then
                call YS_SayD(e, "Emeriss", "@L_INFECT@")
            endif
        endif
        if ModuloInteger(s, @SHROOM_EVERY@) == 0 then
            set j = 0
            loop
                exitwhen j >= @SHROOM_N@
                set a = GetRandomReal(0.0, 6.2832)
                set r = GetRandomReal(100.0, 400.0)
                set x = GetUnitX(h) + r * Cos(a)
                set y = GetUnitY(h) + r * Sin(a)
                set f = AddSpecialEffect("@MARKER@", x, y)
                call BlzSetSpecialEffectScale(f, @SHROOM_R@ / 100.0)
                call BlzSetSpecialEffectColor(f, 190, 210, 60)
                call YS_Add(4, e, x, y, @SHROOM_DELAY@, 0, f)
                call YS_Fx("@PLAGUE@", x, y, 0.7, 255, 255, 255)
                set j = j + 1
            endloop
        endif
    else
        // Taerar
        if ModuloInteger(s, @BLAST_EVERY@) == 0 then
            set f = AddSpecialEffect("@MARKER@", GetUnitX(h), GetUnitY(h))
            call BlzSetSpecialEffectScale(f, @BLAST_R@ / 100.0)
            call BlzSetSpecialEffectColor(f, 200, 160, 255)
            call YS_Add(5, e, GetUnitX(h), GetUnitY(h), @BLAST_DELAY@, 0, f)
        endif
        if pct <= 0.66 and BlzBitAnd(said, 1) == 0 then
            set said = said + 1
            call YS_Hide(h, e)
        elseif pct <= 0.33 and BlzBitAnd(said, 2) == 0 then
            set said = said + 2
            call YS_Hide(h, e)
        endif
    endif
    call SaveInteger(YS_HT, k, 5, said)
    set f = null
endfunction

//---------------------------------------------------------------- the tick (0.25 s) for every Ysera
function YS_HeroEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(YS_HT, k, 0)
    local integer n
    local real t
    local real v
    local unit e
    local boolean alive = GetWidgetLife(h) > 0.405
    // Dream Shelter ends
    set t = LoadReal(YS_HT, k, 21)
    if t > 0.0 and YS_Clock >= t then
        call SaveReal(YS_HT, k, 21, 0.0)
        if st != 4 then
            call SetUnitInvulnerable(h, false)
        endif
        call SetUnitVertexColor(h, 255, 255, 255, 255)
    endif
    // Awakening ends
    if LoadBoolean(YS_HT, k, 30) and YS_Clock >= LoadReal(YS_HT, k, 22) then
        call YS_Costs(h, false)
        call DestroyEffect(LoadEffectHandle(YS_HT, k, 29))
        call RemoveSavedHandle(YS_HT, k, 29)
    endif
    set e = LoadUnitHandle(YS_HT, k, 2)
    if alive then
        // Emerald Blossom: the heal over time, the overflow bursts every second
        set n = LoadInteger(YS_HT, k, 23)
        if n > 0 then
            set v = LoadReal(YS_HT, k, 24)
            set t = BlzGetUnitMaxHP(h) - GetWidgetLife(h)
            if v > t then
                call SaveReal(YS_HT, k, 25, LoadReal(YS_HT, k, 25) + v - t)
            endif
            call SetWidgetLife(h, GetWidgetLife(h) + v)
            set n = n - 1
            call SaveInteger(YS_HT, k, 23, n)
            if ModuloInteger(n, 4) == 0 and LoadReal(YS_HT, k, 25) > 1.0 then
                call YS_Fx("@BLOOMFX@", GetUnitX(h), GetUnitY(h), 1.5, 140, 255, 170)
                call YS_Area(h, GetUnitX(h), GetUnitY(h), @E_BURST_R@, LoadReal(YS_HT, k, 25), 0, 0.0)
                call SaveReal(YS_HT, k, 25, 0.0)
            endif
            if n == 0 then
                call DestroyEffect(LoadEffectHandle(YS_HT, k, 28))
                call RemoveSavedHandle(YS_HT, k, 28)
            endif
        endif
        // the Dreamheart: mana
        if UnitHasItemOfTypeBJ(h, '@HEART@') then
            call SetUnitState(h, UNIT_STATE_MANA, GetUnitState(h, UNIT_STATE_MANA) + @HEART_MANA@ * 0.25)
        endif
        // the trial: Noxious Breath poison, Volatile Infection
        set t = LoadReal(YS_HT, k, 9)
        if t > 0.0 then
            call SaveReal(YS_HT, k, 9, t - 0.25)
            if e != null and GetUnitTypeId(e) != 0 then
                call UnitDamageTarget(e, h, @POISON_DPS@ * 0.25, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            endif
        endif
        set t = LoadReal(YS_HT, k, 10)
        if t > 0.0 then
            call SaveReal(YS_HT, k, 10, t - 0.25)
            if e != null and GetUnitTypeId(e) != 0 then
                call UnitDamageTarget(e, h, @INFECT_DPS@ * 0.25, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                if ModuloInteger(R2I(t * 4.0 + 0.5), 4) == 0 then
                    call DestroyEffect(AddSpecialEffectTarget("@ACIDHIT@", h, "chest"))
                endif
            endif
        endif
    else
        if LoadInteger(YS_HT, k, 23) > 0 then
            call SaveInteger(YS_HT, k, 23, 0)
            call DestroyEffect(LoadEffectHandle(YS_HT, k, 28))
            call RemoveSavedHandle(YS_HT, k, 28)
        endif
        call SaveReal(YS_HT, k, 9, 0.0)
        call SaveReal(YS_HT, k, 10, 0.0)
    endif
    // the trial
    if st == 1 or st == 3 then
        set t = LoadReal(YS_HT, k, 1) - 0.25
        call SaveReal(YS_HT, k, 1, t)
        if t <= 0.0 and alive then
            call YS_Start(h, st == 3)
        endif
    elseif st == 2 then
        if not alive then
            call YS_Withdraw(h, "Ysera fell")
        elseif e == null or GetUnitTypeId(e) == 0 then
            call SaveInteger(YS_HT, k, 0, 3)
            call SaveReal(YS_HT, k, 1, @REST@)
        else
            call YS_Fight(h, e)
        endif
    elseif st == 7 then
        if not alive then
            call YS_Withdraw(h, "Ysera fell")
        else
            set t = LoadReal(YS_HT, k, 1) - 0.25
            call SaveReal(YS_HT, k, 1, t)
            if t <= 0.0 then
                call YS_Spawn(h)
            endif
        endif
    elseif st == 4 then
        set t = LoadReal(YS_HT, k, 1) - 0.25
        call SaveReal(YS_HT, k, 1, t)
        if t <= 0.0 then
            call YS_Ascend(h)
        endif
    elseif st == 6 and alive then
        call YS_Ceremony(h)
    endif
    set h = null
    set e = null
endfunction

function YS_Tick takes nothing returns nothing
    call ForGroup(YS_G, function YS_HeroEach)
    call ForGroup(YS_Adds, function YS_AddEach)
endfunction

function YS_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 and LoadInteger(YS_HT, GetHandleId(h), 0) == 0 and not IsUnitIllusion(h) then
        call SaveInteger(YS_HT, GetHandleId(h), 0, 1)
        call SaveReal(YS_HT, GetHandleId(h), 1, @WARN@)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cff60ff60The Dragons of Nightmare:|r \"@L_WARN@\"|n|cff60ff60In @WARN_I@ seconds the Emerald Nightmare comes for Ysera: four dragons, one after another. Only Ysera can wound them.|r")
    endif
    set h = null
endfunction

function YS_Enter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@HERO@' and not IsUnitIllusion(u) and not IsUnitInGroup(u, YS_G) then
        call GroupAddUnit(YS_G, u)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set YS_TestP first
function YS_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer st = LoadInteger(YS_HT, GetHandleId(h), 0)
    if GetOwningPlayer(h) == YS_TestP and GetWidgetLife(h) > 0.405 then
        if YS_TestMode == 1 and st != 2 and st != 4 and st != 5 and st != 7 then
            call YS_Start(h, false)
        elseif YS_TestMode == 2 and st != 4 and st != 5 then
            if st == 2 or st == 7 then
                call YS_Withdraw(h, "test")
            endif
            call YS_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function YS_TestTrial takes nothing returns nothing
    set YS_TestMode = 1
    call ForGroup(YS_G, function YS_TestEach)
endfunction

function YS_TestAscend takes nothing returns nothing
    set YS_TestMode = 2
    call ForGroup(YS_G, function YS_TestEach)
endfunction

function YS_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set YS_HT = InitHashtable()
    set YS_G = CreateGroup()
    set YS_Adds = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function YS_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function YS_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function YS_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function YS_OnDamaged)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function YS_OnLevel)
    set YS_TrgBoss = CreateTrigger()
    call TriggerAddAction(YS_TrgBoss, function YS_OnBossDeath)
    call TimerStart(CreateTimer(), 0.25, true, function YS_Tick)
    call TimerStart(CreateTimer(), 0.05, true, function YS_Fast)
    set t = null
    set r = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _costs():
    """YS_Costs(h, on): Awakening - Q/W/E cost no mana and cool down in half the time (every level)"""
    on, off = [], []
    for sid, mana, cd in ((Q, Q_MANA, [Q_CD] * 3), (W, [W_MANA] * 3, [W_CD] * 3), (E, E_MANA, [E_CD] * 3)):
        for lv in range(3):
            on.append("        call BlzSetUnitAbilityManaCost(h, '%s', %d, 0)" % (sid, lv))
            on.append("        call BlzSetUnitAbilityCooldown(h, '%s', %d, %.2f)" % (sid, lv, cd[lv] * R_CDK))
            off.append("        call BlzSetUnitAbilityManaCost(h, '%s', %d, %d)" % (sid, lv, mana[lv]))
            off.append("        call BlzSetUnitAbilityCooldown(h, '%s', %d, %.2f)" % (sid, lv, cd[lv]))
    return '\n'.join(['function YS_Costs takes unit h, boolean on returns nothing',
                      '    call SaveBoolean(YS_HT, GetHandleId(h), 30, on)', '    if on then'] + on
                     + ['    else'] + off + ['    endif', 'endfunction', ''])


def jass():
    import azshara
    rep = {
        '@COSTS@': _costs(),
        '@HERO@': HERO, '@DUMMY@': DUMMY, '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@INNATE@': INNATE,
        '@DROWSY@': DROWSY, '@SLEEP@': SLEEP, '@HEART@': HEART,
        '@YSONDRE@': YSONDRE, '@LETHON@': LETHON, '@EMERISS@': EMERISS, '@TAERAR@': TAERAR, '@SHADE@': SHADE,
        '@SPIRIT@': SPIRIT, '@DRUID@': DRUID, '@TAERAR_RGB@': '%d, %d, %d' % DRAGONS[3][3],
        '@AW_NAME@': AW_NAME, '@AW_PROPER@': AW_PROPER,
        '@HEART_SPELL@': '%.2f' % HEART_SPELL, '@HEART_VAMP@': '%.2f' % HEART_VAMP, '@HEART_MANA@': '%.2f' % HEART_MANA,
        '@DROWSY_K@': '%.2f' % DROWSY_K, '@SPREAD_R@': '%.1f' % SPREAD_R, '@WAKE_K@': '%.2f' % WAKE_K,
        '@SHELTER_T@': '%.2f' % SHELTER_T, '@SHELTER_HEAL@': '%.2f' % SHELTER_HEAL,
        '@SHELTER_CD@': '%.1f' % SHELTER_CD, '@SHELTER_CD_AW@': '%.1f' % SHELTER_CD_AW,
        '@SHELTER_CD_AW_I@': '%d' % SHELTER_CD_AW,
        '@Q0@': '%.1f' % (2 * Q_DMG[0] - Q_DMG[1]), '@Q1@': '%.1f' % (Q_DMG[1] - Q_DMG[0]), '@Q_K@': '%.2f' % Q_K,
        '@Q_R@': '%.1f' % Q_R, '@Q_DELAY@': '%.2f' % Q_DELAY, '@W_R@': '%.1f' % W_R,
        '@E0@': '%.1f' % (2 * E_HEAL[0] - E_HEAL[1]), '@E1@': '%.1f' % (E_HEAL[1] - E_HEAL[0]), '@E_K@': '%.2f' % E_K,
        '@E_TICKS@': str(E_TICKS), '@E_TICKS_R@': '%.1f' % E_TICKS, '@E_BURST_R@': '%.1f' % E_BURST_R,
        '@R_DMG@': '%.1f' % R_DMG, '@R_K@': '%.2f' % R_K, '@R_R@': '%.1f' % R_R, '@R_TIME@': '%.1f' % R_TIME,
        '@WARN@': '%.1f' % WARN, '@WARN_I@': '%d' % WARN, '@REST@': '%.1f' % REST, '@REST_I@': '%d' % REST,
        '@FAR_R@': '%.1f' % FAR_R, '@FAR_TIME@': '%.1f' % FAR_TIME, '@TRIAL_TIME@': '%.1f' % TRIAL_TIME,
        '@TRIAL_I@': '%d' % TRIAL_TIME, '@NEXT_T@': '%.1f' % NEXT_T,
        '@BREATH_EVERY@': str(BREATH_EVERY), '@BREATH_DELAY@': '%.2f' % BREATH_DELAY, '@BREATH_DMG@': '%.1f' % BREATH_DMG,
        '@BREATH_R@': '%.1f' % BREATH_R, '@POISON_DPS@': '%.1f' % POISON_DPS, '@POISON_T@': '%.1f' % POISON_T,
        '@FOG_EVERY@': str(FOG_EVERY), '@FOG_OFFSET@': str(FOG_OFFSET), '@FOG_DELAY@': '%.2f' % FOG_DELAY,
        '@FOG_R@': '%.1f' % FOG_R,
        '@WAVE_EVERY@': str(WAVE_EVERY), '@WAVE_N@': str(WAVE_N), '@WAVE_STEP@': '%.1f' % WAVE_STEP,
        '@WAVE_R@': '%.1f' % WAVE_R, '@WAVE_DELAY@': '%.2f' % WAVE_DELAY, '@WAVE_DMG@': '%.1f' % WAVE_DMG,
        '@DRUID_LIFE@': '%.1f' % DRUID_LIFE, '@WHIRL_EVERY@': str(WHIRL_EVERY), '@WHIRL_DMG@': '%.1f' % WHIRL_DMG,
        '@WHIRL_R@': '%.1f' % WHIRL_R, '@SPIRITS@': str(SPIRITS), '@SPIRIT_HEAL@': '%d' % SPIRIT_HEAL,
        '@SPIRIT_DIST@': '%.1f' % SPIRIT_DIST,
        '@INFECT_EVERY@': str(INFECT_EVERY), '@INFECT_DPS@': '%.1f' % INFECT_DPS, '@INFECT_T@': '%.1f' % INFECT_T,
        '@SHROOM_EVERY@': str(SHROOM_EVERY), '@SHROOM_N@': str(SHROOM_N), '@SHROOM_DELAY@': '%.2f' % SHROOM_DELAY,
        '@SHROOM_DMG@': '%.1f' % SHROOM_DMG, '@SHROOM_R@': '%.1f' % SHROOM_R,
        '@BLAST_EVERY@': str(BLAST_EVERY), '@BLAST_DELAY@': '%.2f' % BLAST_DELAY, '@BLAST_DMG@': '%.1f' % BLAST_DMG,
        '@BLAST_R@': '%.1f' % BLAST_R, '@BLAST_PUSH@': '%.1f' % BLAST_PUSH,
        '@SHADES@': str(SHADES), '@HIDE_MAX@': '%.1f' % HIDE_MAX,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@BREATHFX@': _fx('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl'),
        '@AWFX@': _fx('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl'),
        '@ACID@': _fx('Abilities', 'Spells', 'Other', 'AcidBomb', 'BottleImpact.mdl'),
        '@ACIDHIT@': _fx('Abilities', 'Weapons', 'ChimaeraAcidMissile', 'ChimaeraAcidMissile.mdl'),
        '@FOGFX@': _fx('Abilities', 'Spells', 'Human', 'CloudOfFog', 'CloudOfFog.mdl'),
        '@SLEEPFX@': _fx('Abilities', 'Spells', 'Undead', 'Sleep', 'SleepSpecialArt.mdl'),
        '@REJUV@': _fx('Abilities', 'Spells', 'NightElf', 'Rejuvenation', 'RejuvenationTarget.mdl'),
        '@BLOOM@': _fx('Abilities', 'Spells', 'Items', 'AIre', 'AIreTarget.mdl'),
        '@BLOOMFX@': _fx('Abilities', 'Spells', 'NightElf', 'Tranquility', 'TranquilityTarget.mdl'),
        '@TRANQ@': _fx('Abilities', 'Spells', 'NightElf', 'Tranquility', 'TranquilityTarget.mdl'),
        '@AWAKEN@': _fx('Abilities', 'Spells', 'Other', 'Awaken', 'Awaken.mdl'),
        '@SHELTERFX@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl'),
        '@ARRIVE@': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportTarget.mdl'),
        '@BOLT@': _fx('Abilities', 'Spells', 'Other', 'Monsoon', 'MonsoonBoltTarget.mdl'),
        '@SHADOW@': _fx('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'),
        '@PLAGUE@': _fx('Abilities', 'Spells', 'Undead', 'PlagueCloud', 'PlagueCloudCaster.mdl'),
        '@ARCANE@': _fx('Abilities', 'Spells', 'Human', 'Feedback', 'ArcaneTowerAttack.mdl'),
        '@POOF@': _fx('Abilities', 'Spells', 'Human', 'Polymorph', 'PolyMorphDoneGround.mdl'),
        '@SPIRITHEAL@': _fx('Abilities', 'Spells', 'Undead', 'ReplenishMana', 'SpiritTouchTarget.mdl'),
    }
    for key, v in LINES.items():
        rep['@L_%s@' % key.upper()] = _jstr(v)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 40]
    return s
