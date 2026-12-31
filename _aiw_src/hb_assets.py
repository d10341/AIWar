"""The Highborne, the 6th race (hb_data.py, hb_code.j): its models, textures and icons.

files() -> {archive path: bytes}; model_path(key) / icon_path(key) are the paths unit data writes.

The buildings are made here (hb_halls.py, hb_kit.py, hb_art.py; the Altar of the Queen: hb_altar.py; the Sanctum of Artifice: hb_artifice.py),
with buttons drawn from them (vd_icon.py), and so are the spells of the four heroes (hb_lux.py is the kit; hb_watch.py Jarod, hb_glass.py Vashj,
hb_dawn.py Dath'Remar, hb_ley.py Illidan; their buttons: hb_icons.py). The rest comes from the user's downloads (untrusted data: only read, never
executed - run with python -I):
  * the Nightborne v2.02 map (E:\\War3\\Model\\Highborne\\Map): the tower missile, the siege units, spell art and icons. Its
    ten buildings stood here until 2026-12-24 (user: more beautiful, more polygons and texture, new shapes welcome)
  * E:\\War3\\Model\\Highborne\\Hero and \\Unit: the heroes and units. Classic (v800) models are copied with their
    textures (moved under war3mapImported\\Highborne, so no import of the map is replaced); Reforged ones go through
    vd_assets.reforged (LOD 0, diffuse layer, v800). The Reforged-only game textures they borrow (1.31 has none)
    get a texture of the downloads on the same UV layout, else one rfbake.py paints in the meshes' own layout
    (REFORGED; user 2026-12-21: use the folder models although parts are missing, 12-22: the best conversion)
  * the game's Warden (HeroWarden.mdx and its portrait) with the pack's Highborne Warden skin for IronRaven.blp
The converted files are kept in assets\\highborne with stamp.txt: a machine without the downloads builds from those.
"""
import hashlib, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import vd_assets as VA

PACK = r'E:\War3\Model\Highborne'
MAP = os.path.join(PACK, 'Map', 'Nightborne v2.02', 'Nightborne_v2.02.w3x')
IMP = 'war3mapImported\\Highborne\\'
VENDOR = os.path.join(HERE, 'assets', 'highborne')
ICON_DIR = 'ReplaceableTextures\\CommandButtons\\'
TEX_CAP = 256
DIS_DIR = 'ReplaceableTextures\\CommandButtonsDisabled\\'
PAS_DIR = 'ReplaceableTextures\\PassiveButtons\\'

# key (of hb_halls.MAKERS): archive name
BUILDINGS = {
    'hall1': 'Sanctum', 'hall2': 'SpireOfEternity', 'hall3': 'PalaceOfZinAzshari', 'font': 'FontOfEternity',
    'altar': 'AltarOfTheQueen', 'barracks': 'GuardBarracks', 'forge': 'ArcaneForge', 'conclave': 'ArcaneConclave',
    'garden': 'JeweledGarden', 'champions': 'HallOfChampions', 'tower': 'SentinelTower', 'tower2': 'MoonfireTower',
    'tower3': 'ArcaneTower', 'shop': 'Emporium',
}
# Queen Azshara as the Highborne knew her (azshara.py): hb_altar.py carves the statue on the altar after her
QUEEN = os.path.join(HERE, 'assets', 'azshara', 'highborne', 'AzsharaHB.mdx')
# the building in the empty Blacksmith place of the build menu (hb_artifice.py). It stands on the skeleton of the map's Hall
# of Champions, which _remake takes out again
ARTIFICE = 'SanctumOfArtifice'
BONES = ('Nightborne - Enlightment.mdx', 'OldHallOfChampions')
# key: (model in the Nightborne map, archive name) - what the towers shoot, and the map's own siege units (test 3, 2026-12-22:
# trained at the Sanctum of Artifice)
MAP_UNITS = {
    'towermis': ('Nightborne - TowerArcMissile.mdx', 'TowerMissile'),
    'construct': ('Nightborne - Construct.mdx', 'ArcaneConstruct'),
    'bombard': ('Nightborne - CrystalWagonV2.mdx', 'CrystalBombard'),
}
# key: spell or missile art of the Nightborne map (Nightborne - <name>.mdx), for hb_data through fx_path(key).
# User 2026-12-22: grander effects, the Highborne nobler than the common night elves - the stock night elf arrows,
# blink and aura art gave way to the arcane art of that map. The one-shot ones (caster,
# target and script art) are those whose sequence does not loop; Daemonic Arrow and Boomer Scroll SD were left out
# for their Reforged-only (_hd.w3mod) textures, which 1.31 does not have.
MAP_FX = {
    'arrow': 'ArrowMissile', 'counsel_bolt': 'First Councellor Attack', 'astro_bolt': 'AstroProj', 'magister_bolt': 'Magistrix Missile',
    'spellblade': 'Spellblade Missile', 'verdict': 'Final Verdict Missile',
    'crystal_shot': 'Construct Missile', 'glaive': 'VoiletGlaive2',
    'blink_out': 'Blink Blue Target', 'blink_in': 'Warp In (non-loop)', 'claws': "Reaper's Claws Blue",
    'discharge': 'Soul Discharge Blue', 'nova': 'Supernova Pulse', 'rays': 'Restoring Rays 2',
    'band': 'Focusing Band', 'concordance': 'Concordance Aura', 'mana_aura': 'ManaAura',
}
# and the art of the heroes' spells, made here (user 2026-12-30: grander; the design was approved the same day). fx_path(name)
OWN_FX = (
    # Jarod (hb_watch.py)
    'MoonGlaive', 'WatchSeal', 'WatchBond', 'WatchLeash', 'WatchEnd', 'WatchSnap', 'WatchStake', 'RoundMoon', 'MoonTurn', 'MoonCut', 'MoonMark', 'MoonArrow', 'PatrolMoon',
    'PatrolNight', 'PatrolTrail', 'PatrolPaws', 'MoonDust',
    # Vashj (hb_glass.py)
    'RoseArrow', 'FallenCrown', 'QueenMirror', 'GlassFlash', 'PeacockFan', 'FanFlare', 'AweStars', 'HallFloor',
    # Dath'Remar (hb_dawn.py)
    'RoyalHand', 'SunWall', 'PhoenixSlash', 'RoyalSun', 'SunFlare', 'Suns1', 'Suns2', 'Suns3', 'Suns4', 'Suns5', 'Suns6', 'Suns7', 'Suns8',
    # Illidan (hb_ley.py)
    'LeyLine', 'LeyRush', 'LeyTrail', 'LeyStop', 'FistFan', 'FistBlow', 'LeyGeyser', 'FistLight', 'FistShock', 'Eternity')
