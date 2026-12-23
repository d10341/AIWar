"""The Void Golem, the Void Thrasher and Azeroth: models of the user's pack that already have all the detail the game can
show (9,360 to 17,680 triangles). They stay as they are; what they get here is the light and the crystal of the race.

golem(old, worn), thrash(old, worn), azeroth(old, worn) -> (new model, {texture path: (image, mask)}, notes)
worn: {texture path: BLP bytes} of the old model

  Golem    the converter had to drop the popcorn particles that held its stones together: a burning heart behind the skull,
           cords of light from stone to stone, crystals on shoulders, arms and back, bands of signs around the forearms
  Thrasher its grey hide in the night blue and violet of the race, light in the cracks, crystals on its back and arms
  Azeroth  a gown of night sky under her feathers, golden rings with stars that turn around her, the team glow of a hero"""
import math
import random

import forge as F
import kitbash as KB
import vd_art as A
import vd_clay as C
import vd_fall as VF
import vd_flesh as S
import vd_kit as K
import vd_mail as V

along = S.along


# --------------------------------------------------------------------------- pictures
def _worn(worn, name, size=1024):
    """the old picture whose path ends with name, as RGBA"""
    import vd_assets as VA
    Image = A._pil()[0]
    b = next(v for k, v in worn.items() if k.lower().endswith(name))
    im = VA.blp_rgba(b).convert('RGBA')
    return im if max(im.size) <= size else im.resize((size, size), Image.LANCZOS)


def _renamed(data, old, new, times=1):
    """the model with another file in the place of the texture `old`; times: how often it must be there (None: at all)"""
    a, b = old.encode('latin1').ljust(260, b'\0'), new.encode('latin1').ljust(260, b'\0')
    if data.count(a) != times and not (times is None and data.count(a)):
        raise ValueError('%s: %d times' % (old, data.count(a)))
    return data.replace(a, b)


def flare_picture(n=64):
    """a soft light that is black where it ends"""
    Image = A._pil()[0]
    im = Image.new('RGBA', (n, n))
    px = []
    for y in range(n):
        for x in range(n):
            r = min(1.0, math.hypot(x + .5 - n / 2.0, y + .5 - n / 2.0) / (n / 2.0))
            v = (math.exp(-4.2 * r) * .62 + .38 * (1 - r) ** 1.3) * (1 - A.smooth(.55, 1.0, r))
            v = int(255 * min(1.0, v * 1.04))
            px.append((v, v, min(255, int(v * 1.06)), v))
    im.putdata(px)
    return im, _full(im)


def _full(im):
    return A._pil()[0].new('L', im.size, 255)


def _smoke(size, cell, seed, wrap=True):
    """soft clouds, 0..255"""
    Image, _, _, Filter = A._pil()
    rnd = random.Random(seed)
    out = Image.new('L', (size, size), 0)
    sums = None
    for c, w in ((cell, .5), (cell / 2, .3), (cell / 4, .2)):
        n = max(2, int(size / c))
        g = [[rnd.randint(0, 255) for _ in range(n)] for _ in range(n)]
        s = Image.new('L', (n + 4, n + 4))
        s.putdata([g[(y - 2) % n][(x - 2) % n] for y in range(n + 4) for x in range(n + 4)])
        k = size / float(n)
        s = s.resize((int((n + 4) * k), int((n + 4) * k)), Image.BICUBIC).crop((int(2 * k), int(2 * k), int(2 * k) + size, int(2 * k) + size))
        s = s.point(lambda v, w=w: int(v * w))
        out = s if sums is None else A._pil()[1].add(out, s)
        sums = True
    lo, hi = out.getextrema()
    return out.point(lambda v: int(255 * (v - lo) / float(max(1, hi - lo))))


def _ramped(grey, stops):
    """a grey picture in colours: stops [(0..255, (r, g, b))]"""
    Image = A._pil()[0]
    t = A.ramp255(stops) if stops[-1][0] <= 1.0 else stops

    def at(v, c):
        for (a, p), (b, q) in zip(t, t[1:]):
            if v <= b:
                return int(p[c] + (q[c] - p[c]) * (v - a) / float(max(1, b - a)))
        return t[-1][1][c]
    return Image.merge('RGB', [grey.point([at(v, c) for v in range(256)]) for c in range(3)])


