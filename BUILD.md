# Cách build AIW (AIWar) vào map

Tài liệu này mô tả cách các map `(12)*_6v6_AI.w3x` được tạo ra từ map gốc, để bạn build lại hoặc dùng ở nơi khác.
**Chỉ cần map để chơi thì không phải build:** `git pull` rồi bấm đúp `GhepMap.bat` (mục 4b).
Đã kiểm tra (2027-01-01): build lại từ `backup_before_aiw` cho ra **13 map giống từng byte** với bản đã phát hành, cả bằng
Python 3.14 trên máy có đủ mọi thứ lẫn bằng Python 3.13 trên bản sao không có game, thư mục model, Pillow và map sẵn.

> **Gốc của map là `MapGen\` trên máy có thư mục model** (`E:\War3\Model`, máy của người chơi). Mọi máy khác build từ
> `backup_before_aiw\`, nên hai backup phải luôn theo MapGen: `build_map.py` / `testmap.py` tự chép lại
> `backup_original\` và `backup_before_aiw\` sau mỗi lần build thành công (mục 6b). Trước khi build ở máy khác, `git pull`
> để lấy backup mới nhất. Không sửa tay hai thư mục backup, và đừng commit map build từ backup cũ hơn MapGen: ngày 01-02/12
> 12 map đã mất các thay đổi MapGen ngày 30/11 vì lý do đó.

## 1. Cần gì

| Thứ cần | Chi tiết |
|---|---|
| Python 3.10 trở lên | Chỉ dùng thư viện chuẩn (`struct`, `zlib`, `bz2`, `re`...), không cần `pip install`. Riêng việc **chuyển lại** model của tộc Void / Highborne từ thư mục tải về cần Pillow; không có thư mục tải về thì build dùng bản đã chuyển trong `assets\void`, `assets\highborne`. Naga, Nerubian và High Elf cũng vậy (nguồn: map Reforged trong `E:\War3\Model\Naga`, xem `rf_map.py`; bản đã chuyển trong `assets\naga`, `assets\nerubian`, `assets\highelf`). `MapGen\` cũng dùng Pillow để lưu texture gọn hơn (`squeeze.py`); thiếu Pillow thì texture giữ nguyên và map to hơn. Pillow nằm trong thư mục Python của người dùng, nên `MapGen\testmap.py` phải chạy **không có** `-I`. |
| Map gốc **chưa vá** | `backup_before_aiw\`: 12 file `(12)*_6v6_AI.w3x` = MapGen + lớp AI Commander (`cm_layer`), cùng `(4)TestSandbox.w3x` (sandbox của MapGen + phần hero của `cm_layer`). Nằm trong repo, do máy có MapGen cập nhật sau mỗi lần build (`backup_original\` = map của MapGen, chưa có lớp nào). Map đã vá sẽ báo lỗi `already patched`. |
| `map_parts\` (có trong repo) | 13 map hoàn chỉnh chia thành mảnh (mục 4b). Build lấy từ đây dạng nén của mọi file đã phát hành, cùng các ảnh và model mà `tight.py` đã lưu gọn, nên máy nào build cũng ra map giống nhau. Thiếu thư mục này vẫn build được, nhưng map không còn giống từng byte, và máy không có Pillow thì ra map to hơn khoảng 12 triệu byte. |
| pjass (không bắt buộc) | Trình kiểm tra cú pháp JASS đi kèm game 1.31 (`JassHelper\pjass.exe`). Đặt biến `AIW_PJASS` hoặc để `pjass` trong PATH. Không có pjass thì script được kiểm bằng `MapGen\jasscheck.py` (bộ kiểm cú pháp + kiểu kiểu pjass, dùng `ref_131`); không có cả MapGen thì bước này bị bỏ qua. |
| `_aiw_src\assets\` (có trong repo) | Bản sao **8 file** model/texture/icon được import vào map: `GodEmperor.mdx` (Emperor) và 7 file của Xavius (`war3mapImported\KX\*`, 2 icon `BTN/DISBTN_EyeOfShadows`). Lưu nguyên gốc (chưa `retexture`), đường dẫn bên trong = đường dẫn trong map. `kx_data.py` / `vw_data.py` đọc ở đây **trước**, nên máy nào clone repo về cũng build ra map đủ model mà không cần `Skill\` / `Model\`. |
| `Skill\` (không bắt buộc) | Các map skill người dùng tải về (`Dark Possession v1.0`, `Dark Matter v2.1`; thư mục bị gitignore). Chỉ dùng khi `assets\` thiếu file, hoặc để chạy `vendor_assets.py`. |
| `Model\Emperor of Mankind\GodEmperor.mdx` (không bắt buộc) | Model của Emperor (thư mục `\Model` bị gitignore). Chỉ dùng khi `assets\` thiếu file, hoặc để chạy `vendor_assets.py`. |

Đổi / thêm model: đặt file tải về vào `Model\` / `Skill\`, sửa `vw_data.py` / `kx_data.FILES` nếu là file mới, chạy `python -I vendor_assets.py` (chép lại vào `assets\`), rồi build và commit cả `assets\`. Nếu thiếu cả `assets\` lẫn `Skill\`/`Model\` thì build chỉ in `note: ... missing` và map dùng model có sẵn của game — đừng commit map build ra kiểu đó.
| Game 1.24 (không bắt buộc) | Vài bước (ô tướng `hl_data.py`, năm tộc mới) đọc bảng dữ liệu gốc của game. Các bảng cần dùng (và hai model Mur'gul gốc) có bản sao trong `_aiw_src\ref_124`; máy có game (`GAME` trong `MapGen\gamedata.py`) đọc từ game và tự cập nhật bản sao này khi build, máy không có game đọc bản sao. |
| Game 1.31 CASC (không bắt buộc) | Chỉ cần nếu muốn lấy lại file tham chiếu `ref_131` bằng `tools\casc.py`. Các file này đã có sẵn trong repo. |

## 2. Chạy nhanh

```powershell
cd _aiw_src
$env:AIW_PJASS = "C:\đường\dẫn\pjass.exe"      # tùy chọn
python -I install_all.py <thư mục map gốc> [thư mục xuất]
```

- `<thư mục map gốc>`: thư mục chứa các `(12)*_6v6_AI.w3x` chưa vá.
- `[thư mục xuất]`: nơi ghi map đã vá. Mặc định là thư mục cha của `_aiw_src`, tức **ghi đè** map ở đó, nên nên chỉ định một thư mục khác.
- Mỗi map in một dòng `OK` hoặc `FAIL`; kết thúc bằng `failed: 0` là đạt. Exit code khác 0 nếu có map lỗi.
- Các map được build song song, tối đa 4 map một lúc và tự giảm theo RAM còn trống (mỗi map cần khoảng 1,7 GB). Muốn tự chọn thì đặt `$env:AIW_JOBS`, ví dụ `1` để build lần lượt. File lớn đã nén được nhớ trong `_build\packed\`, nên các map và các lần build sau không nén lại.
- Build vào thư mục gốc của repo thì cuối cùng map được chia lại thành mảnh trong `map_parts\`. Dòng `map_parts: 13 maps, ... 0 new, 0 thrown away` nghĩa là map vừa build giống hệt bản đã phát hành. Commit thì đưa cả `map_parts\` và `assets\tight.txt` lên cùng mã nguồn; map hoàn chỉnh không nằm trong git.
- Map không còn bị giới hạn 100 MB của GitHub. Mức của game: từ bản 1.27b là 128 MB, các bản sau được cho là 256 MB (chưa thử trên 1.31). Map nào quá 128 MB thì build in `note: ... over 128 MB` để nhớ thử trong game trước.
- Nếu thư mục map gốc có `(4)TestSandbox.w3x` (như `backup_before_aiw\`), TestSandbox cũng được build lại qua `build_sandbox.py` (các lớp sandbox bên dưới), không cần vá tay.

Build một map riêng, có thêm nhãn trước tên lobby:

```powershell
python -I gen_ai.py                       # tạo out\human.ai, orc.ai, undead.ai, elf.ai, void.ai, highborne.ai
python -I patch_map.py <map gốc.w3x> <map ra.w3x> "[AIW test]"
```

## 3. Pipeline làm gì

`install_all.py` chạy lần lượt:

1. **`gen_ai.py`** — sinh `out\<race>.ai` (human/orc/undead/elf) từ AI chủng tộc gốc của Blizzard 1.31 (`ref_131\*_ai.txt`, `common.ai`).
   Giữ build order và skill hero của Blizzard; thay luồng tấn công bằng `AIW_Attack` (nghe lệnh commander qua `CommandAI`) và thêm `AIW_Extra` (farm trước supply, thêm nhà sản xuất, quân tăng theo thời gian và tiền).
   Năm tộc mới không có AI gốc: `void.ai`, `highborne.ai`, `naga.ai`, `nerubian.ai`, `highelf.ai` chỉ gồm phần quân này, còn thợ, nhà, lính, tướng do `ra_code.j` trong script của map điều khiển.
2. **`patch_map.build()`** cho từng map:
   - đọc MPQ bằng `tools\mpq.py`, lấy `war3map.j`;
   - `patch_script()` chèn vào script của map: `aw_globals.j` + `dn_globals.j` + `vw_globals.j` (biến global), `aw_code.j` (AW team commander), `hl_code.j` (giới hạn hero theo cấp town hall), `dn_code.j` (spell Denathrius), `vw_code.j` (Varian: Regal Presence + khảo nghiệm Emperor of Mankind); sửa các điểm nối bằng thay chuỗi có kiểm tra (`sub1` — mỗi anchor phải xuất hiện đúng 1 lần, nếu không sẽ dừng);
   - `//@@ITEMS@@` được thay bằng danh sách item shop lấy từ `war3map.w3t` (`tools\w3t.py`);
   - đặt `FOOD_CAP_CEILING` 300 và thêm `war3mapMisc.txt` (`FoodCeiling=300`);
   - `dn_data.apply()` sửa `war3map.w3a` (ability) và `war3map.w3u` (unit) qua `tools\w3a.py` (đọc/ghi lossless) — hero Denathrius → Count of Death;
   - `vw_data.apply()` sửa `war3map.w3a`, `war3map.w3u`, `war3map.w3t` (item) và `war3map.imp` qua `tools\w3a.py` + `tools\w3o.py` — Varian Wrynn (tên, nội tại), 7 unit Emperor of Mankind, 7 đồ Heart/Soul of Mankind; thêm luôn `war3mapImported\GodEmperor.mdx` từ `Model\Emperor of Mankind\`;
   - `kx_data.apply()` sửa `war3map.w3a`, `war3map.w3u`, `war3map.w3h` (buff) và `war3map.imp` — Kyrestia (đánh lan, Guardian, khảo nghiệm cấp 10) và Xavius (bộ skill mới, Lord of the Night, khảo nghiệm cấp 10); thêm model của 3 spell từ `Skill\` vào `war3mapImported\KX\` (texture được đổi đường dẫn sang đó để không đè texture của game); `war3mapMisc.txt` có thêm `MaxUnitSpeed=700`;
   - `bz_data.apply()` sửa `war3map.w3a`, `war3map.w3h` — **tướng altar và tavern nâng ngang tướng custom**: 24 nội tại riêng (`A6H0..A6HN`, ACev 0%, ô (2,1)), ability ẩn `A6Z0` (+2 giáp), `A6Z1` (làm chậm, aura Endurance âm chỉ nhắm chính nó, buff `B6Z1`), `A6Z2` / `A6Z4` (tốc đánh của Tinker / Warden), `A6Z3` (tốc chạy của Tinker); code `bz_code.j` (`patch_bz()`, nối sau khối Kyrestia / Xavius vì dùng `KX_BurnAdd`) cộng chỉ số, chạy các nội tại, nhân x2 máu / x1,5 sát thương cho lính huấn luyện và quái lúc đầu trận, x2 / x2 cho quân triệu hồi của 24 tướng này; dạng khác của tướng (`bz_data.FORMS`) và skill nâng cấp của Tinker (`MORE_SPELLS`) được tính như dạng gốc;
   - `gd_data.apply()` sửa `war3map.w3a`, `war3map.w3u` — **Prince Keleseth** (`H0KL`, giữ tên, danh hiệu, model, giọng) nhận bộ skill thiết kế cho Gul'dan: 4 skill mới (id `A0P1..A0P4` giữ nguyên; Q là Channel lệnh `darkritual` vì Dark Ritual chỉ nhắm được undead), nội tại Betrayer (`A5G3`), 2 ability ẩn của Demonic Pact (`A5G1`, `A5G2`), 3 con quỷ của Skull of Gul'dan (`n5G1` Imp, `n5G2` Felguard, `n5G3` Infernal); code `gd_code.j` được nối trước `KL_Init` và thay các trigger cũ của Keleseth, `gd_early.j` (phạm vi Betrayer) nối trước khối Kyrestia / Xavius vì chí mạng của Xavius dùng nó;
   - `hl_data.tavern()` + `hl_data.misc()` + `hl_data.apply()` (2026-12-27) — **gọi và thuê tướng như map đấu gốc**: tavern bán 8 tướng giá 425 / 135, 27 tướng của ba Hall theo cùng luật (kho 1, có từ 2:15, cần altar, nhà chính cấp 2 / 3 cho tướng thứ hai / thứ ba), nhóm `TALT`, `TWN1..3` trong `war3mapMisc.txt` gồm cả altar và nhà chính của năm tộc mới, mọi tướng cần ô tướng trống `RHL1`. Tướng đầu tiên miễn phí nhờ lượt gọi (`PLAYER_STATE_RESOURCE_HERO_TOKENS`) mà `HL_Tokens()` phát lúc vào trận. Sau tộc cuối cùng, `hl_data.problems()` so mọi tướng, altar, nhà chính với luật gốc và **dừng build** nếu lệch. Thêm tộc mới thì thêm altar và ba cấp nhà chính vào `GROUPS`, `HL_Altar`, `HL_Allowed`;
   - `ss_data.inject()` (gần cuối, đọc `war3map.w3a` đã sửa xong) — **skill tướng ăn theo chỉ số chính**: mọi ability tướng dựng trên spell gốc của Blizzard (16 tướng altar, tướng tavern, tướng custom dùng base Blizzard) được đặt lại field sát thương / hồi máu cho từng tướng = số gốc + hệ số × STR/AGI/INT (Q/W/E ×1, R ×2, skill nhiều nhịp chia đều, đòn đánh ×0,25 / ×0,5) bằng `BlzSetAbilityRealLevelField`, khi học skill, lúc bắt đầu cast và mỗi 2 giây; riêng 24 tướng altar / tavern (`SS_Bz`): số gốc × hệ số theo skill (`bz_data.SPELL_F`, x1..x4) + 1,5 × (R: 3 ×) chỉ số chính, kiểu `mul` chỉ nhân hệ số (Avatar, Doom, Stampede...); field gốc = 0 (skill viết bằng JASS) không bị đụng; skill từ pack bị loại (`EXCLUDE`); thêm 1 dòng tooltip; code `ss_code.j`, init `ExecuteFunc("SS_Init")`. Skill custom viết bằng JASS cộng chỉ số qua `SS_Bonus` (MapGen `statbonus.py`);
   - `dm_data.merge()` (gần cuối, 2026-12-16) — **gộp trigger sát thương**: mọi trigger của module / lớp đăng ký `EVENT_PLAYER_UNIT_DAMAGING` / `DAMAGED` cho mọi unit bằng action (khoảng 40, mỗi đòn đánh trên map mở ngần ấy luồng JASS) được gỡ khỏi hàm init của chúng (thay bằng dòng `// X is called by DMG_... (dm_data.py)`) và gọi thẳng từ vài trigger điều phối `DMG_Damaging1..` / `DMG_Damaged1..` (condition, mỗi trigger 6 hàm, đúng thứ tự `main()` đăng ký); `DMG_Init` chạy cuối `main()` bằng `ExecuteFunc`. Hàm nào không gộp được an toàn (ngủ, đọc trigger của chính nó, trigger dùng vào việc khác, đăng ký trong khối if hay sau khi bắt đầu trận) thì để nguyên và build in dòng `note: damage dispatcher: ...`. Module mới chỉ cần đăng ký kiểu cũ (`TriggerRegisterAnyUnitEventBJ` + `TriggerAddAction` ngay dòng sau, ở đầu hàm init) là được gộp tự động;
   - `rg_data.merge()` (2026-12-19) — **một vùng phủ toàn map dùng chung**: khoảng 30 module / lớp từng tự tạo mỗi cái một vùng phủ toàn map để bắt sự kiện unit vào map (`TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())` hoặc `CreateRegion` + `RegionAddRect(r, bj_mapInitialPlayableArea)`). Trên map 256×256, quá khoảng 16–24 vùng như vậy làm hỏng đường đi mặt đất: quân nhảy, không tìm được đường, công nhân không đào được (đo trong game, TEST R1). Bước này đổi cả hai kiểu thành `RGN_MapRegion()`, một vùng duy nhất tạo lần đầu được gọi; chỗ nào không đổi được an toàn thì để nguyên và build in dòng `note: map-wide region: ...`. Module mới **không** tự tạo vùng phủ toàn map: dùng `RGN_MapRegion()`, hoặc viết kiểu cũ để bước này gộp;
   - `pz_data.merge()` (cuối cùng, 2026-12-20) — **không lần giữ unit nào kéo dài mãi**: mọi `call BlzPauseUnitEx(u, b)` thành `call PZ_Ex(u, b, "<tên hàm>")`, mọi `call PauseUnit(u, b)` thành `call PZ_P(u, b, "<tên hàm>")` (vẫn gọi đúng native đó, cộng một danh sách các lần giữ đang bật). `PZ_Tick` (0,5 giây, chạy từ lần giữ đầu tiên) bỏ các lần giữ của unit đã chết hay bị xoá (chết là hết bị giữ) và các lần `PauseUnit` đã được gỡ, rồi gỡ mọi lần giữ unit của người chơi (không phải boss trung lập hay hộ vệ) đã quá `PZ_MAX` = 20 giây, báo cho chủ unit tên hàm đã giữ và ghi một dòng vào `CustomMapData\AIWar\HeldUnits.txt` (40 dòng cuối). Lần giữ dài nhất trong script khoảng 6 giây. Code mới cứ gọi `BlzPauseUnitEx` / `PauseUnit` như thường (một lệnh `call` trên một dòng) là được bọc tự động; dòng nào không bọc được thì build in `note: pause guard: ...`;
   - **năm tộc mới**, chọn ở sảnh bằng ô Handicap (người chơi lẫn máy): `vd_debug.inject()` + `vd_data.apply()` + `vd_assets.files()` thêm **Void** (Handicap 90%), rồi `hb_debug.inject()` + `hb_data.apply()` + `hb_assets.files()` thêm **Highborne** (Handicap 80%), rồi cùng ba bước đó của `ng_*` cho **Naga** (70%), `nb_*` cho **Nerubian** (60%), `he_*` cho **High Elf** (50%). Chạy sau mọi bước gộp ở trên. `vd_debug.unfix_players()` bỏ cờ khóa Handicap trong `war3map.w3i`. `hb_debug.case_clashes()` dừng build nếu có hai id chỉ khác nhau chữ hoa / thường, vì game trộn dữ liệu của chúng;
   - `lf_data.apply()` (2026-12-26), sau tộc cuối cùng — **mọi cấp của mọi ability đều có dữ liệu, không khoảng thời gian nào bằng 0**: phép bản quái (`ACsl`, `ACcs`, `ACmo`...) chỉ có một cấp trong bảng của game, nên ability dựng từ nó mà có 2–3 cấp thì cấp sau trống mục tiêu, buff, số liệu nếu không ghi ra; bước này chép trị số của cấp 1 lên các cấp trống. Sau đó nó so mọi trị số với mức tối thiểu của World Editor (`minVal` trong `AbilityMetaData.slk`) và **dừng build** nếu nhỏ hơn: 0 giây ở phần giữ của phép ngủ (`Usl1`) hay phép đóng băng được game hiểu là mãi mãi, unit kẹt luôn. Muốn "không giữ" thì ghi 0,01. `python -I lf_data.py <map>` in ra những gì sẽ được điền;
   - `ra_data.inject()` — **máy chơi năm tộc mới**: chèn `ra_globals.j` + `ra_code.j` cùng bảng giá, yêu cầu, thời gian xây lấy từ dữ liệu thật của các tộc; thay `MeleeStartingAI` bằng `RA_StartAI`; thêm hai mươi tướng của các tộc vào bảng skill `CH_`. Bảng không khớp dữ liệu (thiếu nhà, sai yêu cầu) thì build dừng và in lý do;
   - `hud_data.inject()` + `hud_data.files()` (2026-12-27) — **HUD riêng cho cả 9 tộc**: hình trống thay bốn khung của game, `HUD.fdf` / `HUD.toc` đặt lại các mảnh thành khung có tên, `hud_code.j` nạp hình của tộc người chơi vào khung trên máy người đó. Hình lấy sẵn từ `assets\hud\`; muốn vẽ lại thì chạy `python -I hud_art.py [tộc ...]` (cần Pillow, trình biên dịch C# có sẵn trong Windows và các nhân vật đã tạo dáng trong `AIWarDebug\hud\mesh`; cả chín tộc mất khoảng 25 giây);
   - thêm `Scripts\human.ai`, `orc.ai`, `undead.ai`, `elf.ai`, `void.ai`, `highborne.ai`, `naga.ai`, `nerubian.ai`, `highelf.ai` từ `out\`;
   - `tight.py` — **bước cuối trước khi đóng gói**: lưu texture và model gọn thêm một mức, kết quả nhớ theo nội dung trong `_build\tight\`. `assets\tight.txt` ghi ảnh và model nào đã thành mảnh nào trong `map_parts\`, nên máy khác lấy đúng bản đã phát hành mà không cần Pillow và không phải tính lại. Vì vậy **đổi quy tắc trong `tight.py` thì phải đổi số `VERSION`** (riêng ảnh: `ENCODER`), nếu không kết quả cũ vẫn được lấy lại. JPEG do `jpegrd.exe` làm (biên dịch từ `jpegrd.cs` lúc cần, từ 2026-12-27): cùng mức giống ảnh gốc mà nhỏ hơn khoảng một phần năm. Mức mịn nhất của một ảnh bị bỏ khi màn hình không thể hiện được: từ 6 điểm ảnh trên một đơn vị bản đồ (`TOO_FINE`), hoặc từ 4 điểm (`STILL`, từ 2027-01-01) nếu chỉ nhà cửa và vật không có cận cảnh mặc nó. Đây cũng là chỗ cắt những lưới quá dài của mọi model trong map (`MapGen\mdxlong.py`, xem "Lưới không được quá dài" ở mục 6b);
   - ghi MPQ mới bằng `tools\mpqwrite.py` (giữ nguyên các file khác). File được nén theo khối 1 MB, mỗi khối dùng zlib hoặc bzip2, cái nào nhỏ hơn (`tools\mpqpack.py`, `MapGen\mpq.py` dùng chung). Game 1.31 đọc được (người chơi đã thử 2026-12-23). Từ 2026-12-27 các file giống hệt nhau chỉ nằm trong map một lần, mỗi tên một mục cùng trỏ tới đó (chưa thử trong game).
3. **Kiểm tra** script vừa ghi (`_build\scripts\<map>.j`; script của map cuối được chép ra `last_war3map.j`): pjass phải báo `Parse successful`, và mọi `ExecuteFunc("X")` phải có `function X`.
   Cả hai kiểm tra đều cần: pjass **không** bắt lỗi ExecuteFunc thiếu target, và `force` là tên kiểu dành riêng của JASS nên không được đặt làm tên biến.

## 4. Các file

```
_aiw_src/
  install_all.py     build tất cả map + kiểm tra (điểm vào chính trên máy không có MapGen); có sandbox thì build luôn
  build_one.py       MapGen\build_map.py gọi sau mỗi lần build: cm_layer -> patch_map -> kiểm tra cho 1 map
  build_sandbox.py   TestSandbox: cm_layer (phần hero) -> vw -> lv -> kx -> bz -> gd -> dn -> ss -> dm -> rc, kiểm tra từng bước; testmap.py và
                     install_all.py gọi; nhận cả sandbox của MapGen lẫn sandbox đã có cm_layer (backup_before_aiw)
  cm_layer.py        lớp AI Commander ghi lại thành patch (cm_layer\: script.json, objects.json, nav\, sandbox_*)
  patch_map.py       vá một map (script, object data, .ai, misc)
  gen_ai.py          sinh Scripts\<race>.ai
  out/*.ai           kết quả của gen_ai.py (đã commit để tiện xem)
  aw_globals.j       biến global của commander
  aw_code.j          AW: team commander (hành quân, focus-fire, feint, shop ảo, tầm nhìn...)
  hl_code.j          giới hạn số hero theo town hall, lượt gọi tướng miễn phí, trả lại đúng thứ đã trả
  hl_data.py         object data của việc gọi và thuê tướng: ô tướng RHL1, giá và luật của tavern và ba Hall, nhóm altar / nhà chính
  dn_globals.j       biến global của hero Denathrius mới
  dn_code.j          code spell Count of Death
  dn_data.py         object data (w3a/w3u) của Count of Death
  vw_globals.j       biến global của Varian / Emperor of Mankind
  vw_code.j          code Regal Presence, khảo nghiệm Emperor of Mankind, hiệu ứng Heart/Soul of Mankind
  vw_data.py         object data (w3a/w3u/w3t/imp) + bảng 7 bậc food và 7 phần thưởng; sinh luôn VW_Data cho vw_code.j
  vw_sandbox.py      vá khối Varian ở trên vào (4)TestSandbox.w3x (map không có lớp AIW)
  lv_sandbox.py      vá lớp cấp 20 (lv_code.j, lv_data.py, Alexstrasza) vào TestSandbox; chạy SAU vw_sandbox.py
  kx_globals.j       biến global của khối Kyrestia / Xavius
  kx_code.j          code Kyrestia (đánh lan, Guardian, thăng hoa) + Xavius (Dark Possession, Shadow Requiem,
                     Nightmare Feast, Dark Matter, Lord of the Night, sa đọa) + hai khảo nghiệm cấp 10
  kx_data.py         object data (w3a/w3u/w3h/imp), mọi con số của khối này, sinh KX_Data; inject() nối vào script
  kx_sandbox.py      vá khối Kyrestia / Xavius vào TestSandbox; chạy SAU vw_sandbox.py và lv_sandbox.py
  bz_globals.j       biến global của khối tướng altar / tavern + lính (tiền tố BZ_)
  bz_code.j          24 nội tại (đòn thứ N, giảm sát thương, xung định kỳ, buff sau skill, Pit Lord ăn xác), cộng chỉ số
                     tướng, x2 máu / x1,5 sát thương cho lính và quái, x2 / x2 cho quân triệu hồi; số @...@ do bz_data.py điền
  bz_data.py         mọi con số (N, SPELL_F, chỉ số), tooltip 24 nội tại, object data (w3a/w3h), sinh BZ_Data; inject()
  bz_sandbox.py      vá khối này vào TestSandbox; chạy SAU kx_sandbox.py, TRƯỚC gd_sandbox.py
  gd_globals.j       biến global của bộ skill Gul'dan của Keleseth (tiền tố GD_)
  gd_early.j         GD_BetrayK: phạm vi của nội tại Betrayer (nối trước KX_Data)
  gd_code.j          code Keleseth: Fel Sacrifice, Fel Flame (quả cầu lửa), Demonic Pact (cộng dồn), Skull of
                     Gul'dan (biến lính thành quỷ), Betrayer (chỉnh skill chí mạng khi đánh), AI tự dùng Q/R (GD_AI)
  gd_data.py         mọi con số của bộ skill, tooltip, object data (w3a/w3u), sinh GD_Data; inject() nối vào script
  gd_sandbox.py      vá khối này vào TestSandbox; chạy SAU kx_sandbox.py
  dn_sandbox.py      vá bộ skill Denathrius (dn_*) vào TestSandbox, không có bảng AI; chạy SAU gd_sandbox.py, TRƯỚC ss_sandbox.py
  ss_globals.j       biến global của lớp chỉ số (tiền tố SS_)
  ss_code.j          SS_Update / SS_Sweep / SS_OnCast: đặt field sát thương theo chỉ số chính; tooltip
  ss_data.py         bảng base Blizzard -> field + hệ số (KINDS), danh sách loại trừ skill pack (EXCLUDE), sinh SS_Data
                     từ war3map.w3a cuối cùng; inject() nối vào script (patch_map.build, sau gd_data.apply)
  ss_sandbox.py      vá lớp này vào TestSandbox; chạy SAU gd_sandbox.py, TRƯỚC dm_sandbox.py
  dm_data.py         gộp trigger sát thương thành trigger điều phối DMG_ (merge(), patch_map.build gọi sau ss_data.inject)
  rg_data.py         một vùng phủ toàn map dùng chung RGN_MapRegion (merge(), patch_map.build gọi sau dm_data.merge)
  pz_data.py         gỡ mọi lần giữ unit (BlzPauseUnitEx / PauseUnit) của người chơi đã quá 20 giây (merge(), patch_map.build gọi sau rg_data.merge)
  dm_sandbox.py      gộp như trên (dm_data, rg_data rồi pz_data) cho TestSandbox; chạy SAU ss_sandbox.py, TRƯỚC rc_sandbox.py
  vd_globals.j, vd_code.j   tộc Void (tiền tố VD_): nhận ra người chơi hay máy có Handicap 90%, nhà khởi đầu, chặt cả cây, cổng dịch chuyển, skill
  vd_heroes.j        phép của bốn tướng Void (chèn vào vd_code.j lúc build)
  vd_data.py         mọi unit, nhà, tướng, skill, nâng cấp của Void (w3a/w3u/w3q/w3b)
  vd_assets.py       model / texture / icon của Void: hiệu ứng, đạn, Dimensius chuyển từ E:\War3\Model\Void; 14 nhà, unit và
                     tướng dựng bằng các file dưới (trên bộ xương của model cũ); giữ bản đã làm trong assets\void\
  vd_build.py, vd_kit.py, vd_art.py, vd_icon.py
                     14 nhà của Void: ghép từng nhà, các bộ phận và chuyển động, vẽ texture, vẽ biểu tượng từ model
  vd_clay.py, vd_flesh.py, vd_mail.py, vd_fall.py
                     dùng chung cho unit và tướng Void: nặn thân và vẽ da, gắn lên bộ xương cũ, giáp, cảnh chết (TIMES: giây)
  vd_wraiths.py, vd_beasts.py, vd_dragons.py, vd_eredar.py, vd_naaru.py, vd_nhallish.py
                     mười hai unit và tướng dựng mới
  vd_kept.py         ánh sáng, pha lê, vòng thêm vào Void Golem, Void Thrasher, Azeroth (giữ model gốc)
  vd_debug.py/.j     nối Void vào script (inject), các lệnh chat của map thử (-vall -vbirth -vwork -vdie: 14 nhà;
                     -varmy -vdo attack: 16 unit và tướng)
  hb_globals.j, hb_code.j   tộc Highborne (tiền tố HB_): nhận ra người chơi hay máy có Handicap 80%, nhà khởi đầu, skill, hiệu ứng
  hb_heroes.j        phép của bốn tướng Highborne (chèn vào hb_code.j lúc build)
  hb_data.py         mọi unit, nhà, tướng, skill, nâng cấp của Highborne (w3a/w3u/w3q/w3h)
  hb_assets.py       model / texture / icon của Highborne: chuyển và dựng lại, giữ bản đã làm trong assets\highborne\
  hb_debug.py        nối Highborne vào script (inject), dò id trùng chữ hoa / thường, dựng map thử AIWarDebug
                     (các lệnh -vall, -varmy của vd_debug.j hiện tộc Highborne ở map này)
  vh_debug.py/.j     dựng map thử chung của Void và Highborne [VOID + HIGHBORNE TEST] (-vkit, -vheroes, -vfoes, -vready, -valtar...)
  hb_remake.py, hb_rider.py, hb_servant.py, hb_warden.py, hb_energy.py, hb_construct.py, hb_bombard.py
                     dựng lại sáu unit Highborne ít đa giác (dùng kitbash.py, texatlas.py, forge.py, rfbake.py)
  hb_halls.py, hb_kit.py, hb_art.py, hb_statue.py
                     mười nhà Highborne (14 hình): ghép từng nhà, các bộ phận, vẽ texture, tượng (chuyển động và
                     biểu tượng dùng chung vd_kit.py, vd_icon.py)
  hb_moves.py        động tác võ của Illidan, ghép thêm vào model đang dùng (đòn đánh và các phép của tướng)
  hb_fists.py        ánh sáng ma pháp dùng chung (dòng chảy, sóng, vết nứt), nắm đấm của Illidan và glaive của Jarod lấy từ chính model
                     hai tướng
  hb_lux.py, hb_seals.py
                     bộ đồ nghề cho hiệu ứng phép của bốn tướng Highborne: chất liệu, dải sáng, cánh hoa, và bốn con dấu cùng
                     mọi hình vẽ của chúng (pictures())
  hb_watch.py, hb_glass.py, hb_dawn.py, hb_ley.py
                     hiệu ứng phép của Jarod, Vashj, Dath'Remar (kèm model Wellspring) và Illidan: effects() trả về từng model.
                     Tên phải có trong OWN_FX của hb_assets.py; script gọi bằng "@FX@Tên.mdl", hb_data.code() dừng build nếu hai
                     bên lệch nhau
  hb_icons.py        16 biểu tượng phép của bốn tướng, lấy hình từ assets\highborne_icons\*.png rồi đóng khung (chiêu bị động: bản
                     không khung cho bảng lệnh)
  hb_altar.py        Altar of the Queen: tượng Azshara tạc từ chính model nữ hoàng, gương sao sau lưng (altar cũ còn trong
                     hb_halls.py vì ba tộc Naga, Nerubian, High Elf dùng chung file đó: sửa nó là dựng lại hết art của họ)
  hb_build.py, hb_walls.py, pnmesh.py   tường gạch, pha lê và cách vẽ bề mặt dùng chung cho nhà Highborne
  hb_artifice.py     model nhà Sanctum of Artifice
  ng_globals.j, ng_code.j   tộc Naga (tiền tố NG_): nhận ra người chơi hay máy có Handicap 70%, nhà khởi đầu, thủy triều và
                     vùng ngập, nằm ẩn và lặn, xiềng nô lệ, skill
  ng_data.py         mọi unit, nhà, tướng, skill, nâng cấp của Naga (w3a/w3u/w3q/w3h); các số của thủy triều ở đầu file
  ng_assets.py       model / texture / icon của Naga, giữ bản đã làm trong assets\naga\ (stamp.txt: hash nguồn và module)
  ng_halls.py, ng_kit.py, ng_art.py, ng_ward.py, ng_fx.py
                     14 nhà của Naga dựng từ hình của game, tượng nữ hoàng của Altar, mắt canh, khiên bong bóng, hiệu ứng
  ng_debug.py        nối Naga vào script (inject), dựng map thử [NAGA TEST] (thêm lệnh -vtide)
  nb_globals.j, nb_code.j   tộc Nerubian (tiền tố NB_, Handicap 60%): Egg Sac, Dominion, Trapdoor Spider, đường hầm, skill
  nb_data.py, nb_assets.py, nb_fx.py, nb_debug.py   như trên cho Nerubian; map thử [NERUBIAN TEST] (thêm lệnh -vegg)
  he_globals.j, he_code.j   tộc High Elf (tiền tố HE_, Handicap 50%): Blessing of the Sun, nguồn sáng, Engineer, tháp, skill
  he_data.py, he_assets.py, he_fx.py, he_debug.py   như trên cho High Elf; map thử [HIGH ELF TEST] (thêm lệnh -vnight)
  rf_map.py          đọc map Reforged (HD) người chơi đưa và map Deadlands: tên file, model, texture
  rf_kit.py, rf_lod.py, rf_motion.py, rf_gear.py, rf_paint.py
                     đổi model HD sang dạng 1.31: gộp các lớp texture, bớt tam giác, hoạt ảnh, vẽ phần map không có hình
  rf_naga.py, rf_nerub.py, rf_elf.py   unit và tướng của ba tộc (nguồn của từng hình ghi ở đầu file)
  rf_murgul.py       Mur'gul Slave và Reaver: bộ phận của Naga lord trên xương và động tác của game
  rf_siren.py        Naga Siren trên thân Zarjira Re-Reforged như Lady Vashj (một đuôi), mào của Queen Azshara, trượng ngọc
  rf_vashj.py, rf_shot.py   Lady Vashj của Naga trên model Zarjira Re-Reforged: màu, giáp, cung hai đầu rắn; rf_shot tự tính
                     động tác bắn (kéo dây, buông tên, rút tên mới) vì model gốc không có, và cho vũ khí rơi xuống đất khi chết
  rf_nest.py, rf_spire.py   nhà của Nerubian và nhà của High Elf
  rf_house.py, rf_mason.py, rf_trim.py, rf_tiles.py
                     dùng chung cho nhà hai tộc: xương và cảnh xây / sập, lớp áo của từng tộc (dải hoa văn, tường, sàn), đồ vật
                     dựng thêm, texture đá / vỏ cây / lá / gỗ
  rf_shade.py        bóng ở chỗ khuất: gộp vào texture của unit, thành lớp riêng (bộ tọa độ texture thứ hai) trên nhà
  rf_race.py         phần chung của nb_assets.py và he_assets.py: bảng hình, icon, chân dung, assets\, stamp.txt
  tight.py           bước lưu gọn cuối cùng (xem mục 3)
  jpegrd.cs          bộ nén JPEG của tight.py và hud_art.py: cân từng hệ số để file nhỏ nhất ở cùng độ giống ảnh gốc
  hud_data.py        HUD của 9 tộc: chỗ đặt từng mảnh, HUD.fdf / HUD.toc, files() và inject() (patch_map.build, rc_sandbox.build gọi)
  hud_code.j, hud_globals.j   nạp hình của tộc người chơi, tấm che túi đồ, làm lại khung khi tải ván đã lưu (tiền tố HU_)
  hud_art.py, hud/   vẽ HUD (C#): hud_forge / light / model / parts là bộ vẽ, hud_plan.cs là vị trí các ô (Lay), r_<tộc>.cs từng tộc;
                     kết quả trong assets/hud. Công cụ xem trước: AIWarDebug\hud\tools (README.txt)
  lf_data.py         điền đủ mọi cấp của ability, chặn thời gian bằng 0 (apply(), patch_map.build và rc_sandbox.build gọi sau tộc cuối cùng)
  ra_globals.j, ra_code.j   máy chơi năm tộc mới (tiền tố RA_): thợ, nhà, mỏ mới, lính, nâng cấp, tướng, luật riêng từng tộc
  ra_data.py         bảng của ra_code.j: ROWS (mọi thứ máy mua), MIX (tỉ lệ lính của ba kiểu quân), HEROES (skill tướng)
  ra_debug.py/.j     dựng map thử [AI TEST]: log của máy năm tộc này, lệnh -vgo -vai -vpause
  rc_sandbox.py      đưa năm tộc vào TestSandbox: năm altar trong dãy nhà tướng, căn cứ, menu; chạy CUỐI
  last_war3map.j     script đã vá của map build cuối (do build sinh ra, KHÔNG nằm trong git; để đọc/diff cục bộ)
  assets/            bản sao model/texture/icon import vào map (thay cho ..\Model, ..\Skill bị gitignore)
  vendor_assets.py   chép lại assets/ từ ..\Model và các map trong ..\Skill
  ref_131/           file tham chiếu Blizzard 1.31 (common.j, Blizzard.j, common.ai, *_ai.txt)
  ref_124/           18 bảng dữ liệu gốc của game 1.24 mà các bước build đọc (máy có game tự cập nhật)
  tools/             mpq.py (đọc), mpqwrite.py (ghi), mpqpack.py (nén file trong map), w3a.py, w3o.py (w3u/w3t lossless), w3t.py, casc.py
                     mapparts.py (chia map hoàn chỉnh thành mảnh; chạy một mình thì kiểm tra kho mảnh), ghep_map.ps1 (ghép lại, GhepMap.bat gọi)
```

## 4b. Mang sang máy khác

Từ 2027-01-01 GitHub **không giữ 13 file map hoàn chỉnh** nữa: mỗi map đã gần 100 MB, mức mà GitHub từ chối, và mỗi commit lại thêm gần 1,4 GB vào kho git. Thay vào đó repo có `map_parts\`: các file bên trong map, mỗi file một mảnh. 13 map dùng chung gần hết art nên cả kho chỉ khoảng 115 triệu byte, và mỗi commit chỉ thêm những mảnh thay đổi.

**Để chơi** (chỉ cần Windows, không cần Python, không cần game cài sẵn):

1. `git pull`. Lần đầu sau thay đổi này, 13 map trong thư mục sẽ biến mất vì git không giữ chúng nữa; bước 2 đưa chúng trở lại.
2. Bấm đúp `GhepMap.bat`. Vài giây sau đủ 13 map ở thư mục gốc, mỗi map được so mã SHA-256 với bản gốc. Map nào đã đúng thì bỏ qua.

Chạy lại hai bước này sau mỗi lần có bản mới: git không tự đổi map nữa, quên bước 2 thì vẫn đang chơi map cũ.

| Nếu | Thì |
|---|---|
| `git pull` báo `Your local changes ... would be overwritten` với file `.w3x` (máy đó từng tự build) | `git checkout -- "*.w3x"`, rồi `git pull` lại. Chỉ gặp ở lần đầu |
| `GhepMap.bat` báo thiếu mảnh hoặc ghép ra không đúng | `git checkout -- map_parts`, rồi chạy lại |
| Báo map đang được mở | Thoát game rồi chạy lại; map cũ vẫn còn nguyên |
| Hai máy cùng commit map, git báo xung đột trong `map_parts\` | Chọn bản của máy kia: `git checkout --theirs -- "map_parts/*.w3x.txt"`, `git add map_parts`, commit. Nếu hai bên đều sửa mã nguồn thì build lại 13 map rồi commit lần nữa |
| Máy mới, chưa có repo | `git clone --depth 1 <địa chỉ repo>`: chỉ lấy bản mới nhất. Lịch sử cũ giữ 13 map của từng commit nên rất nặng. Tải ZIP từ trang GitHub cũng dùng được |
| Git đứng rất lâu, ngốn RAM khi pull hoặc commit | Git đang tự dọn lịch sử cũ (mỗi commit trước 2027-01-02 giữ cả 13 map, tới hàng chục GB). Dừng nó, `git clone --depth 1` vào một thư mục mới rồi dùng thư mục đó: commit và push vẫn bình thường |
| Cần ghép ra chỗ khác, hoặc gọi từ script khác | `powershell -NoProfile -ExecutionPolicy Bypass -File _aiw_src\tools\ghep_map.ps1 -Out <thư mục>` (không dừng chờ phím) |

**Để build lại từ nguồn**: `_aiw_src\` (kèm `assets\`), `MapGen\`, `backup_before_aiw\`, `backup_original\` và `map_parts\` đều nằm trong git. Cài Python 3.10 trở lên rồi chạy lệnh ở mục 2; không cần game, thư mục model hay Pillow, cũng không cần ghép map trước. Không sửa gì thì ra đúng 13 map đã phát hành, từng byte một.

Máy không có thư mục model không chạy được `MapGen\` (thiếu model của các tướng), nên chỉ sửa được những gì nằm trong `_aiw_src\`. Muốn đổi thứ do MapGen sinh ra (địa hình, mỏ, tướng trong `heroes*.py`, item...) thì sửa và build trên máy có MapGen, commit cả hai thư mục backup, rồi máy khác `git pull`.

## 5. Sửa đổi thường gặp

- **Đổi hành vi AI** (build order, quân, thời điểm giao tranh): sửa `gen_ai.py` (phần `.ai`) hoặc `aw_code.j` (commander), rồi chạy lại `install_all.py`.
- **Chỉnh ba tộc Naga / Nerubian / High Elf**: mọi con số nằm trong `ng_data.py`, `nb_data.py`, `he_data.py`; các số của luật riêng ở đầu file (con nước `EBB`, `HIGH`, `REACH`, `SPEED`, `HEAL`, `DRAG`, `RISING`; trứng `EGG_GOLD`, `EGG_LESS`, `FOOD_*`; mặt trời `BLESS_LIFE`, `BLESS_GUARD`, `CAPTIVE_TIME`, `FURY`), script và lời mô tả đều lấy từ đó. Tướng có đúng Q/W/E 3 cấp, R 1 cấp. Map thử có log, làm từ Great River đã build:

  ```powershell
  python -X utf8 -I ng_debug.py   # (12)GreatRiver_NG4.w3x, log CustomMapData\AIWarNaga
  python -X utf8 -I nb_debug.py   # (12)GreatRiver_NB1.w3x, log CustomMapData\AIWarNerubians
  python -X utf8 -I he_debug.py   # (12)GreatRiver_HE1.w3x, log CustomMapData\AIWarHighElves
  ```

  Sửa file làm hình (`rf_*.py`, `ng_halls.py`, `nb_fx.py`...) thì lần build sau tự chuyển lại model của tộc đó; cần Pillow và map nguồn, mất vài phút.
  Những điều dễ sai khi chuyển model:
  - Phần cắt viền nhỏ nằm trên thân (màng mào của Azshara, Siren) phải tách ra vẽ riêng như `rf_naga._crest`, nếu không góc màng thành màu đen. Vây và gai có màu người chơi thì dùng `wear(..., cut=True)`: lưới được cắt theo mép khoét của ảnh.
  - Phần bán trong suốt (mạng nhện, cánh màng) phải dùng `filter_=2`, vì với kiểu cắt viền game bỏ mọi điểm có độ đục dưới 75%.
  - Texture lặp lại phải giữ cờ lặp (`rf_kit.repeating` tự đặt), nếu không mép ảnh bị kéo thành vệt. Phần hai mặt ghép với phần một mặt phải giữ cờ hai mặt (`rf_nerub.wear`).
  - Lưới có mức LOD **−1** trong file Reforged nghĩa là "hiện ở mọi khoảng cách", không phải "không dùng". Trước 2027-01-01 bộ chuyển bỏ qua chúng, nên Naj'entus mất mặt nạ, giáp và vũ khí. Giờ `rf_kit.HD.apart` liệt kê chúng, `HD.always(...)` lấy vào, `HD.leave(...)` cố ý bỏ; còn sót phần nào thì `Body.finish()` báo lỗi.
  - Vùng nào của trang hình thì phải dán bằng material mặc đúng trang đó (`ng_kit.HIDES`): `AIWarDebug\sim\checks\pages.py ng` (hoặc `hb`) soi mọi nhà, vật triệu hồi và hiệu ứng.
  - Khung hình cuối của Death có thể đã thuộc cảnh sau, Decay riêng có thể không có khóa nào: `rf_kit.fallen` xử lý cả hai.
  - Lớp bóng của nhà dùng bộ tọa độ texture thứ hai; `vd_icon.py` không biết bộ này, nên `rf_race.py` bỏ lớp đó khi vẽ nút.
- **Chỉnh máy chơi năm tộc mới**: kế hoạch xây và mốc thời gian ở `RA_PlanVoid` / `RA_PlanHigh` / `RA_PlanNaga` / `RA_PlanNerub` / `RA_PlanElves`, phép của lính ở `RA_NagaMagic` / `RA_NerubMagic` / `RA_ElfMagic`, mục tiêu quân theo cấp máy ở `RA_Target`, số mỏ ở `RA_Mines` (đều trong `ra_code.j`); tỉ lệ lính và skill tướng ở `MIX` / `HEROES` trong `ra_data.py`. Thêm lính, nhà hay nâng cấp cho các tộc này thì thêm một dòng vào `ROWS` (nhà sản xuất phải đứng trước). Thử bằng map có log:

  ```powershell
  python -I patch_map.py "..\backup_before_aiw\(12)GreatRiver_6v6_AI.w3x" "<thư mục nháp>\GreatRiver_AI.w3x"
  python -I ra_debug.py "<thư mục nháp>\GreatRiver_AI.w3x" "..\..\AIWarDebug\(12)GreatRiver_AI2.w3x" 2
  ```

  Log nằm trong `CustomMapData\AIWarAI\logN.txt`: mỗi 30 giây một báo cáo cho từng máy (vàng, gỗ, food, việc của từng thợ, tướng, quân), cùng mọi lần bị từ chối xây hay luyện.
- **Quy tắc tướng thường:** Q/W/E tối đa 3 cấp, R 1 cấp. Đổi skill của tướng nào thì kiểm tra cả bảng AI `chAb/chLvMax/chLvReq` (ví dụ `patch_lichking()`).
- **Bảng skill AI của Yrel** (kit kiểu Taric trong MapGen) được sửa bởi `patch_yrel()` trong `patch_map.py`; đổi skill của Yrel thì sửa cả chỗ này.
- **Đổi hero / skill**: theo mẫu Denathrius — object data trong `dn_data.py`, logic trong `dn_code.j`, nối vào script bằng `patch_denathrius()` trong `patch_map.py`. Giữ nguyên id ability để `uhab` của hero và bảng AI (`chOrd/chKind`) vẫn đúng.
- **Thêm unit / item mới** (không chỉ sửa cái có sẵn): theo mẫu Varian — `vw_data.py` dùng `tools\w3o.py` (`new_object`, `set_field`) cho `war3map.w3u` / `war3map.w3t`, `tools\w3a.py` (`new_ability`) cho `war3map.w3a`, và `imp_add()` + một entry trong `replace` của `patch_map.build()` cho model import. Chọn id chưa dùng (xem `_order` của bản parse) rồi chạy lại `install_all.py`.
- **Chỉnh khảo nghiệm Emperor of Mankind** (máu, sát thương, tốc đánh, giáp, thoại, phần thưởng): bảng `TIERS` và `HEARTS` ở đầu `vw_data.py` là nguồn duy nhất — tooltip, unit, item và bảng `VW_Data` trong script đều sinh ra từ đó. Sửa xong chạy `install_all.py` (12 map) **và** `vw_sandbox.py` (TestSandbox).
- **Đổi thời điểm giao tranh** (Insane 220s, Normal 380s, Easy 600s) hoặc trần food: tìm trong `aw_code.j` / `patch_map.py` (`FoodCeiling`, `FOOD_CAP_CEILING`).
- **Chỉnh Kyrestia / Xavius** (đánh lan, bán kính, giáp, chí mạng, sát thương của 3 spell, tốc độ ban đêm...): mọi con số nằm ở đầu `kx_data.py` — tooltip, object data và bảng `KX_Data` / các giá trị `@...@` trong `kx_code.j` đều sinh ra từ đó. Id ability của Xavius giữ nguyên (`A0H1..A0H4`) nên `uhab` và bảng AI vẫn khớp; bảng AI của W/R được sửa trong `kx_data.patch_ai()`. Sửa xong chạy `install_all.py ..\backup_before_aiw` (12 map và TestSandbox cùng lúc), hoặc trên máy có MapGen `build_map.py` + `testmap.py`.
- **Chỉnh Keleseth** (bộ skill Gul'dan; phần trăm hồi của Fel Sacrifice, sát thương / bán kính / % cộng của Fel Flame, số cộng dồn của Demonic Pact, số lính và chỉ số 3 con quỷ của Skull, phạm vi / hệ số của Betrayer `BT_*`...): mọi con số nằm ở đầu `gd_data.py` (`FS_*`, `FF_*`, `DP_*`, `SK_*`, bảng `DEMONS`) — tooltip, object data, `GD_Data` và các giá trị `@...@` trong `gd_code.j` đều sinh ra từ đó. Bảng AI (`CH_Data`) được sửa trong `gd_data.patch_ai()`: W là `flamestrike`, Q và R do `GD_AI` trong `gd_code.j` dùng. Sửa xong chạy `install_all.py ..\backup_before_aiw` (12 map và TestSandbox), hoặc trên máy có MapGen `build_map.py` + `testmap.py`. Các script `*_sandbox.py` lẻ vẫn chạy được, nhưng `build_sandbox.py` đã gọi chúng theo đúng thứ tự.

- **Chỉnh tướng altar / tavern hoặc lính**: mọi con số ở đầu `bz_data.py` — `MAIN_B/OTHER_B/MAIN_G/OTHER_G/ARMOR` (chỉ số), `SPELL_F` (hệ số skill theo id Blizzard) và `C_NORMAL/C_ULT` (phần chỉ số chính, `ss_code.j` dùng), `SU_HP/SU_DMG` (quân triệu hồi), `AR_HP/AR_DMG` (lính + quái), bảng `N` (số của 24 nội tại); tooltip, object data và `@...@` trong `bz_code.j` sinh ra từ đó. Skill Blizzard mới cần nhân hệ số thì thêm base vào `KINDS` của `ss_data.py` (kiểu `mul` nếu không cộng chỉ số). Lính / quái do trigger tạo (boss khảo nghiệm, quân của tướng custom) **không** được cộng: chỉ lính huấn luyện / mua và quái có sẵn lúc đầu trận.

## 6. Dùng cho map khác

Bước vá `war3map.j` dựa trên các **anchor** có sẵn trong họ map "AI Wars" 6v6 này (ví dụ `function CM_Slow2`, `function CH_Hire`, `CM_Supply`, `Nav_Creeps`...). Với map thuộc họ khác, `sub1` sẽ dừng ở anchor đầu tiên không khớp; khi đó phải sửa danh sách anchor trong `patch_script()`. Phần độc lập với map: `gen_ai.py` (script `.ai`), `tools\` (MPQ/w3a/w3t), và code `.j` của commander (nếu script đích có các hàm CH_*/CM_* tương ứng).

