"""Mor'Ladim, the undead knight of Duskwood: a hero for the Hall of Legends II (button (1, 2)).

Model: "Mor'Ladim" by Sarsaparilla (Blizzard Entertainment), the user's own download - read as data only.  The
team-colour armour version is used; it only needs textures that ship with the game (~270 KB).  No icon comes with it:
the built-in Revenant icon is used.

Since 2026-12-09 (hero upgrade batch 5) his kit, innates and level-10 trial (the Night Watch) live in morladim.py; this
module only carries the model, the hero record and the wiring.
"""
import os

import morladim

MODEL_DIR = os.environ.get('MAPGEN_MORLADIM', r'E:\War3\Model\MorLadim')
B1 = chr(92)
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
HERO = morladim.HERO
HEROES = [(HERO, "Mor'Ladim")]
MODEL = 'war3mapImported\\MorLadim.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, "Mor'Ladim TC.mdx")}


def load():
    p = OWN_FILES[MODEL]
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        data = fh.read()
    return {MODEL: data} if data[:4] == b'MDLX' else None


def w3a_entries(h8=None):
    return morladim.w3a_entries()


def units(h8=None):
    return [('Udea', HERO, morladim.hero_mods(MODEL[:-4] + '.mdl', P + 'BTNRevenant.blp'))] + morladim.units()


def files(h8):
    return dict(h8)


def inject(script, h8):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + morladim.GLOBALS + 'endglobals\n', 1)
    seqs = morladim.seq_names(h8[MODEL]) if h8 else []
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + morladim.jass(morladim.anims(seqs)) + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call ML_Init()\n', 1)
