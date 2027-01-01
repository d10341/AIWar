"""The Naga: a seventh race, picked in the lobby with Handicap 70% (object data; the script is ng_code.j).

apply(w3a, w3u, w3q, w3h, w3t) -> the same five     files() -> the imports (ng_assets.py)

Asked for 2026-12-24 (memory project-naga-race): a race true to the lore with a way to play no other race has, and computer
players that know it. The same day the user chose its look and its way to fight: the units, spells and tactics of the Naga of
the map "Playable Nerubian - High Elf - Naga races (Reforged HD only)". So the roster, costs and spells here are that map's (it
plays with the stock creeps' numbers); what it gave the heroes for a small map is toned down.

Lore: the naga are the Highborne of Zin-Azshari who sank with Queen Azshara. The women lead, the men guard; the mur'gul serve in
chains. They drown the land of the "landwalkers": Azshara parted the sea with the Tidestone of Golganneth.
Heroes: Lady Vashj (Coilfang Matron), Queen Azshara, the Waverider Shayra Starfin, High Warlord Naj'entus.

How they play
  * THE TIDE: each finished building floods the land round it (NG_Size / TIDE). One sea clock turns between Ebb and
    High Tide. In the flood the Naga heal and move faster; at High Tide it reaches farther, slows enemies and drowns
    enemy buildings, so the Naga fight best when the sea is up - and build towards the enemy.
  * WATER DISGUISE: whoever stands still in the flood or in deep water vanishes in it and heals: an ambush.
  * SUBMERGE: Myrmidons, Snap Dragons and Royal Guards can also move and strike unseen under water.
  * AMPHIBIOUS: every ground unit crosses rivers and lakes.
  * CASTERS: Sirens (parasites, ice, geysers), Mind Flayers (confusion, hypnosis), Coral Gardeners (bubbles, shields, the
    Spell Eater).
  * SLAVES: the Slavemaster shackles weakened enemies and creeps.
  * PEARLS: the Coral Beds give gold at every Ebb.
  * POOLS: the Siren, the Tidestone, the Staff of Bubbles and the heroes flood dry land for a while.

ids: units nG01..nG12, watery minions nG13..nG15, wards nG16..nG17, buildings nG20..nG34, pools nG40..nG42, heroes HG01..HG04,
abilities AG**, upgrades RG01..RG19, buffs BHG1..BHG9, items IG01..IG03. The buildings take the places of the Human ones they
are made from (as the Highborne's do).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import w3a
import w3o
import vd_data as VD
import hb_data as HB
import ng_assets as NA

Y = VD.Y
BTN = VD.BTN
tips, learn = VD.tips, VD.learn
upgrade, _unit = HB.upgrade, HB._unit
M = NA.model_path
I = NA.icon_path
FX = NA.fx_path
CD = Y % 'Cooldown:'

# --------------------------------------------------------------------------- ids
(SLAVE, REAVER, GARDENER, MYRMIDON, SNAPDRAGON, SIREN, FLAYER, MASTER, GUARD, TURTLE, COUATL, SHARKRAY) = (
    'nG%02d' % i for i in range(1, 13))
MINIONS = ['nG13', 'nG14', 'nG15']
SPY, EATER = 'nG16', 'nG17'
(HALL1, HALL2, HALL3, CORAL, GROUNDS, PENS, ALTAR, VAULT, SHRINE, HATCHERY, TOWER, TOWER2, MARKET, STATUE, BLOCKADE) = (
    'nG%02d' % i for i in range(20, 35))
POOL, FLOOD, PUDDLE = 'nG40', 'nG41', 'nG42'
VASHJ, AZSHARA, WAVERIDER, NAJENTUS = 'HG01', 'HG02', 'HG03', 'HG04'
HEROES = [VASHJ, AZSHARA, WAVERIDER, NAJENTUS]
HALLS = [HALL1, HALL2, HALL3]
(MELEE, RANGED, PLATE, SHELL, SIREN_TR, FLAYER_TR, DIVE, NETS, LASHES, TIDE_UP, FLAKE, QUOTA, REEF, GARDENER_TR, RESIST, HARD, PARALYSIS,
 DEPTHS, ABOLISH) = ('RG%02d' % i for i in range(1, 20))
(TIDE_BUFF, DIVE_BUFF, WHIP_BUFF, SLOW_BUFF, BUBBLE_BUFF, GEYSER_BUFF, DAZE_BUFF, GEYSER_BUFF2, MUTE_BUFF) = ('BHG%d' % i for i in range(1, 10))
STAFF, ORB, SCEPTER = 'IG01', 'IG02', 'IG03'
TIERS = ['', HALL2, HALL3]
BACKPACK = 'Rhpm'

# --------------------------------------------------------------------------- the tide
EBB, HIGH = 90.0, 60.0          # seconds
# how far the flood of each size of source reaches (NG_Size): at ebb, at high tide
REACH = [(550, 750), (800, 1000), (850, 1050), (950, 1200), (1050, 1350), (400, 500), (700, 850), (250, 300)]
RISING = (1.0, 1.1, 1.2)        # Rising Tide: none, level 1, level 2
SPEED, HEAL = (0.10, 0.20), (1.5, 3.0)      # what it gives the Naga: move speed, hit points a second (ebb, high)
DRAG = (-0.01, -0.15)           # what it does to enemies; the Tidestone's flood drags at any time


def tide():
    """per level of the two auras AGt1 / AGt2 (6 a size: Rising Tide 0-2, ebb and high): (radius, speed, heal, drag)"""
    out = []
    for size, reach in enumerate(REACH):
        for up in RISING:
            for high in (0, 1):
                drag = -0.25 if size == 6 else DRAG[high]
                out.append((float(round(reach[high] * up)), SPEED[high], HEAL[high], drag))
    return out


def code(j):
    """ng_code.j with the numbers of this file"""
    rows = tide()
    data = ['function NG_TideData takes nothing returns nothing']
    data += ['    set NG_Rad[%d] = %.1f' % (i + 1, r[0]) for i, r in enumerate(rows)]
    data += ['endfunction']
    for mark, text in (('//@@NG_TIDE@@', '\n'.join(data)), ('@EBB@', '%.1f' % EBB), ('@HIGH@', '%.1f' % HIGH)):
        assert mark in j, mark
        j = j.replace(mark, text)
    return j


# --------------------------------------------------------------------------- abilities
def ability(recs, nid, base, fields):
    """an ability that names a research or a building asks for it (some of the creeps' own do not)"""
    if fields.get('areq'):
        fields = dict(fields, achd=1)
    HB.ability(recs, nid, base, fields)
    for m in recs[nid]['mods']:
        m[0] = m[0].ljust(4, '\0')                              # 'Crs' is the one field with three letters


def _abilities(recs):
    def hero(nid, base, name, key, x, icon, lines, learn_text, fields):
        f = dict(fields)
        f.update({'anam': name, 'aher': 1, 'abpx': x, 'abpy': 2, 'aart': icon, 'arar': icon})
        f.update(tips(name, key, lines))
        f.update(learn(name, key, learn_text, x))
        if len(lines) == 1:
            f.update({'alev': 1, 'arlv': 6})
        else:
            f.update({'alev': 3, 'arlv': 1, 'alsk': 2})
        ability(recs, nid, base, f)

    def cast(order, target, area=False):
        """a Channel (ANcl) spell: 0 no target, 1 a unit, 2 a point; its effect is in ng_code.j NG_OnSpell"""
        return {'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 3 if area else 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': order}

    def spell(nid, base, name, key, x, y, icon, text, fields, off=None):
        """a spell of a unit; off: what its text says while it casts itself (autocast)"""
        i = name.lower().find(key.lower())
        tip = name[:i] + Y % name[i] + name[i + 1:] if i >= 0 else '%s [%s]' % (name, Y % key)
        f = {'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'ahky': key, 'atp1': tip, 'aub1': text}
        if off:
            f.update({'aut1': tip, 'auu1': text + '|n|nRight-click to stop casting it by itself.', 'aubx': x, 'auby': y, 'auhk': key, 'auar': icon})
            f['aub1'] += '|n|nRight-click to cast it by itself.'
        ability(recs, nid, base, dict(f, **fields))

    def passive(nid, base, name, x, y, icon, text, fields):
        ability(recs, nid, base, dict({'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'atp1': name, 'aub1': text}, **fields))

    # ---- the tide: 48 levels, set by the script
    rows = tide()
    ability(recs, 'AGt1', 'AIau', {
        'anam': 'The Tide', 'alev': len(rows), 'aite': 0, 'atar': 'ground,friend,self,vuln,invu', 'abuf': TIDE_BUFF,
        'aare': [r[0] for r in rows], 'Uau1': [r[1] for r in rows], 'Uau2': [r[2] for r in rows], 'Uau3': 0, 'atat': ''})
    ability(recs, 'AGt2', 'Aasl', {
        'anam': 'The Tide (enemies)', 'alev': len(rows), 'atar': 'ground,enemy,vuln,invu', 'abuf': SLOW_BUFF,
        'aare': [r[0] if r[3] < -0.05 else 1.0 for r in rows], 'Slo1': [r[3] for r in rows], 'Slo2': 0.0, 'Slo3': 0})
    # ---- Lady Vashj
    hero('AGv1', 'ANfl', 'Forked Lightning', 'Q', 0, I('sk_forked'),
         ['Lightning forks through a cone of enemies: %d damage to each of %d.|n|n%s 10 seconds.' % (d, n, CD)
          for d, n in ((85, 3), (150, 4), (215, 5))],
         'Lightning that strikes several enemies.',
         {'Ocl1': [85.0, 150.0, 215.0], 'Ocl2': [3, 4, 5], 'acdn': 10.0, 'amcs': 100, 'aran': 700.0})
    hero('AGv2', 'ANcl', 'Static Charge', 'W', 1, I('sk_static'),
         ['Lightning clings to an enemy for 8 seconds: each second %d damage to it and to the enemies within 200. Grows '
          'with her Agility.|n|n%s 12 seconds.' % (d, CD) for d in (12, 20, 28)],
         'A charge that burns an enemy and those near it.',
         dict(cast('lightningshield', 1), acdn=12.0, amcs=90, aran=700.0, atar='air,ground,enemy,neutral',
              aani='spell'))
    hero('AGv3', 'ANfa', 'Frost Arrows', 'E', 2, I('sk_frost'),
         ['Arrows of ice: %d more damage, and the target moves %d%% slower for 5 seconds (1.5 on heroes). Can be set to cast on '
          'every attack.' % (d, s) for d, s in ((8, 20), (16, 30), (24, 40))],
         'Arrows that damage and slow.',
         {'Hca1': [8.0, 16.0, 24.0], 'Hca2': [0.2, 0.3, 0.4], 'Hca3': [0.1, 0.15, 0.2], 'amcs': 8, 'aran': 700.0})
    hero('AGv4', 'ANcl', 'Tempest of Serpentshrine', 'R', 3, I('sk_tempest'),
         ['A storm rages over an area for 12 seconds. It floods the land, and lightning strikes an enemy in it every 0.75 '
          'seconds for 60 damage, more with her Agility.|n|n%s 110 seconds.' % CD],
         'A storm that floods the land and strikes with lightning.',
         dict(cast('monsoon', 2, True), acdn=110.0, amcs=150, aran=800.0, aare=500.0, aani='spell'))
    # ---- Queen Azshara
    hero('AGa1', 'ANcl', 'Ocean Healing', 'Q', 0, I('sk_ocean'),
         ['The sea washes over an area three times, 2 seconds apart. Each wave gives the friends within %d %d hit points.|n|n%s 14 '
          'seconds.' % (r, d, CD) for r, d in ((450, 40), (525, 65), (600, 90))],
         'Three healing waves over an area.',
         dict(cast('rainoffire', 2, True), acdn=14.0, amcs=110, aran=900.0, aare=[450.0, 525.0, 600.0], aani='spell'))
    hero('AGa2', 'ANcl', "Touch of N'Zoth", 'W', 1, I('sk_nzoth'),
         ['The arms of the Old God gather under a point and strike 2 seconds later: %d damage to the enemies on the ground within %d, '
          'more with her Intelligence. Enemy buildings there are held fast for 8 seconds.|n|n%s 15 seconds.' % (d, r, CD)
          for d, r in ((120, 350), (200, 375), (280, 400))],
         'The arms of the Old God strike enemies and hold buildings.',
         dict(cast('flamestrike', 2, True), acdn=15.0, amcs=100, aran=1000.0, aare=[350.0, 375.0, 400.0], aani='spell'))
    hero('AGa3', 'ANwm', 'Summon Watery Minion', 'E', 2, I('sk_minion'),
         ["Calls two mur'gul of living water for 60 seconds. %s|n|n%s 25 seconds." % (t, CD)
          for t in ('They strike in melee.', 'Stronger ones, with a hard shell.', 'Watery mages that strike from afar.')],
         "Calls mur'gul of living water.",
         {'Hwe1': MINIONS, 'Hwe2': 2, 'adur': 60.0, 'ahdu': 60.0, 'acdn': 25.0, 'amcs': [90, 105, 120], 'atat': FX('splash')})
    hero('AGa4', 'ANcl', 'Judgment of the Queen', 'R', 3, I('sk_judgment'),
         ['For 3 seconds arcane light falls on the enemies within 700 of her: 20 bolts of 150 damage, more with her Intelligence, at most 3 '
          'on one enemy. They are slowed for 3 seconds.|n|n%s 120 seconds.' % CD],
         'Arcane light falls on the enemies round her.',
         dict(cast('starfall', 0), acdn=120.0, amcs=200, aare=700.0, aani='spell'))
    # ---- the Naga Waverider
    hero('AGr1', 'ANcl', 'Bubble Blast', 'Q', 0, I('sk_blast'),
         ['%d great drops of the sea rise over an area, hang in the air and fall one after another. Each deals %d damage to the enemies on '
          'the ground within 160, more with her Strength, throws them back and washes good magic off them.|n|n%s 14 seconds.' % (n, d, CD)
          for n, d in ((6, 45), (7, 70), (8, 95))],
         'Great drops of water fall on an area.',
         dict(cast('cloudoffog', 2, True), acdn=14.0, amcs=100, aran=700.0, aare=350.0, aani='spell'))
    hero('AGr2', 'ANcl', 'Retribution', 'W', 1, I('sk_retribution'),
         ['A belt of storm water takes 40%% of every blow meant for her and keeps it. After 8 blows, after 12 seconds, or when she would fall, '
          'it breaks loose: %d%% of what it holds (at most 600) strikes the enemies within 450.|n|n%s 18 seconds.' % (p, CD) for p in (100, 150, 200)],
         'Takes part of the blows and gives them back.',
         dict(cast('magicdefense', 0), acdn=18.0, amcs=75, aani='spell'))
    hero('AGr3', 'Atau', 'Abnegation Aura', 'E', 2, I('sk_abnegation'),
         ['When she is attacked, the friends within 500 are healed by %d%% of her Strength, at most once a second and by 50.|n|nCast it to make '
          'the enemies within %d attack her.|n|n%s 14 seconds.' % (p, r, CD) for p, r in ((20, 350), (35, 425), (50, 500))],
         'Blows against her heal her friends; she can draw the enemies to her.',
         {'aare': [350.0, 425.0, 500.0], 'acdn': 14.0, 'amcs': 25, 'acat': FX('ring')})
    hero('AGr4', 'ANcl', 'Aqua Dash', 'R', 3, I('sk_dash'),
         ['She rides a wave to a point up to 1000 away: 120 damage to the enemies on her way, more with her Strength. The water stays for 10 '
          'seconds.|n|n%s 8 seconds.' % CD],
         'She rides a wave to a point.',
         dict(cast('blink', 2), acdn=8.0, amcs=50, aran=1000.0, aani='spell'))
    # ---- High Warlord Naj'entus
    hero('AGn1', 'AHtb', 'Impaling Spine', 'Q', 0, I('sk_spine'),
         ['Hurls a great spine: %d damage, stunned for %s seconds, and the wound bleeds for %d damage a second over 6 '
          'seconds.|n|n%s 10 seconds.' % (d, s, b, CD) for d, s, b in ((90, '1.25', 10), (150, '1.5', 15), (210, '2', 20))],
         'A spine that stuns and leaves a bleeding wound.',
         {'Htb1': [90.0, 150.0, 210.0], 'adur': [2.0, 2.5, 3.0], 'ahdu': [1.25, 1.5, 2.0], 'acdn': 10.0, 'amcs': 80,
          'aran': 700.0, 'amat': FX('spine'), 'amsp': 1300})
    hero('AGn2', 'ACev', 'Needle Spines', 'W', 1, I('sk_needles'),
         ['A quarter of his blows also throw spines at 3 enemies within 500: %d damage each, more with his Strength.' % d
          for d in (20, 40, 60)],
         'His blows sometimes throw spines around him.',
         {'Eev1': [0.0, 0.0, 0.0], 'aher': 1})
    hero('AGn3', 'AHtc', 'Tidal Burst', 'E', 2, I('sk_burst'),
         ['Water bursts out round him: %d damage to the enemies on the ground within 275, slowed for 4 seconds (2.5 on '
          'heroes). It leaves a pool.|n|n%s 8 seconds.' % (d, CD) for d in (70, 120, 170)],
         'A burst of water that damages and slows.',
         {'Htc1': [70.0, 120.0, 170.0], 'Htc3': 0.4, 'Htc4': 0.3, 'adur': 4.0, 'ahdu': 2.5, 'aare': 275.0, 'acdn': 8.0,
          'amcs': 85, 'acat': ''})
    hero('AGn4', 'ANcl', 'Tidal Shield', 'R', 3, I('sk_shield'),
         ['A shield of water takes up to 600 damage for him, more with his Strength, and heals him by 40 hit points a second. '
          'After 12 seconds, or when it is full, it bursts: half of what it took (150 to 500) strikes the enemies within 450 '
          'and throws them back.|n|n%s 120 seconds.' % CD],
         'A shield that takes the blows and bursts.',
         dict(cast('divineshield', 0), acdn=120.0, amcs=125, aani='spell'))
    # a stun without damage, cast by a dummy (NG_Stun)
    ability(recs, 'AGs9', 'AHtb', {
        'anam': 'Naga (stun)', 'aher': 0, 'alev': 1, 'arlv': 0, 'Htb1': 0.0, 'adur': 2.0, 'ahdu': 1.0, 'aran': 99999.0, 'amcs': 0, 'acdn': 0.0,
        'amat': '', 'amsp': 5000, 'atar': 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'})
    # a silence without damage, cast by a dummy on whoever fed the Spell Eater (NG_Eaten)
    ability(recs, 'AGs8', 'ANso', {
        'anam': 'Naga (silence)', 'aher': 0, 'alev': 1, 'arlv': 0, 'Nso1': 0.0, 'Nso2': 1.0, 'Nso3': 0.0, 'Nso4': 0.0, 'Nso5': 0.0, 'adur': 3.0, 'ahdu': 3.0,
        'aran': 99999.0, 'amcs': 0, 'acdn': 0.0, 'abuf': MUTE_BUFF, 'atar': 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero'})

    # ---- in the water: every fighter on the ground and every hero
    spell('AGwd', 'ANcl', 'Water Disguise', 'X', 1, 1, I('sk_hide'),
          'Lies down in the flood of the Naga or in deep water. Two seconds later it cannot be seen, and it heals by 3 hit points a second, until '
          'it gets another order, strikes or the water runs off.', dict(cast('ambush', 0), acdn=2.0, amcs=0, aani='stand'))
    ability(recs, 'AGhd', 'Apiv', {'anam': 'Water Disguise (unseen)', 'aite': 0, 'adur': 0.5, 'ahdu': 0.5})
    spell('AGsu', 'AOwk', 'Submerge', 'B', 2, 2, I('sk_submerge'),
          'Dives out of sight, in the flood of the Naga or in deep water. Under water it cannot be seen, moves faster and heals; its first blow '
          'deals 35 more damage. On dry land, or when it strikes, it comes up again.|n|n%s 12 seconds.' % CD,
          {'areq': DIVE, 'Owk1': 0.6, 'Owk2': 0.1, 'Owk3': 35.0, 'Owk4': 1, 'adur': 60.0, 'ahdu': 60.0, 'acdn': 12.0, 'amcs': 0,
           'abuf': DIVE_BUFF, 'acat': ''})
    # ---- the guards and their slaves
    passive('AGfl', 'ACev', 'Flake Regeneration', 2, 1, I('sk_flake'), 'Its scales grow back: it heals much faster.', {'areq': FLAKE, 'Eev1': 0.0})
    spell('AGts', 'Aeye', 'Tentacle Spy', 'Q', 0, 2, I('sk_spy'),
          'A tentacle of the Old God grows out of the ground and keeps watch for 10 minutes. It cannot be seen, and nothing can hide from its eye.'
          '|n|n%s 180 seconds.' % CD, {'areq': SHRINE, 'hwdu': SPY, 'amcs': 0, 'aran': 200.0, 'acdn': 180.0, 'adur': 600.0, 'ahdu': 600.0})
    spell('AGen', 'ANen', 'Fishing Net', 'E', 0, 2, I('sk_net'),
          'Throws a net that holds an enemy in place for 8 seconds (3 on heroes). Pulls flying units to the ground.|n|n%s 15 seconds.' % CD,
          {'areq': NETS, 'adur': 8.0, 'ahdu': 3.0, 'acdn': 15.0})
    spell('AGsh', 'ANch', 'Shackle', 'E', 0, 2, I('sk_shackle'),
          'Claps an enemy or a wild creature in irons: it serves you for good. Only units up to level 5 with less than half '
          'their life. You can hold 2 slaves for each tier of your hall.|n|n%s 40 seconds.' % CD,
          {'Nch1': 5, 'acdn': 40.0, 'amcs': 120, 'aran': 500.0})
    spell('AGwh', 'Ablo', 'Crack the Whip', 'W', 1, 2, I('sk_whip'),
          'The lash falls on a friend: for 30 seconds it attacks 30% faster and moves 15% faster.',
          {'areq': LASHES, 'Blo1': 0.3, 'Blo2': 0.15, 'Blo3': 0.0, 'adur': 30.0, 'ahdu': 30.0, 'acdn': 1.0, 'amcs': 25, 'abuf': WHIP_BUFF}, off=True)
    spell('AGcw', 'ACcv', 'Crushing Wave', 'W', 0, 2, I('sk_crushing'),
          'A wave rolls out from its trident: 75 damage to each enemy in its way (450 in all).|n|n%s 12 seconds.' % CD,
          {'Ucs1': 75.0, 'Ucs2': 450.0, 'Ucs3': 800.0, 'Ucs4': 250.0, 'acdn': 12.0, 'amcs': 100, 'amat': FX('wave')})
    spell('AGel', 'ACwe', 'From the Depths', 'D', 1, 2, I('sk_depths'),
          'Calls a Sea Elemental that fights for 65 seconds.|n|n%s 45 seconds.' % CD, {'areq': DEPTHS, 'acdn': 45.0, 'amcs': 150})
    passive('AGdb', 'ACbh', 'Deep Bash', 2, 1, I('sk_bash'),
            'One blow in seven deals 25 more damage and stuns for 2 seconds (1 on heroes).', {'Hbh1': 15.0, 'Hbh3': 25.0, 'adur': 2.0, 'ahdu': 1.0})
    # ---- the Siren
    parasite = ('A parasite of the deep eats at an enemy: 5 damage a second for 30 seconds. If the enemy dies with it, a minion of water rises '
                'from the body.')
    spell('AGpa', 'ANpa', 'Parasite', 'Q', 0, 2, I('sk_parasite'), parasite, {'auar': BTN % 'Parasite', 'ipmu': MINIONS[0]}, off=True)
    spell('AGfa', 'ACfu', 'Ice Armor', 'W', 1, 2, I('sk_ice'),
          'Ice covers a friend for 45 seconds: 3 more armor, and enemies that strike it in melee are slowed for 5 seconds.',
          {'areq': SIREN_TR, 'arqa': '1'}, off=True)
    spell('AGgy', 'ACcy', 'Geyser', 'E', 2, 2, I('sk_geyser'),
          'A column of water carries an enemy on the ground into the air for 12 seconds (6 on heroes). It can neither act nor be hurt there.'
          '|n|n%s 10 seconds.' % CD,
          {'areq': SIREN_TR, 'arqa': '2', 'adur': 12.0, 'ahdu': 6.0, 'acdn': 10.0, 'amcs': 100, 'abuf': GEYSER_BUFF + ',' + GEYSER_BUFF2})
    spell('AGtp', 'ANcl', 'Tide Pool', 'T', 3, 2, I('sk_pool'),
          'Calls the sea up through the ground: for 40 seconds the land within 400 (500 at High Tide) is flooded like the '
          'land round a building of the Naga.|n|n%s 25 seconds.' % CD,
          dict(cast('rainofchaos', 2, True), acdn=25.0, amcs=75, aran=700.0, aare=400.0, aani='spell'))
    # ---- the Mind Flayer
    spell('AGcf', 'Acrs', 'Confusion', 'W', 0, 2, I('sk_confusion'),
          'Dark thoughts cloud the eyes of an enemy: for 15 seconds (10 on heroes) 70% of its attacks miss.',
          {'areq': FLAYER_TR, 'arqa': '1', 'Crs': 0.7, 'adur': 15.0, 'ahdu': 10.0, 'amcs': 50, 'abuf': DAZE_BUFF}, off=True)
    spell('AGhy', 'ANcl', 'Hypnosis', 'E', 1, 2, I('sk_hypnosis'),
          'Takes hold of the mind of an enemy: it serves you as long as the Mind Flayer holds it. Costs 10 mana a second; ends when it is farther '
          'than 1500 away. Only living units up to level 5, no heroes.|n|n%s 5 seconds.' % CD,
          dict(cast('doom', 1), Ncl1=60.0, areq=FLAYER_TR, arqa='2', acdn=5.0, amcs=10, aran=1000.0, atar='air,ground,enemy,neutral,organic,nonhero',
               aani='spell'))
    passive('AGtr', 'ACev', 'Transport', 2, 1, I('sk_transport'), 'Its blows throw the target back, at most once in 4 seconds.', {'Eev1': 0.0})
    passive('AGos', 'ACev', 'Over Your Shoulder', 3, 1, I('sk_shoulder'),
            'It is hard to strike what is behind you: 40% of the attacks against it miss, and it may step behind the attacker, deal 30 damage and '
            'stun it for 2 seconds (1 on heroes), at most once in 6 seconds.', {'Eev1': 0.0})
    # ---- the Coral Gardener
    spell('AGbp', 'ACif', 'Bubble Protection', 'Q', 0, 2, I('sk_bubbles'),
          'Three bubbles float round a friend for 15 seconds. They take up to 80 damage for it before they burst.',
          {'Inf1': 0.0, 'Inf2': 0, 'Inf3': 500.0, 'Inf4': 0.0, 'adur': 15.0, 'ahdu': 15.0, 'acdn': 3.0, 'amcs': 50, 'abuf': BUBBLE_BUFF}, off=True)
    spell('AGes', 'ANcl', 'Energy Shield', 'W', 1, 2, I('sk_energy'),
          'A shield of living lightning takes 200 damage for a friend. It bursts when it breaks or after 40 seconds: 100 damage to the enemies '
          'within 250.|n|n%s 10 seconds.' % CD,
          dict(cast('antimagicshell', 1), areq=GARDENER_TR, arqa='1', acdn=10.0, amcs=100, aran=800.0, atar='air,ground,friend,self,vuln,invu',
               aani='spell'))
    spell('AGse', 'ANcl', 'Spell Eater', 'E', 2, 2, I('sk_eater'),
          'An Old One opens its eye for 15 seconds. It eats the spells enemies pay mana for within 600: they fail, the caster is hurt for 40 damage '
          'per level of the caster (at most 200) and cannot cast for 3 seconds.|n|n%s 45 seconds.' % CD,
          dict(cast('stasistrap', 2, True), areq=GARDENER_TR, arqa='2', acdn=45.0, amcs=200, aran=500.0, aare=600.0, aani='spell'))
    # ---- shells, beasts
    passive('AGrs', 'ACsk', 'Resistant Shell', 2, 1, I('sk_resist'), 'Spells do less to it: they last shorter and hurt less.', {'areq': RESIST})
    passive('AGhs', 'Assk', 'Hardened Shell', 3, 1, I('sk_hard'), 'Its shell takes 8 damage off every attack (at least 3 gets through).',
            {'areq': HARD, 'Ssk1': 100.0, 'Ssk2': 3.0, 'Ssk3': 8.0})
    spell('AGam', 'Andm', 'Abolish Magic', 'B', 0, 2, I('sk_abolish'),
          'Washes good magic off an enemy and bad magic off a friend; deals 300 damage to summoned units.', {'areq': ABOLISH, 'amcs': 50}, off=True)
    passive('AGpl', 'ANbh', 'Paralysis', 2, 1, I('sk_paralysis'),
            'A quarter of its blows against flying units stun them for 2 seconds.',
            {'areq': PARALYSIS, 'Hbh1': 25.0, 'Hbh3': 0.0, 'adur': 2.0, 'ahdu': 1.0, 'atar': 'air'})
    # ---- buildings
    passive('AGqg', 'AHab', "The Queen's Gaze", 1, 2, I('sk_gaze'),
            'Friends within 900 regain 0.75 more mana a second, and nothing within 1100 can hide from her eyes.', {'aare': 900.0})
    spell('AGgt', 'ANcl', 'Tidestone of Golganneth', 'T', 1, 2, I('sk_tidestone'),
          'The queen lifts the Tidestone and the sea rushes in anywhere on the map: 80 damage to the enemies within 700, and for '
          '40 seconds the land there is flooded as at the highest tide - it slows enemies and drowns their buildings at any '
          'hour.|n|n%s 180 seconds.' % CD,
          dict(cast('volcano', 2, True), acdn=180.0, amcs=0, aran=99999.0, aare=700.0, aani='stand'))
    # ---- the Staff of Bubbles
    ability(recs, 'AGbs', 'AIbl', {'anam': 'Bubble Blockade', 'Ibl1': BLOCKADE, 'adur': 8.0, 'aran': 300.0, 'acdn': 5.0})


# --------------------------------------------------------------------------- units
FALLS = {}                      # unit id: the key of the model whose death it has to be given time for (_falls)


def _units(recs):
    inv = 'Aihn'
    ups = lambda *a: ','.join(a + (BACKPACK,))
    # the stock units these are made from are tinted and scaled; our models are not
    plain = {'uclr': 255, 'uclg': 255, 'uclb': 255}
    hide = 'AGwd,'

    def U(nid, base, name, mk, x, y, key, tip, f):
        FALLS[nid] = mk
        _unit(recs, nid, base, name, M(mk), I(mk), x, y, key, tip, dict(plain, **dict({'ureq': '', 'uaen': 1, 'uhpr': 0.75}, **f)))
    walk = lambda v: {'uwal': float(v), 'urun': float(v)}
    launch = lambda x, y, z, sea=10: {'ulpx': float(x), 'ulpy': float(y), 'ulpz': float(z), 'ulsz': float(sea)}

    # ---- workers. The slave harvests, builds and mends like a peasant (its base)
    U(SLAVE, 'hpea', "Mur'gul Slave", 'slave', 0, 0, 'S', "Train Mur'gul @Slave", {
        'umvt': 'amph', 'uabi': 'Ahar,Ahrp,AGfl', 'usnd': 'murloc', 'uhpm': 240, 'uhpr': 0.25, 'usca': 1.15, 'upgr': ','.join([QUOTA, 'Rguv', FLAKE]),
        'ubui': ','.join([HALL1, GROUNDS, PENS, VAULT, CORAL, ALTAR, SHRINE, HATCHERY, TOWER, STATUE, MARKET]),
        '_text': "A mur'gul in the service of the naga. Gathers gold and lumber, raises and mends the buildings of the Naga. "
                 "Crosses deep water."})
    # ---- the Slave Pens
    U(REAVER, 'nnmg', "Mur'gul Reaver", 'reaver', 0, 0, 'R', "Train Mur'gul @Reaver", {
        'usca': 1.2, 'ussc': 1.3, 'uabi': 'AGts,AGfl,' + hide + inv, 'uhpm': 400, 'udef': 0, 'ugol': 120, 'ulum': 0, 'ufoo': 2, 'ubld': 18, 'ua1b': 17, 'ua1d': 1, 'ua1s': 4,
        'ua1c': 1.6, 'umvs': 270, 'upgr': ups(RANGED, SHELL, FLAKE),
        '_text': "A mur'gul driven into battle by the lash. Cheap and quick to train; melee. Plants Tentacle Spies."})
    U(MASTER, 'nmyr', 'Naga Slavemaster', 'slavemaster', 1, 0, 'L', 'Train Naga S@lavemaster', dict(walk(290), **{
        'usca': 0.9, 'ussc': 1.65, 'uimz': 75.0, 'uabi': 'AGsh,AGwh,' + hide + inv, 'uhpm': 620, 'udef': 2, 'ugol': 175, 'ulum': 30, 'ufoo': 3, 'ubld': 30, 'ulev': 3,
        'ua1b': 18, 'ua1d': 1, 'ua1s': 6, 'ua1c': 1.7, 'ua1r': 200, 'uacq': 500.0, 'umvs': 270, 'umpm': 250, 'umpi': 125, 'umpr': 0.8,
        'ureq': HALL2, 'upgr': ups(MELEE, PLATE, LASHES),
        '_text': 'Master of the pens. Shackles weakened enemies and creeps, so they serve the Naga, and drives friends on with his '
                 'whip.'}))
    # ---- the Spawning Grounds: the guards of the naga
    U(MYRMIDON, 'nmyr', 'Naga Myrmidon', 'myrmidon', 0, 0, 'M', 'Train Naga @Myrmidon', dict(walk(290), **{
        'usca': 0.9, 'ussc': 1.65, 'uimz': 75.0, 'uabi': 'AGen,AGsu,AGfl,' + hide + inv, 'uhpm': 1080, 'udef': 2, 'ugol': 225, 'ulum': 55, 'ufoo': 4, 'ubld': 40, 'ua1b': 32, 'ua1d': 1, 'ua1s': 7,
        'ua1c': 1.9, 'umvs': 270, 'ureq': HALL2, 'upgr': ups(MELEE, PLATE, DIVE, NETS, FLAKE),
        '_text': 'The backbone of the armies of the deep, with a trident. Can learn to throw nets and to strike from under water.'}))
    U(SNAPDRAGON, 'nsnp', 'Snap Dragon', 'snapdragon', 1, 0, 'D', 'Train Snap @Dragon', dict(launch(0, 65, 48), **{
        'usca': 0.48, 'ussc': 1.9, 'uwal': 110.0, 'urun': 190.0, 'uabi': 'Aspo,AGsu,AGrs,' + hide + inv, 'uhpm': 500, 'ugol': 200, 'ulum': 25, 'ufoo': 3, 'ubld': 26, 'ua1b': 24, 'ua1d': 1, 'ua1s': 5,
        'ua1c': 2.0, 'ua1r': 550, 'umvs': 320, 'ureq': PENS, 'upgr': ups(RANGED, SHELL, DIVE, RESIST),
        '_text': 'A beast of the reefs that spits venom at land and air units; the venom slows. Can learn to hide under water.'}))
    U(GUARD, 'nnrg', 'Naga Royal Guard', 'royalguard', 2, 0, 'G', 'Train Naga Royal @Guard', dict(walk(360), **{
        'usca': 1.15, 'ussc': 2.1, 'uimz': 95.0, 'uabi': 'AGcw,AGel,AGdb,ACrk,AGsu,' + hide + inv, 'uhpm': 1350, 'udef': 5, 'ugol': 550, 'ulum': 175, 'ufoo': 8, 'ubld': 60, 'ua1t': 'chaos', 'ua1b': 45,
        'ua1d': 2, 'ua1s': 7, 'ua1c': 1.7, 'umvs': 320, 'umpm': 500, 'umpi': 250, 'umpr': 1.25, 'ureq': HALL3, 'upgr': ups(MELEE, PLATE, DIVE, DEPTHS),
        '_text': 'A guard of Queen Azshara. Sends crushing waves, stuns, shrugs off spells, strikes from under water and can learn to call Sea Elementals. '
                 '|n|n|cffffcc00You can have only 2 of them.|r'}))
    # ---- the Shrine of Azshara: casters
    U(SIREN, 'nnsw', 'Naga Siren', 'siren', 0, 0, 'S', 'Train Naga @Siren', dict(walk(245), **dict(launch(2, 100, 88, 21), **{
        'usca': 0.9, 'udp1': 0.53, 'ubs1': 0.6, 'ussc': 1.35, 'uimz': 75.0, 'uabi': 'AGpa,AGfa,AGgy,AGtp,' + hide + inv, 'uhpm': 350, 'ugol': 130, 'ulum': 20, 'ufoo': 2, 'ubld': 28, 'umpm': 200, 'umpi': 75, 'umpr': 0.667,
        'ua1m': FX('sirenbolt'), 'upgr': ups(SIREN_TR),
        '_text': 'She sends parasites into enemies and calls pools of the sea; once trained she covers friends in ice (Adept) and lifts enemies on a geyser '
                 '(Master).'})))
    U(FLAYER, 'nnsw', 'Mind Flayer', 'mindflayer', 1, 0, 'F', 'Train Mind @Flayer', dict(walk(200), **dict(launch(0, 45, 45), **{
        'usca': 1.5, 'ussc': 1.3, 'usnd': 'Hydralisk', 'uimz': 60.0, 'uabi': 'AGcf,AGhy,AGtr,AGos,' + hide + inv, 'uhpm': 285, 'ugol': 155, 'ulum': 30, 'ufoo': 2, 'ubld': 30, 'umpm': 200,
        'umpi': 75, 'umpr': 0.667, 'ua1b': 6, 'ua1d': 1, 'ua1s': 4, 'udp1': 0.55, 'ubs1': 0.6, 'ua1m': FX('mindbolt'), 'ua1z': 1800, 'umvs': 270, 'upgr': ups(FLAYER_TR),
        '_text': 'A horror of the deep that preys on minds. Its blows throw the target back, attacks on it miss; once trained it confuses enemies (Adept) and '
                 'takes hold of them (Master).'})))
    U(GARDENER, 'nnsw', 'Coral Gardener', 'gardener', 2, 0, 'C', 'Train @Coral Gardener', dict(walk(220), **dict(launch(0, 95, 85), **{
        'usca': 0.8, 'ussc': 1.6, 'usnd': 'NagaMyrmidon', 'ushw': 180.0, 'ushh': 180.0, 'ushx': 80.0, 'ushy': 80.0, 'uimz': 85.0, 'ucol': 32.0, 'uabi': 'AGbp,AGes,AGse,AGhs,' + hide + inv,
        'uhpm': 550, 'udef': 4, 'udty': 'large', 'ugol': 190, 'ulum': 40, 'ufoo': 3, 'ubld': 30, 'umpm': 200, 'umpi': 75, 'umpr': 0.667, 'ua1t': 'pierce', 'ua1b': 17, 'ua1d': 1, 'ua1s': 5,
        'ua1m': FX('spine'), 'ua1z': 1300, 'ureq': HALL2 + ',' + MARKET, 'upgr': ups(PLATE, HARD, GARDENER_TR),
        '_text': 'A keeper of the living reefs who hurls spines. His bubbles take blows for friends; once trained he makes shields of lightning (Adept) and calls '
                 'an Old One that eats spells (Master).'})))
    # ---- the Deepcoil Hatchery: beasts of the deep
    U(TURTLE, 'nhyc', 'Dragon Turtle', 'turtle', 0, 0, 'T', 'Train Dragon @Turtle', dict(launch(0, 85, 65, -30), **{
        'usca': 0.58, 'ussc': 2.4, 'uwal': 110.0, 'urun': 190.0, 'uabi': 'Advc,ACdv,ANth,AGrs,AGhs,AGwd', 'uhpm': 750, 'udef': 1, 'ugol': 320, 'ulum': 65, 'ufoo': 5, 'ubld': 45, 'uaen': 3, 'umvs': 270,
        'ua1t': 'pierce', 'ua1w': 'missile', 'ua1b': 22, 'ua1d': 1, 'ua1s': 4, 'ua1c': 1.75, 'ua1r': 480, 'ua1g': 'ground,debris,item,ward', 'ua1m': FX('turtleshot'),
        'ua2t': 'siege', 'ua2w': 'missile', 'ua2b': 62, 'ua2d': 1, 'ua2s': 18, 'ua2c': 1.8, 'ua2r': 450, 'ua2g': 'structure,tree', 'ua2m': FX('turtleshot'),
        'udp1': 0.7, 'ubs1': 0.3, 'udp2': 0.7, 'ubs2': 0.3, 'uwu2': 1,
        'upgr': ','.join([MELEE, PLATE, RESIST, HARD]),
        '_text': 'A living fortress. Hurls boiling water that crushes buildings, swallows enemies whole and wounds those that strike it. Cannot hit air units.'}))
    U(COUATL, 'nwgs', 'Couatl', 'couatl', 1, 0, 'C', 'Train @Couatl', dict(walk(280), **dict(launch(0, 75, 120), **{
        'usca': 0.8, 'uabi': 'AGam,' + inv, 'uhpm': 525, 'udef': 3, 'ugol': 235, 'ulum': 30, 'ufoo': 3, 'ubld': 35, 'ua1b': 34, 'ua1d': 2, 'ua1s': 5, 'ua1c': 1.8,
        'ua1r': 450, 'udp1': 0.45, 'umvs': 350, 'umpm': 200, 'umpi': 75, 'umpr': 0.667, 'upgr': ups(RANGED, SHELL, ABOLISH),
        '_text': 'A winged serpent of the storm. Flies; attacks land and air units and can learn to dispel magic.'})))
    U(SHARKRAY, 'nwgs', 'Sharkray', 'sharkray', 2, 0, 'K', 'Train Shar@kray', dict(walk(400), **dict(launch(0, 125, 95), **{
        'usca': 0.9, 'ussc': 2.0, 'umvh': 80.0, 'usnd': 'FacelessOne', 'uabi': 'AGpl', 'umpm': 0, 'umpi': 0, 'uhpm': 1050, 'udef': 3, 'udty': 'large', 'ugol': 290, 'ulum': 70, 'ufoo': 4, 'ubld': 45, 'ulev': 5,
        'uaen': 3, 'umvs': 400, 'ua1t': 'normal', 'ua1w': 'normal', 'ua1b': 100, 'ua1d': 1, 'ua1s': 16, 'ua1c': 1.05, 'ua1r': 128, 'ua1g': 'air', 'udp1': 0.6, 'ubs1': 0.37, 'ucs1': 'WoodHeavyBash',
        'urb1': 300.0, 'ua2t': 'magic', 'ua2w': 'missile', 'ua2b': 21, 'ua2d': 1, 'ua2s': 4, 'ua2c': 2.2, 'ua2r': 300, 'ua2g': 'ground,structure,debris,item,ward', 'udp2': 0.633, 'ubs2': 0.7,
        'urb2': 250.0, 'ua2m': FX('voltbolt'), 'ua2z': 1100, 'uwu2': 1, 'ureq': HALL3 + ',' + PENS, 'upgr': ','.join([MELEE, PLATE, PARALYSIS]),
        '_text': 'A hunter of the open sea that swims through the air. Tears flying units apart; against the ground it has only sparks. Fast.'})))
    # ---- what Queen Azshara calls (ANwm), and the wards
    for nid, name, mk, f in ((MINIONS[0], 'Watery Minion', 'slave', {'uhpm': 340, 'udef': 2, 'ua1b': 15, 'ua1s': 4, 'usca': 1.1}),
                             (MINIONS[1], 'Watery Reaver', 'reaver', {'uhpm': 520, 'udef': 4, 'ua1b': 24, 'ua1s': 6, 'usca': 1.25, 'ussc': 1.3}),
                             (MINIONS[2], 'Watery Mage', 'reaver', {
                                 'uhpm': 560, 'udef': 3, 'ua1b': 34, 'ua1s': 8, 'usca': 1.35, 'ussc': 1.4, 'ua1t': 'magic', 'ua1w': 'missile', 'ua1r': 600, 'uacq': 700.0, 'ua1z': 1100,
                                 'ua1m': FX('witchbolt'), 'ua1g': 'ground,structure,debris,air,item,ward', 'ulpy': 40.0, 'ulpz': 70.0})):
        U(nid, 'ncfs', name, mk, 0, 0, None, '', dict({
            'uclr': 95, 'uclg': 190, 'uclb': 255, 'uabi': '', 'ua1d': 1, 'ua1c': 1.35, 'umvs': 300, 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'upgr': '', 'umvt': 'amph',
            '_text': "A mur'gul of living water."}, **f))
    U(SPY, 'oeye', 'Tentacle Spy', 'spy', 0, 0, None, '', {
        'uaen': 0, 'uhpr': 0.0, 'usca': 0.8, 'usnd': 'FacelessOne', 'uclr': 255, '_text': 'An eye of the Old God on the watch.'})
    U(EATER, 'ohwd', 'Old One', 'eater', 0, 0, None, '', {
        'uaen': 0, 'uhpr': 0.0, 'uhpm': 500, 'usca': 0.9, 'ussc': 1.6, 'uimz': 80.0, 'ucol': 32.0, 'usid': 900, 'usin': 900, 'uabi': '', 'usnd': 'FacelessOne',
        '_text': 'Eats the spells enemies cast near it.'})
    # ---- the pools: what floods dry land for a while (NG_Pool)
    for nid, name, mk in ((POOL, 'Tide Pool', 'pool'), (FLOOD, 'The Tidestone', 'tidestone'), (PUDDLE, 'Puddle', 'puddle')):
        _unit(recs, nid, 'ncop', name, M(mk), I('sk_pool'), 0, 0, None, '', {
            'uabi': 'Avul,Aloc', 'usca': 1.0, 'ureq': '', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'uhpm': 500, '_text': 'The sea, called up.'})

    # ---- buildings: the places of the Human build menu
    def B(nid, base, name, mk, x, y, key, tip, f):
        _unit(recs, nid, base, name, M(mk), I(mk), x, y, key, tip, dict({
            'udtm': 2.8, 'ureq': '', 'uani': '', 'ubsl': 'NagaConstructionLoop', 'uspa': FX('collapse'), 'usca': 1.0, 'upgr': REEF + ',Rgfo'},
            **f))
    hall = {'utra': SLAVE, 'ures': TIDE_UP + ',' + BACKPACK, 'uabi': 'Abdl,Argl'}
    flood = ' Floods the land round it.'
    B(HALL1, 'htow', 'Temple of Tides', 'hall1', 0, 0, 'T', 'Build @Temple of Tides', dict(hall, **{
        'uupt': HALL2, 'udep': HALL2 + ',' + HALL3, 'usnd': 'TempleOfTides',
        '_text': "The heart of a Naga city. Trains Mur'gul Slaves and takes in gold and lumber." + flood}))
    B(HALL2, 'hkee', "Queen's Court", 'hall2', 0, 2, 'U', "@Upgrade to Queen's Court", dict(hall, **{
        'uupt': HALL3, 'udep': HALL3, 'usnd': 'TempleOfTides', '_text': 'The second tier of the Naga: the court where the queen passes '
        'her decrees.' + flood}))
    B(HALL3, 'hcas', 'The Eternal Palace', 'hall3', 0, 2, 'U', '@Upgrade to The Eternal Palace', dict(hall, **{
        'uabi': 'Abdl,Argl,AGgt', 'uupt': '', 'ureq': ALTAR, 'usnd': 'TempleOfTides',
        '_text': "The third tier of the Naga: Azshara's palace in Nazjatar. Holds the Tidestone of Golganneth." + flood}))
    B(GROUNDS, 'hbar', 'Spawning Grounds', 'grounds', 1, 0, 'G', 'Build Spawning @Grounds', {
        'utra': ','.join([MYRMIDON, SNAPDRAGON, GUARD]), 'ures': ','.join([NETS, DIVE, DEPTHS]), 'usnd': 'SpawningGrounds', 'ugol': 170, 'ulum': 60,
        '_text': 'Trains Naga Myrmidons, Snap Dragons and Royal Guards.' + flood})
    B(PENS, 'hlum', 'Slave Pens', 'pens', 2, 0, 'P', 'Build Slave @Pens', {
        'utra': REAVER + ',' + MASTER, 'ures': ','.join([LASHES, QUOTA, FLAKE]), 'usnd': 'CoralBed', 'ugol': 130, 'ulum': 20,
        '_text': "Holds the slaves of the deep: trains Mur'gul Reavers and the Slavemasters who drive them. Takes in lumber." + flood})
    B(VAULT, 'hbla', 'Steamvault', 'steamvault', 3, 0, 'V', 'Build Steam@vault', {
        'ures': ','.join([MELEE, RANGED, PLATE, SHELL, REEF]), 'usnd': 'TidalGuardian', 'ugol': 140, 'ulum': 60,
        '_text': 'The pumps of the Coilfang, turned into a forge. Betters the weapons and armor of the Naga.' + flood})
    B(CORAL, 'hhou', 'Coral Bed', 'coral', 0, 1, 'C', 'Build @Coral Bed', {
        'uabi': 'Abds', 'ufma': 10, 'ugol': 150, 'ulum': 30, 'ubld': 40, 'uhpm': 550, 'usnd': 'CoralBed',
        '_text': 'Gives 10 food, and 10 gold in manapearls each time the sea ebbs.' + flood})
    B(ALTAR, 'halt', 'Altar of the Depths', 'altar', 1, 1, 'A', 'Build @Altar of the Depths', {
        'utra': ','.join(HEROES), 'usnd': 'AltarOfDepths', '_text': 'Summons and revives the heroes of the Naga.' + flood})
    B(SHRINE, 'hars', 'Shrine of Azshara', 'shrine', 2, 1, 'S', 'Build @Shrine of Azshara', {
        'utra': ','.join([SIREN, FLAYER, GARDENER]), 'ures': ','.join([SIREN_TR, FLAYER_TR, GARDENER_TR]), 'ureq': HALL2, 'usnd': 'ShrineOfAzshara', 'ugol': 160, 'ulum': 120,
        '_text': 'Trains Naga Sirens, Mind Flayers and Coral Gardeners.' + flood})
    B(HATCHERY, 'harm', 'Deepcoil Hatchery', 'hatchery', 3, 1, 'H', 'Build Deepcoil @Hatchery', {
        'utra': ','.join([TURTLE, COUATL, SHARKRAY]), 'ures': ','.join([RESIST, HARD, PARALYSIS, ABOLISH]), 'ureq': HALL2 + ',' + PENS, 'usnd': 'SpawningGrounds', 'ugol': 160, 'ulum': 130,
        '_text': 'Beasts of the deep hatch here: Dragon Turtles, Couatls and Sharkrays.' + flood})
    B(TOWER, 'hgtw', 'Tidal Guardian', 'tower', 0, 2, 'N', 'Build Tidal Guardia@n', {
        'uabi': 'Abds', 'ubsl': 'NagaConstructionLoop', 'uupt': TOWER2, 'usnd': 'TidalGuardian', 'ugol': 110, 'ulum': 60, 'ubld': 45, 'uhpm': 500,
        'ua1b': 21, 'ua1d': 1, 'ua1s': 9, 'ua1c': 1.1, 'ua1r': 700, 'ulpz': 200.0, 'ua1m': FX('guardianbolt'), 'uaen': 1,
        '_text': 'A worm of the deep in a pool. Shoots land and air units; can become a Voltscale Guardian.' + flood})
    B(TOWER2, 'hatw', 'Voltscale Guardian', 'tower2', 0, 2, 'V', 'Upgrade to @Voltscale Guardian', {
        'uabi': 'Abds,Adt1', 'usnd': 'TidalGuardian', 'ugol': 180, 'ulum': 110, 'ubld': 45, 'uhpm': 650, 'ua1b': 24, 'ua1d': 1, 'ua1s': 10, 'ua1c': 1.1,
        'ua1r': 800, 'ua1w': 'mbounce', 'utc1': 3, 'udl1': 0.35, 'ua1t': 'magic', 'ulpz': 220.0, 'ua1m': FX('voltbolt'), 'uaen': 1, 'ureq': VAULT,
        '_text': 'An electric worm of the deep. Its lightning leaps to 3 enemies, and it sees the unseen.' + flood})
    B(STATUE, 'hhou', 'Statue of Azshara', 'statue', 1, 2, 'Z', 'Build Statue of A@zshara', {
        'uabi': 'Abds,AGqg,Adt1', 'ufma': 0, 'ugol': 150, 'ulum': 60, 'ubld': 40, 'uhpm': 650, 'usnd': 'AltarOfDepths', 'ureq': HALL2,
        '_text': 'A likeness of the queen. Floods far more land than other buildings, gives mana to friends near it and sees the unseen.'})
    B(MARKET, 'hvlt', 'Drowned Market', 'market', 2, 2, 'K', 'Build Drowned Mar@ket', {
        'usnd': 'ShrineOfAzshara', 'umki': ','.join(['hslv', 'plcl', STAFF, 'phea', 'pman', 'stwp', ORB, SCEPTER]),
        '_text': 'Sells what the sea has swallowed: potions, orbs and the Staff of Bubbles.' + flood})
    B(BLOCKADE, 'hgtw', 'Bubble Blockade', 'blockade', 0, 0, None, '', {
        'uabi': '', 'uaen': 0, 'uupt': '', 'udtm': 1.5, 'uspa': '', 'ubld': 6, 'uhpm': 1000, 'udef': 0, 'uhrt': 'always', 'uhpr': -3.0, 'ugol': 0, 'ulum': 0, 'upgr': '', 'usnd': 'TidalGuardian',
        '_text': 'A great bubble out of a Staff of Bubbles: it bars the way until it bursts, and it wets the land round it.'})

    # ---- heroes
    hero_base = dict(plain, urq1=HALL2, urq2=HALL3, urqc=3, upru=1)

    def H(nid, base, cls, proper, mk, x, key, tip, prim, st, ag, it, abil, f):
        FALLS[nid] = mk
        g = dict(hero_base, umvt='amph', upro=proper, upra=prim, ustr=st[0], ustp=st[1], uagi=ag[0], uagp=ag[1], uint=it[0], uinp=it[1],
                 uhab=abil, uabi='AInv,AGwd', ureq='')
        g.update(f)
        _unit(recs, nid, base, cls, M(mk), I(mk), x, 0, key, tip, g)
    H(VASHJ, 'Emoo', 'Coilfang Matron', 'Lady Vashj', 'vashj', 0, 'V', 'Summon Lady @Vashj', 'AGI', (18, 1.9), (22, 1.8), (17, 2.2),
      'AGv1,AGv2,AGv3,AGv4', dict(HB.DAY, **dict(walk(295), **dict(launch(-7, 80, 138, 54), **{
          'usca': 1.1, 'ussc': 1.8, 'usnd': 'SeaWitch', 'udp1': 0.5, 'ubs1': 0.5, 'ua1m': FX('vasharrow'), 'ua1r': 600, 'ua1z': 1200, 'uimz': 90.0,
          '_text': "Ranged hero, Matron of the Coilfang and once Azshara's handmaiden. Lightning, arrows of ice and the storm of "
                   "Serpentshrine. |n|nCan learn Forked Lightning, Static Charge, Frost Arrows and Tempest of Serpentshrine."}))))
    H(AZSHARA, 'Hblm', 'Queen of the Naga', 'Queen Azshara', 'azshara', 1, 'Z', 'Summon Queen A@zshara', 'INT', (17, 1.9), (15, 1.4), (24, 3.0),
      'AGa1,AGa2,AGa3,AGa4', dict(walk(270), **dict(launch(0, 150, 115, 30), **{
          'usca': 1.0, 'ussc': 1.7, 'usnd': 'NagaSiren', 'udp1': 0.5, 'ubs1': 0.7, 'ua1m': FX('queenbolt'), 'ua1r': 600, 'ua1z': 1100, 'uimz': 100.0, 'umvs': 290,
          '_text': "Ranged caster, the queen who sold her people to the Old God rather than drown. Healing seas, the arms of N'Zoth, servants of water and arcane light. "
                   "|n|nCan learn Ocean Healing, Touch of N'Zoth, Summon Watery Minion and Judgment of the Queen."})))
    H(WAVERIDER, 'Hpal', 'Naga Waverider', 'Shayra Starfin', 'waverider', 2, 'W', 'Summon Naga @Waverider', 'STR', (25, 2.9), (15, 1.6), (15, 1.6),
      'AGr1,AGr2,AGr3,AGr4', dict(walk(350), **{
          'usca': 1.0, 'ussc': 1.9, 'usnd': 'Runner', 'ucs1': 'MetalMediumChop', 'ushw': 200.0, 'ushh': 200.0, 'ushx': 90.0, 'ushy': 90.0, 'uimz': 110.0, 'umvs': 320,
          '_text': 'Melee hero on a serpent of the storm. Draws the enemies to her, gives their blows back and heals those who fight beside her. |n|nCan learn Bubble '
                   'Blast, Retribution, Abnegation Aura and Aqua Dash.'}))
    H(NAJENTUS, 'Hpal', 'High Warlord', "Naj'entus", 'najentus', 3, 'J', "Summon High Warlord Na@j'entus", 'STR', (26, 3.0), (12, 1.2), (14, 1.5),
      'AGn1,AGn2,AGn3,AGn4', dict(walk(270), **{
          'usca': 1.0, 'ussc': 2.0, 'usnd': 'NagaRoyalGuard', 'uimz': 100.0, 'umvs': 280,
          '_text': 'Melee hero, the warlord who held the gates of the Black Temple. Spines that impale, and a shield of water that turns blows '
                   'back. |n|nCan learn Impaling Spine, Needle Spines, Tidal Burst and Tidal Shield.'}))


def _falls(recs, made):
    """the game cuts a unit's death off at `udtm`: as long as the model takes to fall"""
    import rf_kit
    for nid, mk in FALLS.items():
        d = made.get(M(mk)[:-4] + '.mdx')
        if d:
            w3o.set_field(recs, nid, 'udtm', 2, max((e - s) / 1000.0 for n, s, e in rf_kit.sequences(d) if n.lower().startswith('death') and 'alternate' not in n.lower()))


# --------------------------------------------------------------------------- upgrades
def _upgrades(recs):
    for x, (nid, base, name, text, icons) in enumerate((
            (MELEE, 'Rhme', 'Tridents of the Deep', "attack damage of the Myrmidons, Slavemasters, Royal Guards, Dragon Turtles and Sharkrays", 'up_melee'),
            (RANGED, 'Rhra', "Mur'gul Axes and Fangs", "attack damage of the Mur'gul Reavers, Snap Dragons and Couatls", 'up_ranged'),
            (PLATE, 'Rhar', 'Coral Plate', 'armor of the Myrmidons, Slavemasters, Royal Guards, Coral Gardeners, Dragon Turtles and Sharkrays', 'up_armor'),
            (SHELL, 'Rhla', 'Bone Shields and Scales', "armor of the Mur'gul Reavers, Snap Dragons and Couatls", 'up_shell'))):
        names = [name, 'Improved ' + name, 'Advanced ' + name]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s' % n for n in names], 'gub1': ['Increases the %s.' % text] * 3, 'greq': TIERS,
            'gar1': [I('%s%d' % (icons, i)) for i in (1, 2, 3)], 'gbpx': x, 'gbpy': 0})
    for nid, base, unit, key, x, icon, texts in (
            (SIREN_TR, 'Rhst', 'Siren', 'R', 0, 'siren',
             ('Sirens learn Ice Armor, and gain mana and hit points.', 'Sirens learn Geyser, and gain more mana and hit points.')),
            (FLAYER_TR, 'Rhpt', 'Mind Flayer', 'M', 1, 'flayer',
             ('Mind Flayers learn Confusion, and gain mana and hit points.', 'Mind Flayers learn Hypnosis, and gain more mana and hit points.')),
            (GARDENER_TR, 'Rhpt', 'Coral Gardener', 'G', 2, 'gardener',
             ('Coral Gardeners learn Energy Shield, and gain mana and hit points.', 'Coral Gardeners learn Spell Eater, and gain more mana and hit points.'))):
        names = ['%s Adept Training' % unit, '%s Master Training' % unit]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % key) for n in names], 'ghk1': [key, key], 'gub1': list(texts),
            'gar1': [I('rs_%s%d' % (icon, i)) for i in (1, 2)], 'gbpx': x, 'gbpy': 2, 'greq': ['', HALL3]})

    def one(nid, name, key, x, icon, text, req, cost, f=None):
        upgrade(recs, nid, 'Rhfs', dict({
            'gnam': name, 'gtp1': 'Research %s [%s]' % (name, Y % key), 'ghk1': key, 'gub1': text, 'gar1': icon, 'gbpx': x, 'gbpy': 2, 'greq': req, 'glvl': 1,
            'gglb': cost[0], 'glmb': cost[1], 'gtib': cost[2]}, **(f or {})))
    one(NETS, 'Fishing Nets', 'E', 0, I('sk_net'), 'Naga Myrmidons learn to throw nets that hold enemies and pull flying units to the ground.', HALL2, (50, 75, 40))
    one(DIVE, 'Submerge', 'B', 1, I('sk_submerge'), 'Myrmidons, Snap Dragons and Royal Guards learn to dive out of sight in the flood and in deep water.', HALL2, (50, 50, 40))
    one(DEPTHS, 'From the Depths', 'H', 2, I('sk_depths'), 'Royal Guards learn to call a Sea Elemental that fights beside them.', HALL3, (175, 50, 45))
    one(LASHES, 'Cruel Lashes', 'C', 0, I('sk_whip'), 'Slavemasters learn Crack the Whip.', HALL2, (50, 100, 40))
    one(FLAKE, 'Flake Regeneration', 'F', 2, I('rs_flake'), "The scales of the Mur'gul Reavers, Mur'gul Slaves and Naga Myrmidons grow back: they heal much faster.", '', (125, 55, 30),
        {'gef1': 'rhpr', 'gba1': 2.0, 'gmo1': 0.0})
    one(RESIST, 'Resistant Shell', 'R', 0, I('rs_resist'), 'Snap Dragons and Dragon Turtles learn to shrug off spells.', '', (100, 125, 45))
    one(HARD, 'Hardened Shell', 'H', 1, I('rs_hard'), 'Attacks do less damage to Dragon Turtles and Coral Gardeners.', HALL3, (100, 150, 45))
    one(PARALYSIS, 'Paralysis', 'P', 2, I('rs_paralysis'), 'Sharkrays learn to paralyse flying enemies.', HALL3, (150, 75, 45))
    one(ABOLISH, 'Abolish Magic', 'A', 3, I('rs_abolish'), 'Couatls learn to wash magic off friends and enemies.', '', (50, 50, 45))
    names = ["Overseer's Quota", "Overseer's Burden"]
    upgrade(recs, QUOTA, 'Rhlh', {
        'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'Q') for n in names], 'ghk1': ['Q', 'Q'],
        'gub1': ["Mur'gul Slaves carry 10 more lumber.", "Mur'gul Slaves carry another 10 more lumber."],
        'gar1': [I('up_lumber1'), I('up_lumber2')], 'gbpx': 1, 'gbpy': 2, 'greq': [HALL2, HALL3]})
    names = ['Living Reef', 'Growing Reef', 'Ancient Reef']
    upgrade(recs, REEF, 'Rhac', {
        'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'F') for n in names], 'ghk1': ['F'] * 3,
        'gub1': ['Coral grows over the walls: more armor and hit points for the buildings of the Naga.'] * 3,
        'gar1': [I('up_reef%d' % i) for i in (1, 2, 3)], 'gbpx': 0, 'gbpy': 2, 'greq': TIERS})
    names = ['Rising Tide', 'Drowning Tide']
    upgrade(recs, TIDE_UP, 'Rhfs', {
        'glvl': 2, 'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'R') for n in names], 'ghk1': ['R', 'R'],
        'gub1': ['The flood round every building and pool of the Naga reaches 10% farther.',
                 'The flood round every building and pool of the Naga reaches 20% farther.'],
        'gar1': [I('rs_tide1'), I('rs_tide2')], 'gbpx': 1, 'gbpy': 1, 'greq': [HALL2, HALL3], 'gglb': 150, 'gglm': 50, 'glmb': 100, 'glmm': 50,
        'gtib': 60, 'gtim': 15})


# --------------------------------------------------------------------------- the stock requirements
def _equivalents(u):
    """the stock researches and items the Naga use need a Keep / Castle / Arcane Vault: their halls and market count"""
    for sid, extra in (('hkee', [HALL2, HALL3]), ('hcas', [HALL3]), ('hvlt', [MARKET])):
        rec = u.get(sid)
        if rec is None:
            rec = u[sid] = {'base': sid, 'table': 0, 'mods': []}
            u['_order'].append(sid)
        have = {m[0]: m[2] for m in rec['mods']}
        cur = [x for x in (have.get('udep') or '').split(',') if x and x != '_']
        w3o.set_field(u, sid, 'udep', 3, ','.join(cur + [x for x in extra if x not in cur]))


# --------------------------------------------------------------------------- buffs
def _buffs(h):
    for bid, base, name, text, art, at, icon in (
            (TIDE_BUFF, 'BUau', 'The Tide', 'In the flood of the Naga: moves faster and heals.', FX('wake'), 'origin', 'sk_pool'),
            (DIVE_BUFF, 'BOwk', 'Submerged', 'Under water: it cannot be seen, moves faster and heals.', FX('wake'), 'origin', 'sk_submerge'),
            (WHIP_BUFF, 'Bblo', 'Under the Lash', 'Driven on by the whip: attacks and moves faster.', FX('lash'), 'overhead', 'sk_whip'),
            (SLOW_BUFF, 'Basl', 'High Tide', 'Wading through the flood of the Naga: moves slower.', FX('wake'), 'origin', 'sk_tidestone'),
            # the bubbles themselves: ng_code.j NG_Guard
            (BUBBLE_BUFF, 'Binf', 'Bubble Protection', 'Bubbles take the next blows for it.', '', 'origin', 'sk_bubbles'),
            (MUTE_BUFF, 'BNso', 'Spell Eaten', 'An Old One has eaten its spell: it cannot cast.', FX('daze'), 'overhead', 'sk_eater'),
            (DAZE_BUFF, 'Bcrs', 'Confusion', 'Dark thoughts cloud its eyes: 70% of its attacks miss.', FX('daze'), 'overhead', 'sk_confusion')):
        w3o.new_object(h, bid, base, [('fnam', 3, name), ('ftip', 3, name), ('fube', 3, text), ('ftat', 3, art), ('fta0', 3, at),
                                      ('fart', 3, I(icon))])
    for bid, base in ((GEYSER_BUFF, 'Bcyc'), (GEYSER_BUFF2, 'Bcy2')):       # it rides on the model's point "sprite first"
        w3o.new_object(h, bid, base, [('fnam', 3, 'Geyser'), ('ftip', 3, 'Geyser'), ('fube', 3, 'Carried into the air by a column of water.'), ('feat', 3, FX('lift')),
                                      ('fart', 3, I('sk_geyser'))])


# --------------------------------------------------------------------------- items
def _items(t):
    for nid, base, name, tip, key, x, y, text, f in (
            (STAFF, 'tgrh', 'Staff of Bubbles', 'Purchase Staff of @Bubbles', 'B', 2, 0,
             'Raises a Bubble Blockade: a great bubble with 1000 hit points that bars the way, wets the land round it and slowly runs dry. Can be used twice.',
             {'iabi': 'AGbs', 'icid': 'AGbs', 'iuse': 2, 'igol': 150, 'ilum': 0, 'isto': 2, 'istr': 90, 'isst': 0, 'ilev': 1, 'iico': I('it_staff'), 'ureq': ''}),
            (ORB, 'ofro', 'Orb of Water', 'Purchase Orb of @Water', 'W', 3, 0,
             "Adds 6 bonus cold damage to the attack of a hero, and the hero's attacks also hit air units. An attack slows its target.",
             {'igol': 400, 'isto': 1, 'istr': 120, 'isst': 0, 'ureq': HALL3}),
            (SCEPTER, 'rots', 'Scepter of the Sea', 'Purchase Scepter of the S@ea', 'E', 3, 1,
             "Calls mur'gul of living water to fight for you. Can be used 5 times.", {'igol': 200, 'isto': 1, 'istr': 120, 'isst': 0, 'ureq': HALL3})):
        VD.obj(t, nid, base, dict({'unam': name, 'utip': VD.hot(tip), 'uhot': key, 'utub': text, 'ides': text, 'ubpx': x, 'ubpy': y}, **f))


# --------------------------------------------------------------------------- apply
def apply(w3a_bytes, w3u_bytes, w3q_bytes, w3h_bytes, w3t_bytes):
    a = w3a.parse(w3a_bytes)
    u = w3o.parse(w3u_bytes)
    q = VD._parse(w3q_bytes, w3a)
    h = w3o.parse(w3h_bytes)
    t = VD._parse(w3t_bytes, w3o)
    _abilities(a)
    _units(u)
    _falls(u, files())
    _upgrades(q)
    _equivalents(u)
    _buffs(h)
    _items(t)
    return w3a.write(a), w3o.write(u), w3a.write(q), w3o.write(h), w3o.write(t)


def files():
    return NA.files()
