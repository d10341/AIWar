import sys, collections
sys.path.insert(0, '.')
from slk import load
import gamedata as g

BS = chr(92)
ws = {}
for line in g.read('UI/WorldEditStrings.txt').decode('latin1').replace('\r', '').split('\n'):
    if '=' in line and not line.startswith('//'):
        k, v = line.split('=', 1)
        ws[k] = v


def nm(r, key='Name'):
    v = r[key]
    return ws.get(v, v)


what = sys.argv[1]
tilesets = sys.argv[2] if len(sys.argv) > 2 else 'L'
if what == 'doodads':
    hdr, rows = load('Doodads/Doodads.slk')
    for r in rows:
        if any(t in r['tilesets'] for t in tilesets) or r['tilesets'] == '*':
            print(r['doodID'], r['category'], '|', nm(r), '|var', r['numVar'], '|sel', r['selSize'], '|path', r['pathTex'].split(BS)[-1], '|sc', r['minScale'], r['maxScale'], '|walk', r['walkable'], 'water', r['onWater'], 'cliff', r['onCliffs'], '|', r['tilesets'])
elif what == 'dest':
    hdr, rows = load('Units/DestructableData.slk')
    for r in rows:
        if any(t in r['tilesets'] for t in tilesets) or r['tilesets'] == '*':
            print(r['DestructableID'], r['category'], '|', nm(r), r['EditorSuffix'], '|var', r['numVar'], '|HP', r['HP'], '|path', r['pathTex'].split(BS)[-1], '|sc', r['minScale'], r['maxScale'], '|', r['tilesets'])
