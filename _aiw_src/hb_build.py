"""The Highborne's buildings made finer: those of the Nightborne map keep their design, bones, sequences and lights, and get

  * round frames (pnmesh.py): towers, domes, rims, scrolls. What only shows while the building rises stays as it is
  * the new wall picture (hb_walls.py) in the place of the old one of 256 x 128 pixels, dressed stone on big plain floors
  * cut crystals with light in them for the old bottle-shaped ones, cypresses with foliage for the green cones
  * a real flight of steps with a carpet for the altar's ramp, arcane water in the font and around the altar

build(models) makes all of them and the pictures they share."""
import math
import random
import struct

import forge as F
import kitbash as KB
import pnmesh as PN

IMP = 'war3mapImported\\Highborne\\'
WALLS, ASHLAR, FIT = IMP + 'Walls.blp', IMP + 'Ashlar.blp', IMP + 'Fittings.blp'
CORE, RIM = IMP + 'ConstructCore.blp', IMP + 'ConstructRim.blp'     # hb_construct.py draws these

add, sub, dist = PN.add, PN.sub, lambda a, b: PN.length(PN.sub(a, b))

# most: pieces per edge (0: as it was); by old geoset, else MOST
MOST = 4
RULES = {
    'hall': dict(most={18: 0, 21: 0, 11: 3, 25: 3, 19: 0}, doors={6: 40, 11: 26, 25: 26}, trees=(7,), unused='Third'),
    'font': dict(most={5: 5}),
    'altar': dict(most={10: 0, 16: 3, 14: 5, 15: 4}, trees=(13,), water=(9,), carpet=2),
    'barracks': dict(floor=(1,), most={8: 2, 10: 3}),
    'forge': dict(most={0: 0, 8: 3}),
    'conclave': dict(most={6: 0, 10: 0, 5: 2, 1: 3}),
    'garden': dict(most={2: 3, 7: 2, 4: 0, 9: 0, 10: 0, 11: 2, 5: 0}, runner={20: 2}),
    'champions': dict(floor=(2,), solid={6: 24}),
    'tower': dict(unused=('Second', 'Fourth')),
    'shop': dict(most={2: 2}),
}


# --------------------------------------------------------------------------- what shows when
def seen(b):
    """{old geoset: names of the sequences that show it}"""
    keys, o, a = {}, 0, b.ch.get(b'GEOA', b'')
    while o < len(a):
        n = struct.unpack_from('<I', a, o)[0]
        g, r = struct.unpack_from('<i', a, o + 24)[0], o + 28
        while r < o + n:
            tag = a[r:r + 4]
            c, it = struct.unpack_from('<II', a, r + 4)
            w = {b'KGAO': 1, b'KGAC': 3}[tag] * (3 if it > 1 else 1)
            if tag == b'KGAO':
                keys[g] = [struct.unpack_from('<if', a, r + 16 + i * (4 + 4 * w)) for i in range(c)]
            r += 16 + c * (4 + 4 * w)
        o += n
    out = {}
    for g in range(len(b.m.geos)):
        k = keys.get(g)
        out[g] = [n for n, s, e in b.m.seqs if not k or max([v for f, v in k if s <= f <= e] or [1.0]) > .05]
    return out


def layers(b):
    """per material its layers: [(filter, texture number)]"""
    out = []
    for m in b.mats:
        r, q = 20, []
        for _ in range(struct.unpack_from('<I', m, 16)[0]):
            z, f, _, t = struct.unpack_from('<IIII', m, r)
            q.append((f, t))
            r += z
        out.append(q)
    return out


# --------------------------------------------------------------------------- the picture of the fittings: 512 x 512
def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


def _facets():
    """a crystal's six sides, each a stripe 2 units wide and 24 high, foot below: 0-5 pale, 6-11 violet. Unlike the
    Construct's (hb_construct.shard_art) the sides differ strongly: from afar only that shows a cut stone"""
    from hb_construct import CRYSTAL, PALE
    Image, ImageChops, _, ImageFilter = _pil()
    sh = F.Sheet(0, 0, 26, 24, 14, (40, 10, 80))
    rnd = random.Random(5)
    lines = []
    for k in range(12):
        x = 2.0 * k + (.5 if k < 6 else 1.5)
        pale = k < 6
        ramp = PALE if pale else CRYSTAL
        lum = ((205, 150, 96, 128, 176, 232) if pale else (196, 128, 62, 88, 146, 226))[k % 6]
        m = sh.mask([(x, -.5), (x + 2, -.5), (x + 2, 24.5), (x, 24.5)])
        sh.put(m, F.relief(m, 3, ramp, 0, lum, 9, 300 + k))
        for _ in range(4):                                      # planes inside the stone
            y, d = rnd.uniform(1, 21), rnd.uniform(-3.2, 3.2)
            q = [(x, y), (x + 2, y + d), (x + 2, y + d + rnd.uniform(1.0, 3.6)), (x, y + rnd.uniform(.4, 2.8))]
            up = rnd.random() < .55
            sh.put(ImageChops.multiply(m, sh.mask(q)).point([int(i * rnd.uniform(.22, .42)) for i in range(256)]), (ramp[-2] if up else ramp[1])[1])
        lines += [([(x, -.5), (x, 24.5)], .16), ([(x + 2, -.5), (x + 2, 24.5)], .16)]
    m = sh.strokes(lines)
    sh.put(m.filter(ImageFilter.GaussianBlur(2.2)).point([int(i * .55) for i in range(256)]), (230, 190, 255))
    sh.put(m.point([int(i * .85) for i in range(256)]), (252, 240, 255))
    w, h = sh.size
    grad = Image.new('L', (1, h))                               # the foot is dark, the point glows
    grad.putdata([int(255 * max(0.0, (y / float(h) - .45) / .55) ** 1.3 * .72) for y in range(h)])
    sh.rgb.paste(Image.new('RGB', sh.size, (46, 8, 104)), (0, 0), grad.resize(sh.size))
    grad.putdata([int(255 * max(0.0, 1 - y / float(h) / .42) ** 1.6 * .50) for y in range(h)])
    sh.rgb.paste(Image.new('RGB', sh.size, (246, 224, 255)), (0, 0), grad.resize(sh.size))
    return sh.image()