EMBER = [(0, (0, 0, 0)), (60, (26, 8, 92)), (130, (88, 38, 214)), (190, (172, 104, 255)), (230, (232, 176, 255)), (255, (255, 240, 255))]


def golem_picture(im):
    """(its stone, darker and with deeper cracks; the fire in the cracks)"""
    Image, Chops, _, Filter = A._pil()
    r, g, b = im.convert('RGB').split()
    fire = Chops.subtract(b, g).point(lambda v: min(255, max(0, int((v - 44) * 2.0))))      # where the old picture is violet
    core = fire.filter(Filter.GaussianBlur(7)).point(lambda v: max(0, min(255, int((v - 70) * 1.35))))
    core = Chops.multiply(core, fire)
    mist = _smoke(im.size[0], 90, 5).point(lambda v: int(70 + 185 * (v / 255.0) ** 1.2))
    heat = Chops.add(fire.point(lambda v: int(v * .50)), core.point(lambda v: int(v * .54)))
    heat = Chops.multiply(heat, mist)
    grain = Chops.subtract(r, r.filter(Filter.GaussianBlur(5)), 1, 128)
    heat = Chops.add(heat, Chops.multiply(fire, grain.point(lambda v: max(0, min(255, int((v - 132) * 6))))).point(lambda v: int(v * .5)))
    lit = _ramped(heat, EMBER)
    stone = im.convert('RGB').point([min(255, int(255 * (v / 255.0) ** 1.12 * 1.10)) for v in range(256)] * 2 + [min(255, int(255 * (v / 255.0) ** 1.02 * 1.12)) for v in range(256)])
    stone = Image.composite(Image.new('RGB', im.size, (40, 12, 78)), stone, fire.point(lambda v: int(v * .72)))
    return stone.convert('RGBA'), lit.resize((512, 512), Image.LANCZOS).convert('RGBA')


HIDE = [(0, (2, 1, 10)), (40, (12, 8, 38)), (84, (32, 24, 84)), (128, (62, 52, 138)), (172, (108, 104, 190)), (214, (166, 172, 230)), (255, (232, 240, 255))]

HORN = [(0, (5, 3, 9)), (40, (26, 19, 30)), (90, (74, 60, 66)), (140, (138, 116, 108)), (196, (210, 188, 162)), (255, (255, 246, 226))]


def thrash_picture(im, em):
    """(its hide in the colours of the race, the light in its cracks)"""
    Image, Chops, _, Filter = A._pil()
    rgb = im.convert('RGB')
    grey = rgb.convert('L').point([min(255, int(255 * (v / 255.0) ** .92 * 1.18)) for v in range(256)])
    sharp = Chops.add(grey, Chops.subtract(grey, grey.filter(Filter.GaussianBlur(4)), 1, 0).point(lambda v: int(v * .8)))
    night = _ramped(sharp, HIDE)
    # its blades, crest and plates (greenish grey in the old picture) become horn, darker than the horns of the others
    r, g, b = rgb.split()
    horn = Chops.subtract(g, b, 1, 128).point(lambda v: max(0, min(255, int((v - 124) * 42))))
    horn = Chops.multiply(horn, grey.filter(Filter.GaussianBlur(6)).point(lambda v: min(255, max(0, v - 14) * 12))).filter(Filter.GaussianBlur(3))
    night = Image.composite(_ramped(sharp.point(lambda v: min(255, int(v * 2.1))), HORN), night, horn.point(lambda v: int(v * .92)))
    old = rgb.point([min(255, int(255 * (v / 255.0) ** 1.02 * 1.12)) for v in range(256)] * 3)
    own = Chops.add(Chops.subtract(r, b).point(lambda v: min(255, v * 7)), Chops.subtract(g, r).point(lambda v: min(255, max(0, v - 8) * 6)))      # flesh and pale belly keep their colour
    pic = Image.composite(old, night, own.filter(Filter.GaussianBlur(2)).point(lambda v: int(v * .62)))
    # cracks: darker than what is around them; the light burns in some of them, in clouds
    dark = Chops.subtract(grey.filter(Filter.GaussianBlur(5)), grey.filter(Filter.GaussianBlur(.8))).point(lambda v: min(255, max(0, v - 16) * 9))
    body = grey.filter(Filter.GaussianBlur(9)).point(lambda v: min(255, max(0, v - 34) * 6))      # not outside the pieces
    some = _smoke(im.size[0], 150, 11).point(lambda v: min(255, max(0, v - 128) * 4))
    vein = Chops.multiply(Chops.multiply(dark, body), some)
    vein = Chops.add(vein, vein.filter(Filter.GaussianBlur(3)).point(lambda v: int(v * .8)))
    light = _ramped(vein, [(0, (0, 0, 0)), (90, (34, 20, 150)), (170, (110, 90, 255)), (255, (226, 220, 255))])
    old = em.convert('RGB').point([min(255, int(v * 1.9)) for v in range(256)] * 3)
    light = Chops.add(light, old)
    return pic.convert('RGBA'), light.resize((512, 512), Image.LANCZOS).convert('RGBA')


