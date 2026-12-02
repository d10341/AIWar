"""Kyrestia the Firstborne and Xavius the Nightmare Lord (object data, imported models, the script block).

apply(w3a, w3u, w3h, imp) -> (w3a, w3u, w3h, imp, files)      files = {archive path: bytes} to add to the map
inject(script, ai=True) -> script                               (the code itself is kx_code.j, globals kx_globals.j)

Kyrestia (H0KY, MapGen\\kyrestia.py) keeps her four spells and gains:
  * splash: every attack and spell of hers also hits the other enemies within SPLASH_R of the target (SPLASH of it)
  * A5K0 Guardian (innate): +GUARD_ARMOR armour while allied soldiers stand within GUARD_R of her (A5K1)
  * hero level 10: Xavius comes to test her (a Neutral Hostile copy of the hero: level 10, all spells, twice the
    attributes, hit points and mana). Beat him and she ascends: main attribute x EVO_MUL, A5K5 Divine Guardian
    (+DIVINE_ARMOR armour A5K2, +DIVINE_DAMAGE damage A5K3 within DIVINE_R; allied soldiers there are Bathed in Light:
    their attacks burn the target for BURN_PART of the hit per second for BURN_TICKS seconds)
Xavius (H0XV, MapGen\\heroes6.py) gets a new kit; the ability ids stay so the hero, the AI table and CH_Learn agree:
  * A0H1 Q Dark Possession (Carrion Swarm base, no effect of its own) - "Dark Possession" by Almia
  * A0H2 W Shadow Requiem  (Thunder Clap base, no effect)               - "Shadow Requiem" by Daffa
  * A0H3 E Nightmare Feast (passive): critical strikes on attacks and spells, +FEAST_DMG damage per terrified enemy
  * A0H4 R Dark Matter     (Channel, point)                             - "Dark Matter" by Quilnez
  * A5X0 Lord of the Night (innate): at night x NIGHT_SPD1 move / attack speed (A5X4), crit chance x NIGHT_CRIT1,
    enemies within FEAR_R are terrified (A5X2 slow aura on themselves + buff B5X0, A5X3 damage malus)
  * hero level 10: Kyrestia comes to test him. Beat her and he falls: main attribute x EVO_MUL, 1.2 x size, purple
    fire, A5X5 Eternal Night (x NIGHT_SPD2, crit x NIGHT_CRIT2, stronger terror, allied soldiers within FEAR_R are
    Corrupted: double damage, armour cut to 0 by A5XA/A5XB)
  Damage per terrified enemy: digit abilities A5XD/A5XE/A5XF.

The spells were rewritten in plain JASS from the user's downloads in ..\\Skill (read as data only). Their models are
imported from those maps when the folder is there; without it the spells fall back on built-in models.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import w3a
import w3o

KY, XV = 'H0KY', 'H0XV'
G = '|cff40ff40%s|r'          # green number
Y = '|cffffcc00%s|r'
P = '|cffb070ff%s|r'          # purple
BTN = 'ReplaceableTextures\\CommandButtons\\BTN%s.blp'
PAS = 'ReplaceableTextures\\PassiveButtons\\PASBTN%s.blp'

# --------------------------------------------------------------------------- numbers (tooltips and code share them)
SPLASH = 0.5                  # Kyrestia: part of the damage that splashes
SPLASH_R = 250.0
SPLASH_MAX = 10               # enemies hit by one splash at most
GUARD_R, GUARD_ARMOR = 700.0, 2
DIVINE_R, DIVINE_ARMOR, DIVINE_DAMAGE = 1000.0, 5, 2
BURN_PART, BURN_TICKS = 0.20, 3
EVO_MUL = 1.3                 # main attribute after the trial (both heroes)
XV_SCALE = 1.2

# 2026-12-02 (2nd pass, user: 'Xavius is still too strong - too much damage, too wide'): every area and number below
# was cut again; the old value is in the comment.
FEAR_R = 900.0                # Lord of the Night / Eternal Night: terror and Corrupted range (was 2000)
TERROR = ((0.20, 1), (0.30, 2))          # (slower move and attack, less damage): normal, Eternal Night
NIGHT_SPD1, NIGHT_SPD2 = 1.25, 1.5             # was 1.5 / 2.0
NIGHT_CRIT1, NIGHT_CRIT2 = 2.0, 3.0             # attacks only; was 3 / 5
MAX_UNIT_SPEED = 700          # gameplay constant (default 522), so that Eternal Night's x2 is not cut off
CRIT_CHANCE = (0.08, 0.12, 0.16)         # Nightmare Feast by level
CRIT_MUL = (1.75, 2.0, 2.25)                     # was 2 / 2.25 / 2.5
FEAST_DMG = 2

# Q Dark Possession
# 2026-12-02, user: 'Xavius's custom spells hit far too hard - bring them in line with the rest'. Per target and cast
# now about a Blizzard hero's spell of the same level (Q ~100/190/300, W ~100/180/260 for a typical 8 waves, R ~700
# in all); before: Q up to 2500, W up to 2400, R up to ~5400 on one target.
DP_DMG = (3, 4, 5)            # per second to every enemy in the orb, for every ally in it (was 15/20/25, then 4/5/6)
DP_MANA = (4, 6, 8)           # per second to every ally in the orb, for every enemy in it (was 10 / 15 / 20)
DP_DUR = (5.0, 7.5, 10.0)
DP_R0, DP_GROW, DP_CAP = 300.0, 20.0, 5      # radius 300 growing 20/s (was 500 + 50/s); at most 5 counted (was 10)
DP_COST, DP_CD, DP_RANGE = (100, 110, 120), (14, 13, 12), 900.0
# W Shadow Requiem
SR_WAVES, SR_DMG = 8, (6, 10, 14)            # per wave (was 20 waves of 40/80/120, then 12/22/32, then 12 of 10/16/22)
SR_W0, SR_W1, SR_RANGE, SR_SPEED, SR_SPIN = 80.0, 150.0, 450.0, 700.0, 360.0    # was 125 -> 350 wide, 1000 far; then 100 -> 200, 600
SR_FEAR, FEAR_CAP = 0.4, 2.0                      # was 0.9 per wave, 6 s at most; then 0.6, 3
SR_COST, SR_CD = (125, 140, 155), (20, 20, 20)       # cooldown was 16
# R Dark Matter
DM_DUR, DM_AOE, DM_DMG, DM_DELAY = 10.0, 300.0, 10, 0.5   # 10 s, 300 wide, 10 per particle: ~40 particles, ~400 in all (was 15 s, 400, 90 then 12)
DM_PULL = 480.0               # units per second at the centre
DM_SPIN = 2.88                # radians per second
DM_PSPEED = 160.0
DM_COST, DM_CD, DM_RANGE = 200, 120.0, 800.0
FAST = 0.04                   # period of the spell timer in kx_code.j

# --------------------------------------------------------------------------- the user's spell maps
SKILL = os.path.join(os.path.dirname(HERE), 'Skill')
DP_MAP = os.path.join(SKILL, 'Dark Possession v1.0', 'Dark Possession v1.0.w3x')
DM_MAP = os.path.join(SKILL, 'Dark Matter v2.1', 'Dark Matter v2.1.w3x')
IMP = 'war3mapImported\\KX\\'
RENAME = {'Textures\\Blue_Glow2.blp': IMP + 'Blue_Glow2.blp', 'Textures\\ring.blp': IMP + 'ring.blp'}
# (path in our map, source map, path in the source map, is a model)
FILES = [
    (IMP + 'BlackHoleSpell.mdx', DP_MAP, 'war3mapImported\\BlackHoleSpell.mdx', True),
    (IMP + 'BlackHole.mdx', DM_MAP, 'war3mapImported\\BlackHole.mdx', True),
    (IMP + 'DeathWave.mdx', DM_MAP, 'war3mapImported\\DeathWave.mdx', True),
    (IMP + 'Blue_Glow2.blp', DM_MAP, 'Textures\\Blue_Glow2.blp', False),
    (IMP + 'ring.blp', DM_MAP, 'Textures\\ring.blp', False),
    ('ReplaceableTextures\\CommandButtons\\BTN_EyeOfShadows.blp', DM_MAP,
     'ReplaceableTextures\\CommandButtons\\BTN_EyeOfShadows.blp', False),
    ('ReplaceableTextures\\CommandButtonsDisabled\\DISBTN_EyeOfShadows.blp', DM_MAP,
     'ReplaceableTextures\\CommandButtonsDisabled\\DISBTN_EyeOfShadows.blp', False),
]
OWN = {'DP_ORB': IMP + 'BlackHoleSpell.mdl', 'DM_ORB': IMP + 'BlackHole.mdl', 'DM_SWIRL': IMP + 'DeathWave.mdl',
       'DM_ICON': 'ReplaceableTextures\\CommandButtons\\BTN_EyeOfShadows.blp'}
BUILTIN = {'DP_ORB': 'Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl',
           'DM_ORB': 'Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl',
           'DM_SWIRL': 'Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl',
           'DM_ICON': BTN % 'DarkSummoning'}


ASSETS = os.path.join(HERE, 'assets')   # copies of FILES tracked by git (vendor_assets.py), so ..\\Skill is not needed


def asset_path(arc):
    """assets\\<path in our map>: the raw file, before retexture()"""
    return os.path.join(ASSETS, *arc.split('\\'))


def have_assets():
    return all(os.path.isfile(asset_path(arc)) for arc, _, _, _ in FILES)


def have_maps():
    return os.path.isfile(DP_MAP) and os.path.isfile(DM_MAP)


# def have_files():
#     return os.path.isfile(DP_MAP) and os.path.isfile(DM_MAP)
def have_files():
    return have_assets() or have_maps()


def art(key):
    return (OWN if have_files() else BUILTIN)[key]


def retexture(mdx, renames):
    """point the TEXS entries of an MDX model at new paths (each entry: replaceable id, 260-byte name, flags)"""
    assert mdx[:4] == b'MDLX'
    b = bytearray(mdx)
    pos = 4
    while pos + 8 <= len(b):
        tag, size = bytes(b[pos:pos + 4]), struct.unpack_from('<I', b, pos + 4)[0]
        if tag == b'TEXS':
            for k in range(size // 268):
                f = pos + 8 + k * 268 + 4
                name = bytes(b[f:f + 260]).split(b'\0')[0].decode('latin1')
                for old, new in renames.items():
                    if name.lower() == old.lower():
                        nb = new.encode('latin1')
                        assert len(nb) < 260
                        b[f:f + 260] = nb + b'\0' * (260 - len(nb))
        pos += 8 + size
    return bytes(b)


def files():
    """the imported files: from assets\\ (tracked), else read out of the user's spell maps in ..\\Skill"""
    if not have_files():
        return {}
    if have_assets():
        out = {}
        for arc, src, inner, model in FILES:
            with open(asset_path(arc), 'rb') as fh:
                d = fh.read()
            out[arc] = retexture(d, RENAME) if model else d
        return out
    from mpq import MPQ
    maps = {}
    out = {}
    for arc, src, inner, model in FILES:
        if src not in maps:
            maps[src] = MPQ(src)
        d = maps[src].read(inner)
        out[arc] = retexture(d, RENAME) if model else d
    for m in maps.values():
        m.f.close()
    return out


