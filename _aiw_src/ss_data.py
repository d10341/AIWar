r"""SS: hero spells grow with the hero's main attribute (2026-12-03, user: 'every hero's skills, except the custom ones
from the spell packs, must scale with the stats - fixed numbers are too weak').

Every hero ability built on a Blizzard hero spell (the 16 altar heroes, the tavern heroes and the custom heroes that
use Blizzard bases) gets, per hero and per level, its damage / heal field set to

    Blizzard (or object-editor) number + coef x main attribute (STR / AGI / INT with bonuses)

coef = 1 for a normal spell (Q/W/E), 2 for an ultimate (an ability with one level).  Spells that hit many times share
it out: per wave / per second the bonus is coef x main / number of waves (or seconds), so a full cast adds about
coef x main to each target.  Attack modifiers (Searing Arrows, Black Arrow, Bash) add 0.25 / 0.25 / 0.5 x main per hit.
Caps (Carrion Swarm / Breath of Fire max damage, Fan of Knives max, Blizzard / Flame Strike max) grow in proportion.

The fields are set on the hero's own ability (BlzGetUnitAbility + BlzSetAbilityRealLevelField, 1.31 natives) when the
hero learns a skill, when it starts casting and every 2 seconds.  A field whose object-editor value is 0 is never
touched: the custom spells written in JASS keep such fields at 0 and deal their damage in code.
The ability list is read from the finished map's war3map.w3a, so it follows every layer before this one.

Left out (custom spells from the packs, as the user asked): Varian A0V*, Kyrestia A0K*, Magni A0M*, Xal'atath A0X* (her
own INT lines), Lich King A0L*, Zarah'Shar A0Z* (Forbidden Spell Pack), Anayel's Slash Strike A0B1,
Drakuru A0T*, Gathios A0C*, Jan-xi A0W*, Mor'Ladim A0O* and Deathrose A0R* (2026-12-09: drakuru.py / gathios.py /
janxi.py / morladim.py / deathrose.py write their numbers and their tooltips' 'Grows with ...' line themselves),
Ragnok's Death Coil A0G1 (2026-12-08: ragnok.py sets the damage when the coil lands; A0G2 was Taste of Death, now a
Channel), Anya's Multi Shot A0A1 (the pack's idea).

The custom spells written for these maps (not from a pack) get the same rule in their own JASS through SS_Bonus
(MapGen\statbonus.py): Yrel, Malande, Anya's R, Winter Mage's R, Zovaal Unbound, Voidflame, Xavius (kx),
Gul'dan's Fel Flame (gd).
"""
import os, struct

HERE = os.path.dirname(os.path.abspath(__file__))

# custom spells from the packs: never scaled
EXCLUDE_PREFIX = ('A0V', 'A0K', 'A0M', 'A0L', 'A0Z', 'A0X', 'A0T', 'A0C', 'A0W', 'A0O', 'A0R')
EXCLUDE = {'A0B1', 'A0G1', 'A0G2', 'A0A1'}
# ultimates with more than one level: they keep the ultimate's x2 (an ultimate is otherwise an ability with one level).
# Zovaal's Golem of Hate A1Z4 has three since 2026-12-16 (MapGen\zovaal.py)
ULTIMATES = {'A1Z4'}

