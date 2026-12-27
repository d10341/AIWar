"""The buildings of the High Elves, the 9th race: the meshes of the map the user chose (rf_map) on skeletons of our own
(rf_house), cut to their part above the ground. Most of their pictures only the Reforged game has, so the race gets a dress of
its own (rf_trim): walls of ivory stone, bands of gold with the interlaced arches and scrolls the map does carry, pointed
windows of blue glass, and roofs of tiles in the player's colour.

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
from rf_mason import (Mason, arc, barrel, beam, cloth, crate, dropped, flag, flat, hedge, hoop, inside, lathe, only, over, reach, shine, size_of,
                      stairs, style)

DIR = 'war3mapImported\\HighElf\\'
polar = VK.polar
W_ = RT.W

IVORY = [(0, (52, 40, 40)), (60, (112, 96, 90)), (120, (184, 170, 154)), (180, (232, 222, 204)), (255, (255, 252, 240))]
GOLD = [(0, (44, 20, 6)), (70, (124, 70, 18)), (128, (204, 142, 44)), (185, (248, 204, 98)), (255, (255, 248, 206))]
GLASS = [(0, (6, 14, 60)), (70, (16, 56, 150)), (128, (38, 124, 220)), (185, (116, 206, 250)), (255, (238, 253, 255))]
TILE = [(0, (6, 14, 34)), (70, (20, 48, 98)), (128, (44, 92, 164)), (185, (110, 162, 220)), (255, (222, 240, 255))]
WOOD = [(0, (24, 13, 8)), (70, (74, 46, 28)), (128, (126, 84, 50)), (185, (176, 128, 80)), (255, (230, 192, 140))]
ROCK = [(0, (26, 22, 28)), (70, (84, 76, 76)), (128, (140, 128, 118)), (185, (190, 176, 158)), (255, (240, 228, 208))]
LEAF = [(0, (8, 18, 10)), (70, (26, 58, 22)), (128, (62, 108, 36)), (190, (136, 172, 58)), (255, (222, 232, 128))]
BARK = [(0, (20, 12, 10)), (70, (68, 45, 32)), (128, (116, 82, 57)), (185, (168, 130, 92)), (255, (228, 200, 158))]
STRAW = [(0, (22, 14, 8)), (70, (78, 54, 28)), (128, (136, 100, 52)), (185, (192, 154, 90)), (255, (240, 216, 156))]
SOIL = [(0, (14, 9, 8)), (70, (50, 33, 24)), (128, (84, 58, 42)), (185, (120, 88, 64)), (255, (176, 140, 106))]


# --------------------------------------------------------------------------- the pictures of the race
def _carved(name, turn, x, y, long, high, size, lo, hi, front, back, share, blur=.6):
    """a band of the map's stonework, its relief in one colour and its ground in another: (picture, share of the player's
    colour, its light). turn: the picture is turned first, for bands that run upwards in it; long: whole periods of the band"""
    Image, Ch, _, F = RT._pil()
    im = _source(name).convert('L')
    if turn:
        im = im.rotate(turn, expand=True)
    im = RT.seamless(im.crop((x, y, x + long + 24, y + high)), 24)
    im = im.resize((W_, int(round(size))), Image.LANCZOS)
    m = im.filter(F.GaussianBlur(blur)).point(lambda v: max(0, min(255, int((v - lo) * 255.0 / (hi - lo)))))
    a = RT.lit(im.point(lambda v: min(255, int(v * 1.12 + 6))), front)
    b = RT.lit(im.point(lambda v: min(255, int(v * 1.05))), back)
    return Image.composite(a, b, m), m.point(lambda v: int((255 - v) * share)), im


_open = {}


def _source(name):
    if name not in _open:
        import rf_map
        import vd_assets as VA
        _open[name] = VA._open_image(rf_map.get(name)).convert('RGB')
    return _open[name]


TOWER = 'sm_structure_sunfuryspiresidetower_diffuse.dds'


def _gold(h=52, seed=3):
    l = RT.upright(h, [(0, 120), (.07, 250), (.2, 222), (.42, 186), (.6, 150), (.8, 112), (.92, 80), (1, 52)])
    l = RT.grained(l, (RT.noise((W_, h), 3, seed), .16), (RT.noise((W_, h), 14, seed + 1), .22))
    return RT.lit(l, GOLD), None


def _ivory(h=52, seed=5):
    """a moulding of ivory with two hairlines of gold"""
    Image = RT._pil()[0]
    l = RT.upright(h, [(0, 170), (.06, 250), (.17, 236), (.22, 120), (.28, 232), (.5, 214), (.72, 190), (.77, 104), (.83, 206), (.95, 170), (1, 90)])
    l = RT.grained(l, (RT.noise((W_, h), 3, seed), .14), (RT.noise((W_, h), 18, seed + 1), .20))
    m = RT.upright(h, [(0, 0), (.17, 0), (.2, 255), (.26, 255), (.29, 0), (.72, 0), (.75, 255), (.81, 255), (.84, 0), (1, 0)])
    return Image.composite(RT.lit(l.point(lambda v: min(255, v + 40)), GOLD), RT.lit(l, IVORY), m), None


def _column(h=88, flutes=32, seed=7):
    """a fluted shaft between two rings of gold"""
    Image, Ch, _, F = RT._pil()
    row = Image.new('L', (W_, 1))
    row.putdata([int(178 + 62 * math.cos(2 * math.pi * x * flutes / W_) - 26 * max(0.0, -math.cos(2 * math.pi * x * flutes / W_)) ** 3) for x in range(W_)])
    l = Ch.multiply(row.resize((W_, h)), RT.upright(h, [(0, 236), (.5, 244), (1, 206)]))
    l = RT.grained(l, (RT.noise((W_, h), 3, seed), .12), (RT.noise((W_, h), 20, seed + 1), .16))
    im = RT.lit(l, IVORY)
    for y0, y1 in ((0, 9), (h - 11, h)):
        g, _ = _gold(y1 - y0, seed + y0)
        im.paste(g, (0, y0))
        im.paste((70, 50, 40), (0, y1 if y0 == 0 else y0 - 1, W_, (y1 if y0 == 0 else y0 - 1) + 1))
    return im, None


def _ogive(cx, foot, spring, top, half, n=14):
    """the outline of a pointed arch"""
    out = [(cx - half, foot), (cx - half, spring)]
    for i in range(1, n):
        f = i / float(n)
        out.append((cx - half * math.cos(f * math.pi / 2) ** .92 * (1 - .10 * math.sin(f * math.pi)), spring - (spring - top) * math.sin(f * math.pi / 2) ** 1.06))
    out.append((cx, top))
    return out + [(2 * cx - x, y) for x, y in reversed(out[:-1])]


def _windows(h=176, n=8, seed=11, light=1.0):
    """pointed windows of blue glass in frames of gold between slender pillars"""
    Image, Ch, D, F = RT._pil()
    S = 3
    w = W_ // n * S
    H = h * S
    base = RT.grained(RT.upright(h, [(0, 160), (.03, 236), (.5, 212), (.94, 176), (1, 110)]), (RT.noise((W_, h), 3, seed), .16), (RT.noise((W_, h), 26, seed + 1), .26))
    stone, gold, glass = [Image.new('L', (w, H), 0) for _ in range(3)]
    c = w / 2.0
    d = D.Draw(stone)                                           # what stands out of the wall
    d.polygon(_ogive(c, H * .985, H * .46, H * .035, w * .385), fill=255)
    for x in (w * .035, w * .965):
        d.rectangle((x - w * .055, H * .05, x + w * .055, H * .97), fill=200)
    d = D.Draw(gold)
    d.polygon(_ogive(c, H * .955, H * .47, H * .075, w * .325), fill=255)
    d.polygon(_ogive(c, H * .925, H * .48, H * .125, w * .265), fill=0)
    d.rectangle((c - w * .36, H * .925, c + w * .36, H * .965), fill=255)
    for x in (0, w):                                            # a star between two windows
        for k in range(8):
            a = math.pi / 4 * k
            r = w * (.075 if k % 2 == 0 else .042)
            q = (x + math.cos(a) * r, H * .19 + math.sin(a) * r)
            e = [(x + math.cos(a + s * 1.2) * w * .018, H * .19 + math.sin(a + s * 1.2) * w * .018) for s in (-1, 1)]
            d.polygon([q] + e, fill=255)
        d.rectangle((x - w * .06, H * .05, x + w * .06, H * .085), fill=255)
        d.rectangle((x - w * .06, H * .90, x + w * .06, H * .94), fill=255)
    d = D.Draw(glass)
    d.polygon(_ogive(c, H * .925, H * .48, H * .125, w * .265), fill=255)
    bars = Image.new('L', (w, H), 0)
    d = D.Draw(bars)
    t = max(2, int(w * .022))
    d.line([(c, H * .1), (c, H * .93)], fill=255, width=t)
    for f in (.50, .64, .78):
        d.line([(c - w * .3, H * f), (c + w * .3, H * f)], fill=255, width=t)
    d.arc((c - w * .26, H * .36, c, H * .62), 180, 360, fill=255, width=t)
    d.arc((c, H * .36, c + w * .26, H * .62), 180, 360, fill=255, width=t)
    bars = Ch.multiply(bars, glass)
    gold = Ch.lighter(gold, bars)
    glass = Ch.subtract(glass, bars)

    def all_(m):
        m = m.resize((W_ // n, h), Image.LANCZOS)
        o = Image.new('L', (W_, h))
        for i in range(n):
            o.paste(m, (i * W_ // n, 0))
        return o
    stone, gold, glass = all_(stone), all_(gold), all_(glass)
    l = Ch.add(base, RT.raised(stone, 1.7), 1, -128)
    shadow = Ch.subtract(glass.filter(F.GaussianBlur(4)), glass)
    l = Ch.subtract(l, shadow.point(lambda v: int(v * .35)))
    im = RT.lit(l, IVORY)
    g = Ch.add(RT.raised(gold, 1.3), RT.noise((W_, h), 3, seed + 3).point(lambda v: int(128 + (v - 128) * .25)), 1, -128).point(lambda v: min(255, v + 26))
    im = Image.composite(RT.lit(g, GOLD), im, gold)
    a = RT.grained(RT.upright(h, [(0, 40), (.12, 62), (.45, 120), (.75, 186), (.93, 236), (1, 240)]), (RT.noise((W_, h), 22, seed + 5), .8), (RT.noise((W_, h), 5, seed + 6), .25))
    inner = Ch.subtract(glass, glass.filter(F.GaussianBlur(3)).point(lambda v: 255 - v))
    a = Image.composite(a, a.point(lambda v: int(v * .55)), inner)
    return Image.composite(RT.lit(a.point(lambda v: int(min(255, v * light))), GLASS), im, glass), None


def _roof(h=168, across=32, rows=7, seed=17, ribs=8):
    """pointed tiles in the player's colour, a rib of gold after every `ribs`"""
    Image, Ch, D, F = RT._pil()
    S = 3
    w, r = W_ // across * S, h * S / float(rows)
    rnd = random.Random(seed)
    big = Image.new('L', (W_ * S // 4, h * S), 0)                # a quarter of the width, four times the same but for its grain
    m = across // 4
    d = D.Draw(big)
    tone = {(i, j): rnd.uniform(-22, 22) for i in range(m) for j in range(rows + 2)}
    for j in range(rows, -2, -1):                               # the row above lies on the one below it
        for i in range(-1, m + 1):
            x, y = (i + (.5 if j % 2 else 0)) * w, j * r
            shape = lambda s, d_: [(x + w * s, y - r * .3), (x + w * s, y + r * (.60 - d_)), (x + w * (.14 + s * .8), y + r * (.93 - d_)), (x + w * .5, y + r * (1.24 - d_ * 1.4)),
                                   (x + w * (.86 - s * .8), y + r * (.93 - d_)), (x + w * (1 - s), y + r * (.60 - d_)), (x + w * (1 - s), y - r * .3)]
            d.polygon(shape(-.02, -.09), fill=22)               # its shadow
            d.polygon(shape(.02, 0), fill=244)                  # its lit edge
            for k in range(12):                                 # lighter towards the lower end
                f = k / 11.0
                d.polygon(shape(.05, .07 + .80 * f), fill=int(max(0, min(255, 208 - 128 * f ** .8 + tone[i % m, j % (rows + 2)]))))
            d.line([(x + w * .5, y + r * .1), (x + w * .5, y + r * 1.05)], fill=int(min(255, 214 + tone[i % m, j % (rows + 2)])), width=max(1, S // 2))
    big = big.resize((W_ // 4, h), Image.LANCZOS)
    l = Image.new('L', (W_, h))
    for i in range(4):
        l.paste(big, (i * W_ // 4, 0))
    l = RT.grained(l, (RT.noise((W_, h), 4, seed), .30), (RT.noise((W_, h), 30, seed + 1), .35))
    im = RT.lit(l, TILE)
    share = Image.new('L', (W_, h), 235)
    step = W_ // across * ribs
    for i in range(0, W_, step):
        for x0, col in ((i - 4, None),):
            rib = RT.upright(9, [(0, 60), (.2, 210), (.45, 250), (.7, 170), (1, 50)]).crop((0, 0, h, 9)).rotate(90, expand=True)
            rib = RT.lit(RT.grained(rib, (RT.noise((9, h), 3, seed + 9), .2)), GOLD)
            for x in (x0, x0 + W_):
                im.paste(rib, (x, 0))
                share.paste(0, (x, 0, x + 9, h))
    for y0, y1 in ((0, 5), (h - 7, h)):
        im.paste(_gold(y1 - y0, seed + y0)[0], (0, y0))
        share.paste(0, (0, y0, W_, y1))
    return im, share, l


def shingle(seed=19):
    """the same tiles without ribs; repeats both ways"""
    im, _, l = _roof(160, 32, 10, seed, 10 ** 6)
    box = (256, 16, 512, 144)                                   # its rows away from the bands of gold
    return P.dyed(im.crop(box).convert('RGB'), RT._pil()[0].new('L', (256, 128), 235), l.crop(box), 1.45)


def _crystal(h=40, seed=23):
    l = RT.upright(h, [(0, 250), (.3, 208), (.62, 140), (1, 84)])
    l = RT.grained(l, (RT.noise((W_, h), 26, seed, 60), .7), (RT.noise((W_, h), 6, seed + 1), .3))
    return RT.lit(l, GLASS), None


def _ember(h=34, seed=25):
    l = RT.upright(h, [(0, 92), (.45, 170), (.7, 226), (1, 250)])
    l = RT.grained(l, (RT.noise((W_, h), 20, seed, 70), .8), (RT.noise((W_, h), 5, seed + 1), .5))
    return RT.lit(l, P.FIRE), None


def _marble(h=44, seed=29):
    """plain ivory for the odd corners"""
    Image = RT._pil()[0]
    l = RT.grained(Image.new('L', (W_, h), 206), (RT.noise((W_, h), 26, seed, 50), .45), (RT.noise((W_, h), 3, seed + 1), .14))
    return RT.lit(l, IVORY), None


def _dark(h=16):
    Image = RT._pil()[0]
    return Image.new('RGB', (W_, h), (22, 20, 36)), None


def _cloth(h=52, seed=31):
    """a banner in the player's colour, its lower hem of gold"""
    Image, Ch, D, F = RT._pil()
    row = Image.new('L', (W_, 1))
    row.putdata([int(168 + 46 * math.sin(2 * math.pi * 8 * x / W_) + 18 * math.sin(2 * math.pi * 24 * x / W_ + 1)) for x in range(W_)])
    l = RT.grained(row.resize((W_, h)), (RT.noise((W_, h), 3, seed), .2))
    im, share = RT.lit(l, TILE), Image.new('L', (W_, h), 245)
    im.paste(_gold(9, seed)[0], (0, h - 11))
    share.paste(0, (0, h - 11, W_, h - 2))
    return im, share, l


_sheet = {}


def sheet():
    """the sheet of bands (rf_trim.Bands) with its picture"""
    if 'bands' in _sheet:
        return _sheet['bands']
    Image = RT._pil()[0]
    light = {}
    rows = []

    def take(name, got, n):
        im, share = got[0], got[1]
        if share is not None:
            light[name] = got[2]
        rows.append((name, im, share, n))
    take('gold', _gold(), 1)
    take('ivory', _ivory(), 1)
    take('column', _column(), 32)
    take('windows', _windows(), 8)
    take('arcade', _carved(TOWER, 0, 240, 638, 831, 86, 88, 96, 150, GOLD, TILE, .92), 12)
    take('scroll', _carved(TOWER, 90, 640, 439, 1378, 52, 54, 92, 142, GOLD, IVORY, 0), 7)
    take('arches', _carved(TOWER, 90, 730, 512, 951, 84, 82, 96, 150, IVORY, TILE, .92), 10)
    take('roof', _roof(), 4)
    take('crystal', _crystal(), 1)
    take('marble', _marble(), 1)
    take('dark', _dark(), 1)
    take('cloth', _cloth(), 8)
    take('ember', _ember(), 1)
    b = RT.Bands(rows)
    lum = Image.new('L', (W_, W_), 160)
    for name, l in light.items():
        y, h, _ = b.rows[name]
        lum.paste(l.crop((0, 0, W_, 1)).resize((W_, RT.PAD)), (0, y - RT.PAD))
        lum.paste(l, (0, y))
        lum.paste(l.crop((0, h - 1, W_, h)).resize((W_, RT.PAD)), (0, y + h))
    share = b.im.getchannel('A').point(lambda v: 255 - v)
    b.im = P.dyed(b.im.convert('RGB'), share, lum, 1.45)
    _sheet['bands'] = b
    return b


def wall(size=512, seed=41):
    """courses of ivory stone; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if 'wall' in _sheet:
        return _sheet['wall']
    rnd = random.Random(seed)
    S, rows = 2, 12
    H = size * S
    big = Image.new('L', (H, H), 60)
    d = D.Draw(big)
    r = H / float(rows)
    for j in range(rows):
        x, stops = rnd.uniform(0, H * .1), []
        while x < H * 1.02 - H * .10:
            stops.append(x)
            x += rnd.uniform(.12, .22) * H
        stops.append(stops[0] + H)
        for a, b in zip(stops, stops[1:]):
            tone = int(198 + rnd.gauss(0, 13))
            for ox in (0, -H):
                q = (a + ox + 2, j * r + 2, b + ox - 2, (j + 1) * r - 2)
                d.rectangle(q, fill=tone)
                d.line([(q[0], q[1]), (q[2], q[1])], fill=min(255, tone + 44), width=3)
                d.line([(q[0], q[1]), (q[0], q[3])], fill=min(255, tone + 26), width=2)
                d.line([(q[0], q[3]), (q[2], q[3])], fill=tone - 52, width=3)
                d.line([(q[2], q[1]), (q[2], q[3])], fill=tone - 34, width=2)
    l = big.resize((size, size), Image.LANCZOS)
    l = RT.grained(l, (_grain(size), .85), (RT.noise((size, size), 64, seed), .40), (RT.noise((size, size), 3, seed + 1), .10))
    _sheet['wall'] = RT.lit(l, IVORY).convert('RGBA')
    return _sheet['wall']


def _grain(size, x=520, y=1290, n=200):
    """the grain of the map's own stone round 128, mirrored so that it repeats both ways"""
    Image = RT._pil()[0]
    stone = _source(TOWER).crop((x, y, x + n, y + n)).convert('L')
    k = 128.0 / (sum(stone.resize((32, 32)).tobytes()) / 1024.0)
    stone = stone.point(lambda v: min(255, int(v * k)))
    grain = Image.new('L', (size, size), 128)
    for i in range(2):
        for j in range(2):
            t = stone.resize((size // 2, size // 2), Image.LANCZOS)
            t = t.transpose(Image.FLIP_LEFT_RIGHT) if i else t
            grain.paste(t.transpose(Image.FLIP_TOP_BOTTOM) if j else t, (i * size // 2, j * size // 2))
    return grain


def gilt(size=256, rows=6, seed=59):
    """beaten gold, chased with the arches of the race; repeats both ways"""
    Image, Ch, _, F = RT._pil()
    if 'gilt' not in _sheet:
        im = RT.seamless(_source(TOWER).convert('L').crop((240, 640, 240 + 416 + 24, 640 + 80)), 24)
        im = im.resize((size, size // rows + 1), Image.LANCZOS)
        im = Ch.subtract(im, im.filter(F.GaussianBlur(9)), 1, 128)
        l = Image.new('L', (size, size), 128)
        for i in range(rows):
            l.paste(Ch.offset(im, (i % 2) * size // 12, 0), (0, i * size // rows))
        l = l.point(lambda v: int(max(0, min(255, 168 + (v - 128) * .62))))
        l = RT.grained(l, (RT.noise((size, size), 48, seed), .55), (RT.noise((size, size), 3, seed + 1), .16))
        _sheet['gilt'] = RT.lit(l, GOLD).convert('RGBA')
    return _sheet['gilt']


def sun(size=512):
    """a floor with a great sun: gold rays on ivory, a ring in the player's colour (its alpha lets it through)"""
    Image, Ch, D, F = RT._pil()
    if 'sun' not in _sheet:
        S = 2
        n = size * S
        c = n / 2.0
        gold, share, dark = [Image.new('L', (n, n), 0) for _ in range(3)]
        dg, ds, dd = D.Draw(gold), D.Draw(share), D.Draw(dark)
        ring = lambda d, r, w, f=255: d.ellipse((c - r * c, c - r * c, c + r * c, c + r * c), outline=f, width=int(w * c))
        disc_ = lambda d, r, f: d.ellipse((c - r * c, c - r * c, c + r * c, c + r * c), fill=f)
        at = lambda r, a: (c + math.cos(a) * r * c, c + math.sin(a) * r * c)
        ring(ds, .93, .13)
        ring(dg, .97, .035)
        ring(dg, .815, .03)
        for i in range(32):                                     # beads between the two rings
            a = 2 * math.pi * i / 32
            x, y = at(.875, a)
            r = (.022 if i % 4 else .040) * c
            dg.ellipse((x - r, y - r, x + r, y + r), fill=255)
        for i in range(16):
            a = 2 * math.pi * i / 16
            long, w = ((.775, .072), (.60, .058))[i % 2]
            curl = .10 if i % 2 else 0.0
            pts = [at(.255, a - w * 2.4)] + [at(.255 + (long - .255) * f, a - w * 2.4 * (1 - f) ** .8 + curl * f) for f in (.25, .5, .75)] + [at(long, a + curl)]
            pts += [at(.255 + (long - .255) * f, a + w * 2.4 * (1 - f) ** .8 + curl * f) for f in (.75, .5, .25)] + [at(.255, a + w * 2.4)]
            if i % 2:
                ds.polygon(pts, fill=255)
                dg.line(pts + [pts[0]], fill=255, width=int(.010 * c))
            else:
                dg.polygon(pts, fill=255)
            dd.line([at(.27, a), at(long * .96, a + curl * .9)], fill=255, width=int(.008 * c))
        disc_(ds, .255, 255)
        ring(dg, .27, .045)
        for i in range(8):
            a = 2 * math.pi * i / 8
            dg.polygon([at(.20 if i % 2 == 0 else .15, a), at(.05, a + .5), at(.05, a - .5)], fill=255)
        disc_(dg, .07, 255)
        gold, share, dark = [m.resize((size, size), Image.LANCZOS) for m in (gold, share, dark)]
        share = Ch.subtract(share, gold)
        base = paving().convert('L').resize((size // 2, size // 2), Image.LANCZOS)
        l = Image.new('L', (size, size), 204)
        for i in range(2):                                      # fine joints of the marble below
            for j in range(2):
                l.paste(base.point(lambda v: 150 + v // 4), (i * size // 2, j * size // 2))
        l = RT.grained(l, (RT.noise((size, size), 60, 3), .4), (RT.noise((size, size), 3, 4), .14))
        im = RT.lit(l, IVORY)
        g = RT.grained(RT.raised(gold, 1.4).point(lambda v: min(255, v + 34)), (RT.noise((size, size), 24, 5), .4), (RT.noise((size, size), 3, 6), .16))
        g = Ch.subtract(g, dark.point(lambda v: v // 3))
        im = Image.composite(RT.lit(g, GOLD), im, gold)
        lum = RT.grained(Image.new('L', (size, size), 150), (RT.noise((size, size), 30, 7), .7), (RT.noise((size, size), 4, 8), .25))
        shade = Ch.subtract(gold.filter(F.GaussianBlur(3)), gold).point(lambda v: int(v * .5))
        im = Image.composite(RT.lit(lum, TILE), im, share)
        _sheet['sun'] = P.dyed(im, share.point(lambda v: int(v * .95)), Ch.subtract(lum, shade), 1.45)
    return _sheet['sun']


def paving(size=256, seed=43):
    """slabs of pale stone, a small lozenge of gold where four meet; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if 'paving' in _sheet:
        return _sheet['paving']
    rnd = random.Random(seed)
    S, n = 3, 4
    H = size * S
    big, gold = Image.new('L', (H, H), 74), Image.new('L', (H, H), 0)
    d, e = D.Draw(big), D.Draw(gold)
    c = H / float(n)
    for i in range(n):
        for j in range(n):
            tone = int(186 + (12 if (i + j) % 2 else -14) + rnd.gauss(0, 9))
            q = (i * c + 4, j * c + 4, (i + 1) * c - 4, (j + 1) * c - 4)
            d.rectangle(q, fill=tone)
            d.line([(q[0], q[1]), (q[2], q[1])], fill=min(255, tone + 34), width=4)
            d.line([(q[0], q[3]), (q[2], q[3])], fill=tone - 40, width=4)
    for i in range(n + 1):
        for j in range(n + 1):
            for k, m, f in ((c * .15, d, 60), (c * .12, e, 255)):
                m.polygon([(i * c - k, j * c), (i * c, j * c - k), (i * c + k, j * c), (i * c, j * c + k)], fill=f)
    l = RT.grained(big.resize((size, size), Image.LANCZOS), (RT.noise((size, size), 40, seed), .4), (RT.noise((size, size), 3, seed + 1), .2))
    gold = gold.resize((size, size), Image.LANCZOS)
    im = Image.composite(RT.lit(Ch.add(RT.raised(gold, 1.2), l, 2, 10), GOLD), RT.lit(l, IVORY), gold)
    _sheet['paving'] = im.convert('RGBA')
    return _sheet['paving']


# --------------------------------------------------------------------------- dressing the meshes of the map
def steel(size=64, seed=61):
    Image = RT._pil()[0]
    l = RT.grained(Image.new('L', (size, size), 168), (RT.noise((size, size), 2, seed), .5), (RT.noise((size, size), 16, seed + 1, 60), .8))
    return RT.lit(l, K.STEEL).convert('RGBA')


SOUNDS = ('SNDxDHLB',)
# how much of the model one repeat of a picture covers; None: it lies once over a face
TILES = {'wall': 170.0, 'paving': 84.0, 'rock': 150.0, 'planks': 58.0, 'gilt': 74.0, 'leaf': 58.0, 'bark': 46.0, 'twigs': 58.0, 'steel': 40.0, 'soil': 70.0, 'linen': 34.0, 'statue': 60.0, 'shingle': 88.0, 'drape': 34.0,
         'gate': None, 'banner': None, 'rings': None, 'sun': None}
# the pictures all buildings share: how they are made, does the player's colour show through them, file name
SHARED = {'trim': (lambda: sheet().im, True, 'Trim'), 'wall': (lambda: wall(), False, 'Wall'), 'paving': (lambda: paving(), False, 'Paving'),
          'rock': (lambda: RI.rock(ROCK, n=4, deep=.46), False, 'Rock'), 'planks': (lambda: RI.boards(WOOD), False, 'Planks'), 'gilt': (lambda: gilt(), False, 'Gilt'),
          'leaf': (lambda: RI.foliage(LEAF), False, 'Hedge'), 'bark': (lambda: RI.bark(BARK), False, 'Bark'), 'twigs': (lambda: RI.twigs(STRAW), False, 'Twigs'),
          'steel': (lambda: steel(), False, 'Steel'), 'soil': (lambda: RI.earth(SOIL), False, 'Soil'), 'linen': (lambda: RI.linen(), False, 'Linen'), 'statue': (lambda: RI.marble(), False, 'Marble'),
          'drape': (lambda: RI.drape(TILE, GOLD), True, 'Drape'),
          'shingle': (lambda: shingle(), True, 'Shingle'), 'gate': (lambda: RI.gate(WOOD, GOLD), False, 'Gate'),
          'banner': (lambda: RI.banner(TILE, GOLD), True, 'Banner'), 'rings': (lambda: RI.rings(WOOD), False, 'Rings'), 'sun': (lambda: sun(), True, 'SunFloor'),
          'veil': (lambda: _veil(), False, 'Veil'), 'vine': (lambda: RI.vine(RI.VINE), False, 'Vine')}
STAND = {'Sun Fury Tower': 'Stand 2'}
_hd = {}


def hd(name):
    if name not in _hd:
        _hd[name] = K.HD(name + '.mdx')
    return _hd[name]


def geo(model, *parts):
    """some parts of a building of the map as they stand there"""
    return posed(hd(model), parts, STAND.get(model, 'Stand'), .3)


def GILT(c):
    """gold: chased where there is room for it"""
    return 'gilt' if c.area > 260 and min(c.tall + 1, c.wide + 1) > 9 else ('gold', 'even')


def winged(look):
    """a tower with a wing at its top or ribbons round it: these are of gold"""
    return lambda c: GILT(c) if c.tall > 44 and not c.round and c.up < .5 else look(c)


def petals(c):
    """a dome in a flower of pale stone"""
    return ROOF(c) if c.round or c.up > .8 else ('marble', 'even')


STONE = style(slope='wall', rib=0)
ROOF = style(steep=.12, wall_='roof', bands=((5, 'gold'), (11, 'ivory')))
TOP = style(steep=.14, wall_='column', bands=((5, 'gold'), (13, 'ivory'), (24, 'scroll')))
SHAFT = style(wall_='column', bands=((5, 'gold'), (13, 'ivory'), (24, 'scroll')))
LIT = style(wall_='windows', slope='wall', rib=0, bands=((5, 'gold'), (13, 'ivory'), (22, 'scroll'), (30, 'arcade')))
PALE = only('marble', 'even')


def UPPER(c):
    """a round upper house with its dome in one: cut stone below the eaves, windows in its niches, tiles above"""
    if c.round and c.up < .3 and c.tall > 60:
        return 'windows', 'fit'
    if c.low > 190 * .7 and c.up > .3:
        return ROOF(c)
    return STONE(c)


GEM = only('crystal')
PLANK = only('planks')
RAW = only('rock')
FLAG = only('cloth')
IRON = only('steel')
TWIG = only('twigs')
GATE = only('gate')
BANNER = only('banner')


CRAG = lambda c: 'leaf' if c.up > .80 and c.area > 90 else 'rock'  # rock with green where it is flat
YARD = lambda c: 'soil' if c.up > .72 else 'wall'
SACK = only('linen')
DRAPE = only('drape')
ROUGH = lambda c: 'paving' if c.up > .75 else 'wall'


def LOG(c):
    """a trunk: bark all round, its rings where it is sawn through"""
    return 'rings' if abs(c.up) > .62 and c.area < 2400 and c.thin > 3.5 or c.round is None and c.thin > .4 * c.wide and c.area < 900 and abs(c.up) < .3 and c.tall < 34 else 'bark'


class Tower(Mason):
    """a building in the dress of the race"""
    tiles, shared = TILES, SHARED

    def __init__(self, name, spots_, box, camera, motes=(), **kw):
        Mason.__init__(self, DIR, name, spots_, box, camera, SOUNDS, motes, **kw)
        self.veil = dict(more=.2, amount=.66, tol=.075, least=11.0, most=64.0)
        self.steps = STONE

    def sheet(self):
        return sheet()


def tree(h, c, high, W, turn=0.0, tris=360, roots=False):
    """a tree of the golden woods, its foot at c"""
    M = 'BotanistGarden'
    if 'tree' not in h.pics:
        h.pic('tree', K.paint(hd(M), hd(M).part(2), cap=512, plain=False)[0], False, 'Tree')
    foot = geo(M, 4)
    mid = [(min(p[k] for p in foot.P) + max(p[k] for p in foot.P)) / 2 for k in (0, 1)]
    z, top = min(p[2] for p in foot.P) + 8, max(p[2] for p in geo(M, 3).P)
    s = high / (top - z)
    at = lambda g: moved(moved(g, 1.0, (-mid[0], -mid[1], -z)), s, c, turn)
    h.put(at(geo(M, 2)), 'tree', W, tris)
    if roots:
        h.put(at(geo(M, 4)), 'tree', W, tris // 5)
    h.put(at(geo(M, 3)), 'tree', W, filter_=1, flags=0x10)


def motes(name, c, wide, rate, rise=20.0, life=3.4, size=(2.4, 5.0, 1.6)):
    """specks of sunlight that rise"""
    return dict(name=name, picture='Textures\\GenericGlow1.blp', at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=22.0,
                colours=((1.0, .92, .55), (1.0, .78, .30), (.9, .45, .12)), alpha=(0, 210, 0), flags=0x8000)


# --------------------------------------------------------------------------- things of our own


VINES = {'shoot': (0, 0), 'grapes': (1, 0), 'leaves': (0, 1), 'both': (1, 1)}


def spray(h, W, kind, c, right, up, wide, high):
    """a card of vine leaves: its middle at c, along right and up"""
    i, j = VINES[kind]
    r, u = KB.unit(tuple(float(q) for q in right)), KB.unit(tuple(float(q) for q in up))
    P_ = [tuple(c[k] + r[k] * x * wide / 2 + u[k] * y * high / 2 for k in range(3)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    e = .006
    UV = [((i + x) / 2.0, (j + y) / 2.0) for x, y in ((e, 1 - e), (1 - e, 1 - e), (1 - e, e), (e, e))]
    h.put(F_.part(P_, UV, [(0, 1, 2), (0, 2, 3)], W, 80), 'vine', W, filter_=1, flags=0x10)


def bush(h, c, size, W, turn=0.0, tag='tree'):
    """the leaves of a tree of the golden woods close to the ground"""
    M = 'BotanistGarden'
    if 'tree' not in h.pics:
        h.pic('tree', K.paint(hd(M), hd(M).part(2), cap=512, plain=False)[0], False, 'Tree')
    g = geo(M, 3)
    box = [(min(p[k] for p in g.P), max(p[k] for p in g.P)) for k in range(3)]
    s_ = 2.0 * size / (box[0][1] - box[0][0])
    h.put(moved(moved(g, 1.0, (-sum(box[0]) / 2, -sum(box[1]) / 2, -box[2][0] - .18 * (box[2][1] - box[2][0]))), s_, c, turn), tag, W, filter_=1, flags=0x10)


FRONT = -35.0                                                   # where the doors of the big ones look


def front(u, v, z=0.0):
    """a place u towards the front of a building and v to the right of who looks at it"""
    c, s_ = math.cos(math.radians(FRONT)), math.sin(math.radians(FRONT))
    return u * c - v * s_, u * s_ + v * c, z


# --------------------------------------------------------------------------- the halls
def _lamp(z):
    """vessels of gold, what floats above z is a crystal"""
    return lambda c: ('crystal', 'fit') if c.low > z else GILT(c)


def hall():
    S, by = .84, (0, 0, 16)
    h = Tower('SunHall', RH.spots(250, (70, 60, 60), (70, -60, 60), (-70, 60, 90), (190, 0, 0)), (-190, -190, 0, 190, 190, 230),
              ((700, -250, 430), (0, 0, 110), 30))
    G = lambda *i: above(moved(geo('SilvermoonTownHall', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=60, late=.5)
    h.wear(G(10), STONE, B, 640)
    stairs(h, B, (0, 0, 0), -45.5, 3.5, [(175, 19.3), (184, 14.4), (193, 9.5), (202, 4.6)], -8)
    h.wear(G(17), only('paving'), B)
    h.wear(G(18, 19), PALE, B)
    h.wear(G(38), STONE, B, 320)
    H = h.part('House', (-40, 0, 20), 'out', .26, .58, high=240, late=.3)
    h.wear(G(7), LIT, H, 640)
    h.wear(G(39), GATE, H)
    h.wear(G(2), ROOF, H, 1200)
    h.wear(G(3), STONE, H, 440)
    C = h.part('Crown', (-30, 24, 150), 'down', .56, .78, high=300, late=.12)
    h.wear(G(4), GILT, C, 780)
    T_ = h.part('Spire', (-38, 146, 20), 'up', .34, .66, high=300, late=.2)
    h.wear(G(1), winged(SHAFT), T_, 900)
    h.wear(G(6), ROOF, T_, 800)
    h.wear(G(35), GILT, T_)
    U = h.part('Hut', (-24, -126, 20), 'up', .44, .70, high=130, late=.3)
    h.wear(G(8), STONE, U, 900)
    h.wear(G(5), ROOF, U, 440)
    P_ = h.part('Lights', (0, 0, 0), 'up', .60, .80, high=130, late=.36)
    h.wear(G(14), SHAFT, P_, 420)
    h.wear(G(23), _lamp(100 * S + 16), P_)
    for x, y in ((117, 4), (83, -67)):
        flag(h, P_, (x * S, y * S, 44 * S + 16), 96, 21, 50, FRONT)
    N = h.part('Trees', (0, 0, 0), 'up', .50, .90, high=200, late=.4)
    hedge(h, N, arc((0, 0, 19), 171, 24, 76, 12), 7, 17, 1)
    hedge(h, N, arc((0, 0, 19), 171, 130, 294, 36), 7, 17, 2)
    for x, y, high, turn in ((-172, -72, 122, 20), (-182, 70, 108, 140), (60, 160, 100, 80)):
        tree(h, (x * S, y * S, 22), high, N, turn, 460)
    return h


def keep():
    S, by = .78, (-10, 0, 6)
    h = Tower('SunKeep', RH.spots(330, (80, 60, 60), (80, -60, 60), (-80, 60, 120), (190, 0, 0)), (-190, -190, 0, 190, 190, 300),
              ((800, -280, 500), (0, 0, 140), 30))
    G = lambda *i: above(moved(geo('SilvermoonKeep', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .30, high=60, late=.5)
    h.wear(G(0), STONE, B, 1500)
    h.wear(G(2), SHAFT, B, 1000)
    h.wear(G(27), lambda c: 'leaf' if c.up > .3 or c.area < 60 else 'planks', B, 420)
    H = h.part('House', (-20, 0, 20), 'out', .22, .50, high=240, late=.3)
    h.wear(G(13), LIT, H, 640)
    h.wear(above(moved(geo('SilvermoonTownHall', 39), S, (by[0], by[1] - 2 * S, by[2] + S))), GATE, H)
    h.wear(G(4), STONE, H, 440)
    h.wear(G(14), STONE, H, 860)
    h.wear(G(7), ROOF, H, 440)
    D_ = h.part('Dome', (-14, 18, 100), 'down', .42, .64, high=300, late=.14)
    h.wear(G(8), UPPER, D_, 1500)
    h.wear(G(9), only('windows'), D_)
    h.wear(G(39), GATE, D_)
    C = h.part('Crown', (-30, 24, 200), 'down', .62, .82, high=360, late=.08)
    h.wear(G(5), GILT, C, 1100)
    h.wear(G(12), _lamp(262 * S + 6), C, 620)
    T_ = h.part('Spire', (-38, 146, 20), 'up', .34, .66, high=360, late=.2)
    h.wear(G(3), winged(SHAFT), T_, 1100)
    h.wear(G(11), ROOF, T_, 800)
    P_ = h.part('Blades', (40, -146, 110), 'up', .60, .80, high=220, late=.16)
    h.wear(G(6), GILT, P_, 860)
    h.wear(G(10), GEM, P_)
    for x, y in ((117, 2), (83, -69)):
        flag(h, P_, (x * S + by[0], y * S, 44 * S + by[2]), 100, 21, 50, FRONT)
    N = h.part('Trees', (0, 0, 0), 'up', .50, .90, high=200, late=.4)
    for x, y, z, high, turn in ((-117, -108, 36, 116, 20), (-156, 119, 46, 122, 140), (-47, -213, 30, 84, 60)):
        tree(h, (x * S + by[0], y * S, z * S + by[2]), high, N, turn, 460)
    return h


def castle():
    S, by = .76, (-8, 0, 4)
    h = Tower('SunPalace', RH.spots(470, (90, 60, 80), (90, -60, 80), (-90, 60, 160), (190, 0, 0)), (-190, -190, 0, 190, 190, 380),
              ((980, -330, 600), (0, 0, 200), 31))
    G = lambda *i: above(moved(geo('SilvermoonCastle', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .28, high=60, late=.5)
    h.wear(G(0), STONE, B, 1300)
    h.wear(G(1), SHAFT, B, 900)
    R = h.part('Ring', (0, 0, 20), 'up', .16, .36, high=110, late=.4)
    h.wear(G(11), STONE, R, 300)
    h.wear(G(12), STONE, R, 1000)
    h.wear(G(13), STONE, R, 460)
    H = h.part('House', (-20, 0, 20), 'out', .24, .48, high=240, late=.3)
    h.wear(G(18), LIT, H, 500)
    h.wear(G(15), LIT, H, 420)
    h.wear(G(19), STONE, H, 760)
    h.wear(G(8), ROOF, H, 420)
    D_ = h.part('Dome', (-14, 18, 100), 'down', .40, .60, high=300, late=.16)
    h.wear(G(9), UPPER, D_, 1200)
    h.wear(G(10), only('windows'), D_)
    h.wear(G(26), GATE, D_)
    h.wear(G(24), petals, D_, 800)
    h.wear(G(25), GILT, D_, 760)
    h.wear(G(17), _lamp(248 * S), D_, 480)
    K_ = h.part('Keep', (-14, 18, 240), 'down', .54, .74, high=520, late=.10)
    h.wear(G(5), LIT, K_, 1200)
    h.wear(G(6), BANNER, K_)
    h.wear(G(21), ROOF, K_, 640)
    C = h.part('Crown', (-20, 18, 400), 'down', .70, .86, high=640, late=.04)
    h.wear(G(14), GILT, C, 980)
    T_ = h.part('Spires', (-60, 0, 20), 'up', .32, .64, high=420, late=.2)
    h.wear(G(2), winged(SHAFT), T_, 1500)
    h.wear(G(16), ROOF, T_, 1500)
    h.wear(G(3), SHAFT, T_, 1000)
    h.wear(G(4), LIT, T_, 640)
    h.wear(G(7), GILT, T_, 900)
    return h


# --------------------------------------------------------------------------- the others
def _row(h, W, a, b, seed=1, high=25.0, posts=3):
    """vines on wires between stakes, from a to b on the ground"""
    d = KB.unit((b[0] - a[0], b[1] - a[1], 0.0))
    side = (-d[1], d[0], 0.0)
    long = math.dist(a, b)
    at = lambda f, s_=0.0, z=0.0: (a[0] + d[0] * long * f + side[0] * s_, a[1] + d[1] * long * f + side[1] * s_, a[2] + z)
    for i in range(posts):
        f = i / (posts - 1.0)
        beam(h, W, at(f, 0, -1), at(f, 0, high + 1), 2.3, 2.3)
    hedge(h, W, [at(.02, 0, high * .40), at(.98, 0, high * .40)], 3.8, high * .60, seed)
    n = max(3, int(round(long / 11.0)))
    for i in range(n):
        f = (i + .5) / n
        for s_ in (1, -1):
            kind = 'both' if (i + (s_ > 0) + seed) % 2 else 'shoot'
            spray(h, W, kind, at(f, s_ * 4.6, high * (.62 if kind == 'both' else .80)), d, (side[0] * -s_ * .34, side[1] * -s_ * .34, 1), long / n * 1.5, high * .72)
    for i in range(n - 1):
        spray(h, W, 'leaves', at((i + 1.0) / n, 0, high * 1.02), d, (side[0], side[1], .10), long / n * 1.25, 12.0)


def farm():
    """a round house of the vintner behind rows of vines"""
    h = Tower('GoldenVineyard', RH.spots(130, (30, 20, 40), (30, -20, 40), (-30, 20, 60), (80, 0, 0)), (-62, -62, 0, 62, 62, 110),
              ((400, -150, 260), (0, 0, 50), 30))
    B = h.part('Ground', (0, 0, 0), 'out', .02, .30, high=16, late=.6)
    lathe(h, B, [(63, -8), (61.5, 3), (59, 4.6), (55.5, 4.6), (55, 3.2), (0, 4.4)], ['marble', 'gold', 'marble', 'marble', 'soil'], 28)
    for i, (u, v, r) in enumerate(((57, 0, 7.5), (45, 1.6, 6.4), (34, -1.4, 6.8), (22.5, 1.2, 6.2), (11, -.6, 7.0))):    # stepping stones
        p = front(u, v, 3.4)
        lathe(h, B, [(r, 0), (r * .94, 1.9), (0, 2.0)], ['marble', 'paving'], 7, p, i * 1.3)
    c = front(-20, 2)
    S = .70
    H = h.part('House', (c[0], c[1], 0), 'out', .16, .55, high=90, late=.4)
    lathe(h, H, [(27, 2), (26.4, 8), (24.4, 9.6), (22.6, 40), (24.4, 41.6), (25.6, 46), (0, 46)], ['scroll', 'gold', 'windows', 'gold', 'ivory', 'marble'], 20, (c[0], c[1], 0), .16)
    for v in (-1, 1):
        p = front(-20 + 26.5, 2 + 8.6 * v)
        lathe(h, H, [(2.6, 4), (2.0, 7), (1.7, 28), (2.7, 31), (0, 31)], ['gold', 'column', 'gold', 'gold'], 7, (p[0], p[1], 0))
    for k, z_ in ((11, 31), (7, 34.5), (3.6, 37.5)):            # a stepped gable over the door
        beam(h, H, front(-20 + 25.4, 2 - k, z_), front(-20 + 25.4, 2 + k, z_), 6, 3.8, 'gold' if k == 11 else 'marble')
    w = [front(-20 + 25.6, 2 + v, z_) for v, z_ in ((-8.2, 5), (8.2, 5), (8.2, 31), (-8.2, 31))]
    h.put(F_.part(w, [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], H, 30), 'gate', H)
    R = h.part('Roof', (c[0], c[1], 44), 'down', .50, .80, high=150, late=.2)
    g = geo('SilvermoonTownHall', 5)
    m = _middle(g)
    h.wear(moved(moved(g, 1.0, (m[0], m[1], -min(p[2] for p in g.P))), S, (c[0], c[1], 38)), ROOF, R, 520)
    V = h.part('Vines', (0, 0, 4), 'up', .55, .92, high=40, late=.5)
    for i, (u, v0, v1) in enumerate(((46, 11, 30), (46, -30, -11), (29, 11, 44), (29, -44, -11), (11, 28, 53), (11, -53, -28))):
        _row(h, V, front(u, v0, 4), front(u, v1, 4), i + 1, 19.0, 2 if v1 - v0 < 22 else 3)
    N = h.part('Tree', (0, 0, 4), 'up', .55, .90, high=100, late=.4)
    p = front(-36, -33)
    tree(h, (p[0], p[1], 4), 74, N, 40, 200)
    T_ = h.part('Casks', (0, 0, 4), 'size', .76, .96, high=40, late=.5)
    for u, v, r, k in ((-26, 38, 7.0, 17), (-13, 41, 5.6, 14), (-40, 33, 5.6, 14)):
        barrel(h, T_, front(u, v, 4), r, k)
    p = front(-10, -36, 4)
    crate(h, T_, p, (13, 11, 8), 20)
    spray(h, T_, 'grapes', (p[0], p[1], p[2] + 10), (1, .3, .25), (0, 1, .1), 14, 14)
    spray(h, T_, 'leaves', (p[0], p[1], p[2] + 9), (1, -.4, 0), (.2, 1, 0), 14, 12)
    return h


def altar():
    S, by = 1.0, (10, -14, 0)
    h = Tower('AltarOfDawn', RH.spots(190, (60, 50, 60), (60, -50, 60), (-60, 50, 90), (160, 0, 0)), (-110, -110, 0, 110, 110, 170),
              ((560, -200, 340), (0, 0, 90), 30))
    G = lambda *i: above(moved(geo('ElvenAltar', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .40, high=70, late=.5)
    h.wear(G(0), STONE, B, 1500)
    V = h.part('Statue', (-22, 0, 56), 'up', .40, .70, high=180, late=.2)
    h.wear(G(1), lambda c: STONE(c) if c.wide > 84 or c.low < 58 and c.wide > 60 else (GILT(c) if c.area < 60 and c.low > 140 else ('statue', 'even')), V, 3400, crease=62)
    A = h.part('Arch', (-22, 20, 40), 'down', .60, .86, high=200, late=.12)
    h.wear(G(4, 5), SHAFT, A)
    h.wear(G(6, 7, 8), GILT, A)
    h.wear(G(9), GILT, A, 360)
    h.wear(G(10, 11, 12, 13), GEM, A)
    return h


def _rack(h, W, S, by, turn=0.0, armour=False):
    """a stand with the blades (or the armour) of the smiths at `by`"""
    M = 'ElvenBlacksmith'
    all_ = [geo(M, i) for i in ((5, 9, 10, 11, 12) if armour else (6, 7, 8))]
    g = KB.join(*all_)
    m = _middle(g)
    foot = min(p[2] for p in g.P)
    at = lambda q: moved(moved(q, 1.0, (m[0], m[1], -foot)), S, by, turn)
    h.wear(at(all_[0]), PLANK, W, 200)
    for i, q in enumerate(all_[1:]):
        h.wear(at(q), (GILT if i < 2 else IRON) if armour else IRON, W, (320 if i == 1 else 130) if armour else 260)


def garrison():
    S, by = 1.14, (0, 4, 4)
    h = Tower('SunguardGarrison', RH.spots(280, (70, 50, 60), (70, -50, 60), (-70, 50, 100), (170, 0, 0)), (-140, -140, 0, 140, 140, 220),
              ((660, -240, 410), (0, 0, 110), 30))
    G = lambda *i: above(moved(geo('Hec_HighElf_ArcaneArts4', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=80, late=.5)
    wall_ = G(39)
    h.wear(wall_, STONE, B, 900)
    h.wear(G(37), only('paving'), B)
    h.wear(G(36, 38), PALE, B)
    h.wear(G(1), STONE, B)
    h.wear(G(5), dropped(STONE, flat), B)
    H = h.part('House', (-16, -8, 50), 'out', .28, .56, high=190, late=.3)
    h.wear(G(22), LIT, H, 1500)
    h.wear(G(26), STONE, H, 420)
    h.wear(G(23), ROOF, H)
    h.wear(G(24, 25, 27), GATE, H)
    D_ = h.part('Dome', (-16, -8, 140), 'down', .50, .74, high=290, late=.12)
    h.wear(G(29), ROOF, D_, 1700)
    T_ = h.part('Towers', (-60, -40, 0), 'up', .36, .66, high=330, late=.2)
    for i in (30, 31):
        g = G(i)
        body = within(g, lambda x, y, z: z < 238 * S)
        h.wear(body, TOP, T_, 640)
        top = max(body.P, key=lambda p: p[2])
        lathe(h, T_, [(0, 0), (3.4, 0), (4.6, 3.5), (2.2, 7), (2.0, 11), (5.4, 19), (0, 44)], ['gold'] * 6, 8, (top[0], top[1], top[2] - 5))
    for i in (32, 33, 34, 35):
        h.wear(G(i), GILT, T_, 180)
    L_ = h.part('Lights', (40, 40, 60), 'up', .60, .84, high=140, late=.34)
    for i in (10, 12, 8, 16):
        h.wear(G(i), STONE, L_, 300)
    for i in (20, 21):
        h.wear(G(i), ROOF, L_, 160)
    h.wear(G(3, 19), GEM, L_)
    top = 59 * S + 4                                            # the floor of the terrace
    for deg in (-62, -28, 6):                                   # banners down the wall of the terrace
        r = reach(wall_, deg, top - 30)
        if r > 60:
            q = max(r, reach(wall_, deg, top - 8), reach(wall_, deg, top - 52)) + 2.5
            cloth(h, L_, (q * math.cos(math.radians(deg)), q * math.sin(math.radians(deg)), top - 8), 25, 50, deg, 2.0)
    _rack(h, L_, .95, (62, -74, top), 0)
    _rack(h, L_, .95, (104, -38, top), 40, True)
    return h


def mill():
    """a long roof over the saw, the kiln and the logs of the golden woods round it"""
    S, by = .80, (-10, 10, 16)
    h = Tower('GoldenwoodMill', RH.spots(270, (60, 50, 50), (60, -50, 50), (-60, 50, 90), (160, 0, 0)), (-140, -140, 0, 140, 140, 200),
              ((620, -230, 390), (0, 0, 90), 30))
    G = lambda *i: above(moved(geo('ElvenLumberMill', *i), S, by))
    z = lambda v: v * S + by[2]
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=60, late=.5)

    def ground(p):
        w = size_of(p)
        if w[2] > 40 * S and max(w[0], w[1]) < 30 * S:
            return LOG
        return YARD if max(w[0], w[1]) > 120 * S else (PLANK if len(p.T) <= 12 and max(w) > 3 * sorted(w)[1] else RAW)
    h.sort(G(13), ground, B, 1500)
    h.sort(G(18), lambda p: ROUGH if max(size_of(p)) > 60 * S else PALE, B, 900)
    H = h.part('House', (-10, 0, 30), 'out', .24, .50, high=150, late=.3)
    h.wear(G(14), only('wall'), H)
    h.wear(G(22), only('dark'), H)
    h.wear(G(11), only('planks'), H)
    h.wear(G(19), PALE, H, 420)

    def wing(p):
        w = size_of(p)
        if p.at[1][1] < 6 * S + by[1] and p.at[2][1] < z(82):
            return PLANK if w[2] > 38 * S else IRON             # a fork that leans there
        if p.at[2][0] > z(48) and max(w) < 40 * S and p.at[0][0] > 80 * S + by[0]:
            return GILT                                         # the lantern
        return STONE
    h.sort(G(1), wing, H, 900)
    R = h.part('Roof', (-10, 0, 120), 'down', .44, .68, high=280, late=.14)
    h.wear(G(3), lambda c: ('shingle', 8) if c.area > 60 else ('gold', 'even'), R)
    h.wear(G(2), GILT, R)
    h.wear(G(8, 16), GILT, R, 900)
    h.wear(G(21, 7), PLANK, R)
    U = h.part('Hut', (-20, 60, 50), 'out', .36, .62, high=140, late=.3)
    tiny = lambda p: max(size_of(p)) < 5.0 * S
    h.sort(G(17), lambda p: None if tiny(p) else (ROOF if p.at[2][1] > z(112) and max(size_of(p)) > 40 * S else (GILT if len(p.T) > 60 and max(size_of(p)) < 40 * S else LIT)), U, 1500)
    F = h.part('Kiln', (30, -90, 30), 'up', .40, .66, high=170, late=.3)
    h.wear(G(4), STONE, F)
    h.wear(G(5), only('planks'), F)
    h.sort(G(6), lambda p: only('ember') if len(p.T) <= 2 else IRON, F)
    h.sort(G(9), lambda p: STONE if len(p.T) > 90 and size_of(p)[0] > 20 * S else (GILT if len(p.T) > 150 else PALE), F, 1300)
    V = h.part('Wood', (0, 0, 30), 'up', .60, .90, high=110, late=.36)
    h.sort(G(12), lambda p: LOG if len(p.T) in (296,) else (IRON if len(p.T) in (506, 208) else (GILT if len(p.T) in (154, 204, 96) else PLANK)), V, 1500)
    h.wear(G(10), LOG, V, 260)

    def goods(p):
        n = len(p.T)
        return GILT if n == 280 else LOG if n == 204 else TWIG if n == 192 else SACK if n == 126 else PLANK
    h.sort(G(15), goods, V, 2400)
    h.wear(G(0), RAW, V, 300)
    return h


def forge():
    S, by = .98, (6, 6, 6)
    h = Tower('SunsteelForge', RH.spots(200, (60, 50, 50), (60, -50, 50), (-60, 50, 90), (150, 0, 0)), (-120, -120, 0, 120, 120, 170),
              ((560, -210, 350), (0, 0, 78), 30), [motes('Sparks', (16, -28, 26), 22, 11, 46.0, 1.3, (1.6, 2.4, .8))])
    G = lambda *i: above(moved(geo('ElvenBlacksmith', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=50, late=.5)
    h.wear(G(0), STONE, B, 1500)
    h.wear(G(25, 13), PALE, B)
    h.wear(G(14, 17), STONE, B, 900)
    h.wear(G(16), PLANK, B)
    h.sort(G(20), lambda p: GILT if min(size_of(p)[:2]) < 8 * S else SHAFT, B, 640)
    H = h.part('House', (-30, 30, 30), 'out', .28, .56, high=140, late=.3)
    h.sort(G(1), lambda p: SHAFT if size_of(p)[2] > 50 * S and size_of(p)[0] < 40 * S else STONE, H)
    h.sort(G(28), lambda p: GILT if p.at[2][0] > 60 * S else (STONE if size_of(p)[2] > 90 * S else PLANK), H, 640)
    D_ = h.part('Dome', (-30, 30, 90), 'down', .50, .74, high=220, late=.14)
    h.wear(G(24), ROOF, D_, 1100)
    h.wear(G(3), GILT, D_, 700)
    h.sort(G(26), lambda p: DRAPE if len(p.T) > 300 else GILT, D_, 800)
    T_ = h.part('Tools', (40, 0, 30), 'up', .60, .88, high=90, late=.36)
    h.sort(G(4), lambda p: IRON if len(p.T) == 512 else GILT, T_, 1100)
    h.wear(G(5, 6), PLANK, T_, 700)
    h.wear(G(7, 8), IRON, T_, 420)
    h.wear(G(9, 10, 11, 12, 15), GILT, T_, 1000)
    h.sort(G(18), lambda p: DRAPE if len(p.T) > 160 else PLANK, T_, 520)
    h.wear(G(21), TWIG, T_, 300)
    h.wear(G(29), GILT, T_, 300)
    h.wear(G(30), IRON, T_, 520)
    h.wear(G(27), RAW, T_, 260)
    h.wear(G(31), only('ember'), T_)                            # what runs from the beak into the basin
    rim = G(13)
    c = [-q for q in _middle(rim)]
    z = max(p[2] for p in rim.P) - 5
    lathe(h, T_, [(35 * S, z), (0, z + .6)], ['ember'], 18, (c[0], c[1], 0))
    h.wear(G(2, 19), only('dark'), T_)
    shine(h, 'Fire', (c[0], c[1], z + 14), 36, next(iter(T_)), low=.76, high=1.12, ms=1500)
    return h


def atelier():
    S, by = 1.02, (6, 6, 2)
    h = Tower('ArcaneAtelier', RH.spots(250, (70, 50, 60), (70, -50, 60), (-70, 50, 100), (170, 0, 0)), (-140, -140, 0, 140, 140, 210),
              ((640, -240, 400), (0, 0, 100), 30))
    G = lambda *i: above(moved(geo('Hec_HighElf_ArcaneAssembler3', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=70, late=.5)
    wall_ = G(36, 37, 38, 39)
    h.wear(wall_, STONE, B)
    h.wear(G(35, 5), only('paving'), B)
    h.wear(G(1), STONE, B, 640)
    h.wear(G(9), STONE, B)
    a, b, c, d = [tuple(p) for p in G(4).P[:4]]                 # a ramp that becomes a stair
    n = 9
    P_, T = [], []
    for i in range(n):
        f0, f1 = i / float(n), (i + 1) / float(n)
        lo, hi = [[tuple(p[k] + (q[k] - p[k]) * f for k in range(3)) for p, q in ((a, c), (b, d))] for f in (f0, f1)]
        j = len(P_)
        z0, z1 = lo[0][2], hi[0][2]
        P_ += [(lo[0][0], lo[0][1], z0), (lo[1][0], lo[1][1], z0), (lo[1][0], lo[1][1], z1), (lo[0][0], lo[0][1], z1), (hi[1][0], hi[1][1], z1), (hi[0][0], hi[0][1], z1)]
        T += [(j, j + 1, j + 2), (j, j + 2, j + 3), (j + 3, j + 2, j + 4), (j + 3, j + 4, j + 5)]
    st = F_.part(P_, [(0.0, 0.0)] * len(P_), T, B, 30)
    if st.N[0][0] * (a[0] - c[0]) + st.N[0][1] * (a[1] - c[1]) < 0:
        st = F_.part(P_, [(0.0, 0.0)] * len(P_), [t[::-1] for t in T], B, 30)
    h.wear(st, STONE, B)
    H = h.part('House', (-8, -20, 50), 'out', .28, .54, high=150, late=.3)
    h.wear(G(10), STONE, H)
    h.wear(G(11, 12), GILT, H)
    h.wear(G(14, 15, 16), only('scroll'), H)
    for i in (18, 19, 20, 21):
        h.wear(G(i), over(62 * S, GILT, SHAFT), H, 300)
    h.wear(G(22, 23, 24, 25), GILT, H, 420)
    T_ = h.part('Towers', (0, 0, 40), 'up', .40, .68, high=240, late=.2)
    blade = lambda p: inside(p, (-34 * S, 30 * S), (-46 * S, 6 * S), (150 * S, 999))
    look = dropped(over(216, GILT, TOP), flat)
    for i in (13, 17, 32, 33):
        h.sort(G(i), lambda p: GILT if blade(p) else look, T_, 760)
    D_ = h.part('Dome', (-8, -22, 120), 'down', .56, .82, high=240, late=.12)
    h.wear(G(26), STONE, D_, 640)
    h.wear(G(27), only('arcade'), D_)
    h.wear(G(28, 29), PALE, D_, 460)
    h.wear(G(30), ROOF, D_)
    h.wear(G(34), GILT, D_, 300)
    h.wear(G(31), GILT, D_, 900)
    return h


def sanctum():
    """a round terrace with the sun in its floor; over it hangs a great crystal, four smaller ones stand round it"""
    S, by = .78, (0, 0, 32)
    h = Tower('SanctumOfTheSun', RH.spots(250, (60, 50, 50), (60, -50, 50), (-60, 50, 90), (160, 0, 0)), (-140, -140, 0, 140, 140, 200),
              ((640, -240, 400), (0, 0, 90), 30), [motes('Motes', (0, 0, 40), 80, 9)])
    G = lambda *i: above(moved(geo('Elvenmain1', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .46, high=80, late=.4)
    low = within(G(0), lambda x, y, z: z < 84)
    h.wear(low, style(bands=((4.5, 'gold'), (12, 'ivory'), (22, 'scroll'), (60, 'arcade'))), B, 2400)
    top = max(p[2] for p in within(low, lambda x, y, z: x * x + y * y < 60 * 60 and z > 0).P)
    h.put(disc((0, 0, top + 1.5), 112, 32, 1.0), 'sun', B)
    C = h.part('Gems', (0, 0, 60), 'up', .46, .72, high=240, late=.2)
    h.wear(within(G(0), lambda x, y, z: z >= 84), over(100, GEM, GILT), C, 640)
    L = h.life
    a = h.part('Heart', (0, 0, top + 74), 'size', .66, .90, high=200, late=.06)
    k = h.limb('HeartTurn', L.hover(5, 4200), L.turning(16000), at=(0, 0, top + 74), on=next(iter(a)))
    g = geo('SilvermoonKeep', 10)
    m = _middle(g)
    zs = [p[2] for p in g.P]
    h.wear(moved(g, .92, (m[0] * .92, m[1] * .92, top + 74 - .92 * (min(zs) + max(zs)) / 2)), GEM, {k: 1.0})
    for i, (r, tilt, ms, way) in enumerate(((44, 24, 9000, 1), (56, -34, 13000, -1))):
        q = math.radians(tilt)
        b = h.limb('Ring%d' % i, L.turning(ms, way), at=(0, 0, top + 74), on=k)
        hoop(h, {b: 1.0}, (0, 0, top + 74), r, 1.6, 4.4, 36, ((1, 0, 0), (0, math.cos(q), -math.sin(q)), (0, math.sin(q), math.cos(q))))
    shine(h, 'Light', (0, 0, top + 74), 92, next(iter(a)), 'Blue_Glow2')
    return h


def aviary():
    S, by = .54, (0, 0, 24)
    h = Tower('HawkSpire', RH.spots(330, (40, 40, 60), (40, -40, 60), (-40, 40, 140), (110, 0, 0)), (-90, -90, 0, 90, 90, 280),
              ((700, -260, 430), (0, 0, 150), 30))
    G = lambda *i: above(moved(geo('Hatchery', *i), S, by))
    B = h.part('Rock', (0, 0, 0), 'out', .02, .34, high=120, late=.5)
    h.sort(G(5), lambda p: STONE if len(p.T) == 404 else CRAG, B, 2200)
    T_ = h.part('Tower', (0, 0, 0), 'up', .26, .56, high=240, late=.3)
    h.wear(G(7), LIT, T_, 1100)
    h.wear(G(8), STONE, T_)
    h.wear(G(9), GILT, T_)
    h.wear(G(2), SHAFT, T_, 640)
    N = h.part('Nest', (0, 0, 220), 'down', .54, .84, high=360, late=.10)
    h.wear(G(13), STONE, N)
    h.wear(G(1), GILT, N)
    h.wear(G(0), TWIG, N, 1200, 80)
    h.wear(G(12), PALE, N)
    h.wear(G(4), GILT, N, 1300)
    h.wear(G(3), BANNER, N)
    for x, y, r, turn in ((-52, 46, 17, 10), (30, -60, 15, 80), (58, 30, 13, 200)):
        bush(h, (x, y, 20), r, B, turn)
    return h


def garden():
    S, by = .84, (8, 4, 2)
    h = Tower('BotanistsGarden', RH.spots(210, (50, 40, 50), (50, -40, 50), (-50, 40, 90), (150, 0, 0)), (-120, -120, 0, 120, 120, 170),
              ((560, -210, 350), (0, 0, 80), 30))
    G = lambda *i: above(moved(geo('BotanistGarden', *i), S, by))
    B = h.part('Rock', (0, 0, 0), 'out', .02, .34, high=60, late=.5)
    h.wear(G(10), CRAG, B, 1500)
    h.wear(G(0), STONE, B, 1500)
    P_ = h.part('Pillars', (0, 0, 0), 'up', .34, .64, high=80, late=.4)
    h.wear(G(5), SHAFT, P_, 2600)
    h.wear(G(6), GILT, P_, 1200)
    h.wear(G(11), GILT, P_, 640)
    T_ = h.part('Tree', (0, 0, 40), 'up', .50, .90, high=200, late=.3)
    tree(h, (6, -2, 34), 166, T_, 0, 1300, True)
    for x, y, r, turn in ((-140, 34, 30, 0), (-78, -76, 24, 60), (-60, 104, 27, 130), (60, 104, 20, 210), (102, 58, 17, 300)):
        bush(h, (x * S + by[0], y * S + by[1], 12), r, B, turn)
    return h


def _middle(g):
    return tuple(-(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in (0, 1))


def _set(g, scale, z, turn=0.0, c=(0, 0)):
    """a mesh with its middle over c and its foot at z"""
    m = _middle(g)
    return moved(moved(g, 1.0, (m[0], m[1], -min(p[2] for p in g.P))), scale, (c[0], c[1], z), turn)


def _tower(parts, x, y, top=None):
    """the pieces of the castle whose middle lies within x and y"""
    out = []
    for i in parts:
        for p in P.pieces(geo('SilvermoonCastle', i)):
            if inside(p, x, y) and (top is None or p.at[2][0] < top):
                q = KB.tidy(p)
                q.at, q.part = p.at, i
                out.append(q)
    return out


def _stand(ps, S):
    """the way pieces of the castle go to stand on their own at the size S"""
    lo = [min(p.at[k][0] for p in ps) for k in range(3)]
    foot = [p for p in ps if p.at[2][0] < lo[2] + 30]
    m = [(min(p.at[k][0] for p in foot) + max(p.at[k][1] for p in foot)) / 2 for k in (0, 1)]
    return lambda g: moved(moved(g, 1.0, (-m[0], -m[1], -lo[2])), S)


def guard():
    """a slender tower with an open lantern under its blue cap; its later tier wears a crown of blades"""
    S = .50
    h = Tower('GuardTower', RH.spots(220, (30, 30, 40), (30, -30, 40), (-30, 30, 100), (70, 0, 0)), (-60, -60, 0, 60, 60, 190),
              ((500, -185, 325), (0, 0, 98), 30), tiers=2)
    ps = _tower((3,), (-215, -90), (50, 170), 300) + _tower((2,), (-165, -140), (100, 125))
    caps = _tower((16,), (-195, -110), (70, 150))
    at = _stand(ps, S)
    T_ = h.part('Tower', (0, 0, 0), 'up', .02, .60, high=140, late=.4)
    h.wear(at(KB.join(*ps)), SHAFT, T_, 1900)
    top = max(p[2] for p in at(KB.join(*[p for p in ps if p.at[2][1] < 250])).P)
    R = h.part('Roof', (0, 0, top), 'down', .55, .85, high=230, late=.15)
    h.wear(at(KB.join(*caps)), ROOF, R, 700)
    h.life.tier = 2
    C = h.part('Blades', (0, 0, 60), 'up', .20, .80, high=230, late=.10)
    h.wear(_set(geo('SilvermoonKeep', 6), 1.16, 66), GILT, C, 1000)
    return h


def sky():
    """a round tower with a blue cap and a crystal that floats above it; its later tier spreads two wings"""
    S = .56
    h = Tower('SkyfuryTower', RH.spots(260, (30, 30, 40), (30, -30, 40), (-30, 30, 100), (70, 0, 0)), (-60, -60, 0, 60, 60, 210),
              ((540, -200, 345), (0, 0, 116), 30), tiers=2)
    ps = [p for p in _tower((2,), (-100, 10), (120, 240)) if p.at[2][1] < 265]
    caps = _tower((16,), (-80, -10), (140, 210))
    at = _stand(ps, S)
    T_ = h.part('Tower', (0, 0, 0), 'up', .02, .60, high=170, late=.4)
    h.wear(at(KB.join(*ps)), SHAFT, T_, 1500)
    R = h.part('Top', (0, 0, 130), 'down', .55, .85, high=250, late=.12)
    cap = at(KB.join(*caps))
    h.wear(cap, ROOF, R, 800)
    top = max(p[2] for p in cap.P)
    L = h.life
    k = h.limb('GemTurn', L.hover(3, 3600), L.turning(11000), at=(0, 0, top + 24), on=next(iter(R)))
    h.wear(_set(geo('ElvenAltar', 10), .92, top + 8), GEM, {k: 1.0})
    L.tier = 2
    C = h.part('Wings', (0, 0, 120), 'up', .20, .80, high=280, late=.10)
    wing = [p for p in P.pieces(geo('SilvermoonTownHall', 4)) if len(p.T) in (178, 63)]
    h.wear(_set(KB.join(*[KB.tidy(p) for p in wing]), .78, 118), GILT, C, 760)
    return h


def _ribbons(im):
    """the red cloth of the tower takes the player's colour"""
    h, s, v = im.convert('RGB').convert('HSV').split()
    Ch = RT._pil()[1]
    red = h.point(lambda x: 255 if x < 13 or x > 238 else 0)
    return Ch.multiply(red, Ch.multiply(s.point(lambda x: max(0, min(255, (x - 110) * 5))), v.point(lambda x: min(255, x * 5))))


def sunfury():
    """the tower the light of the sun is gathered in, with the picture it has in the map"""
    S = .80
    M = 'Sun Fury Tower'
    h = Tower('SunfuryTower', RH.spots(240, (30, 30, 40), (30, -30, 40), (-30, 30, 100), (70, 0, 0)), (-60, -60, 0, 60, 60, 220),
              ((540, -200, 340), (0, 0, 112), 30), [motes('Motes', (0, 0, 120), 26, 9)], tiers=2)
    pale = lambda im: K.dye(im, [(0, (40, 32, 34)), (40, (112, 98, 92)), (90, (190, 176, 160)), (150, (238, 228, 212)), (255, (255, 253, 244))], sat=(0, 74), val=(12, 255))
    h.painted('sunfury', hd(M), hd(M).part(0), 512, 'SunfuryTower', change=pale, his=_ribbons)
    g = geo(M, 0)
    m = _middle(within(g, lambda x, y, z: -5 < z < 30))
    g = above(moved(moved(g, 1.0, (m[0], m[1], 0)), S))
    T_ = h.part('Tower', (0, 0, 0), 'up', .02, .70, high=250, late=.3)
    h.put(g, 'sunfury', T_, 3000)
    top = max(p[2] for p in g.P)
    shine(h, 'Sun', (0, 0, top - 24), 60, 0)
    h.life.tier = 2
    C = h.part('Halo', (0, 0, top - 24), 'size', .20, .80, high=260, late=.05)
    b = h.limb('HaloTurn', h.life.turning(12000), at=(0, 0, top - 24), on=next(iter(C)))
    q = math.radians(18)
    hoop(h, {b: 1.0}, (0, 0, top - 24), 40, 1.6, 4.0, 28, ((1, 0, 0), (0, math.cos(q), -math.sin(q)), (0, math.sin(q), math.cos(q))))
    hoop(h, {b: 1.0}, (0, 0, top - 24), 50, 1.4, 3.2, 28, ((math.cos(q), 0, math.sin(q)), (0, 1, 0), (-math.sin(q), 0, math.cos(q))))
    return h


def barricade():
    """a pillar with a crystal between four small ones, light strung from one to the other"""
    h = Tower('MagicBarricade', RH.spots(110, (30, 20, 30), (30, -20, 30), (-30, 20, 40), (60, 0, 0)), (-60, -60, 0, 60, 60, 90),
              ((340, -120, 220), (0, 0, 42), 30), seqs=RH.WARD)
    L = h.life
    W = h.part('Post', (0, 0, 0), 'up', 0, .7, high=90, late=.3)
    lathe(h, W, [(21, 0), (20, 7), (14.5, 9), (13, 30), (10, 33), (8.5, 46), (13, 52), (13, 57), (0, 58)],
          ['scroll', 'gold', 'arcade', 'gold', 'column', 'gold', 'gold', 'gold'], 12, (0, 0, 0))
    X = h.limb('Gem', h.life.hover(2.5, 3000), h.life.turning(9000), at=(0, 0, 80), on=next(iter(W))) if hasattr(h.life, 'hover') else None
    h.wear(_set(geo('ElvenAltar', 10), 1.25, 60), GEM, {X: 1.0} if X is not None else W)
    for i in range(4):
        d = 90 * i + 45
        c = polar(50, d, 0)
        V = h.part('Corner%d' % i, c, 'up', .1 + .05 * i, .8, high=60, late=.3)
        lathe(h, V, [(11, 0), (10, 8), (7, 10), (5.5, 34), (8.5, 38), (8.5, 42), (0, 43)], ['scroll', 'gold', 'column', 'gold', 'gold', 'gold'], 8, c, math.radians(d))
        g = geo('ElvenAltar', 10)
        h.wear(_set(g, .66, 44, 20 * i, c), GEM, V)
        if 'veil' not in h.pics:
            h.pic('veil', _veil(), False, 'Veil')
        q = polar(8, d, 0)
        s = KB.Geo()
        s.P = [(q[0], q[1], 2), (c[0], c[1], 2), (c[0], c[1], 42), (q[0], q[1], 46)]
        n = KB.unit((-(c[1] - q[1]), c[0] - q[0], 0))
        s.N, s.UV, s.T = [n] * 4, [(0, .98), (1, .98), (1, .02), (0, .02)], [(0, 1, 2), (0, 2, 3)]
        s.W = [{0: 1.0}] * 4
        Q = h.part('Light%d' % i, q, 'size', .6, 1.0, high=50, late=.0)
        h.put(s, 'veil', Q, filter_=3, flags=0x11, scroll=(.35, 0, 3000))
    return h


def _veil(size=128):
    """light strung between two posts: white and blue on black, repeats from left to right"""
    Image, Ch, D, F = RT._pil()
    if 'veil' not in _sheet:
        l = RT.noise((size, size), 12, 3, 60)
        l = Ch.multiply(l, RT.noise((size, size), 5, 4, 50)).point(lambda v: min(255, int(v * 1.5)))
        up = Image.new('L', (1, size))
        up.putdata([int(255 * min(1.0, .28 + 1.4 * abs(2 * (y + .5) / size - 1) ** 3)) for y in range(size)])
        l = Ch.multiply(l, up.resize((size, size)))
        d = D.Draw(l)
        for y in (3, size - 6):
            d.line([(0, y), (size, y)], fill=255, width=3)
        _sheet['veil'] = RT.lit(l, [(0, (0, 0, 0)), (90, (20, 60, 130)), (170, (80, 170, 235)), (255, (235, 252, 255))]).convert('RGBA')
    return _sheet['veil']


MAKERS = {'hall': hall, 'keep': keep, 'castle': castle, 'farm': farm, 'altar': altar, 'garrison': garrison, 'mill': mill, 'forge': forge,
          'atelier': atelier, 'sanctum': sanctum, 'aviary': aviary, 'garden': garden, 'guard': guard, 'sky': sky, 'sunfury': sunfury, 'barricade': barricade}


def building(key):
    return MAKERS[key]().finish()
