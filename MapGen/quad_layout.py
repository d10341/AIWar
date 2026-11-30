"""Four Realms 6v6 - four corners with three bases each (3v3v3v3 style) played as 6 vs 6, one theme per corner.

The map has four-fold rotational symmetry (90 degrees around the centre), so every corner has the same shape and
any pairing of corners is fair.  At game start the script pairs the corners at random (diagonal, south/north or
west/east) and gives each team two corners; every player gets a random base of those six.
Corners: SW desert (Barrens), SE jungle (Sunken Ruins), NE snow (Northrend), NW autumn (Lordaeron Fall).
An icy-blue sea separates the corners; shallow fords link each corner to its neighbours and to the central keep.
"""
import collections
import math
import random
from wc3map import Terrain
import layout as base
from layout import rrect, smooth, Noise
import sites_layout as SL
import frost_layout
import autumn_layout

W = H = 256
MARGIN = 6
SITE_H, SITE_R = 12, 4
CORNER = (58.0, 58.0)
CORNER_R = 50.0
CENTER_R = 30.0
FORD = 3.6
PER_CORNER = 3

GROUND = ['Bdsr', 'Bdsd', 'Bdrh', 'Zgrs', 'Zvin', 'Zdtr', 'Nsnw', 'Nice', 'Ndrd', 'Fgrs', 'Fgrd', 'Fdro', 'Zsan', 'Vcbp', 'Vstp', 'Ldrt']
G = {n: i for i, n in enumerate(GROUND)}

THEMES = [
    dict(name='South-West (desert)', base='Bdsr', alt='Bdsd', rough='Bdrh', dirt='Ldrt', shore='Zsan', cliff=0,
         tree='BTtw', camps=SL.THEMES['desert']['camps'], merc='nmr4', weather='WNcw',
         ids=dict(rock=('BRrk', 10), blocker=('BPca', 10), cover=None, cover2=None, torch=('LObz', 1), prop=('BOtt', 2), prop2=('BSrc', 2))),
    dict(name='South-East (jungle)', base='Zgrs', alt='Zvin', rough='Zdtr', dirt='Ldrt', shore='Zsan', cliff=0,
         tree='ZTtw', camps=SL.THEMES['jungle']['camps'], merc='nmrc', weather='RLlr',
         ids=dict(rock=('ZRrk', 10), blocker=('ZPms', 6), cover=('ZPfw', 5), cover2=('ZPsh', 3), torch=('ZObz', 2), prop=('ZOst', 2), prop2=('ZOrp', 5))),
    dict(name='North-East (snow)', base='Nsnw', alt='Nice', rough='Ndrd', dirt='Ndrd', shore='Nice', cliff=1,
         tree='WTst', camps=frost_layout.CAMPS, merc='nmr7', weather='SNls',
         ids=dict(rock=('IRrs', 10), blocker=('IRic', 4), cover=None, cover2=None, torch=('LOtz', 1), prop=('NOok', 1), prop2=('NObc', 2))),
    dict(name='North-West (autumn)', base='Fgrs', alt='Fgrd', rough='Fdro', dirt='Ldrt', shore='Zsan', cliff=0,
         tree='FTtw', camps=autumn_layout.CAMPS, merc='nmer', weather='LRaa',
         ids=dict(rock=('LRrk', 10), blocker=('LOhb', 5), cover=('ZPfw', 5), cover2=('ZPsh', 3), torch=('LOlp', 2), prop=('LSwl', 1), prop2=('LOh1', 2))),
]

HALF = dict(base.HALF)
for _t in THEMES:
    HALF[_t['merc']] = 1.5


def R(p):
    """rotate 90 degrees around the centre: SW -> SE -> NE -> NW"""
    return (W - p[1], p[0])


def Rinv(p):
    return (p[1], W - p[0])


def in_c0(x, y):
    return x < W / 2.0 and y <= H / 2.0


