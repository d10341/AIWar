"""Sky Islands 6v6 - floating islands over the Outland abyss, with the random-spawn rules of the other site maps.

Everything that is not an island or a stone causeway is abyss: cliff level 1, 'Oaby' texture, the (invisible,
black) Outland water flag and the abyss cliff type 'COrd' - the same recipe Blizzard's Outland maps use.  Islands
are level 2, base plateaus level 3.  Team halves are only a definition (west / east), as in the other site maps.
"""
import math
import random
from wc3map import LAYER_H
import sites_layout as SL
from sites_layout import SitesLayout, W, H, MARGIN, SITE_HX, SITE_HY, SITE_R, CENTER
from layout import rrect, smooth, Noise, rot

SL.THEMES['sky'] = dict(
    tileset='O', light='O', split='vertical',
    ground=['Odrt', 'Odtr', 'Osmb', 'Ofst', 'Olgb', 'Orok', 'Ofsl', 'Oaby'],
    roles=dict(base='Odrt', alt='Ofst', dirt='Odtr', rough='Osmb', gdirt='Ofsl', shore='Orok', plaza='Olgb',
               plaza2='Ofsl', leaves='Ofst', crag='Orok', grass='Ofsl', abyss='Oaby'),
    cliffs=['COdi', 'COrd'],
    trees=[('OTtw', 1.0)], tree_scale=(0.65, 0.85),
    forest=(-0.2, -0.45, 0.92, 0.5), border_forest=0, max_depth=14,
    n_crags=0, n_ponds=0, pond_r=(4.0, 6.0),
    merc='nmre',
    camps={
        1: [['nvdl', 'nvdl', 'nfgt'], ['nfgu', 'nvdl'], ['nhfp', 'nhfp']],
        2: [['nfgu', 'nfgu', 'nvdl'], ['nvdw', 'nvdl', 'nvdl'], ['npfl', 'nfgu']],
        3: [['nvdw', 'nvdw', 'nfgu'], ['npfl', 'npfl', 'nfgu'], ['ndqn', 'nnht', 'nnht']],
        4: [['nfgb', 'nvdw', 'nvdw'], ['ndqn', 'ndqn', 'nnht'], ['nbda', 'npfl', 'npfl']],
        5: [['nfel', 'npfl', 'npfl'], ['ndqv', 'ndqn', 'ndqn'], ['nhhr', 'nfgb']],
        6: [['nvdg', 'nvdw', 'nvdw'], ['nerd', 'nfel', 'nfel'], ['nndk', 'nnht', 'nnht'], ['ndqt', 'ndqv', 'ndqn']],
        7: [['nndr', 'nndk', 'nndk']],
    },
    cfg=dict(
        title='Sky Islands 6v6 - AI Wars', file='(12)SkyIslands_6v6_AI.w3x',
        forces=('Storm Wardens', 'Void Reavers'), half_names=('west', 'east'),
        amb_day='BlackCitadelDay', amb_night='BlackCitadelNight',
        fog=(3200.0, 9500.0, 0.34, 0.24, 0.44),
        weather_ids=('WOlw', 'LRma'),
        lobby='6 vs 6 on floating islands above the endless abyss, linked by narrow stone bridges. RANDOM SPAWNS: every team '
              'gets a random half (west / east) and every player a random one of nine island bases.',
    ),
)

CAUSEWAY = 3.2          # half width of a stone bridge (cells)
OUTLAND_WATER = 192.0   # Water.slk OSha height -1.5 * 128 (the w3e water level is stored relative to this)


