// ---- hb_code.j: the Highborne race (hb_data.py)
boolean array HB_Is
hashtable HB_HT = InitHashtable()
group HB_Graced = CreateGroup()
real HB_Now = 0.0
effect array HB_Fx
real array HB_FxEnd
integer HB_FxN = 0
// the Well of Eternity, one for each Highborne player: water, how much it holds, what flows in a second, the grade of its radiance
// (0 low .. 3 full, 4 while the Heart burns), the tier of the best hall, when it was last looked at
boolean HB_On = false
boolean HB_All = false
boolean HB_Busy = false
real array HB_W
real array HB_WM
real array HB_WF
integer array HB_WG
integer array HB_WT
real array HB_WS
real array HB_WHeart
real array HB_WRest
real array HB_WSay
boolean array HB_WDirty
integer HB_Turn = 0
group HB_G = CreateGroup()
group HB_G2 = CreateGroup()
unit array HB_Ha
integer array HB_HaN
unit array HB_Dr
real array HB_DrD
// the Fonts of the player looked at, and the roads of light of all (player * 64 + number)
unit array HB_Fo
unit array HB_FoP
real array HB_FoD
boolean array HB_FoI
integer array HB_FoA
integer array HB_FoN
real array HB_RX1
real array HB_RY1
real array HB_RX2
real array HB_RY2
integer array HB_RN
integer HB_RP = 0
integer HB_RK = -1
integer HB_RSum = 0
group HB_Road = CreateGroup()
// spells whose mana comes back, lightning that fades
unit array HB_CdU
integer array HB_CdA
real array HB_CdM
boolean array HB_CdC
integer HB_CdN = 0
lightning array HB_LiL
real array HB_LiT
integer HB_LiN = 0
// images of the Queen
integer array HB_QuP
real array HB_QuX
real array HB_QuY
real array HB_QuT
real array HB_QuH
effect array HB_QuE
effect array HB_QuR
integer HB_QuN = 0
group HB_Awed = CreateGroup()
// the sea giant of Sharas'dal, one for a player; its four holders (player * 4 + number)
unit array HB_GiU
real array HB_GiT
real array HB_GiW
unit array HB_GiH
real array HB_GiS
lightning array HB_GiL
integer HB_GiN = 0
timer HB_GiClock = CreateTimer()
integer HB_OrdHold = 0
integer HB_OrdDome = 0
integer HB_OrdFists = 0
// Arcanists who channel, and the domes they raise
unit array HB_ChU
real array HB_ChT
boolean array HB_ChD
integer HB_ChN = 0
integer array HB_DoP
real array HB_DoX
real array HB_DoY
effect array HB_DoE
integer HB_DoN = 0
// runes of Nar'thalas: Weight on the ground, Return on a friend
integer array HB_ZoP
real array HB_ZoX
real array HB_ZoY
real array HB_ZoT
integer HB_ZoN = 0
unit array HB_ReU
real array HB_ReT
real array HB_ReX
real array HB_ReY
effect array HB_ReE
effect array HB_ReG
integer HB_ReN = 0
// ---- the heroes of the Highborne (hb_heroes.j says what each list is)
timer HB_Hq = CreateTimer()
boolean HB_HqOn = false
group HB_G3 = CreateGroup()
unit array HB_HrU
integer HB_HrN = 0
integer HB_HrK = 0
unit array HB_DfS
unit array HB_DfV
real array HB_DfD
integer HB_DfN = 0
effect array HB_FyE
real array HB_FyX
real array HB_FyY
real array HB_FyA
real array HB_FyB
integer array HB_FyK
integer HB_FyN = 0
integer HB_Sn = 0
unit array HB_ArU
real array HB_ArX
real array HB_ArY
real array HB_ArT
real array HB_ArD
real array HB_ArS
boolean array HB_ArF
lightning array HB_ArL
effect array HB_ArC
effect array HB_ArE
effect array HB_ArG
integer HB_ArN = 0
unit array HB_GlC
effect array HB_GlE
effect array HB_GlM
real array HB_GlX
real array HB_GlY
real array HB_GlA
real array HB_GlB
integer array HB_GlK
integer array HB_GlH
real array HB_GlD
integer HB_GlN = 0
unit array HB_PtC
effect array HB_PtE
effect array HB_PtF
real array HB_PtX
real array HB_PtY
real array HB_PtA
integer array HB_PtK
integer array HB_PtH
real array HB_PtD
real array HB_PtV
integer HB_PtN = 0
unit array HB_OfU
real array HB_OfT
real array HB_OfL
real array HB_OfB
effect array HB_OfE
integer HB_OfN = 0
unit array HB_MiC
effect array HB_MiE
effect array HB_MiM
real array HB_MiF
real array HB_MiX
real array HB_MiY
real array HB_MiT
real array HB_MiA
integer array HB_MiH
integer HB_MiN = 0
unit array HB_HlC
real array HB_HlX
real array HB_HlY
real array HB_HlT
real array HB_HlV
integer array HB_HlH
effect array HB_HlE
integer array HB_HlS
integer HB_HlN = 0
integer HB_HlK = 0
unit array HB_PuU
real array HB_PuA
real array HB_PuB
integer array HB_PuK
real array HB_PuS
integer HB_PuN = 0
unit array HB_SpC
unit array HB_SpU
real array HB_SpM
real array HB_SpW
unit array HB_SpV
lightning array HB_SpL
integer HB_SpN = 0
unit array HB_SuC
real array HB_SuX
real array HB_SuY
real array HB_SuT
integer array HB_SuF
real array HB_SuZ
effect array HB_SuE
integer HB_SuN = 0
fogmodifier array HB_FgM
real array HB_FgT
integer HB_FgN = 0
unit array HB_RuC
effect array HB_RuE
real array HB_RuX
real array HB_RuY
real array HB_RuA
real array HB_RuB
real array HB_RuF
integer array HB_RuK
integer array HB_RuW
integer array HB_RuH
real array HB_RuD
real array HB_RuS
integer HB_RuN = 0
unit array HB_FuC
unit array HB_FuT
effect array HB_FuE
boolean HB_Blue = false
integer array HB_FuK
real array HB_FuD
real array HB_FuS
integer HB_FuN = 0
unit array HB_UpU
integer array HB_UpK
integer HB_UpN = 0
effect array HB_ImE
real array HB_ImX
real array HB_ImY
integer array HB_ImK
integer HB_ImN = 0
unit array HB_LpC
real array HB_LpX
real array HB_LpY
real array HB_LpA
real array HB_LpB
integer array HB_LpK
real array HB_LpD
integer HB_LpN = 0
