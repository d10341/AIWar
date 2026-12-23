"""Queen Azshara (H0MA, Hall of Light) - replaces Lady Malande (2026-12-04, user: Malande's model is invisible).

Two forms (one hero, a permanent morph like Xal'atath's Voidflame stance, voidflame.py):
  H0MA  Queen Azshara, night elf form (dark navy hair)          levels 1..10
  H0MB  Queen Azshara, Light of Lights - Highborne form, after she beats Lady Malande's trial
AGI hero (AGI 24 +3.3 / STR 18 +2.0 / INT 15 +1.5; INT until 2026-12-05), ranged 600, night elf race.

  Q Eruption of the Well      (DD pack Frost Eruption)  an orb of the Well arcs 2 s to the target point and erupts
  W Tides of Zin-Azshari      (DD pack Bubble Blast)    water orbs rise around her and crash down: purge, knockback,
                                                        a slowing puddle
  E Royal Contempt            (DD pack Terror Blade)    passive: her attacks may humble the target
  R Sacrificial Divinity      (Sacrificial Divinity by Daffa)  a divine zone for 5 s: pure damage to enemies and the
                                                        same heal to allies every second; then she pays 30% max HP
  Innate  Blessing of Nordrassil -> after the trial: Envoy of Nordrassil (regen, night speed, crits, buildings)
  Level 10: the trial of Lady Malande (like Varian's Emperor of Mankind); her loot I180..I186 (Shards / Crown).

Models (the user's downloads, read as data only):
  Queen Azshara (Highborne and night elf ver)  model WazzapMama (night elf form), icons Scias
  Highborn Azshara (Sponsored by Choomba)       Highborne form since 2026-12-20: vindorei, Choomba, The Nightraven
                                                (the Nightraven Edit), a Reforged model made classic at build time
  Lady Malande                                  Sarsaparilla, Blizzard Entertainment (repaired at build time)
  DD Universal Pack v5.1c                       Frost Eruption, Bubble Blast, Terror Blade icons
  Sacrificial Divinity v1.0                     Spell Marker TC
Numbers: the design the user approved on 2026-12-04 (see CHANGELOG.md).
"""
import os
import trialrerun
import struct
import colorsys

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
AZ_DIR = os.path.join(M, 'Queen Azshara (Highborne and night elf ver)')
MAL_DIR = os.path.join(M, 'Lady Malande')
DD_PACK = os.environ.get('MAPGEN_DDPACK', os.path.join(M, 'DD Universal Pack v5.1c', 'DD Universal Pack v5.1c.w3x'))
SAC_MAP = os.path.join(M, 'Sacrificial Divinity v1.0', 'Sacrificial Divinity v1.0', 'SacrificialDivinityTSELL.w3x')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
IMP = 'war3mapImported' + B1

HERO, ALT, BOSS = 'H0MA', 'H0MB', 'n0MA'
Q, W, E, R = 'A0D1', 'A0D2', 'A0D3', 'A0D4'
BLESS, ENVOY, MORPH, HUMBLE, SLOWQ, SLOWW, ARMY_AS, BLD_ARM, BEAR_ARM = (
    'A0D5', 'A0D6', 'A0D7', 'A0D8', 'A0D9', 'A0DA', 'A0DB', 'A0DC', 'A0DD')
B_BLESS, B_ENVOY, B_HUMBLE = 'B0A1', 'B0A2', 'B0A3'
DUMMY = 'h0I0'                      # heroes7's instant dummy

MODEL_NE = IMP + 'Azshara' + B1 + 'AzsharaNE.mdx'
MODEL_HB = IMP + 'Azshara' + B1 + 'AzsharaHB.mdx'
MODEL_ML = IMP + 'Malande' + B1 + 'LadyMalande.mdx'
MARKER = IMP + 'Azshara' + B1 + 'SpellMarker.mdx'
ICON_NE = P + 'BTNAzsharaNE.blp'           # BTNAzshara, hair recoloured to dark blue at build time
ICON_HB = P + 'BTNHeroAzshara.blp'
ICON_Q = P + 'BTNCRFrostShock.blp'
ICON_W = P + 'BTNWaterExhausting.BLP'
ICON_E = (P + 'PASTerrorBlade.blp', P + 'BTNTerrorBlade.blp')
ICON_R = P + 'BTNSacrifice.blp'
ICON_BLESS = P + 'BTNNaturesBlessing.blp'
ICON_ENVOY = P + 'BTNTreeOfEternity.blp'
ICON_MAL = P + 'BTNSorceress.blp'

# (archive name, source file) - the hero models and their textures, renamed into war3mapImported\<hero>\
_NE = os.path.join(AZ_DIR, 'azshara nightelf ver')
_IC = os.path.join(AZ_DIR, 'assets', 'BTNAzshara')
TEX_NE = {'azshara.blp': IMP + 'Azshara' + B1 + 'AzsharaNE.blp', 'leg.blp': IMP + 'Azshara' + B1 + 'LegNE.blp'}
TEX_ML = {'ladymalande%d.blp' % k: IMP + 'Malande' + B1 + 'LadyMalande%d.blp' % k for k in range(1, 7)}
SOURCES = {
    'ne_mdx': os.path.join(_NE, 'Azshara.mdx'), 'ne_tex': os.path.join(_NE, 'Azshara.blp'), 'ne_leg': os.path.join(_NE, 'Leg.blp'),
    'icon_ne': os.path.join(_IC, 'BTNAzshara', 'BTNAzshara.blp'),
    'icon_hb': os.path.join(_IC, 'BTNHeroAzshara', 'BTNHeroAzshara.blp'),
    'icon_hb_dis': os.path.join(_IC, 'BTNHeroAzshara', 'DISBTNHeroAzshara.blp'),
    'ml_mdx': os.path.join(MAL_DIR, 'Lady Malande.mdx'),
}
for _k in range(1, 7):
    SOURCES['ml_tex%d' % _k] = os.path.join(MAL_DIR, 'LadyMalande%d.blp' % _k)
PACK_FILES = [   # (name in the DD pack = name in our map)
    'Spells\\FrostEruption\\BlizzardEruption.mdx', 'Spells\\FrostEruption\\FreezingRing.mdx',
    'Spells\\FrostEruption\\Frost2.mdx', 'Spells\\FrostEruption\\FrozenOrb.MDX',
    'Spells\\BubbleBlast\\BubbleSpawn.mdx', 'Spells\\BubbleBlast\\WaterOrb.mdx', 'Spells\\BubbleBlast\\WaterBurst.mdx',
    P + 'BTNCRFrostShock.blp', PD + 'DISBTNCRFrostShock.blp',
    P + 'BTNWaterExhausting.BLP', PD + 'DISBTNWaterExhausting.BLP',
    P + 'BTNTerrorBlade.blp', P + 'PASTerrorBlade.blp', PD + 'DISBTNTerrorBlade.blp', PD + 'DISPASTerrorBlade.blp',
]
MARKER_SRC = 'war3mapImported\\Spell Marker TC.mdx'

# ---------------------------------------------------------------------------------------------- the hero spells
ZT = {'Htc1': 0.0, 'Htc3': 0.0, 'Htc4': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}
ZC = {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs4': 1.0, 'aare': 1.0, 'amat': ''}
Q_DMG, Q_CAP, Q_R, Q_FREEZE = (130, 215, 290), (700, 1300, 1950), (500, 515, 540), (4.0, 4.5, 5.25)
W_DMG, W_ORBS, W_DIST = (100, 150, 210), (9, 11, 12), (400, 450, 500)
W_FALL = ((4.5, 6.5), (3.75, 5.75), (2.75, 4.5))
E_CHANCE, E_DMG = (0.25, 0.30, 0.30), (20, 35, 50)
R_DMG, R_RADIUS, R_WAVES, R_COST, R_CD, R_CD_CROWN = 150, 800.0, 5, 0.30, 120.0, 90.0
INT_LINE = '|n|n|cff99ccffGrows with Agility.|r'   # main attribute: SS_Bonus follows it
# (id, base, slot, hotkey, name, icon, levels, mana, cooldown, tips, fields)
SPELLS = [
    (Q, 'ANcl', 0, 'Q', 'Eruption of the Well', ICON_Q, 3, [140, 170, 200], [14] * 3,
     ['An orb of the Well of Eternity arcs to the target point for 2 seconds and erupts: enemies within %d take %d + '
      '1 x AGI damage each (all of them together at most %d + 5 x AGI, shared out), ground units are frozen for %.2g '
      'seconds (heroes half as long) and air units are slowed.%s|n|n|cffffcc00Cooldown:|r 14 seconds.'
      % (Q_R[k], Q_DMG[k], Q_CAP[k], Q_FREEZE[k], INT_LINE) for k in range(3)],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'blizzard', 'aare': [500.0, 515.0, 540.0],
      'aran': 700.0}),
    (W, 'AHtc', 1, 'W', 'Tides of Zin-Azshari', ICON_W, 3, [125, 165, 200], [25] * 3,
     ['%d orbs of water rise around Azshara (up to %d away) and crash down over the next %.4g - %.4g seconds: each '
      'deals %d + 0.5 x AGI damage within 150, purges the enemies\' positive buffs, knocks them back and leaves a '
      'puddle that slows them.%s|n|n|cffffcc00Cooldown:|r 25 seconds.'
      % (W_ORBS[k], W_DIST[k], W_FALL[k][0], W_FALL[k][1], W_DMG[k], INT_LINE) for k in range(3)], dict(ZT)),
    (E, 'AEev', 2, 'E', 'Royal Contempt', ICON_E, 3, None, None,
     ['Her attacks have a %d%% chance to deal %d + 1 x AGI extra damage and humble the target for 10 seconds: -2 '
      'armor and -15%% damage.%s' % (E_CHANCE[k] * 100, E_DMG[k], INT_LINE) for k in range(3)], {'Eev1': 0.0}),
    (R, 'AUcs', 3, 'R', 'Sacrificial Divinity', ICON_R, 1, [200], [R_CD],
     ['Azshara offers her own life to the Light for 5 seconds: a divine seal of 800 at the target point strikes '
      'every second - enemies inside take %d + 1 x AGI pure damage (ignores armor and magic immunity), friendly units '
      'inside (not Azshara) are healed by the same amount. It cannot be interrupted or dispelled. When it ends she '
      'loses 30%% of her maximum hit points (it never kills her).%s|n|n|cffffcc00Cooldown:|r 120 seconds (90 while '
      'she wears the Crown of Zin-Azshari).' % (R_DMG, INT_LINE)], dict(ZC, aran=800.0)),
]
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical'
BLESS_TIP = ('Blessing of Nordrassil', 'While Azshara lives, her own night elf units and heroes (and she) regenerate '
             'twice as fast (base hit points and mana; heroes also double the part from Strength and Intelligence) '
             'and move 50% faster at night. Night elf units still regenerate hit points only at night.'
             '|n|n|cffc080ffLady Malande comes to judge her at level 10.|r')
ENVOY_TIP = ('Envoy of Nordrassil', 'Everything of the Blessing of Nordrassil, and: Azshara, her night elf heroes and '
             'her night elf army strike critically: chance (10% + the night bonus of her Shards / Crown) x 2, '
             'critical hits deal x2 damage, x3 at night. Her night elf buildings and Ancients have double armor and '
             'deal double damage.')
# (id, base, name, levels, {field: value or [per level]}) - hidden helpers and auras
# 2026-12-16 (trialrerun.py): items I-VI call the trial back - the Use button, and what the hooks need
RR_USE = 'A9T1'
RR = dict(prefix='AZ', state_key=0, is_hero='AZ_IsAz', start='AZ_Start(h, false)', boss='Lady Malande',
          hero='Queen Azshara')

