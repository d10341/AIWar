"""Hidden-base maps: eighteen base glades scattered anywhere in thick woods, linked by winding trails.

Every player (whatever the team) spawns at a random one of the 18 sites, so allies and enemies can be anywhere and
must be scouted.  Obstacles: plateau bases, rocky knolls, lakes, creep camps on the trails.  The theme is taken from
an existing generator (picked at random when the maps were made): desert (Barrens) and maze (Ashenvale).
"""
import copy
import math
import random
import sites_layout as SL
from sites_layout import SitesLayout, W, H, MARGIN
from layout import rot
from maze_layout import MazeLayout


def wild_theme(base, title, file, forces, lobby):
    th = copy.deepcopy(SL.THEMES[base])
    th['n_ponds'], th['pond_r'], th['n_crags'] = 6, (5.0, 8.0), 8
    th['border_forest'] = 14
    th['split'] = 'vertical'          # only used to build the symmetric layout; spawns ignore it
    th['cfg'] = dict(th['cfg'])
    th['cfg'].update(title=title, file=file, forces=forces, lobby=lobby)
    return th


SL.THEMES['wild_desert'] = wild_theme(
    'desert', 'Lost Oasis 6v6 - AI Wars', '(12)LostOasis_6v6_AI.w3x', ('Sun Clans', 'Moon Clans'),
    '6 vs 6 hidden in thick savanna woods. COMPLETELY RANDOM SPAWNS: eighteen base glades all over the map, any player can '
    'start in any of them - allies and enemies must be found. Winding trails, lakes, plateaus and creeps block the way.')
SL.THEMES['wild_maze'] = wild_theme(
    'maze', 'Whispering Wilds 6v6 - AI Wars', '(12)WhisperingWilds_6v6_AI.w3x', ('Sun Clans', 'Moon Clans'),
    '6 vs 6 hidden in an ancient Ashenvale forest. COMPLETELY RANDOM SPAWNS: eighteen base glades all over the map, any '
    'player can start in any of them - allies and enemies must be found. Winding trails, lakes, plateaus and creeps.')


class WildMixin(object):
    WOOD_GAP = 16.0           # radius of the open glade around a base

    def place_sites(self):
        cands = []
        r = random.Random(9090 + len(self.theme_name))
        for attempt in range(3000):
            pts = []
            tries = 0
            while len(pts) < 9 and tries < 600:
                tries += 1
                x, y = r.randint(24, W // 2 - 6), r.randint(24, H - 24)
                if not self.canonical(x, y) or math.hypot(x - 128, y - 128) < 34:
                    continue
                others = pts + [rot(p) for p in pts] + [rot((x, y))]
                if all(math.hypot(x - a, y - b) >= 38 for a, b in others):
                    pts.append((x, y))
            if len(pts) < 9:
                continue
            allp = pts + [rot(p) for p in pts]
            md = min(math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(allp) for b in allp[i + 1:])
            # prefer layouts that use the whole map (no big empty quarter)
            spread = min(min(math.hypot(gx - a, gy - b) for (a, b) in allp) for gx in (40, 128, 216) for gy in (40, 128, 216)) * -0.3
            score = md + spread
            cands.append((score, pts))
        cands.sort(key=lambda c: -c[0])
        for score, pts in cands:
            self.sites = [dict(c=p) for p in sorted(pts, key=lambda p: (p[1], p[0]))]
            allc = self.plateaus()
            try:
                for s in self.sites:
                    s['d'] = self.pick_dir(s['c'], allc)
            except SystemExit:
                continue                  # some site has no room for its ramp: try the next layout
            return
        raise SystemExit('could not place the base sites')

    def place_nodes_sites(self):
        SitesLayout.place_nodes_sites(self)
        # bend every trail: straight cut lines become winding forest paths
        wind = []
        for (x1, y1, x2, y2, rr) in self.paths:
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 10:
                wind.append((x1, y1, x2, y2, rr))
                continue
            seed = int(x1 * 7 + y1 * 13 + x2 * 17 + y2 * 19)
            g = random.Random(seed)
            n = max(3, int(L / 7))
            px, py = -(y2 - y1) / L, (x2 - x1) / L
            amp = min(11.0, L * 0.18) * g.choice((-1, 1))
            pts = []
            for i in range(n + 1):
                t = i / float(n)
                off = amp * math.sin(math.pi * t) + (g.uniform(-2.0, 2.0) if 0 < i < n else 0.0)
                pts.append((x1 + (x2 - x1) * t + px * off, y1 + (y2 - y1) * t + py * off))
            for (a, b) in zip(pts, pts[1:]):
                wind.append((a[0], a[1], b[0], b[1], min(rr, 3.0)))
        self.paths = wind

    def forest_density(self, x, y):
        t = self.t
        k = t.i(min(max(int(round(x)), 0), W), min(max(int(round(y)), 0), H))
        if self.real(k) < -40 or t.ramp[k]:
            return 0.0
        for (cx, cy, r) in self.clear:
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                return 0.0
        if self.path_dist(x, y) < 0 or self.path_dist(W - x, H - y) < 0:
            return 0.0
        for (px, py, rad) in self.ponds + [(W - a, H - b, c) for (a, b, c) in self.ponds]:
            if math.hypot(x - px, y - py) < rad + 3.0:
                return 0.0
        for (rx, ry, d, w) in self.ramps:
            if (x - rx) ** 2 + (y - ry) ** 2 < (w + 5) ** 2:
                return 0.0
        layer = t.layer[k]
        cd = self.cdist[k]
        for (a, b) in self.plateaus():
            dd = math.hypot(x - a, y - b)
            if dd < self.WOOD_GAP + 4:
                if layer == 3:
                    return 0.9 if 1 <= cd <= 3 else 0.0
                if dd < self.WOOD_GAP:
                    return 0.0
        if layer == 3:
            return 0.0                    # knolls / crags
        if math.hypot(x - 128, y - 128) < 22:
            return 0.0
        if cd <= 1:
            return 0.0
        # thick woods everywhere else, with a few small natural clearings
        v = self.nz3(x * 1.4, y * 1.4)
        return 0.0 if v < -0.8 else 0.96

    def make_cfg(self):
        SitesLayout.make_cfg(self)
        self.cfg['spawn_any'] = True


class WildDesert(WildMixin, SitesLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'wild_desert', seed=2207)


class WildMaze(WildMixin, MazeLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'wild_maze', seed=5813)


if __name__ == '__main__':
    import sys
    import time
    for cls in (WildDesert, WildMaze):
        t0 = time.time()
        lay = cls()
        print('%s: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, ponds %d, crags %d, carved %d' % (
            cls.__name__, time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps),
            len(lay.shops), len(lay.ponds), len(lay.crags), lay.carved))
        print('\n'.join(lay.problems) or 'no placement problems')
