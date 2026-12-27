"""Build an AIWar map: new AI scripts + team commander (AW) in war3map.j.
usage: python -I patch_map.py <src.w3x> <dst.w3x> [label]
label (optional) is prefixed to the lobby name, e.g. "[AIW test]".
"""
import os, sys, struct, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, HERE)
from mpq import MPQ
import mpqwrite

def sub1(s, old, new):
    assert s.count(old) == 1, ('anchor count', s.count(old), old[:80])
    return s.replace(old, new, 1)

def patch_script(j):
    nl = '\r\n' if '\r\n' in j else '\n'
    j = j.replace('\r\n', '\n')
    glob = open(os.path.join(HERE, 'aw_globals.j')).read()
    code = open(os.path.join(HERE, 'aw_code.j')).read()
    assert 'function AW_Init' not in j, 'already patched'
    glob += open(os.path.join(HERE, 'dn_globals.j')).read()
    import lv_data
    glob += lv_data.GLOBALS
    glob += open(os.path.join(HERE, 'hl_globals.j')).read()
    j = sub1(j, '\nendglobals\n', '\n' + glob + 'endglobals\n')
    j = sub1(j, '\nfunction CM_Slow2 takes nothing returns nothing\n', '\n' + code + '\nfunction CM_Slow2 takes nothing returns nothing\n')
    # hero limit (all sources) goes before CH_Hire, which uses it for the AI's recruits
    hl = open(os.path.join(HERE, 'hl_code.j')).read()
    j = sub1(j, '\nfunction CH_Hire takes integer p returns nothing\n', '\n' + hl + '\n' + open(os.path.join(HERE, 'lv_code.j')).read() + '\nfunction CH_Hire takes integer p returns nothing\n')
    j = sub1(j, '    if have >= want or chN == 0 then\n        return\n    endif\n',
             '    if have >= want or chN == 0 then\n        return\n    endif\n    if not HL_CanAdd(p) then\n        return\n    endif\n')
    # the AI scripts now build and spend on their own
    j = sub1(j, '            call CM_Supply(p)\n            call CM_Spend(p)\n', '')
    # 2026-12-27: a computer hires, pays and revives a legendary hero as the stock maps ask of everyone: an altar first, the
    # price of a Tavern hero (the first hero of a player is free, HL_Tokens), the gold and the time of a revival at an altar
    j = sub1(j, '    if cmT < tmin or GetPlayerStructureCount(Player(p), true) == 0 then\n', '    if cmT < tmin or not HL_Altar(p) then\n')
    j = sub1(j, '''    set cost = 425
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < cost + 150 then
        return
    endif
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - cost)
''', '''    if HL_Free(p) then
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_HERO_TOKENS) - 1)
    else
        set cost = 425
        if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < cost + 150 or GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER) < 135 then
            return
        endif
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - cost)
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER) - 135)
    endif
''')
    j = sub1(j, '''// revival price of a legendary hero
function CH_ReviveCost takes unit h returns integer
    return 100 + 15 * GetHeroLevel(h)
endfunction
''', '''// a revival at an altar costs 40% of the hero's 425 gold at level 1 and 10% more a level, 700 at most (Units\\MiscGame.txt)
function CH_ReviveCost takes unit h returns integer
    return IMinBJ(700, R2I(425.0 * (0.3 + 0.1 * I2R(GetHeroLevel(h))) + 0.01))
endfunction

// ... and takes 65% of the 55 seconds he is trained in for each level, twice those 55 at most
function CH_ReviveTime takes unit h returns real
    return RMinBJ(110.0, 35.75 * I2R(GetHeroLevel(h)))
endfunction
''')
    j = sub1(j, 'elseif cmT - chDeadT[sl] >= 30.0 + 5.0 * I2R(GetHeroLevel(h)) then\n', 'elseif cmT - chDeadT[sl] >= CH_ReviveTime(h) then\n')
    j = sub1(j, '>= CH_ReviveCost(h) and GetPlayerStructureCount(Player(p), true) > 0 then\n', '>= CH_ReviveCost(h) and HL_Altar(p) then\n')
    # the free first hero (hl_code.j): the melee start of these maps gives no token of its own (MapGen StartingUnitsNoHero)
    j = sub1(j, '    call StartingUnitsNoHero()\n', '    call StartingUnitsNoHero()\n    call HL_Tokens()\n')
    # tell the AI about a recruited legendary hero so it takes it along
    j = sub1(j, '    set h = CreateUnit(Player(p), id, spawnX[p], spawnY[p], 270.0)\n',
             '    set h = CreateUnit(Player(p), id, spawnX[p], spawnY[p], 270.0)\n    call CommandAI(Player(p), 7006, id)\n')
    # a hired hero is dead when the game says so: Strength from a relic raised the life of a fallen one, and he was
    # never revived (2026-12-23; the relics now wait until he is back)
    j = sub1(j, '                    if GetWidgetLife(h) > 0.405 then\n                        set chDeadT[sl] = 0.0\n',
             '                    if GetWidgetLife(h) > 0.405 and not IsUnitType(h, UNIT_TYPE_DEAD) then\n                        set chDeadT[sl] = 0.0\n')
    # the old army code is never used: drop its path-finding timers
    j = sub1(j, '    call ExecuteFunc("Nav_Creeps")\n', '')
    j = sub1(j, '    call TimerStart(CreateTimer(), 0.04, true, function Nav_Work)\n', '')
    j = sub1(j, '    call TimerStart(CreateTimer(), 20.0, true, function Nav_Creeps)\n', '')
    j = sub1(j, '    call TimerStart(CreateTimer(), 0.75, true, function CH_Tick)\n',
             '    call TimerStart(CreateTimer(), 0.75, true, function CH_Tick)\n    call AW_Init()\n    call LV_Init()\n')
    j = re.sub(r'call Msg\("\|cffffcc00AI Commander:\|r Easy = amateur.*?"\)\n',
               'call Msg("|cffffcc00AI Commander:|r the computers now run the AIWar AI. Easy = amateur, Normal = professional, Insane = champion: allied AIs gather and strike together, Insane also feints and baits. |cff00ccff-cmd|r status, |cff00ccff-cmd off|r each AI plays alone, |cff00ccff-cmd on|r back to team play.")\n', j, count=1)
    # chat: -cmd off/on drive the commander; the old army switch is gone
    j = sub1(j, '        set cmOn = false\n        call CM_Release()\n', '        call AW_SetSolo(true)\n')
    j = sub1(j, '        set cmOn = true\n        call Msg("|cffffcc00AI Commander|r enabled.")\n',
             '        set cmOn = true\n        call AW_SetSolo(false)\n        call Msg("|cffffcc00AI Commander|r team play enabled.")\n')
    j = sub1(j, '    elseif s == "-cmd army on" then\n', '    elseif s == "-cmd micro" then\n        call AW_ToggleMicro()\n    elseif s == "-cmd army on-disabled" then\n')
    j = sub1(j, '    elseif s == "-cmd army off" then\n', '    elseif s == "-cmd army off-disabled" then\n')
    j = sub1(j, '        call Msg("|cffffcc00AI Commander|r start-up stage "', '        call AW_Status()\n        call Msg("|cffffcc00AI Commander|r start-up stage "')
    j = sub1(j, '    return GetHeroLevel(h) - s\nendfunction', '    if GetHeroLevel(h) >= 20 then\n        return GetHeroLevel(h) + 2 - s\n    endif\n    return GetHeroLevel(h) - s\nendfunction')
    j = sub1(j, '    elseif n > 10 then\n        set n = 10\n', '    elseif n > 22 then\n        set n = 22\n')
    j = sub1(j, '    if k == 7 then\n        return 10\n    endif\n    return 2 * r - 1', '    if k == 7 then\n        return 4 + 2 * r\n    endif\n    return 2 * r - 1')
    j = sub1(j, '    if k == 7 then\n        return 1\n    endif\n    return 3', '    return 3')
    assert j.count("id == 'n3V1'") == 2
    j = j.replace("id == 'n3V1'", "(id == 'n3V1' or id == 'n3V2' or id == 'n3V3')")
    j = patch_denathrius(j)
    j = patch_varian(j)
    j = patch_kx(j)
    j = patch_bz(j)
    j = patch_guldan(j)
    j = patch_yrel(j)
    j = patch_azshara(j)
    j = patch_tyrande(j)
    j = patch_ragnok_ysera(j)
    j = patch_nazgrim(j)
    j = patch_zarahshar(j)
    j = patch_xalatath(j)
    j = patch_aspects(j)
    j = patch_lichking(j)
    j = patch_elune(j)
    j = patch_magni_drakuru(j)
    j = patch_gathios_janxi(j)
    j = patch_morladim(j)
    j = patch_ch_taken(j)
    import lv_data
    j = lv_data.soul_binder_script(j)          # Alexstrasza's Soul Binder at hero level 20 (sb_code.j)
    return j.replace('\n', nl)

