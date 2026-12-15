# Báo cáo nhóm · Day 25 · Nhóm Nhom17 (`K5 - L2`)

## 1. Thông tin chung & phân công

- **Mã nhóm:** `Nhom17` · **Lớp / Level:** `K5 - L2`
- **Repo nộp bài:** `https://github.com/MTrang0702/K5-L2-Day25-Nhom17-Batch-Audit-Student`
- **Phân công 5 thành viên (`P1–P5`) và lịch xoay vòng T4:** xem chi tiết tại [TEAM.md](../../TEAM.md)
  - `P1` · Phạm Hữu Hưng (`2A202603087`): Điều phối, kế hoạch, đối chiếu mã lỗi & nguyên nhân gốc, duyệt quyết định và phụ trách push/tag (task gốc `lo1`, `lo2`).
  - `P2` · Nguyễn Thị Minh Trang (`2A202603107`): Script `src/batch_checks.py` & công cụ sửa, ghi chú script `script_note.md` (task gốc `lo3`).
  - `P3` · Nguyễn Thành Tài (`2A202603038`): Nhật ký mở box `audit_log.csv` (ngân sách 40 lượt), `fix_log.csv`, báo cáo lỗi model `model_defect_report.md` và 5 phiếu lỗi `TK-01..05.md` (task gốc `lo4`).
  - `P4` · Đỗ Phương Mạnh (`2A202603148`): Đo mốc T1 `prelabel_report.md`, lập `audit_plan.md`, rút & tổng hợp QC `qc.csv` (60 box, seed `"Nhom17"`), dự thảo `decision.md` và `diagnosis.json` (task gốc `lo5`).
  - `P5` · Lương Đức Mạnh (`2A202603155`): Dựng task CVAT gốc `lo6` (`D25-NHOM17-lo6`, Task 38 / Job 39, 192 cuboid), theo dõi mốc giờ & đổi vòng, kiểm tên tệp, tổng hợp `report/team/group_report.md` và dựng 5 slide `ket-qua/present.pdf`.

## 2. Kết quả đo mốc T1 & ngân sách kiểm định T4

- **Đo mốc đối chiếu T1 (`s02f10`, [prelabel_report.md](../../ket-qua/prelabel_report.md)):** Pre-label PointPillars giúp giảm **53,7 %** công so với vẽ mới (`12,5` so với `27`), nhưng trên 10 box đầu có `3/10` box lệch đáy `E2` (`p3 −0,323 m`, `p7 −0,224 m`, `p10 −0,232 m`) và bỏ sót **11/27** vật thật (trong đó có 2 Bus).
- **Kế hoạch kiểm định T2 ([audit_plan.md](../../ket-qua/audit_plan.md)):** Đặt 4 giả thuyết có ngưỡng bác bỏ (`L-Z`, `L-SIZE`, `L-YAW`, `L-XY`), so chéo trung vị từng class với 5 lô còn lại (`n ≥ 15`, riêng yaw `n ≥ 10` có Car trong `8 m`), phân bổ ngân sách tối đa `40` lượt mở box.
- **Ngân sách đã dùng T4 ([audit_log.csv](../../ket-qua/audit_log.csv)):** Toàn nhóm mở **`23/40` lượt** (`57,5 %` ngân sách, còn dư `17` lượt): `lo1` (`5` lượt), `lo2` (`6` lượt), `lo3` (`9` lượt), `lo4` (`3` lượt), `lo5` (`0` lượt), `lo6` (`0` lượt — giữ Rework do chưa sửa). Theo thành viên: `P2` `12` lượt, `P3` `5` lượt, `P4` `6` lượt.

## 3. Bảng tổng hợp 6 batch: Chẩn đoán, Phép sửa, QC và Quyết định

*(Tổng hợp từ [batch_report.json](../../ket-qua/batch_report.json), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json), [fix_log.csv](../../ket-qua/fix_log.csv), [qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md) và [diagnosis.json](../../ket-qua/diagnosis.json); tổng `1.060` box trong bán kính ≤ 50 m trên `36` frame.)*

