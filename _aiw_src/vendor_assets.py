"""Copy the imported models / textures / icons into _aiw_src\\assets (tracked by git), so any machine can build the maps
with the real art even though ..\\Model and ..\\Skill (the user's own downloads) are gitignored.

usage: python -I vendor_assets.py

Reads ..\\Model\\Emperor of Mankind\\GodEmperor.mdx and the spell maps in ..\\Skill (kx_data.FILES), writes the files
RAW (exactly as in the source, before kx_data.retexture) to assets\\<path in our map>. Run it again only when a
download changes or a new imported file is added to kx_data.FILES / vw_data.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'tools'))
import kx_data
import vw_data
from mpq import MPQ


def write(arc, data):
    path = kx_data.asset_path(arc)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(data)
    print('%-70s %8d bytes' % (os.path.relpath(path, HERE), len(data)))


def main():
    missing = [p for p in (vw_data.MODEL_SRC_GOC, kx_data.DP_MAP, kx_data.DM_MAP) if not os.path.isfile(p)]
    if missing:
        sys.exit('missing source files:\n  ' + '\n  '.join(missing))
    with open(vw_data.MODEL_SRC_GOC, 'rb') as fh:
        d = fh.read()
    assert d[:4] == b'MDLX', vw_data.MODEL_SRC_GOC
    write(vw_data.MODEL_ARC, d)
    maps = {}
    for arc, src, inner, model in kx_data.FILES:
        if src not in maps:
            maps[src] = MPQ(src)
        write(arc, maps[src].read(inner))
    for m in maps.values():
        m.f.close()


if __name__ == '__main__':
    main()
