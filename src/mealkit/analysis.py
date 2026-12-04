"""Các phân tích thực nghiệm (mỗi hàm trả về DataFrame thật từ kết quả chạy; không có số liệu dựng sẵn)."""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from . import evaluation as E
from . import features as F
from . import models as MD
from . import stats as S
from .io_utils import LOG
from .pipeline import CAC_CAU_HINH_ABLATION, ThucNghiem

COT_CHINH = ["P@5", "P@10", "P@20", "R@5", "R@10", "R@20", "HR@5", "HR@10", "HR@20",
             "NDCG@5", "NDCG@10", "NDCG@20", "MAP", "MRR", "Coverage@10", "Novelty@10", "Diversity@10"]


def _hang(tong: dict, **nhan) -> dict:
    r = dict(nhan)
    r.update({c: tong.get(c, np.nan) for c in COT_CHINH}); r["so_nguoi"] = tong.get("so_nguoi")
    return r


# ------------------------------------------------------------------ 1. so sánh mô hình
def so_sanh_mo_hinh(tn: ThucNghiem, lgbm: MD.LightGBMXepHang, tham_so_bpr: dict, tham_so_als: dict,
                    seed_hl: Optional[int] = None):
    """Mọi mô hình, cùng Ground Truth, cùng tập ứng viên (999 mẫu), Validation và Test.
    Trả về (bảng tổng hợp, per_user[(tap, mô hình)], mô hình[tap])."""
    ch = tn.ch
    hang, per_user, mo_hinh_tap = [], {}, {}
    for tap in ("validation", "test"):
        ds = tn.tao_co_so(tap, seed_hl, tham_so_bpr, tham_so_als)
        ds[lgbm.ten] = lgbm
        mo_hinh_tap[tap] = ds
        for ten, m in ds.items():
            bang, tong, _ = tn.danh_gia(m, tap)
            per_user[(tap, ten)] = bang
            m_, lo, hi = S.bootstrap_ci(bang["NDCG@10"].to_numpy(), ch.so_lan_bootstrap, ch.seed_chinh)
            hang.append(_hang(tong, tap=tap, mo_hinh=ten, **{"NDCG@10_ci95_thap": lo, "NDCG@10_ci95_cao": hi}))
    return pd.DataFrame(hang), per_user, mo_hinh_tap


# ------------------------------------------------------------------ 2. negative sampling
def nhay_cam_negative_sampling(tn: ThucNghiem, tham_so_tot: dict, chien_luoc=None, cac_ty_le=None,
                               seed_hl: Optional[int] = None) -> pd.DataFrame:
    """Huấn luyện lại LightGBM cho từng (chiến lược, tỷ lệ) và cấu hình cũ (99 âm cố định)."""
    ch = tn.ch
    seed_hl = ch.seed_chinh if seed_hl is None else seed_hl
    chien_luoc = chien_luoc or ["ngau_nhien", "pho_bien", "quan_sat", "kho", "hon_hop"]
    cac_ty_le = list(cac_ty_le or ch.cac_ty_le_am)
    cau_hinh = [(cl, r) for cl in chien_luoc for r in cac_ty_le] + [("ngau_nhien", None)]
    hang = []
    for cl, r in cau_hinh:
        if cl == "quan_sat" and r is None:
            continue
        mh = tn.huan_luyen_lgbm(cl, r, seed_hl, tham_so_tot)
        X, y, g, tk, _ = tn.tap_huan_luyen(cl, r, seed_hl)
        row = {"chien_luoc": cl, "ty_le_am": ("cu_99_co_dinh" if r is None else f"1:{r}"),
               "so_dong_huan_luyen": len(y), "so_mau_duong": int((y > 0).sum()), "so_mau_am": int((y == 0).sum()),
               "so_nhom": len(g), "so_vong": mh.kq.so_vong_tot_nhat, "thoi_gian_huan_luyen_giay": mh.thoi_gian_huan_luyen_giay}
        for tap in ("validation", "test"):
            _, tong, _ = tn.danh_gia(mh, tap)
            for c in ("NDCG@10", "R@10", "HR@10", "MRR", "Coverage@10"):
                row[f"{c}_{tap}"] = tong[c]
        hang.append(row)
        LOG.info("negative sampling %s %s: NDCG@10 val=%.4f", cl, r, row["NDCG@10_validation"])
    bang = pd.DataFrame(hang)
    bang["duoc_chon_theo_validation"] = bang["NDCG@10_validation"] == bang["NDCG@10_validation"].max()
    return bang


