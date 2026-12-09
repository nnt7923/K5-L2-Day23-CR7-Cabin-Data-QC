# Báo cáo cá nhân · Day 23

- MSSV: 2A202603329
- Họ và tên: Ngô Ngọc Trường
- Tên nhóm: CR7 (lớp L2)

## Phần việc và bằng chứng

Vai trò: trưởng nhóm, phụ trách phần hồ sơ của script, tích hợp script và soát hồ sơ nộp.

- **TODO-1 · kiểm phiếu đồng ý** (`todo1_hoso_phieu` trong `src/kiem_cabin.py`). Chỉ xét clip `source=real`; phiếu phải tồn tại, đúng `person_id`, đủ 6 ô tick, `nguoi_tick=nguoi_tham_gia` và chưa rút. Mã quy tắc: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`. Đã bỏ `hoso_thieu_phieu_co_ban` khỏi `main()` vì bản này cờ nhầm toàn bộ ảnh synthetic.
- **TODO-2 · chia tập và ma trận phủ** (`todo2_hoso_chia_tap_ma_tran`). Mã quy tắc: `synth_trong_test`, `ro_ri_nguoi` (báo theo `person_id`), `o_thieu` (đếm clip thật theo phụ kiện × ánh sáng, so với `muc_tieu.json`).
- **Sửa checker danh tính cơ bản**: chữ GPS chỉ bị cờ khi đi kèm toạ độ, để không cờ ghi chú "GPS tắt".
- **Kết quả trên lô luyện CAB-L01** (`cham_report.py`): phần hồ sơ bắt đủ 13/13 lỗi bắt buộc, 0 cờ nhầm. Trước khi sửa, cả script có 30 cờ, precision bắt buộc 26,7%, recall 30,8%; sau phần hồ sơ: 24 cờ, precision 100%, recall 61,5% (phần còn thiếu thuộc DMS/OMS của các bạn).
- **Lô chấm CAB-B01**: sinh `ket-qua/report_CAB-B01.csv`; xác nhận tay toàn bộ cờ hồ sơ trên `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`, ghi thành issue `I-001` đến `I-015` trong `ket-qua/issue_list.csv` (cả 15 đều là lỗi thật).
- **Tích hợp và soát hồ sơ nộp:** gộp code của cả nhóm; bản cuối trên lô luyện đạt precision bắt buộc 92,9%, recall 100% (26/26), điểm script 40/40. Chạy lại CAB-B01 (68 cờ, khớp report nộp), gộp 8 dòng issue DMS của Phú và Phúc vào `issue_list.csv` (I-042 đến I-049), ghép các cờ hệ quả vào dòng lỗi gốc (I-023, I-024, I-047), bỏ I-021/I-022 vì quy tắc đã sửa và cập nhật mục 2–4 của Ô 4.
- Chia việc cho nhóm trong `TEAM.md`, tạo fork https://github.com/nnt7923/K5-L2-Day23-CR7-Cabin-Data-QC, gộp code và chạy lại report trước khi nộp.

## Điều rút ra

**Cờ cần kiểm tay: `cab_2094.mp4` · cột `consent_id` (issue I-006, `phieu_sai_nguoi`).** Clip ghi `person_id=P002` nhưng dùng phiếu `C001` của P001. Khi mở bảng, tôi thấy P002 có phiếu riêng `C002` còn hiệu lực, và các clip khác của P002 đều dùng `C002`, nên nhiều khả năng đây chỉ là nhập nhầm mã chứ không phải clip không có đồng ý. Tuy vậy script không thể biết người trong clip là ai, nên tôi không sửa hàng loạt mà ghi việc cần làm là xác minh người trong clip với nhóm thu, rồi mới sửa `consent_id` thành `C002`. Cùng clip này còn nằm trong tập test trong khi `cab_2074.mp4` của P002 nằm ở train (I-007, `ro_ri_nguoi`), nên phải xử lý cả hai issue cùng lúc.

**Lỗi có thể bỏ lọt:** checker danh tính chỉ bắt tên dạng `Ho_Ten` viết hoa và toạ độ đi kèm chữ GPS. Trên CAB-B01 còn `tran.thi.binh_dms03.mp4` (tên viết thường), `cab_2078.mp4` (toạ độ không có chữ GPS) và `cab_2276.mp4` (biển số 30A-512.34) chưa bị cờ. Tôi đã chuyển ba ca này cho Long làm quy tắc danh tính nâng cao và sẽ kiểm lại report sau khi gộp.
