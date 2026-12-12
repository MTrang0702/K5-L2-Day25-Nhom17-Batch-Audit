# Ghi chú script · Nhóm Nhom17

Bản nháp sau lần chạy đầu `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv`, **trước khi mở box**. Sau T4, P2 bổ sung cảnh báo nào được xác nhận, bị bác bỏ, hoặc script bỏ sót (mục 4).

## 1. Quy tắc đo cả lô bắt được gì, với ngưỡng nào

Ngưỡng lấy từ `audit_plan.md` (đã push 12:28). Mọi chỉ số tính theo class trong từng lô, chỉ box trong 50 m, và so với **trung vị cùng class ở 5 lô còn lại**. Chỉ gắn cờ class có n ≥ 15 (yaw: n ≥ 10 box có Car trong 8 m).

| Quy tắc | Mã | Chỉ số | Ngưỡng gắn cờ |
|---|---|---|---|
| `batch_rule_ground` | L-Z | trung vị `(z − h/2) − ground_z` | \|·\| > 0,20 m và chênh lô khác > 0,15 m |
| `batch_rule_base` (starter, có thêm điều kiện chéo lô) | L-Z | trung vị `z − h/2` | lệch REF_BASE > 0,25 m và chênh lô khác > 0,15 m |
| `batch_rule_size` | L-SIZE | trung vị dài / rộng / cao | một cạnh lệch > 10 % so với lô khác |
| `batch_rule_xy` | L-XY | trung vị (tâm điểm LiDAR quanh box − tâm box), bỏ điểm mặt đất, nới footprint 0,6 m | > 0,25 m và chênh lô khác > 0,15 m |
| `batch_rule_yaw` | L-YAW | tỉ lệ box lệch yaw > 135° so với Car gần nhất ≤ 8 m | ≥ 0,30 và ≥ 2 × lô khác |
| `batch_rule_box_flags` | (không gắn cờ) | tỉ lệ E2 / E3 / E6 | chỉ để chọn box soi |

Mỗi cảnh báo ghi kèm tham số sửa gợi ý (`suggest_dz_*`, `suggest_scale_*`, `suggest_dx_*`/`suggest_dy_*`, `suggest_dyaw_*`) = chênh với trung vị các lô khác.

Tự kiểm trên 6 lô giả có cài lỗi (Car nâng 0,5 m; Car dài × 1,25; Cyclist quay ngược; Car dịch x + 0,5 m): bắt đúng 4/4, 2 lô sạch không cờ; gợi ý sửa dz −0,50, scale_l 0,791, dyaw π, dx −0,48; sau `fix_lot.py` chạy lại thì hết cờ cả 6 lô.

Kết quả trên 6 lô thật (lần chạy đầu):

| Lô | Cờ | Số đo chính | Đánh giá trước khi soi |
|---|---|---|---|
| lo6 | L-Z (`ground`, `base`) | base − ground: Car +0,518 (n = 117) so với +0,079; Cyclist +0,555 (n = 56) so với +0,116; tỉ lệ E2 0,70 | mạnh, gợi ý dz −0,44 |
| lo4 | L-SIZE (`size`) | Car dài 3,54 / rộng 1,49 / cao 1,27 so với 4,04 / 1,74 / 1,50 (n = 135); trong Bảng 4.3: 0,00 so với 0,57 | mạnh, gợi ý scale ≈ 1,14 / 1,17 / 1,17 |
| lo1 | L-XY (`xy`) | Car: gợi ý dx −0,19, dy +0,35 (n = 131); Cyclist: dx −0,13, dy +0,33 (n = 69) | vừa: hai class cùng hướng |
| lo2 | L-SIZE (`size`), L-XY (`xy`) | Cyclist cao 1,48 so với 1,75, rộng 0,78 so với 0,70 (n = 30), trong bảng 0,53 so với 0,97; Car dx −0,28 (n = 59) | yếu: lô khác cảnh (có Truck/Bus, ít Car); Car lô này lại gần kích thước chuẩn README hơn |
| lo3 | không | Cyclist quay ngược 0,41 so với 0,23 (chưa tới 2 ×) | cần soi kiểm L-YAW |
| lo5 | không | mọi chỉ số gần lô khác | L-NONE, soi 1 box ngẫu nhiên |

