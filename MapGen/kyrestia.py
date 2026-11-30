"""Kyrestia the Firstborne: a second custom tavern hero (an Archon), with 4 spells from Forbidden Spell Pack 2.5.

Sources (the user's own downloads, read as data only):
  model   "Kyrestia the Firstborne" by FerSZ (sponsored by Missing Shadowsong), Hive Workshop - War3 Classic style
  icon    "Prototype Kyrestia the Firstborne" icon set, Blizzard Entertainment art shared by Zenonoth (in the model's assets)
  spells  "Forbidden Spell Pack 2.5" by -Berz- (GUI): Hammers Wrath, Silent Shout, Blessed Hammer, Gods Blessing.
          Their abilities and dummy units are copied out of the pack's map (ids remapped).  The trigger code is
          rewritten with local variables: the pack keeps casters/targets in globals across waits, so two casts close
          together could leave a unit paused forever, and its hammer dummy is handed to Player 5.

Same interface as lichking.py: load(), w3a_entries(ky), units(ky), files(ky), inject(script, ky).
"""
import os
import re

from mpq import MPQ

MODEL_DIR = os.environ.get('MAPGEN_KYRESTIA', r'E:\War3\Model\Kyrestia the Firstborne')
PACK_MAP = os.environ.get('MAPGEN_FSPACK', r'E:\War3\Model\Forbidden Spell Pack 2.5\Forbidden Spell Pack 2.5.w3x')
MODEL_FILE = 'KyrestiaByFerSZ.mdx'
ICON_DIR = os.path.join('assets', 'Prototype Kyrestia the Firstborne')

HERO = 'H0KY'
HERO_NAME = 'Kyrestia'
MODEL_PATH = 'war3mapImported\\Kyrestia.mdx'
ICON = 'ReplaceableTextures\\CommandButtons\\BTNProtoArchon.blp'
ICON_DIS = 'ReplaceableTextures\\CommandButtonsDisabled\\DISBTNProtoArchon.blp'
BS = chr(92) * 2

IDMAP = {
    'A016': 'A0K1',   # Hammers Wrath
    'A00Y': 'A0K2',   # Silent Shout (blink)
    'A00Z': 'A0K3',   #   silence, cast by a dummy
    'A012': 'A0K4',   # Blessed Hammer
    'A019': 'A0K5',   #   thunder clap, cast by dummies
    'A01H': 'A0K6',   # Gods Blessing (ultimate)
    'h000': 'h0K0',   # dummy caster
    'h008': 'h0K1',   # falling hammer
    'h00B': 'h0K2',   # blessed-hammer clap
}
# a normal hero, a little more intelligence than strength: Hammers Wrath scales with it
STATS = [('ustr', 0, 20), ('uagi', 0, 14), ('uint', 0, 21), ('ustp', 2, 2.3), ('uagp', 2, 1.5), ('uinp', 2, 2.6),
         ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 2)]

# (id, button x, hotkey, name, icon, mana per level, cooldown per level, learn text, per-level text)
SPELLS = [
    ('A0K1', 0, 'Q', 'Hammers Wrath', 'BTNDivineIntervention', [90, 90, 90], [8, 8, 8],
     'Calls a holy hammer down from the sky onto an enemy.',
     'Calls a holy hammer down from the sky. The target is stunned for 0.8 seconds while it falls, then takes damage '
     'equal to %d x Kyrestia\'s intelligence.|n|n|cffffcc00Cooldown:|r 8 seconds.', [4, 8, 12]),
    ('A0K2', 1, 'W', 'Silent Shout', 'BTNSilence', [75, 75, 75], [12, 10, 8],
     'Kyrestia flies to the target point; the shock of her arrival silences nearby enemies.',
     'Kyrestia flies to the target point (range %d). The shock of her arrival silences enemies around her for %d seconds.'
     '|n|n|cffffcc00Cooldown:|r %d seconds.', [(1000, 4, 12), (1100, 5, 10), (1200, 6, 8)]),
    ('A0K4', 2, 'E', 'Blessed Hammer', 'BTNThunderclap', [90, 90, 90], [10, 10, 10],
     'Drives a blessed rift toward the target point.',
     'Drives a blessed rift toward the target point. Ten claps along the line each deal %d damage and slow enemies by 50%% '
     'for 3 seconds.|n|n|cffffcc00Cooldown:|r 10 seconds.', [60, 100, 140]),
    ('A0K6', 3, 'R', 'Gods Blessing', 'BTNHolyBolt', [120], [45],
     'The gods bless Kyrestia: she heals, sheds negative effects and heals allies around her. Sometimes the blessing makes '
     'her invulnerable.',
     'Kyrestia heals 400 hit points and loses all negative buffs; allies within 400 heal 90 hit points. 50%% chance that she '
     'is also fully healed and becomes invulnerable for 7 seconds.|n|n|cffffcc00Cooldown:|r %d seconds.', [45]),
]


