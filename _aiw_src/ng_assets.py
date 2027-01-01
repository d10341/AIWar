"""The Naga, the 7th race (ng_data.py, ng_code.j): its models, textures and icons.

files() -> {archive path: bytes}; model_path(key) / fx_path(key) / icon_path(key) are the paths the data writes.

The units and heroes are the Reforged ones the user chose (2026-12-24): those of the map "Playable Nerubian - High Elf - Naga
races (Reforged HD only)" and of the packs in E:\\War3\\Model\\Naga, painted down to classic models by rf_naga (rf_kit, rf_gear,
rf_lod), with the map's own buttons. The buildings (ng_halls), wards (ng_ward) and effects (ng_fx) are made here from nothing,
their pictures come from ng_art and ng_fx.
The made files are kept in assets\\naga with stamp.txt: another machine builds from those.
"""
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import vd_assets as VA

IMP = 'war3mapImported\\Naga\\'
VENDOR = os.path.join(HERE, 'assets', 'naga')
ICON_DIR = 'ReplaceableTextures\\CommandButtons\\'
DIS_DIR = 'ReplaceableTextures\\CommandButtonsDisabled\\'

# key: archive name. The beings of rf_naga.BEINGS
UNITS = {
    'slave': 'MurgulSlave', 'reaver': 'MurgulReaver', 'gardener': 'CoralGardener', 'myrmidon': 'Myrmidon', 'snapdragon': 'SnapDragon',
    'siren': 'Siren', 'mindflayer': 'MindFlayer', 'slavemaster': 'Slavemaster', 'royalguard': 'RoyalGuard', 'turtle': 'DragonTurtle',
    'couatl': 'Couatl', 'sharkray': 'Sharkray', 'vashj': 'LadyVashj', 'azshara': 'QueenAzshara', 'waverider': 'Waverider', 'najentus': 'Najentus',
}
BUILDINGS = {
    'hall1': 'TempleOfTides', 'hall2': 'QueensCourt', 'hall3': 'EternalPalace', 'coral': 'CoralBed', 'grounds': 'SpawningGrounds',
    'pens': 'SlavePens', 'steamvault': 'Steamvault', 'altar': 'AltarOfTheDepths', 'shrine': 'ShrineOfAzshara', 'hatchery': 'DeepcoilHatchery',
    'tower': 'TidalGuardian', 'tower2': 'VoltscaleGuardian', 'statue': 'StatueOfAzshara', 'market': 'DrownedMarket',
}
WARDS = {'spy': 'TentacleSpy', 'eater': 'SpellEater', 'blockade': 'BubbleBlockade'}      # ng_ward.py
# ng_code.j names those with a capital in its strings
FX = {
    'flood': 'Flood', 'wake': 'Wake', 'splash': 'Splash', 'pool': 'TidePool', 'tidestone': 'Tidestone', 'puddle': 'Puddle', 'geyser': 'Geyser',
    'wave': 'TideWave', 'ring': 'WaveRing', 'storm': 'Maelstrom', 'shield': 'TidalShield', 'shackles': 'Shackles', 'spine': 'SpineMissile',
    'spinehit': 'SpineHit', 'spinestuck': 'SpineStuck', 'spineburst': 'SpineBurst', 'lash': 'Lash', 'collapse': 'Collapse',
    'sirenbolt': 'SirenBolt', 'witchbolt': 'WitchBolt', 'turtleshot': 'TurtleShot', 'vasharrow': 'VashjArrow', 'guardianbolt': 'GuardianBolt',
    'voltbolt': 'VoltBolt',
    'guard1': 'BubbleGuard1', 'guard2': 'BubbleGuard2', 'guard3': 'BubbleGuard3', 'energy': 'EnergyShield', 'orb': 'WaterOrb',
    'healtide': 'OceanHealing', 'nzoth': 'TouchOfNZoth', 'gripped': 'Gripped', 'judgment': 'Judgment', 'retribution': 'Retribution',
    'daze': 'Confusion', 'counter': 'SpellEaten', 'lift': 'GeyserLift', 'queenbolt': 'QueenBolt', 'mindbolt': 'MindBolt',
}
# key: a button of the Reforged map, taken as it is (64 x 64); the ones of its models serve ours too
MAP_ICONS = {
    'sharkray': 'BTNSharkry', 'waverider': 'BTNwaverider', 'azshara': 'BTNNagaQueenAzsharaReforged',
    'sk_hide': 'BTNInvisible_in_Water', 'sk_flake': 'PASFlake_Regeneration', 'sk_spy': 'BTNEyepurple', 'sk_net': 'BTNFishing_Net',
    'sk_resist': 'PASResistant_Shell', 'sk_hard': 'PASHardened_Shell', 'sk_ice': 'ATCIce_Armor', 'sk_geyser': 'BTNGeyser',
    'sk_confusion': 'ATCConfusion', 'sk_shoulder': 'PASOver_Your_Shoulder', 'sk_hypnosis': 'BTNHypnosis', 'sk_transport': 'PASTransport',
    'sk_bubbles': 'ATCBubble_Protection', 'sk_energy': 'BTNEnergy_Shield', 'sk_eater': 'BTNSpell_Eater', 'sk_abolish': 'ATCAbolish_Macig',
    'sk_paralysis': 'PASParalysis', 'sk_blast': 'BTNBubble_Blast', 'sk_retribution': 'BTNRetribution', 'sk_abnegation': 'BTNAbnegation_Aura',
    'sk_dash': 'BTNAqua_Dash', 'sk_ocean': 'BTNOcean_Healing', 'sk_nzoth': "BTNTouch_N'zoth", 'sk_judgment': 'BTNJudgment_Queen',
    'sk_bash': 'PASDeep_Bash', 'sk_depths': 'BTNFrom_the_Depths',
    'rs_flayer1': 'BTNMind_Flayer_Training1', 'rs_flayer2': 'BTNMind_Flayer_Training2', 'rs_gardener1': 'BTNNaga_Coral_Training1',
    'rs_gardener2': 'BTNNaga_Coral_Training2', 'rs_flake': 'BTNFlake_Regeneration', 'rs_resist': 'BTNResistant_Shell', 'rs_hard': 'BTNHardened_Shell',
    'rs_paralysis': 'BTNParalysis', 'rs_abolish': 'BTNAbolish_Macig',
    'it_staff': 'BTNStaff_of_Bubble',
}
# key: the game's button (without BTN)
STOCK_ICONS = {
    'sk_forked': 'ChainLightning', 'sk_static': 'LightningShield', 'sk_frost': 'ColdArrows', 'sk_tempest': 'Monsoon',
    'sk_crushing': 'CrushingWave', 'sk_minion': 'MurgulTideWarrior', 'sk_parasite': 'Parasite',
    'sk_spine': 'ImpalingBolt', 'sk_needles': 'QuillSpray', 'sk_burst': 'GolemThunderclap', 'sk_shield': 'NeutralManaShield',
    'sk_submerge': 'NagaBurrow', 'sk_pool': 'HolyWater', 'sk_soothing': 'HealingSpray', 'sk_shackle': 'EntrapmentWard',
    'sk_whip': 'Bloodlust', 'sk_shellguard': 'HardenedSkin', 'sk_gaze': 'Brilliance', 'sk_tidestone': 'SeaElemental',
    'sk_scales': 'ResistantSkin',
    'up_melee1': 'NagaWeaponUp1', 'up_melee2': 'NagaWeaponUp2', 'up_melee3': 'NagaWeaponUp3',
    'up_armor1': 'NagaArmorUp1', 'up_armor2': 'NagaArmorUp2', 'up_armor3': 'NagaArmorUp3',
    'up_ranged1': 'CreatureAttack', 'up_ranged2': 'ImprovedCreatureAttack', 'up_ranged3': 'AdvancedCreatureAttack',
    'up_shell1': 'CreatureCarapace', 'up_shell2': 'ImprovedCreatureCarapace', 'up_shell3': 'AdvancedCreatureCarapace',
    'rs_siren1': 'SirenAdept', 'rs_siren2': 'SirenMaster',
    'up_lumber1': 'HumanLumberUpgrade1', 'up_lumber2': 'HumanLumberUpgrade2',
    'up_reef1': 'StoneArchitecture', 'up_reef2': 'ArcaniteArchitecture', 'up_reef3': 'ImbuedMasonry',
    'rs_tide1': 'MonsterLure', 'rs_tide2': 'MonsterLure',
}


