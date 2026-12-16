"""Trial items below the top tier call their trial back (2026-12-16).

The user: the items a racial hero's trial leaves - if not the top tier yet, using one makes it disappear and runs the
trial again for a new item, so no hero ends up with two trial items.  The user's picks:
  * every hero with the 7-tier food trial: Azshara, Nazgrim, Zarah'Shar, Lich King, Elune, Magni, Drakuru (here) and
    Varian (_aiw_src/vw_code.j, the same functions written out by hand, VW_Rr*);
  * only once the owner's food stands at a higher tier than the item (else a message, and the item stays);
  * the new item goes straight into the hero's bag (at his feet when it is full, when he rises if he is dead);
  * a computer's hero calls its trial back on its own: with most of its life and no enemy near.
The hero is not changed again (no second ceremony); if he falls, the boss withdraws and comes back when he rises, as on
the first trial.  The top tier's item (VII) has no Use.

A module uses it in four places:
  RR_USE = 'A9Tn'; NEW_ABILITIES = [trialrerun.ability(RR_USE, family), ...]   the Use button of items I-VI
  w3t_entries(): return trialrerun.usable(out, ITEMS, TIERS, RR_USE, boss, hero)   the Use and its line in the tooltip
  jass(): trialrerun.patch(JASS, **RR)    the P_Rr* functions (before P_OnBossDeath) and their hooks: the boss's death,
                                          the hero's second, the init, P_TestItem for the sandbox
  testmap.py: the button "Trial items: tier I + trial won"
"""
import re

FLAG, PEND = 90, 91              # hero keys in the module's hashtable: a called-back trial runs / the item he gets on rising
AI_LIFE, AI_FOES = 0.8, 900.0    # a computer's hero calls its trial back with this share of its life, no enemy this near
USE_CD = 3.0                     # the Use button's cooldown (a refused use costs nothing else)
PREFIXES = ('AZ', 'NZ', 'ZR', 'LK', 'EL', 'MG', 'DK')   # the modules that call patch() - the sandbox button calls them all


