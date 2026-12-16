"""Xavius, Yrel, Sire Denathrius, Zovaal the Jailer and Jan-xi: five heroes for the Hall of Legends II.

Models (the user's own downloads, read as data only; full detail, single-player maps):
  Elite Satyr (Lord Xavius)          FerSZ
  Yrel [High Exarch] - Draenei        Dartz, Blizzard Entertainment (Classic icon set)
  Sire Denathrius V2.0                Sarsaparilla (animations after 皇太極), TianJiYiPin, Missing Shadowsong; icon set
  Zovaal The Jailer                   FerSZ (sponsor Missing Shadowsong); icon set
  Jan-xi                              Lazyman

Spells - Blizzard hero abilities with their own numbers where they fit, plus unused spells from the packs the user
gave (rewritten for 1.24 with local variables):
  Xavius     (AGI, melee)  Q Nightmare Blades (Cross Fire)  W Link of Horror  E Tormenting Swipe (cleave)  R Doom
  Yrel       (STR, melee)  star-knight support (2026-11-30, user: 'like Taric in LoL, but stronger and wider'):
                           innate Valor, Q Starlight Mending, W Bulwark Bond (link), E Blinding Lance, R Astral Sanctuary
  Denathrius (STR, melee)  Q Night Hunter (Drag)  W Cleansing Pain (Fire Grip)  E Ravage (Demonic Fists)
                           R Hand of Destruction (Fatal Strike)
  Zovaal     (STR, melee)  Q Decimator (impale)  W Torment (war stomp)  E Carapace of Domination  R Relentless
                           Domination (charm)
  Jan-xi     (STR, melee)  reworked 2026-12-09 in janxi.py (innate Titan Construct, the trial of the Vaults at
                           level 10); this module keeps his model and Hall button
"""
import os
import struct

from mpq import MPQ
import janxi
import nerzhul
import kaelthas

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
DD_PACK = os.environ.get('MAPGEN_DDPACK', os.path.join(M, 'DD Universal Pack v5.1c', 'DD Universal Pack v5.1c.w3x'))
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

XAVIUS, YREL, DENATHRIUS, ZOVAAL, JANXI = 'H0XV', 'H0YR', 'H0DN', 'H0ZV', 'H0JX'
HEROES = [(XAVIUS, 'Xavius'), (YREL, 'Yrel'), (DENATHRIUS, 'Denathrius'), (ZOVAAL, 'Zovaal'), (JANXI, 'Jan-xi')]
DUMMY = 'h0H0'
assert (nerzhul.HERO, nerzhul.DUMMY) == (YREL, DUMMY)
assert kaelthas.HERO == DENATHRIUS

_Y = os.path.join(M, 'Yrel High Exarch - Draenei')
_YI = os.path.join(_Y, 'assets', 'High Exarch Yrel - Draenei (Unit  Hero)', 'High Exarch Yrel - Warcraft III Classic')
_D = os.path.join(M, 'Sire Denathrius')
_Z = os.path.join(M, 'Zovaal The Jailer')
_J = os.path.join(M, 'Jan-xi')
OWN_FILES = {
    'war3mapImported\\Xavius.mdx': os.path.join(M, 'Elite Satyr', 'FerSZXaviusBlack1.mdx'),
    'war3mapImported\\HighExarchYrel.mdx': os.path.join(_Y, 'HighExarchYel.mdx'),
    P + 'BTNHighExarchYrel.blp': os.path.join(_YI, 'BTNHighExarchYel.blp'),
    PD + 'DISBTNHighExarchYrel.blp': os.path.join(_YI, 'DISBTNHighExarchYel.blp'),
    'war3mapImported\\Denathrius.mdx': os.path.join(_D, 'Denathrius V2.0.mdx'),
    'Denathrius.blp': os.path.join(_D, 'Denathrius.blp'),
    P + 'BTNSireDenathrius.blp': os.path.join(_D, 'assets', 'Sire Denathrius', 'BTNBOSSSireDenathrius.blp'),
    PD + 'DISBTNSireDenathrius.blp': os.path.join(_D, 'assets', 'Sire Denathrius', 'DISBTNBOSSSireDenathrius.blp'),
    'war3mapImported\\Zovaal.mdx': os.path.join(_Z, 'ZovaalByFerSZ3.mdx'),
    P + 'BTNZovaal.blp': os.path.join(_Z, 'assets', 'BTNZovaal The Jailer', 'BTNZovaal The Jailer.blp'),
    PD + 'DISBTNZovaal.blp': os.path.join(_Z, 'assets', 'BTNZovaal The Jailer', 'DISBTNZovaal The Jailer.blp'),
    'war3mapImported\\Jan-xi.mdx': os.path.join(_J, 'Jan-xi.mdx'),
}
for _t in ('buckle_plate_raidpaladinmythic_o_01_gold', 'cape_cloth_b_01gold', 'creaturedisplayextra-130257_hd',
           'draeneifemale_hd_hair_color_3483772', 'eyes00_00_3486137', 'mace_2h_paladin_d_01',
           'shoulder_plate_raidpaladin_o_01_gold'):
    OWN_FILES[_t + '.blp'] = os.path.join(_Y, _t + '.blp')
for _t in ('Armor', 'Body', 'Hair', 'Sword'):
    OWN_FILES['Jan-xi %s.blp' % _t] = os.path.join(_J, 'Jan-xi %s.blp' % _t)
PACK_FILES = ['war3mapImported\\instantdummy.mdx']

