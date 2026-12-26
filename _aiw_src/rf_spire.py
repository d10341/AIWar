"""The buildings of the High Elves, the 9th race: the meshes of the map the user chose (rf_map) on skeletons of our own
(rf_house), cut to their part above the ground. Most of their pictures only the Reforged game has, so the race gets a dress of
its own (rf_trim): walls of ivory stone, bands of gold with the interlaced arches and scrolls the map does carry, pointed
windows of blue glass, and roofs of tiles in the player's colour.

building(key) -> (model bytes, {path: BLP bytes})"""
import math
import random

import forge as F_
import hb_halls as HL
import kitbash as KB
import rf_house as RH
import rf_kit as K
import rf_paint as P
import rf_trim as RT
import vd_kit as VK
from rf_house import House, above, disc, moved, posed, within

DIR = 'war3mapImported\\HighElf\\'
add, polar = VK.add, VK.polar
UP = (0.0, 0.0, 1.0)
W_ = RT.W

IVORY = [(0, (52, 40, 40)), (60, (112, 96, 90)), (120, (184, 170, 154)), (180, (232, 222, 204)), (255, (255, 252, 240))]
GOLD = [(0, (44, 20, 6)), (70, (124, 70, 18)), (128, (204, 142, 44)), (185, (248, 204, 98)), (255, (255, 248, 206))]
GLASS = [(0, (6, 14, 60)), (70, (16, 56, 150)), (128, (38, 124, 220)), (185, (116, 206, 250)), (255, (238, 253, 255))]
TILE = [(0, (6, 14, 34)), (70, (20, 48, 98)), (128, (44, 92, 164)), (185, (110, 162, 220)), (255, (222, 240, 255))]
WOOD = [(0, (24, 13, 8)), (70, (74, 46, 28)), (128, (126, 84, 50)), (185, (176, 128, 80)), (255, (230, 192, 140))]
ROCK = [(0, (22, 20, 26)), (70, (74, 68, 70)), (128, (126, 116, 110)), (185, (174, 162, 150)), (255, (232, 222, 206))]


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


def rock(size=256, seed=47):
    """bare rock; repeats both ways"""
    Image = RT._pil()[0]
    if 'rock' not in _sheet:
        l = RT.grained(Image.new('L', (size, size), 150), (_grain(size), 1.5), (RT.noise((size, size), 32, seed, 60), .8), (RT.noise((size, size), 8, seed + 1), .35))
        _sheet['rock'] = RT.lit(l, ROCK).convert('RGBA')
    return _sheet['rock']


