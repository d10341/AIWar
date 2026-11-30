"""Nexus-King Salhadaar (ruler of K'aresh, servant of Dimensius): a hero for the Hall of Legends II (button (2, 2)).

Icon: from "Nexus-King Salhadaar" by Zenonoth (Blizzard Entertainment), the user's own download - read as data only.
Model: the built-in Dreadlord, tinted void purple and a little larger.  The downloaded model is MDX 1000 (Reforged);
the mdxdown.py conversion to 800 stood frozen in its bind pose in game (no animations), so the user chose a
built-in model instead (USE_OWN_MODEL = False keeps the conversion code available for a later try).

A hybrid melee fighter / caster, every spell from the void (the user's brief).  Four different bases:
  Q Void Rupture   (Carrion Swarm, void missile)     magic: a line of void tearing through enemies
  W Shadowguard    (Feral Spirit: lesser voidwalkers) summons
  E Void Edge      (Feedback)                         physical + void: each blow burns mana and deals it as damage
  R Void Collapse  (War Stomp base, written for 1.24) ultimate: a void implosion pulls enemies in, then 300 damage
                                                      and a 1.5 second stun
"""
import os

MODEL_DIR = os.environ.get('MAPGEN_SALHADAAR', r'E:\War3\Model\Nexus-King Salhadaar')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
HERO, DUMMY = 'H0SH', 'h0S0'
HEROES = [(HERO, 'Salhadaar')]
MODEL = 'war3mapImported\\Salhadaar.mdx'
ICON = P + 'BTNSalhadaar.blp'
_I = os.path.join(MODEL_DIR, 'assets', 'Nexus-King Salhadaar')
USE_OWN_MODEL = False
OWN_FILES = {ICON: os.path.join(_I, 'BTNBOSSNexusKingSalhadaar.blp'),
             PD + 'DISBTNSalhadaar.blp': os.path.join(_I, 'DISBTNBOSSNexusKingSalhadaar.blp')}
if USE_OWN_MODEL:
    OWN_FILES[MODEL] = os.path.join(MODEL_DIR, 'nexus-king-salhadaar.mdx')
    for _t in ('nexuskingsalhadaar_6324591', 'nexuskingsalhadaar_6324593', 'nexuskingsalhadaar_6324595',
               'nexuskingsalhadaar_6324597', 'smoke_soft_01'):
        OWN_FILES[_t + '.blp'] = os.path.join(MODEL_DIR, _t + '.blp')
VOID = B1.join(('Abilities', 'Weapons', 'VoidWalkerMissile', 'VoidWalkerMissile.mdl'))
ZW = {'Wrs1': 0.0, 'aare': 1.0, 'adur': 0.01, 'ahdu': 0.01, 'acat': ''}      # War Stomp with no effect
# (id, base, slot, hotkey, name, icon (or (icon, learn icon)), levels, mana, cooldown, tips, {field: value per level})
SPELLS = [
    ('A0S1', 'AUcs', 0, 'Q', 'Void Rupture', P + 'BTNDevourMagic.blp', 3, None, None, None, {'amat': VOID}),
    ('A0S2', 'AOsf', 1, 'W', 'Shadowguard', P + 'BTNVoidWalker.blp', 3, None, None, None, {'Osf1': 'nvdl'}),
    ('A0S3', 'AEfk', 2, 'E', 'Void Edge', (PP + 'PASBTNFeedback.blp', P + 'BTNFeedback.blp'), 3, None, None, None, {}),
    ('A0S4', 'AOws', 3, 'R', 'Void Collapse', P + 'BTNDarkSummoning.blp', 1, [150], [90],
     ['Salhadaar opens a void rift on himself: for 1 second enemies within 500 are dragged toward him, then it '
      'collapses - 300 damage and a 1.5 second stun.|n|n|cffffcc00Cooldown:|r 90 seconds.'], dict(ZW)),
]
NEW_ABILITIES = [('A0S5', 'AHtb', 'Void Collapse (stun)', {'Htb1': 0.0, 'adur': 1.5, 'ahdu': 1.5, 'amcs': 0, 'acdn': 0.0,
                                                           'aran': 2000.0, 'amat': '', 'amsp': 5000})]
STATS = [('ustr', 0, 22), ('uagi', 0, 15), ('uint', 0, 19), ('ustp', 2, 2.5), ('uagp', 2, 1.5), ('uinp', 2, 2.3),
         ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 2)]


def load():
    if not all(os.path.isfile(p) for p in OWN_FILES.values()):
        return None
    import mdxdown
    out = {}
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    if USE_OWN_MODEL:
        try:
            out[MODEL] = mdxdown.downgrade(out[MODEL])
        except mdxdown.Unsupported:
            return None
    return out


