"""Dark Ranger Anya, Gathios the Shatterer and Lady Malande: three more heroes for the Hall of Legends II.

Models (the user's own downloads, read as data only; full detail, single-player maps):
  Dark Ranger Anya          Sarsaparilla, Blizzard Entertainment
  Gathios the Shatterer     Sarsaparilla, Blizzard Entertainment
  Lady Malande              Sarsaparilla, Blizzard Entertainment
No icons come with them: built-in icons are used (Banshee Ranger, Hero Paladin, Sorceress).

Spells - Blizzard abilities with their own numbers where they fit, the rest written for 1.24 (local variables, the
"Multi Shot" idea from the Forbidden Spell Pack).  One hero never has two abilities on the same base (shared orders).
  Anya     (AGI, ranged)  Q Multi Shot  W Black Arrow  E Silence  R Rain of Black Arrows
  Gathios  (STR, melee)   Q Hammer of Justice  W Consecration  E Retribution Aura  R Shattering Leap
  Malande  (INT, ranged)  Q Divine Wrath  W Circle of Healing  E Reflective Shield  R Light's Judgement
"""
import os

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
DD_PACK = os.environ.get('MAPGEN_DDPACK', os.path.join(M, 'DD Universal Pack v5.1c', 'DD Universal Pack v5.1c.w3x'))
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

ANYA, GATHIOS, MALANDE = 'H0AY', 'H0GA', 'H0MA'
HEROES = [(ANYA, 'Anya'), (GATHIOS, 'Gathios'), (MALANDE, 'Malande')]
DUMMY = 'h0I0'
SHIELD_BUFF = 'B0M1'

_A = os.path.join(M, 'Dark Ranger Anya')
_G = os.path.join(M, 'Gathios the Shatterer')
_L = os.path.join(M, 'Lady Malande')
OWN_FILES = {
    'war3mapImported\\DarkRangerAnya.mdx': os.path.join(_A, 'Dark Ranger Anya.mdx'),
    'war3mapImported\\Gathios.mdx': os.path.join(_G, 'Gathios the Shatterer_2.mdx'),
    'war3mapImported\\LadyMalande.mdx': os.path.join(_L, 'Lady Malande.mdx'),
}
for _k in range(1, 12):                       # the models want their textures at the archive root
    OWN_FILES['Enya_%d.blp' % _k] = os.path.join(_A, 'Enya_%d.blp' % _k)
for _k in range(1, 11):
    OWN_FILES['Gathios%d.blp' % _k] = os.path.join(_G, 'Gathios%d.blp' % _k)
OWN_FILES['hair00_04_hd.blp'] = os.path.join(_G, 'hair00_04_hd.blp')
for _k in range(1, 7):
    OWN_FILES['LadyMalande%d.blp' % _k] = os.path.join(_L, 'LadyMalande%d.blp' % _k)
PACK_FILES = ['war3mapImported\\instantdummy.mdx']