def so_sanh_che_do_nhan(tn: ThucNghiem, tham_so: dict, chien_luoc: str, ty_le, seed_hl: Optional[int] = None) -> pd.DataFrame:
    """Nhãn nhị phân, nhãn nhiều mức (4 sao = 2, 5 sao = 3) và nhị phân có trọng số tin cậy (âm giả định nhẹ hơn)."""
    hang = []
    for cd in ("nhi_phan", "phan_bac", "tin_cay"):
        mh = tn.huan_luyen_lgbm(chien_luoc, ty_le, seed_hl, tham_so, che_do_nhan=cd)
        row = {"che_do_nhan": cd, "so_vong": mh.kq.so_vong_tot_nhat, "thoi_gian_huan_luyen_giay": mh.thoi_gian_huan_luyen_giay}
        for tap in ("validation", "test"):
            _, tong, _ = tn.danh_gia(mh, tap)
            for c in ("NDCG@10", "R@10", "HR@10", "MRR"):
                row[f"{c}_{tap}"] = tong[c]
        hang.append(row)
    bang = pd.DataFrame(hang)
    bang["duoc_chon_theo_validation"] = bang["NDCG@10_validation"] == bang["NDCG@10_validation"].max()
    return bang


# ------------------------------------------------------------------ 3. kích thước ứng viên
def kich_thuoc_ung_vien(tn: ThucNghiem, mo_hinh: Dict[str, MD.MoHinh], tap: str = "test") -> pd.DataFrame:
    ch = tn.ch
    n_max = max(ch.cac_kich_thuoc_ung_vien)
    hang = []
    for ten, m in mo_hinh.items():
        d = tn.cham_diem(m, tap, None, None, n_max)
        bc = tn.boi_canh(tap)
        for n in ch.cac_kich_thuoc_ung_vien:
            bang, tong = E.tinh_chi_so(d, n, ch.cac_k, bc)
            hang.append(_hang(tong, tap=tap, mo_hinh=ten, so_mau_am=n,
                              kich_thuoc_tb=float(bang["so_ung_vien"].mean())))
    return pd.DataFrame(hang)


# ------------------------------------------------------------------ 4. full ranking
def sampled_vs_full(tn: ThucNghiem, mo_hinh: Dict[str, MD.MoHinh], tap: str = "test",
                    seed: Optional[int] = None) -> pd.DataFrame:
    """So sánh Sampled (999) với Full Ranking trên CÙNG nhóm người dùng."""
    ch = tn.ch
    seed = ch.seed_chinh if seed is None else seed
    gd = tn.giai_doan(tap)
    nguoi = np.unique(gd["gt"]["u"].to_numpy())
    if ch.so_nguoi_full_ranking and len(nguoi) > ch.so_nguoi_full_ranking:
        nguoi = np.sort(np.random.default_rng(seed).choice(nguoi, ch.so_nguoi_full_ranking, replace=False))
    hang = []
    for ten, m in mo_hinh.items():
        bang_s, tong_s, _ = tn.danh_gia(m, tap, seed_uv=seed)
        bs = bang_s[bang_s["u"].isin(nguoi)]
        ts = {c: bs[c].mean() for c in COT_CHINH if c in bs.columns}; ts["so_nguoi"] = len(bs)
        hang.append(_hang(ts, tap=tap, mo_hinh=ten, giao_thuc=f"Sampled (GT+{ch.so_ung_vien_chinh})",
                          so_ung_vien=float(bs["so_ung_vien"].mean()), thoi_gian_giay=np.nan))
        _, tong_f = tn.danh_gia_full(m, tap, None, nguoi)
        hang.append(_hang(tong_f, tap=tap, mo_hinh=ten, giao_thuc="Full Ranking", so_ung_vien=tong_f["kich_thuoc_ho"],
                          thoi_gian_giay=tong_f["thoi_gian_cham_giay"]))
    bang = pd.DataFrame(hang)
    bang["hang_NDCG@10_trong_giao_thuc"] = bang.groupby("giao_thuc")["NDCG@10"].rank(ascending=False, method="min")
    return bang


