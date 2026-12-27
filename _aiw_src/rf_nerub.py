"""The beings of the Nerubians, the 8th race (nb_data.py, nb_code.j): the units and heroes of the map "Playable Nerubian - High
Elf - Naga races (Reforged HD only)" the user chose (2026-12-24, rf_map), painted down to classic models with rf_kit. Parts
whose pictures only the Reforged game has are painted here from their form.

being(key) -> (model bytes, {path: BLP bytes})"""
import math
import struct

import forge as F
import kitbash as KB
import rf_gear as G
import rf_kit as K
import rf_motion as RM

DIR = 'war3mapImported\\Nerubian\\'
add, sub, mix = G.add, G.sub, G.mix

CHITIN = [(0, (10, 8, 16)), (60, (38, 32, 52)), (120, (78, 70, 98)), (180, (132, 126, 150)), (255, (214, 214, 230))]
EARTH = [(0, (18, 13, 10)), (70, (58, 44, 34)), (130, (104, 84, 64)), (190, (148, 126, 98)), (255, (206, 188, 156))]
VIOLET = [(0, (12, 8, 20)), (80, (46, 36, 74)), (140, (88, 72, 128)), (200, (142, 124, 178)), (255, (222, 210, 240))]
SILVER = [(0, (20, 20, 30)), (70, (74, 76, 96)), (128, (140, 146, 166)), (185, (200, 206, 222)), (255, (250, 252, 255))]


def body(name, model, share=1):
    return K.Body(K.HD(model + '.mdx'), DIR, name, share=share)


def wear(b, tag, parts, tris=None, geoa=None, **kw):
    """parts of one picture as one mesh of about `tris` triangles"""
    ps = [b.hd.part(i) for i in parts]
    g = K.single(KB.join(*[p.geo for p in ps])) if len(ps) > 1 else ps[0].geo.copy()
    g.geoa = ps[0].geo.geoa if geoa is None else geoa
    kw.setdefault('gloss', .5)
    if kw.get('flags') is None:                                 # a cloak is seen from both sides, whatever it is joined to
        kw['flags'] = ps[0].flags & 1 | max(p.flags & K.TWO_SIDED for p in ps)
    return b.wear(ps[0], tag, geo=g, tris=tris, **kw)


def only_in(b, keep):
    """the number of a visibility: there in the sequences for which keep(name) holds, gone in all others"""
    keys = []
    for n, s, e in sorted(b.k.m.seqs, key=lambda q: q[1]):
        keys += [(int(s), 1.0 if keep(n) else 0.0), (int(e), 1.0 if keep(n) else 0.0)]
    i = 7000 + sum(1 for t in getattr(b, 'eyes', ()))
    b.eyes = getattr(b, 'eyes', []) + [i]
    t = b'KGAO' + struct.pack('<IIi', len(keys), 0, -1) + b''.join(struct.pack('<if', *k) for k in keys)
    rec = struct.pack('<fI3fi', 1.0, 0, 1.0, 1.0, 1.0, i) + t
    b.k.ch[b'GEOA'] = b.k.ch.get(b'GEOA', b'') + struct.pack('<I', 4 + len(rec)) + rec
    if b'GEOA' not in b.k.order:
        b.k.order.insert(b.k.order.index(b'GEOS') + 1, b'GEOA')
    return i


# --------------------------------------------------------------------------- workers
def _ribs(p, n, u, v):
    """the wing cases of a beetle: fine ribs along the body, small pits, darker towards the sides"""
    import vd_clay as C
    y = abs(p[1])
    q = abs((y / 4.6 + .10 * C.noise(p[0] * .14, y * .2, 3.0)) % 1.0 - .5) * 2
    pit = C.noise(p[0] * .8, p[1] * .8, p[2] * .8)
    return (1.0 - .30 * max(0.0, 1.0 - q / .30)) * (1.12 - .34 * (y / 25.0) ** 2) * (.90 + .20 * pit) * (.86 + .16 * max(0.0, n[2]))


