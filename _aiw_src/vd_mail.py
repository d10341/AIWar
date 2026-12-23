"""Armour of the Void's beings (vd_wraiths.py, vd_beasts.py, vd_dragons.py, vd_eredar.py): one picture of bronze-rimmed
plates of dark enamel with burning signs, and the shapes that wear it: shoulder plates, bracers, bands, skirts of scales."""
import math
import random

import forge as F
import kitbash as KB
import vd_art as A
import vd_kit as K

MAIL = A.DIR + 'VoidArmour.blp'
MAILLIT = A.DIR + 'VoidArmourGlow.blp'
SIZE = 512
REG = {
    'lame': (0, 0, 256, 320),           # a shoulder plate: its upper edge at the top, its point at the bottom
    'cuff': (256, 0, 256, 160),         # a bracer: half of its girth, the hand at the bottom
    'band': (256, 160, 256, 48),        # a belt, a rim: goes on for ever
    'mail': (256, 208, 256, 112),       # scales, goes on for ever
    'breast': (0, 320, 256, 192),       # a breastplate or a brow: wings around an eye
    'leaf': (256, 320, 120, 192),       # a pointed leaf of bronze: crowns, skirts
    'boss': (376, 320, 136, 136),       # a round boss
    'dark': (376, 460, 136, 52),        # the inside of plates
}
TRIM = [(0, (34, 14, 22)), (60, (98, 54, 44)), (120, (170, 112, 72)), (175, (222, 172, 112)), (215, (250, 220, 162)), (255, (255, 248, 224))]
ENAMEL = [(0, (5, 4, 20)), (70, (26, 20, 74)), (140, (60, 50, 134)), (200, (112, 102, 198)), (255, (206, 200, 255))]


def uv(name, u, v, edge=1.5):
    x, y, w, h = REG[name]
    if name in ('band', 'mail'):
        return ((x + u * w) / SIZE, (y + edge + (h - 2 * edge) * min(1.0, max(0.0, v))) / SIZE)
    return ((x + edge + (w - 2 * edge) * min(1.0, max(0.0, u))) / SIZE, (y + edge + (h - 2 * edge) * min(1.0, max(0.0, v))) / SIZE)