## 2. Cảnh báo nhầm đã thấy (lô nào, vì sao)

- **lo1 L-Z và lo4 L-Z từ `batch_rule_base` (nghi nhầm).** Quy tắc starter so đáy Cyclist với số tuyệt đối −1,56 m: lo1 −1,18, lo4 −1,14. Nhưng so với mặt đất quanh box, Cyclist lo1 +0,209 và lo4 +0,213, chỉ chênh ~0,10 m so với các lô khác (+0,116) nên `batch_rule_ground` không gắn cờ. Độ cao đáy tuyệt đối thay đổi theo mặt đường từng cảnh, nên không kết luận L-Z ở lo1, lo4 nếu chưa có view bên xác nhận.
- lo2 L-XY Car (dx −0,28): lô có cảnh khác, LiDAR chỉ thấy mặt gần nên tâm điểm lệch về phía cảm biến; chênh chỉ 0,29 m, cần soi trước khi tin.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **Hướng ngược đầu–đuôi khi không có Car gần** (yaw rule chỉ xét box có Car trong 8 m): soi ảnh camera ở lo3 (Cyclist 0,41) và lô bất kỳ có Cyclist đi riêng.
- **Class ít box** (Pedestrian 5–14, Truck 11, Bus 4 mỗi lô): dưới n tối thiểu nên không gắn cờ; ghi phiếu lỗi nếu thấy khi soi.
- **Lỗi class sai (E4), occluded sai (E8), thiếu box (E5)**: script không đo; chỉ bắt khi mở box.
- **Độ lệch giống nhau ở mọi lô** (ví dụ Car trung vị dài ~4,0 m, ngắn hơn chuẩn 4,42 m ở 5/6 lô): so chéo lô không bắt được vì đó là đặc điểm model → đưa vào báo cáo lỗi model, không gắn cờ lô.

## 4. Sau T4 (P2 điền)

- Cảnh báo được xác nhận: lo1 có 3 box Car E2 riêng lẻ (đáy ~0 so với median peer Car -1,699) đã sửa bằng `--only --dz`; lo2 `L-SIZE` ở Cyclist được xác nhận (median w 0,78/h 1,48 so với peer 0,70/1,75; trong Bảng 4.3 0,53 so với 0,97) và đã sửa cả lớp bằng `scale-w 0,888` / `scale-h 1,188 --keep-base`; lo3 `L-YAW` Cyclist được P3 xác nhận bằng camera (tỉ lệ 0,41 tuy chưa đạt 2× peer 0,23) và đã sửa `dyaw=pi`, P4 xác minh OK; lo4 `L-SIZE` Car do P4 sửa scale 3 cạnh.
- Cảnh báo bị bác bỏ / chưa đủ bằng chứng cả lô: lo1 `L-Z` từ `batch_rule_base` vẫn nghi nhầm ở Cyclist (đáy tuyệt đối lệch nhưng `base-ground` chỉ ~+0,2 và chênh lô khác ~0,10); lo1/lo2 `L-XY` mới chỉ có vài box lệch lớn, chưa thấy cùng hướng đủ để kết luận cả lô; 3 Car lo2 nghi E7 bị bác bỏ sau khi xem `points_in` (lệch ~+1,6 m cùng hướng mặt nhìn LiDAR/một phía xe, không kết luận lỗi tâm).
- Lỗi script bỏ sót: script bỏ sót lo3 `L-YAW` trên Cyclist vì tỉ lệ 0,41 chưa đạt 2× peer 0,23; chỉ khi mở camera mới bắt được. lo6 `L-Z` vẫn là cờ mạnh nhất còn lại (`suggest_dz=-0,44`) chờ sửa/xác minh. Các cờ còn lại sau sửa (`lo1 L-Z/L-XY`, `lo2 L-XY`, `lo4 L-Z`) là yếu/nghi nhầm, chờ quyết định T6.