ZN = {'Ufn1': 0.0, 'Ufn2': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01}      # Frost Nova with no effect: unit target
ZT = {'Htc1': 0.0, 'Htc3': 0.0, 'Htc4': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}   # no-target
ZC = {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs4': 1.0, 'aare': 1.0, 'amat': ''}            # Carrion Swarm with no effect: point
ZB = {'Htb1': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'amat': '', 'amsp': 5000}         # Storm Bolt with no effect: unit target
ZW = {'Wrs1': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}           # War Stomp with no effect: no target
# one hero never gets two abilities on the same base: they would share an order id and conflict
UNIT_TARGET = 'enemies,ground,neutral,organic,mechanical'
# (id, base, slot, hotkey, name, icon (None = the base ability's own), levels, mana, cooldown, tips or None, fields)
SPELLS = {
    XAVIUS: [
        ('A0H1', 'AUcs', 0, 'Q', 'Nightmare Blades', P + 'BTNDevourMagic.blp', 3, [100] * 3, [12] * 3,
         ['Two nightmare rifts open at Xavius\' sides and fire blades toward the target point: %d damage to each enemy '
          'in either line.|n|n|cffffcc00Cooldown:|r 12 seconds.' % d for d in (75, 125, 175)],
         dict(ZC, aran=800.0)),
        ('A0H2', 'AUfn', 1, 'W', 'Link of Horror', P + 'BTNSpiritLink.blp', 3, [90] * 3, [14] * 3,
         ['Binds an enemy to Xavius for up to 6 seconds: it takes %d damage per second and moves 30%% slower, while '
          'Xavius runs faster and regenerates %d hit points per second. Breaks beyond 900 range.'
          '|n|n|cffffcc00Cooldown:|r 14 seconds.' % a for a in ((20, 5), (35, 10), (50, 15))],
         dict(ZN, aran=600.0, atar=UNIT_TARGET + ',air')),
        ('A0H3', 'ANca', 2, 'E', 'Tormenting Swipe', (PP + 'PASBTNCleavingAttack.blp', P + 'BTNCleavingAttack.blp'), 3,
         None, None, None, {}),
        ('A0H4', 'ANdo', 3, 'R', 'Dreadful Nightmare', None, 1, None, None, None, {}),
    ],
    # a Taric-like kit; everything also comes from her Bulwark Bond partner (one shared hit / heal per unit)
    YREL: [
        ('A0J1', 'AHtc', 0, 'Q', 'Starlight Mending', P + 'BTNHeal.blp', 3, [75] * 3, [8] * 3,
         ['Starlight falls around Yrel: she and every ally within 600 of her - and within 600 of her Bulwark Bond '
          'partner - regain %d hit points, and every enemy there takes %d damage.'
          '|n|n|cffffcc00Cooldown:|r 8 seconds.' % (h, h // 2) for h in (130, 200, 270)], dict(ZT)),
        ('A0J2', 'AUfn', 1, 'W', 'Bulwark Bond', P + 'BTNSpiritLink.blp', 3, [60] * 3, [12] * 3,
         ['|cffffcc00Passive:|r Yrel has %d more armor.|n|cffffcc00Active:|r binds her to an ally for as long as they '
          'stay within 1600 of each other. The ally gets the same armor bonus, a holy shield of +%d armor for 5 seconds, '
          'and Yrel\'s Starlight Mending, Blinding Lance and Astral Sanctuary also burst from the ally.'
          '|n|n|cffffcc00Cooldown:|r 12 seconds.' % a for a in ((4, 12), (6, 17), (8, 22))],
         dict(ZN, aran=750.0, atar='air,ground,friend,organic,mechanical,notself')),
        ('A0J3', 'AUcs', 2, 'E', 'Blinding Lance', P + 'BTNHolyBolt.blp', 3, [90] * 3, [11] * 3,
         ['After 1 second a lance of light 850 long shoots from Yrel - and from her Bulwark Bond partner - toward the '
          'target point: %d damage and a %s second stun to every enemy it crosses.'
          '|n|n|cffffcc00Cooldown:|r 11 seconds.' % a for a in ((140, '1.5'), (220, '1.75'), (300, '2'))],
         dict(ZC, aran=850.0)),
        ('A0J4', 'AOws', 3, 'R', 'Astral Sanctuary', P + 'BTNDivineIntervention.blp', 1, [150], [120],
         ['Yrel calls on the stars. After 2 seconds every ally within 700 of her - and of her Bulwark Bond partner - '
          'becomes invulnerable for 4 seconds.|n|n|cffffcc00Cooldown:|r 120 seconds.'], dict(ZW)),
    ],
    DENATHRIUS: [
        ('A0N1', 'AUfn', 0, 'Q', 'Night Hunter', P + 'BTNCripple.blp', 3, [100] * 3, [14] * 3,
         ['Denathrius fades into the night and drags an enemy to him over 1.5 seconds, then the blood bursts: %d damage '
          'to enemies around it.|n|n|cffffcc00Cooldown:|r 14 seconds.' % d for d in (75, 150, 225)],
         dict(ZN, aran=700.0, atar=UNIT_TARGET)),
        ('A0N2', 'AHtb', 1, 'W', 'Cleansing Pain', P + 'BTNUnholyFrenzy.blp', 3, [90] * 3, [10] * 3,
         ['Boils the blood of an enemy: %d damage over 5 seconds. If it dies, its blood bursts for %d damage around it.'
          '|n|n|cffffcc00Cooldown:|r 10 seconds.' % a for a in ((100, 100), (175, 150), (250, 200))],
         dict(ZB, aran=600.0, atar=UNIT_TARGET + ',air')),
        ('A0N3', 'AHtc', 2, 'E', 'Ravage', P + 'BTNBloodLust.blp', 3, [75] * 3, [25] * 3,
         ['For 12 seconds Denathrius attacks %d%% faster, deals %d more damage and cleaves 40%% of it to nearby enemies.'
          '|n|n|cffffcc00Cooldown:|r 25 seconds.' % a for a in ((20, 10), (30, 20), (40, 30))], dict(ZT)),
        ('A0N4', 'AOws', 3, 'R', 'Hand of Destruction', P + 'BTNDoom.blp', 1, [150], [90],
         ['Denathrius gives 10% of his life to raise his blade; a second later he brings it down: 300 damage and a '
          '2 second stun to enemies within 400.|n|n|cffffcc00Cooldown:|r 90 seconds.'], dict(ZW)),
    ],
    ZOVAAL: [
        ('A0Q1', 'AUim', 0, 'Q', 'Decimator', None, 3, None, None, None, {}),
        ('A0Q2', 'AOws', 1, 'W', 'Torment', None, 3, None, None, None, {}),
        ('A0Q3', 'AUts', 2, 'E', 'Carapace of Domination', None, 3, None, None, None, {}),
        ('A0Q4', 'ANch', 3, 'R', 'Relentless Domination', None, 1, None, None, None, {}),
    ],
    # Jan-xi: janxi.spells() (2026-12-09)
}
NEW_ABILITIES = [   # (id, base, name, levels, {field: [per level] or value})
    ('A0H5', 'AUcs', 'Nightmare Blades (dummy)', 3, {'Ucs1': [75.0, 125.0, 175.0], 'Ucs2': [1000.0] * 3, 'Ucs3': [800.0] * 3,
                                                     'amcs': [0] * 3, 'acdn': [0.0] * 3, 'aran': [2000.0] * 3,
                                                     'amat': B1.join(('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'))}),
    ('A0H6', 'Aslo', 'Link of Horror (slow)', 1, {'Slo1': [0.3], 'Slo2': [0.0], 'adur': [6.0], 'ahdu': [6.0], 'amcs': [0],
                                                  'acdn': [0.0], 'aran': [2000.0]}),
    ('A0H7', 'AIms', 'Link of Horror (speed)', 1, {'Imvb': [60]}),
    ('A0H9', 'Arel', 'Link of Horror (regeneration)', 3, {'Ihpr': [5, 10, 15]}),
    ('A0J5', 'AHtb', 'Blinding Lance (stun dummy)', 3, {'Htb1': [0.0] * 3, 'adur': [1.5, 1.75, 2.0],
                                                       'ahdu': [1.5, 1.75, 2.0], 'amcs': [0] * 3, 'acdn': [0.0] * 3,
                                                       'aran': [2000.0] * 3, 'amat': '', 'amsp': 5000}),
    ('A0J6', 'AIsx', 'Valor (attack speed)', 1, {'Isx1': [0.8]}),
    ('A0J7', 'AId1', 'Bulwark Bond (armor)', 3, {'Idef': [4, 6, 8]}),
    ('A0J8', 'AId1', 'Bulwark Bond (shield)', 3, {'Idef': [12, 17, 22]}),
    ('A0J9', 'ACev', 'Valor', 1, {'Eev1': [0.0], 'aart': PP + 'PASBTNCommand.blp', 'abpx': 2, 'abpy': 1,
                                  'atp1': ['Valor'],
                                  'aub1': ['After each of her spells, Yrel\'s next 3 attacks within 5 seconds are 80% '
                                           'faster and deal 40 + 8 per hero level extra magic damage: half to the target, '
                                           'half to every enemy within 250 of it.']}),
    ('A0N5', 'AIsx', 'Ravage (attack speed)', 3, {'Isx1': [0.2, 0.3, 0.4]}),
    ('A0N6', 'AItc', 'Ravage (damage)', 3, {'Iatt': [10, 20, 30]}),
    ('A0N7', 'ANca', 'Ravage (cleave)', 1, {'nca1': [0.4], 'aher': 0, 'abpx': 1, 'abpy': 1}),
    ('A0N8', 'AHtb', 'Stun (dummy)', 1, {'Htb1': [0.0], 'adur': [2.0], 'ahdu': [2.0], 'amcs': [0], 'acdn': [0.0],
                                          'aran': [2000.0], 'amat': '', 'amsp': 5000}),
]
# (base, class, proper, model, icon, scale, stats, extra, blurb, hall button)
HERO_DATA = {
    XAVIUS: ('Udre', 'Nightmare Lord', 'Xavius', 'war3mapImported\\Xavius.mdl', P + 'BTNSatyr.blp', 1.0,
             [('ustr', 0, 17), ('uagi', 0, 21), ('uint', 0, 17), ('ustp', 2, 1.8), ('uagp', 2, 2.4), ('uinp', 2, 2.0),
              ('upra', 3, 'AGI'), ('ua1b', 0, 0), ('udef', 0, 1)], [('urac', 3, 'nightelf')],
             'Lord Xavius, the first satyr and master of the Emerald Nightmare. A melee hero who tears through crowds.',
             (1, 0)),
    YREL: ('Hpal', 'High Exarch', 'Yrel', 'war3mapImported\\HighExarchYrel.mdl', P + 'BTNHighExarchYrel.blp', 0.9,
           [('ustr', 0, 23), ('uagi', 0, 14), ('uint', 0, 18), ('ustp', 2, 3.0), ('uagp', 2, 1.5), ('uinp', 2, 2.0),
            ('upra', 3, 'STR'), ('ua1b', 0, 6), ('udef', 0, 3)], [('urac', 3, 'human'), ('usnd', 3, 'Jaina')],
           'Yrel, High Exarch of the draenei, a knight of the stars. A melee support who heals with starlight, binds '
           'herself to an ally, blinds her foes and makes her friends untouchable. Innate: Valor.|nLevel 10: the trial of '
           "Ner'zhul.",
           (2, 0)),
    DENATHRIUS: ('Udre', 'Sire of Revendreth', 'Denathrius', 'war3mapImported\\Denathrius.mdl', P + 'BTNSireDenathrius.blp',
                 0.65, [('ustr', 0, 27), ('uagi', 0, 14), ('uint', 0, 16), ('ustp', 2, 3.2), ('uagp', 2, 1.5),
                        ('uinp', 2, 1.7), ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 4)], [('urac', 3, 'undead')],
                 'Sire Denathrius, lord of the Venthyr. A melee hero who drags his prey to him and feeds on its blood.',
                 (3, 0)),
    # sealed: half the stats of before (26/11/15 +3.2/1.2/1.5, 100 hp, armor 1, 2d6); zovaal.py unseals him after level 10
    ZOVAAL: ('Nplh', 'The Sealed Jailer', 'Zovaal', 'war3mapImported\\Zovaal.mdl', P + 'BTNZovaal.blp', 1.0,
             [('ustr', 0, 13), ('uagi', 0, 6), ('uint', 0, 8), ('ustp', 2, 1.6), ('uagp', 2, 0.6), ('uinp', 2, 0.75),
              ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 0), ('uhpm', 0, 50), ('ua1s', 0, 3), ('umvs', 0, 290),
              ('ulum', 0, 100)],
             [('urac', 3, 'undead')],
             'Zovaal, the Jailer of the Maw, bound by a seal: half his might. At level 10 his shadow breaks free - '
             'destroy it, take the Seal of the Jailer and he returns to his true form with 3.5 times his power and new '
             'death spells. Innate: Straining the Seal (three times the experience while he is sealed).', (0, 1)),
}
# unit abilities a hero is born with; A1Z6 Straining the Seal (sealed Zovaal, 3 x experience) is made in zovaal.py
INNATE = {YREL: ('A0J9',), ZOVAAL: ('A1Z6',)}
ANIM_NEEDS = {'war3mapImported\\Denathrius.mdx': ('Attack Spell Slam',),
              'war3mapImported\\HighExarchYrel.mdx': ('Attack Walk Stand Spin',)}


def seq_names(data):
    pos = 4
    while pos + 8 <= len(data):
        tag, size = data[pos:pos + 4], struct.unpack_from('<I', data, pos + 4)[0]
        if tag == b'SEQS':
            body = data[pos + 8:pos + 8 + size]
            return [body[i:i + 80].split(b'\0')[0].decode('latin1') for i in range(0, size, 132)]
        pos += 8 + size
    return []


def load():
    if not all(os.path.isfile(p) for p in list(OWN_FILES.values()) + [DD_PACK]):
        return None
    q = MPQ(DD_PACK)
    out = {n: q.read(n) for n in PACK_FILES}
    if any(v is None for v in out.values()):
        return None
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    if any(out[a][:4] != b'MDLX' for a in out if a.endswith('.mdx')):
        return None
    anim = {}
    for arc, names in ANIM_NEEDS.items():
        seqs = [s.lower() for s in seq_names(out[arc])]
        for n in names:
            anim[n] = seqs.index(n.lower()) if n.lower() in seqs else -1
    out['__anim__'] = anim
    return out


def w3a_entries(h6=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for hid, spells in SPELLS.items():
        for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in spells:
            ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                  F('alev', levels), F('aher', 1),
                  F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
            if art:
                art, rart = art if isinstance(art, tuple) else (art, art)
                ms += [F('aart', art), F('arar', rart)]
            if tips:
                ms.append(F('arut', tips[0].split('|n')[0]))
            ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
            for fid, v in fields.items():
                if not leveled(fid):
                    ms.append(F(fid, v))
            for lv in range(1, levels + 1):
                ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
                if tips:
                    ms.append(F('aub1', tips[lv - 1], lv))
                if mana:
                    ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
                for fid, v in fields.items():
                    if leveled(fid):
                        ms.append(F(fid, v, lv))
            out.append((base, nid, ms))
    out += janxi.w3a_entries() + nerzhul.w3a_entries() + kaelthas.w3a_entries()
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels)]
        if 'aher' not in fields:
            ms.append(F('aher', 0))
        for fid, vals in fields.items():
            if not leveled(fid):
                ms.append(F(fid, vals))
            else:
                ms += [F(fid, v, lv) for lv, v in enumerate(vals, 1)]
        out.append((base, nid, ms))
    return out


def units(h6=None):
    out = [('hfoo', DUMMY, [
        ('unam', 3, 'Dummy (H6)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
        ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
        ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0), ('umvr', 2, 3.0),
        ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)])]
    for hid, (base, cls, proper, model, icon, scale, stats, extra, blurb, (bx, by)) in HERO_DATA.items():
        sp = SPELLS[hid]
        names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
        out.append((base, hid, [
            ('unam', 3, cls), ('upro', 3, proper), ('utip', 3, 'Hire |cffffcc00%s|r' % proper),
            ('utub', 3, blurb + '|n|nSpells: ' + names + '.'),
            ('umdl', 3, model), ('usca', 1, scale), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in sp)), ('uabi', 3, ','.join(('AInv',) + INNATE.get(hid, ()))), ('ufoo', 0, 5),
            ('ubpx', 0, bx), ('ubpy', 0, by),
        ] + stats + extra))
    out.append(('Otch', JANXI, janxi.hero_mods(janxi.MODEL, P + 'BTNArmorGolem.blp')))
    return out + janxi.units() + nerzhul.units() + kaelthas.units()