# kind: (bases, [(slot, field constant, how, arg)])
#   hit  : + coef x main                         tick : + coef x main / n   (arg: number, or 'waves' / 'dur' / 'sf')
#   atk  : + arg x main (per attack)             cap  : x (new / old) of slot 0
KINDS = [
    (('AHtb', 'ANfb'), [(0, 'ABILITY_RLF_DAMAGE_HTB1', 'hit', None)]),
    (('AHtc',), [(0, 'ABILITY_RLF_AOE_DAMAGE', 'hit', None)]),
    (('AHhb',), [(0, 'ABILITY_RLF_AMOUNT_HEALED_DAMAGED_HHB1', 'hit', None)]),
    (('AHbz', 'ANrf'), [(0, 'ABILITY_RLF_DAMAGE_HBZ2', 'tick', 'waves'), (1, 'ABILITY_RLF_MAXIMUM_DAMAGE_PER_WAVE', 'cap', None)]),
    (('AHfs',), [(0, 'ABILITY_RLF_FULL_DAMAGE_DEALT', 'tick', 3), (1, 'ABILITY_RLF_MAXIMUM_DAMAGE_HFS6', 'cap', None)]),
    (('AOcl', 'AOhw', 'ANfl'), [(0, 'ABILITY_RLF_DAMAGE_PER_TARGET_OCL1', 'hit', None)]),
    (('AOsh',), [(0, 'ABILITY_RLF_DAMAGE_OSH1', 'hit', None)]),
    (('AOws',), [(0, 'ABILITY_RLF_DAMAGE_WRS1', 'hit', None)]),
    (('AOww',), [(0, 'ABILITY_RLF_DAMAGE_PER_SECOND_OWW1', 'tick', 'dur')]),
    (('AOwk',), [(0, 'ABILITY_RLF_BACKSTAB_DAMAGE', 'hit', None)]),
    (('AUdc',), [(0, 'ABILITY_RLF_AMOUNT_HEALED_DAMAGED_UDC1', 'hit', None)]),
    (('AUfn',), [(0, 'ABILITY_RLF_AREA_OF_EFFECT_DAMAGE', 'hit', None), (1, 'ABILITY_RLF_SPECIFIC_TARGET_DAMAGE_UFN2', 'hit', None)]),
    (('AUim',), [(0, 'ABILITY_RLF_DAMAGE_DEALT_UIM3', 'hit', None)]),
    (('AUcs', 'ANbf'), [(0, 'ABILITY_RLF_DAMAGE_UCS1', 'hit', None), (1, 'ABILITY_RLF_MAX_DAMAGE_UCS2', 'cap', None)]),
    (('AUin',), [(0, 'ABILITY_RLF_DAMAGE_UIN1', 'hit', None)]),
    (('AEer',), [(0, 'ABILITY_RLF_DAMAGE_PER_SECOND_EER1', 'tick', 'dur')]),
    (('AEtq',), [(0, 'ABILITY_RLF_LIFE_HEALED', 'tick', 'dur')]),
    (('AEim',), [(0, 'ABILITY_RLF_DAMAGE_PER_INTERVAL', 'tick', 10)]),
    (('AEfk',), [(0, 'ABILITY_RLF_DAMAGE_PER_TARGET_EFK1', 'hit', None), (1, 'ABILITY_RLF_MAXIMUM_TOTAL_DAMAGE', 'cap', None)]),
    (('AEsh',), [(0, 'ABILITY_RLF_INITIAL_DAMAGE_ESH5', 'hit', None)]),
    (('AEsf',), [(0, 'ABILITY_RLF_DAMAGE_DEALT_ESF1', 'tick', 'sf')]),
    (('ANfd',), [(0, 'ABILITY_RLF_DAMAGE_NFD3', 'hit', None)]),
    (('ANso',), [(0, 'ABILITY_RLF_DAMAGE_AMOUNT_NSO1', 'hit', None)]),
    (('ANdr',), [(0, 'ABILITY_RLF_HIT_POINTS_DRAINED', 'tick', 'dur')]),
    # ANc1..3: Cluster Rockets after the Tinker's Engineering Upgrade (same fields)
    (('ANcs', 'ANc1', 'ANc2', 'ANc3'), [(0, 'ABILITY_RLF_DAMAGE_AMOUNT_NCS1', 'hit', None),
                                        (1, 'ABILITY_RLF_MAX_DAMAGE_NCS4', 'cap', None)]),
    (('AHfa',), [(0, 'ABILITY_RLF_DAMAGE_BONUS_HFA1', 'atk', 0.25)]),
    (('ANba',), [(0, 'ABILITY_RLF_DAMAGE_BONUS_NBA1', 'atk', 0.25)]),
    (('AHbh',), [(0, 'ABILITY_RLF_DAMAGE_BONUS_HBH3', 'atk', 0.5)]),
    # 2026-12-12 (bz_data.py): spells of the altar / tavern heroes that only take their multiplier ('mul', no
    # main-attribute part) or that were not scaled before
    (('AEmb',), [(0, 'ABILITY_RLF_MAX_MANA_DRAINED', 'hit', None)]),
    (('ANab',), [(0, 'ABILITY_RLF_PRIMARY_DAMAGE', 'hit', None), (1, 'ABILITY_RLF_SECONDARY_DAMAGE', 'mul', None)]),
    (('ANdo',), [(0, 'ABILITY_RLF_DAMAGE_PER_SECOND_NDO1', 'mul', None)]),
    (('ANst',), [(0, 'ABILITY_RLF_DAMAGE_AMOUNT_NST3', 'mul', None)]),
    (('ANvc',), [(0, 'ABILITY_RLF_FULL_DAMAGE_AMOUNT_NVC5', 'mul', None)]),
    (('ANic',), [(0, 'ABILITY_RLF_DEATH_DAMAGE_FULL_AMOUNT', 'mul', None)]),
    (('AHav',), [(0, 'ABILITY_RLF_HIT_POINT_BONUS', 'mul', None), (1, 'ABILITY_RLF_DAMAGE_BONUS_HAV3', 'mul', None),
                 (2, 'ABILITY_RLF_DEFENSE_BONUS_HAV1', 'mul', None)]),
    (('AEme',), [(0, 'ABILITY_RLF_ALTERNATE_FORM_HIT_POINT_BONUS', 'mul', None)]),
]
BASES = {b: k for k, (bs, _) in enumerate(KINDS) for b in bs}
# scaled in their own JASS on a base not in KINDS: they only get the tooltip line
# (Voidflame Q/W/E/R, Anya's R, Xavius's R, Yrel's Valor, Varian Q/E/R)
TIP_ONLY = ['A0A4', 'A0A1', 'A0A3', 'A0H4', 'A0J9',
            'A0V1', 'A0V3', 'A0V4']   # Varian: pack spells, but the user asked for him too (2026-12-03)


