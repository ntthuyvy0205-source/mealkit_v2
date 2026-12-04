"""Sinh 3 notebook từ mã nguồn (để cell luôn đồng bộ với src/mealkit). Chạy: python tools/tao_notebook.py"""
from pathlib import Path
import nbformat as nbf

GOC = Path(__file__).resolve().parents[1]
THU_MUC = GOC / "notebooks"
THU_MUC.mkdir(exist_ok=True)

DAU = '''import os, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
GOC = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "src" / "mealkit").exists())
sys.path.insert(0, str(GOC / "src"))
CHE_DO = os.environ.get("MEALKIT_MODE", "QUICK")     # "QUICK" để thử nhanh, "FULL" để chạy đầy đủ (đặt MEALKIT_MODE=FULL)
import numpy as np, pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 40)
from mealkit.config import tao_cau_hinh
from mealkit.io_utils import thiet_lap_logging
from mealkit.pipeline import ThucNghiem
thiet_lap_logging()
ch = tao_cau_hinh(CHE_DO)
ch.tao_thu_muc()
print("Chế độ:", ch.che_do, "| thư mục gốc:", ch.thu_muc_goc, "| kết quả:", ch.thu_muc_ra)'''

MOI_TRUONG = '''import importlib, platform
thieu = []
for ten in ["numpy", "pandas", "scipy", "sklearn", "lightgbm", "matplotlib"]:
    try:
        m = importlib.import_module(ten); print(f"{ten:12s} {getattr(m, '__version__', '?')}")
    except Exception as e:
        thieu.append(ten); print(f"{ten:12s} THIẾU ({e})")
print("Python", platform.python_version(), "|", platform.platform())
assert not thieu, f"Cài các thư viện còn thiếu bằng: pip install -r requirements.txt  -> {thieu}"
assert (ch.thu_muc_nguon / "recipes.csv").exists() and (ch.thu_muc_nguon / "reviews.csv").exists(), (
    f"Không thấy dữ liệu Food.com trong {ch.thu_muc_nguon}. Đặt recipes.csv và reviews.csv vào đó hoặc đặt biến môi trường MEALKIT_ROOT.")
print("✔ Môi trường và dữ liệu nguồn sẵn sàng")'''


def nb_moi(cells):
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    for loai, nd in cells:
        nb.cells.append(nbf.v4.new_markdown_cell(nd.strip()) if loai == "md" else nbf.v4.new_code_cell(nd.strip()))
    return nb


