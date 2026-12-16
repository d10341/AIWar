"""DM: one damage dispatcher per damage event instead of some 40 damage triggers (2026-12-16).

Every hero module and layer (MapGen and the AIW layers alike) registered its own trigger for
EVENT_PLAYER_UNIT_DAMAGING / EVENT_PLAYER_UNIT_DAMAGED on any unit, each with an ACTION, so every hit on the map
(army against army too) started about 40 JASS threads, and most of them only found out that the hit was not theirs.
In a 12-player game with a 300 food ceiling that is the bulk of the script work in a big fight.

merge() runs LAST on the finished war3map.j (patch_map.build for the 12 maps, dm_sandbox.py for the sandbox):
  * it takes those registrations out of the modules' init functions (the trigger is still created, with no event)
    and calls the same functions straight from two triggers, DMG_Damaging and DMG_Damaged, as plain function calls
    from trigger CONDITIONS (no new thread per handler);
  * the order is the order main() registered them in (walked statement by statement: calls and ExecuteFunc run at
    once), which is the order the triggers used to fire in;
  * the calls are split into chunks of CHUNK functions, each chunk the condition of a trigger of its own (created in
    order), so one hit never runs everything in a single thread (operation limit) and a chunk whose thread dies stops
    only itself; the conditions return false (the triggers have no actions);
  * DMG_Init runs at the end of main() (ExecuteFunc: a thread of its own), when every module has started, and no
    damage can happen before that.
A handler is left as it was (its own trigger and action) when it could not be moved safely: it, or a function it
calls, sleeps (TriggerSleepAction / PolledWait...) or reads its own trigger (GetTriggeringTrigger); its trigger
variable is used for anything else; the registration is not the plain two-line form at the top level of a function
reached from main(); or the handler is written after main().  Those are printed by merge() (report).
"""
import re

CHUNK = 6
EVENTS = ('EVENT_PLAYER_UNIT_DAMAGING', 'EVENT_PLAYER_UNIT_DAMAGED')
NAMES = {'EVENT_PLAYER_UNIT_DAMAGING': 'DMG_Damaging', 'EVENT_PLAYER_UNIT_DAMAGED': 'DMG_Damaged'}
# natives that do not belong in a condition, or that would see the dispatcher's trigger instead of the handler's own
BAD = ('TriggerSleepAction', 'PolledWait', 'TriggerWaitOnSleeps', 'TriggerWaitForSound', 'GetTriggeringTrigger',
       'SyncSelections', 'TriggerSyncReady', 'TriggerSyncStart', 'GetTriggerExecCount', 'GetTriggerEvalCount')

FUNC_RE = re.compile(r'\nfunction (\w+) takes.*?\nendfunction', re.S)
REG_RE = re.compile(r'\n([ \t]*)call (TriggerRegister\w+)\((\w+),\s*(EVENT_PLAYER_UNIT_DAMAG\w+)\)[ \t]*\n'
                    r'[ \t]*call TriggerAddAction\(\3,\s*function (\w+)\)[ \t]*(?=\n)')
TOK_RE = re.compile(r'ExecuteFunc\("(\w+)"\)|TimerStart\([^\n]*?function (\w+)\)|\b(\w+)\(')


def _functions(j):
    return {m.group(1): (m.start(), m.end(), m.group(0)) for m in FUNC_RE.finditer(j)}


def _reach(fs, f, acc):
    """functions f calls directly (not through ExecuteFunc or timers: those are threads of their own)"""
    if f in acc or f not in fs:
        return
    acc.add(f)
    body = fs[f][2].split('\n', 2)[2] if fs[f][2].count('\n') > 1 else ''
    for m in re.finditer(r'\b(\w+)\(', body):
        if m.group(1) in fs:
            _reach(fs, m.group(1), acc)


def _order(fs):
    """(init function, event, handler) in the order main() registers them"""
    out, seen = [], set()

    def walk(f):
        if f in seen or f not in fs:
            return
        seen.add(f)
        body = fs[f][2]
        items = [(m.start(), 0, (m.group(4), m.group(5))) for m in REG_RE.finditer(body)]
        head = body.find('\n')
        for m in TOK_RE.finditer(body):
            if m.group(1):
                items.append((m.start(), 1, m.group(1)))
            elif m.group(3) and m.group(3) in fs and m.start() > head:
                items.append((m.start(), 1, m.group(3)))
            # a timer callback runs later, not now
        for pos, kind, it in sorted(items, key=lambda x: (x[0], x[1])):
            if kind == 0:
                out.append((f, it[0], it[1]))
            else:
                walk(it)
    walk('main')
    return out


