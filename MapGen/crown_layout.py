"""Frozen Crown 6v6 - an original Icecrown Glacier map in the spirit of the classic corner-continent 12 player maps.

Four corner continents (four base sites each) and a central citadel continent sit in an icy sea; shallow ice fords
connect them.  Random-spawn rules of the other site maps: the two WEST corners form one half, the two EAST
corners the other; every team gets a random half, every player a random one of its eight sites.
Point symmetric 256x256.
"""
import collections
import math
import random
import sites_layout as SL
from sites_layout import SitesLayout, W, H, MARGIN, SITE_HX, SITE_HY, SITE_R, CENTER
from layout import rrect, smooth, Noise, rot
import frost_layout

SL.THEMES['crown'] = dict(
    tileset='I', light='I', split='vertical',
    ground=['Isnw', 'Idrt', 'Idtr', 'Iice', 'Idki', 'Irbk', 'Itbk', 'Ibkb', 'Nsnw', 'Ndrd'],
    roles=dict(base='Isnw', alt='Nsnw', dirt='Idrt', rough='Idtr', gdirt='Ndrd', shore='Iice', plaza='Irbk',
               plaza2='Itbk', leaves='Nsnw', crag='Idki', grass='Iice'),
    cliffs=['CIsn', 'CIrb'],
    trees=[('ITtw', 1.0)], tree_scale=(0.85, 1.1),
    forest=(-0.3, -0.5, 0.93, 0.5), border_forest=0, max_depth=12,
    n_crags=0, n_ponds=0, pond_r=(4.0, 6.0),
    merc='nmr7',
    camps=frost_layout.CAMPS,
    cfg=dict(
        title='Frozen Crown 6v6 - AI Wars', file='(12)FrozenCrown_6v6_AI.w3x',
        forces=('Lich Guard', 'Frost Vanguard'), half_names=('west', 'east'),
        amb_day='IceCrownDay', amb_night='IceCrownNight',
        fog=(3000.0, 9000.0, 0.62, 0.72, 0.88),
        weather_ids=('SNls', 'SNbs'),
        lobby='6 vs 6 on four frozen corner continents around a central citadel, linked by shallow ice fords. RANDOM SPAWNS: '
              'every team gets the two west or the two east corners at random and every player a random one of eight bases.',
    ),
)

CORNERS = [(60.0, 60.0), (60.0, 196.0)]          # canonical (west) corner continents
CORNER_R = 52.0
CENTER_R = 31.0
FORD = 3.6                                        # half width of an ice ford
PER_CORNER = 4


