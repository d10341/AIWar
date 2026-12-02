# Cách build AIW (AIWar) vào map

Tài liệu này mô tả cách các map `(12)*_6v6_AI.w3x` được tạo ra từ map gốc, để bạn build lại hoặc dùng ở nơi khác.
Đã kiểm tra: build lại từ `backup_before_aiw` cho ra **12 map giống từng byte** với các map hiện tại trong repo.

## 1. Cần gì

| Thứ cần | Chi tiết |
|---|---|
| Python 3 | Chỉ dùng thư viện chuẩn (`struct`, `zlib`, `bz2`, `re`...), không cần `pip install`. |
| Map gốc **chưa vá** | 12 file `(12)*_6v6_AI.w3x` trước khi cài AIW (trên máy gốc: `backup_before_aiw\`). **Không nằm trong repo** (khoảng 263 MB). Map đã vá sẽ báo lỗi `already patched`. |
| pjass (không bắt buộc) | Trình kiểm tra cú pháp JASS đi kèm game 1.31 (`JassHelper\pjass.exe`). Đặt biến `AIW_PJASS` hoặc để `pjass` trong PATH. Không có pjass thì script được kiểm bằng `MapGen\jasscheck.py` (bộ kiểm cú pháp + kiểu kiểu pjass, dùng `ref_131`); không có cả MapGen thì bước này bị bỏ qua. |
| `_aiw_src\assets\` (có trong repo) | Bản sao **8 file** model/texture/icon được import vào map: `GodEmperor.mdx` (Emperor) và 7 file của Xavius (`war3mapImported\KX\*`, 2 icon `BTN/DISBTN_EyeOfShadows`). Lưu nguyên gốc (chưa `retexture`), đường dẫn bên trong = đường dẫn trong map. `kx_data.py` / `vw_data.py` đọc ở đây **trước**, nên máy nào clone repo về cũng build ra map đủ model mà không cần `Skill\` / `Model\`. |
| `Skill\` (không bắt buộc) | Các map skill người dùng tải về (`Dark Possession v1.0`, `Dark Matter v2.1`; thư mục bị gitignore). Chỉ dùng khi `assets\` thiếu file, hoặc để chạy `vendor_assets.py`. |
| `Model\Emperor of Mankind\GodEmperor.mdx` (không bắt buộc) | Model của Emperor (thư mục `\Model` bị gitignore). Chỉ dùng khi `assets\` thiếu file, hoặc để chạy `vendor_assets.py`. |

Đổi / thêm model: đặt file tải về vào `Model\` / `Skill\`, sửa `vw_data.py` / `kx_data.FILES` nếu là file mới, chạy `python -I vendor_assets.py` (chép lại vào `assets\`), rồi build và commit cả `assets\`. Nếu thiếu cả `assets\` lẫn `Skill\`/`Model\` thì build chỉ in `note: ... missing` và map dùng model có sẵn của game — đừng commit map build ra kiểu đó.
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

Build một map riêng, có thêm nhãn trước tên lobby:

```powershell
python -I gen_ai.py                       # tạo out\human.ai, orc.ai, undead.ai, elf.ai
python -I patch_map.py <map gốc.w3x> <map ra.w3x> "[AIW test]"
```

## 3. Pipeline làm gì

`install_all.py` chạy lần lượt:

1. **`gen_ai.py`** — sinh `out\<race>.ai` (human/orc/undead/elf) từ AI chủng tộc gốc của Blizzard 1.31 (`ref_131\*_ai.txt`, `common.ai`).
   Giữ build order và skill hero của Blizzard; thay luồng tấn công bằng `AIW_Attack` (nghe lệnh commander qua `CommandAI`) và thêm `AIW_Extra` (farm trước supply, thêm nhà sản xuất, quân tăng theo thời gian và tiền).
2. **`patch_map.build()`** cho từng map:
   - đọc MPQ bằng `tools\mpq.py`, lấy `war3map.j`;
   - `patch_script()` chèn vào script của map: `aw_globals.j` + `dn_globals.j` + `vw_globals.j` (biến global), `aw_code.j` (AW team commander), `hl_code.j` (giới hạn hero theo cấp town hall), `dn_code.j` (spell Denathrius), `vw_code.j` (Varian: Regal Presence + khảo nghiệm Emperor of Mankind); sửa các điểm nối bằng thay chuỗi có kiểm tra (`sub1` — mỗi anchor phải xuất hiện đúng 1 lần, nếu không sẽ dừng);
   - `//@@ITEMS@@` được thay bằng danh sách item shop lấy từ `war3map.w3t` (`tools\w3t.py`);
   - đặt `FOOD_CAP_CEILING` 300 và thêm `war3mapMisc.txt` (`FoodCeiling=300`);
   - `dn_data.apply()` sửa `war3map.w3a` (ability) và `war3map.w3u` (unit) qua `tools\w3a.py` (đọc/ghi lossless) — hero Denathrius → Count of Death;
   - `vw_data.apply()` sửa `war3map.w3a`, `war3map.w3u`, `war3map.w3t` (item) và `war3map.imp` qua `tools\w3a.py` + `tools\w3o.py` — Varian Wrynn (tên, nội tại), 7 unit Emperor of Mankind, 7 đồ Heart/Soul of Mankind; thêm luôn `war3mapImported\GodEmperor.mdx` từ `Model\Emperor of Mankind\`;
   - `kx_data.apply()` sửa `war3map.w3a`, `war3map.w3u`, `war3map.w3h` (buff) và `war3map.imp` — Kyrestia (đánh lan, Guardian, khảo nghiệm cấp 10) và Xavius (bộ skill mới, Lord of the Night, khảo nghiệm cấp 10); thêm model của 3 spell từ `Skill\` vào `war3mapImported\KX\` (texture được đổi đường dẫn sang đó để không đè texture của game); `war3mapMisc.txt` có thêm `MaxUnitSpeed=700`;
   - thêm `Scripts\human.ai`, `orc.ai`, `undead.ai`, `elf.ai` từ `out\`;
   - ghi MPQ mới bằng `tools\mpqwrite.py` (giữ nguyên các file khác).
3. **Kiểm tra** `last_war3map.j` (script vừa ghi): pjass phải báo `Parse successful`, và mọi `ExecuteFunc("X")` phải có `function X`.
   Cả hai kiểm tra đều cần: pjass **không** bắt lỗi ExecuteFunc thiếu target, và `force` là tên kiểu dành riêng của JASS nên không được đặt làm tên biến.

## 4. Các file

```
_aiw_src/
  install_all.py     build tất cả map + kiểm tra (điểm vào chính)
  patch_map.py       vá một map (script, object data, .ai, misc)
  gen_ai.py          sinh Scripts\<race>.ai
  out/*.ai           kết quả của gen_ai.py (đã commit để tiện xem)
  aw_globals.j       biến global của commander
  aw_code.j          AW: team commander (hành quân, focus-fire, feint, shop ảo, tầm nhìn...)
  hl_code.j          giới hạn số hero theo town hall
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
  last_war3map.j     script đã vá của map build cuối (để đọc/diff, không phải input)
  assets/            bản sao model/texture/icon import vào map (thay cho ..\Model, ..\Skill bị gitignore)
  vendor_assets.py   chép lại assets/ từ ..\Model và các map trong ..\Skill
  ref_131/           file tham chiếu Blizzard 1.31 (common.j, Blizzard.j, common.ai, *_ai.txt)
  tools/             mpq.py (đọc), mpqwrite.py (ghi), w3a.py, w3o.py (w3u/w3t lossless), w3t.py, casc.py
```

## 4b. AIW-build-kit

`AIW-build-kit\` (và `AIW-build-kit.zip`) là bản sao mang đi được của phần AIW: `_aiw_src\` (mọi file git đang theo dõi, kể cả `assets\`) + `BUILD.md` + `CHANGELOG.md`. Kit build được độc lập (`cd AIW-build-kit\_aiw_src; python -I install_all.py <map gốc> <thư mục xuất>`); không có `MapGen\` bên cạnh nên không có jasscheck. Sau mỗi lần sửa `_aiw_src\`, chép lại vào kit và làm lại zip, nếu không kit sẽ cũ dần:

```powershell
git ls-files _aiw_src | ForEach-Object { $d = "AIW-build-kit\" + $_; New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null; Copy-Item $_ $d -Force }
Copy-Item BUILD.md, CHANGELOG.md AIW-build-kit\ -Force
```

## 5. Sửa đổi thường gặp

- **Đổi hành vi AI** (build order, quân, thời điểm giao tranh): sửa `gen_ai.py` (phần `.ai`) hoặc `aw_code.j` (commander), rồi chạy lại `install_all.py`.
- **Quy tắc tướng thường:** Q/W/E tối đa 3 cấp, R 1 cấp. Đổi skill của tướng nào thì kiểm tra cả bảng AI `chAb/chLvMax/chLvReq` (ví dụ `patch_lichking()`).
- **Bảng skill AI của Yrel** (kit kiểu Taric trong MapGen) được sửa bởi `patch_yrel()` trong `patch_map.py`; đổi skill của Yrel thì sửa cả chỗ này.
- **Đổi hero / skill**: theo mẫu Denathrius — object data trong `dn_data.py`, logic trong `dn_code.j`, nối vào script bằng `patch_denathrius()` trong `patch_map.py`. Giữ nguyên id ability để `uhab` của hero và bảng AI (`chOrd/chKind`) vẫn đúng.
- **Thêm unit / item mới** (không chỉ sửa cái có sẵn): theo mẫu Varian — `vw_data.py` dùng `tools\w3o.py` (`new_object`, `set_field`) cho `war3map.w3u` / `war3map.w3t`, `tools\w3a.py` (`new_ability`) cho `war3map.w3a`, và `imp_add()` + một entry trong `replace` của `patch_map.build()` cho model import. Chọn id chưa dùng (xem `_order` của bản parse) rồi chạy lại `install_all.py`.
- **Chỉnh khảo nghiệm Emperor of Mankind** (máu, sát thương, tốc đánh, giáp, thoại, phần thưởng): bảng `TIERS` và `HEARTS` ở đầu `vw_data.py` là nguồn duy nhất — tooltip, unit, item và bảng `VW_Data` trong script đều sinh ra từ đó. Sửa xong chạy `install_all.py` (12 map) **và** `vw_sandbox.py` (TestSandbox).
- **Đổi thời điểm giao tranh** (Insane 220s, Normal 380s, Easy 600s) hoặc trần food: tìm trong `aw_code.j` / `patch_map.py` (`FoodCeiling`, `FOOD_CAP_CEILING`).
- **Chỉnh Kyrestia / Xavius** (đánh lan, bán kính, giáp, chí mạng, sát thương của 3 spell, tốc độ ban đêm...): mọi con số nằm ở đầu `kx_data.py` — tooltip, object data và bảng `KX_Data` / các giá trị `@...@` trong `kx_code.j` đều sinh ra từ đó. Id ability của Xavius giữ nguyên (`A0H1..A0H4`) nên `uhab` và bảng AI vẫn khớp; bảng AI của W/R được sửa trong `kx_data.patch_ai()`. Sửa xong chạy `install_all.py` (12 map) **và** `kx_sandbox.py` (TestSandbox — script này vá đè lên sandbox hiện tại, nên muốn chạy lại thì build lại sandbox từ MapGen rồi chạy `vw_sandbox.py`, `lv_sandbox.py`, `kx_sandbox.py`).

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
| 3. AIW | `_aiw_src\build_one.py` → `patch_map.build()` + kiểm tra | `<map>` ở gốc repo |

- `cm_layer` là phần đã biến map MapGen thành `backup_before_aiw` (AI Commander `CM_/CH_/Nav_`, Vault Key rơi xuống đất, Jan-xi và Mor'Ladim làm lại, text help). Mã nguồn gốc của phần này không có trong repo, nên nó được ghi lại thành patch: 30 chỗ sửa `war3map.j` (tìm theo các dòng xung quanh), bảng `Nav_Rows` riêng từng map (`cm_layer\nav\`), và các bản ghi w3u/w3a/w3t đã đổi (`objects.json`). TestSandbox chỉ nhận phần hero (`sandbox_script.json`, `sandbox_objects.json`).
- `python -I cm_layer.py check`: áp lên `backup_original` rồi so với `backup_before_aiw` (đã đạt cả 12 map).
- Đã kiểm tra: build lại cả 12 map từ MapGen cho ra file **giống từng byte** với map đã commit. TestSandbox giống mọi file bên trong, chỉ `(listfile)` khác một dòng.
- Nếu sửa MapGen chạm đúng chỗ `cm_layer` sửa, build sẽ dừng với `script edit N does not fit`, hoặc in cảnh báo khi một bản ghi object bị cả hai cùng đổi (bản của `cm_layer` thắng). `Nav_Rows` được tính cho địa hình hiện tại; nếu đổi bố cục map thì bảng đó sẽ cũ.
- `python build_map.py <variant> --clean`: chỉ ghi map gốc của MapGen.

TestSandbox không đi qua lớp AIW: sau `python testmap.py` phải vá lần lượt `_aiw_src\vw_sandbox.py`, `lv_sandbox.py`, `kx_sandbox.py`.

## 7. Chưa kiểm chứng

Việc ra lệnh trực tiếp cho unit sau pha giao tranh và hero Count of Death **chưa được test trong game đầy đủ**; build chỉ đảm bảo script qua pjass và bản dựng lại giống từng byte.
Khối Kyrestia / Xavius (2026-12-02) cũng **chưa test trong game**: chỉ qua `jasscheck`. Các điểm dựa trên hiểu biết về engine mà chưa thử: aura Endurance âm chỉ nhắm "self" (Terrified), key `MaxUnitSpeed` trong `war3mapMisc.txt`, boss Neutral Hostile dùng skill theo lệnh từ code.
