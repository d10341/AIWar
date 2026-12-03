"""SS_Bonus: the stat part of a custom (JASS-written) hero spell (2026-12-03, user: every hero's skills except the
custom ones from the spell packs must grow with the stats).

    SS_Bonus(hero, k) = k x the hero's main attribute (STR / AGI / INT, bonuses included); 0 for a non-hero

Rule (same as _aiw_src\\ss_data.py for the Blizzard-based spells): a normal spell adds 1 x main per target and cast,
an ultimate 2 x; a spell that hits many times shares it out over its hits.  The hero modules call it in their JASS;
inject() puts the function right after the globals, so every block below can use it.
"""

JASS = '''
// SS_Bonus: k x the hero's main attribute (statbonus.py) - the stat part of a custom hero spell
function SS_Bonus takes unit u, real k returns real
    local integer pa
    if u == null or not IsUnitType(u, UNIT_TYPE_HERO) then
        return 0.0
    endif
    set pa = BlzGetUnitIntegerField(u, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        return k * I2R(GetHeroStr(u, true))
    elseif pa == 3 then
        return k * I2R(GetHeroAgi(u, true))
    endif
    return k * I2R(GetHeroInt(u, true))
endfunction
'''


def inject(script):
    assert script.count('\nendglobals\n') == 1 and 'function SS_Bonus' not in script
    return script.replace('\nendglobals\n', '\nendglobals\n' + JASS, 1)
