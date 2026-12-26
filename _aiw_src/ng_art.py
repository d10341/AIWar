"""The pictures of the Naga buildings (ng_halls.py), in the style of the game's own Naga houses and of the pictures of
Nazjatar and the Eternal Palace: pale sandstone worn by the sea, roofs of teal scallop shells between horns of coral, warm
light behind the windows, nacre and pearls, serpents, tentacles, the eye of Azshara, bronze green with verdigris, wood and
sails of drowned ships. Everything is drawn from plain shapes with Pillow, so a rebuild gives the same pictures.

page(name) -> {archive path: (RGBA image, mask of the used pixels)}; the names of the strips that hb_kit.py asks for are kept,
for the Naga use its plain shapes (ng_kit.py)."""
import math
import random

import forge as F
import hb_art as HA
import hb_energy as HE
import hb_walls as HW
import texatlas as TA
from hb_art import CLOTH, _pil, _ramp, ball, grained, lozenge, lut, ringed, smooth
from hb_warden import _scroll

DIR = 'war3mapImported\\Naga\\'
TRIM = DIR + 'NagaTrim.blp'             # strips that repeat sideways: roof, walls, columns, friezes, skin of serpents ... (clear = team colour)
TRIM_G = DIR + 'NagaTrimGlow.blp'       # what of them shines by itself (added), half as large
WORK = DIR + 'NagaWork.blp'             # single pieces: door, banner, floor, shells, wood, wares (clear = team colour)
WORK_G = DIR + 'NagaWorkGlow.blp'
STONE = DIR + 'NagaStone.blp'           # sandstone masonry with barnacles, repeats both ways
DEEP = DIR + 'NagaDeepstone.blp'        # dark wet blocks, repeat both ways
ROOF = DIR + 'NagaRoof.blp'             # scallop shells as roof tiles, repeat both ways
GORES = DIR + 'NagaGores.blp'           # strips again: roofs of violet and of red shells, a red and a violet serpent's skin, a bar of bronze, corals
GORES_G = DIR + 'NagaGoresGlow.blp'     # its light
LEAF = DIR + 'NagaReef.blp'             # sea fans, kelp, anemones, a net (cut out)
WATER = DIR + 'NagaWater.blp'           # light on shallow water, repeats both ways
GEM = DIR + 'NagaGem.blp'               # facets: aquamarine in the upper half, amber in the lower
LIGHT = DIR + 'NagaLight.blp'           # halo, beam, star, the halos of a lamp and of a pearl (added)
WHIRL = DIR + 'NagaWhirl.blp'           # a whirlpool seen from above (added)

SAND = [(0, (32, 24, 26)), (55, (90, 74, 62)), (100, (146, 124, 100)), (140, (190, 169, 138)), (180, (223, 206, 174)), (215, (244, 233, 208)), (255, (255, 251, 238))]
WET = [(0, (10, 18, 24)), (55, (36, 58, 64)), (100, (70, 98, 98)), (140, (108, 138, 130)), (180, (156, 182, 168)), (215, (204, 222, 206)), (255, (244, 250, 240))]
SHELL = [(0, (4, 18, 28)), (50, (8, 60, 74)), (100, (16, 110, 118)), (145, (40, 158, 154)), (190, (112, 208, 190)), (230, (202, 242, 222)), (255, (246, 255, 246))]
AQUA = [(0, (4, 14, 36)), (50, (12, 48, 92)), (100, (22, 92, 148)), (145, (50, 140, 190)), (190, (120, 196, 222)), (230, (206, 240, 246)), (255, (248, 255, 255))]
ORCHID = [(0, (20, 8, 34)), (50, (64, 32, 92)), (100, (116, 66, 150)), (145, (162, 108, 194)), (190, (208, 164, 230)), (230, (242, 220, 250)), (255, (255, 249, 255))]
CORAL = [(0, (40, 6, 12)), (50, (122, 24, 26)), (100, (194, 52, 40)), (145, (236, 96, 64)), (190, (255, 156, 112)), (230, (255, 214, 180)), (255, (255, 246, 230))]
GOLD = [(0, (28, 16, 12)), (60, (92, 60, 30)), (110, (158, 112, 54)), (155, (212, 166, 88)), (195, (245, 212, 138)), (230, (255, 239, 186)), (255, (255, 252, 230))]
BRONZE = [(0, (20, 13, 12)), (55, (70, 44, 30)), (105, (130, 86, 50)), (150, (182, 132, 80)), (190, (224, 184, 126)), (228, (248, 226, 184)), (255, (255, 248, 230))]
PATINA = [(0, (8, 24, 24)), (55, (28, 72, 66)), (105, (58, 122, 106)), (150, (102, 166, 142)), (195, (166, 212, 186)), (230, (220, 238, 212)), (255, (250, 252, 230))]
BONE = [(0, (38, 26, 24)), (55, (104, 84, 70)), (100, (160, 138, 114)), (140, (204, 186, 158)), (180, (234, 222, 198)), (215, (249, 242, 226)), (255, (255, 254, 248))]
WEED = [(0, (6, 16, 14)), (60, (22, 54, 36)), (110, (48, 98, 54)), (160, (98, 146, 72)), (210, (170, 200, 118)), (255, (236, 246, 196))]
DRIFT = [(0, (14, 12, 14)), (50, (46, 38, 36)), (95, (90, 76, 68)), (140, (136, 120, 104)), (185, (182, 168, 148)), (225, (220, 212, 194)), (255, (246, 244, 234))]
HIDE = [(0, (4, 16, 20)), (50, (12, 50, 52)), (100, (26, 92, 84)), (145, (58, 138, 110)), (190, (128, 188, 138)), (230, (208, 232, 178)), (255, (246, 252, 222))]
BELLY = [(0, (34, 26, 18)), (60, (100, 82, 50)), (110, (164, 142, 88)), (155, (210, 192, 132)), (200, (240, 228, 178)), (255, (255, 252, 230))]
VIOLA = [(0, (16, 6, 26)), (50, (54, 24, 74)), (100, (102, 52, 124)), (145, (150, 90, 166)), (190, (202, 148, 206)), (230, (240, 210, 236)), (255, (255, 246, 252))]
NIGHT = (10, 20, 26)

SIZE = 1024
# region: (page, x, y, width, height) in pixels from the upper left corner; strips are as wide as the page and repeat sideways
REG = {
    'gore': (0, 0, 0, 1024, 176),       # eight gores of a roof of shells between horns, 128 each: the top is their tip
    'bay': (0, 0, 176, 1024, 200),      # eight bays of a wall with a window, 128 each
    'shaft': (0, 0, 376, 1024, 96),     # a fluted column: 32 flutes
    'frieze': (0, 0, 472, 1024, 64),    # waves that break, stone over teal
    'lotus': (0, 0, 536, 1024, 64),     # scallop shells that stand upright
    'steps': (0, 0, 600, 1024, 48),     # tread (top 31) and riser
    'gold': (0, 0, 648, 1024, 48),      # a bar's profile, there (and back)
    'rib': (0, 0, 696, 1024, 64),       # a great tusk, there (and back): rings of growth, bands in team colour
    'awning': (0, 0, 760, 1024, 64),    # striped cloth, its hem below
    'panel': (0, 0, 824, 1024, 64),     # enamel in team colour with serpents of gold
    'cord': (0, 0, 888, 1024, 24),      # a twisted rope
    'scales': (0, 0, 912, 1024, 64),    # the skin of a serpent from its back (top) to its belly
    'arm': (0, 0, 976, 1024, 48),       # a tentacle from its back (top) to its suckers
    'door': (1, 0, 0, 232, 320),
    'banner': (1, 232, 0, 168, 336),
    'carpet': (1, 400, 0, 112, 224),
    'emblem': (1, 400, 224, 112, 112),  # the eye of the queen among tentacles
    'floor': (1, 512, 0, 512, 512),     # a quarter of a round floor, its middle at the lower left corner
    'rose': (1, 0, 336, 176, 176),
    'window': (1, 176, 336, 96, 176),
    'alabaster': (1, 272, 336, 88, 88), # how a turned surface looks: the middle faces the eye
    'gilt': (1, 360, 336, 88, 88),
    'steel': (1, 272, 424, 88, 88),
    'pearl': (1, 360, 424, 88, 88),
    'moon': (1, 360, 424, 88, 88),
    'amber': (1, 448, 336, 64, 64),     # the glass of a lamp
    'aqua': (1, 448, 400, 64, 64),
    'violet': (1, 448, 464, 64, 48),
    'fan': (1, 0, 512, 256, 256),       # a great scallop, its hinge in the middle of the lower side
    'sail': (1, 0, 768, 256, 256),
    'whorl': (1, 256, 512, 256, 96),    # the shell of a nautilus, along it; outer edge above
    'horn': (1, 256, 608, 256, 48),     # a horn of coral from its root (left) to its tip
    'wood': (1, 256, 656, 256, 112),    # planks of a drowned ship
    'plates': (1, 256, 768, 256, 128),  # riveted bronze, repeats sideways
    'chest': (1, 256, 896, 64, 64),
    'crate': (1, 320, 896, 64, 64),
    'staves': (1, 384, 896, 64, 64),
    'coins': (1, 448, 896, 64, 64),
    'pearls': (1, 256, 960, 64, 64),
    'coil': (1, 320, 960, 64, 64),
    'keg': (1, 384, 960, 64, 64),
    'tablet': (1, 448, 960, 64, 64),
    'relief': (1, 512, 512, 512, 256),  # two serpents before the eye of the queen
    'verdigris': (1, 512, 768, 88, 88),
    'corall': (1, 600, 768, 88, 88),
    'ivory': (1, 688, 768, 88, 88),
    'nacre': (1, 776, 768, 88, 88),
    'orchid': (1, 864, 768, 88, 88),    # the outside of a violet shell
    'lagoon': (1, 952, 768, 72, 88),    # the outside of a teal shell
    'egg': (1, 512, 856, 88, 88),
    'maw': (1, 600, 856, 88, 88),       # the mouth of a worm of the deep, from the front
    'gauge': (1, 688, 856, 88, 88),
    'grate': (1, 776, 856, 88, 88),
    'eel': (1, 864, 856, 88, 88),       # the skin of the voltscale
    'flesh': (1, 952, 856, 72, 88),     # soft violet skin
    'fin': (1, 512, 944, 256, 80),      # a web between spines, its edge above
    'glyphs': (1, 768, 944, 256, 80),   # a band of dark stone with burning signs
    'seafan': (2, 0, 0, 256, 256),
    'net': (2, 256, 0, 256, 256),
    'kelp': (2, 0, 256, 128, 256),
    'weed': (2, 128, 256, 128, 256),    # weed that hangs
    'anemone': (2, 256, 256, 128, 128),
    'sponge': (2, 384, 256, 128, 128),
    'grass': (2, 256, 384, 256, 128),
    'goreviolet': (3, 0, 0, 512, 176),  # four gores each
    'gorecoral': (3, 0, 176, 512, 176),
    'scalesred': (3, 0, 352, 512, 64),
    'scalesviolet': (3, 0, 416, 512, 64),
    'bronze': (3, 0, 480, 512, 32),     # a bar's profile, there (and back)
    'polypred': (3, 0, 512, 512, 80),   # the skin of a coral, there (and back)
    'polypviolet': (3, 0, 592, 512, 80),
    'polypgold': (3, 0, 672, 512, 80),
    'tooth': (3, 0, 752, 256, 272),     # a great sail of shell: its point above, its foot below
    'windowblue': (3, 256, 752, 96, 176),
    'clam': (3, 352, 752, 160, 176),    # a giant clam from its hinge (above) to its edge (below)
    'inlay': (3, 256, 928, 256, 96),    # waves and shells of mother of pearl in dark stone
}
WIDE = {0: 1024, 1: 1024, 2: 512, 3: 512}
TALL = {0: 1024, 1: 1024, 2: 512, 3: 1024}


def uv(name, u, v, edge=1.2):
    """place in a page: u, v in 0..1 of the region, v downwards; strips take any u"""
    p, x, y, w, h = REG[name]
    s, t = float(WIDE[p]), float(TALL[p])
    if w == s:
        return (u, (y + edge + (h - 2 * edge) * v) / t)
    return ((x + edge + (w - 2 * edge) * u) / s, (y + edge + (h - 2 * edge) * v) / t)


def ogee(cx, w, y0, spring, tip, n=26):
    """the outline of the Naga's arch from its lower left corner over the tip to the lower right one: it swells like a bell
    and closes in a small point"""
    h = tip - spring
    half = F.curve([(cx - w, spring), (cx - w * 1.09, spring + h * .24), (cx - w * 1.0, spring + h * .50), (cx - w * .70, spring + h * .74), (cx - w * .32, spring + h * .90), (cx - w * .08, spring + h * .965), (cx, tip)], n)
    return [(cx - w, y0)] + half + [(2 * cx - x, y) for x, y in half[-2::-1]] + [(cx + w, y0)]


# --------------------------------------------------------------------------- the ground everything is drawn on
class Cell(HA.Cell):
    """hb_art's cell; what repeats sideways is blended into its own beginning, for the grain of the stone has no seam"""

    def rect(self, x0, y0, x1, y1):
        return self.mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]) if self.wrap and x1 - x0 < self.w else HA.Cell.rect(self, x0, y0, x1, y1)

    def done(self, times=1):
        if self.m:
            Image = _pil()[0]
            f = self.fine
            im, li = self.sh.image(), self.light
            b, x1 = min(self.m - 6, 26) * f, (self.m + self.w) * f
            ramp = Image.linear_gradient('L').rotate(90).resize((b, im.size[1]))
            for q in (im, li):
                q.paste(q.crop((self.m * f - b, 0, self.m * f, q.size[1])), (x1 - b, 0), ramp)
            keep = self.sh.image
            self.sh.image = lambda: im
            try:
                return HA.Cell.done(self, times)
            finally:
                self.sh.image = keep
        return HA.Cell.done(self, times)

    def moss(self, share, seed=1, stops=None, level=100, k=.9, m=None, size=2.6):
        """weed that grows on it in tufts; share(x, y) -> 0..1: how thick"""
        Image, ImageChops, _, _ = _pil()
        w, h = max(2, int((self.w + 2 * self.m) / 4)), max(2, int(self.h / 4))
        g = Image.new('L', (w, h))
        g.putdata([int(255 * max(0.0, min(1.0, share(-self.m + (i + .5) * (self.w + 2.0 * self.m) / w, self.h * (1 - (j + .5) / h))))) for j in range(h) for i in range(w)])
        g = g.resize(self.sh.size, Image.BICUBIC)
        a, b = F.noise(self.sh.size, max(3, int(size * 3 * self.fine)), seed, 70), F.noise(self.sh.size, max(2, int(size * .7 * self.fine)), seed + 1, 60)
        f = lambda i: i.convert('F')
        q = TA.to_l(TA.calc(lambda z: (z['g'] - 128.0 + (z['a'] - 128.0) * 1.2 + (z['b'] - 128.0) * .9) * 2.2 + 128.0, g=f(g), a=f(a), b=f(b)))
        q = ImageChops.multiply(q, g.point(lut(lambda i: min(255, i * 6))))
        if m:
            q = ImageChops.multiply(q, m)
        col = TA.ramp(TA.to_l(TA.calc(lambda z: (z['a'] - 128.0) * .4 + (z['b'] - 128.0) * .9 + float(level), a=f(a), b=f(b))), stops or WEED)
        self.sh.put(q.point(lut(lambda i: i * k)), col)


# --------------------------------------------------------------------------- motifs
def breaker(x, y, long_, high, w, side=1):
    """a wave that breaks, from (x, y) over long_: strokes"""
    s = side
    return _scroll([(x, y), (x + s * long_ * .30, y + high * .16), (x + s * long_ * .56, y + high * .60), (x + s * long_ * .74, y + high * .84)], high * .30, 1.25, w, -s)