def _leaves(n, size, seed, tile=True):
    """foliage that points upwards: sprays laid over each other from above, repeating in both directions"""
    Image, _, ImageDraw, _ = _pil()
    k = 3
    W, H = size[0] * k, size[1] * k
    im = Image.new('RGB', (W, H), (3, 14, 14))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    items = []
    for _ in range(n):
        x, y, a, L = rnd.uniform(0, W), rnd.uniform(0, H), rnd.gauss(0, 15), rnd.uniform(26, 44) * k
        tone, teal = rnd.random(), rnd.random()
        for ox in (-W, 0, W):
            for oy in (-H, 0, H):
                if -L < x + ox < W + L and -L < y + oy < H + 2 * L:
                    items.append((y + oy, x + ox, a, L, tone, teal))
    from hb_energy import tile_noise
    clump = tile_noise(64, 64, 7, 2, seed + 1)
    for y, x, a, L, tone, teal in sorted(items):                # y runs down: the upper ones first
        c = clump[int(y / H * 64) % 64][int(x / W * 64) % 64]
        _spray(d, x, y, a, L, tone * .5 + 1.5 * (c - .32), teal, k)
    return im.resize(size, Image.LANCZOS)


def _spray(d, x, y, a, L, tone, teal, k, back=True):
    """one spray: its foot at (x, y), leaflets on both sides, the tip light"""
    ux, uy = math.sin(math.radians(a)), -math.cos(math.radians(a))
    vx, vy = -uy, ux
    at = lambda s, t: (x + ux * s + vx * t, y + uy * s + vy * t)
    g = lambda v: (max(0, int(4 + (48 + 40 * teal) * v)), max(0, int(16 + 138 * v)), max(0, int(18 + (64 + 66 * teal) * v)))
    if back:
        d.polygon([at(0, -.07 * L), at(.35 * L, -.24 * L), at(L * 1.03, 0), at(.35 * L, .24 * L), at(0, .07 * L)], fill=(2, 12, 13))
    n = 6
    for i in range(n):
        s = L * (.10 + .74 * i / n)
        w = L * .27 * (1 - .62 * i / n)
        for sg in (1, -1):
            v = (.24 + .50 * i / n) * (.62 + .55 * tone) * (1.12 if sg > 0 else .82)
            q = [at(s, 0), at(s + .10 * L, sg * w * .72), at(s + .27 * L, sg * w), at(s + .19 * L, sg * w * .20)]
            d.polygon(q, fill=g(v))
            d.line([at(s + .02 * L, 0), at(s + .25 * L, sg * w * .92)], fill=g(min(1.0, v * 1.45)), width=max(1, k - 1))
    v = (.62 + .45 * tone)
    d.polygon([at(.62 * L, -.05 * L), at(L, 0), at(.62 * L, .05 * L)], fill=g(min(1.15, v)))


def _branch(seed):
    """a loose spray on clear ground, 64 x 256 (RGBA)"""
    Image, ImageChops, ImageDraw, _ = _pil()
    k = 3
    im = Image.new('RGB', (64 * k, 256 * k), (6, 34, 32))
    al = Image.new('L', im.size, 0)
    rnd = random.Random(seed)
    for pic in (im, al):
        r = random.Random(seed)
        d = ImageDraw.Draw(pic)
        items = [(250 * k, 32 * k, 0, 150 * k, .4, .5)]
        for i in range(13):
            f = i / 13.0
            sg = 1 if i % 2 else -1
            items.append(((236 - 172 * f) * k, (32 + sg * 3) * k, sg * r.uniform(17, 34) * (1 - .5 * f), (74 - 24 * f) * k, r.random(), r.random()))
        items.append((74 * k, 32 * k, r.uniform(-4, 4), 66 * k, .9, .6))
        for y, x, a, L, tone, teal in items:
            if pic is im:
                _spray(d, x, y, a, L, tone, teal, k, False)
            else:                                               # the same outline in white
                class _W(object):
                    polygon = staticmethod(lambda q, fill=None, d=d: d.polygon(q, fill=255))
                    line = staticmethod(lambda q, fill=None, width=1, d=d: d.line(q, fill=255, width=width))
                _spray(_W, x, y, a, L, tone, teal, k, False)
    out = im.resize((64, 256), Image.LANCZOS).convert('RGBA')
    out.putalpha(al.resize((64, 256), Image.LANCZOS).point([0 if i < 70 else min(255, (i - 70) * 3) for i in range(256)]))
    return out