def patch_varian(j):
    """Varian Wrynn: Regal Presence + the Emperor of Mankind trial (vw_globals.j, vw_code.j, vw_data.py).
    vw_sandbox.py puts the same block into (4)TestSandbox.w3x, which has no AIW layer."""
    import vw_data
    return vw_data.inject(j)

def patch_kx(j):
    """Kyrestia (splash, Guardian, ascension) and Xavius (new kit, Lord of the Night, fall): kx_globals.j, kx_code.j,
    kx_data.py. Goes after patch_varian: the block hooks into VR_Init / VW_Init. kx_sandbox.py does the same for
    (4)TestSandbox.w3x."""
    import kx_data
    return kx_data.inject(j)

def patch_bz(j):
    """Altar and tavern heroes raised to the custom heroes, armies and creeps made stronger (bz_globals.j, bz_code.j,
    bz_data.py; their spell multipliers are in ss_data.py). After patch_kx: it hooks in after KX_Init and uses its
    burns. bz_sandbox.py does the same for (4)TestSandbox.w3x."""
    import bz_data
    return bz_data.inject(j)

def patch_guldan(j):
    """Keleseth -> Gul'dan (Fel Sacrifice, Fel Flame, Demonic Pact, Skull of Gul'dan): gd_globals.j, gd_code.j,
    gd_data.py. Cuts off MapGen's KL_ triggers and fixes the AI table. gd_sandbox.py does the same for
    (4)TestSandbox.w3x."""
    import gd_data
    return gd_data.inject(j)

def patch_lichking(j):
    """The Lich King was reworked (MapGen lichking.py, 2026-12-09): Maker's spell pack is gone, the kit is Q Howling
    Blast = point area (Channel, blizzard, kind 3), W Remorseless Winter = no-target when enemies are close (Channel,
    thunderclap, kind 1), E Harvest Soul = enemy unit, heroes first (Channel, frostnova, kind 2), R Fury of Frostmourne
    = no-target when enemies are close (Channel, stomp, kind 1).  The old rows 0-4 (the pack's five spells) become
    rows 0-3; row 4 is left empty (CH_Learn / CH_Cast skip a row without an ability).  CH_Idx maps the Lich King after
    the trial (H0LJ) back to row 0."""
    old = ("    set chAb[0] = 'A0L8'\n    set chOrd[0] = \"cloudoffog\"\n    set chKind[0] = 2\n    set chRng[0] = 700.0\n"
           "    set chLvMax[0] = 3\n    set chLvReq[0] = 1\n"
           "    set chAb[1] = 'A0L6'\n    set chOrd[1] = \"chemicalrage\"\n    set chKind[1] = 1\n    set chRng[1] = 600.0\n"
           "    set chLvMax[1] = 1\n    set chLvReq[1] = 6\n"
           "    set chAb[2] = 'A0L3'\n    set chOrd[2] = \"clusterrockets\"\n    set chKind[2] = 1\n    set chRng[2] = 600.0\n"
           "    set chLvMax[2] = 3\n    set chLvReq[2] = 1\n"
           "    set chAb[3] = 'A0L1'\n    set chOrd[3] = \"channel\"\n    set chKind[3] = 3\n    set chRng[3] = 550.0\n"
           "    set chLvMax[3] = 1\n    set chLvReq[3] = 6\n"
           "    set chAb[4] = 'A0L0'\n    set chLvMax[4] = 3\n    set chLvReq[4] = 1\n")
    j = sub1(j, old, _ch_rows(0, [('A0L1', 'blizzard', 3, 900.0, 3, 1),
                                  ('A0L2', 'thunderclap', 1, 600.0, 3, 1),
                                  ('A0L3', 'frostnova', 2, 600.0, 3, 1),
                                  ('A0L4', 'stomp', 1, 700.0, 1, 6)]))
    return _ch_alias(j, 'H0LJ', 'H0LK')

def patch_elune(j):
    """Elune was reworked as the night elf racial hero (MapGen elune.py, 2026-12-09), same row 7 (rows 35-38) and
    ability ids A0E1-A0E4: Q Lunar Strike = point area (Channel, flamestrike, kind 3), W Tears of Elune = group heal
    when enemies are near (Channel, tranquility, kind 6), E Moonlight Ward = ally that is hurt (Channel, innerfire,
    kind 4), R Eternal Night = no-target when enemies are near (Channel, starfall, kind 6).  CH_Idx maps Elune, Mother
    Moon (H0EM, after the trial) back to row 7."""
    old = ("    set chAb[35] = 'A0E1'\n    set chOrd[35] = \"chainlightning\"\n    set chKind[35] = 2\n    set chRng[35] = 700.0\n"
           "    set chLvMax[35] = 3\n    set chLvReq[35] = 1\n"
           "    set chAb[36] = 'A0E2'\n    set chOrd[36] = \"holybolt\"\n    set chKind[36] = 4\n    set chRng[36] = 700.0\n"
           "    set chLvMax[36] = 3\n    set chLvReq[36] = 1\n"
           "    set chAb[37] = 'A0E3'\n    set chLvMax[37] = 3\n    set chLvReq[37] = 1\n"
           "    set chAb[38] = 'A0E4'\n    set chOrd[38] = \"starfall\"\n    set chKind[38] = 1\n    set chRng[38] = 700.0\n"
           "    set chLvMax[38] = 1\n    set chLvReq[38] = 6\n")
    j = sub1(j, old, _ch_rows(35, [('A0E1', 'flamestrike', 3, 900.0, 3, 1),
                                   ('A0E2', 'tranquility', 6, 800.0, 3, 1),
                                   ('A0E3', 'innerfire', 4, 700.0, 3, 1),
                                   ('A0E4', 'starfall', 6, 800.0, 1, 6)]))
    return _ch_alias(j, 'H0EM', 'H0EL')