def w3a_entries(h9=None):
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
              F('aher', 1), F('alev', levels), F('aart', art), F('arar', rart),
              F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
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
        ms = [F('anam', name), F('alev', 1), F('aher', 0)] + [F(fid, v, 1) for fid, v in fields.items()]
        out.append((base, nid, ms))
    return out


def units(h9=None):
    return [
        ('hfoo', DUMMY, [
            ('unam', 3, 'Dummy (Salhadaar)'), ('uabi', 3, 'Aloc,Avul'), ('umdl', 3, 'war3mapImported\\instantdummy.mdl'),
            ('ushu', 3, ''), ('uaen', 0, 0), ('udea', 0, 0), ('uhom', 0, 1), ('umvt', 3, 'fly'), ('ucol', 2, 0.0),
            ('ufoo', 0, 0), ('umpm', 0, 50000), ('umpi', 0, 50000), ('ucpt', 2, 0.0), ('ucbs', 2, 0.0),
            ('umvr', 2, 3.0), ('usnd', 3, ''), ('upgr', 3, ''), ('utar', 3, ''), ('ulev', 0, 10)]),
        ('Udre', HERO, [
            ('unam', 3, 'Nexus-King'), ('upro', 3, 'Salhadaar'), ('utip', 3, 'Hire |cffffcc00Nexus-King Salhadaar|r'),
            ('utub', 3, "Nexus-King Salhadaar, fallen ruler of K'aresh who sold his world to Dimensius. A melee fighter "
                        'and void caster: his blade burns mana, his magic tears and collapses the void.|n|nSpells: Void '
                        'Rupture, Shadowguard, Void Edge and Void Collapse (ultimate).'),
            ('uico', 3, ICON), ('ussi', 3, ICON),
            ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'), ('ufoo', 0, 5), ('urac', 3, 'other'),
            ('ubpx', 0, 2), ('ubpy', 0, 2),
        ] + STATS + ([('umdl', 3, MODEL[:-4] + '.mdl'), ('usca', 1, 0.95)] if USE_OWN_MODEL else
                     [('usca', 1, 1.15), ('uclr', 0, 170), ('uclg', 0, 110), ('uclb', 0, 255)]))]


def files(h9):
    return dict(h9)


FX = {'@RIFT@': BS.join(('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl')),
      '@DOOM@': BS.join(('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl')),
      '@PULL@': BS.join(('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl')),
      '@DUMMY@': DUMMY, '@HERO@': HERO}

JASS = r'''//===========================================================================
//  Nexus-King Salhadaar: Void Collapse
//===========================================================================
function SH_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function SH_Collapse takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    local unit d
    local integer i = 0
    local real a
    local real r
    call DestroyEffect(AddSpecialEffect("@RIFT@", GetUnitX(c), GetUnitY(c)))
    loop
        exitwhen i >= 10 or GetWidgetLife(c) <= 0.405
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 500.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if SH_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) then
                set a = Atan2(GetUnitY(c) - GetUnitY(u), GetUnitX(c) - GetUnitX(u))
                set r = SquareRoot((GetUnitX(c) - GetUnitX(u)) * (GetUnitX(c) - GetUnitX(u)) + (GetUnitY(c) - GetUnitY(u)) * (GetUnitY(c) - GetUnitY(u)))
                if r > 150.0 then
                    call SetUnitX(u, GetUnitX(u) + RMinBJ(40.0, r - 150.0) * Cos(a))
                    call SetUnitY(u, GetUnitY(u) + RMinBJ(40.0, r - 150.0) * Sin(a))
                endif
                if ModuloInteger(i, 3) == 0 then
                    call DestroyEffect(AddSpecialEffectTarget("@PULL@", u, "origin"))
                endif
            endif
        endloop
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    if GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("@DOOM@", GetUnitX(c), GetUnitY(c)))
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 500.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if SH_Ok(u, p) then
                call SetUnitPosition(u, GetUnitX(u), GetUnitY(u))
                call UnitDamageTarget(c, u, 300.0, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
                if GetWidgetLife(u) > 0.405 then
                    set d = CreateUnit(p, '@DUMMY@', GetUnitX(u), GetUnitY(u), 0.0)
                    call UnitApplyTimedLife(d, 'BTLF', 2.0)
                    call UnitAddAbility(d, 'A0S5')
                    call IssueTargetOrder(d, "thunderbolt", u)
                endif
            endif
        endloop
    endif
    call DestroyGroup(g)
    set g = null
    set c = null
    set d = null
endfunction

function SH_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0S4' then
        call SH_Collapse()
    endif
endfunction

function SH_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function SH_OnSpell)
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
    for k, v in FX.items():
        s = s.replace(k, v)
    assert '@' not in s
    return s


def inject(script, h9):
    assert script.count('    call InitBlizzard()\n') == 1
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call SH_Init()\n', 1)