ZN = {'Ufn1': 0.0, 'Ufn2': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01}      # Frost Nova with no effect: unit target
ZT = {'Htc1': 0.0, 'Htc3': 0.0, 'Htc4': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}   # no target
ZC = {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs4': 1.0, 'aare': 1.0, 'amat': ''}            # Carrion Swarm with no effect: point
UNIT_TARGET = 'enemies,ground,neutral,organic,mechanical'
ARROW = B1.join(('Abilities', 'Weapons', 'Arrow', 'ArrowMissile.mdl'))
BLACK_ARROW = B1.join(('Abilities', 'Spells', 'Other', 'BlackArrow', 'BlackArrowMissile.mdl'))
# (id, base, slot, hotkey, name, icon (None = the base ability's own; (icon, learn icon) for passives), levels,
#  mana, cooldown, tips or None, fields)
SPELLS = {
    ANYA: [
        ('A0A1', 'AUcs', 0, 'Q', 'Multi Shot', P + 'BTNImprovedBows.blp', 3, [90] * 3, [10] * 3,
         ['Anya looses five shadow arrows at once: up to 5 enemies in front of her (within 800 of her, toward the target '
          'point) each take %d damage.|n|n|cffffcc00Cooldown:|r 10 seconds.' % d for d in (70, 115, 160)],
         dict(ZC, aran=800.0)),
        ('A0A2', 'ANba', 1, 'W', 'Black Arrow', None, 3, None, None, None, {}),
        ('A0A3', 'ANsi', 2, 'E', 'Silence', None, 3, None, None, None, {}),
        ('A0A4', 'ANcl', 3, 'R', 'Rain of Black Arrows', P + 'BTNTheBlackArrow.blp', 1, [150], [120],
         ['Black arrows rain on the target area for 4 seconds: 8 volleys, each dealing 50 damage to the enemies within '
          '350.|n|n|cffffcc00Cooldown:|r 120 seconds.'],
         {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'rainoffire', 'aare': 350.0, 'aran': 800.0}),
    ],
    GATHIOS: [
        ('A0C1', 'AHtb', 0, 'Q', 'Hammer of Justice', P + 'BTNHammer.blp', 3, None, None, None, {}),
        ('A0C2', 'AHtc', 1, 'W', 'Consecration', P + 'BTNHolyBolt.blp', 3, [90] * 3, [14] * 3,
         ['Consecrates the ground under Gathios for 8 seconds: enemies within 300 of that spot take %d damage per '
          'second.|n|n|cffffcc00Cooldown:|r 14 seconds.' % d for d in (15, 25, 35)], dict(ZT)),
        ('A0C3', 'AEah', 2, 'E', 'Retribution Aura', None, 3, None, None, None, {}),
        ('A0C4', 'AUcs', 3, 'R', 'Shattering Leap', P + 'BTNSeaGiantWarStomp.blp', 1, [150], [90],
         ['Gathios leaps to the target point and shatters the ground: 300 damage and a 2 second stun to enemies within '
          '300.|n|n|cffffcc00Cooldown:|r 90 seconds.'], dict(ZC, aran=700.0)),
    ],
    MALANDE: [
        ('A0D1', 'AUfn', 0, 'Q', 'Divine Wrath', P + 'BTNHolyBolt.blp', 3, [100] * 3, [9] * 3,
         ['Holy fire strikes an enemy: %d damage at once, then %d damage per second for 4 seconds.'
          '|n|n|cffffcc00Cooldown:|r 9 seconds.' % a for a in ((60, 15), (110, 25), (160, 35))],
         dict(ZN, aran=700.0, atar=UNIT_TARGET + ',air')),
        ('A0D2', 'AHtc', 1, 'W', 'Circle of Healing', P + 'BTNHeal.blp', 3, [110] * 3, [12] * 3,
         ['Heals Malande and every friendly unit within 450 for %d hit points.|n|n|cffffcc00Cooldown:|r 12 seconds.'
          % d for d in (90, 150, 210)], dict(ZT)),
        ('A0D3', 'AUfu', 2, 'E', 'Reflective Shield', P + 'BTNManaShield.blp', 3, None, None,
         ['Wraps a friendly unit in a shield of light for 45 seconds: +%d armor, and its melee attackers are slowed.'
          % d for d in (3, 5, 7)], {'abuf': SHIELD_BUFF}),
        ('A0D4', 'AUcs', 3, 'R', "Light's Judgement", P + 'BTNResurrection.blp', 1, [150], [100],
         ['After 1.5 seconds a pillar of light strikes the target area: 350 damage to enemies and 350 hit points '
          'restored to friendly units within 350.|n|n|cffffcc00Cooldown:|r 100 seconds.'], dict(ZC, aran=800.0)),
    ],
}
NEW_ABILITIES = [   # (id, base, name, levels, {field: [per level] or value})
    ('A0A5', 'AEsh', 'Multi Shot (arrow)', 1, {'Esh1': [0.0], 'Esh2': [0.0], 'Esh3': [0.0], 'Esh5': [0.0], 'adur': [0.01],
                                                'ahdu': [0.01], 'amcs': [0], 'acdn': [0.0], 'aran': [2000.0],
                                                'amat': ARROW, 'amsp': 1500}),
    ('A0A6', 'ANcs', 'Rain of Black Arrows (volley)', 1, {'Ncs1': [0.0], 'Ncs3': [10], 'Ncs4': [0.0], 'aare': [350.0],
                                                          'amcs': [0], 'acdn': [0.0], 'aran': [3000.0],
                                                          'amat': BLACK_ARROW, 'amsp': 900, 'amac': 0.35}),
    ('A0C5', 'AHtb', 'Shattering Leap (stun)', 1, {'Htb1': [0.0], 'adur': [2.0], 'ahdu': [2.0], 'amcs': [0],
                                                   'acdn': [0.0], 'aran': [2000.0], 'amat': '', 'amsp': 5000}),
]
NEW_BUFFS = [('BUfa', SHIELD_BUFF, [
    ('fnam', 3, 'Reflective Shield'), ('ftip', 3, 'Reflective Shield'),
    ('fube', 3, 'This unit is shielded by holy light: more armor, and melee attackers are slowed.'),
    ('fart', 3, P + 'BTNManaShield.blp'),
    ('ftat', 3, B1.join(('Abilities', 'Spells', 'Human', 'ManaShield', 'ManaShieldCaster.mdl'))), ('fta0', 3, 'origin'),
    ('fsat', 3, B1.join(('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'))), ('fspt', 3, 'chest')])]
# (base, class, proper, model, icon, scale, stats, extra, blurb, hall button)
HERO_DATA = {
    ANYA: ('Nbrn', 'Dark Ranger', 'Anya', 'war3mapImported\\DarkRangerAnya.mdl', P + 'BTNBansheeRanger.blp', 0.7,
           [('ustr', 0, 17), ('uagi', 0, 21), ('uint', 0, 16), ('ustp', 2, 1.9), ('uagp', 2, 2.4), ('uinp', 2, 1.7),
            ('upra', 3, 'AGI'), ('ua1b', 0, 0), ('udef', 0, 0)], [('urac', 3, 'undead')],
           'Anya, a dark ranger of the Forsaken. A ranged hero who fills the sky with black arrows.', (2, 1)),
    GATHIOS: ('Hpal', 'Illidari Council', 'Gathios the Shatterer', 'war3mapImported\\Gathios.mdl', P + 'BTNHeroPaladin.blp',
              0.7, [('ustr', 0, 24), ('uagi', 0, 13), ('uint', 0, 16), ('ustp', 2, 2.8), ('uagp', 2, 1.4),
                    ('uinp', 2, 1.8), ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 2)], [('urac', 3, 'human')],
              'Gathios the Shatterer, blood elf paladin of the Illidari Council. A melee hero who stuns, consecrates '
              'and leaps into battle.', (3, 1)),
    MALANDE: ('Hamg', 'Illidari Council', 'Lady Malande', 'war3mapImported\\LadyMalande.mdl', P + 'BTNSorceress.blp', 0.75,
              [('ustr', 0, 16), ('uagi', 0, 14), ('uint', 0, 22), ('ustp', 2, 1.8), ('uagp', 2, 1.4), ('uinp', 2, 3.1),
               ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 0)],
              [('urac', 3, 'human'), ('usnd', 3, 'Sorceress'),
               ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'PriestMissile', 'PriestMissile.mdl')))],
              'Lady Malande, blood elf priestess of the Illidari Council. A ranged caster who smites, shields and heals.',
              (0, 2)),
}
ANIM_NEEDS = {'war3mapImported\\Gathios.mdx': ('Attack Slam 2', 'Spell Slam 2'),
              'war3mapImported\\DarkRangerAnya.mdx': ('Spell throw 1',),
              'war3mapImported\\LadyMalande.mdx': ('Spell Channel Throw 1',)}
