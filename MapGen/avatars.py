"""Transformation relics: the Migdol Golem and Ragnaros avatars (same mechanism as the Heart of Dimensius, see divine.py).

Both avatars have 1/5 of a Vault Titan's stats (user's choice; Dimensius has twice a Titan): 2800 hit points,
48 base damage (+1d8), 4 armor.  (A '2x the bearer' version was tried, but 1.24 does not apply leveled item
life bonuses, so it is switched off: AVATARS' 4th value is False; the Avatar_Scale code is kept but unused.)
The Ragnaros model is huge (WoW scale): the unit uses scale 0.11, and because particles ignore the unit scale its
fire emitters are shrunk inside the model file by the same factor (shrink_particles).
Their spells (level-1 unit abilities, abilities.py):
  Migdol Golem (melee)   Q Boulder Toss  W Seismic Slam  E Crushing Blows (passive)  R Fissure
  Ragnaros (ranged fire) Q Wrath of Ragnaros  W Lava Wave  E Molten Aura (passive)  R Fury of the Firelord (Volcano)

Models (the user's own downloads, read as data only):
  Migdol Golem                  Xelos (converted), Fabi Ochoa (extracted); from MU Origins 2
  Ragnaros (WOW CATA Version)   ZugothNDeadly, Blizzard Entertainment
The units exist even without the models (the base unit's model is used then), because the relics always do.
"""
import os

import objects

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
B1 = chr(92)
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

GOLEM, RAGNAROS = 'n006', 'n007'
GOLEM_ITEM, RAGNAROS_ITEM = 'I15A', 'I15B'
GOLEM_ABIL, RAGNAROS_ABIL = 'A009', 'A00A'      # the relics' use abilities (abilities.py)
# (ability, avatar unit, name shown in the "has become ..." message) - read by divine.py
# 4th value: scaled to the bearer (2x its hit points, damage and armor)
AVATARS = [(GOLEM_ABIL, GOLEM, '|cffc0a080a Migdol Golem|r', False), (RAGNAROS_ABIL, RAGNAROS, '|cffff6020Ragnaros|r', False)]
# (id, base, field, step): 10 levels, level k adds (k - 1) * step
BONUS = [('A0I1', 'AIlf', 'Ilif', 10), ('A0I2', 'AIlf', 'Ilif', 100), ('A0I3', 'AIlf', 'Ilif', 1000),
         ('A0I4', 'AIlf', 'Ilif', 10000), ('A0I5', 'AItc', 'Iatt', 1), ('A0I6', 'AItc', 'Iatt', 10),
         ('A0I7', 'AItc', 'Iatt', 100), ('A0I8', 'AId1', 'Idef', 1), ('A0I9', 'AId1', 'Idef', 10)]

_GD = os.path.join(M, 'Migdol Golem')
_RD = os.path.join(M, 'Ragnaros (WOW CATA Version)')
GOLEM_MODEL = 'war3mapImported\\MigdolGolem.mdx'
RAGNAROS_MODEL = 'war3mapImported\\Ragnaros.mdx'
GOLEM_FILES = {GOLEM_MODEL: os.path.join(_GD, 'migdolgolem.mdx'), 'migdolgolem.blp': os.path.join(_GD, 'migdolgolem.blp')}
RAGNAROS_FILES = {RAGNAROS_MODEL: os.path.join(_RD, 'Ragnaros.mdx')}
for _t in ('lordanthricyst_02', 'ragnaros2_skin01', 'ragnaros2_skin02', 'Ragnaros_FireSmoke', 'Ragnaros_FlameFlow'):
    RAGNAROS_FILES[_t + '.blp'] = os.path.join(_RD, _t + '.blp')

_T = objects.VAULT_GUARDS[0]                      # ('n002', 'nggr', 'Vault Titan', 14000, 240, 18, 1.7)
# 2026-12-05 (user): summons now, with 1.5 x the old stats (1/5 of a Titan): 4200 hit points, 72 damage, 6 armor
# later the same day (user: above Keleseth's Infernal, which costs no gold): 7000 hit points, 148 + 1d22 damage, 12 armor
HP, DAMAGE, ARMOR, SIDES = 7000, 148, 12, 22
RAG_SCALE = 0.11


def _read(files):
    if not all(os.path.isfile(p) for p in files.values()):
        return {}
    out = {}
    for arc, p in files.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    return out if all(out[a][:4] == b'MDLX' for a in out if a.endswith('.mdx')) else {}


def shrink_particles(data, f):
    """MDX 800: multiply every PRE2 emitter's speed, gravity, emission area and particle sizes by f (in place)"""
    import struct
    b = bytearray(data)
    pos = 4
    n = 0
    while pos + 8 <= len(b):
        size = struct.unpack_from('<I', b, pos + 4)[0]
        if b[pos:pos + 4] == b'PRE2':
            p = pos + 8
            while p < pos + 8 + size:
                inc = struct.unpack_from('<I', b, p)[0]
                q = p + 4 + struct.unpack_from('<I', b, p + 4)[0]       # after the node
                for off in (0, 12, 24, 28):                             # speed, gravity, length, width
                    struct.pack_into('<f', b, q + off, struct.unpack_from('<f', b, q + off)[0] * f)
                seg = q + 32 + 16 + 8 + 36 + 3                          # segment scaling[3]
                for k in range(3):
                    struct.pack_into('<f', b, seg + 4 * k, struct.unpack_from('<f', b, seg + 4 * k)[0] * f)
                t = seg + 12 + 48 + 16
                while t < p + inc:                                     # only visibility tracks are allowed
                    assert b[t:t + 4] == b'KP2V', b[t:t + 4]
                    cnt, it = struct.unpack_from('<II', b, t + 4)
                    t += 16 + cnt * (8 if it < 2 else 16)
                assert t == p + inc
                p += inc
                n += 1
        pos += 8 + size
    return bytes(b), n


