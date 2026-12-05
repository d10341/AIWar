"""Magni Bronzebeard and Xal'atath: two more custom tavern heroes, 4 spells each from DD Universal Pack v5.1c.

Sources (the user's own downloads, read as data only):
  Magni Bronzebeard model + hammer missile   johnwar (credit: Rifleman derivatives by Ujimasa Hojo)
  Xal'atath model (team colour version)      Commedia (sponsor Missing Shadowsong); icon from the same download
  spells, effect models, icons               "DD Universal Pack v5.1c" by Dark_Dragon

The pack is written for Warcraft III 1.30 (vJASS/Zinc using Blz* natives that 1.24 does not have), so its code cannot be
copied.  The 8 spells are rewritten here in plain 1.24 JASS - same mechanics and numbers where sensible, the pack's own
effect models and icons, its ability objects copied with remapped ids.

  Magni (strength, melee)        Q Instinct Flash   W Nature Blessing   E Algid Aura (passive)   R Electrolix Zap
  Xal'atath (intelligence, void) Q Shadow Crossing  W Summon Voidwalkers E Void Blades          R Black Magic

Same interface as lichking.py / kyrestia.py.
"""
import os
import re
import struct

from mpq import MPQ

MAGNI_DIR = os.environ.get('MAPGEN_MAGNI', r'E:\War3\Model\Magni Bronzebeard')
XAL_DIR = os.environ.get('MAPGEN_XALATATH', r'E:\War3\Model\Xalatath')          # icon
XAL_HOTS_DIR = os.environ.get('MAPGEN_XALATATH_HOTS', r'E:\War3\Model\Xalatath(HotS)')   # model (2026-11-23)
PACK_MAP = os.environ.get('MAPGEN_DDPACK', r'E:\War3\Model\DD Universal Pack v5.1c\DD Universal Pack v5.1c.w3x')
BS = chr(92) * 2
B1 = chr(92)

MAGNI = 'H0MG'
HEROES = [(MAGNI, 'Magni')]          # Xal'atath moved to xalatath.py (2026-12-05)
DUMMY, MISSILE = 'h0D0', 'h0D1'

# pack object id -> ours
IDMAP = {'InFl': 'A0M1', 'Nbls': 'A0M2', 'Algd': 'A0M3', 'elfd': 'A0M4',
         'Alga': 'B0D1', 'Algb': 'B0D2'}
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
# files copied out of the pack map (archive path, same path in our maps)
PACK_FILES = [B1.join(p) for p in (
    ('Lightning', 'Great Lightning.mdx'),
    ('Spells', 'NatureBlessing', 'GaiaMissle.mdx'), ('Spells', 'NatureBlessing', 'GaiaShield.mdx'),
    ('Spells', 'NatureBlessing', 'NatureExplosion.mdx'), ('Spells', 'AlgidAura', 'AuraOfChilliness.mdx'),
    ('war3mapImported', 'instantdummy.mdx'))]
for _n in ('InstinctFlash.blp', 'NatureBlessing.BLP', 'AlgidAura.blp', '_CR_Alightings.tga'):
    PACK_FILES += [P + 'BTN' + _n, PD + 'DISBTN' + _n]
PACK_FILES += [P + 'PASAlgidAura.blp', PD + 'DISPASAlgidAura.blp']
OWN_FILES = {   # archive path -> file in a model folder
    'war3mapImported\\Magni.mdx': (MAGNI_DIR, 'MagniBronzebeardV2.mdx'),
    'war3mapImported\\MagniHammer.mdx': (MAGNI_DIR, 'HammerMissileV2.mdx'),
}

