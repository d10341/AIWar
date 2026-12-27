"""What the asset files of the 8th and 9th race (nb_assets.py, he_assets.py) have in common: their beings are the Reforged ones of
the map in rf_map.py, painted down to classic models with rf_kit; the buildings are put together from the map's with rf_house.

A Race knows the tables of one of them:
    units, buildings, fx  {key: archive name}; made by the functions being(key), building(key), effect(key) of its modules,
                          each -> model bytes or (model bytes, {path: BLP bytes})
    map_icons             {key: a button of the map, taken as it is}; stock_icons {key: a button of the game, without BTN}
and gives model_path, fx_path, icon_path, dis_path, files() (with a vendored copy like the other races') and check()."""
import hashlib
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import vd_assets as VA

ICON_DIR = 'ReplaceableTextures\\CommandButtons\\'
DIS_DIR = 'ReplaceableTextures\\CommandButtonsDisabled\\'
SHARED = tuple('rf_%s.py' % n for n in ('race', 'gear', 'kit', 'lod', 'map', 'motion', 'house', 'shade')) + (
    'forge.py', 'kitbash.py', 'pnmesh.py', 'texatlas.py', 'hb_halls.py', 'hb_kit.py', 'vd_assets.py', 'vd_icon.py', 'vd_kit.py')
STILL = .0022                                                   # how far the skin may move for fewer keys, a share of the model's height
# sequences of the Reforged models a game never plays
SCENES = ('Cinematic', 'Morph', 'Stand Alternate', 'Walk Alternate', 'Attack Alternate', 'Spell Alternate', 'Death Alternate', 'Stand Morph',
          'Portrait Talk 2', 'Portrait Talk 1', 'Stand Victory', 'Stand Hit', 'Walk Gold', 'Attack Gold', 'Stand Gold', 'Spell Throw', 'Spell Channel Throw',
          'Stand Channel Throw')


def finished(d):
    import slim
    return slim.round_mdx(slim.trim_keys(d))


def thinned(d, hero, keep=(), still=STILL):
    """a Reforged being with the sequences the game plays, its keys thinned out: they have one for each of 30 moments a second"""
    import mdxsmall
    import rf_kit
    import slim
    seen = set()

    def drop(n):
        twice = n in seen
        seen.add(n)
        return twice or n not in keep and (n.startswith(SCENES) or not hero and n.startswith('Dissipate'))
    d = slim.round_mdx(slim.trim_keys(rf_kit.without(d, drop)))
    e = still * mdxsmall.height(d)
    return mdxsmall.shrink(d, e, .35 * e, 1 / 64.0)


def dull(im):
    """the picture of a button that cannot be used, the way the game's own look"""
    from PIL import Image, ImageFilter
    art = im.convert('RGB').crop((4, 4, 60, 60))
    d = Image.blend(art, art.convert('L').convert('RGB'), .5).point(lambda v: int(v * .70))
    rim = Image.new('L', (64, 64), 0)
    rim.paste(255, (9, 9, 55, 55))
    out = Image.new('RGB', (64, 64))
    out.paste(d, (4, 4), rim.filter(ImageFilter.GaussianBlur(3)).crop((4, 4, 60, 60)))
    return out.convert('RGBA')


