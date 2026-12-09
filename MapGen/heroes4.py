"""Elune, Ragnok Bloodreaver and Ysera: three more heroes for the Hall of Legends (full-detail models).

Models (the user's own downloads, read as data only):
  Elune The Night Goddess ("Fixed Elune", "Fixed Shadow Elune")   Missing Shadowsong, YourArthas, Zorrot (and 二三、长沙奋斗)
  Ragnok Bloodreaver (mounted) + portrait  BaiyuGalan & Commedia; icon by BaiyuGalan & Elf Knight-
  Ysera The Dreamer + portrait              Zorrot & Missing Shadowsong (co-authors 长沙奋斗, 晓月真)
These are large: the user chose the full versions and single-player play (the maps exceed the 8 MB LAN limit of 1.24).

Elune was reworked 2026-12-09 as the night elf racial hero (Phases of the Moon, Elune's Grace, Lunar Strike, Tears of
Elune, Moonlight Ward, Eternal Night, the trial of Mount Hyjal): her kit, trial, loot and the Mother Moon form live in
elune.py.  Ragnok and Ysera were reworked 2026-12-08 (solo heroes with a trial at level 10): their spells, innates,
trials and trophies live in ragnok.py and ysera.py; this module keeps their models and Hall buttons and wires those
in.  Taste of Death (Forbidden Spell Pack 2.5) and its blood rampage (A0G5/A0G6) are gone with Ragnok's old kit.
"""
import os
import elune
import ragnok
import ysera

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

ELUNE, RAGNOK, YSERA = elune.HERO, 'H0RB', 'H0YS'
HEROES = [(ELUNE, 'Elune'), (RAGNOK, 'Ragnok'), (YSERA, 'Ysera')]
_RG = os.path.join(M, 'Ragnok Bloodreaver')
_YS = os.path.join(M, 'Ysera The Dreamer')
OWN_FILES = {   # archive path -> file (texture paths are the ones the models ask for)
    'war3mapImported\\RagnokBloodreaver.mdx': os.path.join(_RG, 'Ragnok Bloodreaver', 'RagnokBloodreaver.mdx'),
    'war3mapImported\\RagnokBloodreaver_Portrait.mdx': os.path.join(_RG, 'Ragnok Bloodreaver_Portrait', 'RagnokBloodreaver_Portrait.mdx'),
    'RagnokBloodreaver.blp': os.path.join(_RG, 'Ragnok Bloodreaver', 'RagnokBloodreaver.blp'),
    P + 'BTNRagnokBloodreaverA.blp': os.path.join(_RG, 'assets', 'Ragnok Bloodreaver', 'Ragnok Bloodreaver(A)', 'BTNRagnokBloodreaverA.blp'),
    PD + 'DISBTNRagnokBloodreaverA.blp': os.path.join(_RG, 'assets', 'Ragnok Bloodreaver', 'Ragnok Bloodreaver(A)', 'DISBTNRagnokBloodreaverA.blp'),
    'war3mapImported\\CS_Ysera.mdx': os.path.join(_YS, 'Ysera The Dreamer', 'CS_Ysera.mdx'),
    'war3mapImported\\CS_Ysera_Portrait.mdx': os.path.join(_YS, 'Ysera_Portrait', 'CS_Ysera_Portrait.mdx'),
}
for _t in ('Armor', 'Body', 'Eye', 'Helm', 'WQ'):
    OWN_FILES['war3mapImported\\Ysera_%s.blp' % _t] = os.path.join(_YS, 'Ysera The Dreamer', 'Ysera_%s.blp' % _t)
OWN_FILES.update(elune.OWN_FILES)       # both Elune models (the goddess, Mother Moon) and their textures

# Ragnok / Ysera: (base, model, icon); their names, stats, buttons are in ragnok.py / ysera.py
SOLO = {RAGNOK: ('Udea', 'war3mapImported\\RagnokBloodreaver.mdl', P + 'BTNRagnokBloodreaverA.blp', ragnok),
        YSERA: ('Hjai', 'war3mapImported\\CS_Ysera.mdl', P + 'BTNGreenDragon.blp', ysera)}


def load():
    if not all(os.path.isfile(p) for p in OWN_FILES.values()):
        return None
    out = {}
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    if any(out[a][:4] != b'MDLX' for a in out if a.endswith('.mdx')):
        return None
    return out


def w3a_entries(h4=None):
    return elune.w3a_entries() + ragnok.w3a_entries() + ysera.w3a_entries()


def units(h4=None):
    out = []
    for hid, (base, model, icon, mod) in SOLO.items():
        out.append((base, hid, mod.hero_mods(model, icon)))
    return out + elune.units() + ragnok.units() + ysera.units()


def files(h4):
    return dict(h4)


def inject(script, h4):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    # Elune / Ragnok / Ysera use heroes7's dummy (h0I0) and Azshara's marker model: object data and imports, not script
    script = script.replace('\nendglobals\n', '\n' + elune.GLOBALS + ragnok.GLOBALS + ysera.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + elune.jass() + '\n' + ragnok.jass() + '\n' + ysera.jass() + script[k:]
    return script.replace('    call InitBlizzard()\n',
                          '    call InitBlizzard()\n    call EL_Init()\n    call RG_Init()\n    call YS_Init()\n', 1)
