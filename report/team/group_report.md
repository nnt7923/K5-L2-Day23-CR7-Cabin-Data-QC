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
- **Đã mở và xác nhận 47 dòng issue** (`ket-qua/issue_list.csv`, I-001 đến I-049; I-021, I-022 đã bỏ, xem mục 3). Mọi cờ trong report đều đã được xác nhận. Cờ là hệ quả của cùng một lỗi gốc được gộp vào dòng của lỗi gốc, gồm 6 cờ DMS: `frame_thieu_su_kien` cab_1001 226–288, `su_kien_vs_frame` cab_1004 70–109 và cab_1007 156–194, `lech_kich_ban` cab_1003, cab_1005, cab_1007. Các clip dùng chung một phiếu lỗi cũng được gộp vào một dòng đại diện. Cách chọn:
  - **OMS: tất cả 15 cờ, gồm đủ 9 cờ mức cao.** Mở bằng `xem.py oms`, ảnh lưu ở `ket-qua/issue/xem_oms_*.png` (I-025 đến I-031, I-035 đến I-041; Long và Hiếu).
  - **DMS: tất cả 24 cờ.** Mở frame bằng `xem.py dms` / `xem.py ear` hoặc đọc `events.csv`, `frames.csv`, `face_points.csv` (I-016 đến I-020, I-023, I-024, I-042 đến I-049; Phú, Phúc, Long). Các cờ là hệ quả của cùng một lỗi gốc được ghi chung một dòng, ví dụ cờ `frame_thieu_su_kien` ở cab_1002 120–269 là do sự kiện phone bị đảo start/end (I-023), cờ `lech_kich_ban` ở cab_1005 là do sự kiện chớp mắt bị gán thành nhắm mắt (I-024).
  - **Hồ sơ: tất cả 29 cờ.** Mỗi phiếu lỗi mở một dòng đại diện, các clip dùng chung phiếu ghi ở `ghi_chu` (C021 có 5 clip, C026 có 5 clip, C045 có 4 clip). Kiểm bằng tên bảng, khoá dòng và cột (I-001 đến I-015, I-032 đến I-034; Trường, Long).
- **Kết quả:** 47/47 dòng là lỗi thật, precision ước lượng trên lô chấm **100%** sau khi sửa quy tắc (trước khi sửa: 39/41 = 95%, xem mục 3).
- **Cờ đúng nhưng phải sửa khác chỗ:**
  - I-026 (ảnh 9, ann=51, `tre_ghe_lai`): người ở ghế lái là người lớn, phải sửa `age` thành adult, không chuyển ghế.
  - I-043 (cab_1003 154–171, `ear_vs_nhan`): mắt mở thật, EAR thấp do loá gọng kính; sửa điểm Bài 3, giữ nhãn `eye=open`.
- **Ca hợp lệ dùng làm đối chứng (không bị cờ, đã kiểm):** `cab_2019.mp4` ghi "GPS tắt khi thu"; 54 dòng synthetic không có phiếu; ảnh 22, 24 mặt nạ đã tách quanh tay; ảnh 10, 18, 37, 39 ghế trẻ em trống; cab_1006 122–188 đầu ngửa (`head=up`) nên mắt thấp hơn mũi.
- **Mẫu kiểm tay ngoài cờ:** 4 ảnh OMS không bị cờ ở lần chạy đầu (6, 15, 20, 35). Tìm thấy 1 lỗi: ảnh 15, trẻ #107 ghi S5 nhưng ngồi trong ghế trẻ em S4. Sau khi thêm quy tắc OMS nâng cao, script đã cờ ca này (I-035). Mẫu còn nhỏ nên tỉ lệ lỗi lọt chỉ để định hướng.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - **Mặt nạ dây (Bài 2):** chỉ phát hiện mặt nạ phủ tay khi cổ tay 10/11 Visible nằm trong mặt nạ. Tay bị che, hoặc mặt nạ phủ vật khác (vai, túi xách) sẽ lọt.
  - **Box lỏng và người thiếu box ở ghế thường:** script không thấy, chỉ phát hiện khi kiểm tay. Trẻ trong ghế trẻ em mà thiếu box chỉ được gợi ý ở mức thấp (`ghe_tre_khong_tre`, I-040).
  - **`seat_theo_hong`** cần cả hai điểm hông 12 và 13; người thiếu điểm hông không được kiểm.
  - **Sự kiện DMS:** chỉ bắt đoạn nhãn đủ dài (nhắm ≥16, ngáp/điện thoại ≥30 frame) và EAR lệch ≥5 frame; lỗi ngắn hơn sẽ lọt. Nhãn `head` và `gaze` ngoài điện thoại không được đối chiếu với điểm Bài 3.
  - **Danh tính:** tên viết thường chỉ bắt được với 16 họ phổ biến; biển số chỉ bắt dạng `30A-512.34` / `30A51234`.
  - **Hồ sơ:** script không biết người trong clip là ai, nên phiếu sai người chỉ bắt được khi mã phiếu thuộc người khác (I-006); nếu manifest ghi sai `person_id` thì sẽ lọt.
- **Quy tắc đã báo nhầm và đã sửa:** lần chạy trước có 2 cờ nhầm, `thu_tu_doc` ở cab_1006 122–188 (đầu ngửa) và `nhay_diem` ở cab_1002 frame 30/61 (ranh giới đoạn đảo trái/phải của I-016), cùng cờ `nhay_diem` ở cab_1007 90–91. Phúc đã sửa quy tắc: bỏ qua frame `head=up` và frame cạnh đoạn đảo trái/phải hoặc có điểm ngoài hộp. Các cờ này không còn trong report nên hai dòng I-021, I-022 đã được bỏ khỏi issue list.
- **Quy tắc còn có thể báo nhầm:** `lech_kich_ban` là cờ cấp clip và thường trùng với lỗi sự kiện đã có dòng riêng; trên lô luyện có 2 cờ loại này không khớp đáp án. Cần đọc cùng lỗi sự kiện gốc trước khi sửa.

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
    - DMS sự kiện và nhãn frame: I-023, I-024, I-042, I-044 đến I-048
    - DMS điểm mặt Bài 3: I-016 đến I-020, I-043, I-049
    - OMS Bài 1: I-025 đến I-027, I-035, I-039 đến I-041
    - OMS Bài 2 (mặt nạ dây): I-036 đến I-038
    - OMS Bài 4: I-028 đến I-031
- **Việc phải xong trước khi gửi khách:**
  1. Xoá clip và nhãn của C021, ghi log, báo team model.
  2. Giữ các clip của C026, C045 và các clip thiếu phiếu cho đến khi có phiếu đúng người, đủ 6 tick; xác minh người trong `cab_2094.mp4`.
  3. Đổi tên file và xoá toạ độ, biển số trong `ghi_chu`.
  4. Chuyển `syn_0001–0003` ra khỏi test. Đưa toàn bộ clip của P002 về một tập.
  5. Sửa toàn bộ lỗi nhãn đã liệt kê, rồi chạy lại script cho sạch các cờ mức cao.
  6. Thu thêm dữ liệu cho 3 ô khẩu trang đang thiếu.
