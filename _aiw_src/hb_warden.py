"""The Highborne Warden rebuilt with real detail on the old Warden's skeleton (see hb_remake.py). Her design stays: dark
steel with gold rims and scrolls, violet cape with gold embroidery and talons along its hem, masked helmet with a plume,
feathered wings on a gold crescent, the ring glaive. Body, boots and vambraces come from Tyrande Ascended, the face from
the Spellbreaker; the rest is made here."""
import math
import struct

import kitbash as KB
import forge as F
import hb_remake as H
from hb_remake import add, dist, lerp, sub

K = 1.12                                # Tyrande's body to the old Warden's height
WIDE = 1.10                             # shoulders
HIPS = (-7.6, .4, 65.7)
SRC_HIPS = (.3, 0, 54.5)

# --------------------------------------------------------------------------- colours, by brightness
IRON = [(0, (3, 3, 6)), (50, (12, 12, 18)), (90, (27, 27, 35)), (125, (50, 50, 60)), (155, (86, 86, 97)), (190, (140, 139, 148)), (225, (204, 202, 206)),
        (255, (246, 244, 242))]
GOLD = [(0, (18, 9, 4)), (55, (66, 38, 14)), (100, (128, 82, 30)), (140, (184, 130, 54)), (180, (228, 184, 96)), (215, (250, 226, 156)), (255, (255, 250, 224))]
WINE = [(0, (14, 2, 12)), (60, (50, 10, 36)), (120, (106, 26, 74)), (170, (160, 50, 110)), (215, (210, 98, 152)), (255, (250, 182, 214))]
VIOLET = [(0, (7, 5, 20)), (60, (26, 20, 60)), (120, (56, 46, 112)), (170, (90, 78, 156)), (215, (136, 124, 202)), (255, (200, 190, 250))]
NIGHT = [(0, (10, 4, 24)), (40, (32, 18, 66)), (80, (58, 38, 108)), (120, (88, 64, 148)), (150, (112, 86, 172)), (180, (142, 116, 196)), (210, (178, 154, 220)),
         (255, (228, 214, 250))]        # her skin
HIDE = [(0, (4, 3, 8)), (70, (18, 13, 30)), (120, (38, 28, 56)), (165, (68, 54, 92)), (210, (118, 102, 146)), (255, (198, 186, 220))]
MAIL = [(0, (3, 3, 7)), (70, (17, 17, 25)), (110, (36, 36, 48)), (150, (76, 76, 92)), (190, (142, 142, 158)), (255, (236, 236, 244))]
GLOW = [(0, (120, 40, 150)), (60, (214, 130, 236)), (130, (255, 220, 255)), (255, (255, 255, 255))]


def _soft(m, k):
    import texatlas as TA
    from PIL import ImageFilter
    return TA.to_l(TA.calc(lambda a: a['x'] * 255.0, x=m)).filter(ImageFilter.GaussianBlur(k))


def steel_and_gold(im):
    """Tyrande's pale armour as the Warden's: plates dark steel, their edges gold, gems in team colour, bare skin dark
    leather"""
    import texatlas as TA
    from PIL import Image, ImageChops
    r, g, b = TA.planes(im)
    lum = TA.calc(lambda a: a['r'] * .30 + a['g'] * .59 + a['b'] * .11, r=r, g=g, b=b)
    cy = TA.calc(lambda a: a['min'](a['max'](((a['g'] + a['b']) / 2 - a['r'] - 5) / 14.0, 0), 1), r=r, g=g, b=b)
    gem = TA.calc(lambda a: a['min'](a['max']((a['b'] - a['g'] - 34) / 22.0, 0), 1) * a['min'](a['max']((a['b'] - a['r'] - 44) / 24.0, 0), 1)
                  * a['min'](a['max']((a['g'] + 24 - a['r']) / 14.0, 0), 1), r=r, g=g, b=b)
    ros = TA.calc(lambda a: a['min'](a['max']((a['r'] - a['g'] - 9) / 12.0, 0), 1), r=r, g=g)
    cy, gem, ros = _soft(cy, .8), _soft(gem, 1.0), _soft(ros, .8)
    lift = lambda k, c: TA.to_l(TA.calc(lambda a: a['x'] * k + c, x=lum))
    out = TA.ramp(lift(1.16, -26), GOLD)
    out = Image.composite(TA.ramp(lift(1.18, -44), IRON), out, cy)
    out = Image.composite(TA.ramp(lift(1.0, 6), HIDE), out, ros)
    shine = TA.ramp(lift(1.5, 0), [(0, (0, 0, 0)), (90, (20, 20, 40)), (160, (190, 190, 255)), (255, (255, 255, 255))])
    out = Image.composite(shine, out, gem).convert('RGBA')
    out.putalpha(TA.to_l(TA.calc(lambda a: 255 - a['g'] * (1.0 - a['min'](a['max'](abs(a['l'] - 52.0) / 70.0, 0.12), 0.8)), g=gem.convert('F'), l=lum)))
    return out


# --------------------------------------------------------------------------- the skeleton
def _skeleton(b):
    """names and joints of the old Warden's skeleton"""
    nd = b.node
    op = {n['name']: n['pivot'] for n in b.m.nodes.values()}
    B = dict(pelvis=nd('Object11'), chest=nd('Mesh23'), head=nd('Mesh28'), uparmL=nd('Object07'), uparmR=nd('Mesh20'), forearmL=nd('Object06'),
             forearmR=nd('Object10'), handL=nd('Object05'), handR=nd('Object08'), thighL=nd('Object04'), thighR=nd('Object03'), shinL=nd('Mesh01'),
             shinR=nd('Object02'), footL=nd('Mesh03'), footR=nd('Mesh04'))
    J = {'hips': HIPS}
    for s, sg in (('L', 1), ('R', -1)):
        J['hip' + s] = (HIPS[0], HIPS[1] + 5.5 * K * sg, HIPS[2])
        J['legdir' + s] = (KB.unit(sub(op['Bone_Leg2_' + s], op['Bone_Leg1_' + s])), KB.unit(sub(op['Bone_Foot_' + s], op['Bone_Leg2_' + s])))
        J['armdir' + s] = (KB.unit((-.22, .40 * sg, -.89)), KB.unit((.16, .30 * sg, -.94)))
    return op, B, J


TORSO = KB.shift(SRC_HIPS, HIPS, K, ((1, 0, 0), (0, WIDE, 0), (0, 0, 1)))
UPRIGHT = KB.shift(SRC_HIPS, HIPS, K)
HEAD = KB.mul(UPRIGHT, KB.shift((6.7, 0, 97.5), (3.5, 0, 94.7), 1.0))      # the Spellbreaker's eyes go where Tyrande's were


def _move(b, op, J):
    """old pivots to the new joints. The cape hung from the arms and stays where it was: it gets copies of them"""
    for s, ribs in (('L', ('Mesh46', 'Mesh05')), ('R', ('Mesh06', 'Mesh45'))):
        q = b.bone('CapeArm_' + s, b.m.byname['Bone_Arm1_' + s]['parent'], op['Bone_Arm1_' + s], b.tracks('Bone_Arm1_' + s))
        for n in ribs:
            b.adopt(n, q)

    def setp(name, p):
        b.pivot[b.node(name)] = tuple(p)
        return sub(p, op[name])

    for s in 'LR':
        for n, q in (('Bone_Leg1_', 'hip'), ('Bone_Leg2_', 'knee'), ('Bone_Foot_', 'ankle'), ('Bone_Arm1_', 'shoulder'), ('Bone_Arm2_', 'elbow'), ('Bone_Hand_', 'hand')):
            setp(n + s, J[q + s])
    for s, r, f in (('L', 'Foot Left Ref ', 'Hand Left Ref '), ('R', 'Foot Right Ref ', 'Hand Right Ref ')):
        setp(r, add(op[r], sub(J['ankle' + s], op['Bone_Foot_' + s])))
        setp(f, J['grip' + s])
    setp('Bone_Head', KB.apply(UPRIGHT, (-1.5, 0, 88.5)))
    setp('Head Ref', KB.apply(UPRIGHT, (-1.0, 0, 95.0)))


# --------------------------------------------------------------------------- the body
def _parts():
    """pieces of the sources: {name: Geo in its own model's space}"""
    ty = H.source('tyrande')
    img = H.image('Unit/Tyrande Ascended/NightElf_Tyrande_Main_Diffuse.dds')
    body, _ = H._cut_head(ty, ty.geos[3])
    body = H._bare_neck(body, img)
    name = lambda i: ty.nodes[i]['name']
    out = []
    for ts in KB.pieces(body):                                  # her own shoulder plates go
        w = {}
        for t in ts:
            for i in body.T[t]:
                for k, v in body.W[i].items():
                    w[name(k)] = w.get(name(k), 0) + v
        if max(w, key=w.get)[2:] not in ('pauldron_bind_jnt',):
            out += ts
    body = KB.tidy(H._only(body, out))
    px = img.convert('RGB').load()
    W, H_ = img.size

    def skin(t):
        u, v = ((sum(body.UV[i][k] for i in t) / 3) % 1.0 for k in (0, 1))
        r, gr, b = px[min(W - 1, int(u * W)), min(H_ - 1, int(v * H_))]
        return r > gr + 9
    share = lambda t, *what: sum(k for i in t for q, k in body.W[i].items() if any(x in name(q) for x in what)) / 3.0
    kind = {}
    for n, t in enumerate(body.T):
        kind[n] = 'plate'
        if skin(t):
            kind[n] = 'sleeve' if share(t, 'upr_arm') > .5 else 'thigh' if share(t, 'leg_01') > .4 else 'plate' if share(t, 'arm', 'hand', 'finger', 'tmb') > .5 else 'waist'
    mid = lambda t: tuple(sum(body.P[i][k] for i in t) / 3.0 for k in range(3))
    strap = []
    for ts in KB.pieces(body):
        bare = [n for n in ts if skin(body.T[n])]
        if len(bare) < .3 * len(ts):
            continue
        for n in ts:                                            # what is painted on the skin itself
            if kind[n] == 'plate':
                c = mid(body.T[n])
                if share(body.T[n], 'leg_01') > .5 and 36 < c[2] < 48 and c[1] > 0:
                    strap.append(n)
                elif 44 < c[2] < 57 and abs(c[1]) < 10 and share(body.T[n], 'arm', 'hand', 'finger', 'tmb') < .1:
                    kind[n] = 'seat'
    face, eyes = H._huntress_head()
    # no scalp under the helmet
    def bare_top(c, t):
        q = [KB.apply(HEAD, face.P[i]) for i in t]
        return not all(p[2] > 115.4 and abs(p[1] - .4) < 5.4 for p in q)
    face = KB.pick(face, bare_top)
    pick = lambda k: KB.tidy(H._only(body, [n for n in range(len(body.T)) if kind[n] == k]))
    out = {k: pick(k) for k in ('plate', 'sleeve', 'thigh', 'waist', 'seat')}
    # the strap that holds the thigh plates: she wears one on the left leg only, here on both
    st = KB.tidy(H._only(body, strap)).copy()
    ids = {i: n['name'] for i, n in ty.nodes.items()}
    other = lambda i: ty.byname[('R' if ids[i][0] == 'L' else 'L') + ids[i][1:]]['id'] if ids[i][:2] in ('L_', 'R_') else i
    cx, cy = sum(p[0] for p in st.P) / len(st.P), sum(p[1] for p in st.P) / len(st.P)
    st.P = [(cx + (p[0] - cx) * 1.03, -(cy + (p[1] - cy) * 1.03), p[2]) for p in st.P]
    st.N = [(n[0], -n[1], n[2]) for n in st.N]
    st.T = [t[::-1] for t in st.T]
    st.W = [{other(i): v for i, v in w.items()} for w in st.W]
    out['strap'] = st
    out.update(face=face, eyes=eyes)
    return out


BODY = ('plate', 'sleeve', 'thigh', 'waist', 'seat', 'strap')


def _place(b, parts, mood):
    """the parts on the old skeleton: ({name: Geo}, old pivots, joints, bones, matrices)"""
    ty, sp = H.source('tyrande'), H.source('huntress')
    op, B, J = _skeleton(b)
    fi = {i: KB.ID for i in ty.nodes}
    for s in 'LR':
        H.fist(ty, 3, s, mats=fi)
    seg, bind = H.person('tyrande', J, B, K, 1.08, hand={'L': (1, 0, 0), 'R': (1, 0, 0)}, foot=6, torso=TORSO)
    bends = H._bends(ty, 3)
    for s, side in (('L', 'left'), ('R', 'right')):             # the middle of the closed hand
        q = []
        for f in H.FINGERS:
            for j in (1, 2, 3):
                n = '%s_%s_finger_0%d_bind_jnt' % (s, f, j)
                q.append(KB.apply(KB.mul(seg['bone_hand_' + side], fi[ty.byname[n]['id']]), bends.get(n) or ty.byname[n]['pivot']))
        J['grip' + s] = tuple(sum(p[k] for p in q) / len(q) for k in range(3))
    out = {n: KB.place(ty, parts[n], seg, bind, fi) for n in BODY}
    hb = {None: {B['head']: 1.0}, 'bone_chest': {B['chest']: 1.0}, 'neck_bind_jnt': {B['chest']: .35, B['head']: .65}}
    hb.update(H.face(b, 'huntress', B['head'], HEAD, mood))
    for n in ('face', 'eyes'):
        out[n] = KB.place(sp, parts[n], {None: HEAD}, hb)
    return out, op, J, B, dict(seg=seg, bind=bind)


