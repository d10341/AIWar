"""PZ: no hold of the script can last for ever (2026-12-20).

Report (2026-12-19): sometimes all heroes of a player stand still with an empty command card (no skill, no order)
and never recover.  On a living unit an empty card means it is paused (PauseUnit / BlzPauseUnitEx) or stunned.
The script holds units in about 40 places (trial ceremonies, the guardians' stuns, Azshara's freeze, Mor'Ladim's
fall, the ice tomb, Hammer's Wrath ...) and each place lifts its own hold later; if that never runs, the unit is
stuck for good.  Facts from the game (TEST P, 2026-12-20):
  * death clears both kinds of pause: a hero paused and killed walks again after ReviveHero;
  * BlzPauseUnitEx counts, but never below 0: lifting a hold that is not on does nothing, so a later hold is not
    cancelled by it;
  * IsUnitPaused sees PauseUnit only, IsUnitType(u, UNIT_TYPE_STUNNED) sees neither.
No code path was found that leaves a hold on (the TEST S game, 20 min with logging, was clean), so this step guards
every hold instead.  merge() runs LAST on the finished war3map.j, after rg_data.merge (patch_map.build for the 12
maps, dm_sandbox.py for the sandbox):
  * every "call BlzPauseUnitEx(u, b)" becomes "call PZ_Ex(u, b, "<function>")" and every "call PauseUnit(u, b)"
    becomes "call PZ_P(u, b, "<function>")": the same native call, plus a list of the holds that are on;
  * lifting a hold removes the unit's hold put on by the same module (the name before the first "_"), else its
    oldest one;
  * PZ_Tick (every 0.5 s, started by the first hold) drops the holds of dead or removed units (death clears them)
    and PauseUnit holds that someone already lifted, and lifts any hold of a player's unit (players 1-24, not the
    neutral bosses and guardians) that is PZ_MAX seconds old.  No hold in the script lasts that long (the longest
    are about 6 s; guardian and Azshara holds that are refreshed count from the first one);
  * such a forced lift tells the unit's owner which function held it and adds a line to
    CustomMapData\\AIWar\\HeldUnits.txt (the last 40), so the code that forgot its hold can be found.
"""
import re

PZ_MAX = 20.0
FUNC_RE = re.compile(r'\nfunction (\w+) takes.*?\nendfunction', re.S)
NATIVES = (('BlzPauseUnitEx', 'PZ_Ex'), ('PauseUnit', 'PZ_P'))
HELPER = r'''
// pz_data.py: the holds (BlzPauseUnitEx / PauseUnit) that are on, so that none can last for ever
function PZ_Drop takes integer i returns nothing
    set PZ_N = PZ_N - 1
    set PZ_U[i] = PZ_U[PZ_N]
    set PZ_E[i] = PZ_E[PZ_N]
    set PZ_T[i] = PZ_T[PZ_N]
    set PZ_S[i] = PZ_S[PZ_N]
    set PZ_U[PZ_N] = null
endfunction

function PZ_Note takes string s returns nothing
    local integer i = 0
    if PZ_LN >= 40 then
        loop
            exitwhen i >= 39
            set PZ_L[i] = PZ_L[i + 1]
            set i = i + 1
        endloop
        set PZ_LN = 39
        set i = 0
    endif
    set PZ_L[PZ_LN] = s
    set PZ_LN = PZ_LN + 1
    call PreloadGenClear()
    call PreloadGenStart()
    loop
        exitwhen i >= PZ_LN
        call Preload(PZ_L[i])
        set i = i + 1
    endloop
    call PreloadGenEnd("AIWar\\HeldUnits.txt")
endfunction

// a hold of a player's unit that is PZ_MAX seconds old: lift it and say who forgot it
function PZ_Free takes integer i returns nothing
    local unit u = PZ_U[i]
    local player p = GetOwningPlayer(u)
    local string s = GetUnitName(u) + " (player " + I2S(GetPlayerId(p) + 1) + ") could not act for " + I2S(R2I(PZ_Now - PZ_T[i])) + " s, held by " + PZ_S[i]
    if PZ_E[i] then
        call BlzPauseUnitEx(u, false)
    else
        call PauseUnit(u, false)
        set s = s + " (PauseUnit)"
    endif
    if PZ_S[i] == "AZ_Freeze" then
        call SetUnitTimeScale(u, 1.0)
    endif
    call PZ_Drop(i)
    call PZ_Note(I2S(R2I(PZ_Now)) + " s: " + s + " - released")
    if GetPlayerController(p) == MAP_CONTROL_USER then
        call DisplayTimedTextToPlayer(p, 0.0, 0.0, 20.0, "|cffff8000AIWar:|r " + s + ". Released; noted in CustomMapData\\AIWar\\HeldUnits.txt")
    endif
    set u = null
    set p = null
endfunction

function PZ_Tick takes nothing returns nothing
    local integer i = PZ_N - 1
    local unit u
    set PZ_Now = PZ_Now + 0.5
    loop
        exitwhen i < 0
        if i < PZ_N then
            set u = PZ_U[i]
            if GetUnitTypeId(u) == 0 or GetWidgetLife(u) <= 0.405 then
                call PZ_Drop(i)
            elseif not PZ_E[i] and not IsUnitPaused(u) then
                call PZ_Drop(i)
            elseif PZ_Now - PZ_T[i] >= @MAX@ and GetPlayerId(GetOwningPlayer(u)) < bj_MAX_PLAYERS then
                call PZ_Free(i)
            endif
        endif
        set i = i - 1
    endloop
    set u = null
endfunction

// "AZ_Freeze" -> "AZ": holds are matched to the module that lifts them
function PZ_Pre takes string s returns string
    local integer i = 1
    local integer n = StringLength(s)
    loop
        exitwhen i >= n
        if SubString(s, i, i + 1) == "_" then
            return SubString(s, 0, i)
        endif
        set i = i + 1
    endloop
    return s
endfunction

function PZ_Set takes unit u, boolean ex, boolean on, string src returns nothing
    local integer i = 0
    local integer best = -1
    local string pre
    if GetUnitTypeId(u) == 0 then
        return
    endif
    if on then
        if PZ_N < 4000 then
            set PZ_U[PZ_N] = u
            set PZ_E[PZ_N] = ex
            set PZ_T[PZ_N] = PZ_Now
            set PZ_S[PZ_N] = src
            set PZ_N = PZ_N + 1
            if PZ_Tm == null then
                set PZ_Tm = CreateTimer()
                call TimerStart(PZ_Tm, 0.5, true, function PZ_Tick)
            endif
        endif
        return
    endif
    set pre = PZ_Pre(src)
    loop
        exitwhen i >= PZ_N
        if PZ_U[i] == u and PZ_E[i] == ex then
            if PZ_Pre(PZ_S[i]) == pre then
                set best = i
                exitwhen true
            endif
            if best < 0 or PZ_T[i] < PZ_T[best] then
                set best = i
            endif
        endif
        set i = i + 1
    endloop
    if best >= 0 then
        call PZ_Drop(best)
    endif
endfunction

function PZ_Ex takes unit u, boolean on, string src returns nothing
    call BlzPauseUnitEx(u, on)
    call PZ_Set(u, true, on, src)
endfunction

function PZ_P takes unit u, boolean on, string src returns nothing
    call PauseUnit(u, on)
    call PZ_Set(u, false, on, src)
endfunction
'''
GLOBALS = '''    unit array PZ_U
    boolean array PZ_E
    real array PZ_T
    string array PZ_S
    integer PZ_N = 0
    real PZ_Now = 0.0
    timer PZ_Tm = null
    string array PZ_L
    integer PZ_LN = 0
'''