NEW_ABILITIES = [
    trialrerun.ability(RR_USE, 'Shard of Eternity'),
    (BLESS, 'AOae', BLESS_TIP[0], 1, {'Oae1': 0.0, 'Oae2': 0.0, 'aare': 99999.0, 'abuf': B_BLESS, 'aart': ICON_BLESS,
                                      'atar': 'air,ground,self,player,vulnerable,invulnerable', 'abpx': 3, 'abpy': 1,
                                      'atp1': BLESS_TIP[0], 'aub1': BLESS_TIP[1], 'atat': '', 'aher': 0}),
    (ENVOY, 'AOae', ENVOY_TIP[0], 1, {'Oae1': 0.0, 'Oae2': 0.0, 'aare': 99999.0, 'abuf': B_ENVOY, 'aart': ICON_ENVOY,
                                      'atar': 'air,ground,self,player,vulnerable,invulnerable', 'abpx': 3, 'abpy': 1,
                                      'atp1': ENVOY_TIP[0], 'aub1': ENVOY_TIP[1], 'atat': '', 'aher': 0}),
    (MORPH, 'ANrg', 'Ascend the Throne', 1, {'Eme1': HERO, 'Emeu': ALT, 'Nrg5': 0, 'Nrg6': 0, 'Eme3': 0.0, 'Eme4': 0.0,
                                             'adur': 0.5, 'ahdu': 0.0, 'acdn': 0.0, 'amcs': 0, 'aart': ICON_HB,
                                             'abpx': 2, 'abpy': 1, 'aher': 0, 'atp1': 'Ascend the Throne'}),
    (HUMBLE, 'Ainf', 'Royal Contempt (humbled)', 1, {'Inf1': -0.15, 'Inf2': -2, 'Inf3': 0.0, 'Inf4': 0.0, 'adur': 10.0,
                                                     'ahdu': 10.0, 'aran': 3000.0, 'amcs': 0, 'acdn': 0.0,
                                                     'abuf': B_HUMBLE, 'atar': UNIT_TARGET + ',hero,nonhero', 'aher': 0}),
    (SLOWQ, 'Aslo', 'Eruption of the Well (slow)', 3, {'Slo1': 0.6, 'Slo2': 0.3, 'Slo3': 0, 'adur': list(Q_FREEZE),
                                                       'ahdu': [d / 2 for d in Q_FREEZE], 'aran': 3000.0, 'amcs': 0,
                                                       'acdn': 0.0, 'atar': UNIT_TARGET + ',hero,nonhero', 'aher': 0}),
    (SLOWW, 'Aslo', 'Tides of Zin-Azshari (puddle)', 1, {'Slo1': 0.4, 'Slo2': 0.0, 'Slo3': 0, 'adur': 2.0, 'ahdu': 2.0,
                                                          'aran': 3000.0, 'amcs': 0, 'acdn': 0.0,
                                                          'atar': UNIT_TARGET + ',hero,nonhero', 'aher': 0}),
    (ARMY_AS, 'AIsx', 'Shard of Eternity (attack speed)', 7, {'Isx1': [0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.50]}),
    (BLD_ARM, 'AId1', 'Envoy of Nordrassil (building armor)', 2, {'Idef': 0}),
    (BEAR_ARM, 'AId1', 'Shard of Eternity (armor)', 2, {'Idef': 0}),
]
_FX = lambda *p: B1.join(p)
NEW_BUFFS = [
    ('BOae', B_BLESS, [('fnam', 3, BLESS_TIP[0]), ('ftip', 3, BLESS_TIP[0]), ('fart', 3, ICON_BLESS),
                       ('fube', 3, 'Queen Azshara blesses this unit: double regeneration, faster at night.')]),
    ('BOae', B_ENVOY, [('fnam', 3, ENVOY_TIP[0]), ('ftip', 3, ENVOY_TIP[0]), ('fart', 3, ICON_ENVOY),
                       ('fube', 3, 'The Envoy of Nordrassil: double regeneration, faster at night, critical strikes.')]),
    ('BHif', B_HUMBLE, [('fnam', 3, 'Humbled'), ('ftip', 3, 'Humbled'), ('fart', 3, ICON_E[1]),
                        ('fube', 3, 'Humbled by Queen Azshara: -2 armor and -15% damage.'),
                        ('ftat', 3, _FX('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlTarget.mdl')),
                        ('fta0', 3, 'overhead')]),
]

# ---------------------------------------------------------------------------------------------- the trial
# (food from, hit points, damage min, damage max, attack speed x, armor) - 80% of the Emperor of Mankind
TIERS = [(0, 1600, 40, 48, 1.0, 2), (50, 2000, 56, 64, 1.2, 4), (100, 2400, 56, 64, 1.5, 5),
         (150, 2800, 72, 80, 1.8, 6), (200, 3600, 96, 112, 2.5, 10), (250, 4000, 144, 160, 3.0, 14),
         (300, 8000, 200, 240, 5.0, 30)]
BASE_COOLDOWN = 1.8
# her old kit as boss spells, by tier: Divine Wrath (hit, per second for 4 s), Judgement, shield armor
BOSS_WRATH = [(60, 10), (80, 14), (100, 18), (130, 24), (180, 32), (260, 45), (400, 70)]
BOSS_JUDGE = [120, 160, 200, 260, 360, 520, 800]
BOSS_SHIELD = [3, 4, 5, 6, 8, 10, 15]
LINES = [   # (Malande appears, Azshara replies, Malande defeated)
    ('A queen with no court? The Highborne you once ruled would weep.',
     'I need no court to humble a priestess.',
     'You stand alone... but a throne needs subjects.'),
    ('A handful of servants. Show me the magic that once made the world kneel.',
     'Kneeling is all you will remember of this day.',
     'Your power is true. Your court is not... yet.'),
    ('Your banners rise over the forest again. I must know who they follow.',
     'They follow the Light of Lights. So will you.',
     'The Kaldorei chose well. Keep rising.'),
    ('An army worthy of a queen. Now prove you are worthy of it.',
     'Worth is not proven, priestess. It is recognized.',
     'The Light bends... to your radiance.'),
    ('Your empire stirs the Well of Eternity. I will not watch it drown the world again!',
     'The Well answers to me alone. So does the world.',
     'Then rule, Azshara... and remember who fell the last time.'),
    ('So many souls bound to your will. My ancestors fled from this... I came back to face it.',
     'Your ancestors fled. You will kneel.',
     'Forgive me, Light of Lights. I misjudged your divinity.'),
    ('ZIN-AZSHARI RISES AGAIN! Come, Queen of Queens - let the Light weigh your divinity!',
     'I am the light, child. Behold your queen.',
     'The throne is yours... ALL HAIL QUEEN AZSHARA!'),
]
FIGHT_LINES = {
    'm75': 'Your magic is real... but is it yours, or the Well\'s?',
    'm50': 'The Light mends what pride breaks.',
    'a50': 'Everything here is mine. The Well, the magic... and you.',
    'm25': 'Is this... the radiance they sang of?',
    'judge': 'Judgement!',
    'withdraw': 'Even queens fall. I will return when you rise, Azshara.',
    'return': 'You rise again. So does your trial.',
    'areturn': 'Again? How tiresome.',
    'ascend': 'Let Nordrassil bear witness: your queen ascends.',
}

# ---------------------------------------------------------------------------------------------- the loot
# (item id, name, icon, bearer per food: armor, AGI (INT until 2026-12-05), all stats;
#  army (night elf units, not heroes; best value per player): attack speed level of ARMY_AS (%), hp regen / s,
#  mana regen / s, night crit chance, building hp regen / s)
ITEMS = [
    ('I180', 'Shard of Eternity (I)',   'BTNGem',               0.10, 0.00, 0.00, 1, 3.0,  1.0,  0.01, 12.0),
    ('I181', 'Shard of Eternity (II)',  'BTNManaStone',         0.00, 0.10, 0.00, 2, 2.5,  1.0,  0.02, 10.0),
    ('I182', 'Shard of Eternity (III)', 'BTNMoonStone',         0.00, 0.15, 0.00, 3, 2.0,  0.75, 0.04, 8.0),
    ('I183', 'Shard of Eternity (IV)',  'BTNEnchantedGemstone', 0.00, 0.20, 0.00, 4, 1.5,  0.5,  0.06, 6.0),
    ('I184', 'Shard of Eternity (V)',   'BTNPendantOfMana',     0.00, 0.25, 0.00, 5, 1.0,  0.5,  0.09, 4.0),
    ('I185', 'Shard of Eternity (VI)',  'BTNOrbOfFrost',        0.00, 0.30, 0.00, 6, 0.75, 0.25, 0.12, 3.0),
    ('I186', 'Crown of Zin-Azshari',    'BTNHelmutPurple',      0.00, 0.00, 0.50, 7, 3.0,  1.5,  0.15, 12.0),
]
CROWN = ITEMS[-1][0]
AS_PCT = [10, 12, 15, 20, 25, 30, 50]


def _item_text(it):
    (iid, name, icon, arm, agi, alls, asl, hp, mp, crit, bld) = it
    own = []
    if arm:
        own.append('+%.2g armor' % arm)
    if agi:
        own.append('+%.2g Agility' % agi)
    if alls:
        own.append('+%.2g to all attributes' % alls)
    lines = ['|cffc080ffThe bearer:|r %s per food its owner uses (follows the food).' % ' and '.join(own),
             '|cffc080ffHer night elf army|r (the best Shard / Crown of the player counts): +%d%% attack speed '
             '(units and attacking buildings), +%.3g hit points and +%.3g mana per second (night elf units regenerate '
             'hit points at night), +%d%% critical strike chance at night, buildings +%.3g hit points per second.'
             % (AS_PCT[asl - 1], hp, mp, round(crit * 100), bld)]
    if iid == CROWN:
        lines.append('|cffffcc00Worn by Queen Azshara: Sacrificial Divinity cools down in 90 seconds.|r')
    return lines


def w3t_entries():
    out = []
    for it in ITEMS:
        iid, name, icon = it[:3]
        body = '|n'.join(_item_text(it))
        col = '|cffffcc00%s|r' if iid == CROWN else '|cffc080ff%s|r'
        out.append(('ckng', iid, [
            ('unam', 3, col % name), ('utip', 3, col % name),
            ('utub', 3, body + '|n|cffc080ffLeft behind by Lady Malande.|r'), ('ides', 3, body),
            ('iabi', 3, ''), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 0), ('iuse', 0, 0), ('iper', 0, 0)]))
    return trialrerun.usable(out, ITEMS, TIERS, RR_USE, RR['boss'], RR['hero'])


# ---------------------------------------------------------------------------------------------- files
def _chunks(d):
    p = 4
    while p + 8 <= len(d):
        tag, size = d[p:p + 4], struct.unpack_from('<I', d, p + 4)[0]
        yield tag, p + 8, size
        p += 8 + size


