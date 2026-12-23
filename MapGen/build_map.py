"""Build a map:  python build_map.py [variant] [output.w3x] [--clean] [--allow-missing]
(default output: the AIWar repo root, with the AIWar AI installed; --clean skips that step)"""
import os
import subprocess
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mpq import write_w3x, MPQ
from wc3map import w3i_bytes
import variants
from script_gen import build_script
from minimap import make_blp1, make_mmp, build_wpm
from jasscheck import check, load_env
from preview import render
from objects import w3t_bytes, w3u_bytes, dimensius_files, imp_bytes
from abilities import w3a_bytes
import lichking
import kyrestia
import ddheroes
import heroes3
import deathrose
import varian
import heroes4
import heroes5
import heroes6
import heroes7
import divine
import heroes8
import heroes9
import heroes10
import heroes11
import heroes12
import avatars
import sizes
import zovaal
import guardians
import halls
import objects
import slim
import squeeze
import modelcheck

HERE = os.path.dirname(os.path.abspath(__file__))
AIWAR = os.path.dirname(HERE)     # the AIWar repo: MapGen\ builds the map, _aiw_src\ adds the AIWar AI on top
AIW_BUILD = os.path.join(AIWAR, '_aiw_src', 'build_one.py')     # AI Commander layer + AIWar on top
# custom map (no melee flag) + fixed player settings (0x20) + custom forces (0x40): lobby shows 2 teams
FLAGS = 0xDC70
TREE_LUMBER = 100.0   # hit points = lumber of every tree (stock 50); with the twin trees 4x the lumber of 2026-11



