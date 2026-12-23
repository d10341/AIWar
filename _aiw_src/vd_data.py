"""The Void: a fifth race, picked in the lobby with Handicap 90% (object data; the script is vd_code.j).

apply(w3a, w3u, w3q, w3b) -> (w3a, w3u, w3q, w3b)     files() -> the imports (vd_assets.py)

Plan approved 2026-12-20 (memory project-void-race): blights the land like the undead; gold like the undead (a Void
Siphon on the mine, Naaru Shards drain it without trips); lumber by Voidlings that eat a WHOLE tree - the tree turns
into a Crystalsong Tree while they chop and they carry it home only when it is gone (vd_code.j VD_Tree*); the Naaru
Shard is an undead worker (the only kind a haunted mine lets in) and builds like an acolyte (user 12-20: not
spent like a wisp); Void Gates are linked by hand (Bind Gate) and a unit sent into a
bound gate comes out of the other one with the Void Teleport effect; every hero has the innate Gate Walker.

ids: units uV01..uV12, buildings uV20..uV34, heroes HV01..HV04, abilities AV**, upgrades RV01..RV04,
destructable VCst (the Crystalsong Tree).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import w3a
import w3o
import vd_assets as VA
import vd_fall as VF

Y = '|cffffcc00%s|r'
G = '|cff40ff40%s|r'
P = '|cffb080ff%s|r'          # void purple
BTN = 'ReplaceableTextures\\CommandButtons\\%s.blp'
GROUND_AIR = 'ground,structure,debris,air,item,ward'

# --------------------------------------------------------------------------- ids
WORKER, VOIDLING, WITCH, DRAKE, TERROR, LORD, SORC, GOLEM, THRASH, NDRAGON, SHADE, RIFT, HYDRA = (
    'uV01', 'uV02', 'uV03', 'uV04', 'uV05', 'uV06', 'uV07', 'uV08', 'uV09', 'uV10', 'uV11', 'uV12', 'uV13')
HALL1, HALL2, HALL3, SIPHON, BUNKER, TOWER, ALTAR, ABYSS, GATE, BASTION, PRISON, DSHRINE, SPIRE, VORTEX, SHOP = (
    'uV20', 'uV21', 'uV22', 'uV23', 'uV24', 'uV25', 'uV26', 'uV27', 'uV28', 'uV29', 'uV30', 'uV31', 'uV32',
    'uV33', 'uV34')
NHALLISH, ANOMALUS, AZEROTH, DIMENSIUS = 'HV01', 'HV02', 'HV03', 'HV04'
TREE = 'VCst'
UPGRADES = ['RV01', 'RV02', 'RV03', 'RV04']
BACKPACK = 'RV14'

# Channel-based abilities: each needs an order of its own (Ncl6) - vd_code.j reads them by ability id, not by order
ORDERS = {'AVbg': 'blackarrow', 'AVsv': 'ambush', 'AVgw': 'darkportal', 'AVvr': 'darkconversion',
          'AVar': 'animatedead', 'AVa2': 'carrionswarm', 'AVh4': 'doom', 'AVd1': 'cyclone', 'AVd4': 'earthquake'}

M = VA.model_path
TELE_TO = VA.tele_path('', 'To')

# --------------------------------------------------------------------------- metadata
_META = {}
INT_TYPES = {'int', 'bool', 'attackBits', 'channelType', 'channelFlags', 'deathType', 'teamColor', 'versionFlags',
             'detectionType', 'fullFlags', 'interactionFlags', 'morphFlags', 'pickFlags', 'silenceFlags',
             'spellDetail', 'stackFlags', 'defenseTypeInt'}


def _meta(name):
    if name not in _META:
        import slk
        _, rows = slk.load('Units/%s.slk' % name)
        _META[name] = {r['ID']: r for r in rows}
    return _META[name]


def _type(t):
    if t in INT_TYPES:
        return 0
    return {'real': 1, 'unreal': 2}.get(t, 3)


def _stock_levels(table, key, oid):
    import slk
    _, rows = slk.load('Units/%s.slk' % table)
    for r in rows:
        if r.get(key) == oid:
            return int(r.get('levels') or r.get('maxlevel') or 1)
    return 1


def _level_mods(meta, fields, nlev):
    """fields {id: value | [v1..vn]} -> [(fid, type, level, data pointer, value)]"""
    out = []
    for fid, val in fields.items():
        m = meta[fid]
        typ = _type(m['type'])
        dp = int(m.get('data') or 0)
        if int(m.get('repeat') or 0) > 0:
            vals = val if isinstance(val, list) else [val] * nlev
            for lv, v in enumerate(vals, 1):
                out.append((fid, typ, lv, dp, v))
        else:
            assert not isinstance(val, list), fid
            out.append((fid, typ, 0, dp, val))
    return out


def ability(recs, nid, base, fields):
    meta = _meta('AbilityMetaData')
    nlev = fields.get('alev') or _stock_levels('AbilityData', 'alias', base)
    w3a.new_ability(recs, nid, base, _level_mods(meta, fields, nlev))


def upgrade(recs, nid, base, fields):
    meta = _meta('UpgradeMetaData')
    nlev = fields.get('glvl') or _stock_levels('UpgradeData', 'upgradeid', base)
    w3a.new_ability(recs, nid, base, _level_mods(meta, fields, nlev))


def obj(recs, nid, base, fields, meta_name='UnitMetaData'):
    meta = _meta(meta_name)
    w3o.new_object(recs, nid, base, [(fid, _type(meta[fid]['type']), v) for fid, v in fields.items()])


def hot(s):
    """'Build Void-crafted @Hall' -> the letter after @ in the hotkey colour"""
    return re.sub('@(.)', lambda m: Y % m.group(1), s)


def tips(name, key, lines):
    """per-level tooltip and text of a hero spell"""
    n = len(lines)
    return {'atp1': ['%s [%s] - [Level %d]' % (name, Y % key, i + 1) for i in range(n)] if n > 1 else
            '%s [%s]' % (name, Y % key), 'aub1': lines if n > 1 else lines[0], 'ahky': key}


def learn(name, key, text, x):
    return {'aret': 'Learn %s [%s] - [Level %%d]' % (name, Y % key), 'arut': text, 'arhk': key, 'arpx': x, 'arpy': 0}


# --------------------------------------------------------------------------- abilities
def _abilities(recs):
    # ---- economy and gates
    ability(recs, 'AVhv', 'Ahrl', {'anam': 'Devour Tree', 'Har1': 2, 'Har2': 100})
    gate_tip = ('Links this gate to another of your gates. Your units and your allies\' units sent into a linked gate '
                'step out of the other one. A gate keeps one link: a new link breaks the old one.')
    ability(recs, 'AVbg', 'ANcl', {
        'anam': 'Bind Gate', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 0.0, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0,
        'Ncl5': 0, 'Ncl6': ORDERS['AVbg'], 'aran': 99999.0, 'acdn': 1.0, 'amcs': 0, 'atar': 'structure,player',
        'aart': BTN % 'BTNPortal', 'abpx': 0, 'abpy': 2, 'ahky': 'B', 'atp1': 'Bind Gate [%s]' % (Y % 'B'),
        'aub1': gate_tip, 'aani': 'stand work'})
    ability(recs, 'AVsv', 'ANcl', {
        'anam': 'Sever Gate', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0,
        'Ncl5': 0, 'Ncl6': ORDERS['AVsv'], 'acdn': 1.0, 'amcs': 0,
        'aart': BTN % 'BTNDispelMagic', 'abpx': 1, 'abpy': 2, 'ahky': 'V', 'atp1': 'Sever Link [%s]' % (Y % 'V'),
        'aub1': 'Breaks the link of this gate.'})
    ability(recs, 'AVgw', 'ANcl', {
        'anam': 'Gate Walker', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 1.5, 'Ncl2': 1, 'Ncl3': 1, 'Ncl4': 0.0,
        'Ncl5': 0, 'Ncl6': ORDERS['AVgw'], 'aran': 99999.0, 'acdn': 60.0, 'amcs': 0, 'atar': 'structure,player',
        'aart': BTN % 'BTNDarkPortal', 'abpx': 2, 'abpy': 1, 'ahky': 'T', 'aani': 'channel',
        'atp1': 'Gate Walker [%s]' % (Y % 'T'),
        'aub1': ('Opens the Void for 1.5 seconds and steps out at one of your Void Gates (or a Great Rift), '
                 'anywhere on the map.|n|n%s 60 seconds.') % (Y % 'Cooldown:')})
    # ---- unit abilities
    ability(recs, 'AVps', 'AEbl', {'areq': 'RV06', 
        'anam': 'Phase Step', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ebl1': 450.0, 'Ebl2': 100.0, 'acdn': 15.0, 'amcs': 0,
        'abpx': 0, 'abpy': 2, 'ahky': 'F', 'atp1': 'Phase Step [%s]' % (Y % 'F'),
        'aub1': 'Steps through the Void to a point up to 450 away.|n|n%s 15 seconds.' % (Y % 'Cooldown:')})
    ability(recs, 'AVpc', 'AEbl', {'areq': 'RV09', 
        'anam': 'Phase Charge', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ebl1': 600.0, 'Ebl2': 150.0, 'acdn': 20.0,
        'amcs': 0, 'abpx': 0, 'abpy': 2, 'ahky': 'C', 'atp1': 'Phase Charge [%s]' % (Y % 'C'),
        'aart': BTN % 'BTNBlink',
        'aub1': ('Charges through the Void to a point up to 600 away and deals 60 damage to enemies within 200 of '
                 'where it lands.|n|n%s 20 seconds.') % (Y % 'Cooldown:')})
    ability(recs, 'AVvr', 'ANcl', {'areq': 'RV07', 'arqa': '1', 
        'anam': 'Void Rift', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0,
        'Ncl5': 0, 'Ncl6': ORDERS['AVvr'], 'aran': 900.0, 'acdn': 45.0, 'amcs': 100,
        'aart': BTN % 'BTNPortal', 'abpx': 0, 'abpy': 2, 'ahky': 'R', 'aani': 'spell',
        'atp1': 'Void Rift [%s]' % (Y % 'R'),
        'aub1': ('Tears open two linked rifts for 12 seconds: one at the Void Lord, one at the target point. '
                 'Your units and your allies\' units sent into one step out of the other.|n|n%s 45 seconds.')
        % (Y % 'Cooldown:')})
    ability(recs, 'AVsm', 'Ahea', {'anam': 'Shadow Mend', 'Hea1': 30.0, 'abpx': 1, 'abpy': 2, 'ahky': 'E',
                                   'atp1': 'Shadow Mend [%s]' % (Y % 'E'),
                                   'aub1': 'Mends a wounded friendly unit for 30 hit points.'})
    ability(recs, 'AVdb', 'Aam2', {'areq': 'RV08', 'arqa': '1', 'anam': 'Dark Barrier', 'atp1': 'Dark Barrier [%s]' % (Y % 'D'), 'ahky': 'D'})
    ability(recs, 'AVbn', 'AHbn', {'areq': 'RV08', 'arqa': '2', 
        'anam': 'Banish to the Void', 'aher': 0, 'alev': 1, 'arlv': 0, 'Hbn1': 0.5, 'Hbn2': 0.0, 'adur': 6.0,
        'ahdu': 3.0, 'acdn': 10.0, 'amcs': 60, 'abpx': 2, 'abpy': 2, 'ahky': 'N',
        'atp1': 'Banish to the Void [%s]' % (Y % 'N'),
        'aub1': ('Banishes a unit into the Void: it cannot attack, takes 50%% more spell damage and is slowed by '
                 '50%%. 6 seconds (3 on heroes).|n|n%s 10 seconds.') % (Y % 'Cooldown:')})
    ability(recs, 'AVrs', 'Awar', {'areq': 'RV10', 'anam': 'Rift Slam', 'War1': 20.0, 'War2': 60.0, 'War3': 200.0, 'War4': 300.0,
                                   'atp1': 'Rift Slam', 'aub1': '20% chance on attack to slam the ground: 60 damage '
                                   'to enemies within 200, 30 to those within 300.'})
    ability(recs, 'AVar', 'ANcl', {'areq': 'RV13', 
        'anam': 'Anchor Rift', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 0.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0,
        'Ncl5': 0, 'Ncl6': ORDERS['AVar'], 'acdn': 90.0, 'amcs': 0, 'aart': BTN % 'BTNPortal', 'abpx': 0,
        'abpy': 2, 'ahky': 'R', 'atp1': 'Anchor Rift [%s]' % (Y % 'R'), 'aani': 'spell',
        'aub1': ('Anchors a rift where the shade stands for 60 seconds, linked to the nearest of your Void Gates '
                 '(or a Great Rift).|n|n%s 90 seconds.') % (Y % 'Cooldown:')})

    ability(recs, 'AVpo', 'AOwk', {
        'areq': 'RV12', 'anam': 'Phase Out', 'aher': 0, 'alev': 1, 'arlv': 0, 'Owk1': 0.6, 'Owk2': 0.25, 'Owk3': 0.0,
        'adur': 8.0, 'ahdu': 8.0, 'acdn': 30.0, 'amcs': 0, 'abpx': 0, 'abpy': 2, 'ahky': 'F',
        'atp1': 'Phase Out [%s]' % (Y % 'F'),
        'aub1': ('The drake slips out of the world for 8 seconds: unseen and 25%% faster, until it attacks.|n|n%s 30 '
                 'seconds.') % (Y % 'Cooldown:')})
    ability(recs, 'AVhy', 'ANbf', {
        'anam': 'Abyssal Breath', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ucs1': 80.0, 'Nbf5': 8.0, 'acdn': 12.0,
        'amcs': 0, 'abpx': 0, 'abpy': 2, 'ahky': 'B', 'atp1': 'Abyssal Breath [%s]' % (Y % 'B'),
        'aart': BTN % 'BTNBreathOfFire',
        'aub1': 'All heads breathe the abyss in a cone: 80 damage, then 8 damage a second for 5 seconds.|n|n%s 12 '
                'seconds.' % (Y % 'Cooldown:')})
    ability(recs, 'AVin', 'Aiun', {'areq': BACKPACK})

    # ---- heroes: Q, W, E (3 levels) and R (1 level, hero level 6)
    def hero(nid, base, name, key, x, lines, learn_text, fields):
        f = dict(fields)
        f.update({'anam': name, 'aher': 1, 'abpx': x, 'abpy': 2})
        f.update(tips(name, key, lines))
        f.update(learn(name, key, learn_text, x))
        if len(lines) == 1:
            f.update({'alev': 1, 'arlv': 6})
        else:
            f.update({'alev': 3, 'arlv': 1, 'alsk': 2})
        ability(recs, nid, base, f)
    cd = Y % 'Cooldown:'
    # Nhallish
    hero('AVn1', 'AHtb', 'Void Grasp', 'Q', 0,
         ['A void bolt seizes an enemy: %d damage, pulled 200 towards Nhallish and stunned %s s.|n|n%s 9 seconds.'
          % (d, s, cd) for d, s in ((100, '1'), (190, '1.25'), (280, '1.5'))],
         'A void bolt that damages, pulls and stuns an enemy.',
         {'Htb1': [100.0, 190.0, 280.0], 'adur': [2.0, 2.5, 3.0], 'ahdu': [1.0, 1.25, 1.5], 'acdn': 9.0,
          'amcs': 75, 'aran': 600.0, 'amat': M('vbolt3'), 'amsp': 1000, 'aart': BTN % 'BTNOrbOfDarkness',
          'arar': BTN % 'BTNOrbOfDarkness'})
    hero('AVn2', 'ANht', 'Lament of Shadows', 'W', 1,
         ['A wail from the Void: %d damage to enemies within 500, and their damage is lowered by %d%% for 10 '
          'seconds.|n|n%s 14 seconds.' % (d, p, cd) for d, p in ((100, 20), (190, 30), (280, 40))],
         'Damages nearby enemies and lowers their damage.',
         {'Roa1': [0.20, 0.30, 0.40], 'aare': 500.0, 'adur': 10.0, 'ahdu': 10.0, 'acdn': 14.0, 'amcs': 90,
          'aart': BTN % 'BTNHowlOfTerror', 'arar': BTN % 'BTNHowlOfTerror'})
    hero('AVn3', 'AEev', 'Phase Shroud', 'E', 2,
         ['Nhallish drifts half out of the world: %d%% of attacks pass through him.' % p for p in (10, 18, 26)],
         'Attacks sometimes pass through Nhallish.',
         {'Eev1': [0.10, 0.18, 0.26], 'aart': BTN % 'BTNEvasion', 'arar': BTN % 'BTNEvasion'})
    hero('AVn4', 'AHav', 'Unbound Revenant', 'R', 3,
         ['Nhallish lets the Void take his body for 45 seconds: +800 hit points, +40 damage, +6 armor and immunity '
          'to spells.|n|n%s 150 seconds.' % cd],
         'Nhallish becomes the Void Revenant.',
         {'Hav1': 6.0, 'Hav2': 800.0, 'Hav3': 40.0, 'Hav4': 0.0, 'adur': 45.0, 'ahdu': 45.0, 'acdn': 150.0,
          'amcs': 150, 'aart': BTN % 'BTNAvatar', 'arar': BTN % 'BTNAvatar'})
    # Anomalus
    hero('AVa1', 'AOsh', 'Voidbolt', 'Q', 0,
         ['A wave of void energy: %d damage to every enemy in an 800 line.|n|n%s 8 seconds.' % (d, cd)
          for d in (100, 190, 280)],
         'A line of void energy.',
         {'Osh1': [100.0, 190.0, 280.0], 'Osh2': 1000.0, 'Osh3': 800.0, 'Osh4': 125.0, 'acdn': 8.0, 'amcs': 90,
          'amat': M('varrow'), 'aart': BTN % 'BTNShockWave', 'arar': BTN % 'BTNShockWave'})
    hero('AVa2', 'ANcl', 'Rift Gate', 'W', 1,
         ['Opens two linked rifts for %d seconds, one at Anomalus and one at the target point (up to %d away). Your '
          'units and your allies\' units sent into one step out of the other.|n|n%s %d seconds.' % (t, r, cd, c)
          for t, r, c in ((12, 900, 25), (16, 1100, 22), (20, 1300, 19))],
         'Two linked rifts that carry your army.',
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS['AVa2'],
          'aran': [900.0, 1100.0, 1300.0], 'acdn': [25.0, 22.0, 19.0], 'amcs': 75, 'aani': 'spell',
          'aart': BTN % 'BTNPortal', 'arar': BTN % 'BTNPortal'})
    hero('AVa3', 'AHbz', 'Void Rain', 'E', 2,
         ['Void shards rain on an area in 6 waves, each dealing %d damage.|n|n%s 9 seconds.' % (d, cd)
          for d in (20, 35, 50)],
         'Shards of the Void rain on an area.',
         {'Hbz1': 6, 'Hbz2': [20.0, 35.0, 50.0], 'Hbz3': 6, 'Hbz4': 0.5, 'Hbz5': 0.0, 'Hbz6': [200.0, 400.0, 600.0],
          'acdn': 9.0, 'amcs': 75, 'aeat': M('vrainm'), 'aart': BTN % 'BTNBlizzard', 'arar': BTN % 'BTNBlizzard'})
    hero('AVa4', 'AHmt', 'Mass Rift', 'R', 3,
         ['Carries Anomalus and up to 24 nearby units of yours through the Void to a friendly unit or building, '
          'anywhere on the map.|n|n%s 90 seconds.' % cd],
         'The whole army steps through the Void.',
         {'Hmt1': 24, 'Hmt2': 3.0, 'Hmt3': 1, 'aare': 700.0, 'acdn': 90.0, 'amcs': 150,
          'aart': BTN % 'BTNMassTeleport', 'arar': BTN % 'BTNMassTeleport'})
    # Prime Worldsoul Azeroth (ids AVh1..AVh4 kept from the hydra she replaced)
    hero('AVh1', 'ANbf', 'Worldfire', 'Q', 0,
         ['The fire at the heart of the world bursts out in a cone: %d damage, then %d damage a second for 5 seconds.'
          '|n|n%s 10 seconds.' % (d, b, cd) for d, b in ((100, 10), (190, 15), (280, 20))],
         "A cone of the world's fire.",
         {'Ucs1': [100.0, 190.0, 280.0], 'Nbf5': [10.0, 15.0, 20.0], 'acdn': 10.0, 'amcs': 80,
          'aart': BTN % 'BTNBreathOfFire', 'arar': BTN % 'BTNBreathOfFire'})
    hero('AVh2', 'AEbl', 'Ley Line Step', 'W', 1,
         ['Steps along a ley line to a point up to %d away; enemies within 250 of where she arrives take %d damage.'
          '|n|n%s 12 seconds.' % (r, d, cd) for r, d in ((700, 100), (800, 190), (900, 280))],
         'A teleport along the ley lines that bursts where it ends.',
         {'Ebl1': [700.0, 800.0, 900.0], 'Ebl2': 200.0, 'acdn': 12.0, 'amcs': 75,
          'aart': BTN % 'BTNBlink', 'arar': BTN % 'BTNBlink'})
    hero('AVh3', 'AHab', 'Pulse of the World', 'E', 2,
         ['Nearby friendly units regain %s more mana a second.' % m for m in ('0.75', '1.5', '2.25')],
         'An aura that quickens the mana of nearby allies.',
         {'aart': BTN % 'BTNBrilliance', 'arar': BTN % 'BTNBrilliance'})
    hero('AVh4', 'ANcl', 'Heart of Azeroth', 'R', 3,
         ['The world-soul wakes: after 1 second, 600 damage (more with intelligence) to enemies within 600 and 500 '
          'hit points to friendly units within 600.|n|n%s 120 seconds.' % cd],
         'The heart of the world wakes.',
         {'Ncl1': 1.0, 'Ncl2': 0, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS['AVh4'], 'acdn': 120.0,
          'amcs': 200, 'aani': 'spell', 'aart': BTN % 'BTNHeartOfAszune', 'arar': BTN % 'BTNHeartOfAszune'})
    # Dimensius
    hero('AVd1', 'ANcl', 'Dark Matter', 'Q', 0,
         ['Dark matter falls on an area: after 1 second, %d damage to enemies within 250, slowed for 3 seconds.'
          '|n|n%s 8 seconds.' % (d, cd) for d in (100, 190, 280)],
         'Dark matter crushes an area.',
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS['AVd1'], 'aran': 800.0,
          'aare': 250.0, 'acdn': 8.0, 'amcs': 80, 'aani': 'spell',
          'aart': BTN % 'BTNOrbOfDarkness', 'arar': BTN % 'BTNOrbOfDarkness'})
    hero('AVd2', 'AEbl', 'Event Horizon', 'W', 1,
         ['Steps through the Void to a point up to %d away and pulls the enemies within 400 of it 200 inward, '
          'dealing %d damage.|n|n%s %d seconds.' % (r, d, cd, c) for r, d, c in ((700, 100, 14), (800, 190, 12),
                                                                                    (900, 280, 10))],
         'A teleport that drags the enemy in.',
         {'Ebl1': [700.0, 800.0, 900.0], 'Ebl2': 200.0, 'acdn': [14.0, 12.0, 10.0], 'amcs': 90,
          'aart': BTN % 'BTNDarkSummoning', 'arar': BTN % 'BTNDarkSummoning'})
    hero('AVd3', 'AOae', 'Starving Void', 'E', 2,
         ['Enemies within 600 of Dimensius move and attack %d%% slower.' % p for p in (10, 15, 20)],
         'An aura that starves enemies of strength.',
         {'Oae1': [-0.10, -0.15, -0.20], 'Oae2': [-0.10, -0.15, -0.20], 'aare': 600.0,
          'atar': 'air,ground,enemy,vuln,invu', 'aart': BTN % 'BTNUnholyAura', 'arar': BTN % 'BTNUnholyAura'})
    hero('AVd4', 'ANcl', 'Stellar Collapse', 'R', 3,
         ['A star collapses on the target area: after 1.5 seconds, 600 damage (more with strength) to enemies '
          'within 400.|n|n%s 120 seconds.' % cd],
         'A collapsing star.',
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS['AVd4'], 'aran': 900.0,
          'aare': 400.0, 'acdn': 120.0, 'amcs': 200, 'aani': 'spell',
          'aart': BTN % 'BTNStarfall', 'arar': BTN % 'BTNStarfall'})


# --------------------------------------------------------------------------- units
def _unit(recs, nid, base, name, model, icon, x, y, key, tip, fields):
    f = {'unam': name, 'umdl': model, 'uico': icon, 'ubpx': x, 'ubpy': y, 'uhot': key,
         'utip': hot(fields.pop('utip', None) or ('Train %s' % name if key is None else tip)),
         'utub': fields.pop('_text', '')}
    if key is None:
        f.pop('uhot')
    who = next((k for k in VF.TIMES if VA.model_path(k) == model), None)
    if who:                                                 # its fall is seen to the end
        f['udtm'] = VF.TIMES[who]
        if who in VF.KINDS:
            f['udea'] = VF.KINDS[who]
    f.update(fields)
    obj(recs, nid, base, f)


# Command card places follow the Undead building each one is made from (Necropolis, Crypt, Graveyard, ...), so the
# Void builds and trains from the same places as the Undead; the Void Gate takes the Sacrificial Pit's place and
# the Void Shade is trained at the hall.
def _units(recs):
    ic = lambda k: VA.icon_path(k)
    up_melee = 'RV01,RV03,' + BACKPACK
    up_ranged = 'RV02,RV03,' + BACKPACK
    up_air = 'RV02,RV04,' + BACKPACK
    inv = 'AVin'
    _unit(recs, WORKER, 'uaco', 'Naaru Shard', M('naaru'), ic('naaru'), 0, 0, 'N', 'Train @Naaru Shard', {
        'uabi': 'Aaha,Auns,Aren', 'usca': 0.35, 'uhpm': 220, 'ugol': 75, 'ulum': 0, 'ufoo': 1,
        'ubld': 15, 'umvs': 270, 'ureq': '', 'upgr': '',
        'ubui': ','.join([HALL1, BUNKER, ABYSS, BASTION, ALTAR, PRISON, DSHRINE, SPIRE, SIPHON, SHOP, GATE]),
        '_text': ('A shard of a broken Naaru. Drains the gold of a Void Siphon and calls the Void buildings '
                  'out of the Void. Can mend and unsummon buildings.')})
    _unit(recs, VOIDLING, 'ugho', 'Voidling', M('voidling'), ic('voidling'),
          0, 0, 'V', 'Train @Voidling', {
              'uabi': 'AVhv,' + inv, 'usca': 0.75, 'ureq': '', 'upgr': up_melee + ',RV05',
              '_text': ('Eats whole trees: the tree turns to crystal while it feeds and it carries the whole tree '
                        'home once the tree is gone. Fights in melee.')})
    _unit(recs, WITCH, 'ucry', 'Rift Witch', M('witch'), ic('witch'), 1, 0, 'W', 'Train Rift @Witch', {
        'uabi': 'AVps,' + inv, 'usca': 1.0, 'ureq': '', 'upgr': up_ranged, 'uaen': 1, 'ua1g': GROUND_AIR,
        'ua1w': 'missile', 'ua1m': M('varrow'), 'ua1z': 1100, 'ua1r': 500, 'uacq': 600.0,
        '_text': 'A ranged fighter that can step through the Void (Phase Step). Attacks land and air units.'})
    _unit(recs, DRAKE, 'ugar', 'Void Drake', M('drake'),
          ic('drake'), 0, 0, 'D', 'Train Void @Drake', {
              'uabi': 'AVpo,' + inv, 'usca': 0.8, 'ureq': '', 'upgr': up_air, 'uaen': 1, 'ua1g': GROUND_AIR,
              'ua1w': 'missile', 'ua1m': M('vbolt1'), 'ua1z': 1000, 'ua1r': 300, 'uacq': 500.0,
              '_text': 'A fast flyer of the Void that can slip out of the world (Phase Out). Attacks land and air.'})
    _unit(recs, THRASH, 'umtw', 'Void Thrasher', M('thrash'), VA.icon_path('thrash'), 0, 0, 'H',
          'Train Void T@hrasher', {
              'uabi': inv, 'usca': 0.33, 'ureq': HALL3, 'upgr': up_ranged + ',RV11', 'uaen': 1,
              'ua1g': 'ground,structure,debris,tree,wall,item,ward', 'uhpm': 700, 'ugol': 280, 'ulum': 90,
              'ufoo': 4, 'ua1b': 80, 'ua1d': 1, 'ua1s': 20, 'ua1r': 900, 'ua1m': M('vball3'),
              '_text': 'A walking siege engine. Long range, strong against buildings.'})
    _unit(recs, TERROR, 'uabo', 'Void Terror', M('terror'), ic('terror'), 1, 0, 'T', 'Train Void @Terror', {
        'uabi': 'AVpc,' + inv, 'usca': 0.9, 'ureq': '', 'upgr': up_melee,
        '_text': 'A heavy melee beast that can charge through the Void (Phase Charge).'})
    _unit(recs, GOLEM, 'uabo', 'Void Golem', M('golem'), VA.icon_path('golem'), 2, 0, 'G', 'Train Void @Golem', {
        'uabi': 'AVrs,ACmi,' + inv, 'usca': 0.9, 'ureq': HALL3, 'upgr': up_melee, 'uhpm': 1600, 'udef': 4,
        'ugol': 330, 'ulum': 90, 'ufoo': 5, 'ubld': 50, 'ua1b': 38, 'ua1d': 2, 'ua1s': 8,
        '_text': 'A towering golem of void stone. Immune to spells; its blows can slam the ground (Rift Slam).'})
    _unit(recs, HYDRA, 'ucry', 'Abyssal Hydra', M('hydra'), ic('hydra'), 3, 0, 'Y', 'Train Abyssal H@ydra', {
        'uabi': 'AVhy,' + inv, 'usca': 0.8, 'ureq': HALL3, 'upgr': up_ranged, 'uhpm': 1100, 'udef': 3,
        'ugol': 290, 'ulum': 100, 'ufoo': 5, 'ubld': 55, 'uaen': 1, 'ua1g': 'ground,structure,debris,item,ward',
        'ua1w': 'missile', 'ua1m': M('vball1'), 'ua1z': 900, 'ua1r': 450, 'uacq': 600.0, 'ua1b': 32, 'ua1d': 2,
        'ua1s': 8,
        '_text': 'A many-headed beast of the abyss. Spits void at land units and breathes the abyss.'})
    _unit(recs, LORD, 'unec', 'Void Lord', M('lord'), ic('lord'), 0, 0, 'L', 'Train Void @Lord', {
        'uabi': 'AVvr,AVsm,' + inv, 'usca': 0.8, 'ureq': '', 'upgr': up_ranged + ',RV07', 'umpm': 300, 'umpi': 100,
        'ua1m': M('vball1'), 'uaen': 1, 'ua1g': GROUND_AIR,
        '_text': 'A caster that mends wounds and, once trained, opens Void Rifts for the army.'})
    _unit(recs, SORC, 'uban', 'Void Sorceress', M('sorc'), ic('sorc'), 1, 0, 'S',
          'Train Void @Sorceress', {
              'uabi': 'Acrs,AVdb,AVbn,' + inv, 'udaa': 'Acrs', 'usca': 1.0, 'ureq': '',
              'upgr': up_ranged + ',RV08', 'umpm': 400, 'umpi': 100, 'ua1m': M('varrow'), 'uaen': 1,
              'ua1g': GROUND_AIR,
              '_text': 'A caster that curses; once trained it shields (Adept) and banishes (Master).'})
    _unit(recs, NDRAGON, 'ufro', 'Nether Dragon', M('ndragon'), ic('ndragon'), 1, 0, 'R',
          'Train Nethe@r Dragon', {
              'uabi': inv, 'usca': 0.5, 'ureq': HALL3, 'upgr': up_air, 'uaen': 1, 'ua1g': GROUND_AIR,
              'ua1m': M('vball3'),
              '_text': 'A great dragon of the Nether. Attacks land and air units.'})
    # trained at the hall (user 12-20: no Vortex of Sacrifice), faster than the Undead Shade (350)
    _unit(recs, SHADE, 'ushd', 'Void Shade', M('shade'), ic('shade'), 1, 0, 'A',
          'Train Void Sh@ade', {
              'uabi': 'Atru,Agho,AVar', 'ureq': HALL2, 'ugol': 60, 'ulum': 0, 'umvs': 450,
              '_text': 'An invisible scout that sees the unseen and, once trained, anchors a rift to your gates.'})
    _unit(recs, RIFT, 'ncop', 'Void Rift', TELE_TO, BTN % 'BTNPortal', 0, 0, None, '', {
        'uabi': 'Avul', 'usca': 1.0, 'ureq': '', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'uhpm': 500,
        '_text': 'A rift into the Void, linked to another.'})
    # ---- buildings (vd_build.py makes them in game units; the scale keeps them at the size of the Undead buildings)
    B = lambda nid, base, name, mk, icon, x, y, key, f: _unit(recs, nid, base, name, M(mk), icon, x, y, key,
                                                              'Build @' + name if key else '', f)
    B(HALL1, 'unpl', 'Void-crafted Hall', 'hall1', ic('hall1'), 0, 0, 'H', {
        'utip': 'Build Void-crafted @Hall', 'utra': WORKER + ',' + SHADE, 'uupt': HALL2, 'ures': BACKPACK + ',RV13',
        'usca': 0.92, 'uabi': 'Abgl,Arlm', 'udep': HALL2 + ',' + HALL3, 'ureq': '',
        '_text': 'The heart of a Void base. Trains Naaru Shards and Void Shades, takes in lumber and spreads the blight.'})
    B(HALL2, 'unp1', 'Nethershrine', 'hall2', ic('hall2'), 0, 2, 'U', {
        'utip': '@Upgrade to Nethershrine', 'utra': WORKER + ',' + SHADE, 'uupt': HALL3, 'ures': BACKPACK + ',RV13',
        'usca': 0.92,
        'uabi': 'Abgl,Arlm', 'udep': HALL3, 'ureq': '',
        '_text': 'The second tier of the Void.'})
    B(HALL3, 'unp2', 'The Great Rift', 'hall3', ic('hall3'), 0, 2, 'U', {
        'utip': '@Upgrade to The Great Rift', 'utra': WORKER + ',' + SHADE, 'uupt': '', 'ures': BACKPACK + ',RV13',
        'usca': 0.92,
        'uabi': 'Abgl,Arlm,AVbg,AVsv', 'ureq': DSHRINE,
        '_text': 'The third tier of the Void. The Great Rift is also a Void Gate.'})
    B(ABYSS, 'usep', 'Abyss Rift', 'rift', ic('rift'), 1, 0, 'R', {
        'utip': 'Build Abyss @Rift', 'utra': VOIDLING + ',' + WITCH, 'ures': 'RV05,RV06', 'usca': 0.95,
        'uabi': 'Abgs', 'ureq': '', '_text': 'Calls Voidlings and Rift Witches.'})
    B(SIPHON, 'ugol', 'Void Siphon', 'siphon', ic('siphon'), 2, 0, 'G', {
        'utip': 'Build Void Siphon [%s]' % (Y % 'G'), 'ureq': '', 'usca': 0.9,
        '_text': 'Built on a gold mine. Naaru Shards drain its gold without carrying it.'})
    B(BASTION, 'ugrv', 'Bastion of Lament', 'bastion', ic('bastion'), 3, 0, 'B', {
        'utip': 'Build @Bastion of Lament', 'ures': ','.join(UPGRADES), 'utra': '', 'usca': 0.95,
        'uabi': 'Abgs,Arlm', 'ureq': '', '_text': 'Researches the weapons and armor of the Void.'})
    B(BUNKER, 'uzig', 'Shadow Bunker', 'bunker', ic('bunker'), 0, 1, 'Z', {
        'utip': 'Build Shadow Bunker [%s]' % (Y % 'Z'), 'uupt': TOWER, 'uabi': 'Abgs,Arlm', 'ureq': '',
        'usca': 1.0, '_text': 'Gives 10 food and takes in lumber. Can become a Void Bunker that shoots land and air.'})
    B(TOWER, 'uzg1', 'Void Bunker', 'tower', ic('tower'), 0, 2, 'T', {
        'utip': 'Upgrade to Void Bunker [%s]' % (Y % 'T'), 'uabi': 'Abgs,Arlm', 'ureq': '', 'ua1m': M('vbolt2'),
        'usca': 1.0, 'ulpz': 130.0, '_text': 'A Shadow Bunker that shoots void bolts at land and air units.'})
    B(ALTAR, 'uaod', 'Altar of the Abyss', 'altar', ic('altar'), 1, 1, 'A', {
        'utip': 'Build Altar of the @Abyss', 'utra': ','.join([NHALLISH, ANOMALUS, AZEROTH, DIMENSIUS]), 'useu': '',
        'usca': 0.9, 'uabi': 'Abgs', 'ureq': '', '_text': 'Summons and revives the heroes of the Void.'})
    B(PRISON, 'utod', 'Prison of the Tortured', 'prison', ic('prison'), 2, 1, 'P', {
        'utip': 'Build @Prison of the Tortured', 'utra': LORD + ',' + SORC, 'ures': 'RV07,RV08', 'usca': 0.95,
        'uabi': 'Abgs', 'ureq': HALL2, '_text': 'Trains the casters of the Void.'})
    B(DSHRINE, 'uslh', 'Dark Shrine', 'dshrine', ic('dshrine'), 3, 1, 'D', {
        'utip': 'Build @Dark Shrine', 'utra': ','.join([THRASH, TERROR, GOLEM, HYDRA]), 'ures': 'RV09,RV10,RV11',
        'usca': 0.9, 'uabi': 'Abgs', 'ureq': HALL2, '_text': 'Calls the heavy beasts and engines of the Void.'})
    B(SPIRE, 'ubon', 'Shatter Spire', 'spire', ic('spire'), 1, 2, 'S', {
        'utip': 'Build Shatter @Spire', 'utra': DRAKE + ',' + NDRAGON, 'ures': 'RV12', 'usca': 0.9,
        'uabi': 'Abgs', 'ureq': HALL2, '_text': 'Calls the flyers of the Void.'})
    B(SHOP, 'utom', 'Shrine of Whispers', 'shop', ic('shop'), 2, 2, 'W', {
        'utip': 'Build Shrine of @Whispers', 'ureq': '', 'usca': 0.9, '_text': 'Sells items.'})
    # (0, 2): the Vortex of Sacrifice's place; (3, 2) was under the build menu's Cancel button
    B(GATE, 'uzig', 'Void Gate', 'gate', ic('gate'), 0, 2, 'E', {
        'utip': 'Build Void Gat@e', 'uupt': '', 'uabi': 'AVbg,AVsv', 'ufma': 0, 'upar': '', 'usca': 1.0,
        'ugol': 120, 'ulum': 40, 'ubld': 35, 'uhpm': 600, 'ureq': '',
        '_text': ('A gate into the Void. Link two gates with Bind Gate: your units and your allies\' units sent '
                  'into one step out of the other. Needs no blight. A gate hit in the last 3 seconds lets no '
                  'one through.')})
    # ---- heroes
    hero_base = {'ureq': '', 'urq1': HALL2, 'urq2': HALL3, 'urqc': 3, 'upru': 1}

    def H(nid, base, cls, proper, model, icon, x, key, prim, st, ag, it, abil, f):
        g = dict(hero_base)
        g.update({'upro': proper, 'upra': prim, 'ustr': st[0], 'ustp': st[1], 'uagi': ag[0], 'uagp': ag[1],
                  'uint': it[0], 'uinp': it[1], 'uhab': abil, 'uabi': 'AInv,AVgw'})
        g.update(f)
        _unit(recs, nid, base, cls, model, icon, x, 0, key, 'Summon @' + cls, g)
    H(NHALLISH, 'Udre', 'Void Revenant', 'Nhallish', M('nhallish'), ic('nhallish'), 0, 'N', 'STR',
      (24, 3.0), (14, 1.5), (16, 2.0), 'AVn1,AVn2,AVn3,AVn4', {
          'usca': 1.1, 'utip': 'Summon @Nhallish',
          '_text': 'Melee hero of the Void. Grasps, wails and becomes the Revenant. |n|nCan learn Void Grasp, '
                   'Lament of Shadows, Phase Shroud and Unbound Revenant.'})
    H(ANOMALUS, 'Ulic', 'Arcane Void Wraith', 'Anomalus', M('anomalus'), ic('anomalus'), 1, 'O', 'INT',
      (17, 2.0), (14, 1.0), (23, 3.2), 'AVa1,AVa2,AVa3,AVa4', {
          'usca': 1.0, 'utip': 'Summon An@omalus', 'ua1m': M('vbolt1'), 'ua1r': 600,
          '_text': 'Ranged caster of the Void. Opens rifts and carries the army. |n|nCan learn Voidbolt, Rift Gate, '
                   'Void Rain and Mass Rift.'})
    H(AZEROTH, 'Ulic', 'Prime Worldsoul', 'Azeroth', M('azeroth'), ic('azeroth'), 2, 'Z', 'INT',
      (18, 2.2), (15, 1.4), (24, 3.0), 'AVh1,AVh2,AVh3,AVh4', {
          'usca': 1.35, 'utip': 'Summon A@zeroth', 'ua1m': M('vball1'), 'ua1r': 600,
          '_text': 'Ranged caster, the world-soul taken by the Void. Burns, walks the ley lines and wakes the heart '
                   'of the world. |n|nCan learn Worldfire, Ley Line Step, Pulse of the World and Heart of Azeroth.'})
    H(DIMENSIUS, 'Udre', 'The All-Devouring', 'Dimensius', M('dimensius'), BTN % 'BTNDimensius', 3, 'D', 'STR',
      (25, 3.2), (12, 1.2), (18, 2.2), 'AVd1,AVd2,AVd3,AVd4', {
          'usca': 0.9, 'utip': 'Summon @Dimensius', 'ua1r': 150,
          '_text': 'Melee strength hero, the lord of the Void. |n|nCan learn Dark Matter, Event Horizon, Starving '
                   'Void and Stellar Collapse.'})


# --------------------------------------------------------------------------- upgrades
def _upgrades(recs):
    tiers = ['', HALL2, HALL3]
    # weapons and armor: the Undead icons and places (they change with each level), names of the Void
    for nid, base, name, text in (
            ('RV01', 'Rume', 'Void Weapons', 'melee attack damage of Voidlings, Void Terrors and Void Golems'),
            ('RV02', 'Rura', 'Void Missiles', 'ranged attack damage of the Void'),
            ('RV03', 'Ruar', 'Void Carapace', 'armor of the land units of the Void'),
            ('RV04', 'Rucr', 'Nether Wings', 'armor of Void Drakes and Nether Dragons')):
        names = [name, 'Improved ' + name, 'Advanced ' + name]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s' % n for n in names],
            'gub1': ['Increases the %s.' % text] * 3, 'greq': tiers})
    # the unit buildings' researches: each unlocks an ability (areq on the ability) or raises a unit
    one = lambda nid, base, name, key, x, icon, text, req='', gold=100, lum=100, t=45, f=None: upgrade(
        recs, nid, base, dict({'gnam': name, 'gtp1': 'Research %s [%s]' % (name, Y % key), 'ghk1': key,
                               'gub1': text, 'gar1': BTN % icon, 'gbpx': x, 'gbpy': 2, 'greq': req, 'glvl': 1,
                               'gglb': gold, 'glmb': lum, 'gtib': t}, **(f or {})))
    one('RV05', 'Rugf', 'Void Hunger', 'H', 0, 'BTNGhoulFrenzy',
        'Voidlings attack 25% faster and move faster.', HALL2, 100, 150)
    one('RV06', 'Rupc', 'Phase Step', 'P', 1, 'BTNBlink', 'Rift Witches learn Phase Step: a short step '
        'through the Void.', HALL2, 75, 100)
    one('RV09', 'Rupc', 'Phase Charge', 'C', 0, 'BTNBlink', 'Void Terrors learn Phase Charge: a charge '
        'through the Void that hits enemies where they land.', HALL3, 125, 150)
    one('RV10', 'Rupc', 'Rift Slam', 'R', 1, 'BTNSmash', 'Void Golems learn Rift Slam: their blows sometimes '
        'slam the ground around them.', HALL3, 150, 150)
    one('RV11', 'Rhri', 'Annihilation', 'N', 2, 'BTNOrbOfDarkness', 'Void Thrashers shoot 200 farther.',
        HALL3, 100, 150)
    one('RV12', 'Rupc', 'Phase Out', 'P', 0, 'BTNInvisibility', 'Void Drakes learn Phase Out: they slip out '
        'of the world for a while.', HALL2, 100, 100)
    one('RV13', 'Rupc', 'Anchor Rift', 'R', 2, 'BTNPortal', 'Void Shades learn Anchor Rift: a rift linked to '
        'your nearest gate.', HALL2, 75, 75, f={'gbpy': 0})
    one('RV14', 'Rupm', 'Backpack', 'B', 3, 'BTNPackBeast', 'Lets the units of the Void carry items.', SHOP,
        50, 25, 20, f={'gbpy': 0})
    # caster training: two levels, like the Necromancer / Banshee training
    for nid, base, unit, key, x, icons, texts in (
            ('RV07', 'Rune', 'Void Lord', 'E', 0, ('BTNNecromancerAdept', 'BTNNecromancerMaster'),
             ('Void Lords learn Void Rift, and gain mana and hit points.', 'Void Lords gain more mana and hit points.')),
            ('RV08', 'Ruba', 'Void Sorceress', 'B', 1, ('BTNBansheeAdept', 'BTNBansheeMaster'),
             ('Void Sorceresses learn Dark Barrier, and gain mana and hit points.',
              'Void Sorceresses learn Banish to the Void, and gain more mana and hit points.'))):
        names = ['%s Adept Training' % unit, '%s Master Training' % unit]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % key) for n in names], 'ghk1': [key, key],
            'gub1': list(texts), 'gar1': [BTN % i for i in icons], 'gbpx': x, 'gbpy': 2, 'greq': [HALL2, HALL3]})


# --------------------------------------------------------------------------- the crystal tree
def _tree(recs):
    obj(recs, TREE, 'LTlt', {'bnam': 'Crystalsong Tree', 'bfil': VA.IMP + 'CrystalsongTree', 'bvar': 1,
                             'bhps': 100.0, 'bmis': 0.9, 'bmas': 1.1}, 'DestructableMetaData')


# --------------------------------------------------------------------------- apply
def _parse(d, mod):
    if d:
        return mod.parse(d)
    return {'_order': []}


def apply(w3a_bytes, w3u_bytes, w3q_bytes, w3b_bytes):
    a = w3a.parse(w3a_bytes)
    u = w3o.parse(w3u_bytes)
    q = _parse(w3q_bytes, w3a)
    b = _parse(w3b_bytes, w3o)
    _abilities(a)
    _units(u)
    _upgrades(q)
    _tree(b)
    # the relic's Dimensius summon (n005, Dimensius Classic) is now the Avatar of Dimensius: the hero has the name
    if 'n005' in u:
        w3o.set_field(u, 'n005', 'unam', 3, 'Avatar of Dimensius')
    return w3a.write(a), w3o.write(u), w3a.write(q), w3o.write(b)


def files():
    return VA.files()