# =====================================================================  NOTEBOOK 01
NB01 = [
("md", """# 01 — Xử lý dữ liệu, gán nhãn, chia thời gian và Ground Truth
**Mục đích:** đọc Food.com, kiểm toán chất lượng, làm sạch công thức Meal-kit, liên kết đánh giá, gán nhãn 4 loại phản hồi, chia Train/Validation/Test theo thời gian, tạo Ground Truth cho các cửa sổ 30/90/180/365 ngày và các mốc huấn luyện.

**Cách chạy:** chạy lần lượt từ trên xuống. Mặc định chế độ `QUICK` (10% người dùng, để bắt lỗi nhanh). Khi mọi ô đều xanh, đặt biến môi trường `MEALKIT_MODE=FULL` rồi chạy lại để có kết quả thật.

**Nguyên tắc:** không ghi đè dữ liệu gốc; mọi file kết quả nằm trong thư mục kết quả của chế độ đang chạy; file cũ được sao lưu vào `_sao_luu/` trước khi bị ghi đè."""),
("md", "## Bước 0 — Thiết lập cấu hình\nĐọc cấu hình trung tâm (`src/mealkit/config.py`). Không có đường dẫn cứng; thư mục gốc là thư mục chứa `src/mealkit`, hoặc biến môi trường `MEALKIT_ROOT`."),
("code", DAU),
("md", "## Bước 1 — Kiểm tra môi trường và dữ liệu nguồn\n**Đầu ra:** phiên bản thư viện; dừng ngay nếu thiếu thư viện hoặc thiếu `Foodcom/recipes.csv`, `Foodcom/reviews.csv`."),
("code", MOI_TRUONG),
("md", """## Bước 2 — Bảng kiểm toán code của các notebook phiên bản trước
**Đầu vào:** các phát hiện đối chiếu với bản sao lưu notebook cũ (`src/mealkit/kiem_toan.py`).
**Đầu ra:** `bao_cao_kiem_toan_code.csv` với các cột Notebook | Bước/Cell | Phương pháp hiện tại | Vấn đề | Mức độ nghiêm trọng | Giải pháp | Xử lý trong v2."""),
("code", """from mealkit.kiem_toan import bang_kiem_toan
tn = ThucNghiem(ch)          # đọc, làm sạch, gán nhãn, chia thời gian (có cache theo tham số + dữ liệu + mã nguồn)
kt = bang_kiem_toan()
tn.luu_bao_cao("bao_cao_kiem_toan_code.csv", kt)
display(kt["Mức độ nghiêm trọng"].value_counts().rename("số vấn đề").to_frame())
display(kt[["Notebook", "Bước/Cell", "Vấn đề", "Mức độ nghiêm trọng"]])"""),
("md", """## Bước 3 — Kiểm toán dữ liệu gốc (chỉ đọc)
Kiểm tra: mã trùng/thiếu, ngày không hợp lệ, điểm ngoài 0–5, đánh giá trỏ tới công thức không tồn tại, ngày chỉnh sửa sớm hơn ngày nộp.
**Lưu ý:** điểm 0 được xử lý là *không xác định*, không phải phản hồi tiêu cực."""),
("code", """kt_goc = tn.bao_cao["kiem_toan"]
tn.luu_bao_cao("kiem_toan_du_lieu_goc.csv", kt_goc)
display(kt_goc)"""),
("md", """## Bước 4 — Làm sạch công thức Meal-kit
Điều kiện (chỉ dựa trên thuộc tính của chính công thức, nên không gây rò rỉ thời gian): ngày đăng hợp lệ, tổng thời gian 1–120 phút, 2–20 nguyên liệu, calo > 0, dinh dưỡng hữu hạn và không âm.
**Đầu ra:** `nhat_ky_lam_sach_cong_thuc.csv`."""),
("code", """nk = tn.bao_cao["nhat_ky_ct"]
tn.luu_bao_cao("nhat_ky_lam_sach_cong_thuc.csv", nk)
display(nk)
ct = tn.ct
assert ct["ma_cong_thuc"].is_unique and ct["ma_cong_thuc"].is_monotonic_increasing
assert ct["tong_thoi_gian_phut"].between(*ch.thoi_gian_phut).all() and ct["so_nguyen_lieu"].between(*ch.so_nguyen_lieu).all()
assert (ct["calo"] > 0).all() and np.isfinite(ct.select_dtypes("number")).all().all()
print("✔ Công thức sạch:", f"{len(ct):,}")"""),
("md", """## Bước 5 — Liên kết đánh giá với công thức
Loại: mã/điểm không hợp lệ, công thức ngoài danh mục sạch, ngày không hợp lệ, **đánh giá trước ngày đăng công thức**, và cặp (người dùng, công thức) trùng (giữ tương tác sớm nhất). Thời điểm của tương tác là ngày nộp đánh giá (`ngay_danh_gia`), không dùng ngày chỉnh sửa.
**Đầu ra:** `nhat_ky_lien_ket_danh_gia.csv`."""),
("code", """nk2 = tn.bao_cao["nhat_ky_dg"]
tn.luu_bao_cao("nhat_ky_lien_ket_danh_gia.csv", nk2)
display(nk2)
tt = tn.tt
assert not tt.duplicated(["ma_nguoi_dung", "ma_cong_thuc"]).any()
assert tt["ma_cong_thuc"].isin(tn.ct["ma_cong_thuc"]).all()
print("✔ Tương tác hợp lệ:", f"{len(tt):,}", "| người dùng:", f"{tt['ma_nguoi_dung'].nunique():,}")"""),
("md", """## Bước 6 — Gán nhãn liên quan (4 loại phản hồi)
| Điểm | `loai_phan_hoi` | `nhan_lien_quan` | Ghi chú |
|---|---|---|---|
| 5 | dương | 3 | tích cực mạnh |
| 4 | dương | 2 | tích cực |
| 3 | trung lập | 1 | KHÔNG gộp vào âm |
| 1–2 | âm | 0 | phản hồi tiêu cực thật |
| 0 | không xác định | −1 | không phải phản hồi âm |
| (chưa tương tác) | giả định | 0 | *giả định*, không phải phản hồi âm; chỉ dùng làm mẫu huấn luyện |

Nhãn nhị phân cũ (`thich`: 4–5 = 1, 1–3 = 0) được giữ để đối chiếu. **Đầu ra:** `thong_ke_nhan_lien_quan.csv`."""),
("code", """tk_nhan = tn.bao_cao["thong_ke_nhan"]
tn.luu_bao_cao("thong_ke_nhan_lien_quan.csv", tk_nhan)
display(tk_nhan)
d = tn.tt
assert (d.loc[d["diem_danh_gia"] == 0, "loai_phan_hoi"] == "khong_xac_dinh").all()
assert (d.loc[d["diem_danh_gia"] == 3, "loai_phan_hoi"] == "trung_lap").all()
assert set(d.loc[d["loai_phan_hoi"] == "am", "diem_danh_gia"]) <= {1, 2}
print("✔ Nhãn hợp lệ")"""),
("md", """## Bước 7 — Chia Train / Validation / Test theo thời gian (70/15/15)
Chia toàn cục theo ngày đánh giá. Kiểm tra bắt buộc: ba tập không chồng thời gian và không trùng mã đánh giá. Validation dùng để *chọn* cấu hình; Test chỉ dùng để *kiểm chứng*.
**Đầu ra:** `thong_ke_chia_du_lieu.csv`."""),
("code", """tk_chia = tn.bao_cao["thong_ke_chia"]
tn.luu_bao_cao("thong_ke_chia_du_lieu.csv", tk_chia)
display(tk_chia)
cs = tn.cs
assert cs.train["ngay_danh_gia"].max() < cs.validation["ngay_danh_gia"].min() <= cs.validation["ngay_danh_gia"].max() < cs.test["ngay_danh_gia"].min()
print("✔ Không chồng thời gian. Mốc Validation:", cs.moc_validation, "| mốc Test:", cs.moc_test)"""),
("md", """## Bước 8 — Ground Truth cho Validation và Test, các cửa sổ 30/90/180/365 ngày
**Định nghĩa (giống nhau cho mọi mô hình):** tương tác tích cực (4–5 sao) của người dùng *có lịch sử tích cực trước mốc*, trên công thức *chưa từng tương tác* và *đã đăng tại mốc dự đoán*, trong cửa sổ `[mốc, mốc + W)`. Người dùng được giữ nếu còn ít nhất một Ground Truth sau lọc.
Cột `cua_so_day_du` cho biết cửa sổ có nằm trọn trong dữ liệu hay bị cắt ở cuối.
**Đầu ra:** `thong_ke_ground_truth.csv`."""),
("code", """hang = []
for tap in ("validation", "test"):
    for w in ch.cac_cua_so:
        gd = tn.giai_doan(tap, w)
        hang.append({**gd["thong_ke"], "cua_so_day_du": gd["cua_so_day_du"]})
tk_gt = pd.DataFrame(hang)
tn.luu_bao_cao("thong_ke_ground_truth.csv", tk_gt)
display(tk_gt[["tap", "so_ngay", "cua_so_day_du", "nguoi_dung_co_lich_su_tich_cuc", "tuong_tac_trong_cua_so", "muc_tieu_truoc_loc",
               "muc_tieu_da_tuong_tac_bi_loai", "muc_tieu_chua_dang_bi_loai", "nguoi_dung_co_ground_truth", "so_ground_truth",
               "gt_moi_nguoi_trung_vi", "gt_moi_nguoi_toi_da"]])
for tap in ("validation", "test"):
    gd = tn.giai_doan(tap)
    ls = gd["lich_su"]; gt = gd["gt"]
    assert not (set(zip(ls["u"], ls["i"])) & set(zip(gt["u"], gt["i"]))), "GT chứa món đã tương tác"
    assert set(gt["u"]) <= set(ls.loc[ls["thich"] == 1, "u"]), "GT có người dùng không có lịch sử tích cực"
    assert ls["ngay_danh_gia"].max() < gd["moc"]
print("✔ Ground Truth hợp lệ (không rò rỉ lịch sử)")"""),
("md", """## Bước 9 — Mốc huấn luyện LightGBM (chỉ dùng dữ liệu Train)
Mốc đầu cách đầu Train `moc_dau_sau_ngay` ngày, các mốc cách nhau `buoc_moc_ngay` ngày, mỗi cửa sổ huấn luyện dài `cua_so_chinh` ngày và **kết thúc trong Train**. Mỗi mốc chỉ dùng lịch sử *trước* mốc.
**Đầu ra:** `thong_ke_ground_truth_huan_luyen.csv`."""),
("code", """ds_mt = tn.muc_tieu_huan_luyen()
tk_hl = tn.bao_cao["thong_ke_ground_truth_huan_luyen"]
tn.luu_bao_cao("thong_ke_ground_truth_huan_luyen.csv", tk_hl)
display(tk_hl[["ma_moc", "moc", "nguoi_dung_co_lich_su_tich_cuc", "nguoi_dung_co_ground_truth", "so_ground_truth", "so_quan_sat_khac"]])
assert len(ds_mt) >= 3, "Quá ít mốc huấn luyện"
assert all(m["moc"] + pd.Timedelta(days=ch.cua_so_chinh) <= tn.cs.train["ngay_danh_gia"].max() for m in ds_mt)
print(f"✔ {len(ds_mt)} mốc huấn luyện, cửa sổ kết thúc trong Train")"""),
("md", """## Bước 10 — Đối chiếu với bản cũ (chỉ có ý nghĩa ở chế độ FULL)
Yêu cầu nghiên cứu: *giữ nguyên các mốc chia thời gian cũ nếu không phát hiện vấn đề*. Ô này so mốc Validation/Test, số mốc huấn luyện và tổng mục tiêu huấn luyện của bản mới với giá trị trong notebook cũ. Các giá trị cũ là số tham chiếu lấy từ notebook cũ, **không** phải kết quả mới. Khác biệt nhỏ về tổng mục tiêu là bình thường (định nghĩa lọc mới gắn chặt với mốc dự đoán, loại đánh giá trước ngày đăng công thức, giữ tương tác sớm nhất của mỗi cặp); mốc chia phải khớp nếu dữ liệu và bộ lọc giống nhau."""),
("code", """moc_cu = {"validation": pd.Timestamp(ch.moc_validation_cu), "test": pd.Timestamp(ch.moc_test_cu)}
ss = pd.DataFrame([
    {"muc": "mốc Validation", "ban_cu": str(moc_cu["validation"]), "ban_moi": str(tn.cs.moc_validation), "khop": tn.cs.moc_validation == moc_cu["validation"]},
    {"muc": "mốc Test", "ban_cu": str(moc_cu["test"]), "ban_moi": str(tn.cs.moc_test), "khop": tn.cs.moc_test == moc_cu["test"]},
    {"muc": "số mốc huấn luyện", "ban_cu": ch.so_moc_huan_luyen_cu, "ban_moi": len(ds_mt), "khop": len(ds_mt) == ch.so_moc_huan_luyen_cu},
    {"muc": "tổng mục tiêu huấn luyện trước lọc", "ban_cu": ch.tong_muc_tieu_huan_luyen_truoc_loc_cu, "ban_moi": int(tk_hl["muc_tieu_truoc_loc"].sum()), "khop": None},
    {"muc": "tổng mục tiêu huấn luyện sau lọc", "ban_cu": ch.tong_muc_tieu_huan_luyen_sau_loc_cu, "ban_moi": int(tk_hl["so_ground_truth"].sum()), "khop": None},
])
tn.luu_bao_cao("doi_chieu_voi_ban_cu.csv", ss)
display(ss)
if ch.che_do != "FULL":
    print("ℹ Chế độ QUICK dùng mẫu nhỏ nên không đối chiếu được; chạy FULL để so sánh.")
elif not (ss.loc[:1, "khop"].all()):
    print("⚠ Mốc chia khác bản cũ: kiểm tra bộ lọc/dữ liệu trước khi dùng kết quả.")"""),
("md", "## Checkpoint\nLiệt kê các file đã tạo của notebook này."),
("code", """for p in sorted(ch.thu_muc_bao_cao.glob("*.csv")):
    print(p.name, f"({p.stat().st_size/1024:.1f} KB)")
print("✔ Notebook 01 hoàn tất. Tiếp theo: 02_dac_trung_va_mo_hinh.ipynb")"""),
]