# --------------------------------------------------------------------------- tooltips
def guardian_text():
    return ('Passive. Kyrestia\'s attacks and spells splash: every other enemy within %s of the target takes %s of the '
            'damage (spell splash reaches a unit at most twice a second). While allied soldiers (not heroes) stand '
            'within %s of her she gains %s armor.'
            % (G % int(SPLASH_R), G % ('%d%%' % int(SPLASH * 100)), G % int(GUARD_R), G % ('+%d' % GUARD_ARMOR)))


def divine_text():
    return ('Passive. Attacks and spells splash (%s of the damage within %s). While allied soldiers stand within %s of '
            'Kyrestia she gains %s armor and %s damage, and every allied soldier there is %s: its attacks set the target '
            'ablaze for %s of the hit per second for %s seconds. Her main attribute is %s higher.'
            % (G % ('%d%%' % int(SPLASH * 100)), G % int(SPLASH_R), G % int(DIVINE_R), G % ('+%d' % DIVINE_ARMOR),
               G % ('+%d' % DIVINE_DAMAGE), Y % 'Bathed in Light', G % ('%d%%' % int(BURN_PART * 100)),
               G % BURN_TICKS, G % ('%d%%' % round((EVO_MUL - 1) * 100))))


def night_text():
    (s1, d1) = TERROR[0]
    return ('Passive. At night Xavius moves and attacks %s faster and his attacks crit %s as often. Every enemy '
            'hero and unit within %s of him is %s: %s slower movement and attack, %s damage.'
            % (G % ('x%g' % NIGHT_SPD1), G % ('x%d' % NIGHT_CRIT1), G % int(FEAR_R), P % 'terrified',
               G % ('%d%%' % int(s1 * 100)), G % ('-%d' % d1)))


