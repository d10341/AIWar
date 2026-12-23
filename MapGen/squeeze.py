"""Last build step for imported art: the same models and textures in fewer bytes (2026-12-23, the user's wish: smaller
maps, "but keep the quality of the models and every function").

Great River: 89.5 MB -> 58.4 MB. A part of that is the archive (1 MB sectors, zlib or bzip2, _aiw_src/tools/mpqpack.py),
the rest comes from here:
  * models    mdxsmall.shrink: keys their neighbours already give, rounded values, points in an order that packs well. No
              part of a unit moves by more than ERROR units on the map (portraits: seen from close, so less)
  * textures  blpsmall.shrink: JPEG levels of just the quality they need. The palette textures our own converters make are
              made again from the full-colour picture (remember()), so they come out better AND smaller
  * TGA       an uncompressed 32 bit TGA that a model names becomes a BLP, and the model names that (icons keep their
              names: object data and script know them)
Used by build_map.py and testmap.py (MapGen's imports, after slim.py) and by _aiw_src/hb_assets.py and vd_assets.py (the
art of the two new races: the vendored copies are the small ones, so other machines need neither Pillow nor time).
Results are cached in _cache/squeeze by content, so only the first build pays: about two minutes for everything.

    imports = squeeze.files(imports, squeeze.scales(w3u bytes))
"""
import hashlib
import io
import os
import re
import struct

ERROR, STEP = 0.12, 0.015       # units on the map: largest movement of any part, rounding of the values
PART = .003                     # ... and never more than this share of the model's height (small missiles)
PORTRAIT = .0012
VERSION = 1
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '_cache', 'squeeze')
B1 = chr(92)


def _pillow():
    """Pillow, or None on a machine without it (textures then stay as they are)"""
    try:
        from PIL import Image
        return Image
    except ImportError:
        return None


# ------------------------------------------------------------------------------- the pictures palette textures come from
def _picture(blp):
    h = hashlib.sha1(blp).hexdigest()
    return os.path.join(CACHE, 'pictures', h[:2], h + '.png')


