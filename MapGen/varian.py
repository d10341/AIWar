"""King Varian Wrynn: a custom hero for the Hall of Legends with four spells from Forbidden Spell Pack 2.5.

Model: "HotS King Varian Wrynn + alts" (Blizzard Entertainment's Heroes of the Storm model, shared on Hive Workshop),
the user's own download - read as data only.  The model has three stances selected by animation tags: Protection
(default, sword and shield), Arms ("upgrade one") and Fury ("upgrade two", twin blades).

Spells (Forbidden Spell Pack 2.5 by -Berz-, rewritten for 1.24 with local variables), matching Varian's own kit:
  Q Charge                (pack: Double Edge)  he and the target crash together; stun and two shockwaves
  W Heroic Strike         (pack: Heroic Strike) a ground-shaking blow, +50% on a stunned or slowed target
  E Blade Fury            (pack: Blade Fury)    passive: flashes to an attacker, strikes, returns; attack speed
  R Twin Blades of Fury   (pack: Quick Blades)  ultimate: Fury stance, 10 rapid slashes, then 20 s of fury
"""
import os

from mpq import MPQ

MODEL_DIR = os.environ.get('MAPGEN_VARIAN', r'E:\War3\Model\HotS King Varian Wrynn  alts')
DD_PACK = os.environ.get('MAPGEN_DDPACK', r'E:\War3\Model\DD Universal Pack v5.1c\DD Universal Pack v5.1c.w3x')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1

HERO = 'H0VW'
HEROES = [(HERO, 'Varian')]
DUMMY = 'h0V0'
OWN_FILES = {
    'war3mapImported\\Varian.mdx': os.path.join('King Varian Wrynn', 'Varian1b.mdx'),
    'units\\HotS\\Varian\\Varian.blp': os.path.join('King Varian Wrynn', 'Varian.blp'),   # the model wants it here
}
PACK_FILES = ['war3mapImported\\instantdummy.mdx']

