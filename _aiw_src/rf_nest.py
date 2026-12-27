"""The buildings of the Nerubians, the 8th race: the meshes of the map the user chose (rf_map) on skeletons of our own
(rf_house), cut to their part above the ground. Most of their pictures only the Reforged game has, so the race gets a dress of
its own (rf_trim, rf_mason): blue-black stone in heavy blocks, bands of old bronze with rows of spiders, carved webs, runes and
narrow windows that glow, roofs of carapace in the player's colour - and silk, eggs and fungi over all of it.

building(key) -> (model bytes, {path: BLP bytes})"""
import math
import random

import forge as F_
import kitbash as KB
import rf_house as RH
import rf_kit as K
import rf_paint as P
import rf_tiles as RI
import rf_trim as RT
import vd_kit as VK
from rf_house import above, disc, moved, posed, within
from rf_mason import Mason, _beam, beam, cloth, crate, flight, inside, lathe, only, reach, shine, size_of, style, turned

DIR = 'war3mapImported\\Nerubian\\'
add, polar = VK.add, VK.polar
UP = (0.0, 0.0, 1.0)
W_ = RT.W

STONE = [(0, (8, 9, 19)), (60, (34, 38, 61)), (120, (75, 84, 118)), (180, (126, 139, 173)), (255, (212, 225, 246))]
DAMP = [(0, (6, 13, 18)), (60, (28, 48, 55)), (120, (68, 97, 104)), (180, (118, 151, 154)), (255, (208, 233, 228))]
PALE = [(0, (24, 22, 32)), (70, (72, 71, 84)), (130, (118, 116, 128)), (190, (164, 161, 168)), (255, (222, 218, 216))]
BRONZE = [(0, (22, 9, 6)), (70, (88, 45, 20)), (128, (160, 95, 42)), (185, (216, 156, 86)), (255, (255, 234, 184))]
TEAL = [(0, (2, 18, 26)), (70, (6, 70, 80)), (128, (22, 156, 150)), (185, (118, 232, 210)), (255, (238, 255, 248))]
CLOTH = [(0, (14, 8, 22)), (70, (54, 34, 74)), (128, (104, 76, 130)), (185, (166, 142, 190)), (255, (238, 228, 248))]
CHITIN = [(0, (9, 7, 16)), (60, (38, 30, 54)), (120, (80, 68, 102)), (180, (142, 130, 162)), (255, (230, 224, 244))]
SILK = [(0, (48, 44, 58)), (70, (108, 104, 118)), (130, (164, 162, 174)), (190, (212, 212, 222)), (255, (252, 252, 255))]
BONE = [(0, (40, 28, 26)), (70, (112, 92, 76)), (128, (168, 148, 124)), (185, (214, 200, 174)), (255, (252, 246, 228))]
ROCK = [(0, (14, 13, 22)), (70, (48, 48, 66)), (130, (90, 91, 112)), (190, (142, 144, 162)), (255, (220, 222, 232))]
EARTH = [(0, (14, 11, 16)), (70, (46, 38, 46)), (130, (84, 72, 78)), (190, (126, 112, 112)), (255, (196, 182, 176))]
OLDWOOD = [(0, (15, 10, 16)), (70, (54, 40, 46)), (130, (98, 78, 78)), (190, (146, 122, 114)), (255, (212, 192, 174))]
EGG = [(0, (30, 14, 34)), (60, (88, 54, 84)), (115, (152, 118, 134)), (175, (214, 190, 182)), (255, (255, 250, 234))]
CAP = [(0, (8, 12, 40)), (70, (24, 52, 122)), (130, (54, 112, 196)), (190, (130, 200, 240)), (255, (232, 252, 255))]
FUNGUS = [(0, (24, 12, 32)), (70, (84, 44, 98)), (130, (142, 84, 146)), (190, (200, 156, 190)), (255, (250, 232, 240))]
ORE = [(0, (58, 32, 6)), (90, (146, 92, 18)), (160, (220, 160, 40)), (215, (255, 212, 92)), (255, (255, 246, 190))]


# --------------------------------------------------------------------------- the bands of the race
_open, _sheet = {}, {}
ZIGGURAT = 'nr_structures_ancientziggurat_diffuse.dds'


def _source(name):
    if name not in _open:
        import rf_map
        import vd_assets as VA
        _open[name] = VA._open_image(rf_map.get(name)).convert('RGB')
    return _open[name]


def _grain(size, box=(30, 660, 370, 1000)):
    """the grain of the map's own cracked stone round 128; repeats both ways"""
    Image, Ch, _, F = RT._pil()
    stone = _source(ZIGGURAT).crop(box).convert('L')
    stone = Ch.subtract(stone, stone.filter(F.GaussianBlur(16)), 1, 128)
    for _ in range(2):
        stone = RT.seamless(stone, 60).transpose(Image.ROTATE_90)
    return stone.resize((size, size), Image.LANCZOS)


def _old(l, seed, k=.55):
    """grey -> dark stone that is blue here and damp there"""
    Image, Ch, _, F = RT._pil()
    wet = RT.noise(l.size, 46, seed, 70).point(lambda v: max(0, min(255, int((v - 128) * 3.2 + 90)))).point(lambda v: int(v * k))
    return Image.composite(RT.lit(l, DAMP), RT.lit(l, STONE), wet)


def _bronze(h=46, seed=3):
    """old bronze, dark in its groove"""
    l = RT.upright(h, [(0, 96), (.06, 236), (.16, 214), (.34, 176), (.40, 74), (.46, 196), (.70, 142), (.90, 86), (1, 44)])
    l = RT.grained(l, (RT.noise((W_, h), 3, seed), .22), (RT.noise((W_, h), 9, seed + 1), .30), (RT.noise((W_, h), 40, seed + 2), .30))
    return RT.lit(l, BRONZE), None