def snake(pts, w, mouth=True):
    """a serpent along pts, its head at the end: (strokes, polygons of the head, place of the eye)"""
    line = F.curve(pts, 34)
    (x0, y0), (x1, y1) = line[-2], line[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    P = lambda f, o: (x1 + w * (f * math.cos(a) - o * math.sin(a)), y1 + w * (f * math.sin(a) + o * math.cos(a)))
    head = [P(-.7, .5), P(-.1, 1.05), P(.7, .95), P(1.9, .42), P(2.3, .1), P(1.2, -.08) if mouth else P(2.3, -.1), P(2.0, -.35), P(.7, -.85), P(-.1, -.95), P(-.7, -.5)]
    return [(line, lambda f: w * (.10 + .90 * min(1.0, f * 2.0) ** .8))], [head], P(.55, .42)


def trident(cx, y0, h, w):
    """polygons of a trident that stands on (cx, y0)"""
    k = w
    fork = y0 + h * .60
    out = [[(cx - k * .10, y0), (cx + k * .10, y0), (cx + k * .10, fork + 2), (cx - k * .10, fork + 2)],
           [(cx - k * .12, fork), (cx + k * .12, fork), (cx + k * .10, y0 + h * .84), (cx + k * .30, y0 + h * .80), (cx, y0 + h), (cx - k * .30, y0 + h * .80), (cx - k * .10, y0 + h * .84)]]
    for s in (1, -1):
        out.append([(cx + s * x, y) for x, y in ((k * .06, fork - h * .02), (k * .62, fork + h * .03), (k * .98, fork + h * .13), (k * .92, y0 + h * .78), (k * 1.10, y0 + h * .76), (k * .84, y0 + h * .93), (k * .62, y0 + h * .77), (k * .74, y0 + h * .78), (k * .70, fork + h * .16), (k * .42, fork + h * .10), (k * .06, fork + h * .07))])
    return out


def scallop(cx, y0, w, h, n=9, open_=168.0, lobe=.045, down=False):
    """a scallop shell, its hinge at (cx, y0): (outline, [ridge], [groove]); lines run from the hinge to the rim"""
    s = -1 if down else 1
    P = lambda a, r: (cx + w * r * math.cos(math.radians(a)), y0 + s * h * r * math.sin(math.radians(a)))
    a0, a1 = 90 - open_ / 2.0, 90 + open_ / 2.0
    out = []
    m = n * 6
    for i in range(m + 1):
        f = i / float(m)
        out.append(P(a0 + (a1 - a0) * f, 1.0 - lobe + lobe * abs(math.sin(math.pi * n * f)) ** .7))
    out += [P(100, .10), P(90, .02), P(80, .10)]
    mid = [a0 + (a1 - a0) * (i + .5) / n for i in range(n)]
    cut = [a0 + (a1 - a0) * i / n for i in range(1, n)]
    return out, [[P(90 + (a - 90) * .8, .08), P(a, .55), P(a, .965)] for a in mid], [[P(90 + (a - 90) * .8, .10), P(a, .55), P(a, .94)] for a in cut]


def paint_shell(c, spec, stops, level, seed, rim=(196, 240, 226), depth=2.6, k=1.0, etch=.5):
    """one or more scallops [(outline, ridges, grooves)] as raised, ribbed shells"""
    _, ImageChops, _, ImageFilter = _pil()
    m = c.mask(*[q[0] for q in spec])
    c.sh.shadow(m, depth, .66)
    HW.solid(c.sh, m, stops, level, depth, 1.0, .5, seed)
    c.dark(m)
    c.sh.solid(m)
    c.sh.etch(ImageChops.multiply(m, c.lines(*[(g, F.taper(1.5 * k, .3 * k, 1.2 * k)) for q in spec for g in q[2]])), etch)
    r = ImageChops.multiply(m, c.lines(*[(g, F.taper(2.0 * k, .5 * k, 1.8 * k)) for q in spec for g in q[1]]))
    c.sh.put(r.filter(ImageFilter.GaussianBlur(.5 * c.fine * k)).point(lut(lambda i: i * .52)), rim)
    return m


FIRE = [(0, (74, 16, 14)), (70, (168, 50, 18)), (130, (238, 118, 30)), (185, (255, 190, 84)), (225, (255, 232, 160)), (255, (255, 252, 232))]
ABYSS = [(0, (18, 8, 62)), (70, (58, 30, 146)), (130, (88, 86, 226)), (185, (104, 176, 255)), (225, (176, 232, 255)), (255, (240, 252, 255))]


def flames(w, h, seed, tall=1.0, stops=FIRE):
    """warm light behind a window: pale gold near its middle, orange and a deep red towards its rim"""
    Image = _pil()[0]
    n = HE.tile_noise(w, h, 5, 7, seed)
    im = Image.new('RGB', (w, h))
    d = []
    for j in range(h):
        for i in range(w):
            u, v = (i + .5) / w * 2 - 1, ((j + .5) / h * 2 - 1 - .16) * tall
            r = math.hypot(u * .92, v * .86)
            t = max(0.0, min(1.0, 1.06 - r * .84 + .46 * (n[j][i] - .5)))
            d.append(tuple(int(x) for x in _ramp(stops, 255 * t)))
    im.putdata(d)
    return im


def gem_(c, cx, cy, a, b, colour='aqua', seed=1):
    """a cut stone in a setting of gold"""
    c.gold(c.mask(lozenge(cx, cy, a * 1.32, b * 1.26)), seed, 1.0, 160, 1.6)
    q = lozenge(cx, cy, a, b)
    cols = {'aqua': ((214, 255, 248), (118, 226, 220), (16, 104, 118), (48, 166, 174)), 'violet': ((244, 214, 255), (208, 142, 250), (98, 36, 168), (154, 78, 218)), 'coral': ((255, 224, 196), (255, 156, 112), (158, 34, 30), (228, 84, 58))}[colour]
    for i in range(4):
        c.sh.put(c.mask([(cx, cy), q[i], q[(i + 1) % 4]]), cols[i])
    c.sh.put(c.mask(lozenge(cx, cy, a * .42, b * .42)), cols[1])
    c.sh.put(c.mask(lozenge(cx - a * .12, cy + b * .12, a * .20, b * .20)), (255, 255, 255))
    m = c.mask(q)
    c.sh.solid(m)
    c.light.paste(tuple(int(v * .30) for v in cols[1]), (0, 0), m)


def beads(c, places, r, seed=1):
    """pearls, each with its own light"""
    m = c.dots(places, r)
    c.sh.shadow(m, r * .5, .7)
    c.sh.solid(m)
    c.dark(m)
    c.sh.put(m, (170, 150, 168))
    c.sh.put(c.dots([(x - r * .10, y + r * .12) for x, y in places], r * .84), (214, 198, 208))
    c.sh.put(c.dots([(x - r * .18, y + r * .22) for x, y in places], r * .62), (238, 232, 232))
    c.sh.put(c.dots([(x + r * .30, y - r * .34) for x, y in places], r * .34), (176, 214, 214))
    c.sh.put(c.dots([(x - r * .30, y + r * .36) for x, y in places], r * .24), (255, 255, 255))


def grown(c, places, seed=1, k=1.0):
    """barnacles: [(x, y, radius)]"""
    m = c.mask(*[ringed(x, y, r * k, 14) for x, y, r in places])
    c.sh.shadow(m, .9, .7)
    HW.solid(c.sh, m, BONE, 176, 1.1 * k, 1.1, .6, seed)
    c.dark(m)
    c.sh.solid(m)
    c.sh.put(c.mask(*[ringed(x + r * .06, y - r * .05, r * .38 * k, 10) for x, y, r in places]), (56, 48, 48))


def green(c, share, colour=(58, 88, 58), m=None, seed=77):
    """weed in the joints of the stone"""
    c.tint(lambda x, y: .5 * share(x, y), colour, m)
    c.moss(lambda x, y: 1.1 * share(x, y), seed, None, 96, .8, m)


# --------------------------------------------------------------------------- the strips
def _tiles(c, rows, n, wide, seed, choice, stops=(SHELL, AQUA, ORCHID), levels=(148, 140, 142), shadow=2.2, lit=.5):
    """rows of scallop shells as roof tiles: rows [(y, height)] from the eaves upwards, every row lies over the one below"""
    ImageFilter = _pil()[3]
    rnd = random.Random(seed)
    w = wide / float(n)
    for j, (y, h) in enumerate(rows):
        kinds, ridge, groove, lip = [[] for _ in stops], [], [], []
        for i in range(n):
            x = w * (i + (.5 if j % 2 else 0) + .25)
            r = w * .5 - .4
            low = F.curve([(x - r, y + h * .66), (x - r * .93, y + h * .34), (x - r * .58, y + h * .10), (x, y - h * .02)], 10)
            p = [(x - r, y + h * 1.5)] + low + [(2 * x - a, b) for a, b in low[-2::-1]] + [(x + r, y + h * 1.5)]
            kinds[choice(rnd, i, j)].append(p)
            lip.append((p[1:-1], F.taper(1.5, .3, .3)))
            for a in (-.76, -.40, 0, .40, .76):
                ridge.append(([(x + a * r * .20, y + h * 1.36), (x + a * r * .90, y + h * (.10 + .34 * a * a))], F.taper(1.7, .3, 1.5)))
            for a in (-.58, -.20, .20, .58):
                groove.append(([(x + a * r * .20, y + h * 1.36), (x + a * r * .93, y + h * (.08 + .36 * a * a))], F.taper(1.0, .2, .8)))
        whole = None
        for k, polys in enumerate(kinds):
            if polys:
                m = c.mask(*polys)
                c.sh.shadow(m, shadow, .66, 0, -shadow * .6)
                HW.solid(c.sh, m, stops[k], levels[k] + 4 * rnd.randint(-2, 2), 2.1, 1.15, .5, 7 * j + k)
        c.sh.etch(c.lines(*groove), .40)
        c.sh.put(c.lines(*ridge).filter(ImageFilter.GaussianBlur(.4 * c.fine)).point(lut(lambda i: i * lit)), (190, 240, 222))
        c.sh.put(c.lines(*lip).point(lut(lambda i: i * .55)), (214, 250, 232))


def gore(kind='teal'):
    """a gore of a roof: scallop shells between two horns of coral, pearls and gold at the eaves"""
    c = Cell(128, 176, (4, 18, 26), 4, True)
    stops, levels, choice, shade = {
        'teal': ((SHELL, AQUA, ORCHID), (148, 140, 142), (0, 0, 0, 0, 1, 1, 2), (4, 20, 34)),
        'violet': ((ORCHID, AQUA, CORAL), (138, 138, 150), (0, 0, 0, 0, 0, 1, 2), (24, 8, 44)),
        'coral': ((CORAL, SAND, ORCHID), (128, 176, 138), (0, 0, 0, 0, 1, 1, 2), (48, 10, 24))}[kind]
    y, h, rows = 2.0, 21.0, []
    while y < 180:
        rows.append((y, h))
        y += h * .74
        h = max(11.0, h * .955)
    _tiles(c, rows, 5, 128, {'teal': 1, 'violet': 2, 'coral': 4}[kind], lambda rnd, i, j: rnd.choice(choice), stops, levels)
    c.tint(lambda x, y: .36 * (1 - smooth(4, 44, y)) + .14 * smooth(130, 176, y), shade)
    c.tint(lambda x, y: .30 * math.exp(-((y - 88) / 44.0) ** 2) * math.exp(-((x - 64) / 36.0) ** 2), stops[0][-2][1])
    a = c.lines(([(0, -4), (0, 180)], 13.0))                    # the horn
    c.stone(a, BONE, 176, 3.4, 1.15, .5, 11, 4.0)
    c.sh.etch(c.lines(*[(F.curve([(-7, 9.0 * k), (0, 9.0 * k + 4.5), (7, 9.0 * k)], 8), F.taper(1.4, .5, .5)) for k in range(-1, 21)]), .5)
    c.tint(lambda x, y: .72 * smooth(66, 0, y) if min(abs(x), abs(x - 128)) < 6.5 else 0, (196, 62, 44))
    c.gold(c.rect(-60, -2, 200, 7), 12, 2.0, 154, 3.0)
    c.sh.etch(c.lines(([(-60, 1.2), (200, 1.2)], .9)), .6)
    beads(c, [(16 * k + 8, 9.6) for k in range(8)], 3.9)
    return c


def bay():
    """a bay of a wall: two half pillars wound with rope, a window like a bell with fire behind branches of coral, a shell
    above it and breaking waves below"""
    _, ImageChops, _, _ = _pil()
    c = Cell(128, 200, NIGHT, 4, True)
    c.stone(c.all(), SAND, 158, 2.0, 0, 1.0, 21)
    rnd = random.Random(2)
    q = []
    for k, y in enumerate(range(25, 200, 25)):                  # the joints of the stones
        q.append(([(-60, y), (190, y)], 1.2))
        for x in ((30, 96) if k % 2 else (52, 80, 118)):
            q.append(([(x, y - 25), (x, y)], 1.2))
    c.sh.etch(c.lines(*q), .50)
    green(c, lambda x, y: .42 * smooth(60, 26, y) * (.6 + .4 * math.sin(x * .39)) + .30 * smooth(168, 200, y))
    # the arch
    o = ogee(64, 40, 30, 84, 158)
    m = c.mask(o)
    c.stone(m, SAND, 196, 3.0, 1.0, .5, 23, 5.0)
    i1 = HA.inside(o, 64, 40, 30, 158, 6)
    c.sh.put(c.mask(i1), (44, 18, 16))
    c.dark(c.mask(i1))
    g = c.mask(HA.inside(o, 64, 40, 30, 158, 8.5))
    Image = _pil()[0]
    big = Image.new('RGB', (c.w + 2 * c.m, c.h), (74, 16, 14))
    gl = flames(80, 130, 5)
    for x in (-128, 0, 128):
        big.paste(gl, (c.m + 24 + x, c.h - 160))
    c.glass(g, big, .46)
    # branches of coral before the fire
    q = [(F.curve([(64, 30), (62, 58), (65, 90), (64, 126)], 12), F.taper(5.4, 5.0, 1.6))]
    for s in (1, -1):
        X = lambda d: 64 + s * d
        q += [(F.curve([(64, 44), (X(12), 60), (X(20), 82), (X(33), 92)], 12), F.taper(4.0, 3.6, 1.0)), (F.curve([(X(13), 62), (X(24), 64), (X(36), 60)], 8), F.taper(3.0, 2.6, .8)),
              (F.curve([(64, 78), (X(10), 94), (X(14), 112), (X(24), 124)], 10), F.taper(3.4, 3.0, .8)), (F.curve([(X(12), 104), (X(5), 120), (X(8), 138)], 8), F.taper(2.6, 2.2, .7)), (F.curve([(X(19), 80), (X(18), 94), (X(26), 106)], 8), F.taper(2.4, 2.2, .7))]
    a = ImageChops.multiply(c.lines(*q), g)
    c.stone(a, CORAL, 96, 1.1, 1.1, .5, 24, 1.4)
    c.gold(c.lines((i1, 3.6)), 26, 1.4, 160, 2.2)
    # the shell over it
    s_ = scallop(64, 158, 27, 27, 9, 172)
    paint_shell(c, [s_], SHELL, 158, 27, k=.9)
    c.gold(c.lines((s_[0][:55], 2.2)), 28, .9, 170, 1.0)
    beads(c, [(64, 158)], 5.0)
    # waves below the sill
    c.stone(c.mask([(14, 22.5), (114, 22.5), (114, 31), (14, 31)]), SAND, 204, 2.0, 1.0, .5, 29, 3.0)
    c.enamel(c.rect(-60, 2, 200, 20), SHELL, 66, 30)
    q = []
    for k in range(6):
        q += breaker(21.33 * k + 2, 4.5, 21, 15, 3.4)
    c.stone(c.lines(*q), SAND, 192, 1.0, 1.1, .4, 31, 1.6)
    c.gold(c.rect(-60, 19.4, 200, 22.8), 32, 1.2, 156, 2.0)
    c.gold(c.rect(-60, -2, 200, 3.2), 32, 1.2, 150, 2.0)
    # the pillars, rope around them
    c.stone(c.rect(-11, 0, 11, 200), SAND, 188, 4.4, 1.0, .6, 33, 5.0)
    q = [(F.curve([(-12, 12.0 * k), (0, 12.0 * k + 7), (12, 12.0 * k + 13)], 8), 3.0) for k in range(4, 14)]
    c.gold(ImageChops.multiply(c.rect(-11, 0, 11, 200), c.lines(*q)), 34, 1.0, 150, 1.2)
    for y in (24, 178):
        c.gold(c.mask([(-14, y - 4.5), (14, y - 4.5), (14, y + 4.5), (-14, y + 4.5)]), 35, 1.8, 160, 2.6)
    # the moulding on top
    c.gold(c.rect(-60, 187, 200, 202), 36, 2.6, 150, 4.0)
    c.sh.etch(c.lines(([(-60, 190.6), (200, 190.6)], 1.1)), .6)
    beads(c, [(16 * k + 8, 195.2) for k in range(8)], 3.0)
    return c


def shaft():
    """a fluted column, unrolled: worn, weed at its foot"""
    c = Cell(64, 96, NIGHT, 4, True)
    c.stone(c.all(), SAND, 186, 2.0, 0, .7, 41)
    q = []
    for x in (16, 48):
        q.append([(x - 10, 18), (x - 10, 76)] + [(x + 10 * math.cos(math.radians(180 - 15 * i)), 76 + 9 * math.sin(math.radians(15 * i))) for i in range(1, 12)] + [(x + 10, 76), (x + 10, 18)] + [(x + 10 * math.cos(math.radians(-15 * i)), 18 - 9 * math.sin(math.radians(15 * i))) for i in range(1, 12)])
    m = c.mask(*q)
    c.stone(m, SAND, 140, 3.2, -1.1, .6, 42)
    c.tint(lambda x, y: .40 * max(0.0, math.cos(2 * math.pi * (x - 11) / 32.0)) ** 2, (70, 84, 78), m)
    green(c, lambda x, y: .55 * smooth(40, 4, y))
    grown(c, [(4, 26, 2.6), (8, 22, 2.0), (1, 20, 1.8), (36, 34, 2.2), (32, 30, 2.8), (60, 58, 2.0), (30, 24, 1.8)], 43)
    for y0, y1, s in ((-2, 6, 43), (87, 98, 44)):
        c.gold(c.rect(-60, y0, 200, y1), s, 2.2, 150, 3.0)
    c.sh.etch(c.lines(([(-60, 3.4), (200, 3.4)], .9), ([(-60, 90.4), (200, 90.4)], .9)), .6)
    return c


def frieze():
    """a carved band: waves that break, one behind the other, stone over teal enamel, gold above and below"""
    c = Cell(128, 64, NIGHT, 5, True)
    c.enamel(c.all(), SHELL, 58, 51)
    q = []
    for k in range(3):
        q += breaker(42.667 * k + 14, 14, 44, 40, 4.4)
    c.stone(c.lines(*q), WET, 96, 1.4, 1.0, .5, 50, 1.6)
    q, b = [], []
    for k in range(3):
        x = 42.667 * k
        q += breaker(x - 4, 9, 46, 44, 8.0)
        b += [(x + 26, 15.5), (x + 33, 13.0)]
    a = c.lines(*q)
    c.stone(a, SAND, 190, 1.9, 1.15, .5, 52, 2.6)
    beads(c, b, 2.6)
    for y0, y1 in ((-2, 8.5), (55.5, 66)):
        c.gold(c.rect(-60, y0, 200, y1), 56, 2.0, 154, 3.0)
    c.sh.etch(c.lines(([(-60, 6.0), (200, 6.0)], .9), ([(-60, 58.0), (200, 58.0)], .9)), .6)
    return c


def lotus():
    """scallop shells that stand upright side by side, teal ones behind them"""
    c = Cell(128, 64, NIGHT, 5, True)
    c.enamel(c.all(), SHELL, 50, 61)
    paint_shell(c, [scallop(32.0 * k + 16, 4, 17, 56, 7, 160) for k in range(4)], SHELL, 132, 62)
    front = [scallop(32.0 * k, 2, 17.5, 50, 7, 164) for k in range(4)]
    m = paint_shell(c, front, SAND, 176, 63, (255, 246, 226))
    c.tint(lambda x, y: .46 * smooth(18, 50, y), (222, 132, 118), m)
    c.gold(c.lines(*[(q[0][:43], 2.0) for q in front]), 64, .8, 166, 1.2)
    c.gold(c.rect(-60, -2, 200, 5.0), 66, 1.6, 152, 2.4)
    beads(c, [(32.0 * k, 5.4) for k in range(4)], 3.4)
    return c


def steps():
    """a tread of worn slabs (top 31), a riser with waves"""
    c = Cell(256, 48, NIGHT, 4, True)
    c.stone(c.all(), WET, 50, 2, 0, .8, 71)
    for k in range(4):
        c.stone(c.mask([(64 * k + 1.0, 20), (64 * k + 63.0, 20), (64 * k + 63.0, 50), (64 * k + 1.0, 50)]), SAND, 170 + (k * 5 % 3 - 1) * 8, 2.4, .9, 1.1, 72 + k)
    green(c, lambda x, y: (.34 * smooth(40, 48, y) + .22 * (.5 + .5 * math.sin(x * .1227 * 1.0)) ** 3) if y > 20 else 0)
    c.stone(c.rect(-60, 16.5, 400, 22.5), SAND, 206, 2.0, 1.0, .6, 76, 2.0)
    c.stone(c.rect(-60, -2, 400, 15.5), WET, 118, 1.4, .9, .8, 78)
    c.tint(lambda x, y: .55 * smooth(8, 16, y) if y < 17 else 0, (8, 20, 26))
    q = []
    for k in range(16):
        q += breaker(16 * k, 2.0, 16, 11.5, 2.4)
    c.stone(c.lines(*q), SAND, 176, .8, 1.0, .3, 80, .8)
    return c


def goldbar():
    """the profile of a bar, there: a bright crest, a hollow with small shells, green in its shade"""
    c = Cell(64, 48, (40, 26, 14), 5, True)
    look = [(0, 84), (6, 110), (12, 144), (17, 186), (21, 228), (25, 242), (29, 206), (33, 140), (36, 88), (38, 132), (43, 192), (48, 216)]
    w, h = c.sh.size
    lum = _rows(c, 48, look)
    n = F.noise((w, h), 22, 81, 14)
    n2 = F.noise((w, h), 5, 82, 10)
    lum = TA.to_l(TA.calc(lambda q: q['a'] + q['b'] + q['c'] - 256.0, a=lum.convert('F'), b=n.convert('F'), c=n2.convert('F')))
    c.sh.rgb = TA.ramp(lum, GOLD)
    c.tint(lambda x, y: .52 * smooth(10, 0, y) + .50 * math.exp(-((y - 35.5) / 2.6) ** 2), (54, 118, 100))
    q = []
    for k in range(-1, 5):
        x = 16.0 * k
        q.append((F.curve([(x, 3), (x + 6, 8), (x + 9, 15)], 8), F.taper(1.5, .3, .2)))
    c.sh.etch(c.lines(*q), .5)
    c.gold(c.dots([(8.0 * k + 4, 35.6) for k in range(8)], 2.3), 83, 1.0, 190, 1.2)
    return c


def rib():
    """a great tusk, there: its keel (top) polished, rings of growth on its flank, two bands in team colour, the shaded side"""
    _, ImageChops, _, _ = _pil()
    c = Cell(256, 64, NIGHT, 4, True)
    c.stone(c.all(), BONE, 178, 2.0, 0, 1.0, 91)
    rnd = random.Random(9)
    q = []
    for k in range(34):
        x = 256.0 * k / 34 + rnd.uniform(-1.6, 1.6)
        q.append((F.curve([(x, 66), (x + 3, 44), (x + 2.4, 22), (x - 1, -2)], 10), F.taper(rnd.uniform(.8, 1.7), .6, .6)))
    c.sh.etch(c.lines(*q), .34)
    c.tint(lambda x, y: .62 * smooth(26, 2, y), (92, 66, 52))
    c.tint(lambda x, y: .50 * smooth(50, 64, y), (255, 250, 236))
    for x in (64, 192):
        m = c.mask([(x - 15, -2), (x + 15, -2), (x + 17, 32), (x + 15, 66), (x - 15, 66), (x - 13, 32)])
        c.sh.shadow(m, 2.4, .7)
        c.team(m, 92, .18, 128, 20)
        c.thread(ImageChops.multiply(m, c.lines(*[(F.curve([(x - 13 + 6.5 * i, -2), (x - 9 + 6.5 * i, 14), (x - 13 + 6.5 * i, 32), (x - 9 + 6.5 * i, 48), (x - 13 + 6.5 * i, 66)], 16), 1.5) for i in range(5)])))
        c.gold(c.lines((F.curve([(x - 15, -2), (x - 13, 32), (x - 15, 66)], 10), 3.4), (F.curve([(x + 15, -2), (x + 17, 32), (x + 15, 66)], 10), 3.4)), 93, 1.2, 160, 2.0)
    return c


def awning():
    """striped cloth: team colour and sand by turns, a hem of small shells"""
    c = Cell(128, 64, NIGHT, 4, True)
    c.sh.put(c.all(), F.relief(c.all(), 6, CLOTH, 0, 124, 26, 101))
    c.sh.clear(c.mask(*[[(64 * k + 1, -2), (64 * k + 31, -2), (64 * k + 31, 68), (64 * k + 1, 68)] for k in range(2)]), .16)
    b = c.mask(*[[(64 * k + 33, -2), (64 * k + 63, -2), (64 * k + 63, 68), (64 * k + 33, 68)] for k in range(2)])
    HW.solid(c.sh, b, SAND, 176, 2.0, .6, .9, 102)
    c.sh.solid(b)
    c.tint(lambda x, y: .40 * (.5 - .5 * math.cos(2 * math.pi * x / 32.0)) ** 2 + .30 * smooth(44, 64, y), (40, 44, 44), b)
    c.sh.put(c.lines(*[(F.curve([(64 * k + 16 + o, 66), (64 * k + 16 + o * 1.4, 36), (64 * k + 16 + o * 1.7, 10)], 10), 3.4) for k in range(2) for o in (-7, 5)]).filter(_pil()[3].GaussianBlur(8)).point(lut(lambda i: i * .5)), (12, 14, 18))
    q = []
    for k in range(2):
        q += breaker(64 * k + 5, 24, 22, 18, 2.8)
    c.thread(c.lines(*q))
    c.stone(c.lines(*[([(32 * k, 10), (32 * k, 68)], 2.6) for k in range(4)]), BONE, 160, 1.0, 1.0, .4, 103, 1.6)
    c.gold(c.rect(-60, 11, 200, 16), 105, 1.5, 154, 2.0)
    m = c.rect(-60, -2, 200, 11)
    c.sh.put(m, (46, 34, 30))
    c.sh.solid(m)
    paint_shell(c, [scallop(12.8 * k + 6.4, 11, 6.2, 11.5, 5, 176, down=True) for k in range(10)], SAND, 184, 106, (255, 250, 236), 1.4, .6)
    return c


def panel():
    """fields of enamel in team colour, in each two serpents of gold that face a trident, frames of gold"""
    _, ImageChops, _, _ = _pil()
    c = Cell(128, 64, NIGHT, 5, True)
    c.stone(c.all(), SAND, 180, 2.0, 0, .7, 111)
    box = [[(64 * k + 5, 10), (64 * k + 59, 10), (64 * k + 59, 54), (64 * k + 5, 54)] for k in range(2)]
    m = c.mask(*box)
    c.sh.shadow(m, 3.0, .7)
    c.team(m, 112, .16, 128, 18)
    st, po = [], []
    for k in range(2):
        x = 64 * k + 32
        for s in (1, -1):
            a, b, _ = snake([(x + 24 * s, 15), (x + 15 * s, 15), (x + 13 * s, 24), (x + 21 * s, 31), (x + 22 * s, 41), (x + 14 * s, 43)], 4.6)
            st += a
            po += b
        po += trident(x, 13, 39, 7.6)
    c.gold(ImageChops.multiply(m, ImageChops.lighter(c.lines(*st), c.mask(*po))), 116, 1.0, 172, 1.6)
    c.gold(c.lines(*[(p + p[:2], 3.2) for p in box]), 113, 1.3, 158, 1.6)
    beads(c, [(64 * k, 32) for k in range(2)], 4.2)
    for y0, y1 in ((-2, 5.0), (59.0, 66)):
        c.gold(c.rect(-60, y0, 200, y1), 116, 1.4, 152, 2.0)
    return c


def cord():
    """a twisted rope, one side of it"""
    c = Cell(64, 24, (34, 26, 22), 5, True)
    c.stone(c.all(), BONE, 110, 2.0, 0, .8, 121)
    for k in range(8):
        x = 8.0 * k
        m = c.lines((F.curve([(x - 3, -3), (x + 1.5, 6), (x + 5, 14), (x + 11, 27)], 10), 6.4))
        c.stone(m, BONE, 168, 2.0, 1.2, 1.0, 122 + k % 3, .9)
    c.sh.etch(c.lines(*[(F.curve([(8.0 * k - 2, -3), (8.0 * k + 2.5, 6), (8.0 * k + 6, 14), (8.0 * k + 12, 27)], 10), .9) for k in range(8)]), .4)
    c.tint(lambda x, y: .55 * smooth(7, 0, y), (40, 30, 28))
    return c


def scales(back=None, fleck=None):
    """the skin of a serpent, from its back (top) with a row of spines to the broad plates of its belly"""
    _, ImageChops, _, ImageFilter = _pil()
    back, fleck = back or HIDE, fleck or SHELL
    c = Cell(64, 64, (8, 30, 32), 5, True)
    rnd = random.Random(13)
    for j in range(6, -1, -1):                                  # scales point to the tail (right)
        y = 15.5 + 7.8 * j
        kinds, lip = [[], []], []
        for i in range(5):
            x = 12.8 * i + (6.4 if j % 2 else 0)
            p = F.curve([(x - 3, y + 4.9), (x + 6.6, y + 4.3), (x + 11.4, y), (x + 6.6, y - 4.3), (x - 3, y - 4.9)], 12)
            kinds[1 if rnd.random() < .25 else 0].append(p)
            lip.append((p[3:-3], F.taper(1.0, .3, .3)))
        for k, polys in enumerate(kinds):
            if polys:
                m = c.mask(*polys)
                c.sh.shadow(m, 1.8, .7, 1.2, 0)
                HW.solid(c.sh, m, (back, fleck)[k], 148 - 7 * j, 2.2, 1.25, .5, 131 + 3 * j + k)
        c.sh.put(c.lines(*lip).point(lut(lambda i: i * .42)), (206, 246, 200))
    m = c.rect(-60, -2, 200, 15)
    c.stone(m, BELLY, 160, 2.0, .6, .6, 141, 2.0)
    c.sh.etch(c.lines(*[(F.curve([(8.0 * k + 3, 15), (8.0 * k, 8), (8.0 * k + 1, -2)], 8), 1.5) for k in range(-1, 9)]), .6)
    c.tint(lambda x, y: .52 * smooth(8, 0, y), (86, 62, 48), m)
    c.tint(lambda x, y: .42 * smooth(50, 64, y), (6, 26, 40))
    return c


def polyps(stops, level, tip, seed):
    """the skin of a coral: knobs in slanting rows, each with a star of feelers, pale ridges between them"""
    c = Cell(128, 80, NIGHT, 4, True)
    ImageChops, ImageFilter = _pil()[1], _pil()[3]
    c.stone(c.all(), stops, level, 2, 0, 1.0, seed)
    rnd = random.Random(seed)
    P = []
    for j in range(7):
        for i in range(8):
            P.append(((16.0 * i + (8 if j % 2 else 0) + rnd.uniform(-2.4, 2.4)) % 128, 80.0 * (j + .5) / 7 + rnd.uniform(-1.6, 1.6), rnd.uniform(3.4, 5.0)))
    ridge = c.lines(*[(F.curve([(x0, -6), (x0 + 9, 20), (x0 - 4, 48), (x0 + 6, 88)], 14), F.taper(3.0, 2.4, 2.4)) for x0 in [16.0 * k + 6 for k in range(-1, 9)]])
    c.sh.put(ridge.filter(ImageFilter.GaussianBlur(3)).point(lut(lambda i: i * .42)), tip)
    knob = c.mask(*[ringed((x + d) , y, r, 14) for x, y, r in P for d in (0, 128, -128)])
    c.sh.shadow(knob, 2.2, .74)
    c.stone(knob, stops, min(255, level + 34), 2.6, 1.3, .6, seed + 1)
    star = c.lines(*[([(x + d, y), (x + d + r * 1.25 * math.cos(a), y + r * 1.25 * math.sin(a))], F.taper(1.0, 1.5, .5)) for x, y, r in P for d in (0, 128, -128) for a in [2 * math.pi * k / 7 + x for k in range(7)]])
    c.sh.put(star.point(lut(lambda i: i * .80)), tip)
    c.sh.put(c.mask(*[ringed((x + d), y, r * .30, 8) for x, y, r in P for d in (0, 128, -128)]).point(lut(lambda i: i * .7)), stops[2][1])
    c.tint(lambda x, y: .50 * smooth(26, 0, y), stops[0][1])
    c.tint(lambda x, y: .26 * math.exp(-((y - 58) / 12.0) ** 2), tip)
    return c


def tooth():
    """a sail of shell like a giant's tooth: ribs that run to its point, rings of growth, an inlay of gold along its middle"""
    _, ImageChops, _, ImageFilter = _pil()
    c = Cell(256, 272, (40, 16, 58), 3)
    c.stone(c.all(), ORCHID, 128, 2, 0, .8, 701)
    X = lambda k, y: 128 + 128 * k * (1 - .80 * (max(0.0, y) / 272.0) ** 1.5)
    ribs = [[(X(k / 7.0, y), y) for y in range(-6, 280, 14)] for k in range(-7, 8)]
    cut = [[(X((k + .5) / 7.0, y), y) for y in range(-6, 280, 14)] for k in range(-8, 8)]
    r = c.lines(*[(q, F.taper(9.0, 7.0, 2.0)) for q in ribs])
    c.sh.put(r.filter(ImageFilter.GaussianBlur(7)).point(lut(lambda i: i * .60)), (206, 160, 232))
    c.sh.etch(c.lines(*[(q, F.taper(2.6, 2.2, .8)) for q in cut]), .62)
    c.sh.put(c.lines(*[(q, F.taper(2.0, 1.6, .6)) for q in ribs]).point(lut(lambda i: i * .60)), (255, 236, 252))
    rings = []
    y = 6.0
    while y < 268:
        rings.append((F.curve([(-4, y + 26), (60, y + 6), (128, y), (196, y + 6), (260, y + 26)], 24), 1.7))
        y += 9.0 + y * .022
    c.sh.etch(c.lines(*rings), .34)
    c.tint(lambda x, y: .62 * smooth(120, 272, y), (244, 176, 170))
    c.tint(lambda x, y: .42 * math.exp(-((y - 96) / 26.0) ** 2), (74, 150, 178))
    c.tint(lambda x, y: .66 * smooth(56, 0, y), (28, 10, 46))
    c.tint(lambda x, y: .40 * smooth(.62, 1.0, abs(x - 128) / max(6.0, X(1, y) - 128)), (30, 8, 52))
    # the inlay: the eye of the queen over a trident
    w = [([(128, 24), (128, 168)], F.taper(4.0, 3.4, 2.4))]
    for s in (1, -1):
        Q = lambda d: 128 + s * d
        w += [(F.curve([(Q(0), 40), (Q(16), 48), (Q(22), 66), (Q(14), 80), (Q(6), 74)], 14), F.taper(3.2, 2.8, 1.2)), (F.curve([(Q(0), 150), (Q(20), 156), (Q(26), 180), (Q(20), 204)], 12), F.taper(3.6, 3.2, 1.2)),
              (F.curve([(Q(8), 116), (Q(30), 126), (Q(44), 116), (Q(40), 102), (Q(30), 106)], 14), F.taper(3.0, 2.6, 1.2)), (F.curve([(Q(8), 100), (Q(24), 88), (Q(38), 84), (Q(50), 92)], 12), F.taper(2.6, 2.4, 1.0))]
    w.append(([(128, 160), (128, 226)], F.taper(4.4, 3.8, .8)))
    c.gold(c.lines(*w), 703, 1.6, 168, 3.0)
    o = [(128 + 24 * math.cos(math.pi * i / 16), 108 + 11 * math.sin(math.pi * i / 16)) for i in range(32)]
    c.gold(c.mask(o), 704, 1.8, 166, 3.0)
    e = c.mask([(128 + 19 * math.cos(math.pi * i / 16), 108 + 7.6 * math.sin(math.pi * i / 16)) for i in range(32)])
    c.sh.put(e, (236, 150, 44))
    c.sh.put(c.mask([(128 + 12 * math.cos(math.pi * i / 16), 107 + 4.6 * math.sin(math.pi * i / 16)) for i in range(32)]), (255, 208, 104))
    c.light.paste((120, 62, 10), (0, 0), e)
    c.sh.put(c.mask([(128 + 2.4 * math.cos(math.pi * i / 8), 108 + 7 * math.sin(math.pi * i / 8)) for i in range(16)]), (12, 4, 30))
    c.gold(c.rect(-4, -4, 260, 7), 705, 2.0, 156, 3.0)
    return c


def clam():
    """the outside of a giant clam: great folds from its hinge (above) to its edge, rings of growth like frills, weed"""
    _, ImageChops, _, ImageFilter = _pil()
    c = Cell(160, 176, (60, 44, 40), 4)
    c.stone(c.all(), BONE, 164, 2, 0, 1.0, 711)
    folds, cuts = [], []
    for k in range(6):
        a = (k - 2.5) / 2.5
        folds.append(([(80 + 26 * a, 180), (80 + 58 * a, 90), (80 + 84 * a, -6)], F.taper(16, 13, 8)))
    for k in range(5):
        a = (k - 2.0) / 2.5
        cuts.append(([(80 + 26 * a, 180), (80 + 58 * a, 90), (80 + 84 * a, -6)], F.taper(5.0, 4.4, 2.6)))
    c.sh.put(c.lines(*folds).filter(ImageFilter.GaussianBlur(12)).point(lut(lambda i: i * .56)), (255, 246, 224))
    c.sh.etch(c.lines(*cuts), .66)
    c.sh.etch(c.lines(*[(p, F.taper(12, 10, 6)) for p, _ in cuts]).filter(ImageFilter.GaussianBlur(6)), .44)
    y, q = 4.0, []
    while y < 170:
        pts = []
        for i in range(61):
            x = -4 + 168.0 * i / 60
            a = (x - 80) / (30 + 54 * (1 - y / 176.0)) * 2.5
            pts.append((x, y + 5.0 * abs(math.sin(math.pi * (a + .5))) + 10 * ((x - 80) / 80.0) ** 2))
        q.append(pts)
        y += 9.6 + 3.0 * math.sin(y)
    c.sh.etch(c.lines(*[(p, 2.4) for p in q]), .50)
    c.sh.put(c.lines(*[([(x, y - 2.0) for x, y in p], 1.3) for p in q]).point(lut(lambda i: i * .70)), (255, 252, 238))
    c.tint(lambda x, y: .50 * smooth(46, 0, y), (206, 132, 150))
    c.tint(lambda x, y: .36 * smooth(110, 176, y), (92, 74, 62))
    c.moss(lambda x, y: .28 + .5 * smooth(90, 176, y), 712, None, 104, .9)
    rnd = random.Random(713)
    grown(c, [(rnd.uniform(14, 146), rnd.uniform(60, 168), rnd.uniform(2.2, 4.0)) for _ in range(16)], 714)
    return c


def inlay():
    """a band of dark stone with waves and shells of mother of pearl, gold between them"""
    c = Cell(256, 96, (14, 26, 36), 4, True)
    c.stone(c.all(), WET, 74, 2, 0, .8, 721)
    q = []
    for k in range(4):
        x = 64.0 * k + 32
        o, ridges, grooves = scallop(x, 26, 24, 34, 9, 172, .05)
        q.append((o, ridges, grooves))
    paint_shell(c, q, [(0, (30, 26, 44)), (90, (128, 116, 150)), (160, (206, 194, 214)), (255, (255, 252, 255))], 168, 722, (255, 255, 255), 2.4, 1.0, .5)
    beads(c, [(64.0 * k, 44) for k in range(5)], 5.4)
    w = []
    for k in range(-1, 5):
        x = 64.0 * k
        w += [(F.curve([(x, 14), (x + 16, 22), (x + 32, 16), (x + 40, 8), (x + 32, 4), (x + 27, 9)], 14), F.taper(2.6, 2.4, 1.2)), (F.curve([(x + 32, 78), (x + 44, 86), (x + 56, 78), (x + 64, 74), (x + 78, 80)], 14), F.taper(2.6, 2.4, 1.4))]
    c.gold(c.lines(*w), 723, 1.2, 168, 2.0)
    c.gold(c.rect(-60, -2, 320, 4.5), 724, 1.6, 156, 2.4)
    c.gold(c.rect(-60, 91.5, 320, 98), 725, 1.6, 156, 2.4)
    return c


def bronzebar():
    """the profile of a bar of old bronze"""
    c = Cell(64, 32, (30, 20, 14), 5, True)
    look = [(0, 60), (5, 86), (10, 132), (15, 172), (19, 196), (22, 150), (25, 82), (27, 122), (32, 168)]
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: q['a'] + q['b'] - 128.0, a=_rows(c, 32, look).convert('F'), b=F.noise(c.sh.size, 14, 85, 22).convert('F'))), BRONZE)
    c.moss(lambda x, y: .52 + .3 * math.exp(-((y - 24.5) / 3.0) ** 2) - .2 * math.exp(-((y - 17) / 5.0) ** 2), 86, PATINA, 124, .8)
    c.gold(c.dots([(16.0 * k + 8, 8.0) for k in range(4)], 2.6), 87, 1.0, 180, 1.4)
    return c


