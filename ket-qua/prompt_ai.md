# Nhờ trợ lý AI viết quy tắc kiểm `dao_trai_phai` (Bài 3 · Day 23)

## Prompt 4 phần (đã giả danh hoá, không dán ảnh/video)

1. **Dữ liệu vào**:
   - Tệp `dms/face_points.csv` (mỗi dòng: `clip, frame, group, skeleton, point_id, x, y, occluded, outside`) và `dms/frames.csv` (`clip, frame, ...`).
   - Đơn vị toạ độ pixel theo ảnh; xét từng `(clip, frame)`, chỉ dùng điểm có `x != ""` và `outside == "0"`.
2. **Quy tắc (theo guideline Bài 3)**:
   - Trái/phải **tính theo ảnh**:
     - Trung bình `x` của `mattrai` (`point_id` 14–21) phải nhỏ hơn trung bình `x` của `matphai` (`point_id` 22–29).
     - Trung bình `x` của `longmaytrai` (`point_id` 0–4) phải nhỏ hơn trung bình `x` của `longmayphai` (`point_id` 5–9).
   - Nếu một trong hai điều kiện sai thì gắn cờ `dao_trai_phai`, gộp các frame liền nhau bằng `gop_frame()` thành khoảng `start-end` (tính cả hai đầu).
3. **Kết quả ra**:
   - Ghi cờ vào báo cáo với 7 cột: `phan="dms"`, `doi_tuong=clip`, `vi_tri=f"{start}-{end}"`, `quy_tac="dao_trai_phai"`, `muc="cao"`, `bai="Bài 3"`, `chi_tiet`.
4. **Ràng buộc**:
   - Chỉ dùng thư viện chuẩn Python (`csv`, `collections`, `math`); dưới 15 dòng cho phần kiểm tra lõi; không đọc ảnh hoặc video.

## Thử trước khi tin

### Bộ thử 5 ca SAI cố ý (kỳ vọng: 5 cờ)
1. `clip_a`, frame `10`: `mean_x(mattrai)=700.0`, `mean_x(matphai)=590.0` (đảo trái/phải mắt).
2. `clip_b`, frame `20`: `mean_x(longmaytrai)=710.0`, `mean_x(longmayphai)=585.0` (đảo trái/phải lông mày).
3. `clip_c`, frame `30`: cả `mattrai >= matphai` (`703.1 >= 592.9`) và `longmaytrai >= longmayphai` (`714.9 >= 586.3`).
4. `clip_d`, frame `40–42`: 3 frame liền nhau có `mean_x(mattrai)=680.0 > mean_x(matphai)=610.0` (kỳ vọng gộp 1 cờ `40-42`).
5. `clip_e`, frame `50`: `mean_x(mattrai)=650.0 == mean_x(matphai)=650.0` (chồng nhau bất thường).

**Kết quả chạy thực tế:** `5/5` cờ.

### Bộ thử 5 ca ĐÚNG (kỳ vọng: 0 cờ)
1. `clip_f`, frame `10`: `mean_x(mattrai)=560.0 < mean_x(matphai)=710.0`, `mean_x(longmaytrai)=555.0 < mean_x(longmayphai)=715.0`.
2. `clip_g`, frame `20`: đầu quay nhẹ sang trái ảnh (`mean_x(mattrai)=510.0 < mean_x(matphai)=630.0`).
3. `clip_h`, frame `30`: một vài điểm ở `mattrai` có `outside=1` nhưng các điểm còn lại vẫn thoả `570.0 < 705.0`.
4. `clip_i`, frame `40`: toàn bộ `matphai` bị `outside=1` (không đủ điểm so sánh hai bên, không suy đoán).
5. `clip_j`, frame `50`: có điểm `occluded=1` nhưng `outside=0` và `x` hợp lệ (`580.0 < 695.0`).

**Kết quả chạy thực tế:** `0/5` cờ.

## Chỗ phải sửa từ code AI viết ban đầu
- **Lọc điểm `outside=1`**: Code nháp ban đầu lấy mọi dòng có `x != ""` mà không lọc `outside == "0"`, dễ kéo lệch trung bình khi có điểm ngoài khung. Đã đổi sang dùng helper `diem_dung_duoc(L, clip, fr)`.
- **Tránh chia cho 0**: Khi một bên mắt/lông mày không có điểm nào dùng được (`xs_t` hoặc `xs_p` rỗng), cần bỏ qua cặp đó thay vì tính `sum(xs)/len(xs)`.
- **Gộp đoạn frame**: AI ban đầu xuất từng frame rời rạc; đã gom theo `gop_frame(frames)` để khớp định dạng `start-end` của grader.