def model_path(key):
    """the path unit data writes for a model (with .mdl)"""
    for table in (UNITS, BUILDINGS, WARDS, FX):
        if key in table:
            return IMP + table[key] + '.mdl'
    raise KeyError(key)


def fx_path(key):
    return IMP + FX[key] + '.mdl'


def drawn(key):
    """a button of our own: a picture of the finished model (made by _build)"""
    return key not in MAP_ICONS and any(key in t for t in (UNITS, BUILDINGS, WARDS))


def icon_path(key):
    if key in MAP_ICONS or drawn(key):
        return ICON_DIR + 'BTNNaga_%s.blp' % key
    return ICON_DIR + 'BTN%s.blp' % STOCK_ICONS[key]


def dis_path(key):
    return DIS_DIR + 'DISBTNNaga_%s.blp' % key


# --------------------------------------------------------------------------- building the files
MADE = frozenset(UNITS) | frozenset(BUILDINGS) | frozenset(WARDS) | frozenset(FX)
# a being's button is what the eye of its portrait sees: (nearer by, moved right by, moved up by (shares of what is seen), moment of Stand)
BUST = {'ng_%s' % k: v for k, v in {'royalguard': (1.08, .06, 0, .3), 'couatl': (1.08, 0, 0, .3), 'mindflayer': (.94, 0, .08, .5), 'vashj': (2.1, .03, 0, .02),
                                          'slave': (1.25, 0, 0, .3), 'reaver': (1.25, .02, 0, .3), 'siren': (1.5, .02, .06, .3), 'snapdragon': (1.12, .12, .04, .3),
                                          'turtle': (1.05, .10, .10, .3)}.items()}
