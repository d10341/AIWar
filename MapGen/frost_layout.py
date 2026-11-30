"""Frostfall 6v6 - a Northrend map with randomized spawns.

Point symmetric 256x256 map ((x, y) -> (W - x, H - y)).  Each half has NINE base sites: snow plateaus (cliff
level 3) with one ramp facing a random-ish direction, a gold mine on top and a 'natural' mine below the ramp.
At game start the script gives every team a random half and every player a random site of that half, so the
three unused sites of each half become guarded expansions.  A frozen lake splits the halves; it can be crossed
at two fords, two land bridges and the central glacier (relic shops, 50k mine, blue dragons).
"""
import collections
import math
import random
from wc3map import Terrain, Doodads, LAYER_H
import layout as base
from layout import rrect, smooth, Noise, rot

W = H = 256
MARGIN = 6
MAX_DEPTH = 10
GROUND = ['Nsnw', 'Ndrt', 'Ndrd', 'Nrck', 'Ngrs', 'Nice', 'Nsnr', 'Idki', 'Itbk', 'Isnw']
T_SNOW, T_DIRT, T_DDIRT, T_ROCK, T_GRASS, T_ICE, T_RSNOW, T_DICE, T_BRICK, T_ISNOW = range(10)
CLIFFS = ['CNsn', 'CNdi']

SITE_HX, SITE_HY, SITE_R = 12, 11, 4
N_SITES = 9
GLACIER = (128, 128, 12, 10)                 # cx, cy, hx, hy
FORDS = (34.0, 222.0)
BRIDGES = (82.0, 174.0)
BRIDGE_Y = 128.0                             # the glacier sits on a wide land bridge

HALF = dict(base.HALF)
HALF.update({'nmr7': 1.5})

CAMPS = {
    1: [['nitp', 'nitr'], ['nwwf', 'nwwf'], ['nspd', 'nspd', 'nskm']],
    2: [['nitr', 'nitr', 'nitt'], ['nwwf', 'nwwf', 'nadw'], ['nnwa', 'nnwl']],
    3: [['nith', 'nitr', 'nitr'], ['nwen', 'nwwf', 'nwwf'], ['nnwa', 'nnwa', 'nnwl', 'nnwl'], ['nfrp', 'nfrs']],
    4: [['nwen', 'nwen', 'nwwg'], ['nits', 'nith', 'nitt'], ['nnwr', 'nnwa', 'nnwl'], ['nfpl', 'nfps', 'nfrl']],
    5: [['nwnr', 'nwen', 'nwen'], ['nitw', 'nits', 'nits'], ['nadk', 'nadw', 'nadw'], ['nmgw', 'nmgw', 'nwwg']],
    6: [['nfpt', 'nfpl', 'nfps', 'nfrb'], ['nwns', 'nwwd', 'nwwd'], ['nnwq', 'nnws', 'nnwr']],
    7: [['nadr', 'nadk', 'nadk']],
}


def canon(x, y):
    if x < W / 2.0 or (x == W / 2.0 and y <= H / 2.0):
        return x, y
    return W - x, H - y


def lake_x(y):
    k = 2 * math.pi * (y - H / 2.0) / H
    return 128.0 + 9.0 * math.sin(k) + 4.0 * math.sin(3 * k)


def lake_w(y):
    k = 2 * math.pi * (y - H / 2.0) / H
    return 11.0 + 2.5 * math.cos(4 * k)


def in_lake_band(x, y, extra=0.0):
    return abs(x - lake_x(y)) < lake_w(y) + extra and abs(y - BRIDGE_Y) > 16 - extra


