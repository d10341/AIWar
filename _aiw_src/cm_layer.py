"""The "AI Commander" layer: what turned MapGen's maps (backup_original) into the maps AIW is built on
(backup_before_aiw). It was made outside this repo, so it is kept here as a recorded patch:

  * war3map.j: 18 edits (AI Commander CM_/CH_/Nav_, Vault Key on the ground, help text), each found by its
    surrounding lines; the Nav_Rows path table differs per map (cm_layer/nav/)
  * war3map.w3u / .w3a / .w3t: the object records it changed, stored whole (cm_layer/objects.json)
  * (4)TestSandbox.w3x got only the hero edits and their records (cm_layer/sandbox_script.json, sandbox_objects.json)
  * the layer also carried a Jan-xi and a Mor'Ladim rework; both were taken out when MapGen rebuilt those heroes
    (2026-12-09: janxi.py, morladim.py), which leaves the sandbox part with object records only.  'make' and
    'make-sandbox' would record them again from the old backups.

usage: python -I cm_layer.py make                       record the layer from backup_original -> backup_before_aiw
       python -I cm_layer.py make-sandbox <ref.w3x>     record the Test Sandbox part (heroes only) from a reference sandbox
       python -I cm_layer.py apply <src.w3x> <dst.w3x>  add the layer to a map MapGen built
       python -I cm_layer.py check                      apply to every backup_original map, compare with backup_before_aiw
"""
import glob, hashlib, json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
from mpq import MPQ
import mpqwrite

ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, 'cm_layer')
OBJ_FILES = (('war3map.w3u', False), ('war3map.w3a', True), ('war3map.w3t', False))
NAV = '@@NAVROWS@@'


# ---------------------------------------------------------------- war3map.j

def _split(j):
    nl = '\r\n' if '\r\n' in j else '\n'
    return j.split(nl), nl


def _find(lines, before, old, after):
    pat = before + old + after
    hits = [i for i in range(len(lines) - len(pat) + 1) if lines[i:i + len(pat)] == pat]
    return hits


def make_hunks(pairs):
    """pairs = [(original script, layered script)] of every map -> edits with surrounding lines that are the
    same in every map and pick out one place in each"""
    import difflib
    maps = []
    for ja, jb in pairs:
        a, _ = _split(ja)
        b, _ = _split(jb)
        ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != 'equal']
        maps.append((a, b, ops))
    a0, b0, ops0 = maps[0]
    out = []
    for k, (t, i1, i2, j1, j2) in enumerate(ops0):
        old, new = a0[i1:i2], b0[j1:j2]
        found = None
        for total in range(0, 13):
            for nb in range(total + 1):
                na = total - nb
                ctx = set()
                ok = True
                for a, b, ops in maps:
                    _, m1, m2, n1, n2 = ops[k]
                    assert a[m1:m2] == old and b[n1:n2] == new, 'edit %d differs between maps' % k
                    before, after = tuple(a[max(0, m1 - nb):m1]), tuple(a[m2:m2 + na])
                    ctx.add((before, after))
                    if len(ctx) > 1 or len(_find(a, list(before), a[m1:m2], list(after))) != 1:
                        ok = False
                        break
                if ok:
                    found = ctx.pop()
                    break
            if found:
                break
        assert found, 'no common context for edit %d' % k
        out.append({'before': list(found[0]), 'old': old, 'new': new, 'after': list(found[1])})
    return out


def apply_script(j, hunks, nav_rows):
    lines, nl = _split(j)
    # every edit is located in the untouched script first (their surrounding lines may overlap), then applied bottom-up
    spots = []
    for k, h in enumerate(hunks):
        hits = _find(lines, h['before'], h['old'], h['after'])
        if len(hits) != 1:
            raise SystemExit('cm_layer: script edit %d does not fit this map (%d matches): %r' % (k, len(hits), (h['before'] + h['old'])[-1:]))
        spots.append((hits[0] + len(h['before']), h))
    spots.sort(key=lambda s: s[0])
    for (i, h), (i2, _) in zip(spots, spots[1:]):
        assert i + len(h['old']) <= i2, 'cm_layer: script edits overlap'
    for i, h in reversed(spots):
        new = []
        for line in h['new']:
            new.extend(nav_rows if line == NAV else [line])
        lines[i:i + len(h['old'])] = new
    return nl.join(lines)


# ---------------------------------------------------------------- object data (w3u / w3t plain, w3a leveled)

def obj_records(d, leveled):
    """[(table, id, raw bytes)] for both tables, plus the header"""
    pos = 4
    out = []
    for table in range(2):
        n = struct.unpack_from('<I', d, pos)[0]
        pos += 4
        for _ in range(n):
            start = pos
            orig, new = d[pos:pos + 4], d[pos + 4:pos + 8]
            nm = struct.unpack_from('<I', d, pos + 8)[0]
            pos += 12
            for _ in range(nm):
                t = struct.unpack_from('<I', d, pos + 4)[0]
                pos += 16 if leveled else 8
                pos = d.index(b'\0', pos) + 1 if t == 3 else pos + 4
                pos += 4
            oid = (new if new != b'\0\0\0\0' else orig).decode('latin-1')
            out.append((table, oid, d[start:pos]))
    assert pos == len(d), 'object data not fully read'
    return d[:4], out


