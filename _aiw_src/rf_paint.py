"""Bodies and walls painted from nothing but their form, for models of the Reforged map (rf_map) whose pictures only the
Reforged game has. Where rf_kit.bake() lays one ramp of colours over a mesh, here every spot of the picture asks a `look`
what it is made of: skin, cloth, plate with a rim of another metal, hair ...

  figure([(geo, look), ...], size) -> (picture, through)      in the layout of the meshes
  look(t) -> (colour, light, share of the player's colour)    t: Spot, what is known of the place

The rim of a plate is found by itself: open edges and sharp creases of the mesh, and from there the way over its surface.

  pieces(geo)             the connected pieces of a mesh, the largest first: [Geo]
  plate / cloth / skin / hair / leather / mail / glow / stone: looks to choose from; zones(f, {name: look}) mixes them"""
import heapq
import math

import kitbash as KB
import rf_kit as K
import texatlas as TA

IVORY = [(0, (44, 36, 34)), (60, (112, 98, 92)), (120, (182, 170, 160)), (180, (226, 218, 208)), (255, (255, 253, 246))]
TEAL = [(0, (2, 18, 26)), (70, (6, 58, 70)), (128, (14, 104, 116)), (185, (54, 160, 166)), (255, (190, 246, 240))]
NAVY = [(0, (8, 10, 26)), (70, (24, 32, 66)), (128, (46, 60, 108)), (185, (88, 108, 158)), (255, (186, 204, 236))]
SKIN = [(0, (58, 22, 18)), (60, (132, 70, 54)), (120, (206, 144, 116)), (180, (240, 194, 164)), (255, (255, 238, 218))]
BLOND = [(0, (52, 30, 10)), (60, (116, 78, 28)), (120, (190, 146, 66)), (185, (238, 208, 128)), (255, (255, 250, 214))]
SILVERHAIR = [(0, (44, 44, 56)), (70, (104, 106, 122)), (128, (164, 168, 182)), (185, (214, 218, 228)), (255, (255, 255, 255))]
AZURE = [(0, (6, 16, 60)), (70, (16, 62, 150)), (128, (40, 130, 220)), (185, (120, 206, 250)), (255, (236, 252, 255))]
FIRE = [(0, (60, 8, 0)), (70, (170, 40, 4)), (128, (240, 110, 14)), (185, (255, 190, 60)), (255, (255, 250, 200))]
CRIMSON = [(0, (28, 4, 8)), (70, (88, 12, 20)), (128, (146, 26, 32)), (185, (196, 64, 58)), (255, (250, 178, 160))]
RAMPS = {}


def shade(ramp, l):
    """the colour of a ramp at a light of 0..1"""
    k = id(ramp)
    if k not in RAMPS or RAMPS[k][0] is not ramp:
        t, j = [], 0
        for i in range(256):
            while j + 1 < len(ramp) - 1 and i > ramp[j + 1][0]:
                j += 1
            (a, p), (b, q) = ramp[j], ramp[j + 1]
            f = max(0.0, min(1.0, (i - a) / float(b - a)))
            t.append(tuple(x + (y - x) * f for x, y in zip(p, q)))
        RAMPS[k] = (ramp, t)
    return RAMPS[k][1][0 if l <= 0 else 255 if l >= 1 else int(l * 255)]


def blend(a, b, f):
    return a if f <= 0 else b if f >= 1 else (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f)


class Spot(object):
    """a place on a mesh: p point, n normal, u, v place in the first picture (0..1), e edge -1..1, w wide form, h hollow 0..1,
    rim how far the next edge of the piece is (units, FAR if none is near), l the light its form gives it, 0..1"""
    __slots__ = ('p', 'n', 'u', 'v', 'e', 'w', 'h', 'rim', 'l', 'noise')


FAR = 99.0


def pieces(g, near=50.0):
    """[Geo] of the connected pieces of a mesh, the largest first; they share the point list, .at: box ((x0, x1), ...)"""
    key, par = {}, []

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    ids = []
    for p in g.P:
        k = tuple(round(c * near) for c in p)
        if k not in key:
            key[k] = len(par)
            par.append(len(par))
        ids.append(key[k])
    for a, b, c in g.T:
        x, y, z = find(ids[a]), find(ids[b]), find(ids[c])
        par[y] = x
        par[find(z)] = x
    got = {}
    for t in g.T:
        got.setdefault(find(ids[t[0]]), []).append(t)
    out = []
    for T in sorted(got.values(), key=lambda t: -len(t)):
        q = part_of(g, T)
        q.at = [(min(p[k] for p in q.P), max(p[k] for p in q.P)) for k in range(3)]
        out.append(q)
    return out


