"""The very last step before a map is packed (2026-12-25): with nine races in it a map no longer fitted into the 100 MB GitHub
takes of one file, so the art that is already stored small (MapGen\\squeeze.py) is stored a little tighter still. (Since
2027-01-01 GitHub gets the maps in pieces, tools\\mapparts.py, and the size of a map is only the game's business.)

  pictures   from 256 x 256 up: every level as a JPEG that is GOALS dB close to today's. The finest level of a big picture
             is only seen when the camera sits in the unit's face, so it gets the least; what the map view shows keeps 42
             to 45 dB (nobody sees a difference above 40)
             2026-12-26: a level that is finer than the screen can show gets less still (FINER; how fine a picture is on the
             map is measured on the models that wear it), and a level that even a portrait cannot show is left out (TOO_FINE)
             2027-01-01: a building has no portrait from close by, so the pictures only buildings wear lose the level that is
             finer than the closest zoom shows (STILL; needed() asks the portrait camera of every model)
             2026-12-27: the JPEGs themselves are made by jpegrd.exe (jpegrd.cs, built with the C# compiler every Windows
             has), which weighs every coefficient: as close to the picture as the plain JPEG of the same goal, a fifth smaller
  models     no part of a unit may move by more than MOVE units on the map (a pixel is about 1.2 units at the usual
             distance; half of it where a unit stands still), portraits stay as they are; points, normals and picture places
             are rounded (POINT, NORMAL), the boxes that catch mouse clicks no longer wobble with the breath of the unit
  trees      their places to 1/16 of a unit, sizes to 1/128 (war3map.doo)
  long meshes  are cut into shorter ones (MapGen/mdxlong.py, 2027-01-01): the game draws one of some 50000 corners with the
             corners of the mesh before it, which tore the Naga's second and third hall to shreds

Only the map gets these: the vendored art of the races and MapGen's own maps keep their files. Results lie in
_build\\tight by content, so only the first map of the first build pays (about a minute).

What the published maps hold comes first: INDEX says what became of every picture and model (key: how it is made, for which
size on the map, and the file itself; then the name of its piece in map_parts, and the path), so that another machine gets
the same maps without Pillow, without making anything, and whatever its Python adds up differently. So a rule that changes,
in here or in mdxsmall.py, mdxlong.py, blpsmall.py, squeeze.py or jpegrd.cs, needs another number in VERSION (pictures alone:
ENCODER), or the published results are taken again.

    files = tight.files(files, w3u)         {archive path: bytes} -> the same with smaller pictures and models
    replace = tight.into(m, replace, w3u)   the same for a map that is about to be written: m (tools\\mpq.MPQ) with `replace`
"""
import hashlib
import json
import math
import os
import struct
import subprocess
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAPGEN = os.path.join(ROOT, 'MapGen')
CACHE = os.path.join(ROOT, '_build', 'tight')
INDEX = os.path.join(HERE, 'assets', 'tight.txt')
GOALS = ((1024, (36, 39, 42, 44)), (512, (37, 40, 43, 45)), (256, (38, 41, 44, 45)))
# (points of the picture on one unit of the map, dB that are enough there). The usual view shows about 0.6 points a unit, the
# closest zoom 1.5, a portrait 3 to 4
FINER = ((4.0, 33.0), (2.4, 35.0), (1.6, 38.0))
TOO_FINE = 6.0
STILL = 4.0                     # the same for pictures no portrait shows closer than the closest zoom does: half of it, 2 points a unit, is
                                # all the closest zoom shows on a screen of 2560 x 1440 (1.5 on one of 1080 lines, as all numbers here)
WINDOW = 210.0                  # points the portrait is high on a screen of 1080 lines
MOVE, KEYS = 0.4, 3.0           # the keys of the animations are rounded to a KEYSth of MOVE
POINT, NORMAL = 1 / 16.0, 1 / 24.0
VERSION = 3
ENCODER = 1                     # another number: every picture is made again (the models are not)
LOWEST, UNSEEN = 50, 44         # JPEG quality no level goes below; the finest one of a big picture that is finer than the
CLOSEST = 1.5                   # closest zoom shows (points on a unit of the map), so that only a portrait sees it
LOSS = (1.0, 0.0, 0.4, 1.0)     # dB that blue, green, red and alpha may be worse than in a plain JPEG of the same goal
WHERE = ('war3mapimported\\', 'textures\\')