QUEEN = os.path.join(HERE, 'assets', 'azshara', 'highborne', 'AzsharaHB.mdx')      # her statue wears this head


def _file(key):
    return model_path(key)[:-4] + '.mdx'


def _finished(d):
    import slim
    return slim.round_mdx(slim.trim_keys(d))


# sequences of the Reforged models a game never plays, and what a unit without a hero's death does not need
SCENES = ('Cinematic', 'Morph', 'Portrait 2', 'Portrait 3', 'Portrait Talk 2', 'Stand Alternate', 'Stand Channel', 'Stand Victory', 'Stand Swim 2', 'Stand 3',
          'Death Alternate', 'Spell Throw')
HEROES = ('vashj', 'azshara', 'waverider', 'najentus')
STILL = .0022                                                   # how far the skin may move for fewer keys, a share of the model's height: a third of a unit on the map


def _being(key, d):
    """a Reforged being with the sequences the game plays, its keys thinned out: they have one for each of 30 moments a second"""
    import mdxsmall
    import rf_kit
    import slim
    seen = set()
    def drop(n):
        twice = n in seen
        seen.add(n)
        return twice or n.startswith(SCENES) or key not in HEROES and n.startswith('Dissipate') or key == 'azshara' and n == 'Death Swim'
    d = slim.round_mdx(slim.trim_keys(rf_kit.without(d, drop)))
    e = STILL * mdxsmall.height(d)
    return mdxsmall.shrink(d, e, .35 * e, 1 / 64.0)