def patch_magni_drakuru(j):
    """Magni (row 2 = rows 10-13, A0M1-A0M4) and Drakuru (row 3 = rows 15-18, A0T1-A0T4) were reworked as racial heroes
    (MapGen magni.py / drakuru.py, 2026-12-09).  Magni: Q Storm Hammer = a real Storm Bolt on an enemy unit (thunderbolt,
    kind 2), W Earthshatter = no-target when enemies are close (Channel, thunderclap, kind 1), E Ironforge Rally = buff
    with enemies in sight (Channel, roar, kind 6), R Avatar of the Mountain = no-target when enemies are close (Channel,
    avatar, kind 1).  Drakuru: Q Soul Swarm = Carrion Swarm at the enemy (kind 3, range 900), W Drakuru's Elixir = buff
    with enemies in sight (Channel, battleroar, kind 6), E Blood of the Loa = passive, R Scourge of Zul'Drak = no-target
    when enemies are close (Channel, stomp, kind 1).  CH_Idx maps the Diamond King (H0MH) and Overlord Drakuru (H0DL)
    back to their rows."""
    old_mg = _ch_rows(10, [('A0M1', 'carrionswarm', 3, 800.0, 3, 1), ('A0M2', 'thunderclap', 1, 700.0, 3, 1),
                           ('A0M3', None, 0, 0.0, 3, 1), ('A0M4', 'blizzard', 3, 700.0, 1, 6)])
    j = sub1(j, old_mg, _ch_rows(10, [('A0M1', 'thunderbolt', 2, 700.0, 3, 1),
                                      ('A0M2', 'thunderclap', 1, 400.0, 3, 1),
                                      ('A0M3', 'roar', 6, 900.0, 3, 1),
                                      ('A0M4', 'avatar', 1, 600.0, 1, 6)]))
    old_dk = _ch_rows(15, [('A0T1', 'carrionswarm', 3, 700.0, 3, 1), ('A0T2', 'roar', 6, 700.0, 3, 1),
                           ('A0T3', None, 0, 0.0, 3, 1), ('A0T4', 'animatedead', 1, 700.0, 1, 6)])
    j = sub1(j, old_dk, _ch_rows(15, [('A0T1', 'carrionswarm', 3, 900.0, 3, 1),
                                      ('A0T2', 'battleroar', 6, 800.0, 3, 1),
                                      ('A0T3', None, 0, 0.0, 3, 1),
                                      ('A0T4', 'stomp', 1, 700.0, 1, 6)]))
    j = _ch_alias(j, 'H0MH', 'H0MG')
    return _ch_alias(j, 'H0DL', 'H0DK')

def patch_gathios_janxi(j):
    """Gathios (row 16 = rows 80-83, A0C1-A0C4) and Jan-xi (row 14 = rows 70-73, A0W1-A0W4) were reworked as solo
    heroes with trials (MapGen gathios.py / janxi.py, 2026-12-09).  Gathios: Q Hammer of Justice = a real Storm Bolt on
    an enemy unit (thunderbolt, kind 2), W Consecration = no-target when enemies are close (Channel, thunderclap,
    kind 1), E Blessing of Protection = passive, R Shattering Leap = a point (Channel, shockwave, kind 3).  Jan-xi:
    Q Devastating Combo = an enemy unit at melee range (Channel, shadowstrike, kind 2), W Stomp, E Magnetic Armor and
    R Titan Gas = no-target when enemies are close (Channel stomp / roar / avatar, kind 1).  Their old rows came from
    the cm_layer (Jan-xi's bulwark kit, which cm_layer no longer carries)."""
    old_ga = _ch_rows(80, [('A0C1', 'thunderbolt', 2, 700.0, 3, 1), ('A0C2', 'thunderclap', 1, 700.0, 3, 1),
                           ('A0C3', None, 0, 0.0, 3, 1), ('A0C4', 'carrionswarm', 3, 700.0, 1, 6)])
    j = sub1(j, old_ga, _ch_rows(80, [('A0C1', 'thunderbolt', 2, 650.0, 3, 1),
                                      ('A0C2', 'thunderclap', 1, 300.0, 3, 1),
                                      ('A0C3', None, 0, 0.0, 3, 1),
                                      ('A0C4', 'shockwave', 3, 800.0, 1, 6)]))
    old_jx = _ch_rows(70, [('A0W1', None, 0, 0.0, 3, 1), ('A0W2', None, 0, 0.0, 3, 1),
                           ('A0W3', 'avatar', 1, 700.0, 3, 1), ('A0W4', 'stoneform', 1, 700.0, 1, 6)])
    return sub1(j, old_jx, _ch_rows(70, [('A0W1', 'shadowstrike', 2, 250.0, 3, 1),
                                         ('A0W2', 'stomp', 1, 350.0, 3, 1),
                                         ('A0W3', 'roar', 1, 450.0, 3, 1),
                                         ('A0W4', 'avatar', 1, 700.0, 1, 6)]))

def patch_morladim(j):
    """Mor'Ladim (row 18 = rows 90-93, A0O1-A0O4) was rebuilt as a solo hero with a trial (MapGen morladim.py,
    2026-12-09): Q Soul Rend = an enemy unit (Channel, deathcoil, kind 2), W Curse of Duskwood and R No Rest for the
    Wicked = no-target when enemies are close (Channel howlofterror / avatar, kind 1), E Bone Armor = passive.  His old
    rows (Soul Rend on Death Coil, two auras, Reincarnation) came from the cm_layer, which no longer carries his kit."""
    old = _ch_rows(90, [('A0O1', 'deathcoil', 2, 700.0, 3, 1), ('A0O2', None, 0, 0.0, 3, 1),
                        ('A0O3', None, 0, 0.0, 3, 1), ('A0O4', None, 0, 0.0, 1, 6)])
    return sub1(j, old, _ch_rows(90, [('A0O1', 'deathcoil', 2, 600.0, 3, 1),
                                      ('A0O2', 'howlofterror', 1, 500.0, 3, 1),
                                      ('A0O3', None, 0, 0.0, 3, 1),
                                      ('A0O4', 'avatar', 1, 500.0, 1, 6)]))

