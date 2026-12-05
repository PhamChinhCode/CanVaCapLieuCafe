# Máy cấp liệu và cân định lượng cà phê: hướng dẫn in, lắp và chạy

![Lắp ráp tổng](img/tong_hop.png)

## 1. Nguyên lý

1. Cốc tự trôi trên máng vào dốc 24°. Vành đĩa chặn cốc lại; khi hốc quay tới, cốc trượt qua mép bậc cao 7 mm rồi rơi vào hốc. Con đẩy phía sau cũng tự trượt theo trọng lượng, không dùng dây thun.
2. Động cơ M1 quay đĩa từng bước 90°, đưa cốc tới trạm rót.
3. Động cơ M2 quay trục vít đẩy bột cà phê rơi vào cốc. **Toàn bộ bộ cấp liệu** (M2, thân, nắp, phễu, trục vít, bột) treo trên loadcell 1 kg. Khối lượng giảm đi chính là khối lượng đã rót.
4. Đĩa quay tiếp, hai thanh dẫn hướng cố định đưa cốc ra máng dốc 26° xuống khay. Thanh trong (chi tiết 06) cong từ gần tâm đĩa tới vách máng; thanh ngoài in liền với khay tròn 04. Khay chứa được 3 cốc.

## 2. Thay đổi so với bản phác thảo

| Bản phác thảo | Vấn đề | Bản này |
|---|---|---|
| Cổ trục vít Ø9,2 phải luồn qua ổ Ø7,6 | Không lắp được | Thân và nắp tách đôi, kẹp cổ trục từ hai phía |
| Cửa nạp Ø14 | Bột đọng vòm, tắc | Miệng vào trục vít 20 × 20 mm nằm sát cánh vít, loe dần lên cổ phễu 28 × 28 mm; vách phễu dốc 60°; cửa xả 27 × 30 mm |
| Tấm đế một mảnh | Quá khổ bàn in | Hai nửa ghép mộng |

### Trục vít thật và buồng bao (v6)

![Mặt cắt buồng trục vít](img/buong_truc_vit_v6.png)

| Kích thước trục vít | Giá trị (mm) | Nguồn |
|---|---|---|
| Đường kính ngoài | 35,5 | đo |
| Vành đầu / cổ trục / thân / tổng dài | 3 / 4,5 / 103 / 111,3 | đo |
| Hai đoạn vát | 0,4 mỗi đoạn | phần dư chia đôi |
| Đường kính vành đầu / cổ trục / lõi | 10,0 / 8,0 / 9,8 | **ước lượng từ ảnh, ±0,3** |
| Bước vít, số vòng | 23,7; 4 vòng | ước lượng từ ảnh |
| Lỗ truyền động ở mặt đầu | Ø5,4, hai mặt phẳng cách 3,8, sâu 7,8 | **giả định theo mẫu cũ, chưa đo** |

| Buồng bao (14 + 15) | Giá trị (mm) |
|---|---|
| Lòng buồng | Ø37,5, hở 1 mm mỗi bên |
| Ổ đỡ cổ trục | Ø8,4, dài 4,1; rơ dọc trục khoảng 0,3 mỗi phía |
| Ổ đỡ đầu tròn ở vách trước (mới) | Ø10,4, có rãnh 4 mm phía dưới cho bột rơi ra |
| Cửa xả | 27 × 30 |

Cổ trục thật chỉ dài 4,5 mm nên không tự giữ thẳng được trục; ổ đỡ ở vách trước giữ đầu còn lại.

**Trước khi in 14, 15, 18:** đo đường kính cổ trục, đường kính vành đầu, đường kính lõi ở đầu tròn và lỗ truyền động, rồi sửa `NECK_D`, `COLLAR_D`, `RIB_D`, `SOCK_D`, `SOCK_F`, `SOCK_L` trong `src/params.py` nếu khác.

### Hai cảm biến hồng ngoại E18-D80NK (v9)

![Vị trí hai cảm biến hồng ngoại](img/cam_bien_hong_ngoai_v9.png)