def obj_write(head, recs):
    b = head
    for table in range(2):
        rs = [r for r in recs if r[0] == table]
        b += struct.pack('<I', len(rs)) + b''.join(r[2] for r in rs)
    return b


def _fields(raw, leveled):
    """one record -> (its 8 id bytes, [(field key, field bytes)]); key = 'fid' or 'fid|level|data' (w3a)"""
    nm = struct.unpack_from('<I', raw, 8)[0]
    pos = 12
    out = []
    for _ in range(nm):
        start = pos
        fid = raw[pos:pos + 4].decode('latin-1')
        t = struct.unpack_from('<I', raw, pos + 4)[0]
        key = fid
        if leveled:
            lv, dp = struct.unpack_from('<II', raw, pos + 8)
            key = '%s|%d|%d' % (fid, lv, dp)
        pos += 16 if leveled else 8
        pos = raw.index(b'\0', pos) + 1 if t == 3 else pos + 4
        pos += 4
        out.append((key, raw[start:pos]))
    assert pos == len(raw), 'record not fully read'
    return raw[:8], out


def _record(ids, fields):
    return ids + struct.pack('<I', len(fields)) + b''.join(f for _, f in fields)


def make_objects(da, db, leveled):
    _, ra = obj_records(da, leveled)
    _, rb = obj_records(db, leveled)
    old = {(t, i): raw for t, i, raw in ra}
    ids_b = [(t, i) for t, i, _ in rb]
    changes = []
    for k, (t, i, raw) in enumerate(rb):
        if old.get((t, i)) != raw:
            prev = ids_b[k - 1] if k and ids_b[k - 1][0] == t else None
            c = {'table': t, 'id': i, 'raw': raw.hex(), 'after': prev and prev[1],
                 'was': hashlib.sha1(old[(t, i)]).hexdigest() if (t, i) in old else None}
            if (t, i) in old:
                # the same change field by field, for a record MapGen has changed since (then the two are merged)
                _, fo = _fields(old[(t, i)], leveled)
                _, fn = _fields(raw, leveled)
                fo_d, fn_d = dict(fo), dict(fn)
                c['set'] = [[key, f.hex()] for key, f in fn if fo_d.get(key) != f]
                c['unset'] = [key for key, _ in fo if key not in fn_d]
            changes.append(c)
    removed = [[t, i] for t, i, _ in ra if (t, i) not in set(ids_b)]
    return {'changes': changes, 'removed': removed}


def _merge(cur, c, leveled):
    """the layer's field changes on top of MapGen's current record"""
    ids, fields = _fields(cur, leveled)
    gone = set(c['unset'])
    fields = [(key, f) for key, f in fields if key not in gone]
    pos = {key: k for k, (key, _) in enumerate(fields)}
    for key, f in c['set']:
        if key in pos:
            fields[pos[key]] = (key, bytes.fromhex(f))
        else:
            fields.append((key, bytes.fromhex(f)))
    return _record(ids, fields)


def apply_objects(d, patch, leveled, name):
    head, recs = obj_records(d, leveled)
    gone = {tuple(x) for x in patch['removed']}
    recs = [r for r in recs if (r[0], r[1]) not in gone]
    for c in patch['changes']:
        raw = bytes.fromhex(c['raw'])
        key = (c['table'], c['id'])
        idx = [k for k, r in enumerate(recs) if (r[0], r[1]) == key]
        if idx:
            cur = recs[idx[0]][2]
            if c['was'] and hashlib.sha1(cur).hexdigest() != c['was'] and cur != raw:
                if 'set' in c:
                    # MapGen changed this record after the layer was recorded: keep both changes
                    raw = _merge(cur, c, leveled)
                    print('cm_layer: %s %s changed in MapGen too - the layer\'s fields merged into it' % (name, c['id']))
                else:
                    print('cm_layer warning: %s %s was changed in MapGen too - the layer version wins' % (name, c['id']))
            recs[idx[0]] = (c['table'], c['id'], raw)
            continue
        pos = len([r for r in recs if r[0] <= c['table']])     # end of its table
        if c['after']:
            at = [k for k, r in enumerate(recs) if (r[0], r[1]) == (c['table'], c['after'])]
            if at:
                pos = at[0] + 1
        elif c['table'] == 1:
            pos = len([r for r in recs if r[0] == 0])
        else:
            pos = 0
        recs.insert(pos, (c['table'], c['id'], raw))
    return obj_write(head, recs)


# ---------------------------------------------------------------- the layer

def _nav_rows(lines):
    return [l for l in lines if l.lstrip().startswith('set navRow[')]


