"""LF: every level of every custom ability is filled in, and no timer is 0 (2026-12-26).

Report: a hero hit by a sleep spell stays out of control for good, as if switched off.  Two mistakes in the object
data, both of the same kind - a time of 0 means "for ever" in this game (the Frozen Heart Orb of 2026-12-20 was one too):
  * a sleep has two parts: the sleep itself (buff BUsl, Dur / HeroDur) and a short hold at its start in which damage
    does not wake the sleeper (buff BUsp, data field Usl1, 2 s in the stock spell).  Ysera's sleep A1Y3 (Dream Fog
    levels 1-3 and her ultimate's fog) had Usl1 = 0, so the hold outlived the sleep;
  * the creep versions of the stock spells (ACsl, ACcs, ACmo ...) have ONE level in the game's table.  An ability
    made from one with 3 levels has empty columns on levels 2 and 3: no targets, no buff, no data, unless each level
    is written.  Seduction (A7L3) had no hold time on ranks II and III; other skills lost their effect there
    (Rally of the Guard, Shadowsong Resolve ...).

apply() runs on the finished war3map.w3a, after every module and race (patch_map.build for the 12 maps,
rc_sandbox.build for the sandbox):
  1. a field that has a value on level 1 (the ability's own, else its base's) and nothing on a higher level - neither
     in the ability nor in the game's table - gets the value of level 1 written on that level;
  2. a value below the least the World Editor lets anyone type for that field stops the build.
What an ability writes itself is never changed.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import w3a

# column of the game's table -> the field every ability has for it
COMMON = {'targs': 'atar', 'cast': 'acas', 'dur': 'adur', 'herodur': 'ahdu', 'cool': 'acdn', 'cost': 'amcs',
          'area': 'aare', 'rng': 'aran', 'buffid': 'abuf', 'efctid': 'aeff'}
DATA = 'abcdefghi'
# below the editor's least value on purpose, harmless in game: how long a unit takes to rise or sink when it changes
# its shape (Eme3: 0 = at once, all the ultimates that change the hero's shape), the number of bears a Misha spell
# calls (Hwe2: Gods Blessing calls none)
MAY_BE_0 = {'Eme3', 'Hwe2'}
LEVELS_IN_TABLE = 4                 # a level above the 4th takes the 4th column


def _blank(v):
    return v is None or str(v).strip() in ('', '-', '_')


def _none(v):
    """nothing at all, or a number 0: leaving it out changes nothing"""
    if _blank(v):
        return True
    try:
        return float(v) == 0.0
    except ValueError:
        return False


class Tables:
    def __init__(self):
        import slk
        rows = slk.load('Units/AbilityData.slk')[1]
        self.base = {r['alias']: {k.lower(): v for k, v in r.items()} for r in rows if r.get('alias')}
        # ids are four bytes in the map: Curse's 'Crs' is 'Crs' and a zero byte
        self.meta = {r['ID'].ljust(4, '\0'): r for r in slk.load('Units/AbilityMetaData.slk')[1]}
        import vd_data
        self._type = vd_data._type
        self.special = {}           # (column, ability or code) -> field of that ability only
        for fid, m in self.meta.items():
            who = [x for x in (m.get('useSpecific') or '').split(',') if x]
            f, d = m['field'].lower(), int(m.get('data') or 0)
            col = 'data' + DATA[d - 1] if f == 'data' and d else f
            for x in who:
                self.special.setdefault((col, x), fid)

    def field(self, col, base, code):
        """the field id that writes this column for an ability made from base"""
        fid = self.special.get((col, base)) or self.special.get((col, code))
        if fid:
            return fid
        fid = COMMON.get(col)
        if fid and base in (self.meta[fid].get('notSpecific') or '').split(','):
            return None
        return fid

    def type(self, fid):
        return self._type(self.meta[fid]['type'])


def _levels(r, t):
    lv = next((m[4] for m in r['mods'] if m[0] == 'alev'), None)
    return int(lv or t.get('levels') or 1)


def _value(raw, typ):
    """a cell of the table as the type of its field"""
    if typ == 0:
        return int(float(raw))
    if typ in (1, 2):
        return float(raw)
    return str(raw)


def fill(recs, tab):
    """write level 1's value on every higher level that has none. Returns [(ability, name, field, levels, value)]"""
    done = []
    cols = list(COMMON) + ['unitid'] + ['data' + c for c in DATA]
    for oid in recs['_order']:
        r = recs[oid]
        t = tab.base.get(r['base'])
        if t is None or r['table'] == 0:
            continue
        n = _levels(r, t)
        if n < 2:
            continue
        own = {(m[0], m[2]): m for m in r['mods']}
        name = next((m[4] for m in r['mods'] if m[0] == 'anam'), '')
        for col in cols:
            fid = tab.field(col, r['base'], t.get('code'))
            if fid is None:
                continue
            m1 = own.get((fid, 1))
            first = m1[4] if m1 else t.get(col + '1')
            if _none(first):
                continue
            miss = [lv for lv in range(2, n + 1)
                    if (fid, lv) not in own and _blank(t.get(col + str(min(lv, LEVELS_IN_TABLE))))]
            if not miss:
                continue
            typ = tab.type(fid)
            v = _value(first, typ)
            ptr = int(tab.meta[fid].get('data') or 0)
            for lv in miss:
                r['mods'].append([fid, typ, lv, ptr, v, oid.encode('latin-1')])
            done.append((oid, name, fid, miss, v))
    return done


