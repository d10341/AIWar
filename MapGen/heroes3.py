"""Drakuru, the Night Elf Blademistress and Zarah'Shar: three more custom heroes for the Hall of Legends.

Models (the user's own downloads, read as data only):
  Drakuru - Troll overlord        Pierziz (concept BaiyuGalan); TrollSoul.mdx from the same download
  Night Elf Blademistress         Nyctaeus & Greedy Procrastinator (may only be shared inside a map)
  Zarah'Shar                      Ustanak

Spells: standard Warcraft III hero abilities where one fits (their numbers are Blizzard's, already balanced) plus
spells from the packs the user gave earlier, rewritten for 1.24 with local variables:
  Drakuru (strength, melee)        Q Soul Swarm (Carrion Swarm firing troll souls)  W Horn of Zul'Drak (war horn)
                                   E Soul Hunger (vampiric aura)                    R Drakkari Uprising (animate dead)
  Blademistress (agility, melee)   Q Slash Strike (DD Universal Pack)                W Fan of Moonblades (fan of knives)
                                   E Lunar Reflexes (evasion)                       R Moonblade Storm (bladestorm)
  Zarah'Shar (intelligence, ranged) Q Bite of Death  W Nether Chains  E Nether Pulse  R Unholy Execution
                                   (all four from Forbidden Spell Pack 2.5)
"""
import os

from mpq import MPQ

DRAKURU_DIR = os.environ.get('MAPGEN_DRAKURU', r'E:\War3\Model\Drakuru - Troll overlord')
BLADE_DIR = os.environ.get('MAPGEN_BLADEMISTRESS', r'E:\War3\Model\Night Elf Blademistress')
ZARAH_DIR = os.environ.get('MAPGEN_ZARAHSHAR', r'E:\War3\Model\ZarahShar')
DD_PACK = os.environ.get('MAPGEN_DDPACK', r'E:\War3\Model\DD Universal Pack v5.1c\DD Universal Pack v5.1c.w3x')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

DRAKURU, BLADE, ZARAH = 'H0DK', 'H0BM', 'H0ZS'
HEROES = [(DRAKURU, 'Drakuru'), (BLADE, 'Blademistress'), (ZARAH, "Zarah'Shar")]
DUMMY = 'h0N0'

OWN_FILES = {
    'war3mapImported\\Drakuru.mdx': (DRAKURU_DIR, os.path.join('Drakuru No Troll Souls', 'Drakuru.mdx')),
    'Textures\\Drakuru.blp': (DRAKURU_DIR, os.path.join('Drakuru No Troll Souls', 'Drakuru.blp')),
    'war3mapImported\\TrollSoul.mdx': (DRAKURU_DIR, 'TrollSoul.mdx'),
    'war3mapImported\\Blademistress.mdx': (BLADE_DIR, 'BlademistressNE2.mdx'),
    'NEBlademistressClassic.blp': (BLADE_DIR, 'NEBlademistressClassic.blp'),
    'NEBlademistressClassicGlo.blp': (BLADE_DIR, 'NEBlademistressClassicGlo.blp'),
    'war3mapImported\\ZarahShar.mdx': (ZARAH_DIR, "Zarah'Shar.mdx"),
}
PACK_FILES = ['war3mapImported\\instantdummy.mdx', P + 'BTN_CR_Amultsrtike.tga', PD + 'DISBTN_CR_Amultsrtike.tga',
              B1.join(('Spells', 'ShadowCrossing', 'DarkPillar.mdx'))]