# --------------------------------------------------------------------------- the cape
# The old cape from its right front edge around the back to the left front edge: each column its points at the top, the
# middle, the hem and the talons, with the bones they hung on (numbers of the old Mesh.. bones)
CAPE = [
    ((8.1, -6.0, 92.0, '41'), (5.7, -5.9, 62.1, '41 44'), (10.7, -12.1, 27.2, '32 33 44'), (13.6, -8.1, 12.8, '32')),
    ((2.9, -11.7, 94.8, '41'), (4.0, -13.5, 62.2, '41 44'), (8.6, -21.8, 22.2, '33 44'), (11.7, -20.3, 10.0, '32 33')),
    ((-4.8, -12.7, 94.4, '41 45'), (-2.6, -15.8, 60.2, '41 44 45 48'), (.2, -27.9, 19.0, '33 34 44 48'), (2.1, -32.3, 7.8, '33 34')),
    ((-10.8, -12.4, 95.4, '45'), (-11.7, -18.7, 58.1, '45 48'), (-13.9, -26.3, 14.9, '34 48'), (-15.0, -38.3, 7.4, '34')),
    ((-16.1, -10.6, 96.1, '06 45'), (-21.7, -14.5, 53.6, '06 29 45 48'), (-29.0, -19.3, 15.7, '29 30 34 48'), (-33.1, -32.3, 7.7, '30 34')),
    ((-20.7, -.2, 95.4, '05 06'), (-23.6, .8, 51.7, '05 06 09 29'), (-38.3, -.5, 16.4, '09 29 30 35'), (-48.9, 1.0, 7.9, '30 35')),
    ((-16.1, 17.4, 96.0, '05 46'), (-20.2, 22.0, 53.3, '05 09 46 47'), (-29.3, 27.4, 15.7, '09 35 36 47'), (-35.6, 35.7, 7.7, '35 36')),
    ((-10.6, 19.6, 95.0, '46'), (-11.7, 28.2, 57.8, '46 47'), (-12.1, 34.8, 14.6, '36 47'), (-15.0, 47.5, 7.4, '36')),
    ((-4.9, 18.8, 93.6, '42 46'), (-2.6, 23.2, 59.9, '42 43 46 47'), (.1, 35.0, 18.5, '36 37 43 47'), (2.0, 41.4, 7.7, '36 37')),
    ((1.3, 13.3, 94.3, '42'), (4.0, 16.1, 61.9, '42 43'), (8.4, 22.7, 22.1, '37 43'), (11.5, 23.0, 9.9, '37 38')),
    ((8.0, 8.5, 91.6, '42'), (5.7, 8.5, 61.8, '42 43'), (10.6, 12.8, 27.2, '37 38 43'), (13.4, 8.0, 12.8, '38'))]
CAPE_W, CAPE_H = 76.0, 84.0             # the drawing of one half: front edge to the middle of the back, top to hem


def _cr(pts, x):
    """smooth line through equally spaced points at the place x (0 .. len - 1)"""
    n = len(pts)
    i = min(n - 2, max(0, int(math.floor(x))))
    f = x - i
    p1, p2 = pts[i], pts[i + 1]
    p0 = pts[i - 1] if i else tuple(2 * a - b for a, b in zip(p1, p2))
    p3 = pts[i + 2] if i + 2 < n else tuple(2 * b - a for a, b in zip(p1, p2))
    return tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for a, b, c, d in zip(p0, p1, p2, p3))


class Cape(object):
    """the cape's shape and the weights of its places: s 0..1 along the hem from edge to edge, t 0 (top) .. 1 (hem)"""

    def __init__(self, b):
        self.b = b
        cols = []
        for c in CAPE:
            p = [q[:3] for q in c]
            # the top reaches under the shoulder plates and up to the neck
            top = p[0]
            k = .36
            up = (top[0] + (-7.0 - top[0]) * k, top[1] + (.6 - top[1]) * k, top[2] + 4.2)
            cols.append([up] + p)
        self.cols = cols
        self.bones = [[{b.node('Mesh' + n): 1.0 / len(q[3].split()) for n in q[3].split()} for q in c] for c in CAPE]
        L = [0.0]
        for i in range(400):
            L.append(L[-1] + dist(self._hem(10 * i / 400.0), self._hem(10 * (i + 1) / 400.0)))
        self.L, self.mid = L, L[200]

    def _hem(self, c):
        return _cr([q[3] for q in self.cols], c)

    def column(self, s):
        """(place 0..10 among the columns, x of the drawing 0..CAPE_W) at s"""
        L = self.L
        want = s * L[-1]
        lo, hi = 0, 400
        while hi - lo > 1:
            m = (lo + hi) // 2
            lo, hi = (m, hi) if L[m] <= want else (lo, m)
        c = 10 * (lo + (want - L[lo]) / max(1e-6, L[hi] - L[lo])) / 400.0
        x = want / self.mid if want <= self.mid else (L[-1] - want) / (L[-1] - self.mid)
        return c, CAPE_W * x

    def base(self, c, t):
        """point of the smooth cape without folds; the rows lie at t = 0, .10, .53, 1"""
        rows = [_cr([q[r] for q in self.cols], c) for r in range(4)]
        k = t / .10 if t < .10 else 1 + (t - .10) / .43 if t < .53 else 2 + (t - .53) / .47
        # even speed along the depth: Catmull-Rom over unequal steps
        ts = (0, .10, .53, 1.0)
        i = min(2, int(k))
        f = (t - ts[i]) / (ts[i + 1] - ts[i])
        d = []
        for j in range(4):
            a, z = max(0, j - 1), min(3, j + 1)
            d.append(tuple((q - p) / (ts[z] - ts[a]) for p, q in zip(rows[a], rows[z])))
        h = ts[i + 1] - ts[i]
        h00, h10, h01, h11 = 2 * f ** 3 - 3 * f * f + 1, f ** 3 - 2 * f * f + f, -2 * f ** 3 + 3 * f * f, f ** 3 - f * f
        return tuple(h00 * p + h10 * h * m + h01 * q + h11 * h * n for p, q, m, n in zip(rows[i], rows[i + 1], d[i], d[i + 1]))

    def out(self, c, t):
        """level direction away from the body"""
        a, z = self.base(max(0, c - .05), t), self.base(min(10, c + .05), t)
        return KB.unit((a[1] - z[1], z[0] - a[0], 0))

    def weight(self, c, t, talon=0.0):
        """shares of the old bones, as the old triangles blended them"""
        i = min(9, int(c))
        f = round((c - i) * 8) / 8.0
        k = t / .10 if t < .10 else 1 + (t - .10) / .43 if t < .53 else 2 + (t - .53) / .47
        r, g = (0, 0.0) if k < 1 else (min(1, int(k) - 1), k - 1 - min(1, int(k) - 1))
        g = round(g * 8) / 8.0
        out = {}
        for ci, cf in ((i, 1 - f), (i + 1, f)):
            for ri, rf in ((r, 1 - g), (r + 1, g)):
                for q, v in self.bones[ci][ri].items():
                    out[q] = out.get(q, 0) + v * cf * rf * (1 - talon)
            for q, v in self.bones[ci][3].items():
                out[q] = out.get(q, 0) + v * cf * talon
        return {q: v for q, v in out.items() if v > .02}


def folds(x):
    """the cloth's folds along the drawing, -1 (valley) .. 1 (ridge)"""
    ph = 2 * math.pi * (x / CAPE_W * 6.0) + .9 * math.sin(x * .115 + 1.1)
    g = 2 * (.5 + .5 * math.cos(ph)) ** .75 - 1
    return (g + .30 * math.cos(2.17 * ph + 1.9)) / 1.2 * (.35 + .65 * F.step(2.0, 9.0, x))


def deep(t):
    return .20 + 2.5 * F.step(.05, 1.0, t) ** 1.1


def cape(b, nc=90, nr=15):
    """{name: (Geo, image)} of the cape: outer cloth, lining, gold cord, talons along the hem"""
    cp = Cape(b)
    sh = cape_art()
    ls = lining_art()
    W = {}

    def at(s, t, off=0.0):
        c, x = cp.column(s)
        q = add(cp.base(c, t), cp.out(c, t), folds(x) * deep(t) + off)
        q = tuple(round(v, 5) for v in q)
        W[q] = cp.weight(c, t)
        return q, x
    ts = [1 - (1 - i / float(nr)) ** 1.12 for i in range(nr + 1)]
    grid = lambda ts, off: [[at(j / float(nc), t, off) for j in range(nc + 1)] for t in ts]
    of = lambda p: W[p]
    r = grid(ts, 0.0)
    out = {'cloth': (F.loft([[p for p, _ in q] for q in r], [[sh.uv(x, -CAPE_H * t) for _, x in q] for q, t in zip(r, ts)], of, crease=80), sh.image())}
    lt = [0.0] + ts[2:nr:2] + [1.0]
    r = grid(lt, 0.0)                                           # one-sided materials: cloth outside, lining inside
    out['lining'] = (F.loft([[p for p, _ in q] for q in r], [[ls.uv(x, -CAPE_H * t) for _, x in q] for q, t in zip(r, lt)], of, flip=True, crease=80), ls.image())
    # a gold cord along the front edges and the hem
    line = [(0.0, t) for t in ts[2:-1]] + [(j / float(nc), 1.0) for j in range(nc + 1)] + [(1.0, t) for t in ts[-2:1:-1]]
    path = [at(s, t, -.2)[0] for s, t in line]
    ring = F.circle(3, .62, .62, .4)
    rows, uvs = [], []
    for i, p in enumerate(path):
        d = KB.unit(sub(path[min(len(path) - 1, i + 1)], path[max(0, i - 1)]))
        u = cp.out(cp.column(line[i][0])[0], line[i][1])
        a = KB.unit(KB.cross(d, u))
        h = KB.cross(a, d)
        rows.append([tuple(round(p[k] + a[k] * x + h[k] * y, 5) for k in range(3)) for x, y in ring])
        for q in rows[-1]:
            W[q] = W[p]
        uvs.append([(.02 + .96 * (i % 28) / 27.0, .05 + .9 * j / 3.0) for j in range(4)])
    rope = rope_art()
    parts = []
    for i in range(0, len(rows) - 1, 27):                       # the short picture of the cord again and again
        q = rows[i:i + 28]
        parts.append(F.loft(q, [[(.02 + .96 * k / 27.0, .05 + .9 * j / 3.0) for j in range(4)] for k in range(len(q))], of, flip=True, crease=80))
    out['cord'] = (KB.join(*parts), rope)
    out['talons'] = talons(cp)
    return out, cp


def talons(cp, n=28):
    """curved talons of pale steel in gold sockets all along the hem"""
    sh = talon_art()
    rnd = __import__('random').Random(5)
    parts = []
    for j in range(n):
        s = (j + .5) / n
        c, x = cp.column(s)
        o = cp.out(c, 1.0)
        a = cp.base(min(10, c + .1), 1.0)
        z = cp.base(max(0, c - .1), 1.0)
        side = KB.unit(sub(a, z))
        size = 1.0 + .22 * math.sin(j * 2.4) + rnd.uniform(-.06, .06)
        lean = .16 * math.sin(j * 1.7) + (.3 if x < 9 else 0) * (1 if s > .5 else -1)
        p0 = add(cp.base(c, 1.0), o, folds(x) * deep(1.0) - .1)
        q = lambda f, d: add(add(add(p0, o, f * size), (0, 0, -1), d * size), side, lean * f)
        path = F.curve([q(-.5, -1.6), q(.5, 1.5), q(2.8, 4.9), q(6.6, 7.2), q(11.0, 7.2)], 6)
        prof = [(1.35, .85), (1.66, 1.0), (1.55, .80), (1.66, .68), (1.36, .50), (.80, .30), (.05, .04)]
        root, tip = cp.weight(c, 1.0), cp.weight(c, 1.0, 1.0)
        def W(p, p0=p0, o=o, root=root, tip=tip):
            f = round(min(1.0, max(0.0, KB.dot(sub(p, p0), o) / 12.0)) * 3) / 3.0
            return {q: v for q, v in {q: root.get(q, 0) * (1 - f) + tip.get(q, 0) * f for q in set(root) | set(tip)}.items() if v > .02}
        parts.append(F.sweep(path, lambda f: F.circle(5, prof[int(round(f * 6))][0] * size, prof[int(round(f * 6))][1] * size),
                             lambda f, k: sh.uv(13.0 * f, 2.6 * math.cos(2 * math.pi * k)), W, up=lambda f, o=o: add((0, 0, 1), o, .6), flip=True, crease=70))
    return KB.join(*parts), sh.image()


# --------------------------------------------------------------------------- drawings
def _spread(row, size):
    """an F image whose columns (or rows) carry these numbers"""
    from PIL import Image
    im = Image.new('F', (len(row), 1))
    im.putdata([float(v) for v in row])
    return im.resize((size[0], 1), Image.BICUBIC).resize(size, Image.NEAREST)


def _down(col, size):
    from PIL import Image
    im = Image.new('F', (1, len(col)))
    im.putdata([float(v) for v in col])
    return im.resize((1, size[1]), Image.BICUBIC).resize(size, Image.NEAREST)


