"""Model / texture safety checks for the imported files of a map (2026-12-04, after Lady Malande's model showed up
invisible in the sandbox and nothing in the build noticed).

check(imports) -> list of problems; build_map.py and testmap.py stop the build when it is not empty.
  MDX   'MDLX' + version 800; every layer's texture id and every geoset's material id in range; faces, vertex groups
        and bone lists of each geoset in range (_geoset_problems); no texture of the list may be empty and
        non-replaceable, used or not; every used texture path must be imported or be a game file (gamedata);
        every size adds up and every node, texture or sequence number points at something (mdxstrict.py).
  BLP   BLP1 alpha bits 0 / 1 / 4 / 8 (JPEG: 0..8); power-of-two size; every mipmap inside the file.
merge(imports, new, who) replaces imports.update(): the same archive name twice with different bytes is an error
(update() used to overwrite silently).
"""
import struct

import mdxstrict

B1 = chr(92)


def _chunks(d):
    p = 4
    while p + 8 <= len(d):
        tag, size = d[p:p + 4], struct.unpack_from('<I', d, p + 4)[0]
        yield tag, d[p + 8:p + 8 + size]
        p += 8 + size


def _geoset_problems(name, gi, arr):
    """index ranges inside one geoset: faces -> vertices, vertices -> bone groups (GNDX), groups -> MATS.  A Reforged
    export can leave GNDX full of 255 placeholders (its weights are in SKIN); the game reads past the groups and
    crashes when the unit appears (Void Golem, 2026-12-20)."""
    out = []
    nv = arr[b'VRTX'][0]
    pv = arr[b'PVTX']
    if pv[0] and max(struct.unpack('<%dH' % pv[0], pv[1])) >= nv:
        out.append('%s: geoset %d has a face on a vertex past its %d vertices' % (name, gi, nv))
    if arr[b'GNDX'][0] != nv:
        out.append('%s: geoset %d has %d vertex groups for %d vertices' % (name, gi, arr[b'GNDX'][0], nv))
    ng = arr[b'MTGC'][0]
    if arr[b'GNDX'][1] and max(arr[b'GNDX'][1]) >= ng:
        out.append('%s: geoset %d vertex group %d of %d (bone weights not converted)'
                   % (name, gi, max(arr[b'GNDX'][1]), ng))
    if ng and sum(struct.unpack('<%dI' % ng, arr[b'MTGC'][1])) != arr[b'MATS'][0]:
        out.append('%s: geoset %d group sizes do not add up to its %d bones' % (name, gi, arr[b'MATS'][0]))
    return out


def mdx_problems(name, d, have):
    """have(path) -> True if that texture exists (imported or in the game)"""
    out = []
    if d[:4] != b'MDLX':
        return ['%s: not an MDX file' % name]
    broken = mdxstrict.problems(d)
    if broken:
        return ['%s: %s' % (name, x) for x in broken]
    texs, mats, geos = [], [], []
    for tag, body in _chunks(d):
        if tag == b'VERS':
            v = struct.unpack('<I', body[:4])[0]
            if v != 800:
                out.append('%s: MDX version %d (800 expected)' % (name, v))
        elif tag == b'TEXS':
            for i in range(0, len(body) - 267, 268):
                rid = struct.unpack_from('<I', body, i)[0]
                texs.append((rid, body[i + 4:i + 264].split(b'\0')[0].decode('latin1')))
        elif tag == b'MTLS':
            p = 0
            while p + 12 <= len(body):
                msize = struct.unpack_from('<I', body, p)[0]
                q = p + 12
                layers = []
                if body[q:q + 4] == b'LAYS':
                    n = struct.unpack_from('<I', body, q + 4)[0]
                    q += 8
                    for _ in range(n):
                        lsize = struct.unpack_from('<I', body, q)[0]
                        layers.append(struct.unpack_from('<I', body, q + 12)[0])
                        q += max(lsize, 1)
                mats.append(layers)
                if msize <= 0:
                    break
                p += msize
        elif tag == b'GEOS':
            p = 0
            while p + 4 <= len(body):
                gsize = struct.unpack_from('<I', body, p)[0]
                g = body[p + 4:p + gsize]
                q = 0
                ok = True
                arr = {}
                for t, w in ((b'VRTX', 12), (b'NRMS', 12), (b'PTYP', 4), (b'PCNT', 4), (b'PVTX', 2), (b'GNDX', 1),
                             (b'MTGC', 4), (b'MATS', 4)):
                    if g[q:q + 4] != t:
                        ok = False
                        break
                    n = struct.unpack_from('<I', g, q + 4)[0]
                    arr[t] = (n, g[q + 8:q + 8 + n * w])
                    q += 8 + n * w
                if ok:
                    geos.append(struct.unpack_from('<I', g, q)[0])
                    out += _geoset_problems(name, len(geos) - 1, arr)
                if gsize <= 0:
                    break
                p += gsize
    used = set()
    for m, layers in enumerate(mats):
        for t in layers:
            if t >= len(texs):
                out.append('%s: material %d uses texture %d of %d' % (name, m, t, len(texs)))
            else:
                used.add(t)
    for g, m in enumerate(geos):
        if m >= len(mats):
            out.append('%s: geoset %d uses material %d of %d' % (name, g, m, len(mats)))
    for t, (rid, path) in enumerate(texs):
        # the game loads every texture of the list, used or not: Prime Worldsoul Azeroth (2026-12-20) had one
        # unused empty entry and stayed invisible in game, the only model of the maps with one
        if rid == 0 and not path:
            out.append('%s: texture %d is empty and not replaceable' % (name, t))
    for t in sorted(used):
        rid, path = texs[t]
        if rid == 0 and not path:
            continue
        elif rid == 0 and not have(path):
            out.append('%s: texture %r is neither imported nor a game file' % (name, path))
    return out


