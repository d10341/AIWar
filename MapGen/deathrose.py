"""Deathrose: a custom hero with two stances (Hall of Legends).

Model: "Deathrose" by Khil (made by Judash137), the user's own download - read as data only.  It carries a full second
set of animations ("... Alternate", plus "Morph"/"Morph Alternate"), the same way Illidan's demon form works.

  Thorn stance (H0DR, melee)          Bloom stance (H0DS, ranged caster, acid missiles, "alternate" animations)
  Q Thorn Grasp   (Entangling Roots)  Q Venom Barb  (Shadow Strike)
  W Death's Thorn (Critical Strike)   W Spore Bomb  (Acid Bomb)
  E Thorns Aura                       E Pollen Aura (Trueshot Aura)
  R Rose Ascendant (Avatar, ult)      R Petal Storm (Starfall, ult)
  D Bloom / Thorn: switch stance (Robo-Goblin style morph, no time limit, 5 s cooldown)

Both stances have the same stats (18/18/18, +2.0 each).  The Bloom spells are not learned: a trigger gives them the
level of the Thorn spell in the same button slot, and hides whichever set does not belong to the current stance.  The
Bloom spells are only hidden, never removed, so switching stances does not reset their cooldowns.
"""
import os

MODEL_DIR = os.environ.get('MAPGEN_DEATHROSE', r'E:\War3\Model\Deathrose')
B1 = chr(92)
P = 'ReplaceableTextures' + B1 + 'CommandButtons' + B1
PP = 'ReplaceableTextures' + B1 + 'PassiveButtons' + B1
MODEL_PATH = 'war3mapImported\\Deathrose.mdx'

HERO, ALT = 'H0DR', 'H0DS'
HEROES = [(HERO, 'Deathrose')]
MORPH = 'A0R0'
# (id, base, slot, hotkey, name, icon (or (icon, learn icon)), levels, tooltip title extra)
THORN = [('A0R1', 'AEer', 0, 'Q', 'Thorn Grasp', P + 'BTNEntanglingRoots.blp', 3),
         ('A0R2', 'AOcr', 1, 'W', "Death's Thorn", (PP + 'PASBTNCriticalStrike.blp', P + 'BTNCriticalStrike.blp'), 3),
         ('A0R3', 'AEah', 2, 'E', 'Thorns Aura', (PP + 'PASBTNThorns.blp', P + 'BTNThorns.blp'), 3),
         ('A0R4', 'AHav', 3, 'R', 'Rose Ascendant', P + 'BTNAvatar.blp', 1)]
BLOOM = [('A0R5', 'AEsh', 0, 'Q', 'Venom Barb', P + 'BTNShadowStrike.blp', 3),
         ('A0R6', 'ANab', 1, 'W', 'Spore Bomb', P + 'BTNAcidBomb.blp', 3),
         ('A0R7', 'AEar', 2, 'E', 'Pollen Aura', PP + 'PASBTNTrueShot.blp', 3),
         ('A0R8', 'AEsf', 3, 'R', 'Petal Storm', P + 'BTNStarfall.blp', 1)]
TIPS = {   # per-level descriptions (base ability numbers, unchanged)
    'A0R1': ['Roots an enemy for %s seconds, dealing %d damage per second.' % a for a in (('3', 15), ('4', 15), ('5', 25))],
    'A0R2': ['15%% chance to strike for %dx normal damage.' % m for m in (2, 3, 4)],
    'A0R3': ['Melee attackers of nearby allies take %d%% of the damage they deal back.' % p for p in (10, 20, 30)],
    'A0R4': ['Deathrose blossoms into a giant for 60 seconds: +5 armor, +500 hit points, +20 damage and immunity to '
             'magic.|n|n|cffffcc00Cooldown:|r 180 seconds.'],
    'A0R5': ['A poisoned barb: %d initial damage, then %d damage every 3 seconds for 15 seconds while the target is '
             'slowed.|n|n|cffffcc00Cooldown:|r 8 seconds.' % a for a in ((75, 10), (150, 30), (225, 45))],
    'A0R6': ['Hurls a spore bomb: enemies hit lose %d armor for 15 seconds; the target takes %d damage per second, '
             'enemies around it less.|n|n|cffffcc00Cooldown:|r 12 seconds.' % a for a in ((3, 5), (4, 10), (5, 15))],
    'A0R7': ['Nearby friendly ranged units deal %d%% more damage.' % p for p in (10, 20, 30)],
    'A0R8': ['Petals as sharp as blades rain on every enemy nearby: 50 damage every 1.5 seconds for 30 seconds. '
             'Deathrose must keep channeling.|n|n|cffffcc00Cooldown:|r 180 seconds.'],
}
STATS = [('ustr', 0, 18), ('uagi', 0, 18), ('uint', 0, 18), ('ustp', 2, 2.0), ('uagp', 2, 2.0), ('uinp', 2, 2.0),
         ('ua1b', 0, 0), ('udef', 0, 1), ('umvs', 0, 300)]


