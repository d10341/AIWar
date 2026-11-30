"""Moonwood Maze 6v6 - an Ashenvale forest maze with randomized spawns.

Old-growth forest covers almost all of the map; the bases sit in glades and are linked by trails cut through the
woods, plus a few hidden glades with moonwell ponds.  The team halves are split along the anti-diagonal
(south-west / north-east), by definition only.  Same rules as the other site maps.
"""
import math
import random
import sites_layout as SL
from sites_layout import SitesLayout, W, H, MARGIN
from layout import rot

SL.THEMES['maze'] = dict(
    tileset='A', light='A', split='anti',
    ground=['Agrs', 'Agrd', 'Adrt', 'Adrd', 'Adrg', 'Alvd', 'Arck', 'Avin', 'Vcbp'],
    roles=dict(base='Agrs', alt='Agrd', dirt='Adrt', rough='Adrd', gdirt='Adrg', shore='Adrt', plaza='Vcbp',
               plaza2='Adrd', leaves='Alvd', crag='Arck', grass='Agrs'),
    cliffs=['CAgr', 'CAdi'],
    trees=[('ATtr', 1.0)], tree_vars=5, tree_scale=(0.9, 1.25),
    forest=(-0.75, -0.95, 0.95, 0.7), border_forest=14, max_depth=10,
    n_crags=4, n_ponds=6, pond_r=(4.0, 6.0),
    merc='nmr5',
    camps={
        1: [['nspr', 'nsat'], ['nwlt', 'nwlt'], ['ndtp', 'nsat']],
        2: [['nwlt', 'nwlt', 'nsat'], ['nltl', 'nltl'], ['ndtp', 'ndtp', 'nsat']],
        3: [['ngrw', 'nwlt', 'nwlt'], ['nsts', 'nsat', 'nsat'], ['ndtt', 'ndtp', 'ndtp'], ['nssp', 'nspr', 'nspr']],
        4: [['nfrl', 'nfrs', 'nwlt'], ['nsgt', 'nssp', 'nssp'], ['ndtb', 'ndtt', 'ndtp'], ['nwlg', 'nwlt', 'nwlt']],
        5: [['nstl', 'nsts', 'nsts'], ['nwlg', 'nwlg', 'nfrs'], ['ndth', 'ndtt', 'ndtt']],
        6: [['nfrb', 'nfrl', 'nfrl'], ['nthl', 'nstl', 'nstl'], ['nwld', 'nwlg', 'nwlg'], ['ndtw', 'ndth', 'ndtb']],
        7: [['ngrd', 'ngdk', 'ngdk']],
    },
    cfg=dict(
        title='Moonwood Maze 6v6 - AI Wars', file='(12)MoonwoodMaze_6v6_AI.w3x',
        forces=('Moon Wardens', 'Thorn Clans'), half_names=('south-west', 'north-east'),
        amb_day='AshenvaleDay', amb_night='AshenvaleNight',
        fog=(2400.0, 7400.0, 0.30, 0.42, 0.40),
        weather_ids=('RAlr', 'LRma'),
        lobby='6 vs 6 in an Ashenvale forest maze: bases in glades linked by trails through old-growth woods, split along the '
              'anti-diagonal. RANDOM SPAWNS: every team gets a random half and every player a random one of nine glades.',
    ),
)


class MazeLayout(SitesLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'maze', seed=3127)

    def forest_density(self, x, y):
        # glades around every base site and around the ponds stay open
        for (a, b) in self.plateaus():
            if math.hypot(x - a, y - b) < 21:
                k = self.t.i(int(round(x)), int(round(y)))
                if self.t.layer[k] != 3:
                    return 0.0
        for (px, py, rad) in self.ponds + [(W - a, H - b, c) for (a, b, c) in self.ponds]:
            if math.hypot(x - px, y - py) < rad + 7:
                return 0.0
        return SitesLayout.forest_density(self, x, y)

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
                        add('ARrk', px, py, rng.randint(0, 9), (0.9, 1.4))
        for _ in range(7000):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if ok_flat(px, py):
                k = rng.random()
                if k < 0.4:
                    add('ZPfw', px, py, rng.randint(0, 4))
                elif k < 0.75:
                    add('ZPsh', px, py, rng.randint(0, 2))
                else:
                    add('APms', px, py, rng.randint(0, 3))
        for _ in range(600):
            px, py = rng.uniform(MARGIN + 2, W - MARGIN - 2), rng.uniform(MARGIN + 2, H - MARGIN - 2)
            if not ok_flat(px, py, 3):
                continue
            cx, cy = self.canon(px, py)
            if self.path_dist(cx, cy) < 2.0 or self.path_dist(W - cx, H - cy) < 2.0:
                continue
            if any((cx - a) ** 2 + (cy - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            k = rng.random()
            add('ARrk' if k < 0.45 else ('AOhs' if k < 0.65 else ('APbs' if k < 0.85 else 'ASbr')), px, py, 0 if k >= 0.45 and k < 0.85 else rng.randint(0, 2))
        for (a, b, c) in self.ponds:
            for (cx, cy) in ((a, b), rot((a, b))):
                for _ in range(int(c * c * 1.2)):
                    ang, rr = rng.uniform(0, 6.28), rng.uniform(0, c + 2)
                    px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
                    k = t.i(int(px), int(py))
                    real = self.real(k)
                    if t.water[k] is not None and real < -120 and rng.random() < 0.35:
                        add('AWfl', px, py, rng.randint(0, 2), z=-89.6)
                    elif -60 <= real < -10 and rng.random() < 0.35:
                        add('APct', px, py)
                for (dx, dy) in ((c + 3, 0), (-c - 3, 0)):
                    if ok_flat(cx + dx, cy + dy, 1):
                        add('AOnt', cx + dx, cy + dy, rng.randint(0, 2), (1.0, 1.0))
                for _ in range(3):
                    add('AWfs', cx + rng.uniform(-2, 2), cy + rng.uniform(-2, 2), 0, z=-89.6)
        for (rx, ry, d, w) in self.ramps:
            ox, oy = (-d[1], d[0]) if isinstance(d, tuple) else (0, 1)
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    add('AOnt', px, py, rng.randint(0, 2), (1.0, 1.0))
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), did in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), ('AOsk', 'ASbc', 'AOnt', 'AObo')):
                for (px, py) in ((cx + a, cy + b), rot((cx + a, cy + b))):
                    if ok_flat(px, py, 1):
                        add(did, px, py, 0 if did in ('AOsk',) else rng.randint(0, 1), (0.95, 1.05))
        for _ in range(40):
            px, py = rng.uniform(MARGIN + 10, W - MARGIN - 10), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if ok_flat(px, py):
                add('AObd', px, py)


if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = MazeLayout()
    print('maze: %.1fs; trees %d, decor %d, mines %d, camps %d, shops %d, ponds %d, carved %d, flat %d' % (
        time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), len(lay.ponds),
        lay.carved, sum(1 for s in lay.sites if s['flat'])))
    print('\n'.join(lay.problems) or 'no placement problems')
