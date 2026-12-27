// hl_code.j: heroes refunded this moment (HL_Remove), and the debug map's check of each (HL_Probe)
timer HL_T = null
timer HL_T2 = null
integer HL_N = 0
unit array HL_U
integer array HL_P
integer array HL_Id
unit array HL_Src
boolean array HL_Shop
unit HL_From = null
boolean HL_Sold = false
integer HL_QN = 0
unit array HL_QA
integer array HL_QP
integer array HL_QId
boolean HL_Debug = false
string HL_Note = ""
group HL_Altars = CreateGroup()
integer HL_UP = 0
integer HL_UN = 0
integer HL_Next = 0
timer HL_T3 = null
integer HL_CN = 0
unit array HL_CA
hashtable HL_HT = InitHashtable()
integer HL_Ticks = 0
boolean HL_Probing = false
string HL_NoteFn = ""
integer array HL_CG
integer array HL_CL
timer HL_T4 = null
integer HL_VN = 0
unit array HL_VA
integer array HL_VId
integer array HL_VG
integer array HL_VL
// the free hero (HL_Tokens): the tokens a player was last seen with, those at an order (HL_CT, HL_VT), and whether his free
// hero is in training now
integer array HL_Tok
integer array HL_CT
integer array HL_VT
boolean array HL_Gift
