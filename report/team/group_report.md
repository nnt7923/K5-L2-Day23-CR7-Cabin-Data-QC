# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Long (Trường duyệt)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: `ket-qua/report_CAB-B01.csv`, sinh bởi `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` ở commit nộp. Tổng **68 cờ**, trong đó 53 cờ mức cao (chạy lại sau khi gộp TODO-3/4 của Phú, TODO-6 + OMS nâng cao của Hiếu và bản tinh chỉnh vị trí Bài 3 của Phúc).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 15 ô ma trận (3 phụ kiện × 5 điều kiện sáng) | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame (50 điểm mặt mỗi frame) | 24 | 18 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO + 1 632 điểm pose | 15 | 9 |

Chi tiết theo quy tắc:
- **Hồ sơ:**
  - phiếu: `phieu_khong_hop_le` 14, `thieu_phieu` 2, `phieu_sai_nguoi` 1
  - chia tập: `synth_trong_test` 3, `ro_ri_nguoi` 1
  - ma trận: `o_thieu` 3
  - danh tính: `danh_tinh` 2, cùng với `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so` mỗi loại 1
- **DMS:**
  - sự kiện: `end_nho_hon_start` 1, `su_kien_qua_ngan` 1
  - sự kiện ↔ nhãn frame (TODO-3): `su_kien_vs_frame` 4, `frame_thieu_su_kien` 3, `gia_tri_khong_hop_le` 1, `chong_lan` 1
  - EAR (TODO-4): `ear_vs_nhan` 3
  - MAR/kịch bản (tuỳ chọn): `lech_kich_ban` 3, `mar_vs_nhan` 1
  - Bài 3: `dao_trai_phai`, `thieu_skeleton`, `occ_va_out`, `trung_point_id` mỗi loại 1
  - vị trí (tuỳ chọn): `nhay_diem` 1, `diem_ngoai_hop` 1
- **OMS:**
  - Bài 1: `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh` mỗi loại 1
  - Bài 2 (TODO-6): `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung` mỗi loại 1
  - Bài 4: `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` mỗi loại 1
  - OMS nâng cao (tuỳ chọn): `seat_theo_hong` 2, `ghe_tre_lech` 1, `belt_khong_can_cu` 1, `ghe_tre_khong_tre` 1 (mức thấp)

Trên lô luyện CAB-L01 (bản script nộp), phần bắt buộc đạt precision 92,9% và recall 100% (26/26), điểm script 40/40. Phần điểm cộng đạt recall 100% (5/5) và precision 71,4%.

## 2. Người xem gì
- **Đã mở và xác nhận 34 cờ** (`ket-qua/issue_list.csv`, I-001 đến I-034). Cách chọn:
  - **Tất cả 7 cờ OMS** (6 mức cao, 1 mức tb). Mở bằng `xem.py oms`, ảnh lưu ở `ket-qua/issue/xem_oms_*.png`.
  - **Cờ OMS mới sau khi chạy lại (Hiếu):** 3 cờ Bài 2 mức cao (ảnh 17, 19, 21) và 5 cờ OMS nâng cao (ảnh 15, 33, 36, 38). Đã mở tất cả bằng `xem.py oms`, cả 8 đều là lỗi thật: I-036 đến I-041, ảnh 15 gộp vào I-035. Như vậy **tất cả 9 cờ OMS mức cao** trong report đều đã có dòng issue.
  - **Hồ sơ:** đủ mọi nhóm quy tắc. Mỗi phiếu lỗi mở một dòng đại diện, các clip dùng chung phiếu ghi ở `ghi_chu`. Ví dụ C021 có 5 clip, C026 có 5 clip, C045 có 4 clip. Kiểm bằng tên bảng, khoá dòng và cột.
  - **DMS:** mọi nhóm quy tắc Bài 3 và sự kiện, mở frame bằng `xem.py dms` hoặc đọc `events.csv` / `frames.csv`.
- **Kết quả:** tính cả 7 dòng OMS mới (I-035 đến I-041), đã xác nhận 41 dòng: 39 lỗi thật và 2 cờ hợp lệ, nên precision ước lượng là **95%** (trước khi thêm OMS mới là 32/34 = 94%). Hai cờ hợp lệ là:
  - I-021: `thu_tu_doc` ở cab_1006 122–188. Đầu đang ngửa (`head=up`), nên mắt thấp hơn mũi là bình thường.
  - I-022: `nhay_diem` ở cab_1002 frame 30 và 61. Đây là cờ phụ ở ranh giới đoạn đảo trái/phải của I-016.