class FrostLayout(base.Layout):
    MARGIN = MARGIN
    MAX_DEPTH = MAX_DEPTH

    def __init__(self, seed=7031):
        self.rng = random.Random(seed)
        self.t = Terrain(W, H, 'N', GROUND, CLIFFS, (MARGIN, MARGIN, MARGIN, MARGIN))
        self.starts = [None] * 12
        self.mines, self.shops, self.camps = [], [], []
        self.ramps, self.trees, self.decor = [], [], []
        self.clear, self.foot, self.problems, self.paths = [], [], [], []
        self.camp_tables = CAMPS
        self.nz1, self.nz2, self.nz3 = Noise(111), Noise(123), Noise(137)
        self.nz_big = Noise(171, 5, 0.025, 0.07)
        self.place_sites()
        self.mark_flat()
        self.build_layers()
        self.place_nodes_frost()
        self.check_nodes()
        self.build_relief()
        self.check_footprints_terrain()
        self.place_forest()
        self.ensure_base_lumber()
        self.trim_deep_trees()
        self.place_vaults()
        self.carve_access()
        self.plan_creeps()
        self.place_decor()
        self.make_cfg()


    def mark_flat(self):
        """about half of the base sites are flat (no plateau, no ramp) - they get more gold to make up for it"""
        rr = __import__('random').Random(4040 + len(self.sites))
        flat = set(range(len(self.sites)))          # all bases are flat ground (no start plateaus)
        for i, s in enumerate(self.sites):
            s['flat'] = i in flat

    def flat_site_extras(self):
        """open, levelled ground for the flat base sites (no trees, no big bumps)"""
        for s in self.sites:
            if s['flat']:
                self.clear.append((s['c'][0], s['c'][1], 17.0))
        pts = []
        for s in self.sites:
            if s['flat']:
                for (x, y) in (s['c'], (W - s['c'][0], H - s['c'][1])):
                    pts.append((x, y, 15.0, 23.0))
        self.flat_pts += pts

    def site_gold(self, s):
        """(base mine, natural mine): plateaus are easier to defend, so they get less gold"""
        return (20000, 22000) if s.get('flat') else (16000, 18000)

    # ------------------------------------------------------------------ sites
    def site_ok(self, x, y):
        if not (22 <= x <= 100 and 24 <= y <= H - 24):
            return False
        if lake_x(y) - lake_w(y) - (x + SITE_HX) < 12 or math.hypot(x - 128, y - 128) < 44:
            return False
        if abs(lake_x(y) - (x + SITE_HX)) < 20 and abs(y - BRIDGE_Y) < 30:
            return False
        return True

    def place_sites(self):
        best = None
        r = random.Random(4242)
        for attempt in range(4000):
            pts = []
            tries = 0
            while len(pts) < N_SITES and tries < 400:
                tries += 1
                x, y = r.randint(22, 100), r.randint(24, H - 24)
                if not self.site_ok(x, y):
                    continue
                if all(math.hypot(x - a, y - b) >= 41 for a, b in pts):
                    pts.append((x, y))
            if len(pts) < N_SITES:
                continue
            md = min(math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(pts) for b in pts[i + 1:])
            # spread over the whole height, not clumped
            ys = sorted(p[1] for p in pts)
            gap = max(b - a for a, b in zip([0] + ys, ys + [H]))
            score = md - 0.3 * gap
            if best is None or score > best[0]:
                best = (score, pts)
        if best is None:
            raise SystemExit('could not place base sites')
        pts = sorted(best[1], key=lambda p: (p[1], p[0]))
        self.sites = []
        for (cx, cy) in pts:
            d = self.pick_dir(cx, cy, pts)
            self.sites.append(dict(c=(cx, cy), d=d))

    def pick_dir(self, cx, cy, pts):
        rr = random.Random(cx * 1000 + cy)
        best = None
        for d in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            ext = SITE_HX if d[0] else SITE_HY
            mx, my = cx + d[0] * (ext + 12), cy + d[1] * (ext + 12)
            if not (MARGIN + 8 <= mx <= W - MARGIN - 8 and MARGIN + 8 <= my <= H - MARGIN - 8):
                continue
            if in_lake_band(mx, my, 6):
                continue
            if any(rrect(mx, my, a, b, SITE_HX, SITE_HY, SITE_R) < 8 for (a, b) in pts if (a, b) != (cx, cy)):
                continue
            vx, vy = 118 - cx, 128 - cy
            n = math.hypot(vx, vy) or 1
            score = (d[0] * vx + d[1] * vy) / n + rr.uniform(0, 1.1)
            if best is None or score > best[0]:
                best = (score, d)
        if best is None:
            raise SystemExit('no ramp direction for site %r' % ((cx, cy),))
        return best[1]

    # ------------------------------------------------------------------ layers
    def build_layers(self):
        t = self.t
        n_c1, n_c2 = Noise(301, 5), Noise(302, 5)
        site_c = [s['c'] for s in self.sites]
        raised = [s['c'] for s in self.sites if not s['flat']]
        # crags: rocky ridges without ramps (pure scenery / obstacles)
        r = random.Random(77)
        self.crags = []
        tries = 0
        while len(self.crags) < 7 and tries < 3000:
            tries += 1
            x, y = r.uniform(16, 104), r.uniform(16, H - 16)
            rad = r.uniform(3.5, 6.5)
            if in_lake_band(x, y, 10) or math.hypot(x - 128, y - 128) < 30:
                continue
            if any(rrect(x, y, a, b, SITE_HX, SITE_HY, SITE_R) < rad + 13 for (a, b) in site_c):
                continue
            if any(math.hypot(x - a, y - b) < rad + c + 14 for (a, b, c) in self.crags):
                continue
            self.crags.append((x, y, rad))
        gx, gy, ghx, ghy = GLACIER
        for y in range(t.ny):
            for x in range(t.nx):
                cx, cy = canon(x, y)
                v = 2
                for (a, b) in raised:
                    if abs(cy - b) < SITE_HY + 3 and rrect(cx, cy, a, b, SITE_HX, SITE_HY, SITE_R) <= 0:
                        v = 3
                        break
                if v == 2:
                    for (a, b, c) in self.crags:
                        d = math.hypot(cx - a, cy - b)
                        if d < c + 4 and d + 2.2 * n_c1(cx * 1.7, cy * 1.7) + 1.0 * n_c2(cx * 3, cy * 3) <= c:
                            v = 3
                            break
                if v == 2 and rrect(x, y, gx, gy, ghx, ghy, 4) <= 0:
                    v = 3
                t.layer[t.i(x, y)] = v
        for _ in range(2):
            self.clean_layers()
        # ramps
        for s in self.sites:
            (cx, cy), d = s['c'], s['d']
            if not s['flat']:
                self.site_ramp(cx, cy, d)
        # glacier ramps (west + rotated east)
        self.ramp_x(gx - ghx, [gx - ghx - 1, gx - ghx - 2], gy - 3, gy + 3, mirror=False)
        self.ramp_x(gx + ghx, [gx + ghx + 1, gx + ghx + 2], gy - 3, gy + 3, mirror=False)
        self.ramps.append((gx - ghx - 1, gy, 'x-', 3))
        self.ramps.append((gx + ghx + 1, gy, 'x+', 3))
        self.cdist = self.cliff_distance()

    def ramp_x(self, xh, xl, y0, y1, mirror=True):
        self.make_ramp(xh, xl, y0, y1)
        if mirror:
            self.make_ramp(W - xh, [W - v for v in xl], H - y1, H - y0)

    def ramp_y(self, yh, yl, x0, x1, mirror=True):
        t = self.t
        for (yh_, yl_, xa, xb) in ([(yh, yl, x0, x1)] + ([(H - yh, [H - v for v in yl], W - x1, W - x0)] if mirror else [])):
            hi = t.layer[t.i((xa + xb) // 2, yh_)]
            for x in range(xa, xb + 1):
                t.layer[t.i(x, yh_)] = hi
                t.ramp[t.i(x, yh_)] = True
                for y in yl_:
                    t.layer[t.i(x, y)] = hi - 1
                    t.ramp[t.i(x, y)] = True

    def site_ramp(self, cx, cy, d):
        if d[0]:
            xh = cx + d[0] * SITE_HX
            self.ramp_x(xh, [xh + d[0], xh + 2 * d[0]], cy - 3, cy + 3)
            rc = (xh + d[0] * 1.0, float(cy))
        else:
            yh = cy + d[1] * SITE_HY
            self.ramp_y(yh, [yh + d[1], yh + 2 * d[1]], cx - 3, cx + 3)
            rc = (float(cx), yh + d[1] * 1.0)
        self.ramps.append((rc[0], rc[1], d, 3))
        r = rot(rc)
        self.ramps.append((r[0], r[1], (-d[0], -d[1]), 3))

    # ------------------------------------------------------------------ nodes
    def add_foot(self, kind, x, y, half=None, mirror=True):
        h = HALF[kind] if half is None else half
        self.foot.append((kind, x, y, h))
        if mirror:
            r = rot((x, y))
            self.foot.append((kind, r[0], r[1], h))

    def free_spot(self, ax, ay, half, extra_gap=1.0, rmax=34, plateau_ok=False):
        """nearest point to (ax, ay) on flat lowland where a footprint of `half` fits"""
        t = self.t
        best = None
        for rr in range(0, rmax):
            for dy in range(-rr, rr + 1):
                for dx in range(-rr, rr + 1):
                    if max(abs(dx), abs(dy)) != rr:
                        continue
                    x, y = ax + dx, ay + dy
                    if not (MARGIN + 6 < x < W / 2.0 - 2 and MARGIN + 6 < y < H - MARGIN - 6):
                        continue
                    if self.spot_ok(x, y, half, extra_gap, plateau_ok):
                        return (x, y)
        return best

    def spot_ok(self, x, y, half, extra_gap, plateau_ok=False):
        t = self.t
        if in_lake_band(x, y, 4 + half):
            return False
        lay0 = None
        for yy in range(int(math.floor(y - half - 1)), int(math.ceil(y + half + 1)) + 1):
            for xx in range(int(math.floor(x - half - 1)), int(math.ceil(x + half + 1)) + 1):
                if not t.inb(xx, yy):
                    return False
                k = t.i(xx, yy)
                if t.ramp[k] or self.cdist[k] <= 1:
                    return False
                if lay0 is None:
                    lay0 = t.layer[k]
                elif t.layer[k] != lay0:
                    return False
        if lay0 != 2 and not plateau_ok:
            return False
        for (k, fx, fy, h) in self.foot:
            if max(abs(x - fx), abs(y - fy)) - h - half < 1.0 + extra_gap:
                return False
        for (cx, cy, lvl, u) in self.camps:
            if max(abs(x - cx), abs(y - cy)) - half < 4.0:
                return False
        for (sx, sy, r) in self.ponds:
            if math.hypot(x - sx, y - sy) < r + half + 3:
                return False
        return True

    def camp_ok(self, x, y, gap=3.5):
        if in_lake_band(x, y, 5):
            return False
        t = self.t
        k = t.i(int(round(x)), int(round(y)))
        if t.ramp[k] or self.cdist[k] <= 1:
            return False
        for (kk, fx, fy, h) in self.foot:
            if max(abs(x - fx), abs(y - fy)) - h < gap:
                return False
        for (cx, cy, lvl, u) in self.camps:
            if math.hypot(x - cx, y - cy) < 7:
                return False
        for (sx, sy, r) in self.ponds:
            if math.hypot(x - sx, y - sy) < r + 3:
                return False
        return True

    def add_camp(self, x, y, lvl, mirror=True, units=None):
        units = units or self.rng.choice(CAMPS[lvl])
        self.camps.append((x, y, lvl, units))
        self.clear.append((x, y, 4.0))
        if mirror:
            r = rot((x, y))
            self.camps.append((r[0], r[1], lvl, units))

    def add_mine(self, x, y, amount, tag, mirror=True):
        self.mines.append((x, y, amount, tag))
        self.add_foot('ngol', x, y, mirror=mirror)
        if mirror:
            r = rot((x, y))
            self.mines.append((r[0], r[1], amount, tag))
        self.clear.append((x, y, 7.0))

    def place_nodes_frost(self):
        rng = self.rng
        self.ponds = []
        halls = []
        # --- base sites: hall + plateau mine + guards; natural expansion below the ramp
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            px, py = -dy, dx
            hx, hy = cx - 2 * dx, cy - 2 * dy
            s['hall'] = (hx, hy)
            halls.append((hx, hy))
            self.add_foot('hall', hx, hy)
            self.add_mine(hx - 4.5 * dx + 4 * px, hy - 4.5 * dy + 4 * py, self.site_gold(s)[0], 'site')
            self.clear.append((hx, hy, 10.0))
            self.add_camp(hx + 6.5 * dx - 4 * px, hy + 6.5 * dy - 4 * py, 3)   # removed when a player spawns here
            ext = SITE_HX if dx else SITE_HY
            ex, ey = cx + dx * ext, cy + dy * ext                                 # ramp edge
            s['mouth'] = (ex + dx * 5, ey + dy * 5)
            placed = False
            for side in (1, -1):
                nhx, nhy = ex + dx * 10 + side * px * 2, ey + dy * 10 + side * py * 2
                mx, my = nhx + dx * 4.5 + side * px * 4, nhy + dy * 4.5 + side * py * 4
                if self.spot_ok(nhx, nhy, 2.0, 0.0) and self.spot_ok(mx, my, 2.0, 0.0):
                    self.add_foot('hall', nhx, nhy, 2.0)
                    self.add_mine(mx, my, self.site_gold(s)[1], 'natural')
                    gx, gy = nhx - side * px * 7 + dx * 1, nhy - side * py * 7 + dy * 1
                    if self.camp_ok(gx, gy):
                        self.add_camp(gx, gy, 2)
                    self.clear.append((nhx, nhy, 7.5))
                    placed = True
                    break
            if not placed:
                self.problems.append('no natural expansion for site %r' % ((cx, cy),))
        self.starts = [None] * 12
        for i in range(6):
            hx, hy = self.sites[i]['hall']
            self.starts[i] = self.world(hx, hy)
            self.starts[6 + i] = self.world(*rot((hx, hy)))
        # --- glacier: 50k mine, relic shops, dragons (not mirrored: centred)
        gx, gy = GLACIER[0], GLACIER[1]
        self.mines.append((float(gx), float(gy), 50000, 'center'))
        self.foot.append(('ngol', float(gx), float(gy), 2.0))
        for (sid, x, y) in (('n000', gx - 6.5, gy - 5.5), ('nmrk', gx - 6.5, gy + 5.5)):
            self.shops.append((sid, x, y))
            self.shops.append((sid,) + rot((x, y)))
            self.add_foot(sid, x, y)
        self.camps.append((gx, gy + 5.5, 6, CAMPS[6][0]))
        self.camps.append((gx, gy - 5.5, 6, CAMPS[6][0]))
        self.camps.append((gx + 6.0, gy, 7, CAMPS[7][0]))
        self.camps.append((gx - 6.0, gy, 7, CAMPS[7][0]))
        self.clear.append((gx, gy, 13.0))
        # --- frozen ponds (scenery, walk around them)
        r = random.Random(91)
        tries = 0
        while len(self.ponds) < 3 and tries < 2000:
            tries += 1
            x, y, rad = r.uniform(20, 100), r.uniform(20, H - 20), r.uniform(4.0, 6.0)
            if in_lake_band(x, y, 12) or not self.spot_ok(x, y, rad + 2, 2.0):
                continue
            if any(rrect(x, y, a, b, SITE_HX, SITE_HY, SITE_R) < rad + 9 for (a, b) in (s['c'] for s in self.sites)):
                continue
            if any(math.hypot(x - s['mouth'][0], y - s['mouth'][1]) < rad + 14 for s in self.sites):
                continue
            self.ponds.append((x, y, rad))
        # --- shops (west, mirrored) at the nearest free spot to an anchor
        anchors = [('nmrk', 100, 104), ('ntav', 96, 150), ('nmr7', 92, 206), ('ngme', 98, 52), ('ngad', 60, 236),
                   ('nfoh', 84, 128), ('nmoo', 60, 20), ('n000', 104, 128)]
        for sid, ax, ay in anchors:
            p = self.free_spot(ax, ay, HALF[sid], 2.0)
            if p is None:
                self.problems.append('no room for shop %s near (%d,%d)' % (sid, ax, ay))
                continue
            x, y = p[0] + 0.5, p[1] + 0.5
            if not self.spot_ok(x, y, HALF[sid], 2.0):
                x, y = p
            self.shops.append((sid, x, y))
            self.shops.append((sid,) + rot((x, y)))
            self.add_foot(sid, x, y)
            self.clear.append((x, y, 6.5))
        # --- treasure mines: far from every other mine
        for n in range(3):
            best = None
            for y in range(20, H - 20, 3):
                for x in range(16, 108, 3):
                    if not self.spot_ok(x, y, 2.0, 4.0):
                        continue
                    dm = min(math.hypot(x - m[0], y - m[1]) for m in self.mines)
                    ds = min(math.hypot(x - s[1], y - s[2]) for s in self.shops)
                    sc = min(dm, ds * 1.6)
                    if best is None or sc > best[0]:
                        best = (sc, x, y)
            if best is None:
                break
            _, x, y = best
            self.add_mine(float(x), float(y), 25000, 'treasure')
            hall = None
            for (hx, hy) in ((x + 5, y + 4), (x - 5, y - 4), (x + 5, y - 4), (x - 5, y + 4)):
                if self.spot_ok(hx, hy, 2.0, -0.5):
                    hall = (hx, hy)
                    break
            if hall:
                self.add_foot('hall', hall[0], hall[1], 2.0)
            for (cx, cy) in ((x - 4, y - 5), (x + 4, y + 5), (x - 5, y + 4), (x + 5, y - 4)):
                if self.camp_ok(cx, cy):
                    self.add_camp(cx, cy, 4)
                    break
        # --- lake crossing guards on the west bank
        for py, lvl in ((FORDS[0], 3), (BRIDGES[0], 4), (BRIDGES[1], 4), (FORDS[1], 3)):
            x0 = lake_x(py) - lake_w(py) - 8
            for dy in (5, -5, 9, -9, 0):
                if self.camp_ok(x0, py + dy):
                    self.add_camp(x0, py + dy, lvl)
                    break
        # --- roaming camps over the lowland, stronger towards the centre
        for n in range(11):
            best = None
            for y in range(16, H - 16, 3):
                for x in range(14, 108, 3):
                    if not self.camp_ok(x, y, 4.5):
                        continue
                    k = self.t.i(x, y)
                    if self.t.layer[k] != 2:
                        continue
                    dn = min([math.hypot(x - c[0], y - c[1]) for c in self.camps] + [math.hypot(x - m[0], y - m[1]) for m in self.mines])
                    if best is None or dn > best[0]:
                        best = (dn, x, y)
            if best is None or best[0] < 12:
                break
            _, x, y = best
            dc = math.hypot(x - 128, y - 128)
            lvl = 5 if dc < 55 else (4 if dc < 75 else rng.choice((1, 2, 2, 3)))
            self.add_camp(float(x), float(y), lvl)
        # --- corridors kept free of trees: site mouths -> naturals, neighbours, lake crossings, shops
        cross = [(lake_x(fy) - lake_w(fy) - 6, fy) for fy in FORDS + BRIDGES] + [(GLACIER[0] - GLACIER[2] - 6, GLACIER[1])]
        mouths = [s['mouth'] for s in self.sites]
        for s in self.sites:
            m = s['mouth']
            near = sorted(mouths, key=lambda q: math.hypot(q[0] - m[0], q[1] - m[1]))[1:3]
            for q in near:
                self.paths.append((m[0], m[1], q[0], q[1], 3.5))
            c = min(cross, key=lambda q: math.hypot(q[0] - m[0], q[1] - m[1]))
            self.paths.append((m[0], m[1], c[0], c[1], 3.5))
        for c in cross:
            m = min(mouths, key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1]))
            self.paths.append((c[0], c[1], m[0], m[1], 3.5))
        for (sid, x, y) in self.shops:
            if x < W / 2.0 - 10:
                m = min(mouths, key=lambda q: math.hypot(q[0] - x, q[1] - y))
                self.paths.append((x, y, m[0], m[1], 3.0))
        for (x, y, a, tag) in self.mines:
            if tag == 'treasure' and x < W / 2.0:
                m = min(mouths, key=lambda q: math.hypot(q[0] - x, q[1] - y))
                self.paths.append((x, y, m[0], m[1], 3.0))
        self.flat_pts = ([(m[0], m[1], 6.0, 11.0) for m in self.mines] + [(s[1], s[2], 4.0, 8.0) for s in self.shops] +
                         [(c[0], c[1], 3.5, 7.0) for c in self.camps] + [(f[1], f[2], f[3] + 2.0, f[3] + 6.0) for f in self.foot])
        self.flat_site_extras()

    # ------------------------------------------------------------------ heights
    def lake_profile(self, d, y, w):
        deep = -235.0
        if d < w - 7.5:
            base_ = deep
        elif d < w - 1.0:
            base_ = deep + (-40.0 - deep) * smooth((d - (w - 7.5)) / 6.5)
        else:
            base_ = -40.0 + 40.0 * smooth((d - (w - 1.0)) / 3.0)
        for fy in FORDS:
            dy = abs(y - fy)
            if dy < 9.0:
                wgt = 1.0 - smooth((dy - 6.0) / 3.0)
                base_ = base_ * (1 - wgt) + max(base_, -112.0 if d < w - 1.0 else base_) * wgt
        for by in BRIDGES:
            dy = abs(y - by)
            if dy < 8.0:
                wgt = 1.0 - smooth((dy - 4.5) / 3.5)
                base_ = base_ * (1 - wgt) + max(base_, -30.0 + 20.0 * smooth(d / w)) * wgt
        dy = abs(y - BRIDGE_Y)
        if dy < 20.0:
            wgt = 1.0 - smooth((dy - 15.0) / 5.0)
            base_ = base_ * (1 - wgt) + max(base_, 0.0) * wgt
        return base_

    def build_relief(self):
        t = self.t
        for y in range(t.ny):
            xc, w = lake_x(y), lake_w(y)
            for x in range(t.nx):
                d = abs(x - xc)
                if d < w + 2.5:
                    k = t.i(x, y)
                    t.off[k] = min(t.off[k], self.lake_profile(d, y, w))
        for (px, py, rad) in self.ponds:
            for (cx, cy) in ((px, py), rot((px, py))):
                for y in range(int(cy - rad - 3), int(cy + rad + 4)):
                    for x in range(int(cx - rad - 3), int(cx + rad + 4)):
                        dd = math.hypot(x - cx, y - cy)
                        if dd < rad + 2.5:
                            k = t.i(x, y)
                            v = -180.0 if dd < rad - 2 else -180.0 + 180.0 * smooth((dd - (rad - 2)) / 4.5)
                            t.off[k] = min(t.off[k], v)
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if t.ramp[k] or t.off[k] < -5:
                    continue
                f = smooth((self.cdist[k] - 2.0) / 5.0)
                if f <= 0:
                    continue
                cx, cy = canon(x, y)
                layer = t.layer[k]
                amp_big, amp = (110.0, 32.0) if layer == 2 else (30.0, 14.0)
                flat = 1.0
                for (px, py, r0, r1) in self.flat_pts:
                    if abs(x - px) < r1 and abs(y - py) < r1:
                        flat = min(flat, smooth((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
                fr = smooth((abs(x - lake_x(y)) - lake_w(y) - 2.0) / 8.0) if abs(y - BRIDGE_Y) > 18 else 1.0
                v = self.nz1(cx, cy) * 0.7 + self.nz2(cx * 2.1, cy * 2.1) * 0.3
                t.off[k] = max(t.off[k] + (self.nz_big(cx, cy) * amp_big * fr + v * amp) * f * flat, -30.0)   # dips never fill with water
        for k in range(len(t.water)):
            t.water[k] = -89.6 if self.real(k) < -85.0 else None
        self.paint_frost()

    def paint_frost(self):
        t = self.t
        rng = self.rng
        n_a, n_b = Noise(151), Noise(153)
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                cx, cy = canon(x, y)
                layer = t.layer[k]
                real = self.real(k)
                tex = T_SNOW
                v = n_a(cx * 1.2, cy * 1.2)
                if v > 0.4:
                    tex = T_ISNOW
                elif v < -0.5:
                    tex = T_DDIRT if layer == 2 else T_SNOW
                if layer == 2 and n_b(cx * 0.8, cy * 0.8) > 0.6:
                    tex = T_GRASS if rng.random() < 0.5 else T_DIRT
                cd = self.cdist[k]
                if cd <= 1 and not t.ramp[k]:
                    tex = T_RSNOW if rng.random() < 0.5 else T_DIRT
                elif cd == 2 and rng.random() < 0.3:
                    tex = T_DIRT
                if layer == 2 and t.off[k] > 70 and rng.random() < 0.55:
                    tex = T_RSNOW
                if real < -60:
                    tex = T_DICE
                elif real < -15:
                    tex = T_ICE
                if t.ramp[k]:
                    tex = T_DIRT
                t.tex[k] = tex
                t.cliff[k] = 0
                t.det[k] = rng.choice((0, 0, 4, 8, 12))
        # crags: rock
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                cx, cy = canon(x, y)
                if t.layer[k] == 3 and any(math.hypot(cx - a, cy - b) < c + 4 for (a, b, c) in self.crags):
                    t.tex[k] = T_ROCK if rng.random() < 0.6 else T_RSNOW
                    t.cliff[k] = 1
        # tracks along the corridors, courtyards, plazas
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
        for (x1, y1, x2, y2, r) in self.paths:
            n = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
            for i in range(n + 1):
                f = i / float(n)
                x, y = x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
                put(x, y, T_DIRT, 0.8)
                put(x + rng.choice((-1, 1)), y + rng.choice((-1, 1)), T_DDIRT, 0.45)
        for s in self.sites:
            hx, hy = s['hall']
            for y in range(int(hy - 8), int(hy + 9)):
                for x in range(int(hx - 8), int(hx + 9)):
                    dd = math.hypot(x - hx, y - hy)
                    if dd < 5.5:
                        put(x, y, T_DIRT)
                    elif dd < 7.5:
                        put(x, y, T_DDIRT, 0.5)
        for (sid, x, y) in self.shops:
            for yy in range(int(y - 3), int(y + 4)):
                for xx in range(int(x - 3), int(x + 4)):
                    k = t.i(xx, yy)
                    if not t.ramp[k] and self.real(k) > -30 and math.hypot(xx - x, yy - y) < 3.6:
                        t.tex[k] = T_BRICK if math.hypot(xx - x, yy - y) < 2.4 else T_DIRT

    # ------------------------------------------------------------------ forests
    def is_site(self, x, y):
        return any(rrect(x, y, s['c'][0], s['c'][1], SITE_HX, SITE_HY, SITE_R) <= 0.5 for s in self.sites if not s['flat'])

    def forest_density(self, x, y):
        t = self.t
        for (cx, cy, r) in self.clear:
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                return 0.0
        for (x1, y1, x2, y2, r) in self.paths:
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
            if math.hypot(x - (x1 + u * vx), y - (y1 + u * vy)) < r:
                return 0.0
        k = t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        layer = t.layer[k]
        if self.real(k) < -40 or t.ramp[k] or in_lake_band(x, y, 3):
            return 0.0
        for (px, py, rad) in self.ponds:
            if math.hypot(x - px, y - py) < rad + 3:
                return 0.0
        for (rx, ry, d, w) in self.ramps:
            if (x - rx) ** 2 + (y - ry) ** 2 < (w + 6) ** 2:
                return 0.0
        cd = self.cdist[k]
        if layer == 3:
            if self.is_site(x, y):
                return 0.9 if 1 <= cd <= 3 else 0.0
            return 0.0                                        # crags / glacier: no trees
        if math.hypot(x - 128, y - 128) < 24:
            return 0.0
        edge = min(x, y, H - y)
        if edge < MARGIN + 11:
            return 1.0
        if cd <= 1:
            return 0.0
        v = self.nz3(x * 1.6, y * 1.6)
        if v > -0.35:
            return 0.92
        if v > -0.6:
            return 0.5
        return 0.0

    def reachable(self, walk, trees, foot):
        hx, hy = self.sites[0]['mouth']
        s = (int(hx), int(hy))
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

    def place_forest(self):
        t = self.t
        rng = self.rng
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        west = {}
        for iy in range(MARGIN - 3, H - MARGIN + 3):
            for ix in range(MARGIN - 3, W // 2 - 8):
                if (ix, iy) in foot:
                    continue
                dens = self.forest_density(ix + 0.5, iy + 0.5)
                if dens <= 0 or (dens < 1.0 and rng.random() > dens):
                    continue
                lay = [t.layer[t.i(ix + a, iy + b)] for a in (0, 1) for b in (0, 1)]
                if len(set(lay)) > 1:
                    continue
                if any(t.water[t.i(ix + a, iy + b)] is not None for a in (0, 1) for b in (0, 1)):
                    continue
                west[(ix, iy)] = True
        cells = set(west) | {(W - 1 - x, H - 1 - y) for (x, y) in west}
        cells -= foot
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
            x, y = c
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in cells and n not in depth:
                    depth[n] = depth[c] + 1
                    q.append(n)
        keep = sorted(c for c in cells if depth.get(c, 99) <= MAX_DEPTH)
        self.tree_cells = set(keep)
        for (ix, iy) in keep:
            x, y = ix + 0.5 + rng.uniform(-0.25, 0.25), iy + 0.5 + rng.uniform(-0.25, 0.25)
            tid = 'NTtw' if self.nz2(canon(x, y)[0] * 0.5, canon(x, y)[1] * 0.5) > 0.25 else 'WTst'
            self.trees.append((tid, x, y, self.height_at(x, y), rng.uniform(0.9, 1.25), rng.randint(0, 9)))
        for (cx, cy) in keep:
            for a in (0, 1):
                for b in (0, 1):
                    k = t.i(cx + a, cy + b)
                    if t.tex[k] in (T_SNOW, T_ISNOW) and rng.random() < 0.5:
                        t.tex[k] = T_DDIRT if rng.random() < 0.3 else T_ISNOW

    def drop_unreachable_camps(self):
        """creep camps that ended up in a pocket nobody can walk to are removed"""
        walk = self.cell_walkable_terrain()
        foot = self.footprint_cells()
        reach = self.reachable(walk, self.tree_cells, foot)
        keep = []
        for c in self.camps:
            x, y = int(c[0]), int(c[1])
            ok = any(reach[(y + dy) * W + x + dx] for dx in range(-3, 4) for dy in range(-3, 4)
                     if 0 <= x + dx < W and 0 <= y + dy < H)
            if ok:
                keep.append(c)
        self.camps = keep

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

        def path_dist(x, y):
            best = 99.0
            for (x1, y1, x2, y2, r) in self.paths:
                vx, vy = x2 - x1, y2 - y1
                L2 = vx * vx + vy * vy
                u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
                best = min(best, math.hypot(x - (x1 + u * vx), y - (y1 + u * vy)) - r)
            return best

        # crags: rocks, ice claws, snowy rocks (they are unreachable anyway)
        for (a, b, c) in self.crags:
            for (cx, cy) in ((a, b), rot((a, b))):
                for _ in range(int(c * c * 1.3)):
                    px, py = cx + rng.uniform(-c, c), cy + rng.uniform(-c, c)
                    if ok_flat(px, py) and t.layer[t.i(int(px), int(py))] == 3:
                        did = rng.choice(('IRrs', 'NRrk', 'NRic', 'IRrs'))
                        dec.append((did, px, py, self.height_at(px, py), rng.uniform(0.9, 1.4), rng.randint(0, 9), rng.uniform(0, 6.28)))
        # scattered boulders, bones, ice blocks off the corridors
        for _ in range(900):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3):
                continue
            cx, cy = canon(px, py)
            if path_dist(cx, cy) < 2.0 or any((cx - a) ** 2 + (cy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            if in_lake_band(cx, cy, 4):
                continue
            k = rng.random()
            if k < 0.45:
                dec.append(('IRrs', px, py, self.height_at(px, py), rng.uniform(0.8, 1.2), rng.randint(0, 9), rng.uniform(0, 6.28)))
            elif k < 0.65:
                dec.append(('IRic', px, py, self.height_at(px, py), rng.uniform(0.8, 1.2), rng.randint(0, 3), rng.uniform(0, 6.28)))
            elif k < 0.85:
                dec.append(('NRic', px, py, self.height_at(px, py), rng.uniform(0.8, 1.2), rng.randint(0, 9), rng.uniform(0, 6.28)))
            else:
                dec.append(('NObo', px, py, self.height_at(px, py), rng.uniform(0.8, 1.2), rng.randint(0, 9), rng.uniform(0, 6.28)))
        # floating ice and icebergs on the lake and ponds
        for y in range(MARGIN + 2, H - MARGIN - 2):
            for _ in range(2):
                px = lake_x(y) + rng.uniform(-lake_w(y), lake_w(y))
                py = y + rng.random()
                k = t.i(int(px), int(py))
                if t.water[k] is None:
                    continue
                real = self.real(k)
                if real < -150 and rng.random() < 0.12:
                    dec.append((rng.choice(('NWi3', 'NWi4')), px, py, -89.6, rng.uniform(0.7, 1.0), 0, rng.uniform(0, 6.28)))
                elif rng.random() < 0.3:
                    dec.append(('IWie', px, py, -89.6, rng.uniform(0.8, 1.2), rng.randint(0, 3), rng.uniform(0, 6.28)))
        # torches at every ramp, fire pits and ruins in the base sites
        for (rx, ry, d, w) in self.ramps:
            if isinstance(d, tuple):
                ox, oy = -d[1], d[0]
            else:
                ox, oy = (0, 1) if d[0] == 'x' or d[1:2] == 'x' else (1, 0)
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    dec.append(('LOtz', px, py, self.height_at(px, py), 1.0, 0, 0.0))
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            for (a, b, did) in ((-7, 7, 'NOfp'), (7, -7, 'NObc'), (-8, -6, 'NOok'), (6, 8, 'LObz')):
                for (px, py) in ((cx + a, cy + b), rot((cx + a, cy + b))):
                    if ok_flat(px, py, 1):
                        dec.append((did, px, py, self.height_at(px, py), 1.0, rng.randint(0, 1), rng.uniform(0, 6.28)))
        for _ in range(40):
            px, py = rng.uniform(MARGIN + 10, W - MARGIN - 10), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if ok_flat(px, py):
                dec.append(('AObd', px, py, self.height_at(px, py), 1.0, 0, rng.uniform(0, 6.28)))

    # ------------------------------------------------------------------ script / lobby config
    def make_cfg(self):
        halls_w = [self.world(*s['hall']) for s in self.sites]
        halls_e = [self.world(*rot(s['hall'])) for s in self.sites]
        self.cfg = dict(
            title='Frostfall 6v6 - AI Wars',
            file='(12)Frostfall_6v6_AI.w3x',
            light='N',
            forces=('Frost Legion', 'Ice Clans'),
            amb_day='NorthrendDay', amb_night='NorthrendNight',
            fog=(3000.0, 8500.0, 0.78, 0.84, 0.95),
            weather=[('SNls', (-W * 64.0 + 700, -H * 64.0 + 700, W * 64.0 - 700, H * 64.0 - 700)),
                     ('SNhs', (-2200.0, -2200.0, 2200.0, 2200.0))],
            sites=[halls_w, halls_e],
            desc_script='6 vs 6 in frozen Northrend. RANDOM SPAWNS: each team gets a random half of the map and every player a '
                        'random base among nine sites; empty sites become guarded expansions. Frozen lake with five crossings, '
                        'central glacier with relics and dragons. Host chooses an AI difficulty tier (8 levels).',
            desc_lobby='6 vs 6 on a 256x256 Northrend map with RANDOM SPAWNS: every team gets a random half and every player a random '
                       'one of nine bases. %d gold mines, frozen lake with five crossings, central glacier with dragons, '
                       '50 marketplace items + 10 rare relics, 12 legendary items. Host picks one of 8 AI difficulty tiers.' % len(self.mines),
        )


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = FrostLayout()
    print('built in %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, crags %d, ponds %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.crags), len(lay.ponds)))
    for s in lay.sites:
        print('site', s['c'], 'ramp', s['d'])
    print('\n'.join(lay.problems) or 'no placement problems')
