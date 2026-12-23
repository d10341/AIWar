"""The buttons of the Void's buildings, units and heroes: small pictures drawn from the finished models of vd_build.py and
of vd_wraiths.py and its like, in the frame of the game's own buttons, so that a button always shows what will stand there.

button(key, model bytes, pictures) -> (BTN picture, DISBTN picture), 64 x 64 each. pictures: {texture path: picture}.
A building is seen as VIEW says, a unit through the eye of its own portrait (BUST: how much nearer, and moved by).
A small renderer in plain Python (a few seconds per picture): one moment of Stand, textured, lit from the left."""
import math
import struct

import kitbash as KB
import mdxdown as M

FINE = 4                                                        # drawn this many times larger, then made smaller
TEAM = (28, 66, 226)
NIGHT = ((9, 6, 22), (46, 26, 96))                              # behind the building: at the rim, in the middle
# key: (looking down by, turned by, height of the middle, half of the height that is seen, sideways)
VIEW = {
    'hall1': (24, 0, 126, 120, 0), 'hall2': (20, 0, 190, 150, 0), 'hall3': (20, 0, 176, 166, 0),
    'siphon': (28, 0, 104, 112, 0), 'bunker': (26, 0, 62, 88, 0), 'tower': (24, 0, 92, 92, 0),
    'altar': (16, 0, 136, 122, 0), 'rift': (18, 14, 118, 128, 0), 'gate': (12, 0, 98, 98, 0),
    'bastion': (22, 0, 134, 116, 0), 'prison': (22, 14, 126, 134, 0), 'dshrine': (28, 0, 96, 136, 0),
    'spire': (20, 0, 400, 150, 0), 'shop': (20, 22, 112, 120, 8),
}
# key: (nearer than the portrait by, moved right by, moved up by (shares of what is seen), moment of Stand)
BUST = {
    'naaru': (1.15, 0, .02, .3), 'voidling': (1.08, 0, .04, .3), 'witch': (1.12, 0, .10, .05), 'drake': (1.08, .02, .02, .3),
    'terror': (.95, 0, .12, .3), 'lord': (1.16, 0, .02, .3), 'sorc': (1.05, 0, .14, .05), 'ndragon': (1.12, 0, .04, .3),
    'shade': (1.05, 0, .04, .3), 'hydra': (.92, -.06, .10, .3),
}


def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


# --------------------------------------------------------------------------- the model
def _materials(data):
    """[[(filter mode, shading flags, texture, alpha)]]"""
    b, o, out = dict(M._chunks(data))[b'MTLS'], 0, []
    while o < len(b):
        size, _, _, _, n = struct.unpack_from('<III4sI', b, o)
        q, layers = o + 20, []
        for _ in range(n):
            z, mode, flags, tex, _, _, alpha = struct.unpack_from('<IIIIiIf', b, q)
            layers.append((mode, flags, tex, alpha))
            q += z
        out.append(layers)
        o += size
    return out