def _rows(c, h, look):
    """the light over the height of a strip: [(y, level)]"""
    Image = _pil()[0]
    w, hh = c.sh.size
    col = Image.new('L', (1, hh))
    d = []
    for j in range(hh):
        y = h * (1 - (j + .5) / hh)
        for (a, u), (b, v) in zip(look, look[1:]):
            if a <= y <= b:
                k = u + (v - u) * (y - a) / float(b - a)
        d.append(int(k))
    col.putdata(d)
    return col.resize((w, hh))


def arm():
    """the skin of a tentacle, from its back (top) to its suckers"""
    c = Cell(64, 48, NIGHT, 5, True)
    c.stone(c.all(), VIOLA, 122, 2.0, 0, 1.0, 151)
    rnd = random.Random(15)
    c.sh.put(c.mask(*[ringed(rnd.uniform(0, 64), rnd.uniform(22, 48), rnd.uniform(1.0, 3.2), 12) for _ in range(26)]).filter(_pil()[3].GaussianBlur(3)).point(lut(lambda i: i * .55)), (74, 28, 104))
    c.sh.put(c.mask(*[ringed(rnd.uniform(0, 64), rnd.uniform(24, 48), rnd.uniform(.5, 1.2), 10) for _ in range(40)]).point(lut(lambda i: i * .5)), (236, 186, 232))
    c.tint(lambda x, y: .68 * smooth(22, 10, y), (238, 196, 206))
    c.tint(lambda x, y: .40 * smooth(34, 48, y), (50, 20, 78))
    for y, r in ((8.0, 6.2),):
        q = [(16.0 * k + 8, y) for k in range(4)]
        c.stone(c.dots(q, r), BONE, 196, 1.7, 1.2, .4, 152, 1.6)
        c.sh.put(c.dots(q, r * .60), (150, 84, 116))
        c.sh.put(c.dots(q, r * .34), (84, 38, 70))
        c.sh.put(c.dots([(a - 2.1, b + 2.5) for a, b in q], r * .16), (255, 250, 250))
    q = [(16.0 * k, 16.5) for k in range(4)]
    c.stone(c.dots(q, 3.0), BONE, 184, 1.2, 1.2, .4, 153, 1.0)
    c.sh.put(c.dots(q, 1.6), (128, 66, 100))
    return c