def load():
    p = os.path.join(MODEL_DIR, 'Deathrose.mdx')
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        data = fh.read()
    return {'model': data} if data[:4] == b'MDLX' else None


def w3a_entries(dr=None):
    import abilities
    meta = abilities._meta()

    def F(fid, val, lvl=0):
        m = meta[fid]
        has_lv = int(m.get('repeat') or 0) > 0
        return (fid, abilities.TYPE.get(m['type'], 3), lvl if has_lv else 0, int(m.get('data') or 0), val)

    out = []
    for learned, group in ((True, THORN), (False, BLOOM)):
        for (nid, base, x, key, name, art, levels) in group:
            art, rart = art if isinstance(art, tuple) else (art, art)
            ms = [F('anam', name), F('ahky', key), F('abpx', x), F('abpy', 2), F('aart', art), F('alev', levels),
                  F('aher', 1 if learned else 0)]
            if learned:
                ms += [F('arhk', key), F('arpx', x), F('arpy', 0), F('arar', rart),
                       F('aret', 'Learn %s [|cffffcc00%s|r] - [|cffffcc00Level %%d|r]' % (name, key)),
                       F('arut', 'Thorn stance. ' + TIPS[nid][0].split('|n')[0])]
                ms.append(F('arlv', 6) if levels == 1 else F('arlv', 1))
                if levels > 1:
                    ms.append(F('alsk', 2))
            for lv in range(1, levels + 1):
                stance = 'Thorn stance' if learned else 'Bloom stance'
                ms += [F('atp1', '%s [|cffffcc00%s|r] - [|cffffcc00Level %d|r]' % (name, key, lv), lv),
                       F('aub1', '|cff99cc66%s.|r %s' % (stance, TIPS[nid][lv - 1]), lv)]
            out.append((base, nid, ms))
    # the stance switch: Robo-Goblin style morph, kept forever, no bonuses
    ms = [F('anam', 'Bloom'), F('ahky', 'D'), F('abpx', 2), F('abpy', 1), F('alev', 1), F('aher', 0),
          F('aart', P + 'BTNMetamorphosis.blp'), F('auar', P + 'BTNMetamorphosis.blp'),
          F('Eme1', HERO, 1), F('Emeu', ALT, 1), F('Nrg5', 0, 1), F('Nrg6', 0, 1), F('Eme3', 0.0, 1), F('Eme4', 0.0, 1),
          # heroes use the hero duration as the LIFETIME of the alternate form: 0 = permanent (Robo-Goblin default)
          F('adur', 1.5, 1), F('ahdu', 0.0, 1), F('acdn', 5.0, 1), F('amcs', 0, 1),
          F('atp1', 'Bloom Stance [|cffffcc00D|r]', 1), F('aut1', 'Thorn Stance [|cffffcc00D|r]', 1),
          F('aub1', 'Deathrose blooms into a ranged caster: her attacks become acid barbs (range 600) and her spells '
                    'change to Venom Barb, Spore Bomb, Pollen Aura and Petal Storm, at the levels of the spells in the '
                    'same buttons. No time limit.|n|n|cffffcc00Cooldown:|r 5 seconds.', 1),
          F('auu1', 'Deathrose returns to her melee Thorn stance (Thorn Grasp, Death\'s Thorn, Thorns Aura, '
                    'Rose Ascendant).|n|n|cffffcc00Cooldown:|r 5 seconds.', 1)]
    out.append(('ANrg', MORPH, ms))
    return out


