# Kế hoạch kiểm định · Nhóm Nhom17

Lập lúc T2, trước khi chạy script đo lô. Dữ liệu đã xem: chỉ số box theo class và số frame (`check_setup.py --counts`): mỗi lô 6 frame; Car 82–142, Cyclist 30–69, Pedestrian 5–14 box mỗi lô; Truck 11 và Bus 4 chỉ có ở lo2.

Quy ước chung cho mọi chỉ số:

- Chỉ xét box trong bán kính ngang 50 m (như `batch_checks.py`).
- Một chỉ số chỉ được dùng cho một class của một lô khi có **n ≥ 15 box** (Cyclist n ≥ 10 cặp). Class dưới ngưỡng (Pedestrian, Truck, Bus) chỉ ghi số, không gắn cờ lô.
- **Đối chiếu chéo:** mỗi chỉ số của lô X so với **trung vị cùng class ở 5 lô còn lại** (leave-one-out). Lỗi cả lô phải vừa vượt ngưỡng tuyệt đối vừa lệch rõ khỏi các lô khác; lệch giống nhau ở mọi lô là đặc điểm của model, ghi vào báo cáo model chứ không gắn cờ lô.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 · L-Z:** Một lô có đáy box của Car (hoặc Cyclist) bị nâng/hạ cùng chiều. Đo trung vị `(z − h/2) − ground_z` theo class (chỉ box có `ground_z`). Gắn cờ nếu |trung vị| > 0,20 m **và** lệch > 0,15 m so với trung vị cùng class ở 5 lô kia. **Bác bỏ** nếu |trung vị| ≤ 0,20 m hoặc chênh với các lô kia ≤ 0,15 m.
- **H2 · L-SIZE:** Một lô có kích thước một class bị co/giãn có hệ thống. Đo trung vị dài, rộng, cao theo class và tỉ lệ box trong Bảng 4.3. Gắn cờ nếu một cạnh có trung vị lệch > 10 % so với trung vị cùng class ở 5 lô kia. Tỉ lệ trong Bảng 4.3 thấp hơn các lô kia ≥ 0,20 là bằng chứng thêm (một phép giãn 10–20 % vẫn có thể nằm trong bảng). **Bác bỏ** nếu mọi cạnh lệch ≤ 10 % so với các lô kia.
- **H3 · L-YAW:** Một lô có tỉ lệ Cyclist (hoặc Car) quay ngược cao bất thường. Đo tỉ lệ box lệch yaw > 135° so với Car gần nhất trong 8 m (cùng frame). Gắn cờ nếu tỉ lệ ≥ 0,30 **và** ≥ 2 × trung vị cùng class ở 5 lô kia. **Bác bỏ** nếu tỉ lệ < 0,30 hoặc < 2 × các lô kia. Trước khi sửa phải xem ảnh camera xác nhận ≥ 2 box.
- **H4 · L-XY:** Một lô có tâm box lệch cùng hướng trên mặt bằng. Đo trung vị vector (tâm điểm LiDAR trong box − tâm box) theo x và y, chỉ box có ≥ 10 điểm. Gắn cờ nếu độ dài vector trung vị > 0,25 m **và** lệch > 0,15 m so với các lô kia. **Bác bỏ** nếu độ dài ≤ 0,25 m hoặc giống các lô kia.
- **H0 · L-NONE:** Lô không vượt ngưỡng nào ở H1–H4 thì coi là không có lỗi cả lô; vẫn soi 1 box ngẫu nhiên (seed `Nhom17`) để kiểm bỏ sót.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Cyclist (Ped/Truck/Bus chỉ ghi) | đáy tham chiếu README (Car −1,74; Cyclist −1,56) | lệch > 0,25 m (tham khảo, starter) |
| Trung vị `(z − h/2) − ground_z` | Car, Cyclist | 0 và 5 lô còn lại | \|·\| > 0,20 m và chênh lô khác > 0,15 m |
| Trung vị dài / rộng / cao | Car, Cyclist | Bảng 4.3 và 5 lô còn lại | lệch > 10 % so với lô khác |
| Tỉ lệ box trong Bảng 4.3 | Car, Cyclist | 5 lô còn lại | bằng chứng thêm khi thấp hơn ≥ 0,20 |
| Vector trung vị (tâm điểm − tâm box) | Car, Cyclist, box ≥ 10 điểm | 5 lô còn lại | > 0,25 m và chênh > 0,15 m |
| Tỉ lệ lệch yaw > 135° so với Car gần nhất ≤ 8 m | Cyclist, Car | 5 lô còn lại | ≥ 0,30 và ≥ 2 × lô khác |
| Tỉ lệ box bị cờ E2, E3, E6 | mọi class | 5 lô còn lại | chỉ để chọn box soi, không gắn cờ lô |

## 3. Ngân sách 40 lần mở box

T1 dùng frame Day 24 nên không tốn lượt của 6 lô.

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 2 | 7 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 2 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 1 | 6 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Các ô là hạn mức, không bắt buộc dùng hết. P3 giữ sổ lượt; mỗi lần mở ghi một dòng `opened=Y`.

Cách rút box:

- Lô có cờ: vòng 2 lấy tối đa 3 box của class bị cờ, có số đo lệch lớn nhất, **mỗi box ở một frame khác nhau**, ưu tiên box ≥ 10 điểm LiDAR trong 30 m.
- Lô không cờ: vòng 2 soi 1 box ngẫu nhiên (Python `random.Random("Nhom17-lo<n>")` trên danh sách box của lô), cộng tối đa 2 box có cờ E nặng nhất để kiểm lỗi lẻ.
- Vòng 3: với lô đã sửa, mở ≥ 2 box **khác** các box vòng 2, ở frame khác, trên bản `lo<n>_fixed.json`.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một lô: mở tối đa 3 box, dùng góc nhìn bên (đáy box, chiều cao) và ảnh camera (hướng đầu xe) để xác nhận trước khi sửa cả lô.
- **Kết luận lỗi cả lô** khi: chỉ số vượt ngưỡng ở mục 2 trên class có đủ n **và** ≥ 2/3 box mở ra thấy cùng kiểu lỗi, cùng chiều. Tham số sửa lấy từ số đo của script (trung vị), không lấy từ box lẻ.
- **Coi lô không có lỗi cả lô** khi không chỉ số nào vượt ngưỡng; vẫn mở 1 box ngẫu nhiên để tránh bỏ sót.
- Script cảnh báo nhưng box mở ra không khớp (≤ 1/3) → không sửa, ghi cảnh báo nhầm vào `script_note.md`, cân nhắc **Hold** nếu bằng chứng mâu thuẫn.
- Sau sửa: giữ phép sửa khi chỉ số về trong ngưỡng, không sinh cờ mới ở class khác và 2 box vòng 3 đúng; ngược lại hoàn tác.
- Dừng mở box khi đủ điều kiện kết luận ở trên hoặc hết hạn mức của lô; khi đó ghi rõ còn thiếu bằng chứng gì để cân nhắc Hold.
- Script và QC T6 không tính vào 40 lượt.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

-