def eternal_text():
    (s2, d2) = TERROR[1]
    return ('Passive. At night Xavius moves and attacks %s faster and his attacks crit %s as often. Every enemy '
            'within %s is %s: %s slower, %s damage. Every allied soldier there (not heroes; yours and your allies\') is '
            '%s: %s damage, but its armor drops to %s. His main attribute is %s higher.'
            % (G % ('x%g' % NIGHT_SPD2), G % ('x%d' % NIGHT_CRIT2), G % int(FEAR_R), P % 'terrified',
               G % ('%d%%' % int(s2 * 100)), G % ('-%d' % d2), P % 'Corrupted', G % 'double', G % 0,
               G % ('%d%%' % round((EVO_MUL - 1) * 100))))


def dp_text(lv):
    i = lv - 1
    return ('Conjures an orb of dark energy at the target point for %s seconds. Its area starts at %s and grows by %s '
            'per second. Every enemy inside takes %s damage per second for every ally inside, and every ally inside '
            'regains %s mana per second for every enemy inside (up to %s units counted on each side).'
            '|n|n%s %d seconds.'
            % (G % ('%g' % DP_DUR[i]), G % int(DP_R0), G % int(DP_GROW), G % DP_DMG[i], G % DP_MANA[i], G % DP_CAP,
               Y % 'Cooldown:', DP_CD[i]))


