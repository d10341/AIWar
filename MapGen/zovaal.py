"""Zovaal unbound: the sealed Zovaal (heroes6, H0ZV - half the stats of a normal hero) breaks his seal after level 10.

  1. When the sealed Zovaal reaches level 10, his SHADOW appears next to him: a hostile copy (Neutral Hostile) of the
     same level and learned skills, wearing copies of the items he wears at that moment (the copies never drop), with
     FOUR TIMES his attributes items included (its base is 3 x his total + his base, so with the same items it ends at
     4 x his total strength, agility and intelligence).
  2. Killing the shadow drops the "Seal of the Jailer".  Only the sealed Zovaal can pick it up (an AI uses it at once).
  3. Using it plays the unsealing (3 seconds, the hero invulnerable) and turns him into Zovaal Unbound (H0ZU): the
     original-design model, 3.5 x the attributes he had (base attributes, tomes included; items keep their own
     bonuses), 3.5 x base hit points / armor / attack dice, and a new death-themed caster skill set.  The main
     attribute changes: STRENGTH while sealed (H0ZV), INTELLIGENCE once unbound (H0ZU), and INT must then be his
     highest attribute (user, 2026-11-30): strength and intelligence trade values - new INT = 3.5 x old STR, new
     STR = 3.5 x old INT (agility 3.5 x itself); the per-level gains are swapped the same way.  The old and new
     strength, agility, intelligence, hit points and mana are shown on screen.  The level, experience and items carry
     over (ReplaceUnitBJ); the new skills are learned again with the skill points of his level.

Unbound skills (one hero never has two abilities on the same base):
  Q Soul Rend (Finger of Death)  W Grasp of the Maw (Life Drain)
  E Sentence of the Maw (written for 1.24, was the ultimate - weaker now, 3 levels): 1 second later 100/160/220
    damage to enemies within 300 of the target point; non-hero enemies left under 10/15/20% of their hit points die.
  R Golem of Hate (Inferno): a Golem of Hate crashes down (stun + damage where it lands) and fights for 180 seconds;
    the golem has 1.2 x the stats of the Infernal the original spell calls (1800 hp, 58 + 1d14 damage, 7 armor).
    Model "Darklegion golem of Hate" by Xelos / Tianma (from MU Origins 2), the user's download.

Model: "Zovaal (Original Version)" by Missing Shadowsong and Rex-Leikesi (thanks to ChangshaFendou, HuohuoXiaomao),
the user's own download, read as data only.  Without it the unbound form keeps the sealed model.
"""
import os

MODEL_DIR = os.environ.get('MAPGEN_ZOVAAL_ORIGINAL', r'E:\War3\Model\Zovaal (Original Version)')
B1 = chr(92)
BS = B1 * 2
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
SEALED, UNBOUND = 'H0ZV', 'H0ZU'
SEAL_ITEM, SEAL_ABIL = 'I0ZS', 'A00B'
HEROES = [(UNBOUND, 'Zovaal Unbound')]
MODEL = 'war3mapImported\\ZovaalOriginal.mdx'
OWN_FILES = {MODEL: os.path.join(MODEL_DIR, 'Zovaal (Original Version).mdx')}
for _t in ('ZovaalTheJailer01', 'ZovaalTheJailer01wq01', 'ZovaalTheJailer02'):
    OWN_FILES[_t + '.blp'] = os.path.join(MODEL_DIR, _t + '.blp')
SEALED_SKILLS = ['A0Q1', 'A0Q2', 'A0Q3', 'A0Q4']
GOLEM = 'n0ZG'
GOLEM_DIR = os.environ.get('MAPGEN_GOLEM_HATE', r'E:\War3\Model\Darklegion golem of Hate')
GOLEM_MODEL = 'war3mapImported\\GolemOfHate.mdx'
GOLEM_FILES = {GOLEM_MODEL: os.path.join(GOLEM_DIR, 'Darklegion golemofhate.mdx'),
               'Darklegion golemofhate.blp': os.path.join(GOLEM_DIR, 'Darklegion golemofhate.blp')}
