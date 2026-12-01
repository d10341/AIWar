# Changelog

## 2026-12-01

### Trần food 300: upkeep, Soul of Mankind
- **Upkeep** theo trần 300 food (trước đó vẫn là mốc mặc định 50/80 của trần 100): `war3mapMisc.txt` nay có `UpkeepUsage=200,250,280,...` và `UpkeepGoldTax=0,0.30,0.60,0.80,...`. Dưới 200 food: không upkeep; 200-249: thuế vàng 30%; 250-279: 60%; từ 280: 80% (mức 80% là tự đặt). Tên key lấy từ cộng đồng, chưa kiểm chứng bằng cách chạy game.
- **Soul of Mankind** (và Heart V/VI cho Str): ngoài ability ẩn cũ, thêm cách cộng thẳng vào chỉ số gốc của hero bằng `SetHeroStr/Agi/Int`, theo dõi phần chênh lệch mỗi giây (Soul = 0,5 x food cho cả Str, Agi, Int). Hai cách chạy song song; nếu ability ẩn cũng hoạt động thì bonus bị gấp đôi (chủ ý giữ theo yêu cầu).

### Cấp tối đa 20 cho mọi hero
- `MaxHeroLevel=20`. Bảng XP cấp 11-20 dùng công thức mặc định của game.
- Từ cấp 11 mỗi cấp cho **1 điểm thuộc tính**: hero có spell book ẩn (A4S0) với nút "Train Strength/Agility/Intelligence" theo chỉ số chính; mỗi lần bấm **+2** chỉ số chính vĩnh viễn, cấp của nút = số điểm còn lại. Điểm skill của engine ở các cấp trên 10 bị trừ đi (không còn gì để học). AI tự dùng hết điểm ngay.
- Nút nằm ở ô (3,1) của command card (cùng ô với Soul Codex); hero nào có skill ở ô này sẽ đè nhau.
- **Alexstrasza** không dùng hệ này, chỉ có soul point: 1 điểm mỗi cấp, riêng **cấp 20 cho 3 điểm**; Soul Codex mở rộng lên 22 điểm.
- **Soul of the Void** thành **3 rank**, mở ở hero cấp **6 / 8 / 10** (trước là 1 rank ở cấp 10). Rank II (n3V2): 4500 HP, 10 giáp, 91-115 sát thương; rank III (n3V3): 6000 HP, 12 giáp, 116-145 sát thương; rank I giữ nguyên. Kỹ năng giữ nguyên, chỉ chỉ số cơ bản tăng.
- **TestSandbox** cũng có lớp cấp 20: `_aiw_src\lv_sandbox.py` vá thẳng `(4)TestSandbox.w3x` (chạy sau `vw_sandbox.py`, và lại sau mỗi lần MapGen build lại sandbox). Không đụng food/upkeep của sandbox.
- Code mới: `_aiw_src/lv_code.j`, `_aiw_src/lv_data.py` (và bản sao trong `AIW-build-kit`); `patch_map.py` vá thêm các hàm `AX_*` của Alexstrasza. Chưa chạy pjass và chưa thử trong game.

### Varian Wrynn: nội tại "khí độ đế vương" + khảo nghiệm của Emperor of Mankind
- Tên hero giờ là **Varian Wrynn**, biệt danh **the King of Stormwind** (trước hiển thị tên lớp là "King of Stormwind"). Bộ 4 skill Q/W/E/R giữ nguyên.
- **Regal Presence** (nội tại, có từ cấp 1, hiện trên command card): mọi đơn vị **đồng minh** (kể cả quân của đồng minh) trong bán kính **1200** quanh Varian được **+2 giáp, +2 sát thương**. Code cập nhật lại mỗi 1 giây, không cộng dồn khi có 2 Varian.
- **Lên cấp 10**: Emperor of Mankind xuất hiện cách Varian ~400 để khảo nghiệm, sức mạnh theo **food đang dùng** đúng lúc đó. Toàn bộ thoại trong game là **tiếng Anh** (ý người chơi):

