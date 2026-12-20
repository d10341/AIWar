"""The Guardians event (2026-12-16, asked by the user; design approved the same day).

From minute FIRST/60 on, one of four guardians - neutral heroes owned by Neutral Extra (GV_P) - comes for the strongest
hero of a human player, fights for G_STAY s and leaves; REST s after it is gone (beaten or not) the next one comes.
Only one walks the world at a time; a guardian that is beaten never comes back.  The computers' side is never a target:
before each spawn GV_Ally makes GV_P hostile to the human players and everyone allied with them both ways, and passive
to everyone else (the enemy computers, the neutral players).

  pick       the strongest hero (max life x (1 + 0.06 armor) x damage / cooldown) of a human player; a random guardian
             that is not beaten (not the last one while others remain)
  calm       it waits up to CALM_MAX s while enemy (computer) units stand within CALM_R of that hero, then WARN s of
             warning over the hero, then it comes, SPAWN_D away
  scaled     G_HP x the hero's life (at least MIN_HP), G_DPS x its damage per second, its armor + G_ARM, its level;
             non-heroes deal NONHERO, one hit takes at most CAP of its life (the Guardian of Order: CAP_ORDER)
  beaten     its relic (I9G1-I9G4) and a shard of the Sigil of Origin (I9S1-I9S4, one item that grows k/4) for the
             strongest hero of the killer's owner, GOLD gold for every human player
Each guardian has its own kit (JASS, no real abilities; skill damage is a share of the victim's max life):
  Life   Draconiac Dogmater      Undying Dogma, Thornbreath, Grasp of the Wilds, Lifebloom Spores, Seeds of Genesis
  Chaos  Driajfuk                Chaotic Core (Fire / Frenzy / Quake), Eruption, Chaos Brand, Maelstrom, Cataclysm
  Order  P.F.G. Counter          Equilibrium, Perfect Counter, Edict of Silence, Chains of Law, Verdict of Order
  Death  Viborne the Gilded Reaper  Gilded Harvest, Reaper's Mark, Gilded Sweep, Gilded Coffin, Final Harvest
The whole sigil (4/4) is used to call the Progenitor (a RITUAL s ritual where the bearer stands): P_HP x life, P_DPS x
damage, for P_STAY s; Light / Void, Planetfall, echoes of the guardians at 66%, Collapse of Stars at 33%.  If it fades
the sigil recharges in SIG_CD s.  Beaten: the Spark of Creation (I9G5, one of six powers forever) and +P_STATS to every
attribute of every hero on the human players' side.
The models (E:\\War3\\Model\\Guardian, by Xelos and tianma; the Progenitor by Missing Shadowsong, Zorrot and Lanki) are
all scaled to the same height above the head (TARGET), higher than the biggest golem of the map (the Vault Titan, n002,
RockGolem x 1.7: 320).
Sandbox (testmap.py, page 'Guardians'): inject(auto=False) - no clock; buttons start every part.
Perfect Counter was softened on 12-20 after a game report (see the COUNTER_ numbers).
Untested in game: all of it.
"""
import os
import struct

B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

PACK = os.environ.get('MAPGEN_GUARDIAN_PACK', r'E:\War3\Model\Guardian')
NS = 'war3mapImported' + B1 + 'Guardians' + B1

# kind: (folder, model file, the stand / walk loop fix, archive name, height above the head)
MODELS = {
    1: ('Draconiac Dogmater', 'draconiacdogmater.mdx', True, 'Dogmater.mdx', 400.0),
    2: ('Driajfuk', 'driajfuk.mdx', True, 'Driajfuk.mdx', 400.0),
    3: ('P.F.G. Counter', 'P.F.G.counter.mdx', False, 'PFGCounter.mdx', 400.0),
    4: ('Viborne the Gilded Reaper', 'VibornetheGildedReaper.mdx', False, 'Viborne.mdx', 400.0),
    5: ('One true god(progenitor)', 'Moon_Role_chudanzhe_03.mdx', False, 'Progenitor.mdx', 520.0),
}
FALLBACK_SCALE = {1: 2.48, 2: 3.48, 3: 2.96, 4: 1.35, 5: 1.65}    # overhead attachment 161 / 115 / 135 / 296 / 316
GOLEM_OVERHEAD = 320.0                                            # the Vault Titan (objects.VAULT_GUARDS: RockGolem x 1.7)

HEROES = {1: 'H9G1', 2: 'H9G2', 3: 'H9G3', 4: 'H9G4', 5: 'H9G5'}
SEED, WHELP = 'n9G1', 'n9G2'
RELICS = {1: 'I9G1', 2: 'I9G2', 3: 'I9G3', 4: 'I9G4'}
SPARK = 'I9G5'
SIGILS = {1: 'I9S1', 2: 'I9S2', 3: 'I9S3', 4: 'I9S4'}
SIL, SIL2, SLOW, CLEAVE = 'A9D1', 'A9D2', 'A9D3', 'A9C1'
R_LIFE, R_REGEN, R_DMG, R_CLEAVE, R_ARM, R_USE, R_STATS, R_CLEAVE2 = ('A9R1', 'A9R2', 'A9R3', 'A9R4', 'A9R5', 'A9R6',
                                                                      'A9R7', 'A9R8')
SIG_ABILS = {1: 'A9S1', 2: 'A9S2', 3: 'A9S3', 4: 'A9S4'}
SIG_USE, SPARK_USE = 'A9S5', 'A9P1'
BOONS = ('A9B1', 'A9B2', 'A9B3', 'A9B4', 'A9B5', 'A9B6', 'A9B7', 'A9B8')

NAMES = {1: 'Draconiac Dogmater', 2: 'Driajfuk', 3: 'P.F.G. Counter', 4: 'Viborne the Gilded Reaper',
         5: 'The Progenitor'}
TITLES = {1: 'Guardian of Life', 2: 'Guardian of Chaos', 3: 'Guardian of Order', 4: 'Guardian of Death',
          5: 'the One True God'}
COLORS = {1: '|cff40ff40', 2: '|cffff6020', 3: '|cffffd040', 4: '|cffe0b040', 5: '|cffa0c0ff'}
ICONS = {1: 'BTNGreenDragon', 2: 'BTNInfernal', 3: 'BTNArmorGolem', 4: 'BTNRevenant', 5: 'BTNStarfall'}
SOUNDS = {1: 'AzureDragon', 2: 'Infernal', 3: 'RockGolem', 4: 'Revenant', 5: 'PitLord'}
RELIC_NAMES = {1: 'Verdant Dragonscale', 2: 'Chaos Core', 3: 'Scales of Order', 4: 'Gilded Scythe'}
RELIC_ICONS = {1: 'BTNNatureTouchGrow', 2: 'BTNOrbOfFire', 3: 'BTNArcaniteArmor', 4: 'BTNDeathPact'}
# kind: (attack cooldown, range, move speed)
WEAPON = {1: (1.6, 200, 300), 2: (1.5, 200, 310), 3: (1.8, 200, 290), 4: (1.7, 220, 300), 5: (1.5, 600, 320)}
INFO = {
    1: 'Thornbreath (a cone that roots) - Grasp of the Wilds (pulls the farthest hero) - Lifebloom Spores (drains '
       'those near it) - Undying Dogma (heals while heroes leave it alone) - at half life: Seeds of Genesis, break '
       'them before they bloom!',
    2: 'Chaotic Core (Fire: splash / Frenzy: fast attacks / Quake: slowing hits, a new one every 8 s) - Eruption - '
       'Chaos Brand (two foes explode after 4 s) - Maelstrom (pulls, then slams) - at half life: Cataclysm, then it '
       'rages.',
    3: 'Equilibrium (no hit takes more than 5% of its life) - Perfect Counter (2.5 s: it takes half damage and sends '
       'each blow back - armor and spell resistance count - and stuns once) - Edict of Silence - Chains of Law - '
       'from half life: Verdict of Order, leave the golden circle!',
    4: "Gilded Harvest (cleave; your fallen rise for it) - Reaper's Mark (reaps the weakest hero) - Gilded Sweep - "
       'Gilded Coffin (seals a second hero away) - at half life: Final Harvest.',
    5: 'Light (heroes miss 30%, it heals) / Void (burns mana, Void Bolts), switching every 15 s - Planetfall - from '
       '66%: echoes of the four guardians - from 33%: Collapse of Stars.',
}

# ---- the event
FIRST, HERALD, REST, RETRY = 600.0, 60.0, 300.0, 10.0
CALM_R, CALM_MAX, WARN = 900.0, 20.0, 5.0
G_STAY, P_STAY, RITUAL, SIG_CD = 60.0, 120.0, 10.0, 300.0
SPAWN_D = 350.0
G_HP, G_DPS, G_ARM = 3.0, 3.0, 5
P_HP, P_DPS, P_ARM = 8.0, 4.0, 10
MIN_HP = 2000.0
NONHERO, CAP, CAP_ORDER = 0.5, 0.15, 0.05
GOLD, SIG_STAT, P_STATS = 1000, 5, 10
CD1, CD2, CD3 = 4.0, 7.0, 10.0
# ---- Life
DOGMA_WAIT, DOGMA_REGEN = 3.0, 0.015
THORN_R, THORN_HALF, THORN_PCT, THORN_CD, THORN_WIND, ROOT_HERO, ROOT_UNIT = 600.0, 35.0, 0.08, 9.0, 0.8, 1.0, 2.0
GRASP_RANGE, GRASP_PCT, GRASP_CD, GRASP_WIND, GRASP_HOLD = 1200.0, 0.04, 14.0, 0.6, 1.5
SPORE_R, SPORE_PCT = 400.0, 0.005
SEED_N, SEED_D, SEED_HP, SEED_TIME, SEED_HEAL = 4, 300.0, 0.06, 10.0, 0.10
WHELP_N, WHELP_HP, WHELP_DMG = 2, 0.04, 0.12
# ---- Chaos
CORE_EVERY, FIRE_R, FIRE_PCT, FRENZY, QUAKE_SLOW, QUAKE_TIME = 8.0, 250.0, 0.30, 1.5, 0.40, 2.0
ERUPT_N, ERUPT_RANGE, ERUPT_DELAY, ERUPT_R, ERUPT_PCT, ERUPT_CD, ERUPT_WIND = 5, 900.0, 1.2, 200.0, 0.12, 11.0, 0.5
BRAND_RANGE, BRAND_DELAY, BRAND_R, BRAND_PCT, BRAND_CD, BRAND_WIND = 900.0, 4.0, 300.0, 0.15, 12.0, 0.8
MAEL_R, MAEL_TIME, MAEL_CD, PULL_STEP, SLAM_R, SLAM_PCT = 700.0, 2.0, 13.0, 25.0, 300.0, 0.10
CATA_RANGE, CATA_DELAY, CATA_R, CATA_PCT, ENRAGE = 900.0, 1.0, 200.0, 0.10, 1.3
# ---- Order
# Perfect Counter (12-20, after a game report: x2 pure damage, up to 20% of life a hit, killed heroes that kept
# hitting): COUNTER_TAKE of each hit still lands; the blow goes back x COUNTER_MUL, at most COUNTER_CAP of the
# attacker's life before armor / resistance, as a physical blow for attacks and magic for spells (GV_Reflect)
COUNTER_R, COUNTER_TIME, COUNTER_CD, COUNTER_MUL, COUNTER_CAP, COUNTER_STUN = 600.0, 2.5, 16.0, 1.0, 0.06, 1.0
COUNTER_TAKE = 0.5
EDICT_R, EDICT_TIME, EDICT_PCT, EDICT_CD, EDICT_WIND = 600.0, 3.0, 0.06, 15.0, 1.0
CHAIN_RANGE, CHAIN_TIME, CHAIN_LEASH, CHAIN_CD, CHAIN_WIND = 900.0, 6.0, 500.0, 14.0, 0.6
VERDICT_TIME, VERDICT_R, VERDICT_PCT, VERDICT_STUN, VERDICT_CD, VERDICT_TAKE = 5.0, 700.0, 0.35, 2.0, 25.0, 1.5
# ---- Death
HARVEST_R, RAISE_LIFE, RAISE_MAX = 800.0, 20.0, 12
REAP_RANGE, REAP_DELAY, REAP_MISS, REAP_MAX, REAP_CD, REAP_WIND = 1000.0, 3.0, 0.30, 0.10, 12.0, 0.8
SWEEP_R, SWEEP_PCT, SWEEP_HEAL, SWEEP_CD, SWEEP_WIND = 400.0, 0.10, 0.05, 8.0, 0.6
COFFIN_RANGE, COFFIN_TIME, COFFIN_CD, COFFIN_WIND = 900.0, 4.0, 16.0, 0.6
FH_TIME, FH_R, FH_PCT = 8.0, 900.0, 0.015
# ---- the Progenitor
SWITCH, MISS, LIGHT_HEAL, VOID_BURN = 15.0, 30, 0.01, 0.10
VOID_EVERY, VOID_RANGE, VOID_PCT, VOID_SIL = 5.0, 900.0, 0.08, 2.0
PLANET_EVERY, PLANET_FIRST, PLANET_N, PLANET_RANGE, PLANET_DELAY, PLANET_R, PLANET_PCT = (10.0, 6.0, 3, 1000.0, 1.5,
                                                                                          250.0, 0.30)
ECHO_CD, ECHO_VERDICT = 12.0, 3.0
COLLAPSE_R, COLLAPSE_TIME, COLLAPSE_CD = 1000.0, 2.0, 30.0
# ---- the relics and the Spark
SCALE_LIFE, SCALE_REGEN, SCALE_CD = 1200, 20, 240.0
CORE_ATK, CORE_CLEAVE, CORE_CHANCE, CORE_DELAY, CORE_R, CORE_DMG, CORE_DMG_LV = 60, 0.25, 15, 0.8, 200.0, 100.0, 10.0
SCALES_ARM, SCALES_REFLECT, STANCE, STANCE_CD = 12, 0.25, 3.0, 45.0
SCYTHE_STATS, SCYTHE_CLEAVE, THRALL_LIFE, THRALL_MAX = 25, 0.35, 30.0, 4
B_LIGHT_R, B_LIGHT, B_VOID, B_LIFE_DELAY, B_LIFE_CD, B_STEAL, B_ARMOR, B_CRIT, B_CRIT_X = (600.0, 0.015, 1.3, 5.0,
                                                                                          120.0, 0.25, 30, 20.0, 3.0)

# the sequences played by index (SetUnitAnimationByIndex), by name; indices are counted after slim.py has dropped
# the sequences it drops (the Progenitor's two portrait sequences)
ANIMS = {
    'A1_CAST': (1, 'attack 01'),
    'A2_HIT': (2, 'spell hit'), 'A2_A4': (2, 'attack 04'), 'A2_RELAX': (2, 'spell relax'), 'A2_A1': (2, 'attack 01'),
    'A3_A1': (3, 'attack 01'), 'A3_A2': (3, 'attack 02'), 'A3_A3': (3, 'attack 03'), 'A3_SPELL': (3, 'spell'),
    'A4_ATK': (4, 'attack'), 'A4_BIRTH': (4, 'birth'), 'A4_SPELL': (4, 'spell'),
    'A5_SPELL': (5, 'spell'), 'A5_SLAM': (5, 'spell slam'), 'A5_GONE': (5, 'dissipate'),
}


def _r(x):
    s = ('%.4f' % x).rstrip('0')
    return s + '0' if s.endswith('.') else s


def _chunks(d):
    p = 4
    while p + 8 <= len(d):
        n = struct.unpack_from('<I', d, p + 4)[0]
        yield d[p:p + 4], p + 8, n
        p += 8 + n


def _version(d):
    for tag, b, n in _chunks(d):
        if tag == b'VERS':
            return struct.unpack_from('<I', d, b)[0]
    return None