# (id, base, button x, hotkey, name, icon, levels, mana/level or None, cooldown/level or None, learn, text, args,
#  {field: [value per level]})  - None keeps the base ability's value
SPELLS = {
    DRAKURU: [
        ('A0T1', 'AUcs', 0, 'Q', 'Soul Swarm', P + 'BTNCarrionSwarm.blp', 3, None, None,
         'Drakuru releases the enslaved souls of fallen trolls in a wave.',
         'Releases a wave of enslaved troll souls that deals %d damage to each enemy in a line (%d at most in total).'
         '|n|n|cffffcc00Cooldown:|r 10 seconds.', [(75, 300), (125, 600), (200, 1000)],
         {'amat': ['war3mapImported\\TrollSoul.mdl'] * 3}),
        ('A0T2', 'Aroa', 1, 'W', "Horn of Zul'Drak", P + 'BTNBattleRoar.blp', 3, [100, 100, 100], [35, 35, 35],
         'Drakuru blows the war horn of Zul\'Drak, driving nearby allies into a frenzy.',
         'Drakuru blows the war horn of Zul\'Drak: allies within 700 deal %d%% more damage for 20 seconds.'
         '|n|n|cffffcc00Cooldown:|r 35 seconds.', [15, 25, 35],
         {'Roa1': [0.15, 0.25, 0.35], 'adur': [20.0] * 3, 'ahdu': [20.0] * 3, 'aare': [700.0] * 3}),
        ('A0T3', 'AUav', 2, 'E', 'Soul Hunger', (PP + 'PASBTNVampiricAura.blp', P + 'BTNVampiricAura.blp'), 3, None, None,
         'Melee allies near Drakuru tear the life out of their victims.',
         'Nearby friendly melee units regain %d%% of the damage they deal as hit points.', [15, 30, 45], {}),
        ('A0T4', 'AUan', 3, 'R', 'Drakkari Uprising', P + 'BTNAnimateDead.blp', 1, None, None,
         'Drakuru raises the fallen as his Drakkari slaves.',
         'Raises 6 nearby corpses to fight for Drakuru for 40 seconds. The raised are invulnerable.'
         '|n|n|cffffcc00Cooldown:|r 180 seconds.', [None], {}),
    ],
    BLADE: [
        ('A0B1', 'AUfn', 0, 'Q', 'Slash Strike', P + 'BTN_CR_Amultsrtike.tga', 3, [100, 110, 125], [10, 10, 10],
         'The Blademistress dashes to an enemy, slashing everything on her way.',
         'Dashes to the target enemy. Every enemy ground unit on the way takes %d damage; the target is slashed twice '
         '(%d damage).|n|n|cffffcc00Cooldown:|r 10 seconds.', [(60, 120), (100, 200), (140, 280)],
         {'Ufn1': [0.0] * 3, 'Ufn2': [0.0] * 3, 'aare': [1.0] * 3, 'aran': [600.0] * 3, 'adur': [0.01] * 3,
          'ahdu': [0.01] * 3, 'atar': ['enemies,ground,neutral,organic,mechanical'] * 3}),
        ('A0B2', 'AEfk', 1, 'W', 'Fan of Moonblades', P + 'BTNFanOfKnives.blp', 3, None, None,
         'Throws a ring of moon-silvered blades around her.',
         'Throws a ring of blades that deals %d damage to each nearby enemy (%d at most in total).'
         '|n|n|cffffcc00Cooldown:|r 9 seconds.', [(75, 300), (125, 625), (190, 950)], {}),
        ('A0B3', 'AEev', 2, 'E', 'Lunar Reflexes', (PP + 'PASBTNEvasion.blp', P + 'BTNEvasion.blp'), 3, None, None,
         'Years of temple dances let her slip past blows.',
         'Gives a %d%% chance to avoid an attack.', [10, 20, 30], {}),
        ('A0B4', 'AOww', 3, 'R', 'Moonblade Storm', P + 'BTNWhirlwind.blp', 1, None, None,
         'The Blademistress becomes a whirlwind of blades.',
         'Becomes a whirlwind of blades for 5 seconds: immune to magic, dealing 110 damage per second to nearby '
         'enemy ground units.|n|n|cffffcc00Cooldown:|r 180 seconds.', [None], {}),
    ],
    ZARAH: [
        ('A0Z1', 'AUfn', 0, 'Q', 'Bite of Death', P + 'BTNDeathCoil.blp', 3, [90, 100, 110], [8, 8, 8],
         'Bites an enemy with dark magic, draining its life and armor.',
         'Bites an enemy with dark magic: deals %d damage, heals Zarah\'Shar by the damage dealt and lowers the target\'s '
         'armor by %d for 8 seconds.|n|n|cffffcc00Cooldown:|r 8 seconds.', [(75, 3), (150, 4), (225, 5)],
         {'Ufn1': [0.0] * 3, 'Ufn2': [0.0] * 3, 'aare': [1.0] * 3, 'aran': [600.0] * 3, 'adur': [0.01] * 3,
          'ahdu': [0.01] * 3, 'atar': ['enemies,ground,air,neutral,organic,mechanical'] * 3}),
        ('A0Z2', 'AUcs', 1, 'W', 'Nether Chains', P + 'BTNDevourMagic.blp', 3, [120, 135, 150], [15, 15, 15],
         'Opens a rift to the Nether that lashes out at nearby enemies.',
         'Opens a rift to the Nether for 6 seconds. Every second it lashes %s within 450 for %d damage.'
         '|n|n|cffffcc00Cooldown:|r 15 seconds.', [('1 random enemy', 35), ('2 random enemies', 45), ('3 random enemies', 55)],
         {'Ucs1': [0.0] * 3, 'Ucs2': [0.0] * 3, 'Ucs4': [1.0] * 3, 'aare': [1.0] * 3, 'aran': [700.0] * 3,
          'amat': [''] * 3}),
        ('A0Z3', 'AHtc', 2, 'E', 'Nether Pulse', P + 'BTNManaBurn.blp', 3, [100, 100, 100], [12, 12, 12],
         'A pulse of nether energy that burns life and mana.',
         'Enemies within 350 take %d damage and lose %d mana.|n|n|cffffcc00Cooldown:|r 12 seconds.',
         [(50, 50), (90, 90), (130, 130)],
         {'Htc1': [0.0] * 3, 'Htc3': [0.0] * 3, 'Htc4': [0.0] * 3, 'aare': [350.0] * 3, 'adur': [0.01] * 3,
          'ahdu': [0.01] * 3}),
        ('A0Z4', 'AHtb', 3, 'R', 'Unholy Execution', P + 'BTNDeathPact.blp', 1, [175], [120],
         'Zarah\'Shar trades his own life for an enemy\'s.',
         'Zarah\'Shar sacrifices 15%% of his current life to deal 300 damage to an enemy. If that leaves the target below '
         '20%% of its maximum life, it dies instantly.|n|n|cffffcc00Cooldown:|r 120 seconds.', [None],
         {'Htb1': [0.0], 'aran': [600.0], 'adur': [0.01], 'ahdu': [0.01], 'amat': [''], 'amsp': [5000],
          'atar': ['enemies,ground,air,neutral,organic,mechanical']}),   # Storm Bolt base: Q is the Frost Nova one
    ],
}
# armor reduction cast by a dummy for Bite of Death
NEW_ABILITIES = [
    ('A0Z5', 'Afae', 'Bite of Death (armor)', 3, {'Fae1': [3, 4, 5], 'adur': [8.0] * 3, 'ahdu': [8.0] * 3,
                                                   'amcs': [0] * 3, 'aran': [2000.0] * 3, 'acdn': [0.0] * 3}),
]
# (base, class name, proper name, model, icon, scale, stats, extra, blurb)
HERO_DATA = {
    DRAKURU: ('Otch', 'Troll Overlord', 'Drakuru', 'war3mapImported\\Drakuru.mdl', P + 'BTNIceTrollShaman.blp', 1.0,
              [('ustr', 0, 25), ('uagi', 0, 12), ('uint', 0, 15), ('ustp', 2, 3.0), ('uagp', 2, 1.3), ('uinp', 2, 1.5),
               ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 1)],
              [('ubpx', 0, 0), ('ubpy', 0, 1), ('urac', 3, 'orc'), ('usnd', 3, 'HeroShadowHunter')],
              'Drakuru, overlord of the Drakkari trolls. A melee hero who drives his allies into battle and raises the '
              'fallen as slaves.'),
    BLADE: ('Ewar', 'Blademistress', 'Anayel Lunarblade', 'war3mapImported\\Blademistress.mdl', P + 'BTNHeroWarden.blp',
            1.0, [('ustr', 0, 18), ('uagi', 0, 21), ('uint', 0, 14), ('ustp', 2, 2.0), ('uagp', 2, 2.3), ('uinp', 2, 1.6),
                  ('upra', 3, 'AGI'), ('ua1b', 0, 0), ('udef', 0, 0)],
            [('ubpx', 0, 1), ('ubpy', 0, 1), ('urac', 3, 'nightelf')],
            'Anayel Lunarblade, Blademistress of the Temple of Elune. A swift melee hero with twin moon blades.'),
    ZARAH: ('Ulic', 'Nether Warlock', "Zarah'Shar", 'war3mapImported\\ZarahShar.mdl', P + 'BTNSkeletalOrcChampion.blp',
            1.0, [('ustr', 0, 18), ('uagi', 0, 13), ('uint', 0, 21), ('ustp', 2, 2.1), ('uagp', 2, 1.3), ('uinp', 2, 3.0),
                  ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 1)],
            [('ubpx', 0, 2), ('ubpy', 0, 1), ('urac', 3, 'undead'),
             ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'NecromancerMissile', 'NecromancerMissile.mdl')))],
            "Zarah'Shar, an undead orc warlock bound to the Nether. A ranged caster who trades life for power."),
}


