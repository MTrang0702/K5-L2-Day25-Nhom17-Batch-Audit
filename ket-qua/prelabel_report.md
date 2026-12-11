# Pre-label có tiết kiệm công không · Nhóm Nhom17

Frame Day 24 đã đo: `s02f10` (lô L4 ở Day 24; frame không thuộc 6 lô Day 25 nên không trừ ngân sách 40) · pre-label: PointPillars Day 14 với `d14_148/best_config.json` → `local/t1_pp.json` (16 box) · bản v1: snapshot cuối Day 24 `r2_L4_K2.csv`, lọc frame `s02f10` → `local/day24_v1.csv` (27 box) · bản CSV sau khi sửa 10 box đầu (`pp_id` 0–9) trên CVAT job 3: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost <a> <b> --frame s02f10`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 15 | 1 | 0 | 0 | 0,5 |
| pre-label → Day 24 v1 | 13 | 3 | 0 | 11 | 12,5 |
| bản bạn sửa → Day 24 v1 | 14 | 2 | 0 | 11 | 12,0 |

Vẽ mới toàn bộ tốn 1 × số box (27 theo v1). Sửa pre-label đến mức v1 tốn 12,5, tiết kiệm được 53,7 % so với vẽ mới. Khi xử lý 10 box đầu (`pp_id` 0–9 = `p1`–`p10`) trên CVAT job 3, giữ nguyên 7 box, hạ đáy 3 box bị lệch mặt đất (`p3` `dz = −0,323 m`, `p7` `dz = −0,224 m`, `p10` `dz = −0,232 m`; theo ngưỡng > 0,30 m của `prelabel.py cost` chỉ `p3` tính là 1 lần sửa, công 0,5). Sau bước này, phần lệch còn lại so với v1 là 12,0 (gồm 2 box lệch đáy nằm ngoài 10 box đầu: `p11` `dz = −0,664 m`, `p14` `dz = +0,618 m`, và **11 vật có thật bị model bỏ sót**: 2 Bus `#185` ở 18,1 m và `#186` ở 38,5 m, 6 Car `#173/#175/#177/#180/#181/#184`, 2 Pedestrian `#176/#183`, 1 Cyclist `#179` ở 9,1 m).

`checks.py` Day 24 (luật guideline v1) trên pre-label: 7/16 box có cờ — E2 (`R_DAY`, đáy lệch mặt đất) ở `p3, p7, p10, p11, p14`; E7 (`R_CENTER_OFFSET`) ở `p2, p5`. Một lỗi `checks.py` bắt được: đáy `p3` (Car, 12,2 m) bay cao hơn mặt đường 0,355 m (`E2 · R_DAY`) và `p11`/`p14` lệch > 0,6 m · Một lỗi nó bỏ sót: toàn bộ 11 vật thiếu box (`E5`, gồm 2 Bus `#185` ở 18,1 m và `#186` ở 38,5 m vì PointPillars không có lớp Bus, cùng Cyclist `#179` ở 9,1 m); ngoài ra 2 cờ `E7` ở `p2` (34,2 m) và `p5` (21,2 m) là cờ nhầm do LiDAR chỉ quét 1 mặt xe.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---:|---|
| s02f10 | p1 (`pp_id=0`) | Car | 0,95 | Gần xe (11,0 m), 718 điểm LiDAR, kích thước 4,23 × 1,86 × 1,42 m trong Bảng 4.3, khớp v1 `dc = 0,000 m`, không cờ `checks.py` |
| s02f10 | p8 (`pp_id=7`) | Car | 0,86 | Gần xe (11,3 m), 1 055 điểm LiDAR, kích thước 4,46 × 1,82 × 1,48 m, tâm và đáy trùng khít v1 (`dc = 0,000 m`) |
| s02f10 | p4 (`pp_id=3`) | Car | 0,90 | Khoảng cách trung bình (27,8 m), 263 điểm LiDAR, kích thước 4,23 × 1,83 × 1,68 m, giữ nguyên không cần sửa ở v1 (`dc = 0,000 m`) |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---:|---|
| s02f10 | p3 (`pp_id=2`) | Car | 0,90 | Dù điểm tin cậy cao (0,90, 1 019 điểm ở 12,2 m), đáy bay cao +0,355 m (`E2 · R_DAY`) và chiều dài 3,67 m hơi ngắn hơn Bảng 4.3 (3,8 m) |
| s02f10 | p11 (`pp_id=10`) | Car | 0,76 | Ở 29,1 m chỉ còn 40 điểm, đáy bay cao +0,664 m (`E2 · R_DAY`), kích thước 3,46 × 1,58 × 1,35 m nhỏ hơn chuẩn Bảng 4.3 ở cả 3 cạnh |
| s02f10 | p14 (`pp_id=13`) | Pedestrian | 0,60 | Ở 24,7 m chỉ có 21 điểm, đáy tụt sâu −0,618 m so với mặt đất (`E2 · R_DAY`), độ tin cậy thấp nhất trong nhóm vật được giữ |

Tôi tin model ở **lớp Car trong khoảng < 25 m có `pp_score ≥ 0,85` và ≥ 200 điểm LiDAR** (trên `s02f10`, 8/9 Car đầu tiên không cần xóa hay đổi tâm ngang/yaw, khớp v1 trong 0,00–0,22 m, ngoại trừ độ cao đáy ở `p3` cần rà `E2`) vì đám điểm dày giúp ước lượng tâm ngang và hướng ổn định; ngược lại không tin ở **độ cao đáy (`E2`)**, **lớp nhỏ/xa > 25 m** (`p11, p14` lệch > 0,6 m), và **khả năng phủ đủ vật (`E5`)** khi model bỏ sót 11/27 vật thật (gồm 2/2 Bus và 1 Cyclist chỉ cách 9,1 m).
