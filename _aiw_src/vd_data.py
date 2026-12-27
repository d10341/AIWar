"""The Void: a fifth race, picked in the lobby with Handicap 90% (object data; the script is vd_code.j).

apply(w3a, w3u, w3q, w3b) -> (w3a, w3u, w3q, w3b)     files() -> the imports (vd_assets.py)

Plan approved 2026-12-20 (memory project-void-race): blights the land like the undead; gold like the undead (a Void
Siphon on the mine, Naaru Shards drain it without trips); lumber by Voidlings that eat a WHOLE tree - the tree turns
into a Crystalsong Tree while they chop and they carry it home only when it is gone (vd_code.j VD_Tree*); the Naaru
Shard is an undead worker (the only kind a haunted mine lets in) and builds like an acolyte (user 12-20: not
spent like a wisp); Void Gates are linked by hand (Bind Gate) and a unit sent into a
bound gate comes out of the other one with the Void Teleport effect; every hero has the innate Gate Walker.

EAT AND GROW (asked 2026-12-27, memory project-void-highborne-redesign: the Void must not fight like the Undead with other
names). Lore: every being of the Void devours to grow, and the strongest devour the others (Dimensius the All-Devouring).
  * the eight beasts (BEASTS) swallow what dies near them - enemies, creeps, half of what their own dead were worth - and grow
    through three stages; they leave the building 10% weaker than an army unit of their price, full grown they are far stronger
  * two of a kind and stage merge into one of the next stage, and the food of one is free again
  * full grown they starve: two minutes without a meal away from the blight and they fall back a stage
  * full grown some have a gift of their own; the Rift Witch marks prey that is worth double, the Void Lord moves a stage from a
    dying beast to a healthy one, the Void Sorceress frightens, exiles and turns the dead into black holes
  * the Great Rift lets the Void itself walk in a full-grown beast for a minute, then it falls in on itself
The script (vd_code.j "the beasts") gets the numbers from here: code().

THE HEROES (redone 2026-12-27, HERO and vd_heroes.j): each has the spells his lore tells of instead of the stock ones with other
names; none of them hoards souls (Drakuru), pulls with an aura or stuns an area for 600 like the R of so many heroes of the map.

ids: units uV01..uV13, uV14 Crazed Mana Wraith and uV15 Chaotic Rift (Anomalus), buildings uV20..uV34, heroes HV01..HV04, abilities
AV** (AVs1..AVs8 the stages of the beasts), upgrades RV01..RV14, destructable VCst (the Crystalsong Tree).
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
WORKER, VOIDLING, WITCH, DRAKE, TERROR, LORD, SORC, GOLEM, THRASH, NDRAGON, SHADE, RIFT, HYDRA, WRAITH, CHAOS_RIFT = (
    'uV01', 'uV02', 'uV03', 'uV04', 'uV05', 'uV06', 'uV07', 'uV08', 'uV09', 'uV10', 'uV11', 'uV12', 'uV13', 'uV14', 'uV15')
HALL1, HALL2, HALL3, SIPHON, BUNKER, TOWER, ALTAR, ABYSS, GATE, BASTION, PRISON, DSHRINE, SPIRE, VORTEX, SHOP = (
    'uV20', 'uV21', 'uV22', 'uV23', 'uV24', 'uV25', 'uV26', 'uV27', 'uV28', 'uV29', 'uV30', 'uV31', 'uV32',
    'uV33', 'uV34')
NHALLISH, ANOMALUS, AZEROTH, DIMENSIUS = 'HV01', 'HV02', 'HV03', 'HV04'
TREE = 'VCst'
UPGRADES = ['RV01', 'RV02', 'RV03', 'RV04']
BACKPACK = 'RV14'

# Channel-based abilities: each needs an order of its own (Ncl6) - vd_code.j reads them by ability id, not by order
# (ra_code.j RA_VoidMagic gives these orders too)
ORDERS = {'AVbg': 'blackarrow', 'AVsv': 'ambush', 'AVgw': 'darkportal', 'AVvr': 'darkconversion',
          'AVar': 'animatedead', 'AVn1': 'soulburn', 'AVn2': 'howlofterror', 'AVn3': 'banish', 'AVn4': 'avatar',
          'AVa1': 'chainlightning', 'AVa2': 'carrionswarm', 'AVa4': 'stampede', 'AVh1': 'breathoffire', 'AVh2': 'taunt', 'AVh4': 'doom',
          'AVd1': 'cyclone', 'AVd2': 'devour', 'AVd4': 'earthquake',
          'AVmg': 'battleroar', 'AVmf': 'metamorphosis', 'AVtf': 'deathpact', 'AVpn': 'howlofterror',
          'AVcl': 'unstableconcoction', 'AVex': 'banish'}

# the beasts, in the order of vd_code.j VD_Kind: unit, food, size of the model, what it has besides hit points and damage
BEASTS = [
    (VOIDLING, 2, 0.75, None),
    (WITCH, 3, 1.0, None),
    (DRAKE, 2, 0.8, None),
    (TERROR, 4, 0.9, 'its blows swallow whole any land or air unit (not heroes) that is left with less than %d%% of its hit points'),
    (GOLEM, 5, 0.9, None),
    (THRASH, 4, 0.33, None),
    (NDRAGON, 7, 0.5, None),
    (HYDRA, 5, 0.8, None)]
# what a beast is at stage II and III, times stage I; the food it needs, times its own; how much bigger with each stage
LIFE2, HIT2, LIFE3, HIT3 = 1.25, 1.15, 1.6, 1.35
NEED2, NEED3, SIZE = 2, 5, 0.15
YOUNG = 0.9                         # a new beast has this much of the hit points and damage of an army unit of its price
REACH, MEAL, HUNGER = 600, 25, 120  # how far it smells the dead, hit points for each food eaten, seconds until it starves
SWALLOW, PREY = 15, 6               # Void Terror: percent of life; Rift Witch: seconds a prey stays marked
GATHER = 70                         # Void Thrasher: how far those it hits are drawn together (+ 20 a stage)
TEAR_D, TEAR_R, TEAR_T = 15, 150, 4 # Nether Dragon: damage a second, radius, seconds
HEAD = 70                           # Abyssal Hydra: the bite of its other heads, percent
TF_MANA, PANIC_MANA, COLLAPSE_MANA, EXILE_MANA = 75, 60, 75, 100
PANIC, MARK, COLLAPSE = 3.0, 10, 150
GOD_TIME, GOD_LIFE, GOD_HIT, GOD_BLAST = 60, 3.0, 2.0, 600

# the heroes (vd_heroes.j gets these numbers too); three numbers are those of the levels 1, 2 and 3 and lie one step apart
HERO = {
    # Nhallish - Soul Shred: damage, how far the soul is flung, its speed, how long the body is weak and by how much, what the soul heals,
    # damage and seconds of a body that caught it; Exhume: damage of each dead, how many, how long ago; Planar Shift; Your Souls Are Mine
    'SHRED': (100, 190, 280), 'SHRED_M': 75, 'FLUNG': 350, 'SOUL_V': 130, 'SOUL_T': 8, 'WEAK': (0.25, 0.35, 0.45), 'SOUL_H': (60, 110, 160),
    'BACK': 1.3, 'BACK_T': 6, 'EXHUME': (45, 65, 85), 'EXHUME_N': (6, 8, 10), 'EXHUME_M': 90, 'GRAVE_T': 25, 'SHIFT_T': (3, 4, 5),
    'SHIFT_M': 100, 'HOLD_N': 10, 'HOLD_T': 7, 'HOLD_P': 0.4, 'HOLD_MAX': 600, 'HOLD_M': 150,
    # Anomalus - Chaotic Burst: damage, leaps, share of each rift; Chaotic Rift: hit points, number, seconds, seconds between wraiths, the
    # wraith's seconds and what each level adds to it; Rift Shield; Reality Unwoven: damage a second, reach, seconds, wraiths
    'CHAOS': (90, 165, 240), 'CHAOS_N': (2, 3, 4), 'CHAOS_R': 0.25, 'CHAOS_M': 85, 'RIFT_L': (300, 450, 600), 'RIFT_L1': 300, 'RIFT_N': (2, 3, 4),
    'RIFT_T': 40, 'RIFT_M': 80, 'BIRTH': 10, 'WRAITH_T': 30, 'WRAITH_UP': 0.35, 'RIFT_S': (0.30, 0.45, 0.60), 'UNWEAVE': 110, 'UNWEAVE_R': 350,
    'UNWEAVE_T': 5, 'REBORN': 6,
    # Azeroth - Azerite Wound: damage, crystals, their seconds, what one mends, mana, damage in the Heart; Radiant Song; The Taken World:
    # reach, seconds; Heart of Azeroth: damage, healing
    'WOUND': (100, 190, 280), 'SHARD_N': (3, 4, 5), 'SHARD_T': 20, 'SHARD': (60, 90, 120), 'SHARD_M': 20, 'SHARD_D': 100, 'SONG_R': (500, 600, 700),
    'SONG_T': (2.0, 2.5, 3.0), 'SONG_M': 90, 'SPOIL_R': (300, 400, 500), 'SPOIL_T': 40, 'HEART': 600, 'HEART_H': 500,
    # Dimensius - Reverse Gravity: damage, reach, seconds; Devour: hit points of what he can swallow, his bite, how much it counts; The
    # All-Devouring: strength at most, food for each, how his size follows, reach of his weight; Stellar Collapse: damage a second, at the end
    'LIFT': (80, 150, 220), 'LIFT_R': 250, 'LIFT_T': (1.0, 1.25, 1.5), 'SWALLOW_L': (300, 500, 700), 'BITE': (100, 190, 280), 'EAT_F': 5, 'EAT_M': 75,
    'MASS': (10, 15, 20), 'MASS_F': 10, 'GIRTH': 0.9, 'GIRTH_UP': 0.015, 'GRAV_R': (300, 400, 500), 'STAR_D': 100, 'STAR_B': 250}


def by_level(t):
    """the levels (a, b, c) of a spell as an expression of the script's variable lv"""
    step = t[1] - t[0]
    assert abs(t[2] - t[1] - step) < 1e-9, t
    return '(%.3f + %.3f * lv)' % (t[0] - step, step)


