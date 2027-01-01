"""A shot with the bow for a body whose file has none, computed on its own skeleton (2027-01-01, for Lady Vashj on the body of
Zarjira, whose author took the bow away).

    data = shot(data, 'Stand Ready 1', 'Attack 1', BOW, BACK)

The sequence `name` must be there already: the ready stance played once in MS milliseconds (hb_moves.splice), so tail and snakes
go on and the first and the last pose are those of the stance. Over it: the arrow on the bow is drawn to the cheek while the
other arm pushes the bow away and the shoulders turn, it flies at HIT, the hand goes on over the shoulder to the quiver, brings a
new arrow and lays it on the string. Both arms by two-bone reckoning, the bow in the hand, limbs and string bend.
Bones the model must have besides its own: String and Arrow (below it), LimbUp, LimbDown, all below weapon_bind_jnt."""
import math
import struct

import kitbash as KB
import mdxdown as M

MS, HIT = 1200, 500
STEP = 33
ID3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
add = lambda a, b, k=1.0: tuple(x + y * k for x, y in zip(a, b))
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))


# --------------------------------------------------------------------------- matrices: 3 rows of 3 (turns) or 4 (places)
def rot(m):
    return tuple(tuple(r[:3]) for r in m)


def tr(m):
    return tuple(tuple(m[j][i] for j in range(3)) for i in range(3))


def mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


def frame(a, b):
    """the turn whose first column is a, its second b as far as it is square to a"""
    a = KB.unit(a)
    b = KB.unit(add(b, a, -KB.dot(a, b)))
    c = KB.cross(a, b)
    return tuple((a[i], b[i], c[i]) for i in range(3))


def carry(a0, b0, a1, b1):
    """the turn that brings a0 to a1 and b0 as near as can be to b1"""
    return mm(frame(a1, b1), tr(frame(a0, b0)))


def about(axis, deg):
    return KB.quat_rot(KB.turned(axis, deg))


def placed(r, pivot, at):
    """the place matrix that turns by r and brings the pivot to `at`"""
    t = sub(at, mv(r, pivot))
    return tuple(tuple(r[i]) + (t[i],) for i in range(3))


def back(m):
    r = tr(rot(m))
    t = mv(r, tuple(m[i][3] for i in range(3)))
    return tuple(tuple(r[i]) + (-t[i],) for i in range(3))


def quat(r):
    return KB.quat_of(tuple(tuple(x) + (0.0,) for x in r))


# --------------------------------------------------------------------------- time
def ease(a, b, t):
    x = min(1.0, max(0.0, (t - a) / float(b - a)))
    return x * x * (3 - 2 * x)


def line(keys, t):
    """a smooth way through keys [(ms, numbers[, hold])]; hold: it stands still there"""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    i = next(i for i in range(len(keys) - 1) if keys[i][0] <= t <= keys[i + 1][0])

    def slope(j):
        if j in (0, len(keys) - 1) or len(keys[j]) > 2:
            return tuple(0.0 for _ in keys[j][1])
        (a, p), (b, q) = keys[j - 1][:2], keys[j + 1][:2]
        return tuple((y - x) / float(b - a) for x, y in zip(p, q))
    (a, p), (b, q) = keys[i][:2], keys[i + 1][:2]
    h, x = float(b - a), (t - a) / float(b - a)
    u, v = slope(i), slope(i + 1)
    h0, h1, h2, h3 = 2 * x ** 3 - 3 * x * x + 1, x ** 3 - 2 * x * x + x, 3 * x * x - 2 * x ** 3, x ** 3 - x * x
    return tuple(h0 * k + h1 * h * l + h2 * m + h3 * h * n for k, l, m, n in zip(p, u, q, v))


def turns(keys, t):
    """the same for turns, as quaternions"""
    out, last = [], None
    for k in keys:
        q = quat(k[1])
        if last and sum(x * y for x, y in zip(q, last)) < 0:
            q = tuple(-x for x in q)
        last = q
        out.append((k[0], q) + tuple(k[2:]))
    q = line(out, t)
    n = math.sqrt(sum(x * x for x in q))
    return KB.quat_rot(tuple(x / n for x in q))