def units(dr=None):
    uhab = ','.join(a[0] for a in THORN)
    common = [('upro', 3, 'Deathrose'), ('umdl', 3, MODEL_PATH[:-4] + '.mdl'), ('usca', 1, 1.0),
              ('uico', 3, P + 'BTNDryad.blp'), ('ussi', 3, P + 'BTNDryad.blp'), ('uhab', 3, uhab),
              ('uabi', 3, 'AInv,' + MORPH), ('ufoo', 0, 5), ('usnd', 3, 'Dryad'), ('urac', 3, 'nightelf'),
              ('ubpx', 0, 3), ('ubpy', 0, 1)] + STATS
    blurb = ('Deathrose, a cursed bloom of the Felwood. She switches at will between a melee Thorn stance and a ranged '
             'Bloom stance; each stance has its own four spells, always at the same levels.')
    thorn = ('Ewar', HERO, [('unam', 3, 'Deathrose (Thorn)'), ('utip', 3, 'Hire |cffffcc00Deathrose|r'),
                            ('utub', 3, blurb), ('upra', 3, 'STR')] + common)
    bloom = ('Ewar', ALT, [('unam', 3, 'Deathrose (Bloom)'), ('utip', 3, 'Deathrose (Bloom)'), ('utub', 3, blurb),
                           ('upra', 3, 'INT'), ('uani', 3, 'alternate'), ('ualp', 3, 'alternate'),
                           ('ubpr', 3, 'alternate'), ('ua1w', 3, 'missile'), ('ua1r', 0, 600), ('uacq', 2, 600.0),
                           ('ua1m', 3, B1.join(('Abilities', 'Weapons', 'ChimaeraAcidMissile', 'ChimaeraAcidMissile.mdl'))),
                           ('ua1z', 0, 900)] + common)
    return [thorn, bloom]


def files(dr):
    return {MODEL_PATH: dr['model']}


GLOBALS = '''    // ---- Deathrose stances
    group DR_G = null
    integer array DR_S
    integer array DR_A
    boolean array DR_Alt
'''

JASS = r'''//===========================================================================
//  Deathrose: Thorn (@HERO@) / Bloom (@ALT@) stance switch.  The Bloom spells copy the levels of the Thorn
//  spells in the same buttons; the set that does not belong to the current stance is hidden for its owner.
//===========================================================================
function DR_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local boolean alt = GetUnitTypeId(u) == '@ALT@'
    local integer i = 0
    local integer lv
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(DR_G, u)
        set u = null
        return
    endif
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, DR_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, DR_A[i]) == 0 then
                call UnitAddAbility(u, DR_A[i])
                call UnitMakeAbilityPermanent(u, true, DR_A[i])
                call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, DR_A[i]) != lv then
                call SetUnitAbilityLevel(u, DR_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    // no stance switch while Rose Ascendant (Avatar) lasts: the Bloom button is hidden until it ends
    if not alt then
        call SetPlayerAbilityAvailable(p, '@MORPH@', GetUnitAbilityLevel(u, 'BHav') == 0)
    endif
    if alt != DR_Alt[pid] then
        set DR_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, DR_S[i], not alt)
            call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            set i = i + 1
        endloop
        if alt then
            call SetPlayerTechMaxAllowed(p, '@HERO@', 0)
        else
            call SetPlayerTechMaxAllowed(p, '@HERO@', 1)
        endif
    endif
    set u = null
endfunction

function DR_Tick takes nothing returns nothing
    call ForGroup(DR_G, function DR_Each)
endfunction

function DR_Enter takes nothing returns nothing
    local integer id = GetUnitTypeId(GetTriggerUnit())
    if id == '@HERO@' or id == '@ALT@' then
        call GroupAddUnit(DR_G, GetTriggerUnit())
    endif
endfunction

function DR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set DR_G = CreateGroup()
@IDS@    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function DR_Enter)
    call TimerStart(CreateTimer(), 0.25, true, function DR_Tick)
    loop
        exitwhen i > 11
        set DR_Alt[i] = false
        call SetPlayerTechMaxAllowed(Player(i), '@HERO@', 1)
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction

'''


def jass():
    ids = ''.join("    set DR_S[%d] = '%s'\n    set DR_A[%d] = '%s'\n" % (k, THORN[k][0], k, BLOOM[k][0]) for k in range(4))
    s = JASS.replace('@IDS@', ids).replace('@HERO@', HERO).replace('@ALT@', ALT).replace('@MORPH@', MORPH)
    assert '@' not in s
    return s


def inject(script, dr):
    assert script.count('\nendglobals\n') == 1 and script.count('    call InitBlizzard()\n') == 1
    script = script.replace('\nendglobals\n', '\n' + GLOBALS + 'endglobals\n', 1)
    k = script.index('\nfunction main takes nothing returns nothing')
    script = script[:k] + '\n' + jass() + script[k:]
    return script.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call DR_Init()\n', 1)
