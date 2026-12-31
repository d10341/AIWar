"""The [VOID + HIGHBORNE TEST] map: a finished 12-player map with the test commands and log of vd_debug.j, the report of the
computers (ra_debug.py: -vgo, -vai; when no computer has a new race from the lobby, the first enemy computer gets the Void, the
second the Highborne) and vh_debug.j, the commands for the rules of 2026-12-27 (beasts that eat and grow, the Well of
Eternity) and the heroes: -vkit, -vheroes (-vjarod, -vvashj, -vdath, -villidan: one of them), -vfoes, -vready, -vfeed, -vstarve, -vwater, -vdry; -valtar shows the Altar of the Queen. Its log is
CustomMapData\\AIWarVH\\logN.txt, with a report of every player each half minute: army, losses, the Well, the stages of the beasts,
what the heroes have cast and the damage they did.
Since 2026-12-27 also the consoles of the nine races: -hud = the next one, -hud naga = that one, -hud show = all nine, -hud own.

usage (from _aiw_src):  python -I vh_debug.py <finished map.w3x> [dst.w3x]
Make the finished map first:  python -I patch_map.py ..\\backup_before_aiw\\<map> <out.w3x>
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(os.path.dirname(HERE), 'MapGen'))
from mpq import MPQ
import mpqwrite
import ra_debug

DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'AIWarDebug', '(12)GreatRiver_VH6.w3x')
NAME = '[HERO TEST 6] Great River 6v6'
GLOBALS = ['integer VH_I = 0', 'integer array VH_LostN', 'integer array VH_LostF', 'integer array VH_WonN', 'integer array VH_WonF',
           'integer array VH_T', 'integer array VH_C', 'group VH_G = CreateGroup()', 'integer array VH_SpI', 'integer array VH_SpC',
           'real array VH_HdS', 'real array VH_HdB', 'string array VH_HudK', 'string array VH_HudS', 'integer array VH_HudT']

sub1 = ra_debug.sub1


def script(j):
    """the script of the test map from that of the finished map"""
    old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
    j = ra_debug.inject(j, 2, 1)
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    code = open(os.path.join(HERE, 'vh_debug.j'), encoding='utf-8').read().replace('\r\n', '\n')
    i = j.index('function main takes nothing returns nothing')
    j = j[:i] + code.replace('\n', nl) + nl + j[i:]
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    j = j[:g.end()] + ''.join('    ' + x + nl for x in GLOBALS) + j[g.end():]
    a = '    call ExecuteFunc("RAD_Init")' + nl
    j = sub1(j, a, a + '    call ExecuteFunc("VH_Init")' + nl)
    j = sub1(j, 'call PreloadGenEnd("AIWarAI\\\\log"', 'call PreloadGenEnd("AIWarVH\\\\log"')
    return sub1(j, 'call SetMapName("%s")' % old, 'call SetMapName("%s")' % NAME), old


def build(src, dst=DST):
    m = MPQ(src)
    j, old = script(m.read('war3map.j').decode('utf-8'))
    assert 'function HB_WellTick takes' in j and 'function VD_Fuse takes' in j and 'function HU_Tick takes' in j, 'the map does not have the new rules'
    w3i = m.read('war3map.w3i')
    assert w3i.count(old.encode() + b'\0') == 1
    w3i = w3i.replace(old.encode() + b'\0', NAME.encode() + b'\0', 1)
    bad = [l for l in j.split('\n') if re.search(r'(?<![\w.])\d+\.?\d*[eE][+-]?\d', l.split('//')[0])]
    if bad:
        raise SystemExit('exponent numbers in the script:\n  ' + '\n  '.join(bad[:10]))
    import jasscheck
    errs = jasscheck.check(j, 'war3map.j', jasscheck.load_env())
    if errs:
        raise SystemExit('JASS errors:\n  ' + '\n  '.join(errs[:30]))
    replace = {'war3map.j': j.encode('utf-8'), 'war3map.w3i': w3i}
    m.f.close()
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(os.path.splitext(dst)[0] + '.j', 'w', encoding='utf-8', newline='') as fh:
        fh.write(j)
    return mpqwrite.build(src, dst, replace)


if __name__ == '__main__':
    n = build(*sys.argv[1:3])
    print('written %s (%.1f MB)' % (sys.argv[2] if len(sys.argv) > 2 else DST, n / 1048576.0))
