# Báo cáo cá nhân · 2A202603107 Nguyễn Thị Minh Trang (P2)

Phần việc: script thống kê cả lô + công cụ sửa (`batch_checks.py`, `fix_lot.py`), nhật ký mở/sửa, số liệu cho báo cáo lỗi model và phiếu lỗi.

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Chưa làm | Repo Day25/Day14/Data-VF đã sẵn (`D:\Data-VF\Data-VF`, `D:\day14\frames_L3.txt`) nhưng chưa có frame Coach chỉ định và `local/day24_v1.csv` | Chờ Coach chỉ định frame + CSV Day24 v1, rồi chạy `pp_prelabel.py` → task CVAT 1 frame → 3 lệnh `cost` + `checks.py` Day24 |
| Lô của tôi ở vòng 1 | lo3: script không gắn cờ lô (`L-NONE`) nhưng có dấu hiệu L-YAW cần camera | `batch_report.json` lo3 `L-NONE`; `reversed_rate` Cyclist ~0,41 so với peer ~0,23 (chưa đạt 2×); 3 Cyclist `yaw_gap` 170–177° so với Car gần nhất | Xác nhận E1 bằng ảnh camera cho `s03f14 p25`, `s03f45 p3`, `s05f24 p26` trước khi sửa cả lô |
| Lô của tôi ở vòng 2 | lo1: không lỗi cả lô, chỉ 3 box Car E2 riêng lẻ đã sửa; lo2: `L-SIZE` Cyclist xác nhận và đã sửa cả lớp, `L-XY`/Car E7 bác bỏ | lo1: 3 Car base ~0 so với peer Car -1,699 → `--only --dz`; lo2 Cyclist median w 0,78/h 1,48 so với peer 0,70/1,75, trong Bảng 4.3 0,53 so với 0,97 → `scale-w 0,888`, `scale-h 1,188 --keep-base`; sau sửa median w 0,69/h 1,75 và hết cờ `L-SIZE` lo2 | Vòng 3 xác minh lo1/lo2 trên `lo*_fixed.json`; lo3 chờ camera; lo6 chờ người sửa rồi mình xác minh |
| Lô của tôi ở vòng 3 | Chưa tới lượt | lo6 đang `L-Z` mạnh: `suggest_dz_car=-0,44`, `suggest_dz_cyclist=-0,44`; lo1/lo2 đã có bản fixed để người khác xác minh | Sau khi lo6 có `lo6_fixed.json`, mở ≥2 box khác frame trên bản fixed và ghi `audit_log.csv` |
| Một cảnh báo của script mà tôi cho là nhầm | lo1 `L-Z` từ `batch_rule_base` và lo2 `L-XY` Car | lo1 Cyclist base tuyệt đối lệch REF nhưng `base-ground` chỉ ~+0,2 và chênh lô khác ~0,10; lo2 median shift Car -0,28 nhưng các box lệch lớn là một phía LiDAR, không lặp cả lô | Ghi vào `script_note.md` mục 4; không sửa cả lô theo hai cờ này |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo1 `s04f15 p4` | Ban đầu `z-g=-0,747` nhìn như ground_z nhiễu, nhưng `base=+0,109` vẫn cao ~1,85 m so với peer Car -1,699 nên vẫn là E2 | Đã sửa `--only s04f15:p4 --dz -1,8076`; base sau sửa -1,699 |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: tôi từng định ghi lo2 Car là E7 vì `points_near` lệch ~+2 m, nhưng xem `points_in` và các Car cùng frame thấy lệch cùng hướng mặt nhìn LiDAR/một phía xe và không lặp cả lô nên đổi thành `OK`; vẫn phân vân lo3 L-YAW vì script không gắn cờ (0,41 < 2×0,23) và mới chỉ có bằng chứng hình học, chưa có camera.

## Exit ticket

1. Lỗi cả lô khác lỗi một box thế nào? Lỗi cả lô là chỉ số median của cả class trong lô lệch khỏi 5 lô còn lại, ví dụ `L-Z` ở lo6: median `base-ground` Car `+0,518` (n=117) so với peer `+0,079`, Cyclist `+0,555` so với `+0,116`, `suggest_dz=-0,44`; còn lo1 chỉ có 3 box Car E2 riêng lẻ (base ~0 so với peer -1,699) không kéo median cả lô.
2. Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Ví dụ lo2 Cyclist `scale-w/h`: trước median w 0,78/h 1,48 và trong Bảng 4.3 0,53; sau w 0,69/h 1,75 khớp peer 0,70/1,75 và `batch_report_sau_sua.json` hết cờ `L-SIZE` lo2; xác minh trên box khác bằng 3 box đã mở `s01f44 p6`, `s03f33 p11`, `s01f05 p3` đều có h<1,4 trước sửa.
3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu? Chọn **Hold** cho lô đó, xem hết 7 box, ghi `qc_shortfall` trong `ket-qua/diagnosis.json` (ví dụ "Còn 7 box trong bán kính 50 m sau sửa") và giữ Hold đến lúc nộp theo `ngay-25/lab-25.md` T6.