# (id, button x, hotkey, name, icon, learn icon, mana/level, cooldown/level, learn text, level text, level args)
SPELLS = {
    MAGNI: [
        ('A0M1', 0, 'Q', 'Instinct Flash', P + 'BTNInstinctFlash.blp', None, [130, 165, 200], [25, 25, 25],
         'Magni charges to the target point, hammering every enemy ground unit on his way.',
         'Magni charges to the target point (range 800) at great speed. Every enemy ground unit he passes takes %d '
         'damage.|n|n|cffffcc00Cooldown:|r 25 seconds.', [175, 285, 400]),
        ('A0M2', 1, 'W', 'Nature Blessing', P + 'BTNNatureBlessing.BLP', None, [130, 190, 230], [40, 40, 40],
         'Earthen missiles rise from the ground, fly to Magni and burst, blessing nearby allies.',
         'Raises 12 earthen missiles that fly to Magni and burst. Allies within %d get +%d armor (about %d%% less damage '
         'taken) and regain %d%% of their missing life every second, for 10 seconds.|n|n|cffffcc00Cooldown:|r 40 seconds.',
         [(300, 3, 15, 5), (350, 6, 26, 7), (400, 9, 35, 9)]),
        ('A0M3', 2, 'E', 'Algid Aura', P + 'PASAlgidAura.blp', P + 'BTNAlgidAura.blp', [0, 0, 0], [0, 0, 0],
         'The cold of Dun Morogh surrounds Magni, chilling nearby enemies.',
         'Freezing air surrounds Magni. Every %d seconds, enemies within %d take %d damage and are slowed for %s seconds.',
         [(5, 600, 15, '1.2'), (5, 650, 25, '2'), (4, 725, 35, '2')]),
        ('A0M4', 3, 'R', 'Electrolix Zap', P + 'BTN_CR_Alightings.tga', None, [250], [75],
         'Calls a lightning storm down on an area.',
         'Calls a lightning storm down on an area of 650. After a moment every enemy inside is struck for 300 damage '
         '(2400 at most, shared between the targets) and purged; units it kills are burned to ash.'
         '|n|n|cffffcc00Cooldown:|r %d seconds.', [75]),
    ],
}
# abilities that are not in the pack: (id, base, name, levels, {field: [value per level] or value})
NEW_ABILITIES = [
    ('A0M6', 'AId1', 'Nature Blessing (armor)', 3, {'Idef': [3, 6, 9]}),
    ('A0M7', 'Aslo', 'Algid Slow (dummy)', 3, {'Slo1': [0.5] * 3, 'Slo2': [0.25] * 3, 'adur': [1.2, 2.0, 2.0],
                                               'ahdu': [1.2, 2.0, 2.0], 'abuf': ['B0D2'] * 3, 'amcs': [0] * 3,
                                               'aran': [2000.0] * 3, 'acdn': [0.0] * 3}),
]
NEW_BUFFS = []
# heroes: (id, base, class name, proper name, model, icon, scale, stats, extra fields)
HERO_DATA = {
    MAGNI: ('Hmkg', 'King of Ironforge', 'Magni Bronzebeard', 'war3mapImported\\Magni.mdl', P + 'BTNHeroMountainKing.blp',
            1.15, [('ustr', 0, 24), ('uagi', 0, 12), ('uint', 0, 16), ('ustp', 2, 2.9), ('uagp', 2, 1.5), ('uinp', 2, 1.6),
                   ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 1)],
            [('ubpx', 0, 1), ('ubpy', 0, 0), ('urac', 3, 'human')],
            'Magni Bronzebeard, King of Ironforge. A melee hero who charges into battle, blesses his allies and calls '
            'down the storm.'),
}


def load():
    need = [os.path.join(d, f) for d, f in OWN_FILES.values()] + [PACK_MAP]
    if not all(os.path.isfile(p) for p in need):
        return None
    q = MPQ(PACK_MAP)
    dd = {n: q.read(n) for n in ['war3map.w3a', 'war3map.w3h', 'war3map.wts'] + PACK_FILES}
    if any(v is None for v in dd.values()):
        return None
    for arc, (d, f) in OWN_FILES.items():
        with open(os.path.join(d, f), 'rb') as fh:
            dd[arc] = fh.read()
    wts = dd['war3map.wts'].decode('utf-8', 'replace')
    dd['strings'] = {int(m.group(1)): m.group(2) for m in
                     re.finditer(r'STRING (\d+)\s*(?://[^\n]*\n)?\s*\{\r?\n(.*?)\r?\n\}', wts, re.S)}
    return dd


def _remap(v, dd):
    if isinstance(v, str):
        if v.startswith('TRIGSTR_'):
            v = dd['strings'].get(int(v[8:]), '').replace('\r\n', '|n').replace('\n', '|n')
        v = ','.join(IDMAP.get(p, p) for p in v.split(',')).encode('latin1', 'replace').decode('latin1')
    return v


def _field(meta):
    import abilities

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)
    return F