def _carpet():
    """a runner in team colour, 128 x 256: gold borders with a scroll, a woven pattern; repeats along its length"""
    import hb_walls as HW
    from hb_warden import _scroll
    _, ImageChops, _, _ = _pil()
    sh = F.Sheet(0, 0, 16, 32, 16, (20, 16, 24))
    full = sh.mask([(-1, -1), (17, -1), (17, 33), (-1, 33)])
    sh.put(full, F.relief(full, 3, [(0, (0, 0, 0)), (120, (74, 74, 82)), (255, (230, 230, 240))], 0, 112, 26, 11))
    q = []
    for k in range(-1, 5):                                      # moons and tendrils, one every 8 units
        y = 8.0 * k + 4
        q += _scroll([(8, y - 3.6), (8.2, y - 2.2), (9.4, y - 1.0)], .95, 1.3, .30, 1) + _scroll([(8, y - 3.6), (7.8, y - 2.2), (6.6, y - 1.0)], .95, 1.3, .30, -1)
        q.append(([(8, y - 3.8), (8, y + 1.2)], F.taper(.34, .1, .05)))
    m = sh.strokes(q)
    moons = sh.mask(*[F.moon(8, 8.0 * k + 6.6, 1.15, 90, 1.15, 90, 24) for k in range(-1, 5)])
    sh.put(ImageChops.lighter(m, moons), (244, 224, 176))
    sh.clear(full, .16)
    sh.solid(ImageChops.lighter(m, moons).point([int(i * .72) for i in range(256)]))
    for x0, x1 in ((0, 2.6), (13.4, 16)):                       # borders
        e = sh.mask([(x0, -1), (x1, -1), (x1, 33), (x0, 33)])
        sh.metal(e, HW.GOLD, .3, .8, 132, 14, False, 12)
        c = (x0 + x1) / 2
        wave = [(c + .62 * math.sin(2 * math.pi * y / 4.0), y) for y in [-1 + .25 * i for i in range(137)]]
        sh.etch(sh.strokes([(wave, .30)]), .7)
        sh.put(sh.strokes([([(x, -1), (x, 33)], .22) for x in (x0 + .16, x1 - .16)]), (255, 240, 200))
        sh.etch(sh.strokes([([(x, -1), (x, 33)], .16) for x in (x0 + .46, x1 - .46)]), .6)
    return sh.image()


def _medal():
    """a round inlay for a floor, 256 x 256: moon and star in a ring of old elven signs, on pale stone"""
    import hb_walls as HW
    from hb_construct import GLYPHS
    _, ImageChops, _, _ = _pil()
    sh = F.Sheet(-16, -16, 16, 16, 16, (90, 78, 100))
    full = sh.mask([(-17, -17), (17, -17), (17, 17), (-17, 17)])
    HW.solid(sh, full, HW.STONE, 118, .6, 0, .9, 21)
    ring = lambda a, b: sh.mask([(b * math.cos(2 * math.pi * i / 90), b * math.sin(2 * math.pi * i / 90)) for i in range(90)], hole=[[(a * math.cos(2 * math.pi * i / 90), a * math.sin(2 * math.pi * i / 90)) for i in range(90)]])
    disc = ring(0.01, 15.2)
    sh.shadow(disc, 1.0, .6)
    HW.solid(sh, disc, HW.LIGHT, 156, .8, .8, .7, 22)
    dark = ring(9.0, 13.0)
    HW.solid(sh, dark, HW.STONE, 62, .5, -.5, .6, 23)
    q = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        ca, sa = math.cos(a), math.sin(a)
        for l in GLYPHS[k % len(GLYPHS)]:
            q.append(([(ca * (11.0 + 1.15 * y) + sa * .95 * x, sa * (11.0 + 1.15 * y) - ca * .95 * x) for x, y in l], .34))
    g = sh.strokes(q)
    sh.put(g, F.relief(g, 3, HW.GOLD, .8, 176, 10, 24))
    for r0, r1 in ((13.0, 13.7), (8.4, 9.0), (14.8, 15.4)):
        sh.metal(ring(r0, r1), HW.GOLD, .3, 1.0, 158, 8, True, 25)
    ray = []
    for k in range(16):                                         # a star of inlaid rays inside
        a, w = 2 * math.pi * k / 16, .16 if k % 2 else .22
        r = 6.2 if k % 2 else 8.0
        ray.append([(1.2 * math.cos(a - w * 1.6), 1.2 * math.sin(a - w * 1.6)), (r * math.cos(a), r * math.sin(a)), (1.2 * math.cos(a + w * 1.6), 1.2 * math.sin(a + w * 1.6))])
    m = sh.mask(*ray)
    HW.solid(sh, m, [(0, (10, 12, 40)), (90, (38, 52, 120)), (160, (92, 122, 196)), (255, (214, 232, 255))], 104, .3, .8, .5, 26)
    sh.metal(sh.mask(F.moon(0, -.2, 4.4, 90, 1.12, 96, 44)), HW.IVORY, .4, 1.0, 172, 8, True, 27)
    return sh.image()


