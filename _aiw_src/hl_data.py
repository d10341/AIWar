"""Hero limit slot (2026-12-20): the hero buttons grey out at the limit instead of a refund after the purchase.

The game counts a player's heroes for its own hero limit and for the "2nd hero needs a tier 2 hall" rule only
among the 24 melee heroes ([HERO] DependencyOr in Units\\NeutralUnitFunc.txt). The map's heroes (H0**, HV**) are
not among them, so the game let them be bought past the limit and hl_code.j could only refund them afterwards.

Now every hero an altar trains or a Hall sells also requires the upgrade RHL1 "Free Hero Slot" (never researched
anywhere). hl_code.j (HL_Update) gives it to a player while they may add a hero and takes it away at the limit,
so the game itself greys the buttons out and names the reason in the tooltip. The refund stays as a fallback.

apply(w3u_bytes, w3q_bytes) -> (w3u, w3q, hero ids given the slot)    idempotent; w3q may be None

2026-12-27 (user: summoning, reviving and the Tavern exactly as in the normal maps, for every race). The stock melee maps
play with the game's melee tables, these maps with its Custom_V1 set, where a Tavern has five heroes for 425 / 100. So:
tavern(w3u_bytes) -> w3u     the Tavern sells the eight heroes of the melee maps for 425 gold and 135 lumber, and the
    heroes of the three Halls (MapGen/halls.py) are hired like them: the same price, one of each in stock from 2:15 on,
    an altar first, a tier 2 / tier 3 hall of the player's own race for the second and the third hero. Before apply().
    rules=False: the prices alone (the Test Sandbox hires without an altar)
misc(txt) -> txt             "any altar" and "a tier 1 / 2 / 3 hall" of the Tavern, the Halls and the item shops also mean
    those of the five new races (war3mapMisc.txt, the World Editor's "Dependency Equivalents")
The free first hero is a player's hero token (hl_code.j HL_Tokens). Altar prices, the time to train and what a revival
costs were the stock ones already.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
if os.path.join(HERE, '..', 'MapGen') not in sys.path:
    sys.path.append(os.path.join(HERE, '..', 'MapGen'))
import w3o
import w3a

SLOT = 'RHL1'
SLOT_NAME = 'Free Hero Slot (main hall tier 1 = 1 hero, tier 2 = 2, tier 3 = 3)'
STOCK_HEROES = ('Hamg,Hblm,Hmkg,Hpal,Obla,Ofar,Oshd,Otch,Edem,Ekee,Emoo,Ewar,Ucrl,Udea,Udre,Ulic,'
                'Npbm,Nbrn,Nngs,Nplh,Nbst,Nalc,Ntin,Nfir').split(',')
HALLS = ('n0HL', 'n0H2', 'n0H3')                                 # MapGen/halls.py MAP_HALLS
TAVERN = 'Nalc,Ntin,Nfir,Nngs,Nbrn,Npbm,Nplh,Nbst'               # Sellunits of ntav in the melee table
TAVERN_FORMS = ('Nalm', 'Nal2', 'Nal3', 'Nrob')                  # Chemical Rage and Robo-Goblin: a hero can fall in them
LUMBER = 135
# war3mapMisc.txt: what counts as any altar and as a hall of each tier - the four stock races, then the Void, the
# Highborne, the Naga, the Nerubians and the High Elves (HL_Altar and HL_Allowed in hl_code.j have the same lists)
GROUPS = (('TALT', 'halt,oalt,eate,uaod,uV26,hB26,nG26,nN24,hE24'),
          ('TWN1', 'htow,ogre,etol,unpl,uV20,hB20,nG20,nN20,hE20'),
          ('TWN2', 'hkee,ostr,etoa,unp1,uV21,hB21,nG21,nN21,hE21'),
          ('TWN3', 'hcas,ofrt,etoe,unp2,uV22,hB22,nG22,nN22,hE22'))
FUNC_FILES = ('Human', 'Orc', 'Undead', 'NightElf', 'Neutral', 'Campaign')
_TXT = None


def _stock():
    """{unit id: {lower-case key: value}} from the game's Units\\*UnitFunc.txt"""
    global _TXT
    if _TXT is None:
        import gamedata
        _TXT = {}
        for race in FUNC_FILES:
            sec = None
            for line in gamedata.read('Units\\%sUnitFunc.txt' % race).decode('latin-1').splitlines():
                line = line.strip()
                if line.startswith('[') and line.endswith(']'):
                    sec = _TXT.setdefault(line[1:-1], {})
                elif sec is not None and '=' in line and not line.startswith('//'):
                    k, v = line.split('=', 1)
                    sec.setdefault(k.strip().lower(), v.strip().strip('"'))
    return _TXT


def _mods(rec):
    return {m[0]: m[2] for m in rec['mods']} if rec else {}


def heroes(u):
    """every hero a building trains or sells: the melee heroes + the map's own in Trains / Units Sold"""
    out = list(STOCK_HEROES)
    for oid in u['_order']:
        for f, t, v, e in u[oid]['mods']:
            if f in ('utra', 'useu') and isinstance(v, str):
                out += [x for x in v.split(',') if x and x[0].isupper() and x not in out]
    return out


def _add(lst):
    items = [x for x in (lst or '').split(',') if x and x != '_']
    return ','.join(items + [SLOT]) if SLOT not in items else ','.join(items)