def patch_ch_taken(j):
    """CH_Taken (no two AI heroes of a team alike) compared unit type ids, so a hero in its morphed form (Lich King
    H0LJ, Mother Moon H0EM, Deathlord, Highborne, the Undying, Voidflame / Forsaken) did not count and a team mate could
    hire the same hero again.  Compare table rows instead (CH_Idx maps every form to its hero's row; it is defined
    above CH_Taken).  Goes after every patch that extends CH_Idx."""
    for slot in ('p * 2', 'p * 2 + 1'):
        j = sub1(j, '        if chU[%s] != null and GetUnitTypeId(chU[%s]) == id then\n' % (slot, slot),
                 '        if chU[%s] != null and CH_Idx(GetUnitTypeId(chU[%s])) == CH_Idx(id) then\n' % (slot, slot))
    return j

def _ch_alias(j, form, hero):
    """CH_Idx: a morphed form uses its hero's table row"""
    head = 'function CH_Idx takes integer id returns integer\n    local integer i = 0\n'
    return sub1(j, head, head + "    if id == '%s' then\n        set id = '%s'\n    endif\n" % (form, hero))

def patch_azshara(j):
    """Queen Azshara replaced Lady Malande in the same slot (H0MA, A0D1-A0D4; MapGen azshara.py, 2026-12-04). The AI
    spell table in cm_layer still lists Malande's Divine Wrath / Reflective Shield: Q Eruption of the Well is a point
    area spell (Channel with the order "blizzard", kind 3), E Royal Contempt is a passive (no order). W (no-target,
    thunderclap) and R (point, carrionswarm) keep their rows."""
    j = sub1(j, '    set chOrd[85] = "frostnova"\n    set chKind[85] = 2\n    set chRng[85] = 700.0\n',
             '    set chOrd[85] = "blizzard"\n    set chKind[85] = 3\n    set chRng[85] = 700.0\n')
    j = sub1(j, '    set chOrd[87] = "frostarmor"\n    set chKind[87] = 7\n    set chRng[87] = 700.0\n', '')
    return j

def patch_tyrande(j):
    """Tyrande's kit was rewritten (H0TY, A1T1-A1T4; MapGen tyrande.py, 2026-12-08). The AI spell table still has the
    old rows (only R Avatar had an order). New rows: Q Lunar Flare = point area (Channel, flamestrike, kind 3),
    W Shadowstalk = Wind Walk when hurt with enemies near (windwalk, kind 5), E Light of Elune = self heal when hurt
    (Channel, rejuvination, kind 5), R Starfall = no-target when enemies are close (Channel, starfall, kind 1)."""
    old = ("    set chAb[95] = 'A1T1'\n    set chLvMax[95] = 3\n    set chLvReq[95] = 1\n"
           "    set chAb[96] = 'A1T2'\n    set chLvMax[96] = 3\n    set chLvReq[96] = 1\n"
           "    set chAb[97] = 'A1T3'\n    set chLvMax[97] = 3\n    set chLvReq[97] = 1\n"
           "    set chAb[98] = 'A1T4'\n    set chOrd[98] = \"avatar\"\n    set chKind[98] = 6\n    set chRng[98] = 700.0\n"
           "    set chLvMax[98] = 1\n    set chLvReq[98] = 6\n")
    rows = ''
    for n, (ab, order, kind, rng, mx, req) in enumerate([('A1T1', 'flamestrike', 3, 900.0, 3, 1),
                                                         ('A1T2', 'windwalk', 5, 700.0, 3, 1),
                                                         ('A1T3', 'rejuvination', 5, 700.0, 3, 1),
                                                         ('A1T4', 'starfall', 1, 550.0, 1, 6)]):
        r = 95 + n
        rows += "    set chAb[%d] = '%s'\n" % (r, ab)
        rows += '    set chOrd[%d] = "%s"\n    set chKind[%d] = %d\n    set chRng[%d] = %.1f\n' % (r, order, r, kind, r, rng)
        rows += '    set chLvMax[%d] = %d\n    set chLvReq[%d] = %d\n' % (r, mx, r, req)
    return sub1(j, old, rows)

def _ch_rows(first, spec):
    """AI table rows from (ability, order or None, kind, range, max level, level needed)"""
    rows = ''
    for n, (ab, order, kind, rng, mx, req) in enumerate(spec):
        r = first + n
        rows += "    set chAb[%d] = '%s'\n" % (r, ab)
        if order:
            rows += '    set chOrd[%d] = "%s"\n    set chKind[%d] = %d\n    set chRng[%d] = %.1f\n' % (r, order, r, kind, r, rng)
        rows += '    set chLvMax[%d] = %d\n    set chLvReq[%d] = %d\n' % (r, mx, r, req)
    return rows

def patch_ragnok_ysera(j):
    """Ragnok (H0RB, A0G1-A0G4) and Ysera (H0YS, A0Y1-A0Y4) were reworked (MapGen ragnok.py / ysera.py, 2026-12-08):
    same rows 40-43 / 45-48, new orders and kinds.  Ragnok: Q Death Coil = enemy unit (deathcoil, kind 2), W Unholy
    Armor = when hurt with enemies near (Channel, divineshield, kind 5), E Death and Decay = point area (Channel,
    deathanddecay, kind 3), R Whirlwind = no-target when enemies are close (Channel, whirlwind, kind 1).  Ysera: Q
    Emerald Breath and W Dream Fog = point area (Channel, breathoffire / cloudoffog, kind 3), E Emerald Blossom = self
    heal when hurt (Channel, rejuvination, kind 5), R Awakening = no-target when enemies are close (Channel,
    tranquility, kind 1)."""
    old_rg = _ch_rows(40, [('A0G1', 'deathcoil', 2, 700.0, 3, 1), ('A0G2', 'thunderclap', 1, 700.0, 3, 1),
                           ('A0G3', None, 0, 0.0, 3, 1), ('A0G4', 'deathanddecay', 3, 700.0, 1, 6)])
    new_rg = _ch_rows(40, [('A0G1', 'deathcoil', 2, 800.0, 3, 1), ('A0G2', 'divineshield', 5, 700.0, 3, 1),
                           ('A0G3', 'deathanddecay', 3, 900.0, 3, 1), ('A0G4', 'whirlwind', 1, 450.0, 1, 6)])
    old_ys = _ch_rows(45, [('A0Y1', 'breathoffire', 3, 700.0, 3, 1), ('A0Y2', 'sleep', 2, 700.0, 3, 1),
                           ('A0Y3', 'healingwave', 4, 700.0, 3, 1), ('A0Y4', None, 0, 0.0, 1, 6)])
    new_ys = _ch_rows(45, [('A0Y1', 'breathoffire', 3, 900.0, 3, 1), ('A0Y2', 'cloudoffog', 3, 900.0, 3, 1),
                           ('A0Y3', 'rejuvination', 5, 700.0, 3, 1), ('A0Y4', 'tranquility', 1, 600.0, 1, 6)])
    j = sub1(j, old_rg, new_rg)
    return sub1(j, old_ys, new_ys)

