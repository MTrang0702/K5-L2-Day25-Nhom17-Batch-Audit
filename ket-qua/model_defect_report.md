# Báo cáo lỗi model · Nhóm Nhom17

## 1. Tóm tắt

Trong 6 lô pre-label 3D (`lo1`–`lo6`, tổng 1.060 box trong bán kính 50 m), nhóm đã xác nhận 4 lỗi hệ thống cả lô và 2 lô sạch: `lo3` (`L-YAW` trên 38 `Cyclist`, script bỏ sót do ngưỡng `2×`, P3 phát hiện trên camera và đã sửa `lo3_fixed.json` với `--dyaw 3.1416`, kéo `reversed_rate_cyclist` từ `0,41` xuống `0,18` → **Release**), `lo4` (`L-SIZE` trên 135 `Car`, đã sửa `lo4_fixed.json` với `--scale-l 1.141 --scale-w 1.168 --scale-h 1.174 --keep-base`, kéo tỉ lệ Bảng 4.3 từ `0,00` lên `0,55` → **Release**), `lo1` (`L-XY` trên `Car`/`Cyclist`, `lo1_fixed.json` mới sửa 3 box lẻ `E2` nên P3 Vòng 3 và QC 5/9 `E7` xác nhận vẫn còn lệch ngang → **Rework**), `lo6` (`L-Z` toàn bộ 3 lớp bay cao `+0,52 m` đến `+0,87 m`, chưa có `lo6_fixed.json`, QC 6/10 `E2` → **Rework**). Hai lô `lo2` (QC 9/10 `OK`, 0 `E7`, 0 `L-SIZE`) và `lo5` (QC không mã lặp > 30%) đều là `L-NONE` → **Release**.

## 2. Lỗi theo class × khoảng cách × batch

Số liệu dạng `số box bị gắn cờ / tổng số box trong bán kính 50 m` (nguồn: `ket-qua/flags.csv` và `data/lo1..lo6/prelabel.json` trước sửa).

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | `flags.csv`, `batch_report.json` |
| lo1 | Cyclist | 7/9 (78%) | 23/35 (66%) | 8/25 (32%) | `flags.csv`, `batch_report.json` |
| lo1 | Pedestrian | 0/1 (0%) | 2/3 (67%) | 4/5 (80%) | `flags.csv`, `batch_report.json` |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | `flags.csv`, `batch_report.json` |
| lo2 | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | `flags.csv`, `batch_report.json` |
| lo2 | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | `flags.csv`, `batch_report.json` |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | `flags.csv`, `batch_report.json` |
| lo2 | Bus | 0/0 (—) | 0/0 (—) | 1/2 (50%) | `flags.csv`, `batch_report.json` |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | `flags.csv`, `batch_report.json` |
| lo3 | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | `flags.csv`, `batch_report.json` |
| lo3 | Pedestrian | 0/0 (—) | 1/3 (33%) | 2/4 (50%) | `flags.csv`, `batch_report.json` |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | `flags.csv`, `batch_report.json` |
| lo4 | Cyclist | 3/4 (75%) | 10/16 (63%) | 1/10 (10%) | `flags.csv`, `batch_report.json` |
| lo4 | Pedestrian | 0/0 (—) | 0/2 (0%) | 2/3 (67%) | `flags.csv`, `batch_report.json` |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | `flags.csv`, `batch_report.json` |
| lo5 | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | `flags.csv`, `batch_report.json` |
| lo5 | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | `flags.csv`, `batch_report.json` |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | `flags.csv`, `batch_report.json` |
| lo6 | Cyclist | 9/9 (100%) | 25/31 (81%) | 6/19 (32%) | `flags.csv`, `batch_report.json` |
| lo6 | Pedestrian | 0/0 (—) | 2/3 (67%) | 2/2 (100%) | `flags.csv`, `batch_report.json` |