def _records(d):
    """{id: (base, {field: value})} from a war3map.w3a (both tables)"""
    pos = 4
    out = {}
    for table in range(2):
        n = struct.unpack_from('<I', d, pos)[0]
        pos += 4
        for _ in range(n):
            orig, new = d[pos:pos + 4].decode('latin-1'), d[pos + 4:pos + 8]
            nm = struct.unpack_from('<I', d, pos + 8)[0]
            pos += 12
            oid = new.decode('latin-1') if new != b'\0\0\0\0' else orig
            fl = {}
            for _ in range(nm):
                fid = d[pos:pos + 4].decode('latin-1')
                t = struct.unpack_from('<I', d, pos + 4)[0]
                pos += 16
                if t == 3:
                    e = d.index(b'\0', pos)
                    v = d[pos:e]
                    pos = e + 1
                else:
                    v = struct.unpack_from('<i', d, pos)[0]
                    pos += 4
                pos += 4
                fl[fid] = v
            out[oid] = (orig, fl)
    assert pos == len(d)
    return out


def abilities(w3a):
    """[(ability id, kind)]: every Blizzard hero spell base we scale, plus every custom hero ability built on one"""
    recs = _records(w3a)
    out = {b: k for b, k in BASES.items()}
    for aid, (base, fl) in recs.items():
        if aid == base or base not in BASES:
            continue
        if aid in EXCLUDE or aid.startswith(EXCLUDE_PREFIX):
            continue
        if fl.get('aher', 1) == 0:
            continue                     # a unit / dummy ability on a hero base
        out[aid] = BASES[base]
    for aid in list(out):
        if aid in EXCLUDE or aid.startswith(EXCLUDE_PREFIX):
            del out[aid]
    # custom spells scaled in their own JASS (SS_Bonus) on a base we do not scale: tooltip line only (kind -1)
    for aid in TIP_ONLY:
        if aid in recs and aid not in out:
            out[aid] = -1
    return sorted(out.items())


def _kind_code():
    """SS_Kind body: one branch per kind"""
    lines = []
    for k, (bases, fields) in enumerate(KINDS):
        lines.append('    %s k == %d then' % ('if' if k == 0 else 'elseif', k))
        for slot, const, how, arg in fields:
            if how == 'hit':
                lines.append('        set r = SS_Set(ab, id, lv, %d, %s, c * m)' % (slot, const))
            elif how == 'atk':
                lines.append('        call SS_Set(ab, id, lv, %d, %s, %s * m)' % (slot, const, repr(float(arg))))
            elif how == 'tick':
                if arg == 'waves':
                    n = 'I2R(IMaxBJ(BlzGetAbilityIntegerLevelField(ab, ABILITY_ILF_NUMBER_OF_WAVES, lv - 1), 1))'
                elif arg == 'dur':
                    n = 'RMaxBJ(BlzGetAbilityRealLevelField(ab, ABILITY_RLF_DURATION_NORMAL, lv - 1), 1.0)'
                elif arg == 'sf':
                    n = ('RMaxBJ(BlzGetAbilityRealLevelField(ab, ABILITY_RLF_DURATION_NORMAL, lv - 1) / '
                         'RMaxBJ(BlzGetAbilityRealLevelField(ab, ABILITY_RLF_DAMAGE_INTERVAL_ESF2, lv - 1), 0.1), 1.0)')
                else:
                    n = repr(float(arg))
                lines.append('        set r = SS_Set(ab, id, lv, %d, %s, c * m / %s)' % (slot, const, n))
            elif how == 'cap':
                lines.append('        call SS_Cap(ab, id, lv, %d, %s, r)' % (slot, const))
            elif how == 'mul':
                lines.append('        call SS_Set(ab, id, lv, %d, %s, 0.0)' % (slot, const))
    lines.append('    endif')
    return '\n'.join(lines) + '\n'