def make():
    orig = os.path.join(ROOT, 'backup_original')
    base = os.path.join(ROOT, 'backup_before_aiw')
    names = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(base, '(12)*_6v6_AI.w3x')))]
    os.makedirs(os.path.join(DATA, 'nav'), exist_ok=True)
    pairs = []
    for n in names:
        a, b = MPQ(os.path.join(orig, n)), MPQ(os.path.join(base, n))
        jb = b.read('war3map.j').decode('utf-8')
        lines, nl = _split(jb)
        rows = _nav_rows(lines)
        first = lines.index(rows[0])
        assert lines[first:first + len(rows)] == rows, 'nav rows not in one block'
        with open(os.path.join(DATA, 'nav', n[:-4] + '.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(rows) + '\n')
        # the per-map table becomes one marker line, so the edits are the same for every map
        pairs.append((a.read('war3map.j').decode('utf-8'), nl.join(lines[:first] + [NAV] + lines[first + len(rows):])))
        if n == names[0]:
            objs = {f: make_objects(a.read(f), b.read(f), lv) for f, lv in OBJ_FILES}
        else:
            first_map = MPQ(os.path.join(base, names[0]))
            assert all(b.read(f) == first_map.read(f) for f, _ in OBJ_FILES), n + ': objects differ'
    hunks = make_hunks(pairs)
    json.dump(hunks, open(os.path.join(DATA, 'script.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(objs, open(os.path.join(DATA, 'objects.json'), 'w', encoding='utf-8'), indent=1)
    print('cm_layer: %d script edits, %s object records, nav rows for %d maps' % (
        len(hunks), {f: len(objs[f]['changes']) for f, _ in OBJ_FILES}, len(names)))


SANDBOX = '(4)TestSandbox.w3x'


def make_sandbox(ref):
    """the Test Sandbox only got the hero part (Jan-xi, Mor'Ladim) and its object records:
    ref = the sandbox as committed (git show "HEAD:(4)TestSandbox.w3x" > file)"""
    a, b = MPQ(os.path.join(ROOT, 'backup_original', SANDBOX)), MPQ(ref)
    hunks = make_hunks([(a.read('war3map.j').decode('utf-8'), b.read('war3map.j').decode('utf-8'))])
    json.dump(hunks, open(os.path.join(DATA, 'sandbox_script.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    objs = {f: make_objects(a.read(f), b.read(f), lv) for f, lv in OBJ_FILES}
    json.dump(objs, open(os.path.join(DATA, 'sandbox_objects.json'), 'w', encoding='utf-8'), indent=1)
    got = layered(a, SANDBOX)
    diff = [f for f, d in got.items() if b.read(f) != d]
    print('cm_layer sandbox: %d script edits, %s' % (len(hunks), 'OK' if not diff else 'DIFF ' + ', '.join(diff)))


def layered(m, name):
    """{file: bytes} the layer replaces in map m (an MPQ); name = map file name, for its nav rows"""
    sandbox = os.path.basename(name) == SANDBOX
    hunks = json.load(open(os.path.join(DATA, 'sandbox_script.json' if sandbox else 'script.json'), encoding='utf-8'))
    objs = json.load(open(os.path.join(DATA, 'sandbox_objects.json' if sandbox else 'objects.json'), encoding='utf-8'))
    nav = os.path.join(DATA, 'nav', os.path.basename(name)[:-4] + '.txt')
    if not sandbox and not os.path.exists(nav):
        raise SystemExit('cm_layer: no Nav_Rows path table for ' + os.path.basename(name))
    rows = [] if sandbox else open(nav, encoding='utf-8').read().splitlines()
    out = {'war3map.j': apply_script(m.read('war3map.j').decode('utf-8'), hunks, rows).encode('utf-8')}
    for f, lv in OBJ_FILES:
        out[f] = apply_objects(m.read(f), objs[f], lv, f)
    return out


def apply(src, dst):
    return mpqwrite.build(src, dst, layered(MPQ(src), dst))


def check():
    bad = 0
    for p in sorted(glob.glob(os.path.join(ROOT, 'backup_original', '(12)*_6v6_AI.w3x'))):
        n = os.path.basename(p)
        got = layered(MPQ(p), n)
        want = MPQ(os.path.join(ROOT, 'backup_before_aiw', n))
        diff = [f for f, d in got.items() if want.read(f) != d]
        bad += bool(diff)
        print('%-34s %s' % (n, 'OK' if not diff else 'DIFF ' + ', '.join(diff)))
    print('failed:', bad)
    return bad


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'make':
        make()
    elif cmd == 'make-sandbox' and len(sys.argv) == 3:
        make_sandbox(sys.argv[2])
    elif cmd == 'apply' and len(sys.argv) == 4:
        print(apply(sys.argv[2], sys.argv[3]))
    elif cmd == 'check':
        sys.exit(1 if check() else 0)
    else:
        sys.exit(__doc__)