# --------------------------------------------------------------------------- single pieces
def eye(c, cx, cy, s, seed=1, arms=True):
    """the eye of Azshara among eight tentacles of gold, s: how far they reach"""
    if arms:
        q = []
        for k in range(4):
            for f in (1, -1):
                a = (24, 58, 122, 156)[k]
                a = math.radians(a if f > 0 else -a)
                P = lambda r, o: (cx + s * (r * math.cos(a) - o * math.sin(a)), cy + s * (r * math.sin(a) + o * math.cos(a)))
                side = (1 if k > 1 else -1) * f
                q += _scroll([P(.34, 0), P(.56, .10 * side), P(.74, .02 * side)], s * .15, 1.2, s * .105, -side)
        c.gold(c.lines(*q), seed, s * .035, 172, s * .06)
    lid = F.curve([(cx - s * .56, cy), (cx - s * .28, cy + s * .24), (cx, cy + s * .31), (cx + s * .28, cy + s * .24), (cx + s * .56, cy)], 20)
    low = F.curve([(cx + s * .56, cy), (cx + s * .27, cy - s * .20), (cx, cy - s * .26), (cx - s * .27, cy - s * .20), (cx - s * .56, cy)], 20)
    e = c.mask(lid + low)
    c.sh.shadow(e, s * .06, .8)
    c.sh.solid(e)
    c.dark(e)
    c.sh.put(e, (252, 238, 214))
    for r, col in ((.225, (150, 40, 26)), (.19, (246, 142, 40)), (.13, (255, 214, 110))):
        c.sh.put(c.mask(ringed(cx, cy + s * .02, s * r, 40)), col)
    c.sh.put(c.mask([(cx - s * .045, cy + s * .02), (cx, cy + s * .20), (cx + s * .045, cy + s * .02), (cx, cy - s * .16)]), (30, 8, 14))
    c.light.paste((150, 78, 24), (0, 0), c.mask(ringed(cx, cy + s * .02, s * .21, 40)))
    c.gold(c.lines((lid, s * .11), (low, s * .085)), seed + 1, s * .03, 182, s * .05)


def door():
    """two leaves of green bronze under a bell shaped arch, coiled serpents on them, the light of the deep in the gap"""
    _, ImageChops, _, _ = _pil()
    c = Cell(232, 320, NIGHT, 3)
    c.stone(c.all(), SAND, 166, 2.0, 0, .9, 121)
    o = ogee(116, 104, -6, 156, 314)
    c.stone(c.mask(o), SAND, 194, 4.0, 1.0, .6, 122, 6.0)
    i1 = HA.inside(o, 116, 104, -6, 314, 14)
    m = c.mask(i1)
    c.sh.shadow(m, 6, .8)
    HW.solid(c.sh, m, PATINA, 92, 6.0, .55, 1.0, 123)
    c.sh.solid(m)
    c.dark(m)
    c.tint(lambda x, y: .36 * smooth(190, 300, y) + .34 * smooth(50, 0, y), (4, 20, 30), m)
    q = [([(116 + s * d, -4), (116 + s * d, 320)], w) for s in (1, -1) for d, w in ((8, 5.0), (84, 4.4))]
    q += [([(24, y), (208, y)], 7.0) for y in (22, 92, 212)]
    HW_ = ImageChops.multiply(m, c.lines(*q))
    c.sh.shadow(HW_, 2.4, .75)
    c.sh.put(HW_, F.relief(HW_, 6.0, BRONZE, 1.2, 150, 9, 124))
    c.gold(ImageChops.multiply(m, c.dots([(116 + s * d, y) for s in (1, -1) for d in (8, 27, 46, 65, 84) for y in (22, 92, 212)], 2.9)), 125, 1.2, 186, 1.6)
    st, po, eyes = [], [], []
    for s in (1, -1):
        X = lambda d: 116 + s * d
        a, b, e = snake([(X(70), 106), (X(30), 104), (X(24), 128), (X(62), 138), (X(68), 164), (X(34), 172), (X(28), 190), (X(48), 200)], 13.0)
        st += a
        po += b
        eyes.append(e)
        a, b, _ = snake([(X(26), 34), (X(64), 34), (X(66), 54), (X(34), 58), (X(30), 76), (X(56), 80)], 7.6)
        st += a
        po += b
    g = ImageChops.multiply(m, ImageChops.lighter(c.lines(*st), c.mask(*po)))
    c.gold(g, 126, 2.4, 166, 4.0)
    c.sh.put(c.dots(eyes, 2.8), (255, 120, 60))
    eye(c, 116, 252, 44, 127)
    for s in (1, -1):
        c.gold(c.lines((ringed(116 + s * 20, 118, 9, 30), 3.6)), 128, 1.2, 180, 3.0)
    g = ImageChops.multiply(m, c.lines(([(116, 0), (116, 212)], F.taper(3.6, 3.0, 1.0))))
    c.burn(g, 6.0, (24, 170, 190), (220, 255, 246), .95)
    c.gold(c.lines((i1, 6.0)), 129, 2.2, 158, 4.0)
    beads(c, [(x + (116 - x) * .055, y - 5.5 * max(0.0, (y - 150) / 164.0)) for x, y in (o[1:][3 * k] for k in range(1, 17))], 4.4)
    c.gold(c.lines((o, 5.0)), 130, 2.0, 152, 3.0)
    return c


def banner():
    """the banner of Nazjatar in team colour: the eye of the queen over a trident, breaking waves at its foot"""
    c = Cell(168, 336, NIGHT, 3)
    m = c.all()
    c.team(m, 131, .15, 122, 12)
    folds = c.lines(*[(F.curve([(x, -4), (x + 5, 160), (x * .97 + 3, 340)], 12), 9) for x in (26, 62, 104, 142)])
    c.sh.put(folds.filter(_pil()[3].GaussianBlur(18)).point(lut(lambda i: i * .42)), (6, 5, 12))
    c.thread(c.mask(*[p for j in range(5) for i in range(5) for p in (F.moon(28 * i + (14 if j % 2 else 0) + 28, 304 - 17 * j, 5.6, 170, 2.0, 270, 20),)]), (236, 230, 214), .5)
    eye(c, 84, 206, 62, 132)
    c.thread(c.mask(*trident(84, 62, 92, 25)), (250, 228, 170), 1.0)
    q = []
    for k in range(4):
        q += breaker(36 * k + 14, 30, 38, 28, 5.0)
    c.thread(c.lines(*q), (238, 232, 214), .85)
    hem = c.sh.mask([(-1, -1), (169, -1), (169, 337), (-1, 337)], hole=[[(9, 26), (159, 26), (159, 322), (9, 322)]])
    c.gold(hem, 133, 2.2, 146, 4.0)
    c.sh.etch(c.lines(([(4.5, 0), (4.5, 336)], 1.2), ([(163.5, 0), (163.5, 336)], 1.2), ([(0, 21.0), (168, 21.0)], 1.2)), .6)
    paint_shell(c, [scallop(24.0 * k + 12, 21, 11.6, 21, 7, 176, down=True) for k in range(7)], SAND, 180, 134, (255, 250, 236), 1.6, .8)
    beads(c, [(24.0 * k + 12, 20) for k in range(7)], 3.4)
    return c


def carpet():
    """a runner in team colour, gold at its sides, serpents and shells along it; repeats along its length"""
    c = Cell(112, 224, NIGHT, 4)
    c.team(c.all(), 141, .15, 112, 22)
    q, p = [], []
    for y in (0, 112, 224):
        for s in (1, -1):
            X = lambda d: 56 + s * d
            a, b, _ = snake([(X(36), y - 34), (X(14), y - 36), (X(12), y - 14), (X(32), y - 8), (X(32), y + 12), (X(14), y + 16)], 5.0)
            q += a
            p += b
    c.thread(c.lines(*q))
    c.thread(c.mask(*p))
    for y in (56, 168):
        o, r, g = scallop(56, y - 16, 22, 33, 9, 168)
        c.thread(c.mask(o), (250, 232, 190), 1.0)
        c.sh.etch(c.lines(*[(l, 1.3) for l in g]), .7)
    for x0, x1 in ((-1, 12), (100, 113)):
        c.gold(c.rect(x0, -2, x1, 226), 142, 1.8, 148, 3.0)
    c.sh.etch(c.lines(*[(F.curve([(x, 14 * k), (x + 3.4, 14 * k + 7), (x, 14 * k + 14)], 6), 1.2) for x in (4.0, 104.2) for k in range(-1, 17)]), .6)
    return c