def too_small(recs, tab):
    """values below the least the World Editor allows: [(ability, name, field, level, value, least)]"""
    out = []
    least = {}
    for fid, m in tab.meta.items():
        try:
            mn = float(m.get('minVal') or 0)
        except ValueError:
            continue
        if mn > 0 and fid not in MAY_BE_0 and int(m.get('repeat') or 0) > 0:
            f, d = m['field'].lower(), int(m.get('data') or 0)
            col = 'data' + DATA[d - 1] if f == 'data' and d else f
            least[fid] = (col, mn)
    for oid in recs['_order']:
        r = recs[oid]
        t = tab.base.get(r['base'])
        if t is None:
            continue
        own = {(m[0], m[2]): m[4] for m in r['mods']}
        name = next((m[4] for m in r['mods'] if m[0] == 'anam'), '')
        for fid, (col, mn) in least.items():
            if tab.field(col, r['base'], t.get('code')) != fid:
                continue
            for lv in range(1, _levels(r, t) + 1):
                v = own.get((fid, lv), t.get(col + str(min(lv, LEVELS_IN_TABLE))))
                if _blank(v):
                    v = 0.0
                try:
                    v = float(v)
                except ValueError:
                    continue
                if v < mn:
                    out.append((oid, name, fid, lv, v, mn))
    return out


def apply(data, report=None):
    """data: the finished war3map.w3a. Returns it with every level filled in"""
    recs = w3a.parse(data)
    tab = Tables()
    done = fill(recs, tab)
    if report is not None:
        report.extend(done)
    bad = too_small(recs, tab)
    if bad:
        raise SystemExit('ability values below the least the World Editor allows (0 seconds can mean for ever):\n  ' +
                         '\n  '.join('%s %s: %s on level %d is %g, the least is %g' % b for b in bad))
    return w3a.write(recs)


if __name__ == '__main__':
    from mpq import MPQ
    rep = []
    d = MPQ(sys.argv[1]).read('war3map.w3a')
    try:
        out = apply(d, rep)
        print('%d -> %d bytes' % (len(d), len(out)))
    except SystemExit as e:
        print(e)
    for oid, name, fid, miss, v in rep:
        print('%s %-34s %s level %s = %s' % (oid, name[:34], fid, ','.join(map(str, miss)), v))