def cape_art():
    """one half of the cape (front edge left, middle of the back right): violet cloth in folds, tone-in-tone moons,
    a border of vines along the edge and the tall arabesque band above the hem, all in gold thread"""
    import texatlas as TA
    from PIL import Image, ImageChops, ImageFilter
    sh = F.Sheet(-1.0, -CAPE_H - 1.0, CAPE_W + 1.0, 1.0, 13, (30, 22, 66))
    W_, H_ = sh.size
    fold = _spread([folds(max(0, min(CAPE_W, -1.0 + (CAPE_W + 2) * i / 599.0))) for i in range(600)], sh.size)
    ts = [min(1.0, max(0.0, (i / 199.0 * (CAPE_H + 2) - 1) / CAPE_H)) for i in range(200)]
    depth, light = _down([deep(t) / deep(1.0) for t in ts], sh.size), _down([96 + 30 * F.step(0, .25, t) - 14 * F.step(.6, 1, t) for t in ts], sh.size)
    n1, n2 = F.noise(sh.size, 90, 71, 13).convert('F'), F.noise(sh.size, 2.4, 72, 26).convert('F')
    lum = TA.calc(lambda a: a['l'] + (a['f'] * 46.0 + a['max'](a['f'], 0) * 16.0) * (.25 + .75 * a['d']) + a['n'] - 128.0 + (a['m'] - 128.0) * .55, l=light, f=fold, d=depth, n=n1, m=n2)
    sh.rgb = TA.ramp(TA.to_l(lum), VIOLET)
    # tone in tone: moons and four-pointed stars
    toned = []
    for i in range(8):
        for j in range(8):
            x, y = 9.5 + 9.6 * j + 4.8 * (i % 2), -7.0 - 8.2 * i
            if x < CAPE_W + 3:
                toned.append(F.moon(x, y, 2.1, 96, .95, 60 + 60 * (i % 2)))
                r = 1.15
                toned.append([(x + .55 * (i % 2 * 2 - 1) + (r if k % 2 == 0 else .30) * math.cos(math.pi * k / 4), y + .4 + (r if k % 2 == 0 else .30) * math.sin(math.pi * k / 4)) for k in range(8)])
    m = sh.mask(*toned)
    sh.rgb.paste((150, 136, 222), (0, 0), m.point([int(i * .24) for i in range(256)]))
    sh.rgb.paste((14, 9, 40), (0, 0), ImageChops.subtract(ImageChops.offset(m, 1, 2), m).point([int(i * .5) for i in range(256)]))
    # the dark fields of border and band
    n = 6
    step_ = CAPE_W / n
    cx = [step_ * (i + .5) for i in range(n)]
    wave = lambda d: [(x, -CAPE_H + 15.6 + d - 2.1 * math.cos(2 * math.pi * x / step_)) for x in [CAPE_W * i / 240.0 for i in range(-4, 245)]]
    band_ = sh.mask(wave(0) + [(CAPE_W + 2, -CAPE_H - 2), (-2, -CAPE_H - 2)])
    edge = sh.mask([(-2, 2), (5.4, 2), (5.4, -CAPE_H - 2), (-2, -CAPE_H - 2)])
    dark = ImageChops.lighter(band_, edge)
    under = TA.ramp(TA.to_l(TA.calc(lambda a: a['x'] * .62 - 8, x=lum)), [(0, (4, 3, 14)), (70, (20, 14, 44)), (130, (44, 32, 84)), (200, (84, 66, 140)), (255, (150, 130, 210))])
    sh.shadow(dark, .7, .6)
    sh.rgb.paste(under, (0, 0), dark)
    gold, thin = [], []
    y0 = -CAPE_H + 1.7
    for k, x in enumerate(cx):
        for s in (1, -1):
            q = lambda *p: [(x + s * a, y0 + c) for a, c in p]
            thin.append((F.curve(q((.0, .5), (2.6, 2.6), (3.5, 5.8), (2.4, 9.2), (.0, 13.2)), 24), F.taper(.80, .5, .16)))         # the tulip
            thin.append((F.curve(q((.0, 2.6), (1.5, 4.0), (1.9, 6.0), (1.2, 8.0), (.0, 10.2)), 20), F.taper(.42, .3, .1)))
            c = (x + s * 4.55, y0 + 4.3)
            thin.append((F.spiral(c[0], c[1], .18, 1.95, 200, 200 - s * 610, 60) if s > 0 else F.spiral(c[0], c[1], .18, 1.95, -20, -20 + 610, 60), F.taper(.55, .5, .5)))
            thin.append((F.curve(q((.2, .4), (2.4, .9), (4.4, 1.5), (5.9, 3.0)), 14), F.taper(.55, .3, .5)))
            c = (x + s * 4.5, y0 + 9.4)
            thin.append((F.spiral(c[0], c[1], .15, 1.35, 250, 250 + s * 500, 50) if s > 0 else F.spiral(c[0], c[1], .15, 1.35, -70, -70 - 500, 50), F.taper(.45, .4, .4)))
            thin.append((F.curve(q((3.4, 6.2), (4.4, 7.2), (5.7, 8.0), (5.85, 9.6)), 12), F.taper(.45, .1, .4)))
            gold.append(q((2.9, 9.6), (3.4, 11.4), (2.4, 12.6), (2.1, 10.9)))
            gold.append(q((3.0, 1.9), (4.2, 2.4), (3.9, 1.3)))
        gold.append([(x, y0 + 9.1), (x + .8, y0 + 7.0), (x, y0 + 5.0), (x - .8, y0 + 7.0)])
    for i in range(16):                                         # the vine along the front edge
        y = -2.4 - 4.35 * i
        if y < -CAPE_H + 17:
            break
        s = 1 if i % 2 else -1
        a0 = 90 if s > 0 else 270
        thin.append((F.spiral(2.7 + .55 * s, y - 2.1, .14, 1.25, a0, a0 + 470, 44), F.taper(.42, .4, .4)))
        thin.append((F.curve([(2.7 - s * 1.5, y + .3), (2.7 - s * .5, y - .9), (2.7 + s * 1.5, y - 1.2), (2.7 + s * 1.85, y - 2.4)], 14), F.taper(.42, .3, .4)))
        gold.append([(2.7 - s * 1.6, y - 3.4), (2.7 - s * .9, y - 2.5), (2.7 - s * 1.0, y - 3.9), (2.7 - s * 1.75, y - 4.6)])
    line = lambda x, w, y1=-CAPE_H: ([(x, 1.5), (x, y1)], w)
    rules = [line(.45, 1.15), line(5.1, .75, -CAPE_H + 15.2), line(4.25, .20, -CAPE_H + 15.6), (wave(0), .85), (wave(-1.25), .24), ([(-2, -CAPE_H + .45), (CAPE_W + 2, -CAPE_H + .45)], 1.25),
             ([(-2, -CAPE_H + 1.65), (CAPE_W + 2, -CAPE_H + 1.65)], .24)]
    m = ImageChops.lighter(ImageChops.lighter(sh.strokes(thin), sh.mask(*gold)), sh.strokes(rules))
    sh.metal(m, GOLD, .20, 1.0, 158, 22, True, 73)
    # thread: fine slanting stitches over the gold
    st = Image.new('L', (8, 8), 128)
    st.putdata([128 + (52 if (x + y) % 4 == 0 else -34 if (x + y) % 4 == 2 else 0) for y in range(8) for x in range(8)])
    tile = Image.new('L', sh.size)
    for y in range(0, H_, 8):
        for x in range(0, W_, 8):
            tile.paste(st, (x, y))
    sh.rgb.paste(ImageChops.multiply(sh.rgb, Image.merge('RGB', (tile.point([min(255, int(i * 1.25 + 70)) for i in range(256)]),) * 3)), (0, 0), m)
    beads = []
    for x in cx:
        for s in (1, -1):
            beads += [(x + s * 4.55, y0 + 4.3, .62), (x + s * 4.5, y0 + 9.4, .5)]
        beads += [(x, y0 + 7.0, .55), (x - step_ / 2, y0 + 12.9, .72)]
    _beads(sh, beads + [(CAPE_W - .0, y0 + 12.9, .72)], TEAL)
    # folds over the embroidery too
    sh.rgb = ImageChops.multiply(sh.rgb, Image.merge('RGB', (TA.to_l(TA.calc(lambda a: 238.0 + a['f'] * 34.0 * a['d'], f=fold, d=depth)),) * 3))
    return sh


TEAL = [(0, (2, 22, 24)), (90, (10, 84, 80)), (150, (40, 158, 142)), (200, (130, 226, 204)), (255, (236, 255, 248))]
RUBY = [(0, (24, 0, 14)), (90, (98, 8, 52)), (150, (178, 34, 96)), (200, (240, 120, 168)), (255, (255, 236, 246))]


def _round(x, y, r, n=22):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _beads(sh, places, stops):
    """small round stones in gold settings: (x, y, radius)"""
    sh.metal(sh.mask(*[_round(x, y, r * 1.45) for x, y, r in places]), GOLD, .16, 1.0, 168, 8, True, 74)
    m = sh.mask(*[_round(x, y, r) for x, y, r in places])
    sh.put(m, F.relief(m, .4 * sh.dpu, stops, .9, 128, 6, 75))
    sh.put(sh.mask(*[_round(x - r * .3, y + r * .35, r * .28, 10) for x, y, r in places]), (250, 255, 252))


def talon_art():
    """a talon from its socket (left) to the point (right)"""
    from PIL import ImageChops
    sh = F.Sheet(-.4, -2.9, 13.4, 2.9, 14, (60, 74, 84))
    full = sh.mask([(-.4, 2.9), (13.4, 2.9), (13.4, -2.9), (-.4, -2.9)])
    sh.put(full, F.relief(full, 6, ICE, .8, 142, 18, 81))
    lines = [(F.curve([(1.6, y), (6.0, y * .8), (13.0, y * .25)], 12), F.taper(.30, .3, .05)) for y in (-2.0, -1.2, .1, 1.2, 2.0)]
    sh.rgb.paste((12, 74, 78), (0, 0), ImageChops.multiply(sh.strokes(lines), sh.mask([(1.5, 2.9), (9.5, 2.9), (9.5, -2.9), (1.5, -2.9)])).point([int(i * .75) for i in range(256)]))
    sh.metal(sh.strokes([([(1.2, .65), (12.8, .05)], F.taper(.75, .9, .1)), ([(1.2, -.65), (12.8, -.05)], F.taper(.75, .9, .1))]), ICE, .3, 1.0, 206, 8, False, 82)
    sh.metal(sh.mask([(-.4, 3), (2.3, 3), (3.4, 0), (2.3, -3), (-.4, -3)]), GOLD, .35, 1.0, 158, 14, True, 83)
    sh.etch(sh.strokes([([(1.1, 3), (1.1, -3)], .22), ([(1.7, 3), (2.6, 0), (1.7, -3)], .18)]), .7)
    return sh


ICE = [(0, (8, 20, 30)), (60, (38, 66, 82)), (110, (92, 128, 144)), (150, (150, 184, 196)), (190, (206, 228, 234)), (225, (240, 250, 252)), (255, (255, 255, 255))]


def lining_art():
    """the inside of the cape: dark satin"""
    import texatlas as TA
    sh = F.Sheet(-1.0, -CAPE_H - 1.0, CAPE_W + 1.0, 1.0, 4.2, (30, 22, 66))
    fold = _spread([-folds(max(0, min(CAPE_W, -1.0 + (CAPE_W + 2) * i / 599.0))) for i in range(600)], sh.size)
    lum = TA.calc(lambda a: 98 + a['f'] * 44.0 + (a['n'] - 128.0) * .7, f=fold, n=F.noise(sh.size, 14, 76, 30).convert('F'))
    sh.rgb = TA.ramp(TA.to_l(lum), [(0, (10, 3, 16)), (70, (38, 12, 42)), (130, (78, 28, 80)), (190, (130, 60, 124)), (255, (206, 140, 196))])
    sh.metal(sh.strokes([([(1.0, 2), (1.0, -CAPE_H - 2)], 2.2), ([(-2, -CAPE_H + 1), (CAPE_W + 2, -CAPE_H + 1)], 2.2)]), GOLD, .6, .9, 120, 16, True, 77)
    return sh


def rope_art():
    """a twisted gold cord: along to the right, around downwards"""
    sh = F.Sheet(0, 0, 28, 5, 9, (40, 24, 10))
    turns = [[(x, -.3), (x + 1.15, -.3), (x + 3.35, 5.3), (x + 2.2, 5.3)] for x in [-4 + 1.5 * i for i in range(24)]]
    sh.metal(sh.mask(*turns), GOLD, .5, 1.1, 160, 12, True, 78)
    return sh.image()


# --------------------------------------------------------------------------- the crescent and the wings behind the shoulders
HORN_X = -21.4
HORN_OUT = [(0, 86.8), (10, 89.6), (19.8, 96.2), (26.8, 106), (28.8, 117.5), (25.6, 128.5), (17.8, 138.6)]      # (side, height) of one half
HORN_IN = [(0, 96.6), (8, 98.4), (14.8, 103.4), (19.2, 110.6), (20.6, 119), (20.2, 128), (17.8, 138.6)]


def _wing_bones(b, sg):
    chest, wing = b.node('Mesh23'), b.node('Mesh22' if sg > 0 else 'Mesh13')

    def W(p):
        f = round(F.step(9.0, 27.0, abs(p[1])) * 6) / 6.0
        return {k: v for k, v in ((chest, 1 - f), (wing, f)) if v > 0}
    return W


def crescent(b, n=16):
    """the gold crescent the wings hang on: dark steel with raised gold rims and scrolls, a stone in the middle"""
    from PIL import ImageChops
    sh = F.Sheet(-1.5, -.5, 58, 10.5, 15, (18, 17, 24))
    oc, ic = F.curve(HORN_OUT, n), F.curve(HORN_IN, n)
    L = [0.0]
    for p, q in zip(oc, oc[1:]):
        L.append(L[-1] + dist(p, q))
    k = 56.5 / L[-1]
    prof = [(0, 0), (.02, .72), (.09, 1.0), (.17, .70), (.34, .84), (.5, .98), (.66, .84), (.83, .70), (.91, 1.0), (.98, .72), (1, 0)]
    parts = []
    for sg in (1, -1):
        W = _wing_bones(b, sg)
        for face in (1, -1):
            rows, uvs = [], []
            for i in range(n + 1):
                f = i / float(n)
                th = 1.9 * (1 - .82 * f ** 2.6)
                rows.append([(HORN_X + face * th * h - .05 * (lerp(oc[i], ic[i], q)[0]), sg * lerp(oc[i], ic[i], q)[0] + .2, lerp(oc[i], ic[i], q)[1]) for q, h in prof])
                uvs.append([sh.uv(L[i] * k, 10 * q) for q, h in prof])
            parts.append(F.loft(rows, uvs, W, flip=(sg * face) > 0, crease=42))
    # the stone and its setting, front and back
    for face in (1, -1):
        c = (HORN_X + face * 1.8, .2, 91.7)
        parts.append(F.dome(c, (face, 0, 0), (0, 0, 1), 3.5, 2.5, 1.5, lambda x, y: sh.uv(3.0 * abs(y), 5 + 4.0 * x), {b.node('Mesh23'): 1.0}, 16, 3))
    # -- art
    w = lambda i: dist(oc[i], ic[i])
    full = sh.mask([(-1.5, -.5), (58, -.5), (58, 10.5), (-1.5, 10.5)])
    sh.put(full, F.relief(full, 8, IRON, 1.0, 124, 26, 91))
    scr = []
    x, s, j = 6.4, 1, 0
    while x < 50:                                               # scrolls that get smaller towards the horn
        r = 2.05 * (1 - .52 * x / 56.0)
        y = 5 + s * .9
        a0 = 200 if s > 0 else 160
        scr.append((F.spiral(x, y, .2, r, a0, a0 + s * 590, 56), F.taper(.62, .5, .62)))
        nx = x + r * 2.5
        scr.append((F.curve([(x - r * .9, y - s * r * .55), (x + r * .2, y - s * r * 1.25), (x + r * 1.5, y - s * r * .9), (nx, 5 - s * .2)], 16), F.taper(.55, .5, .3)))
        scr.append((F.curve([(x + r * .9, y + s * r * .8), (x + r * 1.7, y + s * r * 1.1), (x + r * 2.2, y + s * r * .3)], 10), F.taper(.5, .5, .08)))
        x, s, j = nx, -s, j + 1
    scr.append((F.curve([(x - 1.5, 5), (54, 5)], 6), F.taper(.6, .5, .05)))
    m = ImageChops.multiply(sh.strokes(scr), sh.mask([(-1.5, 1.7), (58, 1.7), (58, 8.3), (-1.5, 8.3)]))
    sh.metal(m, GOLD, .22, 1.0, 164, 10, True, 93)
    for y0, y1 in ((-.5, 1.55), (8.45, 10.5)):
        r = sh.mask([(-1.5, y0), (58, y0), (58, y1), (-1.5, y1)])
        sh.metal(r, GOLD, .5, 1.0, 172, 14, True, 95)
    sh.etch(sh.strokes([([(-1.5, y), (58, y)], .16) for y in (.62, 9.38)]), .6)
    _stone(sh, 0, 5, 3.1, 4.1, RUBY)
    return KB.join(*parts), sh.image()