def emblem():
    c = Cell(112, 112, NIGHT, 5)
    c.gold(c.mask(ringed(56, 56, 55)), 151, 3.0, 154, 0)
    m = c.mask(ringed(56, 56, 46))
    c.sh.shadow(m, 3, .8)
    c.enamel(m, SHELL, 78, 152, 4.0)
    c.gold(c.lines((ringed(56, 56, 46), 2.0)), 153, .8, 172, 1.0)
    beads(c, [(56 + 50.6 * math.cos(2 * math.pi * k / 20), 56 + 50.6 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 3.0)
    eye(c, 56, 56, 46, 155)
    return c


def floor():
    """a quarter of a round floor: a sun of nacre in a whirl of waves, a ring of shells, mosaic, slabs that run outwards"""
    _, ImageChops, _, _ = _pil()
    c = Cell(512, 512, NIGHT, 2)
    P = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    arc = lambda r, a0=-4.0, a1=94.0, n=48: [P(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    ring = lambda r0, r1: c.sh.mask(arc(r1) + arc(r0)[::-1])
    c.stone(c.all(), WET, 54, 2, 0, .8, 161)
    rnd = random.Random(16)
    for j, (r0, r1, n, stops, lv) in enumerate(((186, 262, 6, SAND, 172), (330, 404, 8, SAND, 166), (406, 484, 9, WET, 150), (486, 570, 10, SAND, 154), (572, 740, 11, WET, 140))):
        for k in range(n + 1):                                  # joints alike on both sides of the mirror
            a0, a1 = 90.0 * (k - .5) / n, 90.0 * (k + .5) / n
            g = math.degrees(1.6 / r0)
            m = c.sh.mask(arc(r1 - 1.5, a0 + g, a1 - g, 8) + arc(r0 + 1.5, a0 + g, a1 - g, 8)[::-1])
            c.stone(m, stops, lv + rnd.randint(-10, 9), 2.2, .9, 1.1, 162 + 13 * j + k)
    noise = HE.tile_noise(128, 128, 6, 6, 163)
    c.moss(lambda x, y: .84 * smooth(.54, .80, noise[int(y / 4) % 128][int(x / 4) % 128]) if math.hypot(x, y) > 186 else 0, 165, None, 100, .8)
    # the middle: nacre, then waves that whirl around it
    c.enamel(ring(0, 118), SHELL, 74, 164)
    q = []
    for k in range(-1, 7):                                      # each starts at the rim of the middle and bends outwards
        a = 18.0 * k
        q.append((F.curve([P(34, a), P(58, a + 7), P(84, a + 20), P(108, a + 40)], 14), F.taper(10.0, 9.0, 1.2)))
    c.stone(ImageChops.multiply(ring(30, 114), c.sh.strokes(q)), SAND, 188, 2.0, 1.1, .5, 165, 2.0)
    q = [(F.curve([P(38, a + 9), P(60, a + 16), P(84, a + 29), P(106, a + 48)], 14), F.taper(4.0, 3.4, .8)) for a in [18.0 * k for k in range(-2, 7)]]
    c.sh.put(ImageChops.multiply(ring(32, 114), c.sh.strokes(q)), (112, 214, 206))
    c.gold(ring(0, 33), 166, 3.0, 172, 2.0)
    c.sh.put(ring(0, 25), TA.ramp(F.noise(c.sh.size, 22, 167, 60), [(0, (180, 140, 170)), (110, (236, 208, 214)), (150, (246, 240, 232)), (255, (170, 226, 222))]))
    c.gold(ring(115, 127), 168, 2.4, 154, 3.0)
    # shells
    c.enamel(ring(127, 184), SHELL, 60, 169)
    n = 9
    for k in range(n + 1):
        a = 90.0 * k / n
        o, r, g = scallop(0, 0, 21, 50, 7, 160)
        t = lambda l: [(P(130 + y, a)[0] - x * math.sin(math.radians(a)), P(130 + y, a)[1] + x * math.cos(math.radians(a))) for x, y in l]
        paint_shell(c, [(t(o), [t(l) for l in r], [t(l) for l in g])], (SAND, ORCHID)[k % 2], (184, 158)[k % 2], 170 + k, (255, 248, 232), 2.4, 1.2)
    c.gold(ring(182, 189), 171, 1.6, 156, 2.0)
    # mosaic: waves of small stones
    c.enamel(ring(264, 328), AQUA, 70, 172)
    q = [[], [], []]
    for j, r in enumerate(range(270, 326, 9)):
        m_ = int(round(r * math.pi / 2 / 9.4))
        for k in range(-1, m_ + 1):
            a = 90.0 * (k + .5) / m_
            w = 296 + 17 * math.cos(math.radians(a * 24))
            lit = 0 if abs(r - w) < 7.5 else 1 if r < w else 2
            p = [P(r - 3.9, a - 1.62 * 270 / r * .52), P(r - 3.9, a + 1.62 * 270 / r * .52), P(r + 3.9, a + 1.62 * 270 / r * .52), P(r + 3.9, a - 1.62 * 270 / r * .52)]
            q[lit].append([(x + rnd.uniform(-.5, .5), y + rnd.uniform(-.5, .5)) for x, y in p])
    for polys, stops, lv in ((q[0], SAND, 206), (q[1], SHELL, 138), (q[2], AQUA, 122)):
        c.stone(c.sh.mask(*polys), stops, lv, 1.2, 1.0, 1.4, 173, .8)
    for r0, r1 in ((260, 267), (325, 332)):
        c.gold(ring(r0, r1), 174, 1.6, 156, 1.6)
    c.gold(ring(403, 407.6), 176, 1.4, 150, 1.6)
    return c


def rose():
    """a round window: the chambers of a nautilus in gold, fire behind them"""
    _, ImageChops, _, _ = _pil()
    c = Cell(176, 176, NIGHT, 4)
    cx = 88
    c.stone(c.all(), SAND, 172, 2, 0, .8, 181)
    c.stone(c.mask(ringed(cx, cx, 86)), SAND, 200, 4.0, 1.0, .5, 182, 4.0)
    m = c.mask(ringed(cx, cx, 72))
    c.sh.put(m, (40, 18, 16))
    P = lambda r, a: (cx + r * math.cos(math.radians(a)), cx + r * math.sin(math.radians(a)))
    c.glass(c.mask(ringed(cx, cx, 70)), flames(88, 88, 7), .46)
    grow = lambda a: 70 * math.exp(-.185 * math.radians(a) * .97)       # one turn: a third of the size
    sp = [P(grow(a), 90 - a) for a in range(0, 1000, 8)]
    q = [(sp, lambda f: 5.4 * (1 - f) + 1.0)]
    for a in range(0, 620, 26):                                 # the walls of the chambers
        r0, r1 = grow(a), grow(a + 360)
        q.append((F.curve([P(r0, 90 - a), P((r0 + r1) / 2, 90 - a + 9), P(r1, 90 - a)], 8), 3.2 * (r0 / 70.0) ** .6 + .4))
    c.gold(ImageChops.multiply(m, c.lines(*q)), 183, 1.2, 160, 1.8)
    beads(c, [P(1.5, 0)], 5.6)
    c.gold(c.lines((ringed(cx, cx, 72), 6.0)), 184, 1.8, 160, 3.0)
    beads(c, [P(79.4, 18 * k) for k in range(20)], 3.6)
    return c


def window(light=FIRE, bars=CORAL, level=96):
    """a slim window like a bell with a branch of coral before the light"""
    _, ImageChops, _, _ = _pil()
    c = Cell(96, 176, NIGHT, 4)
    c.stone(c.all(), SAND, 172, 2, 0, .8, 191)
    o = ogee(48, 41, 2, 92, 172)
    c.stone(c.mask(o), SAND, 202, 3.6, 1.0, .5, 192, 3.0)
    i1, i2 = HA.inside(o, 48, 41, 2, 172, 7), HA.inside(o, 48, 41, 2, 172, 9.5)
    c.sh.put(c.mask(i1), (40, 18, 16))
    g = c.mask(i2)
    c.glass(g, flames(48, 88, 9, stops=light), .50)
    q = [(F.curve([(48, 6), (46, 50), (50, 96), (48, 140)], 12), F.taper(6.0, 5.6, 1.6))]
    for s in (1, -1):
        X = lambda d: 48 + s * d
        q += [(F.curve([(48, 30), (X(12), 48), (X(18), 74), (X(33), 92)], 12), F.taper(4.4, 4.0, 1.0)), (F.curve([(X(14), 56), (X(24), 58), (X(37), 50)], 8), F.taper(3.2, 2.8, .8)), (F.curve([(49, 80), (X(10), 98), (X(12), 116), (X(24), 130)], 10), F.taper(3.6, 3.2, .8))]
    c.stone(ImageChops.multiply(g, c.lines(*q)), bars, level, 1.2, 1.1, .5, 193, 1.4)
    c.gold(c.lines((i1, 3.6)), 195, 1.4, 162, 2.0)
    return c


def fan():
    """a great scallop: cream at its hinge, rose and violet towards the rim"""
    c = Cell(256, 256, (120, 74, 140), 3)
    c.stone(c.all(), ORCHID, 150, 2, 0, .6, 201)
    s = scallop(128, 6, 132, 248, 13, 172, .03)
    m = paint_shell(c, [s], SAND, 176, 202, (255, 248, 236), 5.0, 3.4, .62)
    d = lambda x, y: math.hypot((x - 128) / 132.0, (y - 6) / 248.0)
    c.tint(lambda x, y: .84 * smooth(.40, .96, d(x, y)), (146, 88, 176), m)
    c.tint(lambda x, y: .46 * math.exp(-((d(x, y) - .44) / .13) ** 2), (232, 134, 142), m)
    c.tint(lambda x, y: .34 * (.5 + .5 * math.cos(46 * d(x, y))) ** 3 * smooth(.2, .5, d(x, y)), (70, 34, 104), m)
    c.sh.put(_pil()[1].multiply(m, c.lines(*[(g, F.taper(5.0, .8, 4.0)) for g in s[1]]).filter(_pil()[3].GaussianBlur(4))).point(lut(lambda i: i * .34)), (255, 240, 250))
    c.gold(c.lines((s[0][:79], 6.0)), 203, 2.0, 162, 3.0)
    return c


def sail():
    """an old sail: pale cloth and broad stripes in team colour, seams, a patch or two, a trident and serpents sewn on it"""
    _, ImageChops, _, ImageFilter = _pil()
    c = Cell(256, 256, NIGHT, 3)
    w, h = c.sh.size
    weave = F.noise(c.sh.size, 3, 216, 10).convert('F')
    big = F.noise(c.sh.size, 90, 217, 26).convert('F')
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: 196.0 + (q['a'] - 128) + (q['b'] - 128), a=weave, b=big)), [(0, (60, 48, 40)), (120, (150, 128, 100)), (190, (222, 206, 172)), (255, (255, 250, 232))])
    c.sh.solid(c.all())
    st = c.mask(*[[(x, -2), (x + 34, -2), (x + 34, 258), (x, 258)] for x in (-17, 47, 175, 239)])
    c.sh.put(st, F.relief(st, 5, CLOTH, .4, 128, 14, 212))
    c.sh.clear(st, .16)
    c.sh.etch(c.lines(*[([(x, -2), (x, 258)], 1.5) for x in (17, 47, 81, 175, 209, 239)]), .46)
    c.thread(c.mask(*trident(128, 122, 118, 34)), (176, 126, 52), .96)
    q = []
    for s in (1, -1):
        a, b, _ = snake([(128 + s * 78, 74), (128 + s * 44, 70), (128 + s * 36, 96), (128 + s * 70, 112), (128 + s * 70, 142), (128 + s * 34, 150)], 9.0)
        q += [F.band(p, z) for p, z in a] + b
    c.thread(c.mask(*q), (176, 126, 52), .9)
    # folds, seams across, the stitches of its patches
    c.sh.put(c.lines(*[(F.curve([(x, -4), (x + 7, 120), (x - 5, 260)], 12), 13) for x in (32, 98, 160, 226)]).filter(ImageFilter.GaussianBlur(20)).point(lut(lambda i: i * .46)), (24, 18, 22))
    c.sh.put(c.lines(*[(F.curve([(x, -4), (x + 6, 120), (x - 4, 260)], 12), 9) for x in (12, 66, 128, 194, 246)]).filter(ImageFilter.GaussianBlur(16)).point(lut(lambda i: i * .34)), (255, 252, 240))
    c.sh.etch(c.lines(*[([(-2, y), (258, y + 1.5)], 1.7) for y in (52, 186)]), .5)
    for x, y, a in ((98, 224, 20), (160, 34, 22), (30, 118, 15)):
        m = c.mask([(x - a, y - a * .7), (x + a, y - a * .8), (x + a * .9, y + a * .7), (x - a * .9, y + a * .8)])
        c.sh.shadow(m, 1.4, .6)
        c.sh.put(m, F.relief(m, 3, [(0, (40, 30, 26)), (120, (128, 104, 80)), (200, (188, 164, 128)), (255, (236, 220, 190))], .8, 150, 20, 213))
        c.sh.solid(m)
        c.sh.etch(c.lines(*[([(x + d * a, y - a * .76), (x + d * a, y - a * .60)], 1.1) for d in (-.8, -.4, 0, .4, .8)], *[([(x + d * a, y + a * .76), (x + d * a, y + a * .60)], 1.1) for d in (-.8, -.4, 0, .4, .8)]), .7)
    c.tint(lambda x, y: .50 * smooth(34, 0, y) + .26 * smooth(230, 256, y), (52, 58, 48))
    noise = HE.tile_noise(64, 64, 4, 4, 214)
    c.moss(lambda x, y: .52 * smooth(.62, .88, noise[int(y / 4) % 64][int(x / 4) % 64]) * smooth(150, 30, y) + .5 * smooth(18, 0, y), 215)
    return c


def whorl():
    """the shell of a nautilus along its turns: cream with flames of rust and violet from the outer edge (top), ribs"""
    c = Cell(256, 96, NIGHT, 4, True)
    c.stone(c.all(), BONE, 186, 2, 0, .6, 221)
    rnd = random.Random(22)
    q = []
    for k in range(9):
        x = 256.0 * k / 9
        w = rnd.uniform(9, 13)
        q.append(F.curve([(x - w, 100), (x - w * .7 + 6, 74), (x + 12, 48), (x + 22, 22 + rnd.uniform(-6, 8)), (x + 30, 10 + rnd.uniform(-6, 6))], 16) + F.curve([(x + 30, 10), (x + 26 + 3, 24), (x + 20 + w * .4, 48), (x + 6 + w * .9, 74), (x + w, 100)], 16))
    m = c.mask(*q)
    c.sh.solid(m)
    HW.solid(c.sh, m, [(0, (24, 8, 14)), (70, (110, 40, 34)), (130, (176, 82, 58)), (190, (226, 146, 104)), (255, (255, 226, 190))], 122, 2.0, .4, .8, 222)
    c.tint(lambda x, y: .55 * smooth(56, 96, y), (92, 44, 104), m)
    c.sh.etch(c.lines(*[(F.curve([(8.0 * k - 5, 100), (8.0 * k + 6, 60), (8.0 * k + 18, 20), (8.0 * k + 22, -4)], 12), 1.3) for k in range(-1, 33)]), .30)
    c.tint(lambda x, y: .60 * smooth(20, 0, y), (70, 44, 48))
    c.tint(lambda x, y: .34 * math.exp(-((y - 72) / 9.0) ** 2), (255, 252, 244))
    return c


def horn():
    """a horn of coral: red and rough at its root (left), ivory at its tip; its back above, its belly below"""
    c = Cell(256, 48, NIGHT, 4)
    c.stone(c.all(), BONE, 182, 2, 0, .8, 231)
    rnd = random.Random(23)
    q = []
    x = 2.0
    while x < 220:
        q.append((F.curve([(x - 2, 50), (x + 3, 30), (x + 2, 14), (x - 3, -2)], 8), F.taper(1.8, 1.2, 1.2)))
        x += 5.0 + x * .035
    c.sh.etch(c.lines(*q), .46)
    c.tint(lambda x, y: .92 * smooth(170, 30, x), (204, 66, 46))
    c.sh.put(c.mask(*[ringed(rnd.uniform(0, 150), rnd.uniform(2, 46), rnd.uniform(.8, 1.6), 8) for _ in range(90)]).point(lut(lambda i: i * .6)), (255, 196, 160))
    c.tint(lambda x, y: .58 * smooth(18, 0, y), (70, 24, 34))
    c.tint(lambda x, y: .36 * math.exp(-((y - 34) / 6.0) ** 2), (255, 244, 226))
    return c


def wood():
    """grey planks of a drowned ship: gaps, nails, barnacles, weed; they run along x"""
    c = Cell(256, 112, (14, 12, 14), 4)
    w, h = c.sh.size
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] * 1.25 + 118.0, x=HA._fibres(w, h, 241, 220))), DRIFT)
    q = [([(-2, 22.4 * k), (258, 22.4 * k)], 2.6) for k in range(6)] + [([(x, 22.4 * k), (x, 22.4 * (k + 1))], 2.2) for k, x in enumerate((150, 60, 200, 100, 30))]
    c.sh.etch(c.lines(*q), 1.0)
    c.sh.put(c.lines(*[([(-2, 22.4 * k - 2.6), (258, 22.4 * k - 2.6)], 1.2) for k in range(1, 6)]).point(lut(lambda i: i * .45)), (224, 214, 192))
    c.sh.put(c.dots([(x + o, 22.4 * k + 11.2) for k, x in enumerate((150, 60, 200, 100, 30)) for o in (-7, 7)], 2.3), (34, 26, 26))
    noise = HE.tile_noise(64, 28, 5, 4, 242)
    c.moss(lambda x, y: .9 * smooth(.52, .82, noise[int(y / 4) % 28][int(x / 4) % 64]), 244)
    rnd = random.Random(24)
    grown(c, [(rnd.gauss(cx, 7), min(106, max(6, rnd.gauss(cy, 5))), rnd.uniform(1.6, 3.4)) for cx, cy in ((40, 80), (176, 28), (224, 88)) for _ in range(9)], 243)
    return c


