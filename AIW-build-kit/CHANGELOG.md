# Changelog

## 2026-11-30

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
- Repo chứa source/scripts và các map `.w3x` hiện tại; thư mục backup bị bỏ qua qua `.gitignore` (quá nặng).
