"""Offline sanity checks of the generated map (terrain legality + walkability connectivity)."""
import collections
import math
import sys
import variants
from minimap import build_wpm


def check_layers(t):
    bad = 0
    for y in range(t.ny):
        for x in range(t.nx):
            v = t.layer[t.i(x, y)]
            for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < t.nx and 0 <= yy < t.ny:
                    u = t.layer[t.i(xx, yy)]
                    if abs(u - v) > 1:
                        bad += 1
    saddles = 0
    for y in range(t.ny - 1):
        for x in range(t.nx - 1):
            a, b, c, d = t.layer[t.i(x, y)], t.layer[t.i(x + 1, y)], t.layer[t.i(x, y + 1)], t.layer[t.i(x + 1, y + 1)]
            if a == d and b == c and a != b:
                saddles += 1
    return bad, saddles


def walk_grid(lay, wpm):
    W, H = lay.t.W, lay.t.H
    Wp = W * 4
    grid = bytearray(Wp * Wp)
    data = wpm[16:]
    for i in range(Wp * Wp):
        grid[i] = 0 if (data[i] & 0x02) else 1
    # trees block 4x4 pathing cells
    for tid, px, py, z, sc, var in lay.trees:
        cx = int(px * 4)
        cy = int(py * 4)
        for dy in range(-2, 2):
            for dx in range(-2, 2):
                x, y = cx + dx, cy + dy
                if 0 <= x < Wp and 0 <= y < Wp:
                    grid[y * Wp + x] = 0
    # gold mines (16x16 pathing px), shops (12x12) and the town halls block their footprint
    blocks = [(px, py, 8) for (px, py, amt, tag) in lay.mines] + [(px, py, 6) for (i, px, py) in lay.shops]
    blocks += [(wx / 128 + W / 2, wy / 128 + H / 2, 8) for (wx, wy) in lay.starts]
    for (px, py, h) in blocks:
        cx, cy = int(round(px * 4)), int(round(py * 4))
        for dy in range(-h, h):
            for dx in range(-h, h):
                grid[(cy + dy) * Wp + cx + dx] = 0
    return grid, Wp


def bfs(grid, Wp, start):
    dist = [-1] * (Wp * Wp)
    sx, sy = start
    q = collections.deque()
    # find nearest walkable
    best = None
    for r in range(0, 30):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                x, y = sx + dx, sy + dy
                if grid[y * Wp + x]:
                    best = (x, y)
                    break
            if best:
                break
        if best:
            break
    q.append(best)
    dist[best[1] * Wp + best[0]] = 0
    while q:
        x, y = q.popleft()
        d = dist[y * Wp + x]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if 0 <= xx < Wp and 0 <= yy < Wp and grid[yy * Wp + xx] and dist[yy * Wp + xx] < 0:
                dist[yy * Wp + xx] = d + 1
                q.append((xx, yy))
    return dist