def wrap_calls(j, report=None):
    """The pause calls in the functions of j (a script, or a part of one that starts with a new line) become
    PZ_Ex / PZ_P calls. Returns (j, how many)."""
    n = 0
    out = []
    pos = 0
    for m in FUNC_RE.finditer(j):
        body = m.group(0)
        if 'PauseUnit' not in body:
            continue
        name = m.group(1)
        lines = body.split('\n')
        for k, line in enumerate(lines):
            for nat, wrap in NATIVES:
                r = re.match(r'^(\s*)call ' + nat + r'\((.*)\)(\s*)$', line)
                if r:
                    lines[k] = '%scall %s(%s, "%s")%s' % (r.group(1), wrap, r.group(2), name, r.group(3))
                    n += 1
                    break
            else:
                if re.search(r'\b(BlzPauseUnitEx|PauseUnit)\(', line) and report is not None:
                    report.append('%s: "%s" is left as it is' % (name, line.strip()))
        out.append(j[pos:m.start()])
        out.append('\n'.join(lines))
        pos = m.end()
    out.append(j[pos:])
    return ''.join(out), n


def merge(j, report=None):
    """j: the finished war3map.j (str). Returns (j, number of pause calls now guarded)."""
    if 'function PZ_Ex' in j:
        return j, 0
    nl = '\r\n' if '\r\n' in j[:4000] else '\n'
    j, n = wrap_calls(j, report)
    if n == 0:
        return j, 0
    g = re.search(r'^globals[ \t]*\r?\n', j, re.M)
    assert g, 'no globals block'
    j = j[:g.end()] + GLOBALS.replace('\n', nl) + j[g.end():]
    e = re.search(r'^endglobals[ \t]*\r?\n', j, re.M)
    assert e, 'no endglobals'
    j = j[:e.end()] + HELPER.replace('@MAX@', '%.1f' % PZ_MAX).replace('\n', nl) + j[e.end():]
    return j, n


if __name__ == '__main__':
    import sys
    src = open(sys.argv[1], encoding='utf-8').read()
    rep = []
    out, k = merge(src, rep)
    print('%d pause calls guarded' % k)
    for r in rep:
        print('note: ' + r)
    if len(sys.argv) > 2:
        with open(sys.argv[2], 'w', encoding='utf-8', newline='') as fh:
            fh.write(out)