def patch_nazgrim(j):
    """General Nazgrim (H0NZ, Deathlord form H0NY; MapGen nazgrim.py, 2026-12-05): a new row in the AI hero table so the
    AI hires and casts him. Q Heroic Shockwave = point leap (shockwave, kind 3), W Kor'kron Axe = enemy unit
    (thunderbolt, kind 2), E Sundering Blow = passive, R Warsong = no-target when enemies are close (roar, kind 1).
    CH_Idx maps the morphed forms (Deathlord H0NY, Highborne H0MB) back to their table row."""
    j = sub1(j, '    set chN = 21\n', '    set chN = 22\n')
    rows = "    set chHero[21] = 'H0NZ'\n"
    for n, (ab, order, kind, rng, mx, req) in enumerate([('A1N1', 'shockwave', 3, 700.0, 3, 1),
                                                         ('A1N2', 'thunderbolt', 2, 700.0, 3, 1),
                                                         ('A1N3', None, 0, 0.0, 3, 1),
                                                         ('A1N4', 'roar', 1, 600.0, 1, 6)]):
        r = 105 + n
        rows += "    set chAb[%d] = '%s'\n" % (r, ab)
        if order:
            rows += '    set chOrd[%d] = "%s"\n    set chKind[%d] = %d\n    set chRng[%d] = %.1f\n' % (r, order, r, kind, r, rng)
        rows += '    set chLvMax[%d] = %d\n    set chLvReq[%d] = %d\n' % (r, mx, r, req)
    j = sub1(j, '    set chLvReq[103] = 6\nendfunction\n', '    set chLvReq[103] = 6\n' + rows + 'endfunction\n')
    j = sub1(j, 'function CH_Idx takes integer id returns integer\n    local integer i = 0\n',
             "function CH_Idx takes integer id returns integer\n    local integer i = 0\n"
             "    if id == 'H0NY' then\n        set id = 'H0NZ'\n    elseif id == 'H0MB' then\n        set id = 'H0MA'\n    endif\n")
    return j

def patch_zarahshar(j):
    """Zarah'Shar rebuilt as the undead leader (H0ZS, the Undying H0ZT; MapGen zarahshar.py, 2026-12-05): same hero
    row 5 and ability ids, new kinds. Q Plague Bolt = enemy unit (deathcoil, kind 2), W Grasp of the Grave = point
    (impale, kind 3), E Plagued Flesh = passive, R Plague of Undeath = no-target when enemies are close (howlofterror,
    kind 1). CH_Idx maps the Undying back to his row. Goes after patch_nazgrim (it extends that CH_Idx block)."""
    j = sub1(j, '    set chOrd[25] = "frostnova"\n    set chKind[25] = 2\n    set chRng[25] = 600.0\n',
             '    set chOrd[25] = "deathcoil"\n    set chKind[25] = 2\n    set chRng[25] = 700.0\n')
    j = sub1(j, '    set chOrd[26] = "carrionswarm"\n    set chKind[26] = 3\n    set chRng[26] = 700.0\n',
             '    set chOrd[26] = "impale"\n    set chKind[26] = 3\n    set chRng[26] = 700.0\n')
    j = sub1(j, '    set chOrd[27] = "thunderclap"\n    set chKind[27] = 1\n    set chRng[27] = 700.0\n', '')
    j = sub1(j, '    set chOrd[28] = "thunderbolt"\n    set chKind[28] = 2\n    set chRng[28] = 600.0\n',
             '    set chOrd[28] = "howlofterror"\n    set chKind[28] = 1\n    set chRng[28] = 600.0\n')
    j = sub1(j, "    elseif id == 'H0MB' then\n        set id = 'H0MA'\n    endif\n",
             "    elseif id == 'H0MB' then\n        set id = 'H0MA'\n    elseif id == 'H0ZT' then\n        set id = 'H0ZS'\n    endif\n")
    return j

def patch_xalatath(j):
    """Xal'atath rebuilt (H0XA; Voidflame H0XB, Forsaken H0XC; MapGen xalatath.py, 2026-12-05): a new row so the AI
    hires her. Void and Voidflame learn the same hidden slots A0X1-A0X4 (CH_Learn), so rows 22 / 23 list the slots with
    the orders of that form's own spells (only the current form's spells are on her); Forsaken (fix 2026-12-05) has her
    own hero skills A0XD-A0XG, so row 24 lists those.
    Row 22 = Void (hired), rows 25 / 26 = Voidflame / Forsaken (23 / 24 until 2026-12-11: those rows are Alexstrasza and
    Deathwing now, patch_aspects), reached only through CH_Idx (chN stays 23 here).
      Void      Q carrionswarm point, W silence point, E passive, R stampede point
      Voidflame Q blizzard point, W blink point (onto the enemy: both ends explode), E spiritwolf (summon), R drain unit
      Forsaken  Q shockwave point, W innerfire on a hurt ally (kind 4), E passive, R rainoffire point
    Goes after patch_zarahshar (it extends that CH_Idx block)."""
    j = sub1(j, '    set chN = 22\n', '    set chN = 23\n')
    rows = "    set chHero[22] = 'H0XA'\n"
    forms = [[('carrionswarm', 3, 800.0), ('silence', 3, 750.0), None, ('stampede', 3, 800.0)],
             [('blizzard', 3, 800.0), ('blink', 3, 500.0), ('spiritwolf', 6, 0.0), ('drain', 2, 600.0)],
             [('shockwave', 3, 800.0), ('innerfire', 4, 700.0), None, ('rainoffire', 3, 800.0)]]
    for f, spells in enumerate(forms):
        for n, sp in enumerate(spells):
            r = (22 + f + (2 if f else 0)) * 5 + n
            rows += "    set chAb[%d] = '%s'\n" % (r, 'A0X' + ('1234' if f < 2 else 'DEFG')[n])
            if sp:
                rows += '    set chOrd[%d] = "%s"\n    set chKind[%d] = %d\n    set chRng[%d] = %.1f\n' % (r, sp[0], r, sp[1], r, sp[2])
            rows += '    set chLvMax[%d] = %d\n    set chLvReq[%d] = %d\n' % (r, 1 if n == 3 else 3, r, 6 if n == 3 else 1)
    j = sub1(j, '    set chLvReq[108] = 6\nendfunction\n', '    set chLvReq[108] = 6\n' + rows + 'endfunction\n')
    j = sub1(j, 'function CH_Idx takes integer id returns integer\n    local integer i = 0\n',
             "function CH_Idx takes integer id returns integer\n    local integer i = 0\n"
             "    if id == 'H0XB' then\n        return 25\n    elseif id == 'H0XC' then\n        return 26\n    endif\n")
    return j