def main():
    lay = variants.make(sys.argv[1] if len(sys.argv) > 1 else 'river')
    W, H = lay.t.W, lay.t.H
    MAX_DEPTH = lay.MAX_DEPTH
    t = lay.t
    bad, saddles = check_layers(t)
    print('layer jumps >1: %d, saddle cells: %d' % (bad, saddles))
    wpm = build_wpm(t)
    grid, Wp = walk_grid(lay, wpm)
    s0 = lay.starts[0]
    st = (int((s0[0] / 128 + W / 2) * 4), int((s0[1] / 128 + H / 2) * 4))
    dist = bfs(grid, Wp, st)
    ok = True
    for i, (wx, wy) in enumerate(lay.starts):
        p = (int((wx / 128 + W / 2) * 4), int((wy / 128 + H / 2) * 4))
        d = dist[p[1] * Wp + p[0]]
        # nearest reachable cell around the start
        near = min((dist[(p[1] + dy) * Wp + p[0] + dx] for dx in range(-8, 9) for dy in range(-8, 9) if dist[(p[1] + dy) * Wp + p[0] + dx] >= 0), default=-1)
        print('start %2d reachable from start 1: %s (path ~%s cells = %s tiles)' % (i + 1, near >= 0, near, near // 4 if near >= 0 else '-'))
        ok = ok and near >= 0
    for (px, py, amt, tag) in lay.mines:
        p = (int(px * 4), int(py * 4))
        near = min((dist[(p[1] + dy) * Wp + p[0] + dx] for dx in range(-14, 15) for dy in range(-14, 15) if dist[(p[1] + dy) * Wp + p[0] + dx] >= 0), default=-1)
        if near < 0:
            print('UNREACHABLE mine', tag, px, py)
            ok = False
    for (id_, px, py) in lay.shops:
        p = (int(px * 4), int(py * 4))
        near = min((dist[(p[1] + dy) * Wp + p[0] + dx] for dx in range(-14, 15) for dy in range(-14, 15) if dist[(p[1] + dy) * Wp + p[0] + dx] >= 0), default=-1)
        if near < 0:
            print('UNREACHABLE shop', id_, px, py)
            ok = False
    for (px, py, lvl, units) in lay.camps:
        p = (int(px * 4), int(py * 4))
        near = min((dist[(p[1] + dy) * Wp + p[0] + dx] for dx in range(-14, 15) for dy in range(-14, 15) if dist[(p[1] + dy) * Wp + p[0] + dx] >= 0), default=-1)
        if near < 0:
            print('UNREACHABLE camp', lvl, px, py)
            ok = False
    # trees on start positions?
    for i, (wx, wy) in enumerate(lay.starts):
        px, py = wx / 128 + W / 2, wy / 128 + H / 2
        n = sum(1 for tr in lay.trees if (tr[1] - px) ** 2 + (tr[2] - py) ** 2 < 5.5 ** 2)   # keep the hall's own ground free
        if n:
            print('trees near start', i + 1, n)
            ok = False
    # every tree can be reached by a worker: a 4-neighbour of its cell (in 4x4 px blocks) is reachable,
    # or it is at most 4 trees deep into a forest that touches reachable ground
    tree_cells = set((int(px), int(py)) for _, px, py, _, _, _ in lay.trees)
    def cell_reach(cx, cy):
        return any(dist[(cy * 4 + j) * Wp + cx * 4 + i] >= 0 for i in range(4) for j in range(4))
    depth = {}
    q = collections.deque()
    for c in tree_cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n not in tree_cells and cell_reach(*n):
                depth[c] = 1
                q.append(c)
                break
    while q:
        c = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n in tree_cells and n not in depth:
                depth[n] = depth[c] + 1
                q.append(n)
    deep = sum(1 for c in tree_cells if depth.get(c, 99) > MAX_DEPTH)
    edge = sum(1 for tr in lay.trees if depth.get((int(tr[1]), int(tr[2]))) == 1)     # trees, not cells (2 per cell)
    print('trees: %d, harvestable right away: %d, unreachable/too deep: %d' % (len(lay.trees), edge, deep))
    if deep:
        ok = False
    # strict cell-level check (one tree = one blocked cell): every mine / shop / camp touches walkable, reachable ground
    creach = lay.reachable(lay.cell_walkable_terrain(), getattr(lay, 'tree_cells', set()), lay.footprint_cells())
    def cell_ok(px, py, r):
        ix, iy = int(px), int(py)
        return any(creach[(iy + dy) * W + ix + dx] for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                   if 0 <= ix + dx < W and 0 <= iy + dy < H)
    bad = [('mine', m[0], m[1]) for m in lay.mines if not cell_ok(m[0], m[1], 4)]
    bad += [('shop', s_[1], s_[2]) for s_ in lay.shops if not cell_ok(s_[1], s_[2], 4)]
    bad += [('camp', c[0], c[1]) for c in lay.camps if not cell_ok(c[0], c[1], 3)]
    bad += [('vault', v[0], v[1]) for v in getattr(lay, 'vaults', []) if not cell_ok(v[0], v[1], 4)]
    gates = getattr(lay, 'gates', []) or []
    bad += [('way gate', g[0], g[1]) for g in gates if not cell_ok(g[0], g[1], 4)]
    print('vaults: %d' % len(getattr(lay, 'vaults', [])))
    # way gates: N, E, S, W lead to the opposite gate, the middle one anywhere (Layout.place_gates)
    if len(gates) != 5:
        print('WAY GATES: %d, need 5' % len(gates))
        ok = False
    else:
        print('way gates N %s E %s S %s W %s middle %s' % tuple('(%.0f, %.0f)' % g for g in gates))
    # as many Fountains of Health as Fountains of Mana (Layout.balance_fountains)
    fm = sum(1 for s_ in lay.shops if s_[0] == 'nmoo')
    fh = sum(1 for s_ in lay.shops if s_[0] == 'nfoh')
    print('fountains: mana %d, health %d' % (fm, fh))
    if fm != fh:
        ok = False
    # every possible start: the gold at the base (main + natural) and the way to the nearest gate must not differ
    rows = []
    halls = [h for (h, _f) in lay.base_fronts()]
    owner = {}                       # a base mine belongs to the nearest town hall spot; naturals are matched one to
    for m in lay.mines:              # one with the bases, nearest pairs first (each base was laid out with one)
        if m[3] in ('main', 'site'):
            k = min(range(len(halls)), key=lambda i: math.hypot(m[0] - halls[i][0], m[1] - halls[i][1]))
            owner.setdefault(k, []).append(m[2])
    pairs = sorted((math.hypot(m[0] - h[0], m[1] - h[1]), k, n) for n, m in enumerate(lay.mines) if m[3] == 'natural'
                   for k, h in enumerate(halls))
    used_h, used_m = set(), set()
    for d, k, n in pairs:
        if k not in used_h and n not in used_m:
            used_h.add(k)
            used_m.add(n)
            owner.setdefault(k, []).append(lay.mines[n][2])
    for k, (hx, hy) in enumerate(halls):
        g = min((math.hypot(gx - hx, gy - hy) for gx, gy in gates), default=0.0)
        rows.append((sum(owner.get(k, [])), g))
    if rows:
        print('starts: %d, gold at the base %.0fk..%.0fk, nearest way gate %.0f..%.0f cells' % (
            len(rows), min(r[0] for r in rows) / 1e3, max(r[0] for r in rows) / 1e3, min(r[1] for r in rows), max(r[1] for r in rows)))
    for b in bad:
        print('CELL-LEVEL UNREACHABLE', b)
    if bad:
        ok = False
    if lay.problems:
        print(chr(10).join(lay.problems))
        ok = False
    print('ALL OK' if ok else 'PROBLEMS FOUND')


if __name__ == '__main__':
    main()
