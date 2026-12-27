// the console of every race (hud_code.j, hud_data.py)
boolean HU_On = false
integer HU_Seen = 0
integer HU_Bag = -1
integer array HU_Pick
string array HU_Path
string array HU_Name
integer array HU_Piece
framehandle array HU_F
framehandle HU_Lid = null
framehandle HU_LidArt = null
framehandle HU_Item = null
timer HU_T = CreateTimer()
