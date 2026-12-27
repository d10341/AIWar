"""Pictures of plain things for the buildings of the races from the Reforged map (rf_spire, rf_nest): rock, bark, leaves, twigs,
planks, a gate, a banner. The map names pictures for them that only the Reforged game has, so they are painted here. All but the
gate, the banner and the rings of a log repeat both ways; every one takes the colours (stops) of its race."""
import math
import random

import rf_trim as RT
import texatlas as TA

_made = {}


def _once(f):
    """the same picture is painted once in a run"""
    def g(*a, **kw):
        k = (f.__name__, repr(a), repr(sorted(kw.items())))
        if k not in _made:
            _made[k] = f(*a, **kw)
        return _made[k].copy()
    g.__name__, g.__doc__ = f.__name__, f.__doc__
    return g


def _mul(l, n, k):
    """a grey picture times 1 + k * (noise round 128)"""
    return TA.to_l(TA.calc(lambda a: a['l'] * (1.0 + k * (a['n'] / 128.0 - 1.0)), l=l.convert('F'), n=n.convert('F')))


def cells(size, n, seed, shake=.42):
    """for every point of a repeating picture: (number of the nearest of n x n scattered places, how far it lies from the border to
    the next one, dx, dy to its place), all in units of the picture's side"""
    rnd = random.Random(seed)
    at = {(i, j): ((i + .5 + rnd.uniform(-shake, shake)) / n, (j + .5 + rnd.uniform(-shake, shake)) / n) for i in range(n) for j in range(n)}
    out = []
    for y in range(size):
        v = (y + .5) / size
        for x in range(size):
            u = (x + .5) / size
            ci, cj = int(u * n), int(v * n)
            best = []
            for i in (ci - 1, ci, ci + 1):
                for j in (cj - 1, cj, cj + 1):
                    a, b = at[i % n, j % n]
                    dx, dy = u - (a + i // n), v - (b + j // n)
                    best.append((dx * dx + dy * dy, (i % n) * n + j % n, dx, dy))
            best.sort()
            d1, d2 = math.sqrt(best[0][0]), math.sqrt(best[1][0])
            out.append((best[0][1], d2 - d1, best[0][2], best[0][3]))
    return out


@_once
def rock(stops, size=256, seed=5, n=5, deep=.62, grain=.5):
    """weathered rock: faces that lean this way and that, cracks where they meet"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    l = [0.0] * (size * size)
    for m, k, wide in ((n, 1.0, .030), (n * 3 - 1, .42, .012)):
        lean = [(rnd.gauss(0, 1.0), rnd.gauss(0, 1.0), rnd.gauss(0, 13)) for _ in range(m * m)]
        for i, (c, edge, dx, dy) in enumerate(cells(size, m, seed + m)):
            gx, gy, tone = lean[c]
            v = tone + 74 * m / 5.0 * (gx * dx + gy * dy)
            if edge < wide:                                     # a crack: dark in it, its lower rim catches the light
                v -= deep * 92 * (1 - edge / wide) ** 1.4
            l[i] += k * v
    im = Image.new('L', (size, size))
    im.putdata([max(0, min(255, int(138 + v))) for v in l])
    big = Image.new('L', (size * 3, size * 3))
    for i in range(9):
        big.paste(im, (size * (i % 3), size * (i // 3)))
    im = big.filter(F.GaussianBlur(.9)).crop((size, size, 2 * size, 2 * size))
    im = _mul(im, RT.noise((size, size), 40, seed + 1, 60), .24)
    im = _mul(im, RT.noise((size, size), 9, seed + 2, 50), .20)
    im = _mul(im, RT.noise((size, size), 2, seed + 3, 60), .16 * grain * 2)
    return RT.lit(im, stops).convert('RGBA')


@_once
def foliage(stops, size=256, seed=7, leaf=17.0, n=1500, pointed=.55):
    """leaves over leaves, the deeper the darker"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    S = 2
    big = Image.new('L', (size * S, size * S), 18)
    d = D.Draw(big)
    for k in range(n):
        f = k / float(n)
        x, y, a = rnd.uniform(0, size), rnd.uniform(0, size), rnd.uniform(-1.25, 1.25) + math.pi / 2
        r = leaf * rnd.uniform(.75, 1.15) * (1.15 - .3 * f)
        tone = 30 + 168 * f ** 1.35 + rnd.uniform(-24, 24)
        ca, sa = math.cos(a), math.sin(a)
        side = [(0, 0), (.22, .30), (.50, .36), (.76, .22), (1, 0)]
        at = lambda u, w, ox, oy: ((x + ox + (u * ca - w * sa) * r) * S, (y + oy + (u * sa + w * ca) * r) * S)
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                if not (-leaf * 1.3 < x + ox < size + leaf * 1.3 and -leaf * 1.3 < y + oy < size + leaf * 1.3):
                    continue
                q = lambda s: [at(u, w * s * pointed * 2, ox, oy) for u, w in side]
                d.polygon([(p[0] + 2, p[1] + 4) for p in q(1.06) + q(-1.06)[::-1]], fill=int(max(4, tone * .34)))
                d.polygon(q(1) + [at(0, 0, ox, oy)], fill=int(min(255, tone + 26)))
                d.polygon(q(-1) + [at(0, 0, ox, oy)], fill=int(max(0, tone - 14)))
                d.line([at(0, 0, ox, oy), at(.95, 0, ox, oy)], fill=int(max(0, tone - 40)), width=1)
    im = big.resize((size, size), Image.LANCZOS)
    im = _mul(im, RT.noise((size, size), 30, seed + 1, 60), .22)
    return RT.lit(im, stops).convert('RGBA')


@_once
def bark(stops, size=256, seed=11, lines=26):
    """bark: long cracks that run up and down it"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    S = 2
    n = size * S
    big = Image.new('L', (n, n), 150)
    d = D.Draw(big)
    for i in range(lines):
        x0 = (i + rnd.uniform(-.3, .3)) * n / lines
        waves = [(rnd.uniform(2, 7) * S, rnd.choice((1, 2, 3)), rnd.uniform(0, 6.3)) for _ in range(3)]
        path = [(x0 + sum(a * math.sin(2 * math.pi * k * y / 32.0 + p) for a, k, p in waves), y * n / 32.0) for y in range(33)]
        w = rnd.uniform(2.0, 6.5) * S
        for ox in (-n, 0, n):
            q = [(x + ox, y) for x, y in path]
            d.line([(x + w * .8, y) for x, y in q], fill=206, width=int(w * .8))
            d.line(q, fill=int(rnd.uniform(26, 62)), width=int(w))
    for _ in range(90):
        x, y, l = rnd.uniform(0, n), rnd.uniform(0, n), rnd.uniform(8, 22) * S
        d.line([(x, y), (x + l, y + rnd.uniform(-3, 3) * S)], fill=int(rnd.uniform(60, 110)), width=S)
    im = big.resize((size, size), Image.LANCZOS)
    im = _mul(im, RT.noise((size // 6 * 6, size), 5, seed + 1, 60).resize((size, size)), .30)
    im = _mul(im, RT.noise((size, size), 36, seed + 2, 60), .22)
    return RT.lit(im, stops).convert('RGBA')


@_once
def rings(stops, size=64, seed=13):
    """the end of a log"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    n = size * 4
    im = Image.new('L', (n, n), 70)
    d = D.Draw(im)
    cx, cy, r = n * .5, n * .5, n * .5
    k = 1.0
    while k > .06:
        x, y = cx + n * .03 * (1 - k), cy - n * .04 * (1 - k)
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=int(78 if k > .93 else rnd.uniform(168, 226)))
        k -= rnd.uniform(.035, .075)
        d.ellipse((x - r * k - 3, y - r * k - 3, x + r * k + 3, y + r * k + 3), fill=int(rnd.uniform(108, 140)))
    for _ in range(5):
        a = rnd.uniform(0, 6.3)
        d.line([(cx, cy), (cx + math.cos(a) * r * .8, cy + math.sin(a) * r * .8)], fill=96, width=4)
    return RT.lit(im.resize((size, size), Image.LANCZOS), stops).convert('RGBA')


