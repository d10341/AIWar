"""The High Elves: a ninth race, picked in the lobby with Handicap 50% (object data; the script is he_code.j).

apply(w3a, w3u, w3q, w3h, w3t) -> the same five     files() -> the imports (he_assets.py)

Asked for 2026-12-24 (memory project-naga-race): "if you can, bring in the other two races of that map too" - the map "Playable
Nerubian - High Elf - Naga races (Reforged HD only)". Its beings and its way to fight are the pattern; numbers are fitted to the
other races here, and texts, hero names and the script are new.

Lore: the high elves of Quel'Thalas live from the light of the Sunwell. They build in white stone, gold and blue; rangers and
Farstriders guard their forests, magisters and priests their towns, and golems carry their stones.

How they play
  * BLESSING OF THE SUN: by day their elves have more hit points and take less damage; by night only near a source of light. So
    they strike by day, and by night they fight where they have brought light: Captive Suns (a spell of their halls), Sunstones,
    golems and towers that store sunlight, priests who carry the light of the Sunwell to a friend.
  * LIGHT MELD: rangers, archers, lynx riders and spellblades vanish in the light.
  * ENGINEERS: at most two. Each brings in three times the lumber, is a lumber drop on two legs, and only they build the towers
    and the magic barricades. So the race is rich in lumber, and pays with it.
  * SUN FURY TOWERS burn everything by day, are weak by night, and call a Sunlancer now and then.
  * BLADES THAT BIND: spellblades slow, chain and weaken single enemies; swordsmen raise shields against spells.

ids: units hE01..hE15, Captive Sun hE18, hawk hE19, Sunfire Elemental hE38, Sunstone hE39, buildings hE20..hE37, heroes HZ01..
HZ04, abilities AZ**, upgrades RZ01..RZ20, buffs BHZ*, items IZ01..IZ02. The Arcane Phoenix is the Highborne's (hB12). The
buildings take the places of the Human ones they are made from (as the Highborne's do).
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
import ng_data as ND
import he_assets as EA

Y = VD.Y
BTN = VD.BTN
tips, learn = VD.tips, VD.learn
upgrade, _unit, ability = HB.upgrade, HB._unit, ND.ability
M = EA.model_path
I = EA.icon_path
FX = EA.fx_path
CD = Y % 'Cooldown:'

# --------------------------------------------------------------------------- ids
(WORKER, ENGINEER, SWORDSMAN, ARCHER, FARSTRIDER, LYNX, BALLISTA, SPELLBLADE, GOLEM, PRIEST, ADEPT, BREAKER, SUNHAWK, WYRM, LANCER) = (
    'hE%02d' % i for i in range(1, 16))
CAPTIVE, HAWK, ELEMENTAL, SUNSTONE = 'hE18', 'hE19', 'hE38', 'hE39'
(HALL1, HALL2, HALL3, FARM, ALTAR, GARRISON, MILL, FORGE, ATELIER, SANCTUM, SPIRE, GARDEN, GUARD, HIGHGUARD, SKY, HIGHSKY, SUNFURY, BARRICADE) = (
    'hE%02d' % i for i in range(20, 38))
PYROMANCER, SWORDMASTER, MAGE, RANGER = 'HZ01', 'HZ02', 'HZ03', 'HZ04'
HEROES = [PYROMANCER, SWORDMASTER, MAGE, RANGER]
HALLS = [HALL1, HALL2, HALL3]
(MELEE, RANGED, PLATE, LEATHER, SHIELD, FEROCITY, BOWS, RAPID, HAWKS, WOOD, WALLS, BOLTS, STORED, MOTIVE, OIL, BLADE_TR, PRIEST_TR, ADEPT_TR, TOUCH,
 BLIND) = ('RZ%02d' % i for i in range(1, 21))
(CARRY_BUFF, SUPPRESS_BUFF, NATURE_BUFF, FIRE_BUFF, FROST_BUFF, BANE_BUFF, MOTIVE_BUFF, CHAIN_BUFF, WATCH_BUFF, BARRIER_BUFF, BLAZE_BUFF, GLARE_ART, TOUCH_BUFF) = (
    'BHZ%s' % c for c in '123456789ABCD')
STONE, ORB = 'IZ01', 'IZ02'
TIERS = ['', HALL2, HALL3]
BACKPACK = 'Rhpm'

# the Blessing of the Sun: this much more life, this much less damage taken (percent)
BLESS_LIFE, BLESS_GUARD = 15, 12
# how far light reaches: Sun Fury Tower, golem, Captive Sun, Sunstone, Sun Ray; how much harder the tower hits while it is lit
LIGHT = {'@R_TOWER@': 700, '@R_GOLEM@': 500, '@R_CAPTIVE@': 750, '@R_STONE@': 600, '@R_RAY@': 500}
FURY = 2.5
CAPTIVE_TIME, STONE_TIME = 45, 60


def code(j):
    """he_code.j with the numbers of this file"""
    marks = {'@LIFE@': '%.2f' % (BLESS_LIFE / 100.0), '@GUARD@': '%.2f' % (1.0 - BLESS_GUARD / 100.0), '@FURY@': '%.1f' % FURY, '@CAPTIVE@': '%.1f' % CAPTIVE_TIME,
             '@STONE@': '%.1f' % STONE_TIME}
    marks.update({k: '%.1f' % v for k, v in LIGHT.items()})
    for mark, text in marks.items():
        assert mark in j, mark
        j = j.replace(mark, text)
    return j


def merge(*parts):
    """one dict; a later part wins"""
    out = {}
    for p in parts:
        out.update(p)
    return out


# --------------------------------------------------------------------------- abilities
def cast(order, target, area=False):
    """a Channel (ANcl) spell: 0 no target, 1 a unit, 2 a point; its effect is in he_code.j HE_OnSpell"""
    return {'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 3 if area else 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': order}


SUNLESS = ('By night an elf has the Blessing only near a source of light: a Captive Sun, a Sunstone, the golems and Sun Fury Towers that store sunlight - or '
           'while a priest has laid Carry the Light on it.')


def _abilities(recs):
    def hero(nid, base, name, key, x, icon, lines, learn_text, fields):
        f = dict(fields)
        f.update({'anam': name, 'aher': 1, 'abpx': x, 'abpy': 2, 'aart': icon, 'arar': icon, 'areq': ''})
        f.update(tips(name, key, lines))
        f.update(learn(name, key, learn_text, x))
        f.update({'alev': 1, 'arlv': 6} if len(lines) == 1 else {'alev': 3, 'arlv': 1, 'alsk': 2})
        ability(recs, nid, base, f)

    def spell(nid, base, name, key, x, y, icon, text, fields, off=False, other=None):
        """a spell of a unit or building; off: it can cast itself (autocast); other: (icon, name, text) of its second button"""
        i = name.lower().find(key.lower())
        tip = name[:i] + Y % name[i] + name[i + 1:] if i >= 0 else '%s [%s]' % (name, Y % key)
        f = {'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'ahky': key, 'atp1': tip, 'aub1': text, 'areq': ''}
        if off:
            f.update({'aut1': tip, 'auu1': text + '|n|nRight-click to stop casting it by itself.', 'aubx': x, 'auby': y, 'auhk': key, 'auar': icon})
            f['aub1'] += '|n|nRight-click to cast it by itself.'
        if other:
            f.update({'auar': other[0], 'aut1': '%s [%s]' % (other[1], Y % key), 'auu1': other[2], 'aubx': x, 'auby': y, 'auhk': key})
        ability(recs, nid, base, dict(f, **fields))

    def passive(nid, base, name, x, y, icon, text, fields=None):
        ability(recs, nid, base, dict({'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'atp1': name, 'aub1': text, 'areq': ''},
                                      **(fields or {'Eev1': 0.0})))

    # ---- the sun: he_code.j HE_SetLit gives an elf one of the two
    passive('AZsn', 'ACev', 'Blessing of the Sun', 2, 1, I('sk_sun'),
            'The sun shines on this elf: %d%% more hit points (heroes do not get them), %d%% less damage taken.|n|n%s' % (BLESS_LIFE, BLESS_GUARD, SUNLESS))
    passive('AZsd', 'ACev', 'Without the Sun', 2, 1, I('sk_nosun'),
            'No sun shines on this elf: it is without its Blessing (%d%% more hit points, %d%% less damage taken) until sunrise.|n|n%s' % (BLESS_LIFE, BLESS_GUARD, SUNLESS))
    spell('AZlm', 'ANwk', 'Light Meld', 'L', 1, 1, I('sk_meld'),
          'Vanishes in the light for 30 seconds and moves 10%% faster. The blow that ends it deals 25 more damage. Only where the sun shines on the elf.'
          '|n|n%s 90 seconds.' % CD, {'Owk1': 0.6, 'Owk2': 0.1, 'Owk3': 25.0, 'Owk4': 1, 'adur': 30.0, 'ahdu': 30.0, 'acdn': 90.0, 'amcs': 0})
    # ---- workers
    ability(recs, 'AZhl', 'Ahar', {'anam': 'Harvest (engineer)', 'Har1': 3, 'Har2': 30, 'Har3': 0, 'aub1': 'Gathers lumber from trees, three times as fast as others.'})
    # ---- the hall
    spell('AZev', 'ANcl', 'Evoke the Sun', 'V', 2, 2, I('sk_evoke'),
          'Calls a Captive Sun to any place your people can see. For %d seconds it burns the enemies near it and is a source of light for your elves.'
          '|n|n%s 140 seconds.' % (CAPTIVE_TIME, CD), dict(cast('rainoffire', 2, True), areq=HALL2, acdn=140.0, amcs=0, aran=99999.0, aare=300.0, aani='stand'))
    # ---- the garrison
    spell('AZss', 'Adef', 'Sunder Shield', 'D', 0, 2, I('sk_shield'),
          'Raises the shield: takes 40% less damage from piercing attacks and 60% less from magic, but moves much slower.',
          {'areq': SHIELD, 'Def1': 0.6, 'Def2': 1.0, 'Def3': 0.45, 'Def4': 0.0, 'Def5': 0.4, 'Def6': 0.0, 'Def7': 0.6, 'Def8': 1.0},
          other=(I('sk_shieldoff'), 'Lower the Shield', 'Lowers the shield, to move as fast as before.'))
    passive('AZrf', 'ACev', 'Rapid Fire', 0, 2, I('sk_rapid'), 'Shoots 20% faster.', {'areq': RAPID, 'Eev1': 0.0})
    spell('AZhk', 'ANsw', 'Hawk Companion', 'C', 1, 2, I('sk_hawk'),
          'Whistles for a hawk. It fights beside the Farstrider for 60 seconds and sees the unseen.|n|n%s 75 seconds.' % CD,
          {'areq': HAWKS, 'Hwe1': HAWK, 'Hwe2': 1, 'adur': 60.0, 'ahdu': 60.0, 'acdn': 75.0, 'amcs': 0})
    passive('AZcr', 'ACct', "Lynx's Ferocity", 0, 2, I('sk_crit'), 'The lynx and the lance strike together: 15% of the blows deal 2.5 times the damage.',
            {'areq': FEROCITY, 'Ocr1': 15.0, 'Ocr2': 2.5, 'Ocr3': 0.0, 'Ocr4': 0.0, 'Ocr5': 0})
    # ---- the atelier
    ability(recs, 'AZib', 'Aimp', {'anam': 'Arcane Bolts', 'aart': I('sk_bolt'), 'abpx': 0, 'abpy': 2, 'atp1': 'Arcane Bolts', 'areq': BOLTS,
                                   'aub1': 'Its bolts go through the first enemy on the ground and hit those behind it. It can also shoot at trees.'})
    passive('AZoi', 'ACev', 'Magical Oil', 2, 2, I('sk_oil'), 'Its joints and wheels are oiled with mana: it moves faster.', {'areq': OIL, 'Eev1': 0.0})
    spell('AZsu', 'Acrs', 'Suppress', 'U', 0, 2, I('sk_suppress'),
          'Breaks the will of an enemy to resist magic: for 40 seconds (15 on heroes) it takes 35% more damage from spells and magic attacks.',
          {'Crs': 0.0, 'adur': 40.0, 'ahdu': 15.0, 'acdn': 1.0, 'amcs': 40, 'aran': 600.0, 'abuf': SUPPRESS_BUFF}, off=True)
    passive('AZba', 'ACvs', 'Arcane Bane', 1, 2, I('sk_bane'), 'Its blades burn with arcane power: the target loses 4 hit points a second and moves half as fast for 2.5 seconds '
            '(1.5 on heroes).', {'areq': BLADE_TR, 'arqa': '1', 'Poi1': 4.0, 'Poi2': 0.0, 'Poi3': 0.5, 'adur': 2.5, 'ahdu': 1.5, 'abuf': BANE_BUFF, 'atar': 'air,ground,organic'})
    spell('AZbi', 'Amls', 'Arcane Chains', 'C', 2, 2, I('sk_bind'),
          'Binds an enemy on the ground (no hero) for as long as the Spellblade holds the chains, at most 12 seconds: it cannot move or attack and loses 12 hit '
          'points a second.|n|n%s 14 seconds.' % CD,
          {'areq': BLADE_TR, 'arqa': '2', 'mls1': 12.0, 'adur': 12.0, 'ahdu': 5.0, 'acdn': 14.0, 'amcs': 100, 'aran': 600.0, 'atar': 'enemies,ground,nonhero,organic',
           'abuf': 'Bmlc,' + CHAIN_BUFF})
    ability(recs, 'AZmo', 'Aakb', {'anam': 'Motivation', 'aart': I('sk_motive'), 'abpx': 0, 'abpy': 2, 'atp1': 'Motivation', 'areq': MOTIVE, 'Akb1': 0.1, 'aare': 700.0,
                                   'abuf': MOTIVE_BUFF, 'atat': '', 'aub1': 'Whoever fights beside such a giant fights harder: friends within 700 deal 10% more damage.'})
    passive('AZst', 'ACev', 'Stored Sunlight', 1, 2, I('sk_stored'),
            'Drinks in the sun by day and gives it back by night: it is a source of light for the elves near it.', {'areq': STORED, 'Eev1': 0.0})
    # ---- the sanctum
    spell('AZhe', 'Anh1', 'Mending Light', 'E', 0, 2, I('sk_mend'), 'Heals a friend by 30 hit points.', {'Hea1': 30.0, 'acdn': 1.0, 'amcs': 6, 'aran': 300.0}, off=True)
    ability(recs, 'AZdi', 'Adis', {'areq': PRIEST_TR, 'arqa': '1', 'abpx': 1, 'abpy': 2})
    spell('AZcl', 'Ainf', 'Carry the Light', 'F', 2, 2, I('sk_carry'),
          'Lays the light of the Sunwell on a friend for 45 seconds: 10% more damage, 3 more armor - and an elf keeps the Blessing of the Sun in it, by night too.',
          {'areq': PRIEST_TR, 'arqa': '2', 'Inf1': 0.1, 'Inf2': 3.0, 'Inf3': 500.0, 'Inf4': 0.0, 'adur': 45.0, 'ahdu': 45.0, 'acdn': 1.0, 'amcs': 40, 'abuf': CARRY_BUFF}, off=True)
    ability(recs, 'AZiv', 'Aivs', {'areq': ADEPT_TR, 'arqa': '1'})
    ability(recs, 'AZpm', 'Aply', {'areq': ADEPT_TR, 'arqa': '2'})
    # ---- the hawk spire
    spell('AZbs', 'Aclf', 'Blinding Glare', 'B', 0, 2, I('sk_blind'),
          'A glare as of noon over an area of 300: for 20 seconds the buildings in it that shoot from afar cannot see to shoot.|n|n%s 20 seconds.' % CD,
          {'areq': BLIND, 'adur': 20.0, 'ahdu': 20.0, 'acdn': 20.0, 'amcs': 100, 'aeff': GLARE_ART})
    spell('AZsh', 'Amls', 'Sun Shackles', 'C', 1, 2, I('sk_shackle'),
          'Chains a flying enemy with bands of light: it cannot move or attack and loses 25 hit points a second for up to 30 seconds (8 on heroes), as long as '
          'the Sunhawk holds it.', {'mls1': 25.0, 'adur': 30.0, 'ahdu': 8.0, 'acdn': 25.0, 'amcs': 75, 'aran': 550.0, 'abuf': 'Bmlc,' + CHAIN_BUFF})
    spell('AZms', 'ACmf', 'Mana Barrier', 'B', 0, 2, I('sk_barrier'), 'Its mana takes the blows for it: one mana for each point of damage.',
          {'Nms1': 1.0, 'Nms2': 1.0, 'amcs': 0, 'acdn': 5.0, 'abuf': BARRIER_BUFF},
          other=(I('sk_barrieroff'), 'Drop the Mana Barrier', 'Blows hurt its body again, not its mana.'))
    spell('AZmt', 'Arpm', 'Mana Touch', 'T', 1, 2, I('sk_touch'),
          'Gives 10 mana to 3 friends near it, for 9 of its own each. It lives by its mana: it stops at 200.',
          {'areq': TOUCH, 'Rej2': 10.0, 'Rpb4': 200.0, 'Rpb5': 3, 'Rpb6': 3, 'aare': 800.0, 'amcs': 9, 'abuf': TOUCH_BUFF}, off=True)
    # ---- the towers
    passive('AZsf', 'ACev', 'Sun Fury', 0, 2, I('sk_fury'),
            'The sun fills the tower: its bolts deal %.1f times their damage until sunset.' % FURY)
    passive('AZsy', 'ACev', 'Sun Fury (spent)', 0, 2, I('sk_nosun'),
            'The tower has no sun: only by day do its bolts deal %.1f times their damage. With Stored Sunlight it keeps its fury by night.' % FURY)
    spell('AZsl', 'ACwe', 'Summon Sunlancer', 'L', 2, 2, I('sk_lancer'),
          'Calls a Sunlancer for 50 seconds: an armored rider whose lance reaches those behind his target.|n|n%s 240 seconds.' % CD,
          {'Hwe1': LANCER, 'Hwe2': 1, 'adur': 50.0, 'ahdu': 50.0, 'acdn': 240.0, 'amcs': 0, 'achd': 0})
    ability(recs, 'AZla', 'ACce', {'anam': 'Sundering Lance', 'nca1': 0.4, 'aare': 150.0, 'aart': I('sk_lance'), 'abpx': 0, 'abpy': 2, 'atp1': 'Sundering Lance', 'areq': '',
                                   'aub1': '40% of the damage of each blow strikes the enemies within 150 of its target.'})
    ability(recs, 'AZbz', 'Apig', {
        'anam': 'Blaze', 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': I('sk_flame'), 'abpx': 0, 'abpy': 2, 'atp1': 'Blaze', 'areq': '', 'Eim1': 10.0, 'aare': 200.0,
        'aub1': 'Burns the enemies on the ground near it: 10 damage a second.', 'atar': 'ground,enemy,neutral,organic', 'abuf': BLAZE_BUFF, 'atat': ''})

    # ---- the Pyromancer
    hero('AZp1', 'ANcl', 'Fire Wall', 'Q', 0, I('sk_wall'),
         ['Raises a wall of fire %d long across his way for 8 seconds: the enemies on the ground in it burn for %d damage a second. Grows with his Intelligence.'
          '|n|n%s 12 seconds.' % (n, d, CD) for d, n in ((35, 400), (55, 500), (75, 600))],
         'A wall of fire.', dict(cast('flamestrike', 2), acdn=12.0, amcs=100, aran=700.0, aani='spell'))
    hero('AZp2', 'ANcl', 'Sunfire Elemental', 'W', 1, I('sk_elem'),
         ['Calls a warrior of sunfire for 50 seconds: %d hit points, %d damage a blow, and it burns the enemies near it.|n|n%s 30 seconds.' % (h, d, CD)
          for h, d in ((500, 22), (700, 31), (900, 40))],
         'Calls a warrior of sunfire.', dict(cast('waterelemental', 0), acdn=30.0, amcs=125, aani='spell'))
    hero('AZp3', 'ACev', 'Mantle of Flame', 'E', 2, I('sk_flame'),
         ['Fire answers those who strike him: %d%% of the attacks on him are paid back with a ball of fire for %d damage; one in five of them bursts and burns and '
          'stuns the enemies round it for a second. Grows with his Intelligence.' % (p, d) for p, d in ((20, 40), (25, 65), (30, 90))],
         'Fire answers those who strike him.', {'Eev1': [0.0, 0.0, 0.0]})
    hero('AZp4', 'ANcl', 'Sun Ray', 'R', 3, I('sk_ray'),
         ['A ray of the noon sun burns down for 6 seconds and creeps after the enemies: 200 damage where it strikes, then 90 a second within 250; buildings take half. '
          'It is a source of light. Grows with his Intelligence.|n|n%s 100 seconds.' % CD],
         'A burning ray of the noon sun.', dict(cast('volcano', 2, True), acdn=100.0, amcs=175, aran=900.0, aare=250.0, aani='spell'))
    # ---- the Sword Master
    hero('AZw1', 'ANcl', 'Rush', 'Q', 0, I('sk_rush'),
         ['Dashes up to %d ahead and cuts every enemy in his way for %d damage. Grows with his Strength.|n|n%s 10 seconds.' % (r, d, CD)
          for r, d in ((500, 80), (600, 140), (700, 200))],
         'Cuts his way through the enemies.', dict(cast('carrionswarm', 2), acdn=10.0, amcs=75, aran=900.0, aani='attack'))
    hero('AZw2', 'ANcl', 'Sandstorm', 'W', 1, I('sk_sand'),
         ['Three whirls of sand run ahead of him. Each deals %d damage to the enemies on the ground it meets and pushes them back; they are slowed for 3 seconds. Grows with '
          'his Strength.|n|n%s 11 seconds.' % (d, CD) for d in (45, 75, 105)],
         'Whirls of sand that push the enemies back.', dict(cast('shockwave', 2), acdn=11.0, amcs=90, aran=700.0, aani='attack,slam'))
    hero('AZw3', 'AOcr', 'Fatal Strike', 'E', 2, I('sk_fatal'),
         ['15%% of his blows deal %s times the damage.' % m for m in ('2', '2.75', '3.5')],
         'Some of his blows are fatal.', {'Ocr1': 15.0, 'Ocr2': [2.0, 2.75, 3.5]})
    hero('AZw4', 'AOww', 'Swordstorm', 'R', 3, I('sk_storm'),
         ['Turns into a storm of blades for 6 seconds: 110 damage a second to the enemies on the ground and buildings within 250. No spell can stop him.|n|n%s 110 seconds.' % CD],
         'A storm of blades.', {'Oww1': 110.0, 'Oww2': 0.0, 'adur': 6.0, 'ahdu': 6.0, 'acdn': 110.0, 'amcs': 175, 'aare': 250.0})
    # ---- the Arcane Mage
    hero('AZa1', 'ANcl', 'Frost Eruption', 'Q', 0, I('sk_frost'),
         ['Ice bursts out of the ground in an area of 250: %d damage; enemies on the ground are frozen for %s seconds (heroes half as long), flying ones slowed for 4. '
          'Grows with his Intelligence.|n|n%s 11 seconds.' % (d, s, CD) for d, s in ((80, '1.5'), (135, '2'), (190, '2.5'))],
         'Ice bursts out of the ground.', dict(cast('blizzard', 2, True), acdn=11.0, amcs=105, aran=700.0, aare=250.0, aani='spell'))
    hero('AZa2', 'ANcl', 'Arcane Disruption', 'W', 1, I('sk_disrupt'),
         ['Turns the flow of magic in a unit. An enemy loses up to %d mana and %d hit points, and half a hit point more for each mana lost; a friend gets %d mana and %d hit points. '
          'Grows with his Intelligence.|n|n%s 7 seconds.' % (m, h, m, h, CD) for m, h in ((80, 55), (130, 90), (180, 125))],
         'Takes mana and life from an enemy, gives them to a friend.',
         dict(cast('soulburn', 1), acdn=7.0, amcs=60, aran=650.0, atar='air,ground,enemy,friend,neutral,vuln,organic', aani='spell'))
    hero('AZa3', 'ACev', 'Algid Aura', 'E', 2, I('sk_algid'),
         ['The cold of high peaks is round him: every %s seconds a ring of frost runs out from him, %d damage to the enemies within 550, slowed for 2 seconds. '
          'Grows with his Intelligence.'
          % (t, d) for t, d in (('5', 20), ('4.5', 32), ('4', 44))],
         'Rings of frost run out from him.', {'Eev1': [0.0, 0.0, 0.0]})
    hero('AZa4', 'AHpx', 'Arcane Phoenix', 'R', 3, HB.I('phoenix'),
         ['Calls an Arcane Phoenix. It burns its foes and slowly burns itself; when it dies it becomes an egg and is born again.|n|n%s 150 seconds.' % CD],
         'Calls an Arcane Phoenix.', {'Hwe1': HB.PHOENIX, 'Hwe2': 1, 'acdn': 150.0, 'amcs': 175})
    # ---- the Ranger
    hero('AZr1', 'Aroa', "Nature's Blessing", 'Q', 0, I('sk_nature'),
         ['The woods guard her friends: for %d seconds those within 500 take 20%% less damage and regain %d hit points a second.|n|n%s 20 seconds.' % (t, h, CD)
          for t, h in ((10, 4), (12, 7), (14, 10))],
         'Guards and heals the friends near her.',
         {'Roa1': 0.0, 'Roa2': 0, 'Roa3': [4.0, 7.0, 10.0], 'Roa4': 0.0, 'adur': [10.0, 12.0, 14.0], 'ahdu': [10.0, 12.0, 14.0], 'acdn': 20.0, 'amcs': 75, 'aare': 500.0,
          'atar': 'air,ground,friend,self', 'abuf': NATURE_BUFF, 'acat': '', 'atat': '', 'aani': 'spell'})
    hero('AZr2', 'ANia', 'Sunfire Arrows', 'W', 1, I('sk_arrow'),
         ['Arrows that burn. Each one that hits the same target adds %d more damage than the one before; if it dies burning, it bursts for %d damage. Costs 6 mana a shot.'
          % (d, b) for d, b in ((4, 40), (7, 65), (10, 90))],
         'Arrows that burn hotter with every hit.',
         {'Nic1': [4.0, 7.0, 10.0], 'Nic2': [40.0, 65.0, 90.0], 'Nic3': 120.0, 'Nic4': [20.0, 32.0, 45.0], 'Nic5': 220.0, 'adur': 3.0, 'ahdu': 3.0, 'amcs': 6, 'aran': 600.0,
          'amat': FX('firearrow'), 'abuf': FIRE_BUFF, 'auar': I('sk_arrow'), 'aubx': 1, 'auby': 2, 'auhk': 'W'})
    ability(recs, 'AZr3', 'AOae', merge({
        'anam': "Watcher's Aura", 'aher': 1, 'abpx': 2, 'abpy': 2, 'aart': I('sk_watch'), 'arar': I('sk_watch'), 'alev': 3, 'arlv': 1, 'alsk': 2, 'areq': '',
        'Oae1': 0.0, 'Oae2': [0.07, 0.14, 0.21], 'aare': 900.0, 'abuf': WATCH_BUFF, 'atat': ''}, tips("Watcher's Aura", 'E', [
            'Under her eyes hands are steady: friends within 900 attack %d%% faster.' % p for p in (7, 14, 21)]), learn("Watcher's Aura", 'E', 'Friends near her attack faster.', 2)))
    hero('AZr4', 'AEfk', 'Multishot', 'R', 3, I('sk_multi'),
         ['Looses an arrow at every enemy within 800 of her: 200 damage each.|n|n%s 80 seconds.' % CD],
         'An arrow for every enemy.', {'Efk1': 200.0, 'Efk2': 99999.0, 'Efk3': 0, 'aare': 800.0, 'acdn': 80.0, 'amcs': 150, 'amat': FX('firearrow'), 'amsp': 1300, 'acat': '',
                                       'aani': 'spell'})
    # ---- what the script casts
    ability(recs, 'AZfr', 'AHtb', {                             # frozen by the Frost Eruption; level 4: the burst of the Mantle of Flame
        'anam': 'High Elf (stun)', 'aher': 0, 'alev': 4, 'arlv': 0, 'Htb1': 0.0, 'adur': [1.5, 2.0, 2.5, 1.0], 'ahdu': [0.75, 1.0, 1.25, 0.5], 'acdn': 0.0, 'amcs': 0,
        'aran': 99999.0, 'amat': '', 'amsp': 5000, 'atar': 'air,ground,enemy,neutral,organic,mechanical', 'areq': '', 'abuf': [FROST_BUFF] * 3 + ['BPSE']})
    # ---- the Sunstone (used like a potion; he_code.j puts it down)
    ability(recs, 'AZit', 'AIsp', {'anam': 'Sunstone', 'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': 10.0})


# --------------------------------------------------------------------------- units
FALLS = {}                      # unit id: the key of the model whose death it has to be given time for (_falls)
AIR_GROUND = 'ground,structure,debris,air,item,ward'
ON_GROUND = 'ground,structure,debris,item,ward'


def _units(recs):
    inv = 'Aihn'
    ups = lambda *a: ','.join(a + (BACKPACK,))
    plain = {'uclr': 255, 'uclg': 255, 'uclb': 255}

    def U(nid, base, name, mk, x, y, key, tip, *f):
        FALLS[nid] = mk
        f = merge(plain, HB.DAY, {'ureq': '', 'uaen': 1, 'utyp': 'peon' if nid in (WORKER, ENGINEER) else '', 'ubui': '', 'uspa': ''}, *f)
        _unit(recs, nid, base, name, M(mk), f.pop('uico', None) or I(mk), x, y, key, tip, f)
    walk = lambda v: {'uwal': float(v), 'urun': float(v)}
    launch = lambda y, z, x=0: {'ulpx': float(x), 'ulpy': float(y), 'ulpz': float(z), 'ulsz': 10.0}
    shade = lambda w, back=None: {'ushw': float(w), 'ushh': float(w), 'ushx': float(back or w * .42), 'ushy': float(back or w * .42)}
    strike = lambda b, d, s, cd, hit, back=.5: {'ua1b': b, 'ua1d': d, 'ua1s': s, 'ua1c': cd, 'udp1': hit, 'ubs1': back}
    pay = lambda gold, lumber, food, time: {'ugol': gold, 'ulum': lumber, 'ufoo': food, 'ubld': time}
    body = lambda hp, armor, kind, speed: {'uhpm': hp, 'udef': armor, 'udty': kind, 'umvs': speed}
    mana = lambda most, first, rate: {'umpm': most, 'umpi': first, 'umpr': rate}
    shoot = lambda art, r, speed, kind='pierce', at=AIR_GROUND: {'ua1t': kind, 'ua1w': 'missile', 'ua1r': r, 'uacq': float(max(r, 600)), 'ua1g': at, 'ua1m': FX(art), 'ua1z': speed}
    fly = lambda high, low=0.0: {'umvt': 'fly', 'umvh': float(high), 'umvf': float(low), 'udea': 0, 'utar': 'air', 'ushu': 'ShadowFlyer'}

    # ---- workers
    U(WORKER, 'hpea', 'Elven Artisan', 'worker', 0, 0, 'A', 'Train Elven @Artisan', walk(200), shade(110), strike(4, 1, 2, 2.0, .42), body(200, 0, 'medium', 200),
      pay(75, 0, 1, 15), {
          'usca': 0.95, 'ussc': 1.0, 'uabi': 'Ahar,Ahrp', 'usnd': 'BloodElfWorker', 'upgr': WOOD,
          'ubui': ','.join([HALL1, GARRISON, MILL, FORGE, FARM, ALTAR, SANCTUM, ATELIER, SPIRE, GARDEN]),
          '_text': 'Gathers gold and lumber, raises and mends the buildings of the High Elves. Towers and barricades are the work of the Engineers.'})
    U(ENGINEER, 'hpea', 'Sunstone Engineer', 'engineer', 1, 0, 'E', 'Train Sunstone @Engineer', walk(200), shade(110), strike(6, 1, 3, 1.8, .42), body(320, 1, 'medium', 220),
      pay(145, 20, 1, 24), {
          'usca': 1.0, 'ussc': 1.05, 'uabi': 'AZhl,Ahrp,Arlm', 'usnd': 'BloodElfEngineer', 'upgr': '', 'ubui': ','.join([GUARD, SKY, SUNFURY, BARRICADE]),
          '_text': 'Brings in three times the lumber of an Artisan, and other elves can drop their lumber with him wherever he stands. Builds towers and '
                   'magic barricades. You can have two Engineers.'})
    # ---- the Sunguard Garrison
    U(SWORDSMAN, 'hfoo', 'Silvermoon Swordsman', 'swordsman', 0, 0, 'S', 'Train Silvermoon @Swordsman', walk(250), shade(140), strike(11, 1, 3, 1.35, .46),
      body(385, 2, 'large', 270), pay(130, 0, 2, 20), {
          'usca': 1.0, 'ussc': 1.1, 'uabi': 'AZss,' + inv, 'usnd': 'HighElfSwordsman', 'ucs1': 'MetalMediumSlice', 'upgr': ups(MELEE, PLATE, SHIELD),
          '_text': 'Melee fighter behind a tall shield. Can learn Sunder Shield, which turns away arrows and spells.'})
    U(ARCHER, 'earc', 'Silvermoon Archer', 'archer', 1, 0, 'A', 'Train Silvermoon @Archer', walk(250), shade(120), launch(60, 75), strike(15, 1, 3, 1.5, .68, .3),
      shoot('arrow', 500, 1400), body(225, 0, 'medium', 270), pay(120, 15, 2, 20), {
          'usca': 0.95, 'ussc': 1.0, 'uabi': 'AZlm,AZrf,' + inv, 'usnd': 'Archer', 'upgr': ups(RANGED, LEATHER, BOWS, RAPID),
          '_text': 'Shoots land and air units. Vanishes in sunlight. Can learn to shoot farther and faster.'})
    U(FARSTRIDER, 'earc', 'Farstrider', 'waywatcher', 2, 0, 'F', 'Train @Farstrider', walk(270), shade(120), launch(60, 78), strike(18, 1, 5, 1.6, .68, .3),
      shoot('arrow', 550, 1500), body(420, 1, 'medium', 290), pay(195, 40, 3, 27), {
          'usca': 1.0, 'ussc': 1.1, 'uabi': 'AZlm,AZrf,AZhk,' + inv, 'usnd': 'HighElfSwordsman', 'ureq': HALL2 + ',' + MILL, 'upgr': ups(RANGED, LEATHER, BOWS, RAPID, HAWKS),
          '_text': 'A ranger who hunts far from home. Shoots land and air units. Vanishes in sunlight. Can learn to call a hawk.'})
    U(LYNX, 'hkni', 'Lynx Rider', 'lynxrider', 3, 0, 'L', 'Train @Lynx Rider', walk(330), shade(190), strike(24, 1, 7, 1.4, .60), body(610, 3, 'medium', 370),
      pay(215, 55, 3, 32), {
          'usca': 1.0, 'ussc': 1.5, 'uabi': 'AZlm,AZcr,' + inv, 'usnd': 'Sylvanus', 'ucs1': 'MetalHeavySlice', 'ureq': HALL2 + ',' + FORGE, 'upgr': ups(MELEE, PLATE, FEROCITY),
          '_text': 'The fastest rider of the woods. Melee. Vanishes in sunlight. Can learn to strike fatal blows.'})
    # ---- the Arcane Atelier
    U(BALLISTA, 'ebal', 'Thalassian Ballista', 'ballista', 0, 0, 'B', 'Build Thalassian @Ballista', walk(230), shade(200), launch(80, 80), strike(36, 1, 18, 3.4, .1, 1.7),
      body(300, 2, 'large', 220), pay(200, 85, 3, 45), {
          'usca': 0.9, 'ussc': 2.0, 'uabi': 'AZib,AZoi', 'ureq': '', 'ua1m': FX('bolt'), 'ua1z': 1400, 'uma1': 0.0, 'usnd': 'Ballista',
          'upgr': ','.join([RANGED, PLATE, BOLTS, OIL]),
          '_text': 'Long-range siege weapon, terrible against buildings. Can learn to shoot through several enemies. Cannot hit air units.'})
    U(SPELLBLADE, 'hsor', 'Spellblade', 'spellblade', 1, 0, 'P', 'Train S@pellblade', walk(320), shade(120), strike(9, 1, 2, 0.95, .27, .4), body(400, 1, 'medium', 330),
      pay(185, 55, 3, 30), mana(200, 100, .8), {
          'usca': 0.95, 'ussc': 1.05, 'uabi': 'AZlm,AZsu,AZba,AZbi,' + inv, 'udaa': 'AZsu', 'usnd': 'Sorceress', 'ua1t': 'normal', 'ua1w': 'normal', 'ua1m': '', 'ua1r': 90, 'uacq': 500.0,
          'ua1g': ON_GROUND, 'ucs1': 'MetalLightSlice', 'upgr': ups(MELEE, LEATHER, BLADE_TR),
          '_text': 'A quick fighter with arcane blades, made to hunt one enemy down: breaks its resistance to magic and, once trained, slows it with every '
                   'blow (Adept) and binds it with chains (Master). Vanishes in sunlight.'})
    U(GOLEM, 'hmtt', 'Sunstone Golem', 'golem', 2, 0, 'G', 'Build Sunstone @Golem', walk(220), shade(230), strike(30, 1, 9, 1.9, .42), body(1050, 5, 'large', 250),
      pay(250, 120, 5, 48), {
          'usca': 0.62, 'ussc': 2.0, 'uabi': 'AZmo,AZst,AZoi', 'usnd': 'RockGolem', 'umsl': '', 'ureq': HALL3, 'uarm': 'Metal', 'upgr': ','.join([MELEE, PLATE, STORED, MOTIVE, OIL]),
          'uaen': 3, 'ua1t': 'normal', 'ua1w': 'normal', 'ua1r': 128, 'uacq': 500.0, 'ua1g': 'ground,debris,item,ward', 'ua1m': '', 'ucs1': 'RockHeavyBash',
          'ua2t': 'siege', 'ua2w': 'normal', 'ua2b': 46, 'ua2d': 1, 'ua2s': 12, 'ua2c': 2.0, 'ua2r': 128, 'ua2g': 'structure', 'ua2m': '', 'udp2': .42, 'ubs2': .5, 'ucs2': 'RockHeavyBash',
          'uwu2': 1,
          '_text': 'A giant of white stone and gold with a sunstone in its breast. Hard to break; tears buildings down. Can learn to give light by night and to spur '
                   'on its friends. Cannot hit air units.'})
    # ---- the Sanctum of the Sun
    U(PRIEST, 'hmpr', 'Sunwell Priest', 'priest', 0, 0, 'P', 'Train Sunwell @Priest', walk(230), shade(120), launch(60, 80), strike(7, 1, 2, 2.0, .5), shoot('holy', 600, 900, 'magic'),
      body(265, 0, 'none', 270), pay(130, 20, 2, 27), {
          'usca': 0.95, 'ussc': 1.0, 'uabi': 'AZhe,AZdi,AZcl,' + inv, 'udaa': 'AZhe', 'usnd': 'Priest', 'ureq': '', 'upgr': ups(PRIEST_TR),
          '_text': 'Heals friends; once trained he dispels magic (Adept) and lays the light of the Sunwell on friends (Master).'})
    U(ADEPT, 'hsor', 'Arcane Adept', 'adept', 1, 0, 'A', 'Train Arcane @Adept', walk(230), shade(140), launch(70, 85), strike(9, 1, 3, 1.75, .5), shoot('spark', 600, 900, 'magic'),
      body(295, 0, 'none', 270), pay(150, 30, 2, 29), {
          'usca': 1.0, 'ussc': 1.05, 'uabi': 'Aslo,AZiv,AZpm,' + inv, 'usnd': 'BloodElfSorceror', 'ureq': '', 'upgr': ups(ADEPT_TR),
          '_text': 'Slows enemies; once trained he makes friends invisible (Adept) and turns enemies into sheep (Master).'})
    U(BREAKER, 'hspt', 'Silvermoon Spellbreaker', 'spellbreaker', 2, 0, 'B', 'Train Silvermoon Spell@breaker', walk(270), shade(160), launch(60, 70), strike(12, 1, 3, 1.9, .5),
      body(550, 3, 'medium', 300), pay(205, 45, 3, 28), {
          'usca': 1.0, 'ussc': 1.2, 'uabi': 'Asps,Acmg,Amim,Afbk,' + inv, 'ureq': '', 'usnd': 'SpellBreaker', 'upgr': ups(MELEE, PLATE, 'Rhss'),
          '_text': 'A warrior who feeds on magic. Immune to spells; steals spells and, once trained, takes control of summoned units.'})
    # ---- the Hawk Spire
    U(SUNHAWK, 'hgry', 'Sunhawk', 'sunhawk', 0, 0, 'S', 'Call @Sunhawk', fly(200, 40), shade(190), launch(70, 10), strike(21, 1, 5, 1.7, .5), shoot('sunshot', 300, 1000, 'pierce'),
      body(490, 1, 'none', 350), pay(195, 40, 3, 30), mana(200, 75, .667), {
          'usca': 0.75, 'ussc': 1.6, 'uwal': 300.0, 'urun': 300.0, 'uabi': 'AZbs,AZsh', 'usnd': 'Phoenix', 'ureq': '', 'upgr': ups(RANGED, LEATHER, BLIND),
          '_text': 'A bird of the sun that hunts the sky. Attacks land and air units. Chains flying enemies; can learn to blind buildings that shoot.'})
    U(WYRM, 'hgry', 'Mana Wyrm', 'manawyrm', 1, 0, 'W', 'Call Mana @Wyrm', fly(130, 40), shade(180), launch(80, 30), strike(37, 1, 9, 1.9, .8), shoot('spark', 400, 1000, 'magic'),
      body(230, 1, 'none', 300), pay(240, 90, 4, 42), mana(700, 550, 2.2), {
          'usca': 1.6, 'ussc': 1.8, 'uwal': 270.0, 'urun': 270.0, 'uabi': 'AZms,AZmt', 'usnd': 'FaerieDragon', 'ureq': HALL3, 'upgr': ups(RANGED, LEATHER, TOUCH),
          '_text': 'A being made of the streams of magic. Its body is frail, but its mana takes the blows for it. Attacks land and air units; can learn to share its mana.'})
    # ---- who is only called
    U(LANCER, 'hkni', 'Sunlancer', 'lancer', 0, 0, None, '', walk(300), shade(200), strike(30, 1, 9, 1.6, .62), body(800, 5, 'large', 350), pay(0, 0, 0, 20), {
        'usca': 0.95, 'ussc': 1.6, 'uabi': 'AZla', 'usnd': 'HighElfSwordsman', 'ucs1': 'MetalHeavySlice', 'upgr': ups(MELEE, PLATE),
        '_text': 'An armored rider who answers the call of a Sun Fury Tower.'})
    U(ELEMENTAL, 'hwat', 'Sunfire Elemental', 'elemental', 0, 0, None, '', walk(210), shade(150), strike(22, 1, 5, 1.5, .48), body(500, 1, 'large', 270), pay(0, 0, 0, 1), {
        'usca': 0.95, 'ussc': 1.4, 'uico': I('sk_elem'), 'uabi': 'AZbz', 'ua1t': 'normal', 'ua1w': 'normal', 'ua1m': '', 'ua1r': 100, 'uacq': 500.0, 'ua1g': ON_GROUND,
        'ucs1': 'MetalMediumBash', 'usnd': 'Infernal', 'uarm': 'Ethereal', 'upgr': '',
        '_text': 'Sunfire in golden armor. Burns the enemies near it.'})
    # (the first of the stock war eagles, nwe1, has no weapon)
    U(HAWK, 'nwe2', 'Farstrider Hawk', 'sunhawk', 0, 0, None, '', strike(11, 1, 4, 1.8, .4), body(180, 0, 'none', 380), {
        'uaen': 1, 'ua1t': 'pierce', 'ua1w': 'normal', 'ua1m': '', 'ua1r': 128, 'uacq': 600.0, 'ua1g': AIR_GROUND, 'ucs1': 'MetalLightSlice',
        'umdl': 'units\\creeps\\WarEagle\\WarEagle', 'uico': I('sk_hawk'), 'usca': 0.7, 'ussc': 1.0, 'uabi': 'Atru', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'usnd': 'WarEagle', 'uclr': 255,
        '_text': 'The companion of a Farstrider. Sees the unseen.'})
    del FALLS[HAWK]
    for nid, name, scale, high, f, text in (
            (CAPTIVE, 'Captive Sun', 0.9, 300, merge(strike(19, 1, 6, 1.2, .3), shoot('sunshot', 500, 1000, 'magic'), {'uaen': 1, 'utc1': 1}),
             'A little sun in golden rings. Burns the enemies near it and is a source of light.'),
            (SUNSTONE, 'Sunstone', 0.45, 180, {'uaen': 0}, 'A shard of the sun. A source of light until it is burnt out.')):
        U(nid, 'ohwd', name, 'captive', 0, 0, None, '', f, body(high, 2, 'large', 0), pay(0, 0, 0, 1), launch(0, 175 * scale), {
            'usca': scale, 'ussc': 1.8 * scale, 'uico': I('sk_captive'), 'uabi': '', 'uhpr': 0.0, 'uimz': 170.0 * scale, 'usid': 900, 'usin': 900, 'usnd': '', 'ubdg': 0, 'udea': 0,
            '_text': text})

    # ---- buildings: the places of the Human build menu
    def B(nid, base, name, mk, x, y, key, tip, *f):
        _unit(recs, nid, base, name, M(mk), I(mk), x, y, key, tip, merge({
            'udtm': 2.8, 'ureq': '', 'uani': '', 'usca': 1.0, 'upgr': WALLS + ',Rgfo', 'uspa': ''}, *f))
    raw = lambda gold, lumber, time, hp: {'ugol': gold, 'ulum': lumber, 'ubld': time, 'uhpm': hp}
    hall = {'utra': WORKER + ',' + ENGINEER, 'ures': BACKPACK, 'uabi': 'Abdl,Argl,AZev'}
    B(HALL1, 'htow', 'Hall of the Sun', 'hall', 0, 0, 'H', 'Build @Hall of the Sun', hall, {
        'uupt': HALL2, 'udep': HALL2 + ',' + HALL3, 'ugol': 330, 'ulum': 240,
        '_text': 'The heart of an elven town. Trains Artisans and Engineers and takes in gold and lumber.'})
    B(HALL2, 'hkee', 'Keep of the Sun', 'keep', 0, 2, 'U', '@Upgrade to Keep of the Sun', hall, {
        'uupt': HALL3, 'udep': HALL3, 'ugol': 600, 'ulum': 555, '_text': 'The second tier of the High Elves. Can evoke the sun.'})
    B(HALL3, 'hcas', 'Palace of the Sun', 'castle', 0, 2, 'U', '@Upgrade to Palace of the Sun', hall, {
        'uupt': '', 'ureq': ALTAR, 'ugol': 920, 'ulum': 930, '_text': "The third tier of the High Elves: a palace like those of Quel'Thalas. Can evoke the sun."})
    B(GARRISON, 'hbar', 'Sunguard Garrison', 'garrison', 1, 0, 'G', 'Build Sunguard @Garrison', raw(145, 85, 60, 1450), {
        'utra': ','.join([SWORDSMAN, ARCHER, FARSTRIDER, LYNX]), 'ures': ','.join([SHIELD, FEROCITY, BOWS, RAPID, HAWKS]),
        '_text': 'Trains Swordsmen, Archers, Farstriders and Lynx Riders.'})
    B(MILL, 'hlum', 'Goldenwood Mill', 'mill', 2, 0, 'M', 'Build Goldenwood @Mill', raw(105, 20, 50, 850), {
        'ures': WOOD + ',' + WALLS, '_text': 'Takes in lumber. Betters axes and walls, and lets the Engineers build the better towers.'})
    B(FORGE, 'hbla', 'Sunsteel Forge', 'forge', 3, 0, 'F', 'Build Sunsteel @Forge', raw(130, 90, 60, 1150), {
        'ures': ','.join([MELEE, RANGED, PLATE, LEATHER]), '_text': 'Forges the weapons and armor of the High Elves.'})
    B(FARM, 'hhou', 'Golden Vineyard', 'farm', 0, 1, 'V', 'Build Golden @Vineyard', raw(105, 35, 38, 520), {
        'uabi': 'Abds', 'ufma': 8, 'upat': 'PathTextures\\4x4SimpleSolid.tga', '_text': 'Gives 8 food.'})
    B(ALTAR, 'halt', 'Altar of Dawn', 'altar', 1, 1, 'A', 'Build @Altar of Dawn', {
        'utra': ','.join(HEROES), '_text': 'Summons and revives the heroes of the High Elves.'})
    B(SANCTUM, 'hars', 'Sanctum of the Sun', 'sanctum', 2, 1, 'S', 'Build @Sanctum of the Sun', raw(135, 170, 70, 1050), {
        'utra': ','.join([PRIEST, ADEPT, BREAKER]), 'ures': ','.join([PRIEST_TR, ADEPT_TR, 'Rhss']), 'ureq': HALL2,
        '_text': 'Trains Sunwell Priests, Arcane Adepts and Spellbreakers.'})
    B(ATELIER, 'harm', 'Arcane Atelier', 'atelier', 3, 1, 'T', 'Build Arcane A@telier', raw(130, 170, 60, 1200), {
        'utra': ','.join([BALLISTA, SPELLBLADE, GOLEM]), 'ures': ','.join([BOLTS, STORED, MOTIVE, OIL, BLADE_TR]), 'ureq': HALL2 + ',' + FORGE,
        '_text': 'Where steel, stone and magic are joined. Builds Ballistae and Sunstone Golems, trains Spellblades.'})
    B(SPIRE, 'hgra', 'Hawk Spire', 'aviary', 1, 2, 'K', 'Build Haw@k Spire', raw(130, 180, 65, 1000), {
        'utra': SUNHAWK + ',' + WYRM, 'ures': BLIND + ',' + TOUCH, 'ureq': HALL2 + ',' + MILL, '_text': 'Calls Sunhawks and, later, Mana Wyrms.'})
    B(GARDEN, 'hvlt', "Botanist's Garden", 'garden', 2, 2, 'B', "Build @Botanist's Garden", {
        'umki': ','.join(['hslv', 'plcl', STONE, 'phea', 'pman', 'stwp', ORB]), 'ugol': 120, 'ulum': 60,
        '_text': 'Sells what grows and shines in the gardens of the elves: potions, scrolls and Sunstones.'})
    # ---- what the Engineers build
    tower = lambda b, s, cd, r, z, art, speed: {'uaen': 1, 'ua1w': 'missile', 'ua1b': b, 'ua1d': 1, 'ua1s': s, 'ua1c': cd, 'ua1r': r, 'uacq': float(r), 'ulpz': float(z), 'ulpx': 0.0, 'ulpy': 0.0,
                                                'ua1m': FX(art), 'ua1z': speed, 'udp1': .1, 'ubs1': .1}
    B(GUARD, 'hgtw', 'Guard Spire', 'guard', 0, 0, 'G', 'Build @Guard Spire', raw(90, 75, 45, 500), tower(22, 6, 0.95, 700, 165, 'bolt', 1300), {
        'uabi': 'Abds', 'uupt': HIGHGUARD, 'ureq': MILL, 'ua1g': ON_GROUND, '_text': 'Shoots land units. Can become a High Guard Spire.'})
    B(HIGHGUARD, 'hgtw', 'High Guard Spire', 'guard', 0, 2, 'U', '@Upgrade to High Guard Spire', raw(165, 145, 40, 700), tower(33, 8, 0.95, 750, 185, 'bolt', 1300), {
        'uabi': 'Abds,Adt1', 'uupt': '', 'uani': 'upgrade,first', 'ureq': HALL2 + ',' + MILL, 'ua1g': ON_GROUND,
        '_text': 'Shoots land units harder and farther, and sees the unseen.'})
    B(SKY, 'hgtw', 'Sky Fury Spire', 'sky', 1, 0, 'S', 'Build @Sky Fury Spire', raw(90, 75, 45, 500), tower(30, 9, 1.2, 850, 235, 'sunshot', 1200), {
        'uabi': 'Abds', 'uupt': HIGHSKY, 'ureq': FORGE, 'ua1g': 'air', 'ua1w': 'msplash', 'ua1f': 40, 'ua1h': 90, 'ua1q': 130, 'uhd1': 0.5, 'uqd1': 0.25, 'ua1p': 'air,enemies,neutral',
        '_text': 'Shoots only flying units; its fire bursts among them. Can become a High Sky Spire.'})
    B(HIGHSKY, 'hgtw', 'High Sky Spire', 'sky', 0, 2, 'U', '@Upgrade to High Sky Spire', raw(165, 145, 40, 700), tower(44, 12, 1.2, 900, 250, 'sunshot', 1200), {
        'uabi': 'Abds,Adt1', 'uupt': '', 'uani': 'upgrade,first', 'ureq': HALL2 + ',' + FORGE, 'ua1g': 'air', 'ua1w': 'msplash', 'ua1f': 50, 'ua1h': 110, 'ua1q': 160, 'uhd1': 0.5, 'uqd1': 0.25,
        'ua1p': 'air,enemies,neutral', '_text': 'Shoots flying units harder and farther, and sees the unseen.'})
    B(SUNFURY, 'hgtw', 'Sun Fury Tower', 'sunfury', 2, 0, 'F', 'Build Sun @Fury Tower', raw(180, 130, 60, 750), tower(15, 4, 0.8, 750, 190, 'sunshot', 1200), {
        'uabi': 'Abds,AZst,AZsl', 'uupt': '', 'ureq': HALL2 + ',' + FORGE, 'ua1g': AIR_GROUND, 'ua1t': 'magic', 'upgr': WALLS + ',Rgfo,' + STORED,
        '_text': 'A lens of gold and crystal. By day its bolts burn through anything, on the ground and in the air; by night it is weak - until it learns to store '
                 'sunlight. Calls a Sunlancer to its aid.'})
    B(BARRICADE, 'hhou', 'Magic Barricade', 'barricade', 3, 0, 'B', 'Build Magic @Barricade', raw(50, 40, 16, 800), {
        'uabi': 'Abds', 'ufma': 0, 'udef': 6, 'udtm': 1.5, 'upat': 'PathTextures\\4x4SimpleSolid.tga', 'usid': 500, 'usin': 400,
        '_text': 'Pillars with walls of light between them, to bar a way.'})

    # ---- heroes
    hero_base = merge(plain, HB.DAY, {'urq1': HALL2, 'urq2': HALL3, 'urqc': 3, 'upru': 1, 'uabi': 'AInv', 'ureq': ''})

    def H(nid, base, cls, proper, mk, x, key, tip, prim, st, ag, it, abil, *f):
        FALLS[nid] = mk
        _unit(recs, nid, base, cls, M(mk), I(mk), x, 0, key, tip, merge(hero_base, {
            'upro': proper, 'upra': prim, 'ustr': st[0], 'ustp': st[1], 'uagi': ag[0], 'uagp': ag[1], 'uint': it[0], 'uinp': it[1], 'uhab': abil}, *f))
    H(PYROMANCER, 'Hblm', 'Pyromancer', 'Ilvaren Emberlight', 'pyromancer', 0, 'P', 'Summon @Pyromancer', 'INT', (17, 1.9), (14, 1.3), (24, 3.0),
      'AZp1,AZp2,AZp3,AZp4', walk(260), shade(130), launch(60, 85), {
          'usca': 1.05, 'ussc': 1.4, 'usnd': 'BloodElfSorceror', 'udp1': .5, 'ubs1': .6, 'ua1m': FX('sunshot'), 'ua1r': 600, 'ua1z': 1000, 'uimz': 75.0, 'umvs': 290,
          '_text': 'Ranged caster, a magister who bends the fire of the sun. Walls of fire, warriors of fire - and those who strike him burn. |n|nCan learn Fire Wall, '
                   'Sunfire Elemental, Mantle of Flame and Sun Ray.'})
    H(SWORDMASTER, 'Hpal', 'Sword Master', 'Daruun Brightedge', 'swordmaster', 1, 'S', 'Summon @Sword Master', 'STR', (23, 2.8), (18, 1.7), (15, 1.6),
      'AZw1,AZw2,AZw3,AZw4', walk(270), shade(150), {
          'usca': 1.1, 'ussc': 1.5, 'usnd': 'HighElfSwordsman', 'ucs1': 'MetalHeavySlice', 'udp1': .5, 'ubs1': .6, 'uimz': 75.0, 'umvs': 300,
          '_text': 'Melee hero, first blade of the Sunguard. Rushes through a line of enemies and throws the sand of the far deserts at them. |n|nCan learn Rush, '
                   'Sandstorm, Fatal Strike and Swordstorm.'})
    H(MAGE, 'Hblm', 'Arcane Mage', 'Quelorian Frostquill', 'arcanemage', 2, 'M', 'Summon Arcane @Mage', 'INT', (18, 2.0), (15, 1.4), (23, 2.9),
      'AZa1,AZa2,AZa3,AZa4', walk(260), shade(150), launch(60, 90), {
          'usca': 1.05, 'ussc': 1.4, 'usnd': 'HeroArchMage', 'udp1': .5, 'ubs1': .6, 'ua1m': FX('spark'), 'ua1r': 600, 'ua1z': 1000, 'uimz': 75.0, 'umvs': 290,
          '_text': 'Ranged caster, a scholar of ice and mana. Freezes a whole troop, turns the magic of others and calls the Arcane Phoenix. |n|nCan learn Frost '
                   'Eruption, Arcane Disruption, Algid Aura and Arcane Phoenix.'})
    H(RANGER, 'Emoo', 'Ranger Captain', 'Lysara Dawnfeather', 'ranger', 3, 'R', 'Summon @Ranger Captain', 'AGI', (18, 2.0), (23, 2.1), (16, 1.9),
      'AZr1,AZr2,AZr3,AZr4', walk(270), shade(140), launch(65, 80), {
          'usca': 1.1, 'ussc': 1.4, 'usnd': 'Sylvanus', 'uabi': 'AInv,AZlm', 'udp1': .68, 'ubs1': .4, 'ua1m': FX('arrow'), 'ua1r': 600, 'ua1z': 1500, 'uimz': 75.0, 'umvs': 300,
          '_text': "Ranged hero, captain of the rangers of the eternal woods. Vanishes in sunlight; her arrows burn, and nature guards her friends. |n|nCan learn Nature's "
                   "Blessing, Sunfire Arrows, Watcher's Aura and Multishot."})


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
            (MELEE, 'Rhme', 'Tempered Swords', 'attack damage of the Swordsmen, Lynx Riders, Spellblades, Spellbreakers, Golems and Sunlancers', 'rs_sword'),
            (RANGED, 'Rhra', 'Strength of the Sun', 'attack damage of the Archers, Farstriders, Ballistae, Sunhawks and Mana Wyrms', 'rs_sun'),
            (PLATE, 'Rhar', 'Tempered Plating', 'armor of the Swordsmen, Lynx Riders, Spellbreakers, Ballistae, Golems and Sunlancers', 'rs_plate'),
            (LEATHER, 'Rhla', 'Studded Leather', 'armor of the Archers, Farstriders, Spellblades, Sunhawks and Mana Wyrms', 'rs_stud'))):
        names = [name, 'Improved ' + name, 'Advanced ' + name]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s' % n for n in names], 'gub1': ['Increases the %s.' % text] * 3, 'greq': TIERS,
            'gar1': [I('%s%d' % (icons, i)) for i in (1, 2, 3)], 'gbpx': x, 'gbpy': 0})
    for nid, base, unit, key, x, y, icon, texts in (
            (PRIEST_TR, 'Rhpt', 'Priest', 'R', 0, 2, 'priest', ('Priests learn Dispel Magic, and gain mana and hit points.', 'Priests learn Carry the Light, and gain more mana and hit '
                                                                'points.')),
            (ADEPT_TR, 'Rhst', 'Arcane Adept', 'D', 1, 2, 'adept', ('Adepts learn Invisibility, and gain mana and hit points.', 'Adepts learn Polymorph, and gain more mana and hit '
                                                                    'points.')),
            (BLADE_TR, 'Rhst', 'Spellblade', 'E', 1, 1, 'blade', ('The blades of the Spellblades burn with Arcane Bane; they gain mana and hit points.',
                                                                 'Spellblades learn Arcane Chains, and gain more mana and hit points.'))):
        names = ['%s Training' % unit, 'Master %s Training' % unit]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % key) for n in names], 'ghk1': [key, key], 'gub1': list(texts),
            'gar1': [I('rs_%s%d' % (icon, i)) for i in (1, 2)], 'gbpx': x, 'gbpy': y, 'greq': ['', HALL3]})

    def one(nid, name, key, x, y, icon, text, req, cost, f=None, base='Rhfs'):
        upgrade(recs, nid, base, merge({
            'gnam': name, 'gtp1': 'Research %s [%s]' % (name, Y % key), 'ghk1': key, 'gub1': text, 'gar1': icon, 'gbpx': x, 'gbpy': y, 'greq': req, 'glvl': 1,
            'gglb': cost[0], 'glmb': cost[1], 'gtib': cost[2]}, f or {}))
    one(SHIELD, 'Sunder Shield', 'D', 0, 2, I('sk_shield'), 'Swordsmen learn to raise their shields against arrows and spells.', HALL2, (75, 125, 40))
    one(FEROCITY, "Lynx's Ferocity", 'X', 1, 2, I('rs_crit'), 'Some blows of the Lynx Riders deal 2.5 times the damage.', HALL3, (100, 150, 45))
    one(HAWKS, 'Hawk Companion', 'H', 2, 2, I('rs_hawk'), 'Farstriders learn to call a hawk that fights beside them and sees the unseen.', '', (75, 100, 40))
    one(BOWS, 'Improved Bows', 'B', 0, 1, I('rs_bows'), 'Archers and Farstriders shoot 100 farther.', HALL2, (75, 125, 40), {'gba1': 100.0, 'gmo1': 0.0}, 'Rhri')
    one(RAPID, 'Rapid Fire', 'R', 1, 1, I('rs_rapid'), 'Archers and Farstriders shoot 20% faster.', HALL3, (100, 175, 45), {'gef1': 'rats', 'gba1': 0.2, 'gmo1': 0.0})
    one(BOLTS, 'Arcane Bolts', 'O', 0, 2, I('rs_bolt'), 'The bolts of the Ballistae go through several enemies, and they can shoot at trees.', '', (100, 125, 50), None, 'Repb')
    one(STORED, 'Stored Sunlight', 'N', 1, 2, I('rs_stored'), 'Sunstone Golems and Sun Fury Towers store the sun and give light by night; the towers keep their fury.', HALL3,
        (125, 150, 50))
    one(MOTIVE, 'Motivation', 'M', 2, 2, I('rs_motive'), 'Friends near a Sunstone Golem deal 10% more damage.', HALL3, (75, 125, 45))
    one(OIL, 'Magical Oil', 'I', 0, 1, I('rs_oil'), 'Ballistae and Sunstone Golems move 40 faster.', '', (50, 100, 35), {'gef1': 'rmvx', 'gba1': 40.0, 'gmo1': 0.0})
    one(BLIND, 'Blinding Glare', 'B', 0, 2, I('rs_blind'), 'Sunhawks learn to blind buildings that shoot.', '', (50, 100, 35))
    one(TOUCH, 'Mana Touch', 'T', 1, 2, I('sk_touch'), 'Mana Wyrms learn to give of their mana to friends.', HALL3, (75, 125, 40))
    names = ['Goldenwood Axes', 'Goldenwood Frames']
    upgrade(recs, WOOD, 'Rhlh', {
        'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'W') for n in names], 'ghk1': ['W', 'W'],
        'gub1': ['Artisans carry 10 more lumber.', 'Artisans carry another 10 more lumber.'],
        'gar1': [I('rs_wood1'), I('rs_wood2')], 'gbpx': 0, 'gbpy': 2, 'greq': [HALL2, HALL3]})
    names = ['White Columns', 'Gilded Columns', 'Columns of the Sun']
    upgrade(recs, WALLS, 'Rhac', {
        'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'C') for n in names], 'ghk1': ['C'] * 3,
        'gub1': ['Finer stones and stronger spells: more armor and hit points for the buildings of the High Elves.'] * 3,
        'gar1': [I('rs_wall%d' % i) for i in (1, 2, 3)], 'gbpx': 1, 'gbpy': 2, 'greq': TIERS})


# --------------------------------------------------------------------------- the stock requirements
def _equivalents(u):
    """the stock researches and items the High Elves use need a Keep / Castle / Arcane Vault: their halls and garden count"""
    for sid, extra in (('hkee', [HALL2, HALL3]), ('hcas', [HALL3]), ('hvlt', [GARDEN])):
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
            (CARRY_BUFF, 'Binf', 'Carry the Light', 'The light of the Sunwell is on it: more damage and armor; an elf keeps the Blessing of the Sun.', FX('holy'), 'overhead', 'sk_carry'),
            (SUPPRESS_BUFF, 'Bcrs', 'Suppressed', 'Its will to resist magic is broken: it takes more damage from spells and magic attacks.',
             'Abilities\\Spells\\Human\\Banish\\BanishTarget.mdl', 'chest', 'sk_suppress'),
            (NATURE_BUFF, 'Broa', "Nature's Blessing", 'The woods guard it: takes less damage and regains hit points.', FX('bless'), 'origin', 'sk_nature'),
            (FIRE_BUFF, 'BNic', 'Sunfire', 'Burning arrows stick in it: each one more hurts more.', 'Abilities\\Spells\\Other\\Incinerate\\IncinerateBuff.mdl', 'chest', 'sk_arrow'),
            (FROST_BUFF, 'BPSE', 'Frozen', 'Held in ice: it cannot act.', 'Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl', 'origin', 'sk_frost'),
            (BANE_BUFF, 'Bpoi', 'Arcane Bane', 'Arcane fire in its wounds: loses hit points and moves slower.', 'Abilities\\Spells\\Human\\slow\\slowtarget.mdl', 'origin', 'sk_bane'),
            (MOTIVE_BUFF, 'Bakb', 'Motivation', 'Fights beside a Sunstone Golem: deals more damage.', '', 'origin', 'sk_motive'),
            (CHAIN_BUFF, 'Bmlt', 'Chained', 'Bound with chains of light: it cannot move or attack and loses hit points.', FX('chains'), 'origin', 'sk_bind'),
            (WATCH_BUFF, 'BOae', "Watcher's Aura", 'Under the eyes of a Ranger Captain: attacks faster.', '', 'origin', 'sk_watch'),
            (BARRIER_BUFF, 'BNms', 'Mana Barrier', 'Its mana takes the blows for it.', 'Abilities\\Spells\\Human\\ManaShield\\ManaShieldCaster.mdl', 'origin', 'sk_barrier'),
            (BLAZE_BUFF, 'Bpig', 'Blaze', 'Too close to a being of sunfire: loses hit points.', 'Abilities\\Spells\\NightElf\\Immolation\\ImmolationDamage.mdl', 'head', 'sk_flame'),
            (TOUCH_BUFF, 'Brpm', 'Mana Touch', 'Gets mana from a Mana Wyrm.', FX('mana'), 'origin', 'sk_touch')):
        w3o.new_object(h, bid, base, [('fnam', 3, name), ('ftip', 3, name), ('fube', 3, text), ('ftat', 3, art), ('fta0', 3, at), ('fart', 3, I(icon))])
    # what lies on the ground where Blinding Glare was cast
    w3o.new_object(h, GLARE_ART, 'Xclf', [('fnam', 3, 'Blinding Glare'), ('feat', 3, FX('light')), ('fart', 3, I('sk_blind'))])


# --------------------------------------------------------------------------- items
def _items(t):
    for nid, base, name, tip, key, x, y, text, f in (
            (STONE, 'tgrh', 'Sunstone', 'Purchase Suns@tone', 'T', 2, 0,
             'Puts down a shard of the sun: for %d seconds it is a source of light for the elves within %d, and shows the land round it. Can be used 3 times.' % (
                 STONE_TIME, LIGHT['@R_STONE@']),
             {'iabi': 'AZit', 'icid': 'AZit', 'iuse': 3, 'igol': 110, 'ilum': 0, 'isto': 2, 'istr': 90, 'isst': 0, 'ilev': 1, 'iico': I('rs_stored'), 'ureq': ''}),
            (ORB, 'ofir', 'Orb of the Sun', 'Purchase @Orb of the Sun', 'O', 3, 0,
             "Adds 5 bonus fire damage to the attack of a hero, and the hero's attacks also hit air units and burn those near the target.",
             {'igol': 350, 'isto': 1, 'istr': 120, 'isst': 0, 'iico': I('it_orb'), 'ureq': HALL3})):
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
    return EA.files()