ZERO_NOVA = {'Ufn1': 0.0, 'Ufn2': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01}
# Storm Bolt / Firebolt with no effect: one hero never gets two abilities on the same base (shared order id)
ZERO_BOLT = {'Htb1': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'amat': '', 'amsp': 5000}
# (id, base, slot, hotkey, name, icon, levels, mana, cooldown, learn, text, args, fields {field: value or [per level]})
SPELLS = [
    ('A0V1', 'AUfn', 0, 'Q', 'Charge', P + 'BTNKnight.blp', 3, [100] * 3, [10] * 3,
     'Varian and an enemy crash into each other.',
     'Varian and the target enemy rush at each other and crash halfway: the target takes %d damage and is stunned for '
     '%s seconds, and the impact sends two shockwaves sideways (%d damage each).|n|n|cffffcc00Cooldown:|r 10 seconds.',
     [(100, '1', 90), (175, '1.25', 160), (250, '1.5', 240)],
     dict(ZERO_NOVA, aran=800.0, atar='enemies,ground,neutral,organic,mechanical')),
    ('A0V2', 'AHtb', 1, 'W', 'Heroic Strike', P + 'BTNThoriumMelee.blp', 3, [75] * 3, [6] * 3,
     'A blow that shakes the ground.',
     'Smashes an enemy for %d damage plus Varian\'s strength, cracking the ground. Stunned or slowed targets take 50%% '
     'more.|n|n|cffffcc00Cooldown:|r 6 seconds.', [100, 190, 280],
     dict(ZERO_BOLT, aran=150.0, atar='enemies,ground,neutral,organic,mechanical')),
    ('A0V3', 'AEev', 2, 'E', 'Blade Fury', P + 'BTNDefend.blp', 3, None, None,
     'Varian answers every blow.',
     'When Varian is attacked, %d%% chance to flash to the attacker, strike it for %d damage and return (at most once '
     'every 2 seconds). Also grants %d%% attack speed.', [(20, 60, 15), (25, 110, 20), (30, 160, 25)],
     {'Eev1': 0.0}),
    ('A0V4', 'ANfb', 3, 'R', 'Twin Blades of Fury', P + 'BTNArcaniteMelee.blp', 1, [150], [120],
     'Varian draws both blades and becomes a storm of steel.',
     'Varian switches to his twin-blade Fury stance, stuns an enemy and slashes it 10 times in a blur (70 damage each), '
     'then keeps fighting in Fury for 20 seconds with 50%% more attack speed.|n|n|cffffcc00Cooldown:|r 120 seconds.',
     [None], dict(ZERO_BOLT, aran=250.0, atar='enemies,ground,air,neutral,organic,mechanical')),
]
# helpers cast by dummies / added by triggers: (id, base, name, levels, {field: [value per level]})
NEW_ABILITIES = [
    ('A0V5', 'AHtb', 'Charge stun (dummy)', 4, {'Htb1': [0.0] * 4, 'adur': [1.0, 1.25, 1.5, 1.6], 'ahdu': [1.0, 1.25, 1.5, 1.6],
                                                 'amcs': [0] * 4, 'acdn': [0.0] * 4, 'aran': [2000.0] * 4,
                                                 'amat': [''], 'amsp': [5000]}),
    ('A0V6', 'AOsh', 'Charge shockwave (dummy)', 3, {'Osh1': [90.0, 160.0, 240.0], 'Osh3': [600.0] * 3, 'amcs': [0] * 3,
                                                      'acdn': [0.0] * 3, 'aran': [2000.0] * 3}),
    ('A0V7', 'AIsx', 'Blade Fury (attack speed)', 3, {'Isx1': [0.15, 0.20, 0.25]}),
    ('A0V8', 'AIsx', 'Fury (attack speed)', 1, {'Isx1': [0.50]}),
]
# 2026-12-03, user: Varian a little stronger (was 24/14/16, +2.8/1.6/1.6 per level, armor 2)
# 2026-12-05, user: Varian the armoured king next to the other leaders (Nazgrim same body + Rage, Azshara ranged):
# armor 4 -> 9 (L1 13.8, L20 ~24 with the attribute points)
STATS = [('ustr', 0, 27), ('uagi', 0, 16), ('uint', 0, 18), ('ustp', 2, 3.2), ('uagp', 2, 1.8), ('uinp', 2, 1.8),
         ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 9)]


def load():
    need = [os.path.join(MODEL_DIR, f) for f in OWN_FILES.values()] + [DD_PACK]
    if not all(os.path.isfile(p) for p in need):
        return None
    vr = {n: MPQ(DD_PACK).read(n) for n in PACK_FILES}
    if any(v is None for v in vr.values()):
        return None
    for arc, f in OWN_FILES.items():
        with open(os.path.join(MODEL_DIR, f), 'rb') as fh:
            vr[arc] = fh.read()
    return vr if vr['war3mapImported\\Varian.mdx'][:4] == b'MDLX' else None


def w3a_entries(vr=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for (nid, base, x, key, name, art, levels, mana, cd, learn, text, args, fields) in SPELLS:
        ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
              F('aart', art), F('arar', art), F('alev', levels), F('aher', 1),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)), F('arut', learn)]
        ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v))
        for lv in range(1, levels + 1):
            a = args[lv - 1]
            tip = text if a is None else text % (a if isinstance(a, tuple) else (a,))
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv), F('aub1', tip, lv)]
            if mana:
                ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            for fid, v in fields.items():
                if leveled(fid):
                    ms.append(F(fid, v, lv))
        out.append((base, nid, ms))
    for nid, base, name, levels, fields in NEW_ABILITIES:
        ms = [F('anam', name), F('alev', levels), F('aher', 0)]
        for fid, vals in fields.items():
            if leveled(fid):
                ms += [F(fid, v, lv) for lv, v in enumerate(vals, 1)]
            else:
                ms.append(F(fid, vals[0]))
        out.append((base, nid, ms))
    return out