def part_of(g, T):
    """a mesh of its own from some triangles of g"""
    new, q = {}, KB.Geo()
    q.P, q.N, q.UV, q.W, q.T = [], [], [], [], []
    for t in T:
        for i in t:
            if i not in new:
                new[i] = len(q.P)
                q.P.append(g.P[i])
                q.N.append(g.N[i])
                q.UV.append(g.UV[i])
                q.W.append(g.W[i])
        q.T.append(tuple(new[i] for i in t))
    for a in ('lod', 'mat', 'geoa'):
        if hasattr(g, a):
            setattr(q, a, getattr(g, a))
    return q


def rims(g, crease=52.0, far=6.0):
    """per point: how far it is over the surface to the next open edge or sharp crease of its piece"""
    at, ids, P = {}, [], []
    for p in g.P:
        k = tuple(round(c * 40) for c in p)
        if k not in at:
            at[k] = len(P)
            P.append(p)
        ids.append(at[k])
    faces, sides = [], {}
    for t in g.T:
        a, b, c = (ids[i] for i in t)
        if len({a, b, c}) < 3:
            continue
        n = KB.unit(KB.cross([P[b][k] - P[a][k] for k in range(3)], [P[c][k] - P[a][k] for k in range(3)]))
        faces.append(n)
        for x, y in ((a, b), (b, c), (c, a)):
            sides.setdefault((min(x, y), max(x, y)), []).append(len(faces) - 1)
    lim, start, near = math.cos(math.radians(crease)), set(), {}
    for (x, y), f in sides.items():
        d = math.dist(P[x], P[y])
        near.setdefault(x, []).append((y, d))
        near.setdefault(y, []).append((x, d))
        if len(f) == 1 or len(f) == 2 and KB.dot(faces[f[0]], faces[f[1]]) < lim:
            start.update((x, y))
    dist = {i: 0.0 for i in start}
    heap = [(0.0, i) for i in start]
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist.get(i, 1e9) or d > far:
            continue
        for j, l in near.get(i, ()):
            if d + l < dist.get(j, 1e9):
                dist[j] = d + l
                heapq.heappush(heap, (d + l, j))
    return [min(FAR, dist.get(i, FAR)) for i in ids]