def _paths():
    for p in (os.path.join(HERE, 'tools'), MAPGEN):       # both have a module mpq: ours first
        if p not in sys.path:
            sys.path.append(p)


def _pillow():
    _paths()
    import squeeze
    return squeeze._pillow()


def encoder():
    """jpegrd.exe, built from jpegrd.cs when it is missing; None on a machine without the compiler: then blpsmall's plain
    JPEGs are taken"""
    src = os.path.join(HERE, 'jpegrd.cs')
    with open(src, 'rb') as fh:
        exe = os.path.join(ROOT, '_build', 'tools', 'jpegrd_%s.exe' % hashlib.sha1(fh.read().replace(b'\r\n', b'\n')).hexdigest()[:10])
    if os.path.isfile(exe):
        return exe
    csc = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Microsoft.NET', 'Framework64', 'v4.0.30319', 'csc.exe')
    if not os.path.isfile(csc):
        return None
    os.makedirs(os.path.dirname(exe), exist_ok=True)
    tmp = '%s.%d.exe' % (exe[:-4], os.getpid())
    r = subprocess.run([csc, '/nologo', '/optimize+', '/platform:anycpu', '/out:' + tmp, src], capture_output=True, text=True)
    if r.returncode or not os.path.isfile(tmp):
        raise SystemExit('jpegrd.cs: ' + r.stdout)
    try:
        os.replace(tmp, exe)
    except OSError:                                             # another build was faster and runs it already
        os.remove(tmp)
    return exe


def jpegs(imgs, qualities, loss=LOSS, threads=1):
    """RGBA pictures as JPEGs in two parts, as blpsmall._shared takes them (qualities: of the plain JPEG they shall equal)"""
    where = os.path.join(CACHE, 'jpeg.%d' % os.getpid())
    losses = loss if isinstance(loss[0], (tuple, list)) else [loss] * len(imgs)
    os.makedirs(CACHE, exist_ok=True)
    with open(where + '.in', 'wb') as fh:
        fh.write(struct.pack('<i', len(imgs)))
        for im, q, x in zip(imgs, qualities, losses):
            fh.write(struct.pack('<iii4f', im.size[0], im.size[1], q, *x) + im.convert('RGBA').tobytes())
    subprocess.run([encoder(), where + '.in', where + '.out', str(threads)], check=True)
    with open(where + '.out', 'rb') as fh:
        d = fh.read()
    os.remove(where + '.in')
    os.remove(where + '.out')
    out, p = [], 4
    for _ in imgs:
        head, n = struct.unpack_from('<ii', d, p)
        out.append((d[p + 8:p + 8 + head], d[p + 8 + head:p + 8 + n]))
        p += 8 + n
    return out


def _enough(im, goal, alpha, lowest=LOWEST):
    """blpsmall._enough with a lower end of its own"""
    import blpsmall as B
    lo, hi = lowest, 97
    while lo < hi:
        m = (lo + hi) // 2
        y, a = B.quality(im, B._back(B._jpeg(im, m)))
        if y >= goal and a >= alpha:
            hi = m
        else:
            lo = m + 1
    return lo


