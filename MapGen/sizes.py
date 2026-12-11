"""Consistent hero sizes: every custom hero is scaled so that its head sits at the height of the Blizzard heroes of the
same body type.

The height is read from the model's "Head Ref" attachment point (where Warcraft III puts overhead effects) in the
bind pose - unlike the top of the geometry it is not thrown off by raised weapons, wings or hair.  Head heights of
the Blizzard heroes (x their own unit scale), measured from the game files:
  Mountain King 66 | Paladin 104, Jaina 99, Dark Ranger 98, Blood Mage 114, Arthas 119, Sylvanas 108, Warden 111
  Lich 125, Demon Hunter 139 | Death Knight (rider) 108, Far Seer 161 | Blademaster 139, Shadow Hunter 171,
  Tauren 111 (hunched), Pit Lord 159, Keeper 166
To change a hero's size: move it to another class in HERO_CLASS, or change the class target.  The relic / divine
avatars (Dimensius, Migdol Golem, Ragnaros) are giants on purpose and are not listed.
"""
import struct

# class -> target head height (game units) and the Blizzard heroes it is matched against (the Test Sandbox line-up)
CLASSES = {
    'dwarf':   (75,  ['Hmkg']),
    'human':   (110, ['Hpal', 'Hjai', 'Nbrn', 'Hblm']),
    'tall':    (125, ['Ewar', 'Ulic', 'Edem']),
    'mounted': (110, ['Udea', 'Ofar']),
    'large':   (150, ['Obla', 'Oshd', 'Otch']),
    'huge':    (170, ['Nplh']),
}
CLASS_ORDER = ['dwarf', 'human', 'tall', 'mounted', 'large', 'huge']
CLASS_NAMES = {'dwarf': 'Dwarves', 'human': 'Humans and elves', 'tall': 'Tall (night elf, draenei, demigod)',
               'mounted': 'Mounted', 'large': 'Large (orc, troll, titan)', 'huge': 'Huge (demon lord)'}
HERO_CLASS = {
    'H0MG': 'dwarf',                                                         # Magni
    'H0XB': 'human', 'H0XA': 'human', 'H0XC': 'human', 'H0VW': 'human', 'H0KL': 'human', 'H0AY': 'human',     # Xal'atath, Varian, Keleseth, Anya
    'H0GA': 'human', 'H0TY': 'human', 'H0WM': 'human',                     # Gathios, Tyrande, Winter Mage
    'H0BM': 'human',                                                         # Anayel Lunarblade
    'H0AL': 'tall', 'H0DW': 'tall',                                          # Alexstrasza, Deathwing
    'H0LK': 'tall', 'H0KY': 'tall', 'H0ZS': 'tall', 'H0DR': 'tall',         # Lich King, Kyrestia, Zarah'Shar, Deathrose
    'H0DS': 'tall', 'H0EL': 'tall', 'H0YS': 'tall', 'H0XV': 'tall',         # Deathrose (Bloom), Elune, Ysera, Xavius
    'H0YR': 'tall', 'H0DN': 'tall', 'H0MO': 'tall',                         # Yrel, Denathrius, Mor'Ladim
    'H0MH': 'dwarf', 'H0DL': 'large',                                       # Magni the Diamond King, Overlord Drakuru
    'H0LJ': 'large', 'H0EM': 'tall',                                       # the Lich King (grows on the Throne), Elune Mother Moon
    'H0NZ': 'large', 'H0NY': 'large',                                       # General Nazgrim (both forms)
    'H0ZT': 'large',                                                        # Zarah'Shar the Undying (H0ZS stays tall)
    'H0MA': 'tall', 'H0MB': 'tall',                                         # Queen Azshara (both forms)
    'H0RB': 'mounted',                                                       # Ragnok (on a wolf)
    'H0DK': 'large', 'H0JX': 'large',                                        # Drakuru, Jan-xi
    'H0ZV': 'large',                                                         # Zovaal (sealed)
    'H0ZU': 'huge',                                                          # Zovaal Unbound
}


def head_z(mdx):
    """bind-pose height of the Head Ref attachment (Overhead Ref x 0.85 when there is none), or None"""
    if not mdx or mdx[:4] != b'MDLX':
        return None
    atch, piv = [], None
    pos = 4
    while pos + 8 <= len(mdx):
        tag = mdx[pos:pos + 4]
        size = struct.unpack_from('<I', mdx, pos + 4)[0]
        body = pos + 8
        if tag == b'ATCH':
            p = body
            while p < body + size:
                inc = struct.unpack_from('<I', mdx, p)[0]
                name = mdx[p + 8:p + 88].split(bytes(1))[0].decode('latin1').lower()
                atch.append((name, struct.unpack_from('<i', mdx, p + 88)[0]))
                p += inc
        elif tag == b'PIVT':
            piv = [struct.unpack_from('<3f', mdx, body + 12 * i)[2] for i in range(size // 12)]
        pos += 8 + size
    for want, k in (('head', 1.0), ('overhead', 0.85)):
        for name, oid in atch:
            if piv and name.startswith(want) and 0 <= oid < len(piv) and piv[oid] > 1.0:
                return piv[oid] * k
    return geometry_top(mdx) * 0.85 if geometry_top(mdx) > 1.0 else None      # no head point: 85% of the top


def geometry_top(mdx):
    top = 0.0
    pos = 4
    while pos + 8 <= len(mdx):
        size = struct.unpack_from('<I', mdx, pos + 4)[0]
        if mdx[pos:pos + 4] == b'GEOS':
            p = pos + 8
            while p < pos + 8 + size:
                gs = struct.unpack_from('<I', mdx, p)[0]
                n = struct.unpack_from('<I', mdx, p + 8)[0]
                for i in range(n):
                    top = max(top, struct.unpack_from('<f', mdx, p + 20 + 12 * i)[0])
                p += gs
        pos += 8 + size
    return top


def rescale_w3u(data, imports, log=print):
    """returns war3map.w3u bytes with 'usca' of every hero in HERO_CLASS set from its model's head height"""
    import objects
    _, (orig, cust) = objects.parse(data)
    out = []
    for base, new, mods in cust:
        nid = new.decode('latin1')
        cls = HERO_CLASS.get(nid)
        if cls:
            d = {f: v for f, t, v in mods}
            mdl = d.get('umdl') or ''
            z = head_z(imports.get(mdl[:-4] + '.mdx') if mdl.lower().endswith('.mdl') else imports.get(mdl))
            if z:
                old = float(d.get('usca', 1.0))
                scale = round(CLASSES[cls][0] / z, 2)
                mods = [m for m in mods if m[0] != 'usca'] + [('usca', 1, scale)]
                log('  size %s %-7s head %4.0f -> %4.0f  scale %.2f -> %.2f' % (nid, cls, z * old, z * scale, old, scale))
            else:
                log('  size %s: no head point found in %s - scale kept' % (nid, mdl or 'the base model'))
        out.append((base, nid, mods))
    ver = struct.unpack_from('<i', data, 0)[0]
    o = [(b, None if n == bytes(4) else n.decode('latin1'), m) for b, n, m in orig]
    return struct.pack('<i', ver) + objects._table(o) + objects._table(out)
