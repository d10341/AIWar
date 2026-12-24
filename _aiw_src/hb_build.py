"""Pieces and pictures the Highborne's art shares: the cut crystals with light in them, the picture of the fittings (crystal,
foliage, carpet, medal), the materials that go with them. The Sanctum of Artifice (hb_artifice.py) is made with them; the
buildings of hb_halls.py wear the violet grey masonry (Ashlar) under their terraces."""
import math
import random
import struct

import forge as F
import kitbash as KB
import pnmesh as PN

IMP = 'war3mapImported\\Highborne\\'
ASHLAR, FIT = IMP + 'Ashlar.blp', IMP + 'Fittings.blp'
CORE, RIM = IMP + 'ConstructCore.blp', IMP + 'ConstructRim.blp'     # hb_construct.py draws these

add, sub, dist = PN.add, PN.sub, lambda a, b: PN.length(PN.sub(a, b))


# --------------------------------------------------------------------------- of a model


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


# --------------------------------------------------------------------------- water
def disc(c, r, W, uv, n=36, z=None):
    g = KB.Geo()
    g.P = [c] + [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2]) for i in range(n)]
    g.N, g.UV, g.W = [(0.0, 0.0, 1.0)] * (n + 1), [uv(p[0] - c[0], p[1] - c[1]) for p in g.P], [W] * (n + 1)
    g.T, g.mat, g.lod = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], 0, 0
    return g


# --------------------------------------------------------------------------- materials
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
                'floor': lambda: b.material((0, 0x0, b.texture(ASHLAR, 0, 3))),
                'cloth': lambda: b.material((0, 0x0, b.texture('', 1)), (2, 0x0, fit())),
                'fit': lambda: b.material((0, 0x0, fit())),
                'water': lambda: b.material((0, 0x1, core(), b.flow(1, .5, 16000)), (3, 0x1, core(), b.flow(-1, 1, 11000), .55)),
            }[name]()
        return self.made[name]


def pictures():
    """{archive path: (image, mask)}"""
    import hb_walls as HW
    Image = _pil()[0]
    full = lambda im: (im, Image.new('L', im.size, 255))
    return {ASHLAR: full(HW.ashlar()), FIT: full(fittings()[0])}
