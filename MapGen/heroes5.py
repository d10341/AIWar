"""Prince Keleseth (Icecrown Citadel, Darkfallen): a custom hero sold by the Hall of Legends II (button (0, 0);
the first Hall of Legends is full).

Model + icon: "Prince Keleseth [Icecrown Citadel Boss] - Darkfallen" (Dartz, Blizzard Entertainment), the user's own
download - read as data only.  Classic icon set.  Full-detail textures (the user plays single-player).

Spells (Keleseth is a San'layn blood prince - a caster):
  Q Shadow Lance       Storm Bolt with a shadow missile: heavy damage, a short interrupt
  W Shadow Resonance   summons 1/2/3 Dark Nuclei (water-elemental style summon)
  E Shadow Corruption  passive, "Terror Blade" from DD Universal Pack (rewritten): attacks may corrupt the target -
                       less armor, less damage, extra shadow damage
  R Blood Feast        ultimate, "Desolate" from Forbidden Spell Pack 2.5 (rewritten): 8 vampiric slashes around the
                       target, healing Keleseth
"""
import os

from mpq import MPQ
import kiljaeden

MODEL_DIR = os.environ.get('MAPGEN_KELESETH', r'E:\War3\Model\Prince Keleseth Icecrown Citadel Boss - Darkfallen')
DD_PACK = os.environ.get('MAPGEN_DDPACK', r'E:\War3\Model\DD Universal Pack v5.1c\DD Universal Pack v5.1c.w3x')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1

HERO, NUCLEUS, DUMMY = 'H0KL', 'n0KN', 'h0KD'
HEROES = [(HERO, 'Keleseth')]
assert kiljaeden.HERO == HERO
TAVERN = []                          # tavern extras (none: Keleseth moved to the Hall of Legends II)
_BOSS = os.path.join(MODEL_DIR, 'Prince Keleseth Icecrown Citadel Boss Darkfallen')
_ICON = os.path.join(MODEL_DIR, 'Prince Keleseth Warcraft III Classic Darkfallen')
OWN_FILES = {
    'war3mapImported\\PrinceKeleseth.mdx': os.path.join(_BOSS, 'PrinceKeleseth.mdx'),
    'stave_2h_icecrownraid_d_01green.blp': os.path.join(_BOSS, 'stave_2h_icecrownraid_d_01green.blp'),
    'vampyrbloodprincearmor_dark.blp': os.path.join(_BOSS, 'vampyrbloodprincearmor_dark.blp'),
    'vampyrbloodprincecape_dark.blp': os.path.join(_BOSS, 'vampyrbloodprincecape_dark.blp'),
    'vampyrbloodprinceskin_dark.blp': os.path.join(_BOSS, 'vampyrbloodprinceskin_dark.blp'),
    P + 'BTNPrinceKeleseth.blp': os.path.join(_ICON, 'BTNPrinceKeleseth.blp'),
    PD + 'DISBTNPrinceKeleseth.blp': os.path.join(_ICON, 'DISBTNPrinceKeleseth.blp'),
}
PACK_FILES = ['war3mapImported\\instantdummy.mdx', P + 'BTNTerrorBlade.blp', PD + 'DISBTNTerrorBlade.blp',
              P + 'PASTerrorBlade.blp', PD + 'DISPASTerrorBlade.blp']

