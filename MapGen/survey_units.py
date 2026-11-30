import sys, collections
sys.path.insert(0, '.')
from slk import load
import gamedata as g

names = {}
for fn in ['Units/NeutralUnitStrings.txt', 'Units/CampaignUnitStrings.txt', 'Units/HumanUnitStrings.txt']:
    d = g.read(fn)
    if not d:
        continue
    cur = None
    for line in d.decode('latin1').replace('\r', '').split('\n'):
        if line.startswith('[') and line.endswith(']'):
            cur = line[1:-1]
        elif cur and line.startswith('Name=') and cur not in names:
            names[cur] = line[5:]

hdr, rows = load('Units/UnitData.slk')
hb, rb = load('Units/UnitBalance.slk')
lvl = {r['unitBalanceID']: r for r in rb}
mode = sys.argv[1]
if mode == 'creeps':
    out = []
    for r in rows:
        b = lvl.get(r['unitID'], {})
        if r['race'] == 'creeps' and b.get('isbldg') == '0':
            lv = b.get('level', '0')
            lv = int(lv) if lv.lstrip('-').isdigit() else 0
            out.append((lv, r['unitID'], names.get(r['unitID'], '?'), b.get('tilesets', ''), r.get('movetp', ''), b.get('HP', ''), b.get('type', '')))
    for o in sorted(out):
        print(o)
elif mode == 'bldg':
    for r in rows:
        b = lvl.get(r['unitID'], {})
        if r['race'] == 'creeps' and b.get('isbldg') == '1':
            print(r['unitID'], names.get(r['unitID'], '?'), b.get('tilesets', ''), b.get('goldcost', ''))
elif mode == 'hdr':
    print(hdr)
    print(hb)
