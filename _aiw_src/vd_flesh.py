"""What the living things of the Void share: a Suit puts new parts on the skeleton of an old model (the shapes of vd_kit.py
work on it as on a building), the painters for bodies modelled with vd_clay.py, and the pictures only they use: light that
runs over a body, the shine around its outline, wings and torn cloth full of stars. Used by vd_wraiths.py, vd_dragons.py,
vd_beasts.py and vd_eredar.py."""
import math
import random
import struct

import forge as F
import hb_energy as HE
import kitbash as KB
import mdxdown as M
import vd_art as A
import vd_clay as C
import vd_kit as K
import vd_mail as V

AURA = A.DIR + 'VoidAura.blp'           # threads of light, repeat both ways; added
RIM = A.DIR + 'VoidRim.blp'             # light around the outline (by the angle to the eye); added
WING = A.DIR + 'VoidWing.blp'           # left half: a wing's skin between two fingers, right half: torn cloth; root / collar at the top
WINGLIT = A.DIR + 'VoidWingLight.blp'   # what of it shines

UP = (0.0, 0.0, 1.0)


# --------------------------------------------------------------------------- the pictures
def aura(size=256):
    """threads that wind upwards through thin smoke"""
    Image, ImageChops, ImageDraw, ImageFilter = A._pil()
    rnd = random.Random(41)
    L = A.Lum(size, size, 0)
    for k in range(9):
        x, a = size * (k + rnd.uniform(.1, .9)) / 9.0, rnd.uniform(0, 6.28)
        n, amp, turns = 40, rnd.uniform(5, 15), rnd.choice((1, 1, 2))
        b, amp2 = rnd.uniform(0, 6.28), rnd.uniform(2, 6)
        pts = [(x + amp * math.sin(a + 2 * math.pi * turns * i / n) + amp2 * math.sin(b + 2 * math.pi * 3 * i / n), size * i / float(n)) for i in range(n + 1)]
        w, c = rnd.uniform(1.0, 2.3), rnd.uniform(1.5, 4.0)
        L.line(pts, rnd.randint(150, 255), lambda f, w=w, c=c, b=b: w * (.55 + .45 * math.sin(b + 2 * math.pi * c // 1 * f)))
        if k % 2:
            i = rnd.randint(6, 30)
            q = [pts[i]]
            d = rnd.choice((-1, 1))
            for j in range(9):
                q.append((q[-1][0] + d * rnd.uniform(1.5, 4.5), q[-1][1] + rnd.uniform(3, 6)))
            L.line(q, 170, lambda f, w=w: w * .8 * (1 - f))
    t = L.image()
    wide = ImageChops.offset(t, 0, 0)
    pad = Image.new('L', (3 * size, 3 * size))
    for i in range(3):
        for j in range(3):
            pad.paste(wide, (i * size, j * size))
    soft = pad.filter(ImageFilter.GaussianBlur(7)).crop((size, size, 2 * size, 2 * size))
    near = pad.filter(ImageFilter.GaussianBlur(2.2)).crop((size, size, 2 * size, 2 * size))
    smoke = A.tnoise(size, size, 5, 3, 7, 0, 120)
    lum = ImageChops.add(ImageChops.add(t.point([int(i * .85) for i in range(256)]), near.point([int(i * .55) for i in range(256)])),
                         ImageChops.multiply(ImageChops.add(soft.point([min(255, int(i * 1.5)) for i in range(256)]), Image.new('L', (size, size), 26)), smoke.point([min(255, 90 + i) for i in range(256)])))
    import texatlas as TA
    return TA.ramp(lum, [(0, (0, 0, 0)), (28, (10, 4, 34)), (70, (42, 18, 120)), (120, (86, 52, 214)), (170, (130, 116, 255)), (215, (190, 206, 255)), (255, (248, 252, 255))]).convert('RGBA')


def wing(size=512):
    """(picture with holes, its light)"""
    Image, ImageChops, ImageDraw, ImageFilter = A._pil()
    import texatlas as TA
    h, w, ss = size, size // 2, 2
    rnd = random.Random(77)
    out, lit = Image.new('RGBA', (size, size)), Image.new('RGB', (size, size))
    # --- the skin between two fingers
    L = A.Lum(w, h, 44, wrap=(False, False))
    G = A.Lum(w, h, 0, wrap=(False, False))
    for side in (0, 1):                                     # veins that leave the fingers and run down to the edge
        for i in range(11):
            y = h * (.02 + .088 * i)
            x = 0 if side == 0 else w
            d = 1 if side == 0 else -1
            pts, a = [(x, y)], rnd.uniform(28, 50)
            for j in range(16):
                a = min(86, a + rnd.uniform(-3, 7))
                s = h * .034
                pts.append((pts[-1][0] + d * s * math.cos(math.radians(a)), pts[-1][1] + s * math.sin(math.radians(a))))
            pts = [p for p in pts if (p[0] - w / 2.0) * d < w * .16]
            if len(pts) < 3:
                continue
            L.line(pts, 88, lambda f: 4.4 * (1 - f) + 1.0)
            L.line([(px + 1.4, py + 1.8) for px, py in pts], 30, lambda f: 2.0 * (1 - f) + .5)
            G.line(pts, 84, lambda f: 1.5 * (1 - .6 * f))
            for j in range(3, len(pts) - 2, 3):
                q, e = [pts[j]], rnd.choice((-1, 1))
                for _ in range(rnd.randint(3, 6)):
                    q.append((q[-1][0] + e * rnd.uniform(3, 9), q[-1][1] + rnd.uniform(5, 13)))
                L.line(q, 68, lambda f: 1.9 * (1 - f) + .3)
                G.line(q, 40, lambda f: .9 * (1 - f) + .2)
    lum, g = L.image(), G.image()
    n1, n2 = A.tnoise(w, h, 3, 5, 5, 0, 255), A.tnoise(w, h, 7, 12, 6, 0, 255)
    fade = Image.new('L', (1, h))
    fade.putdata([int(255 * (.72 + .42 * (i / float(h)))) if i / float(h) < .66 else 255 for i in range(h)])
    fade = fade.resize((w, h))
    mist = ImageChops.multiply(n1, n2.point([min(255, 110 + i // 2) for i in range(256)]))
    lum = ImageChops.add(lum, mist.point([int(max(0, i - 60) * .72) for i in range(256)]))     # clouds of a far nebula
    lum = ImageChops.multiply(lum, fade)
    pic = A.two(lum, A.ramp255(A.DUSK), A.ramp255(A.VOID), n1.point([max(0, min(255, (i - 90) * 3)) for i in range(256)]))
    stars = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(stars)
    for _ in range(150):
        x, y, r = rnd.uniform(4, w - 4), rnd.uniform(4, h - 4), rnd.choice((.4, .5, .6, .9, 1.4))
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(130, 255))
        if r > 1:
            d.line((x - 4, y, x + 4, y), fill=150)
            d.line((x, y - 4, x, y + 4), fill=150)
    pic = ImageChops.add(pic, Image.merge('RGB', (stars,) * 3))
    glow = ImageChops.add(g, g.filter(ImageFilter.GaussianBlur(4)).point([min(255, int(i * 1.4)) for i in range(256)]))
    glow = ImageChops.add(glow, stars)
    glow = ImageChops.add(glow, mist.point([int(max(0, i - 104) * .60) for i in range(256)]))
    edge = []                                               # the torn edge: deep arcs, splinters, holes
    for i in range(49):
        f = i / 48.0
        sag = .070 * math.sin(math.pi * f) ** .8
        edge.append((w * f, h * (.985 - sag - (.018 * rnd.random() if i % 2 else 0) - (.03 * rnd.random() if i % 7 == 3 else 0))))
    al = Image.new('L', (w * ss, h * ss), 0)
    d = ImageDraw.Draw(al)
    d.polygon([(0, 0), (w * ss, 0)] + [(x * ss, y * ss) for x, y in reversed(edge)], fill=255)
    for _ in range(9):
        x, y = rnd.uniform(.18, .82) * w, rnd.uniform(.60, .90) * h
        a, l, t = rnd.uniform(60, 120), rnd.uniform(9, 26), rnd.uniform(2.0, 5.0)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = [(x + c * l * u - s * t * v, y + s * l * u + c * t * v) for u, v in ((-1, 0), (-.4, 1), (.2, .7), (1, 0), (.3, -.8), (-.5, -1))]
        d.polygon([(px * ss, py * ss) for px, py in q], fill=0)
    al = al.resize((w, h), Image.LANCZOS)
    rim = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5)))
    pic = ImageChops.add(pic, Image.merge('RGB', (rim.point([int(i * .35) for i in range(256)]), rim.point([int(i * .30) for i in range(256)]), rim.point([int(i * .8) for i in range(256)]))))
    glow = ImageChops.add(glow, rim.point([int(i * .75) for i in range(256)]))
    pic = pic.convert('RGBA')
    pic.putalpha(al)
    out.paste(pic, (0, 0))
    lit.paste(ImageChops.multiply(TA.ramp(glow, [(0, (0, 0, 0)), (90, (40, 24, 130)), (170, (110, 100, 250)), (255, (226, 236, 255))]), Image.merge('RGB', (al,) * 3)), (0, 0))
    # --- torn cloth: folds, a bronze hem with signs, a fringe in rags
    L = A.Lum(w, h, 62, wrap=(False, False))
    for i in range(17):
        x, a, b = w * (i + rnd.uniform(.2, .8)) / 17.0, rnd.uniform(3, 9), rnd.uniform(0, 6.28)
        pts = [(x + a * math.sin(b + 3.4 * j / 20.0) + (x - w / 2.0) * .10 * j / 20.0, h * j / 20.0) for j in range(21)]
        L.line(pts, 112, lambda f: 3.0 + 3.2 * f)
        L.line([(p[0] + 5.5, p[1]) for p in pts], 26, lambda f: 2.6 + 3.0 * f)
    lum = L.image().filter(ImageFilter.GaussianBlur(2.4))
    weave = A.tnoise(w, h, 64, 128, 9, 0, 60)
    lum = ImageChops.add(lum, weave.point([int(i * .5) for i in range(256)]))
    lum = ImageChops.multiply(lum, n2.point([min(255, 165 + i // 3) for i in range(256)]))
    pic = A.two(lum, A.ramp255(A.VIOLET), [(0, (4, 4, 16)), (60, (22, 22, 60)), (120, (54, 50, 124)), (180, (104, 96, 190)), (255, (196, 190, 246))], n1.point([max(0, min(255, 200 - i)) for i in range(256)]))
    hem0, hem1 = .60, .685
    sh = A.Pane.__new__(A.Pane)
    band = Image.new('L', (w, h), 0)
    ImageDraw.Draw(band).rectangle((0, int(h * hem0), w, int(h * hem1)), fill=255)
    fit, gl = A.fittings()
    x, y, rw, rh = A.REG['signs']
    strip = fit.crop((x, y, x + 340, y + rh)).convert('RGB').point([int(i * .8) for i in range(256)] * 3).resize((w, int(h * hem1) - int(h * hem0)), Image.LANCZOS)
    pic.paste(strip, (0, int(h * hem0)))
    li = Image.new('RGB', (w, h))
    k = gl.size[0] / float(A.SIZE)
    li.paste(gl.crop((int(x * k), int(y * k), int((x + 340) * k), int((y + rh) * k))).convert('RGB').resize(strip.size, Image.LANCZOS).point([int(i * .45) for i in range(256)] * 3), (0, int(h * hem0)))
    al = Image.new('L', (w * ss, h * ss), 0)
    d = ImageDraw.Draw(al)
    d.rectangle((0, 0, w * ss, h * ss * .70), fill=255)
    x = 0.0
    while x < w:                                            # rags of uneven length
        t = rnd.uniform(9, 24)
        l = rnd.uniform(.80, .995)
        m = x + t * rnd.uniform(.3, .7)
        q = [(x - 1, .69 * h), (x + t + 1, .69 * h), (x + t * .96, (.69 + (l - .69) * .55) * h), (m + t * .16, (.69 + (l - .69) * .86) * h), (m, l * h), (m - t * .2, (.69 + (l - .69) * .8) * h), (x + t * .05, (.69 + (l - .69) * .5) * h)]
        d.polygon([(px * ss, py * ss) for px, py in q], fill=255)
        x += t
    al = al.resize((w, h), Image.LANCZOS)
    rim = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(3)))
    low = Image.new('L', (1, h))
    low.putdata([0 if i < h * .70 else min(255, int((i - h * .70) * 3)) for i in range(h)])
    rim = ImageChops.multiply(rim, low.resize((w, h)))
    pic = ImageChops.add(pic, Image.merge('RGB', (rim.point([int(i * .4) for i in range(256)]), rim.point([int(i * .3) for i in range(256)]), rim.point([int(i * .7) for i in range(256)]))))
    li = ImageChops.add(li, Image.merge('RGB', (rim.point([int(i * .25) for i in range(256)]), rim.point([int(i * .2) for i in range(256)]), rim.point([int(i * .7) for i in range(256)]))))
    pic = pic.convert('RGBA')
    pic.putalpha(al)
    out.paste(pic, (w, 0))
    lit.paste(ImageChops.multiply(li, Image.merge('RGB', (al,) * 3)), (w, 0))
    return out, lit


def pictures():
    """{archive path: (RGBA image, mask of used pixels)}"""
    Image = A._pil()[0]
    full = lambda im: Image.new('L', im.size, 255)
    w, l = wing()
    m, n = V.picture()
    out = {V.MAIL: m, V.MAILLIT: n.convert('RGBA'), AURA: aura(), RIM: HE.rim_art(128, (104, 92, 255), .92, .40, False).convert('RGBA'), WING: w, WINGLIT: l.convert('RGBA').resize((256, 256), Image.LANCZOS)}
    return {k: (v, full(v)) for k, v in out.items()}


# --------------------------------------------------------------------------- a being in the making
class Suit(object):
    """new parts on an old model's skeleton. The shapes of vd_kit.py take it as their kit"""

    def __init__(self, data, name=''):
        self.b = KB.Base(data)
        self.name = name
        self.parts = {}
        self.facing = set()
        self.stand = {}
        self.turn = 0.0
        self.move = None                                    # a matrix for all that is put on from now on
        self.vis = None                                     # old geoset whose fading the next parts copy
        self.own = {}                                       # materials of this being: {name: function -> number}
        self.rank = {}
        self.pics = {}                                      # {path: (image, mask)} of its own
        self.life = K.Life(self.b, [])

    def node(self, name):
        return self.b.node(name)

    def bone(self, name):
        """a number that points can hang on: the old bone, or a new one that moves with an old helper"""
        i = self.b.node(name)
        if i < self.b.nb:
            return i
        if i not in self.stand:
            self.stand[i] = self.b.bone(name + '_v', i, self.b.pivot[i])
        return self.stand[i]

    def bones(self, names):
        """{short name: old name} -> {short name: number}"""
        return {k: self.bone(v) for k, v in names.items()}

    def pivot(self, name):
        return self.b.pivot[self.b.node(name)]

    def put(self, mat, g):
        if self.move:
            g = C.carried(g, self.move)
        self.parts.setdefault((mat, self.vis), []).append(g)

    glint = K.Kit.glint

    def fade(self, keys):
        """a fading of its own: [(frame, how much is seen)], for the attribute vis; other sequences show it whole"""
        a = self.b.ch.get(b'GEOA', b'')
        self.fades = getattr(self, 'fades', 900) + 1
        tr = b'KGAO' + struct.pack('<IIi', len(keys), 1, -1) + b''.join(struct.pack('<if', f, v) for f, v in keys)
        self.b.ch[b'GEOA'] = a + struct.pack('<IfI3fi', 28 + len(tr), 1.0, 0, 1.0, 1.0, 1.0, self.fades) + tr
        return self.fades

    def span(self, name):
        """(start, end) of a sequence"""
        return next((s, e) for n, s, e in self.b.m.seqs if n.lower() == name.lower())

    def burst(self, name, t0, t1, t2, c, r, on=-1):
        """the light a being goes out in: from t0 to t1 (ms in the sequence `name`) it wells up to the radius r, at t2 it is over"""
        s, e = self.span(name)
        keys = {a: 0.0 for _, a, z in self.b.m.seqs}
        keys.update({s: 0.0, s + t0: 0.0, s + t1: 1.0, s + t2: 0.0, e: 0.0})
        small = (.04,) * 3
        grow = [(s, small), (s + t0, small), (s + t1, (1.0,) * 3), (s + t2, (.55, .55, .55))]
        b = self.limb('Burst' + name.title().replace(' ', ''), KB.track(b'KGSC', grow), on=on, at=c, face=True)
        old, self.vis = self.vis, self.fade(sorted(keys.items()))
        self.put('halo', K.pane(c, (0, 1, 0), K.UP, r, K.HALO, {b: 1.0}))
        self.put('halo', K.pane(c, (0, 1, 0), K.UP, r * .95, K.WHIRL, {b: 1.0}))
        self.vis = old

    def crest(self, half=140.0):
        """the light of the owner's colour on the ground under a hero, as the game's own heroes have it; it goes out with him"""
        keys = {}
        for n, s, e in self.b.m.seqs:
            n = n.lower()
            keys.update({s: 1.0, s + 300: 0.0, e: 0.0} if n.startswith('death') else {s: 0.0} if n.startswith(('decay', 'dissipate')) else {s: 1.0})
        old, self.vis = self.vis, self.fade(sorted(keys.items()))
        b = self.limb('Crest', on=-1, at=(0, 0, 0))
        for z in (7, 15, 23):
            P = [(half, -half, z), (half, half, z), (-half, half, z), (-half, -half, z)]
            self.put('teamglow', F.part(P, [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], {b: 1.0}, 20))
        self.vis = old

    def portrait(self, name, p, high, yaw=24.0, pitch=4.0, deg=34.0, hold=.8):
        """the eye of the portrait: looks at the place p of the rest pose on the old node `name` and goes with it (`hold` of its
        way) through every quiet sequence; high: how many units it sees from its lower to its upper edge"""
        m, b = self.b.m, self.b
        i, far = b.node(name), high / 2.0 / math.tan(math.radians(deg) / 2)
        a, c = math.radians(yaw), math.radians(pitch)
        way = (math.cos(a) * math.cos(c) * far, math.sin(a) * math.cos(c) * far, math.sin(c) * far)

        def world(j, t, s, e):
            n = m.nodes[j]
            l = KB.local(n, t, s, e)
            return KB.mul(world(n['parent'], t, s, e), l) if n['parent'] in m.nodes else l
        keys = []
        for n, s, e in sorted((q for q in m.seqs if q[0].lower().startswith(('stand', 'portrait'))), key=lambda q: q[1]):
            k = max(2, min(9, 1 + int(e - s) // 300))
            keys += [(int(s + (e - s) * j / k), KB.apply(world(i, s + (e - s) * j / float(k), s, e), p)) for j in range(k + 1)]
        first = [q for t, q in keys if any(x[0].lower().startswith('stand') and x[1] <= t <= x[2] for x in m.seqs)]
        mid = tuple(sum(q[x] for q in first) / len(first) for x in range(3))
        tr = b''
        for tag in (b'KCTR', b'KTTR'):
            tr += KB.track(tag, [(t, tuple(hold * (q[x] - mid[x]) for x in range(3))) for t, q in keys], 1, -1)
        cam = b'Camera01'.ljust(80, b'\0') + struct.pack('<3f', *K.add(mid, way)) + struct.pack('<3f', math.radians(deg), 4000.0, 4.0) + struct.pack('<3f', *mid) + tr
        b.ch[b'CAMS'] = struct.pack('<I', 4 + len(cam)) + cam
        if b'CAMS' not in b.order:
            at = min([b.order.index(t) for t in (b'EVTS', b'CLID') if t in b.order] + [len(b.order)])
            b.order = b.order[:at] + [b'CAMS'] + b.order[at:]

    def limb(self, name, *tracks, **kw):
        """a new bone; at: its pivot, on: the bone it hangs on (a number, or the name of an old one)"""
        if kw.get('face'):
            self.facing.add(name)
        on = kw.get('on', 0)
        return self.b.bone(name, self.b.node(on) if isinstance(on, str) else on, tuple(float(c) for c in kw.get('at', (0, 0, 0))), *tracks)

    def skin(self, key, skin, glow=None, extra=(), lit=True, rim=.5):
        """a clay body's own picture as the material `key`: bakes it, names its files after the being"""
        from PIL import Image
        import texatlas as TA
        pic, li, used = skin.bake()
        path = A.DIR + '%s_%s.blp' % (self.name, key)
        self.pics[path] = (pic, used)
        layers = [(0, 0x0 if lit else 0x1, path, None, None)]
        if glow:
            gp = A.DIR + '%s_%s_glow.blp' % (self.name, key)
            k = glow if isinstance(glow, tuple) else (li.size[0] // 2, li.size[1] // 2)
            s = li.resize(k, Image.LANCZOS).convert('RGBA')
            self.pics[gp] = (s, Image.new('L', s.size, 255))
            layers.append((3, 0x1, gp, None, None))
        layers += list(extra)
        self.own[key + '_in'] = lambda q=list(layers): self.layers(q)               # its hollows: without the light around the outline
        if rim:
            layers.append((3, 0x3, RIM, None, rim if isinstance(rim, float) else None))
        self.own[key] = lambda: self.layers(layers)

    def hollowed(self, key, clay, g, tags=('inside', 'mouth', 'socket')):
        """puts g as `key`, but the triangles that lie in its hollows as key_in"""
        out = ([], [])
        for t in g.T:
            q = clay.full(*[sum(g.P[i][m] for i in t) / 3.0 for m in range(3)])[3]
            out[sum(v for a, v in q.items() if a in tags) > .5].append(t)
        for mat, T in zip((key, key + '_in'), out):
            if T:
                r = g.copy()
                at = {i: n for n, i in enumerate(sorted({i for t in T for i in t}))}
                r.P, r.N, r.UV, r.W = [[l[i] for i in at] for l in (g.P, g.N, g.UV, g.W)]
                r.T = [tuple(at[i] for i in t) for t in T]
                self.put(mat, r)

    def layers(self, lst):
        """a material out of [(filter, flags, path, flow (du, dv, ms) or None, alpha or None)]"""
        b, out = self.b, []
        for f, fl, path, flow, al in lst:
            q = [f, fl, b.texture('', path) if isinstance(path, int) else b.texture(path, 0, 3)]
            if flow or al is not None:
                q.append(b.flow(*flow) if flow else -1)
            if al is not None:
                q.append(al)
            out.append(tuple(q))
        return b.material(*out)

    def material(self, name):
        if name in self.own:
            return self.own[name]()
        L = self.layers
        some = {
            'aura': lambda: L([(3, 0x1, AURA, (0, -1, 3600), .62), (3, 0x3, RIM, None, .8)]),
            'veil': lambda: L([(3, 0x1, AURA, (0, -1, 4600), .34), (3, 0x3, RIM, None, .55)]),
            'smoke': lambda: L([(3, 0x11, AURA, (0, -1, 2900), .42)]),
            'wing': lambda: L([(1, 0x10, WING, None, None), (3, 0x11, WINGLIT, None, None)]),
            'mail': lambda: L([(0, 0x0, V.MAIL, None, None), (3, 0x1, V.MAILLIT, None, None)]),
            'team': lambda: L([(0, 0x10, 1, None, None)]),
            'teamglow': lambda: L([(3, 0x11, 2, None, None)]),
        }
        if name in some:
            return some[name]()
        return K.Kit.material(self, name)

    ORDER = ('rock', 'stone', 'mail', 'fit', 'cloth', 'team', 'crystal', 'soul', 'deep', 'wing', 'veil', 'aura', 'smoke', 'mist', 'light', 'glint', 'halo', 'teamglow')

    def finish(self, slots=4, info=None):
        """the model: every part with its material, bones made with face=True turn towards the eye"""
        mats = {}
        rank = lambda m: (0, 0) if m in self.own and m not in self.rank else (1, self.ORDER.index(m)) if m in self.ORDER else (self.rank[m], 0)
        for (m, vis) in sorted(self.parts, key=lambda q: (rank(q[0]), q[0], -1 if q[1] is None else q[1])):
            if m not in mats:
                mats[m] = self.material(m)
            some, n = [], 0
            for g in self.parts[(m, vis)] + [None]:
                if some and (g is None or n + len(g.P) > 14000):
                    q = KB.join(*some)
                    q.tag = m
                    self.b.add(q, mats[m], vis)
                    some, n = [], 0
                if g is not None:
                    some.append(g)
                    n += len(g.P)
        d, out = self.b.write(slots, info), b'MDLX'
        for t, b in M._chunks(d):
            if t == b'BONE' and self.facing:
                b = bytearray(b)
                for o in M._node_offsets(t, bytes(b)):
                    if bytes(b[o + 4:o + 84]).split(b'\0')[0].decode('latin1') in self.facing:
                        struct.pack_into('<I', b, o + 92, struct.unpack_from('<I', b, o + 92)[0] | 0x8)
                b = bytes(b)
            out += M._chunk(t, b)
        return out


def sparks(data, cols):
    """the model whose particles all wear the three colours cols, (red, green, blue) of 0..255 at their start, in their middle
    and at their end (the file holds them in this order)"""
    out = []
    for t, b in M._chunks(data):
        if t == b'PRE2':
            b, p = bytearray(b), 0
            while p < len(b):
                n, own = struct.unpack_from('<II', b, p)
                for i, c in enumerate(cols):
                    struct.pack_into('<3f', b, p + 4 + own + 56 + 12 * i, *[x / 255.0 for x in c])
                p += n
        out.append(M._chunk(t, bytes(b)))
    return b'MDLX' + b''.join(out)


def traced(clay, pts, n=24, deep=0.0):
    """a line on the surface of the clay near pts"""
    out = []
    for p in F.curve(pts, n) if len(pts) > 2 else F.even(pts, n):
        q, m = clay.onto(p, 4)
        out.append(K.add(q, m, -deep))
    return out


# --------------------------------------------------------------------------- painters
def table(stops):
    return C.ramp(A.ramp255(stops) if stops[-1][0] <= 1.0 else stops)


T_STONE, T_SLATE, T_BRONZE, T_VOID, T_DUSK, T_VIOLET = (table(x) for x in (A.STONE, A.SLATE, A.BRONZE, A.VOID, A.DUSK, A.VIOLET))
T_NIGHT = table([(0, (4, 2, 14)), (50, (20, 12, 54)), (100, (46, 32, 112)), (150, (84, 66, 176)), (200, (138, 122, 226)), (255, (220, 214, 255))])
T_BLUE = table([(0, (3, 4, 18)), (50, (12, 20, 64)), (100, (28, 46, 128)), (150, (58, 88, 196)), (200, (112, 148, 240)), (255, (214, 230, 255))])
T_BONE = table([(0, (22, 14, 24)), (60, (74, 58, 72)), (120, (140, 120, 126)), (180, (202, 186, 178)), (255, (252, 246, 232))])
T_GUM = table([(0, (22, 4, 22)), (60, (84, 20, 62)), (120, (150, 50, 104)), (180, (210, 104, 150)), (255, (255, 196, 220))])
T_BELLY = table([(0, (16, 10, 32)), (60, (56, 44, 88)), (120, (112, 96, 150)), (180, (172, 158, 206)), (255, (236, 228, 252))])


T_RED = table([(0, (16, 2, 12)), (50, (70, 8, 28)), (105, (140, 22, 42)), (155, (194, 46, 58)), (205, (230, 96, 92)), (255, (255, 206, 186))])
T_LILAC = table([(0, (12, 6, 30)), (50, (50, 32, 92)), (105, (104, 78, 158)), (155, (156, 130, 208)), (205, (206, 184, 240)), (255, (250, 240, 255))])
T_RAVEN = table([(0, (2, 1, 6)), (60, (13, 9, 26)), (120, (36, 26, 64)), (180, (86, 66, 140)), (255, (196, 180, 244))])
T_SILVER = table([(0, (18, 14, 34)), (60, (76, 68, 108)), (120, (148, 140, 182)), (180, (212, 206, 234)), (255, (255, 253, 255))])
T_PINK = table([(0, (12, 2, 26)), (45, (58, 10, 86)), (95, (132, 30, 150)), (145, (206, 70, 200)), (195, (250, 140, 232)), (255, (255, 232, 253))])
T_ROBE = table([(0, (3, 2, 12)), (45, (16, 12, 40)), (90, (38, 30, 82)), (140, (72, 60, 138)), (190, (120, 106, 194)), (255, (206, 198, 248))])
T_PLATE = table([(0, (5, 3, 14)), (40, (22, 16, 42)), (85, (50, 40, 84)), (130, (86, 74, 132)), (175, (132, 120, 186)), (215, (190, 180, 232)), (255, (240, 236, 255))])


def tone(a, b=None, k=1.0, kind='flesh', size=1.0, glow=0.0):
    """how a kind of skin looks: ramp a, passing into ramp b in clouds; k: brightness; kind: flesh, stone, metal, scale,
    bone, plain; size: of its pattern in units; glow: how much light burns in its cracks"""
    return dict(a=a, b=b, k=k, kind=kind, size=size, glow=glow)


SKINS = {
    'skin': tone(T_NIGHT, T_BLUE, .86, 'flesh', 1.0, .40),
    'stone': tone(T_STONE, T_SLATE, .95, 'stone', 5.0, .55),
    'mask': tone(T_PLATE, T_SLATE, 1.0, 'stone', 4.2, .5),
    'bronze': tone(T_BRONZE, None, 1.0, 'metal', 1.0),
    'steel': tone(T_PLATE, None, 1.0, 'metal', 1.0),
    'bone': tone(T_BONE, None, .95, 'bone', 1.0),
    'scale': tone(T_NIGHT, T_VIOLET, 1.1, 'scale', 3.4, .2),
    'belly': tone(T_BELLY, None, .95, 'scale', 4.4, 0.0),
    'socket': tone(T_VIOLET, None, .30, 'plain'),
    'mouth': tone(T_GUM, None, .45, 'plain'),
    'gum': tone(T_GUM, None, .8, 'flesh', 1.0, 0.0),
    'core': tone(T_VOID, None, 1.5, 'plain', 1.0, 1.0),
    'robe': tone(T_ROBE, T_NIGHT, .86, 'cloth', 1.0),
    'inside': tone(T_VIOLET, None, .05, 'plain'),
    'crystal': tone(T_VOID, None, 1.1, 'stone', 5.0, .8),
    'hide': tone(T_ROBE, T_NIGHT, .70, 'scale', 2.2, 0.0),
    'hoof': tone(T_SLATE, None, .62, 'bone', 1.0),
    'hair': tone(T_RAVEN, None, 1.0, 'hair', .55),
}


class Rows(object):
    """how far along a line (or the nearest of some lines) a point lies: for the broad plates of a belly"""

    def __init__(self, *lines):
        self.q = []
        for pts in lines:
            s = 0.0
            for a, b in zip(pts, pts[1:]):
                d = K.sub(b, a)
                l = math.sqrt(KB.dot(d, d))
                self.q.append((a, d, 1.0 / max(1e-9, l * l), s, l))
                s += l

    def at(self, p):
        best, out, way = 1e9, 0.0, (0, 0, 1)
        for a, d, i, s, l in self.q:
            x, y, z = p[0] - a[0], p[1] - a[1], p[2] - a[2]
            t = (x * d[0] + y * d[1] + z * d[2]) * i
            c = 0.0 if t < 0 else 1.0 if t > 1 else t
            x, y, z = x - d[0] * c, y - d[1] * c, z - d[2] * c
            e = x * x + y * y + z * z
            if e < best:
                best, out, way = e, s + c * l, (d[0] / l, d[1] / l, d[2] / l)
        return out, way


class Void(C.Coat):
    """the painter of a clay body. tones: {tag: tone(...)} over SKINS; wires: lines of light; stars: how many of them
    shine deep inside; hot: the colour of the light"""

    def __init__(self, clay, tones=None, wires=None, stars=1.0, marks=None, reach=(1.4, 4.2, 10.0), eps=.9, scale=1.0, hot=(142, 150, 255), torn=.55, fade=None, rows=None, gold=None):
        C.Coat.__init__(self, clay, reach, eps)
        self.fade, self.marks, self.rows, self.gold = fade, marks, rows, gold
        self.tones = dict(SKINS)
        self.tones.update(tones or {})
        self.wires, self.stars, self.scale, self.hot, self.torn = wires, stars, scale, hot, torn

    def surface(self, q, p, m, main, t, light, open_, ridge, crease):
        """(brightness 0..255, light 0..1) of one kind of skin"""
        kind, z = q['kind'], self.scale
        v = (16 + 178 * light * (.34 + .66 * open_)) * (.40 + .60 * open_)
        lit = 0.0
        if kind in ('flesh', 'scale', 'bone', 'cloth') and main is not None and main[6]:
            l = math.sqrt(main[3] ** 2 + main[4] ** 2 + main[5] ** 2)
            way = (main[3] / l, main[4] / l, main[5] / l)
        else:
            way = (0.0, 0.0, -1.0)
        if kind == 'flesh':                                 # torn muscle that runs along the limb
            s = KB.dot(p, way) * .82
            e = .22 / (z * q['size'])
            x, y, w = (p[0] - way[0] * s) * e, (p[1] - way[1] * s) * e, (p[2] - way[2] * s) * e
            n = C.clouds(x * 2.2, y * 2.2, w * 2.2, 3)
            r = 1.0 - abs(2.0 * C.noise(x * 1.5 + 31.0, y * 1.5, w * 1.5 + 9.0) - 1.0)
            v = v * (1.0 + .85 * (n - .5)) + 62 * ridge * open_ - 40 * crease
            lit = C.step(.90, .985, r) * q['glow'] * (.35 + .65 * crease + .35 * (1 - open_))
        elif kind == 'stone':                               # hewn shale: every piece leans its own way, light in some of the joints
            e = 1.0 / (q['size'] * z)
            d1, d2, own, c = C.cell(p[0] * e, p[1] * e, p[2] * e * .72)
            gap = d2 - d1
            v *= .72 + .62 * own + .55 * (c[2] * .8 + c[0] * .5) * 1.0
            f = 1.0 - C.step(.03, .13, gap)
            g = C.step(.14, .17, gap) * (1.0 - C.step(.17, .30, gap))
            v = v * (1.0 - .72 * f) + 34 * g * light + 88 * ridge * (.4 + .6 * open_) - 34 * crease
            v *= .86 + .3 * C.clouds(p[0] * e * 4, p[1] * e * 4, p[2] * e * 4, 2)
            if q['glow']:
                w = C.step(.56, .74, C.noise(p[0] * e * .7 + 3, p[1] * e * .7, p[2] * e * .7 + 8))
                lit = f * w * q['glow']
        elif kind == 'metal':                               # old metal: hard lights, worn edges, scratches, dark dirt in the corners
            r = .5 + .5 * math.sin(6.0 * (m[2] * .9 + m[0] * .55) + 1.2 + 2.0 * C.noise(p[0] * .12, p[1] * .12, p[2] * .12))
            v = (30 + 150 * light) * (.35 + .65 * open_) * (.62 + .55 * r * r) + 120 * ridge * (.3 + .7 * open_) - 60 * crease
            n = C.clouds(p[0] * .9 / z, p[1] * .9 / z, p[2] * .9 / z, 3)
            v *= .78 + .46 * n
            v += 26 * C.step(.965, .995, 1 - abs(2 * C.noise(p[0] * 2.2 / z + p[2] * 1.4, p[1] * .5 / z, p[2] * .3 / z) - 1))
        elif kind == 'scale':                               # plates that overlap along the limb
            e = 1.0 / (q['size'] * z)
            s = KB.dot(p, way) * .34
            d1, d2, own, c = C.cell((p[0] - way[0] * s) * e, (p[1] - way[1] * s) * e, (p[2] - way[2] * s) * e)
            gap, a = d2 - d1, KB.dot(c, way)
            f = 1.0 - C.step(.02, .16, gap)
            v *= (.74 + .38 * own) * (1.0 + .95 * a) * (1.0 - .62 * f)
            v += 46 * C.step(.10, .30, a) * (1 - f) * light + 60 * ridge * open_ - 30 * crease
            lit = q['glow'] * f * C.step(.55, .75, C.noise(p[0] * e * .5, p[1] * e * .5 + 4, p[2] * e * .5))
        elif kind == 'scute':                               # broad plates across a belly or a throat, one over the next
            s, a = self.rows.at(p)
            s = s / (q['size'] * z) + .10 * C.noise(p[0] * .10, p[1] * .10, p[2] * .10)
            f = s - math.floor(s)
            own = C.noise(math.floor(s) * 7.3, 2.0, 5.0)
            e = 1.0 - C.step(.0, .13, f)                     # the shadow under the plate before it
            v *= (.80 + .28 * own) * (.80 + .46 * f) * (1.0 - .66 * e)
            v += 52 * C.step(.84, .95, f) * light + 40 * ridge * open_ - 20 * crease
            v *= .90 + .2 * C.clouds(p[0] * .30 / z, p[1] * .30 / z, p[2] * .30 / z, 3)
            lit = q['glow'] * e * .8
        elif kind == 'cloth':                               # heavy folds that fall along the limb, a fine weave
            s = KB.dot(p, way) * .90
            e = .30 / (z * q['size'])
            x, y, w = (p[0] - way[0] * s) * e, (p[1] - way[1] * s) * e, (p[2] - way[2] * s) * e
            n = C.noise(x * 1.7, y * 1.7, w * 1.7) * .65 + C.noise(x * 3.7 + 9, y * 3.7, w * 3.7) * .35
            v = v * (.42 + 1.15 * n) + 46 * ridge * open_ - 34 * crease
            v *= .93 + .14 * C.noise(p[0] * 2.4 / z, p[1] * 2.4 / z, p[2] * 2.4 / z)
        elif kind == 'smooth':                              # a woman's skin: soft light, hardly any grain
            n = C.clouds(p[0] * .22 / z, p[1] * .22 / z, p[2] * .22 / z, 3)
            v = (58 + 128 * light) * (.52 + .48 * open_) * (.93 + .16 * n) + 22 * ridge * open_ - 40 * crease
            if q['glow']:
                r = 1.0 - abs(2.0 * C.noise(p[0] * .26 + 31.0, p[1] * .26, p[2] * .16 + 9.0) - 1.0)
                lit = C.step(.945, .992, r) * q['glow']
        elif kind == 'hair':                                # locks: every strand catches the light for itself
            s = KB.dot(p, way) * .965 if main is not None else 0.0
            if main is not None:
                l = math.sqrt(main[3] ** 2 + main[4] ** 2 + main[5] ** 2) or 1.0
                w_ = (main[3] / l, main[4] / l, main[5] / l)
                s = KB.dot(p, w_) * .965
                x, y, w = p[0] - w_[0] * s, p[1] - w_[1] * s, p[2] - w_[2] * s
            else:
                x, y, w = p
            e = 1.0 / (q['size'] * z)
            n = C.noise(x * e, y * e, w * e) * .6 + C.noise(x * e * 2.7 + 9, y * e * 2.7, w * e * 2.7) * .4
            v = v * (.36 + 1.25 * n) + 70 * ridge * open_ * (.4 + n) - 30 * crease
            v += 58 * C.step(.62, .80, n) * light * (.5 + .5 * math.sin(KB.dot(p, (.1, .1, .55))))
        elif kind == 'bone':
            n = C.clouds((p[0] + p[2]) * .5 / z, (p[1] - p[2]) * .5 / z, p[2] * .12 / z, 3)
            v = v * (.55 + .8 * t) * (.8 + .4 * n) + 60 * ridge * open_ - 30 * crease
        else:
            v += 40 * ridge - 30 * crease
            lit = q['glow']
        return v * q['k'], lit

    def paint(self, p, n):
        p, m, tags, light, open_, ridge, crease, main, t = self.at(p, n)
        order = sorted(tags, key=lambda x: (-tags[x], x)) or ['skin']
        c, lit = None, 0.0
        f1 = 0.0
        if len(order) > 1:
            f1 = C.step(.10, .5, tags[order[1]] / (tags[order[0]] + tags[order[1]])) * .5
        for tag, share in ((order[0], 1.0 - f1), (order[-1] if len(order) < 2 else order[1], f1)):
            if share < .02:
                continue
            q = self.tones.get(tag) or self.tones['skin']
            v, l = self.surface(q, p, m, main, t, light, open_, ridge, crease)
            if self.fade:
                v *= self.fade(p) if callable(self.fade) else self.fade[2] + (1 - self.fade[2]) * C.step(self.fade[0], self.fade[1], p[2])
            k = C.look(q['a'], v)
            if q['b'] is not None:
                k = C.blend(k, C.look(q['b'], v), C.step(.46, .72, C.clouds(p[0] * .045 + 5, p[1] * .045, p[2] * .045 + 2, 2)))
            c = tuple(x * share for x in k) if c is None else tuple(x + y * share for x, y in zip(c, k))
            lit += l * share
        tag = order[0]
        soft = self.tones.get(tag, self.tones['skin'])
        soft = soft['kind'] in ('flesh', 'scale') or soft.get('stars')
        if self.wires is not None and tag not in ('bronze', 'steel', 'bone', 'inside'):
            d = self.wires.near(p)
            if d < 5:
                w = 1.0 if d < .6 else math.exp(-(d - .6) * 1.25)
                w *= 1.0 - self.torn * (1.0 - C.step(.36, .58, C.noise(p[0] * .30, p[1] * .30, p[2] * .30 + 5)))
                lit = max(lit, w)
        if self.gold is not None and tag not in ('skin', 'inside', 'hair'):     # piping of bronze on a garment
            d = self.gold.near(p)
            if d < 2.2:
                g_ = max(0.0, 1.0 - d * d)
                if g_ > 0:
                    c = C.blend(c, C.look(T_BRONZE, (52 + 176 * math.sqrt(g_)) * (.45 + .75 * light) * (.80 + .4 * C.noise(p[0] * 1.1, p[1] * 1.1, p[2] * 1.1))), C.step(.0, .25, g_))
                else:
                    c = tuple(x * (.45 + .55 * C.step(1.0, 2.2, d)) for x in c)
        if self.marks is not None and tag != 'inside':      # signs cut into armour and skin alike
            d = self.marks.near(p)
            if d < 3:
                lit = max(lit, 1.0 if d < .75 else math.exp(-(d - .75) * 2.2))
                c = tuple(x * (.55 if .8 < d < 1.9 else 1.0) for x in c)
        if self.stars and soft:
            q = 3.1 * self.scale
            d1, _, own, _ = C.cell(p[0] / q, p[1] / q, p[2] / q)
            if own < .30 * self.stars:
                r = .05 + .10 * own / .3
                lit = max(lit, (1.0 - C.step(r, r * 2.1, d1)) * .95)
        g = (0.0, 0.0, 0.0)
        if lit > .01:
            H, hot = self.hot, lit * lit * lit
            g = (lit * H[0] * .72 + hot * 90, lit * H[1] * .72 + hot * 90, lit * H[2] + hot * 10)
            c = (c[0] * (1 - .6 * lit) + g[0], c[1] * (1 - .6 * lit) + g[1], c[2] * (1 - .6 * lit) + g[2])
        return self.last(p, m, tag, tags, c, g, light, open_)

    def last(self, p, m, tag, tags, c, g, light, open_):
        return (c[0], c[1], c[2], 255, g[0], g[1], g[2])


# --------------------------------------------------------------------------- parts
def eye(k, c, out, r, W, bone=None):
    """a burning eye: a bright drop with a glow that always faces the eye of the player"""
    out = KB.unit(out)
    ref = KB.unit(KB.cross(out, UP))
    u0 = A.uv('orb', .5, .5)
    k.put('fit', F.dome(c, out, ref, r, r * .62, r * .55, lambda x, y: (u0[0] + x * .012, u0[1] + y * .012), W, 8, 3))
    k.glint(K.add(c, out, r * .4), r * 2.5, W)


def claw(k, pts, r, W, mat='bone', out=UP):
    """a claw or talon from root to tip"""
    K.horn(k, pts, r, W, 7, 6, out, mat)


def thorn(k, pts, wide, thick, W, out=UP, n=6, region='shell', v=(1.0, .05), crease=38):
    """a plain swept thorn of shale: its edges towards and away from `out`, `wide` across them, `thick` between its faces"""
    line = K.Line(pts, 36)
    wide, thick = K.fn(wide), K.fn(thick)
    rows, uvs = [], []
    for i in range(n + 1):
        f = i / float(n)
        fr = line.frame(f, out)
        w, t = (wide(f), thick(f)) if i < n else (0.0, 0.0)
        q = [(w, 0), (.1 * w, t), (-w, 0), (.1 * w, -t), (w, 0)]
        rows.append([K.spot(fr, x, y) for x, y in q])
        uvs.append([A.uv(region, .02 + .96 * f, v[0] + (v[1] - v[0]) * g) for g in (0, .55, 1, .55, 0)])
    k.put('fit', F.loft(rows, uvs, W, crease=crease))


def membrane(k, rows, W, half=0, mat='wing', v=(0.0, 1.0), flip_=False, u=(0.0, 1.0)):
    """skin of a wing or torn cloth: rows from its root to its edge, each from one side to the other"""
    n, m = len(rows), len(rows[0])
    e = 2.0 / 512
    u0, u1 = (.5 * half + e, .5 * half + .5 - e)
    uv = [[(u0 + (u1 - u0) * (u[0] + (u[1] - u[0]) * j / float(m - 1)), v[0] + (v[1] - v[0]) * i / float(n - 1)) for j in range(m)] for i in range(n)]
    g = F.loft(rows, uv, W, flip_, crease=80)
    k.put(mat, g)
    return g


def shell(k, clay, h, want, off=.5, mat='aura', half=True, mirror=None, tile=(26.0, 44.0), keep=None, care=None):
    """a thin skin of moving light over a clay body: its picture runs along the limbs"""
    c = C.Clay()
    c.ops = [o[:7] + (o[7] + off,) + o[8:] if o[10] == 0 else o for o in clay.ops if o[10] < 2]
    g = c.mesh(h, want, half, keep, care)
    if half:
        g = C.both(g, mirror)
    k.put(mat, wound(c, g, tile))


def wound(clay, g, tile):
    """gives g the uvs of a picture that is wound around the limbs of the clay: u around, v along"""
    limb = {}
    P, N, UV, W, T, new = [], [], [], [], [], {}
    main = []
    for p in g.P:
        o = clay.full(p[0], p[1], p[2])[4]
        main.append(o)
    for t in g.T:
        q = max((main[i] for i in t), key=lambda o: (sum(main[i] is o for i in t), id(o) if False else 0))
        if id(q) not in limb:
            d = (q[3], q[4], q[5])
            l = math.sqrt(KB.dot(d, d))
            a = (d[0] / l, d[1] / l, d[2] / l) if l > 1e-6 else (0.0, 0.0, 1.0)
            r = KB.unit(KB.cross(a, (0, 1, 0) if abs(a[1]) < .8 else (1, 0, 0)))
            limb[id(q)] = (a, r, KB.cross(a, r), max(1, int(round(2 * math.pi * (q[7] + q[8] * .5) / tile[0]))), len(limb))
        a, r, s, nu, num = limb[id(q)]
        row, u0 = [], None
        for i in t:
            d = K.sub(g.P[i], q[:3])
            u = math.atan2(KB.dot(d, s), KB.dot(d, r)) / (2 * math.pi) + .5
            if u0 is None:
                u0 = u
            u += round(u0 - u)
            key = (i, num, round(u - u % 1.0))
            if key not in new:
                new[key] = len(P)
                P.append(g.P[i])
                N.append(g.N[i])
                W.append(g.W[i])
                UV.append((u * nu, KB.dot(g.P[i], a) / tile[1]))
            row.append(new[key])
        T.append(tuple(row))
    return HE.geo(P, N, UV, W, T)


def sash(k, pts, wide, W, side=(0, 1, 0), v=(0.0, 1.0), tip=.16, bend=.0, mat='cloth', region='banner', u=(.04, .96), cols=4, n=None, out=None):
    """a strip of cloth in the player's colour along a line from its top to its pointed end; wide: half its width, a number
    or a function; bend: how far its middle stands out"""
    line = K.Line(pts)
    wide = K.fn(wide)
    n = n or max(4, int(line.length / 7))
    rows, uvs = [], []
    for i in range(n + 1):
        f = i / float(n)
        c, d = line.at(f), line.way(f)
        s = side(f) if callable(side) else side
        s = KB.unit(K.add(s, d, -KB.dot(s, d)))
        o = KB.cross(s, d) if out is None else out
        w = wide(f) * (1.0 if f < 1 - tip else max(0.0, (1 - f) / tip))
        rows.append([K.add(K.add(c, s, w * x), o, bend * (1 - x * x)) for x in [2.0 * j / cols - 1 for j in range(cols + 1)]])
        uvs.append([A.uv(region, u[0] + (u[1] - u[0]) * (.5 + .5 * x * (w / max(1e-6, wide(f)))), v[0] + (v[1] - v[0]) * f) for x in [2.0 * j / cols - 1 for j in range(cols + 1)]])
    k.put(mat, F.loft(rows, uvs, W, crease=70))


def ring_on(clay, c, axis, r, W, n=10, wide=1.0, high=1.0, tag='bronze', k=.5, mirror=None, pair=True, only=None):
    """a band modelled around a limb: n short pieces on a circle; only: function(degrees) -> False where it is broken"""
    a = KB.unit(axis)
    u = KB.unit(KB.cross(a, (0, 0, 1) if abs(a[2]) < .8 else (1, 0, 0)))
    v = KB.cross(a, u)
    at = lambda i: K.add(K.add(c, u, r * math.cos(2 * math.pi * i / n)), v, r * math.sin(2 * math.pi * i / n))
    for i in range(n):
        if only and not only(360.0 * (i + .5) / n):
            continue
        if pair:
            clay.pair(at(i), at(i + 1), high, high, W, k=k, tag=tag, flat=(a, wide), mirror=mirror)
        else:
            clay.add(at(i), at(i + 1), high, high, W, k, tag, (a, wide))


def rag(k, pts, wide, W, side=(0, 1, 0), u=None, v=(.02, .99), cols=4, bend=0.0, n=None, seed=1, wave_=0.0, mat='wing'):
    """a torn strip of cloth along a line, from its top to its rags; u: which part of the picture's width it shows"""
    line = K.Line(pts)
    wide = K.fn(wide)
    n = n or max(4, int(line.length / 9))
    rnd = random.Random(seed)
    if u is None:
        w = min(.96, 4.0 * wide(.5) / line.length)
        a = rnd.uniform(0, 1 - w)
        u = (a, a + w)
    ph, rows = rnd.uniform(0, 6.28), []
    for i in range(n + 1):
        f = i / float(n)
        c, d = line.at(f), line.way(f)
        s = side(f) if callable(side) else side
        s = KB.unit(K.add(s, d, -KB.dot(s, d)))
        o = KB.cross(s, d)
        rows.append([K.add(K.add(c, s, wide(f) * x), o, bend * (1 - x * x) + wave_ * f * math.sin(ph + 2.6 * x + 5.0 * f)) for x in [2.0 * j / cols - 1 for j in range(cols + 1)]])
    return membrane(k, rows, W, 1, mat, v, False, u)


def fall(top, low, share, shift=0.0):
    """shares of bones for things that hang: by their height between top and low"""
    return lambda p: share(min(1.0, max(0.0, (top - p[2]) / float(top - low) + shift)))


def hoop(k, c, axis, r, thick, W, n=14, wide=1.3, region='bronze'):
    """a bronze ring at c around the direction axis"""
    a = KB.unit(axis)
    u = KB.unit(KB.cross(a, (0, 0, 1) if abs(a[2]) < .8 else (1, 0, 0)))
    v = KB.cross(a, u)
    pts = [K.add(K.add(c, u, r * math.cos(2 * math.pi * i / 12)), v, r * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    K.bar(k, pts, thick, W, out=lambda g: K.add(tuple(x * math.cos(2 * math.pi * g) for x in u), v, math.sin(2 * math.pi * g)), n=n, closed=True, wide=wide, region=region)


def gem(k, c, way, h, r, W, seed=1, n=6, mat='crystal'):
    """a crystal with two points, floating at c"""
    a = KB.unit(way)
    K.crystal(k, K.add(c, a, -h * .02), K.add(c, a, h * .62), r, W, seed, n, 1.0, mat)
    K.crystal(k, K.add(c, a, h * .02), K.add(c, a, -h * .38), r, W, seed, n, 1.0, mat)


def along(*pts):
    """shares of the bones along a line: (place 0..1, bone number); in between they pass softly into each other"""
    def at(t):
        if t <= pts[0][0]:
            return {pts[0][1]: 1.0}
        for (a, p), (b, q) in zip(pts, pts[1:]):
            if t <= b:
                f = C.step(0, 1, (t - a) / float(b - a))
                return {p: 1.0} if p == q or f < .02 else {q: 1.0} if f > .98 else {p: 1.0 - f, q: f}
        return {pts[-1][1]: 1.0}
    return at


class Stage(object):
    """parts made in a place of their own, to be put on a body once or several times"""

    def __init__(self):
        self.parts, self.turn = [], 0.0

    def put(self, mat, g):
        self.parts.append((mat, g))

    glint = K.Kit.glint

    def place(self, k, M, bones=None):
        for mat, g in self.parts:
            k.put(mat, C.carried(g, M, bones))


def tooth(k, base, tip, r, W, sides=4):
    """a small sharp cone"""
    d = KB.unit(K.sub(tip, base))
    a = KB.unit(KB.cross(d, (1, 0, 0) if abs(d[0]) < .7 else (0, 1, 0)))
    b = KB.cross(d, a)
    P = [K.add(K.add(base, a, r * math.cos(2 * math.pi * i / sides)), b, r * math.sin(2 * math.pi * i / sides)) for i in range(sides)] + [tip]
    UV = [A.uv('bone', .30, .1 + .8 * i / sides) for i in range(sides)] + [A.uv('bone', .97, .5)]
    k.put('fit', K.outward(F.part(P, UV, [(i, (i + 1) % sides, sides) for i in range(sides)], W, 30)))


def fin(k, roots, tips, W, r=1.3, rows=3, cols=2, v=(.18, 1.0), mat='wing', spines=True, region='bone', over=1.06, out=UP, half=0):
    """skin stretched between spines: roots and tips of the spines, from one end to the other"""
    n = len(roots)
    for i in range(n - 1):
        m = [[K.mix(K.mix(roots[i], tips[i], f / float(rows)), K.mix(roots[i + 1], tips[i + 1], f / float(rows)), g / float(cols)) for g in range(cols + 1)] for f in range(rows + 1)]
        membrane(k, m, W, half, mat, v, False, (0, 1) if i % 2 == 0 else (1, 0))
    if spines:
        for a, b in zip(roots, tips):
            t = K.mix(a, b, over)
            K.horn(k, [a, K.mix(a, t, .5), t], K.shape((0, r), (.5, r * .7), (1, .08)), W, 4, 4, out, region)


def cloth(k, rows, vs, W, tiles=1.0, u0=0.0, half=1, mat='wing', crease=80):
    """a garment out of the torn cloth of VoidWing: rows from its upper edge to its hem, vs: the place of every row in the
    picture (folds down to .60, the band of signs .60 to .685, rags to 1), tiles: how often the picture runs across"""
    e = 2.0 / 512
    a, b = .5 * half + e, .5 * half + .5 - e
    m = len(rows[0]) - 1
    tri = lambda x: abs((x + 1.0) % 2.0 - 1.0)
    uv = [[(a + (b - a) * tri(u0 + tiles * j / float(m)), v) for j in range(m + 1)] for v in vs]
    g = F.loft(rows, uv, W, crease=crease)
    k.put(mat, g)
    return g
