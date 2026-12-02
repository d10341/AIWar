"""The maps this generator can build: river (Great River), frost (Frostfall), jungle (Jungle Ruins), desert (Sandstorm Mesa)."""


def make(name):
    import re
    lay = _make(name)
    # some lobby / script texts give a fixed mine count from before Layout.rebalance_mines: give the real one
    lay.cfg = {k: (re.sub(r'\b\d+ gold mines', '%d gold mines' % len(lay.mines), v) if isinstance(v, str) else v)
               for k, v in lay.cfg.items()}
    # three themed hero halls next to every tavern (halls.py): Light, the Dead, the Void
    lay.halls = lay.add_hero_halls()                # Hall of Light
    lay.halls2 = lay.add_hero_halls(sid='n0H2')     # Hall of the Dead
    lay.halls3 = lay.add_hero_halls(sid='n0H3')     # Hall of the Void
    # last: every tree gets a twin in its own cell (twice the lumber, same forest shape)
    lay.double_trees()
    return lay


def _make(name):
    name = name.lower()
    if name in ('river', 'greatriver', 'gr'):
        import layout
        from script_gen import DEFAULT_CFG
        lay = layout.Layout()
        lay.MARGIN, lay.MAX_DEPTH = layout.MARGIN, layout.MAX_DEPTH
        cfg = dict(DEFAULT_CFG)
        cfg.update(
            file='(12)GreatRiver_6v6_AI.w3x',
            light='L',
            desc_lobby=('6 vs 6 on a huge 256x256 map: two kingdoms on opposite banks of the Great River, five river crossings. '
                        '39 gold mines, guarded hills, harvestable forests, creep camps with item drops, 12 legendary items, shops, taverns. '
                        'Up to 12 players; the host picks an AI difficulty tier (8 levels) at game start on top of the lobby Easy / Normal / Insane setting.'),
        )
        lay.cfg = cfg
        return lay
    if name in ('frost', 'frostfall', 'ff'):
        import frost_layout
        return frost_layout.FrostLayout()
    if name in ('jungle', 'desert'):
        import sites_layout
        return sites_layout.SitesLayout(name)
    if name in ('sky', 'skyislands'):
        import sky_layout
        return sky_layout.SkyLayout()
    if name in ('crown', 'frozencrown', 'icecrown'):
        import crown_layout
        return crown_layout.CrownLayout()
    if name in ('autumn', 'harvest', 'rings'):
        import autumn_layout
        return autumn_layout.AutumnLayout()
    if name in ('maze', 'moonwood', 'ashenvale'):
        import maze_layout
        return maze_layout.MazeLayout()
    if name in ('quad', 'realms', 'fourrealms'):
        import quad_layout
        return quad_layout.QuadLayout()
    if name in ('city', 'legions', 'ironlegions'):
        import city_layout
        return city_layout.CityLayout()
    if name in ('wild1', 'wilddesert', 'oasis'):
        import wild_layout
        return wild_layout.WildDesert()
    if name in ('wild2', 'wildmaze', 'wilds'):
        import wild_layout
        return wild_layout.WildMaze()
    raise SystemExit('unknown map variant %r (use river, frost, jungle, desert, sky, crown, autumn, maze, quad, city, wild1 or wild2)' % name)