def _stone(sh, x, y, a, b, stops, cut=8):
    """a cut stone in a gold setting; a, b: half width and height of the setting"""
    from PIL import ImageFilter
    ell = lambda k: [(x + a * k * math.cos(2 * math.pi * i / 40), y + b * k * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    sh.metal(sh.mask(ell(1.12)), GOLD, .3, 1.0, 170, 10, True, 97)
    m = sh.mask(ell(.80))
    sh.put(m, F.relief(m, .30 * min(a, b) * sh.dpu, stops, .8, 122, 8, 98))
    core = sh.mask(ell(.42)).filter(ImageFilter.GaussianBlur(.12 * a * sh.dpu))
    sh.rgb.paste(stops[-2][1], (0, 0), core.point([int(i * .45) for i in range(256)]))
    sh.put(sh.mask([(x - a * .34 + a * .17 * math.cos(t), y + b * .36 + b * .13 * math.sin(t)) for t in [math.pi * i / 8 for i in range(16)]]).filter(ImageFilter.GaussianBlur(1.2)), (255, 250, 254))


FEATHER = [(0, (3, 5, 10)), (50, (13, 14, 32)), (95, (32, 30, 72)), (135, (60, 54, 122)), (175, (98, 88, 166)), (215, (152, 140, 208)), (255, (226, 220, 250))]


def feather_art():
    """two long feathers (upper and lower half of the sheet), quill left, tip right: 40 x 6 units each"""
    import texatlas as TA
    from PIL import Image, ImageChops, ImageFilter
    sh = F.Sheet(0, 0, 40, 13, 14, (8, 9, 22))
    W_, H_ = sh.size
    rnd = __import__('random').Random(17)
    for k in (0, 1):
        y0 = 3.2 + 6.6 * k
        # brightness: dark at the quill's end and at the lower vane's edge, light along the upper one, pale tip
        g = Image.new('L', (40, 13))
        g.putdata([max(0, min(255, int(70 + 62 * F.step(4, 24, x) + 34 * F.step(28, 39, x) + (9.0 if 12.5 - y > y0 else -14.0) * abs(12.5 - y - y0) / 1.6))) for y in range(13) for x in range(40)])
        lum = g.resize(sh.size, Image.BICUBIC)
        lum = ImageChops.add(lum, F.noise(sh.size, 22, 100 + k, 26), 1, -128)
        part = sh.mask([(0, y0 - 3.25), (40, y0 - 3.25), (40, y0 + 3.25), (0, y0 + 3.25)])
        sh.rgb.paste(TA.ramp(lum, FEATHER), (0, 0), part)
        barbs, dark, gaps = [], [], []
        x = 1.0
        while x < 41:
            for s in (1, -1):
                line = F.curve([(x, y0 + s * .12), (x + 1.1, y0 + s * 1.5), (x + 3.0, y0 + s * 3.25)], 8)
                (barbs if rnd.random() < .52 else dark).append((line, rnd.uniform(.07, .17)))
                if rnd.random() < .055:
                    gaps.append((line[3:], F.taper(.30, .02, .34)))
            x += .27
        sh.rgb.paste((160, 150, 218), (0, 0), sh.strokes(barbs).point([int(i * .34) for i in range(256)]))
        sh.rgb.paste((3, 6, 14), (0, 0), sh.strokes(dark).point([int(i * .50) for i in range(256)]))
        sh.rgb.paste((3, 10, 12), (0, 0), sh.strokes(gaps).point([int(i * .85) for i in range(256)]))
        rim = sh.strokes([([(0, y0 + s * 3.0), (40, y0 + s * 3.0)], 1.0) for s in (1, -1)]).filter(ImageFilter.GaussianBlur(4))
        sh.rgb.paste((6, 40, 36), (0, 0), rim.point([int(i * .55) for i in range(256)]))
        sh.metal(sh.strokes([([(0, y0), (39.5, y0)], lambda f: .62 * (1 - f) + .10)]), ICE, .16, 1.0, 150, 10, True, 103)
    return sh


def feather(path, width, up, sh, W, k, bow=.5, n_across=4, both=True, tip=1.0):
    """one feather along path (points), up(f): the direction it faces; k: which picture; bow: how far its vanes hang"""
    n = len(path) - 1
    prof = lambda f: (.34 + .66 * F.step(0, .22, f)) * (1 - max(0.0, (f - .55) / .45) ** 2.2) + .012
    qs = [-1 + 2 * j / float(n_across) for j in range(n_across + 1)]
    y0 = 3.2 + 6.6 * k
    out = []
    for face in ((1, -1) if both else (1,)):
        rows, uvs = [], []
        for i, p in enumerate(path):
            f = i / float(n)
            d = KB.unit(sub(path[min(n, i + 1)], path[max(0, i - 1)]))
            u = up(f) if callable(up) else up
            s = KB.unit(KB.cross(d, u))
            h = KB.cross(s, d)
            w = width * prof(f)
            rows.append([add(add(p, s, w * q), h, -bow * abs(q) ** 1.6 * w / width + face * .06) for q in qs])
            uvs.append([sh.uv(39.6 * f * tip, y0 + 3.1 * q * (.55 + .45 * min(1.0, prof(f) * 1.6))) for q in qs])
        out.append(F.loft(rows, uvs, W, flip=face < 0, crease=70))
    return KB.join(*out)


def wings(b, n=11):
    """the wings: long flight feathers and, on both sides, two rows of coverts"""
    sh = feather_art()
    oc = F.curve(HORN_OUT, 100)
    tips = [(32.5, 98.5), (39.5, 106.5), (44.6, 117.5), (47.0, 130.0), (46.0, 143.5), (42.0, 157.0), (36.2, 170.5)]
    parts = []
    for sg in (1, -1):
        W = _wing_bones(b, sg)

        def one(g, reach, width, dx, tilt, seg, k, both, face):
            root = oc[int(round(40 + 52 * g))]
            root = (root[0] - 1.6, root[1])
            t = _cr(tips, g * (len(tips) - 1))
            t = lerp(root, t, reach)
            # they leave the crescent outwards and bend up
            d = sub(t, root)
            L = math.hypot(*d)
            nrm = (d[1] / L, -d[0] / L)
            m1, m2 = add(lerp(root, t, .33), nrm, .105 * L), add(lerp(root, t, .70), nrm, .085 * L)
            line = F.curve([root, m1, m2, t], seg)
            bend = lambda f: 1.9 * math.sin(math.pi * .5 * f) * reach            # the tips lean back
            path = [(HORN_X - 1.2 + dx - bend(i / float(seg)), sg * y + .2, z) for i, (y, z) in enumerate(line)]
            up = KB.unit((face * math.cos(math.radians(tilt)), sg * math.sin(math.radians(tilt)) * nrm[0], math.sin(math.radians(tilt)) * nrm[1]))
            parts.append(feather(path, width, up, sh, W, k, .55, 4, both, 1.0))
        for i in range(n):
            g = i / float(n - 1)
            one(g, 1.0, 2.7 + 1.1 * g, .16 * (i % 2) + .03 * i, 13, 8, i % 2, False, 1)
        for face in (1, -1):
            for i in range(9):
                g = (i + .35) / 8.9
                one(min(1, g), .60, 2.5 + .7 * g, face * (.72 + .10 * (i % 2)), 13, 5, (i + 1) % 2, False, face)
            for i in range(7):
                g = (i + .3) / 7.2
                one(min(1, g), .32, 2.2 + .5 * g, face * (1.15 + .10 * (i % 2)), 13, 3, i % 2, False, face)
    return KB.join(*parts), sh.image()


# --------------------------------------------------------------------------- the helmet
AXIS = (-8.6, .4)                       # an upright line through the middle of the head
EYE = (-4.58, 1.85, 111.17)             # the left eye, its side measured from the middle
CROWN = 124.4


def _iron(sh, seed, *polys):
    """dark polished steel in these polygons"""
    m = sh.mask(*polys)
    sh.put(m, F.relief(m, 7, IRON, .8, 122, 16, seed))
    sh.sheen(m, 64, 2.6, .20, seed + 1)
    return m


def _scroll(line, r, turns=1.55, w=.5, side=1):
    """a tendril: strokes for a stem along line (points) that ends in a spiral of radius r on its left (side 1) or right"""
    (x0, y0), (x1, y1) = line[-2], line[-1]
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    cx, cy = x1 + r * math.cos(math.radians(a + 90 * side)), y1 + r * math.sin(math.radians(a + 90 * side))
    return [(F.curve(line, 14), F.taper(w, .06, w)), (F.spiral(cx, cy, r, r * .14, a - 90 * side, a - 90 * side + side * 360 * turns, 44), F.taper(w, w, w * .8))]


def helmet(b, face):
    """the masked helmet: a crown that rises to the plume's holder, winged brows, a gold beak, the mask with its eye holes
    and three plates over the neck; the ears stay free"""
    from PIL import ImageChops
    head = {b.node('Mesh28'): 1.0}
    sh = F.Sheet(-1, -1.5, 37, 31, 24, (14, 13, 19))
    parts = []
    dome_rows = 11

    def zb(a):
        return 113.5 + 1.5 * F.step(20, 85, abs(a)) - .6 * F.step(120, 170, abs(a))

    def dome(a, h, off=0.0):
        k = min(1.0, max(0.0, h))
        rho = .285 + .715 * (1 - k ** 2.5) ** .62
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        r = (6.15 + .35 * F.step(60, 150, abs(a))) * rho + off + .55 * F.bump(a, 0, 7) * (1 - .4 * h) + .4 * F.bump(abs(a), 180, 8)
        return (AXIS[0] - 4.1 * k ** 1.25 + c * r, AXIS[1] + s_ * r * 1.02, zb(a) + (CROWN - zb(a)) * h)
    # crown: x = degrees / 13.5, y = height
    hs = [0, .035, .10, .15, .26, .40, .55, .70, .83, .93, 1.0]
    rim = [0, .42, .48, .10, .12, .12, .10, .08, .06, .04, .0]
    for sg in (1, -1):
        cols = [180.0 * i / 18 for i in range(19)]
        cols = [180 * (q / 180) ** 1.12 for q in cols]
        parts.append(F.loft([[dome(sg * a, h, o) for a in cols] for h, o in zip(hs, rim)], [[sh.uv(a / 13.5, 12.6 * h) for a in cols] for h in hs], head, flip=sg < 0, crease=44))
    # winged brows: from the middle of the brow out to a point over each ear
    E0 = [(-1.75, .0, 112.7), (-2.35, 2.2, 113.5), (-3.9, 4.7, 114.6), (-6.6, 8.2, 116.8), (-10.4, 14.6, 122.6)]
    E1 = [(-1.95, .0, 116.4), (-2.9, 2.4, 117.0), (-4.7, 4.6, 118.2), (-7.5, 7.6, 119.8), (-10.4, 14.6, 122.9)]
    nf = 12
    c0, c1 = F.curve(E0, nf), F.curve(E1, nf)
    prof = [(0, 0), (.05, .40), (.17, .46), (.27, .14), (.5, .24), (.73, .14), (.83, .46), (.95, .40), (1, 0)]
    for sg in (1, -1):
        for face_ in (1, -1):
            rows, uvs = [], []
            for i in range(nf + 1):
                f = i / float(nf)
                d = KB.unit(sub(c0[min(nf, i + 1)], c0[max(0, i - 1)]))
                up = KB.unit(sub(c1[min(nf - 1, i)], c0[min(nf - 1, i)]))
                nn = KB.unit(KB.cross(d, up))
                if nn[0] < 0:
                    nn = tuple(-v for v in nn)
                th = (1 - .7 * f) * (1.0 if face_ > 0 else -.6)
                rows.append([(lambda p: (p[0], AXIS[1] + sg * p[1], p[2]))(add(lerp(c0[i], c1[i], q), nn, h * th)) for q, h in prof])
                uvs.append([sh.uv(15.2 + 19.6 * f, 6.6 * q * (1 - .55 * f) + 2.0 * f) for q, h in prof])
            parts.append(F.loft(rows, uvs, head, flip=sg * face_ > 0, crease=46))
    # the mask: rings from the eye hole outwards, on the face
    hull = H.Skull([KB.pick(face, lambda c, t: abs(c[1] - .4) < 5.9 and c[0] > -9.5)], AXIS, 102.5, 116.5, .5, 5)

    def skin(a, z):
        return hull.at(max(-84.0, min(84.0, a)), z)

    def on(a, z, off):
        r = max(skin(a, z), skin(a, z + .8) - .35, skin(a, z - .8) - .35) + off
        return (AXIS[0] + r * math.cos(math.radians(a)), AXIS[1] + r * math.sin(math.radians(a)), z)
    ea = math.degrees(math.atan2(EYE[1], EYE[0] - AXIS[0]))
    m_ = 24
    hole = []
    for i in range(m_):                                         # an almond, its outer corner raised
        t = 2 * math.pi * i / m_
        x, y = math.cos(t), math.sin(t)
        hole.append((ea + 13.5 * x, EYE[2] + .08 + .86 * y * (1 - .35 * abs(x)) + .34 * x))
    edge_ = [(0, 114.6), (13, 115.0), (30, 115.4), (52, 115.9), (72, 115.6), (79, 112.6), (76, 109.2), (62, 106.6), (47, 104.6), (36, 106.0), (24, 107.5), (11, 108.6), (0, 108.0)]
    ring_ = [(0, 111.3)] + edge_                                # starts in the middle of the face
    line = F.even(ring_ + ring_[:1], 240)
    outer = []
    for i in range(m_):                                         # the outline seen from the eye, in the same directions
        t = 2 * math.pi * i / m_
        want = math.atan2(math.sin(t) * 3.2, math.cos(t))
        best = min(line, key=lambda p: abs((math.atan2((p[1] - EYE[2]) * 3.2, (p[0] - ea) / 13.5 * 3.0) - want + math.pi) % (2 * math.pi) - math.pi))
        outer.append(best)
    qs = [(0, -.05), (.06, .40), (.17, .46), (.27, .20), (.5, .26), (.76, .20), (.85, .44), (.95, .40), (1, -.05)]
    mx = lambda a, z: (15.2 + (a + 0.0) * .105, 9.0 + (z - 104.0) * .86)
    for sg in (1, -1):
        rows, uvs = [], []
        for q, h in qs:
            r = [lerp(hole[i % m_], outer[i % m_], q) for i in range(m_ + 1)]
            rows.append([on(sg * a, z, .30 + h) for a, z in r])
            uvs.append([sh.uv(*mx(a, z)) for a, z in r])
        parts.append(F.loft(rows, uvs, head, flip=sg > 0, crease=46))
    # the beak between the eyes
    rows, uvs = [], []
    for i, (z, w, h) in enumerate(((115.6, .5, .5), (114.4, 1.5, .85), (112.9, 1.15, 1.0), (111.2, .62, .95), (109.6, .60, .85), (108.2, .72, .75), (107.0, .05, .35))):
        x = on(0, z, .30)[0]
        rows.append([(x - .5, AXIS[1] - w, z), (x + .55 * h, AXIS[1] - w * .45, z), (x + h, AXIS[1], z - .1), (x + .55 * h, AXIS[1] + w * .45, z), (x - .5, AXIS[1] + w, z)])
        uvs.append([sh.uv(27.0 + 8.0 * i / 6.0, 20.6 + 1.6 * q) for q in (-1, -.45, 0, .45, 1)])
    parts.append(F.loft(rows, uvs, head, flip=True, crease=36))
    # plates over the neck
    for k, (z1, z0, a0, r1, r0) in enumerate(((114.6, 110.0, 119, 6.6, 6.9), (110.9, 106.4, 110, 6.75, 7.2), (107.2, 102.4, 88, 7.0, 8.4))):
        cols = [a0 + (360 - 2 * a0) * j / 20.0 for j in range(21)]
        pr = [(0, 0), (.08, .1), (.70, .16), (.78, .46), (.92, .46), (1, 0)]
        rows, uvs = [], []
        for q, h in pr:
            z = z1 + (z0 - z1) * q
            row, ur = [], []
            for a in cols:
                m = abs(a - 180) / (180 - a0)
                dip = 1.0 * F.bump(a, 180, 26) * q - 2.4 * m ** 5 * q
                r = r1 + (r0 - r1) * q ** 1.4 + h
                row.append((AXIS[0] - .2 + r * math.cos(math.radians(a)), AXIS[1] + r * .97 * math.sin(math.radians(a)), z - dip))
                ur.append(sh.uv(abs(a - 180) / 13.5 + .1, 15.0 + 5.0 * k + 4.4 * (1 - q)))
            rows.append(row)
            uvs.append(ur)
        parts.append(F.loft(rows, uvs, head, flip=True, crease=44))
    # the plume's holder
    a, z = (AXIS[0] - 3.9, AXIS[1], CROWN - .8), (-18.9, .3, 136.0)
    pr = [(0, 2.0), (.05, 2.45), (.13, 2.45), (.17, 1.75), (.30, 1.55), (.42, 1.60), (.46, 2.0), (.54, 2.0), (.58, 1.60), (.78, 1.62), (.83, 2.15), (.93, 2.45), (1.0, 2.2), (1.0, 1.2)]
    d = KB.unit(sub(z, a))
    sd = KB.unit(KB.cross(d, (0, 0, 1)))
    hh = KB.cross(sd, d)
    rows = [[add(add(lerp(a, z, f), sd, r * x), hh, r * y) for x, y in F.circle(12)] for f, r in pr]
    parts.append(F.loft(rows, [[sh.uv(26.0 + 9.0 * j / 12.0, 9.0 + 10.0 * f) for j in range(13)] for f, r in pr], head, flip=True, crease=40))
    # moon and stone on the brow
    def seat(a, h, off=.12):
        p = dome(a, h, off)
        u, v = sub(dome(a + 2, h, off), dome(a - 2, h, off)), sub(dome(a, h + .02, off), dome(a, h - .02, off))
        return p, KB.unit(KB.cross(u, v))
    p, nn = seat(0, .30, .1)
    parts.append(F.dome(p, nn, (0, 0, 1), 1.45, 1.05, .75, lambda x, y: sh.uv(33.6 + 1.05 * y, 26.6 + 1.45 * x), head, 14, 3))
    moonA, moonB = [], []
    for i in range(25):
        t = math.radians(118 + 304.0 * i / 24)
        w = 1.15 * math.sin(math.pi * i / 24.0) ** .8
        moonA.append((3.1 * math.cos(t), 3.1 * math.sin(t)))
        moonB.append(((3.1 - w) * math.cos(t), (3.1 - w) * math.sin(t)))
    rows, uvs = [], []
    for i in range(25):
        row, ur = [], []
        for q, h in ((0, -.1), (.2, .42), (.5, .58), (.8, .42), (1, -.1)):
            x, y = lerp(moonA[i], moonB[i], q)
            pp, n2 = seat(x * 9.6, .30 + y / 11.0)
            row.append(add(pp, n2, h))
            ur.append(sh.uv(33.4 + .45 * x, 29.4 + .2 * (q - .5)))
        rows.append(row)
        uvs.append(ur)
    g = F.loft(rows, uvs, head, crease=60)
    if sum(KB.dot(x, nn) for x in g.N) < 0:
        g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in x) for x in g.N]
    parts.append(g)
    # -- art: the crown
    _iron(sh, 111, [(-1, -1.5), (14.2, -1.5), (14.2, 13.6), (-1, 13.6)])
    scr = []
    scr += _scroll([(1.0, 2.2), (2.6, 3.0), (3.6, 5.0), (3.1, 6.8)], .95, w=.42, side=1)
    scr += _scroll([(1.0, 2.2), (3.6, 2.4), (5.4, 3.2), (6.2, 5.0)], .95, w=.42, side=-1)
    scr += _scroll([(5.6, 3.3), (7.6, 2.5), (9.2, 2.9), (10.0, 4.4)], .85, w=.40, side=1)
    scr += _scroll([(4.0, 6.0), (5.6, 7.0), (6.6, 7.2), (7.8, 6.7)], .80, w=.36, side=-1)
    scr += _scroll([(12.8, 2.4), (11.6, 3.4), (11.3, 5.4), (12.0, 7.0)], .75, w=.36, side=1)
    scr += _scroll([(8.4, 6.8), (9.6, 7.8), (9.4, 9.3), (8.4, 9.9)], .65, w=.32, side=1)
    sh.metal(sh.strokes(scr), GOLD, .17, 1.0, 166, 10, True, 113)
    ridge = sh.strokes([([(-.4, 0), (-.4, 13)], 1.9), ([(13.7, 0), (13.7, 13)], 1.5), ([(-1, .7), (14.2, .7)], 1.5), ([(-1, 11.9), (14.2, 11.9)], 1.3)])
    sh.metal(ridge, GOLD, .32, 1.0, 168, 12, True, 115)
    sh.etch(sh.strokes([([(-1, .42), (14.2, .42)], .10), ([(-1, 1.0), (14.2, 1.0)], .10)]), .55)
    # the winged brows
    top, low = [(15.2 + 19.6 * f, 6.6 * (1 - .55 * f) + 2.0 * f) for f in (0, .25, .5, .75, 1)], [(15.2 + 19.6 * f, 2.0 * f) for f in (0, .25, .5, .75, 1)]
    _iron(sh, 121, [(14.4, -1.2)] + low[1:] + [(36.4, 1.4), (36.4, 5.6)] + top[::-1] + [(14.4, 7.4)])
    scr = []
    for f, sd_ in ((.10, 1), (.27, -1), (.44, 1), (.60, -1)):
        x, y = 15.2 + 19.6 * f, 3.3 * (1 - .55 * f) + 2.0 * f
        scr += _scroll([(x - 1.5, y - .6 * sd_), (x - .2, y - 1.15 * sd_), (x + 1.5, y - .95 * sd_)], .92 * (1 - .4 * f), w=.40 * (1 - .3 * f), side=sd_)
    scr.append((F.curve([(28.0, 2.9), (31.0, 3.1), (34.0, 3.4)], 8), F.taper(.5, .4, .05)))
    sh.metal(sh.strokes(scr), GOLD, .17, 1.0, 166, 10, True, 123)
    sh.metal(sh.strokes([([(x, y + .55) for x, y in low], 1.5), ([(x, y - .45) for x, y in top], 1.5), ([(14.7, -1), (14.7, 7.2)], 1.2)]), GOLD, .34, 1.0, 170, 12, True, 125)
    # the mask: dark wine enamel in gold edges
    frame_ = [mx(a, z) for a, z in outer]
    eye_ = [mx(a, z) for a, z in hole]
    c = mx(ea, EYE[2])
    grow = lambda pts, k: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]
    big = sh.mask(grow(frame_, 1.25))
    sh.put(big, F.relief(big, 6, [(0, (6, 1, 8)), (90, (26, 8, 30)), (140, (62, 20, 58)), (190, (112, 48, 98)), (255, (196, 130, 176))], .9, 126, 14, 131))
    scr = _scroll([mx(20, 107.9), mx(34, 108.4), mx(46, 107.6)], .52, w=.24, side=1) + _scroll([mx(44, 105.6), mx(54, 107.4), mx(62, 108.9)], .50, w=.24, side=1)
    scr += _scroll([mx(20, 113.6), mx(36, 114.4), mx(52, 114.3)], .42, w=.22, side=-1) + _scroll([mx(50, 111.2), mx(60, 111.6), mx(68, 112.4)], .42, w=.22, side=1)
    sh.metal(sh.strokes(scr), GOLD, .10, 1.0, 170, 8, True, 133)
    band_ = lambda A, B: sh.mask(A, hole=[B])
    sh.metal(ImageChops.lighter(band_(grow(frame_, 1.2), grow(frame_, .83)), band_(grow(eye_, 1.42), grow(eye_, .9))), GOLD, .20, 1.0, 172, 10, True, 135)
    # neck plates
    for k in range(3):
        y = 15.0 + 5.0 * k
        _iron(sh, 141 + k, [(-1, y - .3), (8.4, y - .3), (8.4, y + 4.7), (-1, y + 4.7)])
        scr = _scroll([(.2, y + 2.6), (1.4, y + 3.5), (2.6, y + 3.3)], .72, w=.34, side=-1) + _scroll([(2.4, y + 1.5), (4.0, y + 1.7), (5.0, y + 2.6)], .62, w=.32, side=1)
        sh.metal(sh.strokes(scr), GOLD, .15, 1.0, 162, 10, True, 145 + k)
        sh.metal(sh.mask([(-1, y - .3), (8.4, y - .3), (8.4, y + 1.05), (-1, y + 1.05)]), GOLD, .3, 1.0, 168, 12, True, 149 + k)
    # beak, holder, stone and moon
    m = sh.mask([(26.6, 18.6), (35.6, 18.6), (35.6, 22.6), (26.6, 22.6)])
    sh.put(m, F.relief(m, 9, GOLD, 1.0, 176, 12, 153))
    sh.rgb.paste((255, 250, 226), (0, 0), sh.strokes([([(26.6, 20.6), (35.6, 20.6)], .34)]).point([int(i * .6) for i in range(256)]))
    m = _iron(sh, 155, [(25.4, 8.4), (35.8, 8.4), (35.8, 19.0), (25.4, 19.0)])
    for y, w in ((9.7, 1.6), (14.0, 1.5), (18.2, 2.2)):
        sh.metal(sh.mask([(25.4, y - w / 2), (35.8, y - w / 2), (35.8, y + w / 2), (25.4, y + w / 2)]), GOLD, .3, 1.0, 168, 12, True, 157)
    dia = lambda x, y, u, v: [(x - u, y), (x, y + v), (x + u, y), (x, y - v)]
    sh.metal(sh.mask(*[dia(26.5 + 2.25 * i, y, .55, 1.1) for i in range(5) for y in (11.9, 16.0)]), GOLD, .16, 1.0, 166, 10, True, 159)
    _stone(sh, 33.6, 26.6, 1.25, 1.65, RUBY)
    m = sh.mask([(30.4, 28.7), (36.6, 28.7), (36.6, 30.6), (30.4, 30.6)])
    sh.put(m, F.relief(m, 6, GOLD, 1.0, 186, 10, 161))
    return KB.join(*parts), sh.image()