# ------------------------------------------------------------------ 5. ablation
def ablation(tn: ThucNghiem, tham_so_tot: dict, chien_luoc="hon_hop", ty_le="mac_dinh",
             seed_hl: Optional[int] = None):
    ch = tn.ch
    hang, per_user = [], {}
    for ma, (ten, nhom) in CAC_CAU_HINH_ABLATION.items():
        mh = tn.huan_luyen_lgbm(chien_luoc, ty_le, seed_hl, tham_so_tot, nhom_giu=nhom, ten=f"{ma} {ten}")
        for tap in ("validation", "test"):
            bang, tong, _ = tn.danh_gia(mh, tap)
            per_user[(ma, tap)] = bang
            hang.append(_hang(tong, ma=ma, mo_ta=ten, tap=tap, so_dac_trung=len(mh.kq.chi_so_cot),
                              so_vong=mh.kq.so_vong_tot_nhat))
    bang = pd.DataFrame(hang)
    # chênh lệch so với A0 trên cùng người dùng (ghép cặp)
    cl = []
    for (ma, tap), b in per_user.items():
        a0 = per_user[("A0", tap)]
        assert (a0["u"].to_numpy() == b["u"].to_numpy()).all()
        r = S.so_sanh_ghep_cap(b["NDCG@10"].to_numpy(), a0["NDCG@10"].to_numpy(), ch.so_lan_bootstrap,
                               ch.so_lan_hoan_vi, ch.seed_chinh)
        cl.append({"ma": ma, "tap": tap, "delta_NDCG@10_so_voi_A0": r["chenh_lech"], "ci95_thap": r["ci95_thap"],
                   "ci95_cao": r["ci95_cao"], "p_hoan_vi": r["p_hoan_vi"]})
    cl = pd.DataFrame(cl)
    bang = bang.merge(cl, on=["ma", "tap"], how="left")
    bang["ket_luan"] = np.where(bang["ma"] == "A0", "mốc so sánh",
                        np.where((bang["ci95_cao"] < 0), "giảm có ý nghĩa (CI không chứa 0)",
                        np.where(bang["ci95_thap"] > 0, "TĂNG khi bỏ nhóm này (CI không chứa 0)",
                                 "không khác biệt rõ rệt (CI chứa 0)")))
    return bang, per_user