GOLD = 18                                                   # rows of it


def sky_picture(w=512, h=512):
    """the cloth of her gown: night above, the light of the worlds towards its hem, a golden border of feathers.
    (picture with a ragged lower edge, its light)"""
    Image, Chops, Draw, Filter = A._pil()
    rnd = random.Random(23)
    mist = _smoke(512, 210, 31)
    fold = Image.new('L', (w, h))
    fold.putdata([int(128 + 74 * math.sin(2 * math.pi * (5 * x / float(w) + .10 * math.sin(2 * math.pi * y / h))) * (.45 + .55 * y / h) + 30 * math.sin(2 * math.pi * (13 * x / float(w)) + 5.0 * y / h)) for y in range(h) for x in range(w)])
    down = Image.new('L', (w, h))
    down.putdata([int(255 * (y / float(h)) ** 1.3) for y in range(h) for x in range(w)])
    base = Chops.add(Chops.multiply(mist, down).point(lambda v: int(v * .72)), fold.point(lambda v: int(v * .42)))
    pic = _ramped(base, [(0, (4, 5, 24)), (50, (9, 16, 58)), (96, (16, 44, 108)), (140, (22, 88, 146)), (186, (52, 146, 184)), (255, (168, 232, 240))])
    glow = _ramped(Chops.multiply(mist.point(lambda v: max(0, v - 128) * 2), down), [(0, (0, 0, 0)), (120, (4, 28, 60)), (255, (40, 132, 170))])
    d, e = Draw.Draw(pic), Draw.Draw(glow)
    for i in range(330):
        x, y, s = rnd.randrange(w), int(h * rnd.random() ** .85 * .90), rnd.random()
        c = (int(150 + 105 * s), int(190 + 65 * s), 255)
        r = 0 if s < .80 else 1 if s < .95 else 2
        for q in (d, e):
            q.ellipse((x - r, y - r, x + r, y + r), fill=c)
        if r == 2:
            for a, b in ((7, 0), (0, 7)):
                e.line((x - a, y - b, x + a, y + b), fill=(110, 170, 210))
    gold = [(104, 62, 18), (196, 138, 48), (252, 214, 118)]
    y0 = int(h * .80)
    for y, t in ((y0, 5), (y0 + 11, 2)):                    # two seams
        d.rectangle((0, y, w, y + t), fill=gold[1])
        d.line((0, y, w, y), fill=gold[2])
        d.line((0, y + t, w, y + t), fill=gold[0])
    n = 16                                                  # feathers along the hem
    alpha = Image.new('L', (w, h), 255)
    a = Draw.Draw(alpha)
    a.rectangle((0, y0 + 18, w, h), fill=0)
    for i in range(n):
        for k_, (off, ln, wd) in enumerate(((.5, .94, 1.06), (0, 1.0, .98))):
            cx = w * (i + off) / n
            hw, y1 = w * wd / n / 2, y0 + 14 + (h - y0 - 16) * ln
            for xo in (0, w) if cx < hw else (0,):
                pts = []
                for j in range(13):
                    f = j / 12.0
                    pts.append((cx + xo - hw * math.sin(math.pi * min(1, .28 + .72 * f)) ** .8, y0 + 14 + (y1 - y0 - 14) * f))
                pts += [(2 * (cx + xo) - x, y) for x, y in pts[::-1]]
                d.polygon(pts, fill=gold[1] if k_ else (150, 100, 34), outline=gold[0])
                d.line((cx + xo, y0 + 14, cx + xo, y1 - 4), fill=gold[2], width=2)
                for j in range(3, 11, 2):
                    y = y0 + 14 + (y1 - y0 - 14) * j / 12.0
                    d.line((cx + xo, y, cx + xo - hw * .62, y + 9), fill=gold[0])
                    d.line((cx + xo, y, cx + xo + hw * .62, y + 9), fill=gold[0])
                a.polygon(pts, fill=255)
    shade = fold.point(lambda v: int(150 + .82 * (v - 128) * .9 + 40))
    shade.paste(255, (0, 0, w, GOLD))
    for y in range(GOLD):                                   # a band of plain gold for her rings
        f = math.sin(math.pi * (y + .5) / GOLD)
        d.line((0, y, w, y), fill=tuple(int(a + (b - a) * f ** 1.6) for a, b in zip((112, 66, 20), (255, 226, 140))))
    for x in range(0, w, 32):
        d.line((x, 0, x, GOLD), fill=(120, 74, 24))
    pic = Chops.multiply(pic, Image.merge('RGB', (shade,) * 3))
    pic.putalpha(alpha)
    glow.paste((0, 0, 0), (0, y0, w, h))
    glow.paste((26, 15, 3), (0, 0, w, GOLD))
    return pic, glow.resize((256, 256), Image.LANCZOS).convert('RGBA')


