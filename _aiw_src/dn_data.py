"""Denathrius -> Count of Death: object data (war3map.w3a abilities, war3map.w3u unit text).
apply(w3a_bytes, w3u_bytes) -> (w3a_bytes, w3u_bytes)

Abilities (ids kept so the hero, the AI table and the spell dispatch stay valid):
  A0N1 Grave Call        Q passive  (base ACev at 0% evasion)
  A0N2 Legion of the Dead W passive (base ACev at 0% evasion)
  A0N3 Dominion of Death E passive aura (base ACev at 0% evasion)
  (until 2026-12-12 the three were on AId1, an item ability: learnable, but no icon once learned)
  A0N4 Reap              R target   (base AHtb, storm bolt without damage/missile; effect in JASS)
Dummy item abilities used by the script:
  A0NA attack speed (3 levels)   A0NB damage (3 levels)   A0NC hero damage (40 levels, +level)
  A0NE Remornia (innate icon: cleave + life steal, the script adds it to him)
2026-12-05 (user: Denathrius' skills must feel as strong as the heroes made later): STR 27 +3.2, armor 4 (heroes6),
Remornia, Q every 4 s / more corpses / 900 / stronger and longer skeletons, W +1 and 0.08 x STR, E stronger + life
steal, R 60% / 25% + 3 x STR, 90 s, the reaped rise as skeletons.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import w3a

G = '|cff40ff40%s|r'      # green number
Y = '|cffffcc00%s|r'
R = '|cffff4040%s|r'
ICON = 'ReplaceableTextures\\CommandButtons\\BTN%s.blp'

# raise every RAISE_EVERY seconds, skeletons live SKEL_LIFE seconds (must match dn_code.j)
RAISE_EVERY = 4
SKEL_LIFE = 60
RAISE_R = 900
AURA_DMG = (6, 10, 14)
AURA_AS = (20, 30, 40)
AURA_STEAL = (0.10, 0.15, 0.20)   # E: undead in the aura heal by this part of their attack damage
FIRST = (3, 4, 5)            # first undead gives this much damage, each further one 10% less
CAP = (30, 40, 50)           # limit of the series
# strength scaling (2026-12-03, user: skills must grow with the main attribute; SS_Bonus = k x STR)
Q_DMG, Q_HP = 0.5, 6.0      # every skeleton: + damage, + life
W_STR = 0.08                # added to the first undead's bonus, so the limit grows by 10 x this = 0.5 x STR
W_MAX = 400                 # levels of A0NC (= the most bonus damage); 200 before the Lord of Revendreth (2026-12-09)
E_STR = 0.20                # aura: + damage
E_MAX = 100                 # levels of A0NB (= the most aura damage)
W_AS = 5                    # W: + attack speed % per undead (user 2026-12-03: flat, not from STR)
W_AS_MAX = 80               # levels of A0ND: 80 undead = +400%
S = '|cff99ccff%s|r'         # light blue: the strength part
REM_CLEAVE, REM_R, REM_STEAL = 0.35, 250, 0.15   # Remornia (innate)
REAP_EQ, REAP_HI, REAP_STR, REAP_CD = 0.60, 0.25, 3.0, 90
# Denathrius's level-10 trial (MapGen kaelthas.py, 2026-12-09, hero upgrade batch 6c): Lord of Revendreth
# (KT_Won[player]): every further undead gives KT_DECAY2 less instead of 10% (the limit doubles) and Reap can be cast
# twice per cooldown; the Ember of the Sun King (KT_TROPHY) carried: every skeleton he raises burns, KT_BURN_DMG per
# second within KT_BURN_R.  kaelthas.py has the same numbers (W_DECAY2, BURN_DMG, BURN_R, TROPHY).
KT_DECAY2, KT_TROPHY, KT_BURN_DMG, KT_BURN_R = 0.05, 'I1U1', 20, 200


def jass(code):
    assert AURA_DMG == (6, 10, 14) and FIRST == (3, 4, 5)       # dn_code.j: 2 + 4 x level, 2 + level
    assert [CAP[k] == FIRST[k] * 10 for k in range(3)] == [True] * 3
    for k, v in (('@Q_DMG@', Q_DMG), ('@Q_HP@', Q_HP), ('@W_STR@', W_STR), ('@E_STR@', E_STR)):
        code = code.replace(k, repr(float(v)))
    code = code.replace('@W_AS_MAX@', str(W_AS_MAX)).replace('@W_AS@', str(W_AS))
    code = code.replace('@KT_KEEP@', repr(round(1.0 - KT_DECAY2, 4))).replace('@KT_TROPHY@', KT_TROPHY)
    code = code.replace('@KT_BURN_DMG@', repr(float(KT_BURN_DMG))).replace('@KT_BURN_R@', repr(float(KT_BURN_R)))
    code = code.replace('@W_MAX@', str(W_MAX)).replace('@E_MAX@', str(E_MAX)).replace('@E_BASE@', '2 + 4 * le')
    for k, v in (('@RAISE_EVERY@', RAISE_EVERY), ('@SKEL_LIFE@', SKEL_LIFE), ('@RAISE_R@', RAISE_R),
                 ('@REM_CLEAVE@', REM_CLEAVE), ('@REM_R@', REM_R), ('@REM_STEAL@', REM_STEAL),
                 ('@REAP_EQ@', REAP_EQ), ('@REAP_HI@', REAP_HI), ('@REAP_STR@', REAP_STR)):
        code = code.replace(k, repr(float(v)))
    for k in (1, 2, 3):
        code = code.replace('@STEAL%d@' % k, repr(AURA_STEAL[k - 1]))
    assert '@' not in code.replace('"@"', ''), code[code.index('@') - 40:code.index('@') + 40]
    assert not any(t in code for t in ('@Q_', '@W_', '@E_'))
    return code


def passive(key, name, icon, short, texts, order_xy, hotkey):
    m = []
    m += [['ahky', 3, 0, 0, hotkey], ['arhk', 3, 0, 0, hotkey]]
    m += [['abpx', 0, 0, 0, order_xy], ['abpy', 0, 0, 0, 2], ['arpx', 0, 0, 0, order_xy], ['arpy', 0, 0, 0, 0]]
    m += [['aher', 0, 0, 0, 1], ['arlv', 0, 0, 0, 1], ['alsk', 0, 0, 0, 2]]
    m += [['anam', 3, 0, 0, name], ['alev', 0, 0, 0, 3]]
    m += [['aart', 3, 0, 0, icon], ['arar', 3, 0, 0, icon]]
    m += [['aret', 3, 0, 0, 'Learn %s [%s] - [%s]' % (name, Y % hotkey, Y % 'Level %d')]]
    m += [['arut', 3, 0, 0, short]]
    for lv in (1, 2, 3):
        m += [['atp1', 3, lv, 0, '%s [%s] - [%s]' % (name, Y % hotkey, Y % ('Level %d' % lv))],
              ['aub1', 3, lv, 0, texts[lv - 1]],
              ['Eev1', 2, lv, 1, 0.0]]
    return m


def build_q():
    t = []
    for lv in (1, 2, 3):
        t.append('Passive. Every %s seconds Denathrius raises up to %s %s lying within %d range as Skeleton Warriors. '
                 'They fight for you for %s seconds and count as undead for his other spells. '
                 'Each skeleton gets %s damage and %s life.'
                 % (G % RAISE_EVERY, G % (lv + 1), 'corpses', RAISE_R, G % SKEL_LIFE,
                    S % ('+%g x STR' % Q_DMG), S % ('+%g x STR' % Q_HP)))
    return passive('A0N1', 'Grave Call', ICON % 'AnimateDead',
                   'Denathrius wakes the dead that lie around him.', t, 0, 'Q')


def build_w():
    t = []
    for lv in (1, 2, 3):
        t.append('Passive. Every undead unit you own within 900 range (raised, trained at a barracks or summoned) '
                 'gives Denathrius bonus damage: the first gives %s %s, and every further one gives 10%% less than the one before, '
                 'so the bonus grows towards a limit of %s %s. Without the strength part: 1 unit: %s, 5 units: %s, 10 units: %s. '
                 'Every one of them also makes him attack %s faster.|n|nLord of Revendreth (Kael\'thas\'s trial at '
                 'level 10): every further undead gives only %s less, so the limit doubles.'
                 % (G % ('+%d' % FIRST[lv - 1]), S % ('+%g x STR' % W_STR), G % ('+%d' % CAP[lv - 1]),
                    S % ('+%g x STR' % (10 * W_STR)), G % ('+%d' % FIRST[lv - 1]),
                    G % ('+%d' % round(sum(FIRST[lv - 1] * 0.9 ** k for k in range(5))),),
                    G % ('+%d' % round(sum(FIRST[lv - 1] * 0.9 ** k for k in range(10))),),
                    G % ('+%d%%' % W_AS), G % ('%d%%' % round(KT_DECAY2 * 100))))
    return passive('A0N2', 'Legion of the Dead', ICON % 'DeathPact',
                   'The more undead stand beside him, the harder Denathrius hits.', t, 1, 'W')


def build_e():
    t = []
    for lv in (1, 2, 3):
        t.append('Passive aura. Undead allies within 900 range of Denathrius deal %s %s damage, attack %s faster '
                 'and heal by %s of the damage of their attacks.'
                 % (G % ('+%d' % AURA_DMG[lv - 1]), S % ('+%g x STR' % E_STR), G % ('%d%%' % AURA_AS[lv - 1]),
                    G % ('%d%%' % round(AURA_STEAL[lv - 1] * 100))))
    return passive('A0N3', 'Dominion of Death', ICON % 'UnholyAura',
                   'Undead that fight beside Denathrius are stronger and faster.', t, 2, 'E')


def build_r():
    desc = ('Denathrius reaps the life of a target within 600 range. Compared with his own level: '
            '|n|n%s the target dies instantly.'
            '|n%s he takes %s of its current life %s and adds it to his own.'
            '|n%s he takes %s of its current life %s and adds it to his own.'
            '|n|nA unit that Reap kills rises as a Skeleton Warrior for him.'
            '|n|nLord of Revendreth (Kael\'thas\'s trial at level 10): Reap can be cast twice per cooldown.'
            % (Y % 'Lower level (hero or unit):', Y % 'Equal level:', R % ('%d%%' % round(REAP_EQ * 100)),
               S % ('+ %g x STR' % REAP_STR), Y % 'Higher level:', R % ('%d%%' % round(REAP_HI * 100)),
               S % ('+ %g x STR' % REAP_STR)))
    m = [['ahky', 3, 0, 0, 'R'], ['arhk', 3, 0, 0, 'R'],
         ['abpx', 0, 0, 0, 3], ['abpy', 0, 0, 0, 2], ['arpx', 0, 0, 0, 3], ['arpy', 0, 0, 0, 0],
         ['aher', 0, 0, 0, 1], ['arlv', 0, 0, 0, 6],
         ['anam', 3, 0, 0, 'Reap'], ['alev', 0, 0, 0, 1],
         ['aart', 3, 0, 0, ICON % 'Doom'], ['arar', 3, 0, 0, ICON % 'Doom'],
         ['aret', 3, 0, 0, 'Learn Reap [%s] - [%s]' % (Y % 'R', Y % 'Level %d')],
         ['arut', 3, 0, 0, 'Denathrius reaps the life of his enemy.'],
         ['amat', 3, 0, 0, ''], ['amsp', 0, 0, 0, 5000],
         ['atp1', 3, 1, 0, 'Reap [%s] - [%s]' % (Y % 'R', Y % 'Level 1')],
         ['aub1', 3, 1, 0, desc + '|n|n%s %d seconds.' % (Y % 'Cooldown:', REAP_CD)],
         ['amcs', 0, 1, 0, 175], ['acdn', 2, 1, 0, float(REAP_CD)],
         ['Htb1', 2, 1, 1, 0.0], ['adur', 2, 1, 0, 0.01], ['ahdu', 2, 1, 0, 0.01],
         ['aran', 2, 1, 0, 600.0],
         ['atar', 3, 1, 0, 'enemies,ground,neutral,organic,mechanical,air']]
    return m


def set_ability(recs, oid, base, mods):
    r = recs[oid]
    e = oid.encode('latin-1')
    r['base'] = base
    r['mods'] = [m + [e] for m in mods]


def apply(w3a_bytes, w3u_bytes):
    recs = w3a.parse(w3a_bytes)
    # passives on creep Evasion at 0%, so their icons show once learned (an item-ability base shows none)
    set_ability(recs, 'A0N1', 'ACev', build_q())
    set_ability(recs, 'A0N2', 'ACev', build_w())
    set_ability(recs, 'A0N3', 'ACev', build_e())
    set_ability(recs, 'A0N4', 'AHtb', build_r())
    # dummy item abilities
    w3a.new_ability(recs, 'A0NA', 'AIsx', [['anam', 3, 0, 0, 'Dominion of Death (attack speed)'], ['alev', 0, 0, 0, 3], ['aher', 0, 0, 0, 0]]
                    + [['Isx1', 2, lv, 1, AURA_AS[lv - 1] / 100.0] for lv in (1, 2, 3)])
    w3a.new_ability(recs, 'A0NB', 'AItc', [['anam', 3, 0, 0, 'Dominion of Death (damage)'], ['alev', 0, 0, 0, E_MAX], ['aher', 0, 0, 0, 0]]
                    + [['Iatt', 0, lv, 1, lv] for lv in range(1, E_MAX + 1)])
    w3a.new_ability(recs, 'A0ND', 'AIsx', [['anam', 3, 0, 0, 'Legion of the Dead (attack speed)'], ['alev', 0, 0, 0, W_AS_MAX], ['aher', 0, 0, 0, 0]]
                    + [['Isx1', 2, lv, 1, W_AS * lv / 100.0] for lv in range(1, W_AS_MAX + 1)])
    w3a.new_ability(recs, 'A0NE', 'ACev', [
        ['anam', 3, 0, 0, 'Remornia'], ['alev', 0, 0, 0, 1], ['aher', 0, 0, 0, 0],
        ['aart', 3, 0, 0, ICON % 'ArcaniteMelee'], ['abpx', 0, 0, 0, 1], ['abpy', 0, 0, 0, 1],
        ['atp1', 3, 1, 0, 'Remornia'],
        ['aub1', 3, 1, 0, 'Remornia, the sentient blade of the Sire: Denathrius\' attacks hit enemies within %d of the '
                          'target for %s of the damage, and he heals by %s of the damage of his attacks.'
                          % (REM_R, G % ('%d%%' % round(REM_CLEAVE * 100)), G % ('%d%%' % round(REM_STEAL * 100)))],
        ['Eev1', 2, 1, 1, 0.0]])
    w3a.new_ability(recs, 'A0NC', 'AItc', [['anam', 3, 0, 0, 'Legion of the Dead (damage)'], ['alev', 0, 0, 0, W_MAX], ['aher', 0, 0, 0, 0]]
                    + [['Iatt', 0, lv, 1, lv] for lv in range(1, W_MAX + 1)])
    out_a = w3a.write(recs)

    u = w3u_bytes
    def sub(u, old, new):
        ob, nb = old.encode('utf-8') + b'\0', new.encode('utf-8') + b'\0'
        assert u.count(ob) == 1, ('w3u anchor', old[:40], u.count(ob))
        return u.replace(ob, nb, 1)
    u = sub(u, 'Sire of Revendreth', 'Count of Death')
    u = sub(u, 'Sire Denathrius, lord of the Venthyr. A melee hero who drags his prey to him and feeds on its blood.|n|n'
               'Spells: Night Hunter, Cleansing Pain, Ravage and Hand of Destruction (ultimate).',
            'Denathrius, the Count of Death. A melee hero who raises the fallen from corpses, grows stronger with every undead '
            'at his side, empowers the undead around him and reaps the life of his enemies.|n|n'
            'Spells: Grave Call, Legion of the Dead, Dominion of Death and Reap (ultimate).')
    return out_a, u


if __name__ == '__main__':
    import re
    from mpq import MPQ
    m = MPQ(sys.argv[1])
    a, u = apply(m.read('war3map.w3a'), m.read('war3map.w3u'))
    print(len(a), len(u))
