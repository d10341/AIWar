"""The buttons of the sixteen skills of the Highborne heroes (user 2026-12-30: like the skill buttons of the original game's heroes;
the pictures were approved the same day).

Each picture is painted from the models, seals and lights of its own spell (tools and sources: AIWarDebug\\hb_design) and kept, 56 x 56,
in assets\\highborne_icons. Here they get what the game's own buttons have:
  * all of them the metal frame of the BTN pictures (vd_icon.frame: measured from the game's)
  * the four that work by themselves also a PASBTN picture without a frame, fading into black: the command card shows a passive skill so,
    and only the learn menu shows it framed. FADE is measured from eighteen skills the game has both pictures of
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, 'assets', 'highborne_icons')
NAMES = ('arrest', 'round', 'mark', 'patrol', 'favour', 'mirror', 'splendour', 'hall', 'wave', 'spring', 'felo', 'sun', 'ley', 'hundred', 'spell', 'eternity')
PASSIVE = ('mark', 'splendour', 'felo', 'spell')
FADE = (0, 0, 0, .02, .10, .19, .34, .52, .72, .83, .92, .97)       # how much is left 0, 1, 2 ... pixels from the edge, for each of the two axes


def files():
    return [os.path.join(DIR, n + '.png') for n in NAMES]


def _picture(name):
    import vd_icon
    Image = vd_icon._pil()[0]
    im = Image.open(os.path.join(DIR, name + '.png')).convert('RGB')
    assert im.size == (56, 56), name
    b = Image.new('RGB', (64, 64))
    b.paste(im, (4, 4))
    return b


def framed(name):
    import vd_icon
    b = _picture(name)
    for p, c in vd_icon.frame().items():
        b.putpixel(p, c)
    return b


def bare(name):
    b = _picture(name)
    px = b.load()
    k = [FADE[min(i, 63 - i)] if min(i, 63 - i) < len(FADE) else 1.0 for i in range(64)]
    for y in range(64):
        for x in range(64):
            px[x, y] = tuple(int(v * k[x] * k[y] + .5) for v in px[x, y])
    return b