| | Báo cốc ở cửa xả | Báo vị trí đĩa |
|---|---|---|
| Giá đỡ | 21, nằm trong tháp 12 | 20, bắt trên thanh gạt 06, trục giá hướng vào tâm đĩa |
| Hướng chiếu | Ngang, qua cửa sổ của tháp và khe trên vành khay | Từ trên xuống mép hốc đĩa |
| Có vật | Cốc cách 50 mm | Mặt đĩa cách 50 mm |
| Không có vật | Vật gần nhất cách khoảng 99 mm | Đế máy cách khoảng 130 mm (sàn khay đã khoét lỗ 37 × 26, xoay theo giá) |
| Chỉnh vị trí | Nới 4 vít M3, trượt tới/lui ±8 mm | Nới 2 vít M3, trượt theo rãnh cung quanh tâm đĩa ±5° (±6 mm) |
| Chỉnh khoảng cách | Vặn 2 đai ốc M18 | Vặn 2 đai ốc M18 |

**Chỉnh độ nhạy** bằng vít nhỏ ở đuôi cảm biến. Đặt vật vào thì đèn phải sáng, lấy vật ra thì đèn phải tắt; chỉnh về giữa hai ngưỡng đó, khoảng 7–8 cm. Cốc và đĩa màu đen phản xạ kém nên khó bắt; đĩa nên in màu trắng.

**Vị trí đĩa:** khi đĩa quay tới trạm dừng, cảm biến chuyển từ có sang không. Ở vị trí giữa rãnh, mép hốc nằm ngay giữa chùm tia lúc đĩa dừng nên tín hiệu có thể chập chờn. Trượt giá về phía máng ra 3–5° để tín hiệu chuyển sớm khoảng 3–4°, rồi cho PLC chạy thêm một số xung cố định tới đúng tâm.

**Đọc báo cốc khi đĩa đứng yên.** Lúc đĩa quay, vành đĩa đi ngang trước cảm biến.

**Điện:** E18-D80NK dùng nguồn **5 V**, ngõ ra NPN cực thu hở (có vật = kéo xuống 0 V). Không cấp 24 V và không nối thẳng vào ngõ vào 24 V của S7-1200; dùng nguồn 5 V riêng và module cách ly quang 5 V → 24 V. Kiểm tra màu dây theo nhãn của cảm biến.

Từ bản v9, máy chỉ còn hai cảm biến này. Hai cảm biến từ M12 dưới khay đã bỏ, cùng với lỗ lắp trên khay 04, 4 lỗ cờ thép dưới đĩa 05 và hốc long đền dưới đáy cốc 11. Đĩa và cốc đã in theo bản v8 vẫn dùng được; khay v8 cũng dùng được nhưng nên dán kín hai lỗ thừa.

## 3. In 3D

**Bàn in tối thiểu 220 × 220 mm** (khay tròn 198 × 219 mm, nên bật skirt thay vì brim). File STL đã xoay sẵn đúng tư thế in, không cần xoay lại.

Thiết lập chung: đầu in 0,4 mm, lớp 0,2 mm, 4 đường viền, infill 25 % (gyroid). PLA đủ để thử; nên dùng PETG cho 14, 17, 18 vì nằm gần động cơ nóng. Nhựa in thường không đạt chuẩn tiếp xúc thực phẩm, nên chỉ dùng bột để thử nghiệm, không uống.