def load():
    need = [os.path.join(MODEL_DIR, MODEL_FILE), PACK_MAP,
            os.path.join(MODEL_DIR, ICON_DIR, 'BTNProtoArchon.blp'), os.path.join(MODEL_DIR, ICON_DIR, 'DISBTNProtoArchon.blp')]
    if not all(os.path.isfile(p) for p in need):
        return None
    q = MPQ(PACK_MAP)
    ky = {n: q.read(n) for n in ('war3map.w3a', 'war3map.w3u', 'war3map.wts')}
    if any(v is None for v in ky.values()):
        return None
    wts = ky['war3map.wts'].decode('utf-8', 'replace')
    ky['strings'] = {int(m.group(1)): m.group(2) for m in
                     re.finditer(r'STRING (\d+)\s*(?://[^\n]*\n)?\s*\{\r?\n(.*?)\r?\n\}', wts, re.S)}
    with open(os.path.join(MODEL_DIR, MODEL_FILE), 'rb') as fh:
        ky['model'] = fh.read()
    return ky if ky['model'][:4] == b'MDLX' else None


def _remap(v, ky=None):
    if isinstance(v, str):
        if v.startswith('TRIGSTR_') and ky:
            v = ky['strings'].get(int(v[8:]), '').replace('\r\n', '|n').replace('\n', '|n')
        v = ','.join(IDMAP.get(p, p) for p in v.split(',')).encode('latin1', 'replace').decode('latin1')
    return v


def w3a_entries(ky):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        typ = abilities.TYPE.get(m['type'], 3)
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, typ, lvl if has_lv else 0, int(m.get('data') or 0), val)

    spells = {s[0]: s for s in SPELLS}
    out = []
    for base, new, mods in abilities.parse(ky['war3map.w3a'])[1]:
        if new not in IDMAP:
            continue
        nid = IDMAP[new]
        ms = [(f, t, l, d, _remap(v, ky)) for (f, t, l, d, v) in mods]
        if nid in spells:
            _, x, key, name, icon, mana, cd, learn, text, args = spells[nid]
            levels = len(mana)
            drop = {'anam', 'atp1', 'aub1', 'aret', 'arut', 'ahky', 'arhk', 'abpx', 'abpy', 'arpx', 'arpy',
                    'aart', 'arar', 'acdn', 'amcs', 'alev', 'arlv'}
            ms = [m for m in ms if m[0] not in drop]
            art = 'ReplaceableTextures\\CommandButtons\\%s.blp' % icon
            ms += [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                   F('aart', art), F('arar', art), F('alev', levels),
                   F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)), F('arut', learn)]
            if levels == 1:
                ms.append(F('arlv', 6))                       # ultimate: hero level 6
            for lv in range(1, levels + 1):
                a = args[lv - 1]
                ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv),
                       F('aub1', text % (a if isinstance(a, tuple) else (a,)), lv),
                       F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
        out.append((base, nid, ms))
    assert sorted(e[1] for e in out) == sorted(v for v in IDMAP.values() if v.startswith('A')), out
    return out


def units(ky):
    """[3 dummies, hero] as w3u custom entries"""
    import objects
    v, tabs = objects.parse(ky['war3map.w3u'])
    out = []
    for base, new, mods in tabs[1]:
        new = new.decode('latin1')
        if new in IDMAP:
            out.append((base, IDMAP[new], [(f, t, _remap(val, ky)) for (f, t, val) in mods]))
    names = ', '.join(s[3] for s in SPELLS[:3]) + ' and ' + SPELLS[3][3] + ' (ultimate)'
    out.append(('Hpal', HERO, [
        ('unam', 3, 'Archon'), ('upro', 3, HERO_NAME),
        ('utip', 3, 'Hire |cffffd700Kyrestia the Firstborne|r'),
        ('utub', 3, 'Kyrestia the Firstborne, Archon of the ascended. A melee hero whose holy power grows with her '
                    'intelligence.|n|nSpells (Forbidden Spell Pack by -Berz-): ' + names + '.|n|n|cffffcc00Attacks land units.|r'),
        ('umdl', 3, MODEL_PATH[:-4] + '.mdl'), ('usca', 1, 1.0), ('ussc', 1, 1.6),
        ('uico', 3, ICON), ('ussi', 3, ICON),
        ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'),
        ('usnd', 3, 'Jaina'), ('urac', 3, 'human'), ('ufoo', 0, 5),
        ('ubpx', 0, 2), ('ubpy', 0, 0),                     # tavern: next to the Lich King (3,0)
    ] + STATS))
    assert sorted(e[1] for e in out) == sorted([v for v in IDMAP.values() if not v.startswith('A')] + [HERO])
    return out


def files(ky):
    out = {MODEL_PATH: ky['model']}
    for arc, fn in ((ICON, 'BTNProtoArchon.blp'), (ICON_DIS, 'DISBTNProtoArchon.blp')):
        with open(os.path.join(MODEL_DIR, ICON_DIR, fn), 'rb') as fh:
            out[arc] = fh.read()
    return out


