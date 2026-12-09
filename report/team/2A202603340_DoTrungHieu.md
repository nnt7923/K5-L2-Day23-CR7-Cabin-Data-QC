# Báo cáo cá nhân · Day 23

- MSSV: 2A202603340
- Họ và tên: Đỗ Trung Hiếu
- Tên nhóm: CR7

## Phần việc và bằng chứng

1. **TODO-6 · Bài 2 mặt nạ dây** (`todo6_bai2_mat_na` trong `src/kiem_cabin.py`, kèm hàm phụ `mat_na_nhi_phan` và `pose_visible`). Mỗi mặt nạ `seatbelt` được tô ra ảnh nhị phân bằng `PIL.ImageDraw.polygon` (tô tất cả polygon của annotation), rồi so pixel bằng numpy. Có 3 quy tắc:
   - `thieu_mat_na`: person `belt=fastened` mà ghế đó không có mặt nạ `part=diagonal`. Mặt nạ chéo có tâm nằm trong box người cũng được tính là có, vì seat của người có thể bị gán sai; lỗi đó thuộc quy tắc ghế. Người bị che cả hai vai không bị cờ ở đây, vì không thấy dây thì không vẽ được; ca này để `belt_khong_can_cu` xử lý.
   - `mat_na_phu_tay`: cổ tay (pose 10, 11) Visible nằm trong pixel của mặt nạ dây chéo. Vị trí ghi `ann=<mặt nạ>;<person>`. Toạ độ pose đọc theo đúng quy ước Visible của Long ở TODO-7.
   - `mat_na_trung`: hai mặt nạ trùng nhau hơn 30% diện tích của mặt nạ nhỏ hơn.
2. **Tuỳ chọn · OMS nâng cao** (`tuychon_oms_nang_cao`). Có 4 quy tắc:
   - `seat_theo_hong`: trung điểm hông 12–13 nằm trong vùng ghế (lấy từ `so_do_ghe.json`) khác với `seat`. Bỏ qua ghế đã bị `trung_ghe` cờ để không cờ trùng một lỗi.
   - `belt_khong_can_cu`: `belt=fastened` mà cả hai vai không Visible và ghế không có mặt nạ dây chéo.
   - `ghe_tre_lech`: tâm box person nằm trong box child_seat nhưng khác seat.
   - `ghe_tre_khong_tre` (mức thấp): child_seat không có trẻ cùng ghế. Ghế trống là hợp lệ, nên tôi chỉ cờ khi lòng ghế có hình. Độ lệch chuẩn pixel ở ghế trống khoảng 3, ghế có trẻ khoảng 24–27; ngưỡng đặt là 12.
3. **Kết quả lô luyện** (`python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`):
   - Phần bắt buộc: từ precision 92,3% / recall 92,3% (24/26) lên precision 92,9% / recall 100% (26/26), điểm script 40/40.
   - Phần điểm cộng: recall từ 2/5 lên 5/5, precision từ 28,6% lên 50%.
   - `pytest tests`: 8/8 qua.
4. **Xác nhận toàn bộ cờ OMS mức cao trong report CAB-B01:**
   - Report được tạo lại có 9 cờ OMS mức cao. 6 cờ cũ (ảnh 3, 9, 12, 23, 26, 31) đã có dòng I-025 đến I-031 do Long mở.
   - Tôi mở 3 cờ mặt nạ mới bằng `xem.py oms`, cả 3 đều là lỗi thật:
     - I-036: ảnh 17, ann=117, dây chéo S2 thấy rõ nhưng không có mặt nạ.
     - I-037: ảnh 19, mặt nạ lap #131 và #132 cùng bbox, trùng 92%.
     - I-038: ảnh 21, mặt nạ dây chéo #146 phủ cổ tay điểm 10 của #145.
   - Cũng mở 5 cờ OMS nâng cao:
     - ảnh 15: gộp vào I-035;
     - I-039: ảnh 33, hai vai bị che mà vẫn ghi `belt=fastened`;
     - I-040: ảnh 36, trẻ trong ghế trẻ em không có box person;
     - I-041: ảnh 38, đầu nghiêng sang S4 nhưng hông ở S3.
   - Ảnh lưu ở `ket-qua/issue/xem_oms_{17,19,21,33,36,38}.png`.
   - Kiểm điều kiện không cờ nhầm: không cờ `can_review` của trẻ; ảnh 22 và 24 có mặt nạ đã tách 2 polygon quanh tay (hợp lệ) và không bị cờ; các ghế trẻ em trống (ảnh 10, 18, 37, 39) không bị cờ.
5. **Cập nhật Ô 4** (`report/team/group_report.md`): số cờ theo report tái tạo (68 cờ, 53 mức cao, sau khi gộp bản sửa Bài 3 của Phúc), các mục OMS Bài 2 và OMS nâng cao, rủi ro còn lọt của phần mặt nạ.
6. **Kiểm chéo TODO-7 của Long:** lấy toạ độ cổ tay từ `pose_points.csv` theo cùng quy ước Visible (có toạ độ, `occluded=0`, `outside=0`). Mở lại ảnh 23 (`pose_dao_lr`) và thấy điểm 7 nằm bên phải ảnh, nên cờ đúng.

## Điều rút ra

**Cờ cần kiểm tay:** `ghe_tre_khong_tre` ở ảnh 36 (I-040). Theo nhãn, ghế trẻ em S3 không có person nào, nhưng ghế trẻ em trống cũng là ca hợp lệ (ảnh 16 lô luyện). Script không đọc được ảnh nên không biết ghế trống thật hay thiếu nhãn trẻ. Tôi thêm phép đo độ tương phản trong lòng ghế để bỏ các ghế trống, và để cờ ở mức thấp. Khi mở ảnh 36 thì thấy rõ có trẻ ngồi trong ghế, vì vậy việc cần làm là gán bổ sung box person `age=child`, `seat=S3`, `can_review=true`.

**Lỗi có thể bỏ lọt:** `mat_na_phu_tay` chỉ dựa vào điểm cổ tay 10/11. Nếu tay bị che (cổ tay Occluded), hoặc mặt nạ phủ lên vật khác như túi xách hay tay áo mà không chạm cổ tay, script sẽ không thấy. Ngoài ra, ban đầu `thieu_mat_na` cờ nhầm ảnh 3 lô luyện: người bị gán sai ghế S4, còn mặt nạ của họ lại ghi S5. Tôi sửa bằng cách đối chiếu thêm vị trí mặt nạ trong box người. Lỗi sai ghế đã có `seat_theo_hong` bắt, nên mỗi lỗi chỉ được báo một lần, đúng loại.