| File STL | SL | Kích thước khi in (mm) | Ghi chú |
|---|---|---|---|
| 01_de_trai | 1 | 124 × 208 × 8 | |
| 02_de_phai | 1 | 178 × 208 × 8 | |
| 03_chan_do_khay | 4 | 26 × 26 × 66 | |
| 04_khay_tron | 1 | 198 × 219 × 28 | Mặt sàn và thanh dẫn ngoài phải nhẵn, cốc trượt trên đó |
| 05_dia_quay | 1 | 160 × 160 × 18 | |
| 06_thanh_gat | 1 | 91 × 78 × 14 | Mài nhẵn mặt cong tiếp xúc cốc, hoặc dán băng trơn (PTFE) |
| 07a_mang_vao | 1 | 165 × 60 × 22 | Dán băng PTFE lên mặt trượt |
| 07b_mang_ra | 1 | 62 × 60 × 22 | |
| 08_con_day_coc | 1 | 40 × 72 × 26 | In đứng trên đáy; khoang hở phía trên để bỏ đai ốc |
| 09_gia_do_mang_vao | 1 | 104 × 92 × 32 | In nằm nghiêng |
| 10_khay_chua | 1 | 114 × 124 × 85 | Infill 10–15 %, nhịp cầu 22 mm ở đáy |
| 11_coc | 4 | Ø50 × 55 | |
| 20_gia_hong_ngoai_dia | 1 | 52 × 39 × 37 | Giá cảm biến báo đĩa. In nằm trên gân |
| 21_gia_hong_ngoai_coc | 1 | 26 × 37 × 24 | Giá cảm biến báo cốc. In đứng trên tấm có lỗ |
| 12_thap_do | 1 | 117 × 84 × 85 | In nằm trên vách trước; infill 40 % vì đỡ loadcell |
| 13_dem_loadcell | 1 | 26 × 18 × 3 | Infill 100 % |
| 14_than_cap_lieu | 1 | 150 × 62 × 47 | |
| 15_nap_cap_lieu | 1 | 113 × 62 × 34 | Nhịp cầu khoảng 20 mm. Mài nhẵn miệng 20 × 20 và phần loe |
| 16_pheu | 1 | 108 × 108 × 94 | In úp ngược. Mài nhẵn mặt trong để bột trượt |
| 17_khop_noi | 1 | Ø20 × 31 | Infill 100 % |
| 18_then_keo | 2 | 16 × 5 × 3,5 | Infill 100 %; một cái dự phòng |
| 19_truc_vit | 0 | Ø35,5 × 111,3 | **Đã có chi tiết thật, không cần in.** Nếu in lại thì cần support, lớp 0,12–0,16 mm, infill 100 % |

Nhựa ước tính khoảng 1–1,3 kg cho cả máy (tính từ thể tích, chưa cắt lớp thật).

In thử trước **17 và 18**, lắp với trục vít thật để kiểm tra độ rơ của then, rồi mới in các chi tiết lớn.

## 4. Linh kiện mua

| Linh kiện | SL | Ghi chú |
|---|---|---|
| NEMA 17, thân 40 mm, trục Ø5 | 2 | Mô-men giữ từ 0,4 N·m |
| Loadcell thanh 1 kg, 80 × 12,7 × 12,7 mm | 1 | 2 lỗ M4 và 2 lỗ M5, cách 15 mm. **Đo con thật trước khi in 12, 13, 14.** Lỗ dài bù được loại 75–80 mm |
| Cảm biến hồng ngoại E18-D80NK kèm 2 đai ốc M18 | 2 | 5 V, NPN |
| Module cách ly quang 5 V → 24 V | 2 kênh | Nối E18-D80NK vào PLC |
| Driver bước cho NEMA 17 | 2 | Nhận xung 24 V, hoặc thêm điện trở nếu ngõ vào là 5 V |
| Đai ốc thép M8 | 4–6 | Bỏ vào khoang con đẩy cho tới khi cả con đẩy nặng khoảng 55 g (40–70 g) |
| Băng PTFE (Teflon) dán | 1 cuộn | Mặt máng vào, bậc rơi và sàn khay ở ngõ vào |

**Bu lông**

| Loại | SL | Vị trí |
|---|---|---|
| M3×8 lục giác chìm | 4 | M1 vào khay tròn |
| M3×10 lục giác chìm | 10 | 4 cho M2 vào thân cấp liệu, 2 cho giá 20, 4 cho giá 21 |
| M3×16 lục giác chìm | 8 | 6 cho nắp (kèm 6 đai ốc), 2 cho thanh gạt |
| M3×12 đầu côn + đai ốc | 4 | Chốt máng vào và máng ra |
| M3×10 đầu côn | 6 | 4 cho máng vào và giá đỡ, 2 cho máng ra và khay |
| M3×6 | 2 | Giữ phễu. Không dùng dài hơn vì sẽ lòi vào đường bột |
| Vít trí M3×6 + đai ốc | 4 | 2 cho đĩa quay, 2 cho khớp nối |
| M4×12 lục giác chìm | 4 | Tháp đỡ |
| M4×16 lục giác chìm | 8 | 4 chân, 2 giá đỡ máng, 2 loadcell |
| M4×12 + 1 đai ốc | 1 | Vít chặn quá tải. Không dùng M4×16: đầu vít chạm thân cảm biến báo cốc |
| M4×16 đầu côn | 4 | Khay tròn vào chân |
| M5×20 lục giác chìm | 2 | Loadcell vào tháp |

Các vít máng, phễu, vít trí và đai ốc không được vẽ trong file lắp ráp.

