"""The Void race (vd_data.py): the models, textures and icons it takes from the user's pack E:\\War3\\Model\\Void.

files() -> {archive path: bytes}, MODEL (key -> archive path of the .mdx, as unit data writes it, with .mdl)

Every model is copied with the textures it names: a texture that the game already has (Textures\\Flare.blp, ...) is
NOT imported, even when the pack ships a file of that name - an import would change the stock texture map-wide.
A texture found in the pack is imported at the exact path the model names.

Three models need work first (2026-12-20, Pillow 12.3 in the user site-packages):
  * Void Golem (Reforged, v1000): popcorn emitters dropped (their node ids leave the id list), HD materials cut to
    their diffuse layer, mdxdown.downgrade to v800; its 2048 DDS diffuse gets the emissive layer added and becomes a
    1024 palette BLP1
  * Dimensius the All-Devouring: the 2048 JPEG textures become 1024 palette BLPs (17 MB -> 2 MB zipped)
  * the Void Golem icons are DDS: 64 x 64 BLPs
The pack is untrusted data: only read here, never executed (run with python -I).
"""
import glob, hashlib, io, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
for _p in (HERE, MAPGEN):
    if _p not in sys.path:
        sys.path.append(_p)
USER_SITE = os.path.join(os.path.expanduser('~'), 'AppData', 'Roaming', 'Python',
                         'Python%d%d' % sys.version_info[:2], 'site-packages')
if os.path.isdir(USER_SITE) and USER_SITE not in sys.path:
    sys.path.append(USER_SITE)

PACK = r'E:\War3\Model\Void'
VENDOR = os.path.join(HERE, 'assets', 'void')      # what files() makes, for machines without the pack
IMP = 'war3mapImported\\Void\\'
SHRINK = ('slim.py', 'squeeze.py', 'mdxsmall.py', 'blpsmall.py')      # part of what the vendored copies are made with

# key: (path in the pack, archive name) - the archive name is what unit data names, with .mdl
MODELS = {
    'hall1':   (r'Building\Voidspawn Building Pack\Void-crafted Hall\VoidCraftedHall.mdx', 'VoidCraftedHall'),
    'hall2':   (r'Building\Voidspawn Building Pack\Town Hall-Nethershrine\ShrineOfAther_2010.mdx', 'Nethershrine'),
    'hall3':   (r'Building\Voidspawn Building Pack\Town Hall-Great Rift\GreatRift.mdx', 'GreatRift'),
    'siphon':  (r'Building\Voidspawn Building Pack\Drained Goldmine\DrainedGoldmine.mdx', 'VoidSiphon'),
    'bunker':  (r'Building\Voidspawn Building Pack\Shadow Bunker Purple\ShadowBunkerPurple.mdx', 'ShadowBunker'),
    'tower':   (r'Building\Voidspawn Building Pack\ShadowBunkerOrange.mdx', 'VoidBunker'),
    'altar':   (r'Building\Voidspawn Building Pack\Altar of Abyss Purple\AltarOfAbyssPurple.mdx', 'AltarOfTheAbyss'),
    'rift':    (r'Building\Voidspawn Building Pack\Abyss Rift\AbyssRift.mdx', 'AbyssRift'),
    'gate':    (r'Building\Voidspawn Building Pack\Aether Gate\Aethergate_2010.mdx', 'VoidGate'),
    'bastion': (r'Building\Voidspawn Building Pack\Town Hall-Basion of Lament\BastionOfLament.mdx', 'BastionOfLament'),
    'prison':  (r'Building\Voidspawn Building Pack\Prisons of the Tortured\PrisonsOfTheTortured.mdx', 'PrisonOfTheTortured'),
    'dshrine': (r'Building\Voidspawn Building Pack\Town Hall-Dark Shrine X2\DarkShrineX2.mdx', 'DarkShrine'),
    'spire':   (r'Building\Voidspawn Building Pack\Town Hall-Sliver Shatter 4\SliverShatter4.mdx', 'ShatterSpire'),
    'shop':    (r'Building\Voidspawn Building Pack\Town Hall-Mannoroth Head Shrine Purple\Shrine.mdx', 'ShrineOfWhispers'),
    'tree':    (r'Building\Crystalsong Tree\Tree_CrystalsongForest.mdx', 'CrystalsongTree'),
    'naaru':   (r'Unit\Naaru COLOR VARIATIONS\Naaru (Red)\NaaruRed.mdx', 'NaaruShard'),
    'witch':   (r'Unit\Eredar Witch\EredarWitchRed.mdx', 'RiftWitch'),
    'sorc':    (r'Unit\Eredar Witch\EredarWitchPurple.mdx', 'VoidSorceress'),
    'terror':  (r'Unit\Void Terror (WOW)\VoidTerror.mdx', 'VoidTerror'),
    'lord':    (r'Unit\The Void Lord\VoidLord.mdx', 'VoidLord'),
    'thrash':  (r'Unit\Void Thrasher Walker (Starcraft 2)\Void Thrasher Walker\Void_Thrasher_Walker.mdx', 'VoidThrasher'),
    'ndragon': (r'Unit\Nether Dragon (WOW)\Nether Dragon (Purple)\NetherdragonPurple.mdx', 'NetherDragon'),
    'nhallish': (r'Hero\Nhallish Shadowmoon Burial Grounds Boss - Undead Void Revenant\Nhallish Shadowmoon Burial Grounds Void Revenant\Nhallish.mdx', 'Nhallish'),
    'anomalus': (r'Hero\Arcane Wraith COLOR VARIATIONS\Arcane Wraith\ArcaneVoidWraith.mdx', 'Anomalus'),
    'hydra':   (r'Unit\Purple Armored Hydra\Hero Purple Armored Hydra\HeroAncientHydra4.mdx', 'AbyssalHydra'),
    'dimensius': (r'Hero\Dimensius the All-Devouring\Dimensius_06.mdx', 'DimensiusAllDevouring'),
    'vbolt1':  (r'Skill\Void Missiles\Voidbolt Minor.mdx', 'VoidboltMinor'),
    'vbolt2':  (r'Skill\Void Missiles\Voidbolt Medium.mdx', 'VoidboltMedium'),
    'vbolt3':  (r'Skill\Void Missiles\Voidbolt Major.mdx', 'VoidboltMajor'),
    'vball1':  (r'Skill\Void Missiles\Voidball Minor.mdx', 'VoidballMinor'),
    'vball3':  (r'Skill\Void Missiles\Voidball Major.mdx', 'VoidballMajor'),
    'varrow':  (r'Skill\Void Missiles\Void Arrow.mdx', 'VoidArrow'),
    'vrain':   (r'Skill\Void Rain\Void Rain.mdx', 'VoidRain'),
    'vrainm':  (r'Skill\Void Rain\Void Rain Missile.mdx', 'VoidRainMissile'),
}
# portraits next to their model (the game looks for <model>_portrait)
PORTRAITS = {
    'witch': r'Unit\Eredar Witch\EredarWitchRed_portrait.mdx',
    'sorc': r'Unit\Eredar Witch\EredarWitchPurple_portrait.mdx',
}
# Void Teleport: Caster (where a unit leaves), Target (where it arrives), To (the gate's open portal); the plain files
# are purple, the others one per player colour
TELE_COLOURS = ['', 'Blue', 'Green', 'Orange', 'Pink', 'Red', 'Silver', 'Teal', 'Yellow']
TELE_DIR = r'Building\Void Teleport'