def _dull(im):
    """the picture of a button that cannot be used, the way the game's own look"""
    from PIL import Image, ImageFilter
    art = im.convert('RGB').crop((4, 4, 60, 60))
    dull = Image.blend(art, art.convert('L').convert('RGB'), .5).point(lambda v: int(v * .70))
    rim = Image.new('L', (64, 64), 0)
    rim.paste(255, (9, 9, 55, 55))
    out = Image.new('RGB', (64, 64))
    out.paste(dull, (4, 4), rim.filter(ImageFilter.GaussianBlur(3)).crop((4, 4, 60, 60)))
    return out.convert('RGBA')


def _job(job):
    """one part of _build in a process of its own"""
    import importlib
    import texatlas as TA
    kind, a = job[0], job[1:]
    if kind == 'draw':                                          # a region of a page, or a page: whatever the function gives
        return getattr(importlib.import_module(a[0]), a[1])(*a[2:])
    if kind == 'blp':
        return TA.blp(a[0].convert('RGBA'), a[1])
    if kind == 'effect':
        import ng_fx
        return _finished(ng_fx.effect(a[0]))
    if kind == 'ward':
        import ng_ward
        return _finished(ng_ward.ward(a[0]))
    if kind == 'building':
        import ng_halls
        return _finished(ng_halls.building(a[0], None, a[1]))
    if kind == 'altar':                                         # the building and the pictures of the statue on it
        import ng_halls
        import rf_naga
        found = rf_naga.statue()
        return _finished(ng_halls.building('altar', None, {'statue': found})), {p: VA.blp_encode(im) for p, im in found[1].values()}
    if kind == 'being':
        import rf_naga
        d, own = rf_naga.being(a[0])
        return _being(a[0], d), own
    if kind == 'icon':
        import rf_map
        from PIL import Image
        f = next(f for f in (rf_map.get(a[0] + e) for e in ('.dds', '.blp')) if f)
        im = VA._open_image(f).convert('RGB')
        im = (im if im.size == (64, 64) else im.resize((64, 64), Image.LANCZOS)).convert('RGBA')
        return [VA.blp_encode(q, (64, 64)) for q in (im, _dull(im))]
    assert kind == 'button'
    import gamedata
    import ng_halls
    import ng_ward
    import vd_icon as VI
    key, d, worn = a
    VI.VIEW.update(ng_halls.VIEW)
    VI.VIEW.update(ng_ward.VIEW)
    VI.BUST.update(BUST)
    looks, m = VI._materials(d), VI.KB.load(d)
    glows = {i for i, g in enumerate(m.geos) if any(m.tex[q[2]][0] == 2 for q in looks[g.mat])}
    seen = VI.hidden
    VI.hidden = lambda *q: seen(*q) | glows                     # the light at a hero's feet is no part of the picture
    try:
        look = {t: VA.blp_rgba(worn.get(t) or gamedata.read(t)) for t in VA.textures(d) if t}
        return [VA.blp_encode(im, (64, 64)) for im in VI.button('ng_%s' % key, d, look)]
    finally:
        VI.hidden = seen


def _pages(pool):
    """{path: (picture, mask of its used points)} of what many of the race's buildings, wards and effects wear"""
    from PIL import Image
    import ng_art as A
    import ng_fx
    draw = lambda *q: pool.submit(_job, ('draw',) + q)
    parts = {n: draw('ng_art', 'draw', n) for p in A.PAGES for n in A.regions(p)}
    whole = [draw('ng_art', 'page', p) for p in A.PAGES if not A.regions(p)]
    art = {p: (im, Image.new('L', im.size, 255)) for p, im in ng_fx.pictures(pool).items()}
    made = {n: j.result() for n, j in parts.items()}
    for p in A.PAGES:
        if A.regions(p):
            art.update(A.page(p, {n: made[n] for n in A.regions(p)}))
    for j in whole:
        art.update(j.result())
    return art


