"""The Lich King: a custom hero sold at every tavern.

Sources (the user's own downloads, read as data only - nothing in them is executed by this generator):
  model + icons  "The Lich King (Lord of the Scourge)" by FerSZ & Dartz (animations Kwaliti, optimisation loktar),
                 Hive Workshop; licence: free for personal use, no redistribution.
  spells         "Lich King Spellpack v1.03" by Maker (Lich_King_Spell_Pack.w3x, GUI triggers): the trigger code,
                 abilities, buffs and the dummy unit are copied out of that map, with object ids remapped so they
                 cannot clash with ours.  Test-map-only triggers (melee init, info, refresh, teleport, damage text)
                 are left out.

Use:  lk = load()  ->  None when either folder is missing (the maps are then built without the hero)
      prepare_terrain(t)            adds the Northrend tiles Contages Insanctus freezes the ground with
      inject(script, ground)        adds globals, trigger code and init calls to a generated war3map.j
      w3a_entries(lk), w3h_bytes(lk), units(lk), tavern_original(), files(lk)
"""
import os
import re
import struct

from mpq import MPQ

MODEL_DIR = os.environ.get('MAPGEN_LICHKING', r'E:\War3\Model\The Lich King (Lord of the Scourge)\The Lich King (Lord of the Scourge)')
PACK_MAP = os.environ.get('MAPGEN_LKPACK', r'E:\War3\Model\Lich King Spellpack v1.03\Lich King Spellpack v1.03\Lich_King_Spell_Pack.w3x')
MODEL_FILE = 'TheLichKingOriginalTeamC.mdx'      # Warcraft III look, team colour (the "playable hero" variant)

HERO = 'H0LK'
DUMMY = 'h0LD'
HERO_NAME = 'Lich King'
DROPPED = 'A0L0'        # Contages Insanctus: not learnable any more (house rule: only Q/W/E + R)
# the pack's 44/26/34 (+5.4/3.0/3.6) and Arthas's +22 base damage were about twice a normal hero; now in line with the
# Death Knight / Paladin (23/12/17, +2.7/1.5/1.8), a little more intelligence since the spells scale with it
STATS = [('ustr', 0, 23), ('uagi', 0, 13), ('uint', 0, 19), ('ustp', 2, 2.7), ('uagp', 2, 1.5), ('uinp', 2, 2.0),
         ('ua1b', 0, 0), ('udef', 0, 1)]
IDMAP = {'A%03X' % k: 'A0L%X' % k for k in range(16)}
IDMAP.update({'B%03d' % k: 'B0L%d' % k for k in range(7)})
IDMAP.update({'h000': DUMMY, 'H001': HERO})
_ID_RE = re.compile(r"\b(A00[0-9A-F]|B00[0-6]|h000|H001)\b")

MODEL_PATH = 'war3mapImported\\TheLichKing.mdx'
DUMMY_PATH = 'war3mapImported\\dummy.mdx'
_ASSETS = 'assets'
# id (pack id, or HERO) -> (asset folder, Classic variant folder, icon name)
ICONS = {
    HERO: ('Arthas Menethil - The Lich King (Unit  Hero)', 'The Lich King for Warcraft III Classic', 'TheLichKing'),
    'A00F': ('Frostmourne Hungers - The Lich King (Spell  Item)', 'Frostmourne Hungers for Warcraft III Classic', 'FrostmourneHungers'),
    'A001': ('Howling Blast - The Lich King (Spell  Ability)', 'Howling Blast for Warcraft III Classic', 'HowlingBlast'),
    'A003': ('Anti-Magic Shell - The Lich King (Spell  Ability)', 'Anti-Magic Shell for Warcraft III Classic', 'AntiMagicShell'),
    'A006': ('Army Of The Dead - The Lich King (Unit  Ability)', 'Army Of The Dead for Warcraft III Classic', 'ArmyOfTheDead'),
    'A008': ('Rune Tap - The Lich King (Spell  Ability)', 'Rune Tap for Warcraft III Classic', 'RuneTap'),
    'A000': ('Path Of Frost - The Lich King (Unit  Ability)', 'Path Of Frost for Warcraft III Classic', 'PathOfFrost'),
}
FREEZE_TILES = ['Nice', 'Nsnw', 'Nsnr']          # Contages Insanctus turns the ground into these
# pack triggers that only make sense in the pack's demo map
SKIP_TRIGGERS = ('Melee_Initialization', 'Info', 'Refresh', 'Teleport', 'Teleport_Select_unit',
                 'Damage_Detection_Add_Events_1', 'Damage_Detection_Add_Events_2', 'Damage_Detection', 'LIGHTNING_EFFECTS')
TAVERN_HEROES = 'Nalc,Ntin,Nfir,Nngs,Nbrn,Npbm,Nplh,Nbst'


def btn(name):
    return 'ReplaceableTextures\\CommandButtons\\BTN%s.blp' % name


