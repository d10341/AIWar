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

Unbound skills (one hero never has two abilities on the same base).  2026-12-05 upgrade ('as strong as Xavius'):
  Q 260/440/620 to the target and every enemy within 500 (cd 8), W drains 60/100/140 a second for 8 s (overheal 50%)
  and half that from every enemy within 600 while channelled, E 220/340/460 + 1.5 x INT within 600, executes under
  15/20/25% (cd 12), R lands for 600 within 500 and raises 3 Soulguards.  Older notes below:
  Q Soul Rend (Finger of Death)  W Grasp of the Maw (Life Drain)
  E Sentence of the Maw (written for 1.24, was the ultimate - weaker now, 3 levels): 1 second later 100/160/220
    damage to enemies within 300 of the target point; non-hero enemies left under 10/15/20% of their hit points die.
  R Golem of Hate (Inferno): a Golem of Hate crashes down (stun + damage where it lands) and fights for 180 seconds;
    the golem has 1.2 x the stats of the Infernal the original spell calls (1800 hp, 58 + 1d14 damage, 7 armor).
    Model "Darklegion golem of Hate" by Xelos / Tianma (from MU Origins 2), the user's download.
    2026-12-05 (user: 'Golem of Hate x2 strength'): 2 x those stats - 3600 hp, 116 + 2d14 damage, 14 armor; later the
    same day doubled again to stay above Keleseth's Infernal: 7200 hp, 228 + 2d28 damage, 20 armor.
  Innate Lord of the Maw (2026-12-05, user: 'unbound Zovaal gets a stronger summoner innate, he is still weaker than
    the new heroes'): every 12 s a Mawsworn Soulguard rises next to him (at most 4 from the timer); an enemy non-hero
    unit dying within 900 rises as one 30% of the time and an enemy hero dying within 1200 gives two (at most 6 in
    all, except the hero's two).  Soulguards last 40 s with 450 + 10 x INT hit points and 20 + 0.6 x INT damage.

2026-12-16 (user: 'before the unsealing his innate triples the experience he gains; after it R can be raised three
times, each time one more summon'; one more Soulguard was the user's pick):
  * the sealed Zovaal (H0ZV) is born with Straining the Seal (A1Z6, Creep Evasion at 0% like the other innates):
    he gains XP_F x the experience.  1.31 has no experience event, so ZV_XpEach looks every second and multiplies the
    gain since the last look (SetHeroXP, not AddHeroXP: the player's experience handicap is not applied twice).  The
    first look only records, so a hero created and raised at once (the TestSandbox enemies) is not multiplied, and
    the TestSandbox level buttons set ZV_Sync for the same reason.  The shadow (Neutral Hostile) and illusions do
    not count.  It ends with the seal: Zovaal Unbound has no such innate.
  * R Golem of Hate has three levels (hero level 6 / 8 / 10, so all three are open once he is unbound; only his
    skill points limit them): one golem, and R_MAW = 3 / 4 / 5 Mawsworn Soulguards in a ring around it.  The ss
    layer keeps it an ultimate (x2 main attribute on its impact damage, _aiw_src\\ss_data.py ULTIMATES).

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
INNATE, MAW = 'A1Z5', 'n0ZM'
MAW_EVERY, MAW_CAP, MAW_MAX, MAW_TIME = 12, 4, 6, 40.0
MAW_HP, MAW_HP_K, MAW_DMG, MAW_DMG_K, MAW_ARMOR = 450, 10.0, 20, 0.6, 4
MAW_KILL_R, MAW_KILL_PCT, MAW_HERO_R = 900.0, 30, 1200.0
# the sealed Zovaal's innate (heroes6.INNATE gives it to H0ZV): experience x XP_F until the seal breaks
XP_INNATE, XP_F = 'A1Z6', 3
XP_TIP = ('The seal strains against the Jailer: while he is sealed, Zovaal gains |cffffcc00%d times|r as much experience '
          'from every source. It ends when he breaks the seal.' % XP_F)
INNATE_TIP =('Every %d seconds a Mawsworn Soulguard rises next to Zovaal (at most %d at once from this). An enemy unit '
              'that is not a hero and dies within %d of him rises as a Soulguard %d%% of the time, and an enemy hero '
              'that dies within %d gives two (at most %d Soulguards in all, the hero\'s two always come). Soulguards '
              'fight for %d seconds with %d + %d x INT hit points, %d + %.4g x INT damage and %d armor.'
              % (MAW_EVERY, MAW_CAP, MAW_KILL_R, MAW_KILL_PCT, MAW_HERO_R, MAW_MAX, MAW_TIME, MAW_HP, MAW_HP_K, MAW_DMG,
                 MAW_DMG_K, MAW_ARMOR))
GOLEM_DIR = os.environ.get('MAPGEN_GOLEM_HATE', r'E:\War3\Model\Darklegion golem of Hate')
GOLEM_MODEL = 'war3mapImported\\GolemOfHate.mdx'
GOLEM_FILES = {GOLEM_MODEL: os.path.join(GOLEM_DIR, 'Darklegion golemofhate.mdx'),
               'Darklegion golemofhate.blp': os.path.join(GOLEM_DIR, 'Darklegion golemofhate.blp')}
ZC = {'Ucs1': 0.0, 'Ucs2': 0.0, 'Ucs4': 1.0, 'aare': 1.0, 'amat': ''}            # Carrion Swarm with no effect: point
# (id, base, slot, hotkey, name, icon or None, levels, mana, cooldown, tips, {field: value or [per level]})
# 2026-12-05 (user: 'upgrade Zovaal's skills, as strong as Xavius'): bigger numbers, Q splashes, W drains far more,
# E hits harder and executes more, R also raises three Soulguards (his innate's minions) where the golem lands.
# 2nd pass the same day ('wide areas and more damage, as wide as Xavius'): Q hits everything within 500 of the target
# at full damage, W also drains every enemy within 600 of him while he channels, E covers 600, R lands on 500.
Q_DMG, Q_SPLASH, Q_SPLASH_R = (260, 440, 620), 1.0, 500.0
W_DRAIN, W_AREA, W_AREA_R = (60, 100, 140), 0.5, 600.0
E_DMG, E_K, E_CUT, E_R = (220, 340, 460), 1.5, (0.15, 0.20, 0.25), 600.0
# R: 3 levels since 2026-12-16, one more Soulguard a level (ZV_Golem counts R_MAW[0] - 1 + level)
R_MAW, R_AREA, R_DMG = (3, 4, 5), 500.0, 600.0
assert R_MAW == tuple(R_MAW[0] + k for k in range(3))
_COUNT = {3: 'Three', 4: 'Four', 5: 'Five'}
_R_TIP = ('A Golem of Hate crashes down at the target point (%d damage and a stun to enemies within %d) and fights for '
          'Zovaal for 180 seconds: 7200 hit points, 228 + 2d28 damage, 20 armor, immune to magic, burns nearby enemies.'
          % (R_DMG, R_AREA))
# learn tooltips that list the levels (the others show the first paragraph of their level 1 tooltip)
LEARN = {'A1Z4': _R_TIP + ' Mawsworn Soulguards rise around it.|n|n' + '|n'.join(
    '|cffffcc00Level %d|r - %d Soulguards.' % (k + 1, n) for k, n in enumerate(R_MAW))}
SPELLS = [
    ('A1Z1', 'ANfd', 0, 'Q', 'Soul Rend', P + 'BTNOrbOfDeath.blp', 3, [100, 110, 120], [8] * 3,
     ['Rends the soul of an enemy with a bolt of death that bursts: %d damage to it and to every other enemy within '
      '%d of it.|n|n|cffffcc00Cooldown:|r 8 seconds.' % (d, Q_SPLASH_R) for d in Q_DMG],
     {'Nfd3': [float(d) for d in Q_DMG], 'aran': 800.0, 'atar': 'enemies,ground,air,neutral,organic,mechanical'}),
    ('A1Z2', 'ANdr', 1, 'W', 'Grasp of the Maw', P + 'BTNLifeDrain.blp', 3, [100, 110, 120], [12] * 3,
     ['The Maw grasps an enemy for up to 8 seconds: it loses %d hit points every second and Zovaal heals as much; '
      'while he channels, every other enemy within %d of him loses %d every second too and heals him. Life he drains '
      'above his maximum stays as extra life for a while.|n|n|cffffcc00Cooldown:|r 12 seconds.'
      % (d, W_AREA_R, d * W_AREA) for d in W_DRAIN],
     {'Ndr1': [float(d) for d in W_DRAIN], 'Ndr4': [float(d) for d in W_DRAIN], 'Ndr3': 1.0, 'Ndr6': 0.5,
      'adur': 8.0, 'ahdu': 8.0, 'aran': 800.0}),
    ('A1Z3', 'AUcs', 2, 'E', 'Sentence of the Maw', P + 'BTNDeathAndDecay.blp', 3, [110] * 3, [12] * 3,
     ['Zovaal passes sentence on an area: 1 second later every enemy within %d takes %d + %.4g x INT damage, and '
      'enemies that are not heroes and are left under %d%% of their hit points die.|n|n|cffffcc00Cooldown:|r 12 '
      'seconds.' % (E_R, E_DMG[k], E_K, E_CUT[k] * 100) for k in range(3)],
     dict(ZC, aran=800.0)),
    ('A1Z4', 'AUin', 3, 'R', 'Golem of Hate', P + 'BTNInfernal.blp', 3, None, None,
     [_R_TIP + ' %s Mawsworn Soulguards rise around it.|n|n|cffffcc00Cooldown:|r 180 seconds.' % _COUNT[n]
      for n in R_MAW],
     {'Uin4': GOLEM, 'Uin1': R_DMG, 'aare': R_AREA}),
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
            ms.append(F('arut', LEARN.get(nid, tips[0].split('|n')[0])))
        if key != 'R':
            ms += [F('arlv', 1), F('alsk', 2)]       # Q / W / E: hero level 1 / 3 / 5
        elif levels > 1:
            ms += [F('arlv', 6), F('alsk', 2)]       # R with levels: 6 / 8 / 10
        else:
            ms += [F('arlv', 6)]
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
    ms = [F('anam', 'Lord of the Maw'), F('aher', 0), F('alev', 1), F('abpx', 3), F('abpy', 1),
          F('aart', P + 'BTNAnimateDead.blp'), F('Eev1', 0.0, 1),
          F('atp1', 'Lord of the Maw', 1), F('aub1', INNATE_TIP, 1)]
    out.append(('ACev', INNATE, ms))
    # the sealed Zovaal's innate (heroes6 puts it on H0ZV; the effect is ZV_XpEach)
    import heroes6
    assert XP_INNATE in heroes6.INNATE.get(SEALED, ()), 'heroes6.INNATE must give %s to %s' % (XP_INNATE, SEALED)
    ms = [F('anam', 'Straining the Seal'), F('aher', 0), F('alev', 1), F('abpx', 1), F('abpy', 1),
          F('aart', P + 'BTNTomeBrown.blp'), F('Eev1', 0.0, 1),
          F('atp1', 'Straining the Seal', 1), F('aub1', XP_TIP, 1)]
    out.append(('ACev', XP_INNATE, ms))
    return out


def units(zv=None):
    icon = P + 'BTNZovaal.blp'
    mods = [
        ('unam', 3, 'The Jailer Unbound'), ('upro', 3, 'Zovaal'), ('utip', 3, 'Zovaal Unbound'),
        ('utub', 3, 'Zovaal freed from his seal: a ranged caster of death with 3.5 times his sealed might; his main '
                    'attribute is now intelligence, his strength turned into intelligence.|n|nSpells: '
                    'Soul Rend, Grasp of the Maw, Sentence of the Maw and Golem of Hate (ultimate); innate Lord of the '
                    'Maw (Mawsworn Soulguards rise around him).'),
        ('uico', 3, icon), ('ussi', 3, icon), ('uhab', 3, ','.join(s[0] for s in SPELLS)), ('uabi', 3, 'AInv,' + INNATE),
        ('ufoo', 0, 5), ('urac', 3, 'undead'),
        ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'AvengerMissile', 'AvengerMissile.mdl'))),
    ] + STATS
    mods.append(('umdl', 3, MODEL[:-4] + '.mdl') if (zv or {}).get(MODEL) else ('umdl', 3, 'war3mapImported\\Zovaal.mdl'))
    # 2.4 x the Infernal (ninf: 1500 hp, 48 + 1d12, armor 6) = 2 x the old 1.2 x; keeps its spell immunity, immolation
    # and resistant skin
    golem = [('unam', 3, 'Golem of Hate'), ('utip', 3, 'Golem of Hate'), ('ides', 3, 'A golem of hate called by Zovaal.'),
             ('uhpm', 0, 7200), ('ua1b', 0, 228), ('ua1d', 0, 2), ('ua1s', 0, 28), ('udef', 0, 20),
             ('uico', 3, P + 'BTNInfernal.blp')]
    if (zv or {}).get(GOLEM_MODEL):
        golem += [('umdl', 3, GOLEM_MODEL[:-4] + '.mdl'), ('usca', 1, 0.95)]
    maw = [('unam', 3, 'Mawsworn Soulguard'), ('utip', 3, 'Mawsworn Soulguard'),
           ('ides', 3, 'A soul of the Maw risen to fight for Zovaal.'),
           ('uhpm', 0, MAW_HP), ('ua1b', 0, MAW_DMG), ('ua1d', 0, 1), ('ua1s', 0, 6), ('udef', 0, MAW_ARMOR),
           ('ufoo', 0, 0), ('ubba', 0, 0), ('ubdi', 0, 0), ('ubsi', 0, 0), ('umvs', 0, 300), ('usca', 1, 1.15),
           ('uhpr', 2, 1.0), ('upgr', 3, '')]
    return [('Ulic', UNBOUND, mods), ('ninf', GOLEM, golem), ('nsoc', MAW, maw)]


def files(zv):
    return dict(zv or {})


FX = {
    '@PORTAL@': BS.join(('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl')),
    '@DOOM@': BS.join(('Abilities', 'Spells', 'Other', 'Doom', 'DoomDeath.mdl')),
    '@DOOMT@': BS.join(('Abilities', 'Spells', 'Other', 'Doom', 'DoomTarget.mdl')),
    '@SOUL@': BS.join(('Abilities', 'Spells', 'Undead', 'DeathCoil', 'DeathCoilSpecialArt.mdl')),
    '@CLAP@': BS.join(('Abilities', 'Spells', 'Human', 'Thunderclap', 'ThunderClapCaster.mdl')),
    '@DUST@': BS.join(('Objects', 'Spawnmodels', 'Undead', 'ImpaleTargetDust', 'ImpaleTargetDust.mdl')),
    '@RAISE@': BS.join(('Abilities', 'Spells', 'Undead', 'AnimateDead', 'AnimateDeadTarget.mdl')),
    '@MAW@': MAW, '@MAW_HP@': str(MAW_HP), '@MAW_HP_K@': '%.2f' % MAW_HP_K, '@MAW_DMG@': str(MAW_DMG),
    '@MAW_DMG_K@': '%.2f' % MAW_DMG_K, '@MAW_TIME@': '%.1f' % MAW_TIME, '@MAW_EVERY@': str(MAW_EVERY),
    '@MAW_CAP@': str(MAW_CAP), '@MAW_MAX@': str(MAW_MAX), '@MAW_HERO_R@': '%.1f' % MAW_HERO_R,
    '@MAW_KILL_R@': '%.1f' % MAW_KILL_R, '@MAW_KILL_PCT@': str(MAW_KILL_PCT),
    '@W_AREA@': '%.2f' % W_AREA, '@W_AREA_R@': '%.1f' % W_AREA_R,
    '@DRAIN@': BS.join(('Abilities', 'Spells', 'Other', 'Drain', 'DrainTarget.mdl')),
    '@E_K@': '%.2f' % E_K, '@E_R@': '%.1f' % E_R, '@Q_SPLASH@': '%.2f' % Q_SPLASH, '@Q_SPLASH_R@': '%.1f' % Q_SPLASH_R,
    '@SEALED@': SEALED, '@UNBOUND@': UNBOUND, '@ITEM@': SEAL_ITEM, '@USE@': SEAL_ABIL,
    '@XP_F@': str(XP_F), '@R_MAW0@': str(R_MAW[0]),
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
    if not IsUnitInGroup(n, ZV_G) then
        call GroupAddUnit(ZV_G, n)
    endif
    call TriggerSleepAction(2.0)
    call SetUnitInvulnerable(n, false)
    set n = null
    set e = null
endfunction

// ---- Lord of the Maw (Zovaal Unbound's innate): Mawsworn Soulguards.  ZV_HT: hero 50 Soulguards alive, 52 seconds
// since the last; Soulguard 51 its Zovaal
function ZV_Raise takes unit h, real x, real y returns nothing
    local unit m = CreateUnit(GetOwningPlayer(h), '@MAW@', x, y, GetUnitFacing(h))
    local integer n = GetHeroInt(h, true)
    call BlzSetUnitMaxHP(m, @MAW_HP@ + R2I(@MAW_HP_K@ * n))
    call SetUnitState(m, UNIT_STATE_LIFE, GetUnitState(m, UNIT_STATE_MAX_LIFE))
    call BlzSetUnitBaseDamage(m, @MAW_DMG@ + R2I(@MAW_DMG_K@ * n), 0)
    call UnitApplyTimedLife(m, 'BTLF', @MAW_TIME@)
    call SaveUnitHandle(ZV_HT, GetHandleId(m), 51, h)
    call SaveInteger(ZV_HT, GetHandleId(h), 50, LoadInteger(ZV_HT, GetHandleId(h), 50) + 1)
    call DestroyEffect(AddSpecialEffect("@RAISE@", x, y))
    set m = null
endfunction

// Grasp of the Maw while channelled: every enemy within @W_AREA_R@ of him loses @W_AREA@ x the drain and heals him
function ZV_AreaDrain takes unit h returns nothing
    local group g = CreateGroup()
    local unit u
    local integer lv = GetUnitAbilityLevel(h, 'A1Z2')
    local real d = @W_AREA@ * BlzGetAbilityRealLevelField(BlzGetUnitAbility(h, 'A1Z2'), ABILITY_RLF_HIT_POINTS_DRAINED, lv - 1)
    local real heal = 0.0
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), @W_AREA_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call DestroyEffect(AddSpecialEffectTarget("@DRAIN@", u, "chest"))
            call UnitDamageTarget(h, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            set heal = heal + d
        endif
    endloop
    call SetWidgetLife(h, GetWidgetLife(h) + heal)
    call DestroyGroup(g)
    set g = null
endfunction

function ZV_MawEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer t
    local real a
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(ZV_G, h)
    elseif GetWidgetLife(h) > 0.405 and GetUnitTypeId(h) == '@UNBOUND@' then
        set t = LoadInteger(ZV_HT, k, 52) + 1
        if t >= @MAW_EVERY@ and LoadInteger(ZV_HT, k, 50) < @MAW_CAP@ then
            set a = GetRandomReal(0.0, 6.2832)
            call ZV_Raise(h, GetUnitX(h) + 150.0 * Cos(a), GetUnitY(h) + 150.0 * Sin(a))
            set t = 0
        endif
        call SaveInteger(ZV_HT, k, 52, IMinBJ(t, @MAW_EVERY@))
        if GetUnitCurrentOrder(h) == OrderId("drain") and GetUnitAbilityLevel(h, 'A1Z2') > 0 then
            call ZV_AreaDrain(h)
        endif
    endif
    set h = null
endfunction

// ---- Straining the Seal (the sealed Zovaal's innate): @XP_F@ x experience.  1.31 has no experience event, so every
// second the gain since the last look is multiplied.  ZV_HT: sealed hero 60 experience at the last look, 61 looked at
// once (the first look only records it: levels given with the unit are not multiplied).  ZV_Sync (the TestSandbox
// level buttons): record again without multiplying.
function ZV_XpEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local integer k = GetHandleId(h)
    local integer x
    local integer o
    if GetUnitTypeId(h) != '@SEALED@' then
        // unsealed (ReplaceUnitBJ removes the sealed unit) or gone
        call GroupRemoveUnit(ZV_S, h)
        call RemoveSavedInteger(ZV_HT, k, 60)
        call RemoveSavedBoolean(ZV_HT, k, 61)
    else
        set x = GetHeroXP(h)
        set o = LoadInteger(ZV_HT, k, 60)
        if x > o and LoadBoolean(ZV_HT, k, 61) and not ZV_Sync then
            call SetHeroXP(h, x + (@XP_F@ - 1) * (x - o), true)
            set x = GetHeroXP(h)
        endif
        call SaveInteger(ZV_HT, k, 60, x)
        call SaveBoolean(ZV_HT, k, 61, true)
    endif
    set h = null
endfunction

function ZV_MawTick takes nothing returns nothing
    call ForGroup(ZV_G, function ZV_MawEach)
    call ForGroup(ZV_S, function ZV_XpEach)
    set ZV_Sync = false
endfunction

function ZV_DeadEach takes nothing returns nothing
    local unit h = GetEnumUnit()
    local unit d = ZV_Dead
    local real dx
    local real dy
    if ZV_Done or GetUnitTypeId(h) != '@UNBOUND@' or GetWidgetLife(h) <= 0.405 or not IsUnitEnemy(d, GetOwningPlayer(h)) then
        set h = null
        set d = null
        return
    endif
    set dx = GetUnitX(d) - GetUnitX(h)
    set dy = GetUnitY(d) - GetUnitY(h)
    if IsUnitType(d, UNIT_TYPE_HERO) then
        if dx * dx + dy * dy <= @MAW_HERO_R@ * @MAW_HERO_R@ then
            set ZV_Done = true
            call ZV_Raise(h, GetUnitX(d), GetUnitY(d))
            call ZV_Raise(h, GetUnitX(d) + 60.0, GetUnitY(d))
        endif
    elseif dx * dx + dy * dy <= @MAW_KILL_R@ * @MAW_KILL_R@ and LoadInteger(ZV_HT, GetHandleId(h), 50) < @MAW_MAX@ then
        set ZV_Done = true
        if GetRandomInt(1, 100) <= @MAW_KILL_PCT@ then
            call ZV_Raise(h, GetUnitX(d), GetUnitY(d))
        endif
    endif
    set h = null
    set d = null
endfunction

function ZV_OnDeath takes nothing returns nothing
    local unit d = GetTriggerUnit()
    local unit h
    if GetUnitTypeId(d) == '@MAW@' then
        set h = LoadUnitHandle(ZV_HT, GetHandleId(d), 51)
        if h != null then
            call SaveInteger(ZV_HT, GetHandleId(h), 50, IMaxBJ(0, LoadInteger(ZV_HT, GetHandleId(h), 50) - 1))
        endif
        call FlushChildHashtable(ZV_HT, GetHandleId(d))
    elseif not IsUnitType(d, UNIT_TYPE_STRUCTURE) and not IsUnitIllusion(d) and not IsUnitType(d, UNIT_TYPE_SUMMONED) then
        set ZV_Dead = d
        set ZV_Done = false
        call ForGroup(ZV_G, function ZV_DeadEach)
        set ZV_Dead = null
    endif
    set d = null
    set h = null
endfunction

function ZV_OnEnter takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetUnitTypeId(u) == '@UNBOUND@' and not IsUnitInGroup(u, ZV_G) then
        call GroupAddUnit(ZV_G, u)
    elseif GetUnitTypeId(u) == '@SEALED@' and GetOwningPlayer(u) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not IsUnitIllusion(u) and not IsUnitInGroup(u, ZV_S) then
        // Straining the Seal (not the shadow, which is Neutral Hostile)
        call GroupAddUnit(ZV_S, u)
    endif
    set u = null
endfunction

// Soul Rend: half of its damage to the other enemies around the target
function ZV_Splash takes unit c, unit t returns nothing
    local group g = CreateGroup()
    local unit u
    local integer lv = GetUnitAbilityLevel(c, 'A1Z1')
    local real d = @Q_SPLASH@ * BlzGetAbilityRealLevelField(BlzGetUnitAbility(c, 'A1Z1'), ABILITY_RLF_DAMAGE_NFD3, lv - 1)
    if t == null then
        call DestroyGroup(g)
        set g = null
        return
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(t), GetUnitY(t), @Q_SPLASH_R@, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != t and GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
            call DestroyEffect(AddSpecialEffectTarget("@SOUL@", u, "chest"))
            call UnitDamageTarget(c, u, d, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set t = null
endfunction

// Golem of Hate: Mawsworn Soulguards rise in a ring of 200 around the golem, @R_MAW0@ at level 1 and one more a level
function ZV_Golem takes unit h, real x, real y returns nothing
    local integer n = @R_MAW0@ - 1 + GetUnitAbilityLevel(h, 'A1Z4')
    local integer i = 0
    local real a
    loop
        exitwhen i >= n
        set a = 6.2832 * I2R(i) / I2R(n)
        call ZV_Raise(h, x + 200.0 * Cos(a), y + 200.0 * Sin(a))
        set i = i + 1
    endloop
endfunction

function ZV_OnUse takes nothing returns nothing
    if GetSpellAbilityId() == '@USE@' then
        if GetUnitTypeId(GetTriggerUnit()) == '@SEALED@' then
            call ZV_Unseal(GetTriggerUnit())
        endif
    elseif GetSpellAbilityId() == 'A1Z3' then
        call ZV_Sentence()
    elseif GetSpellAbilityId() == 'A1Z1' then
        call ZV_Splash(GetTriggerUnit(), GetSpellTargetUnit())
    elseif GetSpellAbilityId() == 'A1Z4' then
        call ZV_Golem(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY())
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
    local region r = CreateRegion()
    set ZV_HT = InitHashtable()
    set ZV_G = CreateGroup()
    set ZV_S = CreateGroup()
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function ZV_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function ZV_OnDeath)
    call TimerStart(CreateTimer(), 1.0, true, function ZV_MawTick)
    set t = CreateTrigger()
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
    local real dmg = 80.0 + 90.0 * lv + SS_Bonus(c, @E_K@)
    local real cut = 0.10 + 0.05 * lv
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("@SOUL@", x + (@E_R@ - 20.0) * Cos(k * 0.7854), y + (@E_R@ - 20.0) * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.0)
    call DestroyEffect(AddSpecialEffect("@DOOM@", x, y))
    call DestroyEffect(AddSpecialEffect("@DUST@", x, y))
    call GroupEnumUnitsInRange(g, x, y, @E_R@, null)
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
    group ZV_G = null
    group ZV_S = null
    boolean ZV_Sync = false
    unit ZV_Dead = null
    boolean ZV_Done = false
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