SHADOW_MISSILE = B1.join(('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'))
# (id, base, slot, hotkey, name, icon (or (icon, learn icon)), levels, mana, cooldown, tooltip per level, fields)
SPELLS = [
    ('A0P1', 'AHtb', 0, 'Q', 'Shadow Lance', P + 'BTNOrbOfDeath.blp', 3, [100] * 3, [8] * 3,
     ['Hurls a lance of shadow at an enemy: %d damage, interrupting it for half a second.|n|n|cffffcc00Cooldown:|r '
      '8 seconds.' % d for d in (120, 240, 360)],
     {'Htb1': [120.0, 240.0, 360.0], 'adur': [0.5] * 3, 'ahdu': [0.5] * 3, 'aran': [800.0] * 3,
      'amat': SHADOW_MISSILE, 'amsp': 1000}),
    ('A0P2', 'AHwe', 1, 'W', 'Shadow Resonance', P + 'BTNDarkSummoning.blp', 3, [110] * 3, [25] * 3,
     ['Summons %s that fight for Keleseth for 45 seconds.|n|n|cffffcc00Cooldown:|r 25 seconds.' % n
      for n in ('a Dark Nucleus', '2 Dark Nuclei', '3 Dark Nuclei')],
     {'Hwe1': [NUCLEUS] * 3, 'Hwe2': [1, 2, 3], 'adur': [45.0] * 3, 'ahdu': [45.0] * 3}),
    ('A0P3', 'AEev', 2, 'E', 'Shadow Corruption', (P + 'PASTerrorBlade.blp', P + 'BTNTerrorBlade.blp'), 3, None, None,
     ['%d%% chance on attack to corrupt the target for 10 seconds: -%d armor, -%d%% damage, and %d shadow damage at once. '
      'A corrupted target cannot be corrupted again until it wears off.' % a
      for a in ((25, 2, 15, 20), (30, 3, 22, 35), (30, 4, 30, 50))],
     {'Eev1': [0.0] * 3}),
    ('A0P4', 'AUfn', 3, 'R', 'Blood Feast', P + 'BTNSacrifice.blp', 1, [150], [120],
     ['The blood hunger takes Keleseth: he flickers around an enemy, slashing it 8 times for 75 damage each and '
      'healing himself for half of it. He cannot be hurt while feasting.|n|n|cffffcc00Cooldown:|r 120 seconds.'],
     {'Ufn1': [0.0], 'Ufn2': [0.0], 'aare': [1.0], 'adur': [0.01], 'ahdu': [0.01], 'aran': [400.0],
      'atar': ['enemies,ground,neutral,organic,mechanical']}),
]
NEW_ABILITIES = [   # cast by a dummy for Shadow Corruption
    ('A0P5', 'Acri', 'Shadow Corruption (damage)', 3, {'Cri1': [0.0] * 3, 'Cri2': [0.0] * 3, 'Cri3': [0.15, 0.22, 0.30],
                                                       'adur': [10.0] * 3, 'ahdu': [10.0] * 3, 'abuf': ['B0P1'] * 3,
                                                       'amcs': [0] * 3, 'acdn': [0.0] * 3, 'aran': [2000.0] * 3}),
    ('A0P6', 'Afae', 'Shadow Corruption (armor)', 3, {'Fae1': [2, 3, 4], 'adur': [10.0] * 3, 'ahdu': [10.0] * 3,
                                                      'amcs': [0] * 3, 'acdn': [0.0] * 3, 'aran': [2000.0] * 3}),
]
NEW_BUFFS = [('Bcri', 'B0P1', [('fnam', 3, 'Shadow Corruption'), ('ftip', 3, 'Shadow Corruption'),
                               ('fube', 3, 'This unit is corrupted by shadow; it deals less damage.'),
                               ('fart', 3, P + 'BTNTerrorBlade.blp'),
                               ('ftat', 3, B1.join(('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'))),
                               ('fta0', 3, 'overhead')])]
# 2026-12-05 (user: 'Keleseth needs to be much stronger'): was 17/15/21 +1.9/1.5/3.0, damage 0, armor 0
STATS = [('ustr', 0, 22), ('uagi', 0, 18), ('uint', 0, 26), ('ustp', 2, 2.6), ('uagp', 2, 1.8), ('uinp', 2, 3.6),
         ('upra', 3, 'INT'), ('ua1b', 0, 6), ('udef', 0, 3)]


def load():
    need = list(OWN_FILES.values()) + [DD_PACK]
    if not all(os.path.isfile(p) for p in need):
        return None
    q = MPQ(DD_PACK)
    out = {n: q.read(n) for n in PACK_FILES}
    if any(v is None for v in out.values()):
        return None
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    return out if out['war3mapImported\\PrinceKeleseth.mdx'][:4] == b'MDLX' else None


def w3a_entries(h5=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in SPELLS:
        art, rart = art if isinstance(art, tuple) else (art, art)
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('aart', art), F('arar', rart), F('alev', levels), F('aher', 1),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
              F('arut', tips[0].split('|n')[0])]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v))
        for lv in range(1, levels + 1):
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv), F('aub1', tips[lv - 1], lv)]
            if mana:
                ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            for fid, v in fields.items():
                if leveled(fid):
                    ms.append(F(fid, v[lv - 1], lv))
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            ms += [F(fid, v, lv) for lv, v in enumerate(vals, 1)]
        out.append((base, nid, ms))
    return out + kiljaeden.w3a_entries()


def w3h_entries(h5=None):
    return list(NEW_BUFFS)


