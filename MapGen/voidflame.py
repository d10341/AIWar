"""Xal'atath's Voidflame stance (like Deathrose's stances: a permanent toggle, no time limit).

  Void form (H0XA, ddheroes.py)  ->  D "Voidflame Ascension"  ->  Voidflame form (H0XB)
The switch (ANrg morph, permanent) is on her command card from level 1 but is refused until she has carried the
VOIDFLAME EMBER once: when she reaches level 10, ten void creatures (6 voidwalkers, 3 greater voidwalkers and an
elder voidwalker, Neutral Hostile) appear around her at once; when the last of them dies the Ember drops.  Only
Xal'atath can carry it: +4 to all attributes, attacks splash violet flame (Orb of Fire base, +12 damage in 200) and
burn the target for 12 damage per second for 3 seconds.  Picking it up unlocks the stance for good.
Both forms keep the four learned void spells; the Voidflame spells are added by a trigger at the level of the void
spell in the same button and the set that does not belong to the current form is hidden for its owner (cooldowns
are kept).  Voidflame keeps the void but burns: every spell and her attacks set enemies on violet fire.

  Q Voidflame Lance       a violet orb (Annihilation missile): 70/130/190 damage, then 15/25/35 per second for 4 s
  W Voidfire Eruption     three violet eruptions at the target point, 0.5 s apart: 45/75/105 each within 275
  E Burning Void          passive: her attacks set the target ablaze for 3 s: 8/14/20 damage per second
  R Voidflame Cataclysm   a voidflame rift for 5 s: 25 damage every 0.5 s within 350, then it collapses for 250

Bases differ from each other and from the void set (Inferno, Channel "chemicalrage", Shockwave, Frost Nova):
Shadow Strike, Carrion Swarm, Evasion, Channel with its own order "rainoffire".

Models: Xal'atath (HotS) and Xal'atath-Voidflame (HotS) - Missing Shadowsong, Blizzard Entertainment, YC_Lianyi / ONI;
the user's downloads, read as data only.
"""
import os

VF_DIR = os.environ.get('MAPGEN_XALATATH_VOIDFLAME', r'E:\War3\Model\Xalatath-Voidflame(HotS)')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
XAL, ALT, MORPH = 'H0XA', 'H0XB', 'A2V0'
EMBER = 'I0VF'
SIEGE = ['nvdw'] * 6 + ['nvdg'] * 3 + ['nvde']        # the void creatures that come for her at level 10
VOID_SET = ['A0X1', 'A0X2', 'A0X3', 'A0X7']          # ddheroes: Shadow Crossing, Summon Voidwalkers, Void Blades, Black Magic
MODEL = 'war3mapImported\\XalatathVoidflame.mdx'
OWN_FILES = {MODEL: os.path.join(VF_DIR, "VoidFlame-Xal'atath.mdx")}
for _t in ('Storm_Hero_Xalatath_Voidflame_1', 'Storm_Hero_Xalatath_Voidflame_2'):
    OWN_FILES[_t + '.blp'] = os.path.join(VF_DIR, _t + '.blp')