# --------------------------------------------------------------------------- small helpers
def seat(k, g, name, way, near=None, r=1e9):
    """the point of the old mesh g on the old bone `name` that lies farthest towards way: (point, its normal); near, r: only
    points within r of near"""
    i, w = k.b.node(name), KB.unit(way)
    best = max((j for j in range(len(g.P)) if i in g.W[j] and (near is None or K.dist(g.P[j], near) < r)), key=lambda j: KB.dot(g.P[j], w))
    return g.P[best], g.N[best]


def cord(k, a, b, r, W, seed=1, strands=3, wind=1.0, mat='soul', n=9, bulge=0.0, size=.34):
    """strands of light that wind around each other from a to b; r: how far from the middle, a number or a function"""
    d = KB.unit(K.sub(b, a))
    u = KB.unit(KB.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)))
    v = KB.cross(d, u)
    r = K.fn(r)
    long_ = K.dist(a, b)
    share = lambda p: W(max(0.0, min(1.0, KB.dot(K.sub(p, a), d) / long_)))
    for i in range(strands):
        w0 = 2 * math.pi * i / strands + seed
        pts = []
        for j in range(n + 1):
            f = j / float(n)
            w = w0 + 2 * math.pi * wind * f
            q = r(f) + bulge * math.sin(math.pi * f)
            pts.append(K.add(K.add(K.mix(a, b, f), u, q * math.cos(w)), v, q * math.sin(w)))
        ln = K.Line(pts)
        t = lambda f: size * r(f) * (.75 + .25 * math.sin(3.0 * math.pi * f + i))
        K.tube(k, mat, ln, lambda f: [(x * t(f), y * t(f)) for x, y in ((1, 0), (.31, .95), (-.81, .59), (-.81, -.59), (.31, -.95), (1, 0))],
               lambda f, g_: (.25 * g_, long_ * f / 40.0), share, u, n, 80, False, False)


def sleeve(k, a, b, r, W, mat='aura', n=5, m=10, tile=46.0):
    """a skin of moving light around a line"""
    d = KB.unit(K.sub(b, a))
    r, long_ = K.fn(r), K.dist(a, b)
    ln = K.Line([a, K.mix(a, b, .5), b])
    ring = [(math.cos(2 * math.pi * i / m), math.sin(2 * math.pi * i / m)) for i in range(m + 1)]
    share = lambda p: W(max(0.0, min(1.0, KB.dot(K.sub(p, a), d) / long_)))
    K.tube(k, mat, ln, lambda f: [(x * r(f), y * r(f)) for x, y in ring], lambda f, g_: (g_, long_ * f / tile), share, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0), n, 90, False, False)


