// ---- vd_code.j: the Void race (vd_data.py)
boolean array VD_Is
hashtable VD_HT = InitHashtable()
group VD_Voidlings = CreateGroup()
group VD_Homing = CreateGroup()
group VD_Walkers = CreateGroup()
group VD_Tmp = CreateGroup()
integer VD_OrdHarvest = 0
integer VD_OrdReturn = 0
integer VD_OrdSmart = 0
integer VD_OrdStop = 0
integer VD_OrdResume = 0
integer VD_OrdHold = 0
real VD_Now = 0.0
integer VD_Ticks = 0
rect VD_Rect = null
destructable VD_Best = null
real VD_BestD = 0.0
real VD_CX = 0.0
real VD_CY = 0.0
trigger VD_TreeDie = null
trigger VD_GateHit = null
effect array VD_FxE
real array VD_FxT
integer VD_FxN = 0
unit array VD_BlC
real array VD_BlX
real array VD_BlY
real array VD_BlR
real array VD_BlD
real array VD_BlT
integer array VD_BlS
string array VD_BlFx
integer VD_BlN = 0
string array VD_LogL
integer VD_LogN = 0
integer VD_LogFile = 0
boolean VD_Debug = false
boolean VD_Trace = false
integer array VD_LumLast
boolean VD_Fast = false
group VDM_G = CreateGroup()
integer VDM_N = 0
unit VDM_Skip = null
string VD_LastOrd = ""
sound VD_ErrSnd = null
// ---- the beasts of the Void: what each has eaten, its stage, its hunger (vd_code.j "the beasts")
boolean VD_On = false
boolean VD_All = false
unit array VD_BeU
integer array VD_BeK
integer array VD_BeS
real array VD_BeM
real array VD_BeH
real array VD_BeT
real array VD_BeF
real array VD_BeQ
integer VD_BeN = 0
integer VD_BeI = 0
integer VD_Sweeps = 0
integer array VD_KF
real array VD_KS
group VD_G = CreateGroup()
group VD_G2 = CreateGroup()
location VD_Loc = Location(0.0, 0.0)
unit array VD_CoU
real array VD_CoT
integer VD_CoN = 0
lightning array VD_LiL
real array VD_LiT
integer VD_LiN = 0
unit array VD_MgU
integer array VD_MgK
integer VD_MgN = 0
unit array VD_RaU
unit array VD_RaG
integer VD_RaN = 0
unit array VD_CdU
integer array VD_CdA
real array VD_CdM
integer VD_CdN = 0
unit array VD_HoU
real array VD_HoX
real array VD_HoY
real array VD_HoT
real array VD_HoR
real array VD_HoP
real array VD_HoA
real array VD_HoD
effect array VD_HoE
integer VD_HoN = 0
unit array VD_PuU
real array VD_PuX
real array VD_PuY
real array VD_PuL
integer VD_PuN = 0
timer VD_Quick = CreateTimer()
boolean VD_QuickOn = false
unit array VD_ZoU
real array VD_ZoX
real array VD_ZoY
real array VD_ZoT
real array VD_ZoD
integer VD_ZoN = 0
unit array VD_FlU
real array VD_FlX
real array VD_FlY
real array VD_FlT
integer VD_FlN = 0
unit array VD_ThV
unit array VD_ThS
integer VD_ThN = 0
unit array VD_FlS
// ---- the heroes of the Void (vd_heroes.j says what each list is)
timer VD_Hq = CreateTimer()
boolean VD_HqOn = false
group VD_G3 = CreateGroup()
unit array VD_HrU
integer VD_HrN = 0
unit VD_Mine = null
real VD_GrowT = 0.0
item VD_Probe = null
unit array VD_HtU
unit array VD_HdU
real array VD_HdT
effect array VD_HdE
integer VD_HdN = 0
effect array VD_MiE
unit array VD_MiC
unit array VD_MiU
real array VD_MiX
real array VD_MiY
real array VD_MiV
real array VD_MiD
integer VD_MiN = 0
unit array VD_SoV
unit array VD_SoC
real array VD_SoX
real array VD_SoY
integer array VD_SoS
real array VD_SoA
real array VD_SoB
real array VD_SoT
real array VD_SoH
effect array VD_SoE
effect array VD_SoW
lightning array VD_SoL
integer VD_SoN = 0
real array VD_GrX
real array VD_GrY
real array VD_GrT
integer VD_GrI = 0
unit array VD_ShC
unit array VD_ShV
real array VD_ShT
boolean array VD_ShG
effect array VD_ShE
effect array VD_ShF
integer VD_ShN = 0
unit array VD_LkU
unit array VD_LkC
real array VD_LkT
real array VD_LkA
real array VD_LkP
real array VD_LkS
lightning array VD_LkL
effect array VD_LkE
integer VD_LkN = 0
boolean VD_LkBusy = false
unit array VD_RfU
unit array VD_RfC
integer array VD_RfL
real array VD_RfT
unit array VD_RfA
unit array VD_RfB
integer VD_RfN = 0
unit VD_RsU = null
real VD_RsT = 0.0
boolean VD_RsBusy = false
unit array VD_UwC
real array VD_UwT
real array VD_UwP
integer array VD_UwM
integer VD_UwN = 0
integer VD_OrdUnweave = 0
effect array VD_CrE
unit array VD_CrC
real array VD_CrX
real array VD_CrY
real array VD_CrT
real array VD_CrH
integer VD_CrN = 0
real array VD_SpX
real array VD_SpY
real array VD_SpT
integer array VD_SpK
integer array VD_SpP
integer VD_SpN = 0
integer VD_SpI = 0
unit array VD_GvU
unit array VD_GvC
real array VD_GvT
real array VD_GvD
boolean array VD_GvF
integer VD_GvN = 0
effect array VD_StE
unit array VD_StC
real array VD_StX
real array VD_StY
real array VD_StA
real array VD_StB
integer array VD_StK
integer VD_StN = 0