def beetle():
    import rf_shade
    b = body('Beetle', 'beetle_worker')
    g = b.hd.part(0).geo
    wear(b, 'body', [0], cap=512, marks=rf_shade.field([g], (256, 512), _ribs), gloss=.8)
    logs = b.hd.part(2).geo
    wear(b, 'load', [2], 900, geoa=only_in(b, lambda n: 'Lumber' in n), picture=K.bake([logs], K.WOOD, 128, 3, grain=.16))
    return b


def tender():
    """the file holds five dresses, three crowns and two heads of hair in one place: one of each is hers"""
    b = body('BroodTender', 'nerubian_priest')
    b.care = K.near((12, 0, 124), 16, 5)
    wear(b, 'skin', (0, 1), 4000, cap=512, gain=1.22)
    wear(b, 'robe', (5, 8, 15), 4400, cap=512, gain=1.12)
    return b


# --------------------------------------------------------------------------- the brood
GILD = [(0, (22, 12, 6)), (60, (84, 48, 18)), (120, (160, 106, 40)), (175, (220, 172, 82)), (225, (252, 226, 150)), (255, (255, 250, 220))]
SPIRIT = [(0, (4, 10, 22)), (60, (10, 58, 92)), (120, (24, 138, 178)), (180, (92, 214, 232)), (255, (226, 254, 255))]


def _court(im):
    """the green of the legion that wore it first gives way to the bronze and the spirit light of Azjol-Nerub"""
    im = K.dye(im, GILD, hue=(18, 92), sat=(80, 255), soft=14)
    return K.dye(im, SPIRIT, hue=(92, 178), sat=(70, 255), soft=10)


def warrior():
    b = body('Warrior', 'nerubian_elite_warrior')
    b.care = K.near((28, 0, 150), 24, 4)
    k = dict(change=_court, gain=1.12)
    wear(b, 'body', (0, 1, 2, 13), 4400, cap=512, **k)
    wear(b, 'mail', (8, 9, 10, 11, 12), 2300, cap=256, **k)
    wear(b, 'helm', (4,), 600, cap=256, **k)
    wear(b, 'belt', (3,), 500, cap=128, **k)
    wear(b, 'shoulder', (15,), 900, cap=256, **k)
    wear(b, 'spine', (7, 14), 1000, cap=256, **k)
    wear(b, 'blade', (5, 6), 640, cap=256, **k)
    return b


def webspinner():
    b = body('Webspinner', 'Queen')
    wear(b, 'body', (0, 1, 2, 7, 9, 12, 13), 5600, cap=512, gain=1.15, team=.88)
    wear(b, 'web', (3, 4, 6, 8, 10, 11), cap=256, filter_=2)    # threads fainter than the least the game lets a cut-out show
    jaws = b.hd.part(5).geo
    wear(b, 'jaws', (5,), 640, picture=K.bake([jaws], K.BONE, 128, 2, far=.2))
    return b


def jormungar():
    """a worm of the deep: its scales dark as the stone, its horn like old bronze"""
    b = body('Jormungar', 'jormungar')
    scales = [(0, (6, 10, 18)), (60, (22, 44, 62)), (120, (44, 92, 112)), (180, (104, 162, 172)), (255, (214, 244, 240))]
    horn = [(0, (22, 12, 12)), (60, (76, 48, 42)), (120, (136, 98, 78)), (180, (194, 158, 126)), (255, (246, 226, 196))]

    def change(im):
        im = K.dye(im, horn, hue=(0, 52), sat=(70, 255), soft=12)
        return K.dye(im, scales, hue=(52, 150), sat=(50, 255), soft=12)
    wear(b, 'body', (0, 1), cap=512, change=change, team=.8, cut=True)
    return b