def blend(r0, r1, f):
    return KB.quat_rot(KB.slerp(quat(r0), quat(r1), f))


# --------------------------------------------------------------------------- limbs
def elbow(s, h, l1, l2, pole):
    """(elbow, hand) of an arm from the shoulder s to the hand h; pole: where the elbow points"""
    v = sub(h, s)
    d = math.sqrt(KB.dot(v, v))
    a = tuple(x / d for x in v)
    d = min(d, (l1 + l2) * .996)
    f = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    p = KB.unit(add(pole, a, -KB.dot(pole, a)))
    return add(add(s, a, f), p, math.sqrt(max(0.0, l1 * l1 - f * f))), add(s, a, d)


def halved(q, axis):
    """half of the part of the turn q (3 x 3) that goes round the axis"""
    x, y, z, w = quat(q)
    k = x * axis[0] + y * axis[1] + z * axis[2]
    n = math.sqrt(k * k + w * w) or 1.0
    a = math.atan2(k / n, w / n)
    a = (a + math.pi / 2) % math.pi - math.pi / 2               # the short way round
    return KB.quat_rot(tuple(c * math.sin(a / 2) for c in axis) + (math.cos(a / 2),))


class Bones(object):
    def __init__(self, m, base):
        self.m, self.base, self.new, self.keys = m, base, {}, {}

    def id(self, name):
        return self.m.byname[name]['id']

    def pivot(self, name):
        return self.m.byname[name]['pivot']

    def world(self, name):
        """where a node is: as it was put, else as its parent carries it"""
        i = self.id(name)
        return self._world(i)

    def _world(self, i):
        if i in self.new:
            return self.new[i]
        p = self.m.nodes[i]['parent']
        if p not in self.m.nodes:
            return self.base[i]
        w = self.new[i] = KB.mul(self._world(p), KB.mul(back(self.base[p]), self.base[i]))
        return w

    def at(self, name):
        return KB.apply(self.world(name), self.pivot(name))

    def was(self, name):
        return KB.apply(self.base[self.id(name)], self.pivot(name))

    def put(self, name, r, at=None):
        """turns a node to r (in the world), at its place or at another one"""
        i = self.id(name)
        p = at or self.at(name)
        self.new[i] = placed(r, self.pivot(name), p)
        self.keys[name] = at is not None or self.keys.get(name, False)

    def turn(self, name, q):
        self.put(name, mm(q, rot(self.world(name))))

    def arm(self, names, hand, r, pole):
        """upper arm, forearm, its half, hand: the hand at a place, turned to r"""
        up, low, half, end = names
        s = self.at(up)
        u0, l0 = sub(self.pivot(low), self.pivot(up)), sub(self.pivot(end), self.pivot(low))
        n0 = KB.cross(u0, l0)
        e, h = elbow(s, hand, math.sqrt(KB.dot(u0, u0)), math.sqrt(KB.dot(l0, l0)), pole)
        u1, l1 = sub(e, s), sub(h, e)
        n1 = KB.cross(u1, l1)
        self.put(up, carry(u0, n0, u1, n1))
        fore = carry(l0, n0, l1, n1)
        self.put(low, fore)
        self.put(half, mm(fore, halved(mm(tr(fore), r), KB.unit(l0))))
        self.put(end, r)

    def local(self, name):
        """(turn as quaternion, shift) of a node below its parent"""
        i = self.id(name)
        w, p = self._world(i), self.m.nodes[i]['parent']
        up = self._world(p) if p in self.m.nodes else KB.ID
        l = KB.mul(back(up), w)
        return quat(rot(l)), sub(KB.apply(l, self.pivot(name)), self.pivot(name))


