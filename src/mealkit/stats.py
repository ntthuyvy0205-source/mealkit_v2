"""Kiểm định thống kê ghép cặp theo người dùng: bootstrap, hoán vị dấu, Wilcoxon, hiệu chỉnh Holm."""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy import stats as st


def bootstrap_ci(x: np.ndarray, so_lan: int = 10_000, seed: int = 0, do_tin_cay: float = 0.95,
                 kich_thuoc_khoi: int = 500) -> Tuple[float, float, float]:
    """Trung bình và khoảng tin cậy percentile (resample người dùng)."""
    x = np.asarray(x, dtype=np.float64); n = len(x)
    rng = np.random.default_rng(seed)
    tb = np.empty(so_lan)
    for a in range(0, so_lan, kich_thuoc_khoi):
        m = min(kich_thuoc_khoi, so_lan - a)
        tb[a:a + m] = x[rng.integers(0, n, size=(m, n))].mean(axis=1)
    lo, hi = np.percentile(tb, [(1 - do_tin_cay) / 2 * 100, (1 + do_tin_cay) / 2 * 100])
    return float(x.mean()), float(lo), float(hi)


def so_sanh_ghep_cap(a: np.ndarray, b: np.ndarray, so_lan_bootstrap: int = 10_000,
                     so_lan_hoan_vi: int = 10_000, seed: int = 0) -> Dict[str, float]:
    """So sánh A - B trên cùng tập người dùng. Trả về chênh lệch, CI, p (permutation, Wilcoxon), effect size."""
    a = np.asarray(a, dtype=np.float64); b = np.asarray(b, dtype=np.float64)
    assert a.shape == b.shape and a.ndim == 1
    d = a - b; n = len(d)
    kq: Dict[str, float] = {"n_nguoi": n, "tb_A": float(a.mean()), "tb_B": float(b.mean()),
                            "chenh_lech": float(d.mean())}
    _, lo, hi = bootstrap_ci(d, so_lan_bootstrap, seed)
    kq["ci95_thap"], kq["ci95_cao"] = lo, hi
    rng = np.random.default_rng(seed + 1)
    quan_sat = abs(d.mean())
    dem = 0; tong = 0
    for x in range(0, so_lan_hoan_vi, 500):
        m = min(500, so_lan_hoan_vi - x)
        dau = rng.choice([-1.0, 1.0], size=(m, n))
        dem += int((np.abs((dau * d).mean(axis=1)) >= quan_sat - 1e-15).sum()); tong += m
    kq["p_hoan_vi"] = (dem + 1) / (tong + 1)
    if np.allclose(d, 0):
        kq["p_wilcoxon"] = 1.0
    else:
        try:
            kq["p_wilcoxon"] = float(st.wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)
        except ValueError:
            kq["p_wilcoxon"] = 1.0
    sd = d.std(ddof=1) if n > 1 else 0.0
    kq["cohen_dz"] = float(d.mean() / sd) if sd > 0 else 0.0
    return kq


def hieu_chinh_holm(p: Sequence[float]) -> np.ndarray:
    """Holm-Bonferroni (kiểm soát FWER)."""
    p = np.asarray(p, dtype=np.float64); m = len(p)
    thu_tu = np.argsort(p); ra = np.empty(m)
    cao_nhat = 0.0
    for r, k in enumerate(thu_tu):
        cao_nhat = max(cao_nhat, (m - r) * p[k]); ra[k] = min(1.0, cao_nhat)
    return ra
