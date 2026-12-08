"""Tyrande Whisperwind: a hero for the Hall of Legends II (button (2, 2), where Salhadaar was).

Model: "Tyrande Ascended Classic" by FerSZ, the user's own download - read as data only.  MDX 800 that only uses
textures shipped with the game (~270 KB).  No icon comes with it: the built-in Priestess of the Moon icon is used.

Kit reworked 2026-12-08 in tyrande.py (solo hero: innate Elune's Chosen, Lunar Flare, Shadowstalk, Light of Elune,
Starfall, the trial of Queen Azshara at level 10).  This module keeps the model and wires tyrande.py in.  The trial
uses heroes7's dummy (h0I0) and Azshara's models (azshara.py, imported by heroes7).
"""
import os
import tyrande

MODEL_DIR = os.environ.get('MAPGEN_TYRANDE', r'E:\War3\Model\Tyrande Ascended Classic')
B1 = chr(92)
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
HERO = tyrande.HERO
HEROES = [(HERO, 'Tyrande')]
MODEL = 'war3mapImported\\TyrandeAscended.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, 'TyrandeAscendedByFerSZ3.mdx')}


def load():
    p = OWN_FILES[MODEL]
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        data = fh.read()
    return {MODEL: data} if data[:4] == b'MDLX' and data[8:12] == b'\x04\x00\x00\x00' else None


def w3a_entries(h10=None):
    return tyrande.w3a_entries()


def units(h10=None):
    icon = P + 'BTNPriestessOfTheMoon.blp'
    return [('Emoo', HERO, tyrande.hero_mods(MODEL[:-4] + '.mdl', icon))] + tyrande.units()


def files(h10):
    return dict(h10)


def inject(script, h10):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    assert 'function AZ_Init takes' in script, 'Tyrande needs heroes7 (dummy h0I0, Azshara models) injected first'
    script = script.replace('\nendglobals\n', '\n' + tyrande.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + tyrande.jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call TY_Init()\n', 1)
