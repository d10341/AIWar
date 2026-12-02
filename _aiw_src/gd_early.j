//===========================================================================
//  Gul'dan's Betrayer (innate @BT_AB@): the range test. It sits before the Kyrestia / Xavius block because Xavius's
//  critical strikes (KX_OnDamage) use it; the rest of Gul'dan is in gd_code.j.
//  0 = source not near an allied Gul'dan, 1 = near one, 2 = near one and the target is a night elf
//  (unit race or owner race). GD_BtCh / GD_BtAdd [k] hold the chance factor and the added multiplier.
//===========================================================================
function GD_BetrayK takes unit s, unit v returns integer
    local integer i = 0
    local integer n = BlzGroupGetSize(GD_G)
    local boolean near = false
    local real dx
    local real dy
    local unit h
    if s == null then
        return 0
    endif
    loop
        exitwhen i >= n or near
        set h = BlzGroupUnitAt(GD_G, i)
        if h != null and GetWidgetLife(h) > 0.405 and IsUnitAlly(s, GetOwningPlayer(h)) then
            set dx = GetUnitX(s) - GetUnitX(h)
            set dy = GetUnitY(s) - GetUnitY(h)
            set near = dx * dx + dy * dy <= @BT_R@ * @BT_R@
        endif
        set i = i + 1
    endloop
    set h = null
    if not near then
        return 0
    endif
    if v != null and (GetUnitRace(v) == RACE_NIGHTELF or GetPlayerRace(GetOwningPlayer(v)) == RACE_NIGHTELF) then
        return 2
    endif
    return 1
endfunction