SPRING = 'Wellspring'                                           # the unit Dath'Remar draws (hb_dawn.wellspring)
# units whose death type decays but whose models have no Decay sequence: mdxdown.retime gives them one on frames of its own,
# else the corpse stood in the bind pose
DECAY_UNITS = ('sorceress', 'archer', 'champion', 'warden', 'bombard')

# key: (pack path, archive name) - classic models, with their portrait when the pack has one
CLASSIC = {
    'servant': (r'Unit\Worker (Elf) and Derivatives\WorkerHighborneV1.00.mdx', 'Servant'),
    'guard': (r'Unit\Moon WarriorMounted version\Moon Warrior.mdx', 'PalaceGuard'),
    'rider': (r'Unit\Moon WarriorMounted version\Moon Warrior Mounted.mdx', 'NightsaberRider'),
    'arcanist': (r'Unit\Sindu (Night Elf Mage)\SinduDZ.mdx', 'Arcanist'),
    'wyrm': (r'Unit\Emerald Dragon\emeralddragon.mdx', 'ArcaneWyrm'),
    'faerie': (r'Unit\Mystery Dragon\mysterydragon.mdx', 'FaerieDragon'),
}


REMADE = ('guard', 'rider', 'servant')      # of CLASSIC: rebuilt by _remake


def _t(name, f):
    """the archive path vd_assets.reforged gives the converted texture f of the model name"""
    return IMP + '%s_%s.blp' % (name, os.path.splitext(f)[0])


SILVER_HAIR = IMP + 'SilverHair.blp'
# Stand-ins for the Reforged-only game textures the models borrow, best first (rfbake.py; user 2026-12-22: keep the
# folder models, find the best conversion):
#   FILE(path): a texture of the downloads on the same UV layout - the same file name, or a repaint rfbake.rank()
#     matched by colour continuity across the model's UV seams (score noted; about 0.3 = a texture on its own model)
#   BAKE(kind): none on disk - rfbake paints one in the meshes' own UV layout in the model's colours
#     ('armor' dark panels with metal rims, 'metal' metal panels with dark rims, 'crystal' glass)
#   an archive path another conversion writes: hair (hair cards need the alpha of a hair texture)
TYRANDE_ASC = os.path.join(PACK, r'Unit\Tyrande Ascended')
AZSHARA = r'E:\War3\Model\Highborn Azshara (Sponsored by Choomba)\Highborn Azshara'
ELUNE = r'E:\War3\Model\Elune The Night Goddess\Elune The Night Goddess'


def FILE(path):
    return ('file', path if os.path.isabs(path) else os.path.join(PACK, path))


def BAKE(kind):
    return ('bake', kind)