GOLEM_ICONS = r'Unit\Void Golem\Void Golem Icons'

ICONS = {   # key: (pack path or None for a stock icon, archive name / stock path)
    'hall1': (r'Building\Voidspawn Building Pack\BTNVoidcraftedHall\BTNVoidcraftedHall.blp', None),
    'hall2': (r'Building\Voidspawn Building Pack\BTNNethershrine\BTNNethershrine.blp', None),
    'hall3': (r'Building\Voidspawn Building Pack\BTNVoidHallUp1\BTNVoidHallUp1.blp', None),
    'bunker': (r'Building\Voidspawn Building Pack\BTNShadowbunkerPurple\BTNShadowbunkerPurple.blp', None),
    'tower': (r'Building\Voidspawn Building Pack\BTNShadowbunker\BTNShadowbunker.blp', None),
    'altar': (r'Building\Voidspawn Building Pack\BTNAltarOfAbyss\BTNAltarOfAbyss.blp', None),
    'rift': (r'Building\Voidspawn Building Pack\BTNAbyssRiftPurple\BTNAbyssRiftPurple.blp', None),
    'gate': (r'Building\Voidspawn Building Pack\BTNAethergate\BTNAethergate.blp', None),
    'prison': (r'Building\Voidspawn Building Pack\BTNPrisonsOfTheTortured\BTNPrisonsOfTheTortured.blp', None),
    'spire': (r'Building\Voidspawn Building Pack\BTNAetherGate2017\BTNAetherGate2017.blp', None),
    'nhallish': (r'Hero\Nhallish Shadowmoon Burial Grounds Boss - Undead Void Revenant\Nhallish Warcraft III Classic - Void Revenant\BTNNhallish.blp', None),
    'anomalus': (r'Hero\Arcane Wraith COLOR VARIATIONS\assets\Anomalus\BTNBOSSAnomalus.blp', None),
    'thrash': (r'Unit\Void Thrasher Walker (Starcraft 2)\assets\Void Thrasher Walker (Starcraft 2)\BTNVoidThrasher.blp', None),
    'golem': ((GOLEM_ICONS, 'VoidGolem'), None),
    'azeroth': ((r'Hero\Prime Worldsoul Azeroth  (Sponsored by Missing Shadowsong)\Prime Worldsoul Azeroth Icon', 'Azeroth'), None),
}
ICON_DIR = 'ReplaceableTextures\\CommandButtons\\'
DIS_DIR = 'ReplaceableTextures\\CommandButtonsDisabled\\'


