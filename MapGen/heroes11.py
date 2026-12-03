"""Winter Mage: a frost caster for the Hall of Legends II (button (3, 2), the last free slot).

Model: "Winter Mage" 2.0 by Jab1z, with its own attack missile (WinterMissile) - the user's own download, read as data
only.  MDX 800 using only textures shipped with the game (~0.6 MB).  No icon comes with it: the built-in Jaina icon.

Spells (every one ice and snow); one hero never has two abilities on the same base:
  Q Glacial Nova     Frost Nova (Blizzard numbers)
  W Winter Storm     Blizzard (Blizzard numbers)
  E Ice Armor        Frost Armor (Blizzard numbers, autocast)
  R Freezing Field   ultimate, written for 1.24: for 6 seconds, every half second a frost nova bursts on a random
                     enemy within 600 of her (70 damage in 200, slowing); she can keep moving and casting
"""
import os

MODEL_DIR = os.environ.get('MAPGEN_WINTERMAGE', r'E:\War3\Model\Winter Mage')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
HERO, DUMMY = 'H0WM', 'h1W0'
HEROES = [(HERO, 'Winter Mage')]
MODEL = 'war3mapImported\\WinterMage.mdx'
MISSILE = 'war3mapImported\\WinterMissile.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, 'WinterMage2.0.mdx'), MISSILE: os.path.join(MODEL_DIR, 'WinterMissile.mdx')}
ZT = {'Htc1': 0.0, 'Htc3': 0.0, 'Htc4': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}   # no target
# (id, base, slot, hotkey, name, icon or None, levels, mana, cooldown, tips, fields)
SPELLS = [
    ('A1W1', 'AUfn', 0, 'Q', 'Glacial Nova', None, 3, None, None, None, {}),
    ('A1W2', 'AHbz', 1, 'W', 'Winter Storm', None, 3, None, None, None, {}),
    ('A1W3', 'AUfu', 2, 'E', 'Ice Armor', None, 3, None, None, None, {}),
    ('A1W4', 'AHtc', 3, 'R', 'Freezing Field', P + 'BTNFreezingBreath.blp', 1, [175], [120],
     ['For 6 seconds, every half second a frost nova bursts on a random enemy within 600 of the Winter Mage: 70 damage '
      'to enemies within 200, which are slowed. She can keep moving and casting.|n|n|cffffcc00Cooldown:|r 120 seconds.'],
     dict(ZT)),
]
NEW_ABILITIES = [('A1W5', 'AUfn', 'Freezing Field (nova)', {'Ufn1': 70.0, 'Ufn2': 0.0, 'aare': 200.0, 'adur': 2.0,
                                                            'ahdu': 1.0, 'amcs': 0, 'acdn': 0.0, 'aran': 2000.0})]
STATS = [('ustr', 0, 16), ('uagi', 0, 15), ('uint', 0, 22), ('ustp', 2, 1.8), ('uagp', 2, 1.5), ('uinp', 2, 3.1),
         ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 0)]


def load():
    if not all(os.path.isfile(p) for p in OWN_FILES.values()):
        return None
    out = {}
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    return out if all(v[:4] == b'MDLX' and v[8:12] == b'\x04\x00\x00\x00' for v in out.values()) else None


def w3a_entries(h11=None):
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
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('aher', 1), F('alev', levels), F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
        if art:
            ms += [F('aart', art), F('arar', art)]
        if tips:
            ms.append(F('arut', tips[0].split('|n')[0]))
        if levels == 1:
            ms.append(F('arlv', 6))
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
    for nid, base, name, fields in NEW_ABILITIES:
        out.append((base, nid, [F('anam', name), F('alev', 1), F('aher', 0)] + [F(f, v, 1) for f, v in fields.items()]))
    return out


def units(h11=None):
    icon = P + 'BTNJaina.blp'
    return [
        ('hfoo', DUMMY, [
            ('unam', 3, 'Dummy (Winter Mage)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
            ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
            ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0),
            ('umvr', 2, 3.0), ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)]),
        ('Hjai', HERO, [
            ('unam', 3, 'Winter Mage'), ('upro', 3, 'Winter Mage'), ('utip', 3, 'Hire the |cffffcc00Winter Mage|r'),
            ('utub', 3, 'A sorceress of endless winter. A ranged caster who freezes, slows and buries her enemies in '
                        'snow.|n|nSpells: Glacial Nova, Winter Storm, Ice Armor and Freezing Field (ultimate).'),
            ('umdl', 3, MODEL[:-4] + '.mdl'), ('ua1m', 3, MISSILE[:-4] + '.mdl'), ('usca', 1, 1.0),
            ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'human'),
            ('ubpx', 0, 3), ('ubpy', 0, 2),
        ] + STATS)]


def files(h11):
    return dict(h11)


JASS = r'''//===========================================================================
//  Winter Mage: Freezing Field
//===========================================================================
function WM_Field takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    local unit pick
    local unit d
    local integer i = 0
    local integer n
    loop
        exitwhen i >= 12 or GetWidgetLife(c) <= 0.405
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 600.0, null)
        set pick = null
        set n = 0
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and IsUnitVisible(u, p) then
                set n = n + 1
                if GetRandomInt(1, n) == 1 then
                    set pick = u
                endif
            endif
        endloop
        if pick != null then
            set d = CreateUnit(p, '@DUMMY@', GetUnitX(pick), GetUnitY(pick), 0.0)
            call UnitApplyTimedLife(d, 'BTLF', 2.0)
            call UnitAddAbility(d, 'A1W5')
            call BlzSetAbilityRealLevelField(BlzGetUnitAbility(d, 'A1W5'), ABILITY_RLF_AREA_OF_EFFECT_DAMAGE, 0, BlzGetAbilityRealLevelField(BlzGetUnitAbility(d, 'A1W5'), ABILITY_RLF_AREA_OF_EFFECT_DAMAGE, 0) + SS_Bonus(c, 0.1667))
            call IssueTargetOrder(d, "frostnova", pick)
        else
            call DestroyEffect(AddSpecialEffect("@SNOW@", GetUnitX(c) + GetRandomReal(-500.0, 500.0), GetUnitY(c) + GetRandomReal(-500.0, 500.0)))
        endif
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set pick = null
    set d = null
endfunction

function WM_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A1W4' then
        call WM_Field()
    endif
endfunction

function WM_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function WM_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''


def jass():
    s = (JASS.replace('@DUMMY@', DUMMY).replace('@HERO@', HERO)
         .replace('@SNOW@', BS.join(('Abilities', 'Spells', 'Undead', 'FrostNova', 'FrostNovaTarget.mdl'))))
    assert '@' not in s
    return s


def inject(script, h11):
    assert script.count('    call InitBlizzard()\n') == 1
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call WM_Init()\n', 1)