TYRANDE_MAIN = FILE(os.path.join(TYRANDE_ASC, 'NightElf_Tyrande_Main_Diffuse.dds'))      # same name (Vashj 0.18)
SORCERESS_MAIN = FILE(os.path.join(TYRANDE_ASC, 'Human_Sorceress_Main_Diffuse.dds'))     # same name
HUNTRESS_MAIN = FILE(r'Unit\highborne spellbreaker\body.dds')       # Sorceress 0.26 (skin, bodice), Archer 0.56
NAISHA_MAIN = FILE(r'Unit\nightelf sylvanus\nightelf sylvanus\nightelf_nightelfsylvanus_main_diffuse.dds')  # Champion 0.23
DRYAD_MAIN = FILE(os.path.join(AZSHARA, 'Azshara_body_diffuse.dds'))                      # Vashj 0.11
# key: (pack path, archive name, texture cap, {Reforged game texture (file name, lower case): stand-in})
REFORGED = {
    'jarod': (r'Hero\Jarod Shadowsong\Jarod Shadowsong\Jarod.mdx', 'Jarod', 256, {
        'neutral_thaloriendawnseeker_sword_diffuse.tif': BAKE('metal'),
        'silvermoon_archway_diffuse.tif': BAKE('metal'),
        'human_spellbreaker_main_diffuse.tif': FILE(os.path.join(ELUNE, 'RS1_ale02.blp')),     # 0.28
        'human_sorceress_main_diffuse.tif': SORCERESS_MAIN,
        'nightelf_maiev_weapon_diffuse.tif': BAKE('metal'),
        'human_spellbreaker_weapon_diffuse.tif': BAKE('metal')}),
    'vashj': (r'Hero\Highborn Lady Vashj\Highborn Lady Vashj\VashjHighborn.mdx', 'Vashj', 256, {
        'human_jennalladeemspring_weapon_diffuse.tif': BAKE('metal'),
        'nightelf_dryad_main_diffuse.tif': DRYAD_MAIN,
        'nightelf_tyrande_main_diffuse.tif': TYRANDE_MAIN,
        'nightelf_naisha_hair_diffuse.tif': SILVER_HAIR,
        'human_archerbloodelf_weapon_diffuse.tif': BAKE('armor'),
        'neutral_anasteriansunstrider_hair_diffuse.tif': SILVER_HAIR}),
    'mage': (r'Hero\Night Elf and Highborne Mage\Highborne Mage\Highborne_Mage.mdx', 'DathRemar', 256, {}),
    'illidan': (r'Hero\Young Illidan Stormrage\Young Illidan Stormrage\Illidan_Young.mdx', 'Illidan', 256, {
        'nightelf_illidan_hair_diffuse.tif': _t('Jarod', 'Jarod_hair_diffuse'),
        'nightelf_demonhunter_hair_diffuse.tif': _t('Jarod', 'Jarod_hair_diffuse'),
        'nightelf_cenarius_upperbody_diffuse.tif': BAKE('armor'),
        'neutral_highelfrunner_main_diffuse.tif': BAKE('armor'),
        'nightelf_druidofthetalon_main_diffuse.tif': BAKE('armor'),
        'nightelf_dryad_main_diffuse.tif': DRYAD_MAIN}),
    'champion': (r'Unit\Aszune (Sponsored by Missing Shadowsong)\Aszune\aszune.mdx', 'QueensChampion', 256, {
        'jaina_staff_diffuse.tif': FILE(r'Unit\Night Elf Jaina (Sponsored by Missing Shadowsong)\Night Elf Jaina'
                                        r'\nejaina_weapon_diffuse.dds'),                    # 0.16
        'nightelf_naisha_main_diffuse.tif': NAISHA_MAIN,
        'nightelf_huntress_mount_diffuse.tif': BAKE('armor'),
        'nightelf_priestessofthemoon_main_diffuse.tif': FILE(os.path.join(AZSHARA, 'Azshara_Head_Diffuse.dds')),  # 0.31
        'nightelf_priestessofthemoon_hair_diffuse.tif': _t('QueensChampion', 'aszune_hair_diffuse')}),
    'sorceress': (r'Unit\Night Elf Jaina (Sponsored by Missing Shadowsong)\Night Elf Jaina\nejaina.mdx', 'Sorceress', 256, {
        'human_jainaproudmoore_weapon_diffuse.tif': BAKE('crystal'),        # the staff's crystal head
        'nightelf_naisha_main_diffuse.tif': NAISHA_MAIN,                    # the hands (0.47)
        'nightelf_huntress_main_diffuse.tif': HUNTRESS_MAIN,               # face, skin and bodice
        'nightelf_tyrande_mountarmor_diffuse.tif': BAKE('armor')}),         # the bracers
    'archer': (r'Unit\nightelf sylvanus\nightelf sylvanus\nightelfsylvanuswindrunner-v2.mdx', 'Archer', 256, {
        'human_sylvanaswindrunner_weapon_diffuse.tif': BAKE('armor'),       # bow, quiver, arrows
        'nightelf_huntress_main_diffuse.tif': HUNTRESS_MAIN,               # the pauldrons
        'nightelf_naisha_hair_diffuse.tif': _t('Archer', 'human_nightelfsylvanus_hair_diffuse')}),
    'spellbreaker': (r'Unit\highborne spellbreaker\spellblade.mdx', 'Spellbreaker', 256, {
        'human_male_corpse_diffuse.tif': _t('Spellbreaker', 'body'),
        'nightelf_tyrande_mountarmor_diffuse.tif': BAKE('metal'),           # the wing blades
        'nightelf_sentry_main_diffuse.tif': BAKE('armor'),
        'nightelf_tyrande_main_diffuse.tif': TYRANDE_MAIN}),
    'phoenix': (r'Unit\Highborne - Arcane Phoenix Summon\Arcane Phoenix - Highborne\Wildone_Highborne_Summon_ArcanePhoenix.mdx',
                'ArcanePhoenix', 256, {}),
    'egg': (r'Unit\Highborne - Arcane Phoenix Summon\ArcanePhoenix_Egg\Wildone_Highborne_Summon_ArcanePhoenixEgg.mdx',
            'ArcanePhoenixEgg', 256, {}),
}
BAKE_SIZE = 128
HAIR_SRC = r'Hero\Night Elf and Highborne Mage\Highborne Mage\Highborne_Hair.dds'

WARDEN = 'Warden'
WARDEN_SKIN = r'Unit\Highborne Warden\LN.blp'
WARDEN_GAME = 'Units\\NightElf\\HeroWarden\\HeroWarden'

