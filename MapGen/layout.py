"""Layout + terrain generator for 'Great River 6v6' (version 2).

Coordinates are tile *points* (0..W).  World coordinate = (p - W/2) * 128.
The map is point (180 degree) symmetric: (x, y) -> (W - x, H - y).  West team = slots 0-5, East = 6-11.

West half, from the map edge towards the river (x):
   4..40   six main plateaus (cliff level 4), each with one ramp east
   ..80    the 'kingdom terrace' (level 3): naturals, forests, shops, hidden mines; one ramp per row
   82..116 lowland (level 2) with four guarded hills (level 3, two ramps each) and a centre expansion
   116..140 the Great River: shallow fords (rows 1/6), dry land bridges (rows 2/5), central isle (rows 3/4)
Every base row has its own river crossing, so battles happen in five places instead of one.
"""
import collections
import math
import random
from wc3map import Terrain, Doodads, LAYER_H

W = H = 256
MARGIN = 6
CY = [28, 68, 108, 148, 188, 228]          # base rows (y); the set is symmetric (y -> H - y)
MIDS = [48, 88, 128, 168, 208]             # lines between rows
HILL_MIDS = [48, 88, 168, 208]
FLAT_ROWS = tuple(CY)                      # every start base is flat ground (user request 2026-11-17: no start plateaus)
MAX_DEPTH = 10                             # trees at most this many cells deep into a forest (all harvestable)
GROVE_HI, GROVE_LO = -0.55, -0.8
MAIN_CX, MAIN_HX, MAIN_HY = 22.0, 18.0, 13.0
MAIN_EDGE = 40                             # last level-4 column of a main
BAND_EDGE = 80                             # last level-3 column of the terrace
HILL_CX, HILL_HX, HILL_HY = 97.0, 7.0, 6.0
RIVER_X = 128.0
FORDS = (28.0, 228.0)                      # shallow water crossings
BRIDGES = (68.0, 188.0)                    # dry land bridges
ISLE_Y = 128.0

GROUND = ['Lgrs', 'Lgrd', 'Ldrt', 'Ldro', 'Ldrg', 'Lrok', 'Zsan', 'Vcbp', 'Vstp', 'Vgrt']
T_GRASS, T_DARK, T_DIRT, T_ROUGH, T_GDIRT, T_ROCK, T_SAND, T_COBBLE, T_STONE, T_THICK = range(10)
CLIFFS = ['CLdi', 'CLgr']

# building footprints (half size in cells) - pathing textures: 16x16 = 4 cells, 12x12 = 3 cells
HALF = {'hall': 2.0, 'ngol': 2.0, 'nmrk': 1.5, 'ntav': 1.5, 'nmer': 1.5, 'nfoh': 1.5, 'nmoo': 1.5,
        'ngad': 1.5, 'ngme': 1.5, 'n000': 1.5}


def rot(p):
    return (W - p[0], H - p[1])


def canon(x, y):
    """canonical (west-half) coordinates of a point"""
    if x < W / 2.0 or (x == W / 2.0 and y <= H / 2.0):
        return x, y
    return W - x, H - y


def rrect(px, py, cx, cy, hx, hy, r):
    dx = abs(px - cx) - (hx - r)
    dy = abs(py - cy) - (hy - r)
    return math.hypot(max(dx, 0.0), max(dy, 0.0)) + min(max(dx, dy), 0.0) - r


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def river_x(y):
    k = 2 * math.pi * (y - H / 2.0) / H
    return RIVER_X + 6.0 * math.sin(k) + 2.5 * math.sin(3 * k)      # odd in (y - H/2): symmetric


class Noise:
    def __init__(self, seed, n=6, lo=0.04, hi=0.22):
        r = random.Random(seed)
        self.t = [(r.uniform(lo, hi), r.uniform(lo, hi), r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0.5, 1.0)) for _ in range(n)]
        self.norm = sum(a[4] for a in self.t)

    def __call__(self, x, y):
        s = 0.0
        for fx, fy, px, py, a in self.t:
            s += a * math.sin(fx * x + px) * math.sin(fy * y + py)
        return s / self.norm