def load():
    need = [os.path.join(d, f) for d, f in OWN_FILES.values()] + [DD_PACK]
    if not all(os.path.isfile(p) for p in need):
        return None
    q = MPQ(DD_PACK)
    h3 = {n: q.read(n) for n in PACK_FILES}
    if any(v is None for v in h3.values()):
        return None
    for arc, (d, f) in OWN_FILES.items():
        with open(os.path.join(d, f), 'rb') as fh:
            h3[arc] = fh.read()
    if any(h3[a][:4] != b'MDLX' for a in OWN_FILES if a.endswith('.mdx')):
        return None
    return h3


def w3a_entries(h3=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    out = []
    for hid, spells in SPELLS.items():
        for (nid, base, x, key, name, art, levels, mana, cd, learn, text, args, fields) in spells:
            art, rart = art if isinstance(art, tuple) else (art, art)
            ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                  F('aart', art), F('arar', rart), F('alev', levels), F('aher', 1),
                  F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)), F('arut', learn)]
            if levels == 1:
                ms.append(F('arlv', 6))
            else:
                ms += [F('arlv', 1), F('alsk', 2)]
            for lv in range(1, levels + 1):
                a = args[lv - 1]
                tip = text if a is None else text % (a if isinstance(a, tuple) else (a,))
                ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv), F('aub1', tip, lv)]
                if mana:
                    ms.append(F('amcs', mana[lv - 1], lv))
                if cd:
                    ms.append(F('acdn', float(cd[lv - 1]), lv))
                for fid, vals in fields.items():
                    if lv == 1 or int(meta[fid].get('repeat') or 0) > 0:
                        ms.append(F(fid, vals[lv - 1], lv))
            out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            for lv, v in enumerate(vals, 1):
                ms.append(F(fid, v, lv))
        out.append((base, nid, ms))
    return out