S = 512.0
_fit = None


def fittings():
    """the picture and, per piece, the way from its own places to the picture's: gem, leaf, branch 0/1, carpet, medal"""
    global _fit
    if _fit is None:
        Image = _pil()[0]
        im = Image.new('RGBA', (512, 512), (20, 40, 40, 255))
        im.paste(_facets().convert('RGBA').resize((256, 236), Image.LANCZOS), (0, 0))
        im.paste(_leaves(760, (256, 256), 4).convert('RGBA'), (256, 0))
        im.paste(_branch(5), (0, 256))
        im.paste(_branch(9), (64, 256))
        im.paste(_carpet().resize((128, 256), Image.LANCZOS), (128, 256))
        im.paste(_medal().resize((256, 256), Image.LANCZOS), (256, 256))
        box = {'gem': (0, 0, 256, 236), 'leaf': (256, 0, 512, 256), 'branch0': (0, 256, 64, 512), 'branch1': (64, 256, 128, 512), 'carpet': (128, 256, 256, 512), 'medal': (256, 256, 512, 512)}
        _fit = im, box
    return _fit


def place(kind, u, v, edge=.6):
    """(u, v) 0..1 of a piece -> place in the fittings' picture, a little inside its edge"""
    x0, y0, x1, y1 = fittings()[1][kind]
    return (x0 + edge + (x1 - x0 - 2 * edge) * u) / S, (y0 + edge + (y1 - y0 - 2 * edge) * v) / S


# --------------------------------------------------------------------------- crystals
CUT = ((.10, .60), (.28, 1.0), (.45, .96), (.68, .74), (.88, .34))


def gems(base, tip, r, W, violet=True, splinters=0, seed=1, ref=(1, 0, 0), cut=CUT):
    """a cut crystal, with smaller ones that grow out of its foot; cut: (place along it, share of r)"""
    from hb_construct import _out, gem
    out = [_out(gem(base, tip, r, W, violet, 1.0, ref, cut, seed, True))]
    d = KB.unit(sub(tip, base))
    a = KB.unit(KB.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)))
    c = KB.cross(d, a)
    L = dist(base, tip)
    rnd = random.Random(seed)
    for k in range(splinters):
        w = 2 * math.pi * (k + rnd.uniform(-.2, .2)) / splinters + .4
        o = add(tuple(x * math.cos(w) for x in a), c, math.sin(w))
        s = add(add(base, d, L * rnd.uniform(.10, .20)), o, r * .52)
        t = KB.unit(add(o, d, rnd.uniform(.75, 1.25)))
        out.append(_out(gem(s, add(s, t, L * rnd.uniform(.30, .44)), r * rnd.uniform(.26, .36), W, not violet if k % 3 == 0 else violet, 1.0, o, ((.12, .8), (.4, 1.0), (.74, .66)), seed + 7 * k, True)))
    g = KB.join(*out)
    g.UV = [place('gem', *uv) for uv in g.UV]
    return g


def crystal_from(g, seed, splinters=0, violet=True):
    """the cut crystal in the place of an old one, with its outline"""
    P = list({tuple(round(c, 3) for c in p) for p in g.P})
    a, b_ = max(((p, q) for i, p in enumerate(P) for q in P[:i]), key=lambda e: dist(*e))
    tip, base = (a, b_) if a[2] >= b_[2] else (b_, a)

    def rings(base):
        """the points in rings along the axis: [(place, mean radius, points)]"""
        d, L = KB.unit(sub(tip, base)), dist(base, tip)
        way = sorted((KB.dot(sub(p, base), d) / L, p) for p in P)
        rows = [[way[0]]]
        for e in way[1:]:
            if e[0] - rows[-1][-1][0] < .055:
                rows[-1].append(e)
            else:
                rows.append([e])
        out = []
        for q in rows:
            t = sum(e[0] for e in q) / len(q)
            c = add(base, d, L * t)
            out.append((t, max(PN.length(sub(sub(e[1], c), tuple(x * KB.dot(sub(e[1], c), d) for x in d))) for e in q), [e[1] for e in q]))
        return out
    low = min(P, key=lambda p: p[2])[2]
    foot = [p for p in P if p[2] < low + .16 * (tip[2] - low)]
    opened = len(foot) >= 4                                     # an open foot: the stone goes on into its setting
    if opened:
        base = tuple(sum(p[k] for p in foot) / len(foot) for k in range(3))
    rows = rings(base)
    d, L = KB.unit(sub(tip, base)), dist(base, tip)
    line = [(t, r) for t, r, q in rows if len(q) > 2 and .02 < t < .96]
    if opened:
        r0 = max(r for t, r, q in rows if t < .16)
        base = add(base, d, -.10 * L)
        line = [(.12, r0)] + [((t + .10) / 1.10, r) for t, r in line if t > .16]
    if len(line) < 2 or len(g.T) == 24:                         # a rough stone without rings
        R = max(r for _, r, _ in rows)
        return gems(base, tip, R, g.W[0], violet, splinters, seed)
    R = max(r for _, r in line)
    cut = [(t, r / R) for t, r in line]
    while len(cut) < 4:                                         # more planes where the old one had long straight sides
        q = [(0.0, 0.0)] + cut + [(1.0, 0.0)]
        k = max(range(len(q) - 1), key=lambda i: q[i + 1][0] - q[i][0])
        (t0, r0), (t1, r1) = q[k], q[k + 1]
        cut.append(((t0 + t1) / 2, min(1.0, (r0 + r1) / 2 * 1.12)))
        cut.sort()
    if len(cut) > 6:
        cut = cut[::2]
    return gems(base, tip, R * 1.04, g.W[0], violet, splinters, seed, cut=cut)


