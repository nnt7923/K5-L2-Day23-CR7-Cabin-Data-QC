# Báo cáo cá nhân · Day 23

- MSSV: 2A202603333
- Họ và tên: Nguyễn Đình Phú
- Tên nhóm: CR7

## Phần việc và bằng chứng

**Code (`src/kiem_cabin.py`)**

- `todo3_dms_su_kien_vs_frame`: đối chiếu `events.csv` với nhãn từng frame (30 fps, dùng `runs()`).
  - `su_kien_vs_frame`: sự kiện `eyes_closed` có frame `eye=open`; `yawn`/`phone` có dưới một nửa frame `mouth=yawn`/`gaze=phone`.
  - `frame_thieu_su_kien`: đoạn `eye=closed` ≥16, `mouth=yawn` ≥30, `gaze=phone` ≥30 frame mà sự kiện cùng loại phủ chưa tới một nửa.
  - `gia_tri_khong_hop_le`: nhãn ngoài `GIA_TRI`. `chong_lan`: hai sự kiện cùng loại chồng nhau.
- `todo4_dms_ear`: EAR từng mắt (`ear_mat`), mức mở = trung vị EAR ở frame `eye=open` của chính clip; cờ `ear_vs_nhan` khi đoạn ≥5 frame có `eye=open` mà EAR < 45% mức mở. Không dùng ngưỡng chung 0,2 nên clip đeo kính không bị cờ nhầm.
- (+) `tuychon_dms_mar_kich_ban`: `mar_vs_nhan` (MAR ≥0,6 trong ≥10 frame mà mouth không phải yawn) và `lech_kich_ban` (số sự kiện khác `kich_ban.csv`).

**Kết quả trên lô luyện CAB-L01**: precision bắt buộc 91,7%, recall 84,6% (22/26). Mọi loại lỗi DMS bắt buộc đều được bắt (8/8); 4 lỗi còn lọt đều thuộc OMS (TODO-6, TODO-7).

**Lô chấm CAB-B01**: phần của tôi tạo 15 cờ DMS. Đã mở bằng `xem.py` các ảnh lưu ở `ket-qua/issue/` (`xem_cab_1001_f300`, `1003_f160`, `1004_ear`, `1004_f100`, `1007_f170`, `1008_f150`) và ghi 7 dòng issue ở `ket-qua/issue/phu_issue_rows.csv` để gửi Long gộp:

| Clip | Frame | Quy tắc | Quyết định |
|---|---|---|---|
| cab_1001 | 286-348 | su_kien_vs_frame, frame_thieu_su_kien | sự kiện yawn lệch ~60 frame, dời về 226-288 |
| cab_1003 | 154-171 | ear_vs_nhan | loá kính làm điểm mắt co lại, sửa điểm Bài 3, giữ nhãn |
| cab_1003 | 230-277 | frame_thieu_su_kien | thêm sự kiện eyes_closed |
| cab_1004 | 92-109 | ear_vs_nhan, su_kien_vs_frame | mắt nhắm thật, sửa eye=closed |
| cab_1004 | 300-304 | gia_tri_khong_hop_le | gaze rỗng, điền lại |
| cab_1007 | 156-185 | chong_lan | gộp/sửa hai sự kiện eyes_closed |
| cab_1008 | 126-173 | mar_vs_nhan | miệng há mà mouth=closed, sửa nhãn |

## Điều rút ra

Cờ `ear_vs_nhan` chỉ là câu hỏi, không phải kết luận. Cùng một dấu hiệu "EAR thấp mà eye=open" cho hai đáp án khác nhau: ở cab_1004 (92-109) mắt nhắm thật nên sửa nhãn, còn ở cab_1003 (154-171) mắt mở nhưng kính loá làm điểm Bài 3 sai nên phải sửa điểm. Chỉ mở ảnh/biểu đồ EAR mới phân biệt được; nếu sửa hàng loạt theo cờ sẽ làm hỏng nhãn đúng.

Phần có thể lọt: ngưỡng 45% theo trung vị dựa vào các frame `eye=open`; nếu một clip gần như toàn bộ nhãn `open` bị gán sai thì mức mở bị kéo thấp và bỏ sót lỗi. Chưa mở đủ clip không bị cờ để ước lượng tỉ lệ lọt này, cần làm thêm khi Long viết Ô 4.
