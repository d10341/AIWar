# Changelog

## 2027-01-01

### Map lên GitHub theo từng mảnh: hết vướng mức 100 MB, máy khác ghép lại bằng một lần bấm

Mỗi map hoàn chỉnh đã nặng 103,8 đến 104,5 triệu byte và Great River chỉ còn cách mức GitHub từ chối 0,39 triệu. Vì vậy **13 map hoàn chỉnh không còn nằm trên GitHub**. Thay vào đó repo có thư mục `map_parts\`: từng file bên trong map, mỗi file một mảnh, kèm danh sách mảnh của từng map. 13 map dùng chung gần hết hình và âm thanh, nên cả kho chỉ bằng khoảng một map.

| | Trước | Bây giờ |
|---|---|---|
| Phần map trong mỗi commit | Cả 13 map, 1.355 triệu byte, cộng dần vào kho git (trên máy này đã 62 GB) | Chỉ những mảnh thay đổi. Đợt sửa model Naga hôm nay, nếu theo cách này, là 14,8 triệu byte |
| Toàn bộ file trong repo | 2.255 triệu byte | 1.016 triệu byte |
| File lớn nhất của phần map | 104,5 triệu byte | 1,36 triệu byte |
| Giới hạn cho một map | 100 MB của GitHub | Mức của game: 128 MB từ bản 1.27b |

**Ở máy khác:** `git pull`, rồi bấm đúp **`GhepMap.bat`** ở thư mục gốc. Vài giây sau đủ 13 map, mỗi map được so mã với bản gốc; map nào đã đúng thì bỏ qua. Chỉ cần Windows, không cần Python hay game. Lần pull đầu tiên sau thay đổi này, 13 map trong thư mục sẽ biến mất vì git không giữ chúng nữa; bấm `GhepMap.bat` là chúng trở lại. Sau mỗi lần pull bản mới cũng phải bấm, nếu không thì vẫn đang chơi map cũ. Máy chưa có repo nên dùng `git clone --depth 1`: chỉ tải bản mới nhất thay vì cả lịch sử hàng chục GB, vẫn commit, push và pull bình thường.

**Build từ nguồn ở máy khác** giờ cũng không cần map có sẵn. Trước đây máy không có Pillow phải lấy ảnh đã thu gọn từ 13 map trong repo, thiếu chúng thì map ra nặng 116,7 triệu byte. Ngoài ra mỗi bản Python nén ra khác nhau (Python 3.14 dùng thư viện nén mới), nên map khác byte dù nội dung như nhau, tức là chơi mạng LAN phải tải lại map của nhau. Giờ cả dạng nén lẫn ảnh và model đã thu gọn đều lấy từ `map_parts\`, nên máy nào build cũng ra đúng bản đã phát hành.

**13 map không đổi một byte nào**, không cần chơi thử lại.

Sau mỗi lần build, `install_all.py`, `build_map.py` và `testmap.py` tự chia map mới thành mảnh và bỏ mảnh không còn dùng. Lỗi `TOO BIG FOR GITHUB` không còn nữa; map nào quá 128 MB thì build in một dòng nhắc thử trong game trước. Số map build cùng lúc giờ cũng theo RAM còn trống (mỗi map cần khoảng 1,7 GB), trước đây luôn là 4.

Đã kiểm tra:

- Ghép 13 map từ mảnh mất 2 giây, giống từng byte bản gốc.
- Hai repo nháp đóng vai hai máy: máy kia đang giữ map cũ, `git pull`, map biến mất, bấm `GhepMap.bat`, 13 map đúng, git không báo thay đổi gì.
- Bản sao không có game, thư mục model, Pillow và map sẵn, chạy bằng **Python 3.13**: build đủ 13 map trong 6 phút, giống từng byte bản phát hành (làm bằng Python 3.14).
- Cũng bản sao như vậy, đổi một ảnh và một model của Naga rồi build một map: trong map chỉ hai file đó khác, kho mảnh tự cập nhật và ghép lại đúng map vừa build.
- Thiếu một mảnh, hỏng một bit, map đang bị chương trình khác mở, thư mục có dấu tiếng Việt và ký tự `&`: báo đúng lỗi hoặc chạy đúng, map cũ không mất.

Chưa thử trên một máy khác thật.

Nguồn về mức của game: https://warcraft.wiki.gg/wiki/Warcraft_III/Patch_1.27b (8 MB lên 128 MB). Một bài trên diễn đàn Blizzard dẫn lời nhân viên rằng các bản sau đã là 256 MB (https://us.forums.blizzard.com/en/warcraft3/t/is-the-size-of-custom-map-still-limited-to-128mb-or-bigger/7137), chưa thử trên 1.31.

Code: `GhepMap.bat`, `tools\ghep_map.ps1`, `tools\mapparts.py`, `tools\mpqpack.py`, `tight.py`, `install_all.py`, `build_one.py`, `build_sandbox.py`; hướng dẫn cho máy khác ở `BUILD.md` mục 4b.

### Naga: sửa các model lỗi, Siren một đuôi cùng kiểu Lady Vashj

Người chơi gửi hai ảnh chụp: nhà chính cấp 3 của Naga vỡ thành các tấm và dải, và Siren có ba đuôi, thứ chỉ nữ hoàng mới được có. Cả tộc được soi lại từng model: 16 lính và tướng, 14 nhà, 3 vật triệu hồi, 39 hiệu ứng.

| Model | Lỗi | Bây giờ |
|---|---|---|
| **Nhà chính cấp 2 và 3** (Queen's Court, Eternal Palace) | Tường, mái vỡ thành các tấm và dải kéo lung tung | Hiện đủ hình |
| **Naga Siren** | Ba đuôi như Queen Azshara | Thân Zarjira như Lady Vashj: **một đuôi có vây**, bốn tay, da tím. Khác Vashj ở mào vây hồng, hai quạt vây sau vai, trượng san hô ngọc trai; không tóc rắn, không vương miện, không cung |
| **Mur'gul Slave, Mur'gul Reaver** | Không có mặt, màng vây to che cả người | Dựng lại: đầu to có mặt nạ sừng và mắt cá, tay chân có màng, lưng gai; Slave đeo gông, Reaver mặc giáp vỏ ốc và sọ. Xương và động tác vẫn của game |
| **High Warlord Naj'entus** | Không có mặt; thiếu vỏ gai trên vai, càng tay phải, đai, áo choàng | Đủ như model gốc |
| **Coral Gardener** | Không có mặt; thiếu gai đầu và đai | Đủ |
| **Mind Flayer** | Thiếu ba dải xúc tu quanh mắt | Đủ |
| **Snap Dragon** | Bốn vây bay lơ lửng cạnh chân, sừng gần như rời khỏi mũi | Vây mọc ra từ chân, sừng liền vào mũi |
| **Dragon Turtle** | Mép mai đè lên cổ, ô mai bệt | Mép mai uốn lên trên cổ, mỗi ô có vân năm |
| **Waverider** | Ô chân dung bị vây của thú cưỡi che mất mặt; chết không có tiếng | Thấy rõ mặt; có tiếng chết |
| **Couatl** | Chết không có tiếng | Có tiếng chết của rắn bay |
| **Mắt** của Tentacle Spy, Old One, Touch of N'Zoth, Confusion và cầu phép của Mind Flayer | Mí mắt dán nhầm trang hình mái ngói | Mí da tím như các xúc tu quanh nó |
| **Lady Vashj** | Chết dưới nước thì dao và cung treo lơ lửng | Nằm xuống đáy cùng cô ấy |

**Vì sao nhà vỡ:** game 1.31 không vẽ nổi một lưới có quá nhiều góc tam giác, khi đó nó dùng nhầm danh sách của lưới đứng trước (tìm ra bằng cách vẽ lại nhà ở đúng góc máy của ảnh chụp). Nhà chính cấp 2 và 3 có lưới hơn 52.000 góc. Giờ bước đóng gói tự cắt mọi lưới dài hơn 30.000 góc thành nhiều lưới, hình và hoạt ảnh giữ nguyên. Việc này cũng cắt lưới của 23 model thuộc các tộc khác, trong đó 13 model dài tới mức có thể cũng đã vẽ hỏng (Crystal Bombard, Sanctum of Artifice, Dath'Remar, Spire of Eternity, Warden, Palace of Zin-Azshari, Nethershrine, Dark Shrine, Shatter Spire, Great Rift, Bastion of Lament, Altar of the Abyss, Xal'atath Voidflame).

**Vì sao thiếu bộ phận:** file Reforged đánh dấu một số lưới là "hiện ở mọi khoảng cách", và bộ chuyển đổi bỏ qua chúng. Giờ còn sót phần nào thì nó dừng lại báo lỗi.

**Chỉ số, phép, giá không đổi.** Riêng Siren: quả cầu bay ra từ bàn tay của model mới, và rời tay ở giây 0,53 cho khớp động tác.

**Dung lượng:** model mới nặng thêm gần nửa triệu byte, nên 15 ảnh chỉ nhà cửa và Progenitor mặc đã bỏ mức mịn nhất, mức mà lúc phóng gần nhất trên màn hình 2560×1440 cũng không hiện ra; các mức còn lại của ảnh nhà cửa giữ nguyên từng điểm. Mười ba map nặng từ 103,81 đến 104,47 triệu byte, mỗi map nhẹ hơn bản trước 0,03 triệu; Great River còn cách mức GitHub nhận 0,39 triệu byte.

Đã kiểm tra ngoài game: vẽ thử từng model lấy ra từ map đã build, đủ mọi động tác trên cạn và khi bơi; mọi model trong 13 map đạt kiểm tra định dạng; mã script không đổi một dòng, trong bảng đơn vị chỉ Siren khác; dựng thử trên bản sao không có game và thư mục model thì ra map giống từng byte. **Chưa xem trong game.**

Map thử: `AIWarDebug\(12)GreatRiver_NG4.w3x`. Ảnh trước và sau: `AIWarDebug\NG4_model_Naga.png`; Siren, Vashj và nữ hoàng cạnh nhau: `AIWarDebug\NG4_Siren_Vashj_Azshara.png`.

Trên máy không có model Mur'gul nhiều chi tiết nào, nên hai con này ghép từ bộ phận của Naga lord.

Nguồn: Zarjira Re-Reforged của InsaneMonster và Ardenaso (https://www.hiveworkshop.com/threads/zarjira-re-reforged.330076/), mào vây từ Queen Azshara của Varendis, bộ phận Mur'gul, Naj'entus và Coral Gardener từ Naga lord của Mr Ogre man.

Code: `rf_siren.py`, `rf_murgul.py`, `rf_naga.py`, `rf_vashj.py`, `rf_shot.py`, `rf_kit.py`, `rf_elf.py`, `ng_fx.py`, `ng_ward.py`, `ng_assets.py`, `ng_data.py`, `ng_debug.py`, `tight.py`, `MapGen\mdxlong.py`, `MapGen\mdxstrict.py`.

### Naga: Lady Vashj có model mới, một đuôi, tóc rắn như Zarjira

Người chơi thấy tóc rắn cũ quá xấu, và ba đuôi làm Lady Vashj giống Queen Azshara. Model mới vẫn theo kiểu cũ (da xanh, bụng trắng băng, giáp vàng khảm màu đội, vây cam, cung) nhưng dựng trên thân của **Zarjira Re-Reforged**.

| | Trước | Bây giờ |
|---|---|---|
| Đuôi | Ba đuôi, chung thân với Queen Azshara | Một đuôi dài có vây, bụng xếp vảy |
| Tóc | Rắn vẽ bằng script, xanh lá, trơn | Rắn của Zarjira: đầu há miệng có nanh, vòng vàng ở cổ, hai lọn bên má |
| Mặt | Dùng lại mặt của Azshara | Mặt riêng, mắt hổ phách, vết sẫm quanh mắt |
| Giáp | Vài mảnh vàng trơn | Vương miện, giáp vai, vòng cổ, vòng tay, thắt lưng chạm hoa văn; tấm hông khảm màu đội |
| Vũ khí | Cung san hô cứng, không uốn | Cung vàng chạm trổ, hai đầu là hai đầu rắn, cánh cung và dây biết uốn; ống tên trên lưng; tay dưới cầm đao cong |
| Đòn bắn | Vung cung như vung trượng, dây không kéo | Kéo dây tới má, buông tên, với tay ra ống tên, lắp mũi mới. Có cả bản khi bơi |

Nút tướng và chân dung vẽ lại theo model mới. **Chiêu, chỉ số, tầm, tốc đánh không đổi;** chỉ chỗ mũi tên bay ra dời theo cây cung mới. Lady Vashj của Highborne và Vashj trong khảo nghiệm Lich King không đổi.

Model gốc không có động tác bắn (tác giả đã bỏ), nên động tác được tính bằng script từ thế đứng sẵn sàng của chính model. Mẫu gốc còn phát hai tiếng chết cùng lúc, bản này chỉ giữ tiếng Sea Witch.

Đã kiểm tra ngoài game: vẽ thử đủ mọi hoạt ảnh trên cạn và khi bơi, tay kéo luôn dính dây cung; model đạt kiểm tra định dạng; 13 map không lỗi script, và ngoài Lady Vashj không file nào khác đổi; dựng thử trên bản sao không có game và thư mục model thì ra map giống từng byte. **Chưa xem trong game.**

Map thử: `AIWarDebug\(12)GreatRiver_NG3.w3x` (gõ `-vunit HG01`, chọn tướng, gõ `-vlvl 10`). Ảnh trước và sau: `AIWarDebug\NG3_Lady_Vashj.png`.

Mười ba map nặng từ 103,84 đến 104,49 triệu byte, mỗi map thêm khoảng 0,04 triệu; map nặng nhất (Great River) còn cách mức GitHub nhận 0,36 triệu.

Nguồn: Zarjira Re-Reforged của InsaneMonster và Ardenaso (https://www.hiveworkshop.com/threads/zarjira-re-reforged.330076/), dùng tự do khi ghi tên tác giả; tấm hông từ model Queen Azshara của Varendis như trước.

Code: `rf_vashj.py` (màu, giáp, vũ khí), `rf_shot.py` (động tác bắn), `rf_naga.py`, `ng_assets.py`, `ng_data.py`, `ng_debug.py`.

### Highborne: hiệu ứng mới cho 16 chiêu của bốn tướng, 16 biểu tượng kiểu Warcraft III gốc

Người chơi thấy hiệu ứng của bốn tướng Highborne chưa đủ lộng lẫy, và muốn bộ biểu tượng giống kiểu tướng Warcraft III gốc. Bản thiết kế được duyệt ngày 30-12 (`AIWarDebug\Highborne_thiet_ke.html`). **Sát thương, thời gian, tầm và phím không đổi.**

Mỗi tướng có một màu và một con dấu riêng. Con dấu in xuống đất rộng đúng bằng vùng phép chạm tới, nên nhìn là biết đứng đâu thì trúng.

| Tướng | Phím | Chiêu | Nhìn thấy gì |
|---|---|---|---|
| **Jarod** (bạc trăng, lam đêm) | Q | Under Arrest | Glaive bay trong vầng trăng rồi cắm giữa con dấu của đội tuần. Xích trải trên mặt đất, giãn ra và gập lại theo bước kẻ bị bắt; hai vòng xích quanh người, trăng khuyết trên đầu. Niệm phép thì trăng lóe và xích siết lại |
| | W | Round of the Watch | Glaive quay trong đĩa trăng tròn, kéo dải ánh trăng và lông cú; trăng tròn lóe ở chỗ quay đầu; vết chém hình lưỡi liềm trên từng kẻ trúng |
| | E | On My Mark | Ba lưỡi liềm khép vào mục tiêu, tên của cung thủ lao tới như sao chổi bạc, mũi cuối làm dấu vỡ thành sao |
| | R | The Night Patrol | Trăng khổng lồ mọc sau lưng Jarod, màn đêm đầy sao phủ xuống đường phi, kỵ binh để lại vệt sáng và dấu chân báo rồi tan thành bụi trăng |
| **Vashj** (hồng tím, vàng) | Q | Out of Favour | Mũi tên vàng hồng có đuôi lông công; vương miện nứt đôi rơi cánh hồng trên đầu kẻ trúng, tới khi hồi máu được lại |
| | W | The Queen's Mirror | Gương bầu dục khung vàng mọc lên sau hình phản chiếu, mặt gương lóe mỗi lần bắn, hết giờ thì vỡ |
| | E | Borrowed Splendour | Chiếc quạt ánh sáng hình đuôi công sau lưng, bừng lên khi đòn của địch trượt; sao vàng quay trên đầu kẻ bị choáng ngợp |
| | R | Hall of Mirrors | Sàn hoa mở ra, năm tấm gương cao thành vòng, ánh sáng chạy từ gương này sang gương kia, cuối cùng cả năm cùng vỡ |
| **Dath'Remar** (vàng nắng, lửa) | Q | Wave of the Hand | Bàn tay ánh sáng khổng lồ quét qua vùng trước mặt, kéo quạt tia nắng và lông phượng; ai đập vào tường thì lóe chớp mặt trời |
| | W | Wellspring | Suối có model mới: bồn vàng chạm lộng, tia nước phép màu lam, hoa sen sáng. Sợi sáng nối tới từng đồng minh đang được hồi mana (tối đa tám) |
| | E | Felo'melorn | Mỗi lượt tích là một mặt trời nhỏ bay quanh người, tối đa tám, và lửa trên kiếm lớn dần; đòn xả chém ra một con phượng hoàng lửa, tích càng nhiều càng to |
| | R | Like the Sun | Kiếm cắm xuống đất, cột lửa, mặt trời giữa ba vòng vàng xoay; tranh khảm tám phượng hoàng rộng đúng vùng bị đốt, ba phượng hoàng lửa bay quanh; mỗi lần bùng một vòng lửa chạy ra tận mép |
| **Illidan** (tím ley, lam của Giếng) | Q | Ley Rush | Dòng ley sáng lên trước rồi mới lao; vệt chữ cháy ở lại hơn một giây; chỗ dừng bật ra con dấu dựng đứng và sóng xung kích |
| | W | Hundred Fists | Quạt cánh tay ánh sáng sau lưng, đòn tím và lam xen kẽ, cú móc cuối dựng lên một cột phun năng lượng ley |
| | E | Spellfists | Găng chữ ma pháp trên hai tay, cú thứ ba in con dấu xuống đất và làm pha lê trồi lên |
| | R | Fist of Eternity | Vòng xoáy của Giếng mở ra trên trời, nắm đấm nện xuống giữa vương miện nước, pha lê và tám cột sáng; con dấu cháy trên đất khoảng hai giây |

**Biểu tượng:** 16 hình mới vẽ theo lối tranh sơn dầu của game gốc. Bốn chiêu bị động (On My Mark, Borrowed Splendour, Felo'melorn, Spellfists) không có khung trên bảng lệnh, như chiêu bị động của game gốc; ở bảng học phép thì có khung.

**Khác trước, ngoài phần nhìn:** năm hình phản chiếu của Hall of Mirrors luôn đứng ở năm chỗ cố định quanh Vashj (trước: góc ngẫu nhiên), để ánh sáng chạy đúng từ gương này sang gương kia.

**Mặt đất gồ ghề:** con dấu tự nâng lên theo chỗ đất cao nhất dưới nó (tối đa 30) để không bị đất che mất một phần.

**Giữ cho nhẹ:** kẻ bị kỵ binh tuần đêm xích, và địch bay bị bắt, dùng bản xích gọn hơn. Phần lớn hiệu ứng tự chạy một lần rồi mất, không phải trông chừng.

Mọi hình vẽ, con dấu và model hiệu ứng đều dựng mới bằng script. Bàn tay ánh sáng và các nắm đấm lấy từ bàn tay của chính model Illidan, glaive từ model Jarod. Mười hiệu ứng cũ và bảy biểu tượng cũ không còn ai dùng đã bỏ khỏi map.

Đã kiểm tra ngoài game: mô phỏng đủ 16 chiêu trên map mới và map cũ, sát thương và thời gian giống hệt nhau, không hiệu ứng nào còn sót lại; vẽ thử từng chiêu bằng đúng các model đã vào map; 13 map không lỗi script, đủ mọi hình và model, và ngoài Highborne không tộc nào đổi. **Chưa xem trong game.**

Map thử: `AIWarDebug\(12)GreatRiver_VH6.w3x`. Ảnh xem trước: `AIWarDebug\VH6_hieu_ung.png`. Lệnh mới `-vvashj` và `-vdath` (kèm sáu pháp sư cạn mana để thử suối), cùng `-vjarod`, `-villidan` đã có: mỗi lệnh cho một tướng cấp 10 đủ phép.

Mười ba map nặng từ 103,80 đến 104,45 triệu byte, mỗi map thêm khoảng 0,5 triệu; map nặng nhất (Great River) còn cách mức GitHub nhận 0,40 triệu.

Code: `hb_heroes.j`, `hb_code.j`, `hb_globals.j`, `vd_code.j`, `hb_data.py`, `hb_assets.py`, `hb_lux.py` (chất liệu, bộ khung hiệu ứng), `hb_seals.py` (con dấu và hình), `hb_watch.py`, `hb_glass.py`, `hb_dawn.py`, `hb_ley.py` (mỗi tướng một file), `hb_fists.py`, `hb_icons.py` và `assets\highborne_icons\`, `vh_debug.py`.

## 2026-12-30

### Highborne: Illidan đánh cận chiến bằng nắm đấm ma thuật, Jarod đánh xa bằng glaive

Người chơi muốn Illidan trẻ là một võ sư ma thuật đánh cận chiến, còn Jarod đánh xa, và cả hai có bộ chiêu mới theo lore. Bảy phép cũ bỏ hẳn, Under Arrest làm lại. Phím, vị trí nút, model và giọng nói giữ nguyên.

| | Illidan Stormrage (Spellfist) | Jarod Shadowsong (Captain of the Guard) |
|---|---|---|
| Đòn đánh | Cận chiến, tầm 100 (trước: đánh xa) | Ném glaive, tầm 600 (trước: cận chiến) |
| Chỉ số chính | INT như cũ | AGI (trước: STR) |
| STR / AGI / INT, cộng mỗi cấp | 21 +2,5 / 17 +1,6 / 21 +2,7 | 19 +2,1 / 22 +2,0 / 15 +1,7 |

Số ở cấp 1 / 2 / 3; chỉ số chính cộng thêm sát thương cho mọi phép như các tướng khác.

#### Illidan

| Phím | Chiêu | Tác dụng |
|---|---|---|
| Q | **Ley Rush** | Lao tới 600 / 700 / 800, đấm mọi địch trên đường 70 / 130 / 190. Dừng ở kẻ nào thì kẻ đó choáng 0,75 / 1 / 1,25 giây và Illidan đánh tiếp luôn. 70 mana, hồi 9 / 8 / 7 giây |
| W | **Hundred Fists** | Một tràng bảy cú đấm rồi một cú móc, tổng 120 / 220 / 320. Mục tiêu không làm gì được trong lúc đó, bị hất tung lên trời rồi choáng 1 giây; địch đứng cạnh chịu một nửa. 85 mana, hồi 12 / 11 / 10 giây |
| E | **Spellfists** | Mỗi cú đấm thêm 10 / 18 / 26 sát thương. Sau mỗi phép, ba cú đấm kế tiếp nhanh hơn 50 / 70 / 90%, cú thứ ba làm rung đất: 50 / 85 / 120 quanh đó, địch bị chậm 3 giây |
| R | **Fist of Eternity** | Nhảy lên tới 700 rồi giáng xuống một nắm đấm ánh sáng to như tòa tháp: 350, cộng tới 150 nếu Giếng cho mượn 300 nước. Địch trong tầm 400 văng ra và choáng 1,5 giây (tướng 1 giây). Đang ở trên không thì không gì làm Illidan bị thương. 150 mana, hồi 110 giây |

#### Jarod

| Phím | Chiêu | Tác dụng |
|---|---|---|
| Q | **Under Arrest** | Phóng glaive kèm dây xích ghim địch xuống đất: 80 / 150 / 220 sát thương, trong 4 / 5 / 6 giây nó không đi xa quá 200 khỏi chỗ ghim. Niệm phép khi bị xích thì hỏng phép và ngã 1 / 1,25 / 1,5 giây. 75 mana, hồi 12 giây |
| W | **Round of the Watch** | Glaive lớn bay 800 rồi quay về tay Jarod, dù Jarod đã đi chỗ khác. Mỗi lượt cắt 60 / 100 / 140, và để lộ đường nó bay qua 4 giây. 85 mana, hồi 10 giây |
| E | **On My Mark** | Cứ ba đòn thì một đòn đánh dấu mục tiêu: thêm 12 / 20 / 28 sát thương, và 2 / 3 / 4 cung thủ hoặc lính đánh xa của phe mình gần đó cùng bắn, mỗi người 12 / 18 / 24 |
| R | **The Night Patrol** | Bảy kỵ binh tuần đêm phi từ sau lưng Jarod qua 1700: 300 sát thương, ai bị giẫm phải thì dạt ra và nằm trong xích 5 giây (tướng 3 giây). 150 mana, hồi 120 giây |

#### Hình và hoạt ảnh

- **Illidan có bộ động tác võ mới** dựng trên khung xương của chính model đang dùng: đấm thẳng, đấm móc, vung tay, tràng đấm, cú móc hất tung và cú giáng xuống đất. Sát thương ra đúng lúc nắm đấm chạm.
- Hiệu ứng mới, đều dựng từ chính hai model: nắm đấm khổng lồ là bàn tay của Illidan, glaive bay là vũ khí của Jarod. Thêm vệt sáng khi lao, ảnh mờ để lại phía sau, vòng rung đất, ánh sáng trên hai tay khi Spellfists đã nạp. Sáu biểu tượng mới thay sáu cái cũ.
- **Sửa kèm:** ảnh của tướng và quân dùng làm hiệu ứng (bóng của Vashj, Nữ hoàng hiện hình) lúc biến mất vẫn phát tiếng chết và để máu trên đất. Giờ thì không.

#### Phần theo lore, phần tự đặt

- **Illidan:** đôi mắt hổ phách báo trước vận mệnh lớn, thử druid rồi bị phép thuật cuốn hút, từng lấy sức mạnh của pháp sư khác cho phép của mình, liều lĩnh. Các trang lore đã đọc không nói Illidan thời trẻ đánh tay không. Lối võ là ý của người chơi, hợp với model: thế đứng võ, hai bàn tay phát sáng.
- **Jarod:** đội trưởng Guard of Suramar, không dùng phép, bắt giữ kẻ lạ (từng bắt Krasus), về sau chỉ huy liên quân. Từ đó có xích, đội tuần tra và hiệu lệnh cho cung thủ. Lore không nói rõ vũ khí; glaive lấy theo model.

Máy tính dùng đủ sáu phép bấm tay: Jarod xích con lớn nhất, ném glaive khi có từ hai địch, gọi kỵ binh khi có từ năm địch. Illidan lao vào rồi tung tràng đấm, để dành chiêu cuối cho tướng sắp chết hoặc đám đông, gần chết thì lao về nhà.

Đã kiểm tra bằng bộ mô phỏng: từng chiêu ở mọi cấp, địch miễn phép, tường và rừng chắn đường, tướng chết giữa chiêu, máy tính cầm hai tướng. Script và dữ liệu của 12 map cùng sandbox không có lỗi, và ngoài hai tướng này không tướng hay quân nào đổi. **Chưa xem trong game.** Các con số là điểm xuất phát.

Map thử: `AIWarDebug\(12)GreatRiver_VH5.w3x`. Ảnh xem trước: `AIWarDebug\VH5_Illidan_Jarod.png`. Lệnh mới `-villidan` và `-vjarod` cho một tướng cấp 10 đủ phép (Jarod kèm bốn Archer); `-vfoes`, `-vfoes heroes` gọi địch, `-vready` hồi chiêu, `-vwater` đổ đầy Giếng.

Mười ba map nặng từ 103,30 đến 103,96 triệu byte; map nặng nhất (Great River) còn cách mức GitHub nhận 0,90 triệu.

Code: `hb_heroes.j`, `hb_code.j`, `hb_globals.j`, `hb_data.py`, `hb_moves.py` (động tác), `hb_fists.py` (hiệu ứng, biểu tượng), `hb_assets.py`, `ra_code.j`, `vh_debug.py`.

## 2026-12-27

**Mọi thay đổi trong game của ngày này đã có trong 12 map và sandbox.** Mới kiểm tra ngoài game; trong game mới có một trận thử bản đầu (VH1) và ảnh chụp khung HUD của Orc. So với ngày trước, dữ liệu quân, nhà và phép chỉ đổi ở Void và Highborne, cộng giá và luật thuê tướng của mọi tộc; script đổi thêm phần điểm skill (mọi tướng) và chỗ máy Naga, High Elf tìm nơi đánh. Mười ba map nặng từ 103,2 đến 103,9 triệu byte; map nặng nhất (Great River) còn cách mức GitHub nhận khoảng 1,0 MB.

### Gọi, hồi sinh và thuê tướng như map gốc, cho mọi tộc

Người chơi gửi ảnh Blademaster đầu tiên tốn 425 vàng, 100 gỗ và muốn altar, hồi sinh, tavern y hệt map thường. Số liệu gốc lấy từ dữ liệu của game 1.31 và 103 map đấu thường đi kèm (49 map có tavern).

| | Map gốc, và giờ là mọi map ở đây | Trước đây ở đây |
|---|---|---|
| Tướng đầu tiên, ở altar hay tavern | Không tốn vàng, gỗ; chỉ tốn 5 food | 425 vàng, 100 gỗ |
| Tướng thứ hai và thứ ba ở altar | 425 vàng, 100 gỗ, 5 food, 55 giây; cần nhà chính cấp 2, cấp 3 | Đã đúng |
| Hồi sinh ở altar | 40% giá vàng ở cấp 1, thêm 10% mỗi cấp, nhiều nhất 700, không tốn gỗ. Cấp 1: 170, cấp 5: 340, cấp 10: 552. Mất khoảng 36 giây mỗi cấp, nhiều nhất 110 giây | Người chơi đã đúng; tướng do script của máy hồi sinh chỉ tốn 100 + 15 × cấp |
| Tavern | 8 tướng, 425 vàng, 135 gỗ, thuê được từ 2:15, phải có altar; tướng thứ hai và thứ ba cần nhà chính cấp 2, cấp 3 | 5 tướng, 425 vàng, 100 gỗ |
| Hồi sinh ngay ở tavern | 80% giá ở cấp 1, thêm 20% mỗi cấp, nhiều nhất 1400 vàng và 350 gỗ; tướng dậy với nửa máu, không mana | Đã đúng, chỉ khác giá gỗ của tướng tavern |

- **27 tướng của ba Hall** (Light, Dead, Void) theo luật tavern: 425 vàng, 135 gỗ, từ 2:15, phải có altar và nhà chính cấp 2, cấp 3 của chính tộc mình. Trước đây họ tốn 425/100, có ngay từ đầu trận, không cần altar, và tướng thứ hai lại đòi nhà chính của tộc khác. Thuê xong là có lại ngay, nên nhiều người thuê được cùng một tướng.
- **Năm tộc mới:** altar và nhà chính của họ giờ được tavern, ba Hall và các cửa hàng công nhận như của bốn tộc gốc.
- **Máy tính** theo đúng luật của người chơi: tướng đầu tiên miễn phí, tướng huyền thoại tốn 425 vàng, 135 gỗ và phải có altar, hồi sinh cùng giá và cùng thời gian với altar.
- **Hủy tướng miễn phí** thì được chọn lại miễn phí. Tướng vượt giới hạn cấp nhà vẫn bị trả lại, và người chơi nhận lại đúng thứ đã trả.
- **Sandbox** chỉ đổi giá: vẫn thuê được không cần altar, và không có tướng miễn phí.
- Khác map gốc một điểm: ô Random Hero ở sảnh vẫn không có tác dụng, ai cũng tự chọn tướng đầu tiên.

Đã kiểm tra ngoài game: luật chạy trên script của map cho cả chín tộc, người lẫn máy, với đủ 35 tướng thuê được; 15 bài chạy thử cũ của các tộc cho kết quả y như trước. **Chưa xem trong game.**

Code: `hl_data.py`, `hl_code.j`, `hl_globals.j`, `patch_map.py`, `ra_code.j`, `ra_data.py`, `rc_sandbox.py`.

### HUD: Dimensius đại diện cho Void, Lich King đổi tư thế

Người chơi muốn Dimensius đứng ở khung Void, và Lich King đứng như trên ảnh bìa Wrath of the Lich King.

| Khung | Trước | Giờ |
|---|---|---|
| Void | Void Lord | Dimensius, dựng từ model tướng Dimensius trong map: sừng và giáp vàng, mặt và mắt phát sáng, ngôi sao trong ngực, thân dưới là cột sương tím |
| Undead | Lich King giơ kiếm chéo lên cao | Lich King đứng dang chân, tay phải cầm Frostmourne chĩa xuống chéo trước người, áo choàng và tóc bay sang một bên, mắt và lưỡi kiếm phát sáng xanh |

- Hình Lich King mới dựng từ model của World of Warcraft có trong map `(16)Ice Crown Cidatel.w3x` trên máy người chơi, vì model này giống ảnh hơn model đang dùng cho tướng. Tướng Lich King trong trận giữ nguyên model.
- Hai hình được chỉnh sáng theo đúng cỡ hiển thị trong game (mỗi hốc rộng khoảng 230 điểm ảnh trên màn hình 2560×1440).
- Phần còn lại của hai khung và bảy tộc khác giữ nguyên.
- **Chưa xem trong game.** Muốn xem riêng hai khung này thì mở map thử `AIWarDebug\(12)GreatRiver_HUD2.w3x`, gõ `-hud void` hoặc `-hud undead`.

Code: `hud\r_void.cs`, `hud\r_undead.cs`, `hud\hud_model.cs`, `hud\hud_light.cs`, `hud\hud_forge.cs`, `assets\hud`, `vh_debug.py`.

### HUD riêng cho cả 9 tộc

Người chơi muốn dựng lại HUD cho mọi tộc sao cho hợp với từng tộc. Trước đây năm tộc mới phải dùng khung của tộc chọn ở sảnh (Human, Orc, Undead hay Night Elf). Giờ cả chín tộc có khung vẽ mới, mỗi người chơi thấy khung của tộc mình.

| Tộc | Khung | Nhân vật ở hai bên |
|---|---|---|
| Human | Tường thành đá xám, đuốc, cờ xanh thêu hoa loa kèn | Varian |
| Orc | Gỗ, đai sắt, da căng, cặp ngà lớn, huy hiệu Horde đỏ | Nazgrim |
| Undead | Đá ziggurat, xương và sọ, ký tự xanh của dịch bệnh | Lich King (tư thế mới, xem mục trên) |
| Night Elf | Gỗ sống quấn thường xuân, bạc và đá trăng, cú trên cành | Tyrande trước vầng trăng |
| Void | Đá vỡ quanh lửa tím, pha lê, xúc tu, con mắt | Dimensius (lúc đầu là Void Lord) |
| Highborne | Cẩm thạch trắng, vàng, trời sao xanh thẫm | Tượng Azshara, giống tượng trên altar mới |
| Naga | Vỏ sò, ngọc trai, san hô, đồng xanh, rắn biển, đinh ba | Azshara dạng naga |
| Nerubian | Đá Azjol-Nerub, tơ nhện, trứng, bọ hung vàng | Brood Queen |
| High Elf | Đá ngà và vàng, cánh đại bàng, mặt trời, kính màu | Ranger Captain |

- Bản đồ nhỏ, chân dung, ô đồ, nút lệnh và dòng tài nguyên nằm đúng chỗ như trong HUD gốc.
- Ô đồ trống có biểu tượng của tộc. Chọn đơn vị không có túi đồ thì chỗ đó hiện tấm che riêng của tộc.
- Khung lặp tiếp ra hai bên, nên màn hình 21:9 không còn hở ở hai mép như HUD gốc.
- Trong sandbox, chọn căn cứ tộc nào ở menu thì HUD đổi theo tộc đó.

**Không đổi được cho riêng từng người**, vì game 1.31 không có lệnh nào làm việc đó: con trỏ chuột, nút thợ rảnh và các menu vẫn theo tộc chọn ở sảnh. Nắp của ô đồ bị khóa và mặt bốn nút trên cùng thì mọi tộc dùng chung một kiểu trung tính.

Cách làm: bốn khung của game trong map là hình trống; script đặt các mảnh y như vậy thành khung của mình, máy của ai nạp hình của tộc người đó. Cách đặt khung này là của Tasyen (CustomConsoleUI, Hive Workshop). Hình thì vẽ mới hoàn toàn bằng chương trình trong `_aiw_src\hud`; các nhân vật dựng từ model đang có trong map, trừ Lich King (model World of Warcraft, xem mục trên).

Đã kiểm tra: chín máy giả lập, mỗi máy một tộc, chạy cùng một chuỗi lệnh như nhau (không lệch máy) và nạp đúng hình của tộc mình, kể cả sau khi tải ván đã lưu; màn hình dựng lại từ dữ liệu trong map khớp bản vẽ, mọi ô và chữ nằm đúng chỗ. **Trong game mới thấy khung Orc** (ảnh người chơi gửi cùng ngày): nhân vật, đồng hồ, tấm che túi và nút lệnh đúng chỗ; tám khung kia chưa xem. Các lệnh sau chỉ có trong map thử `AIWarDebug\(12)GreatRiver_HUD1.w3x`: `-hud` (tộc kế tiếp), `-hud naga` (một tộc), `-hud show` (cả chín, mỗi tộc 5 giây), `-hud own` (về tộc mình).

Code: `hud_art.py`, `hud\*.cs`, `hud_data.py`, `hud_code.j`, `hud_globals.j`, `assets\hud`.

### Map nhẹ hơn, đủ chỗ cho HUD

| Việc | Great River (triệu byte) |
|---|---|
| Trước khi làm, đã gồm altar mới | 104,41 |
| Bộ nén JPEG riêng: giống ảnh gốc như cũ mà nhỏ hơn khoảng một phần năm | 100,91 |
| File giống hệt nhau chỉ lưu một lần; mức mịn nhất của các hình lớn, chỉ chân dung mới thấy, lưu nhẹ hơn | 99,87 |
| Thêm HUD của 9 tộc | 103,87 |

Great River giờ cách mức 104,86 triệu byte GitHub nhận 0,99 triệu (bản trước: 0,69). Đã so cả 343 hình nén lại với bản trước, không hình nào hỏng; xem cạnh nhau những hình lệch nhiều nhất và chân dung tám đơn vị thì mắt thường không thấy khác.

Code: `jpegrd.cs`, `tight.py`, `tools\mpqwrite.py`.

### Altar of the Queen: tượng Azshara thay tượng vàng

Người chơi thấy tượng màu vàng trên altar Highborne xấu và muốn đặt tượng Azshara vào đó. Tượng cũ là một người mặc áo chùng do script nặn, lên hình ngả vàng nâu, không nhận ra là ai; sau lưng là trăng lưỡi liềm vàng to. Cả hai đã bỏ.

| Phần | Mới |
|---|---|
| Tượng | Tạc từ chính model Azshara thời Highborne đang có trong map: đủ khuôn mặt, tóc, vương miện, váy. Đá trắng, trang sức vàng, hoa văn váy bằng đá lam, ngọc tím. Một tay chống hông, một tay nâng ánh sáng của Giếng, khoác áo choàng màu người chơi |
| Sau lưng | Tấm gương sao tròn viền đá trắng, vòng ký tự quay trước mặt gương. Gương tối màu nên đầu tượng và ánh sáng nổi rõ trên mọi loại đất |
| Bệ | Rộng hơn để hai chân đứng gọn trên mặt bệ |
| Chân dung và nút | Khung chân dung thấy trọn nữ hoàng, ngọn ánh sáng và tấm gương; nút altar vẽ lại từ hình mới |

Hồ nước, hàng cột, rèm và lò pha lê giữ như cũ. Chỉ số, tướng, script và vị trí nút không đổi. Altar mới làm mỗi map nặng thêm khoảng 0,24 triệu byte.

Người chơi đã duyệt hình mới. Các lệnh xem riêng altar chỉ có trong map thử `AIWarDebug\(12)GreatRiver_VH4.w3x`: `-valtar` để hiện altar giữa màn hình, rồi `-vbirth` (lúc xây), `-vwork` (lúc làm việc), `-vdie` (lúc sập).

Code: `hb_altar.py`, `hb_assets.py`.

### Sửa lỗi: qua cấp 10 không học được skill còn thiếu

Người chơi báo hai trường hợp: lên quá cấp 10 thì không cộng được những skill còn quên, và dùng sách kinh nghiệm nhảy vượt cấp 10 thì không học thêm được skill nào. Lỗi có ở mọi map và sandbox từ khi thêm cấp 20 (12-01).

| Nguyên nhân | Sửa |
|---|---|
| Cứ lên một cấp trên 10, script trừ một điểm skill vì cho rằng tướng đã học hết. Ai còn điểm chưa dùng thì có thể mất; nhảy từ cấp 8 lên 12 có thể mất cả hai điểm còn lại | Chỉ trừ phần thừa, tức là phần nhiều hơn số cấp skill còn học được |
| Sách cộng chỉ số (có từ cấp 11) nằm cùng ô với nút học skill của game, nên có thể che mất nó | Còn skill chưa học thì sách đợi. Học xong skill cuối, sách hiện ra sau nửa giây với đủ điểm chỉ số đã tích |

- Gặp trường hợp này lần đầu, game nhắc rằng tướng còn skill phải học (phím O), điểm chỉ số đến sau.
- Dùng Tome of Retraining sau cấp 10 cũng học lại được đủ 10 điểm.
- Script biết mỗi tướng có những skill nào nhờ một bảng sinh ra lúc build (88 loại tướng).

Đã thử bằng bộ mô phỏng với tám cách game có thể phát điểm, cả tướng của máy tính và Zovaal Unbound; với script cũ, ba trong tám cách làm mất điểm và cả tám đều để sách chiếm chỗ nút học. **Chưa xem trong game.**

Code: `lv_code.j` (`LV_Due`, `LV_Refresh`, `LV_Tick`), bảng do `skills()` trong `lv_data.py` viết.

### 8 tướng Void và Highborne có phép riêng

Trước đây Vashj, Dath'Remar và Illidan dùng nguyên bốn phép của game đổi tên, các tướng còn lại cũng dựa nhiều vào phép có sẵn. Cả 32 phép được viết lại theo lore. Phím, vị trí nút, model và chỉ số của tướng giữ nguyên. Các số dưới đây là ở cấp 3; chỉ số chính cộng thêm sát thương như các tướng khác.

#### Void

| Tướng | Q | W | E | R |
|---|---|---|---|---|
| Nhallish | **Soul Shred**: 280 sát thương, xé hồn địch văng ra xa, xác đánh yếu đi 45%. Hồn trôi về tới Nhallish thì hồi 160 máu; xác bắt kịp hồn thì đánh mạnh hơn 30% trong 6 giây | **Exhume**: tới 10 kẻ vừa chết gần đó bật dậy, mỗi con lao vào một địch gây 85 | **Planar Shift**: kéo một địch sang cõi khác 5 giây, chỉ hai bên đánh được nhau | **Your Souls Are Mine**: giữ hồn 10 địch trong 7 giây, ai bị thương thì những kẻ kia chịu 40% |
| Anomalus | **Chaotic Burst**: 240 sát thương, nảy sang 4 địch; mỗi khe nứt gần đó bắn thêm | **Chaotic Rift**: mở khe nứt sinh quái mana, tối đa 4 khe; hai khe mới nhất là hai đầu một lối đi | **Rift Shield**: đứng gần khe nứt thì khe gánh 60% sát thương | **Reality Unwoven**: niệm 5 giây, địch quanh Anomalus và quanh mọi khe nứt mất 110 máu mỗi giây |
| Azeroth | **Azerite Wound**: vết nứt dài 800 gây 280, để lại 5 tinh thể hồi máu và mana cho quân mình nhặt | **Radiant Song**: địch trong tầm 700 bỏ hàng ngũ đi về phía Azeroth 3 giây | **The Taken World**: đi tới đâu đất thành blight tới đó | **Heart of Azeroth**: hồi 500 cho quân mình, gây 600 cho địch, mọi tinh thể còn lại nổ theo |
| Dimensius | **Reverse Gravity**: địch trong vùng rơi ngược lên trời 1,5 giây rồi rớt xuống, 220 sát thương | **Devour**: nuốt chửng một địch còn tối đa 700 máu hoặc một con thú của mình để hồi máu | **The All-Devouring**: kẻ chết quanh đó làm Dimensius lớn lên, cộng tới 20 STR; chết thì mất một nửa | **Stellar Collapse**: ngôi sao chết lăn 1200, cuốn địch theo rồi nổ |

#### Highborne

| Tướng | Q | W | E | R |
|---|---|---|---|---|
| Jarod | **Under Arrest**: 225 sát thương và xích một địch 7 giây, nó không đi xa quá 350, niệm phép thì hỏng và bị đánh ngã | **Changing of the Guard**: đổi chỗ với một quân mình, địch quanh đó quay sang đánh Jarod, Jarod chịu ít hơn 50% | **Close Ranks**: lính cận chiến đứng sát hai đồng đội chịu ít hơn 16% | **Hold the Line**: 6 giây không ai trong tầm 700 chết được |
| Vashj | **Out of Favour**: 280 sát thương, 7 giây không cách nào hồi máu | **The Queen's Mirror**: đặt bóng của mình ở một chỗ, Vashj bắn thì bóng bắn theo 90% sát thương | **Borrowed Splendour**: 26% đòn đánh vào Vashj trượt, kẻ đánh sững lại | **Hall of Mirrors**: 5 bóng đứng thành vòng, cùng bắn 8 giây |
| Dath'Remar | **Wave of the Hand**: phẩy tay gây 240 và hất địch văng 400, ai đập vào tường hay vách thì choáng | **Wellspring**: mở một mạch nước Giếng ở bất cứ đâu, quân gần đó nhanh hơn, hồi mana, Giếng đầy nhanh hơn | **Felo'melorn**: phép của quân mình nạp cho kiếm, đòn kế tiếp xả hết | **Like the Sun**: cắm kiếm xuống đất, 8 giây cháy như mặt trời, quân mình niệm phép thì bùng thêm |
| Illidan | **Borrowed Power**: 210 sát thương, mượn mana của tới 4 pháp sư, mỗi người thêm 45 | **Amber Eyes**: thấy kẻ có mana xuyên sương mù và rừng, phép đánh chúng đau hơn 20% | **Ley Walk**: đi theo mạch ley tới 1000, hút mana những kẻ đi ngang qua | **The Whole Well**: dốc cả Giếng vào một đòn, 300 tới 900 tùy lượng nước; xong thì Giếng cạn |

- Highborne ở thời chưa sa ngã nên bỏ Gift of Sargeras của Illidan, và không dùng chuyện trộm nước Giếng.
- Ba thứ mới do tướng gọi ra: Chaotic Rift và Crazed Mana Wraith (Anomalus), Wellspring (Dath'Remar). Không thêm model mới; bảy biểu tượng mới thay chín biểu tượng cũ.
- Máy tính dùng được cả 25 phép bấm tay (bảy phép kia là nội tại): mỗi phép có lúc dùng riêng (giao tranh đông, địch sắp chết, quân mình bị ép, địch đang niệm phép). Khi chiêu cuối đã sẵn sàng và sắp có dịp dùng thì máy giữ lại đủ mana cho nó.

**Chưa xem trong game**, mới chạy thử bằng bộ mô phỏng. Các con số là điểm xuất phát. Map thử: `AIWarDebug\(12)GreatRiver_VH3.w3x`, thêm lệnh `-vheroes [void|high]` (bốn tướng cấp 10 đủ phép) và `-vfoes heroes` (có cả Paladin và Archmage để thử phép trên tướng); `-vready` giờ đổ đầy mana cho tướng. Nhật ký ghi thêm cấp, sát thương và số lần dùng từng phép của mỗi tướng.

Phép ở `vd_heroes.j`, `hb_heroes.j`; con số ở `vd_data.py`, `hb_data.py`; máy tính ở `ra_code.j`.

### Build trên máy khác

Máy có Pillow mà chưa có `_build\tight` (vừa clone về) có thể bị dừng giữa chừng với `PermissionError`: hai map dựng song song cùng ghi một file bộ nhớ đệm trong `tight.py`. Đã sửa; nội dung map không đổi.

### Sửa sau trận thử VH1

Nguồn là 9 đoạn nhật ký và file replay của trận VH1 (11 phút 29 giây, người chơi cầm Highborne, đồng minh có một máy Void và một máy Nerubian). Trận chạy đúng tốc độ, không có lỗi script nào. Nhật ký không cho biết hình ảnh trông ra sao.

| Chỗ sai | Nguyên nhân | Sửa |
|---|---|---|
| Máy Void cả trận không dùng Manifestation lần nào, dù có đủ con bậc III | Máy lấy điểm giữa của các đạo quân đồng minh làm chỗ đánh nhau. Điểm đó lệch quân Void 2.200 đến 4.900, chẳng có ai | Máy tìm chỗ quân của chính nó đang có nhiều địch vây quanh nhất. Máy Highborne cũng dùng cách này cho Dome, Sharas'dal, Nữ hoàng và Heart |
| Máy Void nhập quân khỏe ngay giữa trận, mất bớt người đánh | Cùng nguyên nhân: nó tưởng không có địch | Đang đánh thì chỉ nhập con sắp chết. Lúc yên ổn thì nhập cặp tốn food nhất trước (trong trận, hơn nửa số lần nhập là Void Drake 2 food) |
| Quân Void đi qua khe nứt bước ra ở điểm giữa đó, không phải chỗ đang đánh | Cùng nguyên nhân | Khe nứt mở ở chỗ quân Void đang đánh |
| Lệnh gọi người khổng lồ biển (Sharas'dal) lúc 9 phút 10 giây bị từ chối | Người chơi chưa có pháp sư nào, mà lời báo khó thấy và không nói thiếu mấy người | Vòng tròn chọn chỗ giờ rộng đúng 900, tức là vùng bốn pháp sư phải đứng. Lời báo nói rõ đang có mấy người |
| Máy tính đánh giá quân Void quá mạnh (thấy khi tính lại, không phải từ nhật ký) | Mỗi bậc được tính thêm 50% sức, trong khi máu và sát thương thật chỉ đáng 20% đến 25% | Mỗi bậc tính thêm 25% |

- Mọi lệnh bị từ chối của hai tộc giờ hiện chữ vàng kèm tiếng báo lỗi của game.
- Tidestone của máy Naga và phép mặt trời của máy High Elf mắc cùng lỗi tìm chỗ đánh, đã sửa theo.
- Nhật ký map thử ghi thêm mỗi nửa phút: quân số, thương vong tính theo food, mức nước Giếng, số Font đã nối, bậc của đàn thú Void. Các lệnh bị từ chối cũng được ghi lại.

Trong trận này Void không áp đảo: cuối trận nó có 212 food quân, bốn máy còn lại có từ 222 đến 235. Các con số của luật giữ nguyên.

Đã tái hiện và thử lại bằng bộ mô phỏng, chưa xem trong game. Map thử: `AIWarDebug\(12)GreatRiver_VH2.w3x`.

### Void và Highborne có lối đánh riêng

Trước đây 9 trên 12 lính Void và 8 trên 14 lính Highborne gần như y nguyên lính của tộc gốc. Giờ mỗi tộc có một bộ luật riêng lấy từ lore. Model, cây nhà và vị trí nút giữ nguyên; 8 tướng làm ở bước sau (mục trên).

Luật mới được chạy thử ngoài game bằng một bộ mô phỏng script, rồi qua một trận với map thử VH1; các con số là điểm xuất phát.

#### Void: ăn để lớn

Voidling, Rift Witch, Void Drake, Void Terror, Void Golem, Void Thrasher, Nether Dragon và Abyssal Hydra nuốt những gì chết quanh chúng.

| Luật | Cách chạy |
|---|---|
| Nuốt | Quân địch, creep hay quân mình chết trong tầm 600 bị con gần nhất nuốt, mất luôn xác. Mỗi food ăn được hồi 25 máu. Thanh mana là lượng đã ăn |
| Lên bậc | Ăn đủ gấp 2 lần food của nó thì lên bậc II (+25% máu, +15% sát thương), gấp 5 lần thì lên bậc III (+60% máu, +35% sát thương). Quân mới ra yếu hơn trước 10% |
| Ăn lại | Con đã lớn mà chết thì con nuốt nó nhận một nửa những gì nó từng ăn |
| Merge (R) | Hai con cùng loại, cùng bậc nhập thành một con bậc trên, cộng máu của cả hai, trả lại food của một con |
| Đói | Bậc III nhịn ăn 2 phút ngoài blight thì tụt về bậc II |
| Ra quân từ cổng | Đặt điểm tập hợp của nhà vào một Void Gate ở xa: quân sinh ra bước ra ngay ở đó, trừ khi cổng vừa bị đánh |
| Manifestation (F, The Great Rift) | Một con bậc III thành khổng lồ trong 60 giây: 3 lần máu, 2 lần sát thương. Hết giờ hoặc bị giết thì sụp thành hố đen, hút địch vào rồi nổ 600 sát thương |

| Quân | Riêng của nó |
|---|---|
| Void Terror | Bậc III nuốt chửng quân địch còn dưới 15% máu |
| Rift Witch | Kẻ bị bắn trúng mà chết trong 6 giây thì cho gấp đôi thức ăn |
| Abyssal Hydra | Mỗi bậc mọc thêm một đầu, cắn thêm một mục tiêu (70% sát thương) |
| Void Thrasher | Đạn nổ kéo những kẻ trúng đạn lại gần nhau |
| Nether Dragon | Hơi thở để lại vết rách gây sát thương 4 giây |
| Void Lord | Void Transference: lấy một bậc của con sắp chết trao cho con khác (thay Shadow Mend) |
| Void Sorceress | Panic: địch bỏ chạy. Collapse: xác thành hố đen nhỏ. Exile: ném một quân địch ra cổng gần nhất của bạn (thay Curse, Dark Barrier, Banish) |

#### Highborne: một Giếng cho cả đế chế

Highborne ở thời kỳ hoàng kim của Azshara, trước khi sa ngã: không có Quân Đoàn, không có cổng quỷ, không héo mòn.

| Luật | Cách chạy |
|---|---|
| Well of Eternity | Thanh mana của nhà chính là nước Giếng, chung cho mọi nhà chính. Chứa 300 / 600 / 1000 theo cấp nhà. Pháp sư và tướng ở bất cứ đâu cũng tự uống từ đó |
| Hào quang | Giếng đầy một phần ba, hai phần ba, đầy hẳn: mọi quân đi và đánh nhanh hơn 5 / 10 / 15%. Cạn thì chỉ là quân thường |
| Đường sáng | Font cách nhà chính hoặc Font khác không quá 1200 thì được nối về Giếng: Giếng chứa thêm, chảy nhanh hơn, quân đi trên đường chạy nhanh hơn. Một Font bị phá thì các Font phía sau đứt nguồn |
| Heart of Zin-Azshari (Z, nhà cấp 1) | 200 nước. 20 giây phép miễn phí, mạnh hơn 40%, cả quân nhanh hơn 25% |
| Light of Lights (L, nhà cấp 2) | 300 nước. Nữ hoàng hiện ra 7 giây; địch nào nhìn vào thì không đánh được, quay lưng thì không sao |
| Sharas'dal (D, nhà cấp 3) | 300 nước. Gọi người khổng lồ biển trong 60 giây, cần 4 pháp sư giữ xiềng. Không ai giữ thì nó đánh tất cả |

| Quân | Riêng của nó |
|---|---|
| Palace Guard | Keepers of Eternity: gánh nửa sát thương cho pháp sư đứng gần (thay Defend) |
| Highborne Archer | Mỗi mũi tên uống chút nước, đau hơn 20% khi Giếng còn từ một phần ba |
| Spellbreaker | Đòn đánh lột bùa và lấy mana của địch đổ về Giếng (thay Spell Steal, Control Magic). Nghiên cứu mới: Thirst for Magic |
| Arcanist | Gỡ bùa thì được nước. Ba người cùng niệm dựng Dome of Eternity: đòn và phép từ ngoài không vào được (thay Arcane Infusion) |
| Sorceress | Ba phép rune của Nar'thalas: vùng chậm, tạo bản sao một quân, gọi một quân sắp chết về chỗ cũ (thay Slow, Invisibility, Polymorph) |
| Nightsaber Rider | Đánh kẻ quay lưng đau hơn 40% |
| Queen's Champion | Giếng gánh nửa sát thương cô nhận |
| Arcane Wyrm | Hơi thở làm nổ mana của mục tiêu |
| Arcane Construct | Không tốn food, sống bằng nước Giếng, cạn thì đứng im |

#### Máy tính

- Void: nhập những con sắp chết, khi đủ food và dư vàng thì nhập cả con khỏe; dùng Manifestation khi gặp đông địch; Void Lord và Void Sorceress biết dùng phép mới.
- Highborne: dựng Dome, viết rune, gọi người khổng lồ khi đủ pháp sư, thả Nữ hoàng và thắp Heart khi giao tranh đông.

#### Map thử

Dựng bằng `_aiw_src\vh_debug.py` (VH1, VH2, VH3). Lệnh chat: `-vkit` (căn cứ và quân cấp 3), `-vfoes`, `-vready`, `-vfeed`, `-vstarve`, `-vwater`, `-vdry`.

Luật nằm ở `vd_code.j`, `hb_code.j`; mọi con số nằm ở `vd_data.py`, `hb_data.py`; máy tính ở `ra_code.j`.

## 2026-12-26

### Nerubian và High Elf: sửa lỗi texture của unit, làm lại toàn bộ nhà

Sau lần thử đầu trong game: hai tộc vào đúng, nhưng texture unit lỗi nhiều sau khi chuyển đổi, nhà hiển thị sai. Phần lớn lỗi nằm ở bước đổi model Reforged sang dạng bản 1.31, nên đã sửa ở đó rồi dựng lại hình của cả hai tộc.

#### Lỗi đã sửa

| Thấy trong game | Nguyên nhân |
|---|---|
| Texture bị kéo thành vệt trên thân, tường, mái | Ảnh gốc lặp lại nhiều lần, bản chuyển bỏ mất dấu "lặp" |
| Áo choàng, cánh, mạng tơ nhìn từ một phía thì biến mất | Phần hai mặt ghép chung với phần một mặt thì thành một mặt |
| Brood Tender dày cộm, các lớp nhấp nháy đè nhau | File gốc chứa nhiều phiên bản chồng lên nhau, trước đây hiện cả |
| Màu phe là một mảng phẳng | Mất hết sáng tối; giờ màu phe vẫn thấy nếp vải, vân vảy, gân cánh |
| Viền hoa văn trên giáp và vải bị răng cưa | Vẽ lại mịn theo hình khối |
| Mảng đen loang trên váy của Arcane Adept, Spellbreaker | Nếp gấp trong ảnh gốc gần như đen tuyền; giờ là vải trong bóng râm |
| Chết rồi lại đứng dậy (Sunstone Engineer), xác bị vặn (Webspinner) | Khung hình cuối của cảnh chết lẫn sang cảnh sau |
| Nerubian Warrior và Jormungar loang màu xanh lá, cam chói | Màu gốc trong file quá gắt; giờ là đồng cũ, vảy xanh đá, sừng nâu |
| Gai lưng Jormungar là những tấm đặc góc cạnh | Phần ảnh khoét rỗng hiện thành đặc; giờ cắt thành gai thật |

#### Unit và tướng

- Cả 35 unit và tướng của hai tộc được chuyển lại từ model gốc, giữ nguyên model người chơi đã chọn. High Elf thêm khoảng một phần ba số tam giác, Nerubian thêm một phần sáu.
- Chỗ khuất (dưới cằm, trong áo choàng, giữa các chân nhện) giờ tối hơn chỗ thoáng, nên hình có khối thay vì sáng đều.
- Tên bắn và phép của tháp xuất phát đúng đỉnh tháp mới.

#### Nhà Nerubian

Đá xanh đen xếp khối nặng, đai đồng cũ có hàng nhện, cửa sổ hẹp và chữ rune phát sáng, mái là mai bọ màu phe; tơ, trứng và nấm bám khắp nơi.

| Nhà | Giờ trông thế nào |
|---|---|
| Spider Nest, Spider Hold, Throne of the Spider King | Kim tự tháp bậc, mỗi cấp xây thêm tầng lên trên cấp trước |
| Altar of Azjol | Nữ hoàng Azjol đứng giữa các càng của con thú từng chở bà |
| Warrior Chambers | Tháp mang ổ trứng, bốn trụ đá giữ bằng xích, mạng giăng dưới chân |
| Webbed Mausoleum | Mái vòm như lưng bọ, xác bọc trong tơ quanh tường |
| Hall of Seers | Sân tròn của các thầy đọc tơ: bọ đồng trên trụ, quyển sách mở, gương giữa cặp sừng |
| Vault of Relics | Hầm dưới mai lớn, một con bọ đồng gác trên nóc, của cải bày ở bậc thềm |
| Deep Tunnel | Kim tự tháp nhỏ trên miệng hầm, sừng bốn góc treo kén tơ |
| Beast Warren | Hố nuôi thú nằm trong bộ xương sườn của một con đã chết |
| Webbed Gold Mine | Đồi vàng phủ mạng, sáu trụ nối xích tới tinh thể phía trên |
| Silk Works | Khung dệt giữa hai cặp sừng, guồng tơ, kén, súc vải màu phe |
| Egg Sac, Trapdoor Spider | Trứng vỏ lốm đốm có mạng giữ; con nhện chờ trong mạng |

#### Nhà High Elf

Tường đá ngà, đai vàng hoa văn vòng cung đan nhau, cửa sổ nhọn kính xanh, mái ngói màu phe, cây lá vàng của Quel'Thalas.

| Nhà | Giờ trông thế nào |
|---|---|
| Hall, Keep, Palace of the Sun | Ba hình khác nhau: sảnh vòm trong vườn cây lá vàng; pháo đài trên nền cao, có chòi vàng và tinh thể; cung điện có tường thành, tháp chính đội cánh phượng vàng |
| Golden Vineyard | Nhà tròn mái ngói của người làm rượu, luống nho hai bên lối đá, thùng rượu và cây lá vàng sau nhà |
| Altar of Dawn | Bậc thềm dẫn lên tượng đá đứng dưới vòng mặt trời vàng |
| Sunguard Garrison | Đồn mái vòm với hai tháp canh, giá vũ khí, cờ treo quanh tường |
| Goldenwood Mill | Mái dài che cưa, lò sấy và những súc gỗ vàng |
| Sunsteel Forge | Xưởng mái vòm, bể thép nóng, đe và giá đồ nghề |
| Arcane Atelier | Điện vòm giữa bốn tháp nhọn, cầu thang lớn |
| Sanctum of the Sun | Sân tròn khảm hình mặt trời, một tinh thể lớn và bốn viên nhỏ lơ lửng |
| Hawk Spire | Tháp trên mỏm đá, tổ chim giữa hai cánh vàng |
| Botanist's Garden | Cây cổ thụ lá vàng giữa vòng cột đá nối bằng đai vàng, cây cỏ bám quanh nền đá |
| Guard Spire, Sky Fury Spire, Sun Fury Tower, Magic Barricade | Tháp có đèn canh; tháp có tinh thể lơ lửng; tháp hội tụ nắng; bốn trụ nối nhau bằng màn sáng |

- Tổng số tam giác của nhà: High Elf gần gấp đôi, Nerubian thêm 30%.
- Nhà có bóng ở góc tường, dưới mái, trong cổng; trước đây mọi mặt sáng như nhau.
- Mọi biểu tượng nhà trên nút được chụp lại từ model mới. Các phép có tơ, trứng, đất đá dùng cùng texture với nhà.

#### Naga

- Bụng Couatl và thú cưỡi của Waverider hết bị kéo vệt.
- Vây của Naj'entus, Coral Gardener, Mur'gul Slave và Mur'gul Reaver hết viền trắng.

#### Dung lượng

Ba tộc nặng thêm khoảng 2,4 MB. Map lớn nhất (Great River) là 104,14 triệu byte; GitHub nhận tới 104,86.

#### Kiểm tra

- Trên map đã build: 388 model đúng cấu trúc, không thiếu texture; 171 model của ba tộc không còn chỗ kéo vệt hay khung hình lạc. Script của 13 map qua trình biên dịch.
- Đã xem hình dựng từ chính file trong map: mọi nhà, mọi unit lúc đứng; lúc đi, đánh, dùng phép, chết thì xem trên bản chưa nén.
- **Chưa thử trong game.** Ba map thử `(12)GreatRiver_NB1`, `(12)GreatRiver_HE1`, `(12)GreatRiver_NG2` trong `AIWarDebug` đã dựng lại với hình mới; lệnh như ở mục dưới.

**Mã nguồn** (`_aiw_src`): `rf_mason.py` (phần chung của nhà hai tộc), `rf_tiles.py` (đá, vỏ cây, lá, gỗ, cổng, cờ), `rf_shade.py` (bóng ở chỗ khuất) là file mới; `rf_nest.py`, `rf_spire.py` viết lại.

### Sửa lỗi tướng trúng phép ngủ xong bị kẹt, không điều khiển được

Tướng mình hay tướng địch trúng một số phép ngủ thì đứng im luôn, bảng lệnh trống, như bị tắt.

Phép ngủ của game có hai phần: giấc ngủ, và một đoạn giữ ngắn ở đầu giấc mà đòn đánh không làm thức. Ở phần giữ này, 0 giây được game hiểu là **mãi mãi**, không phải "không có" (Frozen Heart Orb hồi 2026-12-20 cũng dính đúng kiểu này). Hai phép có đoạn giữ bằng 0:

| Phép | Của ai | Lỗi | Giờ |
|---|---|---|---|
| Dream Fog cấp 1–3, Awakening | Ysera | Đoạn giữ ghi 0 giây. Phép trúng cả vùng, nên cả nhóm tướng kẹt cùng lúc | Tướng ngủ đúng 1 đến 1,5 giây rồi đi lại được; trúng đòn là dậy |
| Seduction hạng II và III | Lust, tội của Deathwing | Hai hạng sau bỏ trống đoạn giữ, hiệu ứng và loại mục tiêu | Ngủ 6 và 8 giây với tướng như mô tả; trúng đòn thì dậy, trừ 2 giây đầu |

Sleep của Dreadlord, của quái và của Tichondrius vốn đúng, không đổi. Sleep cấp 3 của Dreadlord vẫn giữ tướng tới 15 giây nếu không ai đánh, như game gốc.

#### Kỹ năng thiếu dữ liệu ở cấp cao

Seduction lỗi vì phép gốc nó dựa vào chỉ có một cấp trong bảng của game, nên cấp 2 và 3 trống nếu không ghi ra. Rà cả map thấy 30 kỹ năng bị như vậy. Chúng có thể đã mất một phần tác dụng ở cấp cao (không có mục tiêu, không hiện hiệu ứng, thiếu số liệu); giờ cấp nào cũng đủ:

- **Các tội của Deathwing**, hạng II và III: Searing Rage, Berserk (Wrath); Covetous Gaze, Tempest of Envy (Envy); Ill-Gotten Mending, Hunger of Greed (Greed); Feast of Bones, Devour (Gluttony); Fatal Embrace, Veil of Desire, Seduction, Enthrall (Lust); Hardened Hide (Sloth); đòn làm yếu của Pride.
- **Highborne:** Rally of the Guard và Shadowsong Resolve của Jarod, cấp 2 và 3.
- **Naga và Nerubian:** Abnegation Aura của Shayra; Rime Breath và Chilling Venom; tơ nhện; vết chảy máu; Larvae sau khi nghiên cứu Ripe Larvae.
- **Hiệu ứng phụ của tướng khác:** Ironforge Rally (Magni), làm chậm và cuồng nộ của Drakuru, Eruption of the Well (Azshara), Silencing Volley (Anya), Shadow Corruption (Keleseth).

#### Chặn lỗi quay lại

Bước build mới `_aiw_src\lf_data.py` chạy cuối cùng trên dữ liệu kỹ năng của cả 12 map và sandbox. Nó điền các cấp còn trống, và dừng build nếu có trị số nhỏ hơn mức tối thiểu mà World Editor cho nhập.

**Chưa thử trong game.** Map thử `(4)SleepTest` ru ngủ 24 Paladin bằng dữ liệu cũ và mới, tự đo con nào thức, con nào kẹt (khoảng 35 giây).

### Naga dùng model của map Reforged; thêm hai tộc Nerubian (Handicap 60%) và High Elf (Handicap 50%)

Nguồn là map "Playable Nerubian – High Elf – Naga races (Reforged HD only)" trên Hive và các model trong thư mục Naga. Từ đó lấy hình các unit, tướng, nhà của Nerubian và High Elf, biểu tượng, cách đánh và chiến thuật của ba tộc. Tên tướng mới, lời mô tả, phần lớn script và các hiệu ứng là của map này. Số liệu được chỉnh lại cho ngang các tộc đang có.

Chọn tộc ở sảnh bằng ô Handicap, cho người chơi lẫn ô máy: Void **90%**, Highborne **80%**, Naga **70%**, Nerubian **60%**, High Elf **50%**. Đã vào cả 12 map và sandbox. Mới kiểm tra offline, **chưa thử trong game**.

#### Naga (70%): đánh theo con nước

- **Thủy triều.** Mọi nhà Naga làm ngập đất quanh nó. Biển rút 90 giây rồi dâng 60 giây, có đồng hồ trên màn hình. Trong vùng ngập, quân Naga chạy nhanh hơn 10% và hồi 1,5 máu mỗi giây; lúc triều cường là 20% và 3 máu. Triều cường làm chậm địch và dìm nhà địch. Mỗi Coral Bed cho 10 vàng ngọc trai khi biển rút.
- **Water Disguise.** Mọi lính mặt đất và tướng nằm xuống trong nước là biến mất và hồi máu, để phục kích. Myrmidon, Snap Dragon và Royal Guard còn lặn mà đi được (Submerge), đòn đầu thêm 35 sát thương.
- **Nô lệ.** Slavemaster xiềng địch hoặc quái dưới nửa máu, chúng theo phe mình luôn. Mỗi cấp nhà chính cho giữ 2 con.
- **Đem biển ra trận** bằng Tide Pool của Siren, Tidestone của nhà chính cấp 3, Statue of Azshara và Bubble Blockade.

| Nhà | Công dụng | Cần |
|---|---|---|
| Temple of Tides, Queen's Court, The Eternal Palace | Nhà chính ba cấp; cấp 3 có Tidestone of Golganneth | cấp 3 cần Altar |
| Coral Bed | 10 food, ngọc trai khi triều rút | |
| Spawning Grounds | Myrmidon, Snap Dragon, Royal Guard | |
| Slave Pens | Mur'gul Reaver, Slavemaster; nhận gỗ | |
| Altar of the Depths | Bốn tướng. Dựng lại mới: tượng Azshara cầm trượng trước cổng nước, hai rắn biển cuộn quanh cổng, Tidestone lơ lửng trên đỉnh | |
| Steamvault | Vũ khí, giáp, sức bền của nhà | |
| Shrine of Azshara | Siren, Mind Flayer, Coral Gardener | cấp 2 |
| Deepcoil Hatchery | Dragon Turtle, Couatl, Sharkray | cấp 2, Slave Pens |
| Tidal Guardian, Voltscale Guardian | Tháp; cấp sau phóng điện nảy 3 mục tiêu và thấy tàng hình | Steamvault cho cấp sau |
| Statue of Azshara | Ngập rất rộng, hồi mana, thấy tàng hình | cấp 2 |
| Drowned Market | Cửa hàng: thuốc, orb, Staff of Bubbles | |

| Lính Naga | Vai trò |
|---|---|
| Mur'gul Slave | Thợ, đi được qua nước sâu |
| Mur'gul Reaver | Cận chiến rẻ, cắm mắt canh Tentacle Spy |
| Naga Myrmidon (cấp 2) | Lính chính, quăng lưới, lặn |
| Snap Dragon | Phun độc làm chậm, bắn được không quân, lặn |
| Naga Royal Guard (cấp 3, tối đa 2) | Sóng nghiền, đòn choáng, gọi Sea Elemental |
| Naga Slavemaster (cấp 2) | Xiềng địch, quất roi cho quân mình đánh nhanh |
| Naga Siren | Ký sinh, giáp băng, mạch nước, Tide Pool |
| Mind Flayer | Làm loạn trí, chiếm quyền điều khiển |
| Coral Gardener | Bong bóng che chắn, khiên điện, sinh vật nuốt phép |
| Dragon Turtle | Công thành, nuốt lính |
| Couatl | Rắn bay, xóa phép |
| Sharkray (cấp 3) | Săn không quân |

| Tướng Naga | Q | W | E | R |
|---|---|---|---|---|
| Lady Vashj (Agility) | Forked Lightning | Static Charge | Frost Arrows | Tempest of Serpentshrine |
| Queen Azshara (Intelligence) | Ocean Healing | Touch of N'Zoth | Summon Watery Minion | Judgment of the Queen |
| Shayra Starfin, Naga Waverider (Strength) | Bubble Blast | Retribution | Abnegation Aura | Aqua Dash |
| Naj'entus (Strength) | Impaling Spine | Needle Spines | Tidal Burst | Tidal Shield |

#### Nerubian (60%): bầy đàn nở từ trứng

- **Egg Sac.** Không nhà nào huấn luyện lính. Mỗi Egg Sac nở ra một chiến binh rồi mất. Nhà chính đẻ trứng miễn phí (40 giây một quả), Brood Tender đẻ thêm với giá 35 vàng ở bất cứ đâu. Cả đội quân có thể nở cùng lúc ngay trước nhà địch. Các nhà chỉ dạy bầy những dạng lính mới.
- **Brood Tender** đào vàng (ba con một mỏ), đẻ trứng, chữa thương và chui đường hầm về tổ.
- **Dominion.** Một Tender ở trong nhà thì nhà đó bắn được và đẻ trứng. Tộc này không có tháp.
- **Trapdoor Spider.** Thợ chôn nhện dưới đất; địch đi qua thì nó nhảy lên làm choáng và giữ chân.
- **Deep Tunnel.** Chui vào một hầm thì ra ở hầm được đánh dấu là lối ra.
- **Không có nhà food:** trần food tăng bằng nghiên cứu Food Reserve ở Silk Works.

| Nhà | Công dụng | Cần |
|---|---|---|
| Spider Nest, Spider Hold, Throne of the Spider King | Nhà chính ba cấp, 25 food, tự đẻ trứng | cấp 3 cần Altar |
| Webbed Gold Mine | Đặt lên mỏ vàng | |
| Altar of Azjol | Bốn tướng | |
| Silk Works | Nhận gỗ, Food Reserve, càng, nọc, vỏ | |
| Warrior Chambers | Mở Warrior, Webspinner | |
| Deep Tunnel | Đường hầm, mở Jormungar | |
| Webbed Mausoleum | Mở Carrion Fly, Bloodfang Glider, Acid Scarab | cấp 2 |
| Hall of Seers | Mở Seer, Scarab Scholar | cấp 2 |
| Beast Warren | Mở Broodmother, Swarm Behemoth | cấp 2, Warrior Chambers |
| Vault of Relics | Cửa hàng | |

| Lính Nerubian | Vai trò |
|---|---|
| Scarab Laborer | Thợ gỗ và xây nhà |
| Brood Tender | Đào vàng, đẻ trứng, chữa thương |
| Nerubian Warrior | Cận chiến rẻ, học lao tới |
| Nerubian Webspinner | Bắn xa, tơ giữ chân |
| Jormungar (cấp 2) | Pháo binh, không làm đau quân mình |
| Carrion Fly | Hai con một trứng, săn không quân |
| Scarab Scholar | Chữa thương, giải phép, thúc quân |
| Nerubian Seer | Cấy ấu trùng, nhìn xa, nhốt linh hồn |
| Broodmother (cấp 2) | Đứng đỡ đòn, làm yếu địch quanh mình |
| Bloodfang Glider (cấp 2) | Bay, gây chảy máu |
| Acid Scarab (cấp 3) | Công thành từ trên không |
| Swarm Behemoth (cấp 3) | Thú lớn, chết thì nhện con bò ra |

| Tướng Nerubian | Q | W | E | R |
|---|---|---|---|---|
| Akh'zerat, Scarab Devourer (Strength) | Gaping Wound | Blood Hunger | Carrion Feast | Ravenous Form |
| Neth'ira, Brood Queen (Intelligence) | Host | Royal Clutch | Molt | Sea of Bile |
| Zir'kahn, Grand Vizier (Intelligence) | Silken Pull | Mind-Eater Aura | Grave Frost | Heart of the Web |
| Ysk'ara, Frostspinner (Agility) | Rime Breath | Ice Web | Chilling Venom | Whiteout |

#### High Elf (50%): mạnh khi có mặt trời

- **Blessing of the Sun.** Ban ngày lính elf thêm 15% máu và chịu ít hơn 12% sát thương. Ban đêm chỉ giữ được phúc lành khi đứng gần nguồn sáng.
- **Nguồn sáng** do mình đem tới: Captive Sun của nhà chính cấp 2 (gọi tới bất cứ chỗ nào mình đang thấy), Sunstone mua ở cửa hàng, golem và tháp trữ nắng, phép Carry the Light của Priest.
- **Light Meld.** Archer, Farstrider, Lynx Rider và Spellblade tàng hình được dưới nắng.
- **Engineer**, tối đa hai người: mang gỗ gấp ba, là chỗ trả gỗ di động, và chỉ họ xây được tháp cùng rào phép.
- **Sun Fury Tower** bắn mạnh gấp 2,5 lần vào ban ngày và gọi được một Sunlancer.

| Nhà | Công dụng | Cần |
|---|---|---|
| Hall, Keep, Palace of the Sun | Nhà chính ba cấp; từ cấp 2 gọi Captive Sun | cấp 3 cần Altar |
| Golden Vineyard | 8 food | |
| Altar of Dawn | Bốn tướng | |
| Sunguard Garrison | Swordsman, Archer, Farstrider, Lynx Rider | |
| Goldenwood Mill | Nhận gỗ, rìu, tường | |
| Sunsteel Forge | Vũ khí, giáp | |
| Arcane Atelier | Ballista, Sunstone Golem, Spellblade | cấp 2, Forge |
| Sanctum of the Sun | Priest, Adept, Spellbreaker | cấp 2 |
| Hawk Spire | Sunhawk, Mana Wyrm | cấp 2, Mill |
| Botanist's Garden | Cửa hàng, bán Sunstone | |
| Guard Spire, Sky Fury Spire, Sun Fury Tower, Magic Barricade | Engineer xây: tháp bắn đất, tháp bắn không, tháp mặt trời, rào phép | Mill hoặc Forge |

| Lính High Elf | Vai trò |
|---|---|
| Elven Artisan, Sunstone Engineer | Thợ, kỹ sư |
| Silvermoon Swordsman | Cận chiến, giơ khiên chống tên và phép |
| Silvermoon Archer | Bắn xa rẻ |
| Farstrider (cấp 2) | Bắn xa khỏe hơn, gọi chim ưng |
| Lynx Rider (cấp 2) | Kỵ binh nhanh, chí mạng |
| Thalassian Ballista | Công thành |
| Spellblade | Săn từng mục tiêu: giảm kháng phép, làm chậm, trói |
| Sunstone Golem (cấp 3) | Đỡ đòn, phá nhà, cho ánh sáng |
| Sunwell Priest | Hồi máu, giải phép, Carry the Light |
| Arcane Adept | Làm chậm, tàng hình, biến cừu |
| Silvermoon Spellbreaker | Miễn phép, cướp phép |
| Sunhawk | Không quân, xích mục tiêu bay, làm chói tháp địch |
| Mana Wyrm (cấp 3) | Không quân, mana đỡ đòn thay máu |

| Tướng High Elf | Q | W | E | R |
|---|---|---|---|---|
| Ilvaren Emberlight, Pyromancer (Intelligence) | Fire Wall | Sunfire Elemental | Mantle of Flame | Sun Ray |
| Daruun Brightedge, Sword Master (Strength) | Rush | Sandstorm | Fatal Strike | Swordstorm |
| Quelorian Frostquill, Arcane Mage (Intelligence) | Frost Eruption | Arcane Disruption | Algid Aura | Arcane Phoenix |
| Lysara Dawnfeather, Ranger Captain (Agility) | Nature's Blessing | Sunfire Arrows | Watcher's Aura | Multishot |

Mọi tướng của ba tộc theo luật chung: Q/W/E 3 cấp, R 1 cấp.

#### Model

- Model Reforged (HD) được đổi sang dạng bản 1.31 đọc được. Chi tiết của các lớp nổi, bóng, kim loại và phát sáng được vẽ gộp vào một texture; số tam giác giảm mà giữ hình và khớp xương; phần màu phe được giữ. Unit và tướng 1.400 đến 19.100 tam giác, nhà 760 đến 36.900.
- **Những gì map đó không có.** Nó mượn nhiều thứ thẳng từ bản game Reforged, máy này không có, nên các phần đó được ghép hoặc vẽ lại ở đây:
  - Myrmidon, Slavemaster, Royal Guard dựng từ "Hero Naga Royal Guard" của VictorZ; Naj'entus và Coral Gardener từ "Naga lord" của Mr Ogre man; Siren và Lady Vashj từ "Queen Azshara" của Varendis.
  - Snap Dragon và Dragon Turtle dựng từ con thằn lằn sấm trong map "Deadlands" có sẵn trên máy, thêm vây, mai và gai. Mur'gul dựng trên bộ xương của game với đầu lấy từ "Naga lord".
  - Priest và Pyromancer dựng từ thân pháp sư trong map, Adept từ Spellbreaker, tướng Ranger từ Archer, Sunhawk từ phượng hoàng.
  - Texture của kiếm sĩ, cung thủ và phần lớn bề mặt nhà High Elf được vẽ mới trên hình của map.
- 14 nhà Naga giữ như bản trước, trừ Altar.

#### Máy chơi

Máy chơi được cả ba tộc, mỗi tộc ba kiểu quân, ba mức Easy / Normal / Insane.
- **Naga** gọi nước tới chỗ đánh, xiềng địch yếu, lặn khi còn ít máu, phục kích.
- **Nerubian** cho Tender vào nhà để đẻ trứng và bắn trả, chôn nhện ở lối vào, cấy ấu trùng. Trong 9 phút đầu quân của nó bị giữ ngang tầm các tộc khác, vì tộc này không phải chờ xây trại lính.
- **High Elf** có hai kỹ sư lo tháp, gọi Captive Sun xuống chỗ đánh khi trời tối, thúc Priest đặt ánh sáng lên quân, làm chói tháp địch.

#### Sandbox

Năm altar của năm tộc mới đứng trong dãy nhà tướng. Menu có căn cứ của cả năm tộc và trang tướng riêng cho từng tộc. Căn cứ Nerubian và High Elf gọi từ menu nằm ở phía nam sân tập.

#### Dung lượng

Chín tộc làm map vượt mức 100 MB mà GitHub nhận, nên có thêm bước lưu gọn cuối cùng (`tight.py`): texture ở mức chi tiết mà màn hình không hiện được thì nén mạnh hơn, model bỏ số lẻ nhỏ hơn một điểm ảnh, vị trí cây làm tròn tới 1/16 đơn vị (không cây nào đổi ô chặn đường). So ảnh trước và sau không thấy khác. Mỗi map giờ khoảng 97 MiB, trước khi có ba tộc này là 64 MiB. Giới hạn là 100 MiB, nên muốn thêm một tộc nữa thì phải giảm texture trước.

#### Sửa kèm

- **Cổng của nhà Highborne** (nhà chính, Guard Barracks, Arcane Conclave, Hall of Champions): cánh cửa nằm trùng mặt với tường nên nhấp nháy hoặc bị che. Đã tách ra, giờ thấy rõ cửa.

#### Đã kiểm tra offline

- Script của 13 map và 9 file AI đều qua trình biên dịch; mọi model của ba tộc đúng cấu trúc game đọc, không thiếu texture hay biểu tượng nào.
- Chạy thử từng phép và từng luật riêng của ba tộc trong trình mô phỏng: đúng như mô tả, không để sót hiệu ứng hay đối tượng nào.
- Ván mô phỏng máy chơi cả năm tộc mới, có cả lúc bị đánh vào nhà, mất hết thợ, mất nhà, tướng gục: không lệnh nào bị từ chối, script không lỗi, sức quân các tộc ngang nhau ở cùng thời điểm.

**Map thử** trong `AIWarDebug`, tộc đã chọn sẵn cho một máy địch; đặt Handicap cho mình để chơi tộc đó:

| Map | Tộc | Lệnh riêng | Log |
|---|---|---|---|
| `(12)GreatRiver_NG2.w3x` | Naga (70%) | `-vtide` đổi con nước | `CustomMapData\AIWarNaga` |
| `(12)GreatRiver_NB1.w3x` | Nerubian (60%) | `-vegg` đẻ trứng ngay | `CustomMapData\AIWarNerubians` |
| `(12)GreatRiver_HE1.w3x` | High Elf (50%) | `-vnight` đổi ngày đêm | `CustomMapData\AIWarHighElves` |

Lệnh chung: `-vall` đặt đủ nhà (`-vbirth`, `-vwork`, `-vdie` xem hoạt ảnh), `-varmy` gọi đủ unit và tướng (`-vdo attack` bảo cả đội đánh), `-vgold`, `-vfast`, `-vlvl 10`, `-vsee`, `-vgo` và `-vai` để xem máy.

**Mã nguồn** (`_aiw_src`, xem `BUILD.md`): mỗi tộc có `xx_code.j` (luật chơi và phép), `xx_data.py` (số liệu), `xx_assets.py` (hình), với `xx` là `ng`, `nb`, `he`; các file `rf_*.py` đổi model Reforged; máy chơi nằm trong `ra_code.j` và `ra_data.py`. Model đã đổi được lưu trong `assets\naga`, `assets\nerubian`, `assets\highelf`, nên máy khác không cần thư mục tải về vẫn build được.

## 2026-12-24

### Tộc Highborne: mười nhà cũ được làm lại từ đầu, mỗi cấp một hình riêng

Mười nhà lấy từ map Nightborne có tông xám nâu, ít điểm nhấn; ba cấp nhà chính dùng chung một hình, ba loại tháp cũng vậy. Giờ chúng được dựng mới thành 14 hình cùng một phong cách, mỗi nhà một dáng riêng. Sanctum of Artifice giữ nguyên. Đã vào cả 12 map và sandbox. Mới kiểm tra offline, **chưa thử trong game**.

**Phong cách** dựa vào hình ảnh và mô tả Zin-Azshari, Suramar, Nighthold và Nazjatar của World of Warcraft: cẩm thạch ngà viền vàng, mái vòm lợp vảy lam tím, vòm nhọn trên cột đầu sen, trăng vàng, kính màu hắt ánh sáng của Giếng Vĩnh Hằng, hồ nước, tử đằng và cây bách. Cờ và thảm mang màu phe.

| Nhà | Hình mới | Tam giác trước | Tam giác sau |
|---|---|---|---|
| Highborne Sanctum | Điện tròn mái vòm lớn sau hàng cột, bốn chòi nhỏ quanh sân | 22.565 | 19.319 |
| Spire of Eternity | Ngọn tháp xoắn vươn lên từ mái vòm, bốn chòi thành bốn tháp nhỏ, pha lê bay quanh | 22.565 | 32.773 |
| Palace of Zin-Azshari | Thêm hai cánh, trăng vàng sau mái vòm, nước đổ từ sân, cột sáng từ đỉnh tháp | 22.565 | 36.449 |
| Font of Eternity | Đài sen cẩm thạch chứa nước Giếng, trăng vàng giữ viên pha lê | 1.026 | 4.144 |
| Altar of the Queen | Tượng Azshara giữa hồ, sau lưng là trăng lớn và vòng ký tự, quanh sân có cột và rèm | 5.496 | 14.163 |
| Guard Barracks | Ba dãy nhà quanh sân tập, cổng giữa hai tháp tròn | 8.249 | 9.070 |
| Arcane Forge | Lò mái vòm rực lửa, ống khói cao, đe và chiếc búa tự nện | 4.355 | 8.832 |
| Arcane Conclave | Thánh đường mái nhọn có cửa sổ hoa hồng, bốn tháp, quả cầu sao trên nóc | 11.581 | 12.026 |
| Hall of Champions | Sân đấu tròn giữa nửa vòng cột, cổng mái vòm, hai tượng nightsaber cẩm thạch | 5.687 | 13.054 |
| Jeweled Garden | Cây tử đằng cổ thụ treo ngọc, hồ sen, ổ trứng rồng | 8.242 | 9.669 |
| Highborne Emporium | Chợ tròn dưới hai tầng lều sọc, bốn quầy hàng, một tấm thảm bay chở hàng | 5.028 | 8.030 |
| Sentinel Tower | Tháp tròn có chòi canh mái vòm | 4.512 | 5.641 |
| Moonfire Tower | Trăng vàng ôm viên nguyệt thạch cháy sáng | 4.512 | 6.969 |
| Arcane Tower | Lồng gân vàng xoắn quanh khối pha lê tím | 4.512 | 7.905 |

- **Chuyển động:** khi xây, một vòng ký tự hiện trên đất rồi từng phần trồi lên. Nhà chính và tháp cấp sau mọc tiếp từ đúng hình của cấp trước. Khi luyện quân hoặc nghiên cứu, các vòng vàng quay nhanh hơn, búa của Arcane Forge nện lên đe, sàn đấu của Hall of Champions sáng vòng ký tự. Viên đá trên tháp lóe lên khi bắn. Khi bị phá, nhà đổ và chìm xuống đất.
- **Texture:** mười ảnh vẽ riêng, lớn nhất 1024 x 1024: cẩm thạch, mái vảy, viền vàng, kính màu, hoa lá, nước, pha lê và phần phát sáng. Không dùng ảnh nào của World of Warcraft. Tượng Azshara lấy đầu, vương miện và tay từ model Azshara Highborne đang có trong map, áo choàng dựng mới.
- **Biểu tượng:** nút của cả 14 nhà được vẽ từ chính model mới. Vị trí nút giữ nguyên.
- **Kích thước** ngang hoặc nhỉnh hơn nhà Human tương ứng, vẫn nằm trong ô đất cũ; nhà chính cấp 2 và 3 cao hơn Castle vì có tháp nhọn. Giá, máu, sát thương và ô đất không đổi; chỉ điểm bắn của Moonfire Tower và Arcane Tower cao lên cho khớp viên đá.
- **Dung lượng:** mỗi map nặng thêm khoảng 2,9 MB (Great River 64,4 thành 67,3 MB); cả 13 map 833 thành 870 MB.

**Đã kiểm tra offline**
- 14 model đúng cấu trúc game đọc, đủ hoạt ảnh xây, đứng, làm việc, sập và phân rã; tháp có thêm hoạt ảnh bắn.
- Cả 13 map qua mọi bước kiểm tra. So với bản b421130, map chỉ khác model, texture, biểu tượng, tỉ lệ nhà, thời gian sập (2,8 giây) và điểm bắn nói trên; script giống hệt.
- Máy không có thư mục model và không có Pillow vẫn ra đúng các file này.

**Map thử** `AIWarDebug\(12)GreatRiver_HB7.w3x` ("[HIGHBORNE TEST 7]", Handicap 80%): `-vall` đặt đủ 15 nhà quanh giữa màn hình, `-vbirth` xem chúng mọc lên, `-vwork` xem lúc làm việc, `-vdie` xem lúc sập; `-varmy` gọi đủ unit và tướng Highborne, `-vdo attack` bảo cả đội đánh.

**Mã nguồn** (`_aiw_src`): `hb_halls.py` ghép 14 hình, `hb_kit.py` là các bộ phận (cột, vòm, mái, trăng, cây, nước), `hb_art.py` vẽ texture, `hb_statue.py` làm tượng; chuyển động và biểu tượng dùng chung `vd_kit.py`, `vd_icon.py` với nhà Void. `hb_assets.py` không còn lấy mười nhà này từ map Nightborne, `hb_build.py` chỉ còn phần dùng chung với Sanctum of Artifice.

## 2026-12-23

### Tộc Void: 16 unit và tướng được làm đẹp

Unit và tướng của Void lấy từ nhiều gói khác nhau: con chỉ có 285 tam giác, con lại hơn 20.000, màu sắc và phong cách lệch nhau. Giờ 12 con được dựng mới trên bộ xương cũ, 3 con đẹp sẵn giữ hình và thêm chi tiết, Dimensius giữ nguyên hình. Đã vào cả 12 map và sandbox. Mới kiểm tra offline, **chưa thử trong game**.

**Phong cách** đi cùng 14 nhà mới, dựa vào hình ảnh và mô tả voidwalker, voidwraith, domanaar, void lord, void hound, void revenant và naaru của World of Warcraft: thân bằng bóng đêm có gân sáng, giáp men tối viền đồng, pha lê tím, dải vải màu phe.

| Unit / tướng | Hình mới | Tam giác trước | Tam giác sau |
|---|---|---|---|
| Naaru | Từng mảnh đá cắt vát viền vàng, vân sáng đỏ, vòng rune quay sau tim | 4.928 | 7.272 |
| Voidling | Bóng đêm lưng gù, sọ xương có sừng, vuốt dài, vòng tay đồng | 444 | 5.778 |
| Rift Witch | Phù thủy eredar da đỏ mặc giáp Void, đội vương miện, pha lê bay bên mình | 1.668 | 10.587 |
| Void Shade | Bóng ma trùm mũ chỉ lộ hai mắt, áo rách đầy sao | 392 | 6.244 |
| Void Sorceress | Pháp sư eredar mặc áo choàng dài, vòng gai pha lê sau đầu, điều khiển một hố đen nhỏ | 1.668 | 11.953 |
| Void Lord | Khổng lồ bóng đêm mặc giáp, hố đen giữa ngực, vương miện cháy lửa tím | 382 | 11.720 |
| Void Terror | Chó săn hai đầu có vảy, chùm mắt trên cuống, gai lưng, vòng chân đồng | 2.894 | 10.858 |
| Void Golem | Giữ khối đá; thêm tim lửa, dây sáng nối các tảng đá, pha lê, vòng rune | 9.360 | 15.648 |
| Abyssal Hydra | Ba đầu có vảy và vương miện xương, giáp bụng có con mắt | 932 | 14.458 |
| Void Thrasher | Giữ hình; da xanh đêm và tím, vết nứt phát sáng, pha lê trên lưng | 11.329 | 12.799 |
| Void Drake | Rồng vảy tím, cánh là bầu trời sao | 285 | 7.340 |
| Nether Dragon | Rồng dài có vảy, vây sao, sừng và râu | 2.764 | 12.424 |
| Nhallish | Giữ giáp thép; thân và tay mới, sáu xúc tu có khối thay cho ảnh phẳng, lồng đèn nhốt hồn | 6.254 | 21.878 |
| Anomalus | Thân nứt sáng, có mặt, pha lê lớn trên lưng | 3.296 | 9.112 |
| Prime Worldsoul Azeroth | Giữ người; thêm váy bầu trời sao viền lông vàng, hai vòng sao vàng quay quanh | 17.680 | 19.428 |
| Dimensius | Giữ nguyên hình, chỉ sửa cảnh chết | 21.836 | 21.836 |

- **Texture:** 12 con dựng mới có ảnh da và lớp phát sáng tự vẽ, giáp dùng chung một ảnh. Golem, Thrasher và Azeroth giữ ảnh của gói model, được tô lại hoặc vẽ thêm cho phần mới. Khuôn mặt của Rift Witch và Void Sorceress lấy khối từ model Yrel có sẵn trong máy (cùng chủng tộc), da vẽ mới.
- **Chân dung** của mọi con giờ nhìn thẳng vào mặt nó. **Biểu tượng** của 10 unit được vẽ từ model mới; Golem, Thrasher và bốn tướng giữ biểu tượng cũ. Vị trí nút giữ nguyên.
- Azeroth to hơn một chút (tỉ lệ 1,15 thành 1,35), vì trước đây tướng này nhỏ hơn cả Void Sorceress.
- Tia sáng từ tay Void Sorceress đổi từ xanh lục sang tím.
- Giá, máu, sát thương, tầm đánh và skill không đổi.
- **Dung lượng:** mỗi map nặng thêm khoảng 3,8 MB (Great River 60,6 thành 64,4 MB); cả 13 map 783 thành 833 MB.

**Sửa cảnh chết** (tìm thấy khi rà hoạt ảnh)
- Naaru không có cảnh chết. Giờ nó vỡ thành từng mảnh.
- Xác của Naaru, Voidling, Void Terror, Void Lord, Void Golem và Void Thrasher đứng dang tay, vì model không có hoạt ảnh cho cái xác. Giờ xác nằm lại hoặc tan đi.
- Cảnh chết của Voidling, Void Lord, Void Terror, Void Golem, Void Thrasher, Void Sorceress và Nether Dragon dài hơn thời gian game dành cho nó, nên bị cắt giữa chừng. Thời gian chết của từng unit giờ khớp với hoạt ảnh. Void Sorceress để lại xác, nhưng không ai dựng dậy được.
- Nhallish biến mất ngay khi chết. Giờ bị vòng xoáy nuốt, mũ giáp rơi xuống. Void Lord cũng kết thúc bằng vòng xoáy.
- Cảnh chết của Dimensius dài 17 giây mà game chỉ chiếu 3 giây đầu. Giờ rút còn 3,5 giây, chiếu trọn cảnh sụp vào hố đen.

**Đã kiểm tra offline**
- Mọi hoạt ảnh, chân dung và cảnh chết của 15 con vừa làm đã được xem bằng trình dựng hình riêng.
- 213 model trong map đúng cấu trúc game đọc. Cả 13 map qua mọi bước kiểm tra.
- So với bản có 14 nhà mới, map chỉ khác model, texture, biểu tượng, tỉ lệ Azeroth, thời gian chết và kiểu xác nói trên; script giống hệt.
- Máy không có thư mục model và không có Pillow vẫn ra đúng các file này.

**Map thử** `AIWarDebug\(12)GreatRiver_VOID12.w3x` ("[VOID TEST 12]", Handicap 90%): `-varmy` gọi đủ 16 unit và tướng ra giữa màn hình, `-vdo attack` (hoặc `spell`, `walk`, `stand`, `death`) bảo cả đội làm động tác đó.

**Mã nguồn** (`_aiw_src`): `vd_clay.py` nặn thân và vẽ da, `vd_flesh.py` gắn các phần lên bộ xương cũ, `vd_mail.py` là giáp, `vd_fall.py` là cảnh chết; `vd_wraiths.py`, `vd_beasts.py`, `vd_dragons.py`, `vd_eredar.py`, `vd_naaru.py`, `vd_nhallish.py` dựng 12 con; `vd_kept.py` thêm chi tiết cho Golem, Thrasher và Azeroth.

### Tộc Void: 14 nhà có model mới, làm lại từ đầu

Nhà cũ của Void ghép từ nhiều gói khác nhau nên lệch phong cách, ít chi tiết (306 đến 5.122 tam giác) và trông đơn điệu. Cả 14 nhà giờ được dựng mới theo cùng một phong cách, mỗi nhà một dáng riêng. Đã vào cả 12 map và sandbox. Mới kiểm tra offline, **chưa thử trong game**.

**Phong cách** dựa vào hình ảnh và mô tả Voidstorm, Voidspire, Manaforge Omega và Telogrus của World of Warcraft: đá phiến tím sẫm cuộn thành lưỡi gai, tháp bị xé đôi để lộ pha lê, vòng đồng gãy quanh hố đen, mảnh đá trôi lơ lửng. Cờ và thảm mang màu phe.

| Nhà | Hình mới | Tam giác trước | Tam giác sau |
|---|---|---|---|
| Void-crafted Hall | Tháp thấp bị xé đôi quanh hố đen đầu tiên | 830 | 14.607 |
| Nethershrine | Tháp cao hơn, thêm hai cánh, hai cột mắt và vòng đồng thứ hai | 746 | 19.452 |
| The Great Rift | Hai sừng ôm một hố đen khổng lồ, hút năng lượng từ khe nứt dưới sàn | 697 | 17.590 |
| Void Siphon | Mỏ vàng bị năm vuốt xé toạc, vàng bay từng mảnh vào hố đen | 454 | 12.230 |
| Abyss Rift | Vết rách đầy sao giữa các khối pha lê lớn, sàn nứt đôi | 727 | 6.333 |
| Bastion of Lament | Thanh kiếm khổng lồ khắc rune, bị xích trên bể tôi | 1.022 | 15.418 |
| Shadow Bunker | Nụ đá năm cánh khép kín, trên đỉnh có một con mắt | 638 | 7.672 |
| Void Bunker | Các cánh mở ra thành vuốt, giữ con mắt bắn đạn | 638 | 9.528 |
| Altar of the Abyss | Tượng thần có sừng, không mặt, hút lễ vật từ bát vào mũ trùm | 799 | 18.019 |
| Prison of the Tortured | Lồng xương sườn gai, nhốt một linh hồn ánh sáng bị xích | 2.095 | 14.526 |
| Dark Shrine | Hố nuôi thú có sườn xương, cánh tay thò lên, cổng song sắt | 5.122 | 14.738 |
| Shatter Spire | Tháp mảnh bị xé đôi, đỉnh vỡ trôi quanh một viên pha lê | 1.125 | 17.417 |
| Void Gate | Cổng tròn có gai do hai bàn tay đá giữ | 306 | 7.211 |
| Shrine of Whispers | Móc đá lớn treo lồng đèn có con mắt, bên dưới bày hàng | 1.369 | 10.132 |

- **Chuyển động:** khi xây, từng phần trồi lên từ đất rồi hố đen sáng dần. Nethershrine, The Great Rift và Void Bunker mọc tiếp từ hình của cấp trước. Khi luyện quân hoặc nghiên cứu, vòng đồng quay nhanh hơn. Khi bị phá, tháp đổ và chìm xuống đất.
- **Texture:** sáu ảnh vẽ riêng cho các nhà này, lớn nhất 1024 x 1024: đá, đồ trang trí, phần phát sáng, pha lê, luồng sáng, nền sao. Không dùng ảnh nào của World of Warcraft.
- **Biểu tượng:** nút của cả 14 nhà được vẽ từ chính model mới. Vị trí nút giữ nguyên.
- **Kích thước** ngang nhà Undead tương ứng. Giá, máu, ô đất và các chỉ số khác không đổi; chỉ điểm bắn của Void Bunker cao lên cho khớp con mắt.
- **Dung lượng:** mỗi map nặng thêm khoảng 2,2 MB (Great River 58,4 thành 60,6 MB).

**Đã kiểm tra offline**
- 14 model đúng cấu trúc game đọc, không có lỗ hổng nhìn thấy được, đủ hoạt ảnh xây, đứng, làm việc, sập và phân rã.
- Cả 13 map qua mọi bước kiểm tra. So với bản 6f91bc2, map chỉ khác model, texture, biểu tượng, tỉ lệ nhà và điểm bắn nói trên; script giống hệt.
- Máy không có thư mục model và không có Pillow vẫn ra đúng các file này.

**Map thử** `AIWarDebug\(12)GreatRiver_VOID12.w3x` ("[VOID TEST 12]", Handicap 90%): `-vall` đặt đủ 14 nhà quanh giữa màn hình, `-vbirth` xem chúng mọc lên, `-vwork` xem lúc làm việc, `-vdie` xem lúc sập.

**Mã nguồn** (`_aiw_src`): `vd_art.py` vẽ texture, `vd_kit.py` là các bộ phận và chuyển động, `vd_build.py` ghép 14 nhà, `vd_icon.py` vẽ biểu tượng. `vd_assets.py` không còn lấy model nhà của Void từ `E:\War3\Model\Void`.

### Sửa lỗi văng game khi Highborne Magister dùng Arcane Explosion

Hai lần văng game ngày 23/12 (map thử `SMALL1` và `AI1`) có cùng một nguyên nhân: **mỗi lần Highborne Magister dùng Arcane Explosion là game văng**, dù người hay máy điều khiển. Lỗi có từ bản 49683a9, trong cả 12 map và sandbox. Hai map thử đó vẫn còn lỗi.

- Model hiệu ứng của skill (Supernova Pulse, lấy từ map Nightborne) bị ghi sai sẵn trong file tải về: phần ánh sáng khai dài 144 byte nhưng thật ra dài 208 byte. Game đọc nhầm phần còn lại của model rồi văng.
- Rà cả 212 model trong map: còn ba model ghi sai kiểu khác, chưa gây văng (chân dung Highborne Azshara, đạn của Arcane Construct, Dimensius). Cả bốn đã được sửa, hình dáng giữ nguyên.
- Mỗi lần build giờ kiểm tra từng model đúng theo cách game đọc (`MapGen\mdxstrict.py`) và dừng nếu model hỏng. Lỗi nào sửa được thì `mdxdown.mend` tự sửa.
- Chưa dùng lại skill này trong game sau khi sửa.

### Map nhẹ đi một phần ba, chất lượng hình giữ nguyên

| | Trước | Sau |
|---|---|---|
| Great River (map nặng nhất) | 89,5 MB | 58,4 MB |
| Cả 13 map | 1.159 MB | 755 MB |
| Hai thư mục backup | 964 MB | 590 MB |

- **Nén:** file trong map được nén theo khối 1 MB thay vì 4 KB; mỗi khối dùng zlib hoặc bzip2, cái nào nhỏ hơn.
- **Model:** bỏ các mốc hoạt ảnh thừa (hai mốc bên cạnh đã cho ra đúng vị trí đó) và làm tròn số lẻ. Số tam giác, xương và hoạt ảnh giữ nguyên. Đo mọi hoạt ảnh của 212 model: điểm lệch nhiều nhất bằng 0,37% chiều cao của model.
- **Texture:** giữ nguyên độ phân giải, lưu ở mức nén vừa đủ. Những texture trước đây bị giảm còn 256 màu được làm lại từ ảnh gốc đủ màu. Vì vậy Dimensius đổi màu nhẹ: thân và giáp giờ giống ảnh gốc hơn trước.
- Người chơi đã chạy map nén `(4)TestSandbox_SMALL1.w3x` trong 1.31 và thấy hoạt động tốt.
- Máy khác vẫn chỉ cần Python: SkyIslands và sandbox build trên một bản sao không có game, thư mục model và Pillow ra giống từng byte.

### Máy chơi được tộc Void và Highborne, đã vào cả 12 map

Người chơi đã thử bằng map thử `AIWarDebug\(12)GreatRiver_AI1.w3x` ngày 23/12 và thấy máy hoạt động tốt. Log xác nhận sảnh cho đổi Handicap của máy.

**Cách chọn:** ở sảnh, đặt ô Handicap của máy thành **90%** (Void) hoặc **80%** (Highborne), giống như người chơi. Vào trận, Handicap trở lại 100%. Máy để tộc Random vẫn chỉ ra bốn tộc cũ.

**Sửa sau trận thử** (chưa thử lại trong game)
- Tướng hệ Strength của máy chết rồi thì không bao giờ được hồi sinh: phần thưởng và đồ cộng Strength làm máu của tướng đã chết nhích lên trên 0, nên máy tưởng tướng còn sống. Lỗi này cũng có ở tướng huyền thoại mà máy bốn tộc cũ thuê. Giờ tướng nhận phần Strength đó sau khi sống lại.
- Khi một nhà đang nghiên cứu lâu, máy tưởng nhà đó đã rảnh và xếp thêm lệnh phía sau, nên tiền bị giữ trong hàng chờ.
- Máy Highborne ngừng luyện Servant ở con thứ 8, nên thiếu gỗ.

**Máy làm gì**
- **Kinh tế:** 5 thợ một mỏ, số còn lại lấy gỗ (Voidling nuốt cả cây). Tự xây nhà food, sửa nhà, dựng lại nhà bị phá.
- **Mỏ mới:** mỏ thứ hai từ phút 5:30 (Insane) hoặc phút 9 (Normal), mỏ thứ ba từ phút 11 hoặc 18. Easy ở yên một mỏ cho tới khi mỏ sắp cạn. Quân dọn quái ở mỏ trước; thợ ở mỏ xa chạy về khi địch tới và quay lại khi yên.
- **Quân:** mỗi trận chọn một trong ba kiểu.
  - Void: Rift Witch và thầy phép, thú của Dark Shrine, hoặc quân bay.
  - Highborne: Spellbreaker, Arcanist và máy pha lê, kỵ binh Nightsaber, hoặc quân bay.
- **Tướng:** một tướng của tộc, một tướng huyền thoại thuê như các máy khác (Normal trở lên), rồi thêm tướng khi nhà chính lên cấp. Tự học skill, dùng skill và hồi sinh.
- **Nâng cấp:** nhà chính tới cấp 3, vũ khí, giáp và nâng cấp riêng của những loại lính đang có.
- **Khe nứt của Void:** khi quân đánh xa nhà, một Void Shade mở khe nứt ở đó để lính mới đi thẳng từ Void Gate tới.
- **Đánh nhau:** vẫn do AI Commander chỉ huy như mọi máy khác (gộp quân, đánh theo đợt, nghi binh, rút lui, mua đồ).

**Sức quân trong mô phỏng** (food của quân, chưa tính thợ)

| Tộc, cấp máy | Phút 5 | Phút 8 | Phút 10 | Nhà chính cấp 2 / cấp 3 |
|---|---|---|---|---|
| Void, Insane | 41 | 68–72 | 93–97 | 4:49 / 8:30–8:50 |
| Void, Normal | 25 | 40 | 43–45 | 6:00 / 10:45–11:30 |
| Void, Easy | 25 | 27 | 35 | 8:20 / sau phút 12 |
| Highborne, Insane | 36–38 | 63–67 | 80–84 | 4:22 / 8:00 |
| Highborne, Normal | 19 | 30–33 | 37–38 | 5:44 / 10:50 |
| Highborne, Easy | 17 | 27 | 32 | 8:20 / sau phút 12 |

**Sửa kèm theo:** Voidling giờ nhận ra cây của Frozen Crown và vài loại cây khác. Trước đây trên map đó Voidling không nuốt được cả cây, kể cả khi người chơi điều khiển.

**Đã kiểm tra offline**
- Script qua `jasscheck` và pjass. Cả 13 map đã build lại và qua mọi bước kiểm tra.
- Mô phỏng (script thật của map chạy trong một bản game thu nhỏ viết bằng Python): 48 ván trên đủ 12 map, mỗi tộc hai vị trí xuất phát, ván nào cũng mở được mỏ mới. Thêm các ván xấu: bị đánh vào mỏ, cháy nhà food, mất nhà chính, bị quấy sớm; máy đều gượng dậy.
- Lượt tính nặng nhất dùng khoảng 52.000 trong 300.000 phép tính game cho phép một luồng.

**Mã nguồn** (`_aiw_src`, xem `BUILD.md`): `ra_code.j`, `ra_globals.j`, `ra_data.py` (kinh tế, nhà, lính, tướng), `ra_debug.j`, `ra_debug.py` (map thử); `gen_ai.py` sinh thêm `out\void.ai` và `out\highborne.ai` (phần quân).

### Máy không cài game cũng build được

Từ ngày 20/12, `install_all.py` đọc vài bảng dữ liệu gốc từ thư mục game 1.24, nên máy khác clone repo về sẽ dừng giữa chừng nếu không có game ở `E:\War3\Warcraft-3\Warcraft-3`.
- 15 bảng cần dùng giờ có bản sao trong `_aiw_src\ref_124` (1,8 MB). `MapGen\gamedata.py` đọc bản sao khi không có game; máy có game vẫn đọc từ game và tự cập nhật bản sao mỗi lần build.
- Không map nào thay đổi: cả 13 map build lại giống từng byte.
- Đã thử trên một bản clone không có game, không có thư mục model và không có Pillow: SkyIslands và sandbox ra giống từng byte.

### Highborne vào cả 12 map, nhà Sanctum of Artifice có model riêng, nâng cấp model mọi nhà Highborne, sandbox có hai tộc mới

Đã build lại cả 12 map và `(4)TestSandbox.w3x`. Mới kiểm tra offline, chưa thử trong game.

**Tộc Highborne** giờ có trong cả 12 map `(12)*_6v6_AI.w3x`: chọn ở sảnh bằng ô Handicap **80%** (Void vẫn là 90%). Chỉ người chơi dùng được, AI không chơi tộc này. Nội dung giống map thử HB6, cộng các thay đổi dưới đây.

**Sanctum of Artifice có model riêng.** Trước đây nhà này dùng lại model của Arcane Forge, chỉ to hơn và ngả vàng, nên dễ lẫn. Model mới làm từ các chi tiết sẵn có của tộc:
- Bệ đá tròn nhiều bậc, bốn trụ cong viền vàng khảm đá, ba cờ mang màu phe (cùng tấm thảm trước cửa).
- Ở giữa là giếng năng lượng, cột sáng, viên pha lê trong ba vòng đồng xoay và vòng rune sáng trên sàn. Khi đang huấn luyện, các vòng xoay nhanh hơn.
- Hai bệ trưng bày Arcane Construct và Crystal Bombard, hai thứ nhà này làm ra.
- Khi xây, các trụ mọc lên từ đất rồi pha lê sáng dần. Khi bị phá, quả cầu tắt và các trụ đổ ra ngoài.
- 34.671 tam giác. Giá, chỉ số và ô đất của nhà không đổi.

**Mười nhà còn lại: khung mượt hơn, texture chi tiết hơn.** Thiết kế cũ được giữ.

| Nhà | Tam giác trước | Tam giác sau |
|---|---|---|
| Highborne Sanctum / Spire / Palace | 12.809 | 22.565 |
| Arcane Conclave | 4.524 | 11.581 |
| Guard Barracks | 2.949 | 8.249 |
| Jeweled Garden | 3.295 | 8.242 |
| Hall of Champions | 1.172 | 5.687 |
| Altar of the Queen | 1.904 | 5.496 |
| Emporium | 1.869 | 5.028 |
| Sentinel Tower | 2.116 | 4.512 |
| Arcane Forge | 1.425 | 4.355 |
| Font of Eternity | 316 | 1.026 |

- Tháp, vòm và bồn tròn thật thay vì nhiều cạnh; tường phẳng vẫn phẳng.
- Ảnh tường chung 256 x 128 được vẽ lại ở 1024 x 512 (`Walls`), thêm ảnh gạch lát (`Ashlar`) và đồ trang trí (`Fittings`), mỗi ảnh 512 x 512. Pha lê có mặt cắt, thảm có hoa văn, giếng có nước phép chảy.

**File nhẹ hơn.** Có thêm một tộc nhưng mỗi map chỉ nặng 89,5 MB trở xuống (trước khi có Highborne: 62,5 MB; map thử HB6: 97 MB). GitHub không nhận file quá 100 MB.
- Bỏ các keyframe không hoạt ảnh nào dùng tới (riêng Faerie Dragon: 3,2 MB còn 1,3 MB sau nén) và làm tròn tọa độ tới 1/32 đơn vị. Đã so cả 66 model Void và 60 model Highborne trước và sau: xương không lệch, điểm lệch nhiều nhất 1/64 đơn vị.
- Texture 2048 của Void Thrasher còn 1024.

**Sandbox** `(4)TestSandbox.w3x`:
- Dãy nhà tướng có thêm **Altar of the Abyss** (Nhallish, Anomalus, Azeroth, Dimensius) và **Altar of the Queen** (Jarod Shadowsong, Lady Vashj, Dath'Remar Sunstrider, Illidan Stormrage). Ở sandbox, gọi tướng thứ hai và thứ ba không cần nâng nhà chính.
- Menu **Heroes** có trang **Void / Highborne**; **Race bases** có căn cứ của hai tộc.
- Chọn Handicap 90% hoặc 80% ở sảnh thì vào map có sẵn căn cứ Void hoặc Highborne. Ô Handicap của sandbox trước đây bị khóa, nay đã mở.
- Sandbox nặng 88 MB (trước: 37 MB) vì có đủ model của hai tộc.

**Mã nguồn** (`_aiw_src`, xem `BUILD.md`):
- `hb_artifice.py` (nhà mới), `hb_build.py`, `hb_walls.py`, `pnmesh.py` (mười nhà cũ), `rc_sandbox.py` (hai tộc trong sandbox). `patch_map.py` thêm Highborne ngay sau Void.
- Model Void đã chuyển được lưu trong `assets\void`, Highborne trong `assets\highborne`, nên máy không có thư mục tải về vẫn build ra đúng map này.
- `install_all.py` build bốn map một lúc và nhớ file đã nén: cả 13 map mất khoảng một phút. Map vượt 100 MB bị báo lỗi.
- `MapGen\slim.py` có thêm `trim_keys()` và `round_mdx()`.

### Highborne: dựng lại model Warden, Arcane Construct và Crystal Bombard (map thử HB6)

Map thử mới `AIWarDebug\(12)GreatRiver_HB6.w3x` (tên ở sảnh **[HIGHBORNE TEST 6] Great River 6v6**), có mọi thứ của HB5; HB5 đã xóa. Chưa thử trong game.

Đây là ba unit ít đa giác cuối cùng của tộc, được dựng lại theo cùng cách với ba unit của HB5. Bộ xương và mọi hoạt ảnh cũ được giữ nguyên.

| Unit | Tam giác trước | Tam giác sau | Texture mới |
|---|---|---|---|
| Highborne Warden | 685 | 36.903 | WardenA, WardenB, WardenC (1024 x 1024) |
| Arcane Construct | 679 | 35.022 | Construct (1024), ConstructFlow (512), ConstructCore (256), ConstructRim (128) |
| Crystal Bombard | 558 | 34.812 | Bombard (1024), BombardRunes (512), dùng chung Flow, Core và Rim của Construct |

- **Warden:** thân, ủng và bao tay của Tyrande Ascended, khuôn mặt của Spellbreaker. Phần còn lại làm mới theo thiết kế cũ: mũ mặt nạ, vai giáp, giáp đùi, áo choàng viền vuốt, vành trăng với cánh lông, đuôi tóc, glaive. Có chân dung mới (21.590 tam giác), miệng cử động khi nói.
- **Arcane Construct:** bản làm đầu tiên có mặt elf và thân đá, đã bỏ theo yêu cầu. Nay nó là một thực thể năng lượng: các luồng sáng chạy lên bốn chân, xoắn lại thành thân người rồi tỏa ra hai tay. Không có mặt, trong mũ chỉ có ánh sáng.
  - Ánh sáng chảy dọc thân nhờ texture động.
  - Các tấm giáp (đỏ sẫm, viền bạc, màu phe) nổi quanh người chứ không gắn vào thân. Giáo pha lê và khói phép cũ được giữ.
  - Mô tả trong game được viết lại cho khớp, không còn nói là người đá.
  - **Âm thanh đổi từ người đá sang phép thuật**, đều là tiếng có sẵn của game: giọng ngân của Obsidian Statue; mỗi cú vung giáo có tiếng năng lượng (DestroyerMissileLaunch), lúc chạm có tiếng phép nổ (SorceressMissileHit), trước đây đánh không có tiếng; khi chết là tiếng ngân (ObsidianAvengerDeath) rồi tiếng tan của Wisp (WispDeath), cũng là tiếng mới.
  - Bỏ ba tiếng không hợp: máy hơi nước khi di chuyển và tiếng giáp kim loại khi bị đánh (thừa hưởng từ Siege Engine), bước chân nặng của model cũ.
- **Crystal Bombard:** làm mới toàn bộ theo thiết kế cũ. Hai dầm chạm rune, trục năng lượng với các tấm đồng xoay quanh, cụm pha lê, ba tấm khiên lông vũ mang màu phe, bốn bánh xe là vòng rune sáng xoay ngược chiều nhau. Chớp sáng khi bắn và vụ nổ khi chết của model cũ được giữ.
- **Áo choàng của Warden khi đánh:** MDX chỉ cho mỗi điểm một nhóm xương chia đều, nên chỗ hai bên áo tách nhau bị giật bậc. `kitbash.fitted()` chọn nhóm xương theo vị trí thật của vải trong mọi hoạt ảnh; chỗ lệch nhiều nhất giảm từ khoảng 40 xuống 17 đơn vị.
- **Sửa hướng sáng của ba unit HB5:** khiên, kiếm, vương miện, giáp hông báo, bao vàng và bó gỗ có vài mặt nhận sáng từ phía sau. Hình dáng không đổi.
- Mỗi geoset của model mới không quá 13.521 điểm và không model nào quá 30.573 điểm; model Xal'atath Voidflame đang chạy trong game có 16.117 và 30.689.
- **Mã nguồn** (`_aiw_src`): thêm `hb_warden.py`, `hb_energy.py` (thân bằng luồng sáng, texture động), `hb_construct.py`, `hb_bombard.py`; `kitbash.py` ghi được texture động (TXAN), texture lặp và đổi được sự kiện âm thanh của model (`Base.event`). `hb_assets.py` dựng sáu model song song: bước tạo asset còn khoảng 45 giây, file ra giống hệt từng byte.
- Map nặng 97 MB (HB5: 89 MB).

### Highborne: dựng lại model Palace Guard, Nightsaber Rider và Servant (map thử HB5)

Map thử mới `AIWarDebug\(12)GreatRiver_HB5.w3x` (tên ở sảnh **[HIGHBORNE TEST 5] Great River 6v6**), có mọi thứ của HB4; HB4 đã xóa. Chưa thử trong game.

Ba unit này dùng model cổ điển ít đa giác, thua hẳn các model khác cùng tộc. Theo yêu cầu, chúng được làm lại với chi tiết thật chứ không chỉ bo tròn. Bộ xương và mọi hoạt ảnh cũ được giữ nguyên, nên cách đứng, đi, đánh, vác gỗ, vác vàng vẫn như cũ.

| Unit | Tam giác trước | Tam giác sau | Texture mới (1024 x 1024) |
|---|---|---|---|
| Palace Guard | 962 | 25.053 | WarriorA, WarriorB |
| Nightsaber Rider | 1.410 | 34.841 | WarriorA, WarriorB (dùng chung), RiderMount |
| Highborne Servant | 581 | 30.690 | ServantA, ServantB |

- **Nguồn của các phần** (model trong thư mục `E:\War3\Model\Highborne`):
  - Palace Guard và người cưỡi: thân và giáp của Tyrande Ascended, khuôn mặt của Spellbreaker, tóc của Tyrande.
  - Báo: thú cưỡi của Aszune, lông đổi sang đen, giáp đổi sang bạc và tím.
  - Servant: thân, mặt, tóc và giáp vai của Highborne Mage.
  - Làm mới theo thiết kế cũ: kiếm, khiên, vương miện, khố, tấm giáp hông báo, băng chân, cuốc, bao vàng, bó gỗ, tạp dề.
- **Khuôn mặt có biểu cảm:** mắt chớp và liếc, lông mày, hàm. Unit nhăn mặt và há miệng khi đánh, đau đớn khi chết.
- **Chân dung:** Palace Guard và Nightsaber Rider có chân dung mới (10.794 tam giác); Servant trước đây không có chân dung riêng, nay có (11.417 tam giác). Miệng cử động theo lời nói.
- **Màu phe:** kiếm, khố, đá quý, yên và băng chân của báo; giáp vai, bao tay và tạp dề của Servant.
- **Tay của Servant khi vác vàng:** model cũ để bàn tay phải chạm mặt ở vài hoạt ảnh; nay tay luôn nắm miệng bao.
- Vùng bao (extents) của mọi hoạt ảnh được tính lại theo hình mới.
- **Mã nguồn** (`_aiw_src`): `kitbash.py` (ghép phần của model này lên xương của model khác), `texatlas.py` (gộp texture), `forge.py` (dựng kiếm, khiên, đồ kim loại), `hb_remake.py`, `hb_rider.py`, `hb_servant.py`; `hb_assets._remake()` gọi chúng sau bước thu gọn, nên texture mới giữ 1024 và chân dung giữ hoạt ảnh nói.
- Phần model Highborne nặng thêm khoảng 8 MB sau khi nén.

## 2026-12-22

### Highborne: sửa sau lần thử 3 (map thử HB4)

Map thử mới `AIWarDebug\(12)GreatRiver_HB4.w3x` (tên ở sảnh **[HIGHBORNE TEST 4] Great River 6v6**); HB3 đã xóa. Chưa thử trong game.

- **Archer đứng chữ T khi đứng yên hoặc đang đánh.**
  - Nguyên nhân: Stand 5 và Stand Hit 1 dùng chung khung hình với Stand 1, và Attack 2 dùng chung với Attack 1. Game 1.31 tìm khóa hoạt ảnh bằng cách đi tới theo thời gian, nên hoạt ảnh nào bắt đầu bên trong một hoạt ảnh trước đó sẽ không tìm thấy khóa nào và hiện tư thế gốc. Game chọn ngẫu nhiên giữa các biến thể Stand và Attack, vì vậy lúc thì bình thường, lúc thì chữ T.
  - Cách sửa: `mdxdown.retime()` thay cho `add_decay()`. Hàm này chép khóa của các hoạt ảnh dùng chung sang khung riêng sau khung cuối, sắp khóa của mọi track theo thời gian, và đặt Decay trên khung riêng.
  - Kiểm tra: một bản mô phỏng cách game tìm khóa không còn thấy hoạt ảnh lỗi nào trong các model Highborne. Trước khi sửa có lỗi ở 5 hoạt ảnh của Archer, Stand 4/5 của Phoenix, và Birth của Arcane Forge (khóa không theo thứ tự).
- **Nhà mới: Sanctum of Artifice**, ở chỗ trống của Blacksmith trong bảng xây (phím S).
  - Lore: nơi các pháp sư Zin-Azshari đúc sức mạnh của Giếng Vĩnh Hằng vào đá và pha lê. Vai trò như Workshop của Human.
  - Model: cả 10 model công trình của map Nightborne đã được dùng hết, nên nhà này dùng model Arcane Forge nhuộm vàng, to hơn 15%.
  - Chỉ số: 160 vàng, 120 gỗ, 60 giây, 1200 máu. Cần Spire of Eternity và Arcane Forge.
  - Crystal Bombard (phím B; model Star Navigator của map Nightborne): công thành bắn xa 1150 (gần nhất 250), sát thương lan, 52-64 mỗi 3,5 giây, không bắn được quân bay. 200 vàng, 70 gỗ, 3 food.
  - Arcane Construct (phím C; model Construct của map Nightborne; cần Palace): người đá cận chiến, 850 máu, giáp 3, đánh kiểu công thành 41-50, mạnh khi đánh nhà. 220 vàng, 80 gỗ, 4 food.
  - Thợ sửa được cả hai unit.
  - Nghiên cứu: Starfire Crystals (Bombard thêm 2 xúc xắc sát thương, khoảng +14) và Arcane Expulsion (cần Palace; Construct đánh lan 40% sát thương trong bán kính 200).
- **Hiệu ứng mới**, lấy từ map Nightborne (`hb_assets.MAP_FX`):
  - Đạn của Archer và Vashj (mũi tên Nightborne), Spellbreaker (Spellblade), Arcanist (First Counselor), Sorceress (AstroProj), Dath'Remar (Magistrix), Illidan (Sentinel), Arcane Wyrm (Final Verdict), Crystal Bombard (Construct Missile).
  - Jarod:
    - Shadowsong Charge: biến mất trong ánh xanh, hiện ra bằng Warp In, vết vuốt sáng trên mục tiêu.
    - Rally of the Guard: Concordance Aura.
    - Hold the Line: Soul Discharge khi hô, Fated Path trên quân được tăng sức.
  - Vashj:
    - Enchanted Arrows: Dimensional Distort.
    - Arrow Storm: đạn Warden, kèm mưa sao Cometstorm trên vùng bắn.
  - Dath'Remar:
    - Arcane Missiles: Starfire Volley.
    - Brilliance of the Well: Mana Aura.
    - Arcane Explosion: Supernova Pulse.
  - Illidan:
    - Arcane Torrent: Valiant Charge Royal.
    - Ley Blink: Blink Blue / Warp In.
    - Gift of Sargeras: Null Bomb.
  - Warden:
    - Shadow Step: Blink Blue / Warp In.
    - Moonglaive Flurry: glaive tím, kèm Reaper's Claws.
  - Arcanist:
    - Heal đổi thành Restoring Rays (icon và hiệu ứng riêng).
    - Arcane Infusion có vòng Focusing Band trên quân được buff.
  - Daemonic Arrow và Boomer Scroll SD của map không được dùng: chúng cần texture Reforged mà 1.31 không có.
  - Hiệu ứng do script tạo được giữ 1-3,5 giây (`HB_TimedFx`) rồi xóa trong `HB_Tick`.
  - Đòn đánh cận chiến (Palace Guard, Jarod, Warden...) chưa có hiệu ứng. Muốn có phải bắt từng đòn trong trigger sát thương, dễ gây giật như trước.
- `mdxdown.edit_tracks` đọc khung sự kiện (EVTS) dạng số có dấu: model AstroProj có khung -100.
- Map nặng thêm khoảng 1 MB (thêm 58 file).

### Giới hạn tướng: không gọi được tướng cuối cùng (sửa trong `hl_code.j`, 12 map chưa dựng lại)

Tìm ra qua log map thử Highborne 2. Lỗi có từ bản chặn tướng lúc bấm lệnh (54aab41), nên có trong cả 12 map hiện tại, với mọi tộc.

- Game xét yêu cầu "Free Hero Slot" sau sự kiện bấm lệnh. Script lại đóng chỗ trống ngay trong sự kiện đó, nên lệnh lấp chỗ cuối cùng luôn bị từ chối: không gọi được tướng thứ 3 dù dư vàng, và máy ở nhà chính cấp 1 không gọi được tướng đầu tiên. Nay chỗ trống chỉ đóng sau khi script xác nhận lệnh đã lấy tiền hoặc tướng đã bắt đầu luyện (`HL_DoVerify`).
- Lệnh của máy không còn được đếm lúc bấm: máy tiêu tiền liên tục nên không xác nhận được (log: số lệnh hủy chờ của máy lên tới 67). Máy được xét lúc tướng bắt đầu luyện; tướng vượt giới hạn lúc đó đã trả tiền nên luôn bị hủy, và game hoàn tiền.

### Highborne: sửa sau lần thử 2 (map thử HB3)

Map thử mới `AIWarDebug\(12)GreatRiver_HB3.w3x` (tên ở sảnh **[HIGHBORNE TEST 3] Great River 6v6**), có cả bản sửa giới hạn tướng ở trên; HB2 đã xóa. Chưa thử trong game.

- **Texture model Reforged** (Sorceress xám, Archer trông kỳ quái): các model mượn texture Reforged mà 1.31 không có, và bản trước thay chúng bằng texture khác của chính model, vốn có bố cục UV khác nên hình bị loạn. Vẫn giữ các model Reforged trong thư mục (theo yêu cầu không tự đổi model). Cách thay mới nằm trong `_aiw_src\rfbake.py` và bảng `REFORGED` của `hb_assets.py`, ưu tiên theo thứ tự:
  - File cùng tên có trên đĩa: `Human_Sorceress_Main_Diffuse` và `NightElf_Tyrande_Main_Diffuse` trong thư mục Tyrande Ascended (Jarod, Vashj, Spellbreaker).
  - Texture vẽ lại trên cùng bố cục UV, tìm bằng cách chấm điểm khoảng 540 texture trong `E:\War3\Model`: màu hai bên mỗi đường cắt UV của model phải liền nhau (khoảng 0,3 là texture đúng của model, 0,8-1 là không liên quan). Tìm được: `body.dds` của Spellbreaker cho da, mặt, áo của Sorceress và giáp vai của Archer (0,26); texture chính của Sylvanas cho tay Sorceress và giáp Queen's Champion (0,23); `Azshara_body` cho Vashj và Illidan (0,11); `RS1_ale02` của Elune cho Jarod (0,28); `nejaina_weapon` cho gậy Queen's Champion (0,16); `Azshara_Head` cho Queen's Champion (0,31).
  - Không có texture khớp (cung, bao tên và mũi tên của Archer; đầu gậy pha lê và bao tay của Sorceress; kiếm Jarod; cánh kiếm Spellbreaker...): tô một texture mới 128 px theo đúng bố cục UV của phần đó, màu lấy từ chính model: viền kim loại, rãnh tối, mặt vát, bóng theo pháp tuyến. Tóc giữ như cũ.
  - Áp dụng cho cả 7 model Reforged có texture thiếu: Jarod, Vashj, Illidan, Queen's Champion, Sorceress, Archer, Spellbreaker. Texture giống hệt nhau chỉ giữ một bản. Map nặng thêm khoảng 0,5 MB.
  - Lưng áo choàng của Archer có tên tác giả model ("Innefews") vẽ sẵn trong texture; giữ nguyên.
- **T-pose:** xác Archer đôi khi đứng chữ T. Kiểu chết của nó phân hủy dần, mà model không có hoạt ảnh Decay, nên game vẽ tư thế gốc. Sorceress, Queen's Champion, Warden và đống đổ nát của Arcane Conclave, Emporium, Font of Eternity cũng vậy. `mdxdown.add_decay()` thêm Decay Flesh/Decay Bone (công trình: Decay) lấy từ khung cuối của Death.

## 2026-12-21

### Giới hạn tướng: nghiên cứu bị hủy hoặc tính là tướng (sửa trong `hl_code.j`, 12 map chưa dựng lại)

Tìm ra qua log map thử Highborne 1. Lỗi có từ bản chặn tướng lúc bấm lệnh (54aab41), nên có trong cả 12 map hiện tại, với mọi tộc.

- Game coi mọi id viết hoa chữ đầu là tướng, kể cả nghiên cứu (`R...`) và đồ (`I...`). Vì vậy `HL_OnOrder` tính mỗi lệnh nghiên cứu là một tướng đang chờ luyện (nút tướng xám đi tới 4 phút), và khi đã đủ tướng thì hủy luôn nghiên cứu (log: Sorceress Adept Training bị hủy 3 lần, Backpack, Defend, Moonsteel Blades...). Nay chỉ id bắt đầu bằng H, O, U, E, N mới là tướng (đã soát: mọi tướng trong map đều vậy, mọi nghiên cứu bắt đầu bằng R, mọi đồ tự làm bằng I).
- Lệnh mua tướng mà game từ chối (thiếu vàng, gỗ hoặc food) vẫn bị tính là tướng đang chờ, nên chỗ trống tướng đóng lại một lúc lâu. Nay một chút sau lệnh, script xem lệnh có lấy vàng hoặc gỗ không, hoặc tướng đã bắt đầu luyện chưa; nếu không thì bỏ đếm (`HL_Verify`). Lệnh vượt giới hạn mà game đã từ chối thì không gửi lệnh hủy nữa, để lệnh hủy không lấy mất món khác trong hàng chờ (`HL_Took`).

### Tộc Highborne (map thử, chưa vào 12 map)

Tộc thứ 6, chọn ở sảnh bằng **Handicap 80%** (chỉ người chơi; Handicap trả về 100% khi vào trận). Mới có trong map thử `AIWarDebug\(12)GreatRiver_HB2.w3x` (tên ở sảnh **[HIGHBORNE TEST 2] Great River 6v6**; bản 2 có bản sửa giới hạn tướng ở trên, bản 1 đã xóa), dựng bằng `_aiw_src\hb_debug.py` từ map 12 người thật, kèm lệnh thử và log của map thử Void (`-vgold`, `-vfast`, `-vsee`, `-vlvl N`, `-vunit XXXX`, `-vinfo`, `-vlog`). Chưa thử trong game, chưa có AI. `hb_debug.inject()` là phần sẽ đưa vào `patch_map.build()` khi đã thử xong.

- **Model:** công trình lấy từ map Nightborne v2.02 trong `E:\War3\Model\Highborne`; lính và tướng từ thư mục Hero/Unit của gói (`_aiw_src\hb_assets.py`). Model Reforged hạ xuống định dạng 1.31 bằng `vd_assets.reforged()`, nay nhận thư mục gói khác qua tham số `pack`. Texture Reforged mà 1.31 không có được thay bằng màu (tóc bạc, da Warden...). Texture tối đa 256, bỏ hoạt ảnh chân dung thừa. Bản đã chuyển nằm trong `_aiw_src\assets\highborne\` (231 file, kèm `stamp.txt`), nên máy không có gói tải về vẫn dựng được. Map nặng thêm khoảng 17 MB (62,5 → 79,8 MB).
- **Công trình** (nút xây đặt đúng chỗ công trình Human tương ứng): Highborne Sanctum → Spire of Eternity → Palace of Zin-Azshari, Font of Eternity (+10 food; Waters of Eternity hồi mana cho quân xung quanh), Altar of the Queen, Guard Barracks, Arcane Forge, Arcane Conclave, Hall of Champions, Jeweled Garden, Sentinel Tower → Moonfire Tower / Arcane Tower, Highborne Emporium.
- **Lính:** Servant (thợ, xây như Human), Palace Guard, Highborne Archer, Spellbreaker, Arcanist, Sorceress, Nightsaber Rider, Highborne Warden (Shadow Step, Moonglaive Flurry), Queen's Champion (Queen's Devotion), Faerie Dragon, Arcane Wyrm (Arcane Breath sau nghiên cứu). Lính gốc night elf hồi máu cả ngày như lính Human.
- **Tướng** (Q/W/E 3 cấp, R cấp 6):
  - Jarod Shadowsong (STR): Shadowsong Charge (bolt choáng, Jarod tới cạnh mục tiêu), Rally of the Guard, Shadowsong Resolve, Hold the Line (giáp + 30% tốc đánh 15 giây).
  - Lady Vashj (AGI): Enchanted Arrows, Mana Shield, Handmaiden's Grace (né đòn + tốc chạy), Arrow Storm.
  - Dath'Remar Sunstrider (INT): Arcane Missiles, Brilliance of the Well, Arcane Explosion, Arcane Phoenix (chết thì hóa trứng).
  - Illidan Stormrage (INT): Mana Siphon, Arcane Torrent, Ley Blink, Gift of Sargeras.
- **Nghiên cứu:** vũ khí/giáp 3 cấp đổi icon theo cấp (RB01-RB04), huấn luyện Arcanist/Sorceress (RB05/RB06), Highborne Longbows, Highborne Vigor, Arcane Breath; dùng chung Defend, Control Magic, Magic Sentry, Backpack, Improved Lumber Harvesting, Improved Masonry.
- **Script** `_aiw_src\hb_code.j` + `hb_globals.j`: nhận người chơi Highborne, Sanctum và 5 Servant cạnh mỏ vàng, các phép cần script ở trên. Luật thắng/thua và giới hạn tướng tính nhà chính Highborne như của Void; `hl_code.j` tính hB21 là cấp 2, hB22 là cấp 3.
- Không dùng Tyrande Ascended trong gói: tướng Tyrande (H0TY) đã dùng model tương tự, và Tyrande không phải Highborne.
- **Sửa sau lần thử 1:** nút luyện Servant bị xám với yêu cầu "Free Hero Slot". Game coi các id chỉ khác chữ hoa/thường là một (tên, mô tả, icon, yêu cầu trộn vào nhau), mà Servant là `hB01` còn Jarod là `HB01`; tương tự Palace Guard/Vashj, Highborne Archer/Dath'Remar, Spellbreaker/Illidan. Bốn tướng đổi id thành `HH01`-`HH04`. `hb_debug.case_clashes()` dừng build khi map có cặp id như vậy (map thật hiện không có cặp nào). Lời chào và `-vinfo` của map thử nay nhận ra người chơi Highborne.

## 2026-12-20

### Queen Azshara: model Highborne mới

Dạng Highborne (H0MB, sau khi thắng khảo nghiệm Lady Malande) đổi sang model **Highborn Azshara (Sponsored by Choomba)**, bản **Nightraven Edit** (vindorei, Choomba, The Nightraven), kèm chân dung riêng. Dạng night elf (H0MA) giữ model cũ. Chưa thử trong game.

- Model là bản Reforged 1200. `_aiw_src\vd_assets.reforged()` nay đọc được bản 1100/1200 (`v1100_to_1000`), tìm texture cạnh model trước, và nhận texture thay thế (`subst`).
- Mắt và trang sức dùng hai texture của game Reforged mà 1.31 không có (Druid of the Claw, Warden): mắt thành màu bạc phát sáng (vẽ không bóng), trang sức thành màu vàng. Tấm nền của chân dung thành màu đen.
- Texture DDS đổi sang BLP, cạnh dài nhất tối đa 512.
- Bản đã chuyển nằm trong `_aiw_src\assets\azshara\highborne\` kèm `stamp.txt`. Build chỉ chuyển lại khi model tải về hoặc bộ chuyển đổi thay đổi; máy không có thư mục tải về hoặc không có Pillow dùng bản đã lưu.
- Bỏ model Highborne cũ (Azshara2) và `drop_alternate`: model mới không có hoạt ảnh "Alternate" đi khom.
- Build: bước slim (chế độ "max") vẫn hạ texture tướng còn tối đa 256. `sizes.py` tự đổi tỉ lệ H0MB từ 0,93 lên 1,13 vì thân model mới thấp hơn, nên chiều cao trên màn hình như trước.
- Đã dựng lại từ MapGen cả 12 map và sandbox (đều qua kiểm tra script và kiểm tra model). So với bản trước, chỉ các file Azshara, `war3map.imp` và tỉ lệ H0MB trong `war3map.w3u` thay đổi; mỗi map nặng thêm khoảng 0,2 MB.

### Tộc Void (đã vào cả 12 map)

Tộc thứ 5, chọn ở sảnh bằng **Handicap 90%** (chỉ người chơi; Handicap trả về 100% khi vào trận). Đã thử qua 10 bản map thử (`_aiw_src\vd_debug.py`), nay `patch_map.build()` đưa vào cả 12 map (`vd_debug.inject(debug=False)`, `vd_data.apply`, `vd_assets`; map nặng thêm khoảng 19 MB, cờ khóa Handicap 0x20 của w3i được bỏ). Lệnh thử (`-vgold`...) và log chỉ có trong map thử; `vd_debug.py` chạy trên map đã có Void thì chỉ thêm phần thử. Chưa có AI cho tộc Void. Model Void đọc từ `E:\War3\Model\Void`, chưa chép vào `assets\`, nên máy khác chưa build lại được phần này. Log gỡ lỗi của giới hạn tướng gọi qua biến `HL_NoteFn` (chỉ map thử đặt), để bước kiểm tra ExecuteFunc của build không báo thiếu hàm.

- **Kinh tế:** Void-crafted Hall → Nethershrine → The Great Rift. Naaru Shard (gốc wisp) biến thành công trình như elf và hút vàng ở Void Siphon (như mỏ undead). Voidling (gốc ghoul) ăn cả cây: cây đang bị chặt hóa Crystalsong Tree, chỉ mang về khi cây hết (sức chứa 100, 2 gỗ mỗi nhát). Công trình cần blight như undead, trừ nhà chính và Void Gate.
- **Mạng cổng:** Void Gate, Great Rift và các rift tạm. Bind Gate nối 2 cổng (mỗi cổng 1 liên kết), Sever cắt. Lính của mình và đồng minh chuột phải vào cổng đã nối thì ra ở cổng kia với hiệu ứng Void Teleport theo màu người chơi; mỗi unit 3 giây 1 lần; cổng bị đánh trong 3 giây qua thì đóng.
- **Công trình:** Shadow Bunker (+10 food, nhận gỗ, nâng lên Void Bunker), Altar of the Abyss, Abyss Rift, Bastion of Lament (4 nâng cấp RV01-RV04), Prison of the Tortured, Dark Shrine, Shatter Spire, Shrine of Whispers.
- **Lính:** Voidling, Rift Witch (Phase Step), Void Drake, Void Terror (Phase Charge), Void Lord (Void Rift, Shadow Mend), Void Sorceress (Curse, Dark Barrier, Banish), Void Golem (model Reforged đã hạ cấp; miễn phép, Rift Slam), Void Thrasher, Nether Dragon, Void Shade (luyện ở nhà chính, Anchor Rift).
- **Tướng** (đều có Gate Walker: niệm 1,5 giây rồi tới một Void Gate của mình, hồi 60 giây): Nhallish (STR), Anomalus (INT), Abyssal Hydra (AGI), Dimensius the All-Devouring (STR, model mới; texture thu từ 2048 xuống 1024). Bản triệu hồi của Heart of Dimensius đổi tên thành Avatar of Dimensius.
- **Sửa sau lần thử đầu (map thử `(12)GreatRiver_VOID3.w3x`):**
  - Map không mở được ở sảnh vì script có số dạng `1.0e20` (game không hiểu); `vd_debug.py` nay chặn kiểu số này.
  - Map thử tắt "Fixed Player Settings" để chỉnh được Handicap.
  - Phím tắt bị thừa chữ ("HHall"): sửa cách tô màu chữ tắt.
  - Altar bán tướng như lính (không giới hạn 3, không chờ) và còn tướng Undead: nay luyện tướng như altar thường.
  - Vị trí nút xây, luyện và nghiên cứu theo đúng công trình Undead tương ứng; Void Gate ở ô trống cuối.
  - Nâng cấp vũ khí/giáp đổi tên và icon theo từng cấp; thêm nghiên cứu cho các nhà lính (Void Hunger, Phase Step, Adept/Master Training, Phase Charge, Rift Slam, Annihilation, Phase Out, Anchor Rift) và Backpack ở nhà chính.
  - Naaru Shard đổi gốc từ wisp sang acolyte (vẫn race Night Elf để xây kiểu elf) để khai thác vàng; map thử ghi lệnh của Naaru vào log.
  - Thu nhỏ công trình Void cho bằng công trình Undead, thu nhỏ Void Thrasher và Nether Dragon.
  - Void Golem tàng hình vì khung bao (extent) của model Reforged bằng 0: nay tính lại từ đỉnh, chỉ giữ LOD 0.
  - Dimensius có ô vuông nhấp nháy vì texture hiệu ứng mất kênh alpha khi đọc lại: nay giữ nguyên texture gốc, chỉ thu nhỏ texture trên 1024 và đọc đúng alpha.
  - Abyssal Hydra thành lính T3 ở Dark Shrine; tướng thứ 3 nay là Prime Worldsoul Azeroth (INT, model Reforged đã hạ cấp; Worldfire, Ley Line Step, Pulse of the World, Heart of Azeroth).
- **Sửa sau lần thử thứ hai và ba (map thử `(12)GreatRiver_VOID5.w3x`):**
  - Crash khi lính Dark Shrine xuất hiện: model Reforged (Void Golem, Azeroth) để chỉ số nhóm xương 255 ở mọi đỉnh, trọng số thật nằm trong SKIN. `mdxdown.py` nay dùng SKIN khi chỉ số nhóm không hợp lệ; `modelcheck.py` kiểm thêm chỉ số mặt, nhóm xương và danh sách xương của từng geoset (13 map thật đều sạch).
  - Không khai thác được Void Siphon ("Unable to use a Haunted Gold Mine"): game chỉ cho thợ race Undead dùng mỏ ma. Naaru Shard nay là thợ Undead và xây như Acolyte (gọi nhà ra rồi đi tiếp, có Unsummon); bản thử cho Naaru hoá thành nhà kiểu elf đã bỏ theo yêu cầu.
  - Altar chỉ cho 1 tướng và tướng thứ 2 bị xoá, trả tiền: script giới hạn tướng theo cấp nhà chính (`hl_code.j` `HL_Allowed`) chỉ nhận nhà chính cấp 2/3 của 4 tộc gốc. Nay Nethershrine tính là cấp 2, The Great Rift là cấp 3; altar Void dùng đúng luật altar gốc (tướng thứ 2 cần nhà chính cấp 2, thứ 3 cần cấp 3, tướng đang luyện cũng tính).
  - Bị cảnh báo mất nhà chính và lộ vị trí: luật melee gốc chỉ đếm 4 nhà chính có sẵn. Map dùng bản sao luật thắng/thua (`VDM_InitVictoryDefeat`) có tính cả nhà chính Void.
  - Naaru Shard dùng model Naaru đỏ.
- **Sửa sau lần thử thứ tư và năm (map thử `(12)GreatRiver_VOID10.w3x`):**
  - **Giới hạn tướng: chặn hẳn thay vì hoàn tiền.** Game chỉ đếm 24 tướng gốc (danh sách `[HERO]` của game) cho giới hạn tướng và luật "tướng thứ 2 cần nhà chính cấp 2"; tướng riêng của map (H0**, HV**) không được đếm, nên trước đây mua được quá giới hạn rồi mới bị hoàn tiền. Nay mọi tướng mà altar luyện hoặc Hall bán (55 tướng, gồm 24 tướng gốc) cần thêm nâng cấp ẩn `RHL1` "Free Hero Slot" (`hl_data.py`). `hl_code.j` (`HL_Update`) cho người chơi nâng cấp này khi còn chỗ, và lấy lại khi đủ tướng, nên nút tướng tự xám đi với lý do trong tooltip. Cập nhật ngay khi luyện / mua / hủy tướng, khi xây / nâng / mất nhà, và mỗi 1,2 giây cho từng người. Tướng đang chờ hoặc đang luyện ở altar tính như đã có tướng. Lần thử thứ sáu: bấm nhanh 3 tướng ở altar khi chỉ còn 1 chỗ thì cả 3 vào hàng chờ (chỗ chỉ đóng khi tướng đầu bắt đầu luyện), tướng thứ hai luyện xong bị hoàn tiền và không hiện lại ở altar. Nay lệnh luyện tướng được kiểm tra ngay lúc bấm (`HL_OnOrder`): còn chỗ thì tính ngay và đóng chỗ trước lần bấm sau, hết chỗ thì hủy lệnh đó ngay (game trả tiền; lệnh hủy luôn lấy món mới nhất trong hàng chờ, đúng là món vừa bấm). Lệnh mà script không thấy (máy) được kiểm tra lúc bắt đầu luyện. Hoàn tiền giữ lại làm dự phòng; tướng luyện xong rồi bị xóa vẫn chưa rõ vì sao không hiện lại (game đếm 0, giới hạn loại 1), map thử nay thử luyện lại khi mở chỗ, rồi với giới hạn loại +1, và ghi kết quả. `patch_map.py` đã gọi `hl_data.py`, nhưng 12 map thật chưa dựng lại.
  - Tướng bị hoàn tiền vì vượt giới hạn không còn xuất hiện ở altar và các Hall. Lần thử thứ năm (VOID7) cho thấy số game đếm cho loại tướng đó đã về 0, nên không phải game đếm nhầm. Nghi do xóa tướng ngay trong sự kiện luyện / mua của game. `hl_code.j` nay hoàn tiền ngay nhưng xóa tướng ở bước kế tiếp (`HL_Remove`, timer 0 giây); tướng mua ở Hall được trả lại vào kho của Hall đó (`AddUnitToStock`). Biến mới ở `hl_globals.j`. Áp dụng cho mọi tộc, nhưng 12 map thật chưa dựng lại. Map thử, nửa giây sau khi hoàn tiền, ra lệnh cho altar luyện lại tướng đó rồi hủy ngay, và ghi altar có nhận lệnh không.
  - Prime Worldsoul Azeroth không hiện model. Model có một ô texture rỗng, không phải texture thay thế; trong khoảng 100 model của map chỉ Azeroth có ô như vậy. `vd_assets.py` nay trỏ ô đó tới texture chính. `modelcheck.py` báo lỗi mọi ô texture rỗng, kể cả ô không dùng (13 map thật vẫn sạch). Chưa chắc đây là nguyên nhân duy nhất.
  - Voidling không chặt gỗ tiếp. Log lần thử thứ năm: Voidling nào ăn hết một cây pha lê thì sau đó nhận lệnh chặt nhưng không chặt nữa. Script ra lệnh "về nhà" ngay trong sự kiện cây chết, tức giữa nhát chặt của game. Nay lệnh về nhà ra ở nhịp kế tiếp (0,1 giây sau, `VD_HomeEach`); về tới nhà mà đứng yên thì Voidling tự quay lại cây gần chỗ cũ. Chuột phải vào cây cũng tính là đang ăn, nên chuyến đầu cũng hóa cây pha lê (trước chỉ lệnh Gather mới hóa). Thợ chuột phải vào The Great Rift (vừa là nhà chính vừa là cổng) không còn bị tính là đi qua cổng. Map thử ghi lệnh và trạng thái của từng Voidling, mỗi lần nhận gỗ.
  - Abyssal Hydra to hơn (cỡ 0,6 → 0,8).
  - Void Gate không có trong bảng xây: nút nằm ở ô cuối (3,2), bị nút Cancel của bảng xây che. Nay ở ô (0,2), chỗ của Vortex of Sacrifice.
  - Bỏ Vortex of Sacrifice. Void Shade luyện ở nhà chính (cần Nethershrine như trước, 60 vàng), Anchor Rift nghiên cứu ở nhà chính. Tốc chạy của Void Shade 350 → 450.
- **Chưa có:** AI cho máy chơi Void, và chỉ số chưa cân bằng.
- File mới: `vd_assets.py` (model/texture, cần Pillow), `vd_data.py`, `vd_globals.j`, `vd_code.j`, `vd_debug.j`, `vd_debug.py`. Map thử nặng 62 MB.

### Sửa đòn đánh dùng nhầm vũ khí phụ (sát thương rất bé)

Mỗi unit WC3 có 2 vũ khí. Game dùng vũ khí 1 nếu nhắm được mục tiêu, không thì dùng vũ khí 2. Script và dữ liệu map chỉ chỉnh vũ khí 1 (sát thương, các mốc tăng sức mạnh), nên unit nào phải dùng vũ khí 2 thì đánh bằng chỉ số gốc rất thấp.

- **Lấy gốc Doom Guard (`nbal`), vũ khí 1 gốc chỉ đánh không quân:** đánh lính mặt đất toàn bằng vũ khí 2 gốc 34+1d8.
  - Khảo nghiệm: Illidan (`n1L1`, Lich King), Archimonde (`n1E1`, Elune), Emperor Dagran (`n1M1`, Magni). Script tăng sát thương theo mốc food chỉ tăng vũ khí 1 nên không có tác dụng.
  - Azgalor, Kaz'rogal (`n1E2`, `n1E3`), Dark Iron Guard (`n1M3`): nay đánh cận chiến bằng vũ khí 1 (40+1d8, 40+1d8, 30+1d8, tầm 128).
  - Hình phản chiếu của Kil'jaeden (`n1J3`): chỉ bật vũ khí 1 nên trước đây không đánh được unit mặt đất.
- **Vũ khí 2 yếu dùng cho không quân:** đánh unit bay (rồng, Deathwing, gryphon...) chỉ bằng chỉ số gốc.
  - 4 rồng Ác mộng và Shade of Taerar (Ysera), golem Vault của Qin-xi (Jan-xi, gồm Golem of Rage), Emperor of Mankind (Varian, 7 mốc), Migdol Golem, Vault Titan và Vault Wyrm, Verdant Whelp của hộ vệ.
- Cách sửa chung: các unit trên chỉ còn vũ khí 1 (`uaen` = 1), nhắm được cả mặt đất lẫn không quân (`ua1g` = ground,structure,debris,air,item,ward). Ghoul (vũ khí 2 dùng chặt cây) giữ nguyên.
- Không tướng nào của người chơi bị lỗi này.
- Đã dựng lại 12 map và sandbox. Kiểm tra mới (vũ khí 2 chỉ còn dùng chặt cây, vũ khí 1 luôn đánh được mặt đất): 0 lỗi trên 13 map và 26 map backup. So với 8137ca7 chỉ `war3map.w3u` đổi, script giữ nguyên.
- Chưa thử trong game.

### Tìm ra nguyên nhân tướng kẹt: Frozen Heart Orb đóng băng mục tiêu mãi mãi
Theo báo lỗi 12-19: "toàn bộ các tướng đều không thể điều khiển được và đứng im, mất toàn bộ bảng điều khiển" và "Kẹt mãi không hết".

**Nguyên nhân** (map debug v5, trận 12-20)
- Món đồ Frozen Heart Orb (`I02F`, 800 vàng, bán ở chợ) dùng kỹ năng gốc `AIzb` "Orb of Freezing" của game: mỗi đòn đánh đóng băng mục tiêu (hiệu ứng `Bfre`), nhưng thời gian đóng băng là 0 giây cho cả unit lẫn tướng, và game hiểu 0 là mãi mãi. Mục tiêu đứng im, bảng lệnh trống, cờ "bị choáng" bật, cho tới khi chết.
- Trong trận thử, 3 tướng của máy đồng minh (Illidari Council, Warden, Demon Hunter) bị đóng băng khi đánh nhau với người chơi 8. Trên người chỉ có `Bfre` (có lúc thêm `B1N3` của Nazgrim), và chúng đứng im 2–38 giây tới khi bị giết.
- Đây không phải lệnh dừng của script, nên bước chống kẹt không gỡ được và không có dòng "AIWar: ..." nào. Các lần dò trước không thấy vì log chưa dò `Bfre`.
- `AIzb` chỉ có ở món này; không kỹ năng, unit hay đoạn script nào khác trong map gây `Bfre`.
- Khảo sát trước đó (map debug v1–v4, 12-20): ở 1.31 không chiêu choáng thường nào bật cờ "bị choáng" (Storm Bolt, War Stomp, Bash, Inferno, Cluster Rockets, Impale, ngủ đều dùng kiểu khác), và giải / dừng / đẩy / miễn phép giữa chừng đều hồi phục bình thường.

**Cách sửa** (`MapGen/abilities.py`, `MapGen/objects.py`)
- Kỹ năng mới `A00C` (gốc `AIbx`, Bash của đồ): mỗi đòn có 20% đóng băng (choáng) mục tiêu 1,5 giây, tướng 1 giây, và +25 sát thương. Kiểu choáng này (`BPSE`) luôn tự hết, như bài khảo sát đã cho thấy.
- Frozen Heart Orb dùng `A00C` thay cho `AIzb`, mô tả mới "Attacks have a 20% chance to freeze the target: 1.5 s (heroes 1 s), +25 damage". Giá, cấp và +3 giáp giữ nguyên. Bash không phải hiệu ứng orb, nên món này giờ dùng chung được với một orb khác.

### Hộ vệ Order (P.F.G. Counter): Perfect Counter dịu lại, phản đòn không còn là sát thương thuần
Theo phản hồi của người chơi (12-20): phản đòn "đang để dạng damage pure, nên kháng magic hay giáp cao cũng không chặn được", tướng "toàn tự chém tự chết" trong khi boss gần như không mất máu.

**Nguyên nhân**
- Trong lúc Perfect Counter (3 giây, hồi 16 giây), hộ vệ không nhận sát thương nào. Mỗi đòn trúng nó bị trả lại ×2, tối đa 20% máu tối đa của kẻ đánh, bằng `ATTACK_TYPE_CHAOS` + `DAMAGE_TYPE_UNIVERSAL`: giáp, kháng phép và miễn phép đều không giảm được. Tướng đánh nhanh chết sau khoảng 5 đòn.

**Cách sửa** (`MapGen/guardians.py`)
- Hàm mới `GV_Reflect`: đòn đánh thường trả lại thành sát thương vật lý (`ATTACK_TYPE_CHAOS` + `DAMAGE_TYPE_NORMAL`, giáp của kẻ đánh giảm được); phép và mọi thứ khác trả lại thành sát thương phép (`ATTACK_TYPE_NORMAL` + `DAMAGE_TYPE_MAGIC`, kháng phép giảm được, miễn phép chặn hẳn).
- Trả lại ×1 thay vì ×2, mỗi đòn tối đa 6% máu tối đa của kẻ đánh (tính trước giáp / kháng phép) thay vì 20%.
- Trong lúc phản, hộ vệ vẫn nhận 50% sát thương (trước đây 0%), rồi vẫn qua các luật cũ: lính chỉ gây 50%, Verdict of Order ×1,5, Equilibrium (mỗi đòn tối đa 5% máu của nó).
- Perfect Counter kéo dài 2,5 giây thay vì 3; hồi chiêu vẫn 16 giây; mỗi kẻ đánh vẫn bị choáng 1 giây một lần mỗi lượt phản.
- Dòng giới thiệu khi hộ vệ xuất hiện ghi cách phản mới. Scales of Order (đồ rơi từ hộ vệ này) không đổi.

**Build và kiểm tra**
- 12 map, sandbox và các map trong `backup_original` / `backup_before_aiw` dựng lại, cùng bản sửa Frozen Heart Orb ở mục trên. So với bản đã commit (aa05c52), ngoài phần chống kẹt chỉ đổi: script hộ vệ (hàm `GV_Reflect`, nhánh Perfect Counter, 2,5 giây, dòng giới thiệu), mô tả của `H9G3`, món `I02F` (kỹ năng và mô tả) và kỹ năng mới `A00C`; mọi file khác giống hệt.
- pjass 13/13 và jasscheck 0 lỗi; các kiểm tra cũ đều đạt (chống kẹt, một vùng phủ toàn map, trigger sát thương, hộ vệ, Dragon Form, hoạt ảnh, Deathwing, các đợt tướng).
- Map debug `Maps\Download\AIWarDebug\(12)GreatRiver_DEBUG.w3x` (v5) dựng lại từ bản Great River mới.
- Chưa thử trong game.

### Chống tướng kẹt vĩnh viễn: script không thể giữ một unit của người chơi quá 20 giây
Theo báo lỗi (12-19): "đôi lúc, toàn bộ các tướng đều không thể điều khiển được và đứng im, mất toàn bộ bảng điều khiển, không skill, không lệnh" và "Kẹt mãi không hết". Chưa tái hiện được lỗi này trong game.

**Đã tìm** (chưa ra nguyên nhân chắc chắn)
- Trên một unit còn sống, bảng điều khiển trống nghĩa là unit đang bị dừng (`PauseUnit` / `BlzPauseUnitEx`) hoặc bị choáng. Script dừng unit ở 79 chỗ: nghi lễ sau khảo nghiệm, đòn choáng của hộ vệ, đóng băng của Azshara, Mor'Ladim giả chết, mộ băng (khảo nghiệm Sindragosa), Hammer's Wrath của Kyrestia, Zovaal phá ấn, combo của Jan-xi... Mỗi chỗ tự gỡ lần giữ của mình sau đó; nếu đoạn gỡ không chạy thì unit kẹt mãi.
- Đọc lại từng cặp giữ / gỡ: đều cân. Không có kỹ năng choáng hay ngủ nào có thời gian với tướng bằng 0; không có chỗ nào ẩn `Amov` / `Aatk`, đổi chủ unit, tắt giao diện; các vòng lặp gỡ (`GV_HoldTick`, `AZ_Fast`, đếm ngược nghi lễ) không có phép chia cho 0 hay chỗ chờ làm chết luồng.
- TEST S (map ghi log mọi lần dừng / gỡ, 20 phút chơi với Alexstrasza, Deathwing, Lich King): khoảng 60 lần tướng bị dừng hay choáng, lần nào cũng được gỡ đúng hạn; tướng không bị kẹt lần nào.
- TEST P (10 Paladin, 12-20): tướng chết là hết bị dừng, cả hai kiểu (hồi sinh xong đi được ngay); `BlzPauseUnitEx` có đếm nhưng không xuống dưới 0, nên gỡ một unit không bị giữ thì không làm gì; `IsUnitPaused` chỉ thấy `PauseUnit`. Giả thuyết "tướng chết lúc đang bị choáng rồi hồi sinh vẫn kẹt" bị loại.

**Cách chống** (file mới `_aiw_src/pz_data.py`, bước cuối của build, sau `rg_data.merge`)
- Mọi `call BlzPauseUnitEx(u, b)` thành `call PZ_Ex(u, b, "<tên hàm>")`, mọi `call PauseUnit(u, b)` thành `call PZ_P(u, b, "<tên hàm>")`: vẫn gọi đúng native đó, cộng một danh sách các lần giữ đang bật (unit, kiểu, lúc bắt đầu, hàm đã giữ). Lần gỡ bỏ lần giữ cùng module (phần tên trước dấu `_`), không có thì bỏ lần giữ cũ nhất của unit đó.
- `PZ_Tick` (mỗi 0,5 giây, chạy từ lần giữ đầu tiên) bỏ các lần giữ của unit đã chết hay bị xoá, và các lần `PauseUnit` đã được gỡ. Lần giữ nào của unit thuộc người chơi (người hay máy, không phải boss trung lập hay hộ vệ) quá 20 giây thì bị gỡ. Lần giữ dài nhất trong script khoảng 6 giây (nghi lễ 3 giây, Mor'Ladim 3 giây, đòn choáng hộ vệ 1–4 giây); đòn giữ được làm mới liên tục thì tính từ lần đầu.
- Khi gỡ như vậy, chủ unit (nếu là người chơi) thấy dòng "AIWar: <tướng> could not act for N s, held by <hàm>" và một dòng được ghi vào `CustomMapData\AIWar\HeldUnits.txt` (40 dòng cuối). Lần sau lỗi xảy ra, dòng này chỉ ra đoạn code đã quên gỡ.
- 12 map qua `patch_map.build`, sandbox qua `dm_sandbox.py`; máy khác chạy `install_all.py` cũng có. Code mới cứ gọi `BlzPauseUnitEx` / `PauseUnit` như thường là được bọc tự động.

**Kết quả trong game** (TEST W, 12-20: 7 Paladin trên bản Great River đã có bước này)
- Giữ mãi bằng `BlzPauseUnitEx`, giữ mãi bằng `PauseUnit`, giữ hai lần mà gỡ một lần: cả ba được gỡ đúng sau 20 giây, mỗi con một dòng "AIWar: ..." trên màn hình và trong `HeldUnits.txt`, ghi đúng tên hàm đã giữ.
- Giữ 3 giây rồi gỡ, giữ rồi chết và hồi sinh: không bị đụng tới, không có dòng nào.
- Paladin trung lập bị giữ mãi: vẫn đứng yên (boss trung lập và hộ vệ không bị gỡ).
- Sau đó cả 6 Paladin của người chơi đi đủ khoảng 485/500; danh sách lần giữ chỉ còn lần của con trung lập.

**Chưa biết**
- (Đã tìm ra nguyên nhân gốc ở mục trên: Frozen Heart Orb.) Nếu sau này tướng còn kẹt mà không có dòng "AIWar: ..." thì nguyên nhân không phải lệnh dừng của script; khi đó dùng map debug `Maps\Download\AIWarDebug\(12)GreatRiver_DEBUG.w3x` (gõ `-stuck`, rồi `-fix`; `-item <id>` thả đồ để thử).

**Build và kiểm tra**
- 12 map và sandbox dựng lại. So với bản đã commit (aa05c52), chỉ `war3map.j` thay đổi; bỏ phần chống kẹt ra thì script giống hệt từng byte (79 dòng gọi dừng được bọc, thêm 9 biến và 141 dòng hàm `PZ_`).
- pjass 13/13 và jasscheck 0 lỗi. Mỗi map đủ 63 `PZ_Ex` + 16 `PZ_P`, không còn lệnh dừng nào gọi thẳng ngoài các hàm `PZ_`.
- Các kiểm tra cũ đều đạt: một vùng phủ toàn map, trigger sát thương, hộ vệ, Dragon Form, hoạt ảnh, các đợt tướng, khảo nghiệm lại. Bài kiểm tra hộ vệ được sửa để tính cả phần bọc lệnh dừng (dùng `pz_data.wrap_calls`).

## 2026-12-19

### Sửa lỗi quân nhảy, không điều khiển được trên 12 map: mọi module dùng chung một vùng phủ toàn map
Theo báo lỗi: "không ổn rồi, nó đâu có di chuyển được" và "quân của tôi tele vị trí linh tinh, không theo hướng nào cả ... tôi cho chặt cây mà nó cứ vừa stop xong lại gather rồi lại stop lặp đi lặp lại rất nhanh". Chỉ map 12 người bị; map TestSandbox không bị.

**Nguyên nhân** (tìm bằng các map thử có ghi log trong game, TEST A–R, 12-16 → 12-18)
- Khoảng 30 module tướng và lớp, mỗi cái tự tạo một vùng (region) phủ toàn bản đồ để biết khi có unit vào map: 14 cái qua `TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())`, 16 cái qua `CreateRegion` + `RegionAddRect(r, bj_mapInitialPlayableArea)`. Các vùng được thêm dần theo mỗi tướng hay lớp mới, từ 11-30.
- Cả 12 map đều 256×256, mỗi vùng khoảng 950 nghìn ô 32×32. Khi có quá nhiều vùng như vậy, đường đi mặt đất của game hỏng ngay từ lúc tải map: quân bị đẩy khỏi chỗ đứng, nhảy 200–550 đơn vị, không tìm được đường, không tới được chỗ bấm; công nhân lặp stop / gather và không đào được gì. Quân bay không bị. Sandbox 64×64 (ít ô hơn 16 lần) có cùng các module nhưng không bị.
- TEST R1 (script melee tối giản của Blizzard + các vùng rỗng phủ toàn map, không gắn trigger nào): 16 vùng vẫn tốt, từ 24 vùng thì hỏng. Một vùng chung với 40 trigger thì tốt. Vậy giới hạn tính theo số vùng, không theo số trigger.
- Lỗi có ít nhất từ bản 4d575cd (12-11), không phải do các commit gần đây; từ đó tới nay người chơi chủ yếu chơi sandbox.
- Đã loại trừ trên đường tìm: dữ liệu map (địa hình, cây, vật trang trí, bản đồ đường đi: TEST N1–N5); nhà trung lập, cổng dịch chuyển, trại quái, hầm báu vật, đồ thần (TEST D, Q1–Q3); code nhân kinh nghiệm của Zovaal (map Q4 không có Zovaal mà vẫn lỗi).

**Cách sửa** (file mới `_aiw_src/rg_data.py`, bước cuối của build)
- `rg_data.merge()` chạy sau cùng, ngay sau `dm_data.merge`: 12 map qua `patch_map.build`, sandbox qua `dm_sandbox.py` (bước `dm` của `build_sandbox.py`). Máy khác chạy `install_all.py` cũng có bước này.
- Thêm hàm `RGN_MapRegion()`: lần đầu được gọi thì tạo một vùng duy nhất phủ toàn map.
- `TriggerRegisterEnterRectSimple(t, GetPlayableMapRect())` → `TriggerRegisterEnterRegion(t, RGN_MapRegion(), null)`: đúng sự kiện cũ (hàm của Blizzard.j cũng làm đúng vậy, chỉ là với một vùng riêng).
- `local region r = CreateRegion()` + `RegionAddRect(r, bj_mapInitialPlayableArea)` → `local region r = RGN_MapRegion()`, khi `r` không dùng vào việc gì khác.
- Không handler nào đọc `GetTriggeringRegion`, nên dùng chung vùng không đổi gì với chúng. 30 vùng gộp thành 1.
- Module mới cứ đăng ký kiểu cũ là được gộp tự động; build in "note: map-wide region: ..." nếu có chỗ không gộp được.

**Kết quả trong game** (TEST R2: Great River đầy đủ, đã gộp vùng)
- Quân thử đi đủ 437/450 ở căn cứ người chơi lẫn căn cứ máy; công nhân đào vàng đều (410 vàng trong 60 giây) và chặt được cây; không có cú nhảy nào; đất quanh nhà không bị chặn thêm theo thời gian.

**Cây**
- Đã thử đổi sang một cây mỗi ô, đặt đúng lưới (`Layout.grid_trees`), nhưng cây không phải nguyên nhân nên đã bỏ: các map giữ cây đôi như yêu cầu ngày 12-02.
- Ghi chú: khi tải map, game bỏ những cây đôi rơi vào cùng một điểm lưới 64 (Great River còn 36.879 trên 42.186 cây). Số cây vẫn gấp khoảng 1,75 lần cây đơn.

**Build và kiểm tra**
- 12 map và sandbox dựng lại. So với bản đã commit (119ab2f), chỉ `war3map.j` thay đổi, đúng 89 dòng của phần vùng; mọi file khác (cây đôi, địa hình, object, model) giống hệt từng byte.
- Kiểm tra mới: cả 13 map chỉ còn đúng một lệnh `CreateRegion()` (trong `RGN_MapRegion`), không còn `TriggerRegisterEnterRectSimple`, và cả 30 chỗ đăng ký đều dùng vùng chung.
- pjass 13/13, jasscheck 0 lỗi; các kiểm tra cũ đều đạt (gộp sát thương, hộ vệ, Deathwing, Dragon Form, hoạt ảnh, đợt 6, gọi lại khảo nghiệm).

**Cần xem khi vào game**
- Chơi một trận đầy đủ trên vài map 12 người khác (TEST R2 mới thử Great River).
- Code chạy khi có unit vào map (tướng mới gọi ra, triệu hồi, quân khảo nghiệm, tướng được theo dõi) vẫn hoạt động như cũ.

## 2026-12-16

### Giảm giật: gộp 42 trigger sát thương thành 8 trigger điều phối
Theo câu hỏi: "map đang bị rất giật, tại sao". Sau khi nghe phân tích, người chơi chọn "Gộp luôn".

**Nguyên nhân tìm được** (suy luận từ code, chưa đo trong game)
- 42 trigger của 30 module và lớp (tướng custom, Varian, Kyrestia / Xavius, lớp BZ, hộ vệ...) đăng ký `EVENT_PLAYER_UNIT_DAMAGING` / `EVENT_PLAYER_UNIT_DAMAGED` cho mọi unit, trigger nào cũng chạy bằng action. Nên mỗi đòn đánh trên map, kể cả lính đánh lính, mở 42 luồng JASS và chạy khoảng 500 lệnh trước khi từng trigger nhận ra đòn đó không liên quan tới mình. Map 12 người với trần food 300: trận lớn có hàng nghìn đòn mỗi giây.
- Bản 4d575cd có 40 trigger; lớp BZ và sự kiện Hộ vệ thêm 2. Lớp BZ (869ee0a) còn cho lính luyện / mua và quái có sẵn x2 máu, x1,5 sát thương, nên mỗi mạng cần nhiều đòn hơn khoảng 1,3 lần, trận kéo dài và số đòn mỗi giây tăng.
- Đã xem, không phải nguyên nhân chính: các timer mới đều nhẹ (hộ vệ 0,1 s, BZ 0,25 s, Zovaal 1 s, gọi lại khảo nghiệm 1 s); không có timer hay trigger nào bị tạo lặp mà không dừng. Lớp SS quét toàn map mỗi 2 s, nặng vừa phải: có thể gây khựng nhẹ đều 2 giây một lần.

**Cách sửa** (file mới `_aiw_src/dm_data.py`, bước cuối của build)
- `dm_data.merge()` chạy sau cùng trên `war3map.j` đã xong: 12 map qua `patch_map.build` (sau `ss_data.inject`), sandbox qua bước mới `dm` trong `build_sandbox.py` (file mới `dm_sandbox.py`). Máy khác chạy `install_all.py` cũng có bước này.
- 42 cặp dòng đăng ký (`TriggerRegisterAnyUnitEventBJ` + `TriggerAddAction`) được gỡ khỏi hàm init của module, thay bằng dòng ghi chú `// X is called by DMG_Damaging (dm_data.py)`. Trigger cũ vẫn được tạo, chỉ không còn sự kiện.
- 8 trigger điều phối: `DMG_Damaging1..5` (25 hàm) và `DMG_Damaged1..3` (17 hàm). Mỗi trigger có một condition gọi thẳng tối đa 6 hàm rồi trả `false` (không có action), nên mỗi đòn không còn mở luồng mới cho từng hàm.
- Thứ tự gọi đúng thứ tự `main()` đăng ký trước đây (tính bằng cách đi qua `main()` từng câu lệnh, kể cả `ExecuteFunc`), nên thứ tự các module cộng / nhân / chặn sát thương không đổi.
- Chia 6 hàm mỗi trigger để một đòn không chạy hết trong một luồng (giới hạn số lệnh của JASS); nếu một luồng chết thì chỉ mất 6 hàm đó cho đòn đó.
- `DMG_Init` chạy ở cuối `main()` qua `ExecuteFunc`, lúc mọi module đã khởi động xong; trước đó chưa có sát thương nào.
- Hàm nào không gộp an toàn thì để nguyên và build in dòng `note: damage dispatcher: ...`. Lần này không có hàm nào. Điều kiện: hàm đó và các hàm nó gọi không ngủ (`TriggerSleepAction`, `PolledWait`...) và không đọc trigger của chính nó; biến trigger không dùng vào việc khác; dòng đăng ký nằm ở đầu hàm init mà `main()` gọi lúc khởi động; hàm viết trước `main()`. Trong map không có `DisableTrigger` / `EnableTrigger` nào.
- Module mới cứ đăng ký kiểu cũ (hai dòng liền nhau ở đầu hàm init) là được gộp tự động. `BUILD.md` cập nhật.

**Kiểm tra**
- 12 map và sandbox dựng lại không lỗi; pjass 13/13, jasscheck 0 lỗi. Script kiểm tra mới cho bộ điều phối đạt cả 13 map: không còn trigger sát thương dạng action nào; 25 hàm DAMAGING trong 5 trigger và 17 hàm DAMAGED trong 3 trigger; mỗi hàm được gọi đúng một lần, theo đúng thứ tự `main()` đăng ký; `DMG_Init` chạy ở cuối `main()`. Các kiểm tra cũ (hộ vệ, Deathwing, Dragon Form, hoạt ảnh 77 model, đợt 6, gọi lại khảo nghiệm, Zovaal) vẫn đạt; hai script kiểm tra hộ vệ và Deathwing được sửa để chờ dòng ghi chú thay cho dòng đăng ký.

**Chưa thử trong game**
- Mức giảm giật thực tế: bỏ được 42 luồng mỗi đòn, nhưng phần kiểm tra ở đầu hàm của từng module vẫn chạy. Nếu vẫn giật, bước tiếp theo là cho các hàm đó thoát sớm rẻ hơn, hoặc giảm việc quét toàn map của lớp SS.
- Sát thương phải tính y như trước (cùng hàm, cùng thứ tự); nếu thấy chiêu nào đổi sát thương thì báo.

### Đồ khảo nghiệm bậc I–VI: Use để gọi lại khảo nghiệm ở bậc food mới
Theo yêu cầu: "các vật phẩm rơi của anh hùng chủng tộc, nếu chưa đạt cấp max, nhấn vào sẽ biến mất, chạy lại khảo nghiệm để cấp vật phầm mới, tránh việc có 2 vật phẩm khảo nghiệm". Người chơi chọn: áp dụng cho **cả 8 tướng có khảo nghiệm 7 bậc theo food**, chỉ dùng được khi **food đã lên bậc cao hơn** đồ đang cầm, đồ mới **vào thẳng túi tướng**, và **tướng máy tự gọi lại** khi food lên bậc.

File mới `MapGen/trialrerun.py` (code dùng chung), nối vào 7 module MapGen: `azshara.py`, `nazgrim.py`, `zarahshar.py`, `lichking.py`, `elune.py`, `magni.py`, `drakuru.py`. Varian nằm ở lớp AIW nên có bản viết ra cùng logic (`_aiw_src/vw_code.j`, `vw_data.py`, các hàm `VW_Rr*`).

**Cách dùng**
- Đồ bậc I–VI có nút Use (hồi 3 s). Tooltip thêm dòng vàng "Use (N food or more)", N là mốc của bậc kế tiếp (50 / 100 / 150 / 200 / 250 / 300). Đồ bậc VII (Crown of Zin-Azshari, Dra'gora, Remornia, Helm of Domination, Tear of Elune, Ironfoe, Heart of Rhunok, Soul of Mankind) không có Use.
- Bấm Use khi food của chủ đã tới mốc đó: đồ biến mất, boss khảo nghiệm xuất hiện cạnh tướng như lần đầu, bậc tính theo food lúc bấm. Có thể nhảy nhiều bậc: cầm đồ bậc I mà đang 200 food thì gặp boss bậc V.
- Bị từ chối thì đồ ở lại và có dòng báo lý do:
  - không phải tướng của khảo nghiệm đó, hoặc là ảo ảnh;
  - tướng chưa thắng khảo nghiệm lần đầu;
  - khảo nghiệm hoặc lễ biến dạng đang diễn ra;
  - food chưa tới mốc: báo mốc cần và food hiện tại.
- Thắng: đồ bậc mới vào thẳng túi tướng (túi đầy thì rơi dưới chân) và có thông báo "... is beaten again". Nếu tướng đang chết lúc boss gục thì nhận đồ khi hồi sinh. **Không có lễ biến dạng lần hai**, tướng giữ dạng đang có. Boss vẫn nói câu thoại khi gục (Emperor of Mankind cũng vậy).
- Tướng chết giữa trận: giống lần đầu, boss rút đi và quay lại khi tướng hồi sinh. Trước đây chỉ dạng gốc mới được bắt đầu lại, nay dạng sau khảo nghiệm cũng được khi đang khảo nghiệm lại.

**Tướng máy**
- Mỗi giây, nếu food của máy đã lên bậc cao hơn đồ tướng đang cầm, tướng còn ít nhất 80% máu, không bị pause và không có địch (trừ nhà) trong 900 thì tự gọi lại khảo nghiệm.
- Nếu AI của game tự bấm Use lúc không an toàn thì không có gì xảy ra, đồ ở lại.

**Kỹ thuật**
- Use là Potion of Speed (`AIsp`) +0 trong 0,01 s, giống Sigil of Origin. Id `A9T1`…`A9T8` lần lượt cho Azshara, Nazgrim, Zarah'Shar, Lich King, Elune, Magni, Drakuru, Varian. Code bắt bằng `EVENT_PLAYER_UNIT_USE_ITEM`.
- Khóa mới trong hashtable của tướng: 90 (đang khảo nghiệm lại), 91 (đồ chờ trao khi hồi sinh).
- `trialrerun.patch` sửa JASS của từng module ở ba chỗ (boss chết, nhịp mỗi giây của tướng, init), mỗi chỗ phải khớp đúng một lần, nếu không thì build dừng.

**TestSandbox**
- Trang "Selected heroes" có nút mới **"Trial items: tier I + trial won"**: các tướng đang chọn thuộc 7 khảo nghiệm MapGen được đặt là đã thắng (biến dạng luôn, bỏ qua lễ) và nhận đồ bậc I. Sau đó tăng food bằng "Your army" rồi bấm Use. Chọn được cả tướng của máy, để thử việc máy tự gọi lại khi food của nó lên bậc.
- Varian không có nút này. Cho Varian lên cấp 10 để khảo nghiệm như thường, rồi tăng food và bấm Use.

**Kiểm tra và build**
- Máy này không có ổ E: nên **chưa chạy được MapGen**: cần chạy `build_map.py` cho 12 map và `testmap.py` ở máy có ổ E:.
- **Đã build ở máy có ổ E: (2026-12-16):** 12 map và sandbox dựng lại không lỗi; pjass 13/13, jasscheck 0 lỗi; 13 map có đủ móc `Rr*`, `ZV_`, `SS_Ult`, ability `A9T1`…`A9T8` và `A1Z6`; các kiểm tra cũ (hộ vệ, Deathwing, Dragon Form, hoạt ảnh, đợt 6) vẫn đạt.
- Kiểm tra offline: sinh JASS cũ và mới của 7 module cùng menu sandbox, thay vào script 13 map trong `backup_before_aiw`, chạy lớp AIW (gồm `vw` mới). Kết quả: pjass 13/13 `Parse successful`, jasscheck 0 lỗi. Script cuối có đủ hàm `Rr*` và các móc của cả 8 tướng.
- Sinh thử dữ liệu với metadata 1.31: đồ I–VI của 7 module có `iabi` = `A9Tn`, `iusa` = 1 và dòng Use đúng mốc; đồ VII không đổi. Trong map đã qua lớp AIW, `A9T8` có trong w3a và 6 Heart I–VI trỏ tới nó. Map gốc chưa có id `A9T*` nào.
- **Chưa thử trong game:**
  - `EVENT_PLAYER_UNIT_USE_ITEM` có bắn với đồ `AIsp` không có lượt dùng không;
  - `RemoveItem` ngay trong sự kiện dùng đồ;
  - tướng máy tự gọi lại, và AI của game có tự bấm Use không;
  - nhận đồ khi hồi sinh;
  - khảo nghiệm lại khi tướng đã ở dạng sau khảo nghiệm.

### Zovaal: x3 kinh nghiệm khi bị phong ấn, R 3 cấp; Deathwing: giáp tội còn một nửa, giao ước trừ vào máu tối đa
Theo yêu cầu: "zovaal trước khi giải phong ấn, nội tại thêm x3 tốc độ nhận exp, sau khi giải phong thì chiêu R có thể nâng cấp 3 lần, mỗi lần thêm 1 con quái triệu hồi" và "DeathWing do quái triệu hồi không biến mất, nên nếu cứ xuất hiện thế thì mạnh quá, giảm giáp để cân bằng ... và hiến tế phải trừ tổng số máu chứ không phải trừ máu gốc" (giảm giáp của quái triệu hồi, không phải của Deathwing). Người chơi chọn: R thêm **1 Soulguard** mỗi cấp, giáp tội **giảm một nửa**, giao ước **trừ vào máu tối đa**.

**Zovaal** (`MapGen/zovaal.py`, `MapGen/heroes6.py`)
- Zovaal bị phong ấn (`H0ZV`) có nội tại **Straining the Seal** (`A1Z6`, Creep Evasion 0% như các nội tại khác, ô (1,1), icon Tome of Experience): nhận **x3 kinh nghiệm** từ mọi nguồn cho tới khi phá ấn. Zovaal Unbound không còn nội tại này.
  - 1.31 không có sự kiện nhận kinh nghiệm, nên mỗi giây code so kinh nghiệm với lần trước rồi nhân phần tăng thêm (`SetHeroXP`, để handicap kinh nghiệm của người chơi máy không bị tính hai lần). Lần đầu chỉ ghi lại, nên tướng vừa tạo đã được nâng cấp ngay (địch trong sandbox) không bị nhân. Bóng của Zovaal (Neutral Hostile) và ảo ảnh không được.
  - Nút "+cấp" / "đặt cấp" trong TestSandbox bật `ZV_Sync` để số cấp nút cho không bị nhân ba (`MapGen/testmap.py`).
- R **Golem of Hate** (`A1Z4`) có **3 cấp** (cấp tướng 6 / 8 / 10; Zovaal phá ấn từ cấp 10 nên chỉ còn bị giới hạn bởi điểm kỹ năng): vẫn 1 golem, kèm **3 / 4 / 5 Mawsworn Soulguard** xếp vòng quanh nó (bán kính 200). Tooltip học kỹ năng liệt kê cả ba cấp.
  - Lớp `ss` vẫn tính nó là ult (x2 chỉ số chính vào sát thương lúc đáp). Trước đây ult được nhận ra vì chỉ có 1 cấp; nay `_aiw_src/ss_data.py` có `ULTIMATES = {'A1Z4'}`, `ss_code.j` / `ss_globals.j` thêm `SS_Ult`.

**Deathwing** (`MapGen/heroes13.py`, `MapGen/blackdragon.py`)
- **Giáp của bảy tội còn một nửa** ở mọi rank (`ARMOR_F = 0.5`). Giáp của Deathwing không đổi.

| Tội | Trước (I / II / III) | Nay |
|---|---|---|
| Wrath | 3 / 5 / 6 | 2 / 2 / 3 |
| Envy | 1 / 2 / 2 | 1 / 1 / 1 |
| Greed | 2 / 3 / 4 | 1 / 2 / 2 |
| Gluttony | 3 / 5 / 6 | 2 / 2 / 3 |
| Lust | 1 / 2 / 2 | 1 / 1 / 1 |
| Sloth | 8 / 12 / 16 | 4 / 6 / 8 |
| Pride | 6 / 12 / 18 | 3 / 6 / 9 |

- Pride của boss khảo nghiệm giữ giáp 12 (bằng Araz rank III). Các tội khác của boss dùng chung unit nên cũng giảm.
- **Giao ước máu trừ vào máu tối đa.** Trước đây trả một lần bằng máu đang có (rồi hồi lại được). Nay chừng nào tội còn phục vụ, **máu tối đa** của Deathwing thấp đi đúng phần giao ước: 10 / 20 / 30%, Pride 40 / 50 / 60%, Aspect of Death một nửa. Phần này tính trên máu tối đa lúc lập giao ước (đã gồm đồ và chỉ số, không tính phần máu Devour Sin và Destroyer Unbound chỉ cho mượn, nếu không thì khi chúng hết máu tối đa có thể xuống gần 0). Máu đang có giữ nguyên, chỉ bị cắt xuống mức tối đa mới, nên không hồi lại được phần đó. Giao ước không bao giờ lấy quá 75% máu tối đa (ví dụ khi sau đó bỏ bớt đồ cộng máu).
  - Máu tối đa được trả lại (máu đang có thì không) khi tội chết, bị thả (gọi tội khác, Tome of Retraining), bị Devour Sin nuốt, hoặc Deathwing chết. Devour gỡ giao ước trước rồi mới cộng máu của tội.
  - Tội lên rank khi đang ở cạnh hắn thì giao ước tăng theo rank mới (trước đây miễn phí).
  - Không còn báo "Not enough blood": giao ước không lấy máu đang có nên lúc nào cũng lập được.
  - Chỉ áp dụng ở **dạng thường**: gỡ ra ngay khi bắt đầu biến Black Dragon, vì lúc đổi dạng game có thể không giữ máu tối đa đã đổi bằng code. Trong dạng rồng hắn có đủ máu tối đa, và giao ước được đặt lại ngay khi trở về.
  - Boss khảo nghiệm (Deathwing mà Alexstrasza phải đánh) vẫn trả kiểu cũ, một lần bằng máu đang có, để độ khó khảo nghiệm không đổi.
  - AI của Deathwing máy: bỏ điều kiện "đủ máu để trả" (chỉ boss còn giữ). Các điều kiện chọn lúc gọi tội giữ nguyên.
  - Tooltip Blood Covenant và nút gọi từng tội ghi cách tính mới.
- `HERO_COMPARE.md` cập nhật theo (giáp Pride, Devour, Golem of Hate, R nhiều cấp).

**Kiểm tra và build**
- Máy này không có ổ E: nên **chưa chạy được MapGen**: cần chạy `build_map.py` cho 12 map và `testmap.py` ở máy có ổ E:.
- **Đã build ở máy có ổ E: (2026-12-16):** 12 map và sandbox dựng lại không lỗi; pjass 13/13, jasscheck 0 lỗi; 13 map có đủ móc `Rr*`, `ZV_`, `SS_Ult`, ability `A9T1`…`A9T8` và `A1Z6`; các kiểm tra cũ (hộ vệ, Deathwing, Dragon Form, hoạt ảnh, đợt 6) vẫn đạt.
- Kiểm tra offline: sinh lại khối JASS `ZV_`, `NX_`, `BD_` bằng code mới rồi thay vào script của 13 map trong `backup_before_aiw` (khối cũ khớp đúng một lần ở mỗi map), chạy lớp AIW. Kết quả: pjass 13/13 `Parse successful`, jasscheck 0 lỗi, script cuối có đủ code mới (`SS_Ult[30]` cho `A1Z4`, `ZV_Sync` trong sandbox).
- Sinh thử dữ liệu của Zovaal với metadata 1.31: `A1Z4` 3 cấp (`arlv` 6, `alsk` 2), `A1Z6` ở ô (1,1), `H0ZV` có `AInv,A1Z6`. Hàm sinh script sandbox thay `@ZV_SYNC@` đúng cả khi có và không có Zovaal.
- **Chưa thử trong game:** x3 kinh nghiệm (cả Tome of Experience); R 3 cấp và số Soulguard; máu tối đa của Deathwing khi lập, thả, đổi tội, lên rank, biến rồng rồi trở về, Devour, chết rồi hồi sinh; `BlzSetUnitMaxHP` khi đang có Destroyer Unbound (+máu).

### Sự kiện Hộ vệ: bốn hộ vệ theo mốc thời gian, Sigil of Origin và Progenitor
Theo yêu cầu: từ phút 10, một trong bốn hộ vệ xuất hiện chỗ tướng mạnh nhất của phe người chơi, đánh mọi thứ quanh đó trong 60 s rồi biến mất, 5 phút sau lại có hộ vệ khác; mỗi lúc chỉ một con; hạ được con nào thì con đó không trở lại; phe AI không bị nhắm vào. Người chơi duyệt các đề xuất (Progenitor gọi bằng ấn ghép từ 4 mảnh), thêm một yêu cầu: bốn hộ vệ to bằng nhau và to hơn golem to nhất trên map.

File mới `MapGen/guardians.py` (tiền tố `GV_`), nối vào `build_map.py`, `objects.py` (vật phẩm) và `testmap.py`. Model ở `E:\War3\Model\Guardian` (bốn hộ vệ của Xelos & tianma, MU Origins 2; Progenitor "One true god" của Missing Shadowsong, Zorrot, Lanki).

**Lịch và cách chọn**
- Phút 9 có thông báo "một phút nữa". Mỗi lần trước khi hộ vệ tiếp theo tới cũng có thông báo này.
- Phút 10: chọn tướng mạnh nhất của **người chơi thật** (máu × (1 + 0,06 × giáp) × sát thương ÷ thời gian hồi đòn), và một hộ vệ ngẫu nhiên chưa bị hạ, không trùng con vừa tới (trừ khi chỉ còn một con).
- Nếu tướng đó đang giữa trận với quân máy (địch trong 900), hộ vệ chờ tối đa 20 s. Sau đó có 5 s cảnh báo trên đầu tướng và ping minimap, rồi hộ vệ đáp xuống cách tướng 350.
- Hộ vệ ở lại 60 s, có đồng hồ trên màn hình, rồi rút đi. 5 phút sau khi nó rút hoặc bị hạ thì con tiếp theo tới. Cả sự kiện là một máy trạng thái, nên không bao giờ có hai con cùng lúc.
- Chủ của hộ vệ là **Neutral Extra** (tên "Guardians", không cho tiền thưởng). Mỗi lần xuất hiện, nó thù với người chơi thật và mọi ai liên minh hai chiều với họ, còn với phe máy địch và các phe trung lập thì hòa bình. Phe người chơi thấy nó.

**Sức mạnh, tính theo tướng mạnh nhất lúc đó**
- Máu ×3 (ít nhất 2000), sát thương mỗi giây ×3, giáp của tướng +5, cấp bằng cấp tướng cao nhất của người chơi (tối đa 20).
- Quân không phải tướng chỉ gây 50% sát thương. Một đòn không lấy quá 15% máu của nó (Hộ vệ Trật tự: 5%), nên chiêu kết liễu như Reap cũng chỉ ăn được chừng đó.
- Chiêu của hộ vệ tính theo % máu tối đa của nạn nhân. Hex bị gỡ ngay.

**Bốn hộ vệ**
- **Draconiac Dogmater, Guardian of Life**
  - Undying Dogma: 3 s không bị tướng đánh thì hồi 1,5% máu mỗi giây.
  - Lifebloom Spores: mỗi 0,5 s hút 0,5% máu của địch trong 400.
  - Thornbreath: hình nón 600 trước mặt, 8% máu và trói chân (tướng 1 s, lính 2 s).
  - Grasp of the Wilds: kéo tướng ở xa nhất trong 1200 về sát nó, 4% máu.
  - Từ nửa máu, **Seeds of Genesis**: 4 hạt, mỗi hạt có 6% máu của nó. Hạt nào sống đủ 10 s thì nở: nó hồi 10% máu và có thêm 2 rồng con.
- **Driajfuk, Guardian of Chaos**
  - Chaotic Core, đổi mỗi 8 s: Fire (đòn đánh lan 30% trong 250), Frenzy (đánh nhanh ×1,5), Quake (đòn làm chậm).
  - Eruption: 5 vùng nổ sau 1,2 s, 12% máu và choáng 1 s.
  - Chaos Brand: 2 mục tiêu phát nổ sau 4 s, 15% máu cho mọi địch trong 300.
  - Maelstrom: hút mọi địch trong 700 về phía nó trong 2 s, rồi nện 10% máu và choáng 1 s.
  - Từ nửa máu, **Cataclysm**: mưa thiên thạch 3,3 s, rồi nó cuồng nộ (đánh nhanh ×1,3).
- **P.F.G. Counter, Guardian of Order**
  - Equilibrium: một đòn không lấy quá 5% máu của nó.
  - Perfect Counter: 3 s không nhận sát thương; ai đánh nó nhận lại ×2 (tối đa 20% máu của kẻ đó) và bị choáng 1 s.
  - Edict of Silence: câm lặng mọi địch trong 600 trong 3 s, 6% máu.
  - Chains of Law: xích tướng mạnh nhất trong 900 trong 6 s, không cho ra xa quá 500.
  - Từ nửa máu, mỗi 25 s **Verdict of Order**: vòng vàng 5 s, trong lúc đó nó nhận ×1,5 sát thương; hết giờ thì 35% máu và choáng 2 s cho mọi địch trong 700.
- **Viborne the Gilded Reaper, Guardian of Death**
  - Gilded Harvest: đánh lan 60% trong 300. Quân phe người chơi chết trong 800 quanh nó sống lại đánh cho nó 20 s (tối đa 12).
  - Reaper's Mark: tướng ít máu nhất trong 1000; sau 3 s mất 30% máu đã mất + 10% máu tối đa.
  - Gilded Sweep: 10% máu trong 400; nó hồi 5% máu cho mỗi tướng trúng.
  - Gilded Coffin: phong ấn tướng mạnh thứ hai trong 4 s.
  - Từ nửa máu, **Final Harvest**: 8 s hút 1,5% máu mỗi 0,5 s trong 900, rồi dựng tối đa 12 xác.

**Thưởng mỗi hộ vệ**
- Di vật cho tướng mạnh nhất của người hạ nó:
  - **Verdant Dragonscale** (`I9G1`): +1200 máu, +20 hồi máu; mỗi 240 s đỡ một đòn chí tử, còn nửa máu.
  - **Chaos Core** (`I9G2`): +60 sát thương, đánh lan 25%; 15% đòn gây nổ 100 + 10 × cấp tướng trong 200.
  - **Scales of Order** (`I9G3`): +12 giáp, phản 25% sát thương đòn đánh; Use: Perfect Counter 3 s (hồi 45 s).
  - **Gilded Scythe** (`I9G4`): +25 mọi chỉ số, đánh lan 35%; địch bị giết sống lại đánh cho mình 30 s (tối đa 4).
- +1000 vàng cho mỗi người chơi, và kinh nghiệm hạ tướng như thường.
- Một mảnh **Sigil of Origin** (`I9S1`..`I9S4`): một món duy nhất lớn dần 1/4 → 4/4, mỗi mảnh +5 mọi chỉ số; không bán được, chết không rơi. Đồ của hộ vệ mà quân máy nhặt sẽ chuyển sang tướng mạnh nhất của người chơi.

**Progenitor**
- Ấn 4/4 có Use: nghi lễ 10 s tại chỗ người dùng, rồi Progenitor giáng xuống trong 120 s. Nếu nó tan đi mà chưa bị hạ, ấn gọi lại được sau 300 s. Trong lúc có hộ vệ thì ấn im lặng.
- Máu ×8, sát thương ×4, giáp +10, đánh xa 600.
- Light và Void đổi mỗi 15 s. Light: đòn của tướng trượt 30%, nó hồi 1% máu mỗi giây. Void: mỗi đòn đốt 10% mana tối đa, mỗi 5 s Void Bolt 8% máu + câm lặng 2 s.
- Planetfall mỗi 10 s: 3 vùng, 30% máu.
- Từ 66% máu, mỗi 12 s dùng lại một chiêu của bốn hộ vệ (Thornbreath, Eruption, Verdict 3 s, Reaper's Mark). Từ 33%, **Collapse of Stars**: hút mọi địch trong 1000 trong 2 s rồi nện.
- Hạ được: **Spark of Creation** (`I9G5`), Use để chọn vĩnh viễn một trong sáu lực: Light (đồng minh trong 600 hồi 1,5% máu mỗi giây), Void (+30% sát thương phép), Life (chết thì sống lại sau 5 s, hồi 120 s), Death (hút 25% máu), Order (+30 giáp), Chaos (20% đòn gây ×3). Mọi tướng phe người chơi +10 mọi chỉ số, và ấn biến mất.

**Kích thước**
- Đo theo điểm Overhead (đỉnh đầu) của model: bốn hộ vệ đều cao 400 (scale 2,49 / 3,47 / 2,97 / 1,35), Progenitor 520.
- Golem to nhất trên map là Vault Titan (RockGolem ×1,7) cao 320; Migdol Golem 304, Golem of Hate 271, golem đá và golem tượng còn thấp hơn.

**Khác**
- `_aiw_src/gd_data.py`: thêm `A9B8` (Chaos of Creation) vào `CRIT_ABILS`, nên Betrayer của Gul'dan cũng cộng vào chí mạng này.
- Sandbox: trang Enemies: bosses có nút "Guardians event..." (gọi từng hộ vệ hay ngẫu nhiên, hạ, cho rút, chạy đồng hồ 5 s, nhận ấn 4/4, gọi Progenitor, reset). Trong sandbox không có đồng hồ tự chạy.
- Mỗi map nặng thêm khoảng 3,0 MB (Great River 34,6 → 37,6 MB).
- Kiểm tra offline: pjass 13/13 và jasscheck 0 lỗi trên 13 map; script kiểm tra hộ vệ đạt cả 13 map (đủ hàm và biến, `GV_Init` trong main, khối `GV_` khớp với model đã import nên chỉ số hoạt ảnh đúng, model và texture có trong map, id unit / ability / item, chiều cao); các kiểm tra cũ (Deathwing, Dragon Form, hoạt ảnh 77 model, đợt 6a/6b/6c) vẫn đạt.
- Chưa thử trong game.

## 2026-12-12

### Tướng altar và tavern nâng ngang tướng custom; quân lính và quái mạnh gấp đôi
Theo yêu cầu: "nâng cấp tướng altar và tavern lên cùng cấp độ, và làm cho quân lính cũng khỏe hơn, không giờ không ai chơi lính". Người chơi chọn: **chỉ số + skill + một nội tại riêng cho mỗi tướng**, mốc **ngang tướng solo**, quân lính **chỉ tăng chỉ số**, áp dụng cho **lính huấn luyện và quái trung lập**.

Mọi thứ chạy **lúc vào trận** (máy build không có số liệu gốc của game), nên không đụng object gốc của Blizzard và không ảnh hưởng tướng custom (chúng dùng id riêng).

**24 tướng** (16 altar: Paladin, Archmage, Mountain King, Blood Mage, Blademaster, Far Seer, Tauren Chieftain, Shadow Hunter, Death Knight, Lich, Dreadlord, Crypt Lord, Demon Hunter, Keeper of the Grove, Priestess of the Moon, Warden; 8 tavern: Alchemist, Tinker, Firelord, Naga Sea Witch, Dark Ranger, Pandaren Brewmaster, Pit Lord, Beastmaster):
- **Chỉ số**: khi tướng xuất hiện, chỉ số chính **+5**, hai chỉ số còn lại **+2**; mỗi cấp sau **+0,6** chỉ số chính, **+0,3** mỗi chỉ số khác; **+2 giáp**. Ảo ảnh không được.
- **Skill**: số gốc của Blizzard nhân theo từng skill (**x1** Holy Light tới **x4** Inferno; ví dụ Storm Bolt x1,6, Thunder Clap x3,5, Shockwave x2,6, Carrion Swarm và Impale x2,7, Fan of Knives x2,8, Death Coil x1,8, Mana Burn x3), cộng **1,5 x chỉ số chính** mỗi lần dùng (ult **3 x**). Các tướng khác vẫn x1 và +1 / +2 x chỉ số chính. Storm Bolt cấp 3 ở cấp 10 vào khoảng 560 + 1,5 x STR ≈ 650, ngang Q của tướng solo. Thêm vào nhóm skill được nâng: Mana Burn, Acid Bomb, Doom, Stampede, Volcano, Incinerate, Avatar (máu, sát thương, giáp), Metamorphosis (máu), Cluster Rockets sau Engineering Upgrade. Dưới mỗi skill có dòng "Champion: the numbers above are x..." ghi đúng hệ số.
- **Quân triệu hồi** của các tướng này (và quân do chúng gọi tiếp, ví dụ goblin của nhà máy Tinker): **x2 máu, x2 sát thương**.
- **8 tướng tavern** nhận phần cộng theo food của Racial Hero dưới tên **Legendary Mercenary** (`A4R1`, ô (1,1)): +0,2 chỉ số chính mỗi food (+60 ở 300 food).
- **Dạng khác của tướng** (Demon Hunter khi Metamorphosis, Alchemist khi Chemical Rage, Tinker khi Robo-Goblin) giữ nguyên nội tại, hệ số skill và mọi phần cộng; skill của Tinker sau Engineering Upgrade vẫn kích hoạt Overclock.
- Nội tại chỉ gây hiệu ứng lên **kẻ địch**: đánh đồng minh (deny) hay Death and Decay trúng quân mình không kích hoạt gì. Phần giảm sát thương (Tauren, Crypt Lord, Brewmaster, Beastmaster và thú) áp dụng cả với sát thương từ nội tại và hiệu ứng cháy của tướng khác. Ảo ảnh tướng chết không cho Pit Lord sức mạnh.
- **Nội tại riêng** (ô (2,1), tiếng Anh trong game; số tính ở cấp hiện tại):

| Tướng | Nội tại | Hiệu ứng |
|---|---|---|
| Paladin | Lightbringer | Holy Light lan ra mọi unit khác trong 300 quanh mục tiêu: đồng minh còn sống (không phải undead) hồi 50% lượng hồi, địch undead nhận chừng ấy sát thương |
| Archmage | Arcane Mastery | Skill hoàn 25% mana; anh ta và Water Elemental gây thêm 20% sát thương |
| Mountain King | Thunderlord | Mỗi đòn thứ 4: 50 + 0,8 x STR cho địch trong 250 quanh mục tiêu, làm chậm 30% trong 2 s |
| Blood Mage | Sunfury | Địch trúng skill bị đốt 20% sát thương đó mỗi giây trong 3 s |
| Blademaster | Wind Blade | Mỗi đòn thứ 4: lưỡi gió dài 700 xuyên qua mục tiêu, 40 + 1 x AGI cho mọi địch trên đường |
| Far Seer | Storm Caller | Mỗi 6 s: sét đánh địch gần nhất trong 800 (60 + 1 x INT), nảy sang 2 địch khác trong 500 với nửa sát thương |
| Tauren Chieftain | Earthshaker | Nhận ít hơn 15% sát thương; mỗi đòn thứ 5: 50 + 0,6 x STR quanh anh ta (250), làm chậm 50% trong 2 s |
| Shadow Hunter | Voodoo Spirits | Mỗi 6 s: hồi cho đồng minh mất máu nhiều nhất trong 700 (60 + 1,5 x AGI), nguyền địch gần nhất (60 + 1 x AGI) |
| Death Knight | Unholy Strength | Mỗi đòn thứ 4: thêm 40 + 0,8 x STR sát thương và hồi chừng ấy máu |
| Lich | Frozen Heart | Địch trúng skill bị làm lạnh 3 s (chậm 30%); gây thêm 20% sát thương lên địch đang bị chậm |
| Dreadlord | Nathrezim Thirst | Hồi 15% mọi sát thương gây ra (ban đêm 25%) |
| Crypt Lord | Chitinous Hide | Nhận ít hơn 20% sát thương từ đòn đánh; mỗi đòn thứ 5: thêm 40 + 0,8 x STR, làm chậm 50% trong 2 s |
| Demon Hunter | Twin Blades | Mỗi đòn thứ 3 đánh hai lần: mục tiêu nhận lại đòn đó, địch trong 200 nhận 50% |
| Keeper of the Grove | Grove's Blessing | Mỗi 5 s: anh ta và đồng minh đang mất máu trong 600 hồi 30 + 0,5 x INT |
| Priestess of the Moon | Lunar Arrow | Mỗi đòn thứ 4: thêm 40 + 1 x AGI, làm chậm 50% trong 2 s; ban đêm văng 50% ra địch trong 200 |
| Warden | Shadow Dance | Sau mỗi skill, 3 đòn kế tiếp trong 6 s nhanh hơn 50% và thêm 0,6 x AGI sát thương |
| Alchemist | Philosopher's Stone | Hồi 1% máu tối đa mỗi giây, 3% khi dưới 40% máu |
| Tinker | Overclock | Mỗi skill: +40% tốc đánh, +80 tốc chạy trong 5 s |
| Firelord | Living Flame | Đòn đánh đốt 25% đòn đó mỗi giây trong 3 s; địch trong 250 quanh anh ta mất 10 + 0,2 x INT mỗi giây |
| Naga Sea Witch | Tidewalker | Mỗi đòn thứ 4: 40 + 0,8 x AGI cho địch trong 250 quanh mục tiêu, làm chậm 30% trong 2 s |
| Dark Ranger | Piercing Arrow | Mỗi đòn thứ 4: thêm 40 + 1 x AGI cho mục tiêu và mọi địch trên đường dài 600 phía sau nó |
| Pandaren Brewmaster | Iron Belly | Nhận ít hơn 20% sát thương, 35% khi dưới nửa máu |
| Pit Lord | Lord of Destruction | Tướng địch chết trong 900: hồi 25% máu, +2 STR vĩnh viễn (tối đa +30); địch khác chết ở đó: hồi 2% |
| Beastmaster | Pack Leader | Anh ta và thú của anh ta gây thêm 20% và nhận ít hơn 15% sát thương |

**Quân lính và quái**: unit **huấn luyện ở nhà hoặc mua** (lính đánh thuê, Goblin Laboratory...) của mọi người chơi, cả người lẫn máy, và **quái có trên bản đồ lúc bắt đầu**: **x2 máu** (giữ tỉ lệ máu đang có), **x1,5 sát thương trung bình** (cả hai loại đòn). Không áp dụng cho công nhân, tướng, quân triệu hồi, ảo ảnh, dummy, và mọi unit tạo bằng trigger (boss khảo nghiệm, quân triệu hồi của tướng custom). Unit đổi dạng (Druid, Crypt Fiend chui đất, Obsidian Statue, nâng cấp Berserker...) được cộng lại cho dạng mới; nếu engine giữ nguyên phần cộng cũ thì không cộng thêm lần nữa. Sát thương skill của tướng lên lính giữ nguyên.

- Code: `_aiw_src\bz_code.j`, `bz_globals.j`, `bz_data.py` (mọi con số, tooltip, ability `A6H0..A6HN` cho nội tại, `A6Z0` +2 giáp, `A6Z1` làm chậm cùng buff `B6Z1`, `A6Z2` / `A6Z4` tốc đánh của Tinker / Warden, `A6Z3` tốc chạy của Tinker), `patch_bz()` trong `patch_map.py`, `bz_sandbox.py` (bước `bz` trong `build_sandbox.py`). `BZ_Init` chạy bằng `ExecuteFunc` (luồng riêng): `main` gọi khoảng 40 hàm init trong cùng một luồng, việc quét quái lúc đầu trận không được ăn vào giới hạn lệnh của luồng đó. Unit chết khi đang bị làm chậm được gỡ hiệu ứng ngay (tướng hồi sinh, lính được Resurrection không bị chậm mãi); unit đang ở trong tàu hoặc bị ẩn không bị nội tại đánh trúng hay hồi máu. `ss_data.py` / `ss_code.j`: hệ số theo skill (`SPELL_F`), 1,5 / 3 x chỉ số chính cho 24 tướng này, kiểu `mul` mới. `lv_code.j` / `lv_data.py`: Legendary Mercenary.
- 12 map + TestSandbox build lại từ `backup_before_aiw`; `jasscheck` **0 lỗi** (máy này không có pjass). **Chưa test trong game.** Các điểm dựa trên hiểu biết về engine mà chưa thử: đặt field skill lúc chạy (cách lớp `ss` vẫn dùng) có tác dụng cho cả skill bị động như Avatar; `BlzSetUnitMaxHP` / `BlzSetUnitBaseDamage` sau khi unit đổi dạng; aura Endurance âm chỉ nhắm "self" cho hiệu ứng làm chậm. Id dạng khác của Alchemist (`Nalm`, `Nal2`, `Nal3`), Robo-Goblin (`Nrob`) và skill nâng cấp của Tinker (`ANs1..3`, `ANc1..3`, `ANg1..3`) lấy theo dữ liệu 1.31 nhưng máy này không có dữ liệu game để đối chiếu (chỉ `Edmm` có trong `common.ai`); id sai thì chỉ không có tác dụng, không gây lỗi.

### Sửa: nội tại của Kyrestia, Xavius, Varian và bị động của Denathrius không hiện icon
- **Lỗi**: các ability sau dựng trên `AId1` (ability của item: +giáp), mà ability của item **không bao giờ hiện trên command card** (cùng lỗi với Racial Hero ngày 03/12):
  - nội tại Guardian / Divine Guardian (Kyrestia, `A5K0` / `A5K5`), Lord of the Night / Eternal Night (Xavius, `A5X0` / `A5X5`), Regal Presence (Varian, `A4V0`);
  - bị động học được **E Nightmare Feast** của Xavius (`A0H3`) và **Q Grave Call / W Legion of the Dead / E Dominion of Death** của Denathrius (`A0N1` / `A0N2` / `A0N3`): vẫn học được, nhưng học xong không có icon.
- **Sửa**: cả 9 ability dựng trên Evasion của quái (`ACev`, **0% né**), giống Racial Hero, Betrayer và Remornia. Nội tại hiện ở ô (1,1); bị động học được hiện ở ô của phím Q / W / E.
  - Regal Presence trước nằm ở ô (0,1), trùng nút Patrol; giờ chuyển sang (1,1).
  - Tooltip, icon, cấp học và hiệu ứng (do code chạy, chỉ đọc cấp skill) giữ nguyên.
- 0% né không làm mất né thật: game không cộng dồn nhiều nguồn né mà lấy mức cao nhất. Map đã dựa vào điều này cho khoảng 70 nội tại khác, nhưng chưa thử riêng. Blade Fury của Varian (`AEev`) có tỉ lệ né 0 và phản đòn bằng code, nên hai ability không đụng nhau.
- Code: `_aiw_src\kx_data.py` (`_innate`, A0H3), `_aiw_src\vw_data.py` (A4V0), `_aiw_src\dn_data.py` (`passive`, A0N1-A0N3).
- Build trên máy không có MapGen: 12 map + TestSandbox từ `backup_before_aiw` (đã `git pull`, khớp `origin/main`); `jasscheck` 0 lỗi (máy này không có pjass). So với map đã commit, cả 13 map chỉ khác `war3map.w3a`, và trong đó chỉ khác đúng 9 bản ghi trên (mỗi bản chỉ đổi base và field `Idef` → `Eev1`; Regal Presence đổi thêm vị trí nút). Quét lại: không còn skill hero học được nào dựng trên ability item. **Chưa test trong game.**

## 2026-12-11

### Deathwing làm lại: Soulshackler, một tội mỗi lúc bằng giao ước máu
Theo yêu cầu: Alexstrasza là Soul Binder, chia sẻ linh hồn; Deathwing thì nô dịch chúng. `MapGen/heroes13.py` viết lại gần hết. Mã JASS (`NX_`) giờ là của riêng hắn, không còn chép từ mã của Alexstrasza; Sin Bond và Sin Binder (`A7B0`, `SN_`) bỏ hẳn.
- **Blood Covenant** (`A7V0`, phím C, ô (1,1)):
  - Mỗi lúc chỉ **một tội** ở cạnh hắn, không giới hạn thời gian. Gọi tội khác thì tội đang có biến mất. Gọi đúng tội đang có thì bị từ chối.
  - **Giao ước máu:** mất 10/20/30% máu tối đa theo rank, Pride 40/50/60%; Aspect of Death chỉ mất một nửa. Không đủ máu thì bị từ chối và không tốn gì. Hồi chiêu 10 s, Pride 45 s.
  - Tội lên rank khi đang ở cạnh hắn thì đổi dạng ngay tại chỗ, giữ tỉ lệ máu, không tốn máu.
  - Rank nhân máu, giáp và sát thương ×1/×1,5/×2 (Pride ×1/×2/×3); chiêu của tội lên cấp theo rank.
  - Tội không còn là đơn vị "summoned", nên dispel không giết được; Envy và Gluttony là undead.
- **Sin Codex** (`A7C0`, O, ô (2,1)) giờ chỉ để học: 1 điểm tội mỗi cấp, cấp 20 thêm 2. Rank II cần cấp 3, rank III cấp 5; Pride cần cấp 6/8/10. Black Dragon (G) vẫn ở trong codex.
- **Kỹ năng riêng của Deathwing** (điểm kỹ năng thường; Q/W/E 3 cấp, R 1 cấp):
  - **Q Shadowflame Lance** (`A7H1`): một đường dài 900, 90/160/230 + STR sát thương phép, rồi cháy 10/20/30 mỗi giây trong 3 s.
  - **W Molten Hide** (`A7H2`): +2/4/6 giáp; kẻ đánh cận chiến chịu lại 20/30/40% sát thương.
  - **E Blood Tithe** (`A7H3`): mọi địch trong 500 nhận 80/140/200 + 0,8×STR sát thương phép; hắn hồi 50% tổng sát thương gây ra.
  - **R Destroyer Unbound** (`A7H4`, cấp 6): 25 s, +8 giáp, +1000 máu, +40 sát thương, nhận nửa sát thương phép; đòn đánh lan 50% trong 250 và hút 25% máu. Hồi 100 s.
  - Từ cấp 11 hắn nhận điểm thuộc tính như mọi tướng: `_aiw_src/lv_code.j` thôi bỏ qua H0DW/H0DX/H0DY.
- **Cấp 20: Devour Sin** (`A7V8`, phím F trong Blood Covenant, hồi 90 s): hắn nuốt tội đang ở cạnh. Trong 60 s, máu tối đa, giáp và sát thương của tội được cộng vào hắn, và hắn hồi bằng lượng máu tội còn lại. Hóa rồng hoặc chết thì hiệu ứng kết thúc sớm.
- **Bảy tội, bộ chiêu mới** (số trong ngoặc là rank I):
  - **Q Wrath** (1000 máu, giáp 3, 36–45, cận chiến):
    - Searing Rage: đánh lan 30/45/60%.
    - Mounting Fury: mỗi đòn +8% tốc đánh và +5% sát thương, tối đa 6/9/12 đòn; hết sau 3 s không đánh.
    - Berserk.
  - **W Envy** (700 máu, đánh bằng phép, tầm 700):
    - Covetous Gaze: nguyền, địch trượt 20/30/40%, tự dùng.
    - Tempest of Envy: bão 30/45/60 sát thương mỗi giây trong 8 s.
    - **Covet:** sao chép món đồ tốt nhất của một tướng địch cho Deathwing, tối đa 1/2/3 món. Không lấy đồ divine hay chiến lợi phẩm. Bản sao không bán, không vứt được, và mất khi Envy mất.
  - **E Greed** (800 máu, đánh xa tầm 500):
    - Ill-Gotten Mending: hồi máu, tự dùng.
    - Hunger of Greed: aura hút máu 15/22/30%.
    - Hoarded Souls: hồi sinh 2/3/4 lính.
    - **Plunder:** mỗi đòn đánh cướp vàng bằng 10/15/20% sát thương lên quân, 25/37,5/50% lên nhà, lấy từ người chơi bị đánh. Creep cho một nửa, không lấy của ai.
  - **R Gluttony** (1300 máu, cận chiến):
    - Feast of Bones: 2/3/4 xương binh và 1/1/2 ghoul, tự dùng.
    - Devour: nuốt lính cấp ≤ 4/6/8.
    - **Gorge:** 200/300/400 sát thương. Nếu giết được một tướng, Deathwing được vĩnh viễn 10/15/20% chỉ số mạnh nhất của tướng đó.
  - **A Lust** (750 máu, cận chiến):
    - Fatal Embrace: chí mạng 15/22/30%, ×2,5/3/3,5.
    - Veil of Desire: tàng hình vĩnh viễn.
    - Seduction: ru ngủ.
    - Enthrall: chiếm lính cấp ≤ 5/6/8.
  - **S Sloth** (1800 máu, giáp 8, chạy 200):
    - Aura of Torpor: địch chậm 15/22/30% cả di chuyển lẫn tốc đánh (chỉ địch).
    - Miasma: 20/30/40 sát thương độc mỗi giây trong bán kính 400/600/800.
    - Hardened Hide: mỗi đòn đánh vào nó bị bớt 8/12/16.
  - **D Pride** (3000 máu, giáp 6, 76–90 sát thương chaos, tối thượng; rank III 9000 máu, giáp 18, 227–271):
    - **Unworthy:** khi xuất hiện, mọi địch trong 900/1100/1300 bị chậm 20/40/60% và giảm 15/30/45% sát thương trong 6 s.
    - **Beneath Me:** địch ở gần nó gây ít hơn 10/20/30%.
    - **Kneel!:** stomp 150/300/450 sát thương, choáng.
    - **Humiliation:** một địch gây ít hơn 20/40/60% và nhận thêm 15/30/45% trong 8 s.
    - **Unyielding:** nó và Deathwing miễn phép khi nó còn sống; nó chỉ nhận nửa sát thương từ những gì không phải tướng.
- **AI máy** (`NX_AI`):
  - Học kỹ năng (R trước) và tiêu điểm tội (Pride trước, rồi một tội chính tùy người chơi).
  - Luôn giữ một tội bên cạnh; gọi Pride khi đánh lớn.
  - Dùng Q/E/R, và cho tội dùng chiêu của riêng nó.
  - Ở cấp 20, nuốt tội khi tội sắp chết hoặc khi bị dồn.
- **Khảo nghiệm của Alexstrasza** (`deathwing.py`):
  - Boss Deathwing có đủ 7 tội rank III, gọi Pride ngay khi người thách đấu tới gần, dùng Destroyer Unbound khi còn 50% máu (câu thoại mới), và vẫn hóa rồng.
  - Khi boss rút, tội của nó đi theo.
  - Danh hiệu Aspect of Death giờ là "giao ước máu chỉ tốn một nửa", thay cho "Sin Bond giữ 4 tội".
- **Black Dragon** (`blackdragon.py`):
  - Take Flight dời sang ô (1,1).
  - Kỹ năng riêng của hắn đi theo qua mọi lần đổi dạng (mọi dạng đều liệt kê chúng) và bị ẩn khi là rồng.
  - Blood Covenant được dựng lại khi hắn trở về dạng người.
- **Chỗ nối khác:**
  - `_aiw_src/gd_data.py`: chí mạng của Lust chỉ còn `A7L1`.
  - `patch_map.py` và `sb_code.j`: chỉ sửa chú thích.
  - Sandbox, trang "Hero trials 7": thêm nút "Deathwing: awaken every sin now".
  - `HERO_COMPARE.md`: số liệu mới của Deathwing (L20 HP 2408, DPS 87).
- **Sửa sau lần thử đầu:**
  - **Sloth làm chậm cả đồng minh:** Aura of Torpor dựa trên Slow Aura của Tornado (`Aasl`), mà aura này làm chậm mọi đơn vị quanh nó. Giờ nó là Endurance Aura (`AOae`) mang giá trị âm, chỉ nhắm địch (`air,ground,enemy,vuln,invu`), vẫn hiện biểu tượng Slow Aura (`Basl`).
  - **Pride đánh rất yếu:** model gốc Doom Guard (`nbal`) có hai vũ khí; vũ khí 1 chỉ đánh không quân, nên khi đánh quân mặt đất Pride luôn dùng vũ khí 2 gốc (35–42 sát thương, ở mọi rank). Giờ mọi tội chỉ bật vũ khí 1 (`uaen` 1), và vũ khí 1 của Pride đánh cả mặt đất lẫn không quân.
  - **Pride mạnh hơn Araz ở mọi rank:** gốc mới 3000 máu, 75+1d15 (trước 2000 máu, 55+1d10). Pride rank I/II/III: 3000/6000/9000 máu, 76–90 / 152–181 / 227–271 sát thương (khoảng 52/104/156 DPS); Araz của Alexstrasza: 3000/4500/6000 máu, khoảng 50/64/82 DPS.
  - check_aspects thêm hai kiểm tra: vũ khí của mọi tội và aura của Sloth (đã thử: bắt được cả hai lỗi trên map cũ).
  - **Pride của boss yếu hơn (theo yêu cầu):** Pride do boss Deathwing gọi trong khảo nghiệm của Alexstrasza giờ có đúng chỉ số của Araz rank III: 6000 máu, giáp 12, 116–145 sát thương (thay vì 9000 máu, giáp 18, 227–271), và không có Disdain, nên quân và linh hồn của Alexstrasza gây đủ sát thương lên nó. Chiêu của nó giữ nguyên rank III. Pride của người chơi không đổi. Code: `NX_Make` đặt lại chỉ số khi chủ là Neutral Hostile (`heroes13.BOSS_PRIDE_*`), Disdain bỏ qua Pride của Neutral Hostile.
- **Kiểm tra offline:** sandbox và 12 map dựng lại; pjass 13/13, jasscheck 0 lỗi. Script kiểm tra riêng cho Deathwing (check_aspects, viết lại cho thiết kế mới) đạt cả 13 map. Các kiểm tra cũ (Dragon Form, hoạt ảnh, đợt 6a/6b/6c) vẫn đạt. Mọi file dữ liệu đối tượng (kỹ năng, đơn vị, vật phẩm) đọc lại trọn vẹn.
- **Chưa thử trong game:** toàn bộ phần làm lại:
  - giao ước máu và đổi tội;
  - chiêu của 7 tội và các hiệu ứng JASS của chúng;
  - kỹ năng Q/W/E/R và Devour Sin;
  - ẩn kỹ năng khi hóa rồng;
  - AI mới.

### Deathwing: tướng mới theo bảy đại tội, hai Aspect là khảo nghiệm của nhau
**Deathwing the Destroyer** (`H0DW`, file mới `MapGen/heroes13.py`, tiền tố `NX_`, thuê ở Hall of the Dead) là đối lập của Alexstrasza. Hắn hoạt động y như cô: không có kỹ năng tướng, mỗi cấp 1 điểm (cấp 20 cho 3), học trong **Sin Codex** (O). Thay cho linh hồn là **bảy đại tội**.
- **Model:** dạng Visage trong gói "Deathwing [The Destroyer] - Black Dragon" của Dartz (Blizzard Entertainment), cùng icon Classic của gói (`BTNDeathwingVisage`, `BTNDeathwingDragon`). Cỡ theo lớp 'tall' (scale 0,86). Đánh cận chiến bằng chùy; đoạn xoay "Attack Walk Stand Spin" đổi thành Cinematic.
- **Chỉ số:** STR 21 (+2,7), AGI 13 (+1,2), INT 18 (+2,2), chính STR; 25–35 sát thương ở cấp 1, 2,0 s, tầm 128; giáp 2; chạy 290. Như Alexstrasza, hắn không nhận điểm thuộc tính cấp 11–20.
- **Bảy tội**, mỗi tội 3 rank (cấp 1/3/5; Pride cấp 6/8/10). Model là các file bạn tải trong `E:\War3\Model\DeathWing`; texture nằm ở `war3mapImported\Sins\<tội>\`.
  - **Q Wrath** (Lord Overheat): cận chiến, đánh lan 25/35/45%. Rank II thêm Battle Fury (đồng minh trong 500 +25% sát thương, 20 s); rank III thêm Molten Eruption (120 sát thương, choáng 2 s trong 250).
  - **W Envy** (Ner'zhul): đánh xa bằng phép, tầm 600. Covetous Gaze làm địch đánh trượt 33%. Rank II/III thêm Wave of Spite (150/220 theo đường); rank III thêm Tempest of Envy (bão 8 s, 30 sát thương/s trong 300).
  - **E Greed** (Nhal'ish): hồi máu đồng minh 35/50. Rank II thêm aura hút máu 15% cho quân cận chiến; rank III thêm Hoarded Souls (hồi sinh 2 lính đã chết).
  - **D Gluttony** (Lord Marrowgar): dựng xương binh và Gorging Ghoul từ xác. Rank II thêm Devour (nuốt lính cấp ≤ 5); rank III thêm Bone Spikes (100 sát thương theo đường, hất tung 1 s).
  - **F Lust** (Macula Holder): tàng hình vĩnh viễn, thấy tàng hình trong 900, chí mạng 15% ×2,5 / 20% ×3 / 25% ×3. Rank II thêm Seduction (ru ngủ 10 s, tướng 5 s); rank III thêm Enthrall (chiếm vĩnh viễn lính cấp ≤ 5).
  - **T Sloth** (Viscidus): bạn đồng hành bị trói với hắn như Al'Akir của Alexstrasza, tự dựng lại 30 s sau khi chết. Aura làm địch chậm 10/15/20%; rank II thêm Lethargy (chạy chậm 40%, đánh chậm 25%); rank III thêm Idle Rest (đồng minh hồi 0,5% máu tối đa mỗi giây).
  - **R Pride** (Savior of Warcraft, tối thượng): 3000/4500/6000 máu, giáp 8/10/12, sát thương chaos, miễn phép. Aura of Pride (+20% sát thương trong 900), Humble (−5 giáp), Kneel! (200 sát thương, choáng 2 s trong 400).
  - **Sin Bond:** tối đa 3 tội trong Wrath, Envy, Greed, Gluttony và Lust cùng lúc (4 khi là Aspect of Death).
- **Sin Binder** (`A7B0`, nút B trong codex từ cấp 10), bản đối xứng của Soul Binder: mọi tội đã thức được gọi ra và trói với hắn, không giới hạn thời gian; sát thương hắn nhận được chia đều cho các tội còn sống.
- **Black Dragon** (file mới `MapGen/blackdragon.py`, tiền tố `BD_`, chạy trên mã của Dragon Form): chỉ cho **Aspect of Death**. Nút G trong Sin Codex, 150 mana, hồi 240 s, kéo dài 120 s. Model rồng cùng gói; 'Attack Slam' và 'Spell Slam 1' (5,3 s) đổi thành Cinematic.
  - **Rồng mặt đất** (`H0DX`): +1800 máu, +8 giáp, vuốt cận chiến tầm 200 (47–65 + STR mỗi 1,8 s), đánh lan 40% trong 200. Bốn chiêu riêng:
    - **Q Shadowflame Breath:** hình nón dài 700, 200 + 1,6×STR sát thương phép.
    - **W Earth Shatter:** rồng chồm lên đập đất. 0,7 s sau, địch trong 450 nhận 160 + 1,2×STR, bị choáng 1 s (tướng 0,5 s), lính mặt đất bị hất lùi 300.
    - **E Blood of the Old Gods:** mọi địch trong 600 nhận 120 + 1,2×STR sát thương phép; hắn hồi 50% tổng sát thương gây ra.
    - **R Cataclysm:** 8 tảng đá nóng chảy trong 3,2 s rơi vào vùng 300 quanh điểm chọn, mỗi tảng 120 + 0,8×STR trong bán kính 200.
  - **Bay** (`H0DY`, phím F): qua mọi địa hình, chạy 380, phun lửa tầm 450 có lan, không có chiêu.
  - Hết giờ, chết trong dạng rồng, các nút ẩn/hiện: giống hệt Dragon Form của Alexstrasza.
- **AI máy cho cả hai tướng.** Trước đây AI Commander không bao giờ thuê Alexstrasza.
  - `MapGen/heroes12.py` có AI riêng cho Alexstrasza (`AX_AI`), Deathwing dùng bản sao của nó (`NX_AI`): tiêu điểm (tối thượng trước, rồi rải đều), gọi linh hồn/tội khi có địch, bắt chúng dùng chiêu, trói chúng bằng Soul/Sin Binder từ cấp 10, hóa rồng khi quanh có từ 5 "điểm địch" (tướng tính 3), dùng 4 chiêu rồng, và khi bị dồn mà không còn chiêu thì bay lên vài giây.
  - `_aiw_src/patch_map.py`: hàng 23/24 của bảng tướng AI là Alexstrasza/Deathwing (chN 25), dạng rồng quy về hàng của tướng. Hàng Voidflame/Forsaken của Xal'atath dời sang 25/26.
- **Hai khảo nghiệm đối xứng** (viết lại `MapGen/deathwing.py`): Alexstrasza cấp 10 gặp Deathwing, Deathwing cấp 10 gặp Alexstrasza.
  - **Boss là chính tướng kia**, thuộc Neutral Hostile, cấp 10. Nó có đủ mọi linh hồn/tội ở rank cao nhất và danh hiệu đã thắng của mình (Bond 4, hóa rồng), thêm +3000 máu, +6 giáp, +30 sát thương, +300 mana, +100% hồi mana.
  - **Boss dùng đúng AI của tướng đó:** gọi quân, cho quân dùng chiêu, tung tối thượng, hóa rồng khi có từ 3 "điểm địch" (một tướng là đủ), dùng Soul/Sin Binder khi còn 50% máu. Mỗi giây, quân của boss trong 2500 bị lùa vào người thách đấu (không ngủ, không về chỗ canh).
  - Như 6b, chỉ người thách đấu và mọi đơn vị của chủ nó gây sát thương được lên boss. Người thách đấu chết hoặc ở xa boss quá 2500 trong 15 s thì boss rút cùng quân, 120 s sau quay lại.
  - **Thắng:** Alexstrasza thành Queen of Dragons và nhận Ruby Heart như trước. Deathwing thành **Aspect of Death** (Sin Bond 4, mở Black Dragon) và nhận **Demon Soul** (`I1K2`: +50 STR, +1500 máu, +15 giáp; khi hắn cầm, mọi tội +25% máu và +25% sát thương).
  - Mỗi bên có 8 câu thoại (báo trước, xuất hiện, quay lại, trói quân, hóa rồng, rút lui, ngã xuống, chiến thắng).
  - Khảo nghiệm Grim Batol cũ (Deathwing creep `n1K1`, rồng con và rồng đen `n1K2`/`n1K3`, mưa thiên thạch, Cataclysm) đã bỏ hẳn.
- **Các chỗ nối khác:**
  - `MapGen`: `halls.py` (Hall of the Dead có Deathwing), `sizes.py` (lớp 'tall'), `objects.py` (hai chiến lợi phẩm), `build_map.py`.
  - `_aiw_src/lv_code.j`: lớp cấp 20 bỏ qua H0DW/H0DX/H0DY như Alexstrasza. `sb_code.j`: Soul Binder của boss chờ tới 50% máu. `gd_data.py`: chí mạng của Lust (`A7L1`–`A7L3`) vào danh sách Betrayer của Keleseth.
  - Sandbox: trang mới "Hero trials 7" (vào từ trang 6) có 4 nút: "Deathwing: Alexstrasza comes now", "Deathwing: be Aspect of Death now", "Deathwing: Black Dragon now (Aspect)", "Deathwing: end the Black Dragon now".
  - `HERO_COMPARE.md`: thêm Deathwing.
- **Kiểm tra offline:** sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13. Script kiểm tra mới đạt ở cả 13 map: đủ hàm, thứ tự khởi tạo AX → NX → SN → DW → DF → BD, mã của Deathwing không còn sót tên hàm của Alexstrasza; 9 model mới (Deathwing, rồng đen, bảy tội) có đủ Attack/Walk/Stand/Death và xếp đoạn theo thời gian; đủ unit, chiêu và vật phẩm mới; Sin Codex 9 nút ở mọi cấp, không trùng lệnh, đổi dạng đúng H0DW → H0DX → H0DY; Hall of the Dead bán Deathwing. Ở 12 map: bảng tướng AI có Alexstrasza/Deathwing ở hàng 23/24, Xal'atath ở 25/26. Các kiểm tra cũ (Dragon Form, hoạt ảnh, đợt 6a/6b/6c) vẫn đạt; phần chờ đợi của chúng đã chỉnh theo thay đổi (Grim Batol cũ bỏ, thêm bản sao của Deathwing). Map nặng thêm khoảng 6 MB (Great River 30,2 → 36,2 MB): Deathwing và rồng đen ~2 MB, bảy tội ~3,5 MB.
- **Chưa thử trong game:** toàn bộ Deathwing (model, cỡ, 7 tội và chiêu của chúng, Sin Binder, Black Dragon), AI mới của cả hai tướng, hai khảo nghiệm (boss xuất hiện, lùa quân, Binder ở 50% máu, hóa rồng, rút lui, thắng).

### Sửa sau lần thử đầu: Dragon Form của Alexstrasza
Bạn thử trong game và báo 3 lỗi; đã sửa trong `MapGen/dragonform.py`:
- **Chiêu rồng hiện chậm:** lệnh hóa rồng giờ ra ngay sau khi bấm nút (timer 0 s), chưa ăn thì 0,3 s thử lại một lần (trước là 1 s). Khi lệnh ăn thì nút linh hồn ẩn và Q/W/E/R hiện luôn, không chờ hóa xong; một timer 0,02 s bắt khoảnh khắc cô thành rồng. Hóa không thành (chết, hoặc sau 10 s) thì mọi nút được trả lại.
- **Rồng đi trên đất mà dùng động tác bay:** phép hóa thân (kiểu Robo-Goblin) gắn nhãn hoạt ảnh "alternate" cho dạng mới, mà trên model này "alternate" là rồng đang bay. Rồng mặt đất giờ được gỡ nhãn ngay khi hóa và gỡ thêm lần nữa sau 0,8 s (`AddUnitAnimationProperties`). Cất cánh / hạ cánh vẫn do engine lo như trước.
- **Soul Codex trống khi về dạng elf:** codex được giữ qua lần hóa thân (permanent) nhưng các nút bên trong thì không. Nay codex không còn permanent: về dạng elf thì codex được dựng mới (`DF_Codex`), mọi nút về đúng cấp và điểm (`DF_Sync`). Mỗi 0,1 s, nếu dạng elf thiếu codex hoặc codex trống thì tự dựng lại.
- Codex mới làm mất hồi chiêu của nút Dragon Form: nút giờ hiện **mờ** (không còn bị ẩn) cho tới hết 240 s; AI cũng chờ hết 240 s.
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13, kiểm tra Dragon Form đạt ở cả 13 map. Chưa thử lại trong game.

### Alexstrasza: model mới, cách đánh mới và Dragon Form cho Queen of Dragons
- **Model:** dạng Visage trong gói "Alexstrasza [The Life-Binder] - Red Dragon" của Dartz (Blizzard Entertainment), thay cho "10.0 Alexstrasza" của Lazyman. Icon mới `BTNAlexstraszaVisage` (và bản DISBTN). Cỡ trong game vẫn theo lớp 'tall' (đầu ở 125, scale 0,9).
- **Cách đánh:** model chỉ có đòn gậy cận chiến (Attack 1–6, Attack Slam 1–3, Attack Walk Stand Spin); các đoạn đó đổi tên thành Cinematic nên không bao giờ chạy và `slim.py` bỏ chúng. Ba đoạn ném phép (Spell 2, Spell 3, Spell Throw) thành Attack 1–3: cô vẫn ném tia lửa ở tầm 600 nhưng nay đúng động tác ném. Điểm nhả đạn 0,2 s, đạn bay ra từ tay phải; tốc hoạt ảnh đi bộ khớp với model mới.
- **Dragon Form** (file mới `MapGen/dragonform.py`, tiền tố `DF_`), chỉ cho Queen of Dragons (thắng khảo nghiệm Deathwing ở cấp 10). Nút nằm trong Soul Codex (O rồi G): 150 mana, hồi 240 s, kéo dài **120 s**. Model rồng cùng gói.
  - **Rồng trên mặt đất** (`H0AD`): +1500 máu, +6 giáp, chạy 300. Đánh xa 450 bằng hơi lửa có lan (75 / 150 / 200), 35–53 + INT mỗi 1,5 s. Bốn chiêu riêng:
    - **Q Flame Breath** (`A3F3`): hình nón dài 700. Địch nhận 180 + 1,5×INT sát thương phép, đồng minh (cả linh hồn) hồi 100 + 1×INT. 70 mana, hồi 8 s.
    - **W Wing Buffet** (`A3F4`): rồng chồm lên đập cánh. Khi cánh hạ xuống (0,9 s sau điểm thi triển), địch trong 400 nhận 150 + 1×INT, bị choáng 1 s (tướng 0,5 s), lính mặt đất bị hất lùi 300. 90 mana, hồi 14 s.
    - **E Lifebinder's Grace** (`A3F5`): cô và đồng minh trong 700 hồi 250 + 2×INT. 110 mana, hồi 18 s.
    - **R Dragonfire Rain** (`A3F6`): 6 quả cầu lửa trong 3 s vào vùng 300 quanh điểm chọn, mỗi quả 100 + 0,6×INT trong bán kính 200. 150 mana, hồi 25 s.
  - **Bay** (`H0AF`, Take Flight / Land, phím F): bay qua mọi địa hình, cận chiến không với tới, chạy 380, vẫn phun lửa. Không có chiêu: 4 chiêu bị ẩn nhưng vẫn đếm hồi.
  - **Hết giờ:** còn 10 s thì có báo. Hết giờ thì cô hạ cánh nếu đang bay (chỗ không đáp được thì dời tới chỗ đất đi được gần nhất) rồi trở lại dạng elf.
  - **Trong dạng rồng:** nút linh hồn và Soul Codex bị ẩn (không mất cấp, hồi chiêu vẫn chạy); không thuê được Alexstrasza thứ hai. Chết trong dạng rồng thì khi hồi sinh cô trở lại dạng elf.
  - **AI máy:** hóa rồng khi quanh cô có nhiều địch (tướng tính 3), dùng 4 chiêu mặt đất, không bay.
- **Cách đổi dạng:** `A3F1` (kiểu Robo-Goblin, nút ẩn) cho H0AL ↔ H0AD, `A3F2` (Raven Form của Medivh) cho H0AD ↔ H0AF; cả hai được giữ qua mọi dạng (`UnitMakeAbilityPermanent`). Soul Codex là chiêu gắn sẵn trên loại unit của dạng elf nên cũng được đặt permanent trước khi đổi dạng. Offline không biết chắc engine có giữ được chiêu loại này không, nên có ba chốt:
  - nút chỉ được mở lại nếu đúng là bản đã bị ẩn (`BlzGetUnitAbility`, giữ bằng `SaveAbilityHandle`);
  - cấp các nút trong codex được trả lại theo rank (`DF_Sync`);
  - nếu codex bị dựng lại và mất hồi chiêu Dragon Form thì nút tự ẩn cho tới hết 240 s.
- `MapGen/heroes12.py`: model, icon và đổi tên đoạn; `AX_IsAlex` (chết, hồi sinh, lên cấp và sách tẩy điểm áp dụng cho cả dạng rồng; học linh hồn chỉ ở dạng elf); Soul Codex thêm nút Dragon Form `A3F0` (ẩn với mọi người chơi cho tới khi là Queen).
- `_aiw_src`: `lv_code.j` (điểm thuộc tính cấp 11–20 không áp cho H0AD/H0AF), `sb_code.j` (Soul Binder vẫn chia sát thương ở dạng rồng; AI chỉ dùng Soul Binder ở dạng elf), `lv_data.py` (Soul Codex hiện đủ 9 nút).
- `HERO_COMPARE.md`: thêm dòng Dragon Form.
- Sandbox, trang "Hero trials 6": 2 nút mới "Alexstrasza: Dragon Form now (Queen)" và "Alexstrasza: end the Dragon Form now". Cần làm Queen trước bằng nút "be Queen of Dragons now" ở trang 5.
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13. Kiểm tra riêng cho đợt này đạt ở cả 13 map: đủ id mới, file model, texture và icon; model elf còn Attack 1–3 và không còn đòn gậy; model rồng còn Attack 1, Attack Alternate, Spell Slam 1, Morph và Morph Alternate; Soul Codex 9 nút ở cả 23 cấp; không trùng lệnh giữa các chiêu của cô; hai dạng rồng cùng chỉ số thuộc tính với dạng elf. Mọi model vẫn xếp đoạn hoạt ảnh theo thời gian; khảo nghiệm 6a/6b/6c nguyên vẹn. Map nặng thêm khoảng 0,8 MB (Great River 29,5 → 30,2 MB).
- **Chưa thử trong game:** model và động tác ném mới; hai bước đổi dạng (đất, bay, hạ cánh, trở lại); bốn chiêu rồng; Soul Codex và nút linh hồn sau khi trở lại dạng elf.

## 2026-12-09

### Sửa: linh hồn của Alexstrasza đánh mà không cử động
- **Nguyên nhân:** 6 model linh hồn (Ragnaros, Neptulon, Lady Deathwhisper, Wrath of Azshara, Al'Akir, Forgeweaver Araz) là file Reforged (MDX 1000), được chuyển về MDX 800 khi dựng map. Danh sách đoạn hoạt ảnh của chúng không xếp theo thời gian: các đoạn Attack nằm sau Stand Channel, mà Stand Channel lại bắt đầu muộn hơn. Trong map, mọi model đang cử động bình thường đều xếp theo thời gian; chỉ 6 model này thì không, và ở cả 6 model các đoạn Attack đều bị xếp sau. Những đoạn bị xếp sau khác (Stand Ready, Spell Throw, Walk của Deathwhisper và Araz, Death / Birth của Ragnaros...) cũng nằm trong diện này.
- `MapGen/mdxdown.py`: hàm mới `sort_sequences()` xếp các đoạn theo thời điểm bắt đầu và chuyển vùng bao (extent) của từng geoset theo đúng đoạn của nó. `downgrade()` gọi hàm này cho mọi model được chuyển đổi. Model vốn đã là MDX 800 (như model Alexstrasza) không đổi.
- `MapGen/heroes12.py`: đòn đánh của Forgeweaver Araz trước đây là **bản sao** của đoạn Spell Slam, chung một khoảng thời gian và không có vùng bao. Nay đoạn Spell Slam được đổi tên thành Attack (`rename_sequence`). Anvil of the Void sẽ dùng một đoạn phép khác của model.
- Naaru (Soul of Life) không đổi: model của nó vốn chỉ có 2 đoạn đứng yên, không có động tác đánh.
- Model Salhadaar cũ (đã bỏ, `heroes9.py`) từng "đứng im" trong game cũng có danh sách đoạn lộn thứ tự như vậy.
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13; trong map chỉ 6 model linh hồn đổi; mọi model trong 13 map đều xếp đoạn hoạt ảnh theo thời gian; mỗi đoạn giữ đúng khoảng thời gian và vùng bao của nó; mô phỏng khung xương cho thấy đoạn Attack vẫn còn nguyên chuyển động; khảo nghiệm 6a, 6b, 6c vẫn nguyên. **Chưa test trong game.**

### Đợt nâng cấp tướng 6c: khảo nghiệm cấp 10 cho Keleseth và Denathrius
Cặp cuối của đợt 6, cũng là trận **có quân** như 6b: tướng và mọi đơn vị của chính người chơi đó đánh được boss (15000 máu), người khác thì không. Luật chung giữ như 6a/6b: báo trước 10 s; boss rút đi nếu tướng chết hoặc ở cách boss hơn 2500 quá 15 s, rồi quay lại sau 120 s; thắng thì nghi lễ 3 s, đổi danh hiệu và nhận món đồ thưởng. Bộ chiêu của hai tướng này nằm ở lớp AIW (`_aiw_src`), nên boss viết trong MapGen như các đợt trước, còn phần thưởng khi thắng sửa trong `gd_code.j` / `dn_code.j`. Lớp AIW đọc cờ thắng `KJ_Won[người chơi]` / `KT_Won[người chơi]` và món đồ thưởng.

#### Keleseth (`H0KL`, bộ chiêu Gul'dan) – Kil'jaeden đòi lại Skull of Gul'dan
- File mới `MapGen/kiljaeden.py` (tiền tố `KJ_`), nối vào qua `heroes5.py`.
- **Boss Kil'jaeden** (`n1J1`, model Kil'jaeden của game ×1,5): 15000 máu, giáp 6, đánh xa 120–150 mỗi 2 s (tầm 550), chạy 290.
- **Shadow Spike** mỗi 8 s: 4 vùng đánh dấu, một dưới chân Keleseth, ba dưới chân lính của chính hắn trong 900 (không đủ lính thì rơi quanh hắn). Sau 1,5 s mỗi vùng gây 260 trong 200.
- **Felguard** mỗi 20 s: một cổng quỷ mở cạnh Kil'jaeden, 3 felguard (`n1J2`, 1000 máu) bước ra, sống 60 s.
- **Sinister Reflection** khi còn 50% máu, một lần: bản sao bóng tối của Keleseth (`n1J3`, 3000 máu, đánh phép tầm 600, sống 90 s). Khi bản sao còn sống, Kil'jaeden chỉ nhận một nửa sát thương.
- **Mưa lửa fel** từ 25%, mỗi 2 s: 2 quả lửa (một vào Keleseth), báo trước 1,2 s, 220 trong 180.
- **Thắng:** thành **Fel Prince** (lửa Doom trên đầu). Skull of Gul'dan lấy tối đa 16 lính (trước 12), quỷ sống 90 s (trước 60 s).
- **Phần thưởng Sigil of Kil'jaeden** (`I1J1`): +50 INT, +1500 máu, +15 giáp. Khi Keleseth cầm: Fel Flame +25% sát thương.

#### Denathrius (`H0DN`) – Castle Nathria: Shade of Kael'thas
- File mới `MapGen/kaelthas.py` (tiền tố `KT_`), nối vào qua `heroes6.py`.
- **Boss Shade of Kael'thas** (`n1T1`, model Kael ×1,5, tô đỏ lửa): 15000 máu, giáp 5, đánh xa 115–145 mỗi 2 s (tầm 600), chạy 300.
- **Flame Strike** mỗi 9 s (mỗi 5 s sau khi trứng nở hoặc vỡ): một vùng dưới chân Denathrius và một dưới chân một lính của hắn, sau 1,5 s gây 300 sát thương lửa trong 250.
- **Al'ar** mỗi 25 s: một con phượng hoàng (`n1T2`, 1200 máu, bay), sống 45 s.
- **Venthyr Rebel** từ 50% máu, mỗi 20 s: 4 quân nổi loạn (`n1T3`, 800 máu), sống 60 s.
- **Tro và trứng** khi còn 25%, một lần: Kael hóa tro (không đánh được) và để lại một **Phoenix Egg** (`n1T4`, 2500 máu; chỉ quân của Denathrius đánh được). Phá trứng trong 15 s thì Kael hiện lại và đứng choáng 4 s; nếu trứng nở, Kael tái sinh, hồi 20% máu tối đa và nổ 400 sát thương trong 600.
- **Thắng:** thành **Lord of Revendreth** (vầng Vampiric Aura). Legion of the Dead: mỗi undead thêm chỉ giảm 5% thay vì 10%, nên trần cộng dồn gấp đôi. Reap dùng được 2 lần mỗi lượt hồi chiêu.
- **Phần thưởng Ember of the Sun King** (`I1U1`): +50 STR, +1500 máu, +15 giáp. Khi Denathrius cầm: mọi xương binh hắn dựng lên (Grave Call, Reap) bốc cháy, gây 20 sát thương lửa mỗi giây cho kẻ địch trong 200.

#### Chung
- `heroes5.py`: nạp `kiljaeden.py` (globals, code, `KJ_Init` sau `KL_Init`). `heroes6.py`: nạp `kaelthas.py` (`KT_Init` sau `NR_Init`). `objects.py` thêm hai món đồ thưởng.
- `_aiw_src/gd_data.py` / `gd_code.j`: Skull of Gul'dan lấy trần lính và thời gian sống của quỷ theo `KJ_Won` (`GD_SkDur`); Fel Flame ×1,25 khi cầm Sigil. Tooltip Fel Flame và Skull ghi thêm phần này.
- `_aiw_src/dn_data.py` / `dn_code.j` / `dn_globals.j`: Legion of the Dead đọc `KT_Won`; trần sát thương của `A0NC` tăng từ 200 lên 400 cấp để phần gấp đôi có tác dụng; Reap hồi chiêu ngay một lần sau mỗi lần dùng thứ nhất (`BlzEndUnitAbilityCooldown`); xương binh cháy (`dnBurn`, `DN2_BurnEach`). Tooltip Legion of the Dead và Reap ghi thêm phần này.
- Sandbox: trang mới "Hero trials 6" với 4 nút (Kil'jaeden comes now, be the Fel Prince now, Kael'thas comes now, be Lord of Revendreth now). Lối vào ở trang 5: "More trials (2 more heroes)...".
- HERO_COMPARE: ghi thử thách ở dòng `H0KL`, `H0DN`; thêm hai khảo nghiệm vào bảng phát triển.
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13; mọi map có đủ hàm, id ability / unit / item mới và thứ tự khởi tạo đúng; số liệu giữa MapGen và lớp AIW khớp nhau; khảo nghiệm 6a và 6b vẫn nguyên; mọi model, hiệu ứng và icon dùng tới đều có trong game. **Chưa test trong game.**

### Đợt nâng cấp tướng 6b: khảo nghiệm cấp 10 cho Yrel và Alexstrasza
Cặp 6b của đợt 6 là hai trận **có quân**: bộ chiêu của hai tướng này dựa vào đồng minh và linh hồn triệu hồi, nên tướng và mọi đơn vị của chính người chơi đó đều gây được sát thương lên boss; người khác thì không. Boss 15000 máu và gọi nhiều quân hơn trận đấu tay đôi. Luật chung giữ như 6a: báo trước 10 s; boss rút đi nếu tướng chết hoặc ở cách boss hơn 2500 quá 15 s, rồi quay lại sau 120 s; thắng thì nghi lễ 3 s, đổi danh hiệu và nhận món đồ thưởng. Bộ chiêu hiện tại giữ nguyên.

#### Yrel (`H0YR`) – Karabor: Ner'zhul
- File mới `MapGen/nerzhul.py` (tiền tố `NR_`, vì `NZ_` đã là của Nazgrim), nối vào qua `heroes6.py`.
- **Boss Ner'zhul** (`n1N1`, model Orc Warlock ×2,2, tô tím): 15000 máu, giáp 5, đánh xa 110–140 mỗi 2 s (tầm 600), chạy 280.
- **Malevolence** mỗi 9 s nếu Yrel trong 750: 1 s vận (3 vòng đánh dấu), rồi hình nón 60° về phía cô: 240 sát thương và Cripple (−40% tốc chạy, −25% tốc đánh, −20% sát thương trong 4 s, tướng 2 s).
- **Ritual of Bones** mỗi 16 s (mỗi 8 s khi boss còn dưới 25% máu): một bức tường xương rộng 1400 mọc lên ở chỗ Ner'zhul trong 1,5 s, rồi tiến 1600 về phía Yrel. Tường có một khe rộng 280 ở chỗ ngẫu nhiên. Mọi đơn vị mặt đất bị tường quét qua chịu 220 sát thương và choáng 1,5 s (tướng 1 s).
- **Shadowmoon Cultist** từ 75% máu, mỗi 20 s: 4 cultist (`n1N2`, 600 máu, đánh phép tầm 500) đến quanh boss, sống 60 s.
- **Omen of Death** từ 50%, mỗi 12 s: đánh dấu dưới chân Yrel, sau 2,5 s nổ 450 trong 300.
- **Thắng:** thành **Lightbound Exarch** (vầng Devotion Aura dưới chân). Astral Sanctuary kéo dài 6 s (trước 4 s) và hồi 30% máu tối đa cho mỗi đồng minh được che. Valor nạp 5 đòn (trước 3) và sát thương thêm ×1,5.
- **Phần thưởng Hammer of the Exarch** (`I1N1`): +50 STR, +1500 máu, +15 giáp. Khi Yrel cầm: chiêu của cô hồi máu và gây sát thương +25%; Bulwark Bond giữ được 2 đồng minh (nối người mới thì người nối trước vẫn giữ; dây đầu đứt thì dây thứ hai thay chỗ).

#### Alexstrasza (`H0AL`) – Grim Batol: Deathwing
- File mới `MapGen/deathwing.py` (tiền tố `DW_`), nối vào qua `heroes12.py`.
- **Boss Deathwing** (`n1K1`, model Black Dragon ×2,6, tô đỏ sẫm, đi bộ): 15000 máu, giáp 6, cận chiến 130–160 mỗi 2 s, chạy 300.
- **Cataclysm** mỗi 10 s: 5 vùng lửa (một dưới chân cô, 4 vùng ngẫu nhiên trong 550 quanh cô), sau 1,5 s mỗi vùng nổ 220 trong 200.
- **Black Whelp** mỗi 20 s: 3 con rồng con (`n1K2`, 450 máu, bay) đến quanh boss, sống 60 s.
- **Elementium Meteor** từ 50% máu, mỗi 15 s: một đường đánh dấu 1,5 s từ Deathwing về phía cô, rồi thiên thạch lăn 1600 theo đường đó. Mọi đơn vị mặt đất trong 170 quanh thiên thạch chịu 400 sát thương và choáng 1 s (tướng 0,5 s).
- Còn 25%, một lần: 2 **Black Drake** (`n1K3`, 1400 máu, bay) đến.
- **Thắng:** thành **Queen of Dragons** (lửa đỏ quanh chân). Soul Bond giữ 4 linh hồn Fire / Water / Life / Death / Shadow thay vì 3. Soul Binder cấp 10 giữ nguyên.
- **Phần thưởng Ruby Heart of the Dragonqueen** (`I1K1`): +50 INT, +1500 máu, +15 giáp. Khi cô cầm: mọi linh hồn của cô (kể cả Al'Akir, Araz và linh hồn của Soul Binder) được +25% máu tối đa và gây +25% sát thương. Linh hồn hiện ra lúc cô đang cầm được tăng trong vòng 1 s.

#### Chung
- `heroes6.py`: nạp `nerzhul.py`. Bulwark Bond viết lại để giữ được dây thứ hai (`YR_Drop`, `YR_Hold`, `YR_Partner2`); Starlight Mending, Blinding Lance và Astral Sanctuary cũng bung ra từ người được nối thứ hai. `YR_Won` đọc cờ thắng (khóa 16 của `H6_HT` trên Yrel), `YR_HealX` tăng phần hồi máu khi cầm Hammer.
- `heroes12.py`: nạp `deathwing.py`. Soul Bond đọc `AX_Queen[người chơi]` để lấy trần 4; lời mô tả Soul Bond ghi thêm "(4 for the Queen of Dragons)".
- Hai boss dùng dummy `h0H0` của `heroes6.py` để gây choáng và Cripple.
- `objects.py` thêm hai món đồ thưởng.
- Sandbox: trang "Hero trials 5" thêm 4 nút (Ner'zhul comes now, be the Lightbound Exarch now, Deathwing comes now, be Queen of Dragons now). Nút vào trang 5 ở trang 4 đổi thành "More trials (4 more heroes)...".
- HERO_COMPARE: ghi thử thách ở dòng `H0YR`, `H0AL`; thêm hai khảo nghiệm vào bảng phát triển.
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13; mọi map có đủ hàm, id ability / unit / item mới và thứ tự khởi tạo đúng (khảo nghiệm 6a vẫn nguyên); mọi model hiệu ứng và icon dùng tới đều có trong game. **Chưa test trong game.**

### Đợt nâng cấp tướng 6a: khảo nghiệm cấp 10 cho Winter Mage và Anayel
Đợt 6 (tùy chọn) thêm khảo nghiệm cho các tướng đã làm lại nhưng chưa có. Theo đề xuất đã duyệt hôm nay: chia 3 cặp, cặp 6a là hai trận **đấu tay đôi**. Chỉ chính tướng gây được sát thương lên boss (người chơi máy: mọi lính của người đó). Boss rút đi nếu tướng chết hoặc ở cách boss hơn 2500 quá 15 s, rồi quay lại sau 120 s. Bộ chiêu hiện tại của hai tướng giữ nguyên; chỉ thêm khảo nghiệm, dạng sau khi thắng và món đồ thưởng. Zovaal bỏ khỏi đợt 6 vì đã có khảo nghiệm Bóng của hắn.

#### Winter Mage (`H0WM`) – Icecrown: Sindragosa
- File mới `MapGen/sindragosa.py` (tiền tố `SG_`), nối vào qua `heroes11.py`.
- **Boss Sindragosa** (`n1G1`, model Frost Wyrm ×1,5, tô xanh nhạt): 10000 máu, giáp 3, đánh 90–110 mỗi 2 s, chạy 270. Đến sau 10 s báo trước.
- **Frost Breath** mỗi 8 s nếu cô trong 700: 1 s vận (3 vòng đánh dấu), rồi hình nón 60° dài 700: 250 sát thương và làm chậm.
- **Ice Tomb** từ 75% máu, mỗi 15 s: cô bị đóng băng 2 s (đứng yên, không nhận sát thương). Phá khối băng (`n1G2`, 400 máu) thì thoát sớm.
- **Bay lên** khi còn 50%, một lần: 15 s Sindragosa không bị chạm tới, cứ 2 s thả một quả bom băng lên chỗ cô (báo trước 1,5 s, 300 trong 250, làm chậm).
- **Blistering Cold** từ 25%, mỗi 20 s: Sindragosa đứng lại, báo trước 3 s, rồi 600 sát thương trong 600 quanh nó.
- **Thắng:** thành **Archmage of Eternal Winter** (tô xanh, vầng Brilliance). Eternal Winter đổi sang `A1WB`: −45% tốc chạy, −30% tốc đánh trong 700; kẻ địch đứng trong vùng 3 s bị đóng băng 1 s (tướng 0,5 s, `A1WC`).
- **Phần thưởng Frozen Heart of Sindragosa** (`I1G1`): +50 INT, +1500 máu, +15 giáp. Khi Winter Mage cầm: +4 mana/s, chiêu +25%, Freezing Field trói 2,5 s (trước 1,5 s).

#### Anayel (`H0BM`) – The Watchers: Maiev Shadowsong
- File mới `MapGen/maiev.py` (tiền tố `MV_`), nối vào qua `heroes3.py`.
- **Boss Maiev Shadowsong** (`n1V1`, model Maiev ×1,3): 10000 máu, giáp 6, đánh 75–95 mỗi 1,5 s, chạy 320. Maiev không chết: đòn đáng lẽ giết bà làm bà chịu thua.
- **Fan of Knives** mỗi 7 s: 180 cho kẻ địch trong 400 quanh bà.
- **Shadow Strike** từ 75% máu, mỗi 12 s: Maiev chớp ra sau lưng Anayel, 150 sát thương và độc 25/s trong 8 s.
- Còn 50%: 3 **Watcher** (`n1V2`, 900 máu) đến. Còn 25%: **Spirit of Vengeance** (`n1V3`, 1600 máu, đánh xa) hiện ra, Maiev đánh nhanh ×1,3, mạnh ×1,2 và cứ 10 s nhảy qua Anayel (200 trong 250 chỗ đáp, choáng 1 s). Lính sống 90 s, ai cũng giết được.
- **Thắng:** thành **Anayel, Blade of Elune** (tô bạc, ánh trăng trên hai tay). Weapon Master đổi sang `A0B7`: Mastery tối đa 30 (trước 20; Lunar Edge vẫn từ 20), Moonblade Storm kéo dài 12 s (trước 8 s).
- **Phần thưởng Umbra Crescent** (`I1V1`): +50 AGI, +1500 máu, +15 giáp, +30% tốc đánh, hút máu 15%, +60 tốc chạy. Khi Anayel cầm: Slash Strike +25% và hai nhát chém vọng sang 2 kẻ địch gần mục tiêu nhất (trong 500).

#### Chung
- `heroes11.py`: nạp `sindragosa.py`, thêm `A1WB`; Freezing Field đọc thời gian trói theo món đồ thưởng.
- `heroes3.py`: nạp `maiev.py`, thêm `A0B7`; trần Mastery thành hàm `BM_Max`; Slash Strike thêm phần món đồ thưởng (`BM_Echo`).
- `objects.py` thêm hai món đồ thưởng.
- Sandbox: trang mới "Hero trials 5" với 4 nút (Sindragosa comes now, be the Archmage now, Maiev comes now, be the Blade of Elune now). Trang "Hero trials" đã đủ 10 nút nên lối vào trang 5 nằm ở trang 4.
- HERO_COMPARE: ghi thử thách ở dòng `H0WM`, `H0BM`; thêm hai khảo nghiệm vào bảng phát triển; Winter Mage ra khỏi nhóm "ít đường phát triển".
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13; mọi map có đủ hàm, id ability / unit / item mới và thứ tự khởi tạo đúng; mọi model hiệu ứng và icon dùng tới đều có trong game. **Chưa test trong game.**

### Đợt nâng cấp tướng 5: Mor'Ladim và Deathrose thành tướng solo, có khảo nghiệm cấp 10
Theo đề xuất đã duyệt ngày 12-08, cùng khung solo với Gathios / Jan-xi: không aura, không buff quân. Chỉ chính tướng gây được sát thương lên boss (người chơi máy: mọi lính của người đó). Boss rút đi nếu tướng chết hoặc ở xa hơn 2500 quá 15 s, rồi quay lại sau 120 s. Thắng thì có danh hiệu, nội tại mạnh hơn và một món đồ ngang Font of Power. Code mới ở `MapGen/morladim.py` (thay phần Mor'Ladim trong `heroes8.py`) và `MapGen/deathrose.py` (viết lại).

#### Mor'Ladim (`H0MO`)
- **Bỏ bộ chiêu cũ** của lớp AI Commander: Soul Rend hồi 80/160/240 máu, Iron Plating (aura giáp), Bloodbound Aura (aura hút máu + hồi máu khi dưới nửa máu), Undying (hồi sinh, 180 s), +2 STR mỗi lần chết, hồi sinh nửa giá. `cm_layer` không còn sửa Mor'Ladim.
- **Thân hình:** STR 27 / AGI 14 / INT 16, tăng +3,0 / +1,5 / +1,7 mỗi cấp, giáp 4, +4 sát thương gốc. Tên đơn vị "Knight of Duskwood" (trước là "The Immortal Knight").
- **Nội tại Unresting** (`A0O5`): đòn đáng lẽ giết hắn chỉ làm hắn gục 3 s (không bị chạm tới), rồi hắn đứng dậy với 50% máu và +2 STR vĩnh viễn (tối đa +30). Hồi 120 s.
- **Nội tại Grave Hunger** (`A0O6`): hút 15% sát thương đòn đánh thành máu.
- **Q Soul Rend** (một kẻ địch, tầm 600): 250/400/550 + 1,5×STR, hồi cho hắn 50% số sát thương gây ra. Hồi 9 s, 90/100/110 mana.
- **W Curse of Duskwood:** 150/250/350 + 1×STR cho kẻ địch trong 500 và nguyền 6 s: kẻ bị nguyền gây ít hơn 30% sát thương. Hồi 14 s, 100/110/120 mana.
- **E Bone Armor** (bị động): +4/6/8 giáp (`A0O8`); cứ 15 s xương khép thành lá chắn đỡ 150/250/350 + 1×STR sát thương.
- **R No Rest for the Wicked:** 12 s không thể chết, đòn đánh lan 50% trong 250 và hút thêm 25%. Khi hết nổ 800 + 4×STR trong 450. Hồi 90 s, 150 mana.
- **Khảo nghiệm cấp 10 – Night Watch:** báo trước 10 s.
  - Đợt 1: 4 Night Watch Guard (`n1O2`, 1100 máu). Đợt 2: 3 Guard + 2 Night Watch Marksman (`n1O3`, 700 máu, bắn 550). Mỗi đợt đến sau 20 s, hoặc 6 s sau khi đợt trước chết hết.
  - Sau đó **Althea Ebonlocke** (`n1O1`, model Captain ×1,45, 9000 máu, giáp 6, đánh 80–100).
  - Holy Water mỗi 9 s: đánh dấu chỗ hắn, 1,2 s sau gây 250 trong 250; trúng hắn thì 8 s Unresting không có tác dụng.
  - Shield Slam mỗi 8 s: 180 cho kẻ địch trong 300, choáng 1,5 s. Cứ 20 s gọi thêm 2 Guard. Lính sống 90 s.
  - Còn 50% máu: Althea báo thù, đánh nhanh ×1,3, mạnh ×1,2, Holy Water mỗi 6 s.
  - Thắng: Sarah Ladimore (`n1O4`) hiện ra đặt chiếc nhẫn, hắn thành **Morgan Ladimore, the Forgiven Knight**: tô sáng, Unresting hồi 60 s (`A0O7`), mỗi lần đứng dậy nổ ánh sáng 200 + 1×STR trong 400.
  - Phần thưởng **Sarah's Ring** (`I1O1`): +50 STR, +1500 máu, +15 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%, đứng dậy với 75% máu.
- **AI:** Q `deathcoil` nhắm kẻ địch (600). W `howlofterror` và R `avatar` dùng khi địch trong 500. E bị động.

#### Deathrose (`H0DR` Thorn / `H0DS` Bloom)
- **Giữ cách đổi thế** đã chạy từ 11-20 (D, không giới hạn thời gian, hồi 5 s; chiêu Bloom theo cấp chiêu Thorn cùng nút). **Bỏ bộ chiêu cũ** dùng số của game (Entangling Roots, Critical Strike, Thorns Aura, Avatar / Shadow Strike, Acid Bomb, Trueshot Aura, Starfall). Không còn aura cho quân.
- **Thân hình:** STR 25 / AGI 16 / INT 25, tăng +2,8 / +1,6 / +2,8 mỗi cấp, giáp 4, +3 sát thương gốc. Trước đây 18/18/18 +2,0, giáp 1.
- **Nội tại Cursed Bloom** (`A0R9`): khi đang giao chiến, cứ 3 s mọc 1 cánh hoa, tối đa 10; ngoài giao chiến rụng 1 cánh mỗi giây.
  - Thorn: mỗi cánh giảm 3% sát thương nhận. Bloom: mỗi cánh +4% sát thương phép.
  - Mỗi lần đổi thế, mọi cánh nổ: 40 + 0,4× chỉ số chính của thế vừa rời, mỗi cánh, cho kẻ địch trong 400.
- **Thế Thorn (cận chiến, chiêu học):**
  - **Q Thorn Grasp** (nhắm điểm, tầm 700): 250/400/550 + 1,5×STR cho kẻ địch trong 250, trói 1,5/2/2,5 s. Hồi 10 s, 90/100/110 mana.
  - **W Death's Thorn** (bị động): cứ đòn thứ 3 gây chảy máu 90/150/210 + 0,8×STR trong 3 s; bà hồi 50% số đó.
  - **E Bramble Hide** (bị động, chỉ cho bản thân): +4/6/8 giáp; kẻ đánh cận chiến nhận lại 30/40/50% sát thương gây cho bà.
  - **R Rose Ascendant:** gai nổ 400 + 2×STR trong 400, rồi 15 s +1000 máu, +15 giáp, to hơn, đòn đánh lan 50% trong 250. Không đổi thế được khi đang dùng. Hồi 100 s, 150 mana.
- **Thế Bloom (đánh xa 600):**
  - **Q Venom Barb** (một kẻ địch, tầm 650): 250/400/550 + 1,5×INT khi gai trúng, rồi độc 60/100/140 + 0,4×INT trong 4 s. Hồi 8 s, 85/95/105 mana.
  - **W Spore Bomb** (nhắm điểm, tầm 800): 250/400/550 + 1,5×INT trong 250; kẻ trúng nhận thêm 20% sát thương từ bà trong 8 s. Hồi 12 s, 100/110/120 mana.
  - **E Pollen Veil** (bị động, chỉ cho bản thân): +15/20/25% tốc đánh, đòn đánh lan 40% trong 200.
  - **R Petal Storm:** 10 s, mỗi 0,5 s tối đa 3 kẻ địch trong 700 nhận 80 + 0,4×INT. Hồi 100 s, 175 mana.
- **Khảo nghiệm cấp 10 – Heart of Felwood:** báo trước 10 s, rồi **Tichondrius** (`n1F1`, model Tichondrius ×1,6, 10000 máu, giáp 6, đánh 80–100) hiện trước mặt bà.
  - Carrion Swarm mỗi 8 s: đánh dấu một đường dài 800, rộng 200 về phía bà, 0,6 s sau gây 220. Sleep mỗi 15 s.
  - Còn 75% máu: 2 Corrupted Treant (`n1F2`, 1400 máu) và 2 Felwood Satyr (`n1F3`, 900 máu) thức dậy, rồi cứ 25 s thêm 1 + 1. Lính sống 60 s.
  - Còn 50%: lửa fel mở dưới chân bà mỗi 7 s (đánh dấu 1,5 s, cháy 6 s, 45 mỗi 0,5 s trong 250).
  - Còn 25%: 2 Infernal rơi xuống hai bên bà (200 trong 250 khi chạm đất).
  - Thắng: nghi lễ 3 s, rồi thành **Deathrose, Heart of Felwood**: tối đa 15 cánh hoa (`A0RK`), lửa xanh ở hai tay.
  - Phần thưởng **Heart of Felwood** (`I1F1`): +40 STR, +40 INT, +1200 máu, +12 giáp, +30% tốc đánh, hút máu 15%, +50 tốc chạy, chiêu +25%, cánh hoa nổ gấp đôi.
  - Lore Deathrose (bông hồng mọc từ đất nhiễm fel của Felwood) và mọi lời thoại là của riêng map.
- AI không thuê Deathrose nên không có dòng AI.

#### Chung
- `cm_layer` (map): bỏ 3 đoạn sửa script của Mor'Ladim, 5 biến `mo*`, khối gọi `MO_RegisterNew` khi thuê, nhánh hồi sinh nửa giá trong `CH_ReviveCost`, và các bản ghi `H0MO`, `A0O1`–`A0O4`. Còn 18 đoạn sửa. Sandbox: bỏ cả 4 đoạn, chỉ còn bản ghi object.
- `build_sandbox.py`: lớp cm_layer giờ luôn được áp (không còn dấu hiệu script để nhận ra, và áp lại bản ghi object không đổi gì).
- `_aiw_src/patch_map.py`: thêm `patch_morladim`, thay dòng AI 90–93.
- `ss_data.py`: thêm `A0O`, `A0R` vào danh sách bỏ qua (hai tướng tự tính chiêu theo chỉ số trong JASS).
- `objects.py` thêm hai món đồ thưởng.
- Sandbox: trang "Hero trials 4" thêm 4 nút: the Night Watch comes now, be Morgan Ladimore now, Tichondrius comes now, be the Heart of Felwood now. Nút dẫn sang trang đổi thành "More trials (Gathios to Deathrose)...".
- HERO_COMPARE: cập nhật dòng `H0MO`, `H0DR`, `H0DS`; Deathrose (Thorn) vào hạng 10 (tích 564). Thêm hai khảo nghiệm và cánh hoa vào bảng phát triển.
- Kiểm tra offline: sandbox và 12 map dựng lại; jasscheck 0 lỗi, pjass 13/13, mọi tooltip có chiêu tăng theo chỉ số có đúng một dòng Grows with; mọi model hiệu ứng và icon dùng tới đều có trong game. **Chưa test trong game.**

### Đợt nâng cấp tướng 4: Gathios và Jan-xi thành tướng solo, có khảo nghiệm cấp 10
Theo đề xuất đã duyệt ngày 12-08. Hai tướng dựng theo khung solo của Ragnok / Ysera: không aura, không buff quân. Chỉ chính tướng gây được sát thương lên boss (người chơi máy: mọi lính của người đó). Thua nếu tướng chết hoặc ở xa boss hơn 2500 quá 15 s; boss quay lại sau 120 s. Thắng thì có danh hiệu, bộ chiêu mạnh hơn và một món đồ ngang Font of Power. Code mới ở `MapGen/gathios.py` và `MapGen/janxi.py`; `heroes7.py` và `heroes6.py` chỉ còn giữ model và nút ở Hall of Legends II của hai tướng.

#### Gathios the Shatterer (`H0GA`)
- **Bỏ bộ chiêu cũ** (Storm Bolt với số của game, Consecration thường, Retribution Aura cho cả quân, cú nhảy dựng trên Carrion Swarm).
- **Thân hình:** STR 27 / AGI 15 / INT 18, tăng +3,0 / +1,6 / +2,0 mỗi cấp, giáp 5, +4 sát thương gốc. Trước đây 24/13/16, giáp 2.
- **Nội tại Seal of Command** (`A0C6`): cứ đòn đánh thứ 3 nổ Ánh Sáng: 60 + 0,8×STR cho mục tiêu và mọi kẻ địch trong 200.
- **Nội tại Stolen Light** (`A0C7`): mỗi lần dùng Q, W hoặc R được 1 Light, tối đa 5. Tất cả mất sau 20 s không thêm Light. Mỗi Light: +5% sát thương (đòn đánh và chiêu) và hút 5% sát thương đòn đánh thành máu.
- **Q Hammer of Justice** (Storm Bolt thật, một kẻ địch, tầm 650): khi búa trúng gây 250/400/550 + 1,5×STR, choáng 1,5/2/2,5 s. Hồi 9 s, 90/100/110 mana.
- **W Consecration:** đất thánh 8 s dưới chân, mỗi 0,5 s gây 20/30/40 + 0,2×STR cho kẻ địch trong 300 (tổng 320/480/640 + 3,2×STR). Khi đứng trên Consecration của mình ông có +5 giáp (`A0C9`). Hồi 14 s, 100/110/120 mana.
- **E Blessing of Protection** (bị động): nhận ít hơn 15/25/35% sát thương phép. Khi một đòn đánh sắp làm máu xuống dưới 30%, đòn đánh không làm ông mất máu trong 3 s (hồi 40 s).
- **R Shattering Leap** (nhắm điểm, tầm 800): nhảy tới, giữ anim Attack Slam 2 / Spell Slam 2 như cũ. Gây 800 + 4×STR cho kẻ địch trong 350, choáng 2 s, để lại một Consecration theo cấp W (ít nhất cấp 1). Hồi 75 s, 150 mana.
- **Khảo nghiệm cấp 10 – Sunwell:** M'uru (`n1C1`, model Naaru trắng mới nhập, 10000 máu, giáp 6, đánh xa 600) hiện 500 trước mặt ông và đứng yên.
  - Negative Energy mỗi 6 s: tia nhảy từ Gathios sang tối đa 4 kẻ địch, mỗi lần 150.
  - Darkness mỗi 12 s: đánh dấu chỗ Gathios, 1,5 s sau thành vùng tối 6 s, 40 mỗi 0,5 s trong 250.
  - Từ giây thứ 10, cứ 25 s gọi 2 Voidwalker, sống 60 s.
  - Còn 50% máu: M'uru sụp thành **Entropius**. Nó tô tím, to ×1,25, đánh mạnh và nhanh ×1,3, bắt đầu di chuyển, và gọi Greater Voidwalker.
  - Black Hole của Entropius mỗi 10 s: đánh dấu chỗ Gathios, 1,5 s sau mở hố 6 s, hút mọi kẻ địch trong 500 về tâm (180/s), 50 mỗi 0,5 s trong 200.
  - Thắng: nghi lễ 3 s, rồi thành **Gathios, Light of M'uru**: Seal of Command mỗi đòn thứ 2.
  - Phần thưởng **Light of M'uru** (`I1C1`): +50 STR, +1500 máu, +15 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%. Hammer of Justice nảy thêm sang 2 kẻ địch trong 500 (cùng sát thương, choáng 1 s).
- **AI:** Q `thunderbolt` nhắm kẻ địch (650), W `thunderclap` khi địch gần (300), E bị động, R `shockwave` nhắm điểm (800).

#### Jan-xi (`H0JX`)
- **Bỏ cả hai bộ chiêu cũ:** bộ của MapGen (Titan Strike, Stomp, Mogu Might, Devastating Arc) và bộ "bulwark" của lớp AI Commander (Titan Hide, Mogu Retribution, Stone Stance, Colossus). `cm_layer` không còn sửa Jan-xi.
- **Thân hình giữ nguyên:** STR 36 +4,0, AGI 10 +1,2, INT 14 +1,4, giáp 5, máu gốc 400.
- **Nội tại Titan Construct** (`A0W6`): đòn đánh vào ông giảm 20%. Cứ đòn thứ 4 là Titan Strike (anim Gaint Strike): 50 + 1×STR cho kẻ địch trong 250 quanh mục tiêu, giáp −5 trong 6 s (`A0W7`).
- **Q Devastating Combo** (một kẻ địch, tầm 250, giữ chiêu 2,9 s): ba nhát chém trước → trái → phải bằng anim Devastating Front / Left / Right, chạy nhanh ×1,5. Mỗi nhát gây 120/190/260 + 0,6×STR cho kẻ địch trong hình quạt 120°, bán kính 400, giáp −5 trong 6 s. Di chuyển thì ngắt combo. Hồi 10 s, 90/100/110 mana.
- **W Stomp:** 160/260/360 + 1×STR cho kẻ địch trong 350, choáng 1,25/1,5/1,75 s. Hồi 10 s, 80/90/100 mana.
- **E Magnetic Armor:** kẻ địch trong 500 bị từ hóa 6/7/8 s. Đứa nào đi xa hơn 400 thì bị kéo về (500/s). Ông nhận ít hơn 20/30/40% sát thương từ chúng. Hồi 16/14/12 s, 75 mana.
- **R Titan Gas:** khí cháy 12 s quanh ông, mỗi giây 100 + 0,5×STR cho kẻ địch trong 800. Trong lúc đó ông gây thêm 50% sát thương và đánh nhanh hơn 30% (`A0W8`). Hồi 90 s, 175 mana.
- **Khảo nghiệm cấp 10 – Mogu'shan Vaults:** Qin-xi (`n1W1`, chính model Jan-xi tô xanh, ×1,4, 10000 máu, giáp 8, đánh 100–120).
  - Combo mỗi 10 s: Qin-xi đứng lại và đánh dấu 3 cung (đỏ phía trước, cam bên trái, vàng bên phải). Ba cung chém lần lượt ở 1,2 / 2,0 / 2,8 s, mỗi cung 280 trong 450. Chỉ phía sau nó là an toàn.
  - Từ giây thứ 8, cứ 20 s (nửa sau 15 s) một golem thức dậy, lần lượt:
    - Golem of Rage (`n1W2`): nhanh và mạnh.
    - Golem of Strength (`n1W3`): 2500 máu.
    - Golem of Courage (`n1W4`): khi nó còn đứng, Qin-xi nhận ít hơn 50% sát thương.
    - Golem sống 60 s.
  - Còn 50% máu: Titan Gas phủ cả khu (40 mỗi giây trong 1200), Qin-xi đánh nhanh ×1,3.
  - Thắng: nghi lễ 3 s, rồi thành **Jan-xi, Will of the Emperor**: Devastating Combo thêm nhát xoay thứ 4 quanh mình.
  - Phần thưởng **Core of the Emperor's Will** (`I1W1`): +50 STR, +2000 máu, +20 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy, chiêu +25%.
  - Mối kình địch giữa hai cỗ máy là cách kể riêng của map.
- **AI:** Q `shadowstrike` nhắm kẻ địch (250). W `stomp` (350), E `roar` (450) và R `avatar` (700) dùng khi địch ở gần.

#### Chung
- `cm_layer` (map và sandbox): bỏ 9 đoạn sửa script của Jan-xi, các biến `jx*`, dòng gọi `JX_RegisterNew` khi thuê, và các bản ghi `H0JX`, `A0W1`–`A0W4`, `A0WA`–`A0WC`.
- `build_sandbox.py` nhận ra lớp cm_layer bằng `MO_RegisterNew` (của Mor'Ladim) thay cho `JX_Init`. `patch_denathrius` gắn `DN2_Init` ngay sau dòng tạo hashtable của `H6_Init`.
- `_aiw_src/patch_map.py`: thêm `patch_gathios_janxi`, thay dòng AI 80–83 của Gathios và 70–73 của Jan-xi.
- `ss_data.py`: thêm `A0T`, `A0C`, `A0W` vào danh sách bỏ qua, vì chiêu của ba tướng này tự tính theo STR trong JASS. Việc này cũng sửa lỗi Soul Swarm của Drakuru có hai dòng "Grows with Strength" trong tooltip.
- `objects.py` thêm hai món đồ thưởng.
- Sandbox: trang mới "Hero trials 4" có 4 nút: M'uru comes now, become the Light of M'uru now, Qin-xi comes now, be the Will of the Emperor now. Trang khảo nghiệm đầu có thêm nút "More trials (Gathios, Jan-xi)...".
- Model M'uru: Naaru (White) của Zenonoth, Blizzard Entertainment, trong `E:\War3\Model\Golem\Naaru COLOR VARIATIONS`. Nhập kèm 6 texture ở gốc map. Model chỉ có anim Stand nên M'uru đánh mà không có động tác, và biến mất khi chết.
- Lời thoại của M'uru, Qin-xi, Gathios và Jan-xi đều tự viết.
- HERO_COMPARE: cập nhật dòng `H0GA` (hạng 6, tích 628) và `H0JX`. Thêm hai khảo nghiệm và cộng dồn Light vào bảng phát triển.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13; cả 12 map có `GA_Init` / `JN_Init` / `DN2_Init`, đủ file model và dòng AI mới, không còn mã Jan-xi cũ. **Chưa thử trong game.**

### Đợt nâng cấp tướng 3: Magni và Drakuru thành tướng chủng tộc, có khảo nghiệm cấp 10
Theo đề xuất đã duyệt ngày 12-08. Người chơi đã đồng ý một chủng tộc có thể có hai tướng chủng tộc: Magni đứng cạnh Varian (Human), Drakuru cạnh Nazgrim (Orc). Mỗi người chỉ buff nhánh quân của mình nên không trùng. Hai tướng dựng theo khung của Lich King / Nazgrim: 7 bậc khảo nghiệm theo food như Thrall, quân được đánh boss, rơi đồ theo bậc, thắng thì biến hình vĩnh viễn. Code mới ở `MapGen/magni.py` và `MapGen/drakuru.py`; `ddheroes.py` chỉ còn chuyển tiếp sang `magni.py` (không đọc gói DD Universal Pack cho Magni nữa), `heroes3.py` nối Drakuru vào và chỉ còn giữ Anayel.

#### Magni Bronzebeard (`H0MG`, sau khảo nghiệm `H0MH`)
- **Bỏ bộ 4 chiêu của DD Universal Pack** (Instinct Flash, Nature Blessing, Algid Aura, Electrolix Zap).
- **Thân hình:** STR 27 / AGI 14 / INT 16, tăng +3,2 / +1,5 / +1,8 mỗi cấp, giáp 5, +4 sát thương gốc, cận chiến. Trước đây 24/12/16, giáp 1.
- **Nội tại Stoneform** (`A0M5`): khi một đòn sắp làm máu xuống dưới 30%, ông hóa đá 3 s: nhận ít hơn 80% sát thương và hồi 20% máu tối đa. Hồi 60 s.
- **Nội tại Bronzebeard Clan** (`A0M6`): khi ông còn sống, lính người lùn của chính người chơi trên cả map (Rifleman, Mortar Team, Flying Machine, Gryphon Rider, Siege Engine) được +3 giáp (`A0MC`) và +20% sát thương. Varian buff mọi lính quanh mình; Magni chỉ buff người lùn.
- **Q Storm Hammer** (một kẻ địch, tầm 700): ném búa (Storm Bolt thật, đạn là búa của model Magni). 150/250/350 + 1×STR, choáng 1/1,5/2 s; kẻ địch trong 250 quanh mục tiêu nhận 50%. Hồi 9 s, 90/100/110 mana.
- **W Earthshatter:** đập đất, 150/250/350 + 1×STR cho kẻ địch trong 400, đẩy lùi 250 và làm chậm 50% trong 3 s (`A0MB`). Hồi 12 s, 100/110/120 mana.
- **E Ironforge Rally:** Magni và lính người lùn trong 900 được +4/6/8 giáp (`A0MD`, Inner Fire) và +20/30/40% tốc đánh (`A0ME`, Bloodlust) trong 8 s. Hồi 25 s, 75/85/95 mana.
- **R Avatar of the Mountain:**
  - Dậm đất: 400 + 2×STR cho kẻ địch trong 700, choáng 1,5 s (hero 1 s).
  - Trong 15 s: +1000 máu tối đa, nhận ít hơn 30% sát thương, đòn đánh lan 50% trong 250, to ra ×1,4.
  - Lính người lùn trong 1200 gây thêm 50% sát thương trong 15 s.
  - Hồi 120 s, 200 mana.
- **Khảo nghiệm cấp 10 – Blackrock Depths:** Hoàng đế Dagran Thaurissan (`n1M1`, model Mountain King tô đen-đỏ) hiện 450 trước mặt ông, 7 bậc theo food như Thrall (2000–10000 máu, giáp 3–38).
  - Hand of Thaurissan mỗi 8 s: đánh dấu chỗ Magni, 1,5 s sau gây 100…600 trong 250 và choáng 1 s.
  - Avatar of Flame từ bậc III, mỗi 12 s: vòng lửa 450 quanh Dagran, 1,2 s sau gây 120…450.
  - Còn 50% máu: nổi giận, đánh nhanh ×1,3, mạnh ×1,25.
  - Quân đi kèm: 2 Dark Iron Rifleman (`n1M2`) và 1 Dark Iron Guard (`n1M3`) từ bậc II; 2 Molten Spawn (`n1M4`) từ bậc V, thêm 2 khi Dagran còn nửa máu; bậc VII thì lúc đó Ragnaros (`n1M5`, model Firelord, 5000 máu) trồi lên.
  - Magni chết thì Dagran rút; ông sống lại thì Dagran quay lại.
  - Rơi đồ theo bậc:
    - Bronzebeard Seal I–VI (`I1M1`–`I1M6`): +0,05…0,30 STR mỗi food; lính người lùn +10…35% sát thương.
    - Bậc VII: **Ironfoe** (`I1M7`): +0,5 cả 3 chỉ số mỗi food; lính người lùn +50%; người cầm có 10% mỗi đòn đánh trúng ba lần cùng lúc.
  - Thắng: nghi lễ 3 s, rồi biến thành **Magni, the Diamond King** (`H0MH`, cùng model tô màu kim cương). Stoneform thành Diamond Skin: giảm 90%, hồi 30 s. Lính người lùn được +5 giáp và +25% sát thương.
- **AI:** Q `thunderbolt` nhắm kẻ địch, W `thunderclap` khi địch gần (400), E `roar` khi thấy địch, R `avatar` khi địch gần. Dạng Diamond King dùng chung hàng AI.

#### Drakuru (`H0DK`, sau khảo nghiệm `H0DL`)
- **Bỏ bộ chiêu cũ** (Soul Swarm 75–200, Horn of Zul'Drak, Soul Hunger, Drakkari Uprising).
- **Thân hình:** STR 27 / AGI 14 / INT 18, tăng +3,2 / +1,5 / +2,0 mỗi cấp, giáp 4, +4 sát thương gốc, tốc chạy 300, cận chiến. Trước đây 25/12/15, giáp 1.
- **Nội tại Soul Hoarder** (`A0T5`): kẻ địch chết trong 900 quanh hắn, hoặc lính troll của chính người chơi chết ở bất kỳ đâu, cho hắn 1 hồn (tối đa 20). Mỗi hồn: +1 sát thương gốc và +2% sát thương phép. Mỗi lần được hồn, số hồn hiện lên đầu hắn (chỉ chủ thấy).
- **Nội tại Drakkari Voodoo** (`A0T6`): khi hắn còn sống, lính troll của chính người chơi (Headhunter, Berserker, Witch Doctor, Batrider) được +20% tốc đánh (`A0TD`) và +40 tốc chạy (`A0TE`). Khi máu dưới 50% thì hồi 2% máu tối đa mỗi giây. Nazgrim cho Rage mọi lính orc; Drakuru chỉ buff troll.
- **Q Soul Swarm** (nhắm điểm): sóng hồn troll dài 900 (Carrion Swarm, đạn là hồn troll). 150/250/350 + 1×STR, làm chậm 30% trong 3 s (`A0TA`). Mỗi kẻ địch trúng cho 1 hồn. Hồi 9 s, 90/100/110 mana.
- **W Drakuru's Elixir:** hắn và lính troll trong 800 hồi 150/250/350 + 1×STR máu và được +25/35/45% tốc đánh trong 10 s (`A0TC`). Hồi 18 s, 100/110/120 mana.
- **E Blood of the Loa** (bị động): đòn đánh +10/20/30 + 0,3×STR sát thương, hút 10/15/20% thành máu. Cứ 5 đòn thì hóa ếch mục tiêu 1,5 s (`A0TB`).
- **R Scourge of Zul'Drak:**
  - Xả hết hồn: 400 + 2×STR + 20 mỗi hồn cho kẻ địch trong 700 (cộng cả % phép của hồn).
  - Dựng 4 lính Drakkari Scourge Troll (`n1D3`), thêm 1 cho mỗi 4 hồn, tồn tại 40 s.
  - Lính troll trong 1200 được +40% tốc đánh trong 12 s.
  - Số hồn về 0. Hồi 120 s, 200 mana.
- **Khảo nghiệm cấp 10 – Altar of Rhunok:** Rhunok, loa gấu cuối cùng (`n1D1`, model Polar Bear ×2,3), hiện trước mặt hắn, 7 bậc theo food.
  - Maul mỗi 6 s khi ở gần: đánh dấu chỗ Drakuru, 0,8 s sau gây 120…650 trong 200 và choáng 1 s.
  - Frozen Roar mỗi 10 s: 80…480 cho kẻ địch trong 500 quanh Rhunok, làm chậm 40% đi và 20% đánh trong 3 s.
  - Ice Charge từ bậc III, mỗi 14 s: đánh dấu chỗ Drakuru, 1,2 s sau Rhunok nhảy tới, gây 150…550 trong 250 và choáng.
  - Còn 50% máu: nổi giận, đánh nhanh ×1,3, mạnh ×1,25.
  - Quân đi kèm: 2 Ice Troll và 1 Ice Troll High Priest từ bậc II; 2 Spirit Bear (`n1D2`) từ bậc V, thêm 2 khi Rhunok còn nửa máu (bậc VII thêm 3).
  - Rơi đồ theo bậc:
    - Vial of Loa Blood I–VI (`I1D1`–`I1D6`): +0,05…0,30 STR mỗi food; lính troll +10…35% sát thương.
    - Bậc VII: **Heart of Rhunok** (`I1D7`): +0,5 cả 3 chỉ số mỗi food; lính troll +50% sát thương và hút máu 15%.
  - Thắng: nghi lễ 3 s, rồi biến thành **Overlord Drakuru** (`H0DL`), đổi sang model `Drakuru_TrollSouls` có hồn troll bay quanh (cùng bộ tải). Giữ tối đa 30 hồn; lính troll dưới nửa máu hồi 3% mỗi giây.
- **AI:** Q `carrionswarm` nhắm kẻ địch (tầm 900), W `battleroar` khi thấy địch, E bị động, R `stomp` khi địch gần. Dạng Overlord dùng chung hàng AI.

#### Chung
- `_aiw_src/patch_map.py`: thêm `patch_magni_drakuru` (thay dòng AI 10–13 của Magni và 15–18 của Drakuru), `CH_Idx` ánh xạ `H0MH` → `H0MG` và `H0DL` → `H0DK`.
- `objects.py` thêm đồ rơi của hai khảo nghiệm. `heroes3.py` lấy model, chiêu và unit của Drakuru từ `drakuru.py`.
- Sandbox: trang "Hero trials 3" thêm 4 nút: Dagran comes now, become the Diamond King now, Rhunok comes now, become the Overlord now. Nút sang trang này đổi tên thành "More trials (Lich King to Drakuru)...".
- `sizes.py`: `H0MH` lớp người lùn, `H0DL` lớp large như dạng gốc. Vì `sizes.py` tự đặt scale cho mọi hero, Diamond King không to hơn Magni thường. Khi Avatar hết, Magni trở về đúng scale `sizes.py` đặt (đọc bằng `BlzGetUnitRealField`).
- Lời thoại của Dagran, Rhunok, Magni và Drakuru đều tự viết.
- HERO_COMPARE: cập nhật dòng `H0MG` và `H0DK`, bảng xếp hạng (Drakuru hạng 6, tích 597; Magni hạng 8, tích 568), thêm hai khảo nghiệm và cộng dồn hồn vào bảng phát triển.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

### Đợt nâng cấp tướng 2: Lich King và Elune thành tướng chủng tộc, có khảo nghiệm cấp 10
Người chơi đồng ý: một chủng tộc có thể có hai tướng chủng tộc, và chiêu R của Elune được đổi giờ trong ngày của cả map. Hai tướng dựng theo khung của Nazgrim: 7 bậc khảo nghiệm theo food như Thrall, rơi đồ theo bậc, thắng thì biến hình vĩnh viễn. Code ở `MapGen/lichking.py` (viết lại toàn bộ) và `MapGen/elune.py` (mới). `heroes4.py` chỉ còn giữ model và nút Hall của Elune, và nối module vào.

#### Lich King (`H0LK`, sau khảo nghiệm `H0LJ`)
- **Bỏ bộ "Lich King Spellpack v1.03" của Maker** (trigger GUI chép từ map mẫu) và việc đóng băng mặt đất (`prepare_terrain` giờ không làm gì). Mọi thứ viết lại bằng JASS trong `lichking.py`; gốc unit đổi sang `Uear`.
- **Thân hình:** STR 27 / AGI 14 / INT 20, tăng +3,2 / +1,5 / +2,2 mỗi cấp, giáp 5, +4 sát thương gốc, tốc chạy 300, cận chiến.
- **Nội tại Frostmourne Hungers** (`A0L5`):
  - Đòn đánh làm chậm 2 s: −25% tốc chạy, −15% tốc đánh (dummy Slow `A0LA`, buff Chilled `B0L1`).
  - Cứ 4 đòn thì đòn thứ 4 lan 50% sát thương cho kẻ địch trong 250.
  - Mỗi hero địch chết trong 900 quanh hắn: +2 sát thương gốc vĩnh viễn (tối đa +40; dạng Lich King +60).
- **Nội tại Will of the Lich King** (`A0L6`): khi hắn còn sống, lính undead của chính người chơi (không tính hero) đánh cũng làm chậm và gây thêm 15% lên kẻ địch đang bị làm chậm. Dạng Lich King: thêm 30%, và cứ 5 đòn của mỗi lính thì đóng băng mục tiêu 0,5 s.
- **Q Howling Blast** (nhắm điểm, tầm 900): 150/250/350 + 1×STR cho kẻ địch trong 300, làm chậm 3 s (−40% tốc chạy). Hồi 9 s, 90/100/110 mana.
- **W Remorseless Winter:** bão tuyết quanh hắn 6 s. Mỗi 0,5 s gây 15/22/30 + 0,1×STR cho kẻ địch trong 600 và làm chậm 50%. Trong bão hắn nhận ít hơn 20% sát thương. Hồi 18/16/14 s, 100 mana.
- **E Harvest Soul** (một kẻ địch, tầm 600): 150/250/350 + 1×STR và trói chân 1,5/2/2,5 s. Nếu nó chết trong 3 s thì hắn hồi 15% máu tối đa và +1 STR vĩnh viễn (tối đa +20). Hồi 12 s, 90/100/110 mana.
- **R Fury of Frostmourne:**
  - 400 + 2×STR cho kẻ địch trong 800, đóng băng 1,5 s (hero 1 s).
  - Lính địch chết trong 10 s sau đó đứng dậy làm Ghoul của hắn 40 s (tối đa 12, `n1L5`).
  - Quân undead trong 1200 được +30% tốc đánh 10 s (dummy Bloodlust `A0LC`).
  - Hồi 120 s, 200 mana.
- **Khảo nghiệm cấp 10 – Frozen Throne:** Illidan (`n1L1`, model Illidan ác) hiện 450 trước mặt hắn. 7 bậc theo food như Thrall (2000–10000 máu, giáp 3–38).
  - Flame Crash mỗi 8 s: đánh dấu chỗ Lich King, 1,5 s sau gây 100…600 trong 250 và choáng.
  - Eye Blast từ bậc III, mỗi 12 s: 8 điểm nối thành hàng từ Illidan qua hắn, mỗi điểm 120…450 trong 150.
  - Còn 50% máu: hóa quỷ (dạng alternate của model), đánh nhanh ×1,3, mạnh ×1,25. Từ bậc V gọi thêm 3 elf máu.
  - Quân đi kèm: naga từ bậc III; 2 Flame of Azzinoth (`n1L2`) từ bậc V; bậc VII thêm Lady Vashj (`n1L3`) và Kael'thas (`n1L4`), mỗi người 4000 máu.
  - Quân của người chơi đánh được Illidan. Lich King chết thì Illidan rút; hắn sống lại thì Illidan quay lại.
  - Rơi đồ theo bậc:
    - Shard of Domination I–VI (`I1L1`–`I1L6`): +0,05…0,30 STR mỗi food; quân undead +10…35% sát thương lên kẻ bị làm chậm.
    - Bậc VII: Helm of Domination (`I1L7`): +0,5 cả 3 chỉ số mỗi food; quân +50% và hút máu 15%.
  - Thắng: nghi lễ 3 s, rồi biến thành **The Lich King, Lord of the Scourge** (`H0LJ`). Dùng model bản "Official", to hơn ×1,2. Frostmourne tối đa +60, Will of the Lich King mạnh lên.
- **AI:** Q `blizzard` nhắm điểm, W `thunderclap` khi địch gần, E `frostnova` nhắm hero, R `stomp` khi địch gần.

#### Elune (`H0EL`, sau khảo nghiệm `H0EM`)
- **Thân hình:** INT 27 / STR 18 / AGI 16, tăng +3,2 / +2,0 / +1,6 mỗi cấp, giáp 1, +2 sát thương gốc, đánh xa 600. Giữ id `A0E1`–`A0E4`, đổi sang Channel.
- **Nội tại Phases of the Moon** (`A0E5`): ban ngày phép hồi máu +30%; ban đêm phép gây sát thương +30% và hồi thêm 2 mana/s.
- **Nội tại Elune's Grace** (`A0E6`): khi nàng còn sống, lính night elf của chính người chơi (không tính hero) ban đêm được +20% sát thương và +3 giáp (`A0EB`), ban ngày hồi 1,5 máu/s.
- **Q Lunar Strike** (nhắm điểm, tầm 900): 150/250/350 + 1,2×INT cho kẻ địch trong 250 và câm lặng 2 s (dummy Silence `A0EA`). Ban đêm còn hồi cho đồng minh trong vùng bằng nửa sát thương. Hồi 8 s, 90/100/110 mana.
- **W Tears of Elune:** hồi 150/250/350 + 1×INT cho mọi đồng minh trong 800 và xóa buff xấu. Hồi 14 s, 100/115/130 mana.
- **E Moonlight Ward** (đồng minh, tầm 700): khiên 200/350/500 + 2×INT trong 8 s. Khiên vỡ thì nổ 100/150/200 + 1×INT cho kẻ địch trong 300. Hồi 12 s, 80/90/100 mana.
- **R Eternal Night:**
  - Trời chuyển ngay sang nửa đêm (cả map).
  - Lính night elf của nàng trong 1500 hồi 30% máu và được +30% sát thương 15 s.
  - 12 tia trăng rơi xuống kẻ địch trong 700, mỗi tia 100 + 0,5×INT trong 200.
  - Hồi 120 s, 200 mana.
- **Khảo nghiệm cấp 10 – Mount Hyjal:** Archimonde (`n1E1`, model Archimonde của game) hiện trước mặt nàng, 7 bậc theo food.
  - Finger of Death mỗi 10 s: đánh dấu chỗ Elune, 1,5 s sau gây 150…800 trong 150 (né được).
  - Doomfire từ bậc III, mỗi 9 s: vùng lửa 200 tại chỗ nàng đứng trong 6 s, 40…150 mỗi giây.
  - Air Burst từ bậc IV, mỗi 12 s: vòng 400 quanh Archimonde, 1,2 s sau gây 180…480 và choáng.
  - Còn 50% máu: nổi giận, đánh nhanh ×1,3, mạnh ×1,25. Từ bậc V có hai Infernal rơi xuống cạnh nàng (cả lúc mở đầu).
  - Quân đi kèm: 2 Felguard + 1 Felhound từ bậc III; bậc VII thêm Azgalor (`n1E2`) và Kaz'rogal (`n1E3`), mỗi tên 4000 máu.
  - Rơi đồ theo bậc:
    - Moonstone I–VI (`I1E1`–`I1E6`): +0,05…0,30 INT mỗi food; quân night elf +5…18% sát thương ban đêm, +0,5…3 máu/s ban ngày.
    - Bậc VII: Tear of Elune (`I1E7`): +0,5 cả 3 chỉ số mỗi food; quân +25% ban đêm, +4 máu/s, hút máu 15%.
  - Thắng: nghi lễ 3 s (trời chuyển nửa đêm), rồi biến thành **Elune, Mother Moon** (`H0EM`, model "Fixed Shadow Elune"). Quân night elf giữ nửa bonus đêm cả ban ngày (+10% sát thương, +2 giáp).
- **AI:** Q `flamestrike` nhắm điểm, W `tranquility` khi địch gần, E `innerfire` cho đồng minh máu thấp, R `starfall` khi địch gần.

#### Chung
- `_aiw_src/patch_map.py`:
  - `patch_lichking` viết lại: 5 dòng cũ của spellpack thành 4 dòng mới. Thêm `patch_elune`.
  - `CH_Idx` ánh xạ `H0LJ` → `H0LK` và `H0EM` → `H0EL`.
  - Thêm `patch_ch_taken`: AI kiểm tra "đội đã có tướng này chưa" theo dòng bảng thay vì id unit. Nhờ vậy tướng đã biến hình (cả Deathlord, Highborne, Undying, Voidflame/Forsaken trước đây) vẫn được tính, đồng đội AI không thuê trùng.
- Sandbox: thêm trang khảo nghiệm 3 với 4 nút: Illidan comes now, take the Throne now, Archimonde comes now, become Mother Moon now.
- `sizes.py`: `H0LJ` vào lớp large (Lich King to ra khi lên ngôi), `H0EM` vào lớp tall.
- Lời thoại của Illidan, Archimonde, Arthas và Elune đều tự viết.
- HERO_COMPARE: cập nhật dòng `H0LK` và `H0EL`, bảng xếp hạng (Lich King hạng 7, tích 541; Elune từ 213 lên 287), thêm hai khảo nghiệm vào bảng phát triển.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13 (lần build đầu pjass bắt được một tham số JASS tên `force`, trùng tên kiểu, đã đổi thành `hard`). **Chưa thử trong game.**

## 2026-12-08

### Đợt nâng cấp tướng 1: Ragnok và Ysera thành tướng solo, có khảo nghiệm cấp 10
Người chơi duyệt đề xuất nâng 10 tướng chưa được nâng cấp và chọn làm đợt 1 trước: Ysera + Ragnok (hai tướng đang dùng phép mặc định nên yếu nhất), dựng theo khung của Tyrande. Code mới ở `MapGen/ysera.py` và `MapGen/ragnok.py`; `heroes4.py` chỉ giữ model, nút Hall và nối hai module vào (Elune giữ nguyên).

#### Ysera (`H0YS`)
- **Thân hình:** INT 27 / STR 19 / AGI 16, tăng +3,0 / +2,0 / +1,5 mỗi cấp, giáp 3, +4 sát thương gốc. Giữ id `A0Y1`–`A0Y4`, đổi sang Channel để số liệu là của nàng.
- **Nội tại Dreamer** (`A1Y1`):
  - Buồn ngủ (Drowsy): chiêu nào trúng kẻ địch cũng làm nó Buồn ngủ 4 s (dummy Slow `A1Y2`: −20% tốc chạy và tốc đánh). Chiêu của nàng gây thêm 25% lên kẻ địch đang Buồn ngủ. Trạng thái này đọc theo buff Slow, nên kẻ địch đang dính Slow của Sorceress cũng tính.
  - Đòn của nàng đánh thức một kẻ địch đang ngủ gây thêm 50%.
  - Dream Shelter: đòn đáng lẽ giết nàng thì nàng vào Giấc mơ, bất tử 2 s và hồi 25% máu tối đa. 120 s một lần.
- **Q Emerald Breath** (nhắm điểm, tầm 900): 0,3 s sau gây 300/450/600 + 1,5×INT cho mọi kẻ địch trong 300. Hồi 8 s, 90/100/110 mana.
- **W Dream Fog** (nhắm điểm, tầm 900): kẻ địch trong 300 ngủ 2/2,5/3 s (hero 1/1,25/1,5 s; dummy Sleep `A1Y3`). Hồi 14 s, 100 mana.
- **E Emerald Blossom** (không mục tiêu): hồi 250/400/550 + 2×INT trong 4 s. Phần hồi tràn quá máu tối đa nổ thành sát thương cho kẻ địch trong 350, mỗi giây một lần. Hồi 12 s, 75/90/105 mana.
- **R Awakening:** sóng 900 quanh nàng, 500 + 3×INT sát thương và ngủ 2 s (hero 1 s). Sau đó 12 s Q/W/E không tốn mana và hồi chiêu giảm một nửa. Hồi 100 s, 200 mana.
- **Khảo nghiệm cấp 10 – Emerald Nightmare:** báo trước 10 s. Sau đó 4 Rồng Ác mộng lần lượt xuất hiện (model rồng xanh nhuộm màu, `n1Y1`–`n1Y4`; 3000/3200/3400/3600 máu, giáp 5, 70–80 sát thương mỗi 1,8 s).
  - Cả bốn con:
    - Noxious Breath mỗi 10 s: đánh dấu chỗ Ysera, 1,5 s sau gây 200 trong 300 và độc 30/s trong 5 s.
    - Seeping Fog mỗi 16 s: vòng 250; 1,5 s sau ai còn trong vòng thì ngủ 3 s (hero 1,5 s) và không bị đánh thức trong 1 s đầu.
  - Ysondre:
    - Sóng sét mỗi 8 s: 8 điểm nối thành hàng từ rồng qua Ysera, mỗi điểm 250 trong 150.
    - Ở 75/50/25% máu gọi 2 Demented Druid (`n1Y7`, 600 máu, tồn tại 60 s).
  - Lethon:
    - Xoáy bóng tối mỗi 6 s: 150 trong 600.
    - Ở 66/33% máu kéo Ysera lại sát mình và gọi 3 Spirit Shade (`n1Y6`, 200 máu). Con nào bay tới được Lethon thì hồi cho hắn 250.
  - Emeriss:
    - Volatile Infection mỗi 9 s: 40/s trong 6 s.
    - Mỗi 6 s mọc 2 nấm: 2,5 s sau nổ 250 trong 200.
  - Taerar:
    - Arcane Blast mỗi 7 s: 1 s sau gây 200 trong 350 và đẩy lùi 300.
    - Ở 66/33% máu ẩn mình (bất tử, đứng yên) và tách 3 Shade of Taerar (`n1Y5`, 1000 máu). Giết hết 3 bóng (hoặc sau 30 s) thì hắn hiện lại.
  - Chỉ Ysera gây được sát thương lên rồng và Shade of Taerar (nếu máy chơi Ysera: mọi unit của người đó). Druid và Spirit Shade thì ai cũng giết được.
  - Thua khi Ysera chết, ở xa rồng hơn 2500 quá 15 s, hoặc hết 300 s cho cả lượt. Ác mộng rút đi và 120 s sau quay lại; **rồng đã hạ thì không phải đánh lại**.
  - Thắng: nghi lễ 3 s, nàng thành **Ysera the Awakened**:
    - Buồn ngủ lan sang kẻ địch gần nhất (trong 400).
    - Dream Shelter hồi 60 s.
    - Nhận **Emerald Dreamheart** (`I1S1`): +50 INT, +1500 máu, +12 giáp, +60 tốc chạy, +4 mana/s. Khi Ysera mang: chiêu gây sát thương và hồi máu +25%, hút máu bằng phép 20%.
- **AI:** Q `breathoffire` và W `cloudoffog` nhắm điểm, E `rejuvination` khi máu thấp, R `tranquility` khi địch trong 600.

#### Ragnok Bloodreaver (`H0RB`)
- **Thân hình:** STR 27 / AGI 15 / INT 18, tăng +3,0 / +1,6 / +2,0 mỗi cấp, giáp 4, +6 sát thương gốc. Giữ id `A0G1`–`A0G4`. Bỏ Taste of Death và blood rampage (`A0G5`/`A0G6`).
- **Nội tại Bloodreaver** (`A1R1`):
  - Đòn đánh hút 15% máu.
  - Kẻ địch bị hắn gây sát thương mà chết trong vòng 3 s thì hắn hồi 5% máu tối đa (hero: 25%) và mọi hồi chiêu giảm 1 s (hero: 5 s).
  - Bản 1.31 không có native rút ngắn hồi chiêu đang chạy. Vì vậy phần giảm được cộng dồn riêng cho từng chiêu; khi tổng đủ bằng thời gian hồi còn lại thì chiêu được làm mới ngay (`BlzEndUnitAbilityCooldown`).
- **Q Death Coil** (Death Coil gốc, tầm 800): 250/400/550 + 1,5×STR (sát thương được thay lúc coil chạm mục tiêu), hoặc hồi 500/800/1100 cho undead đồng minh. 3 đòn đánh tiếp theo vào mục tiêu đó hút thêm 50% máu. Hồi 8 s, 80/90/100 mana. Đưa vào danh sách loại trừ của SS (`ss_data` EXCLUDE `A0G1`).
- **W Unholy Armor:** trả 20% máu hiện tại. Đổi lại miễn sát thương đòn đánh 2/2,5/3 s và có khiên bằng 2 lần lượng máu đã trả, chặn các sát thương khác trong 8 s. Hồi 20/18/16 s, 50 mana.
- **E Death and Decay** (nhắm điểm, tầm 900): kéo dài 6 s, mỗi 0,5 s gây 25/38/50 + 0,25×STR cho kẻ địch trong 400. **Không phá cây** như bản gốc (chiêu Channel không phá cây được). Hồi 14 s, 100/110/120 mana.
- **R Whirlwind:** một cơn lốc (`n1R2`) tồn tại 15 s, tự săn kẻ địch trong 900 quanh Ragnok. Mỗi 0,5 s gây 60 + 0,3×STR trong 250. Mỗi 3 s hất tung (choáng 1 s) lính không phải hero đang ở trong lốc. Hồi 100 s, 200 mana.
- **Khảo nghiệm cấp 10 – Tomb of Sargeras:** báo trước 10 s. Sau đó **Tomb Warden** (`n1R1`) hiện trước mặt Ragnok: model Pit Lord, 9000 máu, giáp 8, cận chiến 90–110 mỗi 1,8 s, đánh lan 50% trong 250.
  - Rain of Fire mỗi 10 s: 3 điểm (1 ngay trên Ragnok, 2 quanh hắn), 1,5 s sau mỗi điểm gây 200 trong 200.
  - Howl of Terror mỗi 15 s: nếu Ragnok trong 700 thì sát thương hắn gây ra giảm 30% trong 5 s.
  - Ở 66% máu gọi 3 Felhound; ở 33% gọi 1 Doom Guard + 2 Felhound (tồn tại 90 s).
  - Dưới 25% máu: Fel Eruption mỗi 6 s ngay chỗ Ragnok đứng, 2 s sau gây 400 trong 350.
  - Chỉ Ragnok gây được sát thương lên Warden.
  - Thua khi hắn chết hoặc ở xa hơn 2500 quá 15 s. Warden rút đi và 120 s sau quay lại, đầy máu.
  - Thắng: hắn thành **Ragnok, Bearer of the Scepter**:
    - Whirlwind ra 2 cơn lốc.
    - Nhận **Jeweled Scepter of Sargeras** (`I1R1`): +50 STR, +1500 máu, +15 giáp, +40% tốc đánh, hút máu 20%, +60 tốc chạy. Khi Ragnok mang: chiêu +25%.
    - Kỹ năng dùng của gậy: **Open Rift** (`A1R3`), dịch chuyển tới 1500, nổ 300 + STR trong 350 ở cả điểm đi lẫn điểm đến, hồi 30 s.
- **AI:** Q `deathcoil` (800), W `divineshield` khi máu thấp, E `deathanddecay` nhắm điểm, R `whirlwind` khi địch trong 450 (`_aiw_src/patch_map.py` `patch_ragnok_ysera`).

#### Chung
- Sandbox: trang khảo nghiệm 2 thêm 4 nút (Tomb Warden, bear the Scepter, Emerald Nightmare, awaken). Nút ở trang 1 đổi thành "More trials (Xal'atath to Ysera)..." vì nhãn nút tối đa 40 ký tự.
- HERO_COMPARE: cập nhật dòng `H0RB` và `H0YS`, bảng xếp hạng thân hình (Ragnok lên hạng 7), thêm hai khảo nghiệm vào bảng phát triển.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

### Tyrande làm lại: tướng solo, khảo nghiệm của Nữ hoàng Azshara
Người chơi: viết lại bộ skill gần với lore WoW, mạnh ngang các tướng mới, có khảo nghiệm, là tướng solo (không aura, không buff quân). Code mới ở `MapGen/tyrande.py`; `heroes10.py` chỉ giữ model và nối module vào.
- **Thân hình:** STR 20 / AGI 26 / INT 18, tăng +2,2 / +3,0 / +2,0 mỗi cấp, +6 sát thương gốc, giáp 2. Tên đơn vị "High Priestess of Elune", tên riêng "Tyrande Whisperwind". Giữ id `H0TY` và `A1T1`–`A1T4`.
- **Nội tại Elune's Chosen** (`A1T5`):
  - Moonfire: cứ 3 đòn đánh, đòn thứ 3 gây thêm 50 + 0,5×AGI sát thương phép, 50% lan ra kẻ địch trong 200.
  - Giờ của Elune (ban đêm): +25% tốc đánh (`A1T6`), +30 tốc chạy (`A1T7`, ~10%), chiêu gây sát thương và hồi máu +15%. Có Shadowmeld (`Ashm`, chỉ ban đêm như gốc).
  - Lính gác đơn độc: không có hero đồng minh trong 900 → gây +15% sát thương, nhận −15%.
- **Q Lunar Flare** (Channel, nhắm điểm, tầm 900): 0,5 s sau ánh trăng giáng xuống, 220/340/460 + AGI cho mọi kẻ địch trong 275 và choáng 1/1,25/1,5 s (dummy `A1T8`). Hồi 9 s, 90/100/110 mana.
- **W Shadowstalk** (Wind Walk): tàng hình 10 s, +20/30/40% tốc chạy. Khi đang tàng hình hồi 2/3/4% máu tối đa mỗi giây. Đòn đầu khi lộ diện +120/220/320 (+AGI theo luật SS cho backstab). Hồi 20/17/14 s, 75 mana.
- **E Light of Elune** (Channel, không mục tiêu): hồi 160/260/360 + 1,5×AGI máu. Máu dưới 30% thì tự ra lệnh dùng khi chiêu sẵn sàng và đủ mana. Hồi 12 s, 60/75/90 mana. (Ý "đòn đánh giảm hồi chiêu" bị bỏ: 1.31 không có `BlzStartUnitAbilityCooldown`.)
- **R Starfall** (Channel, không đứng niệm): sao rơi quanh nàng 10 s, đi đâu theo đó, mỗi 0,5 s gây 60 + 0,25×AGI cho mọi kẻ địch trong 650 (tổng ~1200 + 5×AGI). Hồi 100 s, 200 mana.
- **Khảo nghiệm cấp 10 – Nữ hoàng Azshara** (`n1TA`, model Highborne của Azshara):
  - Báo trước 10 s, rồi Azshara hiện 450 trước mặt Tyrande và nhắm vào nàng. 9000 máu, giáp 8, đánh xa 600, 80–100 sát thương mỗi 1,8 s, có True Sight 900 (`A1T9`).
  - Chỉ Tyrande gây được sát thương lên Azshara (máy chơi Tyrande: mọi unit của người đó).
  - Eruption of the Well: mỗi 9 s đánh dấu chỗ Tyrande đứng, 2 s sau nổ 300 trong 300 và đóng băng 1,5 s.
  - Tides of Eternity: mỗi 15 s, 8 quả cầu nước rơi quanh Tyrande, mỗi quả 150 trong 150 và đẩy lùi 250.
  - Còn 50% máu: gọi 2 Naga Myrmidon + 1 Naga Siren (ai cũng giết được, tự biến mất sau 90 s).
  - Còn 25% máu: Sacrificial Divinity, vòng 800 trong 5 s, mỗi giây 100 sát thương thuần nếu Tyrande còn đứng trong vòng.
  - Thua: Tyrande chết, hoặc ở xa Azshara hơn 2500 quá 15 s. Azshara rút lui (lần sau đầy máu), 120 s sau quay lại.
  - Thắng: nghi lễ 3 s, Tyrande thành **Night Warrior** (tên "Tyrande, the Night Warrior", tông tím, tay phát sáng): Giờ của Elune cả ngày, Moonfire mỗi 2 đòn, Starfall bán kính 800 và +50% sát thương, nhận **Azshara's Font of Power** (`I1T1`, xem mục nâng cấp bên dưới).
  - Lời thoại của Azshara theo không khí War of the Ancients.
- **AI** dùng cả 4 chiêu (`_aiw_src/patch_map.py` `patch_tyrande`): Q điểm `flamestrike`, W `windwalk` khi máu thấp, E `rejuvination` khi máu thấp, R `starfall` khi địch ở gần.
- Sandbox: trang thử khảo nghiệm có thêm trang 2 (Xal'atath, Tyrande) với nút "Queen Azshara comes now" và "become the Night Warrior now" (một trang chỉ chứa tối đa 11 nút).
- HERO_COMPARE: cập nhật dòng `H0TY`.
- **Nâng kỹ năng lần 2** (người chơi: "skill vẫn không được mạnh lắm"):
  - Moonfire: 50 + 0,5×AGI lan 200 → **80 + 1×AGI, lan 250** (lan vẫn 50%). Đòn đầu tiên khi ra khỏi Shadowstalk **luôn gọi Moonfire**.
  - Giờ của Elune: chiêu +15% → **+20%**. Lính gác đơn độc: ±15% → **±20%**.
  - Q Lunar Flare: 220/340/460 + 1×AGI trong 275, choáng 1/1,25/1,5 s, hồi 9 s → **300/450/600 + 1,5×AGI trong 300, choáng 1,25/1,5/1,75 s, hồi 8 s**.
  - W Shadowstalk: hồi máu 2/3/4%/s → **3/4/5%/s**, đánh úp 120/220/320 → **150/275/400** (+AGI), hồi chiêu 20/17/14 → **16/14/12 s**.
  - E Light of Elune: hồi 160/260/360 + 1,5×AGI, hồi chiêu 12 s → **250/400/550 + 2×AGI, hồi chiêu 10 s**, và **gây một nửa lượng hồi thành sát thương cho kẻ địch trong 350**.
  - R Starfall: 60 + 0,25×AGI mỗi 0,5 s trong 650, hồi 100 s → **90 + 0,4×AGI trong 700, hồi 90 s** (tổng ~1800 + 8×AGI trong 10 s). Night Warrior: **850** và +50%.
- **Azshara's Font of Power nâng cấp** (người chơi: Anya được 3 món, Tyrande chỉ 1 món thì món đó phải xứng hơn): từ +30 AGI / +600 máu / +8 giáp lên **+50 AGI, +1500 máu, +15 giáp, +50% tốc đánh, hút máu 20%, +80 tốc chạy**, và khi Tyrande mang: **mọi chiêu của nàng gây sát thương / hồi máu thêm 25%** (nhân với +15% ban đêm). Ability mới `A1TD` (AIsx), `A1TE` (AIva), `A1TF` (AIms). Gộp lại ngang ba chiến lợi phẩm của Anya (+60 sát thương, +50% tốc đánh, hút máu 20%, +1200 máu, +12 giáp, +25 AGI, +100 tốc chạy, né 30%).
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

## 2026-12-06

### Anya: Q Barrage of Shadows thành chiêu AOE
Người chơi thử: Q "không làm gì cả" (bắn tối đa 7 mục tiêu theo hình nón về phía điểm nhắm, nên dễ trượt).
- **Q mới** (`A0A1`, base Channel `ANcl`, nhắm điểm, tầm 900): mưa tên bóng tối rơi xuống vùng nhắm, **mọi kẻ địch trong 300** nhận **240/360/480 + AGI** sát thương. Cũ: 160/260/360 + AGI cho mỗi mục tiêu trong hình nón. Hồi 8 s, 90 mana như cũ.
- Hình ảnh: dummy bắn loạt 8 mũi tên đen (`A0A5` đổi từ Shadow Strike sang Cluster Rockets), sát thương sau 0.35 s khi tên rơi.
- Order vẫn là `carrionswarm` nên AI dùng Q như trước, không phải sửa bảng chiêu của AI.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

### Sửa crash khi thắng Cuộc Đại Săn của Anya
Game văng 4 lần (ACCESS_VIOLATION) khi thử Anya trong sandbox, lần nào cũng ngay sau khi hạ con thú thứ ba.
- **Nguyên nhân:** ability +12 giáp của **Silk of Gloomfang** (`A0AG`) khai base `AIde`. `AIde` không phải id ability mà chỉ là mã lớp nội bộ của `AId1`. Trao Silk cho hero là game văng. Xác định từ 4 file dump: cả 4 đều đã nạp dữ liệu của Silk nhưng chưa nạp Feather (món trao sau), và việc đổi tên hero (chạy trước Silk) không gây lỗi.
- **Sửa:** `A0AG` dùng base `AId1`.
- **Kiểm tra lúc build** (`abilities._check_bases`): mọi ability tự tạo phải dựa trên id có trong `AbilityData.slk`, nếu không build dừng. Lần kiểm tra đầu chỉ bắt được đúng `A0AG`.
- Các thay đổi làm trong lúc dò lỗi, giữ lại vì gọn và an toàn hơn:
  - Thắng săn chạy dần ở tick 0.25 s thay vì trong sự kiện con thú chết: xoá bầy quái, trao mỗi tick một chiến lợi phẩm (chờ nếu Anya đang chết), rồi đổi tên "Huntmaster Anya" và báo thắng. Bộ đếm trên đầu có thêm chữ "Huntmaster".
  - Dấu Săn lộ vị trí Con Mồi bằng một unit tầm nhìn vô hình (`h0Y4`, tầm nhìn 400) bám theo, thay vì tạo lại fog modifier mỗi 0.25 s. Anya chết thì gỡ dấu ngay.
  - Giảm giáp của W chạy ở tick (`AY_ShredQ`), không đổi giáp trong sự kiện DAMAGING; đòn lan của Skywrath chạy ở sự kiện DAMAGED.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử lại trong game.**

### Chiến lợi phẩm Cuộc Đại Săn mạnh hơn relic
Trước đó chỉ ngang đồ chợ (người chơi: "hơi vô dụng").
- **Fang of Gorehowl** (`I1Y1`): +25% tốc đánh, hút máu 10% → **+60 sát thương, +50% tốc đánh, hút máu 20%**.
- **Silk of Gloomfang** (`I1Y2`): +10 sát thương, đòn đánh làm chậm → **+1200 máu, +12 giáp, +30 sát thương (orb băng, làm chậm 4 s / hero 3 s)**.
- **Feather of Skywrath** (`I1Y3`): +50 tốc chạy, né 10% → **+25 AGI, +100 tốc chạy, né 30%**.
- Ability mới `A0AE` (AItc), `A0AF` (AIlf), `A0AG` (AIde), `A0AH` (AIa1).
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

### Dark Ranger Anya làm lại: nội tại Nightstalker, khảo nghiệm Cuộc Đại Săn
Module mới `MapGen/anya.py` (heroes7 và objects.py gọi vào). Anya không gắn với quân đội nào: tự săn mồi.
- **Nội tại Nightstalker** (`A0A7`):
  - **Dấu Săn**: mỗi 15 s hero địch gần nhất trong 1500 thành **Con Mồi** 10 s (dấu trên đầu, lộ vị trí cho Anya): nhận **+25% sát thương** từ Anya. Con Mồi chết khi còn dấu: **+150 vàng, +2 sát thương vĩnh viễn** (tối đa +40).
  - **Tập Trung**: mỗi đòn liên tiếp vào cùng mục tiêu **+5%** sát thương (tối đa 10 lần = +50%), đổi mục tiêu thì mất.
  - **Lẩn Tránh**: sau mỗi chiêu chạy nhanh **+30% trong 2 s**.
  - Bộ đếm trên đầu: Focus n/10, +n dmg, và tiến độ Cuộc Đại Săn.
- Q **Barrage of Shadows**: 5 → **7 mũi**, 70/115/160 → **160/260/360 + AGI**, tầm 800 → **900**, hồi 10 → **8 s**.
- W **Black Arrow**: **+30/50/70** mỗi phát, **2/3/4 Dark Minion** 40 s; khi đã học W, mọi đòn đánh **giảm 3/5/7 giáp** mục tiêu trong 5 s.
- E **Silencing Volley** (Silence): vùng **350**, **120/200/280 + AGI** sát thương, câm **4/5/6 s**, chậm **30%**; hồi 12 s.
- R **Rain of Black Arrows**: 8 × 50 trong 350 → **10 × 180** (+ chỉ số) trong **450**; quân địch (không phải hero) chết trong mưa tên thành **Dark Minion** của Anya 40 s; hồi 120 → **90 s**.
- Chỉ số gốc 17/21/16 → **20/26/16**, tăng mỗi cấp 1,9/2,4 → **2,2/3,0** (INT 1,7), **+6 sát thương** gốc.
- **Khảo nghiệm cấp 10 — Cuộc Đại Săn**: báo trước 10 s, rồi 3 quái thú hiện ở chỗ xa (3000–6500 quanh Anya, có ping; AI: ngay cạnh Anya): **Gorehowl** (`n0Y1`, 7000 máu, độc + Roar, kèm bầy 4 sói x2), **Gloomfang** (`n0Y2`, 8000 máu, mỗi 6 s giăng tơ trói kẻ địch gần nhất 2 s, mỗi 5 s đẻ 2 nhện con, tối đa 8), **Skywrath** (`n0Y3`, bay, 6000 máu, né đòn, Chain Lightning, đòn đánh lan 50% trong 200). Có **240 s**, Anya phải **tự tay kết liễu** cả ba (AI: bất kỳ quân nào của người chơi đó). Quái thú bị người khác giết thì **trốn sang hang mới, đầy máu**. Hết giờ hoặc Anya chết: quái thú bỏ đi, săn lại sau **120 s**.
  - **Thắng**: thành **Huntmaster Anya** — Dấu Săn **2 Con Mồi cùng lúc, +50%**, R thêm **2 loạt**, và 3 chiến lợi phẩm: **Fang of Gorehowl** (`I1Y1`, +25% tốc đánh, hút máu 10%), **Silk of Gloomfang** (`I1Y2`, +10 sát thương, đòn đánh làm chậm), **Feather of Skywrath** (`I1Y3`, +50 tốc chạy, né 10%).
- `ss_data`: Q và E của Anya thêm dòng "tăng theo chỉ số" (TIP_ONLY). `HERO_COMPARE.md` cập nhật dòng H0AY.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

### Sửa sau khi thử: W Winter Mage đủ 10 đợt, R trói chân thật, bộ đếm Thuần thục của Anayel
- **W Winter Storm** (thử trong game: chỉ ra 1 đợt — dummy nhận Blizzard không chạy): bão giờ **viết bằng code** (`WM_Storm`). Winter Mage dừng vận ngay, rồi **10 đợt, mỗi giây 1 đợt**, mỗi đợt gây sát thương đợt của chính W (60/90/120 + chỉ số) cho mọi kẻ địch trong 450 (công trình nửa sát thương) và Slow 4 s; hiệu ứng băng rơi khắp vùng. Bỏ ability dummy `A1WB`.
- **R Freezing Field** (thử: không trói chân — Ensnare từ dummy không trúng): trói chân giờ làm bằng code (`WM_Root`): kẻ địch trúng vụ nổ **không di chuyển được 1,5 s** (vẫn đánh / cast), có hiệu ứng lưới Ensnare trên người. Bỏ ability dummy `A1W9`.
- **Anayel**: thêm **bộ đếm trên đầu** "Mastery n/20" (xanh, vàng khi đầy 20) kèm "+n AGI" đã học vĩnh viễn; ẩn khi 0 điểm. Mọi người chơi đều thấy.
- E tự phủ giáp và tốc đánh tăng dần của Anayel: đã chạy đúng khi thử, giữ nguyên.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử lại trong game.**

### Winter Mage và Anayel Lunarblade làm lại (mạnh ngang các tướng sửa đợt trước)
- **Winter Mage** (`H0WM`, `MapGen/heroes11.py`):
  - **Nội tại mới Eternal Winter** (`A1W7`, aura âm lên kẻ địch): kẻ địch trong **700** quanh bà **chậm 30% tốc chạy, 20% tốc đánh**; hồi mana **+100%** (`A1W8`, AIrm).
  - Q Glacial Nova: **200/340/480** cho mọi kẻ địch trong **500** + **120/200/280** thêm vào mục tiêu; chậm **8/10/12 s** (hero 4/5/6 s); hồi 8 s.
  - W Winter Storm: **không cắt được** — cơn bão chuyển cho dummy bất tử ngay lúc cast, Winter Mage đi lại / cast chiêu khác ngay. Vùng 200 → **450**, 10 đợt **60/90/120**; mỗi giây kẻ địch trong bão bị Slow **4 s**. Hồi 10 s.
  - E Ice Armor: **+6/9/12 giáp, 60 s**, kẻ đánh bị chậm **8/10/12 s** (hero 5/6/7 s). Autocast gốc (`AUfu`) chỉ bật khi đồng minh bị đánh nên hầu như không thấy, giờ thêm **tự phủ**: mỗi 1,5 s bà tự phủ cho mình, rồi đồng minh gần nhất chưa có giáp (ưu tiên hero), qua dummy (`A1W6`).
  - R Freezing Field: 6 → **8 s**, mỗi 0,5 → **0,33 s** một vụ nổ **150** + chỉ số trong vùng 200 → **300**, tầm 600 → **900**; mọi kẻ địch trúng **bị trói chân 1,5 s** (Ensnare, `A1W9`) và chậm **6 s**.
  - Chỉ số gốc 16/15/22 → **18/15/26**, tăng mỗi cấp 1,8/1,5/3,1 → **2,2/1,5/3,6**.
- **Anayel Lunarblade** (`H0BM`, `MapGen/heroes3.py`) — đấu sĩ tự lực, càng đánh càng nhanh:
  - **Nội tại mới Weapon Master** (`A0B5`): mỗi đòn đánh trúng kẻ địch +1 **Thuần thục** (tối đa **20**, mất hết sau 6 s không đánh). Mỗi điểm **+4% tốc đánh, +3 sát thương, 1% hút máu** (tối đa +80% / +60 / 20%). Đủ 20 điểm: cứ đòn thứ 4 chém thêm **Lunar Edge** 100% sát thương cho mọi kẻ địch trong 250. **Học hỏi vĩnh viễn**: +1 AGI mỗi 5 quân giết, +3 AGI mỗi hero, tối đa +60 AGI.
  - Q Slash Strike: quân trên đường **150/250/350**, mục tiêu **2 × 200/330/460**; tầm 600 → **800**, hồi 10 → **8 s**; **+5 Thuần thục**.
  - W Fan of Moonblades: **180/300/420** mỗi kẻ địch, **bỏ giới hạn tổng**, vùng **500**, hồi 9 → **6 s**; +1 Thuần thục mỗi kẻ địch trúng (tối đa +5).
  - E Lunar Reflexes: né **20/30/40%** + **20% chí mạng ×2/×2,5/×3** (`A0B6` ẩn, theo cấp E; đã thêm vào `gd_data.CRIT_ABILS` cho aura Betrayer).
  - R Moonblade Storm: 5 → **8 s**, **250** sát thương/giây trong **300** + **AGI mỗi giây**; trong lúc xoay Thuần thục luôn đầy và **hồi 25%** sát thương gây ra; hồi 180 → **120 s**.
  - Chỉ số gốc 18/21/14 → **22/26/14**, tăng mỗi cấp 2,0/2,3 → **2,4/3,0** (INT 1,6), **+8 sát thương** gốc.
- `HERO_COMPARE.md` cập nhật hai dòng H0WM, H0BM.
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

## 2026-12-05

### Quỷ của Keleseth sống gấp đôi; Marketplace bán sách kinh nghiệm
- **Quỷ của Keleseth (R Skull of Gul'dan)**: sống 30 → **60 s** (cả quỷ từ lính lẫn quỷ từ hiến máu). Máu / sát thương / giáp giữ như lần nerf.
- **Sách kinh nghiệm ở Marketplace** (base `texp`, nhặt là dùng ngay, cộng kinh nghiệm cho hero):
  - **Tome of Experience** `I1X1`: **100 XP**, 75 vàng, nút 8 của chợ, **60%** mỗi lần nút đó được làm mới.
  - **Greater Tome of Experience** `I1X2`: **1000 XP**, 500 vàng, nút 9, **40%**.
  - **Ancient Tome of Experience** `I1X3`: **10000 XP**, 3000 vàng, nút 10, **20%**.
  - Mỗi chợ có thể bày cả ba cùng lúc; không ra sách thì nút đó vẫn bán đồ chỉ số như cũ. Mỗi phút chợ làm mới 5/10 nút và nút đã bán, nên sách ra thường xuyên. AI không tự mua sách.
  - Ability mới `A081`/`A082`/`A083` (AIem, Ixpg 100/1000/10000).
- Build lại sandbox + 12 map: OK, jasscheck 0 lỗi, pjass 13/13. **Chưa thử trong game.**

### Quỷ của Keleseth giảm lại; Golem of Hate và hai relic triệu hồi mạnh lên
- **Quỷ của Keleseth (R Skull of Gul'dan) nerf** (hồi chiêu 33 s mà quỷ trâu, sống lâu thì mất cân bằng): sống 75 → **30 s** (hết trước khi R hồi xong, không chồng đợt). Imp 1500 → **800 máu**, 49-60 → **27-32**, giáp 5 → **2**; Felguard 3000 → **1500**, 89-106 → **47-56**, giáp 10 → **5**; Infernal 5400 → **2700**, 151-180 → **81-96**, giáp 15 → **8**. Tốc đánh / tốc chạy về như trước lần buff. Hồi chiêu vẫn 33 s, hiến máu vẫn 30%.
- **Golem of Hate** (R của Zovaal Unbound): 3600 máu, 118-144 sát thương, 14 giáp → **7200 máu, 230-284 sát thương, 20 giáp**.
- **Heart of the Migdol Golem, Core of Ragnaros**: avatar 4200 máu, 73-80 sát thương, 6 giáp → **7000 máu, 149-170 sát thương, 12 giáp**. Tooltip đổi theo. Dimensius giữ nguyên.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game.**

### Keleseth: quỷ mạnh hơn, R hồi chiêu còn 1/3
- **R Skull of Gul'dan**: hồi chiêu 100 → **33 s**.
- **Quỷ mạnh thêm ~x1,5**: Imp 1000 → **1500 máu**, 33-40 → **49-60** sát thương, giáp 3 → **5**, đánh nhanh hơn (1,0 → 0,9 s); Felguard 2000 → **3000**, 59-70 → **89-106**, giáp 7 → **10** (1,25 → 1,15 s); Infernal 3600 → **5400**, 101-120 → **151-180**, giáp 11 → **15** (1,3 → 1,2 s). Cả ba chạy nhanh hơn 20.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game.**

### Prince Keleseth mạnh hơn nhiều; R hiến tế máu bản thân khi không có lính
- **Chỉ số gốc** (`MapGen\heroes5.py`): STR 17 → **22** (+1,9 → **+2,6**/cấp), AGI 15 → **18** (+1,5 → **+1,8**), INT 21 → **26** (+3,0 → **+3,6**), sát thương gốc 0 → **6**, giáp 0 → **3**. Máu cấp 10 ~952 → **~1235**, cấp 20 ~1427 → **~1885**. `HERO_COMPARE.md` cập nhật.
- **Q Fel Sacrifice**: hồi 60/80/100% → **100/130/160%** máu còn lại của con bị hiến (máu + mana); **con bị hiến nổ fel: kẻ địch trong 400 nhận 50% lượng hồi đó**. Hồi 9 → **6 s**, tầm 800 → 900.
- **W Fel Flame**: 120/220/330 → **200/340/480**, vùng 300 → **400**; mỗi lính đồng minh quanh 800 (trước 700) **+20%** (trước +15%), tối đa **6** lính (trước 5). Hồi 7 → **6 s**, tầm 900 → 1000.
- **E Demonic Pact**: phạm vi 1000 → **1200**, tối đa 15/22/30 → **20/30/40** stack, mỗi stack **+4 sát thương** (trước +3) và **+1,5% kháng phép** (trước 1%); giữ stack 45 → **60 s**.
- **R Skull of Gul'dan**: tối đa 8 → **12** lính trong 800 → **1000**, quỷ sống 60 → **75 s**, hồi 120 → **100 s**. Quỷ mạnh hơn ~x1,5: Imp 1000 máu / 33-40 / 3 giáp, Felguard 2000 / 59-70 / 7, Infernal 3600 / 101-120 / 11. **Không có lính nào trong phạm vi: Keleseth hiến 30% máu tối đa của mình (không chết vì nó, còn ít nhất 1 máu) và 1 Infernal + 2 Felguard trồi lên từ máu ông** (trước: chiêu bị huỷ). AI máy cũng dùng R theo cách này khi máu trên 60%.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game.**

### Zovaal Unbound: chiêu phạm vi rộng (cỡ Xavius), sát thương cao hơn
- Q Soul Rend: 220/380/540 → **260/440/620**, nổ trúng **mọi kẻ địch trong 500** quanh mục tiêu với **đủ sát thương** (trước 50% trong 250).
- W Grasp of the Maw: vẫn hút 60/100/140 mỗi giây mục tiêu chính; **trong lúc vận, mọi kẻ địch khác trong 600 quanh Zovaal mất 30/50/70 mỗi giây** và hồi máu cho ông.
- E Sentence of the Maw: 170/260/350 → **220/340/460 + 1,5×INT**, vùng 350 → **600**.
- R Golem of Hate: cú rơi gây **600 sát thương + choáng trong 500**.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game.**

### Void Step toàn bản đồ, thử thách cấp 10 khó hơn; vật phẩm biến thân thành triệu hồi; Golem of Hate x2; Zovaal Unbound mạnh lên
- **Void Step** (Xal'atath dạng Voidflame): **dịch chuyển tới bất kỳ đâu trên bản đồ** (trước tối đa 650).
- **Thử thách cấp 10 (The Void's Judgement) khó hơn** vì vậy: 6 Greater + 4 Elder Voidwalker (trước 6 Voidwalker, 3 Greater, 1 Elder), mỗi con **x2,5 máu, x2 sát thương**; thời gian **150 s** (trước 180 s).
- **Heart of the Migdol Golem, Core of Ragnaros (relic) và Heart of Dimensius (Ancient Vault)**: giờ là **triệu hồi** chứ không biến hero thành avatar nữa. Avatar hiện cạnh hero trong 60 s, hero vẫn đánh tiếp. Chỉ số **x1,5**: Migdol Golem / Ragnaros 2800 máu, 48 sát thương, 4 giáp → **4200 / 72 / 6**; Dimensius 28000 / 480 / 36 → **42000 / 720 / 54** (3 lần Vault Titan). Tooltip đổi theo.
- **Golem of Hate** (R của Zovaal Unbound): **x2** — 1800 máu, 58 + 1d14, 7 giáp → **3600 máu, 116 + 2d14, 14 giáp**.
- **Zovaal Unbound: nội tại mới Lord of the Maw** (`A1Z5`): mỗi 12 s một **Mawsworn Soulguard** (`n0ZM`) trồi lên cạnh ông (tối đa 4 con từ cách này). Kẻ địch không phải hero chết trong 900 quanh ông có 30% hoá Soulguard; hero địch chết trong 1200 cho 2 con (tổng tối đa 6, 2 con từ hero luôn có). Soulguard sống 40 s, **450 + 10×INT máu, 20 + 0,6×INT sát thương**, 4 giáp, không cho vàng khi bị giết.
- **Zovaal Unbound: chiêu mạnh lên (ngang Xavius)**:
  - Q Soul Rend: 150/275/400 → **220/380/540**, thêm **50% lan sang kẻ địch trong 250** quanh mục tiêu; tầm 700 → 800, hồi 10 → **8 s**.
  - W Grasp of the Maw: hút **60/100/140 máu mỗi giây trong 8 s**, Zovaal hồi bằng lượng đó, máu hút dư thành máu thêm tạm thời; hồi 12 s.
  - E Sentence of the Maw: 100/160/220 → **170/260/350 + 1,5×INT**, vùng 300 → **350**, kết liễu quân dưới 10/15/20% → **15/20/25%** máu; hồi 14 → **12 s**.
  - R Golem of Hate: thêm **3 Mawsworn Soulguard** trồi lên quanh chỗ golem rơi.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game.**

### Xal'atath: bỏ biến hình sang Forsaken, thay bằng hero Forsaken mới (thử trong game lần 2)
- **Lỗi đã gặp**: sau bản sửa trước, điểm đã được cộng lại vào chiêu Forsaken nhưng Forsaken vẫn **không có chiêu nào** trên bảng lệnh.
- **Nguyên nhân** (suy ra, không chạy game để xác nhận): hai lần đều hỏng ở cùng một chỗ là lần biến hình (`ANrg` / "robogoblin") từ `H0XA` sang `H0XC`; chiêu học sau lần biến hình đó không hiện ra.
- **Sửa**: không biến hình sang Forsaken nữa. Thua thử thách thì `XL_FsSwap` tạo **một hero Forsaken Xal'atath (`H0XC`) mới** đúng chỗ cô đứng rồi xoá hero cũ. Hero mới giữ: chủ, hướng, cấp, kinh nghiệm, chỉ số (cộng thêm +8 STR), đồ theo đúng ô, tỉ lệ máu / mana, việc đang được chọn. Dữ liệu của cô (INT đã nhận, Undying Pact…) và số điểm thuộc tính sau cấp 10 đã dùng (`lv_code`, qua `XL_LvHT`) chuyển sang hero mới, nên không nhận lại điểm thuộc tính lần hai. Điểm kỹ năng: điểm chưa dùng + điểm đã cộng vào 4 ô được trả lại rồi tự học chiêu Forsaken cùng cấp.
- Nhóm điều khiển (Ctrl+số) có hero cũ phải gán lại. Ability biến hình `A0XK` không còn dùng.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game.**

### Xal'atath: sửa dạng Forsaken không có chiêu, Forsaken thành support mạnh (sau khi thử trong game)
- **Lỗi đã gặp**: thành Forsaken thì bảng lệnh không có chiêu nào; bảng học vẫn hiện icon / tên chiêu Void nên cộng điểm xong như bị mất điểm; Forsaken quá yếu.
- **Nguyên nhân** (suy ra từ code, không chạy game để xác nhận): chiêu của cả 3 dạng nằm chung trên hero, dạng không dùng bị ẩn **theo người chơi** bằng `SetPlayerAbilityAvailable`, trùng đúng vị trí nút; sau lần biến hình sang Forsaken cách ẩn / hiện này không cho chiêu Forsaken (và nội tại) hiện ra. Bảng học là 4 ô ẩn dùng chung, mang icon và tên của dạng Void.
- **Sửa**:
  - Forsaken (`H0XC`) có **4 chiêu hero riêng** `A0XD`–`A0XG`: bảng học hiện đúng Chaos Volley / Sigil of the Lamb / Chaos Mark / Chaos Convergence. Lúc biến Forsaken, điểm đã cộng vào các ô cũ được **trả lại và tự cộng vào chiêu Forsaken cùng cấp** (Q3 W2 → Chaos Volley 3, Sigil 2…), điểm chưa dùng giữ nguyên; nếu không tự cộng được thì điểm vẫn còn để tự học.
  - Nội tại của từng dạng (và giáp của Forsaken) nằm sẵn trong dữ liệu unit (`uabi`), biến hình là tự đổi, không cần trigger.
  - Void / Voidflame vẫn dùng chung 4 ô học ẩn (tooltip học giờ chỉ ghi 2 dạng này) nhưng **không ẩn nữa**: đổi dạng là gỡ hẳn chiêu dạng cũ, gắn chiêu dạng mới (kiểm tra mỗi 0,03 s; vừa học là chiêu hiện ngay). Chiêu rời đi khi còn hồi thì quay lại ở dạng **xám** đến khi hết thời gian hồi (1.31 không có lệnh bắt đầu hồi chiêu).
  - Nút biến hình Forsaken (`A0XK`) dời ra ngoài bảng lệnh (chỉ trigger dùng). Code của cô không còn dùng `SetPlayerAbilityAvailable`.
- **Forsaken mạnh hơn, hướng support**:
  - Nội tại mới **Forsaken Heart**: đồng minh trong 900 hồi **3 + 0,1×INT máu mỗi giây**. **Undying Pact** (60 s một lần): hero đồng minh đầu tiên trong 900 (kể cả cô) sắp chết thì còn 1 máu, hồi 25% máu tối đa và **miễn mọi sát thương 1,5 s**. Vẫn giữ: 20% sát thương chiêu hồi cho hero đồng minh mất máu nhiều nhất trong 700, +2 INT mỗi hero địch chết trong 1000 (tối đa +30). Thân Forsaken **+8 STR** (trước +6), **+4 giáp** (trước +3).
  - Q Chaos Volley: 90/170/250 + 0,8×INT → **100/190/280 + 1×INT** chaos; hồi đồng minh 70/130/190 + 0,8×INT → **100/180/260 + 1×INT**. Mana 90/100/110 → **85/95/105**, hồi 8 → **7 s**.
  - W Sigil of the Lamb: khiên 120/220/320 + 1,2×INT trong 6 s → **150/275/400 + 1,5×INT trong 8 s**; **hero đồng minh trong 400 quanh mục tiêu nhận khiên bằng 50%** (mỗi khiên tự nổ khi vỡ / hết giờ: câm 2 s, chaos bằng nửa khiên đó).
  - E Chaos Mark: +8/12/16% → **+10/14/18%** sát thương nhận; đồng minh đánh thường hút 10% → **10/15/20%**; **đòn đánh của cô cũng đánh dấu** (trước chỉ chiêu).
  - R Chaos Convergence: vùng 500 / 8 s → **600 / 10 s**; đồng minh hồi 3% + 0,4×INT → **4% + 0,5×INT** mỗi giây, tốc đánh +25% → **+30%**, **thêm giảm 15% sát thương nhận** khi đứng trong vùng; kẻ địch 40 + 0,4×INT → **50 + 0,5×INT** chaos mỗi giây, chậm 30%.
- **AI**: hàng 24 (Forsaken) giờ học / dùng `A0XD`–`A0XG`.
- `HERO_COMPARE.md`: hàng `H0XC` theo +8 STR / +4 giáp.
- Build lại sandbox + 12 map: sandbox + 12 map đều OK, `jasscheck` 0 lỗi, pjass 0 lỗi. **Chưa thử trong game**: việc tự chuyển điểm khi biến Forsaken (`SelectHeroSkill`), chiêu xám khi đổi Void / Voidflame, Undying Pact, khiên lan.

### Xal'atath làm lại: bộ chiêu Harbinger of the Void, 3 dạng (Void / Voidflame / Forsaken)
- Bỏ bộ chiêu cũ (Shadow Crossing, Summon Voidwalkers, Void Blades, Black Magic trong `ddheroes.py`) và bộ Voidflame cũ (`voidflame.py`, đã xoá). Code mới ở `MapGen\xalatath.py` + `xalatath.j` + `xalatath_globals.j`, nối vào `heroes7.py`; Magni ở lại `ddheroes.py`. Icon từ gói "Xalatath - The Harbinger of the Void" (Dartz / Blizzard, bản Classic); model Forsaken Xal'atath (Missing Shadowsong, Changshafendou, ONI) — texture `.tga` giữ nguyên, đổi đường dẫn sang `war3mapImported\XalatathForsaken.tga`. Mọi file được chép vào `_aiw_src\assets\xalatath`.
- **Chỉ số**: STR 17 (+2,0) → **20 (+2,5)**, INT 22 (+3,0) → **24 (+3,2)**, giáp 0 → **3**; AGI giữ nguyên.
- **Học chiêu**: Void / Voidflame dùng chung 4 ô học ẩn `A0X1`–`A0X4` (Q/W/E tối đa 3 cấp, R 1 cấp), tooltip học ghi chiêu của cả 2 dạng; mỗi dạng tự nhận 4 chiêu của mình theo cấp đã học. Forsaken có 4 chiêu hero riêng (xem mục sửa ở trên).
- **Nội tại Dark Heart Ritual** (Void / Voidflame, icon theo dạng): mỗi hero địch chết trong 1000 quanh cô: +2 INT vĩnh viễn (tối đa +30); chiêu hồi cho cô 10% sát thương. Forsaken có nội tại support riêng (xem mục sửa ở trên).
- **Dạng Void** (icon bản 1):
  - Q Void Volley: nón 800, 110/200/290 + 1×INT, chậm 25% trong 2 s. Mana 90/100/110, hồi 8 s.
  - W Silence of the Lamb: vùng 300, 100/180/260 + 0,8×INT, câm 2/2,5/3 s; trong lúc câm nhận thêm 15% sát thương chiêu của cô. Mana 110/120/130, hồi 14/13/12 s.
  - E Shadow Mark (bị động): đòn đánh đánh dấu 6 s (+8/12/16% sát thương từ cô và lính triệu hồi); chiêu trúng mục tiêu có dấu nổ thêm 40/70/100 + 0,4×INT.
  - R Void Convergence: vùng 450, kéo vào tâm 1,5 s rồi nổ 400 + 2×INT, choáng 1,5 s (hero 1 s). Mana 200, hồi 110 s.
- **Thử thách cấp 10 — The Void's Judgement**: báo trước 5 s, rồi 10 sinh vật Void (6 / 3 / 1 như cũ) săn cô liên tục (không quay về chỗ cũ, ra lệnh lại mỗi 3 s).
  - Thắng (giết hết): rơi **Voidflame Ember** như cũ, mở nút **D** đổi qua lại dạng Voidflame (`H0XB`). AI: Ember tự vào túi và tự đổi sang Voidflame.
  - Thua (cô chết khi còn sinh vật, hoặc quá 180 s): sinh vật biến mất, cô thành **Forsaken Xal'atath** (`H0XC`) vĩnh viễn (ngay nếu còn sống, khi hồi sinh nếu đã chết): +8 STR, +4 giáp, không còn đường Voidflame.
- **Dạng Voidflame** (icon bản 3):
  - Q Void Eruption: vùng 250, sau 0,6 s nổ 130/230/330 + 1,1×INT, đốt 15/25/35 mỗi giây trong 3 s. Mana 100/110/120, hồi 7 s.
  - W Void Step: dịch chuyển tối đa 650; 1 s sau cả hai đầu nổ trong 250: 80/150/220 + 0,6×INT. Mana 80, hồi 12/11/10 s.
  - E Void Summoner: 2 Voidwalker / 2 Greater / 3 Greater trong 40 s, +8×INT máu, +0,4×INT sát thương, đòn đánh đốt 10/15/20 mỗi giây trong 3 s. Mana 125, hồi 30 s.
  - R Harbinger's Consumption: kênh 3 s (tầm 600), mỗi giây rút 12% máu tối đa (hero 8%) + 0,6×INT, hồi cho cô, chậm 50%; mục tiêu chết khi đang rút: hoàn 30% mana và hồi ngay Void Step. Mana 175, hồi 100 s.
- **Dạng Forsaken — support chaos magic** (icon bản 2 / 3, nội tại bản 4): bản đầu quá yếu và không hiện chiêu; bộ chiêu hiện tại ở mục sửa phía trên.
- **AI** (`_aiw_src\patch_map.py` `patch_xalatath`): hàng 22 mới (`chN` 23) nên **AI giờ thuê Xal'atath**. Hàng 23 / 24 là chiêu dạng Voidflame / Forsaken, đến qua `CH_Idx` (`H0XB` → 23, `H0XC` → 24); hàng 22 / 23 học các ô ẩn `A0X1`–`A0X4`, hàng 24 học chiêu riêng `A0XD`–`A0XG`. W Forsaken được AI thả lên đồng minh dưới 60% máu.
- `ss_data.py`: tiền tố `A0X` ra khỏi tự động tăng theo chỉ số (chiêu tự tính SS_Bonus); bỏ `A2V1`–`A2V4` khỏi `TIP_ONLY`.
- **Sandbox**: trang "Hero trials" thêm "Xal'atath: the Void comes now", "win the trial (Ember)", "fail it (Forsaken)".
- Chưa thử trong game.

### Zarah'Shar làm lại hoàn toàn: tướng lãnh đạo tộc Undead
- Zarah'Shar (`H0ZS`, vẫn bán ở Hall of the Dead, vẫn hàng 5 trong bảng AI) bỏ bộ chiêu Nether Warlock cũ (`heroes3.py`) và làm lại từ đầu theo khuôn Varian / Nazgrim / Azshara: **máu cao, càng đánh quân càng đông, chịu đòn tốt, sát thương độc**. Code mới ở `MapGen\zarahshar.py` + `zarahshar.j` + `zarahshar_globals.j`, nối vào `heroes7.py`. Model vẫn là `Zarah'Shar.mdx` (chép vào `_aiw_src\assets\zarahshar`).
- **Chỉ số**: STR 28 (+3,4), AGI 12 (+1,2), INT 16 (+1,6), **cận chiến** (CD 2,0), giáp 5, tộc Undead (trước đây INT, đánh xa).
- **Nội tại Undying Plague**: đòn đánh gây độc 10 + 0,2×STR mỗi giây trong 4 s (làm mới, không cộng dồn). Mỗi lính undead của hắn trong 900 giảm 1% sát thương hắn nhận (tối đa 15%).
- **Nội tại Blight of the Scourge** (khi Zarah'Shar còn sống):
  - Lính undead của hắn (không tính hero): +15% máu tối đa, −10% sát thương nhận.
  - Lính và hero undead của hắn: đòn đánh gây độc bằng 25% sát thương đòn đó trong 3 s.
  - Kẻ địch (sinh vật, không phải hero / triệu hồi / máy / nhà) bị quân undead của hắn giết trong 1200 quanh hắn sống dậy thành **Risen Ghoul** 30 s, tối đa 6 con cùng lúc.
- **Q Plague Bolt** (mục tiêu, tầm 700): 60/115/170 + 0,6×STR ngay, rồi độc 40/75/110 + 0,4×STR trong 4 s, làm chậm 30% trong 4 s. Nếu mục tiêu chết khi còn độc: nổ (một nửa sát thương đầu cho kẻ địch trong 250) và sống dậy thành Ghoul. Mana 85/95/105, hồi 9/8/7 s.
- **W Grasp of the Grave** (điểm, tầm 700, bán kính 275): 100/190/280 + 1×STR, choáng 1,5/2/2,5 s (hero 1/1,25/1,5 s), gọi 2/3/4 Risen Ghoul trong 25 s. Mana 100/115/130, hồi 14/13/12 s.
- **E Plagued Flesh** (bị động): giảm 8/12/16% sát thương nhận; kẻ đánh cận chiến vào hắn bị độc 10/20/30 + 0,1×STR mỗi giây trong 3 s.
- **R Plague of Undeath** (bán kính 600): 300 + 2×STR, độc 30 + 0,3×STR mỗi giây trong 5 s, chậm 40% trong 3 s. Trong 15 s: +30% máu tối đa, **mọi kẻ địch chết trong 900 đều thành Ghoul (không giới hạn)**, quân undead trong 1200 hồi 25% máu và được Unholy Frenzy (+25% tốc đánh và tốc chạy). Mana 175, hồi 120 s.
- **Thử thách cấp 10: Sire Denathrius** (7 bậc theo food như Emperor of Mankind):
  - Ravage (đánh lan 50%); Night Hunter mỗi 10 s kéo Zarah'Shar lại rồi nổ máu; Cleansing Pain mỗi 8 s gây độc 4 s; Grave Call gọi xương từ bậc III (lúc đầu và khi còn 50% máu); Hand of Destruction từ bậc V mỗi 12 s (báo trước 1 s, bán kính 400, choáng 1,5 s); Feeding Time khi còn 50% máu (hút máu 20%, tốc đánh x1,4).
  - Zarah'Shar chết thì Denathrius rút, hồi sinh thì quay lại. Lời thoại tiếng Anh.
  - Thắng: lễ 3 giây rồi đổi vĩnh viễn sang **the Undying** (`H0ZT`, cùng model, to hơn — cỡ "large", nhuộm xanh độc, hào quang Unholy Aura): mỗi 120 s một lần lừa chết (còn 1 máu, bất tử 2 s, hồi 30% máu), giảm sát thương theo lính tối đa 25%. Quân: +25% máu, −15% sát thương nhận, độc 40%, tối đa 10 Ghoul sống 45 s.
- **Đồ rơi** `I200`–`I206`: Sinstone of Revendreth I–VI và **Remornia** (VII).
  - Người đeo, theo food: I +0,10 giáp; II–VI +0,10/0,15/0,20/0,25/0,30 STR; VII +0,5 cả 3 chỉ số.
  - Quân undead (không tính hero, lấy món tốt nhất của người chơi): máu +5/7/10/13/16/20/30%, độc +5/5/8/10/12/15/20%, thêm Ghoul tối đa +0/0/1/1/2/2/4.
- **AI** (`_aiw_src\patch_map.py` `patch_zarahshar`): hàng 25–28 đổi sang Q `deathcoil` (mục tiêu), W `impale` (điểm), E bị động, R `howlofterror` (khi địch ở gần). `CH_Idx` nhận `H0ZT` → `H0ZS`.
- **Sandbox**: nút thử thách của Azshara, Nazgrim và Zarah'Shar dồn vào trang mới "Hero trials (level 10 bosses)..." trong menu Selected heroes (trang cũ quá 10 nút). Thêm "Zarah'Shar: Denathrius comes now" và "Zarah'Shar: rise as the Undying now".
- Chưa thử trong game.

### Denathrius (Count of Death) mạnh hơn
- Để không thua các tướng làm sau: **STR 24 (+2,8) → 27 (+3,2), giáp 1 → 4** (`MapGen\heroes6.py`).
- **Nội tại mới Remornia** (icon `A0NE`): đòn đánh lan 35% trong 250 và hút máu 15%.
- **Q Grave Call**: mỗi 4 s (trước 5), dựng 2/3/4 xác (trước 1/2/3) trong 900 (trước 800); xương +0,5×STR sát thương (trước 0,3), +6×STR máu (trước 4), sống 60 s (trước 45).
- **W Legion of the Dead**: con undead đầu cho +3/4/5 (trước 2/3/4) + 0,08×STR (trước 0,05); giới hạn 30/40/50.
- **E Dominion of Death**: +6/10/14 + 0,2×STR sát thương (trước 4/8/12 + 0,15), tốc đánh +20/30/40% (trước 15/25/35), **mới: hút máu 10/15/20%** cho quân undead trong aura.
- **R Reap**: cùng cấp lấy 60% máu (trước 50%), cao cấp hơn 25% (trước 10%), + 3×STR (trước 2), hồi 90 s (trước 120); **kẻ bị Reap giết sống dậy thành Skeleton Warrior**.
- Code: `_aiw_src\dn_data.py`, `dn_code.j` (`DN2_Skel`, `DN2_OnDamage`), `dn_globals.j`. `HERO_COMPARE.md` cập nhật dòng Denathrius và Zarah'Shar.

### Varian mạnh hơn: giáp dày hơn, Regal Presence mạnh hơn (cân bằng với các tướng lãnh đạo)
- Nazgrim có cùng thân hình với Varian (STR 27/16/18, +3,2 mỗi cấp) nhưng đánh nhanh hơn và có Rage, còn quân orc của hắn cũng có Rage. Tộc người bị lép vế, nên:
- **Varian thành vị vua bọc giáp: giáp gốc 4 → 9.** Giáp cấp 1 là 8,8 → **13,8**; cấp 20 (có điểm thuộc tính) là 19,1 → **24,1**. HP hiệu dụng ở cấp 20 khoảng 6000 → **6840**.
- **Regal Presence** (aura nội tại, mọi đơn vị đồng minh trong 1200 quanh Varian, không tính chính hắn): +2 giáp / +2 sát thương → **+4 giáp / +4 sát thương / +10% tốc đánh** (ability mới `A4V3`).
- Code: `MapGen\varian.py` (`STATS`), `_aiw_src\vw_data.py` (`AURA_*`, tooltip), `_aiw_src\vw_code.j`. `HERO_COMPARE.md` cập nhật dòng Varian (trước đó vẫn ghi chỉ số cũ trước 12-03) và bảng xếp hạng thân hình.

### Hero mới: General Nazgrim (Hall of the Dead)
- **General Nazgrim** (id `H0NZ`), tướng orc cận chiến, bán ở **Hall of the Dead**. Code ở `MapGen\nazgrim.py` (model, icon `BTNHellScream`), nối vào `heroes7.py`, `halls.py`, `sizes.py` (cỡ "large"), `objects.py`, `testmap.py`.
- **Chỉ số**: STR 27 (+3,2), AGI 16 (+1,8), INT 15 (+1,5), giáp 4, đánh cận chiến (CD 1,8), tốc chạy 300, tộc Orc.
- **Nội tại Kor'kron Fury**:
  - Đánh thường lan **40%** trong bán kính 250.
  - Mỗi đòn đánh +1 **Rage** (tối đa 10). Mỗi Rage: +4% sát thương, +5% tốc đánh, +1% tốc chạy. Đầy Rage: đánh lan lên **60%**.
  - 4 giây không đánh trúng ai thì mất 1 Rage mỗi 0,5 giây.
- **Nội tại Blood of the Horde** (khi Nazgrim còn sống): lính và hero orc của cùng người chơi cũng có Rage, tối đa 5, mỗi Rage +3% sát thương và +3% tốc đánh.
- **Q Heroic Shockwave**: nhảy tới điểm trong tầm 700, đáp xuống gây 100/190/280 + 1×STR trong bán kính 275, choáng 1/1,5/2 s (hero 0,75/1/1,25 s), +3 Rage. Mana 90/100/110, hồi 12/11/10 s.
- **W Kor'kron Axe**: ném rìu vào 1 kẻ địch (tầm 700): 100/190/280 + 1×STR, choáng 1,5/2/2,5 s (hero 1/1,25/1,5 s). Rìu nảy thêm 1/2/3 kẻ địch trong 450, mỗi lần 50% sát thương và choáng 0,75 s. Mana 75/90/105, hồi 10/9/8 s.
- **E Sundering Blow** (bị động): mỗi đòn thứ 4/4/3 gây thêm 40/70/100 + 0,5×STR, choáng 0,5/0,75/1 s (hero một nửa) và trừ 3/4/5 giáp trong 5 s.
- **R Warsong**: kẻ địch trong 600 nhận 300 + 2×STR và choáng 1,5 s (hero 1 s). Trong 15 s Nazgrim đầy Rage và Rage không giảm, hút máu 25%, đánh lan 60%. Quân orc của hắn trong 1200 cũng đầy Rage và được bloodlust (+30% tốc đánh, +25% tốc chạy). Mana 150, hồi 120 s.
- **Thử thách cấp 10: Thrall** (như Emperor of Mankind của Varian, 7 bậc theo food):
  - Thrall dùng Dra'gora Throw (choáng), Chain Lightning, Feral Spirit (sói, từ bậc III), Thunder Stomp (từ bậc V), bloodlust khi còn 50% máu.
  - Nazgrim chết thì Thrall rút lui và quay lại khi hắn hồi sinh. Có lời thoại tiếng Anh (chat + chữ nổi).
  - Thắng: lễ 3 giây rồi Nazgrim đổi vĩnh viễn sang dạng **Deathlord** (`H0NY`, icon `BTNRevenant`): Rage tối đa 15, 8 s mới bắt đầu giảm, hút máu 1,5% mỗi Rage. Quân orc: Rage tối đa 8, hút máu 1% mỗi Rage. Rìu W dùng model rìu Deathlord.
- **Đồ rơi** `I190`–`I196`: Mark of the Kor'kron I–VI và **Dra'gora** (VII).
  - Người đeo, theo food: I +0,10 giáp, II–VI +0,10/0,15/0,20/0,25/0,30 STR, VII +0,5 cả 3 chỉ số.
  - Lính orc (không tính hero, lấy món tốt nhất của người chơi): tốc đánh +10/12/15/20/25/30/50%, sát thương +5/6/8/10/12/15/20%, hút máu 8/7/6/5/4/3/8%, Rage tối đa thêm 0/0/1/1/2/2/3.
- **AI**: thêm hàng `chHero[21]` (hàng 105–108) trong bảng hero của AI (`_aiw_src\patch_map.py` `patch_nazgrim`). `CH_Idx` nhận ra dạng đã đổi (`H0NY` → `H0NZ`, và `H0MB` → `H0MA` cho Azshara).
- **Sandbox**: nút "Nazgrim: Thrall comes now" và "Nazgrim: rise as Deathlord now".
- Model và texture chép vào `_aiw_src\assets\nazgrim`. Chưa thử trong game.

### Điểm thuộc tính sau cấp 10: tự chọn chỉ số
- Trước đây, từ cấp 11 mỗi điểm thuộc tính chỉ cộng **+2 vào chỉ số chính**. Giờ spell book **Attribute Points** (A4S0) có đủ **3 nút**: Train Strength, Train Agility, Train Intelligence, nằm cạnh nhau. Người chơi bấm nút nào thì chỉ số đó được **+2** vĩnh viễn. Cấp của cả 3 nút là số điểm còn lại.
- Máy (AI) vẫn tự dồn điểm vào chỉ số chính.
- Code: `_aiw_src\lv_code.j` (`LV_SpendOn`, `LV_SetButton`), `_aiw_src\lv_data.py` (tooltip, vị trí nút 0/1/2 trong sách).

### Queen Azshara thành hero AGI
- Chỉ số chính chuyển từ INT sang **AGI**: AGI **24 (+3,3)**, STR 18 (+2,0), INT **15 (+1,5)**. Áp dụng cho cả dạng Night Elf và Highborne.
- Bốn skill Q/W/E/R giờ cộng theo **AGI** thay cho INT, cùng hệ số như cũ (vì skill đi theo chỉ số chính). Tooltip ghi "x AGI", "Grows with Agility".
- **Shard of Eternity II–VI** cộng **AGI** cho người đeo (trước là INT), cùng mức theo food. Shard I (giáp) và Crown VII (cả 3 chỉ số) giữ nguyên.
- Mana của Azshara ít hơn trước vì INT thấp hơn.

### Azshara Highborne đứng thẳng
- Lỗi: sau khi lên Highborne (`H0MB`), Azshara đứng và đi khom người. Lý do là unit đã đổi dạng (ANrg) chọn các animation có tag "Alternate". Model Highborne là bản port từ WoW, và trong đó `Stand Alternate`, `Walk Alternate`, `Walk Alternate Fast` là dáng đi rón rén, khom lưng.
- Sửa: `drop_alternate()` trong `MapGen\azshara.py` đổi tên ba animation này thành `Cinematic ...` lúc build. Game không bao giờ chọn chúng, và `slim.py` bỏ chúng khỏi file. Vì vậy dạng Highborne dùng `Stand` / `Walk` đứng thẳng có sẵn trong model.
- Đã build lại 12 map và sandbox.

## 2026-12-04

### Queen Azshara thay Lady Malande (Hall of Light)
- Model Lady Malande bị tàng hình trong sandbox nên bỏ hero này. **Queen Azshara** (model WazzapMama, icon Scias) vào đúng chỗ cũ: id `H0MA`, cùng ô trong Hall of Light, cùng hàng AI. Code ở `MapGen\azshara.py`.
- **Hai dạng**: Night Elf (tóc xanh đậm, cấp 1–10) và **Highborne** `H0MB` (tóc trắng bạc) sau khi thắng thử thách. Đổi dạng là vĩnh viễn và giữ cấp, đồ, skill, chỉ số.
  - Icon dạng Night Elf là `BTNAzshara`, tóc được đổi sang xanh đậm lúc build. Dạng Highborne dùng `BTNHeroAzshara`.
- **Chỉ số**: INT 24 (+3,3), STR 18 (+2,0), AGI 15 (+1,5), đánh xa 600, tộc Night Elf, cỡ "tall".
- **Skill** (mọi con số đều cộng theo INT):
  - **Q Eruption of the Well** (Frost Eruption, DD pack), tầm 700. Quả cầu bay 2 giây tới điểm chọn rồi nổ trong bán kính 500/515/540:
    - mỗi kẻ địch nhận 130/215/290 + 1×INT, tổng cả vùng tối đa 700/1300/1950 + 5×INT (chia đều cho các mục tiêu);
    - lính mặt đất bị đóng băng 4/4,5/5,25 giây (tướng một nửa), lính bay bị làm chậm;
    - mana 140/170/200, hồi 14 giây.
  - **W Tides of Zin-Azshari** (Bubble Blast). 9/11/12 quả cầu nước bay lên quanh Azshara rồi rơi xuống:
    - mỗi quả gây 100/150/210 + 0,5×INT trong bán kính 150, xóa buff có lợi, hất lùi 225 và để lại vũng nước làm chậm;
    - mana 125/165/200, hồi 25 giây.
  - **E Royal Contempt** (Terror Blade), nội tại. 25/30/30% đòn đánh gây thêm 20/35/50 + 1×INT và làm mục tiêu **Humbled** 10 giây: −2 giáp, −15% sát thương.
  - **R Sacrificial Divinity** (Spell Marker của Daffa), tầm 800:
    - một vùng 800 tồn tại 5 giây, mỗi giây một đợt: kẻ địch nhận 150 + 1×INT sát thương thuần (bỏ qua giáp và miễn phép), đồng minh (trừ Azshara) được hồi bằng chừng đó;
    - không bị ngắt, không bị xóa;
    - kết thúc thì Azshara mất 30% máu tối đa nhưng không chết;
    - mana 200, hồi 120 giây (90 giây nếu đội Crown of Zin-Azshari).
- **Nội tại** (chỉ khi Azshara còn sống). Áp dụng cho lính và tướng Night Elf của chủ, kể cả Azshara:
  - **Blessing of Nordrassil**:
    - hồi máu và mana gốc ×2 (tướng: phần từ STR / INT cũng ×2);
    - +50% tốc chạy ban đêm;
    - lính Night Elf vẫn chỉ hồi máu ban đêm.
  - **Envoy of Nordrassil** (sau thử thách): như trên, cộng thêm:
    - chí mạng cho Azshara, tướng Night Elf và quân Night Elf: tỉ lệ (10% + phần đêm của Shard / Crown) × 2, chí mạng ×2, ban đêm ×3;
    - nhà Night Elf và Ancient có giáp ×2, sát thương ×2.
- **Thử thách ở cấp 10** (giống Emperor of Mankind):
  - **Lady Malande** (Neutral Hostile) xuất hiện trước mặt Azshara. Có 7 bậc theo food, từ 1600 máu / 40–48 sát thương / 2 giáp đến 8000 / 200–240 / 30.
  - Boss dùng bộ chiêu cũ của Malande, mạnh dần theo bậc: Divine Wrath, Light's Judgement, Reflective Shield, Circle of Healing.
  - Azshara chết thì Malande rút lui, Azshara sống lại thì Malande quay lại.
  - Có thoại tiếng Anh cho từng bậc, ở mốc 75/50/25% máu, khi rút lui / quay lại và khi lên ngôi: hiện ở khung chat cho mọi người và chữ nổi trên đầu người nói.
  - Thắng thì có 3 giây nghi lễ (bất tử) rồi **Ascend the Throne**: Azshara chuyển sang dạng Highborne.
- **Đồ rơi** `I180–I186` (Artifact, không bán, giữ khi chết, ai cũng mang được): Shard of Eternity I–VI và **Crown of Zin-Azshari**.
  - Người mang nhận thêm theo food đang dùng: I +0,10 giáp, II–VI +0,10/0,15/0,20/0,25/0,30 INT, Crown +0,5 mọi chỉ số.
  - Quân Night Elf (không tính tướng) nhận theo món tốt nhất mỗi chỉ số. Ít food thì nghiêng về hồi phục, nhiều food thì nghiêng về chí mạng:

    | Bậc | Tốc đánh | Hồi máu / s | Hồi mana / s | Chí mạng ban đêm | Nhà hồi máu / s |
    |---|---|---|---|---|---|
    | I | +10% | +3 | +1 | +1% | +12 |
    | II | +12% | +2,5 | +1 | +2% | +10 |
    | III | +15% | +2 | +0,75 | +4% | +8 |
    | IV | +20% | +1,5 | +0,5 | +6% | +6 |
    | V | +25% | +1 | +0,5 | +9% | +4 |
    | VI | +30% | +0,75 | +0,25 | +12% | +3 |
    | Crown | +50% | +3 | +1,5 | +15% | +12 |

- **Model Malande được sửa lúc build**: material 0 dùng một texture rỗng mà không phải replaceable, giờ trỏ sang `Textures\white.blp` với alpha 0.
- **Bảng AI**: Q đổi thành `blizzard` (đánh điểm, kind 3), E là nội tại nên bỏ lệnh (`patch_azshara` trong `_aiw_src\patch_map.py`).
- **TestSandbox**: menu **Selected heroes** có thêm nút "Azshara: Lady Malande comes now" và "Azshara: ascend the throne now".
- Đã build lại 12 map và TestSandbox: model check đạt, **pjass `Parse successful` cả 13 map**.

### Build an toàn hơn cho model
- `MapGen\modelcheck.py` mới. Build dừng khi:
  - MDX không phải bản 800, hoặc chỉ số material / texture / geoset sai;
  - một texture rỗng (không phải replaceable) vẫn được material dùng;
  - đường dẫn texture không được import mà cũng không có trong game;
  - BLP có alpha bits sai, kích thước không phải lũy thừa 2, hoặc mipmap nằm ngoài file;
  - hai module import cùng một tên file mà nội dung khác nhau (trước đây `imports.update` ghi đè mà không báo).
- **Thiếu file hero thì build dừng**. Trước đây `heroes7.load()` trả về None và cả Anya, Gathios, Malande biến khỏi map mà không báo gì. Thêm `--allow-missing` nếu muốn build mà thiếu hero.
- File gốc của Azshara được chép vào `_aiw_src\assets\azshara\`, gồm model, texture, icon, hiệu ứng DD pack và Spell Marker.
- **Chưa test trong game**:
  - Malande sau khi sửa model có hiện ra không;
  - đổi dạng bằng `robogoblin` do script ra lệnh;
  - `BlzSetUnitRealField` hồi máu / mana;
  - đóng băng bằng `BlzPauseUnitEx`.

## 2026-12-03

### TestSandbox: chơi được mọi tộc
- Trước đây đầu game ai cũng nhận Town Hall loài người (`htow` cố định trong code), dù chọn tộc nào trong lobby, nên không thử được Orc / Undead / Night Elf.
- **Đầu game** mỗi người nhận nhà chính và 5 thợ của **tộc đã chọn** (Town Hall + Peasant, Great Hall + Peon, Necropolis + Acolyte có sẵn blight, Tree of Life + Wisp), vẫn ở cột bên trái như cũ.
- **Menu** (ESC / -menu) → **Race bases: any race...** → dựng nhà chính + 5 thợ của **bất kỳ tộc nào** ở bên phải bản đồ (mỗi tộc một cột, mỗi người chơi một hàng), nên chơi một mình cũng thử được cả 4 tộc. Bấm lại tộc đã có thì camera chỉ tới base đó, không dựng thêm.
- Code: `Race_Of` / `Race_Base` trong `MapGen	estmap.py`. TestSandbox build lại, pjass sạch.

### TestSandbox: Denathrius mới + nút Level 20
- Kiểm tra lại cả 13 map: 12 map 6v6 đều đã có Denathrius "Count of Death" (code `DN2_*`, tên, ability `A0ND`). Chỉ **TestSandbox vẫn là bộ skill MapGen cũ**, vì lớp Denathrius trước giờ chỉ vá vào 12 map qua `patch_map.py`.
- Thêm bước `_aiw_src\dn_sandbox.py` vào `build_sandbox.py` (thứ tự: vw, lv, kx, gd, **dn**, ss). `patch_denathrius(j, ai=False)` bỏ phần bảng AI vì sandbox không có AI Commander. TestSandbox giờ có Denathrius mới với đủ phần STR và tốc đánh của W.
- Menu (ESC / -menu) → **Selected heroes: lv 10 / 20, refresh...** có thêm nút **Level 20**, cạnh nút Level 10 có sẵn. Lệnh chat `-lvl N` vẫn dùng được.
- TestSandbox build lại, **pjass `Parse successful` cả 13 map**.

### Denathrius (Count of Death) ăn theo STR
- Trước đây cả 4 skill đều là số cố định (Q/W/E là nội tại / aura), nên về cuối game rất yếu. Giờ mọi phần đều cộng theo STR (tính cả đồ):
  - Q **Grave Call**: mỗi skeleton được **+0,3 × STR sát thương** và **+4 × STR máu**. Ví dụ 77 STR: +23 sát thương, +308 máu.
  - W **Legion of the Dead**: con undead đầu cộng thêm 0,05 × STR, nên mức trần tăng thêm **0,5 × STR**. Ví dụ lv3 với 77 STR: trần từ +40 lên khoảng +78. Dummy `A0NC` tăng lên 200 cấp.
  - W còn cho **+5% tốc đánh mỗi con undead** (không theo STR, như nhau ở mọi cấp W; dummy mới `A0ND`, tối đa 80 con = +400%). Ví dụ 10 skeleton quanh Denathrius: +50% tốc đánh.
  - E **Dominion of Death**: aura cộng thêm **+0,15 × STR sát thương** cho undead đồng minh (A0NB giờ có 100 cấp, cấp = số sát thương). Nếu nhiều Denathrius cùng phủ một đơn vị thì lấy số lớn nhất.
  - R **Reap**: mục tiêu bằng cấp / cao cấp hơn mất 50% / 10% máu hiện tại **+ 2 × STR**. Mục tiêu thấp cấp hơn vẫn chết ngay.
- Tooltip ghi phần STR bằng màu xanh nhạt. Hệ số nằm ở đầu `_aiw_src\dn_data.py` (`Q_DMG`, `Q_HP`, `W_STR`, `E_STR`, `W_MAX`, `E_MAX`); `dn_data.jass()` thay vào `dn_code.j`.
- Sửa luôn chỗ dòng tooltip "Grows with the hero" của Reap không đúng: giờ R thật sự cộng 2 × STR.
- **Chưa test trong game**: `BlzSetUnitBaseDamage` / `BlzSetUnitMaxHP` trên skeleton.

### Đồ thần thánh thứ 6: Eternal Warbanner (aura toàn quân)
- Món mới **Eternal Warbanner** (`I165`, hình trống trận) nằm trong bảng thưởng của Ancient Vault (giờ là 1 trên 6 món) và bán ở Divine Vault trong TestSandbox.
- **Aura phủ cả bản đồ**: mọi đơn vị của mình **và của đồng minh** (kể cả tướng, không tính công trình):
  - **x2 sát thương**: Command Aura `A6D1` +100%. Giống mọi Command Aura, phần này nhân sát thương gốc (số trắng); phần cộng xanh từ đồ/aura khác không bị nhân đôi.
  - **x3 giáp**: mỗi giây, đơn vị đang có buff nhận ability giáp ẩn `A6D2` = 2 × giáp hiện có, thành tổng gấp 3. Nếu giáp ≤ 0 thì được **+5**. Hết buff (bỏ đồ, người cầm chết) thì phần giáp này mất trong vòng 1 giây.
- **Icon hiển thị**: đơn vị được hưởng có buff **Eternal Warbanner** (`B6D1`, icon Command Aura) trên thanh buff, rê chuột vào để xem mô tả. Người cầm có thêm hiệu ứng Command Aura và Devotion Aura dưới chân.
- Code ở `MapGen\divine.py` (`Div_BannerArmor` / `Div_BannerTick`, buff `w3h_entries()`), ability ở `abilities.py`, item ở `objects.DIVINE_ITEMS`. `Vault_Open` giờ bốc ngẫu nhiên từ 6 món.
- **Chưa test trong game**: aura bán kính 99999 lẽ ra phủ cả map; cách đặt `Idef` bằng `BlzSetAbilityIntegerLevelField` rồi đổi level 2→1 để giáp cập nhật.

### Skill mọi tướng ăn theo chỉ số chính (trừ skill custom từ pack)
- Người chơi thấy skill số cố định quá yếu về cuối. Giờ sát thương / hồi máu của skill = số cũ **+ chỉ số chính** (STR / AGI / INT, tính cả đồ) của tướng:
  - Q/W/E: **+1 × chỉ số chính** mỗi mục tiêu mỗi lần cast; R (ultimate): **+2 ×**. Ví dụ tướng cấp 10 có 50 chỉ số chính: Storm Bolt +50, Holy Light +50, Inferno +100.
  - Skill nhiều nhịp chia đều để cả lần cast cộng khoảng 1 × (Blizzard chia theo số làn, Starfall / Tranquility / Bladestorm / Entangling Roots theo số giây, Immolation +0,1 × mỗi nhịp, Flame Strike / 3).
  - Hiệu ứng theo đòn đánh: Searing Arrows, Black Arrow +0,25 × mỗi đòn; Bash +0,5 × mỗi lần kích hoạt. Mức trần (Carrion Swarm, Breath of Fire, Fan of Knives, Blizzard, Flame Strike, Cluster Rockets) tăng theo cùng tỉ lệ.
- **Phạm vi**: cả 16 tướng altar, tướng tavern của Blizzard và mọi tướng custom. **Không đụng skill từ pack** (trừ Varian, xem dưới): Kyrestia, Magni, Xal'atath (bộ Void), Lich King, Zarah'Shar, Q Slash Strike của Anayel, W Taste of Death của Ragnok, Q Multi Shot của Anya.
- **Cách làm**:
  - Skill dựng trên spell Blizzard: lớp mới `_aiw_src\ss_*` đặt field của ability **trên chính tướng đó** (native 1.31 `BlzSetAbilityRealLevelField`) khi học skill, lúc bắt đầu cast và mỗi 2 giây. Danh sách ability đọc từ `war3map.w3a` cuối cùng (78 ability mỗi map, kể cả vài skill custom chỉ nhận dòng tooltip). Field có số gốc 0 (skill viết bằng JASS) không bị đụng.
  - Skill custom viết bằng JASS (không phải pack) cộng `SS_Bonus` (MapGen `statbonus.py`) trong công thức: Yrel (Q hồi máu / sát thương, E, nội tại Valor +0,25 ×), Gathios (W, R), Malande (Q, W hồi máu, R), Anya R, Winter Mage R (12 vụ nổ), Zovaal Unbound (E), Voidflame của Xal'atath (Q, W, E, R), Xavius (Q, W, R), Fel Flame của Gul'dan/Keleseth, R của Jan-xi, hồi máu Q của Mor'Ladim.
  - **Varian** (skill từ pack nhưng người chơi muốn sửa luôn, vì để số gốc rất yếu), theo STR: Q Charge +1 × STR vào cú va và **mỗi làn sóng xung kích** (đặt field của dummy `A0V6`); W Heroic Strike vốn đã + STR; E Blade Fury +0,5 × STR mỗi nhát chém phản đòn; R Twin Blades +0,2 × STR mỗi nhát (10 nhát = +2 ×). `MapGenarian.py`.
- Mỗi skill có thêm 1 dòng tooltip xanh "Grows with the hero...".
- Không đổi: skill tính theo % (Death and Decay, Thorns Aura, Reap của Denathrius, Fel Sacrifice), skill triệu hồi, aura chỉ số.
- **Chưa test trong game**: field đặt bằng `BlzSetAbilityRealLevelField` lẽ ra có hiệu lực ngay ở lần cast; nếu trong game số không đổi thì cần thêm bước làm mới level ability.
- 12 map + TestSandbox build lại; **pjass `Parse successful` cả 13 map**.

### Sửa: Emperor of Mankind không đến khi Varian lên cấp 10 (map 6v6)
- **Nguyên nhân**: vòng 1 giây của Varian (`VW_Tick`, `_aiw_src\vw_code.j`) duyệt nhóm Varian bằng `FirstOfGroup`. Khi một unit trong nhóm bị **xóa khỏi game** (ví dụ ảo ảnh của Varian từ Wand of Illusion / Mirror Image hết hạn, hoặc xác đã phân hủy trong nhóm aura), nhóm vẫn giữ một ô "ma": `FirstOfGroup` trả về null dù nhóm chưa rỗng, vòng lặp dừng ngay, và vì ô ma luôn đứng đầu nên **mọi giây sau đều dừng ngay** → không bao giờ tới bước kiểm tra cấp 10. TestSandbox không có ảo ảnh nên không gặp.
- **Sửa**: `VW_Back` chuyển nhóm bằng `ForGroup` + `GroupClear` (bỏ qua unit đã bị xóa); thêm `VW_Purge` dọn 4 nhóm sống lâu (Heroes, Aura, Burn, Bear) đầu mỗi giây. Ảo ảnh Varian không còn được theo dõi (`IsUnitIllusion`).
- Varian bị trúng lỗi này trước đây sẽ được gọi Emperor ngay giây đầu sau khi vào map mới, nếu đã đủ cấp 10.

### Lich King quay lại như trước khi chuẩn hóa
- Người chơi thấy Lich King sau lần chuẩn hóa (commit `a53601e`) quá yếu. `MapGen\lichking.py` lấy lại bản trước đó (commit `2c609b5`): bỏ `LK_Hit` và giới hạn sát thương mỗi lần cast (100/190/280, R 600), Mens Imperium trở lại công thức cũ (cộng cấp, không nhân). Vẫn **bỏ Contages Insanctus** khỏi danh sách học (`DROPPED`, luật Q/W/E + R).

### Varian mạnh hơn một chút
- **Chỉ số gốc**: STR/AGI/INT 24/14/16 → **27/16/18**, mỗi cấp 2,8/1,6/1,6 → **3,2/1,8/1,8**, giáp 2 → **4**.
- **Q Charge**: 75/125/175 → **100/175/250**, sóng xung kích 75/130/200 → **90/160/240** mỗi làn, hồi chiêu 12 → **10** giây.
- **W Heroic Strike**: 80/160/240 → **100/190/280** + STR, hồi chiêu 7 → **6** giây.
- **E Blade Fury**: tỉ lệ 15/20/25% → **20/25/30%**, đòn chém 40/80/120 → **60/110/160**, tốc đánh 10/15/20% → **15/20/25%**.
- **R Twin Blades of Fury**: 10 nhát × 50 → **10 × 70** (700), Fury +40% → **+50%** tốc đánh trong 20 giây.
- File: `MapGen\varian.py`.
- 12 map + TestSandbox build lại; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Map: gấp đôi gỗ của mọi cây, relic giảm nửa giá
- **Gỗ x2**: người chơi thấy vẫn ít gỗ. Lượng gỗ của một cây chính là máu của nó (mặc định 50). Giờ mọi loại cây trên map có **100 máu = 100 gỗ** (`war3map.w3b` mới, `TREE_LUMBER` trong `MapGen\build_map.py`). Tổng gỗ trên map gấp đôi mà không thêm cây (đường đi, căn cứ giữ nguyên). Cùng với cây sinh đôi ngày 02/12, gỗ giờ gấp 4 lần so với cuối tháng 11. Cây cũng cần đánh lâu gấp đôi mới đổ.
- **Relic giảm nửa giá**: cả **22 relic** (I050-I059, I150-I159, Heart of the Migdol Golem, Core of Ragnaros) giảm một nửa vàng và gỗ, ví dụ Crown of the Titan King 4500 / 600 → **2250 / 300**, Heart of the Migdol Golem 6000 / 1000 → **3000 / 500** (`MapGen\objects.py`).
- 12 map + TestSandbox build lại; `verify.py` ALL OK; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Xavius quay lại bản trước commit 59e323a
- Người chơi thấy Xavius sau 2 lần giảm ngày 02/12 (commit `d02e6cc`) lại quá yếu. `_aiw_src\kx_data.py` lấy lại đúng bản của commit `a53601e` (lần chuẩn hóa đầu): Q 4/5/6 mỗi đồng minh, đếm tối đa 5, bán kính 500 (+50/giây); W 20 làn × 12/22/32, tầm 1000; R 15 giây, 12 mỗi hạt (~720); vùng ban đêm 2000, tốc x1,5 / x2, chí mạng đòn đánh ban đêm x3 / x5, hệ số chí mạng x2 / x2,25 / x2,5. Chí mạng ban đêm vẫn chỉ cho đòn đánh (thay đổi của `a53601e`, nằm trong `kx_code.j`).
- Bản sửa Fel Sacrifice của Keleseth (commit `59e323a`) **giữ nguyên**: commit đó không đụng Xavius.

### Sửa: nội tại Racial Hero không hiện trên hero altar
- `A4R0` Racial Hero được dựng trên `AId1` (ability của item: +giáp). Ability của item **không bao giờ hiện trên command card** của unit, nên hero gọi từ altar trông như không có nội tại này (phần cộng chỉ số theo food vẫn chạy bằng code `LV_RH*`).
- Giờ `A4R0` dựng trên Evasion của quái (`ACev`, 0% né) như Betrayer và Valor: icon hiện ở ô (1,1), tooltip như cũ. `_aiw_src\lv_data.py` (`_racial`).
- Nếu trong game vẫn không thấy, kiểm tra đang mở đúng map: các bản map cũ trùng tên trong `E:\War3\1.31\Warcraft-3-131\Maps\` và `E:\War3\Warcraft-3\Warcraft-3\Maps\AI Wars\` (chưa có AIW / Racial Hero / Yrel mới) đã được chuyển sang `E:\War3\old_maps_backup\` ngày 02/12.
- 12 map + TestSandbox build lại; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

## 2026-12-02

### Hero: Shadow Requiem (W của Xavius) giảm lần 3
- Người chơi thấy W vẫn quá mạnh. `_aiw_src\kx_data.py`: **8 làn** (trước 12), **6/10/14** mỗi làn (trước 10/16/22), tầm **450** (trước 600), độ rộng **80-150** (trước 100-200), sợ **0,4 giây mỗi làn, tối đa 2 giây** (trước 0,6 / 3), hồi chiêu **20 giây** (trước 16). Thường dính 4-5 làn: ~30/50/70 sát thương, sợ ~2 giây.
- 12 map + TestSandbox build lại; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Hero: Xavius giảm thêm lần 2 (sát thương và vùng ảnh hưởng)
- Người chơi thấy Xavius vẫn quá mạnh, sát thương lớn và vùng quá rộng. Giảm cả số lẫn bán kính (`_aiw_src\kx_data.py`):
  - **Lord of the Night / Eternal Night**: vùng gây sợ (Terrified) và vùng Corrupted **2000 → 900**; tốc chạy / đánh ban đêm x1,5 / x2 → **x1,25 / x1,5**; tỉ lệ chí mạng đòn đánh ban đêm x3 / x5 → **x2 / x3**.
  - **Nightmare Feast**: hệ số chí mạng x2 / x2,25 / x2,5 → **x1,75 / x2 / x2,25**.
  - **Q Dark Possession**: bán kính 500 (+50/giây) → **300 (+20/giây)**, tối đa 500 thay vì 1000; sát thương **3/4/5** mỗi đồng minh mỗi giây (trước 4/5/6), hồi mana 10/15/20 → **4/6/8**. Cấp 3 tối đa ~250.
  - **W Shadow Requiem**: 20 làn → **12 làn**, tầm 1000 → **600**, độ rộng 125-350 → **100-200**, **10/16/22** mỗi làn (trước 12/22/32); sợ 0,9 giây mỗi làn, tối đa 6 → **0,6, tối đa 3** giây.
  - **R Dark Matter**: 15 → **10 giây**, vùng hút 400 → **300**, **10** mỗi hạt: khoảng 40 hạt, ~400 cho cả lần dùng (trước ~720).
- Tooltip tự sinh theo số mới. 12 map + TestSandbox build lại; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Sửa: Fel Sacrifice (Q của Keleseth) hiến tế được mọi unit của mình
- Lỗi: Q dùng skill gốc **Dark Ritual**, mà engine chỉ cho Dark Ritual nhắm unit **undead**, dù danh sách mục tiêu đã đặt khác (danh sách gốc của Dark Ritual cũng không có "undead": giới hạn này cài cứng trong game).
- Giờ Q dùng skill gốc **Channel** (lệnh `darkritual`, không trùng lệnh `channel` của R Skull of Gul'dan), nhắm **mọi unit của mình trừ hero**, kể cả máy móc và unit triệu hồi; code tự giết unit bị hiến tế (hiệu ứng Dark Ritual) rồi cộng máu và mana như trước. Tooltip sửa theo. AI vẫn ra lệnh `darkritual` như cũ.
- Code: `_aiw_src\gd_data.py` (A0P1), `gd_code.j` (`GD_Sacrifice`). 12 map + TestSandbox build lại; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Hero: chuẩn hóa sát thương skill của Lich King và Xavius
- Lý do: hai bộ skill này lấy từ spellpack / map skill, gây sát thương cao hơn hẳn mặt bằng chung. Mốc chung lấy theo skill của hero Blizzard cùng cấp: skill thường cấp 1/2/3 khoảng **100/190/280** lên một mục tiêu mỗi lần dùng, ult khoảng **600**.
- **Lich King** (`MapGen\lichking.py`):
  - Sửa lỗi công thức trong spellpack gốc ở **Mens Imperium**: sát thương mỗi 0,03 giây là `0,21 + (0,09 + cấp)` thay vì `0,21 + 0,09 × cấp`, nên cấp 3 hút tới ~110 máu/giây. Giờ là ~16 máu/giây ở cấp 3.
  - Mọi sát thương của 4 skill đi qua hàm mới `LK_Hit`: **mỗi lần dùng gây tối đa 100/190/280 cho mỗi mục tiêu** (Q Distortion Wave, W Distort Reality, E Mens Imperium theo cấp) và **600** (R Northrend's Wrath), tính trong khung thời gian của skill (7/11/13/13 giây). Công thức, timer và linh hồn ngẫu nhiên của spellpack giữ nguyên, chỉ chặn tổng. Tooltip mỗi cấp có thêm dòng "Most damage to one target per cast".
- **Xavius** (`_aiw_src\kx_data.py`, `kx_code.j`):
  - Q Dark Possession: **4/5/6** sát thương mỗi giây cho mỗi đồng minh trong cầu (trước 15/20/25), đếm **tối đa 5** đồng minh / kẻ địch (trước 10). Cấp 3 tối đa ~300 (trước tới ~2 500).
  - W Shadow Requiem: **12/22/32** mỗi làn (trước 40/80/120). Thường dính ~8 làn: ~100/180/260 (trước tới 2 400 khi đứng sát).
  - R Dark Matter: **12** mỗi hạt (trước 90), khoảng 60 hạt trong 15 giây: ~720 cho cả lần dùng (trước ~5 400).
  - Nightmare Feast: ban đêm (Lord of the Night x3, Eternal Night x5) chỉ còn tăng tỉ lệ chí mạng của **đòn đánh thường**; skill dùng tỉ lệ gốc 8/12/16%. Tooltip ghi rõ. `gd_data.py` (Betrayer của Keleseth) sửa theo dòng chí mạng mới.
- 12 map + TestSandbox build lại; jasscheck 0 lỗi; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Map: vàng chia đều, hồ mana = hồ máu, gấp đôi cây, 5 cổng dịch chuyển, bảng tìm đường AI mới (cả 12 map)
- **Vàng chia đều.** Việc 30/11 đổi mỏ phụ ("natural") thành hồ mana làm 1/3 căn cứ có hồ ngay cửa, các căn cứ khác không có gì, còn vàng trên map dồn vào vài vùng (Frostfall: vàng trong 60 ô quanh căn cứ từ 45 nghìn tới 110 nghìn; Great River: căn cứ ở góc 40 nghìn, căn cứ giữa 85 nghìn). Giờ **mọi căn cứ có lại mỏ phụ, với một nửa lượng vàng cũ**: mỗi căn cứ đúng **31 nghìn** (mỏ chính 20 nghìn + mỏ phụ 11 nghìn). Mỏ tranh chấp (đồi, terrace, front, treasure, giữa map, căn cứ trống) giữ nguyên. Số mỏ: Great River 27 → 39, map 18 căn cứ 25 → 43, Frozen Crown 23 → 39, Four Realms 21 → 33.
- **Hồ mana = hồ máu.** Mỗi map **4 hồ mana + 4 hồ máu** (trước: 6-8 hồ mana và 2 hồ máu; Four Realms 4 hồ máu, 0 hồ mana). Hồ không còn đặt ở căn cứ: hồ mới nằm trên đất trung lập cách căn cứ 20-55 ô, ưu tiên gần giữa map (chỗ hai phe tranh nhau), đối xứng giữa hai phe, có quái canh như hồ cũ.
- **Gấp đôi cây.** Mỗi cây có thêm một cây sinh đôi ở phía bên kia của chính ô 128×128 của nó: số cây gấp đôi (Great River 21 nghìn → 42 nghìn; doodad trong map 25 058 → 46 115), số cây khai thác được ngay gấp khoảng 1,8-2 lần (Great River 4 538 → 8 112), mà rừng **giữ nguyên hình dạng**: không đường, căn cứ, dốc hay mỏ nào bị bít thêm. Map nặng thêm khoảng 0,3-0,4 MB.
- **5 cổng dịch chuyển** (Way Gate, học cách đặt của Icecrown Glacier của Blizzard: 4 cổng trên 2 trục qua tâm, mỗi cổng dẫn tới đúng chỗ cổng đối diện):
  - **Bắc ↔ Nam** trên trục dọc, **Đông ↔ Tây** trên trục ngang, khoảng nửa đường từ tâm ra mép map, đối xứng như map.
  - **Cổng giữa** gần tâm map nhất có thể, dẫn tới **1 trong 4 cổng ngẫu nhiên** (đổi đích mỗi giây).
  - Cổng đứng giữa khoảng trống 7×7 (lính đi vòng được), cách căn cứ ≥ 24 ô, cách mỏ ≥ 9 ô, tránh lối mòn / cầu / chỗ lội. Great River: cổng Bắc / Nam lệch sang bờ để không chắn cầu đất; Four Realms: 4 cổng ra khỏi vùng biên giữa các vương quốc. Cổng hiện trên minimap.
- **Điểm khởi đầu** tính lại theo layout mới; `verify.py` giờ kiểm tra thêm: mọi điểm đi tới được và không có cây trong 5,5 ô, **mọi căn cứ cùng 31 nghìn vàng**, có đủ 5 cổng, số hồ mana = hồ máu, khoảng cách tới cổng gần nhất (24-107 ô tùy căn cứ).
- **Bảng tìm đường của AI** (`Nav_Rows` của lớp AI Commander, lưới 30×30): trước đây là bảng ghi sẵn từ layout cũ. Giờ MapGen **tính lại mỗi lần build** (`MapGen\nav.py`) theo cây, nhà, nước, vách đá và cổng mới, ghi vào `_aiw_src\cm_layer\nav\`: nút đặt ở ô đi tới được gần điểm lưới nhất, hai nút kề nối nhau khi đi bộ được với quãng ≤ 1,6 lần đường thẳng. Lưu ý: lớp AIW không chạy phần dựng đường của AI Commander (`Nav_Work`), nên quân của máy đi theo tìm đường của engine, và theo cách engine xử lý Way Gate thì quân tự đi qua cổng khi đường qua cổng ngắn hơn. **Chưa kiểm chứng trong game.**
- Code: `MapGen\layout.py` (`rebalance_mines`, `balance_fountains`, `place_gates`, `double_trees`; gọi ở đầu `plan_creeps`, cây ở cuối `variants.make`), `script_gen.py` (`WG_Shuffle`, tạo cổng trong `CreateNeutralPassiveBuildings`), `minimap.py`, `nav.py`, `build_map.py`, `verify.py`.
- 12 map + TestSandbox build lại (backup tự cập nhật); `verify.py` **ALL OK** cả 12 map; `jasscheck` 0 lỗi; **pjass `Parse successful` cả 13 map**. **Chưa test trong game.**

### Gộp lại cách build: MapGen trên máy này là gốc, backup luôn theo MapGen
- **Phát hiện**: 12 map build ngày 01-02/12 (trên máy không có MapGen) đi từ `backup_before_aiw` **cũ** (trước 30/11), nên **mất các thay đổi MapGen ngày 30/11**: Yrel kiểu Taric (map còn Divine Storm cũ), phân bố lại mỏ vàng (map còn 39/43 mỏ, chỉ 2 hồ mana), Lich King bỏ Contages Insanctus, Zovaal Unbound đổi STR/INT, Fount of the Eternal không hồi chiêu. Riêng TestSandbox (vá thẳng) vẫn giữ.
- Build lại 12 map + TestSandbox **từ MapGen trên máy này** qua đủ các lớp (cm_layer → AIW kèm Varian, cấp 20, upkeep, Kyrestia / Xavius, Racial Hero, Soul Binder, Gul'dan). So với map đã commit, cả 12 map chỉ khác đúng các thay đổi 30/11 ở trên (script, `w3u` H0YR / H0LK / H0ZU, `w3a` A0J1-A0J9, `w3t` I160, mỏ, trại quái đặt lại theo mỏ, minimap, mô tả số mỏ); mọi khối mới giữ nguyên.
- `backup_original\` và `backup_before_aiw\` cập nhật từ bản build này; thêm `backup_before_aiw\(4)TestSandbox.w3x`. Từ nay `build_map.py` / `testmap.py` **tự chép lại hai backup** sau mỗi lần build thành công (đường ra mặc định), để máy khác build từ backup luôn có đủ thay đổi của MapGen.
- Đã thử đường của máy khác: `install_all.py ..\backup_before_aiw` cho **12 map + TestSandbox giống từng byte** với bản build từ MapGen.
- **TestSandbox**: `_aiw_src\build_sandbox.py` chạy cm_layer → `vw_sandbox` → `lv_sandbox` → `kx_sandbox` → `gd_sandbox`; `testmap.py` gọi tự động, `install_all.py` cũng build sandbox khi thư mục nguồn có `(4)TestSandbox.w3x`. Không còn vá tay. So với sandbox đã commit, bản mới có thêm `VW_Stats` (cộng chỉ số Soul of Mankind theo food, bản vá tay chưa có) và tooltip "không hồi chiêu" của Fount.
- `cm_layer`: bản ghi object giờ lưu thêm thay đổi theo từng trường (`set` / `unset` trong `objects.json`). Khi MapGen đổi một bản ghi mà lớp cũng đổi, hai bên được **gộp** (trước: bản của lớp đè hết, mất tooltip "không hồi chiêu" của I160).
- `jasscheck` 0 lỗi cả 13 map; **pjass thật** (`E:\War3\1.31\Warcraft-3-131\x86\JassHelper\pjass.exe`, với `ref_131`) báo `Parse successful` cho cả 13 map. **Chưa test trong game.**

### Prince Keleseth nhận bộ skill của Gul'dan + nội tại Betrayer
- Bộ skill thiết kế cho Gul'dan được đưa cho **Prince Keleseth** (`H0KL`, Hall of the Dead). Keleseth **giữ nguyên** tên, danh hiệu "Darkfallen Prince", model, icon, giọng và chỉ số; chỉ đổi mô tả hero, 4 skill và thêm nội tại. (Bản build đầu trong ngày đổi luôn thành Gul'dan với model gốc của game; đã bỏ theo ý người chơi.) Tooltip ghi "Keleseth"; skill R vẫn tên **Skull of Gul'dan**.
- **Betrayer** (nội tại, ô (1,1) của command card, icon Critical Strike): quân và hero đồng minh (của mình và đồng minh) trong **1200** quanh Keleseth có **x2 tỷ lệ chí mạng** và **+30% sát thương chí mạng** (hệ số x2,0 thành x2,3). Khi mục tiêu là **night elf** (tộc của unit hoặc tộc của người chơi sở hữu nó) thì gấp đôi: **x4 tỷ lệ, +60%**. Làm bằng cách ghi lại `Ocr1` / `Ocr2` của skill chí mạng của unit lúc nó bắt đầu đòn đánh (Blademaster, Deathrose, các soul của Alexstrasza có chí mạng; danh sách `CRIT_ABILS`, build dừng nếu map có skill chí mạng mới chưa liệt kê), trả về số gốc khi ra khỏi vùng; chí mạng bằng code của Xavius (Nightmare Feast) cũng được nhân. **Unit không có chí mạng thì không được gì** (x2 của 0 vẫn là 0).
- **Tăng sức mạnh (lần 2, theo yêu cầu: bộ skill còn yếu so với các tướng sửa gần đây).** Các mục Q/W/E/R bên dưới là số của lần đầu; số hiện tại:
  - Q Fel Sacrifice: hồi **60/80/100%** máu còn lại của con lính (trước 40/60/80%), hồi chiêu **9 giây** (trước 12).
  - W Fel Flame: **120/220/330** sát thương (trước 75/140/210), bán kính nổ **300** (trước 250), **+15%** mỗi lính đồng minh trong **700** (trước +10% trong 600), tối đa **+75%**; hồi chiêu **7 giây** (trước 9), tầm **900**.
  - E Demonic Pact: tối đa **15/22/30** cộng dồn (trước 10/15/20), **+3 sát thương** mỗi cộng dồn (trước +2) và +1% kháng phép, bán kính **1000** (trước 800), giữ **45 giây** mới bắt đầu mất (trước 30).
  - R Skull of Gul'dan: tối đa **8 lính** (trước 6) trong **800** (trước 600), quỷ sống **60 giây** (trước 45), hồi chiêu **120 giây** (trước 150).
  - Quỷ: **Imp** 650 máu, 22–26 sát thương, giáp 2, đánh nhanh hơn (trước 400 máu, 14–16); **Felguard** 1300 máu, 39–46, giáp 5, chém lan (trước 850, 25–30, giáp 3); **Infernal** 2400 máu, 69–82, giáp 8, to hơn (trước 1500, 49–60, giáp 6). Tooltip Skull ghi luôn chỉ số 3 con quỷ.
  - Betrayer không đổi.
- **Q Fel Sacrifice** (Dark Ritual gốc): chọn một lính **của mình** (không hero, không máy móc) và hiến tế; Keleseth hồi **40/60/80%** máu còn lại của con lính, vừa vào máu vừa vào mana. 25 mana, hồi 12 giây, tầm 800. Phần mana gốc của Dark Ritual đặt về 0, code cộng cả hai.
- **W Fel Flame** (Flame Strike gốc, bỏ sát thương và hiệu ứng lửa cam): phóng quả cầu lửa xanh tới vùng chọn, nổ gây **75/140/210** sát thương phép cho mọi kẻ địch trong **250**. Mỗi lính đồng minh (của mình hoặc đồng minh, không tính hero/nhà) trong **600** quanh Keleseth cộng **+10%**, tối đa 5 lính (**+50%**); có chữ "+30%"... bay lên trên đầu khi cast. 100/110/120 mana, hồi 9 giây, tầm 800.
- **E Demonic Pact** (nội tại): mỗi lính đồng minh (của mình hoặc đồng minh; không tính hero, nhà, ảo ảnh) chết trong **800** quanh Keleseth cho 1 cộng dồn **Fel**, tối đa **10/15/20**; mỗi cộng dồn **+2 sát thương, +1% kháng phép** (2 ability ẩn `A5G1`, `A5G2`). 30 giây không có lính chết gần đó thì cộng dồn **mất dần 1 cái mỗi giây**. Keleseth chết thì mất hết. Chữ "Fel 7" bay lên mỗi lần nhận.
- **R Skull of Gul'dan** (Channel gốc, cấp 6): hiến tế tối đa **6 lính của mình** gần nhất trong **600** (không hero, không unit triệu hồi, không công nhân, không máy móc); mỗi con biến thành quỷ **45 giây** theo cấp: cấp 1–2 **Imp** (400 máu), 3–4 **Felguard** (850 máu, chém lan), 5+ **Infernal** (1500 máu, giáp 6, kháng phép, Immolation). Quỷ không tốn food, là unit triệu hồi (Dispel / Purge giết được). 150 mana, hồi 150 giây. Không có lính nào để hiến thì cast bị huỷ trước khi tốn mana và hiện dòng báo.
- **Cách hiểu đã chọn** (đổi được trong `gd_data.py` / `gd_code.j`): Skull chỉ lấy lính **của người dùng Keleseth**, không lấy lính đồng minh (tránh máy cùng phe ăn mất quân của người chơi); Fel Flame và Demonic Pact thì tính cả lính đồng minh. Các con số đề bài không ghi (mana, hồi chiêu của Fel Flame, bán kính nổ, mana của Skull, chỉ số 3 con quỷ) là do mình đặt.
- **Máy chơi Keleseth**: W nằm trong bảng AI Commander (`flamestrike`, ném vào kẻ địch gần nhất). Q và R do `GD_AI` dùng mỗi 0,5 giây: Skull khi có ≥4 kẻ địch trong 900 và ≥4 lính hợp lệ quanh mình; Fel Sacrifice khi máu < 50% hoặc mana < 25% lúc đang đánh, chọn lính của mình có nhiều máu nhất (unit triệu hồi được ưu tiên).
- Code: `_aiw_src\gd_data.py` (mọi con số, tooltip tiếng Anh, object data, sửa bảng AI), `gd_code.j`, `gd_early.j`, `gd_globals.j`; nối vào map bằng `patch_guldan()` trong `patch_map.py` (12 map) và `gd_sandbox.py` (TestSandbox). Các trigger cũ của Keleseth (Shadow Corruption khi đánh, Blood Feast) không còn được đăng ký.
- 12 map build lại từ `backup_before_aiw`: so với bản trước chỉ khác `war3map.j`, `war3map.w3a`, `war3map.w3u`, và trong w3a/w3u chỉ khác các bản ghi skill / quỷ mới; bản ghi `H0KL` chỉ khác mô tả (`utub`) và nội tại (`uabi`). TestSandbox vá thẳng. **pjass thật** báo `Parse successful` cho cả 13 map. **Chưa test trong game.**

### Sửa lỗi map không vào được (lỗi script không có thông báo)
- `kx_code.j` có cả biến global `integer KX_Tick` lẫn `function KX_Tick` (timer 1 giây). JASS không cho trùng tên giữa biến và function: pjass báo `KX_Tick already defined as variable`, còn game 1.31 từ chối script và quay về menu mà không hiện tên lỗi. Lỗi có từ khối Kyrestia / Xavius, nên cả 12 map và TestSandbox đều dính.
- Đổi tên function thành `KX_Second`. 12 map build lại từ `backup_before_aiw`, TestSandbox vá thẳng script; **pjass thật** (`JassHelper\pjass.exe`) báo `Parse successful` cho cả 13 map.
- `MapGen\jasscheck.py` trước đây không bắt lỗi trùng tên này (vì vậy build báo 0 lỗi). Giờ nó báo `function X has the same name as a global` / `global X has the same name as a function`. Nên đặt `AIW_PJASS` khi build để kiểm bằng pjass thật.

### Alexstrasza: Soul Binder ở cấp 10
- Lên **cấp 10**, Alexstrasza tự có skill **Soul Binder** (không tốn skill point hay soul point): nút `A4B0` nằm **trong Soul Codex**, ô (3,1), phím **B** (command card ngoài đã kín 12 ô). Dưới cấp 10 nút bị ẩn bằng `SetPlayerAbilityAvailable`; lên 10 thì hiện và có dòng báo cho người chơi. Tooltip tiếng Anh. Mốc cấp là `SB_LEVEL` trong `lv_data.py` (bản đầu là cấp 20, hạ xuống 10 theo ý người chơi).
- Dùng skill: mọi soul đã đánh thức trong codex (Fire, Water, Life, Death, Shadow, Void, cùng Al'Akir của Soul of Light) mà chưa có bản "bound" còn sống thì **xuất hiện quanh cô theo rank hiện tại, không có thời hạn** và không tính vào giới hạn 3 soul. Dùng lại để **gọi lại các soul đã chết**. Hồi chiêu **60 giây**, **100 mana** (`SB_CD`, `SB_MANA` trong `lv_data.py`).
- **Chia sát thương**: từ lần dùng đầu tiên, mỗi đòn Alexstrasza nhận bị chia đều cho cô và các bound soul còn sống: còn 7 soul thì mỗi bên nhận 1/8, còn 6 soul thì 1/7... Phần của soul bị trừ thẳng vào máu (không qua giáp lần nữa, không gây thêm sự kiện sát thương); soul hết máu thì chết (kẻ địch không được tính mạng giết).
- Học thêm rank sau khi đã bind (soul point của các cấp sau): bound soul tự đổi sang rank mới trong vòng 1 giây, giữ tỉ lệ máu. Dùng Tome of Retraining: bound soul mất rank thì biến mất.
- Máy tự dùng Soul Binder khi hồi chiêu xong và có soul chưa được gọi hoặc đã chết.
- Bound soul **không biến mất khi Alexstrasza chết** (chỉ Al'Akir vẫn theo luật cũ: chết cùng cô, quay lại khi cô hồi sinh). Các skill gọi soul có thời hạn vẫn dùng được như trước, độc lập với bound soul.
- Code: `_aiw_src\sb_code.j` (chèn trước `AX_Init`, `SB_Init()` gọi ở cuối `AX_Init`), object data `_soul_binder()` và `soul_binder_script()` trong `lv_data.py`; gọi từ `patch_map.patch_script` và `lv_sandbox.py`.
- 12 map build lại, TestSandbox vá thẳng (như mục Racial Hero), `jasscheck` **0 lỗi**. **Chưa test trong game**: chưa thử việc nút trong spellbook ẩn/hiện theo `SetPlayerAbilityAvailable`, và thứ tự với các trigger sát thương khác (ví dụ chí mạng của Xavius chạy sau thì phần của Alexstrasza bị nhân mà phần của soul thì không).

### Nội tại "Racial Hero" cho mọi hero gọi từ altar
- 16 hero altar (Paladin, Archmage, Mountain King, Blood Mage, Blademaster, Far Seer, Tauren Chieftain, Shadow Hunter, Death Knight, Lich, Dreadlord, Crypt Lord, Demon Hunter, Keeper of the Grove, Priestess of the Moon, Warden) luôn có nội tại **Racial Hero** (ability `A4R0`, icon Attribute Bonus, ô (1,1) của command card, tooltip tiếng Anh). Hero lấy từ tavern và hero custom không có. Ảo ảnh cũng không có.
- Hiệu ứng: **+0,2 chỉ số chính cho mỗi food đang dùng** của người sở hữu (+1 cho mỗi 5 food, làm tròn xuống; 300 food = **+60**). Cộng thẳng vào chỉ số gốc bằng `SetHeroStr/Agi/Int`, theo dõi phần chênh lệch mỗi giây, nên tăng hoặc giảm theo food, kể cả khi hero đang chết.
- Hero được nhận khi vào map (huấn luyện ở altar, máy và người như nhau) và hero có sẵn lúc khởi tạo.
- Code: khối `LV_RH*` trong `_aiw_src\lv_code.j` (hashtable `LV_HT` khóa 2 = bonus đã cộng), object data `_racial()` trong `lv_data.py` (`RH_FOOD = 5`, phải khớp với `LV_RHEach`), global `group LV_RH` trong `patch_map.py` và `lv_sandbox.py`.
- 12 map build lại từ `backup_before_aiw`, `jasscheck` **0 lỗi**. TestSandbox **không build lại được từ MapGen trên máy này** (thiếu thư mục model `MAPGEN_MODELS`), nên được vá thẳng: thay khối `lv_code.j` cũ trong script và thêm `A4R0`, `jasscheck` 0 lỗi. **Chưa test trong game.**

### Dọn git: bỏ AIW-build-kit, zip và file sinh ra khi build
- Bỏ `AIW-build-kit\` (bản sao của `_aiw_src`, phải đồng bộ tay) và `AIW-build-kit.zip`: mọi máy dùng `git clone`, nên không cần gửi zip. `BUILD.md` mục 4b đổi thành hướng dẫn clone. Mục "Đồng bộ AIW-build-kit" ngay bên dưới chỉ còn là lịch sử.
- `_aiw_src\last_war3map.j` và `last_sandbox.j` (script vá, ghi lại mỗi lần build, mỗi lần đổi hàng nghìn dòng) thôi nằm trong git và vào `.gitignore`; file cục bộ vẫn được sinh như cũ.

### Đồng bộ AIW-build-kit
- `AIW-build-kit\_aiw_src` chép lại đủ 67 file git đang theo dõi của `_aiw_src` (trước thiếu `vw_data.py`, `vw_globals.j`, `tools\w3o.py`... nên kit không build được từ bản Varian; thiếu `assets\`, `vendor_assets.py`, `build_one.py`, `cm_layer\`), cùng `BUILD.md` và `CHANGELOG.md`. `AIW-build-kit.zip` làm lại từ kit (69 file, trước là 29 file từ 30/11).
- Build thử 12 map từ chính kit: cả 284 file bên trong mỗi map giống hệt map trong repo (model lấy từ `assets\` của kit).
- `BUILD.md` thêm mục 4b: kit là gì và cách chép lại sau mỗi lần sửa `_aiw_src\`.

### Kyrestia: đánh lan, nội tại Guardian, khảo nghiệm của Xavius và thăng hoa
- **Đánh lan**: mọi đòn đánh và skill của Kyrestia gây thêm **50%** sát thương (sát thương thực nhận của mục tiêu chính) cho mỗi kẻ địch khác trong **250** quanh mục tiêu, tối đa 10 kẻ mỗi lần. Phần lan từ skill (Hammers Wrath, các cú dậm của Blessed Hammer) không trúng địch kháng phép, và mỗi unit chỉ nhận **tối đa 1 lần mỗi 0,48 giây** — để skill diện rộng *rộng ra* chứ không nhân sát thương theo số quân đứng gần nhau. Đánh thường lan không giới hạn. Không lan khi đánh nhà.
- **Guardian** (nội tại, ô (1,1) của command card): khi có **lính đồng minh** (không tính hero; quân mình và quân đồng minh) đứng trong **700** quanh Kyrestia thì cô được **+2 giáp**.
- **Lên cấp 10**: **Xavius the Nightmare Lord** (bản copy Neutral Hostile của hero, cấp 10, học đủ Q/W/E x3 + R, **x2 Str/Agi/Int, x2 máu, x2 mana**) xuất hiện cách cô ~400 và tấn công; nó tự dùng Dark Matter, Shadow Requiem, Dark Possession khi hồi xong (và vẫn có Lord of the Night, chí mạng). Kyrestia chết giữa chừng thì Xavius rút, quay lại khi cô hồi sinh.
- **Hạ được Xavius → thăng hoa**: chỉ số chính **x1,3** (phần cộng theo dõi mỗi giây nên đi theo cấp và các bonus khác), Guardian thành **Divine Guardian**: bán kính **1000**, **+5 giáp, +2 sát thương**, và mọi lính đồng minh trong vùng được **Bathed in Light** (vầng sáng trên đầu): mỗi đòn đánh của lính đốt mục tiêu **20% sát thương đòn đó mỗi giây trong 3 giây** (làm mới, không cộng dồn).

### Xavius: bộ skill mới, Lord of the Night, khảo nghiệm của Kyrestia và sa đọa
- Bộ skill mới (viết lại bằng JASS thuần từ 3 map trong `Skill\`; giữ id `A0H1..A0H4` nên bảng hero và AI vẫn khớp):
  - **Q Dark Possession** (Almia): quả cầu bóng tối tại điểm chọn, bán kính 500 lớn thêm 50/giây, kéo dài 5 / 7,5 / 10 giây. Mỗi kẻ địch trong cầu mất **15 / 20 / 25 máu mỗi giây cho mỗi đồng minh** trong cầu, mỗi đồng minh hồi **10 / 15 / 20 mana mỗi giây cho mỗi kẻ địch** trong cầu (đếm tối đa 10 unit mỗi bên; bản gốc không giới hạn, và có lỗi hồi đầy mana — đã sửa). Mana 100/110/120, hồi 14/13/12 giây, tầm 900.
  - **W Shadow Requiem** (Daffa): 20 làn sóng bóng tối xoay ra tới 1000, rộng dần 125 → 350; mỗi làn gây **40 / 80 / 120** sát thương chuẩn một lần cho mỗi kẻ địch nó chạm và **gây sợ 0,9 giây, cộng dồn** (tối đa 6 giây — bản gốc không giới hạn): unit bị sợ chạy lung tung. Mana 125/140/155, hồi 16 giây.
  - **E Nightmare Feast** (bị động, mới): đánh thường **và** skill có **8 / 12 / 16%** cơ hội chí mạng **x2 / x2,25 / x2,5** (số tím nổi lên); **+2 sát thương cho mỗi kẻ địch đang sợ hãi** trong 2000 (sợ vì màn đêm hoặc vì Shadow Requiem).
  - **R Dark Matter** (Quilnez): khối vật chất tối tại điểm chọn trong 15 giây, **hút mọi kẻ địch trong 400** vào tâm và bắn hạt bóng tối đuổi theo các unit bị bắt, mỗi hạt **90** sát thương. Mana 200, hồi 120 giây, tầm 800.
- **Lord of the Night** (nội tại, ô (1,1)): **ban đêm** Xavius **x1,5 tốc chạy và tốc đánh**, tỉ lệ chí mạng **x3** (kể cả skill); mọi **hero và unit địch trong 2000** bị **Terrified** (buff có icon Howl of Terror): **-20% tốc chạy và tốc đánh, -1 sát thương**.
- **Lên cấp 10**: **Kyrestia the Firstborne** (bản copy Neutral Hostile, cấp 10, đủ skill, x2 chỉ số/máu/mana) xuất hiện và tấn công; nó dùng Gods Blessing khi dưới 50% máu, Silent Shout để lao tới, Hammers Wrath, Blessed Hammer (và vẫn có đánh lan, Guardian). Xavius chết giữa chừng thì cô rút, quay lại khi hắn hồi sinh.
- **Hạ được Kyrestia → sa đọa**: to **x1,2**, thân tối màu tím, **lửa tím** ở hai tay và ngực, chỉ số chính **x1,3**; nội tại thành **Eternal Night**: ban đêm **x2 tốc chạy và tốc đánh**, chí mạng **x5**, Terrified mạnh hơn (**-30%, -2 sát thương**) trong 2000, và **lính đồng minh** (quân mình và đồng minh, **không tính hero**) trong 2000 bị **Corrupted**: **x2 sát thương**, giáp bị cắt **về 0** (theo dõi mỗi giây). Corrupted cũng chỉ có hiệu lực ban đêm, như cả nội tại.
- `war3mapMisc.txt` thêm **`MaxUnitSpeed=700`** (mặc định 522), để x2 tốc chạy của Eternal Night không bị chặn. Tên key lấy theo gameplay constant, chưa kiểm chứng trong game.
- Model import từ `Skill\` (thư mục này bị gitignore; thiếu thì spell dùng model có sẵn của game): `BlackHoleSpell.mdx` (cầu Dark Possession), `BlackHole.mdx` + `DeathWave.mdx` (Dark Matter) vào `war3mapImported\KX\`, kèm 2 texture riêng của chúng (đổi đường dẫn bên trong model sang `war3mapImported\KX\` để không đè `Textures\Blue_Glow2.blp` của game), icon `BTN_EyeOfShadows` cho Dark Matter.
- Code: `_aiw_src\kx_code.j`, `kx_globals.j`, `kx_data.py` (mọi con số + object data, sinh `KX_Data`), `patch_kx()` trong `patch_map.py`, `kx_sandbox.py` cho TestSandbox (chạy sau `vw_sandbox.py` và `lv_sandbox.py`). Id mới: ability `A5K0..A5K5`, `A5X0..A5X5`, `A5XA/A5XB` (cắt giáp), `A5XD/A5XE/A5XF` (sát thương theo số kẻ sợ hãi), buff `B5X0`. Bảng AI của máy: W của Xavius thành `thunderclap` (dùng khi địch trong 450), R thành `channel` nhắm điểm (tầm 800).
- `install_all.py`: không có pjass thì kiểm script bằng `MapGen\jasscheck.py` thay vì bỏ qua.
- Chi tiết vận hành (sau khi rà soát code):
  - Ảo ảnh (Mirror of Vanity...) của Kyrestia/Xavius không gọi khảo nghiệm và không mang nội tại.
  - Boss khảo nghiệm tự biến mất nếu hero của nó không còn (ví dụ người chơi rời trận).
  - Mọi unit chết đều được dọn hiệu ứng và dữ liệu của khối này, kể cả unit nổ tung.
  - Mỗi pha của tick 1 giây và tick 0,04 giây chạy trong thread riêng, để trận 6v6 đông quân không chạm giới hạn thao tác của JASS.
  - Shadow Requiem giữ đúng kiểu của bản gốc: mỗi làn chỉ trúng một unit một lần, nhưng unit đứng gần Xavius bị nhiều làn trúng (ở sát tâm có thể trúng cả 20 làn).
- Máy build không có Python, pjass và `Model\`: đã cài Python 3.12. Kiểm tra trước khi sửa: build lại từ `backup_before_aiw` cho **nội dung giống hệt** map đã commit (chỉ khác phần nén MPQ do khác phiên bản zlib). `GodEmperor.mdx` được lấy lại từ chính map đã commit vào `Model\Emperor of Mankind\`.
- 12 map + TestSandbox build lại, `jasscheck` **0 lỗi**; so với bản trước chỉ khác `war3map.j`, `.w3a`, `.w3u`, `.w3h`, `.imp`, `war3mapMisc.txt` và 7 file import mới. pjass chưa chạy, **chưa test trong game**.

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
