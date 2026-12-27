"""The pictures of the nine consoles (2026-12-27, user: a HUD for every race): drawn by the C# program in hud\\, cut into the
pieces the game lays out (hud_data.py has the layout) and stored in assets\\hud. A map build only reads assets\\hud, so it needs
neither the compiler nor the figures.

usage (from _aiw_src):  python -I hud_art.py [race ...]     every race when none is named
    human orc undead nightelf void highborne naga nerubian highelf common
    common = what all races share: the lid of a bag slot a unit does not have, the faces of the four buttons on top, and the
    empty picture that takes the place of the game's own consoles
Needs the C# compiler every Windows has and the posed figures in AIWarDebug\\hud\\mesh (65 MB, made from models the maps
use; not in the repo). The drawings in one piece go to AIWarDebug\\hud\\art\\<race>_bottom.png, _top.png and _cover.png.

Sizes: 2000 points = 1 unit of the game's interface (a screen is 0.6 high), x from the left edge of its 4:3 part, y up from the
bottom; hud\\hud_plan.cs (Lay) knows where the game puts the minimap, the portrait, the slots and the texts.
"""
import glob, hashlib, os, struct, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(HERE, 'tools'), HERE]
sys.path.append(os.path.join(ROOT, 'MapGen'))
sys.path.append(os.path.join(os.environ.get('APPDATA', ''), 'Python', 'Python%d%d' % sys.version_info[:2], 'site-packages'))

WORK = os.path.join(os.path.dirname(ROOT), 'AIWarDebug', 'hud')
MESH, ART, OUT = os.path.join(WORK, 'mesh'), os.path.join(WORK, 'art'), os.path.join(HERE, 'assets', 'hud')
RACES = {'human': 'Human', 'orc': 'Orc', 'undead': 'Undead', 'nightelf': 'NightElf', 'void': 'Void', 'highborne': 'Highborne',
         'naga': 'Naga', 'nerubian': 'Nerubian', 'highelf': 'HighElf'}
FINE = 3                        # each point is drawn 3 x 3 times
PERIOD = 256                    # the side panels repeat after so many points
# JPEG quality of the finest level, the next, the smaller ones (only screens under 1200 lines see them) and the dB each
# channel (blue, green, red, alpha) may lose against it
QUALITY = (66, 35, 12)
LOSS = ((1.5, .3, .8, 6.0), (2.0, 1.0, 1.5, 6.0))
CLOCK = (800.9, 1154.6, 28.6)   # the game's own sphere of day and night: its middle and how much of it stays open


def tool():
    """hud.exe, built from hud\\*.cs when it is missing or older than they are"""
    src = sorted(glob.glob(os.path.join(HERE, 'hud', '*.cs')))
    h = hashlib.sha1(b''.join(open(p, 'rb').read().replace(b'\r\n', b'\n') for p in src)).hexdigest()[:10]
    exe = os.path.join(ROOT, '_build', 'tools', 'hud_%s.exe' % h)
    if not os.path.isfile(exe):
        os.makedirs(os.path.dirname(exe), exist_ok=True)
        csc = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Microsoft.NET', 'Framework64', 'v4.0.30319', 'csc.exe')
        r = subprocess.run([csc, '/nologo', '/optimize+', '/platform:x64', '/out:' + exe] + src, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stdout)
    return exe