@_once
def twigs(stops, size=256, seed=17, n=420, thick=(3, 8), bend=.25):
    """twigs laid across each other, as in a nest"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    S = 2
    big = Image.new('L', (size * S, size * S), 26)
    d = D.Draw(big)
    for k in range(n):
        f = k / float(n)
        x, y, a, l = rnd.uniform(0, size), rnd.uniform(0, size), rnd.gauss(0, .55), rnd.uniform(.3, .75) * size
        w, tone, b = rnd.uniform(*thick) * (1.1 - .3 * f), 44 + 150 * f + rnd.uniform(-26, 26), rnd.uniform(-bend, bend)
        path = [(x + math.cos(a + b * t) * l * (t - .5), y + math.sin(a + b * t) * l * (t - .5)) for t in (0, .25, .5, .75, 1)]
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                q = [((px + ox) * S, (py + oy) * S) for px, py in path]
                if max(p[0] for p in q) < 0 or min(p[0] for p in q) > size * S or max(p[1] for p in q) < 0 or min(p[1] for p in q) > size * S:
                    continue
                d.line([(px + 1, py + w * .8) for px, py in q], fill=int(tone * .30), width=int(w * S))
                d.line(q, fill=int(max(0, tone * .72)), width=int(w * S))
                d.line([(px, py - w * .4) for px, py in q], fill=int(min(255, tone * 1.2)), width=int(w * S * .45))
    im = big.resize((size, size), Image.LANCZOS)
    im = _mul(im, RT.noise((size, size), 3, seed + 1, 60), .22)
    return RT.lit(im, stops).convert('RGBA')


@_once
def boards(stops, size=256, seed=19, n=6, gap=.09):
    """planks of worn wood that run from left to right: grain, knots, nails, a dark gap between two"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    S = 2
    W = size * S
    big = Image.new('L', (W, W), 30)
    d = D.Draw(big)
    h = W / float(n)
    for j in range(n):
        y0, y1, tone = j * h + h * gap / 2, (j + 1) * h - h * gap / 2, 150 + rnd.gauss(0, 15)
        d.rectangle((0, y0, W, y1), fill=int(tone))
        for _ in range(11):
            y, a, k, p = rnd.uniform(y0 + 3, y1 - 3), rnd.uniform(1, 4) * S, rnd.choice((1, 1, 2)), rnd.uniform(0, 6.3)
            q = [(x * W / 24.0, min(y1 - 2, max(y0 + 2, y + a * math.sin(2 * math.pi * k * x / 24.0 + p)))) for x in range(25)]
            d.line(q, fill=int(tone - rnd.uniform(14, 48)), width=rnd.choice((1, 2, 2, 3)))
        d.line([(0, y0 + 2), (W, y0 + 2)], fill=int(min(255, tone + 56)), width=3)
        d.line([(0, y1 - 2), (W, y1 - 2)], fill=int(tone * .5), width=4)
        x = rnd.uniform(.1, .9) * W
        d.line([(x, y0), (x, y1)], fill=34, width=4)
        d.line([(x + 4, y0), (x + 4, y1)], fill=int(min(255, tone + 34)), width=2)
        for s in (-14, 16):
            for y in (y0 + h * .28, y0 + h * .68):
                d.ellipse((x + s - 3, y - 3, x + s + 4, y + 4), fill=42)
                d.ellipse((x + s - 2, y - 3, x + s + 1, y), fill=216)
        kx, ky = rnd.uniform(0, W), (y0 + y1) / 2 + rnd.uniform(-.15, .15) * h
        for r in (9, 6, 3):
            d.ellipse((kx - r * 1.7, ky - r, kx + r * 1.7, ky + r), outline=int(tone - 60 + r * 3), width=2)
    im = big.resize((size, size), Image.LANCZOS)
    im = _mul(im, RT.noise((size, size), 3, seed + 1, 60), .12)
    im = _mul(im, RT.noise((size, size), 48, seed + 2, 60), .16)
    return RT.lit(im, stops).convert('RGBA')