def sr_text(lv):
    i = lv - 1
    return ('Unleashes %s shadow waves that spin outwards to %s range. Each wave deals %s damage to every enemy it '
            'touches (once per wave - enemies close to Xavius are caught by many waves) and fears it for %s seconds; '
            'the fear stacks (up to %s seconds) - the feared unit runs about. The waves widen from %s to %s.'
            '|n|n%s %d seconds.'
            % (G % SR_WAVES, G % int(SR_RANGE), G % SR_DMG[i], G % ('%g' % SR_FEAR), G % ('%g' % FEAR_CAP),
               G % int(SR_W0), G % int(SR_W1), Y % 'Cooldown:', SR_CD[i]))


def feast_text(lv):
    i = lv - 1
    return ('Passive. Xavius\'s attacks and spells have a %s chance to deal %s damage (for attacks the chance is %s at night '
            'under Lord of the Night, %s under Eternal Night; spells keep the base chance). He also deals %s damage for every terrified enemy within '
            '%s (terrified by the night or feared by Shadow Requiem).'
            % (G % ('%d%%' % round(CRIT_CHANCE[i] * 100)), G % ('x%g' % CRIT_MUL[i]),
               G % ('%d%%' % round(CRIT_CHANCE[i] * 100 * NIGHT_CRIT1)),
               G % ('%d%%' % round(CRIT_CHANCE[i] * 100 * NIGHT_CRIT2)), G % ('+%d' % FEAST_DMG), G % int(FEAR_R)))


def dm_text():
    return ('Summons a dark matter at the target point for %s seconds. It pulls every enemy within %s onto itself '
            'and releases dark particles at the captured units: each one deals %s damage.|n|n%s %d seconds.'
            % (G % ('%g' % DM_DUR), G % int(DM_AOE), G % DM_DMG, Y % 'Cooldown:', int(DM_CD)))


def ky_tub():
    return ('Kyrestia the Firstborne, Archon of the ascended. A melee hero whose holy power grows with her intelligence; '
            'her attacks and spells splash onto nearby enemies.|n|nGuardian (innate): +%d armor while allied soldiers '
            'stand near her.|n|nAt level 10 Xavius the Nightmare Lord comes to test her with twice his level-10 power '
            'and his full kit. Beat him and she ascends: main attribute x%g, Divine Guardian (+%d armor, +%d damage, '
            'her soldiers Bathed in Light set their targets ablaze).|n|nSpells (Forbidden Spell Pack by -Berz-): '
            'Hammers Wrath, Silent Shout, Blessed Hammer and Gods Blessing (ultimate).'
            % (GUARD_ARMOR, EVO_MUL, DIVINE_ARMOR, DIVINE_DAMAGE))