def remember(blp, image):
    """texatlas.blp and vd_assets.blp_encode hand in the RGBA picture behind every palette texture they make"""
    p = _picture(blp)
    if not os.path.isfile(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = '%s.%d.tmp' % (p, os.getpid())
        image.save(tmp, 'PNG', compress_level=1)
        os.replace(tmp, p)
    return blp


# ------------------------------------------------------------------------------- one file
def _model(data, error):
    import mdxsmall
    import mdxstrict
    new = mdxsmall.shrink(data, error, STEP * error / ERROR)
    broken = mdxstrict.problems(new)
    if broken and not mdxstrict.problems(data):
        raise ValueError('squeeze broke a model: %s' % broken[:3])
    return new


def _texture(data, picture):
    import blpsmall
    original = None
    if picture:
        original = _pillow().open(io.BytesIO(picture)).convert('RGBA')
    new = blpsmall.shrink(data, original)
    if new is not data and new != data:
        a, b = blpsmall.pictures(data), blpsmall.pictures(new)
        if a and (not b or [x.size for x in a] != [x.size for x in b]):
            raise ValueError('squeeze broke a texture')
    return new


def _tga(data, _):
    import blpsmall
    return blpsmall.from_tga(data)


KINDS = {'model': _model, 'texture': _texture, 'tga': _tga}


def _job(job):
    """(cache path, kind, data, argument) -> the small file, also written to the cache"""
    path, kind, data, arg = job
    new = KINDS[kind](data, arg)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = '%s.%d.tmp' % (path, os.getpid())
    with open(tmp, 'wb') as fh:
        fh.write(new)
    os.replace(tmp, path)
    return new


# ------------------------------------------------------------------------------- all imports of a map
def scales(w3u):
    """{model path (.mdx, lower case): biggest scale a unit of this war3map.w3u shows it at}"""
    import objects
    import slk
    stock = {r['unitUIID']: r for r in slk.load('Units/UnitUI.slk')[1]}
    out = {}
    for base, nid, mods in objects.parse(w3u)[1][1]:
        f = {k: v for k, t, v in mods}
        row = stock.get(base, {})
        model = f.get('umdl') or row.get('file', '')
        size = f.get('usca')
        if size is None:
            try:
                size = float(row.get('modelScale') or 1)
            except ValueError:
                size = 1.0
        k = re.sub(r'\.md[lx]$', '', str(model).lower().replace('/', B1)) + '.mdx'
        out[k] = max(out.get(k, 0), size)
    return out


def _error(name, data, scale):
    import mdxsmall
    top = mdxsmall.height(data)
    if name.endswith('_portrait.mdx'):
        return min(ERROR, PORTRAIT * top)
    return min(ERROR / scale, PART * top)


def _textures(data):
    """(offset, path) of every texture an MDX names"""
    p = 4
    while p + 8 <= len(data):
        tag, n = data[p:p + 4], struct.unpack_from('<I', data, p + 4)[0]
        if tag == b'TEXS':
            for i in range(p + 8, p + 8 + n, 268):
                yield i + 4, data[i + 4:i + 264].split(bytes(1))[0].decode('latin1').lower().replace('/', B1)
        p += 8 + n


def _retexture(data, renamed):
    """an MDX whose texture list names the new paths of renamed ({old, lower case: new})"""
    out = bytearray(data)
    for at, name in _textures(data):
        if name in renamed:
            out[at:at + 260] = renamed[name].encode('latin1').ljust(260, bytes(1))
    return bytes(out)


def files(imports, scale=None, log=print):
    """the imports ({archive path: bytes}) with every model and texture stored smaller; a TGA changes its name to .blp"""
    scale = scale or {}
    out = dict(imports)
    pillow = _pillow()
    low = {k.lower() for k in out}
    jobs, where, got = [], [], {}

    def want(name, kind, data, arg, mark):
        key = hashlib.sha1(('%s|%d|%s|' % (kind, VERSION, mark)).encode() + data).hexdigest()
        path = os.path.join(CACHE, key[:2], key)
        if os.path.isfile(path):
            with open(path, 'rb') as fh:
                got[name] = fh.read()
        else:
            where.append(name)
            jobs.append((path, kind, data, arg))
    skins = {t for k, v in out.items() if k.lower().endswith('.mdx') for _, t in _textures(v) if t.endswith('.tga')}
    renamed = {}
    for k in list(out):
        name = k.lower()
        if (name in skins and pillow and name[:-4] + '.blp' not in low and not name.startswith('replaceabletextures')
                and out[k][2:3] == b'\2' and out[k][16:17] == b'\x20'):
            renamed[name] = k[:-4] + '.blp'
            want(renamed[name], 'tga', out.pop(k), None, '')
    for k, data in list(out.items()):
        name = k.lower()
        if name.endswith('.mdx') and data[:4] == b'MDLX':
            if renamed:
                out[k] = data = _retexture(data, renamed)
            error = _error(name, data, scale.get(name, 1.0))
            want(k, 'model', data, error, '%.6g|%.6g' % (error, STEP))
        elif name.endswith('.blp') and data[:4] == b'BLP1' and pillow:
            picture = None
            if os.path.isfile(_picture(data)):
                with open(_picture(data), 'rb') as fh:
                    picture = fh.read()
            want(k, 'texture', data, picture, hashlib.sha1(picture).hexdigest() if picture else '')
    if jobs:
        from concurrent.futures import ProcessPoolExecutor
        order = sorted(range(len(jobs)), key=lambda i: -len(jobs[i][2]) * (1 if jobs[i][1] == 'model' else 8))
        with ProcessPoolExecutor(max(1, min(14, (os.cpu_count() or 4) - 4))) as pool:       # the slow ones first
            for i, new in zip(order, pool.map(_job, [jobs[i] for i in order])):
                got[where[i]] = new
    out.update(got)
    before, after = sum(len(v) for v in imports.values()), sum(len(v) for v in out.values())
    log('squeeze: %d files %.2f MB -> %.2f MB raw, %d of them new%s'
        % (len(out), before / 1e6, after / 1e6, len(jobs), '' if pillow else ' (no Pillow: textures stay as they are)'))
    return out