# ------------------------------------------------------------------ 6. nhiều seed
def nhieu_seed(tn: ThucNghiem, tham_so_tot: dict, tham_so_bpr: dict, tham_so_als: dict,
               lgbm_chinh: MD.LightGBMXepHang, chien_luoc: str = "hon_hop", ty_le="mac_dinh"):
    """Tách hai nguồn ngẫu nhiên: (a) seed huấn luyện, (b) seed lấy mẫu tập ứng viên."""
    ch = tn.ch
    seed_uv0 = ch.seed_chinh
    hang = []
    for s in ch.cac_seed:                                           # (a) huấn luyện lại, giữ nguyên tập ứng viên
        mh = tn.huan_luyen_lgbm(chien_luoc, ty_le, s, tham_so_tot, seed_uv=seed_uv0)
        ds = tn.tao_co_so("test", s, tham_so_bpr, tham_so_als)
        ds[mh.ten] = mh
        for ten, m in ds.items():
            if ten in ("Most Popular", "Content-Based TF-IDF"):
                continue
            _, tong, _ = tn.danh_gia(m, "test", seed_uv=seed_uv0)
            hang.append(_hang(tong, nguon="seed_huan_luyen", mo_hinh=ten, seed=s))
    co_so = tn.tao_co_so("test", ch.seed_chinh, tham_so_bpr, tham_so_als)
    co_so[lgbm_chinh.ten] = lgbm_chinh
    for s in ch.cac_seed:                                           # (b) giữ nguyên mô hình, đổi tập ứng viên
        for ten, m in co_so.items():
            _, tong, _ = tn.danh_gia(m, "test", seed_uv=s)
            hang.append(_hang(tong, nguon="seed_ung_vien", mo_hinh=ten, seed=s))
    bang = pd.DataFrame(hang)
    tom = (bang.groupby(["nguon", "mo_hinh"])[["NDCG@10", "HR@10", "R@10", "MRR"]]
           .agg(["mean", "std", "min", "max"]))
    tom.columns = [f"{a}_{b}" for a, b in tom.columns]
    return bang, tom.reset_index()


# ------------------------------------------------------------------ 7. kiểm định thống kê
def kiem_dinh_thong_ke(tn: ThucNghiem, per_user: dict, ten_chinh: str, tap: str = "test",
                       cac_chi_so: Sequence[str] = ("NDCG@10", "HR@10", "R@10", "MRR")) -> pd.DataFrame:
    ch = tn.ch
    hang = []
    ten_khac = [t for (tp, t) in per_user if tp == tap and t != ten_chinh]
    for c in cac_chi_so:
        ket = []
        a = per_user[(tap, ten_chinh)]
        for t in ten_khac:
            b = per_user[(tap, t)]
            assert (a["u"].to_numpy() == b["u"].to_numpy()).all(), "Hai mô hình phải được đánh giá trên cùng người dùng"
            r = S.so_sanh_ghep_cap(a[c].to_numpy(), b[c].to_numpy(), ch.so_lan_bootstrap, ch.so_lan_hoan_vi, ch.seed_chinh)
            r.update({"chi_so": c, "mo_hinh_A": ten_chinh, "mo_hinh_B": t, "tap": tap})
            ket.append(r)
        p_h = S.hieu_chinh_holm([r["p_hoan_vi"] for r in ket]); p_w = S.hieu_chinh_holm([r["p_wilcoxon"] for r in ket])
        for r, ph, pw in zip(ket, p_h, p_w):
            r["p_hoan_vi_holm"], r["p_wilcoxon_holm"] = ph, pw
            r["ket_luan"] = ("A tốt hơn B có ý nghĩa" if (ph < 0.05 and r["chenh_lech"] > 0) else
                             "B tốt hơn A có ý nghĩa" if (ph < 0.05 and r["chenh_lech"] < 0) else "không khác biệt có ý nghĩa")
        hang += ket
    return pd.DataFrame(hang)


