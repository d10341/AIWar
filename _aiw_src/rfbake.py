"""Stand-ins for the Reforged-only game textures a converted Reforged model still uses (1.31 has none of them).

Two steps, best first (hb_assets.REFORGED says which one each missing texture gets):

* layout match: a texture of the downloads painted on the same UV layout (modellers repaint Blizzard's textures, so
  a pack often holds a recoloured copy of the very texture a model borrows). rank() scores every candidate by colour
  continuity across the model's UV seams: each 3D edge that is cut in UV space must show the same colour on both
  sides. The score is the mean colour step across the seams over the same step with the sides paired at random,
  plus the share of the meshes the candidate leaves black or see-through: about 0.3 for a texture on its own model,
  0.8 - 1 for an unrelated one. Run it with python -I rfbake.py MODEL.mdx FOLDER [texture name ...].
* bake: no layout match on disk (weapons, small armour pieces): a texture painted in the meshes' own UV layout,
  in colours sampled from the rest of the model (palette()): every UV island gets a metal rim, a dark groove and
  a bevel inside it (UV islands are cut along the edges of the shape), shading from the mesh normals and a little
  noise. 'armor' paints dark panels with light rims, 'metal' light panels with dark rims, 'crystal' a glassy gradient
  in the dark colour's hue that brightens towards the tip.
Pure Python (no numpy); Pillow for the images.
"""
import math, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, 'tools'), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
_MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if _MAPGEN not in sys.path:
    sys.path.append(_MAPGEN)


def tex_name(path):
    """a model's texture path -> its file name in lower case (the key of hb_assets' subst tables)"""
    return path.replace('/', '\\').split('\\')[-1].lower()


def geosets(data):
    """the LOD 0 meshes of a Reforged (1000 / 1100) or classic model: [{i, verts, norms, tris, uvs, tex, filt}]"""
    import vd_assets as VA, mdxdown as M
    d = VA.v1100_to_1000(data)
    ch = dict(M._chunks(d))
    ver = struct.unpack('<I', ch[b'VERS'])[0]
    tex = VA.textures(d)
    mats = VA.material_textures(d)
    lods = VA.geoset_lods(d) if ver > 800 else None
    body, p, filt = ch[b'MTLS'], 0, []
    while p < len(body):                    # filter mode of each material's first layer
        inc = struct.unpack_from('<I', body, p)[0]
        q = p + 12 + (80 if ver > 800 else 0)
        n = struct.unpack_from('<I', body, q + 4)[0]
        filt.append(struct.unpack_from('<I', body, q + 12)[0] if n else -1)
        p += inc
    out = []
    for gi, g in enumerate(M._parse_geosets(ch[b'GEOS'], ver)):
        if lods and lods[gi] != 0:
            continue
        n, vb = g['parts'][b'VRTX']
        nn, nb = g['parts'][b'NRMS']
        tn, tb = g['parts'][b'PVTX']
        idx = struct.unpack('<%dH' % tn, tb)
        un = struct.unpack_from('<I', g['uv'], 12)[0]
        mid = struct.unpack_from('<I', g['head'], 0)[0]
        out.append(dict(i=gi, verts=[struct.unpack_from('<3f', vb, 12 * k) for k in range(n)],
                        norms=[struct.unpack_from('<3f', nb, 12 * k) for k in range(nn)],
                        tris=[idx[k:k + 3] for k in range(0, tn - 2, 3)],
                        uvs=[struct.unpack_from('<2f', g['uv'], 16 + 8 * k) for k in range(un)],
                        tex=tex[mats[mid][1][0]], filt=filt[mid]))
    return out


# --------------------------------------------------------------------------- sampling
def _thumb(img, r):
    return img.convert('RGBA').resize((r, r)).tobytes()


def _at(px, r, u, v):
    x = int((u % 1.0) * r) % r
    y = int((v % 1.0) * r) % r
    i = 4 * (y * r + x)
    return px[i], px[i + 1], px[i + 2], px[i + 3]


