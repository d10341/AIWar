"""Buildings of the Reforged map (rf_map) as classic ones, for the races that take theirs from there (rf_nerub, rf_elf).

Only the meshes and pictures come from there. The skeleton, the way a building rises, works and falls, its light and its
sounds are made here (vd_kit.blank, vd_kit.Life, hb_halls.part), because those of the Reforged files run on emitters the
classic game does not know. A hall of three tiers is one model, as in the game itself: House(..., tiers=3) has the sequences
"Stand Upgrade First" and so on, and what is made while House.life.tier is 2 or 3 comes with that upgrade.

  h = House(folder, name, spots, box, camera, sounds)
  w = h.part('Base', (0, 0, 0), 'out', .02, .3, high=60)      a piece of it: how and when it comes ({bone: 1.0})
  h.put(geo, tag, w, tris=900)                                a mesh under the picture `tag`
  h.pic(tag, picture, through, path=...)                      its pictures; a path can be shared by the buildings of a race
  h.finish() -> (model bytes, {path: BLP bytes})"""
import math
import struct

import hb_halls as HL
import kitbash as KB
import rf_kit as K
import vd_assets as VA
import vd_kit as VK

UP = (0.0, 0.0, 1.0)
TIERS = ('', ' Upgrade First', ' Upgrade Second')
SEQS = (('Birth', 60000, False), ('Stand', 6000, True), ('Stand Work', 4000, True), ('Death', 2800, False), ('Decay', 60000, False))
WARD = (('Birth', 1300, False), ('Stand', 5000, True), ('Death', 1500, False))
spots = HL.spots


class Life(VK.Life):
    """key frames for a building of several tiers: what belongs to a tier is not there before"""

    def __init__(self, b, seqs):
        VK.Life.__init__(self, b, seqs)
        self.tier, self.hide = 1, None

    def size(self, *a, **kw):
        self.hide = (0.0, 0.0, 0.0)                             # what belongs to a later tier has no size until then
        try:
            return VK.Life.size(self, *a, **kw)
        finally:
            self.hide = None

    def _of(self, n):
        t = max(i for i, s in enumerate(TIERS) if n.endswith(s))
        return n[:len(n) - len(TIERS[t])], t + 1

    def keys(self, rest, birth=None, death=None, work=None, extra=None, decay=None):
        if all(self._of(n)[1] == 1 for n in self.order) and self.tier == 1:
            return VK.Life.keys(self, rest, birth, death, work, extra, decay)
        out, death = [], death or [(0, rest)]
        gone = birth[0][1] if birth else rest
        for n in self.order:
            s, e = self.at[n]
            kind, t = self._of(n)
            if kind == 'Decay':
                q = decay or [(0, death[-1][1])]
            elif t < self.tier:
                q = [(0, self.hide or gone)]
            elif kind == 'Birth':
                q = (birth if t == self.tier else None) or [(0, rest)]
            else:
                q = {'Death': death, 'Stand Work': work}.get(kind) or (extra or {}).get(kind) or [(0, rest)]
            q = list(q)
            q = ([(0, q[0][1])] if q[0][0] > 0 else []) + q + ([(1, q[-1][1])] if q[-1][0] < 1 else [])
            last = None
            for f, v in q:
                k = int(round(s + (e - s) * f))
                if last is None or k > last:
                    out.append((k, tuple(float(c) for c in v)))
                    last = k
        return out