| food | máu | sát thương | tốc đánh | giáp | thoại khi xuất hiện | thoại sau khi bị hạ | rơi ra |
|---|---|---|---|---|---|---|---|
| 0-49 | 2000 | 50-60 | x1.0 (1,8 s) | 3 | How disappointing. | Be better. | Heart of Mankind (I) |
| 50-99 | 2500 | 70-80 | x1.2 | 5 | You have made a start. | You must try harder. | Heart of Mankind (II) |
| 100-149 | 3000 | 70-80 | x1.5 | 6 | Your first step has succeeded. | Keep growing. | Heart of Mankind (III) |
| 150-199 | 3500 | 90-100 | x1.8 | 8 | Mankind is growing. | Believe in the path you have chosen. | Heart of Mankind (IV) |
| 200-249 | 4500 | 120-140 | x2.5 | 12 | The age of mankind. | Mankind is fortunate to have you. | Heart of Mankind (V) |
| 250-299 | 5000 | 180-200 | x3.0 | 18 | The dominion of mankind. | Young king, you were born to lead mankind - obey your destiny. | Heart of Mankind (VI) |
| 300+ | 10000 | 250-300 | x5.0 | 38 | BEHOLD THE GLORY OF MANKIND, YOU FALSE GODS! | THE GLORY OF MANKIND! | Soul of Mankind |

- "Tốc đánh gốc" = hồi đánh 1,8 s; các bậc sau lấy 1,8 chia cho hệ số (x5 → 0,36 s). Giáp là **1,5 lần** bản đầu (2/3/4/5/8/12/25) vì người chơi thấy Emperor hơi yếu.
- Từ bậc **food 200** trở lên, đòn của Emperor là **sát thương chuẩn (bỏ qua giáp)** và để lại **thiêu đốt 15% đòn vừa đánh mỗi giây trong 3 giây** (cũng là sát thương chuẩn).
- Emperor thuộc Neutral Hostile, được lệnh đánh Varian và nhận lại lệnh mỗi khi rảnh. Nếu **Varian chết** giữa khảo nghiệm thì Emperor rút lui và khảo nghiệm diễn ra lại khi Varian hồi sinh; mỗi Varian chỉ được thưởng **một lần**.
- Phần thưởng rơi xuống đất tại chỗ Emperor chết. Số cộng của đồ **nhảy theo food** của người sở hữu (cập nhật mỗi giây, làm tròn xuống):

| đồ | cộng cho người cầm | cộng cho cả quân |
|---|---|---|
| Heart of Mankind (I) | +0,10 giáp mỗi food (100 food = +10, 300 = +30) | công trình loài người +10 giáp |
| Heart of Mankind (II) | +0,15 giáp mỗi food | công trình loài người +5 giáp |
| Heart of Mankind (III) | +0,20 sát thương mỗi food | lính loài người +2 giáp, +2 sát thương |
| Heart of Mankind (IV) | +0,25 sát thương mỗi food | lính loài người +4 giáp, +4 sát thương |
| Heart of Mankind (V) | +0,25 STR mỗi food | lính loài người +4/+4, +20% tốc đánh |
| Heart of Mankind (VI) | +0,30 STR mỗi food | lính loài người +6/+6, +30% tốc đánh |
| Soul of Mankind | +0,50 **mọi chỉ số** mỗi food | lính loài người +10/+10, +50% tốc đánh; công trình +20 giáp |

