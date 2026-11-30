"""Mor'Ladim, the undead knight of Duskwood: a hero for the Hall of Legends II (button (1, 2)).

Model: "Mor'Ladim" by Sarsaparilla (Blizzard Entertainment), the user's own download - read as data only.  The
team-colour armour version is used; it only needs textures that ship with the game (~270 KB).  No icon comes with it:
the built-in Revenant icon is used.

Spells - Blizzard abilities with their own numbers (already balanced), renamed; four different bases:
  Q Grave Bolt (Death Coil)  W Dread Howl (Howl of Terror)  E Lord of the Dead (Vampiric Aura)  R Undying (Reincarnation)
"""
import os

MODEL_DIR = os.environ.get('MAPGEN_MORLADIM', r'E:\War3\Model\MorLadim')
B1 = chr(92)
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
HERO = 'H0MO'
HEROES = [(HERO, "Mor'Ladim")]
MODEL = 'war3mapImported\\MorLadim.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, "Mor'Ladim TC.mdx")}
# (id, base, slot, hotkey, name)
SPELLS = [('A0O1', 'AUdc', 0, 'Q', 'Grave Bolt'), ('A0O2', 'ANht', 1, 'W', 'Dread Howl'),
          ('A0O3', 'AUav', 2, 'E', 'Lord of the Dead'), ('A0O4', 'AOre', 3, 'R', 'Undying')]
STATS = [('ustr', 0, 24), ('uagi', 0, 12), ('uint', 0, 16), ('ustp', 2, 2.8), ('uagp', 2, 1.4), ('uinp', 2, 1.7),
         ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 2)]


def load():
    p = OWN_FILES[MODEL]
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        data = fh.read()
    return {MODEL: data} if data[:4] == b'MDLX' else None


def w3a_entries(h8=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    out = []
    for (nid, base, x, key, name) in SPELLS:
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('aher', 1), F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
        levels = 1 if base == 'AOre' else 3
        for lv in range(1, levels + 1):
            ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
        out.append((base, nid, ms))
    return out


def units(h8=None):
    icon = P + 'BTNRevenant.blp'
    return [('Udea', HERO, [
        ('unam', 3, 'Knight of Duskwood'), ('upro', 3, "Mor'Ladim"), ('utip', 3, "Hire |cffffcc00Mor'Ladim|r"),
        ('utub', 3, "Mor'Ladim, the cursed knight who haunts Duskwood. A melee undead warrior who drains life and "
                    "rises again.|n|nSpells: Grave Bolt, Dread Howl, Lord of the Dead and Undying (ultimate)."),
        ('umdl', 3, MODEL[:-4] + '.mdl'), ('usca', 1, 0.55), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'undead'),
        ('ubpx', 0, 1), ('ubpy', 0, 2),
    ] + STATS)]


def files(h8):
    return dict(h8)


def inject(script, h8):
    assert script.count('    call InitBlizzard()\n') == 1
    code = ('function MO_Init takes nothing returns nothing\n    local integer i = 0\n    loop\n        exitwhen i > 11\n'
            "        call SetPlayerTechMaxAllowed(Player(i), '%s', 1)\n        set i = i + 1\n    endloop\nendfunction\n\n" % HERO)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + code + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call MO_Init()\n', 1)