def main():
    args = sys.argv[1:]
    clean_only = '--clean' in args          # --clean: write the map without the AIWar AI (no _aiw_src step)
    args = [a for a in args if a != '--clean']
    allow_missing = '--allow-missing' in args     # build even when hero downloads are missing (they are left out)
    args = [a for a in args if a != '--allow-missing']
    variant = args.pop(0) if args and not args[0].lower().endswith('.w3x') else 'river'
    t0 = time.time()
    lay = variants.make(variant)
    lk = lichking.load()          # custom tavern hero (None if the downloads are missing)
    lk_freeze = lichking.prepare_terrain(lay.t) if lk else False
    ky = kyrestia.load()          # second custom tavern hero
    dd = ddheroes.load()          # Magni + Xal'atath
    h3 = heroes3.load()           # Drakuru, Blademistress, Zarah'Shar
    dr = deathrose.load()         # Deathrose (two stances)
    vr = varian.load()            # King Varian Wrynn
    h4 = heroes4.load()           # Elune, Ragnok, Ysera
    h5 = heroes5.load()           # Prince Keleseth (Hall of Legends II)
    h6 = heroes6.load()           # Xavius, Yrel, Denathrius, Zovaal, Jan-xi (Hall of Legends II)
    h7 = heroes7.load()           # Anya, Gathios, Malande (Hall of Legends II)
    h8 = heroes8.load()           # Mor'Ladim (Hall of Legends II)
    h9 = None                     # Nexus-King Salhadaar (heroes9.py) - removed by the user (2026-11-22)
    h10 = heroes10.load()         # Tyrande Ascended (Hall of Legends II)
    h11 = heroes11.load()         # Winter Mage (Hall of Legends II)
    h12 = heroes12.load()         # Alexstrasza, the soul summoner (Hall of Light)
    zv = zovaal.load() if h6 else None   # Zovaal's original-design model (unbound form); needs the sealed Zovaal
    av = avatars.load()           # Migdol Golem / Ragnaros models for the transformation relics
    gv = guardians.load()         # the Guardians event: four guardians and the Progenitor (guardians.py)
    modelcheck.require([('lichking', lk), ('kyrestia', ky), ('ddheroes', dd), ('heroes3', h3), ('deathrose', dr), ('varian', vr),
                        ('heroes4', h4), ('heroes5', h5), ('heroes6', h6), ('heroes7', h7), ('heroes8', h8), ('heroes10', h10),
                        ('heroes11', h11), ('heroes12', h12), ('zovaal', zv), ('guardians', gv)], allow_missing)
    cfg = lay.cfg
    FINAL = args[0] if args else os.path.join(AIWAR, cfg['file'])
    # the generator's own map goes to _build\clean\ first; _aiw_src then writes the finished map to FINAL
    OUT = FINAL if clean_only else os.path.join(AIWAR, '_build', 'clean', os.path.basename(FINAL))
    MARGIN = lay.MARGIN
    W, H = lay.t.W, lay.t.H
    if lay.problems:
        raise SystemExit('placement problems: ' + ' | '.join(lay.problems))
    print('layout %.1fs: trees=%d decor=%d mines=%d camps=%d shops=%d' % (time.time() - t0, len(lay.trees), len(lay.decor), len(lay.mines), len(lay.camps), len(lay.shops)))
    if not clean_only:
        # the AI Commander's navigation table for this layout (cm_layer reads it when it adds its layer)
        import nav
        navfile = os.path.join(AIWAR, '_aiw_src', 'cm_layer', 'nav', os.path.basename(FINAL)[:-4] + '.txt')
        print('AI navigation table: %d open nodes -> %s' % (nav.write(lay, navfile), navfile))
    script = build_script(lay)
    if lk:
        script = lichking.inject(script, lk, lay.t.ground)
    if ky:
        script = kyrestia.inject(script, ky)
    if dd:
        script = ddheroes.inject(script, dd)
    if h3:
        script = heroes3.inject(script, h3)
    if dr:
        script = deathrose.inject(script, dr)
    if vr:
        script = varian.inject(script, vr)
    if h4:
        script = heroes4.inject(script, h4)
    if h5:
        script = heroes5.inject(script, h5)
    if h6:
        script = heroes6.inject(script, h6)
    if h7:
        script = heroes7.inject(script, h7)
    if h8:
        script = heroes8.inject(script, h8)
    if h9:
        script = heroes9.inject(script, h9)
    if h10:
        script = heroes10.inject(script, h10)
    if h11:
        script = heroes11.inject(script, h11)
    if h12:
        script = heroes12.inject(script, h12)
    if h6:
        script = zovaal.inject(script, zv)
    if gv:
        script = guardians.inject(script, gv)   # GV_: the Guardians event
    import statbonus
    script = statbonus.inject(script)        # SS_Bonus: custom spells grow with the main attribute
    errs = check(script, 'war3map.j', load_env())
    if errs:
        print('\n'.join(errs[:40]))
        raise SystemExit('JASS check failed')
    print('JASS check ok (%d lines)' % script.count('\n'))

    players = []
    for i in range(12):
        wx, wy = lay.starts[i]
        players.append(dict(id=i, type=1, race=0, fixed=2, name='Player %d' % (i + 1), x=wx, y=wy))
    forces = [(0x0B, sum(1 << i for i in range(0, 6)), cfg['forces'][0]),
              (0x0B, sum(1 << i for i in range(6, 12)), cfg['forces'][1])]
    w3i = w3i_bytes(cfg['title'], 'MapGen', cfg['desc_lobby'], '6v6 (12 players)', lay.t, None, (MARGIN,) * 4, forces, players, cfg['light'], FLAGS)

    import tempfile
    prev_png = os.path.join(tempfile.gettempdir(), 'mapgen_preview_%s.png' % variant)
    render(lay, prev_png, S=2, show_trees=True)
    from PIL import Image
    img = Image.open(prev_png)

    model = dimensius_files()
    # custom heroes are sold by the Hall of Legends next to every tavern; taverns keep the 8 standard heroes
    legends = [h for h, on in ((lichking.HERO, lk), (kyrestia.HERO, ky), (ddheroes.MAGNI, dd),
                               (heroes3.DRAKURU, h3), (heroes3.BLADE, h3), (deathrose.HERO, dr), (varian.HERO, vr),
                               (heroes4.ELUNE, h4), (heroes4.RAGNOK, h4), (heroes4.YSERA, h4)) if on]
    print('Lich King ground freeze %s' % ('on' if lk_freeze else 'off'))
    legends2 = ([heroes5.HERO] if h5 else []) + ([h for h, _ in heroes6.HEROES] if h6 else []) + ([h for h, _ in heroes7.HEROES] if h7 else []) + ([heroes8.HERO] if h8 else []) + ([heroes9.HERO] if h9 else []) + ([heroes10.HERO] if h10 else []) + ([heroes11.HERO] if h11 else []) + ([h for h, _ in heroes12.HEROES] if h12 else [])
    print('Avatar models: golem %s, ragnaros %s' % ('imported' if av['golem'] else 'missing', 'imported' if av['ragnaros'] else 'missing'))
    # every custom hero (incl. Zovaal Unbound, which is not sold) belongs to one themed hall (halls.py)
    loaded = legends + legends2 + ([zovaal.UNBOUND] if h6 else [])
    print('Hero halls: %d / %d / %d placed; ' % (getattr(lay, 'halls', 0), getattr(lay, 'halls2', 0), getattr(lay, 'halls3', 0))
          + ', '.join('%s %d' % (name, len(ids)) for (_, name, ids, _) in halls.groups(loaded, True)))
    # tavern extras (none at the moment: the halls sell the custom heroes)
    tavern = list(heroes5.TAVERN) if h5 else []
    originals = list(cfg.get('originals') or []) + ([lichking.tavern_original(tavern)] if tavern else [])
    print('Dimensius model:', 'imported (%d files)' % len(model) if model else 'folder missing - default model')
    files = {
        'war3map.w3e': lay.t.to_w3e(),
        'war3map.w3i': w3i,
        'war3map.doo': lay.doodads().to_bytes(),
        'war3map.wpm': build_wpm(lay.t),
        'war3map.j': script.encode('latin1'),
        'war3mapMap.blp': make_blp1(img),
        'war3map.mmp': make_mmp(lay),
        'war3map.shd': bytes(W * 4 * H * 4),
        'war3map.w3r': struct.pack('<ii', 5, 0),
        'war3map.w3c': struct.pack('<ii', 0, 0),
        'war3map.w3t': w3t_bytes(bool(model)),
        'war3map.w3u': w3u_bytes(originals, bool(model), (lichking.units(lk) if lk else []) + (kyrestia.units(ky) if ky else []) + (ddheroes.units(dd) if dd else [])
                                 + (heroes3.units(h3) if h3 else []) + (deathrose.units(dr) if dr else []) + (varian.units(vr) if vr else []) + (heroes4.units(h4) if h4 else []) + (heroes5.units(h5) if h5 else []) + (heroes6.units(h6) if h6 else []) + (heroes7.units(h7) if h7 else []) + (heroes8.units(h8) if h8 else []) + (heroes9.units(h9) if h9 else []) + (heroes10.units(h10) if h10 else []) + (heroes11.units(h11) if h11 else []) + (heroes12.units(h12) if h12 else []) + (zovaal.units(zv) if h6 else []) + (guardians.units(gv) if gv else []) + avatars.units(av)
                                 + halls.map_hall_units(loaded)),
        'war3map.w3a': w3a_bytes(extra=(lichking.w3a_entries(lk) if lk else []) + (kyrestia.w3a_entries(ky) if ky else []) + (ddheroes.w3a_entries(dd) if dd else [])
                                  + (heroes3.w3a_entries(h3) if h3 else []) + (deathrose.w3a_entries(dr) if dr else []) + (varian.w3a_entries(vr) if vr else []) + (heroes4.w3a_entries(h4) if h4 else []) + (heroes5.w3a_entries(h5) if h5 else []) + (heroes6.w3a_entries(h6) if h6 else []) + (heroes7.w3a_entries(h7) if h7 else []) + (heroes8.w3a_entries(h8) if h8 else []) + (heroes9.w3a_entries(h9) if h9 else []) + (heroes10.w3a_entries(h10) if h10 else []) + (heroes11.w3a_entries(h11) if h11 else []) + (heroes12.w3a_entries(h12) if h12 else []) + (zovaal.w3a_entries(zv) if h6 else []) + guardians.w3a_entries() + avatars.w3a_entries(av)),
    }
    imports = dict(model)
    buffs = (lichking.w3h_entries(lk) if lk else []) + (ddheroes.w3h_entries(dd) if dd else []) + (heroes5.w3h_entries(h5) if h5 else []) + (heroes7.w3h_entries(h7) if h7 else []) + divine.w3h_entries()
    if buffs:
        files['war3map.w3h'] = struct.pack('<i', 2) + objects._table([]) + objects._table(buffs)
    if lk:
        modelcheck.merge(imports, lichking.files(lk), 'lichking.files(lk)')
    if ky:
        modelcheck.merge(imports, kyrestia.files(ky), 'kyrestia.files(ky)')
    if dd:
        modelcheck.merge(imports, ddheroes.files(dd), 'ddheroes.files(dd)')
    if h3:
        modelcheck.merge(imports, heroes3.files(h3), 'heroes3.files(h3)')
    if dr:
        modelcheck.merge(imports, deathrose.files(dr), 'deathrose.files(dr)')
    if vr:
        modelcheck.merge(imports, varian.files(vr), 'varian.files(vr)')
    if h4:
        modelcheck.merge(imports, heroes4.files(h4), 'heroes4.files(h4)')
    if h5:
        modelcheck.merge(imports, heroes5.files(h5), 'heroes5.files(h5)')
    if h6:
        modelcheck.merge(imports, heroes6.files(h6), 'heroes6.files(h6)')
    if h7:
        modelcheck.merge(imports, heroes7.files(h7), 'heroes7.files(h7)')
    if h8:
        modelcheck.merge(imports, heroes8.files(h8), 'heroes8.files(h8)')
    if h9:
        modelcheck.merge(imports, heroes9.files(h9), 'heroes9.files(h9)')
    if h10:
        modelcheck.merge(imports, heroes10.files(h10), 'heroes10.files(h10)')
    if h11:
        modelcheck.merge(imports, heroes11.files(h11), 'heroes11.files(h11)')
    if h12:
        modelcheck.merge(imports, heroes12.files(h12), 'heroes12.files(h12)')
    if h6:
        modelcheck.merge(imports, zovaal.files(zv), 'zovaal.files(zv)')
    modelcheck.merge(imports, avatars.files(av), 'avatars.files(av)')
    if gv:
        modelcheck.merge(imports, guardians.files(gv), 'guardians.files(gv)')
    modelcheck.stop_on_problems(imports)      # broken / missing models and textures stop the build (modelcheck.py)
    imports = slim.slim_imports(imports, files['war3map.w3u'])     # smaller textures / models (slim.py)
    # 2026-12-03, user: 'still too little lumber - double the lumber on the whole map, never mind the scenery':
    # a tree's hit points are its lumber (stock 50), so every tree type on the map gets TREE_LUMBER hit points
    files['war3map.w3b'] = struct.pack('<i', 2) + objects._table(
        [(tid, None, [('bhps', 2, TREE_LUMBER)]) for tid in sorted(set(tr[0] for tr in lay.trees))]) + objects._table([])
    # every custom hero scaled to the head height of the Blizzard heroes of its body type (sizes.py)
    files['war3map.w3u'] = sizes.rescale_w3u(files['war3map.w3u'], imports, log=lambda *a: None)
    files['war3map.w3u'] = halls.rebutton_w3u(files['war3map.w3u'], loaded)      # buttons by place in the hall
    if imports:
        # the same art in fewer bytes; needs the final unit sizes, and a TGA changes its name (squeeze.py)
        imports = squeeze.files(imports, squeeze.scales(files['war3map.w3u']))
        files['war3map.imp'] = imp_bytes(list(imports))
        files.update(imports)
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    n = write_w3x(OUT, files, cfg['title'], 12, FLAGS)
    print('wrote %s  (%.2f MB, %.1fs)' % (os.path.abspath(OUT), n / 1048576.0, time.time() - t0))
    # read back & verify
    q = MPQ(OUT)
    for name, data in files.items():
        back = q.read(name)
        assert back == data, 'round-trip mismatch for ' + name
    print('round-trip ok for', len(files), 'files')
    if not clean_only:
        # AI Commander layer + AIWar AI + Count of Death (_aiw_src/build_one.py); exits 1 if the script check fails
        r = subprocess.run([sys.executable, '-I', AIW_BUILD, os.path.abspath(OUT), os.path.abspath(FINAL)])
        if r.returncode:
            raise SystemExit('AIWar install failed for ' + FINAL)
        print('wrote %s  (with AIWar, %.1fs)' % (os.path.abspath(FINAL), time.time() - t0))
        if not args:
            sync_backups(OUT, os.path.join(AIWAR, '_build', 'base', os.path.basename(FINAL)))


def sync_backups(clean, base):
    """MapGen (this machine, with the models) is the origin of the maps; machines without it rebuild from
    backup_before_aiw with _aiw_src\\install_all.py. Keep both backups in step with every MapGen build, or those
    machines silently drop whatever changed in MapGen since (that happened on 2026-12-01/02)."""
    import shutil
    name = os.path.basename(clean)
    for src, folder in ((clean, 'backup_original'), (base, 'backup_before_aiw')):
        shutil.copyfile(src, os.path.join(AIWAR, folder, name))
    print('backups refreshed: backup_original and backup_before_aiw \\ %s' % name)


if __name__ == '__main__':
    main()