## 6b. Build thẳng từ MapGen (từ 2026-11-30)

Bộ sinh map `MapGen\` giờ nằm trong repo này. Mỗi lệnh build ghi map hoàn chỉnh thẳng vào thư mục gốc của repo:

```powershell
cd MapGen
python build_map.py river        # hoặc frost, jungle, desert, sky, crown, autumn, maze, quad, city, wild1, wild2
python testmap.py                # (4)TestSandbox.w3x
```

| Bước | File | Kết quả |
|---|---|---|
| 1. MapGen | `MapGen\build_map.py` | `_build\clean\<map>` (= `backup_original`) |
| 2. Lớp AI Commander | `_aiw_src\cm_layer.py` + `_aiw_src\cm_layer\` | `_build\base\<map>` (= `backup_before_aiw`) |
| 3. AIW | `_aiw_src\build_one.py` → `patch_map.build()` + kiểm tra | `<map>` ở gốc repo, rồi mảnh của nó trong `map_parts\` |
| 4. Backup | `build_map.py` (`sync_backups`) | chép bước 1 vào `backup_original\`, bước 2 vào `backup_before_aiw\` |

- `cm_layer` là phần đã biến map MapGen thành `backup_before_aiw` (AI Commander `CM_/CH_/Nav_`, Vault Key rơi xuống đất, Jan-xi và Mor'Ladim làm lại, text help). Mã nguồn gốc của phần này không có trong repo, nên nó được ghi lại thành patch: 30 chỗ sửa `war3map.j` (tìm theo các dòng xung quanh), bảng `Nav_Rows` riêng từng map (`cm_layer\nav\`), và các bản ghi w3u/w3a/w3t đã đổi (`objects.json`). TestSandbox chỉ nhận phần hero (`sandbox_script.json`, `sandbox_objects.json`).
- `python -I cm_layer.py check`: áp lên `backup_original` rồi so với `backup_before_aiw` (đã đạt cả 12 map).
- Đã kiểm tra: build lại cả 12 map từ MapGen cho ra file **giống từng byte** với map đã commit. TestSandbox giống mọi file bên trong, chỉ `(listfile)` khác một dòng.
- Nếu sửa MapGen chạm đúng chỗ `cm_layer` sửa, build sẽ dừng với `script edit N does not fit`, hoặc in cảnh báo khi một bản ghi object bị cả hai cùng đổi (bản của `cm_layer` thắng). Bảng `Nav_Rows` thì **MapGen tính lại mỗi lần build** (`MapGen\nav.py`, từ 2026-12-02) và ghi vào `cm_layer\nav\<map>.txt`, nên đổi bố cục map không làm bảng cũ đi; máy không có MapGen dùng bảng đã commit (khớp với `backup_before_aiw`).
- `python build_map.py <variant> --clean`: chỉ ghi map gốc của MapGen.
- Sửa hero hay ability trong `MapGen\` thì phải build lại **cả 12 map** từ MapGen (không chỉ `testmap.py`): `install_all.py` lấy map gốc từ `backup_before_aiw\`, map gốc cũ sẽ mang lại dữ liệu cũ.
- **Thiếu file hero thì build dừng** (từ 2026-12-04): trước đây module hero thiếu model bị bỏ ra khỏi map mà không báo gì. Giờ `build_map.py` / `testmap.py` in ra các file thiếu rồi dừng; thêm `--allow-missing` nếu thật sự muốn build mà thiếu những hero đó.
- **Kiểm tra model** (`MapGen\modelcheck.py`, chạy trước bước slim): MDX phải là bản 800, chỉ số material / texture / geoset phải hợp lệ, không có texture rỗng mà vẫn được dùng, mọi đường dẫn texture phải được import hoặc có sẵn trong game. BLP phải có alpha bits hợp lệ (paletted 0/1/4/8, JPEG 0..8), kích thước lũy thừa 2 và mipmap nằm trong file. Hai module import cùng một tên file mà nội dung khác nhau cũng làm build dừng.
- **Model phải đúng cấu trúc** (`MapGen\mdxstrict.py`, từ 2026-12-23, `modelcheck.py` gọi cho mọi model): mọi kích thước phải khớp từng byte, mọi số thứ tự (node cha, texture, material, geoset, global sequence, xương) phải trỏ tới thứ có thật. Game không kiểm tra những điều này mà đọc bừa rồi văng, như skill Arcane Explosion của Magister. `mdxdown.mend()` sửa được bốn kiểu lỗi: track nằm ngoài ánh sáng / emitter của nó, ánh sáng kiểu Reforged, thiếu global sequence, số node bị hở. Kiểm tra map đã build: `python -I mdxstrict.py <map>...`.
- **Lưới không được quá dài** (`MapGen\mdxlong.py`, từ 2027-01-01): game 1.31 không nhận nổi một lưới (geoset) có quá nhiều góc tam giác và vẽ nó bằng danh sách góc của lưới đứng trước, thành các tấm và dải kéo lung tung. Lưới 52.977 góc của Eternal Palace bị như vậy, còn lưới 38.712 góc trên cùng ảnh chụp thì vẽ đúng; mức đặt là 30.000 góc. `tight.py` tự cắt lưới dài hơn thành nhiều lưới (tam giác, điểm và hoạt ảnh giữ nguyên), `mdxstrict.py` báo nếu còn sót.
- **Lưu model và texture gọn hơn** (`MapGen\squeeze.py`, từ 2026-12-23, bước cuối của art): `mdxsmall.py` bỏ mốc hoạt ảnh thừa và làm tròn số lẻ (mức cho phép 0,12 đơn vị trên map, chân dung ít hơn; đo trên mọi hoạt ảnh của 212 model, điểm lệch nhiều nhất bằng 0,37% chiều cao model); `blpsmall.py` lưu mỗi mức mipmap thành JPEG vừa đủ chất lượng (từ 45 dB so với texture đang có; texture 256 màu do bộ chuyển đổi tạo ra thì làm lại từ ảnh gốc đủ màu, phải giống ảnh gốc hơn bản cũ). Kết quả được nhớ theo nội dung trong `MapGen\_cache\squeeze` (lần đầu mất khoảng hai phút). Art của Void, Highborne và Azshara Highborne được lưu gọn ngay trong `assets\`, nên máy khác không cần Pillow.
- File gốc của Queen Azshara (model, texture, icon, hiệu ứng DD pack, Spell Marker) được chép vào `_aiw_src\assets\azshara\` mỗi lần build, nên máy mất thư mục tải về vẫn build được hero này. Dạng Highborne (model Reforged "Highborn Azshara", từ 2026-12-20) thì được lưu bản **đã chuyển sang 1.31** trong `_aiw_src\assets\azshara\highborne\` (kèm `stamp.txt`); build chỉ chuyển lại (cần Pillow) khi model tải về hoặc `vd_assets.py` / `mdxdown.py` thay đổi.

- Các khối mới trong `_aiw_src\` (Varian, cấp 20, upkeep, Kyrestia / Xavius, Racial Hero, Soul Binder, Gul'dan...) đều nằm trong `patch_map.build()`, nên build từ MapGen tự có đủ; không phải làm gì thêm.
- `cm_layer` áp dụng bản ghi object **theo từng trường** khi MapGen đã đổi chính bản ghi đó (in `merged`), để thay đổi của cả hai bên đều còn (ví dụ `I160`: lớp đổi "rơi khi chết", MapGen đổi tooltip).
- **TestSandbox** cũng qua `tight.py` trước khi đóng gói và không đi qua lớp AIW: `testmap.py` gọi `_aiw_src\build_sandbox.py` (cm_layer → `vw` → `lv` → `kx` → `bz` → `gd` → `dn` → `ss` → `dm` → `rc`), rồi cũng chép sandbox vào hai thư mục backup.
- Chỉ ra đường dẫn khác (`build_map.py river out.w3x`) hoặc `--clean` thì backup **không** bị chép lại.
- Đã kiểm tra (2026-12-02): build từ MapGen và `install_all.py ..\backup_before_aiw` trên cùng máy cho **12 map + TestSandbox giống từng byte**.

## 7. Chưa kiểm chứng

HUD của 9 tộc (2026-12-27) **chưa xem trong game**: đồng hồ ngày đêm cùng tám đèn giờ, tấm che túi đồ khi chọn nhà hay lính, bốn nút trên cùng khi rê chuột, khung sau khi tải ván đã lưu, màn hình rộng hơn 16:9.

Máy chơi Void / Highborne (2026-12-23) đã được người chơi thử trong game: sảnh cho đổi Handicap của ô máy, máy xây, đào mỏ và đánh được. **Chưa thử lại trong game** ba chỗ sửa sau trận đó: hồi sinh tướng Strength đã chết, không xếp lệnh sau một nghiên cứu dài, luyện Servant quá con thứ 8.
Naga, Nerubian và High Elf (2026-12-26) **chưa thử trong game** chút nào, mới kiểm tra bằng ván mô phỏng và trình dựng hình riêng. Cần xem trong game: ánh sáng, hoạt ảnh, chân dung và cỡ của các model đổi từ bản Reforged; mặt nước ngập, nằm ẩn và lặn; xiềng nô lệ; Tender chui vào nhà, trứng và đường hầm; phúc lành mặt trời khi trời tối và Captive Sun; cân bằng giữa các tộc; máy chơi; độ mượt khi nhiều quân mới cùng trên màn hình; thời gian tải map 100 MB; năm altar và hai căn cứ mới trong TestSandbox. Cánh cổng đã sửa của các nhà Highborne cũng chưa xem lại trong game.
Phép ngủ của Ysera và Seduction (2026-12-26) đã sửa dữ liệu nhưng **chưa thử trong game**; map thử `(4)SleepTest` tự đo.
Arcane Explosion của Highborne Magister (2026-12-23) đã sửa model gây văng nhưng **chưa dùng lại trong game**.
14 nhà mới của Void (2026-12-23) mới xem bằng trình dựng hình riêng, **chưa xem trong game**: ánh sáng, hoạt ảnh xây / nâng cấp / sập, chân dung, điểm bắn của Void Bunker và độ mượt khi nhiều nhà cùng trên màn hình.
16 unit và tướng của Void (2026-12-23) cũng vậy: ánh sáng trên thân, chân dung, hạt sáng, cảnh chết và cái xác, độ mượt khi một đội quân lớn cùng trên màn hình **chưa xem trong game**.
Việc ra lệnh trực tiếp cho unit sau pha giao tranh và hero Count of Death **chưa được test trong game đầy đủ**; build chỉ đảm bảo script qua pjass và bản dựng lại giống từng byte.
Khối Kyrestia / Xavius (2026-12-02) cũng **chưa test trong game**: chỉ qua `jasscheck`. Các điểm dựa trên hiểu biết về engine mà chưa thử: aura Endurance âm chỉ nhắm "self" (Terrified), key `MaxUnitSpeed` trong `war3mapMisc.txt`, boss Neutral Hostile dùng skill theo lệnh từ code.
Keleseth với bộ skill Gul'dan (2026-12-02) cũng **chưa test trong game**: chỉ qua pjass thật. Các điểm dựa trên hiểu biết về engine mà chưa thử: lúc sự kiện `SPELL_EFFECT` của Dark Ritual chạy thì mục tiêu còn sống (nếu không, code dùng máu đã lưu lúc `SPELL_CAST`), lệnh `stop` trong `SPELL_CAST` huỷ cast mà không tốn mana / hồi chiêu, Flame Strike với hiệu ứng rỗng và sát thương 0 vẫn chạy sự kiện, đổi `Ocr1` / `Ocr2` của skill chí mạng bằng `BlzSetAbilityRealLevelField` lúc bắt đầu đòn đánh có tác dụng ngay cho đòn đó (Betrayer).