# ------------------------------------------------------------------ 8. thiên lệch độ phổ biến
def thien_lech_pho_bien(tn: ThucNghiem, mo_hinh: Dict[str, MD.MoHinh], tap: str = "test") -> pd.DataFrame:
    """Chia công thức hợp lệ theo độ phổ biến trong lịch sử: head = 10% đầu, mid = 40% tiếp, tail = 50% cuối
    (các công thức chưa có tương tác nằm ở tail). Báo cáo Recall@10 theo nhóm của Ground Truth và tỷ lệ chỗ trong top-10."""
    ch = tn.ch
    bc = tn.boi_canh(tap)
    be = bc.ung_vien_hop_le()
    pop = bc.so_duong_i[be]
    thu_tu = np.lexsort((be, -pop))                       # phổ biến giảm dần, hòa -> mã nhỏ
    nhom = np.empty(bc.n_ct, dtype=object)
    n = len(be); cat_head, cat_mid = int(0.10 * n), int(0.50 * n)
    nhom[be[thu_tu[:cat_head]]] = "head (10% phổ biến nhất)"
    nhom[be[thu_tu[cat_head:cat_mid]]] = "mid (40% tiếp)"
    nhom[be[thu_tu[cat_mid:]]] = "tail (50% còn lại)"
    ten_nhom = ["head (10% phổ biến nhất)", "mid (40% tiếp)", "tail (50% còn lại)"]
    hang = []
    for ten, m in mo_hinh.items():
        d = tn.cham_diem(m, tap)
        tg = E.top_va_gt(d, ch.so_ung_vien_chinh, 10)
        top_all = np.concatenate([t for t, _ in tg]); gt_all = np.concatenate([g for _, g in tg])
        dem_top = pd.Series(nhom[top_all]).value_counts()
        for g in ten_nhom:
            so_gt_g = int((nhom[gt_all] == g).sum())
            hit = sum(int((nhom[np.intersect1d(t, gg)] == g).sum()) for t, gg in tg)
            hang.append({"tap": tap, "mo_hinh": ten, "nhom_pho_bien": g, "so_gt_trong_nhom": so_gt_g,
                         "ty_le_gt_trong_nhom_pct": 100 * so_gt_g / max(len(gt_all), 1),
                         "Recall@10_nhom": hit / so_gt_g if so_gt_g else np.nan,
                         "ty_le_cho_top10_pct": 100 * dem_top.get(g, 0) / len(top_all)})
    return pd.DataFrame(hang)


# ------------------------------------------------------------------ 9. cold-start
def khoi_dau_lanh(tn: ThucNghiem, mo_hinh: Dict[str, MD.MoHinh], per_user: dict, tap: str = "test") -> pd.DataFrame:
    """(a) Nhóm người dùng theo độ dài lịch sử tích cực; (b) công thức mới (0 tương tác tích cực) và cũ."""
    ch = tn.ch
    bc = tn.boi_canh(tap)
    so_ls = np.asarray((bc.R > 0).sum(axis=1)).ravel()
    bins = [(1, 1, "1 tương tác"), (2, 4, "2-4"), (5, 19, "5-19"), (20, 10**9, "20+")]
    hang = []
    for ten in mo_hinh:
        b = per_user[(tap, ten)]
        n_ls = so_ls[b["u"].to_numpy()]
        for lo, hi, nhan in bins:
            mk = (n_ls >= lo) & (n_ls <= hi)
            if mk.sum() == 0:
                continue
            hang.append({"tap": tap, "mo_hinh": ten, "loai_nhom": "nguoi_dung", "nhom": nhan, "so_nguoi": int(mk.sum()),
                         "NDCG@10": b.loc[mk, "NDCG@10"].mean(), "HR@10": b.loc[mk, "HR@10"].mean(),
                         "R@10": b.loc[mk, "R@10"].mean(), "MRR": b.loc[mk, "MRR"].mean()})
        d = tn.cham_diem(mo_hinh[ten], tap)
        tg = E.top_va_gt(d, ch.so_ung_vien_chinh, 10)
        for nhan, dk in (("cong_thuc_moi (0 tương tác dương)", lambda i: bc.so_duong_i[i] == 0),
                         ("cong_thuc_da_co_tuong_tac", lambda i: bc.so_duong_i[i] > 0)):
            so_gt = sum(int(dk(g).sum()) for _, g in tg)
            hit = sum(int(dk(np.intersect1d(t, g)).sum()) for t, g in tg)
            hang.append({"tap": tap, "mo_hinh": ten, "loai_nhom": "cong_thuc", "nhom": nhan, "so_nguoi": np.nan,
                         "so_gt": so_gt, "Recall@10_nhom": hit / so_gt if so_gt else np.nan})
    return pd.DataFrame(hang)


