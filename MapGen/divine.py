"""Divine items (Ancient Vault rewards): special effects on the bearer, and the avatar transformations (the Heart of
Dimensius, and the Migdol Golem / Ragnaros relics listed in avatars.AVATARS).

divine_code() returns the JASS; script_gen inserts it before main and calls SetupDivine() from main.
Effects are built-in Warcraft III models (see the table below).
"""
BS = chr(92) * 2          # an escaped backslash inside a JASS string literal


def _p(*parts):
    return BS.join(parts)


# item id -> [(effect model, attachment point)]
EFFECTS = {
    'I160': [(_p('Abilities', 'Spells', 'Human', 'Brilliance', 'Brilliance.mdl'), 'origin'),
             (_p('Abilities', 'Spells', 'Other', 'GeneralAuraTarget', 'GeneralAuraTarget.mdl'), 'overhead')],
    'I161': [(_p('Abilities', 'Spells', 'NightElf', 'TrueshotAura', 'TrueshotAura.mdl'), 'origin'),
             (_p('Abilities', 'Weapons', 'PhoenixMissile', 'Phoenix_Missile.mdl'), 'weapon')],
    'I162': [(_p('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'), 'hand left'),
             (_p('Abilities', 'Spells', 'Orc', 'Bloodlust', 'BloodlustTarget.mdl'), 'hand right'),
             (_p('Abilities', 'Spells', 'Orc', 'CommandAura', 'CommandAura.mdl'), 'origin')],
    'I163': [(_p('Abilities', 'Spells', 'Human', 'DevotionAura', 'DevotionAura.mdl'), 'origin'),
             (_p('Abilities', 'Spells', 'Human', 'InnerFire', 'InnerFireTarget.mdl'), 'overhead')],
    'I164': [(_p('Abilities', 'Spells', 'Undead', 'UnholyAura', 'UnholyAura.mdl'), 'origin'),
             (_p('Abilities', 'Spells', 'Other', 'Doom', 'DoomTarget.mdl'), 'overhead')],
}
PORTAL = _p('Abilities', 'Spells', 'Demon', 'DarkPortal', 'DarkPortalTarget.mdl')
AVATAR_UNIT = 'n005'
AVATAR_ABILITY = 'A004'
AVATAR_TIME = 60.0
# (item use ability, avatar unit, name in the "has become ..." message); every avatar lasts AVATAR_TIME seconds
AVATARS = [(AVATAR_ABILITY, AVATAR_UNIT, '|cff9370dbDimensius|r', False)]   # 4th: scaled to 2x the bearer

HEAD = """//---------------------------------------------------------------------------
//  divine items: a special effect on the bearer; the Heart of Dimensius transformation
//---------------------------------------------------------------------------
function Div_Detach takes item it returns nothing
    local integer h = GetHandleId(it)
    local integer k = 0
    loop
        exitwhen k > 2
        if HaveSavedHandle(divHT, h, k) then
            call DestroyEffect(LoadEffectHandle(divHT, h, k))
            call RemoveSavedHandle(divHT, h, k)
        endif
        set k = k + 1
    endloop
endfunction

function Div_Attach takes unit u, item it returns nothing
    local integer id = GetItemTypeId(it)
    local integer h = GetHandleId(it)
"""

