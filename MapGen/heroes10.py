"""Tyrande Ascended (the Night Warrior): a hero for the Hall of Legends II (button (2, 2), where Salhadaar was).

Model: "Tyrande Ascended Classic" by FerSZ, the user's own download - read as data only.  MDX 800 that only uses
textures shipped with the game (~270 KB).  No icon comes with it: the built-in Priestess of the Moon icon is used.

Spells - Blizzard abilities with their own numbers (already balanced), renamed; four different bases:
  Q Lunar Arrows (Searing Arrows)  W Moonlit Step (Blink)  E Light of Elune (Trueshot Aura)  R Night Warrior (Avatar)
"""
import os

MODEL_DIR = os.environ.get('MAPGEN_TYRANDE', r'E:\War3\Model\Tyrande Ascended Classic')
B1 = chr(92)
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
HERO = 'H0TY'
HEROES = [(HERO, 'Tyrande')]
MODEL = 'war3mapImported\\TyrandeAscended.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, 'TyrandeAscendedByFerSZ3.mdx')}
# (id, base, slot, hotkey, name, levels)
SPELLS = [('A1T1', 'AHfa', 0, 'Q', 'Lunar Arrows', 3), ('A1T2', 'AEbl', 1, 'W', 'Moonlit Step', 3),
          ('A1T3', 'AEar', 2, 'E', 'Light of Elune', 3), ('A1T4', 'AHav', 3, 'R', 'Night Warrior', 1)]
STATS = [('ustr', 0, 18), ('uagi', 0, 21), ('uint', 0, 17), ('ustp', 2, 1.9), ('uagp', 2, 2.4), ('uinp', 2, 1.9),
         ('upra', 3, 'AGI'), ('ua1b', 0, 0), ('udef', 0, 1)]


def load():
    p = OWN_FILES[MODEL]
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        data = fh.read()
    return {MODEL: data} if data[:4] == b'MDLX' and data[8:12] == b'\x04\x00\x00\x00' else None


def w3a_entries(h10=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    out = []
    for (nid, base, x, key, name, levels) in SPELLS:
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('aher', 1), F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
        for lv in range(1, levels + 1):
            ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
        out.append((base, nid, ms))
    return out


def units(h10=None):
    icon = P + 'BTNPriestessOfTheMoon.blp'
    return [('Emoo', HERO, [
        ('unam', 3, 'Night Warrior'), ('upro', 3, 'Tyrande Whisperwind'), ('utip', 3, 'Hire |cffffcc00Tyrande|r'),
        ('utub', 3, 'Tyrande Whisperwind, High Priestess of Elune, ascended as the Night Warrior. A ranged hero with '
                    'burning lunar arrows who becomes a vengeful avatar of the night.|n|nSpells: Lunar Arrows, Moonlit '
                    'Step, Light of Elune and Night Warrior (ultimate).'),
        ('umdl', 3, MODEL[:-4] + '.mdl'), ('usca', 1, 1.4), ('uico', 3, icon), ('ussi', 3, icon),
        ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'nightelf'),
        ('ubpx', 0, 2), ('ubpy', 0, 2),
    ] + STATS)]


def files(h10):
    return dict(h10)


def inject(script, h10):
    assert script.count('    call InitBlizzard()\n') == 1
    code = ('function TY_Init takes nothing returns nothing\n    local integer i = 0\n    loop\n        exitwhen i > 11\n'
            "        call SetPlayerTechMaxAllowed(Player(i), '%s', 1)\n        set i = i + 1\n    endloop\nendfunction\n\n" % HERO)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + code + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call TY_Init()\n', 1)
