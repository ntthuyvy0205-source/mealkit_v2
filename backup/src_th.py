
#### CELL 0
# ==================================================================
# THỰC NGHIỆM BỔ SUNG 1  (trả lời phản biện C: baseline Random,
# ablation / tầm quan trọng đặc trưng, độ nhạy với rò rỉ TF-IDF,
# độ biến thiên theo seed huấn luyện, phân nhóm theo độ dài lịch sử)
#
# - CHỈ ĐỌC các file đã có trong foodcom_processed.
# - Chỉ ghi 1 file MỚI: ket_qua_bo_sung_1.csv  (không ghi đè file nào khác)
# - Cùng giao thức với Bước 13–14: ứng viên đã lấy mẫu (seed 42),
#   đồng điểm -> mã công thức nhỏ hơn đứng trước, Precision/Recall/NDCG@10
#   trung bình theo người dùng.
# ==================================================================
import time
import warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
from pathlib import Path

warnings.filterwarnings("ignore", message="X does not have valid feature names")
THU_MUC = Path(r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed")
K = 10
DAC_TRUNG = ["diem_nguyen_lieu", "diem_thoi_gian", "diem_dinh_duong",
             "so_luot_thich_lich_su", "do_pho_bien_lich_su"]
CAC_VONG = [1] + list(range(5, 101, 5))        # như Bước 13.18

# ---------------- 1. Hàm đánh giá (vector hóa) ----------------
DISC = 1.0 / np.log2(np.arange(2, K + 2))
IDCG = np.concatenate([[0.0], np.cumsum(DISC)])

def danh_gia(diem, uid, ma_ct, nhan):
    """Trả về (precision, recall, ndcg) từng người dùng. Đồng điểm: mã nhỏ trước."""
    diem = np.asarray(diem, dtype=np.float64)
    order = np.lexsort((ma_ct, -diem, uid))
    u, y = uid[order], nhan[order].astype(np.int64)
    start = np.r_[0, np.flatnonzero(np.diff(u)) + 1]
    size = np.diff(np.r_[start, len(u)])
    rank = np.arange(len(u)) - np.repeat(start, size)
    top = rank < K
    gain = y * top * DISC[np.minimum(rank, K - 1)]
    dcg = np.add.reduceat(gain, start)
    hits = np.add.reduceat(y * top, start)
    n_gt = np.add.reduceat(y, start)
    return hits / K, hits / n_gt, dcg / IDCG[np.minimum(n_gt, K)]

def tom_tat(diem, d):
    p, r, n = danh_gia(diem, d["uid"], d["ct"], d["y"])
    return p.mean(), r.mean(), n.mean()

# ---------------- 2. Nạp dữ liệu ----------------
KIEU = {"ma_nguoi_dung": "int64", "ma_cong_thuc": "int64", "nhan_danh_gia": "int8",
        "so_luot_thich_lich_su": "float32", "do_pho_bien_lich_su": "float32",
        "diem_nguyen_lieu": "float32", "diem_thoi_gian": "float32",
        "diem_dinh_duong": "float32", "ma_moc": "int16"}

def nap(ten_file, them=()):
    cot = ["ma_nguoi_dung", "ma_cong_thuc", "nhan_danh_gia"] + DAC_TRUNG + list(them)
    return pd.read_csv(THU_MUC / ten_file, usecols=cot, dtype=KIEU)

print("Đang nạp dữ liệu...")
train = nap("dac_trung_train_lightgbm.csv", ["ma_moc"])
train = train.sort_values(["ma_moc", "ma_nguoi_dung"], kind="stable").reset_index(drop=True)
val = nap("dac_trung_validation_lightgbm.csv").sort_values("ma_nguoi_dung", kind="stable").reset_index(drop=True)
test = nap("dac_trung_test_lightgbm.csv").sort_values("ma_nguoi_dung", kind="stable").reset_index(drop=True)

def goi(df):
    return dict(uid=df["ma_nguoi_dung"].to_numpy(), ct=df["ma_cong_thuc"].to_numpy(),
                y=df["nhan_danh_gia"].to_numpy(), X=df[DAC_TRUNG].to_numpy(np.float32))
V, T = goi(val), goi(test)
grp_val = val.groupby("ma_nguoi_dung", sort=False).size().to_numpy()
print(f"Train {len(train):,} | Validation {len(val):,} ({len(grp_val):,} người) | "
      f"Test {len(test):,} ({test['ma_nguoi_dung'].nunique():,} người)")

KET_QUA = []
def ghi(thi_nghiem, cau_hinh, p, r, n, ghi_chu=""):
    KET_QUA.append(dict(thi_nghiem=thi_nghiem, cau_hinh=cau_hinh, precision10=p,
                        recall10=r, ndcg10=n, ghi_chu=ghi_chu))
    print(f"  [{thi_nghiem}] {cau_hinh:<42} P={p:.6f} R={r:.6f} NDCG={n:.6f} {ghi_chu}")

# ---------------- 3. Kiểm tra tái lập (phải khớp Bảng 6 của bài) ----------------
print("\n== Kiểm tra tái lập Most Popular trên Test (kỳ vọng 0,085946 / 0,361182 / 0,280836) ==")
i_pho_bien = DAC_TRUNG.index("do_pho_bien_lich_su")
p, r, n = tom_tat(T["X"][:, i_pho_bien], T)
ghi("0-tai-lap", "Most Popular (do_pho_bien_lich_su)", p, r, n)
print("== Kiểm tra tái lập Rule-Based trên Test, trọng số (0,7; 0,0; 0,3) (kỳ vọng 0,013512 / 0,046078 / 0,031336) ==")
W_RB = (0.7, 0.0, 0.3)                           # nguyên liệu / thời gian / dinh dưỡng
diem_rb = W_RB[0] * T["X"][:, 0] + W_RB[1] * T["X"][:, 1] + W_RB[2] * T["X"][:, 2]
ghi("0-tai-lap", "Rule-Based (0,7*ng.liệu + 0,0*t.gian + 0,3*d.dưỡng)", *tom_tat(diem_rb, T))

# ---------------- 4. E1: baseline Random ----------------
print("\n== E1. Random (20 seed) ==")
kq = []
for seed in range(20):
    rng = np.random.default_rng(1000 + seed)
    kq.append(tom_tat(rng.random(len(test)), T))
kq = np.array(kq)
ghi("E1-random", "Random (trung bình 20 seed)", *kq.mean(axis=0),
    ghi_chu=f"(độ lệch chuẩn NDCG = {kq[:, 2].std(ddof=1):.6f})")

# ---------------- 5. Hàm huấn luyện + chọn vòng trên Validation ----------------
def huan_luyen(cot, hang=None, seed=42):
    """Huấn luyện LGBMRanker như Bước 13.18, chọn vòng theo NDCG@10 Validation."""
    d = train if hang is None else train[hang]
    idx = [DAC_TRUNG.index(c) for c in cot]
    X = d[cot].to_numpy(np.float32)
    y = d["nhan_danh_gia"].to_numpy()
    nhom = d.groupby(["ma_moc", "ma_nguoi_dung"], sort=False).size().to_numpy()
    mo_hinh = lgb.LGBMRanker(objective="lambdarank", metric="ndcg", n_estimators=100,
                             learning_rate=0.05, num_leaves=31, min_child_samples=50,
                             reg_lambda=1.0, subsample=0.8, subsample_freq=1,
                             random_state=seed, n_jobs=-1, verbosity=-1)
    mo_hinh.fit(X, y, group=nhom, feature_name=list(cot))
    tot = (-1, -1.0)
    for v in CAC_VONG:
        n = tom_tat(mo_hinh.predict(V["X"][:, idx], num_iteration=v), V)[2]
        if n > tot[1] + 1e-12:
            tot = (v, n)
    diem_t = mo_hinh.predict(T["X"][:, idx], num_iteration=tot[0])
    p, r, n = tom_tat(diem_t, T)
    gain = dict(zip(cot, mo_hinh.booster_.feature_importance("gain")))
    return tot, (p, r, n), gain, diem_t

# ---------------- 6. E2: ablation + tầm quan trọng đặc trưng ----------------
print("\n== E2. Ablation (huấn luyện lại, chọn vòng trên Validation) ==")
CAU_HINH = {
    "Đầy đủ (5 đặc trưng)": DAC_TRUNG,
    "Bỏ độ phổ biến": [c for c in DAC_TRUNG if c != "do_pho_bien_lich_su"],
    "Bỏ số lượt thích của người dùng": [c for c in DAC_TRUNG if c != "so_luot_thich_lich_su"],
    "Bỏ điểm thời gian + dinh dưỡng": ["diem_nguyen_lieu", "so_luot_thich_lich_su", "do_pho_bien_lich_su"],
    "Chỉ 3 điểm nội dung (không lịch sử)": ["diem_nguyen_lieu", "diem_thoi_gian", "diem_dinh_duong"],
    "Chỉ độ phổ biến": ["do_pho_bien_lich_su"],
}
for ten, cot in CAU_HINH.items():
    t0 = time.perf_counter()
    (v, nv), (p, r, n), gain, diem_t = huan_luyen(cot)
    ghi("E2-ablation", ten, p, r, n, f"| vòng {v}, NDCG Val {nv:.6f}, {time.perf_counter()-t0:.0f}s")
    if ten.startswith("Đầy đủ"):
        DIEM_LGBM = diem_t                     # dùng lại cho E5
        tong = sum(gain.values())
        print("     Tầm quan trọng (gain, %):",
              {k: round(float(100 * g / tong), 1) for k, g in gain.items()})

# ---------------- 7. E3: độ nhạy với rò rỉ TF-IDF/scaler (chỉ huấn luyện trên mốc muộn) ----------------
print("\n== E3. Chỉ huấn luyện trên các mốc muộn (IDF/scaler gần với thời điểm hơn) ==")
for moc_dau in (0, 9, 13):          # 0 = tất cả 19 mốc; 9..18 = 10 mốc; 13..18 = 6 mốc
    hang = (train["ma_moc"] >= moc_dau).to_numpy()
    (v, nv), (p, r, n), _, _ = huan_luyen(DAC_TRUNG, hang)
    ghi("E3-moc-muon", f"Mốc {moc_dau}–18 ({int(hang.sum()):,} cặp)", p, r, n,
        f"| vòng {v}, NDCG Val {nv:.6f}")

# ---------------- 8. E4: độ biến thiên theo random_state của LightGBM ----------------
print("\n== E4. 5 random_state (42..46), cấu hình đầy đủ ==")
kq = []
for seed in range(42, 47):
    _, (p, r, n), _, _ = huan_luyen(DAC_TRUNG, seed=seed)
    kq.append((p, r, n))
kq = np.array(kq)
ghi("E4-seed", "Đầy đủ, trung bình 5 seed", *kq.mean(axis=0),
    ghi_chu=f"| độ lệch chuẩn NDCG = {kq[:, 2].std(ddof=1):.6f}")


# ---------------- 8b. E5: phân nhóm theo độ dài lịch sử (cold-start / lịch sử ngắn / dài) ----------------
print("\n== E5. Phân nhóm người dùng Test theo số công thức đã thích trước mốc dự đoán ==")
users = np.unique(T["uid"])
so_thich = pd.Series(T["X"][:, DAC_TRUNG.index("so_luot_thich_lich_su")]).groupby(T["uid"]).first().loc[users]
nhom = pd.cut(so_thich, bins=[0, 1, 5, 20, np.inf], labels=["1 lượt thích", "2–5", "6–20", ">20"])
rng = np.random.default_rng(7)
PHUONG_PHAP = {"Random": rng.random(len(test)), "Most Popular": T["X"][:, i_pho_bien],
               "Rule-Based": diem_rb, "LightGBM Ranker": DIEM_LGBM}
for ten, diem in PHUONG_PHAP.items():
    p, r, n = danh_gia(diem, T["uid"], T["ct"], T["y"])
    for lb in nhom.cat.categories:
        m = (nhom == lb).to_numpy()
        if m.sum():
            ghi("E5-nhom-lich-su", f"{ten} | {lb} ({int(m.sum())} người)", p[m].mean(), r[m].mean(), n[m].mean())

# ---------------- 9. Lưu ----------------
ra = THU_MUC / "ket_qua_bo_sung_1.csv"
pd.DataFrame(KET_QUA).to_csv(ra, index=False, encoding="utf-8-sig")
print("\nĐã lưu:", ra)