ZC = {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs4': 1.0, 'aare': 1.0, 'amat': ''}            # Carrion Swarm with no effect: point
# (id, base, slot, hotkey, name, icon or None, levels, mana, cooldown, tips, {field: value or [per level]})
SPELLS = [
    ('A1Z1', 'ANfd', 0, 'Q', 'Soul Rend', P + 'BTNOrbOfDeath.blp', 3, [100] * 3, [10] * 3,
     ['Rends the soul of an enemy with a bolt of death: %d damage.|n|n|cffffcc00Cooldown:|r 10 seconds.' % d
      for d in (150, 275, 400)],
     {'Nfd3': [150.0, 275.0, 400.0], 'aran': 700.0, 'atar': 'enemies,ground,air,neutral,organic,mechanical'}),
    ('A1Z2', 'ANdr', 1, 'W', 'Grasp of the Maw', None, 3, None, None, None, {}),
    ('A1Z3', 'AUcs', 2, 'E', 'Sentence of the Maw', P + 'BTNDeathAndDecay.blp', 3, [110] * 3, [14] * 3,
     ['Zovaal passes sentence on an area: 1 second later every enemy within 300 takes %d damage, and enemies that '
      'are not heroes and are left under %d%% of their hit points die.|n|n|cffffcc00Cooldown:|r 14 seconds.' % a
      for a in ((100, 10), (160, 15), (220, 20))],
     dict(ZC, aran=700.0)),
    ('A1Z4', 'AUin', 3, 'R', 'Golem of Hate', P + 'BTNInfernal.blp', 1, None, None,
     ['A Golem of Hate crashes down at the target point, stunning and damaging the enemies there, and fights for Zovaal '
      'for 180 seconds. It is 1.2 times as strong as an Infernal: 1800 hit points, 58 + 1d14 damage, 7 armor, immune '
      'to magic, burns nearby enemies.|n|n|cffffcc00Cooldown:|r 180 seconds.'],
     {'Uin4': GOLEM}),
]
# 3.5 x the sealed Zovaal (heroes6): 13/6/8 +1.6/0.6/0.75, 50 hp, armor 0.5, 2d3; main attribute INT (sealed: STR),
# strength and intelligence swapped so that INT is the highest and grows fastest
STATS = [('ustr', 0, 28), ('uagi', 0, 21), ('uint', 0, 46), ('ustp', 2, 2.63), ('uagp', 2, 2.1), ('uinp', 2, 5.6),
         ('upra', 3, 'INT'), ('uhpm', 0, 175), ('udef', 0, 2), ('ua1b', 0, 0), ('ua1d', 0, 2), ('ua1s', 0, 10),
         ('umvs', 0, 290)]
FACTOR = 3.5


def _read(files):
    if not all(os.path.isfile(p) for p in files.values()):
        return {}
    out = {}
    for arc, p in files.items():
        with open(p, 'rb') as fh:
            out[arc] = fh.read()
    return out if all(v[:4] == b'MDLX' and v[8:12] == b'\x04\x00\x00\x00' for a, v in out.items() if a.endswith('.mdx')) else {}


def load():
    """the unbound model files (+ the Golem of Hate model when its folder is there)"""
    out = _read(OWN_FILES)
    out.update(_read(GOLEM_FILES))
    return out


def w3a_entries(zv=None):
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
                    ms.append(F(fid, v[lv - 1] if isinstance(v, list) else v, lv))
        out.append((base, nid, ms))
    return out


def units(zv=None):
    icon = P + 'BTNZovaal.blp'
    mods = [
        ('unam', 3, 'The Jailer Unbound'), ('upro', 3, 'Zovaal'), ('utip', 3, 'Zovaal Unbound'),
        ('utub', 3, 'Zovaal freed from his seal: a ranged caster of death with 3.5 times his sealed might; his main '
                    'attribute is now intelligence, his strength turned into intelligence.|n|nSpells: '
                    'Soul Rend, Grasp of the Maw, Sentence of the Maw and Golem of Hate (ultimate).'),
        ('uico', 3, icon), ('ussi', 3, icon), ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv'),
        ('ufoo', 0, 5), ('urac', 3, 'undead'),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'))),
    ] + STATS
    mods.append(('umdl', 3, MODEL[:-4] + '.mdl') if (zv or {}).get(MODEL) else ('umdl', 3, 'war3mapImported\\Zovaal.mdl'))
    # 1.2 x the Infernal (ninf: 1500 hp, 48 + 1d12, armor 6); keeps its spell immunity, immolation and resistant skin
    golem = [('unam', 3, 'Golem of Hate'), ('utip', 3, 'Golem of Hate'), ('ides', 3, 'A golem of hate called by Zovaal.'),
             ('uhpm', 0, 1800), ('ua1b', 0, 58), ('ua1d', 0, 1), ('ua1s', 0, 14), ('udef', 0, 7),
             ('uico', 3, P + 'BTNInfernal.blp')]
    if (zv or {}).get(GOLEM_MODEL):
        golem += [('umdl', 3, GOLEM_MODEL[:-4] + '.mdl'), ('usca', 1, 0.95)]
    return [('Ulic', UNBOUND, mods), ('ninf', GOLEM, golem)]


def files(zv):
    return dict(zv or {})


FX = {
    '@PORTAL@': BS.join(('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl')),
    '@DOOM@': BS.join(('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl')),
    '@DOOMT@': BS.join(('Abilities', 'Spells', 'Other', 'Doom', 'DoomTarget.mdl')),
    '@SOUL@': BS.join(('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl')),
    '@CLAP@': BS.join(('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl')),
    '@DUST@': BS.join(('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl')),
    '@SEALED@': SEALED, '@UNBOUND@': UNBOUND, '@ITEM@': SEAL_ITEM, '@USE@': SEAL_ABIL,
}

JASS = r'''//===========================================================================
//  Zovaal: the shadow at level 10, the Seal of the Jailer and the unsealing (zovaal.py)
//===========================================================================
function ZV_Spawn takes unit h returns nothing
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local unit c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), '@SEALED@', GetUnitX(h) + 350.0 * Cos(a), GetUnitY(h) + 350.0 * Sin(a), GetUnitFacing(h) + 180.0)
    local integer k = 0
    local integer n
    local item it
    local item ni
    call SetHeroLevel(c, GetHeroLevel(h), false)
    call SetHeroStr(c, 3 * GetHeroStr(h, true) + GetHeroStr(h, false), true)
    call SetHeroAgi(c, 3 * GetHeroAgi(h, true) + GetHeroAgi(h, false), true)
    call SetHeroInt(c, 3 * GetHeroInt(h, true) + GetHeroInt(h, false), true)
@SKILLS@    loop
        exitwhen k > 5
        set it = UnitItemInSlot(h, k)
        if it != null then
            set ni = CreateItem(GetItemTypeId(it), GetUnitX(c), GetUnitY(c))
            call SetItemCharges(ni, GetItemCharges(it))
            call SetItemDropOnDeath(ni, false)
            call SetItemDroppable(ni, false)
            call UnitAddItem(c, ni)
        endif
        set k = k + 1
    endloop
    call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
    call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MAX_MANA))
    call SetUnitVertexColor(c, 90, 60, 150, 200)
    call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(c), GetUnitY(c)))
    call TriggerRegisterUnitEvent(trgZvShadow, c, EVENT_UNIT_DEATH)
    call IssueTargetOrder(c, "attack", h)
    call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
    call Msg("|cff9370dbThe Shadow of Zovaal|r tears itself free from " + GetPlayerName(GetOwningPlayer(h)) + "'s Jailer - four times his might! Destroy it to claim the Seal of the Jailer.")
    set c = null
    set it = null
    set ni = null
endfunction

function ZV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == '@SEALED@' and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not LoadBoolean(ZV_HT, GetHandleId(h), 0) then
        call SaveBoolean(ZV_HT, GetHandleId(h), 0, true)
        call ZV_Spawn(h)
    endif
    set h = null
endfunction

function ZV_OnShadowDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer k = 0
    loop
        exitwhen k > 5
        if UnitItemInSlot(c, k) != null then
            call RemoveItem(UnitItemInSlot(c, k))
        endif
        set k = k + 1
    endloop
    call CreateItem('@ITEM@', GetUnitX(c), GetUnitY(c))
    call DestroyEffect(AddSpecialEffect("@DOOM@", GetUnitX(c), GetUnitY(c)))
    call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
    call Msg("The Shadow of Zovaal is destroyed - the |cff9370dbSeal of the Jailer|r lies on the ground.")
    call ShowUnit(c, false)
    set c = null
endfunction

function ZV_Line takes string s, unit u, real z, integer row returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.024)
    call SetTextTagPos(t, GetUnitX(u) - 160.0, GetUnitY(u), z + 30.0 * row)
    call SetTextTagColor(t, 200, 160, 255, 255)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 8.0)
    call SetTextTagFadepoint(t, 6.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

function ZV_Unseal takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer s0 = GetHeroStr(h, false)
    local integer a0 = GetHeroAgi(h, false)
    local integer i0 = GetHeroInt(h, false)
    local real hp0 = GetUnitState(h, UNIT_STATE_MAX_LIFE)
    local real mp0 = GetUnitState(h, UNIT_STATE_MAX_MANA)
    local integer k = 0
    local effect e = AddSpecialEffectTarget("@DOOMT@", h, "overhead")
    local unit n
    call SetUnitInvulnerable(h, true)
    call PauseUnit(h, true)
    call SetUnitAnimation(h, "spell")
    call Msg(GetPlayerName(p) + "'s Zovaal breaks the |cff9370dbSeal of the Jailer|r...")
    loop
        exitwhen k >= 5
        call DestroyEffect(AddSpecialEffect("@SOUL@", GetUnitX(h) + GetRandomReal(-150.0, 150.0), GetUnitY(h) + GetRandomReal(-150.0, 150.0)))
        call DestroyEffect(AddSpecialEffectTarget("@SOUL@", h, "chest"))
        call TriggerSleepAction(0.6)
        set k = k + 1
    endloop
    call DestroyEffect(e)
    call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(h), GetUnitY(h)))
    call DestroyEffect(AddSpecialEffect("@DOOM@", GetUnitX(h), GetUnitY(h)))
    call DestroyEffect(AddSpecialEffect("@CLAP@", GetUnitX(h), GetUnitY(h)))
    call TerrainDeformCrater(GetUnitX(h), GetUnitY(h), 350.0, 60.0, 600, false)
    call PauseUnit(h, false)
    call SetUnitInvulnerable(h, false)
    set n = ReplaceUnitBJ(h, '@UNBOUND@', bj_UNIT_STATE_METHOD_MAXIMUM)
    // strength and intelligence trade places: the unbound caster's intelligence is his highest attribute
    call SetHeroStr(n, R2I(@F@ * i0 + 0.5), true)
    call SetHeroAgi(n, R2I(@F@ * a0 + 0.5), true)
    call SetHeroInt(n, R2I(@F@ * s0 + 0.5), true)
    call SetUnitState(n, UNIT_STATE_LIFE, GetUnitState(n, UNIT_STATE_MAX_LIFE))
    call SetUnitState(n, UNIT_STATE_MANA, GetUnitState(n, UNIT_STATE_MAX_MANA))
    call SetPlayerTechMaxAllowed(p, '@SEALED@', 0)
    call SetUnitInvulnerable(n, true)
    if @A_REVEAL@ >= 0 then
        call SetUnitAnimationByIndex(n, @A_REVEAL@)
    endif
    call ZV_Line("Mana  " + I2S(R2I(mp0)) + "  ->  " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_MANA))), n, 260.0, 0)
    call ZV_Line("Hit points  " + I2S(R2I(hp0)) + "  ->  " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_LIFE))), n, 260.0, 1)
    call ZV_Line("Intelligence  " + I2S(i0) + "  ->  " + I2S(GetHeroInt(n, false)), n, 260.0, 2)
    call ZV_Line("Agility  " + I2S(a0) + "  ->  " + I2S(GetHeroAgi(n, false)), n, 260.0, 3)
    call ZV_Line("Strength  " + I2S(s0) + "  ->  " + I2S(GetHeroStr(n, false)), n, 260.0, 4)
    call Msg("|cff9370dbZOVAAL IS UNBOUND!|r  Strength " + I2S(s0) + " -> " + I2S(GetHeroStr(n, false)) + ", agility " + I2S(a0) + " -> " + I2S(GetHeroAgi(n, false)) + ", intelligence " + I2S(i0) + " -> " + I2S(GetHeroInt(n, false)) + ", hit points " + I2S(R2I(hp0)) + " -> " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_LIFE))) + ", mana " + I2S(R2I(mp0)) + " -> " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_MANA))) + ". Learn his new death skills.")
    call SelectUnitForPlayerSingle(n, p)
    call TriggerSleepAction(2.0)
    call SetUnitInvulnerable(n, false)
    set n = null
    set e = null
endfunction

function ZV_OnUse takes nothing returns nothing
    if GetSpellAbilityId() == '@USE@' then
        if GetUnitTypeId(GetTriggerUnit()) == '@SEALED@' then
            call ZV_Unseal(GetTriggerUnit())
        endif
    elseif GetSpellAbilityId() == 'A1Z3' then
        call ZV_Sentence()
    endif
endfunction

function ZV_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == '@ITEM@' then
        if GetUnitTypeId(u) != '@SEALED@' then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only the sealed Zovaal can carry the Seal of the Jailer.")
        elseif GetPlayerController(GetOwningPlayer(u)) == MAP_CONTROL_COMPUTER then
            call UnitUseItem(u, it)
        endif
    endif
    set u = null
    set it = null
endfunction

function ZV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set ZV_HT = InitHashtable()
    set trgZvShadow = CreateTrigger()
    call TriggerAddAction(trgZvShadow, function ZV_OnShadowDeath)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function ZV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function ZV_OnUse)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function ZV_OnPick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), '@UNBOUND@', 1)
        set i = i + 1
    endloop
    set t = null
endfunction

'''

SENTENCE = r'''function ZV_Sentence takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local group g = CreateGroup()
    local unit u
    local integer k = 0
    local integer lv = GetUnitAbilityLevel(c, 'A1Z3')
    local real dmg = 40.0 + 60.0 * lv + SS_Bonus(c, 1.0)
    local real cut = 0.05 + 0.05 * lv
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("@SOUL@", x + 280.0 * Cos(k * 0.7854), y + 280.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.0)
    call DestroyEffect(AddSpecialEffect("@DOOM@", x, y))
    call DestroyEffect(AddSpecialEffect("@DUST@", x, y))
    call GroupEnumUnitsInRange(g, x, y, 300.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) < cut * GetUnitState(u, UNIT_STATE_MAX_LIFE) then
                call DestroyEffect(AddSpecialEffectTarget("@SOUL@", u, "origin"))
                call UnitDamageTarget(c, u, GetWidgetLife(u) + 10.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

'''

GLOBALS = '''    // ---- Zovaal unsealing
    hashtable ZV_HT = null
    trigger trgZvShadow = null
'''


def _reveal_index(zv):
    """animation played when the unbound form appears ("Attack Slam" if the model has it)"""
    import struct
    data = (zv or {}).get(MODEL)
    if not data:
        return -1
    pos = 4
    while pos + 8 <= len(data):
        size = struct.unpack_from('<I', data, pos + 4)[0]
        if data[pos:pos + 4] == b'SEQS':
            names = [data[pos + 8 + i:pos + 8 + i + 80].split(bytes(1))[0].decode('latin1').lower()
                     for i in range(0, size, 132)]
            return names.index('attack slam') if 'attack slam' in names else -1
        pos += 8 + size
    return -1


def jass(zv):
    skills = ''.join("    set n = GetUnitAbilityLevel(h, '%s')\n    loop\n        exitwhen n <= 0\n"
                     "        call SelectHeroSkill(c, '%s')\n        set n = n - 1\n    endloop\n" % (a, a)
                     for a in SEALED_SKILLS)
    s = SENTENCE + JASS
    for k, v in FX.items():
        s = s.replace(k, v)
    s = s.replace('@SKILLS@', skills).replace('@F@', '%.1f' % FACTOR).replace('@A_REVEAL@', str(_reveal_index(zv)))
    assert '@' not in s, s[s.index('@') - 40:s.index('@') + 40]
    return s


def inject(script, zv):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass(zv) + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call ZV_Init()\n', 1)
