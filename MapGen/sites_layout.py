"""Random-spawn maps without a dividing river: 'jungle' (diagonal split) and 'desert' (horizontal split).

Point symmetric 256x256.  The two team halves are a *definition* (which nine base sites belong to which team),
not a terrain feature: the land between them is continuous.  The canonical half is
    diagonal   : below the line y = x       (south-east)    - the other half is north-west
    horizontal : y < H/2                     (south)         - the other half is north
Each half has nine base sites (plateau + ramp + mine, natural expansion below the ramp).  The script gives every
team a random half and every player a random site of it (see script_gen InitSpawns).
"""
import collections
import math
import random
from wc3map import Terrain, LAYER_H
import layout as base
from layout import rrect, smooth, Noise, rot

W = H = 256
MARGIN = 6
SITE_HX, SITE_HY, SITE_R = 12, 11, 4
N_SITES = 9
CENTER = (128, 128, 12, 10)

THEMES = {
    'jungle': dict(
        tileset='Z', light='Z', split='diagonal',
        ground=['Zgrs', 'Zvin', 'Zdrt', 'Zdtr', 'Zdrg', 'Zsan', 'Zbks', 'Zbkl', 'Alvd', 'Avin'],
        roles=dict(base='Zgrs', alt='Zvin', dirt='Zdrt', rough='Zdtr', gdirt='Zdrg', shore='Zsan', plaza='Zbks',
                   plaza2='Zbkl', leaves='Alvd', crag='Avin', grass='Zvin'),
        cliffs=['CZdi', 'CZlb'],
        trees=[('ZTtw', 1.0)], tree_scale=(0.75, 1.05),
        forest=(-0.5, -0.7, 0.95, 0.55), border_forest=12, max_depth=10,
        n_crags=6, n_ponds=5, pond_r=(4.0, 6.5),
        merc='nmrc',
        camps={
            1: [['nmbg', 'nmbg'], ['ntrs', 'ntrh'], ['nlpd', 'nlpr']],
            2: [['nltc', 'nmbg', 'nmbg'], ['ntrs', 'ntrs', 'nscb'], ['nrel', 'nrel']],
            3: [['nmtw', 'nmbg', 'nmbg'], ['nsc2', 'nltc', 'nltc'], ['nhyh', 'nsko', 'nsko'], ['ntrv', 'ntrs', 'ntrs']],
            4: [['nmsn', 'nmtw', 'nmtw'], ['ntrt', 'ntrs', 'ntrs'], ['nsc2', 'nsc2', 'nltc', 'nltc']],
            5: [['nsc3', 'nsc2', 'nsc2'], ['nlds', 'nmsn', 'nmtw'], ['nsrv', 'nsrh', 'nsrh'], ['nsog', 'nmsn']],
            6: [['nmrv', 'nlds', 'nlds'], ['nhyd', 'nhyh', 'nhyh'], ['nsrn', 'nsrv', 'nsrh']],
            7: [['nahy', 'nhyd', 'nhyd']],
        },
        cfg=dict(
            title='Jungle Ruins 6v6 - AI Wars', file='(12)JungleRuins_6v6_AI.w3x',
            forces=('Serpent Clan', 'Jaguar Clan'), half_names=('south-east', 'north-west'),
            amb_day='SunkenRuinsDay', amb_night='SunkenRuinsNight',
            fog=(2600.0, 7800.0, 0.42, 0.56, 0.40),
            weather_ids=('RLlr', 'LRaa'),
            lobby='6 vs 6 in a dense jungle full of ancient ruins, split DIAGONALLY with no river between the teams. RANDOM SPAWNS: '
                  'every team gets a random half and every player a random one of nine bases.',
        ),
    ),
    'desert': dict(
        tileset='B', light='B', split='horizontal',
        ground=['Bdsr', 'Bdsd', 'Bdrt', 'Bdrh', 'Bdrg', 'Bgrr', 'Bdrr', 'Bflr'],
        roles=dict(base='Bdsr', alt='Bdsd', dirt='Bdrt', rough='Bdrh', gdirt='Bdrg', shore='Bdrg', plaza='Bdrr',
                   plaza2='Bdrt', leaves='Bgrr', crag='Bflr', grass='Bgrr'),
        cliffs=['CBde', 'CBgr'],
        trees=[('BTtw', 1.0)], tree_scale=(0.85, 1.2),
        forest=(0.3, 0.12, 0.9, 0.45), border_forest=6, max_depth=10,
        n_crags=10, n_ponds=4, pond_r=(4.0, 6.0),
        merc='nmr4',
        camps={
            1: [['nrzs', 'nrzt', 'nrzt'], ['ncer', 'ncer'], ['nspp', 'nltl']],
            2: [['ncea', 'ncer', 'ncer'], ['nltl', 'nltl', 'nspp'], ['nrzs', 'nrzs', 'nrzt', 'nrzt']],
            3: [['nrzb', 'nrzs', 'nrzs'], ['nqbh', 'nhrw'], ['nhrr', 'nhrw', 'ncea'], ['nbzw', 'nqbh']],
            4: [['ncen', 'ncea', 'ncea'], ['nowb', 'nqbh', 'nqbh'], ['ncim', 'ncer', 'ncer']],
            5: [['nrzm', 'nrzb', 'nrzb'], ['ncks', 'ncim', 'ncea'], ['nhrh', 'nhrr', 'nhrr'], ['nslr', 'nslh', 'nslh']],
            6: [['nowe', 'nowb', 'nowb'], ['nthl', 'ncks', 'ncks'], ['nbzk', 'nbzw', 'nbzw'], ['njga', 'njg1']],
            7: [['nbzd', 'nbzk', 'nbzk']],
        },
        cfg=dict(
            title='Sandstorm Mesa 6v6 - AI Wars', file='(12)SandstormMesa_6v6_AI.w3x',
            forces=('Sun Tribe', 'Dune Tribe'), half_names=('south', 'north'),
            amb_day='BarrensDay', amb_night='BarrensNight',
            fog=(3800.0, 10500.0, 0.86, 0.74, 0.55),
            weather_ids=('WNcw', 'LRaa'),
            lobby='6 vs 6 across the Barrens desert, split HORIZONTALLY (north / south) with no river between the teams. '
                  'RANDOM SPAWNS: every team gets a random half and every player a random one of nine bases.',
        ),
    ),
}


