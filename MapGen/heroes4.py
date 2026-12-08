"""Elune, Ragnok Bloodreaver and Ysera: three more heroes for the Hall of Legends (full-detail models).

Models (the user's own downloads, read as data only):
  Elune The Night Goddess ("Fixed Elune")   Missing Shadowsong, YourArthas, Zorrot (and 二三、长沙奋斗)
  Ragnok Bloodreaver (mounted) + portrait  BaiyuGalan & Commedia; icon by BaiyuGalan & Elf Knight-
  Ysera The Dreamer + portrait              Zorrot & Missing Shadowsong (co-authors 长沙奋斗, 晓月真)
These are large: the user chose the full versions and single-player play (the maps exceed the 8 MB LAN limit of 1.24).

Elune: standard Blizzard hero abilities with their own numbers, renamed for her:
  Elune  (INT, ranged)  Q Moonfire (chain lightning)  W Elune's Light (holy light)  E Moonglow (brilliance aura)
                        R Starfall
Ragnok and Ysera were reworked 2026-12-08 (solo heroes with a trial at level 10): their spells, innates, trials and
trophies live in ragnok.py and ysera.py; this module keeps their models and Hall buttons and wires those in.  Taste of
Death (Forbidden Spell Pack 2.5) and its blood rampage (A0G5/A0G6) are gone with Ragnok's old kit.
"""
import os
import ragnok
import ysera

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

ELUNE, RAGNOK, YSERA = 'H0EL', 'H0RB', 'H0YS'
HEROES = [(ELUNE, 'Elune'), (RAGNOK, 'Ragnok'), (YSERA, 'Ysera')]
_EL = os.path.join(M, 'Elune The Night Goddess', 'Fixed Elune')
_RG = os.path.join(M, 'Ragnok Bloodreaver')
_YS = os.path.join(M, 'Ysera The Dreamer')
OWN_FILES = {   # archive path -> file (texture paths are the ones the models ask for)
    'war3mapImported\\Elune.mdx': os.path.join(_EL, 'Elune-10xxg.mdx'),
    'RS1_ale01.blp': os.path.join(_EL, 'RS1_ale01.blp'),
    'RS1_ale02.blp': os.path.join(_EL, 'RS1_ale02.blp'),
    'RS1_ale03.blp': os.path.join(_EL, 'RS1_ale03.blp'),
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

# (id, base, slot, hotkey, name, icon (or (icon, learn icon)), levels, tooltip per level or None (keep the game's),
#  {field: value or [per level]})
SPELLS = {
    ELUNE: [
        ('A0E1', 'AOcl', 0, 'Q', 'Moonfire', P + 'BTNChainLightning.blp', 3, None, {}),
        ('A0E2', 'AHhb', 1, 'W', "Elune's Light", P + 'BTNHolyBolt.blp', 3, None, {}),
        ('A0E3', 'AHab', 2, 'E', 'Moonglow', (PP + 'PASBTNBrilliance.blp', P + 'BTNBrilliance.blp'), 3, None, {}),
        ('A0E4', 'AEsf', 3, 'R', 'Starfall', P + 'BTNStarfall.blp', 1, None, {}),
    ],
}
# Ragnok / Ysera: (base, model, icon); their names, stats, buttons are in ragnok.py / ysera.py
SOLO = {RAGNOK: ('Udea', 'war3mapImported\\RagnokBloodreaver.mdl', P + 'BTNRagnokBloodreaverA.blp', ragnok),
        YSERA: ('Hjai', 'war3mapImported\\CS_Ysera.mdl', P + 'BTNGreenDragon.blp', ysera)}
# (base, class, proper name, model, icon, scale, stats, extra, blurb, hall button)
HERO_DATA = {
    ELUNE: ('Ekee', 'Night Goddess', 'Elune', 'war3mapImported\\Elune.mdl', P + 'BTNHeroMoonPriestess.blp', 1.0,
            [('ustr', 0, 16), ('uagi', 0, 15), ('uint', 0, 21), ('ustp', 2, 1.8), ('uagp', 2, 1.5), ('uinp', 2, 3.0),
             ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 0)],
            [('urac', 3, 'nightelf'), ('usnd', 3, 'HeroMoonPriestess'),
             ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'MoonPriestessMissile', 'MoonPriestessMissile.mdl')))],
            'Elune, goddess of the moon. A ranged caster who strikes with moonlight, heals her allies and calls down '
            'the stars.', (1, 2)),
}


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
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for hid, spells in SPELLS.items():
        for (nid, base, x, key, name, art, levels, tips, fields) in spells:
            art, rart = art if isinstance(art, tuple) else (art, art)
            ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                  F('aart', art), F('arar', rart), F('alev', levels), F('aher', 1),
                  F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
            ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
            for fid, v in fields.items():
                if not leveled(fid):
                    ms.append(F(fid, v))
            for lv in range(1, levels + 1):
                ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
                if tips:
                    ms.append(F('aub1', tips[lv - 1], lv))
                for fid, v in fields.items():
                    if leveled(fid):
                        ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
            out.append((base, nid, ms))
    return out + ragnok.w3a_entries() + ysera.w3a_entries()


def units(h4=None):
    out = []
    for hid, (base, cls, proper, model, icon, scale, stats, extra, blurb, (bx, by)) in HERO_DATA.items():
        sp = SPELLS[hid]
        names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
        out.append((base, hid, [
            ('unam', 3, cls), ('upro', 3, proper), ('utip', 3, 'Hire |cffffcc00%s|r' % proper),
            ('utub', 3, blurb + '|n|nSpells: ' + names + '.'),
            ('umdl', 3, model), ('usca', 1, scale), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in sp)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5),
            ('ubpx', 0, bx), ('ubpy', 0, by),
        ] + stats + extra))
    for hid, (base, model, icon, mod) in SOLO.items():
        out.append((base, hid, mod.hero_mods(model, icon)))
    return out + ragnok.units() + ysera.units()


def files(h4):
    return dict(h4)


GLOBALS = '''    // ---- Elune
'''

JASS = r'''//===========================================================================
//  Elune: one per player (Ragnok / Ysera: ragnok.py / ysera.py)
//===========================================================================
function H4_Init takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@ELUNE@', 1)
        set i = i + 1
    endloop
endfunction

'''


def jass():
    s = JASS.replace('@ELUNE@', ELUNE)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h4):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    # Ragnok / Ysera use heroes7's dummy (h0I0) and Azshara's marker model: object data and imports, not script
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + ragnok.GLOBALS + ysera.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + '\n' + ragnok.jass() + '\n' + ysera.jass() + script[k:]
    return script.replace('    call InitBlizzard()\n',
                          '    call InitBlizzard()\n    call H4_Init()\n    call RG_Init()\n    call YS_Init()\n', 1)