def _picture(data, fine=None):
    """a BLP1 with every level at the quality GOALS asks for, or less where the map cannot show it (fine: its points on
    one unit of the map, None when it is not known; or (points, from how many on the finest level is left out))"""
    import blpsmall as B
    fine, most = fine if isinstance(fine, tuple) else (fine, TOO_FINE)
    now = B.pictures(data)
    if not now:
        return data
    goals = next(g for side, g in GOALS if max(now[0].size) >= side)
    goals = [goals[min(k, 3)] for k in range(len(now))]
    info = list(struct.unpack_from('<6I', data, 4))
    if fine:
        while fine >= most and len(now) > 3 and min(now[0].size) >= 64 and [n * 2 for n in now[1].size] == list(now[0].size):
            now, fine = now[1:], fine / 2.0
            goals = goals[1:] if most == STILL else goals[:-1]          # a building: what stays keeps the quality it had
            info[2], info[3] = now[0].size
        goals = [min([g] + [dB for n, dB in FINER if fine / 2.0 ** k >= n]) for k, g in enumerate(goals)]
    q = [_enough(im, goals[k], max(38.0, goals[k]), UNSEEN if k == 0 and most == TOO_FINE and fine and fine >= CLOSEST and max(im.size) >= 512 else LOWEST)
         for k, im in enumerate(now)]
    if encoder():
        # alpha bits, type and mipmap mark as blpsmall._pack sets them
        if info[0] == 0:
            alpha, kind, mark = info[1], info[4], info[5]
        elif all(im.getchannel('A').getextrema() == (255, 255) for im in now):
            alpha, kind, mark = 0, 5, 1
        else:
            alpha, kind, mark = 8, 4, 1
        new = B._join((0, alpha, now[0].size[0], now[0].size[1], kind, mark), *B._shared(jpegs(now, q)))
    else:
        new = B._pack(tuple(info), now, q)
    back = B.pictures(new)
    if not back or [x.size for x in back] != [x.size for x in now]:
        return data
    return new


def _rounded(uv):
    """what mdxsmall does to points, normals and picture places, a little coarser"""
    def go(geos, fine):
        far = max([max(map(abs, struct.unpack('<%df' % (3 * g[b'VRTX'][0]), g[b'VRTX'][1])), default=0) for g in geos] or [0])
        step = min(POINT, 2.0 ** math.floor(math.log(max(far, 1e-3) / 2048.0, 2)))

        def f(b, s):
            n = len(b) // 4
            return struct.pack('<%df' % n, *[round(x / s) * s + 0.0 if abs(x) < 1e6 else x for x in struct.unpack('<%df' % n, b)])
        for g in geos:
            g[b'VRTX'] = (g[b'VRTX'][0], f(g[b'VRTX'][1], step))
            g[b'NRMS'] = (g[b'NRMS'][0], f(g[b'NRMS'][1], NORMAL))
            g['uv'] = [f(u, uv) for u in g['uv']]
    return go