ORB = B1.join(('Abilities', 'Spells', 'Undead', 'OrbOfDeath', 'AnnihilationMissile.mdl'))
UNIT_TARGET = 'enemies,ground,air,neutral,organic,mechanical'
# (id, base, slot, hotkey, name, icon (or (icon, learn icon)), levels, mana, cooldown, tips, {field: value})
SPELLS = [
    ('A2V1', 'AEsh', 0, 'Q', 'Voidflame Lance', P + 'BTNOrbOfDarkness.blp', 3, [90] * 3, [8] * 3,
     ['A violet orb of voidflame: %d damage, then the target burns for %d damage per second for 4 seconds.'
      '|n|n|cffffcc00Cooldown:|r 8 seconds.' % a for a in ((70, 15), (130, 25), (190, 35))],
     {'Esh1': 0.0, 'Esh2': 0.0, 'Esh3': 0.0, 'Esh5': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'amat': ORB, 'amsp': 900,
      'aran': 700.0, 'atar': UNIT_TARGET}),
    ('A2V2', 'AUcs', 1, 'W', 'Voidfire Eruption', P + 'BTNIncinerate.blp', 3, [110] * 3, [12] * 3,
     ['Voidfire erupts three times at the target point, half a second apart: %d damage to enemies within 275 each '
      'time.|n|n|cffffcc00Cooldown:|r 12 seconds.' % d for d in (45, 75, 105)],
     {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs4': 1.0, 'aare': 1.0, 'amat': '', 'aran': 800.0}),
    ('A2V3', 'AEev', 2, 'E', 'Burning Void', (PP + 'PASBTNIncinerate.blp', P + 'BTNIncinerate.blp'), 3, None, None,
     ['Her attacks set the target ablaze with voidflame for 3 seconds: %d damage per second.' % d for d in (8, 14, 20)],
     {'Eev1': 0.0}),
    ('A2V4', 'ANcl', 3, 'R', 'Voidflame Cataclysm', P + 'BTNDarkPortal.blp', 1, [175], [120],
     ['Tears open a rift of voidflame at the target point for 5 seconds: every half second enemies within 350 take 25 '
      'damage; then the rift collapses for 250 more.|n|n|cffffcc00Cooldown:|r 120 seconds.'],
     {'Ncl1': 0.0, 'Ncl2': 2, 'Ncl3': 3, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': 'rainoffire', 'aare': 350.0, 'aran': 900.0}),
]
INT_TYPES = ('channelType', 'channelFlags', 'bool', 'int')


def load():
    if not all(os.path.isfile(p) for p in OWN_FILES.values()):
        return {}
    out = {}
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    return out if out[MODEL][:4] == b'MDLX' and out[MODEL][8:12] == b'\x04\x00\x00\x00' else {}


def w3a_entries(vf=None):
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
    for (nid, base, x, key, name, art, levels, mana, cd, tips, fields) in SPELLS:
        art, rart = art if isinstance(art, tuple) else (art, art)
        ms = [F('anam', name), F('ahky', key), F('abpx', x), F('abpy', 2), F('aart', art), F('alev', levels), F('aher', 0)]
        for fid, v in fields.items():
            if not leveled(fid):
                ms.append(F(fid, v))
        for lv in range(1, levels + 1):
            ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv),
                   F('aub1', '|cffcc66ffVoidflame form.|r ' + tips[lv - 1], lv)]
            if mana:
                ms += [F('amcs', mana[lv - 1], lv), F('acdn', float(cd[lv - 1]), lv)]
            for fid, v in fields.items():
                if leveled(fid):
                    ms.append(F(fid, v, lv))
        out.append((base, nid, ms))
    icon = P + 'BTNOrbOfDarkness.blp'
    out.append(('ANrg', MORPH, [
        F('anam', 'Voidflame Ascension'), F('ahky', 'D'), F('abpx', 2), F('abpy', 1), F('alev', 1), F('aher', 0),
        F('aart', icon), F('auar', P + 'BTNXalatath.blp'),
        F('Eme1', XAL, 1), F('Emeu', ALT, 1), F('Nrg5', 0, 1), F('Nrg6', 0, 1), F('Eme3', 0.0, 1), F('Eme4', 0.0, 1),
        # a hero's 'ahdu' is the LIFETIME of the alternate form: 0 = permanent (the Deathrose lesson)
        F('adur', 1.5, 1), F('ahdu', 0.0, 1), F('acdn', 5.0, 1), F('amcs', 0, 1),
        F('atp1', 'Voidflame Ascension [|cffffcc00D|r] - |cffff8080needs the Voidflame Ember|r', 1),
        F('aut1', 'Return to the Void [|cffffcc00D|r]', 1),
        F('aub1', "Xal'atath ignites the Void within her and becomes the Voidflame: her spells change to Voidflame "
                  'Lance, Voidfire Eruption, Burning Void and Voidflame Cataclysm, at the levels of the spells in the '
                  'same buttons. No time limit; switch back at any time.|n|n|cffff8080Locked until Xal\'atath has '
                  'carried the Voidflame Ember: at level 10 ten void creatures besiege her - the Ember drops when the '
                  'last one dies.|r'
                  '|n|cffffcc00Cooldown:|r 5 seconds.', 1),
        F('auu1', "Xal'atath returns to her void form (Shadow Crossing, Summon Voidwalkers, Void Blades, Black Magic)."
                  '|n|n|cffffcc00Cooldown:|r 5 seconds.', 1)]))
    return out


def units(vf, xal_unit):
    """the Voidflame form: a copy of Xal'atath's unit (from ddheroes.units) with its own model, name and missile"""
    base, _, mods = xal_unit
    keep = [m for m in mods if m[0] not in ('unam', 'utip', 'utub', 'umdl', 'ua1m', 'ubpx', 'ubpy')]
    mods = keep + [('unam', 3, 'Voidflame Harbinger'), ('utip', 3, "Xal'atath, the Voidflame"),
                   ('utub', 3, "Xal'atath ablaze with voidflame."),
                   ('ua1m', 3, B1.join(('Abilities', 'Spells', 'Undead', 'OrbOfDeath', 'OrbOfDeathMissile.mdl')))]
    mods.append(('umdl', 3, MODEL[:-4] + '.mdl') if vf else next(m for m in xal_unit[2] if m[0] == 'umdl'))
    return [(base, ALT, mods)]


def files(vf):
    return dict(vf or {})


FX = {
    '@BURN@': BS.join(('Abilities', 'Spells', 'NightElf', 'ManaBurn', 'ManaBurnTarget.mdl')),
    '@ORB@': BS.join(('Abilities', 'Spells', 'Undead', 'OrbOfDeath', 'AnnihilationMissile.mdl')),
    '@SPARK@': BS.join(('Abilities', 'Spells', 'Human', 'Feedback', 'SpellBreakerAttack.mdl')),
    '@ARCANE@': BS.join(('Abilities', 'Spells', 'Human', 'Feedback', 'ArcaneTowerAttack.mdl')),
    '@PORTAL@': BS.join(('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl')),
    '@XAL@': XAL, '@ALT@': ALT, '@MORPH@': MORPH, '@EMBER@': EMBER,
}

JASS = r'''//===========================================================================
//  Xal'atath: Voidflame stance (voidflame.py)
//===========================================================================
function VF_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function VF_Area takes unit c, real x, real y, real r, real dmg returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if VF_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// voidflame burn: one burn per target; a new one refreshes the time and keeps the higher damage
function VF_Burn takes unit a, unit v, real dps, integer ticks returns nothing
    local integer h = GetHandleId(v)
    local boolean running = LoadInteger(VF_HT, h, 0) > 0
    call SaveInteger(VF_HT, h, 0, IMaxBJ(ticks, LoadInteger(VF_HT, h, 0)))
    if not running or dps > LoadReal(VF_HT, h, 1) then
        call SaveReal(VF_HT, h, 1, RMaxBJ(dps, LoadReal(VF_HT, h, 1)))
    endif
    if running then
        return
    endif
    loop
        exitwhen LoadInteger(VF_HT, h, 0) <= 0 or GetWidgetLife(v) <= 0.405
        call TriggerSleepAction(1.0)
        if GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("@BURN@", v, "chest"))
            call UnitDamageTarget(a, v, LoadReal(VF_HT, h, 1), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        call SaveInteger(VF_HT, h, 0, LoadInteger(VF_HT, h, 0) - 1)
    endloop
    call FlushChildHashtable(VF_HT, h)
endfunction

function VF_Lance takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A2V1')
    local real d = SquareRoot((GetUnitX(v) - GetUnitX(c)) * (GetUnitX(v) - GetUnitX(c)) + (GetUnitY(v) - GetUnitY(c)) * (GetUnitY(v) - GetUnitY(c)))
    call TriggerSleepAction(RMinBJ(0.8, d / 900.0))
    if GetWidgetLife(v) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("@ORB@", v, "chest"))
        call DestroyEffect(AddSpecialEffectTarget("@SPARK@", v, "origin"))
        call UnitDamageTarget(c, v, 10.0 + 60.0 * lv + SS_Bonus(c, 0.6), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        call VF_Burn(c, v, 5.0 + 10.0 * lv + SS_Bonus(c, 0.1), 4)
    endif
    set c = null
    set v = null
endfunction

function VF_Eruption takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real dmg = 15.0 + 30.0 * GetUnitAbilityLevel(c, 'A2V2') + SS_Bonus(c, 0.3333)
    local integer i = 0
    local integer k
    loop
        exitwhen i >= 3
        call DestroyEffect(AddSpecialEffect("@ORB@", x, y))
        call DestroyEffect(AddSpecialEffect("@ARCANE@", x, y))
        set k = 0
        loop
            exitwhen k >= 6
            call DestroyEffect(AddSpecialEffect("@BURN@", x + (120.0 + 60.0 * i) * Cos(k * 1.0472 + i * 0.5), y + (120.0 + 60.0 * i) * Sin(k * 1.0472 + i * 0.5)))
            set k = k + 1
        endloop
        call VF_Area(c, x, y, 275.0, dmg)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
endfunction

function VF_Cataclysm takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer i = 0
    local integer k
    local real a
    local real r
    call DestroyEffect(AddSpecialEffect("@PORTAL@", x, y))
    loop
        exitwhen i >= 10
        set k = 0
        loop
            exitwhen k >= 4
            set a = GetRandomReal(0.0, 6.2832)
            set r = GetRandomReal(40.0, 330.0)
            call DestroyEffect(AddSpecialEffect("@BURN@", x + r * Cos(a), y + r * Sin(a)))
            set k = k + 1
        endloop
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(AddSpecialEffect("@ORB@", x + 200.0 * Cos(a), y + 200.0 * Sin(a)))
        call VF_Area(c, x, y, 350.0, 25.0 + SS_Bonus(c, 0.1))
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("@ORB@", x + 250.0 * Cos(k * 0.7854), y + 250.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffect("@PORTAL@", x, y))
    call DestroyEffect(AddSpecialEffect("@ARCANE@", x, y))
    call TerrainDeformCrater(x, y, 350.0, 50.0, 500, false)
    call VF_Area(c, x, y, 350.0, 250.0 + SS_Bonus(c, 1.0))
    set c = null
endfunction

function VF_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A2V1' then
        call VF_Lance()
    elseif id == 'A2V2' then
        call VF_Eruption()
    elseif id == 'A2V4' then
        call VF_Cataclysm()
    endif
endfunction

function VF_OnAttack takes nothing returns nothing
    local unit a = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(a, 'A2V3')
    local real dps = 0.0
    if UnitHasItemOfTypeBJ(a, '@EMBER@') then
        set dps = 12.0
    endif
    if lv > 0 and GetUnitTypeId(a) == '@ALT@' then
        set dps = RMaxBJ(dps, 2.0 + 6.0 * lv + SS_Bonus(a, 0.0833))
    endif
    if dps > 0.0 and VF_Ok(v, GetOwningPlayer(a)) then
        call VF_Burn(a, v, dps, 3)
    endif
    set a = null
    set v = null
endfunction

// the stance switch is refused until she has carried the Voidflame Ember
function VF_OnOrder takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetIssuedOrderId() == OrderId("robogoblin") and GetUnitTypeId(u) == '@XAL@' and not LoadBoolean(VF_HD, GetHandleId(u), 2) then
        call PauseUnit(u, true)
        call IssueImmediateOrder(u, "stop")
        call PauseUnit(u, false)
        call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffff6060Voidflame Ascension is locked: at level 10 the Void comes for her - defeat its ten creatures and take the Voidflame Ember.|r")
    endif
    set u = null
endfunction

// level 10: ten void creatures appear around her at once
function VF_Siege takes unit h returns nothing
    local integer k = 0
    local real a
    local real x
    local real y
    local unit c
    loop
        exitwhen k >= @NSIEGE@
        set a = k * 6.2832 / @NSIEGE@
        set x = GetUnitX(h) + 500.0 * Cos(a)
        set y = GetUnitY(h) + 500.0 * Sin(a)
        set c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), VF_Siege_Type(k), x, y, a * bj_RADTODEG + 180.0)
        call DestroyEffect(AddSpecialEffect("@PORTAL@", x, y))
        call SaveUnitHandle(VF_HD, GetHandleId(c), 0, h)
        call TriggerRegisterUnitEvent(trgVfVoid, c, EVENT_UNIT_DEATH)
        call IssueTargetOrder(c, "attack", h)
        set k = k + 1
    endloop
    call SaveInteger(VF_HD, GetHandleId(h), 1, @NSIEGE@)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffcc66ffThe Void comes for " + GetPlayerName(GetOwningPlayer(h)) + "'s Xal'atath!|r Defeat its ten creatures to claim the Voidflame Ember.")
    set c = null
endfunction

function VF_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer id = GetUnitTypeId(h)
    if (id == '@XAL@' or id == '@ALT@') and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not LoadBoolean(VF_HD, GetHandleId(h), 3) then
        call SaveBoolean(VF_HD, GetHandleId(h), 3, true)
        call VF_Siege(h)
    endif
    set h = null
endfunction

function VF_OnVoidDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit h = LoadUnitHandle(VF_HD, GetHandleId(c), 0)
    local integer n = LoadInteger(VF_HD, GetHandleId(h), 1) - 1
    call FlushChildHashtable(VF_HD, GetHandleId(c))
    call SaveInteger(VF_HD, GetHandleId(h), 1, n)
    if n == 0 then
        call CreateItem('@EMBER@', GetUnitX(c), GetUnitY(c))
        call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(c), GetUnitY(c)))
        call DestroyEffect(AddSpecialEffect("@ORB@", GetUnitX(c), GetUnitY(c)))
        call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
        call Msg("The last void creature falls - the |cffcc66ffVoidflame Ember|r lies on the ground.")
    endif
    set c = null
    set h = null
endfunction

function VF_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == '@EMBER@' then
        if GetUnitTypeId(u) != '@XAL@' and GetUnitTypeId(u) != '@ALT@' then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only Xal'atath can carry the Voidflame Ember.")
        elseif not LoadBoolean(VF_HD, GetHandleId(u), 2) then
            call SaveBoolean(VF_HD, GetHandleId(u), 2, true)
            call DestroyEffect(AddSpecialEffectTarget("@ORB@", u, "chest"))
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffcc66ffVoidflame Ascension unlocked|r - press D to become the Voidflame.")
        endif
    endif
    set u = null
    set it = null
endfunction

function VF_Flare takes unit u returns nothing
    local integer k = 0
    call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(u), GetUnitY(u)))
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("@BURN@", GetUnitX(u) + 160.0 * Cos(k * 0.7854), GetUnitY(u) + 160.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("@ORB@", u, "chest"))
endfunction

function VF_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local boolean alt = GetUnitTypeId(u) == '@ALT@'
    local integer i = 0
    local integer lv
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(VF_G, u)
        set u = null
        return
    endif
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, VF_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, VF_A[i]) == 0 then
                call UnitAddAbility(u, VF_A[i])
                call UnitMakeAbilityPermanent(u, true, VF_A[i])
                call SetPlayerAbilityAvailable(p, VF_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, VF_A[i]) != lv then
                call SetUnitAbilityLevel(u, VF_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    if alt != VF_Alt[pid] then
        set VF_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, VF_S[i], not alt)
            call SetPlayerAbilityAvailable(p, VF_A[i], alt)
            set i = i + 1
        endloop
        call VF_Flare(u)
        if alt then
            call SetPlayerTechMaxAllowed(p, '@XAL@', 0)
            call DisplayTextToPlayer(p, 0, 0, "|cffcc66ffXal'atath becomes the Voidflame.|r")
        else
            call SetPlayerTechMaxAllowed(p, '@XAL@', 1)
        endif
    endif
    set u = null
endfunction

function VF_Tick takes nothing returns nothing
    call ForGroup(VF_G, function VF_Each)
endfunction

function VF_Enter takes nothing returns nothing
    local integer id = GetUnitTypeId(GetTriggerUnit())
    if id == '@XAL@' or id == '@ALT@' then
        call GroupAddUnit(VF_G, GetTriggerUnit())
    endif
endfunction

function VF_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set VF_HT = InitHashtable()
    set VF_HD = InitHashtable()
    set VF_G = CreateGroup()
@IDS@    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function VF_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function VF_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function VF_OnAttack)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddAction(t, function VF_OnOrder)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function VF_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function VF_OnPick)
    set trgVfVoid = CreateTrigger()
    call TriggerAddAction(trgVfVoid, function VF_OnVoidDeath)
    call TimerStart(CreateTimer(), 0.25, true, function VF_Tick)
    loop
        exitwhen i > 11
        set VF_Alt[i] = false
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction

'''

GLOBALS = '''    // ---- Xal'atath Voidflame stance
    hashtable VF_HT = null
    hashtable VF_HD = null
    trigger trgVfVoid = null
    group VF_G = null
    integer array VF_S
    integer array VF_A
    boolean array VF_Alt
'''


def _siege_type():
    lines = ['function VF_Siege_Type takes integer k returns integer\n']
    for k, uid in enumerate(SIEGE):
        lines.append("    %s k == %d then\n        return '%s'\n" % ('if' if k == 0 else 'elseif', k, uid))
    lines.append("    endif\n    return '%s'\nendfunction\n\n" % SIEGE[0])
    return ''.join(lines)


def jass():
    ids = ''.join("    set VF_S[%d] = '%s'\n    set VF_A[%d] = '%s'\n" % (k, VOID_SET[k], k, SPELLS[k][0]) for k in range(4))
    s = JASS.replace('@IDS@', ids).replace('// the stance switch is refused until', _siege_type() + '// the stance switch is refused until')
    s = s.replace('@NSIEGE@', str(len(SIEGE)))
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, vf):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call VF_Init()\n', 1)
