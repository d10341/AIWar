"""Hand-made parts for the rebuilt Highborne units (hb_remake.py): blades, shields, cloth and jewellery as smooth lofted
surfaces, and their art - raised metal, enamel, leather, cloth - drawn from plain shapes. Everything is computed, so a
rebuild gives the same bytes."""
import math
import random

import kitbash as KB


# --------------------------------------------------------------------------- curves
def curve(pts, n, closed=False):
    """n + 1 points (n if closed) of a smooth line (centripetal Catmull-Rom) through pts, evenly spread along its length"""
    dim = len(pts[0])
    if closed:
        P = [pts[-1]] + list(pts) + [pts[0], pts[1]]
    else:
        a = tuple(2 * x - y for x, y in zip(pts[0], pts[1]))
        b = tuple(2 * x - y for x, y in zip(pts[-1], pts[-2]))
        P = [a] + list(pts) + [b]
    fine = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        d = lambda a, b: max(1e-4, math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))) ** 0.5)
        t1 = d(p0, p1)
        t2 = t1 + d(p1, p2)
        t3 = t2 + d(p2, p3)
        for j in range(24):
            t = t1 + (t2 - t1) * j / 24.0
            q = []
            for c in range(dim):
                a1 = (t1 - t) / t1 * p0[c] + t / t1 * p1[c]
                a2 = (t2 - t) / (t2 - t1) * p1[c] + (t - t1) / (t2 - t1) * p2[c]
                a3 = (t3 - t) / (t3 - t2) * p2[c] + (t - t2) / (t3 - t2) * p3[c]
                b1 = (t2 - t) / t2 * a1 + t / t2 * a2
                b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
                q.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
            fine.append(tuple(q))
    fine.append(tuple(P[-2]))
    return even(fine, n)[:n if closed else n + 1]


def even(line, n):
    """n + 1 points evenly spread along a polyline"""
    acc = [0.0]
    for a, b in zip(line, line[1:]):
        acc.append(acc[-1] + math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))))
    out, j = [], 0
    for i in range(n + 1):
        t = acc[-1] * i / n
        while j < len(acc) - 2 and acc[j + 1] < t:
            j += 1
        f = (t - acc[j]) / max(1e-9, acc[j + 1] - acc[j])
        out.append(tuple(x + (y - x) * min(1.0, max(0.0, f)) for x, y in zip(line[j], line[j + 1])))
    return out


def bump(x, at, width):
    x = (x - at) / float(width)
    return math.exp(-x * x)


def step(a, b, x):
    x = min(1.0, max(0.0, (x - a) / float(b - a)))
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------- surfaces
def part(P, UV, T, W, crease=40.0):
    """a Geo out of points, uvs and triangles. W: shares of bones, one dict for all or a function of the point; normals are
    smooth except over edges sharper than crease"""
    g = KB.Geo()
    g.P, g.UV, g.T = list(P), list(UV), [tuple(t) for t in T]
    g.W = [dict(W(p) if callable(W) else W) for p in g.P]
    g.N = [(0.0, 0.0, 1.0)] * len(g.P)
    g.lod, g.mat = 0, 0
    return shade(g, crease)


def shade(g, crease=40.0):
    """normals from the surface; a point is doubled where the surface has a hard edge"""
    P = g.P
    key = lambda i: tuple(round(c * 500) for c in P[i])
    T = [t for t in g.T if len({key(i) for i in t}) == 3]
    fn, at = [], {}
    for n, t in enumerate(T):
        a, b, c = (P[i] for i in t)
        v = KB.cross(tuple(y - x for x, y in zip(a, b)), tuple(y - x for x, y in zip(a, c)))
        fn.append((v, KB.unit(v)))
        for i in t:
            at.setdefault(key(i), []).append(n)
    lim = math.cos(math.radians(crease))
    new, out = {}, KB.Geo()
    out.__dict__.update(g.__dict__)
    out.P, out.N, out.UV, out.W, out.T = [], [], [], [], []
    for n, t in enumerate(T):
        r = []
        for i in t:
            u = fn[n][1]
            s = [0.0, 0.0, 0.0]
            for m in at[key(i)]:
                if KB.dot(fn[m][1], u) > lim:
                    for c in range(3):
                        s[c] += fn[m][0][c]
            s = KB.unit(s)
            k = (key(i), tuple(round(c * 40) for c in s), tuple(round(c * 4096) for c in g.UV[i]))
            if k not in new:
                new[k] = len(out.P)
                out.P.append(P[i])
                out.N.append(s)
                out.UV.append(g.UV[i])
                out.W.append(g.W[i])
            r.append(new[k])
        out.T.append(tuple(r))
    return out


