"""Chỉ số xếp hạng. Mọi mô hình dùng CÙNG định nghĩa Ground Truth và CÙNG quy tắc hòa điểm:
điểm giảm dần, hòa điểm thì ``i`` nhỏ hơn (mã công thức nhỏ hơn) xếp trước.

Các hàm nhận một danh sách đã xếp hạng dưới dạng vector bool ``rel`` (True = thuộc Ground Truth)
và số Ground Truth thật ``n_gt`` của người dùng (có thể lớn hơn số GT nằm trong tập ứng viên
nếu bị cắt; ở đây GT luôn nằm đủ trong ứng viên).
"""
from __future__ import annotations

from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np
import pandas as pd

_LOG2 = np.log2(np.arange(2, 5002, dtype=np.float64))   # log2(rank+1) với rank = 1..5000


def xep_hang(diem: np.ndarray, ct: np.ndarray) -> np.ndarray:
    """Chỉ số thứ tự xếp hạng. ``ct`` phải tăng dần để sắp ổn định áp dụng quy tắc hòa điểm."""
    assert len(diem) == len(ct)
    assert len(ct) < 2 or np.all(np.diff(ct) > 0), "Danh sách công thức phải tăng dần theo i"
    return np.argsort(-diem, kind="stable")


def chi_so_tu_hang(hang: np.ndarray, n_gt: int, cac_k: Sequence[int]) -> Dict[str, float]:
    """Metric từ vị trí (0-based, tăng dần) của các Ground Truth trong danh sách xếp hạng."""
    out: Dict[str, float] = {}
    hang = np.sort(np.asarray(hang, dtype=np.int64))
    for k in cac_k:
        hit = int((hang < k).sum())
        out[f"P@{k}"] = hit / k
        out[f"R@{k}"] = hit / n_gt
        out[f"HR@{k}"] = float(hit > 0)
        dcg = float((1.0 / _LOG2[hang[hang < k]]).sum()) if hit else 0.0
        idcg = float((1.0 / _LOG2[:min(n_gt, k)]).sum())
        out[f"NDCG@{k}"] = dcg / idcg if idcg > 0 else 0.0
    out["MRR"] = float(1.0 / (hang[0] + 1)) if len(hang) else 0.0
    out["MAP"] = float(np.mean(np.arange(1, len(hang) + 1) / (hang + 1.0))) if len(hang) else 0.0
    out["hang_gt_dau_tien"] = float(hang[0] + 1) if len(hang) else np.nan
    return out


def chi_so_mot_nguoi(rel: np.ndarray, n_gt: int, cac_k: Sequence[int]) -> Dict[str, float]:
    """Metric cho một danh sách xếp hạng (rel[0] là hạng 1; True = thuộc Ground Truth)."""
    return chi_so_tu_hang(np.flatnonzero(np.asarray(rel, dtype=bool)), n_gt, cac_k)


def do_phu_danh_muc(top_theo_nguoi: List[np.ndarray], kich_thuoc_danh_muc: int) -> float:
    """Coverage = số công thức khác nhau xuất hiện trong top-K / kích thước danh mục hợp lệ."""
    if not top_theo_nguoi:
        return 0.0
    return float(len(np.unique(np.concatenate(top_theo_nguoi))) / max(kich_thuoc_danh_muc, 1))


def do_moi_la(top_theo_nguoi: List[np.ndarray], so_duong_i: np.ndarray, n_nguoi_ls: int) -> float:
    """Novelty = trung bình -log2(p(i)), p(i) = (số tương tác tích cực trước mốc + 1)/(n_người+1)."""
    if not top_theo_nguoi:
        return float("nan")
    p = (so_duong_i + 1.0) / (n_nguoi_ls + 1.0)
    v = [(-np.log2(p[t])).mean() for t in top_theo_nguoi if len(t)]
    return float(np.mean(v))


def da_dang_trong_danh_sach(top_theo_nguoi: List[np.ndarray], X) -> float:
    """Intra-list diversity = 1 - trung bình cosine TF-IDF giữa mọi cặp trong top-K.
    ``X`` là ma trận TF-IDF đã chuẩn hóa L2 (scipy csr)."""
    gia_tri = []
    for t in top_theo_nguoi:
        if len(t) < 2:
            continue
        S = (X[t] @ X[t].T).toarray()
        n = len(t)
        gia_tri.append(1.0 - (S.sum() - np.trace(S)) / (n * (n - 1)))
    return float(np.mean(gia_tri)) if gia_tri else float("nan")


def tong_hop(bang_nguoi: pd.DataFrame, cot: Iterable[str] = None) -> Dict[str, float]:
    cot = list(cot) if cot is not None else [c for c in bang_nguoi.columns
                                            if c not in ("u", "hang_gt_dau_tien", "so_gt", "nhom")]
    return {c: float(bang_nguoi[c].mean()) for c in cot}