def retexture(mdx, mapping, empty_to=None):
    """rewrite the TEXS paths (268-byte entries: replaceable id, path[260], flags); mapping: lower-case old -> new.
    empty_to: path for an empty, non-replaceable texture (returns the indices it was used for)"""
    d = bytearray(mdx)
    fixed = []
    for tag, off, size in _chunks(d):
        if tag != b'TEXS':
            continue
        for i in range(off, off + size, 268):
            rid = struct.unpack_from('<I', d, i)[0]
            path = bytes(d[i + 4:i + 264]).split(b'\0')[0].decode('latin1')
            new = mapping.get(path.lower())
            if new is None and not path and rid == 0 and empty_to:
                new = empty_to
                fixed.append((i - off) // 268)
            if new is not None:
                raw = new.encode('latin1')
                assert len(raw) < 260, new
                d[i + 4:i + 264] = raw + bytes(260 - len(raw))
    return bytes(d), fixed


def hide_layers(mdx, tex_ids):
    """the layers that use one of tex_ids become blended with alpha 0 (an invisible helper quad)"""
    d = bytearray(mdx)
    n = 0
    for tag, off, size in _chunks(d):
        if tag != b'MTLS':
            continue
        p = off
        while p < off + size:
            msize = struct.unpack_from('<I', d, p)[0]
            q = p + 12
            assert d[q:q + 4] == b'LAYS'
            cnt = struct.unpack_from('<I', d, q + 4)[0]
            q += 8
            for _ in range(cnt):
                lsize = struct.unpack_from('<I', d, q)[0]
                if struct.unpack_from('<I', d, q + 12)[0] in tex_ids:
                    struct.pack_into('<I', d, q + 4, 2)          # filter mode: blend
                    struct.pack_into('<f', d, q + 24, 0.0)       # static alpha 0 (size, filter, shading, texture, anim, coord, alpha)
                    n += 1
                q += lsize
            assert msize > 0
            p += msize
    return bytes(d), n


def fix_abits(blp):
    """JPEG BLP1 alpha bits above 8 (the night elf textures say 9) become 8 (modelcheck.blp_problems)"""
    if blp[:4] == b'BLP1' and struct.unpack_from('<I', blp, 4)[0] == 0 and struct.unpack_from('<I', blp, 8)[0] > 8:
        return blp[:8] + struct.pack('<I', 8) + blp[12:]
    return blp


def recolor_hair(blp, smax=0.10, vmin=0.45, border=5, shades=24):
    """paletted 64x64 icon: near-white pixels (hair) -> a deep night elf blue ramp in unused palette slots;
    every mipmap level, the frame (border px, scaled per level) kept"""
    d = bytearray(blp)
    comp, abits, w, h = struct.unpack_from('<4I', d, 4)
    assert d[:4] == b'BLP1' and comp == 1, 'paletted BLP1 expected'
    offs = struct.unpack_from('<16I', d, 28)
    sizes = struct.unpack_from('<16I', d, 92)
    pal = [(d[156 + 4 * k + 2], d[156 + 4 * k + 1], d[156 + 4 * k]) for k in range(256)]
    used = set()
    for lv in range(16):
        if sizes[lv]:
            lw, lh = max(1, w >> lv), max(1, h >> lv)
            used |= set(d[offs[lv]:offs[lv] + lw * lh])
    free = [k for k in range(256) if k not in used]
    ns = min(shades, len(free))
    assert ns >= 8, 'not enough free palette slots'
    for i in range(ns):
        r, g, b = colorsys.hsv_to_rgb(0.625, 0.60, 0.14 + 0.46 * i / (ns - 1))
        o = 156 + 4 * free[i]
        d[o], d[o + 1], d[o + 2] = int(b * 255), int(g * 255), int(r * 255)
    n = 0
    for lv in range(16):
        if not sizes[lv]:
            continue
        lw, lh = max(1, w >> lv), max(1, h >> lv)
        bd = max(1, border >> lv) if lw >= 8 else 0
        for y in range(bd, lh - bd):
            for x in range(bd, lw - bd):
                o = offs[lv] + y * lw + x
                r, g, b = pal[d[o]]
                _, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
                if s <= smax and v >= vmin:
                    d[o] = free[min(ns - 1, int((v - vmin) / (1.0 - vmin) * ns))]
                    n += 1
    assert n > 200, 'hair not found (%d px)' % n
    return bytes(d)


def disabled_icon(blp):
    """DISBTN from a paletted BTN: the same pixels with a darkened grey palette"""
    d = bytearray(blp)
    assert d[:4] == b'BLP1' and struct.unpack_from('<I', d, 4)[0] == 1
    for k in range(256):
        o = 156 + 4 * k
        g = int((0.114 * d[o] + 0.587 * d[o + 1] + 0.299 * d[o + 2]) * 0.55)
        d[o] = d[o + 1] = d[o + 2] = g
    return bytes(d)


# a copy of every source file is kept in the repo (_aiw_src/assets/azshara, written by load() whenever the downloads
# are there), so the hero survives a lost download folder and other machines can build her too
VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_aiw_src', 'assets', 'azshara')


def _vendored(name):
    return os.path.join(VENDOR, *name.split(B1))


def _sources():
    """(vendored name, download path, inner archive name or None)"""
    out = [(k + os.path.splitext(p)[1], p, None) for k, p in SOURCES.items()]
    out += [(n, DD_PACK, n) for n in PACK_FILES]
    out.append(('SpellMarker.mdx', SAC_MAP, MARKER_SRC))
    return out


# ---- the Highborne form (2026-12-20, user: Highborne Azshara has a new model): "Highborn Azshara (Sponsored by
# Choomba)", the Nightraven Edit and its portrait. A Reforged (1200) model: _aiw_src/vd_assets.reforged makes it classic
# (LOD 0 meshes, diffuse + emissive only, DDS -> palette BLP of at most HB_CAP). Its eyes and its gold jewellery read
# two Reforged game textures 1.31 lacks (Druid of the Claw, Warden): they get a plain glow / gold texture here, the
# eyes unshaded. The portrait's background quad (Portrait_BG) turns black. The converted files are kept in the repo
# (assets/azshara/highborne, with a stamp of the sources) so a build without the download, or without Pillow, works.
HB_DIR = os.path.join(M, 'Highborn Azshara (Sponsored by Choomba)')
HB_SRC = os.path.join(HB_DIR, 'Highborne Azshara (Nightraven Edit)', 'Highborne_Azshara.mdx')
HB_POR_SRC = os.path.join(HB_DIR, 'Highborne Azshara Portrait (Nightraven Edit)', 'Highborne_Azshara_Portrait.mdx')
HB_VENDOR = os.path.join(VENDOR, 'highborne')
PORTRAIT_HB = MODEL_HB[:-4] + '_portrait.mdx'
HB_CAP = 512
HB_EYES = IMP + 'Azshara' + B1 + 'AzsharaHB_Eyes.blp'
HB_GOLD = IMP + 'Azshara' + B1 + 'AzsharaHB_Gold.blp'
HB_CONVERT = 1      # raise when the conversion changes, so the vendored copies are made again


def _hb_stamp():
    import hashlib
    aiw = os.path.join(os.path.dirname(VENDOR), '..')
    h = hashlib.sha1(('%d %d' % (HB_CONVERT, HB_CAP)).encode())
    for f in (HB_SRC, HB_POR_SRC):
        with open(f, 'rb') as fh:
            h.update(fh.read())
        d = os.path.dirname(f)
        for n in sorted(os.listdir(d)):
            h.update(('%s %d;' % (n.lower(), os.path.getsize(os.path.join(d, n)))).encode())
    for f in (os.path.join(aiw, 'vd_assets.py'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mdxdown.py')):
        with open(f, 'rb') as fh:
            h.update(fh.read().replace(b'\r\n', b'\n'))
    return h.hexdigest()


def _unshaded(mdx, tex_path):
    """every layer of a version-800 model that reads tex_path drawn unshaded (a glow: full brightness at night too)"""
    import mdxdown
    ch = list(mdxdown._chunks(mdx))
    texs = dict(ch).get(b'TEXS', b'')
    ids = {i for i in range(len(texs) // 268)
           if texs[i * 268 + 4:i * 268 + 264].split(b'\0')[0].decode('latin1').lower() == tex_path.lower()}
    out = b'MDLX'
    for tag, body in ch:
        if tag == b'MTLS':
            b = bytearray(body)
            p = 0
            while p < len(b):
                inc = struct.unpack_from('<I', b, p)[0]
                assert b[p + 12:p + 16] == b'LAYS'
                q = p + 20
                for _ in range(struct.unpack_from('<I', b, p + 16)[0]):
                    if struct.unpack_from('<I', b, q + 12)[0] in ids:
                        struct.pack_into('<I', b, q + 8, struct.unpack_from('<I', b, q + 8)[0] | 1)
                    q += struct.unpack_from('<I', b, q)[0]
                p += inc
            body = bytes(b)
        out += mdxdown._chunk(tag, body)
    return out


def _hb_convert():
    """the Highborne model, its portrait and their textures from the download (needs Pillow)"""
    import sys
    aiw = os.path.normpath(os.path.join(os.path.dirname(VENDOR), '..'))
    if aiw not in sys.path:
        sys.path.append(aiw)
    import vd_assets as VA
    from PIL import Image
    eyes = Image.new('RGBA', (32, 32), (232, 240, 255, 255))     # night elf eyes: a silver-white glow
    gold = Image.new('RGBA', (64, 64))
    for y in range(64):                                           # gold, light at the top, darker below, a soft sheen
        for x in range(64):
            f = y / 63.0
            k = 0.12 * (1 - abs(x - 31.5) / 31.5)
            gold.putpixel((x, y), tuple(int(min(255, c0 + (c1 - c0) * f + 255 * k))
                                        for c0, c1 in ((250, 168), (214, 118), (128, 44))) + (255,))
    imp = IMP + 'Azshara' + B1
    subst = {'nightelf_druidoftheclaw_main_diffuse.tif': eyes, 'nightelf_herowarden_main_diffuse.tif': gold,
             'portrait_bg_diffuse.tif': 'Textures' + B1 + 'Black32.blp'}
    miss = []
    mdl, tex = VA.reforged(HB_SRC, 'AzsharaHB', HB_CAP, miss, imp=imp, subst=subst)
    por, ptex = VA.reforged(HB_POR_SRC, 'AzsharaHB', HB_CAP, miss, imp=imp, subst=subst)
    if miss:
        raise SystemExit('Highborne Azshara: textures not found: %s' % miss)
    ren = {}
    for k in list(tex) + list(ptex):
        if 'druidoftheclaw' in k.lower():
            ren[k.lower()] = HB_EYES
        elif 'herowarden' in k.lower():
            ren[k.lower()] = HB_GOLD
        else:
            ren.setdefault(k.lower(), k)      # the portrait reads the model's textures (MPQ names ignore case)
    files = {}
    for d in (tex, ptex):
        for k, v in d.items():
            files.setdefault(ren[k.lower()], v)

    def fix(mdx):
        paths = {i: ren[t.lower()] for i, t in enumerate(VA.textures(mdx)) if t.lower() in ren}
        return _unshaded(VA.set_texture_paths(mdx, paths), HB_EYES)
    files[MODEL_HB] = fix(mdl)
    files[PORTRAIT_HB] = fix(por)
    return files


def _highborne():
    """archive name -> bytes for the Highborne form: converted again when the download (or the converter) differs from
    the vendored copies, else the vendored copies"""
    stampf = os.path.join(HB_VENDOR, 'stamp.txt')
    if os.path.isfile(HB_SRC) and os.path.isfile(HB_POR_SRC):
        stamp = _hb_stamp()
        old = open(stampf).read().strip() if os.path.isfile(stampf) else ''
        if old != stamp:
            try:
                files = _hb_convert()
            except ImportError as e:
                if not old:
                    raise
                print('Highborne Azshara: cannot convert the download (%s); the vendored copies are used' % e)
            else:
                os.makedirs(HB_VENDOR, exist_ok=True)
                for n in os.listdir(HB_VENDOR):
                    os.remove(os.path.join(HB_VENDOR, n))
                for k, v in files.items():
                    with open(os.path.join(HB_VENDOR, k.split(B1)[-1]), 'wb') as fh:
                        fh.write(v)
                with open(stampf, 'w') as fh:
                    fh.write(stamp + '\n')
    out = {}
    for n in sorted(os.listdir(HB_VENDOR)):
        if n != 'stamp.txt':
            with open(os.path.join(HB_VENDOR, n), 'rb') as fh:
                out[IMP + 'Azshara' + B1 + n] = fh.read()
    return out


def load_missing():
    out = [p if inner is None else '%s (%s)' % (p, inner) for name, p, inner in _sources()
           if not os.path.isfile(p) and not os.path.isfile(_vendored(name))]
    if not (os.path.isfile(HB_SRC) and os.path.isfile(HB_POR_SRC)) and not os.path.isfile(os.path.join(HB_VENDOR, 'AzsharaHB.mdx')):
        out.append(HB_SRC)
    return out


def _read_all():
    """name -> bytes: from the downloads, else from the vendored copies; the copies are refreshed from the downloads"""
    from mpq import MPQ
    raw = {}
    archives = {}
    for name, p, inner in _sources():
        data = None
        if os.path.isfile(p):
            if inner is None:
                with open(p, 'rb') as fh:
                    data = fh.read()
            else:
                if p not in archives:
                    archives[p] = MPQ(p)
                data = archives[p].read(inner)
            v = _vendored(name)
            if data and (not os.path.isfile(v) or os.path.getsize(v) != len(data) or open(v, 'rb').read() != data):
                os.makedirs(os.path.dirname(v), exist_ok=True)
                with open(v, 'wb') as fh:
                    fh.write(data)
        elif os.path.isfile(_vendored(name)):
            with open(_vendored(name), 'rb') as fh:
                data = fh.read()
        raw[name] = data
    return raw


def load():
    """every file Azshara needs (archive name -> bytes) plus '__missing__' (source files not found)"""
    missing = load_missing()
    if missing:
        return {'__missing__': missing}
    raw = _read_all()

    def rd(key):
        return raw[key + os.path.splitext(SOURCES[key])[1]]

    out = {}
    out[MODEL_NE] = retexture(rd('ne_mdx'), TEX_NE)[0]
    out.update(_highborne())
    out[TEX_NE['azshara.blp']] = fix_abits(rd('ne_tex'))
    out[TEX_NE['leg.blp']] = fix_abits(rd('ne_leg'))
    # Lady Malande: material 0 used an empty, non-replaceable texture (the suspect for her invisible model in the
    # sandbox, 2026-12-04): it becomes Textures\white.blp on a blended layer with alpha 0 (a helper quad)
    ml, fixed = retexture(rd('ml_mdx'), TEX_ML, empty_to='Textures' + B1 + 'white.blp')
    ml, _ = hide_layers(ml, set(fixed))
    out[MODEL_ML] = ml
    for k in range(1, 7):
        out[TEX_ML['ladymalande%d.blp' % k]] = fix_abits(rd('ml_tex%d' % k))
    ne_icon = recolor_hair(rd('icon_ne'))
    out[ICON_NE] = ne_icon
    out[PD + 'DIS' + ICON_NE[len(P):]] = disabled_icon(ne_icon)
    out[ICON_HB] = rd('icon_hb')
    out[PD + 'DIS' + ICON_HB[len(P):]] = rd('icon_hb_dis')
    for n in PACK_FILES:
        out[n] = fix_abits(raw[n]) if raw[n] and n.lower().endswith('.blp') else raw[n]
    out[MARKER] = raw['SpellMarker.mdx']
    bad = [n for n, v in out.items() if not v]
    out['__missing__'] = bad
    return out


def files(az):
    return {k: v for k, v in az.items() if not k.startswith('__')}


# ---------------------------------------------------------------------------------------------- object data
def w3a_entries(az=None):
    import abilities
    meta = abilities._meta()
    INT_TYPES = ('channelType', 'channelFlags', 'bool', 'int', 'attackBits')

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

    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in SPELLS:
        art, rart = art if isinstance(art, tuple) else (art, art)
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('alev', levels), F('aher', 1), F('aart', art), F('arar', rart),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
              F('arut', tips[0].split('|n')[0])]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        put(ms, fields, levels)
        for lv in range(1, levels + 1):
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv), F('aub1', tips[lv - 1], lv)]
            if mana:
                ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        fields = dict(fields)
        ms = [F('anam', name), F('alev', levels)]
        if 'aher' not in fields:
            ms.append(F('aher', 0))
        put(ms, fields, levels)
        out.append((base, nid, ms))
    return out


def w3h_entries(az=None):
    return list(NEW_BUFFS)


def _hero_mods(alt):
    names = ', '.join(s[4] for s in SPELLS[:3]) + ' and ' + SPELLS[3][4] + ' (ultimate)'
    mods = [
        ('upro', 3, 'Queen Azshara'),
        ('umdl', 3, (MODEL_HB if alt else MODEL_NE)[:-4] + '.mdl'), ('usca', 1, 1.0),
        ('uico', 3, ICON_HB if alt else ICON_NE), ('ussi', 3, ICON_HB if alt else ICON_NE),
        ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv,' + (ENVOY if alt else BLESS)), ('ufoo', 0, 5),
        ('ustr', 0, 18), ('uagi', 0, 24), ('uint', 0, 15), ('ustp', 2, 2.0), ('uagp', 2, 3.3), ('uinp', 2, 1.5),
        ('upra', 3, 'AGI'), ('ua1b', 0, 0), ('udef', 0, 0), ('urac', 3, 'nightelf'), ('usnd', 3, 'HeroMoonPriestess'),
        ('ua1r', 0, 600), ('ua1w', 3, 'missile'), ('ua1z', 0, 900),
        ('ua1m', 3, _FX('Abilities', 'Weapons', 'PriestMissile' if alt else 'FaerieDragonMissile',
                        ('PriestMissile' if alt else 'FaerieDragonMissile') + '.mdl')),
    ]
    if alt:
        mods += [('unam', 3, 'Light of Lights'), ('utip', 3, 'Queen Azshara, Light of Lights'),
                 ('utub', 3, 'Queen Azshara ascended: the Highborne queen, Envoy of Nordrassil.|n|nSpells: ' + names + '.')]
    else:
        mods += [('unam', 3, 'Queen of the Kaldorei'), ('utip', 3, 'Hire |cffffcc00Queen Azshara|r'),
                 ('utub', 3, 'Queen Azshara of the night elves, Light of Lights to her people. A ranged hero who '
                             'commands the Well of Eternity; at level 10 Lady Malande comes to judge her - beat her and '
                             'Azshara ascends the throne as the Highborne queen.|n|nSpells: ' + names + '.'),
                 ('ubpx', 0, 0), ('ubpy', 0, 2)]
    return mods


def units(az=None):
    model = MODEL_ML[:-4] + '.mdl'
    boss = [
        ('unam', 3, 'Lady Malande'), ('utip', 3, 'Lady Malande'),
        ('ides', 3, 'Priestess of the Light. She comes to judge Queen Azshara at level 10.'),
        ('uico', 3, ICON_MAL), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'other'), ('usnd', 3, 'Sorceress'),
        ('umdl', 3, model), ('usca', 1, 1.3), ('ussc', 1, 1.8),
        ('uhpm', 0, TIERS[0][1]), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('ufoo', 0, 0),
        ('ua1b', 0, TIERS[0][2] - 1), ('ua1d', 0, 1), ('ua1s', 0, TIERS[0][3] - TIERS[0][2] + 1),
        ('ua1c', 2, BASE_COOLDOWN), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'missile'), ('ua1r', 0, 600), ('ua1z', 0, 900),
        ('ua1m', 3, _FX('Abilities', 'Weapons', 'PriestMissile', 'PriestMissile.mdl')),
        ('uacq', 2, 900.0), ('udef', 0, TIERS[0][5]), ('udty', 3, 'Large'), ('umvs', 0, 300), ('ucol', 2, 32.0),
        ('ulev', 0, 10), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
    ]
    return [('Hamg', HERO, _hero_mods(False)), ('Hamg', ALT, _hero_mods(True)), ('hsor', BOSS, boss)]