LEFT = ('L_upr_arm_bind_jnt', 'L_lwr_arm_bind_jnt', 'L_lwr_arm_twist_01_bind_jnt', 'bone_hand_left_up')
RIGHT = ('R_upr_arm_bind_jnt', 'R_lwr_arm_bind_jnt', 'R_lwr_arm_twist_01_bind_jnt', 'bone_hand_right_up')
SPINE = ('spine_02_bind_jnt', 'spine_03_bind_jnt', 'bone_chest')
HOOK = (9.8, -73.6, 114.4)                                      # where the string lies in the fingers of the right hand, in the pose of the mesh
GRASP = {'ind': (28, 62, 42), 'mid': (34, 66, 44), 'rng': (40, 70, 46)}


def shot(data, stance, name, bow, brace, cant=34.0, draw=36.0, twist=-24.0, flex=15.0):
    m = KB.load(data)
    seqs = {n: (a, e) for n, a, e in m.seqs}
    s0, e0 = seqs[name]
    ms = e0 - s0
    B0 = KB.pose(m, stance, 0.0)
    chest0 = (4.2, .3, 106.9)                                   # the places below belong to a chest that stands here
    pw = m.byname['weapon_bind_jnt']['pivot']
    held = KB.mul(back(B0[m.byname['bone_hand_left_up']['id']]), B0[m.byname['weapon_bind_jnt']['id']])         # the bow in the hand
    ph = m.byname['bone_hand_left_up']['pivot']
    grip = sub(KB.apply(held, pw), ph)
    pr = m.byname['bone_hand_right_up']['pivot']
    flat = lambda r: rot(r)

    def aim(f, c, tip=0.0):
        """the turn of a bow that shoots along f, its upper end leaning by c degrees to the right; tip: its upper end falls forward"""
        f = KB.unit(f)
        r = KB.unit(KB.cross(f, (0, 0, 1)))                     # to the right of the shot
        u = KB.cross(r, f)
        a = add(tuple(x * math.cos(math.radians(c)) for x in u), r, math.sin(math.radians(c)))
        R = carry((0, 1, 0), (1, 0, 0), f, a)
        return mm(about(mv(R, (0, 0, 1)), -tip), R) if tip else R
    # the bow: (ms, middle of the bow, its turn)
    ways = [(0, None), (175, (50.0, -9.0, 117.0), aim((1, .02, -.12), cant)), (400, (66.0, -4.6, 128.0), aim((1, 0, -.03), cant), 1),
            (HIT, (66.6, -4.6, 128.0), aim((1, 0, -.03), cant), 1), (575, (69.0, -3.0, 125.0), aim((1, .03, -.10), cant - 8, 20)),
            (730, (62.0, -7.0, 115.0), aim((1, -.04, -.26), cant + 14, 8)), (900, (56.0, -13.0, 111.0), aim((1, -.08, -.30), cant + 20), 1),
            (1010, (56.0, -13.0, 111.0), aim((1, -.08, -.30), cant + 20), 1), (ms, None)]
    out, hold = {}, {}
    times = sorted({min(ms, k * STEP) for k in range(int(math.ceil(ms / float(STEP))) + 1)} | {HIT, HIT + 1, HIT + 22, HIT + 45})

    def state(t):
        """everything at a moment"""
        b = Bones(m, KB.pose(m, name, t / float(ms)))
        off = sub(b.was('bone_chest'), chest0)
        off = (off[0] * .6, off[1] * .6, off[2])
        # --- shoulders turn, the head stays with the target
        full = line([(0, (0.0,)), (175, (.35,)), (400, (1.0,), 1), (HIT, (1.04,), 1), (580, (.72,)), (760, (.30,)), (1000, (.10,)), (ms, (0.0,))], t)[0]
        lean = line([(0, (0.0,)), (175, (1.5,)), (400, (-4.0,), 1), (HIT, (-4.5,), 1), (580, (3.0,)), (760, (1.0,)), (ms, (0.0,))], t)[0]
        for q in SPINE:
            b.turn(q, mm(about((0, 1, 0), lean / 3), about((0, 0, 1), twist * full / 3)))
        b.turn('neck_bind_jnt', mm(about((0, 0, 1), -twist * full * .5), about((0, 1, 0), -lean * .5)))
        b.turn('hd_anim_bind_jnt', mm(about((1, 0, 0), 7.0 * full), mm(about((0, 0, 1), -twist * full * .5), about((0, 1, 0), -lean * .5))))
        # --- the bow
        Rb = rot(b.world('weapon_bind_jnt'))
        Gb = add(b.at('weapon_bind_jnt'), mv(Rb, sub(bow, pw)))
        keys = [(k[0], Gb if k[1] is None else add(k[1], off)) + tuple(k[3:]) for k in ways]
        G = line(keys, t)
        R = turns([(k[0], Rb if k[1] is None else k[2]) + tuple(k[3:]) for k in ways], t)
        f = mv(R, (0, 1, 0))
        Pw = sub(G, mv(R, sub(bow, pw)))
        Rh = mm(R, tr(flat(held)))
        b.arm(LEFT, sub(Pw, mv(Rh, grip)), Rh, (0, .80, -.60))
        W = KB.mul(b.world('bone_hand_left_up'), held)
        b.put('weapon_bind_jnt', rot(W), KB.apply(W, pw))
        R, f = rot(W), mv(rot(W), (0, 1, 0))
        # --- the string
        d = line([(0, (0.0,)), (175, (0.0,), 1), (400, (draw,), 1), (HIT, (draw + .8,), 1), (HIT + 22, (-2.6,)), (HIT + 45, (1.6,)), (HIT + 75, (-.6,)), (HIT + 110, (0.0,), 1), (ms, (0.0,))], t)[0]
        rest = (bow[0], bow[1] - brace, bow[2])
        nock = KB.apply(W, add(rest, (0, -d, 0)))
        # --- the hand that draws
        S = b.at('R_upr_arm_bind_jnt')
        bag = b.world('arrowbag_bind_jnt')
        dq = mv(rot(bag), KB.unit((-.10, -.50, .86)))
        mouth = add(b.at('arrowbag_bind_jnt'), dq, 26.0)
        look = math.radians(-54 + twist * full)
        front = (math.cos(look), math.sin(look), 0.0)
        side = (-front[1], front[0], 0.0)
        Rs = carry((0, -1, 0), (1, 0, 0), f, mv(R, (1, 0, 0)))  # on the string: the fingers to where it shoots, the first one above
        Ps = sub(nock, mv(Rs, sub(HOOK, pr)))
        Rq = carry((0, -1, 0), (0, 0, -1), tuple(-x for x in dq), front)
        Pq = sub(mouth, mv(Rq, sub(HOOK, pr)))
        Ro = mm(about((0, 0, 1), -34), mm(about((0, 1, 0), -24), Rs))      # thrown open after the shot
        i = b.id('bone_hand_right_up')
        R0, P0 = rot(b.base[i]), b.was('bone_hand_right_up')
        if t <= 175:
            k = ease(0, 175, t)
            P, Rr = add(tuple(x * (1 - k) for x in P0), Ps, k), blend(R0, Rs, k)
            P = add(P, (4.0, -9.0, 4.0), 4 * k * (1 - k))
        elif t <= HIT:
            P, Rr = Ps, Rs
        elif t < 935:
            P500 = add(hold['string'], off)
            way = [(HIT, P500), (HIT + 62, add(P500, (-11.0, -9.0, 2.5))), (715, Pq, 1), (752, add(Pq, dq, 5.0)), (838, add(S, (13.0, -21.0, 17.0))), (935, Ps)]
            trn = [(HIT, Rs), (HIT + 62, Ro), (715, Rq, 1), (752, Rq), (838, blend(Rq, Rs, .62)), (935, Rs)]
            P, Rr = line(way, t), turns(trn, t)
        elif t <= 1010:
            P, Rr = Ps, Rs
        else:
            k = ease(1010, ms, t)
            P, Rr = add(tuple(x * (1 - k) for x in Ps), P0, k), blend(Rs, R0, k)
            P = add(P, (-3.0, -8.0, 3.0), 4 * k * (1 - k))
        if t <= HIT:
            hold['string'] = sub(Ps, off)
        # where the elbow points: down in the stance, behind and up when the string is drawn, up over the shoulder at the quiver
        se, sh = b.was(RIGHT[1]), b.was(RIGHT[0])
        own = sub(se, mix(sh, P0, .5))
        drawn, over = (-.72, -.50, .30), add(add(tuple(x * .55 for x in front), side, -.45), (0, 0, 1), .55)
        pole = line([(0, KB.unit(own)), (150, (-.45, -.80, .05)), (400, drawn, 1), (HIT, drawn, 1), (600, (-.35, -.85, .30)), (715, over, 1), (838, (.05, -.95, .25)), (960, (-.25, -.90, -.25), 1),
                     (ms, KB.unit(own))], t)
        b.arm(RIGHT, P, Rr, pole)
        # --- fingers
        shut = line([(0, (0.0,)), (90, (.15,)), (170, (1.0,), 1), (HIT, (1.0,), 1), (HIT + 40, (.12,)), (640, (.20,)), (712, (1.0,), 1), (1005, (1.0,), 1), (1080, (.25,)), (ms, (0.0,))], t)[0]
        fingers = {}
        for q, deg in GRASP.items():
            for j, a in enumerate(deg):
                n = 'R_%s_finger_%02d_bind_jnt' % (q, j + 1)
                l0 = KB.mul(back(b.base[m.byname[n]['parent']]), b.base[b.id(n)])
                fingers[n] = quat(blend(rot(l0), about((1, 0, 0), a), min(1.0, max(0.0, shut))))
        # --- the arrow: on the string, gone, in the hand
        on = t <= HIT or t >= 935
        show = 0.0 if HIT < t < 742 else 1.0
        A = b.m.byname['Arrow']['pivot']
        if on:
            arrow = (0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0)
        else:
            H = b.world('bone_hand_right_up')
            Ra = mm(rot(H), about((1, 0, 0), 180))
            at = KB.apply(H, HOOK)
            Wa = placed(Ra, rest, at)
            up = KB.mul(W, placed(ID3, rest, add(rest, (0, -d, 0))))        # the bone of the string, which carries it
            l = KB.mul(back(up), Wa)
            arrow = quat(rot(l)), sub(KB.apply(l, A), A)
        return b, d, fingers, arrow, show
    chain = SPINE + ('neck_bind_jnt', 'hd_anim_bind_jnt') + LEFT + RIGHT + ('weapon_bind_jnt',)
    for t in times:
        b, d, fingers, arrow, show = state(t)
        for n in chain:
            q, s = b.local(n)
            out.setdefault(n, {}).setdefault(b'KGRT', []).append((t, q))
            if n == 'weapon_bind_jnt':
                out[n].setdefault(b'KGTR', []).append((t, s))
        for n, q in fingers.items():
            out.setdefault(n, {}).setdefault(b'KGRT', []).append((t, q))
        out.setdefault('String', {}).setdefault(b'KGTR', []).append((t, (0.0, -d, 0.0)))
        a = flex * d / draw
        for n, h in (('LimbUp', -1), ('LimbDown', 1)):
            out.setdefault(n, {}).setdefault(b'KGRT', []).append((t, KB.turned((0, 0, 1), h * a)))
        o = out.setdefault('Arrow', {})
        o.setdefault(b'KGRT', []).append((t, arrow[0]))
        o.setdefault(b'KGTR', []).append((t, arrow[1]))
        o.setdefault(b'KGSC', []).append((t, (show,) * 3))
    return keyed(data, name, out)