def palette(geos, images, r=64):
    """(dark, light): mean colour of the model's dark coloured surfaces (cloth, leather, lacquer) and of its bright
    grey ones (metal), sampled where the meshes' vertices and triangle centres fall on their textures.
    images: {texture file name (lower case): PIL image} of every texture the model has"""
    dark, light = [0, 0, 0, 0], [0, 0, 0, 0]
    for g in geos:
        im = images.get(tex_name(g['tex']))
        if im is None:
            continue
        px = _thumb(im, r)
        uv = g['uvs']
        pts = list(uv) + [((uv[a][0] + uv[b][0] + uv[c][0]) / 3.0, (uv[a][1] + uv[b][1] + uv[c][1]) / 3.0)
                          for a, b, c in g['tris']]
        for u, v in pts:
            cr, cg, cb, ca = _at(px, r, u, v)
            if ca < 128:
                continue
            mx, mn = max(cr, cg, cb), min(cr, cg, cb)
            lum = 0.299 * cr + 0.587 * cg + 0.114 * cb
            sat = (mx - mn) / float(mx) if mx else 0.0
            if sat < 0.22 and lum > 135:
                light = [light[0] + cr, light[1] + cg, light[2] + cb, light[3] + 1]
            elif sat > 0.28 and 22 < lum < 95:
                dark = [dark[0] + cr, dark[1] + cg, dark[2] + cb, dark[3] + 1]
    d = tuple(c / dark[3] for c in dark[:3]) if dark[3] else (60.0, 40.0, 80.0)
    l = tuple(c / light[3] for c in light[:3]) if light[3] else (200.0, 200.0, 210.0)
    return d, l


