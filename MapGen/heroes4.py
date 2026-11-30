"""Elune, Ragnok Bloodreaver and Ysera: three more heroes for the Hall of Legends (full-detail models).

Models (the user's own downloads, read as data only):
  Elune The Night Goddess ("Fixed Elune")   Missing Shadowsong, YourArthas, Zorrot (and 二三、长沙奋斗)
  Ragnok Bloodreaver (mounted) + portrait  BaiyuGalan & Commedia; icon by BaiyuGalan & Elf Knight-
  Ysera The Dreamer + portrait              Zorrot & Missing Shadowsong (co-authors 长沙奋斗, 晓月真)
These are large: the user chose the full versions and single-player play (the maps exceed the 8 MB LAN limit of 1.24).

Spells: standard Blizzard hero abilities with their own numbers (balanced), renamed for the hero, plus Taste of Death
from Forbidden Spell Pack 2.5 (rewritten for 1.24):
  Elune  (INT, ranged)  Q Moonfire (chain lightning)  W Elune's Light (holy light)  E Moonglow (brilliance aura)
                        R Starfall
  Ragnok (STR, mounted) Q Death Coil  W Taste of Death  E Unholy Aura  R Death and Decay  - a Warcraft II death knight
  Ysera  (INT, ranged)  Q Dream Breath (breath of fire)  W Sleep  E Dreamer's Grace (healing wave)
                        R Emerald Dream (tranquility)
"""
import os

M = os.environ.get('MAPGEN_MODELS', r'E:\War3\Model')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PD = 'ReplaceableTextures' + B1 + 'CommandButtonsDisabled' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1

ELUNE, RAGNOK, YSERA = 'H0EL', 'H0RB', 'H0YS'
HEROES = [(ELUNE, 'Elune'), (RAGNOK, 'Ragnok'), (YSERA, 'Ysera')]
_EL = os.path.join(M, 'Elune The Night Goddess', 'Fixed Elune')
_RG = os.path.join(M, 'Ragnok Bloodreaver')
_YS = os.path.join(M, 'Ysera The Dreamer')
OWN_FILES = {   # archive path -> file (texture paths are the ones the models ask for)
    'war3mapImported\\Elune.mdx': os.path.join(_EL, 'Elune-10xxg.mdx'),
    'RS1_ale01.blp': os.path.join(_EL, 'RS1_ale01.blp'),
    'RS1_ale02.blp': os.path.join(_EL, 'RS1_ale02.blp'),
    'RS1_ale03.blp': os.path.join(_EL, 'RS1_ale03.blp'),
    'war3mapImported\\RagnokBloodreaver.mdx': os.path.join(_RG, 'Ragnok Bloodreaver', 'RagnokBloodreaver.mdx'),
    'war3mapImported\\RagnokBloodreaver_Portrait.mdx': os.path.join(_RG, 'Ragnok Bloodreaver_Portrait', 'RagnokBloodreaver_Portrait.mdx'),
    'RagnokBloodreaver.blp': os.path.join(_RG, 'Ragnok Bloodreaver', 'RagnokBloodreaver.blp'),
    P + 'BTNRagnokBloodreaverA.blp': os.path.join(_RG, 'assets', 'Ragnok Bloodreaver', 'Ragnok Bloodreaver(A)', 'BTNRagnokBloodreaverA.blp'),
    PD + 'DISBTNRagnokBloodreaverA.blp': os.path.join(_RG, 'assets', 'Ragnok Bloodreaver', 'Ragnok Bloodreaver(A)', 'DISBTNRagnokBloodreaverA.blp'),
    'war3mapImported\\CS_Ysera.mdx': os.path.join(_YS, 'Ysera The Dreamer', 'CS_Ysera.mdx'),
    'war3mapImported\\CS_Ysera_Portrait.mdx': os.path.join(_YS, 'Ysera_Portrait', 'CS_Ysera_Portrait.mdx'),
}
for _t in ('Armor', 'Body', 'Eye', 'Helm', 'WQ'):
    OWN_FILES['war3mapImported\\Ysera_%s.blp' % _t] = os.path.join(_YS, 'Ysera The Dreamer', 'Ysera_%s.blp' % _t)