def mix(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def keyed(data, name, keys):
    """a version 800 model whose bones have these keys in the sequence `name`, in place of their own: {bone: {tag: [(ms, value)]}}"""
    s = dict(M._chunks(data))[b'SEQS']
    a, e = next(struct.unpack_from('<II', s, i + 80) for i in range(0, len(s), 132) if s[i:i + 80].split(b'\0')[0].decode('latin1') == name)
    left = dict(keys)
    out = b'MDLX'
    for tag, body in M._chunks(data):
        if tag == b'BONE':
            nb, p = b'', 0
            while p < len(body):
                inc = struct.unpack_from('<I', body, p)[0]
                n = body[p + 4:p + 84].split(b'\0')[0].decode('latin1')
                rec, tail = body[p:p + inc], body[p + inc:p + inc + 8]
                p += inc + 8
                want = left.pop(n, None)
                if want:
                    have = {t: r for t, r in M._track_list(rec, 96, inc)}
                    new = b''
                    for t, w in ((b'KGTR', 3), (b'KGRT', 4), (b'KGSC', 3)):
                        old = []
                        if t in have:
                            r = have[t]
                            cnt, it, gs = struct.unpack_from('<IIi', r, 4)
                            assert it < 2 and gs < 0, (n, t, it, gs)
                            old = [struct.unpack_from('<i%df' % w, r, 16 + i * 4 * (w + 1)) for i in range(cnt)]
                        if t in want:
                            old = [k for k in old if not a <= k[0] <= e] + [(a + ms,) + tuple(v) for ms, v in _same_side(want[t])]
                        if old:
                            old.sort(key=lambda k: k[0])
                            new += t + struct.pack('<IIi', len(old), 1, -1) + b''.join(struct.pack('<i%df' % w, *k) for k in old)
                    rec = struct.pack('<I', 96 + len(new)) + rec[4:96] + new
                nb += rec + tail
            body = nb
        out += M._chunk(tag, body)
    assert not left, sorted(left)
    return out


def _same_side(keys):
    """quaternions next to each other on the same half of the ball"""
    out = []
    for ms, v in keys:
        if len(v) == 4 and out and sum(x * y for x, y in zip(v, out[-1][1])) < 0:
            v = tuple(-x for x in v)
        out.append((ms, v))
    return out


def seen(data, bone, shown):
    """a bone that is there only in some sequences: shown(name) -> True, False or None (it has keys of its own there)"""
    for n, a, e in KB.load(data).seqs:
        if shown(n) is None:
            continue
        v = (1.0,) * 3 if shown(n) else (0.0,) * 3
        data = keyed(data, n, {bone: {b'KGSC': [(0, v), (e - a, v)]}})
    return data


def fallen(data, bone, rest, lies, name='Death 1', after=('Decay Flesh', 'Decay Bone', 'Dissipate'), leaves=.30, lands=.52):
    """a weapon that leaves the hand of the dying and comes to lie on the ground. rest: where its bone lies then, lies: its turn
    (rows of a matrix) there; leaves, lands: shares of the sequence `name` (None: it lies there already); in the sequences `after`
    it stays where it lies"""
    m = KB.load(data)
    for n, a, e in m.seqs:
        if n != name and n not in after:
            continue
        ms, at, turn_ = e - a, [], []
        p0, r0 = rest, lies
        if n == name:
            b = Bones(m, KB.pose(m, n, leaves))
            p0, r0 = b.at(bone), rot(b.world(bone))
        for t in sorted({min(ms, k * 50) for k in range(int(math.ceil(ms / 50.0)) + 1)}):
            b = Bones(m, KB.pose(m, n, t / float(ms)))
            f = 1.0 if n != name else min(1.0, max(0.0, (t / float(ms) - leaves) / (lands - leaves)))
            if f > 0:
                q = mix(p0, rest, f)
                b.put(bone, turns([(0, r0), (1000, lies)], 1000 * f), q[:2] + (p0[2] + (rest[2] - p0[2]) * f * f,))      # it falls faster and faster
            r, s = b.local(bone)
            turn_.append((t, r))
            at.append((t, s))
        if len(set(tuple(round(x, 3) for x in v) for _, v in turn_ + at)) == 2:     # it does not move: two keys are enough
            turn_, at = [turn_[0], turn_[-1]], [at[0], at[-1]]
        data = keyed(data, n, {bone: {b'KGRT': turn_, b'KGTR': at}})
    return data