def numbers(d):
    """the marks of a table like HERO"""
    return {'@%s@' % k: by_level(v) if isinstance(v, tuple) else '%.3f' % v for k, v in d.items()}


def code(j):
    """vd_code.j, with vd_heroes.j in its place and the numbers of this file"""
    heroes = open(os.path.join(HERE, 'vd_heroes.j'), encoding='utf-8').read().replace('\r\n', '\n')
    assert j.count('//@@VD_HEROES@@') == 1
    j = j.replace('//@@VD_HEROES@@', heroes.rstrip('\n'))
    beasts = ''.join('    set VD_KF[%d] = %d\n    set VD_KS[%d] = %s\n' % (i, food, i, size) for i, (_, food, size, _) in enumerate(BEASTS, 1))
    real = lambda v: '%.3f' % v
    marks = {'@BEASTS@': beasts.rstrip('\n'), '@LIFE2@': real(LIFE2), '@LIFE3@': real(LIFE3), '@HIT2@': real(HIT2), '@HIT3@': real(HIT3),
             '@NEED2@': real(NEED2), '@NEED3@': real(NEED3), '@SIZE@': real(SIZE), '@REACH@': real(REACH), '@MEAL@': real(MEAL),
             '@HUNGER@': '%d' % HUNGER, '@MANIFEST@': '%d' % GOD_TIME, '@SWALLOW@': real(SWALLOW / 100.0), '@PREY@': real(PREY),
             '@GATHER@': real(GATHER), '@TEAR_D@': real(TEAR_D / 2.0), '@TEAR_R@': real(TEAR_R), '@TEAR_T@': real(TEAR_T),
             '@HEAD@': real(HEAD / 100.0), '@TF_MANA@': real(TF_MANA), '@PANIC_MANA@': real(PANIC_MANA), '@EXILE_MANA@': real(EXILE_MANA),
             '@PANIC@': real(PANIC), '@MARK@': real(MARK), '@COLLAPSE@': real(COLLAPSE), '@GOD_LIFE@': real(GOD_LIFE),
             '@GOD_HIT@': real(GOD_HIT), '@GOD_BLAST@': real(GOD_BLAST), '@UNWEAVE_O@': ORDERS['AVa4'], **numbers(HERO)}
    for mark, text in marks.items():
        assert mark in j or mark[1:-1] in HERO, mark        # (some of the heroes' numbers are for the object data alone)
        j = j.replace(mark, text)
    left = re.findall('@[A-Z0-9_]+@', j)
    assert not left, left
    return j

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
EATS = 'Swallows what dies near it and grows, up to stage III.'
# the heads of the hydra (unit, stage): what the text of a stage ends with
HEADS = {(HYDRA, 2): '; a second head bites another enemy for %d%%.' % HEAD, (HYDRA, 3): '; two more heads bite two other enemies for %d%% each.' % HEAD}