## 5. Thứ tự lắp

1. **Đế:** đặt 01 và 02 vào mộng, bắt 4 chân 03 từ dưới lên. Hai chân bên trái kẹp luôn mối ghép. Nên thêm keo epoxy ở mộng.
2. **Tháp:** bắt 12 lên đế bằng 4 vít M4×12.
3. **Khay:** bắt M1 dưới khay 04 (M3×8, đầu vít chìm dưới mặt sàn), rồi bắt khay lên 4 chân bằng vít đầu côn. Không để đầu vít nhô lên sàn.
4. **Đĩa:** lắp đĩa 05 lên trục M1, chừa khe 2 mm với sàn, siết vít trí.
5. **Thanh gạt 06**, máng vào 07a với giá 09, máng ra 07b với khay 10.
6. **Con đẩy 08:** bỏ đai ốc M8 vào khoang rồi cân, chỉnh tới khoảng 55 g. Đặt lên máng vào, sau cốc cuối. Nặng quá thì cốc trong hốc bị đè nghiêng, nhẹ quá thì cốc cuối không vào hết hốc.
7. **Bộ cấp liệu:** bắt M2 vào thân 14, lắp khớp 17 và then 18. Đặt trục vít vào nửa dưới, đậy nắp 15, siết 6 vít M3×16 vừa tay. Quay tay phải nhẹ.
8. **Loadcell:** bắt đầu M5 lên tháp. Bắt đầu M4 vào thân cấp liệu qua miếng đệm 13. Mũi tên trên loadcell hướng xuống.
9. **Chặn quá tải:** vặn vít M4 tới khi cách đáy loadcell khoảng 0,3 mm, cố định bằng keo khóa ren loại nhẹ.
10. **Cảm biến hồng ngoại:** lắp sau khi đã siết vít loadcell và chỉnh vít chặn quá tải, vì cảm biến che lối vặn. Bắt cảm biến vào giá 21 rồi đưa giá vào tháp từ phía sau, vặn 4 vít M3×10 từ ngoài. Bắt cảm biến còn lại vào giá 20, đặt lên thanh gạt 06, vặn 2 vít M3×10.
11. Lắp phễu 16. Dây của M2 phải **võng và mềm**, cố định vào tháp, không được kéo bộ cấp liệu.

## 6. Tải trên loadcell

| Thành phần | Khối lượng |
|---|---|
| Bộ cấp liệu khi rỗng (gồm M2 ≈ 280 g) | khoảng 530–650 g |
| Bột xay, phễu đầy (khoảng 0,38 g/cm³) | khoảng 155 g |
| **Tổng** | **khoảng 690–810 g / 1000 g** |

Không nén bột trong phễu. Bột bị nén vừa nặng hơn vừa dễ đọng vòm.

## 7. Điện và PLC S7-1200

- CPU phải có ngõ ra **transistor** (DC/DC/DC). Ngõ ra relay không phát xung được.
- Hai trục PTO: M1 (đĩa) và M2 (trục vít). Với 1600 xung/vòng, một bước đĩa là 400 xung, trục vít 60 vòng/phút là 1600 Hz.
- **Không nối loadcell thẳng vào PLC** vì tín hiệu chỉ vài mV. Ngõ analog tích hợp của CPU cũng thô: 10 bit trên 1 kg là khoảng 1 g mỗi nấc, không đủ cho liều 10 g. Nên dùng:
  1. bộ chuyển đổi loadcell có RS485 Modbus RTU, hoặc
  2. module cân SIWAREX WP231, hoặc
  3. bộ khuếch đại 0–10 V với module analog 13 bit trở lên (khoảng 0,25 g mỗi nấc).

**Trình tự điều khiển**

| Bước | Hành động | Điều kiện chuyển |
|---|---|---|
| 0 | Tìm gốc: quay chậm đĩa tới khi cảm biến báo đĩa chuyển **có → không**, rồi chạy thêm số xung bù | Xong xung bù |
| 1 | Đĩa quay 90° trong 1,6 s, tăng giảm tốc êm | Xong xung, và cảm biến báo đĩa đã chuyển có → không trong lượt quay. Nếu không thấy: báo lỗi trượt bước, về 0 |
| 2 | Đĩa đã dừng, đọc cảm biến báo cốc | Có cốc → 3, không có → 1 |
| 3 | Chờ 0,5 s, lưu khối lượng đầu W0 | |
| 4 | Rót nhanh 60 vòng/phút | Còn thiếu ≤ 3 g |
| 5 | Rót chậm 18 vòng/phút | Còn thiếu ≤ lượng bù (ban đầu 0,9 g) |
| 6 | Dừng, chờ 0,8 s, ghi W0 − W | → 1 |