def plates():
    """riveted plates of bronze, green runs below the rivets; repeats sideways"""
    c = Cell(256, 128, NIGHT, 4, True)
    HW.solid(c.sh, c.all(), BRONZE, 60, 2, 0, .8, 251)
    c.sh.solid(c.all())
    riv = []
    for j in range(2):
        for i in range(4):
            x0 = 64.0 * i + (32 if j else 0)
            m = c.mask([(x0 + .8, 64 * j + .8), (x0 + 63.2, 64 * j + .8), (x0 + 63.2, 64 * j + 63.2), (x0 + .8, 64 * j + 63.2)])
            c.sh.shadow(m, 1.6, .8)
            c.sh.put(m, F.relief(m, 10.0, BRONZE, 1.0, 132 + (i * 7 + j * 5) % 4 * 6, 7, 252 + 4 * j + i))
            for t in range(4):
                riv += [(x0 + 7 + 16.6 * t, 64 * j + 6), (x0 + 7 + 16.6 * t, 64 * j + 58)]
                if t in (1, 2):
                    riv += [(x0 + 6.4, 64 * j + 6 + 17.4 * t), (x0 + 57.6, 64 * j + 6 + 17.4 * t)]
    rnd = random.Random(25)
    runs = []
    for x, y in riv:
        if rnd.random() < .55:
            runs.append((F.curve([(x, y), (x + rnd.uniform(-1.5, 1.5), y - 8), (x + rnd.uniform(-2, 2), y - rnd.uniform(14, 30))], 8), F.taper(3.6, 3.0, .5)))
    c.sh.put(c.lines(*runs).filter(_pil()[3].GaussianBlur(3)).point(lut(lambda i: i * .75)), (74, 152, 130))
    noise = HE.tile_noise(64, 32, 6, 4, 253)
    c.moss(lambda x, y: .9 * smooth(.50, .80, noise[int(y / 4) % 32][int(x / 4) % 64]), 255, PATINA, 124, .8)
    c.gold(c.dots(riv, 2.5), 254, 1.2, 176, 1.6)
    return c


def chest():
    """the front of a sea chest"""
    c = Cell(64, 64, NIGHT, 6)
    w, h = c.sh.size
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] + 116.0, x=HA._fibres(w, h, 261, 160))), [(0, (22, 10, 8)), (90, (92, 50, 30)), (150, (150, 92, 54)), (255, (232, 188, 138))])
    c.sh.etch(c.lines(*[([(-2, y), (66, y)], 1.4) for y in (13, 26, 39)]), .8)
    c.gold(c.lines(([(0, 3), (64, 3)], 7), ([(0, 61), (64, 61)], 7), ([(0, 42), (64, 42)], 5), ([(4, 0), (4, 64)], 8), ([(60, 0), (60, 64)], 8), ([(21, 0), (21, 64)], 5), ([(43, 0), (43, 64)], 5)), 262, 1.4, 150, 1.6)
    c.gold(c.dots([(x, y) for x in (4, 21, 43, 60) for y in (3, 42, 61)], 1.7), 263, .8, 196, .8)
    c.gold(c.mask(ringed(32, 40, 8.6, 24)), 264, 1.6, 170, 1.6)
    c.sh.put(c.mask(ringed(32, 41, 2.4, 14), [(30.6, 34), (33.4, 34), (32.8, 41), (31.2, 41)]), (22, 12, 12))
    return c


def crate():
    c = Cell(64, 64, NIGHT, 6)
    w, h = c.sh.size
    f = lambda s, a=False: TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] + 128.0, x=HA._fibres(w, h, s, 160, a))), DRIFT)
    c.sh.rgb = f(271)
    c.sh.etch(c.lines(*[([(-2, y), (66, y)], 1.6) for y in (16, 32, 48)]), .9)
    d = c.lines(([(4, 4), (60, 60)], 9))
    c.sh.shadow(d, 1.4, .8)
    c.sh.put(d, f(272))
    m = c.lines(([(4.5, -2), (4.5, 66)], 9), ([(59.5, -2), (59.5, 66)], 9), ([(-2, 4.5), (66, 4.5)], 9), ([(-2, 59.5), (66, 59.5)], 9))
    c.sh.shadow(m, 1.6, .8)
    c.sh.put(m, f(273, True))
    c.sh.put(c.dots([(x, y) for x in (4.5, 59.5) for y in (4.5, 59.5)], 1.5), (40, 30, 28))
    return c


def staves():
    """the wall of a keg, hoops above and below; repeats sideways"""
    c = Cell(64, 64, NIGHT, 6, True)
    w, h = c.sh.size
    c.sh.rgb = TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] + 122.0, x=HA._fibres(w, h, 281, 160, True))), [(0, (20, 12, 10)), (90, (90, 60, 42)), (150, (146, 106, 74)), (255, (228, 198, 158))])
    c.sh.etch(c.lines(*[([(8 * k, -2), (8 * k, 66)], 1.4) for k in range(9)]), .9)
    m = c.lines(*[([(-60, y), (130, y)], 6.5) for y in (10, 54)])
    c.sh.shadow(m, 1.4, .8)
    c.sh.put(m, F.relief(m, 6.0, BRONZE, 1.1, 128, 12, 282))
    c.tint(lambda x, y: .3 * smooth(44, 60, y) + .3 * smooth(20, 4, y), (40, 60, 48))
    return c


def heap(coin):
    """a heap of gold coins, or of pearls"""
    c = Cell(64, 64, (58, 34, 18) if coin else (52, 44, 58), 6)
    rnd = random.Random(29 if coin else 30)
    for i in range(150 if coin else 90):
        x, y = rnd.uniform(-2, 66), rnd.uniform(-2, 66)
        if coin:
            a, t = rnd.uniform(.45, 1.0), rnd.uniform(0, math.pi)
            p = [(x + 5.4 * math.cos(q) * math.cos(t) - 5.4 * a * math.sin(q) * math.sin(t), y + 5.4 * math.cos(q) * math.sin(t) + 5.4 * a * math.sin(q) * math.cos(t)) for q in [2 * math.pi * k / 18 for k in range(18)]]
            c.gold(c.mask(p), 291 + i % 9, .9, 150 + rnd.randint(-20, 34), 1.2)
        else:
            beads(c, [(x, y)], rnd.uniform(3.4, 6.0))
    return c


def coil():
    """a coil of rope from above"""
    c = Cell(64, 64, (30, 24, 22), 6)
    for i in range(6):
        r = 28.6 - 5.0 * i
        c.stone(c.lines((ringed(32, 32, r, 60), 5.2)), BONE, 160, 2.0, 1.1, .8, 301 + i, 1.0)
        n = int(r * 1.5)
        c.sh.etch(c.lines(*[([(32 + (r - 2.4) * math.cos(a), 32 + (r - 2.4) * math.sin(a)), (32 + (r + 2.4) * math.cos(a + 2.6 / r), 32 + (r + 2.4) * math.sin(a + 2.6 / r))], 1.0) for a in [2 * math.pi * k / n for k in range(n)]]), .55)
    return c


def keg():
    """the head of a keg"""
    c = Cell(64, 64, (30, 22, 18), 6)
    w, h = c.sh.size
    m = c.mask(ringed(32, 32, 31, 50))
    c.sh.put(m, F.relief(m, 14, BRONZE, 1.0, 120, 12, 311))
    m = c.mask(ringed(32, 32, 26.5, 50))
    c.sh.shadow(m, 1.6, .8)
    c.sh.put(m, TA.ramp(TA.to_l(TA.calc(lambda q: q['x'] + 130.0, x=HA._fibres(w, h, 312, 160))), DRIFT))
    c.sh.etch(_pil()[1].multiply(m, c.lines(*[([(0, y), (64, y)], 1.4) for y in (16, 27, 38, 49)])), .9)
    c.gold(c.mask(ringed(32, 32, 4.6, 20)), 313, 1.2, 160, 1.4)
    return c


def tablet():
    """a small slab of dark stone with a burning sign"""
    c = Cell(64, 64, NIGHT, 6)
    c.stone(c.all(), WET, 74, 3.0, 0, 1.2, 321)
    c.stone(c.mask([(4, 4), (60, 4), (60, 60), (4, 60)]), WET, 96, 3.0, 1.0, 1.2, 322, 2.0)
    c.gold(c.lines(([(4, 4), (60, 4), (60, 60), (4, 60), (4, 4), (60, 4)], 3.6)), 323, 1.2, 150, 1.4)
    c.burn(c.lines(*breaker(12, 18, 40, 34, 4.4)), 4.0, (20, 160, 180), (220, 255, 246), .9)
    return c


def relief():
    """a broad picture in stone: two serpents that rise from the waves before the eye of the queen"""
    _, ImageChops, _, _ = _pil()
    c = Cell(512, 256, NIGHT, 3)
    c.stone(c.all(), WET, 88, 2, 0, .9, 331)
    rays = [[(256, 150), (256 + 420 * math.cos(math.radians(a - 3.2)), 150 + 420 * math.sin(math.radians(a - 3.2))), (256 + 420 * math.cos(math.radians(a + 3.2)), 150 + 420 * math.sin(math.radians(a + 3.2)))] for a in range(0, 181, 15)]
    c.stone(c.mask(*rays), WET, 118, 2.0, .8, .7, 332, 2.0)
    q = []
    for k in range(9):
        q += breaker(62 * k - 30, 26, 64, 52, 9.0)
    c.stone(c.lines(*q), WET, 146, 2.4, 1.1, .6, 333, 3.0)
    st, po, ey = [], [], []
    for s in (1, -1):
        X = lambda d: 256 + s * d
        a, b, e = snake([(X(246), 40), (X(196), 34), (X(170), 70), (X(214), 104), (X(206), 154), (X(150), 162), (X(128), 196), (X(156), 226), (X(120), 236), (X(96), 214)], 25.0)
        st += a
        po += b
        ey.append(e)
        for i in range(9):                                      # the comb on their backs
            f = .30 + .066 * i
            l = a[0][0]
            j = int(f * 34)
            (x0, y0), (x1, y1) = l[j], l[j + 1]
            d = math.hypot(x1 - x0, y1 - y0)
            n = ((y1 - y0) / d * s, -(x1 - x0) / d * s)
            po.append([(x0 + n[0] * 9, y0 + n[1] * 9), (x1 + n[0] * 9, y1 + n[1] * 9), (x0 + n[0] * 27, y0 + n[1] * 27)])
    m = ImageChops.lighter(c.lines(*st), c.mask(*po))
    c.stone(m, SAND, 188, 4.6, 1.15, .6, 334, 6.0)
    c.sh.etch(ImageChops.multiply(m, c.lines(*[([(6.0 * i, -4), (6.0 * i + 60, 262)], 1.0) for i in range(-12, 90)], *[([(6.0 * i + 60, -4), (6.0 * i, 262)], 1.0) for i in range(-12, 90)])), .22)
    c.sh.put(c.dots(ey, 4.0), (255, 128, 60))
    eye(c, 256, 146, 88, 335)
    q = []
    for k in range(10):
        q += breaker(54 * k - 26, 6, 56, 42, 9.0)
    c.stone(c.lines(*q), SAND, 194, 2.4, 1.1, .5, 336, 4.0)
    c.gold(c.lines(([(0, 3), (512, 3)], 8), ([(0, 253), (512, 253)], 8), ([(3, 0), (3, 256)], 8), ([(509, 0), (509, 256)], 8)), 337, 2.0, 156, 3.0)
    return c


def gauge():
    """the dial of a pump"""
    c = Cell(88, 88, NIGHT, 5)
    c.gold(c.mask(ringed(44, 44, 43)), 341, 3.0, 150, 0)
    m = c.mask(ringed(44, 44, 34))
    c.sh.shadow(m, 2.4, .85)
    c.stone(m, BONE, 206, 5.0, .7, .4, 342)
    P = lambda r, a: (44 + r * math.cos(math.radians(a)), 44 + r * math.sin(math.radians(a)))
    c.sh.put(c.lines(*[([P(24 if k % 3 else 21, 225 - 22.5 * k), P(30, 225 - 22.5 * k)], 2.0 if k % 3 else 3.0) for k in range(13)]), (34, 26, 30))
    c.sh.put(c.lines(([P(27, -45 + 5.6 * k) for k in range(12)], 5.0)), (206, 44, 30))
    c.sh.put(c.lines(([P(-8, 28), P(25, 28)], F.taper(4.0, 3.0, .6))), (24, 18, 24))
    c.gold(c.mask(ringed(44, 44, 5.0)), 343, 1.4, 176, 1.4)
    c.gold(c.dots([P(38.6, 45 * k + 22) for k in range(8)], 2.0), 344, .9, 196, 1.0)
    c.light.paste((40, 34, 24), (0, 0), m)
    return c


def grate():
    """a round vent, glowing water behind its bars"""
    _, ImageChops, _, _ = _pil()
    c = Cell(88, 88, NIGHT, 5)
    c.sh.put(c.mask(ringed(44, 44, 43)), F.relief(c.mask(ringed(44, 44, 43)), 16, BRONZE, 1.1, 130, 12, 351))
    m = c.mask(ringed(44, 44, 34))
    c.sh.shadow(m, 2.4, .85)
    c.glass(m, TA.ramp(F.noise((88, 88), 16, 352, 60), [(0, (6, 60, 80)), (110, (30, 160, 176)), (160, (130, 236, 226)), (255, (240, 255, 250))]), .7)
    b = ImageChops.multiply(m, c.lines(*[([(44 + d, 0), (44 + d, 88)], 5.0) for d in (-24, -12, 0, 12, 24)], ([(0, 44), (88, 44)], 6.0)))
    c.sh.shadow(b, 1.6, .8)
    c.sh.put(b, F.relief(b, 8, BRONZE, 1.2, 130, 10, 353))
    c.dark(b)
    P = lambda r, a: (44 + r * math.cos(math.radians(a)), 44 + r * math.sin(math.radians(a)))
    c.gold(c.dots([P(38.6, 30 * k) for k in range(12)], 2.6), 354, 1.1, 180, 1.2)
    return c


def maw():
    """the mouth of a worm of the deep: lips, two rings of teeth, a red throat"""
    c = Cell(88, 88, NIGHT, 5)
    P = lambda r, a: (44 + r * math.cos(math.radians(a)), 44 + r * math.sin(math.radians(a)))
    c.stone(c.all(), CORAL, 60, 2, 0, .8, 361)
    c.stone(c.mask(ringed(44, 44, 43)), [(0, (40, 12, 18)), (90, (150, 66, 62)), (160, (222, 140, 118)), (255, (255, 226, 204))], 142, 5.0, 1.1, .9, 362)
    c.sh.put(c.mask(ringed(44, 44, 33)), (92, 14, 22))
    c.sh.put(c.mask(ringed(44, 44, 20)), (44, 4, 14))
    c.sh.put(c.mask(ringed(44, 44, 11)), (16, 2, 10))
    for r0, r1, n, w, o in ((34, 21, 16, 5.4, 0), (22, 13, 11, 6.0, 9)):
        c.stone(c.mask(*[[P(r0, 360.0 * k / n + o - w * 1.2), P(r1, 360.0 * k / n + o), P(r0, 360.0 * k / n + o + w * 1.2)] for k in range(n)]), BONE, 202, 1.4, 1.1, .4, 363, 1.4)
    return c


def fin():
    """a web between long spines, its ragged edge above: violet to aqua"""
    c = Cell(256, 80, NIGHT, 4, True)
    c.stone(c.all(), AQUA, 120, 2, 0, .8, 371)
    c.tint(lambda x, y: .78 * smooth(66, 8, y), (92, 44, 132))
    c.tint(lambda x, y: .44 * (.5 - .5 * math.cos(2 * math.pi * x / 32.0)) ** 2, (180, 236, 236))
    c.sh.etch(c.lines(*[(F.curve([(32 * k + 16 + o, -2), (32 * k + 16 + o * 1.4, 40), (32 * k + 16 + o * 1.6, 82)], 8), .9) for k in range(8) for o in (-6, 0, 6)]), .3)
    c.stone(c.lines(*[(F.curve([(32 * k, -4), (32 * k + 1, 40), (32 * k, 84)], 8), F.taper(6.5, 6.5, 2.2)) for k in range(8)]), BONE, 172, 1.8, 1.1, .5, 372, 2.4)
    return c