def _abilities(recs):
    def spell(nid, name, key, x, icon, target, reach, wait, mana, targets, text, fields=None):
        """a spell whose work is done by vd_code.j VD_UnitSpell; target: 0 none, 1 a unit"""
        i = name.lower().find(key.lower())
        tip = name[:i] + Y % name[i] + name[i + 1:] if i >= 0 else '%s [%s]' % (name, Y % key)
        ability(recs, nid, 'ANcl', dict({
            'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[nid],
            'aran': reach, 'acdn': wait, 'amcs': mana, 'atar': targets, 'aart': BTN % icon, 'abpx': x, 'abpy': 2, 'ahky': key, 'aani': 'spell',
            'areq': '', 'atp1': tip, 'aub1': text + ('' if wait < 5 else '|n|n%s %d seconds.' % (Y % 'Cooldown:', wait))}, **(fields or {})))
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
    spell('AVmf', 'Manifestation of the Void', 'F', 2, 'BTNMetamorphosis', 1, 99999.0, 180.0, 0, 'air,ground,player,vuln,invu',
          'The Void itself walks in one of your full-grown beasts (stage III), anywhere on the map: %gx its hit points, %gx its damage, a '
          'giant for %d seconds. When its time is over - or when it is slain - it falls in on itself: a black hole draws the enemies '
          'within 700 in for 3 seconds and bursts for %d damage within 450. The beast is gone after that.'
          % (GOD_LIFE, GOD_HIT, GOD_TIME, GOD_BLAST))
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
    spell('AVtf', 'Void Transference', 'E', 1, 'BTNDeathPact', 1, 700.0, 10.0, TF_MANA, 'air,ground,player,vuln,invu',
          'Takes a stage from the most wounded of your beasts near the target (stage II or III, within 700) and gives it to the '
          'target, which also regains 35% of its hit points. What is about to die feeds what fights on.')
    spell('AVpn', 'Panic', 'C', 0, 'BTNHowlOfTerror', 1, 700.0, 12.0, PANIC_MANA, 'air,ground,enemy,organic',
          'An enemy unit sees the Void behind the world and runs from the Sorceress for %g seconds (heroes %g).'
          % (PANIC, PANIC / 2.0))
    spell('AVcl', 'Collapse', 'L', 1, 'BTNUnstableConcoction', 1, 700.0, 10.0, COLLAPSE_MANA,
          'air,ground,enemy,player',
          'Marks a unit for %d seconds. If it dies in that time - an enemy, or a beast of your own - its body becomes a black hole: '
          'it draws the enemies within 400 in for 2 seconds, then bursts for %d damage within 275.' % (MARK, COLLAPSE),
          {'areq': 'RV08', 'arqa': '1'})
    spell('AVex', 'Exile', 'X', 2, 'BTNBanish', 1, 600.0, 20.0, EXILE_MANA, 'air,ground,enemy,nonhero',
          'Throws an enemy unit through the Void: at once it stands at the Void Gate (or Great Rift) of yours that is nearest to the '
          'Sorceress, wherever that is. Not heroes, not the greatest creeps.', {'areq': 'RV08', 'arqa': '2'})
    # ---- the beasts (vd_code.j "the beasts"): what each needs to grow, and merging
    for i, (uid, food, _, gift) in enumerate(BEASTS, 1):
        last = {k: HEADS.get((uid, k), '.') for k in (2, 3)}
        if gift:
            last[3] = '; ' + gift % SWALLOW + '.'
        eats = ('What dies within %d - enemies, creeps, your own - is swallowed whole by the nearest beast of the Void. The bar '
                'shows the food it has eaten; each food also mends %d hit points. A fallen beast hands on half of what it had '
                'eaten.' % (REACH, MEAL))
        grown = '+%d%% hit points, +%d%% damage' % (round(LIFE3 * 100 - 100), round(HIT3 * 100 - 100))
        ability(recs, 'AVs%d' % i, 'ACev', {
            'anam': 'Devour', 'aher': 0, 'alev': 3, 'arlv': 0, 'Eev1': [0.0, 0.0, 0.0], 'aart': BTN % 'BTNDevour', 'abpx': 3, 'abpy': 2,
            'areq': '',
            'atp1': ['Devour - Stage I', 'Devour - Stage II', 'Devour - Stage III'],
            'aub1': [
                '%s|n|n%s at %d food: +%d%% hit points, +%d%% damage%s|n%s at %d food: %s%s' % (
                    eats, Y % 'Stage II', NEED2 * food, round(LIFE2 * 100 - 100), round(HIT2 * 100 - 100), last[2],
                    Y % 'Stage III', NEED3 * food, grown, last[3]),
                '%s|n|n%s at %d food: %s%s' % (eats, Y % 'Stage III', NEED3 * food, grown, last[3]),
                'Full grown: %s%s|n|n%s: the bar shows the seconds until it falls back to stage II. Any meal fills it, and on the '
                'blight it never starves.' % (grown, last[3], Y % 'Hunger')]})
    spell('AVmg', 'Merge', 'R', 1, 'BTNSpiritLink', 0, 0.0, 1.0, 0, '',
          'Two beasts of the same kind and stage become one of the next stage, with the hit points of both; the food of one is free '
          'again. Those you have selected pair off among themselves; a single one takes the nearest of its kind within 600.')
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
    H = HERO
    channel = lambda nid, target, area=0: {'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 3 if area else 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': ORDERS[nid], 'aani': 'spell',
                                           **({'aare': float(area) if not isinstance(area, tuple) else [float(x) for x in area]} if area else {})}
    icon = lambda s: {'aart': BTN % s, 'arar': BTN % s}
    ENEMY = 'air,ground,enemy,neutral,organic'
    # Nhallish: souls. He hoards none and spends none (that is Drakuru's way): each soul is fought over where it is
    hero('AVn1', 'ANcl', 'Soul Shred', 'Q', 0,
         ['Tears the soul out of an enemy: %d damage (more with strength). The soul is flung %d away and drifts to Nhallish. For %d seconds the body '
          'deals %d%% less damage. If the soul reaches him it heals him for %d; if the body catches it first (walk over it), it is whole again '
          'and deals %d%% more damage for %d seconds.|n|n%s %d seconds.'
          % (d, H['FLUNG'], H['SOUL_T'], round(w * 100), h, round(H['BACK'] * 100 - 100), H['BACK_T'], cd, 9)
          for d, w, h in zip(H['SHRED'], H['WEAK'], H['SOUL_H'])],
         'Tears a soul out of its body; it drifts to Nhallish and heals him unless the body catches it.',
         {**channel('AVn1', 1), **icon('BTNPossession'), 'acdn': 9.0, 'amcs': H['SHRED_M'], 'aran': 600.0, 'atar': ENEMY})
    hero('AVn2', 'ANcl', 'Exhume', 'W', 1,
         ['Those who fell within 900 of Nhallish in the last %d seconds, his own and the enemy\'s, rise once more: up to %d dead (never fewer than 3) each '
          'throw themselves at an enemy within 1000 for %d damage (more with strength), at most three at the same one.|n|n%s %d seconds.'
          % (H['GRAVE_T'], n, d, cd, 14) for d, n in zip(H['EXHUME'], H['EXHUME_N'])],
         'The newly fallen around Nhallish rise once more and throw themselves at his enemies.',
         {**channel('AVn2', 0), **icon('BTNAnimateDead'), 'acdn': 14.0, 'amcs': H['EXHUME_M']})
    hero('AVn3', 'ANcl', 'Planar Shift', 'E', 2,
         ['Nhallish steps to an enemy up to %d away and takes it out of this world: for %d seconds only the two of them can wound each other. No blow and '
          'no spell of anybody else hurts them, and they hurt nobody else.|n|n%s %d seconds.' % (r, s, cd, 18)
          for r, s in zip((600, 700, 800), H['SHIFT_T'])],
         'Takes an enemy into a realm where only Nhallish and it can wound each other.',
         {**channel('AVn3', 1), **icon('BTNAmbush'), 'acdn': 18.0, 'amcs': H['SHIFT_M'], 'aran': [600.0, 700.0, 800.0], 'atar': ENEMY})
    hero('AVn4', 'ANcl', 'Your Souls Are Mine', 'R', 3,
         ['Nhallish takes hold of the souls of up to %d enemies within 600 (heroes first) for %d seconds. Whatever wounds one of them strikes all the '
          'others too, for %d%% of the damage - up to %d (more with strength) on each.|n|n%s %d seconds.'
          % (H['HOLD_N'], H['HOLD_T'], round(H['HOLD_P'] * 100), H['HOLD_MAX'], cd, 130)],
         'Binds the souls of the enemies around him: the wound of one hurts them all.',
         {**channel('AVn4', 0), **icon('BTNDoom'), 'acdn': 130.0, 'amcs': H['HOLD_M']})
    # Anomalus: rifts one can fight over
    hero('AVa1', 'ANcl', 'Chaotic Burst', 'Q', 0,
         ['Raw magic bursts on an enemy for %d damage (more with intelligence) and leaps to %d enemies within 450 of it for half. Each of his Chaotic '
          'Rifts within 900 of the target strikes it too, for %d%%.|n|n%s %d seconds.' % (d, n, round(H['CHAOS_R'] * 100), cd, 8)
          for d, n in zip(H['CHAOS'], H['CHAOS_N'])],
         'A burst that leaps on; every rift near the target strikes it too.',
         {**channel('AVa1', 1), **icon('BTNPurge'), 'acdn': 8.0, 'amcs': H['CHAOS_M'], 'aran': 700.0, 'atar': ENEMY})
    hero('AVa2', 'ANcl', 'Chaotic Rift', 'W', 1,
         ['Tears a rift at a point up to 800 away, with %d hit points, for %d seconds. It bears a Crazed Mana Wraith at once and another each %d seconds '
          '(at most two at a time). His two newest rifts lead into each other: your units and your allies\' units sent into one step out of the other. '
          'He can keep %d rifts.|n|n%s %d seconds.' % (l, H['RIFT_T'], H['BIRTH'], n, cd, c)
          for l, n, c in zip(H['RIFT_L'], H['RIFT_N'], (14, 12, 10))],
         'A rift that bears mana wraiths and carries units; the enemy can tear it down.',
         {**channel('AVa2', 2), **icon('BTNDarkSummoning'), 'acdn': [14.0, 12.0, 10.0], 'amcs': H['RIFT_M'], 'aran': 800.0})
    hero('AVa3', 'ACev', 'Rift Shield', 'E', 2,
         ['While one of his Chaotic Rifts is within 600 of Anomalus, %d%% of all damage that would strike him strikes the rift instead.'
          % round(p * 100) for p in H['RIFT_S']],
         'The nearest rift takes a part of the wounds meant for Anomalus.',
         {'Eev1': [0.0, 0.0, 0.0], **icon('BTNLightningShield')})
    hero('AVa4', 'ANcl', 'Reality Unwoven', 'R', 3,
         ['For as long as he holds it, up to %d seconds, the world comes apart around Anomalus and around every Chaotic Rift of his, wherever it is: %d '
          'damage a second (more with intelligence) to the enemies within %d. Up to %d units that die in it come back as Crazed Mana Wraiths of his. '
          'Then the rifts are gone.|n|n%s %d seconds.' % (H['UNWEAVE_T'], H['UNWEAVE'], H['UNWEAVE_R'], H['REBORN'], cd, 110)],
         'The world comes apart around Anomalus and all his rifts.',
         {**channel('AVa4', 0), **icon('BTNManaFlare'), 'Ncl1': float(H['UNWEAVE_T']), 'aani': 'spell,channel', 'acdn': 110.0, 'amcs': 150})
    # Prime Worldsoul Azeroth (ids AVh1..AVh4 kept from the hydra she replaced)
    hero('AVh1', 'ANcl', 'Azerite Wound', 'Q', 0,
         ['The ground bursts open along a line of 800: %d damage (more with intelligence) to every enemy on it. %d crystals of azerite stay in the wound for '
          '%d seconds: a friendly unit that needs it and walks over one regains %d hit points and %d mana.|n|n%s %d seconds.'
          % (d, n, H['SHARD_T'], h, H['SHARD_M'], cd, 10) for d, n, h in zip(H['WOUND'], H['SHARD_N'], H['SHARD'])],
         'Opens the ground in a line and leaves azerite that mends whoever of yours takes it.',
         {**channel('AVh1', 2), **icon('BTNUsedSoulGem'), 'acdn': 10.0, 'amcs': 80, 'aran': 800.0})
    hero('AVh2', 'ANcl', 'Radiant Song', 'W', 1,
         ['The world-soul sings: enemies within %d leave their ranks and walk to her for %s seconds (heroes half as long); they do nothing else.'
          '|n|n%s %d seconds.' % (r, ('%g' % s), cd, 16) for r, s in zip(H['SONG_R'], H['SONG_T'])],
         'Enemies hear her song and walk to her.',
         {**channel('AVh2', 0), **icon('BTNCharm'), 'acdn': 16.0, 'amcs': H['SONG_M']})
    hero('AVh3', 'ACev', 'The Taken World', 'E', 2,
         ['The ground within %d of her turns to blight as she walks and recovers %d seconds after she has gone. On blight the beasts of the Void heal and '
          'do not starve.' % (r, H['SPOIL_T']) for r in H['SPOIL_R']],
         'The ground she walks on is blight for a while.',
         {'Eev1': [0.0, 0.0, 0.0], **icon('BTNCrystalBall')})
    hero('AVh4', 'ANcl', 'Heart of Azeroth', 'R', 3,
         ['The heart of the world beats once: friendly units within 600 regain %d hit points, and after 1 second the enemies within 600 take %d damage (more '
          'with intelligence). Every crystal of azerite she has left within 1500 bursts with it: %d damage within 200.|n|n%s %d seconds.'
          % (H['HEART_H'], H['HEART'], H['SHARD_D'], cd, 120)],
         'The heart of the world beats.',
         {**channel('AVh4', 0), **icon('BTNHeartOfAszune'), 'Ncl1': 1.0, 'acdn': 120.0, 'amcs': 200})
    # Dimensius: he eats and is heavy
    hero('AVd1', 'ANcl', 'Reverse Gravity', 'Q', 0,
         ['Up is down: the enemies within %d of a point fall into the air, hang there for %s and drop for %d damage (more with strength). Not '
          'flyers.|n|n%s %d seconds.' % (H['LIFT_R'], '1 second' if s == 1 else '%g seconds' % s, d, cd, 11) for d, s in zip(H['LIFT'], H['LIFT_T'])],
         'Enemies fall upward and drop.',
         {**channel('AVd1', 2, H['LIFT_R']), **icon('BTNTornado'), 'acdn': 11.0, 'amcs': 85, 'aran': 800.0})
    hero('AVd2', 'ANcl', 'Devour', 'W', 1,
         ['Swallows whole an enemy unit with at most %d hit points, or any beast of your own, and heals by what it had left. From heroes, the greatest creeps '
          'and whoever has more he bites %d (more with strength) off and heals as much. What he swallows himself counts %d times for The '
          'All-Devouring.|n|n%s %d seconds.' % (l, d, H['EAT_F'], cd, 12) for l, d in zip(H['SWALLOW_L'], H['BITE'])],
         'Swallows a weak enemy or a beast of your own; bites heroes.',
         {**channel('AVd2', 1), **icon('BTNDevourMagic'), 'acdn': 12.0, 'amcs': H['EAT_M'], 'aran': 300.0,
          'atar': 'air,ground,enemy,neutral,player,organic,mechanical'})
    hero('AVd3', 'ACev', 'The All-Devouring', 'E', 2,
         ['All that dies within %d of him feeds him too: +1 strength for each %d food (creeps: half their level), up to +%d, and he swells with it. Half of it '
          'is lost when he falls. Enemies within %d that turn away from him are held back: 30%% slower.' % (REACH, H['MASS_F'], m, r)
          for m, r in zip(H['MASS'], H['GRAV_R'])],
         'Dimensius grows with all that dies near him; nobody walks away from him easily.',
         {'Eev1': [0.0, 0.0, 0.0], **icon('BTNOrbOfDarkness')})
    hero('AVd4', 'ANcl', 'Stellar Collapse', 'R', 3,
         ['Throws a dead star that rolls 1200 in 4 seconds: it carries the enemies within 250 of it along, dealing %d damage a second, and bursts at the end for '
          '%d damage within 350 (more with strength).|n|n%s %d seconds.' % (H['STAR_D'], H['STAR_B'], cd, 120)],
         'A dead star rolls over the field and carries the enemies away.',
         {**channel('AVd4', 2), **icon('BTNSoulGem'), 'acdn': 120.0, 'amcs': 200, 'aran': 900.0})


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
    kinds = {uid: (i, food) for i, (uid, food, _, _) in enumerate(BEASTS, 1)}

    def young(uid, hp, base, dice, sides):
        """a beast fresh from its building: hit points and damage (base + dice x sides) of an army unit of its price, less a tenth.
        The mana bar is what it has eaten (vd_code.j VD_Bar)"""
        i, food = kinds[uid]
        avg = base + dice * (sides + 1) / 2.0
        return {'uhpm': round(hp * YOUNG), 'ua1b': round(base - avg * (1.0 - YOUNG)), 'ua1d': dice, 'ua1s': sides,
                'umpm': NEED2 * food, 'umpi': 0, 'umpr': 0.0}
    grows = lambda uid: ',AVs%d,AVmg,' % kinds[uid][0] + inv
    _unit(recs, WORKER, 'uaco', 'Naaru Shard', M('naaru'), ic('naaru'), 0, 0, 'N', 'Train @Naaru Shard', {
        'uabi': 'Aaha,Auns,Aren', 'usca': 0.35, 'uhpm': 220, 'ugol': 75, 'ulum': 0, 'ufoo': 1,
        'ubld': 15, 'umvs': 270, 'ureq': '', 'upgr': '',
        'ubui': ','.join([HALL1, BUNKER, ABYSS, BASTION, ALTAR, PRISON, DSHRINE, SPIRE, SIPHON, SHOP, GATE]),
        '_text': ('A shard of a broken Naaru. Drains the gold of a Void Siphon and calls the Void buildings '
                  'out of the Void. Can mend and unsummon buildings.')})
    _unit(recs, VOIDLING, 'ugho', 'Voidling', M('voidling'), ic('voidling'),
          0, 0, 'V', 'Train @Voidling', {
              'uabi': 'AVhv' + grows(VOIDLING), 'usca': 0.75, 'ureq': '', 'upgr': up_melee + ',RV05', **young(VOIDLING, 340, 10, 2, 2),
              '_text': ('Eats whole trees: the tree turns to crystal while it feeds and it carries the whole tree '
                        'home once the tree is gone. Fights in melee. ' + EATS)})
    _unit(recs, WITCH, 'ucry', 'Rift Witch', M('witch'), ic('witch'), 1, 0, 'W', 'Train Rift @Witch', {
        'uabi': 'AVps' + grows(WITCH), 'usca': 1.0, 'ureq': '', 'upgr': up_ranged, 'uaen': 1, 'ua1g': GROUND_AIR,
        'ua1w': 'missile', 'ua1m': M('varrow'), 'ua1z': 1100, 'ua1r': 500, 'uacq': 600.0, **young(WITCH, 550, 25, 1, 6),
        '_text': 'A ranged fighter that can step through the Void (Phase Step). Her arrows mark their prey for %d seconds: '
                 'whoever swallows it gets twice the food. Attacks land and air units. %s' % (PREY, EATS)})
    _unit(recs, DRAKE, 'ugar', 'Void Drake', M('drake'),
          ic('drake'), 0, 0, 'D', 'Train Void @Drake', {
              'uabi': 'AVpo' + grows(DRAKE), 'usca': 0.8, 'ureq': '', 'upgr': up_air, 'uaen': 1, 'ua1g': GROUND_AIR,
              'ua1w': 'missile', 'ua1m': M('vbolt1'), 'ua1z': 1000, 'ua1r': 300, 'uacq': 500.0, **young(DRAKE, 410, 60, 1, 10),
              '_text': 'A fast flyer of the Void that can slip out of the world (Phase Out). Attacks land and air. ' + EATS})
    _unit(recs, THRASH, 'umtw', 'Void Thrasher', M('thrash'), VA.icon_path('thrash'), 0, 0, 'H',
          'Train Void T@hrasher', {
              'uabi': grows(THRASH)[1:], 'usca': 0.33, 'ureq': HALL3, 'upgr': up_ranged + ',RV11', 'uaen': 1,
              'ua1g': 'ground,structure,debris,tree,wall,item,ward', 'ugol': 280, 'ulum': 90,
              'ufoo': 4, 'ua1r': 900, 'ua1m': M('vball3'), **young(THRASH, 700, 80, 1, 20),
              '_text': 'A walking siege engine. Long range, strong against buildings. The enemies one shot hits are drawn '
                       'together. ' + EATS})
    _unit(recs, TERROR, 'uabo', 'Void Terror', M('terror'), ic('terror'), 1, 0, 'T', 'Train Void @Terror', {
        'uabi': 'AVpc' + grows(TERROR), 'usca': 0.9, 'ureq': '', 'upgr': up_melee, **young(TERROR, 1175, 32, 1, 7),
        '_text': 'A heavy melee beast that can charge through the Void (Phase Charge). Full grown it swallows whole what is nearly '
                 'dead. ' + EATS})
    _unit(recs, GOLEM, 'uabo', 'Void Golem', M('golem'), VA.icon_path('golem'), 2, 0, 'G', 'Train Void @Golem', {
        'uabi': 'AVrs,ACmi' + grows(GOLEM), 'usca': 0.9, 'ureq': HALL3, 'upgr': up_melee, 'udef': 4,
        'ugol': 330, 'ulum': 90, 'ufoo': 5, 'ubld': 50, **young(GOLEM, 1600, 38, 2, 8),
        '_text': 'A towering golem of void stone. Immune to spells; its blows can slam the ground (Rift Slam). ' + EATS})
    _unit(recs, HYDRA, 'ucry', 'Abyssal Hydra', M('hydra'), ic('hydra'), 3, 0, 'Y', 'Train Abyssal H@ydra', {
        'uabi': 'AVhy' + grows(HYDRA), 'usca': 0.8, 'ureq': HALL3, 'upgr': up_ranged, 'udef': 3,
        'ugol': 290, 'ulum': 100, 'ufoo': 5, 'ubld': 55, 'uaen': 1, 'ua1g': 'ground,structure,debris,item,ward',
        'ua1w': 'missile', 'ua1m': M('vball1'), 'ua1z': 900, 'ua1r': 450, 'uacq': 600.0, **young(HYDRA, 1100, 32, 2, 8),
        '_text': 'A many-headed beast of the abyss. Spits void at land units and breathes the abyss; with each stage one more head '
                 'bites an enemy of its own. ' + EATS})
    _unit(recs, LORD, 'unec', 'Void Lord', M('lord'), ic('lord'), 0, 0, 'L', 'Train Void @Lord', {
        'uabi': 'AVvr,AVtf,' + inv, 'usca': 0.8, 'ureq': '', 'upgr': up_ranged + ',RV07', 'umpm': 300, 'umpi': 100,
        'ua1m': M('vball1'), 'uaen': 1, 'ua1g': GROUND_AIR,
        '_text': 'A caster that moves the growth of a dying beast to a healthy one and, once trained, opens Void Rifts for the '
                 'army.'})
    _unit(recs, SORC, 'uban', 'Void Sorceress', M('sorc'), ic('sorc'), 1, 0, 'S',
          'Train Void @Sorceress', {
              'uabi': 'AVpn,AVcl,AVex,' + inv, 'udaa': '', 'usca': 1.0, 'ureq': '',
              'upgr': up_ranged + ',RV08', 'umpm': 400, 'umpi': 100, 'ua1m': M('varrow'), 'uaen': 1,
              'ua1g': GROUND_AIR,
              '_text': 'A caster that puts enemies to flight; once trained she turns the dead into black holes (Adept) and exiles '
                       'enemies to your gates (Master).'})
    _unit(recs, NDRAGON, 'ufro', 'Nether Dragon', M('ndragon'), ic('ndragon'), 1, 0, 'R',
          'Train Nethe@r Dragon', {
              'uabi': grows(NDRAGON)[1:], 'usca': 0.5, 'ureq': HALL3, 'upgr': up_air, 'uaen': 1, 'ua1g': GROUND_AIR,
              'ua1m': M('vball3'), **young(NDRAGON, 1350, 91, 2, 12),
              '_text': 'A great dragon of the Nether. Attacks land and air units; where its breath strikes, a tear in the world hurts '
                       'the enemies for %d seconds. %s' % (TEAR_T, EATS)})
    # trained at the hall (user 12-20: no Vortex of Sacrifice), faster than the Undead Shade (350)
    _unit(recs, SHADE, 'ushd', 'Void Shade', M('shade'), ic('shade'), 1, 0, 'A',
          'Train Void Sh@ade', {
              'uabi': 'Atru,Agho,AVar', 'ureq': HALL2, 'ugol': 60, 'ulum': 0, 'umvs': 450,
              '_text': 'An invisible scout that sees the unseen and, once trained, anchors a rift to your gates.'})
    _unit(recs, RIFT, 'ncop', 'Void Rift', TELE_TO, BTN % 'BTNPortal', 0, 0, None, '', {
        'uabi': 'Avul', 'usca': 1.0, 'ureq': '', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'uhpm': 500,
        '_text': 'A rift into the Void, linked to another.'})
    # ---- what Anomalus makes (vd_heroes.j): a rift that can be torn down, and what comes out of it
    _unit(recs, CHAOS_RIFT, 'ohwd', 'Chaotic Rift', TELE_TO, BTN % 'BTNDarkSummoning', 0, 0, None, '', {
        'uabi': '', 'usca': 1.15, 'ussc': 2.0, 'ureq': '', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'uhpm': HERO['RIFT_L'][0], 'uhpr': 0.0, 'ulev': 3,
        'usid': 900, 'usin': 900, 'ubdg': 0, 'udea': 0, 'udtm': 2.2, 'ucol': 24.0, 'usnd': '', 'uimz': 90.0,
        '_text': 'A tear in the world, held open by Anomalus. Bears Crazed Mana Wraiths, takes a part of the wounds meant for him and leads to the '
                 'rift he made before or after it.'})
    _unit(recs, WRAITH, 'hwat', 'Crazed Mana Wraith', M('anomalus'), ic('anomalus'), 0, 0, None, '', {
        'uabi': '', 'usca': 0.5, 'ussc': 1.0, 'ureq': '', 'upgr': '', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'uhpm': 260, 'uhpr': 0.5, 'ulev': 3, 'udef': 1,
        'udty': 'small', 'umvs': 300, 'usnd': 'ObsidianDestroyer', 'udea': 0, 'udtm': 1.5, 'uaen': 1, 'ua1t': 'magic', 'ua1w': 'missile',
        'ua1m': M('vbolt1'), 'ua1z': 900, 'ua1r': 350, 'ua1b': 13, 'ua1d': 1, 'ua1s': 6, 'ua1c': 1.6, 'uacq': 600.0, 'ua1g': GROUND_AIR,
        '_text': 'Magic gone mad, born of a Chaotic Rift. Shoots land and air units until it burns out after %d seconds.' % HERO['WRAITH_T']})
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
        'uabi': 'Abgl,Arlm,AVbg,AVsv,AVmf', 'ureq': DSHRINE,
        '_text': 'The third tier of the Void. The Great Rift is also a Void Gate, and lets the Void itself walk in one of your '
                 'full-grown beasts (Manifestation).'})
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
                  'one through. Set the rally point of a building on a gate far away: its units step out there at once.')})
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
          '_text': 'Melee hero of the Void, a reaper of souls. Tears them out, calls up the newly fallen, fights an enemy alone in the spirit '
                   'realm and binds souls so that they suffer together. |n|nCan learn Soul Shred, Exhume, Planar Shift and Your Souls '
                   'Are Mine.'})
    H(ANOMALUS, 'Ulic', 'Arcane Void Wraith', 'Anomalus', M('anomalus'), ic('anomalus'), 1, 'O', 'INT',
      (17, 2.0), (14, 1.0), (23, 3.2), 'AVa1,AVa2,AVa3,AVa4', {
          'usca': 1.0, 'utip': 'Summon An@omalus', 'ua1m': M('vbolt1'), 'ua1r': 600,
          '_text': 'Ranged caster, raw magic that has gone mad. Tears rifts that bear mana wraiths, carry the army and guard him, and '
                   'fights with all of them at once. |n|nCan learn Chaotic Burst, Chaotic Rift, Rift Shield and Reality Unwoven.'})
    H(AZEROTH, 'Ulic', 'Prime Worldsoul', 'Azeroth', M('azeroth'), ic('azeroth'), 2, 'Z', 'INT',
      (18, 2.2), (15, 1.4), (24, 3.0), 'AVh1,AVh2,AVh3,AVh4', {
          'usca': 1.35, 'utip': 'Summon A@zeroth', 'ua1m': M('vball1'), 'ua1r': 600,
          '_text': 'Ranged caster, the world-soul taken by the Void. Bleeds azerite that mends her friends, sings enemies out of their '
                   'ranks, and the beasts of the Void do not starve where she walks. |n|nCan learn Azerite Wound, Radiant Song, The Taken '
                   'World and Heart of Azeroth.'})
    H(DIMENSIUS, 'Udre', 'The All-Devouring', 'Dimensius', M('dimensius'), BTN % 'BTNDimensius', 3, 'D', 'STR',
      (25, 3.2), (12, 1.2), (18, 2.2), 'AVd1,AVd2,AVd3,AVd4', {
          'usca': HERO['GIRTH'], 'utip': 'Summon @Dimensius', 'ua1r': 150,
          '_text': 'Melee strength hero, the lord of the Void. Swallows units whole, grows with all that dies near him and bends '
                   'gravity. |n|nCan learn Reverse Gravity, Devour, The All-Devouring and Stellar Collapse.'})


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
             ('Void Sorceresses learn Collapse, and gain mana and hit points.',
              'Void Sorceresses learn Exile, and gain more mana and hit points.'))):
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