- **Một cờ đúng nhưng phải sửa khác chỗ:** I-026 (ảnh 9, ann=51, `tre_ghe_lai`). Người ở ghế lái là người lớn, nên phải sửa `age` thành adult, không phải chuyển ghế.
- **Mẫu kiểm tay ngoài cờ:** 4 ảnh OMS không bị cờ (6, 15, 20, 35). Tìm thấy 1 lỗi (I-035: ảnh 15, trẻ #107 ghi S5 nhưng ngồi trong ghế trẻ em S4). Lỗi lọt ước lượng khoảng 1 trên 4 ảnh. Mẫu còn nhỏ nên con số này chỉ để định hướng, cần mở rộng mẫu.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - **Mặt nạ dây (Bài 2):** script chỉ phát hiện mặt nạ phủ tay khi điểm cổ tay 10/11 Visible nằm trong mặt nạ. Nếu tay bị che, hoặc mặt nạ phủ phần khác (vai, túi xách), script sẽ không thấy. Người bị che cả hai vai không bị cờ `thieu_mat_na`; ca này để `belt_khong_can_cu` xử lý.
  - **Đối chiếu sự kiện với nhãn frame và EAR theo clip (TODO-3/4) chưa có trong report.** Trên lô luyện, phần này bỏ lọt sự kiện đặt lệch, thiếu sự kiện `eyes_closed`, và nhãn `eye=open` khi EAR khoảng 0,05.
  - **Ghế tính theo hông và ghế trẻ em lệch seat:** đã có quy tắc. I-035 nay đã được script cờ. Tuy nhiên `seat_theo_hong` cần có cả hai điểm hông 12 và 13; người thiếu pose hông sẽ không được kiểm.
  - **Box lỏng và nhãn thiếu hẳn:** trẻ trong ghế trẻ em mà không có box person nay được `ghe_tre_khong_tre` gợi ý (mức thấp, dựa trên độ tương phản pixel trong lòng ghế; I-040). Box lỏng và người ngồi ghế thường mà thiếu box thì script vẫn không thấy, chỉ phát hiện được khi kiểm tay.
  - **Danh tính:** tên viết thường chỉ bắt được với 16 họ phổ biến, nên họ hiếm sẽ lọt. Biển số chỉ bắt dạng `30A-512.34` / `30A51234`.
- **Quy tắc còn báo nhầm nhiều:**
  - `nhay_diem` và `thu_tu_doc` đã được Phúc sửa: bỏ qua frame cạnh đoạn đảo trái/phải hoặc đoạn có điểm ngoài hộp, và bỏ qua frame `head=up`. Hai cờ nhầm I-021, I-022 cùng cờ `nhay_diem` ở cab_1007 90–91 không còn trong report. Cờ `nhay_diem` còn lại (cab_1001 180–181) đã được Phúc mở, ghi ở `ket-qua/issue/phuc_issue_rows.csv` (PH-006), chưa gộp vào issue list.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định: Rework.** Trả lô về gán nhãn. Riêng các clip vướng phiếu đồng ý thì tách ra và giữ lại (Hold) cho đến khi xử lý xong hồ sơ.
- **Lý do (dẫn mã issue):**
  - **Đồng ý đã bị rút:** P021 rút phiếu C021 (I-003). Phải xoá 5 clip cùng nhãn, không được dùng.
  - **Phiếu không hợp lệ hoặc thiếu:**
    - C026 thiếu tick `rut_lai` (I-004)
    - C045 do nhân viên tick (I-005)
    - phiếu sai người (I-006)
    - clip thật không có phiếu (I-001, I-002)
  - **Lộ danh tính:** I-014, I-015, I-032, I-033, I-034.
  - **Chia tập sai:** synthetic nằm trong test (I-008 đến I-010), người P002 có mặt ở cả train và test (I-007). Kết quả đánh giá của team model sẽ sai nếu không sửa.
  - **Ô ma trận thiếu:** khẩu trang × (đêm IR, nắng gắt, hầm) chưa đạt mục tiêu (I-011 đến I-013). Cần thu thêm dữ liệu.
  - **Lỗi nhãn:**
    - DMS: I-016 đến I-020, I-023, I-024
    - OMS Bài 1: I-025 đến I-027, I-035, I-039 đến I-041
    - OMS Bài 2 (mặt nạ dây): I-036 đến I-038
    - OMS Bài 4: I-028 đến I-031
- **Việc phải xong trước khi gửi khách:**
  1. Xoá clip và nhãn của C021, ghi log, báo team model.
  2. Giữ các clip của C026, C045 và các clip thiếu phiếu cho đến khi có phiếu đúng người, đủ 6 tick.
  3. Đổi tên file và xoá toạ độ, biển số trong `ghi_chu`.
  4. Chuyển `syn_0001–0003` ra khỏi test. Đưa toàn bộ clip của P002 về một tập.
  5. Sửa toàn bộ lỗi nhãn đã liệt kê, rồi chạy lại script cho sạch các cờ cao.
  6. TODO-3/4/6 đã có trong script và cả lô đã được chạy lại. Còn lại: mở xác nhận các cờ DMS mới của TODO-3/4 (Phú) rồi gộp vào issue list.
  7. Thu thêm dữ liệu cho 3 ô khẩu trang đang thiếu.