def units(vr=None):
    icon = P + 'BTNArthas.blp'
    return [
        ('hfoo', DUMMY, [
            ('unam', 3, 'Dummy (Varian)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
            ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
            ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0),
            ('umvr', 2, 3.0), ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)]),
        ('Hpal', HERO, [
            ('unam', 3, 'King of Stormwind'), ('upro', 3, 'Varian Wrynn'), ('utip', 3, 'Hire |cffffcc00King Varian Wrynn|r'),
            ('utub', 3, 'Varian Wrynn, King of Stormwind and High King of the Alliance. A melee hero who charges into the '
                        'enemy, answers every blow and unleashes the fury of his twin blades.|n|nSpells (Forbidden Spell '
                        'Pack by -Berz-): Charge, Heroic Strike, Blade Fury and Twin Blades of Fury (ultimate).'),
            ('umdl', 3, 'war3mapImported\\Varian.mdl'), ('usca', 1, 0.75), ('uico', 3, icon), ('ussi', 3, icon),
            ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'human'),
            ('ubpx', 0, 0), ('ubpy', 0, 2),
        ] + STATS),
    ]


def files(vr):
    return {n: vr[n] for n in PACK_FILES + list(OWN_FILES)}


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@STOMP@': _fx('Abilities', 'Spells', 'Orc', 'WarStomp', 'WarStompCaster.mdl'),
    '@CLAP@': _fx('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl'),
    '@SMASH@': _fx('Abilities', 'Spells', 'Other', 'Stampede', 'StampedeMissileDeath.mdl'),
    '@MIRROR@': _fx('Abilities', 'Spells', 'Orc', 'MirrorImage', 'MirrorImageCaster.mdl'),
    '@BLOOD@': _fx('Objects', 'Spawnmodels', 'Human', 'HumanBlood', 'HumanBloodLarge0.mdl'),
    '@FURY@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
    '@DUST@': _fx('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl'),
    '@DUMMY@': DUMMY, '@HERO@': HERO,
}

GLOBALS = '''    // ---- King Varian
    hashtable VR_HT = null
    timer VR_Clock = null
'''