**Chống kẹt (ở bước 4 và 5):** nếu trục vít đã quay 1,2 vòng mà cân giảm chưa tới 0,15 g, cho vít lùi 0,5 vòng ở 60 vòng/phút, rồi quay tiến nhanh bù lại 0,5 vòng và rót tiếp. Đếm theo số vòng, không đếm theo giây: ở tốc độ chậm, 1,5 s chỉ được 0,45 vòng nên vít sẽ lùi mãi không tiến.

**Mồi vít:** sau khi đổ bột lần đầu, quay vít khoảng 3–4 s cho tới khi bột ra cửa xả, rồi bỏ phần bột đó đi.

Báo lỗi khi: rót quá 40 s (hết bột hoặc tắc), bộ cấp liệu dưới mức bột tối thiểu, hoặc đã ra 3 cốc mà khay chưa được lấy. Không châm thêm bột khi đang ở bước 3–6.

**Hiệu chuẩn:** lấy số 0 khi phễu rỗng, đặt quả cân 100 g vào phễu rồi chỉnh hệ số. Rót thử 10 cốc, cân lại bằng cân tiểu ly, rồi chỉnh lượng bù theo sai số trung bình.

## 8. Kết quả mô phỏng

![Mô phỏng](img/mo_phong.png)

**Bản hiện tại, trục vít thật Ø35,5 (trong video):** bột xay vừa (độ dính 2), 3 cốc được 10,24 / 10,79 / 10,53 g, mỗi cốc 3–4,5 s; lượt thứ hai 10,21 / 10,32 / 10,09 g. Không kẹt, không vãi. Bước vít lớn hơn nên rót hơi dư, nên đặt lượng bù ban đầu khoảng 0,9 g thay cho 0,6 g. Video và mô phỏng này chạy trước khi thêm cảm biến hồng ngoại.

**Ảnh hưởng của độ dính.** Bảng này chạy trước đó với trục vít cũ Ø34 và miệng 18 × 18 mm; miệng 20 × 20 mm chỉ mới thử ở độ dính 2. Bột được mô phỏng bằng khoảng 5.000–7.500 viên cỡ 3 mm, mỗi viên đại diện một cụm bột, có ma sát và lực dính. Biên dạng lấy từ chính chi tiết CAD. Mức đặt 10 g. "Độ dính" là lực dính giữa hai viên chia cho trọng lượng một viên.

| Độ dính | Miệng 18 × 18 | Miệng 28 × 28 (để so sánh) |
|---|---|---|
| 2 | 10,36 / 10,06 / 10,08 g, mỗi cốc 4–5,5 s | |
| 3 | 10,07 / 10,02 / 9,87 g, mỗi cốc 5–7 s | |
| 4 | Chảy chậm, sát ngưỡng kẹt: cốc đầu 9,56 g, mất 14 s | 10,50 / 11,45 / 10,40 g |
| 5 | **Kẹt**, bột đọng vòm ở miệng | 9,90 / 9,84 / 10,03 g |

- Nên dùng bột xay vừa hoặc thô, khô, tơi; hoặc vật liệu thay thế ít kết dính. Bột mịn, ẩm hoặc bị nén có thể đọng vòm.
- Chưa đo bột thật để biết độ dính của nó. **Thử nhanh:** in 14, 15, 16, lắp với trục vít thật, đổ bột của bạn và quay vít bằng tay. Nếu phễu đầy mà 3–4 vòng không ra bột thì cần mở rộng miệng: sửa `MOUTH` trong `src/params.py` thành 27.9 rồi chạy `python build.py`, chỉ in lại nắp 15.
- Không có bột vãi ra ngoài cốc trong các lượt trên.

**Cốc tự trôi vào đĩa và ra khay** (máng vào 24°, bậc rơi 7 mm, con đẩy 55 g). Tiêu chí đạt: cốc đứng thẳng, đúng tâm ở trạm rót và ra tới khay.