def _fx(*parts):
    return BS.join(parts)


JASS = '''//===========================================================================
//  Kyrestia the Firstborne - spells from "Forbidden Spell Pack 2.5" by -Berz- (rewritten with locals)
//===========================================================================
function KY_HammersWrath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local real dmg = 4.0 * GetUnitAbilityLevel(c, 'A0K1') * GetHeroInt(c, true)
    local unit h = CreateUnit(GetOwningPlayer(c), 'h0K1', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(h, 'BTLF', 0.85)
    call SetUnitVertexColor(h, 255, 255, 0, 76)
    call SetUnitFlyHeight(h, 75.0, 800.0)
    call SetUnitFacingTimed(h, 180.0, 0.20)
    call PauseUnit(t, true)
    call DestroyEffect(AddSpecialEffect("@REVIVE@", GetUnitX(t), GetUnitY(t)))
    call TriggerSleepAction(0.80)
    call PauseUnit(t, false)
    if GetWidgetLife(t) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("@HOLY@", t, "origin"))
        call UnitDamageTarget(c, t, dmg, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set c = null
    set t = null
    set h = null
endfunction

function KY_SilentShout takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0K2')
    local unit d
    call TriggerSleepAction(0.0)
    set d = CreateUnit(GetOwningPlayer(c), 'h0K0', GetUnitX(c), GetUnitY(c), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, 'A0K3')
    call SetUnitAbilityLevel(d, 'A0K3', lv)
    call IssuePointOrder(d, "silence", GetUnitX(c), GetUnitY(c))
    set c = null
    set d = null
endfunction

function KY_BlessedHammer takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0K4')
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local real a = Atan2(GetSpellTargetY() - y0, GetSpellTargetX() - x0)
    local integer k = 1
    local real x
    local real y
    local unit d
    call SetUnitFacing(c, a * bj_RADTODEG)
    loop
        exitwhen k > 10
        call TriggerSleepAction(0.0)
        set x = x0 + 100.0 * k * Cos(a)
        set y = y0 + 100.0 * k * Sin(a)
        set d = CreateUnit(p, 'h0K2', x, y, 0.0)
        call UnitApplyTimedLife(d, 'BTLF', 1.0)
        call UnitAddAbility(d, 'A0K5')
        call SetUnitAbilityLevel(d, 'A0K5', lv)
        call IssueImmediateOrder(d, "thunderclap")
        call DestroyEffect(AddSpecialEffect("@BLINK@", x, y))
        set k = k + 1
    endloop
    set c = null
    set d = null
endfunction

function KY_GodsBlessing takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local boolean holy = GetRandomInt(1, 100) <= 50
    local effect e = null
    local group g = CreateGroup()
    local unit u
    if holy then
        call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
        call SetUnitInvulnerable(c, true)
        set e = AddSpecialEffectTarget("@SHIELD@", c, "origin")
        call DestroyEffect(AddSpecialEffectTarget("@HOLY@", c, "origin"))
    endif
    call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_LIFE) + 400.0)
    call UnitRemoveBuffs(c, false, true)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 400.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != c and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(c)) then
            call SetUnitState(u, UNIT_STATE_LIFE, GetUnitState(u, UNIT_STATE_LIFE) + 90.0)
            call DestroyEffect(AddSpecialEffectTarget("@FAERIE@", u, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("@GOLD@", u, "chest"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if holy then
        call TriggerSleepAction(7.0)
        call SetUnitInvulnerable(c, false)
        call DestroyEffect(e)
    endif
    set c = null
    set e = null
endfunction

function KY_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0K1' then
        call KY_HammersWrath()
    elseif id == 'A0K2' then
        call KY_SilentShout()
    elseif id == 'A0K4' then
        call KY_BlessedHammer()
    elseif id == 'A0K6' then
        call KY_GodsBlessing()
    endif
endfunction

function KY_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KY_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''


def jass():
    s = JASS
    for k, v in {'@REVIVE@': _fx('Abilities', 'Spells', 'Human', 'ReviveHuman', 'ReviveHuman.mdl'),
                 '@HOLY@': _fx('Abilities', 'Spells', 'Human', 'HolyBolt', 'HolyBoltSpecialArt.mdl'),
                 '@BLINK@': _fx('Abilities', 'Spells', 'NightElf', 'Blink', 'BlinkCaster.mdl'),
                 '@SHIELD@': _fx('Abilities', 'Spells', 'Human', 'DivineShield', 'DivineShieldTarget.mdl'),
                 '@FAERIE@': _fx('Abilities', 'Weapons', 'FaerieDragonMissile', 'FaerieDragonMissile.mdl'),
                 '@GOLD@': _fx('Abilities', 'Spells', 'Other', 'Transmute', 'GoldBottleMissile.mdl'),
                 '@HERO@': HERO}.items():
        s = s.replace(k, v)
    return s


def inject(script, ky):
    assert script.count('    call InitBlizzard()\n') == 1
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call KY_Init()\n', 1)