def files(h6):
    return {k: v for k, v in h6.items() if not k.startswith('__')}


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@SPAWN@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
    '@HOLY@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
    '@BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'BloodElfSpellThiefBlood.mdl'),
    '@BURST@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanLargeDeathExplode', 'HumanLargeDeathExplode.mdl'),
    '@FURY@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
    '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
    '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
    '@SMASH@': _fx('Abilities', 'Spells', 'Other', 'Stampede', 'StampedeMissileDeath.mdl'),
    '@DUST@': _fx('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
    '@DUMMY@': DUMMY,
    '@HEAL@': _fx('Abilities', 'Spells', 'Human', 'Heal', 'HealTarget.mdl'),
    '@STAR@': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
    '@BUBBLE@': _fx('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'),
    '@DIVINE@': _fx('Abilities', 'Spells', 'Human', 'DivineShield', 'DivineShieldTarget.mdl'),
    '@CALL@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
    '@YTROPHY@': nerzhul.TROPHY, '@YWON@': str(nerzhul.WON_KEY), '@YSPELL@': '%.2f' % (1.0 + nerzhul.TR_SPELL),
    '@SANCT_T@': '%.1f' % nerzhul.SANCT_T, '@SANCT_T2@': '%.1f' % nerzhul.SANCT_T2,
    '@SANCT_HEAL@': '%.2f' % nerzhul.SANCT_HEAL, '@VALOR_N@': str(nerzhul.VALOR_N),
    '@VALOR_N2@': str(nerzhul.VALOR_N2), '@VALOR_X2@': '%.2f' % nerzhul.VALOR_X2,
}