def _loop(data, names):
    """MDX 800: the sequences named exactly as in names (case aside) loop (flags 0)"""
    b = bytearray(data)
    for tag, body, size in _chunks(data):
        if tag == b'SEQS':
            for i in range(size // 132):
                q = body + i * 132
                if bytes(b[q:q + 80]).split(bytes(1))[0].decode('latin1').lower() in names:
                    struct.pack_into('<I', b, q + 92, 0)
    return bytes(b)


def _seqs(data):
    """[(name, seconds)] in the order the map plays them: slim.slim_mdx drops DROP_SEQS (unless no stand is left)"""
    import slim
    seqs = []
    for tag, body, size in _chunks(data):
        if tag == b'SEQS':
            for i in range(size // 132):
                q = body + i * 132
                name = data[q:q + 80].split(bytes(1))[0].decode('latin1').lower()
                t0, t1 = struct.unpack_from('<II', data, q + 80)
                seqs.append((name, (t1 - t0) / 1000.0))
    left = [s for s in seqs if not any(s[0].startswith(w) for w in slim.DROP_SEQS)]
    if not any(n.startswith('stand') for n, _ in left):
        left = seqs
    return left


def _overhead(data):
    """the z of the model's Overhead attachment (its pivot), None without one"""
    atch, piv = [], []
    for tag, body, size in _chunks(data):
        if tag == b'ATCH':
            p = body
            while p < body + size:
                inc = struct.unpack_from('<I', data, p)[0]
                name = data[p + 8:p + 88].split(bytes(1))[0].decode('latin1').lower()
                atch.append((name, struct.unpack_from('<i', data, p + 88)[0]))
                p += inc
        elif tag == b'PIVT':
            piv = [struct.unpack_from('<3f', data, body + 12 * i) for i in range(size // 12)]
    for name, oid in atch:
        if name.startswith('overhead') and 0 <= oid < len(piv) and piv[oid][2] > 20.0:
            return piv[oid][2]
    return None


def load():
    """{'files': {archive path: bytes}, 'info': {kind: {'scale', 'seqs'}}}; None when a model is missing"""
    import heroes12
    files, info = {}, {}
    for k, (folder, mdx, fix, arc, target) in MODELS.items():
        d = os.path.join(PACK, folder)
        src = os.path.join(d, mdx)
        if not os.path.isfile(src):
            return None
        with open(src, 'rb') as fh:
            data = fh.read()
        if data[:4] != b'MDLX' or _version(data) != 800:
            return None
        if fix:
            data = _loop(data, ('stand', 'walk'))
        data, tex = heroes12.retex(data, d, NS)
        if not tex or not all(heroes12._is_blp1(p) for p in tex.values()):
            return None
        files[NS + arc] = data
        for a, p in tex.items():
            with open(p, 'rb') as fh:
                files[a] = heroes12.blp_mips(fh.read())
        oh = _overhead(data)
        scale = round(target / oh, 2) if oh else FALLBACK_SCALE[k]
        assert (oh or target / scale) * scale > GOLEM_OVERHEAD, (k, oh, scale)
        info[k] = {'scale': scale, 'seqs': _seqs(data)}
    for key, (k, name) in ANIMS.items():
        assert name in [n for n, _ in info[k]['seqs']], (key, name)
    return {'files': files, 'info': info}


def files(gv):
    return dict(gv['files'])


def _anim(gv, key):
    k, name = ANIMS[key]
    seqs = gv['info'][k]['seqs']
    i = [n for n, _ in seqs].index(name)
    return i, seqs[i][1]


# ------------------------------------------------------------------------------------------------ object data
def _tip(title, body):
    return {'aart': None, 'atp1': title, 'aub1': body}


NEW_ABILITIES = [
    (SIL, 'ANsi', 'Guardian: Edict of Silence', 1, {'aare': EDICT_R, 'adur': EDICT_TIME, 'ahdu': EDICT_TIME,
                                                    'amcs': 0, 'acdn': 0.0, 'aran': 99999.0}),
    (SIL2, 'ANsi', 'Guardian: Void Bolt silence', 1, {'aare': 200.0, 'adur': VOID_SIL, 'ahdu': VOID_SIL, 'amcs': 0,
                                                      'acdn': 0.0, 'aran': 99999.0}),
    (SLOW, 'Aslo', 'Guardian: Quake slow', 1, {'Slo1': QUAKE_SLOW, 'Slo2': 0.25, 'adur': QUAKE_TIME,
                                               'ahdu': QUAKE_TIME, 'amcs': 0, 'acdn': 0.0, 'aran': 99999.0}),
    (CLEAVE, 'ACce', 'Gilded Harvest (cleave)', 1, {'nca1': 0.6, 'aare': 300.0}),
    (R_LIFE, 'AIlf', 'Verdant Dragonscale (life)', 1, {'Ilif': SCALE_LIFE}),
    (R_REGEN, 'Arel', 'Verdant Dragonscale (regeneration)', 1, {'Ihpr': SCALE_REGEN}),
    (R_DMG, 'AItg', 'Chaos Core (damage)', 1, {'Iatt': CORE_ATK}),
    (R_CLEAVE, 'ACce', 'Chaos Core (cleave)', 1, {'nca1': CORE_CLEAVE, 'aare': 250.0, 'abpx': 0, 'abpy': -11}),
    (R_ARM, 'AId1', 'Scales of Order (armor)', 1, {'Idef': SCALES_ARM}),
    (R_USE, 'AIsp', 'Scales of Order: Perfect Counter', 1, {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01,
                                                            'acdn': STANCE_CD}),
    (R_STATS, 'AIa1', 'Gilded Scythe (attributes)', 1, {'Istr': SCYTHE_STATS, 'Iagi': SCYTHE_STATS,
                                                        'Iint': SCYTHE_STATS}),
    (R_CLEAVE2, 'ACce', 'Gilded Scythe (cleave)', 1, {'nca1': SCYTHE_CLEAVE, 'aare': 250.0, 'abpx': 0, 'abpy': -11}),
] + [(SIG_ABILS[k], 'AIa1', 'Sigil of Origin (%d/4)' % k, 1, {'Istr': SIG_STAT * k, 'Iagi': SIG_STAT * k,
                                                              'Iint': SIG_STAT * k}) for k in (1, 2, 3, 4)] + [
    (SIG_USE, 'AIsp', 'Sigil of Origin: call the Progenitor', 1, {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01,
                                                                  'acdn': 10.0}),
    (SPARK_USE, 'AIsp', 'Spark of Creation', 1, {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': 1.0}),
    (BOONS[0], 'ACev', 'Light of Creation', 1, {
        'Eev1': 0.0, 'aart': P + 'BTNDivineIntervention.blp', 'abpx': 2, 'abpy': 1,
        'atp1': 'Light of Creation',
        'aub1': 'Allies within %d of this hero heal %s%% of their maximum life every second.'
                % (B_LIGHT_R, _r(B_LIGHT * 100))}),
    (BOONS[1], 'ACev', 'Void of Creation', 1, {
        'Eev1': 0.0, 'aart': P + 'BTNOrbOfDarkness.blp', 'abpx': 2, 'abpy': 1,
        'atp1': 'Void of Creation',
        'aub1': "This hero's spells and other damage that is not an attack deal %d%% more." % round((B_VOID - 1) * 100)}),
    (BOONS[2], 'AOre', 'Life of Creation', 1, {
        'Ore1': B_LIFE_DELAY, 'acdn': B_LIFE_CD, 'aart': P + 'BTNReincarnation.blp', 'abpx': 2, 'abpy': 1,
        'atp1': 'Life of Creation',
        'aub1': 'When this hero dies it rises again %d seconds later with full life and mana. %d seconds cooldown.'
                % (B_LIFE_DELAY, B_LIFE_CD)}),
    (BOONS[3], 'ACev', 'Death of Creation', 1, {
        'Eev1': 0.0, 'aart': P + 'BTNVampiricAura.blp', 'abpx': 2, 'abpy': 1,
        'atp1': 'Death of Creation',
        'aub1': "This hero's attacks steal %d%% of their damage as life." % round(B_STEAL * 100)}),
    (BOONS[4], 'SCva', 'Death of Creation (life steal)', 1, {'Ivam': B_STEAL, 'abpx': 0, 'abpy': -11}),
    (BOONS[5], 'ACev', 'Order of Creation', 1, {
        'Eev1': 0.0, 'aart': P + 'BTNDevotion.blp', 'abpx': 2, 'abpy': 1,
        'atp1': 'Order of Creation', 'aub1': 'This hero has %d more armor.' % B_ARMOR}),
    (BOONS[6], 'AId1', 'Order of Creation (armor)', 1, {'Idef': B_ARMOR}),
    (BOONS[7], 'ACct', 'Chaos of Creation', 1, {
        'Ocr1': B_CRIT, 'Ocr2': B_CRIT_X, 'Ocr3': 0.0, 'Ocr4': 0.0,
        'aart': P + 'BTNCriticalStrike.blp', 'abpx': 2, 'abpy': 1,
        'atp1': 'Chaos of Creation',
        'aub1': "%d%% of this hero's attacks deal %d times their damage." % (B_CRIT, B_CRIT_X)}),
]


def w3a_entries():
    from lichking import ability_entries
    return ability_entries([], NEW_ABILITIES)


def units(gv):
    out = []
    for k in (1, 2, 3, 4, 5):
        cd, rng, ms = WEAPON[k]
        arc = MODELS[k][3]
        mdl = NS + arc[:-4] + '.mdl'
        icon = P + ICONS[k] + '.blp'
        blurb = '%s, %s. %s' % (NAMES[k], TITLES[k], INFO[k])
        mods = [
            ('unam', 3, TITLES[k][0].upper() + TITLES[k][1:]), ('upro', 3, NAMES[k]), ('utip', 3, NAMES[k]),
            ('ides', 3, blurb), ('utub', 3, blurb), ('uico', 3, icon), ('ussi', 3, icon),
            ('umdl', 3, mdl), ('usca', 1, gv['info'][k]['scale']), ('ussc', 1, 4.0 if k == 5 else 3.5),
            ('usnd', 3, SOUNDS[k]), ('uabi', 3, CLEAVE if k == 4 else ''), ('uhab', 3, ''), ('upgr', 3, ''),
            ('urac', 3, 'other'), ('ufoo', 0, 0),
            ('uhpm', 0, 2000), ('uhpr', 2, 0.0), ('umpm', 0, 0), ('udef', 0, 0), ('udty', 3, 'hero'),
            ('ustr', 0, 1), ('uagi', 0, 1), ('uint', 0, 1), ('ustp', 2, 0.0), ('uagp', 2, 0.0), ('uinp', 2, 0.0),
            ('upra', 3, 'STR'),
            ('ua1b', 0, 20), ('ua1d', 0, 1), ('ua1s', 0, 4), ('ua1c', 2, cd), ('ua1r', 0, rng), ('ua1t', 3, 'hero'),
            ('uacq', 2, 900.0), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
            ('udp1', 2, 0.5), ('ubs1', 2, 0.5),
            ('umvs', 0, ms), ('umvt', 3, 'foot'),
            ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
            ('ushw', 1, 300.0), ('ushh', 1, 300.0), ('ushx', 1, 150.0), ('ushy', 1, 150.0),
        ]
        if k == 5:
            mods += [('ua1w', 3, 'missile'),
                     ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'FaerieDragonMissile', 'FaerieDragonMissile.mdl'))),
                     ('ua1z', 0, 1100), ('ulpz', 2, 150.0), ('uimz', 2, 60.0)]
        else:
            mods += [('ua1w', 3, 'normal')]
        out.append(('Nplh', HEROES[k], mods))
    seed = [
        ('unam', 3, 'Seed of Genesis'), ('utip', 3, 'Seed of Genesis'),
        ('ides', 3, 'A seed of the Draconiac Dogmater. Break it before it blooms: it heals the guardian and hatches '
                    'whelps.'),
        ('uico', 3, P + 'BTNTreeOfLife.blp'), ('umdl', 3, B1.join(('buildings', 'nightelf', 'TreeOfLife',
                                                                  'TreeOfLife.mdl'))),
        ('usca', 1, 0.35), ('ussc', 1, 1.2), ('uabi', 3, ''), ('uhpm', 0, 500), ('uhpr', 2, 0.0), ('udef', 0, 0),
        ('uaen', 0, 0), ('umvs', 0, 0), ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
        ('uclr', 0, 160), ('uclg', 0, 255), ('uclb', 0, 160)]
    whelp = [
        ('unam', 3, 'Verdant Whelp'), ('utip', 3, 'Verdant Whelp'),
        ('ides', 3, 'Hatched from a Seed of Genesis.'), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0),
        ('uclr', 0, 150), ('uclg', 0, 255), ('uclb', 0, 150),
        ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1)]
    return out + [('ohwd', SEED, seed), ('ngrw', WHELP, whelp)]


def w3t_entries():
    def item(iid, name, color, body, flavor, abils, icon, use=None, cls='Artifact'):
        mods = [
            ('unam', 3, '%s%s|r' % (color, name)), ('utip', 3, '%s%s|r' % (color, name)),
            ('utub', 3, body + '|n%s%s|r' % (color, flavor)), ('ides', 3, body),
            ('iabi', 3, ','.join(abils)), ('iico', 3, P + icon + '.blp'),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, cls),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0), ('iper', 0, 0)]
        mods += [('iusa', 0, 1), ('icid', 3, use)] if use else [('iusa', 0, 0)]
        return ('ofro', iid, mods)
    out = [
        item(RELICS[1], RELIC_NAMES[1], COLORS[1],
             '+%d hit points|n+%d hit point regeneration|nOnce every %d seconds a killing blow leaves the bearer at '
             'half life instead.' % (SCALE_LIFE, SCALE_REGEN, SCALE_CD),
             'A scale of the Draconiac Dogmater, still green with life.', (R_LIFE, R_REGEN), RELIC_ICONS[1]),
        item(RELICS[2], RELIC_NAMES[2], COLORS[2],
             '+%d damage|nCleave: %d%% of the attack to enemies within 250|n%d%% of attacks raise an eruption under '
             'the target: %d + %d per hero level damage within %d.'
             % (CORE_ATK, round(CORE_CLEAVE * 100), CORE_CHANCE, CORE_DMG, CORE_DMG_LV, CORE_R),
             'The burning heart of Driajfuk. It never stops changing.', (R_DMG, R_CLEAVE), RELIC_ICONS[2]),
        item(RELICS[3], RELIC_NAMES[3], COLORS[3],
             '+%d armor|nReturns %d%% of attack damage to the attacker.|nUse: Perfect Counter - for %d seconds the '
             'bearer takes no damage and returns all of it. %d seconds cooldown.'
             % (SCALES_ARM, round(SCALES_REFLECT * 100), STANCE, STANCE_CD),
             'The balance of P.F.G. Counter. Every blow is weighed.', (R_ARM, R_USE), RELIC_ICONS[3], use=R_USE),
        item(RELICS[4], RELIC_NAMES[4], COLORS[4],
             '+%d strength, agility and intelligence|nCleave: %d%% within 250|nEnemies the bearer kills rise as '
             'gilded thralls for %d seconds (%d at a time).'
             % (SCYTHE_STATS, round(SCYTHE_CLEAVE * 100), THRALL_LIFE, THRALL_MAX),
             "Viborne's own scythe. The harvest goes on.", (R_STATS, R_CLEAVE2), RELIC_ICONS[4]),
        item(SPARK, 'Spark of Creation', COLORS[5],
             'Use: choose one power of creation for this hero, forever - Light (allies within %d heal %s%% of their '
             'life a second), Void (+%d%% spell damage), Life (rises again after death, %d s cooldown), Death (%d%% '
             'life steal), Order (+%d armor) or Chaos (%d%% chance to deal %dx damage).'
             % (B_LIGHT_R, _r(B_LIGHT * 100), round((B_VOID - 1) * 100), B_LIFE_CD, round(B_STEAL * 100), B_ARMOR,
                B_CRIT, B_CRIT_X),
             'What is left of the Progenitor: the first light of the world.', (SPARK_USE,), 'BTNStarWand',
             use=SPARK_USE),
    ]
    for k in (1, 2, 3, 4):
        body = '+%d strength, agility and intelligence|nA shard for every guardian that falls.' % (SIG_STAT * k)
        if k < 4:
            body += '|nBeat the other guardians to make it whole.'
            abils, use = (SIG_ABILS[k],), None
        else:
            body += ('|nUse: call the Progenitor - a %d second ritual where the bearer stands. If the Progenitor '
                     'fades unbeaten, the sigil can call it again %d seconds later.' % (RITUAL, SIG_CD))
            abils, use = (SIG_ABILS[k], SIG_USE), SIG_USE
        out.append(item(SIGILS[k], 'Sigil of Origin (%d/4)' % k, '|cffa0c0ff', body,
                        'The guardians kept it apart, piece by piece.', abils, 'BTNGlyph', use=use, cls='Permanent'))
    return out


GLOBALS = '''    // ---- the Guardians event (guardians.py)
    hashtable GV_HT = null
    player GV_P = null
    boolean GV_Auto = true
    integer GV_State = 0
    real GV_Clock = 0.0
    real GV_Time = 0.0
    integer GV_Sub = 0
    integer GV_Kind = 0
    integer GV_Last = 0
    boolean array GV_Down
    integer GV_DownN = 0
    string array GV_Name
    string array GV_Title
    string array GV_Col
    string array GV_Info
    string array GV_RelicName
    unit GV_Boss = null
    unit GV_Old = null
    real GV_OldT = 0.0
    unit GV_Mark = null
    unit GV_Target = null
    unit GV_Pick = null
    unit GV_U = null
    unit GV_Killer = null
    boolean GV_Killed = false
    boolean GV_Busy = false
    integer GV_Lv = 1
    timer GV_T = null
    timer GV_DT = null
    timerdialog GV_TD = null
    real array GV_Cd
    integer GV_Cast = 0
    real GV_CastT = 0.0
    integer GV_CastSub = 0
    integer GV_CastAnim = 0
    real GV_AnimT = 0.0
    real GV_AnimLen = 0.0
    real GV_CastX = 0.0
    real GV_CastY = 0.0
    unit GV_CastU = null
    effect GV_CastFx = null
    effect GV_RingFx = null
    effect GV_WarnFx = null
    boolean GV_Half = false
    real GV_HitT = 0.0
    integer GV_Mode = 0
    real GV_ModeT = 0.0
    real GV_Mult = 1.0
    real GV_BaseCd = 1.5
    boolean GV_Counter = false
    boolean GV_Verdict = false
    integer GV_Stage = 0
    integer GV_Echo = 0
    real GV_VoidT = 0.0
    real GV_PlanetT = 0.0
    real GV_OrderT = 0.0
    real GV_RX = 0.0
    real GV_RY = 0.0
    effect array GV_RuneFx
    real GV_SigCd = 0.0
    boolean GV_AnyRelic = false
    item GV_FoundItem = null
    integer GV_Count = 0
    integer GV_MN = 0
    real array GV_MX
    real array GV_MY
    real array GV_MT
    real array GV_MR
    real array GV_MP
    integer array GV_MK
    effect array GV_MF
    unit array GV_MS
    real array GV_MD
    integer GV_HN = 0
    unit array GV_HU
    real array GV_HoldT
    integer array GV_HK
    effect array GV_HF
    lightning array GV_HL
    boolean array GV_HInv
    group GV_G = null
    group GV_G2 = null
    group GV_GD = null
    group GV_Adds = null
    group GV_Seeds = null
    group GV_CounterG = null
    group GV_LightG = null
    dialog GV_Dlg = null
    button array GV_DlgB
    unit GV_DlgU = null
    player GV_TestP = null
    integer GV_TestKind = 0
'''

