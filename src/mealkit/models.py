"""Các mô hình: Random, Most Popular, Content-Based TF-IDF, BPR-MF, ALS (implicit), LightGBM LambdaRank.

Giao diện chung:
    mo_hinh.diem_cap(bc, u, i)        -> điểm cho từng cặp (u[k], i[k])
    mo_hinh.diem_luoi(bc, nguoi, ds)  -> điểm cho tích Descartes nguoi × ds (người-dùng-trước)
BPR-MF và ALS cài đặt bằng NumPy (không phụ thuộc thư viện `implicit`, vốn khó cài trên Windows).
Mọi mô hình chỉ được fit bằng dữ liệu có sẵn TẠI mốc (``bc.R`` = tương tác tích cực trước mốc).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd
from scipy import sparse

from .config import CauHinh
from .features import BoiCanh, TEN_DAC_TRUNG
from .io_utils import LOG


from .negatives import bam as _bam


class MoHinh:
    ten = "co_so"
    thoi_gian_huan_luyen_giay = 0.0

    def diem_cap(self, bc: BoiCanh, u, i) -> np.ndarray:
        raise NotImplementedError

    def diem_luoi(self, bc: BoiCanh, nguoi, ds) -> np.ndarray:
        nguoi = np.asarray(nguoi, dtype=np.int64); ds = np.asarray(ds, dtype=np.int64)
        return self.diem_cap(bc, np.repeat(nguoi, len(ds)), np.tile(ds, len(nguoi)))


class NgauNhien(MoHinh):
    ten = "Random"

    def __init__(self, seed: int = 42):
        self.seed = seed

    def diem_cap(self, bc, u, i):
        return _bam(np.asarray(u), np.asarray(i), self.seed)


class PhoBienNhat(MoHinh):
    """Xếp theo số tương tác tích cực trong lịch sử trước mốc; hòa điểm -> mã nhỏ trước."""
    ten = "Most Popular"

    def diem_cap(self, bc, u, i):
        return bc.so_duong_i[np.asarray(i)].astype(np.float64)

    def diem_luoi(self, bc, nguoi, ds):
        return np.tile(bc.so_duong_i[np.asarray(ds)].astype(np.float64), len(nguoi))


class NoiDungTFIDF(MoHinh):
    """Cosine giữa hồ sơ người dùng (trung bình TF-IDF các món đã thích) và món ứng viên.
    Người dùng không có lịch sử tích cực -> điểm 0 (hòa điểm, xếp theo mã)."""
    ten = "Content-Based TF-IDF"

    def diem_cap(self, bc, u, i):
        return bc._cos_noi_dung_cap(np.asarray(u, dtype=np.int64), np.asarray(i, dtype=np.int64)).astype(np.float64)

    def diem_luoi(self, bc, nguoi, ds):
        Pd = bc.P[np.asarray(nguoi)].toarray()
        return np.asarray((bc.X[np.asarray(ds)] @ Pd.T).T, dtype=np.float64).ravel()


# ---------------------------------------------------------------- BPR-MF
class BPRMF(MoHinh):
    ten = "BPR-MF"

    def __init__(self, so_chieu=32, toc_do=0.05, chuan_hoa=0.01, so_epoch=15, kich_thuoc_lo=4096, seed=42):
        self.k, self.lr, self.reg, self.epochs, self.bs, self.seed = so_chieu, toc_do, chuan_hoa, so_epoch, kich_thuoc_lo, seed
        self.tham_so = dict(so_chieu=so_chieu, toc_do=toc_do, chuan_hoa=chuan_hoa, so_epoch=so_epoch, seed=seed)

    def fit(self, bc: BoiCanh) -> "BPRMF":
        t0 = time.time()
        rng = np.random.default_rng(self.seed)
        R = bc.R.tocoo()
        u_ds, i_ds = R.row.astype(np.int64), R.col.astype(np.int64)
        be = bc.ung_vien_hop_le()
        n_u, n_i = bc.n_nguoi, bc.n_ct
        U = np.zeros((n_u, self.k), np.float32); V = (rng.standard_normal((n_i, self.k)) * 0.05).astype(np.float32)
        b = np.zeros(n_i, np.float32)
        co_u = np.unique(u_ds)
        U[co_u] = (rng.standard_normal((len(co_u), self.k)) * 0.05).astype(np.float32)
        n = len(u_ds)
        for ep in range(self.epochs):
            perm = rng.permutation(n)
            for a in range(0, n, self.bs):
                idx = perm[a:a + self.bs]
                u, i = u_ds[idx], i_ds[idx]
                j = be[rng.integers(0, len(be), size=len(idx))]
                Uu, Vi, Vj = U[u], V[i], V[j]
                x = np.einsum("ij,ij->i", Uu, Vi - Vj) + b[i] - b[j]
                g = (1.0 / (1.0 + np.exp(np.clip(x, -30, 30)))).astype(np.float32)[:, None]
                np.add.at(U, u, self.lr * (g * (Vi - Vj) - self.reg * Uu))
                np.add.at(V, i, self.lr * (g * Uu - self.reg * Vi))
                np.add.at(V, j, self.lr * (-g * Uu - self.reg * Vj))
                np.add.at(b, i, self.lr * (g[:, 0] - self.reg * b[i]))
                np.add.at(b, j, self.lr * (-g[:, 0] - self.reg * b[j]))
        self.U, self.V, self.b = U, V, b
        self.thoi_gian_huan_luyen_giay = time.time() - t0
        return self

    def diem_cap(self, bc, u, i):
        u = np.asarray(u); i = np.asarray(i)
        return (np.einsum("ij,ij->i", self.U[u], self.V[i]) + self.b[i]).astype(np.float64)

    def diem_luoi(self, bc, nguoi, ds):
        nguoi = np.asarray(nguoi); ds = np.asarray(ds)
        return (self.U[nguoi] @ self.V[ds].T + self.b[ds][None, :]).astype(np.float64).ravel()


# ---------------------------------------------------------------- ALS implicit (Hu, Koren, Volinsky 2008)
class ALSImplicit(MoHinh):
    ten = "ALS (implicit)"

    def __init__(self, so_chieu=32, chuan_hoa=0.1, alpha=20.0, so_vong=8, seed=42):
        self.k, self.reg, self.alpha, self.iters, self.seed = so_chieu, chuan_hoa, alpha, so_vong, seed
        self.tham_so = dict(so_chieu=so_chieu, chuan_hoa=chuan_hoa, alpha=alpha, so_vong=so_vong, seed=seed)

    @staticmethod
    def _giai(R: sparse.csr_matrix, Y: np.ndarray, alpha: float, reg: float) -> np.ndarray:
        k = Y.shape[1]
        YtY = (Y.T @ Y).astype(np.float64) + reg * np.eye(k)
        X = np.zeros((R.shape[0], k), np.float32)
        for u in np.flatnonzero(np.diff(R.indptr)):
            s, e = R.indptr[u], R.indptr[u + 1]
            Yu = Y[R.indices[s:e]].astype(np.float64)
            c = 1.0 + alpha * R.data[s:e].astype(np.float64)
            A = YtY + (Yu.T * (c - 1.0)) @ Yu
            X[u] = np.linalg.solve(A, (Yu.T * c).sum(axis=1))
        return X

    def fit(self, bc: BoiCanh) -> "ALSImplicit":
        t0 = time.time()
        rng = np.random.default_rng(self.seed)
        R = bc.R.tocsr(); Rt = R.T.tocsr()
        Y = (rng.standard_normal((bc.n_ct, self.k)) * 0.01).astype(np.float32)
        Y[np.diff(Rt.indptr) == 0] = 0
        for _ in range(self.iters):
            X = self._giai(R, Y, self.alpha, self.reg)
            Y = self._giai(Rt, X, self.alpha, self.reg)
        self.X, self.Y = X, Y
        self.thoi_gian_huan_luyen_giay = time.time() - t0
        return self

    def diem_cap(self, bc, u, i):
        return np.einsum("ij,ij->i", self.X[np.asarray(u)], self.Y[np.asarray(i)]).astype(np.float64)

    def diem_luoi(self, bc, nguoi, ds):
        return (self.X[np.asarray(nguoi)] @ self.Y[np.asarray(ds)].T).astype(np.float64).ravel()


# ---------------------------------------------------------------- LightGBM
@dataclass
class KetQuaLGBM:
    booster: object
    chi_so_cot: np.ndarray
    tham_so: dict
    so_vong_tot_nhat: int
    ndcg10_validation: float
    thoi_gian_huan_luyen_giay: float
    ten_dac_trung: List[str]
    do_quan_trong: pd.DataFrame


class LightGBMXepHang(MoHinh):
    ten = "LightGBM LambdaRank"

    def __init__(self, kq: KetQuaLGBM, ten: Optional[str] = None):
        self.kq = kq
        self.thoi_gian_huan_luyen_giay = kq.thoi_gian_huan_luyen_giay
        if ten:
            self.ten = ten

    def _du_doan(self, M: np.ndarray) -> np.ndarray:
        return self.kq.booster.predict(M[:, self.kq.chi_so_cot], num_iteration=self.kq.so_vong_tot_nhat).astype(np.float64)

    def diem_cap(self, bc, u, i):
        return self._du_doan(bc.dac_trung_cap(u, i))

    def diem_luoi(self, bc, nguoi, ds):
        return self._du_doan(bc.dac_trung_luoi(nguoi, ds))


THAM_SO_MAC_DINH = dict(learning_rate=0.05, num_leaves=63, max_depth=-1, min_child_samples=50,
                        feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1,
                        reg_lambda=1.0)


def huan_luyen_lightgbm(X: np.ndarray, y: np.ndarray, nhom: np.ndarray,
                        X_val: np.ndarray, y_val: np.ndarray, nhom_val: np.ndarray,
                        tham_so: dict, seed: int, ch: CauHinh, chi_so_cot: Optional[np.ndarray] = None,
                        so_vong_toi_da: Optional[int] = None, trong_so: Optional[np.ndarray] = None) -> KetQuaLGBM:
    """Huấn luyện LGBMRanker (LambdaRank). Dừng sớm theo NDCG@10 trên Validation.
    Validation chỉ dùng để chọn số vòng/siêu tham số, KHÔNG dùng Test."""
    import lightgbm as lgb
    chi_so_cot = np.arange(X.shape[1]) if chi_so_cot is None else np.asarray(chi_so_cot)
    ten_cot = [TEN_DAC_TRUNG[k] for k in chi_so_cot]
    t0 = time.time()
    p = dict(THAM_SO_MAC_DINH); p.update(tham_so)
    mo_hinh = lgb.LGBMRanker(objective="lambdarank", n_estimators=so_vong_toi_da or ch.so_vong_toi_da,
                             random_state=seed, deterministic=True, force_row_wise=True,
                             verbose=-1, n_jobs=-1, **p)
    mo_hinh.fit(X[:, chi_so_cot], y, group=nhom, sample_weight=trong_so,
                eval_set=[(X_val[:, chi_so_cot], y_val)], eval_group=[nhom_val], eval_at=[10],
                callbacks=[lgb.early_stopping(30, verbose=False)])
    best = int(mo_hinh.best_iteration_ or mo_hinh.n_estimators)
    ndcg = float(list(mo_hinh.best_score_["valid_0"].values())[0])
    imp = pd.DataFrame({"dac_trung": ten_cot,
                        "do_quan_trong_gain": mo_hinh.booster_.feature_importance("gain"),
                        "do_quan_trong_split": mo_hinh.booster_.feature_importance("split")})
    imp["ty_le_gain_pct"] = imp["do_quan_trong_gain"] / max(imp["do_quan_trong_gain"].sum(), 1e-12) * 100
    return KetQuaLGBM(mo_hinh.booster_, chi_so_cot, p, best, ndcg, time.time() - t0, ten_cot,
                      imp.sort_values("do_quan_trong_gain", ascending=False).reset_index(drop=True))


def lay_mau_sieu_tham_so(rng: np.random.Generator, n: int) -> List[dict]:
    """Tìm kiếm ngẫu nhiên; thử đầu tiên luôn là cấu hình mặc định."""
    ds = [dict(THAM_SO_MAC_DINH)]
    for _ in range(n - 1):
        ds.append(dict(learning_rate=float(np.exp(rng.uniform(np.log(0.02), np.log(0.15)))),
                       num_leaves=int(rng.choice([15, 31, 63, 127])),
                       max_depth=int(rng.choice([-1, 6, 8, 12])),
                       min_child_samples=int(rng.choice([20, 50, 100, 200])),
                       feature_fraction=float(rng.choice([0.6, 0.8, 1.0])),
                       bagging_fraction=float(rng.choice([0.7, 0.8, 1.0])), bagging_freq=1,
                       reg_lambda=float(rng.choice([0.0, 1.0, 10.0]))))
    return ds


# ---------------------------------------------------------------- lưu / nạp mô hình
def luu_ket_qua_lgbm(kq: KetQuaLGBM, thu_muc, ten: str = "lgbm_cuoi_cung") -> None:
    import json, pickle
    from pathlib import Path
    thu_muc = Path(thu_muc); thu_muc.mkdir(parents=True, exist_ok=True)
    kq.booster.save_model(str(thu_muc / f"{ten}.txt"))
    with open(thu_muc / f"{ten}.pkl", "wb") as f:
        pickle.dump(kq, f)
    with open(thu_muc / f"{ten}_tham_so.json", "w", encoding="utf-8") as f:
        json.dump({"tham_so": kq.tham_so, "so_vong_tot_nhat": kq.so_vong_tot_nhat,
                   "ndcg10_validation": kq.ndcg10_validation, "ten_dac_trung": kq.ten_dac_trung}, f, ensure_ascii=False, indent=2, default=float)


def doc_ket_qua_lgbm(thu_muc, ten: str = "lgbm_cuoi_cung") -> KetQuaLGBM:
    import pickle
    from pathlib import Path
    with open(Path(thu_muc) / f"{ten}.pkl", "rb") as f:
        return pickle.load(f)
