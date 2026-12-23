"""Computer players of the Void and the Highborne: the table ra_code.j works with (costs, food, build times, what each
thing needs, from the finished object data) and the places of the map script the module hooks into.

Blizzard's melee AI (common.ai) knows the town halls, workers, gold mines and heroes of the four stock races by name, so
these two races get their economy from the map script (ra_code.j) and only a small AI script for the army (gen_ai.py:
Scripts\\void.ai, Scripts\\highborne.ai).

inject(j, w3u, w3q) goes after hb_debug.inject and the object data of both races; patch_map.build calls it.
A price here is the one the player pays in 1.31: the objects were made with the 1.24 tables, and where 1.31 changed the
base unit's price and the race's data does not set one, COST_131 has the higher figure (the AI must not believe a thing
is cheaper than it is).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
if MAPGEN not in sys.path:
    sys.path.append(MAPGEN)
import w3a, w3o
import gamedata, slk

HALLS = {'uV21': 2, 'uV22': 3, 'hB21': 2, 'hB22': 3, 'hkee': 2, 'hcas': 3}
WORKER, ARMY, HERO, BUILDING, UPGRADE, TECH = 1, 2, 3, 4, 5, 6
# id, kind, made by (or upgraded from), what kind of hall it is (1-3)
ROWS = [
    # the Void
    ('uV20', BUILDING, None, 1), ('uV26', BUILDING, None, 0), ('uV24', BUILDING, None, 0),
    ('uV27', BUILDING, None, 0), ('uV29', BUILDING, None, 0), ('uV30', BUILDING, None, 0),
    ('uV31', BUILDING, None, 0), ('uV32', BUILDING, None, 0), ('uV34', BUILDING, None, 0),
    ('uV28', BUILDING, None, 0), ('uV23', BUILDING, None, 0),
    ('uV21', UPGRADE, 'uV20', 2), ('uV22', UPGRADE, 'uV21', 3), ('uV25', UPGRADE, 'uV24', 0),
    ('uV01', WORKER, 'uV20', 0), ('uV02', ARMY, 'uV27', 0), ('uV03', ARMY, 'uV27', 0), ('uV04', ARMY, 'uV32', 0),
    ('uV05', ARMY, 'uV31', 0), ('uV06', ARMY, 'uV30', 0), ('uV07', ARMY, 'uV30', 0), ('uV08', ARMY, 'uV31', 0),
    ('uV09', ARMY, 'uV31', 0), ('uV10', ARMY, 'uV32', 0), ('uV13', ARMY, 'uV31', 0), ('uV11', ARMY, 'uV20', 0),
    ('HV01', HERO, 'uV26', 0), ('HV02', HERO, 'uV26', 0), ('HV03', HERO, 'uV26', 0), ('HV04', HERO, 'uV26', 0),
    ('RV01', TECH, 'uV29', 0), ('RV02', TECH, 'uV29', 0), ('RV03', TECH, 'uV29', 0), ('RV04', TECH, 'uV29', 0),
    ('RV05', TECH, 'uV27', 0), ('RV06', TECH, 'uV27', 0), ('RV07', TECH, 'uV30', 0), ('RV08', TECH, 'uV30', 0),
    ('RV09', TECH, 'uV31', 0), ('RV10', TECH, 'uV31', 0), ('RV11', TECH, 'uV31', 0), ('RV12', TECH, 'uV32', 0),
    ('RV13', TECH, 'uV20', 0),
    # the Highborne
    ('hB20', BUILDING, None, 1), ('hB26', BUILDING, None, 0), ('hB23', BUILDING, None, 0),
    ('hB24', BUILDING, None, 0), ('hB25', BUILDING, None, 0), ('hB27', BUILDING, None, 0),
    ('hB28', BUILDING, None, 0), ('hB29', BUILDING, None, 0), ('hB34', BUILDING, None, 0),
    ('hB30', BUILDING, None, 0), ('hB31', BUILDING, None, 0),
    ('hB21', UPGRADE, 'hB20', 2), ('hB22', UPGRADE, 'hB21', 3), ('hB32', UPGRADE, 'hB30', 0),
    ('hB33', UPGRADE, 'hB30', 0),
    ('hB01', WORKER, 'hB20', 0), ('hB02', ARMY, 'hB24', 0), ('hB03', ARMY, 'hB24', 0), ('hB04', ARMY, 'hB24', 0),
    ('hB05', ARMY, 'hB27', 0), ('hB06', ARMY, 'hB27', 0), ('hB07', ARMY, 'hB28', 0), ('hB08', ARMY, 'hB28', 0),
    ('hB09', ARMY, 'hB28', 0), ('hB10', ARMY, 'hB29', 0), ('hB11', ARMY, 'hB29', 0), ('hB14', ARMY, 'hB34', 0),
    ('hB15', ARMY, 'hB34', 0),
    ('HH01', HERO, 'hB26', 0), ('HH02', HERO, 'hB26', 0), ('HH03', HERO, 'hB26', 0), ('HH04', HERO, 'hB26', 0),
    ('RB01', TECH, 'hB25', 0), ('RB02', TECH, 'hB25', 0), ('RB03', TECH, 'hB25', 0), ('RB04', TECH, 'hB25', 0),
    ('Rhlh', TECH, 'hB25', 0), ('Rhde', TECH, 'hB24', 0), ('RB07', TECH, 'hB24', 0),
    ('RB05', TECH, 'hB27', 0), ('RB06', TECH, 'hB27', 0), ('RB08', TECH, 'hB28', 0), ('RB09', TECH, 'hB29', 0),
    ('RB10', TECH, 'hB34', 0), ('RB11', TECH, 'hB34', 0),
]
# the price in 1.31 where it is above the 1.24 tables' (gold, lumber; None = the same)
COST_131 = {'uV22': (345, 250), 'uV32': (None, 250), 'hB22': (380, 230), 'hB25': (145, 0), 'hB29': (None, 240),
            'hB32': (80, 60), 'hB33': (80, 60)}
# what each army is made of: (race, style) -> (unit, share of the food)
MIX = {
    # the Void: 0 rift-witches and casters, 1 the beasts of the Dark Shrine, 2 the sky
    (1, 0): (('uV03', 26), ('uV06', 20), ('uV07', 10), ('uV05', 20), ('uV08', 12), ('uV09', 8), ('uV02', 4)),
    (1, 1): (('uV05', 26), ('uV08', 20), ('uV13', 20), ('uV03', 14), ('uV09', 8), ('uV06', 6), ('uV02', 6)),
    (1, 2): (('uV10', 36), ('uV04', 22), ('uV03', 14), ('uV13', 12), ('uV05', 12), ('uV02', 4)),
    # the Highborne: 0 arcanists, spellbreakers and crystal engines, 1 Nightsaber cavalry, 2 the sky
    (2, 0): (('hB03', 18), ('hB04', 18), ('hB06', 12), ('hB05', 10), ('hB02', 8), ('hB15', 10), ('hB14', 16), ('hB09', 8)),
    (2, 1): (('hB07', 24), ('hB08', 16), ('hB09', 24), ('hB03', 14), ('hB05', 8), ('hB06', 6), ('hB02', 8)),
    (2, 2): (('hB11', 34), ('hB10', 18), ('hB03', 18), ('hB04', 14), ('hB05', 8), ('hB02', 8)),
}
# the heroes in the computer's spell table (rows 27 ... of CH_Data; patch_map._ch_rows): learnt and cast by RA_HeroTick
HEROES = [
    ('HV01', [('AVn1', 'thunderbolt', 2, 600.0, 3, 1), ('AVn2', 'howlofterror', 1, 450.0, 3, 1),
              ('AVn3', None, 0, 0.0, 3, 1), ('AVn4', 'avatar', 6, 700.0, 1, 6)]),
    ('HV02', [('AVa1', 'shockwave', 3, 800.0, 3, 1), ('AVa2', None, 0, 0.0, 3, 1),
              ('AVa3', 'blizzard', 3, 800.0, 3, 1), ('AVa4', None, 0, 0.0, 1, 6)]),
    ('HV03', [('AVh1', 'breathoffire', 3, 500.0, 3, 1), ('AVh2', 'blink', 3, 700.0, 3, 1),
              ('AVh3', None, 0, 0.0, 3, 1), ('AVh4', 'doom', 1, 450.0, 1, 6)]),
    ('HV04', [('AVd1', 'cyclone', 3, 800.0, 3, 1), ('AVd2', 'blink', 3, 700.0, 3, 1),
              ('AVd3', None, 0, 0.0, 3, 1), ('AVd4', 'earthquake', 3, 800.0, 1, 6)]),
    ('HH01', [('ABj1', 'thunderbolt', 2, 700.0, 3, 1), ('ABj2', None, 0, 0.0, 3, 1),
              ('ABj3', None, 0, 0.0, 3, 1), ('ABj4', 'roar', 6, 700.0, 1, 6)]),
    ('HH02', [('ABv1', 'flamingarrows', 2, 700.0, 3, 1), ('ABv2', 'manashieldon', 5, 700.0, 3, 1),
              ('ABv3', None, 0, 0.0, 3, 1), ('ABv4', 'clusterrockets', 3, 800.0, 1, 6)]),
    ('HH03', [('ABd1', 'frostnova', 2, 750.0, 3, 1), ('ABd2', None, 0, 0.0, 3, 1),
              ('ABd3', 'thunderclap', 1, 350.0, 3, 1), ('ABd4', 'summonphoenix', 6, 700.0, 1, 6)]),
    ('HH04', [('ABi1', 'drain', 2, 500.0, 3, 1), ('ABi2', 'shockwave', 3, 700.0, 3, 1),
              ('ABi3', None, 0, 0.0, 3, 1), ('ABi4', 'avatar', 6, 700.0, 1, 6)]),
]
FIRST_HERO = 27


class _Objects:
    """the resolved unit and upgrade fields the table needs"""
    def __init__(self, w3u, w3q):
        self.U, self.Q, self.req = w3o.parse(w3u), w3a.parse(w3q), None
        self.um = {r['ID']: r for r in slk.load('Units\\UnitMetaData.slk')[1]}
        self.qm = {r['ID']: r for r in slk.load('Units\\UpgradeMetaData.slk')[1]}
        self.t = {}
        for f, col in (('UnitData', 'unitID'), ('UnitBalance', 'unitBalanceID')):
            self.t[f] = {r[col]: r for r in slk.load('Units\\%s.slk' % f)[1] if r.get(col)}
        self.qt = {r['upgradeid']: r for r in slk.load('Units\\UpgradeData.slk')[1] if r.get('upgradeid')}

    def unit(self, i, f):
        o = self.U.get(i)
        if o:
            for md in o['mods']:
                if md[0] == f:
                    return md[2]
        base = o['base'] if o and o['base'] not in ('', '\0\0\0\0') else i
        r = self.um[f]
        row = self.t[r['slk']][base]
        return next((v for k, v in row.items() if k.lower() == r['field'].lower()), '')

    def num(self, i, f):
        v = str(self.unit(i, f)).strip()
        return int(float(v)) if v not in ('', '-', '_') else 0

    def needs(self, i):
        """what the unit or building requires: from the race's data, else from its base unit (…UnitFunc.txt)"""
        o = self.U.get(i)
        for md in (o['mods'] if o else ()):
            if md[0] == 'ureq':
                return [x for x in str(md[2]).split(',') if x]
        if self.req is None:
            self.req = {}
            for race in ('Human', 'Orc', 'Undead', 'NightElf', 'Neutral', 'Campaign'):
                sec = None
                for line in (gamedata.read('Units\\%sUnitFunc.txt' % race) or b'').decode('latin-1').splitlines():
                    line = line.strip()
                    if line.startswith('[') and line.endswith(']'):
                        sec = line[1:-1]
                    elif sec and line.lower().startswith('requires='):
                        self.req.setdefault(sec, line.split('=', 1)[1].strip().strip('"'))
        base = o['base'] if o and o['base'] not in ('', '\0\0\0\0') else i
        return [x for x in self.req.get(base, '').split(',') if x]

    def tech(self, i, f, lv=1):
        o = self.Q.get(i)
        if o:
            for md in o['mods']:
                if md[0] == f and md[2] in (lv, 0):
                    return md[4]
        if f == 'greq':
            return None
        base = o['base'] if o and o['base'] not in ('', '\0\0\0\0') else i
        row = self.qt[base]
        fld = self.qm[f]['field']
        return next((v for k, v in row.items() if k.lower() == fld.lower()), 0)


