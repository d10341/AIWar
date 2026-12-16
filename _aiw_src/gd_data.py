"""Prince Keleseth (H0KL) with Gul'dan's kit (2026-12-02): the user's Gul'dan design given to Keleseth, who keeps his
name, title, model, icon and voice. The code still uses the GD_ prefix ("Gul'dan kit").

apply(w3a, w3u) -> (w3a, w3u)          object data (war3map.w3a abilities, war3map.w3u units)
inject(script, ai=True) -> script      the code (gd_code.j, globals gd_globals.j); the old Keleseth triggers are cut off

The ability ids stay (A0P1..A0P4), so the hero's learn list, the Hall of the Dead and the AI table (CH_Data) stay valid:
  * A0P1 Q Fel Sacrifice   (Channel base, order darkritual; Dark Ritual took undead only): kill any of your non-hero units, Gul'dan regains
                           FS_PART of its remaining life as life AND mana
  * A0P2 W Fel Flame       (Flame Strike base, no damage / art of its own): a green fireball, FF_DMG damage in FF_AOE;
                           +FF_BONUS per allied soldier within FF_ALLY_R of Gul'dan (at most FF_MAXN)
  * A0P3 E Demonic Pact    (passive, Evasion base at 0%): an allied unit (own or an ally's, not a hero / building)
                           dying within DP_R gives a Fel stack (cap DP_CAP); a stack = +DP_DMG damage (A5G1) and +DP_RES
                           spell resistance (A5G2); after DP_HOLD seconds without a death nearby the stacks fade, one
                           every DP_STEP seconds
  * A0P4 R Skull of Gul'dan (Channel base, no target): the SK_N nearest soldiers of Gul'dan's owner within SK_R (no
                           summons, workers, machines) become demons for SK_DUR seconds by their level: Imp n5G1,
                           Felguard n5G2, Infernal n5G3. Allies' soldiers are left alone (an AI Gul'dan would otherwise
                           eat a human ally's army). The cast is cancelled before its cost when nobody can be taken.
  * A5G3 Betrayer (innate, creep Evasion at 0% for the icon): allied units and heroes within BT_R get x BT_X critical
                           strike chance and + BT_ADD critical multiplier, both x BT_ELF against night elves. Done by
                           rewriting the attacker's critical strike abilities (CRIT_ABILS) when an attack starts, and
                           in Xavius's code critical strikes (KX_OnDamage); units without a critical strike get nothing.
("Gul'dan" in the lines above = the hero H0KL.)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import w3a
import w3o

HERO = 'H0KL'
IMP, FELG, INF = 'n5G1', 'n5G2', 'n5G3'
DMG_AB, RES_AB = 'A5G1', 'A5G2'
BT_AB = 'A5G3'                # Betrayer (innate)
G = '|cff40ff40%s|r'          # green number
Y = '|cffffcc00%s|r'
BTN = 'ReplaceableTextures\\CommandButtons\\BTN%s.blp'
PAS = 'ReplaceableTextures\\PassiveButtons\\PASBTN%s.blp'

# --------------------------------------------------------------------------- numbers (tooltips and code share them)
# Q Fel Sacrifice
# (2026-12-02, second pass: every number raised at the user's request; first pass in the comments)
# 2026-12-05 third pass (user: 'Keleseth much stronger, every skill buffed hard'): previous values in the comments
FS_PART = (1.00, 1.30, 1.60)          # was 0.60 / 0.80 / 1.00
FS_BLAST, FS_BLAST_R = 0.5, 400.0     # new: the victim bursts, half of the gain as damage to enemies around it
FS_COST, FS_CD, FS_RANGE = 25, 6.0, 900.0      # cooldown was 9, range 800
# W Fel Flame
FF_DMG = (200, 340, 480)              # was 120 / 220 / 330
FF_BONUS, FF_MAXN, FF_ALLY_R = 0.20, 6, 800.0  # was +15% per soldier, 5, within 700
FF_AOE = 400.0                        # was 300
FF_COST, FF_CD, FF_RANGE = (100, 110, 120), 6.0, 1000.0  # cooldown was 7, range 900
FF_SPEED = 1100.0             # fireball speed
# E Demonic Pact
DP_R = 1200.0                         # was 1000
DP_CAP = (20, 30, 40)                 # was 15 / 22 / 30
DP_DMG, DP_RES = 4, 0.015             # was 3 / 1%
DP_HOLD, DP_STEP = 60.0, 1.0          # hold was 45
# R Skull of Gul'dan
SK_N, SK_R, SK_DUR = 12, 1000.0, 60.0  # was 8 soldiers, 800 range, 60 seconds; 75 s for a while on 2026-12-05,
                                       # cut to 30 s with the 33 s cooldown (user: short cooldown + tanky + long life = unbalanced),
                                       # then doubled back to 60 s the same day (user)
SK_COST, SK_CD = 150, 33.0            # cooldown was 100 (2026-12-05 user: a third), before that 120
# new: no soldier to take -> he sacrifices SK_BLOOD of his own maximum life (never below 1) for an Infernal and two
# Felguards
SK_BLOOD = 0.30
# Keleseth's level-10 trial (MapGen kiljaeden.py, 2026-12-09, hero upgrade batch 6c): the Fel Prince (KJ_Won[player])
# takes KJ_SK_MORE more soldiers with the Skull and its demons live KJ_SK_DUR2 s; the Sigil of Kil'jaeden (KJ_TROPHY)
# carried: Fel Flame x (1 + KJ_FF).  kiljaeden.py has the same numbers (SK_MORE, SK_DUR2, TR_FF, TROPHY).
KJ_SK_MORE, KJ_SK_DUR2, KJ_FF, KJ_TROPHY = 4, 90.0, 0.25, 'I1J1'
SK_TIER = (2, 4)              # unit level <= 2: Imp, <= 4: Felguard, higher: Infernal
FAST = 0.04                   # period of the fireball timer in gd_code.j
# Betrayer (innate): allied units and heroes within BT_R get x BT_X critical strike chance and + BT_ADD critical
# multiplier; against night elves (unit race or owner race) both bonuses are x BT_ELF (x4 chance, +0.6)
BT_R, BT_X, BT_ADD, BT_ELF = 1200.0, 2.0, 0.30, 2.0
# every critical strike ability (Ocr1 chance / Ocr2 multiplier) a unit in these maps can carry; apply() checks the
# map's w3a so that a new one cannot be missed. Xavius's critical strikes are code (KX_OnDamage), patched in inject().
CRIT_BASES = ('AOcr', 'ACct', 'ANdb')
CRIT_ABILS = ('AOcr', 'ACct', 'A0R2', 'A3S1', 'A3S2', 'A3S3', 'A0B6',  # A0B6: Anayel's hidden crit (2026-12-06)
              'A7L1',    # Deathwing's Lust, Fatal Embrace (MapGen heroes13.py, 2026-12-11)
              'A9B8')    # Chaos of Creation, from the Spark of Creation (MapGen guardians.py, 2026-12-16)

# demons: (id, base, name, level, hp, armor, (base damage, dice, sides), cooldown, speed, scale, tint or None)
DEMONS = [
    # 2026-12-05: raised to 1500 / 3000 / 5400 hp, then nerfed the same day (user: too strong with a 33 s cooldown)
    # to below the first 12-05 pass
    (IMP, 'nfgu', 'Imp', 3, 800, 2, (26, 1, 6), 1.0, 340, 0.75, (255, 150, 90)),       # 27-32 dmg
    (FELG, 'nfgb', 'Felguard', 5, 1500, 5, (46, 1, 10), 1.25, 310, 1.35, None),    # 47-56; Cleaving Attack
    (INF, 'ninf', 'Infernal', 9, 2700, 8, (80, 1, 16), 1.3, 330, 1.15, None),      # 81-96; Immolation,
]                                                                                   # spell immunity

ART = {
    'FS_FX': 'Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl',
    'FS_KILL': 'Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl',
    'FF_BALL': 'Abilities\\Weapons\\GreenDragonMissile\\GreenDragonMissile.mdl',
    'FF_BOOM': 'Objects\\Spawnmodels\\Undead\\UndeadLargeDeathExplode\\UndeadLargeDeathExplode.mdl',
    'FF_RING': 'Abilities\\Spells\\NightElf\\Immolation\\ImmolationDamage.mdl',
    'SK_FX': 'Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualCaster.mdl',
    'SK_KILL': 'Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl',
    'SK_RISE': 'Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl',
    'SK_INF': 'Units\\Demon\\Infernal\\InfernalBirth.mdl',
}




# --------------------------------------------------------------------------- tooltips
def pct(v):
    return '%d%%' % round(v * 100)


def fs_text(lv):
    return ('Keleseth sacrifices one of your own units (any unit but a hero) and regains %s of its remaining hit '
            'points as life and the same amount as mana. The bigger the victim, the bigger the reward: a Tauren or a '
            'Knight fills him almost to the top. The victim bursts in fel fire: enemies within %d of it take %s of that gain as '
            'damage.|n|n%s %d seconds.'
            % (G % pct(FS_PART[lv - 1]), FS_BLAST_R, G % pct(FS_BLAST), Y % 'Cooldown:', FS_CD))


def ff_text(lv):
    return ('Hurls a ball of green fel fire at the target area: %s damage to every enemy within %d. Keleseth draws on '
            'the troops around him: every allied soldier within %d of him adds %s damage, up to %d soldiers (%s). '
            'Alone he burns weaker. With the Sigil of Kil\'jaeden: %s damage.|n|n%s %d seconds.'
            % (G % FF_DMG[lv - 1], FF_AOE, FF_ALLY_R, G % ('+' + pct(FF_BONUS)), FF_MAXN,
               G % ('+' + pct(FF_BONUS * FF_MAXN)), G % ('+' + pct(KJ_FF)), Y % 'Cooldown:', FF_CD))


def dp_text(lv):
    return ('Passive. Every time an allied unit (yours or an ally\'s; not a hero or a building) dies within %d of '
            'Keleseth, he takes a Fel stack (up to %s). Each stack gives %s damage and %s spell resistance. When no '
            'allied unit has died near him for %d seconds, the stacks fade, one every second. The bigger the battle, '
            'the stronger Keleseth.'
            % (DP_R, G % DP_CAP[lv - 1], G % ('+%d' % DP_DMG), G % ('+' + pct(DP_RES)), DP_HOLD))


def sk_text():
    return (('Keleseth sacrifices up to %s of your soldiers within %d of him, the nearest first (not heroes, summoned '
            'units, workers or machines). Each one rises as a demon for %d seconds, by its level:|n'
            '%s Imp (%s)|n%s Felguard (%s, cleaving attack)|n%s Infernal (%s, immolation, spell immunity)|n|n'
            '%s %d seconds.'
            % (G % SK_N, SK_R, SK_DUR, Y % 'Level 1-%d:' % SK_TIER[0], demon_stats(0),
               Y % 'Level %d-%d:' % (SK_TIER[0] + 1, SK_TIER[1]), demon_stats(1),
               Y % 'Level %d and higher:' % (SK_TIER[1] + 1), demon_stats(2), Y % 'Cooldown:', SK_CD))
            .replace('|n|n' + Y % 'Cooldown:', '|nNo soldier near him: he sacrifices %s of his own maximum life '
                     'instead (he cannot die from it) and an Infernal and two Felguards rise from his blood.|n'
                     'The Fel Prince (Kil\'jaeden\'s trial at level 10) takes up to %s soldiers and his demons '
                     'live %s seconds.|n|n'
                     % (G % pct(SK_BLOOD), G % (SK_N + KJ_SK_MORE), G % ('%d' % KJ_SK_DUR2)) + Y % 'Cooldown:'))


def demon_stats(i):
    _, _, _, _, hp, arm, (b, d, s), _, _, _, _ = DEMONS[i]
    return '%d hit points, %d-%d damage, %d armor' % (hp, b + d, b + d * s, arm)


def bt_text():
    return ('Passive. Keleseth betrays everyone, and his side profits from it: allied units and heroes (yours and '
            'your allies\') within %d of him have %s critical strike chance and %s critical strike damage. Against '
            'night elves both bonuses double: %s chance, %s damage. Only units that already have a critical strike '
            'gain anything.'
            % (BT_R, G % ('x%g' % BT_X), G % ('+' + pct(BT_ADD)), G % ('x%g' % (BT_X * BT_ELF)),
               G % ('+' + pct(BT_ADD * BT_ELF))))


def tub():
    return ('Prince Keleseth, San\'layn blood prince of Icecrown. A ranged caster who feeds on his own army: he '
            'sacrifices his troops for life and mana, burns his enemies with fel fire that grows with the soldiers '
            'around him, gets stronger as the dead pile up, and turns his army into demons with the Skull of '
            'Gul\'dan.|n|nBetrayer (innate): allied units and heroes within %d of him strike critically twice as often '
            'and %s harder (x%g and %s against night elves).|n|nSpells: Fel Sacrifice, Fel Flame, Demonic Pact and '
            'Skull of Gul\'dan (ultimate).'
            % (BT_R, '+' + pct(BT_ADD), BT_X * BT_ELF, '+' + pct(BT_ADD * BT_ELF)))


# --------------------------------------------------------------------------- war3map.w3a
def _spell(recs, oid, base, slot, hotkey, name, icon, levels, req, learn, tips, per_level, fixed):
    """a hero spell from scratch; per_level = [(fid, type, ptr, [values])], fixed = [(fid, type, value)] (level 0)"""
    m = [['anam', 3, 0, 0, name], ['ahky', 3, 0, 0, hotkey], ['arhk', 3, 0, 0, hotkey],
         ['abpx', 0, 0, 0, slot], ['abpy', 0, 0, 0, 2], ['arpx', 0, 0, 0, slot], ['arpy', 0, 0, 0, 0],
         ['alev', 0, 0, 0, levels], ['aher', 0, 0, 0, 1], ['arlv', 0, 0, 0, req], ['alsk', 0, 0, 0, 2],
         ['aart', 3, 0, 0, icon], ['arar', 3, 0, 0, icon],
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
    # Channel, not Dark Ritual: the engine lets Dark Ritual take undead units only, whatever its target list says
    # (user, 2026-12-02: any of your units can be sacrificed). Order 'darkritual' (R is a Channel too, on 'channel').
    _spell(recs, 'A0P1', 'ANcl', 0, 'Q', 'Fel Sacrifice', BTN % 'DarkRitual', 3, 1,
           'Keleseth sacrifices one of your units for life and mana.', [fs_text(lv) for lv in (1, 2, 3)],
           [('amcs', 0, 0, [FS_COST] * 3), ('acdn', 2, 0, [FS_CD] * 3), ('aran', 2, 0, [FS_RANGE] * 3),
            ('Ncl1', 2, 1, [0.0] * 3), ('Ncl2', 0, 2, [1] * 3), ('Ncl3', 0, 3, [1] * 3), ('Ncl4', 2, 4, [0.0] * 3),
            ('Ncl5', 0, 5, [0] * 3), ('Ncl6', 3, 6, ['darkritual'] * 3),
            ('adur', 2, 0, [0.0] * 3), ('ahdu', 2, 0, [0.0] * 3),
            ('atar', 3, 0, ['air,ground,player,nonhero,vulnerable'] * 3)],
           [('aani', 3, 'spell'), ('acat', 3, ''), ('aeat', 3, ''), ('atat', 3, '')])
    _spell(recs, 'A0P2', 'AHfs', 1, 'W', 'Fel Flame', BTN % 'OrbOfCorruption', 3, 1,
           'A ball of fel fire that burns hotter for every soldier around Keleseth.', [ff_text(lv) for lv in (1, 2, 3)],
           [('amcs', 0, 0, list(FF_COST)), ('acdn', 2, 0, [FF_CD] * 3), ('aran', 2, 0, [FF_RANGE] * 3),
            ('aare', 2, 0, [FF_AOE] * 3), ('acas', 2, 0, [0.0] * 3), ('adur', 2, 0, [0.01] * 3),
            ('ahdu', 2, 0, [0.01] * 3), ('Hfs1', 2, 1, [0.0] * 3), ('Hfs3', 2, 3, [0.0] * 3), ('Hfs6', 2, 6, [0.0] * 3)],
           [('acat', 3, ''), ('aeat', 3, ''), ('atat', 3, ''), ('asat', 3, '')])
    _spell(recs, 'A0P3', 'AEev', 2, 'E', 'Demonic Pact', BTN % 'DeathPact', 3, 1,
           'Keleseth grows stronger with every allied death around him.', [dp_text(lv) for lv in (1, 2, 3)],
           [('Eev1', 2, 1, [0.0] * 3)], [])
    _spell(recs, 'A0P4', 'ANcl', 3, 'R', 'Skull of Gul\'dan', BTN % 'GuldanSkull', 1, 6,
           'The soldiers around Keleseth become demons.', [sk_text()],
           [('amcs', 0, 0, [SK_COST]), ('acdn', 2, 0, [SK_CD]), ('aran', 2, 0, [0.0]), ('aare', 2, 0, [SK_R]),
            ('Ncl1', 2, 1, [0.0]), ('Ncl2', 0, 2, [0]), ('Ncl3', 0, 3, [1]), ('Ncl4', 2, 4, [0.0]), ('Ncl5', 0, 5, [0]),
            ('adur', 2, 0, [0.0]), ('ahdu', 2, 0, [0.0])],
           [('aani', 3, 'spell'), ('acat', 3, ''), ('aeat', 3, ''), ('atat', 3, '')])
    # Betrayer: a passive icon (creep Evasion at 0%); gd_code.j does the work
    w3a.new_ability(recs, BT_AB, 'ACev', [
        ('anam', 3, 0, 0, 'Betrayer'), ('alev', 0, 0, 0, 1), ('aher', 0, 0, 0, 0),
        ('aart', 3, 0, 0, PAS % 'CriticalStrike'), ('abpx', 0, 0, 0, 1), ('abpy', 0, 0, 0, 1),
        ('atp1', 3, 1, 0, 'Betrayer'), ('aub1', 3, 1, 0, bt_text()), ('Eev1', 2, 1, 1, 0.0)])
    # Demonic Pact bonuses: level k = k stacks (the code removes them at 0)
    top = max(DP_CAP)
    w3a.new_ability(recs, DMG_AB, 'AItc', [('anam', 3, 0, 0, 'Demonic Pact (damage)'), ('alev', 0, 0, 0, top),
                                           ('aher', 0, 0, 0, 0)]
                    + [('Iatt', 0, lv, 1, DP_DMG * lv) for lv in range(1, top + 1)])
    w3a.new_ability(recs, RES_AB, 'AIsr', [('anam', 3, 0, 0, 'Demonic Pact (spell resistance)'), ('alev', 0, 0, 0, top),
                                           ('aher', 0, 0, 0, 0)]
                    + [m for lv in range(1, top + 1) for m in (('isr1', 2, lv, 1, 0.0),
                                                               ('isr2', 2, lv, 2, round(DP_RES * lv, 4)))])


# --------------------------------------------------------------------------- war3map.w3u
def units(recs):
    # Prince Keleseth keeps his name, title, model, icon and voice (MapGen); only the description and the innate change
    w3o.set_field(recs, HERO, 'utub', 3, tub())
    w3o.set_field(recs, HERO, 'uabi', 3, 'AInv,' + BT_AB)
    for oid, base, name, lv, hp, arm, (b, d, s), cool, spd, scale, tint in DEMONS:
        mods = [('unam', 3, name), ('ulev', 0, lv), ('uhpm', 0, hp), ('udef', 0, arm), ('ua1b', 0, b), ('ua1d', 0, d),
                ('ua1s', 0, s), ('ua1c', 2, cool), ('umvs', 0, spd), ('ufoo', 0, 0), ('utyp', 3, 'summoned'),
                ('urac', 3, 'demon'), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0)]
        if scale is not None:
            mods += [('usca', 1, scale)]
        if tint is not None:
            mods += [('uclr', 0, tint[0]), ('uclg', 0, tint[1]), ('uclb', 0, tint[2])]
        w3o.new_object(recs, oid, base, mods)


# --------------------------------------------------------------------------- the script
def jass_data():
    L = ['function GD_Data takes nothing returns nothing\n']
    for lv in (1, 2, 3):
        i = lv - 1
        L.append('    set GD_FSPart[%d] = %.3f\n    set GD_FFDmg[%d] = %.1f\n    set GD_Cap[%d] = %d\n'
                 % (lv, FS_PART[i], lv, FF_DMG[i], lv, DP_CAP[i]))
    L.append('    set GD_BtCh[0] = 1.0\n    set GD_BtCh[1] = %.3f\n    set GD_BtCh[2] = %.3f\n' % (BT_X, BT_X * BT_ELF))
    L.append('    set GD_BtAdd[0] = 0.0\n    set GD_BtAdd[1] = %.3f\n    set GD_BtAdd[2] = %.3f\n'
             % (BT_ADD, BT_ADD * BT_ELF))
    for i, a in enumerate(CRIT_ABILS):
        L.append("    set GD_CritAb[%d] = '%s'\n" % (i, a))
    L.append('    set GD_CritN = %d\n' % len(CRIT_ABILS))
    L.append('endfunction\n\n')
    return ''.join(L)


def jass(name='gd_code.j'):
    s = open(os.path.join(HERE, name), encoding='utf-8').read()
    esc = lambda p: p.replace('\\', '\\\\')
    rep = {
        'DATA': jass_data(), 'HERO': HERO, 'IMP': IMP, 'FELG': FELG, 'INF': INF, 'DMG_AB': DMG_AB, 'RES_AB': RES_AB,
        'FF_ALLY_R': '%.1f' % FF_ALLY_R, 'FF_MAXN': '%d' % FF_MAXN, 'FF_BONUS': '%.3f' % FF_BONUS,
        'FF_PCT': '%d' % round(FF_BONUS * 100), 'FF_AOE': '%.1f' % FF_AOE, 'FF_STEP': '%.2f' % (FF_SPEED * FAST),
        'FAST': '%.2f' % FAST,
        'DP_R': '%.1f' % DP_R, 'DP_HOLD': '%.1f' % DP_HOLD, 'DP_STEP': '%.2f' % DP_STEP,
        'SK_N': '%d' % SK_N, 'SK_R': '%.1f' % SK_R, 'SK_DUR': '%.1f' % SK_DUR, 'SK_BLOOD': '%.3f' % SK_BLOOD,
        'FS_BLAST': '%.3f' % FS_BLAST, 'FS_BLAST_R': '%.1f' % FS_BLAST_R,
        'T1': '%d' % SK_TIER[0], 'T2': '%d' % SK_TIER[1], 'BT_R': '%.1f' % BT_R, 'BT_AB': BT_AB,
        'KJ_SK_MORE': '%d' % KJ_SK_MORE, 'KJ_SK_DUR2': '%.1f' % KJ_SK_DUR2, 'KJ_FF': '%.3f' % KJ_FF,
        'KJ_TROPHY': KJ_TROPHY,
    }
    rep.update({k: esc(v) for k, v in ART.items()})
    for k, v in rep.items():
        s = s.replace('@%s@' % k, v)
    assert '@' not in s, s[max(0, s.index('@') - 60):s.index('@') + 60]
    return s


def patch_ai(j):
    """the computers' spell table (CH_Data): Q and R are used by GD_AI (gd_code.j), W is a point spell now"""
    def sub1(s, old, new):
        assert s.count(old) == 1, ('gd ai anchor', s.count(old), old[:60])
        return s.replace(old, new, 1)
    j = sub1(j, '    set chOrd[50] = "thunderbolt"\n    set chKind[50] = 2\n    set chRng[50] = 800.0\n', '')
    j = sub1(j, '    set chOrd[51] = "waterelemental"\n    set chKind[51] = 1\n    set chRng[51] = 700.0\n',
             '    set chOrd[51] = "flamestrike"\n    set chKind[51] = 3\n    set chRng[51] = %.1f\n' % FF_RANGE)
    j = sub1(j, '    set chOrd[53] = "frostnova"\n    set chKind[53] = 2\n    set chRng[53] = 400.0\n', '')
    return j