def _star(d, c, r, n, thin, fill, phase=0.0):
    for i in range(n):
        a = 2 * math.pi * i / n + phase
        l = r if i % 2 == 0 else r * .66
        d.polygon([(c[0] + math.cos(a) * l, c[1] + math.sin(a) * l), (c[0] + math.cos(a + thin) * r * .26, c[1] + math.sin(a + thin) * r * .26),
                   (c[0] + math.cos(a - thin) * r * .26, c[1] + math.sin(a - thin) * r * .26)], fill=fill)


@_once
def gate(wood, metal, size=(256, 256), seed=23):
    """two leaves of a gate of dark wood with fittings of metal: a rising sun over both of them"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    S = 3
    W, H = size[0] * S, size[1] * S
    l, m = Image.new('L', (W, H), 128), Image.new('L', (W, H), 0)
    d, e = D.Draw(l), D.Draw(m)
    n = 10
    for i in range(n):
        tone = 138 + rnd.gauss(0, 12)
        x0, x1 = i * W / n, (i + 1) * W / n
        d.rectangle((x0, 0, x1, H), fill=int(tone))
        for _ in range(9):
            x = rnd.uniform(x0 + 4, x1 - 4)
            d.line([(x, 0), (x + rnd.uniform(-5, 5), H)], fill=int(tone - rnd.uniform(12, 40)), width=S)
        d.line([(x0 + 1, 0), (x0 + 1, H)], fill=34, width=2 * S)
        d.line([(x0 + 3 * S, 0), (x0 + 3 * S, H)], fill=int(min(255, tone + 34)), width=S)
    t = W * .035
    for x0, x1 in ((0, W / 2 - t * .3), (W / 2 + t * .3, W)):   # a frame round each leaf
        e.rectangle((x0, 0, x1, t * 1.5), fill=255)
        e.rectangle((x0, H - t * 2.2, x1, H), fill=255)
        e.rectangle((x0, 0, x0 + t, H), fill=255)
        e.rectangle((x1 - t, 0, x1, H), fill=255)
        for y in (H * .30, H * .74):                            # its bands end in a curl
            out = x0 < 1
            a, b = (x0, x0 + W * .30) if out else (x1 - W * .30, x1)
            e.rectangle((a, y - t * .45, b, y + t * .45), fill=255)
            c = b if out else a
            e.ellipse((c - t, y - t, c + t, y + t), fill=255)
            e.ellipse((c - t * .45, y - t * .45, c + t * .45, y + t * .45), fill=0)
    c = (W / 2, H * .50)
    _star(e, c, W * .30, 24, .13, 255, math.pi / 2)
    e.ellipse((c[0] - W * .115, c[1] - W * .115, c[0] + W * .115, c[1] + W * .115), fill=255)
    e.ellipse((c[0] - W * .085, c[1] - W * .085, c[0] + W * .085, c[1] + W * .085), fill=0)
    e.ellipse((c[0] - W * .060, c[1] - W * .060, c[0] + W * .060, c[1] + W * .060), fill=255)
    for s in (-1, 1):                                           # the handles
        x = W / 2 + s * W * .055
        e.ellipse((x - t * .9, H * .67 - t * .9, x + t * .9, H * .67 + t * .9), fill=255)
        e.ellipse((x - t * .45, H * .67 - t * .45, x + t * .45, H * .67 + t * .45), fill=0)
    d.line([(W / 2, 0), (W / 2, H)], fill=20, width=3 * S)
    e.line([(W / 2, 0), (W / 2, H)], fill=0, width=2 * S)
    l, m = l.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    drop = Ch.subtract(Ch.offset(m, 2, 3).filter(F.GaussianBlur(2)), m).point(lambda v: v // 2)
    l = Ch.subtract(l, drop)
    g = Ch.add(RT.raised(m, 1.2), RT.noise(size, 4, seed).point(lambda v: 128 + (v - 128) // 4), 1, -110)
    return Image.composite(RT.lit(g, metal), RT.lit(l, wood), m).convert('RGBA')


@_once
def banner(cloth, metal, size=(128, 256), seed=29, sign='sun'):
    """a hanging cloth in the player's colour (its alpha lets it through) with a border and a sign of gold and a fringe"""
    import rf_paint as P
    Image, Ch, D, F = RT._pil()
    S = 3
    W, H = size[0] * S, size[1] * S
    m, d2 = Image.new('L', (W, H), 0), None
    e = D.Draw(m)
    b = W * .055
    e.rectangle((0, 0, W, b * 1.4), fill=255)
    for x in (b * .9, W - b * 1.5):
        e.rectangle((x, 0, x + b * .6, H * .93), fill=255)
    e.rectangle((b * .9, H * .915, W - b * .9, H * .93), fill=255)
    for i in range(26):                                         # the fringe
        x = (i + .5) * W / 26
        e.line([(x, H * .945), (x, H)], fill=235 if i % 2 else 180, width=int(W * .022))
    c = (W / 2, H * .42)
    if sign == 'sun':
        _star(e, c, W * .33, 16, .20, 255, math.pi / 2)
        e.ellipse((c[0] - W * .13, c[1] - W * .13, c[0] + W * .13, c[1] + W * .13), fill=255)
        e.ellipse((c[0] - W * .09, c[1] - W * .09, c[0] + W * .09, c[1] + W * .09), fill=0)
        e.ellipse((c[0] - W * .055, c[1] - W * .055, c[0] + W * .055, c[1] + W * .055), fill=255)
        for s in (-1, 1):                                       # two wings below it
            for k in range(4):
                a = math.radians(18 + 17 * k)
                l = W * (.36 - .035 * k)
                p0 = (c[0] + s * W * .03, c[1] + W * .60)
                p1 = (p0[0] + s * math.cos(a) * l, p0[1] - math.sin(a) * l)
                n = (math.sin(a) * W * .035, math.cos(a) * W * .035)
                e.polygon([p0, ((p0[0] + p1[0]) / 2 + s * n[0], (p0[1] + p1[1]) / 2 + n[1]), p1, ((p0[0] + p1[0]) / 2 - s * n[0], (p0[1] + p1[1]) / 2 - n[1])], fill=255)
    elif sign == 'spider':
        r = W * .10
        e.ellipse((c[0] - r, c[1] - r * .4, c[0] + r, c[1] + r * 2.6), fill=255)
        e.ellipse((c[0] - r * .7, c[1] - r * 1.5, c[0] + r * .7, c[1]), fill=255)
        for s in (-1, 1):
            for k, (a, l1, l2, down) in enumerate(((62, .23, .24, -1), (22, .24, .22, -1), (-18, .24, .24, 1), (-55, .24, .30, 1))):
                a = math.radians(a)
                p0 = (c[0] + s * r * .5, c[1] - r * .2)
                p1 = (p0[0] + s * math.cos(a) * W * l1, p0[1] - math.sin(a) * W * l1)
                p2 = (p1[0] + s * W * .07, p1[1] + down * W * l2)
                e.line([p0, p1, p2], fill=255, width=int(W * .034), joint='curve')
    m = m.resize(size, Image.LANCZOS)
    row = Image.new('L', (size[0], 1))
    row.putdata([int(158 + 40 * math.sin(2 * math.pi * 2.5 * x / size[0] + .6) + 14 * math.sin(2 * math.pi * 7 * x / size[0])) for x in range(size[0])])
    l = row.resize(size)
    weave = RT.noise(size, 2, seed, 50)
    l = _mul(l, weave, .14)
    l = _mul(l, RT.noise(size, 30, seed + 1, 60), .16)
    drop = Ch.subtract(Ch.offset(m, 1, 2).filter(F.GaussianBlur(1.5)), m).point(lambda v: v // 2)
    l = Ch.subtract(l, drop)
    g = _mul(Ch.add(RT.raised(m, 1.0), l, 2, 14), weave, .16)
    im = Image.composite(RT.lit(g, metal), RT.lit(l, cloth), m)
    return P.dyed(im, m.point(lambda v: int((255 - v) * .96)), l, 1.45)


VINE = [(0, (16, 20, 8)), (70, (46, 62, 20)), (128, (98, 116, 34)), (190, (178, 168, 58)), (255, (246, 232, 138))]
GRAPE = [(0, (20, 6, 30)), (90, (70, 26, 96)), (160, (128, 62, 156)), (215, (190, 128, 206)), (255, (246, 226, 250))]


@_once
def vine(stops, fruit=None, size=256, seed=31):
    """four sprays of vine leaves on nothing: upper left a long shoot, upper right a bunch of grapes below its leaves, lower left
    leaves close together, lower right a shoot with small grapes"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    S = 4
    n = size * S
    half = n / 2.0
    l, a, g = Image.new('L', (n, n), 0), Image.new('L', (n, n), 0), Image.new('L', (n, n), 0)
    dl, da, dg = D.Draw(l), D.Draw(a), D.Draw(g)
    lobes = [(0, .02), (.20, .30), (.10, .46), (.34, .40), (.44, .60), (.58, .36), (.76, .34), (1.0, 0)]

    def leaf(x, y, r, turn, tone):
        c, s = math.cos(turn), math.sin(turn)
        at = lambda u, w: (x + (u * c - w * s) * r, y + (u * s + w * c) * r)
        one, two = [at(u, w) for u, w in lobes], [at(u, -w) for u, w in lobes]
        for d, v1, v2 in ((dl, min(255, tone + 28), tone - 12), (da, 255, 255), (dg, 0, 0)):
            d.polygon(one + [at(0, 0)], fill=int(v1))
            d.polygon(two + [at(0, 0)], fill=int(v2))
        for u, w in ((1, 0), (.44, .5), (.44, -.5), (.12, .38), (.12, -.38)):
            dl.line([at(.04, 0), at(u * .92, w * .92)], fill=int(max(0, tone - 44)), width=S)

    def bunch(x, y, w, h):
        rows = 7
        for j in range(rows):
            f = j / (rows - 1.0)
            wide = w * (1 - f) ** .75 + w * .08
            m = max(1, int(wide / (w * .20)))
            for i in range(m):
                r = w * .155
                px, py = x + (i - (m - 1) / 2.0) * r * 1.35 + rnd.uniform(-2, 2), y + f * h
                for d in (da, dg):
                    d.ellipse((px - r, py - r, px + r, py + r), fill=255)
                tone = rnd.uniform(84, 140)
                dl.ellipse((px - r, py - r, px + r, py + r), fill=int(tone * .5))
                dl.ellipse((px - r * .88, py - r * .92, px + r * .80, py + r * .78), fill=int(tone))
                dl.ellipse((px - r * .52, py - r * .60, px - r * .02, py - r * .12), fill=232)

    def shoot(x0, y0, x1, y1, m, r, grapes=False):
        q = [(x0 + (x1 - x0) * t / 12.0, y0 + (y1 - y0) * t / 12.0 + math.sin(t / 12.0 * math.pi * 2) * half * .07) for t in range(13)]
        dl.line(q, fill=88, width=3 * S)
        da.line(q, fill=255, width=3 * S)
        if grapes:
            for t in (3, 8):
                bunch(q[t][0], q[t][1] + half * .10, half * .15, half * .26)
        for i in range(m):
            t = 12.0 * (i + .5) / m
            p = q[int(t)]
            leaf(p[0], p[1], r * rnd.uniform(.8, 1.15), (1 if i % 2 else -1) * rnd.uniform(.5, 1.25), rnd.uniform(96, 176))
    shoot(half * .06, half * .5, half * .94, half * .5, 9, half * .30)
    bunch(half * 1.5, half * .36, half * .46, half * .50)
    for t, k in ((2.7, .40), (.45, .40), (1.57, .20), (3.9, .30), (-.8, .30)):
        leaf(half * 1.5, half * .22, half * k, t, rnd.uniform(110, 180))
    for i in range(30):
        f = i / 30.0
        x, y = half * rnd.uniform(.22, .78), half * (1 + rnd.uniform(.22, .78))
        leaf(x, y, half * .27, math.atan2(y - half * 1.5, x - half * .5) + rnd.uniform(-.5, .5), 62 + 120 * f)
    shoot(half * 1.06, half * 1.42, half * 1.94, half * 1.42, 8, half * .28, True)
    l, a, g = [m.resize((size, size), Image.LANCZOS) for m in (l, a, g)]
    im = Image.composite(RT.lit(l, fruit or GRAPE), RT.lit(l, stops), g).convert('RGBA')
    im = TA.bleed(im, a.point(lambda v: 255 if v > 150 else 0)).convert('RGBA')
    im.putalpha(a.point(lambda v: max(0, min(255, int((v - 60) * 1.7)))))
    return im


@_once
def earth(stops, size=128, seed=71):
    """dug earth with small stones and roots"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    l = RT.grained(Image.new('L', (size, size), 118), (RT.noise((size, size), 2, seed, 60), .55), (RT.noise((size, size), 5, seed + 1, 60), .7), (RT.noise((size, size), 22, seed + 2, 60), .5))
    d = D.Draw(l)
    for _ in range(46):
        x, y, r = rnd.uniform(0, size), rnd.uniform(0, size), rnd.uniform(1.0, 3.2)
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                d.ellipse((x + ox - r, y + oy - r * .8 + 1, x + ox + r, y + oy + r * .8 + 1), fill=48)
                d.ellipse((x + ox - r, y + oy - r * .8, x + ox + r, y + oy + r * .8), fill=int(120 + r * 26))
    return RT.lit(l.filter(F.GaussianBlur(.5)), stops).convert('RGBA')


@_once
def linen(size=64, seed=73):
    """rough cloth of sacks"""
    Image, Ch, D, F = RT._pil()
    l = Image.new('L', (size, size), 150)
    d = D.Draw(l)
    for i in range(0, size, 4):
        d.line([(i, 0), (i, size)], fill=126)
        d.line([(0, i), (size, i)], fill=134)
    l = RT.grained(l.filter(F.GaussianBlur(.7)), (RT.noise((size, size), 2, seed, 60), .3), (RT.noise((size, size), 16, seed + 1, 60), .7))
    return RT.lit(l, [(0, (30, 22, 14)), (70, (104, 82, 56)), (128, (170, 142, 104)), (185, (216, 194, 156)), (255, (250, 238, 212))]).convert('RGBA')


@_once
def marble(size=128, seed=77):
    """smooth pale stone with faint veins, for statues"""
    Image, Ch, D, F = RT._pil()
    rnd = random.Random(seed)
    v = Image.new('L', (size, size), 0)
    d = D.Draw(v)
    for _ in range(5):
        x, y, a = rnd.uniform(0, size), rnd.uniform(0, size), rnd.uniform(.4, 1.1)
        for _ in range(26):
            q = (x + math.cos(a) * 7, y + math.sin(a) * 7)
            for ox in (-size, 0, size):
                for oy in (-size, 0, size):
                    d.line([(x + ox, y + oy), (q[0] + ox, q[1] + oy)], fill=90, width=1)
            x, y, a = q[0] % size, q[1] % size, a + rnd.uniform(-.5, .5)
    l = Ch.subtract(Image.new('L', (size, size), 206), v.filter(F.GaussianBlur(1.2)).point(lambda q: q // 2))
    l = RT.grained(l, (RT.noise((size, size), 20, seed, 60), .28), (RT.noise((size, size), 2, seed + 1), .07))
    return RT.lit(l, [(0, (60, 48, 46)), (60, (128, 114, 108)), (120, (196, 184, 170)), (180, (240, 232, 218)), (255, (255, 254, 246))]).convert('RGBA')


@_once
def drape(cloth, metal, size=128, seed=79):
    """heavy cloth in the player's colour with small golden suns; repeats both ways"""
    import rf_paint as P
    Image, Ch, D, F = RT._pil()
    S = 4
    row = Image.new('L', (size, 1))
    row.putdata([int(150 + 34 * math.sin(2 * math.pi * 2 * x / size) + 16 * math.sin(2 * math.pi * 5 * x / size + 1)) for x in range(size)])
    l = RT.grained(row.resize((size, size)), (RT.noise((size, size), 2, seed, 60), .16), (RT.noise((size, size), 32, seed + 1, 60), .25))
    m = Image.new('L', (size * S, size * S), 0)
    d = D.Draw(m)
    for cx, cy in ((.25, .25), (.75, .75)):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                x, y = (cx + ox) * size * S, (cy + oy) * size * S
                r = size * S * .045
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
                for k in range(8):
                    a = math.pi / 4 * k
                    q = r * (2.5 if k % 2 == 0 else 1.9)
                    d.polygon([(x + math.cos(a) * q, y + math.sin(a) * q)] + [(x + math.cos(a + s * .5) * r * 1.15, y + math.sin(a + s * .5) * r * 1.15) for s in (-1, 1)], fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    g = RT.raised(m, 1.0).point(lambda v: min(255, v + 30))
    im = Image.composite(RT.lit(g, metal), RT.lit(l, cloth), m)
    return P.dyed(im.convert('RGB'), m.point(lambda v: int((255 - v) * .94)), l, 1.45)