JASS = r'''//===========================================================================
//  King Varian Wrynn - spells from Forbidden Spell Pack 2.5 (Double Edge, Heroic Strike, Blade Fury,
//  Quick Blades), rewritten for 1.24 with local variables
//===========================================================================
function VR_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function VR_Wave takes player p, real x, real y, real a, integer lv, real bonus returns nothing
    local unit d = CreateUnit(p, '@DUMMY@', x, y, a * bj_RADTODEG)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, 'A0V6')
    call SetUnitAbilityLevel(d, 'A0V6', lv)
    // 2026-12-03: the shockwave grows with Varian's strength (SS_Bonus, statbonus.py)
    call BlzSetAbilityRealLevelField(BlzGetUnitAbility(d, 'A0V6'), ABILITY_RLF_DAMAGE_OSH1, lv - 1, BlzGetAbilityRealLevelField(BlzGetUnitAbility(d, 'A0V6'), ABILITY_RLF_DAMAGE_OSH1, lv - 1) + bonus)
    call IssuePointOrder(d, "shockwave", x + 500.0 * Cos(a), y + 500.0 * Sin(a))
    set d = null
endfunction

//---------------------------------------------------------------- Q Charge (Double Edge)
function VR_ChargeTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(VR_HT, k, 0)
    local unit v = LoadUnitHandle(VR_HT, k, 1)
    local integer lv = LoadInteger(VR_HT, k, 2)
    local integer n = LoadInteger(VR_HT, k, 3)
    local real a = LoadReal(VR_HT, k, 4)
    local real mx = LoadReal(VR_HT, k, 5)
    local real my = LoadReal(VR_HT, k, 6)
    local player p = GetOwningPlayer(c)
    if n > 0 and GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
        call SetUnitX(c, GetUnitX(c) + (mx - 45.0 * Cos(a) - GetUnitX(c)) / n)
        call SetUnitY(c, GetUnitY(c) + (my - 45.0 * Sin(a) - GetUnitY(c)) / n)
        call SetUnitX(v, GetUnitX(v) + (mx + 45.0 * Cos(a) - GetUnitX(v)) / n)
        call SetUnitY(v, GetUnitY(v) + (my + 45.0 * Sin(a) - GetUnitY(v)) / n)
        if ModuloInteger(n, 2) == 0 then
            call DestroyEffect(AddSpecialEffect("@DUST@", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("@DUST@", GetUnitX(v), GetUnitY(v)))
        endif
        call SaveInteger(VR_HT, k, 3, n - 1)
    else
        call SetUnitPathing(c, true)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        if GetWidgetLife(v) > 0.405 then
            call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
        endif
        if GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffect("@STOMP@", mx, my))
            call DestroyEffect(AddSpecialEffect("@CLAP@", mx, my))
            call TerrainDeformCrater(mx, my, 250.0, 40.0, 500, false)
            call UnitDamageTarget(c, v, 25.0 + 75.0 * lv + SS_Bonus(c, 1.0), true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call VR_Cast(p, v, 'A0V5', lv, "thunderbolt")
            call VR_Wave(p, mx, my, a + 1.5708, lv, SS_Bonus(c, 1.0))
            call VR_Wave(p, mx, my, a - 1.5708, lv, SS_Bonus(c, 1.0))
        endif
        call FlushChildHashtable(VR_HT, k)
        call DestroyTimer(t)
    endif
    set t = null
    set c = null
    set v = null
endfunction

function VR_Charge takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real a = Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c))
    call SaveUnitHandle(VR_HT, k, 0, c)
    call SaveUnitHandle(VR_HT, k, 1, v)
    call SaveInteger(VR_HT, k, 2, GetUnitAbilityLevel(c, 'A0V1'))
    call SaveInteger(VR_HT, k, 3, 10)
    call SaveReal(VR_HT, k, 4, a)
    call SaveReal(VR_HT, k, 5, (GetUnitX(c) + GetUnitX(v)) * 0.5)
    call SaveReal(VR_HT, k, 6, (GetUnitY(c) + GetUnitY(v)) * 0.5)
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call TimerStart(t, 0.03, true, function VR_ChargeTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- W Heroic Strike
function VR_Disabled takes unit v returns boolean
    return GetUnitAbilityLevel(v, 'BPSE') > 0 or GetUnitAbilityLevel(v, 'BSTN') > 0 or GetUnitAbilityLevel(v, 'BHtc') > 0 or GetUnitAbilityLevel(v, 'Bslo') > 0 or GetUnitAbilityLevel(v, 'Bfro') > 0 or GetUnitAbilityLevel(v, 'BEer') > 0 or GetUnitAbilityLevel(v, 'Bcri') > 0 or GetUnitAbilityLevel(v, 'BUfa') > 0
endfunction

function VR_Strike takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local real dmg = 10.0 + 90.0 * GetUnitAbilityLevel(c, 'A0V2') + GetHeroStr(c, true)
    if VR_Disabled(v) then
        set dmg = dmg * 1.5
    endif
    call SetUnitAnimation(c, "attack slam")
    call DestroyEffect(AddSpecialEffectTarget("@SMASH@", v, "origin"))
    call DestroyEffect(AddSpecialEffect("@CLAP@", GetUnitX(v), GetUnitY(v)))
    call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
    call TerrainDeformCrater(GetUnitX(v), GetUnitY(v), 180.0, 30.0, 400, false)
    call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    set c = null
    set v = null
endfunction

//---------------------------------------------------------------- E Blade Fury (passive)
function VR_Attacked takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit a = GetAttacker()
    local integer lv = GetUnitAbilityLevel(c, 'A0V3')
    local real x
    local real y
    local real ang
    if lv > 0 and a != null and IsUnitEnemy(a, GetOwningPlayer(c)) and GetWidgetLife(c) > 0.405 and GetWidgetLife(a) > 0.405 and not IsUnitType(a, UNIT_TYPE_STRUCTURE) and not IsUnitType(a, UNIT_TYPE_FLYING) and GetRandomInt(1, 100) <= 15 + 5 * lv and TimerGetElapsed(VR_Clock) >= LoadReal(VR_HT, GetHandleId(c), 1) then
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        set ang = Atan2(GetUnitY(a) - y, GetUnitX(a) - x)
        if (GetUnitX(a) - x) * (GetUnitX(a) - x) + (GetUnitY(a) - y) * (GetUnitY(a) - y) <= 700.0 * 700.0 then
            call SaveReal(VR_HT, GetHandleId(c), 1, TimerGetElapsed(VR_Clock) + 2.0)
            call DestroyEffect(AddSpecialEffect("@MIRROR@", x, y))
            call SetUnitX(c, GetUnitX(a) - 70.0 * Cos(ang))
            call SetUnitY(c, GetUnitY(a) - 70.0 * Sin(ang))
            call SetUnitFacing(c, ang * bj_RADTODEG)
            call SetUnitAnimation(c, "attack slam")
            call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", a, "chest"))
            call UnitDamageTarget(c, a, 10.0 + 50.0 * lv + SS_Bonus(c, 0.5), true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call TriggerSleepAction(0.2)
            if GetWidgetLife(c) > 0.405 then
                call DestroyEffect(AddSpecialEffect("@MIRROR@", GetUnitX(c), GetUnitY(c)))
                call SetUnitX(c, x)
                call SetUnitY(c, y)
            endif
        endif
    endif
    set c = null
    set a = null
endfunction

function VR_Learn takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if GetLearnedSkill() == 'A0V3' then
        if GetUnitAbilityLevel(c, 'A0V7') == 0 then
            call UnitAddAbility(c, 'A0V7')
            call UnitMakeAbilityPermanent(c, true, 'A0V7')
        endif
        call SetUnitAbilityLevel(c, 'A0V7', GetUnitAbilityLevel(c, 'A0V3'))
    endif
    set c = null
endfunction

//---------------------------------------------------------------- R Twin Blades of Fury (Quick Blades)
function VR_Fury takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local player p = GetOwningPlayer(c)
    local integer i = 0
    local real a
    local effect e1
    local effect e2
    call AddUnitAnimationProperties(c, "upgrade", true)
    call AddUnitAnimationProperties(c, "two", true)
    call VR_Cast(p, v, 'A0V5', 4, "thunderbolt")
    loop
        exitwhen i >= 10 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(AddSpecialEffect("@MIRROR@", GetUnitX(v) + 90.0 * Cos(a), GetUnitY(v) + 90.0 * Sin(a)))
        call DestroyEffect(AddSpecialEffectTarget("@BLOOD@", v, "chest"))
        call SetUnitFacing(c, Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c)) * bj_RADTODEG)
        call SetUnitAnimation(c, "attack")
        call UnitDamageTarget(c, v, 70.0 + SS_Bonus(c, 0.2), true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    call UnitAddAbility(c, 'A0V8')
    set e1 = AddSpecialEffectTarget("@FURY@", c, "hand left")
    set e2 = AddSpecialEffectTarget("@FURY@", c, "hand right")
    call TriggerSleepAction(20.0)
    call UnitRemoveAbility(c, 'A0V8')
    call DestroyEffect(e1)
    call DestroyEffect(e2)
    call AddUnitAnimationProperties(c, "two", false)
    call AddUnitAnimationProperties(c, "upgrade", false)
    set c = null
    set v = null
    set e1 = null
    set e2 = null
endfunction

//---------------------------------------------------------------- dispatch
function VR_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0V1' then
        call VR_Charge()
    elseif id == 'A0V2' then
        call VR_Strike()
    elseif id == 'A0V4' then
        call VR_Fury()
    endif
endfunction

function VR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger a = CreateTrigger()
    local trigger l = CreateTrigger()
    local integer i = 0
    set VR_HT = InitHashtable()
    set VR_Clock = CreateTimer()
    call TimerStart(VR_Clock, 1000000.0, false, null)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function VR_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(a, function VR_Attacked)
    call TriggerRegisterAnyUnitEventBJ(l, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(l, function VR_Learn)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
    set a = null
    set l = null
endfunction

'''


def jass():
    s = JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, vr):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call VR_Init()\n', 1)
