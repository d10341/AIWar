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
    g = KB.join(*[p.geo for p in ps])
    g.geoa = ps[0].geo.geoa if geoa is None else geoa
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
def beetle():
    b = body('Beetle', 'beetle_worker')
    wear(b, 'body', [0], 2500, cap=512)
    logs = b.hd.part(2).geo
    wear(b, 'load', [2], 700, geoa=only_in(b, lambda n: 'Lumber' in n), picture=K.bake([logs], K.WOOD, 128, 3, grain=.16))
    return b


def tender():
    b = body('BroodTender', 'nerubian_priest')
    wear(b, 'skin', (0, 1, 2, 3, 4), 2600, cap=512)
    wear(b, 'robe', range(5, 16), 4600, cap=512)
    return b


# --------------------------------------------------------------------------- the brood
def warrior():
    b = body('Warrior', 'nerubian_elite_warrior')
    wear(b, 'body', (0, 1, 2, 13), 3600, cap=512)
    wear(b, 'mail', (8, 9, 10, 11, 12), 1900, cap=256)
    wear(b, 'helm', (4,), 420, cap=128)
    wear(b, 'belt', (3,), 360, cap=128)
    wear(b, 'shoulder', (15,), 700, cap=256)
    wear(b, 'spine', (7, 14), 800, cap=256)
    wear(b, 'blade', (5, 6), 500, cap=256)
    return b


def webspinner():
    b = body('Webspinner', 'Queen')
    wear(b, 'body', (0, 1, 2, 7, 9, 12, 13), 4800, cap=512)
    wear(b, 'web', (3, 4, 6, 8, 10, 11), cap=256, filter_=2)    # threads fainter than the least the game lets a cut-out show
    jaws = b.hd.part(5).geo
    wear(b, 'jaws', (5,), 460, picture=K.bake([jaws], K.BONE, 128, 2, far=.2))
    return b


def jormungar():
    b = body('Jormungar', 'jormungar')
    wear(b, 'body', (0, 1), cap=512)
    return b


def flyer():
    b = body('CryptFlier', 'flymaldraxxus_black')
    wear(b, 'body', (0, 2), 1900, cap=256)
    wear(b, 'wings', (1,), cap=256)
    return b


def scholar():
    b = body('ScarabScholar', 'nerubian_war_beetle')
    wear(b, 'body', (0, 1), 4600, cap=512)
    return b


def seer():
    b = body('Seer', 'CryptSpawn')
    im = K.fit(b.hd.find('Nerubianmissile.dds'), (512, 512))
    wear(b, 'body', (0,), 4600, picture=(K.lit(im, 1.35) if hasattr(K, 'lit') else im, True), filter_=0)
    return b


def swarmmother():
    b = body('SwarmMother', 'nerubian_swarm_mother')
    wear(b, 'body', (0, 1), 6200, cap=512)
    return b


def bloodseeker():
    b = body('Bloodseeker', 'flying_spider')
    wear(b, 'body', (0,), cap=512)
    wear(b, 'wings', (1,), cap=512)
    return b


def spitter():
    b = body('Spitter', 'armored_scarab')
    wear(b, 'body', (0, 3), 3300, cap=512)
    wear(b, 'wings', (2,), cap=512)
    wear(b, 'armor', (1,), 500, cap=256)
    return b


def warbeast():
    b = body('WarBeast', 'nerubianwarbeast_new')
    wear(b, 'body', (0,), 5000, cap=512)
    wear(b, 'wings', (1,), 640, cap=256)
    return b


# --------------------------------------------------------------------------- the lords
def devourer():
    b = body('Devourer', 'nerubian_scarab_guardian_blue3')
    wear(b, 'wings', (0,), cap=256, filter_=2)                  # skin one can see through
    wear(b, 'body', (1,), 4200, cap=512)
    wear(b, 'armor', (2, 3, 4, 6), 3000, cap=512)
    wear(b, 'maw', (5,), 700, cap=256)
    return b


def broodqueen():
    b = body('BroodQueen', 'queen_ansurek')
    wear(b, 'body', (0,), 9000, cap=1024)
    return b


def _white(im):
    """where a picture is white cloth: there the map shows the player's colour through a mask only the Reforged game has"""
    from PIL import ImageChops, ImageFilter
    h, s, v = im.convert('RGB').convert('HSV').split()
    return ImageChops.multiply(s.point([255 if i < 34 else max(0, 255 - (i - 34) * 16) for i in range(256)]),
                               v.point([0 if i < 96 else min(255, (i - 96) * 8) for i in range(256)])).filter(ImageFilter.GaussianBlur(1.2))


def vizier():
    b = body('Vizier', 'metamorphos')
    wear(b, 'body', (0,), 4200, cap=512)
    wear(b, 'armor', (2, 3), 1400, cap=512, his=_white)
    wear(b, 'head', (5,), cap=256)
    crown, plates = b.hd.part(1).geo, b.hd.part(4).geo
    wear(b, 'crown', (1,), picture=K.bake([crown], K.GOLD, 128, 4))
    wear(b, 'plates', (4,), picture=K.bake([plates], VIOLET, 256, 5))
    return b


def frostspinner():
    b = body('Frostspinner', 'Sennarth')
    wear(b, 'body', (0, 1, 2, 3, 4), cap=512)
    return b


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
    if key in FASTER:
        b.after.append(lambda d: RM.faster(d, FASTER[key]))
    if key in MOVES:
        b.after.append(lambda d: RM.shifted(d, *MOVES[key]))
    d, own = b.finish()
    return (K.fitted(d, *LACKS[key]) if key in LACKS else d), own
