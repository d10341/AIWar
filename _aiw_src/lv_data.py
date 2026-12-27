"""Hero level 20 (object data):
  * Soul Codex (A3C0) gets room for 22 soul points; the Soul of the Void has 3 ranks (hero level 6 / 8 / 10):
    summons n3V1 (rank I, existing), n3V2, n3V3; summon A3X7 and codex button A3C7 grow to match;
  * the attribute-point spell book A4S0 with the buttons A4S1 (strength) / A4S2 (agility) / A4S3 (intelligence),
    all three offered, any one can take the point (code: lv_code.j; the button level shows the points left);
  * skills(): what every hero can learn, for the skill points a hero past level 10 still has (LV_Due in lv_code.j);
  * Racial Hero (A4R0): the passive of the 16 altar heroes, +0.2 main attribute per food used (code: lv_code.j);
  * Soul Binder (A4B0): Alexstrasza's level-10 button in the Soul Codex (code: sb_code.j, soul_binder_script)."""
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
# Racial Hero (2026-12-02): the passive every altar hero carries (code: lv_code.j, LV_RH*).
# +1 main attribute per RH_FOOD food used = 0.2 per food; keep RH_FOOD in step with LV_RHTick in lv_code.j.
RH_ID = 'A4R0'
RH_FOOD = 5
RH_ICON = 'ReplaceableTextures\\CommandButtons\\BTNStatUp.blp'
RH_TAVERN_ID = 'A4R1'                 # the same bonus for the tavern heroes (LV_IsTavern in lv_code.j)
RH_TAVERN_ICON = 'ReplaceableTextures\\CommandButtons\\BTNChestOfGold.blp'
# Soul Binder (2026-12-02): Alexstrasza's button inside the Soul Codex from hero level SB_LEVEL (code: sb_code.j)
SB_ID = 'A4B0'
SB_LEVEL = 10
SB_CD = 60
SB_MANA = 100
SB_ORDER = 'spiritlink'          # sb_code.j orders it for computer players
SB_ICON = 'ReplaceableTextures\\CommandButtons\\BTNSpiritLink.blp'
ATTRS = [('A4S1', 'Strength', 'BTNGauntletsOfOgrePower', 'creepthunderbolt'),
         ('A4S2', 'Agility', 'BTNSlippersOfAgility', 'creepthunderclap'),
         ('A4S3', 'Intelligence', 'BTNMantleOfIntelligence', 'creepheal')]

# the globals of lv_code.j (patch_map.py, lv_sandbox.py)
GLOBALS = 'hashtable LV_HT = null\ngroup LV_RH = null\nunit array LV_U\ninteger LV_N = 0\n'
# the game's own heroes a player can have, and what three of them turn into
STOCK = ('Hpal Hamg Hmkg Hblm Obla Ofar Otch Oshd Udea Ulic Udre Ucrl Edem Ekee Emoo Ewar '
         'Nalc Ntin Nfir Nngs Nbrn Npbm Nplh Nbst Edmm Nalm Nal2 Nal3 Nrob').split()
SKILLS_MARK = '    //@@LV_SKILLS@@'