def remap(s):
    return _ID_RE.sub(lambda m: IDMAP[m.group(1)], s) if isinstance(s, str) else s


def _icon_file(key, dis=False):
    folder, variant, name = ICONS[key]
    return os.path.join(MODEL_DIR, _ASSETS, folder, variant, ('DISBTN' if dis else 'BTN') + name + '.blp')


def load():
    """read both downloads (as data); None if anything is missing"""
    need = [os.path.join(MODEL_DIR, MODEL_FILE), PACK_MAP] + [_icon_file(k, d) for k in ICONS for d in (False, True)]
    if not all(os.path.isfile(p) for p in need):
        return None
    q = MPQ(PACK_MAP)
    lk = {n: q.read(n) for n in ('war3map.j', 'war3map.w3a', 'war3map.w3h', 'war3map.w3u', 'war3map.wts', DUMMY_PATH)}
    if any(v is None for v in lk.values()):
        return None
    with open(os.path.join(MODEL_DIR, MODEL_FILE), 'rb') as fh:
        lk['model'] = fh.read()
    if lk['model'][:4] != b'MDLX' or lk[DUMMY_PATH][:4] != b'MDLX':
        return None
    wts = lk['war3map.wts'].decode('utf-8', 'replace')
    lk['strings'] = {int(m.group(1)): m.group(2) for m in
                     re.finditer(r'STRING (\d+)\s*(?://[^\n]*\n)?\s*\{\r?\n(.*?)\r?\n\}', wts, re.S)}
    return lk


def _text(lk, v):
    if isinstance(v, str):
        if v.startswith('TRIGSTR_'):
            v = lk['strings'].get(int(v[8:]), '')
        v = remap(v.replace('\r\n', '|n').replace('\n', '|n')).encode('latin1', 'replace').decode('latin1')
    return v


# ---------------------------------------------------------------- object data
def w3a_entries(lk):
    """the pack's custom abilities, ids remapped, our icons, for abilities.w3a_bytes(extra=...)"""
    import abilities
    out = []
    for base, new, mods in abilities.parse(lk['war3map.w3a'])[1]:
        icon = btn(ICONS[new][2]) if new in ICONS else None
        ms = []
        for (fid, typ, lvl, dp, v) in mods:
            if icon and fid in ('aart', 'arar', 'auar'):
                continue
            v = _text(lk, v)
            ms.append((fid, typ, lvl, dp, v))
        if icon:
            ms += [('aart', 3, 0, 0, icon), ('arar', 3, 0, 0, icon), ('auar', 3, 0, 0, icon)]
        out.append((base, IDMAP.get(new, new), ms))
    return out


def w3h_entries(lk):
    import objects
    v, tabs = objects.parse(lk['war3map.w3h'])
    ents = []
    for base, new, mods in tabs[1]:
        new = new.decode('latin1')
        ents.append((base, IDMAP.get(new, new), [(f, t, _text(lk, val)) for (f, t, val) in mods]))
    return ents


def w3h_bytes(lk, extra=()):
    import objects
    return struct.pack('<i', 2) + objects._table([]) + objects._table(w3h_entries(lk) + list(extra))


def units(lk):
    """[dummy, hero] as w3u custom entries"""
    import objects
    v, tabs = objects.parse(lk['war3map.w3u'])
    src = {new.decode('latin1'): (base, mods) for base, new, mods in tabs[1]}
    base, mods = src['h000']
    dummy = (base, DUMMY, [(f, t, _text(lk, val)) for (f, t, val) in mods])
    base, mods = src['H001']
    drop = {'umdl', 'usca', 'uico', 'ussi', 'utub'} | {f for f, t, v in STATS}
    hero = [(f, t, _text(lk, val)) for (f, t, val) in mods if f not in drop]
    # house rule (2026-11-30): a hero learns Q / W / E (3 levels) + R (1 level), nothing more. The pack gives Arthas
    # four basic spells; the extra one, Contages Insanctus (A0L0, hotkey Y), is dropped from the learn list.
    hero = [(f, t, ','.join(a for a in val.split(',') if a != DROPPED) if f == 'uhab' else val) for (f, t, val) in hero]
    assert any(f == 'uhab' for f, t, v in hero)
    icon = btn(ICONS[HERO][2])
    blurb = _text(lk, dict((f, val) for f, t, val in mods).get('utub', ''))
    hero += [
        ('umdl', 3, MODEL_PATH[:-4] + '.mdl'), ('usca', 1, 1.0),
        ('uico', 3, icon), ('ussi', 3, icon),
    ] + STATS + [
        ('ubpx', 0, 3), ('ubpy', 0, 0),                       # top-right button of the tavern (the 8 others use rows 2-3)
        ('urac', 3, 'undead'), ('ua1t', 3, 'hero'), ('ufoo', 0, 5),
        ('utip', 3, 'Hire |cff9370dbThe Lich King|r'),
        ('utub', 3, blurb + '|n|nSpells (Lich King Spellpack by Maker): Distortion Wave, Distort Reality, '
                            'Mens Imperium, Northrend\'s Wrath (ultimate) and Frostmourne\'s Hunger.'),
    ]
    return [dummy, (base, HERO, hero)]