def xv_tub():
    return ('Lord Xavius, the first satyr and master of the Emerald Nightmare. At night he hunts: faster, deadlier, '
            'and every enemy around him is terrified.|n|nLord of the Night (innate): at night x%g speed, x%d critical '
            'chance, enemies within %d are terrified (%d%% slower, -%d damage).|n|nAt level 10 Kyrestia the Firstborne '
            'comes to test him with twice her level-10 power and her full kit. Beat her and he falls: main attribute '
            'x%g, a larger, darker body wreathed in purple fire, Eternal Night (x%g speed, x%d critical chance, '
            'stronger terror, allied soldiers Corrupted: double damage, no armor).|n|nSpells: Dark Possession (Almia), '
            'Shadow Requiem (Daffa), Nightmare Feast and Dark Matter (Quilnez, ultimate).'
            % (NIGHT_SPD1, NIGHT_CRIT1, FEAR_R, TERROR[0][0] * 100, TERROR[0][1], EVO_MUL, NIGHT_SPD2, NIGHT_CRIT2))


# --------------------------------------------------------------------------- war3map.w3a
def _hidden(recs, oid, base, name, levels, fields):
    """an item ability the code adds and removes; fields = [(fid, type, ptr, [value per level])]"""
    mods = [('anam', 3, 0, 0, name), ('alev', 0, 0, 0, levels), ('aher', 0, 0, 0, 0)]
    for fid, typ, ptr, vals in fields:
        mods += [(fid, typ, lv, ptr, vals[lv - 1]) for lv in range(1, levels + 1)]
    w3a.new_ability(recs, oid, base, mods)


def _innate(recs, oid, name, icon, text):
    """a passive on the command card (no effect of its own: kx_code.j does the work)"""
    w3a.new_ability(recs, oid, 'AId1', [
        ('anam', 3, 0, 0, name), ('alev', 0, 0, 0, 1), ('aher', 0, 0, 0, 0),
        ('aart', 3, 0, 0, icon), ('arar', 3, 0, 0, icon), ('abpx', 0, 0, 0, 1), ('abpy', 0, 0, 0, 1),
        ('atp1', 3, 1, 0, name), ('aub1', 3, 1, 0, text), ('Idef', 0, 1, 1, 0)])


def _spell(recs, oid, base, slot, hotkey, name, icon, levels, req, learn, tips, per_level, fixed, research=None):
    """a hero spell from scratch; per_level = [(fid, type, ptr, [values])], fixed = [(fid, type, value)] (level 0)"""
    m = [['anam', 3, 0, 0, name], ['ahky', 3, 0, 0, hotkey], ['arhk', 3, 0, 0, hotkey],
         ['abpx', 0, 0, 0, slot], ['abpy', 0, 0, 0, 2], ['arpx', 0, 0, 0, slot], ['arpy', 0, 0, 0, 0],
         ['alev', 0, 0, 0, levels], ['aher', 0, 0, 0, 1], ['arlv', 0, 0, 0, req], ['alsk', 0, 0, 0, 2],
         ['aart', 3, 0, 0, icon], ['arar', 3, 0, 0, research or icon],
         ['aret', 3, 0, 0, 'Learn %s [%s] - [%s]' % (name, Y % hotkey, Y % 'Level %d')], ['arut', 3, 0, 0, learn]]
    m += [[f, t, 0, 0, v] for f, t, v in fixed]
    for lv in range(1, levels + 1):
        m += [['atp1', 3, lv, 0, '%s [%s] - [%s]' % (name, Y % hotkey, Y % ('Level %d' % lv))],
              ['aub1', 3, lv, 0, tips[lv - 1]]]
        m += [[f, t, lv, p, vals[lv - 1]] for f, t, p, vals in per_level]
    r = recs[oid]
    e = oid.encode('latin-1')
    r['base'] = base
    r['mods'] = [x + [e] for x in m]