# key: icon in the Nightborne map (BTNNightborne - <name>.blp); the buildings have buttons of their own (_remake)
MAP_ICONS = {
    # units and heroes
    'servant': 'Leyweaver', 'guard': 'Arcblade', 'spellbreaker': 'Warpcaster', 'arcanist': 'Magistrix',
    'rider': 'Manasaber Rider', 'warden': 'Dusk Shroud', 'vashj': 'Scryer', 'mage': 'Archivist',
    'illidan': 'Tempomancer',
    # researches
    'melee1': 'NightSword1', 'melee2': 'NightSword2', 'melee3': 'NightSword3',
    'armor1': 'NightArmor1', 'armor2': 'NightArmor2', 'armor3': 'NightArmor3', 'ranged1': 'RangedT1',
    'ranged2': 'RangedT2', 'ranged3': 'RangedT3', 'silk1': 'AegisArmor1', 'silk2': 'AegisArmor2', 'silk3': 'AegisArmor3',
    'vigor': 'Undefeated', 'rs_arc1': 'Archivist - Binding Codex', 'rs_arc2': 'Archivist - Grand Archivum',
    'rs_sor1': 'Astrologer T1', 'rs_sor2': 'Astrologer T2',
    # spells of the units and halls (the heroes': hb_icons.py)
    'sk_shield': 'First Counselor - R Forcefield', 'sk_wblink': 'Redevelop', 'sk_knives': 'VioletGlaive2', 'sk_devotion': 'First Counselor - E', 'sk_font': 'Archivist - Echo of the Past',
    'sk_breath': 'Ethereal Wave', 'sk_infusion': 'First Counselor - W', 'sk_heal': 'Restoring Rays',
    # the Sanctum of Artifice and its units and researches
    'artifice': 'Defense MatixUpg', 'construct': 'Construct', 'bombard': 'Star Navigator',
    'rs_crystals': 'LongGlimmer', 'rs_expulsion': 'Purpose',
}
# key: (pack folder, file name without BTN / DISBTN and .dds)
PACK_ICONS = {
    'jarod': (r'Hero\Jarod Shadowsong\Jarod Shadowsong Icon', 'Jarod'),
    'champion': (r'Unit\Aszune (Sponsored by Missing Shadowsong)\Aszune Icon', 'aszune'),
    'sorceress': (r'Unit\Night Elf Jaina (Sponsored by Missing Shadowsong)\Night Elf Jaina Icon', 'nejaina'),
    'archer': (r'Unit\nightelf sylvanus\Icon', 'nightelfsylvanuswindrunner'),
    'phoenix': (r'Unit\Highborne - Arcane Phoenix Summon\ArcanePhoenix_Icons', '_Wildone_Highborne_Summon_ArcanePhoenix'),
    'egg': (r'Unit\Highborne - Arcane Phoenix Summon\ArcanePhoenix_Egg_Icons', '_Wildone_Highborne_Summon_ArcanePhoenixEgg'),
}


def _fx_name(key):
    import re
    return 'FX_' + re.sub(r'[^A-Za-z0-9]', '', MAP_FX[key])


def fx_path(key):
    """the path ability, unit and script data write for spell or missile art of MAP_FX and OWN_FX (with .mdl)"""
    return IMP + ('FX_' + key if key in OWN_FX else _fx_name(key)) + '.mdl'


def model_path(key):
    """the path unit data writes for a model (with .mdl)"""
    if key in BUILDINGS:
        return IMP + BUILDINGS[key] + '.mdl'
    for table in (MAP_UNITS, CLASSIC, REFORGED):
        if key in table:
            return IMP + table[key][1] + '.mdl'
    if key in ('warden', 'artifice', 'spring'):
        return IMP + {'warden': WARDEN, 'artifice': ARTIFICE, 'spring': SPRING}[key] + '.mdl'
    raise KeyError(key)


def icon_path(key):
    return ICON_DIR + 'BTNHighborne_%s.blp' % key


def passive_path(key):
    """the same without a frame, for the command card of a skill that works by itself"""
    return PAS_DIR + 'PASBTNHighborne_%s.blp' % key


def have_pack():
    return os.path.isfile(MAP) and os.path.isdir(os.path.join(PACK, 'Hero'))


# --------------------------------------------------------------------------- building the files
_mpq = None


def _map():
    global _mpq
    if _mpq is None:
        from mpq import MPQ
        _mpq = MPQ(MAP)
    return _mpq


def _disabled(rgba):
    """the DISBTN look: grey and darker"""
    from PIL import Image
    g = rgba.convert('L').point(lambda v: int(v * 0.55))
    return Image.merge('RGBA', (g, g, g, rgba.getchannel('A')))


def _icon(out, key, rgba):
    rgba = rgba.convert('RGBA').resize((64, 64))
    VA._add(out, icon_path(key), VA.blp_encode(rgba, (64, 64)), key)
    VA._add(out, DIS_DIR + 'DISBTNHighborne_%s.blp' % key, VA.blp_encode(_disabled(rgba), (64, 64)), key)


def _skill_icons(out):
    """sk_<name>: the buttons of the heroes' sixteen skills"""
    import hb_icons
    for n in hb_icons.NAMES:
        _icon(out, 'sk_' + n, hb_icons.framed(n))
    for n in hb_icons.PASSIVE:
        im = hb_icons.bare(n).convert('RGBA')
        VA._add(out, passive_path('sk_' + n), VA.blp_encode(im), n)
        VA._add(out, DIS_DIR + 'DISPASBTNHighborne_sk_%s.blp' % n, VA.blp_encode(_disabled(im)), n)


