"""Hero level 20 (object data):
  * Soul Codex (A3C0) gets room for 22 soul points; the Soul of the Void has 3 ranks (hero level 6 / 8 / 10):
    summons n3V1 (rank I, existing), n3V2, n3V3; summon A3X7 and codex button A3C7 grow to match;
  * the attribute-point spell book A4S0 with the buttons A4S1 (strength) / A4S2 (agility) / A4S3 (intelligence)
    (code: lv_code.j; the button level shows the points left)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import w3a
import w3o

BOOK_ART = 'ReplaceableTextures\\CommandButtons\\BTNSpellBookBLS.blp'
TOP = 23                       # soul points 0..22 -> codex level 1..23
VOID_NEED = (6, 8, 10)
VOID_RANK = ('I', 'II', 'III')
# rank: (id, hp, armour, (base, dice, sides), scale, level)
VOID_UNITS = {2: ('n3V2', 4500, 10, (90, 1, 25), 1.6, 11), 3: ('n3V3', 6000, 12, (115, 1, 30), 1.7, 12)}
ATTRS = [('A4S1', 'Strength', 'BTNGauntletsOfOgrePower', 'creepthunderbolt'),
         ('A4S2', 'Agility', 'BTNSlippersOfAgility', 'creepthunderclap'),
         ('A4S3', 'Intelligence', 'BTNMantleOfIntelligence', 'creepheal')]


def _void_text(t, r):
    """rank r (1..3) version of the rank I text of the Soul of the Void"""
    t = t.replace(' (rank I)', '')
    if r > 1:
        _, hp, arm, (b, n, s), _, _ = VOID_UNITS[r]
        assert '3000 hit points' in t and '71-90 chaos' in t and '8 armor' in t, t
        t = t.replace('3000 hit points', '%d hit points' % hp).replace('71-90 chaos', '%d-%d chaos' % (b + n, b + n * s))
        t = t.replace('8 armor', '%d armor' % arm)
    return t.replace('|r', '|r (rank %s)' % VOID_RANK[r - 1], 1)


def _attr_book(recs):
    cod = {m[0]: m for m in recs['A3C0']['mods'] if m[2] in (0, 1)}

    def f(fid, val, lv=None):
        m = cod[fid]
        return (fid, m[1], m[2] if lv is None else lv, m[3], val)
    w3a.new_ability(recs, 'A4S0', 'Aspb', [
        f('anam', 'Attribute Points'), f('abpx', 3), f('abpy', 1), f('alev', 1), f('aher', 0), f('aart', BOOK_ART),
        f('atp1', 'Attribute Points', 1),
        f('aub1', 'From hero level 11 every level gives an attribute point: spend it for |cffffcc00+2|r to the main '
                  'attribute.', 1),
        f('spb1', ','.join(a[0] for a in ATTRS), 1), f('spb2', 0, 1), f('spb3', 3, 1), f('spb4', 3, 1),
        f('spb5', 'spellbook', 1)])
    # one Channel button per attribute; its level = the points left (1..10)
    tm = {m[0]: m for m in recs['A3C1']['mods'] if m[2] == 1}
    t0 = {m[0]: m for m in recs['A3C1']['mods'] if m[2] == 0}

    def g(src, fid, val, lv):
        m = src[fid]
        return (fid, m[1], lv, m[3], val)
    for oid, name, icon, order in ATTRS:
        mods = [g(t0, 'anam', 'Attribute Training: ' + name, 0), g(t0, 'abpx', 0, 0), g(t0, 'abpy', 0, 0),
                g(t0, 'alev', 10, 0), g(t0, 'aher', 0, 0),
                g(t0, 'aart', 'ReplaceableTextures\\CommandButtons\\' + icon + '.blp', 0), g(t0, 'aani', '', 0)]
        for lv in range(1, 11):
            mods.append(g(tm, 'atp1', 'Train %s [|cffffcc00+2|r]' % name, lv))
            mods.append(g(tm, 'aub1', 'Spend an attribute point: |cffffcc00+2 %s|r for good.|n|n|cffffcc00%d '
                                      'point%s left.|r' % (name, lv, '' if lv == 1 else 's'), lv))
            for fid in ('amcs', 'acdn', 'Ncl1', 'Ncl2', 'Ncl3', 'Ncl4', 'Ncl5'):
                mods.append(g(tm, fid, tm[fid][4], lv))
            mods.append(g(tm, 'Ncl6', order, lv))
        w3a.new_ability(recs, oid, 'ANcl', mods)


def _void_abilities(recs):
    # A3X7 (the summon, Inferno base): 3 ranks
    x = recs['A3X7']['mods']
    for m in x:
        if m[0] == 'alev':
            m[4] = 3
    lv1 = [list(m) for m in x if m[2] == 1]
    tip = [m for m in lv1 if m[0] == 'aub1'][0][4]
    for m in x:
        if m[2] == 1 and m[0] == 'aub1':
            m[4] = _void_text(tip, 1)
    for r in (2, 3):
        for m in lv1:
            c = list(m)
            c[2] = r
            if c[0] == 'Uin4':
                c[4] = VOID_UNITS[r][0]
            elif c[0] == 'aub1':
                c[4] = _void_text(tip, r)
            elif c[0] == 'atp1':
                c[4] = c[4].replace('Rank I', 'Rank ' + VOID_RANK[r - 1])
            x.append(c)
    # the codex button A3C7: levels 1..3 = awaken / raise a rank, level 4 = fully awakened
    c = recs['A3C7']['mods']
    base1 = [list(m) for m in c if m[2] == 1]
    full = [list(m) for m in c if m[2] == 2]
    c[:] = [m for m in c if m[2] == 0]
    for m in c:
        if m[0] == 'alev':
            m[4] = 4
    for r in (1, 2, 3):
        for m in base1:
            n = list(m)
            n[2] = r
            if n[0] == 'atp1':
                n[4] = '%s Soul of the Void [|cffffcc00R|r] - rank %s' % ('Awaken' if r == 1 else 'Raise', VOID_RANK[r - 1])
            elif n[0] == 'aub1':
                n[4] = _void_text(tip, r) + '|n|n|cffffcc00Costs 1 soul point. Needs hero level %d.|r' % VOID_NEED[r - 1]
            c.append(n)
    for m in full:
        n = list(m)
        n[2] = 4
        if n[0] == 'aub1':
            n[4] = _void_text(tip, 3)
        c.append(n)


def _units(ur):
    t = ur['n3V1']['mods']
    for r, (oid, hp, arm, (b, n, s), scale, lvl) in VOID_UNITS.items():
        mods = []
        for fid, typ, val, _ in t:
            if fid == 'uhpm':
                val = hp
            elif fid == 'udef':
                val = arm
            elif fid == 'ua1b':
                val = b
            elif fid == 'ua1d':
                val = n
            elif fid == 'ua1s':
                val = s
            elif fid == 'usca':
                val = scale
            elif fid == 'ulev':
                val = lvl
            elif fid in ('unam', 'utip'):
                val = 'Forgeweaver Araz (rank %s)' % VOID_RANK[r - 1]
            mods.append((fid, typ, val))
        w3o.new_object(ur, oid, ur['n3V1']['base'], mods)


def apply(w3a_bytes, w3u_bytes):
    recs = w3a.parse(w3a_bytes)
    for oid in recs['_order']:
        if oid.startswith('A3C') and oid[3:] in '01234567':
            for m in recs[oid]['mods']:
                if m[1] == 3:
                    m[4] = m[4].replace('and the Soul of the Void level 10', 'and the Soul of the Void level 6, 8 and 10')
    _void_abilities(recs)
    mods = recs['A3C0']['mods']          # Soul Codex: room for the extra soul points
    last = [list(m) for m in mods if m[2] == 11]
    assert last, 'codex level 11 missing'
    for m in mods:
        if m[0] == 'alev':
            m[4] = TOP
    for lv in range(12, TOP + 1):
        for m in last:
            c = list(m)
            c[2] = lv
            if c[0] == 'atp1':
                c[4] = 'Soul Codex [|cffffcc00O|r] - |cffffcc00%d|r soul points' % (lv - 1)
            mods.append(c)
    _attr_book(recs)
    ur = w3o.parse(w3u_bytes)
    _units(ur)
    return w3a.write(recs), w3o.write(ur)


def patch_alexstrasza(j):
    """script side of the Alexstrasza changes: 3 points at hero level 20, the Void at level 6 / 8 / 10 with 3 ranks"""
    n = chr(10)

    def sub1(s, old, new):
        old, new = old.replace('~', n), new.replace('~', n)
        assert s.count(old) == 1, ('anchor count', s.count(old), old[:80])
        return s.replace(old, new, 1)
    j = sub1(j, '    return GetHeroLevel(h) - s~endfunction',
             '    if GetHeroLevel(h) >= 20 then~        return GetHeroLevel(h) + 2 - s~    endif~'
             '    return GetHeroLevel(h) - s~endfunction')
    j = sub1(j, '    elseif n > 10 then~        set n = 10~', '    elseif n > 22 then~        set n = 22~')
    j = sub1(j, '    if k == 7 then~        return 10~    endif~    return 2 * r - 1',
             '    if k == 7 then~        return 4 + 2 * r~    endif~    return 2 * r - 1')
    j = sub1(j, '    if k == 7 then~        return 1~    endif~    return 3', '    return 3')
    assert j.count("id == 'n3V1'") == 2
    return j.replace("id == 'n3V1'", "(id == 'n3V1' or id == 'n3V2' or id == 'n3V3')")