# --------------------------------------------------------------------------- the plume
PLUME = [(-18.7, .3, 135.0), (-20.4, .3, 138.8), (-24.3, .2, 140.4), (-28.6, .1, 137.0), (-31.7, .2, 128.5), (-32.8, .4, 117.0), (-31.7, .5, 103.0),
         (-30.8, .6, 88.8), (-31.3, .8, 76.0), (-32.3, 1.0, 62.0), (-35.8, 1.2, 41.0)]
HAIR = [(0, (16, 10, 36)), (55, (48, 34, 88)), (100, (92, 72, 142)), (145, (140, 120, 186)), (190, (188, 172, 222)), (225, (224, 214, 244)), (255, (250, 246, 255))]
WRAP = [(0, (10, 3, 16)), (70, (40, 14, 48)), (120, (76, 32, 84)), (170, (118, 60, 124)), (215, (172, 112, 176)), (255, (232, 190, 232))]


def plume(b, strands=11, seg=16):
    """the tail of pale violet hair from the helmet's holder down the back, bound twice"""
    sh = hair_art()
    line = F.curve(PLUME, 120)
    L = [0.0]
    for p, q in zip(line, line[1:]):
        L.append(L[-1] + dist(p, q))
    top = max(range(len(line)), key=lambda i: line[i][2])

    def at(f):
        x = f * L[-1]
        i = min(len(L) - 2, max(0, next((k for k in range(len(L)) if L[k] > x), len(L)) - 1))
        return lerp(line[i], line[i + 1], (x - L[i]) / (L[i + 1] - L[i]))
    nd = [b.node(n) for n in ('Mesh28', 'Mesh18', 'Mesh24', 'Mesh02', 'Object01')]
    where = {}

    def share(f):
        p = at(f)
        if f * L[-1] < L[top]:
            k = round(F.step(0, 5.0, f * L[-1]) * 3) / 3.0
            w = {nd[0]: .5 * (1 - k), nd[1]: 1 - .5 * (1 - k)}
        else:
            z = p[2]
            for hi, lo, u, v in ((126, 111, 1, 2), (97, 81, 2, 3), (73, 57, 3, 4)):
                if z > lo:
                    k = round(F.step(0, 1, (hi - z) / (hi - lo)) * 6) / 6.0
                    w = {nd[u]: 1 - k, nd[v]: k}
                    break
            else:
                w = {nd[4]: 1.0}
        return {q: v for q, v in w.items() if v > .01}
    body = lambda f: 1.35 + 3.9 * F.step(.0, .17, f) - 1.2 * F.step(.35, .62, f) - 2.6 * F.step(.58, .93, f) - 1.0 * F.step(.9, 1.0, f)
    pinch = lambda f: 1 - .30 * math.exp(-((f - TIES[0]) / .035) ** 2) - .30 * math.exp(-((f - TIES[1]) / .035) ** 2)
    rad = lambda f: max(.12, body(f) * pinch(f))
    rnd = __import__('random').Random(23)
    parts = []

    def strand(f0, f1, off, ang, sway, a, bb, n, uoff):
        fs = [f0 + (f1 - f0) * (i / float(n)) ** 1.45 for i in range(n + 1)]         # closer steps in the bend at the top
        path = []
        for f in fs:
            d = KB.unit(sub(at(min(1, f + .01)), at(max(0, f - .01))))
            sd = KB.unit(KB.cross(d, (0, 1, 0)))
            t = ang + sway * math.sin(5.2 * f + ang)
            p = add(add(at(f), sd, off * rad(f) * math.cos(t)), (0, 1, 0), off * rad(f) * math.sin(t))
            p = tuple(round(v, 5) for v in p)
            path.append(p)
        prof = lambda g: max(.06, (1 - max(0.0, (g - .60) / .40) ** 1.8) * (.62 + .38 * F.step(0, .15, g)))
        real = lambda g_: fs[int(round(g_ * n))]
        g = F.sweep(path, lambda g_: F.circle(5, a * prof((real(g_) - f0) / (f1 - f0)) * (.45 + .55 * rad(real(g_)) / 5.2), bb * prof((real(g_) - f0) / (f1 - f0)) * (.45 + .55 * rad(real(g_)) / 5.2)),
                    lambda g_, k: sh.uv(1 + 42.0 * real(g_), uoff + 2.2 * (k if k <= 1 else k - 1)), {0: 1.0}, up=(0, 1, 0), flip=True, crease=75)
        for i, q in enumerate(g.P):
            j = min(range(len(path)), key=lambda j_: sum((x - y) ** 2 for x, y in zip(path[j_], q)))
            g.W[i] = share(fs[j])
        return g
    parts.append(strand(0, .93, 0, 0, 0, 3.9, 3.9, 14, 0))
    for i in range(strands):
        ang = 2 * math.pi * (i + rnd.uniform(-.25, .25)) / strands
        parts.append(strand(.0, rnd.uniform(.80, 1.0), .66, ang, rnd.uniform(-.30, .30), 2.3, 1.35, seg, .15 + 2.6 * (i % 3)))
    # the bindings
    for t in TIES:
        fs = [t - .034 + .068 * i / 6.0 for i in range(7)]
        pr = [.96, 1.12, 1.04, 1.13, 1.04, 1.12, .96]
        path = [at(f) for f in fs]
        g = F.sweep(path, lambda g_: F.circle(12, rad(t) * 1.30 * pr[int(round(g_ * 6))], rad(t) * 1.30 * pr[int(round(g_ * 6))]), lambda g_, k: sh.uv(1 + 7.0 * g_, 9.0 + 4.6 * abs(2 * k - 1)),
                    share(t), up=(0, 1, 0), flip=True, crease=60)
        parts.append(g)
    return KB.join(*parts), sh.image()