# =====================================================================  NOTEBOOK 02
NB02 = [
("md", """# 02 — Đặc trưng point-in-time, negative sampling và huấn luyện LightGBM
**Mục đích:** (1) mô tả lược đồ đặc trưng; (2) chứng minh đặc trưng *point-in-time* (báo cáo rò rỉ); (3) so sánh 5 chiến lược × 4 tỷ lệ negative sampling (+ cấu hình cũ 99 mẫu) và **chọn trên Validation**; (4) tối ưu siêu tham số LightGBM và baseline trên Validation; (5) lưu mô hình cuối cùng.

**Nguyên tắc:** Test không được dùng để chọn bất cứ thứ gì trong notebook này. Mục tiêu *không* phải làm LightGBM thắng Most Popular; mọi kết quả (kể cả bất lợi) đều được ghi lại."""),
("md", "## Bước 0 — Thiết lập"),
("code", DAU),
("code", MOI_TRUONG),
("md", "## Bước 1 — Nạp dữ liệu từ cache (đã tạo ở notebook 01)"),
("code", """tn = ThucNghiem(ch)
print(f"{len(tn.ct):,} công thức | {tn.n_nguoi:,} người dùng | {len(tn.tt):,} tương tác")"""),
("md", """## Bước 2 — Lược đồ đặc trưng và nhóm đặc trưng (cho Ablation)
Mỗi đặc trưng được tính **tại mốc dự đoán** chỉ từ lịch sử trước mốc và công thức đã đăng ≤ mốc: độ phổ biến, thống kê người dùng, cosine TF-IDF giữa hồ sơ người dùng và món, thời gian nấu, dinh dưỡng (chuẩn hóa point-in-time), độ tin cậy, điểm SVD cộng tác.
**Đầu ra:** `feature_schema.csv`."""),
("code", """from mealkit import features as F
schema = pd.DataFrame([{"dac_trung": t, "nhom": g} for g, ds in F.NHOM_DAC_TRUNG.items() for t in ds])
tn.luu_bao_cao("feature_schema.csv", schema)
display(schema.groupby("nhom")["dac_trung"].apply(list).to_frame())
print("Tổng số đặc trưng:", len(F.TEN_DAC_TRUNG))"""),
("md", """## Bước 3 — Báo cáo kiểm tra rò rỉ dữ liệu (point-in-time)
So sánh TF-IDF/StandardScaler fit **toàn bộ** công thức (cách cũ) với fit **point-in-time** tại từng mốc: số công thức tương lai bị lẫn vào, số từ chỉ xuất hiện ở tương lai, độ lệch IDF, độ lệch trung bình/độ lệch chuẩn của scaler. Assertion: ngày đăng lớn nhất của tập fit ≤ mốc.
**Đầu ra:** `bao_cao_kiem_tra_data_leakage.csv`."""),
("code", """mocs = [m["moc"] for m in tn.muc_tieu_huan_luyen()] + [tn.cs.moc_validation, tn.cs.moc_test]
rr = F.bao_cao_ro_ri(tn.ct, mocs, ch)
rr.insert(1, "loai_moc", ["huan_luyen"] * (len(mocs) - 2) + ["validation", "test"])
tn.luu_bao_cao("bao_cao_kiem_tra_data_leakage.csv", rr)
display(rr[["ma_moc", "loai_moc", "ty_le_ct_tuong_lai_pct", "so_tu_chi_xuat_hien_o_tuong_lai", "idf_lech_tuyet_doi_tb",
            "scaler_mean_lech_toi_da", "scaler_std_lech_toi_da", "kiem_tra_ngay_dang_fit_le_moc"]])
assert rr["kiem_tra_ngay_dang_fit_le_moc"].all()
bd = tn.boi_canh("test")
assert bd.bd.ngay_dang_lon_nhat_fit <= tn.cs.moc_test and tn.giai_doan("test")["lich_su"]["ngay_danh_gia"].max() < tn.cs.moc_test
print("✔ Mọi tập fit chỉ chứa công thức đăng ≤ mốc; lịch sử < mốc")"""),
("md", """## Bước 4 — Chọn chiến lược và tỷ lệ negative sampling (trên Validation)
Năm chiến lược: `ngau_nhien`, `pho_bien`, `quan_sat` (1–3 sao thật), `kho` (hard negative: top-K điểm SVD chưa quan sát), `hon_hop`; tỷ lệ âm:dương 1:1, 1:5, 1:10, 1:20 và cấu hình cũ (99 mẫu âm cố định). Dùng siêu tham số mặc định để so sánh công bằng; mỗi cấu hình **huấn luyện lại**.
Chọn cấu hình có NDCG@10 Validation cao nhất; cột Test chỉ để báo cáo, không dùng chọn.
**Đầu ra:** `ket_qua_negative_sampling.csv`, `artifacts/chon_negative_sampling.json`."""),
("code", """import json
from mealkit import analysis as A, models as MD
ns = A.nhay_cam_negative_sampling(tn, MD.THAM_SO_MAC_DINH)
tn.luu_bao_cao("ket_qua_negative_sampling.csv", ns)
display(ns[["chien_luoc", "ty_le_am", "so_mau_duong", "so_mau_am", "so_vong", "NDCG@10_validation", "NDCG@10_test", "duoc_chon_theo_validation"]])
tot = ns.loc[ns["NDCG@10_validation"].idxmax()]
chon_cl = tot["chien_luoc"]; chon_tl = None if tot["ty_le_am"] == "cu_99_co_dinh" else int(str(tot["ty_le_am"]).split(":")[1])
(ch.thu_muc_ra / "artifacts").mkdir(exist_ok=True)
with open(ch.thu_muc_ra / "artifacts" / "chon_negative_sampling.json", "w", encoding="utf-8") as f:
    json.dump({"chien_luoc": chon_cl, "ty_le_am": chon_tl, "NDCG@10_validation": float(tot["NDCG@10_validation"])}, f, ensure_ascii=False, indent=2)
print("Chọn trên Validation:", chon_cl, "| tỷ lệ âm:", chon_tl if chon_tl else "cũ (99 cố định)")"""),
("md", """## Bước 4b — So sánh nhãn nhị phân, nhiều mức và có trọng số tin cậy (trên Validation)
Với chiến lược và tỷ lệ vừa chọn: (1) `nhi_phan` — 4–5 sao = 1; (2) `phan_bac` — 4 sao = 2, 5 sao = 3 (nhãn LambdaRank nhiều mức); (3) `tin_cay` — nhị phân, mẫu âm *giả định* có trọng số nhẹ hơn âm thật. Đánh giá luôn dùng Ground Truth nhị phân như nhau. Chọn trên Validation.
**Đầu ra:** `ket_qua_che_do_nhan.csv`."""),
("code", """nhan_df = A.so_sanh_che_do_nhan(tn, MD.THAM_SO_MAC_DINH, chon_cl, chon_tl)
tn.luu_bao_cao("ket_qua_che_do_nhan.csv", nhan_df)
display(nhan_df)
chon_nhan = nhan_df.loc[nhan_df["NDCG@10_validation"].idxmax(), "che_do_nhan"]
ch.che_do_nhan = chon_nhan
with open(ch.thu_muc_ra / "artifacts" / "chon_negative_sampling.json", "w", encoding="utf-8") as f:
    json.dump({"chien_luoc": chon_cl, "ty_le_am": chon_tl, "che_do_nhan": chon_nhan, "NDCG@10_validation": float(tot["NDCG@10_validation"])}, f, ensure_ascii=False, indent=2)
print("Chế độ nhãn được chọn trên Validation:", chon_nhan)"""),
("md", """## Bước 5 — Siêu tham số baseline (BPR-MF, ALS) trên Validation
Lưới nhỏ; chọn theo NDCG@10 Validation (ứng viên 999). **Đầu ra:** `ket_qua_tim_sieu_tham_so_co_so.csv`, `artifacts/tham_so_co_so.json`."""),
("code", """tsb, tsa, bang_co_so = tn.tim_tham_so_co_so()
tn.luu_bao_cao("ket_qua_tim_sieu_tham_so_co_so.csv", bang_co_so)
display(bang_co_so)
with open(ch.thu_muc_ra / "artifacts" / "tham_so_co_so.json", "w", encoding="utf-8") as f:
    json.dump({"BPR-MF": tsb, "ALS": tsa}, f, indent=2)
print("BPR-MF:", tsb, "| ALS:", tsa)"""),
("md", """## Bước 6 — Tối ưu siêu tham số LightGBM (random search trên Validation)
Cấu hình mặc định luôn là lần thử đầu. Mỗi lần thử: huấn luyện trên các mốc Train, dừng sớm theo NDCG@10 Validation, rồi đo lại NDCG@10 Validation theo đúng giao thức đánh giá. **Test không được dùng.**
**Đầu ra:** `ket_qua_tim_sieu_tham_so_lgbm.csv`, mô hình trong `artifacts/`, `do_quan_trong_dac_trung.csv`."""),
("code", """lgbm, bang_ts = tn.tim_tham_so_lgbm(chon_cl, chon_tl, che_do_nhan=chon_nhan)
tn.luu_bao_cao("ket_qua_tim_sieu_tham_so_lgbm.csv", bang_ts)
display(bang_ts)
MD.luu_ket_qua_lgbm(lgbm.kq, ch.thu_muc_ra / "artifacts")
tn.luu_bao_cao("do_quan_trong_dac_trung.csv", lgbm.kq.do_quan_trong)
display(lgbm.kq.do_quan_trong.head(15))
print(f"✔ Mô hình cuối: {lgbm.kq.so_vong_tot_nhat} vòng, thời gian huấn luyện {lgbm.kq.thoi_gian_huan_luyen_giay:.1f}s")"""),
("md", """## Bước 7 — (Tùy chọn) Ảnh hưởng thực tế của rò rỉ thời gian
Huấn luyện/đánh giá lại với đặc trưng `cu` (fit toàn bộ, **có rò rỉ**), `A` (point-in-time tại từng mốc) và `B` (đóng băng tại mốc đầu). Chênh lệch cho biết cách làm cũ đã làm sai lệch kết quả bao nhiêu trên dữ liệu của bạn. Đặt `CHAY_SO_SANH_RO_RI = False` để bỏ qua nếu tốn thời gian.
**Đầu ra:** `ket_qua_anh_huong_ro_ri.csv`."""),
("code", """CHAY_SO_SANH_RO_RI = True
if CHAY_SO_SANH_RO_RI:
    ro_ri = A.anh_huong_ro_ri(tn, lgbm.kq.tham_so, chon_cl, chon_tl)
    tn.luu_bao_cao("ket_qua_anh_huong_ro_ri.csv", ro_ri)
    display(ro_ri[["che_do_dac_trung", "y_nghia", "tap", "NDCG@10", "R@10", "HR@10", "MRR"]])
else:
    print("Bỏ qua theo cấu hình")"""),
("md", "## Checkpoint"),
("code", """print("Artifacts:", sorted(p.name for p in (ch.thu_muc_ra / "artifacts").glob("*")))
print("✔ Notebook 02 hoàn tất. Tiếp theo: 03_danh_gia_va_kiem_chung.ipynb")"""),
]