def abilities(recs):
    # Kyrestia
    _innate(recs, 'A5K0', 'Guardian', PAS % 'Devotion', guardian_text())
    _innate(recs, 'A5K5', 'Divine Guardian', BTN % 'InnerFire', divine_text())
    _hidden(recs, 'A5K1', 'AId1', 'Guardian (armor)', 1, [('Idef', 0, 1, [GUARD_ARMOR])])
    _hidden(recs, 'A5K2', 'AId1', 'Divine Guardian (armor)', 1, [('Idef', 0, 1, [DIVINE_ARMOR])])
    _hidden(recs, 'A5K3', 'AItc', 'Divine Guardian (damage)', 1, [('Iatt', 0, 1, [DIVINE_DAMAGE])])
    # Xavius: the four spells (ids kept)
    _spell(recs, 'A0H1', 'AUcs', 0, 'Q', 'Dark Possession', BTN % 'Possession', 3, 1,
           'An orb of dark energy possesses every unit in its growing area: enemies bleed for every ally, allies gain '
           'mana for every enemy.', [dp_text(lv) for lv in (1, 2, 3)],
           [('amcs', 0, 0, list(DP_COST)), ('acdn', 2, 0, [float(c) for c in DP_CD]), ('aran', 2, 0, [DP_RANGE] * 3),
            ('aare', 2, 0, [1.0] * 3), ('Ucs1', 2, 1, [0.0] * 3), ('Ucs2', 2, 2, [0.0] * 3), ('Ucs4', 2, 4, [1.0] * 3)],
           [('amat', 3, ''), ('asat', 3, ''), ('aani', 3, 'spell')])
    _spell(recs, 'A0H2', 'AHtc', 1, 'W', 'Shadow Requiem', BTN % 'Curse', 3, 1,
           'Shadow waves spin out of Xavius, damaging and fearing every enemy they touch.',
           [sr_text(lv) for lv in (1, 2, 3)],
           [('amcs', 0, 0, list(SR_COST)), ('acdn', 2, 0, [float(c) for c in SR_CD]), ('Htc1', 2, 1, [0.0] * 3),
            ('Htc3', 2, 3, [0.0] * 3), ('Htc4', 2, 4, [0.0] * 3), ('aare', 2, 0, [1.0] * 3),
            ('adur', 2, 0, [0.01] * 3), ('ahdu', 2, 0, [0.01] * 3)],
           [('acat', 3, '')])
    _spell(recs, 'A0H3', 'AId1', 2, 'E', 'Nightmare Feast', PAS % 'CriticalStrike', 3, 1,
           'Xavius strikes critically with attacks and spells, and feeds on the terror around him.',
           [feast_text(lv) for lv in (1, 2, 3)], [('Idef', 0, 1, [0, 0, 0])], [], BTN % 'CriticalStrike')
    _spell(recs, 'A0H4', 'ANcl', 3, 'R', 'Dark Matter', art('DM_ICON'), 1, 6,
           'A dark matter pulls the enemies in and shreds them with dark particles.', [dm_text()],
           [('amcs', 0, 0, [DM_COST]), ('acdn', 2, 0, [DM_CD]), ('aran', 2, 0, [DM_RANGE]), ('aare', 2, 0, [DM_AOE]),
            ('Ncl1', 2, 1, [0.0]), ('Ncl2', 0, 2, [2]), ('Ncl3', 0, 3, [3]), ('Ncl5', 0, 5, [0]),
            ('adur', 2, 0, [0.0]), ('ahdu', 2, 0, [0.0])],
           [('aani', 3, 'spell'), ('acat', 3, ''), ('aeat', 3, ''), ('atat', 3, '')])
    # Xavius: the night
    _innate(recs, 'A5X0', 'Lord of the Night', PAS % 'Ultravision', night_text())
    _innate(recs, 'A5X5', 'Eternal Night', BTN % 'Doom', eternal_text())
    # terrified: an aura that only touches its own bearer (negative Endurance Aura), button hidden
    w3a.new_ability(recs, 'A5X2', 'AOae', [
        ('anam', 3, 0, 0, 'Terrified (slow)'), ('alev', 0, 0, 0, 2), ('aher', 0, 0, 0, 0),
        ('abpx', 0, 0, 0, 0), ('abpy', 0, 0, 0, -11), ('aart', 3, 0, 0, BTN % 'HowlOfTerror'), ('atat', 3, 0, 0, '')]
        + [m for lv in (1, 2) for m in (
            ('Oae1', 2, lv, 1, -TERROR[lv - 1][0]), ('Oae2', 2, lv, 2, -TERROR[lv - 1][0]),
            ('aare', 2, lv, 0, 10.0), ('atar', 3, lv, 0, 'air,ground,self,vulnerable,invulnerable'),
            ('abuf', 3, lv, 0, 'B5X0'))])
    _hidden(recs, 'A5X3', 'AItc', 'Terrified (damage)', 2, [('Iatt', 0, 1, [-TERROR[0][1], -TERROR[1][1]])])
    _hidden(recs, 'A5X4', 'AIsx', 'Lord of the Night (attack speed)', 2,
            [('Isx1', 2, 1, [NIGHT_SPD1 - 1.0, NIGHT_SPD2 - 1.0])])
    for oid, step in (('A5XA', 1), ('A5XB', 10)):
        _hidden(recs, oid, 'AId1', 'Corrupted (armor x%d)' % step, 10, [('Idef', 0, 1, [-(lv - 1) * step for lv in range(1, 11)])])
    for oid, step in (('A5XD', 1), ('A5XE', 10), ('A5XF', 100)):
        _hidden(recs, oid, 'AItc', 'Nightmare Feast (damage x%d)' % step, 10, [('Iatt', 0, 1, [(lv - 1) * step for lv in range(1, 11)])])