**Nhận xét xu hướng theo khoảng cách:**
- Ở các lô sạch hơn (`lo3`), tỉ lệ cờ `Car` tăng mạnh ở vùng xa `30–50 m` (36% so với 13–14% ở `< 30 m`) do điểm LiDAR thưa dần khiến model ước lượng đáy/kích thước kém ổn định hơn.
- Ngược lại, ở các lô lỗi hệ thống (`lo6` `L-Z`, `lo4` `L-SIZE`), tỉ lệ cờ cao đồng đều ở mọi khoảng cách, thậm chí cao nhất ngay vùng gần `< 15 m` (`lo6 Car`: 91%, `lo4 Car`: 61%), chứng tỏ đây là sai lệch hệ thống chứ không phải do LiDAR thưa ở xa.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | cảm biến | `batch_rule_xy`: cả `Car` (n=130, `dx=-0,18, dy=+0,33`) và `Cyclist` (n=69, `dx=-0,13, dy=+0,33`) lệch tâm cùng hướng trên mặt bằng XY; P3 Vòng 3 (`s01f29:p2`, `s03f49:p1`) và QC 5/9 `E7` (`55,6%`) xác nhận lỗi chưa được sửa → **Rework**. |
| lo2 | model *(lỗi lẻ, không lỗi cả lô — `L-NONE`)* | Khác cảnh/nguồn (có `Truck`/`Bus`, không `pp_score`); mẫu QC 10 box đạt **9/10 `OK`** (0 `E7`, 0 `L-SIZE`, chỉ 1 `E3 nhe` ở 47 m) → bác bỏ cờ nhầm, **Release**. |
| lo3 | quy trình | **`L-YAW` trên `Cyclist` (`38` box):** script bỏ sót do `0,41` chưa đạt `2×` peer (`0,23`), P3 mở camera xác nhận `3/3` box gần tâm (`s03f45:p2`, `s05f24:p9`, `s04f59:p14`) ngược 180°; sau sửa `dyaw = 3.1416` (`lo3_fixed.json`), `reversed_rate_cyclist` giảm `0,41 → 0,18`, P4 Vòng 3 khớp `3/3` và QC 12 box 0 lỗi `E1` → **Release**. |
| lo4 | quy trình | **`L-SIZE` trên `Car` (`135` box):** toàn bộ 135 `Car` bị co 3 chiều (`3,54 × 1,49 × 1,27 m` vs peer `4,04 × 1,74 × 1,50 m`, 0% trong Bảng 4.3); P4 xác nhận 3/3 box nhiều điểm (`s04f07:p6`, `s05f09:p5`, `s03f52:p31`) và sửa `--scale-l 1.141 --scale-w 1.168 --scale-h 1.174 --keep-base` (`lo4_fixed.json`) về `4,04 × 1,74 × 1,50 m` (trong bảng `0,55`), QC 9 box 0 lỗi `E3` → **Release**. |
| lo5 | model *(lỗi lẻ, không lỗi cả lô — `L-NONE`)* | Không chỉ số nào vượt ngưỡng (`Car +0,143 m`, `Cyclist +0,026 m`); `Pedestrian` (`n=10 < 15`) bay cao `+0,494 m` là lỗi lẻ; QC 10 box không mã lặp > 30%, 0 lỗi `nang` → **Release**. |
| lo6 | cảm biến | **`L-Z` toàn lô:** `batch_rule_ground` cho thấy cả 3 lớp bay cao cùng chiều (`Car +0,518 m`, `Cyclist +0,555 m`, `Pedestrian +0,873 m`; 91% `Car < 15 m` bị cờ); QC bản gốc có **6/10 `E2`** (4 `nang`, 2 `chinh`), chưa có `lo6_fixed.json` → **Rework**. |

## 4. So với Day 24

Đối chiếu với kết quả Day 24 (nguồn: `ket-qua/gold_report.md` và `member_report_v1.md`, repo Day 24 Nhom36), hai điểm yếu lớn nhất lặp lại hoặc chuyển hóa ở Day 25 như sau:

1. **Đáy box nổi có hệ thống (`E2`):**
   - **Ở Day 24:** Trên pre-label PointPillars r0, trung vị `(đáy − mặt đất)` đạt `+0,39` đến `+0,50 m` ở L1, L3, L4, L5; `194/238` dòng audit vòng 1 (`81,5 %`) là `E2`, và `86/92` lỗi K1 bỏ lọt (`93,5 %`) cũng là `E2`. Sau khi siết ngưỡng `R_DAY` xuống `0,20 m`, lỗi `E2` lọt kiểm giảm từ `194` xuống còn `15`.
   - **Đối chiếu Day 25:** Lô `lo6` có `Car +0,518 m` (`n = 117`) và `Cyclist +0,555 m` (`n = 56`), trong khi các lô khác chỉ quanh `+0,08` đến `+0,12 m`. Đây cùng kiểu lỗi đáy nổi như Day 24, nhưng vì `lo6` lệch rõ so với 5 lô còn lại của cùng model nên được phân loại là **lỗi cả lô (`L-Z`)** và xử lý hàng loạt bằng `--dz`.
2. **Box ma và box xa thưa điểm (`E6`):**
   - **Ở Day 24:** Ở L2, `135/195` box pre-label (`69 %`) phải xóa nên việc dùng pre-label chỉ tiết kiệm `11,4 %` công (so với khoảng `70 %` ở các phần việc khác). Bản khóa v1 vẫn còn `5` box dưới `5` điểm LiDAR ở khoảng cách `27–42 m` (`L4: s02f30 #109, s03f32 #82, #90`; `L5: s01f44 #3353, s04f33 #3429`).
   - **Đối chiếu Day 25:** Tỉ lệ cờ `E6` (`< 5` điểm LiDAR) ở `lo1` là `8,2 %`, ở `lo5` là `5,5 %`. Ngoài ra, một số box `Car` rất ngắn, ít điểm hoặc score thấp ở `lo4` (`s03f52:p27` dài `2,86 m`, `107` điểm, score `0,33`; `s04f07:p22` dài `2,85 m`, `107` điểm; `s05f09:p1` dài `2,43 m`, `161` điểm ở `26 m`) là ví dụ lỗi lẻ/nghi box ma hoặc xe bị che — khác với lỗi cả lô và được tách riêng vào phiếu lỗi `TK-04`.

**Khác biệt chung giữa lỗi người gán (Day 24) và lỗi model (Day 25):** Lỗi người gán ở Day 24 thường rải rác theo từng box hoặc do bỏ sót kiểm góc nhìn bên, còn lỗi model ở Day 25 vừa có sai lệch hệ thống theo lô (`lo6 L-Z`, `lo4 L-SIZE`, `lo1 L-XY`), vừa có thiên lệch cố hữu lặp trên mọi lô (ví dụ `Car` trung vị dài `~4,02 m`, ngắn hơn chuẩn `4,42 m` ở `5/6` lô).

## 5. Chưa xem

- **Box ngoài bán kính 50 m:** Script `batch_checks.py` và phạm vi audit chỉ xét box trong 50 m (bỏ qua 1 box ở `lo1` và 31 box ở `lo2`).
- **Các class dưới ngưỡng cỡ mẫu (`n < 15`):** `Pedestrian` (5–14 box/lô), `Truck` (11 box ở `lo2`), `Bus` (4 box ở `lo2`) không được gắn cờ lô tự động; mới chỉ kiểm tra chọn lọc qua phiếu lỗi hoặc khi soi.
- **Lỗi script không đo được:** `E4` (nhầm class), `E5` (thiếu box vật thật), `E8` (gán sai trạng thái occluded) và `L-YAW` của các `Cyclist` không có `Car` trong bán kính 8 m — chỉ phát hiện được trên tập nhỏ tối đa 40 lượt mở box ở T4 và mẫu QC ở T6.