# --------------------------------------------------------------------------- trees
def cypress(g, seed):
    """a slender cypress in the place of an old green cone (which stands at the lowest point of g)"""
    z0, z1 = min(p[2] for p in g.P), max(p[2] for p in g.P)
    foot = [p for p in g.P if p[2] < z0 + .02 * (z1 - z0)]
    x0, y0 = sum(p[0] for p in foot) / len(foot), sum(p[1] for p in foot) / len(foot)
    top = max(g.P, key=lambda p: p[2])
    mid = [p for p in g.P if z0 + .15 * (z1 - z0) < p[2] < z0 + .45 * (z1 - z0)]
    cx, cy = (min(p[0] for p in mid) + max(p[0] for p in mid)) / 2, (min(p[1] for p in mid) + max(p[1] for p in mid)) / 2
    R = max(math.hypot(p[0] - cx, p[1] - cy) for p in mid) * .98
    W, H = g.W[0], z1 - z0
    low = z0 + max(.10 * H, 0)
    rnd = random.Random(seed)
    axis = lambda t: (cx + (top[0] - cx) * t ** 2, cy + (top[1] - cy) * t ** 2, low + (z1 - low) * t)
    phase = [rnd.uniform(0, 6.28) for _ in range(4)]

    def radius(t, a):
        k = (min(1.0, t / .20) ** .55) * (1 - max(0.0, (t - .20) / .80) ** 1.35) ** .92
        return R * (.10 * (1 - t) + .92 * k) * (1 + .055 * math.sin(3 * a + phase[0] + 9 * t) + .05 * math.sin(5 * a + phase[1] - 13 * t) + .035 * math.sin(2 * a + 21 * t + phase[2]))
    out = E = []
    P, N, UV, T = [], [], [], []
    around, up = 2, max(2, int(round(H / 128.0)))
    cols, rows = 6, 3
    for i in range(around):                                     # the picture lies on it several times
        for j in range(up):
            n = len(P)
            for r in range(rows + 1):
                for c in range(cols + 1):
                    a = 2 * math.pi * (i + c / float(cols)) / around
                    t = (j + r / float(rows)) / up
                    q, rr = axis(t), radius(t, a)
                    P.append((q[0] + rr * math.cos(a), q[1] + rr * math.sin(a), q[2]))
                    slope = (radius(min(1, t + .02), a) - radius(max(0, t - .02), a)) / (.04 * (z1 - low))
                    N.append(KB.unit((math.cos(a), math.sin(a), max(-.6, min(1.5, -slope)) + .12)))
                    UV.append(place('leaf', c / float(cols), 1 - r / float(rows)))
            for r in range(rows):
                for c in range(cols):
                    q = n + r * (cols + 1) + c
                    T += [(q, q + 1, q + cols + 2), (q, q + cols + 2, q + cols + 1)]
    body = KB.Geo()
    body.P, body.N, body.UV, body.W, body.T, body.mat, body.lod = P, N, UV, [W] * len(P), T, 0, 0
    # the trunk: the dark foot of a branch around a thin post
    post = F.loft([[(x0 + (cx - x0) * s + R * .13 * math.cos(math.pi * c / 3), y0 + (cy - y0) * s + R * .13 * math.sin(math.pi * c / 3), z0 + (low + .05 * H - z0) * s) for c in range(7)] for s in (0, 1)],
                  [[place('leaf', .5 + .002 * c, .5 + .01 * s) for c in range(7)] for s in (0, 1)], W)
    # loose sprays along the outline
    P, N, UV, T = [], [], [], []
    count = int(26 + H / 16.0)
    for k in range(count):
        t = ((k + .5) / count) ** .9 * .95
        a = 2.399963 * k + rnd.uniform(-.3, .3)
        q, rr = axis(t), radius(t, a)
        o = (math.cos(a), math.sin(a), 0.0)
        s = (-o[1], o[0], 0.0)
        size = R * rnd.uniform(.62, .92) * (1 - .45 * t)
        lean = KB.unit(add((0, 0, 1), o, rnd.uniform(.16, .40)))
        p = add(add(q, o, rr * .86), lean, -size * .25)
        n = len(P)
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            P.append(add(add(p, s, (u - .5) * size * .74), lean, v * size * 1.9))
            N.append(KB.unit(add(o, (0, 0, 1), .35)))
            UV.append(place('branch%d' % (k % 2), u, 1 - v, 1.0))
        T += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    cards = KB.Geo()
    cards.P, cards.N, cards.UV, cards.W, cards.T, cards.mat, cards.lod = P, N, UV, [W] * len(P), T, 0, 0
    return KB.join(body, post), cards