def units(h3=None):
    out = [('hfoo', DUMMY, [
        ('unam', 3, 'Dummy (H3)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
        ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
        ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0), ('umvr', 2, 3.0),
        ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)])]
    for hid, (base, cls, proper, model, icon, scale, stats, extra, blurb) in HERO_DATA.items():
        sp = SPELLS[hid]
        names = ', '.join(s[4] for s in sp[:3]) + ' and ' + sp[3][4] + ' (ultimate)'
        out.append((base, hid, [
            ('unam', 3, cls), ('upro', 3, proper), ('utip', 3, 'Hire |cffffcc00%s|r' % proper),
            ('utub', 3, blurb + '|n|nSpells: ' + names + '.'),
            ('umdl', 3, model), ('usca', 1, scale), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in sp)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5),
        ] + stats + extra))
    return out


def files(h3):
    return {n: h3[n] for n in PACK_FILES + list(OWN_FILES)}


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@BLINK@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl'),
    '@MIRROR@': _fx('Abilities', 'Spells', 'Orc', 'MirrorImage', 'MirrorImageCaster.mdl'),
    '@BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'BloodElfSpellThiefBlood.mdl'),
    '@COIL@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    '@VAMP@': _fx('Abilities', 'Spells', 'Undead', 'VampiricAura', 'VampiricAuraTarget.mdl'),
    '@RIFT@': _fx('Spells', 'ShadowCrossing', 'DarkPillar.mdx'),
    '@BURN@': _fx('Abilities', 'Spells', 'NightElf', 'ManaBurn', 'ManaBurnTarget.mdl'),
    '@PULSE@': _fx('Abilities', 'Spells', 'Human', 'Feedback', 'SpellBreakerAttack.mdl'),
    '@PACT@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
    '@DISSIPATE@': _fx('Objects', 'Spawnmodels', 'Undead', 'UndeadDissipate', 'UndeadDissipate.mdl'),
    '@DUMMY@': DUMMY, '@DRAKURU@': DRAKURU, '@BLADE@': BLADE, '@ZARAH@': ZARAH,
}