def apply(w3u_bytes, w3q_bytes):
    u = w3o.parse(w3u_bytes)
    q = w3a.parse(w3q_bytes) if w3q_bytes else {'_order': []}
    if SLOT not in q:
        # Disease Cloud's research has no effect of its own; nothing researches this one
        w3a.new_ability(q, SLOT, 'Rupc', [
            ('gnam', 3, 1, 0, SLOT_NAME), ('gtp1', 3, 1, 0, SLOT_NAME), ('gub1', 3, 1, 0, SLOT_NAME),
            ('gar1', 3, 1, 0, 'ReplaceableTextures\\CommandButtons\\BTNHeroPaladin.blp'),
            ('glvl', 0, 0, 0, 1), ('gglb', 0, 0, 0, 0), ('glmb', 0, 0, 0, 0), ('gtib', 0, 0, 0, 1)])
    txt = _stock()
    done = []
    for h in heroes(u):
        rec = u.get(h)
        if rec is None and h not in txt:
            continue
        base = rec['base'] if rec else h
        have = _mods(rec)
        st = txt.get(base, {})
        if rec is None:
            rec = u[h] = {'base': h, 'table': 0, 'mods': []}
            u['_order'].append(h)
        levels = have.get('urqc', None)
        if levels is None:
            levels = int(st.get('requirescount') or 1)
        w3o.set_field(u, h, 'ureq', 3, _add(have.get('ureq', st.get('requires', ''))))
        for i in range(1, min(int(levels), 9)):
            w3o.set_field(u, h, 'urq%d' % i, 3, _add(have.get('urq%d' % i, st.get('requires%d' % i, ''))))
        done.append(h)
    return w3o.write(u), w3a.write(q), done


def tavern(w3u_bytes, rules=True, sellers=HALLS):
    u = w3o.parse(w3u_bytes)

    def put(oid, *fields):
        if oid not in u:                    # a unit of the game itself
            u[oid] = {'base': oid, 'table': 0, 'mods': []}
            u['_order'].append(oid)
        for f, t, v in fields:
            w3o.set_field(u, oid, f, t, v)

    halls = [h for s in sellers if s in u for h in _mods(u[s]).get('useu', '').split(',') if h]
    if rules:
        put('ntav', ('useu', 3, TAVERN))
        for h in halls:
            put(h, ('usma', 0, 1), ('usrg', 0, 0), ('usst', 0, 135), ('ureq', 3, 'TALT'), ('urqc', 0, 3),
                ('urq1', 3, 'TWN2,TALT'), ('urq2', 3, 'TWN3,TALT'))
    for h in TAVERN.split(',') + list(TAVERN_FORMS):
        put(h, ('ulum', 0, LUMBER))
    # the heroes of the Halls and what they turn into (a revival asks the price of the unit that fell)
    for h in [x for x in u['_order'] if x in halls or x[:2] == 'H0']:
        put(h, ('ugol', 0, 425), ('ulum', 0, LUMBER), ('ubld', 0, 55))
    return w3o.write(u)


def misc(txt):
    assert b'DependencyOr' not in txt, 'the groups are in already'
    return txt.rstrip(b'\r\n') + b'\r\n' + b''.join(('[%s]\r\nDependencyOr=%s\r\n' % g).encode('ascii') for g in GROUPS)


def problems(w3u_bytes, misc_txt=None):
    """the rules once more on a finished map: every hero on sale, every altar and hall. [] = as in the stock maps"""
    u, txt, out = w3o.parse(w3u_bytes), _stock(), []
    get = lambda o, f, k, dflt='': _mods(u.get(o)).get(f, txt.get(u[o]['base'] if o in u else o, {}).get(k, dflt))
    slot = lambda *req: [','.join(x for x in (r, SLOT) if x) for r in req]
    asks = lambda h: [get(h, 'ureq', 'requires'), get(h, 'urq1', 'requires1'), get(h, 'urq2', 'requires2')]
    group = dict((g, ids.split(',')) for g, ids in GROUPS)
    if misc_txt is not None:
        for g, ids in GROUPS:
            if ('[%s]\r\nDependencyOr=%s\r\n' % (g, ids)).encode('ascii') not in misc_txt:
                out.append('%s is not in war3mapMisc.txt' % g)
    for i, a in enumerate(group['TALT']):
        tiers = [group['TWN%d' % k][i] for k in (1, 2, 3)]
        out += ['%s is not in the map' % x for x in [a] + tiers if x[1:3].isupper() and x not in u]
        hs = [h for h in get(a, 'utra', 'trains').split(',') if h]
        if len(hs) != 4:
            out.append('altar %s trains %s' % (a, hs))
        for h in hs:
            if asks(h) != slot('', tiers[1], tiers[2]):
                out.append('%s of altar %s asks for %s' % (h, a, asks(h)))
            if str(_mods(u.get(h)).get('ugol', 425)) != '425' or str(_mods(u.get(h)).get('ulum', 100)) != '100':
                out.append('%s of altar %s costs %s' % (h, a, _mods(u[h])))
    shops = [o for o in ('ntav',) + HALLS if o in u]
    if len(shops) != 4 or get('ntav', 'useu', 'sellunits') != TAVERN:
        out.append('the Tavern or a Hall is missing: %s' % shops)
    for s in shops:
        for h in get(s, 'useu', 'sellunits').split(','):
            m = _mods(u.get(h))
            if asks(h) != slot('TALT', 'TWN2,TALT', 'TWN3,TALT') or m.get('ulum') != LUMBER or m.get('ugol', 425) != 425:
                out.append('%s of %s: %s, %s' % (h, s, asks(h), m.get('ulum')))
            if s != 'ntav' and [m.get(f) for f in ('usma', 'usrg', 'usst', 'ubld', 'urqc')] != [1, 0, 135, 55, 3]:
                out.append('%s of %s: stock %s' % (h, s, m))
    return out