# ---------------------------------------------------------------------------------------------- JASS
def _jstr(s):
    assert '"' not in s and B1 not in s
    return s


def _data():
    L = ['function AZ_Data takes nothing returns nothing\n']
    for t, (food, hp, dmin, dmax, aspd, arm) in enumerate(TIERS):
        L.append('    set AZ_TFood[%d] = %d\n    set AZ_THp[%d] = %d\n    set AZ_TDmin[%d] = %d\n    set AZ_TDmax[%d] = %d\n'
                 '    set AZ_TCd[%d] = %.4f\n    set AZ_TArm[%d] = %d\n'
                 % (t, food, t, hp, t, dmin, t, dmax, t, BASE_COOLDOWN / aspd, t, arm))
        L.append('    set AZ_TWrath[%d] = %d.0\n    set AZ_TWDot[%d] = %d.0\n    set AZ_TJudge[%d] = %d.0\n    set AZ_TShield[%d] = %d\n'
                 % (t, BOSS_WRATH[t][0], t, BOSS_WRATH[t][1], t, BOSS_JUDGE[t], t, BOSS_SHIELD[t]))
        a, b, c = LINES[t]
        L.append('    set AZ_LIn[%d] = "%s"\n    set AZ_LRe[%d] = "%s"\n    set AZ_LOut[%d] = "%s"\n'
                 % (t, _jstr(a), t, _jstr(b), t, _jstr(c)))
    for k, it in enumerate(ITEMS):
        (iid, name, icon, arm, agi, alls, asl, hp, mp, crit, bld) = it
        L.append("    set AZ_IId[%d] = '%s'\n    set AZ_IName[%d] = \"%s\"\n    set AZ_IArm[%d] = %.3f\n"
                 "    set AZ_IAgi[%d] = %.3f\n    set AZ_IAll[%d] = %.3f\n    set AZ_IAs[%d] = %d\n    set AZ_IHp[%d] = %.3f\n"
                 "    set AZ_IMp[%d] = %.3f\n    set AZ_ICrit[%d] = %.3f\n    set AZ_IBld[%d] = %.3f\n"
                 % (k, iid, k, name, k, arm, k, agi, k, alls, k, asl, k, hp, k, mp, k, crit, k, bld))
    for k in range(3):
        L.append('    set AZ_QDmg[%d] = %d.0\n    set AZ_QCap[%d] = %d.0\n    set AZ_QR[%d] = %d.0\n    set AZ_QFz[%d] = %.3f\n'
                 % (k + 1, Q_DMG[k], k + 1, Q_CAP[k], k + 1, Q_R[k], k + 1, Q_FREEZE[k]))
        L.append('    set AZ_WDmg[%d] = %d.0\n    set AZ_WOrbs[%d] = %d\n    set AZ_WDist[%d] = %d.0\n    set AZ_WF0[%d] = %.3f\n'
                 '    set AZ_WF1[%d] = %.3f\n    set AZ_EChance[%d] = %.3f\n    set AZ_EDmg[%d] = %d.0\n'
                 % (k + 1, W_DMG[k], k + 1, W_ORBS[k], k + 1, W_DIST[k], k + 1, W_FALL[k][0], k + 1, W_FALL[k][1],
                    k + 1, E_CHANCE[k], k + 1, E_DMG[k]))
    L.append('endfunction\n\n')
    return ''.join(L)


FX = {
    '@ORB@': BS.join(('Spells', 'FrostEruption', 'FrozenOrb.MDX')),
    '@ERUPT@': BS.join(('Spells', 'FrostEruption', 'BlizzardEruption.mdx')),
    '@RING@': BS.join(('Spells', 'FrostEruption', 'FreezingRing.mdx')),
    '@FROST@': BS.join(('Spells', 'FrostEruption', 'Frost2.mdx')),
    '@WORB@': BS.join(('Spells', 'BubbleBlast', 'WaterOrb.mdx')),
    '@WBURST@': BS.join(('Spells', 'BubbleBlast', 'WaterBurst.mdx')),
    '@WSPAWN@': BS.join(('Spells', 'BubbleBlast', 'BubbleSpawn.mdx')),
    '@MARKER@': MARKER.replace(B1, BS),
    '@HOWL@': BS.join(('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlCaster.mdl')),
    '@HOLY@': BS.join(('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl')),
    '@HEAL@': BS.join(('Abilities', 'Spells', 'Items', 'AIhe', 'AIheTarget.mdl')),
    '@PILLAR@': BS.join(('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl')),
    '@RESTARGET@': BS.join(('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectTarget.mdl')),
    '@SHIELD@': BS.join(('Abilities', 'Spells', 'Human', 'DivineShield', 'DivineShieldTarget.mdl')),
    '@WRATH@': BS.join(('Abilities', 'Spells', 'Human', 'InnerFire', 'InnerFireTarget.mdl')),
    '@STAR@': BS.join(('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl')),
    '@TRANQ@': BS.join(('Abilities', 'Spells', 'NightElf', 'Tranquility', 'TranquilityTarget.mdl')),
    '@CLAP@': BS.join(('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl')),
    '@HERO@': HERO, '@ALT@': ALT, '@BOSS@': BOSS, '@DUMMY@': DUMMY,
    '@Q@': Q, '@W@': W, '@E@': E, '@R@': R, '@MORPH@': MORPH, '@HUMBLE@': HUMBLE, '@SLOWQ@': SLOWQ, '@SLOWW@': SLOWW,
    '@ARMYAS@': ARMY_AS, '@BLDARM@': BLD_ARM, '@BEARARM@': BEAR_ARM, '@CROWN@': CROWN,
    '@NT@': str(len(TIERS)), '@NI@': str(len(ITEMS)),
    '@R_DMG@': '%d.0' % R_DMG, '@R_RAD@': '%.1f' % R_RADIUS, '@R_COST@': '%.2f' % R_COST,
    '@R_CD@': '%.1f' % R_CD, '@R_CDC@': '%.1f' % R_CD_CROWN,
}
for _k, _v in FIGHT_LINES.items():
    FX['@L_%s@' % _k.upper()] = _jstr(_v)