def buffs(recs):
    w3o.new_object(recs, 'B5X0', 'BOae', [
        ('fnam', 3, 'Terrified'), ('ftip', 3, 'Terrified'),
        ('fube', 3, 'This unit is terrified by the night of Xavius; it moves and attacks slower and deals less damage.'),
        ('fart', 3, BTN % 'HowlOfTerror'), ('ftat', 3, 'Abilities\\Spells\\Other\\HowlOfTerror\\HowlTarget.mdl'),
        ('fta0', 3, 'overhead')])


def units(recs):
    w3o.set_field(recs, KY, 'uabi', 3, 'AInv,A5K0')
    w3o.set_field(recs, KY, 'utub', 3, ky_tub())
    w3o.set_field(recs, XV, 'uabi', 3, 'AInv,A5X0')
    w3o.set_field(recs, XV, 'utub', 3, xv_tub())


# --------------------------------------------------------------------------- war3map.imp
def imp_add(imp, path):
    """append one entry to the World Editor import list (version 1, 13 = custom path)"""
    ver, n = struct.unpack_from('<ii', imp, 0)
    assert ver == 1, ver
    entry = b'\x0d' + path.encode('latin1') + b'\0'
    if entry in imp:
        return imp
    return struct.pack('<ii', ver, n + 1) + imp[8:] + entry


# --------------------------------------------------------------------------- the script
def jass_data():
    L = ['function KX_Data takes nothing returns nothing\n']
    for lv in (1, 2, 3):
        i = lv - 1
        L.append('    set KX_CCh[%d] = %.3f\n    set KX_CMul[%d] = %.3f\n' % (lv, CRIT_CHANCE[i], lv, CRIT_MUL[i]))
        L.append('    set KX_DPDmg[%d] = %.1f\n    set KX_DPMana[%d] = %.1f\n    set KX_DPDur[%d] = %.2f\n'
                 % (lv, DP_DMG[i], lv, DP_MANA[i], lv, DP_DUR[i]))
        L.append('    set KX_SRDmg[%d] = %.1f\n' % (lv, SR_DMG[i]))
    L.append('endfunction\n\n')
    return ''.join(L)


def jass():
    s = open(os.path.join(HERE, 'kx_code.j'), encoding='utf-8').read()
    esc = lambda p: p.replace('\\', '\\\\')
    own = have_files()
    step = SR_SPEED * FAST
    rep = {
        'DATA': jass_data(), 'KY': KY, 'XV': XV,
        'SPLASH': '%.3f' % SPLASH, 'SPLASH_R': '%.1f' % SPLASH_R, 'SPLASH_MAX': '%d' % SPLASH_MAX,
        'GUARD_R': '%.1f' % GUARD_R, 'DIVINE_R': '%.1f' % DIVINE_R,
        'BURN_PART': '%.3f' % BURN_PART, 'BURN_TICKS': '%d' % BURN_TICKS,
        'EVO_EXTRA': '%.3f' % (EVO_MUL - 1.0), 'XV_SCALE': '%.3f' % XV_SCALE,
        'FEAR_R': '%.1f' % FEAR_R, 'NIGHT_SPD1': '%.3f' % NIGHT_SPD1, 'NIGHT_SPD2': '%.3f' % NIGHT_SPD2,
        'NIGHT_CRIT1': '%.3f' % NIGHT_CRIT1, 'NIGHT_CRIT2': '%.3f' % NIGHT_CRIT2, 'FEAST_DMG': '%d' % FEAST_DMG,
        'DP_ORB': esc(art('DP_ORB')), 'DP_SCALE': '%.2f' % (1.0 if own else 2.5), 'DP_H': '200.0',
        'DP_R0': '%.1f' % DP_R0, 'DP_GROW': '%.1f' % DP_GROW, 'DP_CAP': '%d' % DP_CAP,
        'SR_WAVES': '%d' % SR_WAVES, 'SR_W0': '%.1f' % SR_W0, 'SR_RANGE': '%.1f' % SR_RANGE,
        'SR_STEP': '%.3f' % step, 'SR_GROW': '%.4f' % ((SR_W1 - SR_W0) / SR_RANGE * step),
        'SR_TURN': '%.3f' % (SR_SPIN * FAST), 'SR_FEAR': '%.2f' % SR_FEAR, 'FEAR_CAP': '%.1f' % FEAR_CAP,
        'SR_SFX': esc('Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl'),
        'DM_ORB': esc(art('DM_ORB')), 'DM_OSCALE': '1.00', 'DM_SWIRL': esc(art('DM_SWIRL')),
        'DM_DUR': '%.1f' % DM_DUR, 'DM_AOE': '%.1f' % DM_AOE, 'DM_DMG': '%.1f' % DM_DMG, 'DM_DELAY': '%.2f' % DM_DELAY,
        'DM_POW': '%.3f' % (DM_PULL * FAST), 'DM_ROT': '%.4f' % (DM_SPIN * FAST), 'DM_PSPD': '%.3f' % (DM_PSPEED * FAST),
        'DM_PSCALE': '0.50',
    }
    for k, v in rep.items():
        s = s.replace('@%s@' % k, v)
    assert '@' not in s, s[max(0, s.index('@') - 60):s.index('@') + 60]
    return s