def orbit(k, c, axis, R, W, parts, stars, r=1.1, mat='sky'):
    """a golden ring in pieces around c, with stars in its gaps: parts [(from, to)], stars [at] in degrees"""
    ax = KB.unit(axis)
    u = KB.unit(KB.cross(ax, (0, 0, 1) if abs(ax[2]) < .8 else (1, 0, 0)))
    v = KB.cross(ax, u)
    P = lambda deg, q=R: K.add(K.add(c, u, q * math.cos(math.radians(deg))), v, q * math.sin(math.radians(deg)))
    O = lambda deg: KB.unit(K.sub(P(deg), c))
    v1 = (GOLD - 2.0) / 512
    for d0, d1 in parts:
        n = max(8, int(abs(d1 - d0) / 8.0))
        ln = K.Line([P(d0 + (d1 - d0) * i / n) for i in range(n + 1)])
        q = lambda f: r * (.30 + .70 * math.sin(math.pi * f) ** .5)
        K.tube(k, mat, ln, lambda f: [(x * q(f), y * q(f) * 1.7) for x, y in ((1, 0), (.3, .8), (-1, .55), (-1, -.55), (.3, -.8), (1, 0))],
               lambda f, g_: (ln.length * f / 26.0, v1 * (.06 + .88 * g_)), W, lambda f: O(d0 + (d1 - d0) * f), n, 50)
    for d in stars:
        K.star(k, P(d), ax, O(d), r * 5.4, W, long_=1.35, thick=.22)
    return P


