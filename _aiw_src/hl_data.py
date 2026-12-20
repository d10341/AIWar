"""Hero limit slot (2026-12-20): the hero buttons grey out at the limit instead of a refund after the purchase.

The game counts a player's heroes for its own hero limit and for the "2nd hero needs a tier 2 hall" rule only
among the 24 melee heroes ([HERO] DependencyOr in Units\\NeutralUnitFunc.txt). The map's heroes (H0**, HV**) are
not among them, so the game let them be bought past the limit and hl_code.j could only refund them afterwards.

Now every hero an altar trains or a Hall sells also requires the upgrade RHL1 "Free Hero Slot" (never researched
anywhere). hl_code.j (HL_Update) gives it to a player while they may add a hero and takes it away at the limit,
so the game itself greys the buttons out and names the reason in the tooltip. The refund stays as a fallback.

apply(w3u_bytes, w3q_bytes) -> (w3u, w3q, hero ids given the slot)    idempotent; w3q may be None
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