def grainy(b, goal=35.5):
    """the paintings of a Reforged model shrunk to 512 points are all grain: as JPEGs they take five bits a point. Softened by
    half a point they look the same and take three. Pictures that pack well come back as they are, for squeeze"""
    import struct
    import zlib
    import blpsmall
    import squeeze
    from PIL import Image, ImageFilter
    info = struct.unpack_from('<6I', b, 4)
    if b[:4] != b'BLP1' or info[2] * info[3] < 256 * 128:
        return b
    now = blpsmall.pictures(b)
    if not now:
        return b
    p = squeeze._picture(b)
    big = Image.open(p).convert('RGBA') if os.path.isfile(p) else now[0]
    if len(blpsmall._jpeg(big, 78)) < .55 * info[2] * info[3]:
        return b
    big, alpha = big.convert('RGB').filter(ImageFilter.GaussianBlur(.6)).convert('RGBA'), big.getchannel('A')
    if max(big.size) >= 1024:                                   # so fine that the edge of the player's colour may be soft as well
        alpha = alpha.filter(ImageFilter.GaussianBlur(.6))
    big.putalpha(alpha)
    weighted, rgb = big.convert('RGBa'), big.convert('RGB')
    one, two = [big], [big]
    for x in now[1:]:                                           # the smaller levels as the picture has them (blpsmall.shrink)
        w = weighted.resize(x.size, Image.BOX).convert('RGBA')
        v = rgb.resize(x.size, Image.BOX).convert('RGBA')
        v.putalpha(w.getchannel('A'))
        one.append(v)
        two.append(w)

    def near(q):
        return sum(blpsmall.quality(r, x)[0] for r, x in list(zip(q, now))[1:4])
    want = one if near(one) >= near(two) else two
    new = blpsmall._pack(info, want, [blpsmall._enough(im, goal if max(im.size) > 32 else 39.0, 37.0) for im in want])
    return new if len(zlib.compress(new, 9)) < .9 * len(zlib.compress(b, 9)) else b


def _two(got):
    return got if isinstance(got, tuple) else (got, {})


def job(what, *a):
    """one part of a build in a process of its own"""
    if what == 'being':
        mod, key, hero, keep = a
        d, own = _two(importlib.import_module(mod).being(key))
        return thinned(d, hero, keep), own
    if what in ('building', 'effect'):
        d, own = _two(getattr(importlib.import_module(a[0]), what)(a[1]))
        return finished(d), own
    if what == 'icon':
        import rf_map
        from PIL import Image
        f = next((f for f in (rf_map.get(a[0] + e) for e in ('.dds', '.blp', '.tga')) if f), None)
        if f is None:
            raise SystemExit('no button %s in the map' % a[0])
        im = VA._open_image(f).convert('RGB')
        im = (im if im.size == (64, 64) else im.resize((64, 64), Image.LANCZOS)).convert('RGBA')
        return [VA.blp_encode(q, (64, 64)) for q in (im, dull(im))]
    assert what == 'button'
    import gamedata
    from PIL import Image
    import vd_icon as VI
    key, d, worn, view, bust = a
    if view:
        VI.VIEW['rf_' + key] = view
    if bust:
        VI.BUST['rf_' + key] = bust
    looks, m = VI._materials(d), VI.KB.load(d)
    glows = {i for i, g in enumerate(m.geos) if any(m.tex[q[2]][0] == 2 for q in looks[g.mat])}
    seen = VI.hidden
    VI.hidden = lambda *q: seen(*q) | glows                     # the light at a hero's feet is no part of the picture
    try:
        look = {t: VA.blp_rgba(worn.get(t) or gamedata.read(t)) for t in VA.textures(d) if t}
        for t in look:                                          # the shade lies in a second layout (rf_shade), which vd_icon does not know
            if t.endswith('\\Shade.blp'):
                look[t] = Image.new('RGBA', (4, 4))
        return [VA.blp_encode(im, (64, 64)) for im in VI.button('rf_' + key, d, look)]
    finally:
        VI.hidden = seen


