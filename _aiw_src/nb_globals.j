// ---- nb_code.j: the Nerubian race (nb_data.py)
boolean array NB_Is
hashtable NB_HT = InitHashtable()
group NB_G = CreateGroup()
real NB_Now = 0.0
integer NB_Ticks = 0
integer NB_Sweeps = 0
integer NB_OrdOut = 0
integer NB_OrdSmart = 0
integer NB_OrdAttack = 0
boolean NB_Own = false
boolean NB_Taking = false
real NB_SX = 0.0
real NB_SY = 0.0
// the Egg Sacs, and whether something grows in one; the meeting point of what hatches (the last one a player gave a sac)
integer NB_EN = 0
unit array NB_EU
boolean array NB_EB
boolean array NB_RS
real array NB_RX
real array NB_RY
// sacs whose fighter has just hatched, orders for a second one in a busy sac: both looked at a moment later
timer NB_Soon = CreateTimer()
integer NB_FN = 0
unit array NB_FU
unit array NB_FH
integer NB_ON = 0
unit array NB_OU
integer array NB_OG
integer array NB_OL
// the buildings that lay sacs: how far the next one is, the Tender inside; the Tenders inside
integer NB_BN = 0
unit array NB_BU
real array NB_BT
unit array NB_BQ
group NB_In = CreateGroup()
// tunnels: the exit of a player and the one before; who is on the way into one
integer NB_TN = 0
unit array NB_TU
unit array NB_Exit
unit array NB_Exit0
group NB_Walk = CreateGroup()
integer NB_WalkN = 0
// Trapdoor Spiders
integer NB_SN = 0
unit array NB_SU
integer NB_SNext = 0
// who rushes; the Devourers, Viziers and Behemoths; the best Mind-Eater Aura near a player's units
group NB_Rush = CreateGroup()
integer NB_RushN = 0
group NB_Dev = CreateGroup()
integer NB_DevN = 0
group NB_Viz = CreateGroup()
integer array NB_Mind
integer array NB_Mind2
group NB_Beh = CreateGroup()
unit NB_Dead = null
// places a spell lies on: 1 Regurgitate, 2 Sea of Bile, 3 Whiteout, 4 Grave Frost
integer NB_ZN = 0
integer array NB_ZK
unit array NB_ZU
real array NB_ZX
real array NB_ZY
real array NB_ZR
real array NB_ZD
real array NB_ZT
real array NB_ZP
real array NB_ZE
effect array NB_ZF
// spells that last on a unit: 1 Host (enemy), 2 nectar (friend), 3 Soul Prison
integer NB_MN = 0
integer array NB_MK
unit array NB_MU
unit array NB_MV
real array NB_MD
real array NB_MT
real array NB_ME
real array NB_MX
real array NB_MY
integer array NB_ML
effect array NB_MF
// Royal Clutches: the sac, how many Spiderlings are still to come, when the next
integer NB_CN = 0
unit array NB_CU
integer array NB_CL
real array NB_CT
// places a Seer looks at
integer NB_VN = 0
fogmodifier array NB_VF
real array NB_VT