| Hệ số ma sát | 3 cốc | 4 cốc |
|---|---|---|
| 0,1 | 3/3 | chưa thử |
| 0,2 | 3/3 | 4/4 |
| 0,25 | 3/3 | chưa thử |
| 0,3 | 3/3, mô-men đĩa 0,03 N·m | 4/4 |
| 0,35 | **Kẹt** ở ngõ vào | chưa thử |

Nhựa in trơn nằm quanh ngưỡng này, nên phải dán băng PTFE hoặc mài nhẵn ngõ vào. Bản v4 (máng phẳng, dây thun) chịu được ma sát tới 0,4. 

**Va chạm hình học.** Đĩa 0–90° (bước 5°) và trục vít 0–360° (bước 30°) không chạm chi tiết nào. Khe nhỏ nhất giữa phần treo trên loadcell và phần cố định là 6 mm (chưa tính vít và vít chặn).

**Chưa kiểm chứng:** chưa in và lắp thật, chưa tính độ bền hay độ võng, chưa mô phỏng nhiễu và rung của loadcell, chưa mô phỏng bụi bột lọt vào ổ đỡ cổ trục.

## 9. File

| Đường dẫn | Nội dung |
|---|---|
| `SolidCraft/may_can_cap_lieu_ca_phe_v9.sc` | **Bản hiện tại: bỏ 2 cảm biến từ M12, cảm biến E18-D80NK dùng nguyên mô hình tải về (ren và đai ốc thật).** Lắp ráp có khớp và Motion Study |
| `SolidCraft/may_can_cap_lieu_ca_phe_v8.sc`, `luu_tru_v8/` | Bản v8: giá cảm biến báo đĩa hướng vào tâm, còn cảm biến từ M12 |
| `SolidCraft/may_can_cap_lieu_ca_phe_v7.sc`, `luu_tru_v7/` | Bản v7: giá cảm biến báo đĩa đặt song song máng ra |
| `SolidCraft/may_can_cap_lieu_ca_phe_v6.sc`, `luu_tru_v6/` | Bản v6: trục vít thật Ø35,5 × 111,3 và buồng bao mới, chưa có cảm biến hồng ngoại |
| `luu_tru_v5/` | Mã nguồn, STEP, STL của bản v5 (trục vít Ø34 × 100) |
| `luu_tru_v4/` | Mã nguồn, STEP, STL của bản v4 (máng vào phẳng, con đẩy dây thun) |
| `SolidCraft/may_can_cap_lieu_ca_phe_v5.sc`, `..._v4.sc`, `..._v3.sc`, `..._v2.sc` | Bản cũ: v5 trục vít Ø34; v4 máng vào phẳng; v3 miệng 18 × 18; v2 chưa có thanh dẫn mới |
| `SolidCraft/chu_trinh_chuyen_dong_v7.mp4` | Chuyển động xuất từ SolidCraft (v7; chu trình không đổi ở v8, v9) |
| `STL/`, `STEP/` | File in và file CAD từng chi tiết |
| `sim/mo_phong_hoat_dong.mp4` | Video mô phỏng có bột và cân (v6) |
| `src/params.py` | Kích thước chính; sửa rồi chạy `python build.py` để xuất lại |
| `src/simulate.py`, `src/powder.py` | Mô phỏng cốc và bột (cần `pip install numba`) |

File cũ không còn dùng, có thể xóa: `STL/07_mang_nghieng.stl`, `STEP/07_mang_nghieng.step`, `SolidCraft/linh_kien/11_coc_thanh_pham.step`, `sim/visual/07_mang_nghieng_vao.stl`, `sim/visual/07_mang_nghieng_ra.stl`.

## 10. Nguồn model tải về

| Model | Nguồn | Giấy phép |
|---|---|---|
| NEMA 17 40 mm | FreeCAD-library | CC-BY 3.0, phải ghi nguồn |
| Cảm biến E18-D80NK | Muhammad Rafli Ardiansyah, 2023 (nguyên mô hình, chỉ dời đai ốc dọc ren) | CC-BY 4.0, phải ghi nguồn |
| Loadcell | CameronBrooks11/load-cell-scad, chuyển từ OpenSCAD sang STEP, dùng cấu hình thanh 80 mm của loại 5 kg | MIT |
| Bu lông ISO 4762 | step.parts | Xem trang nguồn |