def _levels(img):
    """a picture and its smaller versions: [(width, height, RGBA bytes)]"""
    Image = _pil()[0]
    out, m = [], img.convert('RGBA')
    while True:
        out.append((m.size[0], m.size[1], m.tobytes()))
        if min(m.size) <= 4:
            return out
        m = m.resize((m.size[0] // 2, m.size[1] // 2), Image.BOX)


def _facing(m, mats, eye, across, up):
    """bones that always turn to the eye: their own +X looks at it"""
    for i, n in m.nodes.items():
        if n['flags'] & 0x78:
            a, p = mats[i], n['pivot']
            c = KB.apply(a, p)
            s = [math.sqrt(sum(KB.turn(a, e)[k] ** 2 for k in range(3))) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
            rot = tuple(tuple(v[k] * s[j] for j, v in enumerate((eye, across, up))) for k in range(3))
            mats[i] = KB.about(rot, p, c)
    return mats


def _at(body, o, end, tag, t):
    """the value of the track tag that lies between o and end of body, at the frame t (straight from key to key), or None"""
    while o + 16 <= end:
        n, how = struct.unpack_from('<II', body, o + 4)
        wide = 1 if body[o:o + 4] == b'KGAO' else 3 if body[o:o + 4] in (b'KCTR', b'KTTR', b'KGAC') else 1
        step = 4 + 4 * wide * (3 if how > 1 else 1)
        if body[o:o + 4] == tag:
            k = [struct.unpack_from('<i%df' % wide, body, o + 16 + i * step) for i in range(n)]
            a = max([q for q in k if q[0] <= t], default=k[0], key=lambda q: q[0])
            b = min([q for q in k if q[0] > t], default=a, key=lambda q: q[0])
            f = (t - a[0]) / float(b[0] - a[0]) if b[0] > a[0] else 0.0
            return tuple(x + (y - x) * f for x, y in zip(a[1:], b[1:]))
        o += 16 + n * step
    return None


def _loaded(data, seq):
    """the model; asked for a sequence, the one of just this name comes before "Stand Victory" and its like"""
    m = KB.load(data)
    m.seqs.sort(key=lambda q: q[0].lower() != seq.lower())
    return m


def _when(m, seq, frac):
    n, s, e = next(q for q in m.seqs if q[0].lower().startswith(seq.lower()))
    return n, s + (e - s) * frac


def hidden(data, m, seq, frac):
    """numbers of the geosets that cannot be seen at this moment"""
    t, out = _when(m, seq, frac)[1], set()
    a, b = [_when(m, seq, f)[1] for f in (0, 1)]
    body, o = dict(M._chunks(data)).get(b'GEOA', b''), 0
    while o < len(body):
        size, alpha = struct.unpack_from('<If', body, o)
        g = struct.unpack_from('<i', body, o + 24)[0]
        if body[o + 28:o + 32] == b'KGAO':
            n, how = struct.unpack_from('<II', body, o + 32)
            step = 8 if how < 2 else 16
            keys = [struct.unpack_from('<if', body, o + 44 + i * step) for i in range(n)]
            keys = [q for q in keys if a <= q[0] <= b]
            if keys:
                alpha = max([q for q in keys if q[0] <= t], default=keys[0], key=lambda q: q[0])[1]
        if alpha < .5:
            out.add(g)
        o += size
    return out


def eye(data, m, seq, frac, near=1.0, right=0.0, higher=0.0):
    """the view through the camera of a model: the five numbers of a VIEW"""
    body, t = dict(M._chunks(data))[b'CAMS'], _when(m, seq, frac)[1]
    end = struct.unpack_from('<I', body, 0)[0]
    p, angle, q = struct.unpack_from('<3f', body, 84), struct.unpack_from('<f', body, 96)[0], struct.unpack_from('<3f', body, 108)
    p, q = (tuple(x + y for x, y in zip(v, _at(body, 120, end, tag, t) or (0, 0, 0))) for v, tag in ((p, b'KCTR'), (q, b'KTTR')))
    d = tuple(x - y for x, y in zip(p, q))
    far = math.sqrt(KB.dot(d, d))
    turned, pitch = -math.atan2(d[1], d[0]), math.asin(d[2] / far)
    half = far * math.tan(angle / 2) / near
    cp, sp, cy, sy = math.cos(pitch), math.sin(pitch), math.cos(turned), math.sin(turned)
    mid = KB.dot(q, (-cy * sp, sy * sp, cp)) + higher * half
    return math.degrees(pitch), math.degrees(turned), mid / cp, half, KB.dot(q, (sy, cy, 0.0)) + right * half


def shot(data, pictures, view, side, seq='Stand', frac=.12, team=TEAM):
    """RGB picture (side x side) of a model"""
    Image = _pil()[0]
    m = _loaded(data, seq)
    pitch, turned, mid, half, sideways = view
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cy, sy = math.cos(math.radians(turned)), math.sin(math.radians(turned))
    eye, across, up = (cy * cp, -sy * cp, sp), (sy, cy, 0.0), (-cy * sp, sy * sp, cp)
    sun = KB.unit(tuple(.50 * eye[k] - .52 * across[k] + .72 * up[k] for k in range(3)))
    mats = _facing(m, KB.pose(m, seq, frac), eye, across, up)
    k = side / (2.0 * half)
    names = {n.lower(): p for n, p in pictures.items()}
    levels = {}
    looks = []
    for layers in _materials(data):
        look = []
        for mode, flags, tex, alpha in layers:
            kind, name = m.tex[tex]
            if kind == 0 and tex not in levels:
                p = names.get(name.lower())
                if p is None:
                    raise SystemExit('icon: no picture for the texture ' + name)
                levels[tex] = _levels(p[0] if isinstance(p, tuple) else p)
            look.append((mode, flags & 1, levels.get(tex) if kind == 0 else None, alpha))
        looks.append((look, any(l[1] & 0x10 for l in layers)))
    far = [-1e30] * (side * side)
    R, G, B = [], [], []
    for y in range(side):
        for x in range(side):
            f = max(0.0, 1 - math.hypot(x - side * .5, y - side * .46) / (side * .60)) ** 1.5
            for ch, a, b in zip((R, G, B), *NIGHT):
                ch.append(a + (b - a) * f)
    away = hidden(data, m, seq, frac)
    order = sorted((g for i, g in enumerate(m.geos) if i not in away), key=lambda g: looks[g.mat][0][0][0] > 1)
    for g in order:
        look, both = looks[g.mat]
        solid = look[0][0] < 2
        s = KB.skin(g, mats)
        X = [side * .5 + (KB.dot(p, across) - sideways) * k for p in s.P]
        Y = [side * .5 - (KB.dot(p, up) - mid * cp) * k for p in s.P]
        Z = [KB.dot(p, eye) for p in s.P]
        L = [.46 + .74 * max(0.0, KB.dot(n, sun)) + .16 * max(0.0, KB.dot(n, eye)) for n in s.N]
        for a, b, c in g.T:
            xa, xb, xc, ya, yb, yc = X[a], X[b], X[c], Y[a], Y[b], Y[c]
            den = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
            if abs(den) < 1e-9 or (den > 0 and not both):
                continue
            x0, x1 = max(0, int(min(xa, xb, xc))), min(side - 1, int(max(xa, xb, xc)) + 1)
            y0, y1 = max(0, int(min(ya, yb, yc))), min(side - 1, int(max(ya, yb, yc)) + 1)
            if x0 > x1 or y0 > y1:
                continue
            (ua, va), (ub, vb), (uc, vc) = g.UV[a], g.UV[b], g.UV[c]
            use = []
            for mode, plain, lv, alpha in look:
                if lv is None:
                    use.append((mode, plain, None, alpha))
                    continue
                area = abs((ub - ua) * (vc - va) - (uc - ua) * (vb - va)) * lv[0][0] * lv[0][1] / abs(den)
                n = int(max(0, min(len(lv) - 1, .5 * math.log(max(area, 1e-9), 2) + .5)))
                use.append((mode, plain, lv[n], alpha))
            i0, i1, j0, j1 = (yb - yc) / den, (xc - xb) / den, (yc - ya) / den, (xa - xc) / den
            for y in range(y0, y1 + 1):
                fy = y + .5 - yc
                for x in range(x0, x1 + 1):
                    fx = x + .5 - xc
                    p = i0 * fx + i1 * fy
                    q = j0 * fx + j1 * fy
                    r = 1 - p - q
                    if p < 0 or q < 0 or r < 0:
                        continue
                    z = p * Z[a] + q * Z[b] + r * Z[c]
                    o = y * side + x
                    if z <= far[o]:
                        continue
                    u, v = p * ua + q * ub + r * uc, p * va + q * vb + r * vc
                    li = p * L[a] + q * L[b] + r * L[c]
                    cr, cg, cb = R[o], G[o], B[o]
                    keep = True
                    for n, (mode, plain, lv, alpha) in enumerate(use):
                        if lv is None:
                            tr, tg, tb, ta = team[0], team[1], team[2], 255
                        else:
                            w, h, t = lv
                            e = 4 * (int(v * h) % h * w + int(u * w) % w)
                            tr, tg, tb, ta = t[e], t[e + 1], t[e + 2], t[e + 3]
                        if mode == 1 and ta < 192:
                            if n == 0:
                                keep = False
                                break
                            continue
                        f = 1.0 if plain else li
                        if mode < 2:
                            cr, cg, cb = tr * f, tg * f, tb * f
                        elif mode == 2:
                            q_ = ta / 255.0 * alpha
                            cr, cg, cb = cr + (tr * f - cr) * q_, cg + (tg * f - cg) * q_, cb + (tb * f - cb) * q_
                        else:
                            q_ = ta / 255.0 * alpha * f
                            cr, cg, cb = cr + tr * q_, cg + tg * q_, cb + tb * q_
                    if keep:
                        R[o], G[o], B[o] = min(cr, 255.0), min(cg, 255.0), min(cb, 255.0)
                        if solid:
                            far[o] = z
    one = lambda ch: Image.frombytes('L', (side, side), bytes(int(v) for v in ch))
    return Image.merge('RGB', (one(R), one(G), one(B)))


# --------------------------------------------------------------------------- the button
FRAMES = '''Necropolis BlackCitadel Crypt GraveYard Ziggurat ZigguratUpgrade FrostTower AltarOfDarkness TempleOfTheDamned
SlaughterHouse BoneYard TombOfRelics SacrificialPit TownHall Keep Castle Farm HumanBarracks GreatHall Stronghold Fortress'''.split()
_frame = None


def frame():
    """the frame of the game's own buttons: what many of them have in common along the rim, {(x, y): colour}"""
    global _frame
    if _frame is None:
        import gamedata
        import vd_assets as VA
        px = [VA.blp_rgba(gamedata.read('ReplaceableTextures\\CommandButtons\\BTN%s.blp' % n)).convert('RGB').load() for n in FRAMES]
        rim = lambda x, y: x < 4 or y < 4 or x > 59 or y > 59
        _frame = {(x, y): tuple(sorted(p[x, y][c] for p in px)[len(px) // 2] for c in range(3)) for y in range(64) for x in range(64) if rim(x, y)}
    return _frame


def button(key, data, pictures):
    """(BTN picture, DISBTN picture) of a building, a unit or a hero"""
    Image, ImageChops, _, ImageFilter = _pil()
    if key in VIEW:
        big = shot(data, pictures, VIEW[key], 56 * FINE)
    else:
        near, right, higher, frac = BUST.get(key, (1.0, 0.0, 0.0, .3))
        big = shot(data, pictures, eye(data, _loaded(data, 'Stand'), 'Stand', frac, near, right, higher), 56 * FINE, 'Stand', frac)
    glow = big.point(lambda v: max(0, v - 150) * 2).filter(ImageFilter.GaussianBlur(2.4 * FINE)).point(lambda v: int(v * .55))
    big = ImageChops.screen(big, glow)
    art = big.resize((56, 56), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 70, 2)).point(lambda v: min(255, int(255 * (v / 255.0) ** .86)))
    out = Image.new('RGB', (64, 64))
    out.paste(art, (4, 4))
    for p, c in frame().items():
        out.putpixel(p, c)
    grey = art.convert('L').convert('RGB')
    dim = .55 if key in VIEW else .78
    dull = Image.blend(art, grey, .5).point(lambda v: int(v * dim))
    rim = Image.new('L', (64, 64), 0)
    rim.paste(255, (9, 9, 55, 55))
    rim = rim.filter(ImageFilter.GaussianBlur(3)).point(lambda v: v)
    dis = Image.new('RGB', (64, 64))
    dis.paste(dull, (4, 4), rim.crop((4, 4, 60, 60)))
    return out.convert('RGBA'), dis.convert('RGBA')