def planks(size=256, seed=53, boards=8):
    """boards of honey-coloured wood; repeats both ways"""
    Image, Ch, D, F = RT._pil()
    if 'planks' not in _sheet:
        rnd = random.Random(seed)
        c = size // boards
        fine = RT.noise((size // 8, size), 2, seed, 60).resize((size, size), Image.BICUBIC)
        l = Image.new('L', (size, size))
        for i in range(boards):
            tone = 150 + rnd.gauss(0, 12)
            line = Image.new('L', (1, c))
            line.putdata([int(max(0, min(255, tone * k))) for k in [.42] + [1.24] * 2 + [1.0] * (c - 6) + [.9, .74, .46]])
            l.paste(line.resize((size, c)), (0, i * c))
            x = rnd.randrange(size)
            D.Draw(l).line([(x, i * c), (x, i * c + c - 1)], fill=62, width=2)
            for dx in (-7, 6):                                  # its nails
                D.Draw(l).ellipse(((x + dx) % size, i * c + c // 2 - 2, (x + dx) % size + 3, i * c + c // 2 + 1), fill=228)
        l = RT.grained(l, (fine, .55), (RT.noise((size, size), 40, seed + 1), .3))
        _sheet['planks'] = RT.lit(l, WOOD).convert('RGBA')
    return _sheet['planks']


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
SOUNDS = ('SNDxDHLB',)
TILES = {'wall': 170.0, 'paving': 84.0, 'rock': 120.0, 'planks': 60.0, 'gilt': 74.0}    # how much of the model one repeat covers
STAND = {'Sun Fury Tower': 'Stand 2'}
_hd = {}


def hd(name):
    if name not in _hd:
        _hd[name] = K.HD(name + '.mdx')
    return _hd[name]


def geo(model, *parts):
    """some parts of a building of the map as they stand there"""
    return posed(hd(model), parts, STAND.get(model, 'Stand'), .3)


def style(wall_='wall', floor='paving', slope='roof', under='marble', bands=((4.5, 'gold'), (12, 'ivory'), (22, 'scroll'), (44, 'arcade')), small='marble', least=700.0,
          steep=.30, rib=240.0, ribs='gold', plain='wall'):
    """a look: which band a face wears by how it lies and how high it is. steep: how much a face may lean before it counts as a
    slope of the roof; rib: smaller ones are its ribs; plain: the wall where windows have no room"""
    def look(c):
        if c.up > .82:
            return floor if c.area > least else (small, 'even')
        if c.up < -.45:
            return under, 'even'
        for high, band in bands:
            if c.tall < high:
                return band, 'fit'
        if c.up > steep and slope:
            return (slope if slope in TILES else (slope, 'fit')) if c.area > rib else (ribs, 'even')
        if wall_ == 'windows' and not c.round and c.area < .62 * c.tall * math.hypot(c.box[0][1] - c.box[0][0], c.box[1][1] - c.box[1][0]):
            return plain
        return wall_ if wall_ in TILES else (wall_, 'fit')
    return look


def only(band, how='fit'):
    return lambda c: band if band in TILES else (band, how)


def GILT(c):
    """gold: chased where there is room for it"""
    return 'gilt' if c.area > 260 and min(c.tall + 1, c.wide + 1) > 9 else ('gold', 'even')


def dropped(look, f):
    """without the faces f wants away"""
    return lambda c: None if f(c) else look(c)


def winged(look):
    """a tower with a wing at its top or ribbons round it: these are of gold"""
    return lambda c: GILT(c) if c.tall > 44 and not c.round and c.up < .5 else look(c)


def petals(c):
    """a dome in a flower of pale stone"""
    return ROOF(c) if c.round or c.up > .8 else ('marble', 'even')


def flat(c):
    """a sheet that stands free: shadows and stand-ins of the map's files"""
    return len(c.tris) <= 2 and c.tall > 24 and c.wide > 24


STONE = style(slope='wall', rib=0)
ROOF = style(steep=.12, wall_='roof', bands=((5, 'gold'), (11, 'ivory')))
TOP = style(steep=.14, wall_='column', bands=((5, 'gold'), (13, 'ivory'), (24, 'scroll')))
SHAFT = style(wall_='column', bands=((5, 'gold'), (13, 'ivory'), (24, 'scroll')))
LIT = style(wall_='windows', slope='wall', rib=0, bands=((5, 'gold'), (13, 'ivory'), (22, 'scroll'), (30, 'arcade')))
PALE = only('marble', 'even')
GEM = only('crystal')
PLANK = only('planks')
RAW = only('rock')
FLAG = only('cloth')


def over(z, high, low):
    """one look for the faces that begin above z, another for the rest"""
    return lambda c: (high if c.low > z else low)(c)


class Tower(House):
    """a building in the dress of the race"""

    def __init__(self, name, spots_, box, camera, motes=(), **kw):
        House.__init__(self, DIR, name, spots_, box, camera, SOUNDS, motes, **kw)
        self.pic('trim', sheet().im, True, 'Trim')
        self.pic('wall', wall(), False, 'Wall')
        self.pic('paving', paving(), False, 'Paving')
        self.pic('rock', rock(), False, 'Rock')
        self.pic('planks', planks(), False, 'Planks')
        self.pic('gilt', gilt(), False, 'Gilt')

    def wear(self, g, look, W, tris=None, crease=34.0):
        g = RT.bare(g, tris)
        for name, m in RT.dressed(g, look, sheet(), TILES, crease=crease).items():
            self.put(m, name, W)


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


def lathe(h, W, rows, bands, n=20, c=(0, 0, 0), phase=0.0, how=None):
    """rings [(radius, height)] from the foot up round an upright axis at c; between two of them lies the band or tile `bands`
    names. how: moves the points of what comes out"""
    size = 0.0
    for (r0, z0), (r1, z1), band in zip(rows, rows[1:], bands):
        long, wide = math.hypot(r1 - r0, z1 - z0), 2 * math.pi * max(r0, r1)
        if band in TILES:
            u, v0, v1 = max(1, round(wide / TILES[band])), -size / TILES[band], -(size + long) / TILES[band]
            size += long
            tag = band
        else:
            top, high, m = sheet().rows[band]
            u = max(3 if m > 1 else 1, round(wide * min(high / max(long, 1e-3), 7.7) / W_ * m)) / float(m)
            v0, v1, tag = (top + high - .5) / W_, (top + .5) / W_, 'trim'
        ring = lambda r, z: [(c[0] + r * math.cos(phase + 2 * math.pi * i / n), c[1] + r * math.sin(phase + 2 * math.pi * i / n), c[2] + z) for i in range(n + 1)]
        g = F_.loft([ring(r0, z0), ring(r1, z1)], [[(u * i / float(n), v) for i in range(n + 1)] for v in (v0, v1)], W, False, 40.0 if n > 8 else 20.0)
        mid = [sum(p[k] for p in g.P) / len(g.P) for k in range(3)]
        t = g.T[0]
        q = KB.cross(tuple(b - a for a, b in zip(g.P[t[0]], g.P[t[1]])), tuple(b - a for a, b in zip(g.P[t[0]], g.P[t[2]])))
        out = (r1 - r0) * -(q[2]) + (z1 - z0) * KB.dot(q, (g.P[t[0]][0] - c[0], g.P[t[0]][1] - c[1], 0))
        if out < 0:                                             # the outside is on the right of the way up
            g.T = [t[::-1] for t in g.T]
            g.N = [tuple(-k for k in m) for m in g.N]
        if how:
            g = how(g)
        h.put(g, tag, None if how and W is None else W)


def turned(M_, by=(0, 0, 0)):
    """a mesh turned by a matrix and set at `by`"""
    def f(g):
        g = g.copy()
        g.P = [tuple(KB.dot(r, p) + b for r, b in zip(M_, by)) for p in g.P]
        g.N = [tuple(KB.dot(r, n) for r in M_) for n in g.N]
        return g
    return f


ALONG_X = ((0, 0, 1), (0, 1, 0), (-1, 0, 0))                    # what stood upright lies along x
ALONG_Y = ((1, 0, 0), (0, 0, 1), (0, -1, 0))


def logs(h, W, c, long, r, rows=3, along=ALONG_Y):
    """a neat pile of logs with rings of gold"""
    for j in range(rows):
        for i in range(rows - j):
            s = (i - (rows - j - 1) / 2.0) * 2.02 * r
            z = r + j * 1.76 * r
            by = (c[0] + s, c[1] - long / 2, c[2] + z) if along is ALONG_Y else (c[0] - long / 2, c[1] + s, c[2] + z)
            k = 1.0 - .05 * ((i * 7 + j * 5) % 3)
            lathe(h, W, [(0, 0), (r * k, 0), (r * k, long * .12), (r * k * 1.05, long * .12), (r * k * 1.05, long * .2), (r * k, long * .2), (r * k, long * .8), (r * k * 1.05, long * .8),
                         (r * k * 1.05, long * .88), (r * k, long * .88), (r * k, long), (0, long)],
                  ['marble', 'planks', 'gold', 'gold', 'gold', 'planks', 'gold', 'gold', 'gold', 'planks', 'marble'], 9, how=turned(along if along is ALONG_Y else ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), by))


def hoop(h, W, c, r, thick, wide, n=28, turn=None):
    """a ring of gold round c"""
    top, high, _ = sheet().rows['gold']
    path = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
    prof = [(-thick, -wide), (thick, -wide), (thick * 1.3, 0), (thick, wide), (-thick, wide), (-thick * .7, 0), (-thick, -wide)]
    g = F_.sweep(path, lambda f: prof, lambda f, q: (2 * f, (top + 2 + (high - 4) * abs(2 * q - 1)) / W_), W, closed=True)
    g = turned(turn, c)(g) if turn else moved(g, 1.0, c)
    h.put(g, 'trim', W)


def shine(h, name, c, r, on=0, colour='Yellow_Glow', t0=.86, ms=2600, low=.86, high=1.12):
    """a light that faces the eye"""
    L = h.life
    a = h.limb(name + 'Up', L.size([(t0, 0.0), (min(1, t0 + .08), 1.0)], [(0, 1.0), (.3, 0.0)], work=[(0, 1.0), (.5, 1.25), (1, 1.0)]), at=c, on=on)
    b = h.limb(name, L.pulse(low, high, ms), at=c, on=a, face=True)
    if colour not in h.pics:
        h.pics[colour] = ('Textures\\%s.blp' % colour, False)
    g = KB.Geo()
    g.P = [(c[0], c[1] - r, c[2] - r), (c[0], c[1] + r, c[2] - r), (c[0], c[1] + r, c[2] + r), (c[0], c[1] - r, c[2] + r)]
    g.N, g.UV, g.T = [(1.0, 0.0, 0.0)] * 4, [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)], [(0, 1, 2), (0, 2, 3)]
    g.W = [{b: 1.0}] * 4
    h.put(g, colour, None, filter_=3, flags=0x11)


def motes(name, c, wide, rate, rise=20.0, life=3.4, size=(2.4, 5.0, 1.6)):
    """specks of sunlight that rise"""
    return dict(name=name, picture='Textures\\GenericGlow1.blp', at=c, wide=wide, rate=rate, speed=rise, life=life, size=size, cone=22.0,
                colours=((1.0, .92, .55), (1.0, .78, .30), (.9, .45, .12)), alpha=(0, 210, 0), flags=0x8000)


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
    h.wear(G(10), STONE, B, 460)
    h.wear(G(17), only('paving'), B)
    H = h.part('House', (-40, 0, 20), 'out', .26, .58, high=240, late=.3)
    h.wear(G(7), LIT, H, 400)
    h.wear(G(2), ROOF, H, 760)
    h.wear(G(3), STONE, H, 340)
    C = h.part('Crown', (-30, 24, 150), 'down', .56, .78, high=300, late=.12)
    h.wear(G(4), GILT, C, 560)
    T_ = h.part('Spire', (-38, 146, 20), 'up', .34, .66, high=300, late=.2)
    h.wear(G(1), winged(SHAFT), T_, 520)
    h.wear(G(6), ROOF, T_, 480)
    h.wear(G(35), GILT, T_)
    U = h.part('Hut', (-24, -126, 20), 'up', .44, .70, high=130, late=.3)
    h.wear(G(8), STONE, U, 560)
    h.wear(G(5), ROOF, U, 300)
    P_ = h.part('Lights', (0, 0, 0), 'up', .60, .80, high=130, late=.36)
    h.wear(G(14), SHAFT, P_, 240)
    h.wear(G(23), _lamp(100 * S + 16), P_)
    N = h.part('Trees', (0, 0, 0), 'up', .50, .90, high=200, late=.4)
    for x, y, high, turn in ((-172, -72, 122, 20), (-182, 70, 108, 140), (60, 160, 100, 80)):
        tree(h, (x * S, y * S, 22), high, N, turn)
    return h


def keep():
    S, by = .78, (-10, 0, 6)
    h = Tower('SunKeep', RH.spots(330, (80, 60, 60), (80, -60, 60), (-80, 60, 120), (190, 0, 0)), (-190, -190, 0, 190, 190, 300),
              ((800, -280, 500), (0, 0, 140), 30))
    G = lambda *i: above(moved(geo('SilvermoonKeep', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .30, high=60, late=.5)
    h.wear(G(0), STONE, B, 1000)
    h.wear(G(2), SHAFT, B, 620)
    H = h.part('House', (-20, 0, 20), 'out', .22, .50, high=240, late=.3)
    h.wear(G(13), LIT, H, 400)
    h.wear(G(4), STONE, H, 340)
    h.wear(G(14), STONE, H, 540)
    h.wear(G(7), ROOF, H, 300)
    D_ = h.part('Dome', (-14, 18, 100), 'down', .42, .64, high=300, late=.14)
    h.wear(G(8), ROOF, D_, 900)
    h.wear(G(9), only('windows'), D_)
    C = h.part('Crown', (-30, 24, 200), 'down', .62, .82, high=360, late=.08)
    h.wear(G(5), GILT, C, 760)
    h.wear(G(12), _lamp(262 * S + 6), C, 420)
    T_ = h.part('Spire', (-38, 146, 20), 'up', .34, .66, high=360, late=.2)
    h.wear(G(3), winged(SHAFT), T_, 760)
    h.wear(G(11), ROOF, T_, 480)
    P_ = h.part('Blades', (40, -146, 110), 'up', .60, .80, high=220, late=.16)
    h.wear(G(6), GILT, P_, 460)
    h.wear(G(10), GEM, P_)
    N = h.part('Trees', (0, 0, 0), 'up', .50, .90, high=200, late=.4)
    for x, y, high, turn in ((-172, -112, 128, 20), (-190, 128, 118, 140), (166, 160, 92, 60)):
        tree(h, (x * S - 10, y * S, 38), high, N, turn)
    return h


def castle():
    S, by = .76, (-8, 0, 4)
    h = Tower('SunPalace', RH.spots(470, (90, 60, 80), (90, -60, 80), (-90, 60, 160), (190, 0, 0)), (-190, -190, 0, 190, 190, 380),
              ((980, -330, 600), (0, 0, 200), 31))
    G = lambda *i: above(moved(geo('SilvermoonCastle', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .28, high=60, late=.5)
    h.wear(G(0), STONE, B, 760)
    h.wear(G(1), SHAFT, B, 560)
    R = h.part('Ring', (0, 0, 20), 'up', .16, .36, high=110, late=.4)
    h.wear(G(11), STONE, R, 200)
    h.wear(G(12), STONE, R, 640)
    h.wear(G(13), STONE, R, 300)
    H = h.part('House', (-20, 0, 20), 'out', .24, .48, high=240, late=.3)
    h.wear(G(18), LIT, H, 380)
    h.wear(G(15), LIT, H, 260)
    h.wear(G(19), STONE, H, 500)
    h.wear(G(8), ROOF, H, 280)
    D_ = h.part('Dome', (-14, 18, 100), 'down', .40, .60, high=300, late=.16)
    h.wear(G(9), ROOF, D_, 560)
    h.wear(G(24), petals, D_, 480)
    h.wear(G(25), GILT, D_, 380)
    h.wear(G(17), _lamp(248 * S), D_, 300)
    K_ = h.part('Keep', (-14, 18, 240), 'down', .54, .74, high=520, late=.10)
    h.wear(G(5), LIT, K_, 760)
    h.wear(G(21), ROOF, K_, 420)
    C = h.part('Crown', (-20, 18, 400), 'down', .70, .86, high=640, late=.04)
    h.wear(G(14), GILT, C, 560)
    T_ = h.part('Spires', (-60, 0, 20), 'up', .32, .64, high=420, late=.2)
    h.wear(G(2), winged(SHAFT), T_, 760)
    h.wear(G(16), ROOF, T_, 700)
    h.wear(G(3), SHAFT, T_, 460)
    h.wear(G(4), LIT, T_, 380)
    h.wear(G(7), GILT, T_, 420)
    return h


# --------------------------------------------------------------------------- the others
def farm():
    """a round house among its vines"""
    S = .98
    c = (27 * S, 134 * S, 30)
    h = Tower('GoldenVineyard', RH.spots(130, (30, 20, 40), (30, -20, 40), (-30, 20, 60), (80, 0, 0)), (-62, -62, 0, 62, 62, 120),
              ((400, -150, 260), (0, 0, 60), 30))
    G = lambda *i: above(moved(geo('SilvermoonTownHall', *i), S, c))
    B = h.part('House', (0, 0, 0), 'out', .02, .55, high=90, late=.4)
    h.wear(G(8), LIT, B, 1500)
    R = h.part('Roof', (0, 0, 60), 'down', .50, .80, high=150, late=.2)
    h.wear(G(5), ROOF, R, 340)
    return h


def altar():
    S, by = 1.0, (10, -14, 0)
    h = Tower('AltarOfDawn', RH.spots(190, (60, 50, 60), (60, -50, 60), (-60, 50, 90), (160, 0, 0)), (-110, -110, 0, 110, 110, 170),
              ((560, -200, 340), (0, 0, 90), 30))
    G = lambda *i: above(moved(geo('ElvenAltar', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .40, high=70, late=.5)
    h.wear(G(0), STONE, B, 900)
    V = h.part('Statue', (-22, 0, 56), 'up', .40, .70, high=180, late=.2)
    h.wear(G(1), lambda c: STONE(c) if c.wide > 84 or c.low < 58 and c.wide > 60 else (GILT(c) if c.area < 60 and c.low > 140 else PALE(c)), V, 1900, crease=62)
    A = h.part('Arch', (-22, 20, 40), 'down', .60, .86, high=200, late=.12)
    h.wear(G(4, 5), SHAFT, A)
    h.wear(G(6, 7, 8), GILT, A)
    h.wear(G(9), GILT, A, 200)
    h.wear(G(10, 11, 12, 13), GEM, A)
    return h


def garrison():
    S, by = 1.14, (0, 4, 4)
    h = Tower('SunguardGarrison', RH.spots(280, (70, 50, 60), (70, -50, 60), (-70, 50, 100), (170, 0, 0)), (-140, -140, 0, 140, 140, 220),
              ((660, -240, 410), (0, 0, 110), 30))
    G = lambda *i: above(moved(geo('Hec_HighElf_ArcaneArts4', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=80, late=.5)
    h.wear(G(39), STONE, B, 640)
    h.wear(G(37), only('paving'), B)
    h.wear(G(36, 38), PALE, B)
    h.wear(G(1), STONE, B)
    h.wear(G(5), dropped(STONE, flat), B, 300)
    H = h.part('House', (-16, -8, 50), 'out', .28, .56, high=190, late=.3)
    h.wear(G(22), LIT, H, 900)
    h.wear(G(26), STONE, H, 300)
    h.wear(G(23), ROOF, H)
    D_ = h.part('Dome', (-16, -8, 140), 'down', .50, .74, high=290, late=.12)
    h.wear(G(29), ROOF, D_, 1000)
    T_ = h.part('Towers', (-60, -40, 0), 'up', .36, .66, high=330, late=.2)
    for i in (30, 31):
        h.wear(G(i), over(238 * S, GEM, TOP), T_, 420)
    for i in (32, 33, 34, 35):
        h.wear(G(i), GILT, T_, 110)
    L_ = h.part('Lights', (40, 40, 60), 'up', .60, .84, high=140, late=.34)
    for i in (10, 12, 8, 16):
        h.wear(G(i), STONE, L_, 190)
    for i in (20, 21):
        h.wear(G(i), ROOF, L_, 110)
    h.wear(G(3, 19), GEM, L_)
    h.wear(G(24, 25, 27), FLAG, L_)
    return h


def mill():
    """a long roof over the saw, the logs of the golden woods beside it"""
    S, by = .84, (-14, 14, 26)
    h = Tower('GoldenwoodMill', RH.spots(270, (60, 50, 50), (60, -50, 50), (-60, 50, 90), (160, 0, 0)), (-130, -130, 0, 130, 130, 200),
              ((620, -230, 390), (0, 0, 90), 30))
    G = lambda *i: moved(geo('ElvenLumberMill', *i), S, by)
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=50, late=.5)
    lathe(h, B, [(156, -14), (154, 8), (146, 10), (143, 30), (0, 31)], ['scroll', 'marble', 'arches', 'paving'], 8, phase=math.pi / 8)
    H = h.part('House', (-10, 0, 30), 'out', .28, .56, high=150, late=.3)
    cut_ = lambda g: above(g, 29, 27)
    h.wear(cut_(G(1)), STONE, H, 460)
    h.wear(cut_(G(22)), only('windows'), H)
    h.wear(cut_(G(14)), only('wall'), H)
    h.wear(cut_(G(11)), only('wall'), H)
    h.wear(cut_(G(19)), GILT, H, 300)
    R = h.part('Roof', (-10, 0, 120), 'down', .50, .74, high=280, late=.14)
    h.wear(G(3), only('roof', 'even'), R, 640)
    h.wear(G(2), GILT, R, 360)
    h.wear(G(8, 16), GILT, R, 560)
    h.wear(G(21, 7), PLANK, R)
    V = h.part('Wood', (0, 0, 30), 'up', .60, .88, high=110, late=.36)
    saw = within(geo('ElvenLumberMill', 12), lambda x, y, z: 15 < x < 72 and -63 < y < 2)
    h.wear(cut_(moved(saw, S, by)), lambda c: 'gilt' if c.tall > 24 else 'planks', V, 520)
    logs(h, V, (92, -34, 31), 84, 11, 3)
    logs(h, V, (-62, 104, 31), 70, 10, 2, ALONG_X)
    return h


def forge():
    S, by = .98, (6, 6, 6)
    h = Tower('SunsteelForge', RH.spots(200, (60, 50, 50), (60, -50, 50), (-60, 50, 90), (150, 0, 0)), (-120, -120, 0, 120, 120, 170),
              ((560, -210, 350), (0, 0, 78), 30))
    G = lambda *i: above(moved(geo('ElvenBlacksmith', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=50, late=.5)
    h.wear(G(0), STONE, B, 900)
    h.wear(G(25), PALE, B)
    h.wear(G(14, 16, 17), STONE, B, 760)
    h.wear(G(20), SHAFT, B, 420)
    H = h.part('House', (-30, 30, 30), 'out', .28, .56, high=140, late=.3)
    h.wear(G(1), STONE, H, 640)
    h.wear(G(28), STONE, H, 420)
    D_ = h.part('Dome', (-30, 30, 90), 'down', .50, .74, high=220, late=.14)
    h.wear(G(24), ROOF, D_, 640)
    h.wear(G(3), GILT, D_, 420)
    h.wear(G(26), GILT, D_, 480)
    T_ = h.part('Tools', (40, 0, 30), 'up', .60, .88, high=90, late=.36)
    h.wear(G(4), GILT, T_, 420)
    h.wear(G(5, 6), PLANK, T_, 500)
    h.wear(G(7, 8, 15), GILT, T_, 420)
    h.wear(G(10), PALE, T_, 320)
    h.wear(G(18), FLAG, T_, 300)
    h.wear(G(21), PLANK, T_, 240)
    h.wear(G(30), GILT, T_, 420)
    h.wear(G(27), RAW, T_, 200)
    h.wear(G(31, 32), only('ember'), T_)
    h.wear(G(2, 19), only('dark'), T_)
    return h


def atelier():
    S, by = 1.02, (6, 6, 2)
    h = Tower('ArcaneAtelier', RH.spots(250, (70, 50, 60), (70, -50, 60), (-70, 50, 100), (170, 0, 0)), (-140, -140, 0, 140, 140, 210),
              ((640, -240, 400), (0, 0, 100), 30))
    G = lambda *i: above(moved(geo('Hec_HighElf_ArcaneAssembler3', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .34, high=70, late=.5)
    h.wear(G(36, 37, 38, 39), STONE, B)
    h.wear(G(35, 5), only('paving'), B)
    h.wear(G(1), STONE, B, 420)
    h.wear(G(9), STONE, B, 200)
    H = h.part('House', (-8, -20, 50), 'out', .28, .54, high=150, late=.3)
    h.wear(G(10), STONE, H)
    h.wear(G(11, 12), GILT, H)
    h.wear(G(14, 15, 16), only('scroll'), H)
    for i in (18, 19, 20, 21):
        h.wear(G(i), SHAFT, H, 170)
    h.wear(G(22, 23, 24, 25), GILT, H, 260)
    T_ = h.part('Towers', (0, 0, 40), 'up', .40, .68, high=240, late=.2)
    for i in (13, 17, 32, 33):
        h.wear(G(i), dropped(over(216, GILT, TOP), flat), T_, 420)
    D_ = h.part('Dome', (-8, -22, 120), 'down', .56, .82, high=240, late=.12)
    h.wear(G(26), STONE, D_, 420)
    h.wear(G(27), only('arcade'), D_)
    h.wear(G(28, 29), PALE, D_, 300)
    h.wear(G(30), ROOF, D_, 560)
    h.wear(G(31), GILT, D_, 420)
    return h


def sanctum():
    """a round terrace with the sun in its floor; over it hangs a great crystal, four smaller ones stand round it"""
    S, by = .78, (0, 0, 32)
    h = Tower('SanctumOfTheSun', RH.spots(250, (60, 50, 50), (60, -50, 50), (-60, 50, 90), (160, 0, 0)), (-140, -140, 0, 140, 140, 200),
              ((640, -240, 400), (0, 0, 90), 30), [motes('Motes', (0, 0, 40), 80, 9)])
    G = lambda *i: above(moved(geo('Elvenmain1', *i), S, by))
    B = h.part('Base', (0, 0, 0), 'out', .02, .46, high=80, late=.4)
    low = within(G(0), lambda x, y, z: z < 84)
    h.wear(low, style(bands=((4.5, 'gold'), (12, 'ivory'), (22, 'scroll'), (60, 'arches'))), B, 1500)
    h.pic('sun', sun(), True, 'SunFloor')
    top = max(p[2] for p in within(low, lambda x, y, z: x * x + y * y < 60 * 60 and z > 0).P)
    h.put(disc((0, 0, top + 1.5), 112, 32, 1.0), 'sun', B)
    C = h.part('Gems', (0, 0, 60), 'up', .46, .72, high=240, late=.2)
    h.wear(within(G(0), lambda x, y, z: z >= 84), over(100, GEM, GILT), C, 420)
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
        hoop(h, {b: 1.0}, (0, 0, top + 74), r, 1.6, 4.4, 30, ((1, 0, 0), (0, math.cos(q), -math.sin(q)), (0, math.sin(q), math.cos(q))))
    shine(h, 'Light', (0, 0, top + 74), 92, next(iter(a)), 'Blue_Glow2')
    return h


def aviary():
    S, by = .54, (0, 0, 24)
    h = Tower('HawkSpire', RH.spots(330, (40, 40, 60), (40, -40, 60), (-40, 40, 140), (110, 0, 0)), (-90, -90, 0, 90, 90, 280),
              ((700, -260, 430), (0, 0, 150), 30))
    G = lambda *i: above(moved(geo('Hatchery', *i), S, by))
    B = h.part('Rock', (0, 0, 0), 'out', .02, .34, high=120, late=.5)
    h.wear(G(5), RAW, B, 1100)
    T_ = h.part('Tower', (0, 0, 0), 'up', .26, .56, high=240, late=.3)
    h.wear(G(7), LIT, T_, 700)
    h.wear(G(8), STONE, T_, 260)
    h.wear(G(2), SHAFT, T_, 420)
    N = h.part('Nest', (0, 0, 220), 'down', .54, .84, high=360, late=.10)
    h.wear(G(13), STONE, N, 260)
    h.wear(G(1), GILT, N, 220)
    h.wear(G(0), PLANK, N, 760)
    h.wear(G(12), PALE, N, 220)
    h.wear(G(4), GILT, N, 760)
    h.wear(G(3), FLAG, N)
    return h


def garden():
    S, by = .84, (8, 4, 2)
    h = Tower('BotanistsGarden', RH.spots(210, (50, 40, 50), (50, -40, 50), (-50, 40, 90), (150, 0, 0)), (-120, -120, 0, 120, 120, 170),
              ((560, -210, 350), (0, 0, 80), 30))
    G = lambda *i: above(moved(geo('BotanistGarden', *i), S, by))
    B = h.part('Rock', (0, 0, 0), 'out', .02, .34, high=60, late=.5)
    h.wear(G(10), RAW, B, 760)
    h.wear(G(0), STONE, B, 900)
    P_ = h.part('Pillars', (0, 0, 0), 'up', .34, .64, high=80, late=.4)
    h.wear(G(5), SHAFT, P_, 1700)
    h.wear(G(6), GILT, P_, 760)
    h.wear(G(11), GILT, P_, 380)
    T_ = h.part('Tree', (0, 0, 40), 'up', .50, .90, high=200, late=.3)
    tree(h, (6, -2, 34), 166, T_, 0, 900, True)
    return h


def _middle(g):
    return tuple(-(min(p[k] for p in g.P) + max(p[k] for p in g.P)) / 2 for k in (0, 1))


def _set(g, scale, z, turn=0.0, c=(0, 0)):
    """a mesh with its middle over c and its foot at z"""
    m = _middle(g)
    return moved(moved(g, 1.0, (m[0], m[1], -min(p[2] for p in g.P))), scale, (c[0], c[1], z), turn)


def guard():
    """a strong round tower; its later tier wears a crown of blades"""
    h = Tower('GuardTower', RH.spots(200, (30, 30, 40), (30, -30, 40), (-30, 30, 100), (70, 0, 0)), (-60, -60, 0, 60, 60, 190),
              ((480, -180, 310), (0, 0, 92), 30), tiers=2)
    T_ = h.part('Tower', (0, 0, 0), 'up', .02, .60, high=140, late=.4)
    h.wear(_set(geo('SilvermoonCastle', 4), 1.0, 0), LIT, T_, 1200)
    R = h.part('Roof', (0, 0, 118), 'down', .55, .85, high=200, late=.15)
    h.wear(_set(geo('SilvermoonTownHall', 5), .74, 108), ROOF, R, 300)
    h.life.tier = 2
    C = h.part('Blades', (0, 0, 118), 'up', .20, .80, high=230, late=.10)
    h.wear(_set(geo('SilvermoonKeep', 6), 1.32, 84), GILT, C, 620)
    return h


def sky():
    h = Tower('SkyfuryTower', RH.spots(250, (30, 30, 40), (30, -30, 40), (-30, 30, 100), (70, 0, 0)), (-60, -60, 0, 60, 60, 210),
              ((520, -190, 330), (0, 0, 110), 30), tiers=2)
    T_ = h.part('Tower', (0, 0, 0), 'up', .02, .60, high=170, late=.4)
    h.wear(_set(geo('Hatchery', 7), .52, 0), style(wall_='wall', slope='wall', rib=0, bands=((5, 'gold'), (13, 'ivory'), (24, 'scroll'), (34, 'arches'))), T_, 1300)
    R = h.part('Top', (0, 0, 150), 'down', .55, .85, high=250, late=.12)
    h.wear(_set(geo('SilvermoonTownHall', 6), 1.0, 148), ROOF, R, 520)
    h.life.tier = 2
    C = h.part('Wings', (0, 0, 150), 'up', .20, .80, high=280, late=.10)
    h.wear(_set(geo('SilvermoonTownHall', 4), .80, 146), GILT, C, 500)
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