# --------------------------------------------------------------------------- floors, steps, water
def dressed(g, size=128.0):
    """g with the repeating stone picture on it, upright walls and floors at the same scale"""
    out = g.copy()
    out.P, out.N, out.UV, out.W, out.T = [], [], [], [], []
    new = {}
    for t in g.T:
        q = [g.P[i] for i in t]
        n = KB.unit(KB.cross(sub(q[1], q[0]), sub(q[2], q[0])))
        if abs(n[2]) > .7:
            uv = lambda p: (p[0] / size, -p[1] / size)
            key = 'floor'
        else:
            h = KB.unit((-n[1], n[0], 0.0))
            uv = lambda p: (KB.dot(p, h) / size, -p[2] / size)
            key = tuple(round(c * 8) for c in h)
        ids = []
        for i in t:
            k = (tuple(round(c * 50) for c in g.P[i]), key, tuple(round(c * 20) for c in g.N[i]))
            if k not in new:
                new[k] = len(out.P)
                out.P.append(g.P[i])
                out.N.append(g.N[i])
                out.UV.append(uv(g.P[i]))
                out.W.append(g.W[i])
            ids.append(new[k])
        out.T.append(tuple(ids))
    return out


def box(corners, uv, W):
    """a block: corners of its foot and head [(4 points), (4 points)], counter-clockwise seen from above; uv(face, x, y)"""
    lo, hi = corners
    out = []
    faces = [(hi[0], hi[1], hi[2], hi[3])] + [(lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]) for i in range(4)]
    for k, q in enumerate(faces):
        n = KB.unit(KB.cross(sub(q[1], q[0]), sub(q[3], q[0])))
        g = KB.Geo()
        g.P, g.N, g.UV, g.W, g.T, g.mat, g.lod = list(q), [n] * 4, [uv(k, x, y) for x, y in ((0, 1), (1, 1), (1, 0), (0, 0))], [W] * 4, [(0, 1, 2), (0, 2, 3)], 0, 0
        out.append(g)
    return KB.join(*out)


wall = lambda x, y: (x / 256.0, y / 128.0)                      # a place in the wall picture, in pixels of the old one


def steps(A, B, C, D, n, W, runner=.62):
    """a flight of n steps from the edge A-B below to D-C above (A under D) with a runner down its middle:
    (stone in the wall picture, carpet in the fittings' picture)"""
    mix = PN.mix
    stone, cloth = [], []
    down = KB.unit(sub(mix(A, B, .5), mix(D, C, .5))[:2] + (0.0,))
    side = KB.unit(sub(B, A))
    z0, z1 = min(A[2], B[2]), max(C[2], D[2])
    foot, head = (A, B), (D, C)
    at = lambda s, t: mix(mix(foot[0], foot[1], s), mix(head[0], head[1], s), t)      # s across, t upwards along the slope
    v = 0.0
    line = []                                                   # the runner's way: (t, z, length so far)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / n
        a, c, d, e = at(0, i / float(n)), at(1, i / float(n)), at(1, (i + 1.35) / n if i < n - 1 else 1.0), at(0, (i + 1.35) / n if i < n - 1 else 1.0)
        nose = 1.0
        a, c = add(a, down, nose), add(c, down, nose)
        lo = [(p[0], p[1], z - (z1 - z0) / n - 3) for p in (a, c, d, e)]
        hi = [(p[0], p[1], z) for p in (a, c, d, e)]
        tone = 128 + 29 * .5
        stone.append(box((lo, hi), lambda k, x, y, i=i: wall(130 + 26 * x, 69 + 12.4 * y) if k == 0 else wall(130 + 26 * x, 84.5 + 12 * y), W))
        line += [(i / float(n), z - (z1 - z0) / n, nose), (i / float(n), z, nose)]
    line.append((1.0, z1, 0.0))
    s0, s1 = .5 - runner / 2, .5 + runner / 2
    P, N, UV, T = [], [], [], []
    v = 0.0
    lift = .55
    for (t0, h0, n0), (t1, h1, n1) in zip(line, line[1:]):
        q = []
        for s, t, h, o in ((s0, t0, h0, n0), (s1, t0, h0, n0), (s1, t1, h1, n1), (s0, t1, h1, n1)):
            p = add(at(s, t), down, o + lift)
            q.append((p[0], p[1], h + lift))
        L = dist(q[0], q[3])
        if L < .2:
            continue
        nn = KB.unit(KB.cross(sub(q[1], q[0]), sub(q[3], q[0])))
        if nn[2] < 0 or KB.dot(nn, down) < -.3:
            nn = tuple(-c for c in nn)
        m = len(P)
        w = L / (dist(q[0], q[1]) * 2.0)
        P += q
        N += [nn] * 4
        v0 = v % 1.0
        if v0 + w > 1:
            v0 = 0.0
        UV += [place('carpet', 0, 1 - v0), place('carpet', 1, 1 - v0), place('carpet', 1, 1 - v0 - w), place('carpet', 0, 1 - v0 - w)]
        v = v0 + w
        T += [(m, m + 1, m + 2), (m, m + 2, m + 3)]
    g = KB.Geo()
    g.P, g.N, g.UV, g.W, g.T, g.mat, g.lod = P, N, UV, [W] * len(P), T, 0, 0
    return KB.join(*stone), g