def figure(parts, size=512, far=.10, seed=1, form=1.0, grain=.07, level=.52, tile=None, crease=52.0, own=True):
    """the picture of meshes painted by their looks: [(geo, look)], in the layout the meshes have (own: rims by piece)"""
    import vd_clay as C
    Image, _, _ = K._pil()
    W, H = size if isinstance(size, tuple) else (size, size)
    geos = [g for g, _ in parts]
    marks = K.relief_of(geos, far)
    if not tile:
        tile = max(1e-3, max(max(p[k] for g in geos for p in g.P) - min(p[k] for g in geos for p in g.P) for k in range(3)) / 26.0)
    seen, col, his, lum = bytearray(W * H), [None] * (W * H), {}, bytearray(W * H)
    s = Spot()
    for (g, look), M_ in zip(parts, marks):
        R = rims(g, crease)
        for t in g.T:
            uv = [g.UV[i] for i in t]
            fu, fv = math.floor(min(u for u, _ in uv) + 1e-6), math.floor(min(v for _, v in uv) + 1e-6)
            (ax, ay), (bx, by), (cx, cy) = [((u - fu) * W, (v - fv) * H) for u, v in uv]
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-7:
                continue
            q, p, n, rm = [M_[i] for i in t], [g.P[i] for i in t], [g.N[i] for i in t], [R[i] for i in t]
            x0, x1 = int(min(ax, bx, cx)) - 1, int(max(ax, bx, cx)) + 2
            for y in range(int(min(ay, by, cy)) - 1, int(max(ay, by, cy)) + 2):
                for x in range(x0, x1):
                    a = ((by - cy) * (x + .5 - cx) + (cx - bx) * (y + .5 - cy)) / den
                    b = ((cy - ay) * (x + .5 - cx) + (ax - cx) * (y + .5 - cy)) / den
                    c = 1.0 - a - b
                    if a < -.03 or b < -.03 or c < -.03:
                        continue
                    i = (y % H) * W + x % W
                    if seen[i] and (a < 0 or b < 0 or c < 0):
                        continue
                    s.p = [p[0][k] * a + p[1][k] * b + p[2][k] * c for k in range(3)]
                    s.n = [n[0][k] * a + n[1][k] * b + n[2][k] * c for k in range(3)]
                    s.u, s.v = (x + .5) / W % 1.0, (y + .5) / H % 1.0
                    s.e, s.w, s.h, up = [q[0][k] * a + q[1][k] * b + q[2][k] * c for k in range(4)]
                    s.rim = rm[0] * a + rm[1] * b + rm[2] * c
                    z = [v / tile for v in s.p]
                    s.noise = C.noise(z[0] + seed, z[1], z[2]) * .6 + C.noise(z[0] * 3.1, z[1] * 3.1 + seed, z[2] * 3.1) * .4 - .5
                    s.l = level + form * (.20 * s.e + .13 * s.w - .34 * s.h + .09 * up) + grain * 2 * s.noise
                    c_, l, m = look(s)
                    seen[i], col[i], lum[i] = 1, c_, max(0, min(255, int(l * 255)))
                    if m > 0:
                        his[i] = min(1.0, m)
                    elif i in his:
                        del his[i]
    im = Image.new('RGB', (W, H))
    im.putdata([(0, 0, 0) if c is None else (max(0, min(255, int(c[0]))), max(0, min(255, int(c[1]))), max(0, min(255, int(c[2])))) for c in col])
    mask = Image.frombytes('L', (W, H), bytes(255 if v else 0 for v in seen))
    im = im.convert('RGBA')
    if any(seen):
        im = TA.bleed(im, mask)
    if not his:
        return im, False
    share = Image.new('L', (W, H))
    share.putdata([int(255 * his.get(i, 0.0)) for i in range(W * H)])
    return dyed(im, share, Image.frombytes('L', (W, H), bytes(lum))), True


def dyed(im, share, light, gain=1.5):
    """shown = colour * (1 - share) + share * light * player, as a picture whose alpha lets the player's colour through"""
    Image = K._pil()[0]
    px, sh, li = im.convert('RGB').tobytes(), share.tobytes(), light.tobytes()
    back = bytearray(4 * len(sh))
    for i, m in enumerate(sh):
        if not m:
            back[4 * i:4 * i + 4] = px[3 * i:3 * i + 3] + b'\xff'
            continue
        m /= 255.0
        a = 1.0 - m * min(1.0, li[i] / 255.0 * gain)
        q = (1.0 - m) / max(a, .004)
        back[4 * i:4 * i + 4] = bytes((min(255, int(px[3 * i] * q)), min(255, int(px[3 * i + 1] * q)), min(255, int(px[3 * i + 2] * q)), max(1, int(a * 255))))
    return Image.frombytes('RGBA', im.size, bytes(back))


# --------------------------------------------------------------------------- looks
def plate(ramp=K.STEEL, rim=K.GOLD, wide=.9, gloss=1.0, line=True, team=0.0, below=None):
    """polished metal, its edges set in another one; a fine line runs along inside of the rim; team: enamel in the player's colour"""
    def look(s):
        l = .5 + (s.l - .5) * (1.15 + .35 * gloss) + .10 * gloss * max(0.0, s.n[2])
        if rim and s.rim < wide:
            l += .10 - .22 * abs(s.rim / wide - .45)
            return shade(rim, l), l, 0.0
        if line and rim and s.rim < wide + .38:
            l -= .20
        c = shade(ramp, l)
        return c, l, team
    return look


def cloth(ramp=NAVY, team=.92, hem=None, wide=.9, fold=.10):
    """cloth, in the player's colour as far as `team` says, with a hem"""
    def look(s):
        l = s.l + fold * math.sin(s.p[2] * .9 + s.p[1] * .35 + 3.0 * s.noise)
        if hem and s.rim < wide:
            l += .08
            return shade(hem, l), l, 0.0
        if hem and s.rim < wide + .35:
            l -= .16
        return shade(ramp, l), l, team
    return look