class Piece(A.Pane):
    def __init__(self, name, base=(10, 7, 26), margin=0):
        self.name = name
        self.w, self.h, self.m = REG[name][2], REG[name][3], margin
        self.sh = F.Sheet(-margin, 0, self.w + margin, self.h, 2, base)
        self.sh.alpha = A._pil()[0].new('L', self.sh.size, 255)
        self.light = A._pil()[0].new('RGB', self.sh.size, (0, 0, 0))

    def trim(self, m, seed, depth=2.4, level=150, gain=1.35, shadow=True):
        self.sh.metal(m, TRIM, depth, gain, level, 8, shadow, seed)
        self.sh.sheen(m, 62, 6.0, .24, seed + 5)
        self.dark(m)

    def field(self, m, seed, level=118, depth=5.0, gain=.9):
        """enamel: a soft light from above, clouds in its depth"""
        Image, ImageChops, _, ImageFilter = A._pil()
        self.sh.metal(m, ENAMEL, depth, gain, level, 6, False, seed)
        s = self.sh.size
        n = A.tnoise(s[0], s[1], 5, 5, seed, 0, 90)
        self.sh.put(ImageChops.multiply(m, n), (16, 8, 40))
        self.sh.sheen(m, 70, 16.0, .28, seed + 9)

    def groove(self, lines, k=.8, light=.3):
        """engraved lines with a lit lower edge"""
        m = self.sh.strokes(lines)
        d = int(1.2 * self.sh.dpu)
        lit = A._pil()[1].offset(m, d // 2, d)
        self.sh.put(lit.point([int(i * light) for i in range(256)]), (214, 206, 255))
        self.sh.etch(m, k)


def _lame():
    p = Piece('lame')
    w, h = p.w, p.h
    c = w / 2.0
    p.field(p.full(), 201, 122, 9.0)
    lines = []
    for k in range(7):                                      # ribs that run from the spine to the rim like on a beetle's back
        y = h - 34 - 40 * k
        for s in (1, -1):
            lines.append((F.curve([(c + 14 * s, y), (c + 56 * s, y + 13), (c + 112 * s, y + 40)], 14), F.taper(3.2, .5, .3)))
    p.groove(lines, .8, .34)
    for s in (1, -1):                                       # the second rim, thin
        p.trim(p.sh.strokes([([(c + s * (w / 2 - 25), -6), (c + s * (w / 2 - 25), h + 6)], 3.4)]), 203 + s, 1.2, 140)
    rim = p.sh.mask([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], hole=[[(17, 26), (w - 17, 26), (w - 17, h - 13), (17, h - 13)]])
    p.trim(rim, 205, 4.4, 158)
    p.sh.etch(p.sh.strokes([([(8, 24 + 18 * k), (8, 32 + 18 * k)], 3.0) for k in range(17)] + [([(w - 8, 24 + 18 * k), (w - 8, 32 + 18 * k)], 3.0) for k in range(17)]), .75)
    spine = [(c - 7, h + 1), (c - 10, h * .72), (c - 4, h * .70), (c - 4, h * .38), (c - 9, h * .36), (c, -2), (c + 9, h * .36), (c + 4, h * .38), (c + 4, h * .70), (c + 10, h * .72), (c + 7, h + 1)]
    p.trim(p.sh.mask(spine), 207, 2.6, 156)
    y = h * .54
    ring = lambda r, a0, a1, t, n=26: [(c + (r + t(i / float(n))) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + (r + t(i / float(n))) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    claws = []
    for a0, a1 in ((20, 160), (200, 340)):                  # an eye between two claws
        f = lambda t: 6.5 * max(0.0, math.sin(math.pi * t)) ** .6
        claws.append(ring(41, a0, a1, f) + ring(41, a0, a1, lambda t: -f(t))[::-1])
    p.trim(p.sh.mask(*claws), 209, 2.4, 168)
    p.sh.put(p.sh.mask([(c + 23 * math.cos(math.pi * k / 16), y + 23 * math.sin(math.pi * k / 16)) for k in range(32)]), (6, 3, 20))
    p.burn(p.sh.strokes([([(c + 21 * math.cos(math.pi * k / 16), y + 21 * math.sin(math.pi * k / 16)) for k in range(33)], 4.2)]), 5.5)
    p.burn(p.sh.mask([(c - 4, y), (c, y + 14), (c + 4, y), (c, y - 14)]), 4.0)
    p.signs([(c - 62, h * .80), (c + 62, h * .80), (c - 62, h * .30), (c + 62, h * .30)], 11, 2, .20, None, .7)
    return p.done()


def _cuff():
    p = Piece('cuff')
    w, h = p.w, p.h
    p.field(p.full(), 221, 118, 8.0)
    q = []
    for k in range(5):
        x = w * (k + .5) / 5.0
        q += [(F.curve([(x - 25, h - 24), (x - 6, h * .56), (x, 22)], 12), F.taper(2.6, .4, .3)), (F.curve([(x + 25, h - 24), (x + 6, h * .56), (x, 22)], 12), F.taper(2.6, .4, .3))]
    p.groove(q, .75, .3)
    for y0, y1, s in ((0, 20, 223), (h - 26, h, 224), (h * .52 - 13, h * .52 + 13, 225)):
        p.trim(p.sh.mask([(-1, y0), (w + 1, y0), (w + 1, y1), (-1, y1)]), s, 3.4, 156)
    m = p.sh.mask([(-1, h * .52 - 8), (w + 1, h * .52 - 8), (w + 1, h * .52 + 8), (-1, h * .52 + 8)])
    p.sh.put(m, (12, 6, 34))
    p.signs([(16 + 32 * k, h * .52) for k in range(8)], 6.4, 5, .22, None, .8)
    p.sh.etch(p.sh.strokes([([(8 + 16 * k, 6), (8 + 16 * k, 14)], 3.0) for k in range(16)] + [([(8 + 16 * k, h - 19), (8 + 16 * k, h - 8)], 3.0) for k in range(16)]), .75)
    return p.done()


def _band():
    p = Piece('band', margin=32)
    w, h = p.w, p.h
    p.field(p.full(), 231, 112, 4.0)
    p.groove([(F.curve([(16 * k - 32, 10 if k % 2 else h - 10), (16 * k - 24, h / 2.0), (16 * k - 16, h - 10 if k % 2 else 10)], 6), 2.0) for k in range(21)], .8, .35)
    for y0, y1, s in ((-1, 9, 233), (h - 10, h + 1, 234)):
        p.trim(p.sh.mask([(-33, y0), (w + 33, y0), (w + 33, y1), (-33, y1)]), s, 2.6, 160)
    for k in range(-1, 5):
        x = 32 + 64 * k
        p.trim(p.sh.mask([(x - 13, h / 2.0), (x, h - 5), (x + 13, h / 2.0), (x, 5)]), 240, 2.0, 170)
        p.burn(p.sh.mask([(x - 4.5, h / 2.0), (x, h / 2.0 + 8), (x + 4.5, h / 2.0), (x, h / 2.0 - 8)]), 3.0)
    return p.done()


def _mail():
    p = Piece('mail', margin=32)
    w, h = p.w, p.h
    n, m = 8, 5
    sx, sy = w / float(n), h / float(m)
    for j in range(m + 1):                                  # rows overlap downwards: the lowest first
        y = sy * (j + 1.35)
        for i in range(-1, n + 2):
            x = sx * (i + (.5 if j % 2 else 0))
            q = [(x - sx * .5, y), (x - sx * .5, y - sy * .75), (x - sx * .30, y - sy * 1.18), (x, y - sy * 1.42), (x + sx * .30, y - sy * 1.18), (x + sx * .5, y - sy * .75), (x + sx * .5, y)]
            t = p.sh.mask(q)
            p.sh.metal(t, TRIM if (i + 2 * j) % 7 == 3 else ENAMEL, 3.4, 1.15, 124 + ((i * 7 + j * 5) % 4) * 9, 8, True, 250 + (i * 3 + j) % 11)
            p.sh.etch(p.sh.strokes([([(x, y - 4), (x, y - sy * 1.2)], 1.6)]), .55)
    return p.done()


def _breast():
    p = Piece('breast')
    w, h = p.w, p.h
    c = w / 2.0
    p.field(p.full(), 261, 120, 9.0)
    wings = []
    for s in (1, -1):
        for k in range(5):                                  # feathers of bronze that open from the middle
            a = math.radians(66 - 27 * k)
            l = 112 - 9 * k
            d, e = (math.cos(a) * s, math.sin(a)), (-math.sin(a) * s, math.cos(a))
            o = (c + 20 * s, h * .50)
            P = lambda u, v, o=o, d=d, e=e: (o[0] + d[0] * u + e[0] * v, o[1] + d[1] * u + e[1] * v)
            wings.append([P(0, 5), P(l * .55, 11), P(l, 3), P(l * .62, -7), P(0, -6)])
    for i, q in enumerate(wings):
        p.trim(p.sh.mask(q), 263 + i, 2.6, 146 + 6 * (i % 5))
        p.groove([([q[0], q[2]], 1.4)], .5, .2)
    p.trim(p.sh.mask([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], hole=[[(12, 12), (w - 12, 12), (w - 12, h - 12), (12, h - 12)]]), 275, 3.6, 158)
    y = h * .5
    disc = lambda r: [(c + r * math.cos(math.pi * k / 18), y + r * math.sin(math.pi * k / 18)) for k in range(36)]
    p.trim(p.sh.mask(disc(34), hole=[disc(25)]), 277, 2.8, 170)
    p.sh.put(p.sh.mask(disc(25)), (8, 3, 24))
    p.dark(p.sh.mask(disc(25)))
    p.burn(p.sh.strokes([(disc(17) + [disc(17)[0]], 5.0)]), 6.5)
    p.sh.put(p.sh.mask(disc(12)), (2, 1, 8))
    p.burn(p.sh.mask([(c, h - 16), (c + 5, h - 32), (c, h - 48), (c - 5, h - 32)]), 4.0)
    p.burn(p.sh.mask([(c, 16), (c + 5, 32), (c, 48), (c - 5, 32)]), 4.0)
    return p.done()


def _leaf():
    p = Piece('leaf')
    w, h = p.w, p.h
    c = w / 2.0
    p.trim(p.full(), 281, 1.0, 104, .5, False)
    for s, l in ((1, 118), (-1, 164)):                      # two faces that meet in a ridge
        p.trim(p.sh.mask([(c, -1), (c + s * (c + 1), -1), (c + s * (c + 1), h + 1), (c, h + 1)]), 283 + s, 5.0, l, .7, False)
    p.groove([(F.curve([(c + s * 7, 10 + 26 * k), (c + s * 30, 22 + 26 * k), (c + s * 54, 44 + 26 * k)], 8), F.taper(2.4, .4, .3)) for k in range(7) for s in (1, -1)], .7, .3)
    p.sh.put(p.sh.strokes([([(c, -2), (c, h + 2)], 3.4)]).point([int(i * .8) for i in range(256)]), (255, 240, 206))
    p.burn(p.sh.mask([(c, h * .24), (c + 5, h * .34), (c, h * .50), (c - 5, h * .34)]), 4.5)
    return p.done()


def _boss():
    p = Piece('boss')
    w = p.w
    c = w / 2.0
    disc = lambda r, n=48: [(c + r * math.cos(2 * math.pi * i / n), c + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p.trim(p.full(), 291, 1.0, 110, .5, False)
    p.field(p.sh.mask(disc(66)), 293, 122, 6.0)
    star = []
    for i in range(8):
        a = math.pi * i / 4
        r = 64 if i % 2 == 0 else 46
        star.append([(c + 22 * math.cos(a - .30), c + 22 * math.sin(a - .30)), (c + r * math.cos(a), c + r * math.sin(a)), (c + 22 * math.cos(a + .30), c + 22 * math.sin(a + .30))])
    p.trim(p.sh.mask(*star), 295, 2.6, 160)
    p.trim(p.sh.mask(disc(68), hole=[disc(57)]), 297, 3.2, 162)
    p.trim(p.sh.mask(disc(30), hole=[disc(21)]), 299, 2.6, 172)
    p.sh.put(p.sh.mask(disc(21)), (8, 3, 24))
    p.dark(p.sh.mask(disc(21)))
    p.burn(p.sh.mask(disc(13)), 7.0)
    return p.done()


def picture():
    """(the plates, what of them burns)"""
    Image = A._pil()[0]
    im, li = Image.new('RGBA', (SIZE, SIZE), (18, 12, 34, 255)), Image.new('RGB', (SIZE // 2, SIZE // 2))
    for name, fn in (('lame', _lame), ('cuff', _cuff), ('band', _band), ('mail', _mail), ('breast', _breast), ('leaf', _leaf), ('boss', _boss)):
        x, y, w, h = REG[name]
        a, b = fn()
        im.paste(a, (x, y))
        li.paste(b, (x // 2, y // 2))
    x, y, w, h = REG['dark']
    im.paste(A.two(A.tnoise(w, h, 6, 3, 5, 48, 116), A.BRONZE, A.VIOLET if A.VIOLET[-1][0] > 1 else A.ramp255(A.VIOLET), A.tnoise(w, h, 3, 3, 6)).convert('RGBA'), (x, y))
    return im, li


# --------------------------------------------------------------------------- shapes
SHIELD = ((0, .80), (.22, 1.0), (.55, .86), (.82, .46), (1, .04))


def plate(k, c, along, out, wide, long_, W, bulge=.30, drop=.22, form=SHIELD, region='lame', n=6, m=5, thick=1.1, keel=.05, u=(0.0, 1.0), curl=0.0, back=True):
    """a bent plate: c the middle of its upper edge, `along` from there to its point, `out` away from the body; bulge: how
    far its middle stands out (share of its width), drop: how far its point bends inwards (share of its length), curl: how
    far its upper edge lifts"""
    a = KB.unit(along)
    o = KB.unit(K.add(out, a, -KB.dot(out, a)))
    s = KB.cross(o, a)
    w = K.shape(*form)
    rows, uvs, low = [], [], []
    for i in range(m + 1):
        v = i / float(m)
        ww = wide * w(v)
        row, ur, lo = [], [], []
        for j in range(n + 1):
            x = 2.0 * j / n - 1
            z = wide * bulge * (1 - x * x) * (1 - .35 * v) - long_ * drop * v * v + wide * keel * max(0.0, 1 - abs(x) * 2.2) + curl * (1 - v) ** 3
            q = K.add(K.add(K.add(c, a, long_ * v), s, ww * x), o, z)
            row.append(q)
            ur.append(uv(region, u[0] + (u[1] - u[0]) * (.5 + .5 * x), v))
            lo.append(K.add(q, o, -thick * (0 if abs(x) == 1 or v in (0, 1) else 1)))
        rows.append(row)
        uvs.append(ur)
        low.append(lo[::-1])
    k.put('mail', towards(F.loft(rows, uvs, W, crease=40), o))
    if back:
        inner = back if isinstance(back, str) else 'dark'
        k.put('mail', towards(F.loft(low, [[uv(inner, j / float(n), i / float(m)) for j in range(n + 1)] for i in range(m + 1)], W, crease=60), tuple(-x for x in o)))


def towards(g, way):
    """g, turned over if it faces away from `way`"""
    if sum(KB.dot(n, way) for n in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-x for x in n) for n in g.N]
    return g


def cuff(k, p, q, r0, r1, W, flare=1.22, out=(1, 0, 0), n=12, turns=1, region='cuff', wide=1.0, lip=True):
    """a bracer around the limb from p to q; its wide mouth at p; W: shares, or a function of 0..1 along it"""
    a = KB.unit(K.sub(q, p))
    o = KB.unit(K.add(out, a, -KB.dot(out, a)))
    s = KB.cross(a, o)
    prof = [(0.0, r0 * flare, 0.0), (.10, r0 * (flare * .55 + .45), .12), (.42, r0 + (r1 - r0) * .42, .42), (.52, (r0 + (r1 - r0) * .5) * 1.05, .52), (.62, r0 + (r1 - r0) * .62, .62), (1.0, r1 * 1.05, 1.0)]
    L = K.dist(p, q)
    share = W if callable(W) else None
    rows, uvs = [], []
    for f, r, v in prof:
        rows.append([K.add(K.add(K.add(p, a, L * f), o, r * math.cos(2 * math.pi * j / n)), s, r * wide * math.sin(2 * math.pi * j / n)) for j in range(n + 1)])
        uvs.append([uv(region, K.wave(j / float(n), turns), v) for j in range(n + 1)])
    WW = W if share is None else (lambda x: share(KB.dot(K.sub(x, p), a) / L))
    k.put('mail', K.outward(F.loft(rows, uvs, WW, crease=30)))
    if lip:                                                 # the mouth from inside
        k.put('mail', F.loft([rows[0], [K.add(x, a, L * .22) for x in _smaller(rows[0], K.add(p, a, 0), .72)]], [[uv('dark', j / float(n), .1) for j in range(n + 1)], [uv('dark', j / float(n), .9) for j in range(n + 1)]], WW, crease=60))


def _smaller(row, c, k):
    return [tuple(c[i] + (p[i] - c[i]) * k for i in range(3)) for p in row]


def band(k, c, axis, r, high, thick, W, n=16, wide=1.0, ref=(1, 0, 0), tiles=None, region='band'):
    """a belt around c: high along the axis, standing out by thick; wide: times wider across ref"""
    a = KB.unit(axis)
    o = KB.unit(K.add(ref, a, -KB.dot(ref, a)))
    s = KB.cross(a, o)
    tiles = tiles or max(1, int(round(2 * math.pi * r / (high * 5.3))))
    prof = [(r * .90, -.5 * high, 1.0), (r + thick, -.42 * high, .92), (r + thick * 1.25, 0, .5), (r + thick, .42 * high, .08), (r * .90, .5 * high, 0.0)]
    rows = [[K.add(K.add(K.add(c, a, z), o, q * math.cos(2 * math.pi * j / n)), s, q * wide * math.sin(2 * math.pi * j / n)) for j in range(n + 1)] for q, z, _ in prof]
    uvs = [[uv(region, tiles * j / float(n), v) for j in range(n + 1)] for _, _, v in prof]
    k.put('mail', K.outward(F.loft(rows, uvs, W, crease=36)))


def leaf(k, base, tip, side, wide, W, bulge=.25, region='leaf', m=4, bend=0.0):
    """a pointed leaf of bronze from base to tip, seen from the direction side x (tip - base)"""
    d = K.sub(tip, base)
    L = math.sqrt(KB.dot(d, d))
    out = KB.cross(KB.unit(d), side)
    plate(k, base, d, out, wide, L, W, bulge, -bend, ((0, .62), (.3, 1.0), (.7, .62), (1, .03)), region, 4, m, wide * .16, .16, back=region)


def boss(k, c, out, r, W, high=.42, n=12):
    out = KB.unit(out)
    ref = KB.unit(KB.cross(out, (0, 0, 1) if abs(out[2]) < .9 else (1, 0, 0)))
    k.put('mail', F.dome(c, out, ref, r, r, r * high, lambda x, y: uv('boss', .5 + .48 * x, .5 + .48 * y), W, n, 3))


def laid(k, clay, pts, wide, side, W=None, off=1.4, region='lame', n=8, m=7, form=None, thick=1.2, u=(0.0, 1.0), v=(0.0, 1.0), puff=0.0):
    """a plate hammered to fit: a grid around the line pts (from its upper edge to its point) is laid on the clay body, `off`
    above it. wide: half its width, a number or a function of 0..1; side: across the line; W: shares, or None for those of
    the body under it; puff: how far its middle stands out more"""
    line = F.even(F.curve(pts, 40), m + 1) if len(pts) > 2 else F.even(pts, m + 1)
    w = K.fn(wide)
    f = K.shape(*form) if form else (lambda x: 1.0)
    s = KB.unit(side)
    rows, uvs, nor = [], [], []
    for i in range(m + 1):
        t = i / float(m)
        row, ur, nr = [], [], []
        for j in range(n + 1):
            x = 2.0 * j / n - 1
            q, o = clay.onto(K.add(line[i], s, w(t) * f(t) * x), 6)
            row.append(K.add(q, o, off + puff * (1 - x * x) * math.sin(math.pi * min(1.0, .15 + .85 * t))))
            ur.append(uv(region, u[0] + (u[1] - u[0]) * (.5 + .5 * x * f(t)) if form else u[0] + (u[1] - u[0]) * j / float(n), v[0] + (v[1] - v[0]) * t))
            nr.append(o)
        rows.append(row)
        uvs.append(ur)
        nor.append(nr)
    own = {}
    for a, b in zip(rows, nor):
        for p, o in zip(a, b):
            own[p] = W if W is not None else clay.full(*K.add(p, o, -off))[2]
    mid = nor[m // 2][n // 2]
    k.put('mail', towards(F.loft(rows, uvs, lambda p: own[p], crease=46), mid))
    ring = [(0, j) for j in range(n)] + [(i, n) for i in range(m)] + [(m, j) for j in range(n, 0, -1)] + [(i, 0) for i in range(m, 0, -1)] + [(0, 0)]
    top, low = [rows[i][j] for i, j in ring], []
    c = tuple(sum(p[q] for p in top) / len(top) for q in range(3))
    for p, (i, j) in zip(top, ring):                        # its edge bends down to the skin
        q = K.add(K.add(p, nor[i][j], -(off + thick)), KB.unit(K.sub(p, c)), .5 * thick)
        own.setdefault(q, own[p])
        low.append(q)
    e = [[uv('dark', i / float(len(ring) - 1), g) for i in range(len(ring))] for g in (.9, .3)]
    g = F.loft([top, low], e, lambda p: own.get(p) or own[min(own, key=lambda q: K.dist(p, q))], crease=60)
    a, b = g.T[0][0], sum(KB.dot(g.N[i], K.sub(g.P[i], c)) for i in range(len(g.P)))
    if b < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-x for x in q) for q in g.N]
    k.put('mail', g)