def quad(x, y):
    """(index 0..3 of the corner a point belongs to, canonical coordinates)"""
    p = (x, y)
    for k in range(4):
        if in_c0(*p):
            return k, p
        p = Rinv(p)
    return 0, (x, y)          # the exact centre


def images(p):
    out = [p]
    for _ in range(3):
        out.append(R(out[-1]))
    return out


def rot_dir(d):
    return (-d[1], d[0])


class QuadLayout(base.Layout):
    MARGIN = MARGIN
    MAX_DEPTH = 10

    def __init__(self, seed=6161):
        self.rng = random.Random(seed)
        self.t = Terrain(W, H, 'L', GROUND, ['CLdi', 'CNsn'], (MARGIN, MARGIN, MARGIN, MARGIN))
        self.starts = [None] * 12
        self.mines, self.shops, self.camps = [], [], []
        self.ramps, self.trees, self.decor = [], [], []
        self.clear, self.foot, self.problems, self.paths = [], [], [], []
        self.camp_tables = THEMES[0]['camps']
        self.nz1, self.nz2, self.nz3 = Noise(seed + 1), Noise(seed + 2), Noise(seed + 3)
        self.nz_big = Noise(seed + 4, 5, 0.025, 0.07)
        self.place_sites()
        self.build_layers()
        self.place_nodes()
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

    # ------------------------------------------------------------------ symmetry hooks
    def canonical(self, x, y):
        return in_c0(x, y)

    def canon(self, x, y):
        return quad(x, y)[1]

    def point_images(self, x, y):
        return images((x, y))

    def cell_images(self, x, y):
        out = [(x, y)]
        for _ in range(3):
            a, b = out[-1]
            out.append((W - 1 - b, a))
        return out

    def camp_table_at(self, x, y):
        return THEMES[quad(x, y)[0]]['camps']

    def theme_at(self, x, y):
        return THEMES[quad(x, y)[0]]

    # ------------------------------------------------------------------ sites
    def place_sites(self):
        r = random.Random(1313)
        best = None
        for attempt in range(4000):
            pts = []
            tries = 0
            while len(pts) < PER_CORNER and tries < 300:
                tries += 1
                ang, rad = r.uniform(0, 6.283), r.uniform(0, CORNER_R - 18)
                x, y = int(round(CORNER[0] + math.cos(ang) * rad)), int(round(CORNER[1] + math.sin(ang) * rad))
                if not (22 <= x <= 100 and 22 <= y <= 100):
                    continue
                allp = [q for p in pts + [(x, y)] for q in images(p)]
                if all(math.hypot(a[0] - b[0], a[1] - b[1]) >= 40 for i, a in enumerate(allp) for b in allp[i + 1:]):
                    pts.append((x, y))
            if len(pts) < PER_CORNER:
                continue
            allp = [q for p in pts for q in images(p)]
            md = min(math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(allp) for b in allp[i + 1:])
            if best is None or md > best[0]:
                best = (md, pts)
        if best is None:
            raise SystemExit('could not place the base sites')
        self.sites = [dict(c=p) for p in sorted(best[1])]
        flat_i = random.Random(99).randrange(PER_CORNER)
        allc = [q for s in self.sites for q in images(s['c'])]
        for i, s in enumerate(self.sites):
            s['flat'] = True                 # all bases are flat ground (no start plateaus)
            s['d'] = self.pick_dir(s['c'], allc)

    def pick_dir(self, c, allc):
        cx, cy = c
        rr = random.Random(cx * 1000 + cy)
        best = None
        for d in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            mx, my = cx + d[0] * (SITE_H + 13), cy + d[1] * (SITE_H + 13)
            nx_, ny_ = cx + d[0] * (SITE_H + 17), cy + d[1] * (SITE_H + 17)
            if math.hypot(nx_ - CORNER[0], ny_ - CORNER[1]) > CORNER_R - 12:
                continue
            if any(rrect(mx, my, a, b, SITE_H, SITE_H, SITE_R) < 9 for (a, b) in allc if (a, b) != (cx, cy)):
                continue
            vx, vy = CORNER[0] - cx, CORNER[1] - cy
            n = math.hypot(vx, vy) or 1
            score = (d[0] * vx + d[1] * vy) / n + rr.uniform(0, 1.0)
            if best is None or score > best[0]:
                best = (score, d)
        if best is None:
            raise SystemExit('no ramp direction for site %r' % (c,))
        return best[1]

    def site_images(self):
        """all 12 sites as (centre, dir, flat, hall, corner index)"""
        out = []
        for s in self.sites:
            c, d = s['c'], s['d']
            for k in range(4):
                out.append((c, d, s['flat'], (c[0] - 2 * d[0], c[1] - 2 * d[1]), k))
                c, d = R(c), rot_dir(d)
        return out

    # ------------------------------------------------------------------ land, sea, fords
    def build_layers(self):
        t = self.t
        n1 = Noise(911, 5)
        discs = [(CORNER[0], CORNER[1], CORNER_R)]
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            discs.append((cx, cy, 21.0))
            discs.append((cx + dx * (SITE_H + 12), cy + dy * (SITE_H + 12), 14.0))
        rng = random.Random(33)
        islets = []
        full = [q + (c,) for (a, b, c) in discs for q in images((a, b))] + [(128.0, 128.0, CENTER_R)]
        tries = 0
        while len(islets) < 2 and tries < 8000:
            tries += 1
            x, y, rr = rng.uniform(14, 124), rng.uniform(14, 124), rng.uniform(8.0, 10.5)
            if not in_c0(x, y):
                continue
            allf = full + [q + (c,) for (a, b, c) in islets for q in images((a, b))]
            if any(math.hypot(x - a, y - b) < rr + c + 6 for (a, b, c) in allf):
                continue
            if any(math.hypot(x - a, y - b) < 2 * rr + 8 for (a, b) in images((x, y))[1:]):
                continue
            islets.append((x, y, rr))
        self.islets = islets
        discs_all = full + [q + (c,) for (a, b, c) in islets for q in images((a, b))]
        self.discs = discs_all
        links = [(CORNER, (128.0, 128.0)), (CORNER, R(CORNER))]
        for (x, y, rr) in islets:
            cands = [(a, b) for (a, b, c) in full]
            for q in sorted(cands, key=lambda q: math.hypot(q[0] - x, q[1] - y))[:2]:
                links.append(((x, y), q))
        links_all = []
        for (A, B) in links:
            for k in range(4):
                links_all.append((A, B))
                A, B = R(A), R(B)
        self.links = links_all

        def radius(P):
            for (a, b, c) in discs_all:
                if abs(a - P[0]) < 0.6 and abs(b - P[1]) < 0.6:
                    return c
            return 10.0
        self.fords = []
        for (A, B) in links_all:
            ra, rb = radius(A), radius(B)
            d = math.hypot(B[0] - A[0], B[1] - A[1])
            ux, uy = (B[0] - A[0]) / d, (B[1] - A[1]) / d
            self.fords.append((A[0] + ux * (ra - 4), A[1] + uy * (ra - 4), B[0] - ux * (rb - 4), B[1] - uy * (rb - 4)))
        self.landpt = bytearray(t.nx * t.ny)
        for y in range(t.ny):
            for x in range(t.nx):
                cx, cy = self.canon(x, y)
                wob = 3.0 * n1(cx * 0.8, cy * 0.8)
                land = any(abs(x - a) < c + 5 and abs(y - b) < c + 5 and math.hypot(x - a, y - b) + wob < c for (a, b, c) in discs_all)
                if not (MARGIN + 3 <= x <= W - MARGIN - 3 and MARGIN + 3 <= y <= H - MARGIN - 3):
                    land = False
                self.landpt[t.i(x, y)] = 1 if land else 0
        self.wdist = self.grid_distance(lambda k: not self.landpt[k])
        raised = [(c, d) for (c, d, flat, hall, k) in self.site_images() if not flat]
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                v = 2
                if self.landpt[k]:
                    for (c, d) in raised:
                        if abs(x - c[0]) < SITE_H + 3 and abs(y - c[1]) < SITE_H + 3 and rrect(x, y, c[0], c[1], SITE_H, SITE_H, SITE_R) <= 0:
                            v = 3
                            break
                    if rrect(x, y, 128, 128, 11, 11, 4) <= 0:
                        v = 3
                t.layer[k] = v
        for _ in range(2):
            self.clean_layers()
        for (c, d) in raised:
            self.ramp_dir(c, d, SITE_H)
        for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            self.ramp_dir((128, 128), d, 11)
        self.cdist = self.cliff_distance()

    def ramp_dir(self, c, d, half):
        t = self.t
        cx, cy = c
        if d[0]:
            xh = cx + d[0] * half
            self.make_ramp(xh, [xh + d[0], xh + 2 * d[0]], cy - 3, cy + 3)
            rc = (xh + d[0] * 1.0, float(cy))
        else:
            yh = cy + d[1] * half
            hi = t.layer[t.i(cx, yh)]
            for x in range(cx - 3, cx + 4):
                t.layer[t.i(x, yh)] = hi
                t.ramp[t.i(x, yh)] = True
                for y in (yh + d[1], yh + 2 * d[1]):
                    t.layer[t.i(x, y)] = hi - 1
                    t.ramp[t.i(x, y)] = True
            rc = (float(cx), yh + d[1] * 1.0)
        self.ramps.append((rc[0], rc[1], d, 3))

    def grid_distance(self, is_source):
        t = self.t
        dist = [99] * (t.nx * t.ny)
        q = collections.deque()
        for k in range(t.nx * t.ny):
            if is_source(k):
                dist[k] = 0
                q.append(k)
        while q:
            k = q.popleft()
            if dist[k] >= 20:
                continue
            x, y = k % t.nx, k // t.nx
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < t.nx and 0 <= yy < t.ny:
                    kk = t.i(xx, yy)
                    if dist[kk] > dist[k] + 1:
                        dist[kk] = dist[k] + 1
                        q.append(kk)
        return dist

    @staticmethod
    def seg_dist(x, y, x1, y1, x2, y2):
        vx, vy = x2 - x1, y2 - y1
        L2 = vx * vx + vy * vy
        u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
        return math.hypot(x - (x1 + u * vx), y - (y1 + u * vy))

    def dry(self, x, y, margin):
        k = self.t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        return self.landpt[k] and self.wdist[k] >= margin

    # ------------------------------------------------------------------ nodes
    def add_foot(self, kind, x, y, half):
        for (a, b) in images((x, y)):
            self.foot.append((kind, a, b, half))

    def add_mine(self, x, y, amount, tag):
        for (a, b) in images((x, y)):
            self.mines.append((a, b, amount, tag))
            self.foot.append(('ngol', a, b, 2.0))
        self.clear.append((x, y, 7.0))

    def add_shop(self, sid, x, y):
        for k, (a, b) in enumerate(images((x, y))):
            real_id = THEMES[k]['merc'] if sid == 'MERC' else sid
            self.shops.append((real_id, a, b))
            self.foot.append((real_id, a, b, 1.5))
        self.clear.append((x, y, 6.5))

    def spot_ok(self, x, y, half, extra_gap, plateau_ok=False):
        t = self.t
        if not in_c0(x, y):
            return False
        lay0 = None
        for yy in range(int(math.floor(y - half - 1)), int(math.ceil(y + half + 1)) + 1):
            for xx in range(int(math.floor(x - half - 1)), int(math.ceil(x + half + 1)) + 1):
                if not t.inb(xx, yy):
                    return False
                k = t.i(xx, yy)
                if t.ramp[k] or self.cdist[k] <= 1 or not self.landpt[k] or self.wdist[k] < 3:
                    return False
                if lay0 is None:
                    lay0 = t.layer[k]
                elif t.layer[k] != lay0:
                    return False
        if lay0 != 2 and not plateau_ok:
            return False
        if any(max(abs(x - a), abs(y - b)) < 2 * half + 4 for (a, b) in images((x, y))[1:]):
            return False
        for (k, fx, fy, h) in self.foot:
            if max(abs(x - fx), abs(y - fy)) - h - half < 1.0 + extra_gap:
                return False
        return True

    def place_nodes(self):
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            px, py = -dy, dx
            hx, hy = cx - 2 * dx, cy - 2 * dy
            s['hall'] = (hx, hy)
            self.add_foot('hall', hx, hy, 2.0)
            gold = (20000, 22000) if s['flat'] else (16000, 18000)
            self.add_mine(hx - 4.5 * dx + 4 * px, hy - 4.5 * dy + 4 * py, gold[0], 'site')
            self.clear.append((hx, hy, 10.0))
            ex, ey = cx + dx * SITE_H, cy + dy * SITE_H
            s['mouth'] = (ex + dx * 5, ey + dy * 5)
            placed = False
            for dist in (10, 12, 9, 14):
                for side in (1, -1):
                    nhx, nhy = ex + dx * dist + side * px * 2, ey + dy * dist + side * py * 2
                    mx, my = nhx + dx * 4.5 + side * px * 4, nhy + dy * 4.5 + side * py * 4
                    if self.spot_ok(nhx, nhy, 2.0, 0.0) and self.spot_ok(mx, my, 2.0, 0.0):
                        self.add_foot('hall', nhx, nhy, 2.0)
                        self.add_mine(mx, my, gold[1], 'natural')
                        self.clear.append((nhx, nhy, 7.5))
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                self.problems.append('no natural expansion for site %r' % ((cx, cy),))
            if s['flat']:
                self.clear.append((cx, cy, 17.0))
        # starts: team 0 = SW + NE corners, team 1 = SE + NW (the script re-pairs the corners at random)
        si = self.site_images()
        by_corner = [[self.world(*h) for (c, d, f, h, k) in si if k == kk] for kk in range(4)]
        self.corner_halls = by_corner
        order0 = by_corner[0] + by_corner[2]
        order1 = by_corner[1] + by_corner[3]
        for i in range(6):
            self.starts[i] = order0[i]
            self.starts[6 + i] = order1[i]
        # centre keep: 50k mine and four armories
        self.mines.append((128.0, 128.0, 50000, 'center'))
        self.foot.append(('ngol', 128.0, 128.0, 2.0))
        for (a, b) in images((121.5, 121.5)):
            self.shops.append(('n000', a, b))
            self.foot.append(('n000', a, b, 1.5))
        self.clear.append((128.0, 128.0, 13.0))
        # corner shops, spread out
        mouths = [s['mouth'] for s in self.sites]
        for sid in ('nmrk', 'ntav', 'MERC', 'ngme', 'nfoh'):
            best = None
            for y in range(10, 126, 2):
                for x in range(10, 126, 2):
                    if not self.spot_ok(x + 0.5, y + 0.5, 1.5, 2.0):
                        continue
                    others = [(a, b) for (_, a, b) in self.shops] + [(128.0, 128.0)]
                    d_shop = min(math.hypot(x - a, y - b) for a, b in others)
                    d_mouth = min(math.hypot(x - a, y - b) for a, b in mouths)
                    sc = min(d_shop, 40) + min(d_mouth, 16)
                    if best is None or sc > best[0]:
                        best = (sc, x + 0.5, y + 0.5)
            if best is None:
                self.problems.append('no room for shop ' + sid)
                continue
            self.add_shop(sid, best[1], best[2])
        # treasure on the islets
        for (x, y, rr) in self.islets:
            done = False
            for r_ in range(0, 5):
                for (ox, oy) in ((0, 0), (r_, 0), (-r_, 0), (0, r_), (0, -r_)):
                    if done:
                        break
                    mx, my = x + ox, y + oy
                    if self.spot_ok(mx, my, 2.0, 3.0):
                        self.add_mine(mx, my, 25000, 'treasure')
                        done = True
            if not done:
                self.problems.append('no room for the islet mine at %r' % ((x, y),))
        # tree-free trails: site mouths to their neighbours and to the fords
        allm = [q for m in mouths for q in images(m)]
        for m in mouths:
            for q in sorted(allm, key=lambda q: math.hypot(q[0] - m[0], q[1] - m[1]))[1:3]:
                self.paths.append((m[0], m[1], q[0], q[1], 3.5))
        for (sid, x, y) in self.shops:
            if in_c0(x, y):
                m = min(allm, key=lambda q: math.hypot(q[0] - x, q[1] - y))
                self.paths.append((x, y, m[0], m[1], 3.0))
        self.flat_pts = ([(m[0], m[1], 6.0, 11.0) for m in self.mines] + [(s[1], s[2], 4.0, 8.0) for s in self.shops] +
                         [(f[1], f[2], f[3] + 2.0, f[3] + 6.0) for f in self.foot])
        for s in self.sites:
            if s['flat']:
                self.flat_pts += [(a, b, 15.0, 23.0) for (a, b) in images(s['c'])]

    # ------------------------------------------------------------------ heights and paint
    def build_relief(self):
        t = self.t
        land_d = self.grid_distance(lambda k: self.landpt[k])
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if self.landpt[k]:
                    continue
                d = land_d[k]
                off = -40.0 - 195.0 * smooth((d - 1.0) / 5.0) if d >= 1 else -20.0
                fd = min(self.seg_dist(x, y, *f) for f in self.fords)
                if fd < FORD + 2.5:
                    w = 1.0 - smooth((fd - FORD) / 2.5)
                    off = off * (1 - w) + max(off, -112.0) * w
                t.off[k] = off
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if not self.landpt[k] or t.ramp[k]:
                    continue
                f = smooth((self.cdist[k] - 2.0) / 5.0) * smooth((self.wdist[k] - 1.0) / 6.0)
                if f <= 0:
                    continue
                cx, cy = self.canon(x, y)
                amp_big, amp = (65.0, 22.0) if t.layer[k] == 2 else (25.0, 12.0)
                flat = 1.0
                for (px, py, r0, r1) in self.flat_pts:
                    if abs(x - px) < r1 and abs(y - py) < r1:
                        flat = min(flat, smooth((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
                v = self.nz1(cx, cy) * 0.7 + self.nz2(cx * 2.1, cy * 2.1) * 0.3
                t.off[k] = max(t.off[k] + (self.nz_big(cx, cy) * amp_big + v * amp) * f * flat, -25.0)
        for k in range(len(t.water)):
            t.water[k] = -89.6 if self.real(k) < -85.0 else None
        self.paint()

    def paint(self):
        t = self.t
        rng = self.rng
        n_a, n_b, n_e = Noise(151), Noise(153), Noise(157)
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                cx, cy = self.canon(x, y)
                # theme regions with a ragged border (the noise is evaluated canonically, so the map stays symmetric)
                e = 5.0 * n_e(cx * 0.35, cy * 0.35)
                th = self.theme_at(x + e, y - e)
                real = self.real(k)
                v = n_a(cx * 1.2, cy * 1.2)
                tex = G[th['alt']] if v > 0.3 else G[th['base']]
                if t.layer[k] == 2 and n_b(cx * 0.8, cy * 0.8) > 0.55:
                    tex = G[th['rough']]
                cd = self.cdist[k]
                if cd <= 1 and not t.ramp[k]:
                    tex = G[th['rough']] if rng.random() < 0.5 else G[th['dirt']]
                elif cd == 2 and rng.random() < 0.3:
                    tex = G[th['dirt']]
                if real < -20:
                    tex = G[th['shore']]
                if t.ramp[k]:
                    tex = G[th['dirt']]
                t.tex[k] = tex
                t.cliff[k] = self.theme_at(x, y)['cliff']
                t.det[k] = rng.choice((0, 0, 4, 8, 12))
        for (x1, y1, x2, y2, r) in self.paths:
            n = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
            for i in range(n + 1):
                f = i / float(n)
                for (px, py) in images((x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)):
                    k = t.i(int(round(px)), int(round(py)))
                    if not t.ramp[k] and self.cdist[k] > 1 and self.real(k) > -30 and rng.random() < 0.8:
                        t.tex[k] = G[self.theme_at(px, py)['dirt']]
        for (sid, x, y) in self.shops + [('c', 128.0, 128.0)]:
            for yy in range(int(y - 3), int(y + 4)):
                for xx in range(int(x - 3), int(x + 4)):
                    k = t.i(xx, yy)
                    if not t.ramp[k] and self.real(k) > -30 and math.hypot(xx - x, yy - y) < 3.6:
                        t.tex[k] = G['Vstp'] if math.hypot(xx - x, yy - y) < 2.4 else G['Vcbp']

    # ------------------------------------------------------------------ forest
    def forest_density(self, x, y):
        t = self.t
        k = t.i(int(round(x)), int(round(y)))
        if not self.landpt[k] or self.real(k) < -20 or t.ramp[k]:
            return 0.0
        for (a, b) in [q for s in self.sites for q in images(s['c'])]:
            if math.hypot(x - a, y - b) < 21 and t.layer[k] != 3:
                return 0.0
        for (cx, cy, r) in self.clear:
            for (a, b) in images((cx, cy)):
                if (x - a) ** 2 + (y - b) ** 2 < r * r:
                    return 0.0
        for (x1, y1, x2, y2, r) in self.paths:
            for k_ in range(4):
                if self.seg_dist(x, y, x1, y1, x2, y2) < r:
                    return 0.0
                (x1, y1), (x2, y2) = R((x1, y1)), R((x2, y2))
        for (A, B) in self.links:
            if self.seg_dist(x, y, A[0], A[1], B[0], B[1]) < FORD + 1.5:
                return 0.0
        for (rx, ry, d, w) in self.ramps:
            if (x - rx) ** 2 + (y - ry) ** 2 < (w + 6) ** 2:
                return 0.0
        if math.hypot(x - 128, y - 128) < 24:
            return 0.0
        cd = self.cdist[k]
        if t.layer[k] == 3:
            return 0.9 if 1 <= cd <= 3 else 0.0
        if cd <= 1:
            return 0.0
        if 3 <= self.wdist[k] <= 7:
            return 0.85
        v = self.nz3(x * 1.6, y * 1.6)
        return 0.93 if v > -0.25 else (0.5 if v > -0.45 else 0.0)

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
        canon_cells = []
        for iy in range(MARGIN - 3, H // 2 + 1):
            for ix in range(MARGIN - 3, W // 2):
                x, y = ix + 0.5, iy + 0.5
                if not in_c0(x, y) or (ix, iy) in foot:
                    continue
                dens = self.forest_density(x, y)
                if dens <= 0 or (dens < 1.0 and rng.random() > dens):
                    continue
                lay = [t.layer[t.i(ix + a, iy + b)] for a in (0, 1) for b in (0, 1)]
                if len(set(lay)) > 1 or any(t.water[t.i(ix + a, iy + b)] is not None for a in (0, 1) for b in (0, 1)):
                    continue
                canon_cells.append((ix, iy))
        cells = {c for (x, y) in canon_cells for c in self.cell_images(x, y)} - foot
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
        keep = sorted(c for c in cells if depth.get(c, 99) <= self.MAX_DEPTH)
        self.tree_cells = set(keep)
        for (ix, iy) in keep:
            x, y = ix + 0.5 + rng.uniform(-0.25, 0.25), iy + 0.5 + rng.uniform(-0.25, 0.25)
            th = self.theme_at(x, y)
            self.trees.append((th['tree'], x, y, self.height_at(x, y), rng.uniform(0.85, 1.2), rng.randint(0, 9)))

    # ------------------------------------------------------------------ decoration (made canonically, themed per corner)
    def place_decor(self):
        t = self.t
        rng = self.rng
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

        items = []                                       # (kind, x, y, scale, angle, varseed) canonical
        for _ in range(1600):
            px, py = rng.uniform(MARGIN + 2, 127), rng.uniform(MARGIN + 2, 127)
            if ok_flat(px, py):
                items.append(('cover' if rng.random() < 0.55 else 'cover2', px, py))
        for _ in range(260):
            px, py = rng.uniform(MARGIN + 2, 127), rng.uniform(MARGIN + 2, 127)
            if not ok_flat(px, py, 3) or not self.dry(px, py, 3):
                continue
            if any(self.seg_dist(px, py, x1, y1, x2, y2) < r + 2 for (x1, y1, x2, y2, r) in self.paths):
                continue
            if any((px - a) ** 2 + (py - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            if any(self.seg_dist(px, py, *f) < FORD + 3 for f in self.fords):
                continue
            items.append(('rock' if rng.random() < 0.6 else 'blocker', px, py))
        for (rx, ry, d, w) in self.ramps:
            if not in_c0(rx, ry):
                continue
            ox, oy = -d[1], d[0]
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    items.append(('torch', px, py))
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), kind in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), ('prop', 'prop2', 'prop', 'prop2')):
                if ok_flat(cx + a, cy + b, 1):
                    items.append((kind, cx + a, cy + b))
        for (kind, px, py) in items:
            sc, ang, vr = rng.uniform(0.85, 1.2), rng.uniform(0, 6.28), rng.random()
            for (x, y) in images((px, py)):
                spec = self.theme_at(x, y)['ids'].get(kind)
                if spec is None:
                    continue
                did, nvar = spec
                self.decor.append((did, x, y, self.height_at(x, y), sc, int(vr * nvar) % nvar, ang))
        for _ in range(60):
            px, py = rng.uniform(MARGIN + 3, W - MARGIN - 3), rng.uniform(MARGIN + 3, H - MARGIN - 3)
            k = t.i(int(px), int(py))
            if t.water[k] is not None and self.real(k) < -150:
                self.decor.append(('AWfs', px, py, -89.6, 1.0, 0, rng.uniform(0, 6.28)))

    # ------------------------------------------------------------------ config
    def make_cfg(self):
        hw, hh = W * 64.0 - 700, H * 64.0 - 700
        rects = [(-hw, -hh, 0.0, 0.0), (0.0, -hh, hw, 0.0), (0.0, 0.0, hw, hh), (-hw, 0.0, 0.0, hh)]
        self.cfg = dict(
            title='Four Realms 6v6 - AI Wars', file='(12)FourRealms_6v6_AI.w3x', light='L',
            forces=('Dawn Coalition', 'Dusk Coalition'),
            amb_day='LordaeronSummerDay', amb_night='LordaeronSummerNight',
            fog=(3400.0, 9500.0, 0.70, 0.72, 0.76),
            weather=[(THEMES[k]['weather'], rects[k]) for k in range(4)],
            sites=None,
            corners=[(THEMES[k]['name'], self.corner_halls[k]) for k in range(4)],
            desc_script='6 vs 6 in four realms (3 bases per corner: desert, jungle, snow, autumn) around a central keep. RANDOM '
                        'CORNERS: each game pairs the corners at random (diagonal, south/north or west/east); every player '
                        'gets a random base of the two corners of his team. Host chooses an AI difficulty tier (8 levels).',
            desc_lobby='6 vs 6 played 3v3v3v3 style: four corner realms (desert, jungle, snow, autumn) with three bases each, '
                       'linked by fords around a central keep. Corners are paired at random every game. %d gold mines, '
                       '50 marketplace items + 10 rare relics, 12 legendary items, 8 AI difficulty tiers.' % len(self.mines),
        )


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = QuadLayout()
    print('quad: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, islets %d, carved %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.islets), lay.carved))
    print('\n'.join(lay.problems) or 'no placement problems')