TAIL = """function Div_OnPick takes nothing returns nothing
    call Div_Detach(GetManipulatedItem())
    call Div_Attach(GetTriggerUnit(), GetManipulatedItem())
endfunction

function Div_OnDrop takes nothing returns nothing
    call Div_Detach(GetManipulatedItem())
endfunction

function Avatar_Restore takes unit hero, unit av, boolean survived returns nothing
    local real x = GetUnitX(hero)
    local real y = GetUnitY(hero)
    if not LoadBoolean(divHT, GetHandleId(hero), 9) then
        return
    endif
    call RemoveSavedBoolean(divHT, GetHandleId(hero), 9)
    if av != null then
        set x = GetUnitX(av)
        set y = GetUnitY(av)
        call RemoveSavedHandle(divHT, GetHandleId(av), 0)
    endif
    call DestroyEffect(AddSpecialEffect("@PORTAL@", x, y))
    call SetUnitPosition(hero, x, y)
    call ShowUnit(hero, true)
    call PauseUnit(hero, false)
    call SetUnitInvulnerable(hero, false)
    if av != null and GetWidgetLife(av) > 0.405 then
        call RemoveUnit(av)
    endif
    if survived then
        call SelectUnitForPlayerSingle(hero, GetOwningPlayer(hero))
    else
        call KillUnit(hero)
    endif
endfunction

function Avatar_End takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    call Avatar_Restore(LoadUnitHandle(divHT, k, 0), LoadUnitHandle(divHT, k, 1), true)
    call FlushChildHashtable(divHT, k)
    call DestroyTimer(t)
    set t = null
endfunction

function Avatar_OnDeath takes nothing returns nothing
    local unit av = GetTriggerUnit()
    local unit hero = LoadUnitHandle(divHT, GetHandleId(av), 0)
    if hero != null then
        call Avatar_Restore(hero, av, false)
    endif
    set av = null
    set hero = null
endfunction

@PICK@function Avatar_OnCast takes nothing returns nothing
    local unit hero = GetTriggerUnit()
    local player p = GetOwningPlayer(hero)
    local unit av
    local timer t
    local integer uid = Avatar_UnitOf(GetSpellAbilityId())
    if uid == 0 or LoadBoolean(divHT, GetHandleId(hero), 9) then
        set hero = null
        return
    endif
    set av = CreateUnit(p, uid, GetUnitX(hero), GetUnitY(hero), GetUnitFacing(hero))
    if Avatar_IsScaled(GetSpellAbilityId()) then
        call Avatar_Scale(av, hero)
    endif
    call DestroyEffect(AddSpecialEffect("@PORTAL@", GetUnitX(hero), GetUnitY(hero)))
    call SaveBoolean(divHT, GetHandleId(hero), 9, true)
    call ShowUnit(hero, false)
    call PauseUnit(hero, true)
    call SetUnitInvulnerable(hero, true)
    call SaveUnitHandle(divHT, GetHandleId(av), 0, hero)
    call TriggerRegisterUnitEvent(trgAvatarDie, av, EVENT_UNIT_DEATH)
    set t = CreateTimer()
    call SaveUnitHandle(divHT, GetHandleId(t), 0, hero)
    call SaveUnitHandle(divHT, GetHandleId(t), 1, av)
    call TimerStart(t, @TIME@, false, function Avatar_End)
    call SelectUnitForPlayerSingle(av, p)
    call Msg(GetPlayerName(p) + " has become " + Avatar_NameOf(GetSpellAbilityId()) + "!")
    set hero = null
    set av = null
    set t = null
endfunction

// Fount of the Eternal (I160): besides endless mana, every spell of its bearer is ready again right after the cast.
// Only the spell that was cast, and never an item's own ability (Heart of Dimensius, relics, potions keep theirs).
// Uses the 1.31 natives (the user plays 1.31).
function Div_Fount takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetSpellAbilityId()
    if UnitHasItemOfTypeBJ(u, 'I160') and not BlzGetAbilityBooleanField(BlzGetUnitAbility(u, id), ABILITY_BF_ITEM_ABILITY) then
        call TriggerSleepAction(0.0)
        call BlzEndUnitAbilityCooldown(u, id)
    endif
    set u = null
endfunction

function SetupDivine takes nothing returns nothing
    local trigger tp = CreateTrigger()
    local trigger td = CreateTrigger()
    local trigger tc = CreateTrigger()
    local trigger tf = CreateTrigger()
    set divHT = InitHashtable()
    set trgAvatarDie = CreateTrigger()
    call TriggerAddAction(trgAvatarDie, function Avatar_OnDeath)
    call TriggerRegisterAnyUnitEventBJ(tp, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(tp, function Div_OnPick)
    call TriggerRegisterAnyUnitEventBJ(td, EVENT_PLAYER_UNIT_DROP_ITEM)
    call TriggerAddAction(td, function Div_OnDrop)
    call TriggerRegisterAnyUnitEventBJ(tc, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(tc, function Avatar_OnCast)
    call TriggerRegisterAnyUnitEventBJ(tf, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(tf, function Div_Fount)
    set tf = null
    set tp = null
    set td = null
    set tc = null
endfunction

"""


def _pick_code(avatars):
    unit = ['function Avatar_UnitOf takes integer abil returns integer\n']
    name = ['function Avatar_NameOf takes integer abil returns string\n']
    scaled = [a[0] for a in avatars if len(a) > 3 and a[3]]
    sc = ('function Avatar_IsScaled takes integer abil returns boolean\n    return '
          + (' or '.join("abil == '%s'" % a for a in scaled) or 'false') + '\nendfunction\n\n')
    import avatars as _av                  # Avatar_OnCast always references Avatar_Scale
    sc = _av.SCALE_JASS + sc
    for k, (abil, uid, nm) in enumerate(a[:3] for a in avatars):
        unit.append("    %s abil == '%s' then\n        return '%s'\n" % ('if' if k == 0 else 'elseif', abil, uid))
        name.append("    %s abil == '%s' then\n        return \"%s\"\n" % ('if' if k == 0 else 'elseif', abil, nm))
    unit.append('    endif\n    return 0\nendfunction\n\n')
    name.append('    endif\n    return ""\nendfunction\n\n')
    return ''.join(unit + name) + sc


def divine_code(extra_avatars=None):
    if extra_avatars is None:                       # the transformation relics
        import avatars
        extra_avatars = avatars.AVATARS
    L = [HEAD]
    for n, (iid, lst) in enumerate(EFFECTS.items()):
        L.append("    %s id == '%s' then\n" % ('if' if n == 0 else 'elseif', iid))
        for k, (model, point) in enumerate(lst):
            L.append('        call SaveEffectHandle(divHT, h, %d, AddSpecialEffectTarget("%s", u, "%s"))\n' % (k, model, point))
    L.append('    endif\nendfunction\n\n')
    L.append(TAIL.replace('@PORTAL@', PORTAL).replace('@PICK@', _pick_code(AVATARS + list(extra_avatars)))
             .replace('@TIME@', '%.1f' % AVATAR_TIME))
    return ''.join(L)