# --------------------------------------------------------------------------- bake
def _hash(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def _noise(x, y, cell, s):
    gx, gy = x / float(cell), y / float(cell)
    x0, y0 = int(math.floor(gx)), int(math.floor(gy))
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(x0, y0, s), _hash(x0 + 1, y0, s)
    c, d = _hash(x0, y0 + 1, s), _hash(x0 + 1, y0 + 1, s)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def bake(geos, kind, dark, light, size=256, seed=1):
    """an RGBA image in the UV layout of geos (the meshes of one missing texture); see the module notes"""
    from PIL import Image
    S = size
    N = S * S
    mask = bytearray(N)
    shade = [0.0] * N                    # interpolated normal z (up)
    height = [0.0] * N                   # 0 at the mesh's lowest point, 1 at its tip (for 'crystal')
    allv = [v for g in geos for v in g['verts']]
    if not allv:
        return Image.new('RGBA', (S, S), tuple(int(c) for c in dark) + (255,))
    # the long axis of the meshes: the tip of a crystal is the end farthest out along it
    ext = [max(v[k] for v in allv) - min(v[k] for v in allv) for k in range(3)]
    ax = ext.index(max(ext))
    lo, hi = min(v[ax] for v in allv), max(v[ax] for v in allv)
    cen = [sum(v[k] for v in allv) / len(allv) for k in range(3)]
    tip_hi = (hi - cen[ax]) <= (cen[ax] - lo)   # the thinner end is the tip
    for g in geos:
        V, Nm, UV = g['verts'], g['norms'], g['uvs']
        for a, b, c in g['tris']:
            P = (UV[a], UV[b], UV[c])
            fu = math.floor(min(p[0] for p in P))
            fv = math.floor(min(p[1] for p in P))
            (ax_, ay), (bx, by), (cx, cy) = [((p[0] - fu) * S, (p[1] - fv) * S) for p in P]
            den = (by - cy) * (ax_ - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            nz = [Nm[k][2] if k < len(Nm) else 0.0 for k in (a, b, c)]
            hz = []
            for k in (a, b, c):
                t = (V[k][ax] - lo) / ((hi - lo) or 1.0)
                hz.append(1.0 - t if not tip_hi else t)
            for y in range(int(math.floor(min(ay, by, cy))), int(math.ceil(max(ay, by, cy))) + 1):
                for x in range(int(math.floor(min(ax_, bx, cx))), int(math.ceil(max(ax_, bx, cx))) + 1):
                    px, py = x + 0.5, y + 0.5
                    w0 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
                    w1 = ((cy - ay) * (px - cx) + (ax_ - cx) * (py - cy)) / den
                    w2 = 1.0 - w0 - w1
                    if w0 < -0.01 or w1 < -0.01 or w2 < -0.01:
                        continue
                    i = (y % S) * S + (x % S)
                    mask[i] = 1
                    shade[i] = w0 * nz[0] + w1 * nz[1] + w2 * nz[2]
                    height[i] = w0 * hz[0] + w1 * hz[1] + w2 * hz[2]
    # distance (texels, 4-neighbour) from each covered texel to the edge of its UV island
    INF = 1 << 20
    dist = [INF] * N
    q = []
    for i in range(N):
        if mask[i]:
            x, y = i % S, i // S
            if (not mask[y * S + (x + 1) % S] or not mask[y * S + (x - 1) % S]
                    or not mask[((y + 1) % S) * S + x] or not mask[((y - 1) % S) * S + x]):
                dist[i] = 0
                q.append(i)
    h = 0
    while h < len(q):
        i = q[h]
        h += 1
        x, y = i % S, i // S
        for j in (y * S + (x + 1) % S, y * S + (x - 1) % S, ((y + 1) % S) * S + x, ((y - 1) % S) * S + x):
            if mask[j] and dist[j] == INF:
                dist[j] = dist[i] + 1
                q.append(j)
    tw = max(1, S // 128)
    out = bytearray(4 * N)
    white = (255.0, 255.0, 255.0)
    glass = tuple(c * 215.0 / max(1.0, max(dark)) for c in dark)     # the dark colour's hue, brightened
    for i in range(N):
        if not mask[i]:
            continue
        x, y = i % S, i // S
        n1 = _noise(x, y, max(2, S // 32), seed)
        n2 = _noise(x, y, max(4, S // 8), seed + 7)
        d = dist[i]
        lit = 0.86 + 0.14 * max(-1.0, min(1.0, shade[i]))
        if kind == 'crystal':
            t = 0.15 + 0.7 * height[i] ** 1.5
            col = [glass[k] + (white[k] - glass[k]) * t for k in range(3)]
            if d <= tw:
                col = [c + (255 - c) * 0.55 for c in col]
            f = lit * (0.94 + 0.12 * n1)
        else:
            base, rim = (dark, light) if kind == 'armor' else (light, dark)
            if d <= tw:
                col, f = list(rim), 0.9 + 0.2 * n1
            elif d == tw + 1:
                col, f = list(dark), 0.45
            elif d <= tw + 3:
                col, f = list(base), 1.22
            else:
                col, f = list(base), 0.88 + 0.12 * n1 + 0.1 * (n2 - 0.5)
            f *= lit
        for k in range(3):
            out[4 * i + k] = max(0, min(255, int(col[k] * f)))
        out[4 * i + 3] = 255
    # bleed the islands' colours outwards (bilinear filtering and mipmaps read past their edges)
    seen = bytearray(mask)
    q = [i for i in range(N) if mask[i]]
    h = 0
    while h < len(q):
        i = q[h]
        h += 1
        x, y = i % S, i // S
        for j in (y * S + (x + 1) % S, y * S + (x - 1) % S, ((y + 1) % S) * S + x, ((y - 1) % S) * S + x):
            if not seen[j]:
                seen[j] = 1
                out[4 * j:4 * j + 4] = out[4 * i:4 * i + 4]
                q.append(j)
    if not q:
        return Image.new('RGBA', (S, S), tuple(int(c) for c in dark) + (255,))
    return Image.frombytes('RGBA', (S, S), bytes(out))


# --------------------------------------------------------------------------- layout match
def seam_pairs(geos, target):
    """[(mesh a, (uv, uv) on a, mesh b, (uv, uv) on b)]: the 3D edges of the target meshes that are cut in UV space"""
    key = lambda p: (round(p[0], 2), round(p[1], 2), round(p[2], 2))
    edges = {}
    for g in geos:
        for t in g['tris']:
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]
                ka, kb = key(g['verts'][a]), key(g['verts'][b])
                if ka == kb:
                    continue
                if kb < ka:
                    ka, kb, a, b = kb, ka, b, a
                edges.setdefault((ka, kb), []).append((g['i'], g['uvs'][a], g['uvs'][b]))
    out = []
    for es in edges.values():
        for x in range(len(es)):
            for y in range(x + 1, len(es)):
                (ga, a1, a2), (gb, b1, b2) = es[x], es[y]
                if ga not in target and gb not in target:
                    continue
                if ga == gb and abs(a1[0] - b1[0]) + abs(a1[1] - b1[1]) + abs(a2[0] - b2[0]) + abs(a2[1] - b2[1]) < 1e-4:
                    continue
                if ga not in target:
                    (ga, a1, a2), (gb, b1, b2) = (gb, b1, b2), (ga, a1, a2)
                out.append((ga, (a1, a2), gb, (b1, b2)))
    return out


def seam_score(pairs, target, cand, known, uvs, r=128):
    """see the module notes; None when the seams say nothing (too few, or all on one flat colour)"""
    import random
    A, B = [], []
    for ga, (a1, a2), gb, (b1, b2) in pairs:
        pb = cand if gb in target else known.get(gb)
        if pb is None:
            continue
        for k in (0.2, 0.5, 0.8):
            A.append(_at(cand, r, a1[0] + (a2[0] - a1[0]) * k, a1[1] + (a2[1] - a1[1]) * k))
            B.append(_at(pb, r, b1[0] + (b2[0] - b1[0]) * k, b1[1] + (b2[1] - b1[1]) * k))
    if len(A) < 9:
        return None
    diff = lambda x, y: (abs(x[0] - y[0]) + abs(x[1] - y[1]) + abs(x[2] - y[2])) / 3.0
    seam = sum(diff(a, b) for a, b in zip(A, B)) / len(A)
    rnd = random.Random(7)
    base = 0.0
    for _ in range(8):
        perm = list(range(len(B)))
        rnd.shuffle(perm)
        base += sum(diff(A[i], B[perm[i]]) for i in range(len(A))) / len(A) / 8.0
    if base < 6:
        return None
    step = uvs[::max(1, len(uvs) // 400)]
    empty = 0
    for u, v in step:
        cr, cg, cb, ca = _at(cand, r, u, v)
        empty += (cr + cg + cb < 30 or ca < 100)
    return seam / base + empty / float(len(step))


def rank(model, folder, names=None, top=6):
    """{missing texture name: [(score, candidate file)]} for a model's textures that are not beside it"""
    import vd_assets as VA
    geos = geosets(open(model, 'rb').read())
    r = 128
    known, by = {}, {}
    for g in geos:
        by.setdefault(g['tex'], []).append(g)
        f = VA._find_texture(model, g['tex']) if g['tex'].lower().endswith(VA.TEX_EXT) else None
        if f:
            known[g['i']] = _thumb(VA._open_image(f), r)
    cands = []
    for dp, dn, fn in os.walk(folder):
        for f in fn:
            if f.lower().endswith(('.dds', '.blp', '.tga', '.png')) and not f.lower().startswith(('btn', 'disbtn')):
                try:
                    cands.append((os.path.join(dp, f), _thumb(VA._open_image(os.path.join(dp, f)), r)))
                except Exception:
                    pass
    out = {}
    for t, gs in by.items():
        nm = tex_name(t)
        if names and nm not in names:
            continue
        if not names and (not t.lower().endswith(VA.TEX_EXT) or VA._find_texture(model, t)):
            continue
        target = {g['i'] for g in gs}
        pairs = seam_pairs(geos, target)
        uvs = [uv for g in gs for uv in g['uvs']]
        res = []
        for f, px in cands:
            s = seam_score(pairs, target, px, known, uvs, r)
            if s is not None:
                res.append((round(s, 2), f))
        out[nm] = sorted(res)[:top]
    return out


if __name__ == '__main__':
    sys.path.append(os.path.join(os.environ.get('APPDATA', ''), 'Python', 'Python314', 'site-packages'))
    for nm, res in rank(sys.argv[1], sys.argv[2], [a.lower() for a in sys.argv[3:]] or None).items():
        print(nm)
        for s, f in res:
            print('   %.2f  %s' % (s, f))