def _build():
    """files() from the downloads and the art of ng_*.py; a few minutes one after another, so side by side"""
    from concurrent.futures import ProcessPoolExecutor
    out, tex = {}, {}
    # the beings read pictures of 4096 x 4096 points: four at a time
    with ProcessPoolExecutor(4) as few, ProcessPoolExecutor(8) as pool:
        run = {k: few.submit(_job, ('being', k)) for k in sorted(UNITS, key=lambda k: k not in ('azshara', 'turtle', 'waverider', 'vashj', 'siren'))}
        run['altar'] = few.submit(_job, ('altar',))
        art = {p: pool.submit(_job, ('blp', im, used)) for p, (im, used) in _pages(pool).items()}
        rest = {k: pool.submit(_job, ('effect', k)) for k in FX}
        rest.update({k: pool.submit(_job, ('ward', k)) for k in WARDS})
        rest.update({k: pool.submit(_job, ('building', k, {'queen': open(QUEEN, 'rb').read()})) for k in BUILDINGS if k != 'altar'})
        icons = {k: pool.submit(_job, ('icon', f)) for k, f in MAP_ICONS.items()}
        for p, j in art.items():
            VA._add(tex, p, j.result(), 'art')
        for k, j in run.items():
            d, own = j.result()
            for p, b in own.items():
                VA._add(tex, p, b, k)
            VA._add(out, _file(k), d, k)
        for k, j in rest.items():
            VA._add(out, _file(k), j.result(), k)
        named = {t.lower() for d in out.values() for t in VA.textures(d)}
        tex = {p: b for p, b in tex.items() if p.lower() in named}
        btn = {k: pool.submit(_job, ('button', k, out[_file(k)], {t: tex[t] for t in VA.textures(out[_file(k)]) if t in tex})) for k in sorted(MADE) if drawn(k)}
        for k, j in sorted({**btn, **icons}.items()):
            a, b = j.result()
            VA._add(out, icon_path(k), a, k)
            VA._add(out, dis_path(k), b, k)
    out.update(tex)
    import ng_data
    return VA.smaller(out, ng_data)


# --------------------------------------------------------------------------- vendored copy
MODULES = tuple('ng_%s.py' % n for n in ('assets', 'art', 'fx', 'halls', 'kit', 'ward')) + tuple('rf_%s.py' % n for n in ('gear', 'kit', 'lod', 'map', 'murgul', 'naga', 'shot', 'siren', 'vashj')) + (
    'forge.py', 'kitbash.py', 'pnmesh.py', 'texatlas.py', 'hb_art.py', 'hb_energy.py', 'hb_halls.py', 'hb_kit.py', 'hb_moves.py', 'hb_statue.py', 'hb_walls.py', 'hb_warden.py',
    'vd_assets.py', 'vd_clay.py', 'vd_icon.py', 'vd_kit.py')


def _sources():
    import rf_map
    import rf_naga
    return [rf_map.FILE, rf_map.MAPS['deadlands'], QUEEN] + rf_naga.sources()


def have_pack():
    return all(os.path.isfile(f) for f in _sources())


def _stamp():
    h = hashlib.sha1()
    for f in _sources():
        if f.lower().endswith('.w3x'):                          # a whole map: known by its size, which no new version would keep
            h.update(('%s %d' % (os.path.basename(f), os.path.getsize(f))).encode())
        else:
            h.update(open(f, 'rb').read())
    for f in VA.SHRINK + MODULES + ('mdxdown.py',):
        p = os.path.join(HERE, f)
        if not os.path.isfile(p):
            p = os.path.join(MAPGEN, os.path.basename(f))
        h.update(open(p, 'rb').read().replace(b'\r\n', b'\n'))
    return h.hexdigest()


def files():
    """{archive path: bytes} of everything the Naga import: made again when the code that makes it changed, else the
    vendored copy"""
    return VA.vendored(VENDOR, _stamp() if have_pack() else None, _build, 'Naga')


def check(out):
    return VA.check(out)


if __name__ == '__main__':
    import zlib
    f = files()
    tot = sum(len(zlib.compress(v, 6)) for v in f.values())
    print(len(f), 'files, about %.1f MB packed' % (tot / 1048576.0))
    for p in check(f):
        print('problem:', p)