def loft(rows, uvs, W, flip=False, crease=40.0):
    """surface over rows of equally many points"""
    n = len(rows[0])
    P = [p for r in rows for p in r]
    UV = [p for r in uvs for p in r]
    T = []
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j, (i + 1) * n + j + 1
            # the shorter diagonal
            q = lambda x, y: sum((k - m) ** 2 for k, m in zip(P[x], P[y]))
            t = [(a, b, d), (a, d, c)] if q(a, d) <= q(b, c) else [(a, b, c), (b, d, c)]
            T += [x[::-1] for x in t] if flip else t
    return part(P, UV, T, W, crease)


def sweep(path, ring, uv, W, up=(0, 0, 1), closed=False, flip=False, crease=40.0, ends=True):
    """a profile moved along a path. ring(f) -> [(side, height), ...] at the fraction f of the path; side is square to
    the path and to up; uv(f, g) -> uv at the fraction g around the profile. up: a direction or a function of f"""
    n = len(path)
    rows, uvs = [], []
    for i, p in enumerate(path):
        a = path[(i - 1) % n] if closed or i else path[0]
        b = path[(i + 1) % n] if closed or i < n - 1 else path[-1]
        d = KB.unit(tuple(y - x for x, y in zip(a, b)))
        f = i / float(n if closed else n - 1)
        u = up(f) if callable(up) else up
        s = KB.unit(KB.cross(d, u))
        h = KB.cross(s, d)
        q = ring(f)
        rows.append([tuple(p[k] + s[k] * x + h[k] * y for k in range(3)) for x, y in q])
        uvs.append([uv(f, j / float(len(q) - 1)) for j in range(len(q))])
    if closed:
        rows.append(rows[0])
        uvs.append([uv(1.0, j / float(len(uvs[0]) - 1)) for j in range(len(uvs[0]))])
    return loft(rows, uvs, W, flip, crease)


def circle(n, a=1.0, b=None, phase=0.0):
    """a closed ring of n sides, first point twice"""
    b = a if b is None else b
    return [(a * math.cos(phase + 2 * math.pi * i / n), b * math.sin(phase + 2 * math.pi * i / n)) for i in range(n + 1)]


def dome(centre, axis, ref, a, b, h, uv, W, n=16, m=4, flip=False):
    """half an ellipsoid (a gem, a boss): radii a along ref, b across, height h along axis; uv(x, y) with x, y in -1..1"""
    X = KB.unit(axis)
    A = KB.unit(tuple(r - KB.dot(ref, X) * x for r, x in zip(ref, X)))
    B = KB.cross(X, A)
    rows, uvs = [], []
    for i in range(m + 1):
        t = math.pi / 2 * i / m
        r, z = math.cos(t), math.sin(t)
        row, ur = [], []
        for j in range(n + 1):
            c, s = math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)
            row.append(tuple(centre[k] + A[k] * a * r * c + B[k] * b * r * s + X[k] * h * z for k in range(3)))
            ur.append(uv(r * c, r * s))
        rows.append(row)
        uvs.append(ur)
    return loft(rows, uvs, W, flip, 60.0)


# --------------------------------------------------------------------------- drawing
def _pil():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    return Image, ImageChops, ImageDraw, ImageFilter


SS = 3          # shapes are drawn this much larger