class Race(object):
    def __init__(self, name, units, buildings, fx, map_icons, stock_icons, beings, houses, effects, heroes=(), keep=None, view=None, bust=None, data=None,
                 modules=(), sources=None):
        self.name, self.units, self.buildings, self.fx = name, units, buildings, fx
        self.map_icons, self.stock_icons = map_icons, stock_icons
        self.beings, self.houses, self.effects = beings, houses, effects
        self.heroes, self.keep, self.view, self.bust, self.data = heroes, keep or {}, view or {}, bust or {}, data
        self.modules, self.sources = tuple(modules), sources
        self.imp = 'war3mapImported\\%s\\' % name
        self.vendor = os.path.join(HERE, 'assets', name.lower())
        both = (set(units) & set(buildings)) | (set(units) | set(buildings)) & set(map_icons) & set(stock_icons)
        assert not both, both

    # ---- the paths the object data writes
    def model_path(self, key):
        for table in (self.units, self.buildings, self.fx):
            if key in table:
                return self.imp + table[key] + '.mdl'
        raise KeyError(key)

    def fx_path(self, key):
        return self.imp + self.fx[key] + '.mdl'

    def drawn(self, key):
        """a button of our own: a picture of the finished model"""
        return key not in self.map_icons and key not in self.stock_icons and (key in self.units or key in self.buildings)

    def icon_path(self, key):
        if key in self.map_icons or self.drawn(key):
            return ICON_DIR + 'BTN%s_%s.blp' % (self.name, key)
        return ICON_DIR + 'BTN%s.blp' % self.stock_icons[key]

    def dis_path(self, key):
        return DIS_DIR + 'DISBTN%s_%s.blp' % (self.name, key)

    def _file(self, key):
        return self.model_path(key)[:-4] + '.mdx'

    # ---- making the files
    def _build(self):
        from concurrent.futures import ProcessPoolExecutor
        out, tex = {}, {}
        # the beings read pictures of up to 4096 x 4096 points: four at a time
        with ProcessPoolExecutor(4) as few, ProcessPoolExecutor(8) as pool:
            run = {k: few.submit(job, 'being', self.beings, k, k in self.heroes, self.keep.get(k, ())) for k in self.units}
            run.update({k: few.submit(job, 'building', self.houses, k) for k in self.buildings})
            run.update({k: pool.submit(job, 'effect', self.effects, k) for k in self.fx})
            icons = {k: pool.submit(job, 'icon', f) for k, f in self.map_icons.items()}
            for k, j in run.items():
                d, own = j.result()
                for p, b in own.items():
                    VA._add(tex, p, b, k)
                VA._add(out, self._file(k), d, k)
            named = {t.lower() for d in out.values() for t in VA.textures(d)}
            tex = {p: b for p, b in tex.items() if p.lower() in named}
            btn = {}
            for k in sorted(self.units) + sorted(self.buildings):
                if self.drawn(k):
                    d = out[self._file(k)]
                    btn[k] = pool.submit(job, 'button', k, d, {t: tex[t] for t in VA.textures(d) if t in tex}, self.view.get(k), self.bust.get(k))
            for k, j in sorted({**btn, **icons}.items()):
                a, b = j.result()
                VA._add(out, self.icon_path(k), a, k)
                VA._add(out, self.dis_path(k), b, k)
        out.update(tex)
        plain = [k for k in out if k.lower().endswith('.blp') and 'CommandButtons' not in k]
        with ProcessPoolExecutor(8) as pool:
            out.update(zip(plain, pool.map(grainy, [out[k] for k in plain])))
        return VA.smaller(out, importlib.import_module(self.data))

    # ---- the vendored copy
    def _sources(self):
        import rf_map
        return [rf_map.FILE] + (list(self.sources()) if self.sources else [])

    def _stamp(self):
        h = hashlib.sha1()
        for f in self._sources():
            if f.lower().endswith('.w3x'):                      # a whole map: known by its size, which no new version would keep
                h.update(('%s %d' % (os.path.basename(f), os.path.getsize(f))).encode())
            else:
                h.update(open(f, 'rb').read())
        for f in VA.SHRINK + SHARED + self.modules + ('mdxdown.py',):
            p = os.path.join(HERE, f)
            if not os.path.isfile(p):
                p = os.path.join(MAPGEN, os.path.basename(f))
            h.update(open(p, 'rb').read().replace(b'\r\n', b'\n'))
        return h.hexdigest()

    def files(self):
        """{archive path: bytes} of everything the race imports: made again when the code that makes it changed, else the
        vendored copy"""
        have = all(os.path.isfile(f) for f in self._sources())
        return VA.vendored(self.vendor, self._stamp() if have else None, self._build, self.name)

    def check(self, out):
        return VA.check(out)

    def main(self):
        import zlib
        f = self.files()
        kind = {}
        for k, v in f.items():
            q = 'models' if k.lower().endswith('.mdx') else 'buttons' if 'CommandButtons' in k else 'pictures'
            kind[q] = kind.get(q, 0) + len(zlib.compress(v, 6))
        print(len(f), 'files, %.2f MB packed:' % (sum(kind.values()) / 1048576.0), {k: '%.2f' % (v / 1048576.0) for k, v in kind.items()})
        for p in self.check(f):
            print('problem:', p)