def glyphs():
    """a band of dark stone with burning signs of the deep: waves, eyes, tridents by turns; repeats sideways"""
    c = Cell(256, 80, NIGHT, 4, True)
    c.stone(c.all(), WET, 70, 2, 0, 1.1, 381)
    for y in (6, 74):
        c.gold(c.rect(-60, y - 5, 400, y + 5), 382, 2.0, 150, 2.4)
    q, p = [], []
    for k in range(2):
        q += breaker(128 * k + 6, 22, 40, 34, 5.0) + breaker(128 * k + 34, 22, 40, 34, 5.0)
        p += trident(128 * k + 96, 17, 46, 11)
    m = _pil()[1].lighter(c.lines(*q), c.mask(*p))
    c.burn(m, 5.0, (18, 150, 176), (214, 255, 246), .9)
    return c


# --------------------------------------------------------------------------- how round things look
def _look(stops, base, gain, hot, power=20, rim=0.0, under=0.0, size=88):
    def look(x, y, z):
        lit = -.42 * x + .66 * y + .62 * z
        return _ramp(stops, base + gain * max(0, lit) + hot * max(0, lit) ** power + under * max(0, -y) - rim * max(0.0, .34 - z) / .34)
    return ball(size, look)


def alabaster():
    return _look(SAND, 66, 112, 34, 14, 40, 18)


def gilt():
    def look(x, y, z):
        lit = -.42 * x + .66 * y + .62 * z
        band = .5 + .5 * math.sin(7.2 * y + 2.6 * x + 1.1)
        c = _ramp(GOLD, 82 + 90 * max(0, lit) + 34 * band * (.4 + z) + 92 * max(0, lit) ** 22 + 30 * max(0, -y - .1))
        f = .42 * smooth(.30, -.25, lit)
        return tuple(a + (b - a) * f for a, b in zip(c, (58, 122, 104)))
    return ball(88, look)


def steel():
    S = [(0, (10, 16, 24)), (60, (44, 62, 78)), (120, (104, 134, 150)), (180, (180, 208, 216)), (255, (248, 255, 255))]

    def look(x, y, z):
        lit = -.42 * x + .66 * y + .62 * z
        band = .5 + .5 * math.sin(8.0 * y + 2.2 * x + .4)
        return _ramp(S, 22 + 62 * max(0, lit) + 26 * band * (.4 + z) + 104 * max(0, lit) ** 26)
    return ball(88, look)


def pearl():
    """nacre with a light of its own: rose above, aqua below"""
    def look(x, y, z):
        lit = max(0.0, -.42 * x + .66 * y + .62 * z)
        c = [188 + 30 * z, 178 + 36 * z, 190 + 26 * z]
        a = .5 + .5 * math.sin(3.4 * x + 2.2 * y + 5.0 * (1 - z))
        for j, (p, q) in enumerate(zip((26, -14, 6), (-34, 20, 20))):
            c[j] += (p * a + q * (1 - a)) * (1.15 - z)
        h = lit ** 26
        k = .70 + .32 * lit
        return tuple(min(255, v * k * (1 - h) + 255 * h) for v in c)
    im, _ = ball(88, look)
    return im, im.convert('RGB').resize((44, 44), _pil()[0].BOX).point(lut(lambda i: i * .10) * 3)