def skin(ramp=SKIN, eye=None, brow=None, lips=(150, 62, 56)):
    """a face or a hand; eye: (x, y, z) of the left one, from which brows and lips are found"""
    def look(s):
        l = .60 + (s.l - .52) * .72
        c = shade(ramp, l)
        if eye:
            x, y, z = s.p[0] - eye[0], abs(s.p[1]) - eye[1], s.p[2] - eye[2]
            if x > -2.6:
                f = max(0.0, 1.0 - math.hypot(y / 1.7, (z - 1.25 - .22 * y) / .42))
                if brow:
                    c = blend(c, brow, min(1.0, f * 2.2))
                f = max(0.0, 1.0 - math.hypot(y / 1.6, z / .95))
                c = blend(c, shade(ramp, l - .26), min(1.0, f * 1.3))                         # the socket
                f = max(0.0, 1.0 - math.hypot(s.p[1] / 1.55, (z + 3.75) / .62))
                c = blend(c, lips, min(.75, f * 1.6))
        return c, l, 0.0
    return look


def hair(ramp=BLOND, fine=70.0, along=0):
    """strands: along 0 they run up and down the picture (u changes from one to the next), 1 across"""
    import vd_clay as C

    def look(s):
        a, b = (s.u, s.v) if not along else (s.v, s.u)
        l = s.l + .30 * (C.noise(a * fine, b * 3.0, .5) - .5) + .16 * (C.noise(a * fine * 2.7, b * 6.0, 4.5) - .5)
        return shade(ramp, l), l, 0.0
    return look


def leather(ramp=K.LEATHER, rim=None, wide=.5, seam=True):
    def look(s):
        l = s.l - .02
        if rim and s.rim < wide:
            return shade(rim, l + .08), l, 0.0
        if seam and wide < s.rim < wide + .30:
            l -= .13
        return shade(ramp, l), l, 0.0
    return look


def mail(ramp=K.STEEL, size=1.5, dark=.30, tint=None):
    """rings or small scales, laid over each other"""
    def look(s):
        a = math.atan2(s.p[1], s.p[0] + .001) * 9.0 / size * 2.2
        r = s.p[2] / size * 2.0
        k = int(math.floor(r))
        q = (a + (k % 2) * .5) % 1.0 - .5
        l = s.l - .14 + .26 * (1.0 - abs(q) * 2) * (r - k) - dark * .5 * (1.0 if r - k < .18 else 0.0)
        c = shade(ramp, l)
        return (blend(c, tint, .35) if tint else c), l, 0.0
    return look


def glow(ramp=AZURE, low=.62):
    """a jewel, an eye, a crystal: light from within"""
    def look(s):
        l = low + .34 * (.5 + .5 * s.e) + .20 * s.noise - .15 * s.h
        return shade(ramp, l), l, 0.0
    return look


def plain(ramp, add=0.0, contrast=1.0, team=0.0):
    def look(s):
        l = .5 + (s.l - .5) * contrast + add
        return shade(ramp, l), l, team
    return look


def feather(ramp=IVORY, tip=None, fine=26.0):
    """feathers: the barbs across, the tip darker or in another colour"""
    def look(s):
        l = s.l + .10 * math.sin(s.v * fine * 6.3) + .10 * math.sin(s.u * fine * 6.3)
        c = shade(ramp, l)
        if tip and s.rim < 2.2:
            c = blend(c, shade(tip, l), .75 * (1 - s.rim / 2.2))
        return c, l, 0.0
    return look


def zones(where, looks):
    """where(point, normal) -> the name of a look (or (name, name, share) between two)"""
    def look(s):
        w = where(s.p, s.n)
        if isinstance(w, tuple):
            a, b = looks[w[0]](s), looks[w[1]](s)
            return blend(a[0], b[0], w[2]), a[1] + (b[1] - a[1]) * w[2], a[2] + (b[2] - a[2]) * w[2]
        return looks[w](s)
    return look


def hue(lo, hi, sat=60, val=30, boxes=None, soft=14):
    """his= of rf_kit.paint: the player's colour goes where the picture has a hue between lo and hi (degrees); sat, val: at
    least so strong; boxes: only there ((u0, u1, v0, v1), ...)"""
    def f(im):
        from PIL import ImageChops, ImageFilter
        h, s, v = im.convert('RGB').convert('HSV').split()
        a, b = lo * 255 / 360.0, hi * 255 / 360.0
        k = 255.0 / max(1, soft)
        m = h.point([max(0, min(255, int(min(i - a + 4, b + 4 - i) * 60))) for i in range(256)])
        m = ImageChops.multiply(m, s.point([max(0, min(255, int((i - sat) * k))) for i in range(256)]))
        m = ImageChops.multiply(m, v.point([max(0, min(255, int((i - val) * k))) for i in range(256)]))
        return _boxed(m, boxes).filter(ImageFilter.GaussianBlur(.8))
    return f