INT_TYPES = ('channelType', 'channelFlags', 'silenceFlags', 'morphFlags', 'attackBits', 'bool', 'int')   # enums kept as int


def seq_names(data):
    import struct
    pos = 4
    while pos + 8 <= len(data):
        tag, size = data[pos:pos + 4], struct.unpack_from('<I', data, pos + 4)[0]
        if tag == b'SEQS':
            body = data[pos + 8:pos + 8 + size]
            return [body[i:i + 80].split(b'\0')[0].decode('latin1') for i in range(0, size, 132)]
        pos += 8 + size
    return []


def load():
    if not all(os.path.isfile(p) for p in list(OWN_FILES.values()) + [DD_PACK]):
        return None
    from mpq import MPQ
    q = MPQ(DD_PACK)
    out = {n: q.read(n) for n in PACK_FILES}
    if any(v is None for v in out.values()):
        return None
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    if any(out[a][:4] != b'MDLX' for a in out if a.endswith('.mdx')):
        return None
    anim = {}
    for arc, names in ANIM_NEEDS.items():
        seqs = [s.lower() for s in seq_names(out[arc])]
        for n in names:
            anim[n] = seqs.index(n.lower()) if n.lower() in seqs else -1
    out['__anim__'] = anim
    return out


def w3a_entries(h7=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        typ = 0 if m['type'] in INT_TYPES else abilities.TYPE.get(m['type'], 3)
        return (fid, typ, lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for hid, spells in SPELLS.items():
        for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in spells:
            ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                  F('alev', levels), F('aher', 1),
                  F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
            if art:
                art, rart = art if isinstance(art, tuple) else (art, art)
                ms += [F('aart', art), F('arar', rart)]
            if tips:
                ms.append(F('arut', tips[0].split('|n')[0]))
            ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
            for fid, v in fields.items():
                if not leveled(fid):
                    ms.append(F(fid, v))
            for lv in range(1, levels + 1):
                ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
                if tips:
                    ms.append(F('aub1', tips[lv - 1], lv))
                if mana:
                    ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
                for fid, v in fields.items():
                    if leveled(fid):
                        ms.append(F(fid, v, lv))
            out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            if not leveled(fid):
                ms.append(F(fid, vals))
            else:
                ms += [F(fid, v, lv) for lv, v in enumerate(vals, 1)]
        out.append((base, nid, ms))
    return out


def w3h_entries(h7=None):
    return list(NEW_BUFFS)


def units(h7=None):
    out = [('hfoo', DUMMY, [
        ('unam', 3, 'Dummy (H7)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
        ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
        ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0), ('umvr', 2, 3.0),
        ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)])]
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
    return out


def files(h7):
    return {k: v for k, v in h7.items() if not k.startswith('__')}


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@SHADOW@': _fx('Abilities', 'Spells', 'Other', 'BlackArrow', 'BlackArrowMissile.mdl'),
    '@HOLY@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
    '@HEAL@': _fx('Abilities', 'Spells', 'Items', 'AIhe', 'AIheTarget.mdl'),
    '@PILLAR@': _fx('Abilities', 'Spells', 'Human', 'Resurrect', 'ResurrectCaster.mdl'),
    '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
    '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
    '@DUST@': _fx('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
    '@WRATH@': _fx('Abilities', 'Spells', 'Human', 'InnerFire', 'InnerFireTarget.mdl'),
    '@DUMMY@': DUMMY,
}

JASS = r'''//===========================================================================
//  Hall of Legends II heroes: Anya, Gathios, Malande
//===========================================================================
function H7_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H7_Ally takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H7_Dummy takes player p, real x, real y, real face, integer abil returns unit
    local unit d = CreateUnit(p, '@DUMMY@', x, y, face)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

// damage (and an optional stun) to the enemies in a circle; heal > 0 also heals the friendly units there
function H7_Area takes unit c, real x, real y, real r, real dmg, boolean stun, real heal returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if dmg > 0.0 and H7_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if stun and GetWidgetLife(u) > 0.405 then
                call IssueTargetOrder(H7_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0C5'), "thunderbolt", u)
            endif
        elseif heal > 0.0 and H7_Ally(u, p) then
            call SetWidgetLife(u, GetWidgetLife(u) + heal)
            call DestroyEffect(AddSpecialEffectTarget("@HEAL@", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- Anya
function AY_Multi takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real dmg = 25.0 + 45.0 * GetUnitAbilityLevel(c, 'A0A1')
    local real f = Atan2(GetSpellTargetY() - GetUnitY(c), GetSpellTargetX() - GetUnitX(c))
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    if @A_THROW@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_THROW@)
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 800.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or n >= 5
        call GroupRemoveUnit(g, u)
        if H7_Ok(u, p) and IsUnitVisible(u, p) and Cos(Atan2(GetUnitY(u) - GetUnitY(c), GetUnitX(u) - GetUnitX(c)) - f) >= 0.64 then
            call IssueTargetOrder(H7_Dummy(p, GetUnitX(c), GetUnitY(c), f * bj_RADTODEG, 'A0A5'), "shadowstrike", u)
            call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

function AY_Rain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer i = 0
    loop
        exitwhen i >= 8
        call IssuePointOrder(H7_Dummy(p, GetUnitX(c), GetUnitY(c), 0.0, 'A0A6'), "clusterrockets", x, y)
        call TriggerSleepAction(0.5)
        call DestroyEffect(AddSpecialEffect("@SHADOW@", x + GetRandomReal(-200.0, 200.0), y + GetRandomReal(-200.0, 200.0)))
        call H7_Area(c, x, y, 350.0, 50.0 + SS_Bonus(c, 0.25), false, 0.0)
        set i = i + 1
    endloop
    set c = null
endfunction

//---------------------------------------------------------------- Gathios
function GT_Consecrate takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real dps = 5.0 + 10.0 * GetUnitAbilityLevel(c, 'A0C2')
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer i = 0
    local integer k
    local real a
    loop
        exitwhen i >= 16
        set k = 0
        loop
            exitwhen k >= 3
            set a = GetRandomReal(0.0, 6.2832)
            call DestroyEffect(AddSpecialEffect("@HOLY@", x + GetRandomReal(0.0, 280.0) * Cos(a), y + GetRandomReal(0.0, 280.0) * Sin(a)))
            set k = k + 1
        endloop
        call H7_Area(c, x, y, 300.0, dps * 0.5 + SS_Bonus(c, 0.0625), false, 0.0)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
endfunction

function GT_LeapTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(H7_HT, k, 0)
    local integer n = LoadInteger(H7_HT, k, 1) + 1
    local real sx = LoadReal(H7_HT, k, 2)
    local real sy = LoadReal(H7_HT, k, 3)
    local real tx = LoadReal(H7_HT, k, 4)
    local real ty = LoadReal(H7_HT, k, 5)
    local real f = n / 20.0
    if GetWidgetLife(c) > 0.405 then
        call SetUnitX(c, sx + (tx - sx) * f)
        call SetUnitY(c, sy + (ty - sy) * f)
        call SetUnitFlyHeight(c, 1000.0 * f * (1.0 - f), 0.0)
    endif
    if n >= 20 or GetWidgetLife(c) <= 0.405 then
        call SetUnitFlyHeight(c, 0.0, 0.0)
        call SetUnitPathing(c, true)
        call PauseUnit(c, false)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        if GetWidgetLife(c) > 0.405 then
            if @A_LAND@ >= 0 then
                call SetUnitAnimationByIndex(c, @A_LAND@)
            endif
            call DestroyEffect(AddSpecialEffect("@CLAP@", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("@STOMP@", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("@DUST@", GetUnitX(c), GetUnitY(c)))
            call TerrainDeformCrater(GetUnitX(c), GetUnitY(c), 300.0, 50.0, 500, false)
            call H7_Area(c, GetUnitX(c), GetUnitY(c), 300.0, 300.0 + SS_Bonus(c, 2.0), true, 0.0)
        endif
        call FlushChildHashtable(H7_HT, k)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(H7_HT, k, 1, n)
    endif
    set t = null
    set c = null
endfunction

function GT_Leap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    call SaveUnitHandle(H7_HT, k, 0, c)
    call SaveInteger(H7_HT, k, 1, 0)
    call SaveReal(H7_HT, k, 2, GetUnitX(c))
    call SaveReal(H7_HT, k, 3, GetUnitY(c))
    call SaveReal(H7_HT, k, 4, GetSpellTargetX())
    call SaveReal(H7_HT, k, 5, GetSpellTargetY())
    call UnitAddAbility(c, 'Amrf')
    call UnitRemoveAbility(c, 'Amrf')
    call SetUnitPathing(c, false)
    call PauseUnit(c, true)
    if @A_LEAP@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_LEAP@)
    endif
    call TimerStart(t, 0.03, true, function GT_LeapTick)
    set t = null
    set c = null
endfunction

//---------------------------------------------------------------- Malande
function ML_Wrath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0D1')
    local integer i = 0
    call DestroyEffect(AddSpecialEffectTarget("@HOLY@", v, "origin"))
    call UnitDamageTarget(c, v, 10.0 + 50.0 * lv + SS_Bonus(c, 0.6), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    loop
        exitwhen i >= 4 or GetWidgetLife(v) <= 0.405
        call TriggerSleepAction(1.0)
        if GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("@WRATH@", v, "overhead"))
            call UnitDamageTarget(c, v, 5.0 + 10.0 * lv + SS_Bonus(c, 0.1), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        set i = i + 1
    endloop
    set c = null
    set v = null
endfunction

function ML_Circle takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if @A_CHANNEL@ >= 0 then
        call SetUnitAnimationByIndex(c, @A_CHANNEL@)
    endif
    call DestroyEffect(AddSpecialEffectTarget("@HOLY@", c, "origin"))
    call H7_Area(c, GetUnitX(c), GetUnitY(c), 450.0, 0.0, false, 30.0 + 60.0 * GetUnitAbilityLevel(c, 'A0D2') + SS_Bonus(c, 1.0))
    set c = null
endfunction

function ML_Judgement takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer k = 0
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("@HOLY@", x + 330.0 * Cos(k * 0.7854), y + 330.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.5)
    call DestroyEffect(AddSpecialEffect("@PILLAR@", x, y))
    call DestroyEffect(AddSpecialEffect("@CLAP@", x, y))
    call H7_Area(c, x, y, 350.0, 350.0 + SS_Bonus(c, 2.0), false, 350.0 + SS_Bonus(c, 2.0))
    set c = null
endfunction

//---------------------------------------------------------------- dispatch
function H7_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0A1' then
        call AY_Multi()
    elseif id == 'A0A4' then
        call AY_Rain()
    elseif id == 'A0C2' then
        call GT_Consecrate()
    elseif id == 'A0C4' then
        call GT_Leap()
    elseif id == 'A0D1' then
        call ML_Wrath()
    elseif id == 'A0D2' then
        call ML_Circle()
    elseif id == 'A0D4' then
        call ML_Judgement()
    endif
endfunction

function H7_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H7_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H7_OnSpell)
    loop
        exitwhen i > 11
@LIMITS@        set i = i + 1
    endloop
    set t = null
endfunction

'''

GLOBALS = '''    // ---- Hall of Legends II heroes (Anya, Gathios, Malande)
    hashtable H7_HT = null
'''


def jass(h7):
    anim = h7['__anim__']
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    s = s.replace('@A_THROW@', str(anim['Spell throw 1'])).replace('@A_LEAP@', str(anim['Attack Slam 2']))
    s = s.replace('@A_LAND@', str(anim['Spell Slam 2'])).replace('@A_CHANNEL@', str(anim['Spell Channel Throw 1']))
    s = s.replace('@LIMITS@', ''.join("        call SetPlayerTechMaxAllowed(Player(i), '%s', 1)\n" % h for h, _ in HEROES))
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h7):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass(h7) + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call H7_Init()\n', 1)