def patch_ai(j):
    """the computers' spell table (CH_Data): W is now a no-target cast, R a point spell (Channel)"""
    def sub1(s, old, new):
        assert s.count(old) == 1, ('kx ai anchor', s.count(old), old[:60])
        return s.replace(old, new, 1)
    j = sub1(j, '    set chOrd[56] = "frostnova"\n    set chKind[56] = 2\n    set chRng[56] = 600.0\n',
             '    set chOrd[56] = "thunderclap"\n    set chKind[56] = 1\n    set chRng[56] = 450.0\n')
    j = sub1(j, '    set chOrd[58] = "doom"\n    set chKind[58] = 2\n    set chRng[58] = 700.0\n',
             '    set chOrd[58] = "channel"\n    set chKind[58] = 3\n    set chRng[58] = 800.0\n')
    return j


def inject(script, ai=True):
    """globals, code, the KX_Init() call and the new spell dispatch, into a script that already has the Varian block.
    The script must use '\\n' line endings."""
    def sub1(s, old, new):
        assert s.count(old) == 1, ('kx anchor', s.count(old), old[:60])
        return s.replace(old, new, 1)
    assert 'function KX_Init' not in script, 'already patched'
    glob = open(os.path.join(HERE, 'kx_globals.j'), encoding='utf-8').read()
    script = sub1(script, '\nendglobals\n', '\n' + glob + 'endglobals\n')
    script = sub1(script, '\nfunction VR_Init takes nothing returns nothing\n',
                  '\n' + jass() + '\nfunction VR_Init takes nothing returns nothing\n')
    script = sub1(script, '    call VW_Init()\n', '    call VW_Init()\n    call KX_Init()\n')
    # Xavius's old Nightmare Blades / Link of Horror: their code stays, nothing calls it any more
    script = sub1(script, "    if id == 'A0H1' then\n        call XV_Blades()\n    elseif id == 'A0H2' then\n"
                          "        call XV_Link()\n    elseif ", '    if ')
    if ai:
        script = patch_ai(script)
    return script


def apply(w3a_bytes, w3u_bytes, w3h_bytes, imp_bytes):
    ab = w3a.parse(w3a_bytes)
    abilities(ab)
    ur = w3o.parse(w3u_bytes)
    units(ur)
    hr = w3o.parse(w3h_bytes)
    buffs(hr)
    add = files()
    imp = imp_bytes
    for path in add:
        imp = imp_add(imp, path)
    return w3a.write(ab), w3o.write(ur), w3o.write(hr), imp, add


if __name__ == '__main__':
    from mpq import MPQ
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(HERE), 'backup_before_aiw', '(12)GreatRiver_6v6_AI.w3x')
    m = MPQ(src)
    a, u, h, i, f = apply(m.read('war3map.w3a'), m.read('war3map.w3u'), m.read('war3map.w3h'), m.read('war3map.imp'))
    print('w3a %d  w3u %d  w3h %d  imp %d  files %s' % (len(a), len(u), len(h), len(i), sorted(f)))
    print(jass()[:400])