def w3a_entries(dd):
    import abilities
    meta = abilities._meta()
    F = _field(meta)
    spells = {s[0]: s for lst in SPELLS.values() for s in lst}
    out = []
    for base, new, mods in abilities.parse(dd['war3map.w3a'])[1]:
        if new not in IDMAP:
            continue
        nid = IDMAP[new]
        ms = [(f, t, l, d, _remap(v, dd)) for (f, t, l, d, v) in mods]
        if nid == 'A0X8':                                   # roots: the pack timed them itself
            ms = [m for m in ms if m[0] not in ('adur', 'ahdu')] + [F('adur', 3.0, 1), F('ahdu', 3.0, 1)]
        if nid in spells:
            _, x, key, name, art, rart, mana, cd, learn, text, args = spells[nid]
            levels = len(mana)
            drop = {'anam', 'atp1', 'aub1', 'aret', 'arut', 'ahky', 'arhk', 'abpx', 'abpy', 'arpx', 'arpy', 'aart', 'arar',
                    'acdn', 'amcs', 'alev', 'arlv', 'aher'}
            ms = [m for m in ms if m[0] not in drop]
            ms += [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                   F('aart', art), F('arar', rart or art), F('alev', levels), F('aher', 1),
                   F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)), F('arut', learn)]
            if levels == 1:
                ms += [F('arlv', 6)]
                if nid == 'A0M4':
                    ms = [m for m in ms if m[0] != 'aare'] + [F('aare', 650.0, 1)]
            for lv in range(1, levels + 1):
                a = args[lv - 1]
                ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv),
                       F('aub1', text % (a if isinstance(a, tuple) else (a,)), lv),
                       F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            for lv, v in enumerate(vals, 1):
                ms.append(F(fid, v, lv))
        out.append((base, nid, ms))
    want = sorted(v for v in IDMAP.values() if v.startswith('A')) + sorted(a[0] for a in NEW_ABILITIES)
    assert sorted(e[1] for e in out) == sorted(want), sorted(e[1] for e in out)
    return out


def w3h_entries(dd):
    import objects
    v, tabs = objects.parse(dd['war3map.w3h'])
    out = []
    for base, new, mods in tabs[1]:
        new = new.decode('latin1')
        if new in IDMAP:
            out.append((base, IDMAP[new], [(f, t, _remap(val, dd)) for (f, t, val) in mods]))
    return out + NEW_BUFFS


def _dummy(base, nid, name, model, extra=()):
    return (base, nid, [
        ('unam', 3, name), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, model), ('ushu', 3, ''), ('uaen', 0, 0),
        ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0), ('ufoo', 0, 0),
        ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0), ('umvr', 2, 3.0),
        ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10),
    ] + list(extra))


def units(dd):
    out = [
        _dummy('hfoo', DUMMY, 'Dummy (DD)', 'war3mapImported\\instantdummy.mdl'),
        _dummy('hfoo', MISSILE, 'Nature Blessing missile', B1.join(('Spells', 'NatureBlessing', 'GaiaMissle.mdl')),
               [('usca', 1, 1.25)]),
    ]
    for hid, (base, cls, proper, model, icon, scale, stats, extra, blurb) in HERO_DATA.items():
        names = ', '.join(s[3] for s in SPELLS[hid][:3]) + ' and ' + SPELLS[hid][3][3] + ' (ultimate)'
        out.append((base, hid, [
            ('unam', 3, cls), ('upro', 3, proper), ('utip', 3, 'Hire |cffffcc00%s|r' % proper),
            ('utub', 3, blurb + '|n|nSpells (DD Universal Pack by Dark_Dragon): ' + names + '.'),
            ('umdl', 3, model), ('usca', 1, scale), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in SPELLS[hid])), ('uabi', 3, 'AInv'),
            ('ufoo', 0, 5),
        ] + stats + extra))
    return out


def files(dd):
    return {n: dd[n] for n in PACK_FILES + list(OWN_FILES)}


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@DUST@': _fx('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
    '@BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'BloodElfSpellThiefBlood.mdl'),
    '@MOTION@': _fx('Abilities', 'Weapons', 'ZigguratMissile', 'ZigguratMissile.mdl'),
    '@SHIELD@': _fx('Spells', 'NatureBlessing', 'GaiaShield.mdx'),
    '@EXPLODE@': _fx('Spells', 'NatureBlessing', 'NatureExplosion.mdx'),
    '@FROST@': _fx('Abilities', 'Weapons', 'ZigguratFrostMissile', 'ZigguratFrostMissile.mdl'),
    '@GREAT@': _fx('Lightning', 'Great Lightning.mdx'),
    '@HAMMER@': _fx('war3mapImported', 'MagniHammer.mdx'),
    '@BOLT@': _fx('Doodads', 'Cinematic', 'Lightningbolt', 'Lightningbolt.mdl'),
    '@ZAP@': _fx('Abilities', 'Spells', 'Orc', 'LightningShield', 'LightningShieldTarget.mdl'),
    '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
    '@NOVA@': _fx('Spells', 'ShadowCrossing', 'DarkNova.mdx'),
    '@PILLAR@': _fx('Spells', 'ShadowCrossing', 'DarkPillar.mdx'),
    '@MARK@': _fx('Spells', 'ShadowCrossing', 'DeathMark.MDX'),
    '@SKULL@': _fx('Spells', 'ShadowCrossing', 'SkullBuff.mdx'),
    '@RAISE@': _fx('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl'),
    '@NECRO@': _fx('Spells', 'SummonSkeletons', 'NecroticBlast.mdx'),
    '@PORTAL@': _fx('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl'),
    '@DUMMY@': DUMMY, '@MISSILE@': MISSILE, '@MAGNI@': MAGNI,
}