def flyer():
    b = body('CryptFlier', 'flymaldraxxus_black')
    ruby = [(0, (8, 2, 8)), (100, (36, 6, 22)), (190, (92, 16, 36)), (235, (150, 40, 52)), (255, (226, 130, 120))]

    def eyes(im):
        """only the wings are the player's: eyes of a fly are its own"""
        from PIL import Image
        W, H = im.size
        q = (int(.48 * W), int(.80 * H), int(.74 * W), H)
        im.paste(K.dye(im.crop(q), ruby, sat=(0, 60), val=(70, 255), soft=20), q[:2])
        return im

    def his(im):
        from PIL import Image
        m = K.fit(b.hd.find(b.hd.part(1).maps['orm']).convert('RGBA'), im.size).getchannel('A')
        m.paste(0, (0, int(.5 * im.size[1]), im.size[0], im.size[1]))
        return m
    wear(b, 'body', (0, 2), 2700, cap=256, change=eyes, his=his)
    wear(b, 'wings', (1,), cap=256, shade=1.0, team=.9, his=his)
    return b


def scholar():
    b = body('ScarabScholar', 'nerubian_war_beetle')
    wear(b, 'body', (0, 1), 5600, cap=512, team=.88)
    return b


def seer():
    b = body('Seer', 'CryptSpawn')
    im = K.fit(b.hd.find('Nerubianmissile.dds'), (512, 512))
    from PIL import Image
    c = im.split()                                              # a dark cloth in a dark hall: the same picture in better light
    im = Image.merge('RGBA', [x.point([min(255, int(255 * (i / 255.0) ** .74)) for i in range(256)]) for x in c[:3]] + [c[3]])
    wear(b, 'body', (0,), 5600, picture=(im, True), filter_=0)
    return b


def swarmmother():
    b = body('SwarmMother', 'nerubian_swarm_mother')
    b.care = K.near((62, 0, 118), 34, 3)
    wear(b, 'body', (0, 1), 7400, cap=512, team=.76, gloss=.3)  # her mane keeps some of its own colour
    return b


def bloodseeker():
    b = body('Bloodseeker', 'flying_spider')
    wear(b, 'body', (0,), cap=512)
    wear(b, 'wings', (1,), cap=512)
    return b


def spitter():
    b = body('Spitter', 'armored_scarab')
    wear(b, 'body', (0, 3), 4400, cap=512)
    wear(b, 'wings', (2,), cap=512)
    wear(b, 'armor', (1,), cap=256)
    return b


def warbeast():
    b = body('WarBeast', 'nerubianwarbeast_new')
    b.care = K.near((74, 0, 160), 50, 3)
    wear(b, 'body', (0,), 6000, cap=512, gain=1.42)
    wear(b, 'wings', (1,), cap=256, gain=1.2)
    return b


# --------------------------------------------------------------------------- the lords
def devourer():
    b = body('Devourer', 'nerubian_scarab_guardian_blue3')
    wear(b, 'wings', (0,), cap=256, filter_=2)                  # skin one can see through
    wear(b, 'body', (1,), 5200, cap=512, gain=1.45)
    wear(b, 'armor', (2, 3, 4, 6), 4200, cap=512, gain=1.45)
    wear(b, 'maw', (5,), 1000, cap=256, gain=1.2)
    return b


def broodqueen():
    b = body('BroodQueen', 'queen_ansurek')
    b.care = K.near((26, 0, 150), 26, 4)
    wear(b, 'body', (0,), 10500, cap=1024)
    return b


def _white(im):
    """where a picture is white cloth: there the map shows the player's colour through a mask only the Reforged game has"""
    from PIL import ImageChops, ImageFilter
    h, s, v = im.convert('RGB').convert('HSV').split()
    return ImageChops.multiply(s.point([255 if i < 34 else max(0, 255 - (i - 34) * 16) for i in range(256)]),
                               v.point([0 if i < 96 else min(255, (i - 96) * 8) for i in range(256)])).filter(ImageFilter.GaussianBlur(1.2))


def _greave(s):
    """the plates over the legs of the vizier: dark violet chitin, ringed, a rim of old gold"""
    import rf_paint as P
    if s.rim < 2.0:
        l = s.l + .10 - .20 * abs(s.rim / 2.0 - .45)
        return P.shade(GILD, l), l, 0.0
    l = s.l - .12 - (.16 if s.rim < 2.9 else 0) + .05 * math.sin(s.p[2] * .8 + 3.0 * s.noise) + .20 * s.e + .10 * s.noise
    return P.shade(VIOLET, l), l, 0.0