def runner(old, stairs):
    """a carpet on round steps: the part of the steps' own surface between the old carpet's edges, a little higher"""
    ring = max(KB.pieces(stairs), key=len)
    P = [stairs.P[i] for k in ring for i in stairs.T[k]]
    c = tuple((min(p[k] for p in P) + max(p[k] for p in P)) / 2 for k in range(2))
    way = lambda p: math.atan2(p[1] - c[1], p[0] - c[0])
    m = way(tuple(sum(p[k] for p in old.P) / len(old.P) for k in range(2)))
    turn = lambda p: (way(p) - m + math.pi) % (2 * math.pi) - math.pi
    rad = lambda p: math.hypot(p[0] - c[0], p[1] - c[1])
    a0, a1 = min(turn(p) for p in old.P), max(turn(p) for p in old.P)
    r0, r1 = min(rad(p) for p in old.P), max(rad(p) for p in old.P)
    z0, z1 = min(p[2] for p in old.P), max(p[2] for p in old.P)
    wide = (a1 - a0) * (r0 + r1) / 2
    out = KB.Geo()
    out.__dict__.update(stairs.__dict__)
    out.P, out.N, out.UV, out.W, out.T = [], [], [], [], []

    def cut(poly, f):
        """the part of a polygon where f(point) >= 0"""
        got = []
        for (p, n), (q, k) in zip(poly, poly[1:] + poly[:1]):
            a, b = f(p), f(q)
            if a >= 0:
                got.append((p, n))
            if (a >= 0) != (b >= 0):
                s = a / (a - b)
                got.append((PN.mix(p, q, s), KB.unit(PN.mix(n, k, s))))
        return got
    for t in stairs.T:
        poly = [(stairs.P[i], stairs.N[i]) for i in t]
        q = tuple(sum(p[k] for p, _ in poly) / 3 for k in range(3))
        n = KB.unit(KB.cross(sub(poly[1][0], poly[0][0]), sub(poly[2][0], poly[0][0])))
        o = KB.unit((q[0] - c[0], q[1] - c[1], 0.0))
        if abs(turn(q)) > max(-a0, a1) + .5 or not r0 - 5 < rad(q) < r1 + 14 or not z0 - 3 < q[2] < z1 + 2 or KB.dot(n, o) + n[2] < .5:
            continue
        for f in (lambda p: turn(p) - a0, lambda p: a1 - turn(p)):
            poly = cut(poly, f) if len(poly) > 2 else []
        if len(poly) < 3:
            continue
        k = len(out.P)
        for p, no in poly:
            u = (turn(p) - a0) / (a1 - a0)
            v = ((rad(p) - r0 + 6) + (z1 - p[2])) / (2 * wide)
            out.P.append(add(add(p, o, .6), (0, 0, 1), .6))
            out.N.append(no)
            out.UV.append(place('carpet', min(1.0, max(0.0, u)), min(1.0, max(0.0, v))))
            out.W.append(stairs.W[t[0]])
        out.T += [(k, k + i, k + i + 1) for i in range(1, len(poly) - 1)]
    return out


def disc(c, r, W, uv, n=36, z=None):
    g = KB.Geo()
    g.P = [c] + [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2]) for i in range(n)]
    g.N, g.UV, g.W = [(0.0, 0.0, 1.0)] * (n + 1), [uv(p[0] - c[0], p[1] - c[1]) for p in g.P], [W] * (n + 1)
    g.T, g.mat, g.lod = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], 0, 0
    return g


# --------------------------------------------------------------------------- one building
class Shared(object):
    """the materials of the new parts in one model"""

    def __init__(self, b):
        self.b = b
        self.made = {}

    def get(self, name):
        if name not in self.made:
            b = self.b
            fit = lambda: b.texture(FIT)
            core = lambda: b.texture(CORE, 0, 3)
            self.made[name] = {
                'gem': lambda: b.material((0, 0x1, fit()), (3, 0x1, core(), b.flow(0, -1, 7000), .16), (3, 0x3, b.texture(RIM), -1, .5)),
                'leaf': lambda: b.material((0, 0x0, fit())),
                'branch': lambda: b.material((1, 0x10, fit())),
                'floor': lambda: b.material((0, 0x0, b.texture(ASHLAR, 0, 3))),
                'stone': lambda: b.material((0, 0x0, b.texture(WALLS, 0, 3))),
                'cloth': lambda: b.material((0, 0x0, b.texture('', 1)), (2, 0x0, fit())),
                'fit': lambda: b.material((0, 0x0, fit())),
                'water': lambda: b.material((0, 0x1, core(), b.flow(1, .5, 16000)), (3, 0x1, core(), b.flow(-1, 1, 11000), .55)),
            }[name]()
        return self.made[name]


