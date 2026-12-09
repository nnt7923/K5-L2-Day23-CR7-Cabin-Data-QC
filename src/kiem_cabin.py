"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {"thu_muc": lo}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    # Sửa (Trường): chữ GPS chỉ là cờ khi đi kèm toạ độ; "GPS tắt" không lộ vị trí (README, đáp án luyện).
    ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    toa_do = re.compile(r"(?:GPS|gps)\D{0,5}-?\d{1,3}\.\d+\s*[,;]\s*-?\d{1,3}\.\d+")
    for r in L["manifest"]:
        chuoi = r["file"] + " " + r["ghi_chu"]
        if ten.search(chuoi) or toa_do.search(chuoi):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    Phụ trách: Trường.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                   # synthetic không có người thật -> không cần phiếu
        f, cid, pid = r["file"], r["consent_id"].strip(), r["person_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật của {pid} không có consent_id")
            continue
        ph = L["phieu"].get(cid)
        if ph is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if ph["person_id"] != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {ph['person_id']}, clip là của {pid}")
            continue
        ly_do = []
        thieu = [k for k in O_TICK if ph.get(k, "").strip() != "1"]
        if thieu:
            ly_do.append("thiếu tick " + ",".join(thieu))
        if ph.get("nguoi_tick", "").strip() != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={ph.get('nguoi_tick', '')}")
        if ph.get("trang_thai", "").strip() == "da_rut":
            ly_do.append(f"đã rút {ph.get('ngay_rut', '')}".strip())
        elif ph.get("trang_thai", "").strip() != "hieu_luc":
            ly_do.append(f"trang_thai={ph.get('trang_thai', '')}")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"{cid} ({pid}): " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    Phụ trách: Trường.
    """
    nguon = {r["file"]: r for r in L["manifest"]}
    # a1) synthetic không được nằm ở test
    for f, sp in L["chia_tap"].items():
        r = nguon.get(f)
        la_synth = (r["source"] != "real") if r else f.startswith("syn_")
        if la_synth and sp.strip() == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 "dữ liệu synthetic nằm trong tập test")
    # a2) một người không được có clip ở cả train và test
    tap_cua = defaultdict(lambda: defaultdict(list))   # person_id -> split -> [file]
    for f, sp in L["chia_tap"].items():
        r = nguon.get(f)
        if r and r["source"] == "real" and r["person_id"]:
            tap_cua[r["person_id"]][sp.strip()].append(f)
    for pid, ds in sorted(tap_cua.items()):
        if "train" in ds and "test" in ds:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"train: {';'.join(sorted(ds['train']))} | test: {';'.join(sorted(ds['test']))}")
    # b) ma trận phủ theo clip thật
    mt = L["muc_tieu"]
    can = int(mt["muc_tieu_moi_o"])
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien", "")
        dem[(pk, r["light"])] += 1
    for pk in mt["hang"]:
        for lg in mt["cot"]:
            n = dem[(pk, lg)]
            if n < can:
                flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lg}: {n} clip thật < mục tiêu {can}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    nhan_cua = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frows in L["frames"].items():
        theo = {int(r["frame"]): r for r in frows}
        n = max(theo) + 1 if theo else 0
        # c) nhãn frame ngoài tập giá trị
        bad = defaultdict(list)
        for fr, r in theo.items():
            for k, hop_le in GIA_TRI.items():
                if r[k] not in hop_le:
                    bad[k].append((fr, r[k]))
        for k, ds in bad.items():
            for a, b in gop_frame([fr for fr, _ in ds]):
                gt = sorted({v for fr, v in ds if a <= fr <= b})
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{k} ngoài tập giá trị: {','.join(repr(v) for v in gt)}")
        # a) sự kiện đối chiếu nhãn frame
        hop = defaultdict(list)                          # loại sự kiện -> list (s, t) hợp lệ
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or ten not in nhan_cua:
                continue                                 # end<start đã được dms_bang_su_kien báo
            hop[ten].append((s, t))
            cot, gt = nhan_cua[ten]
            cac = [theo[f] for f in range(s, t + 1) if f in theo]
            if not cac:
                continue
            if ten == "eyes_closed":
                mo = [f for f in range(s, t + 1) if f in theo and theo[f]["eye"] == "open"]
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"eyes_closed có {len(mo)} frame eye=open")
            else:
                dung = sum(1 for r in cac if r[cot] == gt)
                if dung * 2 < len(cac):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"{ten}: chỉ {dung}/{len(cac)} frame {cot}={gt}")
        # b) đoạn nhãn dài mà thiếu sự kiện
        for ten, (cot, gt), toi_thieu in (("eyes_closed", ("eye", "closed"), 16),
                                          ("yawn", ("mouth", "yawn"), 30),
                                          ("phone", ("gaze", "phone"), 30)):
            day = [n and theo.get(f, {}).get(cot) == gt for f in range(n)]
            for a, b in runs(day):
                if b - a + 1 < toi_thieu:
                    continue
                phu = sum(1 for f in range(a, b + 1) if any(s <= f <= t for s, t in hop[ten]))
                if phu * 2 < (b - a + 1):
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {b-a+1} frame, sự kiện {ten} phủ {phu}")
        # d) hai sự kiện cùng loại chồng nhau
        for ten, ds in hop.items():
            ds = sorted(ds)
            for (s1, t1), (s2, t2) in zip(ds, ds[1:]):
                if s2 <= t1:
                    flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"{ten} {s1}-{t1} chồng {s2}-{t2}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frows in L["frames"].items():
        ear = {"mattrai": {}, "matphai": {}}
        for r in frows:
            fr = int(r["frame"])
            d = diem_dung_duoc(L, clip, fr)
            for m in ear:
                v = ear_mat(d, m)
                if v is not None:
                    ear[m][fr] = v
        nhan = {int(r["frame"]): r["eye"] for r in frows}
        for m, ev in ear.items():
            mo = [v for f, v in ev.items() if nhan.get(f) == "open"]
            if len(mo) < 5:
                continue
            muc_mo = statistics.median(mo)
            n = max(nhan) + 1
            thap = [nhan.get(f) == "open" and f in ev and ev[f] < 0.45 * muc_mo for f in range(n)]
            for a, b in runs(thap):
                if b - a + 1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                         f"{m}: eye=open nhưng EAR thấp hơn 45% mức mở {muc_mo:.3f} (min {min(ev[f] for f in range(a, b+1)):.3f})")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(list)  # (clip, quy_tac) -> list[int]
    chi_tiet_mau = {}

    for clip, frows in L["frames"].items():
        for fr_row in frows:
            fr = int(fr_row["frame"])
            rows = L["diem"].get((clip, fr), [])

            # 1. Thiếu hẳn một skeleton trong frame
            skels_co = {r["skeleton"] for r in rows}
            thieu_sk = [s for s in SKELETON if s not in skels_co]
            if thieu_sk:
                loi[(clip, "thieu_skeleton")].append(fr)
                chi_tiet_mau.setdefault((clip, "thieu_skeleton"), f"thiếu skeleton: {','.join(thieu_sk)}")

            # 2. Point ID lặp trong cùng group
            theo_group = defaultdict(list)
            for r in rows:
                theo_group[r["group"]].append(r["point_id"])
            for grp, pids in theo_group.items():
                lap = [pid for pid, cnt in Counter(pids).items() if cnt > 1]
                if lap:
                    loi[(clip, "trung_point_id")].append(fr)
                    chi_tiet_mau.setdefault((clip, "trung_point_id"), f"group {grp} lặp point_id: {','.join(lap)}")
                    break

            # 3. Điểm vừa occluded=1 vừa outside=1
            occ_out = [r["point_id"] for r in rows if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                loi[(clip, "occ_va_out")].append(fr)
                chi_tiet_mau.setdefault((clip, "occ_va_out"), f"point_id {','.join(occ_out)} vừa occluded vừa outside")

            # 4. Đảo trái/phải theo ảnh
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

    for (clip, quy_tac), frames in loi.items():
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", quy_tac, "cao", "Bài 3", chi_tiet_mau[(clip, quy_tac)])

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    (Hiếu) Mặt nạ có thể gồm nhiều polygon (vd. tách quanh bàn tay) -> tô hết vào cùng một ảnh.
    Người bị che cả hai vai thì không thấy dây để vẽ: để quy tắc belt_khong_can_cu xử lý,
    không cờ thieu_mat_na (tránh cờ nhầm khi lỗi thật là belt đoán).
    """
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        w, h = kich_thuoc.get(img, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        masks = {b["id"]: mat_na_nhi_phan(b, w, h) for b in belts}
        cheo = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        ghe_co_cheo = {b.get("attributes", {}).get("seat") for b in cheo}
        for p in persons:
            at = p.get("attributes", {})
            vis = pose_visible(L, p["id"])
            # 1. belt=fastened mà ghế đó không có mặt nạ dây chéo
            #    (mặt nạ chéo có tâm nằm trong box người cũng tính là có: seat của người có thể
            #     gán sai, lỗi đó thuộc quy tắc ghế, không phải thiếu mặt nạ)
            x, y, bw, bh = p["bbox"]
            co_trong_box = any(x <= b["bbox"][0] + b["bbox"][2] / 2 <= x + bw
                               and y <= b["bbox"][1] + b["bbox"][3] / 2 <= y + bh for b in cheo)
            if (at.get("belt") == "fastened" and at.get("seat") not in ghe_co_cheo and not co_trong_box
                    and (not L["pose"].get(p["id"]) or 6 in vis or 7 in vis)):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {at.get('seat')} belt=fastened nhưng không có mặt nạ part=diagonal")
            # 2. cổ tay Visible nằm trong mặt nạ dây chéo (mặt nạ chỉ tô pixel dây nhìn thấy)
            for b in cheo:
                m = masks[b["id"]]
                tay = [k for k in (10, 11) if k in vis
                       and 0 <= int(vis[k][0]) < w and 0 <= int(vis[k][1]) < h
                       and m[int(vis[k][1]), int(vis[k][0])]]
                if tay:
                    flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ dây chéo {b.get('attributes', {}).get('seat')} phủ cổ tay điểm "
                         + ",".join(map(str, tay)) + f" của person {p['id']}")
        # 3. hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        for i, b1 in enumerate(belts):
            for b2 in belts[i + 1:]:
                m1, m2 = masks[b1["id"]], masks[b2["id"]]
                nho = min(int(m1.sum()), int(m2.sum()))
                if nho == 0:
                    continue
                ty_le = int((m1 & m2).sum()) / nho
                if ty_le > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ dây trùng {ty_le:.0%} diện tích mặt nạ nhỏ hơn")