def inject(script, ai=True):
    """globals, code and GD_Init() into a script that has MapGen's Keleseth block (KL_*). The old KL_ triggers (Shadow
    Corruption on attack, Blood Feast) are no longer registered; their functions stay, unused.
    The script must use '\\n' line endings."""
    def sub1(s, old, new):
        assert s.count(old) == 1, ('gd anchor', s.count(old), old[:60])
        return s.replace(old, new, 1)
    assert 'function GD_Init' not in script, 'already patched'
    glob = open(os.path.join(HERE, 'gd_globals.j'), encoding='utf-8').read()
    script = sub1(script, '\nendglobals\n', '\n' + glob + 'endglobals\n')
    # Betrayer's range test is also used by Xavius's critical strikes (KX_OnDamage), so it goes before the KX block
    script = sub1(script, '\nfunction KX_Data takes nothing returns nothing\n',
                  '\n' + jass('gd_early.j') + '\nfunction KX_Data takes nothing returns nothing\n')
    # (kx_code.j picks the chance into ch: the night raises it for attacks only - 2026-12-02)
    script = sub1(script, '            if GetRandomReal(0.0, 1.0) < ch then\n'
                          '                set d = d * KX_CMul[lv]\n',
                  '            set GD_K = GD_BetrayK(s, v)\n'
                  '            if GetRandomReal(0.0, 1.0) < ch * GD_BtCh[GD_K] then\n'
                  '                set d = d * (KX_CMul[lv] + GD_BtAdd[GD_K])\n')
    script = sub1(script, '\nfunction KL_Init takes nothing returns nothing\n',
                  '\n' + jass() + '\nfunction KL_Init takes nothing returns nothing\n')
    script = sub1(script, '    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)\n'
                          '    call TriggerAddAction(t, function KL_OnSpell)\n'
                          '    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)\n'
                          '    call TriggerAddAction(a, function KL_Attacked)\n',
                  '    call GD_Init()\n')
    if ai:
        script = patch_ai(script)
    return script


def apply(w3a_bytes, w3u_bytes):
    ab = w3a.parse(w3a_bytes)
    crit = sorted(k for k, r in ab.items() if k != '_order' and r['base'] in CRIT_BASES and k not in CRIT_ABILS)
    assert not crit, ('critical strike abilities missing from gd_data.CRIT_ABILS', crit)
    abilities(ab)
    ur = w3o.parse(w3u_bytes)
    units(ur)
    return w3a.write(ab), w3o.write(ur)


if __name__ == '__main__':
    from mpq import MPQ
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(HERE), 'backup_before_aiw', '(12)GreatRiver_6v6_AI.w3x')
    m = MPQ(src)
    a, u = apply(m.read('war3map.w3a'), m.read('war3map.w3u'))
    print('w3a %d  w3u %d' % (len(a), len(u)))
    print(jass()[:300])