class SitesLayout(base.Layout):
    MARGIN = MARGIN

    def __init__(self, theme, seed=None):
        th = THEMES[theme]
        self.theme_name = theme
        self.th = th
        self.split = th['split']
        self.MAX_DEPTH = th['max_depth']
        self.R = {k: th['ground'].index(v) for k, v in th['roles'].items()}
        seed = seed if seed is not None else {'jungle': 9101, 'desert': 5303}[theme]
        self.rng = random.Random(seed)
        self.t = Terrain(W, H, th['tileset'], th['ground'], th['cliffs'], (MARGIN, MARGIN, MARGIN, MARGIN))
        self.starts = [None] * 12
        self.mines, self.shops, self.camps = [], [], []
        self.ramps, self.trees, self.decor = [], [], []
        self.clear, self.foot, self.problems, self.paths = [], [], [], []
        self.ponds = []
        self.camp_tables = th['camps']
        self.nz1, self.nz2, self.nz3 = Noise(seed + 1), Noise(seed + 2), Noise(seed + 3)
        self.nz_big = Noise(seed + 4, 5, 0.025, 0.07)
        self.place_sites()
        self.mark_flat()
        self.build_layers()
        self.place_nodes_sites()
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

    # ------------------------------------------------------------------ split geometry
    def canonical(self, x, y):
        if self.split == 'diagonal':
            return y < x or (y == x and x <= W / 2.0)
        if self.split == 'horizontal':
            return y < H / 2.0 or (y == H / 2.0 and x <= W / 2.0)
        if self.split == 'anti':
            return x + y < W or (x + y == W and x <= W / 2.0)
        return x < W / 2.0 or (x == W / 2.0 and y <= H / 2.0)

    def canon(self, x, y):
        return (x, y) if self.canonical(x, y) else (W - x, H - y)

    def split_dist(self, x, y):
        if self.split == 'diagonal':
            return abs(x - y) / math.sqrt(2.0)
        if self.split == 'horizontal':
            return abs(y - H / 2.0)
        if self.split == 'anti':
            return abs(x + y - W) / math.sqrt(2.0)
        return abs(x - W / 2.0)

    def plateaus(self):
        """all 18 site centres"""
        return [s['c'] for s in self.sites] + [rot(s['c']) for s in self.sites]

    # ------------------------------------------------------------------ sites
    def site_ok(self, x, y):
        if not (24 <= x <= W - 24 and 24 <= y <= H - 24):
            return False
        if not self.canonical(x, y) or self.split_dist(x, y) < 22:
            return False
        if math.hypot(x - 128, y - 128) < 46:
            return False
        return True

    def place_sites(self):
        best = None
        r = random.Random(4242 + len(self.theme_name))
        for attempt in range(4000):
            pts = []
            tries = 0
            while len(pts) < N_SITES and tries < 500:
                tries += 1
                x, y = r.randint(24, W - 24), r.randint(24, H - 24)
                if not self.site_ok(x, y):
                    continue
                others = pts + [rot(p) for p in pts] + [rot((x, y))]
                if all(math.hypot(x - a, y - b) >= 41 for a, b in others):
                    pts.append((x, y))
            if len(pts) < N_SITES:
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
        cx, cy = c
        rr = random.Random(cx * 1000 + cy)
        best = None
        for d in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            ext = SITE_HX if d[0] else SITE_HY
            mx, my = cx + d[0] * (ext + 13), cy + d[1] * (ext + 13)
            if not (MARGIN + 9 <= mx <= W - MARGIN - 9 and MARGIN + 9 <= my <= H - MARGIN - 9):
                continue
            if any(rrect(mx, my, a, b, SITE_HX, SITE_HY, SITE_R) < 9 for (a, b) in allc if (a, b) != (cx, cy)):
                continue
            if rrect(mx, my, CENTER[0], CENTER[1], CENTER[2], CENTER[3], 4) < 9:
                continue
            vx, vy = 128 - cx, 128 - cy
            n = math.hypot(vx, vy) or 1
            score = (d[0] * vx + d[1] * vy) / n + rr.uniform(0, 1.3)
            if best is None or score > best[0]:
                best = (score, d)
        if best is None:
            raise SystemExit('no ramp direction for site %r' % (c,))
        return best[1]

    # ------------------------------------------------------------------ layers
    def build_layers(self):
        t = self.t
        n_c1, n_c2 = Noise(301, 5), Noise(302, 5)
        site_c = [s['c'] for s in self.sites if not s['flat']]
        allc = self.plateaus()
        r = random.Random(77 + len(self.theme_name))
        self.crags = []
        tries = 0
        while len(self.crags) < self.th['n_crags'] and tries < 4000:
            tries += 1
            x, y = r.uniform(16, W - 16), r.uniform(16, H - 16)
            if not self.canonical(x, y):
                continue
            rad = r.uniform(3.5, 7.0)
            if math.hypot(x - 128, y - 128) < 30 or self.split_dist(x, y) < rad + 6:
                continue
            if any(rrect(x, y, a, b, SITE_HX, SITE_HY, SITE_R) < rad + 14 for (a, b) in allc):
                continue
            mouths = [(a + d[0] * 17, b + d[1] * 17) for (a, b), d in ((s['c'], s['d']) for s in self.sites)]
            if any(math.hypot(x - a, y - b) < rad + 12 for (a, b) in mouths + [rot(m) for m in mouths]):
                continue
            if any(math.hypot(x - a, y - b) < rad + c + 14 for (a, b, c) in self.crags + [(W - a, H - b, c) for (a, b, c) in self.crags]):
                continue
            self.crags.append((x, y, rad))
        gx, gy, ghx, ghy = CENTER
        for y in range(t.ny):
            for x in range(t.nx):
                cx, cy = self.canon(x, y)
                v = 2
                for (a, b) in site_c:
                    if abs(cy - b) < SITE_HY + 3 and abs(cx - a) < SITE_HX + 3 and rrect(cx, cy, a, b, SITE_HX, SITE_HY, SITE_R) <= 0:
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
        for s in self.sites:
            if not s['flat']:
                self.site_ramp(s['c'][0], s['c'][1], s['d'])
        self.make_ramp(gx - ghx, [gx - ghx - 1, gx - ghx - 2], gy - 3, gy + 3)
        self.make_ramp(gx + ghx, [gx + ghx + 1, gx + ghx + 2], gy - 3, gy + 3)
        self.ramps.append((gx - ghx - 1, gy, 'x-', 3))
        self.ramps.append((gx + ghx + 1, gy, 'x+', 3))
        self.cdist = self.cliff_distance()

    def site_ramp(self, cx, cy, d):
        t = self.t
        if d[0]:
            xh = cx + d[0] * SITE_HX
            xl = [xh + d[0], xh + 2 * d[0]]
            self.make_ramp(xh, xl, cy - 3, cy + 3)
            self.make_ramp(W - xh, [W - v for v in xl], H - cy - 3, H - cy + 3)
            rc = (xh + d[0] * 1.0, float(cy))
        else:
            yh = cy + d[1] * SITE_HY
            yl = [yh + d[1], yh + 2 * d[1]]
            for (yh_, yl_, xa, xb) in ((yh, yl, cx - 3, cx + 3), (H - yh, [H - v for v in yl], W - cx - 3, W - cx + 3)):
                hi = t.layer[t.i((xa + xb) // 2, yh_)]
                for x in range(xa, xb + 1):
                    t.layer[t.i(x, yh_)] = hi
                    t.ramp[t.i(x, yh_)] = True
                    for y in yl_:
                        t.layer[t.i(x, y)] = hi - 1
                        t.ramp[t.i(x, y)] = True
            rc = (float(cx), yh + d[1] * 1.0)
        self.ramps.append((rc[0], rc[1], d, 3))
        r = rot(rc)
        self.ramps.append((r[0], r[1], (-d[0], -d[1]), 3))

    # ------------------------------------------------------------------ node helpers
    def add_foot(self, kind, x, y, half=None, mirror=True):
        h = base.HALF.get(kind, 1.5) if half is None else half
        self.foot.append((kind, x, y, h))
        if mirror:
            r = rot((x, y))
            self.foot.append((kind, r[0], r[1], h))

    def spot_ok(self, x, y, half, extra_gap, plateau_ok=False):
        t = self.t
        if not self.canonical(x, y):
            return False
        lay0 = None
        for yy in range(int(math.floor(y - half - 1)), int(math.ceil(y + half + 1)) + 1):
            for xx in range(int(math.floor(x - half - 1)), int(math.ceil(x + half + 1)) + 1):
                if not (MARGIN + 2 <= xx <= W - MARGIN - 2 and MARGIN + 2 <= yy <= H - MARGIN - 2):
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
        r = rot((x, y))
        if max(abs(x - r[0]), abs(y - r[1])) < 2 * half + 4:
            return False
        for (k, fx, fy, h) in self.foot:
            if max(abs(x - fx), abs(y - fy)) - h - half < 1.0 + extra_gap:
                return False
        for (cx, cy, lvl, u) in self.camps:
            if max(abs(x - cx), abs(y - cy)) - half < 4.0:
                return False
        for (sx, sy, rr) in self.ponds + [(W - a, H - b, c) for (a, b, c) in self.ponds]:
            if math.hypot(x - sx, y - sy) < rr + half + 3:
                return False
        return True

    def camp_ok(self, x, y, gap=3.5):
        t = self.t
        if not self.canonical(x, y):
            return False
        if not (MARGIN + 4 <= x <= W - MARGIN - 4 and MARGIN + 4 <= y <= H - MARGIN - 4):
            return False
        k = t.i(int(round(x)), int(round(y)))
        if t.ramp[k] or self.cdist[k] <= 1:
            return False
        for (kk, fx, fy, h) in self.foot:
            if max(abs(x - fx), abs(y - fy)) - h < gap:
                return False
        for (cx, cy, lvl, u) in self.camps:
            if math.hypot(x - cx, y - cy) < 7:
                return False
        if math.hypot(x - (W - x), y - (H - y)) < 9:
            return False
        for (sx, sy, rr) in self.ponds + [(W - a, H - b, c) for (a, b, c) in self.ponds]:
            if math.hypot(x - sx, y - sy) < rr + 3:
                return False
        return True

    def add_camp(self, x, y, lvl, mirror=True, units=None):
        units = units or self.rng.choice(self.camp_tables[lvl])
        self.camps.append((x, y, lvl, units))
        self.clear.append((x, y, 4.0))
        if mirror:
            r = rot((x, y))
            self.camps.append((r[0], r[1], lvl, units))

    def add_mine(self, x, y, amount, tag, mirror=True):
        self.mines.append((x, y, amount, tag))
        self.add_foot('ngol', x, y, 2.0, mirror=mirror)
        if mirror:
            r = rot((x, y))
            self.mines.append((r[0], r[1], amount, tag))
        self.clear.append((x, y, 7.0))

    def far_spot(self, half, extra_gap, score_fn, step=3):
        best = None
        for y in range(14, H - 14, step):
            for x in range(14, W - 14, step):
                if not self.spot_ok(x, y, half, extra_gap):
                    continue
                sc = score_fn(x, y)
                if sc is not None and (best is None or sc > best[0]):
                    best = (sc, x, y)
        return best

    # ------------------------------------------------------------------ nodes
    def place_nodes_sites(self):
        rng = self.rng
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            px, py = -dy, dx
            hx, hy = cx - 2 * dx, cy - 2 * dy
            s['hall'] = (hx, hy)
            self.add_foot('hall', hx, hy, 2.0)
            self.add_mine(hx - 4.5 * dx + 4 * px, hy - 4.5 * dy + 4 * py, self.site_gold(s)[0], 'site')
            self.clear.append((hx, hy, 10.0))
            self.add_camp(hx + 6.5 * dx - 4 * px, hy + 6.5 * dy - 4 * py, 3)
            ext = SITE_HX if dx else SITE_HY
            ex, ey = cx + dx * ext, cy + dy * ext
            s['mouth'] = (ex + dx * 5, ey + dy * 5)
        # ponds / oases before the naturals so nothing lands in the water
        r = random.Random(91 + len(self.theme_name))
        tries = 0
        allc = self.plateaus()
        while len(self.ponds) < self.th['n_ponds'] and tries < 4000:
            tries += 1
            x, y = r.uniform(20, W - 20), r.uniform(20, H - 20)
            rad = r.uniform(*self.th['pond_r'])
            if not self.canonical(x, y) or self.split_dist(x, y) < rad + 8 or math.hypot(x - 128, y - 128) < 34:
                continue
            if any(rrect(x, y, a, b, SITE_HX, SITE_HY, SITE_R) < rad + 9 for (a, b) in allc):
                continue
            mouths = [s['mouth'] for s in self.sites]
            if any(math.hypot(x - a, y - b) < rad + 15 for (a, b) in mouths + [rot(m) for m in mouths]):
                continue
            if any(math.hypot(x - a, y - b) < rad + c + 6 for (a, b, c) in self.crags + self.ponds):
                continue
            if not self.spot_ok(x, y, rad + 1.0, 2.0):
                continue
            self.ponds.append((x, y, rad))
        for s in self.sites:
            (cx, cy), (dx, dy) = s['c'], s['d']
            px, py = -dy, dx
            ext = SITE_HX if dx else SITE_HY
            ex, ey = cx + dx * ext, cy + dy * ext
            placed = False
            for dist in (10, 12, 9):
                for side in (1, -1):
                    nhx, nhy = ex + dx * dist + side * px * 2, ey + dy * dist + side * py * 2
                    mx, my = nhx + dx * 4.5 + side * px * 4, nhy + dy * 4.5 + side * py * 4
                    if self.spot_ok(nhx, nhy, 2.0, 0.0) and self.spot_ok(mx, my, 2.0, 0.0):
                        self.add_foot('hall', nhx, nhy, 2.0)
                        self.add_mine(mx, my, self.site_gold(s)[1], 'natural')
                        gx, gy = nhx - side * px * 7 + dx, nhy - side * py * 7 + dy
                        if self.camp_ok(gx, gy):
                            self.add_camp(gx, gy, 2)
                        self.clear.append((nhx, nhy, 7.5))
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                self.problems.append('no natural expansion for site %r' % ((cx, cy),))
        for i in range(6):
            hx, hy = self.sites[i]['hall']
            self.starts[i] = self.world(hx, hy)
            self.starts[6 + i] = self.world(*rot((hx, hy)))
        # centre plateau: 50k mine, relic shops, bosses
        gx, gy = CENTER[0], CENTER[1]
        self.mines.append((float(gx), float(gy), 50000, 'center'))
        self.foot.append(('ngol', float(gx), float(gy), 2.0))
        for (sid, x, y) in (('n000', gx - 6.5, gy - 5.5), ('nmrk', gx - 6.5, gy + 5.5)):
            self.shops.append((sid, x, y))
            self.shops.append((sid,) + rot((x, y)))
            self.add_foot(sid, x, y, 1.5)
        T = self.camp_tables
        self.camps.append((gx, gy + 5.5, 6, T[6][0]))
        self.camps.append((gx, gy - 5.5, 6, T[6][0]))
        self.camps.append((gx + 6.0, gy, 7, T[7][0]))
        self.camps.append((gx - 6.0, gy, 7, T[7][0]))
        self.clear.append((gx, gy, 13.0))
        # shops spread over the half (each far from the others), market & tavern nearer the middle
        mouths = [s['mouth'] for s in self.sites]
        for sid in ('nmrk', 'ntav', self.th['merc'], 'ngme', 'ngad', 'nfoh', 'nmoo', 'n000'):
            def score(x, y):
                dc = math.hypot(x - 128, y - 128)
                if dc < 26 or dc > 100:
                    return None
                others = [(a, b) for (_, a, b) in self.shops] or [(128, 128)]
                d_shop = min(math.hypot(x - a, y - b) for a, b in others)
                d_mouth = min(math.hypot(x - a, y - b) for a, b in mouths + [rot(m) for m in mouths])
                want = 55.0 if sid in ('nmrk', 'ntav', 'n000') else 75.0
                return min(d_shop, 40) + min(d_mouth, 18) - abs(dc - want) * 0.5
            b = self.far_spot(1.5, 2.0, score)
            if b is None:
                self.problems.append('no room for shop ' + sid)
                continue
            _, x, y = b
            x, y = x + 0.5, y + 0.5
            if not self.spot_ok(x, y, 1.5, 2.0):
                x, y = x - 0.5, y - 0.5
            self.shops.append((sid, x, y))
            self.shops.append((sid,) + rot((x, y)))
            self.add_foot(sid, x, y, 1.5)
            self.clear.append((x, y, 6.5))
        # treasure mines, as far as possible from all other mines
        for n in range(3):
            def score(x, y):
                dm = min(math.hypot(x - m[0], y - m[1]) for m in self.mines)
                ds = min(math.hypot(x - s[1], y - s[2]) for s in self.shops)
                return min(dm, ds * 1.6)
            b = self.far_spot(2.0, 4.0, score)
            if b is None:
                break
            _, x, y = b
            self.add_mine(float(x), float(y), 25000, 'treasure')
            for (hx, hy) in ((x + 5, y + 4), (x - 5, y - 4), (x + 5, y - 4), (x - 5, y + 4)):
                if self.spot_ok(hx, hy, 2.0, -0.5):
                    self.add_foot('hall', hx, hy, 2.0)
                    break
            for (cx, cy) in ((x - 4, y - 5), (x + 4, y + 5), (x - 5, y + 4), (x + 5, y - 4)):
                if self.camp_ok(cx, cy):
                    self.add_camp(cx, cy, 4)
                    break
        # guards along the team border (the defined split line), then roaming camps
        for n in range(4):
            best = None
            for y in range(14, H - 14, 2):
                for x in range(14, W - 14, 2):
                    if not self.camp_ok(x, y, 4.5) or self.t.layer[self.t.i(x, y)] != 2:
                        continue
                    sd = self.split_dist(x, y)
                    if sd > 10 or math.hypot(x - 128, y - 128) < 30:
                        continue
                    dn = min([math.hypot(x - c[0], y - c[1]) for c in self.camps] + [math.hypot(x - m[0], y - m[1]) for m in self.mines])
                    if best is None or dn > best[0]:
                        best = (dn, x, y)
            if best is None or best[0] < 14:
                break
            self.add_camp(float(best[1]), float(best[2]), 4 if n % 2 == 0 else 3)
        for n in range(12):
            best = None
            for y in range(16, H - 16, 3):
                for x in range(16, W - 16, 3):
                    if not self.camp_ok(x, y, 4.5) or self.t.layer[self.t.i(x, y)] != 2:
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
        # corridors without trees: every mouth to its 2-3 nearest mouths (both halves), to the centre ramps
        allm = mouths + [rot(m) for m in mouths]
        centre_in = [(CENTER[0] - CENTER[2] - 7, CENTER[1]), (CENTER[0] + CENTER[2] + 7, CENTER[1])]
        for m in mouths:
            near = sorted(allm, key=lambda q: math.hypot(q[0] - m[0], q[1] - m[1]))[1:4]
            for q in near:
                self.paths.append((m[0], m[1], q[0], q[1], 3.5))
            c = min(centre_in, key=lambda q: math.hypot(q[0] - m[0], q[1] - m[1]))
            if math.hypot(c[0] - m[0], c[1] - m[1]) < 90:
                self.paths.append((m[0], m[1], c[0], c[1], 3.5))
        for c in centre_in:
            for m in sorted(allm, key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1]))[:2]:
                self.paths.append((c[0], c[1], m[0], m[1], 3.5))
        for (sid, x, y) in self.shops:
            m = min(allm, key=lambda q: math.hypot(q[0] - x, q[1] - y))
            self.paths.append((x, y, m[0], m[1], 3.0))
        for (x, y, a, tag) in self.mines:
            if tag == 'treasure':
                m = min(allm, key=lambda q: math.hypot(q[0] - x, q[1] - y))
                self.paths.append((x, y, m[0], m[1], 3.0))
        self.flat_pts = ([(m[0], m[1], 6.0, 11.0) for m in self.mines] + [(s[1], s[2], 4.0, 8.0) for s in self.shops] +
                         [(c[0], c[1], 3.5, 7.0) for c in self.camps] + [(f[1], f[2], f[3] + 2.0, f[3] + 6.0) for f in self.foot])
        self.flat_site_extras()

    # ------------------------------------------------------------------ heights + paint
    def build_relief(self):
        t = self.t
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
                cx, cy = self.canon(x, y)
                amp_big, amp = (110.0, 30.0) if t.layer[k] == 2 else (30.0, 14.0)
                flat = 1.0
                for (px, py, r0, r1) in self.flat_pts:
                    if abs(x - px) < r1 and abs(y - py) < r1:
                        flat = min(flat, smooth((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
                v = self.nz1(cx, cy) * 0.7 + self.nz2(cx * 2.1, cy * 2.1) * 0.3
                t.off[k] = max(t.off[k] + (self.nz_big(cx, cy) * amp_big + v * amp) * f * flat, -30.0)
        for k in range(len(t.water)):
            t.water[k] = -89.6 if self.real(k) < -85.0 else None
        self.paint_theme()

    def paint_theme(self):
        t = self.t
        R = self.R
        rng = self.rng
        n_a, n_b = Noise(151), Noise(153)
        jungle = self.theme_name == 'jungle'
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                cx, cy = self.canon(x, y)
                layer = t.layer[k]
                real = self.real(k)
                v = n_a(cx * 1.2, cy * 1.2)
                tex = R['base']
                if v > 0.3:
                    tex = R['alt']
                elif v < -0.5:
                    tex = R['gdirt'] if jungle else R['dirt']
                if layer == 2 and n_b(cx * 0.8, cy * 0.8) > 0.55:
                    tex = R['leaves'] if jungle else R['rough']
                cd = self.cdist[k]
                if cd <= 1 and not t.ramp[k]:
                    tex = R['rough'] if rng.random() < 0.5 else R['dirt']
                elif cd == 2 and rng.random() < 0.3:
                    tex = R['dirt']
                if layer == 2 and t.off[k] > 70 and rng.random() < 0.5:
                    tex = R['rough']
                if real < -20:
                    tex = R['shore']
                if t.ramp[k]:
                    tex = R['dirt']
                t.tex[k] = tex
                t.cliff[k] = 0
                t.det[k] = rng.choice((0, 0, 4, 8, 12))
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                cx, cy = self.canon(x, y)
                if t.layer[k] == 3 and any(math.hypot(cx - a, cy - b) < c + 4 for (a, b, c) in self.crags):
                    t.tex[k] = R['crag'] if rng.random() < 0.65 else R['rough']
                    t.cliff[k] = 1
        # oasis grass rings (desert) / mud rings (jungle)
        for (px, py, rad) in self.ponds:
            for (cx0, cy0) in ((px, py), rot((px, py))):
                for y in range(int(cy0 - rad - 6), int(cy0 + rad + 7)):
                    for x in range(int(cx0 - rad - 6), int(cx0 + rad + 7)):
                        dd = math.hypot(x - cx0, y - cy0)
                        k = t.i(x, y)
                        if rad + 1 < dd < rad + 5.5 and self.real(k) > -20 and rng.random() < 0.8:
                            t.tex[k] = R['grass']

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
                put(x, y, R['dirt'], 0.8)
                put(x + rng.choice((-1, 1)), y + rng.choice((-1, 1)), R['gdirt'], 0.45)
        for s in self.sites:
            hx, hy = s['hall']
            for y in range(int(hy - 8), int(hy + 9)):
                for x in range(int(hx - 8), int(hx + 9)):
                    dd = math.hypot(x - hx, y - hy)
                    if dd < 5.5:
                        put(x, y, R['dirt'])
                    elif dd < 7.5:
                        put(x, y, R['gdirt'], 0.5)
        for (sid, x, y) in self.shops:
            for yy in range(int(y - 3), int(y + 4)):
                for xx in range(int(x - 3), int(x + 4)):
                    k = t.i(xx, yy)
                    if not t.ramp[k] and self.real(k) > -30 and math.hypot(xx - x, yy - y) < 3.6:
                        t.tex[k] = R['plaza'] if math.hypot(xx - x, yy - y) < 2.4 else R['plaza2']

    # ------------------------------------------------------------------ forests
    def is_site(self, x, y):
        return any(rrect(x, y, s['c'][0], s['c'][1], SITE_HX, SITE_HY, SITE_R) <= 0.5 for s in self.sites if not s['flat'])

    def path_dist(self, x, y):
        best = 99.0
        for (x1, y1, x2, y2, r) in self.paths:
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / L2))
            best = min(best, math.hypot(x - (x1 + u * vx), y - (y1 + u * vy)) - r)
        return best

    def forest_density(self, x, y):
        t = self.t
        for (cx, cy, r) in self.clear:
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                return 0.0
        if self.path_dist(x, y) < 0 or self.path_dist(W - x, H - y) < 0:
            return 0.0
        k = t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        layer = t.layer[k]
        if self.real(k) < -40 or t.ramp[k]:
            return 0.0
        oasis = False
        for (px, py, rad) in self.ponds + [(W - a, H - b, c) for (a, b, c) in self.ponds]:
            d = math.hypot(x - px, y - py)
            if d < rad + 2.5:
                return 0.0
            if d < rad + 9:
                oasis = True
        for (rx, ry, d, w) in self.ramps:
            if (x - rx) ** 2 + (y - ry) ** 2 < (w + 6) ** 2:
                return 0.0
        cd = self.cdist[k]
        if layer == 3:
            if self.is_site(x, y) or self.is_site(W - x, H - y):
                return 0.9 if 1 <= cd <= 3 else 0.0
            return 0.0
        if math.hypot(x - 128, y - 128) < 24:
            return 0.0
        if oasis:
            return 0.9
        edge = min(x, y, W - x, H - y)
        if edge < MARGIN + self.th['border_forest']:
            return 1.0
        if cd <= 1:
            return 0.0
        hi, lo, dhi, dlo = self.th['forest']
        v = self.nz3(x * 1.6, y * 1.6)
        if v > hi:
            return dhi
        if v > lo:
            return dlo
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
        half = {}
        for iy in range(MARGIN - 3, H - MARGIN + 3):
            for ix in range(MARGIN - 3, W - MARGIN + 3):
                x, y = ix + 0.5, iy + 0.5
                if not self.canonical(x, y) or (ix, iy) in foot:
                    continue
                dens = self.forest_density(x, y)
                if dens <= 0 or (dens < 1.0 and rng.random() > dens):
                    continue
                lay = [t.layer[t.i(ix + a, iy + b)] for a in (0, 1) for b in (0, 1)]
                if len(set(lay)) > 1:
                    continue
                if any(t.water[t.i(ix + a, iy + b)] is not None for a in (0, 1) for b in (0, 1)):
                    continue
                half[(ix, iy)] = True
        cells = set(half) | {(W - 1 - x, H - 1 - y) for (x, y) in half}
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
        keep = sorted(c for c in cells if depth.get(c, 99) <= self.MAX_DEPTH)
        self.tree_cells = set(keep)
        lo, hi = self.th['tree_scale']
        for (ix, iy) in keep:
            x, y = ix + 0.5 + rng.uniform(-0.25, 0.25), iy + 0.5 + rng.uniform(-0.25, 0.25)
            tid = self.th['trees'][0][0]
            self.trees.append((tid, x, y, self.height_at(x, y), rng.uniform(lo, hi), rng.randint(0, self.th.get('tree_vars', 10) - 1)))
        R = self.R
        for (cx, cy) in keep:
            for a in (0, 1):
                for b in (0, 1):
                    k = t.i(cx + a, cy + b)
                    if t.tex[k] in (R['base'], R['alt']) and rng.random() < 0.5:
                        t.tex[k] = R['leaves'] if self.theme_name == 'jungle' else R['gdirt']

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
        jungle = self.theme_name == 'jungle'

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

        # crags / mesas
        spire = 'ZRsp' if jungle else 'BRsp'
        rock = 'ZRrk' if jungle else 'BRrk'
        for (a, b, c) in self.crags:
            for (cx, cy) in ((a, b), rot((a, b))):
                for _ in range(int(c * c * 1.2)):
                    px, py = cx + rng.uniform(-c, c), cy + rng.uniform(-c, c)
                    if ok_flat(px, py) and t.layer[t.i(int(px), int(py))] == 3:
                        add(rng.choice((spire, rock, rock)), px, py, rng.randint(0, 7), (0.9, 1.4))
        # ground cover without pathing (jungle: flowers and shrubs)
        if jungle:
            for _ in range(6000):
                px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
                if ok_flat(px, py):
                    if rng.random() < 0.5:
                        add('ZPfw', px, py, rng.randint(0, 4))
                    else:
                        add('ZPsh', px, py, rng.randint(0, 2))
        # blockers off the corridors
        for _ in range(900):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3):
                continue
            cx, cy = self.canon(px, py)
            if self.path_dist(cx, cy) < 2.0 or self.path_dist(W - cx, H - cy) < 2.0:
                continue
            if any((cx - a) ** 2 + (cy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            k = rng.random()
            if jungle:
                did = 'ZRrk' if k < 0.35 else ('ZPms' if k < 0.6 else ('ZPvp' if k < 0.8 else 'ZOss'))
            else:
                did = 'BPca' if k < 0.4 else ('BRrk' if k < 0.7 else ('BObo' if k < 0.85 else 'BSrc'))
            add(did, px, py, rng.randint(0, 3))
        # ponds / oases
        for (a, b, c) in self.ponds:
            for (cx, cy) in ((a, b), rot((a, b))):
                for _ in range(int(c * c)):
                    ang, rr = rng.uniform(0, 6.28), rng.uniform(0, c + 1.5)
                    px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
                    k = t.i(int(px), int(py))
                    real = self.real(k)
                    if t.water[k] is not None and real < -120 and rng.random() < 0.35:
                        add('ZPlp' if jungle else 'ZWsw', px, py, rng.randint(0, 2), z=-89.6)
                    elif -100 < real < -20 and jungle and rng.random() < 0.4:
                        add('ZPru', px, py, rng.randint(0, 1))
                for _ in range(3):
                    add('ZWfs' if jungle else 'AWfs', cx + rng.uniform(-2, 2), cy + rng.uniform(-2, 2), 0, z=-89.6)
        # braziers at ramps, ruins / totems in the bases
        torch = 'ZObz' if jungle else 'LObz'
        for (rx, ry, d, w) in self.ramps:
            if isinstance(d, tuple):
                ox, oy = -d[1], d[0]
            else:
                ox, oy = 0, 1
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    add(torch, px, py, 0, (1.0, 1.0))
        props = ('ZOst', 'ZOrp', 'ZOob', 'ZOsb') if jungle else ('BOtt', 'BOct', 'BSrc', 'BOtt')
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), did in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), props):
                for (px, py) in ((cx + a, cy + b), rot((cx + a, cy + b))):
                    if ok_flat(px, py, 1):
                        add(did, px, py, rng.randint(0, 1), (0.9, 1.05))
        for _ in range(40):
            px, py = rng.uniform(MARGIN + 10, W - MARGIN - 10), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if ok_flat(px, py):
                add('AObd', px, py)

    # ------------------------------------------------------------------ config
    def make_cfg(self):
        c = self.th['cfg']
        halls_a = [self.world(*s['hall']) for s in self.sites]
        halls_b = [self.world(*rot(s['hall'])) for s in self.sites]
        w1, w2 = c['weather_ids']
        self.cfg = dict(
            title=c['title'], file=c['file'], light=self.th['light'], forces=c['forces'], half_names=c['half_names'],
            amb_day=c['amb_day'], amb_night=c['amb_night'], fog=c['fog'],
            weather=[(w1, (-W * 64.0 + 700, -H * 64.0 + 700, W * 64.0 - 700, H * 64.0 - 700)),
                     (w2, (-W * 64.0 + 700, -H * 64.0 + 700, W * 64.0 - 700, H * 64.0 - 700))],
            sites=[halls_a, halls_b],
            desc_script=c['lobby'] + ' Host chooses an AI difficulty tier (8 levels).',
            desc_lobby=c['lobby'] + ' %d gold mines, central temple with bosses, 50 marketplace items + 10 rare relics, '
                                    '12 legendary items. Host picks one of 8 AI difficulty tiers.' % len(self.mines),
        )


if __name__ == '__main__':
    import sys
    import time
    for th in (sys.argv[1:] or ['jungle', 'desert']):
        t0 = time.time()
        lay = SitesLayout(th)
        print('%s: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, crags %d, ponds %d' % (
            th, time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.crags), len(lay.ponds)))
        print('\n'.join(lay.problems) or 'no placement problems')