# (id, base, slot, hotkey, name, icon (or (icon, learn icon)), levels, tooltip per level or None (keep the game's),
#  {field: value or [per level]})
SPELLS = {
    ELUNE: [
        ('A0E1', 'AOcl', 0, 'Q', 'Moonfire', P + 'BTNChainLightning.blp', 3, None, {}),
        ('A0E2', 'AHhb', 1, 'W', "Elune's Light", P + 'BTNHolyBolt.blp', 3, None, {}),
        ('A0E3', 'AHab', 2, 'E', 'Moonglow', (PP + 'PASBTNBrilliance.blp', P + 'BTNBrilliance.blp'), 3, None, {}),
        ('A0E4', 'AEsf', 3, 'R', 'Starfall', P + 'BTNStarfall.blp', 1, None, {}),
    ],
    RAGNOK: [
        ('A0G1', 'AUdc', 0, 'Q', 'Death Coil', P + 'BTNDeathCoil.blp', 3, None, {}),
        ('A0G2', 'AHtc', 1, 'W', 'Taste of Death', P + 'BTNDeathPact.blp', 3,
         ['Ragnok gives %d of his own life to blast enemies within 450 for %d damage. If he is left below 35%% of his '
          'life, he goes on a blood rampage for 8 seconds: +50%% attack speed and 25%% of his attack damage returned '
          'as life.|n|n|cffffcc00Cooldown:|r 12 seconds.' % a for a in ((100, 100), (150, 175), (200, 250))],
         {'Htc1': 0.0, 'Htc3': 0.0, 'Htc4': 0.0, 'aare': 450.0, 'adur': 0.01, 'ahdu': 0.01, 'amcs': 75, 'acdn': 12.0}),
        ('A0G3', 'AUau', 2, 'E', 'Unholy Aura', (PP + 'PASBTNUnholyAura.blp', P + 'BTNUnholyAura.blp'), 3, None, {}),
        ('A0G4', 'AUdd', 3, 'R', 'Death and Decay', P + 'BTNDeathAndDecay.blp', 1, None, {}),
    ],
    YSERA: [
        ('A0Y1', 'ANbf', 0, 'Q', 'Dream Breath', P + 'BTNBreathOfFire.blp', 3,
         ['Ysera breathes a cone of emerald dream-fire: %d damage to each enemy in its path (%d at most in total).'
          '|n|n|cffffcc00Cooldown:|r 10 seconds.' % a for a in ((65, 520), (125, 1000), (170, 1360))],
         {'amat': B1.join(('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl'))}),
        ('A0Y2', 'AUsl', 1, 'W', 'Sleep', P + 'BTNSleep.blp', 3, None, {}),
        ('A0Y3', 'AOhw', 2, 'E', "Dreamer's Grace", P + 'BTNHealingWave.blp', 3, None, {}),
        ('A0Y4', 'AEtq', 3, 'R', 'Emerald Dream', P + 'BTNTranquility.blp', 1, None, {}),
    ],
}
NEW_ABILITIES = [
    ('A0G5', 'AIsx', 'Blood Rampage (attack speed)', {'Isx1': 0.5}),
    ('A0G6', 'AIva', 'Blood Rampage (life steal)', {'Ivam': 0.25}),
]
# (base, class, proper name, model, icon, scale, stats, extra, blurb, hall button)
HERO_DATA = {
    ELUNE: ('Ekee', 'Night Goddess', 'Elune', 'war3mapImported\\Elune.mdl', P + 'BTNHeroMoonPriestess.blp', 1.0,
            [('ustr', 0, 16), ('uagi', 0, 15), ('uint', 0, 21), ('ustp', 2, 1.8), ('uagp', 2, 1.5), ('uinp', 2, 3.0),
             ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 0)],
            [('urac', 3, 'nightelf'), ('usnd', 3, 'HeroMoonPriestess'),
             ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'MoonPriestessMissile', 'MoonPriestessMissile.mdl')))],
            'Elune, goddess of the moon. A ranged caster who strikes with moonlight, heals her allies and calls down '
            'the stars.', (1, 2)),
    RAGNOK: ('Udea', 'Death Knight', 'Ragnok Bloodreaver', 'war3mapImported\\RagnokBloodreaver.mdl',
             P + 'BTNRagnokBloodreaverA.blp', 1.0,
             [('ustr', 0, 23), ('uagi', 0, 13), ('uint', 0, 17), ('ustp', 2, 2.7), ('uagp', 2, 1.4), ('uinp', 2, 1.9),
              ('upra', 3, 'STR'), ('ua1b', 0, 0), ('udef', 0, 1)],
             [('urac', 3, 'orc')],
             'Ragnok Bloodreaver, death knight of the Old Horde, riding into battle on his dread steed. A melee hero '
             'who pays in his own blood for power.', (2, 2)),
    YSERA: ('Hjai', 'Aspect of Dreams', 'Ysera', 'war3mapImported\\CS_Ysera.mdl', P + 'BTNGreenDragon.blp', 1.0,
            [('ustr', 0, 16), ('uagi', 0, 15), ('uint', 0, 22), ('ustp', 2, 1.8), ('uagp', 2, 1.4), ('uinp', 2, 3.1),
             ('upra', 3, 'INT'), ('ua1b', 0, 0), ('udef', 0, 0)],
            [('urac', 3, 'nightelf'), ('usnd', 3, 'Jaina'),
             ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'GreenDragonMissile', 'GreenDragonMissile.mdl')))],
            'Ysera the Dreamer, Aspect of the green dragonflight, in her elven form. A ranged caster who puts enemies '
            'to sleep and heals her allies with the Emerald Dream.', (3, 2)),
}