JASS = r'''//===========================================================================
// The Guardians event (guardians.py): from minute 10 a guardian comes for the strongest hero of a human player, one
// at a time, every 5 minutes; four relics, the Sigil of Origin and the Progenitor.
//===========================================================================
function GV_Human takes player p returns boolean
    return GetPlayerController(p) == MAP_CONTROL_USER and GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING
endfunction

// a player on the human players' side: a human player, or allied both ways with one
function GV_Side takes player p returns boolean
    local integer j = 0
    if GetPlayerId(p) >= bj_MAX_PLAYERS then
        return false
    endif
    if GV_Human(p) then
        return true
    endif
    loop
        exitwhen j >= bj_MAX_PLAYERS
        if GV_Human(Player(j)) and IsPlayerAlly(p, Player(j)) and IsPlayerAlly(Player(j), p) then
            return true
        endif
        set j = j + 1
    endloop
    return false
endfunction

function GV_Alive takes unit u returns boolean
    return u != null and GetUnitTypeId(u) != 0 and not IsUnitType(u, UNIT_TYPE_DEAD)
endfunction

function GV_IsBoss takes integer id returns boolean
    return id == '@H1@' or id == '@H2@' or id == '@H3@' or id == '@H4@' or id == '@H5@'
endfunction

// a unit the guardians' skills hurt: alive, of a player the guardians fight, not a building
function GV_Foe takes unit u returns boolean
    if not GV_Alive(u) or IsUnitType(u, UNIT_TYPE_STRUCTURE) or GetUnitAbilityLevel(u, 'Aloc') > 0 then
        return false
    endif
    return GetPlayerId(GetOwningPlayer(u)) < bj_MAX_PLAYERS and IsUnitEnemy(u, GV_P)
endfunction

// a foe the guardian can choose: seen, not invulnerable
function GV_Seen takes unit u returns boolean
    return GV_Foe(u) and not IsUnitHidden(u) and IsUnitVisible(u, GV_P) and not BlzIsUnitInvulnerable(u)
endfunction

function GV_HeroFoe takes unit u returns boolean
    return GV_Seen(u) and IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u)
endfunction

function GV_Ours takes integer id returns boolean
    if id == '@R1@' or id == '@R2@' or id == '@R3@' or id == '@R4@' or id == '@SPARK@' then
        return true
    endif
    return id == '@S1@' or id == '@S2@' or id == '@S3@' or id == '@S4@'
endfunction

function GV_Relic takes integer k returns integer
    if k == 1 then
        return '@R1@'
    elseif k == 2 then
        return '@R2@'
    elseif k == 3 then
        return '@R3@'
    endif
    return '@R4@'
endfunction

function GV_SigilId takes integer k returns integer
    if k <= 1 then
        return '@S1@'
    elseif k == 2 then
        return '@S2@'
    elseif k == 3 then
        return '@S3@'
    endif
    return '@S4@'
endfunction

function GV_SigilLevel takes integer id returns integer
    if id == '@S1@' then
        return 1
    elseif id == '@S2@' then
        return 2
    elseif id == '@S3@' then
        return 3
    elseif id == '@S4@' then
        return 4
    endif
    return 0
endfunction

function GV_Id takes integer k returns integer
    if k == 1 then
        return '@H1@'
    elseif k == 2 then
        return '@H2@'
    elseif k == 3 then
        return '@H3@'
    elseif k == 4 then
        return '@H4@'
    endif
    return '@H5@'
endfunction

function GV_Say takes string s returns nothing
    call DisplayTimedTextToPlayer(GetLocalPlayer(), 0.0, 0.0, 15.0, s)
endfunction

function GV_SayTo takes player p, string s returns nothing
    call DisplayTimedTextToPlayer(p, 0.0, 0.0, 10.0, s)
endfunction

function GV_Fx takes string m, real x, real y returns nothing
    call DestroyEffect(AddSpecialEffect(m, x, y))
endfunction

function GV_FxOn takes string m, unit u, string at returns nothing
    call DestroyEffect(AddSpecialEffectTarget(m, u, at))
endfunction

function GV_Text takes unit u, string s, integer r, integer g, integer b returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.024)
    call SetTextTagPosUnit(t, u, 250.0)
    call SetTextTagColor(t, r, g, b, 255)
    call SetTextTagVelocity(t, 0.0, 0.035)
    call SetTextTagVisibility(t, true)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 2.5)
    call SetTextTagFadepoint(t, 1.6)
    set t = null
endfunction

function GV_Hurt takes unit src, unit t, real amount returns nothing
    if src != null and amount > 0.0 and GV_Alive(t) then
        call UnitDamageTarget(src, t, amount, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
    endif
endfunction

function GV_HurtPct takes unit t, real pct returns nothing
    call GV_Hurt(GV_Boss, t, GetUnitState(t, UNIT_STATE_MAX_LIFE) * pct)
endfunction

// Perfect Counter: the blow goes back the way it came - an attack as a physical blow (the attacker's armor counts),
// anything else as magic (spell resistance counts, spell immunity stops it); never pure damage
function GV_Reflect takes unit src, unit t, real amount, boolean atk returns nothing
    if src != null and amount > 0.0 and GV_Alive(t) then
        if atk then
            call UnitDamageTarget(src, t, amount, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        else
            call UnitDamageTarget(src, t, amount, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endif
endfunction

//---------------------------------------------------------------------------
// holds: 1 root, 2 chain (kept within @CHAIN_LEASH@ of the guardian), 3 grasp (dragged to it), 4 coffin, 5 stun
//---------------------------------------------------------------------------
function GV_HoldFind takes unit u, integer k returns integer
    local integer i = 0
    loop
        exitwhen i >= GV_HN
        if GV_HU[i] == u and GV_HK[i] == k then
            return i
        endif
        set i = i + 1
    endloop
    return -1
endfunction

function GV_HoldEnd takes integer i returns nothing
    local unit u = GV_HU[i]
    local integer k = GV_HK[i]
    local integer n = GV_HN - 1
    if GetUnitTypeId(u) != 0 then
        if k == 1 then
            call SetUnitPropWindow(u, GetUnitDefaultPropWindow(u) * bj_DEGTORAD)
        elseif k == 4 or k == 5 then
            call BlzPauseUnitEx(u, false)
            if GV_HInv[i] then
                call SetUnitInvulnerable(u, false)
            endif
        endif
    endif
    if GV_HF[i] != null then
        call DestroyEffect(GV_HF[i])
    endif
    if GV_HL[i] != null then
        call DestroyLightning(GV_HL[i])
    endif
    set GV_HU[i] = GV_HU[n]
    set GV_HK[i] = GV_HK[n]
    set GV_HoldT[i] = GV_HoldT[n]
    set GV_HF[i] = GV_HF[n]
    set GV_HL[i] = GV_HL[n]
    set GV_HInv[i] = GV_HInv[n]
    set GV_HU[n] = null
    set GV_HF[n] = null
    set GV_HL[n] = null
    set GV_HN = n
    set u = null
endfunction

function GV_Hold takes unit u, real dur, integer k returns nothing
    local integer i
    if not GV_Alive(u) then
        return
    endif
    set i = GV_HoldFind(u, k)
    if i >= 0 then
        if GV_HoldT[i] < dur then
            set GV_HoldT[i] = dur
        endif
        return
    endif
    if GV_HN >= 90 then
        return
    endif
    set i = GV_HN
    set GV_HN = i + 1
    set GV_HU[i] = u
    set GV_HK[i] = k
    set GV_HoldT[i] = dur
    set GV_HF[i] = null
    set GV_HL[i] = null
    set GV_HInv[i] = false
    if k == 1 then
        call SetUnitPropWindow(u, 0.0)
        call IssueImmediateOrder(u, "stop")
        set GV_HF[i] = AddSpecialEffectTarget("@ROOTFX@", u, "origin")
    elseif k == 2 or k == 3 then
        set GV_HL[i] = AddLightningEx("LEAS", true, GetUnitX(GV_Boss), GetUnitY(GV_Boss), 160.0, GetUnitX(u), GetUnitY(u), 60.0)
        set GV_HF[i] = AddSpecialEffectTarget("@CHAINFX@", u, "chest")
    elseif k == 4 then
        call BlzPauseUnitEx(u, true)
        if not BlzIsUnitInvulnerable(u) then
            call SetUnitInvulnerable(u, true)
            set GV_HInv[i] = true
        endif
        set GV_HF[i] = AddSpecialEffectTarget("@COFFINFX@", u, "origin")
    else
        call BlzPauseUnitEx(u, true)
        set GV_HF[i] = AddSpecialEffectTarget("@STUNFX@", u, "overhead")
    endif
endfunction

function GV_HoldTick takes nothing returns nothing
    local integer i = GV_HN - 1
    local unit u
    local real bx
    local real by
    local real dx
    local real dy
    local real d
    loop
        exitwhen i < 0
        if i < GV_HN then
            set u = GV_HU[i]
            set GV_HoldT[i] = GV_HoldT[i] - 0.1
            if not GV_Alive(u) or GV_HoldT[i] <= 0.0 then
                call GV_HoldEnd(i)
            elseif GV_HK[i] == 2 or GV_HK[i] == 3 then
                if not GV_Alive(GV_Boss) then
                    call GV_HoldEnd(i)
                else
                    set bx = GetUnitX(GV_Boss)
                    set by = GetUnitY(GV_Boss)
                    set dx = GetUnitX(u) - bx
                    set dy = GetUnitY(u) - by
                    set d = SquareRoot(dx * dx + dy * dy)
                    if GV_HK[i] == 3 and d <= 200.0 then
                        call GV_HoldEnd(i)
                    else
                        if GV_HK[i] == 3 then
                            set d = (d - 70.0) / d
                            call SetUnitX(u, bx + dx * d)
                            call SetUnitY(u, by + dy * d)
                        elseif d > @CHAIN_LEASH@ then
                            set d = RMaxBJ(@CHAIN_LEASH@, d - 90.0) / d
                            call SetUnitX(u, bx + dx * d)
                            call SetUnitY(u, by + dy * d)
                        endif
                        call MoveLightningEx(GV_HL[i], true, bx, by, 160.0, GetUnitX(u), GetUnitY(u), 60.0)
                    endif
                endif
            endif
        endif
        set i = i - 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------------------
// how strong a hero is
//---------------------------------------------------------------------------
function GV_HeroDmg takes unit u returns real
    local real d = I2R(BlzGetUnitBaseDamage(u, 0)) + I2R(BlzGetUnitDiceNumber(u, 0)) * (I2R(BlzGetUnitDiceSides(u, 0)) + 1.0) * 0.5
    local integer a = GetHeroStr(u, true)
    if GetHeroAgi(u, true) > a then
        set a = GetHeroAgi(u, true)
    endif
    if GetHeroInt(u, true) > a then
        set a = GetHeroInt(u, true)
    endif
    set d = d + I2R(a)
    if d < 10.0 then
        set d = 10.0
    endif
    return d
endfunction

function GV_Cd0 takes unit u returns real
    local real c = BlzGetUnitAttackCooldown(u, 0)
    if c < 0.3 then
        set c = 0.3
    endif
    return c
endfunction

function GV_Power takes unit u returns real
    local real a = BlzGetUnitArmor(u)
    if a < 0.0 then
        set a = 0.0
    endif
    return GetUnitState(u, UNIT_STATE_MAX_LIFE) * (1.0 + 0.06 * a) * GV_HeroDmg(u) / GV_Cd0(u)
endfunction

function GV_OkHero takes unit u returns boolean
    return GV_Alive(u) and IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and not IsUnitHidden(u) and not GV_IsBoss(GetUnitTypeId(u))
endfunction

// the strongest hero of a human player (only == null: of every human player); GV_Lv = the highest level among them
function GV_Strongest takes player only returns unit
    local integer i = 0
    local unit u
    local unit best = null
    local real bv = 0.0
    local real v
    set GV_Lv = 1
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if GV_Human(Player(i)) and (only == null or Player(i) == only) then
            call GroupEnumUnitsOfPlayer(GV_G, Player(i), null)
            loop
                set u = FirstOfGroup(GV_G)
                exitwhen u == null
                call GroupRemoveUnit(GV_G, u)
                if GV_OkHero(u) then
                    set v = GV_Power(u)
                    if best == null or v > bv then
                        set best = u
                        set bv = v
                    endif
                    if GetHeroLevel(u) > GV_Lv then
                        set GV_Lv = GetHeroLevel(u)
                    endif
                endif
            endloop
        endif
        set i = i + 1
    endloop
    if GV_Lv > 20 then
        set GV_Lv = 20
    endif
    set GV_Pick = best
    set best = null
    return GV_Pick
endfunction

// a foe hero within r of the guardian: mode 0 nearest, 1 farthest (beyond 350), 2 lowest life share, 3 strongest,
// 4 random; skip is never chosen
function GV_PickHero takes real r, integer mode, unit skip returns unit
    local real bx = GetUnitX(GV_Boss)
    local real by = GetUnitY(GV_Boss)
    local unit u
    local real v
    local real bv = -1.0
    local real dx
    local real dy
    set GV_Pick = null
    call GroupEnumUnitsInRange(GV_G, bx, by, r, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if u != skip and GV_HeroFoe(u) then
            set dx = GetUnitX(u) - bx
            set dy = GetUnitY(u) - by
            set v = dx * dx + dy * dy
            if mode == 0 then
                set v = 100000000.0 - v
            elseif mode == 1 then
                if v < 122500.0 then
                    set v = -1.0
                endif
            elseif mode == 2 then
                set v = 1.0 - GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
            elseif mode == 3 then
                set v = GV_Power(u)
            else
                set v = GetRandomReal(0.0, 1.0)
            endif
            if v >= 0.0 and v > bv then
                set bv = v
                set GV_Pick = u
            endif
        endif
    endloop
    return GV_Pick
endfunction

// the nearest (rand: a random) seen foe within r of the guardian
function GV_PickUnit takes real r, boolean rand returns unit
    local real bx = GetUnitX(GV_Boss)
    local real by = GetUnitY(GV_Boss)
    local unit u
    local real v
    local real bv = -1.0
    local real dx
    local real dy
    set GV_Pick = null
    call GroupEnumUnitsInRange(GV_G, bx, by, r, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Seen(u) then
            if rand then
                set v = GetRandomReal(0.0, 1.0)
            else
                set dx = GetUnitX(u) - bx
                set dy = GetUnitY(u) - by
                set v = 100000000.0 - dx * dx - dy * dy
            endif
            if v > bv then
                set bv = v
                set GV_Pick = u
            endif
        endif
    endloop
    return GV_Pick
endfunction

// what a skill aimed at one foe goes for: the current target if it is close, else the nearest hero, else the nearest foe
function GV_Near takes real r returns unit
    if GV_Seen(GV_Target) and IsUnitInRange(GV_Target, GV_Boss, r) then
        set GV_Pick = GV_Target
        return GV_Pick
    endif
    if GV_PickHero(r, 0, null) == null then
        call GV_PickUnit(r, false)
    endif
    return GV_Pick
endfunction

//---------------------------------------------------------------------------
// areas and marks (a circle on the ground that bursts after a delay)
//---------------------------------------------------------------------------
// every foe within r of (x, y) loses pct of its max life (stunned for stun s); returns how many heroes were hit
function GV_Area takes real x, real y, real r, real pct, real stun returns integer
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(GV_G, x, y, r, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Foe(u) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                set n = n + 1
            endif
            call GV_HurtPct(u, pct)
            if stun > 0.0 then
                call GV_Hold(u, stun, 5)
            endif
        endif
    endloop
    return n
endfunction

// k: 0 burst, 1 burst + 1 s stun, 3 Chaos Core (flat damage from src), 4 Reaper's Mark (on src), 5 Chaos Brand
// (on src), 6 Planetfall
function GV_AddMark takes real x, real y, real delay, real r, real pct, integer k, unit src, real flat returns nothing
    local integer i = GV_MN
    if i >= 80 then
        return
    endif
    set GV_MN = i + 1
    set GV_MX[i] = x
    set GV_MY[i] = y
    set GV_MT[i] = delay
    set GV_MR[i] = r
    set GV_MP[i] = pct
    set GV_MK[i] = k
    set GV_MS[i] = src
    set GV_MD[i] = flat
    if k == 4 then
        set GV_MF[i] = AddSpecialEffectTarget("@REAPMARKFX@", src, "overhead")
    elseif k == 5 then
        set GV_MF[i] = AddSpecialEffectTarget("@BRANDFX@", src, "chest")
    else
        set GV_MF[i] = AddSpecialEffect("@MARKER@", x, y)
        call BlzSetSpecialEffectScale(GV_MF[i], r / 100.0)
        if k == 6 then
            call BlzSetSpecialEffectColor(GV_MF[i], 140, 180, 255)
        elseif k == 3 then
            call BlzSetSpecialEffectColor(GV_MF[i], 255, 170, 60)
        else
            call BlzSetSpecialEffectColor(GV_MF[i], 255, 90, 40)
        endif
    endif
endfunction

function GV_MarkBlast takes integer i returns nothing
    local integer k = GV_MK[i]
    local unit s = GV_MS[i]
    local real x = GV_MX[i]
    local real y = GV_MY[i]
    local unit u
    local real m
    if k == 4 or k == 5 then
        if not GV_Alive(s) then
            set s = null
            return
        endif
        set x = GetUnitX(s)
        set y = GetUnitY(s)
    endif
    if k == 4 then
        call GV_FxOn("@REAPFX@", s, "origin")
        if GV_Foe(s) then
            set m = GetUnitState(s, UNIT_STATE_MAX_LIFE)
            call GV_Hurt(GV_Boss, s, (m - GetWidgetLife(s)) * @REAP_MISS@ + m * @REAP_MAX@)
        endif
    elseif k == 3 then
        call GV_Fx("@ERUPTFX@", x, y)
        if GV_Alive(s) then
            call GroupEnumUnitsInRange(GV_G, x, y, GV_MR[i], null)
            loop
                set u = FirstOfGroup(GV_G)
                exitwhen u == null
                call GroupRemoveUnit(GV_G, u)
                if GV_Alive(u) and IsUnitEnemy(u, GetOwningPlayer(s)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                    call GV_Hurt(s, u, GV_MD[i])
                endif
            endloop
        endif
    else
        if k == 6 then
            call GV_Fx("@PLANETFX@", x, y)
            call GV_Fx("@PLANETFX2@", x, y)
        elseif k == 1 then
            call GV_Fx("@ERUPTFX@", x, y)
        else
            call GV_Fx("@BLASTFX@", x, y)
        endif
        if k == 1 then
            call GV_Area(x, y, GV_MR[i], GV_MP[i], 1.0)
        else
            call GV_Area(x, y, GV_MR[i], GV_MP[i], 0.0)
        endif
    endif
    set s = null
    set u = null
endfunction

function GV_MarkTick takes nothing returns nothing
    local integer i = GV_MN - 1
    local integer n
    loop
        exitwhen i < 0
        if i < GV_MN then
            set GV_MT[i] = GV_MT[i] - 0.1
            if GV_MK[i] < 0 or GV_MT[i] <= 0.0 then
                if GV_MK[i] >= 0 then
                    call GV_MarkBlast(i)
                endif
                if i < GV_MN then
                    call DestroyEffect(GV_MF[i])
                    set n = GV_MN - 1
                    set GV_MX[i] = GV_MX[n]
                    set GV_MY[i] = GV_MY[n]
                    set GV_MT[i] = GV_MT[n]
                    set GV_MR[i] = GV_MR[n]
                    set GV_MP[i] = GV_MP[n]
                    set GV_MK[i] = GV_MK[n]
                    set GV_MF[i] = GV_MF[n]
                    set GV_MS[i] = GV_MS[n]
                    set GV_MD[i] = GV_MD[n]
                    set GV_MF[n] = null
                    set GV_MS[n] = null
                    set GV_MN = n
                endif
            endif
        endif
        set i = i - 1
    endloop
endfunction

// n marks within range of the guardian: under heroes first, then under other foes, then on open ground
function GV_Spread takes integer n, real range, real delay, real r, real pct, integer k returns nothing
    local real bx = GetUnitX(GV_Boss)
    local real by = GetUnitY(GV_Boss)
    local unit u
    local real a
    local real d
    call GroupClear(GV_G2)
    call GroupEnumUnitsInRange(GV_G, bx, by, range, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Seen(u) then
            if n > 0 and IsUnitType(u, UNIT_TYPE_HERO) then
                call GV_AddMark(GetUnitX(u), GetUnitY(u), delay, r, pct, k, null, 0.0)
                set n = n - 1
            else
                call GroupAddUnit(GV_G2, u)
            endif
        endif
    endloop
    loop
        exitwhen n <= 0
        set u = GroupPickRandomUnit(GV_G2)
        if u != null then
            call GroupRemoveUnit(GV_G2, u)
            call GV_AddMark(GetUnitX(u), GetUnitY(u), delay, r, pct, k, null, 0.0)
        else
            set a = GetRandomReal(0.0, 2.0 * bj_PI)
            set d = GetRandomReal(150.0, range * 0.6)
            call GV_AddMark(bx + d * Cos(a), by + d * Sin(a), delay, r, pct, k, null, 0.0)
        endif
        set n = n - 1
    endloop
    call GroupClear(GV_G2)
    set u = null
endfunction

// one meteor: under a random foe or on open ground near the guardian
function GV_Meteor takes real range, real delay, real r, real pct returns nothing
    local real a = GetRandomReal(0.0, 2.0 * bj_PI)
    local real d = GetRandomReal(100.0, range * 0.7)
    local real x = GetUnitX(GV_Boss) + d * Cos(a)
    local real y = GetUnitY(GV_Boss) + d * Sin(a)
    local unit u
    if GetRandomInt(1, 2) == 1 then
        set u = GV_PickUnit(range, true)
        if u != null then
            set x = GetUnitX(u)
            set y = GetUnitY(u)
        endif
    endif
    call GV_AddMark(x, y, delay, r, pct, 0, null, 0.0)
    set u = null
endfunction

//---------------------------------------------------------------------------
// helpers of the kits
//---------------------------------------------------------------------------
function GV_Dummy takes real x, real y, integer abil returns unit
    set GV_U = CreateUnit(GV_P, '@DUMMY@', x, y, 0.0)
    call UnitAddAbility(GV_U, abil)
    call UnitApplyTimedLife(GV_U, 'BTLF', 3.0)
    return GV_U
endfunction

function GV_Silence takes real x, real y, integer abil returns nothing
    call IssuePointOrder(GV_Dummy(x, y, abil), "silence", x, y)
endfunction

function GV_Slow takes unit t returns nothing
    if GV_Alive(t) and not IsUnitType(t, UNIT_TYPE_STRUCTURE) then
        call IssueTargetOrder(GV_Dummy(GetUnitX(t), GetUnitY(t), '@SLOW@'), "slow", t)
    endif
endfunction

function GV_Speed takes nothing returns nothing
    local real f = GV_Mult
    if GV_Kind == 2 and GV_Mode == 2 then
        set f = f * @FRENZY@
    endif
    if GV_Alive(GV_Boss) then
        call BlzSetUnitAttackCooldown(GV_Boss, GV_BaseCd / f, 0)
    endif
endfunction

function GV_ChaosMode takes nothing returns nothing
    local integer m = GetRandomInt(1, 3)
    if m == GV_Mode then
        set m = ModuloInteger(m, 3) + 1
    endif
    set GV_Mode = m
    set GV_ModeT = @CORE_EVERY@
    call GV_Speed()
    if m == 1 then
        call GV_Text(GV_Boss, "Chaotic Core: Fire", 255, 110, 40)
        call SetUnitVertexColor(GV_Boss, 255, 170, 130, 255)
        call GV_FxOn("@FIREMODEFX@", GV_Boss, "origin")
    elseif m == 2 then
        call GV_Text(GV_Boss, "Chaotic Core: Frenzy", 255, 60, 60)
        call SetUnitVertexColor(GV_Boss, 255, 120, 120, 255)
        call GV_FxOn("@FRENZYFX@", GV_Boss, "overhead")
    else
        call GV_Text(GV_Boss, "Chaotic Core: Quake", 210, 170, 120)
        call SetUnitVertexColor(GV_Boss, 210, 190, 160, 255)
        call GV_FxOn("@QUAKEFX@", GV_Boss, "origin")
    endif
endfunction

function GV_Raisable takes unit d returns boolean
    local integer id = GetUnitTypeId(d)
    if id == 0 or IsUnitType(d, UNIT_TYPE_HERO) or IsUnitType(d, UNIT_TYPE_STRUCTURE) or IsUnitType(d, UNIT_TYPE_SUMMONED) or IsUnitType(d, UNIT_TYPE_MECHANICAL) then
        return false
    endif
    if IsUnitIllusion(d) or GetUnitAbilityLevel(d, 'Aloc') > 0 or id == '@SEED@' or id == '@WHELP@' then
        return false
    endif
    return GetOwningPlayer(d) != GV_P
endfunction

function GV_CountEnum takes nothing returns nothing
    set GV_Count = GV_Count + 1
endfunction

function GV_AddsN takes nothing returns integer
    set GV_Count = 0
    call ForGroup(GV_Adds, function GV_CountEnum)
    return GV_Count
endfunction

// a gilded thrall of d's kind for p, life s
function GV_Raise takes unit d, player p, real life returns unit
    set GV_U = CreateUnit(p, GetUnitTypeId(d), GetUnitX(d), GetUnitY(d), GetUnitFacing(d))
    call SetUnitVertexColor(GV_U, 255, 210, 90, 255)
    call UnitApplyTimedLife(GV_U, 'BTLF', life)
    call GV_Fx("@RISEFX@", GetUnitX(GV_U), GetUnitY(GV_U))
    if p == GV_P then
        call RemoveGuardPosition(GV_U)
        call GroupAddUnit(GV_Adds, GV_U)
    endif
    return GV_U
endfunction

function GV_RaiseCorpses takes nothing returns nothing
    local unit u
    local integer n = GV_AddsN()
    call GroupEnumUnitsInRange(GV_G, GetUnitX(GV_Boss), GetUnitY(GV_Boss), @FH_R@, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if n < @RAISE_MAX@ and IsUnitType(u, UNIT_TYPE_DEAD) and GV_Raisable(u) then
            call GV_Raise(u, GV_P, @RAISE_LIFE@)
            call RemoveUnit(u)
            set n = n + 1
        endif
    endloop
    if n > 0 then
        call GV_Say(GV_Col[4] + GV_Name[4] + "|r raises the fallen: " + I2S(n) + " gilded thralls.")
    endif
endfunction

// every foe within r loses pct of its max life (heal: the guardian gains all of it)
function GV_Drain takes real r, real pct, boolean heal returns nothing
    local unit u
    local real h = 0.0
    call GroupEnumUnitsInRange(GV_G, GetUnitX(GV_Boss), GetUnitY(GV_Boss), r, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Foe(u) then
            set h = h + GetUnitState(u, UNIT_STATE_MAX_LIFE) * pct
            call GV_HurtPct(u, pct)
            if GetRandomInt(1, 4) == 1 then
                call GV_FxOn("@DRAINFX@", u, "chest")
            endif
        endif
    endloop
    if heal and h > 0.0 and GV_Alive(GV_Boss) then
        call SetWidgetLife(GV_Boss, GetWidgetLife(GV_Boss) + h)
    endif
endfunction

// every foe within r is dragged step closer to the guardian
function GV_Pull takes real r, real step returns nothing
    local real bx = GetUnitX(GV_Boss)
    local real by = GetUnitY(GV_Boss)
    local unit u
    local real dx
    local real dy
    local real d
    call GroupEnumUnitsInRange(GV_G, bx, by, r, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Foe(u) and not IsUnitType(u, UNIT_TYPE_FLYING) then
            set dx = GetUnitX(u) - bx
            set dy = GetUnitY(u) - by
            set d = SquareRoot(dx * dx + dy * dy)
            if d > 150.0 then
                set d = (d - step) / d
                call SetUnitX(u, bx + dx * d)
                call SetUnitY(u, by + dy * d)
            endif
        endif
    endloop
endfunction

// Thornbreath: foes in the cone lose pct of their life and are rooted
function GV_Cone takes real x, real y, real ang, real range, real half, real pct returns nothing
    local unit u
    local real dx
    local real dy
    local real a
    call GroupEnumUnitsInRange(GV_G, x, y, range, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Foe(u) then
            set dx = GetUnitX(u) - x
            set dy = GetUnitY(u) - y
            set a = Atan2(dy, dx) - ang
            loop
                exitwhen a <= bj_PI
                set a = a - 2.0 * bj_PI
            endloop
            loop
                exitwhen a >= -bj_PI
                set a = a + 2.0 * bj_PI
            endloop
            if RAbsBJ(a) <= half or dx * dx + dy * dy < 22500.0 then
                call GV_HurtPct(u, pct)
                if IsUnitType(u, UNIT_TYPE_HERO) then
                    call GV_Hold(u, @ROOT_HERO@, 1)
                else
                    call GV_Hold(u, @ROOT_UNIT@, 1)
                endif
            endif
        endif
    endloop
    set a = 100.0
    loop
        exitwhen a > range
        call GV_Fx("@THORNFX@", x + a * Cos(ang), y + a * Sin(ang))
        set a = a + 125.0
    endloop
    set u = null
endfunction

function GV_SeedsLand takes nothing returns nothing
    local integer i = 0
    local real bx = GetUnitX(GV_Boss)
    local real by = GetUnitY(GV_Boss)
    local real a = GetRandomReal(0.0, 2.0 * bj_PI)
    local unit s
    loop
        exitwhen i >= @SEED_N@
        set s = CreateUnit(GV_P, '@SEED@', bx + @SEED_D@ * Cos(a), by + @SEED_D@ * Sin(a), 270.0)
        call BlzSetUnitMaxHP(s, R2I(GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE) * @SEED_HP@))
        call SetWidgetLife(s, GetUnitState(s, UNIT_STATE_MAX_LIFE))
        call GroupAddUnit(GV_Seeds, s)
        call GroupAddUnit(GV_Adds, s)
        call SaveReal(GV_HT, GetHandleId(s), 0, GV_Time + @SEED_TIME@)
        call GV_Fx("@SEEDFX@", GetUnitX(s), GetUnitY(s))
        set a = a + 2.0 * bj_PI / I2R(@SEED_N@)
        set i = i + 1
    endloop
    call GV_Say(GV_Col[1] + GV_Name[1] + "|r plants the Seeds of Genesis: break them before they bloom!")
    set s = null
endfunction

function GV_SeedTick takes nothing returns nothing
    local unit s
    local unit w
    local integer j
    local real mx
    call GroupClear(GV_G2)
    call GroupAddGroup(GV_Seeds, GV_G2)
    loop
        set s = FirstOfGroup(GV_G2)
        exitwhen s == null
        call GroupRemoveUnit(GV_G2, s)
        if not GV_Alive(s) then
            call GroupRemoveUnit(GV_Seeds, s)
        elseif GV_Time >= LoadReal(GV_HT, GetHandleId(s), 0) then
            call GroupRemoveUnit(GV_Seeds, s)
            call GroupRemoveUnit(GV_Adds, s)
            call FlushChildHashtable(GV_HT, GetHandleId(s))
            set mx = GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE)
            call SetWidgetLife(GV_Boss, GetWidgetLife(GV_Boss) + mx * @SEED_HEAL@)
            call GV_Fx("@BLOOMFX@", GetUnitX(s), GetUnitY(s))
            set j = 0
            loop
                exitwhen j >= @WHELP_N@
                set w = CreateUnit(GV_P, '@WHELP@', GetUnitX(s), GetUnitY(s), GetRandomReal(0.0, 360.0))
                call BlzSetUnitMaxHP(w, R2I(mx * @WHELP_HP@))
                call SetWidgetLife(w, GetUnitState(w, UNIT_STATE_MAX_LIFE))
                call BlzSetUnitBaseDamage(w, R2I(I2R(BlzGetUnitBaseDamage(GV_Boss, 0)) * @WHELP_DMG@), 0)
                call RemoveGuardPosition(w)
                call GroupAddUnit(GV_Adds, w)
                set j = j + 1
            endloop
            call RemoveUnit(s)
        endif
    endloop
    set s = null
    set w = null
endfunction

//---------------------------------------------------------------------------
// casting: the guardian stops, plays the sequence (again while the cast lasts) and the skill lands when it ends
//---------------------------------------------------------------------------
function GV_Face takes real x, real y returns nothing
    call SetUnitFacing(GV_Boss, bj_RADTODEG * Atan2(y - GetUnitY(GV_Boss), x - GetUnitX(GV_Boss)))
endfunction

function GV_Begin takes integer c, real len, integer anim, real animLen, string name returns nothing
    set GV_Cast = c
    set GV_CastT = len
    set GV_CastSub = 0
    set GV_CastAnim = anim
    set GV_AnimLen = animLen
    set GV_AnimT = animLen
    call IssueImmediateOrder(GV_Boss, "stop")
    call PauseUnit(GV_Boss, true)
    call SetUnitAnimationByIndex(GV_Boss, anim)
    if name != "" then
        call GV_Text(GV_Boss, name, 255, 220, 120)
    endif
endfunction

function GV_DoThorn takes integer anim, real animLen returns boolean
    local unit t = GV_Near(@THORN_R@)
    if t == null then
        return false
    endif
    set GV_CastX = GetUnitX(t)
    set GV_CastY = GetUnitY(t)
    call GV_Face(GV_CastX, GV_CastY)
    call GV_Begin(11, @THORN_WIND@, anim, animLen, "Thornbreath")
    set t = null
    return true
endfunction

function GV_DoEruption takes integer anim, real animLen returns boolean
    if GV_PickUnit(@ERUPT_RANGE@, false) == null then
        return false
    endif
    call GV_Begin(21, @ERUPT_WIND@, anim, animLen, "Eruption")
    call GV_Spread(@ERUPT_N@, @ERUPT_RANGE@, @ERUPT_DELAY@, @ERUPT_R@, @ERUPT_PCT@, 1)
    return true
endfunction

function GV_DoVerdict takes real len, integer anim, real animLen returns nothing
    call GV_Begin(34, len, anim, animLen, "Verdict of Order")
    set GV_Verdict = true
    if GV_RingFx != null then
        call DestroyEffect(GV_RingFx)
    endif
    set GV_RingFx = AddSpecialEffect("@MARKER@", GetUnitX(GV_Boss), GetUnitY(GV_Boss))
    call BlzSetSpecialEffectScale(GV_RingFx, @VERDICT_R@ / 100.0)
    call BlzSetSpecialEffectColor(GV_RingFx, 255, 215, 80)
    call GV_Say(GV_Col[GV_Kind] + GV_Name[GV_Kind] + "|r weighs you: Verdict of Order in " + I2S(R2I(len)) + " seconds - leave the golden circle or break it!")
endfunction

function GV_DoReaper takes integer anim, real animLen returns boolean
    local unit t = GV_PickHero(@REAP_RANGE@, 2, null)
    if t == null then
        return false
    endif
    call GV_Face(GetUnitX(t), GetUnitY(t))
    call GV_Begin(41, @REAP_WIND@, anim, animLen, "Reaper's Mark")
    call GV_AddMark(0.0, 0.0, @REAP_DELAY@, 0.0, 0.0, 4, t, 0.0)
    set t = null
    return true
endfunction

//---------------------------------------------------------------------------
// the four guardians and the Progenitor: what they do on their own and which skill comes next
//---------------------------------------------------------------------------
function GV_LifePassive takes nothing returns nothing
    local real mx = GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE)
    set GV_HitT = GV_HitT + 0.1
    if GV_HitT >= @DOGMA_WAIT@ then
        call SetWidgetLife(GV_Boss, GetWidgetLife(GV_Boss) + mx * @DOGMA_REGEN@ * 0.1)
    endif
    if ModuloInteger(GV_Sub, 5) == 0 then
        call GV_Drain(@SPORE_R@, @SPORE_PCT@, true)
        if ModuloInteger(GV_Sub, 20) == 0 then
            call GV_Fx("@SPOREFX@", GetUnitX(GV_Boss), GetUnitY(GV_Boss))
        endif
    endif
    call GV_SeedTick()
endfunction

function GV_ChaosPassive takes nothing returns nothing
    set GV_ModeT = GV_ModeT - 0.1
    if GV_ModeT <= 0.0 then
        call GV_ChaosMode()
    endif
endfunction

function GV_ProgPassive takes nothing returns nothing
    local real mx = GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE)
    local real life = GetWidgetLife(GV_Boss) / mx
    local unit t
    set GV_ModeT = GV_ModeT - 0.1
    if GV_ModeT <= 0.0 then
        set GV_ModeT = @SWITCH@
        set GV_Mode = 1 - GV_Mode
        if GV_Mode == 0 then
            call GV_Text(GV_Boss, "Light", 255, 250, 200)
            call SetUnitVertexColor(GV_Boss, 255, 255, 255, 255)
            call GV_FxOn("@LIGHTFX@", GV_Boss, "origin")
        else
            call GV_Text(GV_Boss, "Void", 170, 120, 255)
            call SetUnitVertexColor(GV_Boss, 170, 130, 255, 255)
            call GV_FxOn("@VOIDFX@", GV_Boss, "origin")
            set GV_VoidT = 1.0
        endif
    endif
    if GV_Mode == 0 then
        call SetWidgetLife(GV_Boss, GetWidgetLife(GV_Boss) + mx * @LIGHT_HEAL@ * 0.1)
    else
        set GV_VoidT = GV_VoidT - 0.1
        if GV_VoidT <= 0.0 then
            set GV_VoidT = @VOID_EVERY@
            set t = GV_PickHero(@VOID_RANGE@, 4, null)
            if t != null then
                call GV_FxOn("@VOIDBOLTFX@", t, "origin")
                call GV_HurtPct(t, @VOID_PCT@)
                call GV_Silence(GetUnitX(t), GetUnitY(t), '@SIL2@')
            endif
        endif
    endif
    set GV_PlanetT = GV_PlanetT - 0.1
    if GV_PlanetT <= 0.0 then
        set GV_PlanetT = @PLANET_EVERY@
        call GV_Text(GV_Boss, "Planetfall", 160, 190, 255)
        call GV_Spread(@PLANET_N@, @PLANET_RANGE@, @PLANET_DELAY@, @PLANET_R@, @PLANET_PCT@, 6)
    endif
    if GV_Stage == 0 and life <= 0.66 then
        set GV_Stage = 1
        set GV_Cd[1] = 0.0
        call GV_Say(GV_Col[5] + GV_Name[5] + "|r: Echoes of my guardians, rise again!")
    elseif GV_Stage == 1 and life <= 0.33 then
        set GV_Stage = 2
        set GV_Cd[4] = 0.0
        call GV_Say(GV_Col[5] + GV_Name[5] + "|r: Behold the end of all things. The stars collapse!")
    endif
    set t = null
endfunction

function GV_LifeChoose takes nothing returns nothing
    local unit t
    if not GV_Half and GetWidgetLife(GV_Boss) <= GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE) * 0.5 then
        set GV_Half = true
        call GV_Begin(13, @A1_CAST_T@, @A1_CAST@, @A1_CAST_T@, "Seeds of Genesis")
        return
    endif
    if GV_Cd[1] <= 0.0 then
        if GV_DoThorn(@A1_CAST@, @A1_CAST_T@) then
            set GV_Cd[1] = @THORN_CD@
            return
        endif
    endif
    if GV_Cd[2] <= 0.0 then
        set t = GV_PickHero(@GRASP_RANGE@, 1, null)
        if t != null then
            set GV_Cd[2] = @GRASP_CD@
            set GV_CastU = t
            call GV_Face(GetUnitX(t), GetUnitY(t))
            call GV_Begin(12, @GRASP_WIND@, @A1_CAST@, @A1_CAST_T@, "Grasp of the Wilds")
        endif
    endif
    set t = null
endfunction

function GV_ChaosChoose takes nothing returns nothing
    local unit t
    local unit t2
    if not GV_Half and GetWidgetLife(GV_Boss) <= GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE) * 0.5 then
        set GV_Half = true
        call GV_Begin(24, @A2_RELAX_T@, @A2_RELAX@, @A2_RELAX_T@, "Cataclysm")
        call GV_Say(GV_Col[2] + GV_Name[2] + "|r calls down the Cataclysm!")
        return
    endif
    if GV_Cd[1] <= 0.0 then
        if GV_DoEruption(@A2_HIT@, @A2_HIT_T@) then
            set GV_Cd[1] = @ERUPT_CD@
            return
        endif
    endif
    if GV_Cd[2] <= 0.0 then
        set t = GV_PickHero(@BRAND_RANGE@, 4, null)
        if t == null then
            set t = GV_PickUnit(@BRAND_RANGE@, true)
        endif
        if t != null then
            set GV_Cd[2] = @BRAND_CD@
            set t2 = GV_PickHero(@BRAND_RANGE@, 4, t)
            call GV_Begin(22, @BRAND_WIND@, @A2_A1@, @A2_A1_T@, "Chaos Brand")
            call GV_AddMark(0.0, 0.0, @BRAND_DELAY@, @BRAND_R@, @BRAND_PCT@, 5, t, 0.0)
            if t2 != null then
                call GV_AddMark(0.0, 0.0, @BRAND_DELAY@, @BRAND_R@, @BRAND_PCT@, 5, t2, 0.0)
            endif
            set t = null
            set t2 = null
            return
        endif
    endif
    if GV_Cd[3] <= 0.0 then
        if GV_PickUnit(@MAEL_R@, false) != null then
            set GV_Cd[3] = @MAEL_CD@
            call GV_Begin(23, @MAEL_TIME@, @A2_A4@, @A2_A4_T@, "Maelstrom")
            set GV_CastFx = AddSpecialEffectTarget("@MAELFX@", GV_Boss, "origin")
        endif
    endif
    set t = null
    set t2 = null
endfunction

function GV_OrderChoose takes nothing returns nothing
    local unit t
    if GV_Cd[4] <= 0.0 and (GV_Half or GetWidgetLife(GV_Boss) <= GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE) * 0.5) then
        set GV_Half = true
        set GV_Cd[4] = @VERDICT_CD@
        call GV_DoVerdict(@VERDICT_TIME@, @A3_SPELL@, @A3_SPELL_T@)
        return
    endif
    if GV_Cd[1] <= 0.0 then
        if GV_PickUnit(@COUNTER_R@, false) != null then
            set GV_Cd[1] = @COUNTER_CD@
            call GV_Begin(31, @COUNTER_TIME@, @A3_A3@, @A3_A3_T@, "Perfect Counter")
            set GV_Counter = true
            call GroupClear(GV_CounterG)
            set GV_CastFx = AddSpecialEffectTarget("@COUNTERFX@", GV_Boss, "origin")
            return
        endif
    endif
    if GV_Cd[2] <= 0.0 then
        if GV_PickUnit(@EDICT_R@, false) != null then
            set GV_Cd[2] = @EDICT_CD@
            call GV_Begin(32, @EDICT_WIND@, @A3_A2@, @A3_A2_T@, "Edict of Silence")
            return
        endif
    endif
    if GV_Cd[3] <= 0.0 then
        set t = GV_PickHero(@CHAIN_RANGE@, 3, null)
        if t != null then
            set GV_Cd[3] = @CHAIN_CD@
            set GV_CastU = t
            call GV_Face(GetUnitX(t), GetUnitY(t))
            call GV_Begin(33, @CHAIN_WIND@, @A3_A1@, @A3_A1_T@, "Chains of Law")
        endif
    endif
    set t = null
endfunction

function GV_DeathChoose takes nothing returns nothing
    local unit t
    if not GV_Half and GetWidgetLife(GV_Boss) <= GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE) * 0.5 then
        set GV_Half = true
        call GV_Begin(44, @FH_TIME@, @A4_SPELL@, @A4_SPELL_T@, "Final Harvest")
        set GV_CastFx = AddSpecialEffectTarget("@HARVESTFX@", GV_Boss, "origin")
        call GV_Say(GV_Col[4] + GV_Name[4] + "|r begins the Final Harvest: the dead will rise!")
        return
    endif
    if GV_Cd[1] <= 0.0 then
        if GV_DoReaper(@A4_SPELL@, @A4_SPELL_T@) then
            set GV_Cd[1] = @REAP_CD@
            return
        endif
    endif
    if GV_Cd[2] <= 0.0 then
        if GV_PickUnit(@SWEEP_R@, false) != null then
            set GV_Cd[2] = @SWEEP_CD@
            call GV_Begin(42, @SWEEP_WIND@, @A4_ATK@, @A4_ATK_T@, "Gilded Sweep")
            return
        endif
    endif
    if GV_Cd[3] <= 0.0 then
        set t = GV_PickHero(@COFFIN_RANGE@, 3, GV_Target)
        if t != null then
            set GV_Cd[3] = @COFFIN_CD@
            set GV_CastU = t
            call GV_Face(GetUnitX(t), GetUnitY(t))
            call GV_Begin(43, @COFFIN_WIND@, @A4_SPELL@, @A4_SPELL_T@, "Gilded Coffin")
        endif
    endif
    set t = null
endfunction

function GV_ProgChoose takes nothing returns nothing
    local integer e = 0
    local boolean ok = false
    if GV_Stage >= 2 and GV_Cd[4] <= 0.0 then
        set GV_Cd[4] = @COLLAPSE_CD@
        call GV_Begin(55, @COLLAPSE_TIME@, @A5_SLAM@, @A5_SLAM_T@, "Collapse of Stars")
        set GV_CastFx = AddSpecialEffectTarget("@COLLAPSEFX@", GV_Boss, "origin")
        return
    endif
    if GV_Stage >= 1 and GV_Cd[1] <= 0.0 then
        loop
            exitwhen ok or e >= 4
            if GV_Echo == 0 then
                set ok = GV_DoThorn(@A5_SPELL@, @A5_SPELL_T@)
            elseif GV_Echo == 1 then
                set ok = GV_DoEruption(@A5_SPELL@, @A5_SPELL_T@)
            elseif GV_Echo == 2 then
                call GV_DoVerdict(@ECHO_VERDICT@, @A5_SLAM@, @A5_SLAM_T@)
                set ok = true
            else
                set ok = GV_DoReaper(@A5_SPELL@, @A5_SPELL_T@)
            endif
            set GV_Echo = ModuloInteger(GV_Echo + 1, 4)
            set e = e + 1
        endloop
        set GV_Cd[1] = @ECHO_CD@
    endif
endfunction

function GV_During takes nothing returns nothing
    local integer c = GV_Cast
    set GV_CastSub = GV_CastSub + 1
    if c == 23 then
        call GV_Pull(@MAEL_R@, @PULL_STEP@)
    elseif c == 55 then
        call GV_Pull(@COLLAPSE_R@, @PULL_STEP@)
    elseif c == 24 then
        if ModuloInteger(GV_CastSub, 3) == 0 then
            call GV_Meteor(@CATA_RANGE@, @CATA_DELAY@, @CATA_R@, @CATA_PCT@)
        endif
    elseif c == 44 then
        if ModuloInteger(GV_CastSub, 5) == 0 then
            call GV_Drain(@FH_R@, @FH_PCT@, false)
        endif
    endif
endfunction

function GV_Land takes nothing returns nothing
    local integer c = GV_Cast
    local real bx = GetUnitX(GV_Boss)
    local real by = GetUnitY(GV_Boss)
    local integer n
    if GV_CastFx != null then
        call DestroyEffect(GV_CastFx)
        set GV_CastFx = null
    endif
    if c == 11 then
        call GV_Cone(bx, by, Atan2(GV_CastY - by, GV_CastX - bx), @THORN_R@, @THORN_HALF@ * bj_DEGTORAD, @THORN_PCT@)
    elseif c == 12 then
        if GV_Foe(GV_CastU) then
            call GV_HurtPct(GV_CastU, @GRASP_PCT@)
            call GV_Hold(GV_CastU, @GRASP_HOLD@, 3)
        endif
    elseif c == 13 then
        call GV_SeedsLand()
    elseif c == 23 or c == 55 then
        call GV_Fx("@SLAMFX@", bx, by)
        call GV_Area(bx, by, @SLAM_R@, @SLAM_PCT@, 1.0)
    elseif c == 24 then
        set GV_Mult = @ENRAGE@
        call GV_Speed()
        call GV_Text(GV_Boss, "Enraged!", 255, 60, 30)
        call GV_FxOn("@FRENZYFX@", GV_Boss, "overhead")
    elseif c == 31 then
        set GV_Counter = false
    elseif c == 32 then
        call GV_Fx("@EDICTFX@", bx, by)
        call GV_Silence(bx, by, '@SIL@')
        call GV_Area(bx, by, @EDICT_R@, @EDICT_PCT@, 0.0)
    elseif c == 33 then
        if GV_Foe(GV_CastU) then
            call GV_Hold(GV_CastU, @CHAIN_TIME@, 2)
        endif
    elseif c == 34 then
        set GV_Verdict = false
        if GV_RingFx != null then
            call DestroyEffect(GV_RingFx)
            set GV_RingFx = null
        endif
        call GV_Fx("@VERDICTFX@", bx, by)
        call GV_Fx("@SLAMFX@", bx, by)
        call GV_Area(bx, by, @VERDICT_R@, @VERDICT_PCT@, @VERDICT_STUN@)
    elseif c == 42 then
        call GV_Fx("@SWEEPFX@", bx, by)
        set n = GV_Area(bx, by, @SWEEP_R@, @SWEEP_PCT@, 0.0)
        if n > 0 and GV_Alive(GV_Boss) then
            call SetWidgetLife(GV_Boss, GetWidgetLife(GV_Boss) + GetUnitState(GV_Boss, UNIT_STATE_MAX_LIFE) * @SWEEP_HEAL@ * I2R(n))
        endif
    elseif c == 43 then
        if GV_HeroFoe(GV_CastU) then
            call GV_Hold(GV_CastU, @COFFIN_TIME@, 4)
            call GV_Say(GV_Col[4] + GV_Name[4] + "|r seals " + GetUnitName(GV_CastU) + " in a Gilded Coffin!")
        endif
    elseif c == 44 then
        call GV_RaiseCorpses()
    endif
endfunction

function GV_Casting takes nothing returns nothing
    set GV_CastT = GV_CastT - 0.1
    set GV_AnimT = GV_AnimT - 0.1
    if GV_AnimT <= 0.0 and GV_CastT > 0.05 then
        set GV_AnimT = GV_AnimLen
        call SetUnitAnimationByIndex(GV_Boss, GV_CastAnim)
    endif
    call GV_During()
    if GV_CastT <= 0.0 then
        call GV_Land()
        set GV_Cast = 0
        if GV_Boss != null then
            call PauseUnit(GV_Boss, false)
            call SetUnitAnimation(GV_Boss, "stand")
        endif
        set GV_OrderT = 0.0
    endif
endfunction

// whom it attacks: the hero it came for when close, else the hero it fights, the nearest hero, the nearest foe;
// with no foe near it walks (attack-move) to the hero it came for
function GV_Order takes nothing returns nothing
    local unit b = GV_Boss
    local unit t = null
    if GV_HeroFoe(GV_Mark) and IsUnitInRange(GV_Mark, b, 700.0) then
        set t = GV_Mark
    elseif GV_HeroFoe(GV_Target) and IsUnitInRange(GV_Target, b, 900.0) then
        set t = GV_Target
    else
        set t = GV_PickHero(900.0, 0, null)
        if t == null then
            if GV_Seen(GV_Target) and IsUnitInRange(GV_Target, b, 900.0) then
                set t = GV_Target
            else
                set t = GV_PickUnit(900.0, false)
            endif
        endif
    endif
    if t != null then
        if t != GV_Target or GetUnitCurrentOrder(b) != 851983 then
            call IssueTargetOrder(b, "attack", t)
        endif
        set GV_Target = t
    else
        set GV_Target = null
        if not GV_HeroFoe(GV_Mark) then
            set GV_Mark = GV_Strongest(null)
        endif
        if GV_Mark != null and GetUnitCurrentOrder(b) != 851983 then
            call IssuePointOrder(b, "attack", GetUnitX(GV_Mark), GetUnitY(GV_Mark))
        endif
    endif
    set b = null
    set t = null
endfunction

function GV_Brain takes nothing returns nothing
    local integer i = 1
    call UnitRemoveAbility(GV_Boss, 'BOhx')
    loop
        exitwhen i > 4
        if GV_Cd[i] > 0.0 then
            set GV_Cd[i] = GV_Cd[i] - 0.1
        endif
        set i = i + 1
    endloop
    if GV_Kind == 1 then
        call GV_LifePassive()
    elseif GV_Kind == 2 then
        call GV_ChaosPassive()
    elseif GV_Kind == 5 then
        call GV_ProgPassive()
    endif
    if GV_Cast != 0 then
        call GV_Casting()
        return
    endif
    if GV_Kind == 1 then
        call GV_LifeChoose()
    elseif GV_Kind == 2 then
        call GV_ChaosChoose()
    elseif GV_Kind == 3 then
        call GV_OrderChoose()
    elseif GV_Kind == 4 then
        call GV_DeathChoose()
    else
        call GV_ProgChoose()
    endif
    if GV_Cast == 0 then
        set GV_OrderT = GV_OrderT - 0.1
        if GV_OrderT <= 0.0 then
            set GV_OrderT = 0.5
            call GV_Order()
        endif
    endif
endfunction

//---------------------------------------------------------------------------
// the event
//---------------------------------------------------------------------------
// the guardians fight the human players and everyone allied with them; with everyone else they are at peace
function GV_Ally takes nothing returns nothing
    local integer i = 0
    local player p
    local boolean foe
    loop
        exitwhen i >= bj_MAX_PLAYER_SLOTS
        set p = Player(i)
        if p != GV_P then
            set foe = i < bj_MAX_PLAYERS and GV_Side(p)
            call SetPlayerAlliance(GV_P, p, ALLIANCE_PASSIVE, not foe)
            call SetPlayerAlliance(p, GV_P, ALLIANCE_PASSIVE, not foe)
        endif
        set i = i + 1
    endloop
    set p = null
endfunction

// no enemy (computer) units within @CALM_R@ of the hero: the guardian does not fall into a battle
function GV_Calm takes unit h returns boolean
    local unit u
    local boolean ok = true
    call GroupEnumUnitsInRange(GV_G, GetUnitX(h), GetUnitY(h), @CALM_R@, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if GV_Alive(u) and GetPlayerId(GetOwningPlayer(u)) < bj_MAX_PLAYERS and IsUnitEnemy(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u) then
            set ok = false
        endif
    endloop
    return ok
endfunction

function GV_RuneClear takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 8
        if GV_RuneFx[i] != null then
            call DestroyEffect(GV_RuneFx[i])
            set GV_RuneFx[i] = null
        endif
        set i = i + 1
    endloop
endfunction

// the fight is over: the timer, its marks, holds and helpers go; the guardian itself is removed GV_OldT s later
function GV_EndFight takes nothing returns nothing
    local integer i = 0
    local unit u
    call TimerDialogDisplay(GV_TD, false)
    call PauseTimer(GV_DT)
    loop
        exitwhen i >= GV_MN
        if GV_MK[i] != 3 then
            set GV_MK[i] = -1
        endif
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i >= GV_HN
        set GV_HoldT[i] = 0.0
        set i = i + 1
    endloop
    loop
        set u = FirstOfGroup(GV_Adds)
        exitwhen u == null
        call GroupRemoveUnit(GV_Adds, u)
        call FlushChildHashtable(GV_HT, GetHandleId(u))
        if GV_Alive(u) then
            call GV_Fx("@LEAVEFX@", GetUnitX(u), GetUnitY(u))
        endif
        call RemoveUnit(u)
    endloop
    call GroupClear(GV_Seeds)
    if GV_RingFx != null then
        call DestroyEffect(GV_RingFx)
        set GV_RingFx = null
    endif
    if GV_CastFx != null then
        call DestroyEffect(GV_CastFx)
        set GV_CastFx = null
    endif
    if GV_WarnFx != null then
        call DestroyEffect(GV_WarnFx)
        set GV_WarnFx = null
    endif
    set GV_Cast = 0
    set GV_Counter = false
    set GV_Verdict = false
    if GV_Old != null then
        call RemoveUnit(GV_Old)
    endif
    set GV_Old = GV_Boss
    set GV_OldT = 5.0
    set GV_Boss = null
    set GV_Target = null
    set u = null
endfunction

function GV_Spawn takes nothing returns nothing
    local unit h = GV_Mark
    local integer k = GV_Kind
    local real a = GetRandomReal(0.0, 2.0 * bj_PI)
    local real x
    local real y
    local real hp
    local real per
    local integer i = 0
    if GV_WarnFx != null then
        call DestroyEffect(GV_WarnFx)
        set GV_WarnFx = null
    endif
    if k == 5 then
        set x = GV_RX
        set y = GV_RY
    else
        set x = GetUnitX(h) + @SPAWN_D@ * Cos(a)
        set y = GetUnitY(h) + @SPAWN_D@ * Sin(a)
        if IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
            set x = GetUnitX(h)
            set y = GetUnitY(h)
        endif
    endif
    call GV_Ally()
    set GV_Boss = CreateUnit(GV_P, GV_Id(k), x, y, bj_RADTODEG * Atan2(GetUnitY(h) - y, GetUnitX(h) - x))
    call SetHeroLevel(GV_Boss, GV_Lv, false)
    call SuspendHeroXP(GV_Boss, true)
    call RemoveGuardPosition(GV_Boss)
    if k == 5 then
        set hp = GetUnitState(h, UNIT_STATE_MAX_LIFE) * @P_HP@
        set per = @P_DPS@
    else
        set hp = GetUnitState(h, UNIT_STATE_MAX_LIFE) * @G_HP@
        set per = @G_DPS@
    endif
    if hp < @MIN_HP@ then
        set hp = @MIN_HP@
    endif
    call BlzSetUnitMaxHP(GV_Boss, R2I(hp))
    call SetWidgetLife(GV_Boss, hp)
    set GV_BaseCd = BlzGetUnitAttackCooldown(GV_Boss, 0)
    set per = GV_HeroDmg(h) * per * GV_BaseCd / GV_Cd0(h)
    call BlzSetUnitBaseDamage(GV_Boss, R2I(per * 0.9), 0)
    call BlzSetUnitDiceNumber(GV_Boss, 1, 0)
    call BlzSetUnitDiceSides(GV_Boss, R2I(per * 0.2) + 1, 0)
    if k == 5 then
        call BlzSetUnitArmor(GV_Boss, BlzGetUnitArmor(h) + @P_ARM@)
    else
        call BlzSetUnitArmor(GV_Boss, BlzGetUnitArmor(h) + @G_ARM@)
    endif
    loop
        exitwhen i >= bj_MAX_PLAYERS
        if GV_Side(Player(i)) then
            call UnitShareVision(GV_Boss, Player(i), true)
        endif
        set i = i + 1
    endloop
    set GV_Cd[1] = @CD1@
    set GV_Cd[2] = @CD2@
    set GV_Cd[3] = @CD3@
    set GV_Cd[4] = 0.0
    set GV_Cast = 0
    set GV_Half = false
    set GV_HitT = 0.0
    set GV_Mult = 1.0
    set GV_Counter = false
    set GV_Verdict = false
    set GV_Stage = 0
    set GV_Echo = 0
    set GV_Target = null
    set GV_OrderT = 0.0
    set GV_Killed = false
    set GV_Killer = null
    set GV_Mode = 0
    if k != 5 then
        set GV_Last = k
    endif
    if k == 2 then
        call GV_ChaosMode()
    elseif k == 5 then
        set GV_ModeT = @SWITCH@
        set GV_PlanetT = @PLANET_FIRST@
        set GV_VoidT = @VOID_EVERY@
    endif
    call GV_Fx("@ARRIVEFX@", x, y)
    call PingMinimapEx(x, y, 4.0, 255, 220, 80, true)
    if k == 5 then
        set GV_State = 5
        set GV_Clock = @P_STAY@
        call TimerDialogSetTitle(GV_TD, "The Progenitor fades in")
    else
        set GV_State = 3
        set GV_Clock = @G_STAY@
        call TimerDialogSetTitle(GV_TD, GV_Name[k] + " leaves in")
    endif
    call TimerStart(GV_DT, GV_Clock, false, null)
    call TimerDialogDisplay(GV_TD, true)
    call GV_Say(GV_Col[k] + GV_Name[k] + "|r, " + GV_Title[k] + ", descends upon " + GetUnitName(h) + " (" + GetPlayerName(GetOwningPlayer(h)) + ")!")
    call GV_Say("|cffc0c0c0" + GV_Info[k] + "|r")
    if k == 4 then
        call GV_Begin(40, @A4_BIRTH_T@, @A4_BIRTH@, @A4_BIRTH_T@, "")
    endif
    set h = null
endfunction

function GV_Give takes unit h, integer id returns nothing
    local item it = CreateItem(id, GetUnitX(h), GetUnitY(h))
    call UnitAddItem(h, it)
    set it = null
endfunction

function GV_FindSigilEnum takes nothing returns nothing
    if GV_SigilLevel(GetItemTypeId(GetEnumItem())) > 0 then
        set GV_FoundItem = GetEnumItem()
    endif
endfunction

// the Sigil of Origin grows to k shards where it is (a unit's bag, the ground); the first one goes to h (no h: the
// ground at x, y)
function GV_GiveSigil takes unit h, integer k, real x, real y returns nothing
    local unit u
    local unit holder = null
    local integer slot = -1
    local integer s
    call GroupEnumUnitsInRect(GV_G, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        if holder == null and UnitInventorySize(u) > 0 then
            set s = 0
            loop
                exitwhen s >= UnitInventorySize(u)
                if GV_SigilLevel(GetItemTypeId(UnitItemInSlot(u, s))) > 0 then
                    set holder = u
                    set slot = s
                endif
                set s = s + 1
            endloop
        endif
    endloop
    if holder != null then
        call RemoveItem(UnitItemInSlot(holder, slot))
        call UnitAddItemToSlotById(holder, GV_SigilId(k), slot)
    else
        set GV_FoundItem = null
        call EnumItemsInRect(bj_mapInitialPlayableArea, null, function GV_FindSigilEnum)
        if GV_FoundItem != null then
            set x = GetItemX(GV_FoundItem)
            set y = GetItemY(GV_FoundItem)
            call RemoveItem(GV_FoundItem)
            set GV_FoundItem = null
            call CreateItem(GV_SigilId(k), x, y)
        elseif h != null then
            call GV_Give(h, GV_SigilId(k))
        else
            call CreateItem(GV_SigilId(k), x, y)
        endif
    endif
    set u = null
    set holder = null
endfunction

// the sigil is spent: it goes wherever it is
function GV_TakeSigil takes nothing returns nothing
    local unit u
    local integer s
    call GroupEnumUnitsInRect(GV_G, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(GV_G)
        exitwhen u == null
        call GroupRemoveUnit(GV_G, u)
        set s = 0
        loop
            exitwhen s >= UnitInventorySize(u)
            if GV_SigilLevel(GetItemTypeId(UnitItemInSlot(u, s))) > 0 then
                call RemoveItem(UnitItemInSlot(u, s))
            endif
            set s = s + 1
        endloop
    endloop
    set GV_FoundItem = null
    call EnumItemsInRect(bj_mapInitialPlayableArea, null, function GV_FindSigilEnum)
    if GV_FoundItem != null then
        call RemoveItem(GV_FoundItem)
        set GV_FoundItem = null
    endif
endfunction

function GV_Win takes nothing returns nothing
    local integer k = GV_Kind
    local unit h = null
    local real x = GetUnitX(GV_Boss)
    local real y = GetUnitY(GV_Boss)
    local integer i = 0
    local unit u
    local boolean fresh
    if GV_Killer != null and GV_Human(GetOwningPlayer(GV_Killer)) then
        set h = GV_Strongest(GetOwningPlayer(GV_Killer))
    endif
    if h == null then
        set h = GV_Strongest(null)
    endif
    call GV_EndFight()
    set GV_AnyRelic = true
    if k == 5 then
        if h != null then
            call GV_Give(h, '@SPARK@')
        else
            call CreateItem('@SPARK@', x, y)
        endif
        call GV_TakeSigil()
        loop
            exitwhen i >= bj_MAX_PLAYERS
            if GV_Side(Player(i)) then
                call GroupEnumUnitsOfPlayer(GV_G, Player(i), null)
                loop
                    set u = FirstOfGroup(GV_G)
                    exitwhen u == null
                    call GroupRemoveUnit(GV_G, u)
                    if IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and GetUnitTypeId(u) != 0 then
                        call SetHeroStr(u, GetHeroStr(u, false) + @P_STATS@, true)
                        call SetHeroAgi(u, GetHeroAgi(u, false) + @P_STATS@, true)
                        call SetHeroInt(u, GetHeroInt(u, false) + @P_STATS@, true)
                        call GV_FxOn("@STATFX@", u, "origin")
                    endif
                endloop
            endif
            set i = i + 1
        endloop
        set GV_State = 6
        set GV_Clock = 999999.0
        call GV_Say(GV_Col[5] + GV_Name[5] + "|r has fallen! Every hero of your side gains " + I2S(@P_STATS@) + " strength, agility and intelligence.")
        if h != null then
            call GV_Say(GetUnitName(h) + " holds the |cffa0c0ffSpark of Creation|r: use it to choose a power forever.")
        endif
    else
        set fresh = not GV_Down[k]
        set GV_Down[k] = true
        if fresh then
            set GV_DownN = GV_DownN + 1
        endif
        if h != null then
            call GV_Give(h, GV_Relic(k))
        else
            call CreateItem(GV_Relic(k), x, y)
        endif
        if fresh then
            call GV_GiveSigil(h, GV_DownN, x, y)
        endif
        loop
            exitwhen i >= bj_MAX_PLAYERS
            if GV_Human(Player(i)) then
                call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + @GOLD@)
            endif
            set i = i + 1
        endloop
        call GV_Say(GV_Col[k] + GV_Name[k] + "|r has fallen! Guardians beaten: " + I2S(GV_DownN) + "/4. Every player gets " + I2S(@GOLD@) + " gold.")
        if h != null then
            call GV_Say(GetUnitName(h) + " takes the " + GV_Col[k] + GV_RelicName[k] + "|r and a shard of the |cffa0c0ffSigil of Origin|r.")
        endif
        set GV_State = 0
        if GV_DownN >= 4 then
            set GV_Clock = 999999.0
            call GV_Say("|cffa0c0ffAll four guardians have fallen. The Sigil of Origin is whole: use it to call the Progenitor!|r")
        elseif GV_Auto then
            set GV_Clock = @REST@
        else
            set GV_Clock = 999999.0
        endif
    endif
    set h = null
    set u = null
endfunction

function GV_Depart takes nothing returns nothing
    local integer k = GV_Kind
    local unit b = GV_Boss
    if GV_Alive(b) then
        call SetUnitInvulnerable(b, true)
        call PauseUnit(b, true)
        if k == 5 then
            call SetUnitAnimationByIndex(b, @A5_GONE@)
        else
            call GV_Fx("@LEAVEFX@", GetUnitX(b), GetUnitY(b))
            call ShowUnit(b, false)
        endif
    endif
    call GV_EndFight()
    if k == 5 then
        set GV_OldT = @A5_GONE_T@
        set GV_SigCd = @SIG_CD@
        call GV_Say(GV_Col[5] + GV_Name[5] + "|r fades back among the stars. The Sigil of Origin can call it again in " + I2S(R2I(@SIG_CD@)) + " seconds.")
    else
        set GV_OldT = 1.0
        call GV_Say(GV_Col[k] + GV_Name[k] + "|r withdraws, unbeaten. It will return.")
    endif
    set GV_State = 0
    if GV_DownN >= 4 or not GV_Auto then
        set GV_Clock = 999999.0
    else
        set GV_Clock = @REST@
    endif
    set b = null
endfunction

// a guardian that is not beaten; not the last one while others remain
function GV_PickKind takes nothing returns integer
    local integer n = 0
    local integer k = 1
    local integer pick
    loop
        exitwhen k > 4
        if not GV_Down[k] and (k != GV_Last or GV_DownN >= 3) then
            set n = n + 1
        endif
        set k = k + 1
    endloop
    if n == 0 then
        return GetRandomInt(1, 4)
    endif
    set pick = GetRandomInt(1, n)
    set k = 1
    loop
        exitwhen k > 4
        if not GV_Down[k] and (k != GV_Last or GV_DownN >= 3) then
            set pick = pick - 1
            if pick == 0 then
                return k
            endif
        endif
        set k = k + 1
    endloop
    return 1
endfunction

function GV_Warn takes nothing returns nothing
    set GV_State = 2
    set GV_Clock = @WARN@
    if GV_WarnFx != null then
        call DestroyEffect(GV_WarnFx)
    endif
    set GV_WarnFx = AddSpecialEffectTarget("@WARNFX@", GV_Mark, "overhead")
    call PingMinimapEx(GetUnitX(GV_Mark), GetUnitY(GV_Mark), 4.0, 255, 220, 80, true)
    call GV_Say(GV_Col[GV_Kind] + GV_Name[GV_Kind] + "|r, " + GV_Title[GV_Kind] + ", has chosen " + GetUnitName(GV_Mark) + " (" + GetPlayerName(GetOwningPlayer(GV_Mark)) + "): it comes in " + I2S(R2I(@WARN@)) + " seconds!")
endfunction

function GV_RitualBegin takes nothing returns nothing
    local integer i = 0
    local real a
    call GV_RuneClear()
    set GV_State = 4
    set GV_Clock = @RITUAL@
    loop
        exitwhen i >= 8
        set a = I2R(i) * bj_PI / 4.0
        set GV_RuneFx[i] = AddSpecialEffect("Doodads\\Cinematic\\GlowingRunes\\GlowingRunes" + I2S(i) + ".mdl", GV_RX + 300.0 * Cos(a), GV_RY + 300.0 * Sin(a))
        set i = i + 1
    endloop
    set GV_RuneFx[8] = AddSpecialEffect("@RITUALFX@", GV_RX, GV_RY)
    call PingMinimapEx(GV_RX, GV_RY, 5.0, 160, 190, 255, true)
    call TimerDialogSetTitle(GV_TD, "The Progenitor comes in")
    call TimerStart(GV_DT, @RITUAL@, false, null)
    call TimerDialogDisplay(GV_TD, true)
    call GV_Say("The Sigil of Origin blazes: " + GV_Col[5] + "the Progenitor|r answers in " + I2S(R2I(@RITUAL@)) + " seconds!")
endfunction

function GV_RitualEnd takes nothing returns nothing
    call GV_RuneClear()
    set GV_Mark = GV_Strongest(null)
    if GV_Mark == null then
        call TimerDialogDisplay(GV_TD, false)
        set GV_State = 0
        set GV_Clock = 999999.0
        set GV_SigCd = 10.0
        call GV_Say("The ritual fades: no hero stands to face the Progenitor.")
        return
    endif
    set GV_Kind = 5
    call GV_Spawn()
endfunction

function GV_LightTick takes nothing returns nothing
    local unit h
    local unit u
    call GroupClear(GV_G2)
    call GroupAddGroup(GV_LightG, GV_G2)
    loop
        set h = FirstOfGroup(GV_G2)
        exitwhen h == null
        call GroupRemoveUnit(GV_G2, h)
        if GetUnitTypeId(h) == 0 then
            call GroupRemoveUnit(GV_LightG, h)
        elseif GV_Alive(h) then
            call GroupEnumUnitsInRange(GV_G, GetUnitX(h), GetUnitY(h), @B_LIGHT_R@, null)
            loop
                set u = FirstOfGroup(GV_G)
                exitwhen u == null
                call GroupRemoveUnit(GV_G, u)
                if GV_Alive(u) and IsUnitAlly(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
                    call SetWidgetLife(u, GetWidgetLife(u) + GetUnitState(u, UNIT_STATE_MAX_LIFE) * @B_LIGHT@)
                endif
            endloop
        endif
    endloop
    set h = null
    set u = null
endfunction

function GV_Tick takes nothing returns nothing
    set GV_Time = GV_Time + 0.1
    set GV_Sub = GV_Sub + 1
    if GV_SigCd > 0.0 then
        set GV_SigCd = GV_SigCd - 0.1
    endif
    if GV_Old != null then
        set GV_OldT = GV_OldT - 0.1
        if GV_OldT <= 0.0 then
            call RemoveUnit(GV_Old)
            set GV_Old = null
        endif
    endif
    call GV_MarkTick()
    call GV_HoldTick()
    if ModuloInteger(GV_Sub, 10) == 0 then
        call GV_LightTick()
    endif
    if GV_Killed then
        set GV_Killed = false
        if GV_Boss != null then
            call GV_Win()
        endif
        return
    endif
    if GV_State == 0 then
        set GV_Clock = GV_Clock - 0.1
        if GV_Clock <= @HERALD@ and GV_Clock + 0.1 > @HERALD@ and GV_DownN < 4 then
            call GV_Say("|cffffcc00The guardians of this world stir. In one minute one of them comes to test your strongest hero.|r")
        endif
        if GV_Clock <= 0.0 then
            if GV_DownN >= 4 then
                set GV_Clock = 999999.0
                return
            endif
            set GV_Mark = GV_Strongest(null)
            if GV_Mark == null then
                set GV_Clock = @RETRY@
                return
            endif
            set GV_Kind = GV_PickKind()
            set GV_State = 1
            set GV_Clock = @CALM_MAX@
        endif
    elseif GV_State == 1 then
        set GV_Clock = GV_Clock - 0.1
        if ModuloInteger(GV_Sub, 10) == 0 then
            if not GV_OkHero(GV_Mark) then
                set GV_Mark = GV_Strongest(null)
            endif
            if GV_Mark == null then
                set GV_State = 0
                set GV_Clock = @RETRY@
            elseif GV_Calm(GV_Mark) or GV_Clock <= 0.0 then
                call GV_Warn()
            endif
        endif
    elseif GV_State == 2 then
        set GV_Clock = GV_Clock - 0.1
        if not GV_OkHero(GV_Mark) then
            set GV_Mark = GV_Strongest(null)
            if GV_WarnFx != null then
                call DestroyEffect(GV_WarnFx)
                set GV_WarnFx = null
            endif
            if GV_Mark == null then
                set GV_State = 0
                set GV_Clock = @RETRY@
                return
            endif
            set GV_WarnFx = AddSpecialEffectTarget("@WARNFX@", GV_Mark, "overhead")
        endif
        if GV_Clock <= 0.0 then
            call GV_Spawn()
        endif
    elseif GV_State == 3 or GV_State == 5 then
        set GV_Clock = GV_Clock - 0.1
        if not GV_Alive(GV_Boss) or GV_Clock <= 0.0 then
            call GV_Depart()
        else
            call GV_Brain()
        endif
    elseif GV_State == 4 then
        set GV_Clock = GV_Clock - 0.1
        if GV_Clock <= 0.0 then
            call GV_RitualEnd()
        endif
    endif
endfunction

//---------------------------------------------------------------------------
// events
//---------------------------------------------------------------------------
function GV_OnDamaging takes nothing returns nothing
    local unit t = BlzGetEventDamageTarget()
    local unit s = GetEventDamageSource()
    local real d = GetEventDamage()
    local real d0 = d
    local boolean atk = BlzGetEventDamageType() == DAMAGE_TYPE_NORMAL and BlzGetEventAttackType() != ATTACK_TYPE_NORMAL
    local boolean busy = GV_Busy
    local real m
    local unit u
    if d <= 0.0 or t == null then
        set t = null
        set s = null
        return
    endif
    // ---- what the attacker brings: the Void of Creation, the Chaos Core
    if GV_AnyRelic and s != null and IsUnitType(s, UNIT_TYPE_HERO) then
        if not atk and GetUnitAbilityLevel(s, '@B2@') > 0 then
            set d = d * @B_VOID@
        endif
        if atk and UnitHasItemOfTypeBJ(s, '@R2@') and GetRandomInt(1, 100) <= @CORE_CHANCE@ then
            call GV_AddMark(GetUnitX(t), GetUnitY(t), @CORE_DELAY@, @CORE_R@, 0.0, 3, s, @CORE_DMG@ + @CORE_DMG_LV@ * I2R(GetHeroLevel(s)))
        endif
    endif
    // ---- the guardians' own attacks
    if s == GV_Boss and s != null and atk then
        if GV_Kind == 2 and GV_Mode == 1 then
            call GV_Fx("@FIREHITFX@", GetUnitX(t), GetUnitY(t))
            call GroupEnumUnitsInRange(GV_GD, GetUnitX(t), GetUnitY(t), @FIRE_R@, null)
            loop
                set u = FirstOfGroup(GV_GD)
                exitwhen u == null
                call GroupRemoveUnit(GV_GD, u)
                if u != t and GV_Foe(u) then
                    call GV_Hurt(GV_Boss, u, d * @FIRE_PCT@)
                endif
            endloop
        elseif GV_Kind == 2 and GV_Mode == 3 then
            call GV_Slow(t)
        elseif GV_Kind == 5 and GV_Mode == 1 then
            set m = RMinBJ(GetUnitState(t, UNIT_STATE_MAX_MANA) * @VOID_BURN@, GetUnitState(t, UNIT_STATE_MANA))
            if m > 0.0 then
                call SetUnitState(t, UNIT_STATE_MANA, GetUnitState(t, UNIT_STATE_MANA) - m)
                set d = d + m
                call GV_FxOn("@BURNFX@", t, "origin")
            endif
        endif
    endif
    if t == GV_Boss and t != null then
        // ---- a guardian is hurt
        if GV_Counter then
            if GV_Foe(s) and not busy then
                if not IsUnitInGroup(s, GV_CounterG) then
                    call GroupAddUnit(GV_CounterG, s)
                    call GV_Hold(s, @COUNTER_STUN@, 5)
                endif
                call GV_FxOn("@REFLECTFX@", s, "chest")
                set GV_Busy = true
                call GV_Reflect(GV_Boss, s, RMinBJ(d0 * @COUNTER_MUL@, GetUnitState(s, UNIT_STATE_MAX_LIFE) * @COUNTER_CAP@), atk)
                set GV_Busy = busy
            endif
            set d = d * @COUNTER_TAKE@
        endif
        if GV_Kind == 5 and GV_Mode == 0 and atk and IsUnitType(s, UNIT_TYPE_HERO) and GetRandomInt(1, 100) <= @MISS@ then
            set d = 0.0
            call GV_Text(t, "miss", 255, 255, 200)
        else
            if s == null or not IsUnitType(s, UNIT_TYPE_HERO) then
                set d = d * @NONHERO@
            else
                set GV_HitT = 0.0
            endif
            if GV_Verdict then
                set d = d * @VERDICT_TAKE@
            endif
            if GV_Kind == 3 then
                set m = GetUnitState(t, UNIT_STATE_MAX_LIFE) * @CAP_ORDER@
            else
                set m = GetUnitState(t, UNIT_STATE_MAX_LIFE) * @CAP@
            endif
            if d > m then
                set d = m
            endif
        endif
    elseif GV_AnyRelic and IsUnitType(t, UNIT_TYPE_HERO) then
        // ---- a relic bearer is hurt: the Scales of Order, the Verdant Dragonscale
        if LoadReal(GV_HT, GetHandleId(t), 4) > GV_Time then
            if s != null and s != t and not busy and IsUnitEnemy(s, GetOwningPlayer(t)) and not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
                set GV_Busy = true
                call GV_Hurt(t, s, d)
                set GV_Busy = busy
            endif
            set d = 0.0
        elseif atk and s != null and not busy and UnitHasItemOfTypeBJ(t, '@R3@') and IsUnitEnemy(s, GetOwningPlayer(t)) and not IsUnitType(s, UNIT_TYPE_STRUCTURE) then
            set GV_Busy = true
            call GV_Hurt(t, s, d * @SCALES_REFLECT@)
            set GV_Busy = busy
        endif
        if d >= GetWidgetLife(t) - 0.405 and d > 0.0 and UnitHasItemOfTypeBJ(t, '@R1@') and GV_Time >= LoadReal(GV_HT, GetHandleId(t), 2) then
            call SaveReal(GV_HT, GetHandleId(t), 2, GV_Time + @SCALE_CD@)
            set d = 0.0
            call SetWidgetLife(t, GetUnitState(t, UNIT_STATE_MAX_LIFE) * 0.5)
            call GV_FxOn("@SAVEFX@", t, "origin")
            call GV_Text(t, "Verdant Dragonscale!", 120, 255, 120)
        endif
    endif
    if d != d0 then
        call BlzSetEventDamage(d)
    endif
    set t = null
    set s = null
    set u = null
endfunction

function GV_OnUnitDeath takes nothing returns nothing
    local unit d = GetTriggerUnit()
    local unit k = GetKillingUnit()
    local integer id = GetHandleId(d)
    local unit h = null
    if d == GV_Boss and d != null then
        set GV_Killed = true
        set GV_Killer = k
    elseif IsUnitInGroup(d, GV_Adds) then
        call GroupRemoveUnit(GV_Adds, d)
        call GroupRemoveUnit(GV_Seeds, d)
    elseif HaveSavedHandle(GV_HT, id, 5) then
        set h = LoadUnitHandle(GV_HT, id, 5)
        call SaveInteger(GV_HT, GetHandleId(h), 6, LoadInteger(GV_HT, GetHandleId(h), 6) - 1)
        call FlushChildHashtable(GV_HT, id)
    elseif GV_Raisable(d) then
        if GV_State == 3 and GV_Kind == 4 and GV_Alive(GV_Boss) and GV_Side(GetOwningPlayer(d)) and IsUnitInRange(d, GV_Boss, @HARVEST_R@) and GV_AddsN() < @RAISE_MAX@ then
            call GV_Raise(d, GV_P, @RAISE_LIFE@)
        elseif GV_AnyRelic and k != null and IsUnitType(k, UNIT_TYPE_HERO) and UnitHasItemOfTypeBJ(k, '@R4@') and IsUnitEnemy(d, GetOwningPlayer(k)) and LoadInteger(GV_HT, GetHandleId(k), 6) < @THRALL_MAX@ then
            set h = GV_Raise(d, GetOwningPlayer(k), @THRALL_LIFE@)
            call SaveUnitHandle(GV_HT, GetHandleId(h), 5, k)
            call SaveInteger(GV_HT, GetHandleId(k), 6, LoadInteger(GV_HT, GetHandleId(k), 6) + 1)
        endif
    endif
    set d = null
    set k = null
    set h = null
endfunction

function GV_DropSpark takes unit u returns nothing
    local integer s = 0
    loop
        exitwhen s >= 6
        if GetItemTypeId(UnitItemInSlot(u, s)) == '@SPARK@' then
            call RemoveItem(UnitItemInSlot(u, s))
            return
        endif
        set s = s + 1
    endloop
endfunction

function GV_AddBoon takes unit u, integer a returns nothing
    call UnitAddAbility(u, a)
    call UnitMakeAbilityPermanent(u, true, a)
endfunction

function GV_Boon takes unit u, integer c returns nothing
    local string s
    if c == 1 then
        call GV_AddBoon(u, '@B1@')
        call GroupAddUnit(GV_LightG, u)
        set s = "Light"
    elseif c == 2 then
        call GV_AddBoon(u, '@B2@')
        set s = "Void"
    elseif c == 3 then
        call GV_AddBoon(u, '@B3@')
        set s = "Life"
    elseif c == 4 then
        call GV_AddBoon(u, '@B4@')
        call GV_AddBoon(u, '@B5@')
        set s = "Death"
    elseif c == 5 then
        call GV_AddBoon(u, '@B6@')
        call GV_AddBoon(u, '@B7@')
        set s = "Order"
    else
        call GV_AddBoon(u, '@B8@')
        set s = "Chaos"
    endif
    call GV_DropSpark(u)
    set GV_AnyRelic = true
    call GV_FxOn("@BOONFX@", u, "origin")
    call GV_Say(GetUnitName(u) + " takes the " + s + " of Creation from the Spark.")
endfunction

function GV_SparkOpen takes unit u returns nothing
    set GV_DlgU = u
    call DialogClear(GV_Dlg)
    call DialogSetMessage(GV_Dlg, "Spark of Creation: choose a power")
    set GV_DlgB[1] = DialogAddButton(GV_Dlg, "Light: allies near you heal", 0)
    set GV_DlgB[2] = DialogAddButton(GV_Dlg, "Void: more spell damage", 0)
    set GV_DlgB[3] = DialogAddButton(GV_Dlg, "Life: rise again after death", 0)
    set GV_DlgB[4] = DialogAddButton(GV_Dlg, "Death: life steal", 0)
    set GV_DlgB[5] = DialogAddButton(GV_Dlg, "Order: more armor", 0)
    set GV_DlgB[6] = DialogAddButton(GV_Dlg, "Chaos: triple critical strikes", 0)
    set GV_DlgB[7] = DialogAddButton(GV_Dlg, "Later", 0)
    call DialogDisplay(GetOwningPlayer(u), GV_Dlg, true)
endfunction

function GV_OnDialog takes nothing returns nothing
    local button b = GetClickedButton()
    local integer i = 1
    loop
        exitwhen i > 6
        if b == GV_DlgB[i] and GV_DlgU != null and UnitHasItemOfTypeBJ(GV_DlgU, '@SPARK@') then
            call GV_Boon(GV_DlgU, i)
        endif
        set i = i + 1
    endloop
    set b = null
endfunction

function GV_UseSigil takes unit u returns nothing
    local player p = GetOwningPlayer(u)
    if not GV_Human(p) then
        set p = null
        return
    endif
    if GV_State >= 1 and GV_State <= 5 then
        call GV_SayTo(p, "The Sigil of Origin is silent while a guardian walks the world.")
    elseif GV_State == 6 then
        call GV_SayTo(p, "The Progenitor has already fallen.")
    elseif GV_SigCd > 0.0 then
        call GV_SayTo(p, "The Sigil of Origin gathers its power again: " + I2S(R2I(GV_SigCd) + 1) + " seconds.")
    else
        set GV_RX = GetUnitX(u)
        set GV_RY = GetUnitY(u)
        call GV_RitualBegin()
    endif
    set p = null
endfunction

function GV_OnSpell takes nothing returns nothing
    local integer a = GetSpellAbilityId()
    local unit u = GetTriggerUnit()
    if a == '@SIG_USE@' then
        call GV_UseSigil(u)
    elseif a == '@R_USE@' then
        call SaveReal(GV_HT, GetHandleId(u), 4, GV_Time + @STANCE@)
        set GV_AnyRelic = true
        call GV_FxOn("@STANCEFX@", u, "origin")
        call GV_Text(u, "Perfect Counter", 255, 215, 80)
    elseif a == '@SPARK_USE@' then
        if GV_Human(GetOwningPlayer(u)) then
            call GV_SparkOpen(u)
        endif
    endif
    set u = null
endfunction

// a computer's unit never keeps what the guardians leave: it goes to the strongest hero of a human player
function GV_OnPickup takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    local unit h
    if GV_Ours(GetItemTypeId(it)) and not GV_Human(GetOwningPlayer(u)) then
        call UnitRemoveItem(u, it)
        set h = GV_Strongest(null)
        if h != null then
            call UnitAddItem(h, it)
        endif
    endif
    set u = null
    set it = null
    set h = null
endfunction

//---------------------------------------------------------------------------
// sandbox (testmap.py): GV_TestP = the player who pressed the button
//---------------------------------------------------------------------------
function GV_Stop takes nothing returns nothing
    if GV_Boss != null then
        call GV_EndFight()
    endif
    if GV_Old != null then
        call RemoveUnit(GV_Old)
        set GV_Old = null
    endif
    call GV_RuneClear()
    if GV_WarnFx != null then
        call DestroyEffect(GV_WarnFx)
        set GV_WarnFx = null
    endif
    call TimerDialogDisplay(GV_TD, false)
    set GV_State = 0
    set GV_Clock = 999999.0
endfunction

function GV_TestHero takes nothing returns unit
    if GV_Strongest(GV_TestP) == null then
        call GV_Strongest(null)
    endif
    if GV_Pick == null then
        call GV_Say("Guardians test: no hero of a human player.")
    endif
    return GV_Pick
endfunction

function GV_TestGo takes nothing returns nothing
    local integer k = GV_TestKind
    call GV_Stop()
    if GV_TestHero() == null then
        return
    endif
    set GV_Mark = GV_Pick
    if k <= 0 or k > 4 then
        set k = GV_PickKind()
    endif
    set GV_Kind = k
    call GV_Spawn()
endfunction

function GV_TestNext takes nothing returns nothing
    call GV_Stop()
    set GV_Clock = 5.0
    call GV_Say("Guardians test: a guardian chooses its hero in 5 seconds.")
endfunction

function GV_TestKill takes nothing returns nothing
    if GV_Alive(GV_Boss) then
        call KillUnit(GV_Boss)
    endif
endfunction

function GV_TestLeave takes nothing returns nothing
    if GV_State == 3 or GV_State == 5 then
        set GV_Clock = 0.05
    endif
endfunction

function GV_TestSigil takes nothing returns nothing
    local unit h = GV_TestHero()
    if h != null then
        call GV_GiveSigil(h, 4, GetUnitX(h), GetUnitY(h))
        set GV_SigCd = 0.0
        if GV_State == 6 then
            set GV_State = 0
        endif
    endif
    set h = null
endfunction

function GV_TestProg takes nothing returns nothing
    local unit h = GV_TestHero()
    if h == null then
        return
    endif
    call GV_Stop()
    set GV_RX = GetUnitX(h) + 300.0
    set GV_RY = GetUnitY(h)
    call GV_RitualBegin()
    set h = null
endfunction

function GV_TestReset takes nothing returns nothing
    local integer k = 1
    call GV_Stop()
    loop
        exitwhen k > 4
        set GV_Down[k] = false
        set k = k + 1
    endloop
    set GV_DownN = 0
    set GV_SigCd = 0.0
    set GV_Last = 0
    call GV_Say("Guardians test: all four guardians are back; the event clock is off.")
endfunction

function GV_Init takes nothing returns nothing
    local trigger t
    set GV_HT = InitHashtable()
    set GV_P = Player(bj_PLAYER_NEUTRAL_EXTRA)
    set GV_G = CreateGroup()
    set GV_G2 = CreateGroup()
    set GV_GD = CreateGroup()
    set GV_Adds = CreateGroup()
    set GV_Seeds = CreateGroup()
    set GV_CounterG = CreateGroup()
    set GV_LightG = CreateGroup()
    set GV_Dlg = DialogCreate()
    call SetPlayerState(GV_P, PLAYER_STATE_GIVES_BOUNTY, 0)
    call SetPlayerName(GV_P, "Guardians")
@NAMES@    set GV_Auto = @AUTO@
    if GV_Auto then
        set GV_Clock = @FIRST@
    else
        set GV_Clock = 999999.0
    endif
    set GV_T = CreateTimer()
    call TimerStart(GV_T, 0.1, true, function GV_Tick)
    set GV_DT = CreateTimer()
    set GV_TD = CreateTimerDialog(GV_DT)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGING)
    call TriggerAddAction(t, function GV_OnDamaging)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function GV_OnUnitDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function GV_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function GV_OnPickup)
    set t = CreateTrigger()
    call TriggerRegisterDialogEvent(t, GV_Dlg)
    call TriggerAddAction(t, function GV_OnDialog)
    set t = null
endfunction

'''