def model_path(key):
    """the path unit data writes for a model (with .mdl)"""
    return IMP + (MODELS[key][1] if key in MODELS else REFORGED[key][1]) + '.mdl'


def tele_path(colour, kind):
    """Void Teleport effect: kind Caster / Target / To"""
    return IMP + 'VoidTeleport%s%s.mdl' % (colour, kind)


def icon_path(key):
    return ICON_DIR + 'BTNVoid_%s.blp' % key


def have_pack():
    return os.path.isdir(PACK)


# --------------------------------------------------------------------------- MDX helpers
def _chunks(d):
    p = 4
    while p + 8 <= len(d):
        tag = d[p:p + 4]
        n = struct.unpack_from('<I', d, p + 4)[0]
        yield tag, d[p + 8:p + 8 + n]
        p += 8 + n


def textures(d):
    for tag, body in _chunks(d):
        if tag == b'TEXS':
            return [body[i * 268 + 4:i * 268 + 264].split(b'\0')[0].decode('latin1') for i in range(len(body) // 268)]
    return []


def replaceable_ids(d):
    for tag, body in _chunks(d):
        if tag == b'TEXS':
            return [struct.unpack_from('<I', body, i * 268)[0] for i in range(len(body) // 268)]
    return []


def drop_corn(data):
    """remove the CORN (popcorn) chunk of a 900/1000 model: its node ids leave the id list, later node ids and
    parents move down, PIVT loses their pivots. Refused when any node has a popcorn emitter as its parent."""
    import mdxdown as M
    ch = list(M._chunks(data))
    corn = dict(ch).get(b'CORN')
    if corn is None:
        return data
    p, gone = 0, []
    while p < len(corn):
        sz = struct.unpack_from('<I', corn, p)[0]
        gone.append(struct.unpack_from('<i', corn, p + 88)[0])
        p += sz
    gone = sorted(gone)

    def new_id(i):
        if i in gone:
            raise M.Unsupported('a node hangs under popcorn emitter %d' % i)
        return i - sum(1 for g in gone if g < i) if i >= 0 else i
    out = b'MDLX'
    for tag, body in ch:
        if tag == b'CORN':
            continue
        if tag in M.NODE_CHUNKS:
            b = bytearray(body)
            for o in M._node_offsets(tag, body):
                oid, par = struct.unpack_from('<ii', b, o + 84)
                struct.pack_into('<ii', b, o + 84, new_id(oid), new_id(par))
            body = bytes(b)
        elif tag == b'PIVT':
            piv = [body[12 * i:12 * i + 12] for i in range(len(body) // 12)]
            body = b''.join(v for i, v in enumerate(piv) if i not in gone)
        out += M._chunk(tag, body)
    return out


def v1100_to_1000(data):
    """a version 1100 / 1200 model (newer Reforged editors, e.g. Highborne Azshara) in the version 1000 layout the rest of
    this file and mdxdown read: there a layer lists its textures itself (hd flag, count, (texture id, semantic) pairs),
    in 1000 an HD material has a shader name and one layer per texture. Only the materials and VERS differ."""
    import mdxdown as M
    ch = list(M._chunks(data))
    ver = next(struct.unpack('<I', b)[0] for t, b in ch if t == b'VERS')
    if ver <= 1000:
        return data
    out = b'MDLX'
    for tag, body in ch:
        if tag == b'VERS':
            body = struct.pack('<I', 1000)
        elif tag == b'MTLS':
            nb, p = b'', 0
            while p < len(body):
                inc, prio, flags = struct.unpack_from('<III', body, p)
                assert body[p + 12:p + 16] == b'LAYS', 'material layout'
                n = struct.unpack_from('<I', body, p + 16)[0]
                q = p + 20
                lays, hd = [], False
                for _ in range(n):
                    linc = struct.unpack_from('<I', body, q)[0]
                    L = body[q:q + linc]
                    flag, cnt = struct.unpack_from('<II', L, 52)
                    tracks = L[60 + 8 * cnt:]
                    assert b'KMTF' not in tracks, 'texture tracks'
                    ids = [struct.unpack_from('<I', L, 60 + 8 * k)[0] for k in range(cnt)] or [struct.unpack_from('<I', L, 12)[0]]
                    hd = hd or (flag == 1 and cnt > 1)
                    for k, tid in enumerate(ids):
                        b = L[4:12] + struct.pack('<I', tid) + L[16:52] + (tracks if k == 0 else b'')
                        lays.append(struct.pack('<I', 4 + len(b)) + b)
                    q += linc
                shader = (b'Shader_HD_DefaultUnit' if hd else b'').ljust(80, b'\0')
                m = struct.pack('<II', prio, flags) + shader + b'LAYS' + struct.pack('<I', len(lays)) + b''.join(lays)
                nb += struct.pack('<I', 4 + len(m)) + m
                p += inc
            body = nb
        out += M._chunk(tag, body)
    return out


def hd_to_sd(data):
    """HD materials (a shader name) -> plain materials with only their first layer (the diffuse map)"""
    import mdxdown as M
    ch = list(M._chunks(data))
    ver = next(struct.unpack('<I', b)[0] for t, b in ch if t == b'VERS')
    out = b'MDLX'
    for tag, body in ch:
        if tag == b'MTLS' and ver > 800:
            nb = b''
            p = 0
            while p < len(body):
                inc, prio, flags = struct.unpack_from('<III', body, p)
                q = p + 12
                shader = body[q:q + 80].split(b'\0')[0]
                q += 80
                n = struct.unpack_from('<I', body, q + 4)[0]
                q += 8
                lays = []
                for _ in range(n):
                    linc = struct.unpack_from('<I', body, q)[0]
                    lays.append(body[q:q + linc])
                    q += linc
                if shader:
                    lays = lays[:1]
                m = struct.pack('<II', prio, flags) + b'\0' * 80 + b'LAYS' + struct.pack('<I', len(lays)) + b''.join(lays)
                nb += struct.pack('<I', 4 + len(m)) + m
                p += inc
            body = nb
        out += M._chunk(tag, body)
    return out


def set_texture_paths(data, paths):
    """{texture index: new path} in the TEXS chunk"""
    import mdxdown as M
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'TEXS':
            b = bytearray(body)
            for i, pth in paths.items():
                b[i * 268 + 4:i * 268 + 264] = pth.encode('latin1').ljust(260, b'\0')
            body = bytes(b)
        out += M._chunk(tag, body)
    return out


# --------------------------------------------------------------------------- BLP1 (palette, 8-bit alpha, mips)
def blp_encode(img, size=None):
    from PIL import Image
    img = img.convert('RGBA')
    if size and img.size != size:
        img = img.resize(size, Image.LANCZOS)
    w, h = img.size
    q = img.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = (q.getpalette()[:768] + [0] * 768)[:768]
    palimg = Image.new('P', (1, 1))
    palimg.putpalette(pal)
    pm = img.convert('RGBa')
    levels = [q.tobytes() + img.getchannel('A').tobytes()]
    for lv in range(1, min(16, max(w, h).bit_length())):
        m = pm.resize((max(1, w >> lv), max(1, h >> lv)), Image.BOX).convert('RGBA')
        levels.append(m.convert('RGB').quantize(palette=palimg, dither=Image.Dither.NONE).tobytes()
                      + m.getchannel('A').tobytes())
    palb = bytes(v for i in range(256) for v in (pal[3 * i + 2], pal[3 * i + 1], pal[3 * i], 0))
    offs, sizes, pos = [], [], 156 + 1024
    for L in levels:
        offs.append(pos)
        sizes.append(len(L))
        pos += len(L)
    offs += [0] * (16 - len(offs))
    sizes += [0] * (16 - len(sizes))
    import squeeze
    return squeeze.remember(b'BLP1' + struct.pack('<6I', 1, 8, w, h, 4, 1) + struct.pack('<16I', *offs)
                            + struct.pack('<16I', *sizes) + palb + b''.join(levels), img)


def blp_rgba(b):
    """a BLP1 as an RGBA image. Pillow's own BLP reader drops the alpha of JPEG BLPs (Dimensius' effect textures came
    out as solid squares): JPEG BLPs hold B, G, R, A in the four JPEG channels."""
    from PIL import Image
    comp, ab, w, h, pt, mip = struct.unpack_from('<6I', b, 4)
    offs = struct.unpack_from('<16I', b, 28)
    sizes = struct.unpack_from('<16I', b, 92)
    if comp == 0:
        hs = struct.unpack_from('<I', b, 156)[0]
        im = Image.open(io.BytesIO(b[160:160 + hs] + b[offs[0]:offs[0] + sizes[0]]))
        im.load()
        if im.mode == 'CMYK':
            from PIL import ImageChops
            c = [ImageChops.invert(x) for x in im.split()]      # Pillow reads them inverted (Adobe marker)
            return Image.merge('RGBA', (c[2], c[1], c[0], c[3] if ab else Image.new('L', im.size, 255)))
        return im.convert('RGBA')
    pal = b[156:156 + 1024]
    n = w * h
    idx = b[offs[0]:offs[0] + n]
    lut = [(pal[4 * i + 2], pal[4 * i + 1], pal[4 * i]) for i in range(256)]
    rgb = bytes(v for k in idx for v in lut[k])
    im = Image.frombytes('RGB', (w, h), rgb)
    if ab == 8:
        im.putalpha(Image.frombytes('L', (w, h), b[offs[0] + n:offs[0] + 2 * n]))
    else:
        im = im.convert('RGBA')
    return im


def _open_image(path):
    from PIL import Image
    if path.lower().endswith('.blp'):
        b = open(path, 'rb').read()
        if b[:4] == b'BLP1':
            return blp_rgba(b)
    im = Image.open(path)
    im.load()
    return im


# --------------------------------------------------------------------------- collecting
_index = {}


def _pack_index(pack=None):
    """{file name in lower case: [paths]} of a pack folder (the Void pack unless another is given)"""
    pack = pack or PACK
    if pack not in _index:
        idx = _index[pack] = {}
        for f in glob.glob(os.path.join(pack, '**', '*'), recursive=True):
            if os.path.isfile(f):
                idx.setdefault(os.path.basename(f).lower(), []).append(f)
    return _index[pack]


def _stock(path):
    import gamedata
    if not gamedata.archives():
        return True                     # no game here: these are the vendored files, checked where they were made
    return bool(gamedata.which(path))


def _find_texture(model_file, tex, pack=None):
    """the pack file for a texture path a model names: next to the model, else in the pack, nearest first"""
    base = tex.replace('/', '\\').split('\\')[-1].lower()
    here = os.path.dirname(model_file)
    for f in (os.listdir(here) if os.path.isdir(here) else []):
        if f.lower() == base:
            return os.path.join(here, f)
    cands = _pack_index(pack).get(base, [])
    if not cands:
        return None
    d = os.path.dirname(model_file)
    while len(d) >= len(pack or PACK):
        near = [c for c in cands if os.path.dirname(c).lower().startswith(d.lower())]
        if near:
            return sorted(near, key=len)[0]
        d = os.path.dirname(d)
    return cands[0]


def _add(out, name, data, who):
    old = out.get(name)
    if old is not None and old != data:
        raise SystemExit('void import conflict: %s (%s)' % (name, who))
    out[name] = data


HD_FALLBACK = [('flare', 'Textures\\Flare.blp'), ('shockwave', 'Textures\\Shockwave10.blp'),
               ('smoke', 'Textures\\Dust5A.blp'), ('ground', 'Textures\\Dust5A.blp'),
               ('whisp', 'Textures\\Blue_Glow2.blp'), ('fire', 'Textures\\Blue_Glow2.blp')]


def _classic_for(t):
    p = t.split(':', 1)[1].replace('/', '\\')
    if _stock(p):
        return p
    for key, stock in HD_FALLBACK:
        if key in p.lower():
            return stock
    return 'Textures\\Dust5A.blp'


def _with_textures(out, src, arc, missing, skip=(), pack=None, imp=IMP):
    """the model and the pack textures it names; a texture whose path is already taken by a different file (the
    building packs ship several Textures\\VoidDemonGate.blp) goes to a path of its own and the model is pointed there"""
    import mdxdown
    d = mdxdown.mend(open(src, 'rb').read())
    moved = {}
    for i, t in enumerate(textures(d)):
        if not t or t in skip or _stock(t):
            continue
        if t.lower().startswith('_hd.w3mod:'):
            # a Reforged-only texture (Void Thrasher's particles): the classic one of that name, or a stock look-alike
            moved[i] = _classic_for(t)
            continue
        f = _find_texture(src, t, pack)
        if f is None:
            missing.append('%s -> %s' % (os.path.basename(src), t))
            continue
        data = open(f, 'rb').read()
        path = t.replace('/', '\\')
        if out.get(path, data) != data:
            path = imp + 'tex\\' + os.path.splitext(os.path.basename(arc))[0] + '_' + path.split('\\')[-1]
            moved[i] = path
        _add(out, path, data, src)
    if moved:
        d = set_texture_paths(d, moved)
    _add(out, arc, d, src)
    return d


def geoset_lods(data):
    """the LOD index of every geoset of a 900/1000 model (Reforged keeps 4 copies of the mesh, LOD 0..3)"""
    import mdxdown as M
    body = dict(M._chunks(data)).get(b'GEOS', b'')
    out, p = [], 0
    while p < len(body):
        gs = struct.unpack_from('<I', body, p)[0]
        q = p + 4
        for tag, size in M.GEO_TAGS:
            q += 8 + struct.unpack_from('<I', body, q + 4)[0] * size
        out.append(struct.unpack_from('<I', body, q + 12)[0])
        p += gs
    return out


def material_textures(data):
    """[(shader name, [texture id of every layer])] of the MTLS chunk (any version)"""
    import mdxdown as M
    ver = next(struct.unpack('<I', b)[0] for t, b in M._chunks(data) if t == b'VERS')
    body = dict(M._chunks(data)).get(b'MTLS', b'')
    out, p = [], 0
    while p < len(body):
        inc = struct.unpack_from('<I', body, p)[0]
        q = p + 12
        shader = b''
        if ver > 800:
            shader = body[q:q + 80].split(b'\0')[0]
            q += 80
        n = struct.unpack_from('<I', body, q + 4)[0]
        q += 8
        ids = []
        for _ in range(n):
            linc = struct.unpack_from('<I', body, q)[0]
            ids.append(struct.unpack_from('<I', body, q + 12)[0])
            q += linc
        out.append((shader, ids))
        p += inc
    return out


def keep_geosets(data, keep):
    """a version-800 model with only the geosets listed (GEOA entries follow, renumbered)"""
    import mdxdown as M
    new = {old: k for k, old in enumerate(keep)}
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'GEOS':
            parts, p = [], 0
            while p < len(body):
                gs = struct.unpack_from('<I', body, p)[0]
                parts.append(body[p:p + gs])
                p += gs
            body = b''.join(parts[i] for i in keep)
        elif tag == b'GEOA':
            nb, p = b'', 0
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                e = bytearray(body[p:p + inc])
                gid = struct.unpack_from('<I', e, 24)[0]
                if gid in new:
                    struct.pack_into('<I', e, 24, new[gid])
                    nb += bytes(e)
                p += inc
            body = nb
        out += M._chunk(tag, body)
    return out


def fix_extents(data):
    """geoset and model extents from the vertices (a Reforged export leaves them 0 and the classic game then culls
    the mesh: the Void Golem was invisible)"""
    import mdxdown as M
    lo, hi = [1e9] * 3, [-1e9] * 3
    out = b'MDLX'
    chunks = list(M._chunks(data))
    for tag, body in chunks:
        if tag == b'GEOS':
            gs = M._parse_geosets(body, 800)
            nb = b''
            for g in gs:
                n, raw = g['parts'][b'VRTX']
                v = struct.unpack_from('<%df' % (3 * n), raw)
                mn = [min(v[k::3]) for k in range(3)]
                mx = [max(v[k::3]) for k in range(3)]
                for k in range(3):
                    lo[k] = min(lo[k], mn[k])
                    hi[k] = max(hi[k], mx[k])
                r = 0.5 * sum((mx[k] - mn[k]) ** 2 for k in range(3)) ** 0.5
                one = struct.pack('<7f', r, *(mn + mx))
                ne = struct.unpack_from('<I', g['ext'], 28)[0]
                g['ext'] = one + struct.pack('<I', ne) + one * ne
                nb += M._build_geoset(g, None)
            body = nb
        out += M._chunk(tag, body)
    r = 0.5 * sum((hi[k] - lo[k]) ** 2 for k in range(3)) ** 0.5
    res = b'MDLX'
    for tag, body in M._chunks(out):
        if tag == b'MODL':
            body = body[:340] + struct.pack('<7f', r, *(lo + hi)) + body[368:]
        res += M._chunk(tag, body)
    return res


TEX_EXT = ('.dds', '.tif', '.tga', '.png')


def reforged(rel, name, cap, missing, imp=IMP, subst=None, pack=None):
    """a Reforged (900/1000) model as a classic one: popcorn emitters dropped, only the LOD 0 meshes, HD materials cut
    to their diffuse layer (the emissive map added onto it), version 800, extents from the vertices; every DDS / TIF
    texture it still uses becomes a palette BLP of at most cap x cap, named imp + name_texture.blp (rel may be an
    absolute path: other heroes use it too). subst: {texture file name in lower case: an image to use instead, or a
    game texture path, or an archive path another conversion writes} for textures neither the pack nor the game has
    (Reforged-only game textures). pack: the folder searched for textures (the Void pack unless given).
    -> (model bytes, {archive path: BLP bytes})"""
    from PIL import ImageChops
    import mdxdown
    src = os.path.join(pack or PACK, rel)
    d0 = v1100_to_1000(open(src, 'rb').read())
    tex0 = textures(d0)
    mats = material_textures(d0)
    lods = geoset_lods(d0)
    d = mdxdown.downgrade(hd_to_sd(drop_corn(d0)))
    keep = [i for i, lv in enumerate(lods) if lv == 0]
    if keep and len(keep) < len(lods):
        d = keep_geosets(d, keep)
    d = fix_extents(d)
    used = set()
    for shader, ids in material_textures(d):
        used.update(ids)
    emissive = {}
    for shader, ids in mats:
        if shader and len(ids) > 3 and tex0[ids[3]] and 'emissive' in tex0[ids[3]].lower():
            emissive[ids[0]] = ids[3]
    blps, paths = {}, {}
    for i in sorted(used):
        t = tex0[i] if i < len(tex0) else ''
        if not t or not t.lower().endswith(TEX_EXT):
            continue
        sub = (subst or {}).get(t.replace('/', '\\').split('\\')[-1].lower())
        if isinstance(sub, str):
            paths[i] = sub
            continue
        f = None if sub is not None else _find_texture(src, t, pack)
        if f is None and sub is None:
            if not t.replace('\\', '/').lower().startswith(('units/', 'textures/', 'doodads/')):
                missing.append('%s -> %s' % (name, t))
            continue                # a Reforged game texture (Azeroth borrows three): the main diffuse stands in
        im = (sub if sub is not None else _open_image(f)).convert('RGBA')
        if i in emissive and sub is None:
            fe = _find_texture(src, tex0[emissive[i]], pack)
            if fe:
                em = _open_image(fe).convert('RGB').resize(im.size)
                rgb = ImageChops.add(im.convert('RGB'), em)
                rgb.putalpha(im.getchannel('A'))
                im = rgb
        w, h = im.size
        k = min(1.0, float(cap) / max(w, h))
        arc = imp + '%s_%s.blp' % (name, os.path.splitext(os.path.basename(t.replace('/', '\\')))[0])
        blps[arc] = blp_encode(im, (max(1, int(w * k)), max(1, int(h * k))))
        paths[i] = arc
    first = next(iter(blps.values()), None) and next(iter(blps))
    rids = replaceable_ids(d)
    for i, t in enumerate(textures(d)):
        if i in paths or not first:
            continue
        if t and (t.lower().endswith(TEX_EXT) or not _stock(t)):
            paths[i] = first        # a normal / ORM / reflection map no layer reads any more
        elif not t and rids[i] == 0:
            paths[i] = first        # no file and no replaceable id: only Azeroth had one, and it stayed invisible
        elif '/' in t:
            paths[i] = t.replace('/', '\\')
    d = set_texture_paths(d, paths)
    return d, blps


REFORGED = {   # key: (pack path, archive name, texture cap)
    'golem': (r'Unit\Void Golem\Void Golem\Void_Golem.mdx', 'VoidGolem', 1024),
    'azeroth': (r'Hero\Prime Worldsoul Azeroth  (Sponsored by Missing Shadowsong)\Prime Worldsoul Azeroth\Azeroth.mdx',
                'Azeroth', 512),
}


# --------------------------------------------------------------------------- vendored copy (both races)
def _vendor_read(folder):
    lst = os.path.join(folder, 'files.txt')
    if not os.path.isfile(lst):
        return None
    out = {}
    for line in open(lst, encoding='utf-8').read().splitlines():
        if line:
            out[line] = open(os.path.join(folder, *line.split('\\')), 'rb').read()
    return out


def _vendor_write(folder, out, stamp):
    import shutil
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    for k, v in out.items():
        p = os.path.join(folder, *k.split('\\'))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(v)
    open(os.path.join(folder, 'files.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sorted(out)) + '\n')
    open(os.path.join(folder, 'stamp.txt'), 'w', encoding='utf-8', newline='\n').write(stamp + '\n')


def vendored(folder, stamp, make, name):
    """the files kept in folder, made again when stamp (of the downloads and the converters; None = no downloads on
    this machine) differs from the one they were made with"""
    if stamp is None:
        got = _vendor_read(folder)
        if got is None:
            raise SystemExit('the downloads of the %s race and their vendored copy (%s) are both missing' % (name, folder))
        return got
    old = os.path.join(folder, 'stamp.txt')
    if os.path.isfile(old) and open(old, encoding='utf-8').read().strip() == stamp:
        got = _vendor_read(folder)
        if got:
            return got
    out = make()
    _vendor_write(folder, out, stamp)
    return out


def _stamp():
    h = hashlib.sha1()
    for d, dirs, names in os.walk(PACK):
        dirs.sort()
        for n in sorted(names):
            h.update(os.path.relpath(os.path.join(d, n), PACK).encode('utf-8', 'replace'))
            h.update(open(os.path.join(d, n), 'rb').read())
    for f in [os.path.join(HERE, 'vd_assets.py')] + [os.path.join(MAPGEN, n) for n in SHRINK + ('mdxdown.py',)]:
        h.update(open(f, 'rb').read().replace(b'\r\n', b'\n'))
    return h.hexdigest()


def files():
    """{archive path: bytes} of everything the Void race imports: converted again when the pack or the converters
    changed, else the vendored copy"""
    return vendored(VENDOR, _stamp() if have_pack() else None, _build, 'Void')


def _build():
    """files() from the pack; stops on a missing texture"""
    out, missing = {}, []
    for key, (rel, name) in MODELS.items():
        src = os.path.join(PACK, rel)
        if key == 'dimensius':
            import mdxdown
            d = mdxdown.mend(open(src, 'rb').read())        # three spinning parts name loops the file lacks
            _add(out, IMP + name + '.mdx', d, src)
            for t in textures(d):
                if not t or _stock(t):
                    continue
                f = _find_texture(src, t)
                if f is None:
                    missing.append('%s -> %s' % (name, t))
                    continue
                im = _open_image(f)
                w, h = im.size
                if max(w, h) <= 1024:
                    _add(out, t, open(f, 'rb').read(), f)       # as the pack has it (JPEG with its alpha)
                    continue
                k = 1024.0 / max(w, h)
                _add(out, t, blp_encode(im, (max(1, int(w * k)), max(1, int(h * k)))), f)
            continue
        _with_textures(out, src, IMP + name + '.mdx', missing)
        if key == 'tree':
            # a destructable with one variation is loaded as <file>0.mdl
            out[IMP + name + '0.mdx'] = out[IMP + name + '.mdx']
        if key in PORTRAITS:
            _with_textures(out, os.path.join(PACK, PORTRAITS[key]), IMP + name + '_portrait.mdx', missing)
    for col in TELE_COLOURS:
        for kind in ('Caster', 'Target', 'To'):
            src = os.path.join(PACK, TELE_DIR, 'Void Teleport %s%s.mdx' % (col + ' ' if col else '', kind))
            _with_textures(out, src, IMP + 'VoidTeleport%s%s.mdx' % (col, kind), missing)
    for key, (rel, name, cap) in REFORGED.items():
        d, blps = reforged(rel, name, cap, missing)
        _add(out, IMP + name + '.mdx', d, key)
        for k, v in blps.items():
            _add(out, k, v, key)
    for key, (rel, _) in ICONS.items():
        if isinstance(rel, tuple):
            for pre, dst in (('BTN', ICON_DIR), ('DISBTN', DIS_DIR)):
                im = _open_image(os.path.join(PACK, rel[0], pre + rel[1] + '.dds'))
                _add(out, dst + pre + 'Void_%s.blp' % key, blp_encode(im, (64, 64)), 'icon')
            continue
        src = os.path.join(PACK, rel)
        _add(out, ICON_DIR + 'BTNVoid_%s.blp' % key, open(src, 'rb').read(), src)
        dis = os.path.join(os.path.dirname(src), 'DIS' + os.path.basename(src))
        if os.path.isfile(dis):
            _add(out, DIS_DIR + 'DISBTNVoid_%s.blp' % key, open(dis, 'rb').read(), dis)
    if missing:
        raise SystemExit('void textures not found in the pack nor in the game:\n  ' + '\n  '.join(missing))
    # 2026-12-23, to leave room for a sixth race (GitHub takes no file over 100 MB): the Void Thrasher's 2048 texture at
    # 1024, no keys that no sequence plays, points and normals rounded far below what can be seen
    import slim
    out = {k: slim.round_mdx(slim.trim_keys(v)) if k.lower().endswith('.mdx') else
           slim.cap_blp(v, 1024) if k.lower().endswith('.blp') else v for k, v in out.items()}
    import vd_data
    return smaller(out, vd_data)


def smaller(out, data):
    """the art of a race stored in fewer bytes (squeeze.py); data: vd_data or hb_data, whose units say how large each model
    is shown"""
    import squeeze
    import w3o
    units = {'_order': []}
    data._units(units)
    return squeeze.files(out, squeeze.scales(w3o.write(units)))


def check(out):
    """modelcheck over the imports: every model's textures are stock or imported"""
    import modelcheck
    probs = []
    names = {k.lower() for k in out}

    def have(p):
        return p.lower() in names or _stock(p) or p.lower().startswith('replaceabletextures\\teamcolor')
    for k, v in out.items():
        if k.lower().endswith('.mdx'):
            probs += modelcheck.mdx_problems(k, v, have)
        elif k.lower().endswith('.blp'):
            probs += modelcheck.blp_problems(k, v)
    return probs


if __name__ == '__main__':
    import zlib
    f = files()
    tot = sum(len(zlib.compress(v, 6)) for v in f.values())
    print(len(f), 'files, about %.1f MB packed' % (tot / 1048576.0))
    for p in check(f):
        print('problem:', p)