def _half(tga):
    """half the side of a pathing texture, in game units"""
    if not tga:
        return 0
    n = os.path.basename(str(tga).replace('\\', '/'))
    m = re.match(r'(\d+)x(\d+)', n)
    if m:
        return max(int(m.group(1)), int(m.group(2))) * 16
    if n.lower().startswith('undeadnecropolis'):
        return 256
    raise SystemExit('ra_data: footprint of %s?' % n)


def table(w3u, w3q):
    """the body of RA_Data"""
    ob = _Objects(w3u, w3q)
    seen, out, bad = {}, [], []
    total = {}
    assert len(ROWS) < 128, 'ra_code.j keeps 128 places a player'
    for i, kind, mk, gives in ROWS:
        assert mk is None or mk in seen, 'row %s before %s' % (i, mk)
        blight = False
        gives_food = food = size = 0
        if kind == TECH:
            levels = int(float(ob.tech(i, 'glvl') or 1))
            gold, gm = int(float(ob.tech(i, 'gglb') or 0)), int(float(ob.tech(i, 'gglm') or 0))
            lum, lm = int(float(ob.tech(i, 'glmb') or 0)), int(float(ob.tech(i, 'glmm') or 0))
            time = int(float(ob.tech(i, 'gtib') or 60)) + 15 * (levels - 1) + 30
            tier, rq = 0, None
            for lv in range(1, min(levels, 3) + 1):
                need = ob.tech(i, 'greq', lv)
                if need is None:
                    need = STOCK_NEEDS[i][lv - 1]
                t = 0
                for x in [x for x in str(need).split(',') if x]:
                    if x not in HALLS:
                        bad.append('%s level %d needs %s' % (i, lv, x))
                    t = max(t, HALLS.get(x, 0))
                tier += t * 10 ** (lv - 1)
        else:
            gold, lum = ob.num(i, 'ugol'), ob.num(i, 'ulum')
            food, gives_food, time = ob.num(i, 'ufoo'), ob.num(i, 'ufma'), ob.num(i, 'ubld')
            total[i] = (gold, lum)
            if kind == UPGRADE:
                gold, lum = max(0, gold - total[mk][0]), max(0, lum - total[mk][1])
            if kind in (BUILDING, UPGRADE):
                size = _half(ob.unit(i, 'upat'))
                blight = kind == BUILDING and 'blighted' in str(ob.unit(i, 'upar'))
            tier, rq = 0, None
            for x in ob.needs(i):
                if x in HALLS:
                    tier = max(tier, HALLS[x])
                elif x == 'RHL1' and kind == HERO:
                    pass
                elif x in seen and rq is None:
                    rq = x
                else:
                    bad.append('%s needs %s, which the table does not know' % (i, x))
            gm = lm = 0
        g2, l2 = COST_131.get(i, (None, None))
        gold, lum = max(gold, g2 or 0), max(lum, l2 or 0)
        seen[i] = kind
        q = lambda x: "'%s'" % x if x else '0'
        out.append('    call RA_Row(%s, %d, %d, %d, %d, %d, %d, %s, %d, %s, %d, %d, %s)' % (
            q(i), kind, gold, lum, food, gives_food, time, q(mk), tier, q(rq), size, gives, 'true' if blight else 'false'))
        if kind == TECH and (gm or lm):
            out.append('    call RA_More(%d, %d)' % (gm, lm))
    if bad:
        raise SystemExit('ra_data: the AI table does not fit the races\' data:\n  ' + '\n  '.join(bad))
    for (race, style), rows in sorted(MIX.items()):
        assert sum(w for _, w in rows) == 100, (race, style)
        for u, w in rows:
            assert seen.get(u) == ARMY, u
            out.append("    call RA_Mix(%d, %d, '%s', %d)" % (race, style, u, w))
    return ('function RA_Data takes nothing returns nothing\n' + '\n'.join(out) + '\nendfunction\n')