def _spells(illidan, jarod):
    """what the heroes' spells look like (hb_lux.py): the hands of light are Illidan's own, the glaive is Jarod's"""
    import hb_dawn, hb_fists, hb_glass, hb_ley, hb_lux, hb_watch
    arts = {}
    for more in (hb_watch.effects(hb_fists.glaive(jarod)), hb_glass.effects(), hb_dawn.effects(hb_fists.fist(illidan, *hb_fists.OPEN)), hb_ley.effects(hb_fists.fist(illidan))):
        arts.update(more)
    assert sorted(arts) == sorted(OWN_FX)
    out = {IMP + 'FX_%s.mdx' % n: d for n, d in arts.items()}
    out[IMP + SPRING + '.mdx'] = hb_dawn.wellspring()
    out.update(hb_lux.pictures())
    return out


def _from_map(out, missing, src, arc_name):
    """a model of the Nightborne map under IMP, with the textures the map has (the game has the others)"""
    m = _map()
    try:
        d = m.read(src)
    except KeyError:
        d = None
    if not d:
        missing.append('map model ' + src)
        return
    import mdxdown
    d = mdxdown.mend(d)         # before anything walks it: Supernova Pulse and the Construct missile are written wrong
    paths = {}
    for i, t in enumerate(VA.textures(d)):
        if not t or VA._stock(t):
            continue
        try:
            data = m.read(t)
        except KeyError:
            data = None
        if not data:
            missing.append('%s -> %s' % (src, t))
            continue
        arc = IMP + t.replace('/', '\\').split('\\')[-1].replace('Nightborne - ', '').replace(' ', '')
        VA._add(out, arc, data, src)
        paths[i] = arc
    if paths:
        d = VA.set_texture_paths(d, paths)
    VA._add(out, IMP + arc_name + '.mdx', d, src)


def _nightborne(out, missing):
    m = _map()
    for src, name in [BONES] + list(MAP_UNITS.values()):
        _from_map(out, missing, src, name)
    for key in MAP_FX:
        _from_map(out, missing, 'Nightborne - %s.mdx' % MAP_FX[key], _fx_name(key))
    for key, icon in MAP_ICONS.items():
        d = m.read('BTNNightborne - %s.blp' % icon)
        if not d:
            missing.append('map icon ' + icon)
            continue
        _icon(out, key, VA.blp_rgba(d))


def _classic(out, missing):
    """a classic model, its portrait when the pack has one, and its pack textures under IMP"""
    for key, (rel, name) in CLASSIC.items():
        src = os.path.join(PACK, rel)
        for model, arc in ((src, IMP + name + '.mdx'),
                           (os.path.splitext(src)[0] + '_Portrait.mdx', IMP + name + '_portrait.mdx')):
            if not os.path.isfile(model):
                continue
            import mdxdown
            d = mdxdown.mend(open(model, 'rb').read())
            paths = {}
            for i, t in enumerate(VA.textures(d)):
                if not t or VA._stock(t):
                    continue
                f = VA._find_texture(model, t, PACK)
                if f is None:
                    missing.append('%s -> %s' % (os.path.basename(model), t))
                    continue
                tex = IMP + name + '_' + os.path.basename(f)
                VA._add(out, tex, open(f, 'rb').read(), f)
                paths[i] = tex
            if paths:
                d = VA.set_texture_paths(d, paths)
            VA._add(out, arc, d, model)


def _reforged(out, missing):
    hair = VA._open_image(os.path.join(PACK, HAIR_SRC)).convert('RGBA')
    from PIL import Image
    g = hair.convert('L').point(lambda v: min(255, 150 + int(v * 0.45)))
    VA._add(out, SILVER_HAIR, VA.blp_encode(Image.merge('RGBA', (g, g, g, hair.getchannel('A'))), (256, 256)), 'hair')
    models = []
    for key, (rel, name, cap, subst) in REFORGED.items():
        d, blps = VA.reforged(os.path.join(PACK, rel), name, cap, missing, imp=IMP, pack=PACK,
                              subst=_stand_ins(os.path.join(PACK, rel), subst, missing))
        VA._add(out, IMP + name + '.mdx', d, key)
        models.append(IMP + name + '.mdx')
        for k, v in blps.items():
            VA._add(out, k, v, key)
    _dedupe(out, models)


def _stand_ins(model, subst, missing):
    """subst with its FILE stand-ins opened and its BAKE ones painted (REFORGED)"""
    if not any(isinstance(v, tuple) for v in subst.values()):
        return subst
    import rfbake
    geos = rfbake.geosets(open(model, 'rb').read())
    imgs, out = {}, {}
    for g in geos:
        nm = rfbake.tex_name(g['tex'])
        f = VA._find_texture(model, g['tex'], PACK) if g['tex'].lower().endswith(VA.TEX_EXT) else None
        if f and nm not in imgs:
            imgs[nm] = VA._open_image(f).convert('RGBA')
    for nm, v in subst.items():
        if not isinstance(v, tuple):
            out[nm] = v
        elif v[0] == 'file':
            if not os.path.isfile(v[1]):
                missing.append('%s -> %s' % (os.path.basename(model), v[1]))
                continue
            out[nm] = imgs[nm] = VA._open_image(v[1]).convert('RGBA')
    dark, light = rfbake.palette(geos, imgs)
    for nm, v in subst.items():
        if isinstance(v, tuple) and v[0] == 'bake':
            meshes = [g for g in geos if rfbake.tex_name(g['tex']) == nm]
            if not meshes:
                missing.append('%s: no mesh uses %s' % (os.path.basename(model), nm))
                continue
            out[nm] = rfbake.bake(meshes, v[1], dark, light, BAKE_SIZE)
    return out