def blp_problems(name, d):
    if d[:4] != b'BLP1':
        return []                              # BLP0 / BLP2 are not used by these maps
    if len(d) < 156:
        return ['%s: BLP header cut short' % name]
    comp, abits, w, h = struct.unpack_from('<4I', d, 4)
    out = []
    # paletted: 0 / 1 / 4 / 8; JPEG: 0..8 (several DD pack icons in the maps say 6 and show fine in game)
    if (comp == 1 and abits not in (0, 1, 4, 8)) or (comp == 0 and abits > 8):
        out.append('%s: BLP alpha bits %d (%s)' % (name, abits, '0, 1, 4 or 8 expected' if comp == 1 else 'JPEG: 0..8 expected'))
    if w < 1 or h < 1 or w & (w - 1) or h & (h - 1):
        out.append('%s: BLP size %dx%d is not a power of two' % (name, w, h))
    offs = struct.unpack_from('<16I', d, 28)
    sizes = struct.unpack_from('<16I', d, 92)
    for k in range(16):
        if sizes[k] and offs[k] + sizes[k] > len(d):
            out.append('%s: BLP mipmap %d lies outside the file' % (name, k))
    if not sizes[0]:
        out.append('%s: BLP has no image data' % name)
    return out


def check(imports):
    import gamedata
    names = set(k.lower() for k in imports)
    cache = {}

    def have(path):
        lo = path.lower()
        if lo in names:
            return True
        if lo not in cache:
            cache[lo] = bool(gamedata.which(path))
        return cache[lo]

    out = []
    for name, d in sorted(imports.items()):
        lo = name.lower()
        if lo.endswith('.mdx'):
            out += mdx_problems(name, d, have)
        elif lo.endswith('.blp'):
            out += blp_problems(name, d)
    return out


def merge(imports, new, who=''):
    """imports.update(new), but the same name with different bytes stops the build"""
    for k, v in new.items():
        old = imports.get(k)
        if old is not None and old != v:
            raise SystemExit('import conflict: %s is given twice with different content (%s)' % (k, who or 'a module'))
        imports[k] = v
    return imports


def require(loaded, allow_missing=False):
    """loaded: [(module name, what its load() returned)]. A hero module whose files are missing used to vanish from
    the maps without a word (heroes7.load() returned None and Anya, Gathios and Malande were left out); now the build
    stops, unless --allow-missing was given."""
    gone = [name for name, v in loaded if not v]
    if not gone:
        return
    msg = 'hero modules without their files: ' + ', '.join(gone)
    if 'heroes7' in gone:
        import heroes7
        msg += '\n  heroes7 / Azshara missing: ' + '\n    '.join([''] + heroes7.missing())
    if allow_missing:
        print('WARNING (--allow-missing): ' + msg)
    else:
        raise SystemExit(msg + '\n(build with --allow-missing to leave them out)')


def stop_on_problems(imports):
    probs = check(imports)
    if probs:
        print('\n'.join(probs[:60]))
        raise SystemExit('model check failed: %d problem(s)' % len(probs))
    print('model check ok (%d imported files)' % len(imports))
