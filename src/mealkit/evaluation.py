"""Đánh giá xếp hạng: Sampled Ranking (ứng viên lồng nhau) và Full Ranking (chia khối)."""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import metrics as M
from .features import BoiCanh
from .negatives import UngVien


@dataclass
class DiemUngVien:
    nguoi: np.ndarray
    items: List[np.ndarray]        # tăng dần theo i (quy tắc hòa điểm)
    diem: List[np.ndarray]
    vi_tri_am: List[np.ndarray]    # -1 = Ground Truth; >=0 = vị trí trong hoán vị mẫu âm
    n_gt: np.ndarray
    thoi_gian_cham_giay: float
    kich_thuoc_ho: int


def cham_diem_ung_vien(mo_hinh, bc: BoiCanh, uv: UngVien, so_am_toi_da: int,
                       so_cap_moi_khoi: int = 600_000) -> DiemUngVien:
    """Chấm điểm MỘT lần cho n âm tối đa; các kích thước nhỏ hơn dùng lại điểm (lồng nhau)."""
    items, vt, n_gt = [], [], []
    for g, a in zip(uv.gt, uv.am):
        a = a[:so_am_toi_da]
        it = np.concatenate([g, a]); v = np.concatenate([np.full(len(g), -1), np.arange(len(a))])
        o = np.argsort(it, kind="stable")
        items.append(it[o]); vt.append(v[o]); n_gt.append(len(g))
    diem = [None] * len(items)
    t0 = time.perf_counter()
    a = 0
    while a < len(items):
        b, tong = a, 0
        while b < len(items) and (tong < so_cap_moi_khoi or b == a):
            tong += len(items[b]); b += 1
        u = np.concatenate([np.full(len(items[k]), uv.nguoi[k], dtype=np.int64) for k in range(a, b)])
        i = np.concatenate(items[a:b])
        s = mo_hinh.diem_cap(bc, u, i)
        pos = 0
        for k in range(a, b):
            diem[k] = s[pos:pos + len(items[k])]; pos += len(items[k])
        a = b
    return DiemUngVien(uv.nguoi, items, diem, vt, np.array(n_gt), time.perf_counter() - t0, uv.kich_thuoc_ho)


def tinh_chi_so(d: DiemUngVien, n_am: int, cac_k: Sequence[int], bc: BoiCanh,
                k_da_dang: int = 10) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """Metric theo từng người cho tập ứng viên gồm GT + ``n_am`` mẫu âm đầu tiên."""
    hang_ds, top_ds = [], []
    kmax = max(cac_k)
    so_ung_vien = []
    for it, sc, vt, ng in zip(d.items, d.diem, d.vi_tri_am, d.n_gt):
        giu = (vt < 0) | (vt < n_am)
        it, sc, vt = it[giu], sc[giu], vt[giu]
        o = M.xep_hang(sc, it)
        rel = (vt[o] < 0)
        h = M.chi_so_mot_nguoi(rel, int(ng), cac_k)
        hang_ds.append(h); top_ds.append(it[o][:kmax]); so_ung_vien.append(len(it))
    bang = pd.DataFrame(hang_ds); bang.insert(0, "u", d.nguoi); bang.insert(1, "so_gt", d.n_gt)
    bang["so_ung_vien"] = so_ung_vien
    tong = M.tong_hop(bang, [c for c in bang.columns if c not in ("u", "so_gt", "hang_gt_dau_tien", "so_ung_vien")])
    tong.update(thong_ke_danh_muc(top_ds, k_da_dang, bc, d.kich_thuoc_ho))
    tong["so_nguoi"] = len(bang)
    return bang, tong


def thong_ke_danh_muc(top_ds: List[np.ndarray], k: int, bc: BoiCanh, kich_thuoc_ho: int) -> Dict[str, float]:
    t = [x[:k] for x in top_ds]
    return {f"Coverage@{k}": M.do_phu_danh_muc(t, kich_thuoc_ho),
            f"Novelty@{k}": M.do_moi_la(t, bc.so_duong_i, int((bc.R.getnnz(axis=1) > 0).sum())),
            f"Diversity@{k}": M.da_dang_trong_danh_sach(t, bc.X)}


def danh_gia_full_ranking(mo_hinh, bc: BoiCanh, muc_tieu: dict, cac_k: Sequence[int],
                          nguoi_chon: Optional[np.ndarray] = None, so_phan_tu_moi_khoi: int = 8_000_000,
                          k_da_dang: int = 10) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """Xếp hạng toàn bộ công thức hợp lệ (đã đăng <= mốc, người dùng chưa tương tác) - không lấy mẫu."""
    gt = muc_tieu["gt"]
    nhom = {u: g["i"].to_numpy(np.int64) for u, g in gt.groupby("u")}
    nguoi = np.array(sorted(nhom)) if nguoi_chon is None else np.array(sorted(set(nguoi_chon) & set(nhom)))
    be = bc.ung_vien_hop_le()
    vt_be = {int(i): k for k, i in enumerate(be)}
    so_nguoi_khoi = max(1, int(so_phan_tu_moi_khoi // max(len(be), 1)))
    hang_ds, top_ds, t0 = [], [], time.perf_counter()
    for a in range(0, len(nguoi), so_nguoi_khoi):
        blk = nguoi[a:a + so_nguoi_khoi]
        S = mo_hinh.diem_luoi(bc, blk, be).reshape(len(blk), len(be))
        for r, u in enumerate(blk):
            s = S[r].copy()
            da = bc.da_tuong_tac(u)
            s[np.searchsorted(be, da[np.isin(da, be)])] = -np.inf          # món đã tương tác không phải ứng viên
            o = np.argsort(-s, kind="stable")                              # be tăng dần -> hòa điểm: mã nhỏ trước
            nghich = np.empty(len(o), dtype=np.int64); nghich[o] = np.arange(len(o))
            g_pos = np.array([vt_be[int(i)] for i in nhom[u]])
            h = M.chi_so_tu_hang(nghich[g_pos], len(g_pos), cac_k)
            hang_ds.append(h); top_ds.append(be[o[:max(cac_k)]])
    bang = pd.DataFrame(hang_ds); bang.insert(0, "u", nguoi); bang.insert(1, "so_gt", [len(nhom[u]) for u in nguoi])
    tong = M.tong_hop(bang, [c for c in bang.columns if c not in ("u", "so_gt", "hang_gt_dau_tien")])
    tong.update(thong_ke_danh_muc(top_ds, k_da_dang, bc, len(be)))
    tong["so_nguoi"] = len(bang); tong["thoi_gian_cham_giay"] = time.perf_counter() - t0
    tong["kich_thuoc_ho"] = len(be)
    return bang, tong


def top_va_gt(d: DiemUngVien, n_am: int, k: int) -> List[Tuple[np.ndarray, np.ndarray]]:
    """[(top-k món được gợi ý, các món Ground Truth)] cho từng người, với ứng viên GT + n_am âm."""
    kq = []
    for it, sc, vt in zip(d.items, d.diem, d.vi_tri_am):
        giu = (vt < 0) | (vt < n_am)
        it2, sc2, vt2 = it[giu], sc[giu], vt[giu]
        o = M.xep_hang(sc2, it2)
        kq.append((it2[o][:k], it2[vt2 < 0]))
    return kq
