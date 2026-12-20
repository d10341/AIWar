"""Varian Wrynn: Regal Presence + the Emperor of Mankind trial at level 10 (object data).

apply(w3a, w3u, w3t, imp) -> (w3a, w3u, w3t, imp)  -- the script side is vw_code.j / patch_varian().

The hero (H0VW, MapGen\\varian.py) keeps his four spells.  Added here:
  * name "Varian Wrynn", title "the King of Stormwind"
  * A4V0 Regal Presence - innate passive on the command card; the code gives allied non-hero units within
    AURA_R of him A4V1 (armour), A4V2 (damage) and A4V3 (attack speed)
  * seven Emperor of Mankind units (n0E1..n0E7), one per food tier - a trial that appears at hero level 10
  * seven rewards (I170..I176): Heart of Mankind (I..VI) and the Soul of Mankind, whose bonus follows the
    owner's food in real time (digit abilities A4A*/A4B*/A4C*/A4D*) and which buff the owner's human army
    (A4E1 armour, A4E2 damage, A4E3 attack speed, A4E4 building armour)
  * 2026-12-16: Hearts I..VI have a Use (A9T8): once the owner's food stands at a higher tier the Heart is gone and
    the Emperor comes back; the Heart of the new tier goes into Varian's bag (vw_code.j VW_Rr*, the same functions
    MapGen\\trialrerun.py gives the seven MapGen trials)

Model: "Emperor of Mankind" by Grey Knight (Hive Workshop, animations by Direfury), the user's own download in
Model\\Emperor of Mankind\\GodEmperor.mdx - read as data only.  Without it the units keep their base model.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import w3a
import w3o

HERO = 'H0VW'
# MODEL_SRC = os.path.join(os.path.dirname(HERE), 'Model', 'Emperor of Mankind', 'GodEmperor.mdx')
MODEL_ARC = 'war3mapImported\\GodEmperor.mdx'
# ..\\Model is gitignored: the model is also copied to assets\\ (tracked, vendor_assets.py) and read from there first
MODEL_SRC_GOC = os.path.join(os.path.dirname(HERE), 'Model', 'Emperor of Mankind', 'GodEmperor.mdx')
MODEL_ASSET = os.path.join(HERE, 'assets', *MODEL_ARC.split('\\'))
MODEL_SRC = MODEL_ASSET if os.path.isfile(MODEL_ASSET) else MODEL_SRC_GOC
ICON = 'ReplaceableTextures\\CommandButtons\\BTN%s.blp'
G = '|cff40ff40%s|r'          # green number
Y = '|cffffcc00%s|r'
O = '|cffff8000%s|r'

AURA_R = 1200.0               # Regal Presence radius
# 2026-12-05, user: mankind fell behind the orcs (Nazgrim's Rage) - aura was +2 / +2
AURA_ARMOR = 4
AURA_DAMAGE = 4
AURA_AS = 0.10
BASE_COOLDOWN = 1.8           # the Emperor's attack cooldown at "base attack speed" (x1.0)
BURN_PART = 0.15              # tier 200+: the burn does this much of the hit per second, for BURN_TICKS seconds
BURN_TICKS = 3

# --------------------------------------------------------------------------- the trial, by food used at level 10
# (unit id, food from, hit points, damage min, damage max, attack speed x, armour, reward item,
#  line when he appears, line after he is beaten, pure damage + burn?)
# armour: 1.5 x the first version (2/3/4/5/8/12/25), the user found the Emperor a little too soft
TIERS = [
    ('n0E1',   0,  2000,  50,  60, 1.0,  3, 'I170',
     'How disappointing.', 'Be better.', False),
    ('n0E2',  50,  2500,  70,  80, 1.2,  5, 'I171',
     'You have made a start.', 'You must try harder.', False),
    ('n0E3', 100,  3000,  70,  80, 1.5,  6, 'I172',
     'Your first step has succeeded.', 'Keep growing.', False),
    ('n0E4', 150,  3500,  90, 100, 1.8,  8, 'I173',
     'Mankind is growing.', 'Believe in the path you have chosen.', False),
    ('n0E5', 200,  4500, 120, 140, 2.5, 12, 'I174',
     'The age of mankind.', 'Mankind is fortunate to have you.', True),
    ('n0E6', 250,  5000, 180, 200, 3.0, 18, 'I175',
     'The dominion of mankind.',
     'Young king, you were born to lead mankind - obey your destiny.', True),
    ('n0E7', 300, 10000, 250, 300, 5.0, 38, 'I176',
     'BEHOLD THE GLORY OF MANKIND, YOU FALSE GODS!', 'THE GLORY OF MANKIND!', True),
]

# --------------------------------------------------------------------------- the rewards
# (item id, name, icon, per food: armour, damage, strength, all stats;
#  army: armour, damage, attack speed %, building armour)
HEARTS = [
    ('I170', 'Heart of Mankind (I)',   'Defend',             0.10, 0.00, 0.00, 0.00,  0,  0,  0, 10),
    ('I171', 'Heart of Mankind (II)',  'ArmorGolem',         0.15, 0.00, 0.00, 0.00,  0,  0,  0,  5),
    ('I172', 'Heart of Mankind (III)', 'Knight',             0.00, 0.20, 0.00, 0.00,  2,  2,  0,  0),
    ('I173', 'Heart of Mankind (IV)',  'ArcaniteMelee',      0.00, 0.25, 0.00, 0.00,  4,  4,  0,  0),
    ('I174', 'Heart of Mankind (V)',   'ThoriumMelee',       0.00, 0.00, 0.25, 0.00,  4,  4, 20,  0),
    ('I175', 'Heart of Mankind (VI)',  'Hammer',             0.00, 0.00, 0.30, 0.00,  6,  6, 30,  0),
    ('I176', 'Soul of Mankind',        'DivineIntervention', 0.00, 0.00, 0.00, 0.50, 10, 10, 50, 20),
]
# data pointer (DataA/B/C) of every field used here, as the World Editor writes it (AbilityMetaData.slk)
PTR = {'Iagi': 1, 'Iint': 2, 'Istr': 3, 'Idef': 1, 'Iatt': 1, 'Isx1': 1, 'Ispi': 1, 'adur': 0, 'ahdu': 0, 'acdn': 0}
# 2026-12-16: the Use of Hearts I-VI calls the trial back (Potion of Speed at +0 for 0.01 s, like the Sigil of Origin)
RR_USE, RR_CD = 'A9T8', 3.0
# digit abilities: value = ones + 10 * tens + 100 * hundreds; level k gives (k - 1) * step
# the fields are {field: factor} - a field the base ability has but we do not want must be written as 0
DIGITS = [('A4A1', 'A4A2', 'A4A3', 'AId1', {'Idef': 1}, 'armour'),
          ('A4B1', 'A4B2', 'A4B3', 'AItc', {'Iatt': 1}, 'damage'),
          ('A4C1', 'A4C2', 'A4C3', 'AIx5', {'Istr': 1, 'Iagi': 0, 'Iint': 0}, 'strength'),
          ('A4D1', 'A4D2', 'A4D3', 'AIx5', {'Istr': 1, 'Iagi': 1, 'Iint': 1}, 'all stats')]
# army buffs: 10 levels, level k gives k * step
ARMY = [('A4E1', 'AId1', 'Idef', 1, 'Heart of Mankind (army armour)'),
        ('A4E2', 'AItc', 'Iatt', 1, 'Heart of Mankind (army damage)'),
        ('A4E3', 'AIsx', 'Isx1', 0.1, 'Heart of Mankind (army attack speed)'),
        ('A4E4', 'AId1', 'Idef', 5, 'Heart of Mankind (building armour)')]


def have_model():
    return os.path.isfile(MODEL_SRC)


def model_bytes():
    with open(MODEL_SRC, 'rb') as fh:
        d = fh.read()
    assert d[:4] == b'MDLX', MODEL_SRC
    return d


# --------------------------------------------------------------------------- war3map.w3a
def _ability(recs, oid, base, name, levels, fields):
    """fields: {field id: (type, [value per level])}"""
    mods = [('anam', 3, 0, 0, name), ('alev', 0, 0, 0, levels), ('aher', 0, 0, 0, 0)]
    for fid, (typ, vals) in fields.items():
        mods += [(fid, typ, lv, PTR[fid], vals[lv - 1]) for lv in range(1, levels + 1)]
    w3a.new_ability(recs, oid, base, mods)


def _presence_text():
    return ('Passive. Every allied unit within %s of Varian - his own human army and the armies of his allies - '
            'fights under the eye of its king: %s armour, %s damage and %s attack speed.'
            % (G % int(AURA_R), G % ('+%d' % AURA_ARMOR), G % ('+%d' % AURA_DAMAGE),
               G % ('+%d%%' % round(AURA_AS * 100))))


def abilities(recs):
    icon = ICON % 'Command'
    # the innate passive on the command card (no effect of its own: the aura is driven by vw_code.j). Creep Evasion at
    # 0% like the other innates: until 2026-12-12 it was an item ability (AId1), which never shows a button, and sat on
    # (0, 1), the Patrol slot; now (1, 1)
    w3a.new_ability(recs, 'A4V0', 'ACev', [
        ('anam', 3, 0, 0, 'Regal Presence'), ('alev', 0, 0, 0, 1), ('aher', 0, 0, 0, 0),
        ('aart', 3, 0, 0, icon), ('arar', 3, 0, 0, icon),
        ('abpx', 0, 0, 0, 1), ('abpy', 0, 0, 0, 1),
        ('atp1', 3, 1, 0, 'Regal Presence'), ('aub1', 3, 1, 0, _presence_text()),
        ('Eev1', 2, 1, 1, 0.0)])
    _ability(recs, 'A4V1', 'AId1', 'Regal Presence (armour)', 1, {'Idef': (0, [AURA_ARMOR])})
    _ability(recs, 'A4V2', 'AItc', 'Regal Presence (damage)', 1, {'Iatt': (0, [AURA_DAMAGE])})
    _ability(recs, 'A4V3', 'AIsx', 'Regal Presence (attack speed)', 1, {'Isx1': (2, [AURA_AS])})
    for (a1, a2, a3, base, fids, what) in DIGITS:
        for oid, step in ((a1, 1), (a2, 10), (a3, 100)):
            flds = {}
            for fid, factor in fids.items():
                flds[fid] = (0, [(lv - 1) * step * factor for lv in range(1, 11)])
            _ability(recs, oid, base, 'Heart of Mankind (%s x%d)' % (what, step), 10, flds)
    for (oid, base, fid, step, name) in ARMY:
        typ = 0 if isinstance(step, int) else 2
        _ability(recs, oid, base, name, 10, {fid: (typ, [lv * step for lv in range(1, 11)])})
    _ability(recs, RR_USE, 'AIsp', 'Heart of Mankind: call the trial back', 1,
             {'Ispi': (2, [0.0]), 'adur': (2, [0.01]), 'ahdu': (2, [0.01]), 'acdn': (2, [RR_CD])})


# --------------------------------------------------------------------------- war3map.w3u
def _emperor_text(t):
    (uid, food, hp, dmin, dmax, aspd, armor, item, line_in, line_out, pure) = t
    nxt = [x for x in TIERS if x[1] > food]
    span = ('%d+' % food) if not nxt else ('%d - %d' % (food, nxt[0][1] - 1))
    name = dict((h[0], h[1]) for h in HEARTS)[item]
    s = ('The Emperor of Mankind comes to test Varian Wrynn when the king reaches level 10. This is the trial of a '
         'realm that uses %s food: %s hit points, %s damage, attack speed %s, %s armour.'
         % (Y % span, G % hp, G % ('%d - %d' % (dmin, dmax)), G % ('x%.1f' % aspd), G % armor))
    if pure:
        s += (' From %s food on, his blows are pure damage - they ignore armour - and leave the target burning for '
              '%s of the hit per second for %s seconds.'
              % (Y % 200, G % ('%d%%' % int(BURN_PART * 100)), G % BURN_TICKS))
    return s + ' Beat him and he leaves the %s behind.' % (Y % name)


def units(recs, model):
    # the hero: name, title, tooltips and the innate Regal Presence
    w3o.set_field(recs, HERO, 'unam', 3, 'the King of Stormwind')
    w3o.set_field(recs, HERO, 'upro', 3, 'Varian Wrynn')
    w3o.set_field(recs, HERO, 'utip', 3, 'Hire |cffffcc00Varian Wrynn|r')
    w3o.set_field(recs, HERO, 'utub', 3,
                  'Varian Wrynn, the King of Stormwind and High King of the Alliance. A melee hero who charges into '
                  'the enemy, answers every blow and unleashes the fury of his twin blades.|n|nRegal Presence '
                  '(innate): allied units around him gain +%d armour, +%d damage and +%d%% attack speed.|n|nAt level 10 the Emperor of '
                  'Mankind appears to test him - the stronger your realm (the food you use), the stronger the '
                  'Emperor, and the greater the Heart of Mankind he leaves behind.|n|nSpells (Forbidden Spell Pack '
                  'by -Berz-): Charge, Heroic Strike, Blade Fury and Twin Blades of Fury (ultimate).'
                  % (AURA_ARMOR, AURA_DAMAGE, round(AURA_AS * 100)))
    w3o.set_field(recs, HERO, 'uabi', 3, 'AInv,A4V0')
    for t in TIERS:
        (uid, food, hp, dmin, dmax, aspd, armor, item, line_in, line_out, pure) = t
        mods = [
            ('unam', 3, 'Emperor of Mankind'), ('utip', 3, 'Emperor of Mankind'), ('ides', 3, _emperor_text(t)),
            ('uico', 3, ICON % 'HeroPaladin'), ('uabi', 3, ''), ('upgr', 3, ''), ('urac', 3, 'other'),
            ('usnd', 3, 'HeroPaladin'),
            ('uhpm', 0, hp), ('uhpr', 2, 0.0), ('ufoo', 0, 0),
            ('ua1b', 0, dmin - 1), ('ua1d', 0, 1), ('ua1s', 0, dmax - dmin + 1),
            ('ua1c', 2, round(BASE_COOLDOWN / aspd, 3)), ('ua1t', 3, 'chaos'), ('ua1w', 3, 'normal'),
            ('ua1r', 0, 110), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1), ('uacq', 2, 900.0), ('udef', 0, armor), ('udty', 3, 'Large'),
            ('umvs', 0, 300), ('ucol', 2, 32.0), ('ulev', 0, 10),
            ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('ussc', 1, 1.8),
        ]
        if model:
            mods += [('umdl', 3, MODEL_ARC[:-4] + '.mdl'), ('usca', 1, 1.55)]
        else:
            mods += [('usca', 1, 1.4)]
        w3o.new_object(recs, uid, 'nggr', mods)


# --------------------------------------------------------------------------- war3map.w3t
def _heart_text(h):
    (iid, name, icon, arm, dmg, stre, alls, aarm, admg, aas, abld) = h
    lines = []
    for v, what in ((arm, 'armour'), (dmg, 'damage'), (stre, 'strength'), (alls, 'to all attributes')):
        if v:
            lines.append('%s %s for every unit of food you are using - the number follows your food '
                         '(100 food: %s, 300 food: %s)'
                         % (G % ('+%.2f' % v), what, G % ('+%d' % int(v * 100)), G % ('+%d' % int(v * 300))))
    army = []
    if aarm:
        army.append('%s armour' % (G % ('+%d' % aarm)))
    if admg:
        army.append('%s damage' % (G % ('+%d' % admg)))
    if aas:
        army.append('%s attack speed' % (G % ('+%d%%' % aas)))
    if army:
        lines.append('All your human units (not heroes): ' + ', '.join(army))
    if abld:
        lines.append('All your human buildings: %s armour' % (G % ('+%d' % abld)))
    return lines


def _use_text(food):
    """the Use line of Hearts I-VI (the wording of MapGen\\trialrerun.use_text)"""
    return ('|cffffcc00Use (%d food or more):|r this item is gone and the Emperor of Mankind comes back to test Varian '
            'Wrynn at the new tier. Win and the item of that tier goes straight into the bag.' % food)


def items(recs):
    for n, h in enumerate(HEARTS):
        (iid, name, icon, arm, dmg, stre, alls, aarm, admg, aas, abld) = h
        colour = O if iid == HEARTS[-1][0] else Y
        body = '|n'.join(_heart_text(h))
        use = n < len(HEARTS) - 1                    # the top tier (Soul of Mankind) has no Use
        tail = ('|n' + _use_text(TIERS[n + 1][1])) if use else ''
        w3o.new_object(recs, iid, 'ckng', [
            ('unam', 3, colour % name), ('utip', 3, colour % name),
            ('utub', 3, body + '|n' + (Y % 'Left behind by the Emperor of Mankind.') + tail),
            ('ides', 3, body + tail),
            ('iabi', 3, RR_USE if use else ''), ('iico', 3, ICON % icon),
            ('igol', 0, 0), ('ilum', 0, 0), ('ilev', 0, 10), ('iprn', 0, 0), ('icla', 3, 'Artifact'),
            ('isel', 0, 0), ('ipaw', 0, 0), ('idro', 0, 1), ('idrp', 0, 0),
            ('iusa', 0, 1 if use else 0), ('iuse', 0, 0), ('iper', 0, 0),
        ])


# --------------------------------------------------------------------------- war3map.imp
def imp_add(imp, path):
    """append one entry to the World Editor import list (version 1, 13 = custom path)"""
    ver, n = struct.unpack_from('<ii', imp, 0)
    assert ver == 1, ver
    entry = b'\x0d' + path.encode('latin1') + b'\0'
    if entry in imp:
        return imp
    return struct.pack('<ii', ver, n + 1) + imp[8:] + entry


# --------------------------------------------------------------------------- the JASS data block
def jass_data():
    """function VW_Data: the tier and reward tables that vw_code.j reads out of its globals"""
    assert len(TIERS) == len(HEARTS)                     # tier i is rewarded with HEARTS[i]: VW_HName[t] in the code
    assert all(TIERS[i][7] == HEARTS[i][0] for i in range(len(TIERS)))
    L = ['function VW_Data takes nothing returns nothing\n']
    L.append('    set VW_NT = %d\n' % len(TIERS))
    for i, t in enumerate(TIERS):
        (uid, food, hp, dmin, dmax, aspd, armor, item, line_in, line_out, pure) = t
        L.append("    set VW_TFood[%d] = %d\n    set VW_TUnit[%d] = '%s'\n    set VW_TItem[%d] = '%s'\n"
                 % (i, food, i, uid, i, item))
        L.append('    set VW_TIn[%d] = "%s"\n    set VW_TOut[%d] = "%s"\n'
                 % (i, line_in.replace('"', "'"), i, line_out.replace('"', "'")))
        L.append('    set VW_TPure[%d] = %s\n' % (i, 'true' if pure else 'false'))
    L.append('    set VW_NH = %d\n' % len(HEARTS))
    for i, h in enumerate(HEARTS):
        (iid, name, icon, arm, dmg, stre, alls, aarm, admg, aas, abld) = h
        assert aas % 10 == 0 and abld % 5 == 0, h            # the army abilities step by 10% and by 5 armour
        L.append("    set VW_HId[%d] = '%s'\n" % (i, iid))
        L.append('    set VW_HArm[%d] = %.3f\n    set VW_HDmg[%d] = %.3f\n    set VW_HStr[%d] = %.3f\n'
                 '    set VW_HAll[%d] = %.3f\n' % (i, arm, i, dmg, i, stre, i, alls))
        L.append('    set VW_HAArm[%d] = %d\n    set VW_HADmg[%d] = %d\n    set VW_HAAs[%d] = %d\n'
                 '    set VW_HABld[%d] = %d\n' % (i, aarm, i, admg, i, aas // 10, i, abld // 5))
        L.append('    set VW_HName[%d] = "%s"\n' % (i, (O if iid == HEARTS[-1][0] else Y) % name))
    L.append('endfunction\n\n')
    return ''.join(L)


def jass():
    s = open(os.path.join(HERE, 'vw_code.j'), encoding='utf-8').read()
    s = s.replace('@DATA@', jass_data())
    s = s.replace('@HERO@', HERO).replace('@AURA_R@', '%.1f' % AURA_R)
    s = s.replace('@BURN_PART@', '%.3f' % BURN_PART).replace('@BURN_TICKS@', '%d' % BURN_TICKS)
    assert '@' not in s, s[max(0, s.index('@') - 60):s.index('@') + 60]
    return s


def inject(script):
    """put the globals, the code and the VW_Init() call into a map script that already has Varian (VR_*).
    The script must use '\\n' line endings (patch_map.patch_script normalises them)."""
    def sub1(s, old, new):
        assert s.count(old) == 1, ('vw anchor', s.count(old), old[:60])
        return s.replace(old, new, 1)
    assert 'function VW_Init' not in script, 'already patched'
    glob = open(os.path.join(HERE, 'vw_globals.j'), encoding='utf-8').read()
    script = sub1(script, '\nendglobals\n', '\n' + glob + 'endglobals\n')
    script = sub1(script, '\nfunction VR_Init takes nothing returns nothing\n',
                  '\n' + jass() + '\nfunction VR_Init takes nothing returns nothing\n')
    return sub1(script, '    set VR_HT = InitHashtable()\n', '    set VR_HT = InitHashtable()\n    call VW_Init()\n')


def apply(w3a_bytes, w3u_bytes, w3t_bytes, imp_bytes):
    model = have_model()
    ab = w3a.parse(w3a_bytes)
    abilities(ab)
    ur = w3o.parse(w3u_bytes)
    units(ur, model)
    it = w3o.parse(w3t_bytes)
    items(it)
    imp = imp_add(imp_bytes, MODEL_ARC) if model else imp_bytes
    return w3a.write(ab), w3o.write(ur), w3o.write(it), imp


if __name__ == '__main__':
    from mpq import MPQ
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(HERE), 'backup_before_aiw', '(12)GreatRiver_6v6_AI.w3x')
    m = MPQ(src)
    a, u, t, i = apply(m.read('war3map.w3a'), m.read('war3map.w3u'), m.read('war3map.w3t'), m.read('war3map.imp'))
    print('w3a %d  w3u %d  w3t %d  imp %d  model=%s' % (len(a), len(u), len(t), len(i), have_model()))