TIES = (.385, .685)


def hair_art():
    import texatlas as TA
    from PIL import Image, ImageChops
    sh = F.Sheet(0, 0, 44, 14, 14, (40, 28, 74))
    W_, H_ = sh.size
    # long streaks: noise stretched along the hair
    a = F.noise((max(8, W_ // 26), H_), 3.2, 171, 60).resize(sh.size, Image.BICUBIC)
    c = F.noise((max(8, W_ // 60), H_), 9.0, 172, 46).resize(sh.size, Image.BICUBIC)
    e = F.noise((max(8, W_ // 40), H_), 1.6, 176, 64).resize(sh.size, Image.BICUBIC)
    base = _spread([74 + 74 * F.step(0, .55, i / 99.0) + 32 * F.step(.7, 1, i / 99.0) for i in range(100)], sh.size)
    lum = TA.calc(lambda q: q['b'] + (q['a'] - 128.0) * .75 + (q['c'] - 128.0) * .8 + (q['e'] - 128.0) * .5, b=base, a=a.convert('F'), c=c.convert('F'), e=e.convert('F'))
    sh.rgb = TA.ramp(TA.to_l(lum), HAIR)
    # the binding: wound cloth between gold rings
    m = sh.mask([(0, 8.7), (9, 8.7), (9, 14), (0, 14)])
    sh.put(m, F.relief(m, 4, WRAP, .8, 128, 16, 173))
    ln = [([(-.5 + x, 14), (1.7 + x, 8.6)], .30) for x in (0, 1.3, 2.6, 3.9, 5.2, 6.5, 7.8)]
    sh.metal(ImageChops.multiply(sh.strokes(ln), m), WRAP, .3, 1.0, 168, 8, True, 174)
    sh.metal(sh.mask([(0, 8.7), (1.6, 8.7), (1.6, 14), (0, 14)], [(7.4, 8.7), (9, 8.7), (9, 14), (7.4, 14)]), GOLD, .4, 1.0, 172, 12, True, 175)
    return sh


# --------------------------------------------------------------------------- the great shoulder plates
SHELL_IN = [(4.4, 5.0, 96.4), (.6, 6.2, 99.7), (-4.5, 7.3, 101.3), (-9.5, 7.8, 101.8), (-14.0, 7.0, 101.1), (-17.6, 5.2, 98.8)]
SHELL_F = [(10.0, 8.0, 86.6), (8.9, 14.2, 88.2), (5.0, 20.8, 90.7), (-1.6, 26.8, 92.8), (-9.4, 35.0, 95.4)]
SHELL_B = [(-9.4, 35.0, 95.4), (-14.6, 27.0, 93.0), (-17.7, 19.6, 91.2), (-18.9, 12.4, 90.0), (-19.2, 4.6, 89.4)]


def _shell(sg, a, q):
    """the shoulder plate without thickness: a 0 (front) .. .5 (the point) .. 1 (back), q 0 (neck) .. 1 (outer edge)"""
    i = _cr(SHELL_IN, a * 5)
    o = _cr(SHELL_F, a * 8) if a <= .5 else _cr(SHELL_B, (a - .5) * 8)
    h, v = math.sin(q * math.pi / 2) ** .92, 1 - math.cos(q * math.pi / 2)
    return (i[0] + (o[0] - i[0]) * h, .4 + sg * (i[1] + (o[1] - i[1]) * h), i[2] + (o[2] - i[2]) * v + 1.3 * math.sin(math.pi * q) ** 1.2)


def _formed(at, us, vs, height, uv, W, inside, back=None, crease=44):
    """a plate: at(u, v) its surface, height(u, v) how far the metal stands out there; inside: a point behind it"""
    e = 1e-3

    def normal(u, v):
        u0, u1, v0, v1 = max(us[0], u - e), min(us[-1], u + e), max(vs[0], v - e), min(vs[-1], v + e)
        n = KB.unit(KB.cross(sub(at(u1, v), at(u0, v)), sub(at(u, v1), at(u, v0))))
        return n if KB.dot(n, sub(at(u, v), inside)) > 0 else tuple(-c for c in n)
    rows = [[add(at(u, v), normal(u, v), height(u, v)) for u in us] for v in vs]
    uvs = [[uv(u, v) for u in us] for v in vs]
    out = [F.loft(rows, uvs, W, crease=crease)]
    if back is not None:
        bu, bv = us[::back] + ([] if (len(us) - 1) % back == 0 else [us[-1]]), vs[::back] + ([] if (len(vs) - 1) % back == 0 else [vs[-1]])
        out.append(F.loft([[at(u, v) for u in bu] for v in bv], [[uv(u, v) for u in bu] for v in bv], W, flip=True, crease=80))
    for k, g in enumerate(out):                                 # outside out
        t = g.T[len(g.T) // 2]
        n = KB.cross(sub(g.P[t[1]], g.P[t[0]]), sub(g.P[t[2]], g.P[t[0]]))
        if (KB.dot(n, sub(g.P[t[0]], inside)) > 0) == (k == 1):
            g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in x) for x in g.N]
    return KB.join(*out)


def _rim(x, w, h, base=.16):
    """a raised edge: x 0 at the edge, w wide, h high"""
    x = abs(x) / w
    return h * math.sin(math.pi * min(1.0, .18 + .82 * x)) ** .7 if x < 1 else base if x > 1.25 else base * (x - 1) / .25


def shoulders(b, B, J):
    """on each side the great pointed plate over the shoulder and a long one down the upper arm"""
    sh = plate_art()
    parts = []
    for sg, s in ((1, 'L'), (-1, 'R')):
        us = [0, .010, .030, .045, .09, .14, .19, .24, .29, .34, .39, .43, .465, .487, .5]
        us = us + [1 - u for u in us[-2::-1]]
        vs = [0, .03, .075, .11, .24, .38, .52, .66, .78, .855, .90, .955, .99, 1.0]

        def height(u, v):
            e = min(u, 1 - u)
            q = max(_rim(1 - v, .125, .75), _rim(v, .095, .5), _rim(e, .040, .7 * (.35 + .65 * v)))
            q = max(q, (.16 + .55 * v) * math.exp(-((u - .5) / .017) ** 2))
            return .06 if v >= 1 or v <= 0 or e <= 0 else q
        arm, chest = B['uparm' + s], B['chest']

        def W(p, sg=sg, arm=arm, chest=chest):
            f = round(F.step(6.5, 16.0, sg * (p[1] - .4) + .20 * max(0, 97 - p[2])) * 6) / 6.0
            return {k: v for k, v in ((chest, 1 - f), (arm, f)) if v > 0}
        parts.append(_formed(lambda u, v, sg=sg: _shell(sg, u, v), us, vs, height, lambda u, v: sh.uv(48.0 * (u if u <= .5 else 1 - u), 17.0 * (1 - v)), W, (-8.0, .4 + sg * 8.0, 84.0), 3))
        # the long plate down the arm
        A, E = add(J['shoulder' + s], (0, 0, 1), 1.6), J['elbow' + s]
        d = KB.unit(sub(E, A))
        o = (0, sg, .32)
        o = KB.unit(add(o, d, -KB.dot(o, d)))
        f_ = KB.unit(KB.cross(o, d))

        def at(u, v, A=A, d=d, o=o, f_=f_):
            ph = math.radians(-112 + 224 * u)
            m = 1 - abs(2 * u - 1)
            run = (9.0 + 13.5 * m ** 1.45) * v - 1.0
            r = 6.3 + .9 * v + 4.6 * m ** 2.0 * v ** 2.2
            return add(add(add(A, d, run), o, r * math.cos(ph)), f_, r * 1.05 * math.sin(ph))
        us = [0, .02, .055, .08, .16, .25, .34, .42, .475, .5]
        us = us + [1 - u for u in us[-2::-1]]
        vs = [0, .12, .30, .48, .64, .77, .84, .92, .985, 1.0]

        def height(u, v):
            e = min(u, 1 - u)
            q = max(_rim(1 - v, .17, .6), _rim(e, .07, .5))
            q = max(q, (.16 + .5 * v) * math.exp(-((u - .5) / .03) ** 2))
            return .05 if v >= 1 or e <= 0 else q
        parts.append(_formed(at, us, vs, height, lambda u, v: sh.uv(25.5 + 22.0 * (u if u <= .5 else 1 - u), 17.0 * (1 - v)), {arm: 1.0}, lerp(A, E, .5), 3))
    return KB.join(*parts), sh.image()


def plate_art():
    """left the great plate (half: front edge .. point, outer edge below), right the arm plate"""
    from PIL import ImageChops
    sh = F.Sheet(-.6, -.6, 37.4, 17.6, 20, (14, 13, 19))
    _iron(sh, 181, [(-.6, -.6), (24.9, -.6), (24.9, 17.6), (-.6, 17.6)], [(25.0, -.6), (37.4, -.6), (37.4, 17.6), (25.0, 17.6)])
    # a lighter crescent field above, as on the old plates
    scr = []
    scr += _scroll([(23.0, 3.0), (19.5, 3.6), (16.5, 5.6), (15.2, 8.6)], 1.75, 1.7, .72, -1)
    scr += _scroll([(23.2, 3.4), (21.8, 6.4), (20.4, 9.2), (20.9, 11.6)], 1.25, 1.6, .60, -1)
    scr += _scroll([(17.2, 5.0), (13.6, 3.4), (10.4, 3.6), (8.2, 5.4)], 1.55, 1.7, .68, -1)
    scr += _scroll([(12.0, 3.4), (12.4, 6.6), (11.0, 9.4), (8.8, 10.8)], 1.35, 1.6, .60, 1)
    scr += _scroll([(9.4, 4.2), (6.4, 3.0), (4.6, 3.6), (3.6, 5.2)], 1.05, 1.5, .55, -1)
    scr += _scroll([(8.6, 11.2), (6.6, 9.6), (4.8, 9.2), (3.4, 10.2)], .95, 1.5, .52, -1)
    scr += _scroll([(17.0, 9.6), (16.6, 11.8), (14.8, 13.2), (12.4, 13.3)], 1.05, 1.5, .52, 1)
    scr += _scroll([(20.6, 10.4), (19.4, 12.6), (18.4, 13.4)], .85, 1.4, .46, 1)
    leaf = [[(14.0, 6.2), (15.0, 7.6), (13.9, 9.8), (13.2, 7.8)], [(6.4, 6.6), (7.2, 7.8), (6.3, 9.0), (5.7, 7.8)], [(18.6, 6.6), (19.2, 7.9), (18.3, 9.3), (17.8, 7.9)]]
    x0 = 25.5
    for k, (y, r) in enumerate(((4.6, 1.15), (8.0, 1.15), (11.6, 1.05))):
        scr += _scroll([(x0 + 10.0, y - 1.9), (x0 + 8.4, y - 1.7), (x0 + 6.8, y - 1.0), (x0 + 6.2, y + .4)], r, 1.6, .56, -1)
        scr += _scroll([(x0 + 7.4, y - 1.5), (x0 + 5.2, y - 1.9), (x0 + 3.4, y - 1.3)], r * .7, 1.5, .46, 1)
    m = ImageChops.lighter(sh.strokes(scr), sh.mask(*leaf))
    sh.metal(m, GOLD, .20, 1.0, 166, 10, True, 183)
    # edges: the great plate's, then the arm plate's
    gold = [[(-.6, -.6), (24.9, -.6), (24.9, 2.15), (-.6, 2.15)], [(-.6, 15.4), (24.9, 15.4), (24.9, 17.6), (-.6, 17.6)], [(-.6, -.6), (1.95, -.6), (1.95, 17.6), (-.6, 17.6)],
            [(23.25, -.6), (24.9, -.6), (24.9, 17.6), (23.5, 17.6)],
            [(25.0, -.6), (37.4, -.6), (37.4, 2.9), (25.0, 2.9)], [(25.0, -.6), (27.05, -.6), (27.05, 17.6), (25.0, 17.6)], [(35.9, -.6), (37.4, -.6), (37.4, 17.6), (36.1, 17.6)]]
    sh.metal(sh.mask(*gold), GOLD, .42, 1.0, 170, 14, True, 185)
    sh.etch(sh.strokes([([(-.6, .75), (23.4, .75)], .16), ([(-.6, 1.45), (23.4, 1.45)], .12), ([(25.0, 1.0), (36, 1.0)], .16), ([(25.0, 2.0), (36, 2.0)], .12), ([(.8, 2), (.8, 15.5)], .14)]), .55)
    dia = lambda x, y, u, v: [(x - u, y), (x, y + v), (x + u, y), (x, y - v)]
    sh.metal(sh.mask(*[dia(2.6 + 1.9 * i, 16.4, .55, .5) for i in range(11)]), IRON, .14, 1.0, 120, 8, True, 187)
    return sh


# --------------------------------------------------------------------------- the thigh plates
def cuisses(b, B, thigh):
    """three overlapping plates around each thigh"""
    from PIL import ImageChops
    sh = F.Sheet(-.5, -.5, 15.5, 27.5, 18, (14, 13, 19))
    parts = []
    for sg, s in ((1, 'L'), (-1, 'R')):
        ax = (-4.4, .4 + sg * 6.8)
        leg = KB.pick(thigh, lambda c, t: sg * (c[1] - .4) > .6 and 38 < c[2] < 68)
        hull = H.Skull([leg], ax, 41.0, 66.0, .9, 8)
        for k, (z1, z0, dip, wide) in enumerate(((63.4, 55.6, 2.6, 104), (57.8, 50.0, 2.3, 112), (52.2, 45.6, 1.6, 104))):
            def at(u, v, ax=ax, hull=hull, z1=z1, z0=z0, dip=dip, wide=wide, sg=sg, k=k):
                a = -wide + 2 * wide * u
                m = max(0.0, 1 - abs(a) / 52.0)
                z = z1 + (z0 - z1) * v - dip * m ** 1.3 * v + (1.7 * (abs(a) / wide) ** 3) * v + (0 if k else -2.4 * (1 - v) * max(0.0, 1 - abs(a + 62) / 60.0))
                an = (a + 26) * sg
                an = (an + 180) % 360 - 180
                r = hull.at(an, max(41.5, min(65.5, z))) + .42 + .75 * v ** 1.3 + .35 * m * v
                return (ax[0] + r * math.cos(math.radians(an)), ax[1] + r * math.sin(math.radians(an)), z)
            us = [0, .02, .05, .075, .15, .24, .32, .39, .45, .485, .5]
            us = us + [1 - u for u in us[-2::-1]]
            vs = [0, .2, .42, .62, .73, .80, .90, .98, 1.0]

            def height(u, v):
                e = min(u, 1 - u)
                q = max(_rim(1 - v, .24, .50, .1), _rim(e, .06, .4, .1), (.1 + .35 * v) * math.exp(-((u - .5) / .022) ** 2))
                return .03 if v >= 1 or e <= 0 else q
            parts.append(_formed(at, us, vs, height, lambda u, v, k=k: sh.uv(30.0 * (u if u <= .5 else 1 - u), 9.0 * k + 8.5 * (1 - v)), {B['thigh' + s]: 1.0}, (ax[0], ax[1], (z0 + z1) / 2)))
    for k in range(3):
        y = 9.0 * k
        _iron(sh, 191 + k, [(-.5, y - .4), (15.5, y - .4), (15.5, y + 8.55), (-.5, y + 8.55)])
        scr = _scroll([(13.8, y + 2.8), (11.6, y + 3.2), (10.0, y + 4.4), (9.8, y + 5.6)], .95, 1.6, .48, -1) + _scroll([(10.8, y + 3.6), (8.0, y + 2.9), (6.2, y + 3.4)], .85, 1.5, .44, 1)
        scr += _scroll([(7.0, y + 3.0), (4.8, y + 3.0), (3.4, y + 4.0)], .65, 1.4, .38, -1) + _scroll([(13.6, y + 3.4), (12.9, y + 5.4), (12.5, y + 6.4)], .55, 1.4, .36, -1)
        sh.metal(sh.strokes(scr), GOLD, .16, 1.0, 164, 10, True, 194 + k)
        sh.metal(sh.mask([(-.5, y - .4), (15.5, y - .4), (15.5, y + 2.05), (-.5, y + 2.05)], [(-.5, y - .4), (1.8, y - .4), (1.8, y + 8.55), (-.5, y + 8.55)], [(14.3, y - .4), (15.5, y - .4), (15.5, y + 8.55), (14.45, y + 8.55)]),
                 GOLD, .36, 1.0, 168, 14, True, 197 + k)
        sh.etch(sh.strokes([([(0, y + .85), (14.4, y + .85)], .13)]), .5)
    return KB.join(*parts), sh.image()


# --------------------------------------------------------------------------- the ring glaive
# right half of the ring plane, its middle at 0: cutting edge and back of a crescent from its upper point to the barb,
# and the haft: two points on the ring, two on the crescent's back
MAIN = ([(42.6, 27.6), (42.0, 20.5), (40.0, 13.0), (37.2, 7.0), (33.8, 1.2)], [(42.6, 27.6), (37.0, 21.2), (32.8, 17.6), (31.0, 12.4), (31.8, 7.4), (33.8, 1.2)], [(24.4, 15.6), (26.4, 3.2), (31.8, 7.2), (31.8, 15.8)], 1.0)
SIDE = ([(38.6, -5.6), (35.0, -12.6), (30.8, -17.8), (26.4, -21.8), (22.4, -25.0)], [(38.6, -5.6), (32.4, -10.4), (28.4, -13.4), (26.2, -16.6), (24.6, -20.4), (22.4, -25.0)], [(26.6, -6.4), (21.6, -16.8), (25.6, -19.0), (29.8, -12.6)], .86)


def _turned(shape, deg, mirror):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    f = lambda p: ((c * p[0] - s_ * p[1]) * (-1 if mirror else 1), s_ * p[0] + c * p[1])
    return tuple([f(p) for p in q] for q in shape[:3]) + (shape[3],)


def glaive(b, B, J, n=48):
    """the ring glaive in the right hand: a wavy steel ring with gold edges, six crescent blades, a wrapped grip"""
    sh = glaive_art()
    U = KB.unit((0, .425, 1.0))
    N = KB.unit(KB.cross((1, 0, 0), U))
    C = add(J['gripR'], U, -24.0)
    W = {B['handR']: 1.0}
    P = lambda a, r, h=0.0: tuple(C[k] + (r * math.cos(math.radians(a)) if k == 0 else 0) + U[k] * r * math.sin(math.radians(a)) + N[k] * h for k in range(3))
    parts = []

    def grip(a):
        return F.step(13, 21, abs((a - 90 + 180) % 360 - 180))
    prof = [(0, 0), (.05, .78), (.15, 1.0), (.25, .62), (.5, .86), (.75, .62), (.85, 1.0), (.95, .78), (1, 0)]
    angs = [90 + 360.0 * i / n for i in range(n + 1)]
    for face in (1, -1):
        rows, uvs = [], []
        for i, a in enumerate(angs):
            g = grip(a)
            w = math.cos(math.radians(8 * (a - 90)))
            ri, ro = lerp((23.0,), (20.6 + .75 * w,), g)[0], lerp((25.0,), (27.3 - .75 * w,), g)[0]
            th = .9 + .75 * g
            rows.append([P(a, ri + (ro - ri) * q, face * th * h) for q, h in prof])
            uvs.append((a, [q for q, h in prof]))
        for i in range(n):                                      # an eighth of the ring is one picture, there and back
            f0, f1 = ((8 * (a - 90) / 360.0) % 2 for a in (angs[i], angs[i + 1] - 1e-6))
            t = lambda f: f if f <= 1 else 2 - f
            parts.append(F.loft(rows[i:i + 2], [[sh.uv(19.0 * t(f), 7.4 * q) for q in uvs[i][1]] for f in (f0, f1)], W, flip=face < 0, crease=60))
    ring = KB.join(*parts)
    ring = _smooth(ring)
    parts = [ring]
    # blades
    at = lambda x, y, h: tuple(C[c] + (x if c == 0 else 0) + U[c] * y + N[c] * h for c in range(3))
    for mirror in (False, True):
        for shape, deg in ((MAIN, 0), (SIDE, 0), (SIDE, -44)):
            edge, back, haft, size = _turned(shape, deg, mirror)
            nb = 11
            oc, ic = F.curve(edge, nb), F.curve(back, nb)
            qs = [(0, 0), (.30, .55), (.40, .50), (.78, .95), (1, .55)]
            for face in (1, -1):
                rows, uvs = [], []
                for i in range(nb + 1):
                    t = i / float(nb)
                    th = 1.25 * size * math.sin(math.pi * min(1, max(0, t))) ** .55
                    rows.append([at(*(lerp(oc[i], ic[i], q) + (face * (th * h + .02),))) for q, h in qs])
                    uvs.append([sh.uv(20.4 + 25.4 * t, .3 + 7.4 * q) for q, h in qs])
                g = F.loft(rows, uvs, W, crease=30)
                if sum(KB.dot(x, N) for x in g.N) * face < 0:
                    g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in x) for x in g.N]
                parts.append(g)
                # the haft, thick in the middle, and its stone
                rows, uvs = [], []
                for f in (0, .30, .62, 1.0):
                    a, z = lerp(haft[0], haft[3], f), lerp(haft[1], haft[2], f)
                    pinch_ = .16 * math.sin(math.pi * f)
                    a, z = lerp(a, z, pinch_), lerp(z, a, pinch_)
                    rows.append([at(*(lerp(a, z, q) + (face * size * h,))) for q, h in ((0, .15), (.10, 1.25), (.24, 1.05), (.5, 1.5), (.76, 1.05), (.90, 1.25), (1, .15))])
                    uvs.append([sh.uv(7.0 + 7.2 * f, 9.4 + 5.4 * q) for q in (0, .10, .24, .5, .76, .90, 1)])
                g = F.loft(rows, uvs, W, crease=36)
                if sum(KB.dot(x, N) for x in g.N) * face < 0:
                    g.T, g.N = [t[::-1] for t in g.T], [tuple(-c for c in x) for x in g.N]
                parts.append(g)
                m = tuple((haft[0][k] + haft[1][k]) * .29 + (haft[2][k] + haft[3][k]) * .21 for k in (0, 1))
                ax = KB.unit(sub(at(*(haft[0] + (0,))), at(*(haft[1] + (0,)))))
                parts.append(F.dome(at(*(m + (face * 1.2 * size,))), tuple(face * c for c in N), ax, 2.5 * size, 1.55 * size, 1.15, lambda x, y: sh.uv(17.4 + 1.55 * y, 12.0 + 2.5 * x), W, 12, 2))
    # the grip: wound leather between gold collars
    m = 14
    path = [P(90 - 15.5 + 31.0 * i / m, 24.0) for i in range(m + 1)]
    parts.append(F.sweep(path, lambda f: F.circle(9, 1.42 + .12 * (int(round(f * m)) % 2), 1.42 + .12 * (int(round(f * m)) % 2)), lambda f, k: sh.uv(30.5 + 14.6 * f, 9.6 + 5.0 * k), W, up=N, flip=True, crease=70))
    for a in (90 - 17, 90 + 17):
        pr = [(-1.5, 1.5), (-1.2, 2.3), (-.4, 2.55), (0, 2.1), (.4, 2.55), (1.2, 2.3), (1.5, 1.5)]
        path = [P(a + d * 2.4, 24.0) for d, r in pr]
        g = F.sweep(path, lambda f: F.circle(12, pr[int(round(f * 6))][1], pr[int(round(f * 6))][1] * .95), lambda f, k: sh.uv(1.0 + 4.0 * f, 9.6 + 5.0 * abs(2 * k - 1)), W, up=N, flip=True, crease=50)
        parts.append(g)
    return KB.join(*parts), sh.image()


def _smooth(g, tol=1e-3):
    """joins the shading where strips of one surface meet"""
    at = {}
    for i, p in enumerate(g.P):
        at.setdefault(tuple(int(round(c / tol)) for c in p), []).append(i)
    for ids in at.values():
        done = set()
        for i in ids:
            if i in done:
                continue
            near = [j for j in ids if KB.dot(g.N[i], g.N[j]) > .72]
            n = KB.unit(tuple(sum(g.N[j][k] for j in near) for k in range(3)))
            for j in near:
                done.add(j)
            for j in near:
                g.N[j] = n
    return g


def glaive_art():
    """below left an eighth of the ring (inner edge down), right a blade from its root to the point; above collars, stones,
    leather"""
    import texatlas as TA
    from PIL import Image, ImageChops, ImageFilter
    sh = F.Sheet(-.4, -.4, 46.4, 15.2, 18, (16, 15, 22))
    _iron(sh, 201, [(-.4, -.4), (19.6, -.4), (19.6, 7.8), (-.4, 7.8)])
    scr = _scroll([(1.4, 3.7), (3.2, 2.5), (5.2, 2.7), (6.2, 3.9)], .85, 1.6, .50, 1) + _scroll([(3.6, 2.6), (5.4, 4.9), (7.6, 5.2), (9.2, 4.4)], .80, 1.6, .48, -1)
    scr += _scroll([(18.0, 3.7), (16.0, 5.0), (13.8, 4.8), (12.8, 3.6)], .85, 1.6, .50, 1) + _scroll([(15.6, 4.9), (13.6, 2.6), (11.6, 2.4), (10.2, 3.2)], .75, 1.6, .46, -1)
    sh.metal(sh.strokes(scr), GOLD, .16, 1.0, 166, 10, True, 203)
    sh.metal(sh.mask([(-.4, -.4), (19.6, -.4), (19.6, 1.45), (-.4, 1.45)], [(-.4, 7.8), (19.6, 7.8)] + [(19.6 - i * .25, 5.95 - .62 * math.cos(2 * math.pi * (19.6 - i * .25) / 9.6)) for i in range(81)]), GOLD, .4, 1.0, 172, 14, True, 205)
    sh.etch(sh.strokes([([(-.4, y), (19.6, y)], .13) for y in (.7, 6.7)] + [([(x, 5.9), (x, 7.8)], .10) for x in [1.0 + 2.0 * i for i in range(10)]]), .5)
    # the crescent blade: from its long point (left) to the barb, the cutting edge below
    m = sh.mask([(20.0, .0), (46.4, .0), (46.4, 8.0), (20.0, 8.0)])
    W_, H_ = sh.size
    col = _down([128] * 3, sh.size)
    y_ = _down([(15.2 - (i / 99.0) * 15.6) for i in range(100)], sh.size)                  # height on the sheet
    x_ = _spread([(-.4 + i / 99.0 * 46.8) for i in range(100)], sh.size)
    lum = TA.calc(lambda a: 176.0 - 11.0 * a['max'](a['y'] - 2.6, 0) - 26.0 * a['min'](a['max'](a['y'] - 2.5, 0) * 4, 1) + 30.0 * a['max'](1.0 - a['y'] / 1.1, 0) + (a['n'] - 128.0) * .7 + (a['s'] - 128.0) * .45,
                  y=y_, n=F.noise(sh.size, 14, 206, 28).convert('F'), s=F.noise((W_, max(4, H_ // 14)), 2, 207, 40).resize(sh.size, Image.BICUBIC).convert('F'))
    sh.rgb.paste(TA.ramp(TA.to_l(lum), ICE), (0, 0), m)
    deep_ = TA.to_l(TA.calc(lambda a: 225.0 * a['min'](a['max']((a['y'] - 4.3) / 3.4, 0), 1), y=y_))
    sh.rgb.paste((58, 30, 98), (0, 0), ImageChops.multiply(deep_, m))
    mid_ = TA.to_l(TA.calc(lambda a: 150.0 * a['max'](1 - abs(a['y'] - 4.0) / 1.9, 0) * a['max'](1 - abs(a['x'] - 34.0) / 11.0, 0), y=y_, x=x_))
    sh.rgb.paste((40, 150, 146), (0, 0), ImageChops.multiply(mid_, m))
    sh.rgb.paste((250, 255, 255), (0, 0), sh.strokes([([(20, .45), (46.4, .45)], .55)]).filter(ImageFilter.GaussianBlur(2)).point([int(i * .9) for i in range(256)]))
    sh.etch(sh.strokes([([(20, 2.62), (46.4, 2.62)], .20)]), .75)
    sh.rgb.paste((236, 250, 252), (0, 0), sh.strokes([([(20, 2.92), (46.4, 2.92)], .12)]).point([int(i * .8) for i in range(256)]))
    sh.metal(sh.strokes([([(20.0, 7.5), (46.4, 7.5)], .9)]), IRON, .3, 1.0, 150, 12, True, 208)
    rn = []
    for i, x in enumerate((27.4, 30.2, 33.0, 35.8, 38.6)):      # runes along the blade
        y, k = 4.7, .72
        rn += [([(x - k, y - k * .8), (x, y + k * .9), (x + k, y - k * .8)], .20), ([(x, y + k * .9), (x + .2 * k, y - k)], .17)] if i % 2 else [([(x - k * .8, y), (x, y + k), (x + k * .8, y), (x, y - k), (x - k * .8, y)], .20)]
    g = sh.strokes(rn)
    sh.rgb.paste((20, 120, 120), (0, 0), g.filter(ImageFilter.GaussianBlur(4)).point([min(255, int(i * 1.2)) for i in range(256)]))
    sh.rgb.paste((122, 240, 230), (0, 0), g)
    # collars, stones, leather
    m = sh.mask([(-.4, 9.0), (6.0, 9.0), (6.0, 15.2), (-.4, 15.2)])
    sh.put(m, F.relief(m, 10, GOLD, 1.0, 172, 14, 209))
    sh.etch(sh.strokes([([(x, 9), (x, 15.2)], .2) for x in (2.1, 3.9)]), .55)
    m = sh.mask([(6.6, 9.0), (14.8, 9.0), (14.8, 15.2), (6.6, 15.2)])
    sh.put(m, F.relief(m, 5, [(0, (8, 4, 16)), (90, (34, 22, 56)), (140, (74, 56, 104)), (190, (132, 114, 162)), (255, (214, 204, 232))], .8, 124, 14, 210))
    sh.metal(ImageChops.lighter(sh.mask([(6.6, 9.0), (14.8, 9.0), (14.8, 10.25), (6.6, 10.25)], [(6.6, 13.95), (14.8, 13.95), (14.8, 15.2), (6.6, 15.2)]),
                                sh.strokes(_scroll([(14.6, 12.1), (13.6, 12.9), (12.4, 12.8)], .5, 1.4, .3, 1) + _scroll([(14.6, 12.1), (13.6, 11.3), (12.4, 11.4)], .5, 1.4, .3, -1))), GOLD, .22, 1.0, 168, 10, True, 212)
    _stone(sh, 17.4, 12.0, 1.42, 2.3, TEAL)
    m = sh.mask([(30.0, 9.0), (46.4, 9.0), (46.4, 15.2), (30.0, 15.2)])
    sh.put(m, F.relief(m, 5, WRAP, .7, 112, 22, 211))
    ln = [([(30.0 + x, 9.0), (31.4 + x, 15.2)], .26) for x in [-2 + 1.043 * i for i in range(18)]]
    sh.etch(ImageChops.multiply(sh.strokes(ln), m), .85)
    return sh


# --------------------------------------------------------------------------- everything together
TEX = 'war3mapImported\\Highborne\\Warden%s.blp'
MOUTH = ((400, 0, 480, 38), (374, 130, 436, 184), (964, 0, 1024, 52), (987, 54, 1024, 127), (386, 330, 492, 425))       # inside of the Spellbreaker's mouth
_made = None


class Made(object):
    pass


def make(data):
    global _made
    import texatlas as TA
    w = Made()
    w.parts = _parts()
    b = KB.Base(data)
    got, op, J, B, M = _place(b, w.parts, H.warlike)
    _move(b, op, J)
    cp, _ = cape(b)
    gear = {'helmet': helmet(b, got['face']), 'shoulders': shoulders(b, B, J), 'cuisses': cuisses(b, B, got['thigh']), 'glaive': glaive(b, B, J), 'crescent': crescent(b),
            'plume': plume(b), 'wings': wings(b)}
    gear.update(cp)
    # -- textures: A body and face, B metal, C cloth, hair and feathers
    src = H.image('Unit/Tyrande Ascended/NightElf_Tyrande_Main_Diffuse.dds')
    hu = H.image('Unit/highborne spellbreaker/body.dds')
    armour = steel_and_gold(src)
    solid = lambda im: _solid(im)
    skin_ = solid(H.mouth(H._tinted(hu, NIGHT), hu, *[[(x, y), (X, y), (X, Y), (x, Y)] for x, y, X, Y in MOUTH]))
    leather = solid(H._tinted(src, HIDE))
    A = TA.Atlas(1024, 1024)
    for n, im, k in (('plate', armour, 1.0), ('strap', armour, 1.0), ('waist', armour, .7), ('thigh', armour, .62), ('seat', leather, .7), ('sleeve', solid(H._tinted(src, WINE)), .7),
                     ('face', skin_, 1.6), ('eyes', solid(H._tinted(hu, GLOW)), 1.6)):
        A.add(w.parts[n], im, k)
    B_ = TA.Atlas(1024, 1024)
    for n, k in (('helmet', 1.0), ('shoulders', .92), ('cuisses', .80), ('glaive', .92), ('crescent', .92)):
        B_.add(gear[n][0], gear[n][1], k)
    C = TA.Atlas(1024, 1024)
    for n, k in (('cloth', 1.0), ('lining', .8), ('cord', .8), ('talons', 1.2), ('plume', .85), ('wings', 1.25)):
        C.add(gear[n][0], gear[n][1], k)
    w.sheets = {}
    for n, a in (('A', A), ('B', B_), ('C', C)):
        sheet, mask = a.build()
        w.sheets[n] = (TA.bleed(sheet, mask), mask)
    w.density = (A.density, B_.density, C.density)
    w.gear = {n: g for n, (g, im) in gear.items()}
    # the packed parts once more on the skeleton (the atlas has cut them along its pieces)
    b = KB.Base(data)
    got, op, J, B, M = _place(b, w.parts, H.warlike)
    _move(b, op, J)
    w.placed, w.bones, w.M_head, w.joints, w.base = got, B, HEAD, J, b
    _made = w
    return w


def _solid(im):
    im = im.convert('RGBA')
    im.putalpha(255)
    return im


METAL, CLOTH, SOFT = ('helmet', 'shoulders', 'cuisses', 'glaive', 'crescent'), ('cloth', 'lining'), ('cord', 'talons', 'plume', 'wings')


def _add_all(b, body, eyes, metal, cloth_, soft, geoa, fit=False):
    ta, tb, tc_ = (b.texture(TEX % k) for k in 'ABC')
    team = b.texture('', 1)
    b.add(body, b.material((0, 0x10, team), (2, 0x10, ta)), geoa)
    b.add(eyes, b.material((0, 0x11, ta)), geoa)
    b.add(metal, b.material((0, 0x10, tb)), geoa)
    cloth_.fit = soft.fit = fit                                 # the cape parts in the middle when she strikes
    b.add(cloth_, b.material((0, 0, tc_)), geoa)
    b.add(soft, b.material((0, 0x10, tc_)), geoa)


def warden(data):
    """(new Warden, {texture path: (image, mask)}, notes)"""
    w = make(data)
    b, got = w.base, w.placed
    b.keep = [4]                                                # the glow under a hero
    _add_all(b, KB.join(*[got[n] for n in BODY + ('face',)]), got['eyes'], *([KB.join(*[w.gear[n] for n in k]) for k in (METAL, CLOTH, SOFT)] + [0, True]))
    info = []
    mdx = b.write(info=info)
    return mdx, {TEX % k: v for k, v in w.sheets.items()}, info


PORTRAIT = (1.08, (2.7, 0.0, 104.6))    # her size in the old portrait, and where her eyes are


def warden_portrait(data, w):
    """head, shoulders, wings and plume on the old portrait's skeleton: she blinks, looks around, and speaks with the old
    jaw's timing"""
    b = KB.Base(data)
    sp = H.source('huntress')
    k, eye = PORTRAIT
    e0 = KB.apply(w.M_head, (6.7, 0, 97.5))
    Q = KB.shift(e0, eye, k)                                    # the Warden's space to the portrait's
    chest, head = b.node('Bone_Chest'), b.node('Bone_Head')
    old = {n['name']: n['id'] for n in w.base.m.nodes.values()}
    to = {}
    for n, i in old.items():
        to[i] = chest
    to[w.bones['head']] = head
    for s in 'LR':
        arm = b.node('Bone_Arm1_' + s)
        for n in ('uparm', 'forearm', 'hand'):
            to[w.bones[n + s]] = arm
        b.pivot[arm] = KB.apply(Q, w.joints['shoulder' + s])
    to[old['Mesh18']] = b.node('Mesh18')
    for n in ('Mesh24', 'Mesh02', 'Object01'):
        to[old[n]] = b.node('Mesh24')
    b.pivot[head] = KB.apply(Q, KB.apply(UPRIGHT, (-1.5, 0, 88.5)))
    for n in ('Mesh18', 'Mesh24'):
        b.pivot[b.node(n)] = KB.apply(Q, w.base.pivot[old[n]])
    put = KB.mul(Q, w.M_head)
    hb = {None: {head: 1.0}, 'bone_chest': {chest: 1.0}, 'neck_bind_jnt': {chest: .35, head: .65}}
    hb.update(H.face(b, 'huntress', head, put, H.talker(b, 'Object02')))
    fc, ey = (KB.place(sp, w.parts[n], {None: put}, hb) for n in ('face', 'eyes'))

    def near(gs, low):
        g = KB.pick(KB.moved(KB.join(*gs), Q), lambda c, t: c[2] > eye[2] - low)
        out = []
        for q in g.W:
            r = {}
            for i, v in q.items():
                j = to.get(i, chest)
                r[j] = r.get(j, 0) + v
            out.append(r)
        g.W = out
        return g
    b.keep = [3]                                                # the backdrop
    got = w.placed
    _add_all(b, KB.join(near([got[n] for n in BODY], 42), fc), ey, near([w.gear[n] for n in ('helmet', 'shoulders', 'crescent')], 60), near([w.gear[n] for n in CLOTH], 42),
             near([w.gear[n] for n in ('plume', 'wings')], 60), None)
    info = []
    return b.write(info=info), info
