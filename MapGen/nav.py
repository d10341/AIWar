"""AI Commander navigation table (navRow[0..29], file _aiw_src\\cm_layer\\nav\\<map>.txt) from the finished layout.

The table belongs to the AI Commander layer (_aiw_src\\cm_layer.py), whose army code reads it through Nav_Load /
Nav_Step: 30 x 30 nodes 1024 world units apart from -14848 (cell 12 + 8 i on a 256-cell map). Every node is 7 digits:
3 for an 8-bit mask of the neighbours it links to (bit b = direction b: E, NE, N, NW, W, SW, S, SE), then 2 + 2 for its
offset from its grid point in 32-unit steps (+20, so 00..40 = -640..+640 units).

- A node sits on the open cell nearest to its grid point (at most 5 cells away) that can be reached on foot from the
  first base (trees, buildings, water and cliffs in the way); with none it is closed ("0002020", as in the original).
- Two neighbouring nodes are linked when one can walk from one to the other (8 directions, no squeezing diagonally
  between two blocked cells) within 1.6 times their straight distance.
- Way Gates are not in the table (it only knows links between neighbours); units path through the gates themselves.

The first table came with the AI Commander layer and was only right for the layouts of 2026-11-30. Since 2026-12-02
MapGen\\build_map.py recomputes it on every build (more trees, way gates, other mines and fountains).
Note: the AIW layer (_aiw_src\\patch_map.py) no longer starts the timer that builds the distance fields
(Nav_Work), so on the finished maps the table is loaded but the army orders come from the AW commander.
"""
import heapq
import math

N = 30
STEP = 8                       # cells between two nodes (1024 / 128)
ORIGIN = -14848.0              # world x / y of node 0
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
DETOUR = 1.6


def nav_rows(lay):
    W, H = lay.t.W, lay.t.H
    walk = lay.cell_walkable_terrain()
    foot = lay.footprint_cells()
    trees = set(getattr(lay, 'tree_cells', set()))
    reach = lay.reachable(walk, trees, foot)

    def grid(k, size):
        return ORIGIN / 128.0 + size / 2.0 + STEP * k

    nodes = {}
    for j in range(N):
        for i in range(N):
            px, py = grid(i, W), grid(j, H)
            best = None
            for dy in range(-6, 6):
                for dx in range(-6, 6):
                    cx, cy = int(math.floor(px)) + dx, int(math.floor(py)) + dy
                    if not (0 <= cx < W and 0 <= cy < H) or not reach[cy * W + cx]:
                        continue
                    ox = int(round((cx + 0.5 - px) * 4))
                    oy = int(round((cy + 0.5 - py) * 4))
                    if abs(ox) > 20 or abs(oy) > 20:
                        continue
                    d = ox * ox + oy * oy
                    if best is None or d < best[0]:
                        best = (d, cx, cy, ox, oy)
            if best:
                nodes[(i, j)] = best[1:]

    def steps(c):
        x, y = c
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or not reach[ny * W + nx]:
                continue
            if dx and dy and not (reach[y * W + nx] and reach[ny * W + x]):
                continue
            yield (nx, ny), (1.41421356 if dx and dy else 1.0)

    masks = {}
    for (i, j), (cx, cy, ox, oy) in nodes.items():
        want = {}
        for b, (dx, dy) in enumerate(DIRS):
            nb = nodes.get((i + dx, j + dy))
            if nb:
                want[(nb[0], nb[1])] = (b, DETOUR * math.hypot(nb[0] - cx, nb[1] - cy) + 0.5)
        if not want:
            continue
        limit = max(v[1] for v in want.values())
        dist = {(cx, cy): 0.0}
        pq = [(0.0, (cx, cy))]
        m = masks.get((i, j), 0)
        while pq:
            d, c = heapq.heappop(pq)
            if d > dist.get(c, 1e18):
                continue
            if c in want and d <= want[c][1]:
                m |= 1 << want[c][0]
            for n, w in steps(c):
                nd = d + w
                if nd <= limit and nd < dist.get(n, 1e18):
                    dist[n] = nd
                    heapq.heappush(pq, (nd, n))
        masks[(i, j)] = m
    # links go both ways
    for (i, j), m in list(masks.items()):
        for b, (dx, dy) in enumerate(DIRS):
            if m >> b & 1:
                k = (i + dx, j + dy)
                masks[k] = masks.get(k, 0) | 1 << ((b + 4) % 8)
    rows = []
    for j in range(N):
        r = []
        for i in range(N):
            n, m = nodes.get((i, j)), masks.get((i, j), 0)
            r.append('%03d%02d%02d' % (m, n[2] + 20, n[3] + 20) if n and m else '0002020')
        rows.append('    set navRow[%d] = "%s"' % (j, ''.join(r)))
    return rows


def write(lay, path):
    rows = nav_rows(lay)
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(rows) + '\n')
    return sum(1 for row in rows for k in range(N) if row.split('"')[1][7 * k:7 * k + 3] != '000')
