# So sánh tướng (16 tướng gốc + 28 tướng custom) — để cân bằng

Số liệu trích trực tiếp từ `war3map.w3u` của map (bản AIW hiện tại) + bảng gốc 1.31 (UnitBalance/UnitWeapons) cho phần map không ghi đè. Chưa test trong game.

## Cách tính (đọc trước khi so)
- Chỉ số tại cấp L = gốc + tăng/cấp × (L−1). HP = 100 + 25×Str (HP gốc ghi đè nếu có, ví dụ Jan-xi). Mana = 15×Int. Giáp = giáp gốc + 0,3×Agi. Sát thương = gốc + xúc xắc + chỉ số chính. Tốc đánh = CD / (1 + 0,02×Agi).
- Cột có dấu `*` (L20) **đã cộng 10 điểm thuộc tính cấp 11–20 (+2 chỉ số chính mỗi cấp = +20)**; Alexstrasza không có hệ này (Deathwing có từ khi làm lại 12-11).
- **DPS = chỉ đánh thường, không tính skill, đồ, aura, nội tại, khảo nghiệm.** Dùng để so thân hình thô, không phải sức mạnh thực.
- Hero có hai dạng (Deathrose Thorn/Bloom, Xal'atath, Zovaal Sealed/Unbound) đều liệt kê.

## Bảng chỉ số
| id | tướng | chính | speed | tầm | CD đánh | HP L1 | HP L10 | HP L20* | Mana L20* | Giáp L1 | Giáp L20* | Dmg L1 | Dmg L20* | DPS đánh thường L1 | L10 | L20* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hpal | paladin | STR | 290 | 100 | 2.00 | 650 | 1258 | 2433 | 768 | 5.9 | 14.4 | 24-34 | 95-105 | 18 | 41 | 92 |
| Hamg | archmage | INT | 320 | 600 | 2.13 | 450 | 855 | 1305 | 1497 | 5.1 | 10.8 | 21-27 | 101-107 | 15 | 38 | 84 |
| Hmkg | mountainking | STR | 290 | 100 | 2.22 | 700 | 1375 | 2625 | 652 | 4.3 | 12.8 | 26-36 | 103-113 | 17 | 39 | 87 |
| Hblm | bloodmage | INT | 300 | 600 | 1.64 | 550 | 1000 | 1500 | 1440 | 4.2 | 9.9 | 21-27 | 98-104 | 19 | 45 | 102 |
| Edem | demonhunter | AGI | 320 | 100 | 1.70 | 575 | 1115 | 1715 | 838 | 6.3 | 20.8 | 23-45 | 71-93 | 28 | 47 | 115 |
| Ekee | keeperofthegrove | INT | 320 | 600 | 2.18 | 500 | 905 | 1355 | 1340 | 4.5 | 13.0 | 20-26 | 91-97 | 14 | 34 | 81 |
| Emoo | priestessofthemoon | AGI | 320 | 600 | 2.33 | 550 | 977 | 1452 | 966 | 5.7 | 20.2 | 21-31 | 69-79 | 15 | 28 | 75 |
| Ewar | warden | AGI | 320 | 100 | 2.05 | 550 | 1090 | 1690 | 810 | 6.0 | 21.1 | 22-42 | 72-92 | 22 | 38 | 96 |
| Obla | blademaster | AGI | 320 | 100 | 1.77 | 550 | 1000 | 1500 | 881 | 6.6 | 22.6 | 24-46 | 77-99 | 28 | 50 | 124 |
| Ofar | farseer | INT | 320 | 600 | 2.28 | 475 | 925 | 1425 | 1440 | 5.4 | 11.1 | 21-27 | 98-104 | 14 | 34 | 77 |
| Otch | taurenchieftain | STR | 290 | 128 | 2.05 | 725 | 1445 | 2745 | 596 | 4.0 | 12.5 | 27-37 | 107-117 | 19 | 44 | 97 |
| Oshd | shadowhunter | AGI | 320 | 600 | 2.28 | 475 | 925 | 1425 | 968 | 6.0 | 20.5 | 22-28 | 70-76 | 15 | 28 | 76 |
| Udea | deathknight | STR | 320 | 100 | 2.33 | 675 | 1282 | 2458 | 768 | 4.6 | 13.2 | 25-35 | 96-106 | 16 | 35 | 78 |
| Ulic | lich | INT | 290 | 600 | 1.90 | 475 | 925 | 1425 | 1569 | 4.2 | 9.9 | 22-28 | 106-112 | 17 | 43 | 95 |
| Udre | dreadlord | STR | 290 | 100 | 1.80 | 600 | 1162 | 2288 | 982 | 4.8 | 10.5 | 22-32 | 89-99 | 20 | 41 | 89 |
| Ucrl | cryptlord | STR | 290 | 128 | 1.90 | 675 | 1395 | 2695 | 666 | 4.2 | 11.0 | 28-34 | 108-114 | 21 | 47 | 101 |
| H0LK | Lich King (làm lại 12-09: STR 27 +3,2, Agi 14 +1,5, Int 20 +2,2, giáp 5, dmg +4; tướng chủng tộc Undead; H0LJ Lord of the Scourge sau thử thách Illidan, cùng chỉ số) | STR | 300 | 100 | 2.33 | 775 | 1495 | 2795 | 927 | 9.2 | 17.8 | 33-43 | 113-123 | 21 | 44 | 94 |
| H0KY | Archon | INT | 290 | 100 | 2.00 | 600 | 1117 | 1692 | 1356 | 6.2 | 14.8 | 23-33 | 92-102 | 18 | 40 | 90 |
| H0MG | King of Ironforge (làm lại 12-09: STR 27 +3,2, Agi 14 +1,5, Int 16 +1,8, giáp 5, dmg +4; tướng chủng tộc Human (người lùn); H0MH the Diamond King sau thử thách Dagran, cùng chỉ số) | STR | 290 | 100 | 2.22 | 775 | 1495 | 2795 | 753 | 9.2 | 17.8 | 33-43 | 113-123 | 22 | 46 | 98 |
| H0XA | Harbinger of the Void (làm lại 12-05: STR 20 +2,5, INT 24 +3,2, giáp 3) | INT | 270 | 600 | 2.13 | 600 | 1163 | 1788 | 1572 | 7.2 | 15.2 | 26-32 | 107-113 | 17 | 42 | 93 |
| H0DK | Troll Overlord (làm lại 12-09: STR 27 +3,2, Agi 14 +1,5, Int 18 +2,0, giáp 4, dmg +4; tướng chủng tộc Orc (troll); H0DL Overlord Drakuru sau thử thách Rhunok, cùng chỉ số) | STR | 300 | 128 | 2.05 | 775 | 1495 | 2795 | 840 | 8.2 | 16.8 | 33-43 | 113-123 | 24 | 50 | 106 |
| H0BM | Blademistress (thử thách Maiev Shadowsong từ 12-09) | AGI | 320 | 100 | 2.05 | 650 | 1190 | 1790 | 666 | 7.8 | 30.9 | 36-56 | 113-133 | 34 | 73 | 184 |
| H0ZS | Zarah'Shar, Warlord of the Scourge (Undead, từ 12-05; H0ZT the Undying sau thử thách Denathrius, cùng chỉ số) | STR | 290 | 128 | 2.00 | 800 | 1565 | 2915 | 696 | 8.6 | 15.4 | 32-42 | 116-126 | 23 | 49 | 103 |
| H0DR | Deathrose (Thorn) (làm lại 12-09: STR 25 +2,8, Agi 16 +1,6, Int 25 +2,8, giáp 4, dmg +3; tướng solo, thử thách Heart of Felwood) | STR | 300 | 100 | 2.05 | 725 | 1355 | 2555 | 1173 | 8.8 | 17.9 | 30-50 | 103-123 | 26 | 51 | 106 |
| H0DS | Deathrose (Bloom) (cùng chỉ số với Thorn, đánh xa) | INT | 300 | 600 | 2.05 | 725 | 1355 | 2055 | 1473 | 8.8 | 17.9 | 30-50 | 103-123 | 26 | 51 | 106 |
| H0VW | the King of Stormwind (giáp gốc 9 từ 12-05) | STR | 290 | 100 | 2.00 | 775 | 1495 | 2795 | 783 | 13.8 | 24.1 | 29-39 | 109-119 | 22 | 52 | 114 |
| H0EL | Night Goddess (làm lại 12-09: INT 27 +3,2, Str 18 +2,0, Agi 16 +1,6, giáp 1, dmg +2; tướng chủng tộc Night Elf; H0EM Mother Moon sau thử thách Archimonde, cùng chỉ số) | INT | 320 | 600 | 2.18 | 550 | 1000 | 1500 | 1617 | 5.8 | 14.9 | 31-37 | 111-117 | 21 | 46 | 101 |
| H0RB | Death Knight (làm lại 12-08: STR 27 +3,0, Agi 15 +1,6, Int 18 +2,0, giáp 4, dmg +6; tướng solo) | STR | 320 | 100 | 2.33 | 775 | 1450 | 2700 | 840 | 8.5 | 17.6 | 35-45 | 112-122 | 22 | 46 | 96 |
| H0YS | Aspect of Dreams (làm lại 12-08: INT 27 +3,0, Str 19 +2,0, Agi 16 +1,5, giáp 3, dmg +4; tướng solo) | INT | 270 | 600 | 2.13 | 575 | 1025 | 1525 | 1560 | 7.8 | 16.4 | 33-39 | 110-116 | 22 | 47 | 100 |
| H0KL | Darkfallen Prince (thử thách Kil'jaeden từ 12-09) | INT | 300 | 600 | 1.64 | 650 | 1235 | 1885 | 1716 | 8.4 | 18.7 | 34-40 | 122-128 | 31 | 71 | 156 |
| H0XV | Nightmare Lord | AGI | 290 | 100 | 1.80 | 525 | 930 | 1380 | 825 | 7.3 | 27.0 | 23-33 | 88-98 | 22 | 51 | 141 |
| H0YR | High Exarch (thử thách Ner'zhul từ 12-09) | STR | 290 | 100 | 2.00 | 675 | 1260 | 2410 | 840 | 6.2 | 14.8 | 25-35 | 94-104 | 19 | 41 | 92 |
| H0DN | Count of Death (STR 27 +3,2, giáp 4 từ 12-05; thử thách Kael'thas từ 12-09) | STR | 290 | 100 | 1.80 | 775 | 1495 | 2795 | 725 | 8.2 | 16.8 | 29-39 | 109-119 | 24 | 53 | 117 |
| H0ZV | The Sealed Jailer | STR | 290 | 100 | 2.05 | 375 | 735 | 1635 | 334 | 1.8 | 5.2 | 15-19 | 65-69 | 9 | 19 | 44 |
| H0JX | Mogu Titan (làm lại 12-09: giữ nguyên thân hình; tướng solo, thử thách Mogu'shan Vaults) | STR | 290 | 128 | 2.05 | 1300 | 2200 | 3700 | 609 | 8.0 | 14.8 | 38-48 | 134-144 | 25 | 55 | 112 |
| H0AY | Dark Ranger | AGI | 320 | 600 | 2.42 | 600 | 1095 | 1645 | 725 | 7.8 | 30.9 | 34-44 | 111-121 | 24 | 56 | 147 |
| H0GA | Illidari Council (làm lại 12-09: STR 27 +3,0, Agi 15 +1,6, Int 18 +2,0, giáp 5, dmg +4; tướng solo, thử thách Sunwell) | STR | 290 | 100 | 2.00 | 775 | 1450 | 2700 | 840 | 9.5 | 18.6 | 33-43 | 110-120 | 25 | 52 | 110 |
| H0MA | Queen Azshara (Night Elf; H0MB Highborne sau thử thách, cùng chỉ số) | AGI (từ 12-05; số bên phải là lúc còn INT) | 320 | 600 | 2.13 | 550 | 1000 | 1500 | 1600 | 4.5 | 13.1 | 26-32 | 108-114 | 18 | 43 | 97 |
| H0NZ | General Nazgrim (Orc; H0NY Deathlord sau thử thách Thrall, cùng chỉ số) | STR | 300 | 100 | 1.80 | 775 | 1495 | 2795 | 653 | 8.8 | 19.1 | 30-40 | 110-120 | 26 | 58 | 128 |
| H0MO | Knight of Duskwood (làm lại 12-09: STR 27 +3,0, Agi 14 +1,5, Int 16 +1,7, giáp 4, dmg +4; tướng solo, thử thách Night Watch) | STR | 320 | 100 | 2.33 | 775 | 1450 | 2700 | 725 | 8.2 | 16.8 | 32-42 | 109-119 | 20 | 43 | 91 |
| H0TY | High Priestess of Elune | AGI | 320 | 600 | 2.33 | 600 | 1095 | 1645 | 840 | 9.8 | 32.9 | 34-44 | 111-121 | 25 | 58 | 152 |
| H0WM | Winter Mage (thử thách Sindragosa từ 12-09) | INT | 270 | 600 | 2.13 | 550 | 1045 | 1595 | 1716 | 4.5 | 13.0 | 28-34 | 116-122 | 19 | 47 | 105 |
| H0AL | Life-Binder (thử thách Deathwing từ 12-09) | INT | 270 | 600 | 2.13 | 525 | 975 | 1475 | 1113 | 4.2 | 11.6 | 23-29 | 76-82 | 16 | 36 | 66 |
| H0DW | Destroyer (Deathwing, khảo nghiệm Alexstrasza; mới 12-11, làm lại 12-11: kỹ năng Q/W/E/R riêng, có điểm thuộc tính cấp 11–20) | STR | 290 | 128 | 2.00 | 625 | 1233 | 2408 | 897 | 5.9 | 12.7 | 25-35 | 96-106 | 19 | 40 | 87 |
| H0ZU | The Jailer Unbound | INT | 290 | 600 | 1.90 | 1325 | 2585 | 3985 | 1470 | 8.3 | 20.3 | 30-48 | 99-117 | 29 | 59 | 126 |
| H0XB | Voidflame Harbinger (thắng thử thách cấp 10, cùng chỉ số H0XA) | INT | 270 | 600 | 2.13 | 600 | 1163 | 1788 | 1572 | 7.2 | 15.2 | 26-32 | 107-113 | 17 | 42 | 93 |
| H0XC | Forsaken Harbinger (thua thử thách cấp 10: +8 STR, +4 giáp, support; L1 chỉ để so) | INT | 270 | 600 | 2.13 | 800 | 1363 | 1988 | 1572 | 11.2 | 19.2 | 26-32 | 107-113 | 17 | 42 | 93 |

\* = đã cộng 10 điểm thuộc tính cấp 11–20 (Alexstrasza không có). Tên hero gốc là tên đơn vị của game (paladin = Hpal, ...). Tên hiển thị trong map đã đổi theo `MapGen\factions.py`.

## Xếp hạng thân hình thô ở cấp 20 (HP hiệu dụng = HP × (1 + 0,06 × giáp); "tích" = HP hiệu dụng × DPS đánh thường / 1000)

| Hạng | Tướng | HP hiệu dụng | DPS thường | Tích |
|---|---|---|---|---|
| 1 | **The Jailer Unbound (Zovaal)** | 8839 | 126 | **1115** |
| 2 | **Mogu Titan Jan-xi** (làm lại 12-09; chưa tính Titan Construct −20% sát thương đòn đánh, Magnetic Armor, Titan Gas +50% sát thương) | 6986 | 112 | **784** |
| 3 | **Varian** (giáp 9) | 6837 | 114 | **779** |
| 4 | General Nazgrim (chưa tính Rage, đánh lan) | 5998 | 128 | 768 |
| 5 | Count of Death Denathrius (chưa tính Remornia, cộng dồn undead) | 5612 | 117 | 657 |
| 6 | Gathios the Shatterer (làm lại 12-09; chưa tính Seal of Command, Stolen Light +5…25% sát thương và hút máu, Blessing of Protection) | 5713 | 110 | 628 |
| 7 | Drakuru (làm lại 12-09; chưa tính Blood of the Loa +10…30 + 0,3×STR mỗi đòn, hút máu, hồn +1 dmg) | 5604 | 106 | 597 |
| 8 | Zarah'Shar (chưa tính giảm sát thương, độc, Ghoul) | 5609 | 103 | 578 |
| 9 | Magni Bronzebeard (làm lại 12-09; chưa tính Stoneform, Avatar +1000 máu) | 5772 | 98 | 568 |
| 10 | Deathrose (Thorn) (làm lại 12-09; chưa tính cánh hoa −3…30% sát thương nhận, Bramble Hide phản đòn, Death's Thorn hút máu, Rose Ascendant +1000 máu +15 giáp; Bloom: 4264 × 106 = 454) | 5302 | 106 | 564 |
| 11 | Lich King (làm lại 12-09; chưa tính làm chậm, đánh lan mỗi 4 đòn, Frostmourne +2 dmg mỗi hero chết) | 5772 | 94 | 541 |
| … | median cả bảng | 3691 | 91 | 358 |
| thấp | Queen Azshara ~225, Keeper 194, Far Seer 183, Archmage 181, **Alexstrasza 165**, **Zovaal Sealed 95** | 2100–3400 | 66–90 | 95–225 |

Khoảng cách chính: **Zovaal Unbound mạnh gấp 3 lần median, Jan-xi gấp 2,2 lần**; ở đầu kia các hero INT đánh xa có thân hình chỉ ~50–60% median (bù bằng skill).

## Nhận xét theo nhóm

**Hero thân hình quá cao (cần xem lại)**
- **Zovaal Unbound**: Str 46 (+5,6/cấp) — gấp đôi bất kỳ hero nào; HP 3985 ở L20, DPS thường 126. Là dạng sau của Sealed Jailer (Sealed chỉ 95 — yếu hơn nhiều so với mọi hero). Nếu dạng Unbound mở sớm thì mất cân bằng.
- **Jan-xi**: Str 36 (+4/cấp) và HP gốc ghi đè 400 → HP 3700 ở L20 (median STR ~2600); giáp 14,8. Từ 12-09 bộ chiêu cũ (Titan Hide, Stone Stance, Colossus, phản sát thương) bỏ hẳn; thay bằng Titan Construct (−20% sát thương đòn đánh, mỗi đòn thứ 4 là Titan Strike), Magnetic Armor (−20/30/40% sát thương từ kẻ bị hút) và Titan Gas (+50% sát thương, +30% tốc đánh trong 12 s). Thân hình cao nhất trong các hero không dạng Unbound.
- **Xavius**: Agi 21 (+2,4) → giáp 27 ở L20 (cao nhì, sau Tyrande 32,9), DPS thường 141 (cao nhất bảng), thêm chí mạng, x1,5 tốc đánh ban đêm, x2 trong Eternal Night; HP lại chỉ 1380 (thấp nhất trong nhóm chiến đấu cận chiến).
- **Denathrius** (buff 12-05): DPS 117 thô, Remornia đánh lan 35% và hút máu 15%, cộng dồn +3…+30 damage theo số undead, aura +6/10/14 dmg, +20/30/40% tốc đánh và hút máu 10/15/20% cho quân undead.
- **Zarah'Shar** (12-05): thân hình tank — giảm 1% sát thương mỗi undead quanh (tối đa 15%, dạng Undying 25%), E giảm thêm 8/12/16%, quân undead +15% máu và −10% sát thương nhận, mọi đòn đánh gây độc, kẻ địch chết thành Ghoul.

**Hero yếu thân hình (cần skill/đồ bù)**
- **Alexstrasza**: không nhận điểm thuộc tính cấp 11–20 (chỉ có soul point, riêng cấp 20 cho 3 điểm) nên thấp hơn cùng nhóm INT khoảng 20 sát thương ở L20. Bù bằng Soul of the Void 3 rank (cấp 6/8/10).
- **Deathwing** (làm lại 12-11): không còn trong nhóm yếu. Từ khi làm lại hắn có kỹ năng Q/W/E/R riêng và nhận điểm thuộc tính cấp 11–20 như mọi tướng: L20 HP 2408, DPS 87, tích ≈ 369 (EHP ≈ 4240), ngay trên median. Sức mạnh thật nằm ở kỹ năng, ở **một** tội rất mạnh đổi bằng máu (rank ×1/×1,5/×2, Pride ×1/×2/×3) và ở Devour Sin cấp 20. Từ 12-16: giáp tội còn một nửa, và giao ước làm **máu tối đa** của hắn thấp đi chừng nào tội còn phục vụ (không trả một lần bằng máu đang có nữa), nên con số L20 ở trên là khi chưa có tội.
- **Zovaal Sealed**: chỉ bằng ~½ hero thường (HP 1635, Dmg 65-69, giáp 5). Hợp lý nếu chỉ là dạng đầu ngắn; từ 12-16 nội tại Straining the Seal cho x3 kinh nghiệm nên dạng này qua nhanh hơn.
- **Archmage, Far Seer, Keeper, Lich, Blood Mage, Ysera, Elune** (nhóm INT đánh xa): HP L20 1300–1550, 2100–2500 HP hiệu dụng. Đây là thiết kế gốc của game, nhưng hero INT mới (Elune/Winter Mage/Harbinger) lại có Int gốc 21–22 và +3/cấp (Ysera làm lại 12-08: Int 27 +3,0; Elune làm lại 12-09: Int 27 +3,2, Elune tích 287), tức mạnh hơn hero INT gốc ~10% về Int/mana.

**Hero AGI (giáp cao, HP thấp)**
- Giáp L20: Tyrande 32,9 (làm lại 2026-12-08: Agi 26 +3,0, giáp gốc 2), Xavius 27, Blademistress 25,4, Blademaster 22,6, Warden 21,1, Demon Hunter 20,8, Shadow Hunter 20,5. Hero STR chỉ 10–15. Với giáp 25 giảm ~60% sát thương vật lý.
- Đáng chú ý: **Tyrande** (từ 2026-12-08: +3,0 Agi/cấp, thân hình như Anya, là tướng solo) và **Blademistress** thêm +2,3–3,0 Agi/cấp so với hero gốc cùng loại (+1,5–1,75): ra sức mạnh/giáp/DPS vượt bản gốc. Anya và Tyrande đánh xa nhưng vẫn có giáp ~20+.

## Khả năng phát triển (nguồn tăng sức mạnh ngoài chỉ số cơ bản)

| Nguồn | Hero nhận | Mức tăng |
|---|---|---|
| Điểm thuộc tính cấp 11–20 (+2 chỉ số chính/cấp) | Tất cả trừ Alexstrasza | +20 chỉ số chính |
| Khảo nghiệm cấp 10: Emperor of Mankind | Varian | Rơi Heart/Soul of Mankind; bonus giáp theo food (100 food = +10 giáp với Heart I; Soul = 0,5×food cho Str/Agi/Int) |
| Khảo nghiệm cấp 10: Xavius ↔ Kyrestia | Kyrestia / Xavius | Hạ được: chỉ số chính **x1,3**; Kyrestia Divine Guardian (+5 giáp, +2 dmg, 1000 bán kính, đốt 20%/s cho quân), Xavius Eternal Night (x2 tốc đánh/chạy ban đêm, chí mạng x5, Corrupted x2 dmg quân) |
| Soul of the Void 3 rank (cấp 6/8/10) | Alexstrasza | Summon 3000 → 4500 → 6000 HP, giáp 8 → 10 → 12 |
| Pride, tội tối thượng, 3 rank (cấp 6/8/10) | Deathwing | 3000 → 6000 → 9000 HP, giáp 3 → 6 → 9 (trước 12-16: 6 → 12 → 18), 76–90 → 227–271 sát thương chaos (Araz của Alexstrasza: 3000 → 6000 HP, 71–90 → 116–145); khi xuất hiện địch trong 900–1300 chậm 20–60% và giảm 15–45% sát thương 6 s; địch gần nó gây ít hơn 10/20/30%; nó và Deathwing miễn phép; khi nó còn phục vụ, máu tối đa của Deathwing thấp đi 40/50/60% (Aspect of Death: một nửa; không tính ở dạng Black Dragon); chỉ một tội mỗi lúc |
| Devour Sin (cấp 20, 60 s, hồi 90 s) | Deathwing | Cộng máu tối đa, giáp và sát thương của tội đang có vào bản thân (Pride rank III: +9000 máu, +9 giáp, khoảng +250 sát thương) |
| Gorge của Gluttony | Deathwing | Tướng địch chết vì Gorge: Deathwing được vĩnh viễn 10/15/20% chỉ số mạnh nhất của tướng đó |
| Covet của Envy | Deathwing | Bản sao 1/2/3 món đồ tốt nhất của tướng địch (không divine) khi Envy còn sống |
| Plunder của Greed | Deathwing | Vàng: 10/15/20% sát thương lên quân, 25/37,5/50% lên nhà, lấy từ người bị đánh |
| Unresting (+2 STR mỗi lần đứng dậy) | Mor'Ladim | Đòn đáng lẽ giết hắn chỉ làm hắn gục: 3 s sau đứng dậy với 50% máu, hồi 120 s; +2 STR vĩnh viễn mỗi lần, tối đa +30; hút máu 15% |
| Cộng dồn theo số undead | Denathrius | +3…+30 dmg (+0,08×STR mỗi con đầu); aura +6/10/14 dmg, +20/30/40% tốc đánh, hút máu |
| Khảo nghiệm cấp 10: Sire Denathrius | Zarah'Shar | Rơi Sinstone of Revendreth I–VI / Remornia (STR hoặc cả 3 chỉ số theo food; quân undead +5…30% máu, độc, thêm Ghoul); thắng thì thành the Undying (lừa chết mỗi 120 s, quân +25% máu, −15% sát thương nhận, độc 40%, tối đa 10 Ghoul) |
| Khảo nghiệm cấp 10: Tomb of Sargeras | Ragnok | Thắng thì thành Bearer of the Scepter (Whirlwind ra 2 lốc), nhận Jeweled Scepter of Sargeras (+50 STR, +1500 máu, +15 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%, Open Rift: dịch chuyển 1500 nổ hai đầu) |
| Khảo nghiệm cấp 10: Emerald Nightmare | Ysera | Thắng thì thành Ysera the Awakened (Drowsy lan sang kẻ địch gần nhất, Dream Shelter hồi 60 s), nhận Emerald Dreamheart (+50 INT, +1500 máu, +12 giáp, +60 tốc chạy, +4 mana/s, chiêu +25%, hút máu phép 20%) |
| Khảo nghiệm cấp 10: Frozen Throne (Illidan) | Lich King | Rơi Shard of Domination I–VI / Helm of Domination (STR hoặc cả 3 chỉ số theo food; quân undead +10…50% sát thương lên kẻ địch bị làm chậm, Helm thêm hút máu 15%); thắng thì thành Lord of the Scourge (to hơn, Frostmourne tới +60 dmg, quân undead +30% lên kẻ bị chậm và đóng băng mỗi 5 đòn) |
| Khảo nghiệm cấp 10: Mount Hyjal (Archimonde) | Elune | Rơi Moonstone I–VI / Tear of Elune (INT hoặc cả 3 chỉ số theo food; quân night elf +5…25% sát thương ban đêm, +0,5…4 máu/s ban ngày, Tear thêm hút máu 15%); thắng thì thành Mother Moon (quân night elf giữ nửa bonus đêm cả ban ngày: +10% sát thương, +2 giáp) |
| Khảo nghiệm cấp 10: Blackrock Depths (Dagran Thaurissan) | Magni | Rơi Bronzebeard Seal I–VI / Ironfoe (STR hoặc cả 3 chỉ số theo food; lính người lùn +10…50% sát thương, Ironfoe thêm 10% đòn đánh trúng ba lần); thắng thì thành the Diamond King (Stoneform giảm 90%, hồi 30 s; lính người lùn +5 giáp, +25% sát thương) |
| Khảo nghiệm cấp 10: Altar of Rhunok (loa gấu) | Drakuru | Rơi Vial of Loa Blood I–VI / Heart of Rhunok (STR hoặc cả 3 chỉ số theo food; lính troll +10…50% sát thương, Heart thêm hút máu 15%); thắng thì thành Overlord Drakuru (tối đa 30 hồn, lính troll dưới nửa máu hồi 3%/s) |
| Khảo nghiệm cấp 10: Sunwell (M'uru → Entropius) | Gathios | Thắng thì thành Gathios, Light of M'uru (Seal of Command mỗi đòn thứ 2), nhận Light of M'uru (+50 STR, +1500 máu, +15 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%, Hammer of Justice nảy thêm 2 kẻ địch) |
| Khảo nghiệm cấp 10: Mogu'shan Vaults (Qin-xi) | Jan-xi | Thắng thì thành Jan-xi, Will of the Emperor (Devastating Combo thêm nhát xoay thứ 4 quanh mình), nhận Core of the Emperor's Will (+50 STR, +2000 máu, +20 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%) |
| Khảo nghiệm cấp 10: Night Watch (2 đợt lính gác → Althea Ebonlocke) | Mor'Ladim | Thắng thì Sarah đặt chiếc nhẫn, thành Morgan Ladimore, the Forgiven Knight (Unresting hồi 60 s, đứng dậy nổ 200 + 1×STR trong 400), nhận Sarah's Ring (+50 STR, +1500 máu, +15 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%, đứng dậy với 75% máu) |
| Khảo nghiệm cấp 10: Heart of Felwood (Tichondrius) | Deathrose | Thắng thì thành Deathrose, Heart of Felwood (tối đa 15 cánh hoa), nhận Heart of Felwood (+40 STR, +40 INT, +1200 máu, +12 giáp, +30% tốc đánh, hút máu 15%, +50 tốc chạy, chiêu +25%, cánh hoa nổ gấp đôi) |
| Khảo nghiệm cấp 10: Icecrown (Sindragosa, đấu tay đôi) | Winter Mage | Thắng thì thành Archmage of Eternal Winter (Eternal Winter −45% tốc chạy, −30% tốc đánh trong 700; kẻ địch đứng trong đó 3 s bị đóng băng 1 s, tướng 0,5 s), nhận Frozen Heart of Sindragosa (+50 INT, +1500 máu, +15 giáp, +4 mana/s, chiêu +25%, Freezing Field trói 2,5 s) |
| Khảo nghiệm cấp 10: The Watchers (Maiev Shadowsong, đấu tay đôi) | Blademistress (Anayel) | Thắng thì thành Anayel, Blade of Elune (Mastery tối đa 30 thay vì 20, Moonblade Storm 12 s), nhận Umbra Crescent (+50 AGI, +1500 máu, +15 giáp, +30% tốc đánh, hút máu 15%, +60 tốc chạy, Slash Strike +25% và chém vọng thêm 2 kẻ địch gần nhất) |
| Khảo nghiệm cấp 10: Karabor (Ner'zhul, có quân) | Yrel | Thắng thì thành Lightbound Exarch (Astral Sanctuary 6 s thay vì 4 s và hồi 30% máu tối đa cho mỗi đồng minh được che; Valor nạp 5 đòn thay vì 3, sát thương ×1,5), nhận Hammer of the Exarch (+50 STR, +1500 máu, +15 giáp; khi Yrel cầm: chiêu hồi máu và gây sát thương +25%, Bulwark Bond giữ được 2 đồng minh) |
| Khảo nghiệm cấp 10: Deathwing (từ 12-11 là chính tướng Deathwing cấp 10 với đủ 7 tội ở rank cao nhất, AI, gọi Pride khi người thách đấu tới gần (Pride của boss chỉ bằng Araz rank III: 6000 máu, giáp 12, 116–145, không Disdain), Destroyer Unbound từ 50% máu, Black Dragon; +3000 máu, +6 giáp, +30 sát thương; có quân) | Alexstrasza | Thắng thì thành Queen of Dragons (Soul Bond giữ 4 linh hồn thay vì 3), nhận Ruby Heart of the Dragonqueen (+50 INT, +1500 máu, +15 giáp; khi cô cầm: mọi linh hồn của cô +25% máu và +25% sát thương) |
| Dragon Form (Queen of Dragons, 120 s, hồi 240 s) | Alexstrasza | Rồng mặt đất: +1500 máu, +6 giáp, đánh xa 450 có lan, 4 chiêu riêng (Flame Breath 180 + 1,5×INT hình nón 700 và hồi đồng minh; Wing Buffet 150 + 1×INT trong 400, choáng, hất lùi; Lifebinder's Grace hồi 250 + 2×INT trong 700; Dragonfire Rain 6 × (100 + 0,6×INT)). Bay: qua mọi địa hình, chạy 380, không chiêu |
| Khảo nghiệm cấp 10: Alexstrasza (chính tướng Alexstrasza cấp 10 với đủ 7 linh hồn ở rank cao nhất, AI, Soul Binder từ 50% máu, Dragon Form; +3000 máu, +6 giáp, +30 sát thương; có quân) | Deathwing | Thắng thì thành Aspect of Death (giao ước máu chỉ tốn một nửa, mở Black Dragon), nhận Demon Soul (+50 STR, +1500 máu, +15 giáp; khi hắn cầm: mọi tội của hắn +25% máu và +25% sát thương) |
| Black Dragon (Aspect of Death, 120 s, hồi 240 s) | Deathwing | Rồng mặt đất: +1800 máu, +8 giáp, vuốt cận chiến tầm 200 (47–65 + STR, 1,8 s) đánh lan 40%, 4 chiêu riêng (Shadowflame Breath 200 + 1,6×STR hình nón 700; Earth Shatter 160 + 1,2×STR trong 450, choáng, hất lùi; Blood of the Old Gods 120 + 1,2×STR mọi địch trong 600 và hồi 50% sát thương gây ra; Cataclysm 8 × (120 + 0,8×STR)). Bay: qua mọi địa hình, chạy 380, phun lửa tầm 450, không có chiêu |
| Khảo nghiệm cấp 10: Kil'jaeden đòi lại Skull of Gul'dan (có quân) | Keleseth (bộ chiêu Gul'dan) | Thắng thì thành Fel Prince (Skull of Gul'dan lấy tối đa 16 lính thay vì 12, quỷ sống 90 s thay vì 60 s), nhận Sigil of Kil'jaeden (+50 INT, +1500 máu, +15 giáp; khi Keleseth cầm: Fel Flame +25%) |
| Khảo nghiệm cấp 10: Castle Nathria (Shade of Kael'thas, có quân) | Denathrius | Thắng thì thành Lord of Revendreth (Legion of the Dead: mỗi undead thêm chỉ giảm 5% thay vì 10%, trần gấp đôi; Reap dùng được 2 lần mỗi lượt hồi chiêu), nhận Ember of the Sun King (+50 STR, +1500 máu, +15 giáp; khi hắn cầm: xương binh hắn dựng lên bốc cháy, 20 sát thương mỗi giây cho kẻ địch trong 200) |
| Cộng dồn cánh hoa (Cursed Bloom) | Deathrose | Mỗi 3 s giao chiến +1 cánh, tối đa 10 (15 sau thử thách), ngoài giao chiến rụng 1 cánh/s: Thorn −3% sát thương nhận mỗi cánh, Bloom +4% sát thương phép mỗi cánh; đổi thế thì mọi cánh nổ 40 + 0,4×chỉ số chính của thế vừa rời, trong 400 |
| Cộng dồn Light (Stolen Light) | Gathios | Mỗi chiêu +1 Light, tối đa 5, mất hết 20 s sau Light cuối: +5% sát thương và +5% hút máu đòn đánh mỗi Light |
| Cộng dồn hồn (Soul Hoarder) | Drakuru | +1 dmg và +2% sát thương phép mỗi hồn, tối đa 20 (Overlord 30); R xả hết hồn |
| Cộng dồn theo quân đồng minh chết gần (Demonic Pact) | Keleseth | Tối đa 15/22/30 cộng dồn: +3 dmg và +1% kháng phép mỗi cộng dồn (tới +90 dmg, +30%); mất dần sau 45 s không có lính chết |
| Dạng biến hình | Zovaal (Sealed→Unbound), Deathrose (Thorn/Bloom, Rose Ascendant), Xal'atath (3 dạng: Void / Voidflame bật tắt bằng D sau thử thách, Forsaken vĩnh viễn nếu thua), Varian (Fury), Blademistress (Moonblade Storm) | Tạm thời (15–60 s) hoặc đổi vĩnh viễn |
| Nội tại Betrayer (chí mạng) | Quân và hero đồng minh trong 1200 quanh Keleseth | x2 tỷ lệ chí mạng, +30% sát thương chí mạng (x4, +60% khi đánh night elf); chỉ có tác dụng với unit đã có chí mạng |
| Quân đi cùng | Xal'atath Voidflame (Void Summoner: 2–3 Voidwalker +8×INT máu, đốt), Keleseth (Skull of Gul'dan: tới 8 lính của mình thành Imp 650 / Felguard 1300 / Infernal 2400 HP trong 60 s), Lich King (Fury of Frostmourne: kẻ địch chết trong 10 s thành tối đa 12 Ghoul trong 40 s), Drakuru (Scourge of Zul'Drak: 4 Scourge Troll + 1 mỗi 4 hồn, 40 s), Zovaal (Golem of Hate 7200 HP + 3/4/5 Mawsworn Soulguard theo cấp R; Lord of the Maw) | Tăng theo số lượng quân |

**Đồ khảo nghiệm theo food** (Varian, Azshara, Nazgrim, Zarah'Shar, Lich King, Elune, Magni, Drakuru; từ 2026-12-16): đồ bậc I–VI có Use. Khi food của chủ đã lên bậc cao hơn, đồ biến mất và boss khảo nghiệm quay lại theo food lúc đó; thắng thì đồ bậc mới vào thẳng túi tướng, không làm lễ biến dạng lần hai. Nhờ vậy tướng không còn cầm hai đồ khảo nghiệm cộng dồn. Tướng máy tự gọi lại khi còn ít nhất 80% máu và không có địch trong 900.

**Hero phát triển rất mạnh về cuối game**: Xavius sa đọa (chỉ số x1,3 + Eternal Night) và Kyrestia thăng hoa; Varian khi food cao (Soul of Mankind); Mor'Ladim kéo dài (Unresting, tới +30 STR); Zovaal Unbound.
**Hero ít đường phát triển**: Archmage, Far Seer, Lich, Keeper — chỉ có +20 Int, skill 3 cấp (và R 1 cấp) theo quy tắc cứng "Q/W/E tối đa 3 cấp, R 1 cấp".

## Skill: quy mô sát thương thuần ở cấp 1 (từ tooltip)
- **Burst một mục tiêu**: Xal'atath Harbinger's Consumption (3 s: 8% máu tối đa hero / 12% lính + 0,6×INT mỗi giây, hút về), Varian Twin Blades (10×50 = 500 + stun), Zovaal Sentence (100 lan + giết kẻ <10%).
- **Diện rộng**: Keleseth Fel Flame (120, +15% mỗi lính đồng minh quanh hắn, tối đa +75%), Magni Avatar of the Mountain (400 + 2×STR trong 700, choáng 1,5 s), Drakuru Scourge of Zul'Drak (400 + 2×STR + 20 mỗi hồn trong 700), Anya Rain (8×50), Gathios Shattering Leap (800 + 4×STR trong 350, choáng 2 s, để lại Consecration), Jan-xi Titan Gas (12 s × (100 + 0,5×STR) trong 800), Mor'Ladim No Rest for the Wicked (12 s không chết, đánh lan 50%, khi hết nổ 800 + 4×STR trong 450), Deathrose Rose Ascendant (400 + 2×STR trong 400, rồi 15 s +1000 máu, +15 giáp, đánh lan 50%) và Petal Storm (10 s, mỗi 0,5 s 3 kẻ địch trong 700 nhận 80 + 0,4×INT), Winter Mage Freezing Field (12×70), Moonblade Storm (110/s trong 5 s), Azshara Eruption of the Well (130/215/290 + 1×AGI mỗi mục tiêu, trần 700/1300/1950 + 5×AGI, đóng băng) và Sacrificial Divinity (5 đợt × 150 + 1×AGI sát thương thuần / hồi máu).
- **Ultimate (R) chưa cấp dần theo level** — mọi R chỉ 1 cấp (trừ Golem of Hate của Zovaal Unbound: 3 cấp từ 12-16), nên R yếu/mạnh khác nhau rất rõ: Zovaal Golem rất cao; Varian Twin Blades cao; Gods Blessing (Kyrestia) thiên hồi máu.
- Chưa có số liệu cân bằng thật cho từng cấp của Q/W/E nếu tooltip chỉ ghi cấp 1 (Yrel, Zovaal Sealed... dùng tooltip "Skill [Q] - [Level 1]" mặc định, số thực nằm trong ability data). Tyrande, Ragnok và Ysera (làm lại 12-08), Lich King, Elune, Magni, Drakuru, Gathios, Jan-xi, Mor'Ladim và Deathrose (làm lại 12-09) có tooltip ghi đủ từng cấp.

## Đề xuất cân bằng (để bạn quyết, không tự sửa)
1. **Zovaal Unbound**: giảm Str gốc/tăng (46 +5,6 → ~36 +4) hoặc chỉ mở dạng Unbound muộn. Đây là outlier lớn nhất (HP hiệu dụng 8839 vs median 3691).
2. **Jan-xi**: bỏ override HP 400 hoặc giảm Str +4 → +3; hiện HP L20 3700 và EHP gần gấp đôi median (đợt 4 ngày 12-09 giữ nguyên thân hình theo đề xuất đã duyệt, chỉ đổi bộ chiêu).
3. **Xavius**: DPS thô 141 (cao nhất) + chí mạng + tăng tốc ban đêm + giáp 27 → cân nhắc giảm Agi/cấp 2,4 → ~2,0 hoặc hạ HP gốc thêm (đã thấp) để không bị "glass cannon không thể giết".
4. **Alexstrasza / hero INT gốc**: cân nhắc cho Alexstrasza một phần điểm thuộc tính cấp 11–20 (ví dụ +1/cấp) hoặc tăng Int/cấp; hiện tích thân hình gần thấp nhất (165) dù là hero mới.
5. **Tyrande/Blademistress**: Agi/cấp +3,0 / +2,3 gần gấp rưỡi – gấp đôi hero gốc (+1,5–1,75). Nếu muốn hero gốc ngang tầm thì nâng hero gốc, hoặc hạ hai hero này.
6. Hero INT mới (Winter Mage, Harbinger; Ysera từ 12-08 và Elune từ 12-09 Int 27) có Int gốc 21–22 và +3/cấp so với hero gốc 19 +2,7…3,4 — chênh nhỏ, chấp nhận được; thực tế cân bằng nằm ở kit chiêu thức.
7. Dạng Sealed của Zovaal (tích 95) nên thể hiện chỉ là giai đoạn ngắn; nếu người chơi bắt đầu bằng Sealed thì sẽ rất yếu cho tới khi mở Unbound.

## Giới hạn của bảng này
- DPS chỉ là đánh thường: chưa tính skill, đồ, aura, nội tại, khảo nghiệm, cũng như đòn lan của Kyrestia hay quân triệu hồi.
- Hồi chiêu và mana dùng giá trị cấp 1 ở tooltip.
- Chưa chạy game để đối chiếu số hiển thị; công thức giáp 0,3×Agi và HP 25/Str là mặc định 1.31, có thể lệch nếu map chỉnh `war3mapMisc.txt`.