def smooth(im):
    """the colours under the clear parts spread from the edges inwards: they cost next to nothing and no dark rim shows when the
    game mixes neighbours"""
    from PIL import Image, ImageChops
    alpha, rgb, levels = im.getchannel('A'), im.convert('RGB'), [im.convert('RGBa')]
    while max(levels[-1].size) > 1:
        w, h = levels[-1].size
        levels.append(levels[-1].resize((max(1, w // 2), max(1, h // 2)), Image.BOX))
    low = levels[-1]
    for fine in reversed(levels[:-1]):
        up, own = low.resize(fine.size, Image.BILINEAR).split(), fine.split()
        rest = ImageChops.invert(own[3])
        low = Image.merge('RGBa', [ImageChops.add(a, ImageChops.multiply(b, rest)) for a, b in zip(own, up)])
    rgb.paste(low.convert('RGBA').convert('RGB'), (0, 0), alpha.point(lambda v: 255 if v < 8 else 0))
    rgb.putalpha(alpha)
    return rgb


def pieces(race, art=ART):
    """the drawings of a race -> {piece: picture}; the pieces are the six of the game's console, the clock's frame and the
    cover of the bag"""
    from PIL import Image, ImageChops, ImageDraw
    bottom, top, cover = (Image.open(os.path.join(art, '%s_%s.png' % (race, n))).convert('RGBA') for n in ('bottom', 'top', 'cover'))
    out = {}
    for name, x, w in (('01', 0, 512), ('02', 512, 512), ('03', 1024, 512), ('04', 1536, 64), ('05', -512, 512), ('06', 1600, 512)):
        im = Image.new('RGBA', (w, 512), (0, 0, 0, 0))
        im.paste(bottom.crop((x + 512, 0, x + 512 + w, 352)), (0, 160))
        im.paste(top.crop((x + 512, 0, x + 512 + w, 64)), (0, 0))
        for y in (64, 65, 66, 67):                              # the strip's last line again: no seam when the game mixes neighbours
            im.paste(im.crop((0, 63, w, 64)), (0, y))
        # of the side panels one period and a bit is kept, the script's frames repeat it outwards
        if name == '05':
            im.paste((0, 0, 0, 0), (0, 0, 512 - PERIOD - 32 - 4, 512))
        if name == '06':
            im.paste((0, 0, 0, 0), (PERIOD + 32 + 4, 0, 512, 512))
        out[name] = im
    clock = top.crop((672 + 512, 0, 928 + 512, 128))
    hole = Image.new('L', (256 * 8, 128 * 8), 255)
    x, y, r = (CLOCK[0] - 672) * 8, (1200 - CLOCK[1]) * 8, CLOCK[2] * 8
    ImageDraw.Draw(hole).ellipse((x - r, y - r, x + r, y + r), fill=0)
    clock.putalpha(ImageChops.multiply(clock.getchannel('A'), hole.resize((256, 128), Image.BOX)))
    out['Clock'] = clock
    out['Cover'] = Image.new('RGBA', (256, 512), (0, 0, 0, 0))
    out['Cover'].paste(cover, (0, 160))
    return out


def blp(pictures, threads=4, quality=QUALITY, loss=LOSS):
    """{name: picture} -> {name: JPEG BLP with all its levels}"""
    from PIL import Image
    import blpsmall
    import tight
    jobs, at = [], {}
    for name, im in pictures.items():
        im, first = smooth(im), len(jobs)
        while True:
            k = min(len(jobs) - first, 2)
            jobs.append((im, quality[k], loss[min(k, 1)]))
            if max(im.size) == 1:
                break
            half = (max(1, im.size[0] // 2), max(1, im.size[1] // 2))
            small = im.convert('RGB').resize(half, Image.BOX)
            small.putalpha(im.getchannel('A').resize(half, Image.BOX))
            im = small
        at[name] = (first, len(jobs), pictures[name].size)
    made = tight.jpegs([j[0] for j in jobs], [j[1] for j in jobs], [j[2] for j in jobs], threads)
    return {n: blpsmall._join((0, 8, s[0], s[1], 4, 1), *blpsmall._shared(made[a:b])) for n, (a, b, s) in at.items()}


def plain(im):
    """a small picture as a BLP with a palette: every colour as it is (256 at most)"""
    colours = sorted(set(im.convert('RGB').getdata()))
    assert len(colours) <= 256, len(colours)
    at = {c: i for i, c in enumerate(colours)}
    pal = b''.join(struct.pack('<4B', b, g, r, 0) for r, g, b in colours).ljust(1024, b'\0')
    body = bytes(at[c] for c in im.convert('RGB').getdata()) + im.getchannel('A').tobytes()
    w, h = im.size
    return (b'BLP1' + struct.pack('<6I', 1, 8, w, h, 4, 0) + struct.pack('<16I', 156 + 1024, *[0] * 15) + struct.pack('<16I', len(body), *[0] * 15)
            + pal + body)


def shared(art=ART):
    """what every race has: the lid of a missing slot, the faces of the four buttons, the empty picture"""
    from PIL import Image, ImageDraw, ImageFilter
    # the buttons Quests, Menu, Allies and Chat: the sockets are in our strips, so the face is clear; pressed = darker,
    # switched off = darker still, under the mouse = a pale light (added to what is there)
    face = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    for y, a in ((64, 96), (128, 120)):
        big = Image.new('L', (170 * 4, 44 * 4), 0)
        ImageDraw.Draw(big).rounded_rectangle((3 * 4, 3 * 4, 166 * 4, 40 * 4), 5 * 4, fill=a)
        lay = Image.new('RGBA', (170, 44), (0, 0, 0, 0))
        lay.putalpha(big.resize((170, 44), Image.BOX))
        face.paste(lay, (0, y))
    glow = Image.new('L', (170, 44), 0)
    ImageDraw.Draw(glow).ellipse((14, 14, 156, 30), fill=95)
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    face.paste(Image.merge('RGBA', [glow.point(lambda v: v * 88 // 100), glow.point(lambda v: v * 92 // 100), glow, Image.new('L', glow.size, 255)]), (0, 192))
    return {'Slot': blp({'Slot': Image.open(os.path.join(art, 'common_plate.png')).convert('RGBA')}, quality=(85, 60, 40))['Slot'],
            'Buttons': plain(face), 'Blank': plain(Image.new('RGBA', (8, 8), (0, 0, 0, 0)))}


def pack(race):
    if race == 'common':
        made = shared()
    else:
        made = {RACES[race] + n: b for n, b in blp(pieces(race)).items()}
    os.makedirs(OUT, exist_ok=True)
    for n, b in made.items():
        with open(os.path.join(OUT, n + '.blp'), 'wb') as fh:
            fh.write(b)
    return '%-10s %6.1f KB  %s' % (race, sum(map(len, made.values())) / 1000, ' '.join('%s %.0f' % (n[-5:], len(b) / 1000) for n, b in made.items()))


if __name__ == '__main__':
    races = sys.argv[1:] or list(RACES) + ['common']
    assert set(races) <= set(RACES) | {'common'}, races
    os.makedirs(ART, exist_ok=True)
    subprocess.run([tool(), MESH, ART, str(FINE)] + races, check=True)
    with ProcessPoolExecutor(3) as pool:
        for line in pool.map(pack, races):
            print(line, flush=True)
