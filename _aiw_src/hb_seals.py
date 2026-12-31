"""The seals of the four Highborne heroes: what their spells draw on the ground and into the air (2026-12-31, the user's wish:
"hieu ung dep hon"; the design was approved on 2026-12-30).

    quarter('jarod' | 'vashj' | 'dath' | 'illidan') -> a picture of 256 x 256, light on black

Every seal is fourfold: the file holds a quarter of it, four turned copies make the circle (hb_lux.Lux.seal), as fine as a picture of
512 x 512 for a quarter of its bytes. They are additive: black is clear.
  jarod     the Watch of the night: the moon that grows and wanes, crescents back to back, owl feathers, a ring of signs. Silver, night blue
  vashj     the Queen's favour: a hem of scallops and pearls, the eyes of a peacock, a rose, small mirrors. Gold, rose violet
  dath      the Sunstriders: a hem of tesserae, eight phoenixes wing to wing, a sun with straight and waving rays. Gold, crimson
  illidan   the Well: squares that turn into each other (ley lines, knots where they cross), a maelstrom, a ring of signs. Violet, blue"""
import math
import random

SIDE, MID = 2048, 1024.0                                        # drawn that big, then made 512 wide
_done = {}


def _place(r, a):
    """a point of the drawing: r of the radius away from the middle, at the angle a"""
    return MID + r * MID * math.cos(math.radians(a)), MID - r * MID * math.sin(math.radians(a))


class Layer(object):
    """a drawing in one colour; all points are (share of the radius, angle)"""

    def __init__(self):
        from PIL import Image, ImageDraw
        self.im = Image.new('L', (SIDE, SIDE), 0)
        self.d = ImageDraw.Draw(self.im)

    def _round(self, x, y, s, v):
        self.d.ellipse([x - s, y - s, x + s, y + s], fill=v)

    def ring(self, r, w, v=255):
        self.d.ellipse([MID - r * MID, MID - r * MID, MID + r * MID, MID + r * MID], outline=v, width=w)

    def disc(self, r, v):
        self._round(MID, MID, r * MID, v)

    def dot(self, r, a, s, v=255):
        x, y = _place(r, a)
        self._round(x, y, s, v)

    def line(self, pts, w, v=255):
        q = [_place(*p) for p in pts]
        self.d.line(q, fill=v, width=w, joint='curve')
        for x, y in (q[0], q[-1]):
            self._round(x, y, w / 2.0, v)

    def poly(self, pts, fill=None, line=None, w=8):
        q = [_place(*p) for p in pts]
        if fill is not None:
            self.d.polygon(q, fill=fill)
        if line:
            self.d.line(q + [q[0], q[1]], fill=line, width=w, joint='curve')

    def stroke(self, pts, wide, v=255):
        """a line that swells: wide(share of the way)"""
        n = 48
        pts = [_place(*p) for p in pts]
        q = [_spline(pts, i / float(n)) for i in range(n + 1)]
        for i, (x, y) in enumerate(q):
            self._round(x, y, max(.6, wide(i / float(n))), v)
        for i in range(n):
            self.d.line([q[i], q[i + 1]], fill=v, width=max(1, int(2 * wide((i + .5) / n))))


def _spline(p, f):
    m = len(p) - 1
    t = f * m
    j = min(m - 1, int(t))
    t -= j
    g = lambda i: p[max(0, min(m, i))]
    return tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(g(j - 1), g(j), g(j + 1), g(j + 2)))


