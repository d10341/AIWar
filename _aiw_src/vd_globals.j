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