def ability(aid, family):
    """the Use button of items I-VI: Potion of Speed at +0 for 0.01 s, like the Sigil of Origin's (guardians.py)"""
    return (aid, 'AIsp', '%s: call the trial back' % family, 1,
            {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': USE_CD})


def use_text(boss, hero, food):
    return ('|cffffcc00Use (%d food or more):|r this item is gone and %s comes back to test %s at the new tier. Win '
            'and the item of that tier goes straight into the bag.' % (food, boss, hero))


def usable(records, items, tiers, aid, boss, hero):
    """a module's w3t records ('ckng', id, fields): items I-VI get the Use (iabi, iusa) and its line in the tooltip"""
    ids = [it[0] for it in items]
    assert len(ids) == len(tiers) == 7, (len(ids), len(tiers))
    out, done = [], 0
    for base, iid, fields in records:
        if iid in ids[:-1]:
            line = use_text(boss, hero, tiers[ids.index(iid) + 1][0])
            new = []
            for f in fields:
                if f[0] == 'iabi':
                    assert f[2] == '', f
                    f = ('iabi', 3, aid)
                elif f[0] == 'iusa':
                    f = ('iusa', 0, 1)
                elif f[0] in ('utub', 'ides'):
                    f = (f[0], f[1], f[2] + '|n' + line)
                new.append(f)
            assert sum(1 for f in new if f[0] in ('iabi', 'iusa', 'utub', 'ides')) == 4, iid
            fields, done = new, done + 1
        out.append((base, iid, fields))
    assert done == 6, done
    return out


CODE = r'''//---------------------------------------------------------------- trial items I-VI call the trial back (trialrerun.py)
// Use - or a computer's hero on its own - once the owner's food stands at a higher tier than the item: the item is gone
// and {BOSS} comes back at the new tier; the item of that tier goes into the hero's bag, with no second ceremony.
// Hero keys: {FLAG} a called-back trial runs, {PEND} the item he gets when he rises.
function {P}_RrTier takes player p returns integer
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer t = 0
    local integer i = 1
    loop
        exitwhen i >= {NT}
        if food >= {P}_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    return t
endfunction

// the tier of a trial item below the top one, else -1
function {P}_RrRank takes integer id returns integer
    local integer i = 0
    loop
        exitwhen i >= {NI1}
        if {P}_IId[i] == id then
            return i
        endif
        set i = i + 1
    endloop
    return -1
endfunction

// "" when hero h may call the trial back with an item of tier t, else why not
function {P}_RrWhy takes unit h, integer t returns string
    local player p = GetOwningPlayer(h)
    local integer st = LoadInteger({P}_HT, GetHandleId(h), {SK})
    local string why = ""
    if not {ISHERO}(h) or IsUnitIllusion(h) then
        set why = "Only {HERO} can call {BOSS} back with it."
    elseif st == 0 then
        set why = "{BOSS} has not been beaten yet."
    elseif st != 2 then
        set why = "Not now: the trial is still under way."
    elseif {P}_RrTier(p) <= t then
        set why = "{BOSS} comes back at the next food tier: " + I2S({P}_TFood[t + 1]) + " food (now " + I2S(GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)) + ")."
    endif
    set p = null
    return why
endfunction

function {P}_RrGive takes unit h, integer id returns nothing
    call UnitAddItem(h, CreateItem(id, GetUnitX(h), GetUnitY(h)))
endfunction

// a computer's hero calls its trial back only with most of its life and no enemy near
function {P}_RrSafe takes unit h returns boolean
    local group g
    local unit u
    local boolean ok = GetWidgetLife(h) >= {LIFE} * GetUnitState(h, UNIT_STATE_MAX_LIFE) and not IsUnitPaused(h)
    if ok then
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), {FOES}, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null or not ok
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                set ok = false
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set u = null
    return ok
endfunction

// the item goes and the trial comes back
function {P}_RrCall takes unit h, item it returns nothing
    call RemoveItem(it)
    call SaveBoolean({P}_HT, GetHandleId(h), {FLAG}, true)
    call {START}
endfunction

function {P}_RrOnUse takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    local integer t = {P}_RrRank(GetItemTypeId(it))
    local string why
    if t >= 0 then
        set why = {P}_RrWhy(u, t)
        if why != "" then
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffffcc00" + why + "|r")
        elseif GetPlayerController(GetOwningPlayer(u)) != MAP_CONTROL_COMPUTER or {P}_RrSafe(u) then
            call {P}_RrCall(u, it)
        endif
    endif
    set u = null
    set it = null
endfunction

// the boss of a called-back trial fell ({P}_OnBossDeath): the trial is done again and the item goes into the bag (at
// his feet when it is full; when he rises if he is dead).  false: it was not a called-back trial
function {P}_RrLoot takes unit h, integer t returns boolean
    local integer k
    if h == null or GetUnitTypeId(h) == 0 then
        return false
    endif
    set k = GetHandleId(h)
    if not LoadBoolean({P}_HT, k, {FLAG}) then
        return false
    endif
    call RemoveSavedBoolean({P}_HT, k, {FLAG})
    call SaveInteger({P}_HT, k, {SK}, 2)
    if GetWidgetLife(h) > 0.405 then
        call {P}_RrGive(h, {P}_IId[t])
    else
        call SaveInteger({P}_HT, k, {PEND}, {P}_IId[t])
    endif
    call Msg("{BOSS} is beaten again: {HERO} (" + GetPlayerName(GetOwningPlayer(h)) + ") takes the |cffffcc00" + {P}_IName[t] + "|r.")
    return true
endfunction

// every second while his trial is done ({P}_Hero): the item he waits for; a computer's hero calls its trial back
function {P}_RrTick takes unit h returns nothing
    local integer k = GetHandleId(h)
    local integer id = LoadInteger({P}_HT, k, {PEND})
    local integer i = 0
    local integer t
    local item it
    if id != 0 then
        call RemoveSavedInteger({P}_HT, k, {PEND})
        call {P}_RrGive(h, id)
    endif
    if GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER then
        loop
            exitwhen i >= bj_MAX_INVENTORY
            set it = UnitItemInSlot(h, i)
            set t = {P}_RrRank(GetItemTypeId(it))
            if t >= 0 and {P}_RrWhy(h, t) == "" then
                if {P}_RrSafe(h) then
                    call {P}_RrCall(h, it)
                endif
                set i = bj_MAX_INVENTORY
            endif
            set i = i + 1
        endloop
    endif
    set it = null
endfunction

'''

TEST = r'''// sandbox (testmap.py, set {P}_TestP first): the heroes the test player has selected (any owner, so a computer's
// hero too) have won the trial and get the item of tier I
function {P}_TestItem takes nothing returns nothing
    local group g = CreateGroup()
    local unit h
    local integer st
    call GroupEnumUnitsSelected(g, {P}_TestP, null)
    loop
        set h = FirstOfGroup(g)
        exitwhen h == null
        call GroupRemoveUnit(g, h)
        if {ISHERO}(h) and not IsUnitIllusion(h) and GetWidgetLife(h) > 0.405 then
            set st = LoadInteger({P}_HT, GetHandleId(h), {SK})
            if st == 0 or st == 3 or st == 5 then
                call SaveInteger({P}_HT, GetHandleId(h), {SK}, 2)
            endif
            call {P}_RrGive(h, {P}_IId[0])
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

'''


def _fill(text, **kw):
    for k, v in kw.items():
        text = text.replace('{%s}' % k, str(v))
    assert '{' not in text and '}' not in text, text[text.find('{') - 40:text.find('{') + 40]
    return text


def _func(s, name):
    """the text of 'function <name> takes ...' up to its endfunction: (start, end)"""
    head = '\nfunction %s takes ' % name
    assert s.count(head) == 1, (name, s.count(head))
    i = s.index(head) + 1
    return i, s.index('\nendfunction\n', i) + len('\nendfunction\n')


def _edit(s, name, pairs):
    i, j = _func(s, name)
    body = s[i:j]
    for old, new in pairs:
        if isinstance(old, str):
            n = body.count(old)
            body = body.replace(old, new)
        else:
            body, n = old.subn(new, body)
        assert n == 1, (name, n, old if isinstance(old, str) else old.pattern)
    return s[:i] + body + s[j:]


def jass(prefix, state_key, is_hero, start, boss, hero, tiers=7, items=7):
    return _fill(CODE, P=prefix, SK=state_key, ISHERO=is_hero, START=start, BOSS=boss, HERO=hero, NT=tiers,
                 NI1=items - 1, FLAG=FLAG, PEND=PEND, LIFE='%.2f' % AI_LIFE, FOES='%.1f' % AI_FOES)


def patch(code, prefix, state_key, is_hero, start, boss, hero, tiers=7, items=7):
    """a module's JASS (its raw text: before its own @...@ are filled, '\\n' line ends) with the P_Rr* functions and
    their hooks.  Every hook must be found exactly once in its function."""
    assert '\r' not in code
    P = prefix
    s = _edit(code, P + '_OnBossDeath', [
        ('    local real y = GetUnitY(e)\n', '    local real y = GetUnitY(e)\n    local boolean again = false\n'),
        ('    call CreateItem(%s_IId[t], x, y)\n' % P,
         '    set again = %s_RrLoot(h, t)\n    if not again then\n        call CreateItem(%s_IId[t], x, y)\n'
         '    endif\n' % (P, P)),
        (re.compile(r'^    call Msg\((.*)\)\n', re.M), r'    if not again then\n        call Msg(\1)\n    endif\n'),
        ('        if GetWidgetLife(h) > 0.405 then\n            call %s_Ceremony(h)\n' % P,
         '        if again then\n            // a called-back trial: no second ceremony (%s_RrLoot)\n'
         '        elseif GetWidgetLife(h) > 0.405 then\n            call %s_Ceremony(h)\n' % (P, P)),
    ])
    s = _edit(s, P + '_Hero', [
        ('        elseif st == 2 then\n', '        elseif st == 2 then\n            call %s_RrTick(h)\n' % P),
        (re.compile(r"(        elseif )(GetUnitTypeId\(h\) == '@HERO@' and GetHeroLevel\(h\) >= 10[^\n]*?)"
                    r"( then\n            call %s_Start\(h, st == 3\)\n)" % P),
         r'\1(st == 3 and LoadBoolean(%s_HT, k, %d)) or (\2)\3' % (P, FLAG)),
    ])
    s = _edit(s, P + '_Init', [
        ('    call TriggerAddAction(t, function %s_OnPick)\n' % P,
         '    call TriggerAddAction(t, function %s_OnPick)\n    set t = CreateTrigger()\n'
         '    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_USE_ITEM)\n'
         '    call TriggerAddAction(t, function %s_RrOnUse)\n' % (P, P)),
    ])
    i, _ = _func(s, P + '_OnBossDeath')
    s = s[:i] + jass(prefix, state_key, is_hero, start, boss, hero, tiers, items) + s[i:]
    i, _ = _func(s, P + '_Init')
    s = s[:i] + _fill(TEST, P=P, SK=state_key, ISHERO=is_hero) + s[i:]
    return s


def test_action():
    """the sandbox button: every module's TestItem for the heroes the test player has selected"""
    return '\n'.join('set %s_TestP = pl\ncall ExecuteFunc("%s_TestItem")' % (p, p) for p in PREFIXES)