def _own(r, a, pts, k=1.0):
    """a shape in a frame of its own (x outwards, y to the left) at the place (r, a)"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    out = []
    for x, y in pts:
        X, Y = (r + x * k) * c - y * k * s, (r + x * k) * s + y * k * c
        out.append((math.hypot(X, Y), math.degrees(math.atan2(Y, X))))
    return out


def _curve(pts, n=40, closed=False):
    if not closed:
        return [_spline(pts, i / float(n)) for i in range(n + 1)]
    pts = [pts[-1]] + list(pts) + [pts[0], pts[1]]
    m = len(pts) - 1
    return [_spline(pts, (1 + (m - 2) * i / float(n)) / m) for i in range(n)]


def _circle(r, n, dx=0.0, squash=1.0):
    return [(dx + r * math.cos(2 * math.pi * t / n), r * squash * math.sin(2 * math.pi * t / n)) for t in range(n)]


def _crescent(R, r, d, n=26):
    """a moon that opens to +x"""
    a = math.acos(max(-1, min(1, (R * R + d * d - r * r) / (2 * R * d))))
    out = [(R * math.cos(t), R * math.sin(t)) for t in (a + (2 * math.pi - 2 * a) * i / n for i in range(n + 1))]
    b = math.atan2(R * math.sin(a), R * math.cos(a) - d)
    return out + [(d + r * math.cos(t), r * math.sin(t)) for t in (-b - (2 * math.pi - 2 * b) * i / n for i in range(1, n))]


def _signs(layer, r0, r1, n, seed, w=9):
    """our own signs around a ring, the same in every quarter"""
    rnd = random.Random(seed)
    signs = []
    for _ in range(n // 4):
        arms = [(f, rnd.choice((-1, 1)), rnd.choice((-.25, 0, .3)), rnd.choice((.8, 1.2))) for f in rnd.sample((.12, .38, .64, .88), rnd.choice((2, 3)))]
        signs.append((arms, rnd.random() < .5))
    h = r1 - r0
    for i in range(n):
        a = 360.0 / n * (i + .5)
        arms, dot = signs[i % (n // 4)]
        layer.line([(r0 + .08 * h, a), (r1 - .08 * h, a)], w)
        for f, s, d, k in arms:
            layer.line([(r0 + h * f, a), (r0 + h * min(.95, max(.05, f + d)), a + s * k * 90.0 / n * .75)], w - 1)
        if dot:
            layer.dot(r0 + h * .5, a + 180.0 / n, w * .8)


def _light(layers, glow=9, far=30):
    """layers [(layer, colour, light of its core, strength of its glow)] -> the picture on black"""
    from PIL import Image, ImageChops, ImageFilter
    n = 512
    out = Image.new('RGB', (n, n))
    for L, col, core, k in layers:
        im = L.im.resize((n, n), Image.LANCZOS)
        g1, g2 = im.filter(ImageFilter.GaussianBlur(glow / 4.0)), im.filter(ImageFilter.GaussianBlur(far / 4.0))
        px = []
        for v, a, b in zip(im.getdata(), g1.getdata(), g2.getdata()):
            v /= 255.0
            h = min(1.0, k * (.55 * a + .75 * b) / 255.0)
            px.append(tuple(int(min(255, c * h + (c + (255 - c) * core) * v)) for c in col))
        q = Image.new('RGB', (n, n))
        q.putdata(px)
        out = ImageChops.add(out, q)
    fade = Image.new('L', (n, n), 0)                            # nothing at the edge
    m = (n - 1) / 2.0
    fade.putdata([int(255 * max(0.0, min(1.0, (m - .5 - math.hypot(x - m, y - m)) / 7.0))) for y in range(n) for x in range(n)])
    return Image.composite(out, Image.new('RGB', (n, n)), fade)


# --------------------------------------------------------------------------- the four
def jarod():
    A, B, D = Layer(), Layer(), Layer()                         # silver lines, blue fill, white light
    for r, w in ((.955, 12), (.925, 5), (.785, 6), (.760, 13), (.622, 9), (.575, 9), (.550, 4), (.105, 10), (.080, 4)):
        A.ring(r, w)
    _signs(A, .795, .915, 32, 5, 9)
    for i in range(8):                                          # the moon grows and wanes round the ring
        a = 45 * i
        for layer, small, v in ((B, _circle(.05, 20), 120), (D, _circle(.040, 20), 230)):
            layer.poly(_own(.690, a, _crescent(.048, .042, .024) if i % 2 else small), v + (30 if i % 2 and layer is B else 5 if i % 2 else 0))
        A.line([(.690, a + 7), (.690, a + 22.5), (.690, a + 38)], 5, 190)
        A.dot(.690, a + 22.5, 11)
    spark = [(.030, 0), (.007, .007), (0, .030), (-.007, .007), (-.030, 0), (-.007, -.007), (0, -.030), (.007, -.007)]
    for i in range(4):
        a = 90 * i                                              # four crescents, back to back
        q = _own(.345, a, _crescent(.165, .135, .085))
        B.poly(q, 120)
        A.poly(q, None, 255, 9)
        D.poly(_own(.420, a, spark), 255)
        A.line([(.115, a), (.172, a)], 7)
        A.stroke(_own(.345, a, [(.012, .122), (-.080, .092), (-.112, 0), (-.080, -.092), (.012, -.122)]), lambda f: 4.2 * math.sin(math.pi * f) + .8, 150)
        a += 45                                                 # an owl's feather between them
        q = _own(0, a, _curve([(.17, 0), (.24, .040), (.38, .050), (.50, .022), (.535, 0), (.50, -.022), (.38, -.050), (.24, -.040)], 60, True))
        B.poly(q, 60)
        A.poly(q, None, 220, 6)
        A.line(_own(0, a, [(.10, 0), (.52, 0)]), 6)
        for j in range(6):
            x = .22 + .045 * j
            w = .040 * math.sin(math.pi * min(1, (x - .15) / .40)) ** .7
            for m in (-1, 1):
                A.line(_own(0, a, [(x, 0), (x + .035, m * w)]), 4, 170)
    D.disc(.060, 255)
    return _light([(B, (40, 96, 235), .0, 1.0), (A, (128, 180, 255), .62, .85), (D, (200, 226, 255), .8, 1.0)])


def vashj():
    G, V, D = Layer(), Layer(), Layer()                         # gold lines, rose fill, pearls
    for r, w in ((.957, 11), (.93, 4), (.567, 9), (.545, 4), (.055, 6)):
        G.ring(r, w)
    for i in range(16):                                         # a hem of scallops with pearls
        a = 22.5 * i
        G.line(_curve([(.925, a - 11.25), (.865, a - 7.5), (.838, a), (.865, a + 7.5), (.925, a + 11.25)], 24), 7)
        D.dot(.892, a, 15, 240)
        G.dot(.905, a + 11.25, 9)
    eye = _curve([(0, 0), (-.04, .078), (-.135, .094), (-.230, .040), (-.27, 0), (-.230, -.040), (-.135, -.094), (-.04, -.078)], 64, True)
    iris = _curve([(-.04, 0), (-.075, .050), (-.135, .058), (-.185, .024), (-.205, 0), (-.185, -.024), (-.135, -.058), (-.075, -.050)], 48, True)
    for i in range(8):                                          # the eyes of the peacock
        a, R, k = 45 * i, .800 if i % 2 == 0 else .775, 1.0 if i % 2 == 0 else .84
        for pts, fill, line, w in ((eye, 92, 255, 8), (iris, 170, 230, 5)):
            q = _own(R, a, pts, k)
            V.poly(q, fill)
            G.poly(q, None, line, w)
        D.poly(_own(R, a, _circle(.031, 19, -.120), k), 255)
        for s in (-1, 1):
            G.stroke(_own(R, a, [(-.27, 0), (-.29, s * .055), (-.22, s * .125), (-.11, s * .142), (-.06, s * .118), (-.085, s * .098)], k), lambda f: 5.0 - 2.4 * f, 220)
    petal = _curve([(.10, 0), (.20, .085), (.36, .120), (.47, .060), (.515, 0), (.47, -.060), (.36, -.120), (.20, -.085)], 60, True)
    heart = _curve([(.03, 0), (.08, .050), (.150, .040), (.185, 0), (.150, -.040), (.08, -.050)], 40, True)
    for i in range(8):                                          # the rose in the middle: petals, small mirrors between them
        a = 45 * i + 22.5
        q = _own(0, a, petal)
        V.poly(q, 76)
        G.poly(q, None, 240, 7)
        G.stroke(_own(0, a, [(.13, 0), (.30, .012), (.46, 0)]), lambda f: 4.5 * math.sin(math.pi * f) + 1, 190)
        for s in (-1, 1):
            G.stroke(_own(0, a, [(.16, s * .02), (.28, s * .062), (.39, s * .060), (.44, s * .028)]), lambda f: 3.4 * math.sin(math.pi * f) + .8, 170)
        a = 45 * i
        q = _own(.405, a, _circle(.066, 24, 0.0, .036 / .066))
        V.poly(q, 200)
        G.poly(q, None, 255, 7)
        D.dot(.505, a, 11)
    for i in range(8):
        q = _own(0, 45 * i, heart)
        V.poly(q, 130)
        G.poly(q, None, 255, 6)
    D.disc(.040, 255)
    return _light([(V, (205, 60, 235), .10, .9), (G, (255, 190, 92), .45, .75), (D, (255, 226, 250), .8, .9)])


def _phoenix(G, R, D, r, a):
    """a phoenix of the mosaic, its head outwards"""
    for m in (-1, 1):
        for j in range(3):                                      # plumes of the tail
            if j == 0 and m < 0:
                continue
            p = [(-.030, m * .004), (-.060, m * .002), (-.100, 0)] if j == 0 else [(-.030, m * .010), (-.064, m * .030), (-.090, m * (.040 + .030 * j)),
                                                                                    (-.086 + .010 * j, m * (.062 + .050 * j))]
            R.stroke(_own(r, a, p), lambda f: 7.5 * (.55 + .45 * f), 235)
            G.stroke(_own(r, a, p), lambda f: 2.2, 230)
            q = _own(r, a, [p[-1]])[0]
            R.dot(q[0], q[1], 15, 255)
            G.dot(q[0], q[1], 9, 255)
            D.dot(q[0], q[1], 4)
        for j, (deg, L) in enumerate(((46, .126), (66, .172), (85, .222), (104, .202), (124, .150))):      # feathers of the wing, down to the body
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            o, pts = (.012 - .013 * j, .020 + .004 * j), []
            for f, d in ((.10, .030), (.45, .100), (.78, .085), (1.0, 0), (.80, -.045), (.45, -.040), (.10, -.030)):
                bend = d * .92 + .20 * f * f
                pts.append((o[0] + L * (f * c + bend * s), m * (o[1] + L * (f * s - bend * c))))
            q = _own(r, a, _curve(pts, 40, True))
            R.poly(q, 215 - 14 * j)
            G.poly(q, None, 185, 4)
        G.stroke(_own(r, a, [(-.004, m * .012), (.034, m * .060), (.050, m * .110)]), lambda f: 7.0 * (1 - f) + 1.5, 255)
    body = _own(r, a, _curve([(.040, 0), (.026, .020), (-.004, .027), (-.040, .012), (-.052, 0), (-.040, -.012), (-.004, -.027), (.026, -.020)], 40, True))
    R.poly(body, 255)
    G.poly(body, 215, 255, 5)
    for q in ((.112, .0), (.106, .022), (.106, -.022)):
        G.stroke(_own(r, a, [(.062, q[1] * .3), q]), lambda f: 3.4 * (1 - f) + 1.2, 255)
    head = _own(r, a, _curve([(.090, 0), (.072, .014), (.052, .015), (.036, .008), (.036, -.008), (.052, -.015), (.072, -.014)], 30, True))
    R.poly(head, 255)
    G.poly(head, 255)
    D.dot(r + .060, a, 7)


def dath():
    G, R, D = Layer(), Layer(), Layer()                         # gold, crimson fire, white gold
    for r, w in ((.957, 12), (.842, 8), (.815, 5), (.560, 10), (.535, 4)):
        G.ring(r, w)
    w = 360.0 / 64
    for i in range(64):                                         # tesserae
        a = w * i
        if i % 2:
            q = [(.850, a + .5), (.945, a + w / 2), (.850, a + w - .5)]
            R.poly(q, 170)
            G.poly(q, None, 210, 4)
        else:
            G.poly([(.945, a + .5), (.858, a + w / 2), (.945, a + w - .5)], 120)
            D.dot(.918, a + w / 2, 6, 220)
    for i in range(8):                                          # wing to wing
        _phoenix(G, R, D, .682, 45 * i)
    wave = _curve([(.235, .034), (.31, .040), (.37, .010), (.43, .022), (.495, 0), (.44, -.002), (.385, -.022), (.33, .000), (.235, -.034)], 60, True)
    for i in range(16):                                         # the sun: straight and waving rays
        a = 22.5 * i
        if i % 2 == 0:
            q = [(.235, a - 7.6), (.520, a), (.235, a + 7.6)]
            G.poly(q, 105)
            G.poly(q, None, 255, 7)
            G.line([(.25, a), (.500, a)], 5, 210)
        else:
            R.poly(_own(0, a, wave), 235)
            G.poly(_own(0, a, wave), None, 240, 6)
        G.dot(.166, a + 11.25, 9)
    R.disc(.225, 120)
    for r, w in ((.225, 11), (.190, 5), (.140, 7)):
        G.ring(r, w)
    D.disc(.105, 255)
    return _light([(R, (225, 52, 14), .05, .95), (G, (255, 176, 48), .55, .8), (D, (255, 236, 170), .85, 1.1)])


def illidan():
    V, B, D = Layer(), Layer(), Layer()                         # violet lines, ley blue, white
    for r, w in ((.957, 10), (.930, 4), (.815, 5), (.795, 10), (.555, 9), (.532, 4), (.095, 9)):
        V.ring(r, w)
    _signs(V, .822, .922, 40, 23, 9)
    for i in range(4):                                          # squares that turn into each other: ley lines, knots where they cross
        for j in range(3):
            b = 90 * i + 30 * j
            V.line([(.785, b), (.785, b + 90)], 8 if j == 0 else 6, 255 if j == 0 else 190)
    for i in range(12):
        D.dot(.785, 30 * i, 15 if i % 3 == 0 else 10)
        B.dot(.785, 30 * i, 40 if i % 3 == 0 else 24, 200)
    for i in range(8):                                          # the maelstrom
        a, w = 45 * i, 17 if i % 2 == 0 else 9
        B.stroke([(.10, a), (.20, a + 34), (.31, a + 62), (.42, a + 84), (.52, a + 100)], lambda f: w * math.sin(math.pi * min(1, .08 + .9 * f)) ** .8 + 1, 235)
        V.stroke([(.12, a + 22), (.22, a + 54), (.33, a + 81), (.44, a + 102), (.525, a + 116)], lambda f: 5.5 * math.sin(math.pi * f) + 1.2, 220)
    knot = _curve([(0, .070), (.022, .034), (.030, 0), (.022, -.034), (0, -.070), (-.022, -.034), (-.030, 0), (-.022, .034)], 50, True)
    for i in range(4):
        q = _own(.675, 90 * i + 45, knot)
        B.poly(q, 160)
        V.poly(q, None, 255, 7)
        D.dot(.675, 90 * i + 45, 17)
    D.disc(.070, 255)
    return _light([(B, (48, 110, 255), .15, 1.1), (V, (176, 70, 255), .50, .95), (D, (232, 210, 255), .85, 1.1)])


MAKERS = {'jarod': jarod, 'vashj': vashj, 'dath': dath, 'illidan': illidan}


def whole(name):
    """the whole seal, 512 x 512 (for icons and checks)"""
    if name not in _done:
        _done[name] = MAKERS[name]()
    return _done[name]


def quarter(name):
    """its quarter up and to the right of the middle"""
    return whole(name).crop((256, 0, 512, 256)).convert('RGBA')
