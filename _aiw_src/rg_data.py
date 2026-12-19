"""RG: one map-wide region for every "a unit enters the map" trigger (2026-12-18).

About 30 hero modules and layers each made a region of their own that covers the whole playable map, to hear every
unit that enters the map: TriggerRegisterEnterRectSimple(t, GetPlayableMapRect()) (the Blizzard.j function makes a
new region each time) or "local region r = CreateRegion()" + RegionAddRect(r, bj_mapInitialPlayableArea).
On the 12 maps (256 x 256, about 950,000 region cells of 32 x 32 each) ground units jumped about and could not be
controlled, workers looped stop / gather, and the ground was blocked from map start on (in-game logs, 2026-12-18):
  * TEST N1-N5 and Q1-Q3: the map data and the rest of the script are fine; Q4: the modules' start-up functions
    alone break it (29 such regions by then), though none of their code touches pathing;
  * TEST R1: Blizzard's plain melee script plus empty map-wide regions (no trigger on them at all): fine with 16,
    broken with 24 and more; 40 triggers on ONE shared map-wide region: fine;
  * TEST R2: the full Great River script after merge(): units walk, workers mine, no jumps.
The sandbox (64 x 64, 1/16 of the cells) has the same modules and was never hit.  The limit is per REGION covering
the map, not per trigger: never give a trigger a map-wide region of its own, use RGN_MapRegion() (or let this step
fold it).

merge() runs LAST on the finished war3map.j, right after dm_data.merge (patch_map.build for the 12 maps,
dm_sandbox.py for the sandbox):
  * it adds RGN_MapRegion(), which makes ONE region over bj_mapInitialPlayableArea the first time it is called;
  * TriggerRegisterEnterRectSimple(t, GetPlayableMapRect() or bj_mapInitialPlayableArea) becomes
    TriggerRegisterEnterRegion(t, RGN_MapRegion(), null), which is the same event (the Blizzard.j function does just
    that, with a region of its own);
  * "local region r = CreateRegion()" + "call RegionAddRect(r, <the playable map>)" becomes
    "local region r = RGN_MapRegion()" when r is used for nothing else than TriggerRegisterEnterRegion (and
    "set r = null").  No handler reads GetTriggeringRegion, so sharing the region changes nothing for them.
Anything else that makes a region is left as it is and reported (report list), and the checks count the regions.
"""
import re

WHOLE = r'(?:GetPlayableMapRect\(\)|bj_mapInitialPlayableArea)'
SIMPLE_RE = re.compile(r'call TriggerRegisterEnterRectSimple\((\w+),\s*' + WHOLE + r'\)')
FUNC_RE = re.compile(r'\nfunction (\w+) takes.*?\nendfunction', re.S)
LOCAL_RE = re.compile(r'local region (\w+) = CreateRegion\(\)')
HELPER = '''
// rg_data.py: the one region over the whole playable map that every "a unit enters the map" trigger shares
function RGN_MapRegion takes nothing returns region
    if RGN_Map == null then
        if bj_mapInitialPlayableArea == null then
            call InitMapRects()
        endif
        set RGN_Map = CreateRegion()
        call RegionAddRect(RGN_Map, bj_mapInitialPlayableArea)
    endif
    return RGN_Map
endfunction
'''


def _fold(name, body, report):
    """The function's own whole-map regions -> the shared one. Returns (body, how many were folded)."""
    n = 0
    for m in list(LOCAL_RE.finditer(body)):
        v = m.group(1)
        ok = True
        adds = 0
        for line in body.split('\n'):
            s = line.strip()
            if not re.search(r'\b%s\b' % v, s):
                continue
            if s == 'local region %s = CreateRegion()' % v or s == 'set %s = null' % v:
                continue
            if re.fullmatch(r'call RegionAddRect\(%s,\s*%s\)' % (v, WHOLE), s):
                adds += 1
                continue
            if re.fullmatch(r'call TriggerRegisterEnterRegion\(\w+,\s*%s,\s*\w+\)' % v, s):
                continue
            ok = False
            if report is not None:
                report.append('%s: region %s is also used in "%s" - left as it is' % (name, v, s))
        if not ok or adds != 1:
            if ok and report is not None:
                report.append('%s: region %s gets %d RegionAddRect - left as it is' % (name, v, adds))
            continue
        body = body.replace('local region %s = CreateRegion()' % v, 'local region %s = RGN_MapRegion()' % v, 1)
        body = re.sub(r'\n[ \t]*call RegionAddRect\(%s,\s*%s\)[ \t]*\r?(?=\n)' % (v, WHOLE), '', body, count=1)
        n += 1
    return body, n


def merge(j, report=None):
    """j: the finished war3map.j (str). Returns (j, number of whole-map regions now shared)."""
    if 'function RGN_MapRegion' in j:
        return j, 0
    j, n = SIMPLE_RE.subn(lambda m: 'call TriggerRegisterEnterRegion(%s, RGN_MapRegion(), null)' % m.group(1), j)
    out = []
    pos = 0
    for m in FUNC_RE.finditer(j):
        if 'CreateRegion()' not in m.group(0):
            continue
        body, k = _fold(m.group(1), m.group(0), report)
        out.append(j[pos:m.start()])
        out.append(body)
        pos = m.end()
        n += k
    out.append(j[pos:])
    j = ''.join(out)
    if n == 0:
        return j, 0
    nl = '\r\n' if '\r\n' in j[:4000] else '\n'
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    assert g, 'no globals block'
    j = j[:g.end()] + '    region RGN_Map = null' + nl + j[g.end():]
    e = re.search(r'^endglobals[ \t]*\r?\n', j, re.M)
    assert e, 'no endglobals'
    j = j[:e.end()] + HELPER.replace('\n', nl) + j[e.end():]
    left = len(re.findall(r'CreateRegion\(\)', j)) - 1
    if left and report is not None:
        report.append('%d other CreateRegion() calls are left in the script' % left)
    return j, n
