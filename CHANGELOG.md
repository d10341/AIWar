# Changelog

## 2026-11-30

### Há»‡ thá»‘ng AI (AIW) â€” cÃ i vÃ o cáº£ 12 map 6v6
- Thay AMAI báº±ng há»‡ thá»‘ng AIW: script `.ai` tÃ¹y chá»‰nh cho 4 tá»™c (human/orc/undead/elf, ná»n Blizzard 1.31) + "AW" commander trong `war3map.j`.
- Äáº§u game AI Ä‘i creep cÃ¹ng captain; sang giai Ä‘oáº¡n giao tranh (Insane 220s, Normal 380s, Easy 600s) commander gá»­i `CommandAI 7010`, script AI bá» captain vÃ  commander ra lá»‡nh trá»±c tiáº¿p tá»«ng unit (RemoveGuardPosition + attack-move).
  - LÃ½ do: captain cá»§a engine tá»± quay vá» nhÃ  khi bá»‹ re-form hoáº·c khÃ´ng tÃ¬m Ä‘Æ°á»£c Ä‘Æ°á»ng tá»›i Ä‘iá»ƒm Ä‘Ã­ch, nÃªn cÃ¡ch hÃ nh quÃ¢n báº±ng captain khÃ´ng bao giá» tá»›i Ä‘Æ°á»£c Ä‘á»‹ch.
- ThÃªm: focus-fire micro (`-cmd micro`), ally help, feint/bait (Insane), cÆ°á»›p vault báº±ng nhÃ³m khÃ´ng máº¡nh nháº¥t, virtual shop, AI tháº¥y toÃ n báº£n Ä‘á»“, tráº§n food 300 (FoodCeiling trong `war3mapMisc` + trigger).
- Giá»›i háº¡n sá»‘ hero theo cáº¥p town hall cho má»i nguá»“n hero (`hl_code.j`).
- `install_all.py` build tá»« backup sáº¡ch, cháº¡y pjass vÃ  kiá»ƒm tra má»i target cá»§a `ExecuteFunc` cÃ³ tá»“n táº¡i.

### Hero: Denathrius â†’ "Count of Death" (H0DN)
- Q **Grave Call** (passive): xÃ¡c cháº¿t há»“i sinh thÃ nh skeleton.
- W **Legion of the Dead** (passive): thÃªm sÃ¡t thÆ°Æ¡ng theo sá»‘ quÃ¢n undead cá»§a mÃ¬nh á»Ÿ gáº§n (Ä‘áº§u tiÃªn +2/3/4, má»—i con sau x0.9).
- E **Dominion of Death** (aura): Ä‘á»“ng minh undead Ä‘Æ°á»£c +damage/+attack speed.
- R **Reap** (target, 120s): giáº¿t má»¥c tiÃªu cáº¥p tháº¥p hÆ¡n; cáº¥p báº±ng / cao hÆ¡n thÃ¬ hÃºt 50% / 10% mÃ¡u.
- Cáº­p nháº­t báº£ng AI (chOrd/chKind) cho 4 skill má»›i.
- Pipeline má»›i: `dn_data.py` + `tools/w3a.py` (Ä‘á»c/ghi w3a khÃ´ng máº¥t dá»¯ liá»‡u), `dn_code.j`, `dn_globals.j`, `patch_denathrius()` trong `patch_map.py`.

### Tráº¡ng thÃ¡i
- Thay Ä‘á»•i hero vÃ  viá»‡c ra lá»‡nh trá»±c tiáº¿p cho unit **chÆ°a Ä‘Æ°á»£c test trong game Ä‘áº§y Ä‘á»§**.
- Repo chá»‰ chá»©a source/scripts; file `.w3x` vÃ  thÆ° má»¥c backup bá»‹ bá» qua qua `.gitignore` (quÃ¡ náº·ng).

