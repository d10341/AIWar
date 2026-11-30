"""Ashen City 6v6 - a ruined gothic city (Dalaran Ruins tileset), standard races.

Same site rules as the other random-spawn maps (west / east halves by definition, nine bases per half, mixed flat
and plateau bases).  The city: a street grid of broken brick roads, ruined buildings (destructible) standing in the
blocks, dead city trees, rubble, columns, statues and power generators; ash and fog in the air.
"""
import math
import random
import sites_layout as SL
from sites_layout import SitesLayout, W, H, MARGIN
from layout import rot

STREET = 24          # street spacing (cells), aligned on the map centre so the grid stays symmetric

SL.THEMES['city'] = dict(
    tileset='X', light='X', split='vertical',
    ground=['Xdtr', 'Xdrt', 'Xblm', 'Xbtl', 'Xsqd', 'Xrtl', 'Xgsb', 'Xhdg', 'Xwmb'],
    roles=dict(base='Xdtr', alt='Xdrt', dirt='Xdrt', rough='Xdtr', gdirt='Xhdg', shore='Xdrt', plaza='Xsqd',
               plaza2='Xbtl', leaves='Xdtr', crag='Xblm', grass='Xgsb'),
    cliffs=['CXdi', 'CXsq'],
    trees=[('YTwt', 1.0)], tree_vars=2, tree_scale=(0.9, 1.25),
    forest=(-0.15, -0.35, 0.92, 0.5), border_forest=10, max_depth=10,
    n_crags=5, n_ponds=0, pond_r=(4.0, 6.0),
    merc='nmer',
    camps={
        1: [['nban', 'nban'], ['nwiz', 'nwiz'], ['nske', 'nske', 'nske']],
        2: [['nbrg', 'nban', 'nban'], ['nwiz', 'nwiz', 'nwiz'], ['ngrk', 'nske', 'nske']],
        3: [['nrog', 'nbrg', 'nbrg'], ['nwzr', 'nwiz', 'nwiz'], ['nskf', 'nskm', 'nske']],
        4: [['nass', 'nrog', 'nrog'], ['nwzr', 'nwzr', 'nwiz'], ['nskm', 'nskf', 'nskf', 'nske']],
        5: [['nenf', 'nass', 'nrog'], ['nwzg', 'nwzr', 'nwzr'], ['ngst', 'ngrk', 'ngrk']],
        6: [['ngst', 'ngst', 'nwzr'], ['nenf', 'nenf', 'nass'], ['nwzg', 'nwzg', 'nwzr']],
        7: [['nbld', 'nenf', 'nenf'], ['nwzd', 'nwzg', 'nwzg'], ['nggr', 'ngst']],
    },
    cfg=dict(
        title='Ashen City 6v6 - AI Wars', file='(12)AshenCity_6v6_AI.w3x',
        forces=('Western Front', 'Eastern Front'), half_names=('west', 'east'),
        amb_day='DalaranDay', amb_night='DalaranNight',
        fog=(2600.0, 7800.0, 0.46, 0.43, 0.40),
        weather_ids=('FDwl', 'WOlw'),
        lobby='6 vs 6 in a ruined gothic city: broken streets, collapsed buildings, ash in the air. RANDOM SPAWNS on two '
              'fronts (west / east), mixed flat and plateau bases.',
    ),
)