def units(h5=None):
    icon = P + 'BTNPrinceKeleseth.blp'
    return [
        ('hfoo', DUMMY, [
            ('unam', 3, 'Dummy (Keleseth)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
            ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
            ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0),
            ('umvr', 2, 3.0), ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)]),
        ('nvdl', NUCLEUS, [('unam', 3, 'Dark Nucleus'), ('ufoo', 0, 0), ('uhpm', 0, 350), ('udef', 0, 2),
                           ('usca', 1, 0.75), ('uclr', 0, 170), ('uclg', 0, 90), ('uclb', 0, 255)]),
        ('Hblm', HERO, [
            ('unam', 3, 'Darkfallen Prince'), ('upro', 3, 'Prince Keleseth'), ('utip', 3, 'Hire |cffffcc00Prince Keleseth|r'),
            ('utub', 3, 'Prince Keleseth, San\'layn blood prince of Icecrown. A ranged caster who hurls shadow lances, '
                        'calls dark nuclei and feasts on the blood of his enemies.|n|nSpells: Shadow Lance, Shadow '
                        'Resonance, Shadow Corruption and Blood Feast (ultimate).'),
            ('umdl', 3, 'war3mapImported\\PrinceKeleseth.mdl'), ('usca', 1, 0.9), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'undead'),
            ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'ZigguratMissile', 'ZigguratMissile.mdl'))),
            ('ubpx', 0, 0), ('ubpy', 0, 0),
        ] + STATS),
    ] + kiljaeden.units()


def files(h5):
    return dict(h5)


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@MIRROR@': _fx('Abilities', 'Spells', 'Orc', 'MirrorImage', 'MirrorImageCaster.mdl'),
    '@BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'BloodElfSpellThiefBlood.mdl'),
    '@VAMP@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
    '@CURSE@': _fx('Abilities', 'Spells', 'Undead', 'Curse', 'CurseTarget.mdl'),
    '@DUMMY@': DUMMY, '@HERO@': HERO,
}

GLOBALS = ''

JASS = r'''//===========================================================================
//  Prince Keleseth: Shadow Corruption (Terror Blade, DD Universal Pack) and Blood Feast (Desolate,
//  Forbidden Spell Pack 2.5), rewritten for 1.24
//===========================================================================
function KL_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function KL_Attacked takes nothing returns nothing
    local unit a = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(a, 'A0P3')
    local integer chance = 30
    if lv == 1 then
        set chance = 25
    endif
    if lv > 0 and IsUnitEnemy(v, GetOwningPlayer(a)) and GetWidgetLife(v) > 0.405 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(v, 'B0P1') == 0 and GetRandomInt(1, 100) <= chance then
        call KL_Cast(GetOwningPlayer(a), v, 'A0P5', lv, "cripple")
        call KL_Cast(GetOwningPlayer(a), v, 'A0P6', lv, "faeriefire")
        call DestroyEffect(AddSpecialEffectTarget("@CURSE@", v, "overhead"))
        call UnitDamageTarget(a, v, 5.0 + 15.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    endif
    set a = null
    set v = null
endfunction

function KL_Feast takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local integer i = 0
    local real a
    local real x
    local real y
    call SetUnitInvulnerable(c, true)
    loop
        exitwhen i >= 8 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = GetRandomReal(0.0, 6.2832)
        set x = GetUnitX(v) + 110.0 * Cos(a)
        set y = GetUnitY(v) + 110.0 * Sin(a)
        if x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0 then
            call DestroyEffect(AddSpecialEffect("@MIRROR@", GetUnitX(c), GetUnitY(c)))
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
        call SetUnitFacing(c, (a + 3.1416) * bj_RADTODEG)
        call SetUnitAnimation(c, "attack")
        call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
        call DestroyEffect(AddSpecialEffectTarget("@VAMP@", c, "origin"))
        call UnitDamageTarget(c, v, 75.0, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call SetWidgetLife(c, GetWidgetLife(c) + 37.5)
        call TriggerSleepAction(0.12)
        set i = i + 1
    endloop
    call SetUnitInvulnerable(c, false)
    call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
    set c = null
    set v = null
endfunction

function KL_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0P4' then
        call KL_Feast()
    endif
endfunction

function KL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger a = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KL_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(a, function KL_Attacked)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
    set a = null
endfunction

'''


def jass():
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h5):
    assert script.count('    call InitBlizzard()\n') == 1
    k = script.index('\nfunction main takes nothing returns nothing')
    assert script.count('\nendglobals\n') == 1
    script = script.replace('\nendglobals\n', '\n' + kiljaeden.GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + kiljaeden.jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call KL_Init()\n    call KJ_Init()\n', 1)