class SkyLayout(SitesLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'sky', seed=6607)

    # ------------------------------------------------------------------ islands + bridges
    def build_layers(self):
        t = self.t
        rng = random.Random(515)
        isl = []                                   # canonical islands (x, y, r)
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            ext = SITE_HX if dx else SITE_HY
            isl.append((cx, cy, 20.0))
            isl.append((cx + dx * (ext + 12), cy + dy * (ext + 12), 13.5))
        allc = self.plateaus()
        # a wood lobe glued to every base island (lumber right next to the town hall)
        lobes = []
        for s_ in self.sites + self.sites:              # up to two wood lobes per base
            (cx, cy), (dx, dy) = s_['c'], s_['d']
            best = None
            for k in range(16):
                ang = k * math.pi / 8
                ux, uy = math.cos(ang), math.sin(ang)
                if ux * dx + uy * dy > 0.5:           # not towards the ramp / natural expansion side
                    continue
                for dist, r in ((26.0, 11.0), (25.0, 10.0), (23.0, 8.5), (21.5, 7.0)):
                    x, y = cx + ux * dist, cy + uy * dist
                    if not (14 <= x <= W - 14 and 14 <= y <= H - 14):
                        continue
                    if math.hypot(x - (W - x), y - (H - y)) < 2 * r + 6:
                        continue
                    others = [(a, b, c) for (a, b, c) in isl if (a, b) != (cx, cy)]
                    others += [(W - a, H - b, c) for (a, b, c) in isl] + lobes + [(W - a, H - b, c) for (a, b, c) in lobes]
                    if any(math.hypot(x - a, y - b) < r + c + 1 for (a, b, c) in others):
                        continue
                    if any(rrect(x, y, a, b, SITE_HX, SITE_HY, SITE_R) < r + 5 for (a, b) in allc if (a, b) != (cx, cy)):
                        continue
                    if math.hypot(x - 128, y - 128) < 26 + r + 6:
                        continue
                    sc = min([math.hypot(x - a, y - b) - c for (a, b, c) in others] + [60]) + r
                    if best is None or sc > best[0]:
                        best = (sc, x, y, r)
                    break
            if best:
                lobes.append(best[1:])
        self.lobes = lobes
        isl = isl + lobes
        # satellite islands (groves, treasure, shops, camps)
        sats = []
        tries = 0
        while len(sats) < 9 and tries < 6000:
            tries += 1
            x, y, r = rng.uniform(22, W - 22), rng.uniform(22, H - 22), rng.uniform(9.0, 13.0)
            if not self.canonical(x, y) or math.hypot(x - 128, y - 128) < 26 + r + 8:
                continue
            full = isl + [(W - a, H - b, c) for (a, b, c) in isl] + sats + [(W - a, H - b, c) for (a, b, c) in sats]
            if any(math.hypot(x - a, y - b) < r + c + 7 for (a, b, c) in full):
                continue
            if math.hypot(x - (W - x), y - (H - y)) < 2 * r + 8:
                continue
            sats.append((x, y, r))
        self.sats = sats
        # grove islands: nothing but trees (lumber), reached by a bridge
        groves = []
        tries = 0
        while len(groves) < 16 and tries < 30000:
            tries += 1
            x, y, r = rng.uniform(16, W - 16), rng.uniform(16, H - 16), rng.uniform(7.5, 10.5)
            if not self.canonical(x, y) or math.hypot(x - 128, y - 128) < 26 + r + 8:
                continue
            full = isl + [(W - a, H - b, c) for (a, b, c) in isl] + sats + [(W - a, H - b, c) for (a, b, c) in sats]                 + groves + [(W - a, H - b, c) for (a, b, c) in groves]
            if any(math.hypot(x - a, y - b) < r + c + 3 for (a, b, c) in full):
                continue
            if math.hypot(x - (W - x), y - (H - y)) < 2 * r + 8:
                continue
            groves.append((x, y, r))
        wood = groves + lobes
        self.groves = wood + [(W - a, H - b, c) for (a, b, c) in wood]
        nodes = isl + sats + groves
        full_nodes = nodes + [(W - a, H - b, c) for (a, b, c) in nodes] + [(128.0, 128.0, 26.0)]
        self.islands = full_nodes
        # bridges: a minimum spanning tree over all islands plus each island's two nearest neighbours
        n = len(full_nodes)

        def gap(i, j):
            a, b = full_nodes[i], full_nodes[j]
            return math.hypot(a[0] - b[0], a[1] - b[1]) - a[2] - b[2]
        edges = set()
        inside = {n - 1}
        while len(inside) < n:
            best = None
            for i in inside:
                for j in range(n):
                    if j not in inside:
                        g = gap(i, j)
                        if best is None or g < best[0]:
                            best = (g, i, j)
            edges.add(tuple(sorted(best[1:])))
            inside.add(best[2])
        for i in range(n):
            near = sorted((j for j in range(n) if j != i), key=lambda j: gap(i, j))[:2]
            for j in near:
                if gap(i, j) < 40:
                    edges.add(tuple(sorted((i, j))))
        # symmetric edge set
        def mirror_idx(i):
            if i == n - 1:
                return i
            k = len(nodes)
            return i + k if i < k else i - k
        edges |= {tuple(sorted((mirror_idx(a), mirror_idx(b)))) for (a, b) in edges}
        self.bridges = []
        self.links = []                          # centre-to-centre lines: kept free of trees all the way in
        for (a, b) in sorted(edges):
            A, B = full_nodes[a], full_nodes[b]
            self.links.append((A[0], A[1], B[0], B[1]))
            d = math.hypot(B[0] - A[0], B[1] - A[1]) or 1.0
            ux, uy = (B[0] - A[0]) / d, (B[1] - A[1]) / d
            self.bridges.append((A[0] + ux * (A[2] - 2), A[1] + uy * (A[2] - 2), B[0] - ux * (B[2] - 2), B[1] - uy * (B[2] - 2)))
        n1 = Noise(611, 5)
        site_c = [s['c'] for s in self.sites if not s['flat']]
        gx, gy, ghx, ghy = CENTER
        for y in range(t.ny):
            for x in range(t.nx):
                cx, cy = self.canon(x, y)
                wob = 2.2 * n1(cx * 0.9, cy * 0.9)
                land = False
                for (a, b, r) in full_nodes:
                    if abs(x - a) < r + 4 and abs(y - b) < r + 4 and math.hypot(x - a, y - b) + wob < r:
                        land = True
                        break
                if not land:
                    for (x1, y1, x2, y2) in self.bridges:
                        if self.seg_dist(x, y, x1, y1, x2, y2) < CAUSEWAY + 0.4 * wob:
                            land = True
                            break
                v = 2 if land else 1
                if land:
                    for (a, b) in site_c:
                        if abs(cy - b) < SITE_HY + 3 and abs(cx - a) < SITE_HX + 3 and rrect(cx, cy, a, b, SITE_HX, SITE_HY, SITE_R) <= 0:
                            v = 3
                            break
                    if rrect(x, y, gx, gy, ghx, ghy, 4) <= 0:
                        v = 3
                t.layer[t.i(x, y)] = v
        for _ in range(2):
            self.clean_layers()
        for s in self.sites:
            if not s['flat']:
                self.site_ramp(s['c'][0], s['c'][1], s['d'])
        self.make_ramp(gx - ghx, [gx - ghx - 1, gx - ghx - 2], gy - 3, gy + 3)
        self.make_ramp(gx + ghx, [gx + ghx + 1, gx + ghx + 2], gy - 3, gy + 3)
        self.ramps.append((gx - ghx - 1, gy, 'x-', 3))
        self.ramps.append((gx + ghx + 1, gy, 'x+', 3))
        self.crags = []
        self.cdist = self.cliff_distance()

    @staticmethod
    def seg_dist(x, y, x1, y1, x2, y2):
        vx, vy = x2 - x1, y2 - y1
        L2 = vx * vx + vy * vy
        u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
        return math.hypot(x - (x1 + u * vx), y - (y1 + u * vy))

    def on_bridge(self, x, y, extra=0.0):
        for (a, b, r) in self.islands:
            if math.hypot(x - a, y - b) < r - 2:
                return False
        return any(self.seg_dist(x, y, *br) < CAUSEWAY + extra for br in self.bridges)

    def near_abyss(self, x, y, rad=2):
        t = self.t
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                xx, yy = int(round(x)) + dx, int(round(y)) + dy
                if not t.inb(xx, yy) or t.layer[t.i(xx, yy)] == 1:
                    return True
        return False

    def in_grove(self, x, y, extra=2.0):
        return any(math.hypot(x - a, y - b) < r + extra for (a, b, r) in getattr(self, 'groves', []))

    def spot_ok(self, x, y, half, extra_gap, plateau_ok=False):
        if self.in_grove(x, y, half + 2):
            return False
        return SitesLayout.spot_ok(self, x, y, half, extra_gap, plateau_ok)

    def camp_ok(self, x, y, gap=3.5):
        if self.in_grove(x, y) or self.near_abyss(x, y, 2):
            return False
        return SitesLayout.camp_ok(self, x, y, gap)

    # ------------------------------------------------------------------ heights, abyss, paint
    def build_relief(self):
        t = self.t
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if t.ramp[k] or t.layer[k] == 1:
                    continue
                f = smooth((self.cdist[k] - 2.0) / 5.0)
                if f <= 0:
                    continue
                cx, cy = self.canon(x, y)
                amp_big, amp = (45.0, 16.0) if t.layer[k] == 2 else (20.0, 10.0)
                flat = 1.0
                for (px, py, r0, r1) in self.flat_pts:
                    if abs(x - px) < r1 and abs(y - py) < r1:
                        flat = min(flat, smooth((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
                v = self.nz1(cx, cy) * 0.7 + self.nz2(cx * 2.1, cy * 2.1) * 0.3
                t.off[k] = max(t.off[k] + (self.nz_big(cx, cy) * amp_big + v * amp) * f * flat, -25.0)
        for k in range(len(t.water)):
            t.water[k] = None
        self.paint_theme()
        ab = self.R['abyss']
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if t.layer[k] == 1:
                    t.off[k] = 0.0
                    t.tex[k] = ab
                    # stored like Blizzard's Outland abyss: 'water' 64 above the floor (rendered black / invisible)
                    t.water[k] = self.real(k) + 64.0 + (OUTLAND_WATER - 89.6)
                    t.cliff[k] = 1
                else:
                    near = any(t.inb(x + a, y + b) and t.layer[t.i(x + a, y + b)] == 1 for a in (-1, 0, 1) for b in (-1, 0, 1))
                    t.cliff[k] = 1 if near else 0

    # ------------------------------------------------------------------ walkability / forest
    def cell_walkable_terrain(self):
        ok = SitesLayout.cell_walkable_terrain(self)
        t = self.t
        for cy in range(H):
            for cx in range(W):
                if ok[cy * W + cx] and any(t.layer[t.i(cx + a, cy + b)] == 1 for a in (0, 1) for b in (0, 1)):
                    ok[cy * W + cx] = 0
        return ok

    def forest_density(self, x, y):
        t = self.t
        k = t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        if t.layer[k] == 1 or self.near_abyss(x, y, 1):
            return 0.0
        if self.in_grove(x, y, 0.0):
            # grove islands: solid wood, with one narrow lane along each bridge line
            if any(self.seg_dist(x, y, *ln) < 2.0 for ln in self.links):
                return 0.0
            return 0.97
        if any(self.seg_dist(x, y, *ln) < CAUSEWAY + 1.5 for ln in self.links):
            return 0.0
        for (cx, cy, r) in self.clear:
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                return 0.0
        if self.path_dist(x, y) < -1.0 or self.path_dist(W - x, H - y) < -1.0:
            return 0.0
        if t.ramp[k]:
            return 0.0
        for (rx, ry, d, w) in self.ramps:
            if (x - rx) ** 2 + (y - ry) ** 2 < (w + 6) ** 2:
                return 0.0
        cd = self.cdist[k]
        if t.layer[k] == 3:
            if self.is_site(x, y) or self.is_site(W - x, H - y):
                return 0.9 if 1 <= cd <= 3 else 0.0
            return 0.0
        if math.hypot(x - 128, y - 128) < 24:
            return 0.0
        if self.in_grove(x, y, 0.0):
            return 0.97
        # island rims are wooded; satellite islands are groves
        if any(math.hypot(x - a, y - b) < r for (a, b, r) in self.sats):
            return 0.92 if self.nz3(x * 1.6, y * 1.6) > -0.55 else 0.4
        # the ring around a base plateau stays open (it is the way from the bridges to the ramp)
        if any(math.hypot(x - a, y - b) < 22 for (a, b) in self.plateaus()):
            return 0.0
        if 1 <= cd <= 5:
            return 0.9
        hi, lo, dhi, dlo = self.th['forest']
        v = self.nz3(x * 1.6, y * 1.6)
        return dhi if v > hi else (dlo if v > lo else 0.0)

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
            if t.layer[k] == 1 or t.ramp[k]:
                return False
            lay = [t.layer[t.i(ix + a, iy + b)] for a in (0, 1) for b in (0, 1)]
            if len(set(lay)) != 1 or (ix, iy) in tc:
                return False
            for a in range(-margin, margin + 1):
                for b in range(-margin, margin + 1):
                    if (ix + a, iy + b) in foot:
                        return False
            return True

        def add(did, px, py, var=0, sc=(0.85, 1.2)):
            dec.append((did, px, py, self.height_at(px, py), rng.uniform(*sc), var, rng.uniform(0, 6.28)))

        for _ in range(1400):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3) or self.near_abyss(px, py, 2):
                continue
            cx, cy = self.canon(px, py)
            if self.on_bridge(cx, cy, 1.0) or self.on_bridge(W - cx, H - cy, 1.0):
                continue
            if self.path_dist(cx, cy) < 2.0 or self.path_dist(W - cx, H - cy) < 2.0:
                continue
            if any((cx - a) ** 2 + (cy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            k = rng.random()
            did = 'ORrk' if k < 0.35 else ('OPop' if k < 0.65 else ('ORmk' if k < 0.8 else ('BObo' if k < 0.92 else 'AOob')))
            add(did, px, py, rng.randint(0, 4))
        for (rx, ry, d, w) in self.ramps:
            ox, oy = (-d[1], d[0]) if isinstance(d, tuple) else (0, 1)
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    add('LObz', px, py, 0, (1.0, 1.0))
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), did in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), ('AOob', 'ORrs', 'AOob', 'LObz')):
                for (px, py) in ((cx + a, cy + b), rot((cx + a, cy + b))):
                    if ok_flat(px, py, 1):
                        add(did, px, py, rng.randint(0, 2), (0.9, 1.05))
        # torches along the bridges
        for (x1, y1, x2, y2) in self.bridges:
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 10:
                continue
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            for f in (0.33, 0.66):
                mx, my = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
                for s_ in (-1, 1):
                    px, py = mx - uy * s_ * (CAUSEWAY - 0.6), my + ux * s_ * (CAUSEWAY - 0.6)
                    if ok_flat(px, py):
                        add('LObz', px, py, 0, (0.9, 0.9))


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = SkyLayout()
    print('sky: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, islands %d, bridges %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.islands), len(lay.bridges)))
    print('\n'.join(lay.problems) or 'no placement problems')