def rebuild(key, data):
    """(the finer model, {old geoset: triangles})"""
    b = KB.Base(data)
    rule = RULES.get(key, {})
    show, lay = seen(b), layers(b)
    name = lambda t: b.m.tex[t][1].lower().rsplit('\\', 1)[-1]
    kinds = {i: name(i) for i in range(len(b.m.tex))}
    mine = Shared(b)
    for i, (r, p) in enumerate(b.tex):
        if kinds[i] in ('mainbuildingtexture.blp', 'dalaranguardtower.blp'):
            b.tex[i] = (r, WALLS)
            b.wrap[i] = 3
    drop = rule.get('unused', ())
    drop = (drop,) if isinstance(drop, str) else drop
    count = {}
    moved, done = {}, {}                                        # geoset -> pairs for what lies on it, the new one

    def put(g, mat, gi):
        if len(g.T):
            b.add(g, mat, gi)
            count[gi] = count.get(gi, 0) + len(g.T)

    later = []
    for gi, g in enumerate(b.m.geos):
        L = [(f, kinds[t], b.m.tex[t][0]) for f, t in lay[g.mat]]
        first = L[0]
        if first[2] == 2:                                       # the portrait's background, the towers' glow
            put(g, g.mat, gi)
            continue
        if not show[gi] or (drop and all(any(d in n for d in drop) for n in show[gi])):
            continue
        rising = all(n.startswith('Birth') for n in show[gi])
        if first[1] == 'ice3b.blp' or (first[0] == 3 and first[1] == 'dalaranbuildings.blp') or (key == 'font' and gi == 2):
            for k, ts in enumerate(KB.pieces(g)):
                one = KB.tidy(_only(g, ts))
                put(crystal_from(one, 10 * gi + k, {'font': 6, 'forge': 3, 'conclave': 2, 'champions': 5}.get(key, 3 if len(KB.pieces(g)) < 5 else 0)), mine.get('gem'), gi)
            continue
        if (first[0] == 3 and first[1] == 'dalaranguardtower.blp') or (key == 'font' and gi in (3, 4)):
            continue                                            # the old crystals' shells of light
        if gi in rule.get('solid', ()):                         # champions: shells of light without a crystal, a drum of light
            for k, ts in enumerate(KB.pieces(g)):
                one = KB.tidy(_only(g, ts))
                if len(ts) == rule['solid'][gi]:
                    put(PN.refine(one, most=MOST), mine.get('stone'), gi)
                else:
                    put(crystal_from(one, 10 * gi + k, 5), mine.get('gem'), gi)
            continue
        if gi in rule.get('trees', ()):
            for k, ts in enumerate(KB.pieces(g)):
                body, cards = cypress(KB.tidy(_only(g, ts)), 50 + 10 * gi + k)
                put(body, mine.get('leaf'), gi)
                put(cards, mine.get('branch'), gi)
            continue
        if gi in rule.get('water', ()):
            w = g.copy()
            w.UV = [(p[0] / 150.0, p[1] / 150.0) for p in g.P]
            put(w, mine.get('water'), gi)
            continue
        if gi in rule.get('floor', ()):
            put(dressed(g), mine.get('floor'), gi)
            continue
        if rule.get('carpet') == gi:
            P = g.P
            lo = sorted(P, key=lambda p: p[2])
            foot, head = sorted({p for p in lo if p[2] < 10}), sorted({p for p in lo if p[2] >= 10})
            A, B = foot[0], foot[-1]
            D, C = head[0], head[-1]
            s, c = steps(A, B, C, D, 6, g.W[0])
            put(s, mine.get('stone'), gi)
            put(c, mine.get('cloth'), gi)
            continue
        if gi in rule.get('runner', {}):
            later.append(gi)
            continue
        most = rule.get('most', {}).get(gi, MOST)
        if rising or most == 0 or len(g.T) < 12:
            put(g, g.mat, gi)
            continue
        moved[gi] = []
        if gi in rule.get('doors', {}):
            parts = [KB.tidy(_only(g, ts)) for ts in KB.pieces(g)]
            isdoor = [len(q.T) == rule['doors'][gi] or rule['doors'][gi] == 40 for q in parts]
            for q, d in zip(parts, isdoor):
                if d:
                    q.door = True
                    later.append((gi, q))
                else:
                    put(PN.refine(q, most=most), g.mat, gi)
            continue
        done[gi] = PN.refine(g, most=most, pairs=moved[gi])
        put(done[gi], g.mat, gi)
    for e in later:
        if isinstance(e, tuple):                                # a door: it moves out with the wall it stands on
            gi, q = e
            m = [s for s in PN.shifts(q.P, [x for i in (2, 9, 24) for x in moved.get(i, ())], 9.0) if s]
            m = max(m, key=PN.length) if m else (0, 0, 0)
            r = PN.refine(q, most=MOST)
            r.P = [add(p, (m[0], m[1], 0.0), 1.0) for p in r.P]
            put(r, b.m.geos[gi].mat, gi)
        else:                                                   # a carpet on round steps
            put(runner(b.m.geos[e], done[rule['runner'][e]]), mine.get('cloth'), e)
    if key == 'font':                                           # the water of the Well, in the bowl
        W = b.m.geos[5].W[0]
        put(disc((-1.0, .5, 55.0), 47.5, W, lambda x, y: (x / 110.0, y / 110.0), 40), mine.get('water'), 5)
    return b, count


def _only(g, ts):
    out = g.copy()
    out.T = [g.T[i] for i in ts]
    return out


def pictures(old):
    """{archive path: (image, mask)} of what the buildings share; old: the old wall picture (RGBA image)"""
    import hb_walls as HW
    Image = _pil()[0]
    full = lambda im: (im, Image.new('L', im.size, 255))
    return {WALLS: full(HW.atlas(old)), ASHLAR: full(HW.ashlar()), FIT: full(fittings()[0])}
