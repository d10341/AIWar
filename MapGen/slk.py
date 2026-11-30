import re, sys
sys.path.insert(0, '.')
import gamedata as g

def parse_slk(data):
    text = data.decode('latin1').replace('\r', '')
    cells = {}
    y = x = 1
    for line in text.split('\n'):
        if not line.startswith('C;'):
            continue
        parts = line.split(';')
        val = None
        for p in parts[1:]:
            if p.startswith('X'): x = int(p[1:])
            elif p.startswith('Y'): y = int(p[1:])
            elif p.startswith('K'):
                v = ';'.join(parts[parts.index(p):])[1:]
                val = v
                break
        if val is None:
            continue
        if val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        cells[(y, x)] = val
    maxy = max(k[0] for k in cells); maxx = max(k[1] for k in cells)
    hdr = [cells.get((1, c), '') for c in range(1, maxx + 1)]
    rows = []
    for r in range(2, maxy + 1):
        rows.append({hdr[c - 1]: cells.get((r, c), '') for c in range(1, maxx + 1)})
    return hdr, rows

def load(name):
    return parse_slk(g.read(name))