JASS = r'''//===========================================================================
//  Hall of Legends II heroes: Xavius, Yrel, Denathrius (pack spells rewritten for 1.24); Jan-xi: janxi.py
//===========================================================================
function H6_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H6_Dummy takes player p, real x, real y, real face, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, face)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function H6_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

function H6_Area takes unit c, real x, real y, real r, real dmg, integer stun returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H6_Ok(u, p) then
            call H6_Spell(c, u, dmg)
            if stun > 0 and GetWidgetLife(u) > 0.405 then
                call IssueTargetOrder(H6_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0N8', 1), "thunderbolt", u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- Xavius
function XV_Blades takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0H1')
    local real tx = GetSpellTargetX()
    local real ty = GetSpellTargetY()
    local real f = Atan2(ty - GetUnitY(c), tx - GetUnitX(c))
    local integer s = -1
    local real x
    local real y
    loop
        exitwhen s > 1
        set x = GetUnitX(c) + 300.0 * Cos(f + s * 1.5708)
        set y = GetUnitY(c) + 300.0 * Sin(f + s * 1.5708)
        call DestroyEffect(AddSpecialEffect("@SPAWN@", x, y))
        call IssuePointOrder(H6_Dummy(GetOwningPlayer(c), x, y, f * bj_RADTODEG, 'A0H5', lv), "carrionswarm", tx + (x - GetUnitX(c)) * 0.5, ty + (y - GetUnitY(c)) * 0.5)
        set s = s + 2
    endloop
    set c = null
endfunction

function XV_Link takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0H2')
    local real dps = 5.0 + 15.0 * lv
    local integer i = 0
    local lightning l = AddLightningEx("DRAL", true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(v), GetUnitY(v), 80.0)
    call IssueTargetOrder(H6_Dummy(GetOwningPlayer(c), GetUnitX(v), GetUnitY(v), 0.0, 'A0H6', 1), "slow", v)
    call UnitAddAbility(c, 'A0H7')
    call UnitAddAbility(c, 'A0H9')
    call SetUnitAbilityLevel(c, 'A0H9', lv)
    loop
        exitwhen i >= 30 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405
        exitwhen (GetUnitX(v) - GetUnitX(c)) * (GetUnitX(v) - GetUnitX(c)) + (GetUnitY(v) - GetUnitY(c)) * (GetUnitY(v) - GetUnitY(c)) > 900.0 * 900.0
        call MoveLightningEx(l, true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(v), GetUnitY(v), 80.0)
        if ModuloInteger(i, 5) == 0 then
            call H6_Spell(c, v, dps)
        endif
        call TriggerSleepAction(0.2)
        set i = i + 1
    endloop
    call DestroyLightning(l)
    call UnitRemoveAbility(c, 'A0H7')
    call UnitRemoveAbility(c, 'A0H9')
    set c = null
    set v = null
    set l = null
endfunction

//---------------------------------------------------------------- Yrel (star knight, Taric-like)
//  H6_HT keys on Yrel: 10 bond partner, 11 bond token, 12 Valor charges, 13 Valor token
//  on a unit: 20 bonds holding it, 21 shield token, 30 Astral Sanctuary effect
function YR_Partner takes unit c returns unit
    local unit p = LoadUnitHandle(H6_HT, GetHandleId(c), 10)
    if p != null and (GetWidgetLife(p) <= 0.405 or IsUnitHidden(p)) then
        set p = null
    endif
    return p
endfunction

// drops the bond kept at key (10; 14 = the second bond of the Hammer of the Exarch)
function YR_Drop takes unit c, integer key returns nothing
    local unit p = LoadUnitHandle(H6_HT, GetHandleId(c), key)
    local integer n
    if p != null then
        set n = LoadInteger(H6_HT, GetHandleId(p), 20) - 1
        call SaveInteger(H6_HT, GetHandleId(p), 20, n)
        if n <= 0 then
            call UnitRemoveAbility(p, 'A0J7')
            // another Yrel keeps her own passive armor
            if GetUnitAbilityLevel(p, 'A0J2') > 0 then
                call UnitAddAbility(p, 'A0J7')
                call SetUnitAbilityLevel(p, 'A0J7', GetUnitAbilityLevel(p, 'A0J2'))
            endif
        endif
    endif
    call RemoveSavedHandle(H6_HT, GetHandleId(c), key)
    set p = null
endfunction

function YR_Unlink takes unit c returns nothing
    call YR_Drop(c, 10)
endfunction

// the second bond (Hammer of the Exarch, nerzhul.py)
function YR_Partner2 takes unit c returns unit
    local unit p = LoadUnitHandle(H6_HT, GetHandleId(c), 14)
    if p != null and (GetWidgetLife(p) <= 0.405 or IsUnitHidden(p)) then
        set p = null
    endif
    return p
endfunction

// binds u to Yrel at key (10 or 14): the bond count and the armor
function YR_Hold takes unit c, unit u, integer key, integer lv returns nothing
    call SaveUnitHandle(H6_HT, GetHandleId(c), key, u)
    call SaveInteger(H6_HT, GetHandleId(u), 20, LoadInteger(H6_HT, GetHandleId(u), 20) + 1)
    if GetUnitAbilityLevel(u, 'A0J7') < lv then
        call UnitAddAbility(u, 'A0J7')
        call SetUnitAbilityLevel(u, 'A0J7', lv)
    endif
endfunction

// the Lightbound Exarch: she won the trial of Ner'zhul (nerzhul.py sets H6_HT key @YWON@)
function YR_Won takes unit c returns boolean
    return LoadInteger(H6_HT, GetHandleId(c), @YWON@) == 1
endfunction

// the Hammer of the Exarch: her heals grow (her spell damage grows in NR_OnDamaging)
function YR_HealX takes unit c returns real
    if UnitHasItemOfTypeBJ(c, '@YTROPHY@') then
        return @YSPELL@
    endif
    return 1.0
endfunction

function YR_HealAt takes unit c, real x, real y, real amt, group done returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call DestroyEffect(AddSpecialEffect("@STAR@", x, y))
    call GroupEnumUnitsInRange(g, x, y, 600.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if not IsUnitInGroup(u, done) and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call GroupAddUnit(done, u)
            call SetWidgetLife(u, GetWidgetLife(u) + amt * YR_HealX(c))
            call DestroyEffect(AddSpecialEffectTarget("@HEAL@", u, "origin"))
        elseif not IsUnitInGroup(u, done) and H6_Ok(u, p) then
            call GroupAddUnit(done, u)
            call DestroyEffect(AddSpecialEffectTarget("@HOLY@", u, "origin"))
            call H6_Spell(c, u, amt * 0.5)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function YR_Star takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit p = YR_Partner(c)
    local real amt = 60.0 + 70.0 * GetUnitAbilityLevel(c, 'A0J1') + SS_Bonus(c, 1.0)
    local group done = CreateGroup()
    if @A_SPIN@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_SPIN@)
    endif
    call YR_HealAt(c, GetUnitX(c), GetUnitY(c), amt, done)
    if p != null then
        call YR_HealAt(c, GetUnitX(p), GetUnitY(p), amt, done)
    endif
    set p = YR_Partner2(c)
    if p != null then
        call YR_HealAt(c, GetUnitX(p), GetUnitY(p), amt, done)
    endif
    call DestroyGroup(done)
    call TriggerSleepAction(0.6)
    call SetUnitAnimation(c, "stand")
    set c = null
    set p = null
    set done = null
endfunction

function YR_Bond takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local unit sh = t
    local unit q = null
    local integer lv = GetUnitAbilityLevel(c, 'A0J2')
    local integer h = GetHandleId(c)
    local integer tok = LoadInteger(H6_HT, h, 11) + 1
    local integer stok = LoadInteger(H6_HT, GetHandleId(t), 21) + 1
    local lightning l
    local lightning l2 = null
    local effect e
    local integer i = 0
    local real dx
    local real dy
    // the Hammer of the Exarch: the ally bound before stays bound as well
    if UnitHasItemOfTypeBJ(c, '@YTROPHY@') then
        set q = YR_Partner(c)
        if q == null or q == t then
            set q = YR_Partner2(c)
        endif
        if q == t then
            set q = null
        endif
    endif
    call YR_Drop(c, 10)
    call YR_Drop(c, 14)
    call SaveInteger(H6_HT, h, 11, tok)
    call YR_Hold(c, t, 10, lv)
    if q != null then
        call YR_Hold(c, q, 14, lv)
        set l2 = AddLightningEx("HWSB", true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(q), GetUnitY(q), 60.0)
    endif
    // the holy shield: +armor for 5 seconds (a newer shield on the same unit takes over)
    call SaveInteger(H6_HT, GetHandleId(sh), 21, stok)
    call UnitAddAbility(sh, 'A0J8')
    call SetUnitAbilityLevel(sh, 'A0J8', lv)
    set e = AddSpecialEffectTarget("@BUBBLE@", sh, "origin")
    set l = AddLightningEx("HWSB", true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(t), GetUnitY(t), 60.0)
    loop
        exitwhen LoadInteger(H6_HT, h, 11) != tok or GetWidgetLife(c) <= 0.405
        // the second bond breaks on its own
        if q != null then
            set dx = GetUnitX(q) - GetUnitX(c)
            set dy = GetUnitY(q) - GetUnitY(c)
            if GetWidgetLife(q) <= 0.405 or dx * dx + dy * dy > 1600.0 * 1600.0 then
                call YR_Drop(c, 14)
                call DestroyLightning(l2)
                set l2 = null
                set q = null
            endif
        endif
        set dx = GetUnitX(t) - GetUnitX(c)
        set dy = GetUnitY(t) - GetUnitY(c)
        if GetWidgetLife(t) <= 0.405 or dx * dx + dy * dy > 1600.0 * 1600.0 then
            exitwhen q == null
            // the first bond breaks: the second one takes its place
            call RemoveSavedHandle(H6_HT, h, 14)
            call YR_Drop(c, 10)
            call SaveUnitHandle(H6_HT, h, 10, q)
            call DestroyLightning(l)
            set l = l2
            set l2 = null
            set t = q
            set q = null
        endif
        call MoveLightningEx(l, true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(t), GetUnitY(t), 60.0)
        if q != null then
            call MoveLightningEx(l2, true, GetUnitX(c), GetUnitY(c), 60.0, GetUnitX(q), GetUnitY(q), 60.0)
        endif
        if i == 25 and e != null then
            call DestroyEffect(e)
            set e = null
            if LoadInteger(H6_HT, GetHandleId(sh), 21) == stok then
                call UnitRemoveAbility(sh, 'A0J8')
            endif
        endif
        call TriggerSleepAction(0.2)
        set i = i + 1
    endloop
    call DestroyLightning(l)
    if l2 != null then
        call DestroyLightning(l2)
    endif
    if e != null then
        call DestroyEffect(e)
        if LoadInteger(H6_HT, GetHandleId(sh), 21) == stok then
            call UnitRemoveAbility(sh, 'A0J8')
        endif
    endif
    if LoadInteger(H6_HT, h, 11) == tok then
        call YR_Drop(c, 10)
        call YR_Drop(c, 14)
    endif
    set c = null
    set t = null
    set sh = null
    set q = null
    set l = null
    set l2 = null
    set e = null
endfunction

function YR_Beam takes unit c, real x0, real y0, real f, integer lv, group done returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    local real dx
    local real dy
    local real along
    local integer k = 1
    loop
        exitwhen k > 8
        call DestroyEffect(AddSpecialEffect("@HOLY@", x0 + 105.0 * k * Cos(f), y0 + 105.0 * k * Sin(f)))
        set k = k + 1
    endloop
    call GroupEnumUnitsInRange(g, x0 + 425.0 * Cos(f), y0 + 425.0 * Sin(f), 600.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H6_Ok(u, p) and not IsUnitInGroup(u, done) then
            set dx = GetUnitX(u) - x0
            set dy = GetUnitY(u) - y0
            set along = dx * Cos(f) + dy * Sin(f)
            if along >= -60.0 and along <= 880.0 and RAbsBJ(dy * Cos(f) - dx * Sin(f)) <= 150.0 then
                call GroupAddUnit(done, u)
                call H6_Spell(c, u, 60.0 + 80.0 * lv + SS_Bonus(c, 1.0))
                if GetWidgetLife(u) > 0.405 then
                    call IssueTargetOrder(H6_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0J5', lv), "thunderbolt", u)
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function YR_Lance takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit p = YR_Partner(c)
    local unit p2 = YR_Partner2(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0J3')
    local real tx = GetSpellTargetX()
    local real ty = GetSpellTargetY()
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real px = 0.0
    local real py = 0.0
    local real qx = 0.0
    local real qy = 0.0
    local group done = CreateGroup()
    call DestroyEffect(AddSpecialEffectTarget("@HOLY@", c, "weapon"))
    if p != null then
        set px = GetUnitX(p)
        set py = GetUnitY(p)
        call DestroyEffect(AddSpecialEffectTarget("@HOLY@", p, "origin"))
    endif
    if p2 != null then
        set qx = GetUnitX(p2)
        set qy = GetUnitY(p2)
        call DestroyEffect(AddSpecialEffectTarget("@HOLY@", p2, "origin"))
    endif
    call TriggerSleepAction(1.0)
    call YR_Beam(c, cx, cy, Atan2(ty - cy, tx - cx), lv, done)
    if p != null and (tx - px) * (tx - px) + (ty - py) * (ty - py) > 100.0 then
        call YR_Beam(c, px, py, Atan2(ty - py, tx - px), lv, done)
    endif
    if p2 != null and (tx - qx) * (tx - qx) + (ty - qy) * (ty - qy) > 100.0 then
        call YR_Beam(c, qx, qy, Atan2(ty - qy, tx - qx), lv, done)
    endif
    call DestroyGroup(done)
    set c = null
    set p = null
    set p2 = null
    set done = null
endfunction

function YR_Shelter takes unit c, real x, real y, group done returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, 700.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if not IsUnitInGroup(u, done) and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and GetUnitAbilityLevel(u, 'Avul') == 0 then
            call GroupAddUnit(done, u)
            call UnitAddAbility(u, 'Avul')
            call SaveEffectHandle(H6_HT, GetHandleId(u), 30, AddSpecialEffectTarget("@DIVINE@", u, "origin"))
            if YR_Won(c) then
                call SetWidgetLife(u, GetWidgetLife(u) + GetUnitState(u, UNIT_STATE_MAX_LIFE) * @SANCT_HEAL@ * YR_HealX(c))
                call DestroyEffect(AddSpecialEffectTarget("@HEAL@", u, "origin"))
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function YR_Sanctuary takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit p
    local unit p2
    local group done = CreateGroup()
    local unit u
    call DestroyEffect(AddSpecialEffect("@CALL@", GetUnitX(c), GetUnitY(c)))
    if YR_Partner(c) != null then
        call DestroyEffect(AddSpecialEffect("@CALL@", GetUnitX(YR_Partner(c)), GetUnitY(YR_Partner(c))))
    endif
    call TriggerSleepAction(2.0)
    set p = YR_Partner(c)
    if GetWidgetLife(c) > 0.405 then
        call YR_Shelter(c, GetUnitX(c), GetUnitY(c), done)
    endif
    if p != null then
        call YR_Shelter(c, GetUnitX(p), GetUnitY(p), done)
    endif
    set p2 = YR_Partner2(c)
    if p2 != null then
        call YR_Shelter(c, GetUnitX(p2), GetUnitY(p2), done)
    endif
    if YR_Won(c) then
        call TriggerSleepAction(@SANCT_T2@)
    else
        call TriggerSleepAction(@SANCT_T@)
    endif
    loop
        set u = FirstOfGroup(done)
        exitwhen u == null
        call GroupRemoveUnit(done, u)
        call UnitRemoveAbility(u, 'Avul')
        call DestroyEffect(LoadEffectHandle(H6_HT, GetHandleId(u), 30))
        call RemoveSavedHandle(H6_HT, GetHandleId(u), 30)
    endloop
    call DestroyGroup(done)
    set c = null
    set p = null
    set p2 = null
    set done = null
endfunction

// Valor: every spell of hers charges her next 3 attacks (5 seconds)
function YR_OnCast takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    local integer h = GetHandleId(c)
    local integer tok
    if id == 'A0J1' or id == 'A0J2' or id == 'A0J3' or id == 'A0J4' then
        set tok = LoadInteger(H6_HT, h, 13) + 1
        call SaveInteger(H6_HT, h, 13, tok)
        if YR_Won(c) then
            call SaveInteger(H6_HT, h, 12, @VALOR_N2@)
        else
            call SaveInteger(H6_HT, h, 12, @VALOR_N@)
        endif
        call UnitAddAbility(c, 'A0J6')
        call TriggerSleepAction(5.0)
        if LoadInteger(H6_HT, h, 13) == tok then
            call SaveInteger(H6_HT, h, 12, 0)
            call UnitRemoveAbility(c, 'A0J6')
        endif
    endif
    set c = null
endfunction

function YR_OnAttack takes nothing returns nothing
    local unit c = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer h = GetHandleId(c)
    local real dmg
    if GetUnitTypeId(c) == 'H0YR' and LoadInteger(H6_HT, h, 12) > 0 then
        call SaveInteger(H6_HT, h, 12, LoadInteger(H6_HT, h, 12) - 1)
        if LoadInteger(H6_HT, h, 12) <= 0 then
            call UnitRemoveAbility(c, 'A0J6')
        endif
        call TriggerSleepAction(0.3)
        if GetWidgetLife(v) > 0.405 and GetWidgetLife(c) > 0.405 and IsUnitEnemy(v, GetOwningPlayer(c)) then
            set dmg = 40.0 + 8.0 * GetHeroLevel(c) + SS_Bonus(c, 0.25)
            if YR_Won(c) then
                set dmg = dmg * @VALOR_X2@
            endif
            call DestroyEffect(AddSpecialEffectTarget("@HOLY@", v, "origin"))
            call H6_Spell(c, v, dmg * 0.5)
            call H6_Area(c, GetUnitX(v), GetUnitY(v), 250.0, dmg * 0.5, 0)
        endif
    endif
    set c = null
    set v = null
endfunction

// her own Bulwark Bond passive armor follows the learned level
function YR_OnLearn takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if GetLearnedSkill() == 'A0J2' then
        call UnitAddAbility(c, 'A0J7')
        call SetUnitAbilityLevel(c, 'A0J7', GetUnitAbilityLevel(c, 'A0J2'))
    endif
    set c = null
endfunction

function YR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function YR_OnCast)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function YR_OnAttack)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function YR_OnLearn)
    set t = null
endfunction

//---------------------------------------------------------------- Denathrius
function DN_Hunter takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N1')
    local integer n = 15
    local real a
    local real d
    call UnitAddAbility(c, 'Apiv')
    loop
        exitwhen n <= 0 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = Atan2(GetUnitY(c) - GetUnitY(v), GetUnitX(c) - GetUnitX(v))
        set d = SquareRoot((GetUnitX(c) - GetUnitX(v)) * (GetUnitX(c) - GetUnitX(v)) + (GetUnitY(c) - GetUnitY(v)) * (GetUnitY(c) - GetUnitY(v))) - 90.0
        if d > 0.0 then
            call SetUnitX(v, GetUnitX(v) + d / n * Cos(a))
            call SetUnitY(v, GetUnitY(v) + d / n * Sin(a))
        endif
        call DestroyEffect(AddSpecialEffect("@DUST@", GetUnitX(v), GetUnitY(v)))
        call TriggerSleepAction(0.1)
        set n = n - 1
    endloop
    call UnitRemoveAbility(c, 'Apiv')
    if GetWidgetLife(v) > 0.405 then
        call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
        call DestroyEffect(AddSpecialEffect("@BURST@", GetUnitX(v), GetUnitY(v)))
        call H6_Area(c, GetUnitX(v), GetUnitY(v), 300.0, 75.0 * lv, 0)
    endif
    set c = null
    set v = null
endfunction

function DN_Pain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N2')
    local real tick = (25.0 + 75.0 * lv) / 10.0
    local integer i = 0
    loop
        exitwhen i >= 10 or GetWidgetLife(v) <= 0.405
        call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
        call H6_Spell(c, v, tick)
        if GetWidgetLife(v) <= 0.405 then
            call DestroyEffect(AddSpecialEffect("@BURST@", GetUnitX(v), GetUnitY(v)))
            call H6_Area(c, GetUnitX(v), GetUnitY(v), 250.0, 50.0 + 50.0 * lv, 0)
        endif
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
    set v = null
endfunction

function DN_Ravage takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N3')
    local integer h = GetHandleId(c)
    local effect e1 = AddSpecialEffectTarget("@FURY@", c, "hand left")
    local effect e2 = AddSpecialEffectTarget("@FURY@", c, "hand right")
    call SaveInteger(H6_HT, h, 0, LoadInteger(H6_HT, h, 0) + 1)
    call UnitAddAbility(c, 'A0N5')
    call UnitAddAbility(c, 'A0N6')
    call UnitAddAbility(c, 'A0N7')
    call SetUnitAbilityLevel(c, 'A0N5', lv)
    call SetUnitAbilityLevel(c, 'A0N6', lv)
    call TriggerSleepAction(12.0)
    call DestroyEffect(e1)
    call DestroyEffect(e2)
    call SaveInteger(H6_HT, h, 0, LoadInteger(H6_HT, h, 0) - 1)
    if LoadInteger(H6_HT, h, 0) <= 0 then
        call UnitRemoveAbility(c, 'A0N5')
        call UnitRemoveAbility(c, 'A0N6')
        call UnitRemoveAbility(c, 'A0N7')
    endif
    set c = null
    set e1 = null
    set e2 = null
endfunction

function DN_Hand takes nothing returns nothing
    local unit c = GetTriggerUnit()
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) * 0.9))
    if @A_SLAM@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_SLAM@)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", c, "origin"))
    call TriggerSleepAction(1.0)
    if GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("@CLAP@", GetUnitX(c), GetUnitY(c)))
        call DestroyEffect(AddSpecialEffect("@STOMP@", GetUnitX(c), GetUnitY(c)))
        call TerrainDeformCrater(GetUnitX(c), GetUnitY(c), 400.0, 60.0, 600, false)
        call H6_Area(c, GetUnitX(c), GetUnitY(c), 400.0, 300.0, 1)
    endif
    set c = null
endfunction

//---------------------------------------------------------------- dispatch
function H6_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0H1' then
        call XV_Blades()
    elseif id == 'A0H2' then
        call XV_Link()
    elseif id == 'A0J1' then
        call YR_Star()
    elseif id == 'A0J2' then
        call YR_Bond()
    elseif id == 'A0J3' then
        call YR_Lance()
    elseif id == 'A0J4' then
        call YR_Sanctuary()
    elseif id == 'A0N1' then
        call DN_Hunter()
    elseif id == 'A0N2' then
        call DN_Pain()
    elseif id == 'A0N3' then
        call DN_Ravage()
    elseif id == 'A0N4' then
        call DN_Hand()
    endif
endfunction

function H6_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H6_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H6_OnSpell)
    call YR_Init()
    loop
        exitwhen i > 11
@LIMITS@        set i = i + 1
    endloop
    set t = null
endfunction

'''