def _dedupe(out, models):
    """one copy of the textures two conversions wrote alike (a stand-in two models share): the models point at it"""
    first, alias = {}, {}
    for k in sorted(out):
        if k.startswith(IMP) and k.lower().endswith('.blp'):
            h = hashlib.sha1(out[k]).hexdigest()
            if h in first:
                alias[k.lower()] = first[h]
            else:
                first[h] = k
    if not alias:
        return
    for m in models:
        paths = {i: alias[t.lower()] for i, t in enumerate(VA.textures(out[m])) if t.lower() in alias}
        if paths:
            out[m] = VA.set_texture_paths(out[m], paths)
    for k in [k for k in out if k.lower() in alias]:
        del out[k]


def _warden(out, missing):
    import gamedata
    skin = IMP + 'WardenSkin.blp'
    VA._add(out, skin, open(os.path.join(PACK, WARDEN_SKIN), 'rb').read(), 'warden')
    for suffix in ('', '_portrait'):
        d = gamedata.read(WARDEN_GAME + suffix + '.mdx')
        if not d:
            missing.append('game ' + WARDEN_GAME + suffix)
            continue
        paths = {i: skin for i, t in enumerate(VA.textures(d)) if t.lower() == 'textures\\ironraven.blp'}
        VA._add(out, IMP + WARDEN + suffix + '.mdx', VA.set_texture_paths(d, paths), 'warden')


def _retime(out):
    """every model through mdxdown.retime: a sequence that shares frames with an earlier one (the Archer's Stand 5,
    Stand Hit 1 and Attack 2, the Phoenix's Stand 4 and 5) gets frames of its own, and DECAY_UNITS and the skeleton
    of the Sanctum of Artifice get Decay sequences - the game showed the bind pose (a T-pose) for both"""
    import mdxdown
    decay = {(IMP + BONES[1] + '.mdx').lower(): ('Decay',)}
    for key in DECAY_UNITS:
        decay[(model_path(key)[:-4] + '.mdx').lower()] = ('Decay Flesh', 'Decay Bone')
    for arc in [k for k in out if k.lower().endswith('.mdx')]:
        try:
            out[arc] = mdxdown.retime(out[arc], decay.get(arc.lower(), ()))
        except mdxdown.Unsupported:
            pass


def _pack_icons(out):
    for key, (folder, base) in PACK_ICONS.items():
        _icon(out, key, VA._open_image(os.path.join(PACK, folder, 'BTN' + base + '.dds')))


def _slim(out):
    """what MapGen's slim step does to the other imports (preset 'max', the user's choice): textures at most 256
    (their own smaller mipmap levels), cinematic and portrait-talk sequences and redundant bone keys dropped; JPEG
    BLPs that say 9 alpha bits (night elf skins) say 8"""
    import struct
    import slim
    for k, v in list(out.items()):
        low = k.lower()
        if low.endswith('.mdx'):
            out[k] = slim.slim_mdx(v, low.endswith('_portrait.mdx'))[0]
        elif low.endswith('.blp') and not low.startswith('replaceabletextures\\command'):
            if v[:4] == b'BLP1' and struct.unpack_from('<I', v, 4)[0] == 0 and struct.unpack_from('<I', v, 8)[0] > 8:
                v = v[:8] + struct.pack('<I', 8) + v[12:]
            out[k] = slim.cap_blp(v, TEX_CAP)


def _used_textures(d):
    """numbers of the textures the visible parts of a v800 model name: geosets, ribbons, particles"""
    import struct
    import mdxdown as M
    ch = dict(M._chunks(d))
    mats, o, b = [], 0, ch[b'MTLS']
    while o < len(b):
        n = struct.unpack_from('<I', b, o)[0]
        tex, r = set(), o + 20
        for _ in range(struct.unpack_from('<I', b, o + 16)[0]):
            z = struct.unpack_from('<I', b, r)[0]
            tex.add(struct.unpack_from('<I', b, r + 12)[0])
            q = r + 28
            while q < r + z:                                    # KMTF: textures shown one after the other
                cnt, it = struct.unpack_from('<II', b, q + 4)
                step = 8 if it < 2 else 16
                if b[q:q + 4] == b'KMTF':
                    tex |= {struct.unpack_from('<I', b, q + 16 + k * step + 4)[0] for k in range(cnt)}
                q += 16 + cnt * step
            r += z
        mats.append(tex)
        o += n
    use = set()
    for g in M._parse_geosets(ch[b'GEOS'], 800):
        use |= mats[struct.unpack_from('<I', g['head'], 0)[0]]
    for tag, at in ((b'PRE2', 155), (b'RIBB', 44)):
        b, o = ch.get(tag, b''), 0
        while o < len(b):
            n = struct.unpack_from('<I', b, o)[0]
            v = struct.unpack_from('<I', b, o + 4 + struct.unpack_from('<I', b, o + 4)[0] + at)[0]
            use |= {v} if tag == b'PRE2' else mats[v]
            o += n
    return use