def _still(data):
    """the shapes that catch mouse clicks: one key a sequence for each track of theirs (they still ride on their bones)"""
    import mdxsmall as S
    ch = S._chunks(data)
    d = dict((t, c) for t, c in ch)
    c, seqs = d.get(b'CLID'), d.get(b'SEQS', b'')
    if not c or not seqs:
        return data
    spans = [struct.unpack_from('<II', seqs, 132 * i + 80) for i in range(len(seqs) // 132)]
    out = []
    for p, n, e, q in S._entries(b'CLID', c):
        o, node = n + 96, [c[n:n + 96]]
        while o < e:
            tag, (count, kind, loop) = c[o:o + 4], struct.unpack_from('<IIi', c, o + 4)
            size = {b'KGTR': 12, b'KGRT': 16, b'KGSC': 12}.get(tag)
            if size is None:
                return data
            step = 4 + size * (3 if kind > 1 else 1)
            keys = [c[o + 16 + k * step:o + 16 + (k + 1) * step] for k in range(count)]
            o += 16 + count * step
            if loop < 0 and count > len(spans):
                pick = []
                for s, t in spans:
                    inside = [k for k in keys if s <= struct.unpack_from('<I', k)[0] <= t]
                    if inside:
                        pick.append(struct.pack('<I', s) + inside[0][4:4 + size])
                keys, kind, size = sorted(pick, key=lambda k: struct.unpack_from('<I', k)[0]), 0, size
            if keys:
                node.append(tag + struct.pack('<IIi', len(keys), kind, loop) + b''.join(keys))
        node = b''.join(node)
        out.append(struct.pack('<I', len(node)) + node[4:] + c[e:q])
    for x in ch:
        if x[0] == b'CLID':
            x[1] = b''.join(out)
    return data[:4] + b''.join(t + struct.pack('<I', len(c)) + c for t, c in ch)


def _model(data, scale, uv):
    """an MDX whose parts move by up to MOVE units on the map less exactly"""
    import mdxsmall
    import mdxstrict
    import squeeze
    mdxsmall._round_geometry = _rounded(uv)
    top = mdxsmall.height(data)
    err = min(MOVE / scale, max(squeeze.PART, MOVE / squeeze.ERROR * squeeze.PART * .8) * top)
    new = mdxsmall.shrink(_still(data), err, err / KEYS)
    if mdxstrict.problems(new) and not mdxstrict.problems(data):
        return data
    return new


def _trees(data):
    """war3map.doo with places, turns and sizes that pack well: no tree crosses a line of the grid it blocks"""
    if data[:4] != b'W3do' or struct.unpack_from('<I', data, 4)[0] != 8:
        return data
    n, p, rows = struct.unpack_from('<I', data, 12)[0], 16, []
    for _ in range(n):
        q = p + 42
        sets = struct.unpack_from('<i', data, q)[0]
        q += 4
        for _ in range(sets):
            q += 4 + 8 * struct.unpack_from('<I', data, q)[0]
        rows.append((p, q + 4))
        p = q + 4
    seen = {}
    for a, b in rows:
        r = data[a + 20:a + 24]
        seen[r] = seen.get(r, 0) + 1

    def place(v):
        w = round(v * 16.0) / 16.0
        return w if math.floor(w / 16.0) == math.floor(v / 16.0) else v
    out = [data[:16]]
    for a, b in rows:
        x, y, z, r, i, j, k = struct.unpack_from('<7f', data, a + 8)
        if seen[data[a + 20:a + 24]] < 3:
            r = round(r * 256.0) / 256.0
        out.append(data[a:a + 8] + struct.pack('<7f', place(x), place(y), round(z * 4.0) / 4.0, r, *[round(s * 128.0) / 128.0 if s > .1 else s for s in (i, j, k)])
                   + data[a + 36:b])
    return b''.join(out) + data[p:]


def _job(job):
    path, kind, data, arg = job
    _paths()
    new = _trees(data) if kind == 'trees' else _picture(data, arg) if kind == 'picture' else _model(data, *arg)
    if len(zlib.compress(new, 9)) > len(zlib.compress(data, 9)) * .97:
        new = data
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = '%s.%d.tmp' % (path, os.getpid())
    with open(tmp, 'wb') as fh:
        fh.write(new)
    os.replace(tmp, path)
    return new


# ------------------------------------------------------------------------------- how fine a picture is on the map
def _worn(job):
    """{picture: its points on one unit of the map if it were 1 x 1, at the most stretched tenth of the skin; 0 = drawn by
    an emitter or a ribbon} of a model shown at `scale`"""
    path, data, scale = job
    _paths()
    import mdxsmall as S
    d = dict((t, c) for t, c in S._chunks(data))
    tex = d.get(b'TEXS', b'')
    names = [tex[i + 4:i + 264].split(bytes(1))[0].decode('latin1').lower().replace('/', '\\') for i in range(0, len(tex) - 267, 268)]
    mats, c, p = [], d.get(b'MTLS', b''), 0
    while p < len(c):
        q, layers = p + 20, []
        for _ in range(struct.unpack_from('<I', c, p + 16)[0]):
            size, _, _, tid, move, uv = struct.unpack_from('<6I', c, q)
            layers.append((tid, uv))
            q += size
        mats.append(layers)
        p += struct.unpack_from('<I', c, p)[0]
    out = {}
    for tag, at in ((b'PRE2', 155), (b'RIBB', 44)):             # where an emitter names its picture, a ribbon its material
        c, p = d.get(tag, b''), 0
        while p < len(c):
            n = p + 4 + struct.unpack_from('<I', c, p + 4)[0]
            i = struct.unpack_from('<I', c, n + at)[0]
            for tid in ([i] if tag == b'PRE2' else [t for t, _ in mats[i]] if i < len(mats) else []):
                if tid < len(names):
                    out[names[tid]] = 0.0
            p += struct.unpack_from('<I', c, p)[0]
    parts = {}
    for g in S.geosets(d.get(b'GEOS', b'')):
        v = struct.unpack('<%df' % (3 * g[b'VRTX'][0]), g[b'VRTX'][1])
        ix = struct.unpack('<%dH' % g[b'PVTX'][0], g[b'PVTX'][1])
        for tid, k in (mats[g['mat']] if g['mat'] < len(mats) else []):
            if tid >= len(names) or not g['uv']:
                continue
            u = g['uv'][min(k, len(g['uv']) - 1)]
            u = struct.unpack('<%df' % (len(u) // 4), u)
            got = parts.setdefault(names[tid], [])
            for i in range(0, len(ix) - 2, 3):
                a, b, e = ix[i:i + 3]
                x = [v[3 * b + j] - v[3 * a + j] for j in range(3)]
                y = [v[3 * e + j] - v[3 * a + j] for j in range(3)]
                area = math.sqrt((x[1] * y[2] - x[2] * y[1]) ** 2 + (x[2] * y[0] - x[0] * y[2]) ** 2 + (x[0] * y[1] - x[1] * y[0]) ** 2) * scale * scale
                on = abs((u[2 * b] - u[2 * a]) * (u[2 * e + 1] - u[2 * a + 1]) - (u[2 * e] - u[2 * a]) * (u[2 * b + 1] - u[2 * a + 1]))
                if area > 1e-4 and on > 1e-7:                   # less is one flat colour
                    got.append((on / area, area))
    for t, got in parts.items():
        if out.get(t) == 0.0 or not got:
            continue
        got.sort()
        left = .1 * sum(a for _, a in got)
        for f, a in got:
            left -= a
            if left <= 0:
                break
        out[t] = math.sqrt(f)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = '%s.%d.tmp' % (path, os.getpid())
    with open(tmp, 'w') as fh:
        json.dump(out, fh)
    try:
        os.replace(tmp, path)
    except OSError:             # another map of the same build just wrote it and is reading it: the same numbers
        os.remove(tmp)
    return out


def fineness(got, scale, workers):
    """{picture path in small letters: points of its finest level on one unit of the map} for every picture whose models are
    all known; not in it: pictures no model of the map wears, and those of emitters"""
    from concurrent.futures import ProcessPoolExecutor
    worn, jobs = [], []
    for k, data in got.items():
        if not k.lower().endswith('.mdx') or data[:4] != b'MDLX' or struct.unpack_from('<I', data, 12)[0] != 800:
            continue
        s = round(max(scale.get(k.lower(), 1.0), .05), 4)
        key = hashlib.sha1(('worn|1|%s|' % s).encode() + data).hexdigest()
        path = os.path.join(CACHE, key[:2], key + '.json')
        if os.path.isfile(path):
            with open(path) as fh:
                worn.append(json.load(fh))
        else:
            jobs.append((path, data, s))
    if jobs:
        with ProcessPoolExecutor(workers) as pool:
            worn += pool.map(_worn, sorted(jobs, key=lambda j: -len(j[1])))
    out, low = {}, {k.lower(): k for k in got}
    for w in worn:
        for t, f in w.items():
            if t in low and got[low[t]][:4] == b'BLP1':
                x, y = struct.unpack_from('<II', got[low[t]], 12)
                out[t] = min(out.get(t, 1e9), f * math.sqrt(x * y))
    return {t: f for t, f in out.items() if f > 0}


def needed(got, scale):
    """{picture path in small letters: how many of its points one unit of the map takes on the screen at the most}: CLOSEST (the
    closest zoom), or what the portraits of the models that wear it show. A model that walks and has no camera: nobody knows"""
    _paths()
    import mdxsmall as S
    import squeeze
    out = {}
    for k, data in got.items():
        if not k.lower().endswith('.mdx') or data[:4] != b'MDLX' or struct.unpack_from('<I', data, 12)[0] != 800:
            continue
        d = dict(S._chunks(data))
        cams, p, most = d.get(b'CAMS', b''), 0, CLOSEST
        while p < len(cams):
            far = math.dist(struct.unpack_from('<3f', cams, p + 84), struct.unpack_from('<3f', cams, p + 108))
            wide = 2 * far * math.tan(struct.unpack_from('<f', cams, p + 96)[0] / 1.5 / 2)      # the game shows 1 / 1.5 of the angle
            most = max(most, WINDOW / max(wide, 1e-3) / max(scale.get(k.lower().replace('_portrait.mdx', '.mdx'), 1.0), .05))
            p += struct.unpack_from('<I', cams, p)[0]
        seqs = d.get(b'SEQS', b'')
        if not cams and any(seqs[i:i + 4].lower() == b'walk' for i in range(0, len(seqs), 132)):
            most = 1e9
        for _, t in squeeze._textures(data):
            out[t] = max(out.get(t, 0.0), most)
    return out


def _kind(name, data):
    n = name.lower().replace('/', '\\')
    if n == 'war3map.doo':
        return 'trees'
    if not n.startswith(WHERE):
        return None
    if n.startswith('war3mapimported\\hud\\'):                  # the consoles are stored as small as they should be (hud_art.py)
        return None
    if n.endswith('.blp') and data[:4] == b'BLP1' and max(struct.unpack_from('<II', data, 12)) >= GOALS[-1][0]:
        return 'picture'
    if n.endswith('.mdx') and data[:4] == b'MDLX' and not n.endswith('_portrait.mdx') and len(data) > 60000:
        return 'model'
    return None


def _known():
    """INDEX as {key: (name of the piece, path in the archive)}"""
    try:
        with open(INDEX, encoding='utf-8') as fh:
            return {a: (b, p) for a, b, p in (ln.rstrip('\n').split(' ', 2) for ln in fh if ln.count(' ') >= 2)}
    except OSError:
        return {}


ROWS = {}                       # what this process made or took, as _known(): for index()


def files(got, w3u, log=print, workers=None):
    """got: {archive path: bytes} of a whole map; w3u: its unit data (how large each model is shown)"""
    _paths()
    import mapparts
    import mdxlong
    import mpqpack
    import squeeze
    cpu = os.cpu_count() or 4
    workers = workers or max(1, min(12, max(cpu - 6, cpu // 2)))
    scale = squeeze.scales(w3u)
    pillow = _pillow()
    fine, need = fineness(got, scale, workers), needed(got, scale)
    known, sizes = _known(), {k: n for rows in mapparts.lists().values() for k, n in rows}
    low = {k.lower(): k for k in got}
    out, jobs, names, keys, lack, taken = dict(got), [], [], {}, [], 0
    best = (ENCODER, LOSS, LOWEST, UNSEEN, CLOSEST)             # what the pictures are made with is part of their key
    made = best if pillow and encoder() else ()

    def short(k, d):
        return mdxlong.split(d) if k.lower().endswith('.mdx') and mdxlong.longest(d) > mdxlong.MOST else d
    for k, data in got.items():
        kind = _kind(k, data)
        if not kind:
            continue
        arg = None
        if kind == 'model':
            side = max([max(struct.unpack_from('<II', got[low[t]], 12)) for _, t in squeeze._textures(data) if t in low and got[low[t]][:4] == b'BLP1'] or [256])
            arg = (round(max(scale.get(k.lower(), 1.0), .05), 4), 1 / 2048.0 if side > 512 else 1 / 1024.0)
        elif kind == 'picture' and k.lower() in fine:
            arg = round(fine[k.lower()], 1)
            if arg >= STILL and need[k.lower()] <= CLOSEST:
                arg = (arg, STILL)

        def key(how):
            return hashlib.sha1(('%s|%d|%s|' % (kind, VERSION, {'model': (MOVE, KEYS, POINT, NORMAL), 'picture': (GOALS, FINER, TOO_FINE) + how}.get(kind)) + '%s|' % (arg,)).encode()
                                + data).hexdigest()
        keys[k] = (key(best), kind)
        path = os.path.join(CACHE, key(made)[:2], key(made))
        d, want = None, known.get(keys[k][0], ('',))[0]
        if os.path.isfile(path):
            with open(path, 'rb') as fh:
                d = short(k, fh.read())
        if want in sizes and (d is None or mpqpack.name(d) != want):        # the published one goes before the one made here
            z = mpqpack.piece(want)
            if z is not None:
                d = mpqpack.unpacked(z, sizes[want])
                taken += 1
        if d is not None:
            out[k] = d
        elif kind == 'picture' and not pillow:
            lack.append(k)
        else:
            names.append(k)
            jobs.append((path, kind, data, arg))
    if jobs:
        from concurrent.futures import ProcessPoolExecutor
        order = sorted(range(len(jobs)), key=lambda i: -len(jobs[i][2]) * (1 if jobs[i][1] == 'model' else 3))
        with mapparts.Turn(os.path.join(CACHE, 'busy')):        # one build at a time makes what is missing (install_all builds
            for i in [i for i in order if os.path.isfile(jobs[i][0])]:      # several maps side by side); the others wait and find it
                with open(jobs[i][0], 'rb') as fh:
                    out[names[i]] = fh.read()
                order.remove(i)
            if order:
                with ProcessPoolExecutor(workers) as pool:
                    for i, new in zip(order, pool.map(_job, [jobs[i] for i in order])):
                        out[names[i]] = new
    for k in got:
        out[k] = short(k, out[k])
    for k, (key_, kind) in keys.items():
        new = mpqpack.name(out[k])
        if kind == 'model' or kind == 'picture' and (made or known.get(key_, ('',))[0] == new):     # not what a machine without
            ROWS[key_] = (new, k)                                                                   # Pillow had to leave as it was
    if jobs or lack or taken:
        log('tight: %d files, %d out of map_parts, %d made now%s: %.2f MB -> %.2f MB raw' % (
            len(keys), taken, len(jobs), ', %d pictures left as they are (no Pillow)' % len(lack) if lack else '',
            sum(len(got[k]) for k in keys) / 1e6, sum(len(out[k]) for k in keys) / 1e6))
    return out


def into(m, replace, w3u):
    """replace ({archive path: bytes} for mpqwrite.build) with the smaller form of everything the finished map holds"""
    whole = {n: m.read(n) for n in m.listfile() if n not in replace}
    whole.update(replace)
    small = files(whole, w3u)
    return dict(replace, **{n: small[n] for n in small if small[n] != whole[n]})


def index(rows, all_maps=False):
    """INDEX after a build whose maps are in map_parts already: rows (ROWS of every process that built) are added, or are all
    there is when every map was built; what no finished map holds any more goes"""
    _paths()
    import mapparts
    with mapparts.Turn(os.path.join(CACHE, 'busy')):
        used = {k for m in mapparts.lists().values() for k, _ in m}
        keep = dict({} if all_maps else _known(), **rows)
        text = ''.join('%s %s %s\n' % (a, b, p) for a, (b, p) in sorted(keep.items(), key=lambda r: (r[1][1], r[0])) if b in used)
        try:
            with open(INDEX, encoding='utf-8') as fh:
                old = fh.read()
        except OSError:
            old = ''
        if text != old:
            with open(INDEX, 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)


if __name__ == '__main__':
    # tight.py MAP.w3x [OUT.w3x]: what it saves on a finished map
    _paths()
    sys.path.append('C:/Users/Admin/AppData/Roaming/Python/Python314/site-packages')
    from mpq import MPQ
    import mpqpack
    m = MPQ(sys.argv[1])
    all_ = {n: m.read(n) for n in m.listfile()}
    new = files(all_, all_['war3map.w3u'])
    kinds = {}
    for k in all_:
        t = _kind(k, all_[k])
        if t:
            a, b = kinds.get(t, (0, 0))
            kinds[t] = (a + len(mpqpack.packed(all_[k])), b + len(mpqpack.packed(new[k])))
    for t, (a, b) in kinds.items():
        print('%-8s %.2f MB -> %.2f MB packed' % (t, a / 1048576, b / 1048576))
    if len(sys.argv) > 2:
        import mpqwrite
        print(mpqwrite.build(sys.argv[1], sys.argv[2], {k: new[k] for k in new if new[k] != all_[k]}))