def load():
    """{'golem': {archive path: bytes}, 'ragnaros': {...}} - an empty dict for a model folder that is missing"""
    rag = _read(RAGNAROS_FILES)
    if rag:
        rag[RAGNAROS_MODEL] = shrink_particles(rag[RAGNAROS_MODEL], RAG_SCALE)[0]
    return {'golem': _read(GOLEM_FILES), 'ragnaros': rag}


def files(av):
    out = {}
    for part in (av or {}).values():
        out.update(part)
    return out


def units(av=None):
    av = av or {}
    common = [('uhpm', 0, HP), ('ua1b', 0, DAMAGE), ('ua1d', 0, 1), ('ua1s', 0, SIDES), ('udef', 0, ARMOR),
              ('ua1t', 3, 'chaos'), ('uhpr', 2, 3.0),
              ('ufoo', 0, 0), ('umpm', 0, 500), ('umpi', 0, 500), ('umpr', 2, 2.0), ('ucol', 2, 48.0)]
    golem = [('unam', 3, 'Migdol Golem'), ('utip', 3, 'Migdol Golem'),
             ('ides', 3, 'A stone colossus awakened by a relic.'),
             ('ua1c', 2, 1.35), ('umvs', 0, 270), ('ua1g', 3, 'ground,structure,debris,air,item,ward'), ('uaen', 0, 1),
             ('uabi', 3, 'A0U1,A0U2,A0U3,A0U4'), ('uico', 3, P + 'BTNRockGolem.blp'), ('ussc', 1, 3.0)] + common
    if av.get('golem'):
        golem += [('umdl', 3, GOLEM_MODEL[:-4] + '.mdl'), ('usca', 1, 1.9)]
    else:
        golem += [('usca', 1, 1.4)]
    rag = [('unam', 3, 'Ragnaros'), ('utip', 3, 'Ragnaros'), ('ides', 3, 'Ragnaros the Firelord, called forth by a relic.'),
           ('ua1c', 2, 1.5), ('ua1r', 0, 600), ('uacq', 2, 700.0), ('ua1w', 3, 'msplash'),
           ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'LordofFlameMissile', 'LordofFlameMissile.mdl'))),
           ('ua1z', 0, 900), ('umvs', 0, 270),
           ('uabi', 3, 'A0F1,A0F2,A0F3,A0F4'), ('uico', 3, P + 'BTNHeroAvatarOfFlame.blp'), ('ussc', 1, 3.2)] + common
    if av.get('ragnaros'):
        # walk animation speed is compared with (uwal x scale): a tiny scale made the walk play ~13x too fast
        rag += [('umdl', 3, RAGNAROS_MODEL[:-4] + '.mdl'), ('usca', 1, RAG_SCALE), ('uwal', 2, 2700.0), ('urun', 2, 2700.0)]
    else:
        rag += [('usca', 1, 1.5)]
    return [('nggr', GOLEM, golem), ('nerd', RAGNAROS, rag)]


def w3a_entries(av=None):
    import abilities
    meta = abilities._meta()
    out = []
    for nid, base, fid, step in BONUS:
        m = meta[fid]
        ms = [('anam', 3, 0, 0, 'Avatar bonus x%d' % step), ('alev', 0, 0, 0, 10)]
        ms += [(fid, 0, lv, int(m.get('data') or 0), (lv - 1) * step) for lv in range(1, 11)]
        out.append((base, nid, ms))
    return out


SCALE_JASS = """function Avatar_Digit takes unit u, integer abil, integer digit returns nothing
    if digit > 0 then
        call UnitAddAbility(u, abil)
        call SetUnitAbilityLevel(u, abil, IMinBJ(digit, 9) + 1)
    endif
endfunction

// twice the bearer: exact hit points; damage and armor estimated from its attributes (no 1.24 natives for them)
function Avatar_Scale takes unit av, unit hero returns nothing
    local integer hp = (R2I(2.0 * GetUnitState(hero, UNIT_STATE_MAX_LIFE)) - R2I(GetUnitState(av, UNIT_STATE_MAX_LIFE))) / 10
    local integer s = IMaxBJ(GetHeroStr(hero, true), IMaxBJ(GetHeroAgi(hero, true), GetHeroInt(hero, true)))
    local integer dmg = 2 * (s + 8) - 1
    local integer arm = R2I(2.0 * (1.0 + 0.3 * GetHeroAgi(hero, true)) + 0.5)
    set hp = IMaxBJ(hp, 0)
    call Avatar_Digit(av, 'A0I1', ModuloInteger(hp, 10))
    call Avatar_Digit(av, 'A0I2', ModuloInteger(hp / 10, 10))
    call Avatar_Digit(av, 'A0I3', ModuloInteger(hp / 100, 10))
    call Avatar_Digit(av, 'A0I4', hp / 1000)
    call Avatar_Digit(av, 'A0I5', ModuloInteger(dmg, 10))
    call Avatar_Digit(av, 'A0I6', ModuloInteger(dmg / 10, 10))
    call Avatar_Digit(av, 'A0I7', dmg / 100)
    call Avatar_Digit(av, 'A0I8', ModuloInteger(arm, 10))
    call Avatar_Digit(av, 'A0I9', arm / 10)
    call SetUnitState(av, UNIT_STATE_LIFE, GetUnitState(av, UNIT_STATE_MAX_LIFE))
endfunction

"""