JASS = r'''//===========================================================================
//  Queen Azshara (azshara.py): spells, Blessing / Envoy of Nordrassil, the trial of Lady Malande, her loot
//  Hashtable AZ_HT, by unit handle:
//    hero    0 state (0 none / 1 trial / 2 done / 3 waiting for her to rise / 4 ceremony / 5 ceremony when she rises)
//            1 Malande, 2 ceremony seconds, 3 fight seconds, 4 lines said (bits), 5 reply countdown, 6 reply tier,
//            7 wrath seconds left, 8 wrath dps, 9 judgement countdown, 10/11 judgement x/y, 12 shield seconds,
//            13 circle cooldown, 14 morph disabled, 20-22 bearer stats given
//    Malande 50 hero, 51 tier, 52 base armor
//    any     30 base hp regen, 31 base mana regen, 32 base stored, 33 speed changed, 34 building armor given,
//            35 bearer armor given, 36 unit type of the stored base, 37/38 hp / mana regen last set, 40 freeze slot + 1
//===========================================================================
@DATA@
function AZ_Night takes nothing returns boolean
    local real t = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    return t < 6.0 or t >= 18.0
endfunction

function AZ_IsAz takes unit u returns boolean
    return GetUnitTypeId(u) == '@HERO@' or GetUnitTypeId(u) == '@ALT@'
endfunction

function AZ_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function AZ_Dummy takes player p, real x, real y, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function AZ_Fx takes string m, real x, real y, real sc, integer r, integer g, integer b returns nothing
    local effect e = AddSpecialEffect(m, x, y)
    call BlzSetSpecialEffectScale(e, sc)
    call BlzSetSpecialEffectColor(e, r, g, b)
    call DestroyEffect(e)
    set e = null
endfunction

function AZ_Float takes unit u, string s, integer r, integer g, integer b returns nothing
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

// Malande speaks gold-white, Azshara violet: chat to everyone and floating text over the speaker
function AZ_SayM takes unit u, string s returns nothing
    call Msg("|cfffff2c0Lady Malande:|r \"" + s + "\"")
    call AZ_Float(u, s, 255, 242, 192)
endfunction

function AZ_SayA takes unit u, string s returns nothing
    call Msg("|cffc080ffQueen Azshara:|r \"" + s + "\"")
    call AZ_Float(u, s, 192, 128, 255)
endfunction

function AZ_Fix takes unit u, integer ab, integer lv returns nothing
    if lv <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
    else
        if GetUnitAbilityLevel(u, ab) == 0 then
            call UnitAddAbility(u, ab)
            call UnitMakeAbilityPermanent(u, true, ab)
        endif
        if GetUnitAbilityLevel(u, ab) != lv then
            call SetUnitAbilityLevel(u, ab, lv)
        endif
    endif
endfunction

// a hidden armor bonus (AId1 based, 2 levels) of exactly v, kept in hashtable key slot
function AZ_SetArmor takes unit u, integer ab, integer slot, integer v returns nothing
    local integer k = GetHandleId(u)
    local ability a
    if v <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
        call RemoveSavedInteger(AZ_HT, k, slot)
        return
    endif
    if GetUnitAbilityLevel(u, ab) == 0 then
        call UnitAddAbility(u, ab)
        call UnitMakeAbilityPermanent(u, true, ab)
        call SaveInteger(AZ_HT, k, slot, -1)
    endif
    if LoadInteger(AZ_HT, k, slot) != v then
        set a = BlzGetUnitAbility(u, ab)
        call BlzSetAbilityIntegerLevelField(a, ABILITY_ILF_DEFENSE_BONUS_IDEF, 0, v)
        call BlzSetAbilityIntegerLevelField(a, ABILITY_ILF_DEFENSE_BONUS_IDEF, 1, v)
        call SetUnitAbilityLevel(u, ab, 2)
        call SetUnitAbilityLevel(u, ab, 1)
        call SaveInteger(AZ_HT, k, slot, v)
        set a = null
    endif
endfunction

function AZ_Pull takes nothing returns nothing
    call GroupAddUnit(AZ_Dst, GetEnumUnit())
endfunction

// ForGroup, not FirstOfGroup, over long-lived groups (removed units stop a FirstOfGroup loop: vw_code.j)
function AZ_Back takes group src, group dst returns nothing
    set AZ_Dst = dst
    call ForGroup(src, function AZ_Pull)
    call GroupClear(src)
endfunction

function AZ_Purge takes group g returns nothing
    call GroupClear(AZ_Swap)
    call AZ_Back(g, AZ_Swap)
    call AZ_Back(AZ_Swap, g)
endfunction

//---------------------------------------------------------------- moving things (every 0.03 s)
// kinds: 1 Q orb, 2 W orb, 3 knockback, 4 R seal, 5 puddle, 6 frozen unit, 7 camera shake
function AZ_New takes integer kind, unit u, effect f, real x, real y, real dur returns integer
    local integer i = AZ_N
    if i >= 400 then
        return -1
    endif
    set AZ_N = AZ_N + 1
    set AZ_PK[i] = kind
    set AZ_PU[i] = u
    set AZ_PF[i] = f
    set AZ_PX[i] = x
    set AZ_PY[i] = y
    set AZ_PSX[i] = 0.0
    set AZ_PSY[i] = 0.0
    set AZ_PT[i] = 0.0
    set AZ_PD[i] = dur
    set AZ_PV[i] = 0.0
    set AZ_PA[i] = 0.0
    set AZ_PW[i] = 0.0
    set AZ_PL[i] = 0
    return i
endfunction

function AZ_Del takes integer i returns nothing
    local integer j = AZ_N - 1
    if i != j then
        set AZ_PK[i] = AZ_PK[j]
        set AZ_PU[i] = AZ_PU[j]
        set AZ_PF[i] = AZ_PF[j]
        set AZ_PX[i] = AZ_PX[j]
        set AZ_PY[i] = AZ_PY[j]
        set AZ_PSX[i] = AZ_PSX[j]
        set AZ_PSY[i] = AZ_PSY[j]
        set AZ_PT[i] = AZ_PT[j]
        set AZ_PD[i] = AZ_PD[j]
        set AZ_PV[i] = AZ_PV[j]
        set AZ_PA[i] = AZ_PA[j]
        set AZ_PW[i] = AZ_PW[j]
        set AZ_PL[i] = AZ_PL[j]
        if AZ_PK[i] == 6 then
            call SaveInteger(AZ_HT, GetHandleId(AZ_PU[i]), 40, i + 1)
        endif
    endif
    set AZ_PU[j] = null
    set AZ_PF[j] = null
    set AZ_N = j
endfunction

function AZ_Z takes real x, real y returns real
    call MoveLocation(AZ_Loc, x, y)
    return GetLocationZ(AZ_Loc)
endfunction

function AZ_Freeze takes unit u, real dur returns nothing
    local integer k = GetHandleId(u)
    local integer i = LoadInteger(AZ_HT, k, 40) - 1
    if i >= 0 and i < AZ_N and AZ_PU[i] == u and AZ_PK[i] == 6 then
        set AZ_PD[i] = RMaxBJ(AZ_PD[i], AZ_PT[i] + dur)
        return
    endif
    set i = AZ_New(6, u, AddSpecialEffectTarget("@FROST@", u, "origin"), 0.0, 0.0, dur)
    if i < 0 then
        return
    endif
    call BlzSetSpecialEffectColor(AZ_PF[i], 200, 150, 255)
    call SaveInteger(AZ_HT, k, 40, i + 1)
    call BlzPauseUnitEx(u, true)
    call SetUnitTimeScale(u, 0.0)
endfunction

function AZ_Unfreeze takes integer i returns nothing
    local unit u = AZ_PU[i]
    call DestroyEffect(AZ_PF[i])
    if GetUnitTypeId(u) != 0 then
        call BlzPauseUnitEx(u, false)
        call SetUnitTimeScale(u, 1.0)
        call RemoveSavedInteger(AZ_HT, GetHandleId(u), 40)
    endif
    set u = null
endfunction

// Q: the orb lands - damage shared out under the cap, freeze the ground units, slow the air units
function AZ_Erupt takes unit c, real x, real y, integer lv returns nothing
    local player p = GetOwningPlayer(c)
    local real r = AZ_QR[lv]
    local real dmg = AZ_QDmg[lv] + SS_Bonus(c, 1.0)
    local real cap = AZ_QCap[lv] + SS_Bonus(c, 5.0)
    local integer n = 0
    local unit u
    local integer i
    call AZ_Fx("@ERUPT@", x, y, r / 300.0, 210, 150, 255)
    call AZ_Fx("@RING@", x, y, r / 300.0, 255, 215, 120)
    call AZ_Fx("@STAR@", x, y, 1.5, 255, 220, 140)
    call TerrainDeformCrater(x, y, r * 0.6, 60.0, 600, false)
    set i = AZ_New(7, c, null, x, y, 1.0)
    if i >= 0 then
        set AZ_PL[i] = GetPlayerId(p)
        call CameraSetEQNoiseForPlayer(p, 6.0)
    endif
    call GroupEnumUnitsInRange(AZ_Enum, x, y, r, null)
    loop
        set u = FirstOfGroup(AZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Enum, u)
        if AZ_Ok(u, p) then
            call GroupAddUnit(AZ_Hit, u)
            set n = n + 1
        endif
    endloop
    if n > 0 then
        set dmg = RMinBJ(dmg, cap / n)
    endif
    loop
        set u = FirstOfGroup(AZ_Hit)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Hit, u)
        call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        if GetWidgetLife(u) > 0.405 then
            if IsUnitType(u, UNIT_TYPE_FLYING) then
                call IssueTargetOrder(AZ_Dummy(p, x, y, '@SLOWQ@', lv), "slow", u)
            elseif IsUnitType(u, UNIT_TYPE_HERO) then
                call AZ_Freeze(u, AZ_QFz[lv] * 0.5)
            else
                call AZ_Freeze(u, AZ_QFz[lv])
            endif
        endif
    endloop
endfunction

// W: one orb crashes down
function AZ_Burst takes unit c, real x, real y, integer lv returns nothing
    local player p = GetOwningPlayer(c)
    local real dmg = AZ_WDmg[lv] + SS_Bonus(c, 0.5)
    local unit u
    local integer i
    local real a
    call AZ_Fx("@WBURST@", x, y, 1.1, 190, 170, 255)
    call GroupEnumUnitsInRange(AZ_Enum, x, y, 150.0, null)
    loop
        set u = FirstOfGroup(AZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Enum, u)
        if AZ_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if GetWidgetLife(u) > 0.405 then
                call UnitRemoveBuffsEx(u, true, false, true, true, false, false, false)
                set a = Atan2(GetUnitY(u) - y, GetUnitX(u) - x)
                set i = AZ_New(3, u, null, 0.0, 0.0, 0.3)
                if i >= 0 then
                    set AZ_PA[i] = a
                    set AZ_PV[i] = 22.5
                endif
            endif
        endif
    endloop
    set i = AZ_New(5, c, AddSpecialEffect("@WSPAWN@", x, y), x, y, 3.0)
    if i >= 0 then
        call BlzSetSpecialEffectScale(AZ_PF[i], 1.3)
        call BlzSetSpecialEffectColor(AZ_PF[i], 170, 150, 255)
    endif
endfunction

// R: one wave of the seal
function AZ_Wave takes unit c, real x, real y returns nothing
    local player p = GetOwningPlayer(c)
    local real v = @R_DMG@ + SS_Bonus(c, 1.0)
    local unit u
    call GroupEnumUnitsInRange(AZ_Enum, x, y, @R_RAD@, null)
    loop
        set u = FirstOfGroup(AZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Enum, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not BlzIsUnitInvulnerable(u) then
            if IsUnitEnemy(u, p) then
                call UnitDamageTarget(c, u, v, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                call AZ_Fx("@HOLY@", GetUnitX(u), GetUnitY(u), 1.0, 255, 210, 120)
            elseif u != c and IsUnitAlly(u, p) then
                call SetWidgetLife(u, GetWidgetLife(u) + v)
                call DestroyEffect(AddSpecialEffectTarget("@HEAL@", u, "origin"))
            endif
        endif
    endloop
    call AZ_Fx("@PILLAR@", x, y, 1.6, 255, 215, 110)
endfunction

function AZ_Fast takes nothing returns nothing
    local integer i = 0
    local integer k
    local boolean done
    local real f
    local real x
    local real y
    local unit u
    loop
        exitwhen i >= AZ_N
        set k = AZ_PK[i]
        set AZ_PT[i] = AZ_PT[i] + 0.03
        set done = false
        if k == 1 then
            set f = RMinBJ(1.0, AZ_PT[i] / AZ_PD[i])
            set x = AZ_PSX[i] + (AZ_PX[i] - AZ_PSX[i]) * f
            set y = AZ_PSY[i] + (AZ_PY[i] - AZ_PSY[i]) * f
            call BlzSetSpecialEffectPosition(AZ_PF[i], x, y, AZ_Z(x, y) + 80.0 + 700.0 * f * (1.0 - f))
            if f >= 1.0 then
                call DestroyEffect(AZ_PF[i])
                call AZ_Erupt(AZ_PU[i], AZ_PX[i], AZ_PY[i], AZ_PL[i])
                set done = true
            endif
        elseif k == 2 then
            set x = AZ_PX[i]
            set y = AZ_PY[i]
            if AZ_PT[i] < 0.6 then
                set f = 320.0 * AZ_PT[i] / 0.6
            elseif AZ_PT[i] > AZ_PD[i] - 0.3 then
                set f = RMaxBJ(0.0, 320.0 * (AZ_PD[i] - AZ_PT[i]) / 0.3)
            else
                set f = 320.0 + 25.0 * Sin(AZ_PT[i] * 3.0 + AZ_PA[i])
            endif
            call BlzSetSpecialEffectPosition(AZ_PF[i], x, y, AZ_Z(x, y) + f)
            if AZ_PT[i] >= AZ_PD[i] then
                call DestroyEffect(AZ_PF[i])
                call AZ_Burst(AZ_PU[i], x, y, AZ_PL[i])
                set done = true
            endif
        elseif k == 3 then
            set u = AZ_PU[i]
            if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 or AZ_PT[i] > AZ_PD[i] then
                set done = true
            else
                set x = GetUnitX(u) + AZ_PV[i] * Cos(AZ_PA[i])
                set y = GetUnitY(u) + AZ_PV[i] * Sin(AZ_PA[i])
                if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) and not IsUnitType(u, UNIT_TYPE_FLYING) then
                    set done = true
                else
                    call SetUnitX(u, x)
                    call SetUnitY(u, y)
                endif
            endif
        elseif k == 4 then
            if AZ_PT[i] >= AZ_PW[i] and AZ_PL[i] < 5 then
                set AZ_PW[i] = AZ_PW[i] + 1.0
                set AZ_PL[i] = AZ_PL[i] + 1
                call AZ_Wave(AZ_PU[i], AZ_PX[i], AZ_PY[i])
            endif
            if AZ_PT[i] >= AZ_PD[i] then
                call DestroyEffect(AZ_PF[i])
                set u = AZ_PU[i]
                if GetWidgetLife(u) > 0.405 then
                    call SetWidgetLife(u, RMaxBJ(1.0, GetWidgetLife(u) - @R_COST@ * GetUnitState(u, UNIT_STATE_MAX_LIFE)))
                    call DestroyEffect(AddSpecialEffectTarget("@WRATH@", u, "overhead"))
                endif
                set done = true
            endif
        elseif k == 5 then
            if AZ_PT[i] >= AZ_PW[i] then
                set AZ_PW[i] = AZ_PW[i] + 0.5
                call GroupEnumUnitsInRange(AZ_Enum, AZ_PX[i], AZ_PY[i], 150.0, null)
                loop
                    set u = FirstOfGroup(AZ_Enum)
                    exitwhen u == null
                    call GroupRemoveUnit(AZ_Enum, u)
                    if AZ_Ok(u, GetOwningPlayer(AZ_PU[i])) and not IsUnitType(u, UNIT_TYPE_FLYING) and GetUnitAbilityLevel(u, 'Bslo') == 0 then
                        call IssueTargetOrder(AZ_Dummy(GetOwningPlayer(AZ_PU[i]), AZ_PX[i], AZ_PY[i], '@SLOWW@', 1), "slow", u)
                    endif
                endloop
            endif
            if AZ_PT[i] >= AZ_PD[i] then
                call DestroyEffect(AZ_PF[i])
                set done = true
            endif
        elseif k == 6 then
            if GetUnitTypeId(AZ_PU[i]) == 0 or AZ_PT[i] >= AZ_PD[i] then
                call AZ_Unfreeze(i)
                set done = true
            endif
        elseif k == 7 then
            if AZ_PT[i] >= AZ_PD[i] then
                call CameraClearNoiseForPlayer(Player(AZ_PL[i]))
                set done = true
            endif
        else
            set done = true
        endif
        if done then
            call AZ_Del(i)
        else
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- the spells
function AZ_CastQ takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, '@Q@')
    local integer i = AZ_New(1, c, AddSpecialEffect("@ORB@", GetUnitX(c), GetUnitY(c)), GetSpellTargetX(), GetSpellTargetY(), 2.0)
    if i >= 0 then
        set AZ_PSX[i] = GetUnitX(c)
        set AZ_PSY[i] = GetUnitY(c)
        set AZ_PL[i] = lv
        call BlzSetSpecialEffectScale(AZ_PF[i], 1.4)
        call BlzSetSpecialEffectColor(AZ_PF[i], 200, 140, 255)
    endif
    call AZ_Fx("@RING@", GetSpellTargetX(), GetSpellTargetY(), AZ_QR[lv] / 300.0, 200, 140, 255)
    set c = null
endfunction

function AZ_CastW takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, '@W@')
    local integer n = 0
    local integer i
    local real a
    local real d
    local real x
    local real y
    loop
        exitwhen n >= AZ_WOrbs[lv]
        set a = GetRandomReal(0.0, 6.2832)
        set d = GetRandomReal(200.0, AZ_WDist[lv])
        set x = GetUnitX(c) + d * Cos(a)
        set y = GetUnitY(c) + d * Sin(a)
        set i = AZ_New(2, c, AddSpecialEffect("@WORB@", x, y), x, y, GetRandomReal(AZ_WF0[lv], AZ_WF1[lv]))
        if i >= 0 then
            set AZ_PL[i] = lv
            set AZ_PA[i] = a
            call BlzSetSpecialEffectColor(AZ_PF[i], 185, 165, 255)
        endif
        set n = n + 1
    endloop
    call AZ_Fx("@WSPAWN@", GetUnitX(c), GetUnitY(c), 1.6, 185, 165, 255)
    set c = null
endfunction

function AZ_CastR takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer i = AZ_New(4, c, AddSpecialEffect("@MARKER@", GetSpellTargetX(), GetSpellTargetY()), GetSpellTargetX(), GetSpellTargetY(), 5.0)
    if i >= 0 then
        set AZ_PW[i] = 0.5
        call BlzSetSpecialEffectScale(AZ_PF[i], 8.0)
        call BlzSetSpecialEffectColorByPlayer(AZ_PF[i], Player(4))
    endif
    set c = null
endfunction

function AZ_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == '@Q@' then
        call AZ_CastQ()
    elseif id == '@W@' then
        call AZ_CastW()
    elseif id == '@R@' then
        call AZ_CastR()
    endif
endfunction

function AZ_CritText takes unit v, real d returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, I2S(R2I(d)) + "!", 0.024)
    call SetTextTagPosUnit(t, v, 30.0)
    call SetTextTagColor(t, 200, 130, 255, 255)
    call SetTextTagVelocity(t, 0.0, 0.04)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 2.0)
    call SetTextTagFadepoint(t, 1.5)
    set t = null
endfunction

// attacks only (damage type normal): Royal Contempt, the crits of the Envoy / the Shards, buildings x2
function AZ_OnDamage takes nothing returns nothing
    local unit s = GetEventDamageSource()
    local unit v = GetTriggerUnit()
    local real d = GetEventDamage()
    local player p
    local integer pid
    local integer lv
    local real ch
    local boolean night
    if d <= 0.0 or s == null or BlzGetEventDamageType() != DAMAGE_TYPE_NORMAL or not IsUnitRace(s, RACE_NIGHTELF) then
        set s = null
        set v = null
        return
    endif
    set p = GetOwningPlayer(s)
    set pid = GetPlayerId(p)
    if pid > 11 or not IsUnitEnemy(v, p) then
        set s = null
        set v = null
        return
    endif
    set night = AZ_Night()
    if AZ_IsAz(s) then
        set lv = GetUnitAbilityLevel(s, '@E@')
        if lv > 0 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and GetRandomReal(0.0, 1.0) < AZ_EChance[lv] then
            set d = d + AZ_EDmg[lv] + SS_Bonus(s, 1.0)
            call AZ_Fx("@HOWL@", GetUnitX(v), GetUnitY(v), 0.7, 210, 140, 255)
            call IssueTargetOrder(AZ_Dummy(p, GetUnitX(v), GetUnitY(v), '@HUMBLE@', 1), "innerfire", v)
        endif
    endif
    if IsUnitType(s, UNIT_TYPE_STRUCTURE) or IsUnitType(s, UNIT_TYPE_ANCIENT) then
        if AZ_Envoy[pid] then
            set d = d * 2.0
        endif
    endif
    if not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
        set ch = 0.0
        if night and not IsUnitType(s, UNIT_TYPE_HERO) then
            set ch = AZ_WCrit[pid]
        endif
        if AZ_Envoy[pid] then
            set ch = (0.10 + ch) * 2.0
        endif
        if ch > 0.0 and GetRandomReal(0.0, 1.0) < ch then
            if AZ_Envoy[pid] and night then
                set d = d * 3.0
            else
                set d = d * 2.0
            endif
            call AZ_CritText(v, d)
        endif
    endif
    call BlzSetEventDamage(d)
    set s = null
    set v = null
endfunction

//---------------------------------------------------------------- Blessing / Envoy of Nordrassil and the Shards
function AZ_Restore takes unit u returns nothing
    local integer k = GetHandleId(u)
    if LoadBoolean(AZ_HT, k, 32) then
        call BlzSetUnitRealField(u, UNIT_RF_HIT_POINTS_REGENERATION_RATE, LoadReal(AZ_HT, k, 30))
        call BlzSetUnitRealField(u, UNIT_RF_MANA_REGENERATION, LoadReal(AZ_HT, k, 31))
    endif
    if LoadBoolean(AZ_HT, k, 33) then
        call SetUnitMoveSpeed(u, GetUnitDefaultMoveSpeed(u))
    endif
    call AZ_Fix(u, '@ARMYAS@', 0)
    call AZ_SetArmor(u, '@BLDARM@', 34, 0)
    call RemoveSavedBoolean(AZ_HT, k, 32)
    call RemoveSavedBoolean(AZ_HT, k, 33)
    call RemoveSavedReal(AZ_HT, k, 30)
    call RemoveSavedReal(AZ_HT, k, 31)
    call RemoveSavedInteger(AZ_HT, k, 36)
endfunction

function AZ_Apply takes unit u, integer pid, boolean night returns nothing
    local integer k = GetHandleId(u)
    local boolean bld = IsUnitType(u, UNIT_TYPE_STRUCTURE)
    local boolean hero = IsUnitType(u, UNIT_TYPE_HERO)
    local real bh
    local real bm
    local real hp
    local real mp
    local integer want
    // the unit's own regeneration, read once; after a morph (new unit type) read again, but only if the field no
    // longer holds what we set (the morph reset it) - never take our own doubled value as the base
    if not LoadBoolean(AZ_HT, k, 32) then
        call SaveReal(AZ_HT, k, 30, BlzGetUnitRealField(u, UNIT_RF_HIT_POINTS_REGENERATION_RATE))
        call SaveReal(AZ_HT, k, 31, BlzGetUnitRealField(u, UNIT_RF_MANA_REGENERATION))
        call SaveBoolean(AZ_HT, k, 32, true)
        call SaveInteger(AZ_HT, k, 36, GetUnitTypeId(u))
    elseif LoadInteger(AZ_HT, k, 36) != GetUnitTypeId(u) then
        call SaveInteger(AZ_HT, k, 36, GetUnitTypeId(u))
        if RAbsBJ(BlzGetUnitRealField(u, UNIT_RF_HIT_POINTS_REGENERATION_RATE) - LoadReal(AZ_HT, k, 37)) > 0.001 then
            call SaveReal(AZ_HT, k, 30, BlzGetUnitRealField(u, UNIT_RF_HIT_POINTS_REGENERATION_RATE))
        endif
        if RAbsBJ(BlzGetUnitRealField(u, UNIT_RF_MANA_REGENERATION) - LoadReal(AZ_HT, k, 38)) > 0.001 then
            call SaveReal(AZ_HT, k, 31, BlzGetUnitRealField(u, UNIT_RF_MANA_REGENERATION))
        endif
    endif
    set bh = LoadReal(AZ_HT, k, 30)
    set bm = LoadReal(AZ_HT, k, 31)
    set hp = bh
    set mp = bm
    if bld then
        set hp = bh + AZ_WBld[pid]
    else
        if AZ_Bless[pid] then
            set hp = 2.0 * bh
            set mp = 2.0 * bm
            if hero then
                set hp = hp + 0.05 * GetHeroStr(u, true)
                set mp = mp + 0.05 * GetHeroInt(u, true)
            endif
        endif
        if not hero then
            set hp = hp + AZ_WHp[pid]
            set mp = mp + AZ_WMp[pid]
        endif
    endif
    if RAbsBJ(BlzGetUnitRealField(u, UNIT_RF_HIT_POINTS_REGENERATION_RATE) - hp) > 0.001 then
        call BlzSetUnitRealField(u, UNIT_RF_HIT_POINTS_REGENERATION_RATE, hp)
    endif
    if RAbsBJ(BlzGetUnitRealField(u, UNIT_RF_MANA_REGENERATION) - mp) > 0.001 then
        call BlzSetUnitRealField(u, UNIT_RF_MANA_REGENERATION, mp)
    endif
    call SaveReal(AZ_HT, k, 37, hp)
    call SaveReal(AZ_HT, k, 38, mp)
    // +50% move speed at night (Xavius keeps his own night speed)
    if not bld and GetUnitTypeId(u) != 'H0XV' then
        if AZ_Bless[pid] and night then
            call SetUnitMoveSpeed(u, GetUnitDefaultMoveSpeed(u) * 1.5)
            call SaveBoolean(AZ_HT, k, 33, true)
        elseif LoadBoolean(AZ_HT, k, 33) then
            call SetUnitMoveSpeed(u, GetUnitDefaultMoveSpeed(u))
            call SaveBoolean(AZ_HT, k, 33, false)
        endif
    endif
    if not hero then
        call AZ_Fix(u, '@ARMYAS@', AZ_WAs[pid])
    endif
    // Envoy: buildings and Ancients double armor
    set want = 0
    if AZ_Envoy[pid] and (bld or IsUnitType(u, UNIT_TYPE_ANCIENT)) then
        set want = R2I(BlzGetUnitArmor(u) - I2R(IMaxBJ(0, LoadInteger(AZ_HT, k, 34))) + 0.5)
    endif
    call AZ_SetArmor(u, '@BLDARM@', 34, want)
endfunction

function AZ_Sweep takes integer pid returns nothing
    local unit u
    local boolean night = AZ_Night()
    call GroupEnumUnitsOfPlayer(AZ_Enum, Player(pid), null)
    loop
        set u = FirstOfGroup(AZ_Enum)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Enum, u)
        if IsUnitRace(u, RACE_NIGHTELF) and GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call AZ_Apply(u, pid, night)
        endif
    endloop
endfunction

// attribute bonus as a tracked delta on the hero's base stats (like vw_code.j VW_Stats)
function AZ_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(AZ_HT, id, 20)
    local integer da = a - LoadInteger(AZ_HT, id, 21)
    local integer dn = n - LoadInteger(AZ_HT, id, 22)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    // Strength raises the life even of a fallen hero (scripts then take him for alive): he gets it when he is back
    if ds < 0 or (ds > 0 and not IsUnitType(u, UNIT_TYPE_DEAD)) then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(AZ_HT, id, 20, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(AZ_HT, id, 21, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(AZ_HT, id, 22, n)
    endif
endfunction

function AZ_Bearer takes unit u returns boolean
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real arm = 0.0
    local real agi = 0.0
    local real al = 0.0
    local boolean any = false
    loop
        exitwhen i >= @NI@
        if UnitHasItemOfTypeBJ(u, AZ_IId[i]) and pid <= 11 then
            set any = true
            set arm = arm + AZ_IArm[i] * food
            set agi = agi + AZ_IAgi[i] * food
            set al = al + AZ_IAll[i] * food
            set AZ_WAs[pid] = IMaxBJ(AZ_WAs[pid], AZ_IAs[i])
            set AZ_WHp[pid] = RMaxBJ(AZ_WHp[pid], AZ_IHp[i])
            set AZ_WMp[pid] = RMaxBJ(AZ_WMp[pid], AZ_IMp[i])
            set AZ_WCrit[pid] = RMaxBJ(AZ_WCrit[pid], AZ_ICrit[i])
            set AZ_WBld[pid] = RMaxBJ(AZ_WBld[pid], AZ_IBld[i])
        endif
        set i = i + 1
    endloop
    call AZ_SetArmor(u, '@BEARARM@', 35, R2I(arm))
    call AZ_Stats(u, R2I(al), R2I(agi + al), R2I(al))
    return any
endfunction

//---------------------------------------------------------------- the trial of Lady Malande
function AZ_Start takes unit h, boolean again returns nothing
    local player p = GetOwningPlayer(h)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer t = 0
    local integer i = 0
    local integer k = GetHandleId(h)
    local unit e
    loop
        exitwhen i >= @NT@
        if food >= AZ_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@BOSS@', x, y, a * bj_RADTODEG + 180.0)
    call BlzSetUnitMaxHP(e, AZ_THp[t])
    call SetUnitState(e, UNIT_STATE_LIFE, I2R(AZ_THp[t]))
    call BlzSetUnitBaseDamage(e, AZ_TDmin[t] - 1, 0)
    call BlzSetUnitDiceNumber(e, 1, 0)
    call BlzSetUnitDiceSides(e, AZ_TDmax[t] - AZ_TDmin[t] + 1, 0)
    call BlzSetUnitAttackCooldown(e, AZ_TCd[t], 0)
    call BlzSetUnitArmor(e, I2R(AZ_TArm[t]))
    call SaveUnitHandle(AZ_HT, GetHandleId(e), 50, h)
    call SaveInteger(AZ_HT, GetHandleId(e), 51, t)
    call SaveInteger(AZ_HT, GetHandleId(e), 52, AZ_TArm[t])
    call TriggerRegisterUnitEvent(AZ_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(AZ_HT, k, 0, 1)
    call SaveUnitHandle(AZ_HT, k, 1, e)
    call SaveInteger(AZ_HT, k, 3, 0)
    call SaveInteger(AZ_HT, k, 4, 0)
    call SaveInteger(AZ_HT, k, 7, 0)
    call SaveInteger(AZ_HT, k, 9, 0)
    call SaveInteger(AZ_HT, k, 12, 0)
    call SaveInteger(AZ_HT, k, 13, 0)
    call SaveInteger(AZ_HT, k, 5, 2)
    call SaveInteger(AZ_HT, k, 6, t)
    call AZ_Fx("@RESTARGET@", x, y, 1.0, 255, 240, 200)
    call AZ_Fx("@SHIELD@", x, y, 1.0, 255, 240, 200)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cfffff2c0Lady Malande|r comes to judge " + GetPlayerName(p) + "'s Queen Azshara (" + I2S(food) + " food).")
    if again then
        call SaveInteger(AZ_HT, k, 6, -1)
        call AZ_SayM(e, "@L_RETURN@")
    else
        call AZ_SayM(e, AZ_LIn[t])
    endif
    set e = null
endfunction

function AZ_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(AZ_HT, GetHandleId(h), 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call AZ_SayM(e, "@L_WITHDRAW@")
            call AZ_Fx("@SHIELD@", GetUnitX(e), GetUnitY(e), 1.0, 255, 240, 200)
            call FlushChildHashtable(AZ_HT, GetHandleId(e))
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(AZ_HT, GetHandleId(h), 1)
    endif
    call SaveInteger(AZ_HT, GetHandleId(h), 0, 3)
    set e = null
endfunction

function AZ_Ceremony takes unit h returns nothing
    local integer k = GetHandleId(h)
    call SaveInteger(AZ_HT, k, 0, 4)
    call SaveInteger(AZ_HT, k, 2, 3)
    call SetUnitInvulnerable(h, true)
    call BlzPauseUnitEx(h, true)
    call AZ_Fx("@PILLAR@", GetUnitX(h), GetUnitY(h), 2.0, 255, 215, 110)
    call AZ_Fx("@TRANQ@", GetUnitX(h), GetUnitY(h), 1.0, 255, 220, 140)
    call DestroyEffect(AddSpecialEffectTarget("@SHIELD@", h, "origin"))
    call AZ_SayA(h, "@L_ASCEND@")
endfunction

function AZ_OnBossDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(AZ_HT, k, 50)
    local integer t = LoadInteger(AZ_HT, k, 51)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call FlushChildHashtable(AZ_HT, k)
    call CreateItem(AZ_IId[t], x, y)
    call AZ_Fx("@SHIELD@", x, y, 1.2, 255, 240, 200)
    call PingMinimap(x, y, 4.0)
    call AZ_SayM(e, AZ_LOut[t])
    call Msg("Lady Malande leaves the |cffc080ff" + AZ_IName[t] + "|r behind.")
    if h != null and GetUnitTypeId(h) != 0 then
        call RemoveSavedHandle(AZ_HT, GetHandleId(h), 1)
        call SaveInteger(AZ_HT, GetHandleId(h), 7, 0)
        if GetWidgetLife(h) > 0.405 then
            call AZ_Ceremony(h)
        else
            call SaveInteger(AZ_HT, GetHandleId(h), 0, 5)
        endif
    endif
    set e = null
    set h = null
endfunction

// one second of the fight: Divine Wrath, Light's Judgement, Reflective Shield, Circle of Healing, her lines
function AZ_Fight takes unit h, unit e returns nothing
    local integer k = GetHandleId(h)
    local integer t = LoadInteger(AZ_HT, GetHandleId(e), 51)
    local integer s = LoadInteger(AZ_HT, k, 3) + 1
    local integer said = LoadInteger(AZ_HT, k, 4)
    local integer n
    local real pct = GetWidgetLife(e) / GetUnitState(e, UNIT_STATE_MAX_LIFE)
    local unit u
    call SaveInteger(AZ_HT, k, 3, s)
    if GetUnitCurrentOrder(e) == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
    // Azshara's answer two seconds after Malande appears
    set n = LoadInteger(AZ_HT, k, 5)
    if n > 0 then
        set n = n - 1
        call SaveInteger(AZ_HT, k, 5, n)
        if n == 0 then
            if LoadInteger(AZ_HT, k, 6) < 0 then
                call AZ_SayA(h, "@L_ARETURN@")
            else
                call AZ_SayA(h, AZ_LRe[LoadInteger(AZ_HT, k, 6)])
            endif
        endif
    endif
    if pct <= 0.75 and ModuloInteger(said, 2) == 0 then
        set said = said + 1
        call AZ_SayM(e, "@L_M75@")
    endif
    if pct <= 0.50 and ModuloInteger(said / 2, 2) == 0 then
        set said = said + 2
        call AZ_SayM(e, "@L_M50@")
        call AZ_SayA(h, "@L_A50@")
    endif
    if pct <= 0.25 and ModuloInteger(said / 4, 2) == 0 then
        set said = said + 4
        call AZ_SayM(e, "@L_M25@")
    endif
    call SaveInteger(AZ_HT, k, 4, said)
    // Divine Wrath: every 8 s a holy strike on Azshara, then 4 s of burning
    if ModuloInteger(s, 8) == 3 then
        call DestroyEffect(AddSpecialEffectTarget("@HOLY@", h, "origin"))
        call UnitDamageTarget(e, h, AZ_TWrath[t], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        call SaveInteger(AZ_HT, k, 7, 4)
    elseif LoadInteger(AZ_HT, k, 7) > 0 then
        call SaveInteger(AZ_HT, k, 7, LoadInteger(AZ_HT, k, 7) - 1)
        call DestroyEffect(AddSpecialEffectTarget("@WRATH@", h, "overhead"))
        call UnitDamageTarget(e, h, AZ_TWDot[t], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    endif
    // Light's Judgement: every 12 s the spot where Azshara stands is marked, 2 s later the light strikes
    if ModuloInteger(s, 12) == 6 then
        call SaveReal(AZ_HT, k, 10, GetUnitX(h))
        call SaveReal(AZ_HT, k, 11, GetUnitY(h))
        call SaveInteger(AZ_HT, k, 9, 2)
        set n = 0
        loop
            exitwhen n >= 8
            call AZ_Fx("@HOLY@", GetUnitX(h) + 330.0 * Cos(n * 0.7854), GetUnitY(h) + 330.0 * Sin(n * 0.7854), 1.0, 255, 240, 200)
            set n = n + 1
        endloop
        call AZ_Float(e, "@L_JUDGE@", 255, 242, 192)
    elseif LoadInteger(AZ_HT, k, 9) > 0 then
        set n = LoadInteger(AZ_HT, k, 9) - 1
        call SaveInteger(AZ_HT, k, 9, n)
        if n == 0 then
            call AZ_Fx("@PILLAR@", LoadReal(AZ_HT, k, 10), LoadReal(AZ_HT, k, 11), 1.3, 255, 240, 200)
            call AZ_Fx("@CLAP@", LoadReal(AZ_HT, k, 10), LoadReal(AZ_HT, k, 11), 1.0, 255, 240, 200)
            call GroupEnumUnitsInRange(AZ_Enum, LoadReal(AZ_HT, k, 10), LoadReal(AZ_HT, k, 11), 350.0, null)
            loop
                set u = FirstOfGroup(AZ_Enum)
                exitwhen u == null
                call GroupRemoveUnit(AZ_Enum, u)
                if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, Player(PLAYER_NEUTRAL_AGGRESSIVE)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                    call UnitDamageTarget(e, u, AZ_TJudge[t], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                endif
            endloop
        endif
    endif
    // Reflective Shield: every 20 s more armor for 10 s
    if ModuloInteger(s, 20) == 2 then
        call SaveInteger(AZ_HT, k, 12, 10)
        call BlzSetUnitArmor(e, I2R(LoadInteger(AZ_HT, GetHandleId(e), 52) + AZ_TShield[t]))
        call DestroyEffect(AddSpecialEffectTarget("@SHIELD@", e, "origin"))
    elseif LoadInteger(AZ_HT, k, 12) > 0 then
        set n = LoadInteger(AZ_HT, k, 12) - 1
        call SaveInteger(AZ_HT, k, 12, n)
        if n == 0 then
            call BlzSetUnitArmor(e, I2R(LoadInteger(AZ_HT, GetHandleId(e), 52)))
        endif
    endif
    // Circle of Healing: below half her life, 10% back every 15 s
    set n = LoadInteger(AZ_HT, k, 13)
    if n > 0 then
        call SaveInteger(AZ_HT, k, 13, n - 1)
    elseif pct < 0.5 then
        call SaveInteger(AZ_HT, k, 13, 15)
        call SetWidgetLife(e, GetWidgetLife(e) + 0.10 * GetUnitState(e, UNIT_STATE_MAX_LIFE))
        call DestroyEffect(AddSpecialEffectTarget("@HEAL@", e, "origin"))
        call AZ_Fx("@HOLY@", GetUnitX(e), GetUnitY(e), 1.3, 255, 240, 200)
    endif
    set u = null
endfunction

function AZ_Hero takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer st = LoadInteger(AZ_HT, k, 0)
    local integer pid = GetPlayerId(GetOwningPlayer(h))
    local unit e
    if GetWidgetLife(h) > 0.405 then
        if pid <= 11 then
            set AZ_Bless[pid] = true
            if GetUnitTypeId(h) == '@ALT@' then
                set AZ_Envoy[pid] = true
            endif
        endif
        if UnitHasItemOfTypeBJ(h, '@CROWN@') then
            call BlzSetUnitAbilityCooldown(h, '@R@', 0, @R_CDC@)
        else
            call BlzSetUnitAbilityCooldown(h, '@R@', 0, @R_CD@)
        endif
        if st == 1 then
            set e = LoadUnitHandle(AZ_HT, k, 1)
            if e != null and GetWidgetLife(e) > 0.405 then
                call AZ_Fight(h, e)
            endif
        elseif st == 4 then
            call SaveInteger(AZ_HT, k, 2, LoadInteger(AZ_HT, k, 2) - 1)
            if LoadInteger(AZ_HT, k, 2) <= 0 then
                call BlzPauseUnitEx(h, false)
                call SetUnitInvulnerable(h, false)
                call SaveInteger(AZ_HT, k, 0, 2)
                call Msg("|cffffcc00Queen Azshara|r (" + GetPlayerName(GetOwningPlayer(h)) + ") ascends the throne: |cffc080ffLight of Lights, Envoy of Nordrassil.|r")
            endif
        elseif st == 5 then
            call AZ_Ceremony(h)
        elseif st == 2 then
            // the morph to the Highborne form (retried until it took)
            if GetUnitTypeId(h) == '@HERO@' then
                if GetUnitAbilityLevel(h, '@MORPH@') == 0 then
                    call UnitAddAbility(h, '@MORPH@')
                    call UnitMakeAbilityPermanent(h, true, '@MORPH@')
                endif
                call IssueImmediateOrder(h, "robogoblin")
            elseif not LoadBoolean(AZ_HT, k, 14) then
                call SaveBoolean(AZ_HT, k, 14, true)
                call BlzUnitDisableAbility(h, '@MORPH@', true, true)
                call SetPlayerTechMaxAllowed(GetOwningPlayer(h), '@HERO@', 0)
                call AZ_Fx("@PILLAR@", GetUnitX(h), GetUnitY(h), 1.5, 255, 215, 110)
            endif
        elseif GetUnitTypeId(h) == '@HERO@' and GetHeroLevel(h) >= 10 then
            call AZ_Start(h, st == 3)
        endif
    elseif st == 1 then
        call AZ_Withdraw(h)
    endif
    set e = null
endfunction

//---------------------------------------------------------------- one second
function AZ_Track takes unit u returns nothing
    if AZ_IsAz(u) and not IsUnitIllusion(u) and not IsUnitInGroup(u, AZ_Heroes) then
        call GroupAddUnit(AZ_Heroes, u)
    endif
endfunction

function AZ_OnEnter takes nothing returns nothing
    call AZ_Track(GetTriggerUnit())
endfunction

function AZ_OnSold takes nothing returns nothing
    call AZ_Track(GetSoldUnit())
endfunction

function AZ_OnPick takes nothing returns nothing
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= @NI@
        if id == AZ_IId[i] and not IsUnitInGroup(GetTriggerUnit(), AZ_Bear) then
            call GroupAddUnit(AZ_Bear, GetTriggerUnit())
        endif
        set i = i + 1
    endloop
endfunction

function AZ_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if not IsUnitType(u, UNIT_TYPE_HERO) and HaveSavedBoolean(AZ_HT, GetHandleId(u), 32) then
        call AZ_Restore(u)
        call FlushChildHashtable(AZ_HT, GetHandleId(u))
    endif
    set u = null
endfunction

function AZ_Tick takes nothing returns nothing
    local unit u
    local integer i = 0
    local boolean on
    call AZ_Purge(AZ_Heroes)
    call AZ_Purge(AZ_Bear)
    loop
        exitwhen i > 11
        set AZ_Bless[i] = false
        set AZ_Envoy[i] = false
        set AZ_WAs[i] = 0
        set AZ_WHp[i] = 0.0
        set AZ_WMp[i] = 0.0
        set AZ_WCrit[i] = 0.0
        set AZ_WBld[i] = 0.0
        set i = i + 1
    endloop
    call GroupClear(AZ_Keep)
    loop
        set u = FirstOfGroup(AZ_Heroes)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Heroes, u)
        if GetUnitTypeId(u) != 0 then
            call GroupAddUnit(AZ_Keep, u)
            call AZ_Hero(u)
        endif
    endloop
    call AZ_Back(AZ_Keep, AZ_Heroes)
    loop
        set u = FirstOfGroup(AZ_Bear)
        exitwhen u == null
        call GroupRemoveUnit(AZ_Bear, u)
        if GetUnitTypeId(u) != 0 then
            if AZ_Bearer(u) then
                call GroupAddUnit(AZ_Keep, u)
            endif
        endif
    endloop
    call AZ_Back(AZ_Keep, AZ_Bear)
    set i = 0
    loop
        exitwhen i > 11
        set on = AZ_Bless[i] or AZ_WAs[i] > 0
        if on or AZ_Was[i] then
            call AZ_Sweep(i)
        endif
        set AZ_Was[i] = on
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- sandbox buttons (testmap.py): set AZ_TestP first
function AZ_TestEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    if GetOwningPlayer(h) == AZ_TestP and GetUnitTypeId(h) == '@HERO@' and GetWidgetLife(h) > 0.405 then
        if AZ_TestMode == 1 and LoadInteger(AZ_HT, k, 0) != 1 then
            if GetHeroLevel(h) < 10 then
                call SetHeroLevel(h, 10, false)
            endif
            call AZ_Start(h, false)
        elseif AZ_TestMode == 2 then
            if LoadInteger(AZ_HT, k, 0) == 1 then
                call AZ_Withdraw(h)
            endif
            call AZ_Ceremony(h)
        endif
    endif
    set h = null
endfunction

function AZ_TestTrial takes nothing returns nothing
    set AZ_TestMode = 1
    call ForGroup(AZ_Heroes, function AZ_TestEach)
endfunction

function AZ_TestAscend takes nothing returns nothing
    set AZ_TestMode = 2
    call ForGroup(AZ_Heroes, function AZ_TestEach)
endfunction

function AZ_Init takes nothing returns nothing
    local trigger t
    set AZ_HT = InitHashtable()
    set AZ_Heroes = CreateGroup()
    set AZ_Bear = CreateGroup()
    set AZ_Keep = CreateGroup()
    set AZ_Enum = CreateGroup()
    set AZ_Hit = CreateGroup()
    set AZ_Swap = CreateGroup()
    set AZ_Loc = Location(0.0, 0.0)
    call AZ_Data()
    set AZ_TrgDie = CreateTrigger()
    call TriggerAddAction(AZ_TrgDie, function AZ_OnBossDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function AZ_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function AZ_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function AZ_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function AZ_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function AZ_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function AZ_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function AZ_Tick)
    call TimerStart(CreateTimer(), 0.03, true, function AZ_Fast)
    set t = null
endfunction

'''