class Sheet(object):
    """a drawing with its own units: x0..x1, y0..y1 (y upwards) at dpu pixels per unit"""

    def __init__(self, x0, y0, x1, y1, dpu, colour=(0, 0, 0)):
        Image = _pil()[0]
        self.x0, self.y0, self.x1, self.y1, self.dpu = x0, y0, x1, y1, dpu
        self.size = (int(round((x1 - x0) * dpu)), int(round((y1 - y0) * dpu)))
        self.rgb = Image.new('RGB', self.size, colour)
        self.alpha = Image.new('L', self.size, 255)

    def uv(self, x, y):
        return ((x - self.x0) / float(self.x1 - self.x0), (self.y1 - y) / float(self.y1 - self.y0))

    def px(self, x, y, k=1):
        return ((x - self.x0) * self.dpu * k, (self.y1 - y) * self.dpu * k)

    def mask(self, *polys, **kw):
        """L image of polygons given in the sheet's units; hole=[...] are cut out again"""
        Image, _, ImageDraw, _ = _pil()
        im = Image.new('L', (self.size[0] * SS, self.size[1] * SS), 0)
        d = ImageDraw.Draw(im)
        for p in polys:
            d.polygon([self.px(x, y, SS) for x, y in p], fill=255)
        for p in kw.get('hole', ()):
            d.polygon([self.px(x, y, SS) for x, y in p], fill=0)
        return im.resize(self.size, Image.BOX)

    def strokes(self, lines):
        """L image of lines [(points, width or function of 0..1)]"""
        return self.mask(*[band(p, w) for p, w in lines])

    def put(self, mask, img):
        """img (an RGB image or a colour) where mask is"""
        Image = _pil()[0]
        if isinstance(img, tuple):
            img = Image.new('RGB', self.size, img)
        self.rgb.paste(img, (0, 0), mask)

    def shadow(self, mask, blur, strength=0.7, dx=0.0, dy=0.0):
        """darkens the drawing around mask"""
        Image, ImageChops, _, ImageFilter = _pil()
        s = mask.filter(ImageFilter.GaussianBlur(blur * self.dpu))
        if dx or dy:
            s = ImageChops.offset(s, int(dx * self.dpu), int(-dy * self.dpu))
        self.rgb = ImageChops.multiply(self.rgb, Image.merge('RGB', (s.point([int(255 - i * strength) for i in range(256)]),) * 3))

    def metal(self, mask, stops, depth=0.5, gain=1.0, level=150, grain=10, shadow=True, seed=1):
        """raised metal in the shape of mask: rounded edges `depth` units wide, lit from the upper left"""
        if shadow:
            self.shadow(mask, depth * 0.9, 0.75)
        self.solid(mask)
        self.put(mask, relief(mask, depth * self.dpu, stops, gain, level, grain, seed))

    def sheen(self, mask, angle=62, cell=2.2, strength=0.5, seed=1):
        """reflections across polished metal: soft streaks at an angle; cell: their width in the sheet's units"""
        Image, ImageChops, _, _ = _pil()
        w, h = self.size
        r = int(math.hypot(w, h)) + 4
        n = max(4, int(r / (cell * self.dpu)))
        line = Image.frombytes('L', (n, 1), random.Random(seed).randbytes(n)).resize((r, 1), Image.BICUBIC).resize((r, r), Image.BOX)
        line = line.rotate(90 - angle, Image.BICUBIC).crop(((r - w) // 2, (r - h) // 2, (r - w) // 2 + w, (r - h) // 2 + h))
        hi = line.point([int(max(0, i - 128) * 2 * strength) for i in range(256)])
        lo = line.point([int(max(0, 128 - i) * 2 * strength * .7) for i in range(256)])
        self.rgb.paste((255, 255, 255), (0, 0), ImageChops.multiply(hi, mask))
        self.rgb.paste((40, 40, 62), (0, 0), ImageChops.multiply(lo, mask))

    def etch(self, mask, strength=0.55):
        """lines cut into the surface: dark, with a light edge below"""
        Image, ImageChops, _, _ = _pil()
        m = mask.point([int(i * strength) for i in range(256)])
        hi = ImageChops.offset(mask, 1, 1).point([int(i * strength * 0.45) for i in range(256)])
        white = Image.new('RGB', self.size, (190, 180, 235))
        self.rgb.paste(white, (0, 0), hi)
        self.rgb.paste(Image.new('RGB', self.size, (6, 3, 14)), (0, 0), m)

    def solid(self, mask):
        """no team colour where mask is"""
        ImageChops = _pil()[1]
        self.alpha = ImageChops.lighter(self.alpha, mask)

    def clear(self, mask, keep=0.0):
        """team colour where mask is (the drawing stays visible to the share keep)"""
        Image, ImageChops, _, _ = _pil()
        self.alpha = ImageChops.multiply(self.alpha, mask.point([int(255 - i * (1 - keep)) for i in range(256)]))

    def image(self):
        im = self.rgb.convert('RGBA')
        im.putalpha(self.alpha)
        return im


def noise(size, cell, seed=1, spread=40):
    """a cloudy L image around 128; cell: size of the clouds in pixels"""
    Image, _, _, ImageFilter = _pil()
    w, h = max(2, int(size[0] / cell) + 2), max(2, int(size[1] / cell) + 2)
    im = Image.frombytes('L', (w, h), random.Random(seed).randbytes(w * h))
    im = im.resize((int(w * cell), int(h * cell)), Image.BICUBIC).crop((0, 0) + tuple(size))
    return im.point([max(0, min(255, int(128 + (i - 128) * spread / 74.0))) for i in range(256)])


def relief(mask, depth, stops, gain=1.0, level=150, grain=10, seed=1):
    """RGB image: the surface of a raised shape lit from the upper left, coloured by the ramp stops"""
    import texatlas as TA
    Image, ImageChops, _, ImageFilter = _pil()
    lit = None
    for d, k in ((depth, 1.0), (max(0.8, depth * 0.35), 0.55)):
        h = mask.filter(ImageFilter.GaussianBlur(d))
        r = max(1, int(round(d * 0.5)))
        a, b = ImageChops.offset(h, r, r).convert('F'), ImageChops.offset(h, -r, -r).convert('F')
        c, e = ImageChops.offset(h, 0, r).convert('F'), ImageChops.offset(h, 0, -r).convert('F')
        # light from the upper left: the side of the shape that faces it is bright
        v = TA.calc(lambda q: (q['b'] - q['a']) * 0.55 * k + (q['e'] - q['c']) * 0.55 * k, a=a, b=b, c=c, e=e)
        lit = v if lit is None else TA.calc(lambda q: q['x'] + q['y'], x=lit, y=v)
    n = noise(mask.size, max(2.0, depth * 0.9), seed, grain).convert('F')
    n2 = noise(mask.size, max(9.0, depth * 9), seed + 7, grain * 0.7).convert('F')
    lum = TA.calc(lambda q: q['l'] * gain + level + q['n'] - 128.0 + q['m'] - 128.0, l=lit, n=n, m=n2)
    return TA.ramp(TA.to_l(lum), stops)


def band(pts, width):
    """polygon of a line with a width (number or function of 0..1) in the same units"""
    n = len(pts)
    L, R = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dy) or 1.0
        w = (width(i / float(n - 1)) if callable(width) else width) / 2.0
        L.append((p[0] - dy / k * w, p[1] + dx / k * w))
        R.append((p[0] + dy / k * w, p[1] - dx / k * w))
    return L + R[::-1]


def taper(w, a=0.0, b=0.0):
    """width function: w in the middle, down to a and b at the ends"""
    return lambda f: (a + (w - a) * math.sin(math.pi / 2 * min(1.0, f * 2)) if f < .5 else b + (w - b) * math.sin(math.pi / 2 * min(1.0, (1 - f) * 2)))


def spiral(cx, cy, r0, r1, a0, a1, n=40):
    """points of a spiral around (cx, cy): radius r0..r1, angles a0..a1 in degrees"""
    return [(cx + (r0 + (r1 - r0) * i / n) * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + (r0 + (r1 - r0) * i / n) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def moon(cx, cy, r, open_deg, thick, turn=90.0, n=48):
    """polygon of a crescent: outer radius r, the horns end open_deg apart around the direction `turn`"""
    a0, a1 = turn + open_deg / 2.0, turn + 360 - open_deg / 2.0
    out, inn = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        w = thick * math.sin(math.pi * i / n) ** 0.8
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        inn.append((cx + (r - w) * math.cos(a), cy + (r - w) * math.sin(a)))
    return out + inn[::-1]