# =====================================================================  NOTEBOOK 03
NB03 = [
("md", """# 03 — Đánh giá, kiểm chứng thống kê và phân tích
**Mục đích:** so sánh mọi mô hình trên cùng Ground Truth và cùng tập ứng viên; kiểm định thống kê; độ nhạy với kích thước ứng viên (Sampled so với Full Ranking); ablation; nhiều seed; thiên lệch độ phổ biến; cold-start; cửa sổ đánh giá; benchmark; 10 biểu đồ; `EXPERIMENT_REPORT.md`.

**Nguyên tắc:** cấu hình (chiến lược âm, siêu tham số) đã được chọn trên Validation ở notebook 02. Test chỉ dùng để kiểm chứng. Mọi con số đều đến từ lần chạy này; không bảng/biểu đồ nào dựng sẵn."""),
("md", "## Bước 0 — Thiết lập"),
("code", DAU),
("code", MOI_TRUONG),
("md", "## Bước 1 — Nạp dữ liệu và cấu hình đã chọn (từ notebook 02)"),
("code", """import json
from mealkit import analysis as A, models as MD, bieu_do as BD, stats as S
tn = ThucNghiem(ch)
art = ch.thu_muc_ra / "artifacts"
assert (art / "lgbm_cuoi_cung.pkl").exists(), "Chạy notebook 02 trước"
chon = json.load(open(art / "chon_negative_sampling.json", encoding="utf-8"))
tsco = json.load(open(art / "tham_so_co_so.json", encoding="utf-8"))
ch.che_do_nhan = chon.get("che_do_nhan", "nhi_phan")
lgbm = MD.LightGBMXepHang(MD.doc_ket_qua_lgbm(art))
tham_so_tot = lgbm.kq.tham_so
GHI_CHU = (f"{ch.che_do} | cửa sổ {ch.cua_so_chinh} ngày | ứng viên = GT + {ch.so_ung_vien_chinh} mẫu chưa quan sát | "
           f"seed {ch.seed_chinh} | Food.com (không phải dữ liệu giao dịch Meal-kit)")
H = ch.thu_muc_hinh
print("Chiến lược âm:", chon, "\\nSiêu tham số LightGBM:", tham_so_tot)"""),
("md", """## Bước 2 — So sánh mô hình (Random, Most Popular, Content-Based TF-IDF, BPR-MF, ALS, LightGBM)
Cùng Ground Truth, cùng tập ứng viên (999 mẫu chưa quan sát), cùng quy tắc hòa điểm (điểm giảm dần, mã nhỏ trước). Baseline học lại trên lịch sử tại từng mốc (Train cho Validation, Train+Validation cho Test). Có CI 95% (bootstrap) cho NDCG@10.
**Đầu ra:** `ket_qua_so_sanh_mo_hinh.csv`; Hình 1 (so sánh mô hình) và Hình 9 (độ bao phủ)."""),
("code", """so_sanh, per_user, mo_hinh_tap = A.so_sanh_mo_hinh(tn, lgbm, tsco["BPR-MF"], tsco["ALS"])
tn.luu_bao_cao("ket_qua_so_sanh_mo_hinh.csv", so_sanh)
display(so_sanh[so_sanh["tap"] == "test"][["mo_hinh", "NDCG@10", "NDCG@10_ci95_thap", "NDCG@10_ci95_cao", "R@10", "HR@10", "MAP", "MRR", "Coverage@10", "Novelty@10", "Diversity@10", "so_nguoi"]])
BD.hinh_so_sanh_mo_hinh(so_sanh, H / "hinh1_so_sanh_mo_hinh.png", GHI_CHU)
BD.hinh_do_bao_phu(so_sanh, H / "hinh9_do_bao_phu.png", GHI_CHU)
nguoi_cmp = {k: v["u"].tolist() for k, v in per_user.items()}
assert len({tuple(v) for (tap, _), v in nguoi_cmp.items() if tap == "test"}) == 1, "Các mô hình phải được đánh giá trên cùng người dùng"
print("✔ Cùng tập người dùng cho mọi mô hình")"""),
("md", """## Bước 3 — Kiểm định thống kê ghép cặp (Test)
So sánh LightGBM với từng mô hình khác theo người dùng: bootstrap ≥ 10.000 lần (CI), kiểm định hoán vị dấu, Wilcoxon, **hiệu chỉnh Holm** trong mỗi chỉ số, effect size (Cohen's dz).
**Đầu ra:** `ket_qua_statistical_test.csv`; Hình 6 (khoảng tin cậy 95%)."""),
("code", """kd = A.kiem_dinh_thong_ke(tn, per_user, lgbm.ten, "test")
tn.luu_bao_cao("ket_qua_statistical_test.csv", kd)
display(kd[kd["chi_so"] == "NDCG@10"][["mo_hinh_A", "mo_hinh_B", "chenh_lech", "ci95_thap", "ci95_cao", "p_hoan_vi_holm", "p_wilcoxon_holm", "cohen_dz", "ket_luan"]])
BD.hinh_khoang_tin_cay(kd, H / "hinh6_khoang_tin_cay_95.png", GHI_CHU)"""),
("md", """## Bước 4 — Kích thước tập ứng viên (49/99/499/999/4999 mẫu chưa quan sát)
Tập ứng viên *lồng nhau* (cùng một hoán vị ngẫu nhiên theo seed) nên chênh lệch giữa các kích thước không do may rủi lấy mẫu. Chấm điểm một lần ở kích thước lớn nhất rồi tái dùng.
**Đầu ra:** `ket_qua_candidate_size.csv`; Hình 2."""),
("code", """cs_df = A.kich_thuoc_ung_vien(tn, mo_hinh_tap["test"], "test")
tn.luu_bao_cao("ket_qua_candidate_size.csv", cs_df)
display(cs_df.pivot(index="mo_hinh", columns="so_mau_am", values="NDCG@10"))
BD.hinh_kich_thuoc_ung_vien(cs_df, H / "hinh2_ndcg_theo_kich_thuoc_ung_vien.png", GHI_CHU)"""),
("md", """## Bước 5 — Sampled Ranking so với Full Ranking
Full Ranking xếp hạng *toàn bộ* công thức hợp lệ (đã đăng ≤ mốc, người dùng chưa tương tác), chia khối để tiết kiệm bộ nhớ. Với LightGBM, số người dùng được lấy mẫu (`so_nguoi_full_ranking`) để kiểm soát thời gian; so sánh với Sampled trên **cùng nhóm người dùng**. Cột `hang_NDCG@10_trong_giao_thuc` cho biết thứ hạng mô hình có đổi giữa hai giao thức không.
**Đầu ra:** `ket_qua_full_ranking.csv`; Hình 3."""),
("code", """fr = A.sampled_vs_full(tn, mo_hinh_tap["test"], "test")
tn.luu_bao_cao("ket_qua_full_ranking.csv", fr)
display(fr[["mo_hinh", "giao_thuc", "NDCG@10", "HR@10", "R@10", "so_nguoi", "so_ung_vien", "thoi_gian_giay", "hang_NDCG@10_trong_giao_thuc"]])
BD.hinh_sampled_vs_full(fr, H / "hinh3_sampled_vs_full.png", GHI_CHU)"""),
("md", "## Bước 6 — Ảnh hưởng của negative sampling\nĐọc kết quả huấn luyện lại từ notebook 02. **Đầu ra:** Hình 4."),
("code", """ns = pd.read_csv(ch.thu_muc_bao_cao / "ket_qua_negative_sampling.csv")
BD.hinh_negative_sampling(ns, H / "hinh4_negative_sampling.png", GHI_CHU)
display(ns[["chien_luoc", "ty_le_am", "NDCG@10_validation", "NDCG@10_test"]])"""),
("md", """## Bước 7 — Ablation A0–A7 (huấn luyện lại từng cấu hình)
A0 đầy đủ; A1 bỏ phổ biến; A2 bỏ lịch sử người dùng (thống kê người dùng + SVD); A3 bỏ nguyên liệu/TF-IDF; A4 bỏ thời gian nấu; A5 bỏ dinh dưỡng; A6 bỏ nhóm độ tin cậy; A7 chỉ đặc trưng phổ biến. Cùng người dùng, cùng giao thức; Δ NDCG@10 so với A0 kèm CI 95% ghép cặp.
**Nếu bỏ một nhóm mà kết quả không giảm, điều đó được ghi nhận nguyên văn (cột `ket_luan`).**
**Đầu ra:** `ket_qua_ablation.csv`; Hình 5."""),
("code", """ab, ab_pu = A.ablation(tn, tham_so_tot, chon["chien_luoc"], chon["ty_le_am"])
tn.luu_bao_cao("ket_qua_ablation.csv", ab)
display(ab[ab["tap"] == "test"][["ma", "mo_ta", "so_dac_trung", "NDCG@10", "delta_NDCG@10_so_voi_A0", "ci95_thap", "ci95_cao", "ket_luan"]])
BD.hinh_ablation(ab, H / "hinh5_ablation.png", GHI_CHU)"""),
("md", """## Bước 8 — Nhiều seed
Tách hai nguồn ngẫu nhiên: (a) **seed huấn luyện** (lấy mẫu âm, khởi tạo, SVD) với tập ứng viên cố định; (b) **seed lấy mẫu ứng viên** với mô hình cố định. Báo cáo trung bình ± độ lệch chuẩn.
**Đầu ra:** `ket_qua_multiple_seeds.csv`."""),
("code", """ms, ms_tom = A.nhieu_seed(tn, tham_so_tot, tsco["BPR-MF"], tsco["ALS"], lgbm, chon["chien_luoc"], chon["ty_le_am"])
tn.luu_bao_cao("ket_qua_multiple_seeds.csv", ms)
tn.luu_bao_cao("ket_qua_multiple_seeds_tom_tat.csv", ms_tom)
display(ms_tom[["nguon", "mo_hinh", "NDCG@10_mean", "NDCG@10_std", "NDCG@10_min", "NDCG@10_max"]])"""),
("md", """## Bước 9 — Thiên lệch độ phổ biến (head / mid / tail)
Head = 10% công thức phổ biến nhất, mid = 40% tiếp theo, tail = 50% còn lại (gồm các món chưa có tương tác). Báo cáo Recall@10 của Ground Truth theo nhóm và tỷ lệ chỗ trong top-10 mỗi mô hình dành cho từng nhóm.
**Đầu ra:** `ket_qua_popularity_bias.csv`; Hình 8."""),
("code", """pb = A.thien_lech_pho_bien(tn, mo_hinh_tap["test"], "test")
tn.luu_bao_cao("ket_qua_popularity_bias.csv", pb)
display(pb)
BD.hinh_pho_bien(pb, H / "hinh8_pho_bien.png", GHI_CHU)"""),
("md", """## Bước 10 — Cold-start
Nhóm người dùng theo số công thức đã thích trước mốc (1, 2–4, 5–19, 20+); và công thức *mới* (chưa có tương tác tích cực) so với đã có tương tác. (Người dùng hoàn toàn mới không có trong đánh giá vì Ground Truth yêu cầu lịch sử tích cực.)
**Đầu ra:** `ket_qua_cold_start.csv`; Hình 7."""),
("code", """cold = A.khoi_dau_lanh(tn, mo_hinh_tap["test"], per_user, "test")
tn.luu_bao_cao("ket_qua_cold_start.csv", cold)
display(cold)
BD.hinh_nhom_nguoi_dung(cold, H / "hinh7_nhom_nguoi_dung.png", GHI_CHU)"""),
("md", "## Bước 11 — Độ nhạy theo cửa sổ đánh giá (30/90/180/365 ngày)\n**Đầu ra:** `ket_qua_evaluation_window.csv`."),
("code", """cw = A.cua_so_danh_gia(tn, mo_hinh_tap)
tn.luu_bao_cao("ket_qua_evaluation_window.csv", cw)
display(cw[cw["tap"] == "test"].pivot_table(index="mo_hinh", columns="cua_so_ngay", values="NDCG@10"))
display(cw[cw["tap"] == "test"][["cua_so_ngay", "cua_so_day_du", "so_ground_truth", "so_nguoi"]].drop_duplicates())"""),
("md", """## Bước 12 — Benchmark thời gian xử lý
Thời gian huấn luyện; thời gian chấm điểm mỗi người dùng (Sampled-999 và Full Ranking); kích thước mô hình. Đo trên máy của bạn nên phụ thuộc phần cứng.
**Đầu ra:** `ket_qua_benchmark.csv`; Hình 10."""),
("code", """bm = A.benchmark(tn, mo_hinh_tap["test"], fr)
tn.luu_bao_cao("ket_qua_benchmark.csv", bm)
display(bm)
BD.hinh_thoi_gian(bm, H / "hinh10_thoi_gian_xu_ly.png", GHI_CHU)"""),
("md", "## Bước 13 — Sinh `EXPERIMENT_REPORT.md` từ kết quả thật và kiểm tra đầu ra"),
("code", """from mealkit.bao_cao import viet_experiment_report
p = viet_experiment_report(ch)
print("Đã tạo:", p)
CSV_CAN_CO = ["bao_cao_kiem_toan_code", "bao_cao_kiem_tra_data_leakage", "thong_ke_chia_du_lieu", "thong_ke_ground_truth", "thong_ke_nhan_lien_quan",
              "ket_qua_so_sanh_mo_hinh", "ket_qua_negative_sampling", "ket_qua_candidate_size", "ket_qua_full_ranking", "ket_qua_ablation",
              "ket_qua_multiple_seeds", "ket_qua_statistical_test", "ket_qua_popularity_bias", "ket_qua_cold_start", "ket_qua_evaluation_window", "ket_qua_benchmark"]
thieu = [t for t in CSV_CAN_CO if not (ch.thu_muc_bao_cao / f"{t}.csv").exists()]
print("Thiếu CSV:", thieu or "không"); print("Số hình:", len(list(H.glob("*.png"))), "/ 10")
assert not thieu and len(list(H.glob("*.png"))) == 10
print("✔ Notebook 03 hoàn tất")"""),
]

for ten, cells in [("01_xu_ly_du_lieu", NB01), ("02_dac_trung_va_mo_hinh", NB02), ("03_danh_gia_va_kiem_chung", NB03)]:
    nbf.write(nb_moi(cells), THU_MUC / f"{ten}.ipynb")
    print("đã tạo", ten)