def _remake_job(job):
    """one part of _remake in a process of its own: ([models], {texture path: BLP}); a button: its two pictures as BLPs"""
    import texatlas as TA
    kind, a = job[0], job[1:]
    if kind == 'button':
        import hb_altar
        import hb_halls as H
        import vd_icon
        key, d, pics = a
        vd_icon.VIEW.update(H.VIEW)
        vd_icon.VIEW.update(hb_altar.VIEW)
        look = {t: VA.blp_rgba(b) for t, b in pics.items()}
        return [VA.blp_encode(im, (64, 64)) for im in vd_icon.button(H.ICON % key, d, look)], {}
    if kind == 'altar':                                         # the queen's statue wears a picture of its own
        import hb_altar
        d, pics = hb_altar.altar(a[0])
        return [d], {k: TA.blp(im.convert('RGBA'), mask) for k, (im, mask) in pics.items()}
    if kind == 'building':
        import hb_halls as H
        return [H.building(a[0], figures=a[1])], {}
    if kind == 'page':                                          # what the buildings wear
        import hb_art
        got, rest = [(None, hb_art.page(a[0]))], []
    elif kind == 'walls':
        import hb_build as B
        got, rest = [(None, B.pictures())], []
    elif kind == 'warriors':                                      # the guard; the rider wears the same body
        import hb_remake as H
        import hb_rider as R
        R._old_rider = a[1]
        got = [H.guard(a[0]), R.rider(a[1], H._warrior)]
        face = H.warrior_portrait(a[2], H._warrior)[0]
        rest = [face, face]
    elif kind == 'servant':
        import hb_servant as V
        got, rest = [V.servant(a[0])], [V.portrait(a[1])[0]]
    elif kind == 'warden':
        import hb_warden as W
        got = [W.warden(a[0])]
        rest = [W.warden_portrait(a[1], W._made)[0]]
    else:
        import hb_bombard as B
        import hb_construct as C
        got, rest = [{'construct': C.construct, 'bombard': B.bombard}[kind](a[0])], []
    tex = {}
    for q in got:
        tex.update(q[1])
    return [q[0] for q in got if q[0]] + rest, {k: TA.blp(im.convert('RGBA'), mask) for k, (im, mask) in tex.items()}


def _remake(out):
    """the buildings (hb_halls), the Sanctum of Artifice (hb_artifice), and
    the pack's low-poly units (REMADE: 581 to 1410 triangles; the Warden 685, the Construct 679, the Bombard 558)
    rebuilt with real detail - bodies, living faces, armour and tools from the pack's Reforged models, or made here
    (hb_remake, hb_rider, hb_servant, hb_warden, hb_construct, hb_bombard) - on their own old skeletons: sequences,
    events, gore and collision stay as they were. Comes after _slim: the new textures stay at 1024, the portraits keep
    their talk"""
    from concurrent.futures import ProcessPoolExecutor
    import hb_art
    g, r, s = (IMP + CLASSIC[k][1] for k in REMADE)
    w, c, b = IMP + WARDEN, IMP + MAP_UNITS['construct'][1], IMP + MAP_UNITS['bombard'][1]
    house = {k: IMP + n + '.mdx' for k, n in BUILDINGS.items()}
    bones = IMP + BONES[1] + '.mdx'
    mine = [n + q + '.mdx' for n in (g, r, s, w, c, b) for q in ('', '_portrait') if n + q + '.mdx' in out]
    old = {t.lower() for m in mine + [bones] for t in VA.textures(out[m]) if t}
    skeleton = out.pop(bones)
    face = out[g + '_portrait.mdx']
    jobs = [((g + '.mdx', r + '.mdx', g + '_portrait.mdx', r + '_portrait.mdx'), ('warriors', out[g + '.mdx'], out[r + '.mdx'], face)),
            ((s + '.mdx', s + '_portrait.mdx'), ('servant', out[s + '.mdx'], face)),
            ((w + '.mdx', w + '_portrait.mdx'), ('warden', out[w + '.mdx'], out[w + '_portrait.mdx'])),
            ((c + '.mdx',), ('construct', out[c + '.mdx'])), ((b + '.mdx',), ('bombard', out[b + '.mdx'])), ((), ('walls',))]
    jobs += [((), ('page', n)) for n in hb_art.PAGES]
    queen = {'model': open(QUEEN, 'rb').read(), 'pictures': {os.path.basename(f).lower(): open(f, 'rb').read() for f in _queen_wears()}}
    jobs += [((house['altar'],), ('altar', queen))]
    jobs += [((house[k],), ('building', k, None)) for k in house if k not in ('altar', 'champions')]
    tex = {}
    with ProcessPoolExecutor(12) as pool:                       # side by side: minutes one after another
        def take(names, job):
            models, pics = job.result()
            assert len(names) == len(models)
            out.update(zip(names, models))
            tex.update(pics)
        run = [(n, pool.submit(_remake_job, j)) for n, j in jobs]
        take(*run.pop(0))                                       # the rider's nightsaber guards the Hall of Champions, in marble
        run.append(((house['champions'],), pool.submit(_remake_job, ('building', 'champions', {'saber': out[r + '.mdx']}))))
        for q in run:
            take(*q)
        wears = lambda k: {t: tex[t] for t in VA.textures(out[house[k]]) if t in tex}
        for k, q in [(k, pool.submit(_remake_job, ('button', k, out[house[k]], wears(k)))) for k in house]:
            take((icon_path(k), DIS_DIR + 'DISBTNHighborne_%s.blp' % k), q)
    import hb_artifice                                          # shows parts of the finished Construct and Bombard
    import texatlas as TA
    mine.append(IMP + ARTIFICE + '.mdx')
    out[mine[-1]], pics, _ = hb_artifice.artifice(skeleton, out[c + '.mdx'], out[b + '.mdx'])
    tex.update({k: TA.blp(im.convert('RGBA'), mask) for k, (im, mask) in pics.items() if k not in tex})
    out.update(tex)
    for m in mine:                                              # old textures nothing shows any more
        use, t = _used_textures(out[m]), VA.textures(out[m])
        new = next(p for p in t if p in tex)
        paths = {i: new for i, p in enumerate(t) if p and i not in use}
        if paths:
            out[m] = VA.set_texture_paths(out[m], paths)
    named = {t.lower() for k, d in out.items() if k.lower().endswith('.mdx') for t in VA.textures(d)}
    for k in [k for k in out if k.lower().endswith('.blp') and (k.lower() in old or k.startswith((g + '_', r + '_', s + '_'))) and k.lower() not in named]:
        del out[k]