class CityLayout(SitesLayout):
    def __init__(self):
        SitesLayout.__init__(self, 'city', seed=7171)

    def on_street(self, x, y, extra=0.0):
        sx = abs(((x - W / 2.0) + STREET / 2.0) % STREET - STREET / 2.0)
        sy = abs(((y - H / 2.0) + STREET / 2.0) % STREET - STREET / 2.0)
        return min(sx, sy) < 2.2 + extra

    def forest_density(self, x, y):
        if self.on_street(x, y, 1.0):
            return 0.0
        for (a, b) in self.plateaus():
            if math.hypot(x - a, y - b) < 19:
                k = self.t.i(int(round(x)), int(round(y)))
                if self.t.layer[k] != 3:
                    return 0.0
        return SitesLayout.forest_density(self, x, y)

    def paint_theme(self):
        SitesLayout.paint_theme(self)
        t = self.t
        R = self.R
        rng = random.Random(55)
        for y in range(t.ny):
            for x in range(t.nx):
                k = t.i(x, y)
                if t.ramp[k] or self.cdist[k] <= 1 or self.real(k) < -20 or t.layer[k] != 2:
                    continue
                if self.on_street(x, y, -0.6):
                    t.tex[k] = R['plaza2'] if rng.random() < 0.82 else R['rough']      # broken brick roads
                elif self.on_street(x, y, 0.6) and rng.random() < 0.6:
                    t.tex[k] = R['plaza']

    def place_forest(self):
        SitesLayout.place_forest(self)
        # turn solid 3x3 / 2x2 blocks of the wood into ruined buildings (destructible, same footprint as the trees)
        t = self.t
        cells = self.tree_cells
        rng = random.Random(808)
        ruins = []
        used = set()
        for (ix, iy) in sorted(cells):
            if not self.canonical(ix + 0.5, iy + 0.5) or rng.random() > 0.08:
                continue
            for size, did in ((3, 'XTvt'), (2, 'XTbd')):
                block = [(ix + a, iy + b) for a in range(size) for b in range(size)]
                if all(c in cells and c not in used for c in block):
                    lay = {t.layer[t.i(cx + a, cy + b)] for (cx, cy) in block for a in (0, 1) for b in (0, 1)}
                    if len(lay) != 1:
                        continue
                    ruins.append((did, ix + size / 2.0, iy + size / 2.0, size))
                    used |= set(block)
                    break
        drop = set()
        for (did, x, y, size) in ruins:
            for cell in [(int(x - size / 2.0) + a, int(y - size / 2.0) + b) for a in range(size) for b in range(size)]:
                drop |= set(self.cell_images(*cell))
        self.trees = [tr for tr in self.trees if (int(tr[1]), int(tr[2])) not in drop]
        # the ruins keep blocking the same cells, so tree_cells (used for reachability) stays as it was
        self.ruins = []
        for (did, x, y, size) in ruins:
            for (a, b) in self.point_images(x, y):
                self.ruins.append((did, a, b, self.height_at(a, b), rng.uniform(0.9, 1.05), rng.randint(0, 1 if did == 'XTbd' else 0)))

    def place_decor(self):
        t = self.t
        rng = self.rng
        dec = self.decor
        tc = self.tree_cells
        foot = self.footprint_cells()
        for (did, x, y, z, sc, var) in self.ruins:
            size = 3 if did == 'XTvt' else 2
            block = [(int(x - size / 2.0) + a, int(y - size / 2.0) + b) for a in range(size) for b in range(size)]
            if all(c in tc for c in block):          # a lane was cut through here: leave the ruin out
                dec.append((did, x, y, z, sc, var, 4.71239))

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

        def add(did, px, py, var=0, sc=(0.9, 1.1), mirror=True):
            ang = rng.uniform(0, 6.28)
            s_ = rng.uniform(*sc)
            for (x, y) in (self.point_images(px, py) if mirror else [(px, py)]):
                dec.append((did, x, y, self.height_at(x, y), s_, var, ang))

        for (a, b, c) in self.crags:
            for _ in range(int(c * c * 1.1)):
                px, py = a + rng.uniform(-c, c), b + rng.uniform(-c, c)
                if ok_flat(px, py) and t.layer[t.i(int(px), int(py))] == 3:
                    did = rng.choice(('ZOd2', 'LRrk', 'LRrk'))
                    add(did, px, py, rng.randint(0, 9) if did == 'LRrk' else 0, (0.9, 1.3))
        # lanterns along the streets, a few blocking props in the blocks (never on a street or a trail)
        for _ in range(900):
            px, py = rng.uniform(MARGIN + 3, W / 2.0 - 2), rng.uniform(MARGIN + 3, H - MARGIN - 3)
            if not self.canonical(px, py) or not ok_flat(px, py, 2):
                continue
            if self.on_street(px, py, 1.6) and not self.on_street(px, py, 0.4):
                if rng.random() < 0.18:
                    add('YOlp', px, py)
                continue
            if self.on_street(px, py, 2.0) or self.path_dist(px, py) < 2.0 or self.path_dist(W - px, H - py) < 2.0:
                continue
            if any((px - a) ** 2 + (py - b) ** 2 < (r + 2) ** 2 for (a, b, r) in self.clear):
                continue
            k = rng.random()
            did = 'LRrk' if k < 0.35 else ('YSco' if k < 0.55 else ('XOcs' if k < 0.65 else ('YOgr' if k < 0.85 else 'YOob')))
            var = rng.randint(0, 9) if did == 'LRrk' else (rng.randint(0, 3) if did == 'YOgr' else 0)
            add(did, px, py, var)
        for s in self.sites:
            (cx, cy) = s['c']
            for (a, b), did in zip(((-7, 7), (7, -7), (-8, -6), (6, 8)), ('YOst', 'YSco', 'XOcl', 'YSco')):
                if ok_flat(cx + a, cy + b, 1):
                    add(did, cx + a, cy + b)
        for (rx, ry, d, w) in self.ramps:
            if not self.canonical(rx, ry):
                continue
            ox, oy = (-d[1], d[0]) if isinstance(d, tuple) else (0, 1)
            for s_ in (-1, 1):
                px, py = rx + ox * s_ * (w + 1.5), ry + oy * s_ * (w + 1.5)
                if ok_flat(px, py):
                    add('XOcl', px, py)
        # the ruined citadel at the centre and energy fields over the plazas
        for (a, b) in ((128 - 10.5, 128 + 9.5),):
            if ok_flat(a, b, 1):
                add('ZOdt', a, b)
        for _ in range(30):
            px, py = rng.uniform(MARGIN + 10, W / 2.0), rng.uniform(MARGIN + 10, H - MARGIN - 10)
            if self.canonical(px, py) and ok_flat(px, py) and self.on_street(px, py, -1.0):
                add('YZef', px, py)



if __name__ == '__main__':
    import time
    t0 = time.time()
    lay = CityLayout()
    print('city: %.1fs; trees %d, ruins %d, decor %d, mines %d, camps %d, shops %d, carved %d' % (
        time.time() - t0, len(lay.trees), len(lay.ruins), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops), lay.carved))
    print('\n'.join(lay.problems) or 'no placement problems')
