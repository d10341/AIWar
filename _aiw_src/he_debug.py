"""The High Elves in the war3map.j of the 12-player maps (inject, used by patch_map.build) and the [HIGH ELF TEST] map: a
finished 12-player map - it has every race - with the test commands and log of vd_debug.j (-vgold, -vfast, -vsee, -vlvl N,
-vunit XXXX, -vinfo, -vlog); its commands that show a race (-vall, -varmy and what they play: -vbirth, -vwork, -vdie,
-vdo) show the High Elves here, and -vnight turns day into night and back. It watches the computers like the [AI TEST] map
(ra_debug.py: -vgo, -vai): when no computer has a new race from the lobby, one enemy computer gets the High Elves. Its log
is CustomMapData\\AIWarHighElves\\logN.txt.

usage (from _aiw_src):  python -I he_debug.py [finished map.w3x] [dst.w3x]
To test a change of the race, make the finished map first:  python -I patch_map.py ..\\backup_before_aiw\\<map> <out.w3x>
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
MAPGEN = os.path.join(os.path.dirname(HERE), 'MapGen')
sys.path.append(MAPGEN)
import nb_debug

SRC = nb_debug.SRC
DST = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'AIWarDebug', '(12)GreatRiver_HE1.w3x')
NAME = '[HIGH ELF TEST 1] Great River 6v6'

# what -vall and -varmy show, in rows of five and of four
BUILDINGS = 'hE20 hE21 hE22 hE23 hE24 hE25 hE26 hE27 hE28 hE29 hE30 hE31 hE32 hE34 hE36 hE37 hE18 hE39'.split()
ARMY = ['hE%02d' % i for i in range(1, 16)] + ['hE38', 'hE19'] + ['HZ%02d' % i for i in range(1, 5)]


def inject(j):
    """the script of the High Elves into a map that has the Nerubians (nb_debug.inject)"""
    if 'function HE_Init takes' in j:
        return j
    assert 'function NB_Init takes' in j, 'the High Elves go into a map that has the Nerubians'
    import he_data
    return nb_debug.put_in(j, 'HE', 'NB', he_data.HALLS, he_data.HEROES, nb_debug.rd('he_globals.j'), he_data.code(nb_debug.rd('he_code.j')))


def build(src=SRC, dst=DST):
    return nb_debug.test_map(src, dst, NAME, 'High Elves', 'HE', 5, '50%', BUILDINGS, ARMY,
                             ('-vnight', 'if BZ_Night() then\n    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 6.05)\nelse\n'
                              '    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 18.05)\nendif', 'day or night'))


if __name__ == '__main__':
    args = sys.argv[1:]
    n = build(*args) if args else build()
    print('written %s (%.1f MB)' % (args[1] if len(args) > 1 else DST, n / 1048576.0))
