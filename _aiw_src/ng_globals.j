// ---- ng_code.j: the Naga race (ng_data.py)
boolean array NG_Is
boolean NG_On = false
hashtable NG_HT = InitHashtable()
group NG_G = CreateGroup()
location NG_Loc = Location(0.0, 0.0)
real NG_Now = 0.0
integer NG_Ticks = 0
// the tide
boolean NG_High = false
real NG_Lift = 0.0
timer NG_Clock = CreateTimer()
timerdialog NG_Dlg = null
real array NG_Rad
// what floods the land: a building or a pool, its place, the level of its tide and the radius the grid has for it
integer NG_SN = 0
unit array NG_SU
real array NG_SX
real array NG_SY
real array NG_SR
real array NG_ST
integer NG_SNext = 0
integer NG_DNext = 0
integer NG_Sweeps = 0
// the grid of water sheets: how many sources reach a cell, its sheet, the ground under it, the list of wet cells
real NG_GX = 0.0
real NG_GY = 0.0
integer NG_GW = 0
integer NG_GH = 0
integer array NG_CN
effect array NG_CE
real array NG_CZ
integer NG_AN = 0
integer array NG_AL
integer array NG_AI
// who swims: every fighter on the ground and every hero, in four parts (one each quarter of a second); who is under water,
// who lies in wait; the enslaved
group array NG_Swim
integer NG_Part = 0
integer NG_NextPart = 0
group NG_Under = CreateGroup()
group NG_Lying = CreateGroup()
integer NG_OrdLie = 0
integer NG_OrdHold = 0
group NG_Slaves = CreateGroup()
group NG_Fresh = CreateGroup()
integer NG_FreshN = 0
integer NG_Count2 = 0
player NG_CountP = null
// spells that last: zones (1 tempest, 2 healing sea, 3 the arms of the Old God, 4 judgment) and marks on a unit
integer NG_ZN = 0
integer array NG_ZK
unit array NG_ZU
real array NG_ZX
real array NG_ZY
real array NG_ZR
real array NG_ZD
real array NG_ZT
real array NG_ZE
real array NG_ZP
integer array NG_ZS
effect array NG_ZF
integer NG_MN = 0
unit array NG_MU
unit array NG_MV
real array NG_MR
real array NG_MD
real array NG_MT
real array NG_ME
effect array NG_MF
// shells that take blows: 1 bubbles, 2 a shield of lightning, 3 Naj'entus' shield; the Waverider's belt of storm water
group array NG_ShG
integer array NG_ShN
integer NG_ShK = 0
integer NG_ShC = 0
group NG_RetG = CreateGroup()
integer NG_RetN = 0
group NG_G2 = CreateGroup()
real NG_MissT = 0.0
// Spell Eaters; minds held by Mind Flayers; buildings held by the Old God
integer NG_EN = 0
unit array NG_EU
integer NG_YN = 0
unit array NG_YU
unit array NG_YV
player array NG_YP
player array NG_YO
boolean array NG_YS
effect array NG_YE
integer NG_KN = 0
unit array NG_KU
real array NG_KT
effect array NG_KE
// what moves: waves and units thrown back
timer NG_Fast = CreateTimer()
boolean NG_FastOn = false
integer NG_WN = 0
unit array NG_WU
real array NG_WX
real array NG_WY
real array NG_WA
real array NG_WL
real array NG_WD
real array NG_WP
real array NG_WR
// how long the next wave slows whom it meets (0 = not)
real NG_Chill = 0.0
real array NG_WS
effect array NG_WF
group array NG_WG
integer NG_PN = 0
unit array NG_PU
real array NG_PA
real array NG_PL
real array NG_PS
boolean array NG_PW
// the drops of a Bubble Blast: caster, place, ground, height, time until it falls, damage, effect
integer NG_OC = 0
unit array NG_OU
real array NG_OX
real array NG_OY
real array NG_OZ
real array NG_OH
real array NG_OT
real array NG_OD
effect array NG_OF