def mat_na_nhi_phan(a, w, h):
    """(Hiếu) Tô mọi polygon của một annotation ra mảng bool h×w."""
    import numpy as np
    from PIL import Image, ImageDraw
    im = Image.new("1", (w, h), 0)
    ve = ImageDraw.Draw(im)
    for poly in a.get("segmentation") or []:
        if len(poly) >= 6:
            ve.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1)
    return np.array(im, dtype=bool)

def pose_visible(L, person_id):
    """(Hiếu, theo cách đọc của Long ở TODO-7) point -> (x, y) cho điểm Visible:
    có toạ độ, occluded=0, outside=0."""
    return {k: (float(r["x"]), float(r["y"])) for k, r in L["pose"].get(person_id, {}).items()
            if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"}

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    (Long) Visible = có toạ độ, occluded=0, outside=0. Box nối với pose qua person_ann_id.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            aid = a["id"]; vt = f"ann={aid}"
            seat = a.get("attributes", {}).get("seat", "?")
            pts = L["pose"].get(aid, {})
            # 1. person không có skeleton nào
            if not pts:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", f"person ghế {seat} không có pose")
                continue
            # 2. điểm vừa occluded vừa outside (chỉ được chọn một trạng thái)
            occ_out = [k for k, r in pts.items() if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4",
                     "điểm vừa Occluded vừa Outside: " + ",".join(map(str, sorted(occ_out))))
            vis = {k: (float(r["x"]), float(r["y"])) for k, r in pts.items()
                   if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"}
            # 3. dưới 6 điểm Visible, còn mốc đầu 1–5, mà chưa ghi UNCERTAIN_SCOPE
            scope = next((r["scope"] for r in pts.values() if r["scope"]), "")
            if (len(vis) < NGUONG_POSE_VISIBLE and any(k in vis for k in MOC_DAU)
                    and scope != "UNCERTAIN_SCOPE"):
                flag("oms", img, vt, "pose_thieu_scope", "tb", "Bài 4",
                     f"pose ghế {seat} chỉ {len(vis)}/17 Visible mà không ghi UNCERTAIN_SCOPE")
            # 4. L/R theo ảnh: điểm lẻ (L) phải ở bên trái ảnh -> x(7) < x(6), x(13) < x(12)
            dao = [f"{l}/{r}" for r, l in ((6, 7), (12, 13))
                   if l in vis and r in vis and vis[l][0] > vis[r][0]]
            if dao:
                flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4",
                     f"pose ghế {seat} đảo L/R ở cặp {','.join(dao)} (L = số lẻ = trái ảnh)")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí.
    (Long) Không cờ lại các ca checker cơ bản đã bắt (Ho_Ten, 'GPS <toạ độ>')."""
    ho = r"(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)"
    ten = re.compile(rf"(?<![a-z]){ho}[._][a-z]+(?:[._][a-z]+)?", re.I)
    ten_co_ban = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    toa_do = re.compile(r"-?\d{1,3}\.\d{3,}\s*[,;]\s*-?\d{1,3}\.\d{3,}")
    gps_co_ban = re.compile(r"(?:GPS|gps)\D{0,5}-?\d{1,3}\.\d+\s*[,;]\s*-?\d{1,3}\.\d+")
    bien_so = re.compile(r"(?<!\d)\d{2}[A-Z]{1,2}\d?[- ]?\d{3}\.?\d{2}(?!\d)")
    for r in L["manifest"]:
        chuoi = r["file"] + " " + r["ghi_chu"]
        m = ten.search(chuoi)
        if m and not ten_co_ban.search(chuoi):
            flag("hoso", r["file"], "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                 "tên người dạng chữ thường: " + m.group())
        m = toa_do.search(r["ghi_chu"])
        if m and not gps_co_ban.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                 "toạ độ không kèm chữ GPS: " + m.group())
        m = bien_so.search(r["ghi_chu"])
        if m:
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2",
                 "biển số xe: " + m.group())

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    for clip, frows in L["frames"].items():
        d_mar = {}
        for r in frows:
            fr = int(r["frame"])
            v = mar(diem_dung_duoc(L, clip, fr))
            if v is not None:
                d_mar[fr] = v
        if d_mar:
            nhan = {int(r["frame"]): r["mouth"] for r in frows}
            # mức "môi mở" = MAR vượt ngưỡng 0,5 (ngáp thật ~ >0,6; đóng/nói < 0,4)
            cao = [f in d_mar and d_mar[f] >= 0.6 and nhan[f] not in ("yawn", "occluded") for f in range(max(nhan) + 1)]
            for a, b in runs(cao):
                if b - a + 1 >= 10:
                    flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS",
                         f"MAR cao {b-a+1} frame mà mouth không phải yawn")
    ky_vong = {}
    for sc, r in L["kich_ban"].items():
        ky_vong[sc] = dict(x.split("=") for x in re.split(r"[;,\s]+", r["su_kien_ky_vong"]) if "=" in x)
    # kịch bản của clip lấy từ manifest
    sc_clip = {}
    for r in L["manifest"]:
        if r["file"].endswith(".mp4"):
            sc_clip[os.path.splitext(os.path.basename(r["file"]))[0]] = r["scenario"]
    for clip, evs in L["events"].items():
        sc = sc_clip.get(clip)
        if sc not in ky_vong:
            continue
        dem = Counter(e["event"] for e in evs)
        for ten in SU_KIEN:
            if int(ky_vong[sc].get(ten, 0)) != dem.get(ten, 0):
                flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                     f"{sc}: kỳ vọng {ten}={ky_vong[sc].get(ten,0)}, có {dem.get(ten,0)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh).
    (Hiếu) Ghế trẻ em trống là hợp lệ. Để bớt cờ nhầm, chỉ cờ ghe_tre_khong_tre khi lòng ghế
    có hình (độ lệch chuẩn pixel > 12; ghế trống ~3, ghế có trẻ ~24–27 trên lô luyện)."""
    import numpy as np
    from PIL import Image
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    file_anh = {im["id"]: im["file_name"] for im in L["coco"]["images"]}

    def ghe_cua_diem(x, y):
        return next((s for s, (x1, y1, x2, y2) in vung.items() if x1 <= x <= x2 and y1 <= y <= y2), None)

    def trong_box(x, y, b):
        bx, by, bw, bh = b["bbox"]
        return bx <= x <= bx + bw and by <= y <= by + bh

    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        cheo = {a.get("attributes", {}).get("seat") for a in anns
                if ten[a["category_id"]] == "seatbelt" and a.get("attributes", {}).get("part") == "diagonal"}
        for p in persons:
            at = p.get("attributes", {}); vt = f"ann={p['id']}"
            pts = L["pose"].get(p["id"], {})
            co_td = {k: (float(r["x"]), float(r["y"])) for k, r in pts.items()
                     if r["x"] != "" and r["outside"] == "0"}
            # 1. seat theo trung điểm hông 12–13 (không theo đầu: người nghiêng đầu sang ghế bên)
            #    Bỏ qua khi ghế đã bị trung_ghe cờ (2 người lớn cùng ghế): tránh cờ trùng một lỗi.
            cung_ghe = [q.get("attributes", {}).get("age") for q in persons
                        if q.get("attributes", {}).get("seat") == at.get("seat")]
            da_trung_ghe = len(cung_ghe) > 1 and not (len(cung_ghe) == 2 and set(cung_ghe) == {"adult", "child"})
            if 12 in co_td and 13 in co_td and at.get("seat") and not da_trung_ghe:
                hx = (co_td[12][0] + co_td[13][0]) / 2; hy = (co_td[12][1] + co_td[13][1]) / 2
                s = ghe_cua_diem(hx, hy)
                if s and s != at["seat"]:
                    flag("oms", img, vt, "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"seat={at['seat']} nhưng trung điểm hông ({hx:.0f},{hy:.0f}) nằm trong vùng {s}")
            # 2. belt=fastened mà hai vai không Visible và không có mặt nạ dây chéo làm căn cứ
            vis = pose_visible(L, p["id"])
            if (at.get("belt") == "fastened" and pts and 6 not in vis and 7 not in vis
                    and at.get("seat") not in cheo):
                flag("oms", img, vt, "belt_khong_can_cu", "tb", "Bài 1",
                     f"ghế {at.get('seat')} belt=fastened nhưng hai vai bị che, không thấy dây (nên là unknown)")
        for c in ghe_tre:
            s_ghe = c.get("attributes", {}).get("seat")
            ben_trong = [p for p in persons
                         if trong_box(p["bbox"][0] + p["bbox"][2] / 2, p["bbox"][1] + p["bbox"][3] / 2, c)]
            # 3. person nằm trong box child_seat nhưng khác seat
            for p in ben_trong:
                if p.get("attributes", {}).get("seat") != s_ghe:
                    flag("oms", img, f"ann={c['id']};{p['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person {p['id']} nằm trong ghế trẻ em {s_ghe} nhưng seat="
                         f"{p.get('attributes', {}).get('seat')}")
            # 4. child_seat không có trẻ cùng ghế
            co_tre = any(p.get("attributes", {}).get("seat") == s_ghe
                         and p.get("attributes", {}).get("age") == "child" for p in persons)
            if co_tre or ben_trong:
                continue
            duong_dan = os.path.join(L["thu_muc"], "oms", "anh", file_anh.get(img, ""))
            if not os.path.exists(duong_dan):
                continue
            x, y, w, h = c["bbox"]
            xam = np.asarray(Image.open(duong_dan).convert("L"), dtype=float)
            long_ghe = xam[int(y + h * .2):int(y + h * .8), int(x + w * .25):int(x + w * .75)]
            if long_ghe.size and long_ghe.std() > 12:
                flag("oms", img, f"ann={c['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"ghế trẻ em {s_ghe} không có person child nhưng lòng ghế có hình "
                     f"(std={long_ghe.std():.0f}): mở ảnh xem có thiếu nhãn trẻ")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    def _la_dao_trai_phai(diem):
        for sk_trai, sk_phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xs_t = [diem[p][0] for p in SKELETON[sk_trai] if p in diem]
            xs_p = [diem[p][0] for p in SKELETON[sk_phai] if p in diem]
            if xs_t and xs_p and (sum(xs_t) / len(xs_t)) >= (sum(xs_p) / len(xs_p)):
                return True
        return False

    loi = defaultdict(list)
    chi_tiet_mau = {}

    for clip, frows in L["frames"].items():
        prev_fr, prev_diem, prev_dao, prev_ngoai_skels = None, None, False, set()
        for fr_row in frows:
            fr = int(fr_row["frame"])
            x1, y1 = float(fr_row["face_x1"]), float(fr_row["face_y1"])
            x2, y2 = float(fr_row["face_x2"]), float(fr_row["face_y2"])
            w = x2 - x1
            diem = diem_dung_duoc(L, clip, fr)

            # 1. Điểm nằm ngoài hộp mặt
            ngoai = [pid for pid, (x, y) in diem.items() if not (x1 <= x <= x2 and y1 <= y <= y2)]
            ngoai_skels = {sk for sk, pids in SKELETON.items() if any(p in ngoai for p in pids)}
            dao = _la_dao_trai_phai(diem)
            if ngoai:
                loi[(clip, "diem_ngoai_hop", "tb")].append(fr)
                chi_tiet_mau.setdefault((clip, "diem_ngoai_hop"), f"điểm ngoài hộp mặt: {','.join(str(p) for p in ngoai)}")

            # 2. Skeleton nhảy > 10% bề rộng mặt giữa hai frame liên tiếp
            if prev_diem is not None and fr - prev_fr == 1 and w > 0:
                for sk, pids in SKELETON.items():
                    if sk in ("mattrai", "matphai", "longmaytrai", "longmayphai") and (dao or prev_dao):
                        continue
                    if sk in ngoai_skels or sk in prev_ngoai_skels:
                        continue
                    chung = [p for p in pids if p in diem and p in prev_diem]
                    if not chung:
                        continue
                    cx0 = sum(prev_diem[p][0] for p in chung) / len(chung)
                    cy0 = sum(prev_diem[p][1] for p in chung) / len(chung)
                    cx1 = sum(diem[p][0] for p in chung) / len(chung)
                    cy1 = sum(diem[p][1] for p in chung) / len(chung)
                    if math.hypot(cx1 - cx0, cy1 - cy0) > 0.10 * w:
                        loi[(clip, "nhay_diem", "tb")].append(fr)
                        chi_tiet_mau.setdefault((clip, "nhay_diem"), f"skeleton {sk} nhảy >10% bề rộng mặt")
                        break

            # 3. Thứ tự dọc: mắt < mũi < miệng (mức thấp; mặt ngửa head=up là hợp lệ)
            if fr_row.get("head") != "up":
                mat_y = [diem[p][1] for p in range(14, 30) if p in diem]
                mui_y = [diem[p][1] for p in range(10, 14) if p in diem]
                mieng_y = [diem[p][1] for p in range(30, 50) if p in diem]
                if mat_y and mui_y and mieng_y:
                    ym = sum(mat_y) / len(mat_y)
                    yn = sum(mui_y) / len(mui_y)
                    yk = sum(mieng_y) / len(mieng_y)
                    if not (ym < yn < yk):
                        loi[(clip, "thu_tu_doc", "thap")].append(fr)
                        chi_tiet_mau.setdefault((clip, "thu_tu_doc"), f"thứ tự dọc bất thường (mắt={ym:.1f}, mũi={yn:.1f}, miệng={yk:.1f})")

            prev_fr, prev_diem, prev_dao, prev_ngoai_skels = fr, diem, dao, ngoai_skels

    for (clip, quy_tac, muc), frames in loi.items():
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", quy_tac, muc, "Bài 3", chi_tiet_mau[(clip, quy_tac)])

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    # TODO-1 đã thay hoso_thieu_phieu_co_ban -> bỏ khỏi danh sách để không cờ nhầm synthetic.
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