def pale(val=110, sat=46, boxes=None, most=255):
    """his=: where the picture is pale cloth (no colour, light), in the given boxes"""
    def f(im):
        from PIL import ImageChops, ImageFilter
        h, s, v = im.convert('RGB').convert('HSV').split()
        m = ImageChops.multiply(s.point([255 if i < sat - 14 else max(0, int(255 * (sat - i) / 14.0)) for i in range(256)]),
                                v.point([max(0, min(most, (i - val) * 9)) for i in range(256)]))
        return _boxed(m, boxes).filter(ImageFilter.GaussianBlur(1.0))
    return f


def _boxed(m, boxes):
    if not boxes:
        return m
    Image = K._pil()[0]
    out, (W, H) = Image.new('L', m.size), m.size
    for u0, u1, v0, v1 in boxes:
        b = (int(u0 * W), int(v0 * H), int(u1 * W), int(v1 * H))
        out.paste(m.crop(b), b)
    return out


def both(*fs):
    def f(im):
        from PIL import ImageChops
        m = fs[0](im)
        for g in fs[1:]:
            m = ImageChops.lighter(m, g(im))
        return m
    return f


def lift(lo, hi, sat=60, gain=1.0, then=None):
    """change= of rf_kit.paint: colours of these hues become grey as light as they are strong (a deep blue is dark to the eye; the
    player's colour laid over it would be too)"""
    def f(im):
        Image = K._pil()[0]
        from PIL import ImageFilter
        rgb = im.convert('RGB')
        h, s, v = rgb.convert('HSV').split()
        m = hue(lo, hi, sat, 10)(rgb).filter(ImageFilter.GaussianBlur(.6))
        g = v.point([min(255, int(i * gain)) for i in range(256)])
        out = Image.composite(Image.merge('RGB', (g, g, g)), rgb, m).convert('RGBA')
        out.putalpha(im.getchannel('A'))
        return then(out) if then else out
    return f


def squeezed(ramp, k):
    """a ramp for pictures whose colours are dark to the eye: its stops moved down to k of their light"""
    out = [(int(l * k), c) for l, c in ramp]
    return out if out[-1][0] >= 255 else out + [(255, ramp[-1][1])]


def clipped(g, im, n=4, low=110):
    """a card with its picture's holes cut out of the mesh itself: every triangle in n x n, those over holes dropped"""
    a = im.getchannel('A')
    W, H = a.size
    px, q = a.load(), KB.Geo()
    q.P, q.N, q.UV, q.W, q.T = [], [], [], [], []
    for t in g.T:
        at = {}

        def point(i, j):
            if (i, j) not in at:
                k = (1 - (i + j) / float(n), i / float(n), j / float(n))
                mix = lambda A: tuple(sum(k[c] * A[t[c]][d] for c in range(3)) for d in range(len(A[t[0]])))
                w = {}
                for c in range(3):
                    for b, s in g.W[t[c]].items():
                        w[b] = w.get(b, 0) + s * k[c]
                at[i, j] = len(q.P)
                q.P.append(mix(g.P)), q.N.append(KB.unit(mix(g.N))), q.UV.append(mix(g.UV)), q.W.append({b: s for b, s in w.items() if s > .01})
            return at[i, j]
        for i in range(n):
            for j in range(n - i):
                for T in [((i, j), (i + 1, j), (i, j + 1))] + ([((i + 1, j), (i + 1, j + 1), (i, j + 1))] if i + j < n - 1 else []):
                    ids = [point(*c) for c in T]
                    u, v = [sum(q.UV[c][d] for c in ids) / 3.0 for d in (0, 1)]
                    if px[int(u % 1.0 * W) % W, int(v % 1.0 * H) % H] >= low:
                        q.T.append(tuple(ids))
    for k in ('lod', 'mat', 'geoa'):
        if hasattr(g, k):
            setattr(q, k, getattr(g, k))
    return KB.tidy(q)