# requirements of the stock upgrades the Highborne use (HumanUpgradeFunc.txt)
STOCK_NEEDS = {'Rhlh': ('hkee', 'hcas'), 'Rhde': ('',)}


def sub1(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:80])
    return s.replace(old, new)


def inject(j, w3u, w3q):
    """the module into a map script that has the Void and the Highborne"""
    if 'function RA_StartAI takes' in j:
        return j
    assert 'function HB_Init takes' in j and 'function CH_Idx takes' in j
    from patch_map import _ch_rows
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read().replace('\r\n', '\n')
    glob = [x for x in rd('ra_globals.j').strip('\n').split('\n') if x.strip()]
    m = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    j = j[:m.end()] + nl.join('    ' + x for x in glob) + nl + j[m.end():]
    code = sub1(rd('ra_code.j'), '//@@RA_DATA@@\n', table(w3u, w3q))
    i = j.index('function main takes nothing returns nothing')
    j = j[:i] + code.replace('\n', nl) + nl + j[i:]
    # the computers' AI scripts
    j = sub1(j, nl + '    call MeleeStartingAI()' + nl, nl + '    call ExecuteFunc("RA_StartAI")' + nl)
    # the commander does not take the Voidlings that eat trees, nor the Void Shades that carry the rift
    a = 'function CM_IsCombat takes unit u returns boolean' + nl
    j = sub1(j, a, a + '    if IsUnitInGroup(u, RA_Work) then' + nl + '        return false' + nl + '    endif' + nl)
    # a legendary hero is not hired into the slot of a hero that is still in the altar
    a = '    if not HL_CanAdd(p) then' + nl
    k = j.index('function CH_Hire takes integer p returns nothing')
    k = j.index(a, k)
    assert k < j.index('endfunction', j.index('function CH_Hire takes integer p returns nothing'))
    j = j[:k] + ('    if RA_Race[p] > 0 and HL_Count(p) + HL_InTraining(p) >= HL_Allowed(p) then' + nl + '        return' + nl
                 + '    endif' + nl) + j[k:]
    # their heroes in the spell table
    rows = ''
    for n, (hero, spells) in enumerate(HEROES):
        rows += "    set chHero[%d] = '%s'\n" % (FIRST_HERO + n, hero) + _ch_rows((FIRST_HERO + n) * 5, spells)
    k = j.index('function CH_Data takes nothing returns nothing')
    e = j.index('endfunction', k)
    j = j[:e] + rows.replace('\n', nl) + j[e:]
    head = 'function CH_Idx takes integer id returns integer' + nl + '    local integer i = 0' + nl
    look = ''.join("    %s id == '%s' then\n        return %d\n" % ('elseif' if n else 'if', h, FIRST_HERO + n)
                   for n, (h, _) in enumerate(HEROES)) + '    endif\n'
    j = sub1(j, head, head + look.replace('\n', nl))
    return j
