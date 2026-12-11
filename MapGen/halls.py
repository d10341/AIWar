"""Hero halls: the custom heroes are sold in three themed halls next to every tavern (and in the Test Sandbox).

Each hall holds at most 12 heroes; a hero's button in its hall is its place in the list (4 per row).  New custom
heroes must be added to one of the groups (build_map and testmap assert that every loaded custom hero is in one).
"""
import struct

# (group name, hall name, hero ids, tint)
GROUPS = [
    ('Light & Alliance', 'Hall of Light',
     ['H0KY', 'H0MG', 'H0VW', 'H0YR', 'H0GA', 'H0MA', 'H0WM', 'H0EL', 'H0YS', 'H0TY', 'H0BM', 'H0AL'], (255, 230, 150)),
    ('Death & Shadow', 'Hall of the Dead',
     ['H0LK', 'H0KL', 'H0RB', 'H0MO', 'H0AY', 'H0DN', 'H0ZS', 'H0ZV', 'H0ZU', 'H0NZ', 'H0DW'], (150, 255, 170)),
    ('Void, Demons & Wilds', 'Hall of the Void', ['H0XA', 'H0XV', 'H0DK', 'H0DR', 'H0JX'], (200, 140, 255)),
]
MAP_HALLS = ['n0HL', 'n0H2', 'n0H3']        # the unit ids placed by Layout.add_hero_halls() in the melee maps
NOT_SOLD = {'H0ZU'}                         # Zovaal Unbound: only by breaking his seal (the Test Sandbox sells it)


def groups(loaded, sold_only=False):
    """GROUPS restricted to the loaded heroes; every loaded hero must be in exactly one group"""
    loaded = list(loaded)
    out = [(g, name, [h for h in ids if h in loaded and not (sold_only and h in NOT_SOLD)], tint)
           for (g, name, ids, tint) in GROUPS]
    grouped = [h for g in GROUPS for h in g[2] if h in loaded]
    assert sorted(grouped) == sorted(loaded), ('hero not in a hall group', set(loaded) - set(grouped))
    assert all(len(g[2]) <= 12 for g in out)
    return out


def hall_unit(uid, name, heroes, tint, extra=()):
    r, g, b = tint
    return ('ntav', uid, [('unam', 3, name), ('utip', 3, name), ('useu', 3, ','.join(heroes)),
                          ('ides', 3, 'Hire legendary heroes.'), ('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b),
                          ('usca', 1, 1.1)] + list(extra))


def map_hall_units(loaded):
    """the three halls of a melee map (only the heroes that can be bought)"""
    return [hall_unit(uid, name, ids, tint) for uid, (_, name, ids, tint) in zip(MAP_HALLS, groups(loaded, True)) if ids]


def place(loaded):
    """hero id -> (button x, button y) in its hall"""
    out = {}
    for (_, _, ids, _) in groups(loaded):
        for k, h in enumerate(ids):
            out[h] = (k % 4, k // 4)
    return out


def rebutton_w3u(data, loaded):
    """war3map.w3u with every grouped hero's button moved to its place in its hall"""
    import objects
    pos = place(loaded)
    _, (orig, cust) = objects.parse(data)
    out = []
    for base, new, mods in cust:
        nid = new.decode('latin1')
        if nid in pos:
            mods = [m for m in mods if m[0] not in ('ubpx', 'ubpy')] + [('ubpx', 0, pos[nid][0]), ('ubpy', 0, pos[nid][1])]
        out.append((base, nid, mods))
    ver = struct.unpack_from('<i', data, 0)[0]
    o = [(b, None if n == bytes(4) else n.decode('latin1'), m) for b, n, m in orig]
    return struct.pack('<i', ver) + objects._table(o) + objects._table(out)