def skills(j, w3u, w3a_data):
    """the body of LV_Skills (lv_code.j): what each hero type can learn. The last step on a map, when every hero is in the object data"""
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.join(here, '..', 'MapGen') not in sys.path:
        sys.path.append(os.path.join(here, '..', 'MapGen'))
    import slk
    U, A = w3o.parse(w3u), w3a.parse(w3a_data)
    ua = {r['unitAbilID']: r for r in slk.load('Units\\UnitAbilities.slk')[1] if r.get('unitAbilID')}
    ad = {r['alias']: r for r in slk.load('Units\\AbilityData.slk')[1] if r.get('alias')}
    base = lambda T, i: T[i]['base'] if i in T and T[i]['base'].strip('\0') else i

    def ranks(a):
        for m in (A[a]['mods'] if a in A else ()):
            if m[0] == 'alev':
                return int(m[4])
        return int(float(ad[base(A, a)]['levels']))
    rows = []
    for h in sorted(set(STOCK + [i for i in U['_order'] if i[0].isupper()])):
        own = [m[2] for m in U[h]['mods'] if m[0] == 'uhab'] if h in U else []
        got = own[0] if own else ua.get(base(U, h), {}).get('heroAbilList') or ''
        got = [a for a in str(got).split(',') if len(a) == 4]
        if not got:
            continue
        assert len(got) <= 4, (h, got)
        rows.append("    call LV_S('%s', %d%s)" % (h, sum(ranks(a) for a in got), ''.join(", '%s'" % a for a in got) + ', 0' * (4 - len(got))))
    assert j.count(SKILLS_MARK) == 1, j.count(SKILLS_MARK)
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    print('level 20: the skills of %d hero types' % len(rows))
    return j.replace(SKILLS_MARK, nl.join(rows))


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
        f('aub1', 'From hero level 11 every level gives an attribute point: spend it for |cffffcc00+2|r to any '
                  'attribute you like - Strength, Agility or Intelligence.', 1),
        f('spb1', ','.join(a[0] for a in ATTRS), 1), f('spb2', 0, 1), f('spb3', 3, 1), f('spb4', 3, 1),
        f('spb5', 'spellbook', 1)])
    # one Channel button per attribute; its level = the points left (1..10)
    tm = {m[0]: m for m in recs['A3C1']['mods'] if m[2] == 1}
    t0 = {m[0]: m for m in recs['A3C1']['mods'] if m[2] == 0}

    def g(src, fid, val, lv):
        m = src[fid]
        return (fid, m[1], lv, m[3], val)
    # 2026-12-05 (user): all three buttons are offered, side by side in the book (they were all at (0,0) when only
    # the main attribute's button was given)
    for x, (oid, name, icon, order) in enumerate(ATTRS):
        mods = [g(t0, 'anam', 'Attribute Training: ' + name, 0), g(t0, 'abpx', x, 0), g(t0, 'abpy', 0, 0),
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


def _racial(recs):
    """A4R0 Racial Hero: a command-card passive with no effect of its own (creep Evasion at 0%, like Betrayer and
    Valor); the bonus is applied by LV_RHTick in lv_code.j. 2026-12-03: it was an AId1 (item armour) before - item
    abilities never show on a unit's command card, so the user saw no Racial Hero on the altar heroes."""
    tip = ('Passive. A hero called from the altar grows with the army behind it: |cffffcc00+0.2|r to its main '
           'attribute for every point of food its owner uses (|cffffcc00+1|r per %d food, |cffffcc00+60|r at 300 '
           'food). It follows the food in use, updated every second.' % RH_FOOD)
    w3a.new_ability(recs, RH_ID, 'ACev', [
        ('anam', 3, 0, 0, 'Racial Hero'), ('alev', 0, 0, 0, 1), ('aher', 0, 0, 0, 0),
        ('aart', 3, 0, 0, RH_ICON), ('arar', 3, 0, 0, RH_ICON),
        ('abpx', 0, 0, 0, 1), ('abpy', 0, 0, 0, 1),
        ('atp1', 3, 1, 0, 'Racial Hero'), ('aub1', 3, 1, 0, tip),
        ('Eev1', 2, 1, 1, 0.0)])
    # 2026-12-12 (bz_data.py): the 8 tavern heroes get the same food bonus under their own name
    tip = ('Passive. A hero hired at the tavern fights for the biggest purse: |cffffcc00+0.2|r to its main attribute '
           'for every point of food its owner uses (|cffffcc00+1|r per %d food, |cffffcc00+60|r at 300 food). It '
           'follows the food in use, updated every second.' % RH_FOOD)
    w3a.new_ability(recs, RH_TAVERN_ID, 'ACev', [
        ('anam', 3, 0, 0, 'Legendary Mercenary'), ('alev', 0, 0, 0, 1), ('aher', 0, 0, 0, 0),
        ('aart', 3, 0, 0, RH_TAVERN_ICON), ('arar', 3, 0, 0, RH_TAVERN_ICON),
        ('abpx', 0, 0, 0, 1), ('abpy', 0, 0, 0, 1),
        ('atp1', 3, 1, 0, 'Legendary Mercenary'), ('aub1', 3, 1, 0, tip),
        ('Eev1', 2, 1, 1, 0.0)])


def _soul_binder(recs):
    """A4B0 Soul Binder: a no-target Channel (copied from the codex button A3C1) in the free slot (3,1) of the Soul
    Codex; every level of the codex lists it and shows all its buttons (9 with MapGen's Dragon Form A3F0, which
    dragonform.py hides until she is the Queen of Dragons). sb_code.j hides it until hero level SB_LEVEL."""
    used = {m[4] for i in range(1, 8) for m in recs['A3C%d' % i]['mods'] if m[0] == 'ahky'}
    orders = {m[4] for i in range(1, 8) for m in recs['A3C%d' % i]['mods'] if m[0] == 'Ncl6'}
    assert 'B' not in used and SB_ORDER not in orders, (used, orders)
    tip = ('|cffffcc00Hero level %d, no skill point.|r Breaks the limits of the Soul Codex: every soul Alexstrasza '
           'has awakened is called forth at its current rank and stays bound to her with |cffffcc00no time limit|r '
           '(the limit of 3 souls does not count them). Once bound, every hit she takes is shared evenly between her '
           'and her living bound souls: with 7 souls each of the 8 takes 1/8 of it, with 6 souls 1/7, and so on. '
           'Cast it again to call back the bound souls that have fallen.|n|nCooldown: %d seconds.' % (SB_LEVEL, SB_CD))
    src = {m[0]: m for m in recs['A3C1']['mods'] if m[2] in (0, 1)}

    def f(fid, val):
        m = src[fid]
        return (fid, m[1], m[2], m[3], val)
    w3a.new_ability(recs, SB_ID, 'ANcl', [
        f('anam', 'Soul Binder'), f('ahky', 'B'), f('abpx', 3), f('abpy', 1), f('aher', 0), f('alev', 1),
        f('aart', SB_ICON), f('aani', 'spell'),
        f('atp1', 'Soul Binder [|cffffcc00B|r]'), f('aub1', tip),
        f('amcs', SB_MANA), f('acdn', float(SB_CD)),
        f('Ncl1', 0.0), f('Ncl2', 0), f('Ncl3', 1), f('Ncl4', 0.0), f('Ncl5', 0), f('Ncl6', SB_ORDER)])
    n, most = 0, 8
    for m in recs['A3C0']['mods']:
        if m[0] == 'spb1':
            assert SB_ID not in m[4]
            m[4] = m[4] + ',' + SB_ID
            most = max(most, m[4].count(',') + 1)
            n += 1
    for m in recs['A3C0']['mods']:
        if m[0] in ('spb3', 'spb4'):
            m[4] = max(m[4], most)
    assert n >= TOP, n


def soul_binder_script(j):
    """script side of Soul Binder: the SB_HT global, sb_code.j in front of AX_Init and SB_Init() at its end
    (6v6 maps through patch_map.patch_script, TestSandbox through lv_sandbox.py); '\\n' line endings"""
    n = chr(10)

    def sub1(s, old, new):
        assert s.count(old) == 1, ('sb anchor', s.count(old), old[:80])
        return s.replace(old, new, 1)
    assert 'function SB_Init' not in j, 'already patched'
    code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sb_code.j'), encoding='utf-8').read()
    code = code.replace('@SB_LEVEL@', '%d' % SB_LEVEL)
    assert '@' not in code
    j = sub1(j, n + 'endglobals' + n, n + 'hashtable SB_HT = null' + n + 'endglobals' + n)
    j = sub1(j, n + 'function AX_Init takes nothing returns nothing' + n,
             n + code.replace('\r\n', n) + n + 'function AX_Init takes nothing returns nothing' + n)
    return sub1(j, '    call TriggerAddAction(t, function AX_OnSpell)' + n,
                '    call TriggerAddAction(t, function AX_OnSpell)' + n + '    call SB_Init()' + n)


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
    _racial(recs)
    _soul_binder(recs)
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