GLOBALS = '''    // ---- Drakuru / Blademistress / Zarah'Shar
    hashtable H3_HT = null
'''

JASS = r'''//===========================================================================
//  Blademistress and Zarah'Shar spells (Slash Strike from DD Universal Pack, the rest from
//  Forbidden Spell Pack 2.5), rewritten for 1.24 with local variables
//===========================================================================
function H3_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H3_InMap takes real x, real y returns boolean
    return x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
endfunction

function H3_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

//---------------------------------------------------------------- Blademistress: Slash Strike
function BM_SlashTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(H3_HT, k, 0)
    local unit v = LoadUnitHandle(H3_HT, k, 1)
    local group hit = LoadGroupHandle(H3_HT, k, 2)
    local real dmg = LoadReal(H3_HT, k, 3)
    local integer n = LoadInteger(H3_HT, k, 4) + 1
    local player p = GetOwningPlayer(c)
    local real dx = GetUnitX(v) - GetUnitX(c)
    local real dy = GetUnitY(v) - GetUnitY(c)
    local real d = SquareRoot(dx * dx + dy * dy)
    local real x
    local real y
    local group g
    local unit u
    call SaveInteger(H3_HT, k, 4, n)
    if d <= 90.0 or n > 40 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405 then
        if d <= 90.0 and GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("@MIRROR@", c, "origin"))
            call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call IssueTargetOrder(c, "attack", v)
        endif
        call SetUnitPathing(c, true)
        call SetUnitTimeScale(c, 1.0)
        call DestroyGroup(hit)
        call FlushChildHashtable(H3_HT, k)
        call DestroyTimer(t)
    else
        set x = GetUnitX(c) + dx / d * 60.0
        set y = GetUnitY(c) + dy / d * 60.0
        if H3_InMap(x, y) then
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
        call SetUnitFacing(c, Atan2(dy, dx) * bj_RADTODEG)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, 120.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if u != v and H3_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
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
    set v = null
    set hit = null
endfunction

function BM_Slash takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local integer lv = GetUnitAbilityLevel(c, 'A0B1')
    call SaveUnitHandle(H3_HT, k, 0, c)
    call SaveUnitHandle(H3_HT, k, 1, v)
    call SaveGroupHandle(H3_HT, k, 2, CreateGroup())
    call SaveReal(H3_HT, k, 3, 20.0 + 40.0 * lv)
    call SaveInteger(H3_HT, k, 4, 0)
    call DestroyEffect(AddSpecialEffect("@BLINK@", GetUnitX(c), GetUnitY(c)))
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 2.0)
    call TimerStart(t, 0.03, true, function BM_SlashTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Bite of Death
function ZS_Bite takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z1')
    local real before = GetWidgetLife(v)
    local real dealt
    local unit d = CreateUnit(GetOwningPlayer(c), '@DUMMY@', GetUnitX(v), GetUnitY(v), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, 'A0Z5')
    call SetUnitAbilityLevel(d, 'A0Z5', lv)
    call IssueTargetOrder(d, "faeriefire", v)
    call DestroyEffect(AddSpecialEffectTarget("@COIL@", v, "origin"))
    call H3_Spell(c, v, 75.0 * lv)
    set dealt = before - RMaxBJ(GetWidgetLife(v), 0.0)
    if dealt > 0.0 then
        call SetWidgetLife(c, GetWidgetLife(c) + dealt)
        call DestroyEffect(AddSpecialEffectTarget("@VAMP@", c, "origin"))
    endif
    set c = null
    set v = null
    set d = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Nether Chains
function ZS_Chains takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z2')
    local integer n = 0
    local integer i
    local unit u
    local group g = CreateGroup()
    local group pick = CreateGroup()
    local player p = GetOwningPlayer(c)
    local lightning array ls
    local integer m
    loop
        exitwhen n >= 6 or GetWidgetLife(c) <= 0.405
        call DestroyEffect(AddSpecialEffect("@RIFT@", x, y))
        call GroupEnumUnitsInRange(g, x, y, 450.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if H3_Ok(u, p) then
                call GroupAddUnit(pick, u)
            endif
        endloop
        set i = 0
        set m = 0
        loop
            exitwhen i >= lv
            set u = GroupPickRandomUnit(pick)
            exitwhen u == null
            call GroupRemoveUnit(pick, u)
            set ls[m] = AddLightningEx("AFOD", true, x, y, 120.0, GetUnitX(u), GetUnitY(u), 60.0)
            set m = m + 1
            call DestroyEffect(AddSpecialEffectTarget("@COIL@", u, "chest"))
            call H3_Spell(c, u, 25.0 + 10.0 * lv)
            set i = i + 1
        endloop
        call GroupClear(pick)
        call TriggerSleepAction(0.35)
        loop
            exitwhen m <= 0
            set m = m - 1
            call DestroyLightning(ls[m])
            set ls[m] = null
        endloop
        call TriggerSleepAction(0.65)
        set n = n + 1
    endloop
    call DestroyGroup(g)
    call DestroyGroup(pick)
    set g = null
    set pick = null
    set c = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Nether Pulse
function ZS_Pulse takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z3')
    local real amt = 10.0 + 40.0 * lv
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    call DestroyEffect(AddSpecialEffectTarget("@PULSE@", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 350.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H3_Ok(u, p) then
            call DestroyEffect(AddSpecialEffectTarget("@BURN@", u, "overhead"))
            call SetUnitState(u, UNIT_STATE_MANA, RMaxBJ(0.0, GetUnitState(u, UNIT_STATE_MANA) - amt))
            call H3_Spell(c, u, amt)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Unholy Execution (ultimate)
function ZS_Execute takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) * 0.85))
    call DestroyEffect(AddSpecialEffectTarget("@PACT@", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("@COIL@", v, "origin"))
    call H3_Spell(c, v, 300.0)
    if GetWidgetLife(v) > 0.405 and GetWidgetLife(v) < GetUnitState(v, UNIT_STATE_MAX_LIFE) * 0.2 then
        call DestroyEffect(AddSpecialEffectTarget("@DISSIPATE@", v, "origin"))
        call UnitDamageTarget(c, v, GetWidgetLife(v) + 1000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set c = null
    set v = null
endfunction

//---------------------------------------------------------------- dispatch
function H3_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0B1' then
        call BM_Slash()
    elseif id == 'A0Z1' then
        call ZS_Bite()
    elseif id == 'A0Z2' then
        call ZS_Chains()
    elseif id == 'A0Z3' then
        call ZS_Pulse()
    elseif id == 'A0Z4' then
        call ZS_Execute()
    endif
endfunction

function H3_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H3_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H3_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@DRAKURU@', 1)
        call SetPlayerTechMaxAllowed(Player(i), '@BLADE@', 1)
        call SetPlayerTechMaxAllowed(Player(i), '@ZARAH@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''


def jass():
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, h3):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call H3_Init()\n', 1)


# ---------------------------------------------------------------- the Hall of Legends (sells every custom hero)
HALL = 'n0HL'


def hall_unit(heroes):
    return ('ntav', HALL, [
        ('unam', 3, 'Hall of Legends'), ('utip', 3, 'Hall of Legends'), ('useu', 3, ','.join(heroes)),
        ('ides', 3, 'Hire legendary heroes.'), ('uclr', 0, 255), ('uclg', 0, 200), ('uclb', 0, 120), ('usca', 1, 1.1),
    ])
