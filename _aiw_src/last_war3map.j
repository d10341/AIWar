//===========================================================================
//  Whispering Wilds 6v6 - AI Wars
//  Warcraft III: The Frozen Throne 1.24e  -  6 vs 6, up to 12 players
//  Generated script
//===========================================================================

globals
    trigger gg_trg_Melee_Initialization = null
    string  array tierName
    string  array tierDesc
    real    array tierHP
    real    array tierXP
    real    array tierGold
    integer array tierStartGold
    integer array tierStartLumber
    integer teamTier0 = 3
    integer teamTier1 = 3
    integer array gGathered
    integer array lGathered
    player  hostPlayer = null
    integer hostId = -1
    dialog  dlgA = null
    dialog  dlgB = null
    button  array btnA
    button  array btnB
    trigger trgA = null
    trigger trgB = null
    timer   tmDlg = null
    integer dlgStage = 0
    weathereffect wxRays = null
    real    array spawnX
    real    array spawnY
    real    array siteX
    real    array siteY
    integer siteCount = 0
    integer spawnHalf0 = 0
    weathereffect wxMist = null
    weathereffect array wxMore
    integer wxMoreCount = 0
    boolean cornerMode = false
    boolean spawnAny = false
    real    array cornX
    real    array cornY
    integer array teamCorner
    string  array cornerName
    boolean wxOn = true
    trigger trgDrop = null
    integer vaultCount = 0
    real    array vaultX
    real    array vaultY
    unit    array vaultChest
    integer array vaultAlive
    boolean array vaultReady
    real    array vaultDmg
    trigger trgVaultHit = null
    trigger trgVaultDie = null
    trigger trgVaultOpen = null
    trigger trgVaultPick = null
    trigger trgVaultDrop = null
    item    array vaultKey
    hashtable vkHT = null
    integer array mkPool
    unit    array mkUnit
    integer mkCount = 0
    integer array mkStock
    integer array mkSuper
    integer array mkDivine
    hashtable divHT = null
    trigger trgAvatarDie = null
    // ---- Lich King spellpack (Maker)
    hashtable udg_CI_Hash= null
    real array udg_CI_Reals
    group udg_CI_Group= null
    group udg_CI_SFX_Group= null
    unit udg_Temp_Unit_1= null
    real udg_Temp_Real_1= 0
    real udg_Temp_Real_3= 0
    location udg_Temp_Loc_1= null
    real udg_Temp_Real_2= 0
    group udg_Temp_Group_1= null
    unit udg_Temp_Unit_2= null
    location udg_Temp_Loc_2= null
    group udg_CI_Frozen= null
    hashtable udg_DW_Hash= null
    real array udg_DW_Reals
    unit udg_Temp_Unit_3= null
    group udg_DW_Group= null
    group udg_DW_Effects= null
    location udg_Temp_Loc_3= null
    integer udg_Temp_Integer_1= 0
    real udg_Temp_Real_4= 0
    real udg_Temp_Real_5= 0
    group udg_DR_Group= null
    hashtable udg_DR_Hash= null
    real array udg_DR_Reals
    hashtable udg_FH_Hash= null
    group udg_FH_Group= null
    integer udg_Temp_Integer_2= 0
    hashtable udg_NW_Hash= null
    lightning udg_Temp_Lightning_1= null
    group udg_Temp_Group_2= null
    group udg_NW_Loop= null
    integer udg_loopA= 0
    string udg_Temp_String_1
    location udg_Temp_Loc_4= null
    real array udg_NW_Reals
    string udg_NW_Lightning
    hashtable udg_MI_Hash= null
    group udg_MI_Group= null
    string udg_MI_Lightning
    integer udg_MI_Unit_Type= 0
    real array udg_MI_Reals
    group udg_FH_Loop_Group_1= null
    real array udg_FH_Reals
    real udg_Temp_Real_6= 0
    group udg_DR_Dummy_Group= null
    group udg_FH_Charge_Group= null
    group udg_FH_Knockback_Group= null
    group udg_FH_Loop_Group_2= null
    hashtable udg_Terrain_Hash= null
    group udg_CI_Dummies= null
    integer array udg_CI_Terrain_Types
    unit udg_Teleporter= null
    integer udg_FH_Unit_Type= 0
    group udg_NW_Dummies= null
    trigger gg_trg_DW_Initialize= null
    trigger gg_trg_Distortion_Wave= null
    trigger gg_trg_DW_Ground_Effects= null
    trigger gg_trg_DW_Burn= null
    trigger gg_trg_DR_Initialize= null
    trigger gg_trg_Distort_Reality= null
    trigger gg_trg_DR_Loop= null
    trigger gg_trg_FH_Init_Hash= null
    trigger gg_trg_FH_Increase_Level= null
    trigger gg_trg_Frostmournes_Hunger= null
    trigger gg_trg_FH_Loop= null
    trigger gg_trg_FH_Knockback= null
    trigger gg_trg_FH_Freeze= null
    trigger gg_trg_FH_Attack= null
    trigger gg_trg_FH_Pick_Units= null
    trigger gg_trg_MI_Initialize= null
    trigger gg_trg_Mens_Imperium= null
    trigger gg_trg_MI_Loop= null
    trigger gg_trg_NW_Initialize= null
    trigger gg_trg_Northrends_Wrath= null
    trigger gg_trg_NW_Loop= null
    trigger gg_trg_Contages_Insanctus_Initialize= null
    trigger gg_trg_Contages_Insanctus_Activate= null
    trigger gg_trg_Contages_Insanctus_Deactivate= null
    trigger gg_trg_Contages_Insanctus_Pulse= null
    trigger gg_trg_Contages_Insanctus_SFX_Move= null
    trigger gg_trg_Contages_Insanctus_Dummy_SFX_Remove= null
    trigger gg_trg_Contages_Insanctus_Freeze= null
    trigger gg_trg_Contages_insanctus_Terrain_Change= null
    // ---- Magni / Xal'atath (DD Universal Pack spells, rewritten)
    hashtable DX_HT = null
    group DX_Algid = null
    // ---- Drakuru / Blademistress / Zarah'Shar
    hashtable H3_HT = null
    // ---- Deathrose stances
    group DR_G = null
    integer array DR_S
    integer array DR_A
    boolean array DR_Alt
    // ---- King Varian
    hashtable VR_HT = null
    timer VR_Clock = null
    // ---- Elune / Ragnok / Ysera
    hashtable H4_HT = null
    // ---- Hall of Legends II heroes
    hashtable H6_HT = null
    // ---- Hall of Legends II heroes (Anya, Gathios, Malande)
    hashtable H7_HT = null
    // ---- Alexstrasza (heroes12.py)
    hashtable AX_HT = null
    unit array AX_Soul
    unit AX_PullC = null
    group AX_Heroes = null
    // ---- Zovaal unsealing
    hashtable ZV_HT = null
    trigger trgZvShadow = null
    // ---- Xal'atath Voidflame stance
    hashtable VF_HT = null
    hashtable VF_HD = null
    trigger trgVfVoid = null
    group VF_G = null
    integer array VF_S
    integer array VF_A
    boolean array VF_Alt
    // ---- AI Commander ----
    boolean cmOn = true
    real    cmT = 0.0
    integer cmTick = 0
    integer cmoAtk = 0
    integer cmoSmart = 0
    integer cmoStop = 0
    integer cmoMove = 0
    integer cmoHold = 0
    integer array cmLvl
    integer array cmTLvl
    group   array cmG
    integer array cmSqSt
    real    array cmSqTX
    real    array cmSqTY
    unit    array cmSqTU
    real    array cmSqSince
    real    array cmSqIssue
    real    array cmSqUntil
    real    array cmSqUX
    real    array cmSqUY
    integer array cmSqN
    real    array cmSqPow
    real    array cmSqSX
    real    array cmSqSY
    real    array cmSqCX
    real    array cmSqCY
    integer array cmResN
    real    array cmResPow
    real    array cmStX
    real    array cmStY
    real    array cmCool
    real    array cmThrP
    real    array cmThrX
    real    array cmThrY
    unit    array cmU
    integer array cmUS
    integer cmUN = 0
    integer cmCurT = 0
    unit    array cmThU
    real    array cmThX
    real    array cmThY
    integer array cmThTeam
    real    array cmThDef
    integer cmThN = 0
    integer cmPickA = -1
    integer cmPickE = -1
    real    cmWX = 0.0
    real    cmWY = 0.0
    integer array navMask
    real    array navX
    real    array navY
    real    array navCost
    integer array navDist
    integer array navSlotTgt
    integer array navSlotSt
    integer array navQ
    boolean array navInQ
    integer array navDX
    integer array navDY
    integer array navPow
    string  array navRow
    integer navQH = 0
    integer navQT = 0
    integer navQC = 0
    integer navBuild = -1
    real    navOX = 0.0
    real    navOY = 0.0
    integer chN = 0
    integer array chHero
    integer array chAb
    string  array chOrd
    integer array chKind
    real    array chRng
    integer array chLvMax
    integer array chLvReq
    unit    array chU
    real    array chDeadT
    real    array chLast
    integer array chBlk
    unit    moNew = null
    timer   moClock = null
    unit    array moU
    integer array moGold
    integer array moRef
    unit    jxNew = null
    timer   jxClock = null
    trigger trgJxDmg = null
    boolean jxBusy = false
    unit    array jxU
    real    array jxStance
    real    array jxCol
    integer cmStage = 0
    boolean cmArmy = false
    // ---- AW: team commander that talks to the AIWar AI scripts through CommandAI ----
    boolean awOn = true
    boolean awSolo = false
    integer array awGrp
    integer array awGN
    integer array awGLvl
    integer array awGSt
    integer array awGRole
    real    array awGPow
    real    array awGCX
    real    array awGCY
    real    array awGRX
    real    array awGRY
    real    array awGTX
    real    array awGTY
    real    array awGSince
    real    array awGNear
    real    array awGEnemy
    integer array awWave
    real    array awWaveT
    real    array awCool
    real    array awFeintPow
    integer array awSentC
    integer array awSentD
    real    array awSentT
    integer array awFoodPeak
    string  array awLog
    integer awLogN = 0
    integer awLogHead = 0
    integer awCurT = 0
    integer awWaves = 0
    integer awRetreats = 0
    integer awFeints = 0
    integer awHelps = 0
    unit    array awHall
    integer awHallN = 0
    integer array awGVault
    real    array awGStartPow
    integer array awItem
    integer array awItemGold
    integer array awItemLum
    integer awItemN = 0
    integer awLegendN = 0
    integer awBuys = 0
    real    array awBuyT
    boolean array awNoCreep
    boolean awMicro = true
    integer array awGCmd
    real    array awGCmdX
    real    array awGCmdY
    integer awMicroP = 0
    integer awMicroTick = 0
    integer awFocus = 0
    real    array awMcX
    real    array awMcY
    unit    array awMcT
    integer awVaultRaids = 0
    // ---- DN2: Denathrius, Count of Death
    unit    array dnH
    real    array dnRaise
    group   dnBuf = null
    integer dnTick = 0
hashtable LV_HT = null
    // ---- VW: Varian Wrynn - Regal Presence and the trial of the Emperor of Mankind
    hashtable VW_HT = null
    group   VW_Heroes = null
    group   VW_Aura = null
    group   VW_Burn = null
    group   VW_Bear = null
    group   VW_Keep = null
    group   VW_Enum = null
    trigger VW_TrgDie = null
    integer VW_Hard = 0
    boolean VW_Busy = false
    integer VW_Phase = 0
    integer VW_NT = 0
    integer array VW_TFood
    integer array VW_TUnit
    integer array VW_TItem
    string  array VW_TIn
    string  array VW_TOut
    boolean array VW_TPure
    integer VW_NH = 0
    integer array VW_HId
    real    array VW_HArm
    real    array VW_HDmg
    real    array VW_HStr
    real    array VW_HAll
    integer array VW_HAArm
    integer array VW_HADmg
    integer array VW_HAAs
    integer array VW_HABld
    string  array VW_HName
    integer array VW_WArm
    integer array VW_WDmg
    integer array VW_WAs
    integer array VW_WBld
    integer array VW_PCode
// Kyrestia (Guardian, splash, ascension) and Xavius (new kit, Lord of the Night, corruption) - kx_code.j
hashtable KX_HT = null
hashtable KX_OH = null
group KX_Ky = null
group KX_Xv = null
group KX_Enum = null
group KX_Enum2 = null
group KX_Spl = null
group KX_DPA = null
group KX_DPE = null
group KX_FearOld = null
group KX_FearNew = null
group KX_CorOld = null
group KX_CorNew = null
group KX_LitOld = null
group KX_LitNew = null
group KX_Panic = null
group KX_Burn = null
boolean KX_Busy = false
location KX_Loc = null
integer KX_Tick = 0
unit array KX_KyOf
unit array KX_A
real array KX_CCh
real array KX_CMul
real array KX_DPDmg
real array KX_DPMana
real array KX_DPDur
real array KX_SRDmg
integer KX_SRn = 0
effect array KX_SRe
unit array KX_SRc
real array KX_SRx
real array KX_SRy
real array KX_SRa
real array KX_SRr
real array KX_SRw
real array KX_SRd
group array KX_SRg
integer KX_Pn = 0
effect array KX_Pe
unit array KX_Pc
unit array KX_Pt
real array KX_Px
real array KX_Py
real array KX_Pa
real array KX_Pdc
integer KX_On = 0
integer array KX_Oid
integer KX_NextId = 0
endglobals

function InitGlobals takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        set gGathered[i] = 0
        set lGathered[i] = 0
        set i = i + 1
    endloop
    set tierName[1] = "Rookie"
    set tierDesc[1] = "AI has 60% health and 40% less income"
    set tierHP[1] = 0.60
    set tierXP[1] = 0.50
    set tierGold[1] = -0.40
    set tierStartGold[1] = 0
    set tierStartLumber[1] = 0
    set tierName[2] = "Easy"
    set tierDesc[2] = "AI has 80% health and 20% less income"
    set tierHP[2] = 0.80
    set tierXP[2] = 0.75
    set tierGold[2] = -0.20
    set tierStartGold[2] = 0
    set tierStartLumber[2] = 0
    set tierName[3] = "Normal"
    set tierDesc[3] = "Standard AI"
    set tierHP[3] = 1.00
    set tierXP[3] = 1.00
    set tierGold[3] = 0.00
    set tierStartGold[3] = 0
    set tierStartLumber[3] = 0
    set tierName[4] = "Hard"
    set tierDesc[4] = "AI earns +25% resources, 1.25x hero XP"
    set tierHP[4] = 1.00
    set tierXP[4] = 1.25
    set tierGold[4] = 0.25
    set tierStartGold[4] = 300
    set tierStartLumber[4] = 150
    set tierName[5] = "Expert"
    set tierDesc[5] = "AI earns +50% resources, 1.5x hero XP"
    set tierHP[5] = 1.00
    set tierXP[5] = 1.50
    set tierGold[5] = 0.50
    set tierStartGold[5] = 600
    set tierStartLumber[5] = 300
    set tierName[6] = "Insane"
    set tierDesc[6] = "AI earns +100% resources, 2x hero XP"
    set tierHP[6] = 1.00
    set tierXP[6] = 2.00
    set tierGold[6] = 1.00
    set tierStartGold[6] = 1000
    set tierStartLumber[6] = 500
    set tierName[7] = "Nightmare"
    set tierDesc[7] = "AI earns +175% resources, 3x hero XP"
    set tierHP[7] = 1.00
    set tierXP[7] = 3.00
    set tierGold[7] = 1.75
    set tierStartGold[7] = 2000
    set tierStartLumber[7] = 1000
    set tierName[8] = "Hell"
    set tierDesc[8] = "AI earns +300% resources, 4x hero XP"
    set tierHP[8] = 1.00
    set tierXP[8] = 4.00
    set tierGold[8] = 3.00
    set tierStartGold[8] = 4000
    set tierStartLumber[8] = 2000
    set siteX[0] = -3584.0
    set siteY[0] = -12544.0
    set siteX[1] = -13184.0
    set siteY[1] = -12032.0
    set siteX[2] = -9088.0
    set siteY[2] = -6656.0
    set siteX[3] = -6400.0
    set siteY[3] = -640.0
    set siteX[4] = -12544.0
    set siteY[4] = -512.0
    set siteX[5] = -10112.0
    set siteY[5] = 4864.0
    set siteX[6] = -1664.0
    set siteY[6] = 7552.0
    set siteX[7] = -11008.0
    set siteY[7] = 11904.0
    set siteX[8] = -5248.0
    set siteY[8] = 13056.0
    set siteX[9] = 3584.0
    set siteY[9] = 12544.0
    set siteX[10] = 13184.0
    set siteY[10] = 12032.0
    set siteX[11] = 9088.0
    set siteY[11] = 6656.0
    set siteX[12] = 6400.0
    set siteY[12] = 640.0
    set siteX[13] = 12544.0
    set siteY[13] = 512.0
    set siteX[14] = 10112.0
    set siteY[14] = -4864.0
    set siteX[15] = 1664.0
    set siteY[15] = -7552.0
    set siteX[16] = 11008.0
    set siteY[16] = -11904.0
    set siteX[17] = 5248.0
    set siteY[17] = -13056.0
    set siteCount = 9
    set spawnAny = true
    set mkSuper[0] = 'I050'
    set mkSuper[1] = 'I052'
    set mkSuper[2] = 'I054'
    set mkSuper[3] = 'I056'
    set mkSuper[4] = 'I058'
    set mkSuper[5] = 'I150'
    set mkSuper[6] = 'I152'
    set mkSuper[7] = 'I154'
    set mkSuper[8] = 'I156'
    set mkSuper[9] = 'I158'
    set mkSuper[10] = 'I15A'
    set mkSuper[11] = 'I051'
    set mkSuper[12] = 'I053'
    set mkSuper[13] = 'I055'
    set mkSuper[14] = 'I057'
    set mkSuper[15] = 'I059'
    set mkSuper[16] = 'I151'
    set mkSuper[17] = 'I153'
    set mkSuper[18] = 'I155'
    set mkSuper[19] = 'I157'
    set mkSuper[20] = 'I159'
    set mkSuper[21] = 'I15B'
    set mkPool[0] = 'I024'
    set mkPool[1] = 'I026'
    set mkPool[2] = 'I031'
    set mkPool[3] = 'I03B'
    set mkPool[4] = 'I03D'
    set mkPool[5] = 'I03F'
    set mkPool[6] = 'I115'
    set mkPool[7] = 'I124'
    set mkPool[8] = 'I135'
    set mkPool[9] = 'I140'
    set mkPool[10] = 'I010'
    set mkPool[11] = 'I012'
    set mkPool[12] = 'I029'
    set mkPool[13] = 'I02E'
    set mkPool[14] = 'I03E'
    set mkPool[15] = 'I102'
    set mkPool[16] = 'I112'
    set mkPool[17] = 'I119'
    set mkPool[18] = 'I137'
    set mkPool[19] = 'I145'
    set mkPool[20] = 'I018'
    set mkPool[21] = 'I01C'
    set mkPool[22] = 'I032'
    set mkPool[23] = 'I033'
    set mkPool[24] = 'I03A'
    set mkPool[25] = 'I101'
    set mkPool[26] = 'I108'
    set mkPool[27] = 'I111'
    set mkPool[28] = 'I147'
    set mkPool[29] = 'I149'
    set mkPool[30] = 'I027'
    set mkPool[31] = 'I036'
    set mkPool[32] = 'I037'
    set mkPool[33] = 'I103'
    set mkPool[34] = 'I109'
    set mkPool[35] = 'I110'
    set mkPool[36] = 'I118'
    set mkPool[37] = 'I123'
    set mkPool[38] = 'I127'
    set mkPool[39] = 'I134'
    set mkPool[40] = 'I019'
    set mkPool[41] = 'I01E'
    set mkPool[42] = 'I028'
    set mkPool[43] = 'I02C'
    set mkPool[44] = 'I02F'
    set mkPool[45] = 'I105'
    set mkPool[46] = 'I125'
    set mkPool[47] = 'I128'
    set mkPool[48] = 'I138'
    set mkPool[49] = 'I142'
    set mkPool[50] = 'I016'
    set mkPool[51] = 'I01B'
    set mkPool[52] = 'I01D'
    set mkPool[53] = 'I01F'
    set mkPool[54] = 'I022'
    set mkPool[55] = 'I038'
    set mkPool[56] = 'I040'
    set mkPool[57] = 'I041'
    set mkPool[58] = 'I131'
    set mkPool[59] = 'I148'
    set mkPool[60] = 'I014'
    set mkPool[61] = 'I01A'
    set mkPool[62] = 'I025'
    set mkPool[63] = 'I02A'
    set mkPool[64] = 'I034'
    set mkPool[65] = 'I113'
    set mkPool[66] = 'I116'
    set mkPool[67] = 'I122'
    set mkPool[68] = 'I133'
    set mkPool[69] = 'I146'
    set mkPool[70] = 'I013'
    set mkPool[71] = 'I02B'
    set mkPool[72] = 'I030'
    set mkPool[73] = 'I035'
    set mkPool[74] = 'I03C'
    set mkPool[75] = 'I100'
    set mkPool[76] = 'I117'
    set mkPool[77] = 'I139'
    set mkPool[78] = 'I141'
    set mkPool[79] = 'I143'
    set mkPool[80] = 'I020'
    set mkPool[81] = 'I021'
    set mkPool[82] = 'I023'
    set mkPool[83] = 'I104'
    set mkPool[84] = 'I106'
    set mkPool[85] = 'I107'
    set mkPool[86] = 'I114'
    set mkPool[87] = 'I121'
    set mkPool[88] = 'I126'
    set mkPool[89] = 'I132'
    set mkPool[90] = 'I011'
    set mkPool[91] = 'I015'
    set mkPool[92] = 'I017'
    set mkPool[93] = 'I02D'
    set mkPool[94] = 'I039'
    set mkPool[95] = 'I120'
    set mkPool[96] = 'I129'
    set mkPool[97] = 'I130'
    set mkPool[98] = 'I136'
    set mkPool[99] = 'I144'
    set mkDivine[0] = 'I160'
    set mkDivine[1] = 'I161'
    set mkDivine[2] = 'I162'
    set mkDivine[3] = 'I163'
    set mkDivine[4] = 'I164'
endfunction

//---------------------------------------------------------------------------
//  helpers
//---------------------------------------------------------------------------
function TeamOf takes integer id returns integer
    if id < 6 then
        return 0
    endif
    return 1
endfunction

function IsAIPlayer takes integer id returns boolean
    return GetPlayerSlotState(Player(id)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(id)) == MAP_CONTROL_COMPUTER
endfunction

function IsHumanPlayer takes integer id returns boolean
    return GetPlayerSlotState(Player(id)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerController(Player(id)) == MAP_CONTROL_USER
endfunction

function TierOfTeam takes integer team returns integer
    if team == 0 then
        return teamTier0
    endif
    return teamTier1
endfunction

function Msg takes string s returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call DisplayTimedTextToPlayer(Player(i), 0.0, 0.0, 22.0, s)
        endif
        set i = i + 1
    endloop
endfunction

function MsgTo takes player p, string s returns nothing
    call DisplayTimedTextToPlayer(p, 0.0, 0.0, 15.0, s)
endfunction

function ApplyAllTiers takes nothing returns nothing
    local integer i = 0
    local integer t
    loop
        exitwhen i > 11
        if IsAIPlayer(i) then
            set t = TierOfTeam(TeamOf(i))
            call SetPlayerHandicap(Player(i), tierHP[t])
            call SetPlayerHandicapXP(Player(i), tierXP[t])
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  AI income bonus / tax: every few seconds compare "gathered" counters
//---------------------------------------------------------------------------
function EconomyTick takes nothing returns nothing
    local integer i = 0
    local integer t
    local integer g
    local integer l
    local integer bonus
    local integer cur
    loop
        exitwhen i > 11
        if IsAIPlayer(i) then
            set t = TierOfTeam(TeamOf(i))
            set g = GetPlayerState(Player(i), PLAYER_STATE_GOLD_GATHERED)
            set l = GetPlayerState(Player(i), PLAYER_STATE_LUMBER_GATHERED)
            if tierGold[t] != 0.0 then
                set bonus = R2I(I2R(g - gGathered[i]) * tierGold[t])
                set cur = GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + bonus
                if cur < 0 then
                    set cur = 0
                endif
                call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, cur)
                set bonus = R2I(I2R(l - lGathered[i]) * tierGold[t])
                set cur = GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER) + bonus
                if cur < 0 then
                    set cur = 0
                endif
                call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER, cur)
            endif
            set gGathered[i] = g
            set lGathered[i] = l
        endif
        set i = i + 1
    endloop
endfunction

function GiveTierStartBonus takes nothing returns nothing
    local integer i = 0
    local integer t
    loop
        exitwhen i > 11
        if IsAIPlayer(i) then
            set t = TierOfTeam(TeamOf(i))
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + tierStartGold[t])
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER) + tierStartLumber[t])
        endif
        set i = i + 1
    endloop
endfunction

function FinishDifficulty takes nothing returns nothing
    call ApplyAllTiers()
    call GiveTierStartBonus()
    call Msg("|cffffcc00AI difficulty set:|r enemy team = |cffff8040" + tierName[TierOfTeam(1 - TeamOf(hostId))] + "|r, your team's AI = |cff80ff80" + tierName[TierOfTeam(TeamOf(hostId))] + "|r.  Change later with |cff00ccff-ai 1-8|r (enemy) and |cff00ccff-ally 1-8|r (allies).")
endfunction

function SetEnemyTier takes integer v returns nothing
    if v < 1 then
        set v = 1
    endif
    if v > 8 then
        set v = 8
    endif
    if TeamOf(hostId) == 0 then
        set teamTier1 = v
    else
        set teamTier0 = v
    endif
endfunction

function SetAllyTier takes integer v returns nothing
    if v < 1 then
        set v = 1
    endif
    if v > 8 then
        set v = 8
    endif
    if TeamOf(hostId) == 0 then
        set teamTier0 = v
    else
        set teamTier1 = v
    endif
endfunction

//---------------------------------------------------------------------------
//  difficulty dialogs (host only)
//---------------------------------------------------------------------------
function OnDialogB takes nothing returns nothing
    local button b = GetClickedButton()
    local integer i = 1
    loop
        exitwhen i > 8
        if b == btnB[i] then
            call SetAllyTier(i)
        endif
        set i = i + 1
    endloop
    set dlgStage = 3
    call PauseTimer(tmDlg)
    call FinishDifficulty()
endfunction

function ShowAllyDialog takes nothing returns nothing
    set dlgStage = 2
    set dlgB = DialogCreate()
    call DialogSetMessage(dlgB, "AI difficulty  -  choose the level of the AI ALLIES on YOUR team (step 2 of 2)")
    set btnB[1] = DialogAddButton(dlgB, "1  -  Rookie   (AI has 60% health and 40% less income)", 49)
    set btnB[2] = DialogAddButton(dlgB, "2  -  Easy   (AI has 80% health and 20% less income)", 50)
    set btnB[3] = DialogAddButton(dlgB, "3  -  Normal   (Standard AI)", 51)
    set btnB[4] = DialogAddButton(dlgB, "4  -  Hard   (AI earns +25% resources, 1.25x hero XP)", 52)
    set btnB[5] = DialogAddButton(dlgB, "5  -  Expert   (AI earns +50% resources, 1.5x hero XP)", 53)
    set btnB[6] = DialogAddButton(dlgB, "6  -  Insane   (AI earns +100% resources, 2x hero XP)", 54)
    set btnB[7] = DialogAddButton(dlgB, "7  -  Nightmare   (AI earns +175% resources, 3x hero XP)", 55)
    set btnB[8] = DialogAddButton(dlgB, "8  -  Hell   (AI earns +300% resources, 4x hero XP)", 56)
    set trgB = CreateTrigger()
    call TriggerRegisterDialogEvent(trgB, dlgB)
    call TriggerAddAction(trgB, function OnDialogB)
    call DialogDisplay(hostPlayer, dlgB, true)
endfunction

function OnDialogA takes nothing returns nothing
    local button b = GetClickedButton()
    local integer i = 1
    loop
        exitwhen i > 8
        if b == btnA[i] then
            call SetEnemyTier(i)
        endif
        set i = i + 1
    endloop
    call ShowAllyDialog()
endfunction

function DlgTimeout takes nothing returns nothing
    if dlgStage == 1 then
        call DialogDisplay(hostPlayer, dlgA, false)
    endif
    if dlgStage == 2 then
        call DialogDisplay(hostPlayer, dlgB, false)
    endif
    if dlgStage < 3 then
        set dlgStage = 3
        call FinishDifficulty()
    endif
endfunction

function ShowEnemyDialog takes nothing returns nothing
    set dlgStage = 1
    set dlgA = DialogCreate()
    call DialogSetMessage(dlgA, "AI difficulty  -  choose the level of the ENEMY AI (step 1 of 2).  Combine with the lobby setting Easy / Normal / Insane.")
    set btnA[1] = DialogAddButton(dlgA, "1  -  Rookie   (AI has 60% health and 40% less income)", 49)
    set btnA[2] = DialogAddButton(dlgA, "2  -  Easy   (AI has 80% health and 20% less income)", 50)
    set btnA[3] = DialogAddButton(dlgA, "3  -  Normal   (Standard AI)", 51)
    set btnA[4] = DialogAddButton(dlgA, "4  -  Hard   (AI earns +25% resources, 1.25x hero XP)", 52)
    set btnA[5] = DialogAddButton(dlgA, "5  -  Expert   (AI earns +50% resources, 1.5x hero XP)", 53)
    set btnA[6] = DialogAddButton(dlgA, "6  -  Insane   (AI earns +100% resources, 2x hero XP)", 54)
    set btnA[7] = DialogAddButton(dlgA, "7  -  Nightmare   (AI earns +175% resources, 3x hero XP)", 55)
    set btnA[8] = DialogAddButton(dlgA, "8  -  Hell   (AI earns +300% resources, 4x hero XP)", 56)
    set trgA = CreateTrigger()
    call TriggerRegisterDialogEvent(trgA, dlgA)
    call TriggerAddAction(trgA, function OnDialogA)
    call DialogDisplay(hostPlayer, dlgA, true)
    set tmDlg = CreateTimer()
    call TimerStart(tmDlg, 40.0, false, function DlgTimeout)
endfunction

function FindHost takes nothing returns nothing
    local integer i = 0
    set hostId = -1
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            set hostId = i
            set hostPlayer = Player(i)
            return
        endif
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  chat commands
//---------------------------------------------------------------------------
function SetZoomFor takes player p, real d returns nothing
    if d < 800.0 then
        set d = 800.0
    endif
    if d > 3600.0 then
        set d = 3600.0
    endif
    if GetLocalPlayer() == p then
        call SetCameraField(CAMERA_FIELD_TARGET_DISTANCE, d, 0.0)
        call SetCameraField(CAMERA_FIELD_FARZ, 7000.0, 0.0)
    endif
endfunction

function Cmd_Zoom takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer v = S2I(SubString(s, 6, StringLength(s)))
    if v > 0 then
        call SetZoomFor(GetTriggerPlayer(), I2R(v))
    endif
endfunction

function Cmd_Ai takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer v = S2I(SubString(s, 4, StringLength(s)))
    if GetPlayerId(GetTriggerPlayer()) != hostId then
        call MsgTo(GetTriggerPlayer(), "|cffff4040Only the host can change the AI difficulty.|r")
        return
    endif
    if v >= 1 and v <= 8 then
        call SetEnemyTier(v)
        call ApplyAllTiers()
        call Msg("|cffffcc00Enemy AI difficulty is now|r |cffff8040" + tierName[v] + "|r  -  " + tierDesc[v])
    endif
endfunction

function Cmd_Ally takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer v = S2I(SubString(s, 6, StringLength(s)))
    if GetPlayerId(GetTriggerPlayer()) != hostId then
        call MsgTo(GetTriggerPlayer(), "|cffff4040Only the host can change the AI difficulty.|r")
        return
    endif
    if v >= 1 and v <= 8 then
        call SetAllyTier(v)
        call ApplyAllTiers()
        call Msg("|cffffcc00Allied AI difficulty is now|r |cff80ff80" + tierName[v] + "|r  -  " + tierDesc[v])
    endif
endfunction

function Cmd_Tiers takes nothing returns nothing
    local integer i = 1
    call MsgTo(GetTriggerPlayer(), "|cffffcc00AI difficulty tiers|r (host: -ai N for enemies, -ally N for allied AI):")
    loop
        exitwhen i > 8
        call MsgTo(GetTriggerPlayer(), "  |cff00ccff" + I2S(i) + "|r  " + tierName[i] + "  -  " + tierDesc[i])
        set i = i + 1
    endloop
endfunction

function Cmd_Weather takes nothing returns nothing
    local integer i
    set wxOn = not wxOn
    call EnableWeatherEffect(wxRays, wxOn)
    call EnableWeatherEffect(wxMist, wxOn)
    set i = 0
    loop
        exitwhen i >= wxMoreCount
        call EnableWeatherEffect(wxMore[i], wxOn)
        set i = i + 1
    endloop
    if wxOn then
        call Msg("Weather effects: |cff80ff80ON|r")
    else
        call Msg("Weather effects: |cffff8040OFF|r")
    endif
endfunction

function Cmd_Help takes nothing returns nothing
    call MsgTo(GetTriggerPlayer(), "|cffffcc00Commands:|r  -zoom N (camera 800-3600)   -ai N / -ally N (host, AI tier 1-8)   -tiers   -weather   -cmd (AI Commander: status, off, on)")
endfunction

function RegisterCommands takes nothing returns nothing
    local trigger tz = CreateTrigger()
    local trigger ta = CreateTrigger()
    local trigger tl = CreateTrigger()
    local trigger tt = CreateTrigger()
    local trigger tw = CreateTrigger()
    local trigger th = CreateTrigger()
    local integer i = 0
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call TriggerRegisterPlayerChatEvent(tz, Player(i), "-zoom ", false)
            call TriggerRegisterPlayerChatEvent(ta, Player(i), "-ai ", false)
            call TriggerRegisterPlayerChatEvent(tl, Player(i), "-ally ", false)
            call TriggerRegisterPlayerChatEvent(tt, Player(i), "-tiers", true)
            call TriggerRegisterPlayerChatEvent(tw, Player(i), "-weather", true)
            call TriggerRegisterPlayerChatEvent(th, Player(i), "-help", true)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(tz, function Cmd_Zoom)
    call TriggerAddAction(ta, function Cmd_Ai)
    call TriggerAddAction(tl, function Cmd_Ally)
    call TriggerAddAction(tt, function Cmd_Tiers)
    call TriggerAddAction(tw, function Cmd_Weather)
    call TriggerAddAction(th, function Cmd_Help)
endfunction

//---------------------------------------------------------------------------
//  creep item drops
//---------------------------------------------------------------------------
function RandomCustomItem takes nothing returns integer
    local integer r = GetRandomInt(0, 11)
    if r == 0 then
        return 'I000'
    endif
    if r == 1 then
        return 'I001'
    endif
    if r == 2 then
        return 'I002'
    endif
    if r == 3 then
        return 'I003'
    endif
    if r == 4 then
        return 'I004'
    endif
    if r == 5 then
        return 'I005'
    endif
    if r == 6 then
        return 'I006'
    endif
    if r == 7 then
        return 'I007'
    endif
    if r == 8 then
        return 'I008'
    endif
    if r == 9 then
        return 'I009'
    endif
    if r == 10 then
        return 'I00A'
    endif
    if r == 11 then
        return 'I00B'
    endif
    return 'I000'
endfunction

function Creep_DropItem takes nothing returns nothing
    local unit u = GetDyingUnit()
    local integer lvl = GetUnitLevel(u)
    local integer lv = 1 + lvl / 2
    local integer id = 0
    local integer r
    local item it = null
    if GetUnitTypeId(u) == 'nrwm' or (lvl >= 6 and GetRandomInt(1, 100) <= 12) then
        // legendary drop (only sold at the River Armory otherwise)
        set it = CreateItem(RandomCustomItem(), GetUnitX(u), GetUnitY(u))
    elseif GetRandomInt(1, 100) <= 20 + lvl * 5 then
        if lv > 8 then
            set lv = 8
        endif
        set r = GetRandomInt(1, 100)
        if r <= 40 then
            set id = ChooseRandomItemEx(ITEM_TYPE_CHARGED, lv)
        elseif r <= 75 then
            set id = ChooseRandomItemEx(ITEM_TYPE_PERMANENT, lv)
        else
            set id = ChooseRandomItemEx(ITEM_TYPE_POWERUP, lv)
        endif
        if id != 0 and id != -1 then
            set it = CreateItem(id, GetUnitX(u), GetUnitY(u))
        endif
    endif
    if it != null then
        call UpdateStockAvailability(it)
    endif
    set it = null
    set u = null
endfunction

//---------------------------------------------------------------------------
//  marketplaces / armories, starting units without heroes
//---------------------------------------------------------------------------
function RandomStatItem takes nothing returns integer
    return mkPool[GetRandomInt(0, 99)]
endfunction

// one marketplace button (slot s) holds one of the 5 items assigned to that button
function MarketSetSlot takes integer m, integer s returns nothing
    local unit u = mkUnit[m]
    local integer old = mkStock[m * 12 + s]
    local integer new = mkPool[s * 10 + GetRandomInt(0, 9)]
    local integer tries = 0
    loop
        exitwhen new != old or tries > 8
        set new = mkPool[s * 10 + GetRandomInt(0, 9)]
        set tries = tries + 1
    endloop
    if old != 0 then
        call RemoveItemFromStock(u, old)
    endif
    call AddItemToStock(u, new, 1, 1)
    set mkStock[m * 12 + s] = new
    set u = null
endfunction

function IsSummonRelic takes integer id returns boolean
    return id == 'I150' or id == 'I151' or id == 'I152' or id == 'I153'
endfunction

// relic buttons (10 and 11): rarely filled, and an unsold relic may leave again
function MarketSuperSlot takes integer m, integer s returns nothing
    local unit u = mkUnit[m]
    local integer cur = mkStock[m * 12 + s]
    local integer id
    local integer w
    if cur == 0 then
        if GetRandomInt(1, 100) <= 4 then
            // weighted draw: summoning relics 100, other relics 40, the Infernal Scepter 10 (4x rarer than the rest)
            loop
                set id = mkSuper[(s - 10) * 11 + GetRandomInt(0, 10)]
                set w = 40
                if IsSummonRelic(id) then
                    set w = 100
                elseif id == 'I058' then
                    set w = 10
                endif
                exitwhen GetRandomInt(1, 100) <= w
            endloop
            call AddItemToStock(u, id, 1, 1)
            set mkStock[m * 12 + s] = id
            call Msg("|cffff8000A relic has appeared at a Marketplace!|r  (" + GetObjectName(id) + "|cffff8000)|r")
            call PingMinimap(GetUnitX(u), GetUnitY(u), 4.0)
        endif
    elseif GetRandomInt(1, 100) <= 40 then
        call RemoveItemFromStock(u, cur)
        set mkStock[m * 12 + s] = 0
    endif
    set u = null
endfunction

// every minute: 5 random buttons of each marketplace get a new item, sold-out buttons are refilled
function MarketRotate takes nothing returns nothing
    local integer m = 0
    local integer s
    local integer k
    local integer j
    local integer tmp
    local integer array order
    loop
        exitwhen m >= mkCount
        set s = 0
        loop
            exitwhen s >= 10
            set order[s] = s
            set s = s + 1
        endloop
        set s = 9
        loop
            exitwhen s <= 0
            set j = GetRandomInt(0, s)
            set tmp = order[s]
            set order[s] = order[j]
            set order[j] = tmp
            set s = s - 1
        endloop
        set k = 0
        loop
            exitwhen k >= 10
            if k < 5 or mkStock[m * 12 + order[k]] == 0 then
                call MarketSetSlot(m, order[k])
            endif
            set k = k + 1
        endloop
        call MarketSuperSlot(m, 10)
        call MarketSuperSlot(m, 11)
        set m = m + 1
    endloop
endfunction

function MarketSold takes nothing returns nothing
    local unit u = GetSellingUnit()
    local integer id = GetItemTypeId(GetSoldItem())
    local integer m = 0
    local integer s
    loop
        exitwhen m >= mkCount
        if mkUnit[m] == u then
            set s = 0
            loop
                exitwhen s >= 12
                if mkStock[m * 12 + s] == id then
                    set mkStock[m * 12 + s] = 0
                endif
                set s = s + 1
            endloop
        endif
        set m = m + 1
    endloop
    set u = null
endfunction

function SetupShops takes nothing returns nothing
    local group g = CreateGroup()
    local unit u
    local integer m
    local integer s
    local trigger t = CreateTrigger()
    // the marketplaces are fully managed by this map: stop the default random restock
    call PauseTimer(bj_stockUpdateTimer)
    call GroupEnumUnitsOfPlayer(g, Player(PLAYER_NEUTRAL_PASSIVE), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetUnitTypeId(u) == 'n000' then
            call SetItemTypeSlots(u, 12)
        elseif GetUnitTypeId(u) == 'nmrk' and mkCount < 16 then
            call SetItemTypeSlots(u, 12)
            set mkUnit[mkCount] = u
            set mkCount = mkCount + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set m = 0
    loop
        exitwhen m >= mkCount
        set s = 0
        loop
            exitwhen s >= 10
            call MarketSetSlot(m, s)
            set s = s + 1
        endloop
        set m = m + 1
    endloop
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL_ITEM, null)
    call TriggerAddAction(t, function MarketSold)
    call TimerStart(CreateTimer(), 60.0, true, function MarketRotate)
    set t = null
endfunction

function StartingUnitsNoHero takes nothing returns nothing
    local integer index = 0
    local player p
    local location loc
    local race r
    call Preloader("scripts\\SharedMelee.pld")
    loop
        set p = Player(index)
        if GetPlayerSlotState(p) == PLAYER_SLOT_STATE_PLAYING then
            set loc = Location(spawnX[index], spawnY[index])
            set r = GetPlayerRace(p)
            if r == RACE_HUMAN then
                call MeleeStartingUnitsHuman(p, loc, false, true, true)
            elseif r == RACE_ORC then
                call MeleeStartingUnitsOrc(p, loc, false, true, true)
            elseif r == RACE_UNDEAD then
                call MeleeStartingUnitsUndead(p, loc, false, true, true)
            elseif r == RACE_NIGHTELF then
                call MeleeStartingUnitsNightElf(p, loc, false, true, true)
            else
                call MeleeStartingUnitsUnknownRace(p, loc, false, true, true)
            endif
            call RemoveLocation(loc)
        endif
        set index = index + 1
        exitwhen index == bj_MAX_PLAYERS
    endloop
    set loc = null
endfunction

//---------------------------------------------------------------------------
//  neutral buildings, gold mines and creep camps
//---------------------------------------------------------------------------
function CreateNeutralPassiveBuildings takes nothing returns nothing
    local player p = Player(PLAYER_NEUTRAL_PASSIVE)
    local unit u
    set u = CreateUnit(p, 'ngol', -4096.0, -13120.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 4096.0, 13120.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -13760.0, -11520.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 13760.0, 11520.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -9600.0, -7232.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 9600.0, 7232.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -6976.0, -128.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 6976.0, 128.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -13120.0, 0.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 13120.0, 0.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -10688.0, 5376.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 10688.0, -5376.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -1152.0, 8128.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 1152.0, -8128.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -10496.0, 12480.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 10496.0, -12480.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -4736.0, 13632.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', 4736.0, -13632.0, 270.0)
    call SetResourceAmount(u, 20000)
    set u = CreateUnit(p, 'ngol', -4352.0, -9024.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 4352.0, 9024.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -9536.0, -11264.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 9536.0, 11264.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -9856.0, -3136.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 9856.0, 3136.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -2752.0, 128.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 2752.0, -128.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -8896.0, 256.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 8896.0, -256.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -6464.0, 5632.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 6464.0, -5632.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -896.0, 4032.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 896.0, -4032.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -10240.0, 8384.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 10240.0, -8384.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', -4480.0, 9536.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 4480.0, -9536.0, 270.0)
    call SetResourceAmount(u, 22000)
    set u = CreateUnit(p, 'ngol', 0.0, 0.0, 270.0)
    call SetResourceAmount(u, 50000)
    set u = CreateUnit(p, 'ngol', -14592.0, -5376.0, 270.0)
    call SetResourceAmount(u, 25000)
    set u = CreateUnit(p, 'ngol', 14592.0, 5376.0, 270.0)
    call SetResourceAmount(u, 25000)
    set u = CreateUnit(p, 'ngol', -14592.0, 9984.0, 270.0)
    call SetResourceAmount(u, 25000)
    set u = CreateUnit(p, 'ngol', 14592.0, -9984.0, 270.0)
    call SetResourceAmount(u, 25000)
    set u = CreateUnit(p, 'ngol', -384.0, 12672.0, 270.0)
    call SetResourceAmount(u, 25000)
    set u = CreateUnit(p, 'ngol', 384.0, -12672.0, 270.0)
    call SetResourceAmount(u, 25000)
    set u = CreateUnit(p, 'n000', -832.0, -704.0, 270.0)
    set u = CreateUnit(p, 'n000', 832.0, 704.0, 270.0)
    set u = CreateUnit(p, 'nmrk', -832.0, 704.0, 270.0)
    set u = CreateUnit(p, 'nmrk', 832.0, -704.0, 270.0)
    set u = CreateUnit(p, 'nmrk', -6080.0, -3392.0, 270.0)
    set u = CreateUnit(p, 'nmrk', 6080.0, 3392.0, 270.0)
    set u = CreateUnit(p, 'ntav', -6464.0, 2752.0, 270.0)
    set u = CreateUnit(p, 'ntav', 6464.0, -2752.0, 270.0)
    set u = CreateUnit(p, 'nmr5', 0.0, -9600.0, 270.0)
    set u = CreateUnit(p, 'nmr5', 0.0, 9600.0, 270.0)
    set u = CreateUnit(p, 'ngme', -5312.0, 8128.0, 270.0)
    set u = CreateUnit(p, 'ngme', 5312.0, -8128.0, 270.0)
    set u = CreateUnit(p, 'ngad', -5760.0, -8448.0, 270.0)
    set u = CreateUnit(p, 'ngad', 5760.0, 8448.0, 270.0)
    set u = CreateUnit(p, 'nfoh', -11072.0, -2624.0, 270.0)
    set u = CreateUnit(p, 'nfoh', 11072.0, 2624.0, 270.0)
    set u = CreateUnit(p, 'nmoo', -11456.0, 2752.0, 270.0)
    set u = CreateUnit(p, 'nmoo', 11456.0, -2752.0, 270.0)
    set u = CreateUnit(p, 'n000', -1472.0, -5312.0, 270.0)
    set u = CreateUnit(p, 'n000', 1472.0, 5312.0, 270.0)
    set u = CreateUnit(p, 'n0HL', -7232.0, 3136.0, 270.0)
    set u = CreateUnit(p, 'n0HL', 7488.0, -3776.0, 270.0)
    set u = CreateUnit(p, 'n0H2', -7232.0, 2496.0, 270.0)
    set u = CreateUnit(p, 'n0H2', 5952.0, -1856.0, 270.0)
    set u = CreateUnit(p, 'n0H3', -6976.0, 3648.0, 270.0)
    set u = CreateUnit(p, 'n0H3', 6848.0, -1344.0, 270.0)
endfunction

function CreateNeutralHostile takes nothing returns nothing
    local player p = Player(PLAYER_NEUTRAL_AGGRESSIVE)
    local unit u
    set u = CreateUnit(p, 'ngrd', 516.6, 85.3, 71.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngdk', 627.9, -149.5, 64.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngdk', 775.5, 64.2, 89.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwld', -631.1, -149.7, 90.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlg', -514.8, 82.6, 137.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlg', -774.1, 67.1, 245.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrd', -145.7, 732.2, 336.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngdk', 103.8, 659.8, 175.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngdk', 41.8, 912.1, 151.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nthl', -113.8, -865.7, 77.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nstl', 141.5, -817.7, 323.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nstl', -27.7, -620.6, 134.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtb', -14706.3, -5918.9, 245.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -14618.9, -6163.6, 54.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -14450.7, -5965.6, 237.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtb', 14679.8, 5894.4, 121.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 14653.4, 6152.9, 339.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 14442.8, 6000.8, 189.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlg', -14569.4, 10475.7, 168.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -14474.9, 10717.7, 144.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -14731.7, 10678.6, 96.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlg', 14741.8, -10616.8, 73.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 14510.9, -10497.8, 355.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 14523.3, -10757.3, 191.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtb', 110.3, 12707.6, 323.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 298.0, 12528.0, 217.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 359.7, 12780.4, 350.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtb', -349.7, -12554.8, 77.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -310.6, -12811.7, 330.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -107.7, -12649.5, 57.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -4313.4, -8528.9, 213.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -4245.8, -8278.1, 352.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -4496.8, -8345.0, 338.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 4271.6, 8257.4, 13.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 4501.9, 8377.7, 8.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 4282.5, 8516.9, 170.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -8832.8, -11400.0, 29.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -8809.8, -11141.2, 152.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -9045.4, -11250.7, 30.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 8841.1, 11403.6, 2.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 8802.6, 11146.7, 118.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 9044.3, 11241.8, 187.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', -9810.3, -2353.1, 282.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -10002.6, -2527.8, 19.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -9755.1, -2607.0, 75.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', 9849.0, 2645.8, 145.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 9729.7, 2415.0, 274.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 9989.3, 2427.2, 127.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', -2163.1, -13.0, 331.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -1964.3, 154.2, 47.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -2208.6, 242.8, 310.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', 1990.3, -215.7, 268.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 2248.8, -189.6, 218.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 2096.9, 21.2, 146.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -8132.7, 341.4, 51.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -8391.6, 320.1, 62.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -8243.7, 106.5, 63.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 8347.6, -137.2, 74.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 8107.3, -236.1, 201.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 8313.1, -394.7, 276.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -5779.8, 5488.6, 303.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -5721.9, 5741.9, 42.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -5970.2, 5665.4, 295.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 5882.8, -5494.0, 26.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 5675.1, -5650.0, 103.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 5914.1, -5751.9, 210.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -112.7, 4076.2, 77.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -366.0, 4134.0, 143.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -289.3, 3885.8, 295.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 135.1, -3943.2, 148.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 239.6, -4181.1, 133.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 393.3, -3971.7, 33.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -9491.2, 8280.7, 331.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -9564.9, 8529.8, 259.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -9743.8, 8341.4, 143.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 9459.3, -8332.1, 111.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 9625.4, -8531.8, 234.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 9715.3, -8288.1, 234.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -3895.7, 9675.3, 313.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -3932.8, 9418.2, 258.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -3691.5, 9514.6, 78.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 3894.2, -9675.9, 242.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 3934.0, -9419.1, 89.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 3691.8, -9513.0, 106.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', -4232.3, -12579.5, 28.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -4104.0, -12353.6, 157.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -4363.8, -12355.4, 346.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', 4227.6, 12579.4, 180.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 4106.4, 12349.6, 325.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 4366.0, 12359.5, 314.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', -13034.2, -11528.4, 191.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -12960.9, -11279.2, 333.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -13213.4, -11340.3, 92.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', 13179.6, 11280.8, 147.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 13102.7, 11528.9, 236.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 12926.2, 11338.3, 219.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', -9767.4, -6394.6, 243.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -9849.6, -6641.1, 216.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -9595.0, -6588.9, 354.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', 9662.2, 6411.7, 158.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 9887.3, 6541.3, 136.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 9662.5, 6671.5, 318.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', -6370.0, 133.3, 239.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -6350.6, -125.8, 249.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -6135.9, 20.5, 346.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', 6337.9, 131.2, 238.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 6137.6, -34.2, 61.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 6381.0, -125.0, 229.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -12512.4, 12.3, 266.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -12279.8, 128.1, 311.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -12496.4, 271.6, 83.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 12525.2, -252.9, 124.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 12481.8, 3.3, 143.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 12281.6, -162.4, 40.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -10144.6, 5483.9, 0.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -9898.5, 5400.7, 111.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -9949.5, 5655.5, 241.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 9994.9, -5663.3, 60.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 10128.7, -5440.7, 281.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 9869.0, -5436.0, 159.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -973.0, 7581.6, 268.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -1160.3, 7401.6, 265.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -910.7, 7329.4, 168.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 867.4, -7466.3, 222.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 1113.2, -7550.6, 226.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 1063.3, -7295.6, 274.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -10341.2, 11640.5, 71.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -10238.4, 11879.1, 7.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -10496.4, 11848.9, 37.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 10305.8, -11649.2, 208.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 10263.5, -11905.5, 345.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 10506.7, -11813.9, 149.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', -4700.7, 13051.5, 200.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -4642.9, 12798.2, 340.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -4452.4, 12974.9, 211.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', 4556.8, -12797.5, 271.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 4494.9, -13049.8, 356.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 4744.3, -12977.3, 284.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -5560.4, -3302.5, 61.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -5457.3, -3541.0, 165.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -5302.3, -3332.5, 46.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 5542.3, 3501.7, 160.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 5293.8, 3425.7, 305.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 5483.9, 3248.6, 252.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', -5954.5, 2825.9, 342.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -5822.8, 2602.0, 64.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -5694.7, 2828.0, 89.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', 5802.0, -2603.6, 205.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 5706.5, -2845.3, 319.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 5963.5, -2807.1, 137.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', -175.8, -9141.8, 336.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -164.2, -8882.3, 172.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -394.8, -9002.0, 320.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ngrw', 359.8, 8912.2, 171.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 271.0, 9156.4, 60.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 103.9, 8957.5, 26.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -4662.1, 8277.7, 165.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -4806.6, 8061.8, 5.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -4547.3, 8044.6, 118.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 4522.1, -8122.2, 120.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 4741.9, -8260.7, 263.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 4751.9, -8001.1, 204.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -5661.9, -7887.4, 227.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -5415.1, -7968.6, 209.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -5468.2, -7714.2, 148.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 5590.7, 7986.3, 211.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 5365.1, 7857.4, 17.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 5589.5, 7726.5, 13.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -10898.1, 2877.5, 82.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -10883.6, 2618.1, 271.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -10666.2, 2760.4, 56.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 10676.9, -2695.8, 249.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 10836.8, -2900.5, 150.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 10934.2, -2659.7, 289.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -720.8, -5211.3, 61.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -974.8, -5266.0, 98.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -800.4, -5458.6, 131.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 692.3, 5257.3, 71.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 949.2, 5218.4, 200.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 854.5, 5460.3, 252.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', -5860.6, -9928.5, 292.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -5624.8, -9819.4, 29.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -5837.1, -9669.7, 243.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', 5750.1, 9657.8, 296.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 5914.4, 9859.1, 53.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 5658.0, 9900.7, 31.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', -6331.1, -4292.6, 232.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -6213.8, -4060.7, 59.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -6473.2, -4075.1, 312.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nssp', 6308.1, 3996.1, 220.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 6482.1, 4189.1, 273.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 6228.0, 4243.2, 219.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -5259.1, -6401.7, 19.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -5248.4, -6661.3, 122.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -5028.9, -6522.2, 224.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 5235.9, 6667.1, 64.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 5030.1, 6508.4, 39.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 5270.4, 6409.6, 178.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -11177.6, -4057.1, 262.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -11370.1, -3882.7, 4.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -11424.9, -4136.6, 135.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 11261.8, 3889.0, 34.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 11473.5, 4039.7, 285.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 11237.2, 4147.7, 84.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', -690.2, 13367.9, 284.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -524.3, 13168.1, 313.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -434.1, 13411.7, 28.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtt', 610.7, -13452.9, 314.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 637.6, -13194.5, 301.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 400.3, -13300.4, 277.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', -4244.7, -2703.5, 112.5)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -4180.7, -2955.3, 16.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -3994.6, -2774.0, 142.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsts', 4093.2, 2953.4, 57.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 4040.0, 2699.1, 338.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 4286.8, 2780.2, 316.3)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -7625.4, 10996.3, 106.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', -7734.6, 11275.7, 44.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 7545.4, -11069.8, 26.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nwlt', 7814.6, -11202.2, 127.0)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -11637.8, -9308.8, 113.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -11402.2, -9123.2, 120.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 11450.4, 9348.9, 297.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 11589.6, 9083.1, 12.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -6853.7, -12810.2, 219.1)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -6970.3, -12533.8, 196.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 6859.7, 12531.4, 6.7)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 6964.3, 12812.6, 309.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', -3492.0, 5905.6, 143.4)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -3419.9, 5614.4, 183.9)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'ndtp', 3577.8, -5847.6, 81.8)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 3334.2, -5672.4, 188.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', -12138.2, -6152.3, 76.2)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', -12437.8, -6135.7, 232.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nspr', 12365.4, 6272.5, 203.6)
    call SetUnitAcquireRange(u, 200.0)
    set u = CreateUnit(p, 'nsat', 12210.6, 6015.5, 156.1)
    call SetUnitAcquireRange(u, 200.0)
endfunction

function CreateWeather takes nothing returns nothing
    set wxRays = AddWeatherEffect(Rect(-15684.0, -15684.0, 15684.0, 15684.0), 'RAlr')
    call EnableWeatherEffect(wxRays, true)
    set wxMist = AddWeatherEffect(Rect(-15684.0, -15684.0, 15684.0, 15684.0), 'LRma')
    call EnableWeatherEffect(wxMist, true)
    set wxMoreCount = 0
endfunction

//---------------------------------------------------------------------------
//  game start
//---------------------------------------------------------------------------
function SetupTeams takes nothing returns nothing
    local integer a = 0
    local integer b
    loop
        exitwhen a > 11
        call SetPlayerState(Player(a), PLAYER_STATE_ALLIED_VICTORY, 1)
        set b = 0
        loop
            exitwhen b > 11
            if a != b and TeamOf(a) == TeamOf(b) then
                call SetPlayerAllianceStateAllyBJ(Player(a), Player(b), true)
                call SetPlayerAllianceStateVisionBJ(Player(a), Player(b), true)
            endif
            set b = b + 1
        endloop
        set a = a + 1
    endloop
endfunction

// spawn points = the start locations chosen in config() (see RandomizeStarts). They are only read back here, so the
// engine and the melee AI agree on where every base is. The rest only works out which half / corners a team got.
function InitSpawns takes nothing returns nothing
    local integer i = 0
    local integer k
    local integer c
    local boolean array seen
    loop
        exitwhen i > 11
        set spawnX[i] = GetStartLocationX(GetPlayerStartLocation(Player(i)))
        set spawnY[i] = GetStartLocationY(GetPlayerStartLocation(Player(i)))
        set i = i + 1
    endloop
    if cornerMode then
        // corners held by team 0 (slots 0-5 always cover exactly two corners)
        set i = 0
        loop
            exitwhen i > 5
            set k = 0
            loop
                exitwhen k > 11
                if RAbsBJ(cornX[k] - spawnX[i]) < 1.0 and RAbsBJ(cornY[k] - spawnY[i]) < 1.0 then
                    set seen[k / 3] = true
                endif
                set k = k + 1
            endloop
            set i = i + 1
        endloop
        set k = 0
        set i = 2
        set c = 0
        loop
            exitwhen c > 3
            if seen[c] and k < 2 then
                set teamCorner[k] = c
                set k = k + 1
            elseif not seen[c] and i < 4 then
                set teamCorner[i] = c
                set i = i + 1
            endif
            set c = c + 1
        endloop
        return
    endif
    if siteCount == 0 or spawnAny then
        return
    endif
    set spawnHalf0 = 1
    set k = 0
    loop
        exitwhen k >= siteCount
        if RAbsBJ(siteX[k] - spawnX[0]) < 1.0 and RAbsBJ(siteY[k] - spawnY[0]) < 1.0 then
            set spawnHalf0 = 0
        endif
        set k = k + 1
    endloop
endfunction

// remove the creeps that guard an empty base site when a player spawns there
function ClearSpawnAreas takes nothing returns nothing
    local integer i = 0
    local group g = CreateGroup()
    local unit u
    loop
        exitwhen i > 11
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call GroupEnumUnitsInRange(g, spawnX[i], spawnY[i], 1250.0, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if GetOwningPlayer(u) == Player(PLAYER_NEUTRAL_AGGRESSIVE) then
                    call RemoveUnit(u)
                endif
            endloop
        endif
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

function GiveStartResources takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_GOLD) + 500)
            call SetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(i), PLAYER_STATE_RESOURCE_LUMBER) + 300)
        endif
        set i = i + 1
    endloop
endfunction

function Nav_Rows takes nothing returns nothing
    set navRow[0] = "000202000020200002020001261301720200172020017202001920200212020024202000020200002020000202000120200162020000202000020200002020002263300820220022020000202000122200292020016202000020200002020003202003120200282020"
    set navRow[1] = "000202001120200312020028182000020200002020000202000020202241814002292901020200121726002202000020200002020000202000020200002020134202004720200302020044202012922180801820000202000020200002020129291424320201162020"
    set navRow[2] = "132202013520202552020127202002414200122020001202002417200002020135202019120201272020031202006018200032020023202002409200002020199202025520202552020124202000020200022929004202001420200121822012202100020200962020"
    set navRow[3] = "064202020320202552020255202019120200862020128221700020200042021195202025520202552020253202012018200002020224201803220170002020195202024720202552020124202000622250002020239202022320202552020092202000020200002020"
    set navRow[4] = "129251815120202532020251202011220200992020052182000020200662020128290922720202552020248202000220220042020000202000020200002020002292623920202552020113201808120171772020211202025520202532020114202000620210122020"
    set navRow[5] = "004182619226102242014000202004013200002020101202001620200023030041202015120202552020062202000417221052020016142100020200002020137202025120201252020048202000020200002020129251825520201242020008202522520201122020"
    set navRow[6] = "064202000020200042020132202000020200002020070202000126131452118053202020920202492020116202022420140002020000202001220221432020156202013121201242020001222001620200042021131202022320202402020001251801614210002020"
    set navRow[7] = "000202000020200642020070202000020200062020069202005420200002020064202012834090002020066202000813220032525159202022320202232020124202012922201122020000202000520200882020129222011220180321821001222001617200002020"
    set navRow[8] = "000202000120200162020068202003920200952020127202009320200561021000202000020200002020129221705420201292614247202025520202552020120202000629290062629012202519820200032120031202002620200042020000202000229250002020"
    set navRow[9] = "007202002820200002020069202021120202472020255202025320200172020016171700420200012220016201707120200612020215202025520202532020049202008020182272020119202009520201912020255202006020201002020000202000120200482020"
    set navRow[10] = "193202011620200002020066202000422252392020255202012620200002020012173007220200002020000202019820200972020215202025520201262020012202200430330002020231202025520202552020253202012020200692020024062600020200002020"
    set navRow[11] = "000202006420200002020007202024120172212020251202011220201632020222202001218210002020000202006920200481018193202024520202412020112202006420200002020207202025220202272020252202000321202202020000202000720200282020"
    set navRow[12] = "001202001618180032220095202018920202162020001251805218201292020247202012420200121821000202007620200152020030202007820200002020002202000020201292220221202011620201282910098202014120201202020000202019520201162020"
    set navRow[13] = "000202000020201352020255202025420200142022004202106520200232020223202025420200702020129252021720202092020241202011520200522020001252206014201432020094202006620200121721129251824020200032220028182000020200962020"
    set navRow[14] = "000202000325222232020255202025520201272020126202000325222232020255202012720201272020188202000722200312020031202002817201032020159202022320202232020127202018720201192020031202003120201592020126202001020200002020"
    set navRow[15] = "000202012820202272020253202025120202492020115202018520202432020245202024920202412020118202019322202412020241202011217202032020255202024720202552020253202004814202292020243202025520202552020253202004814180400620"
    set navRow[16] = "006202000020201292120241201815920200561418129211705220200062021224202000417220012522083202005520200312020029202015620201292517112202023920202532020113202001620200642218131222025520202552020124202013620200002020"
    set navRow[17] = "071202006020200002020135202022020200462020008092907120200932020056182106420200002020000202023620202252020240202006820200002020129211821120201272020016202000221200041725141202025120202452020240201700121210162020"
    set navRow[18] = "193202011220200033329221202024120182232020062202020720202522020000202000020200072020159202009520200282020002292206820200002020000202012921181152020058202000720202552020222202001420210962020000202000420200002020"
    set navRow[19] = "001221701620201283314100202013520202232020255202025520201262020000202000020201932118247202025520201252020022202010820200012220016202000420201283013036172023120202552020254202009614140362020000202007120200282020"
    set navRow[20] = "007202001620200002020070202019520202552020255202025520201172020058202000420210032020223202025520201252020211202011620200012220016172006420200002020065202021520202552020127202006120200842020000202019320201122020"
    set navRow[21] = "064201803210130002020064202016120202412020240201710820202242614000202009620101352020255202025520201262020012132609820200081722000202000120200161817001292121320202472020245202011820200682020001202001620200002020"
    set navRow[22] = "000202000122200161720002222000720210282021141202008020200002020007202002817201992020253202025320202492020112132012926180522020000202000809340042020000202006720200842020096202006420181002020006202000820200002020"
    set navRow[23] = "000202000020200122025015202025320202492020080201700120200161720199202012418202012020252202019220170002020000202000221250712020159202002920200822020008202100413251002020000202000020200722020193202004814170002020"
    set navRow[24] = "007202015820201922013207202025420200121825000202000020200032020215202025520201532020080131400020200012520022202000020202272020255202012120201462020032090906920200822020000202013125200161817014202501214290002020"
    set navRow[25] = "193202011220181672020223202025520201252020024202000220210032220255202025420200320914000202000020200002020065202004818181352020255202006220200081030037202008014170032220054202000720201912020223202011220200002020"
    set navRow[26] = "000202000020201932020251202025320202542020000202000020201672020255202012720200602020000202000020200142021000202000620212072020255202025520200602020064201800020200121722101202025120202552020127202006020200042020"
    set navRow[27] = "006202000814261282120129221724020200642020032091000129182152020247202025520201242020000202012930200812020049202020920182412020247202025120201122020000202012922200802020192202012926202432020255202012020200722020"
    set navRow[28] = "199202006220200081026000202000020200002020000202000818220662020225202024220201042020000202000020200002020000202000020200002020192251404020200321009006212500814290041726000202000414301292120241202017620200002020"
    set navRow[29] = "193202024120200482020000202000020200012020144202000020200002020033202014420170321306000202000020200002020001202001620200002020128200600020200012020209202004920200812020017202008020200002020000202000020200002020"
endfunction

//===========================================================================
//  AI COMMANDER
//  The melee AI keeps running the economy, tech, creeping and base defence. This layer sits on top and plays the
//  army like a player would, scaled by the lobby difficulty of each computer slot:
//    Easy   = amateur      late, single blob, straight line to the nearest base, never retreats
//    Normal = professional gathers with allies, routed march, base by base, retreats when out-numbered, helps allies
//    Insane = champion     early pressure, two armies, feints, bait + ambush, picks soft targets, shares resources
//  Routes come from a baked waypoint graph of this map (Nav_*), with detours around creep camps.
//===========================================================================

//---------------------------------------------------------------------------
//  navigation graph: 30 x 30 nodes, 1024 apart, 8 neighbours, a distance field per army (4 slots)
//---------------------------------------------------------------------------
function Nav_Load takes nothing returns nothing
    local integer j = 0
    local integer i
    local integer n
    local integer o
    local string r
    set navPow[0] = 1
    set navPow[1] = 2
    set navPow[2] = 4
    set navPow[3] = 8
    set navPow[4] = 16
    set navPow[5] = 32
    set navPow[6] = 64
    set navPow[7] = 128
    set navDX[0] = 1
    set navDY[0] = 0
    set navDX[1] = 1
    set navDY[1] = 1
    set navDX[2] = 0
    set navDY[2] = 1
    set navDX[3] = -1
    set navDY[3] = 1
    set navDX[4] = -1
    set navDY[4] = 0
    set navDX[5] = -1
    set navDY[5] = -1
    set navDX[6] = 0
    set navDY[6] = -1
    set navDX[7] = 1
    set navDY[7] = -1
    call Nav_Rows()
    loop
        exitwhen j > 29
        set r = navRow[j]
        set i = 0
        loop
            exitwhen i > 29
            set n = j * 30 + i
            set o = i * 7
            set navMask[n] = S2I(SubString(r, o, o + 3))
            set navX[n] = -14848.0 + 1024.0 * I2R(i) + 32.0 * I2R(S2I(SubString(r, o + 3, o + 5)) - 20)
            set navY[n] = -14848.0 + 1024.0 * I2R(j) + 32.0 * I2R(S2I(SubString(r, o + 5, o + 7)) - 20)
            set navCost[n] = 0.0
            set i = i + 1
        endloop
        set j = j + 1
    endloop
    set j = 0
    loop
        exitwhen j > 3
        set navSlotSt[j] = 0
        set navSlotTgt[j] = -1
        set j = j + 1
    endloop
endfunction

// nearest open node to a point (-1 when the point is nowhere near the graph)
function Nav_NodeAt takes real x, real y returns integer
    local integer ci = R2I((x + 14848.0) / 1024.0 + 0.5)
    local integer cj = R2I((y + 14848.0) / 1024.0 + 0.5)
    local integer i
    local integer j
    local integer n
    local integer best = -1
    local real bd = 0.0
    local real d
    local real dx
    local real dy
    set ci = IMaxBJ(0, IMinBJ(29, ci))
    set cj = IMaxBJ(0, IMinBJ(29, cj))
    set j = cj - 3
    loop
        exitwhen j > cj + 3
        if j >= 0 and j <= 29 then
            set i = ci - 3
            loop
                exitwhen i > ci + 3
                if i >= 0 and i <= 29 then
                    set n = j * 30 + i
                    if navMask[n] != 0 then
                        set dx = navX[n] - x
                        set dy = navY[n] - y
                        set d = dx * dx + dy * dy
                        if best < 0 or d < bd then
                            set best = n
                            set bd = d
                        endif
                    endif
                endif
                set i = i + 1
            endloop
        endif
        set j = j + 1
    endloop
    return best
endfunction

function Nav_Push takes integer n returns nothing
    if not navInQ[n] then
        set navInQ[n] = true
        set navQ[navQT] = n
        set navQT = ModuloInteger(navQT + 1, 1024)
        set navQC = navQC + 1
    endif
endfunction

function Nav_BeginBuild takes integer s returns nothing
    local integer n = 0
    set navBuild = s
    set navSlotSt[s] = 2
    set navQH = 0
    set navQT = 0
    set navQC = 0
    loop
        exitwhen n > 899
        set navDist[s * 900 + n] = 1000000000
        set navInQ[n] = false
        set n = n + 1
    endloop
    set navDist[s * 900 + navSlotTgt[s]] = 0
    call Nav_Push(navSlotTgt[s])
endfunction

// Dijkstra-like relaxation, a few dozen nodes per call so a field never stalls the game
function Nav_Work takes nothing returns nothing
    local integer k = 0
    local integer s
    local integer base
    local integer n
    local integer nb
    local integer b
    local integer i
    local integer j
    local integer c
    if navBuild < 0 then
        set s = 0
        loop
            exitwhen s > 3
            if navSlotSt[s] == 1 then
                call Nav_BeginBuild(s)
                exitwhen true
            endif
            set s = s + 1
        endloop
        if navBuild < 0 then
            return
        endif
    endif
    set s = navBuild
    set base = s * 900
    loop
        exitwhen k >= 60 or navQC == 0
        set n = navQ[navQH]
        set navQH = ModuloInteger(navQH + 1, 1024)
        set navQC = navQC - 1
        set navInQ[n] = false
        set i = ModuloInteger(n, 30)
        set j = n / 30
        set b = 0
        loop
            exitwhen b > 7
            if ModuloInteger(navMask[n] / navPow[b], 2) == 1 then
                set nb = (j + navDY[b]) * 30 + i + navDX[b]
                if ModuloInteger(b, 2) == 0 then
                    set c = 10
                else
                    set c = 14
                endif
                set c = navDist[base + n] + R2I(I2R(c) * (1.0 + 0.5 * (navCost[n] + navCost[nb])))
                if c < navDist[base + nb] then
                    set navDist[base + nb] = c
                    call Nav_Push(nb)
                endif
            endif
            set b = b + 1
        endloop
        set k = k + 1
    endloop
    if navQC == 0 then
        set navSlotSt[s] = 3
        set navBuild = -1
    endif
endfunction

// ask for a field leading to (x, y); nothing happens when the slot already aims at that node
function Nav_Request takes integer s, real x, real y returns nothing
    local integer n = Nav_NodeAt(x, y)
    if n < 0 then
        set navSlotSt[s] = 0
        return
    endif
    if navSlotTgt[s] == n and navSlotSt[s] != 0 then
        return
    endif
    set navSlotTgt[s] = n
    set navSlotSt[s] = 1
    if navBuild == s then
        set navBuild = -1
    endif
endfunction

// walk the field downhill from (x, y); true with the waypoint in navOX / navOY
function Nav_Step takes integer s, real x, real y, integer hops returns boolean
    local integer base = s * 900
    local integer n = Nav_NodeAt(x, y)
    local integer h = 0
    local integer b
    local integer nb
    local integer best
    local integer bd
    local integer i
    local integer j
    if navSlotSt[s] != 3 or n < 0 then
        return false
    endif
    if navDist[base + n] >= 1000000000 then
        return false
    endif
    loop
        exitwhen h >= hops or navDist[base + n] == 0
        set i = ModuloInteger(n, 30)
        set j = n / 30
        set best = -1
        set bd = navDist[base + n]
        set b = 0
        loop
            exitwhen b > 7
            if ModuloInteger(navMask[n] / navPow[b], 2) == 1 then
                set nb = (j + navDY[b]) * 30 + i + navDX[b]
                if navDist[base + nb] < bd then
                    set bd = navDist[base + nb]
                    set best = nb
                endif
            endif
            set b = b + 1
        endloop
        exitwhen best < 0
        set n = best
        set h = h + 1
    endloop
    set navOX = navX[n]
    set navOY = navY[n]
    return true
endfunction

// neutral camps make a node expensive: armies detour instead of walking through them
function Nav_Creeps takes nothing returns nothing
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    local integer k = 0
    local integer ci
    local integer cj
    local integer di
    local integer dj
    local integer i
    local integer j
    local real dx
    local real dy
    loop
        exitwhen n > 899
        set navCost[n] = 0.0
        set n = n + 1
    endloop
    call GroupEnumUnitsOfPlayer(g, Player(PLAYER_NEUTRAL_AGGRESSIVE), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or k > 400
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 then
            set k = k + 1
            set ci = R2I((GetUnitX(u) + 14848.0) / 1024.0 + 0.5)
            set cj = R2I((GetUnitY(u) + 14848.0) / 1024.0 + 0.5)
            set dj = -1
            loop
                exitwhen dj > 1
                set di = -1
                loop
                    exitwhen di > 1
                    set i = ci + di
                    set j = cj + dj
                    if i >= 0 and i <= 29 and j >= 0 and j <= 29 then
                        set n = j * 30 + i
                        set dx = navX[n] - GetUnitX(u)
                        set dy = navY[n] - GetUnitY(u)
                        if dx * dx + dy * dy < 1440000.0 then
                            set navCost[n] = RMinBJ(3.0, navCost[n] + 0.25)
                        endif
                    endif
                    set di = di + 1
                endloop
                set dj = dj + 1
            endloop
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------------------
//  profiles: the three lobby difficulties
//---------------------------------------------------------------------------
function CM_Level takes integer p returns integer
    if GetAIDifficulty(Player(p)) == AI_DIFFICULTY_INSANE then
        return 2
    elseif GetAIDifficulty(Player(p)) == AI_DIFFICULTY_NORMAL then
        return 1
    endif
    return 0
endfunction

// team army power (food) needed to launch
function CM_LaunchPow takes integer L returns real
    if L >= 2 then
        return 36.0
    elseif L == 1 then
        return 70.0
    endif
    return 110.0
endfunction

// earliest launch (seconds since the start)
function CM_MinTime takes integer L returns real
    if L >= 2 then
        return 240.0
    elseif L == 1 then
        return 420.0
    endif
    return 600.0
endfunction

// seconds between order refreshes
function CM_Interval takes integer L returns real
    if L >= 2 then
        return 2.5
    elseif L == 1 then
        return 4.0
    endif
    return 8.0
endfunction

// retreat when own power < ratio * local enemy power (0 = never)
function CM_RetreatRatio takes integer L returns real
    if L >= 2 then
        return 0.7
    elseif L == 1 then
        return 0.55
    endif
    return 0.0
endfunction

// army power needed before a second army is split off
function CM_FlankMin takes integer L returns real
    if L >= 2 then
        return 60.0
    elseif L == 1 then
        return 110.0
    endif
    return 100000.0
endfunction

// how much a defended base counts against it when choosing a target (distance units per food)
function CM_DefW takes integer L returns real
    if L >= 2 then
        return 140.0
    elseif L == 1 then
        return 50.0
    endif
    return 0.0
endfunction

//---------------------------------------------------------------------------
//  unit helpers
//---------------------------------------------------------------------------
function CM_Dist takes real x1, real y1, real x2, real y2 returns real
    return SquareRoot((x1 - x2) * (x1 - x2) + (y1 - y2) * (y1 - y2))
endfunction

function CM_IsCombat takes unit u returns boolean
    if GetWidgetLife(u) <= 0.405 then
        return false
    endif
    if IsUnitType(u, UNIT_TYPE_STRUCTURE) or IsUnitType(u, UNIT_TYPE_PEON) or IsUnitType(u, UNIT_TYPE_SUMMONED) then
        return false
    endif
    if IsUnitHidden(u) or GetUnitAbilityLevel(u, 'Aloc') > 0 or GetUnitDefaultMoveSpeed(u) <= 0.0 then
        return false
    endif
    if IsUnitType(u, UNIT_TYPE_HERO) then
        return true
    endif
    return GetUnitFoodUsed(u) > 0
endfunction

function CM_Pow takes unit u returns real
    if IsUnitType(u, UNIT_TYPE_HERO) then
        return 5.0 + 1.5 * I2R(GetHeroLevel(u))
    endif
    return I2R(GetUnitFoodUsed(u))
endfunction

// a unit may be re-ordered unless it is busy casting or doing something special
function CM_Free takes unit u returns boolean
    local integer o = GetUnitCurrentOrder(u)
    return o == 0 or o == cmoAtk or o == cmoSmart or o == cmoStop or o == cmoMove or o == cmoHold
endfunction

function CM_Attack takes unit u, real x, real y returns nothing
    if CM_Free(u) then
        call IssuePointOrder(u, "attack", x, y)
    endif
endfunction

function CM_Move takes unit u, real x, real y returns nothing
    if CM_Free(u) then
        call IssuePointOrder(u, "move", x, y)
    endif
endfunction

// combat power of everything that is not on team t within r of a point
function CM_EnemyPow takes integer t, real x, real y, real r returns real
    local group g = CreateGroup()
    local unit u
    local integer p
    local real sum = 0.0
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and CM_IsCombat(u) then
            set sum = sum + CM_Pow(u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return sum
endfunction

//---------------------------------------------------------------------------
//  bookkeeping of one team's army
//---------------------------------------------------------------------------
function CM_Recalc takes integer t returns nothing
    local integer q = t * 2
    local integer i = 0
    local integer s
    set cmSqN[q] = 0
    set cmSqN[q + 1] = 0
    set cmSqPow[q] = 0.0
    set cmSqPow[q + 1] = 0.0
    set cmSqSX[q] = 0.0
    set cmSqSX[q + 1] = 0.0
    set cmSqSY[q] = 0.0
    set cmSqSY[q + 1] = 0.0
    set cmResN[t] = 0
    set cmResPow[t] = 0.0
    loop
        exitwhen i >= cmUN
        set s = cmUS[i]
        if s >= 0 then
            set cmSqN[q + s] = cmSqN[q + s] + 1
            set cmSqPow[q + s] = cmSqPow[q + s] + CM_Pow(cmU[i])
            set cmSqSX[q + s] = cmSqSX[q + s] + GetUnitX(cmU[i])
            set cmSqSY[q + s] = cmSqSY[q + s] + GetUnitY(cmU[i])
        else
            set cmResN[t] = cmResN[t] + 1
            set cmResPow[t] = cmResPow[t] + CM_Pow(cmU[i])
        endif
        set i = i + 1
    endloop
    if cmSqN[q] > 0 then
        set cmSqCX[q] = cmSqSX[q] / I2R(cmSqN[q])
        set cmSqCY[q] = cmSqSY[q] / I2R(cmSqN[q])
    endif
    if cmSqN[q + 1] > 0 then
        set cmSqCX[q + 1] = cmSqSX[q + 1] / I2R(cmSqN[q + 1])
        set cmSqCY[q + 1] = cmSqSY[q + 1] / I2R(cmSqN[q + 1])
    endif
endfunction

function CM_Collect takes integer t returns nothing
    local group g = CreateGroup()
    local unit u
    local integer p = t * 6
    local integer q = t * 2
    set cmUN = 0
    loop
        exitwhen p > t * 6 + 5
        if cmLvl[p] >= 0 then
            call GroupEnumUnitsOfPlayer(g, Player(p), null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if cmUN < 1400 and CM_IsCombat(u) then
                    set cmU[cmUN] = u
                    if IsUnitInGroup(u, cmG[q]) then
                        set cmUS[cmUN] = 0
                    elseif IsUnitInGroup(u, cmG[q + 1]) then
                        set cmUS[cmUN] = 1
                    else
                        set cmUS[cmUN] = -1
                    endif
                    set cmUN = cmUN + 1
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(g)
    set g = null
    call CM_Recalc(t)
endfunction

// every reserve unit (not in an army yet) joins army s
function CM_JoinReserve takes integer t, integer s returns nothing
    local integer i = 0
    loop
        exitwhen i >= cmUN
        if cmUS[i] < 0 then
            call GroupAddUnit(cmG[t * 2 + s], cmU[i])
            set cmUS[i] = s
        endif
        set i = i + 1
    endloop
    call CM_Recalc(t)
endfunction

// power of army s within r of a point
function CM_Near takes integer s, real x, real y, real r returns real
    local integer i = 0
    local real sum = 0.0
    loop
        exitwhen i >= cmUN
        if cmUS[i] == s and CM_Dist(GetUnitX(cmU[i]), GetUnitY(cmU[i]), x, y) <= r then
            set sum = sum + CM_Pow(cmU[i])
        endif
        set i = i + 1
    endloop
    return sum
endfunction

function CM_Disband takes integer t returns nothing
    call GroupClear(cmG[t * 2])
    call GroupClear(cmG[t * 2 + 1])
    set cmSqSt[t * 2] = 0
    set cmSqSt[t * 2 + 1] = 0
    set cmSqTU[t * 2] = null
    set cmSqTU[t * 2 + 1] = null
    set cmSqUntil[t * 2] = 0.0
    set cmSqUntil[t * 2 + 1] = 0.0
    set cmCool[t] = cmT + 30.0
endfunction

//---------------------------------------------------------------------------
//  knowledge about the bases of both teams
//---------------------------------------------------------------------------
function CM_RefreshBases takes nothing returns nothing
    local integer p = 0
    local integer i
    local group g = CreateGroup()
    local unit u
    set cmThN = 0
    loop
        exitwhen p > 11
        if GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            call GroupEnumUnitsOfPlayer(g, Player(p), null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if cmThN < 60 and IsUnitType(u, UNIT_TYPE_TOWNHALL) and GetWidgetLife(u) > 0.405 then
                    set cmThU[cmThN] = u
                    set cmThX[cmThN] = GetUnitX(u)
                    set cmThY[cmThN] = GetUnitY(u)
                    set cmThTeam[cmThN] = TeamOf(p)
                    set cmThN = cmThN + 1
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set i = 0
    loop
        exitwhen i >= cmThN
        set cmThDef[i] = CM_EnemyPow(1 - cmThTeam[i], cmThX[i], cmThY[i], 1500.0)
        set i = i + 1
    endloop
endfunction

// the closest pair (own base, enemy base) = the front line; the enemy base is the target
// ex: a base to leave alone, avx/avy: keep the new target at least 3500 away from this point (0, 0 = anywhere)
function CM_FrontPair takes integer t, integer L, unit ex, real avx, real avy returns boolean
    local integer a = 0
    local integer e
    local real best = 0.0
    local real sc
    local real w = CM_DefW(L)
    set cmPickA = -1
    set cmPickE = -1
    loop
        exitwhen a >= cmThN
        if cmThTeam[a] == t then
            set e = 0
            loop
                exitwhen e >= cmThN
                if cmThTeam[e] != t and cmThU[e] != ex and GetWidgetLife(cmThU[e]) > 0.405 then
                    set sc = CM_Dist(cmThX[a], cmThY[a], cmThX[e], cmThY[e]) + cmThDef[e] * w
                    if avx != 0.0 or avy != 0.0 then
                        if CM_Dist(cmThX[e], cmThY[e], avx, avy) < 3500.0 then
                            set sc = sc + 100000.0
                        endif
                    endif
                    if cmPickE < 0 or sc < best then
                        set best = sc
                        set cmPickA = a
                        set cmPickE = e
                    endif
                endif
                set e = e + 1
            endloop
        endif
        set a = a + 1
    endloop
    if cmPickE < 0 then
        return false
    endif
    if (avx != 0.0 or avy != 0.0) and best >= 100000.0 then
        return false
    endif
    return true
endfunction

// the enemy base that suits an army standing at (x, y) best; -1 when none is left
function CM_PickFrom takes integer t, integer L, real x, real y, unit ex returns integer
    local integer e = 0
    local integer best = -1
    local real bs = 0.0
    local real sc
    loop
        exitwhen e >= cmThN
        if cmThTeam[e] != t and cmThU[e] != ex and GetWidgetLife(cmThU[e]) > 0.405 then
            set sc = CM_Dist(x, y, cmThX[e], cmThY[e]) + cmThDef[e] * CM_DefW(L)
            if best < 0 or sc < bs then
                set best = e
                set bs = sc
            endif
        endif
        set e = e + 1
    endloop
    return best
endfunction

// gathering point of the team: a little in front of its front-most base, towards the target
function CM_MakeStage takes integer t, integer ai, integer ei returns nothing
    local real ax = cmThX[ai]
    local real ay = cmThY[ai]
    local real d = CM_Dist(ax, ay, cmThX[ei], cmThY[ei])
    local real f = 0.0
    local integer n
    if d > 0.0 then
        set f = RMinBJ(2200.0, d * 0.4) / d
    endif
    set cmStX[t] = ax + (cmThX[ei] - ax) * f
    set cmStY[t] = ay + (cmThY[ei] - ay) * f
    set n = Nav_NodeAt(cmStX[t], cmStY[t])
    if n >= 0 then
        set cmStX[t] = navX[n]
        set cmStY[t] = navY[n]
    endif
endfunction

// next waypoint of army q on its way to (tx, ty) -> cmWX / cmWY
function CM_Waypoint takes integer q, real tx, real ty returns nothing
    set cmWX = tx
    set cmWY = ty
    if cmTLvl[q / 2] < 1 then
        return
    endif
    call Nav_Request(q, tx, ty)
    if Nav_Step(q, cmSqCX[q], cmSqCY[q], 3) then
        if CM_Dist(cmSqCX[q], cmSqCY[q], tx, ty) > 2600.0 then
            set cmWX = navOX
            set cmWY = navOY
        endif
    endif
endfunction

//---------------------------------------------------------------------------
//  orders
//---------------------------------------------------------------------------
function CM_Orders takes integer t, integer s, real x, real y, boolean atk returns nothing
    local integer i = 0
    local integer L = cmTLvl[t]
    local unit u
    loop
        exitwhen i >= cmUN
        if cmUS[i] == s then
            set u = cmU[i]
            if L >= 1 and IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) < 0.28 * GetUnitState(u, UNIT_STATE_MAX_LIFE) then
                call CM_Move(u, cmStX[t], cmStY[t])
            elseif atk then
                call CM_Attack(u, x, y)
            else
                call CM_Move(u, x, y)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function CM_OrdersTarget takes integer s, unit tg returns nothing
    local integer i = 0
    loop
        exitwhen i >= cmUN
        if cmUS[i] == s and CM_Free(cmU[i]) then
            call IssueTargetOrder(cmU[i], "attack", tg)
        endif
        set i = i + 1
    endloop
endfunction

// an assist / ambush order overrides the normal plan for a few seconds
function CM_Override takes integer q, boolean doOrd returns boolean
    local integer t = q / 2
    if cmT < cmSqUntil[q] then
        if doOrd then
            call CM_Orders(t, q - t * 2, cmSqUX[q], cmSqUY[q], true)
            set cmSqIssue[q] = cmT
        endif
        return true
    endif
    return false
endfunction

// the target of army s fell: finish the buildings around it, then go for the next base, else stand down
function CM_NextTarget takes integer t, integer s returns nothing
    local integer q = t * 2 + s
    local integer L = cmTLvl[t]
    local group g = CreateGroup()
    local unit u
    local unit best = null
    local unit ex = null
    local real bd = 0.0
    local real d
    local real x = cmSqCX[q]
    local real y = cmSqCY[q]
    local integer p
    local integer e
    call GroupEnumUnitsInRange(g, x, y, 2300.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            set d = CM_Dist(x, y, GetUnitX(u), GetUnitY(u))
            if best == null or d < bd then
                set best = u
                set bd = d
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if best != null then
        set cmSqTU[q] = best
        set cmSqTX[q] = GetUnitX(best)
        set cmSqTY[q] = GetUnitY(best)
        set cmSqSt[q] = 3
        set cmSqIssue[q] = -100.0
        set u = null
        set best = null
        return
    endif
    if s == 1 then
        set ex = cmSqTU[t * 2]
    endif
    set e = CM_PickFrom(t, L, x, y, ex)
    if e < 0 and s == 1 then
        set e = CM_PickFrom(t, L, x, y, null)
    endif
    if e >= 0 then
        set cmSqTU[q] = cmThU[e]
        set cmSqTX[q] = cmThX[e]
        set cmSqTY[q] = cmThY[e]
        set cmSqSt[q] = 2
        set cmSqIssue[q] = -100.0
    elseif s == 0 then
        call CM_Disband(t)
    else
        set cmSqSt[q] = 4
        set cmSqSince[q] = cmT
    endif
    set u = null
    set best = null
    set ex = null
endfunction

function CM_TeamName takes integer t returns string
    if t == 0 then
        return "Western Front"
    endif
    return "Eastern Front"
endfunction

function CM_LevelName takes integer L returns string
    if L >= 2 then
        return "Insane"
    elseif L == 1 then
        return "Normal"
    endif
    return "Easy"
endfunction

// the army is gathered: march. Normal and Insane split off a second army, Insane sometimes feints with it.
function CM_Launch takes integer t returns nothing
    local integer q = t * 2
    local integer L = cmTLvl[t]
    local integer i
    local integer k = 0
    local boolean split = false
    local boolean feint = false
    if L >= 1 and cmSqPow[q] >= CM_FlankMin(L) then
        if CM_FrontPair(t, L, cmSqTU[q], cmSqTX[q], cmSqTY[q]) then
            set split = true
            set i = 0
            loop
                exitwhen i >= cmUN
                if cmUS[i] == 0 then
                    if ModuloInteger(k, 10) < 3 then
                        call GroupRemoveUnit(cmG[q], cmU[i])
                        call GroupAddUnit(cmG[q + 1], cmU[i])
                        set cmUS[i] = 1
                    endif
                    set k = k + 1
                endif
                set i = i + 1
            endloop
            call CM_Recalc(t)
            set cmSqTU[q + 1] = cmThU[cmPickE]
            set cmSqTX[q + 1] = cmThX[cmPickE]
            set cmSqTY[q + 1] = cmThY[cmPickE]
            set cmSqSt[q + 1] = 2
            set cmSqSince[q + 1] = cmT
            set cmSqIssue[q + 1] = -100.0
            set cmSqUntil[q + 1] = 0.0
            if L >= 2 and GetRandomInt(1, 100) <= 60 then
                set feint = true
            endif
        endif
    endif
    if feint then
        set cmSqSt[q] = 6
    else
        set cmSqSt[q] = 2
    endif
    set cmSqSince[q] = cmT
    set cmSqIssue[q] = -100.0
    if split and feint then
        call Msg("|cffff8040[AI Commander]|r " + CM_TeamName(t) + " (" + CM_LevelName(L) + ") sends a decoy force while the main army prepares to strike elsewhere.")
    elseif split then
        call Msg("|cffff8040[AI Commander]|r " + CM_TeamName(t) + " (" + CM_LevelName(L) + ") attacks on two fronts.")
    else
        call Msg("|cffff8040[AI Commander]|r " + CM_TeamName(t) + " (" + CM_LevelName(L) + ") marches out with its combined army.")
    endif
endfunction

//---------------------------------------------------------------------------
//  the main army
//---------------------------------------------------------------------------
function CM_Main takes integer t returns nothing
    local integer q = t * 2
    local integer L = cmTLvl[t]
    local integer st = cmSqSt[q]
    local real total = cmSqPow[q] + cmSqPow[q + 1] + cmResPow[t]
    local boolean doOrd = (cmT - cmSqIssue[q] >= CM_Interval(L))
    local real ep
    local real gat
    local integer e

    // idle: the team waits until it is strong enough, then the front-line pair of bases gives target and gathering point
    if st == 0 then
        if total >= CM_LaunchPow(L) and cmT >= CM_MinTime(L) and cmT >= cmCool[t] and cmThN > 0 then
            if CM_FrontPair(t, L, null, 0.0, 0.0) then
                set cmSqTU[q] = cmThU[cmPickE]
                set cmSqTX[q] = cmThX[cmPickE]
                set cmSqTY[q] = cmThY[cmPickE]
                call CM_MakeStage(t, cmPickA, cmPickE)
                call CM_JoinReserve(t, 0)
                set cmSqSince[q] = cmT
                set cmSqIssue[q] = -100.0
                set cmSqUntil[q] = 0.0
                if L == 0 then
                    set cmSqSt[q] = 2
                    call Msg("|cffff8040[AI Commander]|r " + CM_TeamName(t) + " (" + CM_LevelName(L) + ") marches out.")
                else
                    set cmSqSt[q] = 1
                endif
            endif
        endif
        return
    endif

    // both armies are gone: start over
    if cmSqN[q] == 0 and cmSqN[q + 1] == 0 then
        set cmSqSt[q] = 0
        set cmSqSt[q + 1] = 0
        set cmCool[t] = cmT + 40.0
        return
    endif

    // bait and ambush: the second army runs home with the enemy on its heels, the main army meets them half way
    if L >= 2 and cmSqSt[q + 1] == 4 and cmSqN[q + 1] > 0 and cmSqN[q] > 0 and cmT - cmSqSince[q + 1] < 14.0 then
        if CM_EnemyPow(t, cmSqCX[q + 1], cmSqCY[q + 1], 1300.0) >= 6.0 then
            set cmSqUntil[q] = cmT + 8.0
            set cmSqUX[q] = cmSqCX[q + 1]
            set cmSqUY[q] = cmSqCY[q + 1]
        endif
    endif
    if CM_Override(q, doOrd) then
        return
    endif

    // new units join while the army is still at home; a strong reserve during the march goes as a second wave
    if cmResPow[t] > 0.0 then
        if st == 1 or st == 6 or st == 4 then
            call CM_JoinReserve(t, 0)
        elseif L >= 1 and (st == 2 or st == 3) and cmSqSt[q + 1] == 0 and cmResPow[t] >= CM_LaunchPow(L) * 0.5 and cmSqTU[q] != null then
            call CM_JoinReserve(t, 1)
            set cmSqTU[q + 1] = cmSqTU[q]
            set cmSqTX[q + 1] = cmSqTX[q]
            set cmSqTY[q + 1] = cmSqTY[q]
            set cmSqSt[q + 1] = 2
            set cmSqSince[q + 1] = cmT
            set cmSqIssue[q + 1] = -100.0
            set cmSqUntil[q + 1] = 0.0
        endif
    endif

    if st == 1 then
        // gathering at the stage point together with the allies
        set gat = CM_Near(0, cmStX[t], cmStY[t], 1900.0)
        if (cmSqPow[q] > 0.0 and gat >= cmSqPow[q] * 0.7) or cmT - cmSqSince[q] >= 70.0 then
            call CM_Launch(t)
        elseif doOrd then
            call CM_Orders(t, 0, cmStX[t], cmStY[t], true)
            set cmSqIssue[q] = cmT
        endif
    elseif st == 6 then
        // feint: wait at the stage point until the decoy force is engaged
        if cmSqSt[q + 1] == 3 or cmSqSt[q + 1] == 0 or cmT - cmSqSince[q] >= 55.0 then
            set cmSqSt[q] = 2
            set cmSqSince[q] = cmT
            set cmSqIssue[q] = -100.0
        elseif doOrd then
            call CM_Orders(t, 0, cmStX[t], cmStY[t], true)
            set cmSqIssue[q] = cmT
        endif
    elseif st == 2 or st == 3 then
        if cmSqTU[q] == null or GetWidgetLife(cmSqTU[q]) <= 0.405 then
            call CM_NextTarget(t, 0)
            return
        endif
        if L >= 1 and cmSqN[q] > 0 and cmT - cmSqSince[q] >= 8.0 then
            set ep = CM_EnemyPow(t, cmSqCX[q], cmSqCY[q], 1700.0)
            if ep >= 8.0 and cmSqPow[q] < CM_RetreatRatio(L) * ep then
                set cmSqSt[q] = 4
                set cmSqSince[q] = cmT
                set cmSqIssue[q] = -100.0
                return
            endif
        endif
        if st == 2 and cmSqN[q] > 0 and CM_Dist(cmSqCX[q], cmSqCY[q], cmSqTX[q], cmSqTY[q]) < 3000.0 then
            set cmSqSt[q] = 3
            set st = 3
        endif
        if doOrd then
            if st == 2 then
                call CM_Waypoint(q, cmSqTX[q], cmSqTY[q])
                call CM_Orders(t, 0, cmWX, cmWY, true)
            else
                set ep = CM_EnemyPow(t, cmSqCX[q], cmSqCY[q], 1400.0)
                if ep < 2.0 and IsUnitType(cmSqTU[q], UNIT_TYPE_STRUCTURE) and L >= 1 then
                    call CM_OrdersTarget(0, cmSqTU[q])
                else
                    call CM_Orders(t, 0, cmSqTX[q], cmSqTY[q], true)
                endif
            endif
            set cmSqIssue[q] = cmT
        endif
    elseif st == 4 then
        // fall back to the stage point, regroup, come again
        if doOrd then
            call CM_Orders(t, 0, cmStX[t], cmStY[t], cmT - cmSqSince[q] >= 6.0)
            set cmSqIssue[q] = cmT
        endif
        if cmT - cmSqSince[q] >= 20.0 then
            if total >= CM_LaunchPow(L) * 0.65 then
                set e = CM_PickFrom(t, L, cmStX[t], cmStY[t], null)
                if e >= 0 then
                    set cmSqTU[q] = cmThU[e]
                    set cmSqTX[q] = cmThX[e]
                    set cmSqTY[q] = cmThY[e]
                    set cmSqSt[q] = 2
                    set cmSqSince[q] = cmT
                    set cmSqIssue[q] = -100.0
                else
                    call CM_Disband(t)
                endif
            elseif cmT - cmSqSince[q] >= 70.0 then
                call CM_Disband(t)
            endif
        endif
    endif
endfunction

//---------------------------------------------------------------------------
//  the second army
//---------------------------------------------------------------------------
function CM_Flank takes integer t returns nothing
    local integer q = t * 2 + 1
    local integer L = cmTLvl[t]
    local integer st = cmSqSt[q]
    local boolean doOrd = (cmT - cmSqIssue[q] >= CM_Interval(L))
    local real ep
    local integer i
    if st == 0 then
        return
    endif
    if cmSqN[q] == 0 then
        set cmSqSt[q] = 0
        return
    endif
    if CM_Override(q, doOrd) then
        return
    endif
    if st == 2 or st == 3 then
        if cmSqTU[q] == null or GetWidgetLife(cmSqTU[q]) <= 0.405 then
            call CM_NextTarget(t, 1)
            return
        endif
        if cmT - cmSqSince[q] >= 8.0 then
            set ep = CM_EnemyPow(t, cmSqCX[q], cmSqCY[q], 1700.0)
            if ep >= 8.0 and cmSqPow[q] < CM_RetreatRatio(L) * ep then
                set cmSqSt[q] = 4
                set cmSqSince[q] = cmT
                set cmSqIssue[q] = -100.0
                return
            endif
        endif
        if st == 2 and CM_Dist(cmSqCX[q], cmSqCY[q], cmSqTX[q], cmSqTY[q]) < 3000.0 then
            set cmSqSt[q] = 3
            set st = 3
        endif
        if doOrd then
            if st == 2 then
                call CM_Waypoint(q, cmSqTX[q], cmSqTY[q])
                call CM_Orders(t, 1, cmWX, cmWY, true)
            else
                set ep = CM_EnemyPow(t, cmSqCX[q], cmSqCY[q], 1400.0)
                if ep < 2.0 and IsUnitType(cmSqTU[q], UNIT_TYPE_STRUCTURE) then
                    call CM_OrdersTarget(1, cmSqTU[q])
                else
                    call CM_Orders(t, 1, cmSqTX[q], cmSqTY[q], true)
                endif
            endif
            set cmSqIssue[q] = cmT
        endif
    elseif st == 4 then
        if doOrd then
            call CM_Orders(t, 1, cmStX[t], cmStY[t], false)
            set cmSqIssue[q] = cmT
        endif
        if cmT - cmSqSince[q] >= 16.0 then
            // rejoin the main army
            if cmSqSt[q - 1] == 0 then
                call GroupClear(cmG[q])
            else
                set i = 0
                loop
                    exitwhen i >= cmUN
                    if cmUS[i] == 1 then
                        call GroupRemoveUnit(cmG[q], cmU[i])
                        call GroupAddUnit(cmG[q - 1], cmU[i])
                        set cmUS[i] = 0
                    endif
                    set i = i + 1
                endloop
                call CM_Recalc(t)
            endif
            set cmSqSt[q] = 0
            set cmSqTU[q] = null
        endif
    endif
endfunction

//---------------------------------------------------------------------------
//  slow jobs: bases, defence of allies, trading resources between allied computers
//---------------------------------------------------------------------------
function CM_Threats takes integer t returns nothing
    local integer i = 0
    local integer s
    local integer q
    local integer L = cmTLvl[t]
    local real best = 0.0
    local real ep
    local real range = 6000.0
    set cmThrP[t] = 0.0
    loop
        exitwhen i >= cmThN
        if cmThTeam[i] == t then
            set ep = CM_EnemyPow(t, cmThX[i], cmThY[i], 1300.0)
            if ep > best then
                set best = ep
                set cmThrP[t] = ep
                set cmThrX[t] = cmThX[i]
                set cmThrY[t] = cmThY[i]
            endif
        endif
        set i = i + 1
    endloop
    if L < 1 or best < 6.0 then
        return
    endif
    if L >= 2 then
        set range = 11000.0
    endif
    set s = 0
    loop
        exitwhen s > 1
        set q = t * 2 + s
        if cmSqN[q] > 0 and cmT >= cmSqUntil[q] then
            if cmSqSt[q] == 1 or cmSqSt[q] == 2 or cmSqSt[q] == 6 or (cmSqSt[q] == 3 and L >= 2 and best > cmSqPow[q] * 0.7) then
                if CM_Dist(cmSqCX[q], cmSqCY[q], cmThrX[t], cmThrY[t]) < range then
                    set cmSqUntil[q] = cmT + 14.0
                    set cmSqUX[q] = cmThrX[t]
                    set cmSqUY[q] = cmThrY[t]
                    set cmSqIssue[q] = -100.0
                endif
            endif
        endif
        set s = s + 1
    endloop
endfunction

function CM_Trade takes nothing returns nothing
    local integer t = 0
    local integer p
    local integer hi
    local integer lo
    local integer gh
    local integer gl
    local integer g
    local integer rich
    local integer poor
    local integer amt
    local integer pass
    loop
        exitwhen t > 1
        if cmTLvl[t] >= 1 then
            set pass = 0
            loop
                exitwhen pass > 1
                set hi = -1
                set lo = -1
                set gh = 0
                set gl = 0
                set p = t * 6
                loop
                    exitwhen p > t * 6 + 5
                    if cmLvl[p] >= 0 and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
                        if pass == 0 then
                            set g = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
                        else
                            set g = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)
                        endif
                        if hi < 0 or g > gh then
                            set hi = p
                            set gh = g
                        endif
                        if lo < 0 or g < gl then
                            set lo = p
                            set gl = g
                        endif
                    endif
                    set p = p + 1
                endloop
                if pass == 0 then
                    if cmTLvl[t] >= 2 then
                        set rich = 1400
                        set poor = 500
                    else
                        set rich = 2200
                        set poor = 400
                    endif
                else
                    if cmTLvl[t] >= 2 then
                        set rich = 900
                        set poor = 200
                    else
                        set rich = 1500
                        set poor = 100
                    endif
                endif
                if hi >= 0 and lo >= 0 and hi != lo and gh >= rich and gl <= poor then
                    set amt = IMinBJ((gh - gl) / 3, 1500)
                    if pass == 0 then
                        call SetPlayerState(Player(hi), PLAYER_STATE_RESOURCE_GOLD, gh - amt)
                        call SetPlayerState(Player(lo), PLAYER_STATE_RESOURCE_GOLD, gl + amt)
                    else
                        call SetPlayerState(Player(hi), PLAYER_STATE_RESOURCE_LUMBER, gh - amt)
                        call SetPlayerState(Player(lo), PLAYER_STATE_RESOURCE_LUMBER, gl + amt)
                    endif
                endif
                set pass = pass + 1
            endloop
        endif
        set t = t + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  LEGENDARY HEROES FOR THE COMPUTERS
//  Normal recruits one, Insane two. They learn their skills, cast them with sense, and are revived at home.
//  The spell table (CH_Data) is generated from the map's own object data: base spell -> order, target type, range.
//    kind 1 = no target, needs enemies close   2 = enemy unit   3 = point at the enemy   4 = heals an ally
//         5 = shield when badly hurt           6 = buff, enemies in sight   7 = buff on itself
//---------------------------------------------------------------------------
function CH_Data takes nothing returns nothing
    set chN = 21
    set chHero[0] = 'H0LK'
    set chAb[0] = 'A0L8'
    set chOrd[0] = "cloudoffog"
    set chKind[0] = 2
    set chRng[0] = 700.0
    set chLvMax[0] = 3
    set chLvReq[0] = 1
    set chAb[1] = 'A0L6'
    set chOrd[1] = "chemicalrage"
    set chKind[1] = 1
    set chRng[1] = 600.0
    set chLvMax[1] = 1
    set chLvReq[1] = 6
    set chAb[2] = 'A0L3'
    set chOrd[2] = "clusterrockets"
    set chKind[2] = 1
    set chRng[2] = 600.0
    set chLvMax[2] = 3
    set chLvReq[2] = 1
    set chAb[3] = 'A0L1'
    set chOrd[3] = "channel"
    set chKind[3] = 3
    set chRng[3] = 550.0
    set chLvMax[3] = 3
    set chLvReq[3] = 1
    set chHero[1] = 'H0KY'
    set chAb[5] = 'A0K1'
    set chOrd[5] = "chainlightning"
    set chKind[5] = 2
    set chRng[5] = 700.0
    set chLvMax[5] = 3
    set chLvReq[5] = 1
    set chAb[6] = 'A0K2'
    set chLvMax[6] = 3
    set chLvReq[6] = 1
    set chAb[7] = 'A0K4'
    set chOrd[7] = "carrionswarm"
    set chKind[7] = 3
    set chRng[7] = 950.0
    set chLvMax[7] = 3
    set chLvReq[7] = 1
    set chAb[8] = 'A0K6'
    set chOrd[8] = "summongrizzly"
    set chKind[8] = 1
    set chRng[8] = 700.0
    set chLvMax[8] = 1
    set chLvReq[8] = 6
    set chHero[2] = 'H0MG'
    set chAb[10] = 'A0M1'
    set chOrd[10] = "carrionswarm"
    set chKind[10] = 3
    set chRng[10] = 800.0
    set chLvMax[10] = 3
    set chLvReq[10] = 1
    set chAb[11] = 'A0M2'
    set chOrd[11] = "thunderclap"
    set chKind[11] = 1
    set chRng[11] = 700.0
    set chLvMax[11] = 3
    set chLvReq[11] = 1
    set chAb[12] = 'A0M3'
    set chLvMax[12] = 3
    set chLvReq[12] = 1
    set chAb[13] = 'A0M4'
    set chOrd[13] = "blizzard"
    set chKind[13] = 3
    set chRng[13] = 700.0
    set chLvMax[13] = 1
    set chLvReq[13] = 6
    set chHero[3] = 'H0DK'
    set chAb[15] = 'A0T1'
    set chOrd[15] = "carrionswarm"
    set chKind[15] = 3
    set chRng[15] = 700.0
    set chLvMax[15] = 3
    set chLvReq[15] = 1
    set chAb[16] = 'A0T2'
    set chOrd[16] = "roar"
    set chKind[16] = 6
    set chRng[16] = 700.0
    set chLvMax[16] = 3
    set chLvReq[16] = 1
    set chAb[17] = 'A0T3'
    set chLvMax[17] = 3
    set chLvReq[17] = 1
    set chAb[18] = 'A0T4'
    set chOrd[18] = "animatedead"
    set chKind[18] = 1
    set chRng[18] = 700.0
    set chLvMax[18] = 1
    set chLvReq[18] = 6
    set chHero[4] = 'H0BM'
    set chAb[20] = 'A0B1'
    set chOrd[20] = "frostnova"
    set chKind[20] = 2
    set chRng[20] = 600.0
    set chLvMax[20] = 3
    set chLvReq[20] = 1
    set chAb[21] = 'A0B2'
    set chOrd[21] = "fanofknives"
    set chKind[21] = 1
    set chRng[21] = 700.0
    set chLvMax[21] = 3
    set chLvReq[21] = 1
    set chAb[22] = 'A0B3'
    set chLvMax[22] = 3
    set chLvReq[22] = 1
    set chAb[23] = 'A0B4'
    set chOrd[23] = "whirlwind"
    set chKind[23] = 1
    set chRng[23] = 700.0
    set chLvMax[23] = 1
    set chLvReq[23] = 6
    set chHero[5] = 'H0ZS'
    set chAb[25] = 'A0Z1'
    set chOrd[25] = "frostnova"
    set chKind[25] = 2
    set chRng[25] = 600.0
    set chLvMax[25] = 3
    set chLvReq[25] = 1
    set chAb[26] = 'A0Z2'
    set chOrd[26] = "carrionswarm"
    set chKind[26] = 3
    set chRng[26] = 700.0
    set chLvMax[26] = 3
    set chLvReq[26] = 1
    set chAb[27] = 'A0Z3'
    set chOrd[27] = "thunderclap"
    set chKind[27] = 1
    set chRng[27] = 700.0
    set chLvMax[27] = 3
    set chLvReq[27] = 1
    set chAb[28] = 'A0Z4'
    set chOrd[28] = "thunderbolt"
    set chKind[28] = 2
    set chRng[28] = 600.0
    set chLvMax[28] = 1
    set chLvReq[28] = 6
    set chHero[6] = 'H0VW'
    set chAb[30] = 'A0V1'
    set chOrd[30] = "frostnova"
    set chKind[30] = 2
    set chRng[30] = 800.0
    set chLvMax[30] = 3
    set chLvReq[30] = 1
    set chAb[31] = 'A0V2'
    set chOrd[31] = "thunderbolt"
    set chKind[31] = 2
    set chRng[31] = 300.0
    set chLvMax[31] = 3
    set chLvReq[31] = 1
    set chAb[32] = 'A0V3'
    set chLvMax[32] = 3
    set chLvReq[32] = 1
    set chAb[33] = 'A0V4'
    set chOrd[33] = "firebolt"
    set chKind[33] = 2
    set chRng[33] = 300.0
    set chLvMax[33] = 1
    set chLvReq[33] = 6
    set chHero[7] = 'H0EL'
    set chAb[35] = 'A0E1'
    set chOrd[35] = "chainlightning"
    set chKind[35] = 2
    set chRng[35] = 700.0
    set chLvMax[35] = 3
    set chLvReq[35] = 1
    set chAb[36] = 'A0E2'
    set chOrd[36] = "holybolt"
    set chKind[36] = 4
    set chRng[36] = 700.0
    set chLvMax[36] = 3
    set chLvReq[36] = 1
    set chAb[37] = 'A0E3'
    set chLvMax[37] = 3
    set chLvReq[37] = 1
    set chAb[38] = 'A0E4'
    set chOrd[38] = "starfall"
    set chKind[38] = 1
    set chRng[38] = 700.0
    set chLvMax[38] = 1
    set chLvReq[38] = 6
    set chHero[8] = 'H0RB'
    set chAb[40] = 'A0G1'
    set chOrd[40] = "deathcoil"
    set chKind[40] = 2
    set chRng[40] = 700.0
    set chLvMax[40] = 3
    set chLvReq[40] = 1
    set chAb[41] = 'A0G2'
    set chOrd[41] = "thunderclap"
    set chKind[41] = 1
    set chRng[41] = 700.0
    set chLvMax[41] = 3
    set chLvReq[41] = 1
    set chAb[42] = 'A0G3'
    set chLvMax[42] = 3
    set chLvReq[42] = 1
    set chAb[43] = 'A0G4'
    set chOrd[43] = "deathanddecay"
    set chKind[43] = 3
    set chRng[43] = 700.0
    set chLvMax[43] = 1
    set chLvReq[43] = 6
    set chHero[9] = 'H0YS'
    set chAb[45] = 'A0Y1'
    set chOrd[45] = "breathoffire"
    set chKind[45] = 3
    set chRng[45] = 700.0
    set chLvMax[45] = 3
    set chLvReq[45] = 1
    set chAb[46] = 'A0Y2'
    set chOrd[46] = "sleep"
    set chKind[46] = 2
    set chRng[46] = 700.0
    set chLvMax[46] = 3
    set chLvReq[46] = 1
    set chAb[47] = 'A0Y3'
    set chOrd[47] = "healingwave"
    set chKind[47] = 4
    set chRng[47] = 700.0
    set chLvMax[47] = 3
    set chLvReq[47] = 1
    set chAb[48] = 'A0Y4'
    set chLvMax[48] = 1
    set chLvReq[48] = 6
    set chHero[10] = 'H0KL'
    set chAb[50] = 'A0P1'
    set chOrd[50] = "thunderbolt"
    set chKind[50] = 2
    set chRng[50] = 800.0
    set chLvMax[50] = 3
    set chLvReq[50] = 1
    set chAb[51] = 'A0P2'
    set chOrd[51] = "waterelemental"
    set chKind[51] = 1
    set chRng[51] = 700.0
    set chLvMax[51] = 3
    set chLvReq[51] = 1
    set chAb[52] = 'A0P3'
    set chLvMax[52] = 3
    set chLvReq[52] = 1
    set chAb[53] = 'A0P4'
    set chOrd[53] = "frostnova"
    set chKind[53] = 2
    set chRng[53] = 400.0
    set chLvMax[53] = 1
    set chLvReq[53] = 6
    set chHero[11] = 'H0XV'
    set chAb[55] = 'A0H1'
    set chOrd[55] = "carrionswarm"
    set chKind[55] = 3
    set chRng[55] = 800.0
    set chLvMax[55] = 3
    set chLvReq[55] = 1
    set chAb[56] = 'A0H2'
    set chOrd[56] = "thunderclap"
    set chKind[56] = 1
    set chRng[56] = 450.0
    set chLvMax[56] = 3
    set chLvReq[56] = 1
    set chAb[57] = 'A0H3'
    set chLvMax[57] = 3
    set chLvReq[57] = 1
    set chAb[58] = 'A0H4'
    set chOrd[58] = "channel"
    set chKind[58] = 3
    set chRng[58] = 800.0
    set chLvMax[58] = 1
    set chLvReq[58] = 6
    set chHero[12] = 'H0YR'
    set chAb[60] = 'A0J1'
    set chOrd[60] = "thunderclap"
    set chKind[60] = 1
    set chRng[60] = 700.0
    set chLvMax[60] = 3
    set chLvReq[60] = 1
    set chAb[61] = 'A0J2'
    set chOrd[61] = "frostnova"
    set chKind[61] = 4
    set chRng[61] = 750.0
    set chLvMax[61] = 3
    set chLvReq[61] = 1
    set chAb[62] = 'A0J3'
    set chOrd[62] = "carrionswarm"
    set chKind[62] = 3
    set chRng[62] = 850.0
    set chLvMax[62] = 3
    set chLvReq[62] = 1
    set chAb[63] = 'A0J4'
    set chOrd[63] = "stomp"
    set chKind[63] = 1
    set chRng[63] = 700.0
    set chLvMax[63] = 1
    set chLvReq[63] = 6
    set chHero[13] = 'H0DN'
    set chAb[65] = 'A0N1'
    set chLvMax[65] = 3
    set chLvReq[65] = 1
    set chAb[66] = 'A0N2'
    set chLvMax[66] = 3
    set chLvReq[66] = 1
    set chAb[67] = 'A0N3'
    set chLvMax[67] = 3
    set chLvReq[67] = 1
    set chAb[68] = 'A0N4'
    set chOrd[68] = "thunderbolt"
    set chKind[68] = 2
    set chRng[68] = 600.0
    set chLvMax[68] = 1
    set chLvReq[68] = 6
    set chHero[14] = 'H0JX'
    set chAb[70] = 'A0W1'
    set chLvMax[70] = 3
    set chLvReq[70] = 1
    set chAb[71] = 'A0W2'
    set chLvMax[71] = 3
    set chLvReq[71] = 1
    set chAb[72] = 'A0W3'
    set chOrd[72] = "avatar"
    set chKind[72] = 1
    set chRng[72] = 700.0
    set chLvMax[72] = 3
    set chLvReq[72] = 1
    set chAb[73] = 'A0W4'
    set chOrd[73] = "stoneform"
    set chKind[73] = 1
    set chRng[73] = 700.0
    set chLvMax[73] = 1
    set chLvReq[73] = 6
    set chHero[15] = 'H0AY'
    set chAb[75] = 'A0A1'
    set chOrd[75] = "carrionswarm"
    set chKind[75] = 3
    set chRng[75] = 800.0
    set chLvMax[75] = 3
    set chLvReq[75] = 1
    set chAb[76] = 'A0A2'
    set chLvMax[76] = 3
    set chLvReq[76] = 1
    set chAb[77] = 'A0A3'
    set chOrd[77] = "silence"
    set chKind[77] = 3
    set chRng[77] = 700.0
    set chLvMax[77] = 3
    set chLvReq[77] = 1
    set chAb[78] = 'A0A4'
    set chOrd[78] = "rainoffire"
    set chKind[78] = 3
    set chRng[78] = 800.0
    set chLvMax[78] = 1
    set chLvReq[78] = 6
    set chHero[16] = 'H0GA'
    set chAb[80] = 'A0C1'
    set chOrd[80] = "thunderbolt"
    set chKind[80] = 2
    set chRng[80] = 700.0
    set chLvMax[80] = 3
    set chLvReq[80] = 1
    set chAb[81] = 'A0C2'
    set chOrd[81] = "thunderclap"
    set chKind[81] = 1
    set chRng[81] = 700.0
    set chLvMax[81] = 3
    set chLvReq[81] = 1
    set chAb[82] = 'A0C3'
    set chLvMax[82] = 3
    set chLvReq[82] = 1
    set chAb[83] = 'A0C4'
    set chOrd[83] = "carrionswarm"
    set chKind[83] = 3
    set chRng[83] = 700.0
    set chLvMax[83] = 1
    set chLvReq[83] = 6
    set chHero[17] = 'H0MA'
    set chAb[85] = 'A0D1'
    set chOrd[85] = "frostnova"
    set chKind[85] = 2
    set chRng[85] = 700.0
    set chLvMax[85] = 3
    set chLvReq[85] = 1
    set chAb[86] = 'A0D2'
    set chOrd[86] = "thunderclap"
    set chKind[86] = 1
    set chRng[86] = 700.0
    set chLvMax[86] = 3
    set chLvReq[86] = 1
    set chAb[87] = 'A0D3'
    set chOrd[87] = "frostarmor"
    set chKind[87] = 7
    set chRng[87] = 700.0
    set chLvMax[87] = 3
    set chLvReq[87] = 1
    set chAb[88] = 'A0D4'
    set chOrd[88] = "carrionswarm"
    set chKind[88] = 3
    set chRng[88] = 800.0
    set chLvMax[88] = 1
    set chLvReq[88] = 6
    set chHero[18] = 'H0MO'
    set chAb[90] = 'A0O1'
    set chOrd[90] = "deathcoil"
    set chKind[90] = 2
    set chRng[90] = 700.0
    set chLvMax[90] = 3
    set chLvReq[90] = 1
    set chAb[91] = 'A0O2'
    set chLvMax[91] = 3
    set chLvReq[91] = 1
    set chAb[92] = 'A0O3'
    set chLvMax[92] = 3
    set chLvReq[92] = 1
    set chAb[93] = 'A0O4'
    set chLvMax[93] = 1
    set chLvReq[93] = 6
    set chHero[19] = 'H0TY'
    set chAb[95] = 'A1T1'
    set chLvMax[95] = 3
    set chLvReq[95] = 1
    set chAb[96] = 'A1T2'
    set chLvMax[96] = 3
    set chLvReq[96] = 1
    set chAb[97] = 'A1T3'
    set chLvMax[97] = 3
    set chLvReq[97] = 1
    set chAb[98] = 'A1T4'
    set chOrd[98] = "avatar"
    set chKind[98] = 6
    set chRng[98] = 700.0
    set chLvMax[98] = 1
    set chLvReq[98] = 6
    set chHero[20] = 'H0WM'
    set chAb[100] = 'A1W1'
    set chOrd[100] = "frostnova"
    set chKind[100] = 2
    set chRng[100] = 700.0
    set chLvMax[100] = 3
    set chLvReq[100] = 1
    set chAb[101] = 'A1W2'
    set chOrd[101] = "blizzard"
    set chKind[101] = 3
    set chRng[101] = 700.0
    set chLvMax[101] = 3
    set chLvReq[101] = 1
    set chAb[102] = 'A1W3'
    set chOrd[102] = "frostarmor"
    set chKind[102] = 7
    set chRng[102] = 700.0
    set chLvMax[102] = 3
    set chLvReq[102] = 1
    set chAb[103] = 'A1W4'
    set chOrd[103] = "thunderclap"
    set chKind[103] = 1
    set chRng[103] = 700.0
    set chLvMax[103] = 1
    set chLvReq[103] = 6
endfunction


// index of a hero type in the table, -1 when it is not a legendary hero
function CH_Idx takes integer id returns integer
    local integer i = 0
    loop
        exitwhen i >= chN
        if chHero[i] == id then
            return i
        endif
        set i = i + 1
    endloop
    return -1
endfunction

// spend skill points: the ultimate as soon as it is allowed, otherwise the lowest of the others
function CH_Learn takes unit h, integer hi returns nothing
    local integer tries = 0
    local integer a
    local integer k
    local integer lv
    local integer best
    local integer bl
    local integer hl
    loop
        exitwhen GetHeroSkillPoints(h) <= 0 or tries > 4
        set tries = tries + 1
        set hl = GetHeroLevel(h)
        set best = -1
        set bl = 99
        set a = 0
        loop
            exitwhen a > 4
            set k = hi * 5 + a
            if chAb[k] != 0 then
                set lv = GetUnitAbilityLevel(h, chAb[k])
                if lv < chLvMax[k] then
                    if chLvReq[k] >= 6 then
                        if hl >= chLvReq[k] + 6 * lv then
                            set best = k
                            set bl = -1
                        endif
                    elseif hl >= 1 + 2 * lv and lv < bl then
                        set best = k
                        set bl = lv
                    endif
                endif
            endif
            set a = a + 1
        endloop
        if best < 0 then
            return
        endif
        call SelectHeroSkill(h, chAb[best])
    endloop
endfunction

// look around the hero and use the best spell
function CH_Cast takes unit h, integer hi, integer sl returns nothing
    local group g = CreateGroup()
    local unit u
    local unit near = null
    local unit nearH = null
    local unit ally = null
    local player pl = GetOwningPlayer(h)
    local real hx = GetUnitX(h)
    local real hy = GetUnitY(h)
    local real nd = 1000000.0
    local real hd = 1000000.0
    local real al = 1.0
    local real d
    local real hp = GetWidgetLife(h) / GetUnitState(h, UNIT_STATE_MAX_LIFE)
    local integer a
    local integer k
    local integer id
    local integer kind
    local real rng
    local real gap
    local unit tg
    local boolean ok
    if not CM_Free(h) then
        call DestroyGroup(g)
        set g = null
        return
    endif
    call GroupEnumUnitsInRange(g, hx, hy, 900.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitHidden(u) then
            set d = CM_Dist(hx, hy, GetUnitX(u), GetUnitY(u))
            if IsUnitEnemy(u, pl) and GetOwningPlayer(u) != Player(PLAYER_NEUTRAL_PASSIVE) then
                if d < nd then
                    set nd = d
                    set near = u
                endif
                if IsUnitType(u, UNIT_TYPE_HERO) and d < hd then
                    set hd = d
                    set nearH = u
                endif
            elseif IsUnitAlly(u, pl) and d <= 700.0 then
                if GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE) < al then
                    set al = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE)
                    set ally = u
                endif
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if near == null then
        set u = null
        return
    endif
    set a = 4
    loop
        exitwhen a < 0
        set k = hi * 5 + a
        set id = chAb[k]
        if id != 0 and GetUnitAbilityLevel(h, id) > 0 and chKind[k] > 0 then
            set kind = chKind[k]
            set rng = chRng[k]
            set gap = 1.0
            if kind >= 4 then
                set gap = 3.0
            endif
            if kind == 6 or kind == 7 then
                set gap = 20.0
            endif
            if cmT - chLast[sl * 5 + a] >= gap then
                set ok = false
                if kind == 1 then
                    if nd <= 450.0 then
                        set ok = IssueImmediateOrder(h, chOrd[k])
                    endif
                elseif kind == 2 then
                    set tg = near
                    if nearH != null and hd <= rng + 150.0 then
                        set tg = nearH
                    endif
                    if CM_Dist(hx, hy, GetUnitX(tg), GetUnitY(tg)) <= rng + 150.0 then
                        set ok = IssueTargetOrder(h, chOrd[k], tg)
                    endif
                elseif kind == 3 then
                    if nd <= rng + 100.0 then
                        set ok = IssuePointOrder(h, chOrd[k], GetUnitX(near), GetUnitY(near))
                    endif
                elseif kind == 4 then
                    if ally != null and al < 0.6 then
                        set ok = IssueTargetOrder(h, chOrd[k], ally)
                    endif
                elseif kind == 5 then
                    if hp < 0.45 and nd <= 700.0 then
                        set ok = IssueImmediateOrder(h, chOrd[k])
                    endif
                elseif kind == 6 then
                    if nd <= 800.0 then
                        set ok = IssueImmediateOrder(h, chOrd[k])
                    endif
                elseif kind == 7 then
                    if nd <= 800.0 then
                        set ok = IssueTargetOrder(h, chOrd[k], h)
                    endif
                endif
                if ok then
                    set chLast[sl * 5 + a] = cmT
                    set u = null
                    set tg = null
                    return
                endif
            endif
        endif
        set a = a - 1
    endloop
    set u = null
    set tg = null
endfunction

// how many legendary heroes does player p have (alive or waiting for revival)
function CH_Count takes integer p returns integer
    local integer n = 0
    if chU[p * 2] != null then
        set n = n + 1
    endif
    if chU[p * 2 + 1] != null then
        set n = n + 1
    endif
    return n
endfunction

// is this hero type already taken by somebody on the team
function CH_Taken takes integer t, integer id returns boolean
    local integer p = t * 6
    loop
        exitwhen p > t * 6 + 5
        if chU[p * 2] != null and GetUnitTypeId(chU[p * 2]) == id then
            return true
        endif
        if chU[p * 2 + 1] != null and GetUnitTypeId(chU[p * 2 + 1]) == id then
            return true
        endif
        set p = p + 1
    endloop
    return false
endfunction

//---------------------------------------------------------------------------
//  Hero limit, whatever the source (altar, Tavern, the three Halls, AI recruits):
//  town hall tier 1 = 1 hero, tier 2 = 2 heroes, tier 3 = 3 heroes. Dead heroes
//  waiting for revival count. A hero over the limit is removed and refunded.
//---------------------------------------------------------------------------
function HL_Allowed takes integer p returns integer
    local group gr = CreateGroup()
    local unit u
    local integer id
    local integer tier = 1
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if GetWidgetLife(u) > 0.405 then
            set id = GetUnitTypeId(u)
            if id == 'hcas' or id == 'ofrt' or id == 'unp2' or id == 'etoe' then
                set tier = 3
            elseif tier < 2 and (id == 'hkee' or id == 'ostr' or id == 'unp1' or id == 'etoa') then
                set tier = 2
            endif
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return tier
endfunction

function HL_Count takes integer p returns integer
    local group gr = CreateGroup()
    local unit u
    local integer n = 0
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitIllusion(u) and not IsUnitHidden(u) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return n
endfunction

function HL_CanAdd takes integer p returns boolean
    return HL_Count(p) < HL_Allowed(p)
endfunction

function HL_Check takes unit u returns nothing
    local integer p
    local integer allowed
    if u == null or not IsUnitType(u, UNIT_TYPE_HERO) or IsUnitIllusion(u) then
        return
    endif
    set p = GetPlayerId(GetOwningPlayer(u))
    if p >= 12 then
        return
    endif
    set allowed = HL_Allowed(p)
    if HL_Count(p) > allowed then
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) + 425)
        call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER) + 100)
        call MsgTo(Player(p), "|cffff4040Hero limit:|r your town hall tier allows |cffffcc00" + I2S(allowed) + "|r hero(es) (tier 1 = 1, tier 2 = 2, tier 3 = 3, dead heroes count). " + GetUnitName(u) + " was refunded (425 gold, 100 lumber).")
        call RemoveUnit(u)
    endif
endfunction

function HL_OnSell takes nothing returns nothing
    call HL_Check(GetSoldUnit())
endfunction

function HL_OnTrain takes nothing returns nothing
    call HL_Check(GetTrainedUnit())
endfunction

function HL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function HL_OnSell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_TRAIN_FINISH)
    call TriggerAddAction(t, function HL_OnTrain)
    set t = null
endfunction

//===========================================================================
//  Hero level 20 (lv_data.py raises the cap). From level 11 every level gives one ATTRIBUTE POINT: the hero gets a
//  hidden spell book (A4S0) with one button for its main attribute (A4S1 str / A4S2 agi / A4S3 int); each click
//  adds +2 to it for good. The button's level is the number of points left. Computer players spend theirs at once.
//  Alexstrasza earns soul points instead (her Soul Codex), so she is left out.
//  Hashtable: hero 0 = highest level already counted, 1 = points spent
//===========================================================================
function LV_Attr takes unit h returns integer
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        return 'A4S1'
    elseif pa == 3 then
        return 'A4S2'
    endif
    return 'A4S3'
endfunction

function LV_Spend takes unit h returns nothing
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    if pa == 1 then
        call SetHeroStr(h, GetHeroStr(h, false) + 2, true)
    elseif pa == 3 then
        call SetHeroAgi(h, GetHeroAgi(h, false) + 2, true)
    else
        call SetHeroInt(h, GetHeroInt(h, false) + 2, true)
    endif
endfunction

function LV_Refresh takes unit h returns nothing
    local integer key = GetHandleId(h)
    local integer pts = IMinBJ(GetHeroLevel(h), 20) - 10 - LoadInteger(LV_HT, key, 1)
    local integer ab = LV_Attr(h)
    if pts > 0 and GetPlayerController(GetOwningPlayer(h)) != MAP_CONTROL_USER then
        loop
            exitwhen pts <= 0
            call LV_Spend(h)
            set pts = pts - 1
        endloop
        call SaveInteger(LV_HT, key, 1, IMinBJ(GetHeroLevel(h), 20) - 10)
    endif
    if pts > 0 then
        if GetUnitAbilityLevel(h, 'A4S0') == 0 then
            call UnitAddAbility(h, 'A4S0')
            call UnitMakeAbilityPermanent(h, true, 'A4S0')
        endif
        if GetUnitAbilityLevel(h, ab) == 0 then
            call UnitAddAbility(h, ab)
            call UnitMakeAbilityPermanent(h, true, ab)
        endif
        if GetUnitAbilityLevel(h, ab) != pts then
            call SetUnitAbilityLevel(h, ab, pts)
        endif
    else
        call UnitRemoveAbility(h, ab)
        call UnitRemoveAbility(h, 'A4S0')
    endif
endfunction

function LV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer key = GetHandleId(h)
    local integer lv = GetHeroLevel(h)
    local integer done = LoadInteger(LV_HT, key, 0)
    local integer n
    if GetUnitTypeId(h) != 'H0AL' then
        if done < 10 then
            set done = 10
        endif
        if lv > done then
            // the engine's skill points of these levels are not needed: nothing is left to learn
            set n = IMinBJ(GetHeroSkillPoints(h), lv - done)
            if n > 0 then
                call UnitModifySkillPoints(h, -n)
            endif
            call SaveInteger(LV_HT, key, 0, lv)
        endif
        if lv > 10 then
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_OnSpell takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer a = GetSpellAbilityId()
    if a == 'A4S1' or a == 'A4S2' or a == 'A4S3' then
        if GetUnitAbilityLevel(h, a) > 0 then
            call LV_Spend(h)
            call SaveInteger(LV_HT, GetHandleId(h), 1, LoadInteger(LV_HT, GetHandleId(h), 1) + 1)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Levelup\\LevelupCaster.mdl", h, "origin"))
            call LV_Refresh(h)
        endif
    endif
    set h = null
endfunction

function LV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    set LV_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function LV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function LV_OnSpell)
    set t = null
endfunction

function CH_Hire takes integer p returns nothing
    local integer L = cmLvl[p]
    local integer want = 1
    local integer have = CH_Count(p)
    local integer i
    local integer tries = 0
    local integer id = 0
    local integer cost
    local real tmin
    local unit h
    if L >= 2 then
        set want = 2
    endif
    if have >= want or chN == 0 then
        return
    endif
    if not HL_CanAdd(p) then
        return
    endif
    if have == 0 then
        if L >= 2 then
            set tmin = 150.0
        else
            set tmin = 330.0
        endif
    else
        set tmin = 480.0
    endif
    if cmT < tmin or GetPlayerStructureCount(Player(p), true) == 0 then
        return
    endif
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP) - GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED) < 5 then
        return
    endif
    loop
        exitwhen tries > 12 or id != 0
        set i = GetRandomInt(0, chN - 1)
        if not CH_Taken(TeamOf(p), chHero[i]) then
            set id = chHero[i]
        endif
        set tries = tries + 1
    endloop
    if id == 0 then
        return
    endif
    set cost = 425
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < cost + 150 then
        return
    endif
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - cost)
    set h = CreateUnit(Player(p), id, spawnX[p], spawnY[p], 270.0)
    call CommandAI(Player(p), 7006, id)
    if id == 'H0MO' then
        set moNew = h
        call ExecuteFunc("MO_RegisterNew")
    elseif id == 'H0JX' then
        set jxNew = h
        call ExecuteFunc("JX_RegisterNew")
    endif
    if chU[p * 2] == null then
        set chU[p * 2] = h
        set chDeadT[p * 2] = 0.0
    else
        set chU[p * 2 + 1] = h
        set chDeadT[p * 2 + 1] = 0.0
    endif
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", spawnX[p], spawnY[p]))
    call Msg("|cffff8040[AI Commander]|r " + GetPlayerName(Player(p)) + " (" + CM_LevelName(L) + ") recruits |cffffcc00" + GetUnitName(h) + "|r.")
    set h = null
endfunction

// revival price of a legendary hero; the Immortal Knight pays half
function CH_ReviveCost takes unit h returns integer
    local integer c = 100 + 15 * GetHeroLevel(h)
    if GetUnitTypeId(h) == 'H0MO' then
        return c / 2
    endif
    return c
endfunction

// every 0.75 s: skills, spells, revival
function CH_Tick takes nothing returns nothing
    local integer p = 0
    local integer k
    local integer sl
    local integer hi
    local unit h
    if not cmOn then
        return
    endif
    loop
        exitwhen p > 11
        if cmLvl[p] >= 1 then
            set k = 0
            loop
                exitwhen k > 1
                set sl = p * 2 + k
                set h = chU[sl]
                if h != null then
                    set hi = CH_Idx(GetUnitTypeId(h))
                    if GetWidgetLife(h) > 0.405 then
                        set chDeadT[sl] = 0.0
                        if hi >= 0 then
                            call CH_Learn(h, hi)
                            call CH_Cast(h, hi, sl)
                        endif
                    else
                        // dead: wait, then revive at home for gold
                        if chDeadT[sl] == 0.0 then
                            set chDeadT[sl] = cmT
                        elseif cmT - chDeadT[sl] >= 30.0 + 5.0 * I2R(GetHeroLevel(h)) then
                            if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) >= CH_ReviveCost(h) and GetPlayerStructureCount(Player(p), true) > 0 then
                                if ReviveHero(h, spawnX[p], spawnY[p], true) then
                                    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - CH_ReviveCost(h))
                                    set chDeadT[sl] = 0.0
                                endif
                            endif
                        endif
                    endif
                endif
                set k = k + 1
            endloop
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

// recruit when the time and the gold are right
function CH_Hiring takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if cmLvl[p] >= 1 and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            call CH_Hire(p)
        endif
        set p = p + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  economy help: population beyond the melee AI's own limit, and idle gold turned into soldiers
//---------------------------------------------------------------------------
// what a finished building of this type can train, best first (0 = nothing)
function CM_Train takes integer bt, integer i returns integer
    if bt == 'hbar' then
        if i == 0 then
            return 'hkni'
        elseif i == 1 then
            return 'hrif'
        elseif i == 2 then
            return 'hfoo'
        endif
    elseif bt == 'harm' then
        if i == 0 then
            return 'hmtt'
        elseif i == 1 then
            return 'hmtm'
        endif
    elseif bt == 'hars' then
        if i == 0 then
            return 'hsor'
        elseif i == 1 then
            return 'hmpr'
        endif
    elseif bt == 'hgra' then
        if i == 0 then
            return 'hgry'
        endif
    elseif bt == 'obar' then
        if i == 0 then
            return 'ogru'
        elseif i == 1 then
            return 'ohun'
        endif
    elseif bt == 'obea' then
        if i == 0 then
            return 'okod'
        elseif i == 1 then
            return 'owyv'
        elseif i == 2 then
            return 'orai'
        endif
    elseif bt == 'osld' then
        if i == 0 then
            return 'odoc'
        elseif i == 1 then
            return 'oshm'
        endif
    elseif bt == 'otto' then
        if i == 0 then
            return 'otau'
        endif
    elseif bt == 'usep' then
        if i == 0 then
            return 'ugar'
        elseif i == 1 then
            return 'ucry'
        elseif i == 2 then
            return 'ugho'
        endif
    elseif bt == 'uslh' then
        if i == 0 then
            return 'uabo'
        elseif i == 1 then
            return 'umtw'
        endif
    elseif bt == 'utod' then
        if i == 0 then
            return 'unec'
        elseif i == 1 then
            return 'uban'
        endif
    elseif bt == 'ubon' then
        if i == 0 then
            return 'ufro'
        endif
    elseif bt == 'eaom' then
        if i == 0 then
            return 'esen'
        elseif i == 1 then
            return 'earc'
        endif
    elseif bt == 'eaoe' then
        if i == 0 then
            return 'edry'
        elseif i == 1 then
            return 'edoc'
        endif
    elseif bt == 'eaow' then
        if i == 0 then
            return 'ehip'
        elseif i == 1 then
            return 'edot'
        endif
    elseif bt == 'edos' then
        if i == 0 then
            return 'echm'
        endif
    elseif bt == 'eden' then
        if i == 0 then
            return 'emtg'
        endif
    endif
    return 0
endfunction

function CM_Spend takes integer p returns nothing
    local group g = CreateGroup()
    local unit b
    local integer thr = 1600
    local integer i
    local integer id
    local integer n = 0
    local boolean done
    if cmLvl[p] >= 2 then
        set thr = 900
    endif
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) < thr then
        call DestroyGroup(g)
        set g = null
        return
    endif
    call GroupEnumUnitsOfPlayer(g, Player(p), null)
    loop
        set b = FirstOfGroup(g)
        exitwhen b == null
        call GroupRemoveUnit(g, b)
        if n < 8 and IsUnitType(b, UNIT_TYPE_STRUCTURE) and GetWidgetLife(b) > 0.405 and GetUnitCurrentOrder(b) == 0 then
            if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) >= thr - 300 and GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP) - GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED) >= 4 then
                set i = 0
                set done = false
                loop
                    exitwhen done or i > 2
                    set id = CM_Train(GetUnitTypeId(b), i)
                    if id != 0 then
                        if IssueImmediateOrderById(b, id) then
                            set done = true
                            set n = n + 1
                        endif
                    endif
                    set i = i + 1
                endloop
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set b = null
endfunction

// the melee AI stops building houses at 300 food; when it is supply-blocked there the cap is raised towards 500
function CM_Supply takes integer p returns nothing
    local integer cap = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP)
    local integer used = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer step = 10
    if cap < 280 or cap >= 500 or used < cap - 6 then
        set chBlk[p] = 0
        return
    endif
    if cmLvl[p] >= 2 then
        set step = 20
    else
        set chBlk[p] = chBlk[p] + 1
        if chBlk[p] < 2 then
            return
        endif
        set chBlk[p] = 0
    endif
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP, IMinBJ(500, cap + step))
endfunction

function CM_Economy takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        if cmLvl[p] >= 1 and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
        endif
        set p = p + 1
    endloop
endfunction

// the jobs run in their own threads (ExecuteFunc) so that a big late game never runs into the operation limit
//---------------------------------------------------------------------------
//  AW: team commander. The AIWar AI scripts (Scripts\*.ai inside the map) own every
//  unit of a computer player; this code never orders their units. It only decides
//  team plans and sends them to each AI through CommandAI:
//    7001 take control  7002 gather at (x,y)  7003 attack (x,y)  7004 retreat home
//    7005 free (creep on your own)  7006 legendary hero type  7007 fall back to (x,y)
//    7008 play alone (commander off)  7009 commander back on
//  Groups: the AIs of a team are split into up to 3 groups by where their bases are.
//  Group index g = team * 3 + k.  Group states: 0 idle/creeping, 1 gathering,
//  2 attacking, 3 retreating, 4 ready and holding, 5 helping an ally.
//---------------------------------------------------------------------------
function AW_Log takes string s returns nothing
    local integer i
    if awLogN < 150 then
        set i = awLogN
        set awLogN = awLogN + 1
    else
        set i = awLogHead
        set awLogHead = ModuloInteger(awLogHead + 1, 150)
    endif
    set awLog[i] = I2S(R2I(cmT)) + "s " + s
endfunction

function AW_Flush takes nothing returns nothing
    local integer i = 0
    call PreloadGenClear()
    call PreloadGenStart()
    loop
        exitwhen i >= awLogN
        call Preload(awLog[ModuloInteger(awLogHead + i, 150)])
        set i = i + 1
    endloop
    call PreloadGenEnd("CustomMapData\\awlog.txt")
endfunction

function AW_Pack takes real x, real y returns integer
    local integer xi = R2I((x + 32768.0) / 8.0)
    local integer yi = R2I((y + 32768.0) / 8.0)
    return xi * 8192 + yi
endfunction

function AW_Send takes integer p, integer c, integer d returns nothing
    if awSentC[p] == c and awSentD[p] == d and cmT - awSentT[p] < 8.0 then
        return
    endif
    set awSentC[p] = c
    set awSentD[p] = d
    set awSentT[p] = cmT
    call CommandAI(Player(p), c, d)
endfunction

// a unit the commander may re-order (not casting, building, picking up items, ...)
function AW_UnitFree takes unit u returns boolean
    local integer o = GetUnitCurrentOrder(u)
    return o == 0 or o == cmoAtk or o == cmoMove or o == cmoSmart or o == cmoStop or o == cmoHold
endfunction

// Fighting phase: the commander moves the AI armies itself, unit by unit (the engine's
// attack captain could not be trusted to get them there). mode 2 = attack-move to (x, y),
// 3 = move home, 4 = move to (x, y). forceAll = new destination, re-order everyone free;
// otherwise only idle units (fresh reinforcements, units done fighting) are sent.
function AW_OrderGroup takes integer g, integer mode, real x, real y, boolean forceAll returns nothing
    local group gr = CreateGroup()
    local unit u
    local integer p = 0
    local real dx
    local real dy
    loop
        exitwhen p > 11
        if awGrp[p] == g and IsAIPlayer(p) and awNoCreep[p] and not awSolo then
            set dx = x
            set dy = y
            if mode == 3 then
                set dx = spawnX[p]
                set dy = spawnY[p]
            endif
            call GroupEnumUnitsOfPlayer(gr, Player(p), null)
            loop
                set u = FirstOfGroup(gr)
                exitwhen u == null
                call GroupRemoveUnit(gr, u)
                if CM_IsCombat(u) then
                    call RemoveGuardPosition(u)
                    if CM_Dist(GetUnitX(u), GetUnitY(u), dx, dy) > 450.0 and ((forceAll and AW_UnitFree(u)) or GetUnitCurrentOrder(u) == 0) then
                        if mode == 2 then
                            call IssuePointOrder(u, "attack", dx, dy)
                        else
                            call IssuePointOrder(u, "move", dx, dy)
                        endif
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(gr)
    set gr = null
    set u = null
endfunction

function AW_GroupSend takes integer g, integer c, real x, real y returns nothing
    local integer p = 0
    local integer d = AW_Pack(x, y)
    local integer mode = 0
    local boolean forceAll
    loop
        exitwhen p > 11
        if awGrp[p] == g and IsAIPlayer(p) then
            call AW_Send(p, c, d)
        endif
        set p = p + 1
    endloop
    if c == 7002 or c == 7003 then
        set mode = 2
    elseif c == 7004 then
        set mode = 3
    elseif c == 7007 then
        set mode = 4
    endif
    set forceAll = c != awGCmd[g] or RAbsBJ(x - awGCmdX[g]) > 1.0 or RAbsBJ(y - awGCmdY[g]) > 1.0
    set awGCmd[g] = c
    set awGCmdX[g] = x
    set awGCmdY[g] = y
    if mode > 0 then
        call AW_OrderGroup(g, mode, x, y, forceAll)
    endif
endfunction

// every tick: send idle units (reinforcements) after their group
function AW_Refresh takes integer g returns nothing
    local integer c = awGCmd[g]
    if awGSt[g] == 0 then
        return
    endif
    if c == 7002 or c == 7003 then
        call AW_OrderGroup(g, 2, awGCmdX[g], awGCmdY[g], false)
    elseif c == 7004 then
        call AW_OrderGroup(g, 3, 0.0, 0.0, false)
    elseif c == 7007 then
        call AW_OrderGroup(g, 4, awGCmdX[g], awGCmdY[g], false)
    endif
endfunction

function AW_StateName takes integer s returns string
    if s == 1 then
        return "gather"
    elseif s == 2 then
        return "attack"
    elseif s == 3 then
        return "retreat"
    elseif s == 4 then
        return "hold"
    elseif s == 5 then
        return "help"
    endif
    return "idle"
endfunction

// food (or hero value) a group must have before it is sent out
function AW_Launch takes integer g returns real
    local real per = 34.0
    if awGLvl[g] >= 2 then
        set per = 24.0
    elseif awGLvl[g] == 1 then
        set per = 28.0
    endif
    return per * I2R(awGN[g])
endfunction

function AW_MinTime takes integer L returns real
    if L >= 2 then
        return 220.0
    elseif L == 1 then
        return 380.0
    endif
    return 600.0
endfunction

function AW_Cooldown takes integer L returns real
    if L >= 2 then
        return 35.0
    elseif L == 1 then
        return 60.0
    endif
    return 90.0
endfunction

// power, weighted centre and power near the group's reference point (rally or target)
function AW_Measure takes integer g returns nothing
    local group gr = CreateGroup()
    local unit u
    local integer p = 0
    local real pow = 0.0
    local real sx = 0.0
    local real sy = 0.0
    local real near = 0.0
    local real w
    loop
        exitwhen p > 11
        if awGrp[p] == g and IsAIPlayer(p) then
            call GroupEnumUnitsOfPlayer(gr, Player(p), null)
            loop
                set u = FirstOfGroup(gr)
                exitwhen u == null
                call GroupRemoveUnit(gr, u)
                if CM_IsCombat(u) then
                    set w = CM_Pow(u)
                    set pow = pow + w
                    set sx = sx + GetUnitX(u) * w
                    set sy = sy + GetUnitY(u) * w
                    if CM_Dist(GetUnitX(u), GetUnitY(u), awGRX[g], awGRY[g]) < 1600.0 then
                        set near = near + w
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    set awGPow[g] = pow
    if pow > 0.0 then
        set awGCX[g] = sx / pow
        set awGCY[g] = sy / pow
    endif
    set awGNear[g] = near
    call DestroyGroup(gr)
    set gr = null
    set u = null
endfunction

// number of enemy structures of team t within r of a point
function AW_EnemyStructs takes integer t, real x, real y, real r returns integer
    local group gr = CreateGroup()
    local unit u
    local integer p
    local integer n = 0
    call GroupEnumUnitsInRange(gr, x, y, r, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            set n = n + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return n
endfunction

// next building of the same base: the nearest enemy structure within r of (x, y)
function AW_NearestStruct takes integer t, integer g, real x, real y, real r returns boolean
    local group gr = CreateGroup()
    local unit u
    local integer p
    local real bd = r
    local real d
    local boolean found = false
    call GroupEnumUnitsInRange(gr, x, y, r, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 then
            set d = CM_Dist(GetUnitX(u), GetUnitY(u), x, y)
            if d <= bd then
                set bd = d
                set awGTX[g] = GetUnitX(u)
                set awGTY[g] = GetUnitY(u)
                set found = true
            endif
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    return found
endfunction

// every 10 s (own thread): remember all town halls, so choosing a target stays cheap
function AW_Scan takes nothing returns nothing
    local group gr = CreateGroup()
    local unit u
    set awHallN = 0
    call GroupEnumUnitsInRect(gr, bj_mapInitialPlayableArea, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if awHallN < 200 and IsUnitType(u, UNIT_TYPE_TOWNHALL) and GetPlayerId(GetOwningPlayer(u)) < 12 and GetWidgetLife(u) > 0.405 then
            set awHall[awHallN] = u
            set awHallN = awHallN + 1
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
endfunction

// choose an enemy town hall for group g, scored by distance and defenders.
// Targets within avoidR of (ax, ay) are skipped. Returns false when nothing is left.
function AW_PickTarget takes integer t, integer g, real ax, real ay, real avoidR returns boolean
    local group gr
    local unit u
    local integer p
    local integer i = 0
    local real best = 1000000000.0
    local real bestAny = 1000000000.0
    local real s
    local real d
    local real tx = 0.0
    local real ty = 0.0
    local boolean found = false
    loop
        exitwhen i >= awHallN
        set u = awHall[i]
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and GetWidgetLife(u) > 0.405 and CM_Dist(GetUnitX(u), GetUnitY(u), ax, ay) >= avoidR then
            set s = CM_Dist(GetUnitX(u), GetUnitY(u), awGCX[g], awGCY[g]) + CM_DefW(awGLvl[g]) * CM_EnemyPow(t, GetUnitX(u), GetUnitY(u), 1500.0)
            if s < best then
                set best = s
                set tx = GetUnitX(u)
                set ty = GetUnitY(u)
                set found = true
            endif
        endif
        set i = i + 1
    endloop
    if not found then
        // no town hall left: any building
        set gr = CreateGroup()
        call GroupEnumUnitsInRect(gr, bj_mapInitialPlayableArea, null)
        loop
            set u = FirstOfGroup(gr)
            exitwhen u == null
            call GroupRemoveUnit(gr, u)
            set p = GetPlayerId(GetOwningPlayer(u))
            if p < 12 and TeamOf(p) != t and IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and CM_Dist(GetUnitX(u), GetUnitY(u), ax, ay) >= avoidR then
                set d = CM_Dist(GetUnitX(u), GetUnitY(u), awGCX[g], awGCY[g])
                if d < bestAny then
                    set bestAny = d
                    set tx = GetUnitX(u)
                    set ty = GetUnitY(u)
                    set found = true
                endif
            endif
        endloop
        call DestroyGroup(gr)
        set gr = null
    endif
    set u = null
    if found then
        set awGTX[g] = tx
        set awGTY[g] = ty
    endif
    return found
endfunction

// rally point: 2300 short of the target, on the side the group comes from
// nearest walkable spot around (x, y) (IsTerrainPathable is true when NOT walkable)
function AW_Walkable takes real x, real y returns boolean
    return not IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY)
endfunction

function AW_FixPoint takes integer g returns nothing
    local real r = 150.0
    local real a
    local integer k
    if AW_Walkable(awGRX[g], awGRY[g]) then
        return
    endif
    loop
        exitwhen r > 1500.0
        set k = 0
        loop
            exitwhen k >= 12
            set a = I2R(k) * 0.5236
            if AW_Walkable(awGRX[g] + r * Cos(a), awGRY[g] + r * Sin(a)) then
                set awGRX[g] = awGRX[g] + r * Cos(a)
                set awGRY[g] = awGRY[g] + r * Sin(a)
                return
            endif
            set k = k + 1
        endloop
        set r = r + 150.0
    endloop
endfunction

// rally point: 2300 short of the target, on the side the group comes from, on walkable ground
// (a captain that cannot path to its point turns round and walks home)
function AW_SetRally takes integer g returns nothing
    local real dx = awGCX[g] - awGTX[g]
    local real dy = awGCY[g] - awGTY[g]
    local real d = SquareRoot(dx * dx + dy * dy)
    if d < 2600.0 then
        set awGRX[g] = awGCX[g]
        set awGRY[g] = awGCY[g]
    else
        set awGRX[g] = awGTX[g] + dx / d * 2300.0
        set awGRY[g] = awGTY[g] + dy / d * 2300.0
    endif
    call AW_FixPoint(g)
endfunction

function AW_GoIdle takes integer g returns nothing
    set awGSt[g] = 0
    set awGRole[g] = 0
    set awGSince[g] = cmT
    call AW_GroupSend(g, 7005, 0.0, 0.0)
endfunction

function AW_Attack takes integer g returns nothing
    set awGSt[g] = 2
    set awGSince[g] = cmT
    set awGRX[g] = awGTX[g]
    set awGRY[g] = awGTY[g]
    call AW_GroupSend(g, 7003, awGTX[g], awGTY[g])
    call AW_Log("T" + I2S(g / 3) + ".g" + I2S(ModuloInteger(g, 3)) + " ATTACK pow" + I2S(R2I(awGPow[g])) + " tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ") role" + I2S(awGRole[g]))
endfunction

// pull back; an Insane group falls back onto another group of its team (bait)
function AW_Retreat takes integer g, string why returns nothing
    local integer t = g / 3
    local integer k = 0
    local integer o
    local integer best = -1
    local real bd = 7000.0
    local real d
    if awGLvl[g] >= 2 then
        loop
            exitwhen k > 2
            set o = t * 3 + k
            if o != g and awGN[o] > 0 and awGPow[o] >= 10.0 and (awGSt[o] == 1 or awGSt[o] == 2 or awGSt[o] == 4) then
                set d = CM_Dist(awGCX[g], awGCY[g], awGCX[o], awGCY[o])
                if d < bd then
                    set bd = d
                    set best = o
                endif
            endif
            set k = k + 1
        endloop
    endif
    set awGSt[g] = 3
    set awGSince[g] = cmT
    set awRetreats = awRetreats + 1
    if best >= 0 then
        call AW_GroupSend(g, 7007, awGCX[best], awGCY[best])
        call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " RETREAT-TO-ALLY g" + I2S(ModuloInteger(best, 3)) + " " + why)
    else
        call AW_GroupSend(g, 7004, 0.0, 0.0)
        call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " RETREAT-HOME " + why)
    endif
endfunction

// a base of the team (AI or human) under attack: the nearest idle group helps
function AW_EnemyUnitNear takes integer t, real x, real y, real r returns unit
    local group gr = CreateGroup()
    local unit u
    local unit found = null
    local integer p
    call GroupEnumUnitsInRange(gr, x, y, r, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null or found != null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and CM_IsCombat(u) then
            set found = u
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    set u = null
    return found
endfunction

function AW_Defend takes integer t returns nothing
    local unit v
    local integer q = t * 6
    local integer k
    local integer g
    local integer best
    local real bd
    local real d
    local real e
    local real range
    loop
        exitwhen q > t * 6 + 5
        if GetPlayerSlotState(Player(q)) == PLAYER_SLOT_STATE_PLAYING and GetPlayerStructureCount(Player(q), true) > 0 then
            set e = CM_EnemyPow(t, spawnX[q], spawnY[q], 1300.0)
            if e >= 8.0 then
                set best = -1
                set bd = 1000000.0
                set k = 0
                loop
                    exitwhen k > 2
                    set g = t * 3 + k
                    if awGN[g] > 0 and (awGSt[g] == 0 or awGSt[g] == 1 or awGSt[g] == 4 or (awGSt[g] == 2 and awGNear[g] < awGPow[g] * 0.2)) and awGPow[g] >= e * 0.6 then
                        set range = 4000.0
                        if awGLvl[g] >= 2 then
                            set range = 11000.0
                        elseif awGLvl[g] == 1 then
                            set range = 7000.0
                        endif
                        set d = CM_Dist(awGCX[g], awGCY[g], spawnX[q], spawnY[q])
                        if d < range and d < bd then
                            set bd = d
                            set best = g
                        endif
                    endif
                    set k = k + 1
                endloop
                if best >= 0 then
                    set awGSt[best] = 5
                    set awGSince[best] = cmT
                    set awGTX[best] = spawnX[q]
                    set awGTY[best] = spawnY[q]
                    set awGRX[best] = spawnX[q]
                    set awGRY[best] = spawnY[q]
                    set awHelps = awHelps + 1
                    set v = AW_EnemyUnitNear(t, spawnX[q], spawnY[q], 1300.0)
                    if v != null then
                        set awGTX[best] = GetUnitX(v)
                        set awGTY[best] = GetUnitY(v)
                    endif
                    call AW_GroupSend(best, 7003, awGTX[best], awGTY[best])
                    call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(best, 3)) + " HELP P" + I2S(q) + " enemy" + I2S(R2I(e)))
                endif
            endif
        endif
        set q = q + 1
    endloop
endfunction

// start a wave: same target for everybody (Normal), feint or two prongs (Insane), each on its own (Easy)
function AW_PlanWave takes integer t returns nothing
    local integer L = cmTLvl[t]
    local integer k = 0
    local integer g
    local integer strong = -1
    local integer weak = -1
    local integer n = 0
    local boolean feint = false
    local boolean split = false
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGSt[g] == 0 and awGPow[g] >= 6.0 then
            set n = n + 1
            if strong < 0 or awGPow[g] > awGPow[strong] then
                set strong = g
            endif
            if weak < 0 or awGPow[g] < awGPow[weak] then
                set weak = g
            endif
        endif
        set k = k + 1
    endloop
    if strong < 0 then
        return
    endif
    if not AW_PickTarget(t, strong, 0.0, 0.0, -1.0) then
        return
    endif
    if L >= 2 and n >= 2 then
        if GetRandomInt(1, 100) <= 55 then
            set feint = true
        else
            set split = true
        endif
    endif
    set k = 0
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGSt[g] == 0 and awGPow[g] >= 6.0 then
            set awGRole[g] = 0
            if g != strong then
                if feint and g == weak then
                    // the decoy hits a different base, far from the real target
                    if not AW_PickTarget(t, g, awGTX[strong], awGTY[strong], 4000.0) then
                        set awGTX[g] = awGTX[strong]
                        set awGTY[g] = awGTY[strong]
                    else
                        set awGRole[g] = 1
                    endif
                elseif split then
                    if not AW_PickTarget(t, g, awGTX[strong], awGTY[strong], 3500.0) then
                        set awGTX[g] = awGTX[strong]
                        set awGTY[g] = awGTY[strong]
                    endif
                elseif L == 0 then
                    if not AW_PickTarget(t, g, 0.0, 0.0, -1.0) then
                        set awGTX[g] = awGTX[strong]
                        set awGTY[g] = awGTY[strong]
                    endif
                else
                    set awGTX[g] = awGTX[strong]
                    set awGTY[g] = awGTY[strong]
                endif
            endif
            call AW_SetRally(g)
            set awGSince[g] = cmT
            if L == 0 then
                call AW_Attack(g)
            else
                set awGSt[g] = 1
                call AW_GroupSend(g, 7002, awGRX[g], awGRY[g])
                call AW_Log("T" + I2S(t) + ".g" + I2S(k) + " GATHER pow" + I2S(R2I(awGPow[g])) + " rally(" + I2S(R2I(awGRX[g])) + "," + I2S(R2I(awGRY[g])) + ") tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ") role" + I2S(awGRole[g]))
            endif
        endif
        set k = k + 1
    endloop
    if feint then
        set awFeints = awFeints + 1
    endif
    set awWave[t] = 1
    set awWaveT[t] = cmT
    set awWaves = awWaves + 1
endfunction

function AW_Step takes integer g returns nothing
    local integer t = g / 3
    local integer L = awGLvl[g]
    local integer st = awGSt[g]
    local integer k
    local integer o
    local boolean gathering = false
    local boolean decoyBusy = false
    local boolean decoyEngaged = false
    local real ratio
    local real e
    if st == 1 then
        // gathering: go once most of the army is at the rally point
        if awGNear[g] >= awGPow[g] * 0.6 or cmT - awGSince[g] >= 60.0 - 7.5 * I2R(L) then
            if awGRole[g] == 1 then
                set awFeintPow[t] = CM_EnemyPow(t, awGTX[g], awGTY[g], 1800.0)
                call AW_Attack(g)
            else
                set awGSt[g] = 4
                set awGSince[g] = cmT
            endif
        endif
    elseif st == 4 then
        // holding: wait for the other groups of the wave, and for the decoy to draw defenders
        set k = 0
        loop
            exitwhen k > 2
            set o = t * 3 + k
            if o != g and awGN[o] > 0 then
                if awGSt[o] == 1 and awGRole[o] == 0 then
                    set gathering = true
                endif
                if awGRole[o] == 1 and (awGSt[o] == 1 or awGSt[o] == 2) then
                    set decoyBusy = true
                    if awGSt[o] == 2 and (cmT - awGSince[o] >= 14.0 or CM_EnemyPow(t, awGTX[o], awGTY[o], 1800.0) >= awFeintPow[t] + 8.0) then
                        set decoyEngaged = true
                    endif
                endif
            endif
            set k = k + 1
        endloop
        if decoyBusy then
            if decoyEngaged or cmT - awGSince[g] >= 40.0 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " MAIN-STRIKE after decoy")
                call AW_Attack(g)
            endif
        elseif not gathering or cmT - awGSince[g] >= 25.0 then
            call AW_Attack(g)
        endif
    elseif st == 2 then
        set e = CM_EnemyPow(t, awGTX[g], awGTY[g], 1600.0)
        set ratio = 0.0
        if L >= 2 then
            set ratio = 0.5
        elseif L == 1 then
            set ratio = 0.4
        endif
        if awGPow[g] < 4.0 then
            call AW_GoIdle(g)
            call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " WIPED")
        elseif cmT - awGSince[g] >= 150.0 and awGNear[g] < awGPow[g] * 0.15 then
            // 2.5 minutes on the same target and still nobody there: give it up
            call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " STUCK, never reached tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ") pow" + I2S(R2I(awGPow[g])))
            call AW_GoIdle(g)
        elseif awGRole[g] == 2 then
            // vault raid: done when the guardians are dead (the key pick-up is handled by Vault_Tick)
            if vaultAlive[awGVault[g]] <= 0 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " VAULT CLEARED v" + I2S(awGVault[g]))
                set awGSt[g] = 3
                set awGSince[g] = cmT - 8.0
            elseif awGPow[g] < awGStartPow[g] * 0.45 then
                call AW_Retreat(g, "vault too strong")
            elseif cmT - awGSince[g] >= 180.0 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " VAULT GIVE UP after 3 min")
                call AW_GoIdle(g)
            else
                call AW_GroupSend(g, 7003, awGTX[g], awGTY[g])
            endif
        elseif ratio > 0.0 and awGNear[g] >= 6.0 and awGNear[g] < ratio * e then
            call AW_Retreat(g, "near" + I2S(R2I(awGNear[g])) + " enemy" + I2S(R2I(e)))
        elseif awGRole[g] == 1 and cmT - awGSince[g] >= 30.0 then
            // the decoy has done its job: run, preferably into an ally
            call AW_Retreat(g, "decoy done")
        elseif AW_EnemyStructs(t, awGTX[g], awGTY[g], 700.0) == 0 then
            // target gone: next building of the same base, then the next base
            if awGPow[g] < AW_Launch(g) * 0.4 then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " DONE, too weak to go on")
                call AW_Retreat(g, "weak")
            elseif AW_NearestStruct(t, g, awGTX[g], awGTY[g], 2200.0) then
                call AW_Attack(g)
            elseif AW_PickTarget(t, g, 0.0, 0.0, -1.0) then
                call AW_Log("T" + I2S(t) + ".g" + I2S(ModuloInteger(g, 3)) + " NEXT BASE")
                call AW_Attack(g)
            else
                call AW_GoIdle(g)
            endif
        else
            // keep the order fresh (reinforcements, re-pathing)
            call AW_GroupSend(g, 7003, awGTX[g], awGTY[g])
        endif
    elseif st == 3 then
        if cmT - awGSince[g] >= 20.0 then
            call AW_GoIdle(g)
        endif
    elseif st == 5 then
        if cmT - awGSince[g] >= 25.0 or CM_EnemyPow(t, awGTX[g], awGTY[g], 1500.0) < 4.0 then
            call AW_GoIdle(g)
        endif
    endif
endfunction

// the strongest group of its team (it goes after the opponents, not the vaults)
function AW_IsStrongest takes integer g returns boolean
    local integer t = g / 3
    local integer k = 0
    loop
        exitwhen k > 2
        if t * 3 + k != g and awGN[t * 3 + k] > 0 and awGPow[t * 3 + k] > awGPow[g] then
            return false
        endif
        set k = k + 1
    endloop
    return true
endfunction

// a strong idle group of a Normal/Insane team raids a closed vault (guardians still alive)
function AW_TryVault takes integer t returns nothing
    local integer k = 0
    local integer g
    local integer v
    local integer bv
    local real need
    local real bd
    local real d
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGRole[g] == 2 and (awGSt[g] == 2 or awGSt[g] == 3) then
            return
        endif
        set k = k + 1
    endloop
    set k = 0
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 and awGLvl[g] >= 1 and awGSt[g] == 0 and not AW_IsStrongest(g) then
            if awGLvl[g] >= 2 then
                set need = 100.0
            else
                set need = 140.0
            endif
            if awGPow[g] >= need and cmT >= 1020.0 - 300.0 * I2R(awGLvl[g]) then
                set bv = -1
                set bd = 1000000000.0
                set v = 0
                loop
                    exitwhen v >= vaultCount
                    if vaultAlive[v] > 0 then
                        set d = CM_Dist(awGCX[g], awGCY[g], vaultX[v], vaultY[v])
                        if d < bd then
                            set bd = d
                            set bv = v
                        endif
                    endif
                    set v = v + 1
                endloop
                if bv >= 0 then
                    set awGVault[g] = bv
                    set awGRole[g] = 2
                    set awGTX[g] = vaultX[bv]
                    set awGTY[g] = vaultY[bv]
                    set awGStartPow[g] = awGPow[g]
                    set awVaultRaids = awVaultRaids + 1
                    call AW_Attack(g)
                    call AW_Log("T" + I2S(t) + ".g" + I2S(k) + " VAULT RAID v" + I2S(bv) + " pow" + I2S(R2I(awGPow[g])))
                    return
                endif
            endif
        endif
        set k = k + 1
    endloop
endfunction

function AW_Team takes integer t returns nothing
    local integer k = 0
    local integer g
    local integer L = cmTLvl[t]
    local integer busy = 0
    local real pow = 0.0
    local real need = 0.0
    if L < 0 then
        return
    endif
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 then
            if awGSt[g] == 2 or awGSt[g] == 5 then
                set awGRX[g] = awGTX[g]
                set awGRY[g] = awGTY[g]
            endif
            call AW_Measure(g)
        endif
        set k = k + 1
    endloop
    call AW_Defend(t)
    set k = 0
    loop
        exitwhen k > 2
        set g = t * 3 + k
        if awGN[g] > 0 then
            call AW_Step(g)
            call AW_Refresh(g)
            if awGSt[g] == 1 or awGSt[g] == 2 or awGSt[g] == 4 then
                set busy = busy + 1
            endif
            if awGSt[g] == 0 then
                set pow = pow + awGPow[g]
                set need = need + AW_Launch(g)
            endif
        endif
        set k = k + 1
    endloop
    if awWave[t] == 0 and L >= 1 then
        call AW_TryVault(t)
    endif
    if awWave[t] == 1 and busy == 0 then
        set awWave[t] = 0
        set awCool[t] = cmT + AW_Cooldown(L)
        call AW_Log("T" + I2S(t) + " wave over")
    endif
    if awWave[t] == 0 and cmT >= AW_MinTime(L) and cmT >= awCool[t] and need > 0.0 then
        call AW_PlanWave(t)
    endif
endfunction

function AW_Team0 takes nothing returns nothing
    call AW_Team(0)
endfunction

function AW_Team1 takes nothing returns nothing
    call AW_Team(1)
endfunction

//---------------------------------------------------------------------------
//  shopping: computer heroes cannot walk to a shop and click, so a hero that is
//  at home (Insane: anywhere out of combat) buys from the map's own item lists:
//  marketplace items, and River Armory legendaries later in the game.
//  The list (id, gold, lumber) is generated from war3map.w3t by patch_map.py.
//---------------------------------------------------------------------------
function AW_AddItem takes integer id, integer gold, integer lum returns nothing
    set awItem[awItemN] = id
    set awItemGold[awItemN] = gold
    set awItemLum[awItemN] = lum
    set awItemN = awItemN + 1
endfunction

function AW_ItemInit takes nothing returns nothing
    call AW_AddItem('I000', 1400, 0)
    call AW_AddItem('I001', 1500, 0)
    call AW_AddItem('I002', 1300, 0)
    call AW_AddItem('I003', 1100, 0)
    call AW_AddItem('I004', 2000, 0)
    call AW_AddItem('I005', 1600, 0)
    call AW_AddItem('I006', 2000, 0)
    call AW_AddItem('I007', 1800, 0)
    call AW_AddItem('I008', 1500, 0)
    call AW_AddItem('I009', 1500, 0)
    call AW_AddItem('I00A', 1500, 0)
    call AW_AddItem('I00B', 1300, 0)
    call AW_AddItem('I024', 600, 0)
    call AW_AddItem('I026', 700, 0)
    call AW_AddItem('I031', 900, 0)
    call AW_AddItem('I03B', 450, 0)
    call AW_AddItem('I03F', 600, 0)
    call AW_AddItem('I124', 450, 0)
    call AW_AddItem('I140', 800, 0)
    call AW_AddItem('I029', 500, 0)
    call AW_AddItem('I02E', 600, 0)
    call AW_AddItem('I03E', 550, 0)
    call AW_AddItem('I102', 700, 0)
    call AW_AddItem('I112', 950, 0)
    call AW_AddItem('I137', 350, 0)
    call AW_AddItem('I018', 650, 0)
    call AW_AddItem('I01C', 800, 0)
    call AW_AddItem('I033', 1000, 0)
    call AW_AddItem('I101', 850, 0)
    call AW_AddItem('I108', 1100, 0)
    call AW_AddItem('I111', 650, 0)
    call AW_AddItem('I149', 800, 0)
    call AW_AddItem('I027', 400, 0)
    call AW_AddItem('I036', 600, 0)
    call AW_AddItem('I037', 450, 0)
    call AW_AddItem('I103', 750, 0)
    call AW_AddItem('I109', 650, 0)
    call AW_AddItem('I110', 500, 0)
    call AW_AddItem('I123', 600, 0)
    call AW_AddItem('I127', 300, 0)
    call AW_AddItem('I134', 700, 0)
    call AW_AddItem('I019', 650, 0)
    call AW_AddItem('I01E', 900, 0)
    call AW_AddItem('I028', 450, 0)
    call AW_AddItem('I02C', 700, 0)
    call AW_AddItem('I02F', 800, 0)
    call AW_AddItem('I105', 650, 0)
    call AW_AddItem('I125', 800, 0)
    call AW_AddItem('I128', 1000, 0)
    call AW_AddItem('I138', 300, 0)
    call AW_AddItem('I016', 450, 0)
    call AW_AddItem('I01B', 750, 0)
    call AW_AddItem('I01D', 850, 0)
    call AW_AddItem('I01F', 1000, 0)
    call AW_AddItem('I022', 650, 0)
    call AW_AddItem('I040', 700, 0)
    call AW_AddItem('I041', 450, 0)
    call AW_AddItem('I131', 450, 0)
    call AW_AddItem('I148', 900, 0)
    call AW_AddItem('I014', 380, 0)
    call AW_AddItem('I01A', 650, 0)
    call AW_AddItem('I025', 650, 0)
    call AW_AddItem('I02A', 550, 0)
    call AW_AddItem('I034', 650, 0)
    call AW_AddItem('I113', 1200, 0)
    call AW_AddItem('I116', 500, 0)
    call AW_AddItem('I013', 300, 0)
    call AW_AddItem('I02B', 550, 0)
    call AW_AddItem('I030', 450, 0)
    call AW_AddItem('I035', 700, 0)
    call AW_AddItem('I03C', 650, 0)
    call AW_AddItem('I100', 450, 0)
    call AW_AddItem('I139', 400, 0)
    call AW_AddItem('I141', 600, 0)
    call AW_AddItem('I020', 500, 0)
    call AW_AddItem('I021', 600, 0)
    call AW_AddItem('I023', 600, 0)
    call AW_AddItem('I104', 600, 0)
    call AW_AddItem('I106', 900, 0)
    call AW_AddItem('I114', 300, 0)
    call AW_AddItem('I126', 900, 0)
    call AW_AddItem('I132', 800, 0)
    call AW_AddItem('I015', 400, 0)
    call AW_AddItem('I017', 420, 0)
    call AW_AddItem('I02D', 750, 0)
    call AW_AddItem('I039', 700, 0)
    call AW_AddItem('I129', 1200, 0)
    set awLegendN = 12
endfunction

function AW_HeroHas takes unit h, integer id returns boolean
    local integer s = 0
    loop
        exitwhen s > 5
        if GetItemTypeId(UnitItemInSlot(h, s)) == id then
            return true
        endif
        set s = s + 1
    endloop
    return false
endfunction

function AW_FreeSlot takes unit h returns boolean
    local integer s = 0
    local integer n = UnitInventorySize(h)
    loop
        exitwhen s >= n
        if UnitItemInSlot(h, s) == null then
            return true
        endif
        set s = s + 1
    endloop
    return false
endfunction

function AW_BuyFor takes integer p, unit h returns boolean
    local integer L = cmLvl[p]
    local integer reserve = 1400
    local integer gold = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
    local integer lum = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)
    local integer tries = 0
    local integer i
    local integer pick = -1
    local real cool = 120.0
    if L >= 2 then
        set reserve = 600
        set cool = 45.0
    elseif L == 1 then
        set reserve = 900
        set cool = 75.0
    endif
    // the army and the economy come first: no shopping while supply-blocked, and not too often
    if cmT < awBuyT[p] + cool then
        return false
    endif
    if GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED) >= GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP) - 2 then
        return false
    endif
    loop
        exitwhen tries >= 14
        set i = GetRandomInt(0, awItemN - 1)
        if i >= awLegendN or (L >= 1 and cmT >= 600.0) then
            if gold - awItemGold[i] >= reserve and lum >= awItemLum[i] and not AW_HeroHas(h, awItem[i]) then
                if pick < 0 then
                    set pick = i
                elseif L >= 2 and awItemGold[i] > awItemGold[pick] then
                    set pick = i
                elseif L == 0 and awItemGold[i] < awItemGold[pick] then
                    set pick = i
                endif
            endif
        endif
        set tries = tries + 1
    endloop
    if pick < 0 then
        return false
    endif
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, gold - awItemGold[pick])
    call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER, lum - awItemLum[pick])
    call UnitAddItemById(h, awItem[pick])
    set awBuyT[p] = cmT
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIem\\AIemTarget.mdl", h, "origin"))
    set awBuys = awBuys + 1
    call AW_Log("P" + I2S(p) + " BUY " + GetObjectName(awItem[pick]) + " for " + GetUnitName(h) + " (" + I2S(awItemGold[pick]) + "g)")
    return true
endfunction

function AW_Shop takes nothing returns nothing
    local group gr = CreateGroup()
    local unit u
    local integer p = 0
    local boolean done
    if cmT < 300.0 or awItemN == 0 then
        call DestroyGroup(gr)
        set gr = null
        return
    endif
    loop
        exitwhen p > 11
        if IsAIPlayer(p) then
            set done = false
            call GroupEnumUnitsOfPlayer(gr, Player(p), null)
            loop
                set u = FirstOfGroup(gr)
                exitwhen u == null
                call GroupRemoveUnit(gr, u)
                if not done and IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) and AW_FreeSlot(u) then
                    if CM_Dist(GetUnitX(u), GetUnitY(u), spawnX[p], spawnY[p]) < 2500.0 or (cmLvl[p] >= 2 and CM_EnemyPow(TeamOf(p), GetUnitX(u), GetUnitY(u), 1000.0) < 1.0) then
                        set done = AW_BuyFor(p, u)
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(gr)
    set gr = null
endfunction

//---------------------------------------------------------------------------
//  micro: focus fire. Inside a fight, every AI unit near a "battle centre" is told to
//  attack the same victim: an enemy hero that is low on life first, otherwise the enemy
//  unit closest to dying. Ranged units always switch; melee units only if the victim is
//  next to them (no chasing). Only "attack unit" orders, never movement, and never on a
//  unit that is casting or fleeing, so the captain keeps moving the army.
//  Normal every 2 s, Insane every second, Easy none. "-cmd micro" switches it on/off.
//---------------------------------------------------------------------------
function AW_MicroVictim takes integer t, real x, real y returns unit
    local group gr = CreateGroup()
    local unit u
    local unit best = null
    local integer p
    local real s
    local real bs = 1000000.0
    call GroupEnumUnitsInRange(gr, x, y, 850.0, null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        set p = GetPlayerId(GetOwningPlayer(u))
        if p < 12 and TeamOf(p) != t and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitHidden(u) and GetUnitAbilityLevel(u, 'Avul') == 0 and GetUnitAbilityLevel(u, 'Aloc') == 0 and not IsUnitType(u, UNIT_TYPE_ETHEREAL) then
            if IsUnitType(u, UNIT_TYPE_HERO) then
                // a hero under 60% life is the best possible victim
                set s = GetWidgetLife(u) / GetUnitState(u, UNIT_STATE_MAX_LIFE) * 1000.0 - 400.0
            else
                set s = GetWidgetLife(u)
            endif
            if s < bs then
                set bs = s
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(gr)
    set gr = null
    set u = null
    return best
endfunction

function AW_MicroOk takes unit u returns boolean
    local integer o = GetUnitCurrentOrder(u)
    return o == 0 or o == cmoAtk or o == cmoSmart
endfunction

function AW_MicroPlayer takes nothing returns nothing
    local integer p = awMicroP
    local integer t = TeamOf(p)
    local group gr = CreateGroup()
    local group mine = CreateGroup()
    local unit u
    local unit v
    local integer n = 0
    local integer i
    local integer checks = 0
    local boolean near
    call GroupEnumUnitsOfPlayer(gr, Player(p), null)
    loop
        set u = FirstOfGroup(gr)
        exitwhen u == null
        call GroupRemoveUnit(gr, u)
        if CM_IsCombat(u) and not IsUnitType(u, UNIT_TYPE_HERO) then
            call GroupAddUnit(mine, u)
            // find up to 3 separate fights
            if n < 3 and checks < 30 then
                set near = false
                set i = 0
                loop
                    exitwhen i >= n
                    if CM_Dist(GetUnitX(u), GetUnitY(u), awMcX[p * 3 + i], awMcY[p * 3 + i]) < 900.0 then
                        set near = true
                    endif
                    set i = i + 1
                endloop
                if not near then
                    set checks = checks + 1
                    set v = AW_MicroVictim(t, GetUnitX(u), GetUnitY(u))
                    if v != null then
                        set awMcX[p * 3 + n] = GetUnitX(u)
                        set awMcY[p * 3 + n] = GetUnitY(u)
                        set awMcT[p * 3 + n] = v
                        set n = n + 1
                    endif
                endif
            endif
        endif
    endloop
    if n > 0 then
        loop
            set u = FirstOfGroup(mine)
            exitwhen u == null
            call GroupRemoveUnit(mine, u)
            set i = 0
            loop
                exitwhen i >= n
                if CM_Dist(GetUnitX(u), GetUnitY(u), awMcX[p * 3 + i], awMcY[p * 3 + i]) < 900.0 then
                    set v = awMcT[p * 3 + i]
                    if AW_MicroOk(u) and (IsUnitType(u, UNIT_TYPE_RANGED_ATTACKER) or CM_Dist(GetUnitX(u), GetUnitY(u), GetUnitX(v), GetUnitY(v)) < 260.0) then
                        call IssueTargetOrder(u, "attack", v)
                        set awFocus = awFocus + 1
                    endif
                    set i = n
                endif
                set i = i + 1
            endloop
        endloop
    endif
    call DestroyGroup(gr)
    call DestroyGroup(mine)
    set gr = null
    set mine = null
    set u = null
    set v = null
endfunction

function AW_MicroTick takes nothing returns nothing
    local integer p = 0
    set awMicroTick = awMicroTick + 1
    if not awMicro or not cmOn then
        return
    endif
    loop
        exitwhen p > 11
        if IsAIPlayer(p) and (cmLvl[p] >= 2 or (cmLvl[p] == 1 and ModuloInteger(awMicroTick, 2) == 0)) then
            set awMicroP = p
            call ExecuteFunc("AW_MicroPlayer")
        endif
        set p = p + 1
    endloop
endfunction

function AW_ToggleMicro takes nothing returns nothing
    set awMicro = not awMicro
    if awMicro then
        call Msg("|cffffcc00AI micro|r (focus fire) |cff80ff80ON|r")
    else
        call Msg("|cffffcc00AI micro|r (focus fire) |cffff8040OFF|r")
    endif
endfunction

function AW_Snapshot takes nothing returns nothing
    local integer g = 0
    local integer p = 0
    loop
        exitwhen g > 5
        if awGN[g] > 0 then
            call AW_Log("T" + I2S(g / 3) + ".g" + I2S(ModuloInteger(g, 3)) + " n" + I2S(awGN[g]) + " L" + I2S(awGLvl[g]) + " " + AW_StateName(awGSt[g]) + " pow" + I2S(R2I(awGPow[g])) + "/" + I2S(R2I(AW_Launch(g))) + " near" + I2S(R2I(awGNear[g])) + " c(" + I2S(R2I(awGCX[g])) + "," + I2S(R2I(awGCY[g])) + ") tg(" + I2S(R2I(awGTX[g])) + "," + I2S(R2I(awGTY[g])) + ")")
        endif
        set g = g + 1
    endloop
    loop
        exitwhen p > 11
        if IsAIPlayer(p) then
            call AW_Log("P" + I2S(p) + " L" + I2S(cmLvl[p]) + " food" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_USED)) + "/" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_FOOD_CAP)) + " ceil" + I2S(GetPlayerState(Player(p), PLAYER_STATE_FOOD_CAP_CEILING)) + " gold" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)) + " lum" + I2S(GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_LUMBER)) + " bld" + I2S(GetPlayerStructureCount(Player(p), true)) + " cmd" + I2S(awSentC[p]))
        endif
        set p = p + 1
    endloop
    call AW_Log("waves" + I2S(awWaves) + " feints" + I2S(awFeints) + " retreats" + I2S(awRetreats) + " helps" + I2S(awHelps) + " vault-raids" + I2S(awVaultRaids) + " items-bought" + I2S(awBuys) + " focus-orders" + I2S(awFocus))
    call AW_Flush()
endfunction

function AW_Tick takes nothing returns nothing
    local integer p = 0
    if cmT < 90.0 then
        // the AI scripts may start after the first commands, so keep repeating "take control"
        loop
            exitwhen p > 11
            if IsAIPlayer(p) and awOn then
                call CommandAI(Player(p), 7001, 0)
            endif
            set p = p + 1
        endloop
    endif
    if not awOn or not cmOn then
        return
    endif
    if awHallN == 0 or ModuloInteger(R2I(cmT), 10) < 2 then
        call ExecuteFunc("AW_Scan")
    endif
    set p = 0
    loop
        exitwhen p > 11
        if IsAIPlayer(p) and not awNoCreep[p] and cmT >= AW_MinTime(cmTLvl[TeamOf(p)]) then
            set awNoCreep[p] = true
            call CommandAI(Player(p), 7010, 0)
        endif
        set p = p + 1
    endloop
    call ExecuteFunc("AW_Team0")
    call ExecuteFunc("AW_Team1")
    if ModuloInteger(R2I(cmT), 14) < 2 then
        call ExecuteFunc("AW_Shop")
    endif
    if ModuloInteger(R2I(cmT), 16) < 2 then
        call ExecuteFunc("AW_Snapshot")
    endif
endfunction

// split the AIs of each team into up to 3 groups of neighbouring bases
function AW_Init takes nothing returns nothing
    local integer p = 0
    local integer t
    local integer k
    local integer g
    local integer best
    local real bd
    local real d
    call AW_ItemInit()
    call ExecuteFunc("HL_Init")
    loop
        exitwhen p > 5
        set awGN[p] = 0
        set awGLvl[p] = 0
        set awGSt[p] = 0
        set p = p + 1
    endloop
    set p = 0
    loop
        exitwhen p > 11
        set awGrp[p] = -1
        set awSentC[p] = 0
        if IsAIPlayer(p) then
            set t = TeamOf(p)
            set best = -1
            set bd = 9000.0
            set k = 0
            loop
                exitwhen k > 2
                set g = t * 3 + k
                if awGN[g] > 0 and awGN[g] < 3 then
                    set d = CM_Dist(spawnX[p], spawnY[p], awGRX[g], awGRY[g])
                    if d < bd then
                        set bd = d
                        set best = g
                    endif
                endif
                set k = k + 1
            endloop
            if best < 0 then
                set k = 0
                loop
                    exitwhen k > 2 or best >= 0
                    if awGN[t * 3 + k] == 0 then
                        set best = t * 3 + k
                    endif
                    set k = k + 1
                endloop
            endif
            if best < 0 then
                // all three groups exist: join the nearest
                set bd = 1000000.0
                set k = 0
                loop
                    exitwhen k > 2
                    set g = t * 3 + k
                    set d = CM_Dist(spawnX[p], spawnY[p], awGRX[g], awGRY[g])
                    if d < bd then
                        set bd = d
                        set best = g
                    endif
                    set k = k + 1
                endloop
            endif
            if awGN[best] == 0 then
                set awGRX[best] = spawnX[p]
                set awGRY[best] = spawnY[p]
                set awGCX[best] = spawnX[p]
                set awGCY[best] = spawnY[p]
            endif
            set awGrp[p] = best
            set awGN[best] = awGN[best] + 1
            // the AI always knows where everybody is: full map vision for this computer only
            // (useSharedVision = false, so human allies do not get it through shared vision)
            call FogModifierStart(CreateFogModifierRect(Player(p), FOG_OF_WAR_VISIBLE, bj_mapInitialPlayableArea, false, false))
            if cmLvl[p] > awGLvl[best] then
                set awGLvl[best] = cmLvl[p]
            endif
            call CommandAI(Player(p), 7001, 0)
        endif
        set p = p + 1
    endloop
    set g = 0
    loop
        exitwhen g > 5
        if awGN[g] > 0 then
            call AW_Log("init T" + I2S(g / 3) + ".g" + I2S(ModuloInteger(g, 3)) + " members " + I2S(awGN[g]) + " level " + I2S(awGLvl[g]))
        endif
        set g = g + 1
    endloop
    call TimerStart(CreateTimer(), 2.0, true, function AW_Tick)
    call TimerStart(CreateTimer(), 1.0, true, function AW_MicroTick)
endfunction

// -cmd off / on: the AIs play alone (stock-like attacks) or follow the commander again
function AW_SetSolo takes boolean solo returns nothing
    local integer p = 0
    local integer g = 0
    set awSolo = solo
    set awOn = not solo
    loop
        exitwhen p > 11
        if IsAIPlayer(p) then
            if solo then
                call CommandAI(Player(p), 7008, 0)
                call CommandAI(Player(p), 7005, 0)
            else
                call CommandAI(Player(p), 7009, 0)
            endif
            set awSentC[p] = 0
        endif
        set p = p + 1
    endloop
    loop
        exitwhen g > 5
        set awGSt[g] = 0
        set awGRole[g] = 0
        set g = g + 1
    endloop
    set awWave[0] = 0
    set awWave[1] = 0
endfunction

function AW_Status takes nothing returns nothing
    local integer g = 0
    loop
        exitwhen g > 5
        if awGN[g] > 0 then
            call Msg("|cffffcc00AW|r team " + I2S(g / 3 + 1) + " group " + I2S(ModuloInteger(g, 3) + 1) + ": " + I2S(awGN[g]) + " AI, " + AW_StateName(awGSt[g]) + ", army " + I2S(R2I(awGPow[g])) + "/" + I2S(R2I(AW_Launch(g))))
        endif
        set g = g + 1
    endloop
    call Msg("|cffffcc00AW|r waves " + I2S(awWaves) + ", feints " + I2S(awFeints) + ", retreats " + I2S(awRetreats) + ", ally help " + I2S(awHelps) + ".  Log: Documents\\Warcraft III\\CustomMapData\\CustomMapData\\awlog.txt")
endfunction


function CM_Slow2 takes nothing returns nothing
    if cmArmy then
        call CM_Threats(0)
        call CM_Threats(1)
    endif
    call CM_Trade()
endfunction

function CM_Slow3 takes nothing returns nothing
    call CH_Hiring()
    call CM_Economy()
endfunction

function CM_SlowCb takes nothing returns nothing
    if not cmOn then
        return
    endif
    if cmArmy then
        call CM_RefreshBases()
    endif
    call ExecuteFunc("CM_Slow2")
    call ExecuteFunc("CM_Slow3")
endfunction

function CM_TeamStep takes nothing returns nothing
    call CM_Main(cmCurT)
    call CM_Flank(cmCurT)
endfunction

function CM_TickCb takes nothing returns nothing
    local integer t
    set cmT = cmT + 1.0
    set cmTick = cmTick + 1
    if not cmOn then
        return
    endif
    set t = ModuloInteger(cmTick, 2)
    if cmTLvl[t] >= 0 and cmArmy then
        set cmCurT = t
        call CM_Collect(t)
        call ExecuteFunc("CM_TeamStep")
    endif
endfunction

function CM_Release takes nothing returns nothing
    call CM_Disband(0)
    call CM_Disband(1)
endfunction

function CM_OnChat takes nothing returns nothing
    local string s = GetEventPlayerChatString()
    local integer t
    if s == "-cmd off" then
        call AW_SetSolo(true)
        call Msg("|cffffcc00AI Commander|r disabled - the computers fight with the plain melee AI.")
    elseif s == "-cmd on" then
        set cmOn = true
        call AW_SetSolo(false)
        call Msg("|cffffcc00AI Commander|r team play enabled.")
    elseif s == "-cmd micro" then
        call AW_ToggleMicro()
    elseif s == "-cmd army on-disabled" then
        set cmArmy = true
        set cmOn = true
        call Msg("|cffffcc00AI Commander|r army tactics |cffff8040ON|r (experimental: they give orders to the same units as the melee AI and can clash with it).")
    elseif s == "-cmd army off-disabled" then
        set cmArmy = false
        call CM_Release()
        call Msg("|cffffcc00AI Commander|r army tactics OFF - the melee AI moves its own armies.")
    else
        set t = 0
        loop
            exitwhen t > 1
            if cmTLvl[t] >= 0 then
                call Msg(CM_TeamName(t) + ": " + CM_LevelName(cmTLvl[t]) + ", army " + I2S(R2I(cmSqPow[t * 2])) + " + " + I2S(R2I(cmSqPow[t * 2 + 1])) + " + reserve " + I2S(R2I(cmResPow[t])) + ", state " + I2S(cmSqSt[t * 2]) + "/" + I2S(cmSqSt[t * 2 + 1]))
            endif
            set t = t + 1
        endloop
        call AW_Status()
        call Msg("|cffffcc00AI Commander|r start-up stage " + I2S(cmStage) + "/6, " + I2S(R2I(cmT)) + "s into the game. Use |cff00ccff-cmd off|r / |cff00ccff-cmd on|r.")
    endif
endfunction

function CM_Start takes nothing returns nothing
    local integer i = 0
    local integer q
    local integer t
    local trigger tr = CreateTrigger()
    set cmStage = 1
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call TriggerRegisterPlayerChatEvent(tr, Player(i), "-cmd", false)
        endif
        set i = i + 1
    endloop
    call TriggerAddAction(tr, function CM_OnChat)
    set tr = null
    set i = 0
    set cmoAtk = OrderId("attack")
    set cmoSmart = OrderId("smart")
    set cmoStop = OrderId("stop")
    set cmoMove = OrderId("move")
    set cmoHold = OrderId("holdposition")
    set cmTLvl[0] = -1
    set cmTLvl[1] = -1
    loop
        exitwhen i > 11
        set cmLvl[i] = -1
        if GetPlayerSlotState(Player(i)) == PLAYER_SLOT_STATE_PLAYING then
            // the engine's default ceiling is 300 food
            call SetPlayerState(Player(i), PLAYER_STATE_FOOD_CAP_CEILING, 300)
            if IsAIPlayer(i) then
                set cmLvl[i] = CM_Level(i)
                set t = TeamOf(i)
                if cmLvl[i] > cmTLvl[t] then
                    set cmTLvl[t] = cmLvl[i]
                endif
            endif
        endif
        set i = i + 1
    endloop
    set cmStage = 2
    set q = 0
    loop
        exitwhen q > 3
        set cmG[q] = CreateGroup()
        set cmSqSt[q] = 0
        set cmSqIssue[q] = -100.0
        set cmSqUntil[q] = 0.0
        set cmSqSince[q] = 0.0
        set q = q + 1
    endloop
    set cmCool[0] = 0.0
    set cmCool[1] = 0.0
    call Nav_Load()
    set cmStage = 3
    call CH_Data()
    set cmStage = 4
    set cmStage = 5
    call TimerStart(CreateTimer(), 1.0, true, function CM_TickCb)
    call TimerStart(CreateTimer(), 3.0, true, function CM_SlowCb)
    call TimerStart(CreateTimer(), 0.75, true, function CH_Tick)
    call AW_Init()
    call LV_Init()
    set cmStage = 6
    if cmTLvl[0] < 0 and cmTLvl[1] < 0 then
        call Msg("|cffffcc00AI Commander:|r ready, but there are no computer players in this game.")
    else
        call Msg("|cffffcc00AI Commander:|r the computers now run the AIWar AI. Easy = amateur, Normal = professional, Insane = champion: allied AIs gather and strike together, Insane also feints and baits. |cff00ccff-cmd|r status, |cff00ccff-cmd off|r each AI plays alone, |cff00ccff-cmd on|r back to team play.")
    endif
endfunction

function Begin takes nothing returns nothing
    local integer i = 0
    local timer eco = CreateTimer()
    call FindHost()
    call SetupShops()
    call TimerStart(eco, 3.0, true, function EconomyTick)
    call RegisterCommands()
    loop
        exitwhen i > 11
        if IsHumanPlayer(i) then
            call SetZoomFor(Player(i), 2000.0)
        endif
        set i = i + 1
    endloop
    call Msg("|cffffcc00" + "Whispering Wilds 6v6 - AI Wars" + "|r   -   6 vs 6, up to 12 players.  Type |cff00ccff-help|r for commands.")
    if vaultCount > 0 then
        call Msg("|cffff8000Ancient Vaults:|r " + I2S(vaultCount) + " treasure vaults hide in remote corners. Their guardians are deadly - fight them together. The top damage dealer earns gold and lumber, the Vault Key drops on the ground at the vault - whoever grabs it can open it (it is destroyed on use). Divine items and the key drop when their bearer dies.")
    endif
    if cornerMode then
        call Msg("|cff99ccffRandom corners:|r " + "Sun Clans" + " holds " + cornerName[teamCorner[0]] + " + " + cornerName[teamCorner[1]] + ",  " + "Moon Clans" + " holds " + cornerName[teamCorner[2]] + " + " + cornerName[teamCorner[3]] + ".")
    endif
    if spawnAny then
        call Msg("|cff99ccffSpawns are completely random:|r allies and enemies can be anywhere. Scout the woods!")
    elseif siteCount > 0 then
        if spawnHalf0 == 0 then
            call Msg("|cff99ccffRandom spawns:|r " + "Sun Clans" + " starts in the south-west, " + "Moon Clans" + " in the north-east.")
        else
            call Msg("|cff99ccffRandom spawns:|r " + "Sun Clans" + " starts in the north-east, " + "Moon Clans" + " in the south-west.")
        endif
    endif
    call ExecuteFunc("CM_Start")
    if hostId >= 0 then
        call ShowEnemyDialog()
    else
        call FinishDifficulty()
    endif
    set eco = null
endfunction

function Trig_Melee_Initialization_Actions takes nothing returns nothing
    call MeleeStartingVisibility()
    call MeleeStartingHeroLimit()
    call MeleeGrantHeroItems()
    call MeleeStartingResources()
    call InitSpawns()
    call MeleeClearExcessUnits()
    call ClearSpawnAreas()
    call StartingUnitsNoHero()
    call MeleeStartingAI()
    call MeleeInitVictoryDefeat()
endfunction

function InitTrig_Melee_Initialization takes nothing returns nothing
    set gg_trg_Melee_Initialization = CreateTrigger()
    call TriggerAddAction(gg_trg_Melee_Initialization, function Trig_Melee_Initialization_Actions)
endfunction

function InitCustomTriggers takes nothing returns nothing
    call InitTrig_Melee_Initialization()
endfunction

function RunInitializationTriggers takes nothing returns nothing
    call ConditionalTriggerExecute(gg_trg_Melee_Initialization)
endfunction

//---------------------------------------------------------------------------
//  players / teams / map configuration
//---------------------------------------------------------------------------
function InitCustomPlayerSlots takes nothing returns nothing
    call SetPlayerStartLocation(Player(0), 0)
    call ForcePlayerStartLocation(Player(0), 0)
    call SetPlayerColor(Player(0), ConvertPlayerColor(0))
    call SetPlayerRacePreference(Player(0), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(0), true)
    call SetPlayerController(Player(0), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(1), 1)
    call ForcePlayerStartLocation(Player(1), 1)
    call SetPlayerColor(Player(1), ConvertPlayerColor(1))
    call SetPlayerRacePreference(Player(1), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(1), true)
    call SetPlayerController(Player(1), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(2), 2)
    call ForcePlayerStartLocation(Player(2), 2)
    call SetPlayerColor(Player(2), ConvertPlayerColor(2))
    call SetPlayerRacePreference(Player(2), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(2), true)
    call SetPlayerController(Player(2), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(3), 3)
    call ForcePlayerStartLocation(Player(3), 3)
    call SetPlayerColor(Player(3), ConvertPlayerColor(3))
    call SetPlayerRacePreference(Player(3), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(3), true)
    call SetPlayerController(Player(3), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(4), 4)
    call ForcePlayerStartLocation(Player(4), 4)
    call SetPlayerColor(Player(4), ConvertPlayerColor(4))
    call SetPlayerRacePreference(Player(4), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(4), true)
    call SetPlayerController(Player(4), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(5), 5)
    call ForcePlayerStartLocation(Player(5), 5)
    call SetPlayerColor(Player(5), ConvertPlayerColor(5))
    call SetPlayerRacePreference(Player(5), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(5), true)
    call SetPlayerController(Player(5), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(6), 6)
    call ForcePlayerStartLocation(Player(6), 6)
    call SetPlayerColor(Player(6), ConvertPlayerColor(6))
    call SetPlayerRacePreference(Player(6), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(6), true)
    call SetPlayerController(Player(6), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(7), 7)
    call ForcePlayerStartLocation(Player(7), 7)
    call SetPlayerColor(Player(7), ConvertPlayerColor(7))
    call SetPlayerRacePreference(Player(7), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(7), true)
    call SetPlayerController(Player(7), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(8), 8)
    call ForcePlayerStartLocation(Player(8), 8)
    call SetPlayerColor(Player(8), ConvertPlayerColor(8))
    call SetPlayerRacePreference(Player(8), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(8), true)
    call SetPlayerController(Player(8), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(9), 9)
    call ForcePlayerStartLocation(Player(9), 9)
    call SetPlayerColor(Player(9), ConvertPlayerColor(9))
    call SetPlayerRacePreference(Player(9), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(9), true)
    call SetPlayerController(Player(9), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(10), 10)
    call ForcePlayerStartLocation(Player(10), 10)
    call SetPlayerColor(Player(10), ConvertPlayerColor(10))
    call SetPlayerRacePreference(Player(10), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(10), true)
    call SetPlayerController(Player(10), MAP_CONTROL_USER)
    call SetPlayerStartLocation(Player(11), 11)
    call ForcePlayerStartLocation(Player(11), 11)
    call SetPlayerColor(Player(11), ConvertPlayerColor(11))
    call SetPlayerRacePreference(Player(11), RACE_PREF_RANDOM)
    call SetPlayerRaceSelectable(Player(11), true)
    call SetPlayerController(Player(11), MAP_CONTROL_USER)
endfunction

function InitCustomTeams takes nothing returns nothing
    // Force: Sun Clans
    call SetPlayerTeam(Player(0), 0)
    call SetPlayerState(Player(0), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(1), 0)
    call SetPlayerState(Player(1), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(2), 0)
    call SetPlayerState(Player(2), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(3), 0)
    call SetPlayerState(Player(3), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(4), 0)
    call SetPlayerState(Player(4), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(5), 0)
    call SetPlayerState(Player(5), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(4), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(4), true)
    call SetPlayerAllianceStateAllyBJ(Player(0), Player(5), true)
    call SetPlayerAllianceStateVisionBJ(Player(0), Player(5), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(4), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(4), true)
    call SetPlayerAllianceStateAllyBJ(Player(1), Player(5), true)
    call SetPlayerAllianceStateVisionBJ(Player(1), Player(5), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(4), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(4), true)
    call SetPlayerAllianceStateAllyBJ(Player(2), Player(5), true)
    call SetPlayerAllianceStateVisionBJ(Player(2), Player(5), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(4), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(4), true)
    call SetPlayerAllianceStateAllyBJ(Player(3), Player(5), true)
    call SetPlayerAllianceStateVisionBJ(Player(3), Player(5), true)
    call SetPlayerAllianceStateAllyBJ(Player(4), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(4), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(4), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(4), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(4), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(4), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(4), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(4), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(4), Player(5), true)
    call SetPlayerAllianceStateVisionBJ(Player(4), Player(5), true)
    call SetPlayerAllianceStateAllyBJ(Player(5), Player(0), true)
    call SetPlayerAllianceStateVisionBJ(Player(5), Player(0), true)
    call SetPlayerAllianceStateAllyBJ(Player(5), Player(1), true)
    call SetPlayerAllianceStateVisionBJ(Player(5), Player(1), true)
    call SetPlayerAllianceStateAllyBJ(Player(5), Player(2), true)
    call SetPlayerAllianceStateVisionBJ(Player(5), Player(2), true)
    call SetPlayerAllianceStateAllyBJ(Player(5), Player(3), true)
    call SetPlayerAllianceStateVisionBJ(Player(5), Player(3), true)
    call SetPlayerAllianceStateAllyBJ(Player(5), Player(4), true)
    call SetPlayerAllianceStateVisionBJ(Player(5), Player(4), true)
    // Force: Moon Clans
    call SetPlayerTeam(Player(6), 1)
    call SetPlayerState(Player(6), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(7), 1)
    call SetPlayerState(Player(7), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(8), 1)
    call SetPlayerState(Player(8), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(9), 1)
    call SetPlayerState(Player(9), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(10), 1)
    call SetPlayerState(Player(10), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerTeam(Player(11), 1)
    call SetPlayerState(Player(11), PLAYER_STATE_ALLIED_VICTORY, 1)
    call SetPlayerAllianceStateAllyBJ(Player(6), Player(7), true)
    call SetPlayerAllianceStateVisionBJ(Player(6), Player(7), true)
    call SetPlayerAllianceStateAllyBJ(Player(6), Player(8), true)
    call SetPlayerAllianceStateVisionBJ(Player(6), Player(8), true)
    call SetPlayerAllianceStateAllyBJ(Player(6), Player(9), true)
    call SetPlayerAllianceStateVisionBJ(Player(6), Player(9), true)
    call SetPlayerAllianceStateAllyBJ(Player(6), Player(10), true)
    call SetPlayerAllianceStateVisionBJ(Player(6), Player(10), true)
    call SetPlayerAllianceStateAllyBJ(Player(6), Player(11), true)
    call SetPlayerAllianceStateVisionBJ(Player(6), Player(11), true)
    call SetPlayerAllianceStateAllyBJ(Player(7), Player(6), true)
    call SetPlayerAllianceStateVisionBJ(Player(7), Player(6), true)
    call SetPlayerAllianceStateAllyBJ(Player(7), Player(8), true)
    call SetPlayerAllianceStateVisionBJ(Player(7), Player(8), true)
    call SetPlayerAllianceStateAllyBJ(Player(7), Player(9), true)
    call SetPlayerAllianceStateVisionBJ(Player(7), Player(9), true)
    call SetPlayerAllianceStateAllyBJ(Player(7), Player(10), true)
    call SetPlayerAllianceStateVisionBJ(Player(7), Player(10), true)
    call SetPlayerAllianceStateAllyBJ(Player(7), Player(11), true)
    call SetPlayerAllianceStateVisionBJ(Player(7), Player(11), true)
    call SetPlayerAllianceStateAllyBJ(Player(8), Player(6), true)
    call SetPlayerAllianceStateVisionBJ(Player(8), Player(6), true)
    call SetPlayerAllianceStateAllyBJ(Player(8), Player(7), true)
    call SetPlayerAllianceStateVisionBJ(Player(8), Player(7), true)
    call SetPlayerAllianceStateAllyBJ(Player(8), Player(9), true)
    call SetPlayerAllianceStateVisionBJ(Player(8), Player(9), true)
    call SetPlayerAllianceStateAllyBJ(Player(8), Player(10), true)
    call SetPlayerAllianceStateVisionBJ(Player(8), Player(10), true)
    call SetPlayerAllianceStateAllyBJ(Player(8), Player(11), true)
    call SetPlayerAllianceStateVisionBJ(Player(8), Player(11), true)
    call SetPlayerAllianceStateAllyBJ(Player(9), Player(6), true)
    call SetPlayerAllianceStateVisionBJ(Player(9), Player(6), true)
    call SetPlayerAllianceStateAllyBJ(Player(9), Player(7), true)
    call SetPlayerAllianceStateVisionBJ(Player(9), Player(7), true)
    call SetPlayerAllianceStateAllyBJ(Player(9), Player(8), true)
    call SetPlayerAllianceStateVisionBJ(Player(9), Player(8), true)
    call SetPlayerAllianceStateAllyBJ(Player(9), Player(10), true)
    call SetPlayerAllianceStateVisionBJ(Player(9), Player(10), true)
    call SetPlayerAllianceStateAllyBJ(Player(9), Player(11), true)
    call SetPlayerAllianceStateVisionBJ(Player(9), Player(11), true)
    call SetPlayerAllianceStateAllyBJ(Player(10), Player(6), true)
    call SetPlayerAllianceStateVisionBJ(Player(10), Player(6), true)
    call SetPlayerAllianceStateAllyBJ(Player(10), Player(7), true)
    call SetPlayerAllianceStateVisionBJ(Player(10), Player(7), true)
    call SetPlayerAllianceStateAllyBJ(Player(10), Player(8), true)
    call SetPlayerAllianceStateVisionBJ(Player(10), Player(8), true)
    call SetPlayerAllianceStateAllyBJ(Player(10), Player(9), true)
    call SetPlayerAllianceStateVisionBJ(Player(10), Player(9), true)
    call SetPlayerAllianceStateAllyBJ(Player(10), Player(11), true)
    call SetPlayerAllianceStateVisionBJ(Player(10), Player(11), true)
    call SetPlayerAllianceStateAllyBJ(Player(11), Player(6), true)
    call SetPlayerAllianceStateVisionBJ(Player(11), Player(6), true)
    call SetPlayerAllianceStateAllyBJ(Player(11), Player(7), true)
    call SetPlayerAllianceStateVisionBJ(Player(11), Player(7), true)
    call SetPlayerAllianceStateAllyBJ(Player(11), Player(8), true)
    call SetPlayerAllianceStateVisionBJ(Player(11), Player(8), true)
    call SetPlayerAllianceStateAllyBJ(Player(11), Player(9), true)
    call SetPlayerAllianceStateVisionBJ(Player(11), Player(9), true)
    call SetPlayerAllianceStateAllyBJ(Player(11), Player(10), true)
    call SetPlayerAllianceStateVisionBJ(Player(11), Player(10), true)
endfunction
//---------------------------------------------------------------------------
//  random spawns, decided while the game sets up the players (so the AI knows its real home)
//---------------------------------------------------------------------------
function RandomizeStarts takes nothing returns nothing
    local real array sx
    local real array sy
    local integer array order
    local integer array pick
    local integer array cs
    local integer i
    local integer j
    local integer k
    local integer tmp
    local integer h
    set sx[0] = -3584.0
    set sy[0] = -12544.0
    set sx[1] = -13184.0
    set sy[1] = -12032.0
    set sx[2] = -9088.0
    set sy[2] = -6656.0
    set sx[3] = -6400.0
    set sy[3] = -640.0
    set sx[4] = -12544.0
    set sy[4] = -512.0
    set sx[5] = -10112.0
    set sy[5] = 4864.0
    set sx[6] = -1664.0
    set sy[6] = 7552.0
    set sx[7] = -11008.0
    set sy[7] = 11904.0
    set sx[8] = -5248.0
    set sy[8] = 13056.0
    set sx[9] = 3584.0
    set sy[9] = 12544.0
    set sx[10] = 13184.0
    set sy[10] = 12032.0
    set sx[11] = 9088.0
    set sy[11] = 6656.0
    set sx[12] = 6400.0
    set sy[12] = 640.0
    set sx[13] = 12544.0
    set sy[13] = 512.0
    set sx[14] = 10112.0
    set sy[14] = -4864.0
    set sx[15] = 1664.0
    set sy[15] = -7552.0
    set sx[16] = 11008.0
    set sy[16] = -11904.0
    set sx[17] = 5248.0
    set sy[17] = -13056.0
    set k = 0
    loop
        exitwhen k >= 18
        set order[k] = k
        set k = k + 1
    endloop
    set k = 18 - 1
    loop
        exitwhen k <= 0
        set j = GetRandomInt(0, k)
        set tmp = order[k]
        set order[k] = order[j]
        set order[j] = tmp
        set k = k - 1
    endloop
    set i = 0
    loop
        exitwhen i > 11
        set pick[i] = order[i]
        set i = i + 1
    endloop
    set i = 0
    loop
        exitwhen i > 11
        call DefineStartLocation(i, sx[pick[i]], sy[pick[i]])
        set i = i + 1
    endloop
endfunction

//---------------------------------------------------------------------------
//  ancient vaults: super guardians, damage race, random key, relic chest
//---------------------------------------------------------------------------
function Vault_FindHero takes player p, real x, real y returns unit
    local group g = CreateGroup()
    local unit u
    local unit best = null
    local real bd = 1000000000.0
    local real d
    call GroupEnumUnitsOfPlayer(g, p, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 then
            set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
            if d < bd then
                set bd = d
                set best = u
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return best
endfunction

function Vault_Open takes integer v, player p, unit hero returns nothing
    local integer id = mkDivine[GetRandomInt(0, 4)]
    local item it
    set vaultReady[v] = false
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", vaultX[v], vaultY[v]))
    call RemoveUnit(vaultChest[v])
    if hero == null then
        set hero = Vault_FindHero(p, vaultX[v], vaultY[v])
    endif
    set it = CreateItem(id, vaultX[v], vaultY[v])
    if hero != null then
        call UnitAddItem(hero, it)
    endif
    call Msg(GetPlayerName(p) + " opened an |cffff8000Ancient Vault|r and claimed the divine " + GetObjectName(id) + "|r!")
    set it = null
endfunction

function Vault_Resolve takes integer v returns nothing
    local integer i = 0
    local integer top = -1
    local real best = 0.0
    loop
        exitwhen i > 11
        if vaultDmg[v * 12 + i] > best then
            set best = vaultDmg[v * 12 + i]
            set top = i
        endif
        set i = i + 1
    endloop
    set vaultReady[v] = true
    // the Vault Key is no longer awarded: it drops on the ground and whoever grabs it can open the vault
    set vaultKey[v] = CreateItem('I060', vaultX[v], vaultY[v])
    set i = 0
    loop
        exitwhen i > 11
        call PingMinimapForPlayer(Player(i), vaultX[v], vaultY[v], 6.0)
        set i = i + 1
    endloop
    if top < 0 then
        call Msg("|cffff8000Vault guardians slain!|r The |cffffcc00Vault Key|r dropped at the vault - whoever grabs it can open it!")
        return
    endif
    call SetPlayerState(Player(top), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(top), PLAYER_STATE_RESOURCE_GOLD) + 1500)
    call SetPlayerState(Player(top), PLAYER_STATE_RESOURCE_LUMBER, GetPlayerState(Player(top), PLAYER_STATE_RESOURCE_LUMBER) + 800)
    call Msg("|cffff8000Vault guardians slain!|r " + GetPlayerName(Player(top)) + " dealt the most damage (" + I2S(R2I(best)) + ") and earns |cffffcc001500 gold + 800 lumber|r. The |cffffcc00Vault Key|r dropped at the vault - whoever grabs it can open it!")
endfunction

function Vault_OnHit takes nothing returns nothing
    local unit src = GetEventDamageSource()
    local integer v = GetUnitUserData(GetTriggerUnit()) - 1
    local integer p
    if src != null and v >= 0 then
        set p = GetPlayerId(GetOwningPlayer(src))
        if p < 12 then
            set vaultDmg[v * 12 + p] = vaultDmg[v * 12 + p] + GetEventDamage()
        endif
    endif
    set src = null
endfunction

function Vault_OnDeath takes nothing returns nothing
    local integer v = GetUnitUserData(GetTriggerUnit()) - 1
    if v >= 0 then
        set vaultAlive[v] = vaultAlive[v] - 1
        if vaultAlive[v] == 0 then
            call Vault_Resolve(v)
        endif
    endif
endfunction

// who is carrying this Vault Key right now (null while it lies on the ground)
function Vault_KeyHolder takes item it returns unit
    local unit h = null
    local integer s = 0
    if HaveSavedHandle(vkHT, GetHandleId(it), 0) then
        set h = LoadUnitHandle(vkHT, GetHandleId(it), 0)
        loop
            exitwhen s > 5
            if h != null and UnitItemInSlot(h, s) == it then
                return h
            endif
            set s = s + 1
        endloop
        call RemoveSavedHandle(vkHT, GetHandleId(it), 0)
    endif
    return null
endfunction

// a carrier next to a ready vault spends the Vault Key (destroyed on use) and opens it
function Vault_TryOpen takes unit u returns nothing
    local integer v = 0
    local integer s
    local integer k
    local item it
    loop
        exitwhen v >= vaultCount
        if vaultReady[v] and IsUnitInRange(u, vaultChest[v], 340.0) then
            set s = 0
            loop
                exitwhen s > 5
                set it = UnitItemInSlot(u, s)
                if it != null and GetItemTypeId(it) == 'I060' then
                    set k = 0
                    loop
                        exitwhen k >= vaultCount
                        if vaultKey[k] == it then
                            set vaultKey[k] = null
                        endif
                        set k = k + 1
                    endloop
                    call RemoveSavedHandle(vkHT, GetHandleId(it), 0)
                    call RemoveItem(it)
                    call Vault_Open(v, GetOwningPlayer(u), u)
                    set it = null
                    return
                endif
                set s = s + 1
            endloop
        endif
        set v = v + 1
    endloop
    set it = null
endfunction

function Vault_OnApproach takes nothing returns nothing
    call Vault_TryOpen(GetTriggerUnit())
endfunction

function Vault_OnPickup takes nothing returns nothing
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == 'I060' then
        call SaveUnitHandle(vkHT, GetHandleId(it), 0, GetTriggerUnit())
        call Vault_TryOpen(GetTriggerUnit())
    endif
    set it = null
endfunction

function Vault_OnDrop takes nothing returns nothing
    local item it = GetManipulatedItem()
    local integer i
    if GetItemTypeId(it) == 'I060' then
        call RemoveSavedHandle(vkHT, GetHandleId(it), 0)
        if GetWidgetLife(GetTriggerUnit()) <= 0.405 then
            call Msg("|cffffcc00" + GetPlayerName(GetOwningPlayer(GetTriggerUnit())) + "|r fell with the |cffffcc00Vault Key|r - it dropped on the ground!")
            set i = 0
            loop
                exitwhen i > 11
                call PingMinimapForPlayer(Player(i), GetItemX(it), GetItemY(it), 4.0)
                set i = i + 1
            endloop
        endif
    endif
    set it = null
endfunction

function Vault_EnemyNear takes unit u returns boolean
    local group g = CreateGroup()
    local unit e
    local boolean found = false
    call GroupEnumUnitsInRange(g, GetUnitX(u), GetUnitY(u), 700.0, null)
    loop
        set e = FirstOfGroup(g)
        exitwhen e == null
        call GroupRemoveUnit(g, e)
        if GetWidgetLife(e) > 0.405 and IsUnitEnemy(e, GetOwningPlayer(u)) and not IsUnitType(e, UNIT_TYPE_STRUCTURE) and GetOwningPlayer(e) != Player(PLAYER_NEUTRAL_PASSIVE) then
            set found = true
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    return found
endfunction

function Vault_NearestAI takes real x, real y, real r returns unit
    local group g = CreateGroup()
    local unit u
    local unit best = null
    local real bd = r * r
    local real d
    local integer p = 0
    local integer s
    local boolean free
    loop
        exitwhen p > 11
        if GetPlayerController(Player(p)) == MAP_CONTROL_COMPUTER and GetPlayerSlotState(Player(p)) == PLAYER_SLOT_STATE_PLAYING then
            call GroupEnumUnitsOfPlayer(g, Player(p), null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) > 0.405 and not IsUnitHidden(u) then
                    set free = false
                    set s = 0
                    loop
                        exitwhen s > 5
                        if UnitItemInSlot(u, s) == null then
                            set free = true
                        endif
                        set s = s + 1
                    endloop
                    set d = (GetUnitX(u) - x) * (GetUnitX(u) - x) + (GetUnitY(u) - y) * (GetUnitY(u) - y)
                    if free and d < bd then
                        set bd = d
                        set best = u
                    endif
                endif
            endloop
        endif
        set p = p + 1
    endloop
    call DestroyGroup(g)
    set g = null
    return best
endfunction

// computer players have no hands: send the nearest AI hero to a Vault Key on the ground, and a carrier on to a ready vault
function Vault_Tick takes nothing returns nothing
    local integer v = 0
    local integer w
    local integer bw
    local real bd
    local real d
    local item it
    local unit h
    local unit a
    loop
        exitwhen v >= vaultCount
        set it = vaultKey[v]
        if it != null then
            set h = Vault_KeyHolder(it)
            if h == null then
                set a = Vault_NearestAI(GetItemX(it), GetItemY(it), 900.0)
                if a != null then
                    call IssueTargetOrder(a, "smart", it)
                endif
            elseif GetPlayerController(GetOwningPlayer(h)) == MAP_CONTROL_COMPUTER and not Vault_EnemyNear(h) then
                set bw = -1
                set bd = 0.0
                set w = 0
                loop
                    exitwhen w >= vaultCount
                    if vaultReady[w] then
                        set d = (GetUnitX(h) - vaultX[w]) * (GetUnitX(h) - vaultX[w]) + (GetUnitY(h) - vaultY[w]) * (GetUnitY(h) - vaultY[w])
                        if bw < 0 or d < bd then
                            set bw = w
                            set bd = d
                        endif
                    endif
                    set w = w + 1
                endloop
                if bw >= 0 and bd > 62500.0 then
                    call IssuePointOrder(h, "move", vaultX[bw], vaultY[bw])
                endif
            endif
        endif
        set v = v + 1
    endloop
    set it = null
    set h = null
    set a = null
endfunction

function CreateVaults takes nothing returns nothing
    local unit u
    set trgVaultHit = CreateTrigger()
    set trgVaultDie = CreateTrigger()
    set trgVaultOpen = CreateTrigger()
    call TriggerAddAction(trgVaultHit, function Vault_OnHit)
    call TriggerAddAction(trgVaultDie, function Vault_OnDeath)
    call TriggerAddAction(trgVaultOpen, function Vault_OnApproach)
    set vkHT = InitHashtable()
    set trgVaultPick = CreateTrigger()
    set trgVaultDrop = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(trgVaultPick, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(trgVaultPick, function Vault_OnPickup)
    call TriggerRegisterAnyUnitEventBJ(trgVaultDrop, EVENT_PLAYER_UNIT_DROP_ITEM)
    call TriggerAddAction(trgVaultDrop, function Vault_OnDrop)
    call TimerStart(CreateTimer(), 1.0, true, function Vault_Tick)
    set vaultX[0] = -12992.0
    set vaultY[0] = -8128.0
    set vaultChest[0] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'n001', -12992.0, -8128.0, 270.0)
    call SetUnitInvulnerable(vaultChest[0], true)
    call TriggerRegisterUnitInRange(trgVaultOpen, vaultChest[0], 300.0, null)
    set vaultAlive[0] = 4
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n002', -12758.7, -7894.7, 225.0)
    call SetUnitUserData(u, 1)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n003', -13225.3, -7894.7, 315.0)
    call SetUnitUserData(u, 1)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', -13225.3, -8361.3, 405.0)
    call SetUnitUserData(u, 1)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', -12758.7, -8361.3, 495.0)
    call SetUnitUserData(u, 1)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set vaultX[1] = 12992.0
    set vaultY[1] = 8128.0
    set vaultChest[1] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'n001', 12992.0, 8128.0, 270.0)
    call SetUnitInvulnerable(vaultChest[1], true)
    call TriggerRegisterUnitInRange(trgVaultOpen, vaultChest[1], 300.0, null)
    set vaultAlive[1] = 4
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n002', 13225.3, 8361.3, 225.0)
    call SetUnitUserData(u, 2)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n003', 12758.7, 8361.3, 315.0)
    call SetUnitUserData(u, 2)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', 12758.7, 7894.7, 405.0)
    call SetUnitUserData(u, 2)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', 13225.3, 7894.7, 495.0)
    call SetUnitUserData(u, 2)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set vaultX[2] = -13760.0
    set vaultY[2] = -4032.0
    set vaultChest[2] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'n001', -13760.0, -4032.0, 270.0)
    call SetUnitInvulnerable(vaultChest[2], true)
    call TriggerRegisterUnitInRange(trgVaultOpen, vaultChest[2], 300.0, null)
    set vaultAlive[2] = 4
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n002', -13526.7, -3798.7, 225.0)
    call SetUnitUserData(u, 3)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n003', -13993.3, -3798.7, 315.0)
    call SetUnitUserData(u, 3)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', -13993.3, -4265.3, 405.0)
    call SetUnitUserData(u, 3)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', -13526.7, -4265.3, 495.0)
    call SetUnitUserData(u, 3)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set vaultX[3] = 13760.0
    set vaultY[3] = 4032.0
    set vaultChest[3] = CreateUnit(Player(PLAYER_NEUTRAL_PASSIVE), 'n001', 13760.0, 4032.0, 270.0)
    call SetUnitInvulnerable(vaultChest[3], true)
    call TriggerRegisterUnitInRange(trgVaultOpen, vaultChest[3], 300.0, null)
    set vaultAlive[3] = 4
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n002', 13993.3, 4265.3, 225.0)
    call SetUnitUserData(u, 4)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n003', 13526.7, 4265.3, 315.0)
    call SetUnitUserData(u, 4)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', 13526.7, 3798.7, 405.0)
    call SetUnitUserData(u, 4)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set u = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'n004', 13993.3, 3798.7, 495.0)
    call SetUnitUserData(u, 4)
    call SetUnitAcquireRange(u, 500.0)
    call TriggerRegisterUnitEvent(trgVaultHit, u, EVENT_UNIT_DAMAGED)
    call TriggerRegisterUnitEvent(trgVaultDie, u, EVENT_UNIT_DEATH)
    set vaultCount = 4
    set u = null
endfunction

//---------------------------------------------------------------------------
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
    if id == 'I160' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Human\\Brilliance\\Brilliance.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Other\\GeneralAuraTarget\\GeneralAuraTarget.mdl", u, "overhead"))
    elseif id == 'I161' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\TrueshotAura\\TrueshotAura.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Weapons\\PhoenixMissile\\Phoenix_Missile.mdl", u, "weapon"))
    elseif id == 'I162' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", u, "hand left"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", u, "hand right"))
        call SaveEffectHandle(divHT, h, 2, AddSpecialEffectTarget("Abilities\\Spells\\Orc\\CommandAura\\CommandAura.mdl", u, "origin"))
    elseif id == 'I163' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Human\\DevotionAura\\DevotionAura.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", u, "overhead"))
    elseif id == 'I164' then
        call SaveEffectHandle(divHT, h, 0, AddSpecialEffectTarget("Abilities\\Spells\\Undead\\UnholyAura\\UnholyAura.mdl", u, "origin"))
        call SaveEffectHandle(divHT, h, 1, AddSpecialEffectTarget("Abilities\\Spells\\Other\\Doom\\DoomTarget.mdl", u, "overhead"))
    endif
endfunction

function Div_OnPick takes nothing returns nothing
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
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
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

function Avatar_UnitOf takes integer abil returns integer
    if abil == 'A004' then
        return 'n005'
    elseif abil == 'A009' then
        return 'n006'
    elseif abil == 'A00A' then
        return 'n007'
    endif
    return 0
endfunction

function Avatar_NameOf takes integer abil returns string
    if abil == 'A004' then
        return "|cff9370dbDimensius|r"
    elseif abil == 'A009' then
        return "|cffc0a080a Migdol Golem|r"
    elseif abil == 'A00A' then
        return "|cffff6020Ragnaros|r"
    endif
    return ""
endfunction

function Avatar_Digit takes unit u, integer abil, integer digit returns nothing
    if digit > 0 then
        call UnitAddAbility(u, abil)
        call SetUnitAbilityLevel(u, abil, IMinBJ(digit, 9) + 1)
    endif
endfunction

// twice the bearer: exact hit points; damage and armor estimated from its attributes (no 1.24 natives for them)
function Avatar_Scale takes unit av, unit hero returns nothing
    local integer hp = (R2I(2.0 * GetUnitState(hero, UNIT_STATE_MAX_LIFE)) - R2I(GetUnitState(av, UNIT_STATE_MAX_LIFE))) / 10
    local integer s = IMaxBJ(GetHeroStr(hero, true), IMaxBJ(GetHeroAgi(hero, true), GetHeroInt(hero, true)))
    local integer dmg = 2 * (s + 8) - 1
    local integer arm = R2I(2.0 * (1.0 + 0.3 * GetHeroAgi(hero, true)) + 0.5)
    set hp = IMaxBJ(hp, 0)
    call Avatar_Digit(av, 'A0I1', ModuloInteger(hp, 10))
    call Avatar_Digit(av, 'A0I2', ModuloInteger(hp / 10, 10))
    call Avatar_Digit(av, 'A0I3', ModuloInteger(hp / 100, 10))
    call Avatar_Digit(av, 'A0I4', hp / 1000)
    call Avatar_Digit(av, 'A0I5', ModuloInteger(dmg, 10))
    call Avatar_Digit(av, 'A0I6', ModuloInteger(dmg / 10, 10))
    call Avatar_Digit(av, 'A0I7', dmg / 100)
    call Avatar_Digit(av, 'A0I8', ModuloInteger(arm, 10))
    call Avatar_Digit(av, 'A0I9', arm / 10)
    call SetUnitState(av, UNIT_STATE_LIFE, GetUnitState(av, UNIT_STATE_MAX_LIFE))
endfunction

function Avatar_IsScaled takes integer abil returns boolean
    return false
endfunction

function Avatar_OnCast takes nothing returns nothing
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
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(hero), GetUnitY(hero)))
    call SaveBoolean(divHT, GetHandleId(hero), 9, true)
    call ShowUnit(hero, false)
    call PauseUnit(hero, true)
    call SetUnitInvulnerable(hero, true)
    call SaveUnitHandle(divHT, GetHandleId(av), 0, hero)
    call TriggerRegisterUnitEvent(trgAvatarDie, av, EVENT_UNIT_DEATH)
    set t = CreateTimer()
    call SaveUnitHandle(divHT, GetHandleId(t), 0, hero)
    call SaveUnitHandle(divHT, GetHandleId(t), 1, av)
    call TimerStart(t, 60.0, false, function Avatar_End)
    call SelectUnitForPlayerSingle(av, p)
    call Msg(GetPlayerName(p) + " has become " + Avatar_NameOf(GetSpellAbilityId()) + "!")
    set hero = null
    set av = null
    set t = null
endfunction

function SetupDivine takes nothing returns nothing
    local trigger tp = CreateTrigger()
    local trigger td = CreateTrigger()
    local trigger tc = CreateTrigger()
    set divHT = InitHashtable()
    set trgAvatarDie = CreateTrigger()
    call TriggerAddAction(trgAvatarDie, function Avatar_OnDeath)
    call TriggerRegisterAnyUnitEventBJ(tp, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(tp, function Div_OnPick)
    call TriggerRegisterAnyUnitEventBJ(td, EVENT_PLAYER_UNIT_DROP_ITEM)
    call TriggerAddAction(td, function Div_OnDrop)
    call TriggerRegisterAnyUnitEventBJ(tc, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(tc, function Avatar_OnCast)
    set tp = null
    set td = null
    set tc = null
endfunction


//===========================================================================
//  The Lich King - spells from "Lich King Spellpack v1.03" by Maker (ported, ids remapped)
//===========================================================================
function LK_InitGlobals takes nothing returns nothing
    local integer i= 0
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_CI_Reals[i]=0
        set i=i + 1
    endloop

    set udg_CI_Group=CreateGroup()
    set udg_CI_SFX_Group=CreateGroup()
    set udg_Temp_Real_1=0
    set udg_Temp_Real_3=0
    set udg_Temp_Real_2=0
    set udg_Temp_Group_1=CreateGroup()
    set udg_CI_Frozen=CreateGroup()
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_DW_Reals[i]=0
        set i=i + 1
    endloop

    set udg_DW_Group=CreateGroup()
    set udg_DW_Effects=CreateGroup()
    set udg_Temp_Integer_1=0
    set udg_Temp_Real_4=0
    set udg_Temp_Real_5=0
    set udg_DR_Group=CreateGroup()
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_DR_Reals[i]=0
        set i=i + 1
    endloop

    set udg_FH_Group=CreateGroup()
    set udg_Temp_Integer_2=0
    set udg_Temp_Group_2=CreateGroup()
    set udg_NW_Loop=CreateGroup()
    set udg_loopA=0
    set udg_Temp_String_1=""
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_NW_Reals[i]=0
        set i=i + 1
    endloop

    set udg_NW_Lightning=""
    set udg_MI_Group=CreateGroup()
    set udg_MI_Lightning=""
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_MI_Reals[i]=0
        set i=i + 1
    endloop

    set udg_FH_Loop_Group_1=CreateGroup()
    set i=0
    loop
        exitwhen ( i > 1 )
        set udg_FH_Reals[i]=0
        set i=i + 1
    endloop

    set udg_Temp_Real_6=0
    set udg_DR_Dummy_Group=CreateGroup()
    set udg_FH_Charge_Group=CreateGroup()
    set udg_FH_Knockback_Group=CreateGroup()
    set udg_FH_Loop_Group_2=CreateGroup()
    set udg_CI_Dummies=CreateGroup()
    set udg_NW_Dummies=CreateGroup()
endfunction

//===========================================================================
// Trigger: DW Initialize
//===========================================================================
function Trig_DW_Initialize_Actions takes nothing returns nothing
    // --------------------
    call InitHashtableBJ()
    set udg_DW_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // Range
    set udg_DW_Reals[0]=700.00
    // --------------------
    // Base damage per second
    set udg_DW_Reals[1]=18.00
    // --------------------
    // Ability level bonus damage per second
    set udg_DW_Reals[2]=12.00
    // --------------------
    // Damage over time duration
    set udg_DW_Reals[3]=6.00
    // --------------------
    // Angle of effects, the width of the cone is this times two in angles
    set udg_DW_Reals[4]=30.00
    // --------------------
    // Damage intelligence modifier
    // 1 means every point in int increases the damage by 1 %.
    set udg_DW_Reals[5]=1.00
    // --------------------
    // Chance to confuse, base
    set udg_DW_Reals[6]=15.00
    // --------------------
    // Chance to confuse, ability level bonus
    set udg_DW_Reals[7]=5.00
    // --------------------
    // Don't change these
    set udg_DW_Reals[1]=( udg_DW_Reals[1] / 10.00 )
    set udg_DW_Reals[2]=( udg_DW_Reals[2] / 10.00 )
endfunction

//===========================================================================
function InitTrig_DW_Initialize takes nothing returns nothing
    set gg_trg_DW_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_DW_Initialize, 0.00)
    call TriggerAddAction(gg_trg_DW_Initialize, function Trig_DW_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Distortion Wave
//===========================================================================
function Trig_Distortion_Wave_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L1' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Distortion_Wave_Func012002003001 takes nothing returns boolean
    return ( IsPlayerEnemy(GetOwningPlayer(GetFilterUnit()), GetOwningPlayer(udg_Temp_Unit_1)) == true )
endfunction

function Trig_Distortion_Wave_Func012002003002 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_Distortion_Wave_Func012002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_Distortion_Wave_Func012002003001(), Trig_Distortion_Wave_Func012002003002())
endfunction

function Trig_Distortion_Wave_Func013Func006C takes nothing returns boolean
    if ( not ( CosBJ(( udg_Temp_Real_1 - AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_3) )) > CosBJ(udg_DW_Reals[4]) ) ) then
        return false
    endif
    return true
endfunction

function Trig_Distortion_Wave_Func013A takes nothing returns nothing
    set udg_Temp_Unit_2=GetEnumUnit()
    set udg_Temp_Loc_3=GetUnitLoc(udg_Temp_Unit_2)
    // --------------------
    // Check if the units are inside the cone
    // --------------------
    if ( Trig_Distortion_Wave_Func013Func006C() ) then
        // --------------------
        // Create dummy and order it to cast slow on picked units
        // --------------------
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
        set udg_Temp_Unit_3=GetLastCreatedUnit()
        call UnitAddAbilityBJ('A0L2', udg_Temp_Unit_3)
        call SetUnitAbilityLevelSwapped('A0L2', udg_Temp_Unit_3, udg_Temp_Integer_1)
        call IssueTargetOrderBJ(udg_Temp_Unit_3, "cripple", udg_Temp_Unit_2)
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', udg_Temp_Unit_3)
        // --------------------
        call SaveRealBJ(0.00, StringHashBJ("time"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        call SaveRealBJ(udg_DW_Reals[3], StringHashBJ("loops"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        call SaveUnitHandleBJ(udg_Temp_Unit_1, StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        call GroupAddUnitSimple(udg_Temp_Unit_2, udg_DW_Group)
    else
    endif
    call RemoveLocation(udg_Temp_Loc_3)
endfunction

function Trig_Distortion_Wave_Func020A takes nothing returns nothing
    set udg_Temp_Group_2=CreateGroup()
    call GroupAddGroup(udg_Temp_Group_1, udg_Temp_Group_2)
    call GroupRemoveUnitSimple(GetEnumUnit(), udg_Temp_Group_2)
    call IssueTargetOrderBJ(GetEnumUnit(), "attackonce", GroupPickRandomUnit(udg_Temp_Group_2))
    call DestroyGroup(udg_Temp_Group_2)
endfunction

function Trig_Distortion_Wave_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Loc_2=GetSpellTargetLoc()
    set udg_Temp_Real_1=AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
    set udg_Temp_Integer_1=GetUnitAbilityLevelSwapped('A0L1', udg_Temp_Unit_1)
    // --------------------
    // Calculate damage
    set udg_Temp_Real_2=( ( udg_DW_Reals[1] + ( I2R(udg_Temp_Integer_1) * udg_DW_Reals[2] ) ) * ( 1 + ( I2R(GetHeroStatBJ(bj_HEROSTAT_INT, udg_Temp_Unit_1, true)) / ( 100.00 / udg_DW_Reals[5] ) ) ) )
    // --------------------
    set udg_Temp_Group_1=GetUnitsInRangeOfLocMatching(udg_DW_Reals[0], udg_Temp_Loc_1, Condition(function Trig_Distortion_Wave_Func012002003))
    call ForGroupBJ(udg_Temp_Group_1, function Trig_Distortion_Wave_Func013A)
    // --------------------
    // These are used to create the effects on ground
    // --------------------
    call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetTriggerUnit()), udg_DW_Hash)
    call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("angle"), GetHandleIdBJ(GetTriggerUnit()), udg_DW_Hash)
    // --------------------
    call ForGroupBJ(udg_DW_Group, function Trig_Distortion_Wave_Func020A)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_DW_Effects)
    // --------------------
    call EnableTrigger(gg_trg_DW_Ground_Effects)
    // --------------------
    call DestroyGroup(udg_Temp_Group_1)
    call RemoveLocation(udg_Temp_Loc_1)
    call RemoveLocation(udg_Temp_Loc_2)
endfunction

//===========================================================================
function InitTrig_Distortion_Wave takes nothing returns nothing
    set gg_trg_Distortion_Wave=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Distortion_Wave, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Distortion_Wave, Condition(function Trig_Distortion_Wave_Conditions))
    call TriggerAddAction(gg_trg_Distortion_Wave, function Trig_Distortion_Wave_Actions)
endfunction

//===========================================================================
// Trigger: DW Ground Effects
//===========================================================================
function Trig_DW_Ground_Effects_Func001Func003Func020C takes nothing returns boolean
    if ( not ( CountUnitsInGroup(udg_DW_Effects) == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Ground_Effects_Func001Func003C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 < 10 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Ground_Effects_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
    if ( Trig_DW_Ground_Effects_Func001Func003C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        // --------------------
        set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, 128.00, udg_Temp_Real_1)
        // --------------------
        call SaveRealBJ(( udg_Temp_Real_2 + 1 ), StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        // Create effects
        // --------------------
        set bj_forLoopAIndex=0
        set bj_forLoopAIndexEnd=( R2I(udg_DW_Reals[4]) / 2 )
        loop
            exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
            set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_2, ( udg_Temp_Real_2 * 70.00 ), ( ( udg_Temp_Real_1 - udg_DW_Reals[4] ) + ( I2R(GetForLoopIndexA()) * 4.00 ) ))
            // --------------------
            call AddSpecialEffectLocBJ(udg_Temp_Loc_3, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayTarget.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectLocBJ(udg_Temp_Loc_3, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // --------------------
            call RemoveLocation(udg_Temp_Loc_3)
            set bj_forLoopAIndex=bj_forLoopAIndex + 1
        endloop
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DW_Effects)
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        call EnableTrigger(gg_trg_DW_Burn)
        // --------------------
        if ( Trig_DW_Ground_Effects_Func001Func003Func020C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DW_Ground_Effects_Actions takes nothing returns nothing
    call ForGroupBJ(udg_DW_Effects, function Trig_DW_Ground_Effects_Func001A)
endfunction

//===========================================================================
function InitTrig_DW_Ground_Effects takes nothing returns nothing
    set gg_trg_DW_Ground_Effects=CreateTrigger()
    call DisableTrigger(gg_trg_DW_Ground_Effects)
    call TriggerRegisterTimerEventPeriodic(gg_trg_DW_Ground_Effects, 0.05)
    call TriggerAddAction(gg_trg_DW_Ground_Effects, function Trig_DW_Ground_Effects_Actions)
endfunction

//===========================================================================
// Trigger: DW Burn
//===========================================================================
function Trig_DW_Burn_Func001Func005Func005C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005Func006Func014C takes nothing returns boolean
    if ( not ( GetRandomReal(1.00, 100.00) <= ( udg_DW_Reals[6] + ( udg_DW_Reals[7] * I2R(GetUnitAbilityLevelSwapped('A0L1', udg_Temp_Unit_2)) ) ) ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005Func010C takes nothing returns boolean
    if ( not ( CountUnitsInGroup(udg_DW_Group) == 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DW_Burn_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    // --------------------
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("loops"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
    // --------------------
    if ( Trig_DW_Burn_Func001Func005C() ) then
        // --------------------
        set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("time"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        // --------------------
        if ( Trig_DW_Burn_Func001Func005Func005C() ) then
            call UnitDamageTargetBJ(udg_Temp_Unit_2, udg_Temp_Unit_1, LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash), ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        else
            call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_1, LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash), ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        endif
        if ( Trig_DW_Burn_Func001Func005Func006C() ) then
            set udg_Temp_Real_2=0.00
            // --------------------
            call SaveRealBJ(( udg_Temp_Real_1 - 1 ), StringHashBJ("loops"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
            // --------------------
            call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectTargetUnitBJ("left hand", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectTargetUnitBJ("right hand", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\DeathandDecay\\DeathandDecayDamage.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // --------------------
            if ( Trig_DW_Burn_Func001Func005Func006Func014C() ) then
                set udg_Temp_Group_1=CreateGroup()
                call GroupAddGroup(udg_DW_Group, udg_Temp_Group_1)
                call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_Temp_Group_1)
                call IssueTargetOrderBJ(udg_Temp_Unit_1, "attackonce", GroupPickRandomUnit(udg_Temp_Group_1))
                call DestroyGroup(udg_Temp_Group_1)
            else
            endif
        else
            set udg_Temp_Real_2=( udg_Temp_Real_2 + 0.10 )
        endif
        call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("time"), GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DW_Group)
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DW_Hash)
        if ( Trig_DW_Burn_Func001Func005Func010C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DW_Burn_Actions takes nothing returns nothing
    call ForGroupBJ(udg_DW_Group, function Trig_DW_Burn_Func001A)
endfunction

//===========================================================================
function InitTrig_DW_Burn takes nothing returns nothing
    set gg_trg_DW_Burn=CreateTrigger()
    call DisableTrigger(gg_trg_DW_Burn)
    call TriggerRegisterTimerEventPeriodic(gg_trg_DW_Burn, 0.10)
    call TriggerAddAction(gg_trg_DW_Burn, function Trig_DW_Burn_Actions)
endfunction

//===========================================================================
// Trigger: DR Initialize
//===========================================================================
function Trig_DR_Initialize_Func080C takes nothing returns boolean
    if ( not ( udg_DR_Reals[13] < udg_DR_Reals[12] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Initialize_Actions takes nothing returns nothing
    // --------------------
    call InitHashtableBJ()
    set udg_DR_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    set bj_forLoopAIndex=1
    set bj_forLoopAIndexEnd=12
    loop
        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
        call SetPlayerAbilityAvailableBJ(false, 'A0LC', ConvertedPlayer(GetForLoopIndexA()))
        set bj_forLoopAIndex=bj_forLoopAIndex + 1
    endloop
    // --------------------
    // Number of lightning effects
    // --------------------
    set udg_DR_Reals[0]=8.00
    // --------------------
    // Lightning initial offset
    // --------------------
    set udg_DR_Reals[1]=350.00
    // --------------------
    // Lightning rotation speed
    // --------------------
    set udg_DR_Reals[2]=10.00
    // --------------------
    // Lightning converging/diverging speed
    // --------------------
    set udg_DR_Reals[3]=10.50
    // --------------------
    // Level 1 evasion chance
    // --------------------
    set udg_DR_Reals[4]=40.00
    // --------------------
    // Lightning damage, base
    // --------------------
    set udg_DR_Reals[5]=5.00
    // --------------------
    // Lightning damage, ability level bonus
    // --------------------
    set udg_DR_Reals[6]=5.00
    // --------------------
    // Spell duration
    // --------------------
    set udg_DR_Reals[7]=10.00
    // --------------------
    // Blinking speed
    // --------------------
    set udg_DR_Reals[8]=6.00
    // --------------------
    // Lightning damage radius
    // --------------------
    set udg_DR_Reals[9]=48.00
    // --------------------
    // Damage intelligence modifier; 1 means 1 point in int gives 1 % boost to spell damage
    // --------------------
    set udg_DR_Reals[10]=1.00
    // --------------------
    // Lightning speed 2
    // --------------------
    set udg_DR_Reals[11]=30.00
    // --------------------
    // Spirit appearance interval, min
    // --------------------
    set udg_DR_Reals[12]=0.25
    // --------------------
    // Spirit appearance interval, max
    // --------------------
    set udg_DR_Reals[13]=0.50
    // --------------------
    // Turn unit collision off when spell is enabled
    // This allows the unit to pass through anything
    // 1 = collision is turned off, other values = collision stays on
    // --------------------
    set udg_DR_Reals[14]=1.00
    // --------------------
    // Max values of the map
    // --------------------
    set udg_DR_Reals[15]=GetRectMinX(GetPlayableMapRect())
    set udg_DR_Reals[16]=GetRectMaxX(GetPlayableMapRect())
    set udg_DR_Reals[17]=GetRectMinY(GetPlayableMapRect())
    set udg_DR_Reals[18]=GetRectMaxY(GetPlayableMapRect())
    // --------------------
    // Offset of moving the unit when out of map area
    // --------------------
    set udg_DR_Reals[19]=16.00
    // --------------------
    if ( Trig_DR_Initialize_Func080C() ) then
        set udg_DR_Reals[13]=udg_DR_Reals[12]
    else
    endif
endfunction

//===========================================================================
function InitTrig_DR_Initialize takes nothing returns nothing
    set gg_trg_DR_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_DR_Initialize, 0.00)
    call TriggerAddAction(gg_trg_DR_Initialize, function Trig_DR_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Distort Reality
//===========================================================================
function Trig_Distort_Reality_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L3' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Distort_Reality_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Real_1=I2R(GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1))
    // --------------------
    set udg_Temp_Real_2=GetRandomDirectionDeg()
    // --------------------
    // Calculate damage
    // --------------------
    set udg_Temp_Real_3=( ( udg_DR_Reals[5] + ( I2R(GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1)) * udg_DR_Reals[6] ) ) * ( 1 + ( I2R(GetHeroStatBJ(bj_HEROSTAT_INT, udg_Temp_Unit_1, true)) / ( 100.00 / udg_DR_Reals[10] ) ) ) )
    // --------------------
    call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("orig_angle"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    // --------------------
    // Create lightning effects
    // --------------------
    set bj_forLoopAIndex=1
    set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
    loop
        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_DR_Reals[1], udg_Temp_Real_2)
        // --------------------
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
        set udg_Temp_Unit_2=GetLastCreatedUnit()
        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_2)
        // --------------------
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Human\\ManaFlare\\ManaFlareBoltImpact.mdl")
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl")
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
        // --------------------
        call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
        // --------------------
        set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
        // --------------------
        call RemoveLocation(udg_Temp_Loc_2)
        set bj_forLoopAIndex=bj_forLoopAIndex + 1
    endloop
    // --------------------
    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("starfall"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    // --------------------
    call SaveRealBJ(0.00, StringHashBJ("transparency"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_DR_Reals[1], StringHashBJ("offset"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_DR_Reals[7], StringHashBJ("timer"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_DR_Reals[0], StringHashBJ("effects"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(udg_Temp_Real_3, StringHashBJ("damage"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    call SaveRealBJ(( udg_DR_Reals[4] / ( udg_DR_Reals[1] / udg_DR_Reals[3] ) ), StringHashBJ("trans_speed"), GetHandleIdBJ(GetTriggerUnit()), udg_DR_Hash)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_DR_Group)
    // --------------------
    call EnableTrigger(gg_trg_DR_Loop)
    // --------------------
    call RemoveLocation(udg_Temp_Loc_1)
endfunction

//===========================================================================
function InitTrig_Distort_Reality takes nothing returns nothing
    set gg_trg_Distort_Reality=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Distort_Reality, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Distort_Reality, Condition(function Trig_Distort_Reality_Conditions))
    call TriggerAddAction(gg_trg_Distort_Reality, function Trig_Distort_Reality_Actions)
endfunction

//===========================================================================
// Trigger: DR Loop
//===========================================================================
function Trig_DR_Loop_Func004Func006Func001C takes nothing returns boolean
    if ( not ( udg_DR_Reals[14] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008Func002C() ) then
        call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_3, udg_Temp_Real_6, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_3, "Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorDamage.mdl")
        call DestroyEffectBJ(GetLastCreatedEffectBJ())
    else
    endif
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004Func011C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_1 - udg_DR_Reals[3] ) < udg_DR_Reals[1] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func004C takes nothing returns boolean
    if ( not ( LoadBooleanBJ(StringHashBJ("phase3"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func008C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_4 - udg_DR_Reals[8] ) < 360.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015Func013Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015Func013A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_DR_Loop_Func004Func006Func005Func004Func015Func013Func002C() ) then
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_3, udg_Temp_Group_1)
    endif
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015Func017C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_Temp_Group_1) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004Func015C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 <= 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func004C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_5 - 0.03 ) > 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func004C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 < udg_DR_Reals[15] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > udg_DR_Reals[16] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 < udg_DR_Reals[17] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005Func007C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 > udg_DR_Reals[18] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func005C takes nothing returns boolean
    if ( not ( RectContainsUnit(GetPlayableMapRect(), udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func018Func008Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func018Func008A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_DR_Loop_Func004Func006Func005Func018Func008Func002C() ) then
        call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_3, udg_Temp_Real_6, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
        call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_3, "Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorDamage.mdl")
        call DestroyEffectBJ(GetLastCreatedEffectBJ())
    else
    endif
endfunction

function Trig_DR_Loop_Func004Func006Func005Func022Func015C takes nothing returns boolean
    if ( not ( udg_DR_Reals[14] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005Func022C takes nothing returns boolean
    if ( not ( ( udg_Temp_Real_1 - udg_DR_Reals[3] ) > 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Real_5 >= udg_DR_Reals[7] ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006Func015C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Group) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Dummy_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Real_5 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func004A takes nothing returns nothing
    // -------------------------
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    set udg_Temp_Real_5=LoadRealBJ(StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    // -------------------------
    if ( Trig_DR_Loop_Func004Func006C() ) then
        // -------------------------
        // Test for phase 1; lightnings converging
        // -------------------------
        if ( Trig_DR_Loop_Func004Func006Func005C() ) then
            set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
            set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            set udg_Temp_Real_3=udg_Temp_Real_2
            set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            set udg_Temp_Real_6=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            // -------------------------
            // This makes the caster blink
            // -------------------------
            call SetUnitVertexColorBJ(udg_Temp_Unit_1, 100, 100, 100, udg_Temp_Real_4)
            // -------------------------
            // Update lightning positions and damage targets
            // -------------------------
            set bj_forLoopAIndex=1
            set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // -------------------------
                set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_1, udg_Temp_Real_2)
                // -------------------------
                call SetUnitPositionLoc(udg_Temp_Unit_2, udg_Temp_Loc_2)
                // -------------------------
                set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_DR_Reals[9], udg_Temp_Loc_2)
                call ForGroupBJ(udg_Temp_Group_1, function Trig_DR_Loop_Func004Func006Func005Func018Func008A)
                call DestroyGroup(udg_Temp_Group_1)
                // -------------------------
                set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
                // -------------------------
                call RemoveLocation(udg_Temp_Loc_2)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
            // -------------------------
            // Checks whether we should progress to next phase or not
            // -------------------------
            if ( Trig_DR_Loop_Func004Func006Func005Func022C() ) then
                call SaveRealBJ(( udg_Temp_Real_1 - udg_DR_Reals[3] ), StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call SaveRealBJ(( udg_Temp_Real_3 + udg_DR_Reals[2] ), StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call SaveRealBJ(( udg_Temp_Real_4 + LoadRealBJ(StringHashBJ("trans_speed"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            else
                // -------------------------
                // Add Evasion to caster
                // -------------------------
                call UnitAddAbilityBJ('A0LC', udg_Temp_Unit_1)
                call SetUnitAbilityLevelSwapped('A0LD', udg_Temp_Unit_1, GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1))
                // -------------------------
                set bj_forLoopAIndex=1
                set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
                loop
                    exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
                    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
                    set bj_forLoopAIndex=bj_forLoopAIndex + 1
                endloop
                // -------------------------
                call SaveRealBJ(( udg_DR_Reals[7] - 0.01 ), StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // Convert current transparency percentage to radians so we can continue from there in the next phase
                call SaveRealBJ(( ( udg_Temp_Real_4 / 90.00 ) * 360.00 ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call SaveRealBJ(GetRandomReal(udg_DR_Reals[12], udg_DR_Reals[13]), StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("starfall"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
                // -------------------------
                if ( Trig_DR_Loop_Func004Func006Func005Func022Func015C() ) then
                    call SetUnitPathing(udg_Temp_Unit_1, false)
                else
                endif
                // -------------------------
                call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
                call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
                call UnitAddAbilityBJ('A0LE', GetLastCreatedUnit())
                call SetUnitAbilityLevelSwapped('A0LE', GetLastCreatedUnit(), GetUnitAbilityLevelSwapped('A0L3', udg_Temp_Unit_1))
                call IssueTargetOrderBJ(GetLastCreatedUnit(), "innerfire", udg_Temp_Unit_1)
            endif
            call RemoveLocation(udg_Temp_Loc_1)
        else
            // -------------------------
            // Phase 2
            // -------------------------
            if ( Trig_DR_Loop_Func004Func006Func005Func004C() ) then
                set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // Calculate new transparency value
                call SetUnitVertexColorBJ(udg_Temp_Unit_1, 100, 100, 100, ( udg_DR_Reals[4] + ( ( ( 90.00 - udg_DR_Reals[4] ) * ( 1 + SinBJ(udg_Temp_Real_4) ) ) / 2.00 ) ))
                if ( Trig_DR_Loop_Func004Func006Func005Func004Func008C() ) then
                    call SaveRealBJ(( udg_Temp_Real_4 + udg_DR_Reals[8] ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                else
                    call SaveRealBJ(0.00, StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                endif
                call SaveRealBJ(( udg_Temp_Real_5 - 0.03 ), StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // -------------------------
                set udg_Temp_Real_5=LoadRealBJ(StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                // -------------------------
                // Create spirit
                // -------------------------
                if ( Trig_DR_Loop_Func004Func006Func005Func004Func015C() ) then
                    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                    set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, GetRandomReal(1024.00, 1536.00), GetRandomDirectionDeg())
                    // -------------------------
                    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, udg_Temp_Real_4)
                    set udg_Temp_Unit_2=GetLastCreatedUnit()
                    // --------------------
                    call UnitAddAbilityBJ('Arav', udg_Temp_Unit_2)
                    call UnitRemoveAbilityBJ('Arav', udg_Temp_Unit_2)
                    // --------------------
                    call SetUnitFlyHeightBJ(udg_Temp_Unit_2, 2000.00, 0.00)
                    // -------------------------
                    set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(600.00, udg_Temp_Loc_1)
                    call ForGroupBJ(udg_Temp_Group_1, function Trig_DR_Loop_Func004Func006Func005Func004Func015Func013A)
                    // -------------------------
                    // Pick a random target for the wisp
                    // -------------------------
                    if ( Trig_DR_Loop_Func004Func006Func005Func004Func015Func017C() ) then
                        set udg_Temp_Unit_3=GroupPickRandomUnit(udg_Temp_Group_1)
                        // -------------------------
                        set udg_Temp_Loc_3=GetUnitLoc(udg_Temp_Unit_3)
                        set udg_Temp_Real_6=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // -------------------------
                        call SetUnitFacingTimed(GetLastCreatedUnit(), AngleBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3), 0)
                        // -------------------------
                        call SaveRealBJ(GetRandomDirectionDeg(), StringHashBJ("angle"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveRealBJ(udg_Temp_Real_6, StringHashBJ("damage"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveUnitHandleBJ(udg_Temp_Unit_3, StringHashBJ("target"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveUnitHandleBJ(udg_Temp_Unit_1, StringHashBJ("caster"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        call SaveRealBJ(DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3), StringHashBJ("distance"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                        // -------------------------
                        call RemoveLocation(udg_Temp_Loc_3)
                    else
                    endif
                    call DestroyGroup(udg_Temp_Group_1)
                    // -------------------------
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\ZigguratFrostMissile\\ZigguratFrostMissile.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\FaerieDragonMissile\\FaerieDragonMissile.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect3"), GetHandleIdBJ(GetLastCreatedUnit()), udg_DR_Hash)
                    // -------------------------
                    call GroupAddUnitSimple(GetLastCreatedUnit(), udg_DR_Dummy_Group)
                    // -------------------------
                    call SaveRealBJ(GetRandomReal(0.09, 0.27), StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    // -------------------------
                    call RemoveLocation(udg_Temp_Loc_1)
                    call RemoveLocation(udg_Temp_Loc_2)
                else
                    call SaveRealBJ(( udg_Temp_Real_5 - 0.03 ), StringHashBJ("dmg_timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                endif
            else
                // -------------------------
                // Checks whether we should progres to phase 3
                // -------------------------
                if ( Trig_DR_Loop_Func004Func006Func005Func004Func004C() ) then
                    call SaveBooleanBJ(true, StringHashBJ("phase3"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(1.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(udg_DR_Reals[0], StringHashBJ("effects"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(( ( udg_Temp_Real_4 / 360.00 ) * 90.00 ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SaveRealBJ(( LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) / ( udg_DR_Reals[1] / udg_DR_Reals[3] ) ), StringHashBJ("trans_speed"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    // --------------------
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\NightElf\\Starfall\\StarfallCaster.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("starfall"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    // --------------------
                    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                    set bj_forLoopAIndex=1
                    set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
                    loop
                        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, 0.00, udg_Temp_Real_2)
                        // --------------------
                        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
                        set udg_Temp_Unit_2=GetLastCreatedUnit()
                        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_2)
                        // --------------------
                        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Human\\ManaFlare\\ManaFlareBoltImpact.mdl")
                        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Other\\Monsoon\\MonsoonBoltTarget.mdl")
                        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // --------------------
                        call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // --------------------
                        set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
                        // --------------------
                        call RemoveLocation(udg_Temp_Loc_2)
                        set bj_forLoopAIndex=bj_forLoopAIndex + 1
                    endloop
                    call RemoveLocation(udg_Temp_Loc_1)
                else
                    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                    set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    set udg_Temp_Real_3=udg_Temp_Real_2
                    set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    set udg_Temp_Real_6=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    call SetUnitVertexColorBJ(udg_Temp_Unit_1, 100, 100, 100, udg_Temp_Real_4)
                    set bj_forLoopAIndex=1
                    set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
                    loop
                        exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                        set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ(( "dummy" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        // -------------------------
                        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_1, udg_Temp_Real_2)
                        // -------------------------
                        call SetUnitPositionLoc(udg_Temp_Unit_2, udg_Temp_Loc_2)
                        // -------------------------
                        set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_DR_Reals[9], udg_Temp_Loc_2)
                        call ForGroupBJ(udg_Temp_Group_1, function Trig_DR_Loop_Func004Func006Func005Func004Func004Func007Func008A)
                        call DestroyGroup(udg_Temp_Group_1)
                        // -------------------------
                        set udg_Temp_Real_2=( udg_Temp_Real_2 + ( 360.00 / udg_DR_Reals[0] ) )
                        // -------------------------
                        call RemoveLocation(udg_Temp_Loc_2)
                        set bj_forLoopAIndex=bj_forLoopAIndex + 1
                    endloop
                    // -------------------------
                    // Checks whether we should progress to ending the spell
                    // -------------------------
                    if ( Trig_DR_Loop_Func004Func006Func005Func004Func004Func011C() ) then
                        call SaveRealBJ(( udg_Temp_Real_1 + udg_DR_Reals[3] ), StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        call SaveRealBJ(( udg_Temp_Real_3 - udg_DR_Reals[2] ), StringHashBJ("orig_angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                        call SaveRealBJ(( udg_Temp_Real_4 - LoadRealBJ(StringHashBJ("trans_speed"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash) ), StringHashBJ("transparency"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    else
                        call SaveRealBJ(- 1.00, StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
                    endif
                endif
            endif
            if ( Trig_DR_Loop_Func004Func006Func005Func005C() ) then
            else
                set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
                set udg_Temp_Real_1=GetLocationX(udg_Temp_Loc_1)
                set udg_Temp_Real_2=GetLocationY(udg_Temp_Loc_1)
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func004C() ) then
                    call SetUnitX(udg_Temp_Unit_1, udg_DR_Reals[15] + udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func005C() ) then
                    call SetUnitX(udg_Temp_Unit_1, udg_DR_Reals[16] - udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func006C() ) then
                    call SetUnitY(udg_Temp_Unit_1, udg_DR_Reals[17] + udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                if ( Trig_DR_Loop_Func004Func006Func005Func005Func007C() ) then
                    call SetUnitY(udg_Temp_Unit_1, udg_DR_Reals[18] - udg_DR_Reals[19])
                    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
                else
                endif
                call RemoveLocation(udg_Temp_Loc_1)
            endif
        endif
    else
        if ( Trig_DR_Loop_Func004Func006Func001C() ) then
            call SetUnitPathing(udg_Temp_Unit_1, true)
        else
        endif
        call UnitRemoveAbilityBJ('A0LC', udg_Temp_Unit_1)
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DR_Group)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("starfall"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        set bj_forLoopAIndex=1
        set bj_forLoopAIndexEnd=R2I(udg_DR_Reals[0])
        loop
            exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(GetForLoopIndexA()) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ(( "effect" + I2S(( R2I(udg_DR_Reals[0]) + GetForLoopIndexA() )) )), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
            set bj_forLoopAIndex=bj_forLoopAIndex + 1
        endloop
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        // -------------------------
        if ( Trig_DR_Loop_Func004Func006Func015C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DR_Loop_Func008Func006Func009C takes nothing returns boolean
    if ( not ( GetUnitFlyHeight(udg_Temp_Unit_1) > 50.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008Func006Func010C takes nothing returns boolean
    if ( not ( GetUnitFlyHeight(udg_Temp_Unit_1) < 50.00 ) ) then
        return false
    endif
    if ( not ( DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3) <= 48.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008Func006Func024C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Group) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_DR_Dummy_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008Func006C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 < 2000.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_DR_Loop_Func008A takes nothing returns nothing
    // -------------------------
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("distance"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
    // -------------------------
    if ( Trig_DR_Loop_Func008Func006C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
        // -------------------------
        set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_1, udg_DR_Reals[11], AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2))
        // -------------------------
        call SetUnitPositionLoc(udg_Temp_Unit_1, udg_Temp_Loc_3)
        // -------------------------
        if ( Trig_DR_Loop_Func008Func006Func009C() ) then
            call SetUnitFlyHeightBJ(udg_Temp_Unit_1, ( GetUnitFlyHeight(udg_Temp_Unit_1) * 0.90 ), 0.00)
        else
        endif
        if ( Trig_DR_Loop_Func008Func006Func010C() ) then
            set udg_Temp_Unit_3=LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
            // -------------------------
            call UnitDamageTargetBJ(udg_Temp_Unit_3, udg_Temp_Unit_2, udg_Temp_Real_3, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_COLD)
            // This makes the unit to be removed from the group during the next loop
            call SaveRealBJ(10000.00, StringHashBJ("distance"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        else
            call SaveRealBJ(DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3), StringHashBJ("distance"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        endif
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        call RemoveLocation(udg_Temp_Loc_3)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_DR_Dummy_Group)
        // -------------------------
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', udg_Temp_Unit_1)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash))
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_DR_Hash)
        // -------------------------
        if ( Trig_DR_Loop_Func008Func006Func024C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_DR_Loop_Actions takes nothing returns nothing
    // -------------------------
    // The caster loop
    // -------------------------
    call ForGroupBJ(udg_DR_Group, function Trig_DR_Loop_Func004A)
    // -------------------------
    // The dummy loop
    // -------------------------
    call ForGroupBJ(udg_DR_Dummy_Group, function Trig_DR_Loop_Func008A)
endfunction

//===========================================================================
function InitTrig_DR_Loop takes nothing returns nothing
    set gg_trg_DR_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_DR_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_DR_Loop, 0.03)
    call TriggerAddAction(gg_trg_DR_Loop, function Trig_DR_Loop_Actions)
endfunction

//===========================================================================
// Trigger: FH Init Hash
//===========================================================================
function Trig_FH_Init_Hash_Func037002002 takes nothing returns boolean
    return ( GetUnitTypeId(GetFilterUnit()) == udg_FH_Unit_Type )
endfunction

function Trig_FH_Init_Hash_Func038A takes nothing returns nothing
    call SetUnitAbilityLevelSwapped('A0LF', GetEnumUnit(), GetUnitLevel(GetEnumUnit()))
endfunction

function Trig_FH_Init_Hash_Actions takes nothing returns nothing
    call InitHashtableBJ()
    set udg_FH_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // --------------------
    // Charge speed, initial
    // --------------------
    set udg_FH_Reals[0]=8.00
    // --------------------
    // Charge speed, max
    // --------------------
    set udg_FH_Reals[1]=22.00
    // --------------------
    // Charge acceleration
    // --------------------
    set udg_FH_Reals[2]=1.10
    // --------------------
    // Charge knockback radius
    // --------------------
    set udg_FH_Reals[3]=256.00
    // --------------------
    // Charge final knockback radius
    // --------------------
    set udg_FH_Reals[4]=400.00
    // --------------------
    // Angle of charge knockback
    // --------------------
    set udg_FH_Reals[5]=45.00
    // --------------------
    // Freeze time
    // --------------------
    set udg_FH_Reals[6]=3.00
    // --------------------
    // Lich King unit type
    // --------------------
    set udg_FH_Unit_Type='H0LK'
    // --------------------
    set udg_Temp_Group_1=GetUnitsInRectMatching(GetPlayableMapRect(), Condition(function Trig_FH_Init_Hash_Func037002002))
    call ForGroupBJ(udg_Temp_Group_1, function Trig_FH_Init_Hash_Func038A)
    call DestroyGroup(udg_Temp_Group_1)
endfunction

//===========================================================================
function InitTrig_FH_Init_Hash takes nothing returns nothing
    set gg_trg_FH_Init_Hash=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_FH_Init_Hash, 0.00)
    call TriggerAddAction(gg_trg_FH_Init_Hash, function Trig_FH_Init_Hash_Actions)
endfunction

//===========================================================================
// Trigger: FH Increase Level
//===========================================================================
function Trig_FH_Increase_Level_Conditions takes nothing returns boolean
    if ( not ( GetUnitTypeId(GetTriggerUnit()) == udg_FH_Unit_Type ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Increase_Level_Actions takes nothing returns nothing
    call SetUnitAbilityLevelSwapped('A0LF', GetTriggerUnit(), GetUnitLevel(GetTriggerUnit()))
endfunction

//===========================================================================
function InitTrig_FH_Increase_Level takes nothing returns nothing
    set gg_trg_FH_Increase_Level=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_FH_Increase_Level, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddCondition(gg_trg_FH_Increase_Level, Condition(function Trig_FH_Increase_Level_Conditions))
    call TriggerAddAction(gg_trg_FH_Increase_Level, function Trig_FH_Increase_Level_Actions)
endfunction

//===========================================================================
// Trigger: Frostmournes Hunger
//===========================================================================
function Trig_Frostmournes_Hunger_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0LF' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Frostmournes_Hunger_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Unit_2=GetSpellTargetUnit()
    // -------------------------
    call AddSpecialEffectTargetUnitBJ("left foot", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("left hand", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("right foot", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect3"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("right hand", udg_Temp_Unit_1, "Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect4"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\Orc\\Shockwave\\ShockwaveMissile.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect5"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    // -------------------------
    // The target that gets pwned
    // -------------------------
    call SaveRealBJ(udg_FH_Reals[0], StringHashBJ("speed"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ("target"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
    // -------------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Charge_Group)
    // -------------------------
    call PauseUnitBJ(true, udg_Temp_Unit_1)
    // -------------------------
    call EnableTrigger(gg_trg_FH_Loop)
    call EnableTrigger(gg_trg_FH_Knockback)
endfunction

//===========================================================================
function InitTrig_Frostmournes_Hunger takes nothing returns nothing
    set gg_trg_Frostmournes_Hunger=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Frostmournes_Hunger, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Frostmournes_Hunger, Condition(function Trig_Frostmournes_Hunger_Conditions))
    call TriggerAddAction(gg_trg_Frostmournes_Hunger, function Trig_Frostmournes_Hunger_Actions)
endfunction

//===========================================================================
// Trigger: FH Loop
//===========================================================================
function Trig_FH_Loop_Func001Func003Func018C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Charge_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func029C takes nothing returns boolean
    if ( not ( udg_Temp_Real_3 < ( udg_FH_Reals[1] / udg_FH_Reals[2] ) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003Func002Func011Func013C takes nothing returns boolean
    if ( not ( CosBJ(( ( udg_Temp_Real_3 - 45.00 ) - AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_4) )) > CosBJ(45.00) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003Func002Func011C takes nothing returns boolean
    if ( not ( CosBJ(( ( udg_Temp_Real_3 + 45.00 ) - AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_4) )) > CosBJ(45.00) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( udg_Temp_Unit_3 != udg_Temp_Unit_2 ) ) then
        return false
    endif
    if ( not ( IsUnitType(udg_Temp_Unit_3, UNIT_TYPE_STRUCTURE) == false ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_FH_Loop_Group_2) == false ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_FH_Knockback_Group) == false ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func003A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_FH_Loop_Func001Func003Func033Func003Func002C() ) then
        set udg_Temp_Loc_4=GetUnitLoc(udg_Temp_Unit_3)
        // -------------------------
        // Picks units that are on front left of the caster
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func033Func003Func002Func011C() ) then
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Spells\\Other\\Tornado\\Tornado_Target.mdl")
            // -------------------------
            call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveRealBJ(1000.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveRealBJ(( udg_Temp_Real_2 + udg_FH_Reals[5] ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // -------------------------
            call GroupAddUnitSimple(udg_Temp_Unit_3, udg_FH_Knockback_Group)
        else
            // -------------------------
            // Picks units that are on front right of the caster
            // -------------------------
            if ( Trig_FH_Loop_Func001Func003Func033Func003Func002Func011Func013C() ) then
                call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
                call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Spells\\Other\\Tornado\\Tornado_Target.mdl")
                // -------------------------
                call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                call SaveRealBJ(1000.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                call SaveRealBJ(( udg_Temp_Real_2 - udg_FH_Reals[5] ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
                // -------------------------
                call GroupAddUnitSimple(udg_Temp_Unit_3, udg_FH_Knockback_Group)
            else
            endif
        endif
        call RemoveLocation(udg_Temp_Loc_4)
    else
    endif
endfunction

function Trig_FH_Loop_Func001Func003Func033Func011Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( udg_Temp_Unit_3 != udg_Temp_Unit_2 ) ) then
        return false
    endif
    if ( not ( IsUnitType(udg_Temp_Unit_3, UNIT_TYPE_STRUCTURE) == false ) ) then
        return false
    endif
    if ( not ( IsUnitEnemy(udg_Temp_Unit_3, GetOwningPlayer(udg_Temp_Unit_1)) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003Func033Func011A takes nothing returns nothing
    set udg_Temp_Unit_3=GetEnumUnit()
    if ( Trig_FH_Loop_Func001Func003Func033Func011Func002C() ) then
        set udg_Temp_Loc_4=GetUnitLoc(udg_Temp_Unit_3)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Spells\\Other\\Tornado\\Tornado_Target.mdl")
        // -------------------------
        call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(1000.00, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_4), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // -------------------------
        call GroupAddUnitSimple(udg_Temp_Unit_3, udg_FH_Knockback_Group)
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_4)
    else
    endif
endfunction

function Trig_FH_Loop_Func001Func003Func033C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 192.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( LoadBooleanBJ(StringHashBJ("boolean"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash) != true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Loop_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    if ( Trig_FH_Loop_Func001Func003C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
        // -------------------------
        set udg_Temp_Real_1=DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        set udg_Temp_Real_2=AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_3, udg_Temp_Real_2)
        // -------------------------
        // Set new speed
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func029C() ) then
            call SaveRealBJ(( udg_Temp_Real_3 * udg_FH_Reals[2] ), StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        else
            call SaveRealBJ(udg_FH_Reals[1], StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        endif
        // -------------------------
        // Have we not arrived at the target
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func033C() ) then
            set udg_Temp_Real_3=GetUnitFacing(udg_Temp_Unit_1)
            set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_FH_Reals[3], udg_Temp_Loc_3)
            call ForGroupBJ(udg_Temp_Group_1, function Trig_FH_Loop_Func001Func003Func033Func003A)
            // -------------------------
            call EnableTrigger(gg_trg_FH_Knockback)
            // -------------------------
            call DestroyGroup(udg_Temp_Group_1)
        else
            call SaveBooleanBJ(true, StringHashBJ("boolean"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // -------------------------
            set udg_Temp_Group_1=GetUnitsInRangeOfLocAll(udg_FH_Reals[4], udg_Temp_Loc_3)
            call ForGroupBJ(udg_Temp_Group_1, function Trig_FH_Loop_Func001Func003Func033Func011A)
            call EnableTrigger(gg_trg_FH_Knockback)
            call DestroyGroup(udg_Temp_Group_1)
        endif
        // -------------------------
        set udg_Temp_Real_3=GetLocationX(udg_Temp_Loc_3)
        set udg_Temp_Real_4=GetLocationY(udg_Temp_Loc_3)
        // -------------------------
        call SetUnitX(udg_Temp_Unit_1, udg_Temp_Real_3)
        call SetUnitY(udg_Temp_Unit_1, udg_Temp_Real_4)
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        call RemoveLocation(udg_Temp_Loc_3)
    else
        call SaveBooleanBJ(false, StringHashBJ("boolean"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(udg_FH_Reals[0], StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect4"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect5"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Charge_Group)
        call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Group)
        // -------------------------
        call EnableTrigger(gg_trg_FH_Attack)
        // -------------------------
        call PauseUnitBJ(false, udg_Temp_Unit_1)
        call IssueTargetOrderBJ(udg_Temp_Unit_1, "attack", udg_Temp_Unit_2)
        // -------------------------
        if ( Trig_FH_Loop_Func001Func003Func018C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_FH_Loop_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Charge_Group, function Trig_FH_Loop_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Loop takes nothing returns nothing
    set gg_trg_FH_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Loop, 0.03)
    call TriggerAddAction(gg_trg_FH_Loop, function Trig_FH_Loop_Actions)
endfunction

//===========================================================================
// Trigger: FH Knockback
//===========================================================================
function Trig_FH_Knockback_Func001Func006Func006C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006Func008C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Knockback_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006Func024C takes nothing returns boolean
    if ( not ( RAbsBJ(( udg_Temp_Real_1 - udg_Temp_Real_3 )) < 6.00 ) ) then
        return false
    endif
    if ( not ( RAbsBJ(( udg_Temp_Real_2 - udg_Temp_Real_4 )) < 6.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006Func028C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001Func006C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( udg_Temp_Real_3 >= 2.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Knockback_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // -------------------------
    if ( Trig_FH_Knockback_Func001Func006C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Real_4=( 30.00 * Pow(0.90, udg_Temp_Real_1) )
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_4, udg_Temp_Real_2)
        // -------------------------
        call SaveRealBJ(udg_Temp_Real_4, StringHashBJ("offset"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        call SaveRealBJ(( udg_Temp_Real_1 + 1 ), StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // -------------------------
        // Pathability check
        // -------------------------
        call CreateItemLoc('ratf', udg_Temp_Loc_2)
        set udg_Temp_Loc_3=GetItemLoc(GetLastCreatedItem())
        set udg_Temp_Real_1=GetLocationX(udg_Temp_Loc_2)
        set udg_Temp_Real_2=GetLocationY(udg_Temp_Loc_2)
        set udg_Temp_Real_3=GetLocationX(udg_Temp_Loc_3)
        set udg_Temp_Real_4=GetLocationY(udg_Temp_Loc_3)
        if ( Trig_FH_Knockback_Func001Func006Func024C() ) then
            call SetUnitX(udg_Temp_Unit_1, udg_Temp_Real_3)
            call SetUnitY(udg_Temp_Unit_1, udg_Temp_Real_4)
        else
        endif
        call RemoveItem(GetLastCreatedItem())
        // -------------------------
        set udg_Temp_Integer_1=GetRandomInt(1, 4)
        if ( Trig_FH_Knockback_Func001Func006Func028C() ) then
            call SetUnitFacingTimed(udg_Temp_Unit_1, ( GetUnitFacing(udg_Temp_Unit_1) - 180.00 ), 0.00)
        else
        endif
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        call RemoveLocation(udg_Temp_Loc_3)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Knockback_Group)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("eff1"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        // -------------------------
        if ( Trig_FH_Knockback_Func001Func006Func006C() ) then
            call PauseUnitBJ(true, udg_Temp_Unit_1)
            call SetUnitTimeScalePercent(udg_Temp_Unit_1, 0.00)
            // -------------------------
            call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl")
            // -------------------------
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            call SaveRealBJ(udg_FH_Reals[6], StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // -------------------------
            call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_2)
            // -------------------------
            call EnableTrigger(gg_trg_FH_Freeze)
        else
            call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        endif
        // -------------------------
        if ( Trig_FH_Knockback_Func001Func006Func008C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_FH_Knockback_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Knockback_Group, function Trig_FH_Knockback_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Knockback takes nothing returns nothing
    set gg_trg_FH_Knockback=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Knockback)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Knockback, 0.03)
    call TriggerAddAction(gg_trg_FH_Knockback, function Trig_FH_Knockback_Actions)
endfunction

//===========================================================================
// Trigger: FH Freeze
//===========================================================================
function Trig_FH_Freeze_Func001Func004Func011C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Loop_Group_2) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Freeze_Func001Func004C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Freeze_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // --------------------
    if ( Trig_FH_Freeze_Func001Func004C() ) then
        call SaveRealBJ(( udg_Temp_Real_1 - 0.25 ), StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_2)
        // --------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash))
        // --------------------
        call PauseUnitBJ(false, udg_Temp_Unit_1)
        call SetUnitTimeScalePercent(udg_Temp_Unit_1, 100.00)
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        // --------------------
        if ( Trig_FH_Freeze_Func001Func004Func011C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_FH_Freeze_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Loop_Group_2, function Trig_FH_Freeze_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Freeze takes nothing returns nothing
    set gg_trg_FH_Freeze=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Freeze)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Freeze, 0.25)
    call TriggerAddAction(gg_trg_FH_Freeze, function Trig_FH_Freeze_Actions)
endfunction

//===========================================================================
// Trigger: FH Attack
//===========================================================================
function Trig_FH_Attack_Conditions takes nothing returns boolean
    if ( not ( IsUnitInGroup(GetAttacker(), udg_FH_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func003C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func010C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 < 10 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Integer_1 < GetUnitLevel(udg_Temp_Unit_1) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func024C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 < 10 ) ) then
        return false
    endif
    if ( not ( udg_Temp_Integer_1 < GetUnitLevel(udg_Temp_Unit_1) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func034C takes nothing returns boolean
    if ( not ( IsUnitInGroup(udg_Temp_Unit_1, udg_FH_Loop_Group_1) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func035C takes nothing returns boolean
    if ( not ( IsUnitInGroup(udg_Temp_Unit_2, udg_FH_Loop_Group_1) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005Func036C takes nothing returns boolean
    if ( not ( IsTriggerEnabled(gg_trg_FH_Pick_Units) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Func005C takes nothing returns boolean
    if ( not ( GetAttackedUnitBJ() == LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash) ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Attack_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetAttacker()
    // --------------------
    // Check if the attacked unit is the original spell target
    // --------------------
    if ( Trig_FH_Attack_Func005C() ) then
        set udg_Temp_Unit_2=GetTriggerUnit()
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        // --------------------
        set udg_Temp_Integer_1=LoadIntegerBJ(StringHashBJ("buff_lvl"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash)
        // --------------------
        // Check/increase spell level for caster
        // --------------------
        if ( Trig_FH_Attack_Func005Func010C() ) then
            set udg_Temp_Integer_1=( udg_Temp_Integer_1 + 1 )
        else
        endif
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
        call UnitAddAbilityBJ('A0L5', GetLastCreatedUnit())
        call SetUnitAbilityLevelSwapped('A0L5', GetLastCreatedUnit(), udg_Temp_Integer_1)
        call IssueTargetOrderBJ(GetLastCreatedUnit(), "cripple", udg_Temp_Unit_1)
        // --------------------
        call SaveIntegerBJ(4, StringHashBJ("timer"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash)
        call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("buff_lvl"), GetHandleIdBJ(GetAttacker()), udg_FH_Hash)
        // --------------------
        set udg_Temp_Integer_1=LoadIntegerBJ(StringHashBJ("buff_lvl"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
        // --------------------
        // Check/increase spell level for target
        // --------------------
        if ( Trig_FH_Attack_Func005Func024C() ) then
            set udg_Temp_Integer_1=( udg_Temp_Integer_1 + 1 )
        else
        endif
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
        call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
        call UnitAddAbilityBJ('A0LA', GetLastCreatedUnit())
        call SetUnitAbilityLevelSwapped('A0LA', GetLastCreatedUnit(), udg_Temp_Integer_1)
        call IssueTargetOrderBJ(GetLastCreatedUnit(), "cripple", udg_Temp_Unit_2)
        // --------------------
        call SaveIntegerBJ(4, StringHashBJ("timer"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
        call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("buff_lvl"), GetHandleIdBJ(GetTriggerUnit()), udg_FH_Hash)
        // --------------------
        if ( Trig_FH_Attack_Func005Func034C() ) then
            call GroupAddUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_1)
        else
        endif
        if ( Trig_FH_Attack_Func005Func035C() ) then
            call GroupAddUnitSimple(udg_Temp_Unit_2, udg_FH_Loop_Group_1)
        else
        endif
        if ( Trig_FH_Attack_Func005Func036C() ) then
            call EnableTrigger(gg_trg_FH_Pick_Units)
        else
        endif
        // --------------------
        call RemoveLocation(udg_Temp_Loc_1)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Group)
        if ( Trig_FH_Attack_Func005Func003C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

//===========================================================================
function InitTrig_FH_Attack takes nothing returns nothing
    set gg_trg_FH_Attack=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Attack)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_FH_Attack, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddCondition(gg_trg_FH_Attack, Condition(function Trig_FH_Attack_Conditions))
    call TriggerAddAction(gg_trg_FH_Attack, function Trig_FH_Attack_Actions)
endfunction

//===========================================================================
// Trigger: FH Pick Units
//===========================================================================
function Trig_FH_Pick_Units_Func001Func008Func005Func008Func001C takes nothing returns boolean
    if ( ( UnitHasBuffBJ(udg_Temp_Unit_1, 'B0L2') == true ) ) then
        return true
    endif
    if ( ( HaveSavedValue(StringHashBJ("unit"), bj_HASHTABLE_HANDLE, GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash) == true ) ) then
        return true
    endif
    return false
endfunction

function Trig_FH_Pick_Units_Func001Func008Func005Func008C takes nothing returns boolean
    if ( not Trig_FH_Pick_Units_Func001Func008Func005Func008Func001C() ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001Func008Func005Func019C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_FH_Loop_Group_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001Func008Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 > 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001Func008C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_2 > 0 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_FH_Pick_Units_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Integer_2=LoadIntegerBJ(StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // --------------------
    set udg_Temp_Integer_2=( udg_Temp_Integer_2 - 1 )
    // --------------------
    call SaveIntegerBJ(udg_Temp_Integer_2, StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
    // --------------------
    if ( Trig_FH_Pick_Units_Func001Func008C() ) then
    else
        set udg_Temp_Integer_1=LoadIntegerBJ(StringHashBJ("buff_lvl"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
        set udg_Temp_Integer_1=( udg_Temp_Integer_1 - 1 )
        if ( Trig_FH_Pick_Units_Func001Func008Func005C() ) then
            set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
            // --------------------
            call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
            call UnitApplyTimedLifeBJ(1.00, 'BTLF', GetLastCreatedUnit())
            // --------------------
            // Boost caster, nerf target
            // --------------------
            if ( Trig_FH_Pick_Units_Func001Func008Func005Func008C() ) then
                call UnitAddAbilityBJ('A0L5', GetLastCreatedUnit())
                call SetUnitAbilityLevelSwapped('A0L5', GetLastCreatedUnit(), udg_Temp_Integer_1)
            else
                call UnitAddAbilityBJ('A0LA', GetLastCreatedUnit())
                call SetUnitAbilityLevelSwapped('A0LA', GetLastCreatedUnit(), udg_Temp_Integer_1)
            endif
            // --------------------
            call IssueTargetOrderBJ(GetLastCreatedUnit(), "cripple", GetEnumUnit())
            // --------------------
            call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("buff_lvl"), GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // --------------------
            call RemoveLocation(udg_Temp_Loc_1)
        else
            call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_FH_Loop_Group_1)
            // --------------------
            call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_FH_Hash)
            // --------------------
            if ( Trig_FH_Pick_Units_Func001Func008Func005Func019C() ) then
                call DisableTrigger(GetTriggeringTrigger())
            else
            endif
        endif
    endif
endfunction

function Trig_FH_Pick_Units_Actions takes nothing returns nothing
    call ForGroupBJ(udg_FH_Loop_Group_1, function Trig_FH_Pick_Units_Func001A)
endfunction

//===========================================================================
function InitTrig_FH_Pick_Units takes nothing returns nothing
    set gg_trg_FH_Pick_Units=CreateTrigger()
    call DisableTrigger(gg_trg_FH_Pick_Units)
    call TriggerRegisterTimerEventPeriodic(gg_trg_FH_Pick_Units, 1.00)
    call TriggerAddAction(gg_trg_FH_Pick_Units, function Trig_FH_Pick_Units_Actions)
endfunction

//===========================================================================
// Trigger: MI Initialize
//===========================================================================
function Trig_MI_Initialize_Actions takes nothing returns nothing
    call InitHashtableBJ()
    set udg_MI_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // Base duration, hero
    // --------------------
    set udg_MI_Reals[0]=3.00
    // --------------------
    // Ability level bonus duration, hero
    // --------------------
    set udg_MI_Reals[1]=3.00
    // --------------------
    // Base duration, unit
    // --------------------
    set udg_MI_Reals[2]=5.00
    // --------------------
    // Ability level bonus duration, unit
    // --------------------
    set udg_MI_Reals[3]=5.00
    // --------------------
    // Base damage / heal per second
    // --------------------
    set udg_MI_Reals[4]=7.00
    // --------------------
    // Ability level bonus damage / heal per second
    // --------------------
    set udg_MI_Reals[5]=3.00
    // --------------------
    // Create units when target dies, 1 = yes, others = no
    // --------------------
    set udg_MI_Reals[6]=1.00
    // --------------------
    // Max distance between target and caster
    // --------------------
    set udg_MI_Reals[7]=1000.00
    // --------------------
    // Health/mana ratio, returns mana also. 0 = no mana returned
    // --------------------
    set udg_MI_Reals[8]=0.25
    // --------------------
    // Lightning type
    // --------------------
    set udg_MI_Lightning="DRAB"
    // --------------------
    // Unit type to create when target dies
    // --------------------
    set udg_MI_Unit_Type='uske'
    // --------------------
    // --------------------
    // Don't touch these
    set udg_MI_Reals[4]=( udg_MI_Reals[4] * 0.03 )
    set udg_MI_Reals[5]=( udg_MI_Reals[5] * 0.03 )
endfunction

//===========================================================================
function InitTrig_MI_Initialize takes nothing returns nothing
    set gg_trg_MI_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_MI_Initialize, 0.00)
    call TriggerAddAction(gg_trg_MI_Initialize, function Trig_MI_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Mens Imperium
//===========================================================================
function Trig_Mens_Imperium_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L8' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func008Func002C takes nothing returns boolean
    if ( not ( IsUnitType(udg_Temp_Unit_3, UNIT_TYPE_HERO) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func008Func003C takes nothing returns boolean
    if ( not ( udg_MI_Reals[6] == 1.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func008C takes nothing returns boolean
    if ( not ( udg_Temp_Unit_3 != null ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func016C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_MI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Func031C takes nothing returns boolean
    if ( not ( IsUnitType(udg_Temp_Unit_2, UNIT_TYPE_HERO) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Mens_Imperium_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Unit_2=GetSpellTargetUnit()
    // --------------------
    // Clear stuff from previuos cast
    // Just a precaution if someone messes up with cooldowns
    // --------------------
    set udg_Temp_Unit_3=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    if ( Trig_Mens_Imperium_Func008C() ) then
        if ( Trig_Mens_Imperium_Func008Func002C() ) then
            call SetUnitOwner(udg_Temp_Unit_3, ConvertedPlayer(LoadIntegerBJ(StringHashBJ("owner"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)), true)
        else
        endif
        if ( Trig_Mens_Imperium_Func008Func003C() ) then
            set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_3)
            set bj_forLoopAIndex=1
            set bj_forLoopAIndexEnd=LoadIntegerBJ(StringHashBJ("level"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                call CreateNUnitsAtLoc(1, udg_MI_Unit_Type, GetOwningPlayer(udg_Temp_Unit_1), udg_Temp_Loc_2, GetRandomDirectionDeg())
                call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl")
                call UnitApplyTimedLifeBJ(30.00, 'BUan', GetLastCreatedUnit())
                call IssueTargetOrderBJ(GetLastCreatedUnit(), "smart", udg_Temp_Unit_1)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
            call RemoveLocation(udg_Temp_Loc_2)
        else
        endif
    else
    endif
    call DestroyLightningBJ(LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect4"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash))
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_MI_Group)
    if ( Trig_Mens_Imperium_Func016C() ) then
        call DisableTrigger(gg_trg_MI_Loop)
    else
    endif
    // ------------------------------------------------------------
    // ------------------------------------------------------------
    // THE REAL SPELL BEGINS HERE
    // ------------------------------------------------------------
    // ------------------------------------------------------------
    // --------------------
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
    // --------------------
    set udg_Temp_Integer_1=GetUnitAbilityLevelSwapped('A0L8', udg_Temp_Unit_1)
    // --------------------
    set udg_Temp_Lightning_1=AddLightningEx(udg_MI_Lightning, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 60, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 60)
    call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 1.00, 1, 0.30)
    // --------------------
    if ( Trig_Mens_Imperium_Func031C() ) then
        set udg_Temp_Real_1=( udg_MI_Reals[0] + ( udg_MI_Reals[1] * I2R(udg_Temp_Integer_1) ) )
    else
        set udg_Temp_Real_1=( udg_MI_Reals[2] + ( udg_MI_Reals[3] * I2R(udg_Temp_Integer_1) ) )
        call SaveIntegerBJ(GetConvertedPlayerId(GetOwningPlayer(udg_Temp_Unit_2)), StringHashBJ("owner"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
        call SetUnitOwner(udg_Temp_Unit_2, GetOwningPlayer(udg_Temp_Unit_1), true)
    endif
    // --------------------
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_1, "Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_2, "Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_1, "Abilities\\Spells\\NightElf\\Rejuvenation\\RejuvenationTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect3"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_2, "Abilities\\Spells\\NightElf\\Rejuvenation\\RejuvenationTarget.mdl")
    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect4"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    // --------------------
    call SaveRealBJ(0.30, StringHashBJ("alpha"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("timer"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveRealBJ(1.00, StringHashBJ("effect_timer"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("level"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ("target"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveLightningHandleBJ(udg_Temp_Lightning_1, StringHashBJ("lightning"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    call SaveRealBJ(( udg_MI_Reals[4] + ( udg_MI_Reals[5] + I2R(udg_Temp_Integer_1) ) ), StringHashBJ("damage"), GetHandleIdBJ(GetTriggerUnit()), udg_MI_Hash)
    // --------------------
    call RemoveLocation(udg_Temp_Loc_1)
    call RemoveLocation(udg_Temp_Loc_2)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_MI_Group)
    call EnableTrigger(gg_trg_MI_Loop)
endfunction

//===========================================================================
function InitTrig_Mens_Imperium takes nothing returns nothing
    set gg_trg_Mens_Imperium=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Mens_Imperium, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Mens_Imperium, Condition(function Trig_Mens_Imperium_Conditions))
    call TriggerAddAction(gg_trg_Mens_Imperium, function Trig_Mens_Imperium_Actions)
endfunction

//===========================================================================
// Trigger: MI Loop
//===========================================================================
function Trig_MI_Loop_Func001Func010Func001C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( IsUnitType(udg_Temp_Unit_2, UNIT_TYPE_HERO) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func002C takes nothing returns boolean
    if ( not ( udg_MI_Reals[6] == 1.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func008C takes nothing returns boolean
    if ( not ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_2) >= ( udg_Temp_Real_2 * udg_MI_Reals[8] ) ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func010C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.30 ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func011C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 < 0.99 ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016Func012C takes nothing returns boolean
    if ( not ( udg_Temp_Real_4 >= 1.50 ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func016C takes nothing returns boolean
    if ( not ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_1) < GetUnitStateSwap(UNIT_STATE_MAX_LIFE, udg_Temp_Unit_1) ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010Func025C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_MI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001Func010C takes nothing returns boolean
    if ( not ( udg_Temp_Real_3 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2) < udg_MI_Reals[7] ) ) then
        return false
    endif
    return true
endfunction

function Trig_MI_Loop_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
    set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
    // --------------------
    set udg_Temp_Lightning_1=LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
    // --------------------
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
    // --------------------
    if ( Trig_MI_Loop_Func001Func010C() ) then
        set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("alpha"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
        // --------------------
        if ( Trig_MI_Loop_Func001Func010Func016C() ) then
            set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            set udg_Temp_Real_4=LoadRealBJ(StringHashBJ("effect_timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            // --------------------
            call SetUnitLifeBJ(udg_Temp_Unit_1, ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_1) + udg_Temp_Real_1 ))
            // --------------------
            call UnitDamageTargetBJ(udg_Temp_Unit_1, udg_Temp_Unit_2, udg_Temp_Real_1, ATTACK_TYPE_MAGIC, DAMAGE_TYPE_MIND)
            // --------------------
            if ( Trig_MI_Loop_Func001Func010Func016Func008C() ) then
                call SetUnitManaBJ(udg_Temp_Unit_1, ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) + ( udg_Temp_Real_2 * udg_MI_Reals[8] ) ))
                call SetUnitManaBJ(udg_Temp_Unit_2, ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_2) - ( udg_Temp_Real_2 * udg_MI_Reals[8] ) ))
            else
            endif
            // --------------------
            if ( Trig_MI_Loop_Func001Func010Func016Func011C() ) then
                set udg_Temp_Real_1=( udg_Temp_Real_1 + 0.01 )
                // --------------------
                call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 1.00, 1, udg_Temp_Real_1)
                // --------------------
                call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("alpha"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            else
            endif
            if ( Trig_MI_Loop_Func001Func010Func016Func012C() ) then
                call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, AngleBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_1))
                call UnitApplyTimedLifeBJ(2.00, 'BTLF', GetLastCreatedUnit())
                call SetUnitAnimationByIndex(GetLastCreatedUnit(), 0)
                // --------------------
                call AddSpecialEffectTargetUnitBJ("chest", GetLastCreatedUnit(), "Abilities\\Spells\\Items\\AIil\\AIilTarget.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                call AddSpecialEffectTargetUnitBJ("chest", GetLastCreatedUnit(), "Abilities\\Spells\\Items\\AIre\\AIreTarget.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                call AddSpecialEffectTargetUnitBJ("chest", GetLastCreatedUnit(), "Abilities\\Spells\\Items\\AIma\\AImaTarget.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                // --------------------
                call SaveRealBJ(0.00, StringHashBJ("effect_timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            else
                call SaveRealBJ(( udg_Temp_Real_4 + 0.03 ), StringHashBJ("effect_timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            endif
        else
            if ( Trig_MI_Loop_Func001Func010Func016Func010C() ) then
                set udg_Temp_Real_1=( udg_Temp_Real_1 - 0.01 )
                call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 1.00, 1, udg_Temp_Real_1)
                call SaveRealBJ(udg_Temp_Real_1, StringHashBJ("alpha"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            else
            endif
        endif
        call MoveLightningEx(udg_Temp_Lightning_1, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 60, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 60)
        // --------------------
        call SaveRealBJ(( udg_Temp_Real_3 - 0.03 ), StringHashBJ("timer"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
        // --------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
    else
        if ( Trig_MI_Loop_Func001Func010Func001C() ) then
            call SetUnitOwner(udg_Temp_Unit_2, ConvertedPlayer(LoadIntegerBJ(StringHashBJ("owner"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)), true)
        else
        endif
        if ( Trig_MI_Loop_Func001Func010Func002C() ) then
            set bj_forLoopAIndex=1
            set bj_forLoopAIndexEnd=LoadIntegerBJ(StringHashBJ("level"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                call CreateNUnitsAtLoc(1, udg_MI_Unit_Type, GetOwningPlayer(udg_Temp_Unit_1), udg_Temp_Loc_2, GetRandomDirectionDeg())
                call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl")
                call UnitApplyTimedLifeBJ(30.00, 'BUan', GetLastCreatedUnit())
                call IssueTargetOrderBJ(GetLastCreatedUnit(), "smart", udg_Temp_Unit_1)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
        else
        endif
        // --------------------
        call RemoveLocation(udg_Temp_Loc_1)
        call RemoveLocation(udg_Temp_Loc_2)
        // --------------------
        call DestroyLightningBJ(udg_Temp_Lightning_1)
        // --------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect3"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect4"), GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash))
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_MI_Hash)
        // --------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_MI_Group)
        // --------------------
        if ( Trig_MI_Loop_Func001Func010Func025C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_MI_Loop_Actions takes nothing returns nothing
    call ForGroupBJ(udg_MI_Group, function Trig_MI_Loop_Func001A)
endfunction

//===========================================================================
function InitTrig_MI_Loop takes nothing returns nothing
    set gg_trg_MI_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_MI_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_MI_Loop, 0.03)
    call TriggerAddAction(gg_trg_MI_Loop, function Trig_MI_Loop_Actions)
endfunction

//===========================================================================
// Trigger: NW Initialize
//===========================================================================
function Trig_NW_Initialize_Func069C takes nothing returns boolean
    if ( not ( udg_NW_Reals[3] < udg_NW_Reals[2] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Initialize_Func070C takes nothing returns boolean
    if ( not ( udg_NW_Reals[5] < udg_NW_Reals[4] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Initialize_Actions takes nothing returns nothing
    call InitHashtableBJ()
    set udg_NW_Hash=GetLastCreatedHashtableBJ()
    // --------------------
    // How often a new lightning is created
    // --------------------
    set udg_NW_Reals[0]=1.00
    // --------------------
    // Duration of the ability
    // --------------------
    set udg_NW_Reals[1]=12.00
    // --------------------
    // Min legtnh of lightning
    // --------------------
    set udg_NW_Reals[2]=192.00
    // --------------------
    // Max length of lightning
    // --------------------
    set udg_NW_Reals[3]=512.00
    // --------------------
    // Min speed of lightning
    // --------------------
    set udg_NW_Reals[4]=0.50
    // --------------------
    // Max speed of lightning
    // --------------------
    set udg_NW_Reals[5]=2.00
    // --------------------
    // Angle width from caster to target, lightning width
    // --------------------
    set udg_NW_Reals[6]=2.00
    // --------------------
    // Base damage, lightning
    // --------------------
    set udg_NW_Reals[7]=4.00
    // --------------------
    // Ability level bonus damage, lightning
    // --------------------
    set udg_NW_Reals[8]=1.00
    // --------------------
    // Heal factor, percentage of damage done add to HP of the caster
    // --------------------
    set udg_NW_Reals[9]=0.50
    // --------------------
    // Drags units, 1 = yes, others = no
    // --------------------
    set udg_NW_Reals[10]=1.00
    // --------------------
    // Lightning disappears, 1 = yes, others = no
    // --------------------
    set udg_NW_Reals[11]=0.00
    // --------------------
    // Base damage, cone
    // --------------------
    set udg_NW_Reals[12]=8.00
    // --------------------
    // Ability level bonus damage, cone
    // --------------------
    set udg_NW_Reals[13]=2.00
    // --------------------
    // Dragging speed
    // --------------------
    set udg_NW_Reals[14]=6.00
    // --------------------
    // Lightning type
    // --------------------
    set udg_NW_Lightning="AFOD"
    // --------------------
    if ( Trig_NW_Initialize_Func069C() ) then
        set udg_DW_Reals[3]=udg_NW_Reals[2]
    else
    endif
    if ( Trig_NW_Initialize_Func070C() ) then
        set udg_DW_Reals[5]=udg_NW_Reals[4]
    else
    endif
endfunction

//===========================================================================
function InitTrig_NW_Initialize takes nothing returns nothing
    set gg_trg_NW_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_NW_Initialize, 0.00)
    call TriggerAddAction(gg_trg_NW_Initialize, function Trig_NW_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Northrends Wrath
//===========================================================================
function Trig_Northrends_Wrath_Conditions takes nothing returns boolean
    if ( not ( GetSpellAbilityId() == 'A0L6' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Northrends_Wrath_Func003C takes nothing returns boolean
    if ( not ( HaveSavedValue(StringHashBJ("effect"), bj_HASHTABLE_HANDLE, GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Northrends_Wrath_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    // --------------------
    if ( Trig_Northrends_Wrath_Func003C() ) then
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_1, "Abilities\\Spells\\Orc\\Voodoo\\VoodooAura.mdl")
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect"), GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash)
    else
    endif
    // --------------------
    call SaveRealBJ(udg_NW_Reals[0], StringHashBJ("interval"), GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash)
    call SaveRealBJ(udg_NW_Reals[1], StringHashBJ("duration"), GetHandleIdBJ(GetTriggerUnit()), udg_NW_Hash)
    // --------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_NW_Loop)
    // --------------------
    call EnableTrigger(gg_trg_NW_Loop)
endfunction

//===========================================================================
function InitTrig_Northrends_Wrath takes nothing returns nothing
    set gg_trg_Northrends_Wrath=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Northrends_Wrath, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddCondition(gg_trg_Northrends_Wrath, Condition(function Trig_Northrends_Wrath_Conditions))
    call TriggerAddAction(gg_trg_Northrends_Wrath, function Trig_Northrends_Wrath_Actions)
endfunction

//===========================================================================
// Trigger: NW Loop
//===========================================================================
function Trig_NW_Loop_Func004Func002Func010C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Loop) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002Func012Func045C takes nothing returns boolean
    if ( not ( GetRandomInt(1, 2) == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002Func012C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 == udg_NW_Reals[0] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002Func017C takes nothing returns boolean
    if ( not ( udg_Temp_Real_2 <= 0.02 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( GetUnitCurrentOrder(udg_Temp_Unit_1) == String2OrderIdBJ("chemicalrage") ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func004A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    if ( Trig_NW_Loop_Func004Func002C() ) then
        set udg_Temp_Real_2=LoadRealBJ(StringHashBJ("interval"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        if ( Trig_NW_Loop_Func004Func002Func012C() ) then
            // -------------------------
            // Every once during interval, create an extra lightning
            // -------------------------
            set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
            set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, GetRandomReal(udg_NW_Reals[2], udg_NW_Reals[3]), GetRandomDirectionDeg())
            // --------------------
            call AddSpecialEffectLocBJ(udg_Temp_Loc_1, "Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            call AddSpecialEffectLocBJ(udg_Temp_Loc_2, "Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // --------------------
            call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
            set udg_Temp_Unit_2=GetLastCreatedUnit()
            // --------------------
            call UnitAddAbilityBJ('Arav', udg_Temp_Unit_2)
            call UnitRemoveAbilityBJ('Arav', udg_Temp_Unit_2)
            // --------------------
            call GroupAddUnitSimple(udg_Temp_Unit_2, udg_NW_Dummies)
            // --------------------
            call SetUnitScalePercent(udg_Temp_Unit_2, 200.00, 200.00, 200.00)
            call SetUnitFlyHeightBJ(udg_Temp_Unit_2, 40.00, 0.00)
            // --------------------
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Weapons\\ProcMissile\\ProcMissile.mdl")
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect1"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Other\\Drain\\ManaDrainTarget.mdl")
            call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect2"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            set udg_Temp_Group_1=CreateGroup()
            call SaveGroupHandleBJ(udg_Temp_Group_1, StringHashBJ("group"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            set udg_Temp_Lightning_1=AddLightningEx(udg_NW_Lightning, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 100, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 40)
            call SetLightningColorBJ(udg_Temp_Lightning_1, 1, 0.80, 1, 0.80)
            call SaveLightningHandleBJ(udg_Temp_Lightning_1, StringHashBJ("lightning"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            call SaveUnitHandleBJ(udg_Temp_Unit_1, StringHashBJ("caster"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveLocationHandleBJ(udg_Temp_Loc_1, StringHashBJ("center"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2), StringHashBJ("angle"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2), StringHashBJ("radius"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(GetRandomReal(udg_NW_Reals[4], udg_NW_Reals[5]), StringHashBJ("speed"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(( udg_NW_Reals[7] + ( udg_NW_Reals[8] * I2R(GetUnitAbilityLevelSwapped('A0L6', udg_Temp_Unit_1)) ) ), StringHashBJ("damage"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            call SaveRealBJ(( udg_NW_Reals[12] + ( udg_NW_Reals[13] * I2R(GetUnitAbilityLevelSwapped('A0L6', udg_Temp_Unit_1)) ) ), StringHashBJ("cone_damage"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            // --------------------
            // Randomize rotaion direction (clockwise or counter-clockwise)
            // --------------------
            if ( Trig_NW_Loop_Func004Func002Func012Func045C() ) then
                call SaveBooleanBJ(true, StringHashBJ("direction"), GetHandleIdBJ(GetLastCreatedUnit()), udg_NW_Hash)
            else
            endif
            call RemoveLocation(udg_Temp_Loc_2)
        else
        endif
        // -------------------------
        // Reduce interval time / reset interval
        // -------------------------
        set udg_Temp_Real_2=( udg_Temp_Real_2 - 0.03 )
        if ( Trig_NW_Loop_Func004Func002Func017C() ) then
            set udg_Temp_Real_2=udg_NW_Reals[0]
        else
        endif
        call SaveRealBJ(udg_Temp_Real_2, StringHashBJ("interval"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
    else
        // -------------------------
        // Clear caster data
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_NW_Loop)
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        // -------------------------
        if ( Trig_NW_Loop_Func004Func002Func010C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_NW_Loop_Func008Func003Func021C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Loop) == true ) ) then
        return false
    endif
    if ( not ( IsUnitGroupEmptyBJ(udg_NW_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func026C takes nothing returns boolean
    if ( not ( LoadBooleanBJ(StringHashBJ("direction"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func038002003001 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func038002003002001 takes nothing returns boolean
    return ( IsUnitType(GetFilterUnit(), UNIT_TYPE_STRUCTURE) == false )
endfunction

function Trig_NW_Loop_Func008Func003Func038002003002002 takes nothing returns boolean
    return ( IsUnitEnemy(GetFilterUnit(), GetOwningPlayer(udg_Temp_Unit_2)) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func038002003002 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func038002003002001(), Trig_NW_Loop_Func008Func003Func038002003002002())
endfunction

function Trig_NW_Loop_Func008Func003Func038002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func038002003001(), Trig_NW_Loop_Func008Func003Func038002003002())
endfunction

function Trig_NW_Loop_Func008Func003Func039Func002C takes nothing returns boolean
    if ( not ( CosBJ(( udg_Temp_Real_4 - AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_3) )) > CosBJ(udg_NW_Reals[6]) ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func039A takes nothing returns nothing
    set udg_Temp_Loc_3=GetUnitLoc(GetEnumUnit())
    if ( Trig_NW_Loop_Func008Func003Func039Func002C() ) then
        call AddSpecialEffectTargetUnitBJ("chest", GetEnumUnit(), "Abilities\\Weapons\\FaerieDragonMissile\\FaerieDragonMissile.mdl")
        call DestroyEffectBJ(GetLastCreatedEffectBJ())
        // -------------------------
        call UnitDamageTargetBJ(udg_Temp_Unit_2, GetEnumUnit(), udg_Temp_Real_1, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_COLD)
        // -------------------------
        call SetUnitLifeBJ(udg_Temp_Unit_2, ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_2) + ( udg_Temp_Real_1 * udg_NW_Reals[9] ) ))
    else
    endif
    call RemoveLocation(udg_Temp_Loc_3)
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003001 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003002001 takes nothing returns boolean
    return ( IsUnitType(GetFilterUnit(), UNIT_TYPE_STRUCTURE) == false )
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003002002 takes nothing returns boolean
    return ( IsUnitEnemy(GetFilterUnit(), GetOwningPlayer(udg_Temp_Unit_2)) == true )
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003002 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func042Func001002003002001(), Trig_NW_Loop_Func008Func003Func042Func001002003002002())
endfunction

function Trig_NW_Loop_Func008Func003Func042Func001002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_NW_Loop_Func008Func003Func042Func001002003001(), Trig_NW_Loop_Func008Func003Func042Func001002003002())
endfunction

function Trig_NW_Loop_Func008Func003Func042Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func042Func005C takes nothing returns boolean
    if ( ( udg_Temp_Unit_3 == null ) ) then
        return true
    endif
    if ( ( udg_Temp_Unit_3 == udg_Temp_Unit_1 ) ) then
        return true
    endif
    return false
endfunction

function Trig_NW_Loop_Func008Func003Func042C takes nothing returns boolean
    if ( not Trig_NW_Loop_Func008Func003Func042Func005C() ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func007Func004C takes nothing returns boolean
    if ( not ( udg_NW_Reals[11] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func007C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 < 64.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func008Func005C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 < udg_NW_Reals[14] ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func008Func015C takes nothing returns boolean
    if ( not ( RAbsBJ(( udg_Temp_Real_1 - udg_Temp_Real_3 )) < 6.00 ) ) then
        return false
    endif
    if ( not ( RAbsBJ(( udg_Temp_Real_2 - udg_Temp_Real_4 )) < 6.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003Func008C takes nothing returns boolean
    if ( not ( udg_NW_Reals[10] == 1.00 ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_CI_Frozen) == false ) ) then
        return false
    endif
    if ( not ( IsUnitInGroup(udg_Temp_Unit_3, udg_FH_Loop_Group_2) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044Func003C takes nothing returns boolean
    if ( not ( udg_Temp_Real_5 < 192.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003Func044C takes nothing returns boolean
    if ( not ( udg_Temp_Unit_3 != null ) ) then
        return false
    endif
    if ( not ( udg_Temp_Unit_3 != udg_Temp_Unit_1 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_3) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_2) == true ) ) then
        return false
    endif
    if ( not ( GetUnitCurrentOrder(udg_Temp_Unit_2) == String2OrderIdBJ("chemicalrage") ) ) then
        return false
    endif
    return true
endfunction

function Trig_NW_Loop_Func008A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Unit_2=LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
    if ( Trig_NW_Loop_Func008Func003C() ) then
        set udg_Temp_Unit_3=LoadUnitHandleBJ(StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        set udg_Temp_Loc_1=LoadLocationHandleBJ(StringHashBJ("center"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, LoadRealBJ(StringHashBJ("radius"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash), udg_Temp_Real_3)
        if ( Trig_NW_Loop_Func008Func003Func026C() ) then
            call SaveRealBJ(( udg_Temp_Real_3 + LoadRealBJ(StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash) ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        else
            call SaveRealBJ(( udg_Temp_Real_3 - LoadRealBJ(StringHashBJ("speed"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash) ), StringHashBJ("angle"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        endif
        call SetUnitPositionLoc(udg_Temp_Unit_1, udg_Temp_Loc_2)
        set udg_Temp_Lightning_1=LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        call MoveLightningEx(udg_Temp_Lightning_1, true, GetLocationX(udg_Temp_Loc_1), GetLocationY(udg_Temp_Loc_1), GetLocationZ(udg_Temp_Loc_1) + 100, GetLocationX(udg_Temp_Loc_2), GetLocationY(udg_Temp_Loc_2), GetLocationZ(udg_Temp_Loc_2) + 40)
        // -------------------------
        set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("damage"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        // Position of casting unit and the end point of lightning
        set udg_Temp_Real_3=DistanceBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        set udg_Temp_Real_4=AngleBetweenPoints(udg_Temp_Loc_1, udg_Temp_Loc_2)
        // -------------------------
        // Picks unit withing the lightning's range of the caster
        // -------------------------
        set udg_Temp_Group_2=GetUnitsInRangeOfLocMatching(udg_Temp_Real_3, udg_Temp_Loc_1, Condition(function Trig_NW_Loop_Func008Func003Func038002003))
        call ForGroupBJ(udg_Temp_Group_2, function Trig_NW_Loop_Func008Func003Func039A)
        call DestroyGroup(udg_Temp_Group_2)
        // -------------------------
        if ( Trig_NW_Loop_Func008Func003Func042C() ) then
            set udg_Temp_Group_2=GetUnitsInRangeOfLocMatching(192.00, udg_Temp_Loc_2, Condition(function Trig_NW_Loop_Func008Func003Func042Func001002003))
            set udg_Temp_Unit_3=GroupPickRandomUnit(udg_Temp_Group_2)
            if ( Trig_NW_Loop_Func008Func003Func042Func003C() ) then
                call GroupAddUnitSimple(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                call SaveUnitHandleBJ(udg_Temp_Unit_3, StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
            else
            endif
            call DestroyGroup(udg_Temp_Group_2)
        else
        endif
        // -------------------------
        if ( Trig_NW_Loop_Func008Func003Func044C() ) then
            set udg_Temp_Loc_3=GetUnitLoc(udg_Temp_Unit_3)
            set udg_Temp_Real_5=DistanceBetweenPoints(udg_Temp_Loc_2, udg_Temp_Loc_3)
            if ( Trig_NW_Loop_Func008Func003Func044Func003C() ) then
                if ( Trig_NW_Loop_Func008Func003Func044Func003Func007C() ) then
                    call UnitDamageTargetBJ(udg_Temp_Unit_2, udg_Temp_Unit_3, LoadRealBJ(StringHashBJ("cone_damage"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash), ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL)
                    call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_3, "Abilities\\Weapons\\DragonHawkMissile\\DragonHawkMissile.mdl")
                    call DestroyEffectBJ(GetLastCreatedEffectBJ())
                    if ( Trig_NW_Loop_Func008Func003Func044Func003Func007Func004C() ) then
                        call GroupRemoveUnitSimple(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        // -------------------------
                        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_2)
                        // -------------------------
                        set udg_Temp_Loc_1=LoadLocationHandleBJ(StringHashBJ("center"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
                        // -------------------------
                        call RemoveLocation(udg_Temp_Loc_1)
                        // -------------------------
                        call DestroyLightningBJ(LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        // -------------------------
                        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                        // -------------------------
                        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
                    else
                    endif
                else
                endif
                if ( Trig_NW_Loop_Func008Func003Func044Func003Func008C() ) then
                    set udg_Temp_Real_3=AngleBetweenPoints(udg_Temp_Loc_3, udg_Temp_Loc_2)
                    if ( Trig_NW_Loop_Func008Func003Func044Func003Func008Func005C() ) then
                        set udg_Temp_Loc_4=PolarProjectionBJ(udg_Temp_Loc_3, udg_Temp_Real_5, udg_Temp_Real_3)
                    else
                        set udg_Temp_Loc_4=PolarProjectionBJ(udg_Temp_Loc_3, udg_NW_Reals[14], udg_Temp_Real_3)
                    endif
                    // -------------------------
                    // Pathability check
                    // -------------------------
                    call CreateItemLoc('ratf', udg_Temp_Loc_4)
                    set udg_Temp_Loc_1=GetItemLoc(GetLastCreatedItem())
                    set udg_Temp_Real_1=GetLocationX(udg_Temp_Loc_1)
                    set udg_Temp_Real_2=GetLocationY(udg_Temp_Loc_1)
                    set udg_Temp_Real_3=GetLocationX(udg_Temp_Loc_4)
                    set udg_Temp_Real_4=GetLocationY(udg_Temp_Loc_4)
                    if ( Trig_NW_Loop_Func008Func003Func044Func003Func008Func015C() ) then
                        call SetUnitX(udg_Temp_Unit_3, udg_Temp_Real_3)
                        call SetUnitY(udg_Temp_Unit_3, udg_Temp_Real_4)
                    else
                    endif
                    call RemoveItem(GetLastCreatedItem())
                    call RemoveLocation(udg_Temp_Loc_1)
                    call RemoveLocation(udg_Temp_Loc_4)
                else
                endif
            else
                // -------------------------
                // If dragged unit is too far from the spirit, it stops being dragged. A new unit can the n be chosen to be dragged
                // If the caster (Tem_Unit_1) is saved as the unit, a new unit can be chose to be dragged
                // -------------------------
                call GroupRemoveUnitSimple(udg_Temp_Unit_3, LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
                call SaveUnitHandleBJ(udg_Temp_Unit_2, StringHashBJ("target"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
            endif
            call RemoveLocation(udg_Temp_Loc_2)
            call RemoveLocation(udg_Temp_Loc_3)
        else
        endif
    else
        // -------------------------
        // Clear dummy data
        // -------------------------
        call UnitApplyTimedLifeBJ(2.00, 'BTLF', udg_Temp_Unit_1)
        // -------------------------
        set udg_Temp_Loc_1=LoadLocationHandleBJ(StringHashBJ("center"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        call RemoveLocation(udg_Temp_Loc_1)
        // -------------------------
        set udg_Temp_Group_1=LoadGroupHandleBJ(StringHashBJ("group"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        call DestroyGroup(udg_Temp_Group_1)
        // -------------------------
        call DestroyLightningBJ(LoadLightningHandleBJ(StringHashBJ("lightning"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        // -------------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect1"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect2"), GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash))
        // -------------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_NW_Hash)
        // -------------------------
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_NW_Dummies)
        // -------------------------
        if ( Trig_NW_Loop_Func008Func003Func021C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_NW_Loop_Actions takes nothing returns nothing
    // -------------------------
    // The caster loop
    // -------------------------
    call ForGroupBJ(udg_NW_Loop, function Trig_NW_Loop_Func004A)
    // -------------------------
    // The projectile loop
    // -------------------------
    call ForGroupBJ(udg_NW_Dummies, function Trig_NW_Loop_Func008A)
endfunction

//===========================================================================
function InitTrig_NW_Loop takes nothing returns nothing
    set gg_trg_NW_Loop=CreateTrigger()
    call DisableTrigger(gg_trg_NW_Loop)
    call TriggerRegisterTimerEventPeriodic(gg_trg_NW_Loop, 0.03)
    call TriggerAddAction(gg_trg_NW_Loop, function Trig_NW_Loop_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Initialize
//===========================================================================
function Trig_Contages_Insanctus_Initialize_Actions takes nothing returns nothing
    // -------------------------
    call InitHashtableBJ()
    set udg_CI_Hash=GetLastCreatedHashtableBJ()
    call InitHashtableBJ()
    set udg_Terrain_Hash=GetLastCreatedHashtableBJ()
    // -------------------------
    // Define the terain types in your map here
    // -------------------------
    set udg_CI_Terrain_Types[0]='Agrs'
    set udg_CI_Terrain_Types[1]='Agrd'
    set udg_CI_Terrain_Types[2]='Adrt'
    set udg_CI_Terrain_Types[3]='Adrd'
    set udg_CI_Terrain_Types[4]='Adrg'
    set udg_CI_Terrain_Types[5]='Alvd'
    set udg_CI_Terrain_Types[6]='Arck'
    set udg_CI_Terrain_Types[7]='Avin'
    set udg_CI_Terrain_Types[8]='Vcbp'
    set udg_CI_Terrain_Types[9]='Nice'
    set udg_CI_Terrain_Types[10]='Nsnw'
    set udg_CI_Terrain_Types[11]='Nsnr'
    // -------------------------
    // Terrain Types (insert highest index)
    // -------------------------
    set udg_CI_Reals[12]=11.00
    // -------------------------
    // Change terrain, 1 = yes, other values = no
    // -------------------------
    set udg_CI_Reals[13]=1.00
    // --------------------------------------------------
    // --------------------------------------------------
    // -------------------------
    // Mana cost, base
    // -------------------------
    set udg_CI_Reals[0]=2.00
    // -------------------------
    // Mana cost, bonus per level
    // -------------------------
    set udg_CI_Reals[1]=1.00
    // -------------------------
    // AoE, base
    // -------------------------
    set udg_CI_Reals[2]=250.00
    // -------------------------
    // AoE, bonus per level
    // -------------------------
    set udg_CI_Reals[3]=50.00
    // -------------------------
    // Damage, base
    // -------------------------
    set udg_CI_Reals[4]=8.00
    // -------------------------
    // Damage, bonus per level
    // -------------------------
    set udg_CI_Reals[5]=2.00
    // -------------------------
    // Effect 1 spawn (yellow spirits), 1 = spawn, other values = no
    // -------------------------
    set udg_CI_Reals[6]=1.00
    // -------------------------
    // Effect 2 spawn (white spirits), 1 = spawn, other values = no
    // -------------------------
    set udg_CI_Reals[7]=1.00
    // -------------------------
    // Chance to freeze, base
    // -------------------------
    set udg_CI_Reals[8]=4.00
    // -------------------------
    // Chance to freeze, ability level bonus
    // -------------------------
    set udg_CI_Reals[9]=1.00
    // -------------------------
    // Freeze time
    // -------------------------
    set udg_CI_Reals[10]=2.00
    // -------------------------
    // Move aura (0 = Don't move, other values = move)
    // -------------------------
    set udg_CI_Reals[11]=1.00
    // -------------------------
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Initialize takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Initialize=CreateTrigger()
    call TriggerRegisterTimerEventSingle(gg_trg_Contages_Insanctus_Initialize, 0.00)
    call TriggerAddAction(gg_trg_Contages_Insanctus_Initialize, function Trig_Contages_Insanctus_Initialize_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Activate
//===========================================================================
function Trig_Contages_Insanctus_Activate_Conditions takes nothing returns boolean
    if ( not ( GetIssuedOrderIdBJ() == String2OrderIdBJ("defend") ) ) then
        return false
    endif
    if ( not ( GetUnitAbilityLevelSwapped('A0L0', GetTriggerUnit()) > 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Activate_Func008C takes nothing returns boolean
    if ( not ( udg_CI_Reals[11] != 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Activate_Func019C takes nothing returns boolean
    if ( not ( udg_CI_Reals[11] != 0.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Activate_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    // -------------------------
    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
    call GroupAddUnitSimple(GetLastCreatedUnit(), udg_CI_SFX_Group)
    call SetUnitScalePercent(GetLastCreatedUnit(), 133.00, 133.00, 133.00)
    // -------------------------
    if ( Trig_Contages_Insanctus_Activate_Func008C() ) then
        call SaveUnitHandleBJ(GetTriggerUnit(), StringHashBJ("caster"), GetHandleIdBJ(GetLastCreatedUnit()), udg_CI_Hash)
        call SaveUnitHandleBJ(GetLastCreatedUnit(), StringHashBJ("dummy"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    else
    endif
    call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    call SaveRealBJ(( udg_CI_Reals[0] + ( I2R(GetUnitAbilityLevelSwapped('A0L0', udg_Temp_Unit_1)) * udg_CI_Reals[1] ) ), StringHashBJ("mana_cost"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    // -------------------------
    call GroupAddUnitSimple(udg_Temp_Unit_1, udg_CI_Group)
    // -------------------------
    call EnableTrigger(gg_trg_Contages_Insanctus_Pulse)
    call EnableTrigger(gg_trg_Contages_Insanctus_Dummy_SFX_Remove)
    // -------------------------
    call RemoveLocation(udg_Temp_Loc_1)
    // -------------------------
    if ( Trig_Contages_Insanctus_Activate_Func019C() ) then
        call EnableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    else
    endif
    call EnableTrigger(gg_trg_Contages_Insanctus_Deactivate)
    // -------------------------
    call IssueImmediateOrderBJ(udg_Temp_Unit_1, "stop")
    // -------------------------
    call TriggerSleepAction(0.00)
    // -------------------------
    call SetUnitAnimation(GetTriggerUnit(), "spell")
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Activate takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Activate=CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_Insanctus_Activate, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(gg_trg_Contages_Insanctus_Activate, Condition(function Trig_Contages_Insanctus_Activate_Conditions))
    call TriggerAddAction(gg_trg_Contages_Insanctus_Activate, function Trig_Contages_Insanctus_Activate_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Deactivate
//===========================================================================
function Trig_Contages_Insanctus_Deactivate_Conditions takes nothing returns boolean
    if ( not ( GetIssuedOrderIdBJ() == String2OrderIdBJ("undefend") ) ) then
        return false
    endif
    if ( not ( GetUnitAbilityLevelSwapped('A0L0', GetTriggerUnit()) > 0 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Deactivate_Func004C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Deactivate_Func005C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_SFX_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Deactivate_Actions takes nothing returns nothing
    call GroupRemoveUnitSimple(GetTriggerUnit(), udg_CI_Group)
    call KillUnit(LoadUnitHandleBJ(StringHashBJ("dummy"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash))
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    if ( Trig_Contages_Insanctus_Deactivate_Func004C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
    if ( Trig_Contages_Insanctus_Deactivate_Func005C() ) then
        call DisableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    else
    endif
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Deactivate takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Deactivate=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Deactivate)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_Insanctus_Deactivate, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddCondition(gg_trg_Contages_Insanctus_Deactivate, Condition(function Trig_Contages_Insanctus_Deactivate_Conditions))
    call TriggerAddAction(gg_trg_Contages_Insanctus_Deactivate, function Trig_Contages_Insanctus_Deactivate_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Pulse
//===========================================================================
function Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func001C takes nothing returns boolean
    if ( not ( udg_CI_Reals[7] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func002C takes nothing returns boolean
    if ( not ( udg_CI_Reals[6] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func007C takes nothing returns boolean
    if ( not ( GetRandomInt(1, 2) == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003001 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002001 takes nothing returns boolean
    return ( IsUnitEnemy(GetFilterUnit(), GetOwningPlayer(udg_Temp_Unit_1)) == true )
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002002 takes nothing returns boolean
    return ( IsUnitType(GetFilterUnit(), UNIT_TYPE_MAGIC_IMMUNE) == false )
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002 takes nothing returns boolean
    return GetBooleanAnd(Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002001(), Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002002())
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003 takes nothing returns boolean
    return GetBooleanAnd(Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003001(), Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003002())
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012Func020C takes nothing returns boolean
    if ( not ( IsUnitInGroup(udg_Temp_Unit_2, udg_CI_Frozen) == false ) ) then
        return false
    endif
    if ( not ( GetRandomReal(1.00, 100.00) <= udg_Temp_Real_4 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012A takes nothing returns nothing
    set udg_Temp_Unit_2=GetEnumUnit()
    set udg_Temp_Loc_2=GetUnitLoc(udg_Temp_Unit_2)
    // -------------------------
    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, bj_UNIT_FACING)
    set udg_Temp_Unit_3=GetLastCreatedUnit()
    call UnitApplyTimedLifeBJ(1.00, 'BTLF', udg_Temp_Unit_3)
    call UnitAddAbilityBJ('A0L4', udg_Temp_Unit_3)
    call SetUnitAbilityLevelSwapped('A0L4', udg_Temp_Unit_3, R2I(udg_Temp_Real_1))
    call IssueTargetOrderBJ(udg_Temp_Unit_3, "cripple", udg_Temp_Unit_2)
    call SetUnitScalePercent(udg_Temp_Unit_3, 66.00, 66.00, 66.00)
    // -------------------------
    call SetUnitLifeBJ(udg_Temp_Unit_2, ( GetUnitStateSwap(UNIT_STATE_LIFE, udg_Temp_Unit_2) - ( udg_CI_Reals[4] + ( udg_CI_Reals[5] * udg_Temp_Real_1 ) ) ))
    // -------------------------
    call AddSpecialEffectTargetUnitBJ("chest", udg_Temp_Unit_3, "Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl")
    call DestroyEffectBJ(GetLastCreatedEffectBJ())
    // -------------------------
    call RemoveLocation(udg_Temp_Loc_2)
    // -------------------------
    set udg_Temp_Real_4=( udg_CI_Reals[8] + ( udg_CI_Reals[9] * I2R(GetUnitAbilityLevelSwapped('A0L0', udg_Temp_Unit_1)) ) )
    if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012Func020C() ) then
        // -------------------------
        // Freeze picked unit
        // -------------------------
        call PauseUnitBJ(true, udg_Temp_Unit_2)
        call SetUnitTimeScalePercent(udg_Temp_Unit_2, 0.00)
        // -------------------------
        call AddSpecialEffectTargetUnitBJ("origin", udg_Temp_Unit_2, "Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathTargetArt.mdl")
        // -------------------------
        call SaveRealBJ(udg_CI_Reals[10], StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        // -------------------------
        call GroupAddUnitSimple(udg_Temp_Unit_2, udg_CI_Frozen)
        // -------------------------
        call EnableTrigger(gg_trg_Contages_Insanctus_Freeze)
    else
    endif
    // -------------------------
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func014C takes nothing returns boolean
    if ( not ( udg_Temp_Real_3 == 2.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func005Func001C takes nothing returns boolean
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) == udg_CI_Terrain_Types[udg_loopA] ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007Func001C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 == 2 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007C takes nothing returns boolean
    if ( not ( udg_Temp_Integer_1 == 1 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005C takes nothing returns boolean
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) != 'Nice' ) ) then
        return false
    endif
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) != 'Nsnw' ) ) then
        return false
    endif
    if ( not ( GetTerrainTypeBJ(udg_Temp_Loc_4) != 'Nsnr' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func018C takes nothing returns boolean
    if ( not ( udg_CI_Reals[13] == 1.00 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003Func023C takes nothing returns boolean
    if ( not ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) > udg_Temp_Real_3 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001Func003C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    if ( not ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) > udg_Temp_Real_3 ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("mana_cost"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
    if ( Trig_Contages_Insanctus_Pulse_Func001Func003C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
        set udg_Temp_Real_1=I2R(GetUnitAbilityLevelSwapped('A0L0', udg_Temp_Unit_1))
        // -------------------------
        set udg_Temp_Real_2=GetRandomDirectionDeg()
        // -------------------------
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func007C() ) then
            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func002C() ) then
                set bj_forLoopAIndex=1
                set bj_forLoopAIndexEnd=2
                loop
                    exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                    // -------------------------
                    // Create effect 1, yellow spirits
                    // -------------------------
                    set udg_Temp_Real_3=GetRandomReal(32.00, 96.00)
                    set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_3, udg_Temp_Real_2)
                    call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, GetRandomDirectionDeg())
                    set udg_Temp_Real_4=( 125.00 - ( 100.00 * ( udg_Temp_Real_3 / 256.00 ) ) )
                    call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Abilities\\Spells\\Orc\\EtherealForm\\SpiritWalkerChange.mdl")
                    call SaveEffectHandleBJ(GetLastCreatedEffectBJ(), StringHashBJ("effect"), GetHandleIdBJ(GetLastCreatedUnit()), udg_CI_Hash)
                    call SetUnitScalePercent(GetLastCreatedUnit(), udg_Temp_Real_4, udg_Temp_Real_4, udg_Temp_Real_4)
                    call UnitApplyTimedLifeBJ(4.00, 'BTLF', GetLastCreatedUnit())
                    call RemoveLocation(udg_Temp_Loc_2)
                    set udg_Temp_Real_2=( udg_Temp_Real_2 + GetRandomReal(- 160.00, 160.00) )
                    set bj_forLoopAIndex=bj_forLoopAIndex + 1
                endloop
            else
            endif
        else
            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func007Func001C() ) then
                // -------------------------
                // Create effect 2, yellow spirits
                // -------------------------
                set udg_Temp_Real_3=GetRandomReal(0.00, 48.00)
                set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, udg_Temp_Real_3, udg_Temp_Real_2)
                call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_2, GetRandomDirectionDeg())
                set udg_Temp_Real_4=( 50.00 - ( 100.00 * ( udg_Temp_Real_3 / 256.00 ) ) )
                call AddSpecialEffectTargetUnitBJ("origin", GetLastCreatedUnit(), "Objects\\Spawnmodels\\Undead\\UndeadDissipate\\UndeadDissipate.mdl")
                call DestroyEffectBJ(GetLastCreatedEffectBJ())
                call SetUnitScalePercent(GetLastCreatedUnit(), udg_Temp_Real_4, udg_Temp_Real_4, udg_Temp_Real_4)
                call UnitApplyTimedLifeBJ(4.00, 'BTLF', GetLastCreatedUnit())
                call RemoveLocation(udg_Temp_Loc_2)
            else
            endif
        endif
        // -------------------------
        set udg_Temp_Real_3=( udg_CI_Reals[0] + ( udg_CI_Reals[1] * udg_Temp_Real_1 ) )
        call SetUnitManaBJ(udg_Temp_Unit_1, ( GetUnitStateSwap(UNIT_STATE_MANA, udg_Temp_Unit_1) - ( udg_Temp_Real_3 / 4.00 ) ))
        // -------------------------
        set udg_Temp_Real_3=LoadRealBJ(StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        // -------------------------
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func014C() ) then
            // -------------------------
            // Every two seconds, damage enemies in range
            // -------------------------
            call AddSpecialEffectTargetUnitBJ("chest", LoadUnitHandleBJ(StringHashBJ("dummy"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash), "Abilities\\Spells\\Undead\\FreezingBreath\\FreezingBreathMissile.mdl")
            call DestroyEffectBJ(GetLastCreatedEffectBJ())
            // -------------------------
            set udg_Temp_Real_2=( udg_CI_Reals[4] + ( udg_CI_Reals[5] * udg_Temp_Real_1 ) )
            set udg_Temp_Group_1=GetUnitsInRangeOfLocMatching(( udg_CI_Reals[2] + ( udg_CI_Reals[3] * udg_Temp_Real_1 ) ), udg_Temp_Loc_1, Condition(function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func010002003))
            // -------------------------
            call ForGroupBJ(udg_Temp_Group_1, function Trig_Contages_Insanctus_Pulse_Func001Func003Func014Func012A)
            call DestroyGroup(udg_Temp_Group_1)
            call SaveRealBJ(0.00, StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        else
            call SaveRealBJ(( udg_Temp_Real_3 + 0.50 ), StringHashBJ("loop"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        endif
        // -------------------------
        // Terrain changing system
        // -------------------------
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018C() ) then
            set udg_Temp_Loc_2=PolarProjectionBJ(udg_Temp_Loc_1, ( 1 * SquareRoot(( 2.00 * Pow(128.00, 2.00) )) ), 225.00)
            set bj_forLoopAIndex=0
            set bj_forLoopAIndexEnd=2
            loop
                exitwhen bj_forLoopAIndex > bj_forLoopAIndexEnd
                set udg_Temp_Loc_3=PolarProjectionBJ(udg_Temp_Loc_2, ( I2R(GetForLoopIndexA()) * 128.00 ), 90.00)
                set bj_forLoopBIndex=0
                set bj_forLoopBIndexEnd=2
                loop
                    exitwhen bj_forLoopBIndex > bj_forLoopBIndexEnd
                    set udg_Temp_Loc_4=PolarProjectionBJ(udg_Temp_Loc_3, ( I2R(GetForLoopIndexB()) * 128.00 ), 0)
                    // -------------------------
                    // If terrain already changed, no changes
                    // -------------------------
                    if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005C() ) then
                        set udg_Temp_Integer_1=GetTerrainVarianceBJ(udg_Temp_Loc_4)
                        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_4, bj_UNIT_FACING)
                        call GroupAddUnitSimple(GetLastCreatedUnit(), udg_CI_Dummies)
                        call UnitApplyTimedLifeBJ(GetRandomReal(3.00, 7.00), 'BTLF', GetLastCreatedUnit())
                        set udg_loopA=0
                        loop
                            exitwhen udg_loopA > R2I(udg_CI_Reals[12])
                            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func005Func001C() ) then
                                // -------------------------
                                // Save original terrain type and variation
                                // -------------------------
                                call SaveIntegerBJ(udg_loopA, StringHashBJ("terrain_type"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
                                call SaveIntegerBJ(udg_Temp_Integer_1, StringHashBJ("terrain_variation"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
                            else
                            endif
                            set udg_loopA=udg_loopA + 1
                        endloop
                        set udg_Temp_Integer_1=GetRandomInt(1, 3)
                        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007C() ) then
                            call SetTerrainTypeBJ(udg_Temp_Loc_4, 'Nice', - 1, 1, 0)
                        else
                            if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func018Func003Func002Func005Func007Func001C() ) then
                                call SetTerrainTypeBJ(udg_Temp_Loc_4, 'Nsnw', - 1, 1, 0)
                            else
                                call SetTerrainTypeBJ(udg_Temp_Loc_4, 'Nsnr', - 1, 1, 0)
                            endif
                        endif
                        call EnableTrigger(gg_trg_Contages_insanctus_Terrain_Change)
                    else
                    endif
                    call RemoveLocation(udg_Temp_Loc_4)
                    set bj_forLoopBIndex=bj_forLoopBIndex + 1
                endloop
                call RemoveLocation(udg_Temp_Loc_3)
                set bj_forLoopAIndex=bj_forLoopAIndex + 1
            endloop
            call RemoveLocation(udg_Temp_Loc_2)
        else
        endif
        // -------------------------
        call RemoveLocation(udg_Temp_Loc_1)
    else
        call KillUnit(LoadUnitHandleBJ(StringHashBJ("dummy"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash))
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_Group)
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        if ( Trig_Contages_Insanctus_Pulse_Func001Func003Func023C() ) then
            call IssueImmediateOrderBJ(udg_Temp_Unit_1, "undefend")
        else
        endif
    endif
endfunction

function Trig_Contages_Insanctus_Pulse_Func002C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Func003C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_SFX_Group) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Pulse_Actions takes nothing returns nothing
    call ForGroupBJ(udg_CI_Group, function Trig_Contages_Insanctus_Pulse_Func001A)
    if ( Trig_Contages_Insanctus_Pulse_Func002C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
    if ( Trig_Contages_Insanctus_Pulse_Func003C() ) then
        call DisableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    else
    endif
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Pulse takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Pulse=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Pulse)
    call TriggerRegisterTimerEventPeriodic(gg_trg_Contages_Insanctus_Pulse, 0.50)
    call TriggerAddAction(gg_trg_Contages_Insanctus_Pulse, function Trig_Contages_Insanctus_Pulse_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus SFX Move
//===========================================================================
function Trig_Contages_Insanctus_SFX_Move_Func001Func002C takes nothing returns boolean
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_SFX_Move_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    if ( Trig_Contages_Insanctus_SFX_Move_Func001Func002C() ) then
        set udg_Temp_Loc_1=GetUnitLoc(LoadUnitHandleBJ(StringHashBJ("caster"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash))
        call SetUnitX(udg_Temp_Unit_1, GetLocationX(udg_Temp_Loc_1))
        call SetUnitY(udg_Temp_Unit_1, GetLocationY(udg_Temp_Loc_1))
        call RemoveLocation(udg_Temp_Loc_1)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_SFX_Group)
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        call UnitApplyTimedLifeBJ(0.01, 'BTLF', udg_Temp_Unit_1)
    endif
endfunction

function Trig_Contages_Insanctus_SFX_Move_Actions takes nothing returns nothing
    call ForGroupBJ(udg_CI_SFX_Group, function Trig_Contages_Insanctus_SFX_Move_Func001A)
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_SFX_Move takes nothing returns nothing
    set gg_trg_Contages_Insanctus_SFX_Move=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_SFX_Move)
    call TriggerRegisterTimerEventPeriodic(gg_trg_Contages_Insanctus_SFX_Move, 0.03)
    call TriggerAddAction(gg_trg_Contages_Insanctus_SFX_Move, function Trig_Contages_Insanctus_SFX_Move_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Dummy SFX Remove
//===========================================================================
function Trig_Contages_Insanctus_Dummy_SFX_Remove_Conditions takes nothing returns boolean
    if ( not ( GetUnitTypeId(GetTriggerUnit()) == 'h0LD' ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002001 takes nothing returns boolean
    return ( GetUnitTypeId(GetFilterUnit()) == 'h0LD' )
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002002 takes nothing returns boolean
    return ( IsUnitAliveBJ(GetFilterUnit()) == true )
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002 takes nothing returns boolean
    return GetBooleanAnd(Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002001(), Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002002())
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func004C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_Temp_Group_1) == true ) ) then
        return false
    endif
    if ( not ( IsTriggerEnabled(gg_trg_Contages_Insanctus_Pulse) == false ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Dummy_SFX_Remove_Actions takes nothing returns nothing
    call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("effect"), GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash))
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_CI_Hash)
    set udg_Temp_Group_1=GetUnitsInRectMatching(GetPlayableMapRect(), Condition(function Trig_Contages_Insanctus_Dummy_SFX_Remove_Func003002002))
    if ( Trig_Contages_Insanctus_Dummy_SFX_Remove_Func004C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
    call DestroyGroup(udg_Temp_Group_1)
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Dummy_SFX_Remove takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Dummy_SFX_Remove=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Dummy_SFX_Remove)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_Insanctus_Dummy_SFX_Remove, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(gg_trg_Contages_Insanctus_Dummy_SFX_Remove, Condition(function Trig_Contages_Insanctus_Dummy_SFX_Remove_Conditions))
    call TriggerAddAction(gg_trg_Contages_Insanctus_Dummy_SFX_Remove, function Trig_Contages_Insanctus_Dummy_SFX_Remove_Actions)
endfunction

//===========================================================================
// Trigger: Contages Insanctus Freeze
//===========================================================================
function Trig_Contages_Insanctus_Freeze_Func001Func004Func011C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Frozen) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Freeze_Func001Func004C takes nothing returns boolean
    if ( not ( udg_Temp_Real_1 > 0.00 ) ) then
        return false
    endif
    if ( not ( IsUnitAliveBJ(udg_Temp_Unit_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_Insanctus_Freeze_Func001A takes nothing returns nothing
    set udg_Temp_Unit_1=GetEnumUnit()
    set udg_Temp_Real_1=LoadRealBJ(StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
    // --------------------
    if ( Trig_Contages_Insanctus_Freeze_Func001Func004C() ) then
        call SaveRealBJ(( udg_Temp_Real_1 - 0.25 ), StringHashBJ("freeze_timer"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
    else
        call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_Frozen)
        // --------------------
        call DestroyEffectBJ(LoadEffectHandleBJ(StringHashBJ("ice"), GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash))
        // --------------------
        call PauseUnitBJ(false, udg_Temp_Unit_1)
        call SetUnitTimeScalePercent(udg_Temp_Unit_1, 100.00)
        // --------------------
        call FlushChildHashtableBJ(GetHandleIdBJ(GetEnumUnit()), udg_CI_Hash)
        // --------------------
        if ( Trig_Contages_Insanctus_Freeze_Func001Func004Func011C() ) then
            call DisableTrigger(GetTriggeringTrigger())
        else
        endif
    endif
endfunction

function Trig_Contages_Insanctus_Freeze_Actions takes nothing returns nothing
    call ForGroupBJ(udg_CI_Frozen, function Trig_Contages_Insanctus_Freeze_Func001A)
endfunction

//===========================================================================
function InitTrig_Contages_Insanctus_Freeze takes nothing returns nothing
    set gg_trg_Contages_Insanctus_Freeze=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_Insanctus_Freeze)
    call TriggerRegisterTimerEventPeriodic(gg_trg_Contages_Insanctus_Freeze, 0.25)
    call TriggerAddAction(gg_trg_Contages_Insanctus_Freeze, function Trig_Contages_Insanctus_Freeze_Actions)
endfunction

//===========================================================================
// Trigger: Contages insanctus Terrain Change
//===========================================================================
function Trig_Contages_insanctus_Terrain_Change_Conditions takes nothing returns boolean
    if ( not ( IsUnitInGroup(GetTriggerUnit(), udg_CI_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_insanctus_Terrain_Change_Func003002003 takes nothing returns boolean
    return ( IsUnitInGroup(GetFilterUnit(), udg_CI_Group) == true )
endfunction

function Trig_Contages_insanctus_Terrain_Change_Func007C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_Temp_Group_1) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_insanctus_Terrain_Change_Func015C takes nothing returns boolean
    if ( not ( IsUnitGroupEmptyBJ(udg_CI_Dummies) == true ) ) then
        return false
    endif
    return true
endfunction

function Trig_Contages_insanctus_Terrain_Change_Actions takes nothing returns nothing
    set udg_Temp_Unit_1=GetTriggerUnit()
    set udg_Temp_Loc_1=GetUnitLoc(udg_Temp_Unit_1)
    set udg_Temp_Group_1=GetUnitsInRangeOfLocMatching(400.00, udg_Temp_Loc_1, Condition(function Trig_Contages_insanctus_Terrain_Change_Func003002003))
    // --------------------
    // Checks that there are no Lich Kings freezing the area
    // --------------------
    if ( Trig_Contages_insanctus_Terrain_Change_Func007C() ) then
        call SetTerrainTypeBJ(udg_Temp_Loc_1, udg_CI_Terrain_Types[LoadIntegerBJ(StringHashBJ("terrain_type"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash)], LoadIntegerBJ(StringHashBJ("terrain_variation"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash), 1, 0)
    else
        // --------------------
        // If there is a LIch KIng nearby, then renew the timer
        // --------------------
        call CreateNUnitsAtLoc(1, 'h0LD', Player(PLAYER_NEUTRAL_PASSIVE), udg_Temp_Loc_1, bj_UNIT_FACING)
        call UnitApplyTimedLifeBJ(GetRandomReal(3.00, 7.00), 'BTLF', GetLastCreatedUnit())
        // --------------------
        call GroupAddUnitSimple(GetLastCreatedUnit(), udg_CI_Dummies)
        // --------------------
        call SaveIntegerBJ(LoadIntegerBJ(StringHashBJ("terrain_type"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash), StringHashBJ("terrain_type"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
        call SaveIntegerBJ(LoadIntegerBJ(StringHashBJ("terrain_variation"), GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash), StringHashBJ("terrain_variation"), GetHandleIdBJ(GetLastCreatedUnit()), udg_Terrain_Hash)
    endif
    call GroupRemoveUnitSimple(udg_Temp_Unit_1, udg_CI_Dummies)
    // --------------------
    call FlushChildHashtableBJ(GetHandleIdBJ(GetTriggerUnit()), udg_Terrain_Hash)
    // --------------------
    call DestroyGroup(udg_Temp_Group_1)
    call RemoveLocation(udg_Temp_Loc_1)
    // --------------------
    if ( Trig_Contages_insanctus_Terrain_Change_Func015C() ) then
        call DisableTrigger(GetTriggeringTrigger())
    else
    endif
endfunction

//===========================================================================
function InitTrig_Contages_insanctus_Terrain_Change takes nothing returns nothing
    set gg_trg_Contages_insanctus_Terrain_Change=CreateTrigger()
    call DisableTrigger(gg_trg_Contages_insanctus_Terrain_Change)
    call TriggerRegisterAnyUnitEventBJ(gg_trg_Contages_insanctus_Terrain_Change, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddCondition(gg_trg_Contages_insanctus_Terrain_Change, Condition(function Trig_Contages_insanctus_Terrain_Change_Conditions))
    call TriggerAddAction(gg_trg_Contages_insanctus_Terrain_Change, function Trig_Contages_insanctus_Terrain_Change_Actions)
endfunction

function LK_InitTriggers takes nothing returns nothing
    call InitTrig_DW_Initialize()
    call InitTrig_Distortion_Wave()
    call InitTrig_DW_Ground_Effects()
    call InitTrig_DW_Burn()
    call InitTrig_DR_Initialize()
    call InitTrig_Distort_Reality()
    call InitTrig_DR_Loop()
    call InitTrig_FH_Init_Hash()
    call InitTrig_FH_Increase_Level()
    call InitTrig_Frostmournes_Hunger()
    call InitTrig_FH_Loop()
    call InitTrig_FH_Knockback()
    call InitTrig_FH_Freeze()
    call InitTrig_FH_Attack()
    call InitTrig_FH_Pick_Units()
    call InitTrig_MI_Initialize()
    call InitTrig_Mens_Imperium()
    call InitTrig_MI_Loop()
    call InitTrig_NW_Initialize()
    call InitTrig_Northrends_Wrath()
    call InitTrig_NW_Loop()
    call InitTrig_Contages_Insanctus_Initialize()
    call InitTrig_Contages_Insanctus_Activate()
    call InitTrig_Contages_Insanctus_Deactivate()
    call InitTrig_Contages_Insanctus_Pulse()
    call InitTrig_Contages_Insanctus_SFX_Move()
    call InitTrig_Contages_Insanctus_Dummy_SFX_Remove()
    call InitTrig_Contages_Insanctus_Freeze()
    call InitTrig_Contages_insanctus_Terrain_Change()
endfunction

function LK_Limit takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0LK', 1)
        set i = i + 1
    endloop
endfunction


//===========================================================================
//  Kyrestia the Firstborne - spells from "Forbidden Spell Pack 2.5" by -Berz- (rewritten with locals)
//===========================================================================
function KY_HammersWrath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local real dmg = 4.0 * GetUnitAbilityLevel(c, 'A0K1') * GetHeroInt(c, true)
    local unit h = CreateUnit(GetOwningPlayer(c), 'h0K1', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(h, 'BTLF', 0.85)
    call SetUnitVertexColor(h, 255, 255, 0, 76)
    call SetUnitFlyHeight(h, 75.0, 800.0)
    call SetUnitFacingTimed(h, 180.0, 0.20)
    call PauseUnit(t, true)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\ReviveHuman\\ReviveHuman.mdl", GetUnitX(t), GetUnitY(t)))
    call TriggerSleepAction(0.80)
    call PauseUnit(t, false)
    if GetWidgetLife(t) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", t, "origin"))
        call UnitDamageTarget(c, t, dmg, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set c = null
    set t = null
    set h = null
endfunction

function KY_SilentShout takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0K2')
    local unit d
    call TriggerSleepAction(0.0)
    set d = CreateUnit(GetOwningPlayer(c), 'h0K0', GetUnitX(c), GetUnitY(c), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 1.5)
    call UnitAddAbility(d, 'A0K3')
    call SetUnitAbilityLevel(d, 'A0K3', lv)
    call IssuePointOrder(d, "silence", GetUnitX(c), GetUnitY(c))
    set c = null
    set d = null
endfunction

function KY_BlessedHammer takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0K4')
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local real a = Atan2(GetSpellTargetY() - y0, GetSpellTargetX() - x0)
    local integer k = 1
    local real x
    local real y
    local unit d
    call SetUnitFacing(c, a * bj_RADTODEG)
    loop
        exitwhen k > 10
        call TriggerSleepAction(0.0)
        set x = x0 + 100.0 * k * Cos(a)
        set y = y0 + 100.0 * k * Sin(a)
        set d = CreateUnit(p, 'h0K2', x, y, 0.0)
        call UnitApplyTimedLife(d, 'BTLF', 1.0)
        call UnitAddAbility(d, 'A0K5')
        call SetUnitAbilityLevel(d, 'A0K5', lv)
        call IssueImmediateOrder(d, "thunderclap")
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl", x, y))
        set k = k + 1
    endloop
    set c = null
    set d = null
endfunction

function KY_GodsBlessing takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local boolean holy = GetRandomInt(1, 100) <= 50
    local effect e = null
    local group g = CreateGroup()
    local unit u
    if holy then
        call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
        call SetUnitInvulnerable(c, true)
        set e = AddSpecialEffectTarget("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", c, "origin")
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", c, "origin"))
    endif
    call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_LIFE) + 400.0)
    call UnitRemoveBuffs(c, false, true)
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 400.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if u != c and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(c)) then
            call SetUnitState(u, UNIT_STATE_LIFE, GetUnitState(u, UNIT_STATE_LIFE) + 90.0)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\FaerieDragonMissile\\FaerieDragonMissile.mdl", u, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Transmute\\GoldBottleMissile.mdl", u, "chest"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if holy then
        call TriggerSleepAction(7.0)
        call SetUnitInvulnerable(c, false)
        call DestroyEffect(e)
    endif
    set c = null
    set e = null
endfunction

function KY_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0K1' then
        call KY_HammersWrath()
    elseif id == 'A0K2' then
        call KY_SilentShout()
    elseif id == 'A0K4' then
        call KY_BlessedHammer()
    elseif id == 'A0K6' then
        call KY_GodsBlessing()
    endif
endfunction

function KY_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KY_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0KY', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Magni Bronzebeard and Xal'atath - spells from "DD Universal Pack v5.1c" by Dark_Dragon,
//  rewritten for 1.24 (the pack itself needs the 1.30 natives)
//===========================================================================
function DX_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function DX_InMap takes real x, real y returns boolean
    return x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
endfunction

function DX_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, 'h0D0', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function DX_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

//---------------------------------------------------------------- Magni: Instinct Flash
function MG_FlashTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group hit = LoadGroupHandle(DX_HT, k, 1)
    local real vx = LoadReal(DX_HT, k, 2)
    local real vy = LoadReal(DX_HT, k, 3)
    local real dmg = LoadReal(DX_HT, k, 4)
    local integer n = LoadInteger(DX_HT, k, 5)
    local real x = GetUnitX(c) + vx
    local real y = GetUnitY(c) + vy
    local player p = GetOwningPlayer(c)
    local group g
    local unit u
    if n <= 0 or GetWidgetLife(c) <= 0.405 or not DX_InMap(x, y) or IsTerrainPathable(x, y, PATHING_TYPE_WALKABILITY) then
        call SetUnitPathing(c, true)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        call SetUnitTimeScale(c, 1.0)
        call DestroyEffect(LoadEffectHandle(DX_HT, k, 6))
        call DestroyGroup(hit)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SetUnitX(c, x)
        call SetUnitY(c, y)
        call SaveInteger(DX_HT, k, 5, n - 1)
        if ModuloInteger(n, 3) == 0 then
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
        endif
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, 135.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                call GroupAddUnit(hit, u)
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", u, "chest"))
                call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set t = null
    set c = null
    set hit = null
endfunction

function MG_Flash takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0M1')
    local real dx = GetSpellTargetX() - GetUnitX(c)
    local real dy = GetSpellTargetY() - GetUnitY(c)
    local real d = SquareRoot(dx * dx + dy * dy)
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real dmg = 175.0
    if lv == 2 then
        set dmg = 285.0
    elseif lv >= 3 then
        set dmg = 400.0
    endif
    if d < 1.0 then
        set d = 1.0
    endif
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, CreateGroup())
    call SaveReal(DX_HT, k, 2, dx / d * 75.0)
    call SaveReal(DX_HT, k, 3, dy / d * 75.0)
    call SaveReal(DX_HT, k, 4, dmg)
    call SaveInteger(DX_HT, k, 5, R2I(d / 75.0))
    call SaveEffectHandle(DX_HT, k, 6, AddSpecialEffectTarget("Abilities\\Weapons\\ZigguratMissile\\ZigguratMissile.mdl", c, "origin"))
    call SetUnitPathing(c, false)
    call SetUnitFacing(c, Atan2(dy, dx) * bj_RADTODEG)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 1.5)
    call TimerStart(t, 0.03, true, function MG_FlashTick)
    set c = null
    set t = null
endfunction

//---------------------------------------------------------------- Magni: Nature Blessing
function MG_BlessTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit u = LoadUnitHandle(DX_HT, k, 0)
    local integer h = GetHandleId(u)
    local integer n = LoadInteger(DX_HT, h, 21) - 1
    local real life = GetWidgetLife(u)
    if n <= 0 or life <= 0.405 then
        call UnitRemoveAbility(u, 'A0M6')
        call DestroyEffect(LoadEffectHandle(DX_HT, h, 23))
        call RemoveSavedInteger(DX_HT, h, 21)
        call RemoveSavedReal(DX_HT, h, 22)
        call RemoveSavedHandle(DX_HT, h, 23)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SaveInteger(DX_HT, h, 21, n)
        call SetWidgetLife(u, life + (GetUnitState(u, UNIT_STATE_MAX_LIFE) - life) * LoadReal(DX_HT, h, 22))
    endif
    set t = null
    set u = null
endfunction

function MG_Bless takes unit u, integer lv returns nothing
    local integer h = GetHandleId(u)
    local timer t
    if LoadInteger(DX_HT, h, 21) > 0 then
        call SaveInteger(DX_HT, h, 21, 20)
        if lv > GetUnitAbilityLevel(u, 'A0M6') then
            call SetUnitAbilityLevel(u, 'A0M6', lv)
            call SaveReal(DX_HT, h, 22, (3.0 + 2.0 * lv) * 0.005)
        endif
        return
    endif
    call UnitAddAbility(u, 'A0M6')
    call SetUnitAbilityLevel(u, 'A0M6', lv)
    call SaveInteger(DX_HT, h, 21, 20)
    call SaveReal(DX_HT, h, 22, (3.0 + 2.0 * lv) * 0.005)
    call SaveEffectHandle(DX_HT, h, 23, AddSpecialEffectTarget("Spells\\NatureBlessing\\GaiaShield.mdx", u, "origin"))
    set t = CreateTimer()
    call SaveUnitHandle(DX_HT, GetHandleId(t), 0, u)
    call TimerStart(t, 0.5, true, function MG_BlessTick)
    set t = null
endfunction

function MG_MissileTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group ms = LoadGroupHandle(DX_HT, k, 1)
    local integer n = LoadInteger(DX_HT, k, 2) + 1
    local integer lv = LoadInteger(DX_HT, k, 3)
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local group g = CreateGroup()
    local unit u
    call SaveInteger(DX_HT, k, 2, n)
    if n > 12 and n < 37 then
        call GroupAddGroup(ms, g)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if n == 13 then
                call SetUnitFlyHeight(u, 150.0, 200.0)
            endif
            call SetUnitX(u, GetUnitX(u) + (cx - GetUnitX(u)) / (37 - n))
            call SetUnitY(u, GetUnitY(u) + (cy - GetUnitY(u)) / (37 - n))
        endloop
    elseif n >= 37 then
        loop
            set u = FirstOfGroup(ms)
            exitwhen u == null
            call GroupRemoveUnit(ms, u)
            call RemoveUnit(u)
        endloop
        call DestroyGroup(ms)
        call DestroyEffect(AddSpecialEffect("Spells\\NatureBlessing\\NatureExplosion.mdx", cx, cy))
        call GroupEnumUnitsInRange(g, cx, cy, 250.0 + 50.0 * lv, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(c)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
                call MG_Bless(u, lv)
            endif
        endloop
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    set g = null
    set t = null
    set c = null
    set ms = null
endfunction

function MG_Blessing takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group ms = CreateGroup()
    local integer i = 0
    local real a
    local real r
    local real x
    local real y
    local unit m
    loop
        exitwhen i >= 12
        set a = GetRandomReal(0.0, 6.2832)
        set r = GetRandomReal(400.0, 600.0)
        set x = GetUnitX(c) + r * Cos(a)
        set y = GetUnitY(c) + r * Sin(a)
        if not DX_InMap(x, y) then
            set x = GetUnitX(c)
            set y = GetUnitY(c)
        endif
        set m = CreateUnit(GetOwningPlayer(c), 'h0D1', x, y, a * bj_RADTODEG + 180.0)
        call SetUnitFlyHeight(m, GetRandomReal(50.0, 250.0), 500.0)
        call GroupAddUnit(ms, m)
        set i = i + 1
    endloop
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, ms)
    call SaveInteger(DX_HT, k, 2, 0)
    call SaveInteger(DX_HT, k, 3, GetUnitAbilityLevel(c, 'A0M2'))
    call TimerStart(t, 0.03, true, function MG_MissileTick)
    set c = null
    set t = null
    set ms = null
    set m = null
endfunction

//---------------------------------------------------------------- Magni: Algid Aura (passive)
function MG_AlgidPulse takes unit h, integer lv returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(h)
    local real aoe = 600.0
    local real dmg = 15.0
    if lv == 2 then
        set aoe = 650.0
        set dmg = 25.0
    elseif lv >= 3 then
        set aoe = 725.0
        set dmg = 35.0
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(h), GetUnitY(h), aoe, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Weapons\\ZigguratFrostMissile\\ZigguratFrostMissile.mdl", u, "head"))
            call DX_Cast(p, u, 'A0M7', lv, "slow")
            call DX_Spell(h, u, dmg)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function MG_AlgidTick takes nothing returns nothing
    local group g = CreateGroup()
    local unit h
    local integer lv
    local real tm
    local real per
    call GroupAddGroup(DX_Algid, g)
    loop
        set h = FirstOfGroup(g)
        exitwhen h == null
        call GroupRemoveUnit(g, h)
        set lv = GetUnitAbilityLevel(h, 'A0M3')
        if GetWidgetLife(h) > 0.405 and lv > 0 then
            set tm = LoadReal(DX_HT, GetHandleId(h), 30) + 0.5
            set per = 5.0
            if lv >= 3 then
                set per = 4.0
            endif
            if tm >= per then
                set tm = 0.0
                call MG_AlgidPulse(h, lv)
            endif
            call SaveReal(DX_HT, GetHandleId(h), 30, tm)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

function MG_Learn takes nothing returns nothing
    if GetLearnedSkill() == 'A0M3' then
        call GroupAddUnit(DX_Algid, GetTriggerUnit())
    endif
endfunction

//---------------------------------------------------------------- Magni: Electrolix Zap (ultimate)
function MG_Zap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real aoe = 650.0
    local group g = CreateGroup()
    local group z = CreateGroup()
    local unit u
    local effect bolt = null
    local lightning array ls
    local integer m = 0
    local integer i = 0
    local real r
    local real a
    local real dmg = 300.0
    call DestroyEffect(AddSpecialEffect("Lightning\\Great Lightning.mdx", x, y))
    call DestroyEffect(AddSpecialEffect("war3mapImported\\MagniHammer.mdx", x, y))
    call TerrainDeformCrater(x, y, aoe, 200.0, 1000, false)
    loop
        exitwhen i >= 14
        set r = SquareRoot(GetRandomReal(0.0, aoe * aoe))
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(bolt)
        set bolt = AddSpecialEffect("Doodads\\Cinematic\\Lightningbolt\\Lightningbolt.mdl", x + r * Cos(a), y + r * Sin(a))
        if i == 4 then
            call GroupEnumUnitsInRange(g, x, y, aoe, null)
            loop
                set u = FirstOfGroup(g)
                exitwhen u == null
                call GroupRemoveUnit(g, u)
                if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and IsUnitVisible(u, p) then
                    call GroupAddUnit(z, u)
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\LightningShield\\LightningShieldTarget.mdl", u, "origin"))
                endif
            endloop
        elseif i == 8 then
            if CountUnitsInGroup(z) > 0 then
                set dmg = RMinBJ(2400.0 / CountUnitsInGroup(z), 300.0)
            endif
            loop
                set u = FirstOfGroup(z)
                exitwhen u == null
                call GroupRemoveUnit(z, u)
                if GetWidgetLife(u) > 0.405 then
                    set ls[m] = AddLightningEx("CLPB", true, GetUnitX(u) + GetRandomReal(-250.0, 250.0), GetUnitY(u) + GetRandomReal(-250.0, 250.0), 1000.0, GetUnitX(u), GetUnitY(u), 60.0)
                    set m = m + 1
                    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", u, "origin"))
                    if dmg >= GetWidgetLife(u) and not IsUnitType(u, UNIT_TYPE_HERO) then
                        call SetUnitExploded(u, true)
                    endif
                    call DX_Spell(c, u, dmg)
                    if GetWidgetLife(u) > 0.405 then
                        call DX_Cast(p, u, 'Apg2', 1, "purge")
                    endif
                endif
            endloop
        elseif i == 11 then
            loop
                exitwhen m <= 0
                set m = m - 1
                call DestroyLightning(ls[m])
                set ls[m] = null
            endloop
        endif
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    loop
        exitwhen m <= 0
        set m = m - 1
        call DestroyLightning(ls[m])
        set ls[m] = null
    endloop
    call DestroyEffect(bolt)
    call DestroyGroup(g)
    call DestroyGroup(z)
    set g = null
    set z = null
    set bolt = null
    set c = null
endfunction

//---------------------------------------------------------------- Xal'atath: Shadow Crossing
function XA_Clone takes unit c, unit t, integer lv returns nothing
    local unit k = CreateUnit(GetOwningPlayer(c), GetUnitTypeId(t), GetUnitX(t), GetUnitY(t), GetUnitFacing(t))
    call SetUnitVertexColor(k, 120, 60, 200, 170)
    call UnitAddType(k, UNIT_TYPE_SUMMONED)
    call UnitApplyTimedLife(k, 'BTLF', 20.0)
    call UnitAddAbility(k, 'A0X6')
    call SetUnitAbilityLevel(k, 'A0X6', lv)
    call DX_Cast(GetOwningPlayer(c), k, 'A0X5', 1, "cripple")
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", k, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Spells\\ShadowCrossing\\SkullBuff.mdx", k, "overhead"))
    set k = null
endfunction

function XA_Shadow takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local integer lv = GetUnitAbilityLevel(c, 'A0X1')
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real aoe = 375.0
    local real dmg = 60.0
    local real mul = 2.25
    local real d
    local integer i = 0
    local group g = CreateGroup()
    local unit u
    if lv == 2 then
        set aoe = 425.0
        set dmg = 100.0
        set mul = 3.0
    elseif lv >= 3 then
        set aoe = 485.0
        set dmg = 160.0
        set mul = 4.0
    endif
    call DestroyEffect(AddSpecialEffect("Spells\\ShadowCrossing\\DarkNova.mdx", x, y))
    loop
        exitwhen i >= 8
        call DestroyEffect(AddSpecialEffect("Spells\\ShadowCrossing\\DarkPillar.mdx", x + aoe * 0.7 * Cos(i * 0.7854), y + aoe * 0.7 * Sin(i * 0.7854)))
        set i = i + 1
    endloop
    call TriggerSleepAction(0.35)
    call GroupEnumUnitsInRange(g, x, y, aoe, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if DX_Ok(u, p) then
            set d = dmg
            if IsUnitType(u, UNIT_TYPE_HERO) and GetHeroInt(c, true) > GetHeroInt(u, true) then
                set d = d + mul * (GetHeroInt(c, true) - GetHeroInt(u, true))
            endif
            call DestroyEffect(AddSpecialEffectTarget("Spells\\ShadowCrossing\\DeathMark.MDX", u, "origin"))
            call DX_Spell(c, u, d)
            if GetWidgetLife(u) <= 0.405 then
                if not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) then
                    call XA_Clone(c, u, lv)
                endif
            else
                call DX_Cast(p, u, 'A0X4', lv, "slow")
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//---------------------------------------------------------------- Xal'atath: Summon Voidwalkers
function XA_Summon takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0X2')
    local integer i = 0
    local integer id
    local real a
    local real r
    local real x
    local real y
    local unit u
    loop
        exitwhen i >= 3
        set id = 'n0X1'
        if lv == 2 then
            set id = 'n0X2'
        elseif lv >= 3 then
            set id = 'n0X2'
            if i == 0 then
                set id = 'n0X3'
            endif
        endif
        set a = GetRandomReal(0.0, 6.2832)
        set r = GetRandomReal(100.0, 300.0)
        set x = GetUnitX(c) + r * Cos(a)
        set y = GetUnitY(c) + r * Sin(a)
        if not DX_InMap(x, y) then
            set x = GetUnitX(c)
            set y = GetUnitY(c)
        endif
        set u = CreateUnit(GetOwningPlayer(c), id, x, y, GetUnitFacing(c))
        call UnitAddType(u, UNIT_TYPE_SUMMONED)
        call UnitApplyTimedLife(u, 'BTLF', 40.0)
        call DestroyEffect(AddSpecialEffect("Spells\\SummonSkeletons\\NecroticBlast.mdx", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
        set i = i + 1
    endloop
    set c = null
    set u = null
endfunction

//---------------------------------------------------------------- Xal'atath: Void Blades
function XA_BladeTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local group bl = LoadGroupHandle(DX_HT, k, 1)
    local real vx = LoadReal(DX_HT, k, 2)
    local real vy = LoadReal(DX_HT, k, 3)
    local integer n = LoadInteger(DX_HT, k, 4) - 1
    local real dmg = LoadReal(DX_HT, k, 5)
    local integer lv = LoadInteger(DX_HT, k, 6)
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local group e = CreateGroup()
    local group hit
    local unit b
    local unit u
    local real x
    local real y
    call SaveInteger(DX_HT, k, 4, n)
    call GroupAddGroup(bl, g)
    loop
        set b = FirstOfGroup(g)
        exitwhen b == null
        call GroupRemoveUnit(g, b)
        set hit = LoadGroupHandle(DX_HT, GetHandleId(b), 40)
        set x = GetUnitX(b) + vx
        set y = GetUnitY(b) + vy
        if n <= 0 or not DX_InMap(x, y) then
            call GroupRemoveUnit(bl, b)
            call DestroyGroup(hit)
            call FlushChildHashtable(DX_HT, GetHandleId(b))
            call RemoveUnit(b)
        else
            call SetUnitX(b, x)
            call SetUnitY(b, y)
            call GroupEnumUnitsInRange(e, x, y, 100.0, null)
            loop
                set u = FirstOfGroup(e)
                exitwhen u == null
                call GroupRemoveUnit(e, u)
                if DX_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                    call GroupAddUnit(hit, u)
                    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", u, "chest"))
                    call DX_Spell(c, u, dmg)
                    if GetWidgetLife(u) > 0.405 then
                        call SetUnitPosition(u, GetUnitX(u) + vx * 1.5, GetUnitY(u) + vy * 1.5)
                        call DX_Cast(p, u, 'A0X4', lv, "slow")
                    endif
                endif
            endloop
        endif
    endloop
    if FirstOfGroup(bl) == null then
        call DestroyGroup(bl)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    call DestroyGroup(e)
    set g = null
    set e = null
    set t = null
    set c = null
    set bl = null
    set hit = null
endfunction

function XA_Blades takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0X3')
    local real cx = GetUnitX(c)
    local real cy = GetUnitY(c)
    local real a = Atan2(GetSpellTargetY() - cy, GetSpellTargetX() - cx)
    local integer n = 4 + lv
    local integer i = 0
    local real off
    local real x
    local real y
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group bl = CreateGroup()
    local unit b
    loop
        exitwhen i >= n
        set off = -225.0 + 450.0 * i / (n - 1)
        set x = cx + off * Cos(a + 1.5708) + 50.0 * Cos(a)
        set y = cy + off * Sin(a + 1.5708) + 50.0 * Sin(a)
        if DX_InMap(x, y) then
            set b = CreateUnit(GetOwningPlayer(c), 'h0D2', x, y, a * bj_RADTODEG)
            call SetUnitVertexColor(b, 170, 80, 255, 255)
            call SetUnitFlyHeight(b, 60.0, 0.0)
            call SaveGroupHandle(DX_HT, GetHandleId(b), 40, CreateGroup())
            call GroupAddUnit(bl, b)
        endif
        set i = i + 1
    endloop
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveGroupHandle(DX_HT, k, 1, bl)
    call SaveReal(DX_HT, k, 2, 30.0 * Cos(a))
    call SaveReal(DX_HT, k, 3, 30.0 * Sin(a))
    call SaveInteger(DX_HT, k, 4, 40)
    call SaveReal(DX_HT, k, 5, 20.0 + 40.0 * lv)
    call SaveInteger(DX_HT, k, 6, lv)
    call TimerStart(t, 0.03, true, function XA_BladeTick)
    set c = null
    set t = null
    set bl = null
    set b = null
endfunction

//---------------------------------------------------------------- Xal'atath: Black Magic (ultimate)
function XA_StabTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local unit v = LoadUnitHandle(DX_HT, k, 1)
    local group sw = LoadGroupHandle(DX_HT, k, 2)
    local integer n = LoadInteger(DX_HT, k, 3) + 1
    local group g = CreateGroup()
    local unit s
    call SaveInteger(DX_HT, k, 3, n)
    call GroupAddGroup(sw, g)
    loop
        set s = FirstOfGroup(g)
        exitwhen s == null
        call GroupRemoveUnit(g, s)
        if n > 20 and n < 30 then
            call SetUnitX(s, GetUnitX(s) + (GetUnitX(v) - GetUnitX(s)) / (30 - n))
            call SetUnitY(s, GetUnitY(s) + (GetUnitY(v) - GetUnitY(s)) / (30 - n))
        elseif n >= 30 then
            call GroupRemoveUnit(sw, s)
            call RemoveUnit(s)
            if GetWidgetLife(v) > 0.405 then
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
                call DX_Spell(c, v, 60.0)
            endif
        endif
    endloop
    if n >= 30 then
        call DestroyGroup(sw)
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    endif
    call DestroyGroup(g)
    set g = null
    set t = null
    set c = null
    set v = null
    set sw = null
endfunction

function XA_MagicHit takes unit c, unit v returns nothing
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local group sw = CreateGroup()
    local integer i = 0
    local real a = GetRandomReal(0.0, 6.2832)
    local real x
    local real y
    local unit s
    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
    call DX_Spell(c, v, GetUnitState(v, UNIT_STATE_MAX_LIFE) * 0.25)
    if GetWidgetLife(v) > 0.405 then
        call DX_Cast(GetOwningPlayer(c), v, 'A0X8', 1, "entanglingroots")
        loop
            exitwhen i >= 3
            set x = GetUnitX(v) + 300.0 * Cos(a + i * 2.0944)
            set y = GetUnitY(v) + 300.0 * Sin(a + i * 2.0944)
            if not DX_InMap(x, y) then
                set x = GetUnitX(v)
                set y = GetUnitY(v)
            endif
            set s = CreateUnit(GetOwningPlayer(c), 'h0D2', x, y, (a + i * 2.0944) * bj_RADTODEG + 180.0)
            call SetUnitVertexColor(s, 170, 80, 255, 255)
            call SetUnitFlyHeight(s, 120.0, 0.0)
            call GroupAddUnit(sw, s)
            set i = i + 1
        endloop
    endif
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveUnitHandle(DX_HT, k, 1, v)
    call SaveGroupHandle(DX_HT, k, 2, sw)
    call SaveInteger(DX_HT, k, 3, 0)
    call TimerStart(t, 0.03, true, function XA_StabTick)
    set t = null
    set sw = null
    set s = null
endfunction

function XA_MagicTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(DX_HT, k, 0)
    local unit s = LoadUnitHandle(DX_HT, k, 1)
    local unit v = LoadUnitHandle(DX_HT, k, 2)
    local integer n = LoadInteger(DX_HT, k, 3) + 1
    local real dx = GetUnitX(v) - GetUnitX(s)
    local real dy = GetUnitY(v) - GetUnitY(s)
    local real d = SquareRoot(dx * dx + dy * dy)
    call SaveInteger(DX_HT, k, 3, n)
    if GetWidgetLife(v) <= 0.405 or n > 300 or d <= 35.0 then
        call RemoveUnit(s)
        if d <= 35.0 and GetWidgetLife(v) > 0.405 then
            call XA_MagicHit(c, v)
        endif
        call FlushChildHashtable(DX_HT, k)
        call DestroyTimer(t)
    else
        call SetUnitX(s, GetUnitX(s) + dx / d * 30.0)
        call SetUnitY(s, GetUnitY(s) + dy / d * 30.0)
        call SetUnitFacing(s, Atan2(dy, dx) * bj_RADTODEG)
    endif
    set t = null
    set c = null
    set s = null
    set v = null
endfunction

function XA_Magic takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real a = Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c))
    local unit s = CreateUnit(GetOwningPlayer(c), 'h0D2', GetUnitX(c) + 60.0 * Cos(a), GetUnitY(c) + 60.0 * Sin(a), a * bj_RADTODEG)
    call SetUnitVertexColor(s, 170, 80, 255, 255)
    call SetUnitFlyHeight(s, 70.0, 0.0)
    call SaveUnitHandle(DX_HT, k, 0, c)
    call SaveUnitHandle(DX_HT, k, 1, s)
    call SaveUnitHandle(DX_HT, k, 2, v)
    call SaveInteger(DX_HT, k, 3, 0)
    call TimerStart(t, 0.03, true, function XA_MagicTick)
    set c = null
    set v = null
    set t = null
    set s = null
endfunction

//---------------------------------------------------------------- dispatch
function DX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0M1' then
        call MG_Flash()
    elseif id == 'A0M2' then
        call MG_Blessing()
    elseif id == 'A0M4' then
        call MG_Zap()
    elseif id == 'A0X1' then
        call XA_Shadow()
    elseif id == 'A0X2' then
        call XA_Summon()
    elseif id == 'A0X3' then
        call XA_Blades()
    elseif id == 'A0X7' then
        call XA_Magic()
    endif
endfunction

function DX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger l = CreateTrigger()
    local integer i = 0
    set DX_HT = InitHashtable()
    set DX_Algid = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function DX_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(l, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(l, function MG_Learn)
    call TimerStart(CreateTimer(), 0.5, true, function MG_AlgidTick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0MG', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0XA', 1)
        set i = i + 1
    endloop
    set t = null
    set l = null
endfunction


//===========================================================================
//  Blademistress and Zarah'Shar spells (Slash Strike from DD Universal Pack, the rest from
//  Forbidden Spell Pack 2.5), rewritten for 1.24 with local variables
//===========================================================================
function H3_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H3_InMap takes real x, real y returns boolean
    return x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0
endfunction

function H3_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

//---------------------------------------------------------------- Blademistress: Slash Strike
function BM_SlashTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(H3_HT, k, 0)
    local unit v = LoadUnitHandle(H3_HT, k, 1)
    local group hit = LoadGroupHandle(H3_HT, k, 2)
    local real dmg = LoadReal(H3_HT, k, 3)
    local integer n = LoadInteger(H3_HT, k, 4) + 1
    local player p = GetOwningPlayer(c)
    local real dx = GetUnitX(v) - GetUnitX(c)
    local real dy = GetUnitY(v) - GetUnitY(c)
    local real d = SquareRoot(dx * dx + dy * dy)
    local real x
    local real y
    local group g
    local unit u
    call SaveInteger(H3_HT, k, 4, n)
    if d <= 90.0 or n > 40 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405 then
        if d <= 90.0 and GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", c, "origin"))
            call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call IssueTargetOrder(c, "attack", v)
        endif
        call SetUnitPathing(c, true)
        call SetUnitTimeScale(c, 1.0)
        call DestroyGroup(hit)
        call FlushChildHashtable(H3_HT, k)
        call DestroyTimer(t)
    else
        set x = GetUnitX(c) + dx / d * 60.0
        set y = GetUnitY(c) + dy / d * 60.0
        if H3_InMap(x, y) then
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
        call SetUnitFacing(c, Atan2(dy, dx) * bj_RADTODEG)
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, x, y, 120.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if u != v and H3_Ok(u, p) and not IsUnitType(u, UNIT_TYPE_FLYING) and not IsUnitInGroup(u, hit) then
                call GroupAddUnit(hit, u)
                call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", u, "chest"))
                call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set t = null
    set c = null
    set v = null
    set hit = null
endfunction

function BM_Slash takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local integer lv = GetUnitAbilityLevel(c, 'A0B1')
    call SaveUnitHandle(H3_HT, k, 0, c)
    call SaveUnitHandle(H3_HT, k, 1, v)
    call SaveGroupHandle(H3_HT, k, 2, CreateGroup())
    call SaveReal(H3_HT, k, 3, 20.0 + 40.0 * lv)
    call SaveInteger(H3_HT, k, 4, 0)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl", GetUnitX(c), GetUnitY(c)))
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call SetUnitTimeScale(c, 2.0)
    call TimerStart(t, 0.03, true, function BM_SlashTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Bite of Death
function ZS_Bite takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z1')
    local real before = GetWidgetLife(v)
    local real dealt
    local unit d = CreateUnit(GetOwningPlayer(c), 'h0N0', GetUnitX(v), GetUnitY(v), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, 'A0Z5')
    call SetUnitAbilityLevel(d, 'A0Z5', lv)
    call IssueTargetOrder(d, "faeriefire", v)
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", v, "origin"))
    call H3_Spell(c, v, 75.0 * lv)
    set dealt = before - RMaxBJ(GetWidgetLife(v), 0.0)
    if dealt > 0.0 then
        call SetWidgetLife(c, GetWidgetLife(c) + dealt)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
    endif
    set c = null
    set v = null
    set d = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Nether Chains
function ZS_Chains takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z2')
    local integer n = 0
    local integer i
    local unit u
    local group g = CreateGroup()
    local group pick = CreateGroup()
    local player p = GetOwningPlayer(c)
    local lightning array ls
    local integer m
    loop
        exitwhen n >= 6 or GetWidgetLife(c) <= 0.405
        call DestroyEffect(AddSpecialEffect("Spells\\ShadowCrossing\\DarkPillar.mdx", x, y))
        call GroupEnumUnitsInRange(g, x, y, 450.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if H3_Ok(u, p) then
                call GroupAddUnit(pick, u)
            endif
        endloop
        set i = 0
        set m = 0
        loop
            exitwhen i >= lv
            set u = GroupPickRandomUnit(pick)
            exitwhen u == null
            call GroupRemoveUnit(pick, u)
            set ls[m] = AddLightningEx("AFOD", true, x, y, 120.0, GetUnitX(u), GetUnitY(u), 60.0)
            set m = m + 1
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "chest"))
            call H3_Spell(c, u, 25.0 + 10.0 * lv)
            set i = i + 1
        endloop
        call GroupClear(pick)
        call TriggerSleepAction(0.35)
        loop
            exitwhen m <= 0
            set m = m - 1
            call DestroyLightning(ls[m])
            set ls[m] = null
        endloop
        call TriggerSleepAction(0.65)
        set n = n + 1
    endloop
    call DestroyGroup(g)
    call DestroyGroup(pick)
    set g = null
    set pick = null
    set c = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Nether Pulse
function ZS_Pulse takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0Z3')
    local real amt = 10.0 + 40.0 * lv
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Feedback\\SpellBreakerAttack.mdl", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 350.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H3_Ok(u, p) then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", u, "overhead"))
            call SetUnitState(u, UNIT_STATE_MANA, RMaxBJ(0.0, GetUnitState(u, UNIT_STATE_MANA) - amt))
            call H3_Spell(c, u, amt)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//---------------------------------------------------------------- Zarah'Shar: Unholy Execution (ultimate)
function ZS_Execute takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) * 0.85))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", v, "origin"))
    call H3_Spell(c, v, 300.0)
    if GetWidgetLife(v) > 0.405 and GetWidgetLife(v) < GetUnitState(v, UNIT_STATE_MAX_LIFE) * 0.2 then
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Undead\\UndeadDissipate\\UndeadDissipate.mdl", v, "origin"))
        call UnitDamageTarget(c, v, GetWidgetLife(v) + 1000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
    endif
    set c = null
    set v = null
endfunction

//---------------------------------------------------------------- dispatch
function H3_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0B1' then
        call BM_Slash()
    elseif id == 'A0Z1' then
        call ZS_Bite()
    elseif id == 'A0Z2' then
        call ZS_Chains()
    elseif id == 'A0Z3' then
        call ZS_Pulse()
    elseif id == 'A0Z4' then
        call ZS_Execute()
    endif
endfunction

function H3_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H3_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H3_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0DK', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0BM', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0ZS', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Deathrose: Thorn (H0DR) / Bloom (H0DS) stance switch.  The Bloom spells copy the levels of the Thorn
//  spells in the same buttons; the set that does not belong to the current stance is hidden for its owner.
//===========================================================================
function DR_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local boolean alt = GetUnitTypeId(u) == 'H0DS'
    local integer i = 0
    local integer lv
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(DR_G, u)
        set u = null
        return
    endif
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, DR_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, DR_A[i]) == 0 then
                call UnitAddAbility(u, DR_A[i])
                call UnitMakeAbilityPermanent(u, true, DR_A[i])
                call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, DR_A[i]) != lv then
                call SetUnitAbilityLevel(u, DR_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    // no stance switch while Rose Ascendant (Avatar) lasts: the Bloom button is hidden until it ends
    if not alt then
        call SetPlayerAbilityAvailable(p, 'A0R0', GetUnitAbilityLevel(u, 'BHav') == 0)
    endif
    if alt != DR_Alt[pid] then
        set DR_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, DR_S[i], not alt)
            call SetPlayerAbilityAvailable(p, DR_A[i], alt)
            set i = i + 1
        endloop
        if alt then
            call SetPlayerTechMaxAllowed(p, 'H0DR', 0)
        else
            call SetPlayerTechMaxAllowed(p, 'H0DR', 1)
        endif
    endif
    set u = null
endfunction

function DR_Tick takes nothing returns nothing
    call ForGroup(DR_G, function DR_Each)
endfunction

function DR_Enter takes nothing returns nothing
    local integer id = GetUnitTypeId(GetTriggerUnit())
    if id == 'H0DR' or id == 'H0DS' then
        call GroupAddUnit(DR_G, GetTriggerUnit())
    endif
endfunction

function DR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set DR_G = CreateGroup()
    set DR_S[0] = 'A0R1'
    set DR_A[0] = 'A0R5'
    set DR_S[1] = 'A0R2'
    set DR_A[1] = 'A0R6'
    set DR_S[2] = 'A0R3'
    set DR_A[2] = 'A0R7'
    set DR_S[3] = 'A0R4'
    set DR_A[3] = 'A0R8'
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function DR_Enter)
    call TimerStart(CreateTimer(), 0.25, true, function DR_Tick)
    loop
        exitwhen i > 11
        set DR_Alt[i] = false
        call SetPlayerTechMaxAllowed(Player(i), 'H0DR', 1)
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction


//===========================================================================
//  King Varian Wrynn - spells from Forbidden Spell Pack 2.5 (Double Edge, Heroic Strike, Blade Fury,
//  Quick Blades), rewritten for 1.24 with local variables
//===========================================================================
function VR_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, 'h0V0', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function VR_Wave takes player p, real x, real y, real a, integer lv returns nothing
    local unit d = CreateUnit(p, 'h0V0', x, y, a * bj_RADTODEG)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, 'A0V6')
    call SetUnitAbilityLevel(d, 'A0V6', lv)
    call IssuePointOrder(d, "shockwave", x + 500.0 * Cos(a), y + 500.0 * Sin(a))
    set d = null
endfunction

//---------------------------------------------------------------- Q Charge (Double Edge)
function VR_ChargeTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(VR_HT, k, 0)
    local unit v = LoadUnitHandle(VR_HT, k, 1)
    local integer lv = LoadInteger(VR_HT, k, 2)
    local integer n = LoadInteger(VR_HT, k, 3)
    local real a = LoadReal(VR_HT, k, 4)
    local real mx = LoadReal(VR_HT, k, 5)
    local real my = LoadReal(VR_HT, k, 6)
    local player p = GetOwningPlayer(c)
    if n > 0 and GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
        call SetUnitX(c, GetUnitX(c) + (mx - 45.0 * Cos(a) - GetUnitX(c)) / n)
        call SetUnitY(c, GetUnitY(c) + (my - 45.0 * Sin(a) - GetUnitY(c)) / n)
        call SetUnitX(v, GetUnitX(v) + (mx + 45.0 * Cos(a) - GetUnitX(v)) / n)
        call SetUnitY(v, GetUnitY(v) + (my + 45.0 * Sin(a) - GetUnitY(v)) / n)
        if ModuloInteger(n, 2) == 0 then
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(v), GetUnitY(v)))
        endif
        call SaveInteger(VR_HT, k, 3, n - 1)
    else
        call SetUnitPathing(c, true)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        if GetWidgetLife(v) > 0.405 then
            call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
        endif
        if GetWidgetLife(c) > 0.405 and GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", mx, my))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", mx, my))
            call TerrainDeformCrater(mx, my, 250.0, 40.0, 500, false)
            call UnitDamageTarget(c, v, 25.0 + 50.0 * lv, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call VR_Cast(p, v, 'A0V5', lv, "thunderbolt")
            call VR_Wave(p, mx, my, a + 1.5708, lv)
            call VR_Wave(p, mx, my, a - 1.5708, lv)
        endif
        call FlushChildHashtable(VR_HT, k)
        call DestroyTimer(t)
    endif
    set t = null
    set c = null
    set v = null
endfunction

function VR_Charge takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    local real a = Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c))
    call SaveUnitHandle(VR_HT, k, 0, c)
    call SaveUnitHandle(VR_HT, k, 1, v)
    call SaveInteger(VR_HT, k, 2, GetUnitAbilityLevel(c, 'A0V1'))
    call SaveInteger(VR_HT, k, 3, 10)
    call SaveReal(VR_HT, k, 4, a)
    call SaveReal(VR_HT, k, 5, (GetUnitX(c) + GetUnitX(v)) * 0.5)
    call SaveReal(VR_HT, k, 6, (GetUnitY(c) + GetUnitY(v)) * 0.5)
    call SetUnitPathing(c, false)
    call SetUnitAnimation(c, "attack slam")
    call TimerStart(t, 0.03, true, function VR_ChargeTick)
    set c = null
    set v = null
    set t = null
endfunction

//---------------------------------------------------------------- W Heroic Strike
function VR_Disabled takes unit v returns boolean
    return GetUnitAbilityLevel(v, 'BPSE') > 0 or GetUnitAbilityLevel(v, 'BSTN') > 0 or GetUnitAbilityLevel(v, 'BHtc') > 0 or GetUnitAbilityLevel(v, 'Bslo') > 0 or GetUnitAbilityLevel(v, 'Bfro') > 0 or GetUnitAbilityLevel(v, 'BEer') > 0 or GetUnitAbilityLevel(v, 'Bcri') > 0 or GetUnitAbilityLevel(v, 'BUfa') > 0
endfunction

function VR_Strike takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local real dmg = 80.0 * GetUnitAbilityLevel(c, 'A0V2') + GetHeroStr(c, true)
    if VR_Disabled(v) then
        set dmg = dmg * 1.5
    endif
    call SetUnitAnimation(c, "attack slam")
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Stampede\\StampedeMissileDeath.mdl", v, "origin"))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(v), GetUnitY(v)))
    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", v, "chest"))
    call TerrainDeformCrater(GetUnitX(v), GetUnitY(v), 180.0, 30.0, 400, false)
    call UnitDamageTarget(c, v, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
    set c = null
    set v = null
endfunction

//---------------------------------------------------------------- E Blade Fury (passive)
function VR_Attacked takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit a = GetAttacker()
    local integer lv = GetUnitAbilityLevel(c, 'A0V3')
    local real x
    local real y
    local real ang
    if lv > 0 and a != null and IsUnitEnemy(a, GetOwningPlayer(c)) and GetWidgetLife(c) > 0.405 and GetWidgetLife(a) > 0.405 and not IsUnitType(a, UNIT_TYPE_STRUCTURE) and not IsUnitType(a, UNIT_TYPE_FLYING) and GetRandomInt(1, 100) <= 10 + 5 * lv and TimerGetElapsed(VR_Clock) >= LoadReal(VR_HT, GetHandleId(c), 1) then
        set x = GetUnitX(c)
        set y = GetUnitY(c)
        set ang = Atan2(GetUnitY(a) - y, GetUnitX(a) - x)
        if (GetUnitX(a) - x) * (GetUnitX(a) - x) + (GetUnitY(a) - y) * (GetUnitY(a) - y) <= 700.0 * 700.0 then
            call SaveReal(VR_HT, GetHandleId(c), 1, TimerGetElapsed(VR_Clock) + 2.0)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", x, y))
            call SetUnitX(c, GetUnitX(a) - 70.0 * Cos(ang))
            call SetUnitY(c, GetUnitY(a) - 70.0 * Sin(ang))
            call SetUnitFacing(c, ang * bj_RADTODEG)
            call SetUnitAnimation(c, "attack slam")
            call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", a, "chest"))
            call UnitDamageTarget(c, a, 40.0 * lv, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            call TriggerSleepAction(0.2)
            if GetWidgetLife(c) > 0.405 then
                call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", GetUnitX(c), GetUnitY(c)))
                call SetUnitX(c, x)
                call SetUnitY(c, y)
            endif
        endif
    endif
    set c = null
    set a = null
endfunction

function VR_Learn takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if GetLearnedSkill() == 'A0V3' then
        if GetUnitAbilityLevel(c, 'A0V7') == 0 then
            call UnitAddAbility(c, 'A0V7')
            call UnitMakeAbilityPermanent(c, true, 'A0V7')
        endif
        call SetUnitAbilityLevel(c, 'A0V7', GetUnitAbilityLevel(c, 'A0V3'))
    endif
    set c = null
endfunction

//---------------------------------------------------------------- R Twin Blades of Fury (Quick Blades)
function VR_Fury takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local player p = GetOwningPlayer(c)
    local integer i = 0
    local real a
    local effect e1
    local effect e2
    call AddUnitAnimationProperties(c, "upgrade", true)
    call AddUnitAnimationProperties(c, "two", true)
    call VR_Cast(p, v, 'A0V5', 4, "thunderbolt")
    loop
        exitwhen i >= 10 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", GetUnitX(v) + 90.0 * Cos(a), GetUnitY(v) + 90.0 * Sin(a)))
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\HumanBloodLarge0.mdl", v, "chest"))
        call SetUnitFacing(c, Atan2(GetUnitY(v) - GetUnitY(c), GetUnitX(v) - GetUnitX(c)) * bj_RADTODEG)
        call SetUnitAnimation(c, "attack")
        call UnitDamageTarget(c, v, 50.0, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    call UnitAddAbility(c, 'A0V8')
    set e1 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand left")
    set e2 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand right")
    call TriggerSleepAction(20.0)
    call UnitRemoveAbility(c, 'A0V8')
    call DestroyEffect(e1)
    call DestroyEffect(e2)
    call AddUnitAnimationProperties(c, "two", false)
    call AddUnitAnimationProperties(c, "upgrade", false)
    set c = null
    set v = null
    set e1 = null
    set e2 = null
endfunction

//---------------------------------------------------------------- dispatch
function VR_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0V1' then
        call VR_Charge()
    elseif id == 'A0V2' then
        call VR_Strike()
    elseif id == 'A0V4' then
        call VR_Fury()
    endif
endfunction

//===========================================================================
//  Varian Wrynn: Regal Presence (innate) and the trial of the Emperor of Mankind at hero level 10.
//  Object data: vw_data.py, which also generates the VW_Data table of tiers and rewards below.
//
//  Hashtable keys:  hero   0 state (0 none / 1 trial running / 2 done / 3 waiting for him to rise), 1 Emperor
//                   Emperor 5 hero, 6 tier, 7 pure damage
//                   burning unit 10 ticks left, 11 damage per second, 12 source
//===========================================================================
function VW_Data takes nothing returns nothing
    set VW_NT = 7
    set VW_TFood[0] = 0
    set VW_TUnit[0] = 'n0E1'
    set VW_TItem[0] = 'I170'
    set VW_TIn[0] = "How disappointing."
    set VW_TOut[0] = "Be better."
    set VW_TPure[0] = false
    set VW_TFood[1] = 50
    set VW_TUnit[1] = 'n0E2'
    set VW_TItem[1] = 'I171'
    set VW_TIn[1] = "You have made a start."
    set VW_TOut[1] = "You must try harder."
    set VW_TPure[1] = false
    set VW_TFood[2] = 100
    set VW_TUnit[2] = 'n0E3'
    set VW_TItem[2] = 'I172'
    set VW_TIn[2] = "Your first step has succeeded."
    set VW_TOut[2] = "Keep growing."
    set VW_TPure[2] = false
    set VW_TFood[3] = 150
    set VW_TUnit[3] = 'n0E4'
    set VW_TItem[3] = 'I173'
    set VW_TIn[3] = "Mankind is growing."
    set VW_TOut[3] = "Believe in the path you have chosen."
    set VW_TPure[3] = false
    set VW_TFood[4] = 200
    set VW_TUnit[4] = 'n0E5'
    set VW_TItem[4] = 'I174'
    set VW_TIn[4] = "The age of mankind."
    set VW_TOut[4] = "Mankind is fortunate to have you."
    set VW_TPure[4] = true
    set VW_TFood[5] = 250
    set VW_TUnit[5] = 'n0E6'
    set VW_TItem[5] = 'I175'
    set VW_TIn[5] = "The dominion of mankind."
    set VW_TOut[5] = "Young king, you were born to lead mankind - obey your destiny."
    set VW_TPure[5] = true
    set VW_TFood[6] = 300
    set VW_TUnit[6] = 'n0E7'
    set VW_TItem[6] = 'I176'
    set VW_TIn[6] = "BEHOLD THE GLORY OF MANKIND, YOU FALSE GODS!"
    set VW_TOut[6] = "THE GLORY OF MANKIND!"
    set VW_TPure[6] = true
    set VW_NH = 7
    set VW_HId[0] = 'I170'
    set VW_HArm[0] = 0.100
    set VW_HDmg[0] = 0.000
    set VW_HStr[0] = 0.000
    set VW_HAll[0] = 0.000
    set VW_HAArm[0] = 0
    set VW_HADmg[0] = 0
    set VW_HAAs[0] = 0
    set VW_HABld[0] = 2
    set VW_HName[0] = "|cffffcc00Heart of Mankind (I)|r"
    set VW_HId[1] = 'I171'
    set VW_HArm[1] = 0.150
    set VW_HDmg[1] = 0.000
    set VW_HStr[1] = 0.000
    set VW_HAll[1] = 0.000
    set VW_HAArm[1] = 0
    set VW_HADmg[1] = 0
    set VW_HAAs[1] = 0
    set VW_HABld[1] = 1
    set VW_HName[1] = "|cffffcc00Heart of Mankind (II)|r"
    set VW_HId[2] = 'I172'
    set VW_HArm[2] = 0.000
    set VW_HDmg[2] = 0.200
    set VW_HStr[2] = 0.000
    set VW_HAll[2] = 0.000
    set VW_HAArm[2] = 2
    set VW_HADmg[2] = 2
    set VW_HAAs[2] = 0
    set VW_HABld[2] = 0
    set VW_HName[2] = "|cffffcc00Heart of Mankind (III)|r"
    set VW_HId[3] = 'I173'
    set VW_HArm[3] = 0.000
    set VW_HDmg[3] = 0.250
    set VW_HStr[3] = 0.000
    set VW_HAll[3] = 0.000
    set VW_HAArm[3] = 4
    set VW_HADmg[3] = 4
    set VW_HAAs[3] = 0
    set VW_HABld[3] = 0
    set VW_HName[3] = "|cffffcc00Heart of Mankind (IV)|r"
    set VW_HId[4] = 'I174'
    set VW_HArm[4] = 0.000
    set VW_HDmg[4] = 0.000
    set VW_HStr[4] = 0.250
    set VW_HAll[4] = 0.000
    set VW_HAArm[4] = 4
    set VW_HADmg[4] = 4
    set VW_HAAs[4] = 2
    set VW_HABld[4] = 0
    set VW_HName[4] = "|cffffcc00Heart of Mankind (V)|r"
    set VW_HId[5] = 'I175'
    set VW_HArm[5] = 0.000
    set VW_HDmg[5] = 0.000
    set VW_HStr[5] = 0.300
    set VW_HAll[5] = 0.000
    set VW_HAArm[5] = 6
    set VW_HADmg[5] = 6
    set VW_HAAs[5] = 3
    set VW_HABld[5] = 0
    set VW_HName[5] = "|cffffcc00Heart of Mankind (VI)|r"
    set VW_HId[6] = 'I176'
    set VW_HArm[6] = 0.000
    set VW_HDmg[6] = 0.000
    set VW_HStr[6] = 0.000
    set VW_HAll[6] = 0.500
    set VW_HAArm[6] = 10
    set VW_HADmg[6] = 10
    set VW_HAAs[6] = 5
    set VW_HABld[6] = 4
    set VW_HName[6] = "|cffff8000Soul of Mankind|r"
endfunction


function VW_Fix takes unit u, integer ab, integer lv returns nothing
    if lv <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
    else
        if GetUnitAbilityLevel(u, ab) == 0 then
            call UnitAddAbility(u, ab)
            call UnitMakeAbilityPermanent(u, true, ab)
        endif
        if GetUnitAbilityLevel(u, ab) != lv then
            call SetUnitAbilityLevel(u, ab, lv)
        endif
    endif
endfunction

// a bonus of 0..999 carried by three hidden item abilities (ones, tens, hundreds); level k gives (k - 1) x step
function VW_Digits takes unit u, integer a1, integer a2, integer a3, integer v returns nothing
    if v <= 0 then
        call VW_Fix(u, a1, 0)
        call VW_Fix(u, a2, 0)
        call VW_Fix(u, a3, 0)
    else
        call VW_Fix(u, a1, ModuloInteger(v, 10) + 1)
        call VW_Fix(u, a2, ModuloInteger(v / 10, 10) + 1)
        call VW_Fix(u, a3, IMinBJ(v / 100, 9) + 1)
    endif
endfunction

function VW_Back takes group src, group dst returns nothing
    local unit u
    loop
        set u = FirstOfGroup(src)
        exitwhen u == null
        call GroupRemoveUnit(src, u)
        call GroupAddUnit(dst, u)
    endloop
endfunction

function VW_Track takes unit u returns nothing
    if GetUnitTypeId(u) == 'H0VW' then
        if not IsUnitInGroup(u, VW_Heroes) then
            call GroupAddUnit(VW_Heroes, u)
        endif
    endif
endfunction

function VW_OnEnter takes nothing returns nothing
    call VW_Track(GetTriggerUnit())
endfunction

function VW_OnSold takes nothing returns nothing
    call VW_Track(GetSoldUnit())
endfunction

function VW_OnLevel takes nothing returns nothing
    call VW_Track(GetTriggerUnit())
endfunction

function VW_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetItemTypeId(GetManipulatedItem())
    local integer i = 0
    loop
        exitwhen i >= VW_NH
        if id == VW_HId[i] then
            if not IsUnitInGroup(u, VW_Bear) then
                call GroupAddUnit(VW_Bear, u)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- tier 200+: pure damage and burning
function VW_BurnAdd takes unit s, unit v, real dps returns nothing
    local integer k = GetHandleId(v)
    if dps > LoadReal(VW_HT, k, 11) then
        call SaveReal(VW_HT, k, 11, dps)
    endif
    call SaveInteger(VW_HT, k, 10, 3)
    call SaveUnitHandle(VW_HT, k, 12, s)
    if not IsUnitInGroup(v, VW_Burn) then
        call GroupAddUnit(VW_Burn, v)
    endif
endfunction

function VW_OnDamage takes nothing returns nothing
    local unit s
    local unit v
    local real d
    if VW_Hard <= 0 then
        return
    endif
    if VW_Busy then
        return
    endif
    set s = GetEventDamageSource()
    if LoadBoolean(VW_HT, GetHandleId(s), 7) then
        set v = GetTriggerUnit()
        set d = GetEventDamage()
        if d > 0.0 and GetWidgetLife(v) > 0.405 then
            set VW_Busy = true
            call BlzSetEventDamage(0.0)
            call UnitDamageTarget(s, v, d, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            call VW_BurnAdd(s, v, d * 0.150)
            set VW_Busy = false
        endif
        set v = null
    endif
    set s = null
endfunction

//---------------------------------------------------------------- the trial
function VW_Clear takes unit e returns nothing
    local integer k = GetHandleId(e)
    if LoadBoolean(VW_HT, k, 7) then
        set VW_Hard = VW_Hard - 1
        call RemoveSavedBoolean(VW_HT, k, 7)
    endif
    call RemoveSavedHandle(VW_HT, k, 5)
    call RemoveSavedInteger(VW_HT, k, 6)
endfunction

function VW_Start takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer t = 0
    local integer i = 0
    local unit e
    loop
        exitwhen i >= VW_NT
        if food >= VW_TFood[i] then
            set t = i
        endif
        set i = i + 1
    endloop
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), VW_TUnit[t], x, y, a * bj_RADTODEG + 180.0)
    call SaveUnitHandle(VW_HT, GetHandleId(e), 5, h)
    call SaveInteger(VW_HT, GetHandleId(e), 6, t)
    if VW_TPure[t] then
        call SaveBoolean(VW_HT, GetHandleId(e), 7, true)
        set VW_Hard = VW_Hard + 1
    endif
    call TriggerRegisterUnitEvent(VW_TrgDie, e, EVENT_UNIT_DEATH)
    call RemoveGuardPosition(e)
    call SaveInteger(VW_HT, GetHandleId(h), 0, 1)
    call SaveUnitHandle(VW_HT, GetHandleId(h), 1, e)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", x, y))
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    call Msg("|cffffcc00Emperor of Mankind|r comes to test " + GetPlayerName(p) + "'s Varian Wrynn (" + I2S(food) + " food): \"" + VW_TIn[t] + "\"")
    set e = null
endfunction

function VW_OnEmpDeath takes nothing returns nothing
    local unit e = GetTriggerUnit()
    local integer k = GetHandleId(e)
    local unit h = LoadUnitHandle(VW_HT, k, 5)
    local integer t = LoadInteger(VW_HT, k, 6)
    local real x = GetUnitX(e)
    local real y = GetUnitY(e)
    call VW_Clear(e)
    if h != null then
        call SaveInteger(VW_HT, GetHandleId(h), 0, 2)
        call RemoveSavedHandle(VW_HT, GetHandleId(h), 1)
    endif
    call CreateItem(VW_TItem[t], x, y)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", x, y))
    call PingMinimap(x, y, 4.0)
    call Msg("|cffffcc00Emperor of Mankind:|r \"" + VW_TOut[t] + "\"  -  he leaves the " + VW_HName[t] + " behind.")
    set e = null
    set h = null
endfunction

// Varian fell during the trial: the Emperor withdraws and comes back when the king rises again
function VW_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(VW_HT, GetHandleId(h), 1)
    if e != null then
        if GetUnitTypeId(e) != 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", GetUnitX(e), GetUnitY(e)))
            call VW_Clear(e)
            call RemoveUnit(e)
        endif
        call RemoveSavedHandle(VW_HT, GetHandleId(h), 1)
    endif
    call SaveInteger(VW_HT, GetHandleId(h), 0, 3)
    call Msg("|cffffcc00Emperor of Mankind|r withdraws - the trial waits for " + GetPlayerName(GetOwningPlayer(h)) + "'s Varian Wrynn to rise again.")
    set e = null
endfunction

//---------------------------------------------------------------- the rewards
// attribute bonus: applied as a tracked delta on the hero's base stats (hidden item abilities did not stack reliably)
function VW_Stats takes unit u, integer s, integer a, integer n returns nothing
    local integer id = GetHandleId(u)
    local integer ds = s - LoadInteger(VW_HT, id, 20)
    local integer da = a - LoadInteger(VW_HT, id, 21)
    local integer dn = n - LoadInteger(VW_HT, id, 22)
    if not IsUnitType(u, UNIT_TYPE_HERO) then
        return
    endif
    if ds != 0 then
        call SetHeroStr(u, GetHeroStr(u, false) + ds, true)
        call SaveInteger(VW_HT, id, 20, s)
    endif
    if da != 0 then
        call SetHeroAgi(u, GetHeroAgi(u, false) + da, true)
        call SaveInteger(VW_HT, id, 21, a)
    endif
    if dn != 0 then
        call SetHeroInt(u, GetHeroInt(u, false) + dn, true)
        call SaveInteger(VW_HT, id, 22, n)
    endif
endfunction

// the bearer's own bonus (follows the owner's food); also collects the army bonus of every player
function VW_Bearer takes unit u returns boolean
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local integer food = GetPlayerState(p, PLAYER_STATE_RESOURCE_FOOD_USED)
    local integer i = 0
    local real arm = 0.0
    local real dmg = 0.0
    local real st = 0.0
    local real al = 0.0
    local boolean any = false
    loop
        exitwhen i >= VW_NH
        if UnitHasItemOfTypeBJ(u, VW_HId[i]) then
            set any = true
            set arm = arm + VW_HArm[i] * food
            set dmg = dmg + VW_HDmg[i] * food
            set st = st + VW_HStr[i] * food
            set al = al + VW_HAll[i] * food
            if VW_HAArm[i] > VW_WArm[pid] then
                set VW_WArm[pid] = VW_HAArm[i]
            endif
            if VW_HADmg[i] > VW_WDmg[pid] then
                set VW_WDmg[pid] = VW_HADmg[i]
            endif
            if VW_HAAs[i] > VW_WAs[pid] then
                set VW_WAs[pid] = VW_HAAs[i]
            endif
            if VW_HABld[i] > VW_WBld[pid] then
                set VW_WBld[pid] = VW_HABld[i]
            endif
        endif
        set i = i + 1
    endloop
    call VW_Digits(u, 'A4A1', 'A4A2', 'A4A3', R2I(arm))
    call VW_Digits(u, 'A4B1', 'A4B2', 'A4B3', R2I(dmg))
    call VW_Digits(u, 'A4C1', 'A4C2', 'A4C3', R2I(st))
    call VW_Digits(u, 'A4D1', 'A4D2', 'A4D3', R2I(al))
    call VW_Stats(u, R2I(st + al), R2I(al), R2I(al))
    return any
endfunction

// the army bonus: every human unit (not heroes) and every human building of that player
function VW_Sweep takes integer pid returns nothing
    local unit u
    local integer arm = VW_WArm[pid]
    local integer dmg = VW_WDmg[pid]
    local integer spd = VW_WAs[pid]
    local integer bld = VW_WBld[pid]
    call GroupEnumUnitsOfPlayer(VW_Enum, Player(pid), null)
    loop
        set u = FirstOfGroup(VW_Enum)
        exitwhen u == null
        call GroupRemoveUnit(VW_Enum, u)
        if IsUnitRace(u, RACE_HUMAN) and GetWidgetLife(u) > 0.405 then
            if IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                call VW_Fix(u, 'A4E4', bld)
            elseif not IsUnitType(u, UNIT_TYPE_HERO) then
                call VW_Fix(u, 'A4E1', arm)
                call VW_Fix(u, 'A4E2', dmg)
                call VW_Fix(u, 'A4E3', spd)
            endif
        endif
    endloop
endfunction

//---------------------------------------------------------------- one second
function VW_Tick takes nothing returns nothing
    local unit u
    local unit h
    local unit s
    local integer i
    local integer k
    local integer n
    local real dps
    // Regal Presence is rebuilt from scratch every tick
    loop
        set u = FirstOfGroup(VW_Aura)
        exitwhen u == null
        call GroupRemoveUnit(VW_Aura, u)
        call UnitRemoveAbility(u, 'A4V1')
        call UnitRemoveAbility(u, 'A4V2')
    endloop
    loop
        set h = FirstOfGroup(VW_Heroes)
        exitwhen h == null
        call GroupRemoveUnit(VW_Heroes, h)
        if GetUnitTypeId(h) != 0 then
            call GroupAddUnit(VW_Keep, h)
            if GetWidgetLife(h) > 0.405 then
                call GroupEnumUnitsInRange(VW_Enum, GetUnitX(h), GetUnitY(h), 1200.0, null)
                loop
                    set u = FirstOfGroup(VW_Enum)
                    exitwhen u == null
                    call GroupRemoveUnit(VW_Enum, u)
                    if u != h and GetWidgetLife(u) > 0.405 and IsUnitAlly(u, GetOwningPlayer(h)) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) then
                        if not IsUnitInGroup(u, VW_Aura) then
                            call GroupAddUnit(VW_Aura, u)
                            call UnitAddAbility(u, 'A4V1')
                            call UnitAddAbility(u, 'A4V2')
                        endif
                    endif
                endloop
                set k = LoadInteger(VW_HT, GetHandleId(h), 0)
                if k == 1 then
                    // the trial is running: a neutral hostile unit walks home when it goes idle, so send it back
                    set s = LoadUnitHandle(VW_HT, GetHandleId(h), 1)
                    if GetWidgetLife(s) > 0.405 and GetUnitCurrentOrder(s) == 0 then
                        call IssueTargetOrder(s, "attack", h)
                    endif
                elseif k != 2 and GetHeroLevel(h) >= 10 then
                    call VW_Start(h)
                endif
            else
                if LoadInteger(VW_HT, GetHandleId(h), 0) == 1 then
                    call VW_Withdraw(h)
                endif
            endif
        endif
    endloop
    call VW_Back(VW_Keep, VW_Heroes)
    // burning (tier 200+)
    loop
        set u = FirstOfGroup(VW_Burn)
        exitwhen u == null
        call GroupRemoveUnit(VW_Burn, u)
        set k = GetHandleId(u)
        set n = LoadInteger(VW_HT, k, 10) - 1
        set dps = LoadReal(VW_HT, k, 11)
        set s = LoadUnitHandle(VW_HT, k, 12)
        if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and s != null and dps > 0.0 then
            set VW_Busy = true
            call UnitDamageTarget(s, u, dps, true, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            set VW_Busy = false
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Incinerate\\FireLordDeathExplode.mdl", u, "chest"))
        endif
        if n > 0 and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
            call SaveInteger(VW_HT, k, 10, n)
            call GroupAddUnit(VW_Keep, u)
        else
            call RemoveSavedInteger(VW_HT, k, 10)
            call RemoveSavedReal(VW_HT, k, 11)
            call RemoveSavedHandle(VW_HT, k, 12)
        endif
    endloop
    call VW_Back(VW_Keep, VW_Burn)
    // the Hearts: the bearer's own bonus, then the army bonus of every player that changed
    set VW_Phase = VW_Phase + 1
    set i = 0
    loop
        exitwhen i > 11
        set VW_WArm[i] = 0
        set VW_WDmg[i] = 0
        set VW_WAs[i] = 0
        set VW_WBld[i] = 0
        set i = i + 1
    endloop
    loop
        set u = FirstOfGroup(VW_Bear)
        exitwhen u == null
        call GroupRemoveUnit(VW_Bear, u)
        if GetUnitTypeId(u) != 0 then
            if VW_Bearer(u) then
                call GroupAddUnit(VW_Keep, u)
            endif
        endif
    endloop
    call VW_Back(VW_Keep, VW_Bear)
    set i = 0
    loop
        exitwhen i > 11
        set k = VW_WArm[i] + 100 * VW_WDmg[i] + 10000 * VW_WAs[i] + 1000000 * VW_WBld[i]
        if k != VW_PCode[i] then
            set VW_PCode[i] = k
            call VW_Sweep(i)
        else
            if k > 0 and ModuloInteger(VW_Phase, 2) == 0 then
                call VW_Sweep(i)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
    set h = null
    set s = null
endfunction

function VW_Init takes nothing returns nothing
    local trigger t
    set VW_HT = InitHashtable()
    set VW_Heroes = CreateGroup()
    set VW_Aura = CreateGroup()
    set VW_Burn = CreateGroup()
    set VW_Bear = CreateGroup()
    set VW_Keep = CreateGroup()
    set VW_Enum = CreateGroup()
    call VW_Data()
    set VW_TrgDie = CreateTrigger()
    call TriggerAddAction(VW_TrgDie, function VW_OnEmpDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function VW_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function VW_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function VW_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function VW_OnPick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function VW_OnDamage)
    call TimerStart(CreateTimer(), 1.0, true, function VW_Tick)
    set t = null
endfunction


//===========================================================================
//  Kyrestia the Firstborne and Xavius the Nightmare Lord (object data: kx_data.py, which also fills in the numbers)
//
//  Kyrestia  attacks and spells splash; innate Guardian (+armour while allied soldiers are near). At hero level 10
//            Xavius comes to test her with twice his level-10 power; beating him makes her ascend: x1.3 main
//            attribute, Divine Guardian (+armour, +damage, soldiers Bathed in Light: their attacks burn).
//  Xavius    Q Dark Possession, W Shadow Requiem, E Nightmare Feast (critical strikes, +damage per terrified enemy),
//            R Dark Matter; innate Lord of the Night (faster at night, terrifies enemies around him). At hero level 10
//            Kyrestia comes to test him; beating her makes him fall: x1.3 main attribute, 1.2 x size, purple fire,
//            Eternal Night (even faster, stronger terror, allied soldiers Corrupted: double damage, armour 0).
//
//  KX_HT, key = unit handle:
//    hero  0 state (0 none / 1 trial running / 2 ascended or fallen / 3 waiting to rise again), 1 trial boss,
//          2 is a trial boss, 3 boss -> its hero, 4 main attribute bonus, 5..7 fire effects, 8 base scale, 9 dead ticks,
//          10 move speed last set by Lord of the Night
//    unit  20 terror level wanted this tick, 21 armour cut (Corrupted), 22 light effect, 23 corruption effect,
//          24 Shadow Requiem fear left, 25 fear effect, 26 burn ticks, 27 burn per second, 28 burn source,
//          29 first KX_Tick at which it may take Kyrestia's spell splash again
//  KX_OH, key = orb id: 0 kind (1 Dark Possession, 2 Dark Matter), 1 caster, 2 x, 3 y, 4 time left, 5 level,
//    6 radius, 7 orb effect, 10.. ring lightnings / swirl effects, 20 captured group, 21 particle delay,
//    22 swirl angle, 30.. tether lightnings, 46 tether count
//===========================================================================
function KX_Data takes nothing returns nothing
    set KX_CCh[1] = 0.080
    set KX_CMul[1] = 2.000
    set KX_DPDmg[1] = 15.0
    set KX_DPMana[1] = 10.0
    set KX_DPDur[1] = 5.00
    set KX_SRDmg[1] = 40.0
    set KX_CCh[2] = 0.120
    set KX_CMul[2] = 2.250
    set KX_DPDmg[2] = 20.0
    set KX_DPMana[2] = 15.0
    set KX_DPDur[2] = 7.50
    set KX_SRDmg[2] = 80.0
    set KX_CCh[3] = 0.160
    set KX_CMul[3] = 2.500
    set KX_DPDmg[3] = 25.0
    set KX_DPMana[3] = 20.0
    set KX_DPDur[3] = 10.00
    set KX_SRDmg[3] = 120.0
endfunction


function KX_Fix takes unit u, integer ab, integer lv returns nothing
    if lv <= 0 then
        if GetUnitAbilityLevel(u, ab) > 0 then
            call UnitRemoveAbility(u, ab)
        endif
    else
        if GetUnitAbilityLevel(u, ab) == 0 then
            call UnitAddAbility(u, ab)
            call UnitMakeAbilityPermanent(u, true, ab)
        endif
        if GetUnitAbilityLevel(u, ab) != lv then
            call SetUnitAbilityLevel(u, ab, lv)
        endif
    endif
endfunction

// a bonus carried by hidden item abilities, one per decimal digit (a3 = 0: two digits); level k gives (k - 1) x step
function KX_Digits takes unit u, integer a1, integer a2, integer a3, integer v returns nothing
    if v <= 0 then
        call KX_Fix(u, a1, 0)
        call KX_Fix(u, a2, 0)
        if a3 != 0 then
            call KX_Fix(u, a3, 0)
        endif
        return
    endif
    if a3 == 0 then
        set v = IMinBJ(v, 99)
    else
        set v = IMinBJ(v, 999)
    endif
    call KX_Fix(u, a1, ModuloInteger(v, 10) + 1)
    call KX_Fix(u, a2, ModuloInteger(v / 10, 10) + 1)
    if a3 != 0 then
        call KX_Fix(u, a3, v / 100 + 1)
    endif
endfunction

function KX_Night takes nothing returns boolean
    local real t = GetFloatGameState(GAME_STATE_TIME_OF_DAY)
    return t < 6.0 or t >= 18.0
endfunction

// an enemy a spell can hit: alive, not a building, not a dummy
function KX_Foe takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// a soldier: alive, not a hero, not a building, not a dummy
function KX_Troop takes unit u returns boolean
    return GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function KX_Z takes real x, real y returns real
    call MoveLocation(KX_Loc, x, y)
    return GetLocationZ(KX_Loc)
endfunction

// copy a group into KX_A and empty it (units removed from the game come back as null)
function KX_Take takes group g returns integer
    local integer n = BlzGroupGetSize(g)
    local integer i = 0
    loop
        exitwhen i >= n
        set KX_A[i] = BlzGroupUnitAt(g, i)
        set i = i + 1
    endloop
    call GroupClear(g)
    return n
endfunction

function KX_CritText takes unit v, real d returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, I2S(R2I(d)) + "!", 0.025)
    call SetTextTagPos(t, GetUnitX(v), GetUnitY(v), 60.0)
    call SetTextTagColor(t, 190, 70, 255, 255)
    call SetTextTagVelocity(t, 0.0, 0.045)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 2.0)
    call SetTextTagFadepoint(t, 1.3)
    set t = null
endfunction

//---------------------------------------------------------------- Bathed in Light: burning
function KX_BurnAdd takes unit s, unit v, real dps returns nothing
    local integer k = GetHandleId(v)
    if dps > LoadReal(KX_HT, k, 27) or LoadInteger(KX_HT, k, 26) <= 0 then
        call SaveReal(KX_HT, k, 27, dps)
    endif
    call SaveInteger(KX_HT, k, 26, 3)
    call SaveUnitHandle(KX_HT, k, 28, s)
    if not IsUnitInGroup(v, KX_Burn) then
        call GroupAddUnit(KX_Burn, v)
    endif
endfunction

//---------------------------------------------------------------- Kyrestia: splash
function KX_Splash takes unit s, unit v, real amount, boolean spell returns nothing
    local player p = GetOwningPlayer(s)
    local unit u
    local integer n = 0
    call GroupEnumUnitsInRange(KX_Spl, GetUnitX(v), GetUnitY(v), 250.0, null)
    set KX_Busy = true
    loop
        set u = FirstOfGroup(KX_Spl)
        exitwhen u == null
        call GroupRemoveUnit(KX_Spl, u)
        if u != v and n < 10 and KX_Foe(u, p) then
            if not spell then
                call UnitDamageTarget(s, u, amount, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                set n = n + 1
            elseif not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and LoadInteger(KX_HT, GetHandleId(u), 29) <= KX_Tick then
                // spell splash reaches a unit once per 0.48 seconds, so area spells widen instead of multiplying
                call SaveInteger(KX_HT, GetHandleId(u), 29, KX_Tick + 12)
                call UnitDamageTarget(s, u, amount, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                set n = n + 1
            endif
        endif
    endloop
    set KX_Busy = false
    set u = null
endfunction

//---------------------------------------------------------------- Xavius: critical strikes
function KX_CritChance takes unit s, integer lv returns real
    local real c = KX_CCh[lv]
    if KX_Night() then
        if LoadInteger(KX_HT, GetHandleId(s), 0) == 2 then
            set c = c * 5.000
        else
            set c = c * 3.000
        endif
    endif
    return c
endfunction

function KX_OnDamage takes nothing returns nothing
    local unit s
    local unit v
    local unit k
    local real d
    local integer sid
    local integer lv
    local boolean atk
    if KX_Busy then
        return
    endif
    set d = GetEventDamage()
    if d <= 0.0 then
        return
    endif
    set s = GetEventDamageSource()
    set v = GetTriggerUnit()
    set sid = GetUnitTypeId(s)
    set atk = BlzGetEventAttackType() != ATTACK_TYPE_NORMAL
    if sid == 'H0XV' then
        set lv = GetUnitAbilityLevel(s, 'A0H3')
        if lv > 0 then
            if GetRandomReal(0.0, 1.0) < KX_CritChance(s, lv) then
                set d = d * KX_CMul[lv]
                call BlzSetEventDamage(d)
                if atk or d >= 40.0 then
                    call KX_CritText(v, d)
                endif
            endif
        endif
    elseif sid == 'H0KY' or sid == 'h0K2' then
        // her attacks and spells splash; the claps of Blessed Hammer come from dummies
        set k = s
        if sid == 'h0K2' then
            set k = KX_KyOf[GetPlayerId(GetOwningPlayer(s))]
            if k == null or GetUnitTypeId(k) == 0 then
                set k = s
            endif
        endif
        if not IsUnitType(v, UNIT_TYPE_STRUCTURE) and IsUnitEnemy(v, GetOwningPlayer(k)) then
            call KX_Splash(k, v, d * 0.500, sid == 'h0K2' or not atk)
        endif
    elseif IsUnitInGroup(s, KX_CorOld) then
        call BlzSetEventDamage(d * 2.0)
        set d = d * 2.0
    endif
    if atk and IsUnitInGroup(s, KX_LitOld) then
        call KX_BurnAdd(s, v, d * 0.200)
    endif
    set s = null
    set v = null
    set k = null
endfunction

//---------------------------------------------------------------- Shadow Requiem: fear (the unit runs about)
function KX_PanicMove takes unit u returns nothing
    call IssuePointOrder(u, "move", GetUnitX(u) + GetRandomReal(-200.0, 200.0), GetUnitY(u) + GetRandomReal(-200.0, 200.0))
endfunction

function KX_PanicAdd takes unit u, real t returns nothing
    local integer k = GetHandleId(u)
    local real left = LoadReal(KX_HT, k, 24) + t
    if left > 6.0 then
        set left = 6.0
    endif
    call SaveReal(KX_HT, k, 24, left)
    if not IsUnitInGroup(u, KX_Panic) then
        call GroupAddUnit(KX_Panic, u)
        call SaveEffectHandle(KX_HT, k, 25, AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\shadowstrike\\shadowstrike.mdl", u, "overhead"))
        call KX_PanicMove(u)
    endif
endfunction

function KX_PanicStep takes real dt returns nothing
    local integer n = KX_Take(KX_Panic)
    local integer i = 0
    local integer k
    local real left
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            set k = GetHandleId(u)
            set left = LoadReal(KX_HT, k, 24) - dt
            if left > 0.0 and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                call SaveReal(KX_HT, k, 24, left)
                call GroupAddUnit(KX_Panic, u)
                call KX_PanicMove(u)
            else
                call RemoveSavedReal(KX_HT, k, 24)
                call DestroyEffect(LoadEffectHandle(KX_HT, k, 25))
                call RemoveSavedHandle(KX_HT, k, 25)
                if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                    call IssueImmediateOrder(u, "stop")
                endif
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- W Shadow Requiem: waves that spin outwards
function KX_SRMove takes integer dst, integer src returns nothing
    local group g = KX_SRg[dst]
    set KX_SRe[dst] = KX_SRe[src]
    set KX_SRc[dst] = KX_SRc[src]
    set KX_SRx[dst] = KX_SRx[src]
    set KX_SRy[dst] = KX_SRy[src]
    set KX_SRa[dst] = KX_SRa[src]
    set KX_SRr[dst] = KX_SRr[src]
    set KX_SRw[dst] = KX_SRw[src]
    set KX_SRd[dst] = KX_SRd[src]
    set KX_SRg[dst] = KX_SRg[src]
    set KX_SRg[src] = g
    set KX_SRe[src] = null
    set KX_SRc[src] = null
    set g = null
endfunction

function KX_SRCast takes unit c returns nothing
    local integer lv = GetUnitAbilityLevel(c, 'A0H2')
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer i = 0
    local integer w
    loop
        exitwhen i >= 20
        set w = KX_SRn
        set KX_SRn = KX_SRn + 1
        set KX_SRc[w] = c
        set KX_SRx[w] = x
        set KX_SRy[w] = y
        set KX_SRa[w] = 360.0 * (i + 1) / 20
        set KX_SRr[w] = 0.0
        set KX_SRw[w] = 125.0
        set KX_SRd[w] = KX_SRDmg[lv]
        set KX_SRe[w] = AddSpecialEffect("Abilities\\Spells\\Undead\\Possession\\PossessionMissile.mdl", x, y)
        if KX_SRg[w] == null then
            set KX_SRg[w] = CreateGroup()
        endif
        call GroupClear(KX_SRg[w])
        set i = i + 1
    endloop
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", x, y))
endfunction

function KX_SRStep takes nothing returns nothing
    local integer i = 0
    local real a
    local real px
    local real py
    local player p
    local unit u
    loop
        exitwhen i >= KX_SRn
        set KX_SRr[i] = KX_SRr[i] + 28.000
        set KX_SRw[i] = KX_SRw[i] + 6.3000
        set KX_SRa[i] = KX_SRa[i] + 14.400
        set a = KX_SRa[i] * bj_DEGTORAD
        set px = KX_SRx[i] + KX_SRr[i] * Cos(a)
        set py = KX_SRy[i] + KX_SRr[i] * Sin(a)
        call BlzSetSpecialEffectPosition(KX_SRe[i], px, py, KX_Z(px, py) + 40.0)
        call BlzSetSpecialEffectYaw(KX_SRe[i], a)
        call BlzSetSpecialEffectScale(KX_SRe[i], KX_SRw[i] / 125.0)
        if GetUnitTypeId(KX_SRc[i]) != 0 then
            set p = GetOwningPlayer(KX_SRc[i])
            call GroupEnumUnitsInRange(KX_Enum2, px, py, KX_SRw[i], null)
            loop
                set u = FirstOfGroup(KX_Enum2)
                exitwhen u == null
                call GroupRemoveUnit(KX_Enum2, u)
                if not IsUnitInGroup(u, KX_SRg[i]) and KX_Foe(u, p) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) then
                    call GroupAddUnit(KX_SRg[i], u)
                    call UnitDamageTarget(KX_SRc[i], u, KX_SRd[i], false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
                    if GetWidgetLife(u) > 0.405 then
                        call KX_PanicAdd(u, 0.90)
                    endif
                endif
            endloop
        endif
        if KX_SRr[i] >= 1000.0 then
            call DestroyEffect(KX_SRe[i])
            call GroupClear(KX_SRg[i])
            set KX_SRn = KX_SRn - 1
            if i < KX_SRn then
                call KX_SRMove(i, KX_SRn)
            else
                set KX_SRe[i] = null
                set KX_SRc[i] = null
            endif
        else
            set i = i + 1
        endif
    endloop
    set u = null
endfunction

//---------------------------------------------------------------- orbs
function KX_NewOrb takes integer kind, unit c, real x, real y returns integer
    local integer id
    set KX_NextId = KX_NextId + 1
    set id = KX_NextId
    set KX_Oid[KX_On] = id
    set KX_On = KX_On + 1
    call SaveInteger(KX_OH, id, 0, kind)
    call SaveUnitHandle(KX_OH, id, 1, c)
    call SaveReal(KX_OH, id, 2, x)
    call SaveReal(KX_OH, id, 3, y)
    return id
endfunction

//---------------------------------------------------------------- Q Dark Possession: a growing orb that possesses everyone in it
function KX_DPCast takes unit c, real x, real y returns nothing
    local integer lv = GetUnitAbilityLevel(c, 'A0H1')
    local integer id = KX_NewOrb(1, c, x, y)
    local real z = KX_Z(x, y) + 200.0
    local effect e = AddSpecialEffect("war3mapImported\\KX\\BlackHoleSpell.mdl", x, y)
    local lightning l
    local real a
    local real x2
    local real y2
    local integer i = 0
    call BlzSetSpecialEffectZ(e, z)
    call BlzSetSpecialEffectScale(e, 1.00)
    call SaveEffectHandle(KX_OH, id, 7, e)
    call SaveReal(KX_OH, id, 4, KX_DPDur[lv])
    call SaveInteger(KX_OH, id, 5, lv)
    call SaveReal(KX_OH, id, 6, 500.0)
    loop
        exitwhen i >= 12
        set a = i * 30.0 * bj_DEGTORAD
        set x2 = x + 500.0 * Cos(a)
        set y2 = y + 500.0 * Sin(a)
        set l = AddLightningEx("HWSB", true, x, y, z, x2, y2, KX_Z(x2, y2) + 75.0)
        call SetLightningColor(l, 1.0, 0.0, 1.0, 1.0)
        call SaveLightningHandle(KX_OH, id, 10 + i, l)
        set i = i + 1
    endloop
    set e = null
    set l = null
endfunction

function KX_Tether takes integer id, integer n, real x, real y, real z, unit u, boolean foe returns integer
    local lightning l
    if n >= 16 then
        return n
    endif
    set l = AddLightningEx("CLSB", true, x, y, z, GetUnitX(u), GetUnitY(u), KX_Z(GetUnitX(u), GetUnitY(u)) + GetUnitFlyHeight(u) + 75.0)
    if foe then
        call SetLightningColor(l, 1.0, 1.0, 0.0, 1.0)
    else
        call SetLightningColor(l, 0.0, 0.0, 1.0, 1.0)
    endif
    call SaveLightningHandle(KX_OH, id, 30 + n, l)
    set l = null
    return n + 1
endfunction

function KX_DPStep takes integer id, real dt returns boolean
    local unit c = LoadUnitHandle(KX_OH, id, 1)
    local real x = LoadReal(KX_OH, id, 2)
    local real y = LoadReal(KX_OH, id, 3)
    local real t = LoadReal(KX_OH, id, 4) - dt
    local real r = LoadReal(KX_OH, id, 6)
    local integer lv = LoadInteger(KX_OH, id, 5)
    local integer nt = LoadInteger(KX_OH, id, 46)
    local integer na = 0
    local integer ne = 0
    local integer i = 0
    local real z = KX_Z(x, y) + 200.0
    local real dmg
    local real mana
    local real a
    local real x2
    local real y2
    local player p
    local unit u
    loop
        exitwhen i >= nt
        call DestroyLightning(LoadLightningHandle(KX_OH, id, 30 + i))
        set i = i + 1
    endloop
    if t <= 0.0 or GetUnitTypeId(c) == 0 then
        set i = 0
        loop
            exitwhen i >= 12
            call DestroyLightning(LoadLightningHandle(KX_OH, id, 10 + i))
            set i = i + 1
        endloop
        call DestroyEffect(LoadEffectHandle(KX_OH, id, 7))
        call FlushChildHashtable(KX_OH, id)
        set c = null
        return false
    endif
    set p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(KX_Enum2, x, y, r, null)
    loop
        set u = FirstOfGroup(KX_Enum2)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum2, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            if IsUnitEnemy(u, p) then
                call GroupAddUnit(KX_DPE, u)
                set ne = ne + 1
            else
                call GroupAddUnit(KX_DPA, u)
                set na = na + 1
            endif
        endif
    endloop
    // enemies take damage for every ally in the orb, allies regain mana for every enemy in it
    set dmg = KX_DPDmg[lv] * IMinBJ(na, 10) * dt
    set mana = KX_DPMana[lv] * IMinBJ(ne, 10) * dt
    set nt = 0
    loop
        set u = FirstOfGroup(KX_DPE)
        exitwhen u == null
        call GroupRemoveUnit(KX_DPE, u)
        if dmg > 0.0 then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        set nt = KX_Tether(id, nt, x, y, z, u, true)
    endloop
    loop
        set u = FirstOfGroup(KX_DPA)
        exitwhen u == null
        call GroupRemoveUnit(KX_DPA, u)
        if mana > 0.0 and GetUnitState(u, UNIT_STATE_MAX_MANA) > 0.0 then
            call SetUnitState(u, UNIT_STATE_MANA, GetUnitState(u, UNIT_STATE_MANA) + mana)
        endif
        set nt = KX_Tether(id, nt, x, y, z, u, false)
    endloop
    // a unit removed by a death trigger inside the loops would stop FirstOfGroup early: never leave anything behind
    call GroupClear(KX_DPE)
    call GroupClear(KX_DPA)
    call SaveInteger(KX_OH, id, 46, nt)
    set r = r + 50.0 * dt
    call SaveReal(KX_OH, id, 6, r)
    call SaveReal(KX_OH, id, 4, t)
    set i = 0
    loop
        exitwhen i >= 12
        set a = i * 30.0 * bj_DEGTORAD
        set x2 = x + r * Cos(a)
        set y2 = y + r * Sin(a)
        call MoveLightningEx(LoadLightningHandle(KX_OH, id, 10 + i), true, x, y, z, x2, y2, KX_Z(x2, y2) + 75.0)
        if ModuloInteger(KX_Tick, 12) == 0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", x2, y2))
        endif
        set i = i + 1
    endloop
    set c = null
    set u = null
    return true
endfunction

//---------------------------------------------------------------- R Dark Matter: particles
function KX_PMove takes integer dst, integer src returns nothing
    set KX_Pe[dst] = KX_Pe[src]
    set KX_Pc[dst] = KX_Pc[src]
    set KX_Pt[dst] = KX_Pt[src]
    set KX_Px[dst] = KX_Px[src]
    set KX_Py[dst] = KX_Py[src]
    set KX_Pa[dst] = KX_Pa[src]
    set KX_Pdc[dst] = KX_Pdc[src]
    set KX_Pe[src] = null
    set KX_Pc[src] = null
    set KX_Pt[src] = null
endfunction

function KX_PLaunch takes unit c, unit t, real ox, real oy returns nothing
    local integer i = KX_Pn
    set KX_Pn = KX_Pn + 1
    set KX_Pc[i] = c
    set KX_Pt[i] = t
    set KX_Px[i] = ox + GetRandomReal(-125.0, 125.0)
    set KX_Py[i] = oy + GetRandomReal(-125.0, 125.0)
    set KX_Pa[i] = GetRandomReal(-bj_PI, bj_PI)
    set KX_Pdc[i] = 0.0
    set KX_Pe[i] = AddSpecialEffect("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", KX_Px[i], KX_Py[i])
    call BlzSetSpecialEffectScale(KX_Pe[i], 0.50)
    call BlzSetSpecialEffectZ(KX_Pe[i], KX_Z(KX_Px[i], KX_Py[i]) + 100.0)
endfunction

function KX_PStep takes nothing returns nothing
    local integer i = 0
    local real v
    local real a
    local real x
    local real y
    local real ux
    local real uy
    local real h
    local integer rand
    local boolean done
    local player p
    local unit t
    local unit u
    loop
        exitwhen i >= KX_Pn
        set done = true
        set KX_Pdc[i] = KX_Pdc[i] + 6.400
        set KX_Px[i] = KX_Px[i] + 6.400 * Cos(KX_Pa[i])
        set KX_Py[i] = KX_Py[i] + 6.400 * Sin(KX_Pa[i])
        set x = KX_Px[i]
        set y = KX_Py[i]
        // a parabola over the width of the spell
        set v = 4.0 * (400.0 - KX_Pdc[i]) * (KX_Pdc[i] / 400.0) + 100.0
        if v > 0.0 and GetUnitTypeId(KX_Pc[i]) != 0 and GetWidgetLife(KX_Pc[i]) > 0.405 then
            set done = false
            call BlzSetSpecialEffectPosition(KX_Pe[i], x, y, KX_Z(x, y) + v)
            set t = KX_Pt[i]
            if GetUnitTypeId(t) != 0 and GetWidgetLife(t) > 0.405 then
                set a = Atan2(GetUnitY(t) - y, GetUnitX(t) - x)
                if Cos(KX_Pa[i] - a) < Cos(0.1) then
                    if Sin(a - KX_Pa[i]) >= 0.0 then
                        set KX_Pa[i] = KX_Pa[i] + 0.1
                    else
                        set KX_Pa[i] = KX_Pa[i] - 0.1
                    endif
                else
                    set KX_Pa[i] = a
                endif
            endif
            // hit: a random enemy within 70 (3D)
            set p = GetOwningPlayer(KX_Pc[i])
            set t = null
            set rand = 0
            call GroupEnumUnitsInRange(KX_Enum2, x, y, 70.0, null)
            loop
                set u = FirstOfGroup(KX_Enum2)
                exitwhen u == null
                call GroupRemoveUnit(KX_Enum2, u)
                if KX_Foe(u, p) then
                    set ux = GetUnitX(u) - x
                    set uy = GetUnitY(u) - y
                    set h = GetUnitFlyHeight(u) + 50.0 - v
                    if ux * ux + uy * uy + h * h <= 4900.0 then
                        set rand = rand + 1
                        if GetRandomInt(1, rand) == 1 then
                            set t = u
                        endif
                    endif
                endif
            endloop
            if t != null then
                call UnitDamageTarget(KX_Pc[i], t, 90.0, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
                set done = true
            endif
        endif
        if done then
            call DestroyEffect(KX_Pe[i])
            set KX_Pn = KX_Pn - 1
            if i < KX_Pn then
                call KX_PMove(i, KX_Pn)
            else
                set KX_Pe[i] = null
                set KX_Pc[i] = null
                set KX_Pt[i] = null
            endif
        else
            set i = i + 1
        endif
    endloop
    set t = null
    set u = null
endfunction

//---------------------------------------------------------------- R Dark Matter: the orb pulls the enemies in
function KX_DMRelease takes unit u returns nothing
    if GetUnitTypeId(u) != 0 then
        call SetUnitPathing(u, true)
        if GetWidgetLife(u) > 0.405 and IsUnitType(u, UNIT_TYPE_GROUND) then
            call SetUnitPosition(u, GetUnitX(u), GetUnitY(u))
        endif
    endif
endfunction

function KX_DMCast takes unit c, real x, real y returns nothing
    local integer id = KX_NewOrb(2, c, x, y)
    local real z = KX_Z(x, y)
    local real a0 = GetRandomReal(-bj_PI, bj_PI)
    local real a
    local effect e = AddSpecialEffect("war3mapImported\\KX\\BlackHole.mdl", x, y)
    local integer i = 0
    call BlzSetSpecialEffectScale(e, 1.00)
    call SaveEffectHandle(KX_OH, id, 7, e)
    call SaveReal(KX_OH, id, 4, 15.0)
    call SaveReal(KX_OH, id, 21, 0.0)
    call SaveReal(KX_OH, id, 22, a0)
    call SaveGroupHandle(KX_OH, id, 20, CreateGroup())
    loop
        exitwhen i >= 9
        set a = a0 + i * 2.0 * bj_PI / 9.0
        set e = AddSpecialEffect("war3mapImported\\KX\\DeathWave.mdl", x + 125.0 * Cos(a), y + 125.0 * Sin(a))
        call BlzSetSpecialEffectScale(e, 1.25)
        call BlzSetSpecialEffectTimeScale(e, 0.1)
        call BlzSetSpecialEffectZ(e, z + 100.0)
        call BlzSetSpecialEffectYaw(e, a)
        call SaveEffectHandle(KX_OH, id, 10 + i, e)
        set i = i + 1
    endloop
    set e = null
endfunction

function KX_DMStep takes integer id returns boolean
    local unit c = LoadUnitHandle(KX_OH, id, 1)
    local real x = LoadReal(KX_OH, id, 2)
    local real y = LoadReal(KX_OH, id, 3)
    local real t = LoadReal(KX_OH, id, 4) - 0.04
    local real delay = LoadReal(KX_OH, id, 21) - 0.04
    local real ang = LoadReal(KX_OH, id, 22) + 0.1152
    local group g = LoadGroupHandle(KX_OH, id, 20)
    local real z = KX_Z(x, y) + 100.0
    local real a
    local real d
    local real pow
    local real ux
    local real uy
    local integer i = 0
    local integer n
    local integer rand = 0
    local player p
    local unit u
    local unit tgt = null
    if t <= 0.0 or GetUnitTypeId(c) == 0 or GetWidgetLife(c) <= 0.405 then
        set n = KX_Take(g)
        loop
            exitwhen i >= n
            call KX_DMRelease(KX_A[i])
            set i = i + 1
        endloop
        call DestroyGroup(g)
        set i = 0
        loop
            exitwhen i >= 9
            call DestroyEffect(LoadEffectHandle(KX_OH, id, 10 + i))
            set i = i + 1
        endloop
        call DestroyEffect(LoadEffectHandle(KX_OH, id, 7))
        call FlushChildHashtable(KX_OH, id)
        set c = null
        set g = null
        return false
    endif
    loop
        exitwhen i >= 9
        set a = ang + i * 2.0 * bj_PI / 9.0
        call BlzSetSpecialEffectPosition(LoadEffectHandle(KX_OH, id, 10 + i), x + 125.0 * Cos(a), y + 125.0 * Sin(a), z)
        call BlzSetSpecialEffectYaw(LoadEffectHandle(KX_OH, id, 10 + i), a)
        set i = i + 1
    endloop
    set p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(KX_Enum2, x, y, 400.0, null)
    loop
        set u = FirstOfGroup(KX_Enum2)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum2, u)
        if KX_Foe(u, p) then
            set ux = GetUnitX(u)
            set uy = GetUnitY(u)
            set d = SquareRoot((x - ux) * (x - ux) + (y - uy) * (y - uy))
            // the pull is weaker at the edge and spirals a little
            set pow = 19.200 - 19.200 * (d / 400.0) * 0.375
            set a = Atan2(y - uy, x - ux) - (bj_PI / 2.0) * (d / 400.0) * 0.1152
            if not IsUnitInGroup(u, g) then
                call GroupAddUnit(g, u)
                call SetUnitPathing(u, false)
            endif
            if delay <= 0.0 then
                set rand = rand + 1
                if GetRandomInt(1, rand) == 1 then
                    set tgt = u
                endif
            endif
            if d > pow then
                call SetUnitX(u, ux + pow * Cos(a))
                call SetUnitY(u, uy + pow * Sin(a))
            else
                call SetUnitX(u, x)
                call SetUnitY(u, y)
            endif
        endif
    endloop
    // units that escaped or died get their pathing back
    set n = KX_Take(g)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            if KX_Foe(u, p) and IsUnitInRangeXY(u, x, y, 400.0) then
                call GroupAddUnit(g, u)
            else
                call KX_DMRelease(u)
            endif
        endif
        set i = i + 1
    endloop
    if delay <= 0.0 and tgt != null then
        call KX_PLaunch(c, tgt, x, y)
        set delay = GetRandomReal(0.0, 0.50)
    endif
    call SaveReal(KX_OH, id, 4, t)
    call SaveReal(KX_OH, id, 21, delay)
    call SaveReal(KX_OH, id, 22, ang)
    set c = null
    set g = null
    set u = null
    set tgt = null
    return true
endfunction

function KX_Orbs takes nothing returns nothing
    local integer i = 0
    local integer id
    local boolean keep
    loop
        exitwhen i >= KX_On
        set id = KX_Oid[i]
        set keep = true
        if LoadInteger(KX_OH, id, 0) == 2 then
            set keep = KX_DMStep(id)
        elseif ModuloInteger(KX_Tick, 3) == 0 then
            set keep = KX_DPStep(id, 0.12)
        endif
        if keep then
            set i = i + 1
        else
            set KX_On = KX_On - 1
            set KX_Oid[i] = KX_Oid[KX_On]
        endif
    endloop
endfunction

function KX_PanicTick takes nothing returns nothing
    call KX_PanicStep(0.24)
endfunction

function KX_Fast takes nothing returns nothing
    set KX_Tick = KX_Tick + 1
    if KX_SRn > 0 then
        call ExecuteFunc("KX_SRStep")
    endif
    if KX_On > 0 then
        call ExecuteFunc("KX_Orbs")
    endif
    if KX_Pn > 0 then
        call ExecuteFunc("KX_PStep")
    endif
    if ModuloInteger(KX_Tick, 6) == 0 then
        call ExecuteFunc("KX_PanicTick")
    endif
endfunction

function KX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0H1' then
        call KX_DPCast(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY())
    elseif id == 'A0H2' then
        call KX_SRCast(GetTriggerUnit())
    elseif id == 'A0H4' then
        call KX_DMCast(GetTriggerUnit(), GetSpellTargetX(), GetSpellTargetY())
    endif
endfunction

//---------------------------------------------------------------- ascension / fall
// main attribute x1.3: a tracked bonus on the hero's base attribute, so it follows levels and other bonuses
function KX_Primary takes unit h returns nothing
    local integer key = GetHandleId(h)
    local integer pa = BlzGetUnitIntegerField(h, UNIT_IF_PRIMARY_ATTRIBUTE)
    local integer old = LoadInteger(KX_HT, key, 4)
    local integer want
    if pa == 1 then
        set want = R2I((GetHeroStr(h, false) - old) * 0.300)
        if want != old then
            call SetHeroStr(h, GetHeroStr(h, false) + want - old, true)
        endif
    elseif pa == 3 then
        set want = R2I((GetHeroAgi(h, false) - old) * 0.300)
        if want != old then
            call SetHeroAgi(h, GetHeroAgi(h, false) + want - old, true)
        endif
    else
        set want = R2I((GetHeroInt(h, false) - old) * 0.300)
        if want != old then
            call SetHeroInt(h, GetHeroInt(h, false) + want - old, true)
        endif
    endif
    call SaveInteger(KX_HT, key, 4, want)
endfunction

function KX_Evolve takes unit h returns nothing
    local integer key = GetHandleId(h)
    local string who = GetPlayerName(GetOwningPlayer(h))
    local real s
    call SaveInteger(KX_HT, key, 0, 2)
    if GetUnitTypeId(h) == 'H0KY' then
        call UnitRemoveAbility(h, 'A5K0')
        call UnitRemoveAbility(h, 'A5K1')
        call UnitAddAbility(h, 'A5K5')
        call UnitMakeAbilityPermanent(h, true, 'A5K5')
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", h, "origin"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", h, "origin"))
        call Msg("|cffffd700Kyrestia|r (" + who + ") has overcome Xavius and ascends: |cffffcc00Divine Guardian|r - her soldiers are Bathed in Light.")
    else
        call UnitRemoveAbility(h, 'A5X0')
        call UnitAddAbility(h, 'A5X5')
        call UnitMakeAbilityPermanent(h, true, 'A5X5')
        set s = BlzGetUnitRealField(h, UNIT_RF_SCALING_VALUE)
        if s < 0.1 then
            set s = 1.0
        endif
        call SaveReal(KX_HT, key, 8, s)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", h, "origin"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", h, "origin"))
        call Msg("|cffa040ffXavius|r (" + who + ") has slain Kyrestia and falls into darkness: |cffa040ffEternal Night|r - his army is Corrupted.")
    endif
    call KX_Primary(h)
endfunction

//---------------------------------------------------------------- the trials
function KX_Double takes unit e returns nothing
    local integer hp = BlzGetUnitMaxHP(e)
    local integer mp = BlzGetUnitMaxMana(e)
    call SetHeroStr(e, GetHeroStr(e, false) * 2, true)
    call SetHeroAgi(e, GetHeroAgi(e, false) * 2, true)
    call SetHeroInt(e, GetHeroInt(e, false) * 2, true)
    call BlzSetUnitMaxHP(e, hp * 2)
    call BlzSetUnitMaxMana(e, mp * 2)
    call SetUnitState(e, UNIT_STATE_LIFE, hp * 2)
    call SetUnitState(e, UNIT_STATE_MANA, mp * 2)
endfunction

function KX_Learn takes unit e, integer q, integer w, integer x, integer r returns nothing
    local integer i = 0
    loop
        exitwhen i >= 3
        call SelectHeroSkill(e, q)
        call SelectHeroSkill(e, w)
        call SelectHeroSkill(e, x)
        set i = i + 1
    endloop
    call SelectHeroSkill(e, r)
endfunction

function KX_Start takes unit h returns nothing
    local boolean ky = GetUnitTypeId(h) == 'H0KY'
    local player p = GetOwningPlayer(h)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) + 400.0 * Cos(a)
    local real y = GetUnitY(h) + 400.0 * Sin(a)
    local integer bt = 'H0KY'
    local rect r = bj_mapInitialPlayableArea
    local unit e
    if ky then
        set bt = 'H0XV'
    endif
    // stay inside the playable area (a unit outside it is never tracked)
    set x = RMaxBJ(GetRectMinX(r) + 128.0, RMinBJ(GetRectMaxX(r) - 128.0, x))
    set y = RMaxBJ(GetRectMinY(r) + 128.0, RMinBJ(GetRectMaxY(r) - 128.0, y))
    set e = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), bt, x, y, a * bj_RADTODEG + 180.0)
    call SaveBoolean(KX_HT, GetHandleId(e), 2, true)
    call SaveUnitHandle(KX_HT, GetHandleId(e), 3, h)
    call SetHeroLevel(e, 10, false)
    if ky then
        call KX_Learn(e, 'A0H1', 'A0H2', 'A0H3', 'A0H4')
    else
        call KX_Learn(e, 'A0K1', 'A0K2', 'A0K4', 'A0K6')
    endif
    call KX_Double(e)
    call RemoveGuardPosition(e)
    call SaveInteger(KX_HT, GetHandleId(h), 0, 1)
    call SaveUnitHandle(KX_HT, GetHandleId(h), 1, e)
    call PingMinimap(x, y, 4.0)
    call IssueTargetOrder(e, "attack", h)
    if ky then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
        call Msg("|cffa040ffXavius the Nightmare Lord|r rises to test " + GetPlayerName(p) + "'s Kyrestia: \"Your light will drown in my Nightmare!\"")
    else
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x, y))
        call Msg("|cffffd700Kyrestia the Firstborne|r descends to judge " + GetPlayerName(p) + "'s Xavius: \"Your nightmare ends here.\"")
    endif
    set e = null
    set r = null
endfunction

// every death: a beaten challenger makes its hero ascend / fall; any unit drops its effects and timers here, because
// units that explode are removed before the next tick could see them (and a recycled handle must start clean)
function KX_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer k = GetHandleId(u)
    local unit h
    if LoadBoolean(KX_HT, k, 2) then
        set h = LoadUnitHandle(KX_HT, k, 3)
        if h != null and GetUnitTypeId(h) != 0 then
            if LoadInteger(KX_HT, GetHandleId(h), 0) == 1 and LoadUnitHandle(KX_HT, GetHandleId(h), 1) == u then
                call RemoveSavedHandle(KX_HT, GetHandleId(h), 1)
                call KX_Evolve(h)
            endif
        endif
    endif
    if HaveSavedHandle(KX_HT, k, 22) then
        call DestroyEffect(LoadEffectHandle(KX_HT, k, 22))
        call RemoveSavedHandle(KX_HT, k, 22)
    endif
    if HaveSavedHandle(KX_HT, k, 23) then
        call DestroyEffect(LoadEffectHandle(KX_HT, k, 23))
        call RemoveSavedHandle(KX_HT, k, 23)
    endif
    if HaveSavedHandle(KX_HT, k, 25) then
        call DestroyEffect(LoadEffectHandle(KX_HT, k, 25))
        call RemoveSavedHandle(KX_HT, k, 25)
    endif
    if HaveSavedInteger(KX_HT, k, 21) then
        call KX_Digits(u, 'A5XA', 'A5XB', 0, 0)
        call RemoveSavedInteger(KX_HT, k, 21)
    endif
    if GetUnitAbilityLevel(u, 'A5X2') > 0 then
        call UnitRemoveAbility(u, 'A5X2')
        call UnitRemoveAbility(u, 'A5X3')
        call UnitRemoveAbility(u, 'B5X0')
    endif
    call RemoveSavedInteger(KX_HT, k, 20)
    call RemoveSavedReal(KX_HT, k, 24)
    call RemoveSavedInteger(KX_HT, k, 26)
    call RemoveSavedReal(KX_HT, k, 27)
    call RemoveSavedHandle(KX_HT, k, 28)
    call RemoveSavedInteger(KX_HT, k, 29)
    set u = null
    set h = null
endfunction

// the hero fell during the trial: the challenger leaves and comes back when the hero rises again
function KX_Withdraw takes unit h returns nothing
    local unit e = LoadUnitHandle(KX_HT, GetHandleId(h), 1)
    if e != null and GetUnitTypeId(e) != 0 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(e), GetUnitY(e)))
        call FlushChildHashtable(KX_HT, GetHandleId(e))
        call RemoveUnit(e)
    endif
    call RemoveSavedHandle(KX_HT, GetHandleId(h), 1)
    call SaveInteger(KX_HT, GetHandleId(h), 0, 3)
    if GetUnitTypeId(h) == 'H0KY' then
        call Msg("|cffa040ffXavius|r fades back into the Nightmare - he will return when " + GetPlayerName(GetOwningPlayer(h)) + "'s Kyrestia rises again.")
    else
        call Msg("|cffffd700Kyrestia|r withdraws - she will return when " + GetPlayerName(GetOwningPlayer(h)) + "'s Xavius rises again.")
    endif
    set e = null
endfunction

function KX_Ready takes unit e, integer ab returns boolean
    local integer lv = GetUnitAbilityLevel(e, ab)
    if lv <= 0 or BlzGetUnitAbilityCooldownRemaining(e, ab) > 0.0 then
        return false
    endif
    return GetUnitState(e, UNIT_STATE_MANA) >= BlzGetUnitAbilityManaCost(e, ab, lv - 1)
endfunction

// the challenger fights with its full kit
function KX_BossAI takes unit e, unit h returns nothing
    local integer o = GetUnitCurrentOrder(e)
    local real hx = GetUnitX(h)
    local real hy = GetUnitY(h)
    local real d = SquareRoot((hx - GetUnitX(e)) * (hx - GetUnitX(e)) + (hy - GetUnitY(e)) * (hy - GetUnitY(e)))
    if o != 0 and o != OrderId("attack") and o != OrderId("move") and o != OrderId("smart") then
        return
    endif
    if GetUnitTypeId(e) == 'H0XV' then
        if KX_Ready(e, 'A0H4') and d <= 800.0 then
            call IssuePointOrder(e, "channel", hx, hy)
            return
        elseif KX_Ready(e, 'A0H2') and d <= 450.0 then
            call IssueImmediateOrder(e, "thunderclap")
            return
        elseif KX_Ready(e, 'A0H1') and d <= 900.0 then
            call IssuePointOrder(e, "carrionswarm", hx, hy)
            return
        endif
    else
        if KX_Ready(e, 'A0K6') and GetWidgetLife(e) < 0.5 * GetUnitState(e, UNIT_STATE_MAX_LIFE) then
            call IssueImmediateOrder(e, "summongrizzly")
            return
        elseif KX_Ready(e, 'A0K2') and d > 350.0 and d <= 1000.0 then
            call IssuePointOrder(e, "blink", hx, hy)
            return
        elseif KX_Ready(e, 'A0K1') and d <= 700.0 then
            call IssueTargetOrder(e, "chainlightning", h)
            return
        elseif KX_Ready(e, 'A0K4') and d <= 900.0 then
            call IssuePointOrder(e, "carrionswarm", hx, hy)
            return
        endif
    endif
    // a neutral hostile unit walks home when it goes idle: send it back
    if o == 0 then
        call IssueTargetOrder(e, "attack", h)
    endif
endfunction

//---------------------------------------------------------------- every second: the heroes
function KX_KyTick takes unit h returns nothing
    local integer key = GetHandleId(h)
    local boolean evo = LoadInteger(KX_HT, key, 0) == 2
    local player p = GetOwningPlayer(h)
    local real r = 700.0
    local integer n = 0
    local unit u
    set KX_KyOf[GetPlayerId(p)] = h
    if GetWidgetLife(h) <= 0.405 then
        return
    endif
    if evo then
        set r = 1000.0
        call KX_Primary(h)
    endif
    call GroupEnumUnitsInRange(KX_Enum, GetUnitX(h), GetUnitY(h), r, null)
    loop
        set u = FirstOfGroup(KX_Enum)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum, u)
        if KX_Troop(u) and IsUnitAlly(u, p) then
            set n = n + 1
            if evo then
                call GroupAddUnit(KX_LitNew, u)
            endif
        endif
    endloop
    if evo then
        call KX_Fix(h, 'A5K1', 0)
        if n > 0 then
            call KX_Fix(h, 'A5K2', 1)
            call KX_Fix(h, 'A5K3', 1)
        else
            call KX_Fix(h, 'A5K2', 0)
            call KX_Fix(h, 'A5K3', 0)
        endif
    elseif n > 0 then
        call KX_Fix(h, 'A5K1', 1)
    else
        call KX_Fix(h, 'A5K1', 0)
    endif
    set u = null
endfunction

// the fallen Xavius: purple fire in his hands and on his chest
function KX_XvLook takes unit h, boolean on returns nothing
    local integer key = GetHandleId(h)
    if on then
        if not HaveSavedHandle(KX_HT, key, 5) then
            call SaveEffectHandle(KX_HT, key, 5, AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", h, "hand,left"))
            call SaveEffectHandle(KX_HT, key, 6, AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", h, "hand,right"))
            call SaveEffectHandle(KX_HT, key, 7, AddSpecialEffectTarget("Abilities\\Weapons\\AvengerMissile\\AvengerMissile.mdl", h, "chest"))
        endif
    elseif HaveSavedHandle(KX_HT, key, 5) then
        call DestroyEffect(LoadEffectHandle(KX_HT, key, 5))
        call DestroyEffect(LoadEffectHandle(KX_HT, key, 6))
        call DestroyEffect(LoadEffectHandle(KX_HT, key, 7))
        call RemoveSavedHandle(KX_HT, key, 5)
        call RemoveSavedHandle(KX_HT, key, 6)
        call RemoveSavedHandle(KX_HT, key, 7)
    endif
endfunction

function KX_XvTick takes unit h returns nothing
    local integer key = GetHandleId(h)
    local boolean evo = LoadInteger(KX_HT, key, 0) == 2
    local boolean night = KX_Night()
    local player p = GetOwningPlayer(h)
    local integer lvl = 1
    local integer n = 0
    local integer k
    local real spd = GetUnitDefaultMoveSpeed(h)
    local real sc
    local unit u
    if evo then
        set lvl = 2
    endif
    if GetWidgetLife(h) <= 0.405 then
        call KX_Fix(h, 'A5X4', 0)
        call KX_XvLook(h, false)
        return
    endif
    if evo then
        call KX_Primary(h)
        call KX_XvLook(h, true)
        set sc = LoadReal(KX_HT, key, 8) * 1.200
        call SetUnitScale(h, sc, sc, sc)
        call SetUnitVertexColor(h, 175, 120, 230, 255)
    endif
    // Lord of the Night / Eternal Night: faster at night
    if night then
        if evo then
            set spd = spd * 2.000
        else
            set spd = spd * 1.500
        endif
        call KX_Fix(h, 'A5X4', lvl)
    else
        call KX_Fix(h, 'A5X4', 0)
    endif
    if RAbsBJ(LoadReal(KX_HT, key, 10) - spd) > 0.5 then
        call SetUnitMoveSpeed(h, spd)
        call SaveReal(KX_HT, key, 10, spd)
    endif
    // at night every enemy around him is terrified; the fallen Xavius also corrupts the allied soldiers
    call GroupEnumUnitsInRange(KX_Enum, GetUnitX(h), GetUnitY(h), 2000.0, null)
    loop
        set u = FirstOfGroup(KX_Enum)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum, u)
        if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            if IsUnitEnemy(u, p) then
                if night then
                    set n = n + 1
                    set k = GetHandleId(u)
                    if LoadInteger(KX_HT, k, 20) < lvl then
                        call SaveInteger(KX_HT, k, 20, lvl)
                    endif
                    call GroupAddUnit(KX_FearNew, u)
                elseif IsUnitInGroup(u, KX_Panic) then
                    set n = n + 1
                endif
            elseif evo and night and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_HERO) then
                call GroupAddUnit(KX_CorNew, u)
            endif
        endif
    endloop
    // Nightmare Feast: damage for every terrified enemy
    if GetUnitAbilityLevel(h, 'A0H3') > 0 then
        call KX_Digits(h, 'A5XD', 'A5XE', 'A5XF', n * 2)
    else
        call KX_Digits(h, 'A5XD', 'A5XE', 'A5XF', 0)
    endif
    set u = null
endfunction

//---------------------------------------------------------------- every second: who is terrified, corrupted, bathed in light
function KX_ApplyFear takes nothing returns nothing
    local integer n = KX_Take(KX_FearOld)
    local integer i = 0
    local integer lv
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            if IsUnitInGroup(u, KX_FearNew) then
                call GroupAddUnit(KX_FearOld, u)
            else
                call UnitRemoveAbility(u, 'A5X2')
                call UnitRemoveAbility(u, 'A5X3')
                call UnitRemoveAbility(u, 'B5X0')
            endif
        endif
        set i = i + 1
    endloop
    // KX_Take, not FirstOfGroup: a unit removed since it was queued must not stall the group for good
    set n = KX_Take(KX_FearNew)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            set lv = LoadInteger(KX_HT, GetHandleId(u), 20)
            call RemoveSavedInteger(KX_HT, GetHandleId(u), 20)
            if not IsUnitInGroup(u, KX_FearOld) then
                call GroupAddUnit(KX_FearOld, u)
            endif
            call KX_Fix(u, 'A5X2', lv)
            call KX_Fix(u, 'A5X3', lv)
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function KX_ApplyCor takes nothing returns nothing
    local integer n = KX_Take(KX_CorOld)
    local integer i = 0
    local integer k
    local integer cut
    local integer want
    local real a
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            set k = GetHandleId(u)
            if GetUnitTypeId(u) != 0 and IsUnitInGroup(u, KX_CorNew) then
                call GroupAddUnit(KX_CorOld, u)
            else
                if GetUnitTypeId(u) != 0 then
                    call KX_Digits(u, 'A5XA', 'A5XB', 0, 0)
                endif
                call DestroyEffect(LoadEffectHandle(KX_HT, k, 23))
                call RemoveSavedHandle(KX_HT, k, 23)
                call RemoveSavedInteger(KX_HT, k, 21)
            endif
        endif
        set i = i + 1
    endloop
    set n = KX_Take(KX_CorNew)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 then
            set k = GetHandleId(u)
            if not IsUnitInGroup(u, KX_CorOld) then
                call GroupAddUnit(KX_CorOld, u)
                call SaveEffectHandle(KX_HT, k, 23, AddSpecialEffectTarget("Abilities\\Spells\\Undead\\UnholyFrenzy\\UnholyFrenzyTarget.mdl", u, "overhead"))
            endif
            // its armour goes down to 0: the cut follows the armour it would have without it
            set cut = LoadInteger(KX_HT, k, 21)
            set a = BlzGetUnitArmor(u) + cut
            set want = 0
            if a > 0.0 then
                set want = IMinBJ(R2I(a), 99)
            endif
            if want != cut then
                call KX_Digits(u, 'A5XA', 'A5XB', 0, want)
                call SaveInteger(KX_HT, k, 21, want)
            endif
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function KX_ApplyLit takes nothing returns nothing
    local integer n = KX_Take(KX_LitOld)
    local integer i = 0
    local integer k
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            if GetUnitTypeId(u) != 0 and IsUnitInGroup(u, KX_LitNew) then
                call GroupAddUnit(KX_LitOld, u)
            else
                set k = GetHandleId(u)
                call DestroyEffect(LoadEffectHandle(KX_HT, k, 22))
                call RemoveSavedHandle(KX_HT, k, 22)
            endif
        endif
        set i = i + 1
    endloop
    set n = KX_Take(KX_LitNew)
    set i = 0
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null and GetUnitTypeId(u) != 0 and not IsUnitInGroup(u, KX_LitOld) then
            call GroupAddUnit(KX_LitOld, u)
            call SaveEffectHandle(KX_HT, GetHandleId(u), 22, AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", u, "overhead"))
        endif
        set i = i + 1
    endloop
    set u = null
endfunction

function KX_BurnTick takes nothing returns nothing
    local integer n = KX_Take(KX_Burn)
    local integer i = 0
    local integer k
    local integer left
    local real dps
    local unit s
    local unit u
    loop
        exitwhen i >= n
        set u = KX_A[i]
        if u != null then
            set k = GetHandleId(u)
            set left = LoadInteger(KX_HT, k, 26) - 1
            set dps = LoadReal(KX_HT, k, 27)
            set s = LoadUnitHandle(KX_HT, k, 28)
            if GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 and GetUnitTypeId(s) != 0 and dps > 0.0 then
                set KX_Busy = true
                call UnitDamageTarget(s, u, dps, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_FIRE, WEAPON_TYPE_WHOKNOWS)
                set KX_Busy = false
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\ImmolationRed\\ImmolationRedDamage.mdl", u, "chest"))
            endif
            if left > 0 and GetUnitTypeId(u) != 0 and GetWidgetLife(u) > 0.405 then
                call SaveInteger(KX_HT, k, 26, left)
                call GroupAddUnit(KX_Burn, u)
            else
                call RemoveSavedInteger(KX_HT, k, 26)
                call RemoveSavedReal(KX_HT, k, 27)
                call RemoveSavedHandle(KX_HT, k, 28)
            endif
        endif
        set i = i + 1
    endloop
    set s = null
    set u = null
endfunction

function KX_Heroes takes group g, boolean ky returns nothing
    local integer n = KX_Take(g)
    local integer i = 0
    local integer key
    local integer st
    local unit h
    local unit e
    loop
        exitwhen i >= n
        set h = KX_A[i]
        if h != null and GetUnitTypeId(h) != 0 then
            set key = GetHandleId(h)
            set e = null
            if LoadBoolean(KX_HT, key, 2) and GetWidgetLife(h) > 0.405 then
                set e = LoadUnitHandle(KX_HT, key, 3)
                if e != null and GetUnitTypeId(e) != 0 and LoadUnitHandle(KX_HT, GetHandleId(e), 1) != h then
                    set e = null
                endif
            endif
            if LoadBoolean(KX_HT, key, 2) and GetWidgetLife(h) > 0.405 and (e == null or GetUnitTypeId(e) == 0) then
                // a challenger whose hero is gone (removed, left the game): it leaves too
                call FlushChildHashtable(KX_HT, key)
                call RemoveUnit(h)
            elseif LoadBoolean(KX_HT, key, 2) and GetWidgetLife(h) <= 0.405 then
                // a beaten challenger: cleared away a few seconds later
                call SaveInteger(KX_HT, key, 9, LoadInteger(KX_HT, key, 9) + 1)
                if LoadInteger(KX_HT, key, 9) >= 3 then
                    call KX_XvLook(h, false)
                    call FlushChildHashtable(KX_HT, key)
                    call RemoveUnit(h)
                else
                    call GroupAddUnit(g, h)
                endif
            else
                call GroupAddUnit(g, h)
                if ky then
                    call KX_KyTick(h)
                else
                    call KX_XvTick(h)
                endif
                if not LoadBoolean(KX_HT, key, 2) then
                    set st = LoadInteger(KX_HT, key, 0)
                    if GetWidgetLife(h) > 0.405 then
                        if st == 1 then
                            set e = LoadUnitHandle(KX_HT, key, 1)
                            if e == null or GetUnitTypeId(e) == 0 then
                                call SaveInteger(KX_HT, key, 0, 3)
                            elseif GetWidgetLife(e) > 0.405 then
                                call KX_BossAI(e, h)
                            endif
                        elseif st != 2 and GetHeroLevel(h) >= 10 and GetPlayerId(GetOwningPlayer(h)) < 12 then
                            call KX_Start(h)
                        endif
                    elseif st == 1 then
                        call KX_Withdraw(h)
                    endif
                endif
            endif
        endif
        set i = i + 1
    endloop
    set h = null
    set e = null
endfunction

function KX_TickKy takes nothing returns nothing
    call KX_Heroes(KX_Ky, true)
endfunction

function KX_TickXv takes nothing returns nothing
    call KX_Heroes(KX_Xv, false)
endfunction

// every phase in a thread of its own: a big 6v6 fight must not run one thread into the operation limit
function KX_Tick takes nothing returns nothing
    call ExecuteFunc("KX_TickKy")
    call ExecuteFunc("KX_TickXv")
    call ExecuteFunc("KX_ApplyFear")
    call ExecuteFunc("KX_ApplyCor")
    call ExecuteFunc("KX_ApplyLit")
    call ExecuteFunc("KX_BurnTick")
endfunction

//---------------------------------------------------------------- set-up
function KX_Track takes unit u returns nothing
    local integer t = GetUnitTypeId(u)
    // illusions (Mirror of Vanity...) are not heroes for this block: they would start trials of their own
    if IsUnitIllusion(u) then
        return
    endif
    if t == 'H0KY' then
        if not IsUnitInGroup(u, KX_Ky) then
            call GroupAddUnit(KX_Ky, u)
        endif
    elseif t == 'H0XV' then
        if not IsUnitInGroup(u, KX_Xv) then
            call GroupAddUnit(KX_Xv, u)
        endif
    endif
endfunction

function KX_OnEnter takes nothing returns nothing
    call KX_Track(GetTriggerUnit())
endfunction

function KX_OnSold takes nothing returns nothing
    call KX_Track(GetSoldUnit())
endfunction

function KX_Init takes nothing returns nothing
    local trigger t
    local unit u
    set KX_HT = InitHashtable()
    set KX_OH = InitHashtable()
    set KX_Ky = CreateGroup()
    set KX_Xv = CreateGroup()
    set KX_Enum = CreateGroup()
    set KX_Enum2 = CreateGroup()
    set KX_Spl = CreateGroup()
    set KX_DPA = CreateGroup()
    set KX_DPE = CreateGroup()
    set KX_FearOld = CreateGroup()
    set KX_FearNew = CreateGroup()
    set KX_CorOld = CreateGroup()
    set KX_CorNew = CreateGroup()
    set KX_LitOld = CreateGroup()
    set KX_LitNew = CreateGroup()
    set KX_Panic = CreateGroup()
    set KX_Burn = CreateGroup()
    set KX_Loc = Location(0.0, 0.0)
    call KX_Data()
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function KX_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function KX_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SELL)
    call TriggerAddAction(t, function KX_OnSold)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function KX_OnEnter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KX_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DAMAGED)
    call TriggerAddAction(t, function KX_OnDamage)
    call GroupEnumUnitsInRect(KX_Enum, GetPlayableMapRect(), null)
    loop
        set u = FirstOfGroup(KX_Enum)
        exitwhen u == null
        call GroupRemoveUnit(KX_Enum, u)
        call KX_Track(u)
    endloop
    call TimerStart(CreateTimer(), 1.0, true, function KX_Tick)
    call TimerStart(CreateTimer(), 0.04, true, function KX_Fast)
    set t = null
endfunction


function VR_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger a = CreateTrigger()
    local trigger l = CreateTrigger()
    local integer i = 0
    set VR_HT = InitHashtable()
    call VW_Init()
    call KX_Init()
    set VR_Clock = CreateTimer()
    call TimerStart(VR_Clock, 1000000.0, false, null)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function VR_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(a, function VR_Attacked)
    call TriggerRegisterAnyUnitEventBJ(l, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(l, function VR_Learn)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0VW', 1)
        set i = i + 1
    endloop
    set t = null
    set a = null
    set l = null
endfunction


//===========================================================================
//  Ragnok Bloodreaver: Taste of Death (Forbidden Spell Pack 2.5, rewritten for 1.24)
//===========================================================================
function RG_Taste takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0G2')
    local player p = GetOwningPlayer(c)
    local integer h = GetHandleId(c)
    local group g = CreateGroup()
    local unit u
    local effect e1
    local effect e2
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) - (50.0 + 50.0 * lv)))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", c, "origin"))
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\HowlOfTerror\\HowlCaster.mdl", c, "origin"))
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 450.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "chest"))
            call UnitDamageTarget(c, u, 25.0 + 75.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    if GetWidgetLife(c) > 0.405 and GetWidgetLife(c) < GetUnitState(c, UNIT_STATE_MAX_LIFE) * 0.35 then
        call SaveInteger(H4_HT, h, 0, LoadInteger(H4_HT, h, 0) + 1)
        if GetUnitAbilityLevel(c, 'A0G5') == 0 then
            call UnitAddAbility(c, 'A0G5')
            call UnitAddAbility(c, 'A0G6')
        endif
        set e1 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand left")
        set e2 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand right")
        call TriggerSleepAction(8.0)
        call DestroyEffect(e1)
        call DestroyEffect(e2)
        call SaveInteger(H4_HT, h, 0, LoadInteger(H4_HT, h, 0) - 1)
        if LoadInteger(H4_HT, h, 0) <= 0 then
            call UnitRemoveAbility(c, 'A0G5')
            call UnitRemoveAbility(c, 'A0G6')
        endif
    endif
    set c = null
    set e1 = null
    set e2 = null
endfunction

function H4_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0G2' then
        call RG_Taste()
    endif
endfunction

function H4_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H4_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H4_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0EL', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0RB', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0YS', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Prince Keleseth: Shadow Corruption (Terror Blade, DD Universal Pack) and Blood Feast (Desolate,
//  Forbidden Spell Pack 2.5), rewritten for 1.24
//===========================================================================
function KL_Cast takes player p, unit t, integer abil, integer lv, string order returns nothing
    local unit d = CreateUnit(p, 'h0KD', GetUnitX(t), GetUnitY(t), 0.0)
    call UnitApplyTimedLife(d, 'BTLF', 2.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    call IssueTargetOrder(d, order, t)
    set d = null
endfunction

function KL_Attacked takes nothing returns nothing
    local unit a = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(a, 'A0P3')
    local integer chance = 30
    if lv == 1 then
        set chance = 25
    endif
    if lv > 0 and IsUnitEnemy(v, GetOwningPlayer(a)) and GetWidgetLife(v) > 0.405 and not IsUnitType(v, UNIT_TYPE_STRUCTURE) and not IsUnitType(v, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(v, 'B0P1') == 0 and GetRandomInt(1, 100) <= chance then
        call KL_Cast(GetOwningPlayer(a), v, 'A0P5', lv, "cripple")
        call KL_Cast(GetOwningPlayer(a), v, 'A0P6', lv, "faeriefire")
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Curse\\CurseTarget.mdl", v, "overhead"))
        call UnitDamageTarget(a, v, 5.0 + 15.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    endif
    set a = null
    set v = null
endfunction

function KL_Feast takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local real x0 = GetUnitX(c)
    local real y0 = GetUnitY(c)
    local integer i = 0
    local real a
    local real x
    local real y
    call SetUnitInvulnerable(c, true)
    loop
        exitwhen i >= 8 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = GetRandomReal(0.0, 6.2832)
        set x = GetUnitX(v) + 110.0 * Cos(a)
        set y = GetUnitY(v) + 110.0 * Sin(a)
        if x > GetRectMinX(bj_mapInitialPlayableArea) + 64.0 and x < GetRectMaxX(bj_mapInitialPlayableArea) - 64.0 and y > GetRectMinY(bj_mapInitialPlayableArea) + 64.0 and y < GetRectMaxY(bj_mapInitialPlayableArea) - 64.0 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\MirrorImage\\MirrorImageCaster.mdl", GetUnitX(c), GetUnitY(c)))
            call SetUnitX(c, x)
            call SetUnitY(c, y)
        endif
        call SetUnitFacing(c, (a + 3.1416) * bj_RADTODEG)
        call SetUnitAnimation(c, "attack")
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        call UnitDamageTarget(c, v, 75.0, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
        call SetWidgetLife(c, GetWidgetLife(c) + 37.5)
        call TriggerSleepAction(0.12)
        set i = i + 1
    endloop
    call SetUnitInvulnerable(c, false)
    call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
    set c = null
    set v = null
endfunction

function KL_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A0P4' then
        call KL_Feast()
    endif
endfunction

function KL_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local trigger a = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function KL_OnSpell)
    call TriggerRegisterAnyUnitEventBJ(a, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(a, function KL_Attacked)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0KL', 1)
        set i = i + 1
    endloop
    set t = null
    set a = null
endfunction


//===========================================================================
//  Hall of Legends II heroes: Xavius, Yrel, Denathrius, Jan-xi (pack spells rewritten for 1.24)
//===========================================================================
function H6_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H6_Dummy takes player p, real x, real y, real face, integer abil, integer lv returns unit
    local unit d = CreateUnit(p, 'h0H0', x, y, face)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    call SetUnitAbilityLevel(d, abil, lv)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

function H6_Spell takes unit c, unit t, real dmg returns nothing
    call UnitDamageTarget(c, t, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
endfunction

function H6_Area takes unit c, real x, real y, real r, real dmg, integer stun returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if H6_Ok(u, p) then
            call H6_Spell(c, u, dmg)
            if stun > 0 and GetWidgetLife(u) > 0.405 then
                call IssueTargetOrder(H6_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0N8', 1), "thunderbolt", u)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- Xavius
function XV_Blades takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0H1')
    local real tx = GetSpellTargetX()
    local real ty = GetSpellTargetY()
    local real f = Atan2(ty - GetUnitY(c), tx - GetUnitX(c))
    local integer s = -1
    local real x
    local real y
    loop
        exitwhen s > 1
        set x = GetUnitX(c) + 300.0 * Cos(f + s * 1.5708)
        set y = GetUnitY(c) + 300.0 * Sin(f + s * 1.5708)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl", x, y))
        call IssuePointOrder(H6_Dummy(GetOwningPlayer(c), x, y, f * bj_RADTODEG, 'A0H5', lv), "carrionswarm", tx + (x - GetUnitX(c)) * 0.5, ty + (y - GetUnitY(c)) * 0.5)
        set s = s + 2
    endloop
    set c = null
endfunction

function XV_Link takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0H2')
    local real dps = 5.0 + 15.0 * lv
    local integer i = 0
    local lightning l = AddLightningEx("DRAL", true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(v), GetUnitY(v), 80.0)
    call IssueTargetOrder(H6_Dummy(GetOwningPlayer(c), GetUnitX(v), GetUnitY(v), 0.0, 'A0H6', 1), "slow", v)
    call UnitAddAbility(c, 'A0H7')
    call UnitAddAbility(c, 'A0H9')
    call SetUnitAbilityLevel(c, 'A0H9', lv)
    loop
        exitwhen i >= 30 or GetWidgetLife(c) <= 0.405 or GetWidgetLife(v) <= 0.405
        exitwhen (GetUnitX(v) - GetUnitX(c)) * (GetUnitX(v) - GetUnitX(c)) + (GetUnitY(v) - GetUnitY(c)) * (GetUnitY(v) - GetUnitY(c)) > 900.0 * 900.0
        call MoveLightningEx(l, true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(v), GetUnitY(v), 80.0)
        if ModuloInteger(i, 5) == 0 then
            call H6_Spell(c, v, dps)
        endif
        call TriggerSleepAction(0.2)
        set i = i + 1
    endloop
    call DestroyLightning(l)
    call UnitRemoveAbility(c, 'A0H7')
    call UnitRemoveAbility(c, 'A0H9')
    set c = null
    set v = null
    set l = null
endfunction

//---------------------------------------------------------------- Yrel
function YR_Storm takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0J1')
    local real f = GetUnitFacing(c) * bj_DEGTORAD
    local integer i = 0
    local real a
    if 19 >= 0 then
        call SetUnitAnimationByIndex(c, 19)
    endif
    loop
        exitwhen i >= 6
        set a = f + i * 1.0472
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", c, "origin"))
        call IssuePointOrder(H6_Dummy(GetOwningPlayer(c), GetUnitX(c), GetUnitY(c), a * bj_RADTODEG, 'A0J5', lv), "shockwave", GetUnitX(c) + 600.0 * Cos(a), GetUnitY(c) + 600.0 * Sin(a))
        call TriggerSleepAction(0.1)
        set i = i + 1
    endloop
    call SetUnitAnimation(c, "stand")
    set c = null
endfunction

//---------------------------------------------------------------- Denathrius
function DN_Hunter takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N1')
    local integer n = 15
    local real a
    local real d
    call UnitAddAbility(c, 'Apiv')
    loop
        exitwhen n <= 0 or GetWidgetLife(v) <= 0.405 or GetWidgetLife(c) <= 0.405
        set a = Atan2(GetUnitY(c) - GetUnitY(v), GetUnitX(c) - GetUnitX(v))
        set d = SquareRoot((GetUnitX(c) - GetUnitX(v)) * (GetUnitX(c) - GetUnitX(v)) + (GetUnitY(c) - GetUnitY(v)) * (GetUnitY(c) - GetUnitY(v))) - 90.0
        if d > 0.0 then
            call SetUnitX(v, GetUnitX(v) + d / n * Cos(a))
            call SetUnitY(v, GetUnitY(v) + d / n * Sin(a))
        endif
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(v), GetUnitY(v)))
        call TriggerSleepAction(0.1)
        set n = n - 1
    endloop
    call UnitRemoveAbility(c, 'Apiv')
    if GetWidgetLife(v) > 0.405 then
        call SetUnitPosition(v, GetUnitX(v), GetUnitY(v))
        call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", GetUnitX(v), GetUnitY(v)))
        call H6_Area(c, GetUnitX(v), GetUnitY(v), 300.0, 75.0 * lv, 0)
    endif
    set c = null
    set v = null
endfunction

function DN_Pain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N2')
    local real tick = (25.0 + 75.0 * lv) / 10.0
    local integer i = 0
    loop
        exitwhen i >= 10 or GetWidgetLife(v) <= 0.405
        call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", v, "chest"))
        call H6_Spell(c, v, tick)
        if GetWidgetLife(v) <= 0.405 then
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Human\\HumanLargeDeathExplode\\HumanLargeDeathExplode.mdl", GetUnitX(v), GetUnitY(v)))
            call H6_Area(c, GetUnitX(v), GetUnitY(v), 250.0, 50.0 + 50.0 * lv, 0)
        endif
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
    set v = null
endfunction

function DN_Ravage takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0N3')
    local integer h = GetHandleId(c)
    local effect e1 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand left")
    local effect e2 = AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Bloodlust\\BloodlustTarget.mdl", c, "hand right")
    call SaveInteger(H6_HT, h, 0, LoadInteger(H6_HT, h, 0) + 1)
    call UnitAddAbility(c, 'A0N5')
    call UnitAddAbility(c, 'A0N6')
    call UnitAddAbility(c, 'A0N7')
    call SetUnitAbilityLevel(c, 'A0N5', lv)
    call SetUnitAbilityLevel(c, 'A0N6', lv)
    call TriggerSleepAction(12.0)
    call DestroyEffect(e1)
    call DestroyEffect(e2)
    call SaveInteger(H6_HT, h, 0, LoadInteger(H6_HT, h, 0) - 1)
    if LoadInteger(H6_HT, h, 0) <= 0 then
        call UnitRemoveAbility(c, 'A0N5')
        call UnitRemoveAbility(c, 'A0N6')
        call UnitRemoveAbility(c, 'A0N7')
    endif
    set c = null
    set e1 = null
    set e2 = null
endfunction

function DN_Hand takes nothing returns nothing
    local unit c = GetTriggerUnit()
    call SetWidgetLife(c, RMaxBJ(1.0, GetWidgetLife(c) * 0.9))
    if 9 >= 0 then
        call SetUnitAnimationByIndex(c, 9)
    endif
    call DestroyEffect(AddSpecialEffectTarget("Objects\\Spawnmodels\\Human\\HumanBlood\\BloodElfSpellThiefBlood.mdl", c, "origin"))
    call TriggerSleepAction(1.0)
    if GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(c), GetUnitY(c)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(c), GetUnitY(c)))
        call TerrainDeformCrater(GetUnitX(c), GetUnitY(c), 400.0, 60.0, 600, false)
        call H6_Area(c, GetUnitX(c), GetUnitY(c), 400.0, 300.0, 1)
    endif
    set c = null
endfunction

//---------------------------------------------------------------- Jan-xi
//---------------------------------------------------------------- Jan-xi, the Mogu bulwark
//    Q Titan Hide (A0W1)         passive: armor (item-armor ability, level 1-3)
//    W Mogu Retribution (A0W2)   passive: reflects 15 / 25 / 35 % of the damage he takes, plus maximum life
//    E Stone Stance (A0W3)       8 s: more armor (A0WA) and 2 / 3 / 4 % life regeneration per second
//    R Colossus (A0W4)           15 s: huge, +15 armor (A0WB), +800 maximum life (A0WC), a shockwave when it starts
//  nothing here makes him invulnerable
function JX_Now takes nothing returns real
    return TimerGetElapsed(jxClock)
endfunction

function JX_Reg takes unit h returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(h))
    if p > 11 or jxU[p] == h then
        return
    endif
    set jxU[p] = h
    set jxStance[p] = 0.0
    set jxCol[p] = 0.0
    call TriggerRegisterUnitEvent(trgJxDmg, h, EVENT_UNIT_DAMAGED)
endfunction

function JX_RegisterNew takes nothing returns nothing
    call JX_Reg(jxNew)
endfunction

function JX_OnSell takes nothing returns nothing
    if GetUnitTypeId(GetSoldUnit()) == 'H0JX' then
        call JX_Reg(GetSoldUnit())
    endif
endfunction

function JX_OnSkill takes nothing returns nothing
    if GetUnitTypeId(GetLearningUnit()) == 'H0JX' then
        call JX_Reg(GetLearningUnit())
    endif
endfunction

// Mogu Retribution: part of every hit comes back to whoever dealt it
function JX_OnDamage takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local unit s = GetEventDamageSource()
    local integer lv = GetUnitAbilityLevel(h, 'A0W2')
    local real d = GetEventDamage()
    if lv > 0 and not jxBusy and d > 0.0 and s != null and s != h then
        if IsUnitEnemy(s, GetOwningPlayer(h)) and GetWidgetLife(s) > 0.405 then
            set jxBusy = true
            call UnitDamageTarget(h, s, d * (0.05 + 0.1 * I2R(lv)), false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            set jxBusy = false
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\SpiritLink\\SpiritLinkTarget.mdl", s, "chest"))
        endif
    endif
    set h = null
    set s = null
endfunction

function JX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    local unit c
    local unit u
    local group g
    local integer lv
    local integer p
    if id == 'A0W3' then
        set c = GetTriggerUnit()
        call JX_Reg(c)
        set p = GetPlayerId(GetOwningPlayer(c))
        set lv = GetUnitAbilityLevel(c, 'A0W3')
        if p <= 11 then
            call UnitAddAbility(c, 'A0WA')
            call SetUnitAbilityLevel(c, 'A0WA', lv)
            set jxStance[p] = JX_Now() + 8.0
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\DivineShield\\DivineShieldTarget.mdl", c, "origin"))
        endif
    elseif id == 'A0W4' then
        set c = GetTriggerUnit()
        call JX_Reg(c)
        set p = GetPlayerId(GetOwningPlayer(c))
        if p <= 11 then
            call UnitAddAbility(c, 'A0WB')
            call UnitAddAbility(c, 'A0WC')
            call SetWidgetLife(c, GetWidgetLife(c) + 800.0)
            call SetUnitScale(c, 1.65, 1.65, 1.65)
            set jxCol[p] = JX_Now() + 15.0
        endif
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(c), GetUnitY(c)))
        set g = CreateGroup()
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 350.0, null)
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if IsUnitEnemy(u, GetOwningPlayer(c)) and GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and GetOwningPlayer(u) != Player(PLAYER_NEUTRAL_PASSIVE) then
                call UnitDamageTarget(c, u, 200.0, false, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endloop
        call DestroyGroup(g)
        set g = null
    endif
    set c = null
    set u = null
endfunction

// every 0.5 s: stance regeneration, effects that have run out
function JX_Tick takes nothing returns nothing
    local integer p = 0
    local unit h
    local real now = JX_Now()
    loop
        exitwhen p > 11
        set h = jxU[p]
        if h != null then
            if jxStance[p] > 0.0 then
                if now >= jxStance[p] then
                    call UnitRemoveAbility(h, 'A0WA')
                    set jxStance[p] = 0.0
                elseif GetWidgetLife(h) > 0.405 then
                    call SetWidgetLife(h, GetWidgetLife(h) + GetUnitState(h, UNIT_STATE_MAX_LIFE) * 0.005 * I2R(GetUnitAbilityLevel(h, 'A0W3') + 1))
                endif
            endif
            if jxCol[p] > 0.0 and now >= jxCol[p] then
                call UnitRemoveAbility(h, 'A0WB')
                call UnitRemoveAbility(h, 'A0WC')
                call SetUnitScale(h, 1.18, 1.18, 1.18)
                set jxCol[p] = 0.0
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

function JX_Init takes nothing returns nothing
    local trigger t
    set jxClock = CreateTimer()
    call TimerStart(jxClock, 3600000.0, false, null)
    set trgJxDmg = CreateTrigger()
    call TriggerAddAction(trgJxDmg, function JX_OnDamage)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function JX_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function JX_OnSkill)
    set t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function JX_OnSell)
    call TimerStart(CreateTimer(), 0.5, true, function JX_Tick)
    set t = null
endfunction

//---------------------------------------------------------------- dispatch
//===========================================================================
//  Denathrius, Count of Death
//    Q Grave Call (A0N1)           passive: raises nearby corpses as skeletons
//    W Legion of the Dead (A0N2)   passive: damage for every undead unit of his owner nearby
//    E Dominion of Death (A0N3)    passive aura: allied undead nearby deal more damage and attack faster
//    R Reap (A0N4)                 target: kills lower level, drains half / a tenth of equal / higher level
//  A0NA / A0NB (aura attack speed / damage) and A0NC (his own damage, level = bonus) are item-style dummies.
//===========================================================================
function DN2_IsUndead takes unit u returns boolean
    return IsUnitType(u, UNIT_TYPE_UNDEAD) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and GetWidgetLife(u) > 0.405 and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

// look for the player's Denathrius (done every couple of seconds while there is none)
function DN2_Find takes integer i returns nothing
    local group g = CreateGroup()
    local unit u
    call GroupEnumUnitsOfPlayer(g, Player(i), null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if dnH[i] == null and GetUnitTypeId(u) == 'H0DN' and GetWidgetLife(u) > 0.405 then
            set dnH[i] = u
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

// raise up to n corpses around c as skeletons; returns how many were raised
function DN2_Raise takes unit c, integer n returns integer
    local group g = CreateGroup()
    local unit u
    local unit s
    local player p = GetOwningPlayer(c)
    local integer made = 0
    local integer id
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 800.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or made >= n
        call GroupRemoveUnit(g, u)
        set id = GetUnitTypeId(u)
        if GetWidgetLife(u) <= 0.405 and IsUnitType(u, UNIT_TYPE_DEAD) and not IsUnitType(u, UNIT_TYPE_HERO) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and not IsUnitType(u, UNIT_TYPE_SUMMONED) and GetUnitAbilityLevel(u, 'Aloc') == 0 and id != 'uske' and id != 'uskm' then
            set s = CreateUnit(p, 'uske', GetUnitX(u), GetUnitY(u), GetUnitFacing(c))
            call UnitApplyTimedLife(s, 'BTLF', 45.0)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\RaiseSkeletonWarrior\\RaiseSkeleton.mdl", GetUnitX(u), GetUnitY(u)))
            call RemoveUnit(u)
            set made = made + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
    set s = null
    set p = null
    return made
endfunction

// aura: attack speed and damage for an allied undead unit (stamped so the strip pass knows it is still covered)
function DN2_Buff takes unit u, integer lv returns nothing
    local integer h = GetHandleId(u)
    if LoadInteger(H6_HT, h, 7) == dnTick and GetUnitAbilityLevel(u, 'A0NA') >= lv then
        return
    endif
    if GetUnitAbilityLevel(u, 'A0NA') == 0 then
        call UnitAddAbility(u, 'A0NA')
        call UnitAddAbility(u, 'A0NB')
        call GroupAddUnit(dnBuf, u)
    endif
    if GetUnitAbilityLevel(u, 'A0NA') != lv then
        call SetUnitAbilityLevel(u, 'A0NA', lv)
        call SetUnitAbilityLevel(u, 'A0NB', lv)
    endif
    call SaveInteger(H6_HT, h, 7, dnTick)
endfunction

// take the aura off units that nobody covers any more (out of range, hero dead, unit dead)
function DN2_Strip takes nothing returns nothing
    local group g = CreateGroup()
    local unit u
    local integer h
    call GroupAddGroup(dnBuf, g)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        set h = GetHandleId(u)
        if LoadInteger(H6_HT, h, 7) != dnTick or GetWidgetLife(u) <= 0.405 then
            call UnitRemoveAbility(u, 'A0NA')
            call UnitRemoveAbility(u, 'A0NB')
            call RemoveSavedInteger(H6_HT, h, 7)
            call GroupRemoveUnit(dnBuf, u)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set u = null
endfunction

// his own damage: level of A0NC = bonus damage
function DN2_SetDamage takes unit c, integer d returns nothing
    if d <= 0 then
        call UnitRemoveAbility(c, 'A0NC')
        return
    endif
    if d > 40 then
        set d = 40
    endif
    if GetUnitAbilityLevel(c, 'A0NC') == 0 then
        call UnitAddAbility(c, 'A0NC')
    endif
    if GetUnitAbilityLevel(c, 'A0NC') != d then
        call SetUnitAbilityLevel(c, 'A0NC', d)
    endif
endfunction

function DN2_Tick takes nothing returns nothing
    local integer i = 0
    local integer lq
    local integer lw
    local integer le
    local integer cnt
    local integer k
    local real bonus
    local real term
    local group g
    local unit c
    local unit u
    local player p
    set dnTick = dnTick + 1
    loop
        exitwhen i > 11
        if dnH[i] != null and (GetWidgetLife(dnH[i]) <= 0.405 or GetUnitTypeId(dnH[i]) != 'H0DN') then
            set dnH[i] = null
            set dnRaise[i] = 0.0
        endif
        if dnH[i] == null and ModuloInteger(dnTick, 4) == 0 then
            call DN2_Find(i)
        endif
        set c = dnH[i]
        if c != null then
            set p = GetOwningPlayer(c)
            set lq = GetUnitAbilityLevel(c, 'A0N1')
            set lw = GetUnitAbilityLevel(c, 'A0N2')
            set le = GetUnitAbilityLevel(c, 'A0N3')
            // Q: raise the dead
            if lq > 0 then
                set dnRaise[i] = dnRaise[i] + 0.5
                if dnRaise[i] >= 5.0 then
                    if DN2_Raise(c, lq) > 0 then
                        set dnRaise[i] = 0.0
                    else
                        set dnRaise[i] = 5.0
                    endif
                endif
            endif
            // W and E: look at the undead around him
            if lw > 0 or le > 0 then
                set g = CreateGroup()
                set cnt = 0
                call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 900.0, null)
                loop
                    set u = FirstOfGroup(g)
                    exitwhen u == null
                    call GroupRemoveUnit(g, u)
                    if u != c and DN2_IsUndead(u) and IsUnitAlly(u, p) then
                        if GetOwningPlayer(u) == p then
                            set cnt = cnt + 1
                        endif
                        if le > 0 then
                            call DN2_Buff(u, le)
                        endif
                    endif
                endloop
                call DestroyGroup(g)
                set g = null
                if lw > 0 then
                    // first undead gives (1 + level), each further one 10% less than the one before
                    set bonus = 0.0
                    set term = 1.0 + lw
                    set k = 0
                    loop
                        exitwhen k >= cnt
                        set bonus = bonus + term
                        set term = term * 0.9
                        set k = k + 1
                    endloop
                    call DN2_SetDamage(c, R2I(bonus + 0.5))
                endif
            endif
        endif
        set i = i + 1
    endloop
    call DN2_Strip()
    set c = null
    set u = null
    set p = null
endfunction

// R: Reap
function DN2_Reap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit t = GetSpellTargetUnit()
    local integer hl = GetHeroLevel(c)
    local integer tl = GetUnitLevel(t)
    local real life = GetWidgetLife(t)
    local real take
    local lightning l
    if t == null or life <= 0.405 then
        set c = null
        set t = null
        return
    endif
    set l = AddLightningEx("DRAL", true, GetUnitX(c), GetUnitY(c), 80.0, GetUnitX(t), GetUnitY(t), 80.0)
    if tl < hl then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", t, "origin"))
        call UnitDamageTarget(c, t, life + 100000.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
        call Msg(GetPlayerName(GetOwningPlayer(c)) + "'s Denathrius reaps " + GetUnitName(t) + "!")
    else
        if tl == hl then
            set take = life * 0.5
        else
            set take = life * 0.1
        endif
        call UnitDamageTarget(c, t, take, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
        set take = RMaxBJ(0.0, life - RMaxBJ(0.0, GetWidgetLife(t)))
        if GetWidgetLife(c) > 0.405 then
            call SetWidgetLife(c, RMinBJ(GetUnitState(c, UNIT_STATE_MAX_LIFE), GetWidgetLife(c) + take))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        endif
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathPact\\DeathPactTarget.mdl", t, "origin"))
    endif
    call TriggerSleepAction(0.5)
    call DestroyLightning(l)
    set c = null
    set t = null
    set l = null
endfunction

function DN2_Init takes nothing returns nothing
    set dnBuf = CreateGroup()
    call TimerStart(CreateTimer(), 0.5, true, function DN2_Tick)
endfunction


function H6_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0J1' then
        call YR_Storm()
    elseif id == 'A0N4' then
        call DN2_Reap()
    endif
endfunction

function H6_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H6_HT = InitHashtable()
    call JX_Init()
    call DN2_Init()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H6_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0XV', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0YR', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0DN', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0ZV', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0JX', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Hall of Legends II heroes: Anya, Gathios, Malande
//===========================================================================
function H7_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H7_Ally takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitAlly(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MECHANICAL) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function H7_Dummy takes player p, real x, real y, real face, integer abil returns unit
    local unit d = CreateUnit(p, 'h0I0', x, y, face)
    call UnitApplyTimedLife(d, 'BTLF', 3.0)
    call UnitAddAbility(d, abil)
    set bj_lastCreatedUnit = d
    set d = null
    return bj_lastCreatedUnit
endfunction

// damage (and an optional stun) to the enemies in a circle; heal > 0 also heals the friendly units there
function H7_Area takes unit c, real x, real y, real r, real dmg, boolean stun, real heal returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if dmg > 0.0 and H7_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if stun and GetWidgetLife(u) > 0.405 then
                call IssueTargetOrder(H7_Dummy(p, GetUnitX(u), GetUnitY(u), 0.0, 'A0C5'), "thunderbolt", u)
            endif
        elseif heal > 0.0 and H7_Ally(u, p) then
            call SetWidgetLife(u, GetWidgetLife(u) + heal)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Items\\AIhe\\AIheTarget.mdl", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

//---------------------------------------------------------------- Anya
function AY_Multi takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real dmg = 25.0 + 45.0 * GetUnitAbilityLevel(c, 'A0A1')
    local real f = Atan2(GetSpellTargetY() - GetUnitY(c), GetSpellTargetX() - GetUnitX(c))
    local group g = CreateGroup()
    local unit u
    local integer n = 0
    if 17 >= 0 then
        call SetUnitAnimationByIndex(c, 17)
    endif
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 800.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null or n >= 5
        call GroupRemoveUnit(g, u)
        if H7_Ok(u, p) and IsUnitVisible(u, p) and Cos(Atan2(GetUnitY(u) - GetUnitY(c), GetUnitX(u) - GetUnitX(c)) - f) >= 0.64 then
            call IssueTargetOrder(H7_Dummy(p, GetUnitX(c), GetUnitY(c), f * bj_RADTODEG, 'A0A5'), "shadowstrike", u)
            call UnitDamageTarget(c, u, dmg, true, false, ATTACK_TYPE_HERO, DAMAGE_TYPE_NORMAL, WEAPON_TYPE_WHOKNOWS)
            set n = n + 1
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

function AY_Rain takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer i = 0
    loop
        exitwhen i >= 8
        call IssuePointOrder(H7_Dummy(p, GetUnitX(c), GetUnitY(c), 0.0, 'A0A6'), "clusterrockets", x, y)
        call TriggerSleepAction(0.5)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\BlackArrow\\BlackArrowMissile.mdl", x + GetRandomReal(-200.0, 200.0), y + GetRandomReal(-200.0, 200.0)))
        call H7_Area(c, x, y, 350.0, 50.0, false, 0.0)
        set i = i + 1
    endloop
    set c = null
endfunction

//---------------------------------------------------------------- Gathios
function GT_Consecrate takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real dps = 5.0 + 10.0 * GetUnitAbilityLevel(c, 'A0C2')
    local real x = GetUnitX(c)
    local real y = GetUnitY(c)
    local integer i = 0
    local integer k
    local real a
    loop
        exitwhen i >= 16
        set k = 0
        loop
            exitwhen k >= 3
            set a = GetRandomReal(0.0, 6.2832)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x + GetRandomReal(0.0, 280.0) * Cos(a), y + GetRandomReal(0.0, 280.0) * Sin(a)))
            set k = k + 1
        endloop
        call H7_Area(c, x, y, 300.0, dps * 0.5, false, 0.0)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
endfunction

function GT_LeapTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer k = GetHandleId(t)
    local unit c = LoadUnitHandle(H7_HT, k, 0)
    local integer n = LoadInteger(H7_HT, k, 1) + 1
    local real sx = LoadReal(H7_HT, k, 2)
    local real sy = LoadReal(H7_HT, k, 3)
    local real tx = LoadReal(H7_HT, k, 4)
    local real ty = LoadReal(H7_HT, k, 5)
    local real f = n / 20.0
    if GetWidgetLife(c) > 0.405 then
        call SetUnitX(c, sx + (tx - sx) * f)
        call SetUnitY(c, sy + (ty - sy) * f)
        call SetUnitFlyHeight(c, 1000.0 * f * (1.0 - f), 0.0)
    endif
    if n >= 20 or GetWidgetLife(c) <= 0.405 then
        call SetUnitFlyHeight(c, 0.0, 0.0)
        call SetUnitPathing(c, true)
        call PauseUnit(c, false)
        call SetUnitPosition(c, GetUnitX(c), GetUnitY(c))
        if GetWidgetLife(c) > 0.405 then
            if 16 >= 0 then
                call SetUnitAnimationByIndex(c, 16)
            endif
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Orc\\WarStomp\\WarStompCaster.mdl", GetUnitX(c), GetUnitY(c)))
            call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", GetUnitX(c), GetUnitY(c)))
            call TerrainDeformCrater(GetUnitX(c), GetUnitY(c), 300.0, 50.0, 500, false)
            call H7_Area(c, GetUnitX(c), GetUnitY(c), 300.0, 300.0, true, 0.0)
        endif
        call FlushChildHashtable(H7_HT, k)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(H7_HT, k, 1, n)
    endif
    set t = null
    set c = null
endfunction

function GT_Leap takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local timer t = CreateTimer()
    local integer k = GetHandleId(t)
    call SaveUnitHandle(H7_HT, k, 0, c)
    call SaveInteger(H7_HT, k, 1, 0)
    call SaveReal(H7_HT, k, 2, GetUnitX(c))
    call SaveReal(H7_HT, k, 3, GetUnitY(c))
    call SaveReal(H7_HT, k, 4, GetSpellTargetX())
    call SaveReal(H7_HT, k, 5, GetSpellTargetY())
    call UnitAddAbility(c, 'Amrf')
    call UnitRemoveAbility(c, 'Amrf')
    call SetUnitPathing(c, false)
    call PauseUnit(c, true)
    if 17 >= 0 then
        call SetUnitAnimationByIndex(c, 17)
    endif
    call TimerStart(t, 0.03, true, function GT_LeapTick)
    set t = null
    set c = null
endfunction

//---------------------------------------------------------------- Malande
function ML_Wrath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A0D1')
    local integer i = 0
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", v, "origin"))
    call UnitDamageTarget(c, v, 10.0 + 50.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
    loop
        exitwhen i >= 4 or GetWidgetLife(v) <= 0.405
        call TriggerSleepAction(1.0)
        if GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\InnerFire\\InnerFireTarget.mdl", v, "overhead"))
            call UnitDamageTarget(c, v, 5.0 + 10.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        set i = i + 1
    endloop
    set c = null
    set v = null
endfunction

function ML_Circle takes nothing returns nothing
    local unit c = GetTriggerUnit()
    if 20 >= 0 then
        call SetUnitAnimationByIndex(c, 20)
    endif
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", c, "origin"))
    call H7_Area(c, GetUnitX(c), GetUnitY(c), 450.0, 0.0, false, 30.0 + 60.0 * GetUnitAbilityLevel(c, 'A0D2'))
    set c = null
endfunction

function ML_Judgement takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer k = 0
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x + 330.0 * Cos(k * 0.7854), y + 330.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.5)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectCaster.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", x, y))
    call H7_Area(c, x, y, 350.0, 350.0, false, 350.0)
    set c = null
endfunction

//---------------------------------------------------------------- dispatch
function H7_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A0A1' then
        call AY_Multi()
    elseif id == 'A0A4' then
        call AY_Rain()
    elseif id == 'A0C2' then
        call GT_Consecrate()
    elseif id == 'A0C4' then
        call GT_Leap()
    elseif id == 'A0D1' then
        call ML_Wrath()
    elseif id == 'A0D2' then
        call ML_Circle()
    elseif id == 'A0D4' then
        call ML_Judgement()
    endif
endfunction

function H7_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set H7_HT = InitHashtable()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function H7_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0AY', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0GA', 1)
        call SetPlayerTechMaxAllowed(Player(i), 'H0MA', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Mor'Ladim, the Immortal Knight
//    Q Soul Rend (A0O1)         enemy unit: heavy damage, heals him 80 / 160 / 240
//    W Iron Plating (A0O2)      passive armor aura (Devotion Aura base)
//    E Bloodbound Aura (A0O3)   life steal aura; below half health he regenerates 2 / 3 / 4 % of his life per second
//    R Undying (A0O4)           reincarnates after death, 180 s cooldown
//    every death:               +2 Strength for good, revival costs half
//===========================================================================
function MO_Now takes nothing returns real
    return TimerGetElapsed(moClock)
endfunction

function MO_Reg takes unit h returns nothing
    local integer p = GetPlayerId(GetOwningPlayer(h))
    if p > 11 or moU[p] == h then
        return
    endif
    set moU[p] = h
    set moRef[p] = 0
endfunction

function MO_RegisterNew takes nothing returns nothing
    call MO_Reg(moNew)
endfunction

function MO_OnSell takes nothing returns nothing
    if GetUnitTypeId(GetSoldUnit()) == 'H0MO' then
        call MO_Reg(GetSoldUnit())
    endif
endfunction

function MO_OnSkill takes nothing returns nothing
    if GetUnitTypeId(GetLearningUnit()) == 'H0MO' then
        call MO_Reg(GetLearningUnit())
    endif
endfunction

function MO_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    local unit c
    local unit t
    if id == 'A0O1' then
        set c = GetTriggerUnit()
        set t = GetSpellTargetUnit()
        if t != null and IsUnitEnemy(t, GetOwningPlayer(c)) then
            call SetWidgetLife(c, GetWidgetLife(c) + 80.0 * I2R(GetUnitAbilityLevel(c, 'A0O1')))
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\VampiricAura\\VampiricAuraTarget.mdl", c, "origin"))
        endif
    endif
    set c = null
    set t = null
endfunction

// every death: +2 Strength
function MO_OnDeath takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local texttag tt
    if GetUnitTypeId(h) == 'H0MO' then
        call SetHeroStr(h, GetHeroStr(h, false) + 2, true)
        set tt = CreateTextTag()
        call SetTextTagText(tt, "+2 STR", 0.025)
        call SetTextTagPos(tt, GetUnitX(h), GetUnitY(h), 40.0)
        call SetTextTagColor(tt, 255, 70, 70, 255)
        call SetTextTagVelocity(tt, 0.0, 0.03)
        call SetTextTagPermanent(tt, false)
        call SetTextTagLifespan(tt, 3.0)
        call SetTextTagFadepoint(tt, 2.0)
        call DisplayTimedTextToPlayer(GetOwningPlayer(h), 0.0, 0.0, 6.0, "|cffff4040The Immortal Knight|r has fallen - and rises stronger: |cffffcc00+2 Strength|r (now " + I2S(GetHeroStr(h, false)) + ")")
        set tt = null
    endif
    set h = null
endfunction

// revival costs half: the engine has taken the full price when the revival starts, half of it is given back
function MO_OnReviveStart takes nothing returns nothing
    local unit h = GetRevivingUnit()
    local integer p
    local integer paid
    if GetUnitTypeId(h) == 'H0MO' then
        set p = GetPlayerId(GetOwningPlayer(h))
        set paid = moGold[p] - GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
        if paid > 0 then
            set moRef[p] = paid / 2
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) + moRef[p])
        else
            set moRef[p] = 0
        endif
    endif
    set h = null
endfunction

function MO_OnReviveCancel takes nothing returns nothing
    local unit h = GetRevivingUnit()
    local integer p
    if GetUnitTypeId(h) == 'H0MO' then
        set p = GetPlayerId(GetOwningPlayer(h))
        if moRef[p] > 0 then
            call SetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD, GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD) - moRef[p])
            set moRef[p] = 0
        endif
    endif
    set h = null
endfunction

function MO_OnReviveEnd takes nothing returns nothing
    if GetUnitTypeId(GetRevivingUnit()) == 'H0MO' then
        set moRef[GetPlayerId(GetOwningPlayer(GetRevivingUnit()))] = 0
    endif
endfunction

function MO_GoldTick takes nothing returns nothing
    local integer p = 0
    loop
        exitwhen p > 11
        set moGold[p] = GetPlayerState(Player(p), PLAYER_STATE_RESOURCE_GOLD)
        set p = p + 1
    endloop
endfunction

// every 0.5 s: regeneration below half health
function MO_Tick takes nothing returns nothing
    local integer p = 0
    local integer lv
    local unit h
    loop
        exitwhen p > 11
        set h = moU[p]
        if h != null and GetWidgetLife(h) > 0.405 then
            set lv = GetUnitAbilityLevel(h, 'A0O3')
            if lv > 0 and GetWidgetLife(h) < 0.5 * GetUnitState(h, UNIT_STATE_MAX_LIFE) then
                call SetWidgetLife(h, GetWidgetLife(h) + GetUnitState(h, UNIT_STATE_MAX_LIFE) * (0.005 + 0.005 * I2R(lv)))
            endif
        endif
        set p = p + 1
    endloop
    set h = null
endfunction

function MO_Init takes nothing returns nothing
    local integer i = 0
    local trigger t
    set moClock = CreateTimer()
    call TimerStart(moClock, 3600000.0, false, null)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function MO_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function MO_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_SKILL)
    call TriggerAddAction(t, function MO_OnSkill)
    set t = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(t, Player(PLAYER_NEUTRAL_PASSIVE), EVENT_PLAYER_UNIT_SELL, null)
    call TriggerAddAction(t, function MO_OnSell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_START)
    call TriggerAddAction(t, function MO_OnReviveStart)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_CANCEL)
    call TriggerAddAction(t, function MO_OnReviveCancel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_FINISH)
    call TriggerAddAction(t, function MO_OnReviveEnd)
    call TimerStart(CreateTimer(), 0.5, true, function MO_Tick)
    call TimerStart(CreateTimer(), 0.2, true, function MO_GoldTick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0MO', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


function TY_Init takes nothing returns nothing
    local integer i = 0
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0TY', 1)
        set i = i + 1
    endloop
endfunction


//===========================================================================
//  Winter Mage: Freezing Field
//===========================================================================
function WM_Field takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local group g = CreateGroup()
    local unit u
    local unit pick
    local unit d
    local integer i = 0
    local integer n
    loop
        exitwhen i >= 12 or GetWidgetLife(c) <= 0.405
        call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 600.0, null)
        set pick = null
        set n = 0
        loop
            set u = FirstOfGroup(g)
            exitwhen u == null
            call GroupRemoveUnit(g, u)
            if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 and IsUnitVisible(u, p) then
                set n = n + 1
                if GetRandomInt(1, n) == 1 then
                    set pick = u
                endif
            endif
        endloop
        if pick != null then
            set d = CreateUnit(p, 'h1W0', GetUnitX(pick), GetUnitY(pick), 0.0)
            call UnitApplyTimedLife(d, 'BTLF', 2.0)
            call UnitAddAbility(d, 'A1W5')
            call IssueTargetOrder(d, "frostnova", pick)
        else
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\FrostNova\\FrostNovaTarget.mdl", GetUnitX(c) + GetRandomReal(-500.0, 500.0), GetUnitY(c) + GetRandomReal(-500.0, 500.0)))
        endif
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
    set pick = null
    set d = null
endfunction

function WM_OnSpell takes nothing returns nothing
    if GetSpellAbilityId() == 'A1W4' then
        call WM_Field()
    endif
endfunction

function WM_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function WM_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0WM', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Alexstrasza: soul summons, Soul Bond, the bound Al'Akir, Anvil of the Void (heroes12.py)
//===========================================================================
function AX_IsSoul takes integer id returns boolean
    return id == 'n3R1' or id == 'n3R2' or id == 'n3R3' or id == 'n3N1' or id == 'n3N2' or id == 'n3N3' or id == 'n3L1' or id == 'n3L2' or id == 'n3L3' or id == 'n3D1' or id == 'n3D2' or id == 'n3D3' or id == 'n3S1' or id == 'n3S2' or id == 'n3S3'
endfunction

function AX_Fx takes integer id returns string
    if id == 'n3R1' or id == 'n3R2' or id == 'n3R3' then
        return "Abilities\\Spells\\Human\\FlameStrike\\FlameStrike1.mdl"
    endif
    if id == 'n3N1' or id == 'n3N2' or id == 'n3N3' then
        return "Objects\\Spawnmodels\\Naga\\NagaDeath\\NagaDeath.mdl"
    endif
    if id == 'n3L1' or id == 'n3L2' or id == 'n3L3' then
        return "Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl"
    endif
    if id == 'n3D1' or id == 'n3D2' or id == 'n3D3' then
        return "Abilities\\Spells\\Undead\\AnimateDead\\AnimateDeadTarget.mdl"
    endif
    if id == 'n3S1' or id == 'n3S2' or id == 'n3S3' then
        return "Abilities\\Spells\\NightElf\\Blink\\BlinkCaster.mdl"
    endif
    return "Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl"
endfunction

function AX_Wake takes unit s returns nothing
    local integer id = GetUnitTypeId(s)
    if id == 'n3R2' or id == 'n3R3' then
        call IssueImmediateOrder(s, "bloodluston")
    endif
    if id == 'n3N1' or id == 'n3N2' or id == 'n3N3' then
        call IssueImmediateOrder(s, "slowon")
    endif
    if id == 'n3L1' or id == 'n3L2' or id == 'n3L3' then
        call IssueImmediateOrder(s, "healon")
    endif
    if id == 'n3D1' or id == 'n3D2' or id == 'n3D3' then
        call IssueImmediateOrder(s, "raisedeadon")
    endif
    if id == 'n3D2' or id == 'n3D3' then
        call IssueImmediateOrder(s, "curseon")
    endif
    if id == 'n3A2' or id == 'n3A3' then
        call IssueImmediateOrder(s, "innerfireon")
    endif
    if (id == 'n3V1' or id == 'n3V2' or id == 'n3V3') then
        call IssueImmediateOrder(s, "faeriefireon")
    endif
endfunction

// at most 3 timed souls per player: the oldest is released when another one comes
function AX_Bind takes unit s returns nothing
    local integer b = GetPlayerId(GetOwningPlayer(s)) * 4
    local integer i = 0
    local integer n = 0
    local unit o
    loop
        exitwhen i > 3
        set o = AX_Soul[b + i]
        set AX_Soul[b + i] = null
        if o != null and GetWidgetLife(o) > 0.405 then
            set AX_Soul[b + n] = o
            set n = n + 1
        endif
        set i = i + 1
    endloop
    if n >= 3 then
        set o = AX_Soul[b]
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\DispelMagic\\DispelMagicTarget.mdl", GetUnitX(o), GetUnitY(o)))
        call KillUnit(o)
        set i = 0
        loop
            exitwhen i >= n - 1
            set AX_Soul[b + i] = AX_Soul[b + i + 1]
            set i = i + 1
        endloop
        set n = n - 1
        set AX_Soul[b + n] = null
    endif
    set AX_Soul[b + n] = s
    set o = null
endfunction

function AX_OnSummon takes nothing returns nothing
    local unit s = GetSummonedUnit()
    local integer id = GetUnitTypeId(s)
    if AX_IsSoul(id) then
        call DestroyEffect(AddSpecialEffect(AX_Fx(id), GetUnitX(s), GetUnitY(s)))
        call AX_Bind(s)
        call AX_Wake(s)
    elseif (id == 'n3V1' or id == 'n3V2' or id == 'n3V3') then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(s), GetUnitY(s)))
        call AX_Wake(s)
    endif
    set s = null
endfunction

function AX_LightType takes integer lv returns integer
    if lv >= 3 then
        return 'n3A3'
    elseif lv == 2 then
        return 'n3A2'
    endif
    return 'n3A1'
endfunction

// (re)creates the bound Al'Akir of a hero at the rank of her Soul of Light (kept in AX_HT, key 3)
function AX_LightMake takes unit h returns nothing
    local integer hid = GetHandleId(h)
    local unit old = LoadUnitHandle(AX_HT, hid, 0)
    local integer lv = LoadInteger(AX_HT, hid, 3)
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local real x = GetUnitX(h) - 150.0 * Cos(a)
    local real y = GetUnitY(h) - 150.0 * Sin(a)
    local real f = 1.0
    local unit c
    if lv <= 0 or GetWidgetLife(h) <= 0.405 then
        set old = null
        return
    endif
    if old != null then
        call RemoveSavedHandle(AX_HT, GetHandleId(old), 1)
        if GetWidgetLife(old) > 0.405 then
            set x = GetUnitX(old)
            set y = GetUnitY(old)
            set f = GetWidgetLife(old) / GetUnitState(old, UNIT_STATE_MAX_LIFE)
            call RemoveUnit(old)
        endif
    endif
    set c = CreateUnit(GetOwningPlayer(h), AX_LightType(lv), x, y, GetUnitFacing(h))
    call SetWidgetLife(c, RMaxBJ(1.0, f * GetUnitState(c, UNIT_STATE_MAX_LIFE)))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", x, y))
    call SaveUnitHandle(AX_HT, hid, 0, c)
    call SaveUnitHandle(AX_HT, GetHandleId(c), 1, h)
    call AX_Wake(c)
    set old = null
    set c = null
endfunction

// ---- the Soul Codex (1.24 shows at most 5 hero abilities): k = 1 fire, 2 water, 3 life, 4 death, 5 shadow,
//      6 light, 7 void; one soul point per hero level
function AX_SoulAbil takes integer k returns integer
    if k == 1 then
        return 'A3X1'
    endif
    if k == 2 then
        return 'A3X2'
    endif
    if k == 3 then
        return 'A3X3'
    endif
    if k == 4 then
        return 'A3X4'
    endif
    if k == 5 then
        return 'A3X5'
    endif
    if k == 7 then
        return 'A3X7'
    endif
    return 0
endfunction

function AX_CodexAbil takes integer k returns integer
    return 'A3C0' + k
endfunction

function AX_Name takes integer k returns string
    if k == 1 then
        return "Soul of Fire"
    endif
    if k == 2 then
        return "Soul of Water"
    endif
    if k == 3 then
        return "Soul of Life"
    endif
    if k == 4 then
        return "Soul of Death"
    endif
    if k == 5 then
        return "Soul of Shadow"
    endif
    if k == 6 then
        return "Soul of Light"
    endif
    if k == 7 then
        return "Soul of the Void"
    endif
    return "The soul"
endfunction

function AX_MaxRank takes integer k returns integer
    return 3
endfunction

function AX_NeedLevel takes integer k, integer r returns integer
    if k == 7 then
        return 4 + 2 * r
    endif
    return 2 * r - 1
endfunction

function AX_Rank takes unit h, integer k returns integer
    if k == 6 then
        return LoadInteger(AX_HT, GetHandleId(h), 3)
    endif
    return GetUnitAbilityLevel(h, AX_SoulAbil(k))
endfunction

function AX_Points takes unit h returns integer
    local integer k = 1
    local integer s = 0
    loop
        exitwhen k > 7
        set s = s + AX_Rank(h, k)
        set k = k + 1
    endloop
    if GetHeroLevel(h) >= 20 then
        return GetHeroLevel(h) + 2 - s
    endif
    return GetHeroLevel(h) - s
endfunction

// the engine's own skill points stay at 0 (its learn button would cover the codex); the codex level shows the points
function AX_Refresh takes unit h returns nothing
    local integer n = GetHeroSkillPoints(h)
    if n > 0 then
        call UnitModifySkillPoints(h, -n)
    endif
    set n = AX_Points(h)
    if n < 0 then
        set n = 0
    elseif n > 22 then
        set n = 22
    endif
    if GetUnitAbilityLevel(h, 'A3C0') != n + 1 then
        call SetUnitAbilityLevel(h, 'A3C0', n + 1)
    endif
endfunction

function AX_Learn takes unit h, integer k returns nothing
    local player p = GetOwningPlayer(h)
    local integer r = AX_Rank(h, k)
    local integer need = AX_NeedLevel(k, r + 1)
    if r >= AX_MaxRank(k) then
        call DisplayTextToPlayer(p, 0, 0, AX_Name(k) + " is already fully awakened.")
    elseif AX_Points(h) <= 0 then
        call DisplayTextToPlayer(p, 0, 0, "No soul points left - Alexstrasza earns one with every level.")
    elseif GetHeroLevel(h) < need then
        call DisplayTextToPlayer(p, 0, 0, AX_Name(k) + " rank " + I2S(r + 1) + " needs hero level " + I2S(need) + ".")
    else
        set r = r + 1
        if k == 6 then
            call SaveInteger(AX_HT, GetHandleId(h), 3, r)
            call AX_LightMake(h)
        elseif r == 1 then
            call UnitAddAbility(h, AX_SoulAbil(k))
            call UnitMakeAbilityPermanent(h, true, AX_SoulAbil(k))
        else
            call SetUnitAbilityLevel(h, AX_SoulAbil(k), r)
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), r + 1)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Other\\Levelup\\LevelupCaster.mdl", h, "origin"))
        call AX_Refresh(h)
    endif
    set p = null
endfunction

// Tome of Retraining: every soul point comes back
function AX_Reset takes unit h returns nothing
    local integer k = 1
    local unit c = LoadUnitHandle(AX_HT, GetHandleId(h), 0)
    loop
        exitwhen k > 7
        if k != 6 then
            call UnitRemoveAbility(h, AX_SoulAbil(k))
        endif
        call SetUnitAbilityLevel(h, AX_CodexAbil(k), 1)
        set k = k + 1
    endloop
    call SaveInteger(AX_HT, GetHandleId(h), 3, 0)
    if c != null and GetWidgetLife(c) > 0.405 then
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", GetUnitX(c), GetUnitY(c)))
        call KillUnit(c)
    endif
    call AX_Refresh(h)
    set c = null
endfunction

function AX_Hint takes unit h returns nothing
    local integer n = AX_Points(h)
    if n > 0 then
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "|cffffcc00Alexstrasza|r has " + I2S(n) + " soul point(s): open the |cffffcc00Soul Codex|r (O) to awaken a soul.")
    endif
endfunction

function AX_Register takes unit h returns nothing
    if not IsUnitInGroup(h, AX_Heroes) then
        call GroupAddUnit(AX_Heroes, h)
    endif
    call AX_Refresh(h)
endfunction

function AX_OnEnter takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0AL' and not IsUnitInGroup(h, AX_Heroes) then
        call AX_Register(h)
        call AX_Hint(h)
    endif
    set h = null
endfunction

function AX_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0AL' then
        call AX_Register(h)
        call AX_Hint(h)
    endif
    set h = null
endfunction

function AX_TickOne takes nothing returns nothing
    local unit h = GetEnumUnit()
    if GetUnitTypeId(h) == 0 then
        call GroupRemoveUnit(AX_Heroes, h)
    else
        call AX_Refresh(h)
    endif
    set h = null
endfunction

function AX_Tick takes nothing returns nothing
    call ForGroup(AX_Heroes, function AX_TickOne)
endfunction

function AX_OnItem takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetItemTypeId(GetManipulatedItem()) == 'tret' and GetUnitTypeId(h) == 'H0AL' then
        call AX_Reset(h)
        call DisplayTextToPlayer(GetOwningPlayer(h), 0, 0, "Alexstrasza's souls return to the codex - every soul point is free again.")
    endif
    set h = null
endfunction

function AX_OnDeath takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local integer id = GetUnitTypeId(u)
    local unit h = null
    local unit c = null
    if id == 'n3A1' or id == 'n3A2' or id == 'n3A3' then
        set h = LoadUnitHandle(AX_HT, GetHandleId(u), 1)
        if h != null then
            call TriggerSleepAction(30.0)
            if LoadUnitHandle(AX_HT, GetHandleId(h), 0) == u and GetWidgetLife(h) > 0.405 then
                call AX_LightMake(h)
            endif
        endif
    elseif id == 'H0AL' then
        set c = LoadUnitHandle(AX_HT, GetHandleId(u), 0)
        if c != null and GetWidgetLife(c) > 0.405 then
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\HolyBolt\\HolyBoltSpecialArt.mdl", GetUnitX(c), GetUnitY(c)))
            call KillUnit(c)
        endif
    elseif id == 'n3L1' or id == 'n3L2' or id == 'n3L3' then
        // the naaru model has no death animation: it fades in a burst of light
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Resurrect\\ResurrectTarget.mdl", GetUnitX(u), GetUnitY(u)))
        call ShowUnit(u, false)
    endif
    set u = null
    set h = null
    set c = null
endfunction

function AX_OnRevive takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0AL' then
        call AX_LightMake(h)
    endif
    set h = null
endfunction

function AX_PullOne takes nothing returns nothing
    local unit u = GetEnumUnit()
    local real dx = GetUnitX(AX_PullC) - GetUnitX(u)
    local real dy = GetUnitY(AX_PullC) - GetUnitY(u)
    local real d = SquareRoot(dx * dx + dy * dy)
    local real m
    if d > 160.0 and GetWidgetLife(u) > 0.405 then
        set m = RMinBJ(45.0, d - 160.0) / d
        call SetUnitX(u, GetUnitX(u) + dx * m)
        call SetUnitY(u, GetUnitY(u) + dy * m)
    endif
    set u = null
endfunction

function AX_PullTick takes nothing returns nothing
    local timer t = GetExpiredTimer()
    local integer id = GetHandleId(t)
    local integer n = LoadInteger(AX_HT, id, 2) - 1
    local group g = LoadGroupHandle(AX_HT, id, 1)
    set AX_PullC = LoadUnitHandle(AX_HT, id, 0)
    if GetWidgetLife(AX_PullC) > 0.405 then
        call ForGroup(g, function AX_PullOne)
    endif
    if n <= 0 or GetWidgetLife(AX_PullC) <= 0.405 then
        call DestroyGroup(g)
        call FlushChildHashtable(AX_HT, id)
        call PauseTimer(t)
        call DestroyTimer(t)
    else
        call SaveInteger(AX_HT, id, 2, n)
    endif
    set AX_PullC = null
    set t = null
    set g = null
endfunction

// Anvil of the Void: the stomp stuns, the void drags the enemies around Araz into it
function AX_Anvil takes unit c returns nothing
    local group g = CreateGroup()
    local group keep = CreateGroup()
    local player p = GetOwningPlayer(c)
    local timer t = CreateTimer()
    local unit u
    call GroupEnumUnitsInRange(g, GetUnitX(c), GetUnitY(c), 450.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_FLYING) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call GroupAddUnit(keep, u)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DarkRitual\\DarkRitualTarget.mdl", u, "origin"))
        endif
    endloop
    call DestroyGroup(g)
    call SaveUnitHandle(AX_HT, GetHandleId(t), 0, c)
    call SaveGroupHandle(AX_HT, GetHandleId(t), 1, keep)
    call SaveInteger(AX_HT, GetHandleId(t), 2, 8)
    call TimerStart(t, 0.03, true, function AX_PullTick)
    set g = null
    set keep = null
    set t = null
    set p = null
endfunction

function AX_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A3V3' then
        call AX_Anvil(GetTriggerUnit())
    elseif id > 'A3C0' and id <= 'A3C0' + 7 then
        call AX_Learn(GetTriggerUnit(), id - 'A3C0')
    endif
endfunction

function AX_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set AX_HT = InitHashtable()
    set AX_Heroes = CreateGroup()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SUMMON)
    call TriggerAddAction(t, function AX_OnSummon)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function AX_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_USE_ITEM)
    call TriggerAddAction(t, function AX_OnItem)
    set t = CreateTrigger()
    call TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())
    call TriggerAddAction(t, function AX_OnEnter)
    call TimerStart(CreateTimer(), 1.0, true, function AX_Tick)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_DEATH)
    call TriggerAddAction(t, function AX_OnDeath)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_REVIVE_FINISH)
    call TriggerAddAction(t, function AX_OnRevive)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function AX_OnSpell)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0AL', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


function ZV_Sentence takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local player p = GetOwningPlayer(c)
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local group g = CreateGroup()
    local unit u
    local integer k = 0
    local integer lv = GetUnitAbilityLevel(c, 'A1Z3')
    local real dmg = 40.0 + 60.0 * lv
    local real cut = 0.05 + 0.05 * lv
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", x + 280.0 * Cos(k * 0.7854), y + 280.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call TriggerSleepAction(1.0)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Objects\\Spawnmodels\\Undead\\ImpaleTargetDust\\ImpaleTargetDust.mdl", x, y))
    call GroupEnumUnitsInRange(g, x, y, 300.0, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0 then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
            if GetWidgetLife(u) > 0.405 and not IsUnitType(u, UNIT_TYPE_HERO) and GetWidgetLife(u) < cut * GetUnitState(u, UNIT_STATE_MAX_LIFE) then
                call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", u, "origin"))
                call UnitDamageTarget(c, u, GetWidgetLife(u) + 10.0, false, false, ATTACK_TYPE_CHAOS, DAMAGE_TYPE_UNIVERSAL, WEAPON_TYPE_WHOKNOWS)
            endif
        endif
    endloop
    call DestroyGroup(g)
    set g = null
    set c = null
endfunction

//===========================================================================
//  Zovaal: the shadow at level 10, the Seal of the Jailer and the unsealing (zovaal.py)
//===========================================================================
function ZV_Spawn takes unit h returns nothing
    local real a = GetUnitFacing(h) * bj_DEGTORAD
    local unit c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), 'H0ZV', GetUnitX(h) + 350.0 * Cos(a), GetUnitY(h) + 350.0 * Sin(a), GetUnitFacing(h) + 180.0)
    local integer k = 0
    local integer n
    local item it
    local item ni
    call SetHeroLevel(c, GetHeroLevel(h), false)
    call SetHeroStr(c, 3 * GetHeroStr(h, true) + GetHeroStr(h, false), true)
    call SetHeroAgi(c, 3 * GetHeroAgi(h, true) + GetHeroAgi(h, false), true)
    call SetHeroInt(c, 3 * GetHeroInt(h, true) + GetHeroInt(h, false), true)
    set n = GetUnitAbilityLevel(h, 'A0Q1')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q1')
        set n = n - 1
    endloop
    set n = GetUnitAbilityLevel(h, 'A0Q2')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q2')
        set n = n - 1
    endloop
    set n = GetUnitAbilityLevel(h, 'A0Q3')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q3')
        set n = n - 1
    endloop
    set n = GetUnitAbilityLevel(h, 'A0Q4')
    loop
        exitwhen n <= 0
        call SelectHeroSkill(c, 'A0Q4')
        set n = n - 1
    endloop
    loop
        exitwhen k > 5
        set it = UnitItemInSlot(h, k)
        if it != null then
            set ni = CreateItem(GetItemTypeId(it), GetUnitX(c), GetUnitY(c))
            call SetItemCharges(ni, GetItemCharges(it))
            call SetItemDropOnDeath(ni, false)
            call SetItemDroppable(ni, false)
            call UnitAddItem(c, ni)
        endif
        set k = k + 1
    endloop
    call SetUnitState(c, UNIT_STATE_LIFE, GetUnitState(c, UNIT_STATE_MAX_LIFE))
    call SetUnitState(c, UNIT_STATE_MANA, GetUnitState(c, UNIT_STATE_MAX_MANA))
    call SetUnitVertexColor(c, 90, 60, 150, 200)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(c), GetUnitY(c)))
    call TriggerRegisterUnitEvent(trgZvShadow, c, EVENT_UNIT_DEATH)
    call IssueTargetOrder(c, "attack", h)
    call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
    call Msg("|cff9370dbThe Shadow of Zovaal|r tears itself free from " + GetPlayerName(GetOwningPlayer(h)) + "'s Jailer - four times his might! Destroy it to claim the Seal of the Jailer.")
    set c = null
    set it = null
    set ni = null
endfunction

function ZV_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    if GetUnitTypeId(h) == 'H0ZV' and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not LoadBoolean(ZV_HT, GetHandleId(h), 0) then
        call SaveBoolean(ZV_HT, GetHandleId(h), 0, true)
        call ZV_Spawn(h)
    endif
    set h = null
endfunction

function ZV_OnShadowDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local integer k = 0
    loop
        exitwhen k > 5
        if UnitItemInSlot(c, k) != null then
            call RemoveItem(UnitItemInSlot(c, k))
        endif
        set k = k + 1
    endloop
    call CreateItem('I0ZS', GetUnitX(c), GetUnitY(c))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", GetUnitX(c), GetUnitY(c)))
    call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
    call Msg("The Shadow of Zovaal is destroyed - the |cff9370dbSeal of the Jailer|r lies on the ground.")
    call ShowUnit(c, false)
    set c = null
endfunction

function ZV_Line takes string s, unit u, real z, integer row returns nothing
    local texttag t = CreateTextTag()
    call SetTextTagText(t, s, 0.024)
    call SetTextTagPos(t, GetUnitX(u) - 160.0, GetUnitY(u), z + 30.0 * row)
    call SetTextTagColor(t, 200, 160, 255, 255)
    call SetTextTagPermanent(t, false)
    call SetTextTagLifespan(t, 8.0)
    call SetTextTagFadepoint(t, 6.0)
    call SetTextTagVisibility(t, true)
    set t = null
endfunction

function ZV_Unseal takes unit h returns nothing
    local player p = GetOwningPlayer(h)
    local integer s0 = GetHeroStr(h, false)
    local integer a0 = GetHeroAgi(h, false)
    local integer i0 = GetHeroInt(h, false)
    local real hp0 = GetUnitState(h, UNIT_STATE_MAX_LIFE)
    local real mp0 = GetUnitState(h, UNIT_STATE_MAX_MANA)
    local integer k = 0
    local effect e = AddSpecialEffectTarget("Abilities\\Spells\\Other\\Doom\\DoomTarget.mdl", h, "overhead")
    local unit n
    call SetUnitInvulnerable(h, true)
    call PauseUnit(h, true)
    call SetUnitAnimation(h, "spell")
    call Msg(GetPlayerName(p) + "'s Zovaal breaks the |cff9370dbSeal of the Jailer|r...")
    loop
        exitwhen k >= 5
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", GetUnitX(h) + GetRandomReal(-150.0, 150.0), GetUnitY(h) + GetRandomReal(-150.0, 150.0)))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\DeathCoil\\DeathCoilSpecialArt.mdl", h, "chest"))
        call TriggerSleepAction(0.6)
        set k = k + 1
    endloop
    call DestroyEffect(e)
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(h), GetUnitY(h)))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Other\\Doom\\DoomDeath.mdl", GetUnitX(h), GetUnitY(h)))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Thunderclap\\ThunderClapCaster.mdl", GetUnitX(h), GetUnitY(h)))
    call TerrainDeformCrater(GetUnitX(h), GetUnitY(h), 350.0, 60.0, 600, false)
    call PauseUnit(h, false)
    call SetUnitInvulnerable(h, false)
    set n = ReplaceUnitBJ(h, 'H0ZU', bj_UNIT_STATE_METHOD_MAXIMUM)
    call SetHeroStr(n, R2I(3.5 * s0 + 0.5), true)
    call SetHeroAgi(n, R2I(3.5 * a0 + 0.5), true)
    call SetHeroInt(n, R2I(3.5 * i0 + 0.5), true)
    call SetUnitState(n, UNIT_STATE_LIFE, GetUnitState(n, UNIT_STATE_MAX_LIFE))
    call SetUnitState(n, UNIT_STATE_MANA, GetUnitState(n, UNIT_STATE_MAX_MANA))
    call SetPlayerTechMaxAllowed(p, 'H0ZV', 0)
    call SetUnitInvulnerable(n, true)
    if 24 >= 0 then
        call SetUnitAnimationByIndex(n, 24)
    endif
    call ZV_Line("Mana  " + I2S(R2I(mp0)) + "  ->  " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_MANA))), n, 260.0, 0)
    call ZV_Line("Hit points  " + I2S(R2I(hp0)) + "  ->  " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_LIFE))), n, 260.0, 1)
    call ZV_Line("Intelligence  " + I2S(i0) + "  ->  " + I2S(GetHeroInt(n, false)), n, 260.0, 2)
    call ZV_Line("Agility  " + I2S(a0) + "  ->  " + I2S(GetHeroAgi(n, false)), n, 260.0, 3)
    call ZV_Line("Strength  " + I2S(s0) + "  ->  " + I2S(GetHeroStr(n, false)), n, 260.0, 4)
    call Msg("|cff9370dbZOVAAL IS UNBOUND!|r  Strength " + I2S(s0) + " -> " + I2S(GetHeroStr(n, false)) + ", agility " + I2S(a0) + " -> " + I2S(GetHeroAgi(n, false)) + ", intelligence " + I2S(i0) + " -> " + I2S(GetHeroInt(n, false)) + ", hit points " + I2S(R2I(hp0)) + " -> " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_LIFE))) + ", mana " + I2S(R2I(mp0)) + " -> " + I2S(R2I(GetUnitState(n, UNIT_STATE_MAX_MANA))) + ". Learn his new death skills.")
    call SelectUnitForPlayerSingle(n, p)
    call TriggerSleepAction(2.0)
    call SetUnitInvulnerable(n, false)
    set n = null
    set e = null
endfunction

function ZV_OnUse takes nothing returns nothing
    if GetSpellAbilityId() == 'A00B' then
        if GetUnitTypeId(GetTriggerUnit()) == 'H0ZV' then
            call ZV_Unseal(GetTriggerUnit())
        endif
    elseif GetSpellAbilityId() == 'A1Z3' then
        call ZV_Sentence()
    endif
endfunction

function ZV_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == 'I0ZS' then
        if GetUnitTypeId(u) != 'H0ZV' then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only the sealed Zovaal can carry the Seal of the Jailer.")
        elseif GetPlayerController(GetOwningPlayer(u)) == MAP_CONTROL_COMPUTER then
            call UnitUseItem(u, it)
        endif
    endif
    set u = null
    set it = null
endfunction

function ZV_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local integer i = 0
    set ZV_HT = InitHashtable()
    set trgZvShadow = CreateTrigger()
    call TriggerAddAction(trgZvShadow, function ZV_OnShadowDeath)
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function ZV_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function ZV_OnUse)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function ZV_OnPick)
    loop
        exitwhen i > 11
        call SetPlayerTechMaxAllowed(Player(i), 'H0ZU', 1)
        set i = i + 1
    endloop
    set t = null
endfunction


//===========================================================================
//  Xal'atath: Voidflame stance (voidflame.py)
//===========================================================================
function VF_Ok takes unit u, player p returns boolean
    return GetWidgetLife(u) > 0.405 and IsUnitEnemy(u, p) and not IsUnitType(u, UNIT_TYPE_STRUCTURE) and not IsUnitType(u, UNIT_TYPE_MAGIC_IMMUNE) and GetUnitAbilityLevel(u, 'Aloc') == 0
endfunction

function VF_Area takes unit c, real x, real y, real r, real dmg returns nothing
    local group g = CreateGroup()
    local unit u
    local player p = GetOwningPlayer(c)
    call GroupEnumUnitsInRange(g, x, y, r, null)
    loop
        set u = FirstOfGroup(g)
        exitwhen u == null
        call GroupRemoveUnit(g, u)
        if VF_Ok(u, p) then
            call UnitDamageTarget(c, u, dmg, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
    endloop
    call DestroyGroup(g)
    set g = null
endfunction

// voidflame burn: one burn per target; a new one refreshes the time and keeps the higher damage
function VF_Burn takes unit a, unit v, real dps, integer ticks returns nothing
    local integer h = GetHandleId(v)
    local boolean running = LoadInteger(VF_HT, h, 0) > 0
    call SaveInteger(VF_HT, h, 0, IMaxBJ(ticks, LoadInteger(VF_HT, h, 0)))
    if not running or dps > LoadReal(VF_HT, h, 1) then
        call SaveReal(VF_HT, h, 1, RMaxBJ(dps, LoadReal(VF_HT, h, 1)))
    endif
    if running then
        return
    endif
    loop
        exitwhen LoadInteger(VF_HT, h, 0) <= 0 or GetWidgetLife(v) <= 0.405
        call TriggerSleepAction(1.0)
        if GetWidgetLife(v) > 0.405 then
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", v, "chest"))
            call UnitDamageTarget(a, v, LoadReal(VF_HT, h, 1), false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        endif
        call SaveInteger(VF_HT, h, 0, LoadInteger(VF_HT, h, 0) - 1)
    endloop
    call FlushChildHashtable(VF_HT, h)
endfunction

function VF_Lance takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit v = GetSpellTargetUnit()
    local integer lv = GetUnitAbilityLevel(c, 'A2V1')
    local real d = SquareRoot((GetUnitX(v) - GetUnitX(c)) * (GetUnitX(v) - GetUnitX(c)) + (GetUnitY(v) - GetUnitY(c)) * (GetUnitY(v) - GetUnitY(c)))
    call TriggerSleepAction(RMinBJ(0.8, d / 900.0))
    if GetWidgetLife(v) > 0.405 then
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", v, "chest"))
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Human\\Feedback\\SpellBreakerAttack.mdl", v, "origin"))
        call UnitDamageTarget(c, v, 10.0 + 60.0 * lv, false, false, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC, WEAPON_TYPE_WHOKNOWS)
        call VF_Burn(c, v, 5.0 + 10.0 * lv, 4)
    endif
    set c = null
    set v = null
endfunction

function VF_Eruption takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local real dmg = 15.0 + 30.0 * GetUnitAbilityLevel(c, 'A2V2')
    local integer i = 0
    local integer k
    loop
        exitwhen i >= 3
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", x, y))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", x, y))
        set k = 0
        loop
            exitwhen k >= 6
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", x + (120.0 + 60.0 * i) * Cos(k * 1.0472 + i * 0.5), y + (120.0 + 60.0 * i) * Sin(k * 1.0472 + i * 0.5)))
            set k = k + 1
        endloop
        call VF_Area(c, x, y, 275.0, dmg)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set c = null
endfunction

function VF_Cataclysm takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local real x = GetSpellTargetX()
    local real y = GetSpellTargetY()
    local integer i = 0
    local integer k
    local real a
    local real r
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
    loop
        exitwhen i >= 10
        set k = 0
        loop
            exitwhen k >= 4
            set a = GetRandomReal(0.0, 6.2832)
            set r = GetRandomReal(40.0, 330.0)
            call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", x + r * Cos(a), y + r * Sin(a)))
            set k = k + 1
        endloop
        set a = GetRandomReal(0.0, 6.2832)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", x + 200.0 * Cos(a), y + 200.0 * Sin(a)))
        call VF_Area(c, x, y, 350.0, 25.0)
        call TriggerSleepAction(0.5)
        set i = i + 1
    endloop
    set k = 0
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", x + 250.0 * Cos(k * 0.7854), y + 250.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Human\\Feedback\\ArcaneTowerAttack.mdl", x, y))
    call TerrainDeformCrater(x, y, 350.0, 50.0, 500, false)
    call VF_Area(c, x, y, 350.0, 250.0)
    set c = null
endfunction

function VF_OnSpell takes nothing returns nothing
    local integer id = GetSpellAbilityId()
    if id == 'A2V1' then
        call VF_Lance()
    elseif id == 'A2V2' then
        call VF_Eruption()
    elseif id == 'A2V4' then
        call VF_Cataclysm()
    endif
endfunction

function VF_OnAttack takes nothing returns nothing
    local unit a = GetAttacker()
    local unit v = GetTriggerUnit()
    local integer lv = GetUnitAbilityLevel(a, 'A2V3')
    local real dps = 0.0
    if UnitHasItemOfTypeBJ(a, 'I0VF') then
        set dps = 12.0
    endif
    if lv > 0 and GetUnitTypeId(a) == 'H0XB' then
        set dps = RMaxBJ(dps, 2.0 + 6.0 * lv)
    endif
    if dps > 0.0 and VF_Ok(v, GetOwningPlayer(a)) then
        call VF_Burn(a, v, dps, 3)
    endif
    set a = null
    set v = null
endfunction

function VF_Siege_Type takes integer k returns integer
    if k == 0 then
        return 'nvdw'
    elseif k == 1 then
        return 'nvdw'
    elseif k == 2 then
        return 'nvdw'
    elseif k == 3 then
        return 'nvdw'
    elseif k == 4 then
        return 'nvdw'
    elseif k == 5 then
        return 'nvdw'
    elseif k == 6 then
        return 'nvdg'
    elseif k == 7 then
        return 'nvdg'
    elseif k == 8 then
        return 'nvdg'
    elseif k == 9 then
        return 'nvde'
    endif
    return 'nvdw'
endfunction

// the stance switch is refused until she has carried the Voidflame Ember
function VF_OnOrder takes nothing returns nothing
    local unit u = GetTriggerUnit()
    if GetIssuedOrderId() == OrderId("robogoblin") and GetUnitTypeId(u) == 'H0XA' and not LoadBoolean(VF_HD, GetHandleId(u), 2) then
        call PauseUnit(u, true)
        call IssueImmediateOrder(u, "stop")
        call PauseUnit(u, false)
        call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffff6060Voidflame Ascension is locked: at level 10 the Void comes for her - defeat its ten creatures and take the Voidflame Ember.|r")
    endif
    set u = null
endfunction

// level 10: ten void creatures appear around her at once
function VF_Siege takes unit h returns nothing
    local integer k = 0
    local real a
    local real x
    local real y
    local unit c
    loop
        exitwhen k >= 10
        set a = k * 6.2832 / 10
        set x = GetUnitX(h) + 500.0 * Cos(a)
        set y = GetUnitY(h) + 500.0 * Sin(a)
        set c = CreateUnit(Player(PLAYER_NEUTRAL_AGGRESSIVE), VF_Siege_Type(k), x, y, a * bj_RADTODEG + 180.0)
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", x, y))
        call SaveUnitHandle(VF_HD, GetHandleId(c), 0, h)
        call TriggerRegisterUnitEvent(trgVfVoid, c, EVENT_UNIT_DEATH)
        call IssueTargetOrder(c, "attack", h)
        set k = k + 1
    endloop
    call SaveInteger(VF_HD, GetHandleId(h), 1, 10)
    call PingMinimap(GetUnitX(h), GetUnitY(h), 4.0)
    call Msg("|cffcc66ffThe Void comes for " + GetPlayerName(GetOwningPlayer(h)) + "'s Xal'atath!|r Defeat its ten creatures to claim the Voidflame Ember.")
    set c = null
endfunction

function VF_OnLevel takes nothing returns nothing
    local unit h = GetTriggerUnit()
    local integer id = GetUnitTypeId(h)
    if (id == 'H0XA' or id == 'H0XB') and GetHeroLevel(h) >= 10 and GetOwningPlayer(h) != Player(PLAYER_NEUTRAL_AGGRESSIVE) and not LoadBoolean(VF_HD, GetHandleId(h), 3) then
        call SaveBoolean(VF_HD, GetHandleId(h), 3, true)
        call VF_Siege(h)
    endif
    set h = null
endfunction

function VF_OnVoidDeath takes nothing returns nothing
    local unit c = GetTriggerUnit()
    local unit h = LoadUnitHandle(VF_HD, GetHandleId(c), 0)
    local integer n = LoadInteger(VF_HD, GetHandleId(h), 1) - 1
    call FlushChildHashtable(VF_HD, GetHandleId(c))
    call SaveInteger(VF_HD, GetHandleId(h), 1, n)
    if n == 0 then
        call CreateItem('I0VF', GetUnitX(c), GetUnitY(c))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(c), GetUnitY(c)))
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", GetUnitX(c), GetUnitY(c)))
        call PingMinimap(GetUnitX(c), GetUnitY(c), 4.0)
        call Msg("The last void creature falls - the |cffcc66ffVoidflame Ember|r lies on the ground.")
    endif
    set c = null
    set h = null
endfunction

function VF_OnPick takes nothing returns nothing
    local unit u = GetTriggerUnit()
    local item it = GetManipulatedItem()
    if GetItemTypeId(it) == 'I0VF' then
        if GetUnitTypeId(u) != 'H0XA' and GetUnitTypeId(u) != 'H0XB' then
            call UnitRemoveItem(u, it)
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "Only Xal'atath can carry the Voidflame Ember.")
        elseif not LoadBoolean(VF_HD, GetHandleId(u), 2) then
            call SaveBoolean(VF_HD, GetHandleId(u), 2, true)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", u, "chest"))
            call DisplayTextToPlayer(GetOwningPlayer(u), 0, 0, "|cffcc66ffVoidflame Ascension unlocked|r - press D to become the Voidflame.")
        endif
    endif
    set u = null
    set it = null
endfunction

function VF_Flare takes unit u returns nothing
    local integer k = 0
    call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\Demon\\DarkPortal\\DarkPortalTarget.mdl", GetUnitX(u), GetUnitY(u)))
    loop
        exitwhen k >= 8
        call DestroyEffect(AddSpecialEffect("Abilities\\Spells\\NightElf\\ManaBurn\\ManaBurnTarget.mdl", GetUnitX(u) + 160.0 * Cos(k * 0.7854), GetUnitY(u) + 160.0 * Sin(k * 0.7854)))
        set k = k + 1
    endloop
    call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl", u, "chest"))
endfunction

function VF_Each takes nothing returns nothing
    local unit u = GetEnumUnit()
    local player p = GetOwningPlayer(u)
    local integer pid = GetPlayerId(p)
    local boolean alt = GetUnitTypeId(u) == 'H0XB'
    local integer i = 0
    local integer lv
    if GetUnitTypeId(u) == 0 then
        call GroupRemoveUnit(VF_G, u)
        set u = null
        return
    endif
    loop
        exitwhen i > 3
        set lv = GetUnitAbilityLevel(u, VF_S[i])
        if lv > 0 then
            if GetUnitAbilityLevel(u, VF_A[i]) == 0 then
                call UnitAddAbility(u, VF_A[i])
                call UnitMakeAbilityPermanent(u, true, VF_A[i])
                call SetPlayerAbilityAvailable(p, VF_A[i], alt)
            endif
            if GetUnitAbilityLevel(u, VF_A[i]) != lv then
                call SetUnitAbilityLevel(u, VF_A[i], lv)
            endif
        endif
        set i = i + 1
    endloop
    if alt != VF_Alt[pid] then
        set VF_Alt[pid] = alt
        set i = 0
        loop
            exitwhen i > 3
            call SetPlayerAbilityAvailable(p, VF_S[i], not alt)
            call SetPlayerAbilityAvailable(p, VF_A[i], alt)
            set i = i + 1
        endloop
        call VF_Flare(u)
        if alt then
            call SetPlayerTechMaxAllowed(p, 'H0XA', 0)
            call DisplayTextToPlayer(p, 0, 0, "|cffcc66ffXal'atath becomes the Voidflame.|r")
        else
            call SetPlayerTechMaxAllowed(p, 'H0XA', 1)
        endif
    endif
    set u = null
endfunction

function VF_Tick takes nothing returns nothing
    call ForGroup(VF_G, function VF_Each)
endfunction

function VF_Enter takes nothing returns nothing
    local integer id = GetUnitTypeId(GetTriggerUnit())
    if id == 'H0XA' or id == 'H0XB' then
        call GroupAddUnit(VF_G, GetTriggerUnit())
    endif
endfunction

function VF_Init takes nothing returns nothing
    local trigger t = CreateTrigger()
    local region r = CreateRegion()
    local integer i = 0
    set VF_HT = InitHashtable()
    set VF_HD = InitHashtable()
    set VF_G = CreateGroup()
    set VF_S[0] = 'A0X1'
    set VF_A[0] = 'A2V1'
    set VF_S[1] = 'A0X2'
    set VF_A[1] = 'A2V2'
    set VF_S[2] = 'A0X3'
    set VF_A[2] = 'A2V3'
    set VF_S[3] = 'A0X7'
    set VF_A[3] = 'A2V4'
    call RegionAddRect(r, bj_mapInitialPlayableArea)
    call TriggerRegisterEnterRegion(t, r, null)
    call TriggerAddAction(t, function VF_Enter)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_SPELL_EFFECT)
    call TriggerAddAction(t, function VF_OnSpell)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ATTACKED)
    call TriggerAddAction(t, function VF_OnAttack)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_ISSUED_ORDER)
    call TriggerAddAction(t, function VF_OnOrder)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_HERO_LEVEL)
    call TriggerAddAction(t, function VF_OnLevel)
    set t = CreateTrigger()
    call TriggerRegisterAnyUnitEventBJ(t, EVENT_PLAYER_UNIT_PICKUP_ITEM)
    call TriggerAddAction(t, function VF_OnPick)
    set trgVfVoid = CreateTrigger()
    call TriggerAddAction(trgVfVoid, function VF_OnVoidDeath)
    call TimerStart(CreateTimer(), 0.25, true, function VF_Tick)
    loop
        exitwhen i > 11
        set VF_Alt[i] = false
        set i = i + 1
    endloop
    set t = null
    set r = null
endfunction


function main takes nothing returns nothing
    local timer tb = CreateTimer()
    call SetCameraBounds(-15104.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), -15360.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM), 15104.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), 15360.0 - GetCameraMargin(CAMERA_MARGIN_TOP), -15104.0 + GetCameraMargin(CAMERA_MARGIN_LEFT), 15360.0 - GetCameraMargin(CAMERA_MARGIN_TOP), 15104.0 - GetCameraMargin(CAMERA_MARGIN_RIGHT), -15360.0 + GetCameraMargin(CAMERA_MARGIN_BOTTOM))
    call SetDayNightModels("Environment\\DNC\\DNCLordaeron\\DNCLordaeronTerrain\\DNCLordaeronTerrain.mdl", "Environment\\DNC\\DNCLordaeron\\DNCLordaeronUnit\\DNCLordaeronUnit.mdl")
    call NewSoundEnvironment("Default")
    call SetAmbientDaySound("AshenvaleDay")
    call SetAmbientNightSound("AshenvaleNight")
    call SetMapMusic("Music", true, 0)
    call SetTerrainFogEx(0, 2400.0, 7400.0, 0.0, 0.30, 0.42, 0.40)
    call SetFloatGameState(GAME_STATE_TIME_OF_DAY, 9.0)
    call CreateNeutralPassiveBuildings()
    call CreateNeutralHostile()
    call CreateVaults()
    call SetupDivine()
    call InitBlizzard()
    call VF_Init()
    call ZV_Init()
    call AX_Init()
    call WM_Init()
    call TY_Init()
    call MO_Init()
    call H7_Init()
    call H6_Init()
    call KL_Init()
    call H4_Init()
    call VR_Init()
    call DR_Init()
    call H3_Init()
    call DX_Init()
    call KY_Init()
    call LK_InitGlobals()
    call LK_InitTriggers()
    call LK_Limit()
    call InitGlobals()
    call InitCustomTriggers()
    call RunInitializationTriggers()
    call SetupTeams()
    call GiveStartResources()
    call CreateWeather()
    set trgDrop = CreateTrigger()
    call TriggerRegisterPlayerUnitEvent(trgDrop, Player(PLAYER_NEUTRAL_AGGRESSIVE), EVENT_PLAYER_UNIT_DEATH, null)
    call TriggerAddAction(trgDrop, function Creep_DropItem)
    call TimerStart(tb, 1.5, false, function Begin)
    set tb = null
endfunction

function config takes nothing returns nothing
    call SetMapName("Whispering Wilds 6v6 - AI Wars")
    call SetMapDescription("6 vs 6 hidden in an ancient Ashenvale forest. COMPLETELY RANDOM SPAWNS: eighteen base glades all over the map, any player can start in any of them - allies and enemies must be found. Winding trails, lakes, plateaus and creeps. Host chooses an AI difficulty tier (8 levels).")
    call SetPlayers(12)
    call SetTeams(12)
    call SetGamePlacement(MAP_PLACEMENT_TEAMS_TOGETHER)
    call DefineStartLocation(0, -3584.0, -12544.0)
    call DefineStartLocation(1, -13184.0, -12032.0)
    call DefineStartLocation(2, -9088.0, -6656.0)
    call DefineStartLocation(3, -6400.0, -640.0)
    call DefineStartLocation(4, -12544.0, -512.0)
    call DefineStartLocation(5, -10112.0, 4864.0)
    call DefineStartLocation(6, 3584.0, 12544.0)
    call DefineStartLocation(7, 13184.0, 12032.0)
    call DefineStartLocation(8, 9088.0, 6656.0)
    call DefineStartLocation(9, 6400.0, 640.0)
    call DefineStartLocation(10, 12544.0, 512.0)
    call DefineStartLocation(11, 10112.0, -4864.0)
    call RandomizeStarts()
    call InitCustomPlayerSlots()
    call InitCustomTeams()
endfunction
