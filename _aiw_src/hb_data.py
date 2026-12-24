"""The Highborne: a sixth race, picked in the lobby with Handicap 80% (object data; the script is hb_code.j).

apply(w3a, w3u, w3q, w3h) -> (w3a, w3u, w3q, w3h)     files() -> the imports (hb_assets.py)

Plan approved 2026-12-21 (memory project-highborne-race): the buildings of the Nightborne map, the units and heroes of
the user's Highborne folder. The Highborne play like the Human race they mirror - Servants harvest and build like
peasants, the buildings take the places of the Human ones they are made from (the Arcane Forge is the Lumber Mill
and the Blacksmith in one, the Font of Eternity is a farm with a mana pool) - and the numbers follow the Human units.

Lore: Queen Azshara's court before the Sundering. The Palace Guard and the Queen's Champion keep Zin-Azshari; the
Arcanists and Sorceresses draw on the Well of Eternity; the heroes are Jarod Shadowsong (captain of the guard), Lady
Vashj (the queen's handmaiden), Dath'Remar Sunstrider (the magister who would found Quel'Thalas) and the young
Illidan Stormrage.

ids: units hB01..hB15, buildings hB20..hB34, heroes HH01..HH04, abilities AB**, upgrades RB01..RB11, buffs BHB*.

Test 3 (2026-12-22, the user: an empty place in the build menu wants a lore building; grander, nobler attack and
spell art): the Sanctum of Artifice takes the Blacksmith's place - the sorcerers of Zin-Azshari bind the power of the
Well into stone and crystal there, the Highborne's siege the Human Workshop's (Crystal Bombard for the Mortar Team,
Arcane Construct for the Siege Engine; the units of the Nightborne map); the missiles and spell art come from the
Nightborne map too (hb_assets.MAP_FX).
The game treats ids that differ only in letter case as one object (their names, tips, requirements mix): the
heroes were HB01..HB04 at first and the Servant took Jarod's Free Hero Slot requirement (Highborne test 1).
hb_debug.case_clashes() stops a build with such a pair.
The stock researches Defend, Control Magic, Magic Sentry, Backpack, Lumber Harvesting and Masonry are used as they
are; their Keep / Castle / Arcane Vault requirements are met by the Highborne halls and Emporium (udep on hkee,
hcas, hvlt).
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
import hb_assets as HA

Y = VD.Y
BTN = VD.BTN
tips, learn = VD.tips, VD.learn


def _coerce(meta, fields):
    """values as the field types want them (an int field given 5.0 would not pack)"""
    out = {}
    for k, v in fields.items():
        t = VD._type(meta[k]['type']) if k in meta else 3
        conv = int if t == 0 else float if t in (1, 2) else (lambda x: x)
        out[k] = [conv(x) for x in v] if isinstance(v, list) else conv(v)
    return out


def ability(recs, nid, base, fields):
    VD.ability(recs, nid, base, _coerce(VD._meta('AbilityMetaData'), fields))


def upgrade(recs, nid, base, fields):
    VD.upgrade(recs, nid, base, _coerce(VD._meta('UpgradeMetaData'), fields))


M = HA.model_path
I = HA.icon_path
FX = HA.fx_path
CD = Y % 'Cooldown:'

# --------------------------------------------------------------------------- ids
SERVANT, GUARD, ARCHER, BREAKER, ARCANIST, SORC, RIDER, WARDEN, CHAMPION, FAERIE, WYRM, PHOENIX, EGG = (
    'hB01', 'hB02', 'hB03', 'hB04', 'hB05', 'hB06', 'hB07', 'hB08', 'hB09', 'hB10', 'hB11', 'hB12', 'hB13')
CONSTRUCT, BOMBARD, ARTIFICE = 'hB14', 'hB15', 'hB34'
HALL1, HALL2, HALL3, FONT, BARRACKS, FORGE, ALTAR, CONCLAVE, CHAMPIONS, GARDEN, TOWER, SHOP, ATOWER, MTOWER = (
    'hB20', 'hB21', 'hB22', 'hB23', 'hB24', 'hB25', 'hB26', 'hB27', 'hB28', 'hB29', 'hB30', 'hB31', 'hB32',
    'hB33')
JAROD, VASHJ, DATHREMAR, ILLIDAN = 'HH01', 'HH02', 'HH03', 'HH04'
HEROES = [JAROD, VASHJ, DATHREMAR, ILLIDAN]
HALLS = [HALL1, HALL2, HALL3]
MELEE, RANGED, PLATE, SILK, ARC_TRAIN, SORC_TRAIN, BOWS, VIGOR, BREATH, CRYSTALS, EXPULSION = (
    'RB01', 'RB02', 'RB03', 'RB04', 'RB05', 'RB06', 'RB07', 'RB08', 'RB09', 'RB10', 'RB11')
# the Arcanist's heal with its own art, the Construct's cleave; the buffs that carry the new art
HEAL, CLEAVE = 'ABhe', 'ABce'
HOLD_BUFF, INFUSION_BUFF = 'BHB2', 'BHB3'
# hidden abilities hb_code.j adds: Hold the Line's attack speed, Handmaiden's Grace's move speed
HASTE, GRACE_SPEED = 'ABas', 'ABvm'
TIERS = ['', HALL2, HALL3]


# --------------------------------------------------------------------------- abilities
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

    # ---- Jarod Shadowsong
    hero('ABj1', 'AHtb', 'Shadowsong Charge', 'Q', 0, I('sk_charge'),
         ['Jarod charges to an enemy: he steps to its side, deals %d damage and stuns it for %s seconds.|n|n%s 10 '
          'seconds.' % (d, s, CD) for d, s in ((75, '1'), (150, '1.5'), (225, '2'))],
         'Jarod charges to an enemy, damages and stuns it.',
         {'Htb1': [75.0, 150.0, 225.0], 'adur': [1.0, 1.5, 2.0], 'ahdu': [1.0, 1.5, 2.0], 'acdn': 10.0,
          'amcs': 75, 'aran': 700.0, 'amat': '', 'amsp': 3000})
    hero('ABj2', 'ACac', 'Rally of the Guard', 'W', 1, I('sk_rally'),
         ['Jarod rallies the guard: friendly units within 900 deal %d%% more attack damage.' % p for p in (8, 16, 24)],
         'An aura that raises the attack damage of nearby friendly units.',
         {'Cac1': [0.08, 0.16, 0.24], 'aare': 900.0, 'atat': FX('concordance')})
    hero('ABj3', 'Assk', 'Shadowsong Resolve', 'E', 2, I('sk_resolve'),
         ['Each attack against Jarod deals %d less damage (at least 3).' % d for d in (4, 7, 10)],
         'Attacks against Jarod deal less damage.',
         {'Ssk1': 100.0, 'Ssk2': 3.0, 'Ssk3': [4.0, 7.0, 10.0], 'areq': ''})
    hero('ABj4', 'Aroa', 'Hold the Line', 'R', 3, I('sk_hold'),
         ['Jarod orders the line to hold: friendly units within 800 gain 5 armor and attack 30%% faster for 15 '
          'seconds.|n|n%s 120 seconds.' % CD],
         'Nearby friendly units gain armor and attack speed.',
         {'Roa1': 0.0, 'Roa2': 5.0, 'Roa3': 0.0, 'Roa4': 0.0, 'adur': 15.0, 'ahdu': 15.0, 'aare': 800.0,
          'acdn': 120.0, 'amcs': 125, 'acat': FX('discharge'), 'abuf': HOLD_BUFF})
    ability(recs, HASTE, 'AIsx', {'anam': 'Hold the Line (attack speed)', 'Isx1': 0.3})
    # ---- Lady Vashj
    hero('ABv1', 'AHfa', 'Enchanted Arrows', 'Q', 0, I('sk_arrows'),
         ['Arcane arrows: each deals %d more damage and costs 8 mana. Can be set to cast on every attack.' % d
          for d in (10, 20, 30)],
         'Arrows that deal more damage for mana.',
         {'Hfa1': [10.0, 20.0, 30.0], 'amat': FX('distort_bolt')})
    hero('ABv2', 'ANms', 'Mana Shield', 'W', 1, I('sk_shield'),
         ['A shield of mana: damage taken is drawn from her mana, each point of mana absorbing %s damage.' % d
          for d in ('1', '1.5', '2')],
         'Damage taken is drawn from mana while the shield is up.', {})
    hero('ABv3', 'AEev', "Handmaiden's Grace", 'E', 2, I('sk_grace'),
         ['%d%% of attacks against Vashj miss, and she moves %d faster.' % (p, m) for p, m in ((8, 20), (14, 30),
                                                                                              (20, 40))],
         'Vashj dodges attacks and moves faster.',
         {'Eev1': [0.08, 0.14, 0.20]})
    ability(recs, GRACE_SPEED, 'AIms', {'anam': "Handmaiden's Grace (speed)", 'alev': 3, 'Imvb': [20, 30, 40]})
    hero('ABv4', 'ANcs', 'Arrow Storm', 'R', 3, I('sk_storm'),
         ['A storm of arrows falls on an area for 4 seconds: 25 damage every half second to each enemy in it, at most '
          '250 to one unit.|n|n%s 90 seconds.' % CD],
         'A storm of arrows on an area.',
         {'Ncs1': 25.0, 'Ncs2': 0.5, 'Ncs3': 24, 'Ncs4': 250.0, 'Ncs5': 0.5, 'Ncs6': 4.01, 'aare': 350.0,
          'aran': 800.0, 'acdn': 90.0, 'amcs': 150, 'amsp': 1200,
          'amat': FX('star_bolt')})
    # ---- Dath'Remar Sunstrider
    hero('ABd1', 'AUfn', 'Arcane Missiles', 'Q', 0, I('sk_missiles'),
         ['Arcane missiles burst on an enemy: %d damage to it, %d to enemies within 200, all slowed for %d seconds (%d '
          'on heroes).|n|n%s 8 seconds.' % (t, a, s, h, CD) for t, a, s, h in ((100, 50, 4, 2), (100, 100, 6, 3),
                                                                              (100, 150, 8, 4))],
         'Arcane missiles that damage and slow.',
         {'atat': FX('starfire')})
    hero('ABd2', 'AHab', 'Brilliance of the Well', 'W', 1, I('sk_brilliance'),
         ['Nearby friendly units regain %s more mana a second.' % m for m in ('0.75', '1.5', '2.25')],
         'An aura that quickens the mana of nearby friendly units.', {'atat': FX('mana_aura')})
    hero('ABd3', 'AHtc', 'Arcane Explosion', 'E', 2, I('sk_explosion'),
         ['The magister releases the arcane: %d damage to enemies within %d, slowed for 5 seconds (3 on heroes).'
          '|n|n%s 6 seconds.' % (d, r, CD) for d, r in ((60, 250), (100, 300), (140, 350))],
         'Damages and slows nearby enemies.',
         {'acat': FX('nova')})
    hero('ABd4', 'AHpx', 'Arcane Phoenix', 'R', 3, I('phoenix'),
         ['Calls the Arcane Phoenix, the bird of the Sunstriders. It burns its foes and slowly burns itself; when it '
          'dies it becomes an egg and is born again.|n|n%s 150 seconds.' % CD],
         'Calls an Arcane Phoenix.',
         {'Hwe1': PHOENIX, 'Hwe2': 1, 'acdn': 150.0, 'amcs': 175})
    ability(recs, 'ABpx', 'Aphx', {'anam': 'Arcane Phoenix', 'Eme1': PHOENIX, 'Emeu': EGG})
    # ---- Illidan Stormrage
    hero('ABi1', 'AHdr', 'Mana Siphon', 'Q', 0, I('sk_siphon'),
         ['Drains %d mana a second from an enemy (or gives it to a friend) for 6 seconds.|n|n%s 6 seconds.' % (m, CD)
          for m in (15, 30, 45)],
         'Drains the mana of an enemy.', {})
    hero('ABi2', 'AOsh', 'Arcane Torrent', 'W', 1, I('sk_torrent'),
         ['A torrent of arcane power: %d damage to every enemy in an 800 line.|n|n%s 8 seconds.' % (d, CD)
          for d in (75, 130, 200)],
         'A line of arcane power.',
         {'amat': FX('royal_wave')})
    hero('ABi3', 'AEbl', 'Ley Blink', 'E', 2, I('sk_blink'),
         ['Steps along the ley lines to a point up to %d away.|n|n%s %d seconds.' % (r, CD, c)
          for r, c in ((800, 12), (900, 10), (1000, 8))],
         'A short teleport.',
         {'Ebl1': [800.0, 900.0, 1000.0], 'Ebl2': 200.0, 'acdn': [12.0, 10.0, 8.0], 'amcs': 50,
          'acat': FX('blink_out'), 'atat': FX('blink_in')})
    hero('ABi4', 'AHav', 'Gift of Sargeras', 'R', 3, I('sk_gift'),
         ['Illidan takes the power the demon lord offers: for 30 seconds he has 500 more hit points, 20 more damage, '
          '5 more armor and is immune to spells.|n|n%s 120 seconds.' % CD],
         'Illidan takes the power of Sargeras.',
         {'Hav1': 5.0, 'Hav2': 500.0, 'Hav3': 20.0, 'Hav4': 0.0, 'adur': 30.0, 'ahdu': 30.0, 'acdn': 120.0,
          'amcs': 150, 'aani': 'morph', 'acat': FX('nullbomb')})

    # ---- unit abilities (casters' spells come with their training, like the Human casters')
    ability(recs, 'ABai', 'Ainf', {'anam': 'Arcane Infusion', 'areq': ARC_TRAIN, 'arqa': '2', 'aart': I('sk_infusion'),
                                   'abuf': INFUSION_BUFF,
                                   'atp1': 'Arcane Infusion [%s]' % (Y % 'F'), 'ahky': 'F',
                                   'aub1': ('Fills a friendly unit with the power of the Well: 10% more damage and '
                                            '5 more armor for 60 seconds.')})
    ability(recs, 'ABad', 'Adis', {'areq': ARC_TRAIN, 'arqa': '1'})
    ability(recs, 'ABiv', 'Aivs', {'areq': SORC_TRAIN, 'arqa': '1'})
    ability(recs, 'ABpm', 'Aply', {'areq': SORC_TRAIN, 'arqa': '2'})
    ability(recs, 'ABwb', 'AEbl', {
        'anam': 'Shadow Step', 'aher': 0, 'alev': 1, 'arlv': 0, 'Ebl1': 600.0, 'Ebl2': 100.0, 'acdn': 12.0,
        'amcs': 40, 'abpx': 0, 'abpy': 2, 'ahky': 'B', 'aart': I('sk_wblink'), 'acat': FX('blink_out'),
        'atat': FX('blink_in'),
        'atp1': 'Shadow Step [%s]' % (Y % 'B'),
        'aub1': 'Steps to a point up to 600 away.|n|n%s 12 seconds.' % CD})
    ability(recs, 'ABwf', 'AEfk', {
        'anam': 'Moonglaive Flurry', 'aher': 0, 'alev': 1, 'arlv': 0, 'Efk1': 40.0, 'Efk2': 200.0, 'aare': 300.0,
        'acdn': 12.0, 'amcs': 60, 'abpx': 1, 'abpy': 2, 'ahky': 'F', 'aart': I('sk_knives'), 'amat': FX('glaive'),
        'acat': FX('claws'),
        'atp1': 'Moonglaive Flurry [%s]' % (Y % 'F'),
        'aub1': 'Throws blades all around: 40 damage to each enemy within 300.|n|n%s 12 seconds.' % CD})
    ability(recs, 'ABcv', 'ACav', {
        'anam': "Queen's Devotion", 'Had1': 2.0, 'abpx': 0, 'abpy': 2, 'aart': I('sk_devotion'),
        'atp1': "Queen's Devotion", 'aub1': 'Friendly units within 900 have 2 more armor.'})
    ability(recs, 'ABcb', 'Acor', {'anam': 'Arcane Breath', 'areq': BREATH, 'aart': I('sk_breath'),
                                   'atp1': 'Arcane Breath',
                                   'aub1': 'Breathes raw arcane on buildings, dealing damage over time.'})
    ability(recs, 'ABmw', 'Amb2', {
        'anam': 'Waters of Eternity', 'Mbt1': 1.0, 'Mbt2': 0.0, 'Mbt3': 10.0, 'Mbt5': 0, 'aran': 600.0, 'aare': 600.0,
        'abpx': 0, 'abpy': 2, 'ahky': 'E', 'aart': I('sk_font'), 'atp1': 'Waters of Eternity [%s]' % (Y % 'E'),
        'aub1': ('Gives its mana to friendly units within 600 that are missing mana. Can be set to cast by '
                 'itself.')})
    ability(recs, HEAL, 'Ahea', {
        'anam': 'Restoring Rays', 'aart': I('sk_heal'), 'auar': I('sk_heal'), 'atat': FX('rays'), 'ahky': 'E',
        'atp1': 'Restoring Rays [%s]' % (Y % 'E'), 'aut1': 'Restoring Rays [%s]' % (Y % 'E'),
        'aub1': 'Rays of the Well heal a friendly living unit for 25 hit points.|n|nRight-click to cast it by itself.',
        'auu1': 'Rays of the Well heal a friendly living unit for 25 hit points.|n|nRight-click to stop casting it '
                'by itself.'})
    ability(recs, CLEAVE, 'ACce', {
        'anam': 'Arcane Expulsion', 'nca1': 0.4, 'aare': 200.0, 'areq': EXPULSION, 'arqa': '1',
        'aart': I('rs_expulsion'),
        'abpx': 0, 'abpy': 2, 'atp1': 'Arcane Expulsion',
        'aub1': 'Each blow of the Construct expels raw arcane: 40% of its damage strikes the enemies within 200 of '
                'its target.'})


# --------------------------------------------------------------------------- units
def _unit(recs, nid, base, name, model, icon, x, y, key, tip, fields):
    meta = VD._meta('UnitMetaData')
    text = fields.pop('_text', '')
    f = _coerce(meta, fields)
    f['_text'] = text
    VD._unit(recs, nid, base, name, model, icon, x, y, key, tip, f)


# the night elf bases heal only at night; the Highborne heal like the Human units
DAY = {'uhrt': 'always', 'uhpr': 0.25}


def _units(recs):
    inv = 'Aihn'
    pack = 'Rhpm'
    # ---- workers and units (each in the place of the Human unit it is made from)
    _unit(recs, SERVANT, 'hpea', 'Servant', M('servant'), I('servant'), 0, 0, 'S', 'Train @Servant', {
        'uabi': 'Ahar,Ahrp', 'usnd': 'BloodElfWorker', 'ureq': '',
        'ubui': ','.join([HALL1, BARRACKS, FORGE, ARTIFICE, FONT, ALTAR, CONCLAVE, CHAMPIONS, TOWER, GARDEN, SHOP]),
        '_text': 'A servant of the court. Gathers gold and lumber, raises and mends the Highborne buildings.'})
    _unit(recs, GUARD, 'hfoo', 'Palace Guard', M('guard'), I('guard'), 0, 0, 'G', 'Train Palace @Guard', {
        'uabi': 'Adef,' + inv, 'usnd': 'Huntress', 'usca': 1.0, 'upgr': ','.join([MELEE, PLATE, 'Rhde', pack]),
        '_text': 'A guard of Zin-Azshari. Melee; can learn Defend.'})
    _unit(recs, ARCHER, 'earc', 'Highborne Archer', M('archer'), I('archer'), 1, 0, 'A', 'Train Highborne @Archer', {
        'uabi': inv, 'usca': 0.85, 'ureq': FORGE, 'upgr': ','.join([RANGED, SILK, BOWS, pack]), **DAY,
        'uhpm': 400, 'ugol': 150, 'ulum': 20, 'ufoo': 2, 'ua1b': 17, 'ua1d': 2, 'ua1s': 3, 'ua1r': 500,
        'uacq': 600.0, 'ua1m': FX('arrow'),
        '_text': 'A ranged fighter. Shoots land and air units.'})
    _unit(recs, BREAKER, 'hspt', 'Spellbreaker', M('spellbreaker'), I('spellbreaker'), 2, 0, 'B',
          'Train Spell@breaker', {
              'uabi': 'Asps,Acmg,Amim,Afbk,' + inv, 'usca': 0.9, 'ureq': HALL2,
              'upgr': ','.join([MELEE, PLATE, 'Rhss', pack]), 'ua1m': FX('spellblade'),
              '_text': 'A warrior who feeds on magic. Immune to spells; steals spells and, once trained, takes '
                       'control of summoned units.'})
    _unit(recs, ARCANIST, 'hmpr', 'Arcanist', M('arcanist'), I('arcanist'), 1, 0, 'A', 'Train @Arcanist', {
        'uabi': HEAL + ',ABai,ABad,' + inv, 'usnd': 'Sorceress', 'usca': 1.0, 'ureq': '',
        'upgr': ','.join([ARC_TRAIN, pack]), 'ua1m': FX('counsel_bolt'),
        '_text': 'A caster that heals; once trained it dispels magic (Adept) and infuses friends with arcane '
                 'power (Master).'})
    _unit(recs, SORC, 'hsor', 'Sorceress', M('sorceress'), I('sorceress'), 0, 0, 'S', 'Train @Sorceress', {
        'uabi': 'Aslo,ABiv,ABpm,' + inv, 'usca': 1.0, 'ureq': '', 'upgr': ','.join([SORC_TRAIN, pack]),
        'ua1m': FX('astro_bolt'),
        '_text': 'A caster that slows; once trained it makes friends invisible (Adept) and polymorphs enemies '
                 '(Master).'})
    _unit(recs, RIDER, 'hkni', 'Nightsaber Rider', M('rider'), I('rider'), 0, 0, 'R', 'Train Nightsaber @Rider', {
        'uabi': inv, 'usnd': 'Shandris', 'usca': 1.0, 'ureq': '', 'upgr': ','.join([MELEE, PLATE, VIGOR, pack]),
        'uhpm': 700, 'udef': 3, 'ua1b': 19, 'ua1d': 2, 'ua1s': 5, 'umvs': 360, 'ugol': 200, 'ulum': 50, 'ufoo': 3,
        'ubld': 35,
        '_text': 'A fast rider on a nightsaber. Melee.'})
    _unit(recs, WARDEN, 'hfoo', 'Highborne Warden', M('warden'), I('warden'), 1, 0, 'W', 'Train Highborne @Warden', {
        'uabi': 'ABwb,ABwf,' + inv, 'usnd': 'Maiev', 'usca': 0.9, 'ureq': '', 'upgr': ','.join([MELEE, SILK, pack]),
        'uhpm': 650, 'udef': 3, 'udty': 'medium', 'ua1b': 18, 'ua1d': 2, 'ua1s': 4, 'ua1c': 1.2, 'umvs': 320,
        'umpm': 200, 'umpi': 100, 'umpr': 0.75, 'ugol': 190, 'ulum': 40, 'ufoo': 3, 'ubld': 35,
        '_text': 'A warden of the queen. Melee; steps through shadows and throws a flurry of moonglaives.'})
    _unit(recs, CHAMPION, 'hkni', "Queen's Champion", M('champion'), I('champion'), 2, 0, 'C',
          "Train Queen's @Champion", {
              'uabi': 'ABcv,' + inv, 'usnd': 'HeroMoonPriestess', 'usca': 1.1, 'ureq': HALL3,
              'upgr': ','.join([MELEE, PLATE, VIGOR, pack]), 'uhpm': 1200, 'udef': 5, 'ua1b': 30, 'ua1d': 2,
              'ua1s': 5, 'ua1c': 1.5, 'umvs': 320, 'ugol': 300, 'ulum': 80, 'ufoo': 5, 'ubld': 50,
              '_text': "The queen's own champion. Heavy melee; friendly units near her have more armor."})
    _unit(recs, FAERIE, 'efdr', 'Faerie Dragon', M('faerie'), BTN % 'BTNFaerieDragon', 0, 0, 'F',
          'Train @Faerie Dragon', {
              'uabi': 'Amim,Amfl,Apsh,' + inv, 'usca': 0.75, 'ureq': '', 'upgr': ','.join([RANGED, SILK, pack]), **DAY,
              '_text': 'A small dragon of the arcane. Immune to spells, shifts out of harm and flares the mana of '
                       'enemy casters.'})
    _unit(recs, WYRM, 'echm', 'Arcane Wyrm', M('wyrm'), BTN % 'BTNGreenDragon', 1, 0, 'W', 'Train Arcane @Wyrm', {
        'uabi': 'ABcb,Alit,' + inv, 'usca': 1.4, 'ureq': HALL3, 'upgr': ','.join([RANGED, SILK, VIGOR, BREATH, pack]),
        **DAY, 'ua1m': FX('verdict'), 'ua2m': FX('verdict'),
        '_text': 'A great dragon of the arcane. Attacks land units; once trained it breathes on buildings.'})
    _unit(recs, PHOENIX, 'hphx', 'Arcane Phoenix', M('phoenix'), I('phoenix'), 0, 0, None, '', {
        'uabi': 'ABpx,ACmi,ACrk,Apxf', 'usca': 1.0,
        '_text': 'The bird of the Sunstriders. Burns its foes; reborn from its egg.'})
    _unit(recs, EGG, 'hpxe', 'Arcane Phoenix Egg', M('egg'), I('egg'), 0, 0, None, '', {
        'uabi': 'ABpx,ACrk,ACmi', 'usca': 1.0, '_text': 'An Arcane Phoenix will hatch from it.'})

    # ---- the siege of the Sanctum of Artifice (the Human Workshop's: Mortar Team, Siege Engine). Mechanical, so
    # the Servants repair them; one weapon each (see uaen in memory wc3-two-weapon-units)
    _unit(recs, BOMBARD, 'ebal', 'Crystal Bombard', M('bombard'), I('bombard'), 0, 0, 'B', 'Build Crystal @Bombard', {
        'usca': 0.8, 'ussc': 2.4, 'uabi': '', 'ureq': '', 'upgr': ','.join([RANGED, CRYSTALS]), 'uhpm': 380, 'udef': 2,
        'ugol': 200, 'ulum': 70, 'ufoo': 3, 'ubld': 40, 'umvs': 240, 'uaen': 1,
        'ua1g': 'ground,structure,debris,tree,wall,item,ward', 'ua1t': 'siege', 'ua1w': 'artillery', 'ua1b': 51,
        'ua1d': 1, 'ua1s': 13, 'ua1c': 3.5, 'ua1r': 1150, 'uamn': 250, 'uacq': 1150.0, 'ua1f': 25, 'ua1h': 150,
        'ua1q': 250, 'uhd1': 0.4, 'uqd1': 0.1, 'ua1p': 'ground,structure,debris,tree,wall', 'ua1m': FX('crystal_shot'),
        'ua1z': 900, 'uma1': 0.25,
        '_text': 'A wagon of Well-charged crystals that bombards from afar. Long range, damages an area, best against '
                 'buildings. Cannot hit air units.'})
    _unit(recs, CONSTRUCT, 'hmtt', 'Arcane Construct', M('construct'), I('construct'), 1, 0, 'C',
          'Build Arcane @Construct', {
              'usca': 1.0, 'ussc': 2.0, 'uabi': CLEAVE, 'ureq': HALL3,
              # a being of magic: resonant voice, no steam engine when it moves; hits on it ring like hits on spirits
              'usnd': 'ObsidianStatue', 'umsl': '', 'uarm': 'Ethereal',
              'upgr': ','.join([MELEE, PLATE, EXPULSION]), 'uhpm': 850, 'udef': 3, 'ugol': 220, 'ulum': 80, 'ufoo': 4,
              'ubld': 50, 'umvs': 230, 'uaen': 1, 'ua1g': 'ground,structure,debris,item,ward', 'ua1t': 'siege',
              'ua1w': 'normal', 'ua1b': 40, 'ua1d': 1, 'ua1s': 10, 'ua1c': 2.2, 'ua1r': 128, 'uacq': 500.0,
              '_text': 'A towering being of gathered magic, streams of the Well bound to a human shape on four legs. '
                       'Slow and hard to break; its blows crush buildings. Cannot hit air units.'})

    # ---- buildings: the Human build menu (Town Hall 0,0 / Barracks 1,0 / Lumber Mill 2,0 / Farm 0,1 / Altar 1,1 /
    # Arcane Sanctum 2,1 / Workshop 3,1 / Scout Tower 0,2 / Gryphon Aviary 1,2 / Arcane Vault 2,2)
    # their models (hb_halls.py) have one look per unit type: no animation names for a tier; they take 2.8 seconds to fall
    B = lambda nid, base, name, mk, icon, x, y, key, tip, f: _unit(recs, nid, base, name, M(mk), icon, x, y, key, tip,
                                                                   f if mk == 'artifice' else dict({'udtm': 2.8}, **f))
    hall = {'utra': SERVANT, 'ures': pack, 'uabi': 'Abdl,Argl', 'usca': 0.9}
    B(HALL1, 'htow', 'Highborne Sanctum', 'hall1', I('hall1'), 0, 0, 'H', 'Build @Highborne Sanctum', dict(hall, **{
        'uupt': HALL2, 'udep': HALL2 + ',' + HALL3, 'ureq': '',
        '_text': 'The heart of a Highborne base. Trains Servants and takes in gold and lumber.'}))
    B(HALL2, 'hkee', 'Spire of Eternity', 'hall2', I('hall2'), 0, 2, 'U', '@Upgrade to Spire of Eternity', dict(hall, **{
        'uani': '', 'uupt': HALL3, 'udep': HALL3, 'ureq': '', '_text': 'The second tier of the Highborne.'}))
    B(HALL3, 'hcas', 'Palace of Zin-Azshari', 'hall3', I('hall3'), 0, 2, 'U', '@Upgrade to Palace of Zin-Azshari',
      dict(hall, **{'uani': '', 'uupt': '', 'ureq': ALTAR, '_text': 'The third tier of the Highborne, the palace of the queen.'}))
    B(BARRACKS, 'hbar', 'Guard Barracks', 'barracks', I('barracks'), 1, 0, 'B', 'Build Guard @Barracks', {
        'utra': ','.join([GUARD, ARCHER, BREAKER]), 'ures': 'Rhde,%s,Rhss' % BOWS, 'usca': 0.78, 'ureq': '',
        '_text': 'Trains Palace Guards, Highborne Archers and Spellbreakers.'})
    B(FORGE, 'hlum', 'Arcane Forge', 'forge', I('forge'), 2, 0, 'F', 'Build Arcane @Forge', {
        'ures': ','.join(['Rhlh', 'Rhac', MELEE, RANGED, PLATE, SILK]), 'usca': 0.9, 'ureq': '',
        '_text': 'Takes in lumber and forges the weapons and armor of the Highborne.'})
    # the Blacksmith's place (3,0), with a model of its own (hb_artifice.py: all ten buildings of the Nightborne map
    # have their roles already, and the Arcane Forge in gold was too easily taken for the Arcane Forge)
    B(ARTIFICE, 'hbla', 'Sanctum of Artifice', 'artifice', I('artifice'), 3, 0, 'S', 'Build @Sanctum of Artifice', {
        'utra': BOMBARD + ',' + CONSTRUCT, 'ures': CRYSTALS + ',' + EXPULSION, 'ureq': HALL2 + ',' + FORGE,
        'ugol': 160, 'ulum': 120, 'ubld': 60, 'uhpm': 1200, 'udef': 5, 'usca': 1.0,
        'upat': 'PathTextures\\10x10SimpleSolid.tga', 'ushb': 'ShadowHumanLumberMill',
        '_text': 'Here the sorcerers of Zin-Azshari bind the power of the Well into stone and crystal. Builds Crystal '
                 'Bombards and Arcane Constructs.'})
    B(FONT, 'hhou', 'Font of Eternity', 'font', I('font'), 0, 1, 'E', 'Build Font of @Eternity', {
        'uabi': 'Abds,ABmw', 'ufma': 10, 'ugol': 180, 'ulum': 40, 'ubld': 50, 'uhpm': 600, 'umpm': 250, 'umpi': 100,
        'umpr': 1.0, 'usca': 0.95, 'ureq': '',
        '_text': 'A font fed by the Well of Eternity. Gives 10 food and pours its mana into friendly units nearby.'})
    B(ALTAR, 'halt', 'Altar of the Queen', 'altar', I('altar'), 1, 1, 'A', 'Build @Altar of the Queen', {
        'utra': ','.join(HEROES), 'usca': 0.86, 'ureq': '', '_text': 'Summons and revives the heroes of the Highborne.'})
    B(CONCLAVE, 'hars', 'Arcane Conclave', 'conclave', I('conclave'), 2, 1, 'R', 'Build A@rcane Conclave', {
        'utra': SORC + ',' + ARCANIST, 'ures': ','.join([SORC_TRAIN, ARC_TRAIN, 'Rhse']), 'usca': 0.9, 'ureq': HALL2,
        '_text': 'Trains the Sorceresses and Arcanists of the Highborne.'})
    B(CHAMPIONS, 'harm', 'Hall of Champions', 'champions', I('champions'), 3, 1, 'C', 'Build Hall of @Champions', {
        'utra': ','.join([RIDER, WARDEN, CHAMPION]), 'ures': VIGOR, 'usca': 0.88, 'ureq': HALL2 + ',' + FORGE,
        '_text': "Trains Nightsaber Riders, Highborne Wardens and the Queen's Champions."})
    B(GARDEN, 'hgra', 'Jeweled Garden', 'garden', I('garden'), 1, 2, 'G', 'Build Jeweled @Garden', {
        'utra': FAERIE + ',' + WYRM, 'ures': BREATH, 'usca': 0.88, 'ureq': HALL2 + ',' + FORGE,
        '_text': 'Calls Faerie Dragons and Arcane Wyrms.'})
    B(TOWER, 'hwtw', 'Sentinel Tower', 'tower', I('tower'), 0, 2, 'T', 'Build Sentinel @Tower', {
        'uupt': MTOWER + ',' + ATOWER, 'usca': 1.0, 'ureq': '',
        '_text': 'A watch tower. Can become a Moonfire Tower or an Arcane Tower.'})
    B(MTOWER, 'hgtw', 'Moonfire Tower', 'tower2', I('tower2'), 0, 2, 'M', 'Upgrade to @Moonfire Tower', {
        'uani': '', 'ulpz': 237.0, 'usca': 1.0, 'ureq': FORGE, 'ua1m': M('towermis'), '_text': 'A tower that shoots land and air units.'})
    B(ATOWER, 'hatw', 'Arcane Tower', 'tower3', I('tower3'), 2, 2, 'A', 'Upgrade to @Arcane Tower', {
        'uani': '', 'ulpz': 196.0, 'usca': 1.0, 'ureq': '', 'ua1m': M('towermis'),
        '_text': 'A tower that burns the mana of the units it hits and reveals the unseen.'})
    B(SHOP, 'hvlt', 'Highborne Emporium', 'shop', I('shop'), 2, 2, 'M', 'Build Highborne E@mporium', {
        'usca': 0.9, 'ureq': '', '_text': 'Sells items.'})

    # ---- heroes
    hero_base = {'ureq': '', 'urq1': HALL2, 'urq2': HALL3, 'urqc': 3, 'upru': 1}

    def H(nid, base, cls, proper, mk, icon, x, key, tip, prim, st, ag, it, abil, f):
        g = dict(hero_base)
        g.update({'upro': proper, 'upra': prim, 'ustr': st[0], 'ustp': st[1], 'uagi': ag[0], 'uagp': ag[1],
                  'uint': it[0], 'uinp': it[1], 'uhab': abil, 'uabi': 'AInv'})
        g.update(f)
        _unit(recs, nid, base, cls, M(mk), icon, x, 0, key, tip, g)
    H(JAROD, 'Hpal', 'Captain of the Guard', 'Jarod Shadowsong', 'jarod', I('jarod'), 0, 'J',
      'Summon @Jarod Shadowsong', 'STR', (24, 2.7), (13, 1.5), (16, 1.8), 'ABj1,ABj2,ABj3,ABj4', {
          'usnd': 'Furion', 'usca': 1.0,
          '_text': 'Melee hero, captain of the guard of Zin-Azshari. Charges the enemy, rallies the guard and holds '
                   'the line. |n|nCan learn Shadowsong Charge, Rally of the Guard, Shadowsong Resolve and Hold the '
                   'Line.'})
    H(VASHJ, 'Emoo', "Handmaiden of the Queen", 'Lady Vashj', 'vashj', I('vashj'), 1, 'V', 'Summon Lady @Vashj',
      'AGI', (17, 1.9), (20, 1.6), (16, 2.4), 'ABv1,ABv2,ABv3,ABv4', {
          'usnd': 'SeaWitch', 'usca': 1.05, **DAY, 'ua1m': FX('arrow'),
          '_text': "Ranged hero, Queen Azshara's handmaiden. Enchanted arrows, a shield of mana and a storm of "
                   "arrows. |n|nCan learn Enchanted Arrows, Mana Shield, Handmaiden's Grace and Arrow Storm."})
    H(DATHREMAR, 'Hblm', 'Highborne Magister', "Dath'Remar Sunstrider", 'mage', I('mage'), 2, 'D',
      "Summon @Dath'Remar Sunstrider", 'INT', (16, 2.0), (14, 1.2), (21, 3.0), 'ABd1,ABd2,ABd3,ABd4', {
          'usnd': 'Kael', 'usca': 1.05, 'ua1m': FX('magister_bolt'),
          '_text': "Ranged caster, the magister who would found Quel'Thalas. Arcane missiles and explosions, and "
                   "the Arcane Phoenix of the Sunstriders. |n|nCan learn Arcane Missiles, Brilliance of the Well, "
                   "Arcane Explosion and Arcane Phoenix."})
    H(ILLIDAN, 'Hblm', 'Highborne Sorcerer', 'Illidan Stormrage', 'illidan', I('illidan'), 3, 'I',
      'Summon @Illidan Stormrage', 'INT', (18, 2.0), (16, 1.6), (21, 2.9), 'ABi1,ABi2,ABi3,ABi4', {
          'usnd': 'Illidan', 'usca': 1.05, 'ua1m': FX('sentinel_bolt'),
          '_text': 'Ranged caster, the young sorcerer of the Highborne. Siphons mana, walks the ley lines and takes '
                   'the gift of Sargeras. |n|nCan learn Mana Siphon, Arcane Torrent, Ley Blink and Gift of '
                   'Sargeras.'})


# --------------------------------------------------------------------------- upgrades
def _upgrades(recs):
    for nid, base, name, text, icons in (
            (MELEE, 'Rhme', 'Moonsteel Blades', 'melee attack damage of the Highborne', 'melee'),
            (RANGED, 'Rhra', 'Arcane Fletching', 'ranged attack damage of the Highborne', 'ranged'),
            (PLATE, 'Rhar', 'Moonguard Plate', 'armor of the Palace Guards, Spellbreakers, Riders and Champions',
             'armor'),
            (SILK, 'Rhla', 'Silkweave Armor', 'armor of the Archers, Wardens and dragons of the Highborne', 'silk')):
        names = [name, 'Improved ' + name, 'Advanced ' + name]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s' % n for n in names], 'gub1': ['Increases the %s.' % text] * 3,
            'greq': TIERS, 'gar1': [I('%s%d' % (icons, i)) for i in (1, 2, 3)],
            'gbpx': {MELEE: 0, RANGED: 1, PLATE: 2, SILK: 3}[nid], 'gbpy': 1})
    for nid, base, unit, key, x, icons, texts in (
            (SORC_TRAIN, 'Rhst', 'Sorceress', 'S', 0, ('rs_sor1', 'rs_sor2'),
             ('Sorceresses learn Invisibility, and gain mana and hit points.',
              'Sorceresses learn Polymorph, and gain more mana and hit points.')),
            (ARC_TRAIN, 'Rhpt', 'Arcanist', 'A', 1, ('rs_arc1', 'rs_arc2'),
             ('Arcanists learn Dispel Magic, and gain mana and hit points.',
              'Arcanists learn Arcane Infusion, and gain more mana and hit points.'))):
        names = ['%s Adept Training' % unit, '%s Master Training' % unit]
        upgrade(recs, nid, base, {
            'gnam': names, 'gtp1': ['Research %s [%s]' % (n, Y % key) for n in names], 'ghk1': [key, key],
            'gub1': list(texts), 'gar1': [I(i) for i in icons], 'gbpx': x, 'gbpy': 2, 'greq': ['', HALL3]})
    one = lambda nid, base, name, key, x, y, icon, text, req, f=None: upgrade(
        recs, nid, base, dict({'gnam': name, 'gtp1': 'Research %s [%s]' % (name, Y % key), 'ghk1': key, 'gub1': text,
                               'gar1': icon, 'gbpx': x, 'gbpy': y, 'greq': req, 'glvl': 1}, **(f or {})))
    one(BOWS, 'Rhri', 'Highborne Longbows', 'L', 1, 2, BTN % 'BTNImprovedBows',
        'Highborne Archers shoot 150 farther.', HALL2, {'gba1': 150.0})
    one(VIGOR, 'Rhan', 'Highborne Vigor', 'V', 0, 2, I('vigor'),
        "Nightsaber Riders, Queen's Champions and Arcane Wyrms gain 150 hit points.", HALL3)
    one(BREATH, 'Recb', 'Arcane Breath', 'B', 0, 2, I('sk_breath'),
        'Arcane Wyrms breathe raw arcane on buildings.', HALL3)
    one(CRYSTALS, 'Rhme', 'Starfire Crystals', 'R', 0, 2, I('rs_crystals'),
        'Crystal Bombards load crystals charged with starfire: 2 more damage dice (about 14 more damage).', '',
        {'gba1': 2.0, 'gmo1': 0.0, 'gef1': 'ratd'})
    one(EXPULSION, 'Rhfs', 'Arcane Expulsion', 'X', 1, 2, I('rs_expulsion'),
        "Arcane Constructs expel raw arcane with each blow: 40% of the damage strikes enemies within 200 of the "
        "target.", HALL3)


# --------------------------------------------------------------------------- the stock requirements
def _equivalents(u):
    """the stock researches the Highborne use need a Keep / Castle / Arcane Vault: their halls and Emporium count"""
    for sid, extra in (('hkee', [HALL2, HALL3]), ('hcas', [HALL3]), ('hvlt', [SHOP])):
        rec = u.get(sid)
        if rec is None:
            rec = u[sid] = {'base': sid, 'table': 0, 'mods': []}
            u['_order'].append(sid)
        have = {m[0]: m[2] for m in rec['mods']}
        cur = [x for x in (have.get('udep') or '').split(',') if x and x != '_']
        w3o.set_field(u, sid, 'udep', 3, ','.join(cur + [x for x in extra if x not in cur]))


# --------------------------------------------------------------------------- buffs
def _buffs(h):
    """the buffs that carry the new art: Hold the Line (Roar) and Arcane Infusion (Inner Fire)"""
    for bid, base, name, text, art, at in (
            (HOLD_BUFF, 'Broa', 'Hold the Line', 'Jarod ordered the line to hold: more armor, faster attacks.',
             FX('fated'), 'origin'),
            (INFUSION_BUFF, 'Binf', 'Arcane Infusion', 'Filled with the power of the Well: more damage and armor.',
             FX('band'), 'chest')):
        w3o.new_object(h, bid, base, [('fnam', 3, name), ('ftip', 3, name), ('fube', 3, text), ('ftat', 3, art),
                                      ('fta0', 3, at)])


# --------------------------------------------------------------------------- apply
def apply(w3a_bytes, w3u_bytes, w3q_bytes, w3h_bytes):
    a = w3a.parse(w3a_bytes)
    u = w3o.parse(w3u_bytes)
    q = VD._parse(w3q_bytes, w3a)
    h = w3o.parse(w3h_bytes)
    _abilities(a)
    _units(u)
    _upgrades(q)
    _equivalents(u)
    _buffs(h)
    return w3a.write(a), w3o.write(u), w3a.write(q), w3o.write(h)


def files():
    return HA.files()