def tip_bz(k, f):
    """the line under a spell of an altar / tavern hero (bz_data.py): Blizzard's numbers x f, and the bigger share of
    the main attribute"""
    import bz_data
    hows = set(how for s, c, how, a in KINDS[k][1])
    atk = [a for s, c, how, a in KINDS[k][1] if how == 'atk']
    s = '|n|n|cff99ccffChampion: the numbers above are x%g' % f
    if atk:
        s += ', and +%g x main attribute (STR / AGI / INT) per hit' % atk[0]
    elif 'tick' in hows:
        s += (', and +%g x main attribute (STR / AGI / INT) per target over the whole spell, spread over its waves '
              '(ultimate: +%g x)' % (bz_data.C_NORMAL, bz_data.C_ULT))
    elif 'hit' in hows:
        s += (', and +%g x main attribute (STR / AGI / INT) per target (ultimate: +%g x)'
              % (bz_data.C_NORMAL, bz_data.C_ULT))
    return s + '.|r'


def tip(k):
    """the line added under the spell's tooltip"""
    if k < 0:
        return '|n|n|cff99ccffGrows with the hero: + main attribute (STR / AGI / INT) per target (ultimate: x2).|r'
    atk = [a for s, c, how, a in KINDS[k][1] if how == 'atk']
    if atk:
        return '|n|n|cff99ccffGrows with the hero: +%g x main attribute (STR / AGI / INT) per hit.|r' % atk[0]
    if any(how == 'tick' for s, c, how, a in KINDS[k][1]):
        return ('|n|n|cff99ccffGrows with the hero: +1 x main attribute (STR / AGI / INT) per target over the whole spell, '
                'spread over its waves (ultimate: +2 x).|r')
    return '|n|n|cff99ccffGrows with the hero: +1 x main attribute (STR / AGI / INT) per target (ultimate: +2 x).|r'


def jass(w3a):
    import bz_data
    abil = abilities(w3a)
    data = ['function SS_Data takes nothing returns nothing']
    for i, (aid, k) in enumerate(abil):
        f = bz_data.SPELL_F.get(aid, 1.0)
        if aid in bz_data.SPELL_F:
            t = tip_bz(k, f)
        elif k >= 0 and all(how == 'mul' for s, c, how, a in KINDS[k][1]):
            t = ''                       # a multiplier only: nothing to say for the other heroes
        else:
            t = tip(k)
        data.append("    set SS_Id[%d] = '%s'" % (i, aid))
        data.append('    set SS_K[%d] = %d' % (i, k))
        data.append('    set SS_F[%d] = %.3f' % (i, f))
        data.append('    set SS_Tip[%d] = "%s"' % (i, t))
        if aid in ULTIMATES:
            data.append('    set SS_Ult[%d] = true' % i)
    data.append('    set SS_N = %d' % len(abil))
    data.append('endfunction\n')
    # the altar and tavern heroes, whose spells take the multipliers above
    data.append('function SS_Bz takes integer t returns boolean')
    ids = [u for u, i in bz_data.unit_types()]       # their other forms too (Metamorphosis...)
    for k in range(0, len(ids), 6):
        part = ' or '.join("t == '%s'" % x for x in ids[k:k + 6])
        data.append('    if %s then\n        return true\n    endif' % part)
    data.append('    return false\nendfunction\n')
    code = open(os.path.join(HERE, 'ss_code.j'), encoding='utf-8').read()
    code = code.replace('//@@KINDS@@\n', _kind_code())
    code = code.replace('@BZ_C@', '%.3f' % bz_data.C_NORMAL).replace('@BZ_C_ULT@', '%.3f' % bz_data.C_ULT)
    assert '@@' not in code and '@BZ' not in code
    return '\n'.join(data) + '\n' + code, len(abil)


def inject(j, w3a):
    """j: the finished war3map.j text (any newline), w3a: the finished war3map.w3a bytes"""
    nl = '\r\n' if '\r\n' in j else '\n'
    j = j.replace('\r\n', '\n')
    assert 'function SS_Init' not in j, 'already patched'
    glob = open(os.path.join(HERE, 'ss_globals.j'), encoding='utf-8').read()
    code, n = jass(w3a)
    assert j.count('\nendglobals\n') == 1 and j.count('\nfunction main takes nothing returns nothing') == 1
    assert j.count('    call InitBlizzard()\n') == 1
    j = j.replace('\nendglobals\n', '\n' + glob + 'endglobals\n', 1)
    k = j.index('\nfunction main takes nothing returns nothing')
    j = j[:k] + '\n' + code + j[k:]
    j = j.replace('    call InitBlizzard()\n', '    call InitBlizzard()\n    call ExecuteFunc("SS_Init")\n', 1)
    return j.replace('\n', nl), n