def merge(j, report=None):
    """j: the finished war3map.j.  Returns (new j, number of handlers moved into the dispatchers).
    report: a list that gets one line per handler left alone (and why)."""
    nl = '\r\n' if '\r\n' in j else '\n'
    j = j.replace('\r\n', '\n')
    if report is None:
        report = []
    if '\nfunction DMG_Init takes' in j:
        report.append('already merged')
        return j.replace('\n', nl), 0
    fs = _functions(j)
    assert 'main' in fs, 'no main()'
    main_start = fs['main'][0]
    order = _order(fs)
    in_order = {(f, h) for f, ev, h in order}
    keep = []                                        # (init, event, handler, block text, replacement)
    for f, (s, e, body) in fs.items():
        for m in REG_RE.finditer(body):
            ind, how, t, ev, h = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
            why = None
            if ev not in EVENTS:
                why = 'event %s' % ev
            elif how != 'TriggerRegisterAnyUnitEventBJ':
                why = 'registered with %s' % how
            elif ind != '    ':
                why = 'registration inside a block'
            elif (f, h) not in in_order:
                why = 'not registered by main() at start'
            elif h not in fs or fs[h][0] > main_start:
                why = 'handler written after main()'
            elif not fs[h][2].startswith('\nfunction %s takes nothing returns nothing' % h):
                why = 'handler takes arguments or returns a value'
            else:
                # the trigger variable: from its creation to its next creation, only the two lines may use it
                before = body[:m.start()]
                c0 = max(before.rfind('set %s = CreateTrigger()' % t), before.rfind('local trigger %s = CreateTrigger()' % t))
                c1 = body.find('set %s = CreateTrigger()' % t, m.end())
                seg = body[c0 if c0 >= 0 else 0: c1 if c1 >= 0 else len(body)].replace(m.group(0), '\n')
                for line in seg.split('\n'):
                    if re.search(r'\b%s\b' % re.escape(t), line) and 'CreateTrigger()' not in line \
                            and line.strip() != 'set %s = null' % t and line.strip() != 'local trigger %s' % t:
                        why = 'its trigger %s is also used: %s' % (t, line.strip())
                        break
                if why is None:
                    acc = set()
                    _reach(fs, h, acc)
                    bad = sorted({w for g in acc for w in BAD if re.search(r'\b%s\b' % w, fs[g][2])})
                    if bad:
                        why = 'it (or what it calls) uses %s' % ', '.join(bad)
            if why:
                report.append('%s (%s, %s): left alone - %s' % (h, f, ev, why))
                continue
            keep.append((f, ev, h, m.group(0), '\n%s// %s is called by %s (dm_data.py)' % (ind, h, NAMES[ev])))
    if not keep:
        return j.replace('\n', nl), 0
    moved = {(f, h) for f, ev, h, blk, rep in keep}
    # take the registrations out
    for f, ev, h, blk, rep in keep:
        assert j.count(blk) == 1, ('registration not unique', h)
        j = j.replace(blk, rep, 1)
    # the dispatchers: plain calls in main()'s order, CHUNK per condition
    code = ['//===========================================================================',
            '//  DMG: the damage dispatchers (dm_data.py, added last by the build). A few triggers with conditions call',
            '//  what used to be %d triggers with actions of their own (a new thread each per hit), in the same order.' % len(keep),
            '//===========================================================================']
    init = ['function DMG_Init takes nothing returns nothing', '    local trigger t']
    for ev in EVENTS:
        hs = [h for f, e, h in order if e == ev and (f, h) in moved]
        for k, ch in enumerate([hs[i:i + CHUNK] for i in range(0, len(hs), CHUNK)]):
            # one trigger per chunk, created in order: a chunk whose thread dies (operation limit) stops only itself
            name = '%s%d' % (NAMES[ev], k + 1)
            code.append('function %s takes nothing returns boolean' % name)
            code += ['    call %s()' % h for h in ch]
            code += ['    return false', 'endfunction', '']
            init += ['    set t = CreateTrigger()', '    call TriggerRegisterAnyUnitEventBJ(t, %s)' % ev,
                     '    call TriggerAddCondition(t, Condition(function %s))' % name]
    init += ['    set t = null', 'endfunction', '']
    block = '\n'.join(code + init)
    anchor = '\nfunction main takes nothing returns nothing\n'
    assert j.count(anchor) == 1, 'main() anchor'
    j = j.replace(anchor, '\n' + block + anchor, 1)
    # start them at the end of main()
    ms = j.find(anchor)
    me = j.find('\nendfunction', ms + len(anchor))
    assert me > ms
    j = j[:me] + '\n    call ExecuteFunc("DMG_Init")' + j[me:]
    return j.replace('\n', nl), len(keep)


if __name__ == '__main__':
    import sys
    src = open(sys.argv[1], encoding='utf-8').read()
    rep = []
    out, n = merge(src, rep)
    print('%d damage handlers moved into the dispatchers' % n)
    for r in rep:
        print('  ' + r)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w', encoding='utf-8', newline='').write(out)