def vizier():
    import rf_paint as P
    b = body('Vizier', 'metamorphos')
    b.care = K.near((4, 0, 172), 24, 4)
    wear(b, 'body', (0,), 5000, cap=512, gain=1.25)
    wear(b, 'armor', (2, 3), cap=512, his=_white, gain=1.1)
    wear(b, 'head', (5,), cap=256, gain=1.1)
    crown, plates = b.hd.part(1).geo, b.hd.part(4).geo
    wear(b, 'crown', (1,), picture=K.bake([crown], GILD, 128, 4, far=.25))
    wear(b, 'plates', (4,), picture=P.figure([(plates, _greave)], 256))
    return b


def frostspinner():
    b = body('Frostspinner', 'Sennarth')
    wear(b, 'body', (0, 1, 2, 3, 4), cap=512)
    return b


# the shade the parts of a body throw on each other (rf_kit.Body.skylight), and who wants it otherwise
SKY = dict(amount=.60, up=.12)
LIGHT = {'seer': dict(amount=.42), 'frostspinner': dict(amount=.36), 'flyer': dict(ground=None), 'bloodseeker': dict(ground=None)}
BEINGS = {'beetle': beetle, 'tender': tender, 'warrior': warrior, 'webspinner': webspinner, 'jormungar': jormungar, 'flyer': flyer,
          'scholar': scholar, 'seer': seer, 'swarmmother': swarmmother, 'bloodseeker': bloodseeker, 'spitter': spitter, 'warbeast': warbeast,
          'devourer': devourer, 'broodqueen': broodqueen, 'vizier': vizier, 'frostspinner': frostspinner}
# what the portrait looks at: rf_kit.fitted; and the sounds of those that came without
LACKS = {
    'beetle': (('bone_head', (10, 0, 9), 40, 30, 12), None, ()),
    'flyer': (('Head Ref', (4, 0, 2), 52, 34, 14), (-34, -40, -12, 24, 40, 34), (('SNDxDSCB', 'Death 1', 0),)),
    'scholar': (('bone_b44', (52, 0, 66), 128, 32, 10), None, ()),
    'swarmmother': (('Head Ref', (62, 0, 118), 190, 28, 6), None, ()),
    'bloodseeker': (('bone_b26', (50, 0, 34), 150, 34, 14), None, ()),
    'spitter': (('bone_b46', (11, 0, 15), 170, 34, 12), None, ()),
    'vizier': (('Head Ref', (2, 0, 172), 82, 26, 2), None, ()),
    'warbeast': (('Head Ref', (74, 0, 160), 210, 30, 6), None, ()),
    'frostspinner': (('Weapon Ref', (74, 0, 118), 130, 30, 6), None, (('SNDxDCRL', 'Death 1', 0),)),
}


# what they do otherwise than in the map: (node, {sequence: way}), and the sequences that are too slow
MOVES = {
    'flyer': ('root_bind_jnt', {'Death 1': RM.fall(200)}),
    'scholar': ('root_bind_jnt', {'Death 1': RM.fall(60)}),
    'bloodseeker': ('root_bind_jnt', {'Death 1': RM.fall(150, -165)}),
    'spitter': ('root_bind_jnt', {'Death 1': RM.fall(150)}),
}
FASTER = {'spitter': {'Attack 1': 2.2, 'Death 1': 2.0}, 'bloodseeker': {'Death 1': .5}}


def being(key):
    b = BEINGS[key]()
    b.sky = dict(SKY, **LIGHT.get(key, {}))
    if key in FASTER:
        b.after.append(lambda d: RM.faster(d, FASTER[key]))
    if key in MOVES:
        b.after.append(lambda d: RM.shifted(d, *MOVES[key]))
    d, own = b.finish()
    return (K.fitted(d, *LACKS[key]) if key in LACKS else d), own
