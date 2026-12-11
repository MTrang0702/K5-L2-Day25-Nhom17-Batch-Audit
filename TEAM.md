# TEAM · Day 25

- Mã nhóm: Nhom17
- Lớp: K5 - L2

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 2A202603087 | Phạm Hữu Hưng | P1 | Điều phối, viết kế hoạch, chốt mã lỗi và nguyên nhân gốc cùng cả nhóm; nhận số liệu từ P2–P4, duyệt bài và phụ trách push/tag |
| 2A202603107 | Nguyễn Thị Minh Trang | P2 | Phụ trách script thống kê và công cụ sửa; bàn giao báo cáo cảnh báo cho cả nhóm, báo cáo sau sửa cho P4, ghi chú cảnh báo đúng/nhầm/bỏ sót cho P5 |
| 2A202603038 | Nguyễn Thành Tài | P3 | Giữ sổ lượt soi và nhật ký sửa; nhận các dòng ghi từ cả nhóm, theo dõi số lượt còn lại, tổng hợp báo cáo model và ít nhất 3 phiếu lỗi |
| 2A202603148 | Đỗ Phương Mạnh | P4 | Phụ trách QC và dự thảo quyết định; nhận tệp cuối và số đo sau sửa từ P2, chia mẫu theo máy, nhận kết quả từ 4 bạn, gửi bảng quyết định cho P1 |
| 2A202603155 | Lương Đức Mạnh | P5 | Nhắc mốc và đổi vòng, kiểm tên tệp, tập hợp bằng chứng, dựng 5 slide và tổng hợp báo cáo nhóm; gửi bản cuối cho P1 để chốt |

## Chia vòng

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 · Phạm Hữu Hưng (`2A202603087`) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 · Nguyễn Thị Minh Trang (`2A202603107`) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 · Nguyễn Thành Tài (`2A202603038`) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 · Đỗ Phương Mạnh (`2A202603148`) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P5 · Lương Đức Mạnh (`2A202603155`) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