def patch_aspects(j):
    """Alexstrasza (H0AL) and Deathwing (H0DW; MapGen heroes12.py / heroes13.py, 2026-12-11): rows 23 / 24 so the AI
    recruits them (chN 25).  The rows list no ability (CH_Learn / CH_Cast skip them): the heroes' own AI does it all -
    Alexstrasza's (heroes12 AX_AI, dragonform DF_AI) spends her soul points, calls the souls, makes them cast, takes
    the dragon form and binds them at level 10 (sb_code.j); Deathwing's (heroes13 NX_AI, blackdragon BD_AI) learns
    his hero skills, spends his sin points, binds one sin at a time with a pact of blood, casts his skills, makes the
    sin fight, devours it at level 20 and takes the dragon form.  CH_Idx maps the dragon forms (H0AD / H0AF, H0DX / H0DY) back to their
    rows.  Goes after patch_xalatath (it moves Xal'atath's Voidflame / Forsaken rows to 25 / 26)."""
    j = sub1(j, '    set chN = 23\n', '    set chN = 25\n')
    j = sub1(j, '    set chLvReq[133] = 6\nendfunction\n',
             "    set chLvReq[133] = 6\n    set chHero[23] = 'H0AL'\n    set chHero[24] = 'H0DW'\nendfunction\n")
    head = 'function CH_Idx takes integer id returns integer\n    local integer i = 0\n'
    return sub1(j, head, head + "    if id == 'H0AD' or id == 'H0AF' then\n        set id = 'H0AL'\n"
                                "    elseif id == 'H0DX' or id == 'H0DY' then\n        set id = 'H0DW'\n    endif\n")

def patch_yrel(j):
    """Yrel's star-knight kit (MapGen heroes6.py, 2026-11-30): the AI spell table in cm_layer still lists her old
    Divine Shield / Devotion Aura / Resurrection. Q stays a no-target cast (thunderclap, kind 1)."""
    j = sub1(j, '    set chOrd[61] = "divineshield"\n    set chKind[61] = 5\n    set chRng[61] = 700.0\n',
             '    set chOrd[61] = "frostnova"\n    set chKind[61] = 4\n    set chRng[61] = 750.0\n')     # Bulwark Bond: hurt ally
    j = sub1(j, "    set chAb[62] = 'A0J3'\n",
             "    set chAb[62] = 'A0J3'\n    set chOrd[62] = \"carrionswarm\"\n    set chKind[62] = 3\n    set chRng[62] = 850.0\n")  # Blinding Lance
    j = sub1(j, '    set chOrd[63] = "resurrection"\n    set chKind[63] = 1\n',
             '    set chOrd[63] = "stomp"\n    set chKind[63] = 1\n')     # Astral Sanctuary: when enemies are close
    return j

def patch_denathrius(j, ai=True):
    """Denathrius -> Count of Death: new spell code, dispatch, init and AI table (object data: dn_data.py)"""
    import dn_data
    code = dn_data.jass(open(os.path.join(HERE, 'dn_code.j')).read())
    j = sub1(j, '\nfunction H6_OnSpell takes nothing returns nothing\n', '\n' + code + '\nfunction H6_OnSpell takes nothing returns nothing\n')
    j = sub1(j, "    elseif id == 'A0N1' then\n        call DN_Hunter()\n    elseif id == 'A0N2' then\n        call DN_Pain()\n    elseif id == 'A0N3' then\n        call DN_Ravage()\n    elseif id == 'A0N4' then\n        call DN_Hand()\n",
             "    elseif id == 'A0N4' then\n        call DN2_Reap()\n")
    # 2026-12-09: Jan-xi left the cm_layer (janxi.py), so DN2_Init follows the hashtable line
    j = sub1(j, '    set H6_HT = InitHashtable()\n    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)\n',
             '    set H6_HT = InitHashtable()\n    call DN2_Init()\n    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)\n')
    if not ai:
        return j
    # AI table: Q, W, E are passives now (no order, kind 0); R is a target spell
    for k, o, kind, rg in ((65, 'frostnova', 2, '700.0'), (66, 'thunderbolt', 2, '600.0'), (67, 'thunderclap', 1, '700.0')):
        j = sub1(j, '    set chOrd[%d] = "%s"\n    set chKind[%d] = %d\n    set chRng[%d] = %s\n' % (k, o, k, kind, k, rg), '')
    j = sub1(j, '    set chOrd[68] = "stomp"\n    set chKind[68] = 1\n    set chRng[68] = 700.0\n',
             '    set chOrd[68] = "thunderbolt"\n    set chKind[68] = 2\n    set chRng[68] = 600.0\n')
    return j

def rename(w3i, j, hdr, old, new):
    ob, nb = old.encode(), new.encode()
    assert w3i.count(ob + b'\x00') == 1, 'w3i name'
    w3i = w3i.replace(ob + b'\x00', nb + b'\x00', 1)
    j = sub1(j, 'call SetMapName("%s")' % old, 'call SetMapName("%s")' % new)
    return w3i, j, hdr

USELESS = {'mcri', 'ches', 'lure', 'tsct', 'stel', 'tels', 'shea', 'spro', 'sman', 'sres', 'tcas', 'tret', 'fgsk', 'fgrd', 'fgrg', 'fgfh', 'fgdg', 'wild', 'shar', 'sror', 'dust', 'gopr', 'plcl', 'sneg', 'ssil', 'wneg', 'wcyc', 'woms', 'wshs', 'wlsd', 'oflg', 'tgrh', 'pspd', 'hslv', 'pnvl'}

def item_list(m, j):
    """AW_AddItem calls: River Armory legendaries first, then marketplace items (costs from war3map.w3t)"""
    from w3t import parse
    items = parse(m.read('war3map.w3t'))
    fn = j[j.index('function RandomCustomItem'):]
    fn = fn[:fn.index('endfunction')]
    legend = list(dict.fromkeys(re.findall(r"return '(\w{4})'", fn)))
    pool = list(dict.fromkeys(re.findall(r"set mkPool\[\d+\] = '(\w{4})'", j)))
    out = []
    for i in legend + pool:
        r = items.get(i)
        if not r or r.get('igol') is None:
            continue
        # only real combat items: skip cheap trinkets and utility/summon toys
        if i not in legend and (r.get('igol', 0) < 300 or r.get('_base') in USELESS):
            continue
        out.append("    call AW_AddItem('%s', %d, %d)" % (i, r.get('igol', 0), r.get('ilum', 0)))
    nleg = sum(1 for i in legend if items.get(i, {}).get('igol') is not None)
    print('shop items:', len(out), 'legendary:', nleg)
    out.append('    set awLegendN = %d' % nleg)
    return chr(10).join(out)