def load():
    if not all(os.path.isfile(p) for p in OWN_FILES.values()):
        return None
    out = {}
    for arc, p in OWN_FILES.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    if any(out[a][:4] != b'MDLX' for a in out if a.endswith('.mdx')):
        return None
    return out


def w3a_entries(h4=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    def leveled(fid):
        return int(meta[fid].get('repeat') or 0) > 0

    out = []
    for hid, spells in SPELLS.items():
        for (nid, base, x, key, name, art, levels, tips, fields) in spells:
            art, rart = art if isinstance(art, tuple) else (art, art)
            ms = [F('anam', name), F('ahky', key), F('arhk', key), F('abpx', x), F('abpy', 2), F('arpx', x), F('arpy', 0),
                  F('aart', art), F('arar', rart), F('alev', levels), F('aher', 1),
                  F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key))]
            ms += [F('arlv', 6)] if levels == 1 else [F('arlv', 1), F('alsk', 2)]
            for fid, v in fields.items():
                if not leveled(fid):
                    ms.append(F(fid, v))
            for lv in range(1, levels + 1):
                ms.append(F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv))
                if tips:
                    ms.append(F('aub1', tips[lv - 1], lv))
                for fid, v in fields.items():
                    if leveled(fid):
                        ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
            out.append((base, nid, ms))
    for nid, base, name, fields in NEW_ABILITIES:
        out.append((base, nid, [F('anam', name), F('alev', 1), F('aher', 0)] + [F(f, v, 1) for f, v in fields.items()]))
    return out


def units(h4=None):
    out = []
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


def files(h4):
    return dict(h4)


def _fx(*parts):
    return BS.join(parts)


FX = {
    '@PACT@': _fx('Abilities', 'Spells', 'Undead', 'DeathPact', 'DeathPactTarget.mdl'),
    '@HOWL@': _fx('Abilities', 'Spells', 'Other', 'HowlOfTerror', 'HowlCaster.mdl'),
    '@COIL@': _fx('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl'),
    '@FURY@': _fx('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'),
    '@RAGNOK@': RAGNOK, '@ELUNE@': ELUNE, '@YSERA@': YSERA,
}

GLOBALS = '''    // ---- Elune / Ragnok / Ysera
    hashtable H4_HT = null
'''

JASS = r'''//===========================================================================
//  Ragnok Bloodreaver: Taste of Death (Forbidden Spell Pack 2.5, rewritten for 1.24)
//===========================================================================
function RG_Taste takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0G2')
    local player p = GetOwningPlayer(c)
    local integer h = GetHandleId(c)
    local group g = CreateGroup()
    local unit u
    local effect e1
    local effect e2
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) - (50.0 + 50.0 * lv)))
    call DestroyEffect(AddSpecialEffectTarget("@PACT@", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("@HOWL@", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 450.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call DestroyEffect(AddSpecialEffectTarget("@COIL@", u, "chest"))
            call UnitDamageTarget(c, u, 25.0 + 75.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if GetWidgetLife(c) > 0.405 and GetWidgetLife(c) < GetUnitState(c, UNIT_STATE_MAX_LIFE) * 0.35 then
        call SaveInteger(H4_HT, h, 0, LoadInteger(H4_HT, h, 0) + 1)
        if GetUnitAbilityLevel(c, 'A0G5') == 0 then
            call UnitAddAbility(c, 'A0G5')
            call UnitAddAbility(c, 'A0G6')
        endif
        set e1 = AddSpecialEffectTarget("@FURY@", c, "hand left")
        set e2 = AddSpecialEffectTarget("@FURY@", c, "hand right")
        call TriggerSleepAction(8.0)
        call DestroyEffect(e1)
        call DestroyEffect(e2)
        call SaveInteger(H4_HT, h, 0, LoadInteger(H4_HT, h, 0) - 1)
        if LoadInteger(H4_HT, h, 0) <= 0 then
            call UnitRemoveAbility(c, 'A0G5')
            call UnitRemoveAbility(c, 'A0G6')
        endif
    endif
    set c = null
    set e1 = null
    set e2 = null
endfunction

function H4_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0G2' then
        call RG_Taste()
    endif
endfunction

function H4_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H4_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H4_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@ELUNE@', 1)
        call SetPlayerTechMaxAllowed(Player(i), '@RAGNOK@', 1)
        call SetPlayerTechMaxAllowed(Player(i), '@YSERA@', 1)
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


def inject(script, h4):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call H4_Init()\n', 1)