# --------------------------------------------------------------------------- the golem
def golem(data, worn):
    data = VF.warp(data, 'Death 1', [(0, 0), (2600, 2600)])     # behind it the file goes on with a second copy: it rose and fell again
    k = S.Suit(data, 'Golem')
    g = k.b.m.geos[0]
    pic, lit = golem_picture(_worn(worn, 'main_diffuse.blp'))
    skin, glow = A.DIR + 'Golem_skin.blp', A.DIR + 'Golem_skin_glow.blp'
    k.pics[skin], k.pics[glow] = (pic, _full(pic)), (lit, _full(lit))
    k.own['stone_'] = lambda: k.layers([(0, 0x0, skin, None, None), (3, 0x1, glow, None, None), (3, 0x3, S.RIM, None, .42)])
    k.vis = 0
    k.put('stone_', g.copy())
    N = dict(low='pelvis_bind_jnt', chest='spine_03_bind_jnt', head='bone_head')
    B, L = k.bones(N), k.life
    chest, low = {B['chest']: 1.0}, {B['low']: 1.0}
    # its heart burns behind the skull
    s0, s1 = k.span('Death 1')
    k.vis = k.fade([(s0, 1.0), (s0 + 700, 1.0), (s0 + 1350, 0.0), (s1, 0.0)])         # the fire goes out as it falls apart
    heart = k.limb('GolemHeart', L.pulse(.88, 1.14, 1900), on=N['chest'], at=(-3, 0, 168))
    S.gem(k, (-6, 0, 168), (0, 0, 1), 34, 9.0, {heart: 1.0}, 3, 6, 'soul')
    k.put('halo', K.pane((1, 0, 169), (0, 1, 0), K.UP, 25, K.HALO, {heart: 1.0}))
    k.glint((4, 0, 170), 24, {heart: 1.0})
    for s in (1, -1):
        S.eye(k, (21.6, 3.0 * s, 171.2), (.95, .15 * s, .15), 1.7, {B['head']: 1.0})
    # what holds its stones together
    cord(k, (-8, 0, 146), (-10, 0, 104), 5.4, along((.15, B['chest']), (.85, B['low'])), 1, 4, .8, 'soul', 9, 2.0, .36)
    sleeve(k, (-8, 0, 148), (-10, 0, 104), K.shape((0, 9), (.5, 13), (1, 9)), along((.15, B['chest']), (.85, B['low'])))
    fire = k.vis
    for s, q in ((1, 'L'), (-1, 'R')):
        k.vis = fire
        up, fore, thigh, shin = [k.bone('%s_%s_bind_jnt' % (q, n)) for n in ('upr_arm', 'lwr_arm', 'leg_01', 'leg_02')]
        a = (-9, 18 * s, 176), (-10, 52 * s, 182)
        cord(k, a[0], a[1], 5.0, along((.25, B['chest']), (.75, up)), 2 * s, 3, .7, 'soul', 8, 1.5, .38)
        sleeve(k, a[0], a[1], K.shape((0, 9), (.5, 11), (1, 9)), along((.25, B['chest']), (.75, up)))
        a = (-9, 73 * s, 172), (-6, 99 * s, 138)
        cord(k, a[0], a[1], 4.6, along((.3, up), (.8, fore)), 3 * s, 3, .7, 'soul', 8, 1.5, .38)
        sleeve(k, a[0], a[1], K.shape((0, 9), (.5, 11), (1, 9)), along((.3, up), (.8, fore)))
        for f, p in (('tmb_01', (8, 101, 90)), ('ind_finger_01', (12, 118, 90)), ('mid_finger_01', (-1, 124, 90)), ('rng_finger_01', (-14, 121, 89))):
            cord(k, (-4 + .2 * p[0], (109 + .15 * (p[1] - 109)) * s, 106), (p[0], p[1] * s, p[2]), 1.5, along((.2, fore), (.8, k.bone('%s_%s_bind_jnt' % (q, f)))), 5, 2, .6, 'soul', 5, .4, .55)
        cord(k, (-9, 7 * s, 107), (-7, 19 * s, 90), 3.6, along((.2, B['low']), (.8, thigh)), 4 * s, 3, .6, 'soul', 6, .8, .40)
        cord(k, (-6, 20 * s, 82), (-5, 27 * s, 58), 3.8, along((.2, thigh), (.8, shin)), 5 * s, 3, .6, 'soul', 6, 1.0, .40)
        sleeve(k, (-6, 20 * s, 84), (-5, 27 * s, 56), K.shape((0, 7), (.5, 9), (1, 7)), along((.2, thigh), (.8, shin)))
        # crystals grow out of the stones
        k.vis = 0
        for way, h, r, n, sd in (((-.62, .30 * s, .72), 46, 8.0, 6, 3), ((-.9, -.1 * s, -.1), 30, 6.0, 4, 8), ((.25, .9 * s, .35), 26, 5.2, 4, 12)):
            p, m = seat(k, g, '%s_upr_arm_bind_jnt' % q, way, (-14, 62 * s, 190), 34)         # not on the tip of its long spike
            K.cluster(k, K.add(p, way, -5), KB.unit(K.add(way, m, .5)), h, r, n, {up: 1.0}, sd if s > 0 else sd + 20, .75)
        for way, h, r, n, sd in (((-.75, .75 * s, .0), 30, 5.6, 4, 5), ((-.6, .5 * s, -.6), 20, 4.0, 3, 9)):
            p, m = seat(k, g, '%s_lwr_arm_bind_jnt' % q, way)
            K.cluster(k, K.add(p, way, -4), KB.unit(K.add(way, m, .5)), h, r, n, {fore: 1.0}, sd if s > 0 else sd + 20, .7)
        p, m = seat(k, g, '%s_leg_02_bind_jnt' % q, (.7, .3 * s, .6))
        K.cluster(k, K.add(p, m, -3), KB.unit(K.add((.6, .25 * s, .8), m, .5)), 18, 4.0, 3, {shin: 1.0}, 6 + s, .7)
        # a band of signs floats around each forearm
        ring = k.limb('GolemBand' + q, L.turning(9000, s, (0, .25 * s, -1)), on='%s_lwr_arm_bind_jnt' % q, at=(-6, 105 * s, 119))
        V.band(k, (-6, 105 * s, 119), (0, .25 * s, -1), 22.0, 8.0, 1.5, {ring: 1.0}, 20)
    k.vis = 0
    for way, h, r, n, sd in (((-1, 0, .55), 44, 8.0, 6, 2), ((-1, .45, .0), 27, 5.4, 4, 7), ((-1, -.45, .0), 29, 5.4, 4, 9)):
        p, m = seat(k, g, N['chest'], way)
        K.cluster(k, K.add(p, KB.unit(way), -5), KB.unit(K.add(way, m, .4)), h, r, n, chest, sd, .7)
    # a broken ring binds its middle
    ring = k.limb('GolemRing', L.turning(14000, 1), on=N['low'], at=(-10, 0, 118))
    K.broken_ring(k, (-10, 0, 118), (.10, 0, 1), 41, {ring: 1.0}, ((8, 104), (128, 224), (248, 344)), 2.7, 1.3, stars=(116, 236, 356), size=1.0)
    k.portrait(N['head'], (4, 0, 170), 118, 26, 6)
    return k.finish(), k.pics, {}