def _pale(h=44, seed=5):
    """a coping of worn pale stone, block by block"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    l = RT.upright(h, [(0, 150), (.08, 238), (.30, 212), (.62, 178), (.84, 132), (1, 70)])
    tone = Image.new('L', (W_, h), 128)
    d = D.Draw(tone)
    x, first = rnd.uniform(0, 30), None
    while x < W_ - 40:
        n = x + rnd.uniform(70, 130)
        if n > W_ - 60:
            n = W_ + (first if first is not None else x)
        first = x if first is None else first
        for ox in (0, -W_):
            d.rectangle((x + ox, 0, n + ox, h), fill=int(128 + rnd.gauss(0, 13)))
            d.line([(x + ox, 0), (x + ox + rnd.uniform(-3, 3), h)], fill=36, width=2)
            d.line([(x + ox + 2, 0), (x + ox + 2, h)], fill=164, width=1)
        for _ in range(2):                                      # what the ages have chipped off its edge
            a, b = rnd.uniform(x, min(n, W_)), rnd.uniform(4, 12)
            d.polygon([(a, 0), (a + b, 0), (a + b * .5, rnd.uniform(3, 8))], fill=62)
        x = n
    l = Ch.add(l, tone, 1, -128)
    l = RT.grained(l, (RT.noise((W_, h), 2, seed), .16), (RT.noise((W_, h), 14, seed + 1), .30))
    return RT.lit(l, PALE), None


def _plain(h=44, seed=7):
    l = RT.grained(RT._pil()[0].new('L', (W_, h), 128), (RT.noise((W_, h), 26, seed, 50), .5), (RT.noise((W_, h), 5, seed + 1), .3), (RT.noise((W_, h), 2, seed + 2), .16))
    return _old(l, seed), None


def _spider(d, cx, cy, r, S, legs=1.0, fill=255):
    """a spider from above, its head up; r: half its height"""
    d.ellipse((cx - r * .30, cy - r * .12, cx + r * .30, cy + r * .72), fill=fill)
    d.polygon([(cx - r * .24, cy + r * .45), (cx + r * .24, cy + r * .45), (cx, cy + r * .95)], fill=fill)
    d.ellipse((cx - r * .19, cy - r * .42, cx + r * .19, cy + r * .02), fill=fill)
    for s in (-1, 1):
        d.line([(cx + s * r * .07, cy - r * .36), (cx + s * r * .12, cy - r * .60)], fill=fill, width=int(max(1, r * .07)))
        for x1, y1, x2, y2 in ((.42, -.62, .26, -1.0), (.72, -.40, .92, -.92), (.74, .10, 1.02, .62), (.50, .42, .62, 1.0)):
            q = [(cx + s * r * .14, cy - r * .16), (cx + s * r * x1 * legs, cy + r * y1), (cx + s * r * x2 * legs, cy + r * y2)]
            d.line(q, fill=fill, width=int(max(2, r * .11)), joint='curve')
            for x, y in q[1:2]:
                d.ellipse((x - r * .08, y - r * .08, x + r * .08, y + r * .08), fill=fill)


def _all(m, n, h):
    """one motif -> the whole width, n times"""
    Image = RT._pil()[0]
    m = m.resize((-(-W_ // n), h), Image.LANCZOS)
    o = Image.new('L', (W_, h))
    for i in range(n):
        o.paste(m, (i * W_ // n, 0))
    return o


def _framed(n, h, draw, S=4):
    """the mask of a band: `draw` paints one motif into it, a rail above and below"""
    Image, _, D, _ = RT._pil()
    w = W_ // n * S
    m = Image.new('L', (w, h * S), 0)
    d = D.Draw(m)
    draw(d, w, h * S)
    for y0, y1 in ((0, .07), (.93, 1)):
        d.rectangle((0, h * S * y0, w, h * S * y1), fill=255)
    return _all(m, n, h)


def _inlaid(m, metal, seed, ground=(98, .5)):
    """a pattern of metal that stands out of dark stone"""
    Image, Ch, _, F = RT._pil()
    h = m.size[1]
    l = RT.grained(RT.upright(h, [(0, ground[0] - 34), (.5, ground[0] + 8), (1, ground[0] - 22)]), (RT.noise((W_, h), 3, seed), .24), (RT.noise((W_, h), 16, seed + 1), .40))
    drop = Ch.subtract(Ch.offset(m, 2, 3).filter(F.GaussianBlur(2.2)), m).point(lambda v: int(v * .30))
    im = _old(Ch.subtract(l, drop), seed)
    g = Ch.add(RT.raised(m, 1.3), RT.noise((W_, h), 4, seed + 2).point(lambda v: int(128 + (v - 128) * .34)), 1, -110)
    return Image.composite(RT.lit(g, metal), im, m), None


def _legion(h=80, n=12, seed=9):
    """a row of spiders in bronze"""
    def draw(d, w, H):
        _spider(d, w / 2.0, H * .51, H * .37, 4, 1.02)
        for x in (0, w):
            d.polygon([(x - w * .10, H / 2), (x, H * .28), (x + w * .10, H / 2), (x, H * .72)], fill=255)
            d.polygon([(x - w * .045, H / 2), (x, H * .39), (x + w * .045, H / 2), (x, H * .61)], fill=0)
    return _inlaid(_framed(n, h, draw), BRONZE, seed)


def _webs(h=54, n=12, seed=13):
    """carved webs that hang from the rail"""
    def draw(d, w, H):
        k = int(max(2, H * .030))
        at = lambda a, r: (w / 2.0 + math.cos(a) * w * .62 * r, H * .02 + math.sin(a) * H * .92 * r)
        rays = [math.pi * i / 6.0 for i in range(7)]
        for a in rays:
            d.line([at(a, 0), at(a, 1.1)], fill=225, width=k)
        for r in (.26, .48, .72, .96):
            for a, b in zip(rays, rays[1:]):
                q = [at(a + (b - a) * f, r * (1 - .13 * math.sin(math.pi * f))) for f in (0, .25, .5, .75, 1)]
                d.line(q, fill=225, width=k)
    return _inlaid(_framed(n, h, draw), PALE, seed, (84, .5))


def _runes(h=54, n=16, seed=17):
    """signs of the seers: lines cut into the stone, light in them"""
    Image, Ch, D, F = RT._pil()
    S = 4
    rnd = random.Random(seed)
    m = Image.new('L', (W_ * S, h * S), 0)
    d = D.Draw(m)
    w, H = W_ * S / float(n), h * S
    for i in range(n):
        cx, q = (i + .5) * w, w * .24
        pts = [(cx + x * q, H * y) for x in (-1, 0, 1) for y in (.24, .5, .76)]
        d.line([(cx, H * .20), (cx, H * .80)], fill=255, width=int(H * .050))
        for a, b in rnd.sample([(0, 4), (1, 3), (1, 5), (2, 4), (6, 4), (7, 3), (7, 5), (8, 4), (0, 1), (7, 8), (1, 2), (6, 7)], 4):
            d.line([pts[a], pts[b]], fill=255, width=int(H * .045))
        x, y = pts[rnd.choice((0, 2, 6, 8))]
        d.ellipse((x - H * .05, y - H * .05, x + H * .05, y + H * .05), fill=255)
    m = m.resize((W_, h), Image.LANCZOS)
    rail = Image.new('L', (W_, h), 0)
    D.Draw(rail).rectangle((0, 0, W_, 3), fill=255)
    D.Draw(rail).rectangle((0, h - 4, W_, h), fill=255)
    im, _ = _inlaid(rail, BRONZE, seed, (80, .5))
    halo = m.filter(F.GaussianBlur(5)).point(lambda v: min(255, int(v * 1.5)))
    im = Image.composite(RT.lit(Image.new('L', (W_, h), 104), TEAL), im, halo.point(lambda v: int(v * .62)))
    return Image.composite(RT.lit(m.point(lambda v: 150 + int(v * .38)), TEAL), im, m), None


def _shaft(h=80, flutes=24, seed=19):
    """a ribbed shaft of dark stone between two rings of bronze"""
    Image, Ch, _, F = RT._pil()
    row = Image.new('L', (W_, 1))
    row.putdata([int(118 + 58 * math.cos(2 * math.pi * x * flutes / W_) - 40 * max(0.0, -math.cos(2 * math.pi * x * flutes / W_)) ** 4) for x in range(W_)])
    l = Ch.multiply(row.resize((W_, h)), RT.upright(h, [(0, 226), (.5, 255), (1, 190)]))
    l = RT.grained(l, (RT.noise((W_, h), 3, seed), .26), (RT.noise((W_, h), 18, seed + 1), .40))
    im = _old(l, seed)
    for y0, y1 in ((0, 10), (h - 12, h)):
        im.paste(_bronze(y1 - y0, seed + y0)[0], (0, y0))
        y = y1 if y0 == 0 else y0 - 1
        im.paste((16, 12, 22), (0, y, W_, y + 1))
    return im, None


def _spindle(cx, top, foot, half, n=12, belly=.42):
    """the outline of a tall window: pointed above and below, widest under its middle"""
    q = []
    for i in range(n + 1):
        f = i / float(n)
        w = half * (math.sin(math.pi * f ** (math.log(.5) / math.log(1 - belly))) ** .82)
        q.append((cx - w, top + (foot - top) * f))
    return q + [(2 * cx - x, y) for x, y in reversed(q[1:-1])]


def _slits(h=160, n=8, seed=23, light=1.0):
    """narrow windows that glow between ribs of stone, webs in their upper corners"""
    Image, Ch, D, F = RT._pil()
    S = 3
    w, H = W_ // n * S, h * S
    c = w / 2.0
    wallpart = stonework(n=12).convert('L').resize((W_ // 2, W_ // 2), Image.LANCZOS)
    base = Image.new('L', (W_, h))
    for i in range(2):
        base.paste(wallpart.crop((0, 40, W_ // 2, 40 + h)), (i * W_ // 2, 0))
    base = Ch.multiply(base, RT.upright(h, [(0, 150), (.05, 236), (.6, 232), (1, 150)]))
    rib, metal, glass, silk = [Image.new('L', (w, H), 0) for _ in range(4)]
    d = D.Draw(rib)
    for x in (0, w):                                            # ribs that taper upwards and lean over the window
        d.polygon([(x - w * .13, H), (x - w * .10, H * .55), (x - w * .05, H * .16), (x, H * .02), (x + w * .05, H * .16), (x + w * .10, H * .55), (x + w * .13, H)], fill=255)
        for y in (.30, .56, .80):
            d.line([(x - w * .12, H * y), (x, H * (y - .05)), (x + w * .12, H * y)], fill=150, width=S * 2)
    d = D.Draw(metal)
    d.polygon(_spindle(c, H * .075, H * .945, w * .225), fill=255)
    d.polygon(_spindle(c, H * .150, H * .885, w * .150), fill=0)
    for y in (.075, .945):
        d.polygon([(c - w * .09, H * y), (c, H * (y - .055)), (c + w * .09, H * y), (c, H * (y + .055))], fill=255)
    d = D.Draw(glass)
    d.polygon(_spindle(c, H * .150, H * .885, w * .150), fill=255)
    bars = Image.new('L', (w, H), 0)
    e = D.Draw(bars)
    for f in (.36, .52, .68):
        e.line([(c - w * .2, H * (f + .035)), (c, H * f), (c + w * .2, H * (f + .035))], fill=255, width=S * 2)
    e.line([(c, 0), (c, H)], fill=255, width=S * 2)
    bars = Ch.multiply(bars, glass)
    metal, glass = Ch.lighter(metal, bars), Ch.subtract(glass, bars)
    d = D.Draw(silk)
    for s in (-1, 1):
        o = (c + s * w * .40, H * .02)
        for a in (1.75, 2.05, 2.4, 2.8):
            d.line([o, (o[0] + s * math.cos(a) * w * .42, o[1] + math.sin(a) * w * .42)], fill=190, width=S)
        for r in (.13, .23, .33):
            d.line([(o[0] + s * math.cos(a) * w * r, o[1] + math.sin(a) * w * r) for a in (1.75, 2.05, 2.4, 2.8)], fill=170, width=S)
    rib, metal, glass, silk = [_all(m, n, h) for m in (rib, metal, glass, silk)]
    l = Ch.add(base, RT.raised(rib, 1.8), 1, -128)
    l = Ch.subtract(l, Ch.subtract(metal.filter(F.GaussianBlur(5)), metal).point(lambda v: int(v * .30)))
    im = _old(l, seed)
    im = Image.composite(RT.lit(RT.grained(Image.new('L', (W_, h), 176), (RT.noise((W_, h), 3, seed), .4)), SILK), im, silk.point(lambda v: int(v * .62)))
    g = Ch.add(RT.raised(metal, 1.3), RT.noise((W_, h), 4, seed + 3).point(lambda v: int(128 + (v - 128) * .34)), 1, -108)
    halo = Ch.subtract(glass.filter(F.GaussianBlur(7)), glass)
    im = Image.composite(RT.lit(Image.new('L', (W_, h), 118), TEAL), im, halo.point(lambda v: int(v * .40)))
    im = Image.composite(RT.lit(g, BRONZE), im, metal)
    a = RT.grained(RT.upright(h, [(0, 74), (.2, 96), (.5, 168), (.75, 226), (.95, 170), (1, 120)]), (RT.noise((W_, h), 16, seed + 5), .7), (RT.noise((W_, h), 5, seed + 6), .3))
    return Image.composite(RT.lit(a.point(lambda v: int(min(255, v * light))), TEAL), im, glass), None


def _plates(h=140, across=24, rows=5, seed=29, ribs=6):
    """carapace, plate over plate, in the player's colour, a rib of bronze after every `ribs`"""
    Image, Ch, D, F = RT._pil()
    S = 3
    w, r = W_ / float(across) * S, h * S / float(rows)
    rnd = random.Random(seed)
    big = Image.new('L', (int(round(w * across / 4)), h * S), 0)
    m = across // 4
    d = D.Draw(big)
    tone = {(i, j): rnd.uniform(-20, 20) for i in range(m) for j in range(rows + 2)}
    for j in range(rows, -2, -1):
        for i in range(-1, m + 1):
            x, y = (i + (.5 if j % 2 else 0)) * w, j * r
            t = tone[i % m, j % (rows + 2)]

            def plate(s, dn):
                q = [(x + w * s, y - r * .3)]
                for k in range(9):                              # a shield, its lower end drawn to a point
                    f = k / 8.0
                    a = math.pi * f
                    q.append((x + w * (.5 - (.5 - s) * math.cos(a)), y + r * (.62 + (.50 - dn) * math.sin(a) ** .72 + .14 * max(0, 1 - abs(f - .5) * 5) - dn * .5)))
                return q + [(x + w * (1 - s), y - r * .3)]
            d.polygon(plate(-.03, -.08), fill=16)
            d.polygon(plate(.025, 0), fill=226)
            for k in range(12):
                f = k / 11.0
                d.polygon(plate(.06 + .10 * f, .05 + .62 * f), fill=int(max(0, min(255, 188 - 118 * f ** .75 + t))))
            d.line([(x + w * .5, y + r * .1), (x + w * .5, y + r * 1.12)], fill=int(max(0, 60 + t)), width=S)
            for k in range(7):                                  # its gloss, soft towards the edges
                d.line([(x + w * (.17 + .012 * k), y + r * (.40 - .02 * k)), (x + w * (.20 + .012 * k), y + r * (.74 + .015 * k)), (x + w * (.30 + .008 * k), y + r * (.93 + .012 * k))],
                       fill=int(min(255, 150 + 96 * math.sin(math.pi * (k + 1) / 8.0) + t)), width=max(1, S // 2))
    big = big.filter(F.GaussianBlur(1.6)).resize((W_ // 4, h), Image.LANCZOS)
    l = Image.new('L', (W_, h))
    for i in range(4):
        l.paste(big, (i * W_ // 4, 0))
    l = RT.grained(l, (RT.noise((W_, h), 4, seed), .22), (RT.noise((W_, h), 34, seed + 1), .40))
    im = RT.lit(l, CLOTH)
    share = Image.new('L', (W_, h), 232)
    step = W_ // across * ribs
    for i in range(0, W_, int(round(W_ / float(across) * ribs))):
        rib = RT.upright(11, [(0, 40), (.2, 190), (.45, 240), (.7, 150), (1, 30)]).crop((0, 0, h, 11)).rotate(90, expand=True)
        rib = RT.lit(RT.grained(rib, (RT.noise((11, h), 3, seed + 9), .3)), BRONZE)
        for x in (i - 5, i - 5 + W_):
            im.paste(rib, (x, 0))
            share.paste(0, (x, 0, x + 11, h))
    for y0, y1 in ((0, 6), (h - 8, h)):
        im.paste(_bronze(y1 - y0, seed + y0)[0], (0, y0))
        share.paste(0, (0, y0, W_, y1))
    return im, share, l


def carapace(seed=31):
    """the same plates without ribs; repeats both ways"""
    im, _, l = _plates(168, 24, 6, seed, 10 ** 6)
    box = (128, 28, 384, 140)                                   # its rows away from the bands of bronze
    size = (256, 128)
    im, l = [q.crop(box).resize(size, RT._pil()[0].LANCZOS) for q in (im, l)]
    return P.dyed(im.convert('RGB'), RT._pil()[0].new('L', size, 232), l, 1.45)


def _crystal(h=40, seed=37):
    l = RT.upright(h, [(0, 246), (.3, 196), (.62, 128), (1, 76)])
    l = RT.grained(l, (RT.noise((W_, h), 26, seed, 60), .8), (RT.noise((W_, h), 6, seed + 1), .3))
    return RT.lit(l, TEAL), None


def _cloth(h=50, seed=41):
    """silk in the player's colour, its lower hem of bronze"""
    Image, Ch, D, F = RT._pil()
    row = Image.new('L', (W_, 1))
    row.putdata([int(150 + 50 * math.sin(2 * math.pi * 8 * x / W_) + 20 * math.sin(2 * math.pi * 24 * x / W_ + 1)) for x in range(W_)])
    l = RT.grained(row.resize((W_, h)), (RT.noise((W_, h), 3, seed), .2))
    im, share = RT.lit(l, CLOTH), Image.new('L', (W_, h), 245)
    im.paste(_bronze(9, seed)[0], (0, h - 11))
    share.paste(0, (0, h - 11, W_, h - 2))
    return im, share, l


def _horn(h=44, seed=43):
    """horn and bone: streaks along it"""
    Image, Ch, _, F = RT._pil()
    l = RT.upright(h, [(0, 120), (.18, 214), (.36, 226), (.62, 164), (.86, 104), (1, 66)])
    streak = RT.noise((W_ // 16, h), 2, seed, 60).resize((W_, h), Image.BICUBIC)
    l = RT.grained(l, (streak, .55), (RT.noise((W_, h), 3, seed + 1), .14), (RT.noise((W_, h), 40, seed + 2), .35))
    return RT.lit(l, BONE), None


def _shell(h=56, seed=47, rings=24):
    """a limb of chitin: a ridge that shines, a ring where one plate ends"""
    Image, Ch, D, F = RT._pil()
    l = RT.upright(h, [(0, 40), (.10, 92), (.24, 156), (.32, 232), (.42, 150), (.64, 96), (.84, 128), (.92, 74), (1, 30)])
    d = D.Draw(l)
    for i in range(rings):
        x = i * W_ // rings
        d.line([(x, 0), (x + 6, h // 2), (x, h)], fill=26, width=3)
        d.line([(x + 4, 2), (x + 10, h // 2), (x + 4, h - 2)], fill=196, width=2)
    l = RT.grained(l.filter(F.GaussianBlur(.8)), (RT.noise((W_, h), 4, seed), .34), (RT.noise((W_, h), 20, seed + 1), .40))
    return RT.lit(l, CHITIN), None


def _dark(h=14):
    return RT._pil()[0].new('RGB', (W_, h), (9, 10, 20)), None


def sheet():
    """the sheet of bands (rf_trim.Bands) with its picture"""
    if 'bands' in _sheet:
        return _sheet['bands']
    Image = RT._pil()[0]
    light, rows = {}, []
    for name, got, n in (('bronze', _bronze(), 1), ('pale', _pale(), 1), ('plain', _plain(), 1), ('legion', _legion(), 12), ('webs', _webs(), 12), ('runes', _runes(), 16),
                         ('shaft', _shaft(), 24), ('slits', _slits(), 8), ('plates', _plates(), 4), ('crystal', _crystal(), 1), ('cloth', _cloth(), 8), ('horn', _horn(), 1),
                         ('shell', _shell(), 24), ('dark', _dark(), 1)):
        if got[1] is not None:
            light[name] = got[2]
        rows.append((name, got[0], got[1], n))
    b = RT.Bands(rows)
    lum = Image.new('L', (W_, W_), 160)
    for name, l in light.items():
        y, h, _ = b.rows[name]
        lum.paste(l.crop((0, 0, W_, 1)).resize((W_, RT.PAD)), (0, y - RT.PAD))
        lum.paste(l, (0, y))
        lum.paste(l.crop((0, h - 1, W_, h)).resize((W_, RT.PAD)), (0, y + h))
    share = b.im.getchannel('A').point(lambda v: 255 - v)
    b.im = P.dyed(b.im.convert('RGB'), share, lum, 1.45)
    b.rows['gold'], b.rows['marble'] = b.rows['bronze'], b.rows['plain']      # the names rf_mason knows
    _sheet['bands'] = b
    return b


# --------------------------------------------------------------------------- the tiles of the race
def stonework(size=512, n=9, seed=53):
    """heavy blocks, their upright joints leaning now this way, now that; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if ('wall', n) in _sheet:
        return _sheet['wall', n]
    rnd = random.Random(seed)
    S = 2
    H = size * S
    big = Image.new('L', (H, H), 22)
    d = D.Draw(big)
    cuts = [0.0]
    for _ in range(n):
        cuts.append(cuts[-1] + rnd.uniform(.82, 1.2))
    cuts = [c * H / cuts[-1] for c in cuts]
    for j in range(n):
        y0, y1 = cuts[j] + 3, cuts[j + 1] - 3
        r = y1 - y0
        x, stops = rnd.uniform(0, H * .08), []
        while x < H * .93:
            stops.append((x, rnd.choice((-1, 1)) * rnd.uniform(.06, .22) * r))
            x += rnd.uniform(1.15, 2.3) * r
        stops.append((stops[0][0] + H, stops[0][1]))
        for (a, la), (b, lb) in zip(stops, stops[1:]):
            tone = 116 + rnd.gauss(0, 15)
            for ox in (0, -H):
                q = [(a + ox + 3 + la, y0), (b + ox - 3 + lb, y0), (b + ox - 3 - lb, y1), (a + ox + 3 - la, y1)]
                k = r * .12
                q8 = [(q[0][0] + k, y0), (q[1][0] - k, y0), (q[1][0], y0 + k), (q[2][0], y1 - k), (q[2][0] - k, y1), (q[3][0] + k, y1), (q[3][0], y1 - k), (q[0][0], y0 + k)]
                d.polygon(q8, fill=int(tone))
                d.line([q8[7], q8[0], q8[1]], fill=int(min(255, tone + 74)), width=5)       # the light runs along its upper edge
                d.line([q8[6], q8[7]], fill=int(min(255, tone + 40)), width=4)
                d.line([q8[2], q8[3], q8[4], q8[5]], fill=int(max(0, tone - 46)), width=5)
                if rnd.random() < .22 and ox == 0:              # a crack
                    x, y = a + (b - a) * rnd.uniform(.25, .75), y0
                    p = [(x, y)]
                    while y < y0 + r * rnd.uniform(.5, .95):
                        x, y = x + rnd.uniform(-.14, .14) * r, y + rnd.uniform(.1, .2) * r
                        p.append((x, y))
                    d.line(p, fill=int(tone - 62), width=3)
                    d.line([(u + 3, v) for u, v in p], fill=int(min(255, tone + 28)), width=2)
    l = big.filter(F.GaussianBlur(1.0)).resize((size, size), Image.LANCZOS)
    l = RT.grained(l, (_grain(size), 1.15), (RT.noise((size, size), 64, seed), .42), (RT.noise((size, size), 7, seed + 2), .20), (RT.noise((size, size), 2, seed + 1), .12))
    _sheet['wall', n] = l if n != 9 else _old(l, seed, .5).convert('RGBA')
    return _sheet['wall', n]


def paving(size=256, n=4, seed=59):
    """six-sided slabs, bronze pins where they meet; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if 'paving' in _sheet:
        return _sheet['paving']
    rnd = random.Random(seed)
    S = 3
    H = size * S
    big, pin = Image.new('L', (H, H), 26), Image.new('L', (H, H), 0)
    d, e = D.Draw(big), D.Draw(pin)
    w, h = H / float(n), H / float(n)
    for j in range(-1, n + 1):
        for i in range(-1, n + 1):
            tone = 104 + random.Random((i % n) * 31 + (j % n) * 7 + seed).gauss(0, 13)
            cx, cy = (i + (.5 if j % 2 else 0) + .5) * w, (j + .5) * h
            hexa = lambda k: [(cx + x * w * k, cy + y * h * k) for x, y in ((0, -.667), (.5, -.333), (.5, .333), (0, .667), (-.5, .333), (-.5, -.333))]
            q = hexa(.95)
            d.polygon(q, fill=int(tone))
            d.line([q[4], q[5], q[0], q[1]], fill=int(min(255, tone + 62)), width=5)
            d.line([q[1], q[2], q[3], q[4]], fill=int(max(0, tone - 44)), width=5)
            d.line(hexa(.62) + hexa(.62)[:1], fill=int(tone - 22), width=3)
            r = H * .010
            for x, y in (hexa(1.0)[0], hexa(1.0)[1]):
                e.ellipse((x - r, y - r, x + r, y + r), fill=255)
    l = RT.grained(big.filter(F.GaussianBlur(1.2)).resize((size, size), Image.LANCZOS), (_grain(size), .8), (RT.noise((size, size), 40, seed), .4), (RT.noise((size, size), 3, seed + 1), .2))
    pin = pin.resize((size, size), Image.LANCZOS)
    _sheet['paving'] = Image.composite(RT.lit(RT.raised(pin, 1.0).point(lambda v: min(255, v + 30)), BRONZE), _old(l, seed, .45), pin).convert('RGBA')
    return _sheet['paving']


def chased(size=256, rows=4, seed=61):
    """beaten bronze with rows of spiders in low relief; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if 'chased' not in _sheet:
        S = 4
        m = Image.new('L', (size * S, size * S), 0)
        d = D.Draw(m)
        c = size * S / float(rows)
        for j in range(rows):
            for i in range(-1, rows + 1):
                x, y = (i + (.5 if j % 2 else 0) + .5) * c, (j + .5) * c
                _spider(d, x, y, c * .40, S, .95, 200)
            d.rectangle((0, j * c - 3, size * S, j * c + 3), fill=255)
        m = m.resize((size, size), Image.LANCZOS)
        l = Ch.add(RT.raised(m, 1.0), Image.new('L', (size, size), 6))
        l = l.point(lambda v: int(max(0, min(255, 132 + (v - 134) * .72))))
        l = RT.grained(l, (RT.noise((size, size), 48, seed), .5), (RT.noise((size, size), 7, seed + 2), .4), (RT.noise((size, size), 3, seed + 1), .2))
        _sheet['chased'] = RT.lit(l, BRONZE).convert('RGBA')
    return _sheet['chased']


def spun(size=256, seed=67, n=760):
    """silk wound close, thread over thread; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if 'spun' not in _sheet:
        rnd = random.Random(seed)
        S = 2
        W = size * S
        big = Image.new('L', (W, W), 104)
        d = D.Draw(big)
        for k in range(n):
            f = k / float(n)
            y, a, tone = rnd.uniform(0, W), rnd.gauss(0, .16) * W, 118 + 78 * f ** .8 + rnd.uniform(-24, 24)
            wide = rnd.choice((2, 2, 3, 4, 6, 9))
            b = rnd.uniform(-.05, .05) * W
            q = [(x * W / 8.0, y + a * math.sin(2 * math.pi * x / 8.0) * .16 + b * math.sin(4 * math.pi * x / 8.0)) for x in range(9)]
            for oy in (-W, 0, W):
                p = [(x, v + oy) for x, v in q]
                d.line([(x, v + wide) for x, v in p], fill=int(tone * .66), width=wide)
                d.line(p, fill=int(max(0, min(255, tone))), width=wide)
        l = big.resize((size, size), Image.LANCZOS)
        l = RT.grained(l, (RT.noise((size, size), 30, seed), .55), (RT.noise((size, size), 3, seed + 1), .14))
        _sheet['spun'] = RT.lit(l, SILK).convert('RGBA')
    return _sheet['spun']


def door(size=256, seed=71):
    """two legs of bronze that meet over a dark way in; a jewel hangs in the web that closes it"""
    Image, Ch, D, F = RT._pil()
    if 'door' in _sheet:
        return _sheet['door']
    S = 4
    n = size * S
    c = n / 2.0
    metal, deep, silk, gem = [Image.new('L', (n, n), 0) for _ in range(4)]
    d, e, f_, g_ = D.Draw(metal), D.Draw(deep), D.Draw(silk), D.Draw(gem)

    def arch(k, foot=1.02, top=.06):
        q = []
        for i in range(17):
            t = i / 16.0
            q.append((c - c * k * (math.cos(t * math.pi / 2) ** .55), n * (foot - (foot - top - (1 - k) * .42) * math.sin(t * math.pi / 2) ** 1.25)))
        return q + [(2 * c - x, y) for x, y in reversed(q[:-1])]
    d.polygon(arch(.98), fill=255)
    d.polygon(arch(.76), fill=0)
    e.polygon(arch(.76), fill=255)
    for s in (-1, 1):                                           # the joints of the legs
        for y in (.80, .52, .30):
            x = c + s * c * (.90 if y > .7 else .84 if y > .4 else .62)
            d.ellipse((x - n * .055, n * y - n * .040, x + n * .055, n * y + n * .040), fill=255)
        d.polygon([(c + s * c * .98, n), (c + s * c * .62, n), (c + s * c * .80, n * .86)], fill=255)
    m = (c, n * .56)
    rays = [2 * math.pi * i / 14 + .12 for i in range(14)]
    for a in rays:
        f_.line([m, (m[0] + math.cos(a) * n, m[1] + math.sin(a) * n)], fill=215, width=S)
    for r in (.13, .19, .26, .34, .43):
        for a, b in zip(rays, rays[1:] + [rays[0] + 2 * math.pi]):
            f_.line([(m[0] + math.cos(a + (b - a) * t) * n * r * (1 - .13 * math.sin(math.pi * t)), m[1] + math.sin(a + (b - a) * t) * n * r * (1 - .13 * math.sin(math.pi * t))) for t in (0, .25, .5, .75, 1)], fill=190, width=S)
    silk = Ch.multiply(silk, deep)
    w, h = n * .085, n * .135
    d.polygon([(c - w * 1.5, m[1]), (c, m[1] - h * 1.45), (c + w * 1.5, m[1]), (c, m[1] + h * 1.45)], fill=255)
    d.polygon([(c - w, m[1]), (c, m[1] - h), (c + w, m[1]), (c, m[1] + h)], fill=0)
    g_.polygon([(c - w, m[1]), (c, m[1] - h), (c + w, m[1]), (c, m[1] + h)], fill=255)
    metal, deep, silk, gem = [q.resize((size, size), Image.LANCZOS) for q in (metal, deep, silk, gem)]
    im = _sheet_wall(size)
    halo = Image.new('L', (size, size), 0)
    D.Draw(halo).ellipse((size * .22, size * .26, size * .78, size * .86), fill=150)
    halo = halo.filter(F.GaussianBlur(size * .10))
    inner = Image.composite(RT.lit(Image.new('L', (size, size), 92), TEAL), Image.new('RGB', (size, size), (7, 9, 18)), halo)
    im = Image.composite(inner, im, deep)
    im = Image.composite(RT.lit(RT.grained(Image.new('L', (size, size), 172), (RT.noise((size, size), 3, seed), .4)), SILK), im, silk.point(lambda v: int(v * .72)))
    b = Ch.add(RT.raised(metal, 1.8), RT.noise((size, size), 5, seed).point(lambda v: int(128 + (v - 128) * .4)), 1, -112)
    im = Image.composite(RT.lit(b, BRONZE), im, metal)
    face = Image.new('L', (size, size), 0)                      # four facets of the jewel
    d = D.Draw(face)
    x, y, w, h = size / 2.0, size * .56, size * .085, size * .135
    for q, v in (([(x - w, y), (x, y - h), (x, y)], 236), ([(x, y - h), (x + w, y), (x, y)], 196), ([(x - w, y), (x, y + h), (x, y)], 168), ([(x, y + h), (x + w, y), (x, y)], 122)):
        d.polygon(q, fill=v)
    _sheet['door'] = Image.composite(RT.lit(face, TEAL), im, gem).convert('RGBA')
    return _sheet['door']


def _sheet_wall(size):
    Image = RT._pil()[0]
    return stonework().convert('RGB').crop((0, 0, 384, 384)).resize((size, size), Image.LANCZOS)


def dais(size=512, seed=73):
    """a round floor: a great web of bronze, a ring and the spider in its middle in the player's colour"""
    Image, Ch, D, F = RT._pil()
    if 'dais' in _sheet:
        return _sheet['dais']
    S = 2
    n = size * S
    c = n / 2.0
    metal, share = Image.new('L', (n, n), 0), Image.new('L', (n, n), 0)
    d, e = D.Draw(metal), D.Draw(share)
    ring = lambda dr, r, w, f=255: dr.ellipse((c - r * c, c - r * c, c + r * c, c + r * c), outline=f, width=int(w * c))
    at = lambda r, a: (c + math.cos(a) * r * c, c + math.sin(a) * r * c)
    ring(e, .93, .12)
    ring(d, .97, .032)
    ring(d, .825, .024)
    rays = [2 * math.pi * i / 16 for i in range(16)]
    for a in rays:
        d.line([at(.30, a), at(.82, a)], fill=255, width=int(.014 * c))
        d.polygon([at(.89, a - .075), at(.845, a), at(.89, a + .075), at(.935, a)], fill=255)
    for r in (.42, .55, .68):
        for a, b in zip(rays, rays[1:] + [2 * math.pi]):
            d.line([at(r * (1 - .09 * math.sin(math.pi * t)), a + (b - a) * t) for t in (0, .2, .4, .6, .8, 1)], fill=255, width=int(.011 * c))
    e.ellipse((c - .285 * c, c - .285 * c, c + .285 * c, c + .285 * c), fill=255)
    ring(d, .30, .028)
    _spider(d, c, c - .01 * c, .235 * c, S)
    metal, share = [m.resize((size, size), Image.LANCZOS) for m in (metal, share)]
    share = Ch.subtract(share, metal)
    base = paving().convert('L').resize((size // 3 + 1, size // 3 + 1), Image.LANCZOS)
    l = Image.new('L', (size, size))
    for i in range(3):
        for j in range(3):
            l.paste(base, (i * size // 3, j * size // 3))
    l = RT.grained(l.point(lambda v: min(255, int(v * 1.12) + 12)), (RT.noise((size, size), 60, seed), .4))
    im = _old(l, seed, .4)
    lum = RT.grained(Image.new('L', (size, size), 132), (RT.noise((size, size), 30, 7), .7), (RT.noise((size, size), 4, 8), .3))
    im = Image.composite(RT.lit(lum, CLOTH), im, share)
    g = RT.grained(RT.raised(metal, 1.3).point(lambda v: min(255, v + 26)), (RT.noise((size, size), 24, 5), .5), (RT.noise((size, size), 3, 6), .2))
    im = Image.composite(RT.lit(g, BRONZE), im, metal)
    shade = Ch.subtract(metal.filter(F.GaussianBlur(3)), metal).point(lambda v: int(v * .5))
    _sheet['dais'] = P.dyed(im, share.point(lambda v: int(v * .95)), Ch.subtract(lum, shade), 1.45)
    return _sheet['dais']


def cobweb(size=256, seed=3, rays=13, turns=13, strong=.70):
    """a web over the ground: fine threads, torn towards its edge, dust in its middle; white with an alpha"""
    Image, Ch, D, F = RT._pil()
    if 'cobweb' in _sheet:
        return _sheet['cobweb']
    rnd, S = random.Random(seed), size * 4
    im = Image.new('L', (S, S), 0)
    d = D.Draw(im)
    c = S / 2.0
    degs = [2 * math.pi * (i + rnd.uniform(-.24, .24)) / rays for i in range(rays)]
    long = [rnd.uniform(.74, 1.0) for _ in degs]
    P_ = lambda a, r: (c + math.cos(a) * r * c, c + math.sin(a) * r * c)
    for a, l in zip(degs, long):
        b = rnd.uniform(-.05, .05)
        d.line([P_(a + b * t * t, l * t) for t in (0, .25, .5, .75, 1)], fill=225, width=int(S / 210))
    for k in range(1, turns + 1):
        r = .95 * (k / float(turns)) ** 1.1
        for i, (a, l) in enumerate(zip(degs, long)):
            b, m = (degs[i + 1], long[i + 1]) if i + 1 < rays else (degs[0] + 2 * math.pi, long[0])
            if r > min(l, m) or rnd.random() < .05 + .30 * max(0, r - .55):
                continue
            r1, sag = r * rnd.uniform(.985, 1.015), rnd.uniform(.10, .20)
            d.line([P_(a + (b - a) * f, (r + (r1 - r) * f) * (1 - sag * math.sin(math.pi * f))) for f in (0, .2, .4, .6, .8, 1)], fill=int(rnd.uniform(120, 215)), width=int(S / rnd.uniform(290, 460)))
    for _ in range(30):                                         # loose threads
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(.15, .85)
        d.line([P_(a, r), P_(a + rnd.uniform(-.7, .7), r * rnd.uniform(.5, 1.1))], fill=int(rnd.uniform(70, 130)), width=int(S / 460))
    im = im.resize((size, size), Image.LANCZOS)
    veil = im.filter(F.GaussianBlur(size / 22.0)).point(lambda v: min(255, int(v * 1.15)))
    dust = RT.noise((size, size), 11, seed, 60).point(lambda v: max(0, min(255, int(128 + (v - 128) * 1.6))))
    a = Ch.lighter(im, Ch.multiply(veil, dust)).point(lambda v: int(v * strong))
    out = RT.lit(im.point(lambda v: 150 + v // 3), SILK).convert('RGBA')
    out.putalpha(a)
    _sheet['cobweb'] = out
    return out


def sail(size=256, seed=83, rays=10):
    """a sheet of silk that hangs from one point (the middle of the upper edge): threads of many strengths run from there to its
    lower edge, a skin of silk between them with holes worn in it; white with an alpha"""
    Image, Ch, D, F = RT._pil()
    if 'sail' in _sheet:
        return _sheet['sail']
    rnd, S = random.Random(seed), size * 3
    line, body, gap = Image.new('L', (S, S), 0), Image.new('L', (S, S), 0), Image.new('L', (S, S), 0)
    d, e, o = D.Draw(line), D.Draw(body), D.Draw(gap)
    xs = [S * min(1.0, max(0.0, (i + (rnd.uniform(-.32, .32) if 0 < i < rays - 1 else 0)) / float(rays - 1))) for i in range(rays)]
    sway = [rnd.uniform(-.05, .05) if 0 < i < rays - 1 else 0.0 for i in range(rays)]
    at = lambda i, f: (S / 2.0 + (xs[i] - S / 2.0) * f + S * sway[i] * math.sin(math.pi * f), S * f)
    between = lambda i, t, k, s: tuple(p + (q - p) * t for p, q in zip(at(i, k - s * math.sin(math.pi * t)), at(i + 1, k - s * math.sin(math.pi * t))))
    for i in range(rays - 1):                                   # the skin between two threads ends in a bow
        low = rnd.uniform(.72, .93)
        q = [at(i, f / 12.0) for f in range(13)] + [between(i, t / 8.0, 1.0, 1 - low) for t in range(1, 8)] + [at(i + 1, 1 - f / 12.0) for f in range(13)]
        e.polygon(q, fill=int(rnd.uniform(96, 190)))
        for _ in range(3):                                      # holes
            k, t = rnd.uniform(.40, .90), rnd.uniform(.25, .75)
            x, y = between(i, t, k, .03)
            w, z = abs(xs[i + 1] - xs[i]) * k * rnd.uniform(.12, .30), S * rnd.uniform(.02, .06)
            o.polygon([(x + w * math.cos(j * .9) * rnd.uniform(.7, 1.2), y + z * math.sin(j * .9) * rnd.uniform(.7, 1.2)) for j in range(7)], fill=255)
        k = .10
        while k < low:                                          # threads across
            s = rnd.uniform(.015, .05)
            d.line([between(i, t / 6.0, k, s) for t in range(7)], fill=int(rnd.uniform(70, 190)), width=int(S / 360))
            k += rnd.uniform(.03, .11)
    for i in range(rays):
        d.line([at(i, f / 12.0) for f in range(13)], fill=235 if i in (0, rays - 1) else int(rnd.uniform(130, 225)), width=int(S / (120 if i in (0, rays - 1) else rnd.uniform(170, 330))))
    line, body, gap = [m.resize((size, size), Image.LANCZOS) for m in (line, body, gap)]
    fade = Image.linear_gradient('L').resize((size, size)).point(lambda v: 250 - int(v * .42))
    worn = RT.noise((size, size), 15, seed, 60).point(lambda v: max(0, min(255, int(168 + (v - 128) * 2.4))))
    body = Ch.multiply(body, Ch.invert(gap.filter(F.GaussianBlur(1.0))))
    a = Ch.lighter(line, Ch.multiply(Ch.multiply(body.filter(F.GaussianBlur(1.0)), worn).point(lambda v: min(255, int(v * 1.6))), fade))
    l = RT.grained(line.point(lambda v: 134 + int(v * .38)), (RT.noise((size, size), 18, seed + 1, 60), .5))
    out = RT.lit(l, SILK).convert('RGBA')
    out.putalpha(a)
    _sheet['sail'] = out
    return out


def eggshell(size=128, seed=89):
    """the skin of an egg, thin enough to see the light of what grows in it (the player's colour), dark veins; u round it, v from
    its top down"""
    Image, Ch, D, F = RT._pil()
    if 'egg' in _sheet:
        return _sheet['egg']
    rnd, S = random.Random(seed), 4
    n = size * S
    vein = Image.new('L', (n, n), 0)
    d = D.Draw(vein)

    def grow(x, y, a, w, left):
        for _ in range(left):
            q = (x + math.cos(a) * n * .028, y + math.sin(a) * n * .028)
            for ox in (-n, 0, n):
                d.line([(x + ox, y), (q[0] + ox, q[1])], fill=255, width=max(1, int(w)))
            x, y, a, w = q[0], q[1], a + rnd.gauss(0, .24) + (-math.pi / 2 - a) * .06, w * .955
            if rnd.random() < .16 and w > 2.2:
                grow(x, y, a + rnd.choice((-1, 1)) * rnd.uniform(.5, .9), w * .62, int(left * .55))
    for i in range(6):
        grow((i + rnd.uniform(.2, .8)) * n / 6.0, n * 1.0, -math.pi / 2 + rnd.uniform(-.3, .3), n * .016, 30)
    vein = vein.resize((size, size), Image.LANCZOS)
    line = [(0, 238), (.12, 226), (.34, 196), (.58, 158), (.78, 112), (.92, 66), (1, 40)]
    l = RT.upright(size, line).resize((size, size))
    l = RT.grained(l, (RT.noise((size, size), 14, seed, 60), .45), (RT.noise((size, size), 3, seed + 1, 60), .16))
    freckle = RT.noise((size, size), 5, seed + 4, 70).point(lambda v: 60 if v > 186 else 0)
    l = Ch.subtract(l, freckle)
    l = Ch.subtract(l, vein.filter(F.GaussianBlur(.6)).point(lambda v: int(v * .34)))
    im = RT.lit(l, EGG)
    glow_ = RT.upright(size, [(0, 0), (.22, 20), (.45, 150), (.62, 205), (.80, 120), (1, 20)]).resize((size, size))
    glow_ = Ch.multiply(glow_, RT.noise((size, size), 32, seed + 2, 60).point(lambda v: max(0, min(255, int(168 + (v - 128) * 1.5)))))
    glow_ = Ch.subtract(glow_, vein.point(lambda v: int(v * .8)))
    _sheet['egg'] = P.dyed(im, glow_.point(lambda v: int(v * .78)), l.point(lambda v: min(255, v + 70)), 1.45)
    return _sheet['egg']


def ingot(size=64, seed=97):
    """plain old bronze, for idols"""
    Image = RT._pil()[0]
    l = RT.grained(Image.new('L', (size, size), 142), (RT.noise((size, size), 3, seed, 60), .34), (RT.noise((size, size), 9, seed + 1, 60), .50), (RT.noise((size, size), 32, seed + 2, 60), .4))
    return RT.lit(l, BRONZE).convert('RGBA')


def aura(size=64):
    """the light of the swarm: a soft round glow on black"""
    Image = RT._pil()[0]
    l = Image.new('L', (size, size))
    c = (size - 1) / 2.0
    l.putdata([int(255 * max(0.0, 1 - math.hypot(x - c, y - c) / c) ** 1.9) for y in range(size) for x in range(size)])
    return RT.lit(l, [(0, (0, 0, 0)), (90, (4, 58, 60)), (170, (28, 140, 134)), (255, (150, 235, 220))]).convert('RGBA')


# --------------------------------------------------------------------------- dressing the meshes of the map
SOUNDS = ('SNDxDNBL',)
# how much of the model one repeat of a picture covers; None: it lies once over a face
TILES = {'wall': 170.0, 'paving': 84.0, 'rock': 150.0, 'planks': 58.0, 'chased': 74.0, 'ingot': 52.0, 'carapace': 84.0, 'spun': 46.0, 'earth': 70.0, 'bark': 46.0,
         'door': None, 'banner': None, 'dais': None, 'rings': None}
# the pictures all buildings share: how they are made, does the player's colour show through them, file name
SHARED = {'trim': (lambda: sheet().im, True, 'Trim'), 'wall': (lambda: stonework(), False, 'Wall'), 'paving': (lambda: paving(), False, 'Paving'),
          'rock': (lambda: RI.rock(ROCK, n=4, deep=.75, grain=1.0), False, 'Rock'), 'planks': (lambda: RI.boards(OLDWOOD), False, 'Planks'), 'chased': (lambda: chased(), False, 'Chased'),
          'carapace': (lambda: carapace(), True, 'Carapace'), 'spun': (lambda: spun(), False, 'Spun'), 'earth': (lambda: RI.earth(EARTH), False, 'Earth'),
          'bark': (lambda: RI.bark(OLDWOOD), False, 'Bark'), 'rings': (lambda: RI.rings(OLDWOOD), False, 'Rings'), 'door': (lambda: door(), False, 'Door'),
          'banner': (lambda: RI.banner(CLOTH, BRONZE, sign='spider'), True, 'Banner'), 'dais': (lambda: dais(), True, 'Dais'),
          'ingot': (lambda: ingot(), False, 'Ingot'), 'aura': (lambda: aura(), False, 'Aura'), 'cobweb': (lambda: cobweb(), False, 'Cobweb'), 'sail': (lambda: sail(), False, 'Sail'), 'egg': (lambda: eggshell(), True, 'EggShell')}
STAND = {'Nesthold': 'Stand Upgrade Second', 'Tunnelnetwork': 'Stand 1', 'Trove3': 'Stand 1'}
FRONT = -36.0                                                   # where the great door of the nest looks
_hd = {}


def hd(name):
    if name not in _hd:
        _hd[name] = K.HD(name + '.mdx')
    return _hd[name]


def geo(model, *parts):
    """some parts of a building of the map as they stand there"""
    return posed(hd(model), parts, STAND.get(model, 'Stand'), .3)


BANDS = ((4.5, 'bronze'), (12, 'pale'), (24, 'webs'), (46, 'legion'))
STONE_ = style('wall', 'paving', 'wall', 'plain', BANDS, 'plain', rib=0, ribs='bronze', plain='wall')
SHELL_ = style('plates', 'paving', 'plates', 'plain', ((5, 'bronze'), (11, 'pale')), 'plain', steep=.12, ribs='bronze', plain='wall')
def BACK(c):
    """the back of a beetle: its plates run over the whole dome"""
    return ('plates', 'fit') if c.round and c.area > 700 else SHELL_(c)


STEPS = style('pale', 'paving', 'pale', 'plain', ((40, 'pale'),), 'pale', rib=0, ribs='pale', plain='pale')
PLAIN = only('plain', 'even')
WORN = only('pale', 'even')
GEM = only('crystal')
RAW = only('rock')
HORN = only('horn', 'even')
LIMB = only('shell', 'even')
SPUN = only('spun')
FLOOR = only('paving')
WALL = only('wall')


def METAL(c):
    """bronze: chased where there is room for it"""
    return 'chased' if c.area > 420 and min(c.tall + 1, c.wide + 1) > 16 and c.thin > 8 else ('bronze', 'even')


def DOOR(c):
    """a door with its frame: one picture over all of it"""
    return 'door' if c.tall > 14 and c.up < .75 else ('bronze', 'even')


DOOR.crease = 179.0


class Hive(Mason):
    """a building in the dress of the race"""
    tiles, shared = TILES, SHARED

    def __init__(self, name, spots_, box, camera, motes_=(), **kw):
        Mason.__init__(self, DIR, name, spots_, box, camera, SOUNDS, motes_, **kw)
        self.veil = dict(more=.2, amount=.60, tol=.075, least=11.0, most=64.0)
        self.dark = (5, 7, 18)
        self.steps = STEPS

    def sheet(self):
        return sheet()


def motes(name, c, wide, rate, colours=((.35, 1.0, .85), (.2, .85, .8), (.1, .45, .5)), rise=22.0, life=3.0, size=(3.0, 6.0, 2.0)):
    return dict(name=name, picture='Textures\\GenericGlow2b.blp', at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=26.0,
                colours=colours, alpha=(0, 200, 0), flags=0x8000)


def glow(h, name, c, r, on=0, t0=.86, ms=2600, low=.86, high=1.12):
    """a light of the swarm that faces the eye"""
    shine(h, name, c, r, on, 'aura', t0, ms, low, high)


# --------------------------------------------------------------------------- things that lie about
def middle(g):
    return [(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in range(3)]


def thinned(g, n=None, crease=48.0):
    """a rough thing, a rock or a limb, of n triangles: its facets and its picture's layout are gone, its edges are found anew, and
    of faces that lie back to back only the outer one stays"""
    import rf_lod
    ids, P_, T, both = {}, [], [], {}
    c0 = middle(g)
    at = [ids.setdefault(tuple(round(c * 50) for c in p), len(ids)) for p in g.P]
    for i, p in zip(at, g.P):
        if i == len(P_):
            P_.append(p)
    for t in g.T:
        a, b, c = [g.P[i] for i in t]
        up = tuple(sum(g.N[i][k] for i in t) for k in range(3))
        t = [at[i] for i in t]
        if len(set(t)) < 3:
            continue
        n_ = KB.cross(VK.sub(b, a), VK.sub(c, a))
        if KB.dot(n_, up) < 0:
            t, n_ = t[::-1], tuple(-k for k in n_)
        out = KB.dot(n_, VK.sub(VK.mix(VK.mix(a, b, .5), c, 1 / 3.0), c0))
        k = tuple(sorted(t))
        if k not in both or both[k][0] < out:
            both[k] = (out, tuple(t))
    T = [t for _, t in both.values()]
    m = F_.part(P_, [(0.0, 0.0)] * len(P_), T, {0: 1.0}, 180)
    if n and n < len(m.T):
        m = rf_lod.lighter(m, n, 0.0)
    return F_.part(m.P, m.UV, m.T, {0: 1.0}, crease)


def limb(h, W, g, band, k=1.0, crease=80.0):
    """a leg that leaves the middle, one band along it: its back wears the upper edge of the band, its belly the lower one"""
    far = max(g.P, key=lambda p: math.hypot(p[0], p[1]))
    l = math.hypot(far[0], far[1])
    e = (far[0] / l, far[1] / l)
    r = [p[0] * e[0] + p[1] * e[1] for p in g.P]
    r0, step = min(r), (max(r) - min(r)) / 7.0 + 1e-6
    bins = [[p[2] for p, q in zip(g.P, r) if abs(q - r0 - step * i) < step * .75] for i in range(8)]
    mid = [(min(b) + max(b)) / 2 if b else None for b in bins]
    for i in range(8):
        mid[i] = mid[i] if mid[i] is not None else mid[i - 1]
    size = [0.0]
    for a, b in zip(mid, mid[1:]):
        size.append(size[-1] + math.hypot(step, b - a))
    top, high, m = h.sheet().rows[band]
    UV = []
    for p, q in zip(g.P, r):
        f = min(6.999, max(0.0, (q - r0) / step))
        i = int(f)
        z = mid[i] + (mid[i + 1] - mid[i]) * (f - i)
        a = abs(math.atan2(-p[0] * e[1] + p[1] * e[0], p[2] - z)) / math.pi
        UV.append(((size[i] + (size[i + 1] - size[i]) * (f - i)) * high / (18.0 * k) / W_, (top + 1 + (high - 2) * a) / W_))
    h.put(F_.part(g.P, UV, g.T, W, crease), 'trim', W)


def back(h, W, g, band, n, crease=80.0):
    """a body that lies along x under rings of plates that go round it: n of them in a ring, their tips look to its rear"""
    y, z = [sum(p[k] for p in g.P) / len(g.P) for k in (1, 2)]
    lo, hi = min(p[0] for p in g.P), max(p[0] for p in g.P)
    top, high, m = h.sheet().rows[band]
    P_, UV, T = [], [], []
    for t in g.T:
        a = [math.atan2(g.P[i][1] - y, g.P[i][2] - z) / (2 * math.pi) for i in t]
        a = [q - round(q - a[0]) for q in a]
        for i, q in zip(t, a):
            P_.append(g.P[i])
            UV.append((q * n / float(m), (top + 1 + (high - 2) * (hi - g.P[i][0]) / (hi - lo)) / W_))
        T.append((len(P_) - 3, len(P_) - 2, len(P_) - 1))
    h.put(F_.part(P_, UV, T, W, crease), 'trim', W)


def standing(g):
    """a mesh moved so that the middle of its foot is at 0, 0, 0"""
    x, y, _ = middle(g)
    return moved(g, 1.0, (-x, -y, -min(p[2] for p in g.P)))


def webbing(h, c, r, W, dome=9.0, turn=0.0):
    """a web over the ground or over a roof"""
    h.put(disc(c, r, 18, dome, W, turn), 'cobweb', W, filter_=2, flags=0x10)


def sheetof(h, W, top, a, b, belly=(0.0, 0.0, -6.0), rows=5, n=4):
    """a sail of silk between three points: it hangs from `top`, its lower edge runs from a to b; belly: how its middle sags"""
    P_, UV, T = [], [], []
    for j in range(rows + 1):
        f = j / float(rows)
        for i in range(n + 1):
            u = i / float(n)
            s = math.sin(math.pi * f * .92) * (.45 + .55 * math.sin(math.pi * u))
            low = tuple(x + (y - x) * u for x, y in zip(a, b))
            P_.append(tuple(t + (q - t) * f + k * s for t, q, k in zip(top, low, belly)))
            UV.append((.5 + (u - .5) * f * .996, .002 + .996 * f))
    for j in range(rows):
        for i in range(n):
            q = j * (n + 1) + i
            T += [(q, q + n + 1, q + n + 2)] + ([(q, q + n + 2, q + 1)] if j else [])
    h.put(F_.part(P_, UV, T, W, 80), 'sail', W, filter_=2, flags=0x10)


def strand(h, W, a, b, r=.9, sag=6.0, n=6):
    """a thick thread between two points"""
    path = [add(VK.mix(a, b, i / float(n)), UP, -4 * sag * (i / float(n)) * (1 - i / float(n))) for i in range(n + 1)]
    long = math.dist(a, b)
    ring = [(r * math.cos(2 * math.pi * k / 4), r * math.sin(2 * math.pi * k / 4)) for k in range(5)]
    h.put(F_.sweep(path, lambda f: ring, lambda f, q: (q * .5, f * long / 46.0), W, crease=80.0), 'spun', W)


def egg_geo(high, r, lean=0.0, n=10, m=7):
    """one egg, its thick end below; it leans along x"""
    rows, uv = [], []
    for j in range(m + 1):
        t = math.pi * (.015 + .985 * j / m)
        z = high * (.5 - .5 * math.cos(t))
        w = r * math.sin(t) * (1.0 + .20 * math.cos(t))
        rows.append([(w * math.cos(2 * math.pi * i / n) + lean * z * z / high, w * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)])
        uv.append([(i / float(n), .995 - .99 * j / float(m)) for i in range(n + 1)])
    return VK.loft(rows, uv, {0: 1.0}, 80)


def eggs(h, c, size, W, n=6, turn=0.0, seed=1, fine=(8, 5)):
    """a clutch of eggs round c, the tallest in the middle `size` high, silk under them"""
    rnd = random.Random(seed)
    webbing(h, add(c, UP, .8), size * 1.15, W, size * .22, turn)
    for i in range(n):
        ring = 0 if i == 0 else 1 if i < 6 else 2
        d = turn + (0 if i == 0 else 72 * i + rnd.uniform(-10, 10) + ring * 30)
        far = (0, .42, .74)[ring] * size * rnd.uniform(.92, 1.08)
        s = size * (1.0 if i == 0 else (.72, .74, .56)[ring] * rnd.uniform(.86, 1.1))
        at = (c[0] + math.cos(math.radians(d)) * far, c[1] + math.sin(math.radians(d)) * far, c[2] - s * .05)
        h.put(moved(egg_geo(s, s * .36, .05 if i == 0 else .26, *fine), 1.0, at, d), 'egg', W)


def cocoon(h, c, high, r, W, lean=(0.0, 0.0), n=9, m=7, hang=False):
    """what the brood keeps for later; hang: c is where it hangs from"""
    rows, uv = [], []
    foot = c[2] - high if hang else c[2]
    for j in range(m + 1):
        f = j / float(m)
        w = r * math.sin(math.pi * (.05 + .90 * f)) ** .72 * (1.0 - .24 * f) * (1 + .05 * math.sin(9 * f))
        rows.append([(c[0] + lean[0] * f * high + w * math.cos(2 * math.pi * i / n), c[1] + lean[1] * f * high + w * math.sin(2 * math.pi * i / n), foot + f * high) for i in range(n + 1)])
        uv.append([(i / float(n) * max(1, round(2 * math.pi * r / 46.0)), -f * high / 46.0) for i in range(n + 1)])
    h.put(VK.loft(rows, uv, W, 80), 'spun', W)


def hung(h, W, c, high, r, drop=9.0):
    """something spun into silk that hangs from c on a thread"""
    strand(h, W, c, (c[0], c[1], c[2] - drop - 3), .7, 0, 2)
    cocoon(h, (c[0], c[1], c[2] - drop), high, r, W, n=8, m=6, hang=True)


def plinth(h, W, rows, turn=0.0, tris=None):
    """square steps round the middle, laid with slabs: rows [(half the width, height)] from the foot up; the last one is its floor"""
    line = [(rows[0][0], rows[0][1])]
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        line += [(r0 - 2, z1), (r1, z1)]
    P_, T = [], []
    a = math.radians(turn)
    for (r0, z0), (r1, z1) in zip(line, line[1:]):
        i = len(P_)
        for r, z in ((r0, z0), (r1, z1)):
            for k in range(5):
                b = a + math.pi / 4 + math.pi / 2 * k
                P_.append((r * 1.41421 * math.cos(b), r * 1.41421 * math.sin(b), z))
        for k in range(4):
            T += [(i + k, i + k + 1, i + k + 6), (i + k, i + k + 6, i + k + 5)]
    i, (r, z) = len(P_), line[-1]
    P_ += [(r * 1.41421 * math.cos(a + math.pi / 4 + math.pi / 2 * k), r * 1.41421 * math.sin(a + math.pi / 4 + math.pi / 2 * k), z) for k in range(4)]
    T += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    h.wear(F_.part(P_, [(0.0, 0.0)] * len(P_), T, W, 30), STONE_, W, tris)


def bale(h, W, c, long, r, deg, n=10, team=False):
    """a roll of silk that lies in the direction deg; team: a bolt of cloth in the player's colour round it"""
    d = (math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0.0)
    skin = 'cloth' if team else 'spun|'
    lathe(h, W, [(0, 0), (r * .34, 0), (r * .34, long * .03), (r * .94, long * .03), (r, long * .10), (r, long * .90), (r * .94, long * .97), (r * .34, long * .97), (r * .34, long), (0, long)],
          ['bronze', 'bronze', 'spun', 'spun|', skin, 'spun|', 'spun', 'bronze', 'bronze'], n, how=_beam((c[0] - d[0] * long / 2, c[1] - d[1] * long / 2, c[2] + r), d))


def claw(h, W, path, r0, r1, band='horn', n=6, seg=9, flat_=1.0, rings=()):
    """a horn or a leg along a line of points, r0 thick at its root and r1 at its tip; rings: where bronze holds it (0 .. 1)"""
    line = F_.even(F_.curve(path, 6), seg)
    chord, mid = VK.sub(line[-1], line[0]), VK.sub(line[seg // 2], VK.mix(line[0], line[-1], .5))
    up = KB.cross(chord, mid)                                   # square to the plane it bends in: its back is where it bulges
    up = KB.unit(up if KB.dot(up, up) > 1e-3 else KB.cross(chord, (0.0, 0.0, 1.0) if abs(chord[2]) < max(abs(chord[0]), abs(chord[1])) else (1.0, 0.0, 0.0)))
    if KB.dot(KB.cross(VK.sub(line[seg // 2 + 1], line[seg // 2]), up), mid) < 0:
        up = tuple(-q for q in up)
    long = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
    top, high, m = h.sheet().rows[band]
    k = high / (2.6 * r0) / W_                                  # as long as it is wide
    thick = lambda f: r0 + (r1 - r0) * f ** .85
    ring = lambda f: [(-thick(f) * math.cos(2 * math.pi * i / n), thick(f) * flat_ * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    h.put(F_.sweep(line, ring, lambda f, q: (f * long * k, (top + 1 + (high - 2) * abs(2 * q - 1)) / W_), W, up, crease=70.0), 'trim', W)
    for f in rings:
        i = int(f * seg)
        a, b = line[i], line[min(seg, i + 1)]
        p = VK.mix(a, b, f * seg - i)
        t = thick(f)
        lathe(h, W, [(t * .9, -t * .42), (t * 1.30, -t * .36), (t * 1.30, t * .36), (t * .9, t * .42)], ['gold'] * 3, 8, how=_beam(p, VK.sub(b, a)))


def crystal(h, W, c, high, r, lean=(0.0, 0.0), turn=0.0, n=5):
    """a crystal that grows out of the ground"""
    d = KB.unit((lean[0], lean[1], 1.0))
    lathe(h, W, [(r * .62, -high * .10), (r, high * .30), (r * .86, high * .62), (0, high)], ['crystal'] * 3, n, phase=math.radians(turn), how=_beam(c, d))


def gems(h, W, c, size, seed=1, n=5):
    """a handful of crystals"""
    rnd = random.Random(seed)
    crystal(h, W, c, size, size * .17, (rnd.uniform(-.1, .1), rnd.uniform(-.1, .1)))
    for i in range(1, n):
        d = 2 * math.pi * i / (n - 1.0) + rnd.uniform(-.3, .3)
        s = size * rnd.uniform(.42, .74)
        crystal(h, W, (c[0] + math.cos(d) * size * .17, c[1] + math.sin(d) * size * .17, c[2]), s, s * .20, (math.cos(d) * rnd.uniform(.3, .6), math.sin(d) * rnd.uniform(.3, .6)), 50 * i)


MUSH = {'blue': (69, CAP), 'low': (71, FUNGUS), 'lone': (74, FUNGUS), 'flat': (75, FUNGUS)}


def mushrooms(h, c, size, W, kind='blue', turn=0.0, tris=330):
    i, ramp = MUSH[kind]
    g = geo('Nesthold', i)
    tag = 'mush' + kind
    if tag not in h.pics:
        if tag not in _sheet:
            import vd_clay as C
            z1 = max(p[2] for p in g.P)

            def spots(p, n):                                    # pale freckles on the caps, gills dark below them
                s = C.noise(p[0] * .22, p[1] * .22, p[2] * .22)
                return (.26 * max(0.0, min(1.0, (s - .60) * 9)) if n[2] > .1 else 0.0) - (.20 if n[2] < -.45 else 0.0) + .10 * (p[2] / z1 - .6)
            _sheet[tag] = K.bake([g], ramp, 128, 4, form=1.2, grain=.12, far=.2, level=.54, bands=spots)[0]
        h.pic(tag, _sheet[tag], False, 'Mushroom_' + kind)
    g = standing(g)
    return h.put(moved(g, size / max(p[2] for p in g.P), c, turn), tag, W, tris)


def lamp(h, c, s, W, turn=0.0):
    """one of the small obelisks of the nest, crystals behind its windows"""
    g = moved(standing(geo('Nesthold', 9)), s, c, turn - FRONT)
    z = c[2]
    h.sort(g, lambda p: GEM if len(p.T) == 28 else WORN if len(p.T) == 10 else BODY, W)


def BODY(c):
    """the shaft of an obelisk: stone between edges of bronze"""
    return ('plain', 'even') if c.area > 60 * .2 and c.thin > 3.2 else ('bronze', 'even')


def rug(h, W, c, r, n=20):
    """the round floor with the great web"""
    rim = [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2]) for i in range(n)]
    uv = [(.5 + .497 * math.cos(2 * math.pi * i / n), .5 - .497 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    h.put(F_.part([tuple(c)] + rim, [(.5, .5)] + uv, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], W, 80), 'dais', W)


def on_wall(g, deg, v, z, c):
    """the place on a leaning wall that looks towards deg: v to its left, z high"""
    a = math.radians(deg)
    p = (c[0] - math.sin(a) * v, c[1] + math.cos(a) * v)
    r = reach(g, deg, z, p)
    return p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, z


def hang(h, W, g, deg, v, z, wide, high, c, belly=1.5):
    """a banner on a leaning wall"""
    a = math.radians(deg)
    n = (math.cos(a), math.sin(a), 0.0)
    p, q = on_wall(g, deg, v, z, c), on_wall(g, deg, v, z - high, c)
    lean = KB.dot(VK.sub(q, p), n)
    p = add(p, n, 2.2)
    cloth(h, W, p, wide, high, deg, belly, lean=lean)
    s = (-math.sin(a), math.cos(a), 0.0)
    beam(h, W, add(p, s, -wide * .58), add(p, s, wide * .58), 2.6, 2.6, 'bronze')


def pane(h, W, g, deg, v, z0, z1, wide, c, k=0, off=.9):
    """a tall window that glows, set on a leaning wall between two ribs"""
    top, high, n = sheet().rows['slits']
    a = math.radians(deg)
    m, s = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
    P_ = []
    for z in (z0, z1):
        p = add(on_wall(g, deg, v, z, c), m, off)
        P_ += [add(p, s, -wide / 2), add(p, s, wide / 2)]
    u0, u1, v0, v1 = (k + .02) / n, (k + .98) / n, (top + high - 1) / W_, (top + 1) / W_
    h.put(F_.part(P_, [(u0, v0), (u1, v0), (u0, v1), (u1, v1)], [(0, 1, 3), (0, 3, 2)], W, 20), 'trim', W)


# --------------------------------------------------------------------------- the halls
WALLS, LAMPS, CORNERS = (63, 64, 65, 66, 67), (13, 14, 15, 16), (9, 10, 11, 12)


def STOREY(p):
    """the pieces of a storey of a step pyramid: walls, doors, floor, steps, plinth - the rest is bronze"""
    n, (x, y, z) = len(p.T), size_of(p)
    if n <= 4 and z > 14:
        return WALL
    if n == 14 and z > 14:
        return DOOR
    if n == 2:
        return FLOOR
    if n == 82:
        return STEPS
    if n == 10:
        return STONE_
    return METAL if n > 100 else TRIM


TRIM = only('bronze', 'even')


def RAMPART(p):
    """a long wall: stone, pale coping, bronze where it is bound"""
    n, (x, y, z) = len(p.T), size_of(p)
    if n <= 4 and z > 14:
        return WALL
    if n == 2 or n == 14 and z > 14:
        return FLOOR if n == 2 else METAL
    return STONE_ if n == 10 else METAL if n > 100 else TRIM


def nest(tiers=3):
    """the step pyramid of the spider lords: each tier builds the next storeys on it"""
    S = .92
    h = Hive('SpiderNest', RH.spots(268, (70, 60, 60), (70, -60, 60), (-70, 60, 90), (190, 0, 0)), (-150, -150, 0, 150, 150, 220),
             ((700, -250, 430), (0, 0, 96), 30), [motes('Motes', (0, 0, 60), 110, 9)], tiers=tiers)
    x, y, _ = middle(hd('Nesthold').part(0).geo)
    G = lambda i: moved(geo('Nesthold', i), S, (-x * S, -y * S, 0))
    O = (0.0, 0.0, 0.0)
    base, second = above(G(0)), above(G(8))
    W = h.part('Base', O, 'out', .02, .34, high=100, late=.55)
    h.sort(base, lambda p: None if len(p.T) == 82 and KB.dot(tuple(sum(q) for q in p.at), (math.cos(math.radians(FRONT)), math.sin(math.radians(FRONT)), 0)) > 0 else STOREY(p), W, 1300)
    r = reach(base, FRONT, 14, O)
    flight(h, W, on(FRONT, r - 14, 26.6), FRONT, 74, 27, 46, 5, 9)
    for s in (-1, 1):
        lamp(h, on(FRONT, r + 26, 0, s * 49), .92, W, FRONT)
        hang(h, W, base, FRONT, s * 60, 104, 25, 62, O)
        for d in (90, 180, 270):
            pane(h, W, base, FRONT + d, s * 58, 30, 104, 33, O, d // 90)
    U = h.part('Second', O, 'out', .30, .56, high=170, late=.36)
    h.sort(second, STOREY, U, 760)
    rug(h, U, (0, 0, 187 * S + .7), 53)
    for d in range(4):
        for s in (-1, 1):
            pane(h, U, second, FRONT + 90 * d, s * 36, 124, 168, 20, O, d)
    for i in LAMPS:
        g = G(i)
        lamp(h, tuple(middle(g)[:2]) + (min(p[2] for p in g.P),), S * 1.08, h.part('Lamp%d' % i, O, 'out', .54, .66, high=150, late=.20), FRONT)
    Y = h.part('Walls', O, 'out', .40, .62, high=60, late=.48)
    for i in WALLS:
        h.sort(above(G(i)), RAMPART, Y, 420)
    mushrooms(h, on(22, 196), 40, Y, 'blue', 20)
    mushrooms(h, on(-92, 206), 34, Y, 'low', 60)
    eggs(h, on(3, 206), 34, Y, 6, 40, 1)
    eggs(h, on(150, 192), 30, Y, 5, 10, 2)
    E = h.part('Heart', (0, 0, 172), 'up', .62, .84, high=60, late=.12)
    gems(h, E, (0, 0, 172), 30, 3)
    eggs(h, (20, -14, 172), 17, E, 4, 0, 4, (7, 4))
    eggs(h, (-18, 14, 172), 15, E, 4, 90, 5, (7, 4))
    if tiers > 1:
        h.life.tier = 2
        third = G(1)
        Z = h.part('Third', (0, 0, 160), 'down', .10, .45, high=210, late=.24)
        h.sort(third, STOREY, Z, 760)
        rug(h, Z, (0, 0, 229 * S + .7), 29)
        for i in CORNERS:
            g = G(i)
            lamp(h, tuple(middle(g)[:2]) + (min(p[2] for p in g.P),), S * 1.08, h.part('Lamp%d' % i, O, 'out', .50, .70, high=220, late=.16), FRONT)
        Q = h.part('Growth', O, 'up', .55, .85, high=70, late=.40)
        mushrooms(h, on(36, 204), 52, Q, 'low', 0)
        mushrooms(h, on(-72, 214), 44, Q, 'blue', 200)
        eggs(h, on(-82, 222), 34, Q, 6, 200, 6)
        eggs(h, on(170, 196), 32, Q, 5, 100, 7)
        V = h.part('Silk', O, 'size', .70, .92, high=200, late=.16)
        for d in range(4):                                      # silk from the upper lamps to the lower ones
            a, b = on(FRONT + 45 + 90 * d, 74, 206), FRONT + 45 + 90 * d
            sheetof(h, V, a, on(b - 14, 128, 146), on(b + 14, 128, 146), (0, 0, -7))
    if tiers > 2:
        h.life.tier = 3
        K_ = h.part('Fourth', (0, 0, 200), 'down', .10, .40, high=250, late=.14)
        h.sort(G(2), CROWN, K_, 460)
        for i in (4, 5, 6, 7):
            g = G(i)
            lamp(h, tuple(middle(g)[:2]) + (min(p[2] for p in g.P),), S * .72, K_, FRONT)
        T_ = h.part('King', (0, 0, 236), 'down', .44, .70, high=290, late=.08)
        spider(h, T_, (0, 0, 236), 1.75, FRONT)
        C = h.part('Claws', O, 'out', .36, .66, high=220, late=.12)
        for d in range(4):                                      # four great legs hold the pyramid
            b = FRONT + 45 + 90 * d
            claw(h, C, [on(b, 152, 104), on(b, 176, 150), on(b, 150, 214), on(b, 96, 262)], 9.5, 1.2, 'shell', rings=(.05, .42))
        glow(h, 'HeartGlow', (0, 0, 268), 46, 0, .80)
    return h


def on(deg, r, z=0.0, v=0.0):
    """a place r from the middle towards deg, v to the left of who looks that way"""
    a = math.radians(deg)
    return math.cos(a) * r - math.sin(a) * v, math.sin(a) * r + math.cos(a) * v, z


def CROWN(p):
    n, (x, y, z) = len(p.T), size_of(p)
    return DOOR if n == 14 and z > 10 else STONE_ if n in (10, 20, 28) else TRIM


def spider(h, W, c, s, turn=0.0, look=None, tris=1100):
    """the stone spider of the map, its middle over c"""
    g = moved(standing(geo('Chembers', 7)), s, c, turn + 45)    # in the map it looks towards -45
    h.wear(g, look or IDOL, W, tris)


IDOL = only('ingot')
IDOL.crease = 60.0


O = (0.0, 0.0, 0.0)


def altar():
    """the queen of old Azjol among the claws of the beast that carried her"""
    h = Hive('SpiderAltar', RH.spots(300, (60, 50, 60), (60, -50, 60), (-60, 50, 90), (170, 0, 0)), (-110, -110, 0, 110, 110, 230),
             ((560, -200, 330), (0, 0, 120), 31), [motes('Motes', (0, 0, 40), 80, 8)])
    M, S = 'nerubian_altar', .95
    G = lambda *i: moved(geo(M, *i), S)
    for tag, i in (('base', 5), ('main', 4), ('statue', 3)):
        h.painted(tag, hd(M), hd(M).part(i), 512)
    W = h.part('Base', O, 'out', .02, .30, high=110, late=.5)
    lathe(h, W, [(136, -5), (132, 9), (60, 9)], ['pale', 'paving'], 24)
    h.put(above(G(5)), 'base', W, 1500)
    U = h.part('Main', (0, 0, 90), 'up', .28, .52, high=300, late=.28)
    h.put(G(4), 'main', U, 1900)
    V = h.part('Statue', (0, 0, 100), 'up', .46, .70, high=320, late=.12, topple=((0, 1, 0), 28))
    h.put(G(3), 'statue', V, 2000)
    Q = h.part('Claws', O, 'out', .10, .62, high=360, late=.30)
    for d in (55, 103, 151, 209, 257, 305):
        claw(h, Q, [on(d, 112, 2), on(d, 136, 78), on(d, 122, 172), on(d, 74, 252)], 11.5, 1.2, 'shell', rings=(.05, .34, .62))
    T = h.part('Silk', (0, 0, 120), 'size', .62, .84, high=300, late=.2)
    for a, b in ((103, 151), (209, 257)):
        sheetof(h, T, on((a + b) / 2, 104, 214), on(a, 131, 40), on(b, 131, 40), (0, 0, -8))
    for d in (-28, 28):
        gems(h, W, on(d, 108, 8), 30, d)
        glow(h, 'Fire%d' % (d + 90), on(d, 108, 26), 26, 0, .70)
    return h


def PIER(p):
    """the pieces of the gargoyle spire: broad ones are of stone, narrow ones of bronze"""
    n, (x, y, z) = len(p.T), size_of(p)
    return CHAIN if n == 48 and max(x, y, z) < 15 else PIER_


CHAIN = only('bronze', 'even')
PIER_ = style('wall', 'paving', 'wall', 'plain', ((4.5, 'bronze'), (11, 'pale')), 'bronze', least=500.0, rib=180.0, ribs='bronze', plain='wall')


def chambers():
    h = Hive('WarriorChambers', RH.spots(280, (70, 60, 60), (70, -60, 60), (-60, 60, 90), (190, 0, 0)), (-130, -130, 0, 130, 130, 210),
             ((640, -240, 400), (0, 0, 100), 31), [motes('Motes', (0, 0, 60), 80, 6)])
    S, c = .95, (-13, 13, 0)
    W = h.part('Hall', O, 'out', .02, .50, high=230, late=.3)
    h.sort(moved(above(geo('Chembers', 0)), S, c), PIER, W, 4200)
    E = h.part('Brood', (0, 0, 160), 'up', .50, .80, high=250, late=.1)
    eggs(h, add(c, UP, 176 * S), 58, E, 9, 20, 3)
    C = h.part('Clutch', O, 'up', .60, .88, high=110, late=.36)
    for d, r, s in ((-36, 62, 40), (84, 66, 44), (204, 64, 38)):
        eggs(h, add(on(d, r, 2), c), s, C, 6, d, int(d) + 90)
    webbing(h, (20, 0, 3), 150, W, 20)
    return h


FRAME = style('wall', 'paving', 'wall', 'plain', ((5, 'bronze'), (15, 'pale'), (30, 'webs')), 'pale', least=400.0, rib=0, ribs='bronze', plain='wall')


def mausoleum():
    """a dome like the back of a beetle; what sleeps in it is spun into silk"""
    h = Hive('WebbedMausoleum', RH.spots(260, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-120, -120, 0, 120, 120, 200),
             ((620, -230, 390), (0, 0, 92), 31), [motes('Motes', (0, 0, 60), 80, 6)])
    M, S, c = 'QR_Infested_Dome', .95, (18, 0, -58)
    G = lambda i: above(moved(geo(M, i), S, c))
    W = h.part('Dome', O, 'out', .02, .60, high=260, late=.3)
    h.sort(G(8), FRAME8, W, 2600)
    h.sort(G(7), FENCE, W)
    h.wear(G(0), BACK, W, squash=(-40 * S + c[0], 1.52))
    h.wear(G(2), FLOOR, W)
    lathe(h, W, [(172, -5), (168, 9.5), (155, 9.5), (155, 7)], ['pale', 'pale', 'pale'], 30, how=lambda g: oval(g, .665, -20))
    h.sort(G(3), LIMBS, W, 1500)
    H = h.part('Larder', O, 'up', .56, .84, high=130, late=.25)
    for i, (d, r, high, thick) in enumerate(((22, 128, 46, 12), (31, 134, 34, 10), (-24, 130, 50, 13), (-34, 132, 36, 10), (100, 146, 44, 12), (-100, 146, 40, 11))):
        cocoon(h, on(d, r * (.86 if abs(d) < 50 else 1), 2), high, thick, H, (.10 * (-1) ** i, .07))
    T = h.part('Silk', (0, 0, 60), 'size', .66, .90, high=200, late=.2)
    for d in (90, -90, 155, -155):
        sheetof(h, T, oval_(d, 98, 112), oval_(d - 13, 158, 9), oval_(d + 13, 158, 9), (0, 0, -7))
    glow(h, 'Sleep', (-20, 0, 128), 46, 0, .82)
    return h


def oval_(d, r, z):
    """the same for a place r from the middle towards d"""
    x, y, _ = on(d, r)
    return -20 + x * .665, y, z


def oval(g, k, x):
    """a round thing squeezed along x, its middle at x"""
    g.P = [(x + p[0] * k, p[1], p[2]) for p in g.P]
    return g


def FRAME8(p):
    """the parts of the ring round the dome: rails and gate houses of stone, the crown of bronze"""
    n = len(p.T)
    if p.at[2][1] < 12:                                         # the kerb of the map has two ramps for nothing: we lay our own
        return None
    return FRAME if n in (1262, 588) or n < 200 and p.at[2][0] < 90 else METAL


def FENCE(p):
    n, (x, y, z) = len(p.T), size_of(p)
    return DOOR if n in (24, 22) else PLAIN


def LIMBS(p):
    n, (x, y, z) = len(p.T), size_of(p)
    return LIMB if n == 172 else SPUN if n in (204, 106, 72) else None


def seers():
    """a round place where the seers read the threads: scarabs on pillars, a book, a mirror between horns"""
    h = Hive('HallOfSeers', RH.spots(230, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-120, -120, 0, 120, 120, 160),
             ((620, -230, 390), (0, 0, 72), 31), [motes('Motes', (0, 0, 60), 80, 6)])
    M = 'QR_Altar_of_Scarabs2'
    W = h.part('Ring', O, 'out', .02, .46, high=200, late=.3)
    lathe(h, W, [(138, -5), (134, 10), (122, 10), (118, 26), (108, 26), (105, 42), (0, 42)], ['pale', 'paving', 'webs', 'paving', 'runes', 'paving'], 28)
    rug(h, W, (0, 0, 42.8), 80, 28)
    five = P.pieces(geo(M, 5))
    for p in five:
        x, y, z = size_of(p)
        if len(p.T) == 930:
            h.wear(above(p, 20), STONE_, W, 300)
        elif len(p.T) == 240 and x > 100 and p.at[2][0] > 30:
            h.wear(p, CURTAIN, h.part('Wall%d' % (p.at[1][0] > 0), O, 'out', .30, .60, high=160, late=.25))
        elif len(p.T) in (240, 120) and p.at[2][0] > 30:
            h.wear(p, STONE_, W)
    flight(h, W, (104, 0, 42), 0, 56, 42, 46, 7, 9)
    nine = P.pieces(geo(M, 9))
    U = h.part('Relics', (0, 0, 60), 'up', .50, .76, high=220, late=.18)
    for p in nine:
        if inside(p, x=(84, 125)) or p.at[2][0] < 20:
            continue
        h.wear(p, HORN if len(p.T) == 480 else GEM if len(p.T) == 200 else METAL, U, 260 if len(p.T) == 480 else None)
    lathe(h, U, [(24, 42), (22, 48), (13, 51), (9, 60), (12, 74), (10, 78), (0, 78)], ['runes', 'bronze', 'plain', 'plain', 'bronze', 'bronze'], 12, (-87, 0, 0))     # what the mirror stands on
    for s in (-1, 1):
        scarab(h, U, (103, 70 * s, 49), 1.0, 0)
    return h


CURTAIN = style('wall', 'paving', 'wall', 'plain', ((5, 'bronze'), (15, 'pale'), (30, 'webs')), 'pale', least=300.0, rib=0, ribs='bronze', plain='wall')


def scarab(h, W, c, s, turn=0.0, look=None, tris=900):
    """the scarab of the map, its foot at c"""
    g = within(geo('QR_Altar_of_Scarabs2', 9), lambda x, y, z: x > 80 and y > 40 and z > 45)
    x, y, z = [min(p[k] for p in g.P) for k in range(3)]
    h.wear(moved(moved(g, 1.0, (-103, -70, -z)), s, c, turn), look or IDOL, W, tris)


def vault():
    """a chamber under a shell, a scarab of bronze keeps it; what the swarm took lies on its steps"""
    h = Hive('VaultOfRelics', RH.spots(200, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (170, 0, 0)), (-110, -120, 0, 110, 120, 130),
             ((560, -210, 350), (0, 0, 60), 31), [motes('Motes', (0, 0, 70), 60, 5)])
    W = h.part('Cells', O, 'out', .02, .46, high=150, late=.3)
    plinth(h, W, [(94, -5), (91, 9), (80, 20)], FRONT)
    for s in (-1, 1):
        lamp(h, on(FRONT + 180, 66, 20, s * 66), .95, W, FRONT)
    cell = moved(standing(geo('Treasure Cells', 56)), .90, (0, 0, 15), FRONT + 53)
    h.sort(cell, STOREY, W, 900)
    for s in (-1, 1):
        hang(h, W, cell, FRONT, s * 42, 54, 17, 32, O, 1.0)
        lamp(h, on(FRONT, 104, 9, s * 36), .86, W, FRONT)
    flight(h, W, on(FRONT, 82, 20), FRONT, 46, 20, 34, 5, 7)
    D = h.part('Shell', (0, 0, 60), 'down', .42, .68, high=170, late=.16)
    r, z = 50, 61
    lathe(h, D, [(r + 5, z), (r + 5, z + 6), (r, z + 8)], ['bronze', 'bronze'], 20)
    lathe(h, D, [(r, z + 8), (r * .95, z + 21), (r * .78, z + 34), (r * .50, z + 43), (r * .24, z + 47)], ['plates', 'plates', 'plates', 'plates'], 20)
    lathe(h, D, [(r * .30, z + 45), (r * .30, z + 50), (0, z + 50)], ['bronze', 'bronze'], 12)
    X = h.part('Keeper', (0, 0, z + 48), 'down', .66, .88, high=220, late=.06)
    scarab(h, X, (0, 0, z + 49), .82, FRONT, tris=1000)
    A = h.part('Relics', O, 'up', .60, .84, high=70, late=.36)
    for i, (u, v, zz, s) in enumerate(((104, 62, 9, 9), (96, 72, 9, 7), (112, 72, 9, 6), (104, -64, 9, 10), (112, -74, 9, 6), (94, -74, 9, 7), (132, 38, 0, 8), (128, -40, 0, 7))):
        gold(h, A, on(FRONT, u, zz, v), s, i)
    jar(h, A, on(FRONT, 88, 20, 60), 9, 24)
    jar(h, A, on(FRONT, 86, 20, -62), 8, 20)
    jar(h, A, on(FRONT, 118, 9, 56), 7, 17)
    crate(h, A, on(FRONT, 118, 9, -58), (22, 15, 13), FRONT + 24)
    return h


def jar(h, W, c, r, high):
    """an urn of bronze with a seal of silk"""
    lathe(h, W, [(r * .55, 0), (r * .95, high * .30), (r, high * .52), (r * .62, high * .80), (r * .58, high * .86), (r * .78, high * .93), (r * .70, high), (0, high * .97)],
          ['ingot', 'webs', 'ingot', 'ingot', 'bronze', 'bronze', 'spun'], 10, c)


def tunnel():
    """a small step pyramid over a way down: horns at its corners hold the silk"""
    h = Hive('DeepTunnel', RH.spots(150, (50, 50, 50), (50, -50, 50), (-50, 50, 60), (150, 0, 0)), (-90, -90, 0, 90, 90, 100),
             ((460, -170, 280), (0, 0, 44), 31))
    W = h.part('Mouth', O, 'out', .02, .60, high=120, late=.3)
    g = above(geo('Tunnelnetwork', 0))
    h.sort(g, BURROW, W)
    tips = sorted((max(p.P, key=lambda q: q[2]) for p in P.pieces(g) if len(p.T) == 100), key=lambda q: math.atan2(q[1], q[0]))
    T = h.part('Silk', (0, 0, 40), 'up', .58, .86, high=130, late=.3)
    for i, (x, y, z) in enumerate(tips):
        d = math.degrees(math.atan2(y, x))
        hung(h, T, (x, y, z), 25, 6.4, 8 + 5 * (i % 2))
        eggs(h, on(d + 4, 106, 0), 24, T, 4, d, int(d) + 200, (7, 4))
    return h


def BURROW(p):
    n, (x, y, z) = len(p.T), size_of(p)
    if n == 100:
        return LIMB
    if n in (24, 27, 597):                                          # tents and moss: silk and eggs of our own stand there
        return None
    if n == 114:
        return STEPS
    return STOREY(p)


def warren():
    """the pit where the great beasts are bred, in the ribs of one that died there"""
    h = Hive('BeastWarren', RH.spots(200, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-110, -110, 0, 110, 110, 130),
             ((560, -210, 350), (0, 0, 62), 31), [motes('Motes', (0, 0, 80), 40, 5)])
    W = h.part('Pit', O, 'out', .02, .56, high=160, late=.3)
    g = above(geo('Trove3', 0))
    h.sort(g, PIT, W, 2800)
    R = h.part('Ribs', O, 'out', .34, .74, high=220, late=.2)
    for i, d in enumerate((22, 67, 113, 158, 202, 247, 293, 338)):
        r = 1.0 if i % 2 else .9
        claw(h, R, [on(d, 112, -2), on(d, 126, 54 * r), on(d, 108, 116 * r), on(d, 62, 158 * r)], 7.5, 1.2, 'horn', rings=(.07,))
    E = h.part('Brood', (0, 0, 60), 'up', .60, .85, high=140, late=.2)
    eggs(h, (0, 0, 74), 46, E, 8, 0, 11)
    glow(h, 'Warmth', (0, 0, 92), 50, 0, .84)
    return h


def PIT(p):
    n, (x, y, z) = len(p.T), size_of(p)
    if n in (44, 46):
        return None
    return STONE_ if n in (652, 240, 24) else STEPS if n == 76 and z < 50 else BRIM


BRIM = style('wall', 'paving', 'wall', 'plain', ((5, 'bronze'), (15, 'bronze'), (30, 'webs')), 'plain', least=400.0, rib=0, ribs='bronze', plain='wall')


def _nugget(c, r, seed):
    """a lump of gold"""
    rnd = random.Random(seed)
    n, m = 7, 4
    jag = [[rnd.uniform(.72, 1.2) for _ in range(n)] for _ in range(m + 1)]
    rows, uv = [], []
    for j in range(m + 1):
        t = math.pi * j / m
        q = [r * math.sin(t) * jag[j][i % n] for i in range(n + 1)]
        rows.append([(c[0] + q[i] * math.cos(2 * math.pi * i / n), c[1] + q[i] * math.sin(2 * math.pi * i / n), c[2] + r * .8 * (.55 - math.cos(t) * .9)) for i in range(n + 1)])
        uv.append([(i / float(n), j / float(m)) for i in range(n + 1)])
    return VK.loft(rows, uv, {0: 1.0}, 24)


def gold(h, W, c, r, seed):
    if 'gold' not in h.pics:
        if 'ore' not in _sheet:
            _sheet['ore'] = K.bake([_nugget((0, 0, 0), 20, 3)], ORE, 64, 6, grain=.26, form=1.3, level=.44)[0]
        h.pic('gold', _sheet['ore'], False, 'Gold')
    h.put(_nugget(c, r, seed), 'gold', W)


def PYLON(p):
    n, (x, y, z) = len(p.T), size_of(p)
    return CHAIN if n == 48 and max(x, y, z) < 15 else PIER_


def mine():
    """a hill of gold in the web of the swarm: six wards stand round it, chains run from each to the crystal above it"""
    h = Hive('WebbedGoldMine', RH.spots(270, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (180, 0, 0)), (-140, -140, 0, 140, 140, 180),
             ((640, -240, 400), (0, 0, 84), 31))
    M = 'Nestling Gold Mine'
    W = h.part('Rock', O, 'out', .02, .40, high=160, late=.4)
    rocks = [above(geo(M, i)) for i in (1, 2, 3, 5, 6, 7)]
    for g in rocks:
        h.wear(thinned(g, int(len(g.T) * .27)), RAW, W)
    for i in (9, 10, 11):
        g = above(geo(M, i))
        h.wear(g, only('planks'), W, int(len(g.T) * .6))
    A = h.part('Gold', O, 'up', .36, .60, high=60, late=.4)
    for i, (r_, d_, z_, s_) in enumerate(((96, 0, 4, 17), (112, 14, 0, 12), (104, -16, 0, 14), (88, 24, 2, 11), (120, -4, 0, 9), (84, -30, 0, 10), (108, 88, 0, 13), (100, 100, 0, 9), (112, 176, 0, 14),
                                          (102, 190, 0, 10), (110, 262, 0, 13), (100, 276, 0, 10))):
        gold(h, A, polar(r_, d_, z_), s_, i)
    rock = KB.join(*rocks)
    for i, (d, z, s) in enumerate(((-52, 60, 15), (-60, 74, 9), (38, 78, 15), (46, 62, 10), (100, 70, 13), (150, 96, 12), (205, 60, 14), (212, 76, 9), (262, 96, 12), (290, 104, 9), (20, 104, 11), (-8, 112, 10))):
        r = reach(rock, d, z, (5.0, 15.0))                      # veins of gold in the hill
        gold(h, A, add(on(d, r - s * .25, z - s * .5), (5.0, 15.0, 0)), s, 40 + i)
    P_ = h.part('Pylons', O, 'out', .30, .70, high=200, late=.2)
    for i in range(12, 18):
        h.sort(above(geo(M, i)), PYLON, P_, 460)
    C = h.part('Threads', (0, 0, 150), 'size', .66, .86, high=260, late=.10)
    m, ends = (5.0, 15.0), []
    for x, y, z in ((11, -92, 139), (-66, -38, 138), (-71, 48, 142), (1, 91, 141), (88, 61, 139), (101, -23, 134)):
        r = math.hypot(x - m[0], y - m[1])
        ends.append(((m[0] + (x - m[0]) * 7 / r, m[1] + (y - m[1]) * 7 / r, 192.0), (x, y, z)))
    way = lambda q, f: add(VK.mix(q[0], q[1], f), UP, -4 * 9.0 * f * (1 - f))      # where a cable hangs at f of its way
    for q, p in zip(ends, ends[1:] + ends[:1]):                 # cables of silk from every ward to the crystal, a web between them
        strand(h, C, q[0], q[1], 1.7, 9.0, 7)
        for f, s in ((.30, 1.5), (.52, 3), (.76, 5)):
            strand(h, C, way(q, f), way(p, f), .75, s, 4)
    X = h.part('Crystal', (0, 0, 216), 'down', .74, .94, high=330, late=.04)
    h.wear(geo(M, 18), GEM, X)
    glow(h, 'Life', (6, 14, 262), 60, 0, .86)
    return h


def silkworks():
    """where the silk of the brood becomes thread, cord and cloth"""
    h = Hive('SilkWorks', RH.spots(180, (60, 60, 60), (60, -60, 60), (-60, 60, 90), (170, 0, 0)), (-110, -110, 0, 110, 110, 110),
             ((560, -210, 350), (0, 0, 50), 31), [motes('Motes', (-20, 0, 60), 50, 4)])
    W = h.part('Works', O, 'out', .02, .40, high=120, late=.4)
    lathe(h, W, [(108, -5), (104, 8), (0, 8)], ['pale', 'paving'], 22)
    L = h.part('Loom', (-30, 0, 6), 'out', .24, .62, high=190, late=.2)      # two pairs of horns hold a web
    for s in (-1, 1):
        claw(h, L, [(-40, s * 52, 4), (-54, s * 76, 62), (-46, s * 58, 126), (-40, s * 14, 158)], 10, 1.6, 'horn', rings=(.05, .34, .62))
        claw(h, L, [(-62, s * 44, 4), (-84, s * 60, 40), (-88, s * 48, 84), (-76, s * 20, 110)], 7.5, 1.3, 'horn', rings=(.06, .5))
    for x, r, z in ((-43, 62, 82), (-80, 44, 62)):
        h.put(moved(turned(((0, 0, 1), (0, 1, 0), (-1, 0, 0)))(disc(O, r, 18, 5, L)), 1.0, (x, 0, z)), 'cobweb', L, filter_=2, flags=0x10)
    lathe(h, W, [(30, 8), (34, 20), (29, 24), (27, 20), (0, 21)], ['webs', 'bronze', 'bronze', 'spun'], 14, (-8, 0, 0))      # the vat, full of silk
    sheetof(h, L, (-43, 0, 112), (-6, -21, 23), (-6, 21, 23), (0, 0, -14))      # silk runs from the web into it
    for i, (x, y, z) in enumerate(((46, -66, 8), (46, -42, 8), (46, -18, 8), (46, -54, 28.5), (46, -30, 28.5), (46, -42, 49))):
        bale(h, W, (x, y, z), 50, 11.8, -8 + 5 * (i % 3), team=i in (1, 5))
    logs = geo('Manufactory', 6)
    x, y, z = middle(logs)
    h.sort(moved(moved(logs, 1.0, (-x, -y, -min(p[2] for p in logs.P))), .92, (40, 44, 7), 24), LOGS, W, 760)
    C = h.part('Larder', (0, 0, 8), 'up', .55, .85, high=110, late=.2)
    for i, (x, y, high, r) in enumerate(((-4, 66, 46, 12), (8, 84, 34, 10), (-20, 84, 40, 11), (2, -80, 38, 11), (-16, -72, 48, 12))):
        cocoon(h, (x, y, 6), high, r, C, (.06 * (-1) ** i, .05))
    return h


def LOGS(p):
    """a pile of fungus wood tied with silk"""
    x, y, z = size_of(p)
    return SPUN if len(p.T) in (398, 187, 163) else TRUNK


def TRUNK(c):
    return 'rings' if c.area < 420 and c.thin > 2.6 and abs(c.up) < .7 and c.round is None else 'bark'


def egg():
    """what every warrior of the swarm hatches from"""
    h = Hive('EggSac', RH.spots(104, (24, 20, 30), (24, -20, 30), (-20, 24, 30), (90, 0, 0)), (-36, -36, 0, 36, 36, 64),
             ((330, -120, 210), (0, 0, 32), 30), seqs=(('Birth', 1600, False), ('Stand', 4400, True), ('Stand Work', 1600, True), ('Death', 1500, False)))
    L = h.life
    W = h.part('Silk', O, 'size', .02, .5, high=20, late=.5)
    webbing(h, (0, 0, 1), 54, W, 10)
    for i, (d, r0, high, r, lean) in enumerate(((0, 0, 62, 22, .0), (20, 24, 42, 15.5, .30), (95, 23, 46, 16.5, .28), (165, 25, 38, 14.5, .34), (232, 22, 44, 16, .26), (300, 24, 36, 14, .36))):
        c = polar(r0, d, -2)
        t = .10 + .07 * i
        q = .02 * i
        a = h.limb('Egg%d' % (i + 1), L.size([(t, 0.0), (t + .25, (1.1, 1.1, .82)), (t + .36, (.95, .95, 1.07)), (t + .45, 1.0)],
                                              [(0, 1.0), (.05 + q, (1.25, 1.25, 1.06)), (.10 + q, (1.35, 1.35, .10)), (.75, (1.35, 1.35, .08)), (1, 0.0)],
                                              work=[(0, 1.0), (.25, (1.07, 1.07, .95) if i % 2 else (.95, .95, 1.08)), (.5, 1.0), (.75, (.95, .95, 1.08) if i % 2 else (1.07, 1.07, .95)), (1, 1.0)]), at=c)
        b = h.limb('Breath%d' % (i + 1), L.pulse(.97, 1.03, 1900 + 230 * i), at=c, on=a)
        h.put(moved(egg_geo(high, r, lean, 14, 9), 1.0, c, d), 'egg', {b: 1.0})
    glow(h, 'Life', (0, 0, 22), 34, 0, .5, 1700, .7, 1.1)
    return h


def trap():
    """a spider in its web that waits under the ground"""
    h = Hive('TrapdoorSpider', RH.spots(70, (20, 20, 20), (20, -20, 20), (-20, 20, 20), (60, 0, 0)), (-34, -34, 0, 34, 34, 36),
             ((250, -90, 170), (0, 0, 14), 28), seqs=RH.WARD)
    W = h.part('Web', O, 'size', .02, .6, high=10, late=.4)
    webbing(h, (0, 0, 1), 58, W, 7)
    g = moved(standing(geo('Chembers', 7)), 1.15, (0, 0, 2), 45)
    S_ = h.part('Spider', O, 'out', .3, 1.0, high=40, late=.1)
    for p in P.pieces(g):
        x, y, z = size_of(p)
        if abs(sum(p.at[1])) < 8 and x > 15:                    # the body lies along the middle: the abdomen under plates in the player's colour
            p = thinned(p)
            back(h, S_, within(p, lambda x, y, z: x < -8), 'plates', 6)
            h.wear(within(p, lambda x, y, z: x > -11), LIMB, S_, crease=80.0)
        else:
            limb(h, S_, thinned(p, 150), 'shell')
    return h


MAKERS = {'nest': nest, 'altar': altar, 'chambers': chambers, 'mausoleum': mausoleum, 'seers': seers, 'vault': vault, 'tunnel': tunnel,
          'warren': warren, 'mine': mine, 'silkworks': silkworks, 'egg': egg, 'trap': trap}


def building(key):
    return MAKERS[key]().finish()