GLOBALS = '''    // ---- Queen Azshara (azshara.py)
    hashtable AZ_HT = null
    group AZ_Heroes = null
    group AZ_Bear = null
    group AZ_Keep = null
    group AZ_Enum = null
    group AZ_Hit = null
    group AZ_Swap = null
    group AZ_Dst = null
    location AZ_Loc = null
    trigger AZ_TrgDie = null
    player AZ_TestP = null
    integer AZ_TestMode = 0
    integer AZ_N = 0
    integer array AZ_PK
    unit array AZ_PU
    effect array AZ_PF
    real array AZ_PX
    real array AZ_PY
    real array AZ_PSX
    real array AZ_PSY
    real array AZ_PT
    real array AZ_PD
    real array AZ_PV
    real array AZ_PA
    real array AZ_PW
    integer array AZ_PL
    boolean array AZ_Bless
    boolean array AZ_Envoy
    boolean array AZ_Was
    integer array AZ_WAs
    real array AZ_WHp
    real array AZ_WMp
    real array AZ_WCrit
    real array AZ_WBld
    integer array AZ_TFood
    integer array AZ_THp
    integer array AZ_TDmin
    integer array AZ_TDmax
    real array AZ_TCd
    integer array AZ_TArm
    real array AZ_TWrath
    real array AZ_TWDot
    real array AZ_TJudge
    integer array AZ_TShield
    string array AZ_LIn
    string array AZ_LRe
    string array AZ_LOut
    integer array AZ_IId
    string array AZ_IName
    real array AZ_IArm
    real array AZ_IAgi
    real array AZ_IAll
    integer array AZ_IAs
    real array AZ_IHp
    real array AZ_IMp
    real array AZ_ICrit
    real array AZ_IBld
    real array AZ_QDmg
    real array AZ_QCap
    real array AZ_QR
    real array AZ_QFz
    real array AZ_WDmg
    integer array AZ_WOrbs
    real array AZ_WDist
    real array AZ_WF0
    real array AZ_WF1
    real array AZ_EChance
    real array AZ_EDmg
'''


def jass():
    s = trialrerun.patch(JASS, **RR).replace('@DATA@', _data())
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 60:s.index('@') + 60]
    return s
