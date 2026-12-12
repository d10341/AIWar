"""BZ: the 16 altar heroes and the 8 tavern heroes raised to the level of the custom heroes, armies and creeps made
stronger (2026-12-12, user: 'raise the altar and tavern heroes to the same level, and make the soldiers stronger too -
nobody plays soldiers now'; chosen: stats + spells + an innate of their own, the solo-hero band, soldiers stats only,
for trained units and creeps).

apply(w3a, w3h) -> (w3a, w3h)        inject(script) -> script        (code: bz_code.j, globals: bz_globals.j)

Everything works at run time, so no Blizzard default number is needed here (this machine has no game data):
  * heroes (not illusions): main attribute +MAIN_B and the others +OTHER_B at once, +MAIN_G / +OTHER_G per level after,
    +ARMOR armor (A6Z0), an innate of their own (A6H0..A6HN, command card slot (2,1));
  * their spells: ss_code.j sets damage / healing fields to Blizzard's number x SPELL_F[ability] + C_NORMAL (ultimate:
    C_ULT) x main attribute - the other heroes keep x1 and +1 / +2 x main; a line under each tooltip says so;
  * their summons (and what those summon): x SU_HP life, x SU_DMG damage;
  * armies: units trained or bought by a player (not workers, heroes or summons) and the creeps on the map at the start:
    x AR_HP life, x AR_DMG damage (again if the unit changes form);
  * tavern heroes get the food bonus of the altar heroes' Racial Hero as 'Legendary Mercenary' (A4R1, lv_data.py).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import w3a
import w3o

G = '|cff40ff40%s|r'
Y = '|cffffcc00%s|r'
BTN = 'ReplaceableTextures\\CommandButtons\\BTN%s.blp'
PAS = 'ReplaceableTextures\\PassiveButtons\\PASBTN%s.blp'

# --------------------------------------------------------------------------- numbers
MAIN_B, OTHER_B, MAIN_G, OTHER_G, ARMOR = 5, 2, 0.6, 0.3, 2
C_NORMAL, C_ULT = 1.5, 3.0
SU_HP, SU_DMG = 2.0, 2.0
AR_HP, AR_DMG = 2.0, 1.5
SLOW1, SLOW2 = 0.30, 0.50          # A6Z1: movement; attack speed half of it

# Blizzard's number x this, by spell (level 3 lands near 550-600 for a nuke, like the solo heroes)
SPELL_F = {
    'AHhb': 1.0, 'AHbz': 1.5, 'AHtb': 1.6, 'AHtc': 3.5, 'AHbh': 2.0, 'AHav': 2.0, 'AHfs': 2.0,
    'AOwk': 2.5, 'AOww': 1.5, 'AOcl': 2.2, 'AOsh': 2.6, 'AOws': 3.0, 'AOhw': 1.6,
    'AUdc': 1.8, 'AUfn': 2.0, 'AUcs': 2.7, 'AUin': 4.0, 'AUim': 2.7,
    'AEmb': 3.0, 'AEim': 2.5, 'AEme': 2.0, 'AEer': 2.0, 'AEtq': 2.0, 'AHfa': 2.0, 'AEsf': 1.6, 'AEfk': 2.8,
    'AEsh': 2.2,
    'ANab': 2.0, 'ANcs': 2.0, 'ANso': 2.0, 'ANvc': 2.0, 'ANic': 2.0, 'ANfl': 2.2, 'ANba': 2.5, 'ANdr': 2.0,
    'ANbf': 2.7, 'ANrf': 2.0, 'ANdo': 2.0, 'ANst': 2.0,
    'ANc1': 2.0, 'ANc2': 2.0, 'ANc3': 2.0,       # Cluster Rockets after Engineering Upgrade
}

# the other forms of a hero (the innate, the spell multipliers and the bonuses follow the unit into them) and the spells
# a hero gets in place of its own (the Tinker's Engineering Upgrade swaps three of them, level by level). Ids from the
# 1.31 object data (Edmm is also in common.ai); an id the game does not have is simply never met.
FORMS = {'Edem': ('Edmm',), 'Nalc': ('Nalm', 'Nal2', 'Nal3'), 'Ntin': ('Nrob',)}
MORE_SPELLS = {'Ntin': ('ANs1', 'ANs2', 'ANs3', 'ANc1', 'ANc2', 'ANc3', 'ANg1', 'ANg2', 'ANg3')}

N = dict(
    PA_PART=0.5, PA_R=300.0,
    AM_REFUND=0.25, AM_AMP=0.20,
    MK_N=4, MK_D=50.0, MK_K=0.8, MK_R=250.0,
    BL_BURN=0.20,
    WB_N=4, WB_D=40.0, WB_K=1.0, WB_LEN=700.0,
    FS_T=6.0, FS_D=60.0, FS_K=1.0, FS_R=800.0, FS_J=500.0,
    TC_DR=0.15, TC_N=5, TC_D=50.0, TC_K=0.6, TC_R=250.0,
    SH_T=6.0, SH_HEAL=60.0, SH_HK=1.5, SH_DMG=60.0, SH_DK=1.0, SH_R=700.0,
    DK_N=4, DK_D=40.0, DK_K=0.8,
    LI_DUR=3.0, LI_AMP=0.20,
    DL_DAY=0.15, DL_NIGHT=0.25,
    CL_DR=0.20, CL_N=5, CL_D=40.0, CL_K=0.8,
    DH_N=3, DH_R=200.0, DH_SPLASH=0.5,
    KG_T=5.0, KG_D=30.0, KG_K=0.5, KG_R=600.0,
    PM_N=4, PM_D=40.0, PM_K=1.0, PM_R=200.0, PM_SPLASH=0.5,
    WD_N=3, WD_T=6.0, WD_K=0.6, WD_AS=0.50,
    AL_REG=0.01, AL_LOW=0.03, AL_AT=0.4,
    TK_T=5.0, TK_AS=0.40, TK_MS=80,
    FL_BURN=0.25, FI_D=10.0, FI_K=0.2, FI_R=250.0,
    NG_N=4, NG_D=40.0, NG_K=0.8, NG_R=250.0,
    DR_N=4, DR_D=40.0, DR_K=1.0, DR_LEN=600.0,
    BR_DR=0.20, BR_DR2=0.35,
    PL_HEAL_H=0.25, PL_HEAL_U=0.02, PL_STR=2, PL_MAX=30, PL_R=900.0,
    BM_AMP=0.20, BM_DR=0.15,
)


def pct(x):
    return G % ('%d%%' % round(x * 100))


def num(x):
    return G % ('%g' % x)


def plus(d, k, attr):
    return G % ('%g + %g x %s' % (d, k, attr))


# --------------------------------------------------------------------------- the heroes
# (unit type, name, main attribute, its four spells, innate id, innate name, icon, innate text)
def _heroes():
    n = N
    return [
        ('Hpal', 'Paladin', 'STR', ('AHhb', 'AHds', 'AHad', 'AHre'), 'A6H0', 'Lightbringer', BTN % 'HolyBolt',
         'Holy Light also reaches every other unit within %s of its target: living allies regain %s of its healing, '
         'undead enemies take that much damage.' % (num(n['PA_R']), pct(n['PA_PART']))),
        ('Hamg', 'Archmage', 'INT', ('AHbz', 'AHwe', 'AHab', 'AHmt'), 'A6H1', 'Arcane Mastery', PAS % 'Brilliance',
         'His spells give back %s of their mana cost. He and his Water Elementals deal %s more damage.'
         % (pct(n['AM_REFUND']), pct(n['AM_AMP']))),
        ('Hmkg', 'Mountain King', 'STR', ('AHtb', 'AHtc', 'AHbh', 'AHav'), 'A6H2', 'Thunderlord', PAS % 'Bash',
         'Every %s attack strikes with thunder: %s damage to the enemies within %s of the target, slowed by %s for 2 '
         'seconds.' % (Y % ('%dth' % n['MK_N']), plus(n['MK_D'], n['MK_K'], 'STR'), num(n['MK_R']), pct(SLOW1))),
        ('Hblm', 'Blood Mage', 'INT', ('AHfs', 'AHbn', 'AHdr', 'AHpx'), 'A6H3', 'Sunfury', PAS % 'Incinerate',
         'Enemies hurt by his spells burn for %s of that damage per second for 3 seconds.' % pct(n['BL_BURN'])),
        ('Obla', 'Blademaster', 'AGI', ('AOwk', 'AOmi', 'AOcr', 'AOww'), 'A6H4', 'Wind Blade', BTN % 'Whirlwind',
         'Every %s attack sends a blade of wind %s long through the target: %s damage to every enemy in its path.'
         % (Y % ('%dth' % n['WB_N']), num(n['WB_LEN']), plus(n['WB_D'], n['WB_K'], 'AGI'))),
        ('Ofar', 'Far Seer', 'INT', ('AOcl', 'AOfs', 'AOsf', 'AOeq'), 'A6H5', 'Storm Caller', BTN % 'ChainLightning',
         'Every %s seconds lightning strikes the nearest enemy he can see within %s: %s damage, then it jumps to 2 '
         'more enemies within %s for half.' % (num(n['FS_T']), num(n['FS_R']), plus(n['FS_D'], n['FS_K'], 'INT'),
                                               num(n['FS_J']))),
        ('Otch', 'Tauren Chieftain', 'STR', ('AOsh', 'AOws', 'AOae', 'AOre'), 'A6H6', 'Earthshaker', BTN % 'WarStomp',
         'He takes %s less damage. Every %s attack shakes the ground: %s damage to the enemies within %s of him, slowed '
         'by %s for 2 seconds.' % (pct(n['TC_DR']), Y % ('%dth' % n['TC_N']), plus(n['TC_D'], n['TC_K'], 'STR'),
                                   num(n['TC_R']), pct(SLOW2))),
        ('Oshd', 'Shadow Hunter', 'AGI', ('AOhw', 'AOhx', 'AOsw', 'AOvd'), 'A6H7', 'Voodoo Spirits',
         BTN % 'HealingWave',
         'Every %s seconds his spirits heal the most hurt ally within %s for %s, and curse the nearest enemy there for '
         '%s damage.' % (num(n['SH_T']), num(n['SH_R']), plus(n['SH_HEAL'], n['SH_HK'], 'AGI'),
                         plus(n['SH_DMG'], n['SH_DK'], 'AGI'))),
        ('Udea', 'Death Knight', 'STR', ('AUdc', 'AUdp', 'AUau', 'AUan'), 'A6H8', 'Unholy Strength',
         PAS % 'UnholyAura',
         'Every %s attack deals %s more damage, and he heals as much.' % (Y % ('%dth' % n['DK_N']),
                                                                         plus(n['DK_D'], n['DK_K'], 'STR'))),
        ('Ulic', 'Lich', 'INT', ('AUfn', 'AUfu', 'AUdr', 'AUdd'), 'A6H9', 'Frozen Heart', PAS % 'FreezingBreath',
         'Enemies hurt by his spells are chilled for %s seconds (%s slower). He deals %s more damage to slowed '
         'enemies.' % (num(n['LI_DUR']), pct(SLOW1), pct(n['LI_AMP']))),
        ('Udre', 'Dreadlord', 'STR', ('AUcs', 'AUsl', 'AUav', 'AUin'), 'A6HA', 'Nathrezim Thirst',
         PAS % 'VampiricAura',
         'He heals for %s of all the damage he deals (%s at night).' % (pct(n['DL_DAY']), pct(n['DL_NIGHT']))),
        ('Ucrl', 'Crypt Lord', 'STR', ('AUim', 'AUts', 'AUcb', 'AUls'), 'A6HB', 'Chitinous Hide', BTN % 'ThornShield',
         'He takes %s less damage from attacks. Every %s attack impales: %s more damage, and the target is slowed by %s '
         'for 2 seconds.' % (pct(n['CL_DR']), Y % ('%dth' % n['CL_N']), plus(n['CL_D'], n['CL_K'], 'STR'),
                             pct(SLOW2))),
        ('Edem', 'Demon Hunter', 'AGI', ('AEmb', 'AEim', 'AEev', 'AEme'), 'A6HC', 'Twin Blades', PAS % 'Evasion',
         'Every %s attack strikes twice: the target takes the hit again, and enemies within %s of it take %s of it.'
         % (Y % ('%drd' % n['DH_N']), num(n['DH_R']), pct(n['DH_SPLASH']))),
        ('Ekee', 'Keeper of the Grove', 'INT', ('AEer', 'AEfn', 'AEah', 'AEtq'), 'A6HD', "Grove's Blessing",
         BTN % 'Tranquility',
         'Every %s seconds he and every hurt ally within %s regain %s life.'
         % (num(n['KG_T']), num(n['KG_R']), plus(n['KG_D'], n['KG_K'], 'INT'))),
        ('Emoo', 'Priestess of the Moon', 'AGI', ('AHfa', 'AEst', 'AEar', 'AEsf'), 'A6HE', 'Lunar Arrow',
         BTN % 'SearingArrows',
         'Every %s attack is a moon arrow: %s more damage, and the target is slowed by %s for 2 seconds. At night it '
         'also splashes %s of the hit on the enemies within %s.' % (Y % ('%dth' % n['PM_N']),
                                                                   plus(n['PM_D'], n['PM_K'], 'AGI'), pct(SLOW2),
                                                                   pct(n['PM_SPLASH']), num(n['PM_R']))),
        ('Ewar', 'Warden', 'AGI', ('AEfk', 'AEbl', 'AEsh', 'AEsv'), 'A6HF', 'Shadow Dance', BTN % 'ShadowStrike',
         'After each of her spells, her next %s attacks within %s seconds are %s faster and deal %s more damage.'
         % (num(n['WD_N']), num(n['WD_T']), pct(n['WD_AS']), G % ('%g x AGI' % n['WD_K']))),
        ('Nalc', 'Alchemist', 'STR', ('ANhs', 'ANab', 'ANcr', 'ANtm'), 'A6HG', "Philosopher's Stone",
         BTN % 'Transmute',
         'He regenerates %s of his maximum life every second, %s while under %s life.'
         % (pct(n['AL_REG']), pct(n['AL_LOW']), pct(n['AL_AT']))),
        ('Ntin', 'Tinker', 'INT', ('ANsy', 'ANcs', 'ANeg', 'ANrg'), 'A6HH', 'Overclock', BTN % 'EngineeringUpgrade',
         'Each of his spells overclocks him for %s seconds: %s faster attacks and %s movement speed. The goblins of '
         'his factory get the summon bonus.' % (num(n['TK_T']), pct(n['TK_AS']), G % ('+%d' % n['TK_MS']))),
        ('Nfir', 'Firelord', 'INT', ('ANso', 'ANlm', 'ANic', 'ANvc'), 'A6HI', 'Living Flame', BTN % 'ImmolationOn',
         'His attacks set the target ablaze: %s of the hit per second for 3 seconds. Enemies within %s of him burn for '
         '%s damage every second.' % (pct(n['FL_BURN']), num(n['FI_R']), plus(n['FI_D'], n['FI_K'], 'INT'))),
        ('Nngs', 'Naga Sea Witch', 'AGI', ('ANfl', 'ANfa', 'ANms', 'ANto'), 'A6HJ', 'Tidewalker', BTN % 'ColdArrowsOn',
         'Every %s attack bursts in a wave: %s damage to the enemies within %s of the target, slowed by %s for 2 '
         'seconds.' % (Y % ('%dth' % n['NG_N']), plus(n['NG_D'], n['NG_K'], 'AGI'), num(n['NG_R']), pct(SLOW1))),
        ('Nbrn', 'Dark Ranger', 'AGI', ('ANsi', 'ANba', 'ANdr', 'ANch'), 'A6HK', 'Piercing Arrow',
         BTN % 'TheBlackArrow',
         'Every %s attack pierces: %s more damage to the target and to every enemy in a line %s behind it.'
         % (Y % ('%dth' % n['DR_N']), plus(n['DR_D'], n['DR_K'], 'AGI'), num(n['DR_LEN']))),
        ('Npbm', 'Pandaren Brewmaster', 'STR', ('ANbf', 'ANdh', 'ANdb', 'ANef'), 'A6HL', 'Iron Belly',
         PAS % 'DrunkenDodge',
         'He takes %s less damage, %s while under half his life.' % (pct(n['BR_DR']), pct(n['BR_DR2']))),
        ('Nplh', 'Pit Lord', 'STR', ('ANrf', 'ANht', 'ANca', 'ANdo'), 'A6HM', 'Lord of Destruction', BTN % 'Doom',
         'An enemy hero that dies within %s of him heals him %s of his life and gives him %s strength for good (at '
         'most %s). Any other enemy that dies there heals him %s.'
         % (num(n['PL_R']), pct(n['PL_HEAL_H']), G % ('+%d' % n['PL_STR']), G % ('+%d' % n['PL_MAX']),
            pct(n['PL_HEAL_U']))),
        ('Nbst', 'Beastmaster', 'STR', ('ANsg', 'ANsq', 'ANsw', 'ANst'), 'A6HN', 'Pack Leader', BTN % 'Stampede',
         'He and his beasts deal %s more damage and take %s less.' % (pct(n['BM_AMP']), pct(n['BM_DR']))),
    ]


HEROES = _heroes()


def unit_types():
    """[(unit type, index)]: the 24 heroes and their other forms"""
    out = []
    for i, h in enumerate(HEROES, 1):
        out += [(t, i) for t in (h[0],) + FORMS.get(h[0], ())]
    return out
ALTAR = [h[0] for h in HEROES[:16]]
TAVERN = [h[0] for h in HEROES[16:]]
assert len(HEROES) == 24 and len(set(h[4] for h in HEROES)) == 24


def champion_line():
    """the line every innate ends with: what the hero got besides it"""
    return ('|n|n|cff99ccffChampion: main attribute %s and the others %s, %s per level more; %s armor; spells x%s-x%s '
            'Blizzard\'s numbers and %s x main attribute (ultimate %s x); summons x%g life and x%g damage.|r'
            % ('+%d' % MAIN_B, '+%d' % OTHER_B, '+%g / +%g' % (MAIN_G, OTHER_G), '+%d' % ARMOR,
               '%g' % min(SPELL_F.values()), '%g' % max(SPELL_F.values()), '+%g' % C_NORMAL, '+%g' % C_ULT,
               SU_HP, SU_DMG))


# --------------------------------------------------------------------------- war3map.w3a / war3map.w3h
def _hidden(recs, oid, base, name, levels, fields):
    mods = [('anam', 3, 0, 0, name), ('alev', 0, 0, 0, levels), ('aher', 0, 0, 0, 0)]
    for fid, typ, ptr, vals in fields:
        mods += [(fid, typ, lv, ptr, vals[lv - 1]) for lv in range(1, levels + 1)]
    w3a.new_ability(recs, oid, base, mods)


def abilities(recs):
    for (uid, hero, main, spells, iid, name, icon, text) in HEROES:
        w3a.new_ability(recs, iid, 'ACev', [
            ('anam', 3, 0, 0, name), ('alev', 0, 0, 0, 1), ('aher', 0, 0, 0, 0),
            ('aart', 3, 0, 0, icon), ('arar', 3, 0, 0, icon), ('abpx', 0, 0, 0, 2), ('abpy', 0, 0, 0, 1),
            ('atp1', 3, 1, 0, name), ('aub1', 3, 1, 0, 'Passive. ' + text + champion_line()), ('Eev1', 2, 1, 1, 0.0)])
    _hidden(recs, 'A6Z0', 'AId1', 'Champion (armor)', 1, [('Idef', 0, 1, [ARMOR])])
    w3a.new_ability(recs, 'A6Z1', 'AOae', [
        ('anam', 3, 0, 0, 'Champion (slow)'), ('alev', 0, 0, 0, 2), ('aher', 0, 0, 0, 0),
        ('abpx', 0, 0, 0, 0), ('abpy', 0, 0, 0, -11), ('aart', 3, 0, 0, BTN % 'Slow'), ('atat', 3, 0, 0, '')]
        + [m for lv, s in ((1, SLOW1), (2, SLOW2)) for m in (
            ('Oae1', 2, lv, 1, -s), ('Oae2', 2, lv, 2, -s / 2.0), ('aare', 2, lv, 0, 10.0),
            ('atar', 3, lv, 0, 'air,ground,self,vulnerable,invulnerable'), ('abuf', 3, lv, 0, 'B6Z1'))])
    # one level each: a change of level does not always reach an item ability's bonus
    _hidden(recs, 'A6Z2', 'AIsx', 'Champion (Overclock)', 1, [('Isx1', 2, 1, [N['TK_AS']])])
    _hidden(recs, 'A6Z4', 'AIsx', 'Champion (Shadow Dance)', 1, [('Isx1', 2, 1, [N['WD_AS']])])
    _hidden(recs, 'A6Z3', 'AIms', 'Champion (movement speed)', 1, [('Imvb', 0, 1, [N['TK_MS']])])


def buffs(recs):
    w3o.new_object(recs, 'B6Z1', 'BOae', [
        ('fnam', 3, 'Slowed'), ('ftip', 3, 'Slowed'),
        ('fube', 3, 'This unit is slowed; it moves and attacks more slowly.'),
        ('fart', 3, BTN % 'Slow'), ('ftat', 3, 'Abilities\\Spells\\Human\\slow\\slowtarget.mdl'),
        ('fta0', 3, 'origin')])


# --------------------------------------------------------------------------- the script
def jass_data():
    L = ['function BZ_Data takes nothing returns nothing\n']
    for i, (uid, hero, main, spells, iid, name, icon, text) in enumerate(HEROES, 1):
        for t in (uid,) + FORMS.get(uid, ()):
            L.append("    call SaveInteger(BZ_HT, '%s', 0, %d)\n" % (t, i))
        for sp in spells + MORE_SPELLS.get(uid, ()):
            L.append("    call SaveInteger(BZ_HT, '%s', 1, %d)\n" % (sp, i))
        L.append("    call SaveInteger(BZ_HT, %d, 2, '%s')\n" % (i, iid))
    L.append('endfunction\n\n')
    return ''.join(L)


def _fmt(v):
    return '%d' % v if isinstance(v, int) else '%.3f' % v


def jass():
    s = open(os.path.join(HERE, 'bz_code.j'), encoding='utf-8').read()
    rep = dict((k, _fmt(v)) for k, v in N.items())
    rep.update(DATA=jass_data(), MAIN_B='%d' % MAIN_B, OTHER_B='%d' % OTHER_B, MAIN_G='%.3f' % MAIN_G,
               OTHER_G='%.3f' % OTHER_G, ARMOR='%d' % ARMOR, SU_HP='%.3f' % SU_HP, SU_DMG='%.3f' % SU_DMG,
               AR_HP='%.3f' % AR_HP, AR_DMG='%.3f' % AR_DMG, SLOW1='%d' % round(SLOW1 * 100),
               SLOW2='%d' % round(SLOW2 * 100))
    # the longest names first, so FS_D does not eat into FS_DMG and the like
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace('@%s@' % k, rep[k])
    assert '@' not in s, s[max(0, s.index('@') - 60):s.index('@') + 60]
    return s


def inject(script):
    """globals, code and ExecuteFunc("BZ_Init"); goes after the Kyrestia / Xavius block (it uses KX_BurnAdd, KX_Busy).
    The script must use '\\n' line endings."""
    def sub1(s, old, new):
        assert s.count(old) == 1, ('bz anchor', s.count(old), old[:60])
        return s.replace(old, new, 1)
    assert 'function BZ_Init' not in script, 'already patched'
    assert 'function KX_BurnAdd' in script, 'the KX block must be in first'
    glob = open(os.path.join(HERE, 'bz_globals.j'), encoding='utf-8').read()
    script = sub1(script, '\nendglobals\n', '\n' + glob + 'endglobals\n')
    script = sub1(script, '\nfunction VR_Init takes nothing returns nothing\n',
                  '\n' + jass() + '\nfunction VR_Init takes nothing returns nothing\n')
    # a thread of its own: main() runs some 40 inits in one thread, the creep scan must not use up its operation limit
    return sub1(script, '    call KX_Init()\n', '    call KX_Init()\n    call ExecuteFunc("BZ_Init")\n')


def apply(w3a_bytes, w3h_bytes):
    ab = w3a.parse(w3a_bytes)
    abilities(ab)
    hr = w3o.parse(w3h_bytes)
    buffs(hr)
    return w3a.write(ab), w3o.write(hr)


if __name__ == '__main__':
    from mpq import MPQ
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(HERE), 'backup_before_aiw', '(12)GreatRiver_6v6_AI.w3x')
    m = MPQ(src)
    a, h = apply(m.read('war3map.w3a'), m.read('war3map.w3h'))
    print('w3a %d  w3h %d' % (len(a), len(h)))
    print(jass()[:300])