class House(object):
    def __init__(self, folder, name, spots_, box, camera, sounds, motes=(), tiers=1, seqs=SEQS):
        if tiers > 1:
            seqs = tuple((n + TIERS[t], ms, l) for t in range(tiers) for n, ms, l in seqs if n != 'Decay') + tuple(q for q in seqs if q[0] == 'Decay')
        self.folder, self.name = folder, name
        self.seqs = VK.spread(seqs)
        self.b = VK.Body(VK.blank(name, self.seqs, spots_, box, camera, sounds, motes))
        self.life = Life(self.b, self.seqs)
        self.pics, self.own, self.parts, self.mats = {}, {}, {}, {}
        self.holes = set()                                      # pictures with holes: their meshes are cut out by them
        self.veil, self.dark = {}, (22, 14, 40)                 # how the shade of the sky lies on it (rf_shade.veil), its colour
        self.bare = set()                                       # pictures that shine: no shade on them
        self.later = set()                                      # bones of the later tiers: they throw no shade on the first

    # what hb_halls.part asks of a kit
    def limb(self, name, *tracks, **kw):
        return self.b.limb(name, kw.get('on', 0), kw.get('at', (0, 0, 0)), *tracks, face=kw.get('face'))

    def part(self, name, c=(0, 0, 0), how=None, t0=0.0, t1=0.0, high=100.0, late=.35, **kw):
        n = '%s%d' % (name, self.life.tier) if self.life.tier > 1 else name
        b = HL.part(self, n, c, how, t0, t1, high, late, **kw)
        if self.life.tier > 1:
            self.later.add(b)
        return {b: 1.0}

    def pic(self, tag, im, through=False, path=None):
        """the picture `tag`; path: its file name without folder, if other buildings share it"""
        p = '%s%s.blp' % (self.folder, path or '%s_%s' % (self.name, tag))
        self.pics[tag] = (p, through)
        if not path and '\\' in str(im):
            self.pics[tag] = (im, through)                      # a picture of the game
        else:
            self.own[p] = im
        return tag

    def painted(self, tag, hd, part, cap=512, path=None, **kw):
        """the picture of a part of a model of the map, with the player's colour if it has no holes"""
        full = K.opaque(hd, part) if kw.get('full') is None else kw['full']
        kw.pop('full', None)
        im, through = K.paint(hd, part, cap=cap, plain=full, **kw)
        if not full:
            self.holes.add(tag)
        return self.pic(tag, im, through, path)

    def put(self, g, tag, W, tris=None, filter_=0, flags=0, scroll=None, alpha=1.0):
        """a mesh that moves with W (or keeps the weights it has: None); filter_, flags: as in the file format; scroll: (u, v, ms)"""
        if tris and tris < len(g.T):
            import rf_lod
            g = rf_lod.lighter(g, tris)
        g = g.copy()
        if W is not None:
            g.W = [dict(W) for _ in g.P]
        if tag in self.holes and not filter_:
            filter_, flags = 1, flags | 0x10
        self.parts.setdefault((tag, filter_, flags, scroll, alpha), []).append(g)
        return g

    def material(self, key):
        tag, filter_, flags, scroll, alpha = key
        path, through = self.pics[tag]
        shared = path in self.own and not path.startswith('%s%s_' % (self.folder, self.name))    # the same in every model that has it
        t = self.b.texture(path, 0, 3 if scroll or shared else 0)
        if through:
            return self.b.material((0, flags & 0x10, self.b.texture('', 1)), (2, flags, t))
        lay = (filter_, flags, t)
        if scroll or alpha != 1.0:
            lay += (self.b.flow(*scroll) if scroll else -1, alpha)
        return self.b.material(lay)

    def shaded(self):
        """lays the shade of the sky over its solid meshes; returns what rf_shade.laid() needs to know"""
        import rf_shade
        keys = [k for k in self.parts if k[1] == 0 and not k[3] and k[4] == 1.0 and k[0] not in self.bare]
        mine = [(k, i) for k in keys for i in range(len(self.parts[k]))]
        geos = [self.parts[k][i] for k, i in mine]
        late = lambda g: self.later and any(b in self.later for b in g.W[0])
        rest = [g for k, gs in self.parts.items() if k not in keys and k[1] == 1 for g in gs]
        now, then = [i for i, g in enumerate(geos) if not late(g)], [i for i, g in enumerate(geos) if late(g)]
        book, ways = {}, dict(self.veil)
        for some, more in ((now, []), (then, now)):             # a later tier stands in the shade of the first, not the other way round
            if not some:
                continue
            fine, dark = rf_shade.veil([geos[i] for i in some], rest + [geos[i] for i in more], **ways)
            for i, g, ds in zip(some, fine, dark):
                self.parts[mine[i][0]][mine[i][1]] = g
                for p, m, d in zip(g.P, g.N, ds):
                    book[struct.pack('<6f', *(tuple(p) + tuple(m)))] = d
        return set(keys), book

    def finish(self, info=None):
        keys, book = self.shaded() if self.veil is not None else ((), {})
        mats, ramp = set(), None
        if book:
            import rf_shade
            path = self.folder + 'Shade.blp'
            self.own[path] = rf_shade.ramp(self.dark)
            ramp = self.b.texture(path)
        order = sorted(self.parts, key=lambda k: (k[1] > 1, k[1] > 2, k[0]))    # the see-through ones last
        for key in order:
            mat, some, n = self.material(key), [], 0
            if key in keys:
                mats.add(mat)
            for g in self.parts[key] + [None]:
                if some and (g is None or n + len(g.P) > 14000):
                    self.b.add(KB.join(*some), mat)
                    some, n = [], 0
                if g is not None:
                    some.append(g)
                    n += len(g.P)
        K.repeating(self.b, self.own)
        data = self.b.finish(info)
        if book:
            data = rf_shade.laid(data, book, mats, ramp)
        return data, {p: VA.blp_encode(im) for p, im in self.own.items()}