| Batch | Số box (≤ 50 m) | Chẩn đoán lỗi cả lô | Phép sửa giữ lại (`fix_log.csv`) | Kết quả QC (`qc.csv`, 60 box) | Quyết định | Nguyên nhân gốc |
| --- | ---: | --- | --- | --- | :---: | --- |
| **`lo1`** | 219 | **`L-XY`** (`Car`, `Cyclist`) | `lo1_fixed.json` mới sửa `dz` 3 box lẻ `E2` (`s03f21:p9`, `s04f15:p4`, `s05f39:p21`), **chưa sửa `L-XY`** | `9` box · `8 chinh` (**`E7` 5/9 = 55,6% > 30%**), `0 nang` | **Rework** | `cảm biến` |
| **`lo2`** | 114 | **`L-NONE`** *(bác bỏ cờ nhầm `L-SIZE`/`L-XY` do khác cảnh/nguồn)* | Giữ pre-label gốc (`final_file: ""`; đã gỡ bản thử `lo2_fixed.json` khỏi `ket-qua/` để khớp `60/60` mẫu QC) | `10` box · **`9/10 OK`** (`1 E3 nhe` ở 47 m, `0 E7`, `0 L-SIZE`) | **Release** | — |
| **`lo3`** | 183 | **`L-YAW`** (`Cyclist`, `38` box — script bỏ sót, P3 soi camera phát hiện) | `lo3_fixed.json`: `--class Cyclist --dyaw 3.1416` (`reversed_rate`: `0,41 → 0,18 ≤ peer 0,23`; P4 V3 xác minh `3/3` khớp) | `12` box · `3 chinh` (`E6` 2, `E2` 1), **`0 E1`**, `0 nang` | **Release** | `quy trình` |
| **`lo4`** | 170 | **`L-SIZE`** (`Car`, `135` box co ~15% cả 3 cạnh, `0,00` trong Bảng 4.3) | `lo4_fixed.json`: `--class Car --scale-l 1.141 --scale-w 1.168 --scale-h 1.174 --keep-base` (`trong_bang`: `0,00 → 0,55`, đáy `-1,70 m`) | `9` box · `1 chinh` (`E6`), **`0 E3`**, `0 nang` | **Release** | `quy trình` |
| **`lo5`** | 182 | **`L-NONE`** (`Car +0,143 m`, `Cyclist +0,026 m`; `Pedestrian` `n=10` là lỗi lẻ) | Giữ pre-label gốc (`final_file: ""`) | `10` box · `4 chinh` (`E2` 2, `E6` 2; không mã lặp `> 30%`), `0 nang` | **Release** | — |
| **`lo6`** | 192 | **`L-Z`** toàn lô (`Car +0,518 m`, `Cyclist +0,555 m`, `Pedestrian +0,873 m`; `70%` cờ `E2`) | Chưa có `lo6_fixed.json` (`final_file: ""`) | `10` box · **`6/10 E2` = 60%** (`4 nang`, `2 chinh`) | **Rework** | `cảm biến` |

## 4. Dẫn chứng đầy đủ trong thư mục bài nộp (`ket-qua/` & `report/team/`)

