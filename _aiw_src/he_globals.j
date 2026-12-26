// ---- he_code.j: the High Elf race (he_data.py)
boolean array HE_Is
boolean HE_On = false
hashtable HE_HT = InitHashtable()
group HE_G = CreateGroup()
real HE_Now = 0.0
integer HE_Ticks = 0
integer HE_Sweeps = 0
boolean HE_Day = true
integer HE_Nights = 0
// the elves who can have the Blessing of the Sun: is it on them, and is their Light Meld locked
integer HE_BN = 0
unit array HE_BU
boolean array HE_BL
boolean array HE_BM
integer HE_BNext = 0
// what can give light (1 golem, 2 Sun Fury Tower, 3 Captive Sun, 4 Sunstone): does it shine now, its light on the ground
integer HE_LN = 0
unit array HE_LU
integer array HE_LK
boolean array HE_LB
effect array HE_LF
// places a spell lies on: 1 Fire Wall, 2 Sun Ray
integer HE_ZN = 0
integer array HE_ZK
unit array HE_ZU
real array HE_ZX
real array HE_ZY
real array HE_ZA
real array HE_ZR
real array HE_ZD
real array HE_ZT
real array HE_ZE
real array HE_ZG
effect array HE_ZF
timer HE_Fast = CreateTimer()
boolean HE_FastOn = false
// effects that hang on a unit for a while
integer HE_FN = 0
effect array HE_FE
real array HE_FT
// the Arcane Mages with an Algid Aura
group HE_Cold = CreateGroup()
// halls whose Evoke the Sun was turned down: they may try again
integer HE_EN = 0
unit array HE_EU