# --------------------------------------------------------------------------- meshes
def posed(hd, parts, seq=None, frac=0.0):
    """the meshes of some parts as they stand, joined, in one picture's layout"""
    gs = [hd.part(i).geo for i in parts]
    if seq:
        mats = KB.pose(hd.m, seq, frac)
        gs = [KB.skin(g, mats) for g in gs]
    return KB.join(*gs)


def moved(g, scale=1.0, by=(0, 0, 0), turn=0.0):
    a = math.radians(turn)
    c, s = math.cos(a), math.sin(a)
    out = g.copy()
    out.P = [((p[0] * c - p[1] * s) * scale + by[0], (p[0] * s + p[1] * c) * scale + by[1], p[2] * scale + by[2]) for p in g.P]
    out.N = [(n[0] * c - n[1] * s, n[0] * s + n[1] * c, n[2]) for n in g.N]
    return out


def above(g, z=-6.0, low=None):
    """without what lies under the ground: triangles wholly below z go, points of the others not deeper than `low`"""
    out = g.copy()
    out.T = [t for t in g.T if max(g.P[i][2] for i in t) > z]
    out = KB.tidy(out)
    low = z - 14 if low is None else low
    out.P = [(p[0], p[1], max(p[2], low)) for p in out.P]
    return out


def torn(hd, part, g):
    """(solid, torn): the pieces of a mesh its picture leaves whole and those it cuts out - sheets of silk, leaves. Only the first
    can show the player's colour"""
    im = hd.find(part.maps['diffuse'])
    a, (w, h) = im.getchannel('A').load(), im.size
    hole = []
    for t in g.T:
        n = 0
        for q in ((1 / 3., 1 / 3., 1 / 3.), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
            u, v = [sum(k * g.UV[i][c] for k, i in zip(q, t)) for c in (0, 1)]
            n += a[int((u % 1.0) * w) % w, int((v % 1.0) * h) % h] < 150
        hole.append(n > 1)
    at, up = {}, list(range(len(g.T)))                          # triangles that share a point belong to one piece

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for i, t in enumerate(g.T):
        for j in t:
            k = tuple(round(c * 20) for c in g.P[j])
            up[root(i)] = root(at.setdefault(k, i))
    some = {}
    for i in range(len(g.T)):
        some.setdefault(root(i), []).append(i)
    bad = {i for q in some.values() if sum(hole[i] for i in q) > .08 * len(q) for i in q}

    def only(want):
        o = g.copy()
        o.T = [t for i, t in enumerate(g.T) if (i in bad) == want]
        return KB.tidy(o)
    return only(False), only(True)


def within(g, keep):
    """the triangles whose middle keep(x, y, z) wants"""
    return KB.pick(g, lambda c, t: keep(*c))


def web(size=256, seed=3, rays=11, turns=9, dense=1.0, colour=(206, 212, 222), strong=.78):
    """a sheet of spider silk: threads from the middle and round it, more torn towards the edge; white with an alpha"""
    import random
    from PIL import Image, ImageDraw, ImageFilter
    rnd, S = random.Random(seed), size * 3
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2.0
    degs = [2 * math.pi * (i + rnd.uniform(-.22, .22)) / rays for i in range(rays)]
    P = lambda a, r: (c + math.cos(a) * r, c + math.sin(a) * r)
    for a in degs:
        d.line([P(a, 0), P(a + .02, S * .75)], fill=235, width=int(S / 150))
    for k in range(1, turns + 1):
        r = S * .72 * (k / float(turns)) ** 1.15
        for a, b in zip(degs, degs[1:] + [degs[0] + 2 * math.pi]):
            if rnd.random() > .93 * dense and k > 2:
                continue
            q = [P(a + (b - a) * f, r * (1 - .16 * math.sin(math.pi * f)) * (1 + rnd.uniform(-.01, .01))) for f in (0, .2, .4, .6, .8, 1)]
            d.line(q, fill=int(150 + 80 * rnd.random()), width=int(S / (200 + 160 * rnd.random())))
    for _ in range(26):                                         # loose threads
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(.1, .7) * S
        b = a + rnd.uniform(-.8, .8)
        d.line([P(a, r), P(b, r * rnd.uniform(.5, 1.3))], fill=110, width=int(S / 330) + 1)
    im = im.resize((size, size), Image.LANCZOS)
    veil = im.filter(ImageFilter.GaussianBlur(size / 26.0)).point(lambda v: min(255, int(v * .85)))
    from PIL import ImageChops
    a = ImageChops.lighter(im, veil).point(lambda v: int(v * strong))
    out = Image.new('RGB', (size, size), colour).convert('RGBA')
    out.putalpha(a)
    return out


def shroud(size=128, seed=5, thin=88, thick=236):
    """spun silk by the yard: threads across each other, close and torn places; repeats on all sides"""
    import random
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    rnd, S = random.Random(seed), size * 2
    a = Image.new('L', (S * 2, S * 2), 0)
    d = ImageDraw.Draw(a)
    for _ in range(150):
        x, y, l, w = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(.4, 1.0) * S, rnd.choice((1, 1, 2, 2, 3, 4))
        t = math.radians(rnd.choice((24, 150, 86)) + rnd.uniform(-15, 15))
        for ox in (0, S):
            for oy in (0, S):
                d.line([(x + ox, y + oy), (x + ox + math.cos(t) * l, y + oy + math.sin(t) * l)], fill=rnd.randint(90, 255), width=w)
    wrap = Image.new('L', (S, S), 0)                            # what runs over an edge comes in on the other side
    for ox in (0, S):
        for oy in (0, S):
            wrap = ImageChops.lighter(wrap, a.crop((ox, oy, ox + S, oy + S)))
    big = Image.new('L', (S * 3, S * 3))
    for i in range(9):
        big.paste(wrap, (S * (i % 3), S * (i // 3)))
    soft = big.filter(ImageFilter.GaussianBlur(S / 16.0)).crop((S, S, 2 * S, 2 * S))
    lo, hi = soft.getextrema()
    al = soft.point(lambda v: int(thin + (thick - thin) * (v - lo) / float(max(1, hi - lo))))
    al = ImageChops.lighter(al, wrap.point(lambda v: int(v * .95)))
    l = ImageChops.add(soft.point(lambda v: int(96 + 60 * (v - lo) / float(max(1, hi - lo)))), wrap.point(lambda v: int(v * .42)))
    out = Image.merge('RGBA', [l.point(lambda v, k=k: min(255, int(v * k))) for k in (.92, .95, 1.04)] + [al])
    return out.resize((size, size), Image.LANCZOS)


def disc(c, r, n=24, dome=0.0, W=None, turn=0.0):
    """a round sheet over the whole picture, higher in the middle by `dome`"""
    g = KB.Geo()
    P, UV, T = [], [], []
    rows = ((0, 1), (.36, .86), (.70, .5), (1, 0))
    for f, h in rows:
        for i in range(n):
            a = 2 * math.pi * i / n + math.radians(turn)
            P.append((c[0] + math.cos(a) * r * f, c[1] + math.sin(a) * r * f, c[2] + dome * h))
            UV.append((.5 + .49 * f * math.cos(a), .5 + .49 * f * math.sin(a)))
    for j in range(len(rows) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            T += [(a, a + n, b + n), (a, b + n, b)]
    import forge
    return forge.part(P, UV, T, W or {0: 1.0}, 80)