def _orb(stops, size=(64, 64), k=.45):
    im, _ = ball(64, lambda x, y, z: _ramp(stops, 34 + 220 * z ** 1.65))
    if size != (64, 64):
        im = im.resize(size, _pil()[0].BICUBIC)
    return im, im.convert('RGB').resize((size[0] // 2, size[1] // 2)).point(lut(lambda i: i * k) * 3)


def amber():
    return _orb([(0, (96, 24, 10)), (90, (216, 92, 28)), (170, (255, 184, 78)), (255, (255, 250, 214))])


def aqua():
    return _orb([(0, (2, 40, 62)), (90, (16, 136, 164)), (170, (106, 228, 224)), (255, (240, 255, 250))])


def violet():
    return _orb([(0, (40, 10, 76)), (90, (126, 50, 206)), (170, (206, 140, 250)), (255, (254, 240, 255))], (64, 48))


def egg():
    """a soft egg that glows from within, something curled up in it"""
    n = HE.tile_noise(176, 176, 9, 9, 391)

    def look(x, y, z):
        i, j = int((x + 1) * 87), int((1 - y) * 87)
        t = 44 + 170 * z ** 1.3 + 46 * (n[j][i] - .5)
        a = math.atan2(y + .04, x + .02)
        r = math.hypot(x + .02, y + .04)
        q = 0.0
        for k in range(3):                                      # something curled up: a spiral that thins out
            s_ = a + 2 * math.pi * k + 2.6
            if 0 <= s_ <= 11:
                q = max(q, math.exp(-((r - .52 + .036 * s_) / (.105 - .007 * s_)) ** 2) * smooth(0, .8, s_))
        q = max(q, math.exp(-(math.hypot(x + .50, y + .16) / .15) ** 2))
        t *= 1 - .58 * min(1.0, q)
        lit = max(0.0, -.42 * x + .66 * y + .62 * z) ** 30
        c = _ramp([(0, (40, 8, 30)), (70, (142, 34, 60)), (130, (232, 92, 70)), (190, (255, 176, 104)), (255, (255, 246, 206))], t)
        return tuple(v + (255 - v) * lit for v in c)
    im, _ = ball(88, look)
    return im, im.convert('RGB').resize((44, 44), _pil()[0].BOX).point(lut(lambda i: i * .42) * 3)


def _skin(stops, seed, base, cells_=12, spread_=40, spots=None):
    """a hide: soft light, cells of scales or spots"""
    n = HE.tile_noise(176, 176, cells_, cells_, seed)

    def look(x, y, z):
        i, j = int((x + 1) * 87), int((1 - y) * 87)
        lit = max(0.0, -.42 * x + .66 * y + .62 * z)
        c = _ramp(stops, base + 92 * lit + spread_ * (n[j][i] - .5) + 60 * lit ** 24)
        if spots:
            f = smooth(.60, .72, n[j][i]) * .7
            c = tuple(a + (b - a) * f for a, b in zip(c, spots))
        return c
    return ball(88, look)


def verdigris():
    n = HE.tile_noise(176, 176, 8, 8, 401)

    def look(x, y, z):
        i, j = int((x + 1) * 87), int((1 - y) * 87)
        lit = max(0.0, -.42 * x + .66 * y + .62 * z)
        a, b = _ramp(PATINA, 58 + 104 * lit + 40 * lit ** 18), _ramp(BRONZE, 60 + 110 * lit + 70 * lit ** 20)
        f = min(1.0, max(0.0, .10 + .75 * smooth(.45, .75, n[j][i]) + .3 * lit ** 6))
        return tuple(p + (q - p) * f for p, q in zip(a, b))
    return ball(88, look)


def corall():
    return _look(CORAL, 60, 92, 60, 14, 26, 20)


def ivory():
    return _look(BONE, 72, 104, 60, 20, 30, 22)


def nacre():
    def look(x, y, z):
        lit = max(0.0, -.42 * x + .66 * y + .62 * z)
        a = .5 + .5 * math.sin(6.0 * x + 7.0 * y + 2.0)
        c = [p + (q - p) * a for p, q in zip((246, 214, 206), (204, 232, 228))]
        k = .62 + .42 * lit
        h = .8 * lit ** 16
        return tuple(min(255, v * k * (1 - h) + 255 * h) for v in c)
    return ball(88, look)


def orchid():
    return _look(ORCHID, 70, 88, 70, 18, 26, 20)


def lagoon():
    im, li = _look(SHELL, 74, 88, 70, 18, 26, 20)
    q = _pil()[0].BICUBIC
    return im.resize((72, 88), q), li.resize((36, 44), q)


def eel():
    return _skin([(0, (4, 8, 24)), (55, (14, 34, 78)), (110, (30, 78, 140)), (160, (70, 140, 196)), (210, (160, 214, 236)), (255, (244, 254, 255))], 411, 62, 10, 34, (252, 226, 92))


def flesh():
    im, li = _skin(VIOLA, 412, 70, 12, 26)
    q = _pil()[0].BICUBIC
    return im.resize((72, 88), q), li.resize((36, 44), q)


# --------------------------------------------------------------------------- the reef: cut out
class Growth(object):
    """soft lines drawn one over the other on a clear ground: each with a dark rim, a body and a light on its left"""

    def __init__(self, w, h, fine=4):
        Image, _, ImageDraw, _ = _pil()
        self.w, self.h, self.k = w, h, fine
        self.im = Image.new('RGBA', (w * fine, h * fine), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, col):
        self.d.polygon([(x * self.k, (self.h - y) * self.k) for x, y in pts], fill=tuple(int(max(0, min(255, v))) for v in col) + (255,))

    def line(self, pts, w, stops, v, hot=.55):
        """w: its width, a number or a function"""
        wide = w if callable(w) else lambda f: w
        self.poly(F.band(pts, lambda f: wide(f) + .9), _ramp(stops, v - 62))
        self.poly(F.band(pts, wide), _ramp(stops, v))
        if hot:
            self.poly(F.band([(x - wide(i / float(len(pts) - 1)) * .20, y + wide(i / float(len(pts) - 1)) * .12) for i, (x, y) in enumerate(pts)], lambda f: wide(f) * .36), _ramp(stops, v + 60 * hot))

    def dot(self, x, y, r, col):
        k = self.k
        self.d.ellipse([(x - r) * k, (self.h - y - r) * k, (x + r) * k, (self.h - y + r) * k], fill=tuple(int(v) for v in col) + (255,))

    def done(self):
        return self.im.resize((self.w, self.h), _pil()[0].BOX)


def seafan():
    """a fan of red coral: branches that part again and again, small ones between them"""
    g = Growth(256, 256)
    rnd = random.Random(51)
    todo, tips = [], []

    def grow(x, y, a, l, w, depth):
        n = 5
        pts = [(x, y)]
        for i in range(n):
            a += rnd.uniform(-9, 9) + (90 - a) * .03
            x, y = x + l / n * math.cos(math.radians(a)), y + l / n * math.sin(math.radians(a))
            pts.append((x, y))
        todo.append((depth, pts, w, w * .72))
        r = math.hypot((x - 128) / 122.0, y / 244.0)
        if r > .97 or w < 1.3 or depth > 11:
            tips.append((x, y, w))
            return
        for s in (1, -1):
            if depth < 2 or rnd.random() < .90:
                grow(x, y, a + s * rnd.uniform(14, 28), l * rnd.uniform(.80, .97), w * rnd.uniform(.70, .80), depth + 1)
    for a, l, w in ((90, 34, 11), (60, 32, 9), (120, 32, 9), (32, 30, 7), (148, 30, 7)):
        grow(128 + (90 - a) * .10, 0, a, l, w, 0)
    for depth, pts, w0, w1 in sorted(todo, key=lambda q: -q[0]):
        g.line(pts, lambda f, a=w0, b=w1: a + (b - a) * f, CORAL, 128 - 5 * depth + 22 * (rnd.random() - .5) + 26 * (128 - pts[-1][0]) / 128.0, .7)
    for x, y, w in tips:
        g.dot(x, y, w * .75 + .6, _ramp(CORAL, 206))
    return g.done()


def kelp(hang=False):
    """broad ribbons of kelp with bladders and small leaves"""
    g = Growth(128, 256)
    rnd = random.Random(53 if hang else 52)
    for k, (x, l) in enumerate(((20, 190), (106, 206), (44, 236), (86, 246), (64, 252))):
        n = 22
        pts = [(x + 9 * math.sin(3.6 * i / n * 2 + k * 1.7) * (i / float(n)) ** .7, 2 + (l - 4) * i / n) for i in range(n + 1)]
        v = 96 + 9 * k
        for i in range(2, n - 1):                               # leaves first, the stem over them
            px, py = pts[i]
            for s in (1, -1):
                if rnd.random() < .82:
                    a = 90 - s * rnd.uniform(34, 62)
                    m = rnd.uniform(20, 32) * (1 - .45 * i / n)
                    e = [(px, py), (px + m * .5 * math.cos(math.radians(a)), py + m * .5 * math.sin(math.radians(a))), (px + m * math.cos(math.radians(a - s * 12)), py + m * math.sin(math.radians(a - s * 12)) + 3)]
                    g.line(F.curve(e, 6), F.taper(6.4 * (1 - .4 * i / n), 1.4, .4), WEED, v + rnd.uniform(-18, 26), .5)
        g.line(pts, lambda f: 3.4 * (1 - .7 * f) + .4, WEED, v + 10, .7)
        for i in range(3, n - 2, 4):
            g.dot(pts[i][0] + 3, pts[i][1], 2.6 * (1 - .4 * i / n) + .4, _ramp(BELLY, 170))
    im = g.done()
    return im.transpose(_pil()[0].FLIP_TOP_BOTTOM) if hang else im


def weed():
    return kelp(True)


def anemone():
    """a ball of soft arms with pale tips"""
    g = Growth(128, 128)
    rnd = random.Random(54)
    q = []
    for i in range(80):
        a = rnd.uniform(8, 172)
        l = rnd.uniform(34, 56) * (1.0 - .12 * abs(a - 90) / 90)
        b = rnd.uniform(-26, 26)
        x0, y0 = 64 + 18 * math.cos(math.radians(a)), 8 + 8 * math.sin(math.radians(a))
        p = [(x0, y0), (x0 + l * .5 * math.cos(math.radians(a)), y0 + l * .55 * math.sin(math.radians(a))), (x0 + l * math.cos(math.radians(a + b)), y0 + l * math.sin(math.radians(a + b)) * 1.12)]
        q.append((p, abs(a - 90), i))
    for p, o, i in sorted(q, key=lambda z: -z[1]):
        g.line(F.curve(p, 8), F.taper(5.4, 4.6, 4.0), VIOLA, 128 + rnd.uniform(-22, 16) + 26 * (64 - p[-1][0]) / 64.0, .7)
        g.dot(p[-1][0], p[-1][1], 3.0, _ramp(CORAL, 214))
    return g.done()


def sponge():
    """a cluster of yellow tubes"""
    g = Growth(128, 128)
    S = [(0, (40, 20, 12)), (60, (124, 72, 24)), (110, (196, 132, 40)), (160, (240, 190, 82)), (210, (255, 230, 156)), (255, (255, 250, 220))]
    for x, l, w, t in ((26, 70, 17, -6), (102, 78, 17, 6), (48, 104, 20, -3), (82, 112, 20, 3), (64, 88, 22, 0), (38, 50, 16, -5), (92, 46, 16, 5)):
        p = F.curve([(64 + (x - 64) * .5, 0), (x - t * .4, l * .5), (x, l)], 10)
        g.line(p, lambda f, w=w: w * (.62 + .38 * f), S, 132, .8)
        e = [(x + w * .50 * math.cos(a), l + w * .22 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(20)]]
        g.poly(e, _ramp(S, 206))
        g.poly([(x + (a - x) * .70, l + (b - l) * .66) for a, b in e], _ramp(S, 44))
    return g.done()


def grass():
    """a tuft of sea grass, wide and low"""
    g = Growth(256, 128)
    rnd = random.Random(55)
    for i in range(130):
        x = rnd.uniform(14, 242)
        l = rnd.uniform(54, 122) * (1 - .30 * abs(x - 128) / 128)
        b = rnd.uniform(-22, 22) + (x - 128) * .10
        g.line(F.curve([(x, 0), (x + b * .3, l * .55), (x + b, l)], 8), F.taper(4.4, 3.4, .5), WEED, 84 + 70 * i / 130.0 + rnd.uniform(-22, 22), .5)
    return g.done()


def net():
    """a net of ropes with knots; repeats both ways"""
    g = Growth(256, 256)
    s = 32
    for k in range(-9, 18):
        g.line([(k * s + t * 8.0, t * 8.0 - 16) for t in range(37)], 4.2, BONE, 128, .8)
    for k in range(-9, 18):
        g.line([(k * s - t * 8.0 + 256, t * 8.0 - 16) for t in range(37)], 4.2, BONE, 142, .8)
    for j in range(-1, 18):
        for i in range(-1, 10):
            x, y = i * s + (0 if j % 2 else s / 2), j * s / 2.0
            g.dot(x, y, 4.6, _ramp(BONE, 86))
            g.dot(x - .4, y + .5, 3.7, _ramp(BONE, 168))
    return g.done()


# --------------------------------------------------------------------------- pages that repeat
def stone(size=512):
    """sandstone masonry: eight courses of long blocks with worn edges, barnacles, weed in the joints; 4 pixels to a unit"""
    c = Cell(size, size, (58, 48, 46), 2, True, 40)
    rnd = random.Random(5)
    h = size / 8.0
    for j in range(8):
        w = [rnd.uniform(.70, 1.35) for _ in range(4)]
        cuts = [rnd.uniform(0, 60) + (50 if j % 2 else 0)]
        for x in w:
            cuts.append(cuts[-1] + x * size / sum(w))
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            e = lambda: rnd.uniform(.6, 3.4)
            y0, y1 = h * j + 1.4, h * (j + 1) - 1.4
            m = c.mask(F.curve([(a + e(), y0 + 6), (a + 7, y0 + e() * .5), ((a + b) / 2, y0 + e() * .4), (b - 7, y0 + e() * .5), (b - e(), y0 + 6), (b - e(), (y0 + y1) / 2), (b - e(), y1 - 6), (b - 7, y1 - e() * .5), ((a + b) / 2, y1 - e() * .4), (a + 7, y1 - e() * .5), (a + e(), y1 - 6), (a + e(), (y0 + y1) / 2)], 60, True))
            c.stone(m, SAND, 168 + rnd.randint(-13, 11), 2.6, 1.0, 1.3, 7 * j + i)
            v = []
            for _ in range(2):                                  # beds of the stone and cracks
                x, y = rnd.uniform(a, b), h * j + rnd.uniform(.2, .8) * h
                p = [(x, y)]
                for _ in range(6):
                    x, y = x + rnd.uniform(9, 17), y + rnd.uniform(-5, 5)
                    p.append((x, min(y1 - 3, max(y0 + 3, y))))
                v.append((p, F.taper(1.5, .3, .3)))
            c.sh.etch(_pil()[1].multiply(m, c.lines(*v)), .38)
    noise = HE.tile_noise(128, 128, 5, 5, 501)
    fine = HE.tile_noise(128, 128, 17, 17, 502)
    q = size / 128.0
    c.moss(lambda x, y: .86 * smooth(.50, .84, noise[int(y / q) % 128][int(x / q) % 128] * .75 + fine[int(y / q) % 128][int(x / q) % 128] * .3 + .14 * math.exp(-((y % h) / 9.0) ** 2)), 504, None, 112, .8)
    grown(c, [(rnd.gauss(cx, 11), min(size - 8, max(8, rnd.gauss(cy, 7))), rnd.uniform(2.2, 5.0)) for cx, cy in ((90, 70), (330, 196), (214, 330), (450, 420), (40, 460)) for _ in range(11)], 503)
    return c.done()[0].convert('RGB')


def deepstone(size=256):
    """dark wet blocks, four courses; 2 pixels to a unit"""
    c = Cell(size, size, (10, 18, 22), 3, True, 40)
    rnd = random.Random(6)
    h = size / 4.0
    for j in range(4):
        w = [rnd.uniform(.75, 1.3) for _ in range(3)]
        cuts = [rnd.uniform(0, 40) + (36 if j % 2 else 0)]
        for x in w:
            cuts.append(cuts[-1] + x * size / sum(w))
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            y0, y1 = h * j + 1.2, h * (j + 1) - 1.2
            e = lambda: rnd.uniform(.6, 3.0)
            m = c.mask(F.curve([(a + e(), y0 + 6), (a + 7, y0 + e() * .5), (b - 7, y0 + e() * .5), (b - e(), y0 + 6), (b - e(), y1 - 6), (b - 7, y1 - e() * .5), (a + 7, y1 - e() * .5), (a + e(), y1 - 6)], 50, True))
            c.stone(m, WET, 106 + rnd.randint(-14, 14), 3.0, 1.15, 1.5, 511 + 5 * j + i)
    noise = HE.tile_noise(64, 64, 4, 4, 512)
    c.moss(lambda x, y: .86 * smooth(.50, .80, noise[int(y / 4) % 64][int(x / 4) % 64]), 514, None, 86, .8)
    grown(c, [(rnd.gauss(cx, 7), min(size - 6, max(6, rnd.gauss(cy, 5))), rnd.uniform(1.6, 3.4)) for cx, cy in ((60, 40), (190, 150), (110, 220)) for _ in range(8)], 513)
    return c.done()[0].convert('RGB')


def roof(size=256):
    """scallop shells as roof tiles; 4 pixels to a unit"""
    n, rows = 8, 13
    h = size / 10.0
    c = Cell(size, 333, (4, 18, 26), 4, True, 40)               # thirteen rows of tiles
    rnd0 = random.Random(7)
    kind = {(i, j): rnd0.choice((0, 0, 0, 0, 1, 1, 2)) for i in range(n) for j in range(10)}
    _tiles(c, [(h * j, h) for j in range(-2, rows + 1)], n, size, 8, lambda rnd, i, j: kind[(i, (j - 2) % 10)], shadow=3.0)
    im = c.done()[0].convert('RGB')
    y = int(round(333 - 1.5 * h - size))
    return im.crop((0, y, size, y + size))                      # ten rows further on it is the same again


def water(size=256):
    """light that runs over shallow water"""
    return HE.core_art(size, 27, [(0, (2, 34, 52)), (.25, (6, 74, 98)), (.45, (16, 124, 144)), (.62, (52, 174, 180)), (.78, (140, 226, 216)), (.92, (224, 252, 240)), (1.0, (255, 255, 255))], .04, .55)


def gem():
    """facets side by side, dark to bright, clear at the tip: aquamarine above, amber below"""
    Image = _pil()[0]
    V = [(0, (2, 26, 40)), (.18, (6, 78, 100)), (.36, (18, 138, 154)), (.54, (62, 196, 194)), (.70, (140, 234, 220)), (.84, (212, 252, 238)), (1.0, (252, 255, 252))]
    B = [(0, (44, 8, 10)), (.18, (126, 32, 18)), (.36, (206, 82, 28)), (.54, (246, 142, 52)), (.70, (255, 196, 106)), (.84, (255, 232, 180)), (1.0, (255, 252, 236))]
    out = Image.new('RGB', (256, 512))
    for q, stops in enumerate((V, B)):
        for c, (lo, hi) in enumerate(((.10, .58), (.20, .74), (.30, .86), (.42, 1.0))):
            n, m = HE.tile_noise(64, 256, 3, 7, 540 + c), HE.tile_noise(64, 256, 5, 16, 560 + c)
            d = []
            for y in range(256):
                v = 1 - (y + .5) / 256
                for x in range(64):
                    u = abs((x + .5) / 32.0 - 1)
                    t = lo + (hi - lo) * (v ** 1.15 * .95 + .05) + .16 * (n[y][x] - .5) + .10 * (m[y][x] - .5) + .16 * smooth(.72, 1.0, u) * (.35 + v)
                    d.append(int(max(0.0, min(1.0, t)) * 255))
            im = Image.new('L', (64, 256))
            im.putdata(d)
            im = TA.ramp(im, [(int(round(a * 255)), k) for a, k in stops])
            cell = Cell(64, 256, (0, 0, 0), 2)
            cell.sh.rgb = im.resize((128, 512), Image.BICUBIC)
            rnd = random.Random(70 + c)
            a, b = [], []
            for i in range(7):                                  # breaks inside, as thin planes of light
                y0 = 256 * (i + rnd.uniform(.1, .9)) / 7
                p, r = (rnd.uniform(-2, 18), y0), (rnd.uniform(38, 66), y0 + rnd.uniform(-26, 40))
                a.append(([p, r], F.taper(2.0, .2, .2)))
                b.append([p, r, (r[0], r[1] - rnd.uniform(8, 26)), (p[0], p[1] - rnd.uniform(3, 12))])
            cell.sh.put(cell.mask(*b).point(lut(lambda i: i * .16)), stops[-1][1])
            cell.sh.put(cell.lines(*a).point(lut(lambda i: i * .5)), stops[-1][1])
            out.paste(cell.done()[0].convert('RGB'), (64 * c, 256 * q))
    return out


def lights(size=256):
    """added light: a halo (upper left), a star below it, a beam that fades at its sides and its end, and right of that the
    halo of a lamp and the halo of deep water"""
    Image = _pil()[0]
    out = Image.new('RGB', (size, size))
    s = size // 2

    def paint(fn, stops, box):
        w, h = box[2], box[3]
        im = Image.new('L', (w, h))
        im.putdata([int(255 * max(0.0, min(1.0, fn((x + .5) / w * 2 - 1, 1 - (y + .5) / h * 2)))) for y in range(h) for x in range(w)])
        out.paste(TA.ramp(im, stops), box[:2])
    W = [(0, (0, 0, 0)), (60, (26, 50, 62)), (130, (100, 158, 168)), (200, (196, 236, 232)), (255, (255, 255, 255))]
    halo = lambda x, y: math.exp(-(math.hypot(x, y) / .30) ** 2) * .8 + .36 * math.exp(-(math.hypot(x, y) / .52) ** 2) * max(0, 1 - math.hypot(x, y))
    paint(halo, W, (0, 0, s, s))
    paint(lambda x, y: math.exp(-(x / .42) ** 2) * (1 - abs(x)) * smooth(-1.0, -.2, -y) * smooth(1.0, .82, -y) * .95, W, (s, 0, s // 2, size))
    paint(halo, [(0, (0, 0, 0)), (60, (84, 34, 8)), (130, (204, 104, 28)), (200, (255, 190, 96)), (255, (255, 240, 206))], (s + s // 2, 0, s // 2, s // 2))
    paint(halo, [(0, (0, 0, 0)), (60, (2, 52, 62)), (130, (14, 142, 156)), (200, (118, 230, 220)), (255, (240, 255, 250))], (s + s // 2, s // 2, s // 2, s // 2))

    def ray(x, y):
        r = math.hypot(x, y)
        cross = math.exp(-abs(x) * 26) * math.exp(-abs(y) * 2.6) + math.exp(-abs(y) * 26) * math.exp(-abs(x) * 2.6)
        return (cross * .9 + .7 * math.exp(-(r / .16) ** 2)) * max(0, 1 - r) ** .6
    paint(ray, W, (0, s, s, s))
    return out


def whirl(size=256):
    """a whirlpool from above: arms of foam that wind inwards, a rim of spray; added"""
    Image = _pil()[0]
    n = HE.tile_noise(512, 64, 40, 5, 571)
    im = Image.new('L', (size, size))
    d = []
    for y in range(size):
        for x in range(size):
            u, v = (x + .5) / size * 2 - 1, 1 - (y + .5) / size * 2
            r, a = math.hypot(u, v), math.atan2(v, u) / (2 * math.pi) % 1.0
            if r >= 1:
                d.append(0)
                continue
            t = (a * 5 + 2.6 * math.log(r + .04)) % 1.0         # five arms
            k = n[int(r * 63)][int((a + .42 * math.log(r + .04)) * 512) % 512]
            arms = max(0.0, 1 - abs(t - .5) / (.10 + .26 * k)) ** 1.2
            env = smooth(.03, .16, r) * (1 - smooth(.80, .99, r))
            rim = math.exp(-((r - .86) / .045) ** 2) * (.35 + .9 * k)
            d.append(int(255 * min(1.0, env * (.10 + .80 * arms * (.55 + .6 * k)) + rim * .75 + .5 * math.exp(-(r / .07) ** 2))))
    im.putdata(d)
    return TA.ramp(im, [(0, (0, 0, 0)), (50, (2, 34, 46)), (110, (10, 108, 126)), (170, (72, 200, 200)), (220, (190, 246, 236)), (255, (255, 255, 255))])


# --------------------------------------------------------------------------- the pages
STRIPS = (('gore', gore, 8, .12), ('bay', bay, 8, .08), ('shaft', shaft, 16, .08), ('frieze', frieze, 8, .08), ('lotus', lotus, 8, .08), ('steps', steps, 4, .12), ('gold', goldbar, 16, .10), ('rib', rib, 4, .06),
          ('awning', awning, 8, .06), ('panel', panel, 8, .06), ('cord', cord, 16, .10), ('scales', scales, 16, .10), ('arm', arm, 16, .10))
PIECES = (('door', door), ('banner', banner), ('carpet', carpet), ('emblem', emblem), ('floor', floor), ('rose', rose), ('window', window), ('alabaster', alabaster), ('gilt', gilt), ('steel', steel), ('pearl', pearl),
          ('amber', amber), ('aqua', aqua), ('violet', violet), ('fan', fan), ('sail', sail), ('whorl', whorl), ('horn', horn), ('wood', wood), ('plates', plates), ('chest', chest), ('crate', crate), ('staves', staves),
          ('coins', lambda: heap(True)), ('pearls', lambda: heap(False)), ('coil', coil), ('keg', keg), ('tablet', tablet), ('relief', relief), ('verdigris', verdigris), ('corall', corall), ('ivory', ivory), ('nacre', nacre),
          ('orchid', orchid), ('lagoon', lagoon), ('egg', egg), ('maw', maw), ('gauge', gauge), ('grate', grate), ('eel', eel), ('flesh', flesh), ('fin', fin), ('glyphs', glyphs))
SHELLS = (('goreviolet', lambda: gore('violet'), 4, .12), ('gorecoral', lambda: gore('coral'), 4, .12), ('scalesred', lambda: scales(CORAL, BONE), 8, .10), ('scalesviolet', lambda: scales(ORCHID, AQUA), 8, .10), ('bronze', bronzebar, 8, .10),
          ('polypred', lambda: polyps(CORAL, 104, (255, 206, 172), 741), 4, .10), ('polypviolet', lambda: polyps(ORCHID, 112, (240, 206, 255), 742), 4, .10), ('polypgold', lambda: polyps(GOLD, 118, (255, 250, 206), 743), 4, .10),
          ('tooth', tooth), ('windowblue', lambda: window(ABYSS, GOLD, 128)), ('clam', clam), ('inlay', inlay))
REEF = (('seafan', seafan), ('net', net), ('kelp', kelp), ('weed', weed), ('anemone', anemone), ('sponge', sponge), ('grass', grass))
FLAT = ('floor', 'carpet', 'steps')
LIFT = .16                              # how much of its own picture a page adds to itself unshaded


def draw(name):
    """one region, ready to be laid on its page: (RGBA, light)"""
    q = next(q for q in STRIPS + PIECES + SHELLS if q[0] == name)
    got = q[1]()
    a, b = got.done(q[2] if len(q) > 2 else 1) if isinstance(got, HA.Cell) else got
    if len(q) > 3:
        a = grained(a, 600 + len(name), q[3])
    assert a.size == REG[name][3:], (name, a.size, REG[name][3:])
    return a, b


def _paste(names, made=None, size=(SIZE, SIZE)):
    """the page of those regions: (RGBA, light); made: {name: what draw() gave}"""
    Image = _pil()[0]
    im, li = Image.new('RGBA', size, NIGHT + (255,)), Image.new('RGB', (size[0] // 2, size[1] // 2))
    for n in [q[0] for q in names]:
        a, b = (made or {}).get(n) or draw(n)
        _, x, y, w, h = REG[n]
        im.paste(a, (x, y))
        li.paste(b, (x // 2, y // 2))
    own = Image.new('RGB', im.size)
    own.paste(im.convert('RGB').point(lut(lambda i: i * LIFT) * 3), (0, 0), im.getchannel('A').point(lut(lambda i: 255 if i > 250 else 0)))
    for n in FLAT:                                              # what lies on the ground has light enough
        if n in [q[0] for q in names]:
            _, x, y, w, h = REG[n]
            own.paste((0, 0, 0), (x, y, x + w, y + (h if n != 'steps' else 30)))
    return im, _pil()[1].add(li, own.resize(li.size, Image.BOX))


def reef():
    Image = _pil()[0]
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    for n, fn in REEF:
        _, x, y, w, h = REG[n]
        a = fn()
        assert a.size == (w, h), (n, a.size)
        im.paste(a, (x, y))
    return HA.spread(im)


def regions(name):
    """what a page is made of, for draw() (nothing: the page is drawn in one piece)"""
    return [q[0] for q in {'trim': STRIPS, 'work': PIECES, 'gores': SHELLS}.get(name, ())]


def page(name, made=None):
    """{archive path: (RGBA picture, mask of the used pixels)} of one page; made: its regions, if they are drawn already"""
    Image = _pil()[0]
    whole = lambda im: (im.convert('RGBA'), Image.new('L', im.size, 255))
    if name in ('trim', 'work'):
        a, b = _paste(STRIPS if name == 'trim' else PIECES, made)
        return {(TRIM if name == 'trim' else WORK): whole(a), (TRIM_G if name == 'trim' else WORK_G): whole(b)}
    if name == 'gores':
        a, b = _paste(SHELLS, made, (512, 1024))
        return {GORES: whole(a.convert('RGB')), GORES_G: whole(b)}
    if name == 'reef':
        return {LEAF: whole(reef())}
    if name == 'stone':
        return {STONE: whole(stone()), DEEP: whole(deepstone())}
    if name == 'roof':
        return {ROOF: whole(roof()), WHIRL: whole(whirl())}
    return {WATER: whole(water()), GEM: whole(gem()), LIGHT: whole(lights())}


PAGES = ('work', 'trim', 'gores', 'stone', 'reef', 'roof', 'light')


def pictures():
    out = {}
    for n in PAGES:
        out.update(page(n))
    return out