- **Kế hoạch, script & nhật ký:** [prelabel_report.md](../../ket-qua/prelabel_report.md) · [audit_plan.md](../../ket-qua/audit_plan.md) · [src/batch_checks.py](../../src/batch_checks.py) · [script_note.md](../../ket-qua/script_note.md) · [batch_report.json](../../ket-qua/batch_report.json) · [flags.csv](../../ket-qua/flags.csv) · [audit_log.csv](../../ket-qua/audit_log.csv) · [fix_log.csv](../../ket-qua/fix_log.csv) · [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json)
- **Tệp lô đã sửa giữ lại:** [lo1_fixed.json](../../ket-qua/lo1_fixed.json) · [lo3_fixed.json](../../ket-qua/lo3_fixed.json) · [lo4_fixed.json](../../ket-qua/lo4_fixed.json) *(bản thử `lo2_fixed.json` đã hoàn tác khỏi `ket-qua/` theo đúng quyết định `L-NONE · Release` của `decision.md` & `diagnosis.json`)*
- **Báo cáo lỗi model & 5 phiếu lỗi:** [model_defect_report.md](../../ket-qua/model_defect_report.md) · [TK-01.md](../../ket-qua/tickets/TK-01.md) (`lo6 L-Z`) · [TK-02.md](../../ket-qua/tickets/TK-02.md) (`lo4 L-SIZE`) · [TK-03.md](../../ket-qua/tickets/TK-03.md) (`lo1 L-XY`) · [TK-04.md](../../ket-qua/tickets/TK-04.md) (`E6` thưa điểm/nghi box ma) · [TK-05.md](../../ket-qua/tickets/TK-05.md) (`lo3 L-YAW`)
- **QC, quyết định & slide:** [qc.csv](../../ket-qua/qc.csv) · [decision.md](../../ket-qua/decision.md) · [diagnosis.json](../../ket-qua/diagnosis.json) · [present.pdf](../../ket-qua/present.pdf)
- **Báo cáo cá nhân đủ 5/5 thành viên:**
  - `P1`: [2A202603087_PhamHuuHung.md](2A202603087_PhamHuuHung.md)
  - `P2`: [2A202603107_NguyenThiMinhTrang.md](2A202603107_NguyenThiMinhTrang.md)
  - `P3`: [2A202603038_NguyenThanhTai.md](2A202603038_NguyenThanhTai.md)
  - `P4`: [2A202603148_DoPhuongManh.md](2A202603148_DoPhuongManh.md)
  - `P5`: [2A202603155_LuongDucManh.md](2A202603155_LuongDucManh.md)

## 5. Kết luận sau đối chiếu & điều nhóm bỏ sót

- **Điểm làm tốt:**
  1. Phát hiện và loại bỏ cờ nhầm `L-Z` của starter (`batch_rule_base`) bằng quy tắc trừ mặt đất cục bộ `batch_rule_ground`, tránh sửa oan `lo1`, `lo3`, `lo4`.
  2. Bù đắp đúng giới hạn của script: `batch_rule_yaw` bỏ sót `lo3` (`0,41 < 2×0,23`), nhưng việc mở camera Vòng 2 (`P3`) bắt trúng `L-YAW` 180° và sửa sạch về `0,18` (`Release`), xác minh chéo `3/3` ở Vòng 3 (`P4`).
  3. Giữ kỷ luật quy trình với `lo1` và `lo6`: không gượng ép `Release` khi lỗi hệ thống (`L-XY` ở `lo1`, `L-Z` ở `lo6`) chưa được sửa và xác minh sạch trên tệp cuối — cả hai đặt **Rework** kèm `root_cause = "cảm biến"`.
- **Điều nhóm bỏ sót / cần khắc phục trước khi khóa cuối:**
  1. **Chưa kịp tạo và xác minh `lo6_fixed.json` (`--dz -0.52`)** và **chưa áp phép sửa cả lô `--dx -0.17 --dy 0.34` cho `lo1_fixed.json`** dù script đã gợi ý tham số rõ ràng.
  2. **Đồng bộ phiên bản trước khóa (`lock-d25`):** Bản thử `lo2_fixed.json` đã được đưa ra khỏi `ket-qua/` và chạy lại `batch_report_sau_sua.json`, giúp `qc_sample.py summary` xác nhận đủ **`60/60` box QC hợp lệ** (`lo1=9, lo2=10, lo3=12, lo4=9, lo5=10, lo6=10`, khớp `lot_sha256` 100%).
  3. **Bài học về việc tin kết quả của model (so với Day 24):** Pre-label tiết kiệm `53,7%` công nhưng luôn tiềm ẩn sai lệch hệ thống theo lô (`E2` đáy nổi lặp lại từ Day 24 sang `lo6`), thiếu hoàn toàn lớp `Truck/Bus`, và thiên lệch ngắn chiều dài `Car` (`~4,02 m` vs `4,42 m`) ở `5/6` lô — chỉ tin model khi đã có **đo chéo lô + mở mẫu đối chứng bằng mắt trên camera/Side view + QC độc lập sau sửa**.
