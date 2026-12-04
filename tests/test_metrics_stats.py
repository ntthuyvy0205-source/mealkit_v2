import math
import numpy as np
from mealkit import metrics as M, stats as S


def test_metrics_tinh_tay():
    rel = np.array([0, 1, 0, 0, 1], bool)
    o = M.chi_so_mot_nguoi(rel, 2, [3, 5])
    dcg, idcg = 1 / math.log2(3), 1 + 1 / math.log2(3)
    assert abs(o["NDCG@3"] - dcg / idcg) < 1e-12
    assert o["P@3"] == 1 / 3 and o["R@3"] == 0.5 and o["HR@3"] == 1.0
    assert o["MRR"] == 0.5
    assert abs(o["MAP"] - (1 / 2 + 2 / 5) / 2) < 1e-12


def test_metrics_khong_trung_va_nhieu_gt_hon_k():
    o = M.chi_so_mot_nguoi(np.zeros(10, bool), 3, [5])
    assert o["NDCG@5"] == 0 and o["HR@5"] == 0 and o["MRR"] == 0
    # 3 GT nhưng K=2, cả hai vị trí đầu đều trúng -> NDCG@2 = 1, Recall@2 = 2/3
    o = M.chi_so_mot_nguoi(np.array([1, 1, 1, 0], bool), 3, [2])
    assert abs(o["NDCG@2"] - 1) < 1e-12 and abs(o["R@2"] - 2 / 3) < 1e-12 and o["P@2"] == 1


def test_quy_tac_hoa_diem_ma_nho_truoc():
    ct = np.array([5, 9, 12, 40])
    diem = np.array([1.0, 2.0, 2.0, 0.5])
    assert list(ct[M.xep_hang(diem, ct)]) == [9, 12, 5, 40]


def test_holm_va_bootstrap_va_hoan_vi():
    ph = S.hieu_chinh_holm([0.01, 0.04, 0.03])
    assert np.allclose(ph, [0.03, 0.06, 0.06])
    x = np.random.default_rng(0).normal(0.3, 1, 400)
    tb, lo, hi = S.bootstrap_ci(x, 2000, 1)
    assert lo < tb < hi
    r = S.so_sanh_ghep_cap(x, x, 500, 500, 1)
    assert r["chenh_lech"] == 0 and r["p_hoan_vi"] > 0.99 and r["p_wilcoxon"] == 1.0
    r = S.so_sanh_ghep_cap(x + 0.5, x, 500, 500, 1)
    assert r["p_hoan_vi"] < 0.01 and r["ci95_thap"] > 0
