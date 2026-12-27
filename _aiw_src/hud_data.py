"""The console of every race (2026-12-27, user: "dung lai HUD cho tat ca cac toc"): Human, Orc, Undead, Night Elf, the Void,
the Highborne, the Naga, the Nerubians and the High Elves each see a console of their own.

How it works in 1.31 (the way of Tasyen's CustomConsoleUI, Hive Workshop):
  * the game's four consoles are empty pictures in the map (STOCK), so whichever the lobby race asks for, nothing shows;
  * HUD.fdf has the same pieces again as frames with names, hud_code.j makes them and each machine puts the pictures of its
    player's race in (BlzFrameSetTexture); the cover of the bag is a frame of its own above the slots;
  * the lid of a slot a unit does not have, and the faces of the four buttons on top, are the same for all races: the game
    offers no way to change them for one player.
The mouse cursor, the idle worker's button and the menus stay those of the lobby race for the same reason.

The pictures are made by hud_art.py (the C# program in hud\\) and kept in assets\\hud. patch_map.py and rc_sandbox.py call
files() and inject(); tight.py leaves the pictures alone (they are packed as small as they should be)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, 'assets', 'hud')
DIR = 'war3mapImported\\HUD\\'
RACES = ('Human', 'Orc', 'Undead', 'NightElf', 'Void', 'Highborne', 'Naga', 'Nerubian', 'HighElf')        # 1..9 in hud_code.j
PIECES = ('01', '02', '03', '04', '05', '06', 'Clock', 'Cover')                                           # 1..8
FDF, TOC = 'war3mapImported\\HUD.fdf', 'war3mapImported\\HUD.toc'

# where a piece lies: (name, piece, first and last point of the piece's picture it shows, corner of the screen's 4:3 part it
# hangs on, how far from it), in points of 2000 a unit. The game's own ConsoleUI.fdf has these numbers for 01 to 04; its side panels 05 and
# 06 end 512 points out, which leaves a gap on screens wider than 16:9, so ours repeat every 256 points up to 21:9 and beyond
ROW = [('5', 5, 224, 512, 'LEFT', -288), ('5b', 5, 224, 480, 'LEFT', -544), ('5c', 5, 224, 480, 'LEFT', -800),
       ('1', 1, 0, 512, 'LEFT', 0), ('2', 2, 0, 512, 'LEFT', 512), ('3', 3, 0, 512, 'RIGHT', -64), ('4', 4, 0, 64, 'RIGHT', 0),
       ('6', 6, 0, 288, 'RIGHT', 288), ('6b', 6, 32, 288, 'RIGHT', 544), ('6c', 6, 32, 288, 'RIGHT', 800)]
# the strip on top: the clock hangs in the middle, so piece 02 is two short parts beside it
TOP = ROW[:4] + [('2L', 2, 0, 174, 'LEFT', 512), ('2R', 2, 406, 512, 'RIGHT', -576)] + ROW[5:]
WIDTH = {4: 64}

STOCK = ['UI\\Console\\%s\\%sUITile%s.blp' % (r, r, n) for r in ('Human', 'Orc', 'Undead', 'NightElf')
         for n in ('01', '02', '03', '04', '05', '06', '-TimeIndicatorFrame', '-InventoryCover')]
LIDS = ['UI\\Widgets\\Console\\%s\\%s-inventory-slotfiller.blp' % (r, r.lower()) for r in ('Human', 'Orc', 'Undead', 'NightElf')]
LIDS += ['ReplaceableTextures\\CommandButtonsDisabled\\DIS%s-inventory-slotfiller.blp' % r for r in ('human', 'orc', 'undead', 'nightelf')]
FACES = ['UI\\Widgets\\Console\\%s\\%s-console-buttonstates2.blp' % (r, r.lower()) for r in ('Human', 'Orc', 'Undead', 'NightElf')]


def _num(v):
    s = ('%.8f' % v).rstrip('0')
    return s + '0' if s.endswith('.') else s


def frames():
    """[(name of the frame, piece, its lines in the FDF)]"""
    out = [('AIWarHUDClock', 7, ['File "ConsoleTexture01",', 'Width 0.128,', 'Height 0.064,', 'AlphaMode "ALPHAKEY",', 'Anchor TOP,0.0,0.0,'])]
    for where, row, high, v in (('T', TOP, 64, (0, 64)), ('B', ROW, 352, (160, 512))):
        for name, piece, a, b, side, x in row:
            w = float(WIDTH.get(piece, 512))
            out.append(('AIWarHUD%s%s' % (name, where), piece, [
                'File "ConsoleTexture0%d",' % piece, 'Width %s,' % _num((b - a) / 2000.0), 'Height %s,' % _num(high / 2000.0),
                'TexCoord %s,%s,%s,%s,' % tuple(_num(q) for q in (a / w, b / w, v[0] / 512.0, v[1] / 512.0)), 'AlphaMode "ALPHAKEY",',
                'Anchor %s%s,%s,0.0,' % ('TOP' if where == 'T' else 'BOTTOM', side, _num(x / 2000.0))]))
    assert len(set(f[0] for f in out)) == len(out)
    return out


def fdf():
    s = ['// The console of every race: made by hud_data.py. The pictures are set by the script (hud_code.j).', '',
         'Frame "SIMPLEFRAME" "AIWarHUD" {', '    DecorateFileNames,', '    Layer "BACKGROUND" {']
    for name, _, lines in frames():
        s += ['        Texture "%s" {' % name] + ['            ' + x for x in lines] + ['        }']
    s += ['    }', '}', '', '// the cover of the bag, above the slots; the script gives it its place',
          'Frame "SIMPLEFRAME" "AIWarHUDLid" {', '    Layer "BACKGROUND" {', '        Texture "AIWarHUDLidArt" {}', '    }', '}', '']
    return '\r\n'.join(s).encode('ascii')


def files():
    """{path in the map: bytes}"""
    rd = lambda n: open(os.path.join(ART, n + '.blp'), 'rb').read()
    out = {DIR + r + n + '.blp': rd(r + n) for r in RACES for n in PIECES}
    empty, lid, face = rd('Blank'), rd('Slot'), rd('Buttons')
    out.update({n: empty for n in STOCK})
    out.update({n: lid for n in LIDS})
    out.update({n: face for n in FACES})
    out[FDF] = fdf()
    out[TOC] = (FDF + '\r\n').encode('ascii')
    return out


def globals_(indent=''):
    return ''.join(indent + x + '\n' for x in open(os.path.join(HERE, 'hud_globals.j'), encoding='utf-8').read().split('\n')
                   if x.strip() and not x.startswith('//'))


def code():
    rows = []
    for i, r in enumerate(RACES):
        for k, n in enumerate(PIECES):
            rows.append('    set HU_Path[%d] = "%s"' % (10 * (i + 1) + k + 1, (DIR + r + n + '.blp').replace('\\', '\\\\')))
    for i, (name, piece, _) in enumerate(frames()):
        rows += ['    set HU_Name[%d] = "%s"' % (i, name), '    set HU_Piece[%d] = %d' % (i, piece)]
    s = open(os.path.join(HERE, 'hud_code.j'), encoding='utf-8').read().replace('\r\n', '\n')
    assert s.count('//@@HUD_PIECES@@\n') == 1
    return s.replace('//@@HUD_PIECES@@\n', '\n'.join(rows) + '\n')


def inject(j):
    """the script with the consoles; after the five races, whose arrays tell who plays them. Works on both kinds of maps: the
    6v6 maps (globals at the start of a line) and the sandbox (indented)"""
    import re
    nl = '\r\n' if '\r\n' in j[:5000] else '\n'
    j = j.replace('\r\n', '\n')
    assert 'function HU_Init' not in j, 'the script has the consoles already'
    for x in ('VD_Is', 'HB_Is', 'NG_Is', 'NB_Is', 'HE_Is'):
        assert re.search(r'^\s*boolean array %s\b' % x, j, re.M), x
    e = re.search(r'^endglobals[ \t]*$', j, re.M)
    j = j[:e.start()] + globals_('    ') + j[e.start():]
    main = 'function main takes nothing returns nothing\n'
    assert j.count('\n' + main) == 1
    j = j.replace('\n' + main, '\n' + code() + '\n' + main, 1)
    a = '    call InitBlizzard()\n'
    i = j.index(a, j.index('\n' + main))
    return (j[:i] + a + '    call ExecuteFunc("HU_Init")\n' + j[i + len(a):]).replace('\n', nl)


if __name__ == '__main__':
    print(fdf().decode())
