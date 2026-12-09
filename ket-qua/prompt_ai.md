# Nhờ trợ lý AI viết quy tắc kiểm `dao_trai_phai` (Bài 3 · Day 23)

## Prompt 4 phần (đã giả danh hoá, không dán ảnh/video)

1. **Dữ liệu vào**:
   - Tệp `dms/face_points.csv` (cột: `clip, frame, group, skeleton, point_id, x, y, occluded, outside`) và `dms/frames.csv` (`clip, frame, ...`).
   - Đơn vị toạ độ pixel theo ảnh; xét từng `(clip, frame)`, chỉ dùng điểm có `x != ""` và `outside == "0"` (qua helper `diem_dung_duoc(L, clip, fr)`).
2. **Quy tắc (theo guideline Bài 3)**:
   - Trái/phải **tính theo ảnh**:
     - Trung bình `x` của `mattrai` (`point_id` 14–21) phải nhỏ hơn trung bình `x` của `matphai` (`point_id` 22–29).
     - Trung bình `x` của `longmaytrai` (`point_id` 0–4) phải nhỏ hơn trung bình `x` của `longmayphai` (`point_id` 5–9).
   - Nếu một trong hai điều kiện sai (`mean_x(trai) >= mean_x(phai)`) thì gắn cờ `dao_trai_phai`, gộp các frame liền nhau bằng `gop_frame()` thành khoảng `start-end` (tính cả hai đầu).
3. **Kết quả ra**:
   - Ghi cờ vào báo cáo với 7 cột: `phan="dms"`, `doi_tuong=clip`, `vi_tri=f"{start}-{end}"`, `quy_tac="dao_trai_phai"`, `muc="cao"`, `bai="Bài 3"`, `chi_tiet`.
4. **Ràng buộc**:
   - Chỉ dùng thư viện chuẩn Python (`csv`, `collections`, `math`); phần kiểm tra lõi dưới 15 dòng; không đọc ảnh hoặc video.

## Đoạn code lõi áp dụng vào `todo5_bai3_cau_truc` (10 dòng)

```python
diem = diem_dung_duoc(L, clip, fr)
dao = []
for sk_trai, sk_phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
    xs_t = [diem[p][0] for p in SKELETON[sk_trai] if p in diem]
    xs_p = [diem[p][0] for p in SKELETON[sk_phai] if p in diem]
    if xs_t and xs_p and (sum(xs_t) / len(xs_t)) >= (sum(xs_p) / len(xs_p)):
        dao.append(f"{sk_trai}>={sk_phai}")
if dao:
    loi[(clip, "dao_trai_phai")].append(fr)
    chi_tiet_mau.setdefault((clip, "dao_trai_phai"), f"đảo trái/phải theo ảnh ({', '.join(dao)})")
```

## Thử trước khi tin

Đã chạy trực tiếp hàm `todo5_bai3_cau_truc` trên 2 bộ dữ liệu giả danh hoá (5 ca sai cố ý và 5 ca đúng):

### Bộ thử 5 ca SAI cố ý (kỳ vọng: 5 cờ)

| Ca thử | Đầu vào giả danh hoá (giá trị `x` gốc trước bước điểm) | Kỳ vọng | Kết quả chạy |
|---|---|---|---|
| `clip_w1` (`f10`) | `mattrai=700..714`, `matphai=590..604` (đảo mắt) | 1 cờ `10-10` | `('clip_w1', '10-10')` |
| `clip_w2` (`f20`) | `longmaytrai=710..718`, `longmayphai=585..593` (đảo lông mày) | 1 cờ `20-20` | `('clip_w2', '20-20')` |
| `clip_w3` (`f30`) | đảo cả mắt (`703 >= 593`) và lông mày (`715 >= 586`) | 1 cờ `30-30` | `('clip_w3', '30-30')` |
| `clip_w4` (`f40–42`) | 3 frame liền nhau có `mattrai >= matphai` (`680 >= 610`) | 1 cờ gộp `40-42` | `('clip_w4', '40-42')` |
| `clip_w5` (`f50`) | `mattrai` và `matphai` chồng nhau (`650 == 650`) | 1 cờ `50-50` | `('clip_w5', '50-50')` |

**Kết quả thực tế:** `5/5` cờ (`WRONG: 5`).

### Bộ thử 5 ca ĐÚNG (kỳ vọng: 0 cờ)

| Ca thử | Đầu vào giả danh hoá | Kỳ vọng | Kết quả chạy |
|---|---|---|---|
| `clip_r1` (`f10`) | `mattrai=560..574 < matphai=710..724`, `longmaytrai < longmayphai` | 0 cờ | 0 cờ |
| `clip_r2` (`f20`) | Đầu quay nhẹ sang trái ảnh (`mattrai=510..524 < matphai=630..644`) | 0 cờ | 0 cờ |
| `clip_r3` (`f30`) | `matphai` có 2 điểm `outside=1` (22, 23), các điểm còn lại vẫn thoả `570 < 705` | 0 cờ | 0 cờ |
| `clip_r4` (`f40`) | Toàn bộ `matphai` có `outside=1` (bỏ qua cặp thiếu điểm, không suy đoán) | 0 cờ | 0 cờ |
| `clip_r5` (`f50`) | `mattrai` có `occluded=1` nhưng `outside=0` và toạ độ hợp lệ (`580 < 695`) | 0 cờ | 0 cờ |

**Kết quả thực tế:** `0/5` cờ (`RIGHT: 0`).

## Chỗ phải sửa từ code AI viết ban đầu
1. **Lọc điểm `outside=1`**: Code nháp ban đầu lấy mọi dòng có `x != ""` mà không lọc `outside == "0"`, dễ kéo lệch trung bình khi có điểm ngoài khung. Đã đổi sang dùng `diem_dung_duoc(L, clip, fr)`.
2. **Tránh chia cho 0 khi thiếu điểm một bên**: Khi một bên mắt hoặc lông mày toàn bộ là `outside=1` (`xs_t` hoặc `xs_p` rỗng), cần kiểm tra `if xs_t and xs_p` trước khi chia `sum(xs) / len(xs)`.
3. **Gộp đoạn frame**: Code AI ban đầu xuất từng frame rời rạc; đã gom các frame liên tiếp qua `gop_frame(frames)` để khớp định dạng `start-end` của grader.