# --------------------------------------------------------------------------- the thrasher
def thrash(data, worn):
    # the light of its end had a border that showed as a square
    flash = A.DIR + 'Thrash_flash.blp'
    im = _worn(worn, 'azureglow4.blp', 256).convert('RGB').point([max(0, int((v - 9) * 255 / 246.0)) for v in range(256)] * 3)
    data = _renamed(data, 'AzureGlow4.blp', flash)
    glow_ = A.DIR + 'Thrash_flare.blp'                       # nor does the game's own flare end in black: five of them one over the other
    data = _renamed(data, 'Textures\\Flare.blp', glow_, None)
    k = S.Suit(VF.warp(data, 'Death', [(0, 0), (3900, 3900)]), 'Thrash')
    k.pics[flash] = (im.convert('RGBA'), _full(im))
    k.pics[glow_] = flare_picture()
    pic, lit = thrash_picture(_worn(worn, 'voidthrasher_diff.blp'), _worn(worn, 'voidthrasher_emiss.blp'))
    skin, glow = A.DIR + 'Thrash_skin.blp', A.DIR + 'Thrash_skin_glow.blp'
    k.pics[skin], k.pics[glow] = (pic, _full(pic)), (lit, _full(lit))
    k.own['hide'] = lambda: k.layers([(0, 0x0, skin, None, None), (3, 0x11, glow, None, None), (3, 0x3, S.RIM, None, .17)])
    geos = k.b.m.geos
    body = [i for i, g in enumerate(geos) if g.mat == 1]
    k.b.keep = [i for i in range(len(geos)) if i not in body]
    s0, s1 = k.span('Death')
    k.vis = k.fade([(s0, 1.0), (s0 + 1190, 1.0), (s0 + 1420, 0.0), (s1, 0.0)])         # it stood there after its own explosion
    for i in body:
        k.put('hide', geos[i].copy())
    head, right, left = geos[1], geos[2], geos[3]
    for name, g, ways in (
            ('Bone_Torso', head, (((-1, 0, .55), 170, 30, 6, 3), ((-1, .55, -.1), 105, 21, 5, 7), ((-1, -.55, -.1), 112, 21, 5, 9))),
            ('Bone_Neck', head, (((-.75, 0, .75), 120, 23, 5, 4),)),
            ('Bone_Arm_L', left, (((-.4, .5, .85), 96, 19, 5, 5),)), ('Bone_Arm_R', right, (((-.4, -.5, .85), 100, 19, 5, 15),)),
            ('Bone_ArmFore_L', left, (((-.7, .7, .5), 92, 18, 5, 6), ((-.9, .2, -.1), 66, 14, 4, 26))),
            ('Bone_ArmFore_R', right, (((-.7, -.7, .5), 88, 18, 5, 16), ((-.9, -.2, -.1), 70, 14, 4, 36)))):
        W = {k.bone(name): 1.0}
        for way, h, r, n, sd in ways:
            p, m = seat(k, g, name, way)
            K.cluster(k, K.add(p, KB.unit(way), -12), KB.unit(K.add(way, m, .4)), h, r, n, W, sd, .75)
    return VF.faded(k.finish(), 'Death', 3200, 3860), k.pics, {}         # its lights must not hang in the air as its corpse


