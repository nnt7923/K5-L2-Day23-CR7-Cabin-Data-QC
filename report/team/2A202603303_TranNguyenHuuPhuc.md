# Báo cáo cá nhân · Day 23

- MSSV: 2A202603303
- Họ và tên: Trần Nguyễn Hữu Phúc
- Tên nhóm: CR7

## Phần việc và bằng chứng

1. **Hoàn thành `TODO-5` (`todo5_bai3_cau_truc`) và tuỳ chọn `+` (`tuychon_bai3_vi_tri`) trong `src/kiem_cabin.py`:**
   - Bắt buộc (`todo5_bai3_cau_truc`): kiểm tra `thieu_skeleton`, `trung_point_id`, `occ_va_out`, và `dao_trai_phai` (trái/phải theo ảnh cho mắt 14–29 và lông mày 0–9), gộp đoạn bằng `gop_frame()`.
   - Tuỳ chọn (`tuychon_bai3_vi_tri`): kiểm tra `diem_ngoai_hop`, `nhay_diem` (`> 10%` bề rộng mặt giữa 2 frame liền nhau, loại trừ ranh giới `dao_trai_phai` và `diem_ngoai_hop` để tránh cờ phụ), và `thu_tu_doc` (mức `thap`, bỏ qua khi `head == "up"`).
   - Kết quả trên lô luyện `luyen/CAB-L01`: bắt đủ `3/3` lỗi Bài 3 bắt buộc (`dao_trai_phai`, `trung_point_id`, `occ_va_out`) và `2/2` lỗi Bài 3 điểm cộng (`diem_ngoai_hop`, `nhay_diem`) với `0` cờ nhầm Bài 3; toàn bộ script nhóm đạt `92.3%` precision, `92.3%` recall (`24/26`, `40/40` điểm bắt buộc); `8/8` unit test trong `tests/test_qc.py` đạt `OK`.
2. **Xác nhận 6 cờ Bài 3 trên lô chấm `lo/CAB-B01` (bằng chứng PNG trong `ket-qua/issue/` và bảng `ket-qua/issue/phuc_issue_rows.csv`):**
   - `PH-001` · `cab_1002` (`30-60`, `dao_trai_phai`, `ket-qua/issue/xem_cab_1002_f45.png`): `mean_x(mattrai)=703.1 > matphai=592.9`, `mean_x(longmaytrai)=714.9 > longmayphai=586.3` → **Lỗi thật**, đổi lại Point ID trái/phải theo ảnh.
   - `PH-002` · `cab_1005` (`200-209`, `trung_point_id`, `ket-qua/issue/xem_cab_1005_f205.png`): tại f205, group `F1`, `mattrai`, `point_id=20` lặp tại `(571.6, 340.5)` và `(562.5, 338.3)`, thiếu `point_id=21` → **Lỗi thật**, gán lại đúng `point_id`.
   - `PH-003` · `cab_1006` (`20-80`, `thieu_skeleton`, `ket-qua/issue/xem_cab_1006_f50.png`): tại f50 chỉ có `6/7` skeleton, thiếu hoàn toàn `longmayphai` → **Lỗi thật**, bổ sung `longmayphai`.
   - `PH-004` · `cab_1006` (`220-230`, `occ_va_out`, `ket-qua/issue/xem_cab_1006_f225.png`): `point_id=27` tại `(694.3, 379.7)` vừa `occluded=1` vừa `outside=1` → **Lỗi thật**, giữ một trạng thái phù hợp.
   - `PH-005` · `cab_1007` (`90-90`, `diem_ngoai_hop`, `ket-qua/issue/xem_cab_1007_f90.png`): `point_id=11` tại `(851.9, 447.5)` nằm ngoài hộp mặt `(525.2, 265.9, 773.6, 505.9)` → **Lỗi thật**, đặt lại điểm.
   - `PH-006` · `cab_1001` (`180-181`, `nhay_diem`, `ket-qua/issue/xem_cab_1001_f180.png`): tâm `moingoai` nhảy từ `(633.8, 436.0)` ở f179 sang `(676.7, 422.5)` ở f180 (`45.0 px` = `18.1%` bề rộng mặt `w=248.4 px`) rồi về `(633.6, 435.5)` ở f181 → **Lỗi thật**, đặt lại `moingoai` ở f180.
3. **Tài liệu quy tắc nhờ AI (`ket-qua/prompt_ai.md`):**
   - Prompt 4 phần cho quy tắc `dao_trai_phai`, đoạn code lõi 10 dòng, chạy thử thực tế đạt `5/5` cờ trên 5 ca sai và `0/5` cờ trên 5 ca đúng, kèm 3 điểm đã sửa từ code AI.
4. **Kiểm chéo phần DMS cho Nguyễn Đình Phú (`TODO-3`, `TODO-4`, `ket-qua/issue/phu_issue_rows.csv`):**
   - Đã đối chiếu logic `todo3_dms_su_kien_vs_frame`, `todo4_dms_ear` (ngưỡng 45% trung vị theo từng clip, không cờ nhầm người đeo kính) và 7 dòng issue DMS trong `ket-qua/issue/phu_issue_rows.csv` (bắt đủ 8/8 lỗi DMS bắt buộc trên `CAB-L01`, khớp ảnh và biểu đồ EAR trên `CAB-B01`).

## Điều rút ra

- **Mẫu hợp lệ đối chứng:**
  - `cab_1006` (`122-188`, `head=up`): `y(mắt)=389.4 > y(mũi)=384.6` do tài xế ngửa mặt với camera táp-lô. Đây là trường hợp hợp lệ theo guideline Bài 3; script bỏ qua khi `head == "up"` nên **không cờ nhầm** (tránh bẫy `mat_thap_hon_mui_hop_le`).
  - `cab_1007` (`moingoai`, `moitrong` — 7 200 dòng `outside=1, occluded=0` do khẩu trang che miệng): hợp lệ, không bị cờ `occ_va_out` hay `thieu_skeleton`.
  - `cab_1002` (`f30`, `f61`) và `cab_1007` (`f90-91`): không bị cờ phụ `nhay_diem` nhờ loại trừ ranh giới `dao_trai_phai` và `diem_ngoai_hop`.
- **Giới hạn quy tắc:**
  - `thu_tu_doc` phụ thuộc vào tính đúng đắn của nhãn `head` trong `frames.csv`: nếu `head` bị gán nhầm thành `up`, lỗi thứ tự dọc thật có thể bị bỏ sót.
  - `nhay_diem` tính theo tâm từng skeleton nên nếu hai điểm trong cùng skeleton nhảy ngược chiều triệt tiêu nhau hoặc trôi đều nhiều frame liên tiếp với bước nhỏ (`≤ 10%` bề rộng mặt) thì có thể bỏ sót.