class Layout:
    def __init__(self, seed=2025):
        self.is_great_river = True          # only this map uses Layout.__init__ (the others subclass and replace it)
        self.rng = random.Random(seed)
        self.t = Terrain(W, H, 'L', GROUND, CLIFFS, (MARGIN, MARGIN, MARGIN, MARGIN))
        self.starts = [None] * 12
        self.mines = []        # (px, py, amount, tag)
        self.shops = []        # (id, px, py)
        self.camps = []        # (px, py, level, units)
        self.ramps = []        # (px, py, dir, halfwidth)
        self.trees = []        # (id, px, py, z, scale, var)
        self.decor = []
        self.clear = []        # (x, y, r) no-forest circles
        self.foot = []         # (kind, x, y, half)  building footprints
        self.problems = []
        self.nz1, self.nz2, self.nz3 = Noise(11), Noise(23), Noise(37)
        self.nz_big = Noise(71, 5, 0.025, 0.07)
        self.place_nodes()
        self.check_nodes()
        self.build_terrain()
        self.check_footprints_terrain()
        self.place_forest()
        self.ensure_base_lumber()
        self.trim_deep_trees()
        self.place_vaults()
        self.carve_access()
        self.plan_creeps()
        self.place_decor()

    # ------------------------------------------------------------------ helpers
    def world(self, px, py):
        return (px - W / 2.0) * 128.0, (py - H / 2.0) * 128.0

    def height_at(self, px, py):
        t = self.t
        x0 = min(max(int(math.floor(px)), 0), W - 1)
        y0 = min(max(int(math.floor(py)), 0), H - 1)
        fx, fy = px - x0, py - y0
        h = t.height
        return (h(x0, y0) * (1 - fx) * (1 - fy) + h(x0 + 1, y0) * fx * (1 - fy) +
                h(x0, y0 + 1) * (1 - fx) * fy + h(x0 + 1, y0 + 1) * fx * fy)

    def real(self, k):
        return (self.t.layer[k] - 2) * LAYER_H + self.t.off[k]

    # ------------------------------------------------------------------ nodes
    def place_nodes(self):
        rng = self.rng
        T = {
            1: [['nspg', 'nspg', 'nspb'], ['ngno', 'ngno', 'ngna'], ['nmrl', 'nmrl', 'nmrr']],
            2: [['nftr', 'nftr', 'nfsp'], ['ngrk', 'ngrk', 'ngno'], ['nmrr', 'nmrr', 'nmrl', 'nmrl']],
            3: [['ngnb', 'ngns', 'ngnw', 'ngno'], ['nogr', 'nogr', 'ngno'], ['nftt', 'nftr', 'nfsp', 'nftr']],
            4: [['nftb', 'nfsh', 'nftt', 'nftr'], ['nogm', 'nomg', 'nogr'], ['nrdk', 'nrdk', 'nogr']],
            5: [['nftk', 'nftb', 'nfsh'], ['ngst', 'ngst', 'ngrk'], ['nrdr', 'nrdk', 'nrdk']],
            6: [['nogl', 'nogm', 'nomg', 'nogr'], ['nrdr', 'nrdr', 'nrdk', 'nrdk']],
            7: [['nrwm', 'nrdr', 'nrdr']],
        }
        self.camp_tables = T
        W_mines, W_shops, W_camps = [], [], []

        for i, cy in enumerate(CY):
            sx, sy = 26.0, float(cy)
            self.starts[i] = self.world(sx, sy)
            self.starts[6 + i] = self.world(*rot((sx, sy)))
            self.foot.append(('hall', sx, sy, HALF['hall']))
            self.foot.append(('hall', W - sx, H - sy, HALF['hall']))
            W_mines.append((sx - 4.5, sy + 4.0, 20000 if cy in FLAT_ROWS else 16000, 'main'))
            self.clear.append((sx, sy, 10.5))
            W_mines.append((60.0, cy - 9.0, 22000 if cy in FLAT_ROWS else 18000, 'natural'))
            # a natural hall spot is reserved so that nothing blocks the expansion
            self.foot.append(('hall', 65.0, cy - 4.0, 2.5))
            self.foot.append(('hall', W - 65.0, H - cy + 4.0, 2.5))
            self.clear.append((62.0, cy - 6.0, 9.5))
            W_camps.append((71.5, cy - 9.5, 2))          # natural guards
            W_camps.append((87.0, cy + (9.5 if cy not in (108, 188) else -9.5), 1))   # lowland camps near the terrace ramp
        for m in HILL_MIDS:
            W_mines.append((100.0, m + 2.0, 25000, 'hill'))
            self.foot.append(('hall', 94.0, m - 1.0, 2.0))
            self.foot.append(('hall', W - 94.0, H - m + 1.0, 2.0))
            W_camps.append((99.5, m - 3.5, 4))
        # hidden terrace mines between rows 2-3 and 4-5
        for m in (88, 168):
            W_mines.append((58.0, m + 2.0, 25000, 'terrace'))
            self.foot.append(('hall', 66.0, m + 1.0, 2.0))
            self.foot.append(('hall', W - 66.0, H - m - 1.0, 2.0))
            self.clear.append((61.0, m + 1.0, 9.0))
            W_camps.append((63.0, m - 4.0, 3))
        # centre lowland expansion
        W_mines.append((97.0, 128.0, 30000, 'front'))
        self.foot.append(('hall', 91.0, 132.0, 2.0))
        self.foot.append(('hall', W - 91.0, H - 132.0, 2.0))
        self.clear.append((95.0, 129.0, 10.0))
        W_camps.append((101.5, 133.5, 5))
        # crossing guards on the west bank (rows 1, 2, 5, 6) - rotation puts one on every east bank too
        for cy, lvl in ((28, 3), (68, 4), (188, 4), (228, 3)):
            W_camps.append((river_x(cy) - 16.0, cy + 5.0, lvl))

        # shops
        W_shops += [('nmer', 60.5, 48.5), ('ngad', 60.5, 208.5),
                    ('ntav', 56.5, 128.5), ('n000', 66.5, 124.5),
                    ('nfoh', 86.5, 58.5), ('nmoo', 86.5, 197.5),
                    ('nmrk', 87.5, 117.5),
                    ('ngme', 106.5, 40.5), ('ngme', 106.5, 215.5)]
        for (sid, x, y) in W_shops:
            self.clear.append((x, y, 6.0))
        # open corridors from every terrace node (inside the woods between rows) to the two row roads
        self.paths = []
        terrace_nodes = [(x, y) for (sid, x, y) in W_shops if x < BAND_EDGE] + [(m[0], m[1]) for m in W_mines if m[3] == 'terrace']
        for (x, y) in terrace_nodes:
            up = min([c for c in CY if c > y], default=None)
            dn = max([c for c in CY if c < y], default=None)
            for c in (up, dn):
                if c is not None:
                    self.paths.append((x, y, x, float(c), 3.0))

        # mirror everything
        for (x, y, a, tag) in W_mines:
            self.mines.append((x, y, a, tag))
            r = rot((x, y))
            self.mines.append((r[0], r[1], a, tag))
        for (sid, x, y) in W_shops:
            self.shops.append((sid, x, y))
            r = rot((x, y))
            self.shops.append((sid, r[0], r[1]))
        for (x, y, lvl) in W_camps:
            units = rng.choice(T[lvl])
            self.camps.append((x, y, lvl, units))
            r = rot((x, y))
            self.camps.append((r[0], r[1], lvl, units))

        # central isle
        xi = river_x(ISLE_Y)
        self.mines.append((xi, ISLE_Y, 50000, 'center'))
        for (sid, x, y) in (('n000', xi - 6.5, ISLE_Y - 6.5), ('nmrk', xi - 6.5, ISLE_Y + 6.5)):
            self.shops.append((sid, x, y))
            r = rot((x, y))
            self.shops.append((sid, r[0], r[1]))
        self.camps.append((xi, ISLE_Y + 5.5, 6, T[6][1]))
        self.camps.append((xi, ISLE_Y - 5.5, 6, T[6][1]))
        self.camps.append((xi + 5.5, ISLE_Y, 7, T[7][0]))
        self.camps.append((xi - 5.5, ISLE_Y, 7, T[7][0]))

        for (x, y, a, tag) in self.mines:
            self.foot.append(('ngol', x, y, HALF['ngol']))
            if tag != 'main':
                self.clear.append((x, y, 7.0))
        for (sid, x, y) in self.shops:
            self.foot.append((sid, x, y, HALF[sid]))
        for (x, y, lvl, u) in self.camps:
            self.clear.append((x, y, 4.0))
        for (x, y, a, tag) in self.mines:
            if tag == 'main':
                continue
        # mirror the remaining clear circles
        self.clear += [(W - x, H - y, r) for (x, y, r) in list(self.clear) if x < W / 2.0 - 20]
        self.flat_pts = ([(m[0], m[1], 6.0, 11.0) for m in self.mines] + [(s[1], s[2], 4.0, 8.0) for s in self.shops] +
                         [(c[0], c[1], 3.5, 7.0) for c in self.camps] + [(f[1], f[2], f[3] + 2.0, f[3] + 6.0) for f in self.foot])
        for cy in FLAT_ROWS:                     # flat bases: level ground around the town hall
            self.flat_pts += [(26.0, float(cy), 13.0, 20.0), (W - 26.0, H - float(cy), 13.0, 20.0)]

    def check_nodes(self):
        """no two footprints overlap (1 cell gap); creep camps keep 3.5 cells from buildings."""
        f = self.foot
        for a in range(len(f)):
            for b in range(a + 1, len(f)):
                ka, xa, ya, ha = f[a]
                kb, xb, yb, hb = f[b]
                gap = max(abs(xa - xb), abs(ya - yb)) - ha - hb
                need = 1.0
                if {ka, kb} == {'hall', 'ngol'}:
                    need = 0.5             # town hall <-> its own gold mine (stock melee distance)
                if gap < need - 1e-6:
                    self.problems.append('overlap %s(%.1f,%.1f) %s(%.1f,%.1f) gap %.1f' % (ka, xa, ya, kb, xb, yb, gap))
        for (x, y, lvl, u) in self.camps:
            for (k, fx, fy, h) in f:
                if max(abs(x - fx), abs(y - fy)) - h < 3.0:
                    self.problems.append('camp L%d (%.1f,%.1f) too close to %s (%.1f,%.1f)' % (lvl, x, y, k, fx, fy))

    def check_footprints_terrain(self):
        t = self.t
        for (k, fx, fy, h) in self.foot:
            x0, x1 = int(math.floor(fx - h)), int(math.ceil(fx + h))
            y0, y1 = int(math.floor(fy - h)), int(math.ceil(fy + h))
            layers = set()
            bad = False
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    kk = t.i(x, y)
                    layers.add(t.layer[kk])
                    if t.ramp[kk] or t.water[kk] is not None or t.is_border(x, y):
                        bad = True
            if len(layers) > 1 or bad:
                self.problems.append('footprint %s at (%.1f,%.1f) not on flat land (layers %s)' % (k, fx, fy, sorted(layers)))

    # ------------------------------------------------------------------ terrain
    def layer_fn(self, x, y, nzm, nzb):
        """layer of a canonical (west) point"""
        for cy in CY:
            if cy not in FLAT_ROWS and abs(y - cy) < MAIN_HY + 4 and rrect(x, y, MAIN_CX, cy, MAIN_HX, MAIN_HY, 6.0) + nzm <= 0:
                return 4
        if x <= BAND_EDGE + nzb:
            return 3
        for m in HILL_MIDS:
            if abs(y - m) < 10 and rrect(x, y, HILL_CX, m, HILL_HX, HILL_HY, 3.0) <= 0:
                return 3
        return 2

    def build_terrain(self):
        t = self.t
        nx, ny = t.nx, t.ny
        n_m1, n_m2 = Noise(61, 5), Noise(62, 5)
        n_b1, n_b2 = Noise(63, 5), Noise(64, 5)
        ramp_pts = [(MAIN_EDGE, cy) for cy in CY] + [(BAND_EDGE, cy) for cy in CY]
        node_pts = [(f[1], f[2]) for f in self.foot if f[1] < W / 2.0 + 1]
        for y in range(ny):
            for x in range(nx):
                cx, cyy = canon(x, y)
                dr = min(math.hypot(cx - rx, cyy - ry) for rx, ry in ramp_pts)
                dn = min(math.hypot(cx - a, cyy - b) for a, b in node_pts) if node_pts else 99
                wv = smooth((dr - 9.0) / 7.0) * smooth((dn - 6.0) / 5.0)
                nzm = (1.6 * n_m1(cx, cyy) + 0.8 * n_m2(cx * 2.3, cyy * 2.3)) * wv
                nzb = (3.0 * n_b1(cx, cyy) + 1.0 * n_b2(cx * 2.1, cyy * 2.1)) * wv
                t.layer[t.i(x, y)] = self.layer_fn(cx, cyy, nzm, nzb)
        for _ in range(2):
            self.clean_layers()
        # ramps (west + rotated east)
        def ramp_pair(xh, xl, y0, y1, d, half):
            self.make_ramp(xh, xl, y0, y1)
            self.make_ramp(W - xh, [W - v for v in xl], H - y1, H - y0)
            cxr = (xh + xl[-1]) / 2.0
            cyr = (y0 + y1) / 2.0
            self.ramps.append((cxr, cyr, d, half))
            self.ramps.append((W - cxr, H - cyr, '-' + d if not d.startswith('-') else d[1:], half))
        for cy in CY:
            if cy not in FLAT_ROWS:
                ramp_pair(MAIN_EDGE, [MAIN_EDGE + 1, MAIN_EDGE + 2], cy - 3, cy + 3, 'x+', 3)
            ramp_pair(BAND_EDGE, [BAND_EDGE + 1, BAND_EDGE + 2], cy - 5, cy + 5, 'x+', 5)
        for m in HILL_MIDS:
            xw = int(HILL_CX - HILL_HX)
            xe = int(HILL_CX + HILL_HX)
            ramp_pair(xw, [xw - 1, xw - 2], m - 2, m + 2, 'x-', 2)
            ramp_pair(xe, [xe + 1, xe + 2], m - 2, m + 2, 'x+', 2)
        self.cdist = self.cliff_distance()
        # river
        for y in range(ny):
            xc = river_x(y)
            for x in range(nx):
                d = abs(x - xc)
                if d > 13:
                    continue
                k = t.i(x, y)
                t.off[k] = min(t.off[k], self.river_profile(d, y))
        # central isle (land across the river, with a shallow ring)
        xi = river_x(ISLE_Y)
        for y in range(int(ISLE_Y) - 26, int(ISLE_Y) + 27):
            for x in range(int(xi) - 26, int(xi) + 27):
                dd = math.hypot(x - xi, y - ISLE_Y)
                if dd >= 25:
                    continue
                if dd <= 12.5:
                    floor = 6.0
                elif dd <= 15.0:
                    floor = 6.0 + (-112.0 - 6.0) * smooth((dd - 12.5) / 2.5)
                elif dd <= 18.5:
                    floor = -112.0
                else:
                    floor = -112.0 - 123.0 * smooth((dd - 18.5) / 6.0)
                k = t.i(x, y)
                t.off[k] = max(t.off[k], floor)
        # relief: big rolling hills on the lowland, smaller bumps elsewhere
        for y in range(ny):
            for x in range(nx):
                k = t.i(x, y)
                if t.ramp[k] or t.off[k] < -5:
                    continue
                cd = self.cdist[k]
                f = smooth((cd - 2.0) / 5.0)
                if f <= 0:
                    continue
                cx, cyy = canon(x, y)
                layer = t.layer[k]
                if layer == 2:
                    amp_big, amp = 95.0, 30.0
                elif layer == 3:
                    amp_big, amp = 55.0, 22.0
                else:
                    amp_big, amp = 25.0, 12.0
                v_big = self.nz_big(cx, cyy)
                v = self.nz1(cx, cyy) * 0.7 + self.nz2(cx * 2.1, cyy * 2.1) * 0.3
                flat = 1.0
                for (px, py, r0, r1) in self.flat_pts:
                    if abs(x - px) < r1 and abs(y - py) < r1:
                        flat = min(flat, smooth((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
                # keep the river banks and lanes from turning into walls
                dr = abs(x - river_x(y))
                fr = smooth((dr - 13.0) / 8.0)
                t.off[k] += (v_big * amp_big * fr + v * amp) * f * flat
        for k in range(len(t.water)):
            t.water[k] = -89.6 if self.real(k) < -85.0 else None
        self.paint()

    def river_profile(self, d, y):
        deep = -235.0
        if d < 3.5:
            base = deep
        elif d < 10.0:
            base = deep + (-40.0 - deep) * smooth((d - 3.5) / 6.5)
        else:
            base = -40.0 + 40.0 * smooth((d - 10.0) / 3.0)
        for fy in FORDS:
            dy = abs(y - fy)
            if dy < 9.0:
                w = 1.0 - smooth((dy - 6.0) / 3.0)
                base = base * (1 - w) + max(base, -112.0 if d < 10.0 else base) * w
        for by in BRIDGES:
            dy = abs(y - by)
            if dy < 8.0:
                w = 1.0 - smooth((dy - 4.5) / 3.5)
                base = base * (1 - w) + max(base, -30.0 + 20.0 * smooth(d / 12.0)) * w
        return base

    def make_ramp(self, xh, xl, y0, y1):
        t = self.t
        hi = t.layer[t.i(xh, (y0 + y1) // 2)]
        for y in range(y0, y1 + 1):
            if not (0 <= y <= H):
                continue
            t.layer[t.i(xh, y)] = hi
            t.ramp[t.i(xh, y)] = True
            for x in xl:
                t.layer[t.i(x, y)] = hi - 1
                t.ramp[t.i(x, y)] = True

    def clean_layers(self):
        t = self.t
        nx, ny = t.nx, t.ny
        new = list(t.layer)
        for y in range(1, ny - 1):
            for x in range(1, nx - 1):
                k = t.i(x, y)
                v = t.layer[k]
                nb = [t.layer[t.i(x + dx, y + dy)] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
                if nb.count(v) < 3:
                    new[k] = max(set(nb), key=nb.count)
        t.layer = new
        for y in range(ny - 1):
            for x in range(nx - 1):
                a, b = t.layer[t.i(x, y)], t.layer[t.i(x + 1, y)]
                c, d = t.layer[t.i(x, y + 1)], t.layer[t.i(x + 1, y + 1)]
                if a == d and b == c and a != b:
                    hi = max(a, b)
                    t.layer[t.i(x + 1, y)] = hi
                    t.layer[t.i(x, y + 1)] = hi
                    t.layer[t.i(x, y)] = hi
                    t.layer[t.i(x + 1, y + 1)] = hi

    def cliff_distance(self):
        t = self.t
        nx, ny = t.nx, t.ny
        dist = [99] * (nx * ny)
        q = collections.deque()
        for y in range(ny):
            for x in range(nx):
                k = t.i(x, y)
                edge = t.ramp[k]
                if not edge:
                    v = t.layer[k]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < nx and 0 <= yy < ny and t.layer[t.i(xx, yy)] != v:
                            edge = True
                            break
                if edge:
                    dist[k] = 0
                    q.append((x, y))
        while q:
            x, y = q.popleft()
            dk = dist[t.i(x, y)]
            if dk >= 10:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < nx and 0 <= yy < ny:
                    kk = t.i(xx, yy)
                    if dist[kk] > dk + 1:
                        dist[kk] = dk + 1
                        q.append((xx, yy))
        return dist

    def paint(self):
        t = self.t
        nx, ny = t.nx, t.ny
        rng = self.rng
        n_dark, n_rough = Noise(51), Noise(53)
        for y in range(ny):
            for x in range(nx):
                k = t.i(x, y)
                cx, cyy = canon(x, y)
                layer = t.layer[k]
                real = self.real(k)
                d = abs(x - river_x(y))
                v = n_dark(cx * 1.3, cyy * 1.3)
                tex = T_GRASS
                if v > 0.35:
                    tex = T_DARK
                elif v < -0.55:
                    tex = T_THICK
                if layer == 2 and n_rough(cx * 0.9, cyy * 0.9) > 0.55:
                    tex = T_GDIRT
                cd = self.cdist[k]
                if cd <= 1 and not t.ramp[k]:
                    tex = T_DIRT if layer == 2 else (T_ROUGH if rng.random() < 0.5 else T_DIRT)
                elif cd == 2 and rng.random() < 0.35:
                    tex = T_GDIRT
                # rocky tops of the rolling hills
                if layer == 2 and t.off[k] > 55 and rng.random() < 0.6:
                    tex = T_ROUGH
                if real < -20:
                    tex = T_SAND
                elif d < 14.5 and layer == 2 and (real < 8 or rng.random() < 0.25):
                    tex = T_GDIRT
                if t.ramp[k]:
                    tex = T_DIRT
                t.tex[k] = tex
                t.cliff[k] = 0 if layer >= 4 else 1
                t.det[k] = rng.choice((0, 0, 4, 8, 12))
        # courtyards and roads (west, mirrored)
        def put(x, y, tex, prob=1.0):
            for (px, py) in ((x, y), rot((x, y))):
                px, py = int(round(px)), int(round(py))
                if not t.inb(px, py):
                    continue
                k = t.i(px, py)
                if t.ramp[k] or self.cdist[k] <= 1 or self.real(k) < -30:
                    continue
                if rng.random() < prob:
                    t.tex[k] = tex
        for cy in CY:
            for y in range(cy - 9, cy + 10):
                for x in range(26 - 9, 26 + 10):
                    dd = math.hypot(x - 26, y - cy)
                    if dd < 6.0:
                        put(x, y, T_DIRT)
                    elif dd < 8.0:
                        put(x, y, T_GDIRT, 0.5)
            # main ramp -> terrace ramp: cobble road; terrace ramp -> river: dirt track
            for x in range(MAIN_EDGE + 3, BAND_EDGE - 1):
                put(x, cy, T_COBBLE, 0.95)
                put(x, cy - 1, T_GDIRT, 0.8)
                put(x, cy + 1, T_GDIRT, 0.8)
            for x in range(BAND_EDGE + 3, int(river_x(cy)) - 9):
                put(x, cy, T_DIRT, 0.85)
                put(x, cy + (1 if rng.random() < 0.5 else -1), T_GDIRT, 0.6)
        # paved plazas around shops
        for (sid, x, y) in self.shops:
            for yy in range(int(y - 3), int(y + 4)):
                for xx in range(int(x - 3), int(x + 4)):
                    k = t.i(xx, yy)
                    if not t.ramp[k] and self.real(k) > -30 and math.hypot(xx - x, yy - y) < 3.6:
                        t.tex[k] = T_STONE if math.hypot(xx - x, yy - y) < 2.4 else T_COBBLE

    # ------------------------------------------------------------------ walkability
    def cell_walkable_terrain(self):
        """per tile cell: True if ground units can stand there (ignores trees/buildings)."""
        t = self.t
        Wc = W
        ok = bytearray(W * H)
        for cy in range(H):
            for cx in range(W):
                c = ((cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1))
                ks = [t.i(x, y) for (x, y) in c]
                if any(t.is_border(x, y) for (x, y) in c):
                    continue
                layers = [t.layer[k] for k in ks]
                if len(set(layers)) > 1 and not all(t.ramp[k] for k in ks):
                    continue
                depth = sum(-89.6 - self.real(k) for k in ks) / 4.0
                if depth >= 50.0:
                    continue
                ok[cy * Wc + cx] = 1
        return ok

    def add_hero_halls(self, sid='n0HL', half=1.5):
        """a Hall of Legends (custom tavern, 12x12 pathing) on flat open ground next to every tavern.
        Runs after the layout is complete: avoids buildings, mines, camps, vaults, decor and town halls;
        trees on the chosen spot (plus a one-cell margin) are cleared.  Returns the number placed."""
        t = self.t
        foot = self.footprint_cells()
        starts = [(wx / 128.0 + t.W / 2.0, wy / 128.0 + t.H / 2.0) for (wx, wy) in self.starts if wx is not None] \
            if self.starts and all(s is not None for s in self.starts) else []
        avoid = ([(m[0], m[1], 6.5) for m in self.mines] + [(c[0], c[1], 5.0) for c in self.camps] +
                 [(v[0], v[1], 6.0) for v in getattr(self, 'vaults', [])] + [(d[1], d[2], 2.5) for d in self.decor] +
                 [(s[0], s[1], 9.0) for s in starts])
        tree_at = collections.Counter((int(tr[1]), int(tr[2])) for tr in self.trees)
        placed = 0
        for (k, tx, ty) in [s for s in self.shops if s[0] == 'ntav']:
            best = None
            for r in (5.5, 6.5, 7.5, 8.5, 9.5, 11.0, 12.5):
                for n in range(24):
                    a = 2.0 * math.pi * n / 24
                    cx = math.floor(tx + r * math.cos(a)) + 0.5
                    cy = math.floor(ty + r * math.sin(a)) + 0.5
                    x0, x1 = int(math.floor(cx - half)), int(math.ceil(cx + half))
                    y0, y1 = int(math.floor(cy - half)), int(math.ceil(cy + half))
                    if x0 < 2 or y0 < 2 or x1 > t.W - 2 or y1 > t.H - 2:
                        continue
                    layers, ok = set(), True
                    for y in range(y0, y1 + 1):
                        for x in range(x0, x1 + 1):
                            kk = t.i(x, y)
                            layers.add(t.layer[kk])
                            if t.ramp[kk] or t.water[kk] is not None or t.is_border(x, y):
                                ok = False
                    if not ok or len(layers) > 1:
                        continue
                    if any((x, y) in foot for y in range(y0 - 1, y1 + 1) for x in range(x0 - 1, x1 + 1)):
                        continue
                    if any((cx - ax) ** 2 + (cy - ay) ** 2 < ar * ar for (ax, ay, ar) in avoid):
                        continue
                    cost = sum(tree_at[(x, y)] for y in range(y0 - 1, y1 + 1) for x in range(x0 - 1, x1 + 1))
                    key = (cost, r)
                    if best is None or key < best[0]:
                        best = (key, cx, cy, (x0, y0, x1, y1))
                if best is not None and best[0][0] == 0:
                    break
            if best is None:
                print('warning: no room for a hero hall near the tavern at (%.1f, %.1f)' % (tx, ty))
                continue
            _, cx, cy, (x0, y0, x1, y1) = best
            clear = {(x, y) for y in range(y0 - 1, y1 + 1) for x in range(x0 - 1, x1 + 1)}
            self.trees = [tr for tr in self.trees if (int(tr[1]), int(tr[2])) not in clear]
            if hasattr(self, 'tree_cells'):
                self.tree_cells = set(self.tree_cells) - clear
            self.shops.append((sid, cx, cy))
            self.foot.append((sid, cx, cy, half))
            foot |= {(x, y) for y in range(y0, y1) for x in range(x0, x1)}
            avoid.append((cx, cy, 4.0))
            placed += 1
        return placed

    def footprint_cells(self):
        s = set()
        for (k, fx, fy, h) in self.foot:
            if k == 'hall' and h > 2.0:
                h = 2.0
            for y in range(int(math.floor(fy - h)), int(math.ceil(fy + h))):
                for x in range(int(math.floor(fx - h)), int(math.ceil(fx + h))):
                    s.add((x, y))
        return s

    # ------------------------------------------------------------------ forests
    def forest_density(self, x, y):
        """x, y canonical (west half)"""
        t = self.t
        for (cx, cy, r) in self.clear:
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                return 0.0
        for (x1, y1, x2, y2, r) in self.paths:
            if min(x1, x2) - r <= x <= max(x1, x2) + r and min(y1, y2) - r <= y <= max(y1, y2) + r:
                return 0.0
        k = t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        layer = t.layer[k]
        if self.real(k) < -40 or t.ramp[k]:
            return 0.0
        cd = self.cdist[k]
        for (rx, ry, d, w) in self.ramps:
            if (x - rx) ** 2 + (y - ry) ** 2 < (w + 6) ** 2:
                return 0.0
        edge = min(x, y, H - y)
        if edge < MARGIN + 12:
            return 1.0
        mid = min(MIDS, key=lambda m: abs(y - m))
        if layer >= 4:
            if x < 15:
                return 1.0
            if 1 <= cd <= 7 and abs(y - min(CY, key=lambda c: abs(y - c))) > 6:
                return 0.95
            if 1 <= cd <= 4:
                return 0.9
            return 0.0
        if layer == 3 and x <= BAND_EDGE + 6:
            row = min(CY, key=lambda c: abs(y - c))
            if row in FLAT_ROWS and x < MAIN_EDGE + 2 and abs(y - row) <= MAIN_HY + 1:
                return 0.0                                       # a flat base: open ground
            if x < MAIN_EDGE + 2 and cd >= 1:
                return 1.0                                       # woods between the mains
            if abs(y - mid) < 11.0 and x >= MAIN_EDGE + 3:
                return 0.95 if self.nz2(x * 1.6, y * 1.6) > -0.45 else 0.0
            if 1 <= cd <= 3 and self.nz1(x * 2.7, y * 2.7) > -0.25:
                return 0.8
            if abs(y - min(CY, key=lambda c: abs(y - c))) > 3.5 and self.nz3(x * 1.9, y * 1.9) > -0.5:
                return 0.9
            return 0.0
        if layer == 3:                                           # hill tops: a few trees at the back
            return 0.5 if 1 <= cd <= 2 and self.nz1(x * 3, y * 3) > 0.0 else 0.0
        # lowland
        row = min(CY, key=lambda c: abs(y - c))
        if abs(y - row) < 4.0:
            return 0.0
        for m in HILL_MIDS:
            if rrect(x, y, HILL_CX, m, HILL_HX, HILL_HY, 3.0) < 2.5:
                return 0.0
        if abs(x - river_x(y)) < 13.5:
            return 0.0
        if cd <= 1:
            return 0.0
        v = self.nz3(x * 1.7, y * 1.7)
        if v > GROVE_HI:
            return 0.95
        if v > GROVE_LO:
            return 0.55
        return 0.0

    def place_forest(self):
        t = self.t
        rng = self.rng
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        ids = ['LTlt', 'LTlt', 'LTlt', 'VTlt', 'LTlt', 'VTlt']
        west = {}
        for iy in range(MARGIN - 3, H - MARGIN + 3):
            for ix in range(MARGIN - 3, W // 2 - 8):
                x, y = ix + 0.5, iy + 0.5
                if (ix, iy) in foot:
                    continue
                dens = self.forest_density(x, y)
                if dens <= 0 or (dens < 1.0 and rng.random() > dens):
                    continue
                lay = [t.layer[t.i(ix + a, iy + b)] for a in (0, 1) for b in (0, 1)]
                if len(set(lay)) > 1:
                    continue
                if any(t.water[t.i(ix + a, iy + b)] is not None for a in (0, 1) for b in (0, 1)):
                    continue
                west[(ix, iy)] = True
        cells = set(west)
        cells |= {(W - 1 - x, H - 1 - y) for (x, y) in west}
        cells -= foot
        # --- keep only trees a worker can reach: depth through the forest <= 4 from open, reachable ground
        reach = self.reachable(walk, cells, foot)
        depth = {}
        q = collections.deque()
        for c in cells:
            x, y = c
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if reach[(y + dy) * W + x + dx] if 0 <= x + dx < W and 0 <= y + dy < H else False:
                    depth[c] = 1
                    q.append(c)
                    break
        while q:
            c = q.popleft()
            dc = depth[c]
            x, y = c
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in cells and n not in depth:
                    depth[n] = dc + 1
                    q.append(n)
        keep = sorted(c for c in cells if depth.get(c, 99) <= MAX_DEPTH)
        self.tree_cells = set(keep)
        for (ix, iy) in keep:
            # mirrored cells get mirrored jitter so the two halves look alike
            jx, jy = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)
            x, y = ix + 0.5 + jx, iy + 0.5 + jy
            fall = self.nz3(canon(x, y)[0] * 0.6 + 40, canon(x, y)[1] * 0.6) > 0.55 and rng.random() < 0.85
            tid = 'FTtw' if fall else rng.choice(ids)
            self.trees.append((tid, x, y, self.height_at(x, y), rng.uniform(0.9, 1.3), rng.randint(0, 9)))
        for (cx, cy) in keep:
            for a in (0, 1):
                for b in (0, 1):
                    k = t.i(cx + a, cy + b)
                    if t.tex[k] in (T_GRASS, T_THICK) and rng.random() < 0.7:
                        t.tex[k] = T_DARK

    def reachable(self, walk, trees, foot):
        """cells reachable on foot from start 1 with the given trees and buildings in place"""
        sx, sy = self.starts[0]
        s = (int(sx / 128 + W / 2) + 3, int(sy / 128 + H / 2))
        seen = bytearray(W * H)
        q = collections.deque([s])
        seen[s[1] * W + s[0]] = 1
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H:
                    i = yy * W + xx
                    if not seen[i] and walk[i] and (xx, yy) not in trees and (xx, yy) not in foot:
                        seen[i] = 1
                        q.append((xx, yy))
        return seen

    def base_fronts(self):
        """[(hall point, a point in front of the base)] for every base the melee AI may start in"""
        out = []
        for s in getattr(self, 'sites', []):
            front = s.get('mouth') or (s['c'][0] + s['d'][0] * 15, s['c'][1] + s['d'][1] * 15)
            out += list(zip(self.point_images(*s['hall']), self.point_images(*front)))
        if not out:
            for (wx, wy) in self.starts:
                hx, hy = wx / 128.0 + W / 2.0, wy / 128.0 + H / 2.0
                out.append(((hx, hy), (hx + (15 if hx < W / 2.0 else -15), hy)))
        return out

    def ensure_base_lumber(self, want=45, passes=((0.3, 7.0, 12.5, 45), (0.65, 6.0, 14.0, 45), (0.9, 6.0, 14.0, 30))):
        """The melee AI only cuts trees close to its town hall: make sure every base has a belt of trees behind and
        beside the hall (never in front of it, never next to a building, a ramp, a trail or water)."""
        t = self.t
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        tree_xy = [(tr[1], tr[2]) for tr in self.trees]
        have = {(int(x), int(y)) for (x, y) in tree_xy} | set(getattr(self, 'tree_cells', set()))   # incl. ruins
        lanes = list(getattr(self, 'paths', []))
        # the real crossings only: stone bridges (sky) or shallow fords (crown, four realms), plus a margin
        links = [(b[0], b[1], b[2], b[3], 4.5) for b in (getattr(self, 'bridges', None) or getattr(self, 'fords', None) or [])]

        def seg(x, y, x1, y1, x2, y2):
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
            return math.hypot(x - (x1 + u * vx), y - (y1 + u * vy))

        def blocked(ix, iy, layer):
            if not (MARGIN + 2 <= ix < W - MARGIN - 2 and MARGIN + 2 <= iy < H - MARGIN - 2):
                return True
            if (ix, iy) in have or (ix, iy) in foot or not walk[iy * W + ix]:
                return True
            for a in (0, 1):
                for b in (0, 1):
                    k = t.i(ix + a, iy + b)
                    if t.layer[k] != layer or t.ramp[k] or t.water[k] is not None:
                        return True
            x, y = ix + 0.5, iy + 0.5
            for (k_, fx, fy, h) in self.foot:
                if max(abs(x - fx), abs(y - fy)) - h < 2.5:
                    return True
            for (rx, ry, d, w) in self.ramps:
                if (x - rx) ** 2 + (y - ry) ** 2 < (w + 5) ** 2:
                    return True
            if layer >= 3:
                return False                 # on a plateau top no trail passes (only the ramp, excluded above)
            for (x1, y1, x2, y2, r) in lanes + links:
                for (px, py) in self.point_images(x, y):
                    if seg(px, py, x1, y1, x2, y2) < r + 0.5:
                        return True
            return False

        added = 0
        rng = random.Random(4321)
        for (max_dot, rmin, rmax, need) in passes:
          # new trees only on ground a worker can reach now (so none ends up deep inside a sealed wood)
          reach = self.reachable(walk, have, foot)
          for (hall, front) in self.base_fronts():
            hx, hy = hall
            layer = t.layer[t.i(int(round(hx)), int(round(hy)))]
            near = sum(1 for (x, y) in tree_xy if (x - hx) ** 2 + (y - hy) ** 2 < 12.5 * 12.5)
            if near >= need:
                continue
            fx, fy = front[0] - hx, front[1] - hy
            fl = math.hypot(fx, fy) or 1.0
            fx, fy = fx / fl, fy / fl
            cands = []
            for iy in range(int(hy - rmax) - 1, int(hy + rmax) + 2):
                for ix in range(int(hx - rmax) - 1, int(hx + rmax) + 2):
                    x, y = ix + 0.5, iy + 0.5
                    r = math.hypot(x - hx, y - hy)
                    if not (rmin <= r <= rmax):
                        continue
                    dot = ((x - hx) * fx + (y - hy) * fy) / r
                    if dot > max_dot:                # keep the front of the base open
                        continue
                    if not reach[iy * W + ix] or blocked(ix, iy, layer):
                        continue
                    cands.append((abs(r - 10.0) + 3.0 * dot, ix, iy))
            cands.sort()
            for (_, ix, iy) in cands[:want - near]:
                x, y = ix + 0.5 + rng.uniform(-0.2, 0.2), iy + 0.5 + rng.uniform(-0.2, 0.2)
                tpl = min(self.trees, key=lambda tr: (tr[1] - x) ** 2 + (tr[2] - y) ** 2) if self.trees else None
                tid, var = (tpl[0], tpl[5]) if tpl else ('LTlt', 0)
                self.trees.append((tid, x, y, self.height_at(x, y), rng.uniform(0.9, 1.2), var))
                have.add((ix, iy))
                tree_xy.append((x, y))
                added += 1
        self.tree_cells = set(getattr(self, 'tree_cells', set())) | have
        self.lumber_added = added

    def trim_deep_trees(self):
        """drop trees that ended up more than MAX_DEPTH trees away from walkable ground (after extra belts were planted)"""
        limit = getattr(self, 'MAX_DEPTH', MAX_DEPTH)
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        cells = set(self.tree_cells)
        reach = self.reachable(walk, cells, foot)
        depth = {}
        q = collections.deque()
        for c in cells:
            x, y = c
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and reach[yy * W + xx]:
                    depth[c] = 1
                    q.append(c)
                    break
        while q:
            c = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + dx, c[1] + dy)
                if n in cells and n not in depth:
                    depth[n] = depth[c] + 1
                    q.append(n)
        deep = {c for c in cells if depth.get(c, 99) > limit}
        deep = {d for c in deep for d in self.cell_images(*c)} & cells
        trees_before = len(self.trees)
        self.trees = [tr for tr in self.trees if (int(tr[1]), int(tr[2])) not in deep]
        self.tree_cells = cells - {c for c in deep}
        self.trimmed = trees_before - len(self.trees)

    def vault_forbidden(self, x, y, trail_gap=9.0):
        """no vault on a trail, bridge, ford or river lane (map specific hook)"""
        def seg(px, py, x1, y1, x2, y2):
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / L2))
            return math.hypot(px - (x1 + u * vx), py - (y1 + u * vy))
        lanes = [p[:4] + (trail_gap,) for p in getattr(self, 'paths', [])]
        lanes += [b[:4] + (9.0,) for b in (getattr(self, 'bridges', None) or getattr(self, 'fords', None) or [])]
        for (px, py) in self.point_images(x, y):
            for (x1, y1, x2, y2, gap) in lanes:
                if seg(px, py, x1, y1, x2, y2) < gap:
                    return True
        if getattr(self, 'is_great_river', False) and abs(x - river_x(y)) < 22:
            return True
        return False

    def place_vaults(self, total=4):
        """Ancient vaults in hidden corners: far from every base, away from mines / shops / trails, near the map edge,
        on reachable open ground; the trees around each vault are cleared (radius 6.5)."""
        t = self.t
        n_img = len(self.point_images(1.0, 2.0))
        per = max(1, total // n_img)
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        reach = self.reachable(walk, self.tree_cells, foot)
        halls = [h for (h, f) in self.base_fronts()]
        others = [(f[1], f[2]) for f in self.foot]
        chosen = []
        # (min distance to a base, to a building, between vaults, max distance to the map edge) - relaxed step by step
        for (min_h, min_f, min_v, max_edge, trail_gap) in ((34, 18, 45, 32, 9.0), (28, 14, 38, 42, 5.0), (25, 12, 32, 60, 3.0), (24, 10, 30, 90, 2.0)):
            while len(chosen) < per:
                best = None
                for iy in range(MARGIN + 8, H - MARGIN - 8, 2):
                    for ix in range(MARGIN + 8, W - MARGIN - 8, 2):
                        x, y = ix + 0.5, iy + 0.5
                        if not self.canonical(x, y):
                            continue
                        edge = min(x, y, W - x, H - y)
                        if edge > max_edge:
                            continue
                        if not all(reach[(iy + b) * W + ix + a] for a in (-1, 0, 1) for b in (-1, 0, 1)):
                            continue
                        k = t.i(ix, iy)
                        if t.ramp[k] or self.real(k) < -20 or self.cdist[k] < 3:
                            continue
                        dh = min(math.hypot(x - a, y - b) for (a, b) in halls)
                        if dh < min_h:
                            continue
                        df = min(math.hypot(x - a, y - b) for (a, b) in others)
                        if df < min_f:
                            continue
                        imgs = [q for c in chosen for q in self.point_images(*c)] + self.point_images(x, y)[1:]
                        if imgs and min(math.hypot(x - a, y - b) for (a, b) in imgs) < min_v:
                            continue
                        if self.vault_forbidden(x, y, trail_gap):
                            continue
                        score = dh + 0.5 * min(df, 40) - 0.4 * edge
                        if best is None or score > best[0]:
                            best = (score, x, y)
                if best is None:
                    break
                chosen.append((best[1], best[2]))
        self.vaults = [q for c in chosen for q in self.point_images(*c)]
        drop = set()
        for (vx, vy) in self.vaults:
            for iy in range(int(vy - 7), int(vy + 8)):
                for ix in range(int(vx - 7), int(vx + 8)):
                    if math.hypot(ix + 0.5 - vx, iy + 0.5 - vy) < 6.5:
                        drop.add((ix, iy))
        self.trees = [tr for tr in self.trees if (int(tr[1]), int(tr[2])) not in drop]
        self.tree_cells = set(self.tree_cells) - drop
        for (vx, vy) in chosen:
            self.clear.append((vx, vy, 7.0))

    def carve_access(self):
        """Every mine, shop and base must be reachable on foot with the trees in place: for any that is cut off,
        cut a 3-cell wide lane through the trees along the shortest way to the reachable area."""
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        targets = [(m[0], m[1]) for m in self.mines] + [(s[1], s[2]) for s in self.shops]
        targets += [(wx / 128.0 + W / 2.0, wy / 128.0 + H / 2.0) for (wx, wy) in self.starts if wx is not None]
        for s in getattr(self, 'sites', []):
            targets += self.point_images(*s['hall'])
        targets += list(getattr(self, 'vaults', []))
        removed = set()
        for rnd in range(4):
            trees = self.tree_cells - removed
            reach = self.reachable(walk, trees, foot)
            cut = False
            for (tx, ty) in targets:
                ix, iy = int(tx), int(ty)
                near = [(ix + dx, iy + dy) for dx in range(-4, 5) for dy in range(-4, 5)
                        if 0 <= ix + dx < W and 0 <= iy + dy < H]
                if any(reach[y * W + x] for (x, y) in near):
                    continue
                # BFS from the target through walkable cells (trees allowed) to the reachable area
                start = [(x, y) for (x, y) in near if walk[y * W + x] and (x, y) not in foot]
                prev = {c: None for c in start}
                q = collections.deque(start)
                hit = None
                while q:
                    c = q.popleft()
                    if reach[c[1] * W + c[0]]:
                        hit = c
                        break
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        n = (c[0] + dx, c[1] + dy)
                        if 0 <= n[0] < W and 0 <= n[1] < H and n not in prev and walk[n[1] * W + n[0]] and n not in foot:
                            prev[n] = c
                            q.append(n)
                c = hit
                while c is not None:
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            removed.add((c[0] + dx, c[1] + dy))
                    c = prev[c]
                cut = True
            if not cut:
                break
        # keep the map symmetric
        removed = {c for (x, y) in removed for c in self.cell_images(x, y)}
        removed &= self.tree_cells
        if removed:
            self.tree_cells -= removed
            self.trees = [tr for tr in self.trees if (int(tr[1]), int(tr[2])) not in removed]
        self.carved = len(removed)

    # ------------------------------------------------------------------ creep camps (all maps)
    def canonical(self, x, y):
        return x < W / 2.0 or (x == W / 2.0 and y <= H / 2.0)

    # symmetry hooks (point symmetry here; the four-corner map overrides them with 90 degree rotations)
    def point_images(self, x, y):
        return [(x, y), (W - x, H - y)]

    def cell_images(self, x, y):
        return [(x, y), (W - 1 - x, H - 1 - y)]

    def camp_table_at(self, x, y):
        return self.camp_tables

    @staticmethod
    def gold_level(gold):
        for lim, lvl in ((17000, 2), (23000, 3), (28000, 4), (36000, 5), (46000, 6)):
            if gold <= lim:
                return lvl
        return 7

    # ------------------------------------------------------------------ mines, fountains, way gates (all maps)
    NATURAL_SHARE = 0.5         # a base's natural expansion keeps this share of the gold it was generated with
    FOUNTAINS_PER_KIND = 4      # the map gets as many Fountains of Health as Fountains of Mana: at least this many each
    GATE_FRACS = (0.55, 0.5, 0.6, 0.45, 0.65, 0.4, 0.7, 0.35, 0.75, 0.3, 0.8)   # gate spot: share of the way to the edge

    def rebalance_mines(self):
        """Gold of the base expansions.
        2026-11-30 (user: 'too much gold, nobody fights over mines'): every base kept only its main mine, a third of the
        'natural' expansions became Fountains of Mana and the rest were removed.
        2026-12-02 (user: 'that made the gold uneven'): a third of the bases then had a fountain at the door, the others
        nothing, and the gold left on the map sat in a few places. Now EVERY base has its main mine and its natural
        expansion again, the natural with NATURAL_SHARE of its old gold, so all bases are equal and the contested mines
        (hills, treasure, front, centre, free base sites) are still worth fighting for. Fountains go on neutral ground
        (balance_fountains)."""
        self.mines = [(x, y, int(round(a * self.NATURAL_SHARE / 500.0)) * 500, t) if t == 'natural' else (x, y, a, t)
                      for (x, y, a, t) in self.mines]
        self.mine_rebalance = sum(1 for m in self.mines if m[3] == 'natural')

    def _ground(self):
        """(walkable cells, building cells, tree cells, cells reachable on foot) of the layout as it is now"""
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        trees = set(getattr(self, 'tree_cells', set()))
        return walk, foot, trees, self.reachable(walk, trees, foot)

    def _patch_ok(self, ix, iy, r, walk, foot, trees, reach):
        """None unless the (2r+1)^2 cells around (ix, iy) are one flat, dry, building-free patch next to ground that can
        be reached on foot; else the number of trees on it (they get cleared)"""
        t = self.t
        Wm, Hm = t.W, t.H
        if not (MARGIN + 3 + r <= ix < Wm - MARGIN - 3 - r and MARGIN + 3 + r <= iy < Hm - MARGIN - 3 - r):
            return None
        layers = set()
        n = 0
        for y in range(iy - r, iy + r + 1):
            for x in range(ix - r, ix + r + 1):
                if not walk[y * Wm + x] or (x, y) in foot:
                    return None
                for (a, b) in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    k = t.i(x + a, y + b)
                    if t.ramp[k] or t.water[k] is not None:
                        return None
                    layers.add(t.layer[k])
                n += (x, y) in trees
        if len(layers) > 1:
            return None
        if not any(reach[(iy + b) * Wm + ix + a] for a in range(-r - 1, r + 2) for b in range(-r - 1, r + 2)):
            return None
        return n

    def _near_trail(self, x, y, gap):
        def seg(px, py, x1, y1, x2, y2):
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / L2))
            return math.hypot(px - (x1 + u * vx), py - (y1 + u * vy))
        lanes = [p[:4] for p in getattr(self, 'paths', [])]
        lanes += [b[:4] for b in (getattr(self, 'bridges', None) or getattr(self, 'fords', None) or [])]
        return any(seg(px, py, *ln) < gap for (px, py) in self.point_images(x, y) for ln in lanes)

    def _clear_trees(self, x, y, r):
        drop = {(ix, iy) for iy in range(int(y - r) - 1, int(y + r) + 2) for ix in range(int(x - r) - 1, int(x + r) + 2)
                if math.hypot(ix + 0.5 - x, iy + 0.5 - y) < r}
        self.trees = [tr for tr in self.trees if (int(tr[1]), int(tr[2])) not in drop]
        self.tree_cells = set(getattr(self, 'tree_cells', set())) - drop

    def balance_fountains(self):
        """2026-12-02, user: 'as many Fountains of Health as Fountains of Mana'. The map keeps the fountains it was laid
        out with; new ones go on neutral ground - 20 to 55 cells from the nearest base (never at a base), away from
        mines, buildings, trails and the other fountains - until both kinds number max(FOUNTAINS_PER_KIND, the larger
        count), rounded up to whole mirrored sets. They get the usual guard camp (plan_creeps)."""
        n_img = len(self.point_images(1.0, 2.0))
        have = {k: sum(1 for s in self.shops if s[0] == k) for k in ('nmoo', 'nfoh')}
        target = max(self.FOUNTAINS_PER_KIND, have['nmoo'], have['nfoh'])
        target = -(-target // n_img) * n_img
        need = {k: max(0, target - v) // n_img for k, v in have.items()}
        order = []
        while need['nmoo'] or need['nfoh']:
            for k in ('nfoh', 'nmoo'):
                if need[k]:
                    order.append(k)
                    need[k] -= 1
        walk, foot, trees, reach = self._ground()
        halls = [h for (h, f) in self.base_fronts()]
        mines = [(m[0], m[1]) for m in self.mines]
        vaults = list(getattr(self, 'vaults', []))
        taken = [(s[1], s[2]) for s in self.shops if s[0] in ('nmoo', 'nfoh')]
        added = []
        for kind in order:
            others = [(f[1], f[2]) for f in self.foot]
            best = None
            for iy in range(MARGIN + 6, H - MARGIN - 6, 2):
                for ix in range(MARGIN + 6, W - MARGIN - 6, 2):
                    x, y = ix + 0.5, iy + 0.5
                    if not self.canonical(x, y):
                        continue
                    dh = min(math.hypot(x - a, y - b) for (a, b) in halls)
                    if dh < 20 or dh > 55:
                        continue
                    if min(math.hypot(x - a, y - b) for (a, b) in mines) < 9:
                        continue
                    if min(math.hypot(x - a, y - b) for (a, b) in others) < 7:
                        continue
                    if vaults and min(math.hypot(x - a, y - b) for (a, b) in vaults) < 9:
                        continue
                    if self._near_trail(x, y, 3.0):
                        continue
                    imgs = self.point_images(x, y)
                    near = [math.hypot(p - a, q - b) for (p, q) in imgs for (a, b) in taken]
                    near += [math.hypot(imgs[0][0] - p, imgs[0][1] - q) for (p, q) in imgs[1:]]
                    dt = min(near) if near else 99.0
                    if dt < 24:
                        continue
                    if any(self._patch_ok(int(p), int(q), 2, walk, foot, trees, reach) != 0 for (p, q) in imgs):
                        continue                                  # not open ground, or trees on it
                    score = min(dt, 50.0) + 0.2 * min(dh, 40.0) - 0.35 * math.hypot(x - W / 2.0, y - H / 2.0)
                    if best is None or score > best[0]:
                        best = (score, x, y)
            if best is None:
                print('warning: no room for another %s' % kind)
                continue
            for (p, q) in self.point_images(best[1], best[2]):
                self.shops.append((kind, p, q))
                self.foot.append((kind, p, q, 1.5))
                taken.append((p, q))
                added.append((kind, p, q))
            foot = self.footprint_cells()
        self.fountains_added = added

    def place_gates(self):
        """2026-12-02, user: 'the maps are wide - at least 4 Way Gates (north, south, east, west) and one in the middle;
        the four always lead to the opposite one, the middle one anywhere' (learned from Blizzard's Icecrown Glacier).
        As there: N and S stand on the vertical axis through the centre, E and W on the horizontal one, about half way to
        the edge, mirrored like the rest of the map, and each gate leads to the spot of the opposite gate. The middle
        gate stands as close to the centre as open ground allows. self.gates = [N, E, S, W, middle]; the script
        (CreateNeutralPassiveBuildings, WG_Shuffle) makes them and keeps re-aiming the middle gate at a random one of
        the four."""
        walk, foot, trees, reach = self._ground()
        halls = [h for (h, f) in self.base_fronts()]
        mines = [(m[0], m[1]) for m in self.mines]
        vaults = list(getattr(self, 'vaults', []))
        others = [(f[1], f[2]) for f in self.foot]
        cx, cy = W / 2.0, H / 2.0
        n_img = len(self.point_images(1.0, 2.0))
        chosen = []

        def cost(x, y):
            n = self._patch_ok(int(x), int(y), 3, walk, foot, trees, reach)
            if n is None:
                return None
            if self._near_trail(x, y, 5.0):
                n += 25                     # a gate must not stand in a lane, on a bridge or a ford
            if getattr(self, 'is_great_river', False) and abs(x - river_x(y)) < 18:
                return None                 # nor on the Great River's land bridges
            if min(math.hypot(x - a, y - b) for (a, b) in halls) < 24:            # neutral ground, not at somebody's door
                return None
            if min(math.hypot(x - a, y - b) for (a, b) in mines) < 9:
                return None
            if min(math.hypot(x - a, y - b) for (a, b) in others) < 6:
                return None
            if vaults and min(math.hypot(x - a, y - b) for (a, b) in vaults) < 9:
                return None
            if chosen and min(math.hypot(x - a, y - b) for (a, b) in chosen) < 30:
                return None
            return n

        def search(tx, ty, rad, mirrored=True, min_centre=0.0):
            best = None
            for iy in range(int(ty) - rad, int(ty) + rad + 1):
                for ix in range(int(tx) - rad, int(tx) + rad + 1):
                    x, y = ix + 0.5, iy + 0.5
                    if math.hypot(x - cx, y - cy) < min_centre:
                        continue
                    c = cost(x, y)
                    if c is None:
                        continue
                    if mirrored:
                        cs = [cost(p, q) for (p, q) in self.point_images(x, y)[1:]]
                        if any(v is None for v in cs):
                            continue
                        c += sum(cs)
                    key = 4.0 * c + math.hypot(x - tx, y - ty)
                    if best is None or key < best[0]:
                        best = (key, x, y)
            return (best[1], best[2]) if best else None

        def axis(dx, dy):
            # off the axis only when it is water / cliffs / buildings there (Great River, Four Realms); never close to
            # the centre, which belongs to the middle gate
            for rad in (10, 22, 36):
                for f in self.GATE_FRACS:
                    g = search(cx + dx * f * (W / 2.0 - MARGIN), cy + dy * f * (H / 2.0 - MARGIN), rad,
                               min_centre=0.35 * (W / 2.0 - MARGIN))
                    if g:
                        return g
            raise SystemExit('no room for a way gate on the %s axis' % ('north' if dy else 'east'))

        north = axis(0, 1)
        if n_img == 4:                      # four-fold maps: the gate and its three rotations
            imgs = self.point_images(*north)
            n_ = max(imgs, key=lambda p: p[1])
            e_ = max(imgs, key=lambda p: p[0])
            s_ = min(imgs, key=lambda p: p[1])
            w_ = min(imgs, key=lambda p: p[0])
        else:
            n_, s_ = north, self.point_images(*north)[1]
            chosen += [n_, s_]
            east = axis(1, 0)
            e_, w_ = east, self.point_images(*east)[1]
        chosen = [n_, e_, s_, w_]
        mid = search(cx, cy, 30, mirrored=False)
        if mid is None:
            raise SystemExit('no room for the middle way gate')
        self.gates = [n_, e_, s_, w_, mid]
        for (x, y) in self.gates:
            self._clear_trees(x, y, 3.5)
            self.foot.append(('nwgt', x, y, 1.5))
            self.clear.append((x, y, 4.5))

    def double_trees(self):
        """2026-12-02, user: 'double the trees, the maps are short of lumber'. Every tree gets a twin on the other side of
        its own 128 x 128 cell (the two stand at least ~45 units apart), so the lumber doubles while the forests keep
        their shape: no path, base, ramp or mine is closer to a tree cell than before. Mirrored trees get mirrored twins.
        Runs last (variants.make), after everything that clears trees."""
        twins = []
        for (tid, x, y, z, sc, var) in self.trees:
            ix, iy = int(math.floor(x)), int(math.floor(y))
            jx, jy = x - ix - 0.5, y - iy - 0.5
            sx = 1.0 if jx >= 0 else -1.0
            sy = 1.0 if jy >= 0 else -1.0
            nx = ix + 0.5 - sx * max(abs(jx), 0.18)
            ny = iy + 0.5 - sy * max(abs(jy), 0.18)
            twins.append((tid, nx, ny, self.height_at(nx, ny), sc * 0.95, var))
        self.trees += twins
        self.trees_doubled = len(twins)

    def plan_creeps(self):
        """Rebuild every creep camp from the map content (after the forests are known):
           - every gold mine is guarded; the camp level follows the gold, two mines close together share one bigger camp
           - a medium camp next to every shop and every pond / lake
           - small camps (level 1-2) spread over the remaining open ground for early levelling
           Player start mines are not guarded; base-site mines get a guard next to the town hall spot, which the
           script removes when somebody spawns there."""
        self.rebalance_mines()
        self.balance_fountains()
        self.place_gates()
        rng = random.Random(7700 + len(self.mines))
        T = self.camp_tables
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        reach = self.reachable(walk, getattr(self, 'tree_cells', set()), foot)
        camps = []

        def room(x, y):
            ix, iy = int(x), int(y)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    xx, yy = ix + dx, iy + dy
                    if not (MARGIN + 3 <= xx < W - MARGIN - 3 and MARGIN + 3 <= yy < H - MARGIN - 3):
                        return False
                    if not reach[yy * W + xx] or self.t.ramp[self.t.i(xx, yy)]:
                        return False
            return True

        def ok(x, y, gap=3.0, mirror=True):
            if not room(x, y):
                return False
            if mirror and any(math.hypot(x - a, y - b) < 10 for (a, b) in self.point_images(x, y)[1:]):
                return False
            for (k, fx, fy, h) in self.foot:
                if max(abs(x - fx), abs(y - fy)) - h < gap:
                    return False
            for (cx, cy, lvl, u) in camps:
                if math.hypot(x - cx, y - cy) < 7.5:
                    return False
            for (vx, vy) in getattr(self, 'vaults', []):
                if math.hypot(x - vx, y - vy) < 11:
                    return False
            return True

        def spot(cx, cy, rmin, rmax, near=None, near_max=None, mirror=True, gap=3.0):
            best = None
            r = rmin
            while r <= rmax:
                for k in range(32):
                    a = k * math.pi / 16
                    x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
                    if near is not None and math.hypot(x - near[0], y - near[1]) > near_max:
                        continue
                    if not ok(x, y, gap, mirror=mirror):
                        continue
                    score = r + (0.0 if near is None else 0.3 * math.hypot(x - near[0], y - near[1]))
                    if best is None or score < best[0]:
                        best = (score, x, y)
                if best is not None:
                    return best[1], best[2]
                r += 0.5
            return None

        def put(x, y, lvl, mirror=True):
            pick = rng.random()
            for (ix, iy) in (self.point_images(x, y) if mirror else [(x, y)]):
                table = self.camp_table_at(ix, iy)[lvl]
                camps.append((ix, iy, lvl, table[int(pick * len(table)) % len(table)]))

        halls = []
        for s in getattr(self, 'sites', []):
            halls += self.point_images(*s['hall'])
        # ---- 1. gold mines (clusters of mines closer than 14 cells share one camp)
        mines = [m for m in self.mines if m[3] != 'main' and (self.canonical(m[0], m[1]) or m[3] == 'center')]
        mines = [m for m in mines if not (m[3] == 'center' and m[0] > W / 2.0 + 0.1)]
        groups = []
        for m in mines:
            for g in groups:
                if any(math.hypot(m[0] - q[0], m[1] - q[1]) < 14 for q in g) and m[3] != 'site' and all(q[3] != 'site' for q in g):
                    g.append(m)
                    break
            else:
                groups.append([m])
        groups.sort(key=lambda g: -sum(q[2] for q in g))
        for g in groups:
            gold = sum(q[2] for q in g)
            lvl = self.gold_level(gold)
            gx = sum(q[0] for q in g) / len(g)
            gy = sum(q[1] for q in g) / len(g)
            centre = any(q[3] == 'center' for q in g)
            if centre:
                for _ in range(2):
                    p = spot(gx, gy, 4.5, 12, mirror=False)
                    if p:
                        put(p[0], p[1], 7, mirror=False)
                    p = spot(gx, gy, 4.5, 12, mirror=False)
                    if p:
                        put(p[0], p[1], 6, mirror=False)
                continue
            near, near_max = None, None
            if g[0][3] == 'site' and halls:
                near = min(halls, key=lambda h: math.hypot(h[0] - gx, h[1] - gy))
                near_max = 8.0                       # inside the radius the spawn clean-up removes
            p = spot(gx, gy, 3.5 + 2.0 * (len(g) > 1), 11, near, near_max)
            if p is None:                            # crowded spot: look further out, allow a tighter fit
                p = spot(gx, gy, 3.0, 17, near, 9.5 if near else None, gap=2.0)
            if p:
                put(p[0], p[1], lvl)
        # ---- 2. shops: a medium camp unless a mine camp already stands next to the shop
        for (sid, x, y) in self.shops:
            if not self.canonical(x, y) or math.hypot(x - W / 2.0, y - H / 2.0) < 24:
                continue
            if any(math.hypot(x - c[0], y - c[1]) < 11 for c in camps):
                continue
            p = spot(x, y, 5.0, 11)
            if p:
                put(p[0], p[1], 3)
        # ---- 3. ponds and lakes
        for (px, py, rad) in getattr(self, 'ponds', []):
            if not self.canonical(px, py):
                continue
            p = spot(px, py, rad + 3.0, rad + 9.0)
            if p:
                put(p[0], p[1], 3)
        # ---- 4. small camps on the remaining open ground
        for n in range(9):
            best = None
            for y in range(MARGIN + 8, H - MARGIN - 8, 3):
                for x in range(MARGIN + 8, W - MARGIN - 8, 3):
                    if not self.canonical(x, y) or not ok(x, y, 4.0):
                        continue
                    d = min([math.hypot(x - c[0], y - c[1]) for c in camps] +
                            [math.hypot(x - f[1], y - f[2]) for f in self.foot] + [99])
                    if best is None or d > best[0]:
                        best = (d, x, y)
            if best is None or best[0] < 18:
                break
            _, x, y = best
            dh = min([math.hypot(x - a, y - b) for (a, b) in halls] +
                     [math.hypot(x - (sx / 128.0 + W / 2.0), y - (sy / 128.0 + H / 2.0)) for (sx, sy) in self.starts if sx is not None] + [99])
            put(float(x), float(y), 1 if dh < 40 else 2)
        self.camps = camps
        for (x, y, lvl, u) in camps:
            self.clear.append((x, y, 3.0))

    # ------------------------------------------------------------------ decoration
    def place_decor(self):
        t = self.t
        rng = self.rng
        dec = self.decor
        tc = self.tree_cells
        foot = self.footprint_cells()

        def ok_flat(px, py, margin=0):
            ix, iy = int(px), int(py)
            if not (MARGIN + 1 < ix < W - MARGIN - 2 and MARGIN + 1 < iy < H - MARGIN - 2):
                return False
            k = t.i(ix, iy)
            if t.water[k] is not None or t.ramp[k]:
                return False
            lay = [t.layer[t.i(ix + a, iy + b)] for a in (0, 1) for b in (0, 1)]
            if len(set(lay)) != 1 or (ix, iy) in tc:
                return False
            for a in range(-margin, margin + 1):
                for b in range(-margin, margin + 1):
                    if (ix + a, iy + b) in foot:
                        return False
            return True

        for _ in range(6500):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py):
                continue
            if rng.random() < 0.55:
                dec.append(('ZPfw', px, py, self.height_at(px, py), rng.uniform(0.8, 1.3), rng.randint(0, 4), rng.uniform(0, 6.28)))
            else:
                dec.append(('ZPsh', px, py, self.height_at(px, py), rng.uniform(0.8, 1.3), rng.randint(0, 2), rng.uniform(0, 6.28)))
        for y in range(MARGIN, H - MARGIN):
            xc = river_x(y)
            for s in (-1, 1):
                for _ in range(2):
                    px, py = xc + s * rng.uniform(4.0, 11.0), y + rng.random()
                    k = t.i(int(px), int(py))
                    real = self.real(k)
                    if real < -120 and rng.random() < 0.18:
                        dec.append(('LPfp', px, py, -89.6, rng.uniform(0.8, 1.2), rng.randint(0, 2), rng.uniform(0, 6.28)))
                    elif -100 < real < -50 and rng.random() < 0.6:
                        dec.append(('LPrs', px, py, self.height_at(px, py), rng.uniform(0.8, 1.2), rng.randint(0, 3), rng.uniform(0, 6.28)))
                    elif -50 <= real < -10 and rng.random() < 0.25:
                        dec.append(('APct', px, py, self.height_at(px, py), rng.uniform(0.8, 1.2), 0, rng.uniform(0, 6.28)))
        for (rx, ry, d, w) in self.ramps:
            for off in (-(w + 1.5), (w + 1.5)):
                px, py = rx, ry + off
                if ok_flat(px, py):
                    dec.append(('LOlp', px, py, self.height_at(px, py), 1.0, rng.randint(0, 1), 0.0))
        # boulders on the rolling hills (pathing blockers: keep away from lanes and nodes)
        for _ in range(700):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3):
                continue
            cx, cyy = canon(px, py)
            k = t.i(int(px), int(py))
            if any((cx - a) ** 2 + (cyy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            if abs(cyy - min(CY, key=lambda c: abs(cyy - c))) < 8 or abs(px - river_x(py)) < 14:
                continue
            if t.layer[k] == 2 and t.off[k] > 35 or rng.random() < 0.25:
                dec.append(('LRrk', px, py, self.height_at(px, py), rng.uniform(0.8, 1.25), rng.randint(0, 9), rng.uniform(0, 6.28)))
        for _ in range(80):
            py = rng.uniform(MARGIN + 6, H - MARGIN - 6)
            px = river_x(py) + rng.uniform(-2.5, 2.5)
            dec.append(('AWfs', px, py, -89.6, 1.0, 0, rng.uniform(0, 6.28)))
        for _ in range(40):
            px, py = rng.uniform(MARGIN + 10, W - MARGIN - 10), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if ok_flat(px, py):
                dec.append(('AObd', px, py, self.height_at(px, py), 1.0, 0, rng.uniform(0, 6.28)))
        for cy in CY:
            for (bx, by, sg) in ((26.0, cy, 1), (W - 26.0, H - cy, -1)):
                for (dx, dy, did) in ((-6, -7, 'LSwl'), (7, 7, 'LOth'), (-11, 6, 'LOhb'), (5, 9, 'LOlp'), (-10, -3, 'LOwb')):
                    px, py = bx + dx * sg, by + dy * sg
                    if ok_flat(px, py, 1):
                        dec.append((did, px, py, self.height_at(px, py), 1.0, 0, rng.uniform(0, 6.28)))

    # ------------------------------------------------------------------ export
    def doodads(self):
        d = Doodads()
        for tid, px, py, z, sc, var in self.trees:
            wx, wy = self.world(px, py)
            d.add(tid, wx, wy, z, 4.71239, sc, var, 2, 100)
        for did, px, py, z, sc, var, ang in self.decor:
            wx, wy = self.world(px, py)
            d.add(did, wx, wy, z, ang, sc, var, 2, 255)
        return d


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = Layout()
    print('built in %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops)))
    print('\n'.join(lay.problems) or 'no placement problems')