def build(src, dst, label=None, last=None):
    """last: where the finished script goes for the check (default last_war3map.j; install_all.py builds several maps
    side by side, each with its own)"""
    m = MPQ(src)
    j = m.read('war3map.j').decode('utf-8')
    j = patch_script(j)
    j = sub1(j, 'call SetPlayerState(Player(i), PLAYER_STATE_FOOD_CAP_CEILING, 500)', 'call SetPlayerState(Player(i), PLAYER_STATE_FOOD_CAP_CEILING, 300)')
    j = j.replace('//@@ITEMS@@', item_list(m, j))
    replace = {'war3map.j': j.encode('utf-8')}
    # gameplay constant "Food limit" (the trigger-set ceiling alone may be clamped by it)
    assert 'war3mapMisc.txt' not in m.listfile()
    sys.path.insert(0, HERE)
    import dn_data
    import vw_data
    import kx_data
    replace['war3mapMisc.txt'] = b'[Misc]' + bytes([13, 10]) + b'FoodCeiling=300' + bytes([13, 10]) + b'MaxHeroLevel=20' + bytes([13, 10]) + b'UpkeepUsage=200,250,280,10000,10000,10000,10000,10000,10000,10000' + bytes([13, 10]) + b'UpkeepGoldTax=0.00,0.30,0.60,0.80,0.80,0.80,0.80,0.80,0.80,0.80' + bytes([13, 10]) + b'MaxUnitSpeed=%d' % kx_data.MAX_UNIT_SPEED + bytes([13, 10])
    replace['war3map.w3a'], replace['war3map.w3u'] = dn_data.apply(m.read('war3map.w3a'), m.read('war3map.w3u'))
    # Varian Wrynn: Regal Presence, the Emperor of Mankind units and the Heart / Soul of Mankind
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3t'], replace['war3map.imp']) = vw_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], m.read('war3map.w3t'), m.read('war3map.imp'))
    import lv_data
    replace['war3map.w3a'], replace['war3map.w3u'] = lv_data.apply(replace['war3map.w3a'], replace['war3map.w3u'])
    # Kyrestia and Xavius: new abilities, the Terrified buff, the spell models from the user's spell maps
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3h'], replace['war3map.imp'], kx_files) = kx_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], m.read('war3map.w3h'), replace['war3map.imp'])
    replace.update(kx_files)
    # Gul'dan (was Prince Keleseth): the four spells, the hero's look, the demons of the Skull
    import gd_data
    replace['war3map.w3a'], replace['war3map.w3u'] = gd_data.apply(replace['war3map.w3a'], replace['war3map.w3u'])
    # altar / tavern heroes: their innates, the slow and the other helpers, the Slowed buff (bz_data.py)
    import bz_data
    replace['war3map.w3a'], replace['war3map.w3h'] = bz_data.apply(replace['war3map.w3a'], replace['war3map.w3h'])
    # 2026-12-20: every hero an altar trains or a Hall sells requires the hero slot RHL1, which hl_code.j opens and
    # closes, so the game greys the hero buttons out at the limit (hl_data.py)
    import hl_data                  # puts MapGen on the path
    import gamedata
    gamedata.keep = True            # the game's tables read from here on stay in ref_124 for machines without the game
    w3q = replace.get('war3map.w3q') or (m.read('war3map.w3q') if 'war3map.w3q' in m.listfile() else None)
    # 2026-12-27: heroes are hired at the Tavern and the Halls as at the Tavern of the stock melee maps, by all nine races
    replace['war3map.w3u'] = hl_data.tavern(replace['war3map.w3u'])
    replace['war3mapMisc.txt'] = hl_data.misc(replace['war3mapMisc.txt'])
    replace['war3map.w3u'], replace['war3map.w3q'], _ = hl_data.apply(replace['war3map.w3u'], w3q)
    # hero spells grow with the main attribute (ss_data.py) - last, so it sees every ability the layers above made
    import ss_data
    j, n_ss = ss_data.inject(replace['war3map.j'].decode('utf-8'), replace['war3map.w3a'])
    # 2026-12-16: the ~40 damage triggers of the modules and layers become a few dispatcher triggers (dm_data.py) -
    # after everything else that adds script code
    import dm_data
    dm_left = []
    j, n_dm = dm_data.merge(j, dm_left)
    for line in dm_left:
        print('note: damage dispatcher: ' + line)
    # 2026-12-18: every "a unit enters the map" trigger shares ONE map-wide region (rg_data.py) - some 30 regions of
    # their own broke the ground pathing on these 256 x 256 maps (units jumped about, workers could not mine)
    import rg_data
    rg_left = []
    j, n_rg = rg_data.merge(j, rg_left)
    for line in rg_left:
        print('note: map-wide region: ' + line)
    # 2026-12-20: every pause goes through PZ_Ex / PZ_P (pz_data.py), and a hold of a player's unit that is 20 s old
    # is lifted and noted - heroes were sometimes left standing for good with an empty command card
    import pz_data
    pz_left = []
    j, n_pz = pz_data.merge(j, pz_left)
    for line in pz_left:
        print('note: pause guard: ' + line)
    # 2026-12-20: the Void, a 5th race picked with Handicap 90% in the lobby (vd_data.py, vd_code.j, vd_assets.py;
    # tested in AIWarDebug through vd_debug.py, which shares inject() / unfix_players() with this step)
    import vd_debug, vd_data, vd_assets
    j = vd_debug.inject(j, debug=False)
    w3q = replace.get('war3map.w3q') or (m.read('war3map.w3q') if 'war3map.w3q' in m.listfile() else None)
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3b']) = vd_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], w3q, replace.get('war3map.w3b') or m.read('war3map.w3b'))
    # the Void heroes need the hero slot too: hl_data again (idempotent)
    replace['war3map.w3u'], replace['war3map.w3q'], _ = hl_data.apply(replace['war3map.w3u'], replace['war3map.w3q'])
    replace['war3map.w3i'] = vd_debug.unfix_players(m.read('war3map.w3i'))
    vd_files = vd_assets.files()
    probs = vd_assets.check(vd_files)
    if probs:
        raise SystemExit('Void model problems:\n  ' + '\n  '.join(probs[:30]))
    # 2026-12-23: the Highborne, a 6th race picked with Handicap 80% (hb_data.py, hb_code.j, hb_assets.py; tested in
    # AIWarDebug through hb_debug.py, which shares inject() and case_clashes() with this step)
    import hb_debug, hb_data, hb_assets
    j = hb_debug.inject(j)
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h']) = hb_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'])
    replace['war3map.w3u'], replace['war3map.w3q'], _ = hl_data.apply(replace['war3map.w3u'], replace['war3map.w3q'])
    clash = hb_debug.case_clashes(replace['war3map.w3u'], replace['war3map.w3a'], replace['war3map.w3q'],
                                  replace.get('war3map.w3t') or m.read('war3map.w3t'), replace['war3map.w3h'])
    if clash:
        raise SystemExit('object ids that differ only in letter case (the game mixes their data):\n  ' + '\n  '.join(clash))
    hb_files = hb_assets.files()
    probs = hb_assets.check(hb_files)
    if probs:
        raise SystemExit('Highborne model problems:\n  ' + '\n  '.join(probs[:30]))
    # 2026-12-24: the Naga, a 7th race picked with Handicap 70% (ng_data.py, ng_code.j, ng_assets.py; tested in
    # AIWarDebug through ng_debug.py, which shares inject() with this step)
    import ng_debug, ng_data, ng_assets
    j = ng_debug.inject(j)
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'],
     replace['war3map.w3t']) = ng_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'],
        replace.get('war3map.w3t') or m.read('war3map.w3t'))
    replace['war3map.w3u'], replace['war3map.w3q'], _ = hl_data.apply(replace['war3map.w3u'], replace['war3map.w3q'])
    clash = hb_debug.case_clashes(replace['war3map.w3u'], replace['war3map.w3a'], replace['war3map.w3q'],
                                  replace.get('war3map.w3t') or m.read('war3map.w3t'), replace['war3map.w3h'])
    if clash:
        raise SystemExit('object ids that differ only in letter case (the game mixes their data):\n  ' + '\n  '.join(clash))
    ng_files = ng_assets.files()
    probs = ng_assets.check(ng_files)
    if probs:
        raise SystemExit('Naga model problems:\n  ' + '\n  '.join(probs[:30]))
    # 2026-12-25: the Nerubians, an 8th race picked with Handicap 60% (nb_data.py, nb_code.j, nb_assets.py; tested in
    # AIWarDebug through nb_debug.py, which shares inject() with this step)
    import nb_debug, nb_data, nb_assets
    j = nb_debug.inject(j)
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'],
     replace['war3map.w3t']) = nb_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'],
        replace['war3map.w3t'])
    replace['war3map.w3u'], replace['war3map.w3q'], _ = hl_data.apply(replace['war3map.w3u'], replace['war3map.w3q'])
    clash = hb_debug.case_clashes(replace['war3map.w3u'], replace['war3map.w3a'], replace['war3map.w3q'],
                                  replace['war3map.w3t'], replace['war3map.w3h'])
    if clash:
        raise SystemExit('object ids that differ only in letter case (the game mixes their data):\n  ' + '\n  '.join(clash))
    nb_files = nb_assets.files()
    probs = nb_assets.check(nb_files)
    if probs:
        raise SystemExit('Nerubian model problems:\n  ' + '\n  '.join(probs[:30]))
    # 2026-12-26: the High Elves, a 9th race picked with Handicap 50% (he_data.py, he_code.j, he_assets.py; tested in
    # AIWarDebug through he_debug.py, which shares inject() with this step)
    import he_debug, he_data, he_assets
    j = he_debug.inject(j)
    (replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'],
     replace['war3map.w3t']) = he_data.apply(
        replace['war3map.w3a'], replace['war3map.w3u'], replace['war3map.w3q'], replace['war3map.w3h'],
        replace['war3map.w3t'])
    replace['war3map.w3u'], replace['war3map.w3q'], _ = hl_data.apply(replace['war3map.w3u'], replace['war3map.w3q'])
    clash = hb_debug.case_clashes(replace['war3map.w3u'], replace['war3map.w3a'], replace['war3map.w3q'],
                                  replace['war3map.w3t'], replace['war3map.w3h'])
    if clash:
        raise SystemExit('object ids that differ only in letter case (the game mixes their data):\n  ' + '\n  '.join(clash))
    probs = hl_data.problems(replace['war3map.w3u'], replace['war3mapMisc.txt'])
    if probs:
        raise SystemExit('heroes not hired as in the stock maps:\n  ' + '\n  '.join(probs[:30]))
    # 2026-12-26: the last word on the abilities: every level is filled in and no timer is 0, which the game takes for
    # "for ever" (lf_data.py; heroes put to sleep stayed out of control)
    import lf_data
    lf_done = []
    replace['war3map.w3a'] = lf_data.apply(replace['war3map.w3a'], lf_done)
    print('levels filled in: %d fields of %d abilities' % (len(lf_done), len(set(x[0] for x in lf_done))))
    he_files = he_assets.files()
    probs = he_assets.check(he_files)
    if probs:
        raise SystemExit('High Elf model problems:\n  ' + '\n  '.join(probs[:30]))
    # 2026-12-23: computers can play the new races (Handicap 90% / 80% / 70% / 60% / 50% on their slot): the economy manager
    # in the map script (ra_code.j, ra_data.py) and Scripts\\void.ai / highborne.ai / naga.ai / nerubian.ai / highelf.ai for
    # the army (gen_ai.py)
    import ra_data
    j = ra_data.inject(j, replace['war3map.w3u'], replace['war3map.w3q'])
    # 2026-12-27: what every hero can learn, so that a hero past level 10 keeps the skill points he has not spent (lv_code.j)
    j = lv_data.skills(j, replace['war3map.w3u'], replace['war3map.w3a'])
    vd_files.update(hb_files)
    vd_files.update(ng_files)
    vd_files.update(nb_files)
    vd_files.update(he_files)
    # 2026-12-27: every race sees a console of its own (hud_data.py, hud_code.j)
    import hud_data
    j = hud_data.inject(j)
    vd_files.update(hud_data.files())
    for k in sorted(vd_files):
        replace['war3map.imp'] = vw_data.imp_add(replace['war3map.imp'], k)
    replace.update(vd_files)
    replace['war3map.j'] = j.encode('utf-8')
    if not kx_data.have_files():
        print('note: the spell maps in %s are missing - Xavius\'s spells use built-in models' % kx_data.SKILL)
    if vw_data.have_model():
        replace[vw_data.MODEL_ARC] = vw_data.model_bytes()
    else:
        print('note: %s is missing - the Emperor keeps the model of his base unit' % vw_data.MODEL_SRC)
    for r in ('human', 'orc', 'undead', 'elf', 'void', 'highborne', 'naga', 'nerubian', 'highelf'):
        replace['Scripts\\%s.ai' % r] = open(os.path.join(HERE, 'out', r + '.ai'), 'rb').read()
    if label:
        w3i = replace.get('war3map.w3i') or m.read('war3map.w3i')
        old = re.search(r'call SetMapName\("([^"]+)"\)', j).group(1)
        new = label + ' ' + old
        w3i, j2, _ = rename(w3i, j, m.data[:512], old, new)
        replace['war3map.j'] = j2.encode('utf-8')
        replace['war3map.w3i'] = w3i
    # write a temp file and rename: opening last_war3map.j with 'w' (truncate) fails with errno 22 while an
    # editor / file watcher holds it, and install_all.py rewrites it 12 times in a row
    last = last or os.path.join(HERE, 'last_war3map.j')
    for attempt in range(6):
        try:
            with open(last + '.tmp', 'w', encoding='utf-8', newline='') as fh:
                fh.write(replace['war3map.j'].decode('utf-8'))
            os.replace(last + '.tmp', last)
            break
        except OSError:
            if attempt == 5:
                raise
            time.sleep(0.5)
    # 2026-12-25: nine races are more than the 100 MB GitHub takes: the art is stored a little tighter in the map (tight.py)
    import tight
    return mpqwrite.build(src, dst, tight.into(m, replace, replace['war3map.w3u']))

if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