class CrownLayout(SitesLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'crown', seed=8807)

    # ------------------------------------------------------------------ sites: four per corner
    def place_sites(self):
        r = random.Random(1717)
        best = None
        for attempt in range(3000):
            pts = []
            for (ccx, ccy) in CORNERS:
                tries = 0
                got = 0
                while got < PER_CORNER and tries < 300:
                    tries += 1
                    ang, rad = r.uniform(0, 6.283), r.uniform(0, CORNER_R - 16)
                    x, y = int(round(ccx + math.cos(ang) * rad)), int(round(ccy + math.sin(ang) * rad))
                    if not (24 <= x <= 104 and 24 <= y <= H - 24):
                        continue
                    others = pts + [rot(p) for p in pts] + [rot((x, y))]
                    if all(math.hypot(x - a, y - b) >= 40 for a, b in others):
                        pts.append((x, y))
                        got += 1
            if len(pts) < 2 * PER_CORNER:
                continue
            allp = pts + [rot(p) for p in pts]
            md = min(math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(allp) for b in allp[i + 1:])
            if best is None or md > best[0]:
                best = (md, pts)
        if best is None:
            raise SystemExit('could not place base sites')
        pts = sorted(best[1], key=lambda p: (p[1], p[0]))
        self.sites = [dict(c=p) for p in pts]
        allc = self.plateaus()
        for s in self.sites:
            s['d'] = self.pick_dir(s['c'], allc)

    def pick_dir(self, c, allc):
        """ramp towards the middle of the site's own continent (never out to sea)"""
        cx, cy = c
        ccx, ccy = min(CORNERS + [rot(q) for q in CORNERS], key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
        rr = random.Random(cx * 1000 + cy)
        best = None
        for d in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            ext = SITE_HX if d[0] else SITE_HY
            mx, my = cx + d[0] * (ext + 13), cy + d[1] * (ext + 13)
            if not (MARGIN + 12 <= mx <= W - MARGIN - 12 and MARGIN + 12 <= my <= H - MARGIN - 12):
                continue
            if any(rrect(mx, my, a, b, SITE_HX, SITE_HY, SITE_R) < 9 for (a, b) in allc if (a, b) != (cx, cy)):
                continue
            nx_, ny_ = cx + d[0] * (ext + 17), cy + d[1] * (ext + 17)      # where the natural expansion goes
            if math.hypot(nx_ - ccx, ny_ - ccy) > CORNER_R - 12:
                continue
            vx, vy = ccx - cx, ccy - cy
            n = math.hypot(vx, vy) or 1
            score = (d[0] * vx + d[1] * vy) / n + rr.uniform(0, 1.0)
            if best is None or score > best[0]:
                best = (score, d)
        if best is None:
            return SitesLayout.pick_dir(self, c, allc)
        return best[1]

    def place_nodes_sites(self):
        SitesLayout.place_nodes_sites(self)
        # sites whose ramp side had no room: put the second mine at the nearest free spot around the plateau
        left = []
        for msg in self.problems:
            if not msg.startswith('no natural expansion for site'):
                left.append(msg)
                continue
            s_ = next(s for s in self.sites if ('(%d, %d)' % s['c']) in msg)
            mx0, my0 = s_['mouth']
            best = None
            for y in range(int(my0) - 26, int(my0) + 27):
                for x in range(int(mx0) - 26, int(mx0) + 27):
                    for (ox, oy) in ((4.5, 4), (-4.5, 4), (4.5, -4), (-4.5, -4)):
                        if self.spot_ok(x, y, 2.0, 0.0) and self.spot_ok(x + ox, y + oy, 2.0, 0.0):
                            d = math.hypot(x - mx0, y - my0)
                            if best is None or d < best[0]:
                                best = (d, x, y, ox, oy)
            if best is None:
                left.append(msg)
                continue
            _, x, y, ox, oy = best
            self.add_foot('hall', x, y, 2.0)
            self.add_mine(x + ox, y + oy, self.site_gold(s_)[1], 'natural')
            self.clear.append((x, y, 7.5))
            self.paths.append((mx0, my0, x, y, 3.0))
        self.problems = left
        self.flat_pts = ([(m[0], m[1], 6.0, 11.0) for m in self.mines] + [(s[1], s[2], 4.0, 8.0) for s in self.shops] +
                         [(c[0], c[1], 3.5, 7.0) for c in self.camps] + [(f[1], f[2], f[3] + 2.0, f[3] + 6.0) for f in self.foot])
        self.flat_site_extras()

    def forest_density(self, x, y):
        # open ring around every base plateau, open lanes from every ford into the land
        if any(math.hypot(x - a, y - b) < 22 for (a, b) in self.plateaus()):
            k = self.t.i(int(round(x)), int(round(y)))
            if self.t.layer[k] != 3:
                return 0.0
        for (A, B) in self.links:
            if self.seg_dist(x, y, A[0], A[1], B[0], B[1]) < FORD + 1.5:
                return 0.0
        v = SitesLayout.forest_density(self, x, y)
        if v == 0.0:
            k = self.t.i(int(round(x)), int(round(y)))
            # wooded coasts
            if self.t.layer[k] == 2 and 3 <= self.wdist[k] <= 7 and self.real(k) > -20 and self.cdist[k] > 1                     and not any((x - a) ** 2 + (y - b) ** 2 < r * r for (a, b, r) in self.clear)                     and self.path_dist(x, y) > 0 and self.path_dist(W - x, H - y) > 0:
                return 0.85
        return v

    # ------------------------------------------------------------------ land, sea, fords
    def build_layers(self):
        t = self.t
        n1 = Noise(911, 5)
        land_c = []                                   # canonical land discs
        for (a, b) in CORNERS:
            land_c.append((a, b, CORNER_R))
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            ext = SITE_HX if dx else SITE_HY
            land_c.append((cx, cy, 21.0))
            land_c.append((cx + dx * (ext + 12), cy + dy * (ext + 12), 14.0))
        # islets in the sea (treasure / groves), canonical
        rng = random.Random(33)
        islets = []
        tries = 0
        full = land_c + [(W - a, H - b, c) for (a, b, c) in land_c] + [(128.0, 128.0, CENTER_R)]
        while len(islets) < 3 and tries < 6000:
            tries += 1
            x, y, rr = rng.uniform(20, 124), rng.uniform(20, H - 20), rng.uniform(8.0, 11.0)
            if not self.canonical(x, y):
                continue
            allf = full + islets + [(W - a, H - b, c) for (a, b, c) in islets]
            if any(math.hypot(x - a, y - b) < rr + c + 6 for (a, b, c) in allf):
                continue
            if math.hypot(x - (W - x), y - (H - y)) < 2 * rr + 10:
                continue
            islets.append((x, y, rr))
        self.islets = islets
        discs = full + islets + [(W - a, H - b, c) for (a, b, c) in islets]
        self.discs = discs
        # fords: each corner to its neighbour corner on the same side, to the centre, and across to the other team
        sw, nw = CORNERS
        se, ne = rot(nw), rot(sw)
        links = [(sw, nw), (sw, (128.0, 128.0)), (nw, (128.0, 128.0)), (sw, se), (nw, ne)]
        for (x, y, rr) in islets:
            near = sorted([(a, b) for (a, b, c) in full], key=lambda q: math.hypot(q[0] - x, q[1] - y))[:2]
            for q in near:
                links.append(((x, y), q))
        links += [(rot(a), rot(b)) for (a, b) in links]
        self.links = links
        self.fords = []
        for (A, B) in links:
            ra = self.disc_radius_toward(A, B)
            rb = self.disc_radius_toward(B, A)
            d = math.hypot(B[0] - A[0], B[1] - A[1])
            ux, uy = (B[0] - A[0]) / d, (B[1] - A[1]) / d
            self.fords.append((A[0] + ux * (ra - 4), A[1] + uy * (ra - 4), B[0] - ux * (rb - 4), B[1] - uy * (rb - 4)))
        self.landpt = bytearray(t.nx * t.ny)
        for y in range(t.ny):
            for x in range(t.nx):
                cx, cy = self.canon(x, y)
                wob = 3.0 * n1(cx * 0.8, cy * 0.8)
                land = any(abs(x - a) < c + 5 and abs(y - b) < c + 5 and math.hypot(x - a, y - b) + wob < c for (a, b, c) in discs)
                if not (MARGIN + 3 <= x <= W - MARGIN - 3 and MARGIN + 3 <= y <= H - MARGIN - 3):
                    land = False
                self.landpt[t.i(x, y)] = 1 if land else 0
        # distance (in points) from water, over land
        self.wdist = self.grid_distance(lambda k: not self.landpt[k])
        site_c = [s['c'] for s in self.sites if not s['flat']]
        gx, gy, ghx, ghy = CENTER
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                cx, cy = self.canon(x, y)
                v = 2
                if self.landpt[k]:
                    for (a, b) in site_c:
                        if abs(cy - b) < SITE_HY + 3 and abs(cx - a) < SITE_HX + 3 and rrect(cx, cy, a, b, SITE_HX, SITE_HY, SITE_R) <= 0:
                            v = 3
                            break
                    if rrect(x, y, gx, gy, ghx, ghy, 4) <= 0:
                        v = 3
                t.layer[k] = v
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

    def disc_radius_toward(self, P, Q):
        for (a, b, c) in self.discs:
            if abs(a - P[0]) < 0.5 and abs(b - P[1]) < 0.5:
                return c
        return 10.0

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
            x, y = k % t.nx, k // t.nx
            if dist[k] >= 20:
                continue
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
        t = self.t
        k = t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        return self.landpt[k] and self.wdist[k] >= margin

    def spot_ok(self, x, y, half, extra_gap, plateau_ok=False):
        for (px, py) in ((x - half, y - half), (x + half, y - half), (x - half, y + half), (x + half, y + half), (x, y)):
            if not self.dry(px, py, 3):
                return False
        return SitesLayout.spot_ok(self, x, y, half, extra_gap, plateau_ok)

    def camp_ok(self, x, y, gap=3.5):
        if not self.dry(x, y, 4):
            return False
        return SitesLayout.camp_ok(self, x, y, gap)

    # ------------------------------------------------------------------ sea depth, fords, paint
    def build_relief(self):
        t = self.t
        land_d = self.grid_distance(lambda k: self.landpt[k])          # distance into the sea
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if self.landpt[k]:
                    continue
                d = land_d[k]
                off = -40.0 - (235.0 - 40.0) * smooth((d - 1.0) / 5.0) if d >= 1 else -20.0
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
                amp_big, amp = (70.0, 22.0) if t.layer[k] == 2 else (25.0, 12.0)
                flat = 1.0
                for (px, py, r0, r1) in self.flat_pts:
                    if abs(x - px) < r1 and abs(y - py) < r1:
                        flat = min(flat, smooth((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
                v = self.nz1(cx, cy) * 0.7 + self.nz2(cx * 2.1, cy * 2.1) * 0.3
                t.off[k] = max(t.off[k] + (self.nz_big(cx, cy) * amp_big + v * amp) * f * flat, -25.0)
        for k in range(len(t.water)):
            t.water[k] = -89.6 if self.real(k) < -85.0 else None
        self.paint_theme()
        R = self.R
        for k in range(len(t.tex)):
            if self.real(k) < -60:
                t.tex[k] = R['crag']             # dark ice under the sea
            x, y = k % t.nx, k // t.nx
            t.cliff[k] = 1 if rrect(x, y, CENTER[0], CENTER[1], CENTER[2], CENTER[3], 4) <= 2.5 else 0   # citadel: runed brick cliffs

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

        def add(did, px, py, var=0, sc=(0.85, 1.2), z=None):
            dec.append((did, px, py, self.height_at(px, py) if z is None else z, rng.uniform(*sc), var, rng.uniform(0, 6.28)))

        for _ in range(1100):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3) or not self.dry(px, py, 3):
                continue
            cx, cy = self.canon(px, py)
            if self.path_dist(cx, cy) < 2.0 or self.path_dist(W - cx, H - cy) < 2.0:
                continue
            if any((cx - a) ** 2 + (cy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            if min(self.seg_dist(px, py, *f) for f in self.fords) < FORD + 3:
                continue
            k = rng.random()
            did = 'IRrs' if k < 0.3 else ('IRic' if k < 0.5 else ('IRgc' if k < 0.62 else ('IRcy' if k < 0.72 else ('IRrk' if k < 0.88 else 'ISrb'))))
            add(did, px, py, rng.randint(0, 3))
        # floating ice and icebergs in the sea
        for _ in range(2600):
            px, py = rng.uniform(MARGIN + 3, W - MARGIN - 3), rng.uniform(MARGIN + 3, H - MARGIN - 3)
            k = t.i(int(px), int(py))
            if t.water[k] is None:
                continue
            real = self.real(k)
            if real < -200 and rng.random() < 0.08 and min(self.seg_dist(px, py, *f) for f in self.fords) > FORD + 4:
                add(rng.choice(('NWi1', 'NWi2', 'NWi3', 'NWi4')), px, py, 0, (0.7, 1.1), z=-89.6)
            elif rng.random() < 0.25:
                add('IWie', px, py, rng.randint(0, 3), z=-89.6)
        for (rx, ry, d, w) in self.ramps:
            ox, oy = (-d[1], d[0]) if isinstance(d, tuple) else (0, 1)
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    add('IOst', px, py, 0, (1.0, 1.0))
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), did in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), ('IOob', 'IOpr', 'IOss', 'IOpr')):
                for (px, py) in ((cx + a, cy + b), rot((cx + a, cy + b))):
                    if ok_flat(px, py, 1):
                        add(did, px, py, rng.randint(0, 2), (0.9, 1.05))
        # skull torches along every ford
        for (x1, y1, x2, y2) in self.fords:
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 8:
                continue
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            for (px, py) in ((x1 - ux * 2, y1 - uy * 2), (x2 + ux * 2, y2 + uy * 2)):
                for s_ in (-1, 1):
                    qx, qy = px - uy * s_ * (FORD + 1.0), py + ux * s_ * (FORD + 1.0)
                    if ok_flat(qx, qy):
                        add('IOst', qx, qy, 0, (1.0, 1.0))
        for _ in range(30):
            px, py = rng.uniform(MARGIN + 10, W - MARGIN - 10), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if ok_flat(px, py):
                add('AObd', px, py)


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = CrownLayout()
    print('crown: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, sites %d, islets %d, fords %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.sites), len(lay.islets), len(lay.fords)))
    print('\n'.join(lay.problems) or 'no placement problems')