- "Lính loài người" = unit race human của chủ đồ, **không tính hero** (hero đã có phần cộng theo food); "công trình" = nhà race human của chủ đồ. Nhiều Heart trên cùng người cầm thì phần theo food **cộng dồn**, phần cho quân lấy **mức cao nhất**.
- Chỗ phải tự quyết: spec có **hai mục "food 200-250"** trùng thoại, đã gộp thành một bậc 200-249 và lấy bản mạnh hơn (4500 máu, 120-140, x2.5, rơi Heart V) để 7 bậc khớp 7 đồ I..VI + Soul.
- Code: `_aiw_src\vw_data.py` (object data + bảng TIERS/HEARTS, sinh luôn hàm VW_Data cho script), `vw_code.j`, `vw_globals.j`, `patch_varian()` trong `patch_map.py`, và writer mới `_aiw_src\tools\w3o.py` (đọc/ghi lossless `war3map.w3u` / `war3map.w3t`). Id mới: unit `n0E1..n0E7`, item `I170..I176`, ability `A4V0/A4V1/A4V2`, `A4A*/A4B*/A4C*/A4D*` (hàng đơn vị/chục/trăm của số cộng theo food), `A4E1..A4E4`.
- Model: **"Emperor of Mankind" của Grey Knight** (Hive Workshop, animation của Direfury), import từ `Model\Emperor of Mankind\GodEmperor.mdx` vào `war3mapImported\GodEmperor.mdx` (thiếu file thì Emperor dùng model unit gốc). Lưu ý: `\Model` đang nằm trong `.gitignore`, nên clone một repo mới sẽ không có file model này và phải copy tay vào `Model\Emperor of Mankind\`.
- **TestSandbox cũng có phần này**: `_aiw_src\vw_sandbox.py` vá thẳng `(4)TestSandbox.w3x` (map này do `MapGen\testmap.py` sinh ra và **không** đi qua lớp AIW). Chạy lại script đó sau mỗi lần build lại sandbox từ MapGen.
- `tools\mpqwrite.py` và `patch_map.py` giờ ghi file qua `.tmp` rồi rename: ghi 12 map liên tiếp trên máy này thỉnh thoảng bị `errno 22` khi mở file bằng mode `'w'` (antivirus / app đang giữ file).
- 12 map + TestSandbox build lại, script qua bộ kiểm JASS 1.31 (`MapGen\jasscheck.py`): **0 lỗi**, pjass chưa chạy. **Chưa test trong game.**

## 2026-11-30

### Đồ divine: Fount of the Eternal (I160) thêm "không hồi chiêu"
- Ngoài hồi mana gấp 100 lần, giờ mọi skill của người cầm **sẵn sàng lại ngay sau khi dùng** (không có hồi chiêu).
- Không áp dụng cho chiêu của item (Heart of Dimensius, relic biến hình, bình thuốc vẫn giữ hồi chiêu) để tránh biến hình liên tục.
- Dùng hàm của 1.31 (`BlzEndUnitAbilityCooldown`, `ABILITY_BF_ITEM_ABILITY`) - map giờ cần 1.31.
- `MapGen\jasscheck.py` kiểm script theo `common.j` / `Blizzard.j` của 1.31 (`_aiw_src\ref_131`) vì người chơi dùng 1.31.
- 12 map + TestSandbox build lại, script qua bộ kiểm JASS 1.31. **Chưa test trong game.**

### Hero: Zovaal Unbound dùng INT thật sự
- Trước: khi giải phong ấn, mọi chỉ số nhân 3.5 nhưng giữ thứ tự cũ, nên STR vẫn lớn nhất dù INT là chỉ số chính.
- Chỉ số chính: **STR khi phong ấn, INT sau khi giải phong ấn**, và INT phải là chỉ số cao nhất sau biến hình (ý người chơi).
- Giờ STR và INT **đổi chỗ**: INT mới = 3.5 × STR cũ, STR mới = 3.5 × INT cũ; tăng mỗi cấp INT +5.6, STR +2.63 (đổi chỗ tương tự).
- Ước tính cấp 10: máu ~2570 → ~1460, sát thương đánh ~62 → ~107, mana tăng mạnh. Cấp 20: máu ~2100, sát thương ~163.
- Code: `MapGen\zovaal.py` (`ZV_Unseal`, `STATS`). 12 map + TestSandbox build lại, script qua bộ kiểm JASS. **Chưa test trong game.**

### Quy tắc skill tướng: Q/W/E tối đa 3 cấp, R 1 cấp, không hơn
- Kiểm tra cả 25 tướng: chỉ **Lich King** phạm (4 skill thường + R). Đã bỏ **Contages Insanctus** khỏi danh sách học skill (`MapGen\lichking.py`, `DROPPED`).
- Các khả năng có sẵn từ đầu và không cộng điểm (Valor của Yrel, Frostmourne's Hunger, nút đổi thế của Deathrose / Xal'atath, Soul Codex của Alexstrasza) được giữ theo ý người chơi.
- Bảng AI (`_aiw_src\patch_map.py`, `patch_lichking`): bỏ A0L0 để AI không kẹt điểm skill; sửa Distortion Wave (Q) từ "ult 1 cấp" thành 3 cấp từ cấp 1 như trong game.
- 12 map + TestSandbox build lại, script qua bộ kiểm JASS. **Chưa test trong game.**

### Hero: Yrel mạnh thêm lần 2 (thêm sát thương)
- Q Starlight Mending: hồi **130/200/270**, và giờ **gây 65/100/135 sát thương** cho kẻ địch trong vùng (quanh Yrel và người được nối).
- Valor: **3 đòn** được cường hóa (trước 2), sát thương thêm **40 + 8×cấp** (trước 30 + 6×cấp).
- W Bulwark Bond: khiên **+12/17/22** giáp (trước +10/14/18).
- E Blinding Lance: **140/220/300** sát thương (trước 110/180/250).
- Chỉ số: STR mỗi cấp 2.6 → **3.0**, sát thương gốc **+6**.
- 12 map + TestSandbox build lại, script qua bộ kiểm JASS. **Chưa test trong game.**

### Hero: Yrel mạnh thêm (người chơi thấy vẫn hơi yếu)
- Valor: tốc đánh +60% → **+80%**, sát thương thêm 20 + 4×cấp → **30 + 6×cấp**.
- Q Starlight Mending: hồi 80/130/180 → **110/170/230**, hồi chiêu 9 → **8** giây.
- W Bulwark Bond: giáp nội tại 3/5/7 → **4/6/8**; khiên +8/11/14 trong 4 giây → **+10/14/18 trong 5 giây**.
- E Blinding Lance: 80/140/200 → **110/180/250** sát thương, choáng 1.25/1.5/1.75 → **1.5/1.75/2** giây, hồi chiêu 13 → **11**.
- R Astral Sanctuary: bất tử 3 → **4** giây, hồi chiêu 150 → **120**.
- Giáp gốc 2 → 3. 12 map + TestSandbox build lại, script qua bộ kiểm JASS. **Chưa test trong game.**

### Map: bớt mỏ vàng, thêm Fountain of Mana (cả 12 map)
- Lý do: mỗi căn cứ có 2 mỏ ngay cạnh nhà (mỏ chính + mỏ "natural") nên thừa vàng, không ai cần tranh mỏ.
- Giờ mỗi căn cứ chỉ còn mỏ chính. Mỏ natural bị bỏ; 1/3 số đó (rải đều, đối xứng giữa hai bên) thành **Fountain of Mana** có quái canh.
- Giữ nguyên các mỏ tranh chấp: hill / terrace / front (Great River), treasure, mỏ giữa map, và mỏ của các căn cứ trống.
- Số mỏ: Great River 39 → 27 (+4 hồ mana), map 18 căn cứ 43 → 25 (+6), Frozen Crown 39 → 23 (+6), Four Realms 33 → 21 (+4). Tổng vàng giảm khoảng 30-40%.
- Code: `Layout.rebalance_mines()` trong `MapGen\layout.py` (chạy đầu `plan_creeps`, `FOUNTAIN_SHARE = 1/3`); `variants.make` sửa số mỏ trong mô tả lobby.
- 12 map build lại, `verify.py` ALL OK, script hoàn chỉnh qua bộ kiểm JASS. **Chưa test trong game.**

### Hero: Yrel làm lại theo kiểu Taric (LoL), mạnh hơn và lan rộng hơn (H0YR)
- Nội tại sẵn **Valor**: sau mỗi skill, 2 đòn đánh kế tiếp (trong 5 giây) nhanh hơn 60% và gây thêm 20 + 4×cấp sát thương phép, một nửa lan ra kẻ địch trong 250.
- Q **Starlight Mending**: hồi 80/130/180 máu cho Yrel và đồng minh trong 600 (cả quanh người được nối). 75 mana, hồi 9 giây.
- W **Bulwark Bond**: nội tại +3/5/7 giáp. Dùng: nối với 1 đồng minh (đứt khi xa quá 1600), đồng minh nhận cùng lượng giáp + khiên +8/11/14 giáp 4 giây; Q/E/R phát ra từ cả đồng minh đó.
- E **Blinding Lance**: sau 1 giây, tia sáng dài 850 từ Yrel và người được nối: 80/140/200 sát thương + choáng 1.25/1.5/1.75 giây.
- R **Astral Sanctuary**: sau 2 giây, đồng minh trong 700 quanh Yrel và người được nối bất tử 3 giây. Hồi 150 giây.
- Code: `MapGen\heroes6.py` (A0J1-A0J9, `YR_*`); bảng skill AI (chOrd/chKind 61-63) sửa trong `_aiw_src\patch_map.py` (`patch_yrel`).
- Build lại 12 map + TestSandbox; script hoàn chỉnh của cả 13 map qua bộ kiểm JASS của MapGen. **Chưa test trong game.**

### Gộp MapGen vào repo — build thẳng ra map hoàn chỉnh
- Bộ sinh map `MapGen\` (trước ở `E:\War3\Warcraft-3\Warcraft-3\MapGen`) chuyển vào repo; `build_map.py` / `testmap.py` ghi thẳng map hoàn chỉnh vào gốc repo. `--clean` để chỉ lấy map gốc.
- Thêm `_aiw_src\cm_layer.py` + `_aiw_src\cm_layer\`: ghi lại lớp "AI Commander" (CM_/CH_/Nav_, Vault Key, Jan-xi, Mor'Ladim) nằm giữa `backup_original` và `backup_before_aiw`, trước đây không có mã nguồn; `check` xác nhận khớp cả 12 map.
- Thêm `_aiw_src\build_one.py`: MapGen → cm_layer → AIW → kiểm tra cho một map (`build_map.py` gọi sau mỗi lần build).
- Build lại 12 map từ MapGen: giống từng byte với bản trước. TestSandbox: nội dung giống, chỉ `(listfile)` khác.
- `.gitignore`: thêm `_build/` (file trung gian) và `MapGen/_cache/` (cache nén model/texture).

### Hệ thống AI (AIW) — cài vào cả 12 map 6v6
- Thay AMAI bằng hệ thống AIW: script `.ai` tùy chỉnh cho 4 tộc (human/orc/undead/elf, nền Blizzard 1.31) + "AW" commander trong `war3map.j`.
- Đầu game AI đi creep cùng captain; sang giai đoạn giao tranh (Insane 220s, Normal 380s, Easy 600s) commander gửi `CommandAI 7010`, script AI bỏ captain và commander ra lệnh trực tiếp từng unit (RemoveGuardPosition + attack-move).
  - Lý do: captain của engine tự quay về nhà khi bị re-form hoặc không tìm được đường tới điểm đích, nên cách hành quân bằng captain không bao giờ tới được địch.
- Thêm: focus-fire micro (`-cmd micro`), ally help, feint/bait (Insane), cướp vault bằng nhóm không mạnh nhất, virtual shop, AI thấy toàn bản đồ, trần food 300 (FoodCeiling trong `war3mapMisc` + trigger).
- Giới hạn số hero theo cấp town hall cho mọi nguồn hero (`hl_code.j`).
- `install_all.py` build từ backup sạch, chạy pjass và kiểm tra mọi target của `ExecuteFunc` có tồn tại.

### Hero: Denathrius → "Count of Death" (H0DN)
- Q **Grave Call** (passive): xác chết hồi sinh thành skeleton.
- W **Legion of the Dead** (passive): thêm sát thương theo số quân undead của mình ở gần (đầu tiên +2/3/4, mỗi con sau x0.9).
- E **Dominion of Death** (aura): đồng minh undead được +damage/+attack speed.
- R **Reap** (target, 120s): giết mục tiêu cấp thấp hơn; cấp bằng / cao hơn thì hút 50% / 10% máu.
- Cập nhật bảng AI (chOrd/chKind) cho 4 skill mới.
- Pipeline mới: `dn_data.py` + `tools/w3a.py` (đọc/ghi w3a không mất dữ liệu), `dn_code.j`, `dn_globals.j`, `patch_denathrius()` trong `patch_map.py`.

### Trạng thái
- Thay đổi hero và việc ra lệnh trực tiếp cho unit **chưa được test trong game đầy đủ**.
- Repo chứa source/scripts, MapGen, các map `.w3x` hiện tại và hai thư mục backup (`backup_original`, `backup_before_aiw`).