def _fx(*p):
    return BS.join(p)


def _jstr(s):
    assert '"' not in s and B1 not in s, s
    return s


FXS = {
    'ROOTFX': _fx('Abilities', 'Spells', 'NightElf', 'EntanglingRoots', 'EntanglingRootsTarget.mdl'),
    'CHAINFX': _fx('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'),
    'COFFINFX': _fx('Abilities', 'Spells', 'Human', 'Banish', 'BanishTarget.mdl'),
    'STUNFX': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderclapTarget.mdl'),
    'REAPMARKFX': _fx('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
    'BRANDFX': _fx('Abilities', 'Spells', 'Other', 'BreathOfFire', 'BreathOfFireDamage.mdl'),
    'REAPFX': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    'ERUPTFX': _fx('Abilities', 'Spells', 'Human', 'FlameStrike', 'FlameStrikeTarget.mdl'),
    'PLANETFX': _fx('Abilities', 'Spells', 'NightElf', 'Starfall', 'StarfallTarget.mdl'),
    'PLANETFX2': _fx('Abilities', 'Spells', 'Human', 'ThunderClap', 'ThunderClapCaster.mdl'),
    'BLASTFX': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
    'FIREMODEFX': _fx('Abilities', 'Spells', 'Other', 'Incinerate', 'FireLordDeathExplode.mdl'),
    'FRENZYFX': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
    'QUAKEFX': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
    'RISEFX': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
    'DRAINFX': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    'THORNFX': _fx('Abilities', 'Spells', 'Other', 'AcidBomb', 'BottleImpact.mdl'),
    'SEEDFX': _fx('Abilities', 'Spells', 'NightElf', 'Rejuvenation', 'RejuvenationTarget.mdl'),
    'BLOOMFX': _fx('Abilities', 'Spells', 'NightElf', 'Tranquility', 'TranquilityTarget.mdl'),
    'SPOREFX': _fx('Abilities', 'Spells', 'Other', 'AcidBomb', 'BottleImpact.mdl'),
    'LIGHTFX': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
    'VOIDFX': _fx('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl'),
    'VOIDBOLTFX': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    'MAELFX': _fx('Abilities', 'Spells', 'NightElf', 'Cyclone', 'CycloneTarget.mdl'),
    'COUNTERFX': _fx('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'),
    'HARVESTFX': _fx('Abilities', 'Spells', 'Undead', 'DarkRitual', 'DarkRitualTarget.mdl'),
    'COLLAPSEFX': _fx('Abilities', 'Spells', 'NightElf', 'Cyclone', 'CycloneTarget.mdl'),
    'SLAMFX': _fx('Abilities', 'Spells', 'Human', 'ThunderClap', 'ThunderClapCaster.mdl'),
    'EDICTFX': _fx('Abilities', 'Spells', 'Other', 'Silence', 'SilenceAreaBirth.mdl'),
    'VERDICTFX': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
    'SWEEPFX': _fx('Abilities', 'Spells', 'NightElf', 'FanOfKnives', 'FanOfKnivesCaster.mdl'),
    'LEAVEFX': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportCaster.mdl'),
    'ARRIVEFX': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportTarget.mdl'),
    'STATFX': _fx('Abilities', 'Spells', 'Other', 'Levelup', 'LevelupCaster.mdl'),
    'FIREHITFX': _fx('Abilities', 'Spells', 'Other', 'BreathOfFire', 'BreathOfFireDamage.mdl'),
    'BURNFX': _fx('Abilities', 'Spells', 'Human', 'Feedback', 'SpellBreakerAttack.mdl'),
    'REFLECTFX': _fx('Abilities', 'Spells', 'Human', 'Defend', 'DefendCaster.mdl'),
    'SAVEFX': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectTarget.mdl'),
    'STANCEFX': _fx('Abilities', 'Spells', 'Human', 'Defend', 'DefendCaster.mdl'),
    'BOONFX': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectTarget.mdl'),
    'WARNFX': _fx('Abilities', 'Spells', 'Other', 'TalkToMe', 'TalkToMe.mdl'),
    'RITUALFX': _fx('Abilities', 'Spells', 'Human', 'MassTeleport', 'MassTeleportTarget.mdl'),
}


def jass(gv, auto=True):
    import azshara
    import heroes7
    rep = {
        '@H1@': HEROES[1], '@H2@': HEROES[2], '@H3@': HEROES[3], '@H4@': HEROES[4], '@H5@': HEROES[5],
        '@R1@': RELICS[1], '@R2@': RELICS[2], '@R3@': RELICS[3], '@R4@': RELICS[4], '@SPARK@': SPARK,
        '@S1@': SIGILS[1], '@S2@': SIGILS[2], '@S3@': SIGILS[3], '@S4@': SIGILS[4],
        '@SEED@': SEED, '@WHELP@': WHELP, '@DUMMY@': heroes7.DUMMY,
        '@SIL@': SIL, '@SIL2@': SIL2, '@SLOW@': SLOW, '@SIG_USE@': SIG_USE, '@SPARK_USE@': SPARK_USE,
        '@R_USE@': R_USE,
        '@MARKER@': azshara.MARKER.replace(B1, BS),
        '@AUTO@': 'true' if auto else 'false',
    }
    for i, b in enumerate(BOONS, 1):
        rep['@B%d@' % i] = b
    nums = dict(
        FIRST=FIRST, HERALD=HERALD, REST=REST, RETRY=RETRY, CALM_R=CALM_R, CALM_MAX=CALM_MAX, WARN=WARN,
        G_STAY=G_STAY, P_STAY=P_STAY, RITUAL=RITUAL, SIG_CD=SIG_CD, SPAWN_D=SPAWN_D,
        G_HP=G_HP, G_DPS=G_DPS, P_HP=P_HP, P_DPS=P_DPS, MIN_HP=MIN_HP, NONHERO=NONHERO, CAP=CAP,
        CAP_ORDER=CAP_ORDER, CD1=CD1, CD2=CD2, CD3=CD3,
        DOGMA_WAIT=DOGMA_WAIT, DOGMA_REGEN=DOGMA_REGEN, THORN_R=THORN_R, THORN_HALF=THORN_HALF,
        THORN_PCT=THORN_PCT, THORN_CD=THORN_CD, THORN_WIND=THORN_WIND, ROOT_HERO=ROOT_HERO, ROOT_UNIT=ROOT_UNIT,
        GRASP_RANGE=GRASP_RANGE, GRASP_PCT=GRASP_PCT, GRASP_CD=GRASP_CD, GRASP_WIND=GRASP_WIND,
        GRASP_HOLD=GRASP_HOLD, SPORE_R=SPORE_R, SPORE_PCT=SPORE_PCT, SEED_D=SEED_D, SEED_HP=SEED_HP,
        SEED_TIME=SEED_TIME, SEED_HEAL=SEED_HEAL, WHELP_HP=WHELP_HP, WHELP_DMG=WHELP_DMG,
        CORE_EVERY=CORE_EVERY, FIRE_R=FIRE_R, FIRE_PCT=FIRE_PCT, FRENZY=FRENZY,
        ERUPT_RANGE=ERUPT_RANGE, ERUPT_DELAY=ERUPT_DELAY, ERUPT_R=ERUPT_R, ERUPT_PCT=ERUPT_PCT, ERUPT_CD=ERUPT_CD,
        ERUPT_WIND=ERUPT_WIND, BRAND_RANGE=BRAND_RANGE, BRAND_DELAY=BRAND_DELAY, BRAND_R=BRAND_R,
        BRAND_PCT=BRAND_PCT, BRAND_CD=BRAND_CD, BRAND_WIND=BRAND_WIND, MAEL_R=MAEL_R, MAEL_TIME=MAEL_TIME,
        MAEL_CD=MAEL_CD, PULL_STEP=PULL_STEP, SLAM_R=SLAM_R, SLAM_PCT=SLAM_PCT, CATA_RANGE=CATA_RANGE,
        CATA_DELAY=CATA_DELAY, CATA_R=CATA_R, CATA_PCT=CATA_PCT, ENRAGE=ENRAGE,
        COUNTER_R=COUNTER_R, COUNTER_TIME=COUNTER_TIME, COUNTER_CD=COUNTER_CD, COUNTER_MUL=COUNTER_MUL,
        COUNTER_CAP=COUNTER_CAP, COUNTER_STUN=COUNTER_STUN, COUNTER_TAKE=COUNTER_TAKE, EDICT_R=EDICT_R, EDICT_PCT=EDICT_PCT,
        EDICT_CD=EDICT_CD, EDICT_WIND=EDICT_WIND, CHAIN_RANGE=CHAIN_RANGE, CHAIN_TIME=CHAIN_TIME,
        CHAIN_LEASH=CHAIN_LEASH, CHAIN_CD=CHAIN_CD, CHAIN_WIND=CHAIN_WIND, VERDICT_TIME=VERDICT_TIME,
        VERDICT_R=VERDICT_R, VERDICT_PCT=VERDICT_PCT, VERDICT_STUN=VERDICT_STUN, VERDICT_CD=VERDICT_CD,
        VERDICT_TAKE=VERDICT_TAKE,
        HARVEST_R=HARVEST_R, RAISE_LIFE=RAISE_LIFE, REAP_RANGE=REAP_RANGE, REAP_DELAY=REAP_DELAY,
        REAP_MISS=REAP_MISS, REAP_MAX=REAP_MAX, REAP_CD=REAP_CD, REAP_WIND=REAP_WIND, SWEEP_R=SWEEP_R,
        SWEEP_PCT=SWEEP_PCT, SWEEP_HEAL=SWEEP_HEAL, SWEEP_CD=SWEEP_CD, SWEEP_WIND=SWEEP_WIND,
        COFFIN_RANGE=COFFIN_RANGE, COFFIN_TIME=COFFIN_TIME, COFFIN_CD=COFFIN_CD, COFFIN_WIND=COFFIN_WIND,
        FH_TIME=FH_TIME, FH_R=FH_R, FH_PCT=FH_PCT,
        SWITCH=SWITCH, LIGHT_HEAL=LIGHT_HEAL, VOID_BURN=VOID_BURN, VOID_EVERY=VOID_EVERY, VOID_RANGE=VOID_RANGE,
        VOID_PCT=VOID_PCT, PLANET_EVERY=PLANET_EVERY, PLANET_FIRST=PLANET_FIRST, PLANET_RANGE=PLANET_RANGE,
        PLANET_DELAY=PLANET_DELAY, PLANET_R=PLANET_R, PLANET_PCT=PLANET_PCT, ECHO_CD=ECHO_CD,
        ECHO_VERDICT=ECHO_VERDICT, COLLAPSE_R=COLLAPSE_R, COLLAPSE_TIME=COLLAPSE_TIME, COLLAPSE_CD=COLLAPSE_CD,
        SCALE_CD=SCALE_CD, CORE_DELAY=CORE_DELAY, CORE_R=CORE_R, CORE_DMG=CORE_DMG, CORE_DMG_LV=CORE_DMG_LV,
        SCALES_REFLECT=SCALES_REFLECT, STANCE=STANCE, THRALL_LIFE=THRALL_LIFE, B_LIGHT_R=B_LIGHT_R,
        B_LIGHT=B_LIGHT, B_VOID=B_VOID)
    for key, v in nums.items():
        rep['@%s@' % key] = _r(v)
    ints = dict(G_ARM=G_ARM, P_ARM=P_ARM, GOLD=GOLD, P_STATS=P_STATS, SEED_N=SEED_N, WHELP_N=WHELP_N,
                ERUPT_N=ERUPT_N, RAISE_MAX=RAISE_MAX, PLANET_N=PLANET_N, MISS=MISS, CORE_CHANCE=CORE_CHANCE,
                THRALL_MAX=THRALL_MAX)
    for key, v in ints.items():
        assert isinstance(v, int), key
        rep['@%s@' % key] = str(v)
    for key, v in FXS.items():
        rep['@%s@' % key] = v
    for key in ANIMS:
        i, t = _anim(gv, key)
        rep['@%s@' % key] = str(i)
        rep['@%s_T@' % key] = _r(t)
    lines = []
    for k in (1, 2, 3, 4, 5):
        lines.append('    set GV_Name[%d] = "%s"\n' % (k, _jstr(NAMES[k])))
        lines.append('    set GV_Title[%d] = "%s"\n' % (k, _jstr(TITLES[k])))
        lines.append('    set GV_Col[%d] = "%s"\n' % (k, COLORS[k]))
        lines.append('    set GV_Info[%d] = "%s"\n' % (k, _jstr(INFO[k])))
    for k in (1, 2, 3, 4):
        lines.append('    set GV_RelicName[%d] = "%s"\n' % (k, _jstr(RELIC_NAMES[k])))
    rep['@NAMES@'] = ''.join(lines)
    s = JASS
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace(k, rep[k])
    assert '@' not in s, s[s.index('@') - 80:s.index('@') + 40]
    return s


def inject(script, gv, auto=True):
    """GLOBALS before endglobals, the functions before main, GV_Init right after InitBlizzard"""
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    assert 'function main takes nothing returns nothing' in script
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    script = script.replace('\nfunction main takes nothing returns nothing',
                            '\n' + jass(gv, auto) + 'function main takes nothing returns nothing', 1)
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call GV_Init()\n', 1)