def tavern_original(extra=(HERO,)):
    """standard tavern: the 8 neutral heroes + the custom ones"""
    return ('ntav', [('useu', 3, ','.join([TAVERN_HEROES] + list(extra)))])


def files(lk):
    out = {MODEL_PATH: lk['model'], DUMMY_PATH: lk[DUMMY_PATH]}
    for key, (folder, variant, name) in ICONS.items():
        for dis in (False, True):
            with open(_icon_file(key, dis), 'rb') as fh:
                data = fh.read()
            if dis:
                out['ReplaceableTextures\\CommandButtonsDisabled\\DISBTN%s.blp' % name] = data
            else:
                out[btn(name)] = data
    return out


# ---------------------------------------------------------------- terrain
def prepare_terrain(t):
    """list the Northrend freeze tiles in the map (max 16 ground tiles); True if the freeze effect can be used"""
    missing = [n for n in FREEZE_TILES if n not in t.ground]
    if len(t.ground) + len(missing) > 16:
        return False
    t.ground.extend(missing)
    return True


# ---------------------------------------------------------------- script
def _function(src, name):
    m = re.search(r'^function %s takes.*?^endfunction\n' % re.escape(name), src, re.S | re.M)
    return m.group(0)


def jass_parts(lk, ground):
    src = '\n' + lk['war3map.j'].decode('latin1').replace('\r\n', '\n')
    # globals
    body = src[src.index('\nglobals\n') + 9:src.index('\nendglobals')]
    keep = []
    for line in body.split('\n'):
        s = line.strip()
        if not s or s.startswith('//'):
            continue
        if any(s.endswith('gg_trg_%s= null' % n) or s == 'trigger gg_trg_%s= null' % n for n in SKIP_TRIGGERS):
            continue
        keep.append('    ' + s)
    globs = '    // ---- Lich King spellpack (Maker)\n' + '\n'.join(keep) + '\n'
    # InitGlobals -> LK_InitGlobals
    init = _function(src, 'InitGlobals').replace('function InitGlobals takes', 'function LK_InitGlobals takes', 1)
    # trigger code: everything from "Trigger: DW Initialize" to just before "Trigger: Info"
    a = src.rindex('//====', 0, src.index('// Trigger: DW Initialize'))
    b = src.rindex('//====', 0, src.index('// Trigger: Info'))
    trig = src[a:b]
    calls = re.findall(r'call (InitTrig_\w+)\(\)', _function(src, 'InitCustomTriggers'))
    calls = [c for c in calls if c[len('InitTrig_'):] not in SKIP_TRIGGERS]
    for c in calls:
        assert ('function %s takes' % c) in trig, c
    # Contages Insanctus: restore the map's own tiles after freezing them
    tiles = re.search(r"(    set udg_CI_Terrain_Types\[0\]='\w{4}'\n(?:    set udg_CI_Terrain_Types\[\d+\]='\w{4}'\n)*)", trig).group(1)
    if all(n in ground for n in FREEZE_TILES):
        mine = ''.join("    set udg_CI_Terrain_Types[%d]='%s'\n" % (k, g) for k, g in enumerate(ground))
        trig = trig.replace(tiles, mine).replace('    set udg_CI_Reals[12]=5.00\n', '    set udg_CI_Reals[12]=%d.00\n' % (len(ground) - 1))
    else:
        trig = trig.replace('    set udg_CI_Reals[13]=1.00\n', '    set udg_CI_Reals[13]=0.00\n')
    funcs = ('//===========================================================================\n'
             '//  The Lich King - spells from "Lich King Spellpack v1.03" by Maker (ported, ids remapped)\n'
             '//===========================================================================\n'
             + init + '\n' + trig +
             'function LK_InitTriggers takes nothing returns nothing\n' + ''.join('    call %s()\n' % c for c in calls) +
             'endfunction\n\n'
             'function LK_Limit takes nothing returns nothing\n'
             '    local integer i = 0\n'
             '    loop\n'
             '        exitwhen i > 11\n'
             "        call SetPlayerTechMaxAllowed(Player(i), '%s', 1)\n"
             '        set i = i + 1\n'
             '    endloop\n'
             'endfunction\n\n' % HERO)
    return remap_jass(globs), remap_jass(funcs)


def remap_jass(s):
    return re.sub(r"'(A00[0-9A-F]|B00[0-6]|h000|H001)'", lambda m: "'%s'" % IDMAP[m.group(1)], s)


def inject(script, lk, ground):
    globs, funcs = jass_parts(lk, ground)
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + globs + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + funcs + script[k:]
    return script.replace('    call InitBlizzard()\n',
                          '    call InitBlizzard()\n    call LK_InitGlobals()\n    call LK_InitTriggers()\n    call LK_Limit()\n', 1)
