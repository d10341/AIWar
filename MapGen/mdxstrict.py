"""Does a version-800 model hold together?  problems(data) -> list of sentences, empty when it does.

modelcheck.mdx_problems calls it for every model a build imports.  It walks the file the way the game does: every size
must add up to the byte, every number that points somewhere (parent node, texture, material, geoset, global sequence,
vertex, bone) must point at something that is there.  The game checks none of it - it reads what lies behind and
crashes, or not, depending on what is in memory: the Highborne Magister's Arcane Explosion (its art Supernova Pulse
has a light written 64 bytes too short) closed the game twice on 2026-12-23.  mdxdown.mend puts right what can be.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from mdxdown import TRACK_SIZE, _ITEM_FIXED

CHUNKS = (b'VERS', b'MODL', b'SEQS', b'GLBS', b'TEXS', b'MTLS', b'TXAN', b'GEOS', b'GEOA', b'BONE', b'LITE', b'HELP',
          b'ATCH', b'PIVT', b'PREM', b'PRE2', b'RIBB', b'EVTS', b'CAMS', b'CLID', b'SNDS')
NODES = (b'BONE', b'LITE', b'HELP', b'ATCH', b'PREM', b'PRE2', b'RIBB', b'EVTS', b'CLID')
OF_NODE = (b'KGTR', b'KGRT', b'KGSC')
# the tracks each kind of thing may have, besides OF_NODE
OF = {b'LITE': (b'KLAS', b'KLAE', b'KLAC', b'KLAI', b'KLBI', b'KLBC', b'KLAV'), b'ATCH': (b'KATV',),
      b'PREM': (b'KPEE', b'KPEG', b'KPLN', b'KPLT', b'KPEL', b'KPES', b'KPEV'),
      b'PRE2': (b'KP2S', b'KP2R', b'KP2L', b'KP2G', b'KP2E', b'KP2N', b'KP2W', b'KP2V'),
      b'RIBB': (b'KRHA', b'KRHB', b'KRAL', b'KRCO', b'KRTX', b'KRVS'), b'TXAN': (b'KTAT', b'KTAR', b'KTAS'),
      b'GEOA': (b'KGAO', b'KGAC'), b'CAMS': (b'KCTR', b'KTTR', b'KCRL'), b'MTLS': (b'KMTA', b'KMTF')}
TEXTURE_KEYS = (b'KMTF', b'KRTX')           # whole numbers, not fractions
GEO = ((b'VRTX', 12), (b'NRMS', 12), (b'PTYP', 4), (b'PCNT', 4), (b'PVTX', 2), (b'GNDX', 1), (b'MTGC', 4), (b'MATS', 4))


class Broken(Exception):
    """the walk cannot go on"""


class _Model:
    def __init__(self, data):
        self.d, self.out, self.nodes = data, [], []        # nodes: (id, parent, chunk, name)

    def say(self, text):
        if len(self.out) < 20:
            self.out.append(text)

    # ---- pieces
    def tracks(self, b, p, end, allowed, where):
        while p < end:
            tag = bytes(b[p:p + 4])
            if tag not in allowed:
                raise Broken('%s: %r where one of its tracks should stand' % (where, tag))
            n, how, loop = struct.unpack_from('<IIi', b, p + 4)
            if how > 3:
                raise Broken('%s: track %s has interpolation %d' % (where, tag.decode(), how))
            rec = 4 + TRACK_SIZE[tag] * (1 if how < 2 else 3)
            if p + 16 + n * rec > end:
                raise Broken('%s: track %s is longer than its place' % (where, tag.decode()))
            if loop != -1 and not 0 <= loop < self.loops:
                self.say('%s: track %s runs on global sequence %d of %d' % (where, tag.decode(), loop, self.loops))
            for k in range(n):
                at = p + 20 + k * rec
                if tag == b'KMTF' and struct.unpack_from('<I', b, at)[0] >= self.textures:
                    self.say('%s: a key shows texture %d of %d' % (where, struct.unpack_from('<I', b, at)[0], self.textures))
                    break
                if tag not in TEXTURE_KEYS and not all(map(math.isfinite, struct.unpack_from('<%df' % (rec // 4 - 1), b, at))):
                    self.say('%s: track %s key %d is not a number' % (where, tag.decode(), k))
                    break
            p += 16 + n * rec
        if p != end:
            raise Broken('%s: its sizes do not add up' % where)

    def node(self, b, p, end, chunk, i):
        size = struct.unpack_from('<I', b, p)[0]
        if size < 96 or p + size > end:
            raise Broken('%s %d: node size %d' % (chunk.decode(), i, size))
        name = bytes(b[p + 4:p + 84]).split(b'\0')[0].decode('latin1')
        self.nodes.append(struct.unpack_from('<ii', b, p + 84) + (chunk, name))
        self.tracks(b, p + 96, p + size, OF_NODE, '%s %r' % (chunk.decode(), name))
        return p + size

    def items(self, chunk, least):
        """(number, bytes, start, end) of every item of a chunk whose items begin with their size"""
        b, p, i = self.ch.get(chunk, b''), 0, 0
        while p < len(b):
            size = struct.unpack_from('<I', b, p)[0]
            if size < least or p + size > len(b):
                raise Broken('%s %d: size %d' % (chunk.decode(), i, size))
            yield i, b, p, p + size
            p, i = p + size, i + 1

    # ---- chunks
    def chunks(self):
        d, p, self.ch = self.d, 4, {}
        if d[:4] != b'MDLX':
            raise Broken('not an MDX file')
        last = 'the start'
        while p < len(d):
            if p + 8 > len(d):
                raise Broken('%d stray bytes at the end' % (len(d) - p))
            tag, n = d[p:p + 4], struct.unpack_from('<I', d, p + 4)[0]
            if tag not in CHUNKS:
                raise Broken('%r after %s: no such chunk (a size before it is wrong)' % (tag, last))
            if p + 8 + n > len(d):
                raise Broken('chunk %s ends past the file' % tag.decode())
            if tag in self.ch:
                self.say('chunk %s twice' % tag.decode())
            self.ch[tag], last = memoryview(d)[p + 8:p + 8 + n], tag.decode()
            p += 8 + n
        for tag, size in ((b'GLBS', 4), (b'TEXS', 268), (b'SEQS', 132), (b'PIVT', 12)):
            if len(self.ch.get(tag, b'')) % size:
                raise Broken('chunk %s: %d bytes' % (tag.decode(), len(self.ch[tag])))
        self.loops = len(self.ch.get(b'GLBS', b'')) // 4
        self.textures = len(self.ch.get(b'TEXS', b'')) // 268

    def surfaces(self):
        """texture animations, materials, geosets, geoset animations"""
        self.anims = 0
        for i, b, p, end in self.items(b'TXAN', 4):
            self.tracks(b, p + 4, end, OF[b'TXAN'], 'texture animation %d' % i)
            self.anims = i + 1
        self.materials = 0
        for i, b, p, end in self.items(b'MTLS', 20):
            if bytes(b[p + 12:p + 16]) != b'LAYS':
                raise Broken('material %d has no layers' % i)
            q = p + 20
            for k in range(struct.unpack_from('<I', b, p + 16)[0]):
                size, blend, shade, tex, anim = struct.unpack_from('<IIIii', b, q)
                if size < 28 or q + size > end:
                    raise Broken('material %d layer %d: size %d' % (i, k, size))
                if not 0 <= tex < self.textures:
                    self.say('material %d uses texture %d of %d' % (i, tex, self.textures))
                if anim != -1 and not 0 <= anim < self.anims:
                    self.say('material %d uses texture animation %d of %d' % (i, anim, self.anims))
                self.tracks(b, q + 28, q + size, OF[b'MTLS'], 'material %d layer %d' % (i, k))
                q += size
            if q != end:
                raise Broken('material %d: its sizes do not add up' % i)
            self.materials = i + 1
        self.hangs = []                                                  # the nodes every geoset hangs on
        for i, b, p, end in self.items(b'GEOS', 4):
            a, q = {}, p + 4
            for tag, w in GEO:
                if bytes(b[q:q + 4]) != tag:
                    raise Broken('geoset %d: %r instead of %s' % (i, bytes(b[q:q + 4]), tag.decode()))
                n = struct.unpack_from('<I', b, q + 4)[0]
                a[tag] = (n, bytes(b[q + 8:q + 8 + n * w]))
                q += 8 + n * w
            material = struct.unpack_from('<I', b, q)[0]
            q += 44 + 28 * struct.unpack_from('<I', b, q + 40)[0]
            if bytes(b[q:q + 4]) != b'UVAS':
                raise Broken('geoset %d has no texture points' % i)
            sets, q = struct.unpack_from('<I', b, q + 4)[0], q + 8
            nv = a[b'VRTX'][0]
            for _ in range(sets):
                n = struct.unpack_from('<I', b, q + 4)[0]
                if bytes(b[q:q + 4]) != b'UVBS' or n != nv:
                    raise Broken('geoset %d: %d texture points for %d vertices' % (i, n, nv))
                q += 8 + 8 * n
            if q != end:
                raise Broken('geoset %d: its sizes do not add up' % i)
            corners = struct.unpack('<%dH' % a[b'PVTX'][0], a[b'PVTX'][1])
            groups = struct.unpack('<%dI' % a[b'MTGC'][0], a[b'MTGC'][1])
            if a[b'NRMS'][0] != nv or a[b'GNDX'][0] != nv:
                self.say('geoset %d: %d vertices, %d normals, %d vertex groups' % (i, nv, a[b'NRMS'][0], a[b'GNDX'][0]))
            if corners and max(corners) >= nv:
                self.say('geoset %d: a face on vertex %d of %d' % (i, max(corners), nv))
            if len(corners) % 3 or sum(struct.unpack('<%dI' % a[b'PCNT'][0], a[b'PCNT'][1])) != len(corners):
                self.say('geoset %d: its faces do not add up' % i)
            if nv and max(a[b'GNDX'][1]) >= len(groups):
                self.say('geoset %d: vertex group %d of %d (bone weights not converted?)' % (i, max(a[b'GNDX'][1]), len(groups)))
            if sum(groups) != a[b'MATS'][0]:
                self.say('geoset %d: its groups name %d bones, the list has %d' % (i, sum(groups), a[b'MATS'][0]))
            if material >= self.materials:
                self.say('geoset %d uses material %d of %d' % (i, material, self.materials))
            self.hangs.append(set(struct.unpack('<%dI' % a[b'MATS'][0], a[b'MATS'][1])))
        self.fades = 0
        for i, b, p, end in self.items(b'GEOA', 28):
            g = struct.unpack_from('<i', b, p + 24)[0]
            if g != -1 and not 0 <= g < len(self.hangs):
                self.say('geoset animation %d is for geoset %d of %d' % (i, g, len(self.hangs)))
            self.tracks(b, p + 28, end, OF[b'GEOA'], 'geoset animation %d' % i)
            self.fades = i + 1

    def skeleton(self):
        for chunk in (b'LITE', b'ATCH', b'PREM', b'PRE2', b'RIBB'):
            for i, b, p, end in self.items(chunk, 100):
                q = self.node(b, p + 4, end, chunk, i)
                here = '%s %d' % (chunk.decode(), i)
                if q + _ITEM_FIXED[chunk] > end:
                    raise Broken('%s is too short' % here)
                if chunk == b'PRE2' and not 0 <= struct.unpack_from('<i', b, q + 159)[0] < self.textures:
                    self.say('%s uses texture %d of %d' % (here, struct.unpack_from('<i', b, q + 159)[0], self.textures))
                if chunk == b'RIBB' and not 0 <= struct.unpack_from('<i', b, q + 44)[0] < self.materials:
                    self.say('%s uses material %d of %d' % (here, struct.unpack_from('<i', b, q + 44)[0], self.materials))
                self.tracks(b, q + _ITEM_FIXED[chunk], end, OF[chunk], here)
        for chunk in (b'BONE', b'HELP', b'EVTS', b'CLID'):
            b, p, i = self.ch.get(chunk, b''), 0, 0
            while p < len(b):
                p = self.node(b, p, len(b), chunk, i)
                if chunk == b'BONE':
                    fade = struct.unpack_from('<i', b, p + 4)[0]
                    if fade != -1 and not 0 <= fade < self.fades:
                        self.say('bone %d uses geoset animation %d of %d' % (i, fade, self.fades))
                    p += 8
                elif chunk == b'EVTS':
                    if bytes(b[p:p + 4]) != b'KEVT':
                        raise Broken('event %d has no frames' % i)
                    n, loop = struct.unpack_from('<Ii', b, p + 4)
                    if loop != -1 and not 0 <= loop < self.loops:
                        self.say('event %d runs on global sequence %d of %d' % (i, loop, self.loops))
                    p += 12 + 4 * n
                elif chunk == b'CLID':
                    kind = struct.unpack_from('<I', b, p)[0]
                    if kind > 3:
                        raise Broken('collision shape %d is of kind %d' % (i, kind))
                    p += 4 + (12 if kind == 2 else 24) + (4 if kind in (2, 3) else 0)
                if p > len(b):
                    raise Broken('%s %d is too short' % (chunk.decode(), i))
                i += 1
        for i, b, p, end in self.items(b'CAMS', 120):
            self.tracks(b, p + 120, end, OF[b'CAMS'], 'camera %d' % i)

    def family(self):
        n, parent = len(self.nodes), {x[0]: x[1] for x in self.nodes}
        if sorted(x[0] for x in self.nodes) != list(range(n)):
            self.say('the %d nodes are not numbered 0 to %d' % (n, n - 1))
        for me, up, chunk, name in self.nodes:
            if up != -1 and up not in parent:
                self.say('%s %r hangs under node %d, which does not exist' % (chunk.decode(), name, up))
        for me in parent:
            at, steps = me, 0
            while parent.get(at, -1) != -1 and steps <= n:
                at, steps = parent[at], steps + 1
            if steps > n:
                self.say('node %d is its own ancestor' % me)
                break
        if len(self.ch.get(b'PIVT', b'')) // 12 < n:
            self.say('%d pivots for %d nodes' % (len(self.ch.get(b'PIVT', b'')) // 12, n))
        for i, bones in enumerate(self.hangs):
            gone = sorted(m for m in bones if m not in parent)
            if gone:
                self.say('geoset %d hangs on node %d of %d' % (i, gone[0], n))


def problems(data):
    m = _Model(data)
    try:
        m.chunks()
        m.surfaces()
        m.skeleton()
        m.family()
    except Broken as e:
        m.out.append('broken file: %s' % e)
    except struct.error as e:
        m.out.append('broken file: cut short (%s)' % e)
    return m.out


def too_long(data):
    """only for a finished map: tight.py cuts long meshes when it packs one, so the builds before it may have them"""
    import mdxlong
    n = mdxlong.longest(data)
    return ['a mesh of %d corners: the game draws one that long with the corners of another (mdxlong.py)' % n] if n > mdxlong.MOST else []


def main(paths):
    """python -I mdxstrict.py <map.w3x> ...: every model of finished maps"""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), '_aiw_src', 'tools'))
    from mpq import MPQ
    known, bad = {}, 0
    for path in paths:
        m, n = MPQ(path), 0
        for name in m.read('(listfile)').decode('latin1').splitlines():
            if name.lower().endswith('.mdx'):
                d = m.read(name)
                n += 1
                if d not in known:
                    known[d] = problems(d) + too_long(d)
                for p in known[d]:
                    bad += 1
                    print('%s: %s: %s' % (os.path.basename(path), name, p))
        print('%-32s %d models' % (os.path.basename(path), n))
    print('models that do not hold together: %d' % bad if bad else 'every model holds together')
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
