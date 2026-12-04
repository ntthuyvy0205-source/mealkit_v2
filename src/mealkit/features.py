"""Đặc trưng point-in-time: mọi thống kê (TF-IDF, StandardScaler, độ phổ biến, hồ sơ người dùng,
SVD cộng tác) chỉ dùng dữ liệu có sẵn tại thời điểm dự đoán ``moc``.

Ba chế độ ``che_do``:
  - "A"  : fit lại tại từng mốc, chỉ trên công thức đã đăng <= moc (khuyến nghị).
  - "B"  : fit một lần tại mốc huấn luyện đầu tiên rồi giữ nguyên ("frozen").
  - "cu" : fit trên TOÀN BỘ công thức (cách làm cũ, có rò rỉ thời gian) — chỉ dùng để đo
           mức chênh lệch trong báo cáo rò rỉ, không dùng để huấn luyện/đánh giá chính.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import svds
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler

from .config import CauHinh
from .data import COT_DINH_DUONG, ngay_dang_np
from .io_utils import LOG

COT_SCALER = COT_DINH_DUONG + ["tong_thoi_gian_phut", "so_nguyen_lieu"]
_I_THOI_GIAN = len(COT_DINH_DUONG)
_I_NGUYEN_LIEU = len(COT_DINH_DUONG) + 1

# ---- tên đặc trưng theo nhóm (phục vụ Ablation) ----
NHOM_DAC_TRUNG: Dict[str, List[str]] = {
    "pho_bien": ["log_so_tich_cuc_ct", "ty_le_tich_cuc_ct", "log_so_tuong_tac_ct",
                 "log_tich_cuc_gan_ct", "log_do_tuoi_ct"],
    "lich_su_nguoi_dung": ["log_so_tich_cuc_nd", "ty_le_tich_cuc_nd", "diem_tb_nd",
                           "log_ngay_tu_cuoi_nd", "diem_svd"],
    "tf_idf_nguyen_lieu": ["tfidf_cos", "so_nguyen_lieu_z", "chenh_so_nguyen_lieu"],
    "thoi_gian_nau": ["thoi_gian_z", "chenh_thoi_gian"],
    "dinh_duong": [f"{c}_z" for c in COT_DINH_DUONG] + ["khoang_cach_dinh_duong", "cos_dinh_duong"],
    "tin_cay": ["tin_cay_ct", "tin_cay_nd"],
}
TEN_DAC_TRUNG: List[str] = [t for ds in NHOM_DAC_TRUNG.values() for t in ds]
assert len(TEN_DAC_TRUNG) == len(set(TEN_DAC_TRUNG))


def chi_so_nhom(cac_nhom_giu: Sequence[str]) -> np.ndarray:
    ten = {t for n in cac_nhom_giu for t in NHOM_DAC_TRUNG[n]}
    return np.array([k for k, t in enumerate(TEN_DAC_TRUNG) if t in ten], dtype=int)


def _chuan_hoa_hang(P: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(P, axis=1, keepdims=True)
    return P / np.maximum(n, 1e-12)


class BienDoi:
    """Bộ biến đổi đã fit (TF-IDF + Scaler) kèm thông tin phục vụ báo cáo rò rỉ."""

    def __init__(self, ct: pd.DataFrame, ma_fit: np.ndarray, ch: CauHinh, moc_fit: pd.Timestamp):
        self.moc_fit = moc_fit
        self.so_ct_fit = int(len(ma_fit))
        self.ngay_dang_lon_nhat_fit = ct["ngay_dang"].iloc[ma_fit].max()
        self.tfidf = TfidfVectorizer(min_df=min(ch.tfidf_min_df, max(1, len(ma_fit) // 50)),
                                     max_features=ch.tfidf_max_dac_trung, sublinear_tf=True,
                                     dtype=np.float32)
        self.tfidf.fit(ct["nguyen_lieu_text"].iloc[ma_fit])
        self.scaler = StandardScaler()
        self.scaler.fit(ct[COT_SCALER].iloc[ma_fit].to_numpy(dtype="float64"))

    def bien_doi(self, ct: pd.DataFrame, chi_so: np.ndarray):
        X = self.tfidf.transform(ct["nguyen_lieu_text"].iloc[chi_so]).astype(np.float32).tocsr()
        Z = self.scaler.transform(ct[COT_SCALER].iloc[chi_so].to_numpy(dtype="float64")).astype(np.float32)
        return X, Z


class BoiCanh:
    """Toàn bộ trạng thái đặc trưng tại một mốc dự đoán."""

    def __init__(self, ct: pd.DataFrame, lich_su: pd.DataFrame, moc: pd.Timestamp,
                 n_nguoi: int, ch: CauHinh, bien_doi_co_dinh: Optional[BienDoi] = None,
                 che_do: Optional[str] = None, seed: Optional[int] = None):
        che_do = che_do or ch.che_do_dac_trung
        self.ch, self.moc, self.n_nguoi, self.n_ct = ch, moc, n_nguoi, len(ct)
        seed = ch.seed_chinh if seed is None else seed
        # ---- kiểm tra thời gian của lịch sử ----
        if len(lich_su):
            assert lich_su["ngay_danh_gia"].max() < moc, "Lịch sử chứa tương tác tại/sau mốc dự đoán"
        nd = ngay_dang_np(ct)
        moc_np = np.datetime64(moc.tz_convert("UTC").tz_localize(None))
        self.da_dang = nd <= moc_np
        ma_da_dang = np.flatnonzero(self.da_dang)
        # ---- biến đổi (point-in-time) ----
        if che_do == "A":
            self.bd = BienDoi(ct, ma_da_dang, ch, moc)
            assert self.bd.ngay_dang_lon_nhat_fit <= moc
        elif che_do == "B":
            assert bien_doi_co_dinh is not None, "Phương án B cần biến đổi cố định"
            self.bd = bien_doi_co_dinh
        elif che_do == "cu":
            self.bd = BienDoi(ct, np.arange(len(ct)), ch, moc)     # rò rỉ có chủ đích
        else:
            raise ValueError(che_do)
        self.che_do = che_do
        # chỉ biến đổi công thức đã đăng; các dòng còn lại để 0 (không bao giờ là ứng viên)
        X, Z = self.bd.bien_doi(ct, ma_da_dang)
        sel = sparse.csr_matrix((np.ones(len(ma_da_dang), dtype=np.float32),
                                 (ma_da_dang, np.arange(len(ma_da_dang)))), shape=(self.n_ct, len(ma_da_dang)))
        self.X = (sel @ X).tocsr()
        self.Z = np.zeros((self.n_ct, Z.shape[1]), dtype=np.float32)
        self.Z[ma_da_dang] = Z
        # ---- lịch sử ----
        d = lich_su
        duong = d.loc[d["thich"] == 1]
        w_duong = duong["trong_so_tin_cay"].to_numpy(dtype=np.float32)
        R = sparse.csr_matrix((w_duong, (duong["u"].to_numpy(), duong["i"].to_numpy())),
                              shape=(n_nguoi, self.n_ct), dtype=np.float32)
        self.R = R
        self.RA = sparse.csr_matrix((np.ones(len(d), np.float32), (d["u"].to_numpy(), d["i"].to_numpy())),
                                    shape=(n_nguoi, self.n_ct))   # mọi tương tác trước mốc (kể cả không tích cực)
        so_duong_u = np.asarray((R > 0).sum(1)).ravel().astype(np.float32)
        so_duong_u_an = np.maximum(so_duong_u, 1)
        Rn = sparse.diags(1.0 / so_duong_u_an) @ (R > 0).astype(np.float32)
        # hồ sơ nội dung
        P = (Rn @ self.X).tocsr()
        nrm = np.sqrt(np.asarray(P.multiply(P).sum(1)).ravel()).astype(np.float32)
        self.P = (sparse.diags(1.0 / np.maximum(nrm, 1e-12)) @ P).tocsr()
        self.prof_z = np.asarray(Rn @ self.Z, dtype=np.float32)
        self.co_ho_so = so_duong_u > 0
        # ---- thống kê người dùng ----
        tong_u = np.bincount(d["u"], minlength=n_nguoi).astype(np.float32)
        tb_u = np.bincount(d["u"], weights=d["diem_danh_gia"], minlength=n_nguoi) / np.maximum(tong_u, 1)
        tc_u = np.bincount(d["u"], weights=d["trong_so_tin_cay"], minlength=n_nguoi) / np.maximum(tong_u, 1)
        cuoi = pd.Series(d["ngay_danh_gia"]).groupby(d["u"].to_numpy()).max()
        ngay_cuoi = np.full(n_nguoi, np.nan)
        if len(cuoi):
            ngay_cuoi[cuoi.index.to_numpy()] = (moc - cuoi).dt.total_seconds().to_numpy() / 86400
        prior = float(np.mean(d["thich"] == 1)) if len(d) else 0.5
        a = 5.0
        self.Fu = np.column_stack([
            np.log1p(so_duong_u),
            (so_duong_u + a * prior) / (tong_u + a),
            np.where(tong_u > 0, tb_u, 0.0),
            np.log1p(np.where(np.isnan(ngay_cuoi), 3650.0, ngay_cuoi)),
            tc_u,
        ]).astype(np.float32)           # thứ tự khớp với NHOM_DAC_TRUNG
        # ---- thống kê công thức ----
        n_ct = self.n_ct
        so_duong_i = np.bincount(d["i"][d["thich"] == 1], minlength=n_ct).astype(np.float32)
        tong_i = np.bincount(d["i"], minlength=n_ct).astype(np.float32)
        gan = d["ngay_danh_gia"] >= moc - pd.Timedelta(days=ch.ngay_pho_bien_gan)
        so_gan_i = np.bincount(d["i"][(d["thich"] == 1) & gan], minlength=n_ct).astype(np.float32)
        tc_i = np.bincount(d["i"], weights=d["trong_so_tin_cay"], minlength=n_ct) / np.maximum(tong_i, 1)
        tuoi = (moc_np - nd).astype("timedelta64[D]").astype(np.float32)
        tuoi = np.clip(tuoi, 0, None)
        self.so_duong_i, self.tong_i = so_duong_i, tong_i
        self.Fi_pho_bien = np.column_stack([
            np.log1p(so_duong_i), (so_duong_i + a * prior) / (tong_i + a), np.log1p(tong_i),
            np.log1p(so_gan_i), np.log1p(tuoi)]).astype(np.float32)
        self.tc_i = tc_i.astype(np.float32)
        # ---- SVD cộng tác ----
        self.svd_u, self.svd_i = self._svd(R, ch.so_chieu_svd, seed)

    # ------------------------------------------------------------------
    @staticmethod
    def _svd(R: sparse.csr_matrix, k: int, seed: int):
        k = int(min(k, min(R.shape) - 1))
        if R.nnz < 10 or k < 2:
            return np.zeros((R.shape[0], 1), np.float32), np.zeros((R.shape[1], 1), np.float32)
        # giảm trọng số mục phổ biến để SVD không chỉ học độ phổ biến
        cot = np.asarray((R > 0).sum(0)).ravel().astype(np.float32)
        Rw = R @ sparse.diags(1.0 / np.sqrt(np.maximum(cot, 1)))
        rng = np.random.default_rng(seed)
        v0 = rng.standard_normal(min(Rw.shape))
        try:
            U, s, Vt = svds(Rw.astype(np.float64), k=k, v0=v0)
        except Exception as e:                       # hội tụ kém trên dữ liệu rất nhỏ
            LOG.warning("SVD thất bại (%s) - dùng đặc trưng SVD bằng 0", e)
            return np.zeros((R.shape[0], 1), np.float32), np.zeros((R.shape[1], 1), np.float32)
        r = np.sqrt(np.maximum(s, 0))
        return (U * r).astype(np.float32), (Vt.T * r).astype(np.float32)

    # ------------------------------------------------------------------ cặp
    def _cos_noi_dung_cap(self, u: np.ndarray, i: np.ndarray) -> np.ndarray:
        out = np.zeros(len(u), dtype=np.float32)
        thu_tu = np.argsort(u, kind="stable")
        us = u[thu_tu]
        bien = np.flatnonzero(np.r_[True, us[1:] != us[:-1]])
        nd_duy_nhat = us[bien]
        for a in range(0, len(nd_duy_nhat), 512):
            b = min(a + 512, len(nd_duy_nhat))
            nd_chunk = nd_duy_nhat[a:b]
            lo = bien[a]; hi = bien[b] if b < len(bien) else len(us)
            vi_tri = thu_tu[lo:hi]
            Pd = self.P[nd_chunk].toarray()
            local = np.searchsorted(nd_chunk, u[vi_tri])
            Xi = self.X[i[vi_tri]]
            hang = np.repeat(np.arange(len(vi_tri)), np.diff(Xi.indptr))
            gt = Pd[local[hang], Xi.indices] * Xi.data
            s = np.bincount(hang, weights=gt, minlength=len(vi_tri))
            out[vi_tri] = s
        return out

    def dac_trung_cap(self, u: np.ndarray, i: np.ndarray) -> np.ndarray:
        """Ma trận đặc trưng (n, F) cho từng cặp (u[k], i[k]); cột theo ``TEN_DAC_TRUNG``."""
        u = np.asarray(u, dtype=np.int64); i = np.asarray(i, dtype=np.int64)
        return self._lap_rap(u, i, self._cos_noi_dung_cap(u, i), grid=False)

    def dac_trung_luoi(self, nguoi: np.ndarray, ct_ds: np.ndarray) -> np.ndarray:
        """Đặc trưng cho tích Descartes nguoi × ct_ds, thứ tự người-dùng-trước (hàng = n*|ct| )."""
        nguoi = np.asarray(nguoi, dtype=np.int64); ct_ds = np.asarray(ct_ds, dtype=np.int64)
        Pd = self.P[nguoi].toarray()
        cos = (self.X[ct_ds] @ Pd.T).T                     # (n_nguoi, n_ct)
        return self._lap_rap(np.repeat(nguoi, len(ct_ds)), np.tile(ct_ds, len(nguoi)),
                             np.asarray(cos, dtype=np.float32).ravel(), grid=True)

    def _lap_rap(self, u: np.ndarray, i: np.ndarray, cos_tfidf: np.ndarray, grid: bool) -> np.ndarray:
        n = len(u)
        Zi, pz = self.Z[i], self.prof_z[u]
        ten_ds = COT_DINH_DUONG
        dd = slice(0, len(ten_ds))
        kc = np.linalg.norm(Zi[:, dd] - pz[:, dd], axis=1)
        cosdd = np.einsum("ij,ij->i", Zi[:, dd], pz[:, dd]) / np.maximum(
            np.linalg.norm(Zi[:, dd], axis=1) * np.linalg.norm(pz[:, dd], axis=1), 1e-9)
        co = self.co_ho_so[u]
        kc = np.where(co, kc, 0.0); cosdd = np.where(co, cosdd, 0.0)
        cl_tg = np.where(co, np.abs(Zi[:, _I_THOI_GIAN] - pz[:, _I_THOI_GIAN]), 0.0)
        cl_nl = np.where(co, np.abs(Zi[:, _I_NGUYEN_LIEU] - pz[:, _I_NGUYEN_LIEU]), 0.0)
        svd = np.einsum("ij,ij->i", self.svd_u[u], self.svd_i[i]) if self.svd_u.shape[1] > 1 else np.zeros(n, np.float32)
        fi, fu = self.Fi_pho_bien[i], self.Fu[u]
        cot = {
            "log_so_tich_cuc_ct": fi[:, 0], "ty_le_tich_cuc_ct": fi[:, 1], "log_so_tuong_tac_ct": fi[:, 2],
            "log_tich_cuc_gan_ct": fi[:, 3], "log_do_tuoi_ct": fi[:, 4],
            "log_so_tich_cuc_nd": fu[:, 0], "ty_le_tich_cuc_nd": fu[:, 1], "diem_tb_nd": fu[:, 2],
            "log_ngay_tu_cuoi_nd": fu[:, 3], "diem_svd": svd,
            "tfidf_cos": cos_tfidf, "so_nguyen_lieu_z": Zi[:, _I_NGUYEN_LIEU], "chenh_so_nguyen_lieu": cl_nl,
            "thoi_gian_z": Zi[:, _I_THOI_GIAN], "chenh_thoi_gian": cl_tg,
            "khoang_cach_dinh_duong": kc, "cos_dinh_duong": cosdd,
            "tin_cay_ct": self.tc_i[i], "tin_cay_nd": fu[:, 4],
        }
        for k, c in enumerate(ten_ds):
            cot[f"{c}_z"] = Zi[:, k]
        M = np.column_stack([np.asarray(cot[t], dtype=np.float32) for t in TEN_DAC_TRUNG])
        assert np.isfinite(M).all(), "Đặc trưng chứa NaN/Inf"
        return M

    # ------------------------------------------------------------------ tiện ích
    def ung_vien_hop_le(self) -> np.ndarray:
        """Các công thức đã đăng tại mốc (điều kiện cần để làm ứng viên)."""
        return np.flatnonzero(self.da_dang)

    def da_tuong_tac(self, u: int) -> np.ndarray:
        """Các công thức người dùng đã tương tác (bất kỳ điểm) trước mốc."""
        return self.RA.indices[self.RA.indptr[u]:self.RA.indptr[u + 1]]


def bao_cao_ro_ri(ct: pd.DataFrame, cac_moc: Sequence[pd.Timestamp], ch: CauHinh) -> pd.DataFrame:
    """So sánh fit toàn cục (cách cũ) với fit point-in-time tại từng mốc."""
    nd = ngay_dang_np(ct)
    toan_bo = BienDoi(ct, np.arange(len(ct)), ch, pd.Timestamp.max.tz_localize("UTC"))
    voc_all = toan_bo.tfidf.vocabulary_
    idf_all = dict(zip(toan_bo.tfidf.get_feature_names_out(), toan_bo.tfidf.idf_))
    hang = []
    for k, moc in enumerate(cac_moc):
        moc_np = np.datetime64(moc.tz_convert("UTC").tz_localize(None))
        ma = np.flatnonzero(nd <= moc_np)
        if len(ma) < 10:
            continue
        bd = BienDoi(ct, ma, ch, moc)
        ten = bd.tfidf.get_feature_names_out()
        idf_pit = dict(zip(ten, bd.tfidf.idf_))
        chung = [t for t in ten if t in idf_all]
        d_idf = np.mean([abs(idf_pit[t] - idf_all[t]) for t in chung]) if chung else np.nan
        chi_tuong_lai = [t for t in idf_all if t not in idf_pit]
        d_mean = np.abs(bd.scaler.mean_ - toan_bo.scaler.mean_)
        d_std = np.abs(bd.scaler.scale_ - toan_bo.scaler.scale_)
        hang.append({
            "ma_moc": k, "moc": str(moc), "so_ct_fit_point_in_time": len(ma), "so_ct_tong": len(ct),
            "ty_le_ct_tuong_lai_pct": round((1 - len(ma) / len(ct)) * 100, 2),
            "tu_vung_point_in_time": len(ten), "tu_vung_toan_cuc": len(idf_all),
            "so_tu_chi_xuat_hien_o_tuong_lai": len(chi_tuong_lai),
            "idf_lech_tuyet_doi_tb": round(float(d_idf), 5),
            "scaler_mean_lech_toi_da": round(float(d_mean.max()), 5),
            "scaler_std_lech_toi_da": round(float(d_std.max()), 5),
            "kiem_tra_ngay_dang_fit_le_moc": bool(bd.ngay_dang_lon_nhat_fit <= moc),
        })
    return pd.DataFrame(hang)