GLOBALS = '''    // ---- Hall of Legends II heroes
    hashtable H6_HT = null
'''


def jass(h6):
    anim = h6['__anim__']
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    s = s.replace('@A_SPIN@', str(anim['Attack Walk Stand Spin'])).replace('@A_SLAM@', str(anim['Attack Spell Slam']))
    s = s.replace('@LIMITS@', ''.join("        call SetPlayerTechMaxAllowed(Player(i), '%s', 1)\n" % h for h, _ in HEROES))
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h6):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + janxi.GLOBALS + nerzhul.GLOBALS + kaelthas.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    seqs = seq_names(h6['war3mapImported\\Jan-xi.mdx'])
    script = script[:k] + '\n' + jass(h6) + janxi.jass(janxi.anims(seqs)) + nerzhul.jass() + kaelthas.jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call H6_Init()\n    call JN_Init()\n    call NR_Init()\n    call KT_Init()\n', 1)


# ---------------------------------------------------------------- Hall of Legends II
HALL2 = 'n0H2'


def hall_unit(heroes):
    return ('ntav', HALL2, [
        ('unam', 3, 'Hall of Legends II'), ('utip', 3, 'Hall of Legends II'), ('useu', 3, ','.join(heroes)),
        ('ides', 3, 'Hire more legendary heroes.'), ('uclr', 0, 190), ('uclg', 0, 140), ('uclb', 0, 255), ('usca', 1, 1.1),
    ])
