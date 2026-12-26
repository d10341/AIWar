"""The Nerubians: an eighth race, picked in the lobby with Handicap 60% (object data; the script is nb_code.j).

apply(w3a, w3u, w3q, w3h, w3t) -> the same five     files() -> the imports (nb_assets.py)

Asked for 2026-12-24 (memory project-naga-race): "if you can, bring in the other two races of that map too" - the map "Playable
Nerubian - High Elf - Naga races (Reforged HD only)". Its beings and its way to fight are the pattern; numbers are fitted to the
other races here, and texts, hero names and most of the script are new.

Lore: the nerubians built the underground kingdom Azjol-Nerub in Northrend. Spider lords, queens, viziers and seers rule castes of
workers and beasts; they fight with silk, venom and numbers, out of tunnels and traps.

How they play
  * EGG SACS: no building trains fighters. Every fighter hatches out of an Egg Sac, one out of each. Spider Nests lay sacs for
    nothing, one after the other; Brood Tenders lay more for gold, anywhere on the map. So a nerubian army can be born all at
    once, and in front of an enemy base - and the buildings only teach the brood new shapes.
  * BROOD TENDERS dig the gold (three to a mine), lay sacs, heal, and can crawl home through deep tunnels.
  * DOMINION: a Tender inside a building makes it shoot and lay sacs; there are no towers.
  * TRAPDOOR SPIDERS: the Scarab Laborers bury spiders that jump at whoever walks over them.
  * DEEP TUNNELS: whoever crawls into one comes out of the one marked as the exit.
  * FOOD RESERVES instead of farms: the food limit grows by research.
  * DEATH FEEDS THE SWARM: spiderlings crawl out of larvae-ridden enemies, out of dead Behemoths, and heal the Devourer.

ids: units nN01..nN12, spiderlings nN13, nN15, nN16, the Trapdoor Spider nN14, buildings nN20..nN32, heroes HN01..HN04,
abilities AQ**, upgrades RQ01..RQ20, buffs BHQ1..BHQB, items IQ01..IQ02. The buildings take the places of the Human ones they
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
import ng_data as ND
import nb_assets as NA

Y = VD.Y
BTN = VD.BTN
tips, learn = VD.tips, VD.learn
upgrade, _unit, ability = HB.upgrade, HB._unit, ND.ability
M = NA.model_path
I = NA.icon_path
FX = NA.fx_path
CD = Y % 'Cooldown:'

# --------------------------------------------------------------------------- ids
(LABORER, TENDER, WARRIOR, WEBSPINNER, JORMUNGAR, FLY, SCHOLAR, SEER, BROODMOTHER, GLIDER, SPITTER, BEHEMOTH) = ('nN%02d' % i for i in range(1, 13))
YOUNG = ['nN13', 'nN15', 'nN16']
TRAP = 'nN14'
(HALL1, HALL2, HALL3, MINE, ALTAR, EGG, SILK, CHAMBERS, MAUSOLEUM, SEERS, WARREN, VAULT, TUNNEL) = ('nN%02d' % i for i in range(20, 33))
DEVOURER, QUEEN, VIZIER, FROST = 'HN01', 'HN02', 'HN03', 'HN04'
HEROES = [DEVOURER, QUEEN, VIZIER, FROST]
HALLS = [HALL1, HALL2, HALL3]
(MELEE, RANGED, SHELL, WINGS, FOOD, WOOD, EYES, RUSH, WEBS, TOXIC, HATCH, BLEED, GUSH, SCHOLAR_TR, SEER_TR, BREED, LARVAE, BROOD, THORNS,
 WALLS) = ('RQ%02d' % i for i in range(1, 21))
(SNARE_G, SNARE_A, BLEED_BUFF, DREAD_BUFF, FRENZY_BUFF, QUICK_BUFF, MIND_BUFF, VENOM_BUFF, TOXIC_BUFF, NECTAR_BUFF, SLOW_BUFF) = ('BHQ%s' % c for c in '123456789AB')
POUCH, ORB = 'IQ01', 'IQ02'
TIERS = ['', HALL2, HALL3]
BACKPACK = 'Rhpm'
FIGHTERS = [WARRIOR, WEBSPINNER, JORMUNGAR, FLY, SEER, SCHOLAR, GLIDER, BROODMOTHER, BEHEMOTH, SPITTER]

EGG_GOLD, EGG_LESS = 35, 15     # what a Tender's Egg Sac costs, and how much less with Swift Brood
FOOD_HALL, FOOD_STEP, FOOD_LEVELS = 25, 20, 14


def code(j):
    """nb_code.j with the numbers of this file"""
    for mark, text in (('@EGGGOLD@', str(EGG_GOLD)), ('@EGGLESS@', str(EGG_LESS)), ('@FOODSTEP@', str(FOOD_STEP))):
        assert mark in j, mark
        j = j.replace(mark, text)
    return j


# --------------------------------------------------------------------------- abilities
def cast(order, target, area=False):
    """a Channel (ANcl) spell: 0 no target, 1 a unit, 2 a point; its effect is in nb_code.j NB_OnSpell"""
    return {'Ncl1': 0.0, 'Ncl2': target, 'Ncl3': 3 if area else 1, 'Ncl4': 0.0, 'Ncl5': 0, 'Ncl6': order}


FOES = 'air,ground,enemy,neutral'


def _abilities(recs):
    def hero(nid, base, name, key, x, icon, lines, learn_text, fields):
        f = dict(fields)
        f.update({'anam': name, 'aher': 1, 'abpx': x, 'abpy': 2, 'aart': icon, 'arar': icon, 'areq': ''})
        f.update(tips(name, key, lines))
        f.update(learn(name, key, learn_text, x))
        f.update({'alev': 1, 'arlv': 6} if len(lines) == 1 else {'alev': 3, 'arlv': 1, 'alsk': 2})
        ability(recs, nid, base, f)

    def spell(nid, base, name, key, x, y, icon, text, fields, off=False):
        """a spell of a unit or building; off: it can cast itself (autocast)"""
        i = name.lower().find(key.lower())
        tip = name[:i] + Y % name[i] + name[i + 1:] if i >= 0 else '%s [%s]' % (name, Y % key)
        f = {'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'ahky': key, 'atp1': tip, 'aub1': text, 'areq': ''}
        if off:
            f.update({'aut1': tip, 'auu1': text + '|n|nRight-click to stop casting it by itself.', 'aubx': x, 'auby': y, 'auhk': key, 'auar': icon})
            f['aub1'] += '|n|nRight-click to cast it by itself.'
        ability(recs, nid, base, dict(f, **fields))

    def passive(nid, base, name, x, y, icon, text, fields=None):
        ability(recs, nid, base, dict({'anam': name, 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': icon, 'abpx': x, 'abpy': y, 'atp1': name, 'aub1': text, 'areq': ''},
                                      **(fields or {'Eev1': 0.0})))

    # ---- the workers
    ability(recs, 'AQhl', 'Ahar', {'anam': 'Harvest (lumber)', 'Har1': 1, 'Har2': 11, 'Har3': 0, 'aub1': 'Gathers lumber from trees.'})
    spell('AQtr', 'ANcl', 'Bury Trapdoor Spider', 'W', 1, 2, I('sk_trap'),
          'Buries a Trapdoor Spider. It cannot be seen. When an enemy walks over it, it jumps out: the enemies within 300 are stunned for a second and '
          'held in its web for 6 seconds (2.5 on heroes), flying ones too. It waits for 4 minutes; you can have 8 of them.|n|n%s 60 seconds.' % CD,
          dict(cast('stasistrap', 2), areq=SILK, acdn=60.0, amcs=0, aran=200.0, aani='stand,work'))
    spell('AQly', 'ANcl', 'Lay Egg Sac', 'Q', 0, 2, I('sk_lay'),
          'Lays an Egg Sac for %d gold. One fighter can hatch out of it. You can have 14 sacs.|n|n%s 25 seconds.' % (EGG_GOLD, CD),
          dict(cast('healingward', 2), acdn=25.0, amcs=0, aran=250.0, aani='spell', acas=0.8))
    spell('AQnc', 'ACrj', 'Healing Nectar', 'E', 1, 2, I('sk_nectar'),
          'Feeds a friend: it regains 300 hit points over 15 seconds.|n|n%s 6 seconds.' % CD,
          {'Rej1': 300.0, 'adur': 15.0, 'ahdu': 15.0, 'acdn': 6.0, 'amcs': 50, 'aran': 500.0, 'abuf': NECTAR_BUFF})
    spell('AQtu', 'ANcl', 'Deep Tunnel', 'T', 2, 2, I('sk_tunnel'),
          'Crawls through the deep tunnels to a Spider Nest of yours, wherever it is.|n|n%s 60 seconds.' % CD,
          dict(cast('massteleport', 1), acdn=60.0, amcs=0, aran=99999.0, atar='player,structure,vuln,invu', aani='spell', acas=0.5))
    # ---- buildings: a Tender inside (the hold, the call and the order to leave are those of the Orc Burrow)
    ability(recs, 'AQho', 'Abun', {'anam': 'Dominion (hold)', 'Car1': 1, 'achd': 0, 'atar': 'ground,invu,player,vuln'})
    spell('AQbt', 'Abtl', 'Dominion', 'D', 0, 1, I('sk_dominion'),
          'Calls a Brood Tender from nearby into this building (or right-click the building with her). While she is inside, it shoots at '
          'land and air units and lays Egg Sacs.', {'Btl1': TENDER, 'aare': 900.0})
    spell('AQsd', 'Astd', 'End Dominion', 'N', 1, 1, I('sk_eject'), 'The Brood Tender inside leaves the building and goes back to work.', {})
    passive('AQrc', 'ACev', 'Clutch', 2, 1, I('sk_clutch'),
            'The nest lays an Egg Sac for nothing every 40 seconds, every 20 seconds with a Brood Tender inside, as long as fewer than 3 sacs wait near it.')
    spell('AQex', 'ANcl', 'Come Out Here', 'E', 0, 2, I('sk_tunnel'),
          'Makes this tunnel the exit: whoever crawls into another tunnel of yours (right-click it) comes out here. Whoever crawls into the exit comes '
          'out of the tunnel that was the exit before.', dict(cast('mirrorimage', 0), acdn=1.0, amcs=0, aani='stand'))
    # ---- the fighters
    spell('AQru', 'ANcl', 'Wild Rush', 'R', 0, 2, I('sk_rush'),
          'Charges for 8 seconds: moves 45%% faster and takes half damage from attacks until its first blow, which deals 30 more damage.'
          '|n|n%s 20 seconds.' % CD, dict(cast('berserk', 0), areq=RUSH, acdn=20.0, amcs=0, aani='stand'))
    ability(recs, 'AQrs', 'AIms', {'anam': 'Wild Rush (speed)', 'aite': 0, 'Imvb': 130})
    passive('AQsw', 'ACev', 'Sticky Webs', 2, 1, I('sk_webs'),
            'One shot in eight holds its target in a web for 4 seconds (1.5 on heroes); flying units are pulled to the ground.', {'areq': WEBS, 'Eev1': 0.0})
    ability(recs, 'AQsn', 'ANen', {
        'anam': 'Nerubian (web)', 'alev': 3, 'adur': [4.0, 6.0, 3.0], 'ahdu': [1.5, 2.5, 1.5], 'acdn': 0.0, 'amcs': 0, 'aran': 99999.0, 'amat': '', 'amsp': 5000,
        'atar': 'enemies,ground,air,neutral,organic,mechanical,hero,nonhero', 'abuf': SNARE_A + ',' + SNARE_G})
    passive('AQbi', 'ACev', 'Living Bile', 2, 1, I('sk_bile'), 'Its bile knows the brood: it does not hurt your own units.')
    ability(recs, 'AQtx', 'Apig', {
        'anam': 'Toxic Shell', 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': I('sk_toxic'), 'abpx': 3, 'abpy': 1, 'atp1': 'Toxic Shell', 'areq': TOXIC, 'Eim1': 9.0, 'aare': 275.0,
        'aub1': 'Vapours of its shell poison the enemies on the ground near it: 9 damage a second.', 'atar': 'ground,enemy,neutral,organic', 'abuf': TOXIC_BUFF, 'atat': ''})
    passive('AQic', 'ACev', 'Hatching Swarm', 2, 1, I('sk_hatch'),
            'Out of what it tears out of the sky the brood hatches: a Spiderling crawls out of each flying enemy that dies by it, and fights for 40 seconds.',
            {'areq': HATCH, 'Eev1': 0.0})
    spell('AQsu', 'Anh1', 'Shared Flesh', 'Q', 0, 2, I('sk_suffuse'),
          'Gives a friend 40 hit points, and 12 more to every other wounded friend within 250 of it.', {'Hea1': 40.0, 'acdn': 1.5, 'amcs': 12, 'aran': 350.0}, off=True)
    spell('AQcl', 'Andm', 'Cleanse', 'C', 1, 2, I('sk_cleanse'),
          'Eats good magic off an enemy and bad magic off a friend; deals 300 damage to summoned units.', {'areq': SCHOLAR_TR, 'arqa': '1', 'amcs': 40}, off=True)
    spell('AQqk', 'Ablo', 'Quicken', 'W', 2, 2, I('sk_quicken'),
          'For 45 seconds a friend attacks 35% faster.',
          {'areq': SCHOLAR_TR, 'arqa': '2', 'Blo1': 0.35, 'Blo2': 0.0, 'Blo3': 0.0, 'adur': 45.0, 'ahdu': 45.0, 'acdn': 1.0, 'amcs': 40, 'abuf': QUICK_BUFF}, off=True)
    larvae = ['Larvae eat at an enemy: 5 damage a second for 30 seconds. If it dies with them in it, %d Spiderlings crawl out of it.' % n for n in (2, 3)]
    ability(recs, 'AQla', 'ANpa', {                             # its second level: the research Ripe Larvae
        'anam': 'Larvae', 'aher': 0, 'alev': 2, 'arlv': 0, 'aart': I('sk_larvae'), 'abpx': 0, 'abpy': 2, 'ahky': 'Q', 'auar': I('sk_larvae'), 'aubx': 0, 'auby': 2, 'auhk': 'Q',
        'atp1': 'Larvae [%s]' % (Y % 'Q'), 'aut1': 'Larvae [%s]' % (Y % 'Q'), 'auu1': '|n|n'.join([larvae[0], 'Right-click to stop casting it by itself.']),
        'aub1': [t + '|n|nRight-click to cast it by itself.' for t in larvae], 'areq': '', 'ipmu': YOUNG[0], 'Npa6': 45.0, 'Npa5': [2, 3], 'amcs': 50})
    spell('AQpv', 'ANcl', 'Perceive', 'E', 1, 2, I('sk_perceive'),
          'The Seer looks at a place anywhere on the map: it is seen for 12 seconds, and nothing can hide there.|n|n%s 40 seconds.' % CD,
          dict(cast('farsight', 2, True), areq=SEER_TR, arqa='1', acdn=40.0, amcs=75, aran=99999.0, aare=800.0, aani='spell'))
    spell('AQpr', 'ANcl', 'Soul Prison', 'R', 2, 2, I('sk_prison'),
          'Silk closes round the soul of an enemy for 10 seconds: it moves 60%% slower and loses 15 hit points and 10 mana a second. It breaks loose '
          'when it gets more than 400 away from where it was caught.|n|n%s 12 seconds.' % CD,
          dict(cast('soulburn', 1), areq=SEER_TR, arqa='2', acdn=12.0, amcs=110, aran=700.0, atar=FOES + ',organic', aani='spell'))
    ability(recs, 'AQdr', 'ACac', {
        'anam': 'Dread', 'aher': 0, 'alev': 1, 'arlv': 0, 'aart': I('sk_dread'), 'abpx': 1, 'abpy': 2, 'atp1': 'Dread', 'areq': '',
        'aub1': 'The sight of her cows the enemies within 500: their attacks deal 15% less damage.', 'Cac1': -0.15, 'aare': 500.0, 'atar': 'air,ground,enemy,vuln,invu',
        'abuf': DREAD_BUFF, 'atat': ''})
    spell('AQhs', 'Atau', 'Taunting Hiss', 'T', 0, 2, I('sk_hiss'), 'Makes the enemies within 400 attack her.|n|n%s 14 seconds.' % CD, {'aare': 400.0, 'acdn': 14.0})
    passive('AQth', 'ANth', 'Spiked Thorns', 2, 2, I('sk_thorns'), 'Whoever strikes her in melee takes 40% of the damage himself.', {'areq': THORNS, 'Uts1': 0.4, 'Uts2': 0.0, 'Uts3': 0.0})
    ability(recs, 'AQbl', 'ACvs', {
        'anam': 'Bleeding', 'alev': 2, 'aher': 0, 'aart': I('sk_bleed'), 'abpx': 0, 'abpy': 2, 'atp1': 'Bleeding', 'areq': '',
        'aub1': ['Its spittle opens wounds: the target loses 12 hit points a second for 8 seconds (3 on heroes).',
                 'Its spittle opens wounds: the target loses 20 hit points a second for 8 seconds (3 on heroes).'],
        'Poi1': [12.0, 20.0], 'Poi2': 0.0, 'Poi3': 0.0, 'adur': 8.0, 'ahdu': 3.0, 'abuf': BLEED_BUFF, 'atar': 'air,ground,organic'})
    spell('AQgu', 'ANcl', 'Regurgitate', 'G', 0, 2, I('sk_gush'),
          'Pours bile over an area: for 8 seconds the enemies on the ground there move and attack half as fast and take 12 damage a second.|n|n%s 20 seconds.' % CD,
          dict(cast('acidbomb', 2, True), areq=GUSH, acdn=20.0, amcs=0, aran=900.0, aare=300.0, aani='attack'))
    passive('AQbr', 'ACev', 'Brood', 0, 2, I('sk_brood'), '3 Spiderlings crawl out of its body when it dies (5 with Brood Sacs). They fight for 45 seconds.')
    passive('AQyo', 'ACev', 'Followers', 1, 2, I('sk_young'), 'Two Spiderlings follow it. When one falls, another hatches after 30 seconds.')

    # ---- the Devourer
    hero('AQd1', 'AHtb', 'Gaping Wound', 'Q', 0, I('sk_wound'),
         ['Tears an enemy open: %d damage, stunned for %s seconds. For 12 seconds his blows on it heal him by %d%% of its hit points (at most %d a '
          'blow).|n|n%s 10 seconds.' % (d, s, p, m, CD) for d, s, p, m in ((90, '1.25', 3, 30), (150, '1.5', 4, 45), (210, '1.75', 5, 60))],
         'A wound he feeds on.',
         {'Htb1': [90.0, 150.0, 210.0], 'adur': [2.0, 2.5, 3.0], 'ahdu': [1.25, 1.5, 1.75], 'acdn': 10.0, 'amcs': 80, 'aran': 250.0, 'amat': '', 'amsp': 5000,
          'aani': 'attack,slam'})
    hero('AQd2', 'Aroa', 'Blood Hunger', 'W', 1, I('sk_frenzy'),
         ['His blows give him %d%% of their damage as hit points. When he calls it up, he deals %d%% more damage for 15 seconds.|n|n%s 25 seconds.' % (v, d, CD)
          for v, d in ((12, 20), (18, 30), (24, 40))],
         'Feeds on what he strikes; can be called up for more damage.',
         {'Roa1': [0.2, 0.3, 0.4], 'Roa2': 0, 'Roa3': 0.0, 'Roa4': 0.0, 'adur': 15.0, 'ahdu': 15.0, 'acdn': 25.0, 'amcs': 60, 'aare': 1.0, 'atar': 'self', 'abuf': FRENZY_BUFF,
          'acat': '', 'atat': ''})
    hero('AQd3', 'ACev', 'Carrion Feast', 'E', 2, I('sk_feast'),
         ['When a unit dies within 600 of him, he regains %d%% of its hit points (at most %d) and half as much mana.' % (p, m) for p, m in ((5, 45), (8, 75), (11, 105))],
         'The dead near him feed him.', {'Eev1': [0.0, 0.0, 0.0]})
    hero('AQd4', 'AHav', 'Ravenous Form', 'R', 3, I('sk_invasion'),
         ['Sheds his shell for 25 seconds: 300 more hit points, 25 more damage, and 35%% of his blows deal 45 more damage and stun for a second. Below '
          '15%% of his life he takes 60%% less damage.|n|n%s 120 seconds.' % CD],
         'Grows into a horror that is hard to kill.',
         {'Hav1': 3.0, 'Hav2': 300.0, 'Hav3': 25.0, 'Hav4': 0.0, 'adur': 25.0, 'ahdu': 25.0, 'acdn': 120.0, 'amcs': 125, 'aani': 'spell,slam'})
    # ---- the Brood Queen
    hero('AQq1', 'ANcl', 'Host', 'Q', 0, I('sk_host'),
         ['Plants eggs in an enemy: for 8 seconds they eat at it and at the enemies within 200 for %d damage a second, then %d Spiderlings '
          'burst out. On a friend it is nectar: %d hit points over 8 seconds. Grows with her Intelligence.|n|n%s 12 seconds.' % (d, n, h, CD)
          for d, n, h in ((10, 2, 160), (15, 3, 260), (20, 4, 360))],
         'Eggs in an enemy, nectar for a friend.',
         dict(cast('parasite', 1), acdn=12.0, amcs=90, aran=700.0, atar='air,ground,organic,enemy,friend,neutral,self,vuln', aani='spell,throw'))
    hero('AQq2', 'ANcl', 'Royal Clutch', 'W', 1, I('sk_clutch'),
         ['Lays an Egg Sac of her own blood at a point: %d Spiderlings crawl out of it, one every 2 seconds. If it is still whole then, it is an Egg '
          'Sac like the others.|n|n%s 20 seconds.' % (n, CD) for n in (3, 4, 5)],
         'An Egg Sac that sends out Spiderlings.',
         dict(cast('summonfactory', 2), acdn=20.0, amcs=100, aran=500.0, aani='spell'))
    hero('AQq3', 'ANcl', 'Molt', 'E', 2, I('sk_molt'),
         ['Casts off her skin: she regains %d hit points, the enemies within 300 take %d damage, and %d Spiderling%s out of it. Grows with her Intelligence.|n|n%s 18 seconds.' % (h, d, n, s, CD)
          for h, d, n, s in ((100, 80, 1, ' crawls'), (170, 130, 2, 's crawl'), (240, 180, 3, 's crawl'))],
         'Heals her, hurts those near her.',
         dict(cast('metamorphosis', 0), acdn=18.0, amcs=85, aare=300.0, aani='spell,slam'))
    hero('AQq4', 'ANcl', 'Sea of Bile', 'R', 3, I('sk_sea'),
         ['Bile wells up over an area of 400 for 12 seconds: enemies on the ground in it take 30 damage a second and are slowed, buildings take 40. '
          'Grows with her Intelligence.|n|n%s 110 seconds.' % CD],
         'A sea of bile that eats units and buildings.',
         dict(cast('deathanddecay', 2, True), acdn=110.0, amcs=175, aran=800.0, aare=400.0, aani='spell,slam'))
    # ---- the Grand Vizier
    hero('AQv1', 'ANcl', 'Silken Pull', 'Q', 0, I('sk_abduct'),
         ['Throws his silk round a unit. A friend is pulled to him and heals %d hit points; an enemy takes %d damage and is pulled %d closer. '
          'Grows with his Intelligence.|n|n%s 11 seconds.' % (h, d, r, CD) for h, d, r in ((180, 100, 250), (280, 160, 325), (380, 220, 400))],
         'Pulls friends out of a fight and enemies into one.',
         dict(cast('spiritlink', 1), acdn=11.0, amcs=85, aran=800.0, atar='air,ground,enemy,friend,neutral,vuln', aani='spell'))
    ability(recs, 'AQv2', 'AHab', dict({
        'anam': 'Mind-Eater Aura', 'aher': 1, 'abpx': 1, 'abpy': 2, 'aart': I('sk_mind'), 'arar': I('sk_mind'), 'alev': 3, 'arlv': 1, 'alsk': 2, 'areq': '',
        'Hab1': [0.3, 0.6, 0.9], 'aare': 900.0, 'abuf': MIND_BUFF, 'atat': ''}, **dict(tips('Mind-Eater Aura', 'W', [
            'The blows of the friends within 900 feed on the minds of enemies: %d%% of their damage comes back to them as mana, and they regain mana faster.' % p
            for p in (6, 10, 14)]), **learn('Mind-Eater Aura', 'W', 'Friends near him draw mana out of their blows.', 1))))
    hero('AQv3', 'ANcl', 'Grave Frost', 'E', 2, I('sk_field'),
         ['Ice bursts out of the ground of an area 9 times within 4 seconds: %d damage each to the enemies on the ground within 150, slowed for 3 '
          'seconds. Grows with his Intelligence.|n|n%s 13 seconds.' % (d, CD) for d in (30, 50, 70)],
         'Bursts of ice over an area.',
         dict(cast('blizzard', 2, True), acdn=13.0, amcs=110, aran=800.0, aare=300.0, aani='spell'))
    hero('AQv4', 'ANcl', 'Heart of the Web', 'R', 3, I('sk_pull'),
         ['Draws in the web of the world: the enemies within 500 of him are dragged to him, take 150 to 300 damage - the farther they came, the more - '
          'and are held for 1.5 seconds. Grows with his Intelligence.|n|n%s 100 seconds.' % CD],
         'Drags the enemies round him together.',
         dict(cast('starfall', 0), acdn=100.0, amcs=150, aare=500.0, aani='spell'))
    # ---- the Frostspinner
    hero('AQf1', 'ACbf', 'Rime Breath', 'Q', 0, I('sk_breath'),
         ['A breath of frost in a cone: %d damage to the enemies in it, slowed for 4 seconds.|n|n%s 10 seconds.' % (d, CD) for d in (80, 140, 200)],
         'A cone of frost.',
         {'Ucs1': [80.0, 140.0, 200.0], 'Ucs2': 99999.0, 'Ucs3': 650.0, 'Ucs4': 200.0, 'Nbf5': 0.0, 'adur': 4.0, 'ahdu': 4.0, 'acdn': 10.0, 'amcs': 90, 'aran': 650.0,
          'atar': 'ground,air,enemy,neutral', 'aani': 'spell'})
    hero('AQf2', 'ANcl', 'Ice Web', 'W', 1, I('sk_iceweb'),
         ['Spins a web of ice over an area of %d: the enemies in it are held for 3 seconds (1.5 on heroes), and whoever walks in it is slowed for 8 '
          'seconds.|n|n%s 14 seconds.' % (r, CD) for r in (200, 250, 300)],
         'A web that holds and slows.',
         dict(cast('web', 2, True), acdn=14.0, amcs=90, aran=700.0, aare=[200.0, 250.0, 300.0], aani='attack,slam'))
    ability(recs, 'AQf3', 'ACvs', dict({
        'anam': 'Chilling Venom', 'aher': 1, 'abpx': 2, 'abpy': 2, 'aart': I('sk_venom'), 'arar': I('sk_venom'), 'alev': 3, 'arlv': 1, 'alsk': 2, 'areq': '',
        'Poi1': [6.0, 11.0, 16.0], 'Poi2': [0.1, 0.15, 0.2], 'Poi3': [0.15, 0.22, 0.3], 'adur': 5.0, 'ahdu': 3.0, 'abuf': VENOM_BUFF, 'atar': 'air,ground,organic'},
        **dict(tips('Chilling Venom', 'E', [
            'Her shots carry venom: for 5 seconds (3 on heroes) the target takes %d damage a second, moves %d%% and attacks %d%% slower.' % (d, m, a)
            for d, m, a in ((6, 15, 10), (11, 22, 15), (16, 30, 20))]), **learn('Chilling Venom', 'E', 'Shots that poison and slow.', 2))))
    hero('AQf4', 'ANcl', 'Whiteout', 'R', 3, I('sk_white'),
         ['A storm of snow over an area of 450 for 10 seconds: the enemies in it take 35 damage a second and move and attack much slower. Grows with her Agility.|n|n%s 110 seconds.' % CD],
         'A storm of snow.',
         dict(cast('monsoon', 2, True), acdn=110.0, amcs=175, aran=800.0, aare=450.0, aani='spell'))
    # ---- what the script casts
    ability(recs, 'AQs9', 'AHtb', {                             # the stun of a trap or of a blow, the grip of the Heart of the Web
        'anam': 'Nerubian (stun)', 'aher': 0, 'alev': 2, 'arlv': 0, 'Htb1': 0.0, 'adur': [1.0, 1.5], 'ahdu': [1.0, 1.5], 'acdn': 0.0, 'amcs': 0, 'aran': 99999.0, 'amat': '', 'amsp': 5000,
        'atar': 'air,ground,enemy,neutral,organic,mechanical', 'areq': ''})
    ability(recs, 'AQza', 'Aasl', {                             # what lies on the ground: 1 Regurgitate, 2 Sea of Bile, 3 Whiteout, 4-6 Ice Web
        'anam': 'Nerubian (slow ground)', 'alev': 6, 'atar': ['ground,enemy,neutral,vuln,invu', 'ground,enemy,neutral,vuln,invu'] + ['air,ground,enemy,neutral,vuln,invu'] * 4,
        'abuf': SLOW_BUFF, 'aare': [300.0, 400.0, 450.0, 200.0, 250.0, 300.0], 'Slo1': [-0.5, -0.35, -0.4, -0.4, -0.4, -0.4], 'Slo2': [-0.5, 0.0, -0.4, 0.0, 0.0, 0.0], 'Slo3': 0})
    ability(recs, 'AQhd', 'Sch2', {'anam': 'Dominion (while it works)', 'Car1': 1, 'areq': 'nN99'})
    ability(recs, 'AQts', 'Atru', {'anam': 'Perceive (true sight)', 'aran': 800.0})
    # ---- the Brood Pouch
    ability(recs, 'AQpo', 'AIbl', {'anam': 'Brood Pouch', 'Ibl1': EGG, 'aran': 250.0, 'acdn': 5.0})


# --------------------------------------------------------------------------- units
FALLS = {}                      # unit id: the key of the model whose death it has to be given time for (_falls)
AIR_GROUND = 'ground,structure,debris,air,item,ward'
ON_GROUND = 'ground,structure,debris,item,ward'


def _units(recs):
    inv = 'Aihn'
    ups = lambda *a: ','.join(a + (BACKPACK,))
    plain = {'uclr': 255, 'uclg': 255, 'uclb': 255}

    def U(nid, base, name, mk, x, y, key, tip, f):
        FALLS[nid] = mk
        _unit(recs, nid, base, name, M(mk), I(mk), x, y, key, tip, dict(plain, **dict({
            'ureq': '', 'uaen': 1, 'uhpr': 0.5, 'uhrt': 'always', 'utyp': 'peon' if nid in (LABORER, TENDER) else '', 'ubui': '', 'uspa': ''}, **f)))
    walk = lambda v: {'uwal': float(v), 'urun': float(v)}
    launch = lambda y, z, x=0: {'ulpx': float(x), 'ulpy': float(y), 'ulpz': float(z), 'ulsz': 10.0}
    shade = lambda w, back=None: {'ushw': float(w), 'ushh': float(w), 'ushx': float(back or w * .42), 'ushy': float(back or w * .42)}
    strike = lambda b, d, s, cd, hit, back=.5, **k: dict({'ua1b': b, 'ua1d': d, 'ua1s': s, 'ua1c': cd, 'udp1': hit, 'ubs1': back}, **k)

    def fly(high, low=0.0):
        return {'umvt': 'fly', 'umvh': float(high), 'umvf': float(low), 'udea': 0, 'utar': 'air', 'ushu': 'ShadowFlyer'}

    # ---- workers
    U(LABORER, 'hpea', 'Scarab Laborer', 'beetle', 0, 0, 'S', 'Train @Scarab Laborer', dict(walk(230), **dict(shade(90), **dict(strike(3, 1, 3, 1.6, .42), **{
        'usca': 1.75, 'ussc': 0.9, 'uabi': 'AQhl,Ahrp,AQtr', 'uhpm': 200, 'udef': 0, 'ugol': 50, 'ulum': 0, 'ufoo': 1, 'ubld': 12, 'umvs': 250, 'usnd': 'Scarab', 'uspa': '',
        'uimz': 25.0, 'upgr': WOOD,
        'ubui': ','.join([HALL1, CHAMBERS, SILK, MINE, TUNNEL, ALTAR, SEERS, WARREN, MAUSOLEUM, VAULT]),
        '_text': 'A beetle of the lowest caste. Gathers lumber, raises and mends the buildings of the Nerubians and buries Trapdoor Spiders. It does not '
                 'dig gold: Brood Tenders do.'}))))
    U(TENDER, 'uaco', 'Brood Tender', 'tender', 1, 0, 'T', 'Train Brood @Tender', dict(walk(190), **dict(shade(170), **dict(strike(13, 1, 3, 1.35, .47), **{
        'usca': 0.85, 'ussc': 1.3, 'uabi': 'Aaha,AQly,AQnc,AQtu,' + inv, 'uhpm': 650, 'udef': 2, 'udty': 'large', 'ugol': 160, 'ulum': 0, 'ufoo': 1, 'ubld': 20, 'umvs': 230,
        'usnd': 'Nerubian', 'uimz': 60.0, 'umpm': 175, 'umpi': 100, 'umpr': 0.6, 'ua1r': 110, 'ua1t': 'normal', 'ulev': 3, 'upgr': ups(MELEE, SHELL, BREED),
        '_text': 'She tends the brood. Digs the gold of a Webbed Gold Mine (three to a mine), lays Egg Sacs, heals friends, crawls home through '
                 'deep tunnels - and inside a building she makes it shoot and lay Egg Sacs.'}))))
    # ---- what the Warrior Chambers teach the brood
    U(WARRIOR, 'hfoo', 'Nerubian Warrior', 'warrior', 0, 0, 'W', 'Hatch Nerubian @Warrior', dict(walk(250), **dict(shade(170), **dict(strike(13, 1, 3, 1.35, .30), **{
        'usca': 0.62, 'ussc': 1.35, 'uabi': 'AQru,' + inv, 'uhpm': 390, 'udef': 1, 'ugol': 125, 'ulum': 0, 'ufoo': 2, 'ubld': 24, 'umvs': 290, 'ucs1': 'WoodHeavyBash',
        'usnd': 'Nerubian', 'uimz': 65.0, 'ureq': CHAMBERS, 'upgr': ups(MELEE, SHELL, RUSH),
        '_text': 'A guard of the tombs. Melee; cheap and hard-hitting. Can learn Wild Rush.'}))))
    U(WEBSPINNER, 'ucry', 'Nerubian Webspinner', 'webspinner', 1, 0, 'E', 'Hatch N@erubian Webspinner', dict(launch(85, 45), **dict(walk(270), **dict(shade(170), **dict(
        strike(12, 1, 9, 1.75, .46), **{
            'usca': 0.64, 'ussc': 1.45, 'uabi': 'AQsw,' + inv, 'uhpm': 480, 'udef': 1, 'ugol': 175, 'ulum': 20, 'ufoo': 3, 'ubld': 28, 'umvs': 300, 'usnd': 'CryptFiend', 'uimz': 50.0,
            'uaen': 3, 'ua1t': 'pierce', 'ua1w': 'missile', 'ua1r': 550, 'uacq': 600.0, 'ua1g': ON_GROUND, 'ua1m': FX('silkshot'), 'ua1z': 1100,
            'ua2t': 'pierce', 'ua2w': 'msplash', 'ua2b': 15, 'ua2d': 1, 'ua2s': 7, 'ua2c': 1.75, 'ua2r': 550, 'ua2g': 'air', 'ua2m': FX('silkshot'), 'ua2z': 1100, 'udp2': .46, 'ubs2': .5,
            'ua2f': 40, 'ua2h': 90, 'ua2q': 130, 'uhd2': 0.5, 'uqd2': 0.25, 'uwu2': 1, 'ureq': CHAMBERS, 'upgr': ups(RANGED, SHELL, WEBS, EYES),
            '_text': 'A quick shooter. Its silk bursts among flying units. Can learn to hold its targets with Sticky Webs.'})))))
    U(JORMUNGAR, 'umtw', 'Jormungar', 'jormungar', 2, 0, 'J', 'Hatch @Jormungar', dict(launch(60, 75), **dict(walk(200), **dict(shade(230, 125), **dict(
        strike(44, 1, 10, 3.0, .60), **{
            'usca': 0.80, 'ussc': 1.9, 'uabi': 'AQbi,AQtx,' + inv, 'uhpm': 400, 'udef': 1, 'ugol': 175, 'ulum': 55, 'ufoo': 3, 'ubld': 36, 'umvs': 240, 'usnd': 'Arachnathid', 'uimz': 45.0,
            'udty': 'large', 'ua1t': 'siege', 'ua1w': 'artillery', 'ua1r': 1000, 'uacq': 1000.0, 'uamn': 200, 'ua1g': 'ground,structure,debris,tree,item,ward', 'ua1p': 'ground,structure,debris,tree,enemies,neutral',
            'ua1m': FX('bileshot'), 'ua1z': 800, 'uma1': 0.3, 'ureq': HALL2 + ',' + TUNNEL, 'upgr': ups(RANGED, SHELL, TOXIC),
            '_text': 'A worm of the ice that hurls bile from afar: strong against buildings and packed enemies, and harmless to your own units. Can learn '
                     'Toxic Shell. Cannot hit air units.'})))))
    # ---- what the Hall of Seers teaches it
    U(SEER, 'hsor', 'Nerubian Seer', 'seer', 0, 1, 'S', 'Hatch Nerubian @Seer', dict(launch(70, 60), **dict(walk(190), **dict(shade(150), **dict(strike(8, 1, 3, 1.8, .25), **{
        'usca': 1.15, 'ussc': 1.3, 'uabi': 'AQla,AQpv,AQpr,' + inv, 'uhpm': 340, 'udef': 0, 'ugol': 135, 'ulum': 35, 'ufoo': 2, 'ubld': 26, 'umvs': 280, 'usnd': 'Nerubian', 'uimz': 55.0,
        'umpm': 200, 'umpi': 75, 'umpr': 0.667, 'ua1t': 'magic', 'ua1r': 600, 'ua1g': AIR_GROUND, 'ua1m': FX('soulbolt'), 'ua1z': 900, 'ureq': SEERS, 'upgr': ups(SEER_TR, LARVAE),
        '_text': 'A keeper of dead memories. Plants larvae in enemies; once trained it sees far places (Adept) and shuts souls in silk (Master).'})))))
    U(SCHOLAR, 'hsor', 'Scarab Scholar', 'scholar', 1, 1, 'C', 'Hatch S@carab Scholar', dict(launch(60, 45), **dict(fly(110), **dict(shade(150), **dict(strike(9, 1, 3, 1.9, .55), **{
        'usca': 0.46, 'ussc': 1.3, 'uwal': 200.0, 'urun': 200.0, 'uabi': 'AQsu,AQcl,AQqk,' + inv, 'uhpm': 375, 'udef': 0, 'ugol': 130, 'ulum': 15, 'ufoo': 2, 'ubld': 24, 'umvs': 310,
        'usnd': 'Scarab', 'uimz': 45.0, 'umpm': 200, 'umpi': 75, 'umpr': 0.667, 'ua1t': 'magic', 'ua1r': 450, 'ua1g': AIR_GROUND, 'ua1m': FX('soulbolt'), 'ua1z': 900, 'ureq': SEERS,
        'upgr': ups(SCHOLAR_TR),
        '_text': 'A winged scribe of the old kingdom. Heals friends; once trained it cleanses magic (Adept) and quickens the blows of friends (Master). Flies.'})))))
    # ---- what the Webbed Mausoleum teaches it
    U(FLY, 'ugar', 'Carrion Fly', 'flyer', 3, 0, 'F', 'Hatch 2 Carrion @Flies', dict(fly(200, 30), **dict(shade(110), **dict(strike(8, 1, 3, 1.5, .21), **{
        'usca': 1.15, 'ussc': 1.0, 'uwal': 270.0, 'urun': 270.0, 'uabi': 'AQic', 'uhpm': 250, 'udef': 1, 'udty': 'none', 'ugol': 110, 'ulum': 20, 'ufoo': 1, 'ubld': 22, 'umvs': 380, 'usnd': 'Scarab',
        'uimz': 25.0, 'umpm': 0, 'uaen': 3, 'ua1t': 'normal', 'ua1w': 'normal', 'ua1r': 110, 'ua1g': ON_GROUND, 'ucs1': 'MetalLightChop',
        'ua2t': 'normal', 'ua2w': 'normal', 'ua2b': 15, 'ua2d': 1, 'ua2s': 5, 'ua2c': 1.3, 'ua2r': 110, 'ua2g': 'air', 'udp2': .21, 'ubs2': .5, 'ucs2': 'MetalLightChop', 'uwu2': 1,
        'ureq': MAUSOLEUM, 'upgr': ups(MELEE, WINGS, HATCH),
        '_text': 'Two of them hatch out of one Egg Sac. Quick hunters of flying units; weak against the ground.'}))))
    U(GLIDER, 'ugar', 'Bloodfang Glider', 'bloodseeker', 2, 1, 'G', 'Hatch Bloodfang @Glider', dict(launch(110, 10), **dict(fly(240, 60), **dict(shade(170), **dict(
        strike(15, 1, 4, 1.9, .38), **{
            'usca': 0.80, 'ussc': 1.8, 'uwal': 300.0, 'urun': 300.0, 'uabi': 'AQbl', 'uhpm': 600, 'udef': 1, 'udty': 'none', 'ugol': 220, 'ulum': 30, 'ufoo': 3, 'ubld': 34, 'umvs': 350,
            'usnd': 'Spider', 'uimz': 20.0, 'umpm': 0, 'uaen': 1, 'ua1t': 'pierce', 'ua1w': 'missile', 'ua1r': 450, 'uacq': 600.0, 'ua1g': AIR_GROUND, 'ua1m': FX('bileshot'), 'ua1z': 1000,
            'ureq': HALL2 + ',' + MAUSOLEUM, 'upgr': ups(RANGED, WINGS, BLEED),
            '_text': 'A winged spider whose spittle opens wounds that bleed for a long time. Attacks land and air units.'})))))
    U(SPITTER, 'umtw', 'Acid Scarab', 'spitter', 2, 2, 'A', 'Hatch @Acid Scarab', dict(launch(105, 30), **dict(fly(140, 30), **dict(shade(230), **dict(
        strike(38, 1, 6, 2.5, .60), **{
            'usca': 0.66, 'ussc': 2.2, 'uwal': 220.0, 'urun': 220.0, 'uabi': 'AQgu', 'uhpm': 900, 'udef': 3, 'udty': 'medium', 'ugol': 260, 'ulum': 100, 'ufoo': 5, 'ubld': 48, 'umvs': 270,
            'usnd': 'Scarab', 'uimz': 60.0, 'uaen': 3, 'ua1t': 'pierce', 'ua1w': 'artillery', 'ua1r': 500, 'uacq': 600.0, 'ua1g': 'ground,debris,item,ward', 'ua1p': 'ground,debris,tree,enemies,neutral',
            'ua1m': FX('bileshot'), 'ua1z': 900, 'uma1': 0.3, 'ua1f': 70, 'ua1h': 110, 'ua1q': 180, 'uhd1': 0.5, 'uqd1': 0.2,
            'ua2t': 'siege', 'ua2w': 'missile', 'ua2b': 52, 'ua2d': 1, 'ua2s': 16, 'ua2c': 2.0, 'ua2r': 800, 'ua2g': 'structure,tree', 'ua2m': FX('bileshot'), 'ua2z': 900, 'uma2': 0.3,
            'udp2': .60, 'ubs2': .5, 'uwu2': 1, 'ureq': HALL3 + ',' + MAUSOLEUM, 'upgr': ups(RANGED, WINGS, GUSH),
            '_text': 'A flying siege beast. Rains acid on packs of enemies and tears buildings down from afar. Can learn Regurgitate. Cannot hit air units.'})))))
    # ---- what the Beast Warren teaches it
    U(BROODMOTHER, 'otau', 'Broodmother', 'swarmmother', 0, 2, 'B', 'Hatch @Broodmother', dict(walk(190), **dict(shade(240), **dict(strike(24, 1, 6, 2.0, .25), **{
        'usca': 0.72, 'ussc': 2.0, 'uabi': 'AQdr,AQhs,AQth,' + inv, 'uhpm': 1400, 'udef': 5, 'udty': 'large', 'ugol': 300, 'ulum': 80, 'ufoo': 5, 'ubld': 46, 'umvs': 260, 'ucs1': 'WoodHeavyBash',
        'usnd': 'HeroCryptLord', 'uimz': 80.0, 'ureq': HALL2 + ',' + WARREN, 'upgr': ups(MELEE, SHELL, THORNS),
        '_text': 'A mountain of chitin that stands in front. Enemies near her strike weaker, and her hiss draws them to her. Can learn Spiked Thorns.'}))))
    U(BEHEMOTH, 'otau', 'Swarm Behemoth', 'warbeast', 1, 2, 'H', 'Hatch Swarm Be@hemoth', dict(walk(230), **dict(shade(250), **dict(strike(40, 1, 10, 1.65, .46), **{
        'usca': 0.62, 'ussc': 2.1, 'uabi': 'AQbr,AQyo,' + inv, 'uhpm': 1000, 'udef': 4, 'udty': 'large', 'ugol': 270, 'ulum': 80, 'ufoo': 5, 'ubld': 46, 'umvs': 290, 'ucs1': 'WoodHeavyBash',
        'usnd': 'HeroCryptLord', 'uimz': 80.0, 'ureq': HALL3 + ',' + WARREN, 'upgr': ups(MELEE, SHELL, BROOD),
        '_text': 'A beast bred for war, with its young round its feet. When it dies, more of them crawl out.'}))))
    # ---- the young, and what the Laborers bury
    for nid, name, mk, f in ((YOUNG[0], 'Spiderling', 'webspinner', {'uhpm': 180, 'ua1b': 9, 'ua1s': 3, 'usca': 0.26, 'ussc': 0.75}),
                             (YOUNG[1], 'Young Behemoth', 'warbeast', {'uhpm': 260, 'udef': 1, 'ua1b': 14, 'ua1s': 4, 'usca': 0.20, 'ussc': 0.85}),
                             (YOUNG[2], 'Royal Spiderling', 'frostspinner', {'uhpm': 280, 'udef': 1, 'ua1b': 15, 'ua1s': 4, 'usca': 0.27, 'ussc': 0.8})):
        U(nid, 'ncfs', name, mk, 0, 0, None, '', dict(shade(75), **dict(walk(200 if mk != 'warbeast' else 130), **dict({
            'uabi': '', 'ua1d': 1, 'ua1c': 1.35, 'udp1': .46, 'ubs1': .4, 'umvs': 330, 'umvt': 'foot', 'ufoo': 0, 'ugol': 0, 'ulum': 0, 'upgr': '', 'usnd': 'Spider', 'uimz': 25.0, 'ulev': 1,
            'ucol': 16.0, 'uept': 0, '_text': 'One of the young of the swarm.'}, **f))))
    U(TRAP, 'ohwd', 'Trapdoor Spider', 'trap', 0, 0, None, '', {
        'uaen': 0, 'uhpr': 0.0, 'uhpm': 120, 'usca': 1.1, 'ussc': 0.9, 'uimz': 20.0, 'usid': 450, 'usin': 450, 'uabi': 'Apiv', 'usnd': 'Spider', 'ubdg': 0,
        '_text': 'A spider under a lid of earth. It waits.'})

    # ---- buildings: the places of the Human build menu
    def B(nid, base, name, mk, x, y, key, tip, f):
        _unit(recs, nid, base, name, M(mk), I(mk if mk != 'nest' else 'hall%d' % (HALLS.index(nid) + 1)), x, y, key, tip, dict({
            'udtm': 2.8, 'ureq': '', 'uani': '', 'usca': 1.0, 'usnd': 'NerubianZiggurat', 'upgr': WALLS + ',Rgfo', 'uspa': '', 'ubsl': 'UndeadBuildingConstructionLoop'}, **f))

    def guard(b, s, cd, z, r=700):
        """a weapon that sleeps until a Tender is in the building (the hold AQho keeps it asleep)"""
        return {'uaen': 1, 'ua1t': 'pierce', 'ua1w': 'missile', 'ua1b': b, 'ua1d': 1, 'ua1s': s, 'ua1c': cd, 'ua1r': r, 'uacq': float(r), 'ua1g': AIR_GROUND, 'ua1m': FX('silkshot'), 'ua1z': 1100,
                'udp1': 0.1, 'ubs1': 0.1, 'utc1': 1, 'ulpx': 0.0, 'ulpy': 0.0, 'ulpz': float(z), 'uwu1': 1}
    rule = 'AQho,AQbt,AQsd,'
    dominion = ' A Brood Tender inside makes it shoot and lay Egg Sacs.'
    # (the halls shoot without the buttons Attack and Stop, like the stock Halls of the Dead: the workers stand on those places)
    hall = {'utra': LABORER + ',' + TENDER, 'ures': BACKPACK + ',' + BREED, 'uabi': rule + 'AQrc,Abdl,Argl', 'ufma': FOOD_HALL}
    B(HALL1, 'htow', 'Spider Nest', 'nest', 0, 0, 'N', 'Build Spider @Nest', dict(hall, **dict(guard(24, 7, 2.0, 170), **{
        'uupt': HALL2, 'udep': HALL2 + ',' + HALL3, 'uani': '', 'uwu1': 0,
        '_text': 'The heart of a nerubian colony. Trains Scarab Laborers and Brood Tenders, takes in gold and lumber, gives %d food and lays an Egg Sac for '
                 'nothing now and then.' % FOOD_HALL + dominion})))
    B(HALL2, 'hkee', 'Spider Hold', 'nest', 0, 2, 'U', '@Upgrade to Spider Hold', dict(hall, **dict(guard(29, 7, 2.0, 230), **{
        'uupt': HALL3, 'udep': HALL3, 'uani': 'upgrade,first', 'uwu1': 0, '_text': 'The second tier of the Nerubians.' + dominion})))
    B(HALL3, 'hcas', 'Throne of the Spider King', 'nest', 0, 2, 'U', '@Upgrade to Throne of the Spider King', dict(hall, **dict(guard(34, 7, 2.0, 280), **{
        'uupt': '', 'ureq': ALTAR, 'uani': 'upgrade,second', 'uwu1': 0, '_text': 'The third tier of the Nerubians: a throne like those of Azjol-Nerub.' + dominion})))
    B(CHAMBERS, 'hbar', 'Warrior Chambers', 'chambers', 1, 0, 'W', 'Build @Warrior Chambers', dict(guard(17, 4, 1.8, 130), **{
        'utra': '', 'ures': ','.join([RUSH, WEBS, TOXIC, FOOD]), 'uabi': rule + 'Abds', 'ugol': 150, 'ulum': 45,
        '_text': 'Lets Nerubian Warriors and Webspinners hatch. Teaches them their arts.' + dominion}))
    B(SILK, 'hlum', 'Silk Works', 'silkworks', 2, 0, 'S', 'Build @Silk Works', {
        'ures': ','.join([MELEE, RANGED, SHELL, WINGS, FOOD, WOOD, EYES, WALLS]), 'ugol': 130, 'ulum': 40,
        '_text': 'Takes in lumber. Lays up food, betters the claws, venom and shells of the brood and lets the Laborers bury Trapdoor Spiders.'})
    B(MINE, 'ugol', 'Webbed Gold Mine', 'mine', 3, 0, 'G', 'Build Webbed @Gold Mine', {
        'uabi': 'AQgm', 'usnd': 'NerubianZiggurat', 'ugol': 180, 'ulum': 120, 'ubld': 60, 'uhpm': 900,
        '_text': 'Spun over a gold mine. Three Brood Tenders dig its gold without having to carry it.'})
    B(TUNNEL, 'hhou', 'Deep Tunnel', 'tunnel', 0, 1, 'D', 'Build @Deep Tunnel', {
        'uabi': 'AQex', 'ufma': 0, 'ugol': 100, 'ulum': 90, 'ubld': 40, 'uhpm': 550, 'upat': 'PathTextures\\4x4SimpleSolid.tga',
        '_text': 'A way down. Right-click it with your units: they come out of the tunnel you marked as the exit. Lets the Jormungar hatch.'})
    B(ALTAR, 'halt', 'Altar of Azjol', 'altar', 1, 1, 'A', 'Build @Altar of Azjol', {
        'utra': ','.join(HEROES), '_text': 'Summons and revives the heroes of the Nerubians.'})
    B(SEERS, 'hars', 'Hall of Seers', 'seers', 2, 1, 'H', 'Build @Hall of Seers', dict(guard(17, 4, 1.8, 90), **{
        'utra': '', 'ures': ','.join([SEER_TR, SCHOLAR_TR, LARVAE]), 'ureq': HALL2, 'uabi': rule + 'Abds', 'ugol': 150, 'ulum': 120,
        '_text': 'Lets Nerubian Seers and Scarab Scholars hatch, and teaches them their spells.' + dominion}))
    B(WARREN, 'harm', 'Beast Warren', 'warren', 3, 1, 'B', 'Build @Beast Warren', dict(guard(17, 4, 1.8, 80), **{
        'utra': '', 'ures': ','.join([BROOD, THORNS]), 'ureq': HALL2 + ',' + CHAMBERS, 'uabi': rule + 'Abds', 'ugol': 150, 'ulum': 150,
        '_text': 'Lets Broodmothers and, later, Swarm Behemoths hatch.' + dominion}))
    B(MAUSOLEUM, 'hgra', 'Webbed Mausoleum', 'mausoleum', 0, 2, 'M', 'Build Webbed @Mausoleum', dict(guard(17, 4, 1.8, 120), **{
        'utra': '', 'ures': ','.join([HATCH, BLEED, GUSH]), 'ureq': HALL2, 'uabi': rule + 'Abds', 'ugol': 160, 'ulum': 130,
        '_text': 'Lets Carrion Flies, Bloodfang Gliders and, later, Acid Scarabs hatch.' + dominion}))
    B(VAULT, 'hvlt', 'Vault of Relics', 'vault', 2, 2, 'V', 'Build @Vault of Relics', {
        'umki': ','.join(['hslv', 'plcl', POUCH, 'phea', 'pman', 'stwp', ORB]),
        '_text': 'Sells what the dead kings left behind: potions, scrolls and the Brood Pouch.'})
    U(EGG, 'hhou', 'Egg Sac', 'egg', 0, 0, None, '', {
        'uaen': 0, 'uabi': '', 'ufma': 0, 'ugol': 0, 'ulum': 0, 'ubld': 5, 'uhpm': 200, 'udef': 4, 'uhpr': 2.0, 'usca': 0.85, 'ussc': 1.0, 'udtm': 0.1, 'uspa': FX('hatch'), 'upat': '', 'ucol': 0.0,
        'upgr': BREED, 'usnd': 'NerubianZiggurat', 'uubs': '', 'ushb': '', 'uimz': 25.0, 'utra': ','.join(FIGHTERS), 'usid': 700, 'usin': 700,
        '_text': 'One fighter hatches out of it, then it is gone. The buildings of the Nerubians decide what can hatch.'})
    del FALLS[EGG]

    # ---- heroes
    hero_base = dict(plain, urq1=HALL2, urq2=HALL3, urqc=3, upru=1)

    def H(nid, base, cls, proper, mk, x, key, tip, prim, st, ag, it, abil, f):
        FALLS[nid] = mk
        g = dict(hero_base, upro=proper, upra=prim, ustr=st[0], ustp=st[1], uagi=ag[0], uagp=ag[1], uint=it[0], uinp=it[1], uhab=abil, uabi='AInv', ureq='')
        g.update(HB.DAY)
        g.update(f)
        _unit(recs, nid, base, cls, M(mk), I(mk), x, 0, key, tip, g)
    H(DEVOURER, 'Hpal', 'Scarab Devourer', "Akh'zerat", 'devourer', 0, 'D', 'Summon Scarab @Devourer', 'STR', (25, 2.9), (14, 1.4), (14, 1.6),
      'AQd1,AQd2,AQd3,AQd4', dict(walk(210), **dict(shade(230), **{
          'usca': 1.0, 'ussc': 1.8, 'usnd': 'HeroCryptLord', 'ucs1': 'WoodHeavyBash', 'udp1': .47, 'ubs1': .6, 'uimz': 80.0, 'umvs': 290,
          '_text': 'Melee hero, a scarab that never stops feeding. Every wound he strikes and every death near him makes him whole again. |n|nCan learn Gaping '
                   'Wound, Blood Hunger, Carrion Feast and Ravenous Form.'})))
    H(QUEEN, 'Hblm', 'Brood Queen', "Neth'ira", 'broodqueen', 1, 'Q', 'Summon Brood @Queen', 'INT', (18, 2.0), (14, 1.3), (23, 2.9),
      'AQq1,AQq2,AQq3,AQq4', dict(launch(95, 85), **dict(walk(250), **dict(shade(210), **{
          'usca': 0.95, 'ussc': 1.6, 'usnd': 'Nerubian', 'udp1': .21, 'ubs1': .6, 'ua1m': FX('bileshot'), 'ua1r': 600, 'ua1z': 1000, 'uimz': 85.0, 'umvs': 290,
          '_text': 'Ranged caster, mother of a brood without end. Her eggs hatch in enemies, in the ground and in her own cast-off skin. |n|nCan learn Host, Royal '
                   'Clutch, Molt and Sea of Bile.'}))))
    H(VIZIER, 'Hblm', 'Grand Vizier', "Zir'kahn", 'vizier', 2, 'V', 'Summon Grand @Vizier', 'INT', (21, 2.4), (14, 1.4), (22, 2.7),
      'AQv1,AQv2,AQv3,AQv4', dict(walk(230), **dict(shade(210), **{
          'usca': 0.85, 'ussc': 1.7, 'usnd': 'Nerubian', 'udp1': .58, 'ubs1': .4, 'ua1w': 'normal', 'ua1t': 'hero', 'ua1r': 128, 'ua1m': '', 'ucs1': 'MetalHeavySlice', 'uimz': 85.0,
          'umvs': 290, 'ua1b': 3, 'ua1c': 1.9, 'udef': 1,
          '_text': 'Melee caster, voice of the dead kings. Pulls friends out of danger and enemies into it, and eats at minds. |n|nCan learn Silken Pull, Mind-Eater '
                   'Aura, Grave Frost and Heart of the Web.'})))
    H(FROST, 'Emoo', 'Frostspinner', "Ysk'ara", 'frostspinner', 3, 'F', 'Summon @Frostspinner', 'AGI', (18, 2.0), (22, 2.0), (17, 2.1),
      'AQf1,AQf2,AQf3,AQf4', dict(launch(120, 65), **dict(walk(270), **dict(shade(230), **{
          'usca': 0.95, 'ussc': 1.9, 'usnd': 'CryptFiend', 'udp1': .46, 'ubs1': .5, 'ua1m': FX('frostshot'), 'ua1r': 600, 'ua1z': 1200, 'uimz': 65.0, 'umvs': 290,
          '_text': 'Ranged hero, weaver of the cold halls of Northrend. Her webs are ice, her venom is winter. |n|nCan learn Rime Breath, Ice Web, Chilling Venom and '
                   'Whiteout.'}))))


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
            (MELEE, 'Rhme', 'Girded Pincers', 'attack damage of the Tenders, Warriors, Carrion Flies, Broodmothers and Behemoths', 'rs_pincer'),
            (RANGED, 'Rhra', 'Deadly Venom', 'attack damage of the Webspinners, Jormungars, Gliders and Acid Scarabs', 'rs_venom'),
            (SHELL, 'Rhar', 'Hardened Carapace', 'armor of the Tenders, Warriors, Webspinners, Jormungars, Broodmothers and Behemoths', 'rs_shell'),
            (WINGS, 'Rhla', 'Tempered Wings', 'armor of the Carrion Flies, Gliders and Acid Scarabs', 'rs_wing'))):
        names = [name, 'Improved ' + name, 'Advanced ' + name]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s' % n for n in names], 'gub1': ['Increases the %s.' % text] * 3, 'greq': TIERS,
            'gar1': [I('%s%d' % (icons, i)) for i in (1, 2, 3)], 'gbpx': x, 'gbpy': 0})
    for nid, base, unit, key, x, icon, texts in (
            (SEER_TR, 'Rhst', 'Seer', 'R', 0, 'seer', ('Seers learn Perceive, and gain mana and hit points.', 'Seers learn Soul Prison, and gain more mana and hit points.')),
            (SCHOLAR_TR, 'Rhpt', 'Scholar', 'C', 1, 'scholar',
             ('Scholars learn Cleanse, and gain mana and hit points.', 'Scholars learn Quicken, and gain more mana and hit points.'))):
        names = ['%s Adept Training' % unit, '%s Master Training' % unit]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % key) for n in names], 'ghk1': [key, key], 'gub1': list(texts),
            'gar1': [I('rs_%s%d' % (icon, i)) for i in (1, 2)], 'gbpx': x, 'gbpy': 2, 'greq': ['', HALL3]})

    def one(nid, name, key, x, y, icon, text, req, cost, f=None):
        upgrade(recs, nid, 'Rhfs', dict({
            'gnam': name, 'gtp1': 'Research %s [%s]' % (name, Y % key), 'ghk1': key, 'gub1': text, 'gar1': icon, 'gbpx': x, 'gbpy': y, 'greq': req, 'glvl': 1,
            'gglb': cost[0], 'glmb': cost[1], 'gtib': cost[2]}, **(f or {})))
    one(RUSH, 'Wild Rush', 'R', 0, 2, I('rs_rush'), 'Nerubian Warriors learn to charge.', HALL2, (75, 75, 40))
    one(WEBS, 'Sticky Webs', 'E', 1, 2, I('rs_webs'), 'The shots of the Webspinners can hold their target and pull flying units to the ground.', HALL2, (100, 125, 45))
    one(TOXIC, 'Toxic Shell', 'T', 2, 2, I('rs_toxic'), 'The Jormungar poison the enemies near them.', HALL3, (100, 125, 45))
    one(HATCH, 'Hatching Swarm', 'H', 0, 2, I('rs_hatch'), 'A Spiderling hatches out of each flying enemy the Carrion Flies kill.', '', (75, 75, 40))
    one(GUSH, 'Regurgitate', 'G', 2, 2, I('rs_gush'), 'Acid Scarabs learn to pour bile over an area.', HALL3, (100, 125, 45))
    one(BLEED, 'Deep Wounds', 'W', 1, 2, I('rs_bleed'), 'The wounds of the Bloodfang Gliders bleed much more.', HALL3, (125, 125, 45),
        {'gef1': 'rlev', 'gba1': 1.0, 'gmo1': 0.0, 'gco1': 'AQbl'})
    one(LARVAE, 'Ripe Larvae', 'L', 2, 2, I('rs_larvae'), 'A third Spiderling crawls out of enemies that die with Larvae in them.', HALL3, (100, 100, 45),
        {'gef1': 'rlev', 'gba1': 1.0, 'gmo1': 0.0, 'gco1': 'AQla'})
    one(BROOD, 'Brood Sacs', 'B', 0, 2, I('rs_brood'), 'Two more Spiderlings crawl out of a dead Swarm Behemoth.', HALL3, (125, 100, 45))
    one(THORNS, 'Spiked Thorns', 'T', 1, 2, I('rs_thorns'), 'Whoever strikes a Broodmother in melee takes part of the damage himself.', '', (100, 125, 45))
    one(EYES, 'Ocular Refinement', 'O', 1, 1, I('rs_eyes'), 'The Webspinners shoot 150 farther.', HALL3, (100, 125, 45), {'gef1': 'ratr', 'gba1': 150.0, 'gmo1': 0.0})
    one(BREED, 'Swift Brood', 'W', 1, 2, I('rs_breed'), 'The nests lay their Egg Sacs a third sooner, and the Tenders lay theirs for 15 gold less.', HALL2, (125, 100, 50))
    names = ['Food Reserve %d' % i for i in range(1, FOOD_LEVELS + 1)]
    upgrade(recs, FOOD, 'Rhfs', {
        'glvl': FOOD_LEVELS, 'gnam': names, 'gtp1': ['Lay up a Food Reserve [%s]' % (Y % 'F')] * FOOD_LEVELS, 'ghk1': ['F'] * FOOD_LEVELS,
        'gub1': ['Nerubians build no farms: each reserve they lay up raises the food limit by %d for good.' % FOOD_STEP] * FOOD_LEVELS,
        'gar1': [I('rs_food')] * FOOD_LEVELS, 'gbpx': 3, 'gbpy': 1, 'greq': [''] * FOOD_LEVELS, 'gglb': 100, 'gglm': 10, 'glmb': 40, 'glmm': 10, 'gtib': 30, 'gtim': 0})
    names = ['Forest Webs', 'Dense Forest Webs']
    upgrade(recs, WOOD, 'Rhlh', {
        'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'W') for n in names], 'ghk1': ['W', 'W'],
        'gub1': ['Scarab Laborers carry 8 more lumber.', 'Scarab Laborers carry another 8 more lumber.'], 'gba1': 8.0, 'gmo1': 8.0,
        'gar1': [I('rs_wood')] * 2, 'gbpx': 0, 'gbpy': 1, 'greq': [HALL2, HALL3]})
    names = ['Spun Walls', 'Bound Walls', 'Walls of Azjol']
    upgrade(recs, WALLS, 'Rhac', {
        'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % 'L') for n in names], 'ghk1': ['L'] * 3,
        'gub1': ['Silk hard as stone: more armor and hit points for the buildings of the Nerubians.'] * 3,
        'gar1': [I('up_nest%d' % i) for i in (1, 2, 3)], 'gbpx': 2, 'gbpy': 1, 'greq': TIERS})


# --------------------------------------------------------------------------- the stock requirements
def _equivalents(u):
    """the stock researches and items the Nerubians use need a Keep / Castle / Arcane Vault: their halls and vault count"""
    for sid, extra in (('hkee', [HALL2, HALL3]), ('hcas', [HALL3]), ('hvlt', [VAULT])):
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
            (SNARE_G, 'Beng', 'Webbed', 'Held in a nerubian web: it cannot move.', FX('snare'), 'origin', 'sk_webs'),
            (SNARE_A, 'Bena', 'Webbed', 'Pulled out of the sky by a nerubian web.', FX('snare'), 'origin', 'sk_webs'),
            (BLEED_BUFF, 'Bpoi', 'Bleeding', 'Loses hit points from an open wound.', 'Abilities\\Spells\\NightElf\\Barkskin\\BarkSkinTarget.mdl', 'chest', 'sk_bleed'),
            (VENOM_BUFF, 'Bpoi', 'Chilling Venom', 'Cold venom: loses hit points, moves and attacks slower.', 'Abilities\\Spells\\Other\\FrostDamage\\FrostDamage.mdl', 'chest', 'sk_venom'),
            (DREAD_BUFF, 'BOac', 'Dread', 'Cowed by a Broodmother: its attacks deal less damage.', '', 'overhead', 'sk_dread'),
            (FRENZY_BUFF, 'Broa', 'Blood Hunger', 'Deals more damage.', 'Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl', 'hand,left', 'sk_frenzy'),
            (QUICK_BUFF, 'Bblo', 'Quickened', 'Attacks faster.', 'Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl', 'hand,left', 'sk_quicken'),
            (MIND_BUFF, 'BHab', 'Mind-Eater Aura', 'Draws mana out of its blows.', '', 'origin', 'sk_mind'),
            (TOXIC_BUFF, 'Bpig', 'Toxic Shell', 'Breathes the vapours of a Jormungar: loses hit points.', 'Abilities\\Weapons\\PoisonSting\\PoisonStingTarget.mdl', 'chest', 'sk_toxic'),
            (NECTAR_BUFF, 'Brej', 'Healing Nectar', 'Regains hit points.', FX('nectar'), 'origin', 'sk_nectar'),
            (SLOW_BUFF, 'Basl', 'Mired', 'Bile, webs or snow: moves and attacks slower.', '', 'origin', 'sk_gush')):
        w3o.new_object(h, bid, base, [('fnam', 3, name), ('ftip', 3, name), ('fube', 3, text), ('ftat', 3, art), ('fta0', 3, at), ('fart', 3, I(icon))])


# --------------------------------------------------------------------------- items
def _items(t):
    for nid, base, name, tip, key, x, y, text, f in (
            (POUCH, 'tgrh', 'Brood Pouch', 'Purchase @Brood Pouch', 'B', 2, 0, 'Lays an Egg Sac where the hero stands. Can be used 3 times.',
             {'iabi': 'AQpo', 'icid': 'AQpo', 'iuse': 3, 'igol': 120, 'ilum': 0, 'isto': 2, 'istr': 90, 'isst': 0, 'ilev': 1, 'iico': I('sk_lay'), 'ureq': ''}),
            (ORB, 'oven', 'Orb of Venom', 'Purchase @Orb of Venom', 'O', 3, 0,
             "Adds 5 bonus damage to the attack of a hero, and the hero's attacks also hit air units and poison the target.",
             {'igol': 325, 'isto': 1, 'istr': 120, 'isst': 0, 'ureq': HALL3})):
        VD.obj(t, nid, base, dict({'unam': name, 'utip': VD.hot(tip), 'uhot': key, 'utub': text, 'ides': text, 'ubpx': x, 'ubpy': y}, **f))


# --------------------------------------------------------------------------- apply
def apply(w3a_bytes, w3u_bytes, w3q_bytes, w3h_bytes, w3t_bytes):
    a = w3a.parse(w3a_bytes)
    u = w3o.parse(w3u_bytes)
    q = VD._parse(w3q_bytes, w3a)
    h = w3o.parse(w3h_bytes)
    t = VD._parse(w3t_bytes, w3o)
    _abilities(a)
    ability(a, 'AQgm', 'Abgm', {'anam': 'Webbed Gold Mine', 'Bgm1': 10, 'Bgm2': 1.0, 'Bgm3': 3, 'Bgm4': 260.0})
    _units(u)
    _falls(u, files())
    _upgrades(q)
    _equivalents(u)
    _buffs(h)
    _items(t)
    return w3a.write(a), w3o.write(u), w3a.write(q), w3o.write(h), w3o.write(t)


def files():
    return NA.files()
