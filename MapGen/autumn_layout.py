"""Harvest Rings 6v6 - autumn Lordaeron, base sites on two concentric rings around a central keep.

Outer ring: 10 sites (5 per half), inner ring: 8 sites (4 per half), point symmetric.  Same random-spawn rules
as the other site maps (each team gets the west or the east half at random, each player a random site of it),
mixed flat / plateau bases, ponds and rocky knolls between the rings, autumn woods in the corners.
"""
import math
import random
import sites_layout as SL
from sites_layout import SitesLayout, W, H, MARGIN, SITE_HX, SITE_HY, SITE_R
from layout import rrect, rot

CAMPS = {
    1: [['nspg', 'nspg', 'nspb'], ['ngno', 'ngno', 'ngna'], ['nmrl', 'nmrl', 'nmrr']],
    2: [['nftr', 'nftr', 'nfsp'], ['ngrk', 'ngrk', 'ngno'], ['nmrr', 'nmrr', 'nmrl', 'nmrl']],
    3: [['ngnb', 'ngns', 'ngnw', 'ngno'], ['nogr', 'nogr', 'ngno'], ['nftt', 'nftr', 'nfsp', 'nftr']],
    4: [['nftb', 'nfsh', 'nftt', 'nftr'], ['nogm', 'nomg', 'nogr'], ['nrdk', 'nrdk', 'nogr']],
    5: [['nftk', 'nftb', 'nfsh'], ['ngst', 'ngst', 'ngrk'], ['nrdr', 'nrdk', 'nrdk']],
    6: [['nogl', 'nogm', 'nomg', 'nogr'], ['nrdr', 'nrdr', 'nrdk', 'nrdk']],
    7: [['nrwm', 'nrdr', 'nrdr']],
}

SL.THEMES['autumn'] = dict(
    tileset='F', light='F', split='vertical',
    ground=['Fgrs', 'Fgrd', 'Fdrt', 'Fdro', 'Fdrg', 'Frok', 'Vcbp', 'Vstp'],
    roles=dict(base='Fgrs', alt='Fgrd', dirt='Fdrt', rough='Fdro', gdirt='Fdrg', shore='Fdro', plaza='Vstp',
               plaza2='Vcbp', leaves='Fgrd', crag='Frok', grass='Fgrs'),
    cliffs=['CFdi', 'CFgr'],
    trees=[('FTtw', 1.0)], tree_scale=(0.85, 1.25),
    forest=(-0.3, -0.5, 0.93, 0.5), border_forest=12, max_depth=10,
    n_crags=5, n_ponds=4, pond_r=(4.0, 6.5),
    merc='nmer',
    camps=CAMPS,
    cfg=dict(
        title='Harvest Rings 6v6 - AI Wars', file='(12)HarvestRings_6v6_AI.w3x',
        forces=('Crimson Order', 'Golden Host'), half_names=('west', 'east'),
        amb_day='LordaeronFallDay', amb_night='LordaeronFallNight',
        fog=(3400.0, 9500.0, 0.80, 0.64, 0.46),
        weather_ids=('LRaa', 'WNcw'),
        lobby='6 vs 6 in autumn Lordaeron: eighteen bases on two rings around a central keep, half of them flat and half on '
              'plateaus. RANDOM SPAWNS: every team gets the west or the east half at random and every player a random base of it.',
    ),
)

OUTER_R, INNER_R = 100.0, 54.0


class AutumnLayout(SitesLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'autumn', seed=4419)

    def place_sites(self):
        r = random.Random(2468)
        best = None
        for attempt in range(600):
            pts = []
            for k in range(5):
                a = math.radians(108 + 36 * k + r.uniform(-4, 4))
                rad = OUTER_R + r.uniform(-4, 3)
                pts.append((int(round(128 + math.cos(a) * rad)), int(round(128 + math.sin(a) * rad))))
            for k in range(4):
                a = math.radians(112.5 + 45 * k + r.uniform(-4, 4))
                rad = INNER_R + r.uniform(-2, 4)
                pts.append((int(round(128 + math.cos(a) * rad)), int(round(128 + math.sin(a) * rad))))
            if not all(24 <= x <= W - 24 and 24 <= y <= H - 24 and self.canonical(x, y) for x, y in pts):
                continue
            allp = pts + [rot(p) for p in pts]
            md = min(math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(allp) for b in allp[i + 1:])
            if md >= 39 and (best is None or md > best[0]):
                best = (md, pts)
        if best is None:
            raise SystemExit('could not place the rings')
        pts = sorted(best[1], key=lambda p: (p[1], p[0]))
        self.sites = [dict(c=p) for p in pts]
        allc = self.plateaus()
        for s in self.sites:
            s['d'] = self.pick_dir(s['c'], allc)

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

        for (a, b, c) in self.crags:
            for (cx, cy) in ((a, b), rot((a, b))):
                for _ in range(int(c * c * 1.1)):
                    px, py = cx + rng.uniform(-c, c), cy + rng.uniform(-c, c)
                    if ok_flat(px, py) and t.layer[t.i(int(px), int(py))] == 3:
                        add('LRrk', px, py, rng.randint(0, 9), (0.9, 1.4))
        for _ in range(6000):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if ok_flat(px, py):
                if rng.random() < 0.45:
                    add('ZPfw', px, py, rng.randint(0, 4))
                else:
                    add('ZPsh', px, py, rng.randint(0, 2))
        for _ in range(700):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3):
                continue
            cx, cy = self.canon(px, py)
            if self.path_dist(cx, cy) < 2.0 or self.path_dist(W - cx, H - cy) < 2.0:
                continue
            if any((cx - a) ** 2 + (cy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            k = rng.random()
            add('LRrk' if k < 0.6 else ('LOhb' if k < 0.85 else 'LOwb'), px, py, rng.randint(0, 4))
        for (a, b, c) in self.ponds:
            for (cx, cy) in ((a, b), rot((a, b))):
                for _ in range(int(c * c * 1.2)):
                    ang, rr = rng.uniform(0, 6.28), rng.uniform(0, c + 2)
                    px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
                    k = t.i(int(px), int(py))
                    real = self.real(k)
                    if t.water[k] is not None and real < -120 and rng.random() < 0.3:
                        add('LPfp', px, py, rng.randint(0, 2), z=-89.6)
                    elif -100 < real < -50 and rng.random() < 0.6:
                        add('LPrs', px, py, rng.randint(0, 3))
                    elif -50 <= real < -10 and rng.random() < 0.3:
                        add('APct', px, py)
                for _ in range(3):
                    add('AWfs', cx + rng.uniform(-2, 2), cy + rng.uniform(-2, 2), 0, z=-89.6)
        for (rx, ry, d, w) in self.ramps:
            ox, oy = (-d[1], d[0]) if isinstance(d, tuple) else (0, 1)
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    add('LOlp', px, py, rng.randint(0, 1), (1.0, 1.0))
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), did in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), ('LSwl', 'LOh1', 'LOhb', 'LOth')):
                for (px, py) in ((cx + a, cy + b), rot((cx + a, cy + b))):
                    if ok_flat(px, py, 1):
                        add(did, px, py, rng.randint(0, 1), (0.95, 1.05))
        for _ in range(40):
            px, py = rng.uniform(MARGIN + 10, W - MARGIN - 10), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if ok_flat(px, py):
                add('AObd', px, py)


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = AutumnLayout()
    print('autumn: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, crags %d, ponds %d, flat %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.crags),
        len(lay.ponds), sum(1 for s in lay.sites if s['flat'])))
    print('\n'.join(lay.problems) or 'no placement problems')