# --------------------------------------------------------------------------- Azeroth
def azeroth(data, worn):
    k = S.Suit(data, 'Azeroth')
    k.b.keep = list(range(len(k.b.m.geos)))
    k.vis = 0
    pic, lit = sky_picture()
    skin, glow = A.DIR + 'Azeroth_sky.blp', A.DIR + 'Azeroth_sky_glow.blp'
    k.pics[skin], k.pics[glow] = (pic, _full(pic)), (lit, _full(lit))
    k.own['sky'] = lambda: k.layers([(1, 0x10, skin, None, None), (3, 0x11, glow, None, None)])
    B, L = k.bones(dict(hip='pelvis_bind_jnt', ll='L_leg_01_bind_jnt', lk='L_leg_02_bind_jnt', rl='R_leg_01_bind_jnt', rk='R_leg_02_bind_jnt', chest='bone_chest')), k.life
    # the gown: open in front, closed behind; three rows of new bones let it swing
    hem = {}
    for n, (s, x, y) in enumerate((('L', -2, 9), ('B', -9, 0), ('R', -2, -9))):
        ph = 2.1 * n
        ax = (0, 1, 0) if s == 'B' else (1, 0, 0)
        a = k.limb('Sky%s1' % s, L.sway(ax, 2.2, 3700, ph), on='pelvis_bind_jnt', at=(x, y, 57))
        b = k.limb('Sky%s2' % s, L.sway(ax, 4.0, 3700, ph - .7), on=a, at=(x * 1.5 - 2, y * 1.25, 40))
        c = k.limb('Sky%s3' % s, L.sway(ax, 6.0, 3700, ph - 1.4), on=b, at=(x * 2.0 - 4, y * 1.5, 22))
        hem[s] = (a, b, c)
    rows, cols = 11, 28
    rim, UV = [], []
    for i in range(rows):
        f = i / float(rows - 1)
        z = 61.5 - 56.5 * f
        r = 8.4 + 15.0 * f ** .82
        rim.append([])
        for j in range(cols + 1):
            t = j / float(cols)
            a = 52 + 256 * t + (1 - 2 * t) * (-10 * f)              # it opens further towards the ground
            w = r * (1 + .10 * f * math.cos(math.radians(9 * a)))
            rim[-1].append((-1.0 - 5.0 * f + w * .92 * math.cos(math.radians(a)), w * 1.06 * math.sin(math.radians(a)), z - 2.2 * f * math.cos(math.radians(2 * a)) ))
        UV.append([(2.0 * j / cols, .05 + .945 * f) for j in range(cols + 1)])

    def share(p):
        f = max(0.0, min(1.0, (61.5 - p[2]) / 56.5))
        a = math.degrees(math.atan2(p[1], p[0] + 3))
        side = min(1.0, max(0.0, abs(p[1]) / 14.0)) if p[0] > -14 else min(1.0, max(0.0, (abs(p[1]) - 4) / 12.0))
        s = hem['L' if p[1] > 0 else 'R']
        q = {}

        def give(bone, v):
            if v > .02:
                q[bone] = q.get(bone, 0) + v
        t = f * 3.0
        for name, w in ((s, side), (hem['B'], 1 - side)):
            at = [(B['hip'], max(0.0, 1 - t)), (name[0], max(0.0, 1 - abs(t - 1))), (name[1], max(0.0, 1 - abs(t - 2))), (name[2], max(0.0, 1 - abs(t - 3)) if t < 3 else 1.0)]
            for bone, v in at:
                give(bone, v * w)
        leg = .40 * side * min(1.0, f * 2.2)                        # part of each step reaches the cloth
        for b in q:
            q[b] *= 1 - leg
        g_, n_ = (B['ll'], B['lk']) if p[1] > 0 else (B['rl'], B['rk'])
        h = min(1.0, max(0.0, (f - .38) / .3))
        give(g_, leg * (1 - h))
        give(n_, leg * h)
        top = sorted(q.items(), key=lambda e: -e[1])[:4]
        tot = sum(v for _, v in top)
        return {b: v / tot for b, v in top}
    k.put('sky', F.loft(rim, UV, share, crease=80))
    # golden rings with stars turn around the soul of a world, until she falls
    s0, s1 = k.span('Death 1')
    k.vis = k.fade([(s0, 1.0), (s0 + 450, 1.0), (s0 + 1100, 0.0), (s1, 0.0)])
    c = (-2, 0, 74)
    hub = k.limb('Orbit', L.hover(1.6, 4300), on='bone_chest', at=c)
    for i, (R, axis, ms, way, parts, stars) in enumerate((
            (44, (.34, .12, .93), 16000, 1, ((6, 170), (190, 350)), (0, 180)),
            (37.5, (.72, .55, .42), 12500, -1, ((10, 164), (196, 344)), (87,)))):
        ax = KB.unit(axis)
        b = k.limb('OrbitRing%d' % i, L.turning(ms, way, ax), on=hub, at=c)
        P = orbit(k, c, ax, R, {b: 1.0}, parts, stars)
        for j in range(3 if i else 4):
            p = P(35 + (120 if i else 90) * j)
            S.gem(k, p, ax, 7.5, 1.9, {b: 1.0}, 11 * i + j, 5, 'soul')
            k.glint(p, 5.0, {b: 1.0})
    k.crest(120)
    return k.finish(), k.pics, {}