GLOBALS = '''    // ---- Magni / Xal'atath (DD Universal Pack spells, rewritten)
    hashtable DX_HT = null
    group DX_Algid = null
'''

JASS = r'''//===========================================================================
//  Magni Bronzebeard and Xal'atath - spells from "DD Universal Pack v5.1c" by Dark_Dragon,
//  rewritten for 1.24 (the pack itself needs the 1.30 natives)
//===========================================================================
function DX_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function DX_InMap takes real x, real y returns boolean
    return x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
endfunction

function DX_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function DX_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

//---------------------------------------------------------------- Magni: Instinct Flash
function MG_FlashTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group hit = LoadGroupHandle(DX_HT, k, 1)
    local real vx = LoadReal(DX_HT, k, 2)
    local real vy = LoadReal(DX_HT, k, 3)
    local real dmg = LoadReal(DX_HT, k, 4)
    local integer n = LoadInteger(DX_HT, k, 5)
    local real x = GetUnitX(c) + vx
    local real y = GetUnitY(c) + vy
    local player p = GetOwningPlayer(c)
    local group g
    local unit u
    if n <= 0 or GetWidgetLife(c) <= 0.405 or not DX_InMap(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call SetUnitPathing(c, true)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        call SetUnitTimeScale(c, 1.0)
        call DestroyEffect(LoadEffectHandle(DX_HT, k, 6))
        call DestroyGroup(hit)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SetUnitX(c, x)
        call SetUnitY(c, y)
        call SaveInteger(DX_HT, k, 5, n - 1)
        if ModuloInteger(n, 3) == 0 then
            call DestroyEffect(AddSpecialEffect("@DUST@", x, y))
        endif
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, 135.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                call GroupAddUnit(hit, u)
                call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", u, "chest"))
                call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set t = null
    set c = null
    set hit = null
endfunction

function MG_Flash takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0M1')
    local real dx = GetSpellTargetX() - GetUnitX(c)
    local real dy = GetSpellTargetY() - GetUnitY(c)
    local real d = SquareRoot(dx * dx + dy * dy)
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real dmg = 175.0
    if lv == 2 then
        set dmg = 285.0
    elseif lv >= 3 then
        set dmg = 400.0
    endif
    if d < 1.0 then
        set d = 1.0
    endif
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, CreateGroup())
    call SaveReal(DX_HT, k, 2, dx / d * 75.0)
    call SaveReal(DX_HT, k, 3, dy / d * 75.0)
    call SaveReal(DX_HT, k, 4, dmg)
    call SaveInteger(DX_HT, k, 5, R2I(d / 75.0))
    call SaveEffectHandle(DX_HT, k, 6, AddSpecialEffectTarget("@MOTION@", c, "origin"))
    call SetUnitPathing(c, false)
    call SetUnitFacing(c, Atan2(dy, dx) * bj_RADTODEG)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 1.5)
    call TimerStart(t, 0.03, true, function MG_FlashTick)
    set c = null
    set t = null
endfunction

//---------------------------------------------------------------- Magni: Nature Blessing
function MG_BlessTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit u = LoadUnitHandle(DX_HT, k, 0)
    local integer h = GetHandleId(u)
    local integer n = LoadInteger(DX_HT, h, 21) - 1
    local real life = GetWidgetLife(u)
    if n <= 0 or life <= 0.405 then
        call UnitRemoveAbility(u, 'A0M6')
        call DestroyEffect(LoadEffectHandle(DX_HT, h, 23))
        call RemoveSavedInteger(DX_HT, h, 21)
        call RemoveSavedReal(DX_HT, h, 22)
        call RemoveSavedHandle(DX_HT, h, 23)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SaveInteger(DX_HT, h, 21, n)
        call SetWidgetLife(u, life + (GetUnitState(u, UNIT_STATE_MAX_LIFE) - life) * LoadReal(DX_HT, h, 22))
    endif
    set t = null
    set u = null
endfunction

function MG_Bless takes unit u, integer lv returns nothing
    local integer h = GetHandleId(u)
    local timer t
    if LoadInteger(DX_HT, h, 21) > 0 then
        call SaveInteger(DX_HT, h, 21, 20)
        if lv > GetUnitAbilityLevel(u, 'A0M6') then
            call SetUnitAbilityLevel(u, 'A0M6', lv)
            call SaveReal(DX_HT, h, 22, (3.0 + 2.0 * lv) * 0.005)
        endif
        return
    endif
    call UnitAddAbility(u, 'A0M6')
    call SetUnitAbilityLevel(u, 'A0M6', lv)
    call SaveInteger(DX_HT, h, 21, 20)
    call SaveReal(DX_HT, h, 22, (3.0 + 2.0 * lv) * 0.005)
    call SaveEffectHandle(DX_HT, h, 23, AddSpecialEffectTarget("@SHIELD@", u, "origin"))
    set t = CreateTimer()
    call SaveUnitHandle(DX_HT, GetHandleId(t), 0, u)
    call TimerStart(t, 0.5, true, function MG_BlessTick)
    set t = null
endfunction

function MG_MissileTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group ms = LoadGroupHandle(DX_HT, k, 1)
    local integer n = LoadInteger(DX_HT, k, 2) + 1
    local integer lv = LoadInteger(DX_HT, k, 3)
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local group g = CreateGroup()
    local unit u
    call SaveInteger(DX_HT, k, 2, n)
    if n > 12 and n < 37 then
        call GroupAddGroup(ms, g)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if n == 13 then
                call SetUnitFlyHeight(u, 150.0, 200.0)
            endif
            call SetUnitX(u, GetUnitX(u) + (cx - GetUnitX(u)) / (37 - n))
            call SetUnitY(u, GetUnitY(u) + (cy - GetUnitY(u)) / (37 - n))
        endloop
    elseif n >= 37 then
        loop
            set u = FirstOfGroup(ms)
            exitwhen u == null
            call GroupRemoveUnit(ms, u)
            call RemoveUnit(u)
        endloop
        call DestroyGroup(ms)
        call DestroyEffect(AddSpecialEffect("@EXPLODE@", cx, cy))
        call GroupEnumUnitsInRange(g, cx, cy, 250.0 + 50.0 * lv, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                call MG_Bless(u, lv)
            endif
        endloop
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    set g = null
    set t = null
    set c = null
    set ms = null
endfunction

function MG_Blessing takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group ms = CreateGroup()
    local integer i = 0
    local real a
    local real r
    local real x
    local real y
    local unit m
    loop
        exitwhen i >= 12
        set a = GetRandomReal(0.0, 6.2832)
        set r = GetRandomReal(400.0, 600.0)
        set x = GetUnitX(c) + r * Cos(a)
        set y = GetUnitY(c) + r * Sin(a)
        if not DX_InMap(x, y) then
            set x = GetUnitX(c)
            set y = GetUnitY(c)
        endif
        set m = CreateUnit(GetOwningPlayer(c), '@MISSILE@', x, y, a * bj_RADTODEG + 180.0)
        call SetUnitFlyHeight(m, GetRandomReal(50.0, 250.0), 500.0)
        call GroupAddUnit(ms, m)
        set i = i + 1
    endloop
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, ms)
    call SaveInteger(DX_HT, k, 2, 0)
    call SaveInteger(DX_HT, k, 3, GetUnitAbilityLevel(c, 'A0M2'))
    call TimerStart(t, 0.03, true, function MG_MissileTick)
    set c = null
    set t = null
    set ms = null
    set m = null
endfunction

//---------------------------------------------------------------- Magni: Algid Aura (passive)
function MG_AlgidPulse takes unit h, integer lv returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(h)
    local real aoe = 600.0
    local real dmg = 15.0
    if lv == 2 then
        set aoe = 650.0
        set dmg = 25.0
    elseif lv >= 3 then
        set aoe = 725.0
        set dmg = 35.0
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), aoe, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
            call DestroyEffect(AddSpecialEffectTarget("@FROST@", u, "head"))
            call DX_Cast(p, u, 'A0M7', lv, "slow")
            call DX_Spell(h, u, dmg)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function MG_AlgidTick takes nothing returns nothing
    local group g = CreateGroup()
    local unit h
    local integer lv
    local real tm
    local real per
    call GroupAddGroup(DX_Algid, g)
    loop
        set h = FirstOfGroup(g)
        exitwhen h == null
        call GroupRemoveUnit(g, h)
        set lv = GetUnitAbilityLevel(h, 'A0M3')
        if GetWidgetLife(h) > 0.405 and lv > 0 then
            set tm = LoadReal(DX_HT, GetHandleId(h), 30) + 0.5
            set per = 5.0
            if lv >= 3 then
                set per = 4.0
            endif
            if tm >= per then
                set tm = 0.0
                call MG_AlgidPulse(h, lv)
            endif
            call SaveReal(DX_HT, GetHandleId(h), 30, tm)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function MG_Learn takes nothing returns nothing
    if GetLearnedSkill() == 'A0M3' then
        call GroupAddUnit(DX_Algid, GetTriggerUnit())
    endif
endfunction

//---------------------------------------------------------------- Magni: Electrolix Zap (ultimate)
function MG_Zap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real aoe = 650.0
    local group g = CreateGroup()
    local group z = CreateGroup()
    local unit u
    local effect bolt = null
    local lightning array ls
    local integer m = 0
    local integer i = 0
    local real r
    local real a
    local real dmg = 300.0
    call DestroyEffect(AddSpecialEffect("@GREAT@", x, y))
    call DestroyEffect(AddSpecialEffect("@HAMMER@", x, y))
    call TerrainDeformCrater(x, y, aoe, 200.0, 1000, false)
    loop
        exitwhen i >= 14
        set r = SquareRoot(GetRandomReal(0.0, aoe * aoe))
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(bolt)
        set bolt = AddSpecialEffect("@BOLT@", x + r * Cos(a), y + r * Sin(a))
        if i == 4 then
            call GroupEnumUnitsInRange(g, x, y, aoe, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and IsUnitVisible(u, p) then
                    call GroupAddUnit(z, u)
                    call DestroyEffect(AddSpecialEffectTarget("@ZAP@", u, "origin"))
                endif
            endloop
        elseif i == 8 then
            if CountUnitsInGroup(z) > 0 then
                set dmg = RMinBJ(2400.0 / CountUnitsInGroup(z), 300.0)
            endif
            loop
                set u = FirstOfGroup(z)
                exitwhen u == null
                call GroupRemoveUnit(z, u)
                if GetWidgetLife(u) > 0.405 then
                    set ls[m] = AddLightningEx("CLPB", true, GetUnitX(u) + GetRandomReal(-250.0, 250.0), GetUnitY(u) + GetRandomReal(-250.0, 250.0), 1000.0, GetUnitX(u), GetUnitY(u), 60.0)
                    set m = m + 1
                    call DestroyEffect(AddSpecialEffectTarget("@CLAP@", u, "origin"))
                    if dmg >= GetWidgetLife(u) and not IsUnitType(u, UNIT_TYPE_HERO) then
                        call SetUnitExploded(u, true)
                    endif
                    call DX_Spell(c, u, dmg)
                    if GetWidgetLife(u) > 0.405 then
                        call DX_Cast(p, u, 'Apg2', 1, "purge")
                    endif
                endif
            endloop
        elseif i == 11 then
            loop
                exitwhen m <= 0
                set m = m - 1
                call DestroyLightning(ls[m])
                set ls[m] = null
            endloop
        endif
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    loop
        exitwhen m <= 0
        set m = m - 1
        call DestroyLightning(ls[m])
        set ls[m] = null
    endloop
    call DestroyEffect(bolt)
    call DestroyGroup(g)
    call DestroyGroup(z)
    set g = null
    set z = null
    set bolt = null
    set c = null
endfunction

//---------------------------------------------------------------- dispatch
function DX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0M1' then
        call MG_Flash()
    elseif id == 'A0M2' then
        call MG_Blessing()
    elseif id == 'A0M4' then
        call MG_Zap()
    endif
endfunction

function DX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger l = CreateTrigger()
    local integer i = 0
    set DX_HT = InitHashtable()
    set DX_Algid = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function DX_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(l, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(l, function MG_Learn)
    call TimerStart(CreateTimer(), 0.5, true, function MG_AlgidTick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@MAGNI@', 1)
        set i = i + 1
    endloop
    set t = null
    set l = null
endfunction

'''


def jass():
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, dd):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call DX_Init()\n', 1)