def _build():
    out, missing = {}, []
    _nightborne(out, missing)
    _classic(out, missing)
    _reforged(out, missing)
    _warden(out, missing)
    _pack_icons(out)
    _retime(out)
    if missing:
        raise SystemExit('Highborne files not found in the pack, the map nor the game:\n  ' + '\n  '.join(missing))
    import hb_fists
    he, jarod = IMP + REFORGED['illidan'][1] + '.mdx', IMP + REFORGED['jarod'][1] + '.mdx'
    arts = _spells(out[he], out[jarod])                         # (from the models before _slim takes anything out)
    out[he] = hb_fists.illidan(out[he])
    _slim(out)
    for k, d in arts.items():
        VA._add(out, k, d, 'spells')
    _remake(out)
    _skill_icons(out)
    import slim
    out = {k: slim.round_mdx(slim.trim_keys(v)) if k.lower().endswith('.mdx') else v for k, v in out.items()}
    import hb_data
    return VA.smaller(out, hb_data)


# --------------------------------------------------------------------------- vendored copy
def _queen_wears():
    d = os.path.dirname(QUEEN)
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith('.blp')]


def _sources():
    fs = [MAP, os.path.join(PACK, HAIR_SRC), os.path.join(PACK, WARDEN_SKIN)]
    fs += [os.path.join(PACK, r) for r, _ in CLASSIC.values()]
    fs += [os.path.join(PACK, r[0]) for r in REFORGED.values()]
    fs += sorted({v[1] for r in REFORGED.values() for v in r[3].values() if isinstance(v, tuple) and v[0] == 'file'})
    fs += [os.path.join(PACK, f, 'BTN' + b + '.dds') for f, b in PACK_ICONS.values()]
    import hb_remake, hb_servant
    fs += [os.path.join(PACK, r) for r in hb_remake.SRC.values()] + [os.path.join(PACK, hb_servant.FILES % 'Mage_Main')]
    fs += [TYRANDE_MAIN[1], os.path.join(PACK, HUNTRESS_MAIN[1])]
    import hb_icons
    return fs + [QUEEN] + _queen_wears() + hb_icons.files()


def _stamp():
    h = hashlib.sha1()
    for f in _sources():
        h.update(os.path.basename(f).encode())
        h.update(open(f, 'rb').read())
    for f in VA.SHRINK + ('hb_assets.py', 'vd_assets.py', 'rfbake.py', 'mdxdown.py',
              'kitbash.py', 'texatlas.py', 'forge.py', 'hb_remake.py', 'hb_rider.py', 'hb_servant.py', 'hb_warden.py', 'hb_energy.py',
              'hb_construct.py', 'hb_bombard.py', 'pnmesh.py', 'hb_walls.py', 'hb_build.py', 'hb_artifice.py', 'hb_art.py',
              'hb_kit.py', 'hb_halls.py', 'hb_statue.py', 'hb_altar.py', 'hb_moves.py', 'hb_fists.py', 'hb_seals.py', 'hb_lux.py', 'hb_watch.py',
              'hb_glass.py', 'hb_dawn.py', 'hb_ley.py', 'hb_icons.py', 'he_fx.py', 'ng_fx.py', 'vd_kit.py', 'vd_clay.py', 'vd_icon.py', 'rf_kit.py', 'rf_lod.py'):
        p = os.path.join(HERE, f)
        if not os.path.isfile(p):
            p = os.path.join(MAPGEN, os.path.basename(f))
        h.update(open(p, 'rb').read().replace(b'\r\n', b'\n'))
    return h.hexdigest()


def files():
    """{archive path: bytes} of everything the Highborne import: converted again when the downloads changed (or the
    converters did), else the vendored copy"""
    return VA.vendored(VENDOR, _stamp() if have_pack() else None, _build, 'Highborne')


def check(out):
    """what is wrong with the files; the golden light of Dath'Remar's spells is the High Elves' (he_fx.py), whose pictures every map has too"""
    import he_assets
    wear = {x.lower() for k, v in out.items() if k.lower().endswith('.mdx') for x in VA.textures(v) if x and x.lower().startswith('war3mapimported\\highelf\\')}
    return VA.check(dict({k: v for k, v in he_assets.files().items() if k.lower() in wear}, **out))


if __name__ == '__main__':
    import zlib
    f = files()
    tot = sum(len(zlib.compress(v, 6)) for v in f.values())
    print(len(f), 'files, about %.1f MB packed' % (tot / 1048576.0))
    for p in check(f):
        print('problem:', p)