# ------------------------------------------------------------------ 10. cửa sổ đánh giá
def cua_so_danh_gia(tn: ThucNghiem, mo_hinh_theo_tap: Dict[str, Dict[str, MD.MoHinh]]) -> pd.DataFrame:
    ch = tn.ch
    hang = []
    for tap in ("validation", "test"):
        for w in ch.cac_cua_so:
            gd = tn.giai_doan(tap, w)
            tk = gd["thong_ke"]
            if tk["nguoi_dung_co_ground_truth"] == 0:
                continue
            for ten, m in mo_hinh_theo_tap[tap].items():
                _, tong, _ = tn.danh_gia(m, tap, so_ngay=w)
                hang.append(_hang(tong, tap=tap, cua_so_ngay=w, mo_hinh=ten, so_ground_truth=tk["so_ground_truth"],
                                  cua_so_day_du=gd["cua_so_day_du"], gt_moi_nguoi_tb=tk["gt_moi_nguoi_trung_binh"]))
    return pd.DataFrame(hang)


# ------------------------------------------------------------------ 11. benchmark
def benchmark(tn: ThucNghiem, mo_hinh_test: Dict[str, MD.MoHinh], full_vs_sampled: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Thời gian huấn luyện, thời gian chấm điểm mỗi người dùng (Sampled-999 và Full Ranking), kích thước."""
    hang = []
    for ten, m in mo_hinh_test.items():
        d = tn.cham_diem(m, "test")
        row = {"mo_hinh": ten, "thoi_gian_huan_luyen_giay": m.thoi_gian_huan_luyen_giay,
               "cham_diem_sampled_ms_moi_nguoi": 1000 * d.thoi_gian_cham_giay / max(len(d.nguoi), 1)}
        if isinstance(m, MD.LightGBMXepHang):
            row["so_dac_trung"] = len(m.kq.chi_so_cot); row["so_cay"] = m.kq.so_vong_tot_nhat
            row["kich_thuoc_mo_hinh_KB"] = len(m.kq.booster.model_to_string()) / 1024
        if full_vs_sampled is not None:
            f = full_vs_sampled[(full_vs_sampled["mo_hinh"] == ten) & (full_vs_sampled["giao_thuc"] == "Full Ranking")]
            if len(f):
                row["cham_diem_full_ms_moi_nguoi"] = 1000 * float(f["thoi_gian_giay"].iloc[0]) / max(float(f["so_nguoi"].iloc[0]), 1)
        hang.append(row)
    return pd.DataFrame(hang)


# ------------------------------------------------------------------ 12. ảnh hưởng của rò rỉ thời gian
def anh_huong_ro_ri(tn: ThucNghiem, tham_so_tot: dict, chien_luoc: str = "hon_hop", ty_le="mac_dinh") -> pd.DataFrame:
    """Huấn luyện + đánh giá LightGBM với đặc trưng "cu" (fit toàn bộ, có rò rỉ), "A" và "B"."""
    hang = []
    for che in ("cu", "A", "B"):
        mh = tn.huan_luyen_lgbm(chien_luoc, ty_le, None, tham_so_tot, che_do_dac_trung=che, ten=f"LightGBM [{che}]")
        for tap in ("validation", "test"):
            _, tong, _ = tn.danh_gia(mh, tap, che_do_dac_trung=che)
            hang.append(_hang(tong, che_do_dac_trung=che, tap=tap,
                              y_nghia={"cu": "fit trên toàn bộ công thức (RÒ RỈ thời gian)", "A": "fit tại từng mốc (point-in-time)",
                                       "B": "fit một lần tại mốc đầu (frozen)"}[che]))
    return pd.DataFrame(hang)
